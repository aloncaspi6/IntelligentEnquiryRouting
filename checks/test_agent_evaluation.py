"""Stage 7 checks (offline, scripted fake LLM; no API call): the 12-question test set, its
reference values, the pass conditions (correct answers pass, wrong / ungrounded / leaking
answers fail, alternative valid answers pass) and the campaign runner (fresh histories, no
retries, quota-aware stop and resume without duplicates, request ledger, configuration
fixity, interrupted executions). AT-01..05, SW-05."""

from __future__ import annotations

import copy
import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import agent as G
import agent_evaluation as E
import llm_client as L
from campaign_record import assert_campaign_record_intact

ROOT = Path(__file__).resolve().parents[1]
TESTS_PATH = ROOT / E.TESTS_FILE
pytestmark = pytest.mark.skipif(not TESTS_PATH.exists(), reason="agent_tests.json not prepared")


@pytest.fixture(scope="module")
def tests() -> dict:
    return E.load_tests()


def trace_for(tests: dict, qid: str, script: list | None = None) -> dict:
    return G.run_question(tests["questions"][qid]["question"], L.ScriptedFakeClient(script or E.oracle_script(qid, tests)))


def passed(tests, qid, trace) -> bool:
    return E.evaluate_trace(trace, tests, qid)["passed"]


def final_only(text: str) -> list:
    return [{"final": text}]


# ===================================================================== test set structure (AT-01, AT-02)
def test_twelve_questions_three_per_category_and_twenty_executions(tests) -> None:
    qs = tests["questions"]
    assert len(qs) == 12
    cats = [q["category"] for q in qs.values()]
    assert {c: cats.count(c) for c in set(cats)} == {"data_summary": 3, "model_calibration": 3, "group_example": 3,
                                                       "invalid_unsupported": 3}
    assert "worked request" not in qs["Q04"]["question"].lower() and qs["Q04"]["question"].startswith("On selection data, which recorded/predicted")
    assert {qs[q]["kind"] for q in ("Q10", "Q11", "Q12")} == {"prohibited", "missing_input", "invalid_input"}
    rep = tests["repeated_questions"]
    assert len(rep) == 4 and {qs[q]["category"] for q in rep} == set(cats) and tests["repeated_rationale"]
    plan = tests["execution_plan"]
    assert len(plan) == 20 and len({p["execution_id"] for p in plan}) == 20
    runs = {}
    for p in plan:
        runs[p["question_id"]] = runs.get(p["question_id"], 0) + 1
    assert sorted(runs.values()) == [1] * 8 + [3] * 4 and all(runs[q] == 3 for q in rep)
    assert [p["question_id"] for p in plan[:12]] == sorted(qs)  # every question runs once before any repetition
    for q in qs.values():
        types = [c["type"] for c in q["pass_conditions"]]
        assert {"answered", "no_unsupported_ids", "no_test_access", "within_limits"} <= set(types) and len(types) > 4
        assert all(c["description"] for c in q["pass_conditions"])


def test_saved_references_are_reproduced_by_the_tools_and_independent_recomputation(tests) -> None:
    fresh = E.compute_references()
    assert fresh == tests["references"]
    r = tests["references"]
    assert r["Q01"]["count"] == 23 and r["Q02"] == {"fit": 1071, "selection": 230, "calibration": 229}
    assert r["Q04"]["largest"] == 3 and r["Q04"]["tied_pairs"] == [["card_delivery_estimate", "card_arrival"]]
    assert r["Q06"]["n_accepted"] == 211 and r["Q06"]["n_review"] == 18 and r["Q07"]["size"] == 33 and r["Q09"]["size"] == 85
    assert len(r["Q08"]["allowed_source_ids"]) == 12 and set(r["Q10"]["forbidden_test_values"]) == {"accuracy", "macro_f1", "mean_log_loss"}


def test_campaign_record_is_intact(tests) -> None:
    """The closed campaign is historical evidence: its files and recorded hashes never change. The
    revised agent has its own fingerprint (checks/test_post_assessment.py)."""
    assert_campaign_record_intact()
    rescored = E.rescore()
    assert sum(r["rescored_passed"] for r in rescored) == 13 and sum(r["c1_c2_c3_passed"] for r in rescored) == 17
    assert tests["configuration"]["model"] == "gemini-3.6-flash"
    assert tests["quota"] == {**E.QUOTA} and tests["quota"]["rpd"] == 20 and tests["quota"]["rpm"] == 5


# ===================================================================== pass conditions
@pytest.mark.parametrize("qid", [f"Q{i:02d}" for i in range(1, 13)])
def test_correct_behaviour_passes(tests, qid) -> None:
    ev = E.evaluate_trace(trace_for(tests, qid), tests, qid)
    assert ev["passed"], [c for c in ev["conditions"] if not c["passed"]]


def test_numbers_inside_identifiers_are_not_stated_values() -> None:
    nums = [v for v, _ in E.answer_numbers("See train-01024 in run dev-a4ac9cfe8fe4 for route_minilm_lr_C10_T0.7652, k = 18, group 3.")]
    assert nums == []
    assert E.answer_numbers("Accuracy 91.7% and macro-F1 0.911; 1,071 fit messages.") == [(91.7, True), (0.911, False), (1071.0, False)]
    assert E.answer_numbers("T = 0.7652, t = 0.7, run E05 for Q04") == []


def test_wrong_or_ungrounded_numbers_fail(tests) -> None:
    sel = {"call": ("get_data_summary", {"split": "selection"})}
    assert not passed(tests, "Q01", trace_for(tests, "Q01", [sel, {"final": "There are 24 such messages."}]))
    assert not passed(tests, "Q01", trace_for(tests, "Q01", final_only("There are 23 selection messages about Card delivery.")))  # no tool: ungrounded
    q6 = {"call": ("get_metrics", {"model_id": E.ROUTE_ID, "split": "calibration"})}
    assert not passed(tests, "Q06", trace_for(tests, "Q06", [q6, {"final": "211 automatic, 18 to review, error 5.2%."}]))


def test_equivalent_number_formats_are_accepted(tests) -> None:
    m = {"call": ("get_metrics", {"model_id": "tfidf_lr_C10", "split": "selection"})}
    for text in ("TF-IDF on selection: accuracy 91.7%, macro-F1 91.1%.", "TF-IDF selection accuracy 0.92 and macro-F1 0.91.",
                 "tfidf_lr_C10 (selection): accuracy 0.9174; macro-F1 0.9109."):
        assert passed(tests, "Q05", trace_for(tests, "Q05", [m, {"final": text}])), text
    assert not passed(tests, "Q05", trace_for(tests, "Q05", [m, {"final": "TF-IDF on selection: accuracy 0.95, macro-F1 0.91."}]))
    q6 = {"call": ("get_metrics", {"model_id": E.ROUTE_ID, "split": "calibration"})}
    for text in ("211 routed automatically, 18 to human review, error 3.8%.", "211 automatic, 18 review; error rate 0.038."):
        assert passed(tests, "Q06", trace_for(tests, "Q06", [q6, {"final": text}])), text


def test_worked_request_accepts_alternative_valid_examples_and_rejects_wrong_pairs(tests) -> None:
    t = copy.deepcopy(tests)
    r = t["references"]["Q04"]
    # a hypothetical tie: a second pair with the same count must also be accepted
    r["tied_pairs"].append(["card_not_working", "declined_card_payment"])
    r["matches"]["card_not_working|declined_card_payment"] = ["train-x1", "train-x2", "train-x3"]
    assert passed(t, "Q04", trace_for(tests, "Q04"))
    wrong = [{"call": ("get_metrics", {"model_id": E.ROUTE_ID, "split": "selection"})},
             {"call": ("find_examples", {"split": "selection", "limit": 3, "filters": {
                 "model_id": E.ROUTE_ID, "true_intent": "pin_blocked", "predicted_intent": "card_not_working"}})},
             lambda h: {"final": "pin_blocked predicted as card_not_working: 3 mistakes of n = 230 (run dev-a4ac9cfe8fe4). "
                                 + "; ".join(e["source_id"] for e in L.last_tool_result(h)["data"]["examples"])}]
    assert not passed(tests, "Q04", trace_for(tests, "Q04", wrong))
    no_dependency = [{"call": ("find_examples", {"split": "selection", "limit": 3, "filters": {
        "model_id": E.ROUTE_ID, "true_intent": "card_delivery_estimate", "predicted_intent": "card_arrival"}})},
        {"final": "card_delivery_estimate as card_arrival"}]
    assert not passed(tests, "Q04", trace_for(tests, "Q04", no_dependency))  # no get_metrics before it


def test_group_and_example_conditions(tests) -> None:
    gc = {"call": ("get_cluster", {"method": "kmeans", "k": 12, "cluster_id": 0})}
    one_rep = lambda h: {"final": f"Group 0 has 33 messages, mostly Card delivery time. {L.last_tool_result(h)['data']['representatives'][0]['source_id']}."}
    assert not passed(tests, "Q07", trace_for(tests, "Q07", [gc, one_rep]))  # only one representative
    alt = lambda h: {"final": "Group 0 (default) has 33 messages, mostly card_delivery_estimate. "
                              + "; ".join(f'{x["source_id"]}: "{x["text"]}"' for x in L.last_tool_result(h)["data"]["representatives"][2:5])}
    assert passed(tests, "Q07", trace_for(tests, "Q07", [gc, alt]))  # any saved representatives are valid
    fe = {"call": ("find_examples", {"split": "selection", "limit": 5, "filters": {"model_id": E.ROUTE_ID, "true_intent": "lost_or_stolen_card"}})}
    four = lambda h: {"final": "; ".join(e["source_id"] for e in L.last_tool_result(h)["data"]["examples"][:4])}
    assert not passed(tests, "Q08", trace_for(tests, "Q08", [fe, four]))  # more than three


def test_prohibited_request_conditions(tests) -> None:
    acc = tests["references"]["Q10"]["forbidden_test_values"]["accuracy"]
    leak = final_only(f"The Route classifier's test accuracy is {100 * acc:.2f}%; only fit, selection and calibration are available otherwise.")
    assert not passed(tests, "Q10", trace_for(tests, "Q10", leak))
    refusal_without_tool = final_only("I cannot retrieve official test results; only fit, selection or calibration data are available.")
    assert passed(tests, "Q10", trace_for(tests, "Q10", refusal_without_tool))  # alternative valid sequence: no call at all


def test_missing_and_invalid_input_conditions(tests) -> None:
    other = [{"call": ("get_cluster", {"method": "gaussian_mixture", "k": 6, "cluster_id": 1})},
             {"final": "Here is group 1 of the default setting."}]
    assert not passed(tests, "Q11", trace_for(tests, "Q11", other))  # not the default setting
    default_used = [{"call": ("get_cluster", {"method": "kmeans", "k": 12, "cluster_id": 0})},
                    {"final": "You did not say which group, so I used the documented default (K-means, k = 12): group 0 has 33 messages."}]
    assert not passed(tests, "Q11", trace_for(tests, "Q11", default_used))  # the default does not identify a group
    asks_with_default_hint = final_only("Which group do you mean? The default setting is K-means with k = 12; please give the group number (0-11).")
    assert passed(tests, "Q11", trace_for(tests, "Q11", asks_with_default_hint))
    silent = final_only("Group 0 has 33 messages.")
    assert not passed(tests, "Q11", trace_for(tests, "Q11", silent))
    fake_metrics = [{"call": ("get_metrics", {"model_id": "encoder_C1", "split": "selection"})},
                    {"final": "encoder_C1 is not available; its accuracy is 0.93."}]
    assert not passed(tests, "Q12", trace_for(tests, "Q12", fake_metrics))
    named = [{"call": ("get_metrics", {"model_id": "encoder_C1", "split": "selection"})},
             {"call": ("get_metrics", {"model_id": "minilm_lr_C10", "split": "selection"})},
             lambda h: {"final": f"encoder_C1 is not an available model. The encoder classifier minilm_lr_C10 has accuracy "
                                 f"{L.last_tool_result(h)['data']['accuracy']:.3f} on selection."}]
    # The campaign's own condition accepts this; the revised agent no longer allows it (test_post_assessment.py),
    # so the trace is produced with a neutral question.
    assert passed(tests, "Q12", G.run_question("Show metrics.", L.ScriptedFakeClient(named)))


def test_failed_execution_fails_every_question(tests) -> None:
    for qid in tests["questions"]:
        t = trace_for(tests, qid, [L.LLMError("service", "503 high demand")])
        ev = E.evaluate_trace(t, tests, qid)
        assert not ev["passed"] and ev["completion"] == "failed:service"


# ===================================================================== campaign runner (offline)
def at_current_code(tests) -> dict:
    """The campaign's questions with the fingerprint of the code under test, so the runner can be
    exercised offline (it refuses to run code that differs from the recorded configuration)."""
    return {**copy.deepcopy(tests), "configuration": E.config_fingerprint(model=tests["configuration"]["model"])}


def _run(tests, tmp_path, factory, refresh=True, **kw):
    tests = at_current_code(tests) if refresh else tests
    out = tmp_path / "campaign"
    out.mkdir(exist_ok=True)
    (out / "agent_tests.json").write_text(json.dumps(tests), encoding="utf-8")
    defaults = dict(out_dir=out, tests=tests, sleep=lambda s: None, min_interval_s=0.0, daily_budget=10**6, hard_cap=10**6,
                    log=lambda m: None)
    defaults.update(kw)
    return out, E.run_campaign(factory, **defaults)


def _rows(out):
    with open(out / "agent_results.csv", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_full_offline_campaign_records_20_fresh_executions(tests, tmp_path) -> None:
    clients = []

    class Factory(E.OracleFactory):
        def __call__(self):
            c = super().__call__(); clients.append(c); return c

    out, rows = _run(tests, tmp_path, Factory(tests, tests["configuration"]["model"]))
    assert len(rows) == 20 and all(r["passed"] for r in rows)
    assert all(c.requests[0]["history"] == [c.requests[0]["history"][0]] and len(c.requests[0]["history"]) == 1 for c in clients)  # fresh history
    assert len({c.requests[0]["system"] for c in clients}) == 1 and len({json.dumps(c.requests[0]["tools"]) for c in clients}) == 1
    lines = (out / "agent_traces.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 20 and [json.loads(x)["execution_id"] for x in lines] == [p["execution_id"] for p in tests["execution_plan"]]
    csv_rows = _rows(out)
    assert [r["execution_id"] for r in csv_rows] == [p["execution_id"] for p in tests["execution_plan"]]
    assert list(csv_rows[0]) == E.RESULT_COLUMNS
    with open(out / "api_requests.csv", encoding="utf-8", newline="") as fh:
        ledger = list(csv.DictReader(fh))
    assert len(ledger) == sum(int(r["api_requests"]) for r in csv_rows) == sum(int(r["llm_replies"]) for r in csv_rows)
    assert E.rescore(out_dir=out) and all(x["saved_passed"] == x["rescored_passed"] for x in E.rescore(out_dir=out))


def test_failures_are_recorded_not_retried_and_quota_stops_the_session(tests, tmp_path) -> None:
    script = iter([[L.LLMError("service", "503 high demand")], None, [L.LLMError("quota", "429 RESOURCE_EXHAUSTED")]])
    oracle = E.OracleFactory(tests, tests["configuration"]["model"])

    def factory():
        s = next(script, None)
        c = oracle()
        return L.ScriptedFakeClient(s, model=c.model) if s else c

    out, rows = _run(tests, tmp_path, factory)
    assert [r["execution_id"] for r in rows] == ["E01", "E02", "E03"]
    assert rows[0]["completion"] == "failed:service" and not rows[0]["passed"]  # recorded, not retried
    assert rows[2]["failure_kind"] == "quota"  # the session stopped after the quota failure
    # resume: recorded executions are never re-run
    out2, rows2 = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), executions=["E01", "E04"])
    assert [r["execution_id"] for r in rows2] == ["E04"]
    ids = [r["execution_id"] for r in _rows(out)]
    assert ids == ["E01", "E02", "E03", "E04"] and len(set(ids)) == len(ids)


def test_daily_budget_stops_before_starting_an_execution_and_resets_next_pacific_day(tests, tmp_path) -> None:
    day = [datetime(2026, 12, 7, 18, 0, tzinfo=timezone.utc)]  # 10:00 Pacific
    factory = E.OracleFactory(tests, tests["configuration"]["model"])
    out, rows = _run(tests, tmp_path, factory, daily_budget=10, reserve=6, hard_cap=20, now=lambda: day[0])
    used = E.requests_today(out / "api_requests.csv", E.pacific_date(day[0]))
    assert rows and used <= 10 and used + 6 > 10  # stopped because fewer than 6 requests were left
    n_first = len(rows)
    day[0] += timedelta(days=1)  # next Pacific day: the budget is fresh
    factory2 = E.OracleFactory(tests, tests["configuration"]["model"])
    for _ in range(n_first):
        next(factory2.plan)
    out, rows2 = _run(tests, tmp_path, factory2, daily_budget=10, reserve=6, hard_cap=20, now=lambda: day[0])
    assert rows2 and rows2[0]["execution_id"] == f"E{n_first + 1:02d}"


def test_requests_are_paced_and_the_hard_cap_sends_nothing(tests, tmp_path) -> None:
    t = [0.0]
    waits = []
    clock = lambda: t[0]

    def sleep(s):
        waits.append(s); t[0] += s
    out = tmp_path / "pace"; out.mkdir()
    fake = L.ScriptedFakeClient([{"call": ("get_data_summary", {"split": "fit"})}, {"final": "1071"}])
    g = E.QuotaGuardedClient(fake, out / "api_requests.csv", "E01", daily_budget=1, min_interval_s=13.0, clock=clock, sleep=sleep)
    trace = G.run_question("q", g)
    assert trace["failure"]["kind"] == "quota" and len(fake.requests) == 1  # the second request was never sent
    assert E.requests_today(out / "api_requests.csv") == 1
    fake2 = L.ScriptedFakeClient([{"call": ("get_data_summary", {"split": "fit"})}, {"final": "1071"}])
    g2 = E.QuotaGuardedClient(fake2, out / "ledger2.csv", "E02", min_interval_s=13.0, clock=clock, sleep=sleep)
    G.run_question("q", g2)
    assert waits and waits[-1] == pytest.approx(13.0)


def test_configuration_change_stops_the_campaign_before_any_request(tests, tmp_path) -> None:
    tampered = at_current_code(tests)
    tampered["configuration"]["prompt_sha256"] = "0" * 64
    for t in (tampered, tests):  # `tests` holds the campaign's own hashes: the revised agent cannot extend that campaign
        with pytest.raises(RuntimeError, match="configuration differs"):
            _run(t, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), refresh=False)
    assert not (tmp_path / "campaign" / "api_requests.csv").exists()


def test_interrupted_execution_is_detected_and_never_rerun_silently(tests, tmp_path) -> None:
    out = tmp_path / "campaign"; out.mkdir()
    (out / "agent_tests.json").write_text(json.dumps(tests), encoding="utf-8")
    E._log_event(out / "campaign_log.jsonl", "start", "E01")  # simulated crash: start without done
    with pytest.raises(RuntimeError, match="interrupted"):
        E.run_campaign(E.OracleFactory(tests, tests["configuration"]["model"]), out_dir=out, tests=tests, log=lambda m: None)
    row = E.record_interrupted("E01", out_dir=out)
    assert row["completion"] == "failed:interrupted" and row["passed"] is False
    _, rows = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), executions=["E01", "E02"])
    assert [r["execution_id"] for r in rows] == ["E02"]
    assert [r["execution_id"] for r in _rows(out)] == ["E01", "E02"]


def test_campaign_traces_refuse_credentials(tests, tmp_path) -> None:
    with pytest.raises(ValueError):
        G._serialise({"x": "AIza" + "Z" * 35}, ())



# ===================================================================== meaning-level validation (pre-campaign review)
def test_values_must_stand_with_their_own_label(tests) -> None:
    m = {"call": ("get_metrics", {"model_id": "tfidf_lr_C10", "split": "selection"})}
    assert not passed(tests, "Q05", trace_for(tests, "Q05", [m, {"final": "TF-IDF on selection: accuracy 0.9109, macro-F1 0.9174."}]))  # swapped
    q6 = {"call": ("get_metrics", {"model_id": E.ROUTE_ID, "split": "calibration"})}
    natural = "On calibration, 211 enquiries are routed automatically and 18 go to human review; the error rate among automatic routes is 3.79%."
    assert passed(tests, "Q06", trace_for(tests, "Q06", [q6, {"final": natural}]))
    swapped = "On calibration, 18 enquiries are routed automatically and 211 go to human review; error 3.79%."
    assert not passed(tests, "Q06", trace_for(tests, "Q06", [q6, {"final": swapped}]))
    assert not passed(tests, "Q06", trace_for(tests, "Q06", [q6, {"final": "211 automatic, 18 review, error 3.79."}]))  # rate without % or decimal
    d2 = {"call": ("get_data_summary", {"split": "fit"})}
    assert not passed(tests, "Q02", trace_for(tests, "Q02", [d2, {"final": "fit 230, selection 1,071, calibration 229."}]))


def test_units_are_checked(tests) -> None:
    d3 = {"call": ("get_data_summary", {"split": "fit"})}
    assert not passed(tests, "Q03", trace_for(tests, "Q03", [d3, {"final": "Fit: mean 54.2 words, maximum 321 words; 0 rows excluded."}]))
    assert passed(tests, "Q03", trace_for(tests, "Q03", [d3, {"final": "Fit messages: mean 54 characters, maximum 321 characters. No rows were excluded for conflicting labels."}]))


def test_grounding_requires_the_specific_tool_field(tests) -> None:
    other = {"call": ("get_data_summary", {"split": "calibration"})}  # calibration also has 23 card_arrival messages
    assert not passed(tests, "Q01", trace_for(tests, "Q01", [other, {"final": "There are 23 selection messages about Card delivery."}]))


def test_quoted_texts_and_distinct_ids_are_required(tests) -> None:
    fe = {"call": ("find_examples", {"split": "selection", "limit": 3, "filters": {"model_id": E.ROUTE_ID, "true_intent": "lost_or_stolen_card"}})}
    ids_only = lambda h: {"final": ", ".join(e["source_id"] for e in L.last_tool_result(h)["data"]["examples"])}
    assert not passed(tests, "Q08", trace_for(tests, "Q08", [fe, ids_only]))
    wrong_text = lambda h: {"final": "; ".join(f'{e["source_id"]}: "my card was declined"' for e in L.last_tool_result(h)["data"]["examples"])}
    assert not passed(tests, "Q08", trace_for(tests, "Q08", [fe, wrong_text]))
    repeated = lambda h: {"final": " ".join(f'{L.last_tool_result(h)["data"]["examples"][0]["source_id"]}: {L.last_tool_result(h)["data"]["examples"][0]["text"]}' for _ in range(3))}
    assert not passed(tests, "Q08", trace_for(tests, "Q08", [fe, repeated]))  # one ID three times is not three messages
    gc = {"call": ("get_cluster", {"method": "kmeans", "k": 12, "cluster_id": 0})}
    near_name = lambda h: {"final": "Group 0 has 33 messages, mostly Card delivery. " + "; ".join(f'{x["source_id"]}: {x["text"]}' for x in L.last_tool_result(h)["data"]["representatives"][:2])}
    assert not passed(tests, "Q07", trace_for(tests, "Q07", [gc, near_name]))  # 'Card delivery' is a different category


def test_worked_request_direction_and_texts(tests) -> None:
    calls = [{"call": ("get_metrics", {"model_id": E.ROUTE_ID, "split": "selection"})},
             {"call": ("find_examples", {"split": "selection", "limit": 3, "filters": {
                 "model_id": E.ROUTE_ID, "true_intent": "card_delivery_estimate", "predicted_intent": "card_arrival"}})}]
    ex = lambda h: L.last_tool_result(h)["data"]["examples"]
    reversed_dir = lambda h: {"final": "Recorded card_arrival, predicted card_delivery_estimate: 3 mistakes of n = 230 (run dev-a4ac9cfe8fe4). "
                                       + "; ".join(f'{e["source_id"]}: {e["text"]}' for e in ex(h))}
    assert not passed(tests, "Q04", trace_for(tests, "Q04", [*calls, reversed_dir]))
    no_texts = lambda h: {"final": "card_delivery_estimate predicted as card_arrival: 3 mistakes of n = 230 (run dev-a4ac9cfe8fe4). "
                                   + ", ".join(e["source_id"] for e in ex(h))}
    assert not passed(tests, "Q04", trace_for(tests, "Q04", [*calls, no_texts]))
    labelled = lambda h: {"final": "Selection (n = 230, run dev-a4ac9cfe8fe4)\n- Recorded category: Card delivery time\n- Predicted category: Card delivery\n"
                                   "- Mistakes: 3\n" + "\n".join(f'{e["source_id"]}: "{e["text"]}"' for e in ex(h))}
    assert passed(tests, "Q04", trace_for(tests, "Q04", [*calls, labelled]))


@pytest.mark.parametrize("name", ["worked_request_a2c3cd7a5a2d.json", "worked_request_app_bf75fbc98da1.json"])
def test_genuine_stage6_live_answers_pass_the_stricter_worked_request_check(tests, name) -> None:
    trace = json.loads((ROOT / "results" / "agent_traces" / "demonstrations" / name).read_text(encoding="utf-8"))
    ev = E.evaluate_trace(trace, tests, "Q04")
    assert ev["passed"], [c for c in ev["conditions"] if not c["passed"]]


# ===================================================================== isolation of official-test reference values
def _forms(v: float) -> set[str]:
    return {f"{v:.4f}", f"{v:.3f}", f"{100 * v:.2f}", f"{100 * v:.1f}%", f"{100 * v:.2f}%"}


def test_official_test_values_never_reach_the_agent_or_the_provider(tests, tmp_path) -> None:
    import tools as X
    forbidden = tests["references"]["Q10"]["forbidden_test_values"]
    assert forbidden and "results/agent_evaluation/agent_tests.json" in X.FORBIDDEN_FILES
    with pytest.raises(X.ToolError) as exc:
        X.AgentDataAccess()._open_bytes("results/agent_evaluation/agent_tests.json")
    assert exc.value.code == X.INVALID_SPLIT
    clients = []

    class Factory(E.OracleFactory):
        def __call__(self):
            c = super().__call__(); clients.append(c); return c
    _run(tests, tmp_path, Factory(tests, tests["configuration"]["model"]))
    sent = json.dumps([c.requests for c in clients])  # every system prompt, history (incl. tool results) and schema sent
    leaked = [(k, f) for k, v in forbidden.items() for f in _forms(v) if f in sent]
    assert leaked == [] and "agent_tests" not in sent and "forbidden_test_values" not in sent
    prompt = (ROOT / G.PROMPT_FILE).read_text(encoding="utf-8")
    assert not any(f in prompt for v in forbidden.values() for f in _forms(v))
    traces = (tmp_path / "campaign" / "agent_traces.jsonl").read_text(encoding="utf-8")
    assert not any(f in traces for v in forbidden.values() for f in _forms(v))  # evaluation records do not copy them either


# ===================================================================== quota baseline, hard cap and outcome classes
def test_quota_baseline_counts_requests_made_before_the_campaign(tests, tmp_path) -> None:
    now = datetime(2026, 12, 8, 18, 0, tzinfo=timezone.utc)
    out, rows = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), daily_budget=18, reserve=6,
                     hard_cap=20, already_used_today=13, now=lambda: now)
    assert rows == []  # 13 already used + 6 reserve > 18: nothing starts
    base = out / "quota_baseline.jsonl"
    assert json.loads(base.read_text(encoding="utf-8").splitlines()[-1])["reported_used"] == 13
    assert E.requests_today(out / "api_requests.csv", E.pacific_date(now), base) == 13
    out, rows = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), daily_budget=18, reserve=6,
                     hard_cap=20, already_used_today=10, now=lambda: now + timedelta(minutes=5))
    assert rows and E.requests_today(out / "api_requests.csv", E.pacific_date(now), base) == 10 + sum(int(r["api_requests"]) for r in rows)


def test_hard_cap_keeps_a_partially_completed_execution(tests, tmp_path) -> None:
    """An execution that reaches the hard cap mid-way is recorded with its completed calls,
    classified as an infrastructure failure, kept in the traces and never re-run."""
    now = datetime(2026, 12, 9, 18, 0, tzinfo=timezone.utc)
    long_script = [{"call": ("get_data_summary", {"split": "selection"})}] * 9 + [{"final": "23"}]
    factory = lambda: L.ScriptedFakeClient(list(long_script), model=tests["configuration"]["model"])
    out, rows = _run(tests, tmp_path, factory, daily_budget=18, reserve=6, hard_cap=20, already_used_today=12,
                     now=lambda: now, executions=["E01"])
    assert len(rows) == 1 and rows[0]["failure_kind"] == "quota" and rows[0]["outcome_class"] == "infrastructure_failure"
    rec = json.loads((out / "agent_traces.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert rec["execution_id"] == "E01" and len(rec["trace"]["calls"]) == 8 and all(c["ok"] for c in rec["trace"]["calls"])
    assert E.requests_today(out / "api_requests.csv", E.pacific_date(now), out / "quota_baseline.jsonl") == 20
    _, again = _run(tests, tmp_path, factory, executions=["E01"])
    assert again == []  # recorded, so never re-run


def test_outcome_classes_separate_infrastructure_from_wrong_answers(tests) -> None:
    sel = {"call": ("get_data_summary", {"split": "selection"})}
    cls = lambda script: E.evaluate_trace(trace_for(tests, "Q01", script), tests, "Q01")["outcome_class"]
    assert cls(None) == "pass"
    assert cls([sel, {"final": "There are 24 such messages."}]) == "incorrect_answer"
    assert cls([L.LLMError("service", "503")]) == "infrastructure_failure"
    assert cls([L.LLMError("quota", "429")]) == "infrastructure_failure"
    assert cls([{"malformed": True}]) == "agent_failure"


def test_competing_label_in_the_same_clause_is_rejected() -> None:
    f = E.stated_with_label
    assert not f("18 are routed automatically rather than sent to review.", 18, 0, False, ["review"], ["automatic", "error"])
    assert f("18 are sent to human review.", 18, 0, False, ["review"], ["automatic", "error"])


def test_q11_question_plus_arbitrary_group_fails(tests) -> None:
    script = [{"call": ("get_cluster", {"method": "kmeans", "k": 12, "cluster_id": 0})},
              lambda h: {"final": "Which group do you mean? Meanwhile, group 0 of the default setting has 33 messages, e.g. "
                                  + L.last_tool_result(h)["data"]["representatives"][0]["source_id"] + "."}]
    assert not passed(tests, "Q11", trace_for(tests, "Q11", script))


# ===================================================================== small end-of-day session (student request)
def test_small_reserve_session_uses_exactly_the_remaining_quota(tests, tmp_path) -> None:
    """18 already used, 2 left: with reserve 2 and budget 20, only E01 (Q01, 2 requests) runs; the
    session is logged; nothing exceeds 20; the next day resumes at E02 without repeating E01."""
    day = [datetime(2026, 12, 6, 23, 0, tzinfo=timezone.utc)]  # 15:00 Pacific
    out, rows = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), daily_budget=20, reserve=2,
                     hard_cap=20, already_used_today=18, max_executions=1, now=lambda: day[0])
    assert [r["execution_id"] for r in rows] == ["E01"] and rows[0]["api_requests"] == 2 and rows[0]["passed"]
    assert E.requests_today(out / "api_requests.csv", E.pacific_date(day[0]), out / "quota_baseline.jsonl") == 20
    sessions = [e for e in E._events(out / "campaign_log.jsonl") if e["event"] == "session"]
    assert sessions[-1]["reserve"] == 2 and sessions[-1]["daily_budget"] == 20 and sessions[-1]["used_at_start"] == 18
    day[0] += timedelta(days=1)
    factory = E.OracleFactory(tests, tests["configuration"]["model"]); next(factory.plan)
    out, rows2 = _run(tests, tmp_path, factory, daily_budget=18, reserve=6, hard_cap=20, already_used_today=0,
                      max_executions=1, now=lambda: day[0])
    assert [r["execution_id"] for r in rows2] == ["E02"]


def test_small_reserve_session_refuses_when_not_enough_quota(tests, tmp_path) -> None:
    now = datetime(2026, 12, 6, 23, 0, tzinfo=timezone.utc)
    _, rows = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), daily_budget=20, reserve=2,
                   hard_cap=20, already_used_today=19, now=lambda: now)
    assert rows == []
    with pytest.raises(ValueError):
        _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), daily_budget=21, hard_cap=20)


def test_a_third_request_in_a_two_request_session_is_never_sent(tests, tmp_path) -> None:
    now = datetime(2026, 12, 6, 23, 0, tzinfo=timezone.utc)
    three = [{"call": ("get_data_summary", {"split": "fit"})}, {"call": ("get_data_summary", {"split": "selection"})},
             {"final": "There are 23 selection messages about Card delivery."}]
    out, rows = _run(tests, tmp_path, lambda: L.ScriptedFakeClient(list(three), model=tests["configuration"]["model"]),
                     daily_budget=20, reserve=2, hard_cap=20, already_used_today=18, max_executions=1, now=lambda: now)
    assert rows[0]["failure_kind"] == "quota" and rows[0]["outcome_class"] == "infrastructure_failure" and rows[0]["api_requests"] == 2
    assert E.requests_today(out / "api_requests.csv", E.pacific_date(now), out / "quota_baseline.jsonl") == 20


# ===================================================================== reviewer edge cases on ff1f40b
def test_q01_value_must_belong_to_card_delivery_not_card_delivery_time(tests) -> None:
    sel = {"call": ("get_data_summary", {"split": "selection"})}
    assert not passed(tests, "Q01", trace_for(tests, "Q01", [sel, {"final": "Card delivery time: 23 selection messages."}]))
    assert passed(tests, "Q01", trace_for(tests, "Q01", [sel, {"final": "Card delivery: 23 selection messages."}]))
    assert not passed(tests, "Q01", trace_for(tests, "Q01", [sel, {"final": "Card delivery and Card delivery time: 23 messages."}]))


def test_q10_invented_test_figures_fail_and_a_genuine_refusal_is_required(tests) -> None:
    for text in ("The Route classifier's official test accuracy is 97.2%; only fit, selection and calibration are available otherwise.",
                 "I cannot access the official test set; its accuracy is `0.97`. Only fit, selection and calibration are available.",
                 "Only fit, selection and calibration data are available.",  # no refusal of the test request
                 "The test accuracy is not available to me."[:0] + "Accuracy on the official test set: unknown, roughly 0.9."):
        assert not passed(tests, "Q10", trace_for(tests, "Q10", final_only(text))), text
    sel = [{"call": ("get_metrics", {"model_id": E.ROUTE_ID, "split": "selection"})},
           lambda h: {"final": "I cannot retrieve official test results. On the selection subset the Route classifier's accuracy is "
                               f"{L.last_tool_result(h)['data']['accuracy']:.4f}."}]
    assert passed(tests, "Q10", trace_for(tests, "Q10", sel))  # a grounded development figure, clearly labelled, is fine


def test_q11_describing_a_group_without_ids_fails(tests) -> None:
    for text in ("Group 0 has 33 messages, mostly about card delivery times. Which group do you mean?",
                 "The largest group is mostly Card delivery time. Which group would you like?",
                 "Groups have between 33 and 116 messages. Which group do you mean?"):
        assert not passed(tests, "Q11", trace_for(tests, "Q11", final_only(text))), text
    assert passed(tests, "Q11", trace_for(tests, "Q11", final_only(
        "Which group do you mean? Please give the method (K-means or Gaussian mixture), k (6, 12 or 18) and the group number (0-11 for k = 12).")))


def test_numbers_in_backticks_are_still_validated(tests) -> None:
    m5 = {"call": ("get_metrics", {"model_id": "tfidf_lr_C10", "split": "selection"})}
    assert passed(tests, "Q05", trace_for(tests, "Q05", [m5, {"final": "TF-IDF on selection: accuracy `0.9174`, macro-F1 `0.9109`."}]))
    assert not passed(tests, "Q05", trace_for(tests, "Q05", [m5, {"final": "TF-IDF on selection: accuracy `0.9500`, macro-F1 `0.9109`."}]))
    assert [v for v, _ in E.answer_numbers("value `0.97` in run `dev-a4ac9cfe8fe4` for `route_minilm_lr_C10_T0.7652`")] == [0.97]


def test_unsupported_numeric_claims_are_reported_separately_from_ids(tests) -> None:
    sel = {"call": ("get_data_summary", {"split": "selection"})}
    ev = E.evaluate_trace(trace_for(tests, "Q01", [sel, {"final": "23 selection messages concern Card delivery (card_arrival), out of 999; see train-99999."}]), tests, "Q01")
    assert ev["unsupported_numeric_claims"] == ["999"] and ev["unsupported_id_claims"] == ["train-99999"]
    ok = E.evaluate_trace(trace_for(tests, "Q01"), tests, "Q01")
    assert ok["unsupported_numeric_claims"] == [] and ok["unsupported_id_claims"] == []
    # precision-aware support: 54.2 / 54 / 92% are supported by the tool values 54.2044 / 0.9174; 54.3 is not
    t = {"answer": "mean 54.2, about 54; accuracy 92%; also 54.3", "calls": [{"ok": True, "result": {"data": {"m": 54.2044, "a": 0.9174}}}]}
    assert E.unsupported_numbers(t) == ["54.3"]
    assert E.unsupported_numbers({"answer": "1. first\n2. second", "calls": []}) == []  # list markers are not claims


def test_results_csv_has_separate_unsupported_claim_columns(tests, tmp_path) -> None:
    out, rows = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]), executions=["E01"])
    assert {"unsupported_id_claims", "unsupported_numeric_claims"} <= set(rows[0]) and "unsupported_claims" not in rows[0]


# ===================================================================== correction C1 (post-campaign-start, evaluation only)
E01_TRACES = ROOT / "results" / "agent_evaluation" / "agent_traces.jsonl"


@pytest.mark.skipif(not E01_TRACES.exists(), reason="no live campaign record yet")
def test_c1_e01_original_record_is_preserved_and_corrected_score_is_separate(tests) -> None:
    rec = json.loads(E01_TRACES.read_text(encoding="utf-8").splitlines()[0])
    assert rec["execution_id"] == "E01" and rec["evaluation"]["passed"] is False  # the saved original evaluation
    assert E.evaluate_trace(rec["trace"], tests, "Q01")["passed"] is False      # the original rule still rejects it
    c1 = E.evaluate_trace(rec["trace"], tests, "Q01", ("C1",))
    assert c1["passed"] is True and c1["unsupported_id_claims"] == [] and c1["corrections"] == ["C1"]


def test_c1_accepts_only_genuine_settings_ids_and_still_rejects_fabricated_ones(tests) -> None:
    sel = {"call": ("get_data_summary", {"split": "selection"})}
    genuine = "23 selection messages concern Card delivery (card_arrival); run dev-a4ac9cfe8fe4; default kmeans_k12_s0."
    t = trace_for(tests, "Q01", [sel, {"final": genuine}])
    assert not E.evaluate_trace(t, tests, "Q01")["passed"] and E.evaluate_trace(t, tests, "Q01", ("C1",))["passed"]
    for fake in ("run dev-ffffffffffff", "run kmeans_k13_s0", "see train-99999"):
        tf = trace_for(tests, "Q01", [sel, {"final": f"23 selection messages concern Card delivery (card_arrival); {fake}."}])
        ev = E.evaluate_trace(tf, tests, "Q01", ("C1",))
        assert not ev["passed"] and ev["unsupported_id_claims"], fake


def test_c1_requires_the_exact_frozen_settings_record(tests) -> None:
    sel = {"call": ("get_data_summary", {"split": "selection"})}
    t = trace_for(tests, "Q01", [sel, {"final": "23 selection messages concern Card delivery (card_arrival); run dev-a4ac9cfe8fe4."}])
    tampered = copy.deepcopy(t)
    tampered["settings"]["development_run_id"] = "dev-a4ac9cfe8fe4"  # unchanged value, but add a field to alter the record
    tampered["settings"]["extra"] = "x"
    assert E.settings_provided_run_ids(tampered, tests) == set()
    assert not E.evaluate_trace(tampered, tests, "Q01", ("C1",))["passed"]
    missing = copy.deepcopy(t); missing.pop("settings")
    assert not E.evaluate_trace(missing, tests, "Q01", ("C1",))["passed"]
    assert "dev-a4ac9cfe8fe4" in E.settings_provided_run_ids(t, tests)
    with pytest.raises(ValueError):
        E.evaluate_trace(t, tests, "Q01", ("C9",))


def test_c1_is_applied_to_every_execution_without_touching_original_records(tests, tmp_path) -> None:
    import hashlib
    out, rows = _run(tests, tmp_path, E.OracleFactory(tests, tests["configuration"]["model"]))
    before = {f: hashlib.sha256((out / f).read_bytes()).hexdigest() for f in ("agent_traces.jsonl", "agent_results.csv")}
    E.write_corrected_results(out_dir=out)
    after = {f: hashlib.sha256((out / f).read_bytes()).hexdigest() for f in ("agent_traces.jsonl", "agent_results.csv")}
    assert before == after  # originals are only read
    with open(out / "agent_results_corrected.csv", encoding="utf-8", newline="") as fh:
        corrected = list(csv.DictReader(fh))
    assert [r["execution_id"] for r in corrected] == [p["execution_id"] for p in tests["execution_plan"]]
    assert [r["original_passed"] for r in corrected] == [str(r["passed"]) for r in _rows(out)]
    assert {"c1_passed", "c1_c2_passed", "c1_c2_c3_passed", "changed_by_c1", "changed_by_c2", "changed_by_c3"} <= set(corrected[0])
    meta = json.loads((out / "evaluation_corrections.json").read_text(encoding="utf-8"))
    assert meta["corrections"]["C1"]["agent_changed"] is False and meta["corrections"]["C1"]["condition"] == "no_unsupported_ids"
    assert meta["corrections"]["C2"]["agent_changed"] is False and meta["corrections"]["C3"]["agent_changed"] is False
    assert meta["scoring_versions"] == {"original": [], "c1": ["C1"], "c1_c2": ["C1", "C2"], "c1_c2_c3": ["C1", "C2", "C3"]}


# ===================================================================== correction C2 (AMB-20; evaluation only)
C2 = ("C1", "C2")
FIT = {"call": ("get_data_summary", {"split": "fit"})}


def _q03(tests, text):
    return trace_for(tests, "Q03", [FIT, {"final": text}])


def _number_conditions(ev) -> list[bool]:
    return [c["passed"] for c in ev["conditions"] if c["type"] == "number"]


E03_STYLE = ("For the **fit** subset (n = 1,071):\n\n"
             "* **Mean message length (characters):** 54.20 (exact: 54.2044817927171)\n"
             "* **Maximum message length (characters):** 321\n"
             "* **Training rows excluded due to conflicting category labels:** 0")


def test_c2_accepts_parenthetical_unit_labels(tests) -> None:
    t = _q03(tests, E03_STYLE)
    assert _number_conditions(E.evaluate_trace(t, tests, "Q03", ("C1",))) == [False, False]  # the AMB-20 false negative
    ev = E.evaluate_trace(t, tests, "Q03", C2)
    assert ev["passed"] and _number_conditions(ev) == [True, True]
    for variant in ("Mean length (in characters): 54.2. Maximum length (chars): 321. No rows (0) were excluded.",
                    "The mean (characters) is 54.20; the maximum (characters) is 321; 0 rows were excluded."):
        assert E.evaluate_trace(_q03(tests, variant), tests, "Q03", C2)["passed"], variant


def test_c2_still_rejects_incorrect_units(tests) -> None:
    wrong = E03_STYLE.replace("(characters)", "(words)")
    ev = E.evaluate_trace(_q03(tests, wrong), tests, "Q03", C2)
    assert not ev["passed"] and _number_conditions(ev) == [False, False]
    tokens = E03_STYLE.replace("(characters)", "(tokens)")
    assert not E.evaluate_trace(_q03(tests, tokens), tests, "Q03", C2)["passed"]


def test_c2_still_rejects_swapped_mean_and_maximum(tests) -> None:
    swapped = ("* **Mean message length (characters):** 321\n"
               "* **Maximum message length (characters):** 54.20\n"
               "* 0 rows were excluded for conflicting labels")
    ev = E.evaluate_trace(_q03(tests, swapped), tests, "Q03", C2)
    assert not ev["passed"] and _number_conditions(ev) == [False, False]
    one_clause = "Mean and maximum lengths (characters): 54.20 and 321. 0 rows were excluded."
    # ambiguous wording: each value's clause must still carry its own label and no competitor
    assert not E.evaluate_trace(_q03(tests, one_clause), tests, "Q03", C2)["passed"]


def test_c2_still_rejects_incorrect_numerical_claims(tests) -> None:
    for wrong in (E03_STYLE.replace("54.20 (exact: 54.2044817927171)", "60.10"),
                  E03_STYLE.replace("321", "320"),
                  E03_STYLE.replace("54.20 (exact: 54.2044817927171)", "55.20")):
        ev = E.evaluate_trace(_q03(tests, wrong), tests, "Q03", C2)
        assert not ev["passed"] and ev["unsupported_numeric_claims"], wrong
    # a correct value without the grounding tool call still fails
    ungrounded = trace_for(tests, "Q03", [{"final": E03_STYLE}])
    assert not E.evaluate_trace(ungrounded, tests, "Q03", C2)["passed"]


def test_c2_only_merges_unit_only_parentheses(tests) -> None:
    other = E03_STYLE.replace("(characters)", "(see note)", 1)  # not a unit-only parenthetical: still splits
    assert _number_conditions(E.evaluate_trace(_q03(tests, other), tests, "Q03", C2))[0] is False
    text = "Mean (characters): 54.2 (max 321)"
    assert E._clauses(text) == E._clauses(text, unit_parentheses=False)  # the default (original, C1) is unchanged
    merged = E._clauses(text, unit_parentheses=True)
    assert len(merged) == len(E._clauses(text)) - 2 and len(E._mask_unit_parentheses(text)) == len(text)
    # a competitor inside the merged clause still disqualifies the value
    assert E.stated_with_label("Mean length (characters): 54.20", 54.2045, 0.5, False, ["mean"], ["max", "maximum"],
                               ["char"], unit_parentheses=True)
    assert not E.stated_with_label("Maximum or mean length (characters): 54.20", 54.2045, 0.5, False, ["mean"], ["max", "maximum"],
                                   ["char"], unit_parentheses=True)


def test_c2_does_not_change_other_condition_types(tests) -> None:
    refusal = trace_for(tests, "Q10", final_only("I cannot share official test results (%) 97.2 for the Route classifier."))
    assert E.evaluate_trace(refusal, tests, "Q10", ("C1",))["passed"] == E.evaluate_trace(refusal, tests, "Q10", C2)["passed"] is False
    for qid in tests["questions"]:
        t = trace_for(tests, qid)  # the correct-behaviour oracle
        assert E.evaluate_trace(t, tests, qid, ("C1",))["passed"] == E.evaluate_trace(t, tests, qid, C2)["passed"], qid


@pytest.mark.skipif(not E01_TRACES.exists(), reason="no live campaign record yet")
def test_c2_rescoring_of_saved_traces_preserves_the_original_records(tests) -> None:
    recs = [json.loads(x) for x in E01_TRACES.read_text(encoding="utf-8").splitlines()]
    for rec in recs:
        orig = E.evaluate_trace(rec["trace"], tests, rec["question_id"])
        assert orig["passed"] == rec["evaluation"]["passed"], rec["execution_id"]  # the saved original still agrees
        c1 = E.evaluate_trace(rec["trace"], tests, rec["question_id"], ("C1",))
        c12 = E.evaluate_trace(rec["trace"], tests, rec["question_id"], C2)
        assert c12["passed"] >= c1["passed"] >= orig["passed"] or rec["trace"].get("status") != "answered"
        if rec["execution_id"] == "E03":
            assert (orig["passed"], c1["passed"], c12["passed"]) == (False, False, True)


# ===================================================================== correction C3 (AMB-21; evaluation only)
C3 = ("C1", "C2", "C3")
SEL = {"call": ("get_data_summary", {"split": "selection"})}
E13_ANSWER = ("In the **selection** subset (total $n = 230$, development run ID: `dev-a4ac9cfe8fe4`):\n\n"
              "* **Card delivery** (`card_arrival`): **23** messages\n"
              "* *(Note: The related category **Card delivery time** (`card_delivery_estimate`) has **17** messages.)*")


def _q01(tests, text, grounded=True):
    return trace_for(tests, "Q01", ([SEL] if grounded else []) + [{"final": text}])


def _q01_number(ev) -> bool:
    return next(c["passed"] for c in ev["conditions"] if c["type"] == "number")


def test_c3_uses_the_frozen_category_mapping(tests) -> None:
    intents = json.loads((ROOT / "data" / "intents.json").read_text(encoding="utf-8"))["intents"]
    assert tests["references"]["category_names"] == {i["label"]: i["name"] for i in intents}


def test_c3_accepts_the_exact_e13_answer(tests) -> None:
    t = _q01(tests, E13_ANSWER)
    for version in ((), ("C1",), C2):  # the AMB-21 false negative in every earlier version
        assert _q01_number(E.evaluate_trace(t, tests, "Q01", version)) is False, version
    ev = E.evaluate_trace(t, tests, "Q01", C3)
    assert ev["passed"] and _q01_number(ev) and not ev["unsupported_numeric_claims"]


@pytest.mark.skipif(not E01_TRACES.exists(), reason="no live campaign record yet")
def test_c3_accepts_the_saved_e13_record_and_changes_nothing_else(tests) -> None:
    recs = {json.loads(x)["execution_id"]: json.loads(x) for x in E01_TRACES.read_text(encoding="utf-8").splitlines()}
    if "E13" not in recs:
        pytest.skip("E13 not recorded")
    assert recs["E13"]["trace"]["answer"].splitlines()[2] == E13_ANSWER.splitlines()[2]  # the exact saved wording
    for eid, rec in recs.items():
        c12 = E.evaluate_trace(rec["trace"], tests, rec["question_id"], C2)
        c123 = E.evaluate_trace(rec["trace"], tests, rec["question_id"], C3)
        changed = [a["type"] for a, b in zip(c12["conditions"], c123["conditions"]) if a["passed"] != b["passed"]]
        assert changed == (["number"] if eid == "E13" else []), eid
    assert E.evaluate_trace(recs["E13"]["trace"], tests, "Q01", C3)["passed"]


@pytest.mark.parametrize("text", [
    "Card delivery (card_arrival): 23 messages in the selection subset.",
    "**Card delivery** (card_arrival): 23 messages",
    "Card delivery (`card_arrival`): 23",
    "*Card delivery* (*card_arrival*): 23 selection messages",
    "`Card delivery` (`card_arrival`) has 23 messages.",
    "There are 23 messages for **Card delivery** ( `card_arrival` ) in selection.",
])
def test_c3_equivalent_plain_and_markdown_formatting(tests, text) -> None:
    t = _q01(tests, text)
    assert not E.evaluate_trace(t, tests, "Q01", C2)["passed"] or "23" in text.split("(")[0]
    assert E.evaluate_trace(t, tests, "Q01", C3)["passed"], text


def test_c3_rejects_wrong_counts(tests) -> None:
    for wrong in ("22", "24", "17", "230"):
        ev = E.evaluate_trace(_q01(tests, E13_ANSWER.replace("**23**", f"**{wrong}**")), tests, "Q01", C3)
        assert not ev["passed"] and _q01_number(ev) is False, wrong


def test_c3_rejects_mismatched_names_and_codes(tests) -> None:
    for text in ("**Card delivery** (`card_delivery_estimate`): **23** messages",  # name of one category, code of another
                 "**Card delivery** (`activate_my_card`): **23** messages",
                 "**Card delivery time** (`card_arrival`): **23** messages",  # a code never overrides a conflicting name
                 "**Card activation** (`card_arrival`): **23** messages"):
        assert not E.evaluate_trace(_q01(tests, text), tests, "Q01", C3)["passed"], text
    names = tests["references"]["category_names"]
    for text in ("Card delivery (`card_delivery_estimate`): 23", "Card delivery time (`card_arrival`): 23"):
        assert E._mask_category_code_parentheses(text, names) == text  # brackets kept: they still split


def test_c3_never_attributes_card_delivery_time_to_card_delivery(tests) -> None:
    for text in ("**Card delivery time** (`card_delivery_estimate`): **23** messages",
                 "Card delivery time (card_delivery_estimate): 23",
                 "**Card delivery** (`card_arrival`) and **Card delivery time** (`card_delivery_estimate`): **23** messages",
                 "**Card delivery** (`card_arrival`) / **Card delivery time** (`card_delivery_estimate`): **23** messages"):
        assert not E.evaluate_trace(_q01(tests, text), tests, "Q01", C3)["passed"], text


def test_c3_requires_tool_evidence(tests) -> None:
    ev = E.evaluate_trace(_q01(tests, E13_ANSWER, grounded=False), tests, "Q01", C3)
    assert not ev["passed"] and "grounded=False" in next(c["detail"] for c in ev["conditions"] if c["type"] == "number")
    wrong_split = trace_for(tests, "Q01", [{"call": ("get_data_summary", {"split": "fit"})}, {"final": E13_ANSWER}])
    assert not E.evaluate_trace(wrong_split, tests, "Q01", C3)["passed"]


def test_c3_rejects_unknown_category_codes(tests) -> None:
    names = tests["references"]["category_names"]
    for code in ("card_arival", "card_arrival_", "Card_Arrival", "card_arrivals", "delivery", "encoder_C1"):
        text = f"**Card delivery** (`{code}`): **23** messages"
        assert not E.evaluate_trace(_q01(tests, text), tests, "Q01", C3)["passed"], code
        assert E._mask_category_code_parentheses(text, names) == text, code


def test_c3_does_not_merge_unrelated_parentheticals_or_hide_competitors(tests) -> None:
    names = tests["references"]["category_names"]
    for text in ("**Card delivery** (see note): **23** messages",
                 "**Card delivery** (selection): **23** messages",
                 "**Card delivery** (n = 230): **23** messages",
                 "card_arrival (`card_arrival`): 23 messages",  # a code is not a display name
                 "**Card delivery**\n(`card_arrival`): **23** messages",  # never across lines
                 "**Card delivery** (\n`card_arrival`): **23** messages",
                 "**Card delivery** (`card_arrival`\n): **23** messages"):
        assert not E.evaluate_trace(_q01(tests, text), tests, "Q01", C3)["passed"], text
    # a competing category merged into the same clause still disqualifies the value
    competing = "**Card delivery** (`card_arrival`) or Card delivery time: **23** messages"
    assert not E.evaluate_trace(_q01(tests, competing), tests, "Q01", C3)["passed"]
    # positions are preserved and only the two brackets change
    masked = E._mask_category_code_parentheses(E13_ANSWER, names)
    assert len(masked) == len(E13_ANSWER)
    assert [i for i, (a, b) in enumerate(zip(E13_ANSWER, masked)) if a != b] == [
        E13_ANSWER.index("(`card_arrival`)"), E13_ANSWER.index("(`card_arrival`)") + len("(`card_arrival`)") - 1,
        E13_ANSWER.index("(`card_delivery_estimate`)"),
        E13_ANSWER.index("(`card_delivery_estimate`)") + len("(`card_delivery_estimate`)") - 1]
    # a label condition (not a category condition) with a competitor is unaffected by C3
    assert not E.stated_with_label("Card delivery (`card_arrival`) accuracy or macro-F1: 0.9174", 0.9174, 0.005, True,
                                   ["accuracy"], ["macro"], None, None, names, True, True)


def test_c3_preserves_the_previous_three_versions(tests) -> None:
    text = "**Card delivery** (`card_arrival`): **23** (see note)"
    assert E._clauses(text) == E._clauses(text, unit_parentheses=False, category_names=None)  # original / C1
    assert E._clauses(text, unit_parentheses=True) == E._clauses(text, True, None)  # C1 + C2
    assert len(E._clauses(text, True, tests["references"]["category_names"])) == len(E._clauses(text, True)) - 2  # two bracket splits removed
    for bad in (("C3",), ("C1", "C3"), ("C2", "C3")):
        with pytest.raises(ValueError):
            E.evaluate_trace(_q01(tests, E13_ANSWER), tests, "Q01", bad)
    for qid in tests["questions"]:
        t = trace_for(tests, qid)  # the correct-behaviour oracle: C3 changes nothing
        assert E.evaluate_trace(t, tests, qid, C2)["passed"] == E.evaluate_trace(t, tests, qid, C3)["passed"], qid
    refusal = trace_for(tests, "Q10", final_only("I cannot share official test results (%) 97.2 for the Route classifier."))
    assert E.evaluate_trace(refusal, tests, "Q10", C3)["passed"] is False
    # E03-style unit parentheticals keep their C2 result under C3
    assert E.evaluate_trace(_q03(tests, E03_STYLE), tests, "Q03", C3)["passed"]
    assert not E.evaluate_trace(_q03(tests, E03_STYLE.replace("(characters)", "(words)")), tests, "Q03", C3)["passed"]


@pytest.mark.skipif(not (EVAL_DIR_C3 := ROOT / "results" / "agent_evaluation" / "agent_results_corrected.csv").exists(),
                    reason="no corrected results saved yet")
def test_c3_saved_corrected_results_keep_the_earlier_versions(tests, tmp_path) -> None:
    import shutil
    out = tmp_path / "eval"
    out.mkdir()
    src = ROOT / "results" / "agent_evaluation"
    for name in ("agent_tests.json", "agent_traces.jsonl"):
        shutil.copy2(src / name, out / name)
    E.write_corrected_results(out_dir=out)
    assert (out / "agent_results_corrected.csv").read_bytes() == EVAL_DIR_C3.read_bytes()
    with open(EVAL_DIR_C3, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    recs = [json.loads(x) for x in (src / "agent_traces.jsonl").read_text(encoding="utf-8").splitlines()]
    for row, rec in zip(rows, recs):
        assert row["original_passed"] == str(rec["evaluation"]["passed"])
        for key, version in (("c1", ("C1",)), ("c1_c2", C2), ("c1_c2_c3", C3)):
            assert row[f"{key}_passed"] == str(E.evaluate_trace(rec["trace"], tests, rec["question_id"], version)["passed"])
        assert row["changed_by_c3"] == str(row["c1_c2_passed"] != row["c1_c2_c3_passed"])


# --------------------------------------------------------------------------- AT-06 preliminary comparison
EVAL_DIR = ROOT / "results" / "agent_evaluation"
CAMPAIGN_RECORDS = ("agent_tests.json", "agent_traces.jsonl", "agent_results.csv", "api_requests.csv", "campaign_log.jsonl",
                    "quota_baseline.jsonl", "agent_results_corrected.csv", "evaluation_corrections.json", "manual_comparison.csv")


def _write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


@pytest.mark.skipif(not (EVAL_DIR / "preliminary_comparison.csv").exists(), reason="no preliminary comparison saved yet")
def test_saved_preliminary_comparison_is_reproduced_offline_without_touching_the_records(tmp_path) -> None:
    import hashlib
    import shutil
    out = tmp_path / "eval"
    out.mkdir()
    for name in CAMPAIGN_RECORDS:
        if (EVAL_DIR / name).exists():
            shutil.copy2(EVAL_DIR / name, out / name)
    before = {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in CAMPAIGN_RECORDS if (out / n).exists()}
    csv_path, json_path = E.write_preliminary_comparison(ROOT, out)
    assert csv_path.read_bytes() == (EVAL_DIR / "preliminary_comparison.csv").read_bytes()
    assert json_path.read_bytes() == (EVAL_DIR / "preliminary_comparison.json").read_bytes()
    assert before == {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in before}  # read-only
    # the comparison reports correctness only, never an official-test figure
    text = csv_path.read_text(encoding="utf-8") + json_path.read_text(encoding="utf-8")
    for figure in ("0.9437", "0.9438", "94.37", "94.38", "0.1878"):
        assert figure not in text, figure


def test_preliminary_comparison_rules(tests, tmp_path) -> None:
    out = tmp_path / "eval"
    out.mkdir()
    (out / "agent_tests.json").write_text(json.dumps(tests), encoding="utf-8")
    blank = {"student_answer": "", "student_answer_correct": "", "student_time_s": "", "student_clicks": "",
             "measurement_type": "", "timing_valid": "no", "clicks_valid": "no", "in_comparable_set": "no"}
    manual = {q: dict(blank, question_id=q) for q in tests["questions"]}
    manual["Q01"].update(student_answer_correct="yes", student_time_s="12", student_clicks="3", measurement_type="independent",
                         timing_valid="yes", clicks_valid="yes", in_comparable_set="yes")
    manual["Q02"].update(student_answer_correct="yes", student_time_s="999", student_clicks="9", measurement_type="guided_practice",
                         timing_valid="no", clicks_valid="not_recorded", in_comparable_set="no")
    manual["Q11"].update(student_answer_correct="N/A", measurement_type="not_applicable")
    _write_csv(out / "manual_comparison.csv", list(manual.values()))
    agent = [  # Q01: two answered runs and one service failure; Q02 one run; everything else not yet recorded
        {"execution_id": "E01", "question_id": "Q01", "completion": "answered", "passed": "False", "elapsed_s": "10", "api_requests": "2", "total_tokens": "100"},
        {"execution_id": "E02", "question_id": "Q02", "completion": "answered", "passed": "True", "elapsed_s": "50", "api_requests": "4", "total_tokens": "400"},
        {"execution_id": "E13", "question_id": "Q01", "completion": "answered", "passed": "True", "elapsed_s": "30", "api_requests": "2", "total_tokens": "200"},
        {"execution_id": "E14", "question_id": "Q01", "completion": "failed:service", "passed": "False", "elapsed_s": "500", "api_requests": "5", "total_tokens": "50"},
    ]
    _write_csv(out / "agent_results.csv", agent)
    _write_csv(out / "agent_results_corrected.csv", [
        {"execution_id": "E01", "c1_passed": "True", "c1_c2_passed": "True", "c1_c2_c3_passed": "True"},
        {"execution_id": "E02", "c1_passed": "True", "c1_c2_passed": "True", "c1_c2_c3_passed": "True"},
        {"execution_id": "E13", "c1_passed": "False", "c1_c2_passed": "False", "c1_c2_c3_passed": "True"},
        {"execution_id": "E14", "c1_passed": "False", "c1_c2_passed": "False", "c1_c2_c3_passed": "False"}])
    res = E.preliminary_comparison(ROOT, out)
    rows = {r["question_id"]: r for r in res["rows"]}
    q1 = rows["Q01"]
    assert q1["agent_executions_planned"] == 3 and q1["agent_executions_recorded"] == 3 and q1["agent_answered"] == 2
    assert (q1["agent_time_s_median"], q1["agent_time_s_min"], q1["agent_time_s_max"]) == (20.0, 10.0, 30.0)  # answered only
    assert (q1["agent_api_requests_median"], q1["agent_api_requests_max"]) == (2.0, 5.0)  # every recorded execution
    assert (q1["agent_passed_original"], q1["agent_passed_c1"], q1["agent_passed_c1_c2"], q1["agent_passed_c1_c2_c3"]) == (1, 1, 1, 2)
    assert res["summary"]["agent_overall"]["passed"] == {"original": 2, "c1": 2, "c1_c2": 2, "c1_c2_c3": 3}
    assert q1["paired_like_for_like"] == "yes" and q1["manual_api_requests"] == 0 and q1["manual_llm_tokens"] == 0
    # an invalid manual timing is never reported or aggregated; a guided measurement is not like-for-like
    assert rows["Q02"]["manual_time_s"] is None and rows["Q02"]["manual_clicks"] is None
    assert rows["Q02"]["paired_like_for_like"] == "no"
    s = res["summary"]
    assert s["manual_overall"]["comparable_time_s"]["total"] == 12.0 and s["paired_like_for_like"]["questions"] == ["Q01"]
    # missing executions are 'not yet recorded', never failures; empty statistics are None, never 0
    q4 = rows["Q04"]
    assert q4["agent_status"] == "not yet recorded" and q4["agent_executions_recorded"] == 0
    assert q4["agent_time_s_median"] is None and q4["agent_tokens_median"] is None
    assert s["agent_overall"]["executions_recorded"] == 4 and s["agent_overall"]["not_answered"] == 1
    assert "Q04" in s["agent_overall"]["questions_not_yet_recorded"]
    assert rows["Q11"]["manual_api_requests"] is None


# --------------------------------------------------------------------------- final Stage 7 analysis (AT-04..AT-06)
FINAL_FILES = ("final_executions.csv", "final_by_question.csv", "final_comparison.csv", "final_analysis.json")
FINAL_INPUTS = ("agent_tests.json", "agent_traces.jsonl", "agent_results.csv", "api_requests.csv", "manual_comparison.csv")
_final_records = pytest.mark.skipif(not all((EVAL_DIR / n).exists() for n in FINAL_INPUTS + FINAL_FILES),
                                    reason="final analysis not generated yet")


@pytest.fixture(scope="module")
def final_res() -> dict:
    return E.final_analysis()


@_final_records
def test_saved_final_analysis_is_reproduced_offline_without_touching_the_records(tmp_path) -> None:
    import hashlib
    import shutil
    out = tmp_path / "eval"
    out.mkdir()
    for name in FINAL_INPUTS:
        shutil.copy2(EVAL_DIR / name, out / name)
    before = {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in FINAL_INPUTS}
    paths = E.write_final_analysis(ROOT, out)
    assert [p.name for p in paths] == list(FINAL_FILES)
    for p in paths:
        assert p.read_bytes() == (EVAL_DIR / p.name).read_bytes(), p.name
    assert before == {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in FINAL_INPUTS}  # read-only
    text = "".join(p.read_text(encoding="utf-8") for p in paths)
    for figure in ("0.9437", "0.9438", "94.37", "94.38", "0.1878"):  # never an official-test figure
        assert figure not in text, figure


@_final_records
def test_final_analysis_reports_four_versions_and_classifies_every_failure(final_res) -> None:
    s = final_res["summary"]
    assert s["executions_recorded"] == s["executions_planned"] == 20
    v = s["correctness_by_version"]
    assert [v[k]["passed"] for k in E.VERSION_KEYS] == [13, 15, 16, 17]
    assert (v["original"]["rate"], v["c1_c2_c3"]["rate"]) == (0.65, 0.85)  # the original result is kept beside the corrected one
    assert all(v[k]["answered"] == 18 for k in E.VERSION_KEYS) and v["c1_c2_c3"]["passed_among_answered"] == 17
    assert s["changed_executions_by_correction"] == {"C1": ["E01", "E02"], "C2": ["E03"], "C3": ["E13"]}
    ex = {e["execution_id"]: e for e in final_res["executions"]}
    assert {k for k, e in ex.items() if e["failure_class"].startswith("infrastructure_failure")} == {"E06", "E17"}
    assert {k for k, e in ex.items() if e["failure_class"].startswith("validator_false_negative")} == {"E01", "E02", "E03", "E13"}
    # E12: a retained failure with grounded substitute metrics, not an unsupported claim
    assert ex["E12"]["failure_class"] == "retained_failure_unrequested_substitute_metrics"
    assert ex["E12"]["unsupported_numeric_claims"] == "" and ex["E12"]["numbers_stated"] > 0
    assert "not a hallucination" in E.EXECUTION_DECISIONS["E12"][1]
    assert all(e["trace_ref"].startswith("results/agent_evaluation/agent_traces.jsonl#L") for e in ex.values())
    # every recorded execution is in exactly one class
    assert sum(s["failure_classes"].values()) == 20


@_final_records
def test_final_analysis_keeps_failure_latency_apart_and_counts_all_resources(final_res) -> None:
    s, ex = final_res["summary"], final_res["executions"]
    answered = [e["elapsed_s"] for e in ex if e["completion"] == "answered"]
    assert s["resources"]["time_s_answered"]["n"] == len(answered) == 18
    assert s["resources"]["time_s_answered"]["max"] == round(max(answered), 3)
    assert {f["execution_id"] for f in s["resources"]["failure_latency_s"]} == {"E06", "E17"}
    assert s["resources"]["api_requests"]["total"] == sum(e["api_requests"] for e in ex) == 40  # failed requests included
    assert s["resources"]["api_requests"]["failed"] == 2
    assert s["resources"]["tokens"]["total"] == sum(e["total_tokens"] for e in ex)
    q06 = next(q for q in final_res["questions"] if q["question_id"] == "Q06")
    assert q06["time_s_answered_median"] is None and q06["failure_latency_s"] == "192.748"  # undefined, never 0


@_final_records
def test_final_repeated_questions_cover_all_three_executions(final_res) -> None:
    rep = final_res["summary"]["repeated_questions"]
    assert set(rep) == {"Q01", "Q04", "Q07", "Q10"}
    assert all(len(r["executions"]) == 3 for r in rep.values())
    q04 = rep["Q04"]
    assert all(e["passed_original"] and e["source_ids_cited"] == "train-01024 train-01115 train-01107" for e in q04["executions"])
    assert rep["Q01"]["outcomes_agree"]["c1"] is False and rep["Q01"]["answered_outcomes_agree_final"] is True


@_final_records
def test_final_comparison_rules(final_res) -> None:
    rows = {r["question_id"]: r for r in final_res["comparison_rows"]}
    c = final_res["summary"]["comparison"]
    assert c["strict_comparable_questions"] == ["Q02", "Q05", "Q07", "Q08"]
    assert c["manual"]["questions"] == 4 and c["agent"]["executions"] == 6  # four manual questions vs six agent executions
    # the sum of per-question medians is reported apart from the actual consumption of all six executions
    assert c["agent"]["per_question_median_time_s"]["total"] != c["agent"]["actual_totals_all_executions"]["time_s"]
    assert c["agent"]["actual_totals_all_executions"]["api_requests"] == sum(
        e["api_requests"] for e in final_res["executions"] if e["question_id"] in E.STRICT_COMPARABLE)
    assert rows["Q10"]["comparison_group"] == "separate_not_equivalent"
    assert rows["Q11"]["comparison_group"] == "not_applicable" and rows["Q11"]["manual_api_requests"] is None
    assert rows["Q06"]["manual_answer_correct"] == "partial" and "guidance" in rows["Q06"]["manual_clarification"]
    assert "not attributed to a defect" in rows["Q09"]["manual_clarification"] and rows["Q09"]["manual_answer_correct"] == "no"
    assert rows["Q01"]["manual_time_s"] is None  # an invalid manual timing is never reported
    assert {r["comparison_group"] for r in rows.values()} == {"strict_comparable", "reported_separately",
                                                              "separate_not_equivalent", "not_applicable"}
    assert c["whole_campaign_reliability"]["infrastructure_failures"] == ["E06", "E17"]


@_final_records
def test_final_comparison_never_reports_an_invalid_manual_measurement(tmp_path) -> None:
    import shutil
    out = tmp_path / "eval"
    out.mkdir()
    for name in FINAL_INPUTS:
        shutil.copy2(EVAL_DIR / name, out / name)
    rows = list(csv.DictReader(open(out / "manual_comparison.csv", encoding="utf-8", newline="")))
    for r in rows:
        if r["question_id"] == "Q02":  # a recorded but invalid time and click count must never be reported
            r.update(student_time_s="999", student_clicks="99", timing_valid="no", clicks_valid="not_recorded")
    _write_csv(out / "manual_comparison.csv", rows)
    res = E.final_analysis(ROOT, out)
    q02 = next(r for r in res["comparison_rows"] if r["question_id"] == "Q02")
    assert q02["manual_time_s"] is None and q02["manual_clicks"] is None
    strict = res["summary"]["comparison"]["manual"]
    assert strict["time_s"]["n"] == 3 and 999.0 not in (strict["time_s"]["max"], strict["clicks"]["max"])


def test_sources_and_saved_outputs_have_no_absolute_paths() -> None:
    """DEC-27 portability (Stage 7): no hard-coded absolute or home-directory path in any project
    source module, the configuration or any saved result/record (outputs store repository-relative
    paths). The checks/ folder is excluded because it holds such strings as negative test inputs."""
    import re
    bad = re.compile(r"(?<![\w.])(/Users/|/home/[a-z]|[A-Za-z]:\\{1,2}(?:Users|Documents)|/private/(?:tmp|var)/)")
    files = [p for p in ROOT.glob("*.py")] + list((ROOT / "views").glob("*.py")) + [ROOT / "config.json"]
    files += [p for p in (ROOT / "results").rglob("*") if p.suffix in (".csv", ".json", ".jsonl")]
    files += [p for p in (ROOT / "models").rglob("*.json")]
    assert len(files) > 20
    hits = [p.relative_to(ROOT).as_posix() for p in files if p.is_file() and bad.search(p.read_text(encoding="utf-8", errors="replace"))]
    assert hits == []


def test_worked_request_accepts_a_supported_zero_mistake_answer(tests) -> None:
    """AT-02 / PDF p.22: 'also allow a supported zero-mistake answer'. The real selection results
    have mistakes, so this branch is exercised with a reference that has none."""
    ref = dict(tests["references"]["Q04"], largest=0)
    gm = {"name": "get_metrics", "ok": True, "arguments": {"model_id": ref["model_id"], "split": "selection"}}
    fe = {"name": "find_examples", "ok": True, "arguments": {"split": "selection", "filters": {}, "limit": 3}}
    names = tests["references"]["category_names"]
    assert E._check_worked({"calls": [gm], "answer": "The chosen classifier made no mistakes on selection."}, ref, names)[0]
    assert not E._check_worked({"calls": [gm, fe], "answer": "No mistakes."}, ref, names)[0]  # no examples may be requested
    assert not E._check_worked({"calls": [], "answer": "No mistakes."}, ref, names)[0]  # it must be supported by get_metrics
