"""Run the original notebook or its random.shuffle version on SATLIB reductions."""

import argparse
import csv
import sys
from time import process_time

from experiment import load_original
from partition_shuffle import hybrid_shuffle_partition
from sat.benchmark_source import ARCHIVES
from sat.cases import selected
from sat.check import load_cases, verified_instance
from verify import check, read_notebook

FIELDS = ["name", "variables", "clauses", "items", "target_digits", "method", "K",
          "seed", "attempts", "phase1_message", "balance_steps", "status", "decoded_assignment"]


def inputs(cache, sizes):
    if cache is None:
        bundle = {record["variables"]: record for record in load_cases()}
        for size in sizes:
            record = bundle[size]
            yield record["name"], verified_instance(record)
    else:
        for name, instance, _, _ in selected(cache, sizes):
            yield name, instance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", nargs="?", help="Rebuild from SATLIB in this directory instead of using the offline bundle")
    parser.add_argument("--sizes", type=int, nargs="+", choices=list(ARCHIVES), default=list(ARCHIVES))
    parser.add_argument("--methods", nargs="+", choices=["original", "shuffle"],
                        default=["original", "shuffle"])
    parser.add_argument("--seeds", type=int, nargs="+", default=[74, 0, 42])
    parser.add_argument("--k", type=int, nargs="+", default=[10_000])
    args = parser.parse_args()
    check(min(args.k) >= 1, args.k)
    if "original" in args.methods:
        original = load_original()["hybrid_pi_partition"]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    for name, instance in inputs(args.cache, args.sizes):
        runs = []
        if "original" in args.methods:
            runs.append(("original", 400, None))
        if "shuffle" in args.methods:
            runs.extend(("shuffle", k, seed) for k in args.k for seed in args.seeds)
        for method, k, seed in runs:
            start = process_time()
            print("Starting", name, method, k, seed, file=sys.stderr, flush=True)
            # Only the unsplit list is passed to either algorithm.
            values = list(instance.numbers)
            if method == "original":
                result = original(values)
                limit = min(k, (20_000 + len(values) - 2) // (len(values) - 1))
            else:
                result = hybrid_shuffle_partition(values, K=k, seed=seed)
                limit = k
            attempts = result.get("attempts", result.get("attempts_phase1"))
            check(1 <= attempts <= limit, result)
            assignment = ""
            if result["result"] is None:
                check(result["steps"] == 100_001 and attempts == limit, result)
                check(result["msg"] == "Abort safety", result)
            else:
                assignment = instance.decode_partition(*result["result"])
            writer.writerow([
                name, instance.variables, len(instance.clauses), len(values), len(str(instance.target)),
                method, k, seed, attempts, result.get("phase1_msg", result["msg"]),
                result.get("steps", 0), result["msg"], assignment,
            ])
            sys.stdout.flush()
            print("Finished", name, result["msg"], round(process_time()-start, 3),
                  "CPU seconds", file=sys.stderr, flush=True)
    read_notebook()


if __name__ == "__main__":
    main()
