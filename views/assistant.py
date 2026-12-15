"""Ask the analysis agent (SCR-5; AGT-05, AGT-11, ERR-05, ERR-09).

The agent starts only when the manager presses Ask. The bounded controller (agent.py) asks
the LLM (llm_client.py) which validated Python tool (tools.py) to run, executes it, and shows
the answer with its evidence and an expandable record of every function call, argument and
returned result. Agent tools read development data only (fit, selection, calibration);
official test results stay on the Compare models screen (DEC-39). Each question's trace is
appended to results/agent_traces/app_traces.jsonl (git-ignored).

Model selection (DEC-46): the manager chooses one of the approved free-tier models
(llm_client.FREE_TIER_MODELS); the selector starts at the configured LLM_MODEL. The choice is
kept in this browser session only (.env is never written), changing it sends no request, and
the next Ask uses it. There is no automatic fallback to another model.
"""

import json
from dataclasses import replace

import streamlit as st

import agent as G
import app_guide as H
import app_ui as U
import llm_client as L
import tools as X

WORKED_REQUEST = ("On selection data, which recorded/predicted category pair has the most mistakes for the chosen "
                  "classifier? Show three of those enquiries.")
EXAMPLES = [
    ("Most frequent mistake (worked request)", WORKED_REQUEST),
    ("Selection counts", "How many selection messages concern Card delivery?"),
    ("Default group", "Describe group 0 of the default clustering setting."),
]
STATUS_TEXT = {"answered": ("Answered", "success", "check")}
FAILURE_TEXT = {
    "config": "The language model is not configured", "auth": "The API key was rejected",
    "quota": "The free-tier request quota was exhausted", "service": "The language-model service failed",
    "malformed": "The language model returned a malformed reply", "blocked": "The provider blocked the reply",
    "reply_limit": "LLM reply limit reached (16)", "request_limit": "Function-request limit reached (12)",
    "correction_limit": "Correction limit reached (2)", "input": "No question", "setup": "Saved results unavailable",
    "internal": "An unexpected error stopped the agent", "time_limit": "Time limit per question reached",
}


MODEL_KEY = "agent_model"  # the session's chosen model; survives reruns and visits to other screens
MODEL_WIDGET = "agent_model_select"


def _use_example(text: str) -> None:
    st.session_state["agent_question"] = text


def _remember_model() -> None:
    st.session_state[MODEL_KEY] = st.session_state[MODEL_WIDGET]


@st.cache_resource(show_spinner=False)
def _access() -> X.AgentDataAccess:
    return X.AgentDataAccess()


settings = L.load_llm_settings()
configured_model_ok = settings.model in L.FREE_TIER_MODELS
if st.session_state.get(MODEL_KEY) not in L.FREE_TIER_MODELS:  # first visit (or an unexpected value): configured model
    st.session_state[MODEL_KEY] = settings.model if configured_model_ok else L.DEFAULT_GEMINI_MODEL
if st.session_state.get(MODEL_WIDGET) != st.session_state[MODEL_KEY]:  # restore after visiting another screen
    st.session_state[MODEL_WIDGET] = st.session_state[MODEL_KEY]

U.page_header("Assistant", "Ask the analysis agent",
              "Ask a question about the saved development data and results. A language model chooses validated Python "
              "functions; the application runs them and shows the answer with its evidence and every function call.",
              U.badge("Gemini API · free tier", "neutral"))

left, right = st.columns([3, 2], gap="large")
with left:
    model = st.selectbox(
        "Language model", L.FREE_TIER_MODELS, key=MODEL_WIDGET, on_change=_remember_model,
        format_func=lambda m: f"{m} (default)" if m == L.DEFAULT_GEMINI_MODEL else m,
        help="Approved free-tier Gemini models only. The next question you ask uses the selected model; changing it "
             "sends nothing. The choice lasts for this browser session and does not change .env.")
    question = st.text_area("Analysis question", height=104, key="agent_question",
                            placeholder="e.g. Which categories are most often confused on selection data?")
    b1, b2 = st.columns([1, 4])
    ask = b1.button("Ask", type="primary", key="agent_ask", icon=":material/send:", width="stretch",
                    disabled=not settings.configured)
    b2.caption("The agent runs only when you press Ask. Limits per question: 16 model replies, 12 function requests, "
               "2 corrected requests." + (f" API key read from {settings.key_source}." if settings.key_source else ""))
with right:
    st.markdown('<div class="ier-card-title" style="margin-top:4px">Example questions</div>', unsafe_allow_html=True)
    for i, (label, ex) in enumerate(EXAMPLES):
        st.button(label, key=f"agent_example_{i}", on_click=_use_example, args=(ex,), icon=":material/edit_note:",
                  width="stretch", help=ex)
    st.caption("Examples only fill the box; press Ask to run.")

if not configured_model_ok:
    U.callout(f"LLM_MODEL in <code>.env</code> is <code>{U.esc(settings.model)}</code>, which is not an approved free-tier "
              f"model, so the selector starts at the default <code>{U.esc(L.DEFAULT_GEMINI_MODEL)}</code>.", "warning")
if not settings.configured:
    U.callout("The language model is not configured, so Ask is disabled. To enable it, copy <code>.env.example</code> to "
              "<code>.env</code> and set <code>GEMINI_API_KEY</code> to a free Gemini API key (see README, "
              "“Analysis agent”). The other screens are unaffected.", "warning")
U.callout("Data boundary: agent tools read the development subsets only (fit, selection, calibration). Official test "
          "messages and test-derived results are refused before any file is opened; they are shown only on Compare models. "
          "Questions and returned enquiry texts are sent to the Gemini API free tier, whose terms allow Google to use them "
          "to improve its products; do not enter personal or confidential information.", "info")

if ask:
    st.session_state.pop("agent_trace", None)
    secrets = (settings.api_key or "",)
    with st.spinner("The agent is working: asking the model and running the requested functions…"):
        try:
            client = L.create_client(replace(settings, model=model))  # the selected model, free tier only
        except L.LLMError as exc:
            client = None
            trace = {"status": "failed", "failure": {"kind": exc.kind, "message": exc.message},
                     "calls": [], "turns": [], "question": question, "trace_file": None, "model": model}
        if client is not None:
            try:  # run_question never raises by design; this guard keeps the screen usable regardless
                trace = G.run_question(question, client, access=_access(), route_factory=lambda root: U.route_service())
            except Exception as exc:
                trace = {"status": "failed", "failure": {"kind": "internal", "message": f"{type(exc).__name__}: {exc}"},
                         "calls": [], "turns": [], "question": question, "trace_file": None,
                         "model": getattr(client, "model", model)}
            trace = L.redact_obj(trace, secrets)  # displayed, downloaded and saved copies are all redacted
            try:
                trace["trace_file"] = G.save_trace(trace, secrets=secrets)
            except (OSError, ValueError) as exc:
                trace["trace_file"] = None
                trace["trace_save_error"] = str(exc)
        st.session_state["agent_trace"] = L.redact_obj(trace, secrets)

trace = st.session_state.get("agent_trace")
if trace is None:
    U.section("Answer")
    st.markdown('<div class="ier-card" style="color:#66758A;font-size:13.5px">No question asked yet. The answer will show '
                "the supporting source IDs and run references, and an expandable record of every function call.</div>",
                unsafe_allow_html=True)
    st.stop()

U.section("Answer", f"Question: {trace.get('question', '')}")
used = trace.get("model") or "unknown model"
st.markdown(U.badge(("Answered by " if trace["status"] == "answered" else "Model: ") + used, "neutral")
            + ("" if used == model else f" <span style='color:#66758A;font-size:12.5px'>The selector now shows "
                                        f"<code>{U.esc(model)}</code>; your next question will use it.</span>"),
            unsafe_allow_html=True)
if trace["status"] == "answered":
    with st.container(border=True):
        st.markdown(trace["answer"])  # model text, rendered without HTML
else:
    f = trace.get("failure") or {}
    hint = H.provider_failure_help(f.get("kind"), f.get("message"), trace.get("model"), L.REQUEST_TIMEOUT_MS / 1000)
    title = hint["title"] if hint else FAILURE_TEXT.get(f.get("kind"), "The request could not be completed")
    body = (f"{U.esc(hint['what'])}<br><b>What you can do:</b> {U.esc(hint['next'])} {U.esc(H.NO_AUTO_RETRY)}<br>"
            f"<span style='font-size:12.5px'>Details: {U.esc(f.get('message', ''))}</span>" if hint
            else U.esc(f.get("message", "")))
    U.callout(f"<b>{U.esc(title)}.</b> {body}<br>The answer is incomplete. Completed function calls and results are kept "
              "below.", "danger")

ev = trace.get("evidence") or {}
c = trace.get("counters") or {}
usage = trace.get("usage_totals") or {}
U.kpis([("Model replies", str(c.get("llm_replies", 0)), "limit 16"),
        ("Function requests", str(c.get("function_requests", 0)), f"{c.get('failed_requests', 0)} failed · limit 12"),
        ("Corrections", str(c.get("corrections", 0)), "limit 2"),
        ("Time", f"{trace.get('elapsed_s', 0):.1f} s", f"{usage.get('total_token_count', 0):,} tokens")], columns=4)

if ev:
    refs = []
    if ev.get("run_ids_returned"):
        refs.append("Run references: " + ", ".join(f"<code>{U.esc(r)}</code>" for r in ev["run_ids_returned"]))
    if ev.get("subsets_used"):
        refs.append("Subsets: " + ", ".join(U.esc(s) for s in ev["subsets_used"]))
    if ev.get("source_ids_returned"):
        refs.append(f"Source messages returned by tools: {len(ev['source_ids_returned'])}")
    if refs:
        st.markdown('<div class="ier-card" style="font-size:13.5px;line-height:1.7">' + "<br>".join(refs) + "</div>",
                    unsafe_allow_html=True)
    bad = ev.get("unsupported_source_ids_in_answer", []) + ev.get("unsupported_run_ids_in_answer", [])
    if bad:
        U.callout("The answer mentions IDs that no function returned in this question: "
                  + ", ".join(f"<code>{U.esc(b)}</code>" for b in bad) + ". Treat them as unsupported.", "warning")

calls = trace.get("calls", [])
with st.expander(f"Function calls and results ({len(calls)})", icon=":material/list_alt:", expanded=bool(calls)):
    if not calls:
        st.caption("No function was requested.")
    for i, call in enumerate(calls, start=1):
        ok = call.get("ok")
        state = "ok" if ok else ("not executed" if call.get("result") is None else
                                 (call.get("result") or {}).get("error", {}).get("code", "failed"))
        st.markdown(f"**{i}. `{U.esc(call.get('name'))}`** "
                    + U.badge(state, "success" if ok else "danger")
                    + (" " + U.badge("correction", "warning") if call.get("correction") else "")
                    + f" <span style='color:#66758A;font-size:12px'>call ID <code>{U.esc(call.get('call_id'))}</code> · "
                      f"reply {call.get('reply_index')}</span>", unsafe_allow_html=True)
        st.caption("Arguments")
        st.json(call.get("arguments"), expanded=True)
        st.caption("Returned result" if call.get("result") is not None else
                   f"Not executed: {call.get('not_executed_reason', '')}")
        if call.get("result") is not None:
            st.json(call["result"], expanded=False)
with st.expander("Model replies", icon=":material/forum:"):
    for t in trace.get("turns", []):
        st.markdown(f"**Reply {t['reply_index']}** · {t['n_function_requests']} function request(s) · finish "
                    f"`{U.esc(t.get('finish_reason'))}`")
        st.json(t.get("message"), expanded=False)
if trace.get("trace_file"):
    st.caption(f"Trace {trace.get('trace_id')} saved to {trace['trace_file']} · model {trace.get('model')} · "
               f"prompt {str(trace.get('prompt_sha256', ''))[:12]}")
elif trace.get("trace_save_error"):
    U.callout(f"The trace could not be saved: {U.esc(trace['trace_save_error'])}", "warning")
st.download_button("Download this trace (JSON)",
                   json.dumps({k: v for k, v in trace.items() if k != "trace_file"}, ensure_ascii=False, indent=1,
                              default=str).encode("utf-8"),
                   file_name=f"agent_trace_{trace.get('trace_id', 'failed')}.json", mime="application/json",
                   key="agent_trace_download", icon=":material/download:")
