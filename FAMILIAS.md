# Cuando ningún número de rondas basta

La limitación está en `fisher_yates_pi_shuffle`. Para cada índice `i` de mayor a menor, el cuaderno usa

```python
d = int(pi_digits[i_pi % len(pi_digits)])
j = d % (i+1)
lst[i], lst[j] = lst[j], lst[i]
```

Como d es un solo dígito decimal, siempre se cumple **0 ≤ j ≤ 9**. Los índices se cuentan desde cero. Esto tiene dos consecuencias que valen para *cualquier* secuencia de dígitos, sea π o una secuencia con semilla.

- El elemento original de índice 10 acaba entre los primeros 10. Hasta el paso i = 10 nadie lo ha movido. En ese paso entra en una de las posiciones 0 a 9 y ya no puede salir.
- Para k ≥ 11 y k menor que la longitud, los elementos originales de índices k−1 y k acaban entre los primeros k. Al hacer i = k el segundo entra en los primeros 10 y el primero sigue donde estaba. Las operaciones restantes solo permutan los primeros k.

## G21, un caso de 21 números

```python
x = [22] + [20]*9 + [3, 5, 20] + [22]*8
```

Su partición es **3 + 10 × 20 = 5 + 9 × 22 = 203**. Es única salvo intercambiar los lados. Para sumar 203 se debe tomar exactamente uno de los dos impares. El lado que lleva el 3 debe cumplir 10a + 11b = 100, donde a y b son las cantidades de 20 y de 22. Módulo 10, b es múltiplo de 10 y hay solo nueve copias de 22. Así que b = 0 y a = 10.

El 3 original ocupa el índice 10 y el 5 el índice 11. El 3 está entre los primeros 10 tras el barajado y el 5 entre los primeros 11.

- Para obtener solo el lado de 5 y 22, el algoritmo tendría que descartar el 3. Antes de verlo pudo tomar a lo sumo nueve de los diez elementos de ese lado. Todavía le faltan al menos 5, así que acepta el 3.
- Para obtener solo el lado de 3 y 20, tendría que descartar el 5. Antes de verlo pudo tomar a lo sumo nueve veintes, pues entre las primeras diez posiciones está el 3. Todavía le faltan al menos 20, así que acepta el 5.

Ambas posibilidades se contradicen con la selección voraz. El balanceo tampoco ayuda. Empieza con sumas (202, 204), mueve el 3, pasa a (205, 201) y devuelve el 3. El estado se repite hasta `Abort safety`.

El caso H21 de [casos.py](casos.py) sustituye (3, 5) por (1, 3). El mismo argumento da objetivo 201. Las sumas izquierdas del balanceo recorren 202 → 182 → 183 → 186 → 206 → 205 → 202, recuperando ambos multiconjuntos.

### Por qué 21 es el mínimo si se exige fallar con todas las secuencias decimales

Esta afirmación es más fuerte que fallar con un prefijo concreto de π. Para n ≤ 10, cualquier permutación se puede producir eligiendo un dígito por paso. Para 11 ≤ n ≤ 20, se puede elegir **cualquier** conjunto de diez posiciones originales que incluya la 10 y colocarlo al principio.

Para verlo, reservemos las otras nueve posiciones deseadas. Al procesar i desde n−1 hasta 11, se elige siempre una de las primeras diez casillas que no contenga un elemento reservado. Existe porque solo se reservaron nueve. Así, cada elemento reservado que ya entró se conserva y los demás entran cuando les llega el turno. En i = 10 se coloca el elemento de índice 10 en la casilla que queda libre. Finalmente se pueden ordenar esas diez posiciones de cualquier manera.

Si un lado de una solución tiene como máximo nueve elementos, se puede incluir en esas diez posiciones y colocarlo al comienzo. Si ambos lados tienen diez, se elige el que contiene el índice 10. El algoritmo acertaría con esa secuencia de dígitos. Esto demuestra la cota sin suponer que π contenga ninguna cadena concreta.

## I23 y una familia con solo dos valores

Para cualquier entero m ≥ 11, usar

```python
x = [m] + [m+1]*(m-1) + [m]*m + [m+1]
```

Los m+1 ejemplares de m y los m ejemplares de m+1 suman **T = m(m+1)** por lado. Como m y m+1 son coprimos, para sumar T se deben usar todos los ejemplares de un solo valor. Basta reducir la igualdad módulo m.

Las posiciones m−1 y m tienen valores distintos. Ambas caen entre las primeras m. El algoritmo acepta esos m elementos porque ninguno supera m+1. Ya mezcló valores, así que no puede acertar. El balanceo empieza con T−1 a la izquierda, pasa a T+m−1 al mover un m y vuelve a T−1 al devolverlo.

## J23 y una familia ya ordenada

Para cualquier entero impar m ≥ 11, usar

```python
x = [m]*m + [m+2]*m + [2*m]
```

Un lado suma **m² + 2m** con todos los m y el 2m. El otro suma lo mismo con todos los m+2. Esta solución es única. En el lado que no usa 2m, la cantidad de copias de m debe ser múltiplo de m+2, pues m y m+2 son coprimos. Solo hay m copias, así que no usa ninguna.

Los primeros m incluyen un m y un m+2 por la misma propiedad del barajado. Si hasta ese cruce solo ha aceptado valores m+2, le falta al menos m+2 y acepta el m. Si solo ha aceptado elementos del otro lado, le faltan al menos dos de sus m+1 elementos y acepta el m+2, pues 2m > m+2. En ambos casos se pierden las dos soluciones posibles.

La suma inicial izquierda es m². Al mover dos veces m+2 llega a T+4. Después mueve un m a la derecha y lo devuelve, repitiendo el ciclo. Por ejemplo, con m = 11 los lados correctos suman 143 y el balanceo recorre 121 → 134 → 147 → 136 → 147.

Estas pruebas explican los falsos negativos del barajado decimal. Un barajado que sí pueda elegir cualquier índice entre 0 e i deja de estar sujeto a la restricción demostrada.
