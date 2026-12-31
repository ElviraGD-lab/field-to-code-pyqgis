---
title: "Una función propia: una regla en un solo sitio"
---

## Dónde lo dejamos

En la carpeta `scripts` de la carpeta de trabajo `linereach_lena` está `linereach_core.py`, el núcleo de LineReach en Python puro. Ahora mismo hace cinco cosas seguidas, de arriba abajo:
- calcula el margen de la norma para las líneas de 20, 220 y 400 kV;
- pasa la etiqueta de tensión de OpenStreetMap `"30000;12000"` a kilovoltios;
- reparte siete distancias de prueba en cinco intervalos;
- cuenta cuántos edificios hay en cada intervalo;
- calcula el tiempo en un tramo de carretera `tertiary` de 2,4 km.

El archivo imprime `[1, 2, 2, 3, 4, 5, 5]`, la tabla por intervalos y `tertiary road, 2.4 km at 80 km/h -> 1.8 min`.

## Qué queremos saber

Cada regla de la herramienta está escrita ahora una sola vez, justo en el sitio donde hace falta. Por ejemplo, la regla de los intervalos es una cadena de `if`/`elif` dentro del bucle sobre las siete distancias. Mientras haya siete distancias y un solo archivo, funciona. Pero pronto las distancias llegarán del mapa, después de 78 municipios, después del complemento. La regla hará falta en varios sitios.

Hoy convertimos cada regla del núcleo en una **función**: un trozo de código con nombre que recibe datos, calcula y entrega una respuesta. Habrá cinco funciones: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band` y `segment_minutes`. El código sigue en el núcleo; no hace falta mapa.

Cambiaremos la forma del código, pero no sus respuestas. Por eso la comprobación principal de la lección será esta: el archivo con funciones imprime las mismas cifras que el archivo sin funciones. Y otra comprobación más: los intervalos que da el código coinciden con los intervalos deducidos de la regla a mano.

## La idea de la lección: el estadillo de cálculo

Cualquier topógrafo ha rellenado estadillos de cálculo, por ejemplo el estadillo de cálculo de coordenadas. Un estadillo tiene un nombre. Tiene casillas de «datos», donde se escriben las cifras de partida. Tiene un orden de cálculo, el mismo para cualquier punto. Y tiene una casilla de «resultado». Para calcular un punto nuevo no inventamos otra vez el orden, sino que tomamos un estadillo en blanco del mismo tipo y escribimos otras cifras en los «datos».

Una función de Python funciona igual:

```
def band_for_distance(distance_m):     <- name of the form, and the "given" box
    ...                                <- the procedure, the same for every building
    return 3                           <- the "answer" box
```

| Estadillo | Función |
|---|---|
| nombre del estadillo | nombre de la función: `band_for_distance` |
| casilla de «datos» | parámetro: `distance_m` |
| orden de cálculo | cuerpo de la función, las líneas con sangría |
| casilla de «resultado» | `return` y lo que va detrás |
| tomar un estadillo en blanco y escribir las cifras | llamar a la función: `band_for_distance(24.9)` |

Todo lo nuevo de la lección encaja en esta imagen. Los valores por defecto son casillas en las que la cifra ya viene impresa de fábrica. La descripción de la función son las instrucciones del dorso del estadillo. Las anotaciones de tipo son los rótulos de las casillas: «metros», «número de intervalo o raya».

## Primero corregimos una idea

Es fácil pensar que las funciones le sirven al programador para que el código quede bonito o más corto. No es lo principal.

**En pocas palabras:** una función es una decisión de ingeniería: una regla vive en un solo sitio, tiene nombre y se puede comprobar aparte de todo lo demás.

Veamos qué pasará con la regla de los intervalos si la dejamos donde está ahora:

| Qué ocurrirá | La regla dentro del bucle | La regla en una función |
|---|---|---|
| Las distancias empiezan a llegar del mapa, y hay que conservar las siete de prueba | la regla se copia en un segundo bucle | los dos bucles llaman a la misma función |
| Recalculamos con otros límites de intervalo (la comprobación de robustez de las reglas de comprobación) | los límites se corrigen en cada copia; si se olvida una, las dos copias responden distinto sin avisar | los límites se corrigen en un solo sitio |
| Hay que demostrar que la regla funciona, por ejemplo ante un revisor | la regla no se puede sacar del bucle; solo se puede comprobar el archivo entero | se llama a la función con las distancias límite y se compara con las respuestas deducidas a mano |
| Una persona lee el código | ve diez líneas de comparaciones y tiene que entender qué son | ve `band_for_distance(distance_m)` y lo lee casi como una frase del pliego de condiciones |

La última fila de la tabla habla de por qué se nos puede creer. La herramienta promete repartir los edificios en intervalos según la regla «el límite inferior entra, el superior no». Mientras la regla esté desperdigada por el bucle, esa promesa no se puede comprobar por separado. Cuando la regla es una función, la comprobación se reduce a una comparación: esta es la entrada, esta es la respuesta de la función, esta es la respuesta deducida a mano de la regla. Lo haremos hoy mismo.

## Pieza 1. `def` y `return`: el estadillo y la casilla «resultado»

Los ejemplos de las piezas los tecleamos en la consola **Plugins → Python Console**. La definición de una función ocupa varias líneas. Después de la primera línea, la consola espera la continuación. Tecleamos el cuerpo con una sangría de cuatro espacios y, después de la última línea, pulsamos **Enter** una vez más, en una línea vacía: así la consola entiende que la definición ha terminado. Las líneas que dan un error a propósito no las pasamos al archivo.

Empezamos por la función más sencilla del núcleo, el margen de la norma:

```python
def strip_width(d_el):
    return max(3.3 + d_el, 5.0)
```

La vemos línea a línea:
- `def` significa «definir» (define) [1]. Detrás va el nombre de la función, `strip_width`, y entre paréntesis su parámetro `d_el`: la casilla de «datos».
- Los dos puntos al final de la primera línea y la sangría en las siguientes, como en `if` y `for`: todo lo que tiene sangría es el cuerpo de la función.
- `return` significa «devolver»: el valor que va detrás es la respuesta de la función.

Algo importante: la definición por sí misma no calcula nada. Solo deja preparado un estadillo en blanco. Lo que calcula es la **llamada**: el nombre de la función y, entre paréntesis, la cifra para la casilla de «datos».

```python
strip_width(0.22)
```

```
5.0
```

```python
strip_width(2.80)
```

```
6.1
```

Qué ocurre en la llamada `strip_width(2.80)`, paso a paso:

| Paso | Qué hace Python | Valores |
|---|---|---|
| 1 | toma el estadillo `strip_width` y escribe en la casilla `d_el` el número 2.80 | `d_el = 2.80` |
| 2 | ejecuta el cuerpo: `max(3.3 + d_el, 5.0)` | `max(6.1, 5.0)` → `6.1` |
| 3 | `return` entrega `6.1` al sitio desde donde se llamó a la función | en el lugar de la llamada queda `6.1` |

El tercer paso significa esto: la llamada `strip_width(2.80)`, en cualquier línea, se puede sustituir mentalmente por su respuesta, `6.1`. Python la reduce a un solo valor igual que reduce `3.3 + 2.8`.

**En qué se diferencia `return` de `print`.** Es el error más frecuente de quien empieza, así que lo miramos de cerca. Escribimos un estadillo que, en lugar de la casilla «resultado», simplemente muestra el número:

```python
def strip_width_printed(d_el):
    print(max(3.3 + d_el, 5.0))
```

```python
x = strip_width_printed(2.80)
```

```
6.1
```

```python
print(x)
```

```
None
```

El número lo hemos visto en pantalla, pero la función no ha devuelto ninguna respuesta. Si una función no tiene `return`, devuelve `None`. `None` es un valor especial de Python que significa «no hay respuesta». No es cero ni un texto vacío, sino justamente una raya en la casilla. Con una raya no se puede seguir calculando:

```python
strip_width_printed(2.80) + 1
```

```
6.1
TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
```

**En pocas palabras:** `print` le muestra el número a una persona; `return` se lo entrega al programa. Las funciones del núcleo entregan siempre la respuesta mediante `return` y no imprimen nada por su cuenta. El porqué se ve con un cálculo sencillo: la regla de los intervalos se llamará para cada edificio residencial del municipio, y son miles. Si la función imprime, tendremos miles de líneas en pantalla. Si entrega la respuesta, quien la ha llamado decide qué mostrar y cómo.

## Pieza 2. Parámetros por defecto: casillas con la cifra ya escrita

En la fórmula del margen hay tres números, y solo cambia uno. La distancia adicional de 3,3 m y el margen mínimo de 5 m los fija la norma igual para todas las líneas. Solo cambia la distancia eléctrica `d_el`, que depende de la tensión. En un estadillo, esas cifras se imprimen de antemano, en la propia casilla. En una función son los **valores por defecto** [2]:

```python
def strip_width(d_el, d_add=3.3, strip_min=5.0):
    return max(d_add + d_el, strip_min)
```

Ahora el estadillo tiene tres casillas, pero solo es obligatorio rellenar la primera:

```python
strip_width(2.80)
```

```
6.1
```

Python ve que no se han pasado `d_add` ni `strip_min` y toma los valores impresos, 3.3 y 5.0. Y si algún día hace falta otra cifra, se puede escribir nombrando la casilla:

```python
strip_width(2.80, strip_min=7.0)
```

```
7.0
```

Una cifra escrita con el nombre de su casilla es un **argumento con nombre**. Ya lo conocemos: `reverse=True` en `sorted`. En la llamada `strip_width(2.80)`, el número 2.80 va a la primera casilla por su posición. Es un **argumento posicional**.

Dos reglas en las que más se suele fallar:

1. **Una casilla sin cifra ya escrita es obligatoria.** Sin ella, el estadillo no se puede rellenar:

   ```python
   strip_width()
   ```

   ```
   TypeError: strip_width() missing 1 required positional argument: 'd_el'
   ```

2. **Las casillas con cifra ya escrita van después de las obligatorias.** Si no, Python no sabrá qué número va en qué casilla:

   ```python
   def wrong(d_add=3.3, d_el):
       return d_add + d_el
   ```

   ```
   SyntaxError: parameter without a default follows parameter with a default
   ```

¿Por qué es mejor tener aquí las cifras de la norma, y no como nombres sueltos al principio del archivo? Así están junto a la fórmula en la que se usan y se ven en la descripción de la función. Y no se le puede pasar a la función por accidente un nombre equivocado.

## Pieza 3. Lo que vive dentro de una función

**En pocas palabras:** los nombres creados dentro de una función solo viven mientras la función trabaja; fuera de ella no existen.

```python
def total(a, b):
    result = a + b
    return result
```

```python
total(2, 3)
```

```
5
```

```python
result
```

```
NameError: name 'result' is not defined
```

Es como los cálculos en sucio al margen del estadillo: entregamos solo la casilla «resultado» y el borrador se tira. De aquí salen dos consecuencias.

**Hacia fuera solo sale lo que va detrás de `return`.** Si la respuesta hace falta después, se guarda con un nombre en el sitio de la llamada: `strip_400kv = strip_width(2.80)`.

**Dentro se pueden usar tranquilamente nombres cortos.** Dentro de `count_by_band` habrá un nombre `counts`. No chocará con ningún `counts` de fuera: cada llamada tiene su propio margen para el borrador.

También hay que saber lo contrario. Una función **ve** los nombres escritos más arriba en el archivo. Nuestra `band_for_distance` tomará los límites de los intervalos `band1_from_m`, `band1_to_m`… directamente del archivo. Es una decisión honesta por hoy: los límites están escritos de momento en el archivo, en un solo bloque. Cuando empiecen a leerse de `config/distance_bands.csv`, se los pasaremos a la función de forma explícita. Cambiar los nombres del archivo desde dentro de la función no lo haremos nunca: el estadillo no reescribe los datos de partida de la libreta.

## Pieza 4. La descripción y los rótulos de las casillas

Un estadillo tiene instrucciones en el dorso, y las casillas, rótulos con sus unidades. En una función son la **docstring** (cadena de documentación) y las **anotaciones de tipo** (type hints) [3][9]. Lo vemos en la función de los intervalos. Para la consola, de momento solo tiene dos intervalos, para que sea breve:

```python
def band_for_distance(distance_m: float) -> int | None:
    """Distance band of a building; None if the distance is negative."""
    if distance_m < 0:
        return None
    if 0.0 <= distance_m < 10.0:
        return 1
    if 10.0 <= distance_m < 25.0:
        return 2
    return 9
```

**Qué es `return 9`.** Es un **valor provisional**: un valor temporal en el lugar del código que todavía no existe. En esta versión corta no están los intervalos 3, 4 y 5, pero la función tiene que responder algo si el edificio está a más de 25 m. El nueve lo hemos elegido a propósito: el intervalo 9 no existe, y al verlo entendemos enseguida que el edificio no ha caído ni en el primer intervalo ni en el segundo. El valor provisional solo vive en la consola. En el archivo, en su lugar estarán los otros tres intervalos y una última línea `return None`, que veremos más abajo, en el apartado «Al archivo».

Lo nuevo aquí son los rótulos y la descripción:

| Qué | Cómo se escribe | Qué significa |
|---|---|---|
| anotación del parámetro | `distance_m: float` | en la casilla de «datos» esperamos un número decimal, en metros |
| anotación de la respuesta | `-> int \| None` | la respuesta es un número entero o `None` |
| `->` | flecha después de los paréntesis | «la función devuelve…» |
| `int \| None` | barra vertical | «o»: una de las dos cosas |
| docstring | cadena entre comillas triples justo debajo de `def` | qué hace la función y qué significa su respuesta |

La expresión `-> int | None` se lee así: «la función entrega el número del intervalo, pero a veces puede responder con una raya». Es un aviso honesto para quien vaya a llamarla: la raya hay que saber tratarla. Así lo haremos en el bucle, donde para `None` se imprime «fits no band».

¿Por qué una raya y no un cero? Un cero parecería una respuesta de verdad: «intervalo 0» o «0 minutos». Es fácil sumarlo con otros números y no notar el error. `None` no se suma con números: el error sale enseguida, como vimos en la primera pieza.

Rótulos así aparecerán en el archivo otras cuatro veces:

| Dónde | Rótulo | Qué significa |
|---|---|---|
| respuesta de `segment_minutes` | `-> float \| None` | minutos, o una raya si no hay velocidad |
| parámetro de `segment_minutes` | `speed_kmh: float \| None` | incluso **en la entrada** puede llegar una raya: para esa clase de carretera no hay velocidad |
| parámetro de `count_by_band` | `bands: list[int \| None]` | una lista con números de intervalo y, quizá, rayas |
| respuesta de `count_by_band` | `-> dict[int \| None, int]` | un diccionario: la clave es un número de intervalo o una raya (un edificio sin intervalo), y el valor, el número de edificios |

La descripción la lee la función integrada `help`:

```python
help(band_for_distance)
```

```
Help on function band_for_distance:

band_for_distance(distance_m: float) -> int | None
    Distance band of a building; None if the distance is negative.
```

Dentro de un mes, cuando hayamos olvidado qué devuelve esta función con una distancia negativa, la respuesta estará aquí y no en nuestra memoria.

**Seamos sinceros con las anotaciones de tipo:** Python no las comprueba. Son rótulos para las personas y para programas especiales de comprobación, no un candado en la casilla [5]. Le pasamos un texto en lugar de un número:

```python
band_for_distance("25")
```

```
TypeError: '<' not supported between instances of 'str' and 'int'
```

El error no lo ha dado el tipo del rótulo, sino la primera comparación del cuerpo de la función: un texto no se puede comparar con un número. Un entero en lugar de un decimal también pasa sin objeciones: `band_for_distance(12)` responde `2`, porque 12 se puede comparar con los límites. Entonces, ¿para qué sirven las anotaciones? Le dicen a quien lee el código, y al editor, qué espera la función y qué entrega. VS Code muestra la anotación cuando tecleamos la llamada. Y los programas de comprobación encuentran el error de «le hemos pasado un texto» antes de ejecutar.

La expresión `int | None` funciona en Python 3.10 y posteriores [6]. En QGIS 4.4, en nuestro ordenador, hay Python 3.12.11. En QGIS 3.44 para macOS también hay 3.12 [8]. En sistemas Linux antiguos, con Python anterior a 3.10, esta anotación dará un error ya al definir la función (según la documentación; no comprobado en nuestro ordenador).

**Otra novedad de esta función: `return` termina el trabajo enseguida [4].** En la cadena de comparaciones no hay ni un solo `elif`. Tampoco hace falta: en cuanto se cumple una condición, `return` entrega la respuesta, y las líneas de debajo ya no se ejecutan. Llevamos por la función tres edificios:

| Línea | Edificio A, 4,2 m | Edificio B, 10,0 m | Edificio C, −3,0 m |
|---|---|---|---|
| `if distance_m < 0:` | no | no | **sí** → `return None`, fin |
| `if 0.0 <= distance_m < 10.0:` | **sí** → `return 1`, fin | no: 10 no entra en el primer intervalo | — |
| `if 10.0 <= distance_m < 25.0:` | — | **sí** → `return 2`, fin | — |
| respuesta | `1` | `2` | `None` |

```python
band_for_distance(4.2)
```

```
1
```

```python
band_for_distance(10.0)
```

```
2
```

```python
print(band_for_distance(-3.0))
```

```
None
```

Lo comparamos con cómo era en el bucle. Allí primero había que poner `None` en `band`, después recorrer los `elif` y, en una de las ramas, escribir el número. Con la función, ese paso no existe: cada rama entrega su propia respuesta. Es más corto, y hay menos sitios donde equivocarse.

## Al archivo

Ahora reorganizamos `linereach_core.py`. El orden de las partes del archivo sigue siendo el mismo; solo cambia lo que hay en el medio.

**Tomamos los datos.** Como antes: las distancias eléctricas, la etiqueta de tensión, los límites y las etiquetas de los intervalos, las velocidades, las distancias de prueba y el tramo de carretera. Solo desaparecen `d_add` y `strip_min`: ahora son valores por defecto del estadillo `strip_width`. Y se añade una línea por la que merece la pena leer la lección dos veces:

```python
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule
```

Son las respuestas deducidas **a mano** de la regla «el límite inferior entra, el superior no» para las siete distancias de prueba: 4,2 m, primer intervalo; 10,0, segundo, porque 10 entra en el segundo y no en el primero; 24,9, segundo; 25,0, tercero; 99,99, cuarto; 100,0 y 250,0, quinto. Después, el código comparará su respuesta con esta lista. Así nace una comprobación que no depende del propio código: si en la función se cuela un error, la coincidencia desaparecerá.

**Cinco estadillos.** Debajo de los datos escribimos las funciones. Cada una es una regla del núcleo:

| Función | Datos | Resultado | Regla |
|---|---|---|---|
| `strip_width` | `d_el`, m (y los valores de la norma 3,3 y 5,0 por defecto) | ancho del margen, m | ITC-LAT 07, apdo. 5.12.2 |
| `parse_voltage` | etiqueta `voltage` de OpenStreetMap, texto | tensión, kV | el primer número es el mayor; voltios → kilovoltios |
| `band_for_distance` | distancia, m | número de intervalo o `None` | el límite inferior entra, el superior no |
| `count_by_band` | lista de intervalos | diccionario «intervalo → número de edificios» | contador |
| `segment_minutes` | longitud, km; velocidad, km/h o `None` | minutos o `None` | tiempo = longitud / velocidad × 60 |

Entre las funciones dejamos dos líneas en blanco. Así lo aconseja la guía de estilo de Python, PEP 8 [7]: a simple vista se ve dónde acaba un estadillo y empieza otro.

En el archivo completo, la primera línea de las funciones lleva cosas que en las piezas no aparecían. Una casilla puede tener a la vez anotación de tipo y valor por defecto: `d_add: float = 3.3` se lee «casilla `d_add`, número decimal, 3,3 por defecto». La anotación `str` de `parse_voltage` significa «texto», y `-> float`, «la respuesta es un número decimal». Y la descripción de tres funciones ocupa varias líneas: la primera dice qué entrega la función, tras una línea en blanco viene la precisión, y las comillas triples se abren y se cierran una sola vez.

**Calculamos.** El medio del archivo se ha vuelto corto: cada línea es la llamada a un estadillo.

```python
strip_20kv = strip_width(d_el_20kv)
strip_220kv = strip_width(d_el_220kv)
strip_400kv = strip_width(d_el_400kv)

voltage_kv = parse_voltage(voltage_tag)

bands = []                        # one band per building, in the same order
for distance_m in distances_m:
    band = band_for_distance(distance_m)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)

near_count = sum([band is not None and band <= 2 for band in bands])
band_counts = count_by_band(bands)

speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = segment_minutes(segment_km, speed_kmh)
```

Fijémonos en el bucle. La función no imprime nada por su cuenta, y para una distancia negativa simplemente responde `None`. El mensaje de «compruebe la medida» lo imprime quien la ha llamado. Es la separación de la primera pieza: la función calcula, y el código que la llama decide qué decirle a la persona.

En el bucle hay ahora menos líneas, y también conviene decirlo. El contador `near_count = near_count + 1` ya no está: los edificios cercanos los cuenta la forma corta, la lista por comprensión con `sum`. Antes servía para comprobar el contador y se llamaba `near_count_short`; ahora su respuesta es el propio `near_count`. Y los dos mensajes, «is negative» y «fits no band», se han fundido en uno: para la función es la misma respuesta, `None`, así que el bucle imprime un mensaje común, «fits no band: check the measurement and the band boundaries».

**Comprobamos el resultado.** La impresión queda más corta. Los tres márgenes van ahora en una sola línea. Quitamos cuatro líneas que solo servían para las explicaciones: la diferencia de márgenes y su redondeo, la lista de partes de la etiqueta y el segundo recuento de edificios cercanos. Los nombres `voltage_parts` y `near_count_short` ya no existen en el archivo, y una línea con ellos daría un error. Añadimos una línea nueva, la comparación con las respuestas a mano:

```python
print(f"bands as worked out by hand: {bands == expected_bands}")
```

El signo `==` entre dos listas responde `True` solo si las listas tienen la misma longitud y coinciden elemento a elemento, en el mismo orden.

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
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


def strip_width(d_el: float, d_add: float = 3.3, strip_min: float = 5.0) -> float:
    """Width of the strip beside the outer conductor where buildings are not allowed, in metres.

    ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.
    """
    return max(d_add + d_el, strip_min)


def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';', the highest first.
    """
    first_part = voltage_tag.split(";")[0]
    return int(first_part) / 1000


def band_for_distance(distance_m: float) -> int | None:
    """Distance band (1 to 5) of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    if band1_from_m <= distance_m < band1_to_m:
        return 1
    if band2_from_m <= distance_m < band2_to_m:
        return 2
    if band3_from_m <= distance_m < band3_to_m:
        return 3
    if band4_from_m <= distance_m < band4_to_m:
        return 4
    if band5_from_m <= distance_m:        # the last band has no upper boundary
        return 5
    return None                           # no band: check the band boundaries


def count_by_band(bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60


# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = strip_width(d_el_20kv)
strip_220kv = strip_width(d_el_220kv)
strip_400kv = strip_width(d_el_400kv)

voltage_kv = parse_voltage(voltage_tag)

bands = []                        # one band per building, in the same order
for distance_m in distances_m:
    band = band_for_distance(distance_m)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)

near_count = sum([band is not None and band <= 2 for band in bands])
band_counts = count_by_band(bands)

speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"bands as worked out by hand: {bands == expected_bands}")
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")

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

**Dos `return None` en `band_for_distance`.** En la función completa, la raya la entregan dos sitios distintos, y cada uno tiene su propio trabajo.

El primero está **en la entrada**: `if distance_m < 0: return None`. Es la puerta. No existen distancias negativas, así que hay un error en los datos, y un número así no lo dejamos pasar.

El segundo está **al final de todo**, después de todos los intervalos. Es la última red: aquí cae todo lo que no ha encajado en ningún intervalo. ¿Cómo puede pasar, si los intervalos lo cubren todo desde cero en adelante? De dos maneras.

- **La distancia no es un número.** Python tiene un valor especial, `nan` (not a number), que aparece cuando un cálculo se ha estropeado. Las comparaciones `<`, `<=`, `>`, `>=` y `==` con `nan` responden «no»: `nan < 0`, no; `0.0 <= nan < 10.0`, no, y así los cinco intervalos. Python atraviesa todas las comprobaciones y llega a la última línea.
- **Nos hemos equivocado en los límites.** Si entre los intervalos queda un hueco, por ejemplo `band2_to_m = 25.0` y `band3_from_m = 30.0`, un edificio a 27 m no caerá en ninguna parte.

Por eso, junto a la última línea va el comentario «check the band boundaries». Si algún día vemos «fits no band» para una distancia normal, hay que buscar en los límites. Los dos casos los comprobaremos en la consola cuando ejecutemos el archivo.

Y una última cosa. Si una función llega al final sin encontrar un `return`, Python devuelve `None` por sí mismo, como pasaba con `strip_width_printed`. Aun así, escribimos el último `return None` de forma explícita: dentro de un mes se verá que es una decisión y no una línea olvidada.

Llevamos un edificio por todo el archivo montado, para ver cómo trabajan juntos los estadillos. El edificio a 24,9 m, el tercero de la lista:

| Dónde, en el archivo | Qué ve Python | Respuesta |
|---|---|---|
| bucle `for distance_m in distances_m:` | tercera pasada | `distance_m = 24.9` |
| `band = band_for_distance(distance_m)` | llamada al estadillo; en la casilla de «datos» se escribe 24.9 | — |
| dentro: `if distance_m < 0:` | ¿24.9 < 0? | no |
| dentro: `if band1_from_m <= distance_m < band1_to_m:` | ¿0.0 ≤ 24.9 < 10.0? | no |
| dentro: `if band2_from_m <= distance_m < band2_to_m:` | ¿10.0 ≤ 24.9 < 25.0? | sí → `return 2` |
| de nuevo en el bucle: `band = ...` | en el lugar de la llamada está la respuesta | `band = 2` |
| `if band is None:` | ¿2 is None? | no; no hay mensaje |
| `bands.append(band)` | — | en la lista, `[1, 2, 2]` |
| después del bucle: `count_by_band(bands)` | el segundo estadillo cuenta los palotes de toda la lista | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}` |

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
strip: 20 kV 5.0 m, 220 kV 5.0 m, 400 kV 6.1 m
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 5, 5]
bands as worked out by hand: True
3 of 7 buildings are closer than 25 m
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

Hemos reescrito el código sin cambiar las reglas. Este trabajo se llama **refactorización**, y tiene una sola comprobación: las respuestas de antes y de después deben coincidir.

**Antes y después.** Lo comparamos con lo que imprimía el archivo sin funciones:

| Resultado | Sin funciones | Con funciones |
|---|---|---|
| margen para 20, 220 y 400 kV | 5.0, 5.0, 6.1 | 5.0, 5.0, 6.1 |
| tensión según la etiqueta | 30.0 kV | 30.0 kV |
| intervalos | `[1, 2, 2, 3, 4, 5, 5]` | `[1, 2, 2, 3, 4, 5, 5]` |
| a menos de 25 m | 3 of 7 | 3 of 7 |
| contador | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}` | lo mismo |
| tiempo en el tramo | 1.8 min | 1.8 min |

Coincide todo. Solo ha cambiado la impresión. Los tres márgenes van ahora en una sola línea. Y hemos quitado cuatro líneas que solo servían para las explicaciones, cuando veíamos estas reglas por primera vez: la diferencia de márgenes entre 400 y 220 kV (`1.0999999999999996`) y su redondeo (`1.1`), la lista de partes de la etiqueta de tensión (`['30000', '12000']`) y la línea del segundo recuento de edificios cercanos (`the same count in one line: 3`). Esas líneas no cambiaban ninguna regla.

**El código frente a la deducción a mano.** La línea `bands as worked out by hand: True`. No es lo mismo que «el código ha coincidido consigo mismo»: la lista `expected_bands` la hemos deducido de la regla razonando, sin ejecutar el código. La coincidencia significa que la función hace lo que promete el pliego de condiciones en las siete distancias límite.

**Lo estropeamos a propósito, para comprobar la comprobación.** Cambiamos en el archivo `band2_to_m = 25.0` por `band2_to_m = 25.1` y lo ejecutamos. El edificio a 25,0 m se irá al segundo intervalo, y la línea pasará a ser `bands as worked out by hand: False`. Una comprobación que no puede fallar no demuestra nada, y esta sí puede. Volvemos a poner `25.0`.

**Una distancia negativa.** Añadimos al principio de la lista `-3.0`, y al principio de `expected_bands`, `None`, y lo ejecutamos. Las primeras líneas:

```
8 distances, from -3.0 m to 250.0 m
distance -3.0 m fits no band: check the measurement and the band boundaries
distance -3.0 m -> band None
```

La función ha respondido `None`, y el mensaje lo ha impreso el bucle. A ese edificio lo ve también la comprobación de la suma. Hacia el final de la salida:

```
{None: 1, 1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 1 without a band, 8 distances
```

En los intervalos hay siete edificios de ocho, y el octavo queda señalado aparte: sin intervalo. Dejamos las listas como estaban.

**Dos casos de «fits no band».** Un archivo ejecutado con el botón **Run Script** deja sus nombres en la consola: ahora están ahí su función `band_for_distance` y sus límites. Comprobamos los dos casos del apartado sobre los dos `return None`. Igual que `int` convierte un texto en un número entero, `float` convierte un texto en un número decimal, y el texto `"nan"`, en ese valor especial «no es un número»; así se obtiene a propósito, para comprobar:

```python
print(band_for_distance(float("nan")))
```

```
None
```

```python
band3_from_m = 30.0
```

```python
print(band_for_distance(27.0))
```

```
None
```

Restauramos el límite: tecleamos `band3_from_m = 25.0`.

## Dato curioso

En matemáticas, una función tiene, para cada entrada, exactamente una respuesta. Las funciones del núcleo de LineReach están hechas igual: con la misma entrada, siempre la misma respuesta, y no cambian nada a su alrededor. A estas funciones se las llama puras (pure); la documentación de Python las describe así: la función no tiene efectos secundarios y su respuesta depende solo de la entrada [10]. Son las más fáciles de comprobar: basta con comparar la entrada y la respuesta, como hemos hecho con `expected_bands`. La parte del código que trabaja con QGIS no siempre se podrá hacer así: cargar una capa en el proyecto cambia el proyecto. Por eso las reglas y los cálculos los tenemos en un núcleo puro, y el trabajo con el mapa, aparte.

## Secretos del programador

**Una función, una regla.** Si la descripción de una función no cabe en una frase sin «y además», son dos funciones.

**Una función entrega, no imprime.** Imprime quien la llama. Así, la función se puede llamar tanto para siete edificios como para siete mil.

**Una raya es mejor que un número inventado.** Si una función no puede responder con honestidad, que responda `None` y lo diga en la anotación `| None`. Un cero inventado se mezcla sin avisar con las respuestas de verdad.

**Nombres que son verbos o respuestas.** `band_for_distance` se lee como la pregunta «¿intervalo para la distancia?»; `count_by_band`, como una acción. Los nombres de las funciones, como los de los valores, se escriben en minúsculas y con guiones bajos [7].

**La descripción responde a la pregunta «qué devuelve y cuándo».** Lo más valioso de la descripción de `band_for_distance` es «None if the distance is negative». Es justo lo primero que se olvida.

**La respuesta a mano se escribe antes de ejecutar.** `expected_bands` se escribe mirando la regla, no la salida del programa. Si no, la comprobación se convierte en «el código ha coincidido consigo mismo».

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| function (función) | trozo de código con nombre: recibe datos, calcula y entrega una respuesta |
| `def` | la palabra con la que empieza la definición de una función |
| parameter (parámetro) | la casilla de «datos» en la definición: `d_el` |
| argument (argumento) | el número escrito en la casilla al llamar: `2.80` |
| call (llamada) | `strip_width(2.80)`: la función calcula y entrega la respuesta |
| `return` | entregar la respuesta y terminar enseguida el trabajo de la función |
| `None` | valor especial «no hay respuesta», una raya en la casilla; lo devuelve también una función sin `return` |
| stub (valor provisional) | valor o código temporal en el lugar de lo que todavía no está escrito: `return 9` en la consola |
| default value (valor por defecto) | cifra escrita de antemano en la casilla: `d_add=3.3` |
| keyword argument (argumento con nombre) | argumento con el nombre de la casilla: `strip_min=7.0` |
| positional argument (argumento posicional) | argumento que va a una casilla por su posición |
| local name (nombre local) | nombre dentro de una función; fuera no existe |
| docstring (cadena de documentación) | cadena entre comillas triples debajo de `def`; la muestra `help` |
| type hint (anotación de tipo) | rótulo de la casilla y de la respuesta: `distance_m: float`, `-> int \| None`; `dict[int \| None, int]` es un diccionario «intervalo → número de edificios»; Python no lo comprueba |
| `nan` (not a number) | valor decimal especial «no es un número»; las comparaciones `<`, `<=`, `>`, `>=` y `==` con él responden «no» |
| refactoring (refactorización) | reescritura del código sin cambiar sus respuestas |
| pure function (función pura) | función cuya respuesta depende solo de la entrada y que no cambia nada a su alrededor |

## Si algo falla

Todos los mensajes son reales, de Python 3.12 dentro de QGIS 4.4.

**La función imprime, pero no devuelve.** La respuesta es `None`, y después:

```
TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
```

Buscamos `return` en la función. Si no lo tiene, la función devuelve `None`.

**No se ha rellenado una casilla obligatoria:**

```
TypeError: strip_width() missing 1 required positional argument: 'd_el'
```

**Una casilla con cifra ya escrita va antes que una obligatoria:**

```
SyntaxError: parameter without a default follows parameter with a default
```

**Se pregunta fuera por un nombre de la función:**

```
NameError: name 'result' is not defined
```

Hacia fuera solo sale la respuesta que va detrás de `return`; se guarda con un nombre en el sitio de la llamada.

**La función se ha llamado antes de definirla.** Python lee el archivo de arriba abajo. Si la línea `strip_width(d_el_20kv)` está por encima de `def strip_width`, saldrá `NameError: name 'strip_width' is not defined`. Por eso las funciones van entre los datos y el cálculo.

**Paréntesis olvidados en la llamada.** `band = band_for_distance`, sin paréntesis ni número, no llama a la función, sino que guarda en `band` el propio estadillo. En esa línea no habrá error. Saldrá más abajo, al comparar `band <= 2`, con el mensaje `TypeError: '<=' not supported between instances of 'function' and 'int'`. Si vemos `'function'` en el mensaje, buscamos una llamada sin paréntesis.

**La sangría se ha descolocado.** Una línea `return` sin sangría queda fuera de la función: `SyntaxError: 'return' outside function`. Todas las líneas del cuerpo llevan la misma sangría, de cuatro espacios.

**Una distancia normal «fits no band».** Buscamos un hueco entre los límites de los intervalos: el límite superior de uno tiene que ser igual al límite inferior del siguiente.

## Sus datos

Añada a la lista `distances_m` distancias de edificios de su municipio a una línea eléctrica, y a `expected_bands`, los intervalos que haya deducido para ellas a mano con la regla. Mientras el proyecto de QGIS no tenga capas, la distancia se puede estimar en el navegador, en <https://www.openstreetmap.org>, con la barra de escala de la esquina inferior izquierda del mapa. Ejecute el archivo. Si la línea `bands as worked out by hand` muestra `False`, busque qué edificio no coincide. El error puede estar en su deducción a mano, sobre todo en un edificio justo en el límite. O puede estar en los límites de los intervalos, si los ha cambiado. Los dos casos son útiles: así es una comprobación de verdad.

## Tres preguntas para pensar

1. ¿En qué se diferencia `return` de `print`?

:::{dropdown} Respuesta
`print` le muestra el valor a una persona en pantalla, y después la función devuelve `None`. `return` le entrega el valor al programa: en el lugar de la llamada queda la respuesta, y con ella se puede seguir calculando, comparar o guardarla en una lista. Las funciones del núcleo entregan la respuesta, e imprime quien las llama.
:::

2. ¿Por qué `d_add` y `strip_min` han pasado a ser valores por defecto y `d_el` no?

:::{dropdown} Respuesta
3,3 m y 5 m los fija la norma igual para todas las líneas, y casi nunca se cambian. Por eso es razonable escribirlos de antemano en sus casillas. `d_el` depende de la tensión y es distinto en cada línea, así que esa casilla es obligatoria. Si también tuviera una cifra por defecto, una tensión olvidada se convertiría sin avisar en la de otra línea.
:::

3. ¿Por qué la línea `bands as worked out by hand: True` convence más que la simple salida `[1, 2, 2, 3, 4, 5, 5]`?

:::{dropdown} Respuesta
La salida muestra lo que ha calculado el código, pero no dice si es correcto. La lista `expected_bands` está deducida de la regla a mano, antes de ejecutar. Que coincidan dos caminos independientes significa que la función cumple la regla del pliego de condiciones en las siete distancias límite. Y si se estropea un límite, la comprobación da `False`: puede fallar, por eso nos podemos fiar de ella.
:::

## Tres ejercicios

1. Escriba una función `is_near` que reciba un número de intervalo (o `None`) y responda `True` si el edificio está a menos de 25 metros, es decir, en el intervalo 1 o 2. Cuente con ella cuántos de los siete edificios están a menos de 25 m.

:::{dropdown} Respuesta
```python
def is_near(band: int | None) -> bool:
    """True if the building is closer than 25 m (bands 1 and 2)."""
    return band is not None and band <= 2
```

```python
bands = [1, 2, 2, 3, 4, 5, 5]
```

```python
sum([is_near(band) for band in bands])
```

```
3
```

La anotación de tipo `bool` significa «la respuesta es `True` o `False`». La comprobación `band is not None` va primero: con `None`, la comparación `<= 2` daría un error, pero así no se llega a ella. Y `is_near(None)` responde `False`.
:::

2. ¿Qué está mal en esta fila de `config/distance_bands.csv` y cómo se corrige?

```
5,100,beyond 100 m
```

:::{dropdown} Respuesta
En el encabezado del archivo hay cuatro columnas: `band,from_m,to_m,label`, y aquí hay tres celdas. La etiqueta se ha corrido a la columna `to_m`, el límite superior del quinto intervalo ha pasado a ser un texto, y para la etiqueta no ha quedado celda. Las celdas se pueden contar con el ya conocido `split`, que corta la fila por las comas:

```python
"5,100,beyond 100 m".split(",")
```

```
['5', '100', 'beyond 100 m']
```

El quinto intervalo no tiene límite superior, así que la celda `to_m` tiene que estar vacía, es decir, dos comas seguidas:

```python
"5,100,,beyond 100 m".split(",")
```

```
['5', '100', '', 'beyond 100 m']
```

Ahora hay cuatro trozos, y el tercero es un texto vacío, `''`: esa es la celda vacía de `to_m`.
:::

3. Cuente con una sola lista por comprensión, sin la función de los intervalos, cuántas de las siete distancias de prueba son menores de 25 metros. ¿Coincide la respuesta con la de `is_near`?

:::{dropdown} Respuesta
```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
```

```python
sum([d < 25 for d in distances_m])
```

```
3
```

Coincide: tres edificios, a 4,2, 10,0 y 24,9 m. El edificio justo a 25 m no cuenta: 25 < 25 es falso. Es la misma regla de «el límite superior no entra». Dos caminos distintos, por los intervalos y directamente por la distancia, han dado la misma respuesta, y es otra pequeña comprobación.
:::

## Notas y fuentes

1. Python Software Foundation, «The Python Tutorial», Defining Functions. <https://docs.python.org/3/tutorial/controlflow.html#defining-functions>
2. Python Software Foundation, «The Python Tutorial», Default Argument Values y Keyword Arguments. <https://docs.python.org/3/tutorial/controlflow.html#default-argument-values> ; <https://docs.python.org/3/tutorial/controlflow.html#keyword-arguments>
3. Python Software Foundation, «The Python Tutorial», Documentation Strings y Function Annotations. <https://docs.python.org/3/tutorial/controlflow.html#documentation-strings> ; <https://docs.python.org/3/tutorial/controlflow.html#function-annotations>
4. Python Software Foundation, «The Python Language Reference», The return statement. <https://docs.python.org/3/reference/simple_stmts.html#the-return-statement>
5. G. van Rossum, J. Lehtosalo, Ł. Langa, «PEP 484 — Type Hints»: las anotaciones están disponibles durante la ejecución del programa, pero los tipos no se comprueban. <https://peps.python.org/pep-0484/>
6. Python Software Foundation, «Built-in Types», Union Type (`X | Y`, desde Python 3.10); PEP 604. <https://docs.python.org/3/library/stdtypes.html#types-union> ; <https://peps.python.org/pep-0604/>
7. G. van Rossum, B. Warsaw, A. Coghlan, «PEP 8 — Style Guide for Python Code»: líneas en blanco y nombres de funciones. <https://peps.python.org/pep-0008/>
8. M. Kuhn, «QGIS macOS builds for 3.44», lista de correo qgis-psc, 19.11.2025: la compilación de QGIS 3.44 para macOS lleva Python 3.12.11. <https://lists.osgeo.org/pipermail/qgis-psc/2025-November/010680.html>
9. Python Software Foundation, «PEP 257 — Docstring Conventions». <https://peps.python.org/pep-0257/>
10. A. M. Kuchling, «Functional Programming HOWTO», Python Software Foundation, apartado Introduction: funciones sin efectos secundarios, cuya respuesta depende solo de la entrada. <https://docs.python.org/3.12/howto/functional.html>
