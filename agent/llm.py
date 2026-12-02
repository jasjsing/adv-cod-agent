"""QGenie LLM client wrapper (qgenie-sdk 0.2.4).

Rules:
  - never use ping() (the /echo endpoint hangs); health = tiny chat()
  - Pro is a reasoning model: keep max_tokens large, reasoning eats budget first
  - TLS: the SDK defaults to verify=False. We always pass verify=True or a CA bundle path.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from .config import CONFIG
from .secrets import Secrets
from .tls import ca_bundle


class LLMError(RuntimeError):
    """Message never contains the API key."""


@dataclass
class Reply:
    text: str
    model: str
    finish_reason: str
    reasoning_chars: int
    prompt_tokens: int
    completion_tokens: int
    seconds: float


def _get(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


class LLM:
    def __init__(self) -> None:
        self.endpoint = CONFIG.qgenie_endpoint or "https://qgenie-chat.qualcomm.com"
        self.primary = CONFIG.qgenie_model or "Pro"
        self.fallback = CONFIG.qgenie_fallback_model
        self.max_tokens = CONFIG.llm_max_tokens
        self.timeout = CONFIG.llm_timeout
        # Always a verifying value: explicit bundle, else certifi + Windows trust store.
        self.verify: bool | str = CONFIG.ca_bundle or ""
        self.tls_note = "configured bundle" if self.verify else ""
        if not self.verify:
            try:
                self.verify = ca_bundle(CONFIG.work_dir / "ca-bundle.pem")
                self.tls_note = "certifi+windows bundle"
            except Exception as e:  # noqa: BLE001
                self.verify = True
                self.tls_note = f"certifi only (bundle build failed: {e})"
        self._secrets = Secrets()
        self._client: Any = None

    def _c(self) -> Any:
        if self._client is None:
            try:
                from qgenie import QGenieClient  # noqa: PLC0415
            except ImportError as e:
                raise LLMError("qgenie-sdk is not installed: pip install qgenie-sdk") from e
            try:
                key = self._secrets.get("qgenie_config")
            except Exception as e:  # noqa: BLE001
                raise LLMError(f"LLM api key unavailable: {e}") from e
            self._client = QGenieClient(endpoint=self.endpoint, api_key=key, max_retries=2,
                                        timeout=self.timeout, verify=self.verify)
        return self._client

    def chat(self, messages: list[dict[str, str]], *, max_tokens: int | None = None,
             temperature: float = 0.2, reasoning_effort: str | None = "low",
             model: str | None = None) -> Reply:
        """Default reasoning_effort="low" so Pro doesn't spend its whole budget reasoning.
        An empty reply cut off by length is retried once with double the budget."""
        try:
            return self._chat(messages, max_tokens=max_tokens, temperature=temperature,
                              reasoning_effort=reasoning_effort, model=model)
        except LLMError as e:
            if "no content" not in str(e) or "length" not in str(e):
                raise
            budget = 2 * (max_tokens or self.max_tokens)
            return self._chat(messages, max_tokens=budget, temperature=temperature,
                              reasoning_effort="low", model=model)

    def _chat(self, messages: list[dict[str, str]], *, max_tokens: int | None,
              temperature: float, reasoning_effort: str | None,
              model: str | None) -> Reply:
        from qgenie import ChatMessage  # noqa: PLC0415
        msgs = [ChatMessage(role=m["role"], content=m["content"]) for m in messages]
        models = [model] if model else [m for m in (self.primary, self.fallback) if m]
        last: Exception | None = None
        for mdl in models:
            t0 = time.monotonic()
            try:
                r = self._c().chat(messages=msgs, model=mdl,
                                   max_tokens=max_tokens or self.max_tokens,
                                   temperature=temperature, reasoning_effort=reasoning_effort)
            except LLMError:
                raise
            except Exception as e:  # noqa: BLE001 - SDK raises QGenie*Exception / httpx errors
                last = e
                continue
            choice = (_get(r, "choices") or [None])[0]
            msg = _get(choice, "message")
            text = (_get(msg, "content") or "").strip()
            finish = str(_get(choice, "finish_reason") or "")
            usage = _get(r, "usage")
            reply = Reply(text, mdl, finish, len(_get(msg, "reasoning_content") or ""),
                          int(_get(usage, "prompt_tokens") or 0),
                          int(_get(usage, "completion_tokens") or 0),
                          round(time.monotonic() - t0, 1))
            if not text:
                raise LLMError(f"{mdl} returned no content (finish_reason={finish or '?'}, "
                               f"reasoning {reply.reasoning_chars} chars); raise max_tokens")
            return reply
        raise LLMError(f"all models failed ({', '.join(models)}): "
                       f"{type(last).__name__}: {str(last)[:300]}")

    def ask(self, system: str, user: str, **kw: Any) -> str:
        return self.chat([{"role": "system", "content": system},
                          {"role": "user", "content": user}], **kw).text

    def health(self) -> tuple[bool, str]:
        try:
            r = self.chat([{"role": "user", "content": "Reply with the single word OK."}],
                          max_tokens=400, temperature=0)
        except LLMError as e:
            return False, str(e)
        return True, (f"chat {r.model} ok in {r.seconds}s ('{r.text[:20]}', reasoning "
                      f"{r.reasoning_chars} chars); tls verified via {self.tls_note}")


_llm: LLM | None = None


def get_llm() -> LLM:
    global _llm
    if _llm is None:
        _llm = LLM()
    return _llm


def chat(messages: list[dict], temperature: float = 0.2) -> str:
    """Convenience used by solver.py: returns just the reply text."""
    return get_llm().chat(messages, temperature=temperature).text
