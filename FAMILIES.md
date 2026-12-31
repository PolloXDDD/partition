# Inputs that defeat every decimal digit stream

The original `fisher_yates_pi_shuffle` runs through i in descending order and uses

```python
d = int(pi_digits[i_pi % len(pi_digits)])
j = d % (i+1)
lst[i], lst[j] = lst[j], lst[i]
```

Each d is a single decimal digit. Consequently **0 ≤ j ≤ 9** even when i is much larger than 9. The next two facts apply to any decimal digit stream, including π and seeded decimal digits. Indices are zero-based.

- The element originally at index 10 finishes among the first ten. It stays in place until i = 10. That step puts it at an index between 0 and 9. It cannot leave those positions afterward.
- For 11 ≤ k < n, the original elements at indices k−1 and k both finish among the first k. At i = k the second enters the first ten and the first is still at k−1. Later swaps are confined to the first k positions.

## G21, a 21-element example

```python
x = [22] + [20]*9 + [3, 5, 20] + [22]*8
```

The partition is **3 + 10 × 20 = 5 + 9 × 22 = 203**. It is unique up to swapping sides. A sum of 203 uses exactly one of the two odd numbers. On the side containing 3, the counts a and b of 20s and 22s satisfy 10a + 11b = 100. Reducing modulo 10 forces b to be a multiple of 10. Only nine 22s exist, so b = 0 and a = 10.

The 3 starts at index 10 and the 5 at index 11. The 3 therefore appears in the first ten and the 5 in the first eleven after every possible shuffle.

- To obtain the side containing 5 and all the 22s, the scan must skip the 3. Before reaching it, the scan can have taken at most nine of that side's ten numbers. At least 5 is still missing, so the scan takes the 3.
- To obtain the side containing 3 and all the 20s, the scan must skip the 5. At most nine 20s can precede it because the first ten positions include the 3. At least 20 is still missing, so the scan takes the 5.

Both alternatives fail. Balancing starts at (202, 204), moves the 3 to reach (205, 201) and moves it back. The state repeats until `Abort safety`.

Case H21 in [cases.py](cases.py) substitutes (1, 3) for (3, 5). The same argument gives target 201. The left sum follows 202 → 182 → 183 → 186 → 206 → 205 → 202, restoring both multisets.

### Why 21 is shortest for failure on every possible decimal stream

This is a stronger condition than failing for one fixed prefix of π. For n ≤ 10 any permutation is attainable by choosing one digit per step. For 11 ≤ n ≤ 20, **any set of ten original positions containing index 10** can be brought to the front.

Reserve the other nine desired elements. At each step from i = n−1 down to 11, choose a slot among the first ten that does not hold a reserved element. Such a slot always exists. Any reserved element already there stays there, and each remaining reserved element enters at its turn. At i = 10 the element at index 10 takes the one remaining free slot. The last nine swaps can freely order those ten elements.

If a solution side has at most nine members, include it among the ten and place it first. If both sides have ten, select the one containing index 10. For that digit sequence the greedy phase succeeds. This argument makes no assumption about which finite strings occur in π.

## I23 and the two-value family

For any integer m ≥ 11 use

```python
x = [m] + [m+1]*(m-1) + [m]*m + [m+1]
```

The m+1 copies of m and the m copies of m+1 each sum to **T = m(m+1)**. Reducing a sum of T modulo m shows that the number of copies of m+1 used must be 0 or m. Each valid side therefore consists of only one value.

Indices m−1 and m have different values. Both must land in the first m positions. The greedy scan accepts all m numbers because each is at most m+1. It has mixed the two values, so it cannot succeed. Balancing starts at T−1 on the left, moves one m to reach T+m−1 and returns it to reach T−1 again.

## J23 and an already sorted family

For every odd m ≥ 11 use

```python
x = [m]*m + [m+2]*m + [2*m]
```

All m copies of m and the 2m sum to **T = m² + 2m**. The other side uses all copies of m+2. The solution is unique. On the side without 2m the count of m must be a multiple of m+2 because m and m+2 are coprime. Only m copies are available, forcing that count to be zero.

The first m positions include an m and an m+2. If the scan has taken only copies of m+2, it still needs at least m+2 and accepts the m. If it has taken only items from the other side, at least two of that side's m+1 items remain and the scan accepts the m+2 because 2m > m+2. The two sides are mixed in either case.

The left sum starts at m². Two moves of m+2 bring it to T+4. It then sends one m to the right and gets it back. For m = 11 the correct target is 143 and the left sum follows 121 → 134 → 147 → 136 → 147.

The proofs rely on a single decimal digit per swap. Python's `random.Random(seed).shuffle` can choose across the full index range, so the obstruction disappears. See [the trials](EXPERIMENTS.md) for how often it succeeds.

## What happens with a full random shuffle?

Consider the two-value family from I23. This calculation models **independent, uniformly random permutations**. Once a Python seed is fixed, its actual sequence is deterministic. The formula is a model for the cost of finding a partition, separate from the measured seed results.

The target is T = m(m+1). Every one of the first m numbers fits because each is at most m+1. A mixture is fatal because a solution must use just one value. Conversely, either monochromatic prefix works.

- If the first m numbers are all m+1, the sum is already T.
- If they are all m, the capacity left is m. The scan skips every m+1 and eventually accepts the last m.

There are $\binom{2m+1}{m}$ equally likely sets of m positions at the start. Exactly one set contains all copies of m+1, and exactly m+1 sets contain only copies of m. The per-attempt success probability and the chance of success within K independent attempts are

$$
p_m = \frac{m+2}{\binom{2m+1}{m}},
\qquad
P(\text{hit by }K) = 1-(1-p_m)^K .
$$

| Number of items | m | Mean attempts to first hit | Attempts for at least 95% success |
|---:|---:|---:|---:|
| 23 | 11 | 104,006 | 311,573 |
| 27 | 13 | 1,337,220 | 4,005,952 |
| 31 | 15 | 17,678,835 | 52,961,056 |
| 41 | 20 | 12,233,133,510 | 36,647,192,862 |

With independent retries until success, the expected attempt count is $1/p_m = \Theta(4^m/m^{3/2})$ by the central binomial coefficient estimate. That grows exponentially in the number of items $n=2m+1$. Each number has $\Theta(\log m)$ bits. For a binary input of length $L=\Theta(m\log m)$ this gives $2^{\Theta(L/\log L)}$ expected attempts, which is superpolynomial in L.

**Scope of the claim.** In the supplied notebook the attempt count and balancing steps are capped. The finite program can return a false negative when a cap is reached. The exponential estimate describes independent uniform retries until success, or the budget needed to maintain a fixed nonzero success probability as n grows. It does not assert exponential running time for a fixed-budget call.

To reproduce the probability and quantile calculations without subtracting nearly equal floating-point numbers, use

```python
from math import ceil, comb, expm1, log, log1p

m, K = 15, 10_000_000
p = (m + 2) / comb(2*m + 1, m)
chance = -expm1(K * log1p(-p))
attempts_95 = ceil(log(0.05) / log1p(-p))
print(chance, attempts_95)
```
