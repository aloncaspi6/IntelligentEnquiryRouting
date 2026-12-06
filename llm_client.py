"""LLM provider adapters for the analysis agent (Stage 6; AGT-07, SW-01).

The controller (agent.py) is provider-independent: it sees only ``ToolCall``, ``LLMReply`` and
``LLMError`` and an opaque provider history. Everything provider-specific (message formats,
call IDs, tool-result messages, usage fields, error types) lives here.

* ``GeminiClient``: Google Gemini API through the pinned ``google-genai`` SDK, free tier
  (DEC-42). Automatic function calling is disabled, so every request is validated and run by
  our controller. Each model reply's ``Content`` is appended to the history exactly as
  received, which keeps any thought signatures the API attaches to function-call parts.
* ``ScriptedFakeClient``: deterministic scripted replies for the automated checks; it makes
  no network call.

Credentials are read from the environment or the git-ignored ``.env`` file and are never
written to a trace or log.
"""

from __future__ import annotations

import copy
import json
import os
import time
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parent

DEFAULT_PROVIDER = "gemini"
DEFAULT_GEMINI_MODEL = "gemini-3.6-flash"  # stable, free-tier model (DEC-42, amended 2026-12-06)
REQUEST_TIMEOUT_MS = 180_000  # per model request; also sent to Google as X-Server-Timeout (DEC-42(c))
MAX_OUTPUT_TOKENS = 8192
# Models whose Gemini API free tier was verified in the official docs on 2026-12-06 (DEC-42).
# Any other model is refused, so a paid-only model can never be selected by configuration.
FREE_TIER_MODELS = ("gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite")
_KEY_SHAPE = re.compile(r"AIza[0-9A-Za-z_\-]{20,}")


def redact(text: Any, secrets: tuple[str, ...] = ()) -> str:
    """Remove API keys from any text shown or stored (error messages, traces, UI)."""
    out = str(text)
    for s in secrets:
        if s:
            out = out.replace(s, "<redacted>")
    return _KEY_SHAPE.sub("<redacted>", out)


def redact_obj(obj: Any, secrets: tuple[str, ...] = ()) -> Any:
    """Recursively redact every string (keys and values) of a JSON-like object."""
    if isinstance(obj, str):
        return redact(obj, secrets)
    if isinstance(obj, dict):
        return {redact_obj(k, secrets): redact_obj(v, secrets) for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact_obj(v, secrets) for v in obj]
    if isinstance(obj, tuple):
        return tuple(redact_obj(v, secrets) for v in obj)
    return obj


@dataclass
class ToolCall:
    """One function request from the LLM: call ID, function name and arguments as received."""
    call_id: str
    name: Any
    args: Any
    id_source: str = "provider"  # "provider" or "controller" (when the provider gave no ID)


@dataclass
class LLMReply:
    """One complete LLM reply. ``native`` is the provider message appended to the history
    unchanged; ``record`` is its JSON-safe rendering for the trace."""
    text: str
    tool_calls: list[ToolCall]
    finish_reason: str | None
    usage: dict
    record: dict
    native: Any = None
    model: str | None = None
    elapsed_s: float | None = None


class LLMError(RuntimeError):
    """A provider failure that stops the question with a visible reason (ERR-05).
    kind: config | auth | quota | service | malformed | blocked. The message is always
    redacted of API-key-shaped strings."""

    def __init__(self, kind: str, message: str, secrets: tuple[str, ...] = ()):
        message = redact(message, secrets)
        super().__init__(f"{kind}: {message}")
        self.kind, self.message = kind, message


# --------------------------------------------------------------------------- settings
@dataclass
class LLMSettings:
    provider: str
    model: str
    api_key: str | None = field(default=None, repr=False)
    key_source: str | None = None  # ".env" or "environment" (never the value)

    @property
    def configured(self) -> bool:
        return bool(self.api_key)


def _dotenv(root: Path) -> dict:
    """Entries of the project's .env, INCLUDING empty ones (an empty GEMINI_API_KEY in .env
    means "not configured" and must not fall back to a shell variable)."""
    path = root / ".env"
    if not path.is_file():
        return {}
    from dotenv import dotenv_values  # pinned python-dotenv
    return {k: (v or "") for k, v in dotenv_values(path, encoding="utf-8").items()}


def load_llm_settings(root: Path = REPO_ROOT, environ: dict | None = None) -> LLMSettings:
    """Provider settings. If the project's git-ignored ``.env`` defines a variable (even as
    empty), that value is used and the process environment is ignored for it, so an unrelated
    or stale shell variable can never be used silently. Only variables that ``.env`` does not
    define fall back to the environment. Variables: LLM_PROVIDER (default gemini), LLM_MODEL
    (default gemini-3.8-flash), GEMINI_API_KEY."""
    dot = _dotenv(root)
    proc = os.environ if environ is None else environ

    def get(name: str, default: str | None = None) -> tuple[str | None, str | None]:
        if name in dot:
            return (dot[name].strip() or default), ".env"
        v = (proc.get(name) or "").strip()
        return (v or default), ("environment" if v else None)

    provider = (get("LLM_PROVIDER", DEFAULT_PROVIDER)[0] or DEFAULT_PROVIDER).lower()
    model = get("LLM_MODEL", DEFAULT_GEMINI_MODEL)[0] or DEFAULT_GEMINI_MODEL
    key, source = get("GEMINI_API_KEY")
    return LLMSettings(provider=provider, model=model, api_key=key or None, key_source=source if key else None)


def create_client(settings: LLMSettings | None = None, model: str | None = None) -> "GeminiClient":
    """Gemini client for the configured (or explicitly given) free-tier model."""
    s = settings or load_llm_settings()
    if model is not None:
        s = LLMSettings(provider=s.provider, model=model, api_key=s.api_key, key_source=s.key_source)
    if s.provider != "gemini":
        raise LLMError("config", f"unsupported LLM_PROVIDER {s.provider!r}; this project supports 'gemini'")
    if s.model not in FREE_TIER_MODELS:
        raise LLMError("config", f"LLM_MODEL {s.model!r} is not a verified free-tier model; allowed: "
                                 f"{', '.join(FREE_TIER_MODELS)} (DEC-42). Paid models are never used.")
    if not s.api_key:
        raise LLMError("config", "GEMINI_API_KEY is not set. Put a free Gemini API key in the project's .env file.")
    return GeminiClient(model=s.model, api_key=s.api_key)


# --------------------------------------------------------------------------- Gemini
def _scrub(obj: Any) -> Any:
    """JSON-safe copy of a provider message for the trace: opaque thought signatures are
    replaced by their length (they are kept unchanged in the live history)."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in ("thought_signature", "thoughtSignature") and v:
                # never decoded: the provider's encoding is opaque (e.g. unpadded / URL-safe base64)
                unit = "characters" if isinstance(v, str) else "bytes"
                out[k] = f"<opaque signature, {len(v)} {unit}, omitted from trace>"
            else:
                out[k] = _scrub(v)
        return out
    if isinstance(obj, list):
        return [_scrub(v) for v in obj]
    if isinstance(obj, bytes):
        return f"<{len(obj)} bytes>"
    return obj


class GeminiClient:
    provider = "gemini"

    def __init__(self, model: str, api_key: str, sdk_client: Any = None):
        from google import genai  # imported only when the agent is used
        from google.genai import types
        self._genai, self._types = genai, types
        self.model = model
        self._secrets = (api_key,) if api_key else ()
        self._synthetic_ids = 0  # counter for calls the provider sent without an ID (unique per client)
        self._client = sdk_client or genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS,
                                           retry_options=types.HttpRetryOptions(attempts=1)))
        self.sdk_version = getattr(genai, "__version__", None)

    # -- history
    def new_history(self, user_text: str) -> list:
        t = self._types
        return [t.Content(role="user", parts=[t.Part(text=user_text)])]

    def append_reply(self, history: list, reply: LLMReply) -> None:
        history.append(reply.native)  # the complete model Content, unchanged (AGT-08)

    def append_tool_results(self, history: list, results: list[tuple[ToolCall, dict]]) -> None:
        t = self._types
        parts = [t.Part.from_function_response(name=str(call.name), response=result,
                                               id=call.call_id if call.id_source == "provider" else None)
                 for call, result in results]
        history.append(t.Content(role="user", parts=parts))

    # -- request
    def _config(self, system_text: str, tools: list[dict]) -> Any:
        t = self._types
        decls = [t.FunctionDeclaration(name=s["name"], description=s["description"],
                                       parameters_json_schema=s["input_schema"]) for s in tools]
        return t.GenerateContentConfig(
            system_instruction=system_text,
            tools=[t.Tool(function_declarations=decls)],
            tool_config=t.ToolConfig(function_calling_config=t.FunctionCallingConfig(mode=t.FunctionCallingConfigMode.AUTO)),
            automatic_function_calling=t.AutomaticFunctionCallingConfig(disable=True),
            max_output_tokens=MAX_OUTPUT_TOKENS,
        )

    def generate(self, system_text: str, history: list, tools: list[dict], timeout_s: float | None = None) -> LLMReply:
        """One model turn. ``timeout_s`` (the controller's remaining question budget) caps this
        request's timeout below REQUEST_TIMEOUT_MS; the SDK also sends it to the server as
        X-Server-Timeout."""
        from google.genai import errors
        t = self._types
        config = self._config(system_text, tools)
        timeout_ms = REQUEST_TIMEOUT_MS if timeout_s is None else max(1000, min(REQUEST_TIMEOUT_MS, int(timeout_s * 1000)))
        config.http_options = t.HttpOptions(timeout=timeout_ms, retry_options=t.HttpRetryOptions(attempts=1))
        t0 = time.perf_counter()
        try:
            resp = self._client.models.generate_content(model=self.model, contents=history, config=config)
        except errors.ClientError as exc:
            code = getattr(exc, "code", None)
            msg = str(getattr(exc, "message", None) or exc)
            kind = ("quota" if code == 429 else
                    "auth" if code in (401, 403) or (code == 400 and "api key" in msg.lower()) else "service")
            raise LLMError(kind, f"Gemini API error {code}: {msg}", self._secrets) from None
        except errors.APIError as exc:
            raise LLMError("service", f"Gemini API error {getattr(exc, 'code', '?')}: "
                                      f"{getattr(exc, 'message', None) or exc}", self._secrets) from None
        except Exception as exc:  # network, timeout, SDK failure
            raise LLMError("service", f"{type(exc).__name__}: {exc}", self._secrets) from None
        try:
            return self._parse(resp, time.perf_counter() - t0)
        except LLMError:
            raise
        except Exception as exc:  # an unreadable reply is a visible failure, never a crash
            raise LLMError("malformed", f"could not read the provider reply ({type(exc).__name__}: {exc})",
                           self._secrets) from None

    def check_model(self) -> dict:
        """Model metadata (``models.get``; no content is generated). Confirms that the
        configured free-tier model exists for this key and supports generateContent."""
        from google.genai import errors
        try:
            m = self._client.models.get(model=self.model)
        except errors.ClientError as exc:
            code = getattr(exc, "code", None)
            msg = str(getattr(exc, "message", None) or exc)
            kind = "auth" if code in (401, 403) or (code == 400 and "api key" in msg.lower()) else "config"
            raise LLMError(kind, f"Gemini API error {code}: {msg}", self._secrets) from None
        except Exception as exc:
            raise LLMError("service", f"{type(exc).__name__}: {exc}", self._secrets) from None
        return {"name": getattr(m, "name", None), "display_name": getattr(m, "display_name", None),
                "version": getattr(m, "version", None), "supported_actions": list(getattr(m, "supported_actions", None) or []),
                "input_token_limit": getattr(m, "input_token_limit", None),
                "output_token_limit": getattr(m, "output_token_limit", None)}

    def _parse(self, resp: Any, elapsed: float) -> LLMReply:
        um = getattr(resp, "usage_metadata", None)
        usage = {k: getattr(um, k, None) for k in ("prompt_token_count", "candidates_token_count",
                                                     "thoughts_token_count", "tool_use_prompt_token_count",
                                                     "cached_content_token_count", "total_token_count")} if um else {}
        cands = getattr(resp, "candidates", None) or []
        if not cands:
            fb = getattr(resp, "prompt_feedback", None)
            reason = getattr(fb, "block_reason", None)
            if reason:
                raise LLMError("blocked", f"the request was blocked by the provider ({reason})")
            raise LLMError("malformed", "the provider returned no candidate reply")
        cand = cands[0]
        finish = getattr(cand, "finish_reason", None)
        finish = getattr(finish, "value", finish)
        content = getattr(cand, "content", None)
        parts = list(getattr(content, "parts", None) or [])
        if finish in ("SAFETY", "BLOCKLIST", "PROHIBITED_CONTENT", "SPII", "RECITATION"):
            raise LLMError("blocked", f"the provider stopped the reply ({finish})")
        if finish == "MALFORMED_FUNCTION_CALL":
            raise LLMError("malformed", "the provider reported a malformed function call")
        calls, texts = [], []
        for i, p in enumerate(parts):
            fc = getattr(p, "function_call", None)
            if fc is not None:
                cid = getattr(fc, "id", None)
                if not cid:  # never sent back to the provider (id_source "controller"); unique across replies
                    self._synthetic_ids += 1
                calls.append(ToolCall(call_id=cid or f"local-{self._synthetic_ids}", name=getattr(fc, "name", None),
                                      args=dict(fc.args) if fc.args is not None else {},
                                      id_source="provider" if cid else "controller"))
            elif getattr(p, "text", None) and not getattr(p, "thought", False):
                texts.append(p.text)
        if content is None or (not calls and not "".join(texts).strip()):
            raise LLMError("malformed", f"the reply has neither a function request nor text (finish reason {finish})")
        if finish == "MAX_TOKENS" and not calls:
            raise LLMError("malformed", "the reply was cut off at the output-token limit")
        record = _scrub(content.model_dump(mode="json", exclude_none=True))
        return LLMReply(text="".join(texts).strip(), tool_calls=calls, finish_reason=finish, usage=usage,
                        record=record, native=content, model=getattr(resp, "model_version", None) or self.model,
                        elapsed_s=round(elapsed, 3))


# --------------------------------------------------------------------------- scripted fake (tests)
class ScriptedFakeClient:
    """Deterministic stand-in for an LLM (no network). Each script step is one reply:

    * ``{"call": (name, args)}`` or ``{"calls": [(name, args), ...]}``, optional ``"text"``;
    * ``{"final": "answer text"}``;
    * an ``LLMError`` / other exception instance (raised as a service failure);
    * a callable ``f(view) -> step`` that receives the neutral history (question and every
      returned tool result so far) so a test can choose dependent arguments.

    It records what the controller sent on every turn in ``self.requests``."""

    provider = "fake"

    def __init__(self, script: list, model: str = "scripted-fake"):
        self.script = list(script)
        self.model = model
        self.requests: list[dict] = []
        self.sdk_version = None
        self._n = 0

    def new_history(self, user_text: str) -> list:
        return [{"role": "user", "text": user_text}]

    def append_reply(self, history: list, reply: LLMReply) -> None:
        history.append({"role": "model", "record": copy.deepcopy(reply.record)})

    def append_tool_results(self, history: list, results: list[tuple[ToolCall, dict]]) -> None:
        history.append({"role": "tool", "results": [{"call_id": c.call_id, "name": c.name, "result": copy.deepcopy(r)}
                                                    for c, r in results]})

    def generate(self, system_text: str, history: list, tools: list[dict], timeout_s: float | None = None) -> LLMReply:
        self.requests.append({"system": system_text, "history": copy.deepcopy(history), "tools": copy.deepcopy(tools),
                              "timeout_s": timeout_s})
        if not self.script:
            raise LLMError("malformed", "scripted fake: no scripted reply left")
        step = self.script.pop(0)
        if callable(step) and not isinstance(step, Exception):
            step = step(history)
        if isinstance(step, LLMError):
            raise step
        if isinstance(step, Exception):
            raise LLMError("service", f"{type(step).__name__}: {step}")
        self._n += 1
        if step.get("malformed"):
            raise LLMError("malformed", "scripted fake: malformed reply")
        calls = []
        pairs = step.get("calls") or ([step["call"]] if "call" in step else [])
        for j, (name, args) in enumerate(pairs):
            calls.append(ToolCall(call_id=f"fake-{self._n}-{j}", name=name, args=args))
        text = step.get("final", step.get("text", ""))
        record = {"role": "model", "text": text,
                  "function_calls": [{"id": c.call_id, "name": c.name, "args": c.args} for c in calls]}
        usage = {"prompt_token_count": 0, "candidates_token_count": 0, "total_token_count": 0}
        return LLMReply(text=text, tool_calls=calls, finish_reason="STOP", usage=usage, record=record,
                        native=record, model=self.model, elapsed_s=0.0)


def last_tool_result(history: list) -> dict | None:
    """Helper for scripted tests: the most recent tool result in a fake-client history."""
    for item in reversed(history):
        if item.get("role") == "tool":
            return item["results"][-1]["result"]
    return None


def json_dumps(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str)


ClientFactory = Callable[[], Any]
