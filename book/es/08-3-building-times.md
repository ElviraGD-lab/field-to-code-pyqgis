---
title: "De la carretera a la casa, y la comprobación del tiempo"
---

## Dónde lo dejamos

El grafo de carreteras está construido: 294 341 nodos alrededor de Lena, cada uno con el tiempo desde el parque de bomberos más cercano, de día y de noche. Para los nodos de Lena, el parque más cercano es Mieres; la mediana de los tiempos es de 17,2 minutos, y el nodo más lejano está a 42,9 minutos. Reconstruimos una ruta y la recalculamos a mano con la capa de carreteras: coincidió con tres segundos de diferencia.

Pero LineReach no pregunta por los nodos de las carreteras, sino por las casas. Hoy cada edificio residencial recibe su tiempo, comprobamos si basta el margen de 20 km y cotejamos nuestro tiempo con un servicio de rutas independiente.

Los archivos de la lección. Hay cinco nombres nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena/scripts/08_03_building_times.py` | **script de tiempos de los edificios** | script nuevo: de los archivos al tiempo de cada edificio, con un margen que se fija en una sola línea |
| capa `buildings_time_20km` en `output/buildings.gpkg` | **capa de tiempos de los edificios** | los edificios residenciales de Lena con el tiempo de día y de noche, el parque más cercano y el punto en la carretera |
| capa `buildings_time_30km` | **capa con margen de 30 km** | lo mismo con un margen de 30 km, para comprobar el margen |
| openrouteservice | **servicio de rutas** | un servicio abierto de HeiGIT que calcula rutas con OpenStreetMap; para nosotros, una comprobación independiente |
| `output/travel_time_check.csv` | **tabla de comprobación de tiempos** | 30 parejas «parque, edificio»: nuestro tiempo, el tiempo del servicio de rutas y su cociente |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. Después de esta lección, al primer resultado de la herramienta solo le falta la clase de urgencia: cada edificio residencial de Lena tiene su distancia a la línea, su intervalo y su número de viviendas, y 4174 edificios de 4183 tienen su tiempo de llegada. Y la comprobación «Travel time» de las reglas de comprobación de la herramienta queda hecha y no falla: nuestro tiempo se compara con un servicio de rutas independiente en 30 parejas aleatorias.

El código de la lección pertenece a la capa QGIS. La regla de la velocidad sigue llegando del núcleo, y el tamaño de la muestra, la semilla del azar y el umbral de la comprobación, del archivo de comprobaciones `config/checks.csv`.

En la carpeta de la herramienta `linereach` cambian hoy cuatro archivos: el archivo de comprobaciones `config/checks.csv`, las reglas de comprobación `CHECKS.md`, el registro de datos `docs/DATA.md` y los supuestos `docs/ASSUMPTIONS.md`.

## Preparación

No hace falta reiniciar QGIS. Abrimos el proyecto `linereach_lena.qgz` y la consola de Python.

```python
project = QgsProject.instance()
```

Hacen falta tres capas: el límite `boundary`, los edificios residenciales con intervalos `buildings_bands` y las parroquias `parishes`:

```python
[name for name in ["boundary", "buildings_bands", "parishes"] if not project.mapLayersByName(name)]
```

```
[]
```

Lista vacía: están todas. Si falta alguna capa, la añadimos desde el archivo donde la guardó su script:

```python
for name, file_name in [("boundary", "boundary.gpkg"), ("buildings_bands", "buildings.gpkg"), ("parishes", "parishes.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

Después de la última línea del bucle pulsamos **Enter** otra vez, en la línea vacía.

El script de la lección toma la regla de la velocidad del núcleo. Para que Python encuentre el núcleo, la carpeta de la herramienta tiene que estar en la lista de sitios donde busca los módulos. La añadimos igual que antes del script de carreteras; si en esta sesión de QGIS ya está añadida, repetirlo no estorba:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

Para la comprobación del tiempo hace falta la clave del servicio de rutas: una cadena larga que el servicio da después de registrarse gratis; una cuenta y una clave gratuita por persona [9]. La clave es una contraseña personal del servicio. La guardamos en un archivo aparte, `linereach_lena/data/ors_api_key.txt`, en la carpeta de trabajo; nunca va al repositorio.

Conseguimos la clave y creamos el archivo:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | navegador | abrir account.heigit.org y, en la página de acceso, pulsar **Go sign up now** | el formulario **Sign Up** |
| 2 | formulario **Sign Up** | escribir el nombre, los apellidos, el correo y una contraseña, y elegir en la lista **Pick your use cases** para qué se quiere el servicio; leer las condiciones del servicio [3] y marcar que se aceptan; pasar la verificación **I’m not a robot** y pulsar **Register**. Si el servicio pide confirmar la dirección de correo, hacerlo con el mensaje que envía | la cuenta está creada |
| 3 | página de la cuenta (Account Dashboard) | entrar en la cuenta, si el servicio no lo ha hecho solo. La clave aparece incompleta, con asteriscos en medio: copiarla con el botón de copiar que hay junto a ella, sin seleccionar la cadena con asteriscos [9] | la clave completa, en el portapapeles |
| 4 | VS Code, menú **File** | **Open Folder…** → carpeta de trabajo `linereach_lena` → **Open**; en el Explorer, clic derecho en la carpeta `data` → **New File…**, escribir el nombre `ors_api_key.txt`, **Enter** | en la carpeta `data` ha aparecido el archivo `ors_api_key.txt`, y a la derecha se ha abierto su pestaña vacía |
| 5 | pestaña `ors_api_key.txt` | pegar la clave (**Cmd+V** en macOS, **Ctrl+V** en Windows y Linux) y guardar (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) | el archivo tiene una sola línea, sin espacios ni comillas; en la pestaña no queda el punto blanco de los cambios sin guardar |

Comprobamos desde la consola de QGIS que el archivo está en su sitio:

```python
(Path(project.homePath()) / "data" / "ors_api_key.txt").exists()
```

```
True
```

Si sale `False`, el archivo no está en la carpeta `data` de la carpeta de trabajo o tiene otro nombre. Lo buscamos en el Explorer, lo arrastramos a `data` y comprobamos el nombre.

Lo último: en el archivo de comprobaciones de la herramienta, `linereach/config/checks.csv`, añadimos la línea de la **semilla** para la comprobación del tiempo. Abrimos el archivo en VS Code, añadimos la línea al final y guardamos:

```
travel_time,seed,20261226,number,our choice: the date on which the pairs are drawn; recorded and published before the draw
```

Para qué, lo veremos en la pieza de la comprobación.

## Qué queremos saber

Cuántos minutos tarda el camión de bomberos desde el parque más cercano hasta cada edificio residencial de Lena; si hay casas a las que no llega ninguna carretera; si basta el margen de 20 km; y si nuestro tiempo se equivoca en un orden de magnitud respecto a un servicio de rutas independiente.

La idea de la lección:

```
files: boundary, buildings, roads extract, fire stations, road speeds
        |
        |  zone = boundary + margin_m;  roads and stations inside the zone;  graph;  Dijkstra from each station
        v
time from the nearest station to every node of the graph
        |
        |  each building joined in a straight line to its nearest node  (spatial index)
        v
buildings_time_20km: minutes by day and by night for every building, or "no road reaches it"
        |                                        |
        |  margin_m = 30000: same times?         |  30 random pairs, openrouteservice
        v                                        v
     the margin is enough               ratio of our time to theirs
```

El esquema se lee de arriba abajo. Arriba, los archivos con los que el script lo monta todo por sí solo: la zona alrededor del municipio, las carreteras y los parques que hay en ella, el grafo y el tiempo desde el parque más cercano hasta cada nodo. Después, cada edificio se une en línea recta al nodo más cercano del grafo y recibe su tiempo. Si a ese nodo no llega ninguna carretera desde los parques, el edificio entra en la lista «la carretera no llega». Abajo, dos comprobaciones. A la izquierda, el mismo cálculo con un margen de 30 km: si no cambia ningún tiempo, el margen de 20 km basta. A la derecha, enviamos 30 parejas aleatorias «parque, edificio» al servicio de rutas y comparamos su tiempo con el nuestro.

Paso a paso:

1. **La casa y la carretera.** Cada edificio, al nodo más cercano del grafo, con un índice espacial.
2. **El script de tiempos de los edificios.** Todo el camino de los archivos a la capa, con el margen en una sola línea.
3. **Las casas sin carretera.** Cuáles son y por qué.
4. **¿Basta el margen?** El mismo cálculo con un margen de 30 km.
5. **La comprobación con el servicio de rutas.** La regla, escrita antes del sorteo; la solicitud al servicio desde Python.

La habilidad nueva de la lección es hacer una solicitud a un servicio de internet directamente desde Python y una comprobación honesta con una regla escrita de antemano. Todo lo demás está montado con lo que ya sabemos hacer.

La comprobación de la lección: los 4183 edificios tienen un tiempo o la anotación «la carretera no llega»; con un margen de 30 km no cambia ningún tiempo; ningún cociente entre nuestro tiempo y el del servicio se sale del intervalo de 1/10 a 10.

## Datos de partida

| Datos | De dónde | Qué tomamos |
|---|---|---|
| Edificios residenciales con intervalos | la capa `buildings_bands` de `output/buildings.gpkg`, del catastro [1] | 4183 edificios: `localId`, `numberOfDwellings`, `band` |
| Carreteras | el extracto de OpenStreetMap para Asturias, Geofabrik, datos hasta el 13.12.2026 [2] | las líneas con la etiqueta `highway` |
| Parques | la tabla de parques `data/fire_stations.csv` | servicio, horario, punto |
| Tiempo del servicio de rutas | openrouteservice, HeiGIT, perfil `driving-hgv`, solicitudes del 26.12.2026 [3, 4] | el tiempo por carretera de 30 parejas |

Los datos al empezar el cálculo:

| Capa o archivo | Dónde | Qué contiene |
|---|---|---|
| `boundary` | `output/boundary.gpkg` | el límite de Lena, EPSG:25830 |
| `buildings_bands` | `output/buildings.gpkg` | 4183 edificios residenciales con la distancia a la línea y el intervalo, EPSG:25830 |
| `parishes` | `output/parishes.gpkg` | las 24 parroquias de Lena, con el campo del nombre `topo_ofi` |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | el extracto de OpenStreetMap |
| `fire_stations.csv` | `linereach_lena/data` | 21 parques |
| `road_speeds.csv`, `checks.csv` | `linereach/config` | las velocidades por clase de carretera; el tamaño de la muestra, la semilla y el umbral de las comprobaciones |

## Pieza 1. La casa y la carretera

Una casa no está en la carretera. Para darle un tiempo, hay que unirla a la red viaria. Unimos cada edificio en línea recta con el **nodo más cercano** del grafo, el extremo o el quiebro de carretera más próximo, y tomamos el tiempo de ese nodo. El trayecto en línea recta de la casa al nodo no entra en el tiempo: es otra razón por la que nuestro tiempo es un límite inferior, como está escrito en los supuestos de la herramienta [5].

El punto del edificio es el mismo que pusimos para el mapa de intervalos: el punto en la superficie del contorno, `native:pointonsurface`, que siempre cae dentro del edificio.

¿Cómo encontrar el nodo más cercano entre casi trescientos mil? Recorrer todos los nodos para cada uno de los 4183 edificios lleva mucho tiempo. Para eso ya tenemos una herramienta: el **índice espacial** `QgsSpatialIndex`, que reparte los objetos por celdas y responde a la pregunta «quién está más cerca de este punto» sin recorrerlos todos. Lo construimos para las líneas cuando buscábamos la línea más cercana a cada edificio. Ahora construimos uno igual para los nodos del grafo: hacemos con los nodos una capa de puntos en memoria, cada punto con un campo `node` con el número del nodo, y un índice sobre esa capa.

Se podría enganchar la casa no a un nodo, sino al punto más cercano de la carretera más cercana, como el director del grafo engancha los parques. Pero para eso el director inserta cada punto en el grafo: busca su tramo, lo divide y añade un nodo nuevo. Para tres parques no se nota; para cuatro mil edificios, lleva mucho tiempo, mientras que el índice espacial se construye una sola vez y responde al instante. Además, la ganancia es pequeña: los nodos de las carreteras están muy juntos, en cada extremo y en cada quiebro, así que el nodo más cercano casi siempre está junto al punto más cercano de la carretera. Cuánto de junto, lo calculará el propio script: la distancia del edificio a su nodo la anotará en el campo `access_m` e imprimirá la mediana. Si son unos pocos metros, la diferencia de tiempo son segundos, y el nodo basta.

**En pocas palabras:** cada edificio se une en línea recta con el nodo más cercano del grafo, encontrado con el índice espacial, y recibe el tiempo de ese nodo.

## Pieza 2. El script de tiempos de los edificios

Hasta ahora teníamos dos scripts: el script de carreteras (las carreteras del extracto) y el script de tiempos (el tiempo en cada nodo del grafo). Para comprobar el margen hay que repetir todo el cálculo con otra zona: 30 km en lugar de 20. Si la zona se fija en una línea y el script monta él solo las carreteras, los parques y el grafo a partir de los archivos, repetir el cálculo es cambiar un número. Así organizamos el script de tiempos de los edificios: todos los pasos que ya hemos hecho por separado, en un solo archivo, y el margen, en el ajuste `margin_m`.

Creamos en la carpeta `linereach_lena/scripts` el archivo `08_03_building_times.py` y escribimos:

```python
# Travel time from the nearest fire station to every residential building, by day and by night,
# for a zone of roads and stations margin_m around the municipality,
# saved to output/buildings.gpkg as the layer buildings_time_<margin in km>km.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers boundary and buildings_bands in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv);
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateTransform, QgsFeature, QgsGeometry, QgsProject, QgsSpatialIndex,
                       QgsVectorLayer)

import linereach_core as core

# Take the data
service = "SEPA"                         # the fire service responsible for the municipality
margin_m = 20000                         # roads and stations are taken up to this distance from the boundary
target_crs = "EPSG:25830"

project = QgsProject.instance()
home = Path(project.homePath())
osm_file = home / "data" / "asturias-latest.osm.pbf"
stations_file = home / "data" / "fire_stations.csv"
speeds_file = home.parent / "linereach" / "config" / "road_speeds.csv"
output_file = home / "output" / "buildings.gpkg"
output_name = f"buildings_time_{margin_m // 1000}km"
speeds = core.read_speeds(speeds_file)

# Check the input
layers = {}
for name in ["boundary", "buildings_bands", "parishes"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
boundary, buildings, parishes = layers["boundary"], layers["buildings_bands"], layers["parishes"]
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
stations = QgsVectorLayer(f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326",
                          "fire_stations", "delimitedtext")
if not stations.isValid():
    raise ValueError(f"the table {stations_file.name} did not open as a layer")

# Select: the zone, its roads with speeds, its stations
zone = processing.run("native:buffer", {
    "INPUT": boundary,
    "DISTANCE": margin_m,
    "SEGMENTS": 5,
    "OUTPUT": "memory:",
})["OUTPUT"]
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
classes = ", ".join(f"'{road_class}'" for road_class in speeds)   # 'motorway', 'motorway_link', ...
roads = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": f'"highway" IN ({classes})',
    "OUTPUT": "memory:",
})["OUTPUT"]
roads = processing.run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
roads = processing.run("native:clip", {"INPUT": roads, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
for name, tag in [("maxspeed", "maxspeed"), ("oneway", "oneway")]:
    roads = processing.run("native:fieldcalculator", {
        "INPUT": roads,
        "FIELD_NAME": name,
        "FIELD_TYPE": 2,                 # 2: text
        "FIELD_LENGTH": 20,
        "FORMULA": f"""hstore_to_map("other_tags")['{tag}']""",
        "OUTPUT": "memory:",
    })["OUTPUT"]
roads = processing.run("native:fieldcalculator", {
    "INPUT": roads,
    "FIELD_NAME": "speed_kmh",
    "FIELD_TYPE": 0,                     # 0: decimal number
    "FIELD_LENGTH": 6,
    "FIELD_PRECISION": 1,
    "FORMULA": "NULL",                   # filled below by the rule of the core
    "OUTPUT": "memory:",
})["OUTPUT"]
speed_position = roads.fields().indexOf("speed_kmh")
roads.dataProvider().changeAttributeValues(
    {road.id(): {speed_position: core.road_speed(road["highway"], road["maxspeed"], speeds)} for road in roads.getFeatures()})

municipality = next(boundary.getFeatures()).geometry()
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
chosen = {}                              # station name -> (point in metres, staffed 24 h?)
for station in stations.getFeatures():
    point = to_utm.transform(station.geometry().asPoint())
    if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
        chosen[station["name"]] = (point, station["hours"] == "24 h")
if not chosen:
    raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
names = list(chosen)
night_names = [name for name in names if chosen[name][1]]
print(f"zone {margin_m / 1000:.0f} km: {roads.featureCount()} road segments; stations by day {names}, by night {night_names}")

# Calculate: the graph, the time from each station to every node
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                  QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
director.addStrategy(QgsNetworkSpeedStrategy(speed_position, 0, 1000 / 3600))   # cost: seconds
builder = QgsGraphBuilder(roads.crs())
tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
graph = builder.graph()
seconds = {}                             # station name -> seconds to every node
for name, tied in zip(names, tied_points):
    tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
    seconds[name] = cost
print(f"graph: {graph.vertexCount()} nodes, {graph.edgeCount()} edges")


def nearest_station(node: int, station_names: list[str]) -> tuple[float | None, str | None]:
    """Minutes from the nearest of these stations to the node, and its name; (None, None) if no road leads there."""
    if not station_names:
        return None, None
    best = min((seconds[name][node], name) for name in station_names)
    if best[0] == float("inf"):
        return None, None
    return best[0] / 60, best[1]


# Calculate: every building joined to the nearest node of the graph in a straight line
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    feature = QgsFeature(nodes.fields())
    feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
    feature.setAttributes([node])
    node_features.append(feature)
nodes.dataProvider().addFeatures(node_features)
node_index = QgsSpatialIndex(nodes.getFeatures())

points = processing.run("native:pointonsurface", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
results = {}                             # localId -> (minutes day, station day, minutes night, station night, access m, road x, road y)
for building in points.getFeatures():
    point = building.geometry().asPoint()
    nearest_node = nodes.getFeature(node_index.nearestNeighbor(point, 1)[0])
    node = nearest_node["node"]
    road_point = nearest_node.geometry().asPoint()
    minutes_day, station_day = nearest_station(node, names)
    minutes_night, station_night = nearest_station(node, night_names)
    results[building["localId"]] = (minutes_day, station_day, minutes_night, station_night,
                                    point.distance(road_point), road_point.x(), road_point.y())

new_fields = [("minutes_day", 0, 8, 2), ("station_day", 2, 40, 0), ("minutes_night", 0, 8, 2), ("station_night", 2, 40, 0),
              ("access_m", 0, 8, 1), ("road_x", 0, 12, 2), ("road_y", 0, 12, 2)]   # name, type, length, precision
layer = buildings
for name, field_type, length, precision in new_fields:
    layer = processing.run("native:fieldcalculator", {
        "INPUT": layer,
        "FIELD_NAME": name,
        "FIELD_TYPE": field_type,         # 0: decimal number, 2: text
        "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision,
        "FORMULA": "NULL",                # empty for now, filled from results below
        "OUTPUT": "memory:",
    })["OUTPUT"]
buildings_time = layer
buildings_time.setName(output_name)
positions = [buildings_time.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in buildings_time.getFeatures():
    changes[feature.id()] = dict(zip(positions, results[feature["localId"]]))
buildings_time.dataProvider().changeAttributeValues(changes)

# Check the result
if len(results) != buildings.featureCount():
    raise ValueError(f"{len(results)} results for {buildings.featureCount()} buildings")
reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is not None]
not_reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is None]
minutes = sorted(f["minutes_day"] for f in reached)
print(f"{output_name}: {buildings_time.featureCount()} buildings, {len(reached)} with a travel time, {len(not_reached)} that no road from a station reaches")
print(f"by day: median {minutes[len(minutes) // 2]:.1f} min, longest {minutes[-1]:.1f} min; "
      f"stations {sorted({f['station_day'] for f in reached})}")
print(f"buildings whose night time differs from the day time: {sum(1 for f in reached if f['minutes_night'] != f['minutes_day'])}")
print(f"distance from the building to its node: median {sorted(f['access_m'] for f in buildings_time.getFeatures())[buildings_time.featureCount() // 2]:.1f} m")
for f in not_reached:                    # listed one by one, never dropped
    parish = [p["topo_ofi"] for p in parishes.getFeatures() if p.geometry().contains(f.geometry().pointOnSurface())]
    print(f"  not reached: parish {parish[0] if parish else 'none'}, band {f['band']}, "
          f"{f['numberOfDwellings']} dwellings, {f['access_m']:.0f} m from its node")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_time],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {output_name}")

if project.mapLayersByName(output_name):
    print(f"the project already has the layer {output_name}: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername={output_name}", output_name, "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer {output_name} did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: {output_name}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Guardamos. El script es largo, pero casi todo nos resulta conocido: son pasos que ya hemos hecho:

| Parte del script | De qué la conocemos |
|---|---|
| la zona: `native:buffer` del límite a `margin_m` | así construimos las zonas de 1 km y de 20 km alrededor de Lena |
| las carreteras: selección por clases, paso a EPSG:25830, recorte por la zona, etiquetas `maxspeed` y `oneway`, velocidad según la regla del núcleo | el script de carreteras, ahora dentro de este script; las dos etiquetas se sacan con un solo bucle |
| los parques: el servicio y el margen | la tabla de parques y el script de tiempos |
| el grafo, el enganche de los parques, `dijkstra` desde cada parque, `nearest_station` | el script de tiempos |
| los campos nuevos, `changeAttributeValues`, `native:package` | el script de distancias a las líneas |

Lo nuevo es poco:

| Línea | Qué hace |
|---|---|
| `output_name = f"buildings_time_{margin_m // 1000}km"` | el nombre de la capa depende del margen: `buildings_time_20km`, `buildings_time_30km`; `//` es la división entera |
| `nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", ...)` | una capa de puntos en memoria con el campo `node`: un número entero, el número del nodo del grafo |
| `node_index = QgsSpatialIndex(nodes.getFeatures())` | un índice espacial sobre los nodos |
| `node_index.nearestNeighbor(point, 1)[0]` | el número del objeto de la capa de nodos más cercano al punto del edificio |
| `nodes.getFeature(...)["node"]` | con ese objeto, el número del nodo del grafo |
| `point.distance(road_point)` | la distancia en línea recta del punto del edificio a su nodo, el campo `access_m` |
| `road_point.x(), road_point.y()` | las coordenadas del nodo: el punto de la carretera donde el edificio se une a la red; harán falta para la comprobación |
| `dict(zip(positions, results[...]))` | un diccionario «número de campo → valor»: `zip` reparte los siete valores del edificio entre los siete números de campo |
| `nearest_station(node, night_names)` con la lista vacía | si de noche no hay en la zona parques de 24 horas, el tiempo de noche queda vacío |
| `for f in not_reached:` … `print(f"  not reached: ...")` | las casas sin carretera no se descartan, sino que se imprimen una a una: parroquia, intervalo, viviendas, distancia al nodo |
| `p.geometry().contains(f.geometry().pointOnSurface())` | la parroquia dentro de la cual está el punto del edificio |

Lo que no hay en la salida: ni `localId` ni coordenadas de los edificios. Los números y los puntos se quedan en la capa, en nuestro ordenador; lo que se imprime y todo lo que se publica son solo resultados agregados.

Lo ejecutamos (**Run Script**):

```
zone 20 km: 22197 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 294341 nodes, 579160 edges
buildings_time_20km: 4183 buildings, 4174 with a travel time, 9 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 11.0 m
  not reached: parish POLA, LA, band 5, 1 dwellings, 11 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 8 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 18 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 21 m from its node
  not reached: parish POLA, LA, band 5, 2 dwellings, 43 m from its node
  not reached: parish POLA, LA, band 5, 5 dwellings, 34 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 21 m from its node
  not reached: parish POLA, LA, band 5, 8 dwellings, 18 m from its node
  not reached: parish POLA, LA, band 5, 12 dwellings, 20 m from its node
saved: buildings.gpkg, layer buildings_time_20km
added to the project: buildings_time_20km, 4183 features, EPSG:25830
```

El script ha montado por sí solo los mismos 22 197 tramos de carretera y el mismo grafo que el script de carreteras y el script de tiempos: es también la comprobación de que los pasos se han trasladado bien. De los 4183 edificios residenciales, 4174 tienen tiempo. La mediana es de 12,1 minutos, y el más largo, de 27,6 minutos; el parque más cercano para todos es Mieres. La noche no se diferencia del día. La mediana de la distancia de un edificio a su nodo es de 11 m: incluso por una calle residencial a 30 km/h, eso es alrededor de un segundo de trayecto, así que el enganche al nodo apenas cambia el tiempo. Y 9 edificios a los que la carretera no llega desde los parques: todos en la parroquia de La Pola, todos en el quinto intervalo, a más de 100 m de las líneas.

```{figure} ../images/ch08-03-buildings-time.png
:alt: Mapa de QGIS: la capa `buildings_time_20km` sobre el límite `boundary`, a la escala de toda Lena; en el panel Layers se ve la capa `buildings_time_20km`. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa de QGIS: la capa `buildings_time_20km` sobre el límite `boundary`, a la escala de toda Lena; en el panel Layers se ve la capa `buildings_time_20km`. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

**En pocas palabras:** el script de tiempos de los edificios monta por sí solo la zona, las carreteras, los parques y el grafo, y da a cada edificio el tiempo de su nodo más cercano; las casas sin carretera se imprimen una a una.

## Pieza 3. Las casas sin carretera

Nueve edificios en La Pola, la villa principal de Lena, ¿y no llega a ellos ninguna carretera? En una villa con carreteras por todas partes, es sospechoso. Miramos a qué están enganchados. El script ha dejado en la consola la capa de tiempos de los edificios, `buildings_time`, y la capa de carreteras de la zona, `roads`:

```python
not_reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is None]
```

```python
sum(f["numberOfDwellings"] for f in not_reached)
```

```
32
```

En los nueve edificios hay 32 viviendas. ¿A cuántos nodos están enganchados?

```python
len({(f["road_x"], f["road_y"]) for f in not_reached})
```

```
2
```

Un conjunto de parejas de coordenadas de los nodos: los nueve edificios están enganchados a solo dos nodos. ¿Qué carretera tiene el primero de ellos?

```python
[(road["highway"], round(road.geometry().length(), 1)) for road in roads.getFeatures() if road.geometry().distance(QgsGeometry.fromPointXY(QgsPointXY(not_reached[0]["road_x"], not_reached[0]["road_y"]))) < 0.5]
```

```
[('residential', 8.7)]
```

Un trocito de calle residencial de 8,7 m. El segundo nodo será, casi seguro, su otro extremo; lo comprobamos enseguida. ¿Por qué no hay camino desde los parques hasta él? Miramos qué líneas de OpenStreetMap pasan por nuestros dos nodos, de todas las clases, no solo de las que han entrado en el grafo. Para ello hacemos con los dos nodos una capa de puntos en memoria, como hicimos la capa de nodos:

```python
ends = QgsVectorLayer(f"Point?crs={target_crs}", "ends", "memory")
```

```python
for x, y in {(f["road_x"], f["road_y"]) for f in not_reached}:
    end = QgsFeature()
    end.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
    added = ends.dataProvider().addFeature(end)

```

Después de la última línea del bucle pulsamos **Enter** otra vez, en la línea vacía. `addFeature` añade un objeto; responde `True`, y para que la consola no lo imprima en cada paso, guardamos la respuesta en `added`.

```python
ends.featureCount()
```

```
2
```

Alrededor de cada nodo, un círculo de 1 m, y del extracto `osm` (el script lo ha dejado en la consola: todas las líneas de Asturias, de todas las clases) seleccionamos las líneas que intersecan esos círculos. La selección por localización es `native:extractbylocation`, con `PREDICATE` 0, «interseca»; los sistemas de coordenadas de la capa en grados y de los círculos en metros los ajusta QGIS por sí solo:

```python
around = processing.run("native:buffer", {"INPUT": ends, "DISTANCE": 1, "SEGMENTS": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
touching = processing.run("native:extractbylocation", {"INPUT": osm, "PREDICATE": [0], "INTERSECT": around, "OUTPUT": "memory:"})["OUTPUT"]
```

La selección recorre todo el extracto: unos segundos.

```python
sorted((line["highway"], line["osm_id"]) for line in touching.getFeatures())
```

```
[('pedestrian', '95851636'), ('pedestrian', '95851644'), ('residential', '436447816')]
```

Tres líneas: el propio trocito de calle residencial y dos calles peatonales, `highway=pedestrian` [6]. La calle residencial aparece una sola vez en la lista: así que el segundo nodo está en el mismo trocito que el primero. El número `osm_id` es el número de la línea en OpenStreetMap; con él, cualquiera de ellas se puede abrir en openstreetmap.org. Y en nuestro archivo de velocidades no está la clase `pedestrian`, así que las calles peatonales no están en el grafo, y el trocito que queda entre ellas se ha quedado como una isla. Los nueve edificios están junto a esa zona peatonal, y el nodo más cercano a ellos está en la isla.

Qué significa esto. No es un error del código: el código ha hecho exactamente lo que manda el archivo de velocidades. Es una consecuencia de nuestra elección de clases de carretera. En la realidad, un camión de bomberos, en una emergencia, puede entrar en una calle peatonal si es lo bastante ancha, o puede que no. Decidir si se añaden las calles peatonales con su velocidad es cambiar los ajustes de la herramienta, y una decisión así se anota con fecha antes del cálculo de todos los municipios. De momento, el resultado es honesto: 9 edificios y 32 viviendas en la lista «la carretera no llega desde los parques», en lugar de descartarlos o darles un tiempo inventado.

**En pocas palabras:** las 9 casas sin carretera están junto a la zona peatonal de La Pola: el trozo de calle más cercano a ellas solo se une a la red por calles peatonales, que no están en el archivo de velocidades.

## Pieza 4. ¿Basta el margen?

Los parques y las carreteras los tomamos a 20 km como mucho del límite. ¿Y si a alguna casa se llega antes desde un parque que está a más de 20 km, o por una carretera que sale de la zona? La regla de la herramienta, escrita en el supuesto A6: recalcular con un margen de 30 km; si cambia aunque sea un tiempo, el margen no bastaba [5].

En el script de tiempos de los edificios, el margen es una línea. La cambiamos:

```python
margin_m = 30000                         # roads and stations are taken up to this distance from the boundary
```

Guardamos y ejecutamos (**Run Script**):

```
zone 30 km: 36075 road segments; stations by day ['Caso', 'Grado', 'La Morgal (Llanera)', 'Mieres', 'Proaza', 'San Martín del Rey Aurelio', 'Somiedo'], by night ['Grado', 'La Morgal (Llanera)', 'Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 478960 nodes, 944327 edges
buildings_time_30km: 4183 buildings, 4174 with a travel time, 9 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 11.0 m
```

Después vienen las mismas nueve líneas `not reached` que con el margen de 20 km, y las líneas sobre el guardado de la capa `buildings_time_30km`.

Con un margen de 30 km, el cálculo tiene 36 075 tramos de carretera y siete parques de día: a los tres anteriores se suman Caso, Grado, La Morgal y Somiedo. De noche, cinco: Caso y Somiedo están cerrados de noche. Pero los resultados son los mismos. Comparamos cada edificio:

```python
day_20 = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_20km")[0].getFeatures()}
```

```python
day_30 = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_30km")[0].getFeatures()}
```

```python
sum(1 for local_id in day_20 if day_20[local_id] != day_30[local_id])
```

```
0
```

En ninguno de los 4183 edificios ha cambiado el tiempo. El margen de 20 km basta para Lena. Volvemos a poner en el script `margin_m = 20000` y guardamos: a partir de aquí trabajamos con el margen de 20 km.

**En pocas palabras:** el margen se fija en una línea; con 30 km no ha cambiado ningún tiempo, así que 20 km bastan.

## Pieza 5. La comprobación con el servicio de rutas

**Qué comprobamos y para qué.** Nuestro tiempo es el resultado de nuestras reglas: la clase de carretera, la velocidad, el grafo. La regla de la comprobación «Travel time» de las reglas de comprobación de la herramienta: comparar nuestro tiempo con un servicio de rutas independiente, openrouteservice, en 30 parejas aleatorias «parque, edificio»; fallo si en alguna pareja un tiempo es más de 10 veces el otro, es decir, un orden de magnitud [5]. El servicio también trabaja con las carreteras de OpenStreetMap, así que comprueba nuestro grafo, nuestro algoritmo y nuestras velocidades, pero no las propias carreteras; así lo dicen las reglas, y así se dice en todos los sitios donde se muestra el resultado.

**La regla, antes del sorteo.** ¿Qué 30 parejas tomar? Si las elegimos nosotros, podemos elegir sin querer las que nos convienen. Por eso las parejas las elige el azar: un **generador de números aleatorios** con una **semilla** dada. La semilla es el número con el que empieza el generador; con la misma semilla, da siempre la misma secuencia, y cualquiera puede repetir el sorteo. Por eso, cómo sacar exactamente las parejas, qué enviar al servicio y qué considerar fallo lo escribimos en las reglas de comprobación y lo publicamos antes del sorteo y antes de la primera solicitud al servicio. La semilla ya está en el archivo de comprobaciones: la línea `travel_time,seed,20261226` la añadimos en la preparación.

**Qué enviamos.** Las condiciones del servicio prohíben transmitir datos personales [3]. Una casa es la vivienda de alguien, así que no enviamos ni el edificio, ni su número, ni sus coordenadas. Cada solicitud lleva dos puntos: el parque y el nodo de carretera al que está enganchado el edificio, justo el punto hasta el que calculamos el tiempo. La respuesta del servicio, según sus condiciones, tiene licencia CC BY-SA 4.0, con la atribución «© openrouteservice by HeiGIT | Data from OpenStreetMap» [3]. El perfil es `driving-hgv`, vehículo pesado: el vehículo principal de los bomberos, una autobomba con cisterna, es un camión. Así está escrito en el supuesto A7 de la herramienta, y las velocidades del archivo de velocidades son los límites para camiones [5]. El plan gratuito permite 2000 solicitudes de ruta al día y 40 por minuto [4]; nosotros enviamos una solicitud cada dos segundos.

**Escribimos la regla y la publicamos.** En el archivo de las reglas de comprobación `CHECKS.md` de la carpeta de la herramienta, al final del apartado `## Changes to these rules`, añadimos esta entrada:

```
- **26 December 2026.** Travel time: how the pairs are drawn and compared, fixed and published before the draw and before any request to openrouteservice. Population: the residential buildings of the municipality whose travel time the tool computed (buildings that no road reaches are listed separately and are not drawn). Each building is joined to the nearest road in a straight line (`docs/ASSUMPTIONS.md`, A6); its travel time is the time by road from the nearest station of the responsible service, by day, to that point on the road. The identifiers (`localId`) of the population are sorted, and 30 are drawn with `random.Random(seed).sample` in Python 3.12 (the Python of QGIS 4.4), seed 20261226 (`config/checks.csv`). For each pair one request is sent to openrouteservice Directions V2, profile `driving-hgv` (a fire engine is a lorry, assumption A7), from the point of the station to the point on the road where the building is joined; no building coordinate or identifier is sent (data register, D8). The ratio of the tool's time to the time of openrouteservice is computed for each pair. Failure, as fixed on 16 December 2026: any ratio above 10 or below 1/10. The ratios are reported as a distribution (minimum, median, maximum) together with the pairs on which openrouteservice returns no route. The first draw is made on Lena, the exploratory municipality, and its result is reported as exploratory. Limit, as stated on 4 December 2026: openrouteservice also uses OpenStreetMap roads, so the check tests the graph, the algorithm and the speeds, not the road data.
```

Repasamos lo que hemos escrito. Sacamos las parejas de los edificios residenciales que tienen tiempo; los edificios sin carretera van en una lista aparte y no entran en el sorteo. Ordenamos los edificios por su referencia catastral y sacamos 30 con `random.Random(semilla).sample`, con la semilla 20261226. Para cada pareja, una solicitud al servicio de rutas, perfil `driving-hgv`, desde el punto del parque hasta el punto de la carretera donde se une el edificio; no enviamos ni coordenadas ni números de los edificios. Para cada pareja calculamos el cociente entre nuestro tiempo y el del servicio. Fallo: cualquier cociente mayor que 10 o menor que 1/10, como quedó escrito el 16 de diciembre. Los cocientes los mostramos como una distribución (el menor, la mediana y el mayor) y nombramos las parejas para las que el servicio no ha dado ruta. El primer sorteo se hace en Lena, el municipio exploratorio, y su resultado se llama así: exploratorio. Y el límite de la comprobación: el servicio también trabaja con las carreteras de OpenStreetMap, así que comprueba el grafo, el algoritmo y las velocidades, pero no las propias carreteras.

Las dos fechas de la entrada, el 16 y el 4 de diciembre, remiten a entradas anteriores de las reglas de comprobación de LineReach [5]. El 16 de diciembre se fijaron los tamaños de las muestras y los umbrales: en nuestro caso, las líneas `travel_time,pairs` y `travel_time,max_ratio` del archivo de comprobaciones. Y el 4 de diciembre la comprobación del tiempo con una fórmula se sustituyó por la comparación con un servicio de rutas, y entonces se nombró el límite de esta comprobación; en nuestro `CHECKS.md` está en una frase aparte, debajo de la tabla de reglas.

**Anotamos el servicio en el registro de datos.** La entrada remite también a `data register, D8`. Prometimos anotar las condiciones del servicio en el registro de datos cuando llegáramos al tiempo de viaje, y hay que anotarlas antes de la primera solicitud. Abrimos `docs/DATA.md` y añadimos tres líneas. El servicio lleva el número D8, como en el registro de LineReach: allí D6 es, como en el nuestro, la tabla de parques, y D7 está ocupado por el censo del INE, al que todavía no hemos llegado.

En la tabla «Sources», después de la fila D6:

```
| D8 | openrouteservice, HeiGIT | travel times for the check "Travel time" | public API with a personal key | terms of use and request limits to be read and recorded before the first request |
```

En el apartado «Attribution»:

```
- D8: as the terms of service ask: `© openrouteservice by HeiGIT | Data from OpenStreetMap`, linked to [openstreetmap.org/copyright](https://openstreetmap.org/copyright); the travel times received are licensed under CC BY-SA 4.0
```

En el apartado «Conditions», las propias condiciones [3, 4]; en lugar de `2026-12-26` ponemos el día en que las hemos leído nosotros:

```
- **D8.** HeiGIT terms of service and plans, read on 2026-12-26 (account.heigit.org, "Terms of Service" and "Plans"). Free Standard plan: Directions V2 at most 2,000 requests a day and 40 a minute; requests are sent at most one every 2 seconds. The terms forbid transmitting personal data: no building, no building identifier and no building coordinate is sent. Each request carries two points only: the fire station and the point on the road where the building is joined to the road network, which is also the end point of the travel time computed by the tool. Results from openrouteservice are licensed under CC BY-SA 4.0; the travel times received are kept with that licence and attribution. HeiGIT advises against openrouteservice as the primary or sole source for emergency routing; it is used here only as an independent check of the tool, never as its input.
```

En la columna de la licencia de la primera línea no hay una licencia, sino un compromiso: leer y anotar las condiciones antes de la primera solicitud. La línea de «Conditions» lo cumple. La línea de versión, bajo el título del archivo: el número sube en uno y la fecha es la de hoy; la nuestra pasa de `Version 0.8` a `Version 0.9`.

Guardamos los tres archivos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y los publicamos antes del sorteo, con órdenes que ya conocemos:

```
git add config/checks.csv CHECKS.md docs/DATA.md
git commit -m "Travel time check: how the 30 pairs are drawn and compared, fixed before the draw; openrouteservice terms (D8)"
git push
```

La fecha del commit en GitHub es la prueba de que la semilla y la regla existían antes del sorteo. Solo después sacamos las parejas.

Leemos los ajustes de la comprobación del archivo de comprobaciones. El archivo es una tabla CSV, y la leemos con el conocido `csv.DictReader`:

```python
import csv, json, random, ssl, time, urllib.request
```

```python
import certifi
```

`json`, `random`, `ssl`, `time` y `urllib.request` vienen con el propio Python; `certifi`, con el Python de QGIS. Qué hace cada uno lo veremos donde haga falta.

```python
checks_file = Path(project.homePath()).parent / "linereach" / "config" / "checks.csv"
```

```python
settings = {(row["check"], row["parameter"]): row["value"] for row in csv.DictReader(open(checks_file, encoding="utf-8"))}
```

Un diccionario cuya clave es la pareja «comprobación, parámetro», y cuyo valor es el texto de la columna `value`.

```python
pairs, seed, max_ratio = int(settings[("travel_time", "pairs")]), int(settings[("travel_time", "seed")]), float(settings[("travel_time", "max_ratio")])
```

```python
pairs, seed, max_ratio
```

```
(30, 20261226, 10.0)
```

30 parejas, semilla 20261226, umbral: un factor de 10.

**El sorteo.**

```python
buildings_time = project.mapLayersByName("buildings_time_20km")[0]
```

```python
reached = {f["localId"]: f for f in buildings_time.getFeatures() if f["minutes_day"] is not None}
```

```python
drawn = random.Random(seed).sample(sorted(reached), pairs)
```

`random.Random(seed)` es el generador con nuestra semilla; `.sample(lista, 30)`, 30 elementos distintos de la lista elegidos al azar. La lista de números la ordenamos para que el sorteo no dependa del orden en que la capa devuelve los edificios.

```python
len(reached), len(drawn)
```

```
(4174, 30)
```

Hemos sacado las parejas de 4174 edificios con tiempo; los 9 sin carretera no entran en el sorteo, como dice la regla.

**Los puntos de la solicitud.** El servicio espera la longitud y la latitud en grados. Los puntos de los parques salen de la tabla de parques; los nodos de los edificios están en EPSG:25830, y los pasamos a grados:

```python
stations = QgsVectorLayer(f"{(Path(project.homePath()) / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
station_points = {s["name"]: s.geometry().asPoint() for s in stations.getFeatures()}
```

```python
to_degrees = QgsCoordinateTransform(buildings_time.crs(), stations.crs(), project)
```

**La solicitud al servicio.** Antes pedíamos datos a un servicio web montando una dirección con parámetros, y QGIS abría por sí solo la respuesta como una capa. El servicio de rutas funciona de otra manera: se le envía una **solicitud POST**, una especie de carta que lleva una dirección, unos encabezados y un cuerpo. El cuerpo son los puntos de la ruta en formato **JSON**, una forma de escribir en texto diccionarios y listas, casi igual que en Python. En el encabezado `Authorization` va nuestra clave. La respuesta del servicio también es JSON.

```python
key = (Path(project.homePath()) / "data" / "ors_api_key.txt").read_text(encoding="utf-8").strip()
```

La clave la leemos del archivo y no la imprimimos en ningún sitio. `strip()` quita el salto de línea del final.

```python
url = "https://api.heigit.org/openrouteservice/v2/directions/driving-hgv"
```

La dirección del servicio de rutas para el perfil `driving-hgv`. La dirección anterior, api.openrouteservice.org, el servicio ya no la atiende [7].

```python
context = ssl.create_default_context(cafile=certifi.where())
```

La conexión con el servicio es segura (`https`). Para que Python se fíe de que al otro lado está el servicio auténtico, necesita una lista de autoridades de certificación de confianza. Esa lista la da `certifi`: `certifi.where()` es la ruta del archivo que la contiene. `ssl.create_default_context` monta los ajustes de la conexión segura, y el parámetro `cafile=` le dice que tome la lista de ese archivo. Sin esta línea, el Python de QGIS en macOS puede negarse a conectar.

Ahora, la función de una solicitud. La pegamos entera y, después de la última línea, pulsamos **Enter** otra vez, en la línea vacía:

```python
def ors_minutes(start, end):
    """Minutes by road from start to end (points in degrees) according to openrouteservice, profile driving-hgv."""
    body = json.dumps({"coordinates": [[start.x(), start.y()], [end.x(), end.y()]]}).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={"Authorization": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, context=context, timeout=60) as response:
            answer = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            message = json.loads(error.read().decode("utf-8"))["error"]["message"]
        except (ValueError, KeyError, TypeError):
            message = error.reason       # no message in the usual place: the short name of the error
        print(f"  openrouteservice: HTTP {error.code}, {message}")
        return None
    return answer["routes"][0]["summary"]["duration"] / 60

```

| Línea | Qué hace |
|---|---|
| `json.dumps({...})` | diccionario de Python → texto JSON: `{"coordinates": [[longitud, latitud], [longitud, latitud]]}` |
| `.encode("utf-8")` | texto → bytes: por la red viajan bytes |
| `urllib.request.Request(url, data=body, headers={...})` | la solicitud: dirección, cuerpo y encabezados; si lleva cuerpo, es POST |
| `"Content-Type": "application/json"` | el encabezado «el cuerpo es JSON» |
| `urllib.request.urlopen(request, context=context, timeout=60)` | enviar y recibir la respuesta; esperar como mucho 60 segundos |
| `json.loads(response.read().decode("utf-8"))` | los bytes de la respuesta → texto → diccionario de Python |
| `try:` … `except urllib.error.HTTPError as error:` | si el servicio ha respondido con un error (por ejemplo, «no hay ruta»), no detenerse, sino imprimir su mensaje y devolver `None` |
| `json.loads(error.read().decode("utf-8"))["error"]["message"]` | la respuesta de error también es JSON: el texto del mensaje está en las claves `error` y `message` |
| `except (ValueError, KeyError, TypeError):` … `message = error.reason` | si la respuesta tiene otra forma (no es JSON, o el mensaje no está ahí), tomamos el nombre corto del error que manda el servidor, por ejemplo `Forbidden` |
| `error.code` | el número del error, por ejemplo 404 |
| `answer["routes"][0]["summary"]["duration"]` | en la respuesta: la primera ruta, su resumen, la duración en segundos |

`try` / `except` es «inténtalo; y si ocurre tal error, haz esto otro». Sin él, la primera pareja sin ruta detendría toda la comprobación, y las demás parejas se quedarían sin respuesta. Dentro del bloque que atiende el error hay otro `try`, más pequeño. Entre los paréntesis de su `except` se nombran tres clases de error a la vez, y cualquiera de ellas significa lo mismo: el mensaje no está en el sitio de siempre.

**Treinta solicitudes.**

```python
rows = []
```

```python
for number, local_id in enumerate(drawn, start=1):
    building = reached[local_id]
    road_point = to_degrees.transform(QgsPointXY(building["road_x"], building["road_y"]))
    ors = ors_minutes(station_points[building["station_day"]], road_point)
    rows.append({"pair": number, "localId": local_id, "station": building["station_day"], "tool_min": round(building["minutes_day"], 2),
                 "ors_min": round(ors, 2) if ors else None, "ratio": round(building["minutes_day"] / ors, 3) if ors else None})
    time.sleep(2)

```

```
  openrouteservice: HTTP 404, Could not find routable point within a radius of 350.0 meters of specified coordinate 1: -5.8289994 43.1130091.
```

Para cada pareja: el nodo del edificio en grados, la solicitud desde su parque más cercano hasta el nodo y una fila de la tabla con nuestro tiempo, el tiempo del servicio y su cociente. `time.sleep(2)` es esperar dos segundos antes de la siguiente solicitud. Toda la comprobación tarda poco más de un minuto.

Una respuesta es un error 404: el servicio no ha encontrado, para el perfil de pesados, ninguna carretera a menos de 350 m del punto número 1, nuestro nodo (los puntos se cuentan desde cero: 0 es el parque, y 1, el nodo). Las coordenadas del mensaje del servicio son el nodo de la carretera, no la casa. Es decir, el servicio considera esa carretera no apta para un camión, y nosotros, apta.

```python
len(rows)
```

```
30
```

```python
[row["pair"] for row in rows if row["ratio"] is None]
```

```
[21]
```

Sin respuesta, la pareja 21. Las otras 29:

```python
ratios = sorted(row["ratio"] for row in rows if row["ratio"] is not None)
```

```python
ratios[0], ratios[len(ratios) // 2], ratios[-1]
```

```
(0.528, 0.715, 1.011)
```

El cociente entre nuestro tiempo y el del servicio va de 0,528 a 1,011, con una mediana de 0,715: nuestro tiempo suele ser entre un 20 y un 50 % más corto.

```python
[row["pair"] for row in rows if row["ratio"] is not None and (row["ratio"] > max_ratio or row["ratio"] < 1 / max_ratio)]
```

```
[]
```

Ninguna pareja fuera del intervalo de 1/10 a 10. Según la regla, la comprobación **no falla**. Miramos las propias parejas:

```python
[(row["pair"], row["tool_min"], row["ors_min"]) for row in rows]
```

```
[(1, 8.22, 11.99), (2, 12.27, 15.62), (3, 13.82, 18.05), (4, 17.16, 23.99), (5, 17.93, 26.45), (6, 9.78, 15.29), (7, 5.75, 10.9), (8, 12.15, 15.2), (9, 25.25, 31.97), (10, 7.63, 10.16), (11, 25.93, 37.89), (12, 17.61, 23.73), (13, 23.09, 33.29), (14, 8.23, 11.97), (15, 17.65, 22.12), (16, 12.27, 15.62), (17, 9.74, 15.16), (18, 21.29, 27.2), (19, 12.14, 15.19), (20, 6.91, 11.37), (21, 16.49, None), (22, 12.75, 17.2), (23, 6.43, 9.75), (24, 10.7, 18.37), (25, 8.25, 11.46), (26, 8.38, 11.84), (27, 15.0, 19.44), (28, 11.54, 11.42), (29, 8.21, 11.91), (30, 8.32, 12.03)]
```

El tercer número de cada terna es el tiempo del servicio de rutas: © openrouteservice by HeiGIT | Data from [OpenStreetMap](https://openstreetmap.org/copyright), licencia CC BY-SA 4.0 [3].

Nuestro tiempo es más corto en 28 de las 29 parejas, y solo en la pareja 28 es más largo, en 0,12 minutos. Así debe ser: calculamos con los límites de velocidad para camiones, sin semáforos, giros ni aceleraciones, y eso es un límite inferior, como está escrito en los supuestos [5]. El servicio tiene en cuenta más cosas, y su tiempo se acerca más a un viaje normal. Que un tiempo sea varias veces el otro, no; una diferencia del 20 al 50 %, sí, y hay que decirla siempre que mostremos el tiempo.

Guardamos la tabla de comprobación:

```python
check_file = Path(project.homePath()) / "output" / "travel_time_check.csv"
```

```python
writer_file = open(check_file, "w", encoding="utf-8", newline="")
```

```python
writer = csv.DictWriter(writer_file, fieldnames=list(rows[0]))
```

```python
writer.writeheader()
```

```
45
```

```python
writer.writerows(rows)
```

```python
writer_file.close()
```

`csv.DictWriter` es la pareja del conocido `csv.DictReader`: escribe en un CSV filas que son diccionarios. `fieldnames` es el orden de las columnas, las claves de la primera fila; `writeheader()` escribe la línea de cabecera y responde con el número de caracteres escritos: 45, que son los 43 caracteres de la cabecera y dos caracteres invisibles de fin de línea; `writerows(rows)` escribe todas las filas; `close()` cierra el archivo, y todo lo escrito queda en el disco. En la tabla está `localId`, así que se queda en nuestro ordenador, en la carpeta `output`, y no se publica; solo se publican los resultados agregados.

**Anotamos el resultado.** Releemos la entrada de la regla: dice que el edificio se une «a la carretera más cercana». Más exactamente, al nodo más cercano del grafo: el nodo está en la carretera, y es lo que hemos enviado al servicio. La entrada anterior al sorteo no la corregimos, porque su sentido está en haberse publicado antes; la precisión la escribimos en una entrada aparte, junto con el resultado. Al final del mismo apartado de `CHECKS.md` añadimos:

```
- **26 December 2026.** Travel time: clarification of the entry above, written after the draw and the requests. The tool joins each building to the nearest node of the road graph (a road end or bend), which lies on a road, rather than to the nearest point of the nearest road; the node is the "point on the road where the building is joined" sent to openrouteservice. In Lena the median distance from a building to its node is 11.0 m. Result of the first draw (Lena, exploratory): openrouteservice returned a route for 29 of the 30 pairs; for pair 21 it found no routable point for the profile `driving-hgv` within 350 m of the point on the road. The ratios of the tool's time to the time of openrouteservice run from 0.528 to 1.011, median 0.715; none is above 10 or below 1/10, so the check is not failed. The tool's times are shorter than those of openrouteservice for 28 of the 29 pairs, as expected of a lower bound at legal speed limits (assumptions A6 and A7).
```

La misma precisión la anotamos en los supuestos de la herramienta. Abrimos `docs/ASSUMPTIONS.md`, apartado `## A6. Travel time is a lower bound`, primer párrafo. Son tres cambios.

**El primero: la primera frase.** En ella el edificio se une «a la carretera más cercana»; escribimos lo exacto, al nodo más cercano del grafo, y anotamos la mediana medida de la distancia al nodo.

Antes:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined to the nearest road in a straight line.
```

Después:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined in a straight line to the nearest node of the road graph (a road end or bend; in Lena the median distance is 11.0 m).
```

La mediana `11.0 m` es la de nuestra ejecución; la escribe el script de tiempos de los edificios en la línea `distance from the building to its node`.

**El segundo: una frase nueva al final del párrafo.** Después de la última frase del párrafo, `Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened.`, y de un espacio, añadimos la frase sobre las casas sin carretera:

```markdown
Buildings that no road reaches are listed one by one, not dropped.
```

**El tercero: la línea de versión.** La línea de versión, bajo el título del archivo: el número sube en uno y la fecha es la de hoy; la nuestra pasa de `Version 0.6` a `Version 0.7`.

Queda la última línea del registro de datos. En `docs/DATA.md`, en la tabla «Downloads», añadimos la fila D8: qué pedimos al servicio, cuándo, y dónde queda la respuesta. Las fechas y las cifras son las de nuestra ejecución; otra ejecución tendrá las suyas:

```
| D8 | openrouteservice Directions V2, profile `driving-hgv`, 30 requests for the check "Travel time" (`CHECKS.md`, 26 December 2026) | the state of the service on the day of the requests | 2026-12-26 | terms read on 2026-12-26 (Conditions, D8); address `https://api.heigit.org/openrouteservice/v2/directions/driving-hgv`; 29 routes, one pair without a route; the times received (CC BY-SA 4.0) are kept in `output/travel_time_check.csv` of the workspace, with the building identifiers, and are not published in this folder |
```

Guardamos los tres archivos y publicamos:

```
git add CHECKS.md docs/ASSUMPTIONS.md docs/DATA.md
git commit -m "Travel time check on Lena: result; buildings joined to the nearest node of the road graph"
git push
```

**En pocas palabras:** las 30 parejas se han sacado al azar según una regla escrita de antemano; la solicitud al servicio es un POST con un cuerpo JSON y la clave en el encabezado; se han comparado 29 de 30, con cocientes de 0,53 a 1,01: la comprobación no falla.

## Comprobamos el resultado por una segunda vía

Toda la lección es una comprobación. Resumimos qué hemos comprobado y con qué:

| Qué | Con qué | Resultado |
|---|---|---|
| no se ha perdido ningún edificio | el recuento: 4174 con tiempo + 9 sin carretera = 4183 | cuadra |
| el script ha montado las mismas carreteras y el mismo grafo | 22 197 tramos y 294 341 nodos, como en el script de carreteras y el script de tiempos | cuadra |
| el enganche al nodo, no al punto de la carretera | la distancia del edificio al nodo, `access_m` | mediana de 11 m, alrededor de un segundo de trayecto |
| por qué 9 edificios no tienen carretera | las líneas de OpenStreetMap en los dos nodos de su tramo | solo calles peatonales, una clase que no está en el archivo de velocidades |
| el margen de 20 km | el recálculo con 30 km | no ha cambiado ningún tiempo |
| el tiempo según el grafo | el servicio de rutas, 30 parejas aleatorias | 29 parejas, cocientes de 0,528 a 1,011; sin fallo |

## Dato curioso

El servicio de rutas con el que hemos comprobado el tiempo tiene casi dos décadas: openrouteservice funciona desde abril de 2008, y lo desarrolla el instituto HeiGIT de Heidelberg [8]. Su motor de rutas está construido sobre una bifurcación de GraphHopper, otro motor de rutas abierto que trabaja con los datos de OpenStreetMap [8]. Nuestro cálculo y el servicio se apoyan en las mismas carreteras de OpenStreetMap, pero calculan sobre ellas de forma distinta: por eso la comparación comprueba nuestra forma de calcular, y no las propias carreteras.

## Secretos del programador

**La regla, antes del resultado.** Escribimos cómo sacar las parejas y qué considerar fallo, y lo publicamos antes del sorteo. Si no, siempre queda la sospecha de que la regla se ha ajustado al resultado.

**La semilla hace repetible el azar.** Con la misma semilla y la misma lista, el sorteo da las mismas 30 parejas a cualquiera que lo repita.

**Un ajuste, un cálculo.** El margen es una línea del script. Comprobar 30 km es cambiar un número, no reescribir el código.

**A un servicio ajeno, solo lo imprescindible.** Ni casas, ni sus números, ni coordenadas: solo el parque y el punto de la carretera. La clave, en un archivo aparte, fuera del repositorio, y sin imprimirla.

**Un error del servicio también es un resultado.** Una pareja sin ruta no detiene la comprobación ni se descarta en silencio: se nombra y se cuenta aparte.

## Términos nuevos

| Término | Qué significa |
|---|---|
| nodo más cercano | el extremo o el quiebro de carretera más próximo al edificio; el edificio recibe su tiempo |
| `access_m` | la distancia en línea recta del edificio a su nodo; no entra en el tiempo |
| margen | la distancia desde el límite del municipio dentro de la cual se toman las carreteras y los parques |
| servicio de rutas, openrouteservice | un servicio abierto de HeiGIT que calcula rutas con OpenStreetMap |
| perfil `driving-hgv` | la ruta para un vehículo pesado |
| generador de números aleatorios, semilla | `random.Random(semilla)`: con la misma semilla, la misma secuencia |
| `.sample(lista, n)` | n elementos distintos de la lista, elegidos al azar |
| solicitud POST, cuerpo, encabezado | una solicitud a un servicio, con los datos en el cuerpo y los datos auxiliares en los encabezados |
| JSON, `json.dumps`, `json.loads` | una forma de escribir en texto diccionarios y listas; diccionario → texto y texto → diccionario |
| `urllib.request.Request`, `urlopen` | montar una solicitud y enviarla |
| `ssl`, `certifi` | la conexión segura y la lista de autoridades de certificación de confianza |
| `try` / `except` | intentar algo y, si ocurre tal error, hacer otra cosa |
| `time.sleep(segundos)` | esperar |
| `csv.DictWriter` | escribir en un CSV filas que son diccionarios |

## Si algo falla

**`KeyError: ('travel_time', 'seed')`**: en el archivo de comprobaciones falta la línea de la semilla. La añadimos, como en la preparación, y guardamos el archivo.

**`ModuleNotFoundError: No module named 'linereach_core'`** al ejecutar el script: QGIS se ha reiniciado, y la carpeta de la herramienta no está en la lista de sitios donde Python busca los módulos. Ejecutamos las dos celdas de la preparación: `tool_folder = …` y `sys.path.append(…)`.

**`openrouteservice: HTTP 401, Unauthorized`** u **`openrouteservice: HTTP 403, Forbidden`** en cada una de las 30 líneas: el servicio no ha aceptado la clave, porque el archivo de la clave está vacío, la clave no se ha copiado entera o se ha agotado el límite diario de solicitudes [9]. Abrimos `ors_api_key.txt`: debe contener una sola línea con la clave, sin espacios ni comillas, copiada con el botón de la página de la cuenta.

**`openrouteservice: HTTP 410, Gone`**: la solicitud ha ido a la dirección antigua, api.openrouteservice.org. Hace falta `https://api.heigit.org/openrouteservice/v2/directions/driving-hgv`.

**`openrouteservice: HTTP 429, …`**: demasiadas solicitudes por minuto [9]. No quitamos `time.sleep(2)`.

**`urllib.error.URLError` con las palabras `CERTIFICATE_VERIFY_FAILED`**: Python no ha podido comprobar la autenticidad del servicio. Comprobamos que la solicitud va con `context=context`, y que `context` está montado con `certifi`.

**`ValueError: the project has no layer parishes`**: añadimos la capa de parroquias desde `output/parishes.gpkg`, como en la preparación.

**El tiempo del servicio para alguna pareja no es el de la lección: difiere en fracciones de minuto**: el servicio puede haber actualizado sus carreteras de OpenStreetMap. La regla de la comprobación no cambia por ello: se compara el orden de magnitud.

## Sus datos

**Su municipio.** Ejecute el script de tiempos de los edificios y mire las casas sin carretera: dónde están, a qué carreteras están enganchadas y qué clases de carretera faltan en el archivo de velocidades.

**Su margen.** Recalcule con 30 km. Si el tiempo ha cambiado, aumente aún más el margen y anote cuánto ha hecho falta.

**Su comprobación.** Escriba la regla y la semilla antes del sorteo, saque las parejas y compare con el servicio de rutas. Ni casas ni sus números en las solicitudes.

## Tres preguntas para pensar

1. ¿Por qué nueve casas de La Pola se han quedado sin tiempo, aunque alrededor hay carreteras?

:::{dropdown} Respuesta
Su nodo más cercano está en un trocito de calle de 8,7 m que solo se une a la red por calles peatonales. La clase `pedestrian` no está en el archivo de velocidades, así que las calles peatonales no están en el grafo, y el trocito se ha quedado como una isla.
:::

2. ¿Para qué escribir y publicar la semilla del sorteo antes de hacerlo?

:::{dropdown} Respuesta
Con la misma semilla, cualquiera repetirá el mismo sorteo y obtendrá las mismas parejas; y una regla escrita de antemano no se puede ajustar al resultado.
:::

3. ¿Por qué nuestro tiempo es casi siempre más corto que el del servicio de rutas, y es eso malo?

:::{dropdown} Respuesta
Calculamos con los límites de velocidad para camiones, sin semáforos, giros ni aceleraciones: es un límite inferior. No es malo si se dice así: el tiempo de llegada no es menor que el nuestro. Sería un fallo si la diferencia fuera de un orden de magnitud.
:::

## Tres ejercicios

1. ¿Cuántos edificios residenciales de Lena están a 15 minutos o menos del parque más cercano?

:::{dropdown} Respuesta
En la consola: `sum(1 for f in reached.values() if f["minutes_day"] <= 15)` → `2827` de 4174, alrededor de dos tercios.
:::

2. En el grafo pequeño A, B, C, D, con los costes A–B 5, A–C 2, C–B 2, B–D 4 y C–D 7, la carretera A–C se ha vuelto más lenta: 5 minutos en lugar de 2. ¿Cuál es ahora el tiempo más rápido de A a D, y por qué camino? Primero, de cabeza.

:::{dropdown} Respuesta
B: directo, 5, o por C, 5 + 2 = 7; así que 5, directo. D: por B, 5 + 4 = 9; por C, 5 + 7 = 12; así que 9, por el camino A–B–D.

Ahora, con el ordenador. Construimos el mismo grafo pequeño, pero con un coste de 5 en la carretera A–C, y pedimos el tiempo desde A hasta cada nodo. `[1]` toma de la respuesta de `dijkstra` la segunda tabla, los tiempos; los nodos van en el orden A, B, C, D, así que el tiempo hasta D es el último número:

```python
from qgis.analysis import QgsGraph, QgsGraphAnalyzer
```

```python
toy2 = QgsGraph()
```

```python
for x, y in [(0, 0), (2, 0), (1, 1), (3, 1)]:
    vertex = toy2.addVertex(QgsPointXY(x, y))

```

```python
for start, end, minutes in [(0, 1, 5), (0, 2, 5), (2, 1, 2), (1, 3, 4), (2, 3, 7)]:
    edge = toy2.addEdge(start, end, [minutes])
    edge = toy2.addEdge(end, start, [minutes])

```

```python
QgsGraphAnalyzer.dijkstra(toy2, 0, 0)[1]
```

```
[0.0, 5.0, 5.0, 9.0]
```
:::

3. ¿Qué velocidad dará la regla `road_speed` para una calle `residential` con una señal `maxspeed` de 30?

:::{dropdown} Respuesta
El límite de la clase es 50 km/h, y la señal es más estricta: 30 km/h. En la consola, después de cargar el núcleo y el archivo de velocidades: `core.road_speed("residential", "30", speeds)` → `30.0`.
:::

## Notas y fuentes

1. Dirección General del Catastro, INSPIRE Buildings, Lena, edición del 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
2. OpenStreetMap, extracto de Geofabrik para Asturias, datos hasta el 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
3. HeiGIT, Terms of Service: prohibición de transmitir datos personales; atribución «© openrouteservice by HeiGIT | Data from OpenStreetMap»; resultados con licencia CC BY-SA 4.0; no usarlo como fuente principal para la navegación de emergencia; consultado el 26.12.2026. <https://account.heigit.org/info/tos>
4. HeiGIT, Plans: plan gratuito Standard, Directions V2, 2000 solicitudes al día y 40 por minuto; consultado el 26.12.2026. <https://account.heigit.org/info/plans>
5. LineReach: reglas de comprobación `CHECKS.md` (comprobación «Travel time», entradas del 4, el 16 y el 26 de diciembre de 2026), `config/checks.csv`; supuestos `docs/ASSUMPTIONS.md`, A6 y A7; registro de datos `docs/DATA.md`, D8. <https://github.com/ElviraGD-lab/linereach>
6. OpenStreetMap Wiki, Tag:highway=pedestrian: calle peatonal. <https://wiki.openstreetmap.org/wiki/Tag:highway%3Dpedestrian>
7. Foro de openrouteservice, «Deprecating api.openrouteservice.org in favour of api.heigit.org»: la nueva dirección api.heigit.org/openrouteservice/v2/directions. <https://ask.openrouteservice.org/t/deprecating-api-openrouteservice-org-in-favour-of-api-heigit-org/7912>
8. OpenStreetMap Wiki, OpenRouteService: en la red desde abril de 2008, desarrollado por HeiGIT; usa una bifurcación de GraphHopper. <https://wiki.openstreetmap.org/wiki/OpenRouteService>
9. HeiGIT Account: la página de registro Sign Up (una cuenta y una clave gratuita por persona) y la página FAQ and Contact (la clave se copia con el botón de la página de la cuenta, Account Dashboard; el error 403 significa que se ha agotado el límite diario o que la clave se ha enviado mal, y el 429, demasiadas solicitudes); consultado el 27.12.2026. <https://account.heigit.org/signup> ; <https://account.heigit.org/info/faq-and-contact>
10. Las respuestas las obtuvimos el 26.12.2026: la consola y el script, en QGIS 4.4.0 (macOS); las solicitudes a openrouteservice, el 26.12.2026. Las líneas de los errores 401, 403 y 410 del apartado «Si algo falla», con solicitudes sin clave, con una clave incorrecta y a la dirección antigua, el 27.12.2026.
