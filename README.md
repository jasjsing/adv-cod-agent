# adv-cod-agent

An interactive LLM agent that solves competitive programming problems in C++.

Give it a Codeforces or AtCoder URL (or paste a statement). It drafts a solution using your personal tips, compiles it, runs the sample tests, and retries with the failure feedback until the samples pass.

## How it works

1. **Input:** a Codeforces/AtCoder URL, or a pasted statement.
2. **Tips:** loaded from your Coding repo README (https://github.com/Jasjot784/Coding) plus `tips/tips.md`, which you extend from the chat with `/tip`. The README is re-checked automatically whenever the cache is older than 7 days (`TIPS_REFRESH_DAYS`), and new lines are shown at startup.
3. **Solve loop:** LLM draft, compile, run samples, feed errors back, retry (up to `MAX_ATTEMPTS`).
4. **Output:** the final code is saved to `solutions/<problem>.cpp`.

## Setup

1. Python 3.10+ (no third-party packages needed).
2. A C++ compiler: g++/clang++ on PATH, or Visual Studio Build Tools (auto-detected via `vswhere`).
3. `qgenie-sdk` installed (`pip install qgenie-sdk`). The API key is read from `~/.qgenie/config.json` (same as the QGenie extension), or from `QGENIE_API_KEY` in `.env` as a fallback. Model defaults to `Pro`. QGenie is the only supported LLM for now.

## Usage

```
python main.py                 # interactive chat
python main.py <url>           # solve one problem and exit
```

Chat commands:

| Command | Purpose |
|---|---|
| `/solve <url or text>` | Solve a problem (plain input works too) |
| `/multi` | Paste a multi-line statement, end with `END` |
| `/hint <text>` | One-off hint for the next solve |
| `/review <url or text>` | Give a problem plus YOUR code (paste, end with `END`, or `FILE <path>`). It compiles, runs the samples, and the LLM reviews correctness, complexity and edge cases. You can then save it to history. |
| `/tip <text>` | Save a permanent tip |
| `/tips` | Show the tips in use |
| `/refresh` | Re-download the Coding repo README |

## Notes

- Executables are built in a local temp dir (`BUILD_DIR`), because network shares often block running binaries.
- Verify the setup without an LLM: `python -m tests.smoke_test`
- Verify the LLM connection (one tiny chat call): `python -m tests.health_check`
- Review verdicts are an LLM opinion plus sample results. Passing samples does not prove a solution correct.
- LeetCode is not supported, since it is blocked on the work laptop.
