"""Interactive chat for adv-cod-agent.

Usage:
    python main.py                 # interactive chat
    python main.py <url>           # solve a single problem and exit
"""
import sys

from agent import tips
from agent.compiler import detect_compiler
from agent.config import CONFIG
from agent.llm import LLMError
from agent.problem import load_problem
from agent.solver import solve
from agent import reviewer

HELP = """Commands:
  /solve <url|text>  Solve a Codeforces/AtCoder URL or pasted statement
  /hint <text>       One-off hint applied to the next solve
  /tip <text>        Save a permanent tip (stored in tips/tips.md)
  /tips              Show all tips currently used
  /refresh           Re-download tips from the Coding repo README
  /multi             Paste a multi-line statement, finish with a line containing only END
  /review <url|text> Give a problem + YOUR code; the agent compiles, tests and reviews it
                     (then paste code ending with END, or type FILE <path>)
  /help, /quit
Anything else you type is treated as a problem URL or statement."""


def read_multiline() -> str:
    print("Paste statement, then a line with only END:")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def read_code() -> str:
    print("Paste your C++ code, then a line with only END (or type FILE <path>):")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        if not lines and line.strip().upper().startswith("FILE "):
            from pathlib import Path
            return Path(line.strip()[5:].strip().strip('"')).read_text(encoding="utf-8")
        lines.append(line)
    return "\n".join(lines)


def run_review(arg: str) -> None:
    try:
        problem = load_problem(arg)
    except Exception as e:
        print(f"Could not load problem: {e}")
        return
    print(f"Problem: {problem.title}  ({len(problem.samples)} sample(s))")
    code = read_code()
    if not code.strip():
        print("No code given.")
        return
    try:
        res = reviewer.review(problem, code)
    except Exception as e:
        print(f"Error: {e}")
        return
    print("\nCompiled:", "yes" if res.compiled else "NO\n" + res.compile_log[:800])
    for l in res.sample_report:
        print(l)
    print("\n" + res.review)
    if res.compiled and res.samples_ok is not False:
        ans = input("\nSave this as a learned solution in history? (y/N) ").strip().lower()
        if ans == "y":
            print("Saved:", reviewer.learn(problem, res, code))


def run_solve(arg: str, hints: list[str]) -> None:
    try:
        problem = load_problem(arg)
    except Exception as e:
        print(f"Could not load problem: {e}")
        return
    print(f"Problem: {problem.title}  ({len(problem.samples)} sample(s))")
    try:
        res = solve(problem, notes="\n".join(hints))
    except LLMError as e:
        print(f"LLM error: {e}")
        return
    except Exception as e:
        print(f"Error: {e}")
        return
    print("\n" + (res.explanation or ""))
    if res.code:
        print("\n```cpp\n" + res.code + "\n```")
        print(f"\nSaved: {res.path}")
    print("RESULT:", "PASSED samples" if res.ok else "NOT verified (see log above / try /hint)")
    hints.clear()


def main() -> None:
    try:
        c = detect_compiler()
        print(f"Compiler: {c['kind']}")
    except RuntimeError as e:
        print(f"Warning: {e}")
    from agent.secrets import Secrets, mask
    try:
        key_note = f"key {mask(Secrets().get('qgenie_config'))}"
    except Exception:  # noqa: BLE001
        key_note = "NO API KEY FOUND (~/.qgenie/config.json or QGENIE_API_KEY)"
    print(f"LLM: QGenie model {CONFIG.qgenie_model or 'Pro'}, {key_note}")
    new_lines = tips.auto_refresh_if_stale()
    if new_lines is not None:
        print(f"Weekly tips check done: {len(new_lines)} new/changed line(s) in the Coding repo README.")
        for l in new_lines[:15]:
            print("  +", l)
    print("Type /help for commands.\n")

    if len(sys.argv) > 1:
        run_solve(sys.argv[1], [])
        return

    hints: list[str] = []
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        cmd, _, arg = line.partition(" ")
        arg = arg.strip()
        if cmd in ("/quit", "/exit"):
            break
        elif cmd == "/help":
            print(HELP)
        elif cmd == "/tip" and arg:
            tips.add_tip(arg)
            print("Tip saved.")
        elif cmd == "/tips":
            print(tips.all_tips())
        elif cmd == "/refresh":
            added = tips.refresh_with_diff()
            print(f"Refreshed. {len(added)} new/changed line(s).")
            for l in added[:15]:
                print("  +", l)
        elif cmd == "/hint" and arg:
            hints.append(arg)
            print("Hint noted for next solve.")
        elif cmd == "/multi":
            run_solve(read_multiline(), hints)
        elif cmd == "/review" and arg:
            run_review(arg)
        elif cmd == "/solve" and arg:
            run_solve(arg, hints)
        elif cmd.startswith("/"):
            print("Unknown or incomplete command. /help")
        else:
            run_solve(line, hints)


if __name__ == "__main__":
    main()
