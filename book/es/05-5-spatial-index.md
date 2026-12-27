---
title: "Cálculo rápido: el índice espacial"
---

## Dónde lo dejamos

En el archivo de líneas hay tres mapas del mismo terreno: la BTN (57 líneas, 221,8 km), OpenStreetMap (132 líneas, 231,0 km) y el mapa regional. Dos de ellos, la BTN y OpenStreetMap, ya los hemos comparado sitio por sitio. Cada línea de la BTN la marcamos con puntos cada 5 metros, y para cada punto buscamos la distancia a la línea de OpenStreetMap más cercana. Salió que en el 83,0 % de la longitud de las líneas de la BTN hay una línea de OpenStreetMap a no más de 5 metros, y en el 86,9 %, a no más de 10.

Lo calculamos por el camino más directo: desde cada uno de los 44 396 puntos medimos la distancia a cada una de las 132 líneas y tomamos la menor. Son casi seis millones de distancias. Para Lena y para dos mapas todavía se puede hacer así. Pero la misma pregunta, «a qué distancia está la línea más cercana», la herramienta se la hará a cada edificio residencial, para todos los mapas a la vez, y después para 78 municipios. El tiempo del método directo crece como el número de puntos multiplicado por el número de líneas, y con esos volúmenes será demasiado lento.

Hoy aprendemos a encontrar la línea más cercana sin medir la distancia a todas.

Los archivos y las capas de la lección. Hoy no hay archivos nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| `output/lines.gpkg` | **archivo de líneas** | archivo de resultados: las líneas de la zona, una capa por fuente |
| capa `lines_btn` | **capa de líneas BTN** | las líneas de la BTN en la zona de 1 km |
| capa `lines_osm` | **capa de líneas OSM** | las líneas de OpenStreetMap en la zona de 1 km |

## Preparación: las capas y los puntos

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta `lines_btn` y `lines_osm`.

**Si falta alguna de las dos capas**, ejecutamos el script que la hace, el script de líneas BTN o el script de líneas OSM, y guardamos el proyecto.

Tomamos las dos capas por su nombre. `mapLayersByName` responde con una lista de las capas que tienen ese nombre, y `[0]` toma la primera de la lista:

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

Comprobamos el número de líneas y el sistema de referencia de coordenadas:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

57 y 132 líneas, los dos mapas en EPSG:25830, es decir, en metros. Todas las distancias de hoy serán en metros.

Ahora, los puntos a lo largo de las líneas de la BTN, cada 5 metros. Los pone la herramienta de Processing `native:pointsalonglines` [2]:

| Campo de la herramienta | Qué ponemos en él |
|---|---|
| `INPUT` | la capa de líneas BTN |
| `DISTANCE` | 5: el paso entre puntos en metros |
| `OUTPUT` | `"memory:"`: el resultado se queda en memoria, sin archivo |

```python
points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

Metemos todos los puntos en una lista normal de Python y los contamos:

```python
all_points = list(points_btn.getFeatures())
```

```python
len(all_points)
```

```
44396
```

Cada punto representa 5 metros de línea, así que la proporción de puntos es la proporción de longitud.

Dos puntos nos harán falta para las comprobaciones a mano: el primero y el último de la lista. `[0]` toma el primer elemento de la lista, y `[-1]`, el último:

```python
first_point = all_points[0]
```

```python
last_point = all_points[-1]
```

El punto guarda el número de su línea de la BTN en el campo `id` y su sitio en la línea en el campo `distance`, en metros desde el comienzo de la línea:

```python
first_point["id"], first_point["distance"], last_point["id"], last_point["distance"]
```

```
(87970023, 0.0, 250127638, 25680.0)
```

El primer punto está justo al comienzo de la línea 87970023, y el último, a 25 680 metros del comienzo de la línea 250127638.

Y lo último de la preparación: las geometrías de las líneas de OpenStreetMap, una sola vez, en una lista:

```python
osm_geometries = [line.geometry() for line in lines_osm.getFeatures()]
```

```python
len(osm_geometries)
```

```
132
```

## Qué queremos saber

Cómo encontrar la línea de OpenStreetMap más cercana a cada punto sin medir la distancia a cada una de las 132 líneas, y obtener exactamente las mismas cifras.

Imaginemos un punto en el mapa de Lena. Las líneas de OpenStreetMap están repartidas por todo el municipio: a decenas de metros de él, a kilómetros, a decenas de kilómetros. Nos hace falta una, la más cercana. El método directo mide la distancia a las 132, y solo después elige. Casi todo ese trabajo se va en líneas que están lejos sin ninguna duda.

Un ingeniero delante de un mapa no lo hace así. Mira alrededor del punto, ve dos o tres líneas cerca y mide solo hasta ellas. Hoy se lo enseñamos al programa. La herramienta para eso se llama **índice espacial** (spatial index).

Las preguntas de la lección son tres:

1. Cuánto tiempo se lleva el método directo y en qué.
2. Cómo encuentra el índice hasta qué líneas medir y cuáles descartar.
3. Cómo asegurarse de que el método rápido da exactamente las mismas cifras que el directo.

El código nuevo pertenece a la capa de QGIS: trabaja con la geometría.

La comprobación de la lección: la lista de distancias obtenida con el índice coincide cifra a cifra con la lista del método directo, y las proporciones para 5 y 10 metros salen las mismas: 83,0 % y 86,9 %.

## Datos de partida

No hay datos nuevos: trabajamos con la capa de líneas BTN (BTN, edición del 26.06.2026) y la capa de líneas OSM (datos hasta el 13.12.2026) del archivo de líneas, las dos en EPSG:25830. Las atribuciones de las fuentes: «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»; «© OpenStreetMap contributors», <https://www.openstreetmap.org/copyright>.

## La idea de la lección

```text
the direct way (search):              the way with an index:

point ●                               point ●
  |                                     |
  +-- distance to line 1                +-- 1. which boxes are near?   (cheap)
  +-- distance to line 2                |      -> only a few lines
  +-- distance to line 3                |
  +-- ...                               +-- 2. distance only to the lines
  +-- distance to line 132                     in those boxes          (exact)
  |                                     |
  +-- the smallest of 132               +-- the smallest of a few

the same answer, much less work
```

La palabra «caja» del esquema es la palabra principal de la lección. Qué es y por qué con ella no hace falta medir las demás líneas lo veremos pieza a pieza.

## Pieza 1. Cuánto cuesta el método directo

### Un punto

Preguntamos al primer punto a qué distancia está de él cada línea de OpenStreetMap:

```python
distances = [geometry.distance(first_point.geometry()) for geometry in osm_geometries]
```

Se lee así: para cada geometría de la lista de líneas de OpenStreetMap, mide la distancia hasta la geometría de nuestro punto. El método `distance` da la distancia más corta en línea recta del punto a la línea, en metros.

Las tres más pequeñas. `sorted` ordena los números de menor a mayor, y `[:3]` toma los tres primeros:

```python
sorted(distances)[:3]
```

```
[33.10699808435468, 35.60179272843346, 36.938571251590005]
```

La línea más cercana está a 33,1 metros. ¿Y cuántas líneas hay, en total, a menos de 100 metros?

```python
len([d for d in distances if d <= 100])
```

```
19
```

19 de 132. Las otras 113 están a más de 100 metros, muchas a kilómetros, y aun así hemos medido hasta cada una. Ese es el precio del método directo: para encontrar una línea, las mide todas.

### El método directo en una función

Para comparar después los dos métodos en igualdad de condiciones, escribimos el método directo como una función. Una función es un trozo de código con nombre: se le da un punto y responde con un número.

```python
def nearest_by_search(point):
    distances = [geometry.distance(point.geometry()) for geometry in osm_geometries]
    return min(distances)
```

Después de la última línea pulsamos **Enter** otra vez, en una línea vacía.

| Línea | Qué hace |
|---|---|
| `def nearest_by_search(point):` | creamos la función con el nombre `nearest_by_search` («la más cercana, recorriéndolas todas»); lo que se le dé se llama dentro `point` |
| `distances = [...]` | las distancias de este punto a las 132 líneas de OpenStreetMap |
| `return min(distances)` | la función responde con la menor de ellas |

La probamos con dos puntos:

```python
nearest_by_search(first_point), nearest_by_search(last_point)
```

```
(33.10699808435468, 0.39085866896311283)
```

El primer punto: la línea de OpenStreetMap más cercana está a 33,1 metros, es decir, en ese sitio OpenStreetMap no tiene esa línea. El último: a 39 centímetros, la misma línea en los dos mapas.

### El cronómetro

Ahora medimos cuánto tiempo se lleva el método directo con los 44 396 puntos. Para eso, Python tiene el módulo `time`, que forma parte del propio Python. Un módulo es un conjunto de funciones ya hechas, y se carga con la palabra `import`. Si se nos olvida, Python no reconoce el nombre:

```python
time.perf_counter()
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
NameError: name 'time' is not defined. Did you forget to import 'time'
```

Lo importamos:

```python
import time
```

```python
time.perf_counter()
```

```
2337386.218506375
```

`perf_counter` es performance counter, un contador para medir tiempos [3]. Responde con un número de segundos contados desde algún momento del pasado; en su ordenador el número será otro. Por sí solo, ese número no significa nada. Solo tiene sentido la diferencia: anotamos antes del cálculo, anotamos después y restamos.

```text
start = time.perf_counter()        ->  1000.0   (some moment)
... the calculation ...
time.perf_counter()                ->  1027.3
time.perf_counter() - start        ->    27.3   seconds of calculation
```

Hay un detalle. Si anotamos el tiempo en una línea y lanzamos el cálculo en la siguiente, en la medida entra también el tiempo que tardamos en pasar a la línea siguiente. Por eso escribimos las tres acciones en una sola línea, separadas por punto y coma: Python las ejecuta seguidas, sin pausa.

```python
start = time.perf_counter(); nearest_m = [nearest_by_search(point) for point in all_points]; seconds_search = time.perf_counter() - start
```

| Parte de la línea | Qué hace |
|---|---|
| `start = time.perf_counter()` | anotamos el tiempo |
| `nearest_m = [nearest_by_search(point) for point in all_points]` | para cada punto, la distancia más corta por el método directo; las respuestas van a la lista `nearest_m` |
| `seconds_search = time.perf_counter() - start` | cuántos segundos han pasado; lo guardamos en `seconds_search` |

La consola se queda callada calculando; en nuestro ordenador, cerca de medio minuto. Esperamos a que vuelva a aparecer el indicador `>>>`.

```python
seconds_search
```

```
27.323048923164606
```

```python
len(nearest_m)
```

```
44396
```

27,3 segundos en nuestro ordenador; en el suyo saldrá otra cifra. Hay tantas respuestas como puntos. Y el número de distancias que ha medido el método directo:

```python
len(all_points) * len(osm_geometries)
```

```
5860272
```

Casi seis millones, y de cada 132 hacía falta una.

**En pocas palabras:** el método directo mide la distancia de cada punto a cada línea. Su tiempo crece como puntos × líneas: el doble de líneas, el doble de tiempo.

## Pieza 2. La caja alrededor de la línea

Para no medir hasta las líneas lejanas, hay que saber de algún modo que están lejos sin medir la distancia hasta ellas. Para eso, cada línea tiene la descripción más sencilla de su sitio: el rectángulo en el que cabe entera. Se llama **rectángulo envolvente** (bounding box); en adelante diremos, para abreviar, **caja**.

```text
         y max  +-------------------------+
                |        ___              |
                |   ____/   \___          |
                |  /            \____     |
                | /                  \    |
         y min  +-------------------------+
              x min                     x max

the box: the smallest x and y of the line, the largest x and y of the line
```

La caja de una línea la da el método `boundingBox` de la geometría. Tomamos la primera línea de OpenStreetMap:

```python
box = osm_geometries[0].boundingBox()
```

```python
box
```

```
<QgsRectangle: 271554.10468247055541724 4784359.53279922250658274, 272043.04497412731871009 4784537.87216406129300594>
```

La respuesta es un objeto de tipo `QgsRectangle`: Qgs (QGIS) + Rectangle, rectángulo. Tiene dos esquinas: la inferior izquierda y la superior derecha. A cada esquina se le puede preguntar por separado:

```python
box.xMinimum(), box.yMinimum(), box.xMaximum(), box.yMaximum()
```

```
(271554.10468247056, 4784359.5327992225, 272043.0449741273, 4784537.872164061)
```

Y las dimensiones en metros:

```python
box.width(), box.height()
```

```
(488.9402916567633, 178.33936483878642)
```

La caja de esta línea mide 489 por 178 metros.

¿En qué es mejor la caja que la propia línea? Una línea puede tener cientos de segmentos, y para encontrar la distancia hasta ella el programa comprueba cada segmento. La caja son siempre cuatro números. La distancia de un punto a un rectángulo se calcula con unas pocas comparaciones.

Y la propiedad principal de la caja, sobre la que descansa toda la lección:

```text
          +-----------------------+
          |      ____             |     the line is inside its box,
          |  ___/    \______      |     so every place of the line
          +-----------------------+     is at least as far from the point
                     ^                  as the box itself
                     |  20 m
                     ●  point
```

La línea está entera dentro de su caja. Así que ningún sitio de la línea puede estar más cerca del punto que la propia caja. Si la caja está a 20 metros, la línea está a 20 metros o más.

De aquí sale la regla para descartar. Supongamos que ya hemos encontrado una línea a 33 metros. Cualquier línea cuya caja esté a más de 33 metros no puede estar más cerca, y no hace falta medir hasta ella. Se descarta sin medirla ni una vez.

**En pocas palabras:** la caja es un rectángulo alrededor de la línea. La distancia a la caja nunca es mayor que la distancia a la propia línea, así que con las cajas se pueden descartar las líneas lejanas sin medir hasta ellas.

## Pieza 3. El índice: un catálogo de cajas

Las cajas hay que guardarlas en algún sitio de forma que las más cercanas se encuentren rápido. Eso lo hace el **índice espacial**.

Un topógrafo ya lo conoce por el cuadro de distribución de hojas. Para encontrar en qué hoja del mapa 1:50 000 está un punto, nadie abre todas las hojas una tras otra: se mira el cuadro de distribución, donde cada hoja es un rectángulo, y se ve enseguida la que toca. El índice espacial es un cuadro de distribución igual, solo que los rectángulos son las cajas de nuestras líneas. Además, reúne las cajas vecinas en grupos, y los grupos en grupos mayores, y la búsqueda va de los grupos grandes a los pequeños, sin recorrerlo todo [4].

En QGIS, el índice es la clase `QgsSpatialIndex`: Qgs (QGIS) + Spatial (espacial) + Index (índice). Primero lo construimos con la llamada más sencilla, entregándole todas las líneas de OpenStreetMap:

```python
boxes_only = QgsSpatialIndex(lines_osm.getFeatures())
```

El nombre `boxes_only` («solo cajas») se explicará dentro de un minuto. Le pedimos al índice la línea más cercana al primer punto. Para eso tiene el método `nearestNeighbor`, «vecino más próximo»:

```python
boxes_only.nearestNeighbor(first_point.geometry(), 1)
```

```
[3, 38, 6, 11, 53]
```

| Parte | Qué significa |
|---|---|
| `first_point.geometry()` | desde qué geometría buscamos |
| `1` | cuántos de los más cercanos nos hacen falta |
| la respuesta `[3, 38, 6, 11, 53]` | una lista de números de líneas de la capa `lines_osm`. Son los números de los objetos dentro de la capa, los que responde `feature.id()`; no el número de la línea de la BTN del campo `id` ni el número de OpenStreetMap del campo `osm_id` |

Pedimos una y hemos recibido cinco. Y la más cercana, según el método directo, era una línea a 33,1 metros. ¿Qué está pasando?

Un índice así solo conoce las cajas. Y el primer punto está dentro de las cajas de cinco líneas a la vez. Para el índice, las cinco están a cero metros, igual de cerca, y entrega con toda honradez las cinco. A qué distancia están las propias líneas no lo sabe: las líneas no las tiene.

En la documentación de QGIS se dice claramente: si el índice se ha construido sin guardar las geometrías, el vecino más próximo se busca solo por las cajas, y en las líneas no se garantiza el verdadero más cercano [1].

Por eso construimos el índice de otra manera: le pedimos que guarde, junto con las cajas, las propias geometrías. Para eso está el ajuste `flags` con el valor `QgsSpatialIndex.Flag.FlagStoreFeatureGeometries`: «guarda las geometrías de los objetos»:

```python
index = QgsSpatialIndex(lines_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

La misma pregunta:

```python
index.nearestNeighbor(first_point.geometry(), 1)
```

```
[5]
```

Una línea, la número 5. Ahora el índice trabaja como en la pieza 2: con las cajas decide hasta qué líneas medir, y mide ya hasta las geometrías de verdad.

Comprobamos que aquellas cinco líneas no son, en efecto, las más cercanas. El método `geometry` del índice entrega la geometría guardada de una línea por su número. Medimos hasta cada una de las cinco y redondeamos a décimas (`round(número, 1)`):

```python
[round(index.geometry(line_id).distance(first_point.geometry()), 1) for line_id in [3, 38, 6, 11, 53]]
```

```
[108.5, 86.9, 64.0, 1327.1, 52.8]
```

De 52,8 metros a 1,3 kilómetros. El punto está dentro de sus cajas, pero las propias líneas están lejos. Por qué pasa esto se ve en la línea 3. Comparamos su longitud con las dimensiones de su caja:

```python
index.geometry(3).length(), index.geometry(3).boundingBox().width(), index.geometry(3).boundingBox().height()
```

```
(22329.302326505465, 5498.8285383094335, 18894.94562817458)
```

La línea 3, de 22,3 kilómetros, cruza todo el municipio, y su caja mide 5,5 por 18,9 kilómetros. En una caja así cae una parte enorme de Lena, aunque la línea misma sea un hilo estrecho dentro de ella.

```text
+------------------------------------------+   the box of line 3:
|  \                                       |   5.5 km x 18.9 km
|   \__                                    |
|      \_____                              |
|            \        ●  first point       |   inside the box,
|             \___                         |   108.5 m from the line
|                 \______                  |
+------------------------------------------+
```

**En pocas palabras:** `QgsSpatialIndex` es un catálogo de cajas. Para buscar la línea más cercana de verdad, y no la caja más cercana, el índice se construye con `FlagStoreFeatureGeometries`.

## Pieza 4. Un punto, con el índice

Analizamos a mano, hasta el final, la respuesta del índice para el primer punto. El número de la línea más cercana es el primer y único elemento de la lista:

```python
nearest_id = index.nearestNeighbor(first_point.geometry(), 1)[0]
```

La distancia hasta ella:

```python
index.geometry(nearest_id).distance(first_point.geometry())
```

```
33.10699808435468
```

33,1 metros: la misma cifra que dio el método directo.

Ahora, el último punto:

```python
index.nearestNeighbor(last_point.geometry(), 1)
```

```
[11]
```

```python
index.geometry(11).distance(last_point.geometry())
```

```
0.39085866896311283
```

0,39 metros, también lo mismo.

| Punto | Método directo | Con el índice | Línea de OpenStreetMap |
|---|---|---|---|
| `first_point` | 33,1 m | 33,1 m | 5 |
| `last_point` | 0,39 m | 0,39 m | 11 |

El índice no solo sabe responder con la más cercana. Si se le piden tres, da tres números, de la más cercana a la más lejana:

```python
index.nearestNeighbor(first_point.geometry(), 3)
```

```
[5, 102, 13]
```

Son las líneas a 33,1, 35,6 y 36,9 metros: las mismas tres distancias más pequeñas que vimos al principio de la lección, cuando medíamos hasta todas.

**En pocas palabras:** `index.nearestNeighbor(geometría, 1)` responde con una lista de números de las líneas más cercanas; `index.geometry(número)` da la geometría de la línea hasta la que medimos con `distance`.

## Pieza 5. Todos los puntos, con el índice

Escribimos el método con índice como una función igual que la del directo:

```python
def nearest_by_index(point):
    ids = index.nearestNeighbor(point.geometry(), 1)
    distances = [index.geometry(line_id).distance(point.geometry()) for line_id in ids]
    return min(distances)
```

| Línea | Qué hace |
|---|---|
| `def nearest_by_index(point):` | la función «la más cercana, con el índice» |
| `ids = index.nearestNeighbor(point.geometry(), 1)` | los números de las líneas más cercanas; normalmente uno |
| `distances = [...]` | la distancia a cada línea de esa lista |
| `return min(distances)` | la menor |

¿Para qué la lista y `min`, si normalmente la línea es una? Porque a veces son más. Si dos líneas están a la misma distancia del punto, por ejemplo cuando el punto está donde dos líneas se juntan, el índice entrega las dos: no se mete a decidir cuál es «la primera». Sin `min` tendríamos que elegir nosotros; con `min`, la respuesta es una en cualquier caso. Cuántos puntos así tenemos lo contamos un poco más abajo.

Probamos la función con los dos puntos conocidos:

```python
nearest_by_index(first_point), nearest_by_index(last_point)
```

```
(33.10699808435468, 0.39085866896311283)
```

Las mismas dos cifras. Ahora todos los puntos, con cronómetro, con la misma línea que para el método directo:

```python
start = time.perf_counter(); nearest_fast = [nearest_by_index(point) for point in all_points]; seconds_index = time.perf_counter() - start
```

```python
seconds_index
```

```
4.258193476125598
```

```python
len(nearest_fast)
```

```
44396
```

4,3 segundos en lugar de 27,3. Hay tantas respuestas como puntos.

¿Cuántos puntos han recibido del índice más de una línea? Preguntamos a cada punto la longitud de su lista de números y contamos dónde es mayor que uno:

```python
len([point for point in all_points if len(index.nearestNeighbor(point.geometry(), 1)) > 1])
```

```
51
```

51 puntos de 44 396. Pocos, pero sin `min` en la función esas 51 respuestas serían dudosas.

¿Por qué la aceleración no es de decenas de veces, sino de solo algo más de seis? Recordemos la caja de la línea 3: 5,5 por 18,9 kilómetros. Las líneas largas y sinuosas dan cajas enormes, y para muchos puntos varias de esas cajas quedan «a cero». Hasta esas líneas el índice está obligado a medir de verdad. Cuanto más pequeñas sean las cajas y más se ajusten a las líneas, más líneas descarta el índice sin medir. Cómo conseguirlo, en el primer ejercicio de la lección.

**En pocas palabras:** la función con índice está hecha igual que la directa, pero mide la distancia solo hasta las líneas que el índice no ha podido descartar por las cajas.

## Comprobamos el resultado

El método rápido solo sirve si da las mismas respuestas. Comparamos las dos listas enteras. El signo `==` entre dos listas responde `True` solo si tienen la misma longitud y cada número es igual al número que ocupa el mismo sitio:

```python
nearest_fast == nearest_m
```

```
True
```

Las 44 396 distancias coinciden, hasta la última cifra. Los dos métodos están hechos de forma distinta: uno mide hasta todas las líneas, y el otro las selecciona por las cajas. La respuesta es la misma.

Y las cifras por las que calculamos todo esto, las proporciones de la longitud de la BTN que tienen una línea de OpenStreetMap a no más de 5 y de 10 metros:

```python
within_5 = len([d for d in nearest_fast if d <= 5])
```

```python
within_10 = len([d for d in nearest_fast if d <= 10])
```

```python
within_5, within_10
```

```
(36870, 38573)
```

```python
within_5 / len(nearest_fast), within_10 / len(nearest_fast)
```

```
(0.8304802234435534, 0.8688395350932516)
```

83,0 % y 86,9 %, las mismas que dio el método directo. Siguen siendo cifras exploratorias de Lena: según el plan del LineReach study, no cuentan como prueba [5].

Cuántas veces más rápido:

```python
seconds_search / seconds_index
```

```
6.416582308050743
```

| | Método directo | Con el índice |
|---|---|---|
| tiempo para 44 396 puntos (el nuestro) | 27,3 s | 4,3 s |
| puntos a 5 m o menos | 36 870 | 36 870 |
| puntos a 10 m o menos | 38 573 | 38 573 |
| lista de distancias | `nearest_m` | `nearest_fast`, igual a `nearest_m` |

## Dato curioso

En la base del índice espacial de QGIS está el árbol R. Lo inventó Antonin Guttman en Berkeley. En 1984 describió el árbol R (R-tree): un catálogo de rectángulos en el que los rectángulos vecinos están reunidos en grupos, y los grupos, en grupos mayores [4]. Lo escribió para los sistemas de diseño asistido por ordenador y de datos geográficos: los índices normales de las bases de datos sabían buscar por un número, pero no por un sitio en el plano. Once años después, Roussopoulos, Kelley y Vincent mostraron cómo buscar en un árbol así el vecino más próximo: ir de los rectángulos cercanos a los lejanos y descartar todo lo que esté más lejos que la respuesta ya encontrada [7]. Es justamente la regla de la pieza 2. QGIS construye una variante de este árbol, el árbol R\*, que describieron en 1990 Beckmann, Kriegel, Schneider y Seeger [10].

También nuestro archivo de líneas tiene un árbol R. El estándar GeoPackage describe la extensión `gpkg_rtree_index`: para cada geometría guarda sus x e y mínimas y máximas, es decir, su caja [8]. La biblioteca GDAL, con la que QGIS escribe GeoPackage, construye un índice así para cada capa nueva, salvo que se le pida lo contrario [9].

## Secretos del programador

**Primero se mide, después se acelera.** No adivinamos si era lento: cronometramos 27,3 segundos y después lo comparamos con 4,3. Sin medir, es fácil pasarse un día acelerando algo que ya es rápido.

**El tiempo se mide en una sola línea.** Anotar, calcular y restar, separados por punto y coma, para que en la medida no entre la pausa entre líneas.

**El método rápido se coteja con el lento con los mismos datos.** El método lento, pero sencillo, es la referencia. Mientras `nearest_fast == nearest_m` no responda `True`, no hay que fiarse del rápido.

**El índice se construye una sola vez.** Basta con construirlo una vez, y le preguntamos decenas de miles de veces. Construir el índice dentro de la función, de nuevo para cada punto, es perder toda la aceleración.

**Los avisos de la documentación merecen leerse.** Que un índice sin geometrías guardadas solo busca por las cajas está escrito en la ayuda de `nearestNeighbor`. En la consola se abre así: `help(QgsSpatialIndex.nearestNeighbor)`.

## Términos nuevos

| Término | Qué significa |
|---|---|
| índice espacial (spatial index) | un catálogo de las cajas de los objetos de una capa con el que se encuentran rápido los objetos cercanos a un sitio |
| rectángulo envolvente, caja (bounding box) | el rectángulo más pequeño, con los lados paralelos a los ejes, en el que el objeto cabe entero |
| `QgsRectangle` | un rectángulo en QGIS: `xMinimum`, `yMinimum`, `xMaximum`, `yMaximum`, `width`, `height` |
| `boundingBox()` | método de la geometría: su caja |
| `QgsSpatialIndex` | el índice espacial en QGIS |
| `FlagStoreFeatureGeometries` | ajuste del índice: guardar las geometrías de los objetos, y no solo las cajas |
| `nearestNeighbor(geometría, n)` | los números de los n objetos más cercanos; si hay distancias iguales, pueden ser más |
| `index.geometry(número)` | la geometría de un objeto guardada en el índice |
| `import time`, `time.perf_counter()` | el módulo de tiempo de Python y el contador de segundos para medir |
| `;` | separa varias órdenes en una misma línea |
| árbol R (R-tree) | la estructura del índice: rectángulos reunidos en grupos y grupos de grupos |

## Si algo falla

**`NameError: name 'time' is not defined. Did you forget to import 'time'`.** El módulo de tiempo no está importado. Ejecutamos `import time` y repetimos la línea. Después de reiniciar QGIS, hay que importarlo otra vez.

**`KeyError: 'No geometry with feature id 3 exists in the index.'`** en la línea con `index.geometry(...)`. El índice se ha construido sin `flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries` y no tiene geometrías. Así responde el índice `boxes_only`:

```python
boxes_only.geometry(3)
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
KeyError: 'No geometry with feature id 3 exists in the index.'
```

Volvemos a construir el índice, con el ajuste, y volvemos a ejecutar el `def` de la función que lo usa.

**`TypeError: QgsSpatialIndex.nearestNeighbor(): arguments did not match any overloaded call`**, y debajo, `argument 1 has unexpected type 'QgsFeature'`. Al índice le hemos dado el punto entero, el objeto de la capa, y él espera una geometría:

```python
index.nearestNeighbor(first_point, 1)
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
TypeError: QgsSpatialIndex.nearestNeighbor(): arguments did not match any overloaded call:
  overload 1: argument 1 has unexpected type 'QgsFeature'
  overload 2: argument 1 has unexpected type 'QgsFeature'
```

Escribimos `first_point.geometry()`.

**`nearestNeighbor(..., 1)` responde con varios números.** No es un error: con distancias iguales, el índice entrega todas las iguales. Con cajas sin geometrías pasa a menudo; con geometrías, rara vez (en nuestro caso, 51 puntos). La función con `min` da una sola respuesta en cualquier caso.

**Después de `def`, la consola muestra `...` y no pasa nada.** La consola espera el final de la función. Pulsamos **Enter** en una línea vacía.

## Sus datos

El índice no depende de Lena: hace falta una capa de líneas y unos puntos en el mismo sistema de referencia de coordenadas en metros. La comprobación más útil es la dirección contraria, de las líneas de OpenStreetMap a las líneas de la BTN. Para ella hace falta un índice, ahora de las líneas de la BTN:

```python
points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

```python
def nearest_btn(point):
    ids = index_btn.nearestNeighbor(point.geometry(), 1)
    distances = [index_btn.geometry(line_id).distance(point.geometry()) for line_id in ids]
    return min(distances)
```

```python
nearest_back = [nearest_btn(point) for point in points_osm.getFeatures()]
```

```python
back_10 = len([d for d in nearest_back if d <= 10])
```

```python
len(nearest_back), back_10, back_10 / len(nearest_back)
```

```
(46258, 39034, 0.8438324181763155)
```

En el 84,4 % de la longitud de las líneas de OpenStreetMap hay una línea de la BTN a no más de 10 metros. En su territorio, compare el tiempo del método directo con el del método con índice: cuantas más líneas, mayor es la diferencia. Y compruebe con `==` que las listas coinciden.

## Tres preguntas para pensar

1. El índice sin geometrías guardadas respondió para el primer punto con cinco líneas, y ninguna era la más cercana. ¿Por qué?

:::{dropdown} Respuesta
Un índice así solo conoce las cajas. El primer punto está dentro de las cajas de cinco líneas, así que para el índice las cinco están a cero metros. Y la línea más cercana de verdad, la número 5, está a 33,1 metros del punto, y su caja tampoco está a cero. El índice no puede comparar las propias líneas: no las tiene.
:::

2. ¿Por qué con la caja se puede descartar una línea sin medir la distancia hasta ella?

:::{dropdown} Respuesta
La línea está entera dentro de su caja, así que ningún sitio de ella está más cerca del punto que la propia caja. Si la caja está más lejos que la línea ya encontrada, también la línea que contiene está más lejos. No hay por qué medir hasta ella.
:::

3. El método con índice ha resultado 6,4 veces más rápido. ¿Qué hay que hacer con los datos para que sea aún más rápido, y por qué?

:::{dropdown} Respuesta
Hacer las cajas más pequeñas. Una línea larga y sinuosa da una caja enorme, en la que caen miles de puntos alejados de la propia línea; hasta una línea así el índice está obligado a medir. Si se cortan las líneas en trozos cortos, las cajas se ajustan a las líneas, y el índice lo descarta casi todo sin medir.
:::

## Tres ejercicios

1. Corte las líneas de OpenStreetMap en segmentos entre vértices vecinos con la herramienta `native:explodelines` [2] (campos `INPUT` y `OUTPUT`), construya un índice de los segmentos, busque la distancia más corta para todos los puntos de la BTN y cronometre el tiempo. ¿Coincide la lista con `nearest_m`?

:::{dropdown} Respuesta
```python
pieces_osm = processing.run("native:explodelines", {"INPUT": lines_osm, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces_osm.featureCount()
```

```
1129
```

```python
index_pieces = QgsSpatialIndex(pieces_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

```python
def nearest_by_pieces(point):
    ids = index_pieces.nearestNeighbor(point.geometry(), 1)
    distances = [index_pieces.geometry(piece_id).distance(point.geometry()) for piece_id in ids]
    return min(distances)
```

```python
start = time.perf_counter(); nearest_pieces = [nearest_by_pieces(point) for point in all_points]; seconds_pieces = time.perf_counter() - start
```

```python
seconds_pieces
```

```
1.6511847963556647
```

```python
nearest_pieces == nearest_m
```

```
True
```

Las 132 líneas se han convertido en 1129 segmentos. El tiempo ha bajado de 4,3 a 1,7 segundos, 16,5 veces más rápido que el método directo, y la lista es la misma. La distancia a una línea es la distancia a su segmento más cercano, así que las respuestas no cambian; solo cambian las cajas: un segmento corto tiene una caja pequeña.
:::

2. Escriba una función `share_within(distances, limit)` que responda con la proporción de las distancias de una lista que no superan `limit`. Pruébela con `nearest_fast` para 5 y 10 metros.

:::{dropdown} Respuesta
```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

```python
share_within(nearest_fast, 5), share_within(nearest_fast, 10)
```

```
(0.8304802234435534, 0.8688395350932516)
```
:::

3. Imprima en una sola línea el tiempo de los dos métodos, con una cifra decimal, con una f-string, en la forma `27.3 s against 4.3 s`.

:::{dropdown} Respuesta
```python
print(f"{seconds_search:.1f} s against {seconds_index:.1f} s")
```

```
27.3 s against 4.3 s
```

En su caso las cifras serán otras: el tiempo depende del ordenador.
:::

## Notas y fuentes

1. QGIS Python API, clase `QgsSpatialIndex`: métodos `nearestNeighbor` (aviso de que sin `FlagStoreFeatureGeometries` solo se busca por las cajas; con distancias iguales puede haber más números) y `geometry`. <https://qgis.org/pyqgis/master/core/QgsSpatialIndex.html> (consultado el 17.12.2026); el mismo texto, en `help(QgsSpatialIndex.nearestNeighbor)` en QGIS 4.4.0.
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Points along geometry, Explode lines. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> (consultado el 17.12.2026).
3. Python 3.12 documentation, módulo `time`, función `perf_counter`. <https://docs.python.org/3.12/library/time.html#time.perf_counter>
4. A. Guttman, «R-trees: a dynamic index structure for spatial searching», Proceedings of the 1984 ACM SIGMOD International Conference on Management of Data, págs. 47–57. <https://doi.org/10.1145/602259.602266>
5. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026), plan de análisis, apartado 10: Lena, municipio exploratorio; Cabrales, municipio de comprobación. <https://doi.org/10.17605/OSF.IO/2CF6X>
6. Las respuestas del código las obtuvimos el 17.12.2026 en QGIS 4.4.0 (macOS) con las capas del archivo de líneas: la BTN de la edición del 26.06.2026 y el extracto de OpenStreetMap con datos hasta el 13.12.2026. El tiempo de cálculo depende del ordenador.
7. N. Roussopoulos, S. Kelley, F. Vincent, «Nearest neighbor queries», Proceedings of the 1995 ACM SIGMOD International Conference on Management of Data, págs. 71–79. <https://doi.org/10.1145/223784.223794>
8. OGC GeoPackage Encoding Standard, versión 1.4, anexo F.3 «R-tree Spatial Indexes», extensión `gpkg_rtree_index`. <https://www.geopackage.org/spec/> (consultado el 17.12.2026).
9. GDAL, driver GPKG — GeoPackage vector, opción de creación de capa `SPATIAL_INDEX` (por defecto, `YES`). <https://gdal.org/en/stable/drivers/vector/gpkg.html> (consultado el 17.12.2026).
10. N. Beckmann, H.-P. Kriegel, R. Schneider, B. Seeger, «The R\*-tree: an efficient and robust access method for points and rectangles», Proceedings of the 1990 ACM SIGMOD International Conference on Management of Data, págs. 322–331. <https://doi.org/10.1145/93597.98741> ; código fuente de QGIS, `src/core/qgsspatialindex.cpp`: variante `RTree::RV_RSTAR`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/qgsspatialindex.cpp> (consultado el 20.12.2026).
