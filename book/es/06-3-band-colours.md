---
title: "Los colores de los intervalos en el mapa"
---

## Dónde lo dejamos

Cada edificio residencial de Lena tiene su intervalo de distancia a la línea. La capa de intervalos son 4183 edificios: el número de viviendas (`numberOfDwellings`), la distancia al eje de la línea más cercana (`distance_m`), el mapa de esa línea (`line_source`), su clase de tensión (`voltage_class`) y el número de intervalo, del 1 al 5 (`band`). En el primer intervalo, a menos de 10 metros, hay 53 edificios; en el segundo, de 10 a 25 metros, 175; en el tercero, 395; en el cuarto, 950; en el quinto, 100 metros o más, 2610. Tenemos también la tabla por parroquias, con las cifras pequeñas suprimidas. Todas las capas están en EPSG:25830, en metros.

De momento, todas estas respuestas son cifras en la tabla de atributos. Para ver dónde están exactamente en el municipio las casas junto a las líneas, hay que mostrarlas en el mapa, y de forma que el intervalo se lea por el color.

Hoy coloreamos con código los edificios residenciales según su intervalo.

Los archivos y las capas de la lección. Dos nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `buildings_bands` | **capa de intervalos** | los edificios residenciales de Lena con su distancia y su intervalo, del archivo de edificios `output/buildings.gpkg` |
| `config/distance_bands.csv` en la carpeta de la herramienta `linereach` | **archivo de intervalos** | los límites y los nombres de los cinco intervalos |
| `scripts/linereach_core.py` | **núcleo** | nuestras reglas en Python puro; hoy nos hacen falta de él `read_bands` y `count_by_band` |
| `scripts/06_03_band_colours.py` | **script de colores** | script nuevo: pone un punto en cada edificio y colorea los puntos según los intervalos |
| capa `buildings_points` | **capa de puntos** | capa nueva en el archivo de edificios: un punto en cada edificio residencial, con los campos de la capa de intervalos y los colores de los intervalos |

## Dónde estamos en el proyecto

LineReach responde a la pregunta: qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La primera versión de la herramienta, la 0.1, responde a la primera mitad de la pregunta: quién vive cerca de las líneas. Para ella ya están listos tres mapas de líneas y su comparación, los edificios residenciales del catastro, las parroquias, la distancia de cada edificio a la línea, el intervalo de cada edificio y la tabla por parroquias.

Queda mostrar el resultado y comprobarlo. Hoy, los colores de los intervalos en el mapa. Después, el diseño de impresión: un mapa con leyenda, atribuciones de las fuentes y escala, que se pueda guardar en PDF y entregar. Luego, la comprobación de las distancias en la ortofoto: si lo que ha calculado la herramienta coincide con lo que se ve en la imagen. Después de eso, la versión 0.1 estará lista.

¿A quién le sirve un mapa así? A los bomberos, al 112, a la distribuidora y al municipio, es decir, a quienes van a actuar. La capa de puntos es una forma de ver el resultado 1, la capa con cada edificio, y se queda en manos de quien ejecuta la herramienta [1]: en ella se ve cada casa. En una publicación abierta, en el libro y en la web, damos este mapa solo a escala pequeña: todo el municipio o la mayor parte. A esa escala, una casa es un punto de color de un milímetro, y no se puede reconocer una casa concreta.

Al estudio LineReach study este mapa también le sirve, pero no como cifra, sino como forma de ver un patrón: si las casas junto a las líneas están agrupadas, en unos cuantos valles, o repartidas por todo el municipio. Las cifras del estudio ya están calculadas en la tabla; el mapa ayuda a entender qué hay detrás de ellas.

## Preparación: la capa de intervalos y el núcleo

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hace falta `buildings_bands`. Si no está (por ejemplo, porque después del script de la tabla no se guardó el proyecto), volvemos a ejecutar el script de la tabla `scripts/06_02_bands_table.py`: añadirá la capa al proyecto. Después guardamos el proyecto (**Project → Save**).

Tomamos la capa de intervalos:

```python
buildings = QgsProject.instance().mapLayersByName("buildings_bands")[0]
```

```python
buildings.featureCount(), buildings.crs().authid(), QgsWkbTypes.displayString(buildings.wkbType())
```

```
(4183, 'EPSG:25830', 'MultiPolygon')
```

4183 edificios en EPSG:25830; la geometría son polígonos multiparte, los contornos de los edificios. `QgsWkbTypes.displayString` convierte el código del tipo de geometría en un nombre.

Importamos el núcleo y leemos los intervalos del archivo de intervalos:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

`sys.path.append` le muestra a la consola la carpeta `scripts`, donde está el núcleo. `read_bands` lee el archivo de intervalos, lo comprueba y responde con una lista de cinco intervalos: cada uno con su número `band`, su límite inferior `from_m`, el superior `to_m` y su nombre `label`.

## Qué queremos saber

Cómo conseguir que cada edificio residencial se vea en el mapa y que por el color se lea en qué intervalo está.

La idea de la lección:

```
buildings_bands (outlines, field band)
        |
        | native:pointonsurface: one point on every building
        v
buildings_points (points, same fields)
        |
        | QgsMarkerSymbol: one coloured dot
        | QgsRendererCategory: value of band -> dot -> legend text   (x 5)
        | QgsCategorizedSymbolRenderer: field band -> the 5 categories
        v
buildings_points coloured by band
```

El esquema se lee de arriba abajo. Arriba está la capa de intervalos: los contornos de los edificios, con el campo `band`. La primera flecha pone un punto en cada edificio, y sale una capa de puntos con los mismos campos. Por qué puntos y no contornos, lo vemos en la primera pieza. Después, con tres elementos se monta el renderizador. El símbolo es un punto de color. La categoría une un valor del campo `band` con su símbolo y con un texto para la leyenda; hay cinco categorías, una por intervalo. El renderizador le dice a la capa: mira el campo `band` y dibuja cada objeto con el símbolo de su categoría. Abajo está la misma capa de puntos, ya con los colores de los intervalos.

Paso a paso:

1. **Un punto en cada edificio.** Por qué un punto, y por qué no el centro del edificio.
2. **Un símbolo.** Un punto de color, en código.
3. **Un símbolo para cada intervalo.** Cinco categorías.
4. **El renderizador de la capa.** La capa dibuja cada punto con el color de su intervalo.

La habilidad nueva de la lección es definir con código la simbología de una capa: según el valor de un campo, cada objeto recibe su símbolo. El código pertenece a la capa de QGIS. Del núcleo tomamos los intervalos, para que el número de categorías y sus nombres salgan del archivo de intervalos y no estén escritos a mano.

La comprobación de la lección: el número de puntos de cada color, contado con una selección por el campo, coincide con el número de edificios de cada intervalo, y cada punto tiene el mismo intervalo que su edificio.

## Datos de partida

No hay datos nuevos: trabajamos con la capa de intervalos (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026) y con la capa del límite municipal (servicio de IDEAS, Unidades Administrativas) en EPSG:25830. Las atribuciones:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

Los colores de los intervalos los tomamos de ColorBrewer, un conjunto de esquemas de color para mapas, del que hablamos en el «Dato curioso» [4].

## Pieza 1. Un punto en cada edificio

¿Por qué no colorear los propios contornos de los edificios? Miramos los tamaños. Tomamos la capa del límite del municipio y le preguntamos su extensión, el rectángulo en el que cabe la capa: su anchura `width()` y su altura `height()` en metros:

```python
boundary = QgsProject.instance().mapLayersByName("boundary")[0]
```

```python
round(boundary.extent().width()), round(boundary.extent().height())
```

```
(22321, 26841)
```

Lena mide 22 kilómetros de oeste a este y casi 27 de norte a sur. Una hoja A4 mide 297 milímetros de largo. Para que 26 841 metros quepan en ella, hay que meterlos en unos 270 milímetros: un milímetro del mapa son unos cien metros sobre el terreno, una escala de aproximadamente 1:100 000. A lo ancho sale todavía más pequeña: la hoja mide 210 milímetros de ancho, al mapa le quedan unos 190, y 22 321 metros caben en ellos a una escala de aproximadamente 1:120 000. Una casa de 10 por 10 metros, a esa escala, es más o menos una décima de milímetro: no se ve, sea del color que sea. En cambio, un punto cuyo tamaño se define en milímetros del mapa se ve a cualquier escala. Por eso, en el mapa general, cada edificio lo mostramos como un punto.

Lo primero que se nos ocurre es el centro del edificio. En Processing está para eso `native:centroids`, en el panel **Processing Toolbox**, **Centroids** [2]. Hace una capa de puntos: por cada objeto, un punto en el centroide de su geometría, con los mismos campos.

Para comparar después los puntos con los contornos, guardamos los contornos en un diccionario por referencia catastral:

```python
outlines = {b["localId"]: b.geometry() for b in buildings.getFeatures()}
```

Los centros de los edificios:

```python
centroids = processing.run("native:centroids", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
```

| Parámetro | Qué significa |
|---|---|
| `"INPUT": buildings` | para qué capa poner los puntos |
| `"ALL_PARTS": False` | un punto por edificio, aunque el contorno sea multiparte; con `True` habría un punto en cada parte |
| `"OUTPUT": "memory:"` | el resultado es una capa temporal en memoria |

```python
centroids.featureCount(), QgsWkbTypes.displayString(centroids.wkbType()), centroids.fields().names()
```

```
(4183, 'Point', ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

4183 puntos con los mismos campos que los edificios. ¿Está siempre el centro sobre el propio edificio? Contamos los puntos que no tocan el contorno de su edificio. `intersects`, que ya conocemos, responde `True` si dos geometrías tienen algún punto en común:

```python
len([c for c in centroids.getFeatures() if not c.geometry().intersects(outlines[c["localId"]])])
```

```
75
```

75 centros están fuera de sus edificios. ¿Y a qué distancia está el más alejado?

```python
max(c.geometry().distance(outlines[c["localId"]]) for c in centroids.getFeatures())
```

```
55.18609163196671
```

A 55 metros. Pasa con los contornos multiparte y con los contornos en forma de U o de L: el centroide de una figura así cae entre sus partes, en el patio o en la calle.

```
   +---+       +---+
   |   |       |   |
   |   |   x   |   |      x: the centroid, in the yard
   |   +-------+   |
   |               |
   +---------------+
```

El esquema muestra un edificio en forma de U: dos alas y una pieza que las une por abajo. El centroide de toda la figura, la cruz, cae en el patio vacío entre las alas. Un punto allí querría decir «la casa está en el patio», y eso es falso.

En el mapa general, 55 metros son medio milímetro, y a simple vista no se nota. Pero un punto que no está sobre su casa es un error que saldrá a la luz en cuanto se amplíe el mapa. Para eso hay otra herramienta: `native:pointonsurface`, **Point on surface** [2]. Pone un punto que siempre queda sobre la propia geometría.

```python
points = processing.run("native:pointonsurface", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
```

Los parámetros son los mismos que los de los centroides.

```python
points.featureCount(), QgsWkbTypes.displayString(points.wkbType())
```

```
(4183, 'Point')
```

```python
len([p for p in points.getFeatures() if not p.geometry().intersects(outlines[p["localId"]])])
```

```
0
```

Ni un punto fuera de su edificio. Estos son los puntos que usaremos.

**En pocas palabras:** en el mapa general, cada edificio se muestra como un punto, porque a esa escala el contorno no se ve; `native:centroids` pone el punto fuera de la casa en 75 edificios, y `native:pointonsurface`, siempre sobre la casa.

## Pieza 2. Un símbolo

Cómo dibuja QGIS un punto lo decide el símbolo (symbol). El símbolo para puntos en PyQGIS es `QgsMarkerSymbol` (marker, una marca en el mapa). Lo más sencillo es hacerlo con el método `createSimple`: se le da un diccionario de propiedades, con las claves y los valores como texto [3].

```python
symbol = QgsMarkerSymbol.createSimple({"name": "circle", "color": "#bd0026", "size": "1.2", "outline_style": "no"})
```

| Propiedad | Qué significa |
|---|---|
| `"name": "circle"` | la forma del símbolo: un círculo |
| `"color": "#bd0026"` | el color de relleno en notación hexadecimal: `#` y tres parejas de cifras, rojo, verde y azul, de `00` a `ff`; `bd0026` es un rojo oscuro |
| `"size": "1.2"` | el tamaño del símbolo en milímetros del mapa: el punto medirá 1,2 mm a cualquier escala |
| `"outline_style": "no"` | sin borde: con miles de puntos, los bordes se funden en una mancha gris |

Le preguntamos al símbolo qué ha salido:

```python
symbol.color().name(), symbol.size(), symbol.type()
```

```
('#bd0026', 1.2, <SymbolType.Marker: 0>)
```

El color es el que hemos indicado, el tamaño es de 1,2 milímetros, y el tipo es un símbolo para puntos (`Marker`).

**En pocas palabras:** `QgsMarkerSymbol.createSimple` hace un símbolo para puntos a partir de un diccionario de propiedades: forma, color, tamaño en milímetros y borde.

## Pieza 3. Un símbolo para cada intervalo

Hacen falta cinco símbolos, uno por intervalo. Y cada símbolo tiene que saber a qué valor del campo corresponde y qué decir de él en la leyenda. A esa unión QGIS la llama categoría: `QgsRendererCategory`, un valor, un símbolo y una etiqueta [3].

Una categoría, para el intervalo 1:

```python
category = QgsRendererCategory(1, symbol, "1: 0-10 m, under or beside the conductors")
```

```python
category.value(), category.label()
```

```
(1, '1: 0-10 m, under or beside the conductors')
```

El valor 1 es lo que hay en el campo `band` de los edificios del primer intervalo. La etiqueta irá a la leyenda.

Los colores de los cinco intervalos los guardamos en un diccionario: la clave es el número de intervalo, y el valor, el color.

```python
band_colours = {1: "#bd0026", 2: "#f03b20", 3: "#fd8d3c", 4: "#fecc5c", 5: "#bdbdbd"}
```

Los cuatro primeros van del rojo oscuro al amarillo, del esquema YlOrRd (yellow, orange, red) de ColorBrewer [4]. Cuanto más cerca de la línea, más oscuro y más rojo es el punto: la vista se fija primero en lo oscuro y en lo cálido. El quinto intervalo, 100 metros o más, es gris: esas casas también están en el mapa, pero no le disputan la atención a las que están junto a las líneas.

Ahora, las cinco categorías en un bucle. Primero, una lista vacía:

```python
categories = []
```

Y el bucle por los intervalos del archivo de intervalos, una sola celda de tres líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
for band in bands:
    band_symbol = QgsMarkerSymbol.createSimple({"name": "circle", "color": band_colours[band.band], "size": "1.2", "outline_style": "no"})
    categories.append(QgsRendererCategory(band.band, band_symbol, str(band.band)))
```

| Línea | Qué hace |
|---|---|
| `for band in bands:` | cada intervalo del archivo de intervalos, uno tras otro |
| `band_colours[band.band]` | el color de ese intervalo, del diccionario |
| `QgsMarkerSymbol.createSimple(...)` | un símbolo nuevo para ese intervalo: cada categoría necesita su propio símbolo |
| `QgsRendererCategory(band.band, band_symbol, str(band.band))` | la categoría: el valor del campo, el símbolo y la etiqueta; en la consola, para abreviar, la etiqueta es solo el número, y en el script será la completa |
| `categories.append(...)` | añadir la categoría a la lista |

```python
len(categories), [c.value() for c in categories]
```

```
(5, [1, 2, 3, 4, 5])
```

Cinco categorías, con valores del 1 al 5.

En el script, las etiquetas serán completas, con los límites del intervalo. Para que el límite se imprima sin un cero de más, `10` y no `10.0`, en la f-string escribimos el formato `:g`:

```python
f"{bands[4].from_m:g}", f"{bands[0].to_m:g}", f"{10.5:g}"
```

```
('100', '10', '10.5')
```

`:g` quita el cero decimal si el número es entero, y deja la parte decimal si la tiene.

**En pocas palabras:** `QgsRendererCategory` une un valor del campo con un símbolo y una etiqueta para la leyenda; las cinco categorías se montan en un bucle por los intervalos del archivo de intervalos.

## Pieza 4. El renderizador de la capa

El último elemento es el renderizador (renderer): la regla con la que la capa elige el símbolo de cada objeto. El renderizador por categorías es `QgsCategorizedSymbolRenderer`: se le dan el nombre de un campo y una lista de categorías [3]. Para cada objeto mira el valor de ese campo, busca la categoría con ese valor y dibuja el objeto con su símbolo.

```python
renderer = QgsCategorizedSymbolRenderer("band", categories)
```

```python
renderer.classAttribute(), len(renderer.categories())
```

```
('band', 5)
```

El renderizador mira el campo `band`, y hay cinco categorías: `classAttribute()` responde con el nombre del campo por el que el renderizador separa los objetos, y `categories()`, con la lista de sus categorías. ¿Cómo encuentra la categoría de un objeto? El método `categoryIndexForValue` responde con el número de la categoría en la lista para un valor dado:

```python
renderer.categoryIndexForValue(2), renderer.categoryIndexForValue(7)
```

```
(1, -1)
```

Para el valor 2, la categoría número 1: en la lista se cuenta desde cero, la primera categoría es la número 0, y la segunda, la número 1. Para el valor 7 no hay categoría, y la respuesta es -1: un objeto con ese valor el renderizador no lo dibuja en absoluto. Por eso cada valor del campo tiene que tener su categoría. Las categorías las montamos a partir de los intervalos del archivo de intervalos, y el script comprobará que hay un color para cada uno de ellos.

El renderizador se le asigna a la capa con el método `setRenderer`. Lo hará el script: guardará la capa de puntos en el archivo de edificios y coloreará la capa guardada.

**En pocas palabras:** `QgsCategorizedSymbolRenderer(campo, categorías)` dibuja cada objeto con el símbolo de la categoría de su valor; un valor sin categoría no se dibuja.

## Al archivo del script

Lo reunimos todo en el script de colores. Qué tiene de nuevo respecto a la consola:

- **Los colores y el tamaño del punto, en el apartado de los datos**, junto a la fuente de los colores, en el comentario de arriba.
- **La comprobación de la entrada:** hay colores exactamente para los intervalos que hay en el archivo de intervalos. Si en el archivo aparece un sexto intervalo, el script se detendrá y lo dirá, en lugar de dibujar invisibles una parte de las casas.
- **Las etiquetas completas de las categorías**, con los límites de los intervalos: `1: 0-10 m, under or beside the conductors`; el último intervalo no tiene límite superior, y su etiqueta es otra: `5: 100 m and more, beyond 100 m`. La etiqueta se compone de dos partes: los límites, que el script toma de los números del archivo de intervalos, y el texto de la columna `label` del mismo archivo. En el último intervalo, las dos partes dicen lo mismo; lo dejamos así para que las cinco etiquetas tengan la misma forma.
- **La comprobación del resultado:** hay tantos puntos como edificios, y cada punto está sobre su edificio.
- **La capa de puntos va al archivo de edificios** (`"OVERWRITE": False` añade la capa sin tocar las demás), se añade al proyecto, y el renderizador se le pone a la capa ya guardada. `renderer.clone()` es una copia del renderizador para esa capa. `triggerRepaint()` le pide a QGIS que vuelva a dibujar la capa.
- **Una segunda ejecución** no añade otra capa, sino que vuelve a poner los colores: es útil si se han cambiado los colores al principio del script.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `06_03_band_colours.py`. Es el **script de colores**, y así lo llamaremos hasta el final del libro.

```python
# One point on every residential building, coloured by its distance band, saved to
# output/buildings.gpkg as the layer buildings_points and added to the project.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer buildings_bands in the project.
# Colours: ColorBrewer, scheme YlOrRd (bands 1-4), grey for band 5 (colorbrewer2.org).
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import (QgsCategorizedSymbolRenderer, QgsMarkerSymbol, QgsProject,
                       QgsRendererCategory, QgsVectorLayer)

import linereach_core as core

# Take the data
band_colours = {1: "#bd0026", 2: "#f03b20", 3: "#fd8d3c", 4: "#fecc5c", 5: "#bdbdbd"}
point_size_mm = 1.2
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
project_folder = Path(project.homePath())
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
buildings_file = project_folder / "output" / "buildings.gpkg"

# Check the input
found = project.mapLayersByName("buildings_bands")
if not found:
    raise ValueError("the project has no layer buildings_bands: run the table script first")
buildings = found[0]
if buildings.crs().authid() != target_crs:
    raise ValueError(f"buildings_bands is in {buildings.crs().authid()}, expected {target_crs}")
bands = core.read_bands(bands_file)
if sorted(band_colours) != [band.band for band in bands]:
    raise ValueError(f"colours for bands {sorted(band_colours)}, but the bands file has {[band.band for band in bands]}")
print(f"buildings: {buildings.featureCount()}, bands: {len(bands)}")

# Calculate
points = processing.run("native:pointonsurface", {
    "INPUT": buildings,
    "ALL_PARTS": False,                  # one point per building, even if the outline has several parts
    "OUTPUT": "memory:",
})["OUTPUT"]
points.setName("buildings_points")

categories = []
for band in bands:
    symbol = QgsMarkerSymbol.createSimple({
        "name": "circle",
        "color": band_colours[band.band],
        "size": str(point_size_mm),      # millimetres on the map
        "outline_style": "no",
    })
    if band.to_m is None:
        label = f"{band.band}: {band.from_m:g} m and more, {band.label}"
    else:
        label = f"{band.band}: {band.from_m:g}-{band.to_m:g} m, {band.label}"
    categories.append(QgsRendererCategory(band.band, symbol, label))
renderer = QgsCategorizedSymbolRenderer("band", categories)

# Check the result
if points.featureCount() != buildings.featureCount():
    raise ValueError(f"{points.featureCount()} points for {buildings.featureCount()} buildings")
outlines = {b["localId"]: b.geometry() for b in buildings.getFeatures()}
outside = [p for p in points.getFeatures() if not p.geometry().intersects(outlines[p["localId"]])]
if outside:
    raise ValueError(f"{len(outside)} points are not on their building")
counts = core.count_by_band([f["band"] for f in points.getFeatures()])
for band in bands:
    print(f"  {renderer.categories()[renderer.categoryIndexForValue(band.band)].label():50} {counts.get(band.band, 0):5} points")
print(f"buildings_points: {points.featureCount()} points, {points.crs().authid()}, {len(renderer.categories())} colours")

# Save
processing.run("native:package", {
    "LAYERS": [points],
    "OUTPUT": str(buildings_file),
    "OVERWRITE": False,
})
print(f"saved: {buildings_file.name}, layer {points.name()}")

found = project.mapLayersByName("buildings_points")
if found:
    saved_layer = found[0]
    print("the project already has the layer buildings_points: colours set again")
else:
    saved_layer = QgsVectorLayer(f"{buildings_file}|layername=buildings_points", "buildings_points", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_points did not open from {buildings_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_points, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
saved_layer.setRenderer(renderer.clone())
saved_layer.triggerRepaint()
```

Algunas líneas que en la consola no estaban:

| Línea | Qué hace |
|---|---|
| `from qgis.core import (... )` | varios nombres de `qgis.core` en una sola importación; los paréntesis permiten partir la lista en dos líneas |
| `sorted(band_colours) != [band.band for band in bands]` | `sorted` de un diccionario da sus claves en orden, `[1, 2, 3, 4, 5]`; las comparamos con los números de los intervalos del archivo |
| `"size": str(point_size_mm)` | las propiedades del símbolo son texto, así que convertimos el número en texto |
| `if band.to_m is None:` | el último intervalo no tiene límite superior: la etiqueta dice «100 m and more» |
| `core.count_by_band([...])` | función del núcleo: cuántos puntos hay en cada intervalo |
| `renderer.categories()[...].label()` | la etiqueta de la categoría de ese intervalo, para imprimirla |
| `saved_layer.setRenderer(renderer.clone())` | ponerle a la capa guardada una copia del renderizador |

## Lo ejecutamos

Guardamos el script de colores (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
buildings: 4183, bands: 5
  1: 0-10 m, under or beside the conductors             53 points
  2: 10-25 m, very close                               175 points
  3: 25-50 m, close                                    395 points
  4: 50-100 m, near                                    950 points
  5: 100 m and more, beyond 100 m                     2610 points
buildings_points: 4183 points, EPSG:25830, 5 colours
saved: buildings.gpkg, layer buildings_points
added to the project: buildings_points, 4183 features, EPSG:25830
```

En cada intervalo hay tantos puntos como edificios. Guardamos el proyecto (**Project → Save**): el renderizador se guarda en el archivo del proyecto, y la próxima vez que se abra, la capa tendrá los mismos colores. En la segunda ejecución del script, la última línea será `the project already has the layer buildings_points: colours set again`.

Para que los puntos no queden escondidos bajo otras capas, arrastramos la capa `buildings_points` en el panel **Layers** hasta arriba de la lista: QGIS dibuja las capas de abajo arriba, y la de arriba queda encima de las demás. Para ver todo el municipio, clic derecho en la capa `boundary` y **Zoom to Layer(s)**.

## Comprobamos el resultado por una segunda vía

**Los colores, en la capa guardada.** Tomamos del proyecto la capa de puntos:

```python
saved = QgsProject.instance().mapLayersByName("buildings_points")[0]
```

```python
saved.featureCount(), saved.renderer().type(), saved.renderer().classAttribute()
```

```
(4183, 'categorizedSymbol', 'band')
```

Un renderizador por categorías, según el campo `band`. Sus categorías, con el valor, el color y la etiqueta:

```python
[(c.value(), c.symbol().color().name(), c.label()) for c in saved.renderer().categories()]
```

```
[(1, '#bd0026', '1: 0-10 m, under or beside the conductors'), (2, '#f03b20', '2: 10-25 m, very close'), (3, '#fd8d3c', '3: 25-50 m, close'), (4, '#fecc5c', '4: 50-100 m, near'), (5, '#bdbdbd', '5: 100 m and more, beyond 100 m')]
```

Cinco colores, en el orden en que los indicamos.

**El número de puntos de cada color, con una selección.** El script contó los puntos por intervalos con la función del núcleo. Los contamos de otra manera, con una petición a la capa, que ya conocemos. `QgsFeatureRequest` es una petición de objetos de la capa, y `setFilterExpression` pone una condición en el lenguaje de expresiones de QGIS, como en la ventana **Select by Expression**: el nombre del campo, entre comillas dobles.

```python
request = QgsFeatureRequest().setFilterExpression('"band" = 1')
```

```python
len(list(saved.getFeatures(request)))
```

```
53
```

53 puntos del primer intervalo. Lo mismo para los cinco:

```python
[len(list(saved.getFeatures(QgsFeatureRequest().setFilterExpression(f'"band" = {b}')))) for b in [1, 2, 3, 4, 5]]
```

```
[53, 175, 395, 950, 2610]
```

Las mismas cifras que imprimió el script, y las mismas que hay en la capa de intervalos.

**Cada punto tiene el intervalo de su edificio.** Guardamos los intervalos de los edificios en un diccionario por referencia catastral y buscamos los puntos con un intervalo distinto:

```python
band_of = {b["localId"]: b["band"] for b in buildings.getFeatures()}
```

```python
len([p for p in saved.getFeatures() if p["band"] != band_of[p["localId"]]])
```

```
0
```

Ninguno: el punto ha recibido los campos de su edificio sin cambios.

**A simple vista.** En el mapa, los puntos de los edificios se han coloreado según los intervalos: rojo oscuro y rojo, pegados a las líneas; naranja y amarillo, más lejos; gris, a partir de 100 metros. Merece la pena mirar dónde se agrupan los puntos oscuros: a lo largo de los valles por los que van las líneas, o por todo el municipio.

```{figure} ../images/ch06-03-band-colours.png
:alt: El municipio de Lena en el proyecto de QGIS, a una escala de aproximadamente 1:70 000: los edificios residenciales son puntos con los colores de los intervalos de distancia a la línea (rojo oscuro, a menos de 10 m; gris, a 100 m o más), con las tres capas de líneas, las parroquias y el límite del municipio. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

El municipio de Lena en el proyecto de QGIS, a una escala de aproximadamente 1:70 000: los edificios residenciales son puntos con los colores de los intervalos de distancia a la línea (rojo oscuro, a menos de 10 m; gris, a 100 m o más), con las tres capas de líneas, las parroquias y el límite del municipio. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Dato curioso

Los esquemas de color de ColorBrewer los creó la cartógrafa Cynthia Brewer, de Penn State (EE. UU.). En 2003, ella y Mark Harrower los describieron en una revista de cartografía: los esquemas están elegidos para que los colores vecinos del mapa se distingan a simple vista y para que el orden de los colores se lea como un orden de magnitudes [5]. Hay tres tipos de esquemas: secuenciales, para magnitudes de menor a mayor, como nuestros intervalos; divergentes, cuando importan el centro y las desviaciones hacia los dos lados; y cualitativos, para categorías sin orden, por ejemplo los mapas de líneas BTN, OpenStreetMap e IDEAS. En la web, cada esquema indica si sirve para imprimir y para personas con alteraciones de la visión de los colores [4]. Estos esquemas están también en el propio QGIS, entre las rampas de color: la clase `QgsColorBrewerColorRamp` [3]. Le pedimos el esquema YlOrRd de cinco colores:

```python
ramp = QgsColorBrewerColorRamp("YlOrRd", 5)
```

```python
[ramp.color(i / 4).name() for i in range(5)]
```

```
['#ffffb2', '#fecc5c', '#fd8d3c', '#f03b20', '#bd0026']
```

`color` toma un color por su posición en la rampa, de 0 a 1, así que las cinco posiciones son 0, 0,25, 0,5, 0,75 y 1. Los cuatro últimos colores son exactamente nuestros colores de los intervalos 4, 3, 2 y 1. El más claro, `#ffffb2`, lo hemos cambiado por el gris del quinto intervalo: los puntos amarillo pálido casi no se ven sobre un mapa claro.

## Secretos del programador

**Las propiedades del símbolo, como texto.** `createSimple` acepta un diccionario en el que también los números van como texto: `"size": "1.2"`. Así guarda QGIS la simbología también en el archivo del proyecto.

**La lista de categorías, en una variable.** `renderer.categories()` entrega cada vez una copia nueva de la lista. Si de esa copia se toma un símbolo en una sola línea, `renderer.categories()[2].symbol()`, la copia desaparece justo después de la línea, y con ella el símbolo. Es más seguro guardar primero la lista en una variable y tomar después de ella. Cómo se manifiesta esto, en «Si algo falla».

**Los colores, en un solo sitio.** El diccionario `band_colours`, en el apartado de los datos, es el único sitio donde se definen los colores. Si apetece otro esquema, cambia una línea, y la comprobación de la entrada vigila que haya tantos colores como intervalos.

**Un punto en la superficie, no el centro.** Cuando el punto tiene que estar sobre el objeto, y no en algún sitio cerca, `pointonsurface`. El centroide hace falta donde importa precisamente el centro, por ejemplo para calcular distancias entre los centros de unas parcelas.

## Términos nuevos

| Término | Qué significa |
|---|---|
| símbolo (symbol) | cómo se dibuja un objeto: forma, color, tamaño |
| `QgsMarkerSymbol.createSimple(propiedades)` | un símbolo para puntos a partir de un diccionario de propiedades |
| categoría, `QgsRendererCategory(valor, símbolo, etiqueta)` | la unión de un valor del campo, un símbolo y una etiqueta de la leyenda |
| renderizador (renderer) | la regla con la que la capa elige el símbolo de cada objeto |
| `QgsCategorizedSymbolRenderer(campo, categorías)` | el renderizador por categorías: el símbolo según el valor de un campo |
| `setRenderer(renderizador)` | ponerle un renderizador a la capa |
| `native:centroids` | herramienta de Processing: un punto en el centroide de cada objeto |
| `native:pointonsurface` | herramienta de Processing: un punto que siempre está sobre el propio objeto |
| formato `:g` en una f-string | un número sin el cero decimal de más: `10`, y no `10.0` |

## Si algo falla

**`ValueError: the project has no layer buildings_bands: run the table script first`**: en el proyecto no está la capa de intervalos. Lo más frecuente es que no se guardara el proyecto después del script de la tabla. Ejecutamos el script de la tabla, guardamos el proyecto y volvemos a ejecutar el script de colores.

**El color de una categoría se imprime como `'#000000'`, negro.** Pasa si se toma el símbolo de una copia de la lista de categorías en una sola línea:

```python
saved.renderer().categories()[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#000000'
```

La copia de la lista ha desaparecido antes de que preguntáramos el color. No hace falta repetir esta línea: el símbolo era de una copia que ya no existe, y la respuesta en ese caso no está definida; a nosotros nos ha salido el color negro, pero QGIS también puede cerrarse con un error. Guardamos la lista en una variable y tomamos de ella:

```python
saved_categories = saved.renderer().categories()
```

```python
saved_categories[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#fd8d3c'
```

El color del tercer intervalo es naranja, tal como lo indicamos.

**Una parte de los objetos no se dibuja.** El renderizador por categorías no dibuja un objeto cuyo valor no tiene categoría: `categoryIndexForValue` responde -1 para él. Por eso, el script de colores coteja los colores con los intervalos del archivo de intervalos antes de montar el renderizador.

## Sus datos

El script de colores funciona para cualquier municipio que tenga la capa de intervalos. Con sus datos, merece la pena mirar tres cosas.

**Dónde están las casas junto a las líneas.** ¿Los puntos rojo oscuro y rojos están agrupados en unos pocos sitios o repartidos por todo el municipio? De eso depende qué hace más falta: despejar unos cuantos tramos de línea o revisar toda la red.

**Cuántos centros caerían fuera de los edificios.** Cuente con sus edificios, como en la primera pieza, cuántos centroides no tocan su contorno. Cuantos más edificios de forma compleja y contornos multiparte tenga el municipio, más habrá.

**Otros intervalos.** Si su archivo de intervalos no tiene cinco, en el diccionario `band_colours` tiene que haber el mismo número de colores. El script se detendrá y lo dirá si no es así. Los colores para otro número de intervalos se pueden tomar también de ColorBrewer: el esquema YlOrRd existe de tres a nueve colores.

## Tres preguntas para pensar

1. ¿Por qué en el mapa general del municipio los edificios se muestran como puntos y no como contornos?

:::{dropdown} Respuesta
A la escala en la que se ve todo el municipio, aproximadamente entre 1:100 000 y 1:120 000, una casa de 10 por 10 metros es más o menos una décima de milímetro: no se ve con ningún color. El tamaño del punto se define en milímetros del mapa, y se ve a cualquier escala.
:::

2. ¿En qué es mejor `native:pointonsurface` que `native:centroids` para nuestros puntos?

:::{dropdown} Respuesta
El centroide de un edificio de forma compleja o de varias partes puede caer fuera del edificio: en el patio, en la calle. En Lena hay 75 edificios así, y el punto más alejado está a 55 metros de su casa. `pointonsurface` pone siempre el punto sobre el propio objeto.
:::

3. ¿Para qué coteja el script los colores con los intervalos del archivo de intervalos antes de montar el renderizador?

:::{dropdown} Respuesta
El renderizador por categorías no dibuja los objetos cuyo valor no tiene categoría. Si en el archivo de intervalos aparece un intervalo sin color, sus casas simplemente desaparecerán del mapa, y es fácil no darse cuenta. La comprobación de la entrada detiene el script con un mensaje claro.
:::

## Tres ejercicios

1. ¿De qué color son los puntos del tercer intervalo? Tome el color del renderizador de la capa de puntos `saved`.

:::{dropdown} Respuesta
```python
saved_categories = saved.renderer().categories()
```

```python
saved_categories[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#fd8d3c'
```

Naranja. La lista de categorías la guardamos antes en una variable: de una copia tomada en una sola línea, el símbolo desaparece.
:::

2. El núcleo está importado, y los intervalos están leídos en `bands`. ¿En qué intervalos caerán las casas a 25 metros justos y a 100 metros justos de la línea?

:::{dropdown} Respuesta
```python
core.band_for_distance(25, bands), core.band_for_distance(100, bands)
```

```
(3, 5)
```

El límite inferior pertenece al intervalo, y el superior, no: 25 metros ya es el tercer intervalo, y 100 metros, ya el quinto.
:::

3. ¿En cuántos edificios residenciales la línea más cercana es del mapa de OpenStreetMap? Cuéntelo con la capa de puntos `saved`.

:::{dropdown} Respuesta
```python
len([f for f in saved.getFeatures() if f["line_source"] == "OSM"])
```

```
1939
```

1939 edificios. La capa de puntos ha heredado todos los campos de la capa de intervalos, así que con ella se puede contar todo lo mismo que con los edificios.
:::

## Notas y fuentes

1. LineReach, pliego de condiciones `docs/SPEC.md`: apartado 5 (resultado 1), apartado 7 (la capa con cada edificio se queda en manos del usuario). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Centroids. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#centroids> ; Point on surface. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#point-on-surface> (consultado el 20.12.2026).
3. QGIS Python API 4.4: `QgsMarkerSymbol` <https://qgis.org/pyqgis/4.4/core/QgsMarkerSymbol.html> ; `QgsRendererCategory` <https://qgis.org/pyqgis/4.4/core/QgsRendererCategory.html> ; `QgsCategorizedSymbolRenderer` <https://qgis.org/pyqgis/4.4/core/QgsCategorizedSymbolRenderer.html> ; `QgsColorBrewerColorRamp` <https://qgis.org/pyqgis/4.4/core/QgsColorBrewerColorRamp.html> (consultado el 20.12.2026).
4. C. Brewer, M. Harrower, ColorBrewer 2.0: esquemas de color para mapas, esquema YlOrRd. <https://colorbrewer2.org/> (consultado el 20.12.2026).
5. M. Harrower, C. A. Brewer, «ColorBrewer.org: An Online Tool for Selecting Colour Schemes for Maps», The Cartographic Journal, 40 (1), 2003, págs. 27–37. <https://doi.org/10.1179/000870403235002042>
6. Las respuestas del código las obtuvimos el 20.12.2026 en QGIS 4.4.0 (macOS) con la capa de intervalos (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026).
