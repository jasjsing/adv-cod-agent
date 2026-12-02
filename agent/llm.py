"""Minimal OpenAI-compatible chat client (stdlib only)."""
import json
import ssl
import urllib.error
import urllib.request

from .config import CONFIG


class LLMError(RuntimeError):
    pass


def chat(messages: list[dict], temperature: float = 0.2) -> str:
    """Send messages to the configured endpoint and return the assistant text."""
    url = CONFIG.llm_base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json", **CONFIG.llm_extra_headers}
    if CONFIG.llm_api_key:
        headers["Authorization"] = f"Bearer {CONFIG.llm_api_key}"

    body = json.dumps(
        {"model": CONFIG.llm_model, "messages": messages, "temperature": temperature}
    ).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")

    ctx = None
    if not CONFIG.llm_verify_ssl:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(req, timeout=CONFIG.llm_timeout, context=ctx) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise LLMError(f"LLM HTTP {e.code}: {detail}") from e
    except urllib.error.URLError as e:
        raise LLMError(f"Cannot reach LLM at {url}: {e.reason}") from e

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        raise LLMError(f"Unexpected LLM response: {str(data)[:500]}") from e
