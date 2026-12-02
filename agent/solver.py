"""Solve loop: LLM drafts C++ -> compile -> run samples -> feed failures back -> retry."""
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import llm, tips
from .compiler import compile_cpp, outputs_match, run_exe
from .config import CONFIG
from .problem import Problem

SYSTEM_PROMPT = """You are an expert competitive programmer writing C++17 solutions.
Rules:
- Read from standard input, write to standard output. No prompts or debug output.
- Use fast I/O (ios::sync_with_stdio(false); cin.tie(nullptr);).
- Respect the constraints: choose an algorithm that fits the time limit.
- The user keeps personal tips/patterns (below). If one applies to this problem, use it.
- First give a brief reasoning (key idea, complexity, which tip applied if any),
  then the COMPLETE program in a single ```cpp code block.

User's tips and patterns:
{tips}
"""


@dataclass
class SolveResult:
    ok: bool
    code: str = ""
    path: Path | None = None
    explanation: str = ""
    log: list = field(default_factory=list)


def extract_code(text: str) -> str:
    blocks = re.findall(r"```(?:cpp|c\+\+|cc)?\s*\n(.*?)```", text, re.S)
    return blocks[-1].strip() if blocks else ""


def _test_samples(problem: Problem, exe: Path) -> list[str]:
    """Return list of failure descriptions (empty = all samples passed)."""
    failures = []
    for i, (inp, expected) in enumerate(problem.samples, 1):
        status, out, err = run_exe(exe, inp if inp.endswith("\n") else inp + "\n")
        if status != "OK":
            failures.append(f"Sample {i}: {status}\nInput:\n{inp}\nError:\n{err[:800]}")
        elif not outputs_match(out, expected):
            failures.append(
                f"Sample {i}: WRONG ANSWER\nInput:\n{inp}\nExpected:\n{expected}\nGot:\n{out[:800]}"
            )
    return failures


def solve(problem: Problem, notes: str = "", on_status=print) -> SolveResult:
    """Run the full loop. `notes` are extra per-problem hints from the user."""
    CONFIG.work_dir.mkdir(parents=True, exist_ok=True)
    CONFIG.build_dir.mkdir(parents=True, exist_ok=True)
    CONFIG.solutions_dir.mkdir(parents=True, exist_ok=True)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(tips=tips.all_tips())},
        {"role": "user", "content": problem.as_prompt()
         + (f"\n\nExtra hints from the user:\n{notes}" if notes else "")},
    ]
    result = SolveResult(ok=False)
    src = CONFIG.work_dir / f"{problem.slug}.cpp"
    exe = CONFIG.build_dir / f"{problem.slug}.exe"

    for attempt in range(1, CONFIG.max_attempts + 1):
        on_status(f"[attempt {attempt}/{CONFIG.max_attempts}] asking LLM...")
        reply = llm.chat(messages)
        messages.append({"role": "assistant", "content": reply})
        code = extract_code(reply)
        result.explanation = re.split(r"```", reply)[0].strip()
        if not code:
            messages.append({"role": "user", "content": "No ```cpp block found. Reply with the full program."})
            result.log.append("no code block")
            continue
        result.code = code
        src.write_text(code, encoding="utf-8")

        on_status("compiling...")
        ok, clog = compile_cpp(src, exe)
        if not ok:
            on_status("compile error, retrying")
            result.log.append(f"compile error:\n{clog[:600]}")
            messages.append({"role": "user", "content": f"Compilation failed:\n{clog[:2000]}\nFix it and send the full program."})
            continue

        if not problem.samples:
            on_status("compiled OK (no samples to test).")
            result.ok = True
            break
        on_status(f"running {len(problem.samples)} sample(s)...")
        failures = _test_samples(problem, exe)
        if not failures:
            on_status("all samples passed.")
            result.ok = True
            break
        on_status(f"{len(failures)} sample(s) failed, retrying")
        result.log.append("\n\n".join(failures))
        messages.append({"role": "user", "content": "Your program failed:\n\n" + "\n\n".join(failures)
                         + "\n\nRe-think the approach and send the full corrected program."})

    if result.code:
        out = CONFIG.solutions_dir / f"{problem.slug}.cpp"
        out.write_text(result.code, encoding="utf-8")
        result.path = out
    return result
