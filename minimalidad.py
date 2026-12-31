"""Certificado finito de longitud mínima, sin acotar los enteros de entrada."""

from verificar import comprobar, ejecutar_celdas


def cobertura(n, ordenes):
    # Las apariciones repetidas de un mismo valor tienen índices distintos.
    prefijos = {frozenset()}
    for orden in ordenes:
        for k in range(1, n):
            prefijos.add(frozenset(orden[:k]))

    universo = frozenset(range(n))
    sin_lado = []
    sin_garantia = []
    # Un representante por corte no trivial. El lado A contiene el índice 0.
    for mascara in range(1, (1 << n) - 1, 2):
        a = frozenset(i for i in universo if mascara & (1 << i))
        b = universo - a
        if a in prefijos or b in prefijos:
            continue
        sin_lado.append(a)
        # Si i es un mínimo global, basta empezar por su lado sin i.
        for i in universo:
            lado = a if i in a else b
            if lado - {i} not in prefijos:
                sin_garantia.append((a, i))
                break
    return len(sin_lado), len(sin_garantia)


def certificar():
    for celda, espacio in ejecutar_celdas():
        configuraciones = {
            2: [(1000, 100000), (500, 5000)],
            4: [(400, 20000)],
            6: [(400, 20000), (500, 20000)],
        }
        for intentos, cantidad in configuraciones[celda]:
            digitos = espacio["get_pi_digits"](cantidad)
            print(f"Celda {celda}, K={intentos}, pi_digits_count={cantidad}")
            print(" n | cortes | sin lado como prefijo | sin garantía")
            limite = 9 if intentos == 400 else 10
            for n in range(2, limite + 1):
                posiciones = list(range(n))
                indice = 0
                ordenes = []
                for _ in range(intentos):
                    orden, indice = espacio["fisher_yates_pi_shuffle"](
                        posiciones, digitos, indice
                    )
                    ordenes.append(orden)
                    if indice >= len(digitos):
                        break
                comprobar(len(ordenes) == intentos, (celda, n, indice))
                faltan, abiertos = cobertura(n, ordenes)
                cortes = (1 << (n - 1)) - 1
                print(f"{n:2} | {cortes:6} | {faltan:21} | {abiertos:12}")
                comprobar(abiertos == 0, (celda, intentos, n, abiertos))
    print("Todos los tamaños inferiores quedan cubiertos.")


if __name__ == "__main__":
    certificar()
