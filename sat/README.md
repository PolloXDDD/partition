# Reducing satisfiable 3-SAT to Partition

The [five compressed Partition inputs](../data/sat_partition.json.gz) include exact integers, a satisfying assignment and a partition witness for each formula. The largest instance has **2,631 positive integers** and **1,315 digits** in the target. The solver receives only the unsplit list. Run the following from the repository root to verify the instances offline with standard Python.

```sh
python -m sat.check
```

The [offline verifier](check.py) checks the archive payload, both sums and all multiplicities. It reads the signed clauses back from the decimal columns, reconstructs all numbers and checks the assignment against every clause. It also decodes the two sides in both possible orders.

## Choosing the formulas

Source data come from the [UBC SATLIB uniform random 3-SAT collection](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html), specifically its satisfiable UF batches near the phase transition. We took the first ten numbered files in each of five sizes. Each formula was solved independently with a fresh MiniSat 2.2 instance through PySAT. We checked the returned assignment against every clause. We selected the highest conflict count within each group **before** testing Partition.

| Selected file | Variables | Clauses | MiniSat conflicts | Partition items | Target digits |
|---|---:|---:|---:|---:|---:|
| uf20-06.cnf | 20 | 91 | 16 | 223 | 111 |
| uf50-07.cnf | 50 | 218 | 90 | 537 | 268 |
| uf100-04.cnf | 100 | 430 | 428 | 1,061 | 530 |
| uf200-04.cnf | 200 | 860 | 34,258 | 2,121 | 1,060 |
| uf250-02.cnf | 250 | 1,065 | 952,705 | 2,631 | 1,315 |

The small formulas serve as controls. Conflict counts depend on the solver and selection protocol. The [50 records](ranking.csv) include decisions, propagations, assignments and source hashes. For comparison, the median conflict count in the 250-variable sample was 25,062.

## The standard reduction

For n variables and m clauses the [encoder](reduction.py) uses one decimal column for each variable followed by one for each clause, most significant first.

1. For each variable in order, emit two integers, True then False. Both have a 1 in that variable's column. Each has a 1 in the columns of clauses where its chosen literal is true.
2. For each clause, append two integers with digits 1 and 2 in that clause's column and zeros elsewhere.
3. The Subset Sum target T is n ones followed by m fours. If the sum of all items so far is S, append **2T − S**. This is positive, with digit 2 in every clause column. The full sum is now 2T.

The largest possible column sum is 2 in a variable column or 8 in a clause column. Thus carries are impossible. In any equal partition, take the side **without the final extra item**. It sums to T and contains exactly one choice for every variable. Each clause gets 0 to 3 units from those choices. The two fillers can add 0, 1, 2 or 3. Reaching 4 is possible exactly when at least one literal is true. Conversely any satisfying assignment gives the needed variable choices and fillers.

The output has 2(n+m)+1 positive integers with at most n+m digits each. This is a polynomial-size reduction. The target is huge, so the notebook's separate dynamic-programming reference checker is never called on the reductions.

## Reading a concrete input

JSON stores large integers as decimal strings to preserve exactness across languages. Each index is zero-based. The following checks the largest instance without passing the witness to either search.

```python
from sat.check import load_cases

case = load_cases()[-1]
numbers = list(map(int, case["numbers"]))
indices = set(case["left_indices_zero_based"])
left = sum(x for i, x in enumerate(numbers) if i in indices)
right = sum(x for i, x in enumerate(numbers) if i not in indices)
assert left == right == int(case["target"])
print(len(numbers), len(str(left)), len(indices))  # 2631 1315 1793
```

## Reproducing the inputs and the experiment

The [source loader](benchmark_source.py) checks the SHA-256 of each downloaded archive. It reads only the selected files in memory. The first two commands below are optional if the committed rankings and witnesses suffice. The output path for the compressed bundle must be new.

```sh
python -m pip install python-sat==1.9.dev28 mpmath==1.3.0
python -m sat.select_cases sat-cache > reproduced-ranking.csv
python -m sat.cases sat-cache reproduced-inputs.json.gz
python -m sat.run sat-cache > trials.csv
```

The [trial runner](run.py) uses the unmodified notebook's final defaults for the original control. The shuffle trials use [the standalone Python implementation](../partition_shuffle.py) and reset the seed for each input and budget. A returned partition is decoded and checked against the source clauses. A search miss cannot invalidate an independently verified witness.
