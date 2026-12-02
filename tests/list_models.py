"""List models available on QGenie. Run: python -m tests.list_models"""
from agent.llm import get_llm


def main() -> None:
    llm = get_llm()
    resp = llm._c().get_available_models()
    data = getattr(resp, "data", None) or getattr(resp, "models", None) or resp
    try:
        for m in data:
            print(getattr(m, "id", None) or getattr(m, "name", None) or m)
    except TypeError:
        print(str(resp)[:2000])


if __name__ == "__main__":
    main()
