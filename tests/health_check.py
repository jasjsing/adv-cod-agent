"""One tiny real chat call to QGenie. Run: python -m tests.health_check

Prints only a masked key summary, never the key itself.
"""
from agent.llm import get_llm
from agent.secrets import Secrets, mask


def main() -> None:
    try:
        print("key:", mask(Secrets().get("qgenie_config")))
    except Exception as e:  # noqa: BLE001
        print("key lookup failed:", e)
        return
    ok, msg = get_llm().health()
    print("health:", "OK" if ok else "FAILED", "-", msg)


if __name__ == "__main__":
    main()
