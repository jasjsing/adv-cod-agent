"""Record a user-verified solution in history so similar future problems retrieve it.
Run: python -m tests.learn_verified
"""
from agent import history
from agent.problem import load_problem

URL = "https://codeforces.com/contest/2292/problem/E"
APPROACH = (
    "Binary search on number of rounds r (monotone: lasting r rounds implies r-1). Upper bound "
    "30*(k+1)+1 from the statement. ok(r): split r into m=min(k+1,r) segments of q or q+1 rounds "
    "(a compliment resets speed, so many short segments beat one long one since doubling is "
    "exponential). Reject if a segment length >= 50 (Aubrey travels ~2^50 > max Sunny position "
    "~3e13; also avoids 1LL<<q overflow). Check only endpoints of each segment group because the "
    "gap is linear. Greedy simulation failed. Answer = a + r*x. See solutions/cf_2292E.cpp."
)


def main() -> None:
    p = load_problem(URL)
    history.record(p.slug, p.title, p.statement, APPROACH, ok=True, attempts=0)
    print("recorded", p.slug)
    print("retrievable for same problem text:",
          [r["slug"] for r in history.similar(p.title, p.statement, exclude_slug="")])


if __name__ == "__main__":
    main()
