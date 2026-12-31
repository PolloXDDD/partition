# Does a larger attempt budget help?

**Six of ten** original failures disappear with a larger π budget. The other four persist for [every decimal stream](FAMILIES.md). Using `random.Random(74).shuffle`, the slowest first hit across the ten cases is attempt **2,859**. Every returned partition was checked for equal sums and exact multiplicities.

## Results by case

All **1,010 input–seed combinations** succeeded by one million attempts with Python's shuffle. The latest first hit was attempt **782,604** on J23 with seed 4. All 1,010 trials were repeated with a 10,000,000 budget. Every first-hit index and both ordered sides matched the million-budget run. The final three columns count successful seeds out of 101. The generator restarts for each input and budget.

| Case | Target | First π hit through 1,000,000 | First shuffle hit with seed 74 | Shuffle at 10,000 | Shuffle at 100,000 | Shuffle at 1,000,000 |
|---|---:|---:|---:|---:|---:|---:|
| A10 | 35 | 412 | 94 | 101 | 101 | 101 |
| B11 | 45 | 1,362 | 64 | 101 | 101 | 101 |
| C11 | 30 | 524 | 13 | 101 | 101 | 101 |
| D13 | 42 | 1,270 | 320 | 101 | 101 | 101 |
| E11 | 28 | 479 | 4 | 101 | 101 | 101 |
| F12 | 35 | 520 | 139 | 101 | 101 | 101 |
| G21 | 203 | None | 2,859 | 17 | 84 | 101 |
| H21 | 201 | None | 2,859 | 27 | 97 | 101 |
| I23 | 132 | None | 1,768 | 12 | 69 | 101 |
| J23 | 143 | None | 1,768 | 9 | 54 | 101 |
| **Seeds solving all ten** | | | | **1** | **34** | **101** |

Seed 74 was the only seed to solve every case within 10,000 attempts. It was chosen **after** the sweep. This observation gives no guarantee on new inputs. The same seed and input always use the same sequence prefix at each budget. The ten outcomes for a seed may be correlated.

![Cumulative shares of 101 seeds reaching the target across four hard inputs. All reach 100 percent before one million attempts.](data/shuffle.svg)

The curves use actual first hits, including budgets between the tested cutoffs. To regenerate the figure with Matplotlib installed, run `python plot_results.py`. The [probability calculation](FAMILIES.md#what-happens-with-a-full-random-shuffle) explains why larger members of I23's family may still require many more attempts.

## What changed

[experiment.py](experiment.py) executes every complete original code cell and tests the last definition. The original file is checked by SHA-256. The seeded experiments temporarily replace only the shuffle function in the execution namespace. A `finally` block restores it. All four modes preserve the notebook's greedy selection, complement construction, balancing and safety cap.

| Mode and CSV | Setup |
|---|---|
| [budget](data/budget.csv) | Change K alone. The original 20,000 digits permit at most ⌈20,000 / (n−1)⌉ attempts. The last block can wrap around before the exhaustion check. |
| [pi](data/pi.csv) | Change K and allow (n−1)K + 1 digits from the notebook's own π function. Each attempt has sufficient digits and the active cap is K. |
| [digits](data/digits.csv) | Supply fresh blocks of decimal digits from `Random(seed).choices` to the original index calculation. Seeds are 0, 1, 7, 42 and 2026. |
| [shuffle](data/shuffle.csv) | Use `Random(seed).shuffle` on a fresh input copy. Seeds are 0 through 99 and 2026. |

For each seeded run the generator is created once and advances between attempts. These two modes use zero π digits. The CSV keeps the original success label `pi-permutation` because the notebook itself supplies it. The `method` column identifies what actually ran. The [standalone version](partition_shuffle.py) uses the label `random-shuffle` and omits the unused π buffer.

With the default digit count, a nominal K of one million gives only 910 shuffles on a 23-element input. In the expanded π experiment the four unsolved inputs actually ran one million attempts each before the 100,001 balancing moves. Early successes always stop at the first hit.

## Reproduction

Tested on CPython 3.12.14, mpmath 1.3.0 and its optional gmpy2 2.2.1 backend. The large π streams are computationally expensive. Each command writes a new file. To reproduce the seed-74 batch alone, use

```sh
python -m pip install mpmath==1.3.0
python experiment.py shuffle seed74.csv --k 10000 --seeds 74
```

To reproduce the published batches, use

```sh
python -m pip install gmpy2==2.2.1
python experiment.py budget control.csv
python experiment.py pi original.csv --k 10000 100000 1000000
python experiment.py digits decimal.csv --k 10000 100000 1000000
python experiment.py shuffle shuffled.csv
```

All inputs and their explicit equal-sum witnesses are in [cases.py](cases.py). Every row contains the configured budget, first-phase attempts actually used, both phase messages, balancing steps, and the two returned lists if a solution was found.

## Audit the results

Run `python audit.py` to check the input hash, witness multiplicities, targets, actual attempt limits, completeness of each published batch, duplicate records and agreement across budgets. Run `python audit.py --replay` to also reproduce every shuffle trial with [the standalone implementation](partition_shuffle.py). The latter can take several minutes.
