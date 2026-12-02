"""Print the parsed problem exactly as sent to the LLM. Run: python -m tests.show_problem <url>"""
import sys

from agent.problem import load_problem

URL = sys.argv[1] if len(sys.argv) > 1 else "https://codeforces.com/contest/2292/problem/E"


def main() -> None:
    p = load_problem(URL)
    print(p.as_prompt())
    print("\n--- samples (repr) ---")
    for i, o in p.samples:
        print(repr(i), "->", repr(o))


if __name__ == "__main__":
    main()
