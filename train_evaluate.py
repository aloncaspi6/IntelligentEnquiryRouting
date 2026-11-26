"""Offline training and evaluation pipeline.

Implemented so far: **Stage 2 — classification models and selection** and
**Stage 3 — calibration and evaluation on the development subsets.**

    python train_evaluate.py --config config.json --stage 2
    python train_evaluate.py --config config.json --stage 3
    python train_evaluate.py --config config.json          # every implemented stage

Stage 2 reads only ``data/processed/fit.csv`` and ``selection.csv``:
  * fits the category-frequency baseline, the TF-IDF transformation and all six
    regression layers (TF-IDF / MiniLM x C in {0.1, 1, 10}) on **fit** only;
  * scores the six candidates by **selection** mean log-loss (natural log,
    log-softmax; DEC-08) and applies the DEC-07 tie rules;
  * saves the baseline and the two retained models to ``models/``, the six scores
    to ``results/selection_scores.csv``, the baseline score separately, a model
    registry, and the decisions to ``config.json`` ``determined``.

Stage 3 loads the saved Stage 2 models (hash-checked; nothing is retrained) and the
three development subsets only:
  * fits one temperature T for the Route classifier on the **calibration** logits
    (DEC-10) and chooses the review threshold on the adjusted **calibration**
    probabilities (DEC-11);
  * evaluates the four comparison entries (baseline, TF-IDF, encoder, Route) on fit,
    selection and calibration and writes ``results/metrics.csv``,
    ``results/predictions.csv``, ``results/calibration.csv`` and
    ``models/route_classifier.json``; records T and the rule in ``config.json``.

Stage 4 (``--stage 4``) reads only ``fit.csv``: one shared PCA (20 dims) on the frozen
MiniLM fit embeddings, K-means / diagonal Gaussian mixture for k in {6, 12, 18} x seeds
{0, 1, 2}, representatives, ARI stability, entropy / mutual information and the
100-shuffle test; outputs in ``models/clustering/`` and ``results/`` (DEC-36/37).

No stage opens any official test file. The frozen test evaluation (G-FREEZE) is not
implemented. The paired bootstrap and the test-mistake
selection are implemented here and unit-tested on synthetic data only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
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


# =========================================================================== Stage 3
# --------------------------------------------------------------------------- evaluation functions
DEV_SUBSETS = ("fit", "selection", "calibration")
STAGE3_SUBSETS = DEV_SUBSETS  # the only data Stage 3 may open (never the official test set)
METRICS_FILE = "metrics.csv"
PREDICTIONS_FILE = "predictions.csv"
CALIBRATION_FILE = "calibration.csv"
ROUTE_FILE = "route_classifier.json"
STAGE3_OUTPUT_FILES = (METRICS_FILE, PREDICTIONS_FILE, CALIBRATION_FILE)
# How each development subset was used upstream (none is an independent held-out set;
# only the official test set, scored at G-FREEZE, is). AMB-19 resolution.
SUBSET_ROLES = {
    "fit": "fit_training_in_sample",
    "selection": "selection_used_to_choose_C_and_route",
    "calibration": "calibration_in_sample_for_T_and_threshold",
}
# Comparison entries (MOD-02) in display order.
ENTRY_BASELINE, ENTRY_TFIDF, ENTRY_ENCODER, ENTRY_ROUTE = "baseline", "tfidf", "encoder", "route"
METHOD_TO_ENTRY = {M.METHOD_TFIDF: ENTRY_TFIDF, M.METHOD_MINILM: ENTRY_ENCODER}
# A Stage 3 rerun into the canonical outputs must reproduce the recorded decisions.
STAGE3_RERUN_T_RTOL = 1e-6


def classification_scores(y_true: np.ndarray, y_pred: np.ndarray, n_categories: int = M.N_CATEGORIES) -> dict:
    """EVAL-04. Confusion counts (rows = recorded, columns = predicted), accuracy,
    per-category precision/recall/F1 and macro-F1 (unweighted mean of the k F1 values).

    DEC-09 (approved 2026-11-26): a precision, recall or F1 whose denominator is zero is
    set to 0 (scikit-learn ``zero_division=0``); the affected categories are flagged.
    This convention applies only to these classification scores, never to review error
    or reliability-bin statistics (DEC-25)."""
    yt = np.asarray(y_true, dtype=np.int64)
    yp = np.asarray(y_pred, dtype=np.int64)
    if yt.ndim != 1 or yt.shape != yp.shape or len(yt) == 0:
        raise M.ModelError("y_true and y_pred must be equal-length non-empty vectors")
    if min(yt.min(), yp.min()) < 0 or max(yt.max(), yp.max()) >= n_categories:
        raise M.ModelError("labels must be category indices 0..k-1")
    cm = np.zeros((n_categories, n_categories), dtype=np.int64)
    np.add.at(cm, (yt, yp), 1)
    tp = np.diag(cm).astype(np.float64)
    n_pred = cm.sum(axis=0)
    support = cm.sum(axis=1)
    precision = np.divide(tp, n_pred, out=np.zeros(n_categories), where=n_pred > 0)
    recall = np.divide(tp, support, out=np.zeros(n_categories), where=support > 0)
    denom = precision + recall
    f1 = np.divide(2 * precision * recall, denom, out=np.zeros(n_categories), where=denom > 0)
    n_correct = int(tp.sum())
    return {
        "n": int(len(yt)), "n_correct": n_correct, "accuracy": n_correct / len(yt),
        "confusion": cm, "precision": precision, "recall": recall, "f1": f1,
        "support": support, "n_predicted": n_pred, "macro_f1": float(np.mean(f1)),
        "precision_zero_division": n_pred == 0, "recall_zero_division": support == 0,
    }


def reliability_bin_edges(n_bins: int = 10) -> list[float]:
    """[0, 0.1, ..., 1.0]; i / n_bins is the correctly rounded decimal (0.3 == 3/10)."""
    return [i / n_bins for i in range(n_bins + 1)]


def reliability_bins(confidence: np.ndarray, correct: np.ndarray, n_bins: int = 10) -> list[dict]:
    """REL-03: bins [0,0.1), [0.1,0.2), ..., [0.9,1.0]; only the last includes its upper
    endpoint. Per bin: count, number correct, mean confidence and fraction correct.
    Empty bins have count 0 and undefined (NaN) mean confidence / fraction correct (DEC-25)."""
    conf = np.asarray(confidence, dtype=np.float64)
    corr = np.asarray(correct, dtype=bool)
    if conf.ndim != 1 or conf.shape != corr.shape:
        raise M.ModelError("confidence and correct must be equal-length vectors")
    if not np.all(np.isfinite(conf)) or np.any(conf < 0) or np.any(conf > 1):
        raise M.ModelError("confidence values must lie in [0, 1]")
    edges = reliability_bin_edges(n_bins)
    idx = np.minimum(np.searchsorted(edges, conf, side="right") - 1, n_bins - 1)  # 1.0 -> last bin
    rows = []
    for b in range(n_bins):
        mask = idx == b
        cnt = int(mask.sum())
        rows.append({
            "bin_index": b, "bin_lower": edges[b], "bin_upper": edges[b + 1], "upper_inclusive": b == n_bins - 1,
            "count": cnt, "n_correct": int(corr[mask].sum()),
            "mean_confidence": float(conf[mask].mean()) if cnt else float("nan"),
            "fraction_correct": float(corr[mask].mean()) if cnt else float("nan"),
        })
    return rows


def per_message_log_loss_from_logits(logits: np.ndarray, y: np.ndarray) -> np.ndarray:
    """-log p_true per message (natural log, log-softmax; DEC-08)."""
    z = np.asarray(logits, dtype=np.float64)
    y = np.asarray(y, dtype=np.int64)
    if z.ndim != 2 or len(z) != len(y) or len(y) == 0:
        raise M.ModelError("logits must be (n, k) with n = len(y) > 0")
    return -M.log_softmax(z, axis=1)[np.arange(len(y)), y]


def paired_bootstrap(loss_a: np.ndarray, loss_b: np.ndarray, resamples: int = 1000, seed: int = 42,
                     percentiles: tuple[float, float] = (2.5, 97.5)) -> dict:
    """BOOT-02/03. d_i = a_i - b_i (TF-IDF loss minus encoder loss), Delta = mean(d).
    ``resamples`` times, draw n indices with replacement from
    ``numpy.random.default_rng(seed)`` (one (resamples, n) draw) and average the
    already computed d_i at those indices. Because the same indices select both
    losses, the resampling is paired. Interval = the given percentiles of the
    resampled means (numpy's default linear interpolation). Models are not refitted."""
    a = np.asarray(loss_a, dtype=np.float64)
    b = np.asarray(loss_b, dtype=np.float64)
    if a.ndim != 1 or a.shape != b.shape or len(a) == 0:
        raise M.ModelError("loss vectors must be equal-length and non-empty")
    if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
        raise M.ModelError("losses must be finite")
    if int(resamples) < 1:
        raise M.ModelError("resamples must be >= 1")
    d = a - b
    n = len(d)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(int(resamples), n))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, list(percentiles))
    return {
        "n": n, "mean_loss_a": float(a.mean()), "mean_loss_b": float(b.mean()), "delta": float(d.mean()),
        "interval_lower": float(lo), "interval_upper": float(hi), "resamples": int(resamples), "seed": int(seed),
        "percentiles": [float(p) for p in percentiles], "resampled_means": means,
        "direction": bootstrap_direction(float(lo), float(hi)),
    }


BOOTSTRAP_REQUIRED = {"resamples": 1000, "seed": 42, "percentiles": [2.5, 97.5]}  # PDF p.14


def bootstrap_text_models(tfidf_logits: np.ndarray, encoder_logits: np.ndarray, y: np.ndarray, inputs: dict) -> dict:
    """BOOT-01..04 entry point (to be run on the official test set only at G-FREEZE).
    Per-message log-loss of the two retained text classifiers from their ORIGINAL
    logits, i.e. original, uncalibrated probabilities (T = 1; deliberately no
    temperature argument); d_i = TF-IDF loss - encoder loss; 1,000 paired resamples,
    seed 42 and the 2.5th/97.5th percentiles, read from config.json ``inputs`` and
    checked against the PDF values."""
    settings = {"resamples": int(inputs["bootstrap"]["resamples"]), "seed": int(inputs["seeds"]["bootstrap"]),
                "percentiles": [float(p) for p in inputs["bootstrap"]["interval_percentiles"]]}
    if settings != BOOTSTRAP_REQUIRED:
        raise M.ModelError(f"bootstrap settings {settings} differ from the required {BOOTSTRAP_REQUIRED}")
    a = per_message_log_loss_from_logits(tfidf_logits, y)
    b = per_message_log_loss_from_logits(encoder_logits, y)
    res = paired_bootstrap(a, b, settings["resamples"], settings["seed"], tuple(settings["percentiles"]))
    res.update({"probabilities": "original (T = 1, no temperature)", "sign_convention": "TF-IDF loss minus encoder loss"})
    return res


def bootstrap_direction(lower: float, upper: float) -> str:
    """BOOT-04 with sign convention 'TF-IDF loss minus encoder loss'."""
    if lower > 0:
        return "interval wholly above zero: supports lower encoder loss"
    if upper < 0:
        return "interval wholly below zero: supports lower TF-IDF loss"
    return "interval includes zero: direction uncertain under this procedure (not evidence of equal performance)"


def misclassified_examples(predictions: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    """EVAL-06/07: up to ``limit`` misclassified rows (all if fewer), ordered by
    descending confidence and then source ID, so the most confident mistakes come
    first and the selection is deterministic. Used for the ten saved test mistakes
    at G-FREEZE and for the app's misclassified-messages list."""
    need = {"source_id", "recorded_category", "predicted_category", "confidence"}
    if not need <= set(predictions.columns):
        raise M.ModelError(f"predictions need columns {sorted(need)}")
    if int(limit) < 1:
        raise M.ModelError("limit must be >= 1")
    wrong = predictions[predictions["recorded_category"] != predictions["predicted_category"]]
    return wrong.sort_values(["confidence", "source_id"], ascending=[False, True], kind="mergesort").head(int(limit))


def _nan_to_none(obj):
    """JSON-safe copy: NaN -> null (DEC-25), numpy scalars -> Python scalars."""
    if isinstance(obj, dict):
        return {k: _nan_to_none(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_nan_to_none(v) for v in obj]
    if isinstance(obj, (np.floating, float)):
        f = float(obj)
        return None if math.isnan(f) else f
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


# --------------------------------------------------------------------------- Stage 3 guards
def check_stage3_writable(config_path: Path, cfg: dict, root: Path, results_dir: Path, out_models_dir: Path,
                          update_config: bool) -> None:
    """Refuse (before any read or write) a Stage 3 run that would write canonical
    results/models or config.json after G-FREEZE. ``update_config=True`` requires the
    config's canonical output directories. Separate output directories with
    ``update_config=False`` (reproducibility runs) are always allowed (DEC-24, DEC-35)."""
    results_dir, out_models_dir = Path(results_dir).resolve(), Path(out_models_dir).resolve()
    paths = cfg["inputs"]["paths"]
    canon = {D.repo_path(paths["models_dir"], root).resolve(), D.repo_path(paths["results_dir"], root).resolve()}
    if update_config and {results_dir, out_models_dir} != canon:
        raise OverwriteError("update_config=True requires the canonical models/results directories of this config")
    to_check = []
    if update_config or results_dir in canon or out_models_dir in canon:
        to_check.append((str(config_path), cfg))
    repo_config = REPO_ROOT / "config.json"
    if repo_config.exists() and Path(config_path).resolve() != repo_config.resolve():
        repo_cfg = D.load_config(repo_config)
        rp = repo_cfg["inputs"]["paths"]
        repo_canon = {D.repo_path(rp["models_dir"], REPO_ROOT).resolve(), D.repo_path(rp["results_dir"], REPO_ROOT).resolve()}
        if results_dir in repo_canon or out_models_dir in repo_canon:
            to_check.append((str(repo_config), repo_cfg))
    for name, c in to_check:
        if FREEZE_KEY in c["determined"]:
            raise OverwriteError(f"{name}: G-FREEZE is recorded; Stage 3 decisions and canonical results cannot be "
                                 "overwritten. Use separate output directories with update_config=False.")


def _check_stage3_rerun(existing: dict | None, temperature: float, rule: dict) -> None:
    """A rerun that updates the canonical config must reproduce the recorded T (within
    a relative 1e-6) and exactly the recorded review rule; otherwise nothing is written."""
    if not existing:
        return
    old_t = existing.get("temperature")
    old_rule = existing.get("review_rule", {})
    same_t = old_t is not None and math.isclose(float(old_t), temperature, rel_tol=STAGE3_RERUN_T_RTOL, abs_tol=0)
    same_rule = old_rule.get("type") == rule["type"] and old_rule.get("threshold") == rule["threshold"]
    if not (same_t and same_rule):
        raise OverwriteError(
            f"rerun would change recorded Stage 3 decisions (T {old_t} -> {temperature}; rule "
            f"{old_rule.get('type')}/{old_rule.get('threshold')} -> {rule['type']}/{rule['threshold']}); "
            "refusing to overwrite. Investigate, and change frozen decisions only by a documented decision (DEC-24).")


def _verify_stage2_inputs(cfg: dict, registry: dict, order: list[str]) -> dict:
    """The Stage 2 decisions in config.json agree with the saved registry."""
    det = cfg["determined"].get("classification")
    if not det:
        raise D.DataIntegrityError("config.json has no Stage 2 decisions (determined.classification); run Stage 2 first")
    if det["category_order"] != order or registry["category_order"] != order:
        raise D.DataIntegrityError("Stage 2 category order differs from data/intents.json")
    for m in M.METHOD_PREFERENCE:
        if det["retained_models"][m]["sha256"] != registry["models"][m]["sha256"]:
            raise M.ModelError(f"config.json and model_registry.json disagree on the {m} model hash")
        if det["retained_models"][m]["model_id"] != registry["models"][m]["model_id"]:
            raise M.ModelError(f"config.json and model_registry.json disagree on the {m} model ID")
    if det["baseline"]["sha256"] != registry["models"]["baseline"]["sha256"]:
        raise M.ModelError("config.json and model_registry.json disagree on the baseline hash")
    rc = det["route_classifier"]
    if rc["method"] != registry["route_classifier"]["method"] or rc["base_model_id"] != registry["route_classifier"]["base_model_id"]:
        raise M.ModelError("config.json and model_registry.json disagree on the Route classifier")
    return det


# --------------------------------------------------------------------------- Stage 3 pipeline
def run_stage3(
    config_path: Path,
    root: Path = REPO_ROOT,
    models_dir: Path | None = None,
    results_dir: Path | None = None,
    out_models_dir: Path | None = None,
    update_config: bool = True,
    verbose: bool = True,
) -> dict:
    """Stage 3. ``models_dir`` holds the saved Stage 2 models (read only);
    ``results_dir`` receives the three CSV files and ``out_models_dir`` (default:
    ``models_dir``) receives ``route_classifier.json``."""
    t_start = time.perf_counter()
    timings: dict[str, float] = {}
    log = print if verbose else (lambda *a, **k: None)

    cfg = D.load_config(config_path)
    inputs = cfg["inputs"]
    paths = inputs["paths"]
    models_dir = Path(models_dir) if models_dir else D.repo_path(paths["models_dir"], root)
    results_dir = Path(results_dir) if results_dir else D.repo_path(paths["results_dir"], root)
    out_models_dir = Path(out_models_dir) if out_models_dir else models_dir
    check_stage3_writable(config_path, cfg, root, results_dir, out_models_dir, update_config)  # before any read/write

    intents = D.load_intents(D.repo_path(paths["intents"], root))
    order = list(intents["category_order"])
    if order != inputs["category_order"]:
        raise D.DataIntegrityError("config.json category_order differs from data/intents.json")
    k = len(order)
    registry = load_registry(models_dir)
    det2 = _verify_stage2_inputs(cfg, registry, order)
    route_method = det2["route_classifier"]["method"]
    route_c = det2["route_classifier"]["C"]
    rule_in = inputs["review_rule"]
    thresholds = [float(t) for t in rule_in["thresholds"]]
    n_bins = int(inputs["reliability_bins"])

    # ---- saved Stage 2 models (hash- and order-checked; not retrained) -------
    baseline = load_model(models_dir, "baseline", order)
    clfs = {m: load_model(models_dir, m, order) for m in M.METHOD_PREFERENCE}
    if float(clfs[route_method].C) != float(route_c):
        raise M.ModelError("saved Route classifier C differs from config.json")
    t = time.perf_counter()
    encoder = M.FrozenEncoder(clfs[M.METHOD_MINILM].encoder_config)
    timings["encoder_load_s"] = time.perf_counter() - t
    if encoder.weights_sha256 != registry["models"][M.METHOD_MINILM]["encoder"]["weights_sha256"]:
        raise M.ModelError("encoder weights differ from those used in Stage 2")
    clfs[M.METHOD_MINILM].attach_encoder(encoder)

    # ---- development subsets only (official test never opened) --------------
    processed_dir = D.repo_path(paths["processed_dir"], root)
    manifest = json.loads((processed_dir / "split_manifest.json").read_text(encoding="utf-8"))
    subsets = {s: load_subset(processed_dir, s, STAGE3_SUBSETS, manifest, root) for s in STAGE3_SUBSETS}
    y = {s: M.encode_labels(df["category"], order) for s, df in subsets.items()}
    log("[stage3] " + " ".join(f"{s}={len(df)}" for s, df in subsets.items()))

    # ---- original probabilities / logits for every entry and subset ----------
    base_probs, logits, emb = {}, {m: {} for m in M.METHOD_PREFERENCE}, {}
    for s, df in subsets.items():
        texts = df["text"].tolist()
        base_probs[s] = baseline.predict_proba(texts)
        M.check_probabilities(base_probs[s])
        logits[M.METHOD_TFIDF][s] = clfs[M.METHOD_TFIDF].logits(texts)
        t = time.perf_counter()
        emb[s] = encoder.encode(texts)  # one call per subset, batch size 32 (as in Stage 2)
        timings[f"encode_{s}_s"] = time.perf_counter() - t
        M.check_unit_norm(emb[s])
        logits[M.METHOD_MINILM][s] = clfs[M.METHOD_MINILM].logits_from_embeddings(emb[s])
        for m in M.METHOD_PREFERENCE:
            M.check_probabilities(M.temperature_softmax(logits[m][s], 1.0))
    if M.state_dict_sha256(encoder.model) != encoder.weights_sha256:
        raise M.ModelError("encoder weights changed during encoding")
    # The loaded models reproduce the recorded Stage 2 selection scores.
    for m in M.METHOD_PREFERENCE:
        loss = M.mean_log_loss_from_logits(logits[m]["selection"], y["selection"])
        if abs(loss - registry["models"][m]["selection_mean_log_loss"]) > 1e-6:
            raise M.ModelError(f"{m}: selection log-loss {loss} does not reproduce Stage 2")
    base_sel_loss, _ = M.mean_log_loss_from_probs(base_probs["selection"], y["selection"])
    if abs(base_sel_loss - det2["baseline"]["selection_mean_log_loss"]) > 1e-12:
        raise M.ModelError("baseline selection log-loss does not reproduce Stage 2")

    # ---- temperature on calibration only (CAL-02/03, DEC-10) ----------------
    t = time.perf_counter()
    tfit = M.fit_temperature(logits[route_method]["calibration"], y["calibration"])
    timings["temperature_fit_s"] = time.perf_counter() - t
    T_hat = tfit.temperature
    log(f"[stage3] T={T_hat!r} (u={tfit.log_temperature!r}); calibration log-loss "
        f"{tfit.loss_at_t1!r} (T=1) -> {tfit.loss_at_optimum!r}")
    adj_probs = {s: M.temperature_softmax(logits[route_method][s], T_hat) for s in STAGE3_SUBSETS}
    for s in STAGE3_SUBSETS:  # CAL-07: predicted categories unchanged
        M.check_probabilities(adj_probs[s])
        if not np.array_equal(np.argmax(logits[route_method][s], axis=1), np.argmax(adj_probs[s], axis=1)):
            raise M.ModelError(f"temperature scaling changed a predicted category on {s}")

    # ---- review rule on adjusted calibration probabilities (RULE-01..06) ----
    cal_conf = adj_probs["calibration"].max(axis=1)
    cal_correct = np.argmax(adj_probs["calibration"], axis=1) == y["calibration"]
    cal_table = M.threshold_outcomes(cal_conf, cal_correct, thresholds)
    min_acc, max_err = int(rule_in["min_accepted"]), float(rule_in["max_error"])
    for r in cal_table:
        r["qualifies"] = M.threshold_qualifies(r["n_accepted"], r["n_wrong"], min_acc, max_err)
    rule = M.review_rule(M.select_review_threshold(cal_table, min_acc, max_err))
    log(f"[stage3] review rule: {rule}")
    if update_config:
        _check_stage3_rerun(cfg["determined"].get("calibration"), T_hat, rule)

    # ---- identifiers and run reference --------------------------------------
    route_id = M.route_model_id(route_method, route_c, T_hat)
    base_ids = {m: registry["models"][m]["model_id"] for m in M.METHOD_PREFERENCE}
    data_sha = {s: manifest["files"][_rel(processed_dir / f"{s}.csv", root)] for s in STAGE3_SUBSETS}
    run_key = {
        "stage": 3, "data_sha256": data_sha,
        "model_sha256": {key: registry["models"][key]["sha256"] for key in ARTIFACT_FILES},
        "encoder_weights_sha256": encoder.weights_sha256, "temperature": repr(T_hat), "review_rule": rule,
    }
    run_id = "dev-" + hashlib.sha256(json.dumps(run_key, sort_keys=True).encode("utf-8")).hexdigest()[:12]

    entries = [  # (entry, model_id, method, probability_version, temperature, description)
        (ENTRY_BASELINE, registry["models"]["baseline"]["model_id"], "baseline", "original", None,
         M.model_description("baseline")),
        (ENTRY_TFIDF, base_ids[M.METHOD_TFIDF], M.METHOD_TFIDF, "original", 1.0,
         M.model_description(M.METHOD_TFIDF, clfs[M.METHOD_TFIDF].C)),
        (ENTRY_ENCODER, base_ids[M.METHOD_MINILM], M.METHOD_MINILM, "original", 1.0,
         M.model_description(M.METHOD_MINILM, clfs[M.METHOD_MINILM].C)),
        (ENTRY_ROUTE, route_id, route_method, "adjusted", T_hat, M.route_model_description(route_method, route_c, T_hat)),
    ]

    def probs_and_loss(entry: str, method: str, s: str) -> tuple[np.ndarray, float, int]:
        if entry == ENTRY_BASELINE:
            loss, n_clip = M.mean_log_loss_from_probs(base_probs[s], y[s])
            return base_probs[s], loss, n_clip
        if entry == ENTRY_ROUTE:
            return adj_probs[s], M.temperature_log_loss(logits[method][s], y[s], T_hat), 0
        return M.temperature_softmax(logits[method][s], 1.0), M.mean_log_loss_from_logits(logits[method][s], y[s]), 0

    metric_rows, pred_frames, cal_rows, summary = [], [], [], {}
    prob_cols = [f"p_{c}" for c in order]
    for entry, mid, method, version, temp, desc in entries:
        for s in STAGE3_SUBSETS:
            probs, loss, n_clip = probs_and_loss(entry, method, s)
            pred = np.argmax(probs, axis=1)
            sc = classification_scores(y[s], pred, k)
            conf = probs.max(axis=1)
            common = {"run_id": run_id, "model_id": mid, "model_entry": entry, "probability_version": version,
                      "temperature": temp, "subset": s}
            summary[(entry, s)] = {"accuracy": sc["accuracy"], "macro_f1": sc["macro_f1"], "mean_log_loss": loss,
                                   "confusion": sc["confusion"], "n": sc["n"]}
            base_row = {**common, "subset_role": SUBSET_ROLES[s], "independent_held_out": False}
            metric_rows.append({**base_row, "row_type": "summary", "n": sc["n"], "n_correct": sc["n_correct"],
                                "accuracy": sc["accuracy"], "macro_f1": sc["macro_f1"], "mean_log_loss": loss,
                                "n_clipped": n_clip, "description": desc})
            for j, cat in enumerate(order):
                metric_rows.append({**base_row, "row_type": "category", "category": cat, "n": sc["n"],
                                    "n_correct": int(sc["confusion"][j, j]), "precision": sc["precision"][j],
                                    "recall": sc["recall"][j], "f1": sc["f1"][j], "support": int(sc["support"][j]),
                                    "n_predicted": int(sc["n_predicted"][j]),
                                    "precision_zero_division": bool(sc["precision_zero_division"][j]),
                                    "recall_zero_division": bool(sc["recall_zero_division"][j])})
            for i, rec in enumerate(order):
                for j, prd in enumerate(order):
                    metric_rows.append({**base_row, "row_type": "confusion", "category": rec, "predicted_category": prd,
                                        "n": sc["n"], "count": int(sc["confusion"][i, j])})
            frame = pd.DataFrame({
                **common, "source_id": subsets[s]["source_id"].to_numpy(),
                "recorded_category": subsets[s]["category"].to_numpy(),
                "predicted_category": np.array(order, dtype=object)[pred],
                "correct": pred == y[s], "confidence": conf,
                "review_status": M.apply_review_rule(conf, rule) if entry == ENTRY_ROUTE else None,
            })
            frame[prob_cols] = probs
            pred_frames.append(frame)

    # CAL-07 at the score level: Route == its base classifier in accuracy and confusion counts.
    route_entry_base = METHOD_TO_ENTRY[route_method]
    for s in STAGE3_SUBSETS:
        a, b = summary[(ENTRY_ROUTE, s)], summary[(route_entry_base, s)]
        if a["accuracy"] != b["accuracy"] or not np.array_equal(a["confusion"], b["confusion"]):
            raise M.ModelError(f"temperature scaling changed accuracy or confusion counts on {s}")

    # ---- calibration.csv: reliability bins (original and adjusted), thresholds, saved rule
    base_id = base_ids[route_method]
    for s in STAGE3_SUBSETS:
        n_s = len(y[s])
        for version, mid, entry, temp, probs in (
            ("original", base_id, route_entry_base, 1.0, M.temperature_softmax(logits[route_method][s], 1.0)),
            ("adjusted", route_id, ENTRY_ROUTE, T_hat, adj_probs[s]),
        ):
            conf = probs.max(axis=1)
            correct = np.argmax(probs, axis=1) == y[s]
            common = {"run_id": run_id, "model_id": mid, "model_entry": entry, "method": route_method,
                      "probability_version": version, "temperature": temp, "subset": s, "subset_role": SUBSET_ROLES[s],
                      "n": n_s}
            for b in reliability_bins(conf, correct, n_bins):
                cal_rows.append({**common, "row_type": "bin", **b})
            if version == "adjusted":  # review outcomes use adjusted probabilities (p.13)
                outcomes = cal_table if s == "calibration" else M.threshold_outcomes(conf, correct, thresholds)
                for r in outcomes:
                    cal_rows.append({**common, "row_type": "threshold", "threshold": r["threshold"],
                                     "n_accepted": r["n_accepted"], "n_wrong": r["n_wrong"], "n_review": r["n_review"],
                                     "coverage": r["coverage"], "error": r["error"],
                                     "qualifies": r["qualifies"] if s == "calibration" else None,
                                     "saved_rule": rule["threshold"] is not None and r["threshold"] == rule["threshold"]})
                status = M.apply_review_rule(conf, rule)
                accepted = status == M.STATUS_AUTOMATIC
                n_acc, n_wrong = int(accepted.sum()), int((accepted & ~correct).sum())
                cal_rows.append({**common, "row_type": "saved_rule", "rule_type": rule["type"],
                                 "threshold": rule["threshold"], "n_accepted": n_acc, "n_wrong": n_wrong,
                                 "n_review": n_s - n_acc, "coverage": n_acc / n_s,
                                 "error": n_wrong / n_acc if n_acc else float("nan"), "saved_rule": True})

    metrics_cols = ["run_id", "model_id", "model_entry", "probability_version", "temperature", "subset", "subset_role",
                    "independent_held_out", "row_type", "category", "predicted_category", "n", "n_correct", "accuracy",
                    "macro_f1", "mean_log_loss", "n_clipped", "precision", "recall", "f1", "support", "n_predicted",
                    "precision_zero_division", "recall_zero_division", "count", "description"]
    pred_cols = ["run_id", "model_id", "model_entry", "probability_version", "temperature", "subset", "source_id",
                 "recorded_category", "predicted_category", "correct", "confidence", "review_status", *prob_cols]
    cal_cols = ["run_id", "model_id", "model_entry", "method", "probability_version", "temperature", "subset",
                "subset_role", "row_type", "n", "bin_index", "bin_lower", "bin_upper", "upper_inclusive", "count",
                "n_correct", "mean_confidence", "fraction_correct", "threshold", "n_accepted", "n_wrong", "n_review",
                "coverage", "error", "qualifies", "saved_rule", "rule_type"]
    metrics_df = pd.DataFrame(metric_rows).reindex(columns=metrics_cols)
    pred_df = pd.concat(pred_frames, ignore_index=True)[pred_cols]
    cal_df = pd.DataFrame(cal_rows).reindex(columns=cal_cols)
    for df_, int_cols in ((metrics_df, ["n", "n_correct", "n_clipped", "support", "n_predicted", "count"]),
                          (cal_df, ["n", "bin_index", "count", "n_correct", "n_accepted", "n_wrong", "n_review"])):
        for c in int_cols:
            df_[c] = df_[c].astype("Int64")  # integer columns stay integers; missing -> empty cell

    # ---- persistence ---------------------------------------------------------
    results_dir.mkdir(parents=True, exist_ok=True)
    out_models_dir.mkdir(parents=True, exist_ok=True)
    for df_, name in ((metrics_df, METRICS_FILE), (pred_df, PREDICTIONS_FILE), (cal_df, CALIBRATION_FILE)):
        df_.to_csv(results_dir / name, index=False, encoding="utf-8", lineterminator="\n")

    rule_record = {
        **rule,
        "thresholds_tried": thresholds, "min_accepted": min_acc, "max_error": max_err,
        "comparison": "accept when largest adjusted probability >= t; qualifies when N_t >= min_accepted and "
                      "W_t / N_t <= max_error (both inclusive, DEC-11); smallest qualifying t; none -> review every enquiry",
        "selected_on": "calibration (adjusted Route probabilities)",
        "calibration_table": [{k2: r[k2] for k2 in ("threshold", "n", "n_accepted", "n_wrong", "n_review",
                                                   "coverage", "error", "qualifies")} for r in cal_table],
    }
    route_record = {
        "stage": 3,
        "route_model_id": route_id,
        "description": M.route_model_description(route_method, route_c, T_hat),
        "method": route_method, "C": route_c, "base_model_id": base_id,
        "base_artifact": registry["models"][route_method]["artifact"],
        "base_sha256": registry["models"][route_method]["sha256"],
        "temperature": T_hat,
        "temperature_fit": tfit.as_dict(),
        "review_rule": rule_record,
        "category_order": order,
        "route_procedure": "logits of the base model -> divide by T -> softmax (12 adjusted probabilities, category "
                           "order); confidence = largest adjusted probability; automatic_route iff a threshold exists "
                           "and confidence >= threshold, else needs_human_review",
        "calibration_data": {"subset": "calibration", "n": len(y["calibration"]),
                             "sha256": data_sha["calibration"], "assignment_sha256": manifest["assignment_sha256"]},
        "run_id": run_id,
        "library_versions": library_versions(),
    }
    route_path = out_models_dir / ROUTE_FILE
    route_path.write_text(json.dumps(_nan_to_none(route_record), indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                          encoding="utf-8", newline="\n")

    calibration_det = {
        "stage": 3,
        "route_model_id": route_id,
        "base_model_id": base_id, "method": route_method, "C": route_c,
        "temperature": T_hat,
        "temperature_fit": tfit.as_dict(),
        "review_rule": rule_record,
        "evaluation": {
            "run_id": run_id, "subsets": list(STAGE3_SUBSETS), "official_test": "not evaluated (G-FREEZE)",
            "subset_roles": SUBSET_ROLES,
            "zero_division": "DEC-09: precision/recall/F1 with a zero denominator = 0 (flagged in metrics.csv)",
            "undefined": "DEC-25: review error with N_t = 0 and empty-bin mean confidence / fraction correct are empty (undefined), never 0",
            "reliability_bins": f"{n_bins} bins [0,0.1), ..., [0.9,1.0]; only the last includes 1.0",
        },
        "artifacts": {
            "route_classifier": _rel(route_path, root),
            "metrics": _rel(results_dir / METRICS_FILE, root),
            "predictions": _rel(results_dir / PREDICTIONS_FILE, root),
            "calibration": _rel(results_dir / CALIBRATION_FILE, root),
        },
    }
    calibration_det = _nan_to_none(calibration_det)
    if update_config:
        determined = json.loads(json.dumps(cfg["determined"]))
        rc = determined["classification"]["route_classifier"]
        rc["temperature"] = T_hat
        rc["temperature_note"] = "fitted in Stage 3 on the calibration subset (see determined.calibration)"
        rc["route_model_id"] = route_id
        determined["calibration"] = calibration_det
        determined["_note"] = determined_note(determined)
        determined = {"_note": determined.pop("_note"), **determined}
        write_determined(config_path, determined)

    timings["total_s"] = time.perf_counter() - t_start
    log(f"[stage3] run_id={run_id}; rows: metrics={len(metrics_df)} predictions={len(pred_df)} calibration={len(cal_df)}")
    log("[stage3] timings: " + json.dumps({k2: round(v, 3) for k2, v in timings.items()}))
    return {
        "temperature_fit": tfit, "rule": rule, "calibration_table": cal_table, "run_id": run_id,
        "route_model_id": route_id, "determined": calibration_det, "summary": summary,
        "metrics": metrics_df, "predictions": pred_df, "calibration": cal_df, "timings": timings,
        "logits": logits, "labels": y,
    }


def determined_note(determined: dict) -> str:
    """``determined._note`` generated from the keys present, so that any stage's rerun
    writes the same note (stages are independent of each other's reruns)."""
    stages = [("classification", "Stage 2 (classification)"), ("calibration", "Stage 3 (calibration: T and review rule)"),
              ("clustering", "Stage 4 (clustering default)"), (FREEZE_KEY, "G-FREEZE")]
    done = [label for key, label in stages if key in determined]
    todo = [label for key, label in stages if key not in determined]
    note = "Written by train_evaluate.py as decisions are made (Stages 2-4, G-FREEZE). Determined: " + (", ".join(done) or "none")
    return note + ("; not yet determined: " + ", ".join(todo) + "." if todo else ".")


# =========================================================================== Stage 4
# --------------------------------------------------------------------------- cluster-quality functions (CQ-02..04)
STAGE4_SUBSETS = ("fit",)  # clustering uses fit messages only (CLU-02)
CLUSTER_DIR = "clustering"  # models/clustering/: shared PCA, 18 runs, registry
PCA_FILE = "pca.joblib"
CLUSTER_REGISTRY_FILE = "clustering_registry.json"
CLUSTERS_FILE = "clusters.csv"
CLUSTERING_RESULTS_FILE = "clustering_results.csv"
CLUSTERING_RUNS_FILE = "clustering_runs.csv"
SHUFFLED_MI_FILE = "shuffled_mi.csv"
CLUSTER_GROUPS_FILE = "cluster_groups.csv"
STAGE4_OUTPUT_FILES = (CLUSTERS_FILE, CLUSTERING_RESULTS_FILE, CLUSTERING_RUNS_FILE, SHUFFLED_MI_FILE, CLUSTER_GROUPS_FILE)
SEED_PAIRS = ((0, 1), (0, 2), (1, 2))
# AMB-11 / DEC-37: default chosen after inspecting the actual Stage 4 results (see SPEC DEC-37).
STAGE4_DEFAULT: tuple[str, int] | None = (M.METHOD_KMEANS, 12)
STAGE4_DEFAULT_JUSTIFICATION = (
    "Chosen 2026-11-26 after inspecting all six settings (pending independent review). K-means k=12 is the most "
    "stable setting (ARI 0.896 / 0.876 / 0.961, mean 0.911; next best Gaussian mixture k=12, 0.839, whose seed 2 "
    "disagrees at 0.759), has no empty groups (sizes 33-116), and its groups read as support themes: 9 of 12 have "
    "one recorded category for >= 85 % of members (activation, change PIN, PIN blocked, expiry, linking, US "
    "delivery time, declined payment, unrecognised payment), and the mixed ones are interpretable (a card-security "
    "group of compromised / lost / unrecognised enquiries; a 'where is my card / find my card' group). Its observed "
    "MI (1.859 nats) is far above the shuffled reference (mean 0.059, 97.5th pct 0.073). k=18 has slightly higher MI "
    "(1.919 K-means, 1.943 mixture) but lower stability (0.771, 0.672) and splits themes (e.g. PIN blocked into two "
    "groups); MI tends to grow with k, so it was not the deciding criterion. k=6 merges distinct themes (change PIN "
    "with PIN blocked; declined with unrecognised payments) and is less stable (0.768, 0.658)."
)


def contingency_table(groups: np.ndarray, labels: np.ndarray, k: int, n_categories: int) -> np.ndarray:
    """k x n_categories counts of (group, recorded category) pairs."""
    g = np.asarray(groups, dtype=np.int64)
    y = np.asarray(labels, dtype=np.int64)
    if g.ndim != 1 or g.shape != y.shape or len(g) == 0:
        raise M.ModelError("groups and labels must be equal-length non-empty vectors")
    if g.min() < 0 or g.max() >= k or y.min() < 0 or y.max() >= n_categories:
        raise M.ModelError("group or category index out of range")
    c = np.zeros((int(k), int(n_categories)), dtype=np.int64)
    np.add.at(c, (g, y), 1)
    return c


def entropy_nats(labels: np.ndarray, n_categories: int) -> float:
    """CQ-03: H(Y) = -sum_y p(y) log p(y), natural log, zero terms omitted."""
    counts = np.bincount(np.asarray(labels, dtype=np.int64), minlength=n_categories)
    p = counts[counts > 0] / counts.sum()
    return float(-np.sum(p * np.log(p)))


def mutual_information_from_contingency(c: np.ndarray) -> float:
    """CQ-03: I(G;Y) = sum_{g,y} p(g,y) log[p(g,y) / (p(g) p(y))], natural log, zero
    terms omitted; p = counts / n."""
    c = np.asarray(c, dtype=np.float64)
    n = c.sum()
    if n <= 0:
        raise M.ModelError("empty contingency table")
    p = c / n
    pg = p.sum(axis=1, keepdims=True)
    py = p.sum(axis=0, keepdims=True)
    nz = p > 0
    return float(np.sum(p[nz] * np.log(p[nz] / (pg @ py)[nz])))


def mutual_information_nats(groups: np.ndarray, labels: np.ndarray, k: int, n_categories: int) -> float:
    return mutual_information_from_contingency(contingency_table(groups, labels, k, n_categories))


def shuffled_mutual_information(groups: np.ndarray, labels: np.ndarray, k: int, n_categories: int,
                                n_shuffles: int = 100, seed: int = 42) -> np.ndarray:
    """CQ-04: groups fixed; recorded labels permuted across the fit messages
    ``n_shuffles`` times with a fresh ``numpy.random.default_rng(seed)`` (one
    ``rng.permutation(labels)`` per shuffle, in order), MI recomputed each time.
    A permutation preserves the category counts. Nothing is refitted."""
    if int(n_shuffles) < 1:
        raise M.ModelError("n_shuffles must be >= 1")
    y = np.asarray(labels, dtype=np.int64)
    rng = np.random.default_rng(seed)
    return np.array([mutual_information_nats(groups, rng.permutation(y), k, n_categories)
                     for _ in range(int(n_shuffles))])


def stability_ari(assignments_by_seed: dict[int, np.ndarray]) -> dict[str, float]:
    """CQ-02: adjusted Rand index for seed pairs (0,1), (0,2), (1,2) on the same fit
    messages in the same order, and their arithmetic mean."""
    from sklearn.metrics import adjusted_rand_score

    out = {}
    for a, b in SEED_PAIRS:
        la, lb = np.asarray(assignments_by_seed[a]), np.asarray(assignments_by_seed[b])
        if la.shape != lb.shape:
            raise M.ModelError("ARI needs assignments of the same messages")
        out[f"ari_s{a}_s{b}"] = float(adjusted_rand_score(la, lb))
    out["ari_mean"] = float(np.mean([out[f"ari_s{a}_s{b}"] for a, b in SEED_PAIRS]))
    return out


# --------------------------------------------------------------------------- Stage 4 guards
def check_stage4_writable(config_path: Path, cfg: dict, root: Path, results_dir: Path, cluster_dir: Path,
                          update_config: bool) -> None:
    """Refuse (before any read or write) canonical Stage 4 writes after G-FREEZE;
    ``update_config=True`` requires the canonical output directories. Separate output
    directories with ``update_config=False`` are always allowed (DEC-24, DEC-36)."""
    results_dir, cluster_dir = Path(results_dir).resolve(), Path(cluster_dir).resolve()
    paths = cfg["inputs"]["paths"]
    canon_results = D.repo_path(paths["results_dir"], root).resolve()
    canon_cluster = (D.repo_path(paths["models_dir"], root) / CLUSTER_DIR).resolve()
    if update_config and (results_dir, cluster_dir) != (canon_results, canon_cluster):
        raise OverwriteError("update_config=True requires the canonical results and models/clustering directories")
    to_check = []
    if update_config or results_dir == canon_results or cluster_dir == canon_cluster:
        to_check.append((str(config_path), cfg))
    repo_config = REPO_ROOT / "config.json"
    if repo_config.exists() and Path(config_path).resolve() != repo_config.resolve():
        repo_cfg = D.load_config(repo_config)
        rp = repo_cfg["inputs"]["paths"]
        if results_dir == D.repo_path(rp["results_dir"], REPO_ROOT).resolve() or \
                cluster_dir == (D.repo_path(rp["models_dir"], REPO_ROOT) / CLUSTER_DIR).resolve():
            to_check.append((str(repo_config), repo_cfg))
    for name, c in to_check:
        if FREEZE_KEY in c["determined"]:
            raise OverwriteError(f"{name}: G-FREEZE is recorded; the clustering decision and canonical results cannot "
                                 "be overwritten. Use separate output directories with update_config=False.")


def _check_stage4_rerun(existing: dict | None, default: dict | None, assignment_sha: dict) -> None:
    """A canonical rerun must reproduce the recorded default and every run's assignments."""
    if not existing:
        return
    old_default = existing.get("default")
    if old_default != default or existing.get("assignments_sha256") != assignment_sha:
        raise OverwriteError("rerun would change recorded Stage 4 decisions (default or assignments); refusing to "
                             "overwrite. Change frozen decisions only by a documented decision (DEC-24).")


# --------------------------------------------------------------------------- Stage 4 pipeline
def run_stage4(
    config_path: Path,
    root: Path = REPO_ROOT,
    models_dir: Path | None = None,
    results_dir: Path | None = None,
    cluster_dir: Path | None = None,
    update_config: bool = True,
    default: tuple[str, int] | None = "config",
    verbose: bool = True,
) -> dict:
    """Stage 4. ``models_dir`` holds the Stage 2 artifacts (read only: encoder settings
    and registry); ``cluster_dir`` (default ``models/clustering``) receives the PCA,
    the 18 clustering models and the registry; ``results_dir`` the five CSV files.
    ``default`` = "config" uses STAGE4_DEFAULT; None records no default (inspection run)."""
    t_start = time.perf_counter()
    timings: dict[str, float] = {}
    log = print if verbose else (lambda *a, **k: None)
    if default == "config":
        default = STAGE4_DEFAULT

    cfg = D.load_config(config_path)
    inputs = cfg["inputs"]
    paths = inputs["paths"]
    models_dir = Path(models_dir) if models_dir else D.repo_path(paths["models_dir"], root)
    results_dir = Path(results_dir) if results_dir else D.repo_path(paths["results_dir"], root)
    cluster_dir = Path(cluster_dir) if cluster_dir else D.repo_path(paths["models_dir"], root) / CLUSTER_DIR
    check_stage4_writable(config_path, cfg, root, results_dir, cluster_dir, update_config)  # before any read/write
    if update_config and default is None:
        raise M.ModelError("the canonical config can only be updated with a chosen default (STAGE4_DEFAULT)")

    clu_in = inputs["clustering"]
    methods = list(clu_in["methods"])
    k_values = [int(k) for k in clu_in["k_values"]]
    seeds = [int(s) for s in inputs["seeds"]["clustering"]]
    n_components = int(clu_in["pca_components"])
    n_shuffles = int(clu_in["mi_shuffles"])
    shuffle_seed = int(inputs["seeds"]["mi_shuffle"])
    if methods != list(M.CLUSTER_METHODS) or clu_in["gmm_covariance_type"] != M.GMM_SETTINGS["covariance_type"]:
        raise D.DataIntegrityError("config clustering methods/covariance differ from the implementation")
    if default is not None and (default[0] not in methods or int(default[1]) not in k_values):
        raise M.ModelError(f"default {default} is not one of the fitted method/k settings")

    intents = D.load_intents(D.repo_path(paths["intents"], root))
    order = list(intents["category_order"])
    if order != inputs["category_order"]:
        raise D.DataIntegrityError("config.json category_order differs from data/intents.json")
    n_cat = len(order)
    registry = load_registry(models_dir)
    _verify_stage2_inputs(cfg, registry, order)

    # ---- fit subset only; frozen encoder (same embeddings as Stage 2) --------
    processed_dir = D.repo_path(paths["processed_dir"], root)
    manifest = json.loads((processed_dir / "split_manifest.json").read_text(encoding="utf-8"))
    fit = load_subset(processed_dir, "fit", STAGE4_SUBSETS, manifest, root)
    source_ids = fit["source_id"].to_numpy(dtype=object)
    if len(set(source_ids)) != len(source_ids):
        raise D.DataIntegrityError("fit source IDs are not unique")
    minilm = load_model(models_dir, M.METHOD_MINILM, order)
    t = time.perf_counter()
    encoder = M.FrozenEncoder(minilm.encoder_config)
    timings["encoder_load_s"] = time.perf_counter() - t
    weights_sha = registry["models"][M.METHOD_MINILM]["encoder"]["weights_sha256"]
    if encoder.weights_sha256 != weights_sha:
        raise M.ModelError("encoder weights differ from those used in Stage 2")
    t = time.perf_counter()
    E = encoder.encode(fit["text"].tolist())  # one call, batch size 32, fit file order (as in Stage 2)
    timings["encode_fit_s"] = time.perf_counter() - t
    if E.shape != (len(fit), int(inputs["classifiers"]["encoder_dim"])):
        raise M.ModelError(f"unexpected embedding shape {E.shape}")
    M.check_unit_norm(E)
    if M.state_dict_sha256(encoder.model) != weights_sha:
        raise M.ModelError("encoder weights changed during encoding")
    emb_sha = _sha256_array(E)
    same_env = registry["library_versions"] == library_versions() and \
        registry["platform"] == f"{platform.system()} {platform.machine()}"
    emb_matches = emb_sha == registry["embeddings_sha256_float32"]["fit"]
    if same_env and not emb_matches:
        raise M.ModelError("fit embeddings differ from the Stage 2 embeddings on the reference platform")
    log(f"[stage4] fit={len(fit)} embeddings={E.shape} identical_to_stage2={emb_matches}")

    # ---- one shared PCA (fit vectors only; no labels) -------------------------
    X = M.embedding_features(E)
    pca = M.fit_pca(X, n_components)
    with M.single_threaded():
        Z = pca.transform(X)
    evr = pca.explained_variance_ratio_
    log(f"[stage4] PCA {X.shape} -> {Z.shape}; cumulative explained variance {float(evr.sum())!r}")

    # ---- 18 runs ---------------------------------------------------------------
    y = M.encode_labels(fit["category"], order)  # used only after fitting, to describe/assess groups
    runs, assign_frames, group_rows = [], [], []
    labels_by, models_by = {}, {}
    for method in methods:
        for k in k_values:
            for seed in seeds:
                rid = M.cluster_run_id(method, k, seed)
                t = time.perf_counter()
                model = M.fit_clustering(method, Z, k, seed)
                fit_s = time.perf_counter() - t
                a = M.cluster_assignments(method, model, Z)
                lab = a["labels"]
                if method == M.METHOD_KMEANS:
                    if not np.array_equal(lab, model.labels_):
                        raise M.ModelError(f"{rid}: nearest-centre assignment differs from the fitted labels")
                    score, higher = a["distance"], False
                else:
                    with M.single_threaded():
                        same = np.array_equal(lab, model.predict(Z))
                    if not same:
                        raise M.ModelError(f"{rid}: most-probable component differs from predict()")
                    M.check_probabilities(a["membership"], n_categories=k)
                    score, higher = a["membership_assigned"], True
                labels_by[(method, k, seed)] = lab
                sizes = np.bincount(lab, minlength=k)
                models_by[rid] = model  # saved only after the rerun guard (nothing is written before it)
                runs.append({
                    "run_id": rid, "method": method, "k": k, "seed": seed,
                    "converged": True,
                    "n_iter": int(model.n_iter_),
                    "objective_name": "inertia" if method == M.METHOD_KMEANS else "lower_bound (mean log-likelihood bound)",
                    "objective": float(model.inertia_ if method == M.METHOD_KMEANS else model.lower_bound_),
                    "n_empty_groups": int((sizes == 0).sum()), "min_group_size": int(sizes.min()),
                    "max_group_size": int(sizes.max()), "group_sizes": ";".join(map(str, sizes.tolist())),
                    "settings": json.dumps(M.KMEANS_SETTINGS if method == M.METHOD_KMEANS else M.GMM_SETTINGS, sort_keys=True),
                    "artifact": _rel(cluster_dir / f"{rid}.joblib", root), "sha256": None, "fit_seconds": fit_s,
                })
                frame = pd.DataFrame({"run_id": rid, "method": method, "k": k, "seed": seed, "source_id": source_ids,
                                      "cluster_id": lab,
                                      "distance_to_centre": a.get("distance"),
                                      "membership_probability": a.get("membership_assigned")})
                assign_frames.append(frame)
                # group descriptions (labels used only here, after fitting)
                cont = contingency_table(lab, y, k, n_cat)
                reps = M.select_representatives(lab, score, source_ids, k, higher_is_better=higher)
                for g in range(k):
                    top = int(np.argmax(cont[g])) if sizes[g] else None
                    group_rows.append({
                        "row_type": "group", "run_id": rid, "method": method, "k": k, "seed": seed, "cluster_id": g,
                        "size": int(sizes[g]), "empty": bool(sizes[g] == 0), "p_g": sizes[g] / len(lab),
                        "top_category": order[top] if top is not None else None,
                        "top_category_share": cont[g, top] / sizes[g] if top is not None else float("nan"),
                        **{f"n_{c}": int(cont[g, j]) for j, c in enumerate(order)},
                    })
                    for rank, i in enumerate(reps[g], start=1):
                        group_rows.append({
                            "row_type": "representative", "run_id": rid, "method": method, "k": k, "seed": seed,
                            "cluster_id": g, "size": int(sizes[g]), "rank": rank, "source_id": source_ids[i],
                            "recorded_category": order[int(y[i])],
                            "distance_to_centre": float(score[i]) if not higher else float("nan"),
                            "membership_probability": float(score[i]) if higher else float("nan"),
                        })
                log(f"[stage4] {rid:<26} n_iter={int(model.n_iter_):<3} sizes={sizes.tolist()}")

    # ---- quality: stability (all seeds), association + shuffle (seed 0) -------
    H = entropy_nats(y, n_cat)
    quality_rows, shuffle_frames = [], []
    for method in methods:
        for k in k_values:
            ari = stability_ari({s: labels_by[(method, k, s)] for s in seeds})
            lab0 = labels_by[(method, k, 0)]
            mi = mutual_information_nats(lab0, y, k, n_cat)
            sh = shuffled_mutual_information(lab0, y, k, n_cat, n_shuffles, shuffle_seed)
            lo, hi = np.percentile(sh, [2.5, 97.5])
            rid0 = M.cluster_run_id(method, k, 0)
            sizes0 = np.bincount(lab0, minlength=k)
            quality_rows.append({
                "method": method, "k": k, **{f"run_id_s{s}": M.cluster_run_id(method, k, s) for s in seeds},
                **ari, "n": len(y), "entropy_y": H, "mi_observed": mi, "mi_shuffled_mean": float(sh.mean()),
                "mi_shuffled_p2_5": float(lo), "mi_shuffled_p97_5": float(hi), "n_shuffles": n_shuffles,
                "shuffle_seed": shuffle_seed, "n_shuffled_ge_observed": int((sh >= mi).sum()),
                "mi_over_entropy": mi / H, "n_empty_groups_s0": int((sizes0 == 0).sum()),
                "min_group_size_s0": int(sizes0.min()), "max_group_size_s0": int(sizes0.max()),
                "default": default is not None and default[0] == method and int(default[1]) == k,
            })
            shuffle_frames.append(pd.DataFrame({"run_id": rid0, "method": method, "k": k, "seed": 0,
                                                "shuffle_index": np.arange(n_shuffles), "shuffle_seed": shuffle_seed,
                                                "mi_shuffled": sh, "mi_observed": mi}))
            log(f"[stage4] {method:<16} k={k:<2} ARI={[round(ari[f'ari_s{a}_s{b}'], 3) for a, b in SEED_PAIRS]} "
                f"mean={ari['ari_mean']:.3f} MI={mi:.4f} shuffled={sh.mean():.4f} [{lo:.4f}, {hi:.4f}]")

    # ---- rerun guard BEFORE any write (DEC-36(k)) -----------------------------------
    assignment_sha = {rid: hashlib.sha256(np.ascontiguousarray(lab, dtype=np.int64).tobytes()).hexdigest()
                      for rid, lab in ((M.cluster_run_id(m, k, s), l) for (m, k, s), l in labels_by.items())}
    default_rec = None if default is None else {
        "method": default[0], "k": int(default[1]), "seed": 0, "run_id": M.cluster_run_id(default[0], default[1], 0),
        "justification": STAGE4_DEFAULT_JUSTIFICATION,
    }
    if update_config:
        _check_stage4_rerun(cfg["determined"].get("clustering"), default_rec, assignment_sha)

    # ---- persistence: models, then reload parity (saved PCA and models reproduce Z and assignments)
    cluster_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)
    for r in runs:
        path = cluster_dir / f"{r['run_id']}.joblib"
        joblib.dump(M._canonical_copy(models_by[r["run_id"]]), path)
        r["sha256"] = _sha256_file(path)
    pca_path = cluster_dir / PCA_FILE
    joblib.dump(M._canonical_copy(pca), pca_path)
    with M.single_threaded():
        Z_re = joblib.load(pca_path).transform(X)
    if not np.array_equal(Z_re, Z):
        raise M.ModelError("reloaded PCA does not reproduce the representation")
    for r in runs:
        re_model = joblib.load(cluster_dir / f"{r['run_id']}.joblib")
        if not np.array_equal(M.cluster_assignments(r["method"], re_model, Z_re)["labels"], labels_by[(r["method"], r["k"], r["seed"])]):
            raise M.ModelError(f"{r['run_id']}: reloaded model does not reproduce its assignments")

    clusters_df = pd.concat(assign_frames, ignore_index=True)
    runs_df = pd.DataFrame(runs).drop(columns=["fit_seconds"])
    quality_df = pd.DataFrame(quality_rows)
    shuffle_df = pd.concat(shuffle_frames, ignore_index=True)
    group_cols = ["row_type", "run_id", "method", "k", "seed", "cluster_id", "size", "empty", "p_g", "top_category",
                  "top_category_share", *[f"n_{c}" for c in order], "rank", "source_id", "recorded_category",
                  "distance_to_centre", "membership_probability"]
    groups_df = pd.DataFrame(group_rows).reindex(columns=group_cols)
    for c in ["rank", *[f"n_{c}" for c in order]]:
        groups_df[c] = groups_df[c].astype("Int64")
    for df_, name in ((clusters_df, CLUSTERS_FILE), (quality_df, CLUSTERING_RESULTS_FILE), (runs_df, CLUSTERING_RUNS_FILE),
                      (shuffle_df, SHUFFLED_MI_FILE), (groups_df, CLUSTER_GROUPS_FILE)):
        df_.to_csv(results_dir / name, index=False, encoding="utf-8", lineterminator="\n")

    category_counts = np.bincount(y, minlength=n_cat)
    pca_record = {
        "artifact": _rel(pca_path, root), "sha256": _sha256_file(pca_path),
        "settings": {"n_components": n_components, "svd_solver": M.PCA_SVD_SOLVER, "whiten": False, "input": "float64 copy of the unit-norm float32 MiniLM embeddings of the fit subset"},
        "input_shape": list(X.shape), "output_shape": list(Z.shape),
        "explained_variance_ratio": evr.tolist(), "cumulative_explained_variance_ratio": np.cumsum(evr).tolist(),
    }
    cluster_registry = {
        "stage": 4,
        "data": {"subset": "fit", "n": len(fit), "sha256": manifest["files"][_rel(processed_dir / "fit.csv", root)],
                 "source_id_order": "fit.csv row order (same order in every run and in clusters.csv)"},
        "embeddings": {"encoder": minilm.encoder_config.as_dict(), "weights_sha256": weights_sha,
                       "sha256_float32": emb_sha, "identical_to_stage2": emb_matches, "shape": list(E.shape)},
        "pca": pca_record,
        "settings": {"kmeans": M.KMEANS_SETTINGS, "gaussian_mixture": M.GMM_SETTINGS, "k_values": k_values, "seeds": seeds,
                     "assignment": {"kmeans": "nearest centre (predict)", "gaussian_mixture": "most probable component (argmax predict_proba)"},
                     "representatives": "up to 5 per group: K-means smallest Euclidean distance to the assigned centre in PCA space; Gaussian mixture highest membership probability of the assigned component; ties by source_id"},
        "labels_use": "recorded categories are never passed to PCA or clustering; used only after fitting for counts, entropy, MI and shuffles",
        "shuffle": {"n_shuffles": n_shuffles, "seed": shuffle_seed,
                    "procedure": "per seed-0 method/k: rng = numpy.random.default_rng(42); 100 x rng.permutation(labels); groups fixed; MI recomputed (the same 100 permutations for every configuration)"},
        "category_counts_fit": dict(zip(order, category_counts.tolist())),
        "category_marginal_p_y": dict(zip(order, (category_counts / len(y)).tolist())),
        "entropy_y_nats": H,
        "runs": runs_df.to_dict("records"),
        "assignments_sha256": assignment_sha,
        "default": default_rec,
        "library_versions": library_versions(),
        "platform": f"{platform.system()} {platform.machine()}",
    }
    (cluster_dir / CLUSTER_REGISTRY_FILE).write_text(
        json.dumps(_nan_to_none(cluster_registry), indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8", newline="\n")

    clustering_det = _nan_to_none({
        "stage": 4,
        "pca": {k2: pca_record[k2] for k2 in ("artifact", "sha256", "settings")} | {
            "cumulative_explained_variance_ratio": float(np.cumsum(evr)[-1])},
        "methods": methods, "k_values": k_values, "seeds": seeds,
        "kmeans": M.KMEANS_SETTINGS, "gaussian_mixture": M.GMM_SETTINGS,
        "default": default_rec,
        "status": "pending independent review; never changed because of official test results",
        "all_settings_available": "all six method/k seed-0 runs (and seeds 1-2) are saved and selectable",
        "assignments_sha256": assignment_sha,
        "quality_summary": [{k2: r[k2] for k2 in ("method", "k", "ari_mean", "mi_observed", "mi_shuffled_mean",
                                                   "mi_shuffled_p2_5", "mi_shuffled_p97_5", "n_empty_groups_s0")}
                            for r in quality_rows],
        "entropy_y_nats": H,
        "artifacts": {"registry": _rel(cluster_dir / CLUSTER_REGISTRY_FILE, root),
                      **{n.removesuffix(".csv"): _rel(results_dir / n, root) for n in STAGE4_OUTPUT_FILES}},
    })
    if update_config:
        determined = json.loads(json.dumps(cfg["determined"]))
        determined["clustering"] = clustering_det
        determined["_note"] = determined_note(determined)
        determined = {"_note": determined.pop("_note"), **determined}
        write_determined(config_path, determined)

    timings["total_s"] = time.perf_counter() - t_start
    log(f"[stage4] rows: clusters={len(clusters_df)} runs={len(runs_df)} quality={len(quality_df)} "
        f"shuffled={len(shuffle_df)} groups={len(groups_df)}; default={default_rec and default_rec['run_id']}")
    log("[stage4] timings: " + json.dumps({k2: round(v, 3) for k2, v in timings.items()}))
    return {"Z": Z, "X": X, "pca": pca, "labels": labels_by, "y": y, "source_ids": source_ids, "runs": runs_df,
            "quality": quality_df, "shuffled": shuffle_df, "groups": groups_df, "clusters": clusters_df,
            "determined": clustering_det, "registry": cluster_registry, "timings": timings}


# --------------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, default=REPO_ROOT / "config.json")
    ap.add_argument("--stage", choices=["2", "3", "4", "all"], default="all",
                    help="'2' classifiers + selection; '3' temperature, review rule and development evaluation; "
                         "'4' PCA + clustering + group quality; 'all' runs every implemented stage (2, 3, 4)")
    args = ap.parse_args(argv)
    if args.stage == "2":
        run_stage2(args.config)
    elif args.stage == "3":
        run_stage3(args.config)
    elif args.stage == "4":
        run_stage4(args.config)
    else:
        later = downstream_decisions(D.load_config(args.config)["determined"])  # includes 'freeze'
        if later:
            print(f"[all] Stage 2 skipped: its canonical artifacts are protected because later decisions exist "
                  f"({later}; DEC-34). Stage 3 reuses the saved Stage 2 models after checking their hashes.")
        else:
            run_stage2(args.config)
        run_stage3(args.config)
        run_stage4(args.config)


if __name__ == "__main__":
    sys.exit(main())
