"""Tips store: local tips.md + remote README from the Coding repo (cached)."""
import datetime
import urllib.request

from .config import CONFIG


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


def load_local() -> str:
    if CONFIG.tips_file.exists():
        return CONFIG.tips_file.read_text(encoding="utf-8")
    return ""


def add_tip(tip: str) -> None:
    CONFIG.tips_file.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    with CONFIG.tips_file.open("a", encoding="utf-8") as f:
        f.write(f"\n- ({stamp}) {tip.strip()}\n")


def all_tips(refresh: bool = False) -> str:
    remote = refresh_remote() if refresh or not CONFIG.tips_remote_cache.exists() else \
        CONFIG.tips_remote_cache.read_text(encoding="utf-8")
    local = load_local()
    return (
        "## Tips from the user's Coding repo README\n" + remote.strip()
        + "\n\n## Tips added during chat\n" + local.strip()
    ).strip()
