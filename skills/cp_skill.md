# Competitive programming solving skill

Follow this order for every problem. Keep the reasoning short and decisive.

1. **Restate** the task in one line: input, output, what is optimized or counted.
2. **Constraints first.** n up to 2e5 means O(n log n) or better. n up to 5000 allows O(n^2). n up to 20 suggests bitmask or brute force. Pick the complexity before the idea.
3. **Check the user's tips** (binary search on the answer, prefix sums, two pointers, DP with skip/select, rolling hash, greedy vs DP from the constraints). Name the tip you are applying, or say none applies.
4. **Check similar solved problems** from history and reuse their approach if the structure matches.
5. **Small cases by hand.** Verify the idea against the sample before writing code.
6. **Write the code:** C++17, fast I/O, `long long` where sums or products can exceed 2^31, multi-test input handled if the statement says t test cases.
7. **After a failure:** compare expected vs got on the sample, find the first differing case, fix the idea, not only the symptom.

Common traps: off-by-one in ranges, overflow, forgetting to reset per-test state, reading input in the wrong order, 1-indexed vs 0-indexed.
