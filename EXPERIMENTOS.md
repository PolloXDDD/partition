# ¿Basta con aumentar los intentos?

La semilla **74** con `random.Random(74).shuffle` resolvió los diez casos en un máximo de **2 859** intentos por entrada. Con el barajado decimal del cuaderno, seis se resuelven y cuatro son imposibles para [cualquier secuencia de dígitos](FAMILIAS.md). Todas las soluciones se validaron por suma y multiplicidad.

## Comparación inicial

| Caso | Suma por lado | Primer acierto con π hasta 100 000 | Primer acierto con shuffle y semilla 74 | Semillas que aciertan con shuffle en 10 000 |
|---|---:|---:|---:|---:|
| A10 | 35 | 412 | 94 | 101/101 |
| B11 | 45 | 1 362 | 64 | 101/101 |
| C11 | 30 | 524 | 13 | 101/101 |
| D13 | 42 | 1 270 | 320 | 101/101 |
| E11 | 28 | 479 | 4 | 101/101 |
| F12 | 35 | 520 | 139 | 101/101 |
| G21 | 203 | Ninguno | 2 859 | 17/101 |
| H21 | 201 | Ninguno | 2 859 | 27/101 |
| I23 | 132 | Ninguno | 1 768 | 12/101 |
| J23 | 143 | Ninguno | 1 768 | 9/101 |

Hay una sola semilla que resuelve los diez casos con 10 000 intentos entre las 101 ensayadas. La 74 se identificó **después** de realizar el barrido. Esto es un resultado sobre los [diez casos](casos.py), sin garantía para entradas nuevas.

## Diseño

[experimento.py](experimento.py) carga las celdas íntegras del archivo con huella verificada. Ensaya la definición que queda activa al final del cuaderno. Solo en las variantes con semilla cambia temporalmente la función de barajado en memoria. Al terminar cada llamada se restaura la original. El selector voraz, el balanceo y los límites de seguridad se ejecutan tal como están escritos.

- [solo_K](datos/solo_K.csv) cambia únicamente K. Con 20 000 dígitos hay como máximo ⌈20 000 / (n−1)⌉ barajados. El cuaderno comprueba el tope al final de cada intento y recicla dígitos por módulo en el último bloque si es necesario.
- [pi](datos/pi.csv) reserva (n−1)K + 1 dígitos del propio cuaderno. Así cada intento dispone de todos sus dígitos y el tope activo es K.
- [digitos](datos/digitos.csv) genera bloques de dígitos con `Random(seed).choices` y pasa cada bloque al barajado del cuaderno. Se prueban 0, 1, 7, 42 y 2026.
- [uniforme](datos/uniforme.csv) usa `Random(seed).shuffle` sobre una copia de la entrada. Se prueban las semillas 0 a 99 y 2026, incluidas las cinco del experimento anterior.

En las dos variantes con semilla se reinicia el generador al comenzar cada combinación de entrada, semilla y presupuesto. Avanza entre intentos. Ninguna de ellas consume dígitos de π. Las distintas rondas de un mismo ensayo son prefijos de la misma secuencia, lo que permite comparar los presupuestos sin cambiar las permutaciones iniciales. El algoritmo termina al encontrar la primera solución.

## Repetir este corte

Se usaron Python 3.12.14, mpmath 1.3.0 y su backend opcional gmpy2 2.2.1. Generar millones de dígitos puede llevar tiempo. Cada comando escribe un archivo nuevo.

```sh
python experimento.py solo_K control.csv
python experimento.py pi original.csv --k 10000 100000
python experimento.py digitos decimales.csv --k 10000 100000
python experimento.py uniforme barajado.csv --k 10000 --semillas $(seq 0 99) 2026
```

Para reproducir solo la semilla que resuelve los diez casos

```sh
python experimento.py uniforme semilla74.csv --k 10000 --semillas 74
```
