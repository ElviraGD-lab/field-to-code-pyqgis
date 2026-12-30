---
title: "Todos los resultados en una sola ejecución"
---

## Dónde lo dejamos

LineReach se instala en QGIS como complemento, pero de momento solo sabe hacer una cosa: el algoritmo «Distance to power lines» calcula la distancia de cada edificio residencial a la línea más próxima y el intervalo de distancia. Todo lo demás (el tiempo de llegada, la clase de urgencia, los tramos de línea, la tabla por parroquias, el mapa de completitud y la cuadrícula) lo calculamos con scripts en la carpeta de trabajo `linereach_lena`. Los scripts conocen nuestro proyecto por los nombres: la capa `boundary`, la capa `parishes`, el archivo `data/asturias-latest.osm.pbf`. En otro municipio no arrancarán mientras no se reescriban.

Hoy los cálculos de los scripts se mudan a la carpeta de la herramienta y se convierten en un solo algoritmo del complemento: a la entrada, las capas que elige la persona; a la salida, una carpeta con los seis resultados del pliego de condiciones. No hay cálculos nuevos: cada bloque de código ya lo hemos escrito y comprobado. Lo nuevo es la manera en que cada bloque se desata de nuestro proyecto. Al final compararemos: la ejecución del complemento tiene que dar para Lena las mismas cifras que dieron los scripts, edificio por edificio.

Los archivos de la lección. Hay cuatro nombres nuevos:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/linereach_results.py` | **módulo de resultados** | archivo nuevo: una función por cada cálculo que trabaja con capas |
| `linereach/linereach_municipality.py` | **módulo del algoritmo general** | archivo nuevo: el algoritmo «All results for one municipality» |
| `linereach_lena/output/lena_0_4/` | **carpeta de resultados** | carpeta nueva: todo lo que la ejecución ha escrito para Lena en QGIS 4.4 |
| `linereach_lena/output/lena_0_4_qgis344/` | **carpeta de resultados de QGIS 3.44** | lo mismo desde QGIS 3.44, para compararlo |

Los archivos que modificamos hoy:

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| módulo del algoritmo `linereach/linereach_algorithm.py` | cinco cambios pequeños | pieza 6 |
| archivo de descripción del complemento `linereach/metadata.txt` | la descripción y la versión | apartado «Versión 0.4» |
| `linereach/README.md` | cuatro filas de la tabla de archivos y la línea sobre la versión | apartado «Versión 0.4» |
| registro de cambios `linereach/CHANGELOG.md` | la entrada de la versión 0.4 | apartado «Versión 0.4» |

El núcleo `linereach_core.py` y el módulo de la capa QGIS `linereach_qgis.py` no cambian.

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. El pliego de condiciones de la herramienta pide seis resultados: los edificios, los tramos de línea, la tabla por partes del municipio, la cuadrícula, el mapa de completitud de los datos de las líneas y el informe de ejecución [1]. Para Lena tenemos los seis. Pero la condición de aceptación del mismo pliego es otra: la herramienta tiene que funcionar en un segundo municipio, Cabrales, sin cambiar ni una línea de código. Los scripts no pueden hacerlo; el algoritmo sí podrá.

De paso cumplimos una promesa de los supuestos de la herramienta: los conductores dentro de las subestaciones, que OpenStreetMap marca con `line=busbar` y `line=bay`, no entran en el cálculo, y el informe dice cuántos se han quitado [2]. Hasta ahora eso solo estaba escrito.

Después de esta lección estará lista la versión 0.4.

## Preparación

**QGIS 4.4** está abierto con el proyecto `linereach_lena.qgz`. En el proyecto están las capas que hacen falta para la ejecución y para la comparación: `boundary`, `residential_buildings`, `lines_btn`, `lines_osm`, `lines_ideas`, `parishes`, y también los resultados de los scripts `buildings_urgency`, `line_sections` y `grid_1km`.

**La carpeta de la herramienta, limpia.** En el terminal de VS Code, desde la carpeta `linereach`:

```
git status
```

En la respuesta aparece `nothing to commit, working tree clean`.

**La ejecución dura alrededor de minuto y medio**, y durante ese tiempo la ventana de QGIS se queda congelada. Así tiene que ser; el porqué está en la pieza 7.

## Qué queremos saber

Cómo convertir seis scripts atados a un solo proyecto en un solo algoritmo para cualquier municipio, y si su resultado para Lena coincide con el de los scripts.

La idea de la lección:

```
     scripts of the working folder                 the tool folder
  08_03_building_times.py   ----------+
  09_01_urgency.py          ----------+     linereach_results.py
  06_02_bands_table.py      ----------+---> one function for each calculation:
  06_08_line_completeness.py ---------+     layers in, layers and numbers out
  10_01_grid.py             ----------+               |
                                                      v
  layers chosen by a person  ----------->  linereach_municipality.py
  (boundary, buildings, lines, roads,      the algorithm "All results for one municipality"
   fire stations, sub-areas)                          |
                                                      v
                                           a folder with the six outputs:
                                           buildings.gpkg  sections.gpkg  table_by_subarea.csv
                                           grid.gpkg + 2 rasters  completeness.gpkg  run_report.txt
```

El esquema se lee de izquierda a derecha y de arriba abajo. El cálculo de cada script se convierte en una función del módulo de resultados: recibe capas y ajustes y devuelve capas y cifras. El algoritmo recibe las capas de la persona, llama a las funciones una tras otra y escribe los resultados en la carpeta.

Once piezas:

1. **Del script a la función.** Tres reglas para el traslado y dos funciones auxiliares.
2. **Las líneas dentro de las subestaciones.** El filtro de las líneas aéreas.
3. **El tiempo de llegada.**
4. **La urgencia y los tramos.**
5. **La tabla, la completitud, la cuadrícula.**
6. **Los cambios del módulo del algoritmo.**
7. **El algoritmo general.**
8. **La comprobación de lectura, las pruebas, la anotación, el archivo ZIP.**
9. **La instalación y una prueba del filtro.**
10. **La ejecución en Lena.**
11. **QGIS 3.44.**

El código de las piezas 1–5 y 7 no lo tecleamos de nuevo: son bloques de nuestros scripts, y llegan a la lección como partes ya hechas. Cada parte la pegamos en el archivo y la leemos: de dónde viene y qué ha cambiado en ella.

La comprobación de la lección: en los 4183 edificios de Lena, la distancia, el intervalo, el tiempo, la clase y el tramo que da el complemento coinciden con el resultado de los scripts; coinciden los tramos, la cuadrícula y la tabla; QGIS 3.44 y 4.4 dan lo mismo.

## Datos de partida

No hay datos nuevos. La ejecución toma las mismas capas y los mismos archivos que tomaban los scripts: el límite y las parroquias de Asturias [3], los edificios residenciales del Catastro [4], las líneas de la BTN [5] y de OpenStreetMap, las carreteras de la descarga de OpenStreetMap para Asturias [6] y nuestra tabla de parques de bomberos `data/fire_stations.csv`.

## Pieza 1. Del script a la función

Un script y una función calculan lo mismo, pero averiguan de manera distinta sobre qué calcular y adónde llevar el resultado. Las reglas para el traslado son tres.

| En el script | En la función | Por qué |
|---|---|---|
| la capa se toma del proyecto por su nombre: `project.mapLayersByName("boundary")` | la capa llega como argumento: `boundary` | cada uno pone a sus capas sus propios nombres |
| el archivo se toma por su ruta desde la carpeta del proyecto | el archivo ya está abierto como capa o leído como ajustes, y llega como argumento | la función no sabe dónde está cada cosa |
| los resultados se imprimen, la capa se guarda en un archivo y se añade al proyecto | la capa y las cifras se devuelven con `return` | qué imprimir y dónde guardar lo decide quien llama |

Hay también una cuarta diferencia, y tiene que ver con los edificios. Los scripts reconocían cada edificio por su referencia catastral, `localId`: calculaban un diccionario «referencia → valores» y luego, por la referencia, repartían los valores en la capa. El campo `localId` existe en el Catastro español y en ningún otro sitio, y el pliego de condiciones dice que en el código no hay nada que sea cierto solo para un lugar [1]. En QGIS, cada objeto de cualquier capa tiene su propio número: `feature.id()`. Las funciones usan ese número.

De ahí sale un orden, el mismo en todas las funciones: primero hacemos una copia de la capa con los campos nuevos vacíos, luego recorremos los objetos de esa copia, calculamos los valores y los guardamos por `id()`, y luego los escribimos de una sola vez. Dos acciones de ese orden, añadir un campo y escribir los valores, se repetían en los scripts decenas de veces. En el módulo de resultados están escritas una sola vez, en dos funciones pequeñas.

Creamos en la carpeta `linereach` el archivo `linereach_results.py`: en VS Code, clic en la carpeta `linereach`, el botón **New File…**, el nombre `linereach_results.py` y **Enter**. La primera parte del archivo:

```python
"""LineReach results: the calculations of the tool that work with layers, one function for each result.

A module: it only defines functions, and prints nothing.
A function takes layers and settings and gives back layers and numbers. It knows nothing about the project,
about the files of a run or about the place: everything that depends on the place comes in as an argument.
All layers must be in the projected CRS of the run.
"""

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsGeometry,
                       QgsProject, QgsRectangle, QgsSpatialIndex, QgsVectorLayer)

from . import linereach_core as core
from . import linereach_qgis

SUBSTATION_LINES = ["busbar", "bay"]     # OpenStreetMap values of the tag line: conductors inside substations


def add_field(layer, name: str, field_type: int, length: int, precision: int, formula: str = "NULL"):
    """A copy of the layer in memory with one more field. field_type: 0 decimal number, 1 whole number, 2 text."""
    return processing.run("native:fieldcalculator", {
        "INPUT": layer, "FIELD_NAME": name, "FIELD_TYPE": field_type, "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision, "FORMULA": formula, "OUTPUT": "memory:"})["OUTPUT"]


def fill_fields(layer, names: list[str], values: dict) -> None:
    """Write values into the named fields of a memory layer. values: feature id -> list of values, in the order of names."""
    positions = [layer.fields().indexOf(name) for name in names]
    layer.dataProvider().changeAttributeValues(
        {feature_id: dict(zip(positions, row)) for feature_id, row in values.items()})
```

| Qué | De dónde viene y para qué sirve |
|---|---|
| la cabecera del módulo | enuncia la regla principal: la función recibe capas y devuelve capas y cifras; todas las capas están en el sistema de coordenadas de la ejecución |
| el bloque `import` | las mismas clases que había en las cabeceras de los scripts de tiempos, de urgencia y de la cuadrícula |
| `from . import linereach_core as core` | el módulo vive en un paquete y toma a sus vecinos con el punto |
| `SUBSTATION_LINES` | dos valores de la etiqueta `line`; de ellos trata la pieza 2 |
| `add_field` | una llamada al algoritmo `native:fieldcalculator`: una copia de la capa en memoria con un campo nuevo. Los números del tipo de campo son los mismos que en los scripts: 0 es un número decimal, 1 un entero y 2 un texto. La fórmula por defecto es `"NULL"`: el campo queda vacío |
| `fill_fields` | la escritura de los valores en la capa: `values` es un diccionario «número de objeto → lista de valores», y `names` son los nombres de los campos en el mismo orden. Dentro están los mismos `indexOf`, `zip` y `changeAttributeValues` que en los scripts |

Después de la primera parte dejamos dos líneas vacías. Hacemos lo mismo después de cada parte siguiente si con ella termina una función: entre funciones van dos líneas vacías.

**Cómo pegar las partes.** En una línea nueva vacía, VS Code coloca él solo el cursor con sangría, allí donde, según sus cálculos, continuará el código. Si pegamos una parte desde ese sitio, su primera línea recibe esa sangría además de la suya, mientras que las demás líneas quedan bien, y a simple vista la diferencia casi no se nota. Por eso, antes de cada pegado, ponemos el cursor con un clic justo al principio de la línea vacía y miramos la barra de estado, abajo en la ventana: tiene que poner `Col 1`. Después de pegar, comparamos la sangría de la primera línea de la parte con la de la lección.

**En pocas palabras:** la función recibe las capas como argumentos y devuelve el resultado; los edificios los distinguimos por `id()`, no por un campo del Catastro; añadir un campo y escribir los valores lo hemos sacado a `add_field` y `fill_fields`.

## Pieza 2. Las líneas dentro de las subestaciones

En OpenStreetMap, una línea aérea se registra con la etiqueta `power=line` o `power=minor_line`. Pero con ese mismo `power=line` se marcan también los conductores cortos dentro de las subestaciones: las barras colectoras (`line=busbar`) y las posiciones (`line=bay`). Una casa junto a una subestación quedaría «junto a una línea», aunque encima de ella no pase ninguna línea. En los supuestos de la herramienta está escrito que esos conductores se excluyen [2]. Lo escribimos en el código.

Dónde buscar la etiqueta `line` depende de la capa. Una capa leída de la descarga de OpenStreetMap guarda las etiquetas poco frecuentes en un solo campo de texto, `other_tags`, con esta forma: `"line"=>"busbar","power"=>"line"`. La etiqueta la saca de ahí la función de expresiones `hstore_to_map`; con ella ya sacamos `maxspeed`. Una capa preparada a mano puede tener un campo normal `line`. La capa de la BTN no tiene ni lo uno ni lo otro, y de ella no hay nada que quitar.

La segunda parte del archivo son dos funciones:

```python
def overhead_filter(layer) -> str:
    """Expression that leaves out the conductors inside substations of an OpenStreetMap layer.

    A layer read from an OpenStreetMap extract keeps the tag line inside the field other_tags;
    a layer prepared by hand may have a field line. A layer with neither field gets an empty expression.
    """
    names = layer.fields().names()
    if "line" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce("line", '') NOT IN ({values})"""
    if "other_tags" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ({values})"""
    return ""


def overhead_lines(layer):
    """The layer without the conductors inside substations, and the number of lines left out."""
    expression = overhead_filter(layer)
    if not expression:
        return layer, 0
    kept = processing.run("native:extractbyexpression", {
        "INPUT": layer, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
    kept.setName(layer.name())
    return kept, layer.featureCount() - kept.featureCount()
```

`overhead_filter` devuelve el texto de la expresión de QGIS que decide si una línea se queda en el cálculo. Para una capa con el campo `other_tags` es esta: `coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ('busbar', 'bay')`.

La leemos de dentro hacia fuera. `hstore_to_map("other_tags")['line']` es el valor de la etiqueta `line`; una línea normal no tiene esa etiqueta, y la respuesta es vacía, `NULL`. Comparar `NULL` con lo que sea no da ni «sí» ni «no», sino otra vez `NULL`, y el filtro perdería esa línea. Por eso el valor va envuelto en `coalesce(..., '')`: la respuesta de esta función es el primer valor no vacío de los que se le dan [7]: la propia etiqueta y, si no existe, un texto vacío. `NOT IN ('busbar', 'bay')` significa «ninguno de los dos».

`overhead_lines` aplica la expresión con el algoritmo `native:extractbyexpression` y devuelve dos valores: la capa de las líneas que quedan y el número de las quitadas. Si la expresión está vacía, la capa se devuelve tal como estaba.

**En pocas palabras:** los conductores de las subestaciones los reconocemos por la etiqueta `line`; `overhead_filter` construye la expresión según los campos de la capa y `overhead_lines` quita las líneas y cuenta las quitadas.

## Pieza 3. El tiempo de llegada

La tercera parte es el comienzo de la función `travel_times`: la zona, las carreteras con sus velocidades y los parques de bomberos. Es el bloque «Seleccionamos» del script de tiempos de los edificios `08_03_building_times.py`.

```python
def travel_times(buildings, boundary, roads_osm, stations, service: str, margin_m: float, speeds: dict):
    """Travel time from the nearest fire station of the service to every building, by day and by night.

    roads_osm: the layer lines of an OpenStreetMap extract (fields highway and other_tags).
    stations: points with the fields name, service and hours ("24 h" for a station staffed at night).
    Gives back the buildings with seven new fields, and the numbers for the run report.
    """
    crs = buildings.crs()

    # Select: the zone, its roads with speeds, its stations
    zone = processing.run("native:buffer", {
        "INPUT": boundary, "DISTANCE": margin_m, "SEGMENTS": 5, "OUTPUT": "memory:"})["OUTPUT"]
    classes = ", ".join(f"'{road_class}'" for road_class in speeds)
    roads = processing.run("native:extractbyexpression", {
        "INPUT": roads_osm, "EXPRESSION": f'"highway" IN ({classes})', "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:clip", {"INPUT": roads, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
    for tag in ["maxspeed", "oneway"]:
        roads = add_field(roads, tag, 2, 20, 0, f"""hstore_to_map("other_tags")['{tag}']""")
    roads = add_field(roads, "speed_kmh", 0, 6, 1)
    fill_fields(roads, ["speed_kmh"], {
        road.id(): [core.road_speed(road["highway"], road["maxspeed"], speeds)] for road in roads.getFeatures()})

    municipality = next(boundary.getFeatures()).geometry()
    to_crs = QgsCoordinateTransform(stations.crs(), crs, QgsProject.instance())
    chosen = {}                              # station name -> (point in metres, staffed 24 h?)
    for station in stations.getFeatures():
        point = to_crs.transform(station.geometry().asPoint())
        if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
            chosen[station["name"]] = (point, station["hours"] == "24 h")
    if not chosen:
        raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
    names = list(chosen)
    night_names = [name for name in names if chosen[name][1]]
```

| En el script | En la función |
|---|---|
| `boundary` y `buildings` son capas del proyecto | los argumentos `boundary` y `buildings` |
| `osm = QgsVectorLayer(f"{osm_file}\|layername=lines", ...)` | el argumento `roads_osm`: la capa `lines` de la descarga de OpenStreetMap ya está abierta |
| `stations` se abre desde `fire_stations.csv` | el argumento `stations`: una capa de puntos con los campos `name`, `service` y `hours` |
| `service`, `margin_m` y `speeds` son ajustes del comienzo del script | argumentos |
| `target_crs = "EPSG:25830"` | `crs = buildings.crs()`: el sistema de coordenadas de la ejecución es el mismo en que llegaron los edificios |
| los campos `maxspeed`, `oneway` y `speed_kmh`: tres llamadas a `native:fieldcalculator` | tres llamadas a `add_field` |
| la velocidad se escribe con `changeAttributeValues` | con `fill_fields` |
| `print(...)` sobre la zona y los parques | no se imprime nada: las cifras se devolverán al final |

El cálculo en sí es el de antes: la zona es un buffer del límite de `margin_m`; las carreteras son las clases del archivo de velocidades, en el sistema de coordenadas de la ejecución y recortadas por la zona; la velocidad de cada segmento la da la regla del núcleo `core.road_speed`; los parques, solo los del servicio que toca y a no más de `margin_m` del límite.

La cuarta parte es la continuación de esa misma función: el grafo, el tiempo desde cada parque y el enganche de los edificios. Esta parte empieza con cuatro espacios, porque está dentro de la función. Ponemos el cursor al principio de la línea vacía bajo la tercera parte, en la primera columna (`Col 1` en la barra de estado), y pegamos; entre la tercera y la cuarta parte va una línea vacía.

```python
    # Calculate: the graph, the time from each station to every node
    director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                      QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
    director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))   # cost: seconds
    builder = QgsGraphBuilder(crs)
    tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
    graph = builder.graph()
    seconds = {}                             # station name -> seconds to every node
    for name, tied in zip(names, tied_points):
        tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
        seconds[name] = cost

    def nearest_station(node: int, station_names: list[str]) -> tuple[float | None, str | None]:
        """Minutes from the nearest of these stations to the node, and its name; (None, None) if no road leads there."""
        if not station_names:
            return None, None
        best = min((seconds[name][node], name) for name in station_names)
        if best[0] == float("inf"):
            return None, None
        return best[0] / 60, best[1]

    # Calculate: every building joined in a straight line to the nearest node that a station reaches
    nodes = QgsVectorLayer(f"Point?crs={crs.authid()}&field=node:integer", "nodes", "memory")
    node_features = []
    for node in range(graph.vertexCount()):
        if nearest_station(node, names)[0] is None:
            continue                         # no road from a station leads to this node
        feature = QgsFeature(nodes.fields())
        feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
        feature.setAttributes([node])
        node_features.append(feature)
    nodes.dataProvider().addFeatures(node_features)
    node_index = QgsSpatialIndex(nodes.getFeatures())

    new_fields = [("minutes_day", 0, 8, 2), ("station_day", 2, 40, 0), ("minutes_night", 0, 8, 2), ("station_night", 2, 40, 0),
                  ("access_m", 0, 8, 1), ("road_x", 0, 12, 2), ("road_y", 0, 12, 2)]   # name, type, length, precision
    result = buildings
    for name, field_type, length, precision in new_fields:
        result = add_field(result, name, field_type, length, precision)
    values = {}                              # feature id -> the seven values
    for building in result.getFeatures():
        point = building.geometry().pointOnSurface().asPoint()
        nearest_node = nodes.getFeature(node_index.nearestNeighbor(point, 1)[0])
        node = nearest_node["node"]
        road_point = nearest_node.geometry().asPoint()
        minutes_day, station_day = nearest_station(node, names)
        minutes_night, station_night = nearest_station(node, night_names)
        values[building.id()] = [minutes_day, station_day, minutes_night, station_night,
                                 point.distance(road_point), road_point.x(), road_point.y()]
    fill_fields(result, [name for name, _, _, _ in new_fields], values)

    numbers = {"road segments": roads.featureCount(), "stations by day": names, "stations by night": night_names,
               "graph nodes": graph.vertexCount(), "graph edges": graph.edgeCount(),
               "buildings with a travel time": sum(1 for row in values.values() if row[0] is not None)}
    return result, numbers
```

| En el script | En la función |
|---|---|
| `def nearest_station(...)` está aparte en el script | la misma función está dentro de `travel_times`, con sangría |
| `points = processing.run("native:pointonsurface", ...)` y después un diccionario por `localId` | el punto se toma del propio edificio: `building.geometry().pointOnSurface().asPoint()`; el diccionario `values` va por `building.id()` |
| siete campos vacíos y luego la escritura por `localId` | siete llamadas a `add_field` y luego un solo `fill_fields` |
| se imprimen los resultados y la lista de edificios sin tiempo | el diccionario `numbers`: las cifras para el informe de ejecución |
| se guarda en `buildings.gpkg` y se añade al proyecto | `return result, numbers` |

Una función dentro de otra función es algo nuevo. `nearest_station` está escrita dentro de `travel_times`, y por eso ve sus nombres: no hay que pasarle el diccionario `seconds` como argumento. Fuera de `travel_times`, esa función no existe. Así se hace con una función auxiliar que solo hace falta en un sitio y que se apoya en lo que allí ya está calculado.

`return result, numbers` devuelve dos valores a la vez, separados por una coma; quien llama los recibe igual, separados por una coma: `layer, time_numbers = results.travel_times(...)`.

**En pocas palabras:** `travel_times` es el bloque del script de tiempos de los edificios; las capas y los ajustes llegan como argumentos, los edificios se distinguen por `id()`, y en lugar de imprimir y guardar hay una capa y un diccionario de cifras.

## Pieza 4. La urgencia y los tramos

La quinta parte es el comienzo de la función `urgency_and_sections`: las líneas se cortan en tramos. Es el bloque del script de urgencia `09_01_urgency.py`.

```python
def urgency_and_sections(buildings, line_layers: list, section_m: float, bands: list, urgency: dict, dwellings_field: str):
    """Urgency class of every building, and the lines cut into sections with the buildings near them.

    buildings must have the fields distance_m, band and minutes_night.
    Gives back the buildings with the fields urgency and section, the layer of sections, and the numbers for the run report.
    """
    crs = buildings.crs()
    last_band = bands[-1].band               # beyond its lower boundary a building is not near a line

    # Calculate: the lines cut into sections
    parts = []
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": section_m, "OUTPUT": "memory:"})["OUTPUT"]
        parts.append(add_field(pieces, "line_source", 2, 40, 0, f"'{layer.name()}'"))
    sections = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    sections = processing.run("native:retainfields", {"INPUT": sections, "FIELDS": ["line_source"], "OUTPUT": "memory:"})["OUTPUT"]
    new_fields = [("section", 1, 6, 0, "$id"), ("length_m", 0, 8, 1, "length($geometry)"), ("buildings", 1, 6, 0, "0"),
                  ("dwellings", 1, 6, 0, "0"), ("longest_min", 0, 8, 2, "NULL"), ("urgency", 1, 1, 0, "NULL")]
    for name, field_type, length, precision, formula in new_fields:
        sections = add_field(sections, name, field_type, length, precision, formula)
    sections.setName("line_sections")
```

| En el script | En la función |
|---|---|
| dos capas por su nombre: `[("lines_btn", "BTN"), ("lines_osm", "OSM")]` | la lista de capas `line_layers`, sean cuantas sean |
| la fuente del tramo es `'BTN'` u `'OSM'` | el nombre de la capa: `f"'{layer.name()}'"` |
| `section_m`, `bands` y `urgency` vienen del comienzo del script | argumentos |
| `numberOfDwellings` | el argumento `dwellings_field`: el nombre del campo con el número de viviendas |

La última fila de la tabla sigue la misma regla que `localId`. `numberOfDwellings` es el nombre de un campo del Catastro; en edificios de otra fuente será otro, y la persona lo indicará en la ventana del algoritmo.

La sexta parte es la continuación de la función: la clase de cada edificio y los contadores de los tramos. La pegamos desde la primera columna, tras una línea vacía:

```python
    # Calculate: the class of every building, and its section if it is near a line
    result = add_field(add_field(buildings, "urgency", 1, 6, 0), "section", 1, 6, 0)
    result.setName("buildings")
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = QgsSpatialIndex(sections.getFeatures(), flags=flags)
    section_of_id = {section.id(): section["section"] for section in sections.getFeatures()}
    values = {}                              # feature id -> [urgency class, section or None]
    groups = {}                              # section -> [buildings, dwellings, longest minutes, most urgent class]
    largest_difference = 0
    for building in result.getFeatures():
        urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)
        if urgency_class is None:
            raise ValueError("a building has no urgency class: check its band and the urgency matrix")
        section = None
        if building["band"] < last_band:
            distance, section_id = linereach_qgis.nearest_line(index, building.geometry())
            largest_difference = max(largest_difference, abs(distance - building["distance_m"]))
            section = section_of_id[section_id]
            group = groups.setdefault(section, [0, 0, None, 5])
            group[0] += 1
            group[1] += building[dwellings_field]
            if building["minutes_night"] is not None and (group[2] is None or building["minutes_night"] > group[2]):
                group[2] = building["minutes_night"]
            group[3] = min(group[3], urgency_class)
        values[building.id()] = [urgency_class, section]
    fill_fields(result, ["urgency", "section"], values)
    fill_fields(sections, ["buildings", "dwellings", "longest_min", "urgency"], {
        section.id(): groups[section["section"]] for section in sections.getFeatures() if section["section"] in groups})

    # Check the result
    if largest_difference > 0.006:
        raise ValueError(f"the nearest section is {largest_difference:.3f} m off the distance to the nearest line")
    near = sum(1 for row in values.values() if row[1] is not None)
    by_class = {}                            # class -> [buildings, dwellings]
    for building in result.getFeatures():
        row = by_class.setdefault(building["urgency"], [0, 0])
        row[0] += 1
        row[1] += building[dwellings_field]
    numbers = {"buildings near a line": near, "sections": sections.featureCount(),
               "sections with buildings": len(groups), "by class": by_class}
    return result, sections, numbers
```

| En el script | En la función |
|---|---|
| el diccionario `building_values` por `localId` | el diccionario `values` por `building.id()` |
| `building["numberOfDwellings"]` | `building[dwellings_field]` |
| el edificio sin clase se comprueba después del bucle | se comprueba enseguida, dentro del bucle: `raise ValueError(...)` |
| se imprimen las clases ocultando las cifras pequeñas | el diccionario `by_class` se devuelve tal cual; qué mostrar de él lo decidirá el algoritmo |
| dos archivos y dos capas al proyecto | `return result, sections, numbers` |

La comprobación de que «el tramo más próximo es la línea más próxima» se ha quedado dentro: si la distancia al tramo difiere de la distancia a la línea ya anotada en más de 6 mm, la función se detiene.

**En pocas palabras:** `urgency_and_sections` es el bloque del script de urgencia; puede haber cuantas capas de líneas se quiera, y el campo de las viviendas se indica con un argumento.

## Pieza 5. La tabla, la completitud, la cuadrícula

Tres funciones, tres partes seguidas.

La séptima parte es la tabla por partes del municipio, el bloque del script de la tabla `06_02_bands_table.py`:

```python
def table_by_subarea(buildings, subareas, name_field: str, bands: list, dwellings_field: str, min_buildings: int):
    """Buildings and dwellings by sub-area and distance band, with the small numbers hidden.

    A building belongs to the sub-area with which it overlaps most. Gives back the rows of the table
    (one for every sub-area and band) and the numbers for the run report.
    """
    joined = processing.run("native:joinattributesbylocation", {
        "INPUT": buildings, "JOIN": subareas, "PREDICATE": [0],      # 0: intersects
        "JOIN_FIELDS": [name_field], "METHOD": 2,                    # 2: the sub-area with the largest overlap
        "DISCARD_NONMATCHING": False, "PREFIX": "subarea_", "OUTPUT": "memory:"})["OUTPUT"]
    cells = {}                               # (sub-area, band) -> [buildings, dwellings]
    for feature in joined.getFeatures():
        row = cells.setdefault((feature["subarea_" + name_field], feature["band"]), [0, 0])
        row[0] += 1
        row[1] += feature[dwellings_field]
    names = sorted(feature[name_field] for feature in subareas.getFeatures()) + [None]   # None: outside every sub-area
    band_numbers = [band.band for band in bands]
    hidden = core.cells_to_hide(cells, names, band_numbers, min_buildings)
    table = []
    for name in names:
        for band in bands:
            n_buildings, n_dwellings = cells.get((name, band.band), [0, 0])
            is_hidden = (name, band.band) in hidden
            table.append({
                "sub_area": name if name is not None else "outside every sub-area",
                "band": band.band,
                "band_label": band.label,
                "buildings": "" if is_hidden else n_buildings,
                "dwellings": "" if is_hidden else n_dwellings,
                "hidden": "yes" if is_hidden else "no",
            })
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the table do not add up to the buildings of the layer")
    return table, {"rows": len(table), "hidden rows": len(hidden)}
```

| En el script | En la función |
|---|---|
| la capa `parishes`, los campos `code` y `topo_ofi` | cualquier capa de polígonos `subareas` y el nombre del campo con el nombre, `name_field` |
| las filas de la tabla: `parish_code`, `parish`, ... | `sub_area`, `band`, `band_label`, `buildings`, `dwellings`, `hidden` |
| se escribe el CSV | `return table, ...`: una lista de filas; el archivo lo escribirá el algoritmo |

La regla es la misma: el edificio pertenece a la parte con la que más se solapa, y las cifras pequeñas las oculta `core.cells_to_hide`. Las parroquias se han convertido en «partes»: en otro municipio pueden ser barrios o secciones censales.

La octava parte es el mapa de completitud, el bloque del script de completitud `06_08_line_completeness.py`:

```python
def completeness(line_layers: list, boundary, piece_m: float, tolerance_m: float):
    """Completeness map of the line data: every line cut into pieces, each piece with the number of layers
    that hold a line within the tolerance of its middle. Only the pieces inside the boundary are kept.
    Gives back the layer and the kilometres by layer and number of layers.
    """
    crs = boundary.crs()
    municipality = next(boundary.getFeatures()).geometry()
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = {layer.name(): QgsSpatialIndex(layer.getFeatures(), flags=flags) for layer in line_layers}
    parts = []
    kilometres = {}                          # (layer name, number of layers) -> km
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": piece_m, "OUTPUT": "memory:"})["OUTPUT"]
        pieces = add_field(add_field(pieces, "source", 2, 40, 0), "on_maps", 1, 1, 0)
        values = {}
        for piece in pieces.getFeatures():
            geometry = piece.geometry()
            middle = geometry.interpolate(geometry.length() / 2)
            if not municipality.contains(middle):
                continue                     # outside the municipality: the other layers may be cut off there
            count = 1 + sum(1 for other in index
                            if other != layer.name() and linereach_qgis.nearest_line(index[other], middle)[0] <= tolerance_m)
            values[piece.id()] = [layer.name(), count]
            key = (layer.name(), count)
            kilometres[key] = kilometres.get(key, 0) + geometry.length() / 1000
        fill_fields(pieces, ["source", "on_maps"], values)
        parts.append(pieces)
    merged = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:extractbyexpression", {
        "INPUT": merged, "EXPRESSION": '"on_maps" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:retainfields", {
        "INPUT": result, "FIELDS": ["source", "on_maps"], "OUTPUT": "memory:"})["OUTPUT"]
    result.setName("line_completeness")
    return result, kilometres
```

| En el script | En la función |
|---|---|
| tres mapas por su nombre: `btn`, `osm`, `ideas` | la lista `line_layers` |
| una función propia, `nearest_distance` | `linereach_qgis.nearest_line(...)[0]` del módulo de la capa QGIS: hace lo mismo |
| el renderizador de la capa en tres colores | no hay renderizador: eso es cosa del proyecto, no del cálculo |

La novena parte es la cuadrícula, el bloque del script de la cuadrícula `10_01_grid.py`, y el ráster:

```python
def grid(buildings, dwellings_field: str, cell_m: int, grid_crs: str, min_buildings: int):
    """Grid of zones with no individual buildings: the buildings counted by the cells of the grid.

    buildings must have the field urgency. A cell with fewer buildings than min_buildings carries no numbers.
    Gives back the layer of cells and the numbers for the run report.
    """
    to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), QgsProject.instance())
    cells = {}                               # lower-left corner of the cell -> [buildings, dwellings, most urgent class]
    for building in buildings.getFeatures():
        point = building.geometry().pointOnSurface()
        point.transform(to_grid)
        cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)
        row = cells.setdefault(cell, [0, 0, 5])
        row[0] += 1
        row[1] += building[dwellings_field]
        row[2] = min(row[2], building["urgency"])
    hidden = core.cells_to_hide({("all", cell): cells[cell][:2] for cell in cells}, ["all"], sorted(cells), min_buildings)
    result = QgsVectorLayer(f"Polygon?crs={grid_crs}&field=cell:string(20)&field=buildings:integer"
                            "&field=dwellings:integer&field=urgency:integer", "grid_1km", "memory")
    squares = []
    for (x0, y0), row in sorted(cells.items()):
        square = QgsFeature(result.fields())
        square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))
        if ("all", (x0, y0)) in hidden:
            square.setAttributes([core.cell_code(x0, y0), None, None, None])
        else:
            square.setAttributes([core.cell_code(x0, y0)] + row)
        squares.append(square)
    result.dataProvider().addFeatures(squares)
    result.updateExtents()
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the cells do not add up to the buildings of the layer")
    return result, {"cells": len(cells), "cells shown": len(cells) - len(hidden)}


def grid_raster(grid_layer, field: str, cell_m: int, no_data: int, raster_file: str) -> None:
    """One raster of the grid: a pixel for every cell, the value of the field in it, no_data where a cell has no number."""
    extent = grid_layer.extent()
    frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_layer.crs().authid()}]"
    with_numbers = processing.run("native:extractbyexpression", {
        "INPUT": grid_layer, "EXPRESSION": '"buildings" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    processing.run("gdal:rasterize", {
        "INPUT": with_numbers, "FIELD": field, "UNITS": 1, "WIDTH": cell_m, "HEIGHT": cell_m,   # 1: the size of a pixel in metres
        "EXTENT": frame, "NODATA": no_data, "INIT": no_data, "OUTPUT": raster_file})
```

`grid` repite el script desde el recuento de edificios por celda hasta la capa de cuadrados. `grid_raster` es el último paso del script, un ráster por llamada: qué campo quemar y en qué archivo escribirlo llega como argumentos.

El archivo tiene ahora 335 líneas. Lo guardamos.

**En pocas palabras:** la tabla, la completitud y la cuadrícula son los mismos tres cálculos, pero las parroquias se han convertido en partes cualesquiera, los tres mapas en cualquier número de capas, y los archivos no los escribe la función.

## Pieza 6. Los cambios del módulo del algoritmo

Abrimos el módulo del algoritmo `linereach/linereach_algorithm.py`. Hay cinco cambios.

**La primera: una clase más en la lista de importación.**

*Para qué.* Nos hará falta en el tercer cambio.

*Dónde.* La lista `from qgis.core import (...)`, la línea `QgsProcessingProvider,`. La línea nueva va justo debajo.

Antes:

```python
    QgsProcessingProvider,
    QgsSpatialIndex,
```

Después:

```python
    QgsProcessingProvider,
    QgsProviderRegistry,
    QgsSpatialIndex,
```

*Qué ha cambiado.* Se ha añadido la línea `QgsProviderRegistry,`, con cuatro espacios al principio.

**La segunda: la importación del módulo de resultados.**

*Para qué.* El algoritmo de distancias necesita el filtro de líneas de la pieza 2.

*Dónde.* Las dos líneas `from . import ...` bajo la lista de importación de QGIS. La línea nueva va la tercera.

Antes:

```python
from . import linereach_core as core
from . import linereach_qgis
```

Después:

```python
from . import linereach_core as core
from . import linereach_qgis
from . import linereach_results as results
```

*Qué ha cambiado.* Se ha añadido una tercera línea. El módulo de resultados ha recibido el nombre corto `results`.

**La tercera: el archivo de la capa, según las reglas de QGIS.**

*Para qué.* La función `describe_layer` escribe en el informe el nombre del archivo de la capa y su suma de comprobación. El nombre del archivo lo obtenía cortando de la fuente de la capa todo lo que va después del símbolo `|`. Con los archivos GeoPackage funcionaba. En una capa de un CSV la fuente tiene otra forma, y esa capa entraría en el informe como «no guardada en un archivo»; y en una capa de la descarga de OpenStreetMap QGIS no sabe de antemano el número de objetos y responde `-1`. QGIS tiene una manera general de descomponer la fuente de cualquier capa: `decodeUri` devuelve un diccionario con sus partes, y la ruta del archivo está en él bajo la clave `"path"` [8].

*Dónde.* La función `describe_layer`, las cuatro líneas bajo su descripción.

Antes:

```python
    path = Path(layer.source().split("|")[0])
    if not path.is_file():
        return f"{layer.name()}, {count} features, not saved in a file"
    return f"{layer.name()}, {count} features, file {path.name}, SHA-256 {sha256_of(path)}"
```

Después:

```python
    parts = QgsProviderRegistry.instance().decodeUri(layer.providerType(), layer.source())
    path = Path(parts.get("path") or "no file")
    features = f"{count} features" if count >= 0 else "features not counted"
    if not path.is_file():
        return f"{layer.name()}, {features}, not saved in a file"
    return f"{layer.name()}, {features}, file {path.name}, SHA-256 {sha256_of(path)}"
```

*Qué ha cambiado.* La ruta se toma del diccionario `parts`. `parts.get("path") or "no file"` es el recurso del `or`: si la clave no existe o el valor está vacío, se toma el texto de la derecha, y `Path` recibe un nombre bajo el cual seguro que no hay ningún archivo. El número de objetos se ha convertido en el texto `features`: con `-1`, el informe dirá `features not counted`.

**La cuarta: el algoritmo de distancias quita los conductores de las subestaciones.**

*Para qué.* El algoritmo «Distance to power lines» también se puede ejecutar por separado, y tiene que calcular con las mismas líneas.

*Dónde.* El método `processAlgorithm` de la clase `DistanceToLines`, el bloque `# Calculate`, la línea que empieza por `indexes = {layer.name(): QgsSpatialIndex(`. Se sustituye por ocho líneas. Todas llevan una sangría de ocho espacios.

Antes:

```python
        indexes = {layer.name(): QgsSpatialIndex(layer.getFeatures(request), flags=flags) for layer in line_layers}
```

Después:

```python
        indexes = {}
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            line_request = QgsFeatureRequest(request)
            expression = results.overhead_filter(layer)
            if expression:
                line_request.setFilterExpression(expression)
            indexes[layer.name()] = QgsSpatialIndex(layer.getFeatures(line_request), flags=flags)
            left_out[layer.name()] = layer.featureCount() - sum(1 for line in layer.getFeatures(line_request))
```

*Qué ha cambiado.* El diccionario de índices se construye con un bucle. `QgsFeatureRequest(request)` hace una copia de la solicitud común, y a la copia se le añade la expresión del filtro si no está vacía. En el índice solo entran las líneas que han pasado el filtro. El número de las quitadas es una resta: todas las líneas de la capa menos las que han pasado.

Y la línea del informe sobre las líneas, en el bloque `# Save` del mismo método.

Antes:

```python
        report += [f"lines: {describe_layer(layer, layer.featureCount())}" for layer in line_layers]
```

Después:

```python
        report += [f"lines: {describe_layer(layer, layer.featureCount())}; "
                   f"conductors inside substations left out: {left_out[layer.name()]}" for layer in line_layers]
```

*Qué ha cambiado.* A la línea de cada capa de líneas se le ha añadido el número de conductores quitados.

**La quinta: el grupo recibe un segundo algoritmo.**

*Para qué.* Para que el algoritmo general aparezca en el grupo LineReach.

*Dónde.* La clase `LineReachProvider`, el método `loadAlgorithms`, al final del todo del archivo.

Antes:

```python
    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

Después:

```python
    def loadAlgorithms(self):
        from .linereach_municipality import Municipality
        self.addAlgorithm(DistanceToLines())
        self.addAlgorithm(Municipality())
```

*Qué ha cambiado.* Dos líneas nuevas. La importación está dentro del método, y no por pulcritud. El módulo del algoritmo general toma del módulo del algoritmo las funciones `describe_layer` y `sha256_of`. Si el módulo del algoritmo también lo importara en su cabecera, saldría un círculo: el primer módulo no está leído del todo porque espera al segundo, y el segundo espera al primero. La importación dentro del método se ejecuta más tarde, cuando los dos módulos ya están leídos.

Guardamos el archivo.

**En pocas palabras:** el informe averigua el archivo de la capa con `decodeUri`; el algoritmo de distancias quita los conductores de las subestaciones y anota cuántos son; el grupo carga un segundo algoritmo.

## Pieza 7. El algoritmo general

Creamos en la carpeta `linereach` el archivo `linereach_municipality.py`. Tiene cinco partes.

La primera es la cabecera, la importación, los ajustes y una función pequeña:

```python
"""LineReach algorithm for QGIS Processing: all the results of the tool for one municipality, in one run.

A module: it defines the algorithm, and prints nothing.
The calculations are the functions of the results module (linereach_results.py); the distance and the band
come from the algorithm "Distance to power lines" (linereach_algorithm.py). The run writes its results
to a folder as new files, and a run report with them.
"""

from datetime import datetime
from pathlib import Path
import csv
import platform

import processing
from qgis.core import (
    Qgis,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterField,
    QgsProcessingParameterFolderDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterNumber,
    QgsProcessingParameterString,
    QgsProcessingParameterVectorLayer,
)

from . import linereach_core as core
from . import linereach_results as results
from .linereach_algorithm import BANDS_FILE, TOOL_FOLDER, TOOL_VERSION, describe_layer, sha256_of

SPEEDS_FILE = TOOL_FOLDER / "config" / "road_speeds.csv"
URGENCY_FILE = TOOL_FOLDER / "config" / "urgency_matrix.csv"

MIN_BUILDINGS = 5                        # fewer residential buildings than this: the number is not shown
CELL_M = 1000                            # the European 1 km grid
GRID_CRS = "EPSG:3035"                   # ETRS89-LAEA Europe, the CRS of the European grid
NO_DATA = -1                             # value of a raster pixel with no number
PIECE_M = 10                             # completeness map: length of a piece of line, metres
TOLERANCE_M = 10                         # completeness map: a line of another layer this near is the same line
RESULT_FILES = ["buildings.gpkg", "sections.gpkg", "grid.gpkg", "grid_urgency.tif", "grid_dwellings.tif",
                "table_by_subarea.csv", "completeness.gpkg", "run_report.txt"]


def save_layer(layer, path: Path) -> None:
    """Save a memory layer to a new GeoPackage file, under the name of the layer."""
    processing.run("native:package", {"LAYERS": [layer], "OUTPUT": str(path), "OVERWRITE": False})
```

| Qué | Para qué |
|---|---|
| `from .linereach_algorithm import BANDS_FILE, TOOL_FOLDER, TOOL_VERSION, describe_layer, sha256_of` | todo lo que hace falta para el informe de ejecución ya está en el módulo del algoritmo: lo tomamos de allí en vez de escribirlo por segunda vez |
| `SPEEDS_FILE`, `URGENCY_FILE` | dos archivos de ajustes que antes solo conocían los scripts |
| `MIN_BUILDINGS` ... `TOLERANCE_M` | las cifras que estaban al comienzo de los scripts: el umbral de las cifras pequeñas, la cuadrícula, el valor «sin datos», la longitud del trozo y la tolerancia del mapa de completitud. Son decisiones de la herramienta, y la persona no las cambia en la ventana |
| `RESULT_FILES` | los nombres de todos los archivos que puede escribir la ejecución |
| `save_layer` | una llamada a `native:package`: una capa de memoria a un archivo nuevo |

La segunda parte es el comienzo de la clase y los parámetros:

```python
class Municipality(QgsProcessingAlgorithm):
    """All the results of the tool for one municipality, in one run."""

    def name(self):
        return "municipality"

    def displayName(self):
        return "All results for one municipality"

    def shortHelpString(self):
        return ("For one municipality, in one run: the residential buildings with the distance to the nearest "
                "power line, the distance band, the travel time of a fire engine by day and by night and the "
                "urgency class; the lines cut into sections with the buildings near them; the grid of zones "
                "with no individual buildings, as a layer and as two rasters; the table by sub-area, if a layer "
                "of sub-areas is given; the completeness map of the line data, if two or more line layers are "
                "given; and the run report. Roads: the layer lines of an OpenStreetMap extract. Fire stations: "
                "points with the fields name, service and hours. The results are written to a folder as new "
                "files; the run stops if the folder already holds a file with one of their names.")

    def createInstance(self):
        return Municipality()

    def flags(self):
        return super().flags() | Qgis.ProcessingAlgorithmFlag.NoThreading

    def initAlgorithm(self, config=None):
        polygons = [Qgis.ProcessingSourceType.VectorPolygon]
        self.addParameter(QgsProcessingParameterVectorLayer("BOUNDARY", "Municipality boundary", polygons))
        self.addParameter(QgsProcessingParameterVectorLayer("BUILDINGS", "Residential buildings", polygons))
        self.addParameter(QgsProcessingParameterField(
            "DWELLINGS", "Field with the number of dwellings", "numberOfDwellings", "BUILDINGS",
            Qgis.ProcessingFieldParameterDataType.Numeric))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "ROADS", "Roads: the layer lines of an OpenStreetMap extract", [Qgis.ProcessingSourceType.VectorLine]))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "STATIONS", "Fire stations", [Qgis.ProcessingSourceType.VectorPoint]))
        self.addParameter(QgsProcessingParameterString("SERVICE", "Fire service responsible for the municipality"))
        self.addParameter(QgsProcessingParameterVectorLayer("SUBAREAS", "Sub-areas", polygons, optional=True))
        self.addParameter(QgsProcessingParameterField(
            "SUBAREA_NAME", "Field with the name of the sub-area", None, "SUBAREAS", optional=True))
        self.addParameter(QgsProcessingParameterCrs("CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterNumber(
            "MARGIN", "Margin for roads and fire stations, metres", Qgis.ProcessingNumberParameterType.Double, 20000))
        self.addParameter(QgsProcessingParameterNumber(
            "SECTION", "Length of a line section, metres", Qgis.ProcessingNumberParameterType.Double, 500))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFolderDestination("FOLDER", "Folder for the results"))
```

El nombre, el título, la descripción y `createInstance` están hechos igual que en el algoritmo de distancias. Lo nuevo es el método `flags` y cuatro clases de parámetros.

| Clase del parámetro | Qué ve la persona en la ventana | En nuestro caso |
|---|---|---|
| `QgsProcessingParameterVectorLayer` | una lista de las capas del proyecto del tipo que toca | el límite, los edificios, las carreteras, los parques, las partes del municipio |
| `QgsProcessingParameterField` | una lista de los campos de la capa indicada en el cuarto argumento | el campo de viviendas de los edificios, el campo del nombre de las partes del municipio |
| `QgsProcessingParameterNumber` | una casilla para un número | el margen para las carreteras y los parques, la longitud del tramo |
| `QgsProcessingParameterFolderDestination` | la elección de una carpeta | la carpeta de resultados |

`optional=True` en la capa de las partes del municipio y en el campo con sus nombres significa que se pueden no dar: entonces la ejecución se las arreglará sin la tabla.

**El método `flags`.** Normalmente QGIS ejecuta un algoritmo en segundo plano, para que la ventana no se congele. A nuestro algoritmo eso no le sirve: trabaja con las capas del proyecto abierto y lanza él mismo otros algoritmos, y eso solo es seguro en el hilo principal del programa. La bandera `NoThreading` le dice a QGIS: este algoritmo no se puede ejecutar en segundo plano [8]. `super().flags()` son las banderas que tiene cualquier algoritmo; el símbolo `|` les añade una más. El precio es que la ventana de QGIS se congela mientras dura la ejecución.

La tercera parte es el comienzo del método `processAlgorithm`: tomamos los datos, comprobamos la entrada y llevamos las capas a un mismo sistema de coordenadas. La sangría de la primera línea es de cuatro espacios:

```python
    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        given = {name: self.parameterAsVectorLayer(parameters, name, context)
                 for name in ["BOUNDARY", "BUILDINGS", "ROADS", "STATIONS", "SUBAREAS"]}
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        dwellings_field = self.parameterAsString(parameters, "DWELLINGS", context)
        subarea_field = self.parameterAsString(parameters, "SUBAREA_NAME", context)
        service = self.parameterAsString(parameters, "SERVICE", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        margin_m = self.parameterAsDouble(parameters, "MARGIN", context)
        section_m = self.parameterAsDouble(parameters, "SECTION", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        folder = Path(self.parameterAsString(parameters, "FOLDER", context))
        bands = core.read_bands(BANDS_FILE)
        speeds = core.read_speeds(SPEEDS_FILE)
        urgency = core.read_urgency(URGENCY_FILE)

        # Check the input
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if given["BOUNDARY"].featureCount() != 1:
            raise QgsProcessingException(f"the boundary has {given['BOUNDARY'].featureCount()} features, expected exactly 1")
        if given["SUBAREAS"] is not None and not subarea_field:
            raise QgsProcessingException("sub-areas are given without the field with their names")
        if sorted(urgency) != [band.band for band in bands]:
            raise QgsProcessingException("the urgency matrix and the bands file have different distance bands")
        folder.mkdir(parents=True, exist_ok=True)
        present = [name for name in RESULT_FILES if (folder / name).exists()]
        if present:
            raise QgsProcessingException(f"{folder} already holds {present}: give an empty folder")

        # Select: every layer in the CRS of the run; the conductors inside substations left out
        def in_run_crs(layer):
            copy = processing.run("native:reprojectlayer", {"INPUT": layer, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
            copy.setName(layer.name())
            return copy

        boundary = in_run_crs(given["BOUNDARY"])
        buildings = in_run_crs(given["BUILDINGS"])
        lines = []
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            kept, left_out[layer.name()] = results.overhead_lines(in_run_crs(layer))
            lines.append(kept)
```

| Paso | Qué pasa |
|---|---|
| Tomamos los datos | `given` es un diccionario de cinco capas por los nombres de los parámetros, tal como las ha elegido la persona; una capa que no se ha dado figura en él como `None`. Los ajustes los lee el núcleo de tres archivos de la carpeta `config` |
| Comprobamos la entrada | el sistema de coordenadas está en metros; hay al menos una capa de líneas; el límite es exactamente un objeto; las partes vienen junto con el campo de los nombres; los intervalos de la matriz de urgencia y del archivo de intervalos son los mismos; en la carpeta de resultados no hay archivos con nuestros nombres |
| Seleccionamos | `in_run_crs` es una función dentro del método: una copia de la capa en el sistema de coordenadas de la ejecución, con el mismo nombre. De cada capa de líneas se quitan los conductores de las subestaciones, y el número de los quitados se guarda |

La carpeta de resultados la crea el propio algoritmo, y los archivos que ya existen no los toca nunca: si en la carpeta ya hay aunque sea un archivo con el nombre de un resultado, la ejecución se detiene. El resultado de una ejecución anterior no se puede sobrescribir por error.

La cuarta parte es el cálculo y la comprobación del resultado. La sangría es de ocho espacios:

```python
        # Calculate
        try:
            feedback.pushInfo("distance and band")
            layer = processing.run("linereach:distances", {
                "BUILDINGS": buildings, "LINES": lines, "CRS": crs, "NOTE": note,
                "OUTPUT": "memory:", "REPORT": "TEMPORARY_OUTPUT"})["OUTPUT"]
            feedback.setProgress(15)
            feedback.pushInfo("travel time")
            layer, time_numbers = results.travel_times(
                layer, boundary, given["ROADS"], given["STATIONS"], service, margin_m, speeds)
            feedback.setProgress(60)
            feedback.pushInfo("urgency class and line sections")
            layer, sections, urgency_numbers = results.urgency_and_sections(
                layer, lines, section_m, bands, urgency, dwellings_field)
            feedback.setProgress(75)
            feedback.pushInfo("grid")
            grid, grid_numbers = results.grid(layer, dwellings_field, CELL_M, GRID_CRS, MIN_BUILDINGS)
            table = None
            if given["SUBAREAS"] is not None:
                feedback.pushInfo("table by sub-area")
                table, table_numbers = results.table_by_subarea(
                    layer, in_run_crs(given["SUBAREAS"]), subarea_field, bands, dwellings_field, MIN_BUILDINGS)
            completeness = None
            if len(lines) > 1:
                feedback.pushInfo("completeness map")
                completeness, kilometres = results.completeness(lines, boundary, PIECE_M, TOLERANCE_M)
            feedback.setProgress(90)
        except ValueError as error:
            raise QgsProcessingException(str(error)) from None

        # Check the result
        if layer.featureCount() != given["BUILDINGS"].featureCount():
            raise QgsProcessingException(f"{layer.featureCount()} buildings in the result, {given['BUILDINGS'].featureCount()} given")
        by_class = urgency_numbers["by class"]
        classes = sorted(by_class)
        hidden = core.cells_to_hide({("all", number): by_class[number] for number in classes}, ["all"], classes, MIN_BUILDINGS)
        class_text = ", ".join(
            f"class {number}: not shown" if ("all", number) in hidden
            else f"class {number}: {by_class[number][0]} buildings, {by_class[number][1]} dwellings" for number in classes)
        band_counts = core.count_by_band([building["band"] for building in layer.getFeatures()])
        summary = [
            f"buildings: {layer.featureCount()}; by band: {dict(sorted(band_counts.items()))}",
            f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
            f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
            f"buildings with a travel time: {time_numbers['buildings with a travel time']}",
            f"urgency: {class_text}",
            f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
            f"{urgency_numbers['sections with buildings']} with buildings near them; "
            f"buildings near a line: {urgency_numbers['buildings near a line']}",
            f"grid: {grid_numbers['cells']} cells with residential buildings, {grid_numbers['cells shown']} shown",
        ]
        if table is not None:
            summary.append(f"table by sub-area: {table_numbers['rows']} rows, {table_numbers['hidden rows']} hidden")
        if completeness is not None:
            for source in [line.name() for line in lines]:
                row = {count: km for (name, count), km in kilometres.items() if name == source}
                summary.append(f"completeness, {source}: " + ", ".join(
                    f"on {count} of {len(lines)} layers {row[count]:.1f} km" for count in sorted(row, reverse=True)))
        for line in summary:
            feedback.pushInfo(line)
```

El cálculo son seis llamadas seguidas, y cada una recibe la capa de la anterior.

| Llamada | Qué devuelve |
|---|---|
| `processing.run("linereach:distances", ...)` | los edificios con la distancia, la fuente de la línea y el intervalo |
| `results.travel_times(...)` | los mismos edificios con el tiempo de llegada de día y de noche |
| `results.urgency_and_sections(...)` | los edificios con la clase y el tramo; la capa de tramos |
| `results.grid(...)` | la capa de la cuadrícula |
| `results.table_by_subarea(...)` | las filas de la tabla, si se han dado las partes del municipio |
| `results.completeness(...)` | el mapa de completitud, si hay más de una capa de líneas |

La primera llamada es un algoritmo que llama a otro algoritmo. La distancia y el intervalo ya los sabe calcular «Distance to power lines», y el algoritmo general lo lanza con la misma línea `processing.run` con la que lo lanzamos desde la consola. A esa ejecución no le hace falta su propio informe: `"REPORT": "TEMPORARY_OUTPUT"` lo manda a un archivo temporal.

`feedback.pushInfo` escribe una línea en la ventana de la ejecución, y `feedback.setProgress` mueve la barra.

Todo el cálculo está dentro de `try`. Las funciones del módulo de resultados, ante una entrada mala, se detienen con `ValueError`. El algoritmo atrapa ese error y lanza en su lugar `QgsProcessingException` con el mismo texto: la ventana de Processing muestra ese mensaje en una sola línea comprensible.

En la comprobación del resultado está la regla de las cifras pequeñas. El diccionario `by_class` de la función de urgencia guarda los edificios y las viviendas de cada clase, también de las clases con menos de cinco edificios. Esas cifras no van al informe de ejecución: `core.cells_to_hide` averigua qué ocultar, y en lugar de las cifras se escribe `not shown`. El informe se puede compartir.

En la línea sobre la longitud del tramo aparece `{section_m:g}`. La letra `g` en el formato imprime el número sin ceros de sobra: `500`, y no `500.0`.

La quinta parte es el guardado y el informe. La sangría es de ocho espacios:

```python
        # Save
        save_layer(layer, folder / "buildings.gpkg")
        save_layer(sections, folder / "sections.gpkg")
        save_layer(grid, folder / "grid.gpkg")
        for field in ["urgency", "dwellings"]:
            results.grid_raster(grid, field, CELL_M, NO_DATA, str(folder / f"grid_{field}.tif"))
        if table is not None:
            with open(folder / "table_by_subarea.csv", "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
                writer.writeheader()
                writer.writerows(table)
        if completeness is not None:
            save_layer(completeness, folder / "completeness.gpkg")
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"boundary: {describe_layer(given['BOUNDARY'], 1)}",
            f"buildings: {describe_layer(given['BUILDINGS'], given['BUILDINGS'].featureCount())}; dwellings field {dwellings_field}",
        ]
        report += [f"lines: {describe_layer(line, line.featureCount())}; "
                   f"conductors inside substations left out: {left_out[line.name()]}" for line in line_layers]
        report.append(f"roads: {describe_layer(given['ROADS'], given['ROADS'].featureCount())}")
        report.append(f"fire stations: {describe_layer(given['STATIONS'], given['STATIONS'].featureCount())}; service {service}")
        if given["SUBAREAS"] is not None:
            report.append(f"sub-areas: {describe_layer(given['SUBAREAS'], given['SUBAREAS'].featureCount())}; name field {subarea_field}")
        report.append(f"settings: margin {margin_m:g} m, line section {section_m:g} m, grid cell {CELL_M} m in {GRID_CRS}, "
                      f"numbers below {MIN_BUILDINGS} buildings not shown")
        report += [f"settings: config/{path.name}, SHA-256 {sha256_of(path)}" for path in [BANDS_FILE, SPEEDS_FILE, URGENCY_FILE]]
        report += [f"result: {line}" for line in summary]
        report.append(f"files: {[name for name in RESULT_FILES if (folder / name).exists()] + ['run_report.txt']}")
        report_path = folder / "run_report.txt"
        report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
        feedback.setProgress(100)
        return {"FOLDER": str(folder), "REPORT": str(report_path)}
```

Los seis resultados del pliego de condiciones van a la carpeta con nombres fijos:

| N.º | Resultado del pliego | Archivo |
|---|---|---|
| 1 | los edificios con la distancia, el intervalo, las viviendas, el tiempo y la clase | `buildings.gpkg`, capa `buildings` |
| 2 | los tramos de línea | `sections.gpkg`, capa `line_sections` |
| 3 | la tabla por partes del municipio | `table_by_subarea.csv` |
| 4 | la cuadrícula sin casas sueltas | `grid_urgency.tif`, `grid_dwellings.tif` y la capa `grid.gpkg` |
| 5 | el mapa de completitud de los datos de las líneas | `completeness.gpkg`, capa `line_completeness` |
| 6 | el informe de ejecución | `run_report.txt` |

El informe está hecho como el del algoritmo de distancias, solo que es más largo: la versión y la hora, cada capa de entrada con su archivo y su suma de comprobación, los ajustes, los tres archivos de ajustes con sus sumas, las líneas de resultados y la lista de archivos escritos.

El archivo tiene 247 líneas. Lo guardamos.

**En pocas palabras:** el algoritmo general recibe las capas de la persona, comprueba la entrada, llama al algoritmo de distancias y a cinco funciones del módulo de resultados, y escribe los seis resultados en la carpeta; se ejecuta en el hilo principal y no sobrescribe archivos ajenos.

## Pieza 8. La comprobación de lectura, las pruebas, la anotación, el archivo ZIP

**La comprobación de lectura.** En los dos archivos nuevos hay seiscientas líneas, pegadas por partes, y un solo espacio de más al principio de una línea hará que Python no pueda leer el archivo. Mejor enterarse ahora que desde la ventana de QGIS. Python tiene el módulo `py_compile`: lee el archivo igual que al importarlo, pero no ejecuta nada. En el terminal de VS Code, desde la carpeta `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m py_compile linereach_results.py linereach_municipality.py linereach_algorithm.py
```

La orden no dice nada si los tres archivos se pueden leer. Si no, nombra el archivo, el número de línea y el error, casi siempre `IndentationError`: entonces miramos la sangría de esa línea y comparamos la parte con la de la lección.

**Las pruebas.**

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

Las últimas líneas de la respuesta:

```
Ran 16 tests in 0.003s

OK
```

El núcleo no ha cambiado; sigue habiendo dieciséis pruebas.

**Lo anotamos en el historial.**

```
git status
```

En la respuesta hay un archivo modificado, `linereach_algorithm.py`, y dos nuevos: `linereach_municipality.py` y `linereach_results.py`.

```
git add linereach_algorithm.py linereach_results.py linereach_municipality.py
git commit -m "All results for one municipality in one algorithm; conductors inside substations left out"
git push
```

**El archivo ZIP.** Con la misma orden de antes, desde la carpeta `linereach`. El archivo ZIP anterior lo apartamos primero: en la carpeta de trabajo `linereach_lena/output` creamos la carpeta `archive` si no existe, arrastramos allí `linereach.zip` y le añadimos al nombre la fecha, por ejemplo `linereach_2026-12-28.zip`: sin la fecha, el siguiente traslado sobrescribiría este archivo. Después:

```
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

**En pocas palabras:** `py_compile` comprueba que los archivos se pueden leer; las pruebas han pasado; el código está anotado en un solo commit, y a partir de él se ha montado un archivo ZIP nuevo.

## Pieza 9. La instalación y una prueba del filtro

Instalamos el archivo ZIP nuevo encima del complemento anterior: **Plugins → Manage and Install Plugins… → Install from ZIP** → `linereach_lena/output/linereach.zip` → **Install Plugin** → **Yes**. QGIS sustituirá la carpeta del complemento. Cerramos la ventana Plugins.

En la consola de QGIS 4.4:

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances', 'linereach:municipality']
```

En el grupo hay dos algoritmos. Abrimos el segundo con un doble clic en el panel Processing Toolbox, **LineReach → All results for one municipality**: en la ventana hay catorce parámetros, desde el límite hasta la carpeta de resultados. No lo ejecutamos desde la ventana: la cerramos con el botón **Close**.

```{figure} ../images/ch10-03-municipality-dialog.png
:alt: La ventana del algoritmo All Results for One Municipality en QGIS 4.4, pestaña Parameters: los parámetros desde Municipality boundary hasta Area and data dates; debajo empieza el apartado Outputs, con la carpeta de resultados; a la derecha, la descripción del algoritmo
:width: 80%

La ventana del algoritmo All Results for One Municipality en QGIS 4.4, pestaña Parameters: los parámetros desde Municipality boundary hasta Area and data dates; debajo empieza el apartado Outputs, con la carpeta de resultados; a la derecha, la descripción del algoritmo.
```

**Una prueba del filtro.** En Lena no hay conductores de subestaciones en el mapa, y con nuestros datos el filtro no quitará nada. Si funciona, lo comprobamos con una capa de tres líneas inventadas: una normal, una barra colectora y una posición.

```python
import linereach
```

```python
results = linereach.linereach_results
```

```python
trial = QgsVectorLayer("LineString?crs=EPSG:25830&field=name:string(20)&field=other_tags:string(200)", "trial", "memory")
```

```python
tags = ['"power"=>"line"', '"line"=>"busbar","power"=>"line"', '"line"=>"bay","power"=>"line"']
```

```python
features = []
```

El bucle lo introducimos entero y pulsamos **Enter** otra vez en una línea vacía:

```python
for number, tag in enumerate(tags):
    feature = QgsFeature(trial.fields())
    feature.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(0, number), QgsPointXY(10, number)]))
    feature.setAttributes([f"line {number}", tag])
    features.append(feature)
```

```python
done = trial.dataProvider().addFeatures(features)
```

```python
trial.featureCount()
```

```
3
```

Tres líneas de diez metros, una encima de otra; `fromPolylineXY` construye una línea a partir de una lista de puntos. La expresión para esta capa:

```python
results.overhead_filter(trial)
```

```
'coalesce(hstore_to_map("other_tags")[\'line\'], \'\') NOT IN (\'busbar\', \'bay\')'
```

La consola muestra el texto entre comillas simples y por eso pone una barra invertida delante de las comillas que hay dentro; la expresión en sí es la que leímos en la pieza 2.

```python
kept, left_out = results.overhead_lines(trial)
```

```python
kept.featureCount(), left_out
```

```
(1, 2)
```

```python
[feature["name"] for feature in kept.getFeatures()]
```

```
['line 0']
```

Ha quedado una línea, la normal; se han quitado dos. Ahora, nuestras capas:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "lines_ideas", "parishes"]}
```

`layer_of` es un diccionario «nombre → capa del proyecto»: seis capas en una sola línea.

```python
results.overhead_filter(layer_of["lines_btn"])
```

```
''
```

La capa de la BTN no tiene ni el campo `line` ni el campo `other_tags`: la expresión está vacía.

```python
results.overhead_lines(layer_of["lines_osm"])[1]
```

```
0
```

De las 132 líneas de OpenStreetMap en Lena no se ha quitado ninguna. Las cifras de Lena no cambiarán por el filtro.

**En pocas palabras:** el archivo ZIP nuevo está instalado y en el grupo hay dos algoritmos; el filtro quita la barra colectora y la posición y deja la línea; en Lena no hay nada que quitar.

## Pieza 10. La ejecución en Lena

El algoritmo necesita dos capas que no están en el proyecto: las carreteras y los parques de bomberos. El script de tiempos las abría él mismo. Las abrimos con esas mismas líneas en la consola; al proyecto no las añadimos.

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
osm_lines.isValid()
```

```
True
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
stations.featureCount()
```

```
21
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
folder = home / "output" / "lena_0_4"
```

La ejecución. La línea es larga porque hay catorce parámetros; después de **Enter**, QGIS se quedará congelado alrededor de minuto y medio:

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": note, "FOLDER": str(folder)})
```

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

Ocho archivos: seis resultados, y de ellos la cuadrícula ocupa tres archivos. El informe:

```python
print((folder / "run_report.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.4.dev0, algorithm linereach:municipality
run: 2026-12-29T01:22:23+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
boundary: boundary, 1 features, file boundary.gpkg, SHA-256 ef40b6763ece3f126ffcbc2526438a808793e91a2a3df955aff1d135a724a334
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 6996b0c0078f930f5e487b904fd6ccbc58d02bd0dfccec38538b40447f77afa4; dwellings field numberOfDwellings
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659; conductors inside substations left out: 0
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659; conductors inside substations left out: 0
roads: osm_lines, features not counted, file asturias-latest.osm.pbf, SHA-256 de3596125e030686ad867f56065e668d8f038eae267aef0a519ce89e519d93f5
fire stations: fire_stations, 21 features, file fire_stations.csv, SHA-256 e3d209c8fb64d1a3ae759d626005b5497e2a1852a0f359063023a105695ccd26; service SEPA
sub-areas: parishes, 24 features, file parishes.gpkg, SHA-256 87b838df987629c7bbb1ea893e0ccc698e81b44f3b3cd8648bebea5abf8dd731; name field topo_ofi
settings: margin 20000 m, line section 500 m, grid cell 1000 m in EPSG:3035, numbers below 5 buildings not shown
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
settings: config/road_speeds.csv, SHA-256 e30a61f18014cb29e6e6c0fe69715ed11f3357e9e8e73e086114fe35911d4a61
settings: config/urgency_matrix.csv, SHA-256 020aec63c2ebfeeda4a9dfdcbbf2efbcb56af45d8e3f384cd4af590fa3497e80
result: buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
result: travel time: stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']; 22898 road segments, 296565 nodes, 584214 edges; buildings with a travel time: 4183
result: urgency: class 1: not shown, class 2: not shown, class 3: 184 buildings, 284 dwellings, class 4: 504 buildings, 584 dwellings, class 5: 3456 buildings, 7287 dwellings
result: line sections: 1011 of at most 500 m, 219 with buildings near them; buildings near a line: 1573
result: grid: 97 cells with residential buildings, 79 shown
result: table by sub-area: 125 rows, 55 hidden
result: completeness, lines_btn: on 2 of 2 layers 175.1 km, on 1 of 2 layers 27.4 km
result: completeness, lines_osm: on 2 of 2 layers 176.4 km, on 1 of 2 layers 28.8 km
files: ['buildings.gpkg', 'sections.gpkg', 'grid.gpkg', 'grid_urgency.tif', 'grid_dwellings.tif', 'table_by_subarea.csv', 'completeness.gpkg', 'run_report.txt']
```

La línea `run` es distinta en cada ejecución. Leemos el informe por partes.

Las entradas. De cada capa se nombran el archivo y su suma de comprobación; en las carreteras, en lugar del número de objetos aparece `features not counted`, y en los parques de bomberos se nombra un archivo CSV: es el tercer cambio de la pieza 6. En las dos capas de líneas aparece `conductors inside substations left out: 0`.

Los resultados. 4183 edificios; por intervalos, 53, 175, 395, 950 y 2610. Tres parques del SEPA de día, y los mismos de noche; hay tiempo para los 4183 edificios. Las clases 1 y 2 no se muestran; en la clase 3 hay 184 edificios y 284 viviendas. 1011 tramos, y 219 de ellos tienen casas cerca; casas junto a las líneas, 1573. En la cuadrícula hay 97 celdas, y se muestran 79. En la tabla hay 125 filas, y 55 están ocultas. Todas estas cifras ya las habíamos obtenido con los scripts, una por una.

Las líneas `completeness` son nuevas: el script de completitud comparaba tres mapas, y la ejecución ha calculado con las dos capas de líneas que le hemos dado. En los dos mapas a la vez hay 175,1 km de líneas de la BTN y 176,4 km de líneas de OpenStreetMap; solo en el suyo, 27,4 y 28,8 km.

**En pocas palabras:** una sola ejecución ha escrito en la carpeta los seis resultados y el informe; las cifras del informe coinciden con los resultados de los scripts.

## Comprobamos el resultado por una segunda vía

Que coincidan los totales todavía no quiere decir que haya coincidido cada edificio. Comparamos los resultados del complemento con los de los scripts objeto por objeto. Los scripts son un cálculo independiente: se escribieron antes y uno por uno.

**Los edificios.** La capa nueva y la capa de urgencia de los edificios `buildings_urgency` del proyecto:

```python
new = QgsVectorLayer(f"{folder / 'buildings.gpkg'}|layername=buildings", "new_buildings", "ogr")
```

```python
new.featureCount()
```

```
4183
```

```python
old = project.mapLayersByName("buildings_urgency")[0]
```

```python
by_id = {f["localId"]: f for f in old.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

Para comparar, la referencia catastral sí sirve: está en las dos capas. La distancia:

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in new.getFeatures())
```

```
0.004999104114972397
```

Medio centímetro: el script guardaba la distancia con dos decimales. El intervalo:

```python
sum(1 for f in new.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

El tiempo de día y de noche:

```python
max(abs(f["minutes_day"] - by_id[f["localId"]]["minutes_day"]) for f in new.getFeatures())
```

```
0.0
```

```python
max(abs(f["minutes_night"] - by_id[f["localId"]]["minutes_night"]) for f in new.getFeatures())
```

```
0.0
```

La clase de urgencia y el número del tramo:

```python
sum(1 for f in new.getFeatures() if f["urgency"] != by_id[f["localId"]]["urgency"])
```

```
0
```

```python
sum(1 for f in new.getFeatures() if f["section"] != by_id[f["localId"]]["section"])
```

```
0
```

**Los tramos.** Por el número del tramo comparamos el número de casas, de viviendas y la clase:

```python
new_sections = QgsVectorLayer(f"{folder / 'sections.gpkg'}|layername=line_sections", "new_sections", "ogr")
```

```python
old_sections = {f["section"]: f for f in project.mapLayersByName("line_sections")[0].getFeatures()}
```

```python
new_sections.featureCount(), len(old_sections)
```

```
(1011, 1011)
```

```python
sum(1 for f in new_sections.getFeatures() if [f["buildings"], f["dwellings"], f["urgency"]] != [old_sections[f["section"]][name] for name in ["buildings", "dwellings", "urgency"]])
```

```
0
```

**La cuadrícula.** Por el código de la celda:

```python
new_grid = QgsVectorLayer(f"{folder / 'grid.gpkg'}|layername=grid_1km", "new_grid", "ogr")
```

```python
old_grid = {f["cell"]: f for f in project.mapLayersByName("grid_1km")[0].getFeatures()}
```

```python
new_grid.featureCount(), len(old_grid)
```

```
(97, 97)
```

```python
sum(1 for f in new_grid.getFeatures() if [f["buildings"], f["dwellings"], f["urgency"]] != [old_grid[f["cell"]][name] for name in ["buildings", "dwellings", "urgency"]])
```

```
0
```

```python
raster = QgsRasterLayer(str(folder / "grid_urgency.tif"), "new_urgency")
```

```python
raster.width(), raster.height(), raster.crs().authid()
```

```
(17, 23, 'EPSG:3035')
```

**La tabla.** Leemos los dos archivos CSV como listas de filas; después de cada bloque `with`, **Enter** en una línea vacía:

```python
import csv
```

```python
with open(folder / "table_by_subarea.csv", encoding="utf-8", newline="") as f:
    new_rows = list(csv.DictReader(f))
```

```python
with open(home / "output" / "table_by_parish.csv", encoding="utf-8", newline="") as f:
    old_rows = list(csv.DictReader(f))
```

```python
len(new_rows), len(old_rows)
```

```
(125, 125)
```

```python
new_rows[2]
```

```
{'sub_area': 'CABEZÓN', 'band': '3', 'band_label': 'close', 'buildings': '9', 'dwellings': '9', 'hidden': 'no'}
```

La clave de la comparación es el nombre de la parroquia y el intervalo. La fila «fuera de todas las parroquias» se llamaba en la tabla antigua `outside every parish`, y en la nueva `outside every sub-area`; `replace` convierte una en la otra:

```python
old_cells = {(row["parish"].replace("parish", "sub-area"), row["band"]): [row["buildings"], row["dwellings"], row["hidden"]] for row in old_rows}
```

```python
sum(1 for row in new_rows if old_cells[(row["sub_area"], row["band"])] != [row["buildings"], row["dwellings"], row["hidden"]])
```

```
0
```

**La completitud.** La ejecución ha calculado con dos mapas y el script con tres, así que no se pueden comparar directamente. Pero la función se puede llamar también por separado, con tres capas, como hacía el script; hay que esperar alrededor de un minuto:

```python
three = [layer_of["lines_btn"], layer_of["lines_osm"], layer_of["lines_ideas"]]
```

```python
layer, kilometres = results.completeness(three, layer_of["boundary"], 10, 10)
```

```python
layer.featureCount()
```

```
63605
```

```python
{key: round(value, 1) for key, value in sorted(kilometres.items())}
```

```
{('lines_btn', 1): 10.5, ('lines_btn', 2): 41.2, ('lines_btn', 3): 150.8, ('lines_ideas', 1): 47.1, ('lines_ideas', 2): 28.6, ('lines_ideas', 3): 150.7, ('lines_osm', 1): 18.0, ('lines_osm', 2): 35.7, ('lines_osm', 3): 151.5}
```

63 605 trozos y los mismos kilómetros que en el script de completitud: de la BTN, en los tres mapas, 150,8 km; en dos, 41,2; solo en el suyo, 10,5.

Ni una sola diferencia en ninguno de los cinco resultados. El traslado no ha cambiado el cálculo.

## Pieza 11. QGIS 3.44

El mismo archivo ZIP y la misma ejecución en la segunda versión. QGIS 4.4 no lo cerramos.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS 3.44 | **Plugins → Manage and Install Plugins… → Installed** → el complemento **Processing** tiene la casilla marcada; si no la tiene, la marcamos | Processing está activado |
| 2 | la misma ventana | **Install from ZIP** → el mismo `linereach.zip` → **Install Plugin** → **Yes** | durante unos segundos aparece el mensaje **Plugin installed successfully** |
| 3 | la ventana Plugins | **Close** | la ventana se ha cerrado |
| 4 | QGIS 3.44 | **Project → Open…** → `linereach_lena.qgz` | se ha abierto el mismo proyecto; en 3.44 no lo guardaremos |
| 5 | QGIS 3.44 | **Plugins → Python Console** | se ha abierto la consola de Python de QGIS 3.44 |

```{figure} ../images/ch10-03-qgis344-plugin-installed.png
:alt: La ventana Plugins de QGIS 3.44, página Install from ZIP, justo después de la instalación: la línea verde Plugin installed successfully
:width: 80%

La ventana Plugins de QGIS 3.44, página Install from ZIP, justo después de la instalación: la línea verde Plugin installed successfully.
```

El primer paso hace falta por esto. Los algoritmos con el prefijo `native:` vienen incorporados en el propio QGIS. Los algoritmos `gdal:`, y entre ellos `gdal:rasterize`, con el que escribimos los ráster de la cuadrícula, los trae el complemento Processing. Si está desactivado, el cálculo llegará casi hasta el final, escribirá tres capas y se detendrá en el primer ráster.

En la consola de QGIS 3.44:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances', 'linereach:municipality']
```

Las mismas líneas que en QGIS 4.4, solo que la carpeta es otra:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
```

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
folder = home / "output" / "lena_0_4_qgis344"
```

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": note, "FOLDER": str(folder)})
```

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

Cerramos QGIS 3.44: **QGIS → Quit QGIS** en macOS, **Project → Exit QGIS** en Windows y Linux; no guardamos el proyecto.

Volvemos a la consola de QGIS 4.4. Allí `folder` sigue siendo `lena_0_4`.

```python
folder_344 = home / "output" / "lena_0_4_qgis344"
```

```python
report_44 = (folder / "run_report.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344 = (folder_344 / "run_report.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

En los informes solo son distintas la hora y la versión de QGIS. Los edificios, por diez campos a la vez:

```python
other = QgsVectorLayer(f"{folder_344 / 'buildings.gpkg'}|layername=buildings", "buildings_qgis344", "ogr")
```

```python
by_id = {f["localId"]: f for f in other.getFeatures()}
```

```python
names = ["distance_m", "line_source", "band", "minutes_day", "station_day", "minutes_night", "station_night", "access_m", "urgency", "section"]
```

```python
sum(1 for f in new.getFeatures() if [f[name] for name in names] != [by_id[f["localId"]][name] for name in names])
```

```
0
```

La tabla, el archivo entero:

```python
(folder / "table_by_subarea.csv").read_text(encoding="utf-8") == (folder_344 / "table_by_subarea.csv").read_text(encoding="utf-8")
```

```
True
```

**En pocas palabras:** en QGIS 3.44, el mismo archivo ZIP ha dado el mismo informe, los mismos valores en los 4183 edificios y la misma tabla.

## Versión 0.4

Una sola ejecución del complemento da los seis resultados del pliego de condiciones, en dos versiones de QGIS, con las mismas cifras. Esta es la versión 0.4.

**Cambios: el archivo de descripción del complemento.** Abrimos `linereach/metadata.txt`. Hay dos cambios.

*Para qué.* La descripción habla solo de la distancia, y el complemento sabe hacer más; el número de versión deja de estar «en marcha».

*Dónde.* La línea que empieza por `about=` y la línea `version=`.

Antes, el comienzo de la línea `about`:

```ini
about=For one municipality: the distance from every residential building to the nearest overhead power line, the distance band and a run report. Everything that depends on the place is an input.
```

Después:

```ini
about=For one municipality, in one run: residential buildings with the distance to the nearest overhead power line, the travel time of a fire engine and an urgency class; line sections with the buildings near them; a table by sub-area; a 1 km grid with no individual buildings; a completeness map of the line data; a run report. Everything that depends on the place is an input.
```

*Qué ha cambiado.* La primera frase de la línea. La segunda frase, `Everything that depends on the place is an input.`, y la tercera, sobre las consecuencias y la probabilidad, se quedan como estaban; sigue siendo una sola línea.

Antes:

```ini
version=0.4.dev0
```

Después:

```ini
version=0.4
```

**Cambios: el README.** Abrimos `linereach/README.md`. Hay tres cambios.

**La primera: dos archivos de ajustes.**

*Para qué.* En la carpeta `config` hay cuatro archivos, y en la tabla figuran dos.

*Dónde.* La tabla de archivos, bajo la fila `config/road_speeds.csv`.

Antes:

```markdown
| `config/road_speeds.csv` | road speeds |
```

Después:

```markdown
| `config/road_speeds.csv` | road speeds |
| `config/urgency_matrix.csv` | urgency matrix: distance band and travel-time band give the urgency class |
| `config/checks.csv` | settings of the checks: sample sizes, thresholds and seeds |
```

**La segunda: dos módulos nuevos.**

*Dónde.* La misma tabla, entre las filas `linereach_algorithm.py` y `linereach_plugin.py`.

Antes:

```markdown
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
```

Después:

```markdown
| `linereach_results.py` | the results: one function for each calculation that works with layers |
| `linereach_municipality.py` | the Processing algorithm "All results for one municipality" |
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
```

**La tercera: la línea sobre la versión.**

*Dónde.* El apartado `## Status`, su único párrafo.

Antes, en nuestro caso:

```markdown
Version 0.3 is complete (27 December 2026, `CHANGELOG.md`): distance, band, travel time and urgency class for every residential building, and line sections with the buildings near them. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Después:

```markdown
Version 0.4 is complete (<date>, `CHANGELOG.md`): all six outputs of the specification for one municipality in one run of the plugin, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

En lugar de `<date>`, el día en que se hizo la comparación; en nuestro caso, `29 December 2026`.

**Cambios: el registro de cambios.** Abrimos `linereach/CHANGELOG.md`.

*Dónde.* Bajo el título `# Changelog`, antes del apartado `## 0.3`. Pegamos el apartado nuevo; después de él, una línea vacía.

```markdown
## 0.4, <date>

The fourth version. It is not a release. The tool is a QGIS plugin, installed from a ZIP file in QGIS 3.44 and 4.x. One algorithm, "All results for one municipality", gives all six outputs of the specification in one run: the buildings with distance, band, travel time and urgency class; the line sections; the table by sub-area; the grid of zones with no individual buildings, as a layer and as two rasters; the completeness map of the line data; the run report. Lines that OpenStreetMap tags as conductors inside substations (`line=busbar`, `line=bay`) are left out and counted in the run report. The version of the tool is written in one place, `metadata.txt`. For Lena the run gives the same numbers as the separate calculations before it, in both versions of QGIS.
```

Guardamos los tres archivos.

**Lo anotamos en el historial y montamos el archivo ZIP de la versión.**

```
git add metadata.txt README.md CHANGELOG.md
git commit -m "Version 0.4: all six outputs in one run of the plugin"
git push
```

El archivo ZIP del paso anterior lo volvemos a apartar en `output/archive`, también con la fecha en el nombre; montamos uno nuevo con la misma orden `git archive` y lo instalamos en QGIS 4.4 con **Install from ZIP**. En la consola de QGIS 4.4:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4'
```

```python
[algorithm.displayName() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['Distance to power lines', 'All results for one municipality']
```

El complemento de la versión 0.4 está instalado. Los informes de las carpetas de resultados están escritos con la versión `0.4.dev0`, y así tiene que ser: la versión se declara después de la comprobación, no antes.

## Qué mostramos y qué no

La carpeta de resultados se queda con quien ha ejecutado la herramienta: en `buildings.gpkg`, cada fila es una casa concreta. Hacia fuera salen la cuadrícula, la tabla con las cifras pequeñas ocultas y el mapa de completitud. El informe de ejecución también se puede mostrar: las cifras de las clases con menos de cinco edificios no aparecen en él.

## Dato curioso

El nombre `layername=lines`, en la línea con la que abrimos las carreteras, no es casual. La descarga de OpenStreetMap en formato `.osm.pbf` es un solo archivo, pero QGIS ve en él cinco capas: `points`, `lines`, `multilinestrings`, `multipolygons` y `other_relations`. Las carreteras, los ríos, los ferrocarriles y las líneas eléctricas están en una misma capa, `lines`, y solo se distinguen por las etiquetas. Por eso esa misma capa se la hemos dado al algoritmo como carreteras, y de ella misma sacamos en su día las líneas `power=line`.

## Secretos del programador

**La función no sabe dónde está.** Dentro de la función no hay ni nombre de capa, ni ruta de archivo, ni nombre de campo: todo ha llegado como argumentos. Una función así se puede llamar en cualquier municipio y comprobar por separado, como hemos llamado `completeness` con tres mapas.

**Un traslado se comprueba comparando.** El resultado antiguo es la mejor comprobación del código nuevo: si después del traslado no ha cambiado nada en los 4183 edificios, el traslado está bien hecho. Por eso los scripts y sus resultados no los quitamos.

**Lo que se repite se saca a una función auxiliar.** `add_field` y `fill_fields` han sustituido a una veintena de llamadas iguales. Un error en una de esas llamadas ahora solo se puede cometer en un sitio.

**No sobrescribir nada.** El algoritmo escribe solo archivos nuevos y se detiene si el nombre está ocupado. Perder el resultado de una ejecución anterior cuesta más que dar una carpeta nueva.

**Primero leer, después instalar.** `py_compile` encuentra en un segundo lo que, si no, aparecería después del commit, del archivo ZIP y de la instalación.

## Términos nuevos

| Término | Qué es |
|---|---|
| módulo de resultados, `linereach_results.py` | las funciones de cálculo que trabajan con capas |
| módulo del algoritmo general, `linereach_municipality.py` | el algoritmo «All results for one municipality» |
| carpeta de resultados | la carpeta en la que una ejecución escribe los seis resultados y el informe |
| conductores dentro de las subestaciones | líneas de OpenStreetMap con la etiqueta `line=busbar` o `line=bay`; no entran en el cálculo |
| `coalesce` | función de expresiones de QGIS: el primer valor no vacío de los dados |
| función dentro de otra función | una función auxiliar que solo se ve allí donde está escrita y que ve los nombres de la función de fuera |
| `decodeUri` | método de QGIS: descompone la fuente de una capa en sus partes; la ruta del archivo está bajo la clave `"path"` |
| `NoThreading` | bandera del algoritmo: ejecutarlo solo en el hilo principal del programa |
| parámetro de capa, de campo, numérico, de carpeta | las clases `QgsProcessingParameterVectorLayer`, `...Field`, `...Number` y `...FolderDestination` |
| `py_compile` | módulo de Python: comprobar que un archivo se puede leer, sin ejecutarlo |
| importación circular | dos módulos se importan el uno al otro en sus cabeceras, y ninguno de los dos se puede leer hasta el final |

## Si algo falla

**`IndentationError` o `SyntaxError` de `py_compile`**: en la línea indicada sobra o falta sangría. Casi siempre es la primera línea de una parte pegada: al pegarla, el cursor no estaba en la primera columna y la línea recibió la sangría dos veces. Compare el comienzo de la parte con el de la lección.

**El complemento no se activa, y la última línea del mensaje es `ModuleNotFoundError: No module named 'linereach.linereach_results'` (o `linereach.linereach_municipality`)**: el archivo nuevo no está anotado en el historial y no ha entrado en el archivo ZIP. Compruébelo con `git status`.

**`ImportError: cannot import name ... (most likely due to a circular import)`**: la línea `from .linereach_municipality import Municipality` está en la cabecera del módulo del algoritmo, y no dentro del método `loadAlgorithms`.

**`QgsProcessingException: ... already holds [...]: give an empty folder`**: en la carpeta de resultados han quedado archivos de una ejecución anterior. Aparte la carpeta en `output/archive` o dé otro nombre a la carpeta.

**`QgsProcessingException: no station of SEPA within 20.0 km of the boundary`**: en la tabla de parques no hay parques de ese servicio cerca del municipio, o el nombre del servicio está escrito de otra manera que en el campo `service`.

**`QgsProcessingException: the boundary has 0 features, expected exactly 1`**: la capa del límite está vacía o tiene varios polígonos.

**`IndexError: list index out of range` al comparar**: en el proyecto falta la capa con el resultado de un script. Añádala desde el archivo `output/buildings.gpkg`, `output/sections.gpkg` u `output/grid.gpkg`.

**`NameError: name 'project' is not defined`** (o `home`, `layer_of`, `folder`, `new`): se cerró la consola o QGIS, y los nombres se han perdido. Vuelva a introducir la línea en la que apareció ese nombre.

**En el grupo LineReach hay un solo algoritmo**: QGIS ejecuta la copia anterior del complemento. La orden `git archive` toma los archivos de la última anotación del historial, no de la carpeta: si el archivo ZIP se montó antes de `git commit`, contiene el complemento anterior. Compruébelo con `git status`, anote los cambios, vuelva a montar el archivo ZIP e instálelo.

**`QgsProcessingException: Error: Algorithm gdal:rasterize not found`**: el complemento Processing está desactivado, y los algoritmos `gdal:` los trae él. Para entonces el cálculo ya ha escrito tres capas. Active Processing en la ventana Plugins, aparte en `output/archive` la carpeta de resultados con los tres archivos y vuelva a ejecutar.

## Sus datos

- En el informe de ejecución, para cada capa de entrada figura su archivo; también para las carreteras y para la tabla de parques.
- Cada cifra de las líneas `result` ya la ha visto usted en los resultados de sus scripts.
- Las cinco comparaciones con las capas de los scripts dan cero diferencias; la distancia difiere como mucho medio centímetro.
- Las dos versiones de QGIS han dado el mismo informe, salvo las líneas `run` y `QGIS`.

## Tres preguntas para pensar

1. ¿Por qué las funciones del módulo de resultados distinguen los edificios por `feature.id()` y no por `localId`, si la comparación con los scripts la hemos hecho por `localId`?

:::{dropdown} Respuesta
`localId` es un campo del Catastro español; los edificios de otra fuente no lo tienen, y la herramienta tiene que funcionar con cualquier capa. `id()` lo tiene un objeto de cualquier capa. Para comparar dos resultados sobre los mismos edificios de Lena, `localId` sí sirve: está en las dos capas y no depende del orden de los objetos.
:::

2. ¿Qué pasará si se ejecuta el algoritmo una segunda vez con la misma carpeta de resultados?

:::{dropdown} Respuesta
La ejecución se detendrá en la comprobación de la entrada, con un mensaje que dice que la carpeta ya contiene archivos de resultados. El algoritmo escribe solo archivos nuevos y no sobrescribe nada.
:::

3. ¿Para qué el valor de la etiqueta va envuelto en `coalesce(..., '')`?

:::{dropdown} Respuesta
Una línea normal no tiene la etiqueta `line`, el valor está vacío, y comparar un valor vacío con una lista no da ni «sí» ni «no». Esa línea no pasaría el filtro y se caería del cálculo. `coalesce` pone en lugar del valor vacío un texto vacío, y ese texto seguro que no es ni `busbar` ni `bay`.
:::

## Tres ejercicios

1. En una capa de líneas preparada a mano, la etiqueta está en un campo normal, `line`. ¿Qué expresión construirá `overhead_filter` para ella? Compruébelo con una capa vacía en memoria.

:::{dropdown} Respuesta
Una capa sin objetos, pero con el campo `line`:

```python
by_hand = QgsVectorLayer("LineString?crs=EPSG:25830&field=name:string(20)&field=line:string(20)", "by_hand", "memory")
```

```python
results.overhead_filter(by_hand)
```

```
'coalesce("line", \'\') NOT IN (\'busbar\', \'bay\')'
```

El campo se nombra directamente, sin `hstore_to_map`.
:::

2. ¿En cuántas celdas de la cuadrícula nueva la clase más urgente es la tercera?

:::{dropdown} Respuesta
Una suma con condición sobre la capa `new_grid`:

```python
sum(1 for f in new_grid.getFeatures() if f["urgency"] == 3)
```

```
24
```
:::

3. ¿Cuántas filas de la tabla nueva están ocultas, y cuántas partes del municipio distintas hay en la tabla?

:::{dropdown} Respuesta
Sobre la lista de filas `new_rows`:

```python
sum(1 for row in new_rows if row["hidden"] == "yes")
```

```
55
```

```python
len({row["sub_area"] for row in new_rows})
```

```
25
```

55 filas ocultas: la misma cifra que en el informe de ejecución. Partes hay 25: veinticuatro parroquias y la fila «fuera de todas las parroquias».
:::

## Notas y fuentes

1. LineReach: pliego de condiciones `docs/SPEC.md` (apartado 3, todo lo que depende del lugar llega como entrada; apartado 5, los seis resultados; apartado 9, la aceptación), plan de versiones `docs/ROADMAP.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach: supuestos `docs/ASSUMPTIONS.md`, A4: las líneas `line=busbar` y `line=bay` son conductores dentro de las subestaciones y se excluyen.
3. Administración del Principado de Asturias, Unidades Administrativas, 2026 (Origen de los datos: Administración del Principado de Asturias, CC BY 4.0).
4. Dirección General del Catastro, INSPIRE Buildings, Lena, edición del 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
5. Instituto Geográfico Nacional, BTN, tema «Energia», edición del 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
6. OpenStreetMap, descarga de Geofabrik para Asturias, datos hasta el 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
7. QGIS Documentation, User Manual, «List of functions»: `coalesce` devuelve el primer valor de la lista que no es NULL. Consultada el 28.12.2026. <https://docs.qgis.org/latest/en/docs/user_manual/expressions/functions_list.html>
8. QGIS 4.4.0, la documentación de PyQGIS incorporada, leída el 28.12.2026: `QgsProviderRegistry.decodeUri` (las partes de la fuente de una capa, la clave `path`), `Qgis.ProcessingAlgorithmFlag.NoThreading` (el algoritmo no se puede ejecutar en un hilo en segundo plano), `QgsProcessingParameterFolderDestination`.
9. Las respuestas las obtuvimos el 28 y el 29.12.2026: la consola, en QGIS 4.4.0 y QGIS 3.44.16 (macOS); la comprobación de lectura y las pruebas, con el Python de QGIS 4.4.0 en el terminal de VS Code.
