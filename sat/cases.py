"""Choose the highest-conflict example per SATLIB group and verify its witness."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

from sat.benchmark_source import ARCHIVES, examples
from sat.reduction import reduce_3sat
from verify import check

RANKING = Path(__file__).with_name("ranking.csv")


def selected(directory, sizes=None):
    with RANKING.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for n in sizes or ARCHIVES:
        group = [r for r in rows if int(r["variables"]) == n]
        check(len(group) == 10, (n, len(group)))
        best = max(group, key=lambda r: int(r["conflicts"]))
        name, clauses, fingerprint = next(
            row for row in examples(n, directory) if row[0] == best["name"]
        )
        check(fingerprint == best["source_sha256"], name)
        instance = reduce_3sat(n, clauses)
        indices = instance.encode_witness(best["assignment"])
        chosen = set(indices)
        left = [instance.numbers[i] for i in indices]
        right = [x for i, x in enumerate(instance.numbers) if i not in chosen]
        check(instance.decode_partition(left, right) == best["assignment"], name)
        check(instance.decode_partition(right, left) == best["assignment"], name)
        yield name, instance, best, indices


def encode_case(name, instance, row, indices):
    return {
        "name": name, "variables": instance.variables, "clauses": len(instance.clauses),
        "dimacs_sha256": row["source_sha256"], "assignment": row["assignment"],
        "numbers": [str(x) for x in instance.numbers], "target": str(instance.target),
        "left_indices_zero_based": indices,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", help="Directory for the five SATLIB downloads")
    parser.add_argument("output", type=Path, help="New gzip-compressed JSON file")
    args = parser.parse_args()
    cases = []
    for name, instance, row, indices in selected(args.cache):
        cases.append(encode_case(name, instance, row, indices))
        print(name, "conflicts", row["conflicts"], "items", len(instance.numbers),
              "target digits", len(str(instance.target)), "left items", len(indices))
    data = json.dumps(cases, separators=(",", ":")).encode("ascii")
    print("Uncompressed JSON SHA-256", hashlib.sha256(data).hexdigest())
    with args.output.open("xb") as f:
        f.write(gzip.compress(data, mtime=0))


if __name__ == "__main__":
    main()
