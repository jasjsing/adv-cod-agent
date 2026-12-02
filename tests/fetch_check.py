"""Fetch a problem URL and report what happened. Run: python -m tests.fetch_check <url>"""
import sys
import urllib.error
import urllib.request

from agent.problem import UA, load_problem

URL = sys.argv[1] if len(sys.argv) > 1 else "https://codeforces.com/contest/2292/problem/E"


def main() -> None:
    try:
        req = urllib.request.Request(URL, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", "replace")
        print("HTTP", r.status, "| bytes:", len(body))
        print("has problem-statement:", "problem-statement" in body)
        print("title tag:", body[body.find("<title>"):body.find("</title>") + 8][:120])
    except urllib.error.HTTPError as e:
        print("HTTPError", e.code, e.reason)
    except Exception as e:  # noqa: BLE001
        print("fetch error:", type(e).__name__, e)
    try:
        p = load_problem(URL)
        print("parsed:", p.title, "| samples:", len(p.samples), "| stmt chars:", len(p.statement))
    except Exception as e:  # noqa: BLE001
        print("parse error:", type(e).__name__, e)


if __name__ == "__main__":
    main()
