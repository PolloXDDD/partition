"""Check the reduction in both directions, including one successful end-to-end run."""

import itertools
import unittest
from collections import Counter

from partition_shuffle import hybrid_shuffle_partition
from sat.check import check_case, load_cases
from sat.reduction import reduce_3sat

TOY = [(1, 2, 3), (-1, 2, 3), (1, -2, -3)]


class ReductionTests(unittest.TestCase):
    def test_small_formula(self):
        instance = reduce_3sat(3, TOY)
        self.assertEqual(instance.numbers, (100101, 100010, 10110, 10001, 1110, 1001,
                                            100, 200, 10, 20, 1, 2, 222))
        self.assertEqual(instance.target, 111444)
        valid = set()
        for assignment in itertools.product("01", repeat=3):
            bits = "".join(assignment)
            satisfied = all(any((bits[abs(lit) - 1] == "1") == (lit > 0) for lit in clause)
                            for clause in TOY)
            if satisfied:
                valid.add(bits)
                instance.encode_witness(bits)
            else:
                with self.assertRaises(AssertionError):
                    instance.encode_witness(bits)

        # Check every subset of this one 13-item control, with its complement.
        decoded = Counter()
        for mask in range(1 << len(instance.numbers)):
            a = [x for i, x in enumerate(instance.numbers) if (mask >> i) & 1]
            if sum(a) != instance.target:
                continue
            b = [x for i, x in enumerate(instance.numbers) if not ((mask >> i) & 1)]
            decoded[instance.decode_partition(a, b)] += 1
        self.assertEqual(decoded, Counter({bits: 2 for bits in valid}))

    def test_shuffle_solution_decodes_to_sat(self):
        instance = reduce_3sat(3, TOY)
        result = hybrid_shuffle_partition(list(instance.numbers), K=10_000, seed=74)
        self.assertEqual(result["attempts"], 64)
        self.assertEqual(instance.decode_partition(*result["result"]), "110")

    def test_repeated_filler_value(self):
        instance = reduce_3sat(3, [(1, 2, 3)])
        self.assertEqual(instance.numbers[-1], instance.numbers[-2])
        indices = instance.encode_witness("110")
        a = [instance.numbers[i] for i in indices]
        b = [x for i, x in enumerate(instance.numbers) if i not in indices]
        # Both 2s are indistinguishable. Assigning the extra item to the
        # other side also produces a valid model for this one-clause control.
        for left, right in ((a, b), (b, a)):
            bits = instance.decode_partition(left, right)
            self.assertIn(bits, {"110", "001"})
            instance.encode_witness(bits)

    def test_all_bundled_witnesses(self):
        cases = load_cases()
        self.assertEqual(len(cases), 5)
        for record in cases:
            with self.subTest(name=record["name"]):
                count, digits, moves, wrong_left, wrong_right = check_case(record)
                self.assertEqual(count, 2*digits + 1)
                self.assertGreater(min(moves, wrong_left, wrong_right), 0)


if __name__ == "__main__":
    unittest.main()
