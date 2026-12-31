"""Test inputs in their exact order, with explicit witnesses."""

from verify import TEN, ELEVEN, verify_partition


def two_values(m):
    """A family that fails for every decimal digit stream, m >= 11."""
    if m < 11:
        raise ValueError("Expected m >= 11")
    return [m] + [m + 1] * (m - 1) + [m] * m + [m + 1]


def sorted_case(m):
    """Sorted family for odd m >= 11."""
    if m < 11 or m % 2 == 0:
        raise ValueError("Expected an odd m >= 11")
    return [m] * m + [m + 2] * m + [2 * m]


# Each entry holds (input, left witness, right witness). Input order matters.
CASES = {
    "A10": (TEN, [7] * 5, [4] * 2 + [9] * 3),
    "B11": (ELEVEN, [10] * 3 + [5] * 3, [8] * 4 + [13]),
    "C11": ([5, 5, 5, 6, 6, 5, 5, 6, 6, 6, 5], [5] * 6, [6] * 5),
    "D13": ([6, 6, 6, 7, 6, 7, 6, 6, 7, 6, 7, 7, 7], [6] * 7, [7] * 6),
    "E11": ([4, 4, 4, 7, 7, 4, 7, 4, 4, 7, 4], [4] * 7, [7] * 4),
    "F12": ([7, 5, 7, 7, 7, 5, 7, 5, 5, 5, 5, 5], [7] * 5, [5] * 7),
    "G21": ([22] + [20] * 9 + [3, 5, 20] + [22] * 8,
            [3] + [20] * 10, [5] + [22] * 9),
    "H21": ([22] + [20] * 9 + [1, 3, 20] + [22] * 8,
            [1] + [20] * 10, [3] + [22] * 9),
    "I23": (two_values(11), [11] * 12, [12] * 11),
    "J23": (sorted_case(11), [11] * 11 + [22], [13] * 11),
}

for case in CASES.values():
    verify_partition(*case)
