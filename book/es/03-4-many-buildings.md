---
title: "No un edificio, sino cien"
---

## Dónde lo dejamos

En la carpeta `scripts` de la carpeta de trabajo `linereach_lena` está `linereach_core.py`, el núcleo de LineReach, las reglas sin mapa. Sabe hacer tres cosas:
- calcula, según la norma ITC-LAT 07, el margen desde el conductor extremo (`5.0`, `5.0`, `6.1` para las líneas de 20, 220 y 400 kV);
- convierte la etiqueta `voltage` de OpenStreetMap, el texto `"30000;12000"`, en 30,0 kV;
- coloca un edificio en su intervalo de distancia.

Los intervalos son cinco: 0–10, 10–25, 25–50, 50–100 metros y de 100 metros en adelante [1]. El límite inferior entra en el intervalo y el superior no [2]. Para eso, el archivo tiene una bifurcación `if` / `elif` / `else`, y para `distance_m = 25.0` imprime `distance 25.0 m -> band 3`.

Pero en el archivo hay una sola distancia. Para comprobar ocho distancias, siete normales y una negativa, −3,0, tuvimos que cambiar el número ocho veces y ejecutar el archivo de nuevo cada vez.

## Qué queremos saber

En el cálculo de verdad los edificios no serán siete, como las distancias de prueba de la lista de hoy, sino tantos como edificios residenciales haya en el municipio, y la herramienta tiene que repartir cada uno en su intervalo. Por tanto, hace falta saber hacer dos cosas. La primera, guardar todas las distancias juntas, con un solo nombre. La segunda, decirle a Python una sola vez: «haz con cada una lo mismo que con una». Y al final, sacar un total: cuántos edificios han quedado a menos de 25 metros, es decir, en el primer y el segundo intervalo.

El código nuevo vuelve a pertenecer al núcleo: entra una lista de números y sale una lista de intervalos y un número, el total. No hace falta mapa. Los pasos:

1. **Tomamos los datos**: la lista de distancias.
2. **Comprobamos la entrada**: cuántas distancias hay y entre qué valores.
3. **Calculamos**: repartimos cada distancia en su intervalo y contamos los edificios cercanos.
4. **Comprobamos el resultado**: calculamos el mismo número por una segunda vía y cotejamos la lista con la respuesta obtenida a mano.

Al terminar la lección, el archivo imprimirá el intervalo de cada edificio, la lista `[1, 2, 2, 3, 4, 5, 5]` y la línea `3 of 7 buildings are closer than 25 m`.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde consultarlo |
|---|---|---|---|---|
| Siete distancias de un edificio a la línea: 4,2; 10,0; 24,9; 25,0; 99,99; 100,0; 250,0 m | nuestros valores de prueba: elegidos junto a los límites de los intervalos, donde los errores son más probables | 05.12.2026 | no se aplica | en el texto de la lección |
| Límites de los intervalos | archivo de intervalos de LineReach `config/distance_bands.csv` | nuestro archivo | no se aplica | carpeta de la herramienta `linereach` |

Lo decimos con honestidad: no son edificios medidos, sino números de prueba. Las distancias reales llegarán de la geometría de los edificios y de las líneas, cuando abramos el mapa. El código que escribimos hoy no cambiará entonces. Solo cambiará de dónde llega la lista.

## La idea de la lección: una columna de la libreta de campo

Recordemos la libreta de campo. En una columna, de arriba abajo, están anotadas las medidas, una por fila. Procesar la libreta es recorrer la columna: tomamos una fila, hacemos con ella lo mismo de siempre y pasamos a la siguiente. Al pie de la página llevamos un total, que crece después de cada fila. Todo el trabajo de la lección consiste en trasladar ese orden a Python:

```
distances_m  (one column, one name)       for each row...          ...the same steps        running total
[0]   4.2    ───────────────────────────► distance_m = 4.2   ──►  band 1  ──► near? yes   near_count = 1
[1]  10.0    ───────────────────────────► distance_m = 10.0  ──►  band 2  ──► near? yes   near_count = 2
[2]  24.9    ───────────────────────────► distance_m = 24.9  ──►  band 2  ──► near? yes   near_count = 3
[3]  25.0    ───────────────────────────► distance_m = 25.0  ──►  band 3  ──► near? no    near_count = 3
 ...                                       ...                                            ...
```

La columna es una **lista**: todos los valores con un solo nombre, en orden. Recorrer la columna es un **bucle `for`**: Python va poniendo cada valor, uno tras otro, con un mismo nombre y ejecuta las mismas líneas. El total al pie de la página es un **acumulador**: un nombre que se crea antes del bucle y se modifica dentro de él en cada pasada.

Hay cinco piezas nuevas. La lista y sus partes; el bucle `for`; el acumulador y el colector; un bucle con una bifurcación dentro; y las formas cortas que hacen lo mismo en una sola línea.

## Pieza 1. La lista: una columna con un solo nombre

Una lista ya nos la hemos encontrado: la devolvía el método `split` al cortar en trozos el texto de la etiqueta. Una lista propia se escribe igual que la muestra Python: valores separados por comas, entre corchetes [3]. Abrimos **Plugins → Python Console**:

```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
```

```python
type(distances_m)
```

```
<class 'list'>
```

```python
len(distances_m)
```

```
7
```

La función integrada `len` (de length, «longitud») responde cuántos elementos hay en la lista. El nombre de la lista lo escribimos en plural, `distances_m`, porque contiene muchas distancias. Una sola distancia se llamará `distance_m`. Esta convención nos servirá dentro de un momento.

Un elemento se toma por su índice, entre corchetes. El índice se cuenta desde cero: «a cuántos pasos del principio». El último de los siete elementos tiene el índice 6:

```python
distances_m[0]
```

```
4.2
```

```python
distances_m[6]
```

```
250.0
```

```python
distances_m[7]
```

```
IndexError: list index out of range
```

También se puede contar desde el final, con índices negativos: `-1` es el último elemento, y `-2`, el penúltimo. Es cómodo cuando no se sabe de antemano la longitud de la lista:

```python
distances_m[-1]
```

```
250.0
```

Lo nuevo aquí es la **rebanada**: no un elemento, sino un trozo de la lista. Entre corchetes, separados por dos puntos, van dos índices, «desde cuál» y «hasta cuál»:

```python
distances_m[0:3]
```

```
[4.2, 10.0, 24.9]
```

Han salido tres elementos, con los índices 0, 1 y 2. El elemento con índice 3 no ha entrado. Es la misma regla que la de nuestros intervalos: **el principio entra, el final no.** Python usa el intervalo semiabierto en todas partes, y aquí por la misma razón. La longitud de la rebanada es la diferencia de los índices, 3 − 0 = 3, y dos rebanadas vecinas, `[0:3]` y `[3:7]`, encajan sin solaparse y sin hueco. Si se omite el primer número, la rebanada empieza desde el principio; si se omite el segundo, llega hasta el final:

```python
distances_m[:3]
```

```
[4.2, 10.0, 24.9]
```

```python
distances_m[3:]
```

```
[25.0, 99.99, 100.0, 250.0]
```

La rebanada, igual que `split`, no cambia la lista original, sino que devuelve una nueva.

## Pieza 2. El bucle `for`: recorrer la columna

Ahora lo principal. Queremos hacer lo mismo con cada distancia. El bucle se escribe así [4]:

```python
for distance_m in distances_m:
    print(distance_m)
```

En la consola, el bucle se teclea en dos líneas. Después de la primera, la de los dos puntos, la consola muestra `...` y espera la continuación. La segunda línea la tecleamos con una sangría de cuatro espacios, y después pulsamos **Enter** una vez más, en una línea vacía: así la consola entiende que el bucle ha terminado y lo ejecuta:

```
4.2
10.0
24.9
25.0
99.99
100.0
250.0
```

Se lee como en inglés: «para cada `distance_m` en `distances_m`». Lo vemos palabra por palabra:

- **`for`** abre el bucle.
- **`distance_m`** es el nombre con el que Python irá guardando el valor de turno. Es un nombre corriente; lo inventamos nosotros. A un nombre así se le llama variable del bucle. El singular indica que guarda una sola distancia cada vez.
- **`in distances_m`**: lo que recorremos, nuestra lista.
- **los dos puntos y el bloque con sangría**: qué hacer con cada valor. La sangría y los dos puntos funcionan igual que en la bifurcación: el bloque son las líneas con una sangría de cuatro espacios bajo la línea con dos puntos.

Esto es lo que hace Python, paso a paso:

| Pasada | Qué hace Python | Qué queda guardado en `distance_m` | Qué se imprime |
|---|---|---|---|
| 1 | toma el elemento `[0]` | `4.2` | `4.2` |
| 2 | toma el elemento `[1]` | `10.0` | `10.0` |
| 3 | toma el elemento `[2]` | `24.9` | `24.9` |
| … | … | … | … |
| 7 | toma el elemento `[6]` | `250.0` | `250.0` |
| — | no hay más elementos, el bucle ha terminado | queda `250.0` | pasa a las líneas que siguen al bucle |

En cada pasada, Python vuelve a guardar en `distance_m` el valor siguiente y ejecuta el bloque entero. El bloque está escrito una vez, pero se ejecuta siete, una por elemento. Después del bucle, en `distance_m` queda el último valor. Conviene recordarlo: de ahí sale un error silencioso, que se analiza en el apartado «Si algo falla».

Cuántas veces se repite el bucle no lo hemos escrito en ningún sitio: tantas como elementos tenga la lista. Que en la lista haya siete distancias o siete mil, el código es el mismo.

## Pieza 3. El acumulador y el colector: el total al pie de la página

El bucle por sí solo no recuerda nada: cada pasada machaca `distance_m` con el valor siguiente. Para que algo quede de las pasadas, hace falta un nombre que viva **fuera** del bucle. Necesitamos dos nombres así.

**El acumulador: un contador.** Lo creamos antes del bucle con el valor 0 y, dentro del bucle, cuando el edificio está cerca, le sumamos uno:

```python
near_count = 0
```

```python
near_count = near_count + 1
```

```python
near_count
```

```
1
```

La línea `near_count = near_count + 1` sería un disparate en matemáticas, pero en Python es natural. Recordemos la regla: Python primero reduce la parte derecha a un solo valor (toma el valor guardado en `near_count` y le suma 1) y después guarda el resultado con el nombre de la izquierda. El valor antiguo se sustituye por el nuevo, uno mayor. Esta línea tiene una forma corta que se encuentra en cualquier código:

```python
near_count += 1
```

```python
near_count
```

```
2
```

`+=` significa «suma al valor guardado con este nombre». Hace lo mismo; en el archivo dejaremos la forma completa, que se entiende mejor.

**El colector: una lista que crece.** Necesitamos el intervalo de cada edificio, en el mismo orden que las distancias. Creamos antes del bucle una lista vacía y, dentro, añadimos al final la respuesta de turno. Lo hace el método `append` («añadir al final»):

```python
bands = []
```

```python
bands.append(1)
```

```python
bands.append(2)
```

```python
bands
```

```
[1, 2]
```

`[]` es una lista vacía, con cero elementos. Cada `append` añade un elemento al final.

Y aquí hay una diferencia importante con todo lo anterior. El método `split` no cambiaba el texto, devolvía un valor nuevo. La rebanada no cambiaba la lista. En cambio, **`append` cambia la propia lista**, en su sitio, y no devuelve nada. Más exactamente, devuelve `None`:

```python
result = bands.append(3)
```

```python
print(result)
```

```
None
```

```python
bands
```

```
[1, 2, 3]
```

El tres se ha añadido a la lista `bands`, y en `result` ha quedado «nada». Por eso `append` se escribe en una línea aparte, no después del signo `=`. Una lista se puede cambiar en su sitio y un texto no, y eso es una diferencia entre tipos, no una casualidad [3].

## Pieza 4. Una bifurcación dentro de un bucle

Ahora juntamos todo. La bifurcación que coloca una distancia en su intervalo ya la tenemos. Para que funcione con cada distancia, la ponemos **dentro** del bucle: la desplazamos cuatro espacios a la derecha, al bloque de `for`. Dentro de la bifurcación están sus propios bloques, con cuatro espacios más. Quedan dos niveles. En la consola, este bloque se teclea entero, como un solo bucle, y después de la última línea pulsamos **Enter** una vez más, en una línea vacía:

```python
for d in [4.2, 25.0]:
    if d < 10.0:
        b = 1
    else:
        b = 3
    print(d, b)
```

```
4.2 1
25.0 3
```

La sangría se lee como anidamiento. Las líneas con cuatro espacios pertenecen al bucle y se ejecutan en cada pasada. Las líneas con ocho pertenecen a la bifurcación dentro del bucle y solo se ejecutan si la respuesta a su pregunta es «sí». La línea `print(d, b)` vuelve a tener cuatro: ya está fuera de la bifurcación, pero todavía dentro del bucle. Por eso se ejecuta en cada pasada, sea cual sea el camino que elija la bifurcación. La sangría es lo único que le dice a Python dónde acaba un bloque. Por eso aquí importa cada espacio.

## Pieza 5. Las formas cortas: lo mismo en una sola línea

Muchas operaciones con listas son tan frecuentes que Python tiene para ellas funciones ya hechas y una forma de escribir abreviada. Primero las funciones integradas, que son sencillas:

```python
min(distances_m)
```

```
4.2
```

```python
max(distances_m)
```

```
250.0
```

```python
sorted([25.0, 4.2, 250.0, 10.0])
```

```
[4.2, 10.0, 25.0, 250.0]
```

```python
sorted([25.0, 4.2, 250.0, 10.0], reverse=True)
```

```
[250.0, 25.0, 10.0, 4.2]
```

`min` es la distancia más cercana, y `max`, la más lejana. `sorted` devuelve una lista nueva en orden ascendente y no toca la original [5]. La expresión `reverse=True` dentro de los paréntesis es un argumento con nombre. Le dice a la función «al revés, en orden descendente». Los argumentos con nombre se escriben cuando la función tiene ajustes opcionales.

Ahora la forma corta del bucle: la **lista por comprensión** [3]. Es un bucle escrito en una sola línea, entre corchetes, que reúne una lista nueva:

```python
[d for d in distances_m if d < 50.0]
```

```
[4.2, 10.0, 24.9, 25.0]
```

Se lee empezando por el medio: «para cada `d` en `distances_m`, si `d < 50.0`, pon `d` en la lista nueva». Es el mismo bucle con colector de la pieza 3, solo que sin la lista vacía del principio y sin `append`. La parte del `if` es opcional. Sin ella, a la lista va lo que hay antes de `for`, para cada elemento:

```python
[d < 25.0 for d in distances_m]
```

```
[True, True, True, False, False, False, False]
```

Para cada distancia, la respuesta a la pregunta «¿a menos de 25 metros?». Y aquí entra en juego que `True` en Python se comporta como 1, y `False`, como 0. La suma de la lista de respuestas es el número de respuestas «sí»:

```python
sum([d < 25.0 for d in distances_m])
```

```
3
```

La función integrada `sum` suma todos los elementos de la lista [5]. Tres edificios a menos de 25 metros, y en una sola línea en lugar de un bucle con contador.

¿Para qué entonces el bucle largo? Porque en él se ve cada paso: se puede imprimir lo intermedio, meter una bifurcación de cinco intervalos, encontrar un error. Las formas cortas son buenas cuando el paso es uno y sencillo. En la herramienta tendremos de las dos, y hoy usamos la forma corta como segunda vía de comprobación.

## Al archivo

Reorganizamos `linereach_core.py`. La distancia única se convierte en una lista, y la bifurcación pasa al interior del bucle.

**Tomamos los datos.** La línea con una sola distancia, `distance_m = 25.0`, la sustituimos por una lista:

```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
```

**Comprobamos la entrada.** Antes comprobábamos un número. Ahora mostramos cuántas distancias han llegado y entre qué valores están: la línea `distance_ok = distance_m >= 0` la sustituimos por una nueva. Si no han llegado las que esperábamos, o la distancia menor es negativa, se ve enseguida:

```python
# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")
```

Una distancia negativa la sigue atrapando también la propia bifurcación, para cada edificio por separado.

**Calculamos.** Antes del bucle creamos el colector y el acumulador. Dentro del bucle está la misma bifurcación que colocaba una distancia, solo que desplazada un nivel a la derecha. Debajo, tres acciones: imprimir la respuesta de ese edificio (esa línea ya existía; ahora está dentro del bucle), añadir el intervalo al colector y sumar uno al contador si el edificio está cerca.

```python
bands = []                        # one band per building, in the same order
near_count = 0                    # buildings in bands 1 and 2
for distance_m in distances_m:
    band = None                   # None: no band found yet
    if distance_m < 0:
        print(f"distance {distance_m} m is negative: check the measurement")
    elif band1_from_m <= distance_m < band1_to_m:
        band = 1
    elif band2_from_m <= distance_m < band2_to_m:
        band = 2
    elif band3_from_m <= distance_m < band3_to_m:
        band = 3
    elif band4_from_m <= distance_m < band4_to_m:
        band = 4
    elif band5_from_m <= distance_m:      # the last band has no upper boundary
        band = 5
    else:
        print(f"distance {distance_m} m fits no band: check the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)
    if band is not None and band <= 2:
        near_count = near_count + 1

near_count_short = sum([band is not None and band <= 2 for band in bands])
```

Vemos qué ha cambiado y por qué. Primero, dos cambios sencillos.

- **La primera pregunta es `if distance_m < 0:`.** Antes, la respuesta a «¿vale la distancia?» se guardaba con un nombre aparte, `distance_ok`. Ahora la pregunta se hace directamente en la bifurcación, una para cada edificio.
- **`bands.append(band)` va después de la bifurcación, al nivel del bucle.** Por eso se ejecuta en cada pasada, y en `bands` habrá exactamente tantos elementos como distancias. Aunque no se haya encontrado el intervalo, a la lista irá `None`, y el orden no se descolocará.

Ahora, tres líneas que piden un ejemplo.

**Para qué `band = None` al principio de cada pasada.** En pocas palabras: antes de cada edificio borramos la respuesta que quedó del anterior.

El nombre `band` es una sola casilla para todos los edificios, y en cada pasada del bucle se escribe en ella la respuesta del edificio de turno. No hay que confundirla con los límites `band1_from_m`, `band2_to_m` y los demás: los límites se fijan una vez al principio y son iguales para todos los edificios, mientras que `band` es la respuesta para un edificio. La respuesta solo la escribe la rama de un intervalo. En la rama «distancia negativa» no hay ninguna línea `band = ...`. Tomamos dos edificios: A, a 4,2 m, y B, a −3,0 m, un error de medida.

Sin `band = None`:

| Edificio | Qué hace la bifurcación | Qué hay en `band` |
|---|---|---|
| A, 4,2 m | pone el intervalo 1 | `1` |
| B, −3,0 m | imprime un aviso, no toca `band` | `1`: ha quedado del edificio A |

A la lista iría `[1, 1]`, y el edificio con la distancia errónea recibiría sin avisar el intervalo de su vecino. Con `band = None` al principio de la pasada, la respuesta para B es `None`, un «no hay intervalo» honesto.

**Por qué `band <= 2`.** En pocas palabras: aquí 2 es un número de intervalo, no metros. «El número 1 o el 2» es justamente «el edificio está a menos de 25 metros».

| `band` | `band <= 2` | Qué significa |
|---|---|---|
| 1 | sí | 0–10 m, bajo los conductores o junto a ellos |
| 2 | sí | 10–25 m, muy cerca |
| 3 | no | 25–50 m |
| 4 | no | 50–100 m |
| 5 | no | 100 m o más |

`<=` significa «menor o igual», así que el intervalo 2 también entra. La comprobación `band is not None` va primero por el edificio sin intervalo: Python no puede comparar la «nada» con un número, y la evaluación en cortocircuito no deja llegar a esa comparación.

**Cómo funciona la última línea, `near_count_short`.** En pocas palabras: junto a cada edificio escribimos «sí» o «no» y contamos los «sí». Python lo hace en dos pasos. Primero, los corchetes hacen a cada elemento de `bands` la misma pregunta, «¿intervalo 1 o 2?», y reúnen las respuestas en una lista nueva:

| `band` | respuesta |
|---|---|
| 1 | `True` |
| 2 | `True` |
| 2 | `True` |
| 3 | `False` |
| 4 | `False` |
| 5 | `False` |
| 5 | `False` |

Después, `sum` suma la columna de respuestas: `True` cuenta como 1 y `False` como 0; en total, 3. Es el mismo número que cuenta el contador del bucle, solo que por otro camino, y por eso sirve para comprobar. Dentro de los corchetes, `band` es un nombre interno de la lista por comprensión: va tomando uno a uno los valores de `bands` y fuera de los corchetes no se ve.

Llevamos ahora dos edificios por todo el bucle, línea a línea. Tomamos el tercero y el cuarto, a 24,9 y 25,0 metros. Antes de ellos, en `bands` ya hay `[1, 2]`, y en `near_count`, 2:

| Línea | Edificio a 24,9 m | Edificio a 25,0 m |
|---|---|---|
| `band = None` | sin respuesta | sin respuesta |
| bifurcación | ¿intervalo 1? no; ¿intervalo 2, `10.0 <= 24.9 < 25.0`? sí → `band = 2` | ¿intervalo 1? no; ¿intervalo 2, `10.0 <= 25.0 < 25.0`? no; ¿intervalo 3, `25.0 <= 25.0 < 50.0`? sí → `band = 3` |
| `print(...)` | `distance 24.9 m -> band 2` | `distance 25.0 m -> band 3` |
| `bands.append(band)` | `[1, 2, 2]` | `[1, 2, 2, 3]` |
| `band is not None and band <= 2` | `2 <= 2` → sí | `3 <= 2` → no |
| contador | `near_count` = 3 | `near_count` sigue en 3 |

Cada pasada hace lo mismo; solo cambian la distancia y las respuestas. Después del séptimo edificio, en `bands` hay siete intervalos, y en `near_count`, 3.

**Comprobamos el resultado.** La línea con un solo intervalo ha pasado al bucle; en su lugar escribimos tres:

```python
print(bands)
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")
print(f"the same count in one line: {near_count_short}")
```

El archivo completo:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries

# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV

bands = []                        # one band per building, in the same order
near_count = 0                    # buildings in bands 1 and 2
for distance_m in distances_m:
    band = None                   # None: no band found yet
    if distance_m < 0:
        print(f"distance {distance_m} m is negative: check the measurement")
    elif band1_from_m <= distance_m < band1_to_m:
        band = 1
    elif band2_from_m <= distance_m < band2_to_m:
        band = 2
    elif band3_from_m <= distance_m < band3_to_m:
        band = 3
    elif band4_from_m <= distance_m < band4_to_m:
        band = 4
    elif band5_from_m <= distance_m:      # the last band has no upper boundary
        band = 5
    else:
        print(f"distance {distance_m} m fits no band: check the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)
    if band is not None and band <= 2:
        near_count = near_count + 1

near_count_short = sum([band is not None and band <= 2 for band in bands])

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))

print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")
print(f"the same count in one line: {near_count_short}")
```

Guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux; para estos dos sistemas, según la documentación: no lo hemos comprobado) y ejecutamos con el botón **Run Script**:

```
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
distance 10.0 m -> band 2
distance 24.9 m -> band 2
distance 25.0 m -> band 3
distance 99.99 m -> band 4
distance 100.0 m -> band 5
distance 250.0 m -> band 5
5.0
5.0
6.1
1.0999999999999996
1.1
['30000', '12000']
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 5, 5]
3 of 7 buildings are closer than 25 m
the same count in one line: 3
```

Las líneas salen en el orden en que las encuentra Python. Primero va la comprobación de la entrada. Después, el bucle imprime una línea por edificio mientras calcula. A continuación, el cálculo anterior del margen y de la tensión y, al final, los totales.

## Comprobamos el resultado por una segunda vía

Hay tres comprobaciones, y cada una atrapa su propio error.

**El intervalo de cada edificio, frente a la respuesta a mano.** Para estas mismas siete distancias buscamos el intervalo una a una, a mano, con la regla «el límite inferior entra, el superior no»: 4,2 → 1; 10,0 → 2; 24,9 → 2; 25,0 → 3; 99,99 → 4; 100,0 → 5; 250,0 → 5. El bucle ha dado lo mismo, en orden: `[1, 2, 2, 3, 4, 5, 5]`.

**Cada edificio ha recibido exactamente una respuesta.** En `bands` hay siete elementos (`len(bands)` en la línea del total), tantos como distancias. Si `append` hubiera quedado por error dentro de una de las ramas de la bifurcación o fuera del bucle, las longitudes no coincidirían.

**El total, calculado por dos vías independientes.** El bucle con contador y la lista por comprensión con `sum` están escritos de forma distinta y los dos han dado 3. Y a mano: a menos de 25 metros están 4,2, 10,0 y 24,9, tres edificios. El edificio a 25,0 metros ya está en el tercer intervalo.

## Dato curioso

En muchos lenguajes de programación antiguos, el bucle funciona como un contador. El programador crea él mismo un número, fija el paso y la condición de parada y, con ese número, saca cada elemento. La documentación de Python dice claramente que su `for` funciona de otra manera: recorre los propios elementos de una secuencia, una lista o un texto, en el orden en que están [4]. Por eso en nuestro bucle no hay ni un solo índice, y no hay dónde cometer un error por uno, tomando un elemento de más o perdiendo el último. Para procesar datos es muy cómodo: pensamos «para cada edificio», y el código dice lo mismo.

## Secretos del programador

**Lista en plural, elemento en singular.** `distances_m` y `distance_m`, `bands` y `band`. Así, la línea `for distance_m in distances_m:` se lee sola: «para cada distancia en las distancias». Al abrir el archivo dentro de un mes, se ve enseguida dónde está la columna y dónde un valor suelto de ella.

**La longitud de salida frente a la de entrada.** Si cada entrada debe dar exactamente una respuesta, comparamos el `len` de las dos listas. Esta comprobación de una línea atrapa toda una familia de errores: una respuesta perdida, una respuesta escrita dos veces, un `append` con la sangría equivocada.

**Imprimir dentro del bucle es la mejor forma de depurar.** Si el total no es el que debe, metemos un `print` dentro del bucle, como nuestro `print(f"distance ... -> band ...")`, y miramos en qué edificio la respuesta deja por primera vez de ser la esperada. En la herramienta habrá menos líneas así, pero durante el desarrollo ahorran horas.

**Primero el bucle, después la forma corta.** Si la lista por comprensión no sale, escribimos un bucle normal con colector y `append`. Cuando funcione, es fácil comprimirlo en una línea. El camino inverso es más difícil.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| list literal (literal de lista) | valores separados por comas entre corchetes: `[4.2, 10.0]`; `[]` es una lista vacía |
| `len` | función integrada: cuántos elementos tiene una lista (o caracteres un texto) |
| negative index (índice negativo) | `[-1]` es el último elemento, y `[-2]`, el penúltimo |
| slice (rebanada) | trozo de una lista `[start:stop]`; el principio entra, el final no |
| `for` loop (bucle) | ejecuta un bloque una vez por cada elemento de una lista |
| loop variable (variable del bucle) | nombre con el que el bucle guarda el elemento de turno: `distance_m` |
| accumulator (acumulador) | nombre creado antes del bucle que cambia en cada pasada: un contador, una suma |
| `+=` | forma corta de `x = x + ...` |
| `append` | método de las listas: añade un elemento al final, cambia la propia lista y devuelve `None` |
| nested block (bloque anidado) | bloque dentro de otro bloque: una bifurcación en un bucle, sangría de 8 espacios |
| `sorted` | función integrada: lista nueva en orden ascendente; `reverse=True`, en orden descendente |
| keyword argument (argumento con nombre) | argumento escrito como `name=value`: `reverse=True` |
| list comprehension (lista por comprensión) | bucle que reúne una lista, en una sola línea: `[d for d in distances_m if d < 50.0]` |
| `sum` | función integrada: suma de los elementos de una lista |

## Si algo falla

Todos los mensajes son reales, de Python 3.12 dentro de QGIS 4.4.

**Dos puntos olvidados después de `for`:**

```
SyntaxError: expected ':'
```

**Bloque del bucle sin sangría:**

```
IndentationError: expected an indented block after 'for' statement on line 1
```

**`append` después del signo `=`.** La línea `bands = bands.append(band)` no da error en el momento, pero en `bands` queda guardado `None`, porque `append` no devuelve nada. En la pasada siguiente:

```
AttributeError: 'NoneType' object has no attribute 'append'
```

«El objeto NoneType no tiene el atributo `append`»: la «nada» no tiene métodos de lista. Basta con escribir `bands.append(band)`.

**Índice más allá del final de la lista:**

```
IndexError: list index out of range
```

En una lista de siete elementos, el último índice es el 6, o `-1`.

**Errata en un nombre.** Por ejemplo, `distance` en lugar de `distance_m`:

```
NameError: name 'distance' is not defined. Did you mean: 'distance_m'?
```

«El nombre `distance` no está definido». Python solo conoce los nombres a los que se les ha asignado algo, y él mismo sugiere uno parecido.

**`None` en una lista que se pasa a `min` o a `sum`.** Si en `bands` hay un `None` (un edificio sin intervalo):

```
TypeError: '<' not supported between instances of 'NoneType' and 'int'
```

con `min`, y

```
TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'
```

con `sum`. Por eso nuestros recuentos llevan la comprobación `band is not None`.

Los tres errores siguientes son silenciosos: no hay mensaje, pero la respuesta es incorrecta.

**El acumulador creado dentro del bucle.** Si `near_count = 0` está dentro del bloque `for`, el contador se pone a cero en cada pasada, y al final quedará 0 o 1, según el último edificio. Con las distancias `4.2, 10.0, 24.9, 25.0`, un código así imprime `0`. El acumulador se crea **antes** del bucle.

**La bifurcación sin sangría, después del bucle.** Si se nos olvida desplazar la bifurcación al interior de `for`, el bucle dará vueltas en vacío, y la bifurcación se ejecutará una sola vez, después de él. Trabajará con el último valor de `distance_m`, el que haya quedado. En lugar de siete intervalos saldrá uno: el del último edificio.

**`append` sin sangría, después del bucle.** Lo mismo: en `bands` habrá un elemento en lugar de siete. Este error lo atrapa enseguida la comprobación de longitudes.

## Sus datos

Estime las distancias de cinco a diez edificios de su municipio a la línea eléctrica más cercana. En el proyecto de QGIS todavía no tenemos capas, así que basta con un mapa en el navegador: en <https://www.openstreetmap.org>, la distancia se calcula a ojo con la barra de escala de la esquina inferior izquierda del mapa. Escriba las distancias como lista en `distances_m` y ejecute el archivo. La línea de comprobación de la entrada mostrará cuántos números han llegado y entre qué valores están. Cotéjela con su anotación. Mire cuántos edificios han quedado a menos de 25 metros y busque el más cercano con `min`.

## Tres preguntas para pensar

1. ¿Por qué `bands = []` y `near_count = 0` van antes del bucle, y `band = None`, dentro?

:::{dropdown} Respuesta
`bands` y `near_count` acumulan el resultado de todas las pasadas, así que se crean una sola vez, antes del bucle. Si se crearan dentro, se pondrían a cero en cada pasada, y no quedaría nada de los edificios anteriores. En cambio, `band` es la respuesta para un edificio. Hay que reiniciarla al principio de cada pasada. Si no, un edificio para el que no se ha encontrado intervalo recibiría el intervalo del edificio anterior.
:::

2. ¿En qué se diferencia `append` de `split` y de la rebanada?

:::{dropdown} Respuesta
`split` y la rebanada no cambian el valor original, sino que devuelven uno nuevo, que hay que guardar con un nombre. `append` cambia la propia lista en su sitio y devuelve `None`. Por eso `append` se escribe en una línea aparte, y la línea `bands = bands.append(band)` convierte la lista en `None`.
:::

3. ¿Por qué la suma de la lista `[True, True, True, False, False, False, False]` es 3?

:::{dropdown} Respuesta
En Python, `bool` es una variante del número entero: `True` se comporta como 1, y `False`, como 0. La suma es el número de valores `True`, es decir, el número de edificios para los que la respuesta a la pregunta ha sido «sí».
:::

## Tres ejercicios

1. Obtenga con una sola lista por comprensión la lista de distancias de menos de 50 metros, es decir, de los edificios de los tres primeros intervalos, y averigüe cuántas son.

:::{dropdown} Respuesta
```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
```

```python
[d for d in distances_m if d < 50.0]
```

```
[4.2, 10.0, 24.9, 25.0]
```

```python
len([d for d in distances_m if d < 50.0])
```

```
4
```

La parte `if d < 50.0` selecciona las distancias, y `len` cuenta las seleccionadas. El edificio a 25,0 metros ha entrado: está en el tercer intervalo, y eso sigue siendo menos de 50.
:::

2. ¿En qué intervalo pondrá nuestro código un edificio situado justo a 50 metros de la línea, y por qué? Responda primero sin ejecutar y después compruébelo añadiendo `50.0` a la lista.

:::{dropdown} Respuesta
En el cuarto. 50 metros es el límite superior del tercer intervalo (25–50) y el límite inferior del cuarto (50–100). El límite superior no entra en el intervalo; el inferior, sí. En la bifurcación, `25.0 <= 50.0 < 50.0` da `False`, y `50.0 <= 50.0 < 100.0` da `True`. Lo comprobamos: en el archivo añadimos `50.0` a la lista,

```python
distances_m = [4.2, 10.0, 24.9, 25.0, 50.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
```

guardamos y ejecutamos con el botón **Run Script**:

```
8 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
distance 10.0 m -> band 2
distance 24.9 m -> band 2
distance 25.0 m -> band 3
distance 50.0 m -> band 4
distance 99.99 m -> band 4
distance 100.0 m -> band 5
distance 250.0 m -> band 5
5.0
5.0
6.1
1.0999999999999996
1.1
['30000', '12000']
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 4, 5, 5]
3 of 8 buildings are closer than 25 m
the same count in one line: 3
```

La quinta línea del bucle es `distance 50.0 m -> band 4`. Las distancias son ahora ocho, y a menos de 25 metros siguen estando tres edificios. Después de la comprobación dejamos la lista como estaba.
:::

3. Etiqueta de la línea: `voltage = 400000;220000`. Obtenga la tensión mayor en kilovoltios.

:::{dropdown} Respuesta
```python
voltage_tag = "400000;220000"
```

```python
int(voltage_tag.split(";")[0]) / 1000
```

```
400.0
```

`split(";")` corta el texto en la lista `['400000', '220000']`, y `[0]` toma el primer trozo: según la regla de OpenStreetMap, la tensión mayor se escribe primero [6]. `int` convierte el texto en número, y la división entre 1000 pasa los voltios a kilovoltios.
:::

## Notas y fuentes

1. LineReach, archivo de intervalos `config/distance_bands.csv`; para comprobar: <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
2. LineReach, pliego de condiciones de la herramienta `docs/SPEC.md`, apartado del cálculo (regla del intervalo); para comprobar: <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
3. Python Software Foundation, «The Python Tutorial», 3.1.3 Lists y 5.1 More on Lists (`append`), 5.1.3 List Comprehensions. <https://docs.python.org/3/tutorial/introduction.html#lists> ; <https://docs.python.org/3/tutorial/datastructures.html#more-on-lists> ; <https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions>
4. Python Software Foundation, «The Python Tutorial», 4.2 for Statements. <https://docs.python.org/3/tutorial/controlflow.html#for-statements>
5. Python Software Foundation, «Built-in Functions»: `len`, `min`, `max`, `sorted`, `sum`. <https://docs.python.org/3/library/functions.html>
6. OpenStreetMap Wiki, Key:voltage (regla «la tensión mayor primero», para el ejercicio 3). <https://wiki.openstreetmap.org/wiki/Key:voltage>
