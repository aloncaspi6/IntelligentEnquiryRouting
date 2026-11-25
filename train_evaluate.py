"""Offline training and evaluation pipeline.

Implemented so far: **Stage 2 — classification models and selection.**

    python train_evaluate.py --config config.json --stage 2

Stage 2 reads only ``data/processed/fit.csv`` and ``selection.csv``:
  * fits the category-frequency baseline, the TF-IDF transformation and all six
    regression layers (TF-IDF / MiniLM x C in {0.1, 1, 10}) on **fit** only;
  * scores the six candidates by **selection** mean log-loss (natural log,
    log-softmax; DEC-08) and applies the DEC-07 tie rules;
  * saves the baseline and the two retained models to ``models/``, the six scores
    to ``results/selection_scores.csv``, the baseline score separately, a model
    registry, and the decisions to ``config.json`` ``determined``.

It never opens the calibration subset or any official test file. Temperature
scaling, the review threshold, clustering and test evaluation belong to later stages.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

import data as D
import models as M

REPO_ROOT = Path(__file__).resolve().parent

STAGE2_SUBSETS = ("fit", "selection")  # the only data Stage 2 may open
ARTIFACT_FILES = {
    "baseline": "baseline_freq.joblib",
    M.METHOD_TFIDF: "tfidf_lr.joblib",
    M.METHOD_MINILM: "minilm_lr.joblib",
}
REGISTRY_FILE = "model_registry.json"
SELECTION_SCORES_FILE = "selection_scores.csv"
BASELINE_SCORES_FILE = "baseline_selection_score.csv"
TIE_RULE = (
    "DEC-07: compare selection mean log-loss at full float64 precision (no rounding); "
    "exact tie in C within a method -> smaller C; exact tie between the two retained "
    "methods -> TF-IDF"
)


class AccessError(RuntimeError):
    """Raised before opening a subset the current stage is not allowed to read."""


class OverwriteError(RuntimeError):
    """Raised, before any file is written, when a run would overwrite canonical
    artifacts or settings that downstream stages (or G-FREEZE) depend on (DEC-34)."""


# Keys of config.json ``determined`` owned by Stage 2. Any other key (e.g. Stage 3
# calibration / review rule, Stage 4 clustering) is a downstream decision.
STAGE2_OWNED_KEYS = frozenset({"_note", "classification"})
# Key written by the G-FREEZE step (frozen hash); after it exists nothing may change.
FREEZE_KEY = "freeze"


# --------------------------------------------------------------------------- helpers
def _sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _sha256_array(a: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def _rel(path: Path, root: Path) -> str:
    """Repository-relative POSIX path (DEC-27); falls back to the last two parts."""
    path = Path(path).resolve()
    try:
        return path.relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return Path(*path.parts[-2:]).as_posix()


def library_versions() -> dict:
    import scipy
    import sentence_transformers
    import sklearn
    import torch
    import transformers

    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
        "scikit-learn": sklearn.__version__,
        "joblib": joblib.__version__,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "sentence-transformers": sentence_transformers.__version__,
    }


def load_subset(processed_dir: Path, name: str, allowed: tuple[str, ...], manifest: dict, root: Path) -> pd.DataFrame:
    """Open a development subset after checking it is allowed for this stage and that
    its bytes match the frozen split manifest. The check happens before any open."""
    if name not in allowed:
        raise AccessError(f"subset {name!r} is not available to this stage (allowed: {allowed})")
    path = processed_dir / f"{name}.csv"
    expected = manifest["files"].get(_rel(path, root))
    if expected is None or _sha256_file(path) != expected:
        raise D.DataIntegrityError(f"{path.name} does not match the frozen split manifest")
    df = D.read_processed_csv(path)
    if set(df["subset"]) != {name}:
        raise D.DataIntegrityError(f"{path.name} contains rows of another subset")
    return df


def write_determined(config_path: Path, determined: dict) -> None:
    """Replace only the top-level ``determined`` value. The ``inputs`` text is kept
    byte-for-byte; the result is checked to leave ``inputs`` unchanged."""
    text = config_path.read_text(encoding="utf-8")
    if FREEZE_KEY in json.loads(text).get("determined", {}):
        raise OverwriteError("config.json is frozen (G-FREEZE recorded); 'determined' cannot be rewritten")
    marker = '\n  "determined":'
    if text.count(marker) != 1:
        raise D.DataIntegrityError("could not locate the top-level 'determined' key in config.json")
    prefix = text[: text.index(marker)]
    body = json.dumps(determined, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    new_text = f'{prefix}{marker} {body}\n}}\n'
    old, new = json.loads(text), json.loads(new_text)
    if new["inputs"] != old["inputs"] or set(new) != set(old):
        raise D.DataIntegrityError("updating 'determined' would change other config sections")
    config_path.write_text(new_text, encoding="utf-8", newline="\n")


def downstream_decisions(determined: dict) -> list[str]:
    """Names of determined decisions that depend on the Stage 2 classifiers."""
    found = sorted(k for k in determined if k not in STAGE2_OWNED_KEYS)
    route = determined.get("classification", {}).get("route_classifier", {})
    if route.get("temperature") is not None:
        found.append("classification.route_classifier.temperature")
    return found


def check_stage2_writable(config_path: Path, cfg: dict, root: Path, models_dir: Path, results_dir: Path,
                          update_config: bool) -> None:
    """DEC-34. Refuse a Stage 2 run that would write canonical artifacts or settings
    once downstream decisions exist or G-FREEZE is recorded. Runs whose outputs go to
    other directories with ``update_config=False`` (reproducibility checks) are
    always allowed. Called before any data is read or any file is written."""
    models_dir, results_dir = Path(models_dir).resolve(), Path(results_dir).resolve()
    to_check: list[tuple[str, dict]] = []
    # (1) the canonical locations of the config being used
    paths = cfg["inputs"]["paths"]
    canon = {D.repo_path(paths["models_dir"], root).resolve(), D.repo_path(paths["results_dir"], root).resolve()}
    if update_config and {models_dir, results_dir} != canon:
        raise OverwriteError("update_config=True requires the canonical models/results directories of this config")
    if update_config or models_dir in canon or results_dir in canon:
        to_check.append((str(config_path), cfg))
    # (2) the real repository's canonical models/results, whatever root was given
    repo_config = REPO_ROOT / "config.json"
    if repo_config.exists() and Path(config_path).resolve() != repo_config.resolve():
        repo_cfg = D.load_config(repo_config)
        rp = repo_cfg["inputs"]["paths"]
        repo_canon = {D.repo_path(rp["models_dir"], REPO_ROOT).resolve(),
                      D.repo_path(rp["results_dir"], REPO_ROOT).resolve()}
        if models_dir in repo_canon or results_dir in repo_canon:
            to_check.append((str(repo_config), repo_cfg))
    for name, c in to_check:
        det = c["determined"]
        if FREEZE_KEY in det:
            raise OverwriteError(f"{name}: G-FREEZE is recorded; frozen models and configuration cannot be overwritten. "
                                 "Use separate output directories with update_config=False for a reproducibility run.")
        down = downstream_decisions(det)
        if down:
            raise OverwriteError(f"{name}: downstream decisions {down} depend on the saved Stage 2 classifiers; "
                                 "refusing to overwrite canonical Stage 2 artifacts. Use separate output "
                                 "directories with update_config=False for a reproducibility run.")


def load_registry(models_dir: Path) -> dict:
    return json.loads((models_dir / REGISTRY_FILE).read_text(encoding="utf-8"))


def load_model(models_dir: Path, key: str, category_order: list[str]):
    """Load a saved Stage 2 model and check its hash and category order."""
    reg = load_registry(models_dir)
    entry = reg["models"][key]
    path = models_dir / Path(entry["artifact"]).name
    if _sha256_file(path) != entry["sha256"]:
        raise M.ModelError(f"{path.name} does not match its registry hash")
    model = joblib.load(path)
    if list(model.category_order) != list(category_order):
        raise M.ModelError(f"{path.name} category order differs from the frozen order")
    return model


# --------------------------------------------------------------------------- Stage 2
def run_stage2(
    config_path: Path,
    root: Path = REPO_ROOT,
    models_dir: Path | None = None,
    results_dir: Path | None = None,
    update_config: bool = True,
    verbose: bool = True,
) -> dict:
    t_start = time.perf_counter()
    timings: dict[str, float] = {}
    log = print if verbose else (lambda *a, **k: None)

    cfg = D.load_config(config_path)
    inputs = cfg["inputs"]
    paths = inputs["paths"]
    models_dir = Path(models_dir) if models_dir else D.repo_path(paths["models_dir"], root)
    results_dir = Path(results_dir) if results_dir else D.repo_path(paths["results_dir"], root)
    check_stage2_writable(config_path, cfg, root, models_dir, results_dir, update_config)  # before any read/write

    intents = D.load_intents(D.repo_path(paths["intents"], root))
    order = list(intents["category_order"])
    if order != inputs["category_order"]:
        raise D.DataIntegrityError("config.json category_order differs from data/intents.json")
    k = len(order)
    clf_in = inputs["classifiers"]
    c_grid = list(clf_in["c_grid"])

    processed_dir = D.repo_path(paths["processed_dir"], root)
    manifest = json.loads((processed_dir / "split_manifest.json").read_text(encoding="utf-8"))

    fit = load_subset(processed_dir, "fit", STAGE2_SUBSETS, manifest, root)
    sel = load_subset(processed_dir, "selection", STAGE2_SUBSETS, manifest, root)
    y_fit, y_sel = M.encode_labels(fit["category"], order), M.encode_labels(sel["category"], order)
    fit_texts, sel_texts = fit["text"].tolist(), sel["text"].tolist()
    log(f"[stage2] fit={len(fit)} selection={len(sel)} categories={k}")

    # ---- baseline (CLS-01) ------------------------------------------------
    baseline = M.FrequencyBaseline(order).fit(y_fit)
    base_sel = baseline.predict_proba(sel_texts)
    M.check_probabilities(base_sel)
    base_loss, base_clipped = M.mean_log_loss_from_probs(base_sel, y_sel)
    base_acc = M.accuracy(base_sel, y_sel)
    log(f"[stage2] baseline selection log-loss={base_loss!r} accuracy={base_acc:.4f} clipped={base_clipped}")

    # ---- TF-IDF features (CLS-02): fitted once on fit, shared by all three C ----
    t = time.perf_counter()
    vec = M.fit_tfidf(fit_texts)
    X_fit_t, X_sel_t = vec.transform(fit_texts), vec.transform(sel_texts)
    timings["tfidf_fit_transform_s"] = time.perf_counter() - t

    # ---- MiniLM features (CLS-03): frozen encoder, unit-norm 384-d ----------
    enc_cfg = M.EncoderConfig(
        model_name=clf_in["encoder_model"], revision=clf_in["encoder_revision"],
        dim=int(clf_in["encoder_dim"]), normalize_embeddings=bool(clf_in["normalize_embeddings"]),
    )
    t = time.perf_counter()
    encoder = M.FrozenEncoder(enc_cfg)
    timings["encoder_load_s"] = time.perf_counter() - t
    weights_before = encoder.weights_sha256
    t = time.perf_counter()
    E_fit = encoder.encode(fit_texts)
    timings["encode_fit_s"] = time.perf_counter() - t
    t = time.perf_counter()
    E_sel = encoder.encode(sel_texts)
    timings["encode_selection_s"] = time.perf_counter() - t
    M.check_unit_norm(E_fit)
    M.check_unit_norm(E_sel)
    if M.state_dict_sha256(encoder.model) != weights_before:
        raise M.ModelError("encoder weights changed during encoding")

    features = {
        M.METHOD_TFIDF: (X_fit_t, X_sel_t),
        M.METHOD_MINILM: (M.embedding_features(E_fit), M.embedding_features(E_sel)),
    }

    # ---- six candidates (SEL-02/03) -----------------------------------------
    rows, fitted = [], {}
    for method in M.METHOD_PREFERENCE:
        Xf, Xs = features[method]
        for c in c_grid:
            t = time.perf_counter()
            lr = M.fit_logistic_regression(Xf, y_fit, c, k)
            fit_s = time.perf_counter() - t
            logits = lr.decision_function(Xs)
            M.check_probabilities(M.softmax(logits, axis=1))
            loss = M.mean_log_loss_from_logits(logits, y_sel)
            fitted[(method, c)] = lr
            rows.append({
                "method": method, "model_id": M.model_id(method, c), "C": c,
                "feature_dim": int(Xf.shape[1]), "n_fit": len(y_fit), "n_selection": len(y_sel),
                "mean_log_loss": loss, "n_iter": int(np.max(lr.n_iter_)), "converged": True,
            })
            timings[f"lr_fit_{M.model_id(method, c)}_s"] = fit_s
            log(f"[stage2] {M.model_id(method, c):<16} selection log-loss={loss!r} n_iter={int(np.max(lr.n_iter_))}")

    # ---- selection (SEL-05/06, DEC-07) --------------------------------------
    selected_c = {
        m: M.select_c({r["C"]: r["mean_log_loss"] for r in rows if r["method"] == m}) for m in M.METHOD_PREFERENCE
    }
    retained_loss = {
        m: next(r["mean_log_loss"] for r in rows if r["method"] == m and r["C"] == selected_c[m])
        for m in M.METHOD_PREFERENCE
    }
    route_method = M.select_route_method(retained_loss)
    for r in rows:
        r["best_C_for_method"] = r["C"] == selected_c[r["method"]]
        r["route_classifier"] = r["best_C_for_method"] and r["method"] == route_method
    log(f"[stage2] selected C: {selected_c}; Route classifier: {route_method} "
        f"({M.model_id(route_method, selected_c[route_method])})")

    # ---- persistence (CLS-07, SEL-07/08) ------------------------------------
    models_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)
    retained = {
        M.METHOD_TFIDF: M.TfidfClassifier(order, selected_c[M.METHOD_TFIDF], vec, fitted[(M.METHOD_TFIDF, selected_c[M.METHOD_TFIDF])]),
        M.METHOD_MINILM: M.EncoderClassifier(order, selected_c[M.METHOD_MINILM], enc_cfg, fitted[(M.METHOD_MINILM, selected_c[M.METHOD_MINILM])]),
    }
    to_save = {"baseline": baseline, **retained}
    for key, obj in to_save.items():
        joblib.dump(obj, models_dir / ARTIFACT_FILES[key])

    scores = pd.DataFrame(rows)[[
        "method", "model_id", "C", "feature_dim", "n_fit", "n_selection", "mean_log_loss",
        "n_iter", "converged", "best_C_for_method", "route_classifier",
    ]]
    scores.to_csv(results_dir / SELECTION_SCORES_FILE, index=False, encoding="utf-8", lineterminator="\n")
    base_df = pd.DataFrame([{
        "model_id": M.model_id("baseline"), "subset": "selection", "n": len(y_sel),
        "mean_log_loss": base_loss, "n_clipped": base_clipped, "clip_min": M.PROB_CLIP_MIN,
        "accuracy": base_acc, "predicted_category": order[int(np.argmax(baseline.proportions))],
    }])
    base_df.to_csv(results_dir / BASELINE_SCORES_FILE, index=False, encoding="utf-8", lineterminator="\n")

    # ---- reload parity (selection logits of the reloaded artifacts) ---------
    reloaded = {key: joblib.load(models_dir / ARTIFACT_FILES[key]) for key in to_save}
    if not np.array_equal(reloaded["baseline"].predict_proba(sel_texts), base_sel):
        raise M.ModelError("baseline reload parity failed")
    if not np.array_equal(reloaded[M.METHOD_TFIDF].logits(sel_texts), retained[M.METHOD_TFIDF].logits(sel_texts)):
        raise M.ModelError("TF-IDF reload parity failed")
    enc_re = reloaded[M.METHOD_MINILM]
    if not np.array_equal(enc_re.logits_from_embeddings(E_sel), retained[M.METHOD_MINILM].logits_from_embeddings(E_sel)):
        raise M.ModelError("MiniLM reload parity failed")

    # ---- inference timing for one enquiry (informational, not saved) --------
    retained[M.METHOD_MINILM].attach_encoder(encoder)
    probe = sel_texts[:1]
    for m in M.METHOD_PREFERENCE:
        retained[m].predict_proba(probe)  # warm-up
        t = time.perf_counter()
        for _ in range(20):
            retained[m].predict_proba(probe)
        timings[f"predict_one_{m}_ms"] = (time.perf_counter() - t) / 20 * 1000

    # ---- registry (MOD-01) and config.json determined (CLS-08) --------------
    lr_set = M.lr_settings()
    model_entries = {
        "baseline": {
            "model_id": M.model_id("baseline"), "description": M.model_description("baseline"),
            "method": "category_frequency_baseline",
            "fit_counts": dict(zip(order, baseline.counts.tolist())),
            "proportions": dict(zip(order, baseline.proportions.tolist())),
            "predicted_category": order[int(np.argmax(baseline.proportions))],
        },
        M.METHOD_TFIDF: {
            "model_id": M.model_id(M.METHOD_TFIDF, selected_c[M.METHOD_TFIDF]),
            "description": M.model_description(M.METHOD_TFIDF, selected_c[M.METHOD_TFIDF]),
            "method": M.METHOD_TFIDF, "C": selected_c[M.METHOD_TFIDF],
            "selection_mean_log_loss": retained_loss[M.METHOD_TFIDF],
            "tfidf": M.tfidf_settings(vec), "logistic_regression": lr_set,
        },
        M.METHOD_MINILM: {
            "model_id": M.model_id(M.METHOD_MINILM, selected_c[M.METHOD_MINILM]),
            "description": M.model_description(M.METHOD_MINILM, selected_c[M.METHOD_MINILM]),
            "method": M.METHOD_MINILM, "C": selected_c[M.METHOD_MINILM],
            "selection_mean_log_loss": retained_loss[M.METHOD_MINILM],
            "encoder": {**enc_cfg.as_dict(), "weights_sha256": weights_before},
            "logistic_regression": lr_set,
        },
    }
    for key, entry in model_entries.items():
        path = models_dir / ARTIFACT_FILES[key]
        entry.update({"artifact": _rel(path, root), "sha256": _sha256_file(path), "bytes": path.stat().st_size})
        entry["category_order"] = order

    data_files = {
        _rel(processed_dir / f"{s}.csv", root): manifest["files"][_rel(processed_dir / f"{s}.csv", root)]
        for s in STAGE2_SUBSETS
    }
    registry = {
        "stage": 2,
        "category_order": order,
        "probability_columns": "column j = category_order[j] for every probability/logit matrix",
        "models": model_entries,
        "candidates": [{k2: r[k2] for k2 in ("model_id", "method", "C", "mean_log_loss", "n_iter")} for r in rows],
        "route_classifier": {
            "method": route_method, "base_model_id": M.model_id(route_method, selected_c[route_method]),
            "note": "Temperature T is fitted in Stage 3; the Route model ID will be assigned then.",
        },
        "selection": {"metric": "mean log-loss on selection, natural log, log-softmax of logits (DEC-08)", "tie_rule": TIE_RULE},
        "training_data": {"subsets_read": list(STAGE2_SUBSETS), "sha256": data_files,
                          "assignment_sha256": manifest["assignment_sha256"]},
        "embeddings_sha256_float32": {"fit": _sha256_array(E_fit), "selection": _sha256_array(E_sel)},
        "randomness": "No stochastic step in Stage 2: TF-IDF and lbfgs are deterministic and the encoder runs in eval mode (no dropout). Project seeds (config inputs.seeds) are unused here.",
        "library_versions": library_versions(),
        "platform": f"{platform.system()} {platform.machine()}",
    }
    (models_dir / REGISTRY_FILE).write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    determined_stage2 = {
        "stage": 2,
        "category_order": order,
        "selection_metric": "mean log-loss (natural log) on the selection subset; log-softmax of logits; baseline uses probabilities clipped to [1e-15, 1] (DEC-08)",
        "tie_rule": TIE_RULE,
        "selected_C": {m: selected_c[m] for m in M.METHOD_PREFERENCE},
        "retained_models": {
            m: {"model_id": model_entries[m]["model_id"], "C": selected_c[m],
                "selection_mean_log_loss": retained_loss[m], "artifact": model_entries[m]["artifact"],
                "sha256": model_entries[m]["sha256"]}
            for m in M.METHOD_PREFERENCE
        },
        "baseline": {"model_id": model_entries["baseline"]["model_id"], "artifact": model_entries["baseline"]["artifact"],
                     "sha256": model_entries["baseline"]["sha256"], "selection_mean_log_loss": base_loss,
                     "selection_accuracy": base_acc},
        "route_classifier": {"method": route_method, "C": selected_c[route_method],
                             "base_model_id": model_entries[route_method]["model_id"],
                             "selection_mean_log_loss": retained_loss[route_method],
                             "temperature": None, "temperature_note": "fitted in Stage 3 (not yet determined)"},
        "encoder": {**enc_cfg.as_dict(), "weights_sha256": weights_before},
        "tfidf": M.tfidf_settings(vec),
        "logistic_regression": lr_set,
        "randomness": registry["randomness"],
        "artifacts": {
            "model_registry": _rel(models_dir / REGISTRY_FILE, root),
            "selection_scores": _rel(results_dir / SELECTION_SCORES_FILE, root),
            "baseline_score": _rel(results_dir / BASELINE_SCORES_FILE, root),
        },
    }
    if update_config:
        determined = {k2: v for k2, v in cfg["determined"].items() if k2 != "_note"}
        determined = {
            "_note": "Written by train_evaluate.py as decisions are made (Stages 2-4, G-FREEZE). Stage 2 (classification) is determined; later stages are not.",
            **determined,
            "classification": determined_stage2,
        }
        write_determined(config_path, determined)

    timings["total_s"] = time.perf_counter() - t_start
    log("[stage2] timings: " + json.dumps({k2: round(v, 3) for k2, v in timings.items()}))
    return {
        "determined": determined_stage2, "registry": registry, "scores": scores, "baseline": base_df,
        "timings": timings, "embeddings": {"fit": E_fit, "selection": E_sel},
    }


# --------------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, default=REPO_ROOT / "config.json")
    ap.add_argument("--stage", choices=["2", "all"], default="all",
                    help="'2' runs Stage 2 (classifiers + selection) only; 'all' runs every implemented stage (currently Stage 2)")
    args = ap.parse_args(argv)
    run_stage2(args.config)


if __name__ == "__main__":
    sys.exit(main())
