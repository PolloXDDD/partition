"""Reproduce los fallos con las celdas completas del cuaderno, en orden."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

ARCHIVO = Path(__file__).with_name(
    "Deterministic_Code_for_the_Partition_Problem_(NP_Complete)_in_Polynomial_Time (4).ipynb"
)
HUELLA = "68b94b4573001e78d5519972fd39a7a1eb5325a7e6abf76fb5dc5a2b9c323477"

DIEZ = [7, 7, 4, 9, 7, 7, 7, 9, 9, 4]
ONCE = [10, 10, 5, 10, 8, 5, 5, 8, 8, 13, 8]


def comprobar(condicion, detalle):
    if not condicion:
        raise AssertionError(detalle)


def testigo(entrada, lado_a, lado_b):
    comprobar(all(type(x) is int and x > 0 for x in entrada), entrada)
    comprobar(Counter(lado_a + lado_b) == Counter(entrada), (lado_a, lado_b))
    comprobar(sum(lado_a) == sum(lado_b), (sum(lado_a), sum(lado_b)))


def leer_cuaderno():
    datos = ARCHIVO.read_bytes()
    comprobar(sha256(datos).hexdigest() == HUELLA, "El cuaderno difiere del original")
    return json.loads(datos)["cells"]


def ejecutar_celdas():
    espacio = {"__name__": "__main__"}
    for numero, celda in enumerate(leer_cuaderno(), start=1):
        if celda["cell_type"] == "code":
            codigo = "".join(celda["source"])
            exec(compile(codigo, f"{ARCHIVO.name}#{numero}", "exec"), espacio)
            # Comprobar esta versión antes de que la redefina la celda siguiente.
            yield numero, espacio
    leer_cuaderno()  # Verificar otra vez la huella después de todas las llamadas.


def verificar():
    testigo(DIEZ, [7] * 5, [4] * 2 + [9] * 3)
    testigo(ONCE, [10] * 3 + [5] * 3, [8] * 4 + [13])

    for numero, espacio in ejecutar_celdas():
        funcion = espacio["hybrid_pi_partition"]
        opciones = [{}]  # Usar los parámetros predeterminados de la definición.
        if numero == 2:
            opciones.append({"K": 500, "pi_digits_count": 5000})
        if numero == 6:
            opciones.append({"K": 500, "pi_digits_count": 20000})

        for parametros in opciones:
            k = parametros.get("K", 1000 if numero == 2 else 400)
            for entrada in (DIEZ, ONCE):
                salida = funcion(entrada.copy(), **parametros)
                print(f"Celda {numero}, {parametros or 'por defecto'}, n={len(entrada)}")
                print(salida, flush=True)
                if entrada == DIEZ and k >= 500:
                    # Control positivo. El primer acierto llega en el intento 412.
                    comprobar(salida["attempts"] == 412, salida)
                    testigo(entrada, *salida["result"])
                    continue
                esperado = {
                    "phase": "balancing", "result": None,
                    "steps": 10_000_001 if numero == 2 else 100_001,
                    "msg": "Abort safety", "attempts_phase1": k,
                    "phase1_msg": "Out of pi digits" if numero == 2 and k == 500
                                  else "No partition found",
                }
                if numero != 2:
                    esperado["pi_digits_used"] = (len(entrada) - 1) * k
                comprobar(salida == esperado, salida)
    print("Pruebas superadas. El cuaderno sigue intacto.")


if __name__ == "__main__":
    verificar()
