# Local tips (appended by /tip in the chat)

- Sorted input: try binary search, prefix/suffix sums, two pointers.
- Distributing n things among m people: try binary search on the answer, then DP (iterative or recursive).
- Prefix hashing helps when matching prefixes in arrays.
- Check constraints: they often signal whether DP or greedy is the intended solution.
- The simplest solution is often accepted; do not over-optimize.
- (CF 2292E "Blush") BINARY SEARCH ON THE ANSWER when the process is monotone: if the game can last r rounds, it can last r-1 rounds. Do not simulate with a greedy rule (greedy "compliment when speed >= 4" failed the sample). Instead binary search r and write a feasibility check ok(r). See solutions/cf_2292E.cpp.
  - Problem size hint: "the game ends no later than round 30(k+1)" gives the binary search upper bound hi = 30*(k+1)+1.
  - Feasibility: split r rounds into m = min(k+1, r) segments (a compliment resets Aubrey's speed to 2, so each segment restarts the doubling). Spread rounds as evenly as possible (q or q+1 per segment), because doubling inside a segment is exponential, so many short segments beat one long one.
  - Why the cap of 50: Sunny's maximum position is about a + 30*(k+1)*x = 3.0e13, below 2^45. A segment of length >= 50 lets Aubrey travel about 2^50 = 1.1e15 steps, which always passes Sunny, so r is infeasible. It also keeps 1LL << q from overflowing.
  - Only check the endpoints (first and last segment of each kind), because the gap Sunny minus Aubrey is linear in the segment index, so its minimum is at an endpoint.
  - General rule: when a "choose when to use a limited resource" problem has greedy rules that keep failing, look for a monotone answer (rounds, length, time) and binary search it with a closed-form check. Also when values double, bound the exponent by log2 of the maximum position to avoid overflow.
