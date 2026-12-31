"""Check the committed benchmark records without regenerating millions of pi digits."""

import argparse
import csv
from collections import Counter
from itertools import product
from pathlib import Path

from cases import CASES
from experiment import BUDGETS, DIGIT_SEEDS, FIELDS, SHUFFLE_SEEDS
from partition_shuffle import hybrid_shuffle_partition
from verify import check, read_notebook, verify_partition

DATA = Path(__file__).resolve().parent / "data"
SEEDS = {"budget": [None], "pi": [None], "digits": DIGIT_SEEDS, "shuffle": SHUFFLE_SEEDS}


def check_row(row, replay=False):
    method, name = row["method"], row["case"]
    numbers, a, b = CASES[name]
    verify_partition(numbers, a, b)
    n = len(numbers)
    k = int(row["K"])
    attempts, steps = int(row["attempts"]), int(row["balance_steps"])
    seed = int(row["seed"]) if row["seed"] else None
    check((int(row["n"]), int(row["target"])) == (n, sum(a)), row)
    count = (n - 1) * k + 1 if method == "pi" else 20_000
    used = (n - 1) * attempts if method in ("budget", "pi") else 0
    check((int(row["pi_digits_count"]), int(row["pi_digits_used"])) == (count, used), row)
    limit = min(k, (count + n - 2) // (n - 1)) if method == "budget" else k
    check(1 <= attempts <= limit, row)

    result = None
    if row["final_message"] == "Success":
        result = tuple(list(map(int, row[key].split())) for key in ("left", "right"))
        verify_partition(numbers, *result)
        check(row["phase"] == "pi-permutation" and steps == 0, row)
        check(row["phase1_message"] == "Success", row)
    else:
        check((row["final_message"], row["phase"]) == ("Abort safety", "balancing"), row)
        check((steps, attempts, row["left"], row["right"]) == (100_001, limit, "", ""), row)
        expected = "Out of pi digits" if used >= count else "No partition found"
        check(row["phase1_message"] == expected, row)

    if replay and method == "shuffle":
        output = hybrid_shuffle_partition(numbers, K=k, seed=seed)
        check(output.get("attempts", output.get("attempts_phase1")) == attempts, row)
        check(output.get("steps", 0) == steps and output["msg"] == row["final_message"], row)
        check(output["result"] == result, row)
    return (k, seed, name), (attempts, result)


def audit(method, replay=False):
    records = {}
    with (DATA / f"{method}.csv").open(encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        check(reader.fieldnames == FIELDS, reader.fieldnames)
        for row in reader:
            check(row["method"] == method, row)
            key, outcome = check_row(row, replay)
            check(key not in records, key)
            records[key] = outcome

    budgets = sorted({k for k, _, _ in records})
    check(budgets and budgets == BUDGETS[:len(budgets)], (method, budgets))
    expected = set(product(budgets, SEEDS[method], CASES))
    check(set(records) == expected, (method, len(expected.symmetric_difference(records))))

    # Restarts with a larger K use exactly the same sequence up to the first hit.
    for seed, name in product(SEEDS[method], CASES):
        previous = None
        for k in budgets:
            attempts, result = records[k, seed, name]
            if previous is not None:
                old_attempts, old_result = previous
                if old_result is not None:
                    check(previous == (attempts, result), (method, seed, name, k))
                elif result is not None:
                    check(attempts > old_attempts, (method, seed, name, k))
            previous = attempts, result

    for k in budgets:
        hits = Counter(seed for (budget, seed, _), (_, result) in records.items()
                       if budget == k and result is not None)
        full = sum(count == len(CASES) for count in hits.values())
        print(f"{method:8} K={k:>10,}   solved {sum(hits.values()):>4}/{len(expected)//len(budgets)}"
              f"   complete sets {full}/{len(SEEDS[method])}")
    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true",
                        help="Also rerun every shuffle row with partition_shuffle.py (slow)")
    args = parser.parse_args()
    read_notebook()
    count = sum(audit(method, args.replay) for method in SEEDS)
    print(f"Validated {count:,} rows.")


if __name__ == "__main__":
    main()
