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
