"""Compile a saved solution and run it on the problem's samples.
Run: python -m tests.verify_solution <solution.cpp> <problem-url>
"""
import sys
from pathlib import Path

from agent.compiler import compile_cpp, outputs_match, run_exe
from agent.config import CONFIG
from agent.problem import load_problem


def main() -> None:
    src = Path(sys.argv[1])
    p = load_problem(sys.argv[2])
    CONFIG.build_dir.mkdir(parents=True, exist_ok=True)
    exe = CONFIG.build_dir / (src.stem + "_verify.exe")
    ok, log = compile_cpp(src, exe)
    print("compile:", ok, log[-300:] if not ok else "")
    if not ok:
        return
    for i, (inp, exp) in enumerate(p.samples, 1):
        status, out, err = run_exe(exe, inp + "\n")
        print(f"sample {i}:", status, "MATCH" if outputs_match(out, exp) else "MISMATCH")

    # Check the "why 50" claim: max Sunny position vs 2^50
    a, x, k = 10**9, 10**4, 10**8
    max_sunny = a + 30 * (k + 1) * x
    print("max Sunny position:", max_sunny, "| 2^45 =", 2**45, "| 2^50 =", 2**50,
          "| max < 2^50:", max_sunny < 2**50)


if __name__ == "__main__":
    main()
