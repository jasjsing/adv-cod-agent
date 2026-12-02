"""Checks the weekly tips refresh and the QGenie error path (no API key needed).

Run from the repo root:  python -m tests.tips_llm_check
"""
from agent import llm, tips


def main() -> None:
    print("stale before:", tips.is_stale())
    added = tips.auto_refresh_if_stale()
    print("new lines on refresh:", None if added is None else len(added))
    print("stale after:", tips.is_stale(), "| age (days):", round(tips.cache_age_days() or -1, 4))
    print("tips preview:", tips.all_tips()[:200].replace("\n", " | "))
    try:
        llm.chat([{"role": "user", "content": "hi"}])
        print("LLM replied (key is configured).")
    except Exception as e:
        print("LLM error path:", type(e).__name__, "-", e)


if __name__ == "__main__":
    main()
