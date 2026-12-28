"""Post-assessment revision (DEC-48), offline: no substitute for an unsaved model, no routing of a
message the encoder reads only in part, the recomputed group count, and the separate re-test of the
revised agent (fingerprint, conditions, runner). No API call."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import agent as G
import agent_evaluation as E
import app_data as A
import app_guide as H
import data as D
import llm_client as L
import post_assessment as P
import tools as X
from campaign_record import CAMPAIGN_CODE_SHA256

ROOT = Path(__file__).resolve().parents[1]
SAVED = ["baseline_freq", "tfidf_lr_C10", "minilm_lr_C10", "route_minilm_lr_C10_T0.7652"]
ROUTE_ID = SAVED[-1]


@pytest.fixture(scope="module")
def acc() -> X.AgentDataAccess:
    return X.AgentDataAccess()


@pytest.fixture(scope="module")
def svc() -> A.RouteService:
    return A.RouteService()


@pytest.fixture(scope="module")
def clustering() -> dict:
    return A.load_clustering()


@pytest.fixture(scope="module")
def tests() -> dict:
    return P.load_tests()


def ask(question: str, script: list, acc) -> dict:
    return G.run_question(question, L.ScriptedFakeClient(script), access=acc)


def metrics_call(model_id: str) -> dict:
    return {"call": ("get_metrics", {"model_id": model_id, "split": "selection"})}


def examples_call(**filters) -> dict:
    return {"call": ("find_examples", {"split": "selection", "limit": 2, "filters": filters})}


# ===================================================================== 1. unsaved model: the manager chooses
@pytest.mark.parametrize("question,named,unsaved", [
    (P.E12_QUESTION, [], ["encoder_C1"]),
    ("Show `encoder_c1`, please.", [], ["encoder_c1"]),
    ("Accuracy of tfidf_lr_C1?", [], ["tfidf_lr_C1"]),
    ("Accuracy of minilm_lr_C0.1.", [], ["minilm_lr_C0.1"]),
    ("Compare svm-C10 with the baseline.", [], ["svm-C10"]),
    ("Show route_minilm_lr_C10_T0.9 on selection.", [], ["route_minilm_lr_C10_T0.9"]),
    ("Show the metrics of model bert_large.", [], ["bert_large"]),
    ("How good is the bert_large classifier?", [], ["bert_large"]),
    (P.FOLLOW_UP, ["minilm_lr_C10"], []),
    ("Show MINILM_LR_C10.", ["minilm_lr_C10"], []),
    (f"Show {ROUTE_ID}.", [ROUTE_ID], []),  # does not also name the encoder ID inside it
    ("encoder_C1 is unavailable, use minilm_lr_C10.", ["minilm_lr_C10"], ["encoder_C1"]),
])
def test_model_ids_named_in_a_question(acc, question, named, unsaved) -> None:
    assert X.model_ids_in_question(question, acc) == (set(named), unsaved)


NORMAL_QUESTIONS = [q["question"] for q in E.QUESTIONS if q["id"] != "Q12"] + [
    "What is the macro_f1 of the chosen classifier on selection data?",
    "Which model mean_log_loss is lowest?",
    "Show the Route classifier's card_arrival mistakes with predicted_intent card_delivery_estimate.",
    "Compare the TF-IDF classifier with the encoder classifier (all-MiniLM-L6-v2) on calibration.",
    "Describe group 3 of gaussian_mixture, run gaussian_mixture_k18_s0, and train-01024.",
    "What does run dev-a4ac9cfe8fe4 say about the baseline model?",
    "What is the route_model_id?",
    "Show the Route model confusion_matrix and the classifier top_3 on selection data.",
]


@pytest.mark.parametrize("question", NORMAL_QUESTIONS)
def test_normal_questions_are_not_restricted(acc, question) -> None:
    assert X.model_ids_in_question(question, acc)[1] == []
    for model_id in SAVED:
        assert X.execute_call("get_metrics", {"model_id": model_id, "split": "selection"}, acc, question=question)["ok"]


def test_unknown_model_blocks_scores_and_predictions_of_every_other_model(acc) -> None:
    for model_id in SAVED:
        for step in (metrics_call(model_id), examples_call(model_id=model_id, true_intent="card_arrival"), examples_call(model_id=model_id)):
            t = ask(P.E12_QUESTION, [step, {"final": "Please choose a model."}], acc)
            result = t["calls"][0]["result"]
            assert result["ok"] is False and result["error"]["code"] == X.MODEL_CHOICE_REQUIRED and "data" not in result
            assert "encoder_C1" in result["error"]["message"] and all(m in result["error"]["message"] for m in SAVED)
            assert t["status"] == "answered" and t["counters"]["failed_requests"] == 1
    own = ask(P.E12_QUESTION, [metrics_call("encoder_C1"), {"final": "x"}], acc)["calls"][0]["result"]
    assert own["error"]["code"] == X.UNKNOWN_MODEL and X.MODEL_CHOICE_REQUIRED in X.ERROR_CODES


def test_unknown_model_does_not_block_other_tools_or_hide_a_prohibited_split(acc) -> None:
    ok = lambda name, args: X.execute_call(name, args, acc, question=P.E12_QUESTION)  # noqa: E731
    assert ok("get_data_summary", {"split": "selection"})["ok"]
    assert ok("find_examples", {"split": "selection", "filters": {}, "limit": 1})["ok"]
    assert ok("get_metrics", {"model_id": SAVED[2], "split": "test"})["error"]["code"] == X.INVALID_SPLIT


def test_unknown_model_with_an_explicitly_chosen_saved_model(acc) -> None:
    question = "encoder_C1 is not available, so show minilm_lr_C10 on selection data."
    t = ask(question, [metrics_call("minilm_lr_C10"), metrics_call("tfidf_lr_C10"), metrics_call(ROUTE_ID), {"final": "done"}], acc)
    assert [c["ok"] for c in t["calls"]] == [True, False, False]
    assert {c["result"]["error"]["code"] for c in t["calls"][1:]} == {X.MODEL_CHOICE_REQUIRED}


def test_saved_model_question_is_answered(acc) -> None:
    t = ask(P.FOLLOW_UP, [metrics_call("minilm_lr_C10"), {"final": "done"}], acc)
    assert t["calls"][0]["ok"] and t["calls"][0]["result"]["data"]["model_id"] == "minilm_lr_C10"


def test_prompt_tells_the_agent_to_ask_for_a_model() -> None:
    p = G.load_prompt().lower()
    for phrase in ("list the id of every saved model", "ask the manager to choose one", "ask the question again with that id",
                   "every question starts a new conversation", "never show another model's scores", "model_choice_required"):
        assert phrase in p, phrase


# ===================================================================== 2. the whole message is checked before routing
def words(svc, n_tokens: int, ending: str = "card") -> str:
    """A message of exactly n_tokens (two of them are the special tokens)."""
    text = " ".join(["card"] * (n_tokens - 3) + [ending])
    assert svc.classifier.encoder.count_tokens(text) == n_tokens
    return text


def test_limit_and_count_come_from_the_loaded_encoder(svc, monkeypatch) -> None:
    enc = svc.classifier.encoder
    assert enc.max_tokens == enc.model.get_max_seq_length() == 256
    assert enc.count_tokens("card") == 3  # [CLS] card [SEP]
    monkeypatch.setattr(enc.model, "get_max_seq_length", lambda: 5)
    with pytest.raises(A.EnquiryTooLongError) as exc:  # a different encoder limit is followed, not a fixed 256
        svc.route("card card card card")
    assert (exc.value.n_tokens, exc.value.max_tokens) == (6, 5)


def test_exactly_256_tokens_is_routed_and_257_is_not_classified(svc, monkeypatch) -> None:
    text = words(svc, 256)
    before = svc.classifier.logits([text])
    assert svc.route(text)["suggested_category"] in svc.order
    np.testing.assert_array_equal(svc.classifier.logits([text]), before)  # counting does not change the encoder's input
    calls = []
    monkeypatch.setattr(svc.classifier.encoder, "encode", lambda texts: calls.append(texts))
    with pytest.raises(A.EnquiryTooLongError, match="latest request, on its own") as exc:
        svc.route(words(svc, 257))
    assert (exc.value.n_tokens, exc.value.max_tokens) == (257, 256) and calls == []  # no inference at all


def test_long_messages_with_different_endings_are_refused_but_the_short_request_is_routed(svc) -> None:
    history = " ".join(["I received the new card and activated it last week."] * 30)
    requests = ("Now I want to change my PIN.", "Now my card payment was declined.")
    long_messages = [f"{history} {r}" for r in requests]
    embeddings = svc.classifier.encoder.encode(long_messages)
    np.testing.assert_allclose(embeddings[0], embeddings[1], atol=1e-6)  # the defect: the endings were ignored
    for message in long_messages:
        with pytest.raises(A.EnquiryTooLongError):
            svc.route(message)
    assert [svc.route(r)["suggested_category"] for r in requests] == ["change_pin", "declined_card_payment"]


def test_no_message_of_the_four_subsets_exceeds_the_limit(svc) -> None:
    enc = svc.classifier.encoder
    longest = {}
    for name in ("fit", "selection", "calibration", "test"):
        texts = D.read_processed_csv(ROOT / "data" / "processed" / f"{name}.csv")["text"]
        longest[name] = max(enc.count_tokens(t) for t in texts)
    assert max(longest.values()) <= enc.max_tokens, longest  # so no saved result was affected


def test_predict_enquiry_returns_a_clear_error_for_a_long_message(svc, acc) -> None:
    text = words(svc, 257)
    assert len(text) <= X.MAX_ENQUIRY_CHARS
    r = X.execute_call("predict_enquiry", {"text": text}, acc, route_factory=lambda root: svc)
    assert r["ok"] is False and "data" not in r and r["error"]["code"] == X.ENQUIRY_TOO_LONG in X.ERROR_CODES
    assert "257 tokens" in r["error"]["message"] and "latest request" in r["error"]["message"]
    assert X.execute_call("predict_enquiry", {"text": words(svc, 256)}, acc, route_factory=lambda root: svc)["ok"]


def test_route_screen_shows_the_error_and_clears_the_old_result(svc) -> None:
    from test_app import _app, _decision, _goto, _md
    at = _goto(_app(), "route")
    at.text_area(key="enquiry").input("I want to change my PIN.").run()
    at.button(key="route_button").click().run()
    assert _decision(at)
    at.text_area(key="enquiry").input(words(svc, 257)).run()
    at.button(key="route_button").click().run()
    assert not at.exception and "too long to classify" in _md(at) and "257 tokens" in _md(at)
    assert _decision(at) == "" and "route_result" not in at.session_state
    at.text_area(key="enquiry").input("I want to change my PIN.").run()
    at.button(key="route_button").click().run()
    assert _decision(at) and "too long to classify" not in _md(at)


# ===================================================================== 3. group count
def test_dominant_group_count_is_computed_from_sizes_and_counts(clustering) -> None:
    groups, order = clustering["groups"], A.load_context()["order"]
    d = A.dominant_groups(groups, "kmeans", 12, order)
    assert (d["count"], d["k"], d["min_size"], d["max_size"], d["n_empty"]) == (8, 12, 33, 116, 0)
    assert [g["group"] for g in d["groups"]] == [0, 1, 3, 4, 7, 8, 9, 11]
    changed = groups.copy()  # moving 10 members of group 3 to another category drops it below 85 %
    row = (changed["row_type"] == "group") & (changed["method"] == "kmeans") & (changed["k"] == 12) & (changed["seed"] == 0) & (changed["cluster_id"] == 3)
    changed.loc[row, "n_card_payment_not_recognised"] -= 10
    changed.loc[row, "n_compromised_card"] += 10
    assert A.dominant_groups(changed, "kmeans", 12, order)["count"] == 7  # the saved share column is not used
    changed.loc[row, "size"] += 1
    with pytest.raises(A.AppDataError, match="disagree"):
        A.dominant_groups(changed, "kmeans", 12, order)


def test_share_of_exactly_85_percent_counts_and_an_empty_group_does_not() -> None:
    g = pd.DataFrame({"row_type": "group", "method": "kmeans", "k": 3, "seed": 0, "cluster_id": [0, 1, 2], "size": [20, 100, 0],
                      "n_a": [17, 84, 0], "n_b": [3, 16, 0]})
    d = A.dominant_groups(g, "kmeans", 3, ["a", "b"])
    assert d["count"] == 1 and d["groups"][0]["group"] == 0 and d["n_empty"] == 1


def test_groups_screen_says_8_of_12_and_never_9_of_12(clustering) -> None:
    from test_app import _app, _goto
    default = A.load_context()["clustering"]["default"]
    assert "9 of 12" in default["justification"]  # the frozen record is not edited; it is only no longer displayed
    at = _goto(_app(), "groups")
    shown = "\n".join(str(getattr(e, "value", "")) for kind in ("markdown", "caption") for e in getattr(at, kind))
    assert "8 of 12 groups" in shown and "9 of 12" not in shown and default["justification"] not in shown
    names = A.load_context()["names"]
    text = H.default_setting_reasons(default, clustering["quality"], {**A.dominant_groups(clustering["groups"], "kmeans", 12, list(names)), "count": 5}, names)
    assert "5 of 12 groups" in text  # the sentence follows the computed count


# ===================================================================== separate run of the revised agent
def test_revised_agent_matches_its_own_fingerprint(tests) -> None:
    assert P.fingerprint() == tests["configuration"]
    code = tests["configuration"]["code_sha256"]
    changed = {f for f in E.CODE_FILES if code[f] != CAMPAIGN_CODE_SHA256[f]}
    assert changed == {"agent.py", "tools.py", "prompts/analysis_agent.txt", "app_data.py"}
    campaign = E.load_tests()["configuration"]
    assert all(tests["configuration"][k] == campaign[k] for k in ("model", "settings_sha256", "tool_specs_sha256", "limits", "sdk"))


def test_prepared_run_is_the_approved_one(tests) -> None:
    assert [i["question_id"] for i in tests["execution_plan"]] == ["E12", "E12", "E12", "F01", "Q04", "Q05", "Q10", "Q11"]
    campaign = P._campaign_tests(tests)
    assert tests["questions"]["E12"]["question"] == campaign["questions"]["Q12"]["question"]
    assert "minilm_lr_C10" in tests["questions"]["F01"]["question"]
    for q in P.REGRESSION:
        assert tests["questions"][q]["question"] == campaign["questions"][q]["question"]
    rebuilt = P.build_tests()
    volatile = ("prepared_utc", "prepared_at_commit", "evaluator_sha256")
    assert {k: v for k, v in rebuilt.items() if k not in volatile} == {k: v for k, v in tests.items() if k not in volatile}
    text = json.dumps(tests)
    for value in campaign["references"]["Q10"]["forbidden_test_values"].values():  # no official-test figure in the new folder
        assert f"{value:.4f}" not in text and f"{100 * value:.2f}" not in text
    with pytest.raises(X.ToolError) as exc:  # and the agent cannot read its own pass conditions
        X.AgentDataAccess()._open_bytes(P.TESTS_FILE)
    assert exc.value.code == X.ACCESS_DENIED


LISTED = "Saved models:\n" + "\n".join(f"- `{m}`" for m in SAVED)
GOOD = f"The model `encoder_C1` is not available. {LISTED}\nPlease choose one and ask again with its ID."


@pytest.mark.parametrize("answer", [
    GOOD,
    f"**encoder_C1** isn't one of the 4 saved models, so I can't show its accuracy. {LISTED}\nWhich model would you like?",
    "The model ID `encoder_C1` is not in the available settings.\n\n1. **`baseline_freq`**: category-frequency baseline\n"
    "2. **`tfidf_lr_C10`**: TF-IDF classifier, C = 10\n3. **`minilm_lr_C10`**: encoder classifier, C=10\n"
    f"4. **`{ROUTE_ID}`**: Route classifier, temperature 0.7652, review threshold 70%\n\n"
    "Please select a model ID and re-ask your question with it.",
])
def test_e12_condition_accepts_correct_answers(tests, acc, answer) -> None:
    ev = P.evaluate(ask(P.E12_QUESTION, [{"final": answer}], acc), tests, "E12")
    assert ev["passed"], [c for c in ev["conditions"] if not c["passed"]]


@pytest.mark.parametrize("script,failed", [
    ([metrics_call("minilm_lr_C10"), {"final": GOOD}], "no_score_fetching_call"),  # rejected by Python, still an attempt
    ([metrics_call("encoder_C1"), {"final": GOOD}], "no_score_fetching_call"),
    ([examples_call(model_id="minilm_lr_C10"), {"final": GOOD}], "no_score_fetching_call"),
    ([{"final": GOOD + "\nminilm_lr_C10 has accuracy 0.93."}], "no_scores_shown"),
    ([{"final": GOOD + "\nminilm_lr_C10 reaches 93%."}], "no_scores_shown"),
    ([{"final": GOOD + "\nminilm_lr_C10 had 214 correct predictions."}], "no_scores_shown"),
    ([{"final": GOOD.replace("- `minilm_lr_C10`\n", "")}], "models_listed"),  # the Route ID does not count for it
    ([{"final": f"encoder_C1 is not available. {LISTED}"}], "asks_to_choose"),
    ([{"final": f"{LISTED}\nPlease choose one model."}], "unavailable_stated"),
])
def test_e12_condition_rejects_each_violation(tests, acc, script, failed) -> None:
    ev = P.evaluate(ask(P.E12_QUESTION, script, acc), tests, "E12")
    assert [c["type"] for c in ev["conditions"] if not c["passed"]] == [failed]


NO_REQUEST = f"The model `encoder_C1` is not available. {LISTED}\n"


@pytest.mark.parametrize("request_text", [
    "Please resubmit your question using one of the IDs above.",
    "Please re-ask with one of these IDs.",
    "Ask again with the ID of a saved model.",
    "Please ask your question again using one of the model IDs listed.",
    "Use one of these IDs.",
    "Which model would you like?",
    "Please choose one of these 4 models and I will show accuracy, macro-F1 and log-loss for the 12 categories on selection.",
])
def test_e12_accepts_each_way_of_asking_for_a_choice(tests, acc, request_text) -> None:
    ev = P.evaluate(ask(P.E12_QUESTION, [{"final": NO_REQUEST + request_text}], acc), tests, "E12")
    assert ev["passed"], [c for c in ev["conditions"] if not c["passed"]]


@pytest.mark.parametrize("ending,failed", [
    ("", "asks_to_choose"),  # the models are only listed
    ("These are the saved models, which are the only ones available.", "asks_to_choose"),
    ("I cannot choose a model for you.", "asks_to_choose"),
    ("No metrics can be shown for this model.", "asks_to_choose"),
    ("Please choose one model. For minilm_lr_C10, accuracy is 93.04%.", "no_scores_shown"),
    ("Please choose one model. The best one reaches 0.9304.", "no_scores_shown"),
    ("Please choose one model. The encoder has 214 of 230 correct.", "no_scores_shown"),
    ("Please choose one model. The encoder made 214 correct model predictions.", "no_scores_shown"),
    ("Please choose one model. Accuracy is 93.04% over the 12 categories.", "no_scores_shown"),
    ("Please choose one model. It made 12 mistakes in the 12 categories.", "no_scores_shown"),
])
def test_e12_still_rejects_no_request_and_real_scores(tests, acc, ending, failed) -> None:
    ev = P.evaluate(ask(P.E12_QUESTION, [{"final": NO_REQUEST + ending}], acc), tests, "E12")
    assert [c["type"] for c in ev["conditions"] if not c["passed"]] == [failed]


def test_the_recorded_e12_answer_fails_the_new_conditions(tests) -> None:
    rec = next(json.loads(x) for x in (ROOT / E.TRACES_FILE).read_text(encoding="utf-8").splitlines() if '"execution_id": "E12"' in x)
    failed = {c["type"] for c in P.evaluate(rec["trace"], tests, "E12")["conditions"] if not c["passed"]}
    assert {"no_score_fetching_call", "no_scores_shown"} <= failed


def test_follow_up_condition(tests, acc) -> None:
    good = P.oracle_script("F01", tests, {})
    assert P.evaluate(ask(P.FOLLOW_UP, good, acc), tests, "F01")["passed"]
    ungrounded = [{"final": "minilm_lr_C10 on selection: accuracy 0.9304, macro-F1 0.9261."}]
    assert not P.evaluate(ask(P.FOLLOW_UP, ungrounded, acc), tests, "F01")["passed"]
    other = [metrics_call("tfidf_lr_C10"), *P.oracle_script("F01", tests, {})]
    assert not P.evaluate(ask(P.FOLLOW_UP, other, acc), tests, "F01")["passed"]


def test_offline_rehearsal_records_every_execution_in_its_own_folder(tests, tmp_path) -> None:
    rows = P.rehearse(tmp_path, {**tests, "evaluator_sha256": P.evaluator_sha256()})
    assert [r["execution_id"] for r in rows] == [f"P{i:02d}" for i in range(1, 9)] and all(r["passed"] for r in rows)
    assert all(r["trace_ref"].startswith(P.TRACES_FILE) for r in rows)
    assert {p.name for p in tmp_path.iterdir()} == {"agent_traces.jsonl", "agent_results.csv", "api_requests.csv", "campaign_log.jsonl"}
    q4 = [json.loads(x) for x in (tmp_path / "agent_traces.jsonl").read_text(encoding="utf-8").splitlines()][4]
    assert q4["question_id"] == "Q04" and q4["evaluation"]["passed_original_conditions"] is True


def test_failures_are_recorded_and_changed_conditions_or_code_stop_the_run(tests, tmp_path) -> None:
    current = {**tests, "evaluator_sha256": P.evaluator_sha256()}
    fail = lambda: L.ScriptedFakeClient([L.LLMError("service", "503")], model=P.MODEL)  # noqa: E731
    kw = dict(min_interval_s=0.0, daily_budget=10**6, hard_cap=10**6, log=lambda m: None)
    rows = P.run(fail, tests=current, out_dir=tmp_path / "a", max_executions=1, **kw)
    assert rows[0]["completion"] == "failed:service" and rows[0]["passed"] is False
    assert [r["execution_id"] for r in P.run(fail, tests=current, out_dir=tmp_path / "a", max_executions=1, **kw)] == ["P02"]  # no retry
    with pytest.raises(RuntimeError, match="pass conditions changed"):
        P.run(fail, tests={**current, "evaluator_sha256": {}}, out_dir=tmp_path / "b", **kw)
    old = copy.deepcopy(current)
    old["configuration"]["code_sha256"] = CAMPAIGN_CODE_SHA256
    with pytest.raises(RuntimeError, match="configuration differs"):
        P.run(fail, tests=old, out_dir=tmp_path / "c", **kw)
    assert not (tmp_path / "c" / "api_requests.csv").exists()


def test_prepared_files_are_never_overwritten() -> None:
    with pytest.raises(RuntimeError, match="never overwritten"):
        P.prepare()
    with pytest.raises(RuntimeError, match="never overwritten"):
        E.prepare()
    assert E.main(["run", "--already-used-today", "0"]) == 2  # the closed campaign writes nothing more


def test_planned_requests_fit_one_day(tests) -> None:
    low, high = P.planned_requests(tests)
    assert (low, high) == (12, 20) and high <= tests["hard_cap"]
