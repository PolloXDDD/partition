# Contraejemplos para `hybrid_pi_partition`

Esta entrada de **11 enteros** falla con las tres definiciones del [cuaderno original](https://github.com/PolloXDDD/partition/blob/833b55489771018956cee3513806f793d2397619/Deterministic_Code_for_the_Partition_Problem_%28NP_Complete%29_in_Polynomial_Time%20%284%29.ipynb), tanto con sus parámetros predeterminados como con los de sus ejemplos. Conserva el orden indicado.

```python
hybrid_pi_partition([10, 10, 5, 10, 8, 5, 5, 8, 8, 13, 8])
```

Hay una partición evidente. Se cumple **10 + 10 + 10 + 5 + 5 + 5 = 8 + 8 + 8 + 8 + 13 = 45**.

Después de ejecutar las celdas en orden, la llamada anterior devuelve

```python
{'phase': 'balancing', 'result': None, 'steps': 100001, 'msg': 'Abort safety',
 'attempts_phase1': 400, 'phase1_msg': 'No partition found', 'pi_digits_used': 4000}
```

El balanceo parte de sumas 43 y 47. Pasa un 5 a la izquierda y queda en 48 y 42. El mínimo de la izquierda también es 5, así que vuelve al estado inicial como multiconjunto. Repite este ciclo hasta abortar.

## Dos variantes verificadas

- Con los 400 intentos predeterminados de la última celda, también falla `[7, 7, 4, 9, 7, 7, 7, 9, 9, 4]`. Cinco sietes suman 35, igual que tres nueves y dos cuatros. Si se le permiten 500 intentos, acierta en el 412.
- Con solo dos valores distintos, `[6, 6, 6, 7, 6, 7, 6, 6, 7, 6, 7, 7, 7]` falla en todas las configuraciones del cuaderno. Siete seises y seis sietes suman 42 por lado. El balanceo alterna entre (38, 46) y (44, 40).

Se ejecutaron las celdas completas sin modificar el archivo. El fallo demostrado es un falso negativo. El límite de pasos del balanceo impide atribuirle tiempo exponencial a partir del ciclo.

## Reproducción

En la raíz del repositorio, con Python 3 y `mpmath` 1.3.0, ejecuta

```sh
python verificar.py
```

El [verificador](verificar.py) valida las particiones y las multiplicidades de los casos de 10 y 11 números. Ejecuta cada celda de código completa en el orden original y comprueba cada versión antes de que la siguiente la reemplace. También compara la huella SHA-256 del archivo antes y después. La primera definición realiza 10 000 001 pasos de balanceo por cada fallo, así que la prueba puede tardar unos segundos.

## Longitud mínima

El [certificado de minimalidad](MINIMALIDAD.md) prueba que no hay fallos más cortos, incluso permitiendo enteros de cualquier tamaño. El mínimo es **10** para los 400 intentos predeterminados de la última celda y **11** para cualquiera de las configuraciones de 500 y 1 000 intentos del cuaderno. Para comprobarlo, ejecuta `python minimalidad.py`.

## Fallos que persisten con cualquier cantidad de intentos

El [análisis del barajado](FAMILIAS.md) da un caso de 21 enteros y dos familias infinitas. Una empieza con la lista ordenada `[11]*11 + [13]*11 + [22]`. Su solución es 11 × 11 + 22 = 11 × 13 = 143. Ninguna secuencia de dígitos decimales permite encontrarla con el barajado original.

Los [diez casos de prueba](casos.py) incluyen ambos lados de cada solución, en el orden de entrada utilizado para reproducir el fallo.

## Más rondas y barajados con semilla

La [comparación de presupuestos](EXPERIMENTOS.md) incluye los CSV de cada método. La semilla 74 con `random.Random(74).shuffle` resolvió los diez casos en un máximo de 2 859 intentos por entrada. Con π y su barajado original se resuelven seis.
