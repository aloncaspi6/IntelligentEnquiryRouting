"""Assistant screen model selection and provider-failure messages (DEC-46), with NO API call.

The real ``create_client`` is replaced by a recorder that returns a scripted fake client, so
every check proves which model the screen asked for and that nothing is sent unless Ask is
pressed. The fingerprinted agent files are unchanged by this feature (checked below).
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

import agent as G
import agent_evaluation as E
import app_guide as H
import llm_client as L

ROOT = Path(__file__).resolve().parents[1]
FINAL = {"final": "There are 230 selection messages."}


def _page(monkeypatch, tmp_path, configured_model="gemini-3.6-flash", script=None, configured=True):
    from streamlit.testing.v1 import AppTest
    created: list[str] = []  # models passed to create_client, in order
    clients: list[L.ScriptedFakeClient] = []

    def fake_create(s=None):
        created.append(s.model)
        if s.model not in L.FREE_TIER_MODELS:  # same rule as the real create_client
            raise L.LLMError("config", "not a verified free-tier model")
        c = L.ScriptedFakeClient(list(script or [FINAL]), model=s.model)
        clients.append(c)
        return c

    monkeypatch.setattr(L, "load_llm_settings", lambda *a, **k: L.LLMSettings(
        "gemini", configured_model, "k-test" if configured else None, ".env" if configured else None))
    monkeypatch.setattr(L, "create_client", fake_create)
    monkeypatch.setattr(G, "APP_TRACE_FILE", str(tmp_path / "app_traces.jsonl"))
    at = AppTest.from_file(str(ROOT / "views" / "assistant.py"), default_timeout=120)
    at.run()
    return at, created, clients


def _md(at) -> str:
    return "\n".join(m.value for m in at.markdown)


def _requests(clients) -> int:
    return sum(len(c.requests) for c in clients)


def test_selector_offers_exactly_the_free_tier_models_and_starts_at_the_default(monkeypatch, tmp_path) -> None:
    at, created, _ = _page(monkeypatch, tmp_path)
    assert not at.exception
    sb = at.selectbox(key="agent_model_select")
    assert tuple(sb.options) == tuple(f"{m} (default)" if m == L.DEFAULT_GEMINI_MODEL else m for m in L.FREE_TIER_MODELS)
    assert set(L.FREE_TIER_MODELS) == {"gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"}
    assert L.DEFAULT_GEMINI_MODEL == "gemini-3.6-flash" and sb.value == "gemini-3.6-flash"
    assert created == [] and "lock" not in _md(at).lower()  # the locked display is gone; nothing created


def test_selector_starts_at_the_configured_llm_model(monkeypatch, tmp_path) -> None:
    at, _, _ = _page(monkeypatch, tmp_path, configured_model="gemini-3.5-flash-lite")
    assert at.selectbox(key="agent_model_select").value == "gemini-3.5-flash-lite"


def test_unapproved_configured_model_starts_at_the_default_with_a_visible_warning(monkeypatch, tmp_path) -> None:
    at, _, _ = _page(monkeypatch, tmp_path, configured_model="gemini-3.1-pro-preview")
    assert at.selectbox(key="agent_model_select").value == L.DEFAULT_GEMINI_MODEL
    assert "not an approved free-tier model" in _md(at) and "gemini-3.1-pro-preview" in _md(at)


def test_changing_the_model_sends_nothing_and_does_not_write_env(monkeypatch, tmp_path) -> None:
    env = ROOT / ".env"
    before = env.read_bytes() if env.exists() else None
    env_var = os.environ.get("LLM_MODEL")
    at, created, clients = _page(monkeypatch, tmp_path)
    for m in ("gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-3.6-flash"):
        at.selectbox(key="agent_model_select").set_value(m).run()
        assert not at.exception
    assert created == [] and _requests(clients) == 0  # no client, no request
    assert not (tmp_path / "app_traces.jsonl").exists() and "No question asked yet" in _md(at)
    assert (env.read_bytes() if env.exists() else None) == before and os.environ.get("LLM_MODEL") == env_var


def test_the_selected_model_is_the_one_used_for_the_next_question(monkeypatch, tmp_path) -> None:
    at, created, clients = _page(monkeypatch, tmp_path)
    at.selectbox(key="agent_model_select").set_value("gemini-3.5-flash-lite").run()
    at.text_area(key="agent_question").input("How many selection messages?").run()
    at.button(key="agent_ask").click().run()
    assert not at.exception
    assert created == ["gemini-3.5-flash-lite"] and _requests(clients) == 1
    trace = at.session_state["agent_trace"]
    assert trace["model"] == "gemini-3.5-flash-lite"
    saved = json.loads((tmp_path / "app_traces.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert saved["model"] == "gemini-3.5-flash-lite"
    assert "Answered by gemini-3.5-flash-lite" in _md(at)
    # switch again: the next question uses the new model; the shown answer keeps its own model
    at.selectbox(key="agent_model_select").set_value("gemini-3.8-flash").run()
    assert created == ["gemini-3.5-flash-lite"]  # switching did not run anything
    assert "Answered by gemini-3.5-flash-lite" in _md(at) and "your next question will use it" in _md(at)
    at.button(key="agent_ask").click().run()
    assert created == ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
    assert "Answered by gemini-3.8-flash" in _md(at)


def test_the_choice_persists_across_reruns_and_screen_changes(monkeypatch, tmp_path) -> None:
    at, _, _ = _page(monkeypatch, tmp_path)
    at.selectbox(key="agent_model_select").set_value("gemini-3.8-flash").run()
    at.text_area(key="agent_question").input("something").run()  # an unrelated rerun
    assert at.selectbox(key="agent_model_select").value == "gemini-3.8-flash"
    assert at.session_state["agent_model"] == "gemini-3.8-flash"
    # Leaving the page drops the widget's own state but keeps "agent_model"; returning restores the choice.
    from streamlit.testing.v1 import AppTest
    back = AppTest.from_file(str(ROOT / "views" / "assistant.py"), default_timeout=120)
    back.session_state["agent_model"] = "gemini-3.8-flash"  # all that survives the visit to another screen
    back.run()
    assert not back.exception and back.selectbox(key="agent_model_select").value == "gemini-3.8-flash"


def test_a_tampered_session_value_cannot_select_a_non_free_tier_model(monkeypatch, tmp_path) -> None:
    at, created, _ = _page(monkeypatch, tmp_path)
    at.session_state["agent_model"] = "gemini-3.1-pro-preview"
    at.run()
    assert at.selectbox(key="agent_model_select").value == L.DEFAULT_GEMINI_MODEL
    at.text_area(key="agent_question").input("q").run()
    at.button(key="agent_ask").click().run()
    assert created == [L.DEFAULT_GEMINI_MODEL]
    with pytest.raises(L.LLMError):  # and the real factory refuses any other model regardless of the UI
        L.create_client(L.LLMSettings("gemini", "gemini-3.1-pro-preview", "k"))


@pytest.mark.parametrize("err, title, phrase", [
    (L.LLMError("service", "Gemini API error 504: 504 DEADLINE_EXCEEDED. Deadline expired"),
     "The model did not respond in time", "504 DEADLINE_EXCEEDED"),
    (L.LLMError("service", "Gemini API error 503: 503 UNAVAILABLE. The model is overloaded."),
     "The model is temporarily unavailable", "503 UNAVAILABLE"),
    (L.LLMError("quota", "Gemini API error 429: 429 RESOURCE_EXHAUSTED"),
     "The free-tier request quota was exhausted", "HTTP 429"),
    (L.LLMError("service", "ReadTimeout: The read operation timed out"),
     "No reply arrived within the request time limit", "180 s"),
])
def test_provider_failures_explain_what_happened_and_what_to_do(monkeypatch, tmp_path, err, title, phrase) -> None:
    at, created, clients = _page(monkeypatch, tmp_path, script=[err])
    at.selectbox(key="agent_model_select").set_value("gemini-3.8-flash").run()
    at.text_area(key="agent_question").input("q").run()
    at.button(key="agent_ask").click().run()
    assert not at.exception
    txt = _md(at)
    assert title in txt and phrase in txt and "What you can do" in txt and "retry" in txt.lower()
    assert "Model: gemini-3.8-flash" in txt and "no other model was tried" in txt
    # no automatic retry and no fallback: one client, one request, selection unchanged
    assert created == ["gemini-3.8-flash"] and _requests(clients) == 1
    assert at.selectbox(key="agent_model_select").value == "gemini-3.8-flash"


def test_failure_help_classification() -> None:
    h = lambda k, m: H.provider_failure_help(k, m, "gemini-3.6-flash", 180.0)  # noqa: E731
    assert h("service", "Gemini API error 504: DEADLINE_EXCEEDED")["title"] == "The model did not respond in time"
    assert h("service", "Gemini API error ?: DEADLINE_EXCEEDED")["retry"] is True
    assert h("service", "Gemini API error 503: overloaded")["title"] == "The model is temporarily unavailable"
    assert h("quota", "anything")["title"] == "The free-tier request quota was exhausted"
    assert h("service", "ConnectTimeout: timed out")["title"].startswith("No reply arrived")
    assert h("service", "Gemini API error 500: INTERNAL")["title"] == "The language-model service failed"
    assert h("auth", "Gemini API error 401: bad key")["retry"] is False
    assert h("time_limit", "600 s")["title"] == "Time limit per question reached"
    for kind in ("malformed", "blocked", "reply_limit", "config", "internal", None):
        assert h(kind, "Gemini API error 504") is None  # non-provider failures keep the generic text
    assert h("service", "ConnectionError: refused") is None


def test_feature_leaves_the_fingerprinted_agent_code_unchanged() -> None:
    """Stage 7 evidence stays valid: the code hashed in agent_tests.json is byte-identical."""
    tests = json.loads((ROOT / "results" / "agent_evaluation" / "agent_tests.json").read_text(encoding="utf-8"))
    for f in E.CODE_FILES:
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == tests["configuration"]["code_sha256"][f], f
    assert "views/assistant.py" not in E.CODE_FILES and "app_guide.py" not in E.CODE_FILES
