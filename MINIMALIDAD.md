# Por qué no hay un contraejemplo más corto

Se mide la longitud por el **número de elementos**, contando repeticiones. Se consideran las cinco llamadas del cuaderno, con sus propios límites. Los enteros pueden ser arbitrariamente grandes.

## Dos garantías de éxito de la primera fase

Fijemos una partición válida de las posiciones en dos lados A y B de suma T. Distinguir posiciones permite tratar correctamente las repeticiones. Las permutaciones dependen de la longitud y de los dígitos de π. Por eso se puede ejecutar el barajado del cuaderno sobre una lista de índices.

1. **Un lado completo al inicio.** Si una permutación empieza por todos los índices de A, en cualquier orden, el algoritmo acepta esos elementos. Sus sumas parciales nunca exceden T. Lo mismo vale para B.
2. **Un lado al que solo le falta un mínimo.** Sea i una posición de valor mínimo global m. Si una permutación empieza por el lado de i excepto i, el algoritmo llega a T − m. A partir de ahí descarta cada valor mayor que m y el primer valor igual a m completa la suma. Como i sigue disponible, necesariamente acierta. Los empates también sirven.

El [certificado ejecutable](minimalidad.py) enumera una vez cada división no trivial de las posiciones, fijando la posición 0 en A. Son 2^(n−1) − 1 divisiones. Si no encuentra un prefijo del primer tipo, prueba el segundo **para cada posible posición del mínimo**. La permutación que garantiza el acierto puede depender de esa posición.

## Resultado de la enumeración

| Intentos K | Dígitos | n | Divisiones por longitud | Sin prefijo de un lado completo | Sin ninguna garantía |
|---:|---:|---:|---:|---:|---:|
| 400 | 20 000 | 2 a 8 | de 1 a 127 | 0 | 0 |
| 400 | 20 000 | 9 | 255 | 1 | 0 |
| 500 | 5 000 o 20 000 | 2 a 9 | de 1 a 255 | 0 | 0 |
| 500 | 5 000 o 20 000 | 10 | 511 | 3 | 0 |
| 1 000 | 100 000 | 2 a 10 | de 1 a 511 | 0 | 0 |

El código vuelve a generar las permutaciones de cada definición por separado. En las longitudes de la tabla siempre hay suficientes dígitos para los K intentos. Se puede repetir la enumeración con `python minimalidad.py`.

### Un ejemplo de la comprobación con nueve elementos

Usando índices desde 0, el único corte que no aparece directamente en 400 intentos es A = {3, 4, 6, 7}, B = {0, 1, 2, 5, 8}. Bastan dos intentos para cubrirlo.

- El intento 7 empieza por `[4, 7, 6, 2, 3]`. Tras los tres primeros valores falta exactamente el valor de la posición 3. Si el de la 2 es igual o mayor, se completa el objetivo en la posición 2 o en la 3.
- El intento 26 empieza por `[5, 8, 1, 0, 3, 2]`. Tras los cuatro primeros valores falta el de la posición 2. Si el de la 3 es mayor, se descarta y el de la 2 completa la suma.

Esto cubre cualquier relación entre ambos valores.

## Conclusión

Con una sola entrada positiva es imposible partir la suma en dos. Si se admite la lista vacía, el balanceo la reconoce. Para todas las demás longitudes inferiores a las de los [contraejemplos](README.md), la primera fase ya garantiza un acierto en cualquier instancia soluble. Junto con las ejecuciones de [verificar.py](verificar.py), esto prueba la longitud mínima de **10** con K = 400 y de **11** con las configuraciones de 500 y 1 000 intentos indicadas arriba. El caso de 11 es, por tanto, mínimo para fallar en todas a la vez.
