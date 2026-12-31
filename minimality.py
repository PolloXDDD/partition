"""Verify minimum counterexample lengths without bounding integer values."""

from verify import check, execute_cells


def coverage(n, orders):
    # Positions distinguish repeated occurrences of the same number.
    prefixes = {frozenset()}
    for order in orders:
        for k in range(1, n):
            prefixes.add(frozenset(order[:k]))

    universe = frozenset(range(n))
    no_side = []
    uncovered = []
    # Count each nontrivial cut once by placing position 0 on side A.
    for mask in range(1, (1 << n) - 1, 2):
        a = frozenset(i for i in universe if mask & (1 << i))
        b = universe - a
        if a in prefixes or b in prefixes:
            continue
        no_side.append(a)
        # If i is a global minimum, it suffices to start with its side minus i.
        for i in universe:
            side = a if i in a else b
            if side - {i} not in prefixes:
                uncovered.append((a, i))
                break
    return len(no_side), len(uncovered)


def certify():
    for cell, namespace in execute_cells():
        configurations = {
            2: [(1000, 100000), (500, 5000)],
            4: [(400, 20000)],
            6: [(400, 20000), (500, 20000)],
        }
        for attempts, count in configurations[cell]:
            digits = namespace["get_pi_digits"](count)
            print(f"Cell {cell}, K={attempts}, pi_digits_count={count}")
            print(" n |   cuts | no complete side prefix | uncovered")
            limit = 9 if attempts == 400 else 10
            for n in range(2, limit + 1):
                positions = list(range(n))
                index = 0
                orders = []
                for _ in range(attempts):
                    order, index = namespace["fisher_yates_pi_shuffle"](
                        positions, digits, index
                    )
                    orders.append(order)
                    if index >= len(digits):
                        break
                check(len(orders) == attempts, (cell, n, index))
                missing, open_cuts = coverage(n, orders)
                cuts = (1 << (n - 1)) - 1
                print(f"{n:2} | {cuts:6} | {missing:23} | {open_cuts:9}")
                check(open_cuts == 0, (cell, attempts, n, open_cuts))
    print("All smaller sizes are covered.")


if __name__ == "__main__":
    certify()
