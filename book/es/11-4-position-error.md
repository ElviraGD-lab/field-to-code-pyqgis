---
title: "Cuánto depende la cifra del error del mapa"
site:
  hide_footer_links: true
---

## Dónde lo dejamos

La herramienta, en la versión 0.4.1, ha funcionado en un segundo municipio, Cabrales, sin cambios. En los dos municipios hemos dado dos pasos del estudio LineReach study. El primero: los tres mapas abiertos de líneas no coinciden en todas partes, y difieren en las líneas pequeñas, las que van hacia las casas. El segundo: por eso, en el número de viviendas a menos de 25 m de una línea según los distintos mapas, la cifra más alta es 1,8 veces la más baja en Cabrales y 2,6 veces en Lena.

Los dos pasos trataban de un mismo error del mapa: una línea puede no estar en él. Hoy toca el tercer paso, y trata de otro error [1]. Supongamos que ya hemos elegido el mapa y que la línea está en él. Pero no está dibujada con exactitud: según la descripción del propio mapa BTN, puede estar a unos metros de su sitio real [2]. ¿Cuánto cambia por ello nuestra respuesta?

Con esta lección terminan las comprobaciones. Al final declaramos la versión 0.9.

Los archivos de la lección. Hay un solo nombre nuevo:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `scripts/11_04_position_error.py` | **script del error de posición** | script nuevo: mil cálculos repetidos con las líneas desplazadas; está en `scripts` de los dos proyectos |

Los archivos que modificamos hoy:

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| registro de cambios `linereach/CHANGELOG.md` | la regla del cálculo y, después, su resultado y el título de la versión | piezas 3 y 7 |
| archivo de descripción del complemento `linereach/metadata.txt` | el número de versión | pieza 7 |
| `linereach/README.md` | la línea sobre la versión | pieza 7 |

El código del cálculo y los archivos de ajustes no los tocamos: están congelados con la etiqueta `v0.4.1`.

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. El estudio LineReach study tiene cuatro pasos: la coincidencia de los mapas (RQ1), las viviendas según el mapa (RQ2), el error de posición (RQ3) y la comprobación con las llamadas al servicio 112 en 78 municipios de Asturias (H1). Los dos primeros están hechos; hoy, el tercero. La pregunta RQ3 dice así: cuánto cambia el número de viviendas a menos de 25 m de una línea si las líneas se desplazan dentro de la exactitud declarada de la BTN [1]. Según el plan de versiones, después viene la versión 0.9: todas las comprobaciones hechas y descritas [3].

## Preparación

**QGIS 4.4** está abierto con el proyecto `linereach_cabrales.qgz`, el complemento LineReach instalado y la consola de Python abierta.

**VS Code** está abierto con la carpeta de la herramienta `linereach`; `git status` responde `nothing to commit, working tree clean`.

## Qué queremos saber

Cuánto depende el número de viviendas a menos de 25 m de una línea de que la línea esté dibujada en el mapa con un error.

**Para qué saberlo.** Una cifra calculada con un mapa de líneas tiene dos errores distintos.

```
   completeness                              position
   the line is not on the map                the line is on the map, a few metres aside

   on the ground   ------------------        on the ground   ------------------
   on the map      (nothing)                 on the map       - - - - - - - - - -   3 m away

   measured by comparing the maps            cannot be seen by comparing maps;
   and counting dwellings by map             measured today: shift the lines within
   (RQ1 and RQ2)                             the stated accuracy and count again (RQ3)
```

El esquema se lee de izquierda a derecha. A la izquierda, el error de completitud: la línea existe sobre el terreno, pero no está en el mapa. Ese lo medimos comparando los mapas entre sí y contando las viviendas con cada uno. A la derecha, el error de posición: la línea está en el mapa, pero apartada de su sitio real. Comparando mapas no se puede medir: ninguno de ellos conoce el sitio real.

Hay que conocer los dos errores, y sobre todo cuál de ellos es mayor. De eso depende qué debe hacer quien calcula con mapas abiertos. Si es mayor el error de posición, necesita mapas más exactos. Si es mayor el error de completitud, necesita mapas más completos o un segundo mapa, y la exactitud al metro cambiará poco. Mientras el segundo error no esté medido, no se puede elegir.

Hay también una segunda razón. Después de comparar los mapas queda una duda: ¿y si el número de viviendas difiere de un mapa a otro simplemente porque cada uno dibuja las mismas líneas un poco fuera de su sitio? El cálculo de hoy mostrará cuántas viviendas puede llevar al otro lado del umbral una imprecisión dentro de lo declarado, y esa cifra se pondrá al lado de la diferencia entre los mapas.

Diremos el resultado desde ya, para que se vea adónde vamos: el error de posición mueve el número de viviendas en un pequeño porcentaje, y la elección del mapa lo cambia en casi el doble o más. A continuación, cómo se llega a esto.

**Cómo plantear el cálculo.** Las respuestas ingenuas son dos, y son opuestas. La primera: el error es de tres metros y el umbral de veinticinco; es una menudencia, no cambiará nada. La segunda: hay muchas casas justo en el límite de los 25 m; desplaza la línea tres metros y la mitad de ellas quedarán al otro lado. Las dos respuestas son conjeturas. Solo se pueden comprobar contando.

La dificultad está en que la posición real de la línea no la conocemos. Solo sabemos cómo es el error: en la descripción de la BTN dice que el error medio cuadrático de posición es de 3 m, y el máximo, de 5 m [2]. Así que se puede hacer esto: desplazar las líneas muchas veces al azar, pero tal como lo permite esa exactitud, y cada vez volver a contar las viviendas. No sale una cifra, sino mil, y en ellas se ve entre qué límites oscila la respuesta.

La idea de la lección:

```
   lines as mapped  ------------------------------>  one count
        |
        |  shift every line by a random vector
        |  (normal on each axis, never longer than 5 m)
        v
   lines, realisation 1     ->  count 1
   lines, realisation 2     ->  count 2
   ...
   lines, realisation 1000  ->  count 1000
                                    |
                                    v
                 median, 2.5th and 97.5th percentiles of the 1000 counts
```

El esquema se lee de arriba abajo. Arriba, el cálculo normal: las líneas tal como están en el mapa, una cifra. Debajo, lo mismo mil veces, y cada vez todas las líneas un poco desplazadas. Abajo, resumimos las mil cifras en tres: el centro y los límites entre los que queda el 95 % de las respuestas.

Esta manera de proceder se llama **método de Montecarlo**: en lugar de una fórmula, muchas pruebas al azar.

Siete piezas:

1. **El modelo del error.**
2. **Números aleatorios que se pueden repetir.**
3. **La regla antes que el cálculo.**
4. **Una casa en el umbral.**
5. **El script.**
6. **Qué ha salido.**
7. **La versión 0.9.**

La comprobación de la lección: el número de edificios a los que puede alcanzar el desplazamiento, contado a mano, coincide con la columna del script; la cifra «tal como está en el mapa» del script coincide con la del script de viviendas por mapa; una segunda ejecución del script da las mismas cifras; el archivo guardado con las mil respuestas da la misma mediana.

## Datos de partida

No hay datos nuevos. El script toma del proyecto tres capas: `residential_buildings`, `lines_btn` y `lines_osm`.

## Pieza 1. El modelo del error

Tenemos que convertir dos cifras de la descripción del mapa, 3 m y 5 m, en una regla con la que desplazar la línea.

Un desplazamiento es un vector: cuántos metros hacia el este, `dx`, y cuántos hacia el norte, `dy`. La longitud del desplazamiento es la raíz cuadrada de `(dx² + dy²)`. El error medio cuadrático de 3 m habla de la longitud. Si el error en cada eje es el mismo y los ejes son independientes, a cada eje le corresponde una cantidad raíz de dos veces menor:

```python
round(3 / 2 ** 0.5, 2)
```

```
2.12
```

Esta cifra está escrita en el plan del estudio: el desplazamiento en cada eje es una variable aleatoria con distribución normal, media 0 y desviación típica de 2,12 m [1]. Una distribución normal quiere decir que los desplazamientos pequeños son frecuentes, los grandes son raros, y hacia un lado y hacia el otro, por igual.

La segunda cifra, 5 m, es un tope. La distribución normal da de vez en cuando también valores grandes, y el mapa promete que un error de más de 5 m no se da. Por eso, un vector de más de 5 m lo descartamos y sacamos otro.

Y la última decisión: la línea se desplaza entera, todos sus puntos con un mismo vector. La forma de la línea se conserva. Así es como se equivoca un mapa: si una línea se dibujó tres metros más al norte, se dibujó así entera, y no cada apoyo por separado.

**En pocas palabras:** el desplazamiento de una línea es un vector; en cada eje, una distribución normal de 2,12 m; de más de 5 m no hay; la línea se desplaza entera.

## Pieza 2. Números aleatorios que se pueden repetir

Los números aleatorios en Python los da el módulo `random`. No nos hace falta un cálculo simplemente aleatorio, sino uno que cualquiera pueda repetir y obtener las mismas cifras. Para eso, el generador de números aleatorios tiene una **semilla**, en inglés seed: el número desde el que empieza. Un generador al que se le da la misma semilla recorre, de una ejecución a otra, exactamente la misma secuencia de números [4].

```python
import random
```

```python
generator = random.Random(1)
```

```python
generator.gauss(0, 2.12)
```

```
2.7309516766895814
```

`random.Random(1)` crea un generador propio con la semilla 1. Su método `gauss` recibe la media y la desviación típica y saca con ellas un valor de una variable con distribución normal [4]. Preguntamos otra vez:

```python
generator.gauss(0, 2.12)
```

```
3.0728246904435146
```

La cifra es otra: el generador avanza por su secuencia. Y ahora creamos un segundo generador con la misma semilla:

```python
again = random.Random(1)
```

```python
again.gauss(0, 2.12)
```

```
2.7309516766895814
```

La misma cifra que la primera vez. La secuencia entera queda determinada por la semilla.

Miremos con qué frecuencia actúa el tope de 5 m. Sacamos cien mil vectores y contamos la proporción de los largos:

```python
vectors = [(generator.gauss(0, 2.12), generator.gauss(0, 2.12)) for i in range(100000)]
```

```python
long_ones = [v for v in vectors if (v[0] ** 2 + v[1] ** 2) ** 0.5 > 5]
```

```python
round(100 * len(long_ones) / len(vectors), 1)
```

```
6.1
```

Alrededor de seis vectores de cada cien miden más de 5 m. Sin el tope, el más largo de los cien mil sería este:

```python
round(max((v[0] ** 2 + v[1] ** 2) ** 0.5 for v in vectors), 1)
```

```
10.6
```

Más de diez metros: el doble de lo que admite el mapa. El tope hace falta.

**En pocas palabras:** un generador con semilla da siempre la misma secuencia; seis vectores de cada cien miden más de 5 m, y esos los volvemos a sacar.

## Pieza 3. La regla antes que el cálculo

En este cálculo hay muchos puntos en los que se puede elegir de distintas maneras: la semilla, el número de realizaciones, qué mapas desplazar, qué tomar como resultado. Todo eso lo anotamos y lo enviamos a GitHub antes de la primera ejecución. La razón es la misma que con la regla de robustez: si se elige después, se puede, sin darse cuenta, elegir lo que queda más bonito.

Las decisiones son estas.

1. **La semilla:** 20261229, la fecha de hoy. Un número sin ningún significado especial, y eso es bueno: no se le puede acusar de estar escogido.
2. **Las realizaciones:** 1000, como en el plan [1].
3. **Qué mapas.** Dos conjuntos. La BTN sola: la exactitud está declarada precisamente para ella. Y la BTN junto con OpenStreetMap: así calcula la herramienta. OpenStreetMap no tiene una exactitud declarada propia, así que le aplicamos las cifras de la BTN y lo llamamos abiertamente un supuesto.
4. **Qué contamos.** En cada realización, las viviendas de los edificios a menos de 25 m de la línea desplazada más próxima.
5. **Qué damos a conocer.** La cifra «tal como está en el mapa» y, de las mil respuestas, la mediana y dos percentiles: el 2,5 y el 97,5. Entre ellos queda el 95 % de las respuestas.

**Cambio: el registro de cambios.** Abrimos `linereach/CHANGELOG.md`.

*Dónde.* El apartado `## Towards 0.9`, después de la última entrada. La entrada nueva:

```markdown
- Position error of the lines (RQ3 of the study): the seed, 20261229, and the rule of the simulation are fixed before it is made: 1,000 realisations; every line feature shifted as a whole by a random vector, normal with a standard deviation of 2.12 m on each axis and never longer than 5 m (the stated accuracy of BTN); line inputs BTN alone, and BTN and OpenStreetMap together; in each realisation the dwellings nearer than 25 m to a line; reported as the median and the 2.5th and 97.5th percentiles.
```

Guardamos, lo anotamos y lo enviamos:

```
git add CHANGELOG.md
git commit -m "Position error of the lines: seed and rule of the simulation fixed before it is made"
git push
```

**En pocas palabras:** la semilla, el número de realizaciones, los conjuntos de mapas y la forma del resultado están anotados y enviados antes del cálculo.

## Pieza 4. Una casa en el umbral

La regla está anotada y enviada; ahora ya podemos abrir los datos. Antes de escribir un script de mil realizaciones, hacemos un desplazamiento a mano, para un solo edificio. Así se verá qué es exactamente lo que repite el script.

En la consola, con el proyecto de Cabrales abierto. Tomamos la capa de edificios residenciales y las líneas de la BTN como una lista de geometrías:

```python
project = QgsProject.instance()
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
btn_lines = [line.geometry() for line in project.mapLayersByName("lines_btn")[0].getFeatures()]
```

Para cada edificio buscamos la distancia a la línea más próxima y la guardamos en un diccionario: la clave es el número del edificio en la capa, y el valor, los metros.

```python
distance_of = {building.id(): min(line.distance(building.geometry()) for line in btn_lines) for building in buildings.getFeatures()}
```

```python
len(distance_of)
```

```
3025
```

```python
len([d for d in distance_of.values() if d < 25])
```

```
115
```

115 edificios a menos de 25 m de una línea de la BTN tal como está en el mapa: la misma cifra que en la tabla de viviendas por mapa.

Ahora, la pregunta principal de esta pieza: ¿a qué edificios les puede cambiar algo el desplazamiento de una línea? Una línea se desplaza como mucho 5 m. Por tanto, la distancia de un edificio a ella también cambia como mucho 5 m. Repartimos los edificios en tres grupos:

```python
len([d for d in distance_of.values() if d < 20])
```

```
74
```

```python
len([d for d in distance_of.values() if 20 <= d < 30])
```

```
74
```

```python
len([d for d in distance_of.values() if d >= 30])
```

```
2877
```

74 edificios están a menos de 20 m: se mueva como se mueva la línea, seguirán a menos de 25. 2877 edificios están a más de 30 m: nunca quedarán a menos de 25. Y solo 74 edificios, entre 20 y 30 m, pueden cruzar el umbral en un sentido o en otro. Toda la dispersión de la respuesta la producen ellos: 74 edificios de 3025.

Tomamos un edificio justo en el umbral:

```python
at_edge = [number for number, d in distance_of.items() if 23 <= d < 25]
```

```python
len(at_edge)
```

```
23
```

```python
one = buildings.getFeature(at_edge[0]).geometry()
```

```python
round(distance_of[at_edge[0]], 1)
```

```
23.9
```

Hasta la línea hay 23,9 m. El edificio cuenta como situado junto a la línea, pero su margen es de poco más de un metro.

Desplazar la línea con un vector y medir la distancia al edificio es lo mismo que dejar la línea en su sitio y desplazar el edificio con el vector opuesto: la distancia entre ellos no cambia por ello. El edificio es un polígono pequeño, y es más sencillo moverlo. Escribimos para ello una función. En la consola, la función la escribimos entera, en una sola celda, y después de la última línea pulsamos Enter otra vez:

```python
def distance_after_shift(building, lines, dx, dy):
    moved = QgsGeometry(building)
    moved.translate(-dx, -dy)
    return min(line.distance(moved) for line in lines)
```

`QgsGeometry(building)` hace una copia de la geometría, para que el propio edificio se quede en su sitio. El método `translate` desplaza la copia: `-dx` metros hacia el este y `-dy` hacia el norte. Comprobamos la función con un desplazamiento nulo, que no tiene que cambiar nada:

```python
round(distance_after_shift(one, btn_lines, 0, 0), 1)
```

```
23.9
```

Ahora, un desplazamiento al azar. El generador lo tomamos con la semilla 1:

```python
generator = random.Random(1)
```

```python
dx, dy = generator.gauss(0, 2.12), generator.gauss(0, 2.12)
```

```python
round(dx, 1), round(dy, 1)
```

```
(2.7, 3.1)
```

Son las mismas dos cifras con las que empezaba el generador con la semilla 1 en la pieza anterior. La línea está desplazada 2,7 m hacia el este y 3,1 m hacia el norte. La longitud de ese desplazamiento:

```python
round((dx * dx + dy * dy) ** 0.5, 1)
```

```
4.1
```

Menos de 5 m; el vector sirve. La distancia del edificio a la línea desplazada:

```python
round(distance_after_shift(one, btn_lines, dx, dy), 1)
```

```
24.3
```

Antes, 23,9; ahora, 24,3. El edificio sigue a menos de 25 m. Diez desplazamientos más, seguidos:

```python
ten = [round(distance_after_shift(one, btn_lines, generator.gauss(0, 2.12), generator.gauss(0, 2.12)), 1) for i in range(10)]
```

```python
ten
```

```
[24.9, 22.0, 23.9, 24.1, 25.9, 24.0, 20.6, 21.5, 24.4, 25.8]
```

```python
len([d for d in ten if d < 25])
```

```
8
```

En ocho casos de diez el edificio está junto a la línea, y en dos ya no: 25,9 y 25,8 m. El mismo edificio, el mismo mapa, y unas veces entra en el recuento y otras no. El tope de 5 m no lo hemos puesto en estos diez desplazamientos: esto es un experimento, no el cálculo.

El script hace lo mismo, solo que para todos los edificios a los que puede alcanzar el desplazamiento, para todas las líneas a la vez, con el tope de 5 m y mil veces. A esos edificios los llamamos en adelante edificios al alcance.

**En pocas palabras:** el desplazamiento de una línea solo puede cambiar el recuento a través de los edificios que están entre 20 y 30 m de ella; en Cabrales, con la BTN, son 74 de 3025.

## Pieza 5. El script

Creamos el archivo `11_04_position_error.py` en la carpeta `scripts` del proyecto de Cabrales.

El script repite el experimento de la casa para todos los edificios y todas las líneas, mil veces. Si se hace por las bravas, salen millones de operaciones pesadas: mil veces desplazar todas las líneas y mil veces volver a buscar la distancia desde cada uno de los tres mil edificios. Dos ideas del experimento hacen que el cálculo sea rápido.

La primera. A los edificios a más de 30 m de cualquier línea el desplazamiento les da igual; lo acabamos de contar. Se pueden descartar una sola vez, antes de todas las realizaciones. Y para los demás basta con recordar, no la línea entera de kilómetros, sino solo su trozo cercano al edificio.

La segunda. No desplazamos la línea, sino una copia del edificio, con el vector opuesto, como en la función `distance_after_shift`.

**Primera parte: los ajustes.**

```python
# How much does the number of dwellings near lines change when the lines are shifted within the accuracy
# of the map? (question RQ3 of the LineReach study)
# 1,000 times every line is moved as a whole by a random vector: normal on each axis, never longer than 5 m.
# Each time the dwellings in the residential buildings nearer than 25 m to the nearest moved line are counted.
# Two line inputs: BTN alone, and BTN and OpenStreetMap together (what the tool uses).
# Printed: the count with the lines as mapped, and the median, the 2.5th and 97.5th percentiles, the smallest
# and the largest of the 1,000 counts. The 1,000 counts are saved to output/position_error. Only totals of the municipality.
# The seed and this rule were fixed before the simulation. The same script runs in the project of any municipality.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open. About a minute.

import random
import statistics
from pathlib import Path

from qgis.core import QgsFeature, QgsGeometry, QgsProject, QgsSpatialIndex

from linereach import linereach_results        # the installed plugin: the same choice of overhead lines as the tool makes

SEED = 20261229
REALISATIONS = 1000
SIGMA_M = 2.12              # standard deviation on each axis: the RMSE of BTN, 3 m, divided by the square root of 2
MAX_SHIFT_M = 5.0           # the maximum error of BTN: a longer vector is drawn again
NEAR_M = 25.0               # the registered threshold
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"BTN": ["lines_btn"], "BTN+OSM": ["lines_btn", "lines_osm"]}
```

La línea `from linereach import linereach_results` toma del complemento instalado el módulo de resultados. De él nos hace falta una función, `overhead_lines`: quita los conductores dentro de las subestaciones igual que lo hace la propia herramienta.

**Segunda parte: un desplazamiento al azar.**

```python
def shift_vector(generator: random.Random) -> tuple[float, float]:
    """One random shift of a line in metres: normal on each axis, drawn again while it is longer than the maximum."""
    while True:
        dx = generator.gauss(0, SIGMA_M)
        dy = generator.gauss(0, SIGMA_M)
        if (dx * dx + dy * dy) ** 0.5 <= MAX_SHIFT_M:
            return dx, dy
```

Aquí hay una construcción nueva: `while True:`. Es un bucle sin condición de parada: se repite hasta que lo interrumpen desde dentro. Lo interrumpe `return`: en cuanto el vector no mide más de 5 m, la función lo devuelve y termina. Si el vector es largo, `return` no se ejecuta, y el bucle saca otro. Eso es justo «sacar otro».

**Tercera parte: los edificios a los que puede alcanzar el desplazamiento.**

```python
def buildings_in_reach(buildings, lines: list) -> list:
    """The buildings that a shift can bring nearer than NEAR_M to a line.

    For each of them: its dwellings, its geometry, and the pieces of the lines around it with the number of their line.
    A line farther than NEAR_M + MAX_SHIFT_M can never come nearer than NEAR_M, so it is left out.
    """
    reach = NEAR_M + MAX_SHIFT_M
    index = QgsSpatialIndex()
    for number, line in enumerate(lines):
        feature = QgsFeature()
        feature.setId(number)
        feature.setGeometry(line)
        index.addFeature(feature)
    found = []
    for building in buildings.getFeatures():
        geometry = building.geometry()
        around = geometry.buffer(reach + 1, 8)      # 1 m more: the buffer is drawn with straight pieces
        pieces = [(number, lines[number].intersection(around))
                  for number in index.intersects(around.boundingBox()) if lines[number].distance(geometry) < reach]
        if pieces:
            found.append((building[DWELLINGS_FIELD] or 0, geometry, pieces))
    return found
```

Las líneas llegan como una lista de geometrías. El índice espacial lo construimos nosotros: a cada línea le damos un número, su lugar en la lista. Para cada edificio dibujamos a su alrededor un área de 31 m, preguntamos al índice qué líneas pueden tocarla y nos quedamos con aquellas a las que el edificio está a menos de 30 m. De cada una de esas líneas tomamos solo el trozo dentro del área, `intersection`. El metro de más hace falta porque QGIS dibuja un área redonda con segmentos rectos cortos, y queda algo más pequeña que la real.

La función devuelve una lista: para cada edificio, sus viviendas, su geometría y los trozos de líneas con sus números.

**Cuarta parte: el recuento para un conjunto de desplazamientos.**

```python
def dwellings_near(found: list, shifts: list) -> int:
    """Dwellings in the buildings nearer than NEAR_M to a line, when line number i is moved by shifts[i]."""
    dwellings = 0
    for building_dwellings, geometry, pieces in found:
        for number, piece in pieces:
            dx, dy = shifts[number]
            moved = QgsGeometry(geometry)
            moved.translate(-dx, -dy)                # moving the line by (dx, dy) is moving the building by (-dx, -dy)
            if moved.distance(piece) < NEAR_M:
                dwellings += building_dwellings
                break
    return dwellings
```

`shifts` es una lista de vectores, uno por cada línea. Para cada edificio recorremos los trozos de líneas cercanos. La copia del edificio la desplazamos con el vector opuesto al desplazamiento de esa línea y medimos la distancia al trozo. Si es menor de 25 m, las viviendas del edificio entran en el recuento, y `break` detiene el recorrido de los trozos: el edificio ya está contado, y no se puede contar dos veces.

**Quinta parte: los datos, el cálculo, el resultado.**

```python
# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
result_folder = project_folder / "output" / "position_error"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found_layers = project.mapLayersByName(name)
    if not found_layers:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found_layers[0]
result_folder.mkdir(exist_ok=True)

# Calculate
print(f"seed {SEED}, {REALISATIONS} realisations, shift: normal, {SIGMA_M} m on each axis, at most {MAX_SHIFT_M:g} m")
print(f"{'lines':8} {'features':>8} {'in reach':>8} {'as mapped':>9} {'median':>7} {'2.5 %':>7} {'97.5 %':>7} {'smallest':>8} {'largest':>8}")
for label, line_names in RUNS.items():
    lines = []
    for name in line_names:
        kept, left_out = linereach_results.overhead_lines(layers[name])
        lines += [line.geometry() for line in kept.getFeatures()]
    found = buildings_in_reach(layers["residential_buildings"], lines)
    as_mapped = dwellings_near(found, [(0, 0)] * len(lines))
    generator = random.Random(SEED)
    counts = []
    for realisation in range(REALISATIONS):
        shifts = [shift_vector(generator) for line in lines]
        counts.append(dwellings_near(found, shifts))

    # Check the result
    if len(counts) != REALISATIONS:
        raise ValueError(f"{label}: {len(counts)} counts, expected {REALISATIONS}")
    cuts = statistics.quantiles(counts, n=40, method="inclusive")     # 39 cut points: the first is 2.5 %, the last 97.5 %
    print(f"{label:8} {len(lines):8} {len(found):8} {as_mapped:9} {statistics.median(counts):7g} {cuts[0]:7g} {cuts[-1]:7g} {min(counts):8} {max(counts):8}")

    # Save
    (result_folder / f"counts_{label.replace('+', '_')}.csv").write_text(
        "dwellings_nearer_than_25_m\n" + "\n".join(str(count) for count in counts) + "\n", encoding="utf-8")
print(f"saved: {len(RUNS)} files in output/position_error")
```

La lista de capas que tienen que estar en el proyecto el script la reúne él solo a partir de `RUNS`: en `needed` entran la capa de edificios y cada nombre de capa de líneas una sola vez.

Para cada conjunto de mapas: reunimos las líneas, buscamos los edificios al alcance, contamos la cifra «tal como está en el mapa» (todos los desplazamientos nulos), creamos un generador con la semilla y mil veces sacamos desplazamientos para todas las líneas y contamos las viviendas.

El resultado lo resume `statistics.quantiles`. De una lista de números obtenemos con ella los puntos de corte, que son uno menos que el número de partes `n` [5]. Con `n=40` los puntos son 39, y el paso entre ellos es del 2,5 %: el primero es el percentil 2,5, y el último, el 97,5. Cómo funciona se ve en un ejemplo pequeño con `n=4`:

```python
import statistics
```

```python
statistics.quantiles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], n=4, method="inclusive")
```

```
[3.5, 6.0, 8.5]
```

Tres puntos dividen once números en cuatro partes iguales; el punto del medio, 6, es la mediana.

Guardamos el archivo y pulsamos **Run Script**. El cálculo dura unos diez segundos. La respuesta para Cabrales:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            16      148       147     145     137     152      131      157
BTN+OSM        64      282       261     260     245     272      228      278
saved: 2 files in output/position_error
```

La columna `in reach` en la fila `BTN` da 148 edificios. Son nuestros 74 y 74 del experimento de la casa: todos los que están a menos de 30 m de una línea de la BTN.

Copiamos el archivo en `linereach_lena/scripts`, abrimos el proyecto `linereach_lena.qgz` y lo ejecutamos:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            57      205       272     274     266     292      262      299
BTN+OSM       189      300       397     404     393     423      364      431
saved: 2 files in output/position_error
```

Y volvemos al proyecto de Cabrales.

**En pocas palabras:** el script selecciona una sola vez los edificios a 30 m de las líneas, después desplaza las líneas mil veces y cuenta las viviendas; así, mil cálculos repetidos ocupan unos segundos.

## Pieza 6. Qué ha salido

Las columnas: cuántas líneas hay en el conjunto; cuántos edificios al alcance; las viviendas a menos de 25 m «tal como está en el mapa»; la mediana de las mil respuestas; los percentiles 2,5 y 97,5; la respuesta más pequeña y la más grande.

**Cabrales, los dos mapas juntos.** Tal como está en el mapa, 261 viviendas. La mediana de las mil respuestas, 260. En el 95 % de los casos, la respuesta está entre 245 y 272. Las más extremas de las mil, 228 y 278.

**Lena, los dos mapas juntos.** Tal como está en el mapa, 397. La mediana, 404; el 95 % de las respuestas, entre 393 y 423; las extremas, 364 y 431.

**La BTN sola.** Cabrales: 147, mediana 145, de 137 a 152. Lena: 272, mediana 274, de 266 a 292.

La primera respuesta ingenua no se ha confirmado: la cifra cambia. La segunda tampoco: no cambia al doble, sino en un pequeño porcentaje. La anchura del intervalo en el que queda el 95 % de las respuestas va de 15 a 30 viviendas. Qué proporción de la propia cifra es eso, para los dos mapas juntos en Cabrales y en Lena:

```python
round(100 * (272 - 245) / 261, 1)
```

```
10.3
```

```python
round(100 * (423 - 393) / 397, 1)
```

```
7.6
```

Y para la BTN sola, en el mismo orden:

```python
round(100 * (152 - 137) / 147, 1)
```

```
10.2
```

```python
round(100 * (292 - 266) / 272, 1)
```

```
9.6
```

Entre el 7,6 y el 10,3 % de la cifra.

**Las tres respuestas juntas.** Ahora tenemos respuesta a las tres preguntas del estudio sobre los mapas, y se pueden poner en una sola tabla:

| Pregunta | Lena | Cabrales |
|---|---|---|
| RQ1. Qué proporción de la longitud de las líneas de un mapa confirma otro, con una tolerancia de 10 m | entre el 71,5 y el 86,5 % | entre el 78,8 y el 98,5 % |
| RQ2. Las viviendas a menos de 25 m de una línea según los distintos mapas | de 204 a 540 | de 147 a 261 |
| RQ3. La misma cifra con la BTN y OpenStreetMap juntos, con las líneas desplazadas dentro de la exactitud del mapa (el 95 % de las respuestas) | de 393 a 423; en el mapa, 397 | de 245 a 272; en el mapa, 261 |

La segunda y la tercera fila se pueden comparar directamente: cuántas veces es mayor la cifra más alta que la más baja. Para la elección del mapa, en Lena y en Cabrales:

```python
round(540 / 204, 1)
```

```
2.6
```

```python
round(261 / 147, 1)
```

```
1.8
```

Para el error de posición, en el mismo orden:

```python
round(423 / 393, 2)
```

```
1.08
```

```python
round(272 / 245, 2)
```

```
1.11
```

Según el mapa elegido, el número de viviendas junto a las líneas cambia 1,8–2,6 veces. Por el error de posición en el mapa elegido, 1,08–1,11 veces. Qué líneas están en el mapa importa más que la exactitud con que están dibujadas.

Una observación sobre Lena. La cifra «tal como está en el mapa», 397, está en el borde inferior del intervalo 393–423: con casi cualquier desplazamiento salen más viviendas junto a las líneas, no menos. Si el mapa se equivoca como él mismo dice de sí, el recuento con el mapa en Lena más bien se queda corto que se pasa. En Cabrales no ocurre: 261 está en el medio.

**Respuesta a la tercera pregunta.** Dentro de la exactitud declarada de la BTN, el número de viviendas a menos de 25 m de una línea cambia en un pequeño porcentaje: el 95 % de las respuestas cabe en un intervalo de una anchura de entre el 7,6 y el 10,3 % de la cifra.

Lo que esta respuesta no cubre. La exactitud de la BTN está declarada para puntos claramente identificables, no para líneas, y bajo el arbolado el error probablemente es mayor [2]. A OpenStreetMap le hemos aplicado cifras ajenas. Desplazar una línea entera es una simplificación: el error real puede ser distinto en distintos tramos. Por eso, «un pequeño porcentaje» es la respuesta con la exactitud declarada, y no un límite superior.

**Qué se deduce de esto.**

- *Para quien calcula con un mapa abierto.* Con la exactitud declarada, el punto débil de los mapas abiertos de líneas no son los metros, sino la completitud: qué líneas no están en el mapa. Un segundo mapa, y saber dónde difieren los mapas, aportan más que un dibujo más exacto de las líneas ya trazadas. La cifra en sí se da con el nombre del mapa y con su dispersión: 261 viviendas, y con la exactitud declarada del mapa, de 245 a 272.
- *Para el estudio.* La imprecisión del dibujo dentro de lo declarado mueve el recuento en un pequeño porcentaje, y entre un mapa y otro la cifra llega a ser casi el doble o más. Es decir, la diferencia entre los mapas son sobre todo líneas distintas, y no las mismas líneas dibujadas un poco fuera de su sitio.
- *Para quien siga adelante.* No hemos encontrado ningún trabajo que compare entre sí varios mapas abiertos de líneas de distribución con una exactitud de metros y muestre cómo cambia el número de viviendas junto a las líneas según el mapa elegido y según el error de posición; de momento no lo hemos buscado de forma sistemática [1]. El método es abierto y se repite en cualquier lugar donde haya OpenStreetMap, un segundo mapa de líneas y edificios. Nuestra respuesta se ha obtenido para dos municipios de una misma región de montaña, y no se puede trasladar a otros lugares sin un cálculo igual.

**Lo que queda.** Los tres pasos han dicho hasta qué punto se puede creer el número de viviendas junto a las líneas como medición. El último paso del estudio, la comprobación H1, dirá si esa cifra significa algo en la práctica: si hay más llamadas al servicio 112 por árboles sobre los cables, cables caídos y cortes de luz allí donde es mayor la proporción de viviendas junto a las líneas. Para él hacen falta los 78 municipios de Asturias.

**En pocas palabras:** el error de posición mueve la respuesta en un pequeño porcentaje; la elección del mapa, en casi el doble o más.

## Comprobamos el resultado por una segunda vía

**Los edificios al alcance.** En el experimento de la casa contamos a mano: a menos de 30 m de una línea de la BTN en Cabrales hay 74 y 74 edificios, 148 en total. El script selecciona esos edificios a su manera, con el índice espacial y un área alrededor de cada edificio, y en la columna `in reach` tiene los mismos 148.

**La cifra «tal como está en el mapa».** El script de viviendas por mapa daba para Cabrales 147 viviendas con la BTN y 261 con los dos mapas, y para Lena, 272 y 397. El script de hoy calcula lo mismo de una manera completamente distinta, con trozos de líneas, y con desplazamientos nulos da las mismas cuatro cifras. Por tanto, la selección de edificios y de trozos no ha perdido nada.

**La repetibilidad.** Ejecutamos el script otra vez en el proyecto de Cabrales. La respuesta es la misma hasta la última cifra:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            16      148       147     145     137     152      131      157
BTN+OSM        64      282       261     260     245     272      228      278
saved: 2 files in output/position_error
```

La semilla cumple su función.

**Las mil guardadas.** Leemos el archivo con las respuestas y calculamos nosotros:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
sorted(path.name for path in (home / "output" / "position_error").iterdir())
```

```
['counts_BTN.csv', 'counts_BTN_OSM.csv']
```

```python
counts = [int(text) for text in (home / "output" / "position_error" / "counts_BTN_OSM.csv").read_text(encoding="utf-8").split("\n")[1:-1]]
```

```python
len(counts), statistics.median(counts), min(counts), max(counts)
```

```
(1000, 260.0, 228, 278)
```

Mil respuestas, mediana 260, extremas 228 y 278: como en la tabla. ¿Y cuántas veces de mil salió exactamente lo mismo que en el mapa?

```python
sum(1 for count in counts if count == 261)
```

```
60
```

Sesenta veces de mil. La cifra del mapa es una de las respuestas posibles, y ni mucho menos la única.

## Pieza 7. La versión 0.9

Las seis comprobaciones están hechas y descritas, las tres preguntas del estudio sobre los mapas tienen respuesta, y las pruebas se lanzan solas. Según el plan de versiones, esta es la versión 0.9 [3].

**Cambio: el registro de cambios.** Abrimos `linereach/CHANGELOG.md`. Hay dos cambios.

**La primera: el resultado del cálculo.** *Dónde.* Después de la entrada sobre la regla del cálculo que añadimos en la pieza 3. La entrada nueva:

```markdown
- Position error of the lines (RQ3), 1,000 realisations with seed 20261229: dwellings nearer than 25 m with the lines as mapped, then the median and the 2.5th and 97.5th percentiles of the 1,000 counts. Lena: BTN alone 272, then 274 and 266 to 292; BTN and OpenStreetMap together 397, then 404 and 393 to 423. Cabrales: BTN alone 147, then 145 and 137 to 152; BTN and OpenStreetMap together 261, then 260 and 245 to 272. The error of position moves the count by a few per cent, far less than the choice of the map does.
```

**La segunda: el título de la versión.** *Para qué.* El apartado se llamaba «hacia la 0.9»; el camino está recorrido.

Antes:

```markdown
## Towards 0.9

### <date>
```

Después:

```markdown
## 0.9, <date>

The fifth version. It is not a release. The six checks of `CHECKS.md` have been run and reported: totals (the dwellings by sub-area equal the dwellings by building: Lena 8,196, Cabrales 3,260), dwellings against the census (passed), travel time (not failed), robustness (passed), portability (the run on Cabrales with no change to the code: passed), and distances, which did not reach its threshold (70 of 100 buildings confirmed against 90) because the line maps do not hold every line seen on the orthophoto, not because of the calculation. The tests run on GitHub after every push. The code of the calculation and the settings files are those of the tag `v0.4.1`: version 0.9 changes the version number and the documents only.

### <date>
```

En lugar de `<date>`, en el título va el día en que se terminó la última comprobación; en nuestro caso, `29 December 2026`. El párrafo dice honradamente cómo salió cada comprobación, también la que no superó su umbral.

**Cambio: el archivo de descripción del complemento.** Abrimos `linereach/metadata.txt`.

Antes:

```ini
version=0.4.1
```

Después:

```ini
version=0.9
```

**Cambio: el README.** Abrimos `linereach/README.md`, el apartado `## Status`.

Antes:

```markdown
Version 0.4 is complete (29 December 2026, `CHANGELOG.md`): all six outputs of the specification for one municipality in one run of the plugin, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Después:

```markdown
Version 0.9 is complete (29 December 2026, `CHANGELOG.md`): every check of `CHECKS.md` run and reported, the run on a second municipality with no change to the code among them, and the tests run on GitHub after every push. The next version is in `docs/ROADMAP.md`. There is no release yet.
```

Guardamos los tres archivos. Las pruebas, la anotación, la etiqueta y el envío:

```
python3 -m unittest discover -s tests
git add CHANGELOG.md README.md metadata.txt
git commit -m "Version 0.9: every check run and reported; position error of the lines for Lena and Cabrales"
git tag -a v0.9 -m "Version 0.9: every check run and reported"
git push
git push origin v0.9
```

Comprobamos la promesa que hicimos al poner la primera etiqueta: el código del cálculo y los ajustes no han cambiado desde entonces.

```
git diff v0.4.1 --stat -- "*.py" config
```

La respuesta está vacía. Entre `v0.4.1` y `v0.9`, en los archivos de código y de ajustes no hay ni una diferencia; han cambiado el número de versión y los documentos.

```
git tag -n1
```

```
v0.4.1          Version 0.4.1: development on Lena ends here
v0.9            Version 0.9: every check run and reported
```

El archivo ZIP del complemento lo montamos de nuevo con la misma orden `git archive`; el anterior lo apartamos en `output/archive` con la fecha en el nombre, y el nuevo lo instalamos con **Install from ZIP**. En la consola:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.9'
```

**En pocas palabras:** el resultado del cálculo y cómo salieron todas las comprobaciones están en el registro de cambios; la versión 0.9 lleva su etiqueta; el código del cálculo es el mismo que el de la etiqueta `v0.4.1`.

## Qué mostramos y qué no

Hacia fuera salen seis cifras por cada conjunto de mapas: el recuento tal como está en el mapa, la mediana, los dos percentiles y la respuesta menor y la mayor. Los archivos con las mil respuestas también se pueden mostrar: en ellos solo hay sumas por municipio. Qué casas concretas cruzan el límite de los 25 m, el script no lo imprime ni lo guarda. En el experimento de la casa solo imprimimos distancias: ni el número del edificio ni su ubicación.

## Dato curioso

El método recibió su nombre a finales de la década de 1940, en el laboratorio de Los Alamos. El artículo desde el que se suele contar su historia se titula simplemente «The Monte Carlo Method»: lo publicaron Nicholas Metropolis y Stanislaw Ulam en septiembre de 1949 en la revista de la Asociación Estadounidense de Estadística [6]. Y el nombre, según los recuerdos del propio Metropolis, salió de una historia familiar de Ulam: los viajes a Montecarlo eran la pasión de un tío suyo, que para hacerlos pedía dinero prestado a los parientes [7]. El casino viene a cuento: allí y aquí la respuesta no se obtiene razonando, sino con un gran número de pruebas al azar.

## Secretos del programador

**La semilla forma parte del resultado.** Un cálculo con números aleatorios sin la semilla anotada no se puede comprobar: a otra persona le saldrán otras cifras, y no se sabrá si es un error o el azar. La semilla se escribe en el código, en el informe y en el registro.

**Primero, descartar lo que no puede influir.** Mil cálculos repetidos han ocupado unos segundos porque el trabajo pesado se ha hecho una sola vez: se han seleccionado los edificios a 30 m de las líneas y los trozos de línea cercanos a ellos. Antes de acelerar un bucle, conviene preguntarse qué se puede sacar de él.

**Una cifra todavía no es una respuesta.** Una cifra calculada con un mapa que tiene error tiene una dispersión. Se da honradamente junto con la cifra: 261 y, con la exactitud declarada del mapa, de 245 a 272.

## Términos nuevos

| Término | Qué significa |
|---|---|
| método de Montecarlo, *Monte Carlo method* | una respuesta a partir de un gran número de pruebas al azar |
| realización, *realisation* | un cálculo repetido con un conjunto de desplazamientos al azar |
| semilla, *seed* | el número desde el que el generador de números aleatorios empieza la secuencia |
| distribución normal, *normal distribution* | las desviaciones pequeñas son frecuentes, las grandes son raras, y hacia los dos lados por igual |
| desviación típica, *standard deviation* | una medida de la dispersión; en nuestro caso, 2,12 m en cada eje |
| percentil, *percentile* | el valor por debajo del cual queda una proporción dada de los números |
| completitud del mapa, *completeness* | si está en el mapa todo lo que hay sobre el terreno |
| exactitud posicional, *positional accuracy* | cuánto se acerca lo dibujado en el mapa al sitio real |

## Si algo falla

Hoy no hemos tenido errores. Los mensajes que dará el script si falta algo:

| Qué vemos | Por qué | Qué hacer |
|---|---|---|
| `ValueError: the project has no layer lines_osm: run the script that makes it first` | está abierto otro proyecto, o la capa se ha renombrado | abrir el proyecto del municipio; los nombres de las capas, como en los scripts de preparación |
| `ModuleNotFoundError: No module named 'linereach'` | el complemento LineReach no está instalado o está desactivado | **Plugins → Manage and Install Plugins**: instalarlo desde el ZIP y marcar la casilla |

El segundo mensaje es la respuesta habitual de Python a un paquete que falta; nosotros no lo hemos provocado hoy.

## Sus datos

- **Qué necesita el proyecto.** Una capa `residential_buildings`: polígonos de edificios residenciales con un campo numérico de viviendas, cuyo nombre figura en `DWELLINGS_FIELD`. Capas de líneas con los nombres del diccionario `RUNS`. Todas las capas en un mismo sistema de coordenadas en metros. El complemento LineReach instalado: de él toma el script la selección de las líneas aéreas.
- **Un solo mapa.** Deje en `RUNS` una sola línea, por ejemplo `RUNS = {"OSM": ["lines_osm"]}`. La lista de capas necesarias la reúne el script él solo a partir de `RUNS`.
- **Otro mapa de líneas.** Tome su exactitud declarada. El error medio cuadrático dividido por la raíz de dos va en `SIGMA_M`, y el error máximo, en `MAX_SHIFT_M`.
- **Otro umbral.** `NEAR_M`. El alcance lo calcula el script él solo, como el umbral más el desplazamiento máximo.
- **Su propia semilla.** Anótela antes de la ejecución en un sitio donde la anotación lleve fecha.
- **El mapa no tiene exactitud declarada.** También es un resultado: se dice así, y el cálculo se hace con cifras ajenas, como un supuesto.

## Tres preguntas para pensar

1. ¿Por qué un vector de más de 5 m lo descartamos y sacamos otro, en lugar de acortarlo a 5 m?

:::{dropdown} Respuesta
Si se acortaran, todos los vectores largos se convertirían en desplazamientos de exactamente 5 m, y habría una cantidad inverosímil de ellos, seis de cada cien. Cuando se saca otro, los vectores largos simplemente no aparecen, y los demás conservan sus proporciones.
:::

2. La cifra «tal como está en el mapa» para Cabrales es 261, y la mediana de las mil respuestas, 260. ¿Quiere decir eso que los desplazamientos casi no cambian nada?

:::{dropdown} Respuesta
No. La mediana está cerca de la cifra del mapa, pero las respuestas en sí van de 228 a 278, y exactamente 261 solo ha salido 60 veces de mil. El centro se ha quedado en su sitio, pero hay dispersión.
:::

3. El número de viviendas calculado con un mapa de líneas tiene dos errores: el de completitud y el de posición. ¿Cuál de ellos es mayor en nuestros dos municipios y de dónde se deduce?

:::{dropdown} Respuesta
El error de completitud. Según los distintos mapas, la cifra más alta del número de viviendas es 1,8 veces la más baja en Cabrales y 2,6 veces en Lena. Con el desplazamiento de las líneas dentro de la exactitud declarada, cambia 1,08–1,11 veces.
:::

## Tres ejercicios

1. En Cabrales, el desplazamiento de las líneas de la BTN solo puede llevar al otro lado del umbral de 25 m a 74 edificios de 3025. ¿Qué proporción es, en porcentaje?

:::{dropdown} Respuesta
```python
round(100 * 74 / 3025, 1)
```

```
2.4
```
:::

2. Al generador `random.Random(7)` se le ha pedido `gauss(0, 2.12)` tres veces. Después se ha creado un generador nuevo `random.Random(7)` y se le ha pedido una vez. ¿Con cuál de las tres primeras cifras coincidirá la respuesta, y por qué?

:::{dropdown} Respuesta
Con la primera. Un generador con la misma semilla empieza la misma secuencia desde el principio.
:::

3. En el script de viviendas por mapa, «a menos de 25 m» se tomaba de los intervalos de distancia, y no se escribía como el número 25. ¿Qué fila de la lista `bands` del archivo `config/distance_bands.csv` fija ese límite, y por qué es más fiable tomarlo del archivo?

:::{dropdown} Respuesta
El segundo intervalo, `2,10,25,very close`: su límite superior es de 25 m. Si se cambian los límites en el archivo, un script que lee el archivo seguirá de acuerdo con la herramienta, mientras que un número escrito en el código se apartará de ella sin avisar.
:::

## Notas y fuentes

1. LineReach study, registro en OSF: «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», apartados 1–4 (el problema y lo que falta), 5 (la pregunta RQ3), 8.5 (el método) y 12 (la semilla se publica antes del cálculo). <https://doi.org/10.17605/OSF.IO/2CF6X>
2. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», apartado 4.1 «Exactitud posicional»: 4.1.1, error medio cuadrático de 3 m; 4.1.2, error máximo de 5 m; las dos magnitudes se miden en puntos claramente identificables. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026).
3. LineReach: plan de versiones `docs/ROADMAP.md`, reglas de comprobación `CHECKS.md`, supuestos `docs/ASSUMPTIONS.md` (A3). <https://github.com/ElviraGD-lab/linereach>
4. Python, documentación del módulo `random`: la clase `Random`, la semilla, la función `gauss`. <https://docs.python.org/3/library/random.html> (consultado el 29.12.2026).
5. Python, documentación del módulo `statistics`: la función `quantiles`. <https://docs.python.org/3/library/statistics.html> (consultado el 29.12.2026).
6. Metropolis N., Ulam S. The Monte Carlo Method. Journal of the American Statistical Association, 1949, vol. 44, n.º 247, pp. 335–341.
7. Metropolis N. The Beginning of the Monte Carlo Method. Los Alamos Science, número especial, 1987, pp. 125–130. <https://mcnp.lanl.gov/pdf_files/Article_1987_LAS_Metropolis_125--130.pdf> (consultado el 30.12.2026).
8. Las ejecuciones y los cálculos de la lección: QGIS 4.4.0, Python 3.12.11, 29.12.2026; datos: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21.
