---
title: "La distancia de la pared del edificio a la línea"
---

## Dónde lo dejamos

Ya tenemos todas las piezas con las que se forma la respuesta de la herramienta. La capa de edificios residenciales de Lena: 4183 edificios con su número de viviendas. La capa de líneas BTN: 57 líneas, cada una con el código de su clase de tensión en el campo `tensi_0710`. La capa de líneas OSM: 132 líneas, con la tensión como texto en el campo `voltage`. La capa de parroquias con sus totales. Todas las capas están en EPSG:25830, en metros.

Falta la cifra principal: a qué distancia está cada edificio de la línea. Las reglas con las que la medimos están escritas en el pliego de condiciones desde hace tiempo:

- desde la pared del edificio, es decir, desde el contorno del edificio, y no desde su centro;
- hasta la línea del mapa, es decir, hasta el eje de la línea, y no hasta el conductor exterior (supuesto A2);
- si hay dos mapas, tomamos la línea más cercana de cualquiera de ellos y anotamos de qué mapa es y de qué clase de tensión.

Hoy calculamos esa distancia para cada edificio residencial.

Los archivos y las capas de la lección. Dos nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `residential_buildings` | **capa de edificios residenciales** | los edificios residenciales de Lena con su número de viviendas |
| capas `lines_btn`, `lines_osm` | **capa de líneas BTN**, **capa de líneas OSM** | las líneas de los dos mapas en la zona de 1 km, del archivo de líneas `output/lines.gpkg` |
| `scripts/linereach_core.py` | **núcleo** | nuestras reglas en Python puro; hoy nos hacen falta de él `parse_voltage` y `voltage_class` |
| `scripts/06_01_distance.py` | **script de distancias** | script nuevo: calcula la distancia de cada edificio residencial a la línea más cercana y la guarda |
| capa `buildings_distance` | **capa de distancias** | capa nueva en el archivo de edificios `output/buildings.gpkg`: los edificios residenciales con la distancia, el mapa y la clase de la línea más cercana |

## Preparación: tres capas

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [5]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta `residential_buildings`, `lines_btn` y `lines_osm`. Si falta alguna, abrimos en el editor el script que la hace, pulsamos **Run Script** y guardamos el proyecto. Para `residential_buildings` es el script de edificios `scripts/05_08_buildings.py`; para `lines_btn`, el script de líneas BTN `scripts/05_01_lines_btn.py`; para `lines_osm`, el script de líneas OSM `scripts/05_02_lines_osm.py`.

Tomamos las tres capas por su nombre:

```python
buildings = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

Y preguntamos a cada una su número de objetos y su sistema de referencia de coordenadas:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [buildings, lines_btn, lines_osm]]
```

```
[('residential_buildings', 4183, 'EPSG:25830'), ('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

Las tres están en EPSG:25830: las distancias saldrán en metros.

## Qué queremos saber

Para cada edificio residencial: la distancia de su pared a la línea más cercana, de qué mapa es esa línea y de qué clase de tensión es.

La idea de la lección:

```
one building
   |
   |-- nearest BTN line (spatial index)  -> distance_btn, class from tensi_0710
   |-- nearest OSM line (spatial index)  -> distance_osm, class from voltage
   |
   v
the smaller distance wins  ->  distance_m, line_source, voltage_class  ->  three new fields
```

Paso a paso:

1. **Un edificio, una línea.** Qué significa «la distancia desde la pared» para el contorno de un edificio y una línea.
2. **La línea más cercana.** La encuentra el índice espacial, uno por cada mapa.
3. **La clase de la línea.** En la BTN está anotada; en OpenStreetMap hay que obtenerla a partir del texto de la tensión.
4. **Todos los edificios.** El mismo cálculo en un bucle, y las respuestas, a un diccionario.
5. **Las respuestas, a los campos de la capa.** Tres campos nuevos y la escritura en ellos.

La habilidad nueva de la lección es la distancia de cada objeto de una capa al objeto más cercano de otra capa, con los campos de ese objeto más cercano. El código pertenece a la capa de QGIS. Del núcleo tomamos las reglas ya hechas de las clases de tensión.

La comprobación de la lección: otra herramienta de QGIS, `native:joinbynearest`, calcula las mismas distancias a su manera, y coinciden con las nuestras.

## Datos de partida

No hay datos nuevos: trabajamos con la capa de edificios residenciales (catastro, edición del 21.08.2026), la capa de líneas BTN (edición del 26.06.2026) y la capa de líneas OSM (datos hasta el 13.12.2026), todas en EPSG:25830. Las atribuciones:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
```

## Pieza 1. La distancia desde la pared

Tomamos el primer edificio residencial de la capa:

```python
first = next(buildings.getFeatures())
```

```python
first["numberOfDwellings"], QgsWkbTypes.displayString(first.geometry().wkbType())
```

```
(2, 'MultiPolygon')
```

Un edificio con dos viviendas; el contorno es un polígono multiparte. ¿Cómo se mide, en general, la distancia de un polígono a una línea?

El método de geometría `distance` responde con la distancia mínima entre dos geometrías: de todos los pares «un punto de una, un punto de la otra», toma el más próximo [2]. En el contorno de un edificio, el punto más cercano a la línea está siempre en su borde, es decir, en la pared. Por eso, `distance` desde el contorno es justamente la distancia desde la pared. Y si la línea del mapa pasa directamente por encima del contorno, las dos geometrías tienen un punto común, y la distancia es cero.

```
        line
  ------------------------------
            ^
            | distance = from the nearest point of the wall
     +------+------+
     |             |
     |   building  |
     |      x      |   x: centre, farther away
     +-------------+
```

Para comparar la distancia desde la pared y desde el centro en un edificio de verdad, hace falta la línea más cercana a él. La encontramos con un índice espacial. Es un catálogo de cajas, los rectángulos envolventes de las líneas: con él, la línea más cercana se encuentra sin recorrer todas las líneas una tras otra. Con la opción `FlagStoreFeatureGeometries`, el índice guarda también las propias líneas, así que mide la distancia hasta la línea de verdad, y no hasta su caja. El índice lo construimos por separado para cada mapa.

Guardamos la opción en una variable para no repetir el nombre largo:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

El índice de las líneas BTN:

```python
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=flags)
```

El índice de las líneas OSM:

```python
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=flags)
```

`QgsSpatialIndex` es Qgs (QGIS) + Spatial Index, índice espacial; `lines_btn.getFeatures()` le entrega todas las líneas de la capa.

La línea BTN más cercana al primer edificio. El método `nearestNeighbor` («vecino más próximo») recibe la geometría y cuántos vecinos hacen falta, y responde con una lista de números de líneas:

```python
index_btn.nearestNeighbor(first.geometry(), 1)
```

```
[57]
```

La línea número 57. La distancia del edificio a ella. `index_btn.geometry(57)` saca del índice la geometría de esa línea:

```python
index_btn.geometry(57).distance(first.geometry())
```

```
62.8530476112149
```

62,9 metros. Ahora, la línea de OpenStreetMap más cercana:

```python
index_osm.nearestNeighbor(first.geometry(), 1)
```

```
[118]
```

```python
index_osm.geometry(118).distance(first.geometry())
```

```
15.697937471936324
```

15,7 metros. ¿Y si midiéramos desde el centro del edificio? `centroid()` da el centro del contorno, un punto:

```python
first.geometry().centroid().distance(index_osm.geometry(118))
```

```
21.97098703088268
```

22,0 metros desde el centro frente a 15,7 desde la pared. Incluso en una casa pequeña, la diferencia pasa de seis metros, y en un edificio largo llega a ser varias veces mayor. Por eso medimos desde la pared.

¿Qué líneas son estas? A la línea BTN le preguntamos el código de la clase, y a la de OpenStreetMap, el tipo de línea y el texto de la tensión. `getFeature(número)` toma un objeto de la capa por su número:

```python
lines_btn.getFeature(57)["tensi_0710"], lines_osm.getFeature(118)["power"], lines_osm.getFeature(118)["voltage"]
```

```
('04', 'minor_line', '13200')
```

Según la BTN, la línea más cercana al edificio es de 400 kV, a 63 metros. Según OpenStreetMap, una pequeña línea de distribución de 13,2 kV (`minor_line`), a 16 metros. Esta pequeña línea junto al edificio no está en el mapa BTN. Por eso la herramienta toma la línea más cercana de los dos mapas a la vez: ningún mapa ve todas las líneas.

**En pocas palabras:** `distance` desde el contorno del edificio es la distancia desde la pared, 0 si la línea corta el contorno; la línea más cercana la encuentra `nearestNeighbor`, con un índice por cada mapa.

## Pieza 2. La línea más cercana, con una sola función

Para cada edificio y cada mapa se repite lo mismo: preguntar al índice, tomar la geometría, medir. Lo reunimos en una función. El índice a veces no responde con un solo número, sino con varios: pasa cuando dos líneas están a la misma distancia del edificio. Por eso medimos hasta cada una y tomamos la menor. La función es una sola celda de tres líneas; después de la última línea pulsamos **Enter** otra vez, en una línea vacía.

```python
def nearest_line(index, geometry):
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])
```

| Línea | Qué hace |
|---|---|
| `def nearest_line(index, geometry):` | la función recibe el índice y la geometría del edificio |
| `ids = index.nearestNeighbor(geometry, 1)` | los números de las líneas más cercanas, normalmente uno |
| `[(... .distance(geometry), line_id) for line_id in ids]` | la lista de pares «distancia, número de línea» |
| `min([...])` | el par menor; `min` compara los pares por su primer elemento, la distancia |
| `return` | la función responde con un par: la distancia y el número de la línea |

La probamos con el primer edificio, para los dos mapas a la vez:

```python
nearest_line(index_btn, first.geometry()), nearest_line(index_osm, first.geometry())
```

```
((62.8530476112149, 57), (15.697937471936324, 118))
```

Las mismas cifras que obtuvimos paso a paso.

**En pocas palabras:** `nearest_line` responde con el par «distancia, número de línea» de la línea más cercana del índice.

## Pieza 3. La clase de tensión de una línea de OpenStreetMap

En una línea BTN, la clase la tomamos directamente del campo `tensi_0710`. En una línea de OpenStreetMap, el campo `voltage` tiene un texto en voltios, por ejemplo `"13200"` o `"30000;12000"`, o puede no tener nada. Convertir el texto en el código de clase de la BTN lo sabe hacer el núcleo: `parse_voltage` da los kilovoltios (la mayor de las tensiones de los circuitos), y `voltage_class`, el código de clase, o `None` si la BTN no tiene clase para esa tensión.

Importamos el núcleo: le mostramos a la consola la carpeta `scripts` y cargamos el módulo:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

Ahora, la función `class_of_tag`: para cualquier texto de tensión responde con el código de clase o con unas palabras que dicen por qué no hay clase. Es la misma función que escribimos cuando comparamos los mapas por clases de tensión. La consola solo recuerda una función hasta que se cierra QGIS, así que en una sesión nueva la volvemos a escribir, en una sola celda:

```python
def class_of_tag(voltage_tag):
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code
```

| Línea | Qué hace |
|---|---|
| `if not voltage_tag: return "no tag"` | no hay etiqueta (`None` o texto vacío) |
| `try: ... except ValueError: return "unreadable"` | en la etiqueta no hay un número, `parse_voltage` se detiene con `ValueError`; respondemos «ilegible» y seguimos |
| `if code is None: return "other"` | la tensión se ha leído, pero la BTN no tiene esa clase |
| `return code` | el código de clase: `"01"`, `"02"`, `"03"` o `"04"` |

La probamos con dos casos:

```python
class_of_tag("20000"), class_of_tag(None)
```

```
('01', 'no tag')
```

20 kV es la clase `01`, menos de 100 kV. Una etiqueta vacía da `no tag`.

**En pocas palabras:** la clase de una línea BTN sale del campo `tensi_0710`; la de una línea de OpenStreetMap, de `class_of_tag` aplicada al texto de `voltage`.

## Pieza 4. Todos los edificios

Ahora, el bucle por todos los edificios. Las respuestas las guardamos en un diccionario. Como clave tomamos la referencia catastral del edificio, `localId`, y no el número del objeto en la capa. El número de objeto de un mismo edificio puede ser distinto en capas distintas: cuando una herramienta de Processing hace una capa nueva, vuelve a numerar los objetos. La referencia catastral del edificio es la misma en todas partes.

Un diccionario vacío:

```python
results = {}
```

El bucle, una sola celda:

```python
for building in buildings.getFeatures():
    geometry = building.geometry()
    distance_btn, id_btn = nearest_line(index_btn, geometry)
    distance_osm, id_osm = nearest_line(index_osm, geometry)
    if distance_btn <= distance_osm:
        results[building["localId"]] = (distance_btn, "BTN", lines_btn.getFeature(id_btn)["tensi_0710"])
    else:
        results[building["localId"]] = (distance_osm, "OSM", class_of_tag(lines_osm.getFeature(id_osm)["voltage"]))
```

| Línea | Qué hace |
|---|---|
| `distance_btn, id_btn = nearest_line(...)` | la función responde con un par, y el par se reparte enseguida en dos nombres |
| `if distance_btn <= distance_osm:` | la línea BTN está más cerca o a la misma distancia |
| `results[...] = (distance_btn, "BTN", ...)` | anotamos la distancia, el mapa y la clase de `tensi_0710` |
| `else: ... (distance_osm, "OSM", class_of_tag(...))` | la línea de OpenStreetMap está más cerca: la clase sale del texto de la tensión |

¿Por qué `<=` y no `<`? Si los dos mapas dan la misma distancia, hay que decidir qué mapa anotar. Anotamos la BTN: tiene una descripción con una precisión declarada. La regla está escrita en el código de forma explícita, no sale por casualidad.

Cuántos edificios están calculados:

```python
len(results)
```

```
4183
```

La respuesta para el primer edificio:

```python
results[first["localId"]]
```

```
(15.697937471936324, 'OSM', '01')
```

15,7 metros, línea de OpenStreetMap, clase `01`. ¿Y cuántos edificios hay por cuyo contorno pasa directamente la línea del mapa, con distancia cero?

```python
len([r for r in results.values() if r[0] == 0])
```

```
11
```

11 edificios. `r[0]` es el primer elemento del trío, la distancia. ¿Significa esto que hay conductores tendidos sobre esas casas? No necesariamente. La línea del mapa está a unos metros de la real (supuesto A3 [1]), y el cero puede significar tanto un conductor sobre el tejado como una imprecisión del mapa. Son sitios que hay que comprobar en la ortofoto, no una conclusión.

**En pocas palabras:** el bucle da a cada edificio un trío «distancia, mapa, clase»; la clave es la referencia catastral; en 11 edificios, la línea del mapa corta el contorno.

## Pieza 5. Las respuestas, a los campos de la capa

El diccionario solo vive en la consola. Hace falta una capa en la que cada edificio tenga sus propios campos con las respuestas. Lo hacemos en dos pasos: primero, los campos vacíos; después, la escritura en ellos.

**Un campo vacío.** Un campo nuevo a partir de una expresión lo crea la herramienta `native:fieldcalculator`. La expresión aquí es `NULL`, «vacío»: el campo aparece, pero todavía no tiene valores. Lo mostramos con un solo campo, la distancia:

```python
with_distance = processing.run("native:fieldcalculator", {"INPUT": buildings, "FIELD_NAME": "distance_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 10, "FIELD_PRECISION": 2, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parámetro | Qué significa |
|---|---|
| `"FIELD_NAME": "distance_m"` | el nombre del campo: la distancia en metros |
| `"FIELD_TYPE": 0` | el tipo de campo, con un número: `0`, número decimal (`2` sería texto) |
| `"FIELD_LENGTH": 10`, `"FIELD_PRECISION": 2` | hasta 10 cifras en total, 2 después de la coma: centímetros |
| `"FORMULA": "NULL"` | el valor según la expresión: vacío |

```python
with_distance.fields().names()
```

```
['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m']
```

El campo está en su sitio, el último.

**El número del campo.** Los valores no los escribiremos por el nombre del campo, sino por su número entre los campos de la capa. El número lo da `fields().indexOf(nombre)`:

```python
position = with_distance.fields().indexOf("distance_m")
```

```python
position
```

```
4
```

Los campos se cuentan desde cero: `fid` es el 0, `localId` el 1, … `distance_m` el 4.

**La escritura.** Los datos de una capa los guarda su proveedor, el que lee y escribe los datos. En nuestra capa en memoria es el proveedor de memoria. El proveedor de la capa se obtiene con `dataProvider()`, y los valores nuevos se escriben con su método `changeAttributeValues`. Este recibe un diccionario de diccionarios: número de objeto → {número de campo: valor}. Lo montamos para todos los edificios en una sola línea:

```python
changes = {feature.id(): {position: results[feature["localId"]][0]} for feature in with_distance.getFeatures()}
```

| Parte | Qué es |
|---|---|
| `{clave: valor for feature in ...}` | un diccionario montado en un bucle, como una lista entre corchetes, pero entre llaves |
| `feature.id()` | el número del objeto en esta capa |
| `{position: ...}` | el diccionario interior: en el campo número 4, escribir… |
| `results[feature["localId"]][0]` | … la distancia de este edificio: el primer elemento del trío de `results` |

```python
len(changes)
```

```
4183
```

Lo escribimos todo con una sola llamada:

```python
with_distance.dataProvider().changeAttributeValues(changes)
```

```
True
```

`True`: la escritura ha ido bien. Comprobamos el primer edificio:

```python
next(with_distance.getFeatures())["distance_m"]
```

```
15.7
```

Era 15,6979…, y ha quedado 15,7. El campo guarda dos cifras después de la coma, y al escribirlo el valor se ha redondeado al centímetro: 15,70. Los centímetros son aquí la precisión de la escritura, no la de los datos: la propia línea del mapa BTN se equivoca en metros.

En el script hay tres campos: la distancia, el mapa (`line_source`, texto) y la clase (`voltage_class`, texto), y la escritura va a los tres campos a la vez.

**En pocas palabras:** `native:fieldcalculator` con `NULL` crea un campo vacío; `fields().indexOf` da su número; `dataProvider().changeAttributeValues` escribe los valores de todos los objetos con una sola llamada.

## Al archivo del script

Lo reunimos todo en el script de distancias. Qué tiene de nuevo respecto a la consola:

- **Las funciones `class_of_tag` y `nearest_line`, con anotaciones de tipo** y una cadena de descripción.
- **Tres campos en un bucle:** la lista `new_fields` tiene el nombre, el tipo, la longitud y la precisión de cada campo; `native:fieldcalculator` se ejecuta tres veces, cada vez sobre el resultado de la ejecución anterior.
- **La escritura en los tres campos con una sola llamada** a `changeAttributeValues`.
- **Las comprobaciones del resultado:** cada edificio tiene distancia, y hay tantas respuestas como edificios.
- **Los totales, impresos:** cuántos edificios han recibido una línea BTN y cuántos una OSM, a cuántos edificios los corta una línea, y cuántos edificios y viviendas hay junto a las líneas de cada clase.
- **La capa de distancias va al archivo de edificios,** junto a la capa de edificios residenciales: `"OVERWRITE": False` añade la capa sin tocar las demás.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `06_01_distance.py`. Es el **script de distancias**, y así lo llamaremos hasta el final del libro.

```python
# Distance from the wall of every residential building to the nearest overhead line
# of BTN or OpenStreetMap, with the source and the voltage class of that line,
# saved to output/buildings.gpkg as the layer buildings_distance.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers residential_buildings, lines_btn and lines_osm in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core


def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none."""
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code


def nearest_line(index: QgsSpatialIndex, geometry) -> tuple[float, int]:
    """Distance in metres from geometry to the nearest line of the index, and the id of that line."""
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])


# Take the data
layer_names = ["residential_buildings", "lines_btn", "lines_osm"]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "buildings.gpkg"

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["residential_buildings"]
lines_btn = layers["lines_btn"]
lines_osm = layers["lines_osm"]
print(f"buildings: {buildings.featureCount()}, BTN lines: {lines_btn.featureCount()}, OSM lines: {lines_osm.featureCount()}")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=flags)
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=flags)

results = {}                             # localId -> (distance in metres, source, voltage class)
for building in buildings.getFeatures():
    geometry = building.geometry()
    distance_btn, id_btn = nearest_line(index_btn, geometry)
    distance_osm, id_osm = nearest_line(index_osm, geometry)
    if distance_btn <= distance_osm:
        results[building["localId"]] = (distance_btn, "BTN", lines_btn.getFeature(id_btn)["tensi_0710"])
    else:
        results[building["localId"]] = (distance_osm, "OSM", class_of_tag(lines_osm.getFeature(id_osm)["voltage"]))

new_fields = [("distance_m", 0, 10, 2), ("line_source", 2, 3, 0), ("voltage_class", 2, 10, 0)]   # name, type, length, precision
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
buildings_distance = layer
buildings_distance.setName("buildings_distance")

positions = [buildings_distance.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in buildings_distance.getFeatures():
    distance_m, source, voltage = results[feature["localId"]]
    changes[feature.id()] = {positions[0]: distance_m, positions[1]: source, positions[2]: voltage}
buildings_distance.dataProvider().changeAttributeValues(changes)

# Check the result
if len(results) != buildings.featureCount():
    raise ValueError(f"{len(results)} distances for {buildings.featureCount()} buildings")
empty = [f for f in buildings_distance.getFeatures() if f["distance_m"] is None]
if empty:
    raise ValueError(f"{len(empty)} buildings have no distance")
on_the_line = len([f for f in buildings_distance.getFeatures() if f["distance_m"] == 0])
by_class = {}                            # voltage class -> [buildings, dwellings]
for feature in buildings_distance.getFeatures():
    row = by_class.setdefault(feature["voltage_class"], [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]
print(f"buildings_distance: {buildings_distance.featureCount()} buildings, {buildings_distance.crs().authid()}")
print(f"  nearest line from BTN: {len([f for f in buildings_distance.getFeatures() if f['line_source'] == 'BTN'])}, from OSM: {len([f for f in buildings_distance.getFeatures() if f['line_source'] == 'OSM'])}")
print(f"  buildings that the mapped line crosses (distance 0): {on_the_line}")
print("  by voltage class of the nearest line (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
for code in sorted(by_class):
    print(f"    {code:10} {by_class[code][0]:5} buildings {by_class[code][1]:5} dwellings")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_distance],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {buildings_distance.name()}")

if project.mapLayersByName("buildings_distance"):
    print("the project already has the layer buildings_distance: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=buildings_distance", "buildings_distance", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_distance did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_distance, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Lo nuevo del script, línea a línea:

| Línea | Qué hace |
|---|---|
| `def nearest_line(index: QgsSpatialIndex, geometry) -> tuple[float, int]:` | anotación de tipo: la función responde con un par «número decimal, número entero» |
| `new_fields = [("distance_m", 0, 10, 2), ...]` | la lista de campos: nombre, tipo, longitud, precisión |
| `for name, field_type, length, precision in new_fields:` | cada cuarteto se reparte enseguida en cuatro nombres |
| `layer = processing.run(... "INPUT": layer ...)` | cada ejecución toma el resultado de la anterior: tres ejecuciones, tres campos |
| `[... .indexOf(name) for name, _, _, _ in new_fields]` | los números de los tres campos; `_` es el nombre para un valor que no nos hace falta |
| `distance_m, source, voltage = results[...]` | el trío se reparte en tres nombres |
| `changes[feature.id()] = {positions[0]: ..., positions[1]: ..., positions[2]: ...}` | cada edificio, tres valores en tres campos |
| `row = by_class.setdefault(feature["voltage_class"], [0, 0])` | la fila de totales de la clase; si todavía no existe, el diccionario la crea con el valor `[0, 0]` |
| `row[0] += 1`, `row[1] += ...` | sumar el edificio y sus viviendas: `+=` significa «sumar a lo que ya hay» |

## Lo ejecutamos

Guardamos el script de distancias (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
buildings: 4183, BTN lines: 57, OSM lines: 132
buildings_distance: 4183 buildings, EPSG:25830
  nearest line from BTN: 2244, from OSM: 1939
  buildings that the mapped line crosses (distance 0): 11
  by voltage class of the nearest line (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
    01          3005 buildings  6929 dwellings
    02            61 buildings    65 dwellings
    03           463 buildings   500 dwellings
    04           333 buildings   345 dwellings
    no tag       321 buildings   357 dwellings
saved: buildings.gpkg, layer buildings_distance
added to the project: buildings_distance, 4183 features, EPSG:25830
```

Guardamos el proyecto (**Project → Save**). En la segunda ejecución, la última línea será `the project already has the layer buildings_distance: nothing to add`.

Cómo leer estas cifras. Son cifras exploratorias de Lena: según el plan del LineReach study, no cuentan como prueba [6]. En 2244 edificios, la línea más cercana es del mapa BTN, y en 1939, del mapa de OpenStreetMap: hacen falta los dos mapas. En la mayoría de los edificios, la línea más cercana es de distribución, de la clase `01`, de menos de 100 kV: así tiene que ser, porque son precisamente esas líneas las que llegan a las casas. En 321 edificios, la línea más cercana es una línea de OpenStreetMap sin etiqueta de tensión, y su clase es desconocida.

La clase no está anotada por adorno. Medimos hasta el eje de la línea, y los conductores van a ambos lados de él. En las líneas de 220 y 400 kV, el conductor exterior puede estar a varios metros del eje. Eso es más que el error cuadrático medio del mapa BTN, 3 metros [4]. Así está anotado en el supuesto A2 [1]; todavía no tenemos una fuente documental del ancho de las crucetas. Así que, en esos edificios, la distancia real al conductor es menor que la nuestra. Mientras no haya una corrección por la anchura de la cruceta, damos los totales por clases, y en ellos se ve a cuántos edificios afecta: las clases `03` y `04` suman 796 edificios.

## Comprobamos el resultado por una segunda vía

QGIS tiene su propia herramienta para la misma tarea: `native:joinbynearest`, en el panel **Processing Toolbox**, **Join attributes by nearest** [3]. Encuentra para cada objeto el objeto más cercano de otra capa, le une sus campos y escribe la distancia en el campo `distance`. Por dentro está hecha a su manera, y no repite nuestro código. Comparamos.

La capa de distancias guardada:

```python
saved = QgsProject.instance().mapLayersByName("buildings_distance")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class'])
```

La línea BTN más cercana, con la herramienta de QGIS:

```python
nearest_btn = processing.run("native:joinbynearest", {"INPUT": buildings, "INPUT_2": lines_btn, "FIELDS_TO_COPY": ["tensi_0710"], "DISCARD_NONMATCHING": False, "PREFIX": "btn_", "NEIGHBORS": 1, "OUTPUT": "memory:"})["OUTPUT"]
```

| Parámetro | Qué significa |
|---|---|
| `"INPUT_2": lines_btn` | dónde buscar el objeto más cercano |
| `"FIELDS_TO_COPY": ["tensi_0710"]` | qué campos de la línea más cercana unir |
| `"PREFIX": "btn_"` | añadir `btn_` a los nombres de los campos unidos |
| `"NEIGHBORS": 1` | cuántos objetos más cercanos buscar |

```python
nearest_btn.featureCount(), nearest_btn.fields().names()
```

```
(4184, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'btn_tensi_0710', 'n', 'distance', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y'])
```

4184 objetos, uno más que edificios. ¿De dónde sale el que sobra? Contamos cuántas veces aparece cada edificio en la respuesta:

```python
counts = {}
```

```python
for f in nearest_btn.getFeatures():
    counts[f["localId"]] = counts.get(f["localId"], 0) + 1
```

```python
[n for n in counts.values() if n > 1]
```

```
[2]
```

Un edificio aparece dos veces: la herramienta le ha entregado dos líneas BTN. Nuestra función toma una. Si en sus dos filas figura la misma distancia lo dirá la comprobación siguiente, que recorre todas las filas.

Ahora, las propias distancias. Calculamos con nuestra función la distancia a la BTN de cada edificio, en un diccionario por referencia catastral:

```python
ours_btn = {b["localId"]: nearest_line(index_btn, b.geometry())[0] for b in buildings.getFeatures()}
```

La mayor diferencia entre la respuesta de la herramienta y la nuestra:

```python
max(abs(f["distance"] - ours_btn[f["localId"]]) for f in nearest_btn.getFeatures())
```

```
4.552873633656418e-10
```

`4.55e-10` son 0,000 000 000 455 metros. `abs` quita el signo de la diferencia, y `max` toma la mayor. La diferencia está en las últimas cifras del número decimal: las distancias son las mismas. La comparación ha recorrido las 4184 filas, es decir, también las dos filas del edificio que aparece dos veces. Las dos coinciden con nuestra distancia y, por tanto, entre sí: ese edificio tiene dos líneas BTN a la misma distancia, y la herramienta ha entregado las dos.

Lo mismo para OpenStreetMap:

```python
nearest_osm = processing.run("native:joinbynearest", {"INPUT": buildings, "INPUT_2": lines_osm, "FIELDS_TO_COPY": ["voltage"], "DISCARD_NONMATCHING": False, "PREFIX": "osm_", "NEIGHBORS": 1, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
ours_osm = {b["localId"]: nearest_line(index_osm, b.geometry())[0] for b in buildings.getFeatures()}
```

```python
nearest_osm.featureCount(), max(abs(f["distance"] - ours_osm[f["localId"]]) for f in nearest_osm.getFeatures())
```

```
(4212, 4.6497916628140956e-10)
```

4212 objetos, 29 filas de más: en OpenStreetMap hay más edificios a los que la herramienta ha entregado más de una línea. Y las distancias, otra vez, son las mismas en todas las filas, así que también aquí las filas de más son líneas a la misma distancia del edificio.

Y por último: ¿coincide lo escrito en la capa de distancias con la menor de las dos?

```python
max(abs(f["distance_m"] - min(ours_btn[f["localId"]], ours_osm[f["localId"]])) for f in saved.getFeatures())
```

```
0.004999104114972397
```

La mayor diferencia es medio centímetro. Es el redondeo al centímetro al escribir en el campo, nada más.

**Con el ratón.** Clic derecho en la capa `buildings_distance` y **Open Attribute Table**: en el título de la ventana, 4183 objetos; un clic en el encabezado de la columna `distance_m` ordena los edificios por distancia, y arriba quedan los 11 edificios con cero.

## Dato curioso

El campo `distance_m` guarda centímetros, y la herramienta de QGIS ha calculado las distancias con precisión de milmillonésimas de metro. Ni lo uno ni lo otro dice nada de la precisión de los propios datos. El mapa BTN declara un error máximo de posición de 5 metros [4], y las líneas de OpenStreetMap no tienen ninguna precisión declarada. Por eso, una casa a 8 metros y otra a 12 metros de la línea del mapa pueden estar sobre el terreno a la misma distancia. Esa es la razón por la que la herramienta reparte los edificios no por metros, sino por intervalos de distancia, y el primer intervalo va de 0 a 10 metros.

## Secretos del programador

**La clave, algo que no cambia.** El número de un objeto en una capa cambia cuando una herramienta hace una capa nueva. La referencia catastral de un edificio no cambia nunca. Las respuestas que pasan de una capa a otra las llevamos con una clave así.

**Primero el diccionario de cambios, después una sola llamada.** `changeAttributeValues` con un diccionario grande escribe todos los valores de una vez. 4183 llamadas sueltas darían el mismo resultado, solo que más despacio.

**La regla del empate, explícita en el código.** `<=` en lugar de `<` es la decisión «en caso de empate, la BTN», no una casualidad. Estas decisiones se ven en el código y se pueden explicar.

**Comprobar con una herramienta ajena.** El código propio conviene comprobarlo con algo construido de otra manera: `native:joinbynearest` no conoce nuestra función, pero está obligada a dar las mismas distancias.

## Términos nuevos

| Término | Qué significa |
|---|---|
| `geometry.distance(other)` | la distancia mínima entre dos geometrías; desde el contorno de un edificio, desde la pared |
| `centroid()` | el centro del contorno, un punto |
| `min` con pares | compara los pares por su primer elemento y, si empatan, por el segundo |
| diccionario entre llaves con `for` | un diccionario montado en un bucle: `{clave: valor for ... in ...}` |
| `feature.id()` | el número del objeto en la capa |
| `fields().indexOf(nombre)` | el número del campo entre los campos de la capa, desde cero |
| proveedor de la capa, `dataProvider()` | lo que lee y escribe los datos de la capa |
| `changeAttributeValues(diccionario)` | escribir valores de campos en muchos objetos a la vez |
| `native:joinbynearest` | herramienta de Processing: unir los campos del objeto más cercano y la distancia hasta él |
| `setdefault(clave, valor)` | tomar el valor de una clave y, si la clave no existe, anotarla antes con ese valor |
| `+=` | sumar a lo que ya hay |

## Si algo falla

**`native:joinbynearest` entrega más objetos que edificios.** No es un error: algunos edificios tienen dos líneas a la misma distancia, y la herramienta entrega las dos. Al comparar con ella, buscamos por la referencia catastral, no por el orden de los objetos.

**La distancia escrita se diferencia de la calculada en las últimas cifras.** El campo `distance_m` guarda dos cifras después de la coma. El valor se redondea al centímetro al escribirlo, y la diferencia llega hasta medio centímetro.

**`ValueError: the project has no layer lines_osm: run the script that makes it first`**: en el proyecto falta una de las tres capas. Ejecutamos el script que la hace (el script de edificios, el script de líneas BTN o el script de líneas OSM), guardamos el proyecto y volvemos a ejecutar el script de distancias.

**`NameError: name 'core' is not defined`** al llamar a `class_of_tag` en la consola. No se han ejecutado las dos celdas que importan el núcleo: `sys.path.append(...)` e `import linereach_core as core`.

## Sus datos

El script de distancias funciona para cualquier municipio que tenga la capa de edificios residenciales y las capas de líneas BTN y OSM. Con sus datos, merece la pena mirar cuatro cosas.

**Qué mapa queda más cerca de los edificios.** Si casi todos los edificios han recibido la línea de un solo mapa, el otro mapa está incompleto en su territorio. Conviene saberlo antes de fiarse de los totales.

**Los edificios con cero.** Conviene abrirlos en la ortofoto del PNOA: ¿conductores sobre el tejado o imprecisión del mapa? Si hay muchos edificios así junto a una misma línea, lo más probable es que la línea esté desplazada en el mapa.

**La clase `no tag`.** Cuantos más edificios tengan como línea más cercana una sin clase, menos se ve por clases dónde la distancia al conductor es menor que la distancia al eje.

**Si hay un solo mapa.** El script de distancias está pensado para dos mapas y, sin uno de ellos, se detendrá. Si en su territorio solo hay un mapa de líneas, el cálculo es exactamente el mismo, solo que sin comparar dos distancias; para eso, en el script se quitan las líneas del segundo mapa. En el complemento, la elección de mapas será un ajuste.

## Tres preguntas para pensar

1. ¿Por qué medimos la distancia desde el contorno del edificio, y no desde su centro?

:::{dropdown} Respuesta
Lo más cercano a la línea es la pared, no el centro. En el primer edificio de Lena, la diferencia es de 15,7 metros desde la pared frente a 22,0 desde el centro, y en un edificio largo puede ser varias veces mayor. Medir desde el centro significaría alejar de la línea casas que están justo al lado de los conductores.
:::

2. ¿Para qué anotar en cada edificio no solo la distancia, sino también el mapa y la clase de la línea más cercana?

:::{dropdown} Respuesta
El mapa hace falta para ver qué fuente da la respuesta: en una casa, la línea más cercana solo está en OpenStreetMap; en otra, solo en la BTN. La clase hace falta por el supuesto A2: medimos hasta el eje, y en las líneas de 220 y 400 kV los conductores están a varios metros de él. Por la clase se ve en cuántas casas la distancia real al conductor es menor que la anotada.
:::

3. ¿Por qué en el diccionario de respuestas la clave es la referencia catastral, y no el número del objeto, `feature.id()`?

:::{dropdown} Respuesta
Las respuestas se calculan en una capa y se escriben en otra, hecha con una herramienta de Processing. La capa nueva puede volver a numerar los objetos, y el número de objeto del edificio cambiará. La referencia catastral del edificio es la misma en todas las capas, así que con ella la respuesta siempre llega a su edificio.
:::

## Tres ejercicios

1. ¿Cuántas viviendas hay en los edificios que corta la línea del mapa (distancia 0)?

:::{dropdown} Respuesta
```python
sum(f["numberOfDwellings"] for f in saved.getFeatures() if f["distance_m"] == 0)
```

```
69
```

En 11 edificios hay 69 viviendas. Es una cifra exploratoria de Lena, y todas estas casas son sitios para comprobar en la ortofoto.
:::

2. ¿A qué clase de tensión se asignará una línea de OpenStreetMap con la etiqueta `voltage` = `"30000;12000"`? El núcleo ya está importado.

:::{dropdown} Respuesta
```python
core.voltage_class(core.parse_voltage("30000;12000"))
```

```
'01'
```

`parse_voltage` toma la mayor tensión de los dos circuitos, 30 kV, y `voltage_class` la asigna a la clase `01`, menos de 100 kV.
:::

3. Monte con la función `urlencode` la cadena de parámetros de una consulta al servicio de parroquias que devuelva solo el número de parroquias del municipio de Aller.

:::{dropdown} Respuesta
```python
from urllib.parse import urlencode
```

```python
urlencode({"where": "concejo = 'ALLER'", "returnCountOnly": "true", "f": "json"})
```

```
'where=concejo+%3D+%27ALLER%27&returnCountOnly=true&f=json'
```

El nombre va en mayúsculas, como lo escribe el servicio; `returnCountOnly=true` pide el número en lugar de los objetos.
:::

## Notas y fuentes

1. LineReach, documento de supuestos `docs/ASSUMPTIONS.md`: A2 (distancia al eje de la línea, y no al conductor exterior) y A3 (la línea del mapa está a unos metros de la real). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
2. QGIS Python API 4.4, `QgsGeometry.distance`: la distancia mínima entre dos geometrías. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html> ; `QgsSpatialIndex`. <https://qgis.org/pyqgis/4.4/core/QgsSpatialIndex.html> ; `QgsVectorDataProvider.changeAttributeValues`. <https://qgis.org/pyqgis/4.4/core/QgsVectorDataProvider.html> (consultado el 19.12.2026).
3. QGIS User Guide 4.4, Processing algorithms, Vector general: Join attributes by nearest. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html#join-attributes-by-nearest> (consultado el 19.12.2026).
4. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN)… Especificaciones»: precisión de posición, clases de tensión 0710 L. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 13.12.2026).
5. Las respuestas del código las obtuvimos el 19.12.2026 en QGIS 4.4.0 (macOS) con la capa de edificios residenciales (catastro, edición del 21.08.2026), la capa de líneas BTN (edición del 26.06.2026) y la capa de líneas OSM (datos hasta el 13.12.2026).
6. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026), plan de análisis, apartado 10: Lena, municipio exploratorio; Cabrales, municipio de comprobación. <https://doi.org/10.17605/OSF.IO/2CF6X>
