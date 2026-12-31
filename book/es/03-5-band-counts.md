---
title: "Cuántos edificios hay en cada intervalo"
---

## Dónde lo dejamos

En la carpeta `scripts` de la carpeta de trabajo `linereach_lena` está `linereach_core.py`, el núcleo de LineReach. En él hay una lista de siete distancias de prueba de un edificio a una línea: 4,2; 10,0; 24,9; 25,0; 99,99; 100,0 y 250,0 m. El bucle `for` recorre la lista. La bifurcación dentro del bucle reparte cada distancia en cinco intervalos: 0–10, 10–25, 25–50, 50–100 m y de 100 m en adelante. Las respuestas se reúnen en la lista `bands`, y al final el archivo imprime `[1, 2, 2, 3, 4, 5, 5]` y `3 of 7 buildings are closer than 25 m`.

Y en la carpeta de la herramienta, en `linereach/config`, hay dos archivos de configuración: el archivo de intervalos `distance_bands.csv`, con los límites y las etiquetas de los intervalos, y el archivo de velocidades `road_speeds.csv`, con las velocidades por clase de carretera.

## Qué queremos saber

Para un informe, la lista `[1, 2, 2, 3, 4, 5, 5]` es incómoda: en el cálculo de verdad habrá tantos números como edificios. Hace falta una tabla: intervalo y cuántos edificios hay en él. Una tabla en la que el valor se busca por su nombre hace falta también para la segunda tarea de la herramienta, el tiempo de viaje. La velocidad en un tramo de carretera depende de la clase de la carretera, y las velocidades por clase están en el archivo de velocidades. Por el nombre de la clase hay que encontrar la velocidad, y con la velocidad, calcular los minutos.

Las dos tareas se resuelven con la misma herramienta de Python: el **diccionario**. El código vuelve a pertenecer al núcleo; no hace falta mapa. Los pasos:

1. **Tomamos los datos**: las etiquetas de los intervalos y las velocidades por clase de carretera del archivo de intervalos y del archivo de velocidades, y la clase y la longitud de un tramo de carretera.
2. **Calculamos**: el número de edificios en cada intervalo y el tiempo en el tramo.
3. **Comprobamos el resultado**: la suma por intervalos frente al número de edificios, y el tiempo calculado a mano.

Al terminar la lección, el archivo imprimirá la tabla `band 1 (under or beside the conductors): 1` … `band 5 (beyond 100 m): 2`, la comprobación `7 buildings in all bands, 0 without a band, 7 distances` y el tiempo `tertiary road, 2.4 km at 80 km/h -> 1.8 min`.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde consultarlo |
|---|---|---|---|---|
| Etiquetas de los intervalos | archivo de intervalos de LineReach `config/distance_bands.csv`, columna `label` | nuestro archivo | no se aplica | carpeta de la herramienta `linereach` |
| Velocidad por clase de carretera, km/h | archivo de velocidades de LineReach `config/road_speeds.csv`, columna `speed_kmh`; la fuente de cada valor, en la columna `source` | nuestro archivo | no se aplica | carpeta de la herramienta `linereach` |
| Clases de carretera | OpenStreetMap, clave `highway` | a 06.12.2026 | no se aplica | <https://wiki.openstreetmap.org/wiki/Key:highway> |
| Tramo de carretera de ejemplo: clase `tertiary`, 2,4 km | nuestro valor de prueba | 06.12.2026 | no se aplica | en el texto de la lección |

No hace falta descargar nada: los dos archivos de configuración están en nuestra carpeta de la herramienta. Los abrimos en VS Code y copiamos los valores a mano en el código. El código que lee estos archivos por sí mismo aparecerá cuando el cálculo llegue ahí.

Recordemos qué números hay en `road_speeds.csv`. Son los límites de velocidad de las normas de tráfico españolas para camiones, según el tipo de vía. En cada fila, en la columna `source`, figura el artículo de la ley, y donde no hay ley, las palabras «none: our choice» [2][9]. El tiempo calculado con los límites es casi siempre un límite inferior del tiempo real; las dos excepciones están anotadas en el supuesto A7 [6]. Las clases de carretera son los valores de la etiqueta `highway` de OpenStreetMap: `primary` es una carretera principal; `tertiary`, una carretera entre pueblos; `track`, un camino de tierra para maquinaria agrícola y forestal [5].

## La idea de la lección: una tabla de consulta

Imaginemos una hoja en la mesa de un operador de sala: a la izquierda, la clase de carretera; a la derecha, la velocidad. Para saber la velocidad, el operador no cuenta filas, sino que busca la palabra que necesita en la columna de la izquierda:

```
road_speeds_kmh   (key  ->  value)
"primary"         ->  80
"tertiary"        ->  80
"residential"     ->  50
"track"           ->  30
```

Eso es un diccionario: pares «**clave** → **valor**». Por la clave encontramos el valor. Una lista responde a la pregunta «¿qué hay en la posición 3?»; un diccionario, a la pregunta «¿qué hay frente a la palabra `tertiary`?».

La segunda tabla la rellenaremos nosotros. Es un cuaderno donde, frente a cada intervalo, se pone un palote por cada edificio:

```
band_counts   (band -> buildings)
1  ->  |          = 1
2  ->  ||         = 2
3  ->  |          = 1
4  ->  |          = 1
5  ->  ||         = 2
```

Todo el trabajo de la lección son dos cosas: **encontrar un valor por su clave** y **añadir o cambiar el valor de una clave**. Abajo van cinco piezas: el diccionario y la búsqueda por clave; qué hacer si la clave no está; cómo escribir en un diccionario y contar los palotes; cómo recorrer un diccionario; cómo recorrer los números de los intervalos en orden.

Los ejemplos de las piezas los tecleamos en la consola **Plugins → Python Console**, celda a celda y en el orden en que aparecen. La consola ejecuta cada línea por separado: si una línea da un error, Python lo muestra y espera la siguiente, y todo lo anterior se conserva. En un archivo no es así: el primer error detiene el archivo entero, y las líneas de debajo no se ejecutan. Por eso, las líneas que dan un error a propósito no las pasamos nunca al archivo. Al archivo solo va lo reunido en el apartado «Al archivo».

## Pieza 1. El diccionario: el valor por su clave

Abrimos **Plugins → Python Console** y escribimos una parte de la tabla de velocidades:

```python
road_speeds_kmh = {"primary": 80, "secondary": 80, "tertiary": 80, "residential": 50, "track": 30}
```

```python
type(road_speeds_kmh)
```

```
<class 'dict'>
```

```python
len(road_speeds_kmh)
```

```
5
```

Un diccionario se escribe entre **llaves**. Dentro, separados por comas, van los pares, y la clave y el valor se separan con dos puntos: `"tertiary": 80`. El tipo se llama `dict`, de dictionary [3]. `len` responde cuántos pares hay en el diccionario.

Un valor se encuentra por su clave entre corchetes, como un elemento de una lista por su índice, solo que en lugar del índice va la propia clave:

```python
road_speeds_kmh["tertiary"]
```

```
80
```

**Las claves pueden ser texto o números, pero el tipo de la clave importa.** En el diccionario de etiquetas de los intervalos, las claves son números:

```python
band_labels = {1: "under or beside the conductors", 2: "very close"}
```

```python
band_labels[1]
```

```
'under or beside the conductors'
```

```python
band_labels["1"]
```

```
KeyError: '1'
```

El número `1` y el texto `"1"` son claves distintas, igual que son valores distintos. Esto nos lo volveremos a encontrar: cuando los intervalos se lean de un archivo, los números llegarán como texto.

**Cada clave aparece una sola vez en el diccionario.** Si se escribe la misma clave dos veces, queda el último valor, y Python no avisa:

```python
d = {"a": 1, "a": 2}
```

```python
d
```

```
{'a': 2}
```

## Pieza 2. La clave no está: `KeyError`, `get` e `in`

En OpenStreetMap hay vías que no están en nuestra tabla de velocidades. Por ejemplo, `path`, una senda: se recorre a pie, en bicicleta o a caballo [5]. Preguntamos la velocidad:

```python
road_speeds_kmh["path"]
```

```
KeyError: 'path'
```

Los corchetes, cuando la clave no está, detienen el programa. A veces es lo correcto, pero muchas veces es más cómodo preguntar con suavidad. Eso lo hace el método `get` [4]:

```python
road_speeds_kmh.get("tertiary")
```

```
80
```

```python
print(road_speeds_kmh.get("path"))
```

```
None
```

**En pocas palabras:** `get` responde con el valor si la clave está, y con `None` si no está. El programa no se detiene. Como segundo argumento se le puede dar una respuesta propia para el caso de que falte, por ejemplo 0:

```python
road_speeds_kmh.get("path", 0)
```

```
0
```

Para comprobar si la clave está, sirve también la palabra `in`:

```python
"path" in road_speeds_kmh
```

```
False
```

Para la velocidad usaremos `get` sin segundo argumento. Obtendremos `None`, comprobaremos si es `None` y diremos con honestidad que para esa clase no hay velocidad. Un cero en lugar de una velocidad sería peligroso: no se puede dividir una longitud entre cero, mientras que `None` dice con honestidad «no hay valor».

## Pieza 3. Escribir en un diccionario y contar los palotes

En un diccionario se escribe igual, con corchetes, solo que a la izquierda del `=`:

```python
road_speeds_kmh["track"] = 25
```

```python
road_speeds_kmh["service"] = 20
```

```python
road_speeds_kmh
```

```
{'primary': 80, 'secondary': 80, 'tertiary': 80, 'residential': 50, 'track': 25, 'service': 20}
```

Si la clave ya estaba, el valor se ha sustituido: `track` tiene ahora 25. Si la clave no estaba, ha aparecido un par nuevo: `service` se ha añadido al final. Un diccionario, igual que una lista, se modifica en su sitio.

Ahora lo principal de la lección: el contador por intervalos. Es la línea más difícil, así que la vemos con detalle. La leemos con la vista, no la ejecutamos: en ella está el nombre `band_counts`, y ese diccionario todavía no lo tenemos.

```
band_counts[band] = band_counts.get(band, 0) + 1
```

**En pocas palabras:** «toma cuántos palotes hay ya frente a este intervalo (si no hay ninguno, cero), suma uno y vuelve a escribirlo».

Python, como siempre, reduce primero la parte derecha a un solo valor y después guarda el resultado en lo que hay a la izquierda:
1. `band_counts.get(band, 0)`: cuántos se han contado ya en este intervalo, o 0 si todavía no está en el diccionario;
2. `+ 1`: el palote de este edificio;
3. `band_counts[band] = ...`: escribir el número nuevo frente a este intervalo.

Para qué sirve aquí `get` se ve si probamos sin él. Ahora sí, en la consola, celda a celda: tomamos un diccionario vacío y el primer edificio del intervalo 3.

**Sin `get`:**

```python
band_counts = {}
```

```python
band_counts[3] = band_counts[3] + 1
```

```
KeyError: 3
```

Este error es a propósito. Python primero calcula la parte derecha, `band_counts[3] + 1`. Pero en el diccionario vacío no está el intervalo 3, y los corchetes fallan con un error. La consola sigue funcionando, y el diccionario sigue vacío.

**Con `get`:**

```python
band_counts[3] = band_counts.get(3, 0) + 1
```

```python
band_counts
```

```
{3: 1}
```

Para la clave que no estaba, `get(3, 0)` ha dado 0, y con un palote más, 1. Anotamos otros dos edificios, de los intervalos 1 y 3:

```python
band_counts[1] = band_counts.get(1, 0) + 1
```

```python
band_counts[3] = band_counts.get(3, 0) + 1
```

```python
band_counts
```

```
{3: 2, 1: 1}
```

Seguimos estos tres edificios paso a paso:

| Edificio del intervalo | `band_counts.get(band, 0)` | `+ 1` | Diccionario después de escribir |
|---|---|---|---|
| 3 | `0`: el intervalo 3 todavía no está | 1 | `{3: 1}` |
| 1 | `0`: el intervalo 1 todavía no está | 1 | `{3: 1, 1: 1}` |
| 3 | `1`: ya hay un palote | 2 | `{3: 2, 1: 1}` |

Fijémonos en el orden: el intervalo 3 va primero en el diccionario porque apareció primero. El diccionario guarda los pares en el orden en que se escribieron. Para la tabla de un informe eso es incómodo, y lo resuelve la quinta pieza.

## Pieza 4. Recorrer un diccionario: `items` y `values`

Un diccionario, como una lista, se puede recorrer con un bucle. El método `items` da los pares «clave, valor» [4]:

El bucle siguiente, como cualquier bucle en la consola, lo tecleamos con sangría en la segunda línea y lo terminamos pulsando **Enter** en una línea vacía.

```python
for band, count in band_counts.items():
    print(band, count)
```

```
3 2
1 1
```

Lo nuevo aquí son los **dos nombres** después de `for`. Cada par consta de dos valores, y Python los reparte entre dos nombres: el primer valor, en `band`; el segundo, en `count`. Como si en la libreta de campo cada fila tuviera dos columnas y las leyéramos las dos a la vez.

Si solo hacen falta los valores, sin las claves, existe el método `values`. La suma de los valores del contador son todos los palotes, es decir, todos los edificios:

```python
sum(band_counts.values())
```

```
3
```

Tres edificios, tres palotes. En nuestro archivo, la suma por intervalos será una comprobación: tiene que ser igual al número de edificios. Cada edificio cae en un único intervalo, así que, si la suma no coincide con el número de edificios, algún edificio se ha quedado sin intervalo o se ha contado dos veces. Solo que la calcularemos de una forma más estricta que con `values`: por los números de intervalo del 1 al 5. El porqué lo muestra la pieza siguiente.

## Pieza 5. `range`: los números de los intervalos en orden

El contador guarda los intervalos en el orden en que aparecen: `{3: 2, 1: 1}`. Y en él no están los intervalos con cero edificios. En cambio, la tabla del informe tiene que ir en orden, del 1 al 5, y mostrar los ceros. Por tanto, no hay que recorrer el diccionario, sino los números de los intervalos. Los números en orden los da la función integrada `range` [7]:

```python
list(range(1, 6))
```

```
[1, 2, 3, 4, 5]
```

`range(1, 6)` es la secuencia de números enteros del 1 al 6, y **el 6 no entra**. Es otra vez el intervalo semiabierto, como en nuestras distancias y en las rebanadas de una lista: el principio entra, el final no. Por eso, para los números del 1 al 5 se escribe `range(1, 6)`. Si no se indica el principio, se cuenta desde cero: `range(5)` es 0, 1, 2, 3, 4. El propio `range` no es una lista, sino una regla de «desde dónde, hasta dónde». `list(...)` solo hace falta aquí para mostrar los números.

Recorremos los números y preguntamos cada uno al contador con `get`, con cero por defecto:

```python
for band_number in range(1, 6):
    print(band_number, band_counts.get(band_number, 0))
```

```
1 1
2 0
3 2
4 0
5 0
```

Paso a paso:

| `band_number` | ¿está la clave en `{3: 2, 1: 1}`? | `get(band_number, 0)` |
|---|---|---|
| 1 | sí | 1 |
| 2 | no | 0 |
| 3 | sí | 2 |
| 4 | no | 0 |
| 5 | no | 0 |

La tabla va en orden, y los intervalos vacíos se ven como ceros. Sin `get(..., 0)`, con corchetes, en el número 2 habría un error `KeyError: 2`.

Con ese mismo recorrido por los números se calcula también la suma por intervalos, y aquí es más exacta que `values`. Para ver la diferencia, añadimos al contador un edificio sin intervalo. Un edificio así, por ejemplo con una distancia negativa, tiene `None` en la lista `bands`, y el contador le abre honradamente una fila aparte: la clave de un diccionario también puede ser `None`.

```python
band_counts[None] = band_counts.get(None, 0) + 1
```

```python
band_counts
```

```
{3: 2, 1: 1, None: 1}
```

```python
sum(band_counts.values())
```

```
4
```

Cuatro palotes para cuatro edificios: `values` suma todas las filas del contador, y la suma coincide con el número de edificios aunque uno de ellos no tenga intervalo. Una comprobación así no habría notado nada. Ahora sumamos solo lo que hay frente a los números del 1 al 5. Es una lista por comprensión con `sum`, el mismo recurso con el que contamos los edificios a menos de 25 metros:

```python
sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
```

```
3
```

```python
band_counts.get(None, 0)
```

```
1
```

Tres edificios en los intervalos y uno sin intervalo. Tres no es igual a cuatro, y la diferencia se ve enseguida. Así escribiremos la comprobación en el archivo: la suma por números de intervalo y, aparte, el número de edificios sin intervalo.

## Al archivo

**Tomamos los datos.** Añadimos dos tablas y un tramo de carretera. Las etiquetas de los intervalos las copiamos de la columna `label` del archivo de intervalos [1]; las velocidades, las 16 filas de `road_speeds.csv` [2]. Un diccionario largo es cómodo de escribir en columna: un par por línea, con sangría, y la llave de cierre en una línea aparte. Python lo permite: dentro de los paréntesis y las llaves, un salto de línea no molesta.

```python
band_labels = {
    1: "under or beside the conductors",
    2: "very close",
    3: "close",
    4: "near",
    5: "beyond 100 m",
}

road_speeds_kmh = {
    "motorway": 90,
    "motorway_link": 90,
    "trunk": 90,
    "trunk_link": 90,
    "primary": 80,
    "primary_link": 80,
    "secondary": 80,
    "secondary_link": 80,
    "tertiary": 80,
    "tertiary_link": 80,
    "unclassified": 80,
    "road": 80,
    "residential": 50,
    "track": 30,
    "living_street": 20,
    "service": 20,
}
```

Fijémonos en la coma después del último par, antes de la llave de cierre. No es obligatoria: `{1: "a", 2: "b",}` y `{1: "a", 2: "b"}` son el mismo diccionario. Lo comprobamos en la consola:

```python
{1: "a", 2: "b",} == {1: "a", 2: "b"}
```

```
True
```

La coma se pone por costumbre cuando cada par está en su propia línea. Así lo aconseja la guía de estilo de Python, PEP 8: si los elementos están escritos en columna y la llave de cierre va en una línea aparte, se pone una coma después de cada elemento, también después del último [8]. Para qué sirve se ve cuando se añade una línea nueva al diccionario. Si el último par no tenía coma, es fácil olvidarla:

```
band_labels = {
    4: "near",
    5: "beyond 100 m"
    6: "far"
}
```

```
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

Con la coma al final, cada línea tiene ya su propia coma, y la línea nueva simplemente se añade igual, sin tocar las vecinas. En cambio, si todo el diccionario está escrito en una sola línea, como en las piezas de arriba, la coma final no hace falta.

Después de la lista de distancias, el tramo de carretera de ejemplo:

```python
road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment
```

Al final de la cabecera del archivo añadimos tres líneas: de dónde salen las velocidades y en qué supuesto están descritas:

```python
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

**Calculamos.** Primero, el contador por intervalos. Va después del bucle donde se ha rellenado la lista `bands`:

```python
band_counts = {}                  # band -> number of buildings
for band in bands:
    band_counts[band] = band_counts.get(band, 0) + 1
```

Aquí la línea del contador va después de `band_counts = {}` y dentro del bucle sobre `bands`, así que los dos nombres ya existen cuando se llega a ella. Llevamos por este bucle los siete edificios. La lista `bands` es `[1, 2, 2, 3, 4, 5, 5]`:

| Pasada | `band` | `get(band, 0)` | Diccionario después de escribir |
|---|---|---|---|
| 1 | 1 | 0 | `{1: 1}` |
| 2 | 2 | 0 | `{1: 1, 2: 1}` |
| 3 | 2 | 1 | `{1: 1, 2: 2}` |
| 4 | 3 | 0 | `{1: 1, 2: 2, 3: 1}` |
| 5 | 4 | 0 | `{1: 1, 2: 2, 3: 1, 4: 1}` |
| 6 | 5 | 0 | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 1}` |
| 7 | 5 | 1 | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}` |

El nombre `band` es aquí el mismo que en el primer bucle. No molesta: el bucle nuevo vuelve a guardar valores en `band`, ahora tomados de la lista `bands`.

Después, el tiempo en el tramo:

```python
speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = None                              # None: no travel time yet
if speed_kmh is not None:
    segment_min = segment_km / speed_kmh * 60   # hours -> minutes
```

La fórmula del tiempo, tal como está en el código:

```
segment_min = segment_km / speed_kmh * 60
```

- `segment_km`: longitud del tramo, en km;
- `speed_kmh`: velocidad, en km/h; la longitud dividida entre la velocidad da horas;
- `* 60`: pasamos las horas a minutos;
- `segment_min`: tiempo en el tramo, en min.

El orden de las líneas es el mismo que en la bifurcación de los intervalos. Primero anotamos con honestidad «todavía no hay tiempo», `segment_min = None`. Calculamos el tiempo solo si se ha encontrado la velocidad. Llevamos por estas líneas dos tramos: nuestro `tertiary` y, para comparar, `path`, que no está en la tabla.

| Línea | `tertiary`, 2,4 km | `path`, 0,8 km |
|---|---|---|
| `speed_kmh = road_speeds_kmh.get(road_class)` | `80` | `None`: la clave no está |
| `segment_min = None` | `None` | `None` |
| `if speed_kmh is not None:` | sí | no; la línea de debajo se salta |
| `segment_min = segment_km / speed_kmh * 60` | `1.7999999999999998` | — |

Sin la comprobación de `None`, para `path` saldría la división `0.8 / None` y un error. Con la comprobación, el tiempo se queda en `None`, y lo diremos en la salida. La larga cola `1.7999999999999998` es el mismo error binario de los números decimales que encontramos al calcular el margen. Al imprimir, redondearemos a las décimas.

**Comprobamos el resultado.** Imprimimos el contador tal cual, después la tabla por números de intervalo con sus etiquetas, la comprobación de la suma con el número de edificios sin intervalo y el tiempo:

```python
print(band_counts)
for band_number in range(1, 6):
    print(f"band {band_number} ({band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

En la línea de la tabla hay dos búsquedas en diccionarios a la vez. `band_labels[band_number]` toma la etiqueta: aquí van corchetes, porque cada uno de los cinco intervalos tiene etiqueta, y que faltara sería un error en los datos. `band_counts.get(band_number, 0)` toma el número de edificios: aquí va `get` con cero, porque en un intervalo puede no haber ningún edificio. Las dos líneas de debajo de la tabla preparan la comprobación. `in_bands_count` suma los números de edificios por números de intervalo del 1 al 5, como acabamos de hacer en la consola. `no_band_count` es el número de edificios sin intervalo: `band_counts.get(None, 0)` le pregunta al contador por la clave `None` y responde cero si esa clave no está. La última línea imprime los dos números junto al número de distancias.

El archivo completo:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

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

band_labels = {
    1: "under or beside the conductors",
    2: "very close",
    3: "close",
    4: "near",
    5: "beyond 100 m",
}

road_speeds_kmh = {
    "motorway": 90,
    "motorway_link": 90,
    "trunk": 90,
    "trunk_link": 90,
    "primary": 80,
    "primary_link": 80,
    "secondary": 80,
    "secondary_link": 80,
    "tertiary": 80,
    "tertiary_link": 80,
    "unclassified": 80,
    "road": 80,
    "residential": 50,
    "track": 30,
    "living_street": 20,
    "service": 20,
}

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment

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

band_counts = {}                  # band -> number of buildings
for band in bands:
    band_counts[band] = band_counts.get(band, 0) + 1

speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = None                              # None: no travel time yet
if speed_kmh is not None:
    segment_min = segment_km / speed_kmh * 60   # hours -> minutes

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

print(band_counts)
for band_number in range(1, 6):
    print(f"band {band_number} ({band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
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
{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 0 without a band, 7 distances
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

## Comprobamos el resultado por una segunda vía

**La tabla frente a la lista, a simple vista.** En la lista `[1, 2, 2, 3, 4, 5, 5]` hay un uno, dos doses, un tres, un cuatro y dos cincos. En la tabla, 1, 2, 1, 1, 2. Coincide.

**La suma por intervalos frente al número de edificios.** 1 + 2 + 1 + 1 + 2 = 7, hay 7 edificios y ninguno se ha quedado sin intervalo. Por tanto, cada edificio ha caído en un único intervalo: ninguno se ha perdido ni se ha contado dos veces. Es justamente la regla por la que los intervalos son semiabiertos, y ahora se comprueba con una sola línea.

**Un edificio sin intervalo.** Comprobamos también la propia comprobación. Añadimos al principio de la lista `distances_m` la distancia `-3.0`, guardamos y ejecutamos. En la salida aparecen, entre otras, estas líneas:

```
{None: 1, 1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 1 without a band, 8 distances
```

En el contador ha aparecido una fila con la clave `None`, en los intervalos hay siete edificios de ocho, y uno queda señalado directamente: sin intervalo. Dejamos la lista como estaba.

**El tiempo, a mano.** 80 km/h son 80 km en 60 minutos. Por tanto, un kilómetro lleva 60 / 80 = 0,75 minutos, y 2,4 km, 2,4 × 0,75 = 1,8 minutos. El código ha dado 1,8.

**Una clase que no está.** Cambiamos en el archivo `road_class = "path"` y lo ejecutamos. La última línea será `road class path has no speed in the settings`: no hay error, y se ve que falta la velocidad. Volvemos a poner `"tertiary"`.

## Dato curioso

Que un diccionario recuerde el orden en que se escribieron sus pares no fue durante mucho tiempo una regla del lenguaje. En las versiones antiguas de Python, el orden de los pares de un diccionario podía ser cualquiera. El orden de inserción pasó a ser parte oficial del lenguaje en la versión 3.7, en 2018 [10]. Por eso nuestro contador se imprime como `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}`: los intervalos aparecían en nuestra lista en orden. Pero para un informe no conviene apoyarse en esto: en los datos reales, los edificios llegan desordenados. Por eso la tabla la imprimimos con `range(1, 6)`.

## Secretos del programador

**Corchetes o `get`: una decisión, no una cuestión de gusto.** Si la clave tiene que estar (la etiqueta de cada uno de los cinco intervalos), usamos corchetes. Que falte la clave es un error en los datos, y que el programa se detenga y lo diga. Si la clave puede no estar (una clase de carretera que no está en la tabla, un intervalo vacío), usamos `get` y decidimos qué hacer.

**El contador, siempre en una línea.** `counts[key] = counts.get(key, 0) + 1` es un recurso estándar. Se reconoce a primera vista en cualquier código de Python.

**Las unidades en el nombre.** `road_speeds_kmh`, `segment_km`, `segment_min`. Cuando la unidad está escrita en el nombre, un error del tipo «hemos dividido metros entre km/h» se ve sin ejecutar el código.

**El mismo tipo de clave siempre.** Si las claves son números, preguntamos con números. Con especial atención al leer de un archivo: todo lo que llega de un CSV llega como texto, y `"1"` no encontrará la clave `1`.

**Coma después del último elemento en columna.** Si cada elemento está en su propia línea, la coma después del último nos libra de dos errores: el ruidoso `Perhaps you forgot a comma?` y la silenciosa unión de textos.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| dictionary, `dict` (diccionario) | tabla de consulta de pares «clave → valor» entre llaves |
| key (clave) | aquello por lo que se busca; en un diccionario, cada clave aparece una sola vez |
| value (valor) | lo que hay frente a la clave |
| `KeyError` | error: esa clave no está en el diccionario |
| `get` | método de los diccionarios: el valor de la clave, o `None` (o una respuesta propia como segundo argumento) si la clave no está |
| `in` (en un diccionario) | la pregunta «¿está esta clave?» |
| counter (contador) | diccionario en el que, frente a cada clave, se va acumulando un número: `counts[key] = counts.get(key, 0) + 1` |
| `items` | método de los diccionarios: los pares «clave, valor» para un bucle |
| `values` | método de los diccionarios: solo los valores |
| unpacking (desempaquetado) | dos nombres después de `for`: `for band, count in ...`; cada par se reparte entre los dos nombres |
| `range` | secuencia de números enteros `range(start, stop)`; `stop` no entra |
| trailing comma (coma final) | coma después del último elemento; no es obligatoria, se pone cuando los elementos están escritos en columna |

## Si algo falla

Todos los mensajes son reales, de Python 3.12 dentro de QGIS 4.4.

**La clave no está en el diccionario:**

```
KeyError: 'path'
```

Si la clave puede faltar, usamos `get`.

**Un contador sin `get`.** La línea `band_counts[3] = band_counts[3] + 1` sobre un diccionario vacío:

```
KeyError: 3
```

La parte derecha se calcula primero, y el intervalo 3 todavía no está.

**La línea del contador antes que el diccionario.** Si la línea `band_counts[band] = band_counts.get(band, 0) + 1` se pone en el archivo antes de `band_counts = {}`, el archivo se detiene en ella:

```
NameError: name 'band_counts' is not defined
```

Python ejecuta las líneas de arriba abajo, y un nombre tiene que aparecer antes de que se pregunte por él.

**Texto en lugar de número.** Las claves son números, y se ha preguntado con texto:

```
KeyError: '1'
```

Las comillas del mensaje delatan que se buscaba el texto `'1'`.

**Otras letras.** Las claves de un diccionario distinguen mayúsculas y minúsculas:

```
KeyError: 'Tertiary'
```

Las clases de carretera de OpenStreetMap se escriben en minúsculas.

**Una lista como clave:**

```
TypeError: unhashable type: 'list'
```

Solo puede ser clave algo que no cambia: un número, un texto. Una lista se modifica en su sitio, así que no puede ser clave.

**Una clave repetida**: un error silencioso. En `{"a": 1, "a": 2}` solo queda `'a': 2`, sin aviso. Si la velocidad de una clase está escrita dos veces, vale la última. Al copiar una tabla a mano, comprobamos que el `len` del diccionario es igual al número de filas del archivo: en nuestro caso, 16.

**Una coma olvidada en una lista de textos**: también un error silencioso. Python une dos textos que están juntos sin coma:

```
x = [
    "primary",
    "tertiary"
    "track",
]
```

No habrá error, pero en la lista quedará:

```
['primary', 'tertiarytrack']
```

Dos clases de carretera se han fundido en una que no existe. Por eso, en columna, ponemos una coma después de cada elemento.

## Sus datos

Abra en el navegador <https://www.openstreetmap.org>, busque una carretera por la que la ayuda llega a un edificio de su municipio y haga clic en ella (la capa de datos se activa con el icono de capas de la derecha, **Map Data**). En la tabla **Tags** estará la etiqueta `highway`, que es la clase de la carretera. Estime la longitud del tramo con la barra de escala de la esquina inferior izquierda del mapa: para este ejercicio basta con una precisión de unos cien metros. Ponga la clase y la longitud en `road_class` y `segment_km` y ejecute el archivo. Si la clase no está en la tabla de velocidades, el archivo lo dirá, y eso también es una respuesta: piense si por ahí pasaría un vehículo.

## Tres preguntas para pensar

1. ¿En qué se diferencia buscar en un diccionario de buscar en una lista?

:::{dropdown} Respuesta
En una lista, un elemento se busca por su índice, por su posición en la fila: `distances_m[3]`. En un diccionario, un valor se busca por su clave, por su nombre: `road_speeds_kmh["tertiary"]`. El índice dice «dónde está»; la clave, «cómo se llama». Para la tabla «clase de carretera → velocidad» hace falta precisamente la clave: el número de fila no significa nada, y la clase sí.
:::

2. ¿Por qué el contador lleva `band_counts.get(band, 0)` y no `band_counts[band]`?

:::{dropdown} Respuesta
Para el primer edificio de cada intervalo, ese intervalo todavía no está en el diccionario. `band_counts[band]` fallaría con un `KeyError`, mientras que `get(band, 0)` responde «de momento, cero». Cero más un palote es uno, y el intervalo aparece en el diccionario.
:::

3. ¿Por qué la tabla se imprime con `range(1, 6)` y no con un bucle sobre `band_counts.items()`?

:::{dropdown} Respuesta
El diccionario guarda los intervalos en el orden en que aparecen, y en los datos reales los edificios llegan desordenados. Además, un intervalo con cero edificios no está en el contador en absoluto. `range(1, 6)` recorre los números 1, 2, 3, 4, 5 en orden, y `get(band_number, 0)` muestra un cero para un intervalo vacío. El 6 no entra en `range(1, 6)`: es el final de un intervalo semiabierto.
:::

## Tres ejercicios

1. Un tramo de camino de tierra `track` de 0,8 km. ¿Cuántos minutos se tarda en él con la velocidad de la tabla? Compárelo con el tramo `tertiary` de 2,4 km.

:::{dropdown} Respuesta
```python
road_speeds_kmh = {"tertiary": 80, "track": 30}
```

```python
speed_kmh = road_speeds_kmh.get("track")
```

```python
0.8 / speed_kmh * 60
```

```
1.6
```

1,6 minutos, casi lo mismo que 2,4 km por la carretera `tertiary` (1,8 minutos). Con los límites de velocidad, un kilómetro de camino de tierra equivale a casi tres kilómetros de carretera normal: 80 / 30 ≈ 2,7. Por eso, para el tiempo de viaje no solo importa la longitud del trayecto, sino también la clase de cada tramo.
:::

2. Obtenga con una sola lista por comprensión las distancias de los edificios del quinto intervalo, de 100 metros en adelante.

:::{dropdown} Respuesta
```python
[d for d in [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0] if d >= 100.0]
```

```
[100.0, 250.0]
```

Exactamente 100 metros entra: el límite inferior entra en el intervalo, por eso `>=` y no `>`. Dos edificios, los mismos que tiene el intervalo 5 en la tabla.
:::

3. La etiqueta de una línea es `voltage = 45000`. Obtenga la tensión en kilovoltios.

:::{dropdown} Respuesta
```python
voltage_tag = "45000"
```

```python
int(voltage_tag.split(";")[0]) / 1000
```

```
45.0
```

No hay punto y coma, `split` devuelve una lista de un solo trozo, `[0]` lo toma, `int` convierte el texto en número, y la división entre 1000 pasa los voltios a kilovoltios.
:::

## Notas y fuentes

1. LineReach, archivo de intervalos `config/distance_bands.csv`; para comprobar: <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
2. LineReach, archivo de velocidades `config/road_speeds.csv`: límites de velocidad para camiones, con la fuente de cada valor en la columna `source`; para comprobar: <https://github.com/ElviraGD-lab/linereach/blob/main/config/road_speeds.csv> En el repositorio el archivo es más reciente: ya tiene 17 líneas; la clase `pedestrian` la añadiremos más adelante, cuando lleguemos a las calles peatonales.
3. Python Software Foundation, «The Python Tutorial», 5.5 Dictionaries. <https://docs.python.org/3/tutorial/datastructures.html#dictionaries>
4. Python Software Foundation, «Built-in Types», Mapping Types — dict (`get`, `items`, `values`). <https://docs.python.org/3/library/stdtypes.html> ; «The Python Tutorial», 5.6 Looping Techniques. <https://docs.python.org/3/tutorial/datastructures.html#looping-techniques>
5. OpenStreetMap Wiki, Key:highway (valores `primary`, `tertiary`, `track`, `path`), consultado el 06.12.2026. <https://wiki.openstreetmap.org/wiki/Key:highway>
6. LineReach, supuestos de la herramienta `docs/ASSUMPTIONS.md`, A7 «Road speeds are a setting». <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
7. Python Software Foundation, «The Python Tutorial», 4.3 The range() Function. <https://docs.python.org/3/tutorial/controlflow.html#the-range-function>
8. G. van Rossum, B. Warsaw, A. Coghlan, «PEP 8 — Style Guide for Python Code», apartado «When to Use Trailing Commas». <https://peps.python.org/pep-0008/#when-to-use-trailing-commas>
9. Real Decreto 1428/2003, Reglamento General de Circulación, texto consolidado, artículos 48 y 50. BOE-A-2003-23514. <https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514>
10. Python Software Foundation, «What's New In Python 3.7»: el orden de inserción de los diccionarios se declara parte del lenguaje. <https://docs.python.org/3/whatsnew/3.7.html>
