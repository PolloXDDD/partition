# Partition with random.shuffle

[**Open the runnable notebook**](Partition_Random_Shuffle.ipynb) · [Python script](partition_shuffle.py) · [Benchmark results](EXPERIMENTS.md) · [Original notebook](https://github.com/PolloXDDD/partition/blob/833b55489771018956cee3513806f793d2397619/Deterministic_Code_for_the_Partition_Problem_%28NP_Complete%29_in_Polynomial_Time%20%284%29.ipynb)

The original notebook misses a solvable input of **10 numbers** with its final defaults. Another input of **11 numbers** defeats every configuration shown in the notebook. The seeded shuffle version finds valid partitions of all [ten test cases](cases.py) within **2,859 attempts** using seed 74, selected after trying 101 seeds.

## Run the shuffle version

Both the script and the new notebook use only the Python standard library. Each attempt starts from a fresh copy of the original list. A local `random.Random(seed)` advances across attempts. The greedy selector and balancing rule match the original notebook's last definition.

```sh
python partition_shuffle.py --seed 74 --attempts 10000 10 10 5 10 8 5 5 8 8 13 8
```

Or call the function directly.

```python
from partition_shuffle import hybrid_shuffle_partition

numbers = [10, 10, 5, 10, 8, 5, 5, 8, 8, 13, 8]
answer = hybrid_shuffle_partition(numbers, K=10_000, seed=74)
print(answer)
```

On CPython 3.12.14 this input succeeds on attempt 64.

```python
{'phase': 'random-shuffle', 'result': ([8, 8, 8, 13, 8], [5, 10, 10, 5, 10, 5]),
 'attempts': 64, 'msg': 'Success'}
```

Both sides sum to 45. The defaults are K = 10,000 and seed 74. A returned partition is a witness. An exhausted search on an even total leaves the decision unresolved.

## How many attempts worked?

| Shuffle budget per input | Successful runs across 101 seeds × 10 inputs | Seeds solving all ten |
|---:|---:|---:|
| 10,000 | 671 / 1,010 | 1 / 101 |
| 100,000 | 910 / 1,010 | 34 / 101 |
| 1,000,000 | 1,010 / 1,010 | 101 / 101 |
| 10,000,000 | 1,010 / 1,010 | 101 / 101 |

Every run stops at the first hit. A separate [prefix certificate](MINIMALITY.md#what-a-larger-budget-guarantees-on-short-lists) covers every solvable input of up to 13 numbers for seed 74 at 10,000 attempts. The last hit was at attempt 782,604 on case J23 with seed 4. The [full comparison](EXPERIMENTS.md) includes the original π shuffle and seeded decimal digits.

## Reproduce the original failures

Run the original notebook in order. Then call `hybrid_pi_partition` with one of the lists below, preserving its order. The permutations and the initial balancing split both depend on positions.

| Input | Equal sums | Behavior of the original |
|---|---|---|
| `[7, 7, 4, 9, 7, 7, 7, 9, 9, 4]` | 5 × 7 = 3 × 9 + 2 × 4 = 35 | Misses all 400 attempts. Its first hit is 412. |
| `[10, 10, 5, 10, 8, 5, 5, 8, 8, 13, 8]` | 3 × 10 + 3 × 5 = 4 × 8 + 13 = 45 | Misses all five original configurations. Its first hit is 1,362 with more attempts. |
| `[11]*11 + [13]*11 + [22]` | 11 × 11 + 22 = 11 × 13 = 143 | Fails for **every** decimal digit stream, even in sorted order. |

For the 11-element case the original last definition returns

```python
{'phase': 'balancing', 'result': None, 'steps': 100001, 'msg': 'Abort safety',
 'attempts_phase1': 400, 'phase1_msg': 'No partition found', 'pi_digits_used': 4000}
```

The left and right sums start at (43, 47). Moving a 5 gives (48, 42). Moving a 5 back restores the original multisets. The 10-element case similarly repeats (34, 36) → (38, 32) → (34, 36). Both cycles stop at the safety limit.

- [Minimum length proof](MINIMALITY.md) covers all smaller inputs, including arbitrarily large positive integers.
- [Families that defeat any decimal stream](FAMILIES.md) explains why increasing the original budget cannot fix four cases.
- [Experiments and CSV files](EXPERIMENTS.md) compare π, seeded decimal digits and Python's shuffle.

## Verify the original

These checks execute the three full code cells of the unmodified notebook in order. They require the original dependency `mpmath`. The original file has SHA-256 `68b94b4573001e78d5519972fd39a7a1eb5325a7e6abf76fb5dc5a2b9c323477`.

```sh
python -m pip install mpmath==1.3.0
python verify.py
python minimality.py
python -m unittest -v
python audit.py
```

The first definition executes 10,000,001 balancing steps on a miss, so verification may take a few seconds. The observed cycles demonstrate missed solutions. The safety limits bound the original loops.

## Satisfiable 3-SAT benchmarks

The [SATLIB experiment](sat/README.md) reduces five independently solved formulas to positive integer lists. The largest has 250 variables, 1,065 clauses and 2,631 Partition items. The original missed all five. Each of seeds 0, 42 and 74 also missed all five at 10,000 shuffles per case. [Results and proof](sat/WHY.md) explain the obstruction. The [compressed inputs and witnesses](data/sat_partition.json.gz) can be verified offline with `python -m sat.check`.
