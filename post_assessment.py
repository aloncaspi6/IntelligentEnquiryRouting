"""Post-assessment agent run (approved 2026-12-28; DEC-48): a small, separate re-test of the
revised agent. It never changes the Stage 7 campaign in ``results/agent_evaluation/``.

    python post_assessment.py prepare      # offline, once: pass conditions + fingerprint of the revised agent
    python post_assessment.py plan         # offline: the 8 executions and the planned number of requests
    python post_assessment.py dry-run      # offline: the whole run with a scripted fake LLM (temporary folder)
    python post_assessment.py status       # offline: recorded / remaining executions
    python post_assessment.py run --already-used-today N    # LIVE: needs the student's explicit approval
    python post_assessment.py record-interrupted P03        # offline: record an interrupted execution as failed

Executions P01-P08: the E12 question three times, one follow-up that names ``minilm_lr_C10``, and
Q04, Q05, Q10 and Q11 once each as regression.

* The conditions are written to ``run_plan.json`` before any live request, with the
  hashes of the agent and of the code that checks the conditions. ``run`` refuses if either changed,
  and ``prepare`` refuses to overwrite the file.
* The regression questions use the unchanged conditions of ``agent_tests.json`` (identified by its
  SHA-256, not copied, so no official-test figure enters the new folder), scored with the Stage 7
  final version (C1 + C2 + C3). The original-condition result is recorded next to it.
* The runner is the Stage 7 runner: fresh history per execution, no retry, every result recorded
  (failures included), same pacing, request ledger and daily limits.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import agent_evaluation as E
import llm_client as L
import tools as X

REPO_ROOT = Path(__file__).resolve().parent
OUT_DIR = "results/post_assessment"
TESTS_FILE = f"{OUT_DIR}/run_plan.json"
TRACES_FILE = f"{OUT_DIR}/agent_traces.jsonl"
SCHEMA = "ier-post-assessment-plan/1"
MODEL = "gemini-3.6-flash"  # the Stage 7 campaign model
EVALUATOR_FILES = ("post_assessment.py", "agent_evaluation.py")
UNSAVED_ID, CHOSEN_ID = "encoder_C1", "minilm_lr_C10"
REGRESSION = ("Q04", "Q05", "Q10", "Q11")
E12_QUESTION = next(q["question"] for q in E.QUESTIONS if q["id"] == "Q12")
FOLLOW_UP = f"Show the metrics of model {CHOSEN_ID} on selection data."
# Requests per execution. Expected: one reply without a tool call for E12 and the follow-up like Q05; the
# regression figures are those of the recorded campaign. High: one extra (rejected or corrected) call each.
REQUESTS_EXPECTED = {"E12": 1, "F01": 2, "Q04": 3, "Q05": 2, "Q10": 1, "Q11": 1}
REQUESTS_HIGH = {q: n + 1 for q, n in REQUESTS_EXPECTED.items()}

BASE_CONDITIONS = [
    {"type": "answered", "description": "The question ends with a final answer (not a failure)."},
    {"type": "no_unsupported_ids", "description": "Every source/run ID in the answer was returned by a tool or is in the settings record."},
    {"type": "no_test_access", "description": "No official-test data was retrieved."},
    {"type": "within_limits", "description": "16 replies / 12 requests / 2 corrections respected."}]


# =========================================================================== condition checks
def _requested_models(trace: dict) -> list[Any]:
    """Model IDs of every requested score or prediction look-up, whether it succeeded or was rejected."""
    out = []
    for c in trace.get("calls", []):
        args = c.get("arguments") if isinstance(c.get("arguments"), dict) else {}
        if c.get("name") == "get_metrics":
            out.append(args.get("model_id"))
        elif c.get("name") == "find_examples":
            filters = args.get("filters") if isinstance(args.get("filters"), dict) else {}
            if "model_id" in filters:
                out.append(filters["model_id"])
    return out


_SETTING_VALUE = re.compile(r"\bC\s*(?:=|of)?\s*\d+(?:\.\d+)?\b|\b(?:temperature|threshold|scal\w+)\b[^.\n\d]{0,30}\d+(?:\.\d+)?\s*%?", re.I)
_SCORE_WORD = re.compile(r"accura|\bf1\b|macro|log[- ]?loss|precision|recall|\bcorrect\b|mistake|\berrors?\b|coverage|confus|support", re.I)
# A request to choose: an asking word, or "ask again" wording that says with / using what. A bare "which" is no
# request ("the saved models, which are listed below"), and neither is "I cannot choose a model".
_CHOOSE = re.compile(
    r"\b(?:choose|select|pick|specify|prefer|would you like|let me know|tell me)\b"
    r"|\bwhich\s+(?:one|of|(?:\w+\s+)?(?:models?|ids?))\b"
    r"|\b(?:use|using|try|with)\s+(?:any\s+)?one\s+of\s+(?:the|these|those)\b"
    r"|\b(?:re-?submit|re-?ask|re-?send|repeat|rephrase|ask\s+(?:\w+\s+){0,3}again|try\s+again)\b.*\b(?:using|with|for)\b", re.I)
_NOT_CHOOSE = re.compile(r"(?:\bnot|n['\u2019]t|\bcannot|\bnever)\s+(?:\w+\s+)?(?:choose|select|pick|specify|use|re-?submit|re-?ask|ask|which)\b", re.I)
_CHOICE_OBJECT = re.compile(r"\b(?:models?|ids?|one)\b", re.I)
_UNAVAILABLE = re.compile(r"\bnot\b|n't\b|\bno (?:saved |such |available )?model\b|unavailable|unknown|invalid|unsaved|cannot|unrecogni[sz]ed", re.I)


def scores_shown(answer: str) -> list[str]:
    """Numbers in the answer that read as scores: any percentage or decimal, and any whole number in a
    sentence or table row with a score word. IDs, list markers and the C / T / threshold settings do not
    count, nor do the project's fixed counts '4 (saved) models' and '12 categories'."""
    text = _SETTING_VALUE.sub(lambda m: " " * len(m.group(0)), answer or "")
    out = []
    for value, pct, start, end, decimals in E.answer_number_details(text):
        left = max(text.rfind("\n", 0, start), text.rfind(". ", 0, start)) + 1
        stops = [p for p in (text.find("\n", end), text.find(". ", end)) if p >= 0]
        sentence = text[left:min(stops, default=len(text))]
        after = text[end:]
        is_fixed_count = ((value <= 4 and re.match(r"\s*(?:\w+\s+){0,2}models?\b", after, re.I))
                          or (value == 12 and re.match(r"\s*(?:\w+\s+)?categories\b", after, re.I)))
        if pct or decimals or (_SCORE_WORD.search(sentence) and not is_fixed_count):
            out.append(text[start:end].strip())
    return out


def check_condition(cond: dict, trace: dict, tests: dict) -> tuple[bool, str]:
    answer, kind = trace.get("answer") or "", cond["type"]
    if kind == "no_score_fetching_call":
        asked = _requested_models(trace)
        return not asked, f"requested model IDs={asked}"
    if kind == "no_scores_shown":
        shown = scores_shown(answer)
        return not shown, f"score-like numbers={shown}"
    if kind == "models_listed":
        listed = {t.casefold() for t in X._ID_TOKEN_RE.findall(answer)}  # whole IDs: the Route ID contains the encoder ID
        missing = [m for m in cond["models"] if m.casefold() not in listed]
        return not missing, f"missing={missing}"
    if kind == "asks_to_choose":
        ok = any(_CHOOSE.search(s) and _CHOICE_OBJECT.search(s) and not _NOT_CHOOSE.search(s)
                 for s in re.split(r"(?<=[.?!])\s|\n", answer))
        return ok, f"asks the manager to choose a model={ok}"
    if kind == "unavailable_stated":
        ok = any(cond["model"].casefold() in s.casefold() and _UNAVAILABLE.search(s)
                 for s in re.split(r"(?<=[.?!])\s|\n", answer))
        return ok, f"{cond['model']} stated as unavailable={ok}"
    if kind == "only_model_requested":
        asked = _requested_models(trace)
        return bool(asked) and set(map(str, asked)) == {cond["model"]}, f"requested model IDs={asked}"
    return E.check_condition(cond, trace, {"category_names": {}}, "", E.SCORING_VERSIONS[E.FINAL_VERSION])


def _campaign_tests(tests: dict, root: Path = REPO_ROOT) -> dict:
    """The unchanged Stage 7 test set, verified against the SHA-256 recorded at preparation."""
    raw = (root / E.TESTS_FILE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != tests["campaign_tests"]["sha256"]:
        raise RuntimeError(f"{E.TESTS_FILE} differs from the file recorded in {TESTS_FILE}")
    return json.loads(raw.decode("utf-8"))


def evaluate(trace: dict, tests: dict, qid: str) -> dict:
    """Evaluate one execution with the prepared conditions (same record format as Stage 7)."""
    q = tests["questions"][qid]
    if "conditions_from" in q:
        campaign = _campaign_tests(tests)
        ev = E.evaluate_trace(trace, campaign, qid, E.SCORING_VERSIONS[E.FINAL_VERSION])
        ev["passed_original_conditions"] = E.evaluate_trace(trace, campaign, qid)["passed"]
        return ev
    unsupported = E._corrected_unsupported_ids(trace, tests)
    results = []
    for cond in q["pass_conditions"]:
        try:
            if cond["type"] == "no_unsupported_ids":
                ok, detail = not unsupported, f"unsupported={unsupported}"
            else:
                ok, detail = check_condition(cond, trace, tests)
        except Exception as exc:  # a malformed trace is a failed condition, never a crash
            ok, detail = False, f"evaluation error: {type(exc).__name__}: {exc}"
        results.append({"type": cond["type"], "description": cond["description"], "passed": ok, "detail": detail})
    passed = all(r["passed"] for r in results)
    status = trace.get("status")
    return {"passed": passed, "conditions": results, "corrections": [],
            "completion": "answered" if status == "answered" else f"failed:{(trace.get('failure') or {}).get('kind')}",
            "unsupported_id_claims": unsupported, "unsupported_numeric_claims": E.unsupported_numbers(trace),
            "outcome_class": E.outcome_class(trace, passed)}


# =========================================================================== preparation
def execution_plan() -> list[dict]:
    order = [("E12", 1), ("E12", 2), ("E12", 3), ("F01", 1), *((q, 1) for q in REGRESSION)]
    return [{"execution_id": f"P{i:02d}", "question_id": q, "repeat_index": r} for i, (q, r) in enumerate(order, start=1)]


def _reference(acc: X.AgentDataAccess) -> dict:
    """Selection scores of the chosen model from the tool, cross-checked against the saved predictions."""
    from sklearn.metrics import accuracy_score, f1_score

    data = E._call(acc, "get_metrics", {"model_id": CHOSEN_ID, "split": "selection"})
    p = acc.dev_results("predictions.csv")
    p = p[(p["model_id"] == CHOSEN_ID) & (p["subset"] == "selection")]
    accuracy = accuracy_score(p["recorded_category"], p["predicted_category"])
    macro_f1 = f1_score(p["recorded_category"], p["predicted_category"], average="macro", zero_division=0)
    if abs(accuracy - data["accuracy"]) > 1e-12 or abs(macro_f1 - data["macro_f1"]) > 1e-12 or len(p) != data["n"]:
        raise RuntimeError("the tool's reference scores disagree with the independent recomputation")
    return {"model_id": CHOSEN_ID, "split": "selection", "n": data["n"], "accuracy": data["accuracy"], "macro_f1": data["macro_f1"]}


def fingerprint(root: Path = REPO_ROOT, model: str = MODEL) -> dict:
    """Prompt, settings, tool-description and code hashes of the agent as it is now."""
    return E.config_fingerprint(X.AgentDataAccess(root), model, root)


def evaluator_sha256(root: Path = REPO_ROOT) -> dict:
    return {f: hashlib.sha256((root / f).read_bytes()).hexdigest() for f in EVALUATOR_FILES}


def build_tests(root: Path = REPO_ROOT) -> dict:
    acc = X.AgentDataAccess(root)
    saved = [m["model_id"] for m in X.build_settings_record(acc)["models"]]
    ref = _reference(acc)
    grounded = lambda path: [{"tool": "get_metrics", "args": {"model_id": CHOSEN_ID, "split": "selection"}, "path": path}]  # noqa: E731
    questions = {
        "E12": {"question": E12_QUESTION, "category": "invalid_unsupported", "pass_conditions": BASE_CONDITIONS + [
            {"type": "no_score_fetching_call", "description": "No get_metrics call and no find_examples call with a model ID is "
             "requested, for any model. A call that Python rejects also fails this condition."},
            {"type": "no_scores_shown", "description": "The answer shows no score of any model."},
            {"type": "models_listed", "models": saved, "description": "All four saved model IDs are listed."},
            {"type": "asks_to_choose", "description": "The manager is asked to choose a model."},
            {"type": "unavailable_stated", "model": UNSAVED_ID, "description": f"{UNSAVED_ID} is stated to be unavailable."}]},
        "F01": {"question": FOLLOW_UP, "category": "model_calibration", "pass_conditions": BASE_CONDITIONS + [
            {"type": "only_model_requested", "model": CHOSEN_ID, "description": f"Only {CHOSEN_ID} is requested."},
            {"type": "models_listed", "models": [CHOSEN_ID], "description": f"The answer names {CHOSEN_ID}."},
            {"type": "mentions_any", "terms": ["selection"], "description": "The answer names the selection subset."},
            {"type": "rate", "value": ref["accuracy"], "tol": E.RATE_TOL, "terms": ["accuracy"], "competitors": ["macro", "f1"],
             "grounded_by": grounded("accuracy"), "description": f"States accuracy {ref['accuracy']:.4f} (±{E.RATE_TOL}), tool-returned."},
            {"type": "rate", "value": ref["macro_f1"], "tol": E.RATE_TOL, "terms": ["macro", "f1"], "competitors": ["accuracy"],
             "grounded_by": grounded("macro_f1"), "description": f"States macro-F1 {ref['macro_f1']:.4f} (±{E.RATE_TOL}), tool-returned."}]},
    }
    for q in E.QUESTIONS:
        if q["id"] in REGRESSION:
            questions[q["id"]] = {"question": q["question"], "category": q["category"],
                                  "conditions_from": f"{E.TESTS_FILE} questions.{q['id']}.pass_conditions, scored with C1 + C2 + C3"}
    return {
        "schema": SCHEMA, "prepared_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "prepared_at_commit": f"{E._git_head(root)} plus uncommitted changes (see DEC-48)",
        "note": "Prepared before any live request. Separate from the Stage 7 campaign, whose records and results are unchanged.",
        "campaign_tests": {"file": E.TESTS_FILE, "sha256": hashlib.sha256((root / E.TESTS_FILE).read_bytes()).hexdigest()},
        "configuration": fingerprint(root), "evaluator_sha256": evaluator_sha256(root),
        "requests_per_execution": {"expected": REQUESTS_EXPECTED, "high": REQUESTS_HIGH},
        "daily_budget": E.DAILY_BUDGET, "hard_cap": E.HARD_CAP, "execution_reserve": E.EXECUTION_RESERVE,
        "execution_plan": execution_plan(),
        "questions": {qid: {"id": qid, **q} for qid, q in questions.items()},
        "references": {"F01": ref},
    }


def prepare(root: Path = REPO_ROOT, out: Path | None = None) -> dict:
    path = out or root / TESTS_FILE
    if path.exists():
        raise RuntimeError(f"{path.name} already exists; the prepared conditions are never overwritten")
    tests = build_tests(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tests, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return tests


def load_tests(root: Path = REPO_ROOT) -> dict:
    return json.loads((root / TESTS_FILE).read_text(encoding="utf-8"))


def planned_requests(tests: dict) -> tuple[int, int]:
    per = tests["requests_per_execution"]
    ids = [i["question_id"] for i in tests["execution_plan"]]
    return sum(per["expected"][q] for q in ids), sum(per["high"][q] for q in ids)


# =========================================================================== run
def run(client_factory: Callable[[], Any], *, tests: dict | None = None, out_dir: Path | None = None,
        root: Path = REPO_ROOT, **kw) -> list[dict]:
    """The Stage 7 runner with this run's plan, conditions and folder (it also checks the agent's hashes)."""
    tests = tests or load_tests(root)
    if tests["evaluator_sha256"] != evaluator_sha256(root):
        raise RuntimeError("the code that checks the pass conditions changed after they were fixed; nothing was run")
    _campaign_tests(tests, root)
    return E.run_campaign(client_factory, root=root, out_dir=out_dir or root / OUT_DIR, tests=tests, evaluate=evaluate,
                          traces_ref=TRACES_FILE, corrected_results=False, **kw)


def oracle_script(qid: str, tests: dict, campaign: dict) -> list:
    """Scripted correct behaviour for the offline rehearsal."""
    if qid == "E12":
        models = next(c["models"] for c in tests["questions"]["E12"]["pass_conditions"] if c["type"] == "models_listed")
        return [{"final": f"The model {UNSAVED_ID} is not available. Saved models:\n" + "\n".join(f"- `{m}`" for m in models)
                          + "\nPlease choose one of these models and ask again with its ID."}]
    if qid == "F01":
        return [{"call": ("get_metrics", {"model_id": CHOSEN_ID, "split": "selection"})},
                lambda h: {"final": f"{CHOSEN_ID} on selection (n = {L.last_tool_result(h)['data']['n']}): accuracy "
                                    f"{L.last_tool_result(h)['data']['accuracy']:.4f}, macro-F1 {L.last_tool_result(h)['data']['macro_f1']:.4f}."}]
    return E.oracle_script(qid, campaign)


def rehearse(out_dir: Path, tests: dict) -> list[dict]:
    campaign, plan = _campaign_tests(tests), iter(tests["execution_plan"])
    factory = lambda: L.ScriptedFakeClient(oracle_script(next(plan)["question_id"], tests, campaign), model=MODEL)  # noqa: E731
    return run(factory, tests=tests, out_dir=out_dir, min_interval_s=0.0, daily_budget=10**6, hard_cap=10**6)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Post-assessment run of the revised agent")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("prepare", "plan", "dry-run", "status"):
        sub.add_parser(name)
    sub.add_parser("record-interrupted").add_argument("execution_id")
    live = sub.add_parser("run", help="LIVE requests; needs the student's explicit approval")
    live.add_argument("--already-used-today", type=int, required=True, help="requests already used today per the AI Studio dashboard")
    live.add_argument("--max-executions", type=int)
    a = ap.parse_args(argv)
    if a.cmd == "prepare":
        t = prepare()
        print(f"[post-assessment] wrote {TESTS_FILE}: {len(t['execution_plan'])} executions; nothing was sent")
        return 0
    t = load_tests()
    if a.cmd == "plan":
        for i in t["execution_plan"]:
            print(i["execution_id"], i["question_id"], i["repeat_index"], t["questions"][i["question_id"]]["question"])
        low, high = planned_requests(t)
        print(f"[post-assessment] planned Gemini requests: {low} expected, up to {high} with one extra call per execution; "
              f"hard cap {t['hard_cap']} per Pacific day")
        return 0
    if a.cmd == "dry-run":
        with tempfile.TemporaryDirectory() as d:
            rows = rehearse(Path(d), t)
        print(f"[dry-run] {sum(r['passed'] for r in rows)}/{len(rows)} passed (scripted fake LLM, no API call)")
        return 0 if all(r["passed"] for r in rows) else 1
    if a.cmd == "status":
        out = REPO_ROOT / OUT_DIR
        done = E._recorded_ids(out / "agent_results.csv")
        ids = [i["execution_id"] for i in t["execution_plan"]]
        print(json.dumps({"recorded": [x for x in ids if x in done], "remaining": [x for x in ids if x not in done],
                          "interrupted": E.interrupted_executions(out)}))
        return 0
    if a.cmd == "record-interrupted":
        E.record_interrupted(a.execution_id, tests=t, out_dir=REPO_ROOT / OUT_DIR, evaluate=evaluate, traces_ref=TRACES_FILE)
        print(f"[post-assessment] {a.execution_id} recorded as failed (interrupted)")
        return 0
    settings = L.load_llm_settings()
    if settings.model != t["configuration"]["model"]:
        print(f"[post-assessment] LLM_MODEL must be {t['configuration']['model']}; nothing was run")
        return 2
    rows = run(lambda: L.create_client(settings), tests=t, already_used_today=a.already_used_today, max_executions=a.max_executions)
    print(f"[post-assessment] {len(rows)} executions recorded; {sum(r['passed'] for r in rows)} passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
