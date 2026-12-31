"""Ensayos de presupuesto y de barajado aislados sobre la última definición."""

import argparse
import csv
import random
import sys
from contextlib import redirect_stdout
from pathlib import Path

from casos import CASOS
from verificar import comprobar, ejecutar_celdas, leer_cuaderno, testigo

PRESUPUESTOS = [10_000, 100_000, 1_000_000, 10_000_000]
SEMILLAS = [0, 1, 7, 42, 2026]
CAMPOS = [
    "metodo", "caso", "n", "objetivo", "K", "semilla", "pi_digits_count",
    "intentos", "pi_digits_used", "fase", "mensaje_fase1", "pasos_balanceo",
    "mensaje_final", "lado_a", "lado_b",
]


def preparar():
    # Se conservan los ejemplos y las redefiniciones originales. Sus mensajes
    # van a stderr para que la tabla de resultados sea un CSV independiente.
    with redirect_stdout(sys.stderr):
        for numero, espacio in ejecutar_celdas():
            pass
    comprobar(numero == 6, numero)
    return espacio


def barajado(metodo, semilla, original):
    rng = random.Random(semilla)

    def permutar(seq, pi_digits, start_idx):
        if metodo == "digitos":
            # Mantener exactamente el cálculo de j del barajado original.
            decimales = rng.choices("0123456789", k=len(seq) - 1)
            copia, _ = original(seq, decimales, 0)
        elif metodo == "uniforme":
            copia = seq[:]
            rng.shuffle(copia)
        else:
            raise ValueError(metodo)
        # Ninguna variante consume el búfer de pi. K sigue limitando el bucle.
        return copia, start_idx

    return permutar


def ensayo(espacio, metodo, nombre, k, semilla):
    entrada, a, b = CASOS[nombre]
    testigo(entrada, a, b)
    n = len(entrada)
    original = espacio["fisher_yates_pi_shuffle"]
    parametros = {"K": k}
    if metodo == "pi":
        # Un dígito extra para que el tope activo sea K, no el fin del búfer.
        parametros["pi_digits_count"] = (n - 1) * k + 1
    elif metodo in ("digitos", "uniforme"):
        espacio["fisher_yates_pi_shuffle"] = barajado(metodo, semilla, original)
    elif metodo != "solo_K":
        raise ValueError(metodo)
    try:
        salida = espacio["hybrid_pi_partition"](entrada.copy(), **parametros)
    finally:
        espacio["fisher_yates_pi_shuffle"] = original

    cantidad = parametros.get("pi_digits_count", 20_000)
    intentos = salida.get("attempts", salida.get("attempts_phase1"))
    usados = salida["pi_digits_used"]
    limite = k
    if metodo in ("solo_K", "pi"):
        limite = min(k, (cantidad + n - 2) // (n - 1))
        comprobar(usados == intentos * (n - 1), salida)
    else:
        comprobar(usados == 0, salida)
    comprobar(1 <= intentos <= limite, salida)
    if salida["result"] is None:
        comprobar(salida["msg"] == "Abort safety", salida)
        comprobar(salida["steps"] == 100_001 and intentos == limite, salida)
        lado_a = lado_b = ""
    else:
        izq, der = salida["result"]
        testigo(entrada, izq, der)
        lado_a = " ".join(map(str, izq))
        lado_b = " ".join(map(str, der))

    return [
        metodo, nombre, n, sum(a), k, semilla, cantidad, intentos, usados,
        salida["phase"], salida.get("phase1_msg", salida["msg"]),
        salida.get("steps", 0), salida["msg"], lado_a, lado_b,
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metodo", choices=["solo_K", "pi", "digitos", "uniforme"])
    parser.add_argument("salida", type=Path, help="Archivo CSV nuevo")
    parser.add_argument("--k", nargs="+", type=int, default=PRESUPUESTOS)
    parser.add_argument("--casos", nargs="+", choices=list(CASOS), default=list(CASOS))
    parser.add_argument("--semillas", nargs="+", type=int, default=SEMILLAS)
    args = parser.parse_args()
    espacio = preparar()
    semillas = [None] if args.metodo in ("solo_K", "pi") else args.semillas
    orden = sorted(args.casos, key=lambda c: -len(CASOS[c][0]))
    with args.salida.open("x", newline="", encoding="utf-8") as archivo:
        tabla = csv.writer(archivo, lineterminator="\n")
        tabla.writerow(CAMPOS)
        for k in args.k:
            for semilla in semillas:
                for caso in orden:
                    fila = ensayo(espacio, args.metodo, caso, k, semilla)
                    tabla.writerow(fila)
                    archivo.flush()
                    print(args.metodo, k, semilla, caso, fila[7], fila[12], flush=True)
    leer_cuaderno()


if __name__ == "__main__":
    main()
