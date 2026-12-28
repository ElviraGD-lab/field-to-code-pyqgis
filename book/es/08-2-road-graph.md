---
title: "El grafo de carreteras y el tiempo más corto"
---

## Dónde lo dejamos

Tenemos toda la materia prima para el tiempo de llegada. La tabla de parques `data/fire_stations.csv`: 21 parques de bomberos de Asturias, cada uno con su servicio, su horario de guardia, su punto y su fuente. Para Lena, a 20 km como mucho del límite, hay tres parques del SEPA: Mieres, Proaza y San Martín del Rey Aurelio. La capa de carreteras `roads` del archivo `output/roads.gpkg`: 22 197 tramos alrededor de Lena, cada uno con su clase, su velocidad `speed_kmh`, sus minutos `minutes` y la etiqueta de sentido único `oneway`.

Pero los minutos de cada tramo todavía no son el tiempo de llegada. El camión de bomberos no recorre un solo tramo, sino una cadena de cientos de tramos, y de todas las cadenas posibles necesita la más rápida. Hoy enseñamos al ordenador a encontrar esa cadena.

Los archivos de la lección. Hay cinco nombres nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| grafo de carreteras | **grafo** | las carreteras convertidas en nodos y aristas: solo vive en la memoria mientras funciona el script |
| módulo `qgis.analysis` | **biblioteca de análisis de redes** | la parte de QGIS que construye un grafo a partir de una capa de líneas y busca los caminos más cortos |
| `linereach_lena/scripts/08_02_travel_time.py` | **script de tiempos** | script nuevo: el tiempo desde el parque más cercano hasta cada nodo de las carreteras, de día y de noche |
| capa `road_times` en `output/roads.gpkg` | **capa de tiempos** | capa nueva: un punto en cada nodo de las carreteras, con los minutos y el parque más cercano de día y de noche |
| capa `route_check` | **ruta de comprobación** | capa temporal: la ruta más larga de Lena, para comprobarla a mano |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La distancia a las líneas está calculada para los 4183 edificios residenciales de Lena. Para el tiempo de llegada hemos reunido los parques y las carreteras. Hoy, el tiempo más corto por carretera desde el parque más cercano hasta cada punto de la red viaria. Después quedarán el trayecto de la carretera a la propia casa y la comprobación del tiempo con un servicio de rutas independiente; entonces al primer resultado de la herramienta solo le faltará la clase de urgencia.

El código de la lección pertenece a la capa QGIS: el grafo lo construye la biblioteca de QGIS, y nuestras reglas (qué servicio, qué margen, qué parques de noche) llegan de la tabla de parques y de los ajustes del script.

En la carpeta de la herramienta `linereach` cambia hoy un documento: los supuestos `docs/ASSUMPTIONS.md`.

## Preparación

No hace falta reiniciar QGIS: hoy el núcleo no cambia. Abrimos el proyecto `linereach_lena.qgz` y la consola de Python.

```python
project = QgsProject.instance()
```

Hacen falta las capas `roads` y `boundary`:

```python
[name for name in ["roads", "boundary"] if not project.mapLayersByName(name)]
```

```
[]
```

Lista vacía: las dos capas están en el proyecto. Si en la respuesta aparece un nombre, añadimos la capa desde el archivo donde la guardó el script:

```python
for name, file_name in [("roads", "roads.gpkg"), ("boundary", "boundary.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

Después de la última línea del bucle pulsamos **Enter** otra vez, en la línea vacía. Si no existe el archivo `roads.gpkg`, ejecutamos antes el script de carreteras `08_01_roads.py`, y si no existe `boundary.gpkg`, el script de zonas `04_04_zones.py`.

Las clases de la biblioteca de análisis de redes la consola ya las conoce: al arrancar importa el módulo `qgis.analysis` entero. Aun así ejecutamos la línea de importación: en el script es obligatoria, y en ella se ve qué cinco clases harán falta hoy:

```python
from qgis.analysis import QgsGraph, QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
```

Qué hace cada una lo veremos a lo largo de la lección.

## Qué queremos saber

Cuántos minutos tarda el camión de bomberos desde el parque más cercano hasta cada punto de las carreteras de Lena, y cuál es el parque más cercano, de día y de noche.

La idea de la lección:

```
roads layer: 22,197 segments with speed_kmh and oneway
        |
        |  QgsVectorLayerDirector + QgsNetworkSpeedStrategy + QgsGraphBuilder
        v
graph: nodes (road ends and bends) and edges (pieces of road), each edge costs seconds
        |
        |  stations tied to the nearest road;  QgsGraphAnalyzer.dijkstra from each station
        v
seconds from each station to every node
        |
        |  the smallest of the stations, by day (all) and by night (staffed 24 h)
        v
road_times layer: minutes and the nearest station at every node
        |
        v
check: the longest route in Lena rebuilt and its minutes counted again from the roads layer
```

El esquema se lee de arriba abajo. Arriba, la capa de carreteras. Tres clases de la biblioteca la convierten en un grafo: los nodos son los extremos y los quiebros de las carreteras; las aristas, los trozos de carretera entre ellos, y cada arista tiene un coste, los segundos de recorrido. Los parques se enganchan a la carretera más cercana, y desde cada parque el algoritmo de Dijkstra encuentra el tiempo más rápido hasta cada nodo. Para cada nodo tomamos el menor de los tiempos de todos los parques: de día, de todos los parques; de noche, solo de los de 24 horas. El resultado es la capa de tiempos. Abajo, la comprobación: reconstruimos la ruta más larga de Lena y volvemos a calcular sus minutos, directamente con la capa de carreteras.

Paso a paso:

1. **El grafo y Dijkstra con un ejemplo pequeño.** Cuatro nodos; la respuesta la calculamos a mano y después con el ordenador.
2. **Un grafo a partir de la capa de carreteras.** El sentido de circulación, la velocidad, el enganche del parque.
3. **El tiempo desde un parque.** Adónde se puede llegar y en cuánto.
4. **El más cercano de varios parques.** El día y la noche.
5. **El script de tiempos** y la comprobación de una ruta a mano.

La habilidad nueva de la lección es buscar el camino más corto en tiempo dentro de una red viaria. Es una idea nueva, así que empezamos con un ejemplo que se puede comprobar de cabeza.

La comprobación de la lección: en el grafo pequeño, las respuestas coinciden con el cálculo a mano; en la ruta más larga de Lena, los minutos del grafo y los minutos calculados con la capa de carreteras coinciden con unos pocos segundos de diferencia.

## Datos de partida

No hay datos nuevos.

| Capa o archivo | Dónde | Qué contiene |
|---|---|---|
| `roads` | `output/roads.gpkg` | 22 197 tramos de carretera de OpenStreetMap en la zona de 20 km, con los campos `highway`, `maxspeed`, `oneway`, `speed_kmh` y `minutes`; EPSG:25830 |
| `boundary` | `output/boundary.gpkg` | el límite de Lena, EPSG:25830 |
| `fire_stations.csv` | `linereach_lena/data` | 21 parques: servicio, horario, punto, fuente |

## Pieza 1. El grafo y Dijkstra con un ejemplo pequeño

**Qué es un grafo.** Imaginemos un mapa de carreteras al que se le ha quitado todo salvo los cruces y las carreteras entre ellos. Un cruce es un **nodo**. Un trozo de carretera entre dos nodos es una **arista**. Cada arista tiene un **coste**: lo que cuesta recorrerla. Para nosotros, el coste es el tiempo. Un esquema así se llama **grafo**.

Tomamos un grafo pequeño, de cuatro nodos, A, B, C y D:

```
        C ---------- 7 ---------- D
       / \                       /
      2   2                     4
     /     \                   /
    A --5-- B ----------------
```

El esquema se lee así. De A a B hay una carretera directa de 5 minutos. De A a C, 2 minutos, y de C a B, 2 minutos. De B a D, 4 minutos, y de C a D, 7 minutos. Todas las carreteras son de doble sentido.

¿Cuál es la forma más rápida de llegar desde A a cada nodo? De cabeza:

| Nodo | Caminos | El más rápido |
|---|---|---|
| A | nos quedamos donde estamos | 0 |
| C | A–C: 2 | 2 |
| B | A–B: 5; A–C–B: 2 + 2 = 4 | 4, por C |
| D | A–B–D: 5 + 4 = 9; A–C–B–D: 4 + 4 = 8; A–C–D: 2 + 7 = 9 | 8, por C y B |

Ya aquí se ven dos cosas. La carretera directa no siempre es la más rápida: a B se llega antes por C. Y el camino más rápido a D empieza por el camino más rápido a B: el mejor camino está hecho de los mejores trozos.

**El algoritmo de Dijkstra** hace esta búsqueda por orden y sin comprobar nada de más [1]. Avanza desde el nodo inicial como una onda. Al principio solo conoce el inicio: 0. Después mira todas las aristas que salen de los nodos cuyo tiempo ya se conoce definitivamente y elige el nodo más cercano. Ese nodo pasa a ser conocido, y la onda sigue avanzando. Los nodos se van conociendo por orden de tiempo: A (0), C (2), B (4), D (8). Para cada nodo, el algoritmo recuerda además la arista por la que llegó a él; así después se puede reconstruir el camino entero.

Construimos este grafo en QGIS. `QgsGraph` es un grafo vacío [2]. Los nodos se añaden con sus puntos (aquí las coordenadas son convencionales, para que haya un orden), y las aristas, por los números de los nodos: A es el 0; B, el 1; C, el 2; D, el 3.

```python
toy = QgsGraph()
```

```python
for x, y in [(0, 0), (2, 0), (1, 1), (3, 1)]:
    vertex = toy.addVertex(QgsPointXY(x, y))

```

Después de la línea del bucle pulsamos **Enter** otra vez, en la línea vacía: así sabe la consola que el bucle ha terminado. `addVertex` añade un nodo y devuelve su número. Ese número lo guardamos en el nombre `vertex`; si no, la consola lo imprimiría en cada vuelta del bucle.

```python
for start, end, minutes in [(0, 1, 5), (0, 2, 2), (2, 1, 2), (1, 3, 4), (2, 3, 7)]:
    edge = toy.addEdge(start, end, [minutes])
    edge = toy.addEdge(end, start, [minutes])

```

En el grafo de QGIS, una arista es de un solo sentido: de un nodo a otro. Una carretera de doble sentido se escribe con dos aristas, de ida y de vuelta. El coste de la arista va entre corchetes, como una lista: una arista puede tener varios costes, por ejemplo el tiempo y la longitud; nosotros tenemos uno.

```python
toy.vertexCount(), toy.edgeCount()
```

```
(4, 10)
```

Cuatro nodos y diez aristas: cinco carreteras, cada una en los dos sentidos.

```python
toy_tree, toy_cost = QgsGraphAnalyzer.dijkstra(toy, 0, 0)
```

`QgsGraphAnalyzer.dijkstra(grafo, nodo inicial, número del coste)` [2]. Empezamos en el nodo 0 (A), con el coste número 0, el único. La respuesta son dos tablas, con un número por nodo:

```python
toy_cost
```

```
[0.0, 4.0, 2.0, 8.0]
```

El tiempo hasta A, B, C y D: 0, 4, 2 y 8, como en nuestra tabla.

```python
toy_tree
```

```
[-1, 4, 2, 6]
```

La segunda tabla es el **árbol de caminos**: para cada nodo, el número de la arista por la que se llegó a él. El nodo inicial no tiene esa arista: −1. Los números de las aristas van en el orden en que se añadieron, desde 0. Por la arista se puede saber de qué nodo sale:

```python
toy.edge(toy_tree[3]).fromVertex(), toy.edge(toy_tree[1]).fromVertex()
```

```
(1, 2)
```

A D (nodo 3) se llegó desde B (nodo 1), y a B, desde C (nodo 2). Yendo así hacia atrás, sale el camino entero: D ← B ← C ← A. Es justo el camino de 8 minutos.

**En pocas palabras:** un grafo son nodos y aristas con coste; `dijkstra` da el tiempo desde el nodo inicial hasta cada nodo y el árbol de caminos, con el que el camino se reconstruye hacia atrás.

## Pieza 2. Un grafo a partir de la capa de carreteras

No hace falta construir el grafo de carreteras a mano, arista por arista: lo hacen tres clases de la biblioteca [2].

**El director**, `QgsVectorLayerDirector`, lee la capa de líneas y decide cómo se puede circular por cada línea. Para ello necesita el campo del sentido y tres valores: qué significa «en el sentido de la línea», «en contra» y «en los dos sentidos». En nuestro caso es el campo `oneway`, con los valores de OpenStreetMap: `yes`, solo en el sentido en que está dibujada la línea; `-1`, solo en contra; `no`, en los dos sentidos [3]. El último parámetro es qué hacer si el valor está vacío: `DirectionBoth`, en los dos sentidos. En OpenStreetMap, la etiqueta `oneway` se pone donde solo se puede circular en un sentido, así que una carretera sin ella suele ser de doble sentido. Las excepciones las anotamos al hacer la capa de carreteras: en una autopista o autovía (`highway=motorway`) y en una glorieta (`junction=roundabout`), el sentido único se sobrentiende, y la etiqueta `oneway` es opcional [3]. El director solo mira el campo `oneway`: no lee ni la clase de la carretera ni la etiqueta `junction`. Por eso, una autopista o una glorieta sin la etiqueta `oneway` cuenta en nuestro grafo como de doble sentido. Con ello, el tiempo solo puede salir menor: el grafo gana un camino permitido de más y no pierde ninguno. Para un límite inferior del tiempo, es un error hacia el lado seguro.

```python
roads = project.mapLayersByName("roads")[0]
```

```python
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no", QgsVectorLayerDirector.DirectionBoth)
```

`roads.fields().indexOf("oneway")` es el número del campo `oneway` en la capa: el director pide el número, no el nombre.

Un tramo de la capa tiene el valor `reversible`: el sentido se cambia según un horario. No es `yes`, ni `-1`, ni `no`; el director considera ese tramo de doble sentido, como uno vacío. Un tramo en toda la zona de 20 km no afecta de forma apreciable al resultado, y lo tenemos presente.

**La estrategia** dice qué se considera coste de una arista. `QgsNetworkSpeedStrategy` calcula el tiempo: divide la longitud de la arista entre la velocidad del campo [2]. Nuestra velocidad está en km/h, y la longitud, en metros. Para obtener segundos, pasamos la velocidad a metros por segundo: 1 km/h = 1000 m en 3600 segundos. Ese factor, `1000 / 3600`, es el tercer parámetro. El segundo, `0`, es la velocidad si el campo está vacío; en la capa de carreteras no hay velocidades vacías: el script de carreteras se habría detenido si alguna carretera no tuviera velocidad.

```python
director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))
```

**El constructor**, `QgsGraphBuilder`, monta el grafo. Necesita el sistema de coordenadas de la capa.

```python
builder = QgsGraphBuilder(roads.crs())
```

**El enganche del parque.** El parque no está en la carretera, sino junto a ella. Para que el algoritmo sepa desde dónde empezar, hay que enganchar el punto del parque al grafo. Lo hace el propio director al construir el grafo: engancha cada punto adicional al nodo más cercano o a la arista más cercana, y en ese sitio divide la arista en dos y pone un nodo nuevo [2]. Tomamos el parque de Mieres de la tabla de parques y pasamos su punto a metros:

```python
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
```

```python
stations = QgsVectorLayer(f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
```

```python
mieres = to_utm.transform(next(station for station in stations.getFeatures() if station["name"] == "Mieres").geometry().asPoint())
```

Ahora construimos el grafo. `makeGraph` recibe el constructor y la lista de puntos que hay que enganchar, y devuelve la lista de puntos enganchados:

```python
tied = director.makeGraph(builder, [mieres])
```

```python
graph = builder.graph()
```

```python
graph.vertexCount(), graph.edgeCount()
```

```
(294340, 579158)
```

294 340 nodos y 579 158 aristas. Hay muchos más nodos que tramos en la capa de carreteras: un nodo no está solo en cada cruce, sino también en cada quiebro de la línea. Las aristas son casi el doble que los nodos, porque un trozo de carretera de doble sentido son dos aristas.

```python
round(tied[0].distance(mieres), 1)
```

```
18.1
```

El punto del parque está enganchado a la carretera a 18,1 m del propio parque. Esos 18 metros de la puerta del parque a la carretera no entran en el cálculo: un par de segundos, que no contamos.

**Lo anotamos en los supuestos.** El grafo está construido y tiene en cuenta el sentido único. Pero los supuestos de la herramienta siguen diciendo que esas reglas todavía no están. Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/ASSUMPTIONS.md`, apartado `## A6. Travel time is a lower bound`, primera frase del primer párrafo. De ella salen las palabras `no one-way rules yet, `, con su coma y el espacio que la sigue.

Antes:

```markdown
Free roads, one speed per road class, no call handling or turnout time, no one-way rules yet, the building joined to the nearest road in a straight line.
```

Después:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined to the nearest road in a straight line.
```

Las demás frases del párrafo no se tocan. La línea de versión, bajo el título del archivo: el número sube en uno y la fecha es la de hoy; la nuestra pasa de `Version 0.5` a `Version 0.6`.

Guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y anotamos el cambio en el historial: el ciclo de trabajo de git en el terminal de VS Code. Primero, `git status` y `git diff`; después:

```
git add docs/ASSUMPTIONS.md
git commit -m "Assumption A6: one-way roads are followed"
git push
```

**En pocas palabras:** el director lee la capa y el sentido de circulación, la estrategia hace que el coste de cada arista sean segundos, y el constructor monta el grafo; los parques se enganchan a la carretera más cercana al construir el grafo.

## Pieza 3. El tiempo desde un parque

```python
tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied[0]), 0)
```

`graph.findVertex(punto)` es el número del nodo que está en ese punto: empezamos en el nodo de enganche del parque de Mieres. Los segundos hasta cada nodo están en `cost`. ¿Cuántos nodos son inalcanzables?

```python
len(cost), sum(1 for seconds in cost if seconds == float("inf"))
```

```
(294340, 5516)
```

`float("inf")` es el infinito: así marca `dijkstra` un nodo al que no lleva ninguna carretera desde el inicio. En la documentación este valor se llama DOUBLE_MAX, «el número más grande» [2]; en nuestro QGIS 4.4 es precisamente `inf`, y así los hemos contado. Son inalcanzables 5516 nodos de 294 340, el 1,9 %. Son trozos de carretera que no están unidos al resto de la red: por ejemplo, un camino privado cortado por el borde de la zona de 20 km, o una carretera que en OpenStreetMap no comparte ningún nodo con la vecina. Las casas junto a esas carreteras habrá que analizarlas aparte, cuando enganchemos a las carreteras las propias casas.

El tiempo desde Mieres hasta un nodo junto al centro de Lena. El centro de Lena es el centroide del límite; el nodo, el más cercano a él:

```python
lena = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
centre = lena.centroid().asPoint()
```

```python
node = min(range(graph.vertexCount()), key=lambda i: graph.vertex(i).point().distance(centre))
```

`range(graph.vertexCount())` son los números de todos los nodos; `min(…, key=…)` elige aquel cuyo punto está más cerca del centro. `graph.vertex(i).point()` es el punto del nodo `i`.

```python
round(graph.vertex(node).point().distance(centre)), round(cost[node] / 60, 1)
```

```
(263, 20.6)
```

El nodo más cercano está a 263 m del centro de Lena, y desde Mieres hasta él hay 20,6 minutos.

**En pocas palabras:** `dijkstra` desde el nodo del parque da los segundos hasta cada nodo; `inf` significa que hasta aquí no llega ninguna carretera.

## Pieza 4. El más cercano de varios parques

**El más cercano es el más rápido.** Para cada nodo no necesitamos Mieres, sino el parque desde el que se llega antes. La regla es sencilla: lanzamos `dijkstra` desde cada parque y, para cada nodo, tomamos el tiempo menor. Como en el ejemplo pequeño: si hubiera dos parques, en A y en D, el tiempo hasta C sería el menor de «2 desde A» y «6 desde D» (desde D se llega antes por B: 4 + 2), es decir, 2, y el parque más cercano para C sería el de A.

**El día y la noche.** De día trabajan todos los parques; de noche, solo los de 24 horas. Así que el tiempo de noche es la misma regla, pero el menor se toma solo entre los parques de 24 horas. No hace falta volver a lanzar `dijkstra`: los tiempos desde cada parque ya están calculados, solo cambia el grupo de parques entre los que elegimos.

Para Lena son tres parques del SEPA, y los tres tienen guardia las 24 horas (según la tabla de parques). Así que, de noche, la respuesta para Lena será la misma que de día. Aun así, el código calcula los dos: en otro municipio puede haber cerca un parque que de noche está cerrado, por ejemplo Caso o Somiedo.

Todo esto lo hace el script de tiempos: elige los parques con las reglas que comprobamos con la tabla de parques (servicio responsable, margen de 20 km), construye el grafo, engancha todos los parques elegidos, calcula el tiempo desde cada uno y guarda para cada nodo el tiempo menor de día y de noche y el nombre del parque.

## Al archivo del script

Creamos en la carpeta `linereach_lena/scripts` el archivo `08_02_travel_time.py` y escribimos:

```python
# Travel time from the nearest fire station to every node of the road graph, by day and by night,
# saved to output/roads.gpkg as the layer road_times.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers roads and boundary in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv).

from pathlib import Path

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateTransform, QgsFeature, QgsGeometry, QgsProject,
                       QgsVectorLayer)

# Take the data
service = "SEPA"                         # the fire service responsible for the municipality
margin_m = 20000                         # stations are taken up to this distance from the boundary
target_crs = "EPSG:25830"

project = QgsProject.instance()
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
output_file = Path(project.homePath()) / "output" / "roads.gpkg"
roads_found = project.mapLayersByName("roads")
boundaries = project.mapLayersByName("boundary")

# Check the input
if not roads_found or not boundaries:
    raise ValueError("the project needs the layers roads and boundary: run the roads and zones scripts first")
roads = roads_found[0]
boundary = boundaries[0]
for layer in [roads, boundary]:
    if layer.crs().authid() != target_crs:
        raise ValueError(f"{layer.name()} is in {layer.crs().authid()}, expected {target_crs}")
for name in ["speed_kmh", "oneway"]:
    if roads.fields().indexOf(name) == -1:
        raise ValueError(f"the layer roads has no field {name}: run the roads script again")
uri = f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326"
stations = QgsVectorLayer(uri, "fire_stations", "delimitedtext")
if not stations.isValid():
    raise ValueError(f"the table {stations_file.name} did not open as a layer")

# Select
municipality = next(boundary.getFeatures()).geometry()
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
chosen = {}                              # station name -> (point in metres, staffed 24 h?)
for station in stations.getFeatures():
    point = to_utm.transform(station.geometry().asPoint())
    if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
        chosen[station["name"]] = (point, station["hours"] == "24 h")
if not chosen:
    raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
night_names = [name for name in chosen if chosen[name][1]]
print(f"stations by day: {list(chosen)}")
print(f"stations by night: {night_names}")

# Calculate
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                  QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))   # cost: seconds
builder = QgsGraphBuilder(roads.crs())
names = list(chosen)
tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
graph = builder.graph()
print(f"graph: {graph.vertexCount()} nodes, {graph.edgeCount()} edges")

seconds = {}                             # station name -> seconds to every node
for name, tied in zip(names, tied_points):
    print(f"  {name}: tied to the road {tied.distance(chosen[name][0]):.1f} m from the station")
    tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
    seconds[name] = cost


def nearest(node: int, station_names: list[str]) -> tuple[float, str | None]:
    """Minutes from the nearest of these stations to the node, and its name; inf if no road leads there."""
    best = min((seconds[name][node], name) for name in station_names)
    if best[0] == float("inf"):
        return float("inf"), None
    return best[0] / 60, best[1]


road_times = QgsVectorLayer(f"Point?crs={target_crs}&field=minutes_day:double&field=station_day:string"
                            "&field=minutes_night:double&field=station_night:string", "road_times", "memory")
features = []
unreachable = 0
for node in range(graph.vertexCount()):
    minutes_day, station_day = nearest(node, names)
    if station_day is None:
        unreachable += 1
        continue
    minutes_night, station_night = nearest(node, night_names) if night_names else (float("inf"), None)
    feature = QgsFeature(road_times.fields())
    feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
    feature.setAttributes([minutes_day, station_day,
                           minutes_night if station_night else None, station_night])
    features.append(feature)
road_times.dataProvider().addFeatures(features)

# Check the result
if road_times.featureCount() + unreachable != graph.vertexCount():
    raise ValueError("some nodes were lost")
inside = [f for f in road_times.getFeatures() if municipality.contains(f.geometry())]
print(f"road_times: {road_times.featureCount()} nodes reached, {unreachable} nodes no road leads to")
print(f"nodes inside the municipality: {len(inside)}, "
      f"longest time by day {max(f['minutes_day'] for f in inside):.1f} min")

# Save
processing.run("native:package", {
    "LAYERS": [road_times],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {road_times.name()}")

if project.mapLayersByName("road_times"):
    print("the project already has the layer road_times: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=road_times", "road_times", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer road_times did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: road_times, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Guardamos. La mayor parte nos resulta conocida: la elección de los parques sigue las mismas reglas que comprobamos en la consola con la tabla de parques, y el grafo, las mismas tres clases de la pieza 2 de esta lección. Repasamos lo nuevo:

| Línea | Qué hace |
|---|---|
| `service = "SEPA"`, `margin_m = 20000` | los ajustes del script: el servicio responsable y el margen; para otro municipio se cambian aquí, no en el código de más abajo |
| `chosen[station["name"]] = (point, station["hours"] == "24 h")` | para cada parque elegido, el punto en metros y `True` si tiene guardia las 24 horas |
| `night_names = [name for name in chosen if chosen[name][1]]` | los parques con guardia de noche |
| `director.makeGraph(builder, [chosen[name][0] for name in names])` | el grafo se construye una sola vez, y en el mismo paso se le enganchan todos los parques elegidos |
| `for name, tied in zip(names, tied_points):` | `zip` recorre dos listas a la vez: el nombre del parque y su punto enganchado, en el mismo orden en que dimos los puntos al director |
| `seconds[name] = cost` | los segundos desde este parque hasta cada nodo |
| `def nearest(node, station_names)` | para un nodo: el menor tiempo entre estos parques y el nombre del parque; `inf` y `None` si hasta aquí no llega ninguna carretera |
| `min((seconds[name][node], name) for name in station_names)` | `min` sobre parejas «tiempo, nombre» compara primero el tiempo; así, junto con el tiempo menor, llega también el nombre del parque |
| `QgsVectorLayer(f"Point?crs=…&field=minutes_day:double&field=station_day:string…", "road_times", "memory")` | una capa de puntos nueva en memoria: después de `?`, el sistema de coordenadas y los campos, con el nombre y el tipo separados por dos puntos (`double`, número decimal; `string`, texto) |
| `QgsFeature(road_times.fields())`, `setGeometry`, `setAttributes` | un objeto nuevo con los campos de la capa de tiempos: el punto del nodo y cuatro valores en el orden de los campos |
| `if station_day is None: … continue` | los nodos inalcanzables no van a la capa; solo se cuentan |
| `minutes_night if station_night else None` | si de noche no llega ningún parque, el campo queda vacío, no con infinito |
| `road_times.featureCount() + unreachable != graph.vertexCount()` | cada nodo está en la capa o en el recuento de inalcanzables: no se pierde ninguno |

## Lo ejecutamos

Abrimos el script en el editor de la consola de Python y pulsamos **Run Script**. Construir el grafo y hacer tres búsquedas en casi trescientos mil nodos lleva un tiempo apreciable.

```
stations by day: ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
stations by night: ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 294341 nodes, 579160 edges
  Mieres: tied to the road 18.1 m from the station
  Proaza: tied to the road 22.0 m from the station
  San Martín del Rey Aurelio: tied to the road 19.8 m from the station
road_times: 288825 nodes reached, 5516 nodes no road leads to
nodes inside the municipality: 36413, longest time by day 42.9 min
saved: roads.gpkg, layer road_times
added to the project: road_times, 288825 features, EPSG:25830
```

De día y de noche, los mismos tres parques. El grafo tiene un nodo y dos aristas más que cuando enganchamos solo Mieres. Un punto que cae sobre una arista la divide: eso da un nodo nuevo y dos aristas nuevas, porque un trozo de carretera de doble sentido son dos aristas. Los puntos nuevos son dos, y solo se ha añadido un nodo; así que uno de ellos dividió una arista, y el otro cayó justo sobre un nodo que ya existía, y el grafo no creció por él. Los tres parques están enganchados a las carreteras a 18–22 m de los propios parques. A 288 825 nodos lleva alguna carretera; a 5516, no. Dentro de Lena hay 36 413 nodos, y el camino más largo hasta un nodo de Lena es de 42,9 minutos.

¿Cuál es el parque más cercano para los nodos de Lena? El script ha dejado en la consola la lista `inside`, los nodos dentro del municipio:

```python
{feature["station_day"] for feature in inside}
```

```
{'Mieres'}
```

Para cada uno de los 36 413 nodos de Lena, el parque más cercano es Mieres. Proaza y San Martín del Rey Aurelio, aunque están a menos de 20 km, siempre quedan más lejos por carretera de los nodos de Lena. El tiempo típico es el centro de la lista ordenada, la **mediana**:

```python
round(sorted(feature["minutes_day"] for feature in inside)[len(inside) // 2], 1)
```

```
17.2
```

La mitad de los nodos de Lena están a menos de 17,2 minutos de Mieres, y la otra mitad, a más. `len(inside) // 2` es la parte entera de dividir entre dos: el número del elemento central. Y la noche:

```python
sum(1 for feature in inside if feature["minutes_night"] != feature["minutes_day"])
```

```
0
```

Ningún nodo de Lena es distinto de noche que de día, como esperábamos.

```{figure} ../images/ch08-02-road-times.png
:alt: Mapa de QGIS: la capa `road_times` sobre `boundary`, a la escala de toda Lena, y la ruta de comprobación `route_check` (después de la comprobación de abajo) encima. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa de QGIS: la capa `road_times` sobre `boundary`, a la escala de toda Lena, y la ruta de comprobación `route_check` (después de la comprobación de abajo) encima. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Comprobamos el resultado por una segunda vía

El tiempo del grafo es el resultado de una biblioteca que no hemos escrito nosotros. Comprobamos una ruta por nuestra cuenta: tomamos el nodo de Lena con el tiempo más largo, reconstruimos el camino hasta él con el árbol de caminos, como en el ejemplo pequeño, y volvemos a calcular los minutos de ese camino directamente con la capa de carreteras.

```python
far = max((feature for feature in project.mapLayersByName("road_times")[0].getFeatures() if lena.contains(feature.geometry())), key=lambda feature: feature["minutes_day"])
```

```python
round(far["minutes_day"], 1), far["station_day"]
```

```
(42.9, 'Mieres')
```

El nodo más lejano de Lena está a 42,9 minutos de Mieres. El script guardó los tiempos, pero no los árboles de caminos. Volvemos a lanzar `dijkstra` desde Mieres en el grafo del script: el grafo, los puntos enganchados y la lista de parques se han quedado en la consola con los nombres `graph`, `tied_points` y `names`.

```python
tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied_points[names.index(far["station_day"])]), 0)
```

`names.index("Mieres")` es el número de Mieres en la lista de parques; con ese mismo número está su punto enganchado.

```python
end = graph.findVertex(far.geometry().asPoint())
```

```python
round(cost[end] / 60, 2)
```

```
42.9
```

El mismo tiempo, 42,90 minutos. Ahora, el camino hacia atrás por el árbol, del final al parque:

```python
route_edges = []
```

```python
node = end
```

```python
while tree[node] != -1:
    route_edges.append(graph.edge(tree[node]))
    node = route_edges[-1].fromVertex()

```

Después de la última línea pulsamos de nuevo **Enter** en la línea vacía. `while` es «mientras»: el bucle se repite mientras la condición se cumpla. Mientras el nodo tenga una arista de entrada (que no sea −1), metemos esa arista en la lista y pasamos al nodo del que viene. En el nodo del parque no hay arista de entrada, y el bucle termina.

```python
len(route_edges)
```

```
1106
```

Un camino de 1106 aristas. Montamos con él una línea: el punto de inicio y luego el final de cada arista, en orden del parque al nodo; por eso le damos la vuelta a la lista de aristas (`reversed`):

```python
points = [graph.vertex(node).point()] + [graph.vertex(edge.toVertex()).point() for edge in reversed(route_edges)]
```

```python
route = QgsGeometry.fromPolylineXY(points)
```

`QgsGeometry.fromPolylineXY(puntos)` es una línea que pasa por esos puntos por orden.

```python
round(route.length() / 1000, 2), round(route.length() / 1000 / (cost[end] / 3600), 1)
```

```
(38.14, 53.3)
```

38,14 km en 42,9 minutos: de media, 53,3 km/h. Una parte del camino va por carretera principal a 80–90, y otra, por carreteras de pueblo y pistas. Es verosímil.

**Los minutos, a mano.** Recorremos la capa de carreteras y, para cada carretera que atraviesa la ruta, tomamos el trozo común: la longitud del trozo dividida entre la velocidad de esa carretera, pasada a minutos.

```python
by_hand = 0
```

```python
shared_km = 0
```

```python
for road in roads.getFeatures():
    if road.geometry().boundingBox().intersects(route.boundingBox()):
        shared = road.geometry().intersection(route).length() / 1000
        shared_km += shared
        by_hand += shared / road["speed_kmh"] * 60

```

`boundingBox()` es el rectángulo que envuelve una geometría. Comparar rectángulos es rápido, así que primero descartamos las carreteras cuyo rectángulo no toca el de la ruta, y solo para las demás calculamos `intersection`, la parte común de la carretera y la ruta. Si una carretera solo cruza la ruta de lado a lado, la parte común es un punto, de longitud 0.

```python
round(shared_km, 2), round(by_hand, 2)
```

```
(38.12, 42.85)
```

A mano, 42,85 minutos; en el grafo, 42,90. La diferencia es de 0,05 minutos, tres segundos. ¿De dónde sale? El grafo y nosotros medimos la longitud de forma distinta, y hay dos causas.

La primera. Los trozos comunes de las carreteras y la ruta han dado 38,12 km, y la propia ruta, 38,14 km: `intersection` no encuentra la parte común de dos líneas al metro en todos los sitios, y en todo el camino pierde unos veinte metros. Veinte metros son desde un segundo en una carretera principal, donde contamos 80–90 km/h, hasta tres segundos y medio en una vía de acceso de la clase `service`, donde contamos 20 km/h. En eso se queda corto el cálculo a mano.

La segunda causa tira en sentido contrario. El constructor del grafo no mide cada arista en el plano del mapa, sino sobre el elipsoide: `QgsGraphBuilder` tiene para ello el parámetro `ellipsoidID`, que por defecto vale `"WGS84"` [5]. En cambio, `length()` e `intersection` calculan en el plano UTM, que en Lena está un poco estirado: cuando medimos la longitud de las líneas de la BTN, salieron 221,85 km en el plano y 221,79 km sobre el elipsoide, una diferencia del 0,03 %. Para nuestra ruta de 38 km son unos diez metros, y para 43 minutos, menos de un segundo. Lo comprobamos: preguntamos al constructor con qué elipsoide ha medido y cuántos metros más larga es la ruta en el plano que según su medida. El script ha dejado el constructor en la consola con el nombre `builder`; su herramienta de medida, `distanceArea()`, es el `QgsDistanceArea` que ya conocemos:

```python
builder.distanceArea().ellipsoid(), round(route.length() - builder.distanceArea().measureLength(route), 1)
```

```
('WGS84', 8.6)
```

Lo primero de la respuesta es el elipsoide; lo segundo, los metros: eso es lo que la ruta mide de más en el plano que sobre el elipsoide. El grafo ha calculado el tiempo con la longitud menor, así que su tiempo es un poco menor de lo que saldría con la longitud en el plano.

Las dos causas están en la forma de medir la longitud, y las dos dan segundos. La regla «longitud / velocidad» la han aplicado igual el grafo y el cálculo a mano, y el resultado ha coincidido con tres segundos de diferencia en 43 minutos.

Mostramos la ruta en el mapa con una capa temporal:

```python
route_layer = QgsVectorLayer("LineString?crs=EPSG:25830", "route_check", "memory")
```

```python
route_feature = QgsFeature()
```

```python
route_feature.setGeometry(route)
```

```python
route_layer.dataProvider().addFeatures([route_feature])[0]
```

```
True
```

`addFeatures` devuelve una pareja: si ha tenido éxito y los objetos añadidos; `[0]` es solo «si ha tenido éxito».

```python
project.addMapLayer(route_layer).name()
```

```
'route_check'
```

En el mapa se ve cómo la ruta sale de Mieres y va por el valle hacia el sur, atravesando Lena. La capa es temporal: al cerrar el proyecto desaparecerá, y es normal.

## Dato curioso

El algoritmo que hoy ha encontrado casi trescientos mil caminos se inventó sin papel ni lápiz. En una entrevista de 2001, Edsger Dijkstra contó que se le ocurrió en unos veinte minutos: una mañana estaba de compras en Amsterdam con su prometida, se cansaron y se sentaron a tomar un café en la terraza de una cafetería [4]. El problema se lo planteó así: cuál es el camino más corto para ir de Rotterdam a Groningen. El algoritmo se ideó en 1956 y se publicó en 1959: un artículo de tres páginas en el primer volumen de la revista Numerische Mathematik [1].

## Secretos del programador

**Primero, un ejemplo comprobable.** Antes de confiarle al algoritmo trescientos mil nodos, le dimos cuatro y comparamos con la respuesta calculada de cabeza. Si la respuesta no hubiera coincidido, buscar el error en cuatro nodos habría sido fácil.

**Una biblioteca ajena también se comprueba.** El grafo y Dijkstra no los hemos escrito nosotros. Por eso reconstruimos una ruta y la calculamos de nuevo con la capa de carreteras. Que coincida con tres segundos de diferencia es motivo para confiar en lo demás.

**El infinito no es un error, sino una respuesta.** `inf` dice honestamente: aquí no hay carretera. Un nodo así no va a la capa con un tiempo inventado, sino que se cuenta aparte.

**Calcular una vez, elegir muchas.** El tiempo de noche no exige búsquedas nuevas: los tiempos desde cada parque ya están, solo cambia el grupo de parques.

## Términos nuevos

| Término | Qué significa |
|---|---|
| grafo, nodo, arista, coste | un esquema de las carreteras: los puntos, los trozos de carretera entre ellos y lo que cuesta recorrer cada trozo |
| algoritmo de Dijkstra | la búsqueda del camino más barato desde un nodo hasta todos: como una onda, los nodos se van conociendo por orden de tiempo |
| árbol de caminos | para cada nodo, la arista por la que se llegó a él; con él, el camino se reconstruye hacia atrás |
| `QgsGraph`, `addVertex`, `addEdge` | el grafo de QGIS: añadir un nodo, añadir una arista de un solo sentido con sus costes |
| `QgsGraphAnalyzer.dijkstra(grafo, nodo, número del coste)` | el tiempo hasta cada nodo y el árbol de caminos |
| `QgsVectorLayerDirector` | el director: lee la capa de líneas y las reglas del sentido de circulación |
| `QgsNetworkSpeedStrategy(campo de velocidad, velocidad por defecto, factor)` | la estrategia: el coste de una arista es el tiempo, longitud / velocidad |
| `QgsGraphBuilder` | el constructor del grafo |
| enganche de un punto, `makeGraph(constructor, puntos)` | el punto se une al nodo o a la arista más cercana del grafo |
| `float("inf")` | el infinito: así se marca un nodo inalcanzable |
| `zip(lista, lista)` | recorrer dos listas a la vez, por parejas |
| `while condición:` | un bucle que se repite mientras la condición se cumpla |
| mediana | el centro de una lista ordenada: la mitad de los valores son menores, y la otra mitad, mayores |
| `QgsGeometry.fromPolylineXY(puntos)` | una línea que pasa por los puntos por orden |
| `boundingBox()` | el rectángulo que envuelve una geometría |

## Si algo falla

**`ValueError: the layer roads has no field oneway`**: la capa de carreteras se hizo con una versión antigua del script de carreteras, sin la etiqueta de sentido único. Quitamos la capa `roads` del proyecto, movemos `output/roads.gpkg` a la carpeta `archive` y volvemos a ejecutar el script de carreteras.

**Todos los tiempos son `inf`, o casi todos los nodos son inalcanzables**: el parque se ha enganchado a un trozo de carretera que no está unido a la red, o en el campo de la velocidad hay ceros. Miramos a qué carretera está enganchado el punto del parque (`tied`) y comprobamos el campo `speed_kmh` de la capa de carreteras.

**`NameError: name 'graph' is not defined`** en la comprobación de la ruta: el script de tiempos no se ha ejecutado en esta sesión de QGIS, o QGIS se ha reiniciado después. La comprobación usa el grafo que el script dejó en la consola: volvemos a ejecutar el script.

**El script tarda mucho.** Es normal: un grafo de casi trescientos mil nodos y tres búsquedas. Si QGIS parece colgado, esperamos: en el log de la consola las líneas irán apareciendo a medida que avance.

## Sus datos

**Su propio grafo pequeño.** Dibuje en un papel cinco o seis nodos con sus costes, calcule de cabeza el camino más rápido hasta cada uno, y después construya ese grafo en la consola y compare con `dijkstra`.

**Otro servicio u otro margen.** Cambie en el script `service` y `margin_m`, por ejemplo con un margen de 30 km, y compare el tiempo más largo dentro del municipio. Si ha cambiado, el margen de 20 km no bastaba.

**La noche.** Si tiene cerca un parque con guardia solo de día, calcule en cuántos nodos el tiempo de noche es mayor que el de día, y en cuánto.

## Tres preguntas para pensar

1. ¿Por qué el grafo de carreteras tiene casi el doble de aristas que de nodos?

:::{dropdown} Respuesta
Un trozo de carretera de doble sentido son dos aristas, de ida y de vuelta; una arista del grafo de QGIS lleva en un solo sentido.
:::

2. ¿Qué significa un tiempo `inf` en un nodo, y por qué esos nodos no van a la capa de tiempos?

:::{dropdown} Respuesta
Que desde el parque inicial no lleva a ese nodo ninguna carretera. Anotar ahí un número sería inventárselo; esos nodos se cuentan aparte y se analizan cuando se enganchan las casas a las carreteras.
:::

3. ¿Por qué para el tiempo de noche no hace falta volver a lanzar `dijkstra`?

:::{dropdown} Respuesta
El tiempo desde cada parque hasta cada nodo ya está calculado. De noche solo cambia el grupo de parques entre los que elegimos el tiempo menor.
:::

## Tres ejercicios

1. ¿Cuántos nodos de las carreteras de Lena están a más de 30 minutos del parque más cercano?

:::{dropdown} Respuesta
En la consola, después del script: `sum(1 for feature in inside if feature["minutes_day"] > 30)` → `2538` de 36 413, alrededor del 7 %.
:::

2. ¿A qué velocidad va el camión por una pista de tierra `track` con una señal `maxspeed` de 20, y cuántos minutos le llevarán 3 km? Primero según la regla, después con las funciones del núcleo.

:::{dropdown} Respuesta
El límite de la clase `track` es 30 km/h, y la señal es más estricta: 20 km/h. 3 km / 20 km/h × 60 = 9 minutos. En la consola: `core.road_speed("track", "20", speeds)` → `20.0`; `core.segment_minutes(3.0, 20.0)` → `9.0` (el núcleo se carga desde la carpeta de la herramienta: `tool_folder = Path(project.homePath()).parent / "linereach"`, `sys.path.append(str(tool_folder))`, `import linereach_core as core`, `speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")`).
:::

3. ¿En qué intervalo de distancia quedará un edificio a 25,0 m justos de una línea?

:::{dropdown} Respuesta
El límite inferior pertenece al intervalo: 25,0 m es el comienzo del tercero. `core.band_for_distance(25.0, core.read_bands(tool_folder / "config" / "distance_bands.csv"))` → `3`.
:::

## Notas y fuentes

1. Dijkstra E. W. A note on two problems in connexion with graphs. Numerische Mathematik, 1959, vol. 1, pp. 269–271. <https://doi.org/10.1007/BF01386390>
2. PyQGIS Developer Cookbook, Network analysis library: `QgsVectorLayerDirector`, estrategias (`QgsNetworkSpeedStrategy`: campo de velocidad, velocidad por defecto, factor de conversión), `QgsGraphBuilder`, enganche de puntos en `makeGraph`, `QgsGraphAnalyzer.dijkstra` (árbol de caminos, −1 sin arista de entrada, DOUBLE_MAX para los inalcanzables). <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/network_analysis.html>
3. OpenStreetMap Wiki, Key:oneway: valores `yes`, `-1`, `no`, `reversible`; apartado «Implied oneway restriction»: `junction=roundabout` y `highway=motorway` implican `oneway=yes`, y en ellas la etiqueta es opcional; consultado el 27.12.2026. <https://wiki.openstreetmap.org/wiki/Key:oneway>
4. Frana P. L., Misa T. J. An interview with Edsger W. Dijkstra. Communications of the ACM, 2010, vol. 53, no. 8, pp. 41–47. <https://doi.org/10.1145/1787234.1787249>
5. QGIS, código fuente de la biblioteca de análisis de redes, rama `release-4_4`, archivo `src/analysis/network/qgsgraphbuilderinterface.h`: el parámetro `ellipsoidID`, el elipsoide con el que se miden las aristas, vale por defecto `"WGS84"`; consultado el 27.12.2026. <https://github.com/qgis/QGIS/blob/release-4_4/src/analysis/network/qgsgraphbuilderinterface.h>
6. Las respuestas las obtuvimos el 26.12.2026: la consola y el script, en QGIS 4.4.0 (macOS). Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
