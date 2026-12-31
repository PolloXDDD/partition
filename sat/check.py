"""Verify all five reductions and their witnesses from the bundled data, offline."""

import csv
import gzip
import hashlib
import json
from pathlib import Path

from sat.cases import RANKING
from sat.reduction import reduce_3sat
from verify import check, verify_partition

BUNDLE = Path(__file__).resolve().parents[1] / "data" / "sat_partition.json.gz"
DIGEST = "078588f22e500683e522840600ce4a8318a5cd32a78fef71876c22301cc0d9c3"


def load_cases():
    payload = gzip.decompress(BUNDLE.read_bytes())
    check(hashlib.sha256(payload).hexdigest() == DIGEST, "Changed benchmark payload")
    return json.loads(payload)


def verified_instance(record):
    name = record["name"]
    n, m = record["variables"], record["clauses"]
    values = list(map(int, record["numbers"]))
    target = int(record["target"])
    check(len(values) == 2*n + 2*m + 1 and sum(values) == 2*target, name)
    check(str(target) == "1"*n + "4"*m, name)
    indices = record["left_indices_zero_based"]
    chosen = set(indices)
    check(len(chosen) == len(indices) and chosen <= set(range(len(values)-1)), name)
    a = [values[i] for i in indices]
    b = [x for i, x in enumerate(values) if i not in chosen]
    verify_partition(values, a, b)

    # Read the signed literals back from the variable entries. Check every
    # clause directly, independently of the solver and its conflict count.
    clauses = [[] for _ in range(m)]
    for i, value in enumerate(values[:2*n]):
        digits = str(value).zfill(n + m)
        index = i // 2
        check(digits[:n] == "0"*index + "1" + "0"*(n-index-1), (name, i))
        check(set(digits[n:]) <= {"0", "1"}, (name, i))
        literal = (index + 1) * (1 if i % 2 == 0 else -1)
        for j, digit in enumerate(digits[n:]):
            if digit == "1":
                clauses[j].append(literal)
    instance = reduce_3sat(n, clauses)
    check(instance.numbers == tuple(values), name)
    bits = record["assignment"]
    check(instance.encode_witness(bits) == indices, name)
    check(instance.decode_partition(a, b) == instance.decode_partition(b, a) == bits, name)

    return instance


def check_case(record):
    instance = verified_instance(record)
    name = record["name"]
    n, m = instance.variables, len(instance.clauses)
    values, clauses, target = instance.numbers, instance.clauses, instance.target
    # Once balancing has exactly one item from every variable pair, the left
    # side holds the larger in odd-numbered pairs and the smaller in even ones.
    check(m >= n >= 2, name)
    left = []
    for j in range(n):
        positive, negative = values[2*j:2*j+2]
        check(positive != negative, (name, j))
        left.append(positive > negative if j % 2 == 0 else positive < negative)
    wrong = []
    for flip in (False, True):
        falsified = [i for i, c in enumerate(clauses, 1)
                     if not any((left[abs(lit)-1] ^ flip) == (lit > 0) for lit in c)]
        check(falsified, (name, flip))
        wrong.append(len(falsified))
    moves = n*n + (2*n - 1)*m - 1
    return len(values), len(str(target)), moves, *wrong


def main():
    with RANKING.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cases = load_cases()
    check(len(rows) == 50 and len(cases) == 5, "Incorrect benchmark size")
    print("Case | items | target digits | moves to fix variables | false clauses on L/R")
    for record in cases:
        group = [row for row in rows if int(row["variables"]) == record["variables"]]
        check(len(group) == 10, record["name"])
        best = max(group, key=lambda row: int(row["conflicts"]))
        check(best["name"] == record["name"] and best["assignment"] == record["assignment"],
              record["name"])
        check(best["source_sha256"] == record["dimacs_sha256"], record["name"])
        print(record["name"], *check_case(record), sep=" | ")


if __name__ == "__main__":
    main()
