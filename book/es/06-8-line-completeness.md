---
title: "El mapa de completitud de las líneas y la versión 0.1"
---

## Dónde lo dejamos

La comprobación en la ortofoto mostró lo principal: la herramienta calcula bien la distancia, pero los mapas de líneas están incompletos. En 47 edificios de 100, la línea sobre apoyos metálicos que se ve en la foto falta al menos en uno de los tres mapas: la BTN, OpenStreetMap o IDEAS. En tres, la línea de los tres mapas cayó en un intervalo más lejano que en la foto, pero solo entre 1,4 y 7,7 m más lejos: lo más probable es que sea la misma línea. El resultado de la comprobación está anotado en el diario de registro del estudio, `docs/OSF-LOG.md`: lo llevamos nosotros para el LineReach study registrado, está en el repositorio de LineReach [6], y quien repita el trabajo con sus datos, sin un estudio registrado, no necesita llevarlo. Y de ese resultado sale un añadido para el pliego de condiciones: el usuario puede dar sus propios datos de líneas, por ejemplo los de la distribuidora. Lo anotamos hoy, al cerrar la versión.

Hoy hacemos el último resultado de la versión 0.1, el **mapa de completitud de las líneas**. Mostrará, en todo el territorio del municipio, dónde coinciden los tres mapas y dónde una línea solo está en uno de ellos.

Los archivos y las capas de la lección. Hay cuatro nombres nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capas `lines_btn`, `lines_osm`, `lines_ideas` | **las tres capas de líneas** | las líneas BTN, OpenStreetMap e IDEAS en la zona de 1 km alrededor de Lena |
| capa `boundary` | **capa del límite** | el límite del municipio |
| `scripts/06_08_line_completeness.py` | **script de completitud** | nuevo: corta las líneas en trozos y cuenta en cuántos mapas está cada trozo |
| capa `line_completeness` en `output/completeness.gpkg` | **capa de completitud** | nueva: trozos de línea de 10 m con el número de mapas en los que están |
| mapa de la capa de completitud | **mapa de completitud de las líneas** | nuevo: el resultado 5 de la herramienta, en tres colores |
| `linereach/docs/SPEC.md` | **pliego de condiciones** | qué hace la herramienta; hoy le añadimos los datos de líneas del usuario |
| `linereach/CHANGELOG.md` | **registro de cambios** | nuevo: las anotaciones de las versiones de la herramienta, con la fecha y lo que sabe hacer cada una |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La versión 0.1 responde a la primera mitad. Según el pliego de condiciones, incluye tres resultados: los edificios con su distancia y su intervalo (el resultado 1, sin el tiempo de llegada), la tabla por parroquias (el resultado 3) y el mapa de completitud de las líneas (el resultado 5). Los dos primeros están listos. Hoy, el tercero, y después la versión 0.1 estará terminada [4].

El mapa de completitud les hace falta a todos los que vayan a usar la herramienta. Muestra dónde se puede confiar más en sus distancias y dónde menos. Donde los tres mapas coinciden, la línea está casi con seguridad donde está dibujada. Donde la línea solo está en un mapa, o bien los otros dos la han omitido, o bien ya no existe sobre el terreno. Con datos abiertos no se puede distinguir; la respuesta la dan solo los datos de la distribuidora o una comprobación sobre el terreno.

## Preparación

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). Ponemos las tres capas de líneas en un diccionario, con nombres cortos, y miramos cuántas líneas y cuántos kilómetros tiene cada una:

```python
project = QgsProject.instance()
```

```python
maps = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm", "ideas"]}
```

```python
[(name, layer.featureCount(), round(sum(f.geometry().length() for f in layer.getFeatures()) / 1000, 1)) for name, layer in maps.items()]
```

```
[('btn', 57, 221.8), ('osm', 132, 231.0), ('ideas', 381, 252.5)]
```

La BTN tiene 57 líneas; OpenStreetMap, 132, e IDEAS, 381. El número de líneas de cada mapa es distinto, porque cada mapa corta una línea en partes a su manera, pero la longitud es parecida: de 222 a 253 km. Son las líneas de la zona de 1 km alrededor del municipio. El mapa de completitud lo construimos dentro del propio municipio, así que tomamos también la geometría de su límite. La capa del límite tiene un solo objeto; `next(…getFeatures())` toma el primero:

```python
boundary = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

## Qué queremos saber

En cuántos de los tres mapas está cada tramo de línea, y cuántos kilómetros de líneas están solo en un mapa.

La idea de la lección:

```
lines_btn, lines_osm, lines_ideas
        |  each line cut into pieces of 10 m  (native:splitlinesbylength)
        v
one piece  ->  its middle point  (interpolate)
        |  is there a line of each other map within 10 m?  (spatial index)
        v
on_maps = 1 + number of other maps that have it:  3, 2 or 1
        |  only pieces whose middle is inside the municipality
        v
line_completeness in output/completeness.gpkg: grey 3, orange 2, red 1
```

El esquema se lee de arriba abajo. Tomamos las tres capas de líneas y cortamos cada línea en trozos de 10 m. En cada trozo buscamos el punto medio. Para ese punto preguntamos a los otros dos mapas: ¿tenéis una línea a menos de 10 m? El número de mapas en los que está el trozo es el propio mapa más los que han respondido «sí»: 3, 2 o 1. Solo tenemos en cuenta los trozos cuyo punto medio está dentro del municipio. Abajo está la capa de completitud en el archivo `output/completeness.gpkg`, coloreada en tres colores: gris, el trozo está en los tres mapas; naranja, en dos; rojo, solo en uno.

Paso a paso:

1. **Trozos de 10 m.** Cómo cortar una línea y encontrar el punto medio de un trozo.
2. **En cuántos mapas.** El punto medio y los otros dos mapas.
3. **Los kilómetros y el mapa.** Cuántos kilómetros de cada mapa están solo en él, y los colores.

La habilidad nueva de la lección es cortar líneas en trozos iguales y juzgar cada trozo por su punto medio. El código pertenece a la capa de QGIS.

La comprobación de la lección: los kilómetros de la BTN dentro del municipio, reunidos a partir de los trozos, coinciden con la longitud de la BTN recortada por el límite de otra forma.

## Datos de partida

No hay datos nuevos. Las líneas BTN (IGN, edición del 26.06.2026; «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»), OpenStreetMap (datos hasta el 13.12.2026; © OpenStreetMap contributors, ODbL) e IDEAS 1:5000 (vuelo de 2003; «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0»), y el límite del municipio, de IDEAS y el IGN. Todo en EPSG:25830.

## Pieza 1. Trozos de 10 m

Para comparar los mapas a lo largo de toda la longitud de las líneas, cortamos cada línea en trozos cortos iguales y juzgamos cada trozo por separado. El algoritmo de Processing `native:splitlinesbylength` corta cada línea en trozos no más largos que la longitud indicada [1]. El último trozo de cada línea es más corto: lo que sobra. Lo probamos con la BTN:

```python
pieces = processing.run("native:splitlinesbylength", {"INPUT": maps["btn"], "LENGTH": 10, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces.featureCount()
```

```
22212
```

22 212 trozos. Comprobamos las longitudes: el más largo, el más corto y la suma en kilómetros:

```python
lengths = [f.geometry().length() for f in pieces.getFeatures()]
```

```python
round(max(lengths), 3), round(min(lengths), 3), round(sum(lengths) / 1000, 1)
```

```
(10.0, 0.148, 221.8)
```

El trozo más largo mide exactamente 10 m, y el más corto, 15 cm: es la cola de alguna línea. En total, los mismos 221,8 km que las líneas BTN enteras: el corte no ha perdido ni añadido nada.

Cada trozo lo juzgaremos por su **punto medio**. El método `interpolate(distancia)` devuelve el punto de la línea a la distancia indicada desde su comienzo [2]. La mitad de la longitud es el punto medio:

```python
piece = next(pieces.getFeatures())
```

```python
middle = piece.geometry().interpolate(piece.geometry().length() / 2)
```

```python
middle.type() == Qgis.GeometryType.Point, round(piece.geometry().distance(middle), 6)
```

```
(True, 0.0)
```

Ha salido un punto, y está sobre el propio trozo: la distancia a él es cero. Las coordenadas no las imprimimos: para la comprobación no hacen falta.

**En pocas palabras:** `native:splitlinesbylength` corta las líneas en trozos de 10 m; `interpolate(longitud / 2)` da el punto medio del trozo.

## Pieza 2. En cuántos mapas

Para el punto medio de un trozo preguntamos a los otros dos mapas si tienen una línea a menos de 10 m. Por qué 10 m: cuando comparamos la BTN y OpenStreetMap, medimos la coincidencia con tolerancias de 5 y 10 m. Con 10 m, en el 86,9 % de la longitud de la BTN había una línea de OpenStreetMap cerca [3]. A menos de 10 m es la misma línea, dibujada por dos mapas de forma algo distinta.

La distancia a la línea más cercana de cada mapa la calculamos, como siempre, con un índice espacial con geometrías:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
```

La función `nearest_distance` es la distancia de un punto a la línea más cercana de un mapa. Una sola celda de tres líneas; después de la última pulsamos **Enter** otra vez, en la línea vacía:

```python
def nearest_distance(name, geometry):
    ids = index[name].nearestNeighbor(geometry, 1)
    return min(index[name].geometry(line_id).distance(geometry) for line_id in ids)
```

La función `on_maps(name, point)` dice en cuántos mapas está un trozo del mapa `name` con el punto medio `point`. El uno es el propio mapa `name`. A él le sumamos cada otro mapa que tenga una línea a menos de 10 m. `other != name` salta el propio mapa. Una sola celda de dos líneas; después de la última pulsamos **Enter** otra vez, en la línea vacía:

```python
def on_maps(name, point):
    return 1 + sum(1 for other in maps if other != name and nearest_distance(other, point) <= 10)
```

```python
on_maps("btn", middle)
```

```
2
```

El primer trozo de la BTN está en dos mapas: en la propia BTN y en otro más.

Ahora, todos los trozos de la BTN. Solo tenemos en cuenta los trozos cuyo punto medio está dentro del municipio: `boundary.contains(mid)`. En el borde de la zona, las líneas de los otros mapas están recortadas, y un trozo podría perder allí su pareja solo por el recorte. El diccionario `kilometres`: la clave es el número de mapas, y el valor, los kilómetros. Primero creamos el diccionario vacío; después va el bucle, una sola celda de seis líneas: tras la última pulsamos **Enter** otra vez, en la línea vacía:

```python
kilometres = {}
```

```python
for f in pieces.getFeatures():
    geometry = f.geometry()
    mid = geometry.interpolate(geometry.length() / 2)
    if boundary.contains(mid):
        count = on_maps("btn", mid)
        kilometres[count] = kilometres.get(count, 0) + geometry.length() / 1000
```

```python
sorted((count, round(km, 1)) for count, km in kilometres.items())
```

```
[(1, 10.5), (2, 41.2), (3, 150.8)]
```

De las líneas BTN dentro de Lena, 150,8 km están en los tres mapas; 41,2 km, en dos, y 10,5 km, solo en la BTN.

**Lo comprobamos por una segunda vía.** Sumamos los kilómetros y los comparamos con la longitud de la BTN recortada por el límite con el algoritmo `native:clip`:

```python
round(sum(kilometres.values()), 1)
```

```
202.4
```

```python
clipped = processing.run("native:clip", {"INPUT": maps["btn"], "OVERLAY": project.mapLayersByName("boundary")[0], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
round(sum(f.geometry().length() for f in clipped.getFeatures()) / 1000, 1)
```

```
202.5
```

202,4 km frente a 202,5 km. La diferencia de 100 m son los bordes: donde una línea cruza el límite, tomamos o no tomamos el trozo entero según su punto medio, y el recorte corta exactamente por el límite. Cada cruce da una diferencia de hasta 5 m hacia un lado o hacia el otro.

**En pocas palabras:** para el punto medio de un trozo preguntamos a los otros dos mapas si tienen una línea a menos de 10 m; `on_maps` da 3, 2 o 1.

## Pieza 3. Los kilómetros y el mapa

La proporción de los kilómetros de la BTN que solo están en la BTN:

```python
round(100 * kilometres[1] / sum(kilometres.values()), 1)
```

```
5.2
```

El 5,2 %. Para OpenStreetMap e IDEAS lo calculará el script: lo mismo para cada mapa, y todos los trozos, en una sola capa.

Cómo monta el script la capa. A cada capa de trozos, la calculadora de campos le añade dos campos vacíos: `source`, el nombre del mapa, como texto, y `on_maps`, el número de mapas, entero (tipo de campo 1). Después, los campos se rellenan con los valores del cálculo, como hicimos con las distancias: `changeAttributeValues`. Los trozos de fuera del municipio se quedan con `on_maps` vacío. Las tres capas se funden en una con el algoritmo `native:mergevectorlayers` [1]. Los trozos con `on_maps` vacío se descartan, y los campos que sobran se quitan.

Los colores, por categorías del campo `on_maps`, como los colores de los intervalos: `QgsRendererCategory(valor, símbolo, etiqueta)` para cada uno de los tres valores y `QgsCategorizedSymbolRenderer` para la capa. Los colores: gris `#969696`, en los tres mapas; naranja `#fd8d3c`, en dos; rojo `#d7301f`, solo en uno. El gris está elegido a propósito: donde los mapas coinciden, no hay nada que mirar, y lo rojo se ve enseguida.

**En pocas palabras:** el script hace lo mismo para los tres mapas, funde los trozos en la capa de completitud y la colorea según el número de mapas.

## Al archivo del script

Qué tiene de nuevo el script respecto a la consola:

- **La comprobación de la entrada:** las tres capas de líneas están en el proyecto y en EPSG:25830; el archivo `completeness.gpkg` todavía no existe.
- **La comprobación del resultado:** los kilómetros de la capa son iguales a los kilómetros sumados durante el cálculo; en el campo `on_maps` solo hay 1, 2 y 3.
- **El resultado se imprime** para cada mapa: los kilómetros en tres mapas, en dos y solo en él, y la proporción de estos últimos.
- **La capa se guarda** en `output/completeness.gpkg`, se colorea y se añade al proyecto.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` con el nombre `06_08_line_completeness.py`. Es el **script de completitud**. Hay que guardar el archivo (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) antes de ejecutarlo: se ejecuta lo que está escrito en el archivo.

```python
# The completeness map of the line data: every line of each map (BTN, OpenStreetMap, IDEAS) cut into
# pieces of 10 m; each piece inside the municipality gets the number of maps that hold a line within
# 10 m of its middle: 3 (all maps agree), 2, or 1 (the line is only on this map).
# Saved to output/completeness.gpkg as the layer line_completeness, drawn in three colours.
# A line that is on none of the maps cannot appear here: only the network operator's data show it.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas,
# Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

from pathlib import Path

import processing
from qgis.core import (QgsCategorizedSymbolRenderer, QgsLineSymbol, QgsProject, QgsRendererCategory,
                       QgsSpatialIndex, QgsVectorLayer)

piece_length = 10                         # metres
tolerance = 10                            # metres: a line of another map this near counts as the same line
target_crs = "EPSG:25830"


def nearest_distance(index: QgsSpatialIndex, geometry) -> float:
    """Distance in metres from geometry to the nearest line of the index."""
    ids = index.nearestNeighbor(geometry, 1)
    return min(index.geometry(line_id).distance(geometry) for line_id in ids)


# Take the data
project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "completeness.gpkg"
names = {"btn": "BTN", "osm": "OpenStreetMap", "ideas": "IDEAS"}

# Check the input
maps = {}
for name in names:
    found = project.mapLayersByName("lines_" + name)
    if not found:
        raise ValueError(f"the project has no layer lines_{name}")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"lines_{name} is in {found[0].crs().authid()}, expected {target_crs}")
    maps[name] = found[0]
boundary = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
if output_file.exists():
    raise ValueError(f"{output_file.name} exists: move it to archive/ before making it again")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
parts = []
kilometres = {}                           # (map, number of maps) -> km
for name, layer in maps.items():
    pieces = processing.run("native:splitlinesbylength", {
        "INPUT": layer, "LENGTH": piece_length, "OUTPUT": "memory:"})["OUTPUT"]
    for field_name, field_type, length in [("source", 2, 20), ("on_maps", 1, 1)]:
        pieces = processing.run("native:fieldcalculator", {
            "INPUT": pieces, "FIELD_NAME": field_name, "FIELD_TYPE": field_type,   # 1: whole number, 2: text
            "FIELD_LENGTH": length, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
    source_index = pieces.fields().indexOf("source")
    count_index = pieces.fields().indexOf("on_maps")
    changes = {}
    for piece in pieces.getFeatures():
        geometry = piece.geometry()
        middle = geometry.interpolate(geometry.length() / 2)
        if not boundary.contains(middle):
            continue                      # outside the municipality: the other maps may be cut off there
        count = 1 + sum(1 for other in maps if other != name and nearest_distance(index[other], middle) <= tolerance)
        changes[piece.id()] = {source_index: names[name], count_index: count}
        key = (names[name], count)
        kilometres[key] = kilometres.get(key, 0) + geometry.length() / 1000
    pieces.dataProvider().changeAttributeValues(changes)
    parts.append(pieces)
merged = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
completeness = processing.run("native:extractbyexpression", {
    "INPUT": merged, "EXPRESSION": '"on_maps" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
completeness = processing.run("native:retainfields", {
    "INPUT": completeness, "FIELDS": ["source", "on_maps"], "OUTPUT": "memory:"})["OUTPUT"]
completeness.setName("line_completeness")

# Check the result
total = sum(kilometres.values())
in_layer = sum(f.geometry().length() for f in completeness.getFeatures()) / 1000
if abs(total - in_layer) > 0.001:
    raise ValueError(f"{in_layer:.3f} km in the layer, {total:.3f} km counted")
if sorted({f["on_maps"] for f in completeness.getFeatures()}) != [1, 2, 3]:
    raise ValueError("on_maps must be 1, 2 or 3")
print(f"line_completeness: {completeness.featureCount()} pieces, {in_layer:.1f} km inside the municipality")
for label in names.values():
    row = [kilometres.get((label, count), 0) for count in (3, 2, 1)]
    print(f"  {label:14} on 3 maps {row[0]:6.1f} km, on 2 {row[1]:6.1f} km, only here {row[2]:6.1f} km "
          f"({100 * row[2] / sum(row):.1f} %)")

# Save
processing.run("native:package", {"LAYERS": [completeness], "OUTPUT": str(output_file), "OVERWRITE": False})
saved = QgsVectorLayer(f"{output_file}|layername=line_completeness", "line_completeness", "ogr")
if not saved.isValid():
    raise ValueError(f"the layer line_completeness did not open from {output_file.name}")
categories = []
for count, colour, label in [(3, "#969696", "on all three maps"), (2, "#fd8d3c", "on two maps"),
                             (1, "#d7301f", "only on one map")]:
    symbol = QgsLineSymbol.createSimple({"color": colour, "width": "0.8"})
    categories.append(QgsRendererCategory(count, symbol, label))
saved.setRenderer(QgsCategorizedSymbolRenderer("on_maps", categories))
project.addMapLayer(saved)
print(f"saved: {output_file.name}, layer line_completeness; added to the project")
```

Líneas que en la consola no estaban:

| Línea | Qué hace |
|---|---|
| `for field_name, field_type, length in [("source", 2, 20), ("on_maps", 1, 1)]` | dos campos vacíos en un solo bucle: el nombre, el tipo (2, texto; 1, número entero) y la longitud |
| `if not boundary.contains(middle):` y, debajo, `continue` | el punto medio del trozo está fuera del municipio: `continue` pasa enseguida al trozo siguiente, y el resto del bucle no se ejecuta para este |
| `changes[piece.id()] = {source_index: …, count_index: …}` | qué escribir en los dos campos de este trozo |
| `pieces.dataProvider().changeAttributeValues(changes)` | escribir todos los valores de una vez |
| `native:mergevectorlayers` | fundir las tres capas de trozos en una |
| `'"on_maps" IS NOT NULL'` | dejar solo los trozos de dentro del municipio: los demás tienen el campo vacío |
| `QgsLineSymbol.createSimple({"color": …, "width": "0.8"})` | el símbolo de línea: el color y el grosor en milímetros |

## Lo ejecutamos

Guardamos el script y pulsamos **Run Script**. El cálculo tarda alrededor de un minuto: hay más de 60 000 trozos.

```
line_completeness: 63605 pieces, 634.0 km inside the municipality
  BTN            on 3 maps  150.8 km, on 2   41.2 km, only here   10.5 km (5.2 %)
  OpenStreetMap  on 3 maps  151.5 km, on 2   35.7 km, only here   18.0 km (8.8 %)
  IDEAS          on 3 maps  150.7 km, on 2   28.6 km, only here   47.1 km (20.8 %)
saved: completeness.gpkg, layer line_completeness; added to the project
```

La fila de la BTN coincide con lo que obtuvimos en la consola: 150,8, 41,2 y 10,5 km. Ejecutamos otra vez, a propósito:

```
Traceback (most recent call last):
  ...
ValueError: completeness.gpkg exists: move it to archive/ before making it again
```

Es lo previsto: el script no sobrescribe un resultado ya hecho. Guardamos el proyecto (**Project → Save**).

## Comprobamos el resultado por una segunda vía

Los kilómetros de la BTN reunidos a partir de los trozos ya los cotejamos con el recorte por el límite: 202,4 y 202,5 km. Miramos la capa guardada:

```python
layer = QgsProject.instance().mapLayersByName("line_completeness")[0]
```

```python
layer.featureCount(), layer.fields().names(), layer.renderer().type()
```

```
(63605, ['fid', 'source', 'on_maps'], 'categorizedSymbol')
```

```python
sorted(set(f["source"] for f in layer.getFeatures()))
```

```
['BTN', 'IDEAS', 'OpenStreetMap']
```

63 605 trozos, cada uno con dos campos y el número auxiliar, un renderizador por categorías y los tres mapas presentes.

Desactivamos todas las capas, salvo `line_completeness` y `boundary`, y miramos el mapa.

```{figure} ../images/ch06-08-line-completeness.png
:alt: El mapa de completitud de las líneas de Lena: el límite del municipio y los trozos de línea de los tres mapas, grises donde la línea está en los tres mapas, naranjas donde está en dos y rojos donde solo está en uno; la leyenda de la capa en el panel Layers. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
:width: 80%

El mapa de completitud de las líneas de Lena: el límite del municipio y los trozos de línea de los tres mapas, grises donde la línea está en los tres mapas, naranjas donde está en dos y rojos donde solo está en uno; la leyenda de la capa en el panel Layers. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003).
```

## Qué muestra el mapa

La mayor parte de las líneas es gris: unos 150 km de cada mapa están en los tres. Son las líneas principales, y en ellas los mapas coinciden.

Cada mapa tiene su parte de rojo: la BTN, 10,5 km (el 5,2 % de su longitud en el municipio); OpenStreetMap, 18,0 km (el 8,8 %), e IDEAS, 47,1 km (el 20,8 %). Un trozo rojo es una línea que no está en los otros dos mapas. Por qué no está no se puede decir con estos datos: puede que los otros dos mapas no la hayan dibujado, o puede que este mapa haya dibujado de más. El vuelo de IDEAS es de 2003: parte de las líneas pudieron desmontarse o trasladarse desde entonces, y las nuevas pudieron no llegar a este mapa.

Y la limitación principal: **en este mapa no están las líneas que no están en ninguno de los tres mapas.** Si en Lena las hay, no lo sabemos: la comprobación en la ortofoto no las encontró con seguridad (en tres edificios, la línea de los tres mapas queda solo entre 1,4 y 7,7 m más lejos que en la foto), pero solo miró 100 edificios. El mapa de completitud muestra dónde no coinciden los mapas abiertos. Donde todos callan, no mostrará nada. Eso solo lo ven los datos de la distribuidora o una comprobación sobre el terreno. Por eso, la herramienta acepta una capa de líneas del usuario.

## La versión 0.1

Los tres resultados de la versión 0.1 están listos:

| Resultado | Qué | Dónde |
|---|---|---|
| 1 (sin el tiempo de llegada) | los edificios residenciales con la distancia a la línea más cercana, el intervalo y el número de viviendas | `output/buildings.gpkg` |
| 3 | la tabla por parroquias con un umbral de 5 edificios | `output/table_by_parish.csv` |
| 5 | el mapa de completitud de las líneas | `output/completeness.gpkg` |

Y la comprobación de distancias está hecha: la regla, anotada de antemano, y el resultado, anotado en el diario de registro, junto con la conclusión sobre los datos. Falta dejar escrita la versión en la carpeta de la herramienta `linereach`: la conclusión de la comprobación, en el pliego, y la propia versión, en el registro de cambios.

**El pliego.** La comprobación mostró que los mapas abiertos de líneas están incompletos, así que la herramienta tiene que aceptar también los datos de la propia distribuidora. Abrimos en VS Code la carpeta de la herramienta (**File → Open Folder…** → `linereach`), el archivo `docs/SPEC.md`. Son dos cambios.

**El primero: la tabla de entradas.** Apartado `## 3. Inputs`, la fila de la tabla que empieza por `| Power lines`. Cambia su segunda columna; la primera y la tercera se quedan.

Antes:

```markdown
| Power lines | one or more line layers, with an optional voltage field | OpenStreetMap and BTN (IGN) |
```

Después:

```markdown
| Power lines | one or more line layers, with an optional voltage field; the open maps are incomplete (distance check of <date>, `CHECKS.md`), so the user can give the network operator's own line data instead of them or with them | OpenStreetMap and BTN (IGN) |
```

En lugar de `<date>` escribimos, en inglés, el día en que se hizo la comprobación de distancias; el nuestro es `23 December 2026`.

**El segundo: la línea de versión.** La línea de versión, bajo el título del archivo: el número sube en uno y la fecha es la de hoy; la nuestra pasa de `Version 0.2` a `Version 0.3`. Guardamos el archivo: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux.

**El registro de cambios.** Una versión es una anotación en el archivo `CHANGELOG.md` con la fecha y el contenido: qué sabe hacer la herramienta y qué se sabe de ella. Ese archivo todavía no existe en la carpeta de la herramienta. Lo creamos: en VS Code, a la izquierda, clic derecho en el espacio vacío bajo la lista de archivos → **New File…** → `CHANGELOG.md`. El archivo tiene que quedar en la propia carpeta de la herramienta, junto a `README.md`, y no dentro de `docs`. Escribimos el título y la anotación de la versión 0.1:

```markdown
# Changelog

## 0.1, <date>

The first version. It is not a release: the first release, with a DOI, is planned for 1.0. For one municipality (Lena, the exploratory municipality of the study) it gives the distance from every residential building to the nearest line of BTN and OpenStreetMap, the distance band, the table by sub-area with small cells hidden, and the completeness map of the line data: outputs 1 (without travel time), 3 and 5 of the specification. The code is the scripts of chapters 5 and 6 of the book `field-to-code-pyqgis`, published with its lessons. The distance check reproduced the calculation and failed by the preregistered threshold because the open line maps are incomplete (`docs/OSF-LOG.md`, <date>).
```

En lugar de `<date>` escribimos la fecha en inglés: en el título, el día en que la versión quedó terminada; en el paréntesis del final, el día de la anotación en el diario de registro del estudio. En nuestro caso, las dos son `23 December 2026`. Sin un estudio registrado, la última frase termina en la palabra `incomplete` y un punto, sin el paréntesis. Guardamos el archivo: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux.

El archivo nuevo lo añadimos a la descripción de la herramienta. En `README.md`, en la tabla de archivos, después de su última fila, añadimos la fila:

```
| `CHANGELOG.md` | what changed and when |
```

En el mismo archivo actualizamos el apartado `## Status`. Sigue diciendo que el código se está escribiendo, y la herramienta ya tiene su primera versión. Sustituimos entero el único párrafo del apartado; el título del apartado no se toca.

Antes:

```markdown
The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

Después:

```markdown
Version 0.1 is complete (<date>, `CHANGELOG.md`): for one municipality, the distance from every residential building to the nearest power line of two maps, the distance band, the table by sub-area and the completeness map of the line data. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

En lugar de `<date>` escribimos la misma fecha que en el título de la anotación del registro de cambios.

Guardamos y lo anotamos todo en el historial: el ciclo de trabajo de git en el terminal de VS Code (**View → Terminal**). Primero, `git status` y `git diff`; después:

```
git add CHANGELOG.md README.md docs/SPEC.md
git commit -m "Version 0.1: changelog"
git push
```

La versión 0.1 queda anotada. La publicación en GitHub con número y DOI llegará con la versión 1.0.

## Dato curioso

¿Cada cuánto se actualizan los mapas de líneas? La BTN tiene ediciones del centro de descargas del CNIG; la nuestra es del 26 de junio de 2026. OpenStreetMap se edita continuamente: nuestro archivo es el estado del 13 de diciembre de 2026. Y las líneas de IDEAS salen del vuelo de 2003 para un mapa a escala 1:5000; el servicio no indica la fecha de actualización, y la atribución solo nombra el año del vuelo [3]. Por eso, cada mapa tiene su propia «época»: una línea construida después del vuelo no la mostrará el mapa antiguo, si no se ha actualizado, y una línea desmontada puede seguir en el mapa antiguo. El color rojo del mapa de completitud a menudo no habla de un error de quien dibujó, sino de una diferencia de tiempo.

## Secretos del programador

**Juzgar por el punto medio.** Para decidir algo sobre un trozo de línea, es cómodo tomar un solo punto, el punto medio. Es una decisión justa: el trozo es corto, 10 m, y su punto medio es el que está más cerca de todos sus puntos a la vez.

**Los bordes se recortan por el punto medio, no por la línea.** Donde una línea cruza el límite, no cortamos el trozo, sino que lo tomamos entero o no lo tomamos, según dónde esté su punto medio. Así, cada trozo sigue siendo un trozo de 10 m, y el recuento no se lía con los recortes.

**Un resultado hecho no se sobrescribe.** El script se detiene si el archivo ya existe. Para hacer el mapa de nuevo, el archivo antiguo lo pasamos a `archive/`, no lo borramos.

## Términos nuevos

| Término | Qué significa |
|---|---|
| `native:splitlinesbylength` | algoritmo de Processing: cortar las líneas en trozos no más largos que la longitud indicada |
| `interpolate(distancia)` | el punto de una línea a la distancia indicada desde su comienzo; la mitad de la longitud es el punto medio |
| `native:mergevectorlayers` | algoritmo de Processing: fundir varias capas en una |
| capa de completitud | `line_completeness`: trozos de línea de 10 m con el número de mapas en los que están |
| mapa de completitud de las líneas | la capa de completitud en tres colores: el resultado 5 de la herramienta |
| script de completitud | `scripts/06_08_line_completeness.py` |
| `continue` | en un bucle: pasar enseguida a la pasada siguiente, sin ejecutar el resto de esta |
| registro de cambios, `CHANGELOG.md` | archivo de la carpeta de la herramienta: una anotación por versión, con la fecha y lo que sabe hacer la herramienta |
| `read_text(encoding="utf-8")`, `splitlines()` | todo el texto de un archivo, en una sola cadena; ese mismo texto, cortado en las líneas del archivo |

## Si algo falla

**`ValueError: completeness.gpkg exists: move it to archive/ before making it again`**: el mapa ya está hecho. Si hay que hacerlo de nuevo, pasamos `output/completeness.gpkg` a `archive/` y volvemos a ejecutar el script.

**`StopIteration`** en la línea de `boundary`: en la capa del límite no hay ningún objeto. La capa del límite hay que volver a hacerla con el script de zonas.

**El script tarda muchísimo**: hay muchas líneas o son muy largas. El número de trozos es la longitud en metros dividida entre 10. Para 700 km son 70 000 trozos y alrededor de un minuto. Para una región entera se pueden tomar trozos de 25 m: el número de trozos será dos veces y media menor.

## Sus datos

**Cuántos mapas de líneas tiene.** Si tiene dos mapas, `on_maps` puede ser 1 o 2, y la comprobación «solo 1, 2 y 3» del script lo detendrá: cámbiela por una comprobación según el número de sus mapas.

**La tolerancia.** 10 m van bien si los mapas coinciden como los nuestros. Mire primero con qué tolerancia coinciden sus mapas, y tome esa.

**Lo rojo en el borde.** Si su límite va por un río o una sierra a lo largo de los cuales van líneas, compruebe los trozos rojos del borde: puede que su pareja esté justo al otro lado del límite.

## Tres preguntas para pensar

1. ¿Por qué juzgamos un trozo por su punto medio, y no por todos sus puntos?

:::{dropdown} Respuesta
El trozo es corto, 10 m, y el punto medio lo representa entero: ningún punto del trozo está a más de 5 m de él. Un punto en lugar de muchos hace el cálculo sencillo y rápido, y con una tolerancia de 10 m el error de esta simplificación es pequeño.
:::

2. Un trozo rojo solo está en un mapa. ¿Significa esto que ese mapa se ha equivocado?

:::{dropdown} Respuesta
No necesariamente. O bien los otros dos mapas han omitido esa línea, o bien este mapa ha dibujado de más, por ejemplo una línea antigua que ya se ha desmontado. Con datos abiertos no se puede distinguir; la respuesta la dan los datos de la distribuidora o una comprobación sobre el terreno.
:::

3. ¿Qué no puede mostrar el mapa de completitud?

:::{dropdown} Respuesta
Las líneas que no están en ninguno de los tres mapas. Donde todos los mapas callan, no mostrará nada. Esas líneas solo se ven en la foto, sobre el terreno o en los datos de la distribuidora.
:::

## Tres ejercicios

1. ¿Qué proporción de la longitud de OpenStreetMap dentro del municipio solo está en OpenStreetMap? La capa de completitud, en porcentaje.

:::{dropdown} Respuesta
```python
round(100 * sum(f.geometry().length() for f in layer.getFeatures() if f["source"] == "OpenStreetMap" and f["on_maps"] == 1) / sum(f.geometry().length() for f in layer.getFeatures() if f["source"] == "OpenStreetMap"), 1)
```

```
8.8
```

El 8,8 %, como en lo que imprime el script.
:::

2. Lea la segunda fila de la tabla del resultado de la comprobación de distancias: la comparación principal. Una pista: una ruta `Path` tiene el método `read_text(encoding="utf-8")`, que da todo el texto del archivo en una sola cadena, y un texto tiene el método `splitlines()`, que lo corta en las líneas del archivo y las devuelve en una lista.

:::{dropdown} Respuesta
```python
(Path(project.homePath()) / "output" / "check_distances.csv").read_text(encoding="utf-8").splitlines()[1]
```

```
'main: BTN,70,100,0.604,0.781'
```

El método `read_text` ha leído el archivo entero, `splitlines` lo ha cortado en líneas y `[1]` ha tomado la segunda: la primera, la número 0, es el encabezado de la tabla. En la fila, 70 confirmados de 100 y un intervalo de Wilson de 0,604 a 0,781.
:::

3. ¿Cuántos edificios residenciales hay en el primer intervalo, a menos de 10 m de una línea? La capa de intervalos.

:::{dropdown} Respuesta
```python
sum(1 for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["band"] == 1)
```

```
53
```

53 edificios.
:::

## Notas y fuentes

1. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Split lines by maximum length; Vector general: Merge vector layers. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html>
2. QGIS Python API 4.4: `QgsGeometry.interpolate`. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
3. LineReach, supuestos `docs/ASSUMPTIONS.md`, A3: la coincidencia de las líneas BTN y OpenStreetMap en Lena (el 83,0 % y el 86,9 % de la longitud de la BTN a 5 y 10 m o menos de OpenStreetMap); registro de datos `docs/DATA.md`, D3b: la capa de IDEAS no tiene fecha de actualización, y la atribución nombra el año del vuelo. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. LineReach, pliego de condiciones `docs/SPEC.md`, versión 0.8 (apartados 3 y 5), plan de versiones `docs/ROADMAP.md` y registro de cambios `CHANGELOG.md` (anotación de la versión 0.1), para cotejar. <https://github.com/ElviraGD-lab/linereach>
5. Las respuestas del código las obtuvimos el 23.12.2026 en QGIS 4.4.0 (macOS) con las líneas BTN (edición del 26.06.2026), OpenStreetMap (datos hasta el 13.12.2026), IDEAS 1:5000 (vuelo de 2003) y el límite del municipio de Lena.
6. LineReach study, diario de registro `docs/OSF-LOG.md` del repositorio de LineReach: anotaciones del 23 de diciembre de 2026 sobre el resultado de la comprobación de distancias. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
