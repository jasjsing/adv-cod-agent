"""Tips store: local tips.md + remote README from the Coding repo (cached, auto-refreshed weekly)."""
import datetime
import difflib
import time
import urllib.request

from .config import CONFIG


def cache_age_days() -> float | None:
    p = CONFIG.tips_remote_cache
    if not p.exists():
        return None
    return (time.time() - p.stat().st_mtime) / 86400


def is_stale() -> bool:
    age = cache_age_days()
    return age is None or age >= CONFIG.tips_refresh_days


def refresh_remote() -> str:
    """Download the remote README and cache it. Falls back to the cache on failure."""
    try:
        req = urllib.request.Request(
            CONFIG.tips_repo_readme_url, headers={"User-Agent": "adv-cod-agent"}
        )
        with urllib.request.urlopen(req, timeout=20) as r:
            text = r.read().decode("utf-8", "replace")
        CONFIG.tips_remote_cache.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.tips_remote_cache.write_text(text, encoding="utf-8")
        return text
    except Exception:
        if CONFIG.tips_remote_cache.exists():
            return CONFIG.tips_remote_cache.read_text(encoding="utf-8")
        return ""


def refresh_with_diff() -> list[str]:
    """Refresh and return the list of newly added lines (empty if none/failed)."""
    old = CONFIG.tips_remote_cache.read_text(encoding="utf-8") if CONFIG.tips_remote_cache.exists() else ""
    new = refresh_remote()
    added = [
        l[1:].strip() for l in difflib.ndiff(old.splitlines(), new.splitlines())
        if l.startswith("+ ") and l[1:].strip()
    ]
    return added


def auto_refresh_if_stale() -> list[str] | None:
    """Weekly check. Returns new lines if a refresh happened, else None."""
    if is_stale():
        return refresh_with_diff()
    return None


def load_local() -> str:
    if CONFIG.tips_file.exists():
        return CONFIG.tips_file.read_text(encoding="utf-8")
    return ""


def add_tip(tip: str) -> None:
    CONFIG.tips_file.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    with CONFIG.tips_file.open("a", encoding="utf-8") as f:
        f.write(f"\n- ({stamp}) {tip.strip()}\n")


def all_tips() -> str:
    auto_refresh_if_stale()
    remote = CONFIG.tips_remote_cache.read_text(encoding="utf-8") if CONFIG.tips_remote_cache.exists() else ""
    local = load_local()
    return (
        "## Tips from the user's Coding repo README\n" + remote.strip()
        + "\n\n## Tips added during chat\n" + local.strip()
    ).strip()
