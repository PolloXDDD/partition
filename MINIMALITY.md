# Why the counterexamples have minimum length

Length counts input elements, including repeats. Integers may be arbitrarily large. The proof applies to the five combinations of definitions and parameters used in the original notebook. The upper bounds come from running [the two examples](README.md). The lower bounds use a finite enumeration of positions.

## Two ways the greedy phase must succeed

Fix any valid division of the input positions into two sides A and B, each with sum T. Different occurrences of an equal value have separate positions. For fixed length and digit budget, the list of permutations depends only on the π digits. We can therefore run the original shuffle on a list of indices.

1. **A complete side comes first.** If the first |A| positions in a permutation are exactly A in any order, the greedy scan accepts all of them. No partial sum exceeds T. The same holds for B.
2. **Only a global minimum is missing.** Let i be the position of a smallest value m in the whole input. Suppose a permutation starts with all elements on i's side except i. The scan reaches T − m. It skips every larger number and takes the first copy of m it encounters. Position i is still available, so the scan must succeed. Ties cause no difficulty.

[The executable certificate](minimality.py) counts each nontrivial division once by requiring position 0 to be in A. There are 2^(n−1) − 1 such divisions. When neither complete side occurs as a prefix, it checks the second condition **for each possible position of a global minimum**. Different positions may be covered by different permutations.

## Enumeration results

| K | π digits | n | Divisions per n | No complete side prefix | Uncovered after both checks |
|---:|---:|---:|---:|---:|---:|
| 400 | 20,000 | 2–8 | 1–127 | 0 | 0 |
| 400 | 20,000 | 9 | 255 | 1 | 0 |
| 500 | 5,000 or 20,000 | 2–9 | 1–255 | 0 | 0 |
| 500 | 5,000 or 20,000 | 10 | 511 | 3 | 0 |
| 1,000 | 100,000 | 2–10 | 1–511 | 0 | 0 |

The script regenerates the permutations separately for every definition. For all lengths in this table the digit buffer permits all K attempts. Run `python minimality.py` to reproduce the enumeration.

### The one missing cut at n = 9

Using zero-based indices, the only division with no full side prefix in 400 attempts is A = {3, 4, 6, 7} and B = {0, 1, 2, 5, 8}. Two attempts cover every possible comparison between the two values at indices 2 and 3.

- Attempt 7 starts with `[4, 7, 6, 2, 3]`. After the first three numbers the remaining capacity is exactly x[3]. If x[2] ≥ x[3], the scan fills that capacity at position 2 or 3.
- Attempt 26 starts with `[5, 8, 1, 0, 3, 2]`. After the first four numbers the remaining capacity is x[2]. If x[3] > x[2], the scan skips x[3] and accepts x[2].

## Conclusion

One positive integer cannot be partitioned equally. If the empty list is allowed, the balancing phase recognizes it. For every other length below the exhibited examples, the greedy phase already guarantees a hit for every solvable input. Together with [the actual runs](verify.py), this proves minimum lengths of **10** for K = 400 and **11** for the tested K = 500 and K = 1,000 configurations. The 11-element input is also shortest for simultaneous failure on all five configurations.

## What a larger budget guarantees on short lists

We also tested whether an actual permutation starts with one complete side for **every** division of the indices. This is a sufficient condition. Some inputs succeed earlier by skipping oversized elements. The following numbers are the first attempt counts at which *all* divisions have been seen as prefixes, with either orientation accepted.

| n | Distinct cuts | Original π with enough digits | Python shuffle, seed 74 | Largest count among the 101 tested seeds |
|---:|---:|---:|---:|---:|
| 2 | 1 | 1 | 1 | 1 |
| 3 | 3 | 2 | 4 | 6 |
| 4 | 7 | 4 | 5 | 13 |
| 5 | 15 | 19 | 9 | 41 |
| 6 | 31 | 20 | 30 | 61 |
| 7 | 63 | 61 | 55 | 121 |
| 8 | 127 | 169 | 135 | 245 |
| 9 | 255 | 477 | 337 | 583 |
| 10 | 511 | 651 | 637 | 1,171 |
| 11 | 1,023 | 1,416 | 1,494 | 2,615 |
| 12 | 2,047 | 3,078 | 2,426 | 4,774 |
| 13 | 4,095 | 8,439 | 7,191 | 11,383 |

For lengths up to 13 the original π method with K = 10,000 and (n−1)K + 1 digits therefore succeeds on every solvable input, even with arbitrary values and repeated elements. So does seed 74 with K = 10,000. Each of the 101 tested Python seeds provides the same guarantee with K = 100,000. This extends the check beyond the particular numbers used to discover A10 through F12.

[The complete table](data/prefixes.csv) covers all lengths and all seeds. Run `python prefix_coverage.py > coverage.csv` on CPython 3.12.14 to regenerate it. A missing prefix alone would be inconclusive because the greedy rule can also skip entries.
