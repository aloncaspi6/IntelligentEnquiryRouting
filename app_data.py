"""Data layer of the Streamlit application (Stage 5).

Pure functions (no Streamlit import) that load the saved, frozen artifacts and turn them
into the tables the screens display and export. Nothing here trains, refits,
recalibrates, selects thresholds, reruns clustering or recomputes evaluation statistics:
every score comes from the saved result files written by ``train_evaluate.py``. The only
computation on new data is Route inference for a pasted enquiry, which reuses the frozen
model, temperature and review rule through the existing ``models`` functions.

Official test rows are displayed only by the Compare-models helpers. The Data-overview
loader refuses the official test subset before opening any file (AMB-06).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

import data as D
import models as M
import train_evaluate as T

REPO_ROOT = D.REPO_ROOT
DEV_SUBSETS = ("fit", "selection", "calibration")
ALL_DEV = "all_development"
LABELLED_SUBSETS = (*DEV_SUBSETS, "test")
SUBSET_LABELS = {
    "fit": "Fit (training)",
    "selection": "Selection",
    "calibration": "Calibration",
    ALL_DEV: "All development subsets",
    "test": "Official test (held out)",
}
SUBSET_ROLES = {
    "fit": "Used to train every classifier and to fit the message groups. Scores here are in-sample.",
    "selection": "Used only to choose C for each method and the Route classifier.",
    "calibration": "Used only to fit the temperature T and choose the review threshold. Route scores here are in-sample for T and the threshold.",
    ALL_DEV: "Fit, selection and calibration together (1,530 training messages). Official test data is not shown on this screen.",
    "test": "Independent official test set, evaluated once after every decision was frozen (G-FREEZE). Nothing was tuned on it.",
}
ENTRY_ORDER = ("baseline", "tfidf", "encoder", "route")
ENTRY_LABELS = {  # PDF p.7 display descriptions
    "baseline": "Category-frequency baseline",
    "tfidf": "TF-IDF classifier",
    "encoder": "Encoder classifier",
    "route": "Route classifier",
}
METHOD_LABELS = {"kmeans": "K-means", "gaussian_mixture": "Gaussian mixture"}
STATUS_LABELS = {M.STATUS_AUTOMATIC: "Automatic route", M.STATUS_REVIEW: "Needs human review"}


class AppDataError(RuntimeError):
    """Invalid request to the data layer (e.g. official test data on Data overview)."""


class EmptyEnquiryError(ValueError):
    """The pasted enquiry is empty or whitespace only."""


class EnquiryTooLongError(ValueError):
    """The enquiry has more tokens than the encoder reads, so it was not classified."""

    def __init__(self, n_tokens: int, max_tokens: int):
        self.n_tokens, self.max_tokens = int(n_tokens), int(max_tokens)
        super().__init__(
            f"This message is too long to classify: it has {self.n_tokens} tokens and the classifier reads at most "
            f"{self.max_tokens}, so the end of the message would be ignored. Nothing was classified. Please enter only "
            "the customer's latest request, on its own.")


DOMINANT_SHARE = 0.85  # a group "reads as one theme" when one recorded category has at least this share
UNDEFINED = "Undefined"  # display text for undefined statistics (DEC-25); data and CSV keep missing values


_Q = ["ARI seeds 0-1", "ARI seeds 0-2", "ARI seeds 1-2", "mean ARI", "H(Y) (nats)", "observed MI (nats)",
      "shuffled MI mean", "shuffled 2.5%", "shuffled 97.5%"]
FORMATS = {  # display formats per table (the exported CSV keeps the raw values)
    "counts": {"share": "{:.1%}"},
    "lengths": {k: "{:.1f}" for k in ("mean", "median", "min", "p5", "p95", "max")},
    "messages": {}, "duplicates": {}, "impact": {},
    "probabilities": {"probability": "{:.4f}"},
    "groups": {"share_of_group": "{:.1%}"},
    "representatives": {"distance_to_centre": "{:.4f}", "membership_probability": "{:.4f}"},
    "quality": {k: "{:.4f}" for k in _Q},
    "per_category": {k: "{:.3f}" for k in ("precision", "recall", "f1")},
    "mistakes": {"confidence": "{:.3f}"},
    "selection": {"C": "{:g}", "selection_mean_log_loss": "{:.4f}"},
    "bins": {"mean_confidence": "{:.3f}", "fraction_correct": "{:.3f}"},
    "thresholds": {"threshold": "{:g}", "coverage": "{:.3f}", "error": "{:.3f}"},
    "review": {"threshold": "{:g}", "coverage": "{:.4f}", "error_auto": "{:.4f}", "accuracy_auto": "{:.4f}"},
}


def display_frame(df: pd.DataFrame, formats: dict | None = None) -> pd.DataFrame:
    """The copy of a table that is shown on screen: formatted numbers as text and
    "Undefined" for missing values (DEC-25). The original DataFrame, which the CSV
    download exports, is not changed (missing values stay empty cells)."""
    formats = formats or {}
    out = df.copy()
    for col in out.columns:
        fmt = formats.get(col)
        values = out[col]
        if fmt is not None:
            out[col] = [UNDEFINED if pd.isna(v) else fmt.format(v) for v in values]
        elif values.dtype.kind == "f" and values.isna().any():
            out[col] = [UNDEFINED if pd.isna(v) else v for v in values]
    return out


def text_reader_options(df: pd.DataFrame, names: dict) -> list[tuple[str, str]]:
    """(source_id, label) pairs for the "Read full message" selector of a table that
    holds message text; the label uses the readable category name."""
    cat_col = next((c for c in ("recorded_category", "category") if c in df.columns), None)
    return [(sid, f"{sid} — {names.get(cat, cat)}" if cat_col else sid)
            for sid, cat in zip(df["source_id"], df[cat_col] if cat_col else [None] * len(df))]


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """The exact bytes offered by every download button (UTF-8, no index)."""
    return df.to_csv(index=False, encoding="utf-8", lineterminator="\n").encode("utf-8")


# --------------------------------------------------------------------------- context
def load_context(root: Path = REPO_ROOT) -> dict:
    """Configuration, frozen decisions, category names and model descriptions."""
    cfg = D.load_config(root / "config.json")
    intents = json.loads((root / cfg["inputs"]["paths"]["intents"]).read_text(encoding="utf-8"))
    order = list(intents["category_order"])
    names = {it["label"]: it["name"] for it in intents["intents"]}
    definitions = {it["label"]: it["definition"] for it in intents["intents"]}
    models_dir = root / cfg["inputs"]["paths"]["models_dir"]
    route = json.loads((models_dir / T.ROUTE_FILE).read_text(encoding="utf-8"))
    registry = T.load_registry(models_dir)
    det = cfg["determined"]
    return {
        "root": root, "config": cfg, "order": order, "names": names, "definitions": definitions,
        "route": route, "registry": registry, "classification": det["classification"],
        "calibration": det["calibration"], "clustering": det["clustering"], "frozen": T.FREEZE_KEY in det,
    }


def frozen_state(root: Path = REPO_ROOT) -> tuple[bool, str]:
    """(ok, message) from the G-FREEZE verification (read-only hashing)."""
    try:
        T.verify_freeze(root / "config.json", root)
        return True, "Frozen state verified (G-FREEZE hashes match)"
    except T.FreezeError as exc:
        return False, str(exc)


def display_name(label: str, names: dict) -> str:
    return names.get(label, label)


# --------------------------------------------------------------------------- Screen 1: Data overview
def load_dev_subset(name: str, root: Path = REPO_ROOT) -> pd.DataFrame:
    """A development subset (or all three) with text lengths. Refuses the official test
    subset, and any other name, before opening a file (AMB-06)."""
    if name == ALL_DEV:
        return pd.concat([load_dev_subset(s, root) for s in DEV_SUBSETS], ignore_index=True)
    if name not in DEV_SUBSETS:
        raise AppDataError(f"Data overview shows development subsets only (fit, selection, calibration); got {name!r}")
    df = D.read_processed_csv(root / "data" / "processed" / f"{name}.csv")
    return df.assign(n_chars=df["text"].str.len(), n_words=df["text"].str.split().str.len())


def category_counts(df: pd.DataFrame, order: list[str], names: dict) -> pd.DataFrame:
    counts = df["category"].value_counts().reindex(order, fill_value=0)
    return pd.DataFrame({"category_name": [names[c] for c in order], "messages": counts.to_numpy(),
                         "share": counts.to_numpy() / max(len(df), 1), "category": order})


def length_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Characters and words: n, mean, median, min, 5th percentile, 95th percentile, max."""
    rows = []
    for unit, col in (("characters", "n_chars"), ("words", "n_words")):
        v = df[col].to_numpy(dtype=float)
        rows.append({"unit": unit, "n": len(v), "mean": float(v.mean()) if len(v) else float("nan"),
                     "median": float(np.median(v)) if len(v) else float("nan"),
                     "min": float(v.min()) if len(v) else float("nan"),
                     "p5": float(np.percentile(v, 5)) if len(v) else float("nan"),
                     "p95": float(np.percentile(v, 95)) if len(v) else float("nan"),
                     "max": float(v.max()) if len(v) else float("nan")})
    return pd.DataFrame(rows)


def messages_table(df: pd.DataFrame, names: dict, category: str | None = None) -> pd.DataFrame:
    sub = df if category is None else df[df["category"] == category]
    return pd.DataFrame({
        "source_id": sub["source_id"].to_numpy(), "category_name": sub["category"].map(names).to_numpy(),
        "text": sub["text"].to_numpy(), "characters": sub["n_chars"].to_numpy(), "words": sub["n_words"].to_numpy(),
        "subset": sub["subset"].to_numpy(), "category": sub["category"].to_numpy(),
        "duplicate_group": sub["dup_group"].to_numpy(), "duplicate_group_size": sub["dup_group_size"].to_numpy(),
    })


def duplicate_summary(root: Path = REPO_ROOT) -> dict:
    """Training duplicate and exclusion facts saved in Stage 1 (DATA-12, DATA-13, DATA-20)."""
    proc = root / "data" / "processed"
    split = json.loads((proc / "split_manifest.json").read_text(encoding="utf-8"))
    overview = json.loads((root / "results" / "stage1a" / "train_overview.json").read_text(encoding="utf-8"))
    impact = pd.read_csv(proc / "exclusion_impact.csv")
    conflicts = pd.read_csv(proc / "excluded_conflicts.csv")
    groups = pd.DataFrame([{"duplicate_group": g["dup_group"], "category": g["category"], "subset": g["subset"],
                            "source_ids": "; ".join(g["source_ids"]), "size": len(g["source_ids"])}
                           for g in split["duplicate_groups"]])
    return {"impact": impact, "conflicts": conflicts, "groups": groups, "train_duplicates": overview["duplicates"],
            "normalisation": overview["normalisation"], "counts": split["counts"]}


# --------------------------------------------------------------------------- Screen 2: Route an enquiry
def route_decision(probs: np.ndarray, rule: dict, order: list[str], names: dict) -> dict:
    """Suggested category, confidence, status (frozen rule) and top three from 12 adjusted
    probabilities in the frozen category order."""
    p = np.asarray(probs, dtype=np.float64)
    M.check_probabilities(p[None, :], n_categories=len(order))
    top = np.argsort(-p, kind="stable")[:3]
    j = int(top[0])
    status = str(M.apply_review_rule(p[j], rule)[0])
    return {
        "suggested_category": order[j], "suggested_name": names[order[j]], "confidence": float(p[j]),
        "status": status, "status_label": STATUS_LABELS[status],
        "top3": [(order[i], names[order[i]], float(p[i])) for i in top],
        "probabilities": dict(zip(order, p.tolist())),
    }


@dataclass
class RouteService:
    """The saved Route classifier: frozen MiniLM encoder + retained LR + saved temperature
    + saved review rule, all read from the saved artifacts (nothing hard-coded)."""

    root: Path = REPO_ROOT

    def __post_init__(self):
        ctx = load_context(self.root)
        self.order, self.names = ctx["order"], ctx["names"]
        rc, cal, route = ctx["classification"]["route_classifier"], ctx["calibration"], ctx["route"]
        if not (rc["temperature"] == cal["temperature"] == route["temperature"]):
            raise AppDataError("saved temperatures disagree between config.json and route_classifier.json")
        if cal["review_rule"]["type"] != route["review_rule"]["type"] or cal["review_rule"]["threshold"] != route["review_rule"]["threshold"]:
            raise AppDataError("saved review rules disagree between config.json and route_classifier.json")
        self.method = route["method"]
        self.temperature = float(route["temperature"])
        self.rule = {"type": route["review_rule"]["type"], "threshold": route["review_rule"]["threshold"]}
        self.model_id = route["route_model_id"]
        self.description = route["description"]
        self.base_model_id = route["base_model_id"]
        self.C = route["C"]
        models_dir = self.root / ctx["config"]["inputs"]["paths"]["models_dir"]
        self.classifier = T.load_model(models_dir, self.method, self.order)  # hash- and order-checked

    def rule_text(self) -> str:
        if self.rule["type"] == M.RULE_REVIEW_ALL:
            return "Review every enquiry (no threshold qualified on calibration)"
        return f"Automatic route if the largest adjusted probability is at least {self.rule['threshold']:g}; otherwise human review"

    def check_length(self, text: str) -> None:
        """Refuse a message the encoder could read only in part. TF-IDF has no input limit."""
        if self.method != M.METHOD_MINILM:
            return
        encoder = self.classifier.encoder
        n_tokens, limit = encoder.count_tokens(text), encoder.max_tokens
        if n_tokens > limit:
            raise EnquiryTooLongError(n_tokens, limit)

    def route(self, text: str) -> dict:
        if text is None or not str(text).strip():
            raise EmptyEnquiryError("Please enter an enquiry to route.")
        self.check_length(text)  # before any inference: the encoder would silently ignore the end of the message
        logits = self.classifier.logits([text])
        probs = M.temperature_softmax(logits, self.temperature)[0]
        out = route_decision(probs, self.rule, self.order, self.names)
        out.update({"text": text, "model_id": self.model_id, "temperature": self.temperature,
                    "rule_type": self.rule["type"], "threshold": self.rule["threshold"]})
        return out


def route_export_frame(result: dict, order: list[str]) -> pd.DataFrame:
    """One-row CSV export of a routed enquiry, including the submitted text (MOD-10)."""
    row = {"text": result["text"], "suggested_category": result["suggested_category"],
           "suggested_category_name": result["suggested_name"], "confidence": result["confidence"],
           "status": result["status"], "model_id": result["model_id"], "temperature": result["temperature"],
           "rule_type": result["rule_type"], "threshold": result["threshold"]}
    for i, (label, _name, p) in enumerate(result["top3"], start=1):
        row[f"top{i}_category"], row[f"top{i}_probability"] = label, p
    for c in order:
        row[f"p_{c}"] = result["probabilities"][c]
    return pd.DataFrame([row])


def probability_table(result: dict, order: list[str], names: dict) -> pd.DataFrame:
    return pd.DataFrame({"category_name": [names[c] for c in order],
                         "probability": [result["probabilities"][c] for c in order], "category": order})


# --------------------------------------------------------------------------- Screen 3: Explore request groups
def load_clustering(root: Path = REPO_ROOT) -> dict:
    r = root / "results"
    return {
        "quality": pd.read_csv(r / T.CLUSTERING_RESULTS_FILE),
        "groups": pd.read_csv(r / T.CLUSTER_GROUPS_FILE),
        "shuffled": pd.read_csv(r / T.SHUFFLED_MI_FILE),
        "runs": pd.read_csv(r / T.CLUSTERING_RUNS_FILE),
        "fit_text": D.read_processed_csv(root / "data" / "processed" / "fit.csv").set_index("source_id")["text"],
    }


def group_list(groups: pd.DataFrame, method: str, k: int, names: dict) -> pd.DataFrame:
    """Saved seed-0 groups for method/k (CLU-08, CLU-09)."""
    g = groups[(groups["row_type"] == "group") & (groups["method"] == method) & (groups["k"] == k) & (groups["seed"] == 0)]
    if len(g) != k:
        raise AppDataError(f"saved seed-0 run for {method}, k={k} not found")
    return pd.DataFrame({
        "group": g["cluster_id"].astype(int).to_numpy(), "size": g["size"].astype(int).to_numpy(),
        "empty": g["empty"].astype(bool).to_numpy(),
        "largest_recorded_category": [names.get(c, "—") if isinstance(c, str) else "— (empty group)" for c in g["top_category"]],
        "share_of_group": g["top_category_share"].to_numpy(),
    })


def dominant_groups(groups: pd.DataFrame, method: str, k: int, order: list[str], min_share: float = DOMINANT_SHARE) -> dict:
    """How many saved seed-0 groups have one recorded category for at least ``min_share`` of their
    members, computed from the saved group sizes and category counts (never from a stored text)."""
    g = groups[(groups["row_type"] == "group") & (groups["method"] == method) & (groups["k"] == k) & (groups["seed"] == 0)]
    if len(g) != k:
        raise AppDataError(f"saved seed-0 run for {method}, k={k} not found")
    counts = g[[f"n_{c}" for c in order]].to_numpy(dtype=float)
    size = g["size"].to_numpy(dtype=float)
    if not np.array_equal(counts.sum(axis=1), size):
        raise AppDataError(f"saved category counts and group sizes disagree for {method}, k={k}")
    share = np.divide(counts.max(axis=1), size, out=np.zeros(len(g)), where=size > 0)  # an empty group is never dominated
    rows = [{"group": int(cid), "category": order[int(j)], "share": float(s)}
            for cid, j, s in zip(g["cluster_id"], counts.argmax(axis=1), share) if s >= min_share]
    return {"count": len(rows), "k": int(k), "min_share": min_share, "groups": rows,
            "min_size": int(size.min()), "max_size": int(size.max()), "n_empty": int((size == 0).sum())}


def group_detail(groups: pd.DataFrame, fit_text: pd.Series, method: str, k: int, cluster_id: int,
                 order: list[str], names: dict) -> dict:
    """Size, recorded-category counts and the saved representatives (with original text)
    of one seed-0 group. Empty groups and groups with fewer than five members are
    returned as saved (CLU-10)."""
    sel = (groups["method"] == method) & (groups["k"] == k) & (groups["seed"] == 0) & (groups["cluster_id"] == cluster_id)
    head = groups[sel & (groups["row_type"] == "group")]
    if len(head) != 1:
        raise AppDataError(f"group {cluster_id} not found for {method}, k={k}")
    h = head.iloc[0]
    counts = pd.DataFrame({"category": order, "category_name": [names[c] for c in order],
                           "messages": [int(h[f"n_{c}"]) for c in order]})
    reps = groups[sel & (groups["row_type"] == "representative")].sort_values("rank")
    score_col = "distance_to_centre" if method == M.METHOD_KMEANS else "membership_probability"
    rep_df = pd.DataFrame({
        "rank": reps["rank"].astype(int).to_numpy(), "source_id": reps["source_id"].to_numpy(),
        "recorded_category": reps["recorded_category"].to_numpy(),
        "recorded_category_name": reps["recorded_category"].map(names).to_numpy(),
        score_col: reps[score_col].to_numpy(),
        "text": [fit_text.get(s, "") for s in reps["source_id"]],
    })
    return {"size": int(h["size"]), "empty": bool(h["empty"]), "counts": counts, "representatives": rep_df,
            "score_column": score_col}


def quality_table(quality: pd.DataFrame) -> pd.DataFrame:
    """Six method/k rows (CQ-07)."""
    q = quality.copy()
    return pd.DataFrame({
        "method": q["method"].map(METHOD_LABELS), "k": q["k"].astype(int),
        "ARI seeds 0-1": q["ari_s0_s1"], "ARI seeds 0-2": q["ari_s0_s2"], "ARI seeds 1-2": q["ari_s1_s2"],
        "mean ARI": q["ari_mean"], "H(Y) (nats)": q["entropy_y"], "observed MI (nats)": q["mi_observed"],
        "shuffled MI mean": q["mi_shuffled_mean"], "shuffled 2.5%": q["mi_shuffled_p2_5"],
        "shuffled 97.5%": q["mi_shuffled_p97_5"], "default": q["default"].astype(bool),
    })


def shuffled_mi(shuffled: pd.DataFrame, method: str, k: int) -> tuple[np.ndarray, float]:
    s = shuffled[(shuffled["method"] == method) & (shuffled["k"] == k)].sort_values("shuffle_index")
    if len(s) != 100:
        raise AppDataError(f"expected 100 shuffled MI values for {method}, k={k}")
    return s["mi_shuffled"].to_numpy(), float(s["mi_observed"].iloc[0])


# --------------------------------------------------------------------------- Screen 4: Compare models
def load_results(root: Path = REPO_ROOT) -> dict:
    """Saved evaluation results (development and official test rows) and message texts."""
    r, proc = root / "results", root / "data" / "processed"
    texts = pd.concat([D.read_processed_csv(proc / f"{s}.csv")[["source_id", "text"]] for s in DEV_SUBSETS], ignore_index=True)
    test_path = proc / T.TEST_FILE
    if test_path.exists():
        texts = pd.concat([texts, D.read_processed_csv(test_path)[["source_id", "text"]]], ignore_index=True)
    return {
        "metrics": pd.read_csv(r / T.METRICS_FILE),
        "predictions": pd.read_csv(r / T.PREDICTIONS_FILE),
        "calibration": pd.read_csv(r / T.CALIBRATION_FILE),
        "selection": pd.read_csv(r / T.SELECTION_SCORES_FILE),
        "review": pd.read_csv(r / T.REVIEW_OUTCOMES_FILE) if (r / T.REVIEW_OUTCOMES_FILE).exists() else None,
        "bootstrap": pd.read_csv(r / T.BOOTSTRAP_FILE) if (r / T.BOOTSTRAP_FILE).exists() else None,
        "bootstrap_resamples": pd.read_csv(r / T.BOOTSTRAP_RESAMPLES_FILE) if (r / T.BOOTSTRAP_RESAMPLES_FILE).exists() else None,
        "texts": texts.set_index("source_id")["text"],
    }


def available_subsets(metrics: pd.DataFrame) -> list[str]:
    return [s for s in LABELLED_SUBSETS if s in set(metrics["subset"])]


def _metric_rows(metrics: pd.DataFrame, entry: str, subset: str) -> pd.DataFrame:
    rows = metrics[(metrics["model_entry"] == entry) & (metrics["subset"] == subset)]
    if rows.empty:
        raise AppDataError(f"no saved results for {entry} on {subset}")
    return rows


def score_summary(metrics: pd.DataFrame, entry: str, subset: str) -> dict:
    s = _metric_rows(metrics, entry, subset)
    row = s[s["row_type"] == "summary"].iloc[0]
    return {"model_id": row["model_id"], "description": row["description"], "n": int(row["n"]),
            "accuracy": float(row["accuracy"]), "macro_f1": float(row["macro_f1"]),
            "mean_log_loss": float(row["mean_log_loss"]), "run_id": row["run_id"],
            "subset_role": row["subset_role"], "independent": bool(row["independent_held_out"]),
            "probability_version": row["probability_version"],
            "temperature": None if pd.isna(row["temperature"]) else float(row["temperature"])}


def per_category_table(metrics: pd.DataFrame, entry: str, subset: str, names: dict) -> pd.DataFrame:
    s = _metric_rows(metrics, entry, subset)
    c = s[s["row_type"] == "category"]
    return pd.DataFrame({
        "category_name": c["category"].map(names).to_numpy(),
        "precision": c["precision"].to_numpy(), "recall": c["recall"].to_numpy(), "f1": c["f1"].to_numpy(),
        "support": c["support"].astype(int).to_numpy(), "predicted": c["n_predicted"].astype(int).to_numpy(),
        "precision_zero_division": c["precision_zero_division"].astype(bool).to_numpy(), "category": c["category"].to_numpy(),
    })


def confusion_table(metrics: pd.DataFrame, entry: str, subset: str, order: list[str], names: dict) -> pd.DataFrame:
    """12 x 12 counts: rows = recorded category, columns = predicted category (EVAL-05)."""
    s = _metric_rows(metrics, entry, subset)
    c = s[s["row_type"] == "confusion"]
    mat = (c.pivot(index="category", columns="predicted_category", values="count")
            .reindex(index=order, columns=order).fillna(0).astype(int))
    mat.index = [names[x] for x in order]
    mat.columns = [names[x] for x in order]
    mat.index.name = "recorded \\ predicted"
    return mat


def misclassified_table(results: dict, entry: str, subset: str, names: dict, limit: int = 10) -> pd.DataFrame:
    """Up to ten saved misclassified messages, by the documented ranking (descending
    confidence, then source ID; DEC-35(k)(5))."""
    p = results["predictions"]
    sel = p[(p["model_entry"] == entry) & (p["subset"] == subset)]
    wrong = T.misclassified_examples(sel, limit=limit)
    return pd.DataFrame({
        "source_id": wrong["source_id"].to_numpy(),
        "recorded_category_name": wrong["recorded_category"].map(names).to_numpy(),
        "predicted_category_name": wrong["predicted_category"].map(names).to_numpy(),
        "confidence": wrong["confidence"].to_numpy(),
        "text": [results["texts"].get(s, "") for s in wrong["source_id"]],
        "recorded_category": wrong["recorded_category"].to_numpy(),
        "predicted_category": wrong["predicted_category"].to_numpy(),
    })


def selection_table(selection: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "method": selection["method"].map({"tfidf": "TF-IDF", "minilm": "Encoder (MiniLM)"}),
        "model_id": selection["model_id"], "C": selection["C"],
        "selection_mean_log_loss": selection["mean_log_loss"],
        "retained_C_for_method": selection["best_C_for_method"].astype(bool),
        "chosen_for_route": selection["route_classifier"].astype(bool),
    })


def saved_settings(ctx: dict) -> dict:
    rc, cal = ctx["classification"]["route_classifier"], ctx["calibration"]
    rule = cal["review_rule"]
    return {"method": rc["method"], "base_model_id": rc["base_model_id"], "C": rc["C"],
            "temperature": cal["temperature"], "route_model_id": cal["route_model_id"],
            "rule": "review every enquiry" if rule["type"] == M.RULE_REVIEW_ALL else f"threshold t = {rule['threshold']:g}",
            "rule_type": rule["type"], "threshold": rule["threshold"]}


def reliability_table(calibration: pd.DataFrame, subset: str, version: str) -> pd.DataFrame:
    """The ten saved bins for the chosen classifier (REL-03); empty bins keep undefined values."""
    b = calibration[(calibration["subset"] == subset) & (calibration["row_type"] == "bin")
                    & (calibration["probability_version"] == version)].sort_values("bin_index")
    if len(b) != 10:
        raise AppDataError(f"expected 10 reliability bins for {subset}/{version}")
    return pd.DataFrame({
        "bin": [f"[{lo:.1f}, {hi:.1f}{']' if inc else ')'}" for lo, hi, inc in zip(b["bin_lower"], b["bin_upper"], b["upper_inclusive"].astype(bool))],
        "count": b["count"].astype(int).to_numpy(), "correct": b["n_correct"].astype(int).to_numpy(),
        "mean_confidence": b["mean_confidence"].to_numpy(), "fraction_correct": b["fraction_correct"].to_numpy(),
    })


def threshold_table(calibration: pd.DataFrame, subset: str) -> pd.DataFrame:
    """Five saved threshold rows (adjusted probabilities). `qualifies` is defined only for
    calibration, where the rule was chosen."""
    t = calibration[(calibration["subset"] == subset) & (calibration["row_type"] == "threshold")].sort_values("threshold")
    out = pd.DataFrame({
        "threshold": t["threshold"].to_numpy(), "n": t["n"].astype(int).to_numpy(),
        "accepted": t["n_accepted"].astype(int).to_numpy(), "wrong_accepted": t["n_wrong"].astype(int).to_numpy(),
        "review_required": t["n_review"].astype(int).to_numpy(), "coverage": t["coverage"].to_numpy(),
        "error": t["error"].to_numpy(), "saved_rule": t["saved_rule"].astype(bool).to_numpy(),
    })
    if subset == "calibration":
        out["qualifies"] = t["qualifies"].astype(bool).to_numpy()
    return out


def saved_rule_outcome(calibration: pd.DataFrame, subset: str) -> dict:
    r = calibration[(calibration["subset"] == subset) & (calibration["row_type"] == "saved_rule")].iloc[0]
    return {"rule_type": r["rule_type"], "threshold": None if pd.isna(r["threshold"]) else float(r["threshold"]),
            "n": int(r["n"]), "accepted": int(r["n_accepted"]), "review_required": int(r["n_review"]),
            "wrong_accepted": int(r["n_wrong"]), "coverage": float(r["coverage"]),
            "error": float(r["error"]) if not pd.isna(r["error"]) else float("nan")}


def review_outcomes_table(review: pd.DataFrame | None) -> pd.DataFrame | None:
    if review is None:
        return None
    return review[["subset", "n", "n_auto_routed", "n_review_required", "n_correct_auto", "n_wrong_auto", "coverage",
                   "error_auto", "accuracy_auto", "n_classifier_mistakes", "n_mistakes_caught_by_review",
                   "n_correct_sent_to_review", "role"]].copy()


def bootstrap_summary(results: dict) -> dict | None:
    """The fixed saved official-test bootstrap (independent of every selector)."""
    b = results["bootstrap"]
    if b is None:
        return None
    row = b.iloc[0]
    return {"table": b.copy(), "row": row.to_dict(),
            "resamples": results["bootstrap_resamples"]["mean_difference"].to_numpy()}
