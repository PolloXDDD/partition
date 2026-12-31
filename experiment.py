"""Test one budget or shuffle variant against the last original notebook cell."""

import argparse
import csv
import random
import sys
from contextlib import redirect_stdout
from pathlib import Path

from cases import CASES
from partition_shuffle import make_shuffle
from verify import check, execute_cells, read_notebook, verify_partition

BUDGETS = [10_000, 100_000, 1_000_000, 10_000_000]
DIGIT_SEEDS = [0, 1, 7, 42, 2026]
SHUFFLE_SEEDS = [*range(100), 2026]
FIELDS = [
    "method", "case", "n", "target", "K", "seed", "pi_digits_count",
    "attempts", "pi_digits_used", "phase", "phase1_message", "balance_steps",
    "final_message", "left", "right",
]


def load_original():
    # Preserve all three complete cells and their examples. Keep their printed
    # output on stderr, separate from the progress log and the CSV.
    with redirect_stdout(sys.stderr):
        for number, namespace in execute_cells():
            pass
    check(number == 6, number)
    return namespace


def seeded_shuffle(method, seed, original):
    if method == "digits":
        rng = random.Random(seed)
    elif method == "shuffle":
        shuffle = make_shuffle(seed)
    else:
        raise ValueError(method)

    def permute(seq, pi_digits, start_idx):
        if method == "digits":
            # Change only the source of decimal digits, retaining the exact
            # index calculation in the notebook's shuffle.
            decimals = rng.choices("0123456789", k=len(seq) - 1)
            copy, _ = original(seq, decimals, 0)
        else:
            copy = shuffle(seq)
        # Neither seeded method reads the pi buffer. K still bounds the loop.
        return copy, start_idx

    return permute


def trial(namespace, method, name, k, seed):
    numbers, left, right = CASES[name]
    verify_partition(numbers, left, right)
    n = len(numbers)
    original = namespace["fisher_yates_pi_shuffle"]
    parameters = {"K": k}
    if method == "pi":
        # One spare digit ensures that K alone is the active stopping condition.
        parameters["pi_digits_count"] = (n - 1) * k + 1
    elif method in ("digits", "shuffle"):
        namespace["fisher_yates_pi_shuffle"] = seeded_shuffle(method, seed, original)
    elif method != "budget":
        raise ValueError(method)
    try:
        output = namespace["hybrid_pi_partition"](numbers.copy(), **parameters)
    finally:
        namespace["fisher_yates_pi_shuffle"] = original

    count = parameters.get("pi_digits_count", 20_000)
    attempts = output.get("attempts", output.get("attempts_phase1"))
    used = output["pi_digits_used"]
    limit = k
    if method in ("budget", "pi"):
        limit = min(k, (count + n - 2) // (n - 1))
        check(used == attempts * (n - 1), output)
    else:
        check(used == 0, output)
    check(1 <= attempts <= limit, output)
    if output["result"] is None:
        check(output["msg"] == "Abort safety", output)
        check(output["steps"] == 100_001 and attempts == limit, output)
        first = second = ""
    else:
        a, b = output["result"]
        verify_partition(numbers, a, b)
        first = " ".join(map(str, a))
        second = " ".join(map(str, b))

    return [
        method, name, n, sum(left), k, seed, count, attempts, used,
        output["phase"], output.get("phase1_msg", output["msg"]),
        output.get("steps", 0), output["msg"], first, second,
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=["budget", "pi", "digits", "shuffle"])
    parser.add_argument("output", type=Path, help="New CSV file")
    parser.add_argument("--k", nargs="+", type=int, default=BUDGETS)
    parser.add_argument("--cases", nargs="+", choices=list(CASES), default=list(CASES))
    parser.add_argument("--seeds", nargs="+", type=int, default=None)
    args = parser.parse_args()
    if min(args.k) < 1:
        parser.error("All budgets must be positive.")
    if args.method in ("budget", "pi"):
        if args.seeds:
            parser.error("The original pi shuffle has no seed.")
        seeds = [None]
    else:
        seeds = args.seeds or (DIGIT_SEEDS if args.method == "digits" else SHUFFLE_SEEDS)
    namespace = load_original()
    order = sorted(args.cases, key=lambda c: -len(CASES[c][0]))
    with args.output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        for k in args.k:
            for seed in seeds:
                for name in order:
                    row = trial(namespace, args.method, name, k, seed)
                    writer.writerow(row)
                    stream.flush()
                    print(args.method, k, seed, name, row[7], row[12], flush=True)
    read_notebook()


if __name__ == "__main__":
    main()
