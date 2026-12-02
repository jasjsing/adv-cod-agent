"""Smoke test: parsers + compiler + sample runner (no LLM needed).

Run from the repo root:  python -m tests.smoke_test
"""
from agent.compiler import compile_cpp, detect_compiler, outputs_match, run_exe
from agent.config import CONFIG
from agent.problem import load_problem

CPP = r"""#include <bits/stdc++.h>
using namespace std;
int main() {
    int w;
    cin >> w;
    cout << ((w > 2 && w % 2 == 0) ? "YES" : "NO") << endl;
}
"""


def main() -> None:
    print("compiler:", detect_compiler())

    p = load_problem("https://codeforces.com/problemset/problem/4/A")
    print("CF :", p.title, "|", p.slug, "|", p.samples)
    print(p.statement[:300], "\n")

    q = load_problem("https://atcoder.jp/contests/abc485/tasks/abc485_a")
    print("ATC:", q.title, "|", q.slug, "|", q.samples)
    print(q.statement[:300], "\n")

    CONFIG.work_dir.mkdir(exist_ok=True)
    CONFIG.build_dir.mkdir(parents=True, exist_ok=True)
    src = CONFIG.work_dir / "smoke.cpp"
    exe = CONFIG.build_dir / "smoke.exe"
    src.write_text(CPP, encoding="utf-8")
    ok, log = compile_cpp(src, exe)
    print("compile ok:", ok, "\n", log[-400:])
    if ok:
        print("run:", run_exe(exe, "8\n"))
    print("match:", outputs_match("YES\n", "YES"))


if __name__ == "__main__":
    main()
