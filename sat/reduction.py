"""Textbook 3-SAT -> Subset Sum -> Partition reduction in base 10."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass

from verify import check, verify_partition


@dataclass(frozen=True)
class Instance:
    variables: int
    clauses: tuple
    numbers: tuple
    target: int

    def encode_witness(self, bits):
        """Map a supplied Boolean witness to a partition. For validation only."""
        n = self.variables
        check(len(bits) == n and set(bits) <= set("01"), "Invalid assignment")
        chosen = {2*i + (bit == "0") for i, bit in enumerate(bits)}
        for j, clause in enumerate(self.clauses):
            satisfied = sum((lit > 0) == (bits[abs(lit)-1] == "1") for lit in clause)
            check(1 <= satisfied <= 3, f"Assignment fails clause {j + 1}")
            missing = 4 - satisfied
            for offset, digit in enumerate((1, 2)):
                if missing & digit:
                    chosen.add(2*n + 2*j + offset)
        left = [x for i, x in enumerate(self.numbers) if i in chosen]
        right = [x for i, x in enumerate(self.numbers) if i not in chosen]
        verify_partition(self.numbers, left, right)
        check(sum(left) == self.target, "Incorrect target")
        return sorted(chosen)

    def decode_partition(self, left, right):
        """Check a returned partition and read the side without the extra item."""
        verify_partition(self.numbers, left, right)
        available = defaultdict(deque)
        for index, value in enumerate(self.numbers):
            available[value].append(index)
        chosen = {available[x].popleft() for x in left}
        if len(self.numbers) - 1 in chosen:
            chosen = set(range(len(self.numbers))) - chosen
        bits = []
        for j in range(self.variables):
            positive, negative = 2*j in chosen, 2*j+1 in chosen
            check(positive != negative, f"Invalid variable pair {j + 1}")
            bits.append("1" if positive else "0")
        assignment = "".join(bits)
        canonical = self.encode_witness(assignment)
        check(Counter(self.numbers[i] for i in canonical) ==
              Counter(self.numbers[i] for i in chosen), "Incorrect clause fillers")
        return assignment


def reduce_3sat(n, clauses):
    """Construct the numbers from the formula alone, without a SAT model."""
    clauses = tuple(tuple(c) for c in clauses)
    m = len(clauses)
    check(n > 0 and m > 0, "Expected a nonempty 3-CNF")
    # Decimal columns from most to least significant are x1 ... xn, C1 ... Cm.
    variables = [10 ** (n + m - i - 1) for i in range(n)]
    columns = [10 ** (m - j - 1) for j in range(m)]
    numbers = [v for v in variables for _ in range(2)]
    for clause, column in zip(clauses, columns):
        check(len(clause) == 3 and len({abs(lit) for lit in clause}) == 3, clause)
        for literal in clause:
            check(1 <= abs(literal) <= n, literal)
            # Entries 2*i and 2*i+1 mean True and False for variable i+1.
            numbers[2*(abs(literal)-1) + (literal < 0)] += column
        numbers.extend([column, 2*column])
    target = sum(variables) + 4*sum(columns)
    extra = 2*target - sum(numbers)
    check(extra == 2*sum(columns) > 0, "Invalid extra item")
    numbers.append(extra)
    check(len(numbers) == 2*(n+m)+1 and sum(numbers) == 2*target, "Invalid reduction")
    return Instance(n, clauses, tuple(numbers), target)
