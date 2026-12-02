"""Solve history: JSONL log + keyword-overlap retrieval of similar past problems."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from .config import CONFIG

HISTORY_FILE: Path = CONFIG.history_file

_STOP = set("the a an of to in and or is are for that this with on be as by it at from you your "
            "each given input output test case cases print integer integers number numbers "
            "sample following line lines first second".split())


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in _STOP}


def record(slug: str, title: str, statement: str, approach: str, ok: bool, attempts: int) -> None:
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "ts": time.strftime("%Y-%m-%d %H:%M"),
        "slug": slug, "title": title, "ok": ok, "attempts": attempts,
        "approach": approach.strip()[:1200],
        "keywords": sorted(_tokens(title + " " + statement))[:80],
    }
    with HISTORY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _load() -> list[dict]:
    if not HISTORY_FILE.exists():
        return []
    rows = []
    for line in HISTORY_FILE.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    return rows


def similar(title: str, statement: str, exclude_slug: str = "", k: int = 3) -> list[dict]:
    q = _tokens(title + " " + statement)
    scored = []
    for r in _load():
        if r["slug"] == exclude_slug or not r.get("ok"):
            continue
        kw = set(r.get("keywords", []))
        if not kw or not q:
            continue
        score = len(q & kw) / len(q | kw)
        if score > 0.08:
            scored.append((score, r))
    scored.sort(key=lambda x: -x[0])
    return [r for _, r in scored[:k]]


def format_for_prompt(rows: list[dict]) -> str:
    if not rows:
        return "(no similar solved problems yet)"
    return "\n".join(f"- {r['title']} ({r['slug']}): {r['approach']}" for r in rows)
