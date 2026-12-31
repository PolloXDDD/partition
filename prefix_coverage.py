"""Certify all solvable inputs up through length 13 using permutation prefixes."""

import csv
import sys

from experiment import SHUFFLE_SEEDS, load_original
from partition_shuffle import make_shuffle
from verify import check


def cover(n, shuffle, limit):
    """Count unordered bipartitions seen as a prefix and its complement."""
    positions = list(range(n))
    full = (1 << n) - 1
    needed = (1 << (n - 1)) - 1
    seen = set()
    for attempt in range(1, limit + 1):
        order = shuffle(positions)
        mask = 0
        for index in order[:-1]:
            mask |= 1 << index
            # Choose a unique representative of the two complementary sides.
            seen.add(min(mask, full ^ mask))
        if len(seen) == needed:
            return attempt
    raise AssertionError((n, len(seen), needed, limit))


def original_orders(namespace, n, limit):
    digits = namespace["get_pi_digits"]((n - 1) * limit + 1)
    offset = 0

    def shuffle(numbers):
        nonlocal offset
        order, offset = namespace["fisher_yates_pi_shuffle"](numbers, digits, offset)
        check(offset < len(digits), (n, offset))
        return order

    return shuffle


def main():
    namespace = load_original()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["method", "seed", "n", "cuts", "first_full_coverage"])
    for n in range(2, 14):
        total = (1 << (n - 1)) - 1
        hit = cover(n, original_orders(namespace, n, 10_000), 10_000)
        writer.writerow(["pi", "", n, total, hit])
        for seed in SHUFFLE_SEEDS:
            hit = cover(n, make_shuffle(seed), 100_000)
            writer.writerow(["shuffle", seed, n, total, hit])
        sys.stdout.flush()


if __name__ == "__main__":
    main()
