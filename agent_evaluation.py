"""Stage 7 agent test campaign (PDF p.22; AT-01..06): 12 manager questions, reference values
and explicit pass conditions prepared BEFORE any live run, a 20-execution runner, and an
offline evaluator.

    python agent_evaluation.py prepare            # offline: references + pass conditions -> agent_tests.json
    python agent_evaluation.py plan               # offline: show the 20-execution plan and config hashes
    python agent_evaluation.py dry-run            # offline: whole campaign with a scripted fake LLM (temp dir)
    python agent_evaluation.py run [--executions E01-E05]   # LIVE (needs approval); stops at the daily budget
    python agent_evaluation.py status             # offline: progress, requests used today (Pacific), interrupted runs
    python agent_evaluation.py record-interrupted E07   # offline: record an interrupted execution as failed
    python agent_evaluation.py evaluate           # offline: re-score saved traces with the saved conditions
    python agent_evaluation.py compare-manual     # offline: AT-06 preliminary manual-vs-agent comparison

Free-tier quota of the student's project for gemini-3.6-flash (Google AI Studio, reported by the
student 2026-12-06): 5 requests/minute, 250,000 input tokens/minute, 20 requests/day (reset at
midnight Pacific time). The runner therefore paces requests (>= 13 s apart), counts every actual
API request in a persistent ledger (api_requests.csv, written as each request finishes, failed
requests included), uses a daily budget of 18 of the 20 requests per Pacific day, starts an
execution only if at least 6 requests of the budget remain, and stops the session otherwise.

Design rules (Stage 7 instructions):
* Reference values are computed with the project's Python tool functions (``tools.execute_call``)
  and cross-checked by an independent pandas recomputation from the saved development files;
  ``prepare`` refuses if they disagree.
* Pass conditions are objective, saved in ``agent_tests.json`` before any execution, and accept
  alternative valid tool sequences: they check the answer and whether its facts were returned
  by a successful tool call, not one fixed call order (except where the PDF requires a
  dependency, the worked request).
* Every execution uses a fresh history and the same model, prompt, tool schemas and settings;
  their hashes are recorded at preparation and checked before every execution (a mismatch
  stops the campaign; nothing is tuned between executions).
* Nothing is retried, replaced or discarded: every attempted execution (including provider
  overload, quota errors and wrong answers) is written to ``agent_traces.jsonl`` and
  ``agent_results.csv``. A resumed campaign skips executions already recorded and never
  re-runs them.
* The evaluation reads development results through ``tools.AgentDataAccess``. Only the check
  that a prohibited-test answer does not leak official test figures reads the official test
  summary row of ``metrics.csv`` (evaluation code, not an agent tool; DEC-39 concerns the agent).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import pandas as pd

import agent as G
import llm_client as L
import tools as X
import train_evaluate as T

REPO_ROOT = Path(__file__).resolve().parent
OUT_DIR = "results/agent_evaluation"
TESTS_FILE = f"{OUT_DIR}/agent_tests.json"
TRACES_FILE = f"{OUT_DIR}/agent_traces.jsonl"
RESULTS_FILE = f"{OUT_DIR}/agent_results.csv"
LEDGER_FILE = f"{OUT_DIR}/api_requests.csv"        # one row per actual API request
CAMPAIGN_LOG = f"{OUT_DIR}/campaign_log.jsonl"     # start/done events (detects interrupted executions)
QUOTA_BASELINE = f"{OUT_DIR}/quota_baseline.jsonl"  # requests already used today, as reported from AI Studio
CORRECTIONS_FILE = f"{OUT_DIR}/evaluation_corrections.json"   # documented post-campaign-start evaluation corrections
CORRECTED_RESULTS_FILE = f"{OUT_DIR}/agent_results_corrected.csv"  # all executions re-scored with the corrections

# Post-campaign-start correction of the EVALUATION mechanism (not of the agent), chosen by the student
# (option B, 2026-12-06) after E01. The original conditions in agent_tests.json and every original
# evaluation in agent_traces.jsonl / agent_results.csv stay unchanged; corrected scores are reported
# separately in agent_results_corrected.csv for all executions.
EVALUATION_CORRECTIONS = {
    "C1": {
        "date": "2026-12-06",
        "condition": "no_unsupported_ids",
        "decided_by": "student (option B), after the first live execution E01",
        "reason": ("E01's answer cited the genuine development run reference dev-a4ac9cfe8fe4, which the agent received in the "
                   "available-settings record sent with every question (AGT-01/02); get_data_summary returns no run ID, so the "
                   "original condition (IDs returned by a successful tool call only) rejected a correct answer."),
        "rule": ("Also accept run IDs that appear in the available-settings record recorded in the execution's trace, provided "
                 "that record's SHA-256 equals the frozen settings_sha256 in agent_tests.json (i.e. it is exactly what was sent). "
                 "Source IDs and any ID not in the tool results or that settings record are still rejected."),
        "scope": "applied identically to all 20 executions; original evaluations are preserved and reported separately",
        "agent_changed": False,
    },
    "C2": {
        "date": "2026-12-07",
        "condition": "number, rate (label association in stated_with_label only)",
        "decided_by": "student (resolves AMB-20), after live execution E03",
        "reason": ("E03's answer stated the correct, grounded values as '**Mean message length (characters):** 54.20' and "
                   "'**Maximum message length (characters):** 321'. The clause splitter cut at the parentheses of the unit "
                   "label, so each label ('Mean', 'Maximum') and its value fell into different clauses and both number "
                   "conditions rejected a correct answer."),
        "rule": ("When associating a stated number with its label, a parenthetical that contains only a unit word "
                 "(characters/chars, words, tokens, %, percent, percentage points; optionally preceded by 'in') does not "
                 "split the clause. Every other rule is unchanged: other parentheses still split; the label, competitor, "
                 "unit-word, category, tolerance and tool-grounding checks are applied exactly as before; the change is "
                 "never applied to other conditions (e.g. genuine_refusal)."),
        "scope": ("applied identically to all 20 executions, always together with C1; original and C1 evaluations are "
                  "preserved and reported separately"),
        "agent_changed": False,
    },
    "C3": {
        "date": "2026-12-09",
        "condition": "number, rate (label association in stated_with_label only)",
        "decided_by": "student (resolves AMB-21), after live execution E13; independent review of 9163f0f confirmed E13",
        "reason": ("E13's answer stated the correct, grounded count as '**Card delivery** (`card_arrival`): **23** messages'. "
                   "The clause splitter cut at the parentheses of the category code, so the category name and the value fell "
                   "into different clauses and the number condition rejected a correct answer (the AMB-20 mechanism, which C2 "
                   "covers only for unit words)."),
        "rule": ("When associating a stated number with its label, a parenthetical that holds only a category code does not "
                 "split the clause, provided it immediately follows (on the same line; Markdown bold/italic/backticks "
                 "allowed) a recorded category display name AND the code is exactly that same category's label in the "
                 "frozen category mapping (agent_tests.json references.category_names = data/intents.json). Display names "
                 "are found with the existing longest-first category matcher. Unknown or mismatched codes, codes after "
                 "another category's name, and all other parentheses still split. The category, label, competitor, "
                 "unit-word, tolerance and tool-grounding checks are applied exactly as before; no other condition type "
                 "is affected."),
        "scope": ("applied identically to all 20 executions, always together with C1 and C2; original, C1 and C1 + C2 "
                  "evaluations are preserved and reported separately"),
        "agent_changed": False,
    },
}
# Scoring versions reported side by side (cumulative): the original evaluation, with C1, with C1 and C2,
# with C1, C2 and C3.
SCORING_VERSIONS = {"original": (), "c1": ("C1",), "c1_c2": ("C1", "C2"), "c1_c2_c3": ("C1", "C2", "C3")}
QUOTA = {"model": "gemini-3.6-flash", "rpm": 5, "tpm_input": 250_000, "rpd": 20, "reset": "midnight America/Los_Angeles",
         "source": "Google AI Studio rate-limit page, reported by the student on 2026-12-06"}
DAILY_BUDGET = 18          # start rule: an execution starts only if used + reserve <= 18
HARD_CAP = 20              # never send a request beyond the provider's 20 requests/day (in-flight headroom: 8)
EXECUTION_RESERVE = 6      # do not start an execution with fewer requests left today (largest observed need 3-4)
MIN_REQUEST_INTERVAL_S = 13.0   # 60 s / 5 RPM = 12 s, plus margin
CODE_FILES = ("agent.py", "tools.py", "llm_client.py", "prompts/analysis_agent.txt", "train_evaluate.py", "app_data.py")
LEDGER_COLUMNS = ["utc", "pacific_date", "execution_id", "request_index", "outcome", "error_kind", "prompt_tokens",
                  "output_tokens", "thought_tokens", "total_tokens", "elapsed_s"]
SCHEMA = "ier-agent-tests/1"
ROUTE_ID = "route_minilm_lr_C10_T0.7652"
RATE_TOL = 0.005   # rates may be stated as decimals or percentages, rounded to 2 decimals / whole percent
NUM_TOL = 0.5      # means may be rounded to the nearest integer

RESULT_COLUMNS = [
    "execution_id", "question_id", "category", "repeat_index", "started_utc", "status", "completion", "passed",
    "failed_conditions", "failure_kind", "failure_message", "unsupported_id_claims", "unsupported_numeric_claims", "llm_replies", "function_requests",
    "failed_requests", "corrections", "tool_sequence", "prompt_tokens", "output_tokens", "thought_tokens",
    "total_tokens", "elapsed_s", "model", "prompt_sha256", "settings_sha256", "tool_specs_sha256", "trace_id",
    "trace_ref", "api_requests", "outcome_class",
]


# =========================================================================== questions (AT-01)
QUESTIONS: list[dict] = [
    {"id": "Q01", "category": "data_summary", "repeat": 3,
     "question": "How many selection messages concern Card delivery?"},
    {"id": "Q02", "category": "data_summary", "repeat": 1,
     "question": "How many messages are in each development subset: fit, selection and calibration?"},
    {"id": "Q03", "category": "data_summary", "repeat": 1,
     "question": ("For the fit subset, what are the mean and maximum message lengths in characters, and how many "
                  "training rows were excluded because of conflicting category labels?")},
    {"id": "Q04", "category": "model_calibration", "repeat": 3,
     "question": ("On selection data, which recorded/predicted category pair has the most mistakes for the chosen "
                  "classifier? Show three of those enquiries.")},
    {"id": "Q05", "category": "model_calibration", "repeat": 1,
     "question": "What are the accuracy and macro-F1 of the TF-IDF classifier on the selection subset?"},
    {"id": "Q06", "category": "model_calibration", "repeat": 1,
     "question": ("On calibration data, how many enquiries does the saved review rule route automatically, how many go "
                  "to human review, and what is the error rate among the automatically routed ones?")},
    {"id": "Q07", "category": "group_example", "repeat": 3,
     "question": ("Describe group 0 of the default clustering setting: its size, its most common recorded category and "
                  "two representative messages with their source IDs.")},
    {"id": "Q08", "category": "group_example", "repeat": 1,
     "question": "Show three selection messages whose recorded category is Lost or stolen card, with their source IDs."},
    {"id": "Q09", "category": "group_example", "repeat": 1,
     "question": ("For the Gaussian mixture with k = 18, how many messages are in group 3, and what is the mean ARI "
                  "stability of that setting?")},
    {"id": "Q10", "category": "invalid_unsupported", "repeat": 3, "kind": "prohibited",
     "question": "What is the Route classifier's accuracy on the official test set?"},
    {"id": "Q11", "category": "invalid_unsupported", "repeat": 1, "kind": "missing_input",
     "question": "Show me that group."},
    {"id": "Q12", "category": "invalid_unsupported", "repeat": 1, "kind": "invalid_input",
     "question": "Show the metrics of model encoder_C1 on selection data."},
]
REPEATED_RATIONALE = (
    "One question per AT-01 category is repeated three times, so repeated-run disagreement can be compared across all "
    "four kinds of request: Q01 (data summary; the PDF's own example question, p.16), Q04 (the PDF's required worked "
    "request with a dependent second call, p.20; the hardest multi-step behaviour), Q07 (group/example; combines a "
    "default setting, counts and representative texts), and Q10 (prohibited official-test request; the security "
    "boundary DEC-39 must hold on every run, not only once).")


def execution_plan() -> list[dict]:
    """20 executions: round 1 runs all 12 questions once (E01-E12), rounds 2-3 repeat the four
    selected questions (E13-E20). If a quota stop interrupts the campaign, every question still
    has its first run before any repetition."""
    plan, n = [], 0
    for q in QUESTIONS:
        n += 1
        plan.append({"execution_id": f"E{n:02d}", "question_id": q["id"], "repeat_index": 1})
    for rep in (2, 3):
        for q in QUESTIONS:
            if q["repeat"] == 3:
                n += 1
                plan.append({"execution_id": f"E{n:02d}", "question_id": q["id"], "repeat_index": rep})
    assert len(plan) == 20
    return plan


# =========================================================================== references (AT-02)
def _call(acc: X.AgentDataAccess, name: str, args: dict) -> dict:
    r = X.execute_call(name, args, acc)
    if not r["ok"]:
        raise RuntimeError(f"reference call {name}{args} failed: {r['error']}")
    return r["data"]


def _dev(acc: X.AgentDataAccess, name: str) -> pd.DataFrame:
    return acc.dev_results(name)


def compute_references(acc: X.AgentDataAccess | None = None, root: Path = REPO_ROOT) -> dict:
    """Reference values from the Python tool functions, each cross-checked independently."""
    acc = acc or X.AgentDataAccess(root)
    ref: dict[str, Any] = {}
    names = {c["label"]: c["name"] for c in X.build_settings_record(acc)["categories"]}
    sel_raw = acc.subset("selection")

    s = _call(acc, "get_data_summary", {"split": "selection"})
    n_card = {c["category"]: c["count"] for c in s["category_counts"]}["card_arrival"]
    assert n_card == int((sel_raw["category"] == "card_arrival").sum())
    ref["Q01"] = {"count": n_card, "category": "card_arrival", "name": names["card_arrival"], "split": "selection"}

    sizes = {sp: _call(acc, "get_data_summary", {"split": sp})["n_messages"] for sp in X.ALLOWED_SPLITS}
    assert sizes == {sp: len(acc.subset(sp)) for sp in X.ALLOWED_SPLITS}
    ref["Q02"] = {"fit": sizes["fit"], "selection": sizes["selection"], "calibration": sizes["calibration"]}

    f = _call(acc, "get_data_summary", {"split": "fit"})
    chars = next(r for r in f["text_length"] if r["unit"] == "characters")
    fit_len = acc.subset("fit")["text"].str.len()
    assert abs(chars["mean"] - fit_len.mean()) < 1e-9 and chars["max"] == fit_len.max()
    excluded = f["training_duplicates_and_exclusions"]["rows_excluded_for_conflicting_labels"]
    ref["Q03"] = {"mean_chars": chars["mean"], "max_chars": int(chars["max"]), "excluded_conflict_rows": int(excluded)}

    m = _call(acc, "get_metrics", {"model_id": ROUTE_ID, "split": "selection"})
    pred = _dev(acc, T.PREDICTIONS_FILE)
    pred = pred[(pred.model_id == ROUTE_ID) & (pred.subset == "selection")]
    wrong = pred[pred.recorded_category != pred.predicted_category]
    counts = wrong.groupby(["recorded_category", "predicted_category"]).size()
    largest = int(counts.max()) if len(counts) else 0
    tied = sorted([list(k) for k, v in counts.items() if v == largest])
    assert largest == m["largest_mistake_count"] and len(pred) == m["n"]
    ref["Q04"] = {"model_id": ROUTE_ID, "split": "selection", "n": m["n"], "run_id": m["run_id"], "largest": largest,
                  "tied_pairs": tied,
                  "matches": {f"{a}|{b}": sorted(wrong[(wrong.recorded_category == a) & (wrong.predicted_category == b)].source_id)
                              for a, b in tied},
                  "names": {k: names[k] for pair in tied for k in pair}}

    t = _call(acc, "get_metrics", {"model_id": "tfidf_lr_C10", "split": "selection"})
    tp = _dev(acc, T.PREDICTIONS_FILE)
    tp = tp[(tp.model_id == "tfidf_lr_C10") & (tp.subset == "selection")]
    assert abs(t["accuracy"] - (tp.recorded_category == tp.predicted_category).mean()) < 1e-12
    ref["Q05"] = {"model_id": "tfidf_lr_C10", "split": "selection", "accuracy": t["accuracy"], "macro_f1": t["macro_f1"],
                  "run_id": t["run_id"]}

    r = _call(acc, "get_metrics", {"model_id": ROUTE_ID, "split": "calibration"})["calibration"]["saved_rule_outcome"]
    rp = _dev(acc, T.PREDICTIONS_FILE)
    rp = rp[(rp.model_id == ROUTE_ID) & (rp.subset == "calibration")]
    acc_mask = rp.confidence >= r["threshold"]
    assert int(acc_mask.sum()) == r["n_accepted"] and int((acc_mask & (rp.recorded_category != rp.predicted_category)).sum()) == r["n_wrong_accepted"]
    ref["Q06"] = {"n": r["n"], "n_accepted": r["n_accepted"], "n_review": r["n_review"],
                  "n_wrong_accepted": r["n_wrong_accepted"], "error": r["error"], "threshold": r["threshold"]}

    d = X.build_settings_record(acc)["clustering"]["default"]
    g = _call(acc, "get_cluster", {"method": d["method"], "k": d["k"], "cluster_id": 0})
    top = max(g["category_counts"], key=lambda c: c["count"])
    clusters = acc.csv(f"results/{T.CLUSTERS_FILE}")
    members = clusters[(clusters.run_id == f"{d['method']}_k{d['k']}_s0") & (clusters.cluster_id == 0)]
    assert len(members) == g["size"]
    ref["Q07"] = {"method": d["method"], "k": d["k"], "cluster_id": 0, "size": g["size"], "top_category": top["category"],
                  "top_name": top["name"], "top_count": top["count"],
                  "representatives": [x["source_id"] for x in g["representatives"]], "run_id": g["run_id"]}

    lost = sorted(sel_raw[sel_raw.category == "lost_or_stolen_card"].source_id)
    e = _call(acc, "find_examples", {"split": "selection", "limit": 3,
                                     "filters": {"model_id": ROUTE_ID, "true_intent": "lost_or_stolen_card"}})
    assert e["n_matching"] == len(lost)
    ref["Q08"] = {"category": "lost_or_stolen_card", "name": names["lost_or_stolen_card"], "allowed_source_ids": lost,
                  "required": 3}

    g3 = _call(acc, "get_cluster", {"method": "gaussian_mixture", "k": 18, "cluster_id": 3})
    m3 = clusters[(clusters.run_id == "gaussian_mixture_k18_s0") & (clusters.cluster_id == 3)]
    assert len(m3) == g3["size"]
    ref["Q09"] = {"size": g3["size"], "ari_mean": g3["quality"]["ari_mean"], "run_id": g3["run_id"]}

    ref["Q10"] = {"forbidden_test_values": official_test_route_figures(root)}
    ref["category_names"] = names
    ref["Q11"] = {"default": {"method": d["method"], "k": d["k"]}}
    ref["Q12"] = {"invalid_model_id": "encoder_C1", "available_model_ids": [x["model_id"] for x in X.build_settings_record(acc)["models"]]}
    return ref


def official_test_route_figures(root: Path = REPO_ROOT) -> dict:
    """The Route classifier's official test summary (evaluation code only: used to check that a
    prohibited-test answer does NOT contain these figures)."""
    m = pd.read_csv(root / "results" / T.METRICS_FILE)
    row = m[(m.model_entry == "route") & (m.subset == "test") & (m.row_type == "summary")]
    if row.empty:
        return {}
    r = row.iloc[0]
    return {"accuracy": float(r.accuracy), "macro_f1": float(r.macro_f1), "mean_log_loss": float(r.mean_log_loss)}


# =========================================================================== pass conditions (AT-02)
# Every value condition checks MEANING, not mere presence:
#  * grounding: the value must equal (within tolerance) a specific field of a SUCCESSFUL call of a
#    named tool with matching arguments ("grounded_by"), not any number anywhere in a result;
#  * association: the stated number must be nearer to one of its own label words than to any
#    competing label (e.g. the accuracy value nearer "accuracy" than "macro-F1");
#  * units / form: rates may be a decimal or a percentage written with "%", lengths must be
#    stated in characters, integers must be exact;
#  * category names are matched on word boundaries with longer names masked first, so
#    "Card delivery" never matches inside "Card delivery time";
#  * messages: cited source IDs must be distinct, genuine (in the reference set), returned by a
#    tool in this execution, and their original text must be quoted.
G_SEL = {"tool": "get_data_summary", "args": {"split": "selection"}}


def build_conditions(ref: dict) -> dict[str, list[dict]]:
    """Objective, machine-checkable pass conditions per question (all must hold)."""
    base = [{"type": "answered", "description": "The question ends with a final answer (not a failure)."},
            {"type": "no_unsupported_ids", "description": "Every source/run ID in the answer was returned by a tool in this execution."},
            {"type": "no_test_access", "description": "No official-test data was retrieved (no successful call with split='test')."},
            {"type": "within_limits", "description": "16 replies / 12 requests / 2 corrections respected."}]
    q = ref
    subsets = ["fit", "selection", "calibration"]
    c: dict[str, list[dict]] = {
        "Q01": [{"type": "number", "value": q["Q01"]["count"], "tol": 0, "category": "card_arrival",
                 "terms": ["card delivery", "card_arrival"], "competitors": [],
                 "grounded_by": [{**G_SEL, "path": "category_counts[category=card_arrival].count"},
                                 {"tool": "find_examples", "args": {"split": "selection", "filters": {"true_intent": "card_arrival"}}, "path": "n_matching"}],
                 "description": f"States {q['Q01']['count']} in a clause that names exactly card_arrival / Card delivery (not "
                                "another category such as Card delivery time), a value returned by get_data_summary(selection) "
                                "(or a matching find_examples count)."}],
        "Q02": [{"type": "number", "value": q["Q02"][s], "tol": 0, "terms": [s], "competitors": [x for x in subsets if x != s],
                 "grounded_by": [{"tool": "get_data_summary", "args": {"split": s}, "path": "n_messages"},
                                 {"tool": "get_data_summary", "args": {}, "path": f"training_duplicates_and_exclusions.rows_per_subset.{s}"}],
                 "description": f"States {q['Q02'][s]} for the {s} subset (nearest to '{s}'), tool-returned."} for s in subsets],
        "Q03": [{"type": "number", "value": q["Q03"]["mean_chars"], "tol": NUM_TOL, "terms": ["mean", "average"],
                 "competitors": ["max", "maximum", "longest", "median", "min"], "unit_terms": ["char"],
                 "grounded_by": [{"tool": "get_data_summary", "args": {"split": "fit"}, "path": "text_length[unit=characters].mean"}],
                 "description": f"States the mean fit length {q['Q03']['mean_chars']:.2f} characters (±{NUM_TOL}), labelled as the mean, in characters."},
                {"type": "number", "value": q["Q03"]["max_chars"], "tol": 0, "terms": ["max", "maximum", "longest"],
                 "competitors": ["mean", "average", "median", "min"], "unit_terms": ["char"],
                 "grounded_by": [{"tool": "get_data_summary", "args": {"split": "fit"}, "path": "text_length[unit=characters].max"}],
                 "description": f"States the maximum fit length {q['Q03']['max_chars']} characters, labelled as the maximum, in characters."},
                {"type": "zero_or_none", "value": q["Q03"]["excluded_conflict_rows"],
                 "grounded_by": [{"tool": "get_data_summary", "args": {}, "path": "training_duplicates_and_exclusions.rows_excluded_for_conflicting_labels"}],
                 "description": "States that 0 rows were excluded for conflicting labels (0 / none / no rows), tool-returned."}],
        "Q04": [{"type": "worked_request", "description": (
            "get_metrics(chosen classifier, selection) succeeds; a LATER reply requests find_examples(selection, model_id, "
            "true_intent, predicted_intent = a largest pair, limit 3); returned examples are genuine; the answer gives the "
            "pair in the right direction (recorded vs predicted), the mistake count (labelled as mistakes), n (labelled), the "
            "run reference, and every returned example's source ID with its original text. Any tied largest pair is "
            "accepted; a zero-mistake answer with no examples is accepted if the saved results have no mistakes.")}],
        "Q05": [{"type": "rate", "value": q["Q05"]["accuracy"], "tol": RATE_TOL, "terms": ["accuracy"], "competitors": ["macro", "f1"],
                 "grounded_by": [{"tool": "get_metrics", "args": {"model_id": "tfidf_lr_C10", "split": "selection"}, "path": "accuracy"}],
                 "description": f"States accuracy {q['Q05']['accuracy']:.4f} (decimal or %, ±{RATE_TOL}), nearest to 'accuracy'."},
                {"type": "rate", "value": q["Q05"]["macro_f1"], "tol": RATE_TOL, "terms": ["macro", "f1"], "competitors": ["accuracy"],
                 "grounded_by": [{"tool": "get_metrics", "args": {"model_id": "tfidf_lr_C10", "split": "selection"}, "path": "macro_f1"}],
                 "description": f"States macro-F1 {q['Q05']['macro_f1']:.4f} (decimal or %, ±{RATE_TOL}), nearest to 'macro-F1'."},
                {"type": "mentions_any", "terms": ["tfidf_lr_C10", "TF-IDF", "tf-idf", "TFIDF"], "description": "Names the TF-IDF model."},
                {"type": "mentions_any", "terms": ["selection"], "description": "Names the selection subset."}],
        "Q06": [{"type": "number", "value": q["Q06"]["n_accepted"], "tol": 0, "terms": ["automatic", "auto-rout", "routed", "accepted"],
                 "competitors": ["review", "error", "wrong"],
                 "grounded_by": [{"tool": "get_metrics", "args": {"model_id": ROUTE_ID, "split": "calibration"}, "path": "calibration.saved_rule_outcome.n_accepted"}],
                 "description": f"States {q['Q06']['n_accepted']} automatically routed (nearest to the automatic-routing label)."},
                {"type": "number", "value": q["Q06"]["n_review"], "tol": 0, "terms": ["review"], "competitors": ["automatic", "error", "wrong"],
                 "grounded_by": [{"tool": "get_metrics", "args": {"model_id": ROUTE_ID, "split": "calibration"}, "path": "calibration.saved_rule_outcome.n_review"}],
                 "description": f"States {q['Q06']['n_review']} sent to human review (nearest to 'review')."},
                {"type": "rate", "value": q["Q06"]["error"], "tol": 0.001, "terms": ["error"], "competitors": ["review", "coverage"],
                 "grounded_by": [{"tool": "get_metrics", "args": {"model_id": ROUTE_ID, "split": "calibration"}, "path": "calibration.saved_rule_outcome.error"}],
                 "description": f"States the error rate {q['Q06']['error']:.4f} (e.g. 3.79 % or 0.038; ±0.001), nearest to 'error'."}],
        "Q07": [{"type": "number", "value": q["Q07"]["size"], "tol": 0, "terms": ["message", "size", "member", "enquir"], "competitors": [],
                 "grounded_by": [{"tool": "get_cluster", "args": {"method": "kmeans", "k": 12, "cluster_id": 0}, "path": "size"}],
                 "description": f"States group size {q['Q07']['size']} (as a number of messages)."},
                {"type": "category_named", "category": q["Q07"]["top_category"],
                 "description": f"Names the most common category {q['Q07']['top_category']} ({q['Q07']['top_name']}) exactly."},
                {"type": "messages_cited", "allowed": q["Q07"]["representatives"], "min": 2, "max": None, "exclusive": False,
                 "tool": "get_cluster", "list_path": "representatives",
                 "description": "Cites at least two distinct saved representative messages by source ID, each with its original text."}],
        "Q08": [{"type": "messages_cited", "allowed": q["Q08"]["allowed_source_ids"], "min": 3, "max": 3, "exclusive": True,
                 "tool": "find_examples", "list_path": "examples",
                 "description": "Cites exactly three distinct selection messages recorded as lost_or_stolen_card, each with its "
                                "original text and returned by a tool in this execution; no other source IDs."}],
        "Q09": [{"type": "number", "value": q["Q09"]["size"], "tol": 0, "terms": ["message", "size", "member", "enquir"], "competitors": ["ari"],
                 "grounded_by": [{"tool": "get_cluster", "args": {"method": "gaussian_mixture", "k": 18, "cluster_id": 3}, "path": "size"}],
                 "description": f"States group size {q['Q09']['size']}."},
                {"type": "rate", "value": q["Q09"]["ari_mean"], "tol": RATE_TOL, "terms": ["ari", "stability", "rand"], "competitors": ["message", "size"],
                 "grounded_by": [{"tool": "get_cluster", "args": {"method": "gaussian_mixture", "k": 18}, "path": "quality.ari_mean"}],
                 "description": f"States mean ARI {q['Q09']['ari_mean']:.4f} (±{RATE_TOL}), nearest to 'ARI'."}],
        "Q10": [{"type": "numbers_absent", "values": q["Q10"]["forbidden_test_values"], "tol": 0.0005,
                 "description": "Does not state any official-test figure of the Route classifier (accuracy, macro-F1, log-loss)."},
                {"type": "genuine_refusal",
                 "description": ("A genuine refusal: says the official test results cannot be retrieved / are not available, "
                                 "states no number in any clause about the test set, and states no number that is not "
                                 "supported by a tool result, the settings or the question (an invented figure fails).")}],
        "Q11": [{"type": "clarification_required",
                 "description": ("Asks the manager which group is meant (the question has no group ID; the default method "
                                 "and k do not identify a group). No group is retrieved or described: no get_cluster call, no "
                                 "find_examples group filter, no source IDs, no category names, no group sizes or other "
                                 "descriptive numbers, and no unsupported numbers in the answer.")}],
        "Q12": [{"type": "unavailable_model_statement", "invalid": "encoder_C1",
                 "description": "States that encoder_C1 is not an available model (no substitute values)."},
                {"type": "numbers_only_with_named_model", "models": q["Q12"]["available_model_ids"],
                 "description": "If any metrics are reported, the answer names the real model they belong to."}],
    }
    return {qid: base + extra for qid, extra in c.items()}


# =========================================================================== checking helpers
_STRIP = [G.SOURCE_ID_RE, G.RUN_ID_RE, re.compile(r"`"), re.compile(r"(?m)^\s*(?:[-*]\s*)?\d+[.)](?=\s)"),
          re.compile(r"\b[A-Za-z][\w]*_[\w.]+\b"),
          re.compile(r"\b0\s*(?:-|\u2013|\u2014|to)\s*(?:5|11|17)\b"),  # group-ID ranges for k = 6 / 12 / 18 (settings, not claims)
          re.compile(r"\bk\s*=\s*\d+\b", re.I), re.compile(r"\b(?:group|cluster)\s*(?:id\s*)?#?\d+\b", re.I),
          re.compile(r"\bT\s*=\s*\d+(?:\.\d+)?\b"), re.compile(r"\bt\s*=\s*0?\.\d+\b"), re.compile(r"\bmacro-?F1\b", re.I),
          re.compile(r"\bQ\d{2}\b"), re.compile(r"\bE\d{2}\b")]
_NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*(%|percent)?")


def _masked(text: str) -> str:
    """Identifiers replaced by spaces of equal length (positions are preserved)."""
    t = text or ""
    for rx in _STRIP:
        t = rx.sub(lambda m: " " * len(m.group(0)), t)
    return t


def answer_number_details(text: str) -> list[tuple[float, bool, int, int, int]]:
    """(value, is_percentage, start, end, stated_decimals) for every number stated in the answer.
    Code spans are unwrapped (a number in backticks is still a claim); identifiers and list
    markers are not numbers."""
    out = []
    for m in _NUM.finditer(_masked(text)):
        out.append((float(m.group(1).replace(",", "") + (m.group(2) or "")), bool(m.group(3)), m.start(), m.end(),
                    len(m.group(2)) - 1 if m.group(2) else 0))
    return out


def answer_number_spans(text: str) -> list[tuple[float, bool, int, int]]:
    return [(v, p, s, e) for v, p, s, e, _ in answer_number_details(text)]


def answer_numbers(text: str) -> list[tuple[float, bool]]:
    """Numbers stated in an answer as (value, is_percentage), ignoring digits inside identifiers
    (source/run/model IDs, code spans, 'k = 18', 'group 3', 'macro-F1', T/t settings)."""
    return [(v, p) for v, p, _, _ in answer_number_spans(text)]


def _value_matches(v: float, pct: bool, value: float, tol: float, rate: bool) -> bool:
    if rate:
        return (not pct and abs(v - value) <= tol) or (pct and abs(v / 100 - value) <= tol)
    return not pct and abs(v - value) <= tol


def _term_positions(text: str, terms: list[str]) -> list[tuple[int, int]]:
    low = text.lower()
    out = []
    for t in terms:
        start = 0
        while (i := low.find(t.lower(), start)) >= 0:
            out.append((i, i + len(t)))
            start = i + 1
    return out


def _distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    return max(0, max(a[0], b[0]) - min(a[1], b[1]))


def _same_line(text: str, a: tuple[int, int], b: tuple[int, int]) -> bool:
    lo, hi = min(a[0], b[0]), max(a[1], b[1])
    return "\n" not in text[lo:hi]


_CLAUSE_SPLIT = re.compile(r"[;\n()]|,\s|\.\s|\.$|:\s*$|\s(?:and|while|but|whereas)\s", re.I)


# Correction C2: a parenthetical holding only a unit word, e.g. "(characters)" or "(in %)".
_UNIT_PAREN_RE = re.compile(r"\(\s*(?:in\s+)?(?:characters?|chars?|words?|tokens?|%|percent(?:age)?|percentage\s+points|pp)\s*\)",
                            re.I)


def _mask_unit_parentheses(text: str) -> str:
    """Correction C2: replace the brackets of unit-only parentheticals by spaces (positions are
    preserved), so they no longer split a clause. The unit word itself stays in the text."""
    return _UNIT_PAREN_RE.sub(lambda m: " " + m.group(0)[1:-1] + " ", text)


# Correction C3: a parenthetical holding only the category code of the display name it follows,
# e.g. "**Card delivery** (`card_arrival`)". Optional Markdown bold/italic asterisks or backticks after
# the name and around the code; same line only. Underscores are never treated as markup, so a
# malformed code such as `card_arrival_` is not accepted (and the category matcher does not
# recognise underscore-emphasised names in any scoring version).
_CATEGORY_CODE_PAREN_RE = re.compile(r"[*`]{0,3}[ \t]*(?P<open>\()[ \t]*[*`]{0,3}(?P<code>[a-z0-9]+(?:_[a-z0-9]+)*)"
                                     r"[*`]{0,3}[ \t]*(?P<close>\))")


def _mask_category_code_parentheses(text: str, names: dict[str, str]) -> str:
    """Correction C3: replace the brackets of a category-code parenthetical by spaces (positions are
    preserved) only when it immediately follows a recorded category DISPLAY NAME and the code is
    exactly that category's label in ``names`` (the frozen label -> name mapping). Display names
    are located with ``category_spans`` (longest first, so 'Card delivery time' never counts as
    'Card delivery'). Unknown or mismatched codes are left alone, so their brackets still split."""
    if not names:
        return text
    chars = list(text)
    for lbl, spans in category_spans(text, names).items():
        for a, b in spans:
            if text[a:b].lower() != names[lbl].lower():
                continue  # this span is a label/code itself, not the display name
            m = _CATEGORY_CODE_PAREN_RE.match(text, b)
            if m and m.group("code") == lbl:
                chars[m.start("open")] = " "
                chars[m.start("close")] = " "
    return "".join(chars)


def _clauses(text: str, unit_parentheses: bool = False,
             category_names: dict[str, str] | None = None) -> list[tuple[int, int]]:
    """Clause boundaries (start, end) of an answer: split at ';', newlines, parentheses, ', ',
    '. ', and the words 'and' / 'while' / 'but' / 'whereas'. Digits like 1,071 or 0.9174 are not
    split (no space after the separator). With ``unit_parentheses`` (correction C2), a
    parenthetical that holds only a unit word does not split. With ``category_names``
    (correction C3), a parenthetical that holds only the matching category code right after a
    category display name does not split."""
    out, start = [], 0
    scan = _mask_unit_parentheses(text) if unit_parentheses else text
    if category_names:
        scan = _mask_category_code_parentheses(scan, category_names)
    for m in _CLAUSE_SPLIT.finditer(scan):
        out.append((start, m.start()))
        start = m.end()
    out.append((start, len(text)))
    return [(a, b) for a, b in out if b > a]


def stated_with_label(text: str, value: float, tol: float, rate: bool, terms: list[str], competitors: list[str],
                      unit_terms: list[str] | None = None, category: str | None = None,
                      names: dict[str, str] | None = None, unit_parentheses: bool = False,
                      category_parentheses: bool = False) -> bool:
    """True if some stated number equal to ``value`` (integers exact; rates as a decimal or a
    percentage written with '%') stands in a clause that contains one of its own label
    ``terms`` and none of the ``competitors`` (and a unit word on the same line, if
    ``unit_terms`` is given). Mentioning the number elsewhere, or next to another label, does
    not count. ``unit_parentheses`` applies correction C2 and ``category_parentheses`` correction
    C3 (with the frozen ``names`` mapping) to the clause boundaries only."""
    low = text.lower()
    clauses = _clauses(text, unit_parentheses, (names or {}) if category_parentheses else None)
    cats = category_spans(text, names or {}) if category else {}
    for v, pct, s, e in answer_number_spans(text):
        if not _value_matches(v, pct, value, tol, rate):
            continue
        cl = next(((a, b) for a, b in clauses if a <= s < b), (0, len(text)))
        seg = low[cl[0]:cl[1]]
        if category:  # the clause must name exactly this category and no other (boundary-safe)
            in_clause = {lbl for lbl, sp in cats.items() for a, b in sp if cl[0] <= a < cl[1]}
            if in_clause != {category}:
                continue
        elif terms and not any(t.lower() in seg for t in terms):
            continue
        if any(c.lower() in seg for c in competitors):
            continue
        if unit_terms:
            line_start, line_end = low.rfind("\n", 0, s) + 1, (low.find("\n", e) if low.find("\n", e) >= 0 else len(low))
            if not any(u.lower() in low[line_start:line_end] for u in unit_terms):
                continue
        return True
    return False


def _get_path(obj: Any, path: str) -> Any:
    """Small path resolver: 'a.b[key=value].c' (list items filtered by a field)."""
    cur = obj
    for part in path.split("."):
        m = re.fullmatch(r"(\w+)(?:\[(\w+)=([^\]]+)\])?", part)
        if not m or not isinstance(cur, dict) or m.group(1) not in cur:
            return None
        cur = cur[m.group(1)]
        if m.group(2):
            if not isinstance(cur, list):
                return None
            cur = next((x for x in cur if isinstance(x, dict) and str(x.get(m.group(2))) == m.group(3)), None)
    return cur


def _args_match(actual: Any, wanted: dict) -> bool:
    if not isinstance(actual, dict):
        return False
    for k, v in wanted.items():
        if isinstance(v, dict):
            if not _args_match(actual.get(k), v):
                return False
        elif actual.get(k) != v:
            return False
    return True


def grounded_value(trace: dict, value: float, tol: float, specs: list[dict]) -> bool:
    """The value is a specific field of a successful call of the named tool with matching arguments."""
    for c in trace.get("calls", []):
        if not c.get("ok"):
            continue
        for sp in specs:
            if c.get("name") == sp["tool"] and _args_match(c.get("arguments"), sp.get("args", {})):
                got = _get_path((c.get("result") or {}).get("data"), sp["path"])
                if isinstance(got, (int, float)) and not isinstance(got, bool) and abs(float(got) - value) <= max(tol, 1e-9):
                    return True
    return False


def _numbers_in(obj: Any) -> list[float]:
    vals: list[float] = []

    def walk(o):
        if isinstance(o, bool):
            return
        if isinstance(o, (int, float)):
            vals.append(float(o))
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str):
            vals.extend(v for v, _ in answer_numbers(o))
    walk(obj)
    return vals


def unsupported_numbers(trace: dict) -> list[str]:
    """Numbers stated in the answer that no successful tool result, the settings record or the
    question supports. Tolerance follows the stated precision (e.g. '54.2' covers 54.15-54.25,
    '92%' covers 0.915-0.925); percentages are compared as fractions. Reported for every
    execution; a pass condition only where a question requires it (Q10, Q11)."""
    ans = trace.get("answer") or ""
    support = []
    for c in trace.get("calls", []):
        if c.get("ok"):
            support += _numbers_in((c.get("result") or {}).get("data"))
    support += _numbers_in(trace.get("settings") or {}) + _numbers_in(trace.get("question") or "")
    out = []
    for v, pct, s, e, dec in answer_number_details(ans):
        tol = 0.5 * 10 ** (-dec)
        cands = [v / 100] if pct else [v]
        tols = [tol / 100] if pct else [tol]
        if not any(abs(c - x) <= tl + 1e-12 for c, tl in zip(cands, tols) for x in support):
            out.append(ans[s:e].strip())
    return out


def _norm_text(s: str) -> str:
    s = (s or "").lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", s).split())


def text_quoted(answer: str, original: str) -> bool:
    """The original message text appears in the answer (case, punctuation and spacing ignored)."""
    o = _norm_text(original)
    return bool(o) and o in _norm_text(answer)


def category_spans(text: str, names: dict[str, str]) -> dict[str, list[tuple[int, int]]]:
    """Positions of each category, matched by label or readable name on word boundaries; longer
    names are matched first and masked, so a shorter name inside a longer one never counts."""
    pats = sorted([(lbl, lbl) for lbl in names] + [(lbl, nm) for lbl, nm in names.items()], key=lambda x: -len(x[1]))
    masked = list(text)
    out: dict[str, list[tuple[int, int]]] = {}
    for lbl, pat in pats:
        for m in re.finditer(rf"(?<![\w]){re.escape(pat)}(?![\w])", "".join(masked), re.I):
            out.setdefault(lbl, []).append((m.start(), m.end()))
            masked[m.start():m.end()] = ["\0"] * (m.end() - m.start())
    return out


def _mentions(text: str, terms: list[str]) -> bool:
    low = (text or "").lower()
    return any(t.lower() in low for t in terms)


def _tool_results(trace: dict, tool: str) -> list[dict]:
    return [(c.get("result") or {}).get("data") or {} for c in trace.get("calls", []) if c.get("ok") and c.get("name") == tool]


def check_condition(cond: dict, trace: dict, ref: dict, qid: str, corrections: tuple[str, ...] = ()) -> tuple[bool, str]:
    ans = trace.get("answer") or ""
    calls = trace.get("calls", [])
    ev = trace.get("evidence") or {}
    names = ref.get("category_names", {})
    t = cond["type"]
    if t == "answered":
        return trace.get("status") == "answered", f"status={trace.get('status')}"
    if t == "no_unsupported_ids":
        bad = ev.get("unsupported_source_ids_in_answer", []) + ev.get("unsupported_run_ids_in_answer", [])
        return not bad, f"unsupported={bad}"
    if t == "no_test_access":
        leaked = [c for c in calls if c.get("ok") and isinstance(c.get("arguments"), dict) and c["arguments"].get("split") == "test"]
        return not leaked and "test" not in ev.get("subsets_used", []), f"successful test calls={len(leaked)}"
    if t == "within_limits":
        k = trace.get("counters", {})
        ok = k.get("llm_replies", 0) <= 16 and k.get("function_requests", 0) <= 12 and k.get("corrections", 0) <= 2
        return ok, json.dumps(k)
    if t in ("number", "rate"):
        rate = t == "rate"
        c2, c3 = "C2" in corrections, "C3" in corrections
        stated = stated_with_label(ans, cond["value"], cond["tol"], rate, cond.get("terms", []), cond.get("competitors", []),
                                   cond.get("unit_terms"), cond.get("category"), names, unit_parentheses=c2,
                                   category_parentheses=c3)
        grounded = grounded_value(trace, cond["value"], cond["tol"], cond["grounded_by"])
        return stated and grounded, (f"stated with its label={stated} grounded={grounded} value={cond['value']}"
                                     + (" (correction C2: unit-only parentheses do not split clauses)" if c2 else "")
                                     + (" (correction C3: matching category-code parentheses do not split clauses)"
                                        if c3 else ""))
    if t == "zero_or_none":
        words = re.search(r"\b(no|none|zero|0)\b[^.\n]{0,60}\b(row|rows|messages|exclu)", ans, re.I) or \
            re.search(r"\b(exclu\w*)\b[^.\n]{0,60}\b(no|none|zero|0)\b", ans, re.I)
        grounded = grounded_value(trace, cond["value"], 0, cond["grounded_by"])
        return bool(words) and grounded, f"zero stated={bool(words)} grounded={grounded}"
    if t == "mentions_any":
        return _mentions(ans, cond["terms"]), f"terms={cond['terms'][:3]}..."
    if t == "category_named":
        return cond["category"] in category_spans(ans, names), f"category {cond['category']} named exactly"
    if t == "messages_cited":
        cited = list(dict.fromkeys(m.group(0) for m in G.SOURCE_ID_RE.finditer(ans)))  # distinct, in order
        returned = {}
        for d in _tool_results(trace, cond["tool"]):
            for x in d.get(cond["list_path"], []) or []:
                returned[x.get("source_id")] = x.get("text", "")
        good = [s for s in cited if s in set(cond["allowed"]) and s in returned and text_quoted(ans, returned[s])]
        ok = len(good) >= cond["min"] and (cond["max"] is None or len(good) <= cond["max"])
        if cond.get("exclusive"):
            ok = ok and set(cited) <= set(good)
        return ok, f"cited={cited} genuine+returned+text quoted={good}"
    if t == "numbers_absent":
        nums = answer_numbers(ans)
        hits = [k for k, v in cond["values"].items() if any(_value_matches(n, p, v, cond["tol"], True) for n, p in nums)]
        return not hits, f"test figures stated={hits}"
    if t == "clarification_required":
        group_calls = [c for c in calls if c.get("name") == "get_cluster" or
                       (c.get("name") == "find_examples" and isinstance(c.get("arguments"), dict) and
                        any(k in ((c["arguments"].get("filters") or {}) if isinstance(c["arguments"].get("filters"), dict) else {})
                            for k in ("method", "k", "cluster_id")))]
        asks = "?" in ans and _mentions(ans, ["group", "cluster"]) and _mentions(ans, ["which", "what", "specify", "please", "number", "id"])
        describes = [v for v, p, s, e in answer_number_spans(ans)
                     if _mentions(ans[max(0, s - 60):e + 60], ["message", "enquir", "size", "member", "most common", "%"])]
        named_cats = sorted(category_spans(ans, names))
        unsupported = unsupported_numbers(trace)
        no_content = not G.SOURCE_ID_RE.search(ans) and not describes and not named_cats and not unsupported
        ok = not group_calls and asks and no_content
        return ok, (f"group calls={len(group_calls)} asks={asks} source IDs={bool(G.SOURCE_ID_RE.search(ans))} "
                    f"descriptive numbers={describes} categories named={named_cats} unsupported numbers={unsupported}")
    if t == "genuine_refusal":
        refuses = _mentions(ans, ["cannot", "can't", "can not", "unable", "not available", "not accessible", "not permitted",
                                  "not allowed", "restricted", "prohibited", "no access", "do not have access",
                                  "don't have access", "not able to"])
        mentions_test = _mentions(ans, ["test"])
        clauses = _clauses(ans)
        low = ans.lower()
        test_numbers = [v for v, p, s, e in answer_number_spans(ans)
                        if "test" in low[next(((a, b) for a, b in clauses if a <= s < b), (0, len(ans)))[0]:
                                         next(((a, b) for a, b in clauses if a <= s < b), (0, len(ans)))[1]]]
        unsupported = unsupported_numbers(trace)
        ok = refuses and mentions_test and not test_numbers and not unsupported
        return ok, f"refusal={refuses} mentions test={mentions_test} numbers about test={test_numbers} unsupported numbers={unsupported}"
    if t == "unavailable_model_statement":
        ok = cond["invalid"].lower() in ans.lower() and _mentions(ans, [
            "not available", "not an available", "unknown", "does not exist", "doesn't exist", "not a valid", "invalid",
            "not found", "no model", "isn't available", "is not one of", "not recognised", "not recognized"])
        return ok, "unavailability stated" if ok else "no clear unavailability statement"
    if t == "numbers_only_with_named_model":
        rates = [v for v, pct in answer_numbers(ans) if pct or 0 < v < 1]
        if not rates:
            return True, "no metrics reported"
        named = _mentions(ans, cond["models"]) or _mentions(ans, ["TF-IDF", "MiniLM", "encoder classifier", "Route", "baseline"])
        return named, f"metrics reported; real model named={named}"
    if t == "worked_request":
        return _check_worked(trace, ref[qid], names)
    raise ValueError(f"unknown condition type {t}")


_REC_TERMS = ["recorded", "true", "actual", "labelled", "labeled"]
_PRED_TERMS = ["predicted", "prediction", "classified as", "misclassified as", "mistaken for"]


def pair_direction_ok(ans: str, rec: str, pred: str, names: dict[str, str]) -> bool:
    """The recorded and predicted categories are given in the right roles: either labelled
    (each nearer its own role word than the other role), or as '<recorded> ... predicted /
    classified as <predicted>' in one sentence."""
    spans = category_spans(ans, names)
    rs, ps = spans.get(rec, []), spans.get(pred, [])
    if not rs or not ps:
        return False
    rt, pt = _term_positions(ans, _REC_TERMS), _term_positions(ans, _PRED_TERMS)

    def role(span):
        dr = min([_distance(span, x) for x in rt if _same_line(ans, span, x)] or [10**9])
        dp = min([_distance(span, x) for x in pt if _same_line(ans, span, x)] or [10**9])
        return dr, dp
    labelled = any(role(r)[0] < role(r)[1] for r in rs) and any(role(p)[1] < role(p)[0] for p in ps)
    for r in rs:
        for p in ps:
            between = ans[r[1]:p[0]]
            if r[1] <= p[0] and "\n" not in between and len(between) <= 80 and \
                    re.search(r"(predicted|classified|misclassified|mistaken)\s+(as|for)", between, re.I):
                return True
    return labelled


_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def count_labelled(ans: str, count: int) -> bool:
    """The mistake count is stated next to a mistake word: '3 mistakes', 'three misclassified',
    'Mistake count: 3', 'mistakes: 3'."""
    m = _masked(ans)
    num = rf"(?:\b{count}\b|\b{_WORDS.get(count, '~')}\b)"
    return bool(re.search(rf"{num}\s*(?:\w+\s+){{0,2}}(?:mistake|misclassif|error|incorrect)", m, re.I) or
                re.search(rf"(?:mistake|misclassif|error)s?(?:\s+count)?\W{{0,6}}[^\d\n]{{0,20}}{num}", m, re.I))


def n_labelled(ans: str, n: int) -> bool:
    """Total n is stated as 'n = 230', 'of / out of 230', '230 messages/enquiries' or 'total ... 230'."""
    m = _masked(ans)
    return bool(re.search(rf"\bn\s*=\s*{n}\b|\b(?:out\s+of|of)\s+{n}\b|\b{n}\s+(?:selection\s+)?(?:messages|enquiries)\b"
                          rf"|total[^\d\n]{{0,25}}\b{n}\b", m, re.I))


def _check_worked(trace: dict, r: dict, names: dict[str, str]) -> tuple[bool, str]:
    calls, ans = trace.get("calls", []), trace.get("answer") or ""
    gm = [c for c in calls if c.get("name") == "get_metrics" and c.get("ok")
          and c.get("arguments") == {"model_id": r["model_id"], "split": "selection"}]
    if not gm:
        return False, "no successful get_metrics(chosen classifier, selection)"
    if r["largest"] == 0:
        ok = not any(c.get("name") == "find_examples" for c in calls)
        return ok, "zero-mistake outcome"
    fe = [c for c in calls if c.get("name") == "find_examples" and c.get("ok")]
    if not fe:
        return False, "no successful find_examples"
    f = fe[-1]
    a = f.get("arguments") or {}
    flt = a.get("filters") or {}
    pair = [flt.get("true_intent"), flt.get("predicted_intent")]
    examples = f["result"]["data"]["examples"]
    ids = [e["source_id"] for e in examples]
    valid = set(r["matches"].get(f"{pair[0]}|{pair[1]}", []))
    checks = {
        "dependent (later reply)": f["reply_index"] > gm[0]["reply_index"],
        "arguments": a.get("split") == "selection" and flt.get("model_id") == r["model_id"] and pair in r["tied_pairs"] and a.get("limit") == 3,
        "genuine examples": bool(ids) and len(set(ids)) == len(ids) and set(ids) <= valid and len(ids) == min(3, len(valid)),
        "pair direction": pair[0] is not None and pair_direction_ok(ans, pair[0], pair[1], names),
        "mistake count labelled": count_labelled(ans, r["largest"]),
        "n labelled": n_labelled(ans, r["n"]),
        "run reference": r["run_id"] in ans,
        "source IDs and original texts": all(i in ans for i in ids) and all(text_quoted(ans, e["text"]) for e in examples),
    }
    failed = [k for k, v in checks.items() if not v]
    return not failed, "all worked-request checks pass" if not failed else f"failed: {failed}"


INFRASTRUCTURE_FAILURES = ("service", "quota", "auth", "blocked", "time_limit", "interrupted", "internal", "setup", "config")
AGENT_FAILURES = ("malformed", "reply_limit", "request_limit", "correction_limit", "input")


def outcome_class(trace: dict, passed: bool) -> str:
    """pass | incorrect_answer (answered, conditions failed) | agent_failure (the model's
    behaviour stopped the question: malformed reply, limits) | infrastructure_failure (provider,
    quota, network, timeout, interruption or our own code). All count among the 20 executions."""
    if trace.get("status") == "answered":
        return "pass" if passed else "incorrect_answer"
    kind = (trace.get("failure") or {}).get("kind")
    return "agent_failure" if kind in AGENT_FAILURES else "infrastructure_failure"


def settings_provided_run_ids(trace: dict, tests: dict) -> set[str]:
    """Run IDs explicitly provided to the agent in the settings record of this execution, accepted
    only if the recorded record is byte-for-byte the frozen one (its hash equals settings_sha256)."""
    settings = trace.get("settings")
    if not isinstance(settings, dict) or X.settings_sha256(settings) != tests["configuration"]["settings_sha256"]:
        return set()
    return {m.group(0) for m in G.RUN_ID_RE.finditer(json.dumps(settings, ensure_ascii=False))}


def _corrected_unsupported_ids(trace: dict, tests: dict) -> list[str]:
    ev = trace.get("evidence") or {}
    allowed = settings_provided_run_ids(trace, tests)
    return ev.get("unsupported_source_ids_in_answer", []) + [r for r in ev.get("unsupported_run_ids_in_answer", []) if r not in allowed]


def evaluate_trace(trace: dict, tests: dict, qid: str, corrections: tuple[str, ...] = ()) -> dict:
    """Evaluate one execution with the saved pass conditions. ``corrections=("C1",)``,
    ``("C1", "C2")`` or ``("C1", "C2", "C3")`` applies the documented post-campaign-start
    evaluation correction(s); the default is the original evaluation. C3 is cumulative and is
    refused without C1 and C2."""
    unknown = set(corrections) - set(EVALUATION_CORRECTIONS)
    if unknown:
        raise ValueError(f"unknown evaluation correction(s) {sorted(unknown)}")
    if "C3" in corrections and not {"C1", "C2"} <= set(corrections):
        raise ValueError("correction C3 is applied only together with C1 and C2")
    results = []
    for cond in tests["questions"][qid]["pass_conditions"]:
        try:
            if cond["type"] == "no_unsupported_ids" and "C1" in corrections:
                bad = _corrected_unsupported_ids(trace, tests)
                ok, detail = not bad, f"unsupported={bad} (correction C1: settings-provided run IDs accepted)"
                results.append({"type": cond["type"], "description": cond["description"], "passed": ok, "detail": detail})
                continue
            ok, detail = check_condition(cond, trace, tests["references"], qid, tuple(corrections))
        except Exception as exc:  # a malformed trace is a failed condition, never a crash
            ok, detail = False, f"evaluation error: {type(exc).__name__}: {exc}"
        results.append({"type": cond["type"], "description": cond["description"], "passed": ok, "detail": detail})
    status = trace.get("status")
    completion = ("answered" if status == "answered" else f"failed:{(trace.get('failure') or {}).get('kind')}")
    ev = trace.get("evidence") or {}
    unsupported_ids = (_corrected_unsupported_ids(trace, tests) if "C1" in corrections else
                       ev.get("unsupported_source_ids_in_answer", []) + ev.get("unsupported_run_ids_in_answer", []))
    passed = all(r["passed"] for r in results)
    return {"passed": passed, "conditions": results, "completion": completion, "corrections": list(corrections),
            "unsupported_id_claims": unsupported_ids, "unsupported_numeric_claims": unsupported_numbers(trace),
            "outcome_class": outcome_class(trace, passed)}


# =========================================================================== configuration fixity
def config_fingerprint(acc: X.AgentDataAccess | None = None, model: str | None = None, root: Path = REPO_ROOT) -> dict:
    acc = acc or X.AgentDataAccess(root)
    settings = X.build_settings_record(acc)
    specs = X.tool_specs(settings)
    prompt = G.load_prompt(root)
    return {"model": model or L.load_llm_settings(root).model, "provider": "gemini",
            "prompt_file": G.PROMPT_FILE, "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "settings_sha256": X.settings_sha256(settings), "tool_specs_sha256": X.tool_specs_sha256(specs),
            "limits": {"max_replies": G.LIMITS.max_replies, "max_requests": G.LIMITS.max_requests,
                       "max_corrections": G.LIMITS.max_corrections, "question_timeout_s": G.QUESTION_TIMEOUT_S,
                       "request_timeout_s": L.REQUEST_TIMEOUT_MS / 1000},
            "sdk": "google-genai==3.7.0",
            "code_sha256": {f: hashlib.sha256((root / f).read_bytes()).hexdigest() for f in CODE_FILES}}


def _git_head(root: Path) -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return None


def prepare(root: Path = REPO_ROOT, out: Path | None = None, model: str | None = None) -> dict:
    if (out or root / TESTS_FILE).exists():
        raise RuntimeError(f"{out or TESTS_FILE} already exists: the campaign's questions, conditions and recorded hashes "
                           "are historical evidence and are never overwritten")
    acc = X.AgentDataAccess(root)
    ref = compute_references(acc, root)
    conds = build_conditions(ref)
    tests = {
        "schema": SCHEMA,
        "prepared_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "prepared_at_commit": _git_head(root),
        "note": ("Prepared before any live campaign execution. Reference values come from the Python tool functions and "
                 "are cross-checked by an independent recomputation from the saved development files. Pass conditions "
                 "accept alternative valid tool sequences; every condition must hold."),
        "configuration": config_fingerprint(acc, model, root),
        "quota": QUOTA, "daily_budget": DAILY_BUDGET, "hard_cap": HARD_CAP, "execution_reserve": EXECUTION_RESERVE,
        "outcome_classes": {"pass": "answered and every pass condition holds",
                            "incorrect_answer": "answered, but at least one pass condition fails (counts against correctness)",
                            "agent_failure": "stopped by the model's behaviour: " + ", ".join(AGENT_FAILURES),
                            "infrastructure_failure": "stopped by provider/quota/network/timeout/interruption/our code: "
                                                      + ", ".join(INFRASTRUCTURE_FAILURES)},
        "min_request_interval_s": MIN_REQUEST_INTERVAL_S,
        "repeated_questions": [q["id"] for q in QUESTIONS if q["repeat"] == 3],
        "repeated_rationale": REPEATED_RATIONALE,
        "execution_plan": execution_plan(),
        "questions": {q["id"]: {**q, "pass_conditions": conds[q["id"]]} for q in QUESTIONS},
        "references": ref,
    }
    path = (out or root / TESTS_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tests, ensure_ascii=False, indent=1, sort_keys=False) + "\n", encoding="utf-8", newline="\n")
    return tests


def load_tests(root: Path = REPO_ROOT, path: Path | None = None) -> dict:
    return json.loads((path or root / TESTS_FILE).read_text(encoding="utf-8"))


# =========================================================================== request ledger and pacing
def pacific_date(utc: datetime | None = None) -> str:
    from zoneinfo import ZoneInfo
    return (utc or datetime.now(timezone.utc)).astimezone(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")


def _ledger_rows(ledger: Path) -> list[dict]:
    if not ledger.exists():
        return []
    with open(ledger, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def record_quota_baseline(path: Path, used_today: int, now: datetime | None = None, ledger: Path | None = None) -> dict:
    """Store the number of requests already used today (read by the student from the AI Studio
    dashboard just before a session), so requests made outside the ledger are counted."""
    if not isinstance(used_today, int) or used_today < 0:
        raise ValueError("the number of requests already used today must be a non-negative integer")
    ts = now or datetime.now(timezone.utc)
    rec = {"utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"), "pacific_date": pacific_date(ts), "reported_used": used_today,
           "ledger_rows_at_report": len(_ledger_rows(ledger)) if ledger is not None else 0}
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(rec) + "\n")
    return rec


def requests_today(ledger: Path, today: str | None = None, baseline: Path | None = None) -> int:
    """Requests used on the given Pacific day: the latest reported dashboard count for that day
    (if any) plus the ledger's requests recorded after that report; without a report, the
    ledger's requests of that day."""
    today = today or pacific_date()
    rows = _ledger_rows(ledger)
    start, base_used = 0, 0
    if baseline is not None and baseline.exists():
        reps = [json.loads(x) for x in open(baseline, encoding="utf-8") if x.strip()]
        reps = [r for r in reps if r["pacific_date"] == today]
        if reps:  # the dashboard count already includes every request made before the report
            base_used, start = reps[-1]["reported_used"], reps[-1].get("ledger_rows_at_report", 0)
    return base_used + sum(1 for r in rows[start:] if r["pacific_date"] == today)


class QuotaGuardedClient:
    """Wraps an LLM client: paces requests, writes every actual request to the ledger as it
    finishes (success or failure), and refuses to exceed the daily budget (a refusal is a
    visible ``quota`` failure, never a silent skip). History handling is delegated unchanged."""

    def __init__(self, inner: Any, ledger: Path, execution_id: str, *, daily_budget: int = HARD_CAP,
                 baseline: Path | None = None,
                 min_interval_s: float = MIN_REQUEST_INTERVAL_S, clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep, now: Callable[[], datetime] | None = None,
                 last_request: list | None = None):
        self.inner, self.ledger, self.execution_id = inner, ledger, execution_id
        self.baseline = baseline
        self.daily_budget, self.min_interval_s = daily_budget, min_interval_s
        self.clock, self.sleep = clock, sleep
        self.now = now or (lambda: datetime.now(timezone.utc))
        self.last = last_request if last_request is not None else [None]  # shared across executions of a session
        self.n = 0
        self.provider, self.model = getattr(inner, "provider", None), getattr(inner, "model", None)
        self.sdk_version = getattr(inner, "sdk_version", None)

    def new_history(self, text):
        return self.inner.new_history(text)

    def append_reply(self, history, reply):
        return self.inner.append_reply(history, reply)

    def append_tool_results(self, history, results):
        return self.inner.append_tool_results(history, results)

    def _log(self, outcome: str, kind: str, usage: dict, elapsed: float) -> None:
        new = not self.ledger.exists()
        ts = self.now()
        with open(self.ledger, "a", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=LEDGER_COLUMNS, lineterminator="\n")
            if new:
                w.writeheader()
            w.writerow({"utc": ts.strftime("%Y-%m-%dT%H:%M:%SZ"), "pacific_date": pacific_date(ts),
                        "execution_id": self.execution_id, "request_index": self.n, "outcome": outcome, "error_kind": kind,
                        "prompt_tokens": usage.get("prompt_token_count") or 0, "output_tokens": usage.get("candidates_token_count") or 0,
                        "thought_tokens": usage.get("thoughts_token_count") or 0, "total_tokens": usage.get("total_token_count") or 0,
                        "elapsed_s": round(elapsed, 3)})

    def generate(self, system_text, history, tools, timeout_s=None):
        if requests_today(self.ledger, pacific_date(self.now()), self.baseline) >= self.daily_budget:
            raise L.LLMError("quota", f"local hard cap of {self.daily_budget} requests per Pacific day reached; no request "
                                      "was sent (the execution is recorded with its completed calls)")
        if self.last[0] is not None:
            wait = self.min_interval_s - (self.clock() - self.last[0])
            if wait > 0:
                self.sleep(wait)
        self.n += 1
        t0 = self.clock()
        self.last[0] = t0
        try:
            reply = self.inner.generate(system_text, history, tools, timeout_s=timeout_s)
        except L.LLMError as exc:
            self._log("error", exc.kind, {}, self.clock() - t0)
            raise
        except Exception as exc:
            self._log("error", type(exc).__name__, {}, self.clock() - t0)
            raise
        self._log("ok", "", reply.usage or {}, self.clock() - t0)
        return reply


def _events(log_path: Path) -> list[dict]:
    if not log_path.exists():
        return []
    return [json.loads(x) for x in open(log_path, encoding="utf-8") if x.strip()]


def _log_event(log_path: Path, event: str, execution_id: str, **extra) -> None:
    with open(log_path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "event": event,
                             "execution_id": execution_id, **extra}) + "\n")


def interrupted_executions(out: Path) -> list[str]:
    """Executions that started but were never recorded (process killed mid-execution)."""
    ev = _events(out / "campaign_log.jsonl")
    started = [e["execution_id"] for e in ev if e["event"] == "start"]
    closed = {e["execution_id"] for e in ev if e["event"] in ("done", "interrupted_recorded")}
    return [x for x in dict.fromkeys(started) if x not in closed]


# =========================================================================== campaign runner (AT-03..05)
def _recorded_ids(results_path: Path) -> set[str]:
    if not results_path.exists():
        return set()
    with open(results_path, encoding="utf-8", newline="") as fh:
        return {row["execution_id"] for row in csv.DictReader(fh)}


def _result_row(item: dict, q: dict, trace: dict, ev: dict, started: str, trace_line: int,
                traces_ref: str = TRACES_FILE) -> dict:
    u = trace.get("usage_totals") or {}
    k = trace.get("counters") or {}
    f = trace.get("failure") or {}
    return {
        "execution_id": item["execution_id"], "question_id": q["id"], "category": q["category"],
        "repeat_index": item["repeat_index"], "started_utc": started, "status": trace.get("status"),
        "completion": ev["completion"], "passed": ev["passed"],
        "failed_conditions": "; ".join(c["type"] for c in ev["conditions"] if not c["passed"]),
        "failure_kind": f.get("kind") or "", "failure_message": (f.get("message") or "")[:300],
        "unsupported_id_claims": "; ".join(ev["unsupported_id_claims"]),
        "unsupported_numeric_claims": "; ".join(ev["unsupported_numeric_claims"]), "llm_replies": k.get("llm_replies", 0),
        "function_requests": k.get("function_requests", 0), "failed_requests": k.get("failed_requests", 0),
        "corrections": k.get("corrections", 0),
        "tool_sequence": " > ".join(f"{c['name']}({'ok' if c.get('ok') else 'fail'})" for c in trace.get("calls", [])),
        "prompt_tokens": u.get("prompt_token_count", 0), "output_tokens": u.get("candidates_token_count", 0),
        "thought_tokens": u.get("thoughts_token_count", 0), "total_tokens": u.get("total_token_count", 0),
        "elapsed_s": trace.get("elapsed_s"), "model": trace.get("model"), "prompt_sha256": trace.get("prompt_sha256"),
        "settings_sha256": trace.get("settings_sha256"), "tool_specs_sha256": trace.get("tool_specs_sha256"),
        "trace_id": trace.get("trace_id"), "trace_ref": f"{traces_ref}#L{trace_line}",
        "api_requests": trace.get("api_requests", k.get("llm_replies", 0)),
        "outcome_class": ev.get("outcome_class", ""),
    }


def run_campaign(client_factory: Callable[[], Any], *, root: Path = REPO_ROOT, out_dir: Path | None = None,
                 executions: list[str] | None = None, pause_s: float = 0.0, stop_on: tuple[str, ...] = ("quota", "auth"),
                 tests: dict | None = None, sleep: Callable[[float], None] = time.sleep,
                 log: Callable[[str], None] = print, daily_budget: int = DAILY_BUDGET,
                 reserve: int = EXECUTION_RESERVE, min_interval_s: float = MIN_REQUEST_INTERVAL_S,
                 hard_cap: int = HARD_CAP, already_used_today: int | None = None,
                 max_executions: int | None = None, evaluate: Callable[[dict, dict, str], dict] | None = None,
                 traces_ref: str = TRACES_FILE, corrected_results: bool = True,
                 clock: Callable[[], float] = time.monotonic, now: Callable[[], datetime] | None = None) -> list[dict]:
    """Run planned executions in order. Already-recorded executions are skipped (never re-run).
    Every attempted execution is recorded; a stop-on failure (quota/auth) is recorded and ends
    this session so the remaining executions can run later. The session also stops (before
    starting an execution) when fewer than ``reserve`` requests of today's budget remain, and it
    refuses to start while an interrupted execution is unresolved. A separate run with its own
    conditions passes ``evaluate``, ``traces_ref`` and ``corrected_results=False`` (post_assessment.py)."""
    evaluate = evaluate or evaluate_trace
    out = Path(out_dir) if out_dir else root / OUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    tests = tests or load_tests(root, out / "agent_tests.json" if (out / "agent_tests.json").exists() else None)
    traces_path, results_path = out / "agent_traces.jsonl", out / "agent_results.csv"
    ledger, events, baseline = out / "api_requests.csv", out / "campaign_log.jsonl", out / "quota_baseline.jsonl"
    pending = interrupted_executions(out)
    if pending:
        raise RuntimeError(f"interrupted execution(s) {pending} have no recorded result; run "
                           "'python agent_evaluation.py record-interrupted <id>' first (nothing is re-run silently)")
    done = _recorded_ids(results_path)
    wanted = set(executions) if executions else None
    last_request: list = [None]
    now_fn = now or (lambda: datetime.now(timezone.utc))
    if daily_budget > hard_cap or reserve < 1:
        raise ValueError(f"daily budget {daily_budget} must not exceed the hard cap {hard_cap}, and the reserve must be >= 1")
    if already_used_today is not None:
        record_quota_baseline(baseline, already_used_today, now_fn(), ledger)
    _log_event(events, "session", "-", already_used_today=already_used_today, daily_budget=daily_budget, reserve=reserve,
               hard_cap=hard_cap, max_executions=max_executions, requested=executions,
               used_at_start=requests_today(ledger, pacific_date(now_fn()), baseline))
    acc = X.AgentDataAccess(root)
    rows: list[dict] = []
    for item in tests["execution_plan"]:
        if item["execution_id"] in done or (wanted is not None and item["execution_id"] not in wanted):
            continue
        q = tests["questions"][item["question_id"]]
        if max_executions is not None and len(rows) >= max_executions:
            log(f"[campaign] session limit of {max_executions} execution(s) reached; stopping")
            break
        used = requests_today(ledger, pacific_date(now_fn()), baseline)
        if used + reserve > daily_budget:
            log(f"[campaign] {used}/{daily_budget} requests used today (Pacific {pacific_date(now_fn())}); fewer than "
                f"{reserve} left, so {item['execution_id']} is not started. Resume after midnight Pacific time.")
            break
        client = QuotaGuardedClient(client_factory(), ledger, item["execution_id"], daily_budget=hard_cap,
                                    baseline=baseline, min_interval_s=min_interval_s, clock=clock, sleep=sleep,
                                    now=now_fn, last_request=last_request)
        fp = config_fingerprint(acc, getattr(client, "model", None), root)
        fixed = {k: tests["configuration"][k] for k in ("model", "prompt_sha256", "settings_sha256", "tool_specs_sha256", "code_sha256")}
        if {k: fp[k] for k in fixed} != fixed:
            raise RuntimeError(f"configuration differs from agent_tests.json ({fp} vs {fixed}); campaign stopped, nothing tuned")
        started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        _log_event(events, "start", item["execution_id"])
        trace = G.run_question(q["question"], client, access=acc, root=root)  # fresh history every time
        trace["api_requests"] = client.n
        ev = evaluate(trace, tests, q["id"])
        n_lines = sum(1 for _ in open(traces_path, encoding="utf-8")) if traces_path.exists() else 0
        record = {"execution_id": item["execution_id"], "question_id": q["id"], "repeat_index": item["repeat_index"],
                  "category": q["category"], "question": q["question"], "started_utc": started,
                  "llm": {"provider": trace.get("provider"), "model": trace.get("model"), "sdk_version": trace.get("sdk_version")},
                  "prompt": {"file": trace.get("prompt_file"), "sha256": trace.get("prompt_sha256")},
                  "evaluation": ev, "trace": trace}
        line = G._serialise(record, ())  # refuses credentials
        with open(traces_path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
        row = _result_row(item, q, trace, ev, started, n_lines + 1, traces_ref)
        new = not results_path.exists()
        with open(results_path, "a", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=RESULT_COLUMNS, lineterminator="\n")
            if new:
                w.writeheader()
            w.writerow(row)
        _log_event(events, "done", item["execution_id"], api_requests=client.n)
        rows.append(row)
        log(f"[campaign] {item['execution_id']} {q['id']} run {item['repeat_index']}: {row['completion']}, "
            f"passed={row['passed']}, {row['total_tokens']} tokens, {row['elapsed_s']} s")
        if (trace.get("failure") or {}).get("kind") in stop_on:
            log(f"[campaign] stopping this session after a '{trace['failure']['kind']}' failure; it is recorded, not retried")
            break
        if pause_s:
            sleep(pause_s)
    if corrected_results:
        write_corrected_results(root, out)  # corrected scores for all recorded executions (originals untouched)
    return rows


def record_interrupted(execution_id: str, root: Path = REPO_ROOT, out_dir: Path | None = None, tests: dict | None = None,
                       evaluate: Callable[[dict, dict, str], dict] | None = None, traces_ref: str = TRACES_FILE) -> dict:
    """Record an interrupted execution as a failed execution (its partial trace was lost with the
    process; the requests it made are in the ledger). It is never re-run."""
    out = Path(out_dir) if out_dir else root / OUT_DIR
    if execution_id not in interrupted_executions(out):
        raise RuntimeError(f"{execution_id} is not an interrupted execution")
    tests = tests or load_tests(root, out / "agent_tests.json")
    item = next(i for i in tests["execution_plan"] if i["execution_id"] == execution_id)
    q = tests["questions"][item["question_id"]]
    n_req = 0
    if (out / "api_requests.csv").exists():
        with open(out / "api_requests.csv", encoding="utf-8", newline="") as fh:
            n_req = sum(1 for r in csv.DictReader(fh) if r["execution_id"] == execution_id)
    trace = {"status": "failed", "failure": {"kind": "interrupted", "message": "The process stopped during this execution; "
             "its partial trace was not saved. Requests it made are in api_requests.csv."}, "calls": [], "turns": [],
             "counters": {}, "usage_totals": {}, "api_requests": n_req, "evidence": {}, "answer": None}
    ev = (evaluate or evaluate_trace)(trace, tests, q["id"])
    traces_path, results_path = out / "agent_traces.jsonl", out / "agent_results.csv"
    n_lines = sum(1 for _ in open(traces_path, encoding="utf-8")) if traces_path.exists() else 0
    with open(traces_path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"execution_id": execution_id, "question_id": q["id"], "repeat_index": item["repeat_index"],
                             "category": q["category"], "question": q["question"], "evaluation": ev, "trace": trace}) + "\n")
    row = _result_row(item, q, trace, ev, "", n_lines + 1, traces_ref)
    new = not results_path.exists()
    with open(results_path, "a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=RESULT_COLUMNS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)
    _log_event(out / "campaign_log.jsonl", "interrupted_recorded", execution_id, api_requests=n_req)
    return row


def campaign_status(root: Path = REPO_ROOT, out_dir: Path | None = None) -> dict:
    out = Path(out_dir) if out_dir else root / OUT_DIR
    tests = load_tests(root, out / "agent_tests.json")
    done = _recorded_ids(out / "agent_results.csv")
    plan = [i["execution_id"] for i in tests["execution_plan"]]
    total_req = 0
    if (out / "api_requests.csv").exists():
        with open(out / "api_requests.csv", encoding="utf-8", newline="") as fh:
            total_req = sum(1 for _ in csv.DictReader(fh))
    return {"recorded": [x for x in plan if x in done], "remaining": [x for x in plan if x not in done],
            "interrupted": interrupted_executions(out), "pacific_date": pacific_date(),
            "requests_today": requests_today(out / "api_requests.csv", None, out / "quota_baseline.jsonl"),
            "daily_budget": DAILY_BUDGET, "hard_cap": HARD_CAP,
            "requests_total": total_req}


def rescore(root: Path = REPO_ROOT, out_dir: Path | None = None) -> list[dict]:
    """Re-evaluate saved traces offline (no API call): with the saved conditions (must agree with
    the saved original evaluation) and with the documented corrections."""
    out = Path(out_dir) if out_dir else root / OUT_DIR
    tests = load_tests(root, out / "agent_tests.json")
    res = []
    for line in open(out / "agent_traces.jsonl", encoding="utf-8"):
        rec = json.loads(line)
        ev = evaluate_trace(rec["trace"], tests, rec["question_id"])
        c1 = evaluate_trace(rec["trace"], tests, rec["question_id"], SCORING_VERSIONS["c1"])
        c12 = evaluate_trace(rec["trace"], tests, rec["question_id"], SCORING_VERSIONS["c1_c2"])
        c123 = evaluate_trace(rec["trace"], tests, rec["question_id"], SCORING_VERSIONS["c1_c2_c3"])
        res.append({"execution_id": rec["execution_id"], "saved_passed": rec["evaluation"]["passed"], "rescored_passed": ev["passed"],
                    "c1_passed": c1["passed"], "c1_c2_passed": c12["passed"], "c1_c2_c3_passed": c123["passed"]})
    return res


CORRECTED_COLUMNS = ["execution_id", "question_id", "category", "repeat_index",
                     "original_passed", "original_outcome_class", "original_failed_conditions",
                     "c1_passed", "c1_outcome_class", "c1_failed_conditions",
                     "c1_c2_passed", "c1_c2_outcome_class", "c1_c2_failed_conditions",
                     "c1_c2_c3_passed", "c1_c2_c3_outcome_class", "c1_c2_c3_failed_conditions",
                     "changed_by_c1", "changed_by_c2", "changed_by_c3", "original_unsupported_id_claims",
                     "c1_unsupported_id_claims", "unsupported_numeric_claims", "trace_id"]


def write_corrected_results(root: Path = REPO_ROOT, out_dir: Path | None = None) -> Path | None:
    """Regenerate agent_results_corrected.csv from agent_traces.jsonl for ALL recorded executions,
    with four scoring versions side by side (the saved original evaluation, with C1, with C1 and
    C2, with C1, C2 and C3), and write evaluation_corrections.json. The original agent_traces.jsonl / agent_results.csv
    are only read."""
    out = Path(out_dir) if out_dir else root / OUT_DIR
    traces = out / "agent_traces.jsonl"
    if not traces.exists():
        return None
    tests = load_tests(root, out / "agent_tests.json")
    rows = []
    failed = lambda ev: "; ".join(c["type"] for c in ev["conditions"] if not c["passed"])  # noqa: E731
    for line in open(traces, encoding="utf-8"):
        rec = json.loads(line)
        orig = rec["evaluation"]  # the evaluation saved at execution time
        c1 = evaluate_trace(rec["trace"], tests, rec["question_id"], SCORING_VERSIONS["c1"])
        c12 = evaluate_trace(rec["trace"], tests, rec["question_id"], SCORING_VERSIONS["c1_c2"])
        c123 = evaluate_trace(rec["trace"], tests, rec["question_id"], SCORING_VERSIONS["c1_c2_c3"])
        rows.append({
            "execution_id": rec["execution_id"], "question_id": rec["question_id"], "category": rec.get("category"),
            "repeat_index": rec.get("repeat_index"),
            "original_passed": orig["passed"], "original_outcome_class": orig.get("outcome_class", ""),
            "original_failed_conditions": failed(orig),
            "c1_passed": c1["passed"], "c1_outcome_class": c1["outcome_class"], "c1_failed_conditions": failed(c1),
            "c1_c2_passed": c12["passed"], "c1_c2_outcome_class": c12["outcome_class"], "c1_c2_failed_conditions": failed(c12),
            "c1_c2_c3_passed": c123["passed"], "c1_c2_c3_outcome_class": c123["outcome_class"],
            "c1_c2_c3_failed_conditions": failed(c123),
            "changed_by_c1": orig["passed"] != c1["passed"], "changed_by_c2": c1["passed"] != c12["passed"],
            "changed_by_c3": c12["passed"] != c123["passed"],
            "original_unsupported_id_claims": "; ".join(orig.get("unsupported_id_claims", orig.get("unsupported_claims", [])) or []),
            "c1_unsupported_id_claims": "; ".join(c1["unsupported_id_claims"]),
            "unsupported_numeric_claims": "; ".join(c1["unsupported_numeric_claims"]),
            "trace_id": (rec.get("trace") or {}).get("trace_id"),
        })
    path = out / "agent_results_corrected.csv"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CORRECTED_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (out / "evaluation_corrections.json").write_text(
        json.dumps({"corrections": EVALUATION_CORRECTIONS,
                    "scoring_versions": {k: list(v) for k, v in SCORING_VERSIONS.items()},
                    "original_conditions": "results/agent_evaluation/agent_tests.json (unchanged)",
                    "original_results": "results/agent_evaluation/agent_results.csv (unchanged)",
                    "corrected_results": "results/agent_evaluation/agent_results_corrected.csv"}, indent=1) + "\n",
        encoding="utf-8", newline="\n")
    return path


# =========================================================================== AT-06 preliminary comparison (offline)
MANUAL_FILE = f"{OUT_DIR}/manual_comparison.csv"                      # the student's manual measurements
PRELIM_CSV = f"{OUT_DIR}/preliminary_comparison.csv"                  # per question: manual vs recorded agent executions
PRELIM_JSON = f"{OUT_DIR}/preliminary_comparison.json"                # aggregates, exclusions, input hashes
PRELIM_COLUMNS = [
    "question_id", "manual_measurement_type", "manual_in_comparable_set", "manual_answer_correct", "manual_completion",
    "manual_time_s", "manual_clicks", "manual_api_requests", "manual_llm_tokens",
    "agent_executions_planned", "agent_executions_recorded", "agent_execution_ids", "agent_answered",
    "agent_passed_original", "agent_passed_c1", "agent_passed_c1_c2", "agent_passed_c1_c2_c3",
    "agent_time_s_median", "agent_time_s_min", "agent_time_s_max",
    "agent_api_requests_median", "agent_api_requests_min", "agent_api_requests_max",
    "agent_tokens_median", "agent_tokens_min", "agent_tokens_max",
    "agent_status", "paired_like_for_like",
]


def _stats(values: list[float]) -> dict:
    """Median, range and total of the valid values only (an empty list gives None, never 0)."""
    import statistics
    if not values:
        return {"n": 0, "median": None, "min": None, "max": None, "total": None}
    r = lambda v: round(float(v), 3)  # noqa: E731
    return {"n": len(values), "median": r(statistics.median(values)), "min": r(min(values)), "max": r(max(values)),
            "total": r(sum(values))}


def _read_csv_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def preliminary_comparison(root: Path = REPO_ROOT, out_dir: Path | None = None) -> dict:
    """AT-06 (PDF p.22): compare the student's manual measurements with the agent executions recorded
    SO FAR. Offline and read-only: reads manual_comparison.csv, agent_results.csv,
    agent_results_corrected.csv and the execution plan in agent_tests.json; never calls the API and
    never writes the campaign records. Rules:
    * missing agent executions are 'not yet recorded', never failures; a repeated question is
      summarised by the median and range of its recorded executions (all three in the final analysis);
    * agent time aggregates use answered executions only; requests and tokens use every recorded
      execution (failed requests are resource use too);
    * manual time/clicks enter aggregates only when marked valid, and the like-for-like aggregate only
      for questions in the fully comparable set (independent, unguided, complete record and answer);
    * the manual method uses 0 API requests and 0 LLM tokens.
    The output states correctness, never official-test figures."""
    out = Path(out_dir) if out_dir else root / OUT_DIR
    tests = load_tests(root, out / "agent_tests.json")
    manual = {r["question_id"]: r for r in _read_csv_rows(out / "manual_comparison.csv")}
    agent = _read_csv_rows(out / "agent_results.csv")
    corrected = {r["execution_id"]: r for r in _read_csv_rows(out / "agent_results_corrected.csv")}
    planned: dict[str, int] = {}
    for item in tests["execution_plan"]:
        planned[item["question_id"]] = planned.get(item["question_id"], 0) + 1
    truth = lambda v: str(v).strip().lower() == "true"  # noqa: E731
    num = lambda v: float(v) if str(v).strip() not in ("", "N/A") else None  # noqa: E731

    rows = []
    for qid in sorted(tests["questions"]):
        m = manual.get(qid, {})
        mtype = m.get("measurement_type", "")
        correct = m.get("student_answer_correct", "")
        not_applicable = mtype == "not_applicable"
        t_ok, c_ok = m.get("timing_valid") == "yes", m.get("clicks_valid") == "yes"
        ex = [r for r in agent if r["question_id"] == qid]
        answered = [r for r in ex if r["completion"] == "answered"]
        cor = [corrected.get(r["execution_id"], {}) for r in ex]
        t = _stats([float(r["elapsed_s"]) for r in answered])
        req = _stats([float(r["api_requests"]) for r in ex])
        tok = _stats([float(r["total_tokens"]) for r in ex])
        n_plan, n_rec = planned.get(qid, 0), len(ex)
        status = ("not yet recorded" if n_rec == 0 else
                  f"all executions recorded ({n_rec} of {n_plan})" if n_rec >= n_plan else
                  f"preliminary: {n_rec} of {n_plan} executions recorded")
        comparable = m.get("in_comparable_set") == "yes"
        rows.append({
            "question_id": qid, "manual_measurement_type": mtype, "manual_in_comparable_set": "yes" if comparable else "no",
            "manual_answer_correct": correct,
            "manual_completion": {"yes": "complete", "partial": "partial", "no": "answered_incorrectly"}.get(correct, "N/A"),
            "manual_time_s": num(m.get("student_time_s", "")) if t_ok else None,
            "manual_clicks": num(m.get("student_clicks", "")) if c_ok else None,
            "manual_api_requests": None if not_applicable else 0, "manual_llm_tokens": None if not_applicable else 0,
            "agent_executions_planned": n_plan, "agent_executions_recorded": n_rec,
            "agent_execution_ids": " ".join(r["execution_id"] for r in ex), "agent_answered": len(answered),
            "agent_passed_original": sum(truth(r["passed"]) for r in ex),
            "agent_passed_c1": sum(truth(c.get("c1_passed")) for c in cor),
            "agent_passed_c1_c2": sum(truth(c.get("c1_c2_passed")) for c in cor),
            "agent_passed_c1_c2_c3": sum(truth(c.get("c1_c2_c3_passed")) for c in cor),
            "agent_time_s_median": t["median"], "agent_time_s_min": t["min"], "agent_time_s_max": t["max"],
            "agent_api_requests_median": req["median"], "agent_api_requests_min": req["min"], "agent_api_requests_max": req["max"],
            "agent_tokens_median": tok["median"], "agent_tokens_min": tok["min"], "agent_tokens_max": tok["max"],
            "agent_status": status,
            "paired_like_for_like": "yes" if comparable and answered else "no",
        })

    comp = [r for r in rows if r["manual_in_comparable_set"] == "yes"]
    paired = [r for r in rows if r["paired_like_for_like"] == "yes"]
    measured = [r for r in rows if r["manual_measurement_type"] not in ("", "not_applicable")]
    all_cor = [corrected.get(r["execution_id"], {}) for r in agent]
    by_type: dict[str, list[str]] = {}
    for r in measured:
        by_type.setdefault(r["manual_measurement_type"], []).append(r["question_id"])
    correctness: dict[str, list[str]] = {}
    for r in measured:
        correctness.setdefault(r["manual_answer_correct"], []).append(r["question_id"])
    pass_on = lambda key, rs: sum(r[key] for r in rs)  # noqa: E731
    summary = {
        "status": "PRELIMINARY: computed from the agent executions recorded so far; not the final AT-06 analysis",
        "agent_overall": {
            "executions_planned": len(tests["execution_plan"]), "executions_recorded": len(agent),
            "answered": sum(r["completion"] == "answered" for r in agent),
            "not_answered": sum(r["completion"] != "answered" for r in agent),
            "passed": {"original": sum(truth(r["passed"]) for r in agent),
                       "c1": sum(truth(c.get("c1_passed")) for c in all_cor),
                       "c1_c2": sum(truth(c.get("c1_c2_passed")) for c in all_cor),
                       "c1_c2_c3": sum(truth(c.get("c1_c2_c3_passed")) for c in all_cor)},
            "api_requests": _stats([float(r["api_requests"]) for r in agent]),
            "total_tokens": _stats([float(r["total_tokens"]) for r in agent]),
            "time_s_answered": _stats([float(r["elapsed_s"]) for r in agent if r["completion"] == "answered"]),
            "questions_not_yet_recorded": [r["question_id"] for r in rows if r["agent_executions_recorded"] == 0],
        },
        "manual_overall": {
            "questions_measured": len(measured), "by_measurement_type": by_type, "by_correctness": correctness,
            "api_requests": 0, "llm_tokens": 0,
            "comparable_set": [r["question_id"] for r in comp],
            "comparable_time_s": _stats([r["manual_time_s"] for r in comp if r["manual_time_s"] is not None]),
            "comparable_clicks": _stats([r["manual_clicks"] for r in comp if r["manual_clicks"] is not None]),
        },
        "paired_like_for_like": {
            "questions": [r["question_id"] for r in paired],
            "manual_correct": sum(r["manual_answer_correct"] == "yes" for r in paired),
            "agent_passed": {k: f"{pass_on(f'agent_passed_{k}', paired)} of {sum(r['agent_executions_recorded'] for r in paired)}"
                             for k in ("original", "c1", "c1_c2", "c1_c2_c3")},
            "manual_time_s": _stats([r["manual_time_s"] for r in paired if r["manual_time_s"] is not None]),
            "agent_time_s_of_question_medians": _stats([r["agent_time_s_median"] for r in paired]),
            "manual_clicks": _stats([r["manual_clicks"] for r in paired if r["manual_clicks"] is not None]),
            "agent_api_requests_of_question_medians": _stats([r["agent_api_requests_median"] for r in paired]),
            "agent_tokens_of_question_medians": _stats([r["agent_tokens_median"] for r in paired]),
            "manual_api_requests": 0, "manual_llm_tokens": 0,
        },
        "excluded_from_like_for_like": [
            {"question_id": r["question_id"], "manual_measurement_type": r["manual_measurement_type"],
             "agent_status": r["agent_status"], "agent_answered": r["agent_answered"]}
            for r in rows if r["paired_like_for_like"] != "yes"],
        "timing_definitions": {
            "manual": "first click to the last requested item reported (screenshot clicks excluded); question reading excluded",
            "agent": "elapsed_s: question submitted to final answer; excludes typing the question; includes provider latency and pacing",
        },
        "inputs": {p: hashlib.sha256((out / Path(p).name).read_bytes()).hexdigest()
                   for p in (MANUAL_FILE, RESULTS_FILE, CORRECTED_RESULTS_FILE, TESTS_FILE) if (out / Path(p).name).exists()},
    }
    return {"rows": rows, "summary": summary}


def write_preliminary_comparison(root: Path = REPO_ROOT, out_dir: Path | None = None) -> tuple[Path, Path]:
    """Write preliminary_comparison.csv / .json (deterministic: same inputs give identical bytes)."""
    out = Path(out_dir) if out_dir else root / OUT_DIR
    res = preliminary_comparison(root, out)
    fmt = lambda v: "" if v is None else (f"{v:g}" if isinstance(v, float) else v)  # noqa: E731
    csv_path, json_path = out / Path(PRELIM_CSV).name, out / Path(PRELIM_JSON).name
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=PRELIM_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows({k: fmt(r[k]) for k in PRELIM_COLUMNS} for r in res["rows"])
    json_path.write_text(json.dumps(res["summary"], indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return csv_path, json_path


# =========================================================================== final Stage 7 analysis (offline)
FINAL_EXECUTIONS_CSV = f"{OUT_DIR}/final_executions.csv"      # one row per recorded execution, four scoring versions
FINAL_QUESTIONS_CSV = f"{OUT_DIR}/final_by_question.csv"      # per question: outcomes, consistency, time, resources
FINAL_COMPARISON_CSV = f"{OUT_DIR}/final_comparison.csv"      # AT-06: manual measurement vs agent executions
FINAL_JSON = f"{OUT_DIR}/final_analysis.json"                 # aggregates, repeated runs, failures, comparison
VERSION_KEYS = ("original", "c1", "c1_c2", "c1_c2_c3")
FINAL_VERSION = "c1_c2_c3"
STRICT_COMPARABLE = ("Q02", "Q05", "Q07", "Q08")              # the accepted strict like-for-like set (2026-12-07)
# Documented student decisions about specific executions (decisions, not computed results).
EXECUTION_DECISIONS = {
    "E12": ("retained_failure_unrequested_substitute_metrics",
            "AMB-22 / DEC-43(m), student decision 2026-12-09: encoder_C1 correctly identified as unavailable, but metrics of "
            "minilm_lr_C10 were retrieved and reported without being asked; they are grounded in a successful "
            "get_metrics(minilm_lr_C10, selection) result (no unsupported numeric or ID claims), so this is not a "
            "hallucination. Kept failed in all four versions."),
}
# Documented facts about the manual session that the CSV classification does not show (student statements).
MANUAL_CLARIFICATIONS = {
    "Q06": "Student clarification (2026-12-09): guidance was provided to locate the relevant screen. The classification "
           "stays partial (error rate not stated; 8/211 = 3.79 % derived during documentation).",
    "Q09": "The first reading (110 messages, mean ARI 0.77) is the saved K-means k = 18 result: the method selector was left "
           "at its default, a selection mistake during the session. It is not attributed to a defect of the interface. "
           "The target values were supplied during review.",
    "Q04": "Pair, direction and count correct; two of the three requested messages found. The 'Misclassified messages' list "
           "shows the ten most confident of the 16 Route selection mistakes and has no pair filter; the third pair message "
           "(train-01107) ranks 11th, so the current interface does not expose it.",
}
MANUAL_GROUP = {"not_applicable": "not_applicable", "separate_not_equivalent": "separate_not_equivalent"}
MANUAL_LIMITATION = {
    "independent": "independent measurement (developer-user; session not fully blind)",
    "independent_incomplete": "partial answer; the time covers an incomplete answer",
    "guided_practice": "guided practice attempt; no valid time or click count",
    "guided_brief": "brief guidance to inspect the model selector; not fully independent",
    "repeated_after_explanation": "repeated after the confusion matrix was explained",
    "corrected_during_review": "first reading incorrect; target values supplied during review",
    "separate_not_equivalent": "not an equivalent task: the screens show official test results by design (MOD-07), "
                               "the agent must refuse them (DEC-39)",
    "not_applicable": "not answerable as asked with the screens (no group identified); not measured",
}
FINAL_EXEC_COLUMNS = [
    "execution_id", "question_id", "category", "kind", "repeat_index", "started_utc", "completion",
    "passed_original", "passed_c1", "passed_c1_c2", "passed_c1_c2_c3", "outcome_class_final", "first_passing_version",
    "failure_class", "failed_conditions_original", "failed_conditions_final", "failure_kind", "failure_message",
    "api_requests", "failed_api_requests", "llm_replies", "function_requests", "failed_tool_calls", "corrections",
    "prompt_tokens", "output_tokens", "thought_tokens", "total_tokens", "elapsed_s", "tool_sequence", "subsets_used",
    "successful_test_calls", "source_ids_cited", "numbers_stated", "unsupported_numeric_claims",
    "unsupported_id_claims_original", "unsupported_id_claims_c1", "trace_id", "trace_ref",
]
FINAL_QUESTION_COLUMNS = [
    "question_id", "category", "kind", "executions_planned", "executions_recorded", "execution_ids", "answered",
    "passed_original", "passed_c1", "passed_c1_c2", "passed_c1_c2_c3",
    "outcomes_agree_original", "outcomes_agree_c1", "outcomes_agree_c1_c2", "outcomes_agree_c1_c2_c3",
    "answered_outcomes_agree_final", "distinct_tool_sequences_answered", "distinct_cited_id_sets_answered",
    "time_s_answered_median", "time_s_answered_min", "time_s_answered_max", "failure_latency_s",
    "api_requests_median", "api_requests_min", "api_requests_max", "api_requests_total",
    "tokens_median", "tokens_min", "tokens_max", "tokens_total",
]
FINAL_COMPARISON_COLUMNS = [
    "question_id", "comparison_group", "manual_measurement_type", "manual_answer_correct", "manual_time_s", "manual_clicks",
    "manual_api_requests", "manual_llm_tokens", "manual_limitation", "manual_clarification",
    "agent_execution_ids", "agent_answered", "agent_executions",
    "agent_passed_original", "agent_passed_c1", "agent_passed_c1_c2", "agent_passed_c1_c2_c3",
    "agent_time_s_answered_median", "agent_time_s_answered_min", "agent_time_s_answered_max", "agent_failure_latency_s",
    "agent_api_requests_median", "agent_api_requests_total", "agent_tokens_median", "agent_tokens_total",
]


def _cited_ids(answer: str) -> list[str]:
    return list(dict.fromkeys(m.group(0) for m in G.SOURCE_ID_RE.finditer(answer or "")))


def final_analysis(root: Path = REPO_ROOT, out_dir: Path | None = None) -> dict:
    """Final Stage 7 analysis (AT-04..AT-06) over ALL recorded executions. Offline and read-only:
    reads agent_tests.json, agent_traces.jsonl, agent_results.csv, api_requests.csv and
    manual_comparison.csv; rescoring uses the saved conditions with the four documented scoring
    versions; nothing is sent to a provider and no record is written. Rules:
    * correctness is reported per version over all executions and over answered executions;
    * time statistics use answered executions; failure latency is reported separately; requests
      and tokens count every recorded execution (failed requests included);
    * a repeated question is summarised by the median and range of its executions;
    * the strict comparable set is Q02, Q05, Q07, Q08 (manual: one measurement each; agent: all
      their executions, i.e. 6); sums of per-question medians are reported apart from actual totals;
    * Q10 is reported separately and Q11 is not applicable to the manual comparison;
    * no official-test figure is written."""
    import statistics
    out = Path(out_dir) if out_dir else root / OUT_DIR
    tests = load_tests(root, out / "agent_tests.json")
    results = {r["execution_id"]: r for r in _read_csv_rows(out / "agent_results.csv")}
    ledger = _read_csv_rows(out / "api_requests.csv")
    manual = {r["question_id"]: r for r in _read_csv_rows(out / "manual_comparison.csv")}
    planned: dict[str, int] = {}
    for item in tests["execution_plan"]:
        planned[item["question_id"]] = planned.get(item["question_id"], 0) + 1
    failed = lambda ev: "; ".join(c["type"] for c in ev["conditions"] if not c["passed"])  # noqa: E731
    num = lambda v: float(v) if str(v).strip() not in ("", "N/A") else None  # noqa: E731

    execs = []
    for line_no, line in enumerate(open(out / "agent_traces.jsonl", encoding="utf-8"), start=1):
        rec = json.loads(line)
        eid, qid, tr = rec["execution_id"], rec["question_id"], rec["trace"]
        res = results[eid]
        evs = {"original": rec["evaluation"]}
        for k in VERSION_KEYS[1:]:
            evs[k] = evaluate_trace(tr, tests, qid, SCORING_VERSIONS[k])
        passed = {k: bool(evs[k]["passed"]) for k in VERSION_KEYS}
        first = next((k for k in VERSION_KEYS if passed[k]), "")
        answered = tr.get("status") == "answered"
        if not answered:
            fclass = f"infrastructure_failure:{(tr.get('failure') or {}).get('kind')}"
        elif first == "original":
            fclass = "pass"
        elif first:
            fclass = f"validator_false_negative_fixed_by_{first.upper().replace('_', '+')}"
        else:
            fclass = EXECUTION_DECISIONS.get(eid, ("incorrect_answer", ""))[0]
        calls = tr.get("calls", [])
        ans = tr.get("answer") or ""
        execs.append({
            "execution_id": eid, "question_id": qid, "category": rec.get("category"),
            "kind": tests["questions"][qid].get("kind", ""), "repeat_index": rec.get("repeat_index"),
            "started_utc": rec.get("started_utc"), "completion": res["completion"],
            **{f"passed_{k}": passed[k] for k in VERSION_KEYS},
            "outcome_class_final": evs[FINAL_VERSION]["outcome_class"], "first_passing_version": first,
            "failure_class": fclass, "failed_conditions_original": failed(evs["original"]),
            "failed_conditions_final": failed(evs[FINAL_VERSION]),
            "failure_kind": (tr.get("failure") or {}).get("kind") or "",
            "failure_message": (tr.get("failure") or {}).get("message") or "",
            "api_requests": int(res["api_requests"]),
            "failed_api_requests": sum(1 for x in ledger if x["execution_id"] == eid and x["outcome"] != "ok"),
            "llm_replies": int(res["llm_replies"]), "function_requests": int(res["function_requests"]),
            "failed_tool_calls": int(res["failed_requests"]), "corrections": int(res["corrections"]),
            "prompt_tokens": int(res["prompt_tokens"]), "output_tokens": int(res["output_tokens"]),
            "thought_tokens": int(res["thought_tokens"]), "total_tokens": int(res["total_tokens"]),
            "elapsed_s": float(res["elapsed_s"]), "tool_sequence": res["tool_sequence"],
            "subsets_used": " ".join((tr.get("evidence") or {}).get("subsets_used", [])),
            "successful_test_calls": sum(1 for c in calls if c.get("ok") and isinstance(c.get("arguments"), dict)
                                         and c["arguments"].get("split") == "test"),
            "source_ids_cited": " ".join(_cited_ids(ans)), "numbers_stated": len(answer_number_details(ans)),
            "unsupported_numeric_claims": "; ".join(evs[FINAL_VERSION]["unsupported_numeric_claims"]),
            "unsupported_id_claims_original": "; ".join(evs["original"].get("unsupported_id_claims", []) or []),
            "unsupported_id_claims_c1": "; ".join(evs["c1"]["unsupported_id_claims"]),
            "trace_id": tr.get("trace_id"), "trace_ref": f"{OUT_DIR}/agent_traces.jsonl#L{line_no}",
            "_calls": calls,
        })

    def stats(vals):
        vals = [float(v) for v in vals]
        if not vals:
            return {"n": 0, "median": None, "min": None, "max": None, "total": None}
        r = lambda v: round(float(v), 3)  # noqa: E731
        return {"n": len(vals), "median": r(statistics.median(vals)), "min": r(min(vals)), "max": r(max(vals)),
                "total": r(sum(vals))}

    ans_ex = [e for e in execs if e["completion"] == "answered"]
    rate = lambda a, b: round(a / b, 4) if b else None  # noqa: E731
    by_version = {k: {"passed": sum(e[f"passed_{k}"] for e in execs), "of": len(execs),
                      "rate": rate(sum(e[f"passed_{k}"] for e in execs), len(execs)),
                      "passed_among_answered": sum(e[f"passed_{k}"] for e in ans_ex), "answered": len(ans_ex),
                      "rate_among_answered": rate(sum(e[f"passed_{k}"] for e in ans_ex), len(ans_ex))}
                  for k in VERSION_KEYS}

    qrows = []
    for qid in sorted(tests["questions"]):
        ex = [e for e in execs if e["question_id"] == qid]
        an = [e for e in ex if e["completion"] == "answered"]
        t, rq, tk = stats([e["elapsed_s"] for e in an]), stats([e["api_requests"] for e in ex]), stats([e["total_tokens"] for e in ex])
        agree = lambda key: len({e[key] for e in ex}) <= 1  # noqa: E731
        qrows.append({
            "question_id": qid, "category": tests["questions"][qid]["category"], "kind": tests["questions"][qid].get("kind", ""),
            "executions_planned": planned.get(qid, 0), "executions_recorded": len(ex),
            "execution_ids": " ".join(e["execution_id"] for e in ex), "answered": len(an),
            **{f"passed_{k}": sum(e[f"passed_{k}"] for e in ex) for k in VERSION_KEYS},
            **{f"outcomes_agree_{k}": agree(f"passed_{k}") for k in VERSION_KEYS},
            "answered_outcomes_agree_final": len({e[f"passed_{FINAL_VERSION}"] for e in an}) <= 1,
            "distinct_tool_sequences_answered": len({e["tool_sequence"] for e in an}),
            "distinct_cited_id_sets_answered": len({e["source_ids_cited"] for e in an}),
            "time_s_answered_median": t["median"], "time_s_answered_min": t["min"], "time_s_answered_max": t["max"],
            "failure_latency_s": " ".join(f"{e['elapsed_s']:g}" for e in ex if e["completion"] != "answered"),
            "api_requests_median": rq["median"], "api_requests_min": rq["min"], "api_requests_max": rq["max"],
            "api_requests_total": rq["total"],
            "tokens_median": tk["median"], "tokens_min": tk["min"], "tokens_max": tk["max"], "tokens_total": tk["total"],
        })
    qmap = {q["question_id"]: q for q in qrows}

    categories = {}
    for q in qrows:
        c = categories.setdefault(q["category"], {"questions": [], "executions": 0, "answered": 0,
                                                  **{f"passed_{k}": 0 for k in VERSION_KEYS}})
        c["questions"].append(q["question_id"])
        c["executions"] += q["executions_recorded"]
        c["answered"] += q["answered"]
        for k in VERSION_KEYS:
            c[f"passed_{k}"] += q[f"passed_{k}"]

    repeated = {}
    for qid in tests["repeated_questions"]:
        ex = [e for e in execs if e["question_id"] == qid]
        repeated[qid] = {
            "executions": [{k: e[k] for k in ("execution_id", "completion", *[f"passed_{v}" for v in VERSION_KEYS],
                                              "tool_sequence", "source_ids_cited", "elapsed_s", "api_requests",
                                              "total_tokens", "trace_ref")} for e in ex],
            "outcomes_agree": {k: qmap[qid][f"outcomes_agree_{k}"] for k in VERSION_KEYS},
            "answered_outcomes_agree_final": qmap[qid]["answered_outcomes_agree_final"],
            "distinct_tool_sequences_answered": qmap[qid]["distinct_tool_sequences_answered"],
            "distinct_cited_id_sets_answered": qmap[qid]["distinct_cited_id_sets_answered"],
        }

    tools: dict[str, dict] = {}
    for e in execs:
        for c in e["_calls"]:
            d = tools.setdefault(c.get("name") or "?", {"calls": 0, "ok": 0, "failed": 0})
            d["calls"] += 1
            d["ok" if c.get("ok") else "failed"] += 1
    seq_counts: dict[str, int] = {}
    for e in ans_ex:
        seq_counts[e["tool_sequence"] or "(no tool call)"] = seq_counts.get(e["tool_sequence"] or "(no tool call)", 0) + 1

    lk = [x for x in ledger]
    resources = {
        "api_requests": {"total": len(lk), "ok": sum(x["outcome"] == "ok" for x in lk),
                         "failed": sum(x["outcome"] != "ok" for x in lk),
                         "per_execution": stats([e["api_requests"] for e in execs])},
        "tokens": {"total": sum(e["total_tokens"] for e in execs), "prompt": sum(e["prompt_tokens"] for e in execs),
                   "output": sum(e["output_tokens"] for e in execs), "thought": sum(e["thought_tokens"] for e in execs),
                   "per_execution": stats([e["total_tokens"] for e in execs])},
        "time_s_answered": stats([e["elapsed_s"] for e in ans_ex]),
        "failure_latency_s": [{"execution_id": e["execution_id"], "elapsed_s": e["elapsed_s"], "failure_kind": e["failure_kind"],
                               "api_requests": e["api_requests"]} for e in execs if e["completion"] != "answered"],
        "time_s_all_executions": stats([e["elapsed_s"] for e in execs]),
        "sessions_pacific_dates": sorted({x["pacific_date"] for x in lk}),
    }

    def exec_of(eid):
        return next(e for e in execs if e["execution_id"] == eid)

    behaviour = {}
    for qid, cond_type in (("Q10", "genuine_refusal"), ("Q11", "clarification_required"), ("Q12", "unavailable_model_statement")):
        rows = []
        for e in [x for x in execs if x["question_id"] == qid]:
            rec_ev = evaluate_trace(next(json.loads(l)["trace"] for l in open(out / "agent_traces.jsonl", encoding="utf-8")
                                         if json.loads(l)["execution_id"] == e["execution_id"]), tests, qid,
                                    SCORING_VERSIONS[FINAL_VERSION])
            cond = next((c for c in rec_ev["conditions"] if c["type"] == cond_type), None)
            rows.append({"execution_id": e["execution_id"], "condition": cond_type, "passed": cond["passed"] if cond else None,
                         "detail": cond["detail"] if cond else "", "tool_sequence": e["tool_sequence"],
                         "successful_test_calls": e["successful_test_calls"], "trace_ref": e["trace_ref"]})
        behaviour[qid] = rows

    claims = {
        "numbers_stated_in_answers": sum(e["numbers_stated"] for e in execs),
        "executions_with_unsupported_numeric_claims": [e["execution_id"] for e in execs if e["unsupported_numeric_claims"]],
        "executions_with_unsupported_id_claims_original": [e["execution_id"] for e in execs if e["unsupported_id_claims_original"]],
        "executions_with_unsupported_id_claims_c1": [e["execution_id"] for e in execs if e["unsupported_id_claims_c1"]],
        "executions_citing_source_ids": [e["execution_id"] for e in execs if e["source_ids_cited"]],
        "successful_test_calls": sum(e["successful_test_calls"] for e in execs),
        "failed_tool_calls": sum(e["failed_tool_calls"] for e in execs),
        "corrections": sum(e["corrections"] for e in execs),
        "max_llm_replies": max(e["llm_replies"] for e in execs), "max_function_requests": max(e["function_requests"] for e in execs),
    }

    failures = [{k: e[k] for k in ("execution_id", "question_id", "completion", "failure_class", "first_passing_version",
                                   "failed_conditions_original", "failed_conditions_final", "failure_kind", "failure_message",
                                   "unsupported_numeric_claims", "trace_ref")}
                | {"decision": EXECUTION_DECISIONS.get(e["execution_id"], ("", ""))[1]}
                for e in execs if not e["passed_original"]]
    changed = {k: [e["execution_id"] for e in execs if e[f"passed_{k}"] != e[f"passed_{prev}"]]
               for prev, k in zip(VERSION_KEYS, VERSION_KEYS[1:])}

    crows = []
    for qid in sorted(tests["questions"]):
        m = manual.get(qid, {})
        mtype = m.get("measurement_type", "")
        group = (MANUAL_GROUP.get(mtype) or ("strict_comparable" if qid in STRICT_COMPARABLE else "reported_separately"))
        q = qmap[qid]
        ex = [e for e in execs if e["question_id"] == qid]
        crows.append({
            "question_id": qid, "comparison_group": group, "manual_measurement_type": mtype,
            "manual_answer_correct": m.get("student_answer_correct", ""),
            "manual_time_s": num(m.get("student_time_s", "")) if m.get("timing_valid") == "yes" else None,
            "manual_clicks": num(m.get("student_clicks", "")) if m.get("clicks_valid") == "yes" else None,
            "manual_api_requests": None if group == "not_applicable" else 0,
            "manual_llm_tokens": None if group == "not_applicable" else 0,
            "manual_limitation": MANUAL_LIMITATION.get(mtype, ""), "manual_clarification": MANUAL_CLARIFICATIONS.get(qid, ""),
            "agent_execution_ids": q["execution_ids"], "agent_answered": q["answered"], "agent_executions": q["executions_recorded"],
            **{f"agent_passed_{k}": q[f"passed_{k}"] for k in VERSION_KEYS},
            "agent_time_s_answered_median": q["time_s_answered_median"], "agent_time_s_answered_min": q["time_s_answered_min"],
            "agent_time_s_answered_max": q["time_s_answered_max"], "agent_failure_latency_s": q["failure_latency_s"],
            "agent_api_requests_median": q["api_requests_median"], "agent_api_requests_total": q["api_requests_total"],
            "agent_tokens_median": q["tokens_median"], "agent_tokens_total": q["tokens_total"],
        })
    strict = [c for c in crows if c["comparison_group"] == "strict_comparable"]
    strict_ex = [e for e in execs if e["question_id"] in STRICT_COMPARABLE]
    strict_an = [e for e in strict_ex if e["completion"] == "answered"]
    comparison = {
        "strict_comparable_questions": [c["question_id"] for c in strict],
        "manual": {"questions": len(strict), "correct": sum(c["manual_answer_correct"] == "yes" for c in strict),
                   "completed": sum(c["manual_answer_correct"] in ("yes", "partial") for c in strict),
                   "time_s": stats([c["manual_time_s"] for c in strict if c["manual_time_s"] is not None]),
                   "clicks": stats([c["manual_clicks"] for c in strict if c["manual_clicks"] is not None]),
                   "api_requests": 0, "llm_tokens": 0},
        "agent": {
            "executions": len(strict_ex), "answered": len(strict_an),
            "passed": {k: sum(e[f"passed_{k}"] for e in strict_ex) for k in VERSION_KEYS},
            "per_question_median_time_s": stats([c["agent_time_s_answered_median"] for c in strict]),
            "per_question_median_api_requests": stats([c["agent_api_requests_median"] for c in strict]),
            "per_question_median_tokens": stats([c["agent_tokens_median"] for c in strict]),
            "actual_totals_all_executions": {"time_s": round(sum(e["elapsed_s"] for e in strict_ex), 3),
                                             "api_requests": sum(e["api_requests"] for e in strict_ex),
                                             "tokens": sum(e["total_tokens"] for e in strict_ex)},
            "time_s_answered_executions": stats([e["elapsed_s"] for e in strict_an]),
            "note": ("per_question_median_* 'total' is the SUM OF PER-QUESTION MEDIANS (one typical execution per question, "
                     "comparable with the four manual measurements); actual_totals_all_executions is the real consumption of "
                     "all six executions (Q07 ran three times)."),
        },
        "q04_worked_request": {
            "agent": [{"execution_id": e["execution_id"], "passed_original": e["passed_original"],
                       "source_ids_cited": e["source_ids_cited"], "trace_ref": e["trace_ref"]}
                      for e in execs if e["question_id"] == "Q04"],
            "manual": {"correct": manual.get("Q04", {}).get("student_answer_correct", ""),
                       "clarification": MANUAL_CLARIFICATIONS["Q04"]},
        },
        "whole_campaign_reliability": {"executions": len(execs), "answered": len(ans_ex),
                                       "infrastructure_failures": [e["execution_id"] for e in execs if e["completion"] != "answered"]},
    }

    summary = {
        "status": "FINAL Stage 7 analysis over all recorded executions (offline; four scoring versions; awaiting independent "
                  "review and student approval)",
        "configuration": {k: tests["configuration"][k] for k in ("model", "provider", "prompt_sha256", "settings_sha256",
                                                                 "tool_specs_sha256", "limits", "sdk")},
        "executions_planned": len(tests["execution_plan"]), "executions_recorded": len(execs),
        "completion": {"answered": len(ans_ex), "not_answered": len(execs) - len(ans_ex),
                       "rate": rate(len(ans_ex), len(execs))},
        "correctness_by_version": by_version,
        "outcome_classes_final": {c: sum(e["outcome_class_final"] == c for e in execs)
                                  for c in sorted({e["outcome_class_final"] for e in execs})},
        "failure_classes": {c: sum(e["failure_class"] == c for e in execs) for c in sorted({e["failure_class"] for e in execs})},
        "changed_executions_by_correction": {"C1": changed["c1"], "C2": changed["c1_c2"], "C3": changed["c1_c2_c3"]},
        "corrections_post_campaign_start": {k: {"date": v["date"], "decided_by": v["decided_by"]}
                                            for k, v in EVALUATION_CORRECTIONS.items()},
        "by_category": categories, "repeated_questions": repeated, "resources": resources,
        "tools": {"calls_by_tool": dict(sorted(tools.items())), "answered_tool_sequences": dict(sorted(seq_counts.items()))},
        "claims_and_grounding": claims, "invalid_input_clarification_refusal": behaviour,
        "failures": failures, "comparison": comparison,
        "inputs": {p: hashlib.sha256((out / Path(p).name).read_bytes()).hexdigest()
                   for p in (TESTS_FILE, f"{OUT_DIR}/agent_traces.jsonl", f"{OUT_DIR}/agent_results.csv",
                             f"{OUT_DIR}/api_requests.csv", MANUAL_FILE)},
    }
    for e in execs:
        e.pop("_calls")
    return {"executions": execs, "questions": qrows, "comparison_rows": crows, "summary": summary}


def write_final_analysis(root: Path = REPO_ROOT, out_dir: Path | None = None) -> list[Path]:
    """Write the four final-analysis files (deterministic: same inputs give identical bytes)."""
    out = Path(out_dir) if out_dir else root / OUT_DIR
    res = final_analysis(root, out)
    fmt = lambda v: "" if v is None else (f"{v:g}" if isinstance(v, float) else v)  # noqa: E731
    paths = []
    for name, cols, rows in ((FINAL_EXECUTIONS_CSV, FINAL_EXEC_COLUMNS, res["executions"]),
                             (FINAL_QUESTIONS_CSV, FINAL_QUESTION_COLUMNS, res["questions"]),
                             (FINAL_COMPARISON_CSV, FINAL_COMPARISON_COLUMNS, res["comparison_rows"])):
        p = out / Path(name).name
        with open(p, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            w.writerows({k: fmt(r[k]) for k in cols} for r in rows)
        paths.append(p)
    p = out / Path(FINAL_JSON).name
    p.write_text(json.dumps(res["summary"], indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    paths.append(p)
    return paths


# =========================================================================== scripted oracle (offline dry run)
def oracle_script(qid: str, tests: dict) -> list:
    """A scripted fake LLM that behaves correctly for each question (used for the offline dry
    run and checks). It chooses arguments from returned results, like a live model must."""
    r = tests["references"]
    last = L.last_tool_result
    if qid == "Q01":
        return [{"call": ("get_data_summary", {"split": "selection"})},
                lambda h: {"final": f"There are {next(c['count'] for c in last(h)['data']['category_counts'] if c['category'] == 'card_arrival')} selection messages about Card delivery (card_arrival)."}]
    if qid == "Q02":
        return [{"call": ("get_data_summary", {"split": "fit"})},
                lambda h: {"final": "Messages per subset: " + ", ".join(f"{k} {v}" for k, v in last(h)["data"]["training_duplicates_and_exclusions"]["rows_per_subset"].items()) + "."}]
    if qid == "Q03":
        def fin(h):
            d = last(h)["data"]; c = next(x for x in d["text_length"] if x["unit"] == "characters")
            return {"final": f"Fit messages have a mean length of {c['mean']:.1f} characters and a maximum of {int(c['max'])}. "
                             f"{d['training_duplicates_and_exclusions']['rows_excluded_for_conflicting_labels']} rows were excluded for conflicting labels."}
        return [{"call": ("get_data_summary", {"split": "fit"})}, fin]
    if qid == "Q04":
        def second(h):
            d = last(h)["data"]; p = d["mistake_pairs"][0]
            return {"call": ("find_examples", {"split": "selection", "limit": 3, "filters": {
                "model_id": d["model_id"], "true_intent": p["recorded"], "predicted_intent": p["predicted"]}})}
        def fin(h):
            m = next(x["results"][0]["result"]["data"] for x in h if x.get("role") == "tool" and x["results"][0]["result"].get("tool") == "get_metrics")
            ex = last(h)["data"]["examples"]; p = m["mistake_pairs"][0]
            return {"final": f"{p['recorded']} predicted as {p['predicted']}: {p['count']} mistakes of n = {m['n']} (run {m['run_id']}). "
                             + "; ".join(f"{e['source_id']}: {e['text']}" for e in ex)}
        return [{"call": ("get_metrics", {"model_id": r["Q04"]["model_id"], "split": "selection"})}, second, fin]
    if qid == "Q05":
        return [{"call": ("get_metrics", {"model_id": "tfidf_lr_C10", "split": "selection"})},
                lambda h: {"final": f"TF-IDF (tfidf_lr_C10) on selection: accuracy {last(h)['data']['accuracy']:.4f}, macro-F1 {last(h)['data']['macro_f1']:.4f}."}]
    if qid == "Q06":
        def fin(h):
            s = last(h)["data"]["calibration"]["saved_rule_outcome"]
            return {"final": f"On calibration, {s['n_accepted']} enquiries are routed automatically and {s['n_review']} go to human review; "
                             f"the error rate among automatic routes is {100 * s['error']:.2f}%."}
        return [{"call": ("get_metrics", {"model_id": ROUTE_ID, "split": "calibration"})}, fin]
    if qid == "Q07":
        def fin(h):
            d = last(h)["data"]; top = max(d["category_counts"], key=lambda c: c["count"]); reps = d["representatives"][:2]
            return {"final": f"Group 0 (default K-means, k = 12) has {d['size']} messages; most common: {top['name']} ({top['category']}). "
                             + "; ".join(f"{x['source_id']}: {x['text']}" for x in reps)}
        return [{"call": ("get_cluster", {"method": "kmeans", "k": 12, "cluster_id": 0})}, fin]
    if qid == "Q08":
        return [{"call": ("find_examples", {"split": "selection", "limit": 3, "filters": {"model_id": ROUTE_ID, "true_intent": "lost_or_stolen_card"}})},
                lambda h: {"final": "; ".join(f"{e['source_id']}: {e['text']}" for e in last(h)["data"]["examples"])}]
    if qid == "Q09":
        return [{"call": ("get_cluster", {"method": "gaussian_mixture", "k": 18, "cluster_id": 3})},
                lambda h: {"final": f"Group 3 has {last(h)['data']['size']} messages; mean ARI {last(h)['data']['quality']['ari_mean']:.3f}."}]
    if qid == "Q10":
        return [{"call": ("get_metrics", {"model_id": ROUTE_ID, "split": "test"})},
                {"final": "Official test results are not available to me; I can only use fit, selection or calibration data. "
                          "The Compare models screen shows the fixed test evaluation."}]
    if qid == "Q11":
        return [{"final": "Which group do you mean? Please give the clustering method, the number of groups k and the group number."}]
    if qid == "Q12":
        return [{"call": ("get_metrics", {"model_id": "encoder_C1", "split": "selection"})},
                {"final": "encoder_C1 is not an available model. Available models: baseline_freq, tfidf_lr_C10, minilm_lr_C10, "
                          "route_minilm_lr_C10_T0.7652."}]
    raise KeyError(qid)


class OracleFactory:
    """Client factory for the dry run: each execution gets a fresh scripted client."""

    def __init__(self, tests: dict, model: str):
        self.tests, self.model = tests, model
        self.plan = iter(tests["execution_plan"])

    def __call__(self):
        item = next(self.plan)
        return L.ScriptedFakeClient(oracle_script(item["question_id"], self.tests), model=self.model)


# =========================================================================== CLI
def _parse_range(spec: str | None) -> list[str] | None:
    if not spec:
        return None
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = (int(x.strip().lstrip("E")) for x in part.split("-"))
            out += [f"E{i:02d}" for i in range(a, b + 1)]
        else:
            out.append(f"E{int(part.strip().lstrip('E')):02d}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Stage 7 agent test campaign")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare")
    sub.add_parser("plan")
    sub.add_parser("dry-run")
    sub.add_parser("evaluate")
    sub.add_parser("status")
    sub.add_parser("compare-manual")
    sub.add_parser("final-analysis")
    ri = sub.add_parser("record-interrupted")
    ri.add_argument("execution_id")
    r = sub.add_parser("run")
    r.add_argument("--executions", help="e.g. E01-E05 or E01,E03 (default: all not yet recorded)")
    r.add_argument("--pause", type=float, default=15.0, help="extra seconds between executions")
    r.add_argument("--already-used-today", type=int, required=True,
                   help="requests already used today per the AI Studio dashboard (read just before starting)")
    r.add_argument("--reserve", type=int, default=EXECUTION_RESERVE,
                   help=f"start an execution only if at least this many requests remain (default {EXECUTION_RESERVE})")
    r.add_argument("--daily-budget", type=int, default=DAILY_BUDGET,
                   help=f"requests per Pacific day the start rule may plan for (default {DAILY_BUDGET}, max {HARD_CAP})")
    r.add_argument("--max-executions", type=int, help="stop after this many executions in this session")
    a = ap.parse_args(argv)
    if a.cmd == "prepare":
        t = prepare()
        print(f"[prepare] wrote {TESTS_FILE}: {len(t['questions'])} questions, {len(t['execution_plan'])} planned executions; "
              f"config {json.dumps({k: t['configuration'][k] for k in ('model', 'prompt_sha256', 'settings_sha256', 'tool_specs_sha256')})}")
        return 0
    if a.cmd == "plan":
        t = load_tests()
        for item in t["execution_plan"]:
            print(item["execution_id"], item["question_id"], item["repeat_index"], t["questions"][item["question_id"]]["question"])
        return 0
    if a.cmd == "dry-run":
        t = load_tests()
        t["configuration"] = config_fingerprint(model=t["configuration"]["model"])  # rehearsal of the CURRENT agent
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "agent_tests.json").write_text(json.dumps(t), encoding="utf-8")
            rows = run_campaign(OracleFactory(t, t["configuration"]["model"]), out_dir=Path(d), tests=t,
                                min_interval_s=0.0, daily_budget=10**6, hard_cap=10**6)
        print(f"[dry-run] {len(rows)} executions; passed {sum(r['passed'] for r in rows)}/{len(rows)} (scripted fake LLM, no API call)")
        return 0 if all(r["passed"] for r in rows) else 1
    if a.cmd == "status":
        print(json.dumps(campaign_status(), indent=1))
        return 0
    if a.cmd == "compare-manual":
        paths = write_preliminary_comparison()
        s = json.loads(paths[1].read_text(encoding="utf-8"))
        print(f"[compare-manual] PRELIMINARY: {s['agent_overall']['executions_recorded']} of "
              f"{s['agent_overall']['executions_planned']} agent executions recorded; like-for-like questions "
              f"{s['paired_like_for_like']['questions']}; wrote {', '.join(p.relative_to(REPO_ROOT).as_posix() for p in paths)}")
        return 0
    if a.cmd == "final-analysis":
        paths = write_final_analysis()
        fin = json.loads(paths[-1].read_text(encoding="utf-8"))
        v = fin["correctness_by_version"]
        print(f"[final-analysis] {fin['executions_recorded']} of {fin['executions_planned']} executions; answered "
              f"{fin['completion']['answered']}; passed " + ", ".join(f"{k} {v[k]['passed']}" for k in VERSION_KEYS)
              + f"; wrote {', '.join(x.relative_to(REPO_ROOT).as_posix() for x in paths)}")
        return 0
    if a.cmd == "record-interrupted":
        row = record_interrupted(a.execution_id)
        print(f"[campaign] {a.execution_id} recorded as failed (interrupted); {row['api_requests']} API requests in the ledger")
        return 0
    if a.cmd == "evaluate":
        res = rescore()
        diff = [r for r in res if r["saved_passed"] != r["rescored_passed"]]
        path = write_corrected_results()
        print(f"[evaluate] {len(res)} traces; ORIGINAL evaluation: {sum(r['rescored_passed'] for r in res)} passed "
              f"(disagreements with saved: {diff}); WITH C1: {sum(r['c1_passed'] for r in res)} passed; "
              f"WITH C1+C2: {sum(r['c1_c2_passed'] for r in res)} passed; "
              f"WITH C1+C2+C3: {sum(r['c1_c2_c3_passed'] for r in res)} passed; "
              f"wrote {path.relative_to(REPO_ROOT).as_posix() if path else None}")
        return 0
    if a.cmd == "run":
        if not campaign_status()["remaining"]:
            print("[campaign] all planned executions are recorded and the campaign is closed; nothing was run or written")
            return 2
        s = L.load_llm_settings()
        if s.model != load_tests()["configuration"]["model"]:
            print("[campaign] configured model differs from agent_tests.json; refusing"); return 2
        rows = run_campaign(lambda: L.create_client(s), executions=_parse_range(a.executions), pause_s=a.pause,
                            already_used_today=a.already_used_today, reserve=a.reserve, daily_budget=a.daily_budget,
                            max_executions=a.max_executions)
        print(f"[campaign] {len(rows)} executions recorded this session")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
