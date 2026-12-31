"""Rank a fixed sample by MiniSat 2.2 conflicts, before running Partition."""

import argparse
import csv
import sys

from pysat.solvers import Minisat22

from sat.benchmark_source import ARCHIVES, examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", help="Directory for the five verified SATLIB archives")
    args = parser.parse_args()
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(["name", "variables", "clauses", "conflicts", "decisions",
                     "propagations", "assignment", "source_sha256"])
    for n in ARCHIVES:
        for name, clauses, fingerprint in examples(n, args.cache):
            with Minisat22(bootstrap_with=clauses) as solver:
                if not solver.solve():
                    raise ValueError(f"Unexpected UNSAT result for {name}")
                model = set(solver.get_model())
                stats = solver.accum_stats()
            if not all(any(literal in model for literal in clause) for clause in clauses):
                raise AssertionError(f"Invalid SAT model for {name}")
            bits = "".join("1" if i in model else "0" for i in range(1, n + 1))
            output.writerow([name, n, len(clauses), stats["conflicts"], stats["decisions"],
                             stats["propagations"], bits, fingerprint])
            sys.stdout.flush()


if __name__ == "__main__":
    main()
