"""Bounded analysis-agent controller (Stage 6; PDF pp.18-21; AGT-01..12, ERR-01..09).

Provider-independent: the LLM is reached only through the small client interface of
``llm_client.py`` (``new_history`` / ``generate`` / ``append_reply`` / ``append_tool_results``).

For each manager question the controller
1. starts a NEW history: the instruction text read from ``prompts/analysis_agent.txt`` plus
   the available-settings record (system instruction), then the question (AGT-04, AGT-07);
2. sends the history and the five tool descriptions/schemas; the reply is a function
   request (call ID, name, arguments) or a final answer; the complete reply is kept (AGT-08);
3. validates every request in Python and runs only registered functions
   (``tools.execute_call``); every attempted request gets a result linked to its call ID,
   ``ok=true`` with data or ``ok=false`` with an error code (ERR-01, AGT-09, AGT-10);
4. stops on a final answer / clarification, a provider failure, a malformed reply or an
   exhausted limit, always keeping the completed calls and saving the trace (AGT-11, ERR-05,
   ERR-09).

Limits per question (AGT-12, ERR-08; counting rules DEC-41 / AMB-14):
* 16 LLM replies: if another model turn would be needed after the 16th reply, stop.
* 12 function requests: every attempted request counts, failed or refused; if another
  request would exceed 12, it is not executed and the question stops.
* 2 corrected requests: a failed result makes the NEXT function request a correction; a
  third correction is not executed and the question stops. A successful correction lets the
  question continue normally; a final answer after a failure is not a correction.
* One function request per turn: Gemini has no switch for this, so the controller enforces
  it. Only the first request of a reply is executed; any further request in the same reply is
  answered with ``ONE_REQUEST_PER_TURN`` (``ok=false``), counts as an attempted request and,
  being a failed result, makes the next request a correction.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import tools as X
from llm_client import LLMError, LLMReply, ToolCall

REPO_ROOT = Path(__file__).resolve().parent
PROMPT_FILE = "prompts/analysis_agent.txt"
TRACE_DIR = "results/agent_traces"
APP_TRACE_FILE = f"{TRACE_DIR}/app_traces.jsonl"          # routine app traces (git-ignored)
DEMO_TRACE_DIR = f"{TRACE_DIR}/demonstrations"            # commit-worthy demonstration traces
TRACE_SCHEMA = "ier-agent-trace/1"
ONE_REQUEST_PER_TURN = "ONE_REQUEST_PER_TURN"

SOURCE_ID_RE = re.compile(r"\b(train|test)-\d{5}\b")
RUN_ID_RE = re.compile(r"\b(?:dev|test)-[0-9a-f]{12}\b|\b(?:kmeans|gaussian_mixture)_k\d+_s\d\b")
CREDENTIAL_RE = re.compile(r"AIza[0-9A-Za-z_\-]{30,}")  # Google API-key shape


@dataclass(frozen=True)
class Limits:
    max_replies: int = 16
    max_requests: int = 12
    max_corrections: int = 2


LIMITS = Limits()
QUESTION_TIMEOUT_S = 600.0  # overall time budget per question (DEC-42(c))
MIN_TURN_BUDGET_S = 5.0  # a model turn is not started with less than this much of the budget left


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_prompt(root: Path = REPO_ROOT) -> str:
    return (root / PROMPT_FILE).read_text(encoding="utf-8")


def build_system_text(prompt: str, settings: dict) -> str:
    """Instruction message of every new question history (AGT-04): the saved prompt plus the
    available-settings record with the project's real IDs (AGT-02)."""
    return (prompt.rstrip() + "\n\nAVAILABLE SETTINGS RECORD (JSON; use these exact IDs and labels):\n"
            + json.dumps(settings, ensure_ascii=False, indent=1))


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _evidence(calls: list[dict], answer: str) -> dict:
    """Run and source references returned by successful calls, and any source/run IDs in the
    answer that no tool result in this question returned (shown as a warning)."""
    returned_sources, run_ids, subsets = set(), set(), set()
    for c in calls:
        if not c.get("ok"):
            continue
        blob = json.dumps(c.get("result"), ensure_ascii=False)
        returned_sources.update(m.group(0) for m in SOURCE_ID_RE.finditer(blob))
        run_ids.update(m.group(0) for m in RUN_ID_RE.finditer(blob))
        refs = (c.get("result") or {}).get("references") or {}
        if refs.get("subset"):
            subsets.add(refs["subset"])
    in_answer = {m.group(0) for m in SOURCE_ID_RE.finditer(answer or "")}
    runs_in_answer = {m.group(0) for m in RUN_ID_RE.finditer(answer or "")}
    return {
        "run_ids_returned": sorted(run_ids), "subsets_used": sorted(subsets),
        "source_ids_returned": sorted(returned_sources), "source_ids_in_answer": sorted(in_answer),
        "unsupported_source_ids_in_answer": sorted(in_answer - returned_sources),
        "run_ids_in_answer": sorted(runs_in_answer),
        "unsupported_run_ids_in_answer": sorted(runs_in_answer - run_ids),
    }


def run_question(question: str, client: Any, *, access: X.AgentDataAccess | None = None,
                 limits: Limits = LIMITS, route_factory: Callable | None = None,
                 root: Path = REPO_ROOT, on_event: Callable[[dict], None] | None = None,
                 deadline_s: float | None = QUESTION_TIMEOUT_S) -> dict:
    """Answer one manager question with a fresh history; returns the complete trace record.

    Never raises: every failure (setup, provider, history handling, tools) ends the question
    with a structured ``failure`` and keeps the completed calls (ERR-05, ERR-09). The returned
    trace is redacted of API credentials, so it is safe to display, download and save."""
    import llm_client as L

    t_start = time.perf_counter()
    secrets = _configured_secrets()
    acc = access or X.AgentDataAccess(root)
    trace: dict[str, Any] = {
        "schema": TRACE_SCHEMA, "trace_id": uuid.uuid4().hex[:12], "created_utc": _now(), "question": question,
        "provider": getattr(client, "provider", None), "model": getattr(client, "model", None),
        "sdk_version": getattr(client, "sdk_version", None),
        "limits": {"max_replies": limits.max_replies, "max_requests": limits.max_requests,
                   "max_corrections": limits.max_corrections, "question_timeout_s": deadline_s},
        "status": None, "failure": None, "answer": None, "turns": [], "calls": [],
    }
    calls, turns = trace["calls"], trace["turns"]
    n_replies = n_requests = n_corrections = 0
    pending_failure = False

    def stop(status: str, kind: str | None = None, message: str | None = None) -> None:
        trace["status"] = status
        if kind:
            trace["failure"] = {"kind": kind, "message": message}

    def emit(event: dict) -> None:
        if on_event:
            try:
                on_event(event)
            except Exception:  # a display callback must never break the controller
                pass

    def internal(where: str, exc: Exception) -> None:
        stop("failed", "internal", L.redact(f"{where}: {type(exc).__name__}: {exc}", secrets))

    seen_ids: set[str] = set()

    def unique_call_id(call_id: str) -> str:
        """Trace-level call IDs are unique even if a provider repeats one; the provider's own
        ID is kept separately and is what is sent back in the tool-result message."""
        cid, n = str(call_id), 2
        while cid in seen_ids:
            cid, n = f"{call_id}#{n}", n + 1
        seen_ids.add(cid)
        return cid

    history = None
    try:
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Please enter a question.")
        if CREDENTIAL_RE.search(question) or any(k and k in question for k in secrets):
            trace["question"] = L.redact(question, secrets)
            raise ValueError("The question appears to contain an API key, so it was not sent to the language model. "
                             "Remove the key and ask again.")
        prompt = load_prompt(root)
        settings = X.build_settings_record(acc)
        specs = X.tool_specs(settings)
        system_text = build_system_text(prompt, settings)
        manifest = acc.manifest()
        trace.update({
            "prompt_file": PROMPT_FILE, "prompt_sha256": _sha256_text(prompt),
            "settings_sha256": X.settings_sha256(settings), "settings": settings,
            "tool_specs_sha256": X.tool_specs_sha256(specs), "tool_names": [s["name"] for s in specs],
            "freeze_config_payload_sha256": manifest["config_payload"]["sha256"]
            if isinstance(manifest.get("config_payload"), dict) else manifest.get("config_payload"),
        })
        history = client.new_history(question)
    except ValueError as exc:
        stop("failed", "input", str(exc))
        history = None
    except X.ToolError as exc:
        stop("failed", "setup", exc.message)
        history = None
    except Exception as exc:  # unexpected setup failure (prompt file, settings, provider history)
        stop("failed", "setup", L.redact(f"{type(exc).__name__}: {exc}", secrets))
        history = None

    while history is not None and trace["status"] is None:
        remaining = None if deadline_s is None else deadline_s - (time.perf_counter() - t_start)
        if remaining is not None and remaining < MIN_TURN_BUDGET_S:
            stop("failed", "time_limit", f"The overall time limit of {deadline_s:g} s per question was reached "
                                         f"(less than {MIN_TURN_BUDGET_S:g} s left for another model turn); "
                                         "the question was stopped.")
            break
        if n_replies >= limits.max_replies:
            stop("failed", "reply_limit", f"The LLM reply limit ({limits.max_replies}) was reached and another model "
                                          "turn would be needed; the question was stopped.")
            break
        try:  # the request may use at most the remaining budget (sent to the provider as its timeout)
            reply: LLMReply = client.generate(system_text, history, specs, timeout_s=remaining)
        except LLMError as exc:
            stop("failed", exc.kind, exc.message)
            break
        except Exception as exc:  # any unexpected client failure stops visibly and keeps the trace (ERR-05)
            internal("model request", exc)
            break
        n_replies += 1
        try:
            client.append_reply(history, reply)
        except Exception as exc:
            internal("adding the model reply to the history", exc)
            break
        turns.append({"reply_index": n_replies, "text": reply.text, "finish_reason": reply.finish_reason,
                      "n_function_requests": len(reply.tool_calls), "usage": reply.usage, "elapsed_s": reply.elapsed_s,
                      "request_budget_s": None if remaining is None else round(remaining, 1),
                      "model": reply.model, "message": reply.record})
        emit({"type": "reply", "index": n_replies, "n_calls": len(reply.tool_calls)})
        if not reply.tool_calls:
            if not reply.text.strip():
                stop("failed", "malformed", "The LLM reply contained neither a function request nor an answer.")
            else:
                trace["answer"] = reply.text
                stop("answered")
            break

        results: list[tuple[ToolCall, dict]] = []
        for position, call in enumerate(reply.tool_calls):
            entry = {"call_id": unique_call_id(call.call_id), "provider_call_id": call.call_id,
                     "id_source": call.id_source, "reply_index": n_replies,
                     "position_in_reply": position, "name": call.name, "arguments": call.args}
            if n_requests >= limits.max_requests:
                entry.update({"executed": False, "ok": False, "counted": False,
                              "result": None, "not_executed_reason": "function-request limit reached"})
                calls.append(entry)
                stop("failed", "request_limit", f"The function-request limit ({limits.max_requests}) would be exceeded; "
                                                "the request was not executed and the question was stopped.")
                break
            if position > 0:
                n_requests += 1
                result = {"ok": False, "tool": call.name if isinstance(call.name, str) else None,
                          "error": {"code": ONE_REQUEST_PER_TURN,
                                    "message": "Only one function request per turn is executed. Request it again "
                                               "in a later turn if it is still needed."},
                          "references": {}}
                entry.update({"executed": False, "ok": False, "counted": True, "correction": False, "result": result,
                              "duration_s": 0.0})
                pending_failure = True
            else:
                is_correction = pending_failure
                if is_correction and n_corrections >= limits.max_corrections:
                    entry.update({"executed": False, "ok": False, "counted": False, "correction": True, "result": None,
                                  "not_executed_reason": "correction limit reached"})
                    calls.append(entry)
                    stop("failed", "correction_limit",
                         f"A further corrected request would exceed the limit of {limits.max_corrections} corrections "
                         "after failed requests; the question was stopped.")
                    break
                n_requests += 1
                if is_correction:
                    n_corrections += 1
                t0 = time.perf_counter()
                result = X.execute_call(call.name, call.args, acc, route_factory=route_factory, question=question)
                entry.update({"executed": True,
                              "validation_passed": result["ok"] or result["error"]["code"] in (X.RESULT_UNAVAILABLE,
                                                                                               X.INTERNAL_ERROR),
                    "ok": result["ok"], "counted": True, "correction": is_correction, "result": result,
                    "duration_s": round(time.perf_counter() - t0, 4)})
                pending_failure = not result["ok"]
            calls.append(entry)
            results.append((call, result))
            emit({"type": "call", "name": call.name, "ok": entry["ok"]})
        if trace["status"] is not None:
            break
        try:
            client.append_tool_results(history, results)
        except Exception as exc:
            internal("adding the function results to the history", exc)
            break

    usage_keys = ("prompt_token_count", "candidates_token_count", "thoughts_token_count", "total_token_count")
    trace["usage_totals"] = {k: sum(int(t["usage"].get(k) or 0) for t in turns) for k in usage_keys}
    trace["counters"] = {"llm_replies": n_replies, "function_requests": n_requests, "corrections": n_corrections,
                         "failed_requests": sum(1 for c in calls if c.get("counted") and not c.get("ok"))}
    trace["elapsed_s"] = round(time.perf_counter() - t_start, 3)
    trace["evidence"] = _evidence(calls, trace["answer"] or "")
    trace["completed_utc"] = _now()
    trace = L.redact_obj(trace, secrets)  # nothing displayed, downloaded or saved can carry a credential
    return trace


# --------------------------------------------------------------------------- trace storage (DEC-41 / AMB-18)
def _configured_secrets() -> tuple[str, ...]:
    """The configured API key (any format), so traces are checked against its exact value
    even when it does not have the classic ``AIza`` shape."""
    try:
        import llm_client as L
        key = L.load_llm_settings().api_key
    except Exception:
        return ()
    return (key,) if key else ()


def _check_no_credentials(text: str, secrets: tuple[str, ...] = ()) -> None:
    secrets = tuple(secrets) + _configured_secrets()
    if CREDENTIAL_RE.search(text) or any(s and s in text for s in secrets):
        raise ValueError("refusing to save a trace that contains an API credential")


def _serialise(trace: dict, secrets: tuple[str, ...]) -> str:
    line = json.dumps(trace, ensure_ascii=False, sort_keys=True, default=str)
    _check_no_credentials(line, secrets)
    return line


def save_trace(trace: dict, root: Path = REPO_ROOT, secrets: tuple[str, ...] = ()) -> str:
    """Append a routine application trace to results/agent_traces/app_traces.jsonl
    (git-ignored); returns its repository-relative path."""
    path = root / APP_TRACE_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    line = _serialise(trace, secrets)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return APP_TRACE_FILE


def save_demonstration_trace(trace: dict, name: str, root: Path = REPO_ROOT, secrets: tuple[str, ...] = ()) -> str:
    """Save a commit-worthy demonstration trace as its own JSON file under
    results/agent_traces/demonstrations/; returns its repository-relative path."""
    if not re.fullmatch(r"[a-z0-9_]+", name):
        raise ValueError("demonstration name must be lower-case letters, digits and underscores")
    rel = f"{DEMO_TRACE_DIR}/{name}_{trace['trace_id']}.json"
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(trace, ensure_ascii=False, sort_keys=True, indent=1, default=str)
    _check_no_credentials(text, secrets)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")
    return rel


# --------------------------------------------------------------------------- command line
def main(argv: list[str] | None = None) -> int:
    """Run one question through the general controller with the configured live LLM.

        python agent.py --question "..."                       # routine trace (git-ignored)
        python agent.py --question "..." --demo worked_request  # demonstration trace (committed)
    """
    import argparse

    import llm_client as L

    ap = argparse.ArgumentParser(description="Ask the analysis agent one question (live LLM).")
    ap.add_argument("--question")
    ap.add_argument("--check-model", action="store_true",
                    help="only confirm that the configured free-tier model is available to the key (no generation)")
    ap.add_argument("--model", choices=L.FREE_TIER_MODELS, help="override the configured model (free-tier models only)")
    ap.add_argument("--demo", help="save as a demonstration trace under results/agent_traces/demonstrations/<name>_<id>.json")
    a = ap.parse_args(argv)
    if not a.question and not a.check_model:
        ap.error("--question or --check-model is required")
    settings = L.load_llm_settings()
    try:
        client = L.create_client(settings, model=a.model)
    except LLMError as exc:
        print(f"[agent] {exc.kind}: {exc.message}")
        return 2
    print(f"[agent] provider {settings.provider}, model {client.model}, API key from {settings.key_source}; "
          f"request timeout {L.REQUEST_TIMEOUT_MS / 1000:g} s, question timeout {QUESTION_TIMEOUT_S:g} s")
    if a.check_model:
        try:
            info = client.check_model()
        except LLMError as exc:
            print(f"[agent] model check failed ({exc.kind}): {exc.message}")
            return 1
        print("[agent] model available: " + json.dumps(info, ensure_ascii=False))
        return 0
    trace = run_question(a.question, client)
    secrets = (settings.api_key or "",)
    path = save_demonstration_trace(trace, a.demo, secrets=secrets) if a.demo else save_trace(trace, secrets=secrets)
    print(f"[agent] status: {trace['status']}" + (f" ({trace['failure']['kind']}: {trace['failure']['message']})"
                                                 if trace["failure"] else ""))
    for c in trace["calls"]:
        res = c.get("result") or {}
        print(f"[agent] call {c['call_id']}: {c['name']}({json.dumps(c['arguments'], ensure_ascii=False)}) -> "
              + ("ok" if c.get("ok") else (res.get("error", {}).get("code") or c.get("not_executed_reason"))))
    if trace["answer"]:
        print("[agent] answer:\n" + trace["answer"])
    print(f"[agent] trace {trace['trace_id']} saved to {path}; replies {trace['counters']['llm_replies']}, "
          f"requests {trace['counters']['function_requests']}, tokens {trace['usage_totals']['total_token_count']}, "
          f"{trace['elapsed_s']} s")
    return 0 if trace["status"] == "answered" else 1


if __name__ == "__main__":
    raise SystemExit(main())
