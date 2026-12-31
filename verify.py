"""Run the complete, unedited notebook cells and verify both minimum examples."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

NOTEBOOK = Path(__file__).with_name(
    "Deterministic_Code_for_the_Partition_Problem_(NP_Complete)_in_Polynomial_Time (4).ipynb"
)
EXPECTED_SHA256 = "68b94b4573001e78d5519972fd39a7a1eb5325a7e6abf76fb5dc5a2b9c323477"

TEN = [7, 7, 4, 9, 7, 7, 7, 9, 9, 4]
ELEVEN = [10, 10, 5, 10, 8, 5, 5, 8, 8, 13, 8]


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)


def verify_partition(numbers, left, right):
    check(all(type(x) is int and x > 0 for x in numbers), numbers)
    check(Counter(left + right) == Counter(numbers), (left, right))
    check(sum(left) == sum(right), (sum(left), sum(right)))


def read_notebook():
    data = NOTEBOOK.read_bytes()
    check(sha256(data).hexdigest() == EXPECTED_SHA256, "Notebook differs from original")
    return json.loads(data)["cells"]


def execute_cells():
    namespace = {"__name__": "__main__"}
    for number, cell in enumerate(read_notebook(), start=1):
        if cell["cell_type"] == "code":
            code = "".join(cell["source"])
            exec(compile(code, f"{NOTEBOOK.name}#{number}", "exec"), namespace)
            # Test each definition before the next cell redefines it.
            yield number, namespace
    read_notebook()  # Check the file hash again after running all cells.


def verify():
    verify_partition(TEN, [7] * 5, [4] * 2 + [9] * 3)
    verify_partition(ELEVEN, [10] * 3 + [5] * 3, [8] * 4 + [13])

    for number, namespace in execute_cells():
        hybrid = namespace["hybrid_pi_partition"]
        options = [{}]  # Use the defaults from the current definition.
        if number == 2:
            options.append({"K": 500, "pi_digits_count": 5000})
        if number == 6:
            options.append({"K": 500, "pi_digits_count": 20000})

        for parameters in options:
            k = parameters.get("K", 1000 if number == 2 else 400)
            for numbers in (TEN, ELEVEN):
                output = hybrid(numbers.copy(), **parameters)
                print(f"Cell {number}, {parameters or 'defaults'}, n={len(numbers)}")
                print(output, flush=True)
                if numbers == TEN and k >= 500:
                    # Positive control. The first success occurs on attempt 412.
                    check(output["attempts"] == 412, output)
                    verify_partition(numbers, *output["result"])
                    continue
                expected = {
                    "phase": "balancing", "result": None,
                    "steps": 10_000_001 if number == 2 else 100_001,
                    "msg": "Abort safety", "attempts_phase1": k,
                    "phase1_msg": "Out of pi digits" if number == 2 and k == 500
                                  else "No partition found",
                }
                if number != 2:
                    expected["pi_digits_used"] = (len(numbers) - 1) * k
                check(output == expected, output)
    print("All checks passed. The notebook is unchanged.")


if __name__ == "__main__":
    verify()
