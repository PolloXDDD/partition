"""Fast, offline regression checks for the script, the new notebook and the adapter."""

import ast
import contextlib
import csv
import io
import json
import random
import unittest
from pathlib import Path

import partition_shuffle as portable
from cases import CASES
from experiment import load_original, trial
from verify import read_notebook, verify_partition

ROOT = Path(__file__).resolve().parent


class ShuffleTests(unittest.TestCase):
    def test_seed_74_matches_recorded_attempts_and_ordered_outputs(self):
        with (ROOT / "data/shuffle.csv").open(encoding="utf-8") as stream:
            rows = {
                r["case"]: r for r in csv.DictReader(stream)
                if r["K"] == "10000" and r["seed"] == "74"
            }
        self.assertEqual(set(rows), set(CASES))
        for name, (numbers, _, _) in CASES.items():
            with self.subTest(case=name):
                before = numbers.copy()
                result = portable.hybrid_shuffle_partition(numbers, K=10_000, seed=74)
                self.assertEqual(numbers, before)
                self.assertEqual(result["attempts"], int(rows[name]["attempts"]))
                verify_partition(numbers, *result["result"])
                expected = tuple(list(map(int, rows[name][s].split())) for s in ("left", "right"))
                self.assertEqual(result["result"], expected)

    def test_fresh_copy_and_independent_random_state(self):
        state = random.getstate()
        numbers = CASES["A10"][0]
        shuffle = portable.make_shuffle(42)
        reference = random.Random(42)
        for _ in range(12):
            expected = numbers.copy()
            reference.shuffle(expected)
            self.assertEqual(shuffle(numbers), expected)
        self.assertEqual(random.getstate(), state)

    def test_first_hit_boundary(self):
        numbers = CASES["B11"][0]
        miss = portable.hybrid_shuffle_partition(numbers, K=63, seed=74)
        self.assertIsNone(miss["result"])
        self.assertEqual(miss["attempts_phase1"], 63)
        self.assertEqual((miss["steps"], miss["msg"]), (100_001, "Abort safety"))
        hit = portable.hybrid_shuffle_partition(numbers, K=64, seed=74)
        self.assertEqual(hit["attempts"], 64)
        verify_partition(numbers, *hit["result"])

    def test_positive_balancing_fallback(self):
        numbers = [1, 2, 3, 4]
        result = portable.hybrid_shuffle_partition(numbers, K=1, seed=0)
        self.assertEqual((result["phase"], result["steps"]), ("balancing", 2))
        verify_partition(numbers, *result["result"])

    def test_original_balance_and_greedy_scan_are_preserved(self):
        original = "".join(read_notebook()[-1]["source"])
        script = (ROOT / "partition_shuffle.py").read_text(encoding="utf-8")

        def functions(source):
            return {node.name: node for node in ast.parse(source).body
                    if isinstance(node, ast.FunctionDef)}

        old, new = functions(original), functions(script)
        # Ignore only the new balancing docstring and source formatting.
        old_balance = old["balancing_algorithm"].body
        new_balance = new["balancing_algorithm"].body[1:]
        self.assertEqual(list(map(ast.dump, old_balance)), list(map(ast.dump, new_balance)))

        def greedy_body(function):
            attempt_loop = next(node for node in function.body if isinstance(node, ast.For))
            item_loop = next(node for node in attempt_loop.body if isinstance(node, ast.For))
            # The standalone success tuple drops the unused pi index.
            for node in ast.walk(item_loop):
                if isinstance(node, ast.Return) and len(node.value.elts) == 4:
                    node.value.elts.pop()
            return ast.dump(item_loop)

        self.assertEqual(greedy_body(old["pseudo_pi_partition"]),
                         greedy_body(new["random_partition"]))

    def test_new_notebook_is_self_contained_and_in_sync(self):
        document = json.loads((ROOT / "Partition_Random_Shuffle.ipynb").read_bytes())
        scope = {}
        for cell in document["cells"]:
            if cell["cell_type"] != "code":
                continue
            code = "".join(cell["source"])
            if "def make_shuffle(" in code:
                self.assertIn(code, (ROOT / "partition_shuffle.py").read_text(encoding="utf-8"))
            captured = io.StringIO()
            with contextlib.redirect_stdout(captured):
                exec(compile(code, "Partition_Random_Shuffle.ipynb", "exec"), scope)
            expected = "".join("".join(out["text"]) for out in cell["outputs"])
            self.assertEqual(captured.getvalue(), expected)
        self.assertEqual(scope["inputs"], {name: entry[0] for name, entry in CASES.items()})

    def test_original_notebook_adapter(self):
        try:
            import mpmath  # noqa: F401
        except ImportError:
            self.skipTest("Install mpmath to run the original notebook adapter")
        with contextlib.redirect_stderr(io.StringIO()):
            namespace = load_original()
        shuffle = namespace["fisher_yates_pi_shuffle"]
        for name, (numbers, _, _) in CASES.items():
            for seed, k in ((74, 10_000), (7, 50)):
                with self.subTest(case=name, seed=seed, k=k):
                    row = trial(namespace, "shuffle", name, k, seed)
                    self.assertIs(namespace["fisher_yates_pi_shuffle"], shuffle)
                    result = portable.hybrid_shuffle_partition(numbers, K=k, seed=seed)
                    self.assertEqual(result.get("attempts", result.get("attempts_phase1")), row[7])
                    self.assertEqual(result["msg"], row[12])
                    self.assertEqual(result.get("steps", 0), row[11])
                    if result["result"] is not None:
                        self.assertEqual([" ".join(map(str, side)) for side in result["result"]],
                                         row[13:15])


if __name__ == "__main__":
    unittest.main()
