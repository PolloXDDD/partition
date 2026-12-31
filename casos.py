"""Entradas, en el orden ensayado, con sus particiones explícitas."""

from verificar import DIEZ, ONCE, testigo


def dos_valores(m):
    """Familia que falla con cualquier secuencia de dígitos decimales, m >= 11."""
    if m < 11:
        raise ValueError("Se requiere m >= 11")
    return [m] + [m + 1] * (m - 1) + [m] * m + [m + 1]


def ordenada(m):
    """Familia creciente para m impar y m >= 11."""
    if m < 11 or m % 2 == 0:
        raise ValueError("Se requiere m impar con m >= 11")
    return [m] * m + [m + 2] * m + [2 * m]


# Cada fila contiene (entrada, lado A, lado B). El orden afecta al cuaderno.
CASOS = {
    "A10": (DIEZ, [7] * 5, [4] * 2 + [9] * 3),
    "B11": (ONCE, [10] * 3 + [5] * 3, [8] * 4 + [13]),
    "C11": ([5, 5, 5, 6, 6, 5, 5, 6, 6, 6, 5], [5] * 6, [6] * 5),
    "D13": ([6, 6, 6, 7, 6, 7, 6, 6, 7, 6, 7, 7, 7], [6] * 7, [7] * 6),
    "E11": ([4, 4, 4, 7, 7, 4, 7, 4, 4, 7, 4], [4] * 7, [7] * 4),
    "F12": ([7, 5, 7, 7, 7, 5, 7, 5, 5, 5, 5, 5], [7] * 5, [5] * 7),
    "G21": ([22] + [20] * 9 + [3, 5, 20] + [22] * 8,
            [3] + [20] * 10, [5] + [22] * 9),
    "H21": ([22] + [20] * 9 + [1, 3, 20] + [22] * 8,
            [1] + [20] * 10, [3] + [22] * 9),
    "I23": (dos_valores(11), [11] * 12, [12] * 11),
    "J23": (ordenada(11), [11] * 11 + [22], [13] * 11),
}

for caso in CASOS.values():
    testigo(*caso)
