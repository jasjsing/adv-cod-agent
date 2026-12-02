"""QGenie chat client (uses the installed qgenie-sdk)."""
from .config import CONFIG


class LLMError(RuntimeError):
    pass


_client = None


def _get_client():
    global _client
    if _client is None:
        try:
            from qgenie import QGenieClient
        except ImportError as e:
            raise LLMError("qgenie-sdk is not installed (pip install qgenie-sdk).") from e
        if not CONFIG.qgenie_api_key:
            raise LLMError("QGENIE_API_KEY is not set. Put it in .env or the environment.")
        kwargs = {
            "api_key": CONFIG.qgenie_api_key,
            "timeout": CONFIG.llm_timeout,
            "max_retries": 2,
        }
        if CONFIG.qgenie_endpoint:
            kwargs["endpoint"] = CONFIG.qgenie_endpoint
        try:
            _client = QGenieClient(**kwargs)
        except Exception as e:
            raise LLMError(f"Could not create QGenie client: {e}") from e
    return _client


def chat(messages: list[dict], temperature: float = 0.2) -> str:
    """Send messages to QGenie and return the assistant text."""
    client = _get_client()
    kwargs = {"messages": messages, "temperature": temperature}
    if CONFIG.qgenie_model:
        kwargs["model"] = CONFIG.qgenie_model
    try:
        resp = client.chat(**kwargs)
    except Exception as e:
        raise LLMError(f"QGenie call failed: {e}") from e
    try:
        return resp.choices[0].message.content
    except (AttributeError, IndexError, TypeError) as e:
        raise LLMError(f"Unexpected QGenie response: {str(resp)[:500]}") from e
