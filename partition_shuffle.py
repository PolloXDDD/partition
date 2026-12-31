"""Partition with seeded random.shuffle, using the notebook's final greedy and balancing rules.

Example:
    python partition_shuffle.py --seed 74 --attempts 10000 10 10 5 10 8 5 5 8 8 13 8
"""

import argparse
import json
import random


def make_shuffle(seed):
    """Create one local generator per run. Advance it across attempts."""
    rng = random.Random(seed)

    def shuffle(numbers):
        perm = numbers[:]
        rng.shuffle(perm)
        return perm

    return shuffle


def random_partition(numbers, max_attempts=10_000, seed=74):
    """Try a freshly shuffled copy of the original input on every attempt."""
    total = sum(numbers)
    if total % 2:
        return None, 0, "Odd sum"
    target = total // 2
    shuffle = make_shuffle(seed)
    for attempt in range(1, max_attempts + 1):
        perm = shuffle(numbers)
        subset, s = [], 0
        for x in perm:
            if s + x <= target:
                subset.append(x)
                s += x
            if s == target:
                comp = perm[:]
                for v in subset:
                    comp.remove(v)
                return (subset, comp), attempt, "Success"
    return None, max_attempts, "No partition found"


def balancing_algorithm(numbers):
    """Use the final notebook cell's original move rule and safety limit."""
    half = len(numbers) // 2
    left = numbers[:half].copy()
    right = numbers[half:].copy()
    sumL, sumR = sum(left), sum(right)
    steps = 0
    while True:
        if sumL == sumR:
            return (left, right), steps, "Balanced"
        if not left or not right:
            return None, steps, "Cannot balance"
        if sumL > sumR:
            mv = min(left)
            left.remove(mv)
            right.append(mv)
            sumL -= mv
            sumR += mv
        else:
            mv = min(right)
            right.remove(mv)
            left.append(mv)
            sumR -= mv
            sumL += mv
        steps += 1
        if steps > 100_000:
            return None, steps, "Abort safety"


def hybrid_shuffle_partition(numbers, K=10_000, seed=74):
    """Return both sides on success. An exhausted search does not prove impossibility."""
    total = sum(numbers)
    if total % 2:
        return {"phase": "precheck", "result": None, "msg": "Odd sum", "total": total}
    res, att, msg = random_partition(numbers, max_attempts=K, seed=seed)
    if res:
        return {"phase": "random-shuffle", "result": res, "attempts": att, "msg": msg}
    bal_res, steps, bmsg = balancing_algorithm(numbers)
    return {
        "phase": "balancing", "result": bal_res, "steps": steps, "msg": bmsg,
        "attempts_phase1": att, "phase1_msg": msg,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("numbers", type=int, nargs="+", help="Positive integers, in input order")
    parser.add_argument("-K", "--attempts", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=74)
    args = parser.parse_args()
    if args.attempts < 1 or any(x < 1 for x in args.numbers):
        parser.error("Use positive integers for the input and the attempt budget.")
    result = hybrid_shuffle_partition(args.numbers, K=args.attempts, seed=args.seed)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
