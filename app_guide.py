"""Post-evaluation usability revision (2026-12-09): plain-language help texts, readable
column headings, the confusion-matrix legend, the misclassified-message filter, the
duplicate/exclusion summary and the data-role descriptions.

This module only re-arranges values that ``app_data`` already reads from the saved,
frozen artifacts; it computes no new statistic, trains nothing and opens no official
test file. It is kept apart from ``app_data`` on purpose: ``app_data.py`` is part of the
agent's fingerprinted code (``agent_evaluation.CODE_FILES``), and this revision does not
change the agent, its tools or its evaluation conditions. No Streamlit import, so every
function can be checked directly.
"""

from __future__ import annotations

import html
import re

import numpy as np
import pandas as pd

import app_data as A

ANY = "__any__"  # filter value: any category

# --------------------------------------------------------------------------- short explanations
HELP = {
    "accuracy": "Share of messages whose predicted category equals the recorded one.",
    "precision": "Of the messages predicted as this category, the share that really belong to it.",
    "recall": "Of the messages that belong to this category, the share the model found.",
    "f1": "Harmonic mean of precision and recall for one category (1 = perfect).",
    "macro_f1": "Unweighted mean of the 12 per-category F1 scores, so small categories count as much as large ones.",
    "log_loss": "Average penalty for the probability given to the correct category (natural log). Lower is better; "
                "confident wrong answers are penalised most.",
    "confidence": "The model's probability for its suggested category (the largest of the 12 probabilities).",
    "temperature": "Temperature scaling divides the model's scores by one number T, fitted on the calibration subset. "
                   "It changes how confident the probabilities are, never which category is suggested.",
    "calibration": "Probabilities are well calibrated when, among messages given about 80 % confidence, about 80 % are correct. "
                   "Points below the diagonal mean the model is overconfident.",
    "coverage": "Share of messages routed automatically (confidence at or above the review threshold).",
    "threshold": "The review threshold: a message is routed automatically only if its confidence is at least this value; "
                 "otherwise a staff member reviews it. Chosen on the calibration subset.",
    "error_auto": "Wrong automatic routes divided by all automatic routes. Messages sent to review are not counted. "
                  "Undefined when nothing is routed automatically.",
    "method": "K-means assigns each message to the nearest of k centres. A Gaussian mixture fits k overlapping "
              "bell-shaped components and assigns each message to its most probable component.",
    "k": "The number of groups the method was asked to find (6, 12 or 18). It is chosen by us, not learned.",
    "group_id": "G0, G1, … are arbitrary numbers given by the method. They are not categories, and the same number "
                "means a different group under another method or k.",
    "ari": "Adjusted Rand index between two runs with different random seeds on the same messages: 1 = identical groups, "
           "about 0 = no more agreement than chance. Mean ARI averages the three seed pairs.",
    "entropy": "H(Y): how uncertain the recorded category is before looking at the groups (in nats). The same for every setting.",
    "mi": "Mutual information: how much knowing a message's group reduces the uncertainty about its recorded category "
          "(in nats; 0 = the groups say nothing about the categories).",
    "shuffled": "The categories were randomly shuffled 100 times with the groups fixed. Observed MI far above that range "
                "shows the association is not chance. It is a reference range, not a confidence interval.",
    "distance": "Distance to the group centre in the 20-dimensional PCA space: smaller = more typical of the group.",
    "membership": "Probability that the message belongs to this mixture component (not a category probability).",
}

# Readable on-screen column headings. The CSV downloads keep the original column names.
HEADINGS = {
    "source_id": "Source ID", "category_name": "Category", "category": "Category ID", "text": "Message",
    "characters": "Characters", "words": "Words", "subset": "Subset", "duplicate_group": "Duplicate group",
    "duplicate_group_size": "Duplicate group size", "messages": "Messages", "share": "Share", "unit": "Unit",
    "recorded_category_name": "Recorded category", "predicted_category_name": "Predicted category",
    "recorded_category": "Recorded ID", "predicted_category": "Predicted ID", "confidence": "Confidence",
    "precision": "Precision", "recall": "Recall", "f1": "F1", "support": "Messages (support)",
    "model_id": "Model ID", "method": "Method", "selection_mean_log_loss": "Selection log-loss",
    "retained_C_for_method": "Best C for method", "chosen_for_route": "Chosen for Route",
    "bin": "Confidence bin", "count": "Messages", "mean_confidence": "Mean confidence", "fraction_correct": "Fraction correct",
    "threshold": "Threshold", "accepted": "Routed automatically", "review_required": "Sent to review",
    "wrong_accepted": "Wrong automatic routes", "coverage": "Coverage", "error": "Error among automatic routes",
    "group": "Group", "size": "Size", "empty": "Empty", "largest_recorded_category": "Largest recorded category",
    "share_of_group": "Share of group", "rank": "Rank", "distance_to_centre": "Distance to centre",
    "membership_probability": "Membership probability", "probability": "Probability",
    "n_original": "Rows before exclusion", "n_usable": "Usable rows",
    "n_excluded_cross_category_conflict": "Excluded: conflicting labels",
    "n_excluded_within_selection_conflict": "Excluded: conflict within the 12",
    "source_ids": "Source IDs", "n": "Messages (n)", "correct": "Correct", "predicted": "Times predicted",
    "precision_zero_division": "Never predicted", "saved_rule": "Saved rule", "role": "Role",
    "qualifies": "Meets both rule conditions",
    "n_auto_routed": "Routed automatically", "n_review_required": "Sent to review", "n_correct_auto": "Correct automatic routes",
    "n_wrong_auto": "Wrong automatic routes", "error_auto": "Error among automatic routes", "accuracy_auto": "Accuracy of automatic routes",
    "n_classifier_mistakes": "Classifier mistakes", "n_mistakes_caught_by_review": "Mistakes caught by review",
    "n_correct_sent_to_review": "Correct but sent to review",
}


def heading(col) -> str:
    return HEADINGS.get(str(col), str(col))


# --------------------------------------------------------------------------- confusion matrix
def confusion_legend(cm: pd.DataFrame) -> dict:
    """Totals behind the legend: the two colour scales are independent, so each has its own maximum."""
    z = cm.to_numpy().astype(int)
    diag = np.eye(len(z), dtype=bool)
    return {"correct": int(z[diag].sum()), "mistakes": int(z[~diag].sum()), "n": int(z.sum()),
            "correct_max": int(z[diag].max()), "mistake_max": int(z[~diag].max()),
            "zero_cells": int((z == 0).sum())}


def confusion_legend_html(cm: pd.DataFrame) -> str:
    s = confusion_legend(cm)
    sw = ('<span style="display:inline-block;width:46px;height:12px;border-radius:2px;vertical-align:-1px;'
          'margin-right:7px;background:linear-gradient(90deg,{a},{b})"></span>')
    row = '<div style="margin:3px 0">{}</div>'
    return (
        '<div class="ier-card" style="padding:10px 14px;font-size:12.5px;line-height:1.5;color:#3B4A5E" data-legend="confusion">'
        '<div style="margin-bottom:4px"><b>Rows</b> = recorded category (the true label) · <b>columns</b> = predicted category (the model). '
        f'{s["n"]:,} messages in total.</div>'
        + row.format(sw.format(a="#E3E9F1", b="#12294A") + f'<b>Blue diagonal = correct</b>: recorded and predicted agree '
                     f'({s["correct"]:,} messages; darkest = {s["correct_max"]}).')
        + row.format(sw.format(a="#F5EBDA", b="#A8782F") + f'<b>Gold off-diagonal = mistakes</b>: the row\'s category was predicted '
                     f'as the column\'s ({s["mistakes"]:,} messages; darkest = {s["mistake_max"]}).')
        + row.format('<span style="display:inline-block;width:46px;text-align:center;margin-right:7px;color:#8A96A8">·</span>'
                     '<b>Dot = 0</b>: no message with that recorded/predicted pair.')
        + '<div style="margin-top:4px;color:#66758A">The blue and gold scales are independent: each is shaded from its own '
          'maximum, so compare colours only within the same colour. The number in each cell is the exact count.</div></div>')


# --------------------------------------------------------------------------- misclassified messages
def all_mistakes(results: dict, entry: str, subset: str, names: dict) -> pd.DataFrame:
    """Every saved misclassified message for the model and subset, in the documented ranking
    (descending confidence, then source ID). Same rows and columns as the ten-row list."""
    p = results["predictions"]
    n = int(((p["model_entry"] == entry) & (p["subset"] == subset)).sum())
    return A.misclassified_table(results, entry, subset, names, limit=max(n, 1))


def mistake_pairs(mistakes: pd.DataFrame, names: dict) -> pd.DataFrame:
    """Recorded → predicted pairs with their mistake counts, most frequent first."""
    if mistakes.empty:
        return pd.DataFrame(columns=["recorded_category", "predicted_category", "label", "mistakes"])
    g = (mistakes.groupby(["recorded_category", "predicted_category"]).size().rename("mistakes").reset_index()
         .sort_values(["mistakes", "recorded_category", "predicted_category"], ascending=[False, True, True], kind="mergesort"))
    g["label"] = [f"{names[r]} → {names[q]}" for r, q in zip(g["recorded_category"], g["predicted_category"])]
    return g.reset_index(drop=True)


def filter_mistakes(mistakes: pd.DataFrame, recorded: str = ANY, predicted: str = ANY,
                    show_all: bool = False, limit: int = 10) -> tuple[pd.DataFrame, int]:
    """(rows to display, total matching). Unfiltered and compact, this is exactly the
    original ten-row list; with ``show_all`` every matching mistake is returned."""
    m = mistakes
    if recorded != ANY:
        m = m[m["recorded_category"] == recorded]
    if predicted != ANY:
        m = m[m["predicted_category"] == predicted]
    total = len(m)
    return (m if show_all else m.head(limit)).reset_index(drop=True), total


# --------------------------------------------------------------------------- review rule
def review_tiles(out: dict) -> list[tuple[str, str, str]]:
    """Four clearly separated outcomes of the saved review rule (values from ``saved_rule_outcome``)."""
    n = out["n"]
    share = out["review_required"] / n if n else float("nan")
    return [
        ("Routed automatically", f"{out['accepted']:,} / {n:,}", f"coverage {_pct(out['coverage'])}"),
        ("Sent to human review", f"{out['review_required']:,}", f"{_pct(share)} of messages"),
        ("Wrong automatic routes", f"{out['wrong_accepted']:,}", f"of {out['accepted']:,} routed automatically"),
        ("Error among automatic routes", _pct(out["error"], 2), "wrong ÷ routed automatically"),
    ]


def _pct(x, digits: int = 1) -> str:
    return A.UNDEFINED if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.{digits}f}%"


# --------------------------------------------------------------------------- data overview
DATA_ROLES = (
    ("fit", "Fit", "Trains every classifier and fits the message groups."),
    ("selection", "Selection", "Chooses C for each method and the Route classifier."),
    ("calibration", "Calibration", "Fits the temperature T and chooses the review threshold."),
    ("test", "Official test", "Held out; scored once after every decision was frozen. Results are on Compare models only."),
)


def duplicate_terms(d: dict) -> pd.DataFrame:
    """Duplicates and exclusions, with the full original training file kept apart from the
    12 selected categories (values from ``duplicate_summary``)."""
    td, counts = d["train_duplicates"], d["counts"]
    sel_groups = d["groups"]
    conflicts = d["conflicts"]
    sel_conflict_groups = int(conflicts["dup_group"].nunique()) if "dup_group" in conflicts.columns else 0
    return pd.DataFrame({
        "measure": ["Rows", "Duplicate groups", "Messages in duplicate groups", "Groups with conflicting labels",
                    "Rows excluded (conflicting labels)", "Rows used for development"],
        "meaning": ["Messages in the file",
                    "Sets of two or more messages with the same normalised text",
                    "All messages that belong to a duplicate group (each copy counted)",
                    "Duplicate groups whose copies carry different categories",
                    "Messages removed because their duplicate group had conflicting labels",
                    "Messages split into fit, selection and calibration"],
        "full_original_training_file": [f"{v:,}" for v in (counts["train_rows_all_77"], td["duplicate_groups"],
                                        td["rows_in_duplicate_groups"], td["conflict_groups"], td["conflict_rows_excluded"])]
                                       + ["not applicable"],
        "selected_12_categories": [f"{v:,}" for v in (counts["selected_rows_before_exclusion"], len(sel_groups),
                                   int(sel_groups["size"].sum()), sel_conflict_groups, len(conflicts), counts["development_rows"])],
    })


DUPLICATE_HEADINGS = {"measure": "Measure", "meaning": "Meaning",
                      "full_original_training_file": "Full original training file (77 categories)",
                      "selected_12_categories": "Selected 12 categories"}


def default_setting_reasons(default: dict, quality: pd.DataFrame, dominant: dict, names: dict) -> str:
    """Why the default clustering setting was chosen, as Markdown. Every figure comes from the saved
    quality table and from ``app_data.dominant_groups`` (the group count is recomputed on display).
    ``default["justification"]`` is deliberately not shown: that frozen text miscounts the groups."""
    is_default = (quality["method"] == default["method"]) & (quality["k"] == default["k"])
    d = quality[is_default].iloc[0]
    other = quality[~is_default].sort_values("ari_mean", ascending=False).iloc[0]
    themes = ", ".join(f"{names[g['category']]} (G{g['group']}, {100 * g['share']:.0f} %)" for g in dominant["groups"])
    empty = "no empty groups" if dominant["n_empty"] == 0 else f"{dominant['n_empty']} empty group(s)"
    label = A.METHOD_LABELS[default["method"]]
    return (
        f"- **Most stable setting:** {label}, k = {default['k']}, has ARI {d['ari_s0_s1']:.3f} / {d['ari_s0_s2']:.3f} / "
        f"{d['ari_s1_s2']:.3f} between seeds (mean {d['ari_mean']:.3f}). The next best is {A.METHOD_LABELS[other['method']]}, "
        f"k = {int(other['k'])} (mean {other['ari_mean']:.3f}).\n"
        f"- **Group sizes:** {dominant['min_size']}\u2013{dominant['max_size']} messages, {empty}.\n"
        f"- **Readable themes:** {dominant['count']} of {dominant['k']} groups have one recorded category for at least "
        f"{100 * dominant['min_share']:.0f} % of their members: {themes}.\n"
        f"- **Association with the categories:** observed MI {d['mi_observed']:.3f} nats, far above the shuffled mean "
        f"{d['mi_shuffled_mean']:.3f} (97.5th percentile {d['mi_shuffled_p97_5']:.3f}). MI tends to grow with k, so it was "
        "not the deciding criterion.\n"
        "- **Other sizes:** k = 18 splits themes and k = 6 merges distinct ones; both are less stable.")


def esc(x) -> str:
    return html.escape(str(x))


# --------------------------------------------------------------------------- Assistant: provider failures
_HTTP_CODE = re.compile(r"Gemini API error (\d{3})")
_TIMEOUT = re.compile(r"timeout|timed out", re.IGNORECASE)
NO_AUTO_RETRY = "Nothing was retried automatically and no other model was tried."


def provider_failure_help(kind: str | None, message: str | None, model: str | None,
                          request_timeout_s: float) -> dict | None:
    """Plain-language explanation of a language-model failure for the Assistant screen:
    ``{"title", "what", "next", "retry"}``, or None when the failure is not a provider or
    time failure (the screen then keeps its generic text). ``retry`` says whether retrying
    can help. The model never changes automatically; the manager chooses."""
    msg = message or ""
    m = _HTTP_CODE.search(msg)
    code = int(m.group(1)) if m else None
    name = model or "the selected model"
    other = "You can retry the same question, or choose another model in the selector above and press Ask again."
    if kind == "quota" or code == 429 or "RESOURCE_EXHAUSTED" in msg:
        return {"title": "The free-tier request quota was exhausted",
                "what": f"Gemini refused the request for {name} because a free-tier limit was reached (HTTP 429). "
                        "Per-minute limits clear after about a minute; the daily limit resets at midnight Pacific time.",
                "next": "Wait a minute and retry. If the daily limit was reached, retry after the reset. Limits are "
                        "listed per model on your Google AI Studio rate-limit page, so another model in the selector "
                        "may still accept requests.", "retry": True}
    if kind == "auth":
        return {"title": "The API key was rejected",
                "what": "Gemini did not accept the configured API key, so retrying or changing the model will not help.",
                "next": "Check GEMINI_API_KEY in the project's .env file, then press Ask again.", "retry": False}
    if kind == "time_limit":
        return {"title": "Time limit per question reached",
                "what": "The question used up its overall time budget before the model gave a final answer.",
                "next": "Retry, ask a simpler question, or choose another model in the selector above.", "retry": True}
    if kind != "service":
        return None
    if code == 504 or "DEADLINE_EXCEEDED" in msg:
        return {"title": "The model did not respond in time",
                "what": f"Gemini returned 504 DEADLINE_EXCEEDED for {name}: the provider stopped waiting for the "
                        "model. This is a delay on Google's side, not a problem with your question.",
                "next": other, "retry": True}
    if code == 503 or "UNAVAILABLE" in msg or "overloaded" in msg.lower():
        return {"title": "The model is temporarily unavailable",
                "what": f"Gemini returned 503 UNAVAILABLE for {name}: the model is overloaded or briefly down on "
                        "Google's side.", "next": other, "retry": True}
    if code is None and _TIMEOUT.search(msg):
        return {"title": "No reply arrived within the request time limit",
                "what": f"{name} did not reply within {request_timeout_s:g} s, or the network connection timed out.",
                "next": other + " Check your internet connection if this repeats.", "retry": True}
    if code is not None and code >= 500:
        return {"title": "The language-model service failed",
                "what": f"Gemini returned an internal error (HTTP {code}) for {name}.", "next": other, "retry": True}
    return None
