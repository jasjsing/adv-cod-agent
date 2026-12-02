"""Secret access. Values are never logged; use mask() for any display.

Lookup order for a secret named <name>:
  1. special name "qgenie_config": the apiKey already stored in ~/.qgenie/config.json
     (same source the personal-eng-agent uses)
  2. environment variable <NAME> mapped below (e.g. QGENIE_API_KEY), loaded from .env
"""
from __future__ import annotations

import json
import os
from pathlib import Path

QGENIE_CONFIG = Path.home() / ".qgenie" / "config.json"

_ENV_NAMES = {
    "qgenie_config": "QGENIE_API_KEY",
    "qgenie": "QGENIE_API_KEY",
}


class SecretError(RuntimeError):
    pass


def mask(value: str) -> str:
    """Safe representation for logs: length + last 2 chars only."""
    if not value:
        return "<empty>"
    return f"<{len(value)} chars, ...{value[-2:]}>" if len(value) > 8 else "<set>"


def _from_qgenie_config() -> str:
    try:
        data = json.loads(QGENIE_CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    for m in data.get("models", []):
        if m.get("provider") == "qgenie" and m.get("apiKey"):
            return str(m["apiKey"])
    return ""


class Secrets:
    def __init__(self) -> None:
        self._cache: dict[str, str] = {}

    def get(self, name: str) -> str:
        if name in self._cache:
            return self._cache[name]
        value = _from_qgenie_config() if name == "qgenie_config" else ""
        if not value:
            env = _ENV_NAMES.get(name, name.upper())
            value = os.environ.get(env, "").strip()
        if not value:
            raise SecretError(
                f"secret '{name}' not found in ~/.qgenie/config.json or env var "
                f"{_ENV_NAMES.get(name, name.upper())}")
        self._cache[name] = value
        return value
