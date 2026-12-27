---
title: "La hoja del diseño de impresión, el mapa en ella y el PDF"
---

## Dónde lo dejamos

Cada edificio residencial de Lena tiene su intervalo de distancia a la línea más cercana, y en el mapa del proyecto estos edificios se muestran como puntos con los colores de los intervalos. La capa de puntos `buildings_points` son 4183 puntos, uno en cada edificio residencial, con los campos de la capa de intervalos: el número de viviendas (`numberOfDwellings`), la distancia al eje de la línea más cercana (`distance_m`), el mapa de esa línea (`line_source`), la clase de tensión (`voltage_class`) y el número de intervalo (`band`). Los puntos rojo oscuro están a menos de 10 metros; los grises, a 100 metros o más. Junto a ella, en el proyecto, están las tres capas de líneas, `lines_btn`, `lines_osm` y `lines_ideas`, y el límite del municipio, `boundary`. Todas las capas están en EPSG:25830, en metros.

De momento, este mapa solo vive en la ventana de QGIS. A los bomberos o al 112 no se les puede mandar una ventana de QGIS: les hace falta un archivo que se abra en cualquier ordenador y se imprima en una hoja normal.

Hoy ponemos el mapa de intervalos en una hoja A4 y guardamos esa hoja en PDF.

Los archivos y las capas de la lección. Tres nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `buildings_points` | **capa de puntos** | un punto en cada edificio residencial, con los colores de los intervalos; está en el archivo de edificios `output/buildings.gpkg` |
| capas `lines_btn`, `lines_osm`, `lines_ideas` | **capas de líneas** | las líneas BTN, OpenStreetMap e IDEAS del archivo de líneas `output/lines.gpkg` |
| capa `boundary` | **capa del límite** | el límite del municipio de Lena |
| diseño de impresión `LineReach bands` | **diseño de impresión** | nuevo: una hoja A4 con el mapa de intervalos; se guarda en el proyecto de QGIS |
| `scripts/06_04_layout_pdf.py` | **script del diseño** | nuevo: construye el diseño de impresión y lo guarda en PDF |
| `output/lena_bands.pdf` | **PDF del mapa de intervalos** | nuevo: la hoja del diseño de impresión en un archivo PDF |

## Dónde estamos en el proyecto

LineReach responde a la pregunta: qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La primera versión de la herramienta, la 0.1, responde a la primera mitad de la pregunta: quién vive cerca de las líneas. Ya está calculado todo lo que le hace falta: la distancia de cada edificio residencial a la línea más cercana, el intervalo de cada edificio, la tabla por parroquias con las cifras pequeñas suprimidas y el mapa de intervalos en la ventana de QGIS.

Ahora hay que entregar el resultado a la gente. Quienes van a actuar, los bomberos, el 112, la distribuidora y el municipio, necesitan un mapa que se pueda abrir, imprimir y poner encima de la mesa. En QGIS, un mapa así se monta en una hoja que se llama **diseño de impresión** (print layout): en la hoja van el mapa, la leyenda, la escala y las atribuciones de las fuentes, y la hoja entera se guarda en PDF [1, 2].

Montamos el diseño de impresión en dos pasos. Hoy, la propia hoja, el mapa en ella y el PDF. El paso siguiente, la leyenda, la barra de escala y las atribuciones de las fuentes de los datos. Hasta ese paso, nuestro PDF es un borrador para nosotros mismos, y no lo entregamos fuera: las licencias del catastro, la BTN, OpenStreetMap e IDEAS exigen que la atribución de la fuente esté junto a los datos, y en la hoja de hoy todavía no está. Después del diseño de impresión quedará la comprobación de las distancias en la ortofoto, y la versión 0.1 estará lista.

Para el LineReach study importa que la hoja se monte con un script, y no a mano en la ventana de QGIS. Un mapa así se puede volver a construir cualquier día, con datos nuevos o para otro municipio, y saldrá igual: cualquiera que repita el cálculo obtendrá la misma hoja.

## Preparación: el proyecto y las capas

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta cinco capas: `buildings_points`, `lines_btn`, `lines_osm`, `lines_ideas` y `boundary`. Si no está la capa de puntos `buildings_points` (por ejemplo, porque después del script de colores `scripts/06_03_band_colours.py` no se guardó el proyecto), volvemos a ejecutar el script de colores: añadirá la capa al proyecto. Después guardamos el proyecto (**Project → Save**).

El proyecto nos hará falta en cada línea de la lección, así que le damos un nombre corto:

```python
project = QgsProject.instance()
```

`QgsProject.instance()` es el proyecto de QGIS abierto en este momento. Ahora lo tenemos en la consola con el nombre `project`.

## Qué queremos saber

Cómo poner el mapa de intervalos en una hoja de papel del tamaño que queramos y guardar esa hoja en un archivo que se abra en cualquier ordenador.

La idea de la lección:

```
QgsPrintLayout: the sheet, A4 portrait, 210 x 297 mm
        |
        | QgsLayoutItemMap: a rectangle on the sheet that shows the map
        |   attemptMove(QgsLayoutPoint(10, 10))      where its corner is, mm
        |   attemptResize(QgsLayoutSize(190, 277))   how big it is, mm
        |   setLayers([...])                         which layers it draws
        |   zoomToExtent(boundary)                   which part of the ground it shows
        v
the layout "LineReach bands" in the project
        |
        | QgsLayoutExporter: the sheet to a file
        v
output/lena_bands.pdf
```

El esquema se lee de arriba abajo. Arriba está la hoja: un rectángulo vacío de papel A4, en vertical, de 210 por 297 milímetros. En la hoja ponemos el rectángulo del mapa. Este rectángulo tiene cuatro ajustes, y todos están escritos a su derecha: dónde está su esquina superior izquierda, de qué tamaño es, qué capas se dibujan en él y qué trozo de terreno se ve en él. La posición y el tamaño van en milímetros de la hoja; el trozo de terreno, en metros sobre el terreno. La hoja con el mapa se convierte en un diseño de impresión con el nombre `LineReach bands` y se guarda en el proyecto de QGIS. Abajo está el último paso: el diseño de impresión se convierte en un archivo PDF.

La palabra «hoja» va aquí al pie de la letra. El diseño de impresión es una hoja de papel en la que colocamos objetos, y cada objeto se describe igual que en una hoja de verdad: la distancia al borde y el tamaño, en milímetros. El mapa es uno de esos objetos. Hoy será el único; la leyenda, la barra de escala y las atribuciones son objetos iguales, y los pondremos en la hoja en el paso siguiente.

Paso a paso:

1. **La hoja.** Un diseño de impresión vacío y el tamaño de su página.
2. **El mapa del diseño.** El rectángulo del mapa: dónde está, de qué tamaño es, qué capas tiene y qué trozo de terreno.
3. **La hoja, a un archivo PDF.** Guardar el diseño de impresión en PDF.

La habilidad nueva de la lección es montar un diseño de impresión con código y guardarlo en PDF. El código pertenece a la capa de QGIS: el diseño de impresión es parte del proyecto de QGIS, y sin QGIS no existe.

La comprobación de la lección: la escala del mapa del diseño que calcula QGIS coincide con la escala calculada a mano a partir de las dimensiones del municipio y del tamaño del rectángulo del mapa; y en el propio archivo PDF está escrito el tamaño de página A4.

## Datos de partida

No hay datos nuevos: en la hoja van la capa de puntos (catastro, edición del 21.08.2026), las capas de líneas (BTN, edición del 26.06.2026; OpenStreetMap, datos hasta el 13.12.2026; IDEAS, mapa 1:5000, vuelo de 2003) y la capa del límite (servicio de IDEAS, Unidades Administrativas), todas en EPSG:25830. Las atribuciones:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

Son justo estas líneas las que tendrán que estar en la hoja antes de que el PDF se pueda entregar a nadie.

## Pieza 1. La hoja

El diseño de impresión, en PyQGIS, es `QgsPrintLayout` (print layout, diseño para imprimir) [3]. Necesita saber de qué proyecto toma las capas:

```python
layout = QgsPrintLayout(project)
```

Un diseño de impresión nuevo está completamente vacío: no tiene ni siquiera una página. El método `initializeDefaults` le pone una página de tamaño estándar:

```python
layout.initializeDefaults()
```

Las páginas del diseño de impresión están en su conjunto de páginas, `pageCollection()`, y se pueden tomar por número, como los elementos de una lista, desde cero. Tomamos la primera y única:

```python
page = layout.pageCollection().page(0)
```

Le preguntamos su tamaño: la anchura, la altura y las unidades:

```python
page.pageSize().width(), page.pageSize().height(), page.pageSize().units()
```

```
(297.0, 210.0, <LayoutUnit.Millimeters: 0>)
```

297 por 210 milímetros es una hoja A4 en horizontal: la anchura es mayor que la altura. Las unidades son milímetros: en el diseño de impresión todo se mide en milímetros de papel, no en metros de terreno.

La hoja horizontal no nos sirve. Vemos por qué. Tomamos la capa del límite y le preguntamos su extensión, el rectángulo en el que cabe el límite: su anchura y su altura en metros:

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
boundary.extent().width(), boundary.extent().height()
```

```
(22321.122399999993, 26841.30740000028)
```

El municipio de Lena mide 22,3 kilómetros de oeste a este y 26,8 kilómetros de norte a sur: es más alto que ancho. Una figura así queda mejor en una hoja vertical; si no, a los lados quedarán márgenes vacíos, y el mapa mismo saldrá más pequeño. Cuánto más pequeño lo calcularemos en «Sus datos»; ahora simplemente damos la vuelta a la hoja.

Un tamaño en la hoja se da con dos números, la anchura y la altura. Para eso, PyQGIS tiene `QgsLayoutSize`: un tamaño en milímetros [3]. El A4 vertical mide 210 de ancho y 297 de alto:

```python
page.setPageSize(QgsLayoutSize(210, 297))
```

```python
page.pageSize().width(), page.pageSize().height()
```

```
(210.0, 297.0)
```

La hoja está en vertical. Lo último es el nombre. Con este nombre se verá el diseño de impresión en el proyecto de QGIS:

```python
layout.setName("LineReach bands")
```

```python
layout.name()
```

```
'LineReach bands'
```

**En pocas palabras:** `QgsPrintLayout` es el diseño de impresión, una hoja para imprimir; `initializeDefaults` le pone una página A4, y `setPageSize(QgsLayoutSize(anchura, altura))` cambia su tamaño en milímetros.

## Pieza 2. El mapa del diseño

En la hoja todavía no hay nada. El mapa del diseño es un objeto del diseño de impresión, `QgsLayoutItemMap` (layout item, un objeto de la hoja; map, un mapa) [3]. Se crea para un diseño de impresión concreto:

```python
map_item = QgsLayoutItemMap(layout)
```

Para cualquier objeto de la hoja hay dos preguntas: dónde está y de qué tamaño es.

Dónde está es la posición de su esquina superior izquierda, la distancia al borde izquierdo y al borde superior de la hoja. La posición la da `QgsLayoutPoint`: un punto de la hoja, también en milímetros [3]. Nos separamos 10 milímetros de los bordes:

```python
map_item.attemptMove(QgsLayoutPoint(10, 10))
```

De qué tamaño es: otra vez `QgsLayoutSize`. La hoja mide 210 milímetros de ancho; si a la izquierda y a la derecha dejamos 10, para el mapa quedan 210 − 20 = 190. De alto, 297 − 20 = 277:

```python
map_item.attemptResize(QgsLayoutSize(190, 277))
```

En los nombres de los métodos aparece la palabra attempt, «intento»: mover y cambiar el tamaño. Un intento, porque algunos objetos tienen sus propias limitaciones de posición y tamaño, y el diseño de impresión puede ajustar ambas cosas. El mapa no tiene limitaciones así. Comprobamos qué ha salido. `positionWithUnits()` responde con la posición del objeto en la hoja, y `sizeWithUnits()`, con su tamaño, los dos en las unidades de la hoja, en nuestro caso milímetros:

```python
map_item.positionWithUnits().x(), map_item.positionWithUnits().y(), map_item.sizeWithUnits().width(), map_item.sizeWithUnits().height()
```

```
(10.0, 10.0, 190.0, 277.0)
```

La esquina del mapa está a 10 milímetros de los bordes izquierdo y superior, y el mapa mide 190 por 277 milímetros.

La tercera pregunta es qué capas dibujar. Si no decimos nada, el mapa del diseño dibujará todas las capas activadas del proyecto, y en el proyecto hay doce, entre ellas las zonas, los municipios de Asturias y las parroquias. En una hoja para los bomberos sobran. Indicamos nosotros las capas que hacen falta. La lista la montamos igual que la lista de nombres de capas del comienzo de la lección, solo que ahora tomamos las propias capas por su nombre:

```python
layers = [project.mapLayersByName(name)[0] for name in ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]]
```

`mapLayersByName(name)` responde con una lista de las capas con ese nombre, y `[0]` toma la primera. Le damos la lista al mapa:

```python
map_item.setLayers(layers)
```

```python
[layer.name() for layer in map_item.layers()]
```

```
['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary']
```

El orden de esta lista es el orden de dibujo: la primera capa se dibuja encima de todas, y la última, debajo de todas. Por eso, los puntos de los edificios van primero, y nada los tapará, y el límite va el último: queda de fondo bajo todo lo demás.

La cuarta pregunta es qué trozo de terreno mostrar. Nos hace falta todo el municipio, es decir, la extensión de la capa del límite `boundary`, que ya tomamos en la primera pieza. El método `zoomToExtent` elige la escala del mapa de forma que todo ese rectángulo quepa en el rectángulo del mapa del diseño:

```python
map_item.zoomToExtent(boundary.extent())
```

¿Qué escala ha salido?

```python
round(map_item.scale())
```

```
117480
```

Escala 1:117 480: un milímetro de la hoja son 117,48 metros de terreno. ¿Y qué trozo de terreno se ve ahora en el mapa?

```python
map_item.extent().width(), map_item.extent().height()
```

```
(22321.122399999993, 32541.846867368557)
```

De ancho, exactamente la anchura del municipio, 22 321 metros. De alto, 32 542 metros, más que la altura del municipio, 26 841 metros. ¿Por qué? Las proporciones del rectángulo del mapa del diseño y del municipio son distintas. El mapa del diseño es más alargado: 277 a 190, y el municipio, 26 841 a 22 321. QGIS toma la escala con la que el municipio cabe a lo ancho y a lo alto, y a lo ancho ha tocado exactamente los bordes, mientras que arriba y abajo ha quedado una franja de terreno fuera del límite.

Falta poner el mapa en la hoja y guardar el diseño de impresión en el proyecto. Un objeto se pone en la hoja con el método `addLayoutItem`:

```python
layout.addLayoutItem(map_item)
```

Y los diseños de impresión del proyecto los guarda su administrador de diseños, `layoutManager()`. Le añadimos el nuestro:

```python
project.layoutManager().addLayout(layout)
```

```
True
```

`True`: el diseño de impresión se ha añadido. Ahora se ve en QGIS: **Project → Layouts → LineReach bands** lo abre en la ventana del diseño. Allí se puede ver cómo queda la hoja, e incluso mover el mapa con el ratón. Guardamos el proyecto (**Project → Save**): el diseño de impresión se guarda en el archivo del proyecto.

**En pocas palabras:** el mapa del diseño es un objeto `QgsLayoutItemMap`; `attemptMove(QgsLayoutPoint(x, y))` coloca su esquina, `attemptResize(QgsLayoutSize(anchura, altura))` da su tamaño, `setLayers`, las capas (la primera, encima), y `zoomToExtent`, el trozo de terreno; `addLayoutItem` lo pone en la hoja, y `layoutManager().addLayout` guarda el diseño de impresión en el proyecto.

## Pieza 3. La hoja, a un archivo PDF

El diseño de impresión vive de momento en el proyecto de QGIS. Para obtener un archivo hay que exportarlo: de eso se encarga `QgsLayoutExporter` (exporter, el que exporta) [3]. Primero decidimos dónde va el archivo. Su sitio es la carpeta de resultados `output` de la carpeta de trabajo, junto al archivo de edificios:

```python
pdf_file = Path(project.homePath()) / "output" / "lena_bands.pdf"
```

`project.homePath()` es la carpeta del proyecto de QGIS; `Path` hace con ella una ruta, y `/` añade a la ruta la carpeta y el nombre del archivo.

El exportador se crea para un diseño de impresión concreto:

```python
exporter = QgsLayoutExporter(layout)
```

Y lo guarda en PDF con el método `exportToPdf`. Necesita la ruta del archivo como texto y los ajustes del PDF. Los ajustes por defecto nos sirven: `QgsLayoutExporter.PdfExportSettings()` son esos ajustes.

```python
exporter.exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
```

```
<ExportResult.Success: 0>
```

`Success`: el archivo está escrito. Si está en el disco y qué tamaño tiene, en kilobytes:

```python
pdf_file.exists(), pdf_file.stat().st_size // 1024
```

```
(True, 413)
```

El archivo existe, 413 kilobytes. `stat().st_size` es el tamaño del archivo en bytes, y `// 1024` hace la división entera entre 1024 y da kilobytes.

**En pocas palabras:** `QgsLayoutExporter(diseño).exportToPdf(ruta, ajustes)` guarda el diseño de impresión en PDF y responde `Success` si todo ha ido bien.

## Al archivo del script

Lo reunimos todo en el script del diseño. Qué tiene de nuevo respecto a la consola:

- **Las dimensiones de la hoja, los márgenes y la lista de capas, en el apartado de los datos.** El tamaño del mapa del diseño lo calcula el script a partir de las dimensiones de la hoja y de los márgenes.
- **La comprobación de la entrada:** las cinco capas están en el proyecto y todas en EPSG:25830.
- **Una segunda ejecución.** En el proyecto no puede haber dos diseños de impresión con el mismo nombre. Si el diseño `LineReach bands` ya existe, el script primero lo quita del proyecto y después lo construye de nuevo.
- **La comprobación del resultado:** la escala del mapa coincide con la calculada a mano, y el diseño de impresión está en el proyecto.
- **El guardado:** el PDF del mapa de intervalos, con la comprobación de que el archivo se ha escrito.
- **Un aviso en la cabecera:** es un borrador, sin leyenda, sin barra de escala y sin atribuciones de las fuentes, y no se entrega fuera.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `06_04_layout_pdf.py`. Es el **script del diseño**, y así lo llamaremos hasta el final del libro.

```python
# A print layout: an A4 sheet with the map of distance bands of the municipality,
# kept in the project as the layout "LineReach bands" and exported to output/lena_bands.pdf.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layers
# buildings_points, lines_btn, lines_osm, lines_ideas and boundary in the project.
# A draft: legend, scale bar and data attributions are not on the sheet yet, so the PDF is not handed out.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003);
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)

from pathlib import Path

from qgis.core import (QgsLayoutExporter, QgsLayoutItemMap, QgsLayoutPoint, QgsLayoutSize,
                       QgsPrintLayout, QgsProject)

# Take the data
layout_name = "LineReach bands"
page_width_mm = 210                      # A4, portrait
page_height_mm = 297
margin_mm = 10
map_layers = ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]  # the first is drawn on top
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
pdf_file = Path(project.homePath()) / "output" / "lena_bands.pdf"

# Check the input
layers = []
for name in map_layers:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers.append(found[0])
boundary = layers[-1]
print(f"layers on the map: {', '.join(map_layers)}")

# Calculate
manager = project.layoutManager()
old_layout = manager.layoutByName(layout_name)
if old_layout:
    manager.removeLayout(old_layout)
    print(f"the old layout {layout_name} removed from the project")

layout = QgsPrintLayout(project)
layout.initializeDefaults()
layout.setName(layout_name)
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(page_width_mm, page_height_mm))

map_width_mm = page_width_mm - 2 * margin_mm
map_height_mm = page_height_mm - 2 * margin_mm
map_item = QgsLayoutItemMap(layout)
map_item.attemptMove(QgsLayoutPoint(margin_mm, margin_mm))
map_item.attemptResize(QgsLayoutSize(map_width_mm, map_height_mm))
map_item.setLayers(layers)
map_item.zoomToExtent(boundary.extent())
layout.addLayoutItem(map_item)
manager.addLayout(layout)

# Check the result
expected_scale = max(boundary.extent().width() / (map_width_mm / 1000),
                     boundary.extent().height() / (map_height_mm / 1000))
if abs(map_item.scale() - expected_scale) > 1:
    raise ValueError(f"scale 1:{map_item.scale():.0f}, expected 1:{expected_scale:.0f}")
if manager.layoutByName(layout_name) is None:
    raise ValueError(f"the layout {layout_name} is not in the project")
print(f"layout {layout.name()}: page {page_width_mm} x {page_height_mm} mm, "
      f"map {map_width_mm} x {map_height_mm} mm, scale 1:{round(map_item.scale())}")

# Save
result = QgsLayoutExporter(layout).exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
if result != QgsLayoutExporter.Success:
    raise ValueError(f"the PDF was not written: {result}")
print(f"saved: {pdf_file.name}, {pdf_file.stat().st_size // 1024} KB")
```

Líneas que en la consola no estaban:

| Línea | Qué hace |
|---|---|
| `', '.join(map_layers)` | junta los nombres de la lista en una sola cadena, separados por coma y espacio, para imprimirlos |
| `manager.layoutByName(layout_name)` | el diseño de impresión con ese nombre, si está en el proyecto; si no, `None` |
| `if old_layout:` | la condición se cumple cuando se ha encontrado el diseño; `None` no la cumple |
| `manager.removeLayout(old_layout)` | quita el diseño de impresión antiguo del proyecto, para que el nuevo ocupe su lugar |
| `page_width_mm - 2 * margin_mm` | la anchura del mapa: la hoja menos los dos márgenes, a izquierda y derecha |
| `boundary.extent().width() / (map_width_mm / 1000)` | el denominador de la escala con la que el municipio cabe exactamente a lo ancho en el mapa: los metros de terreno divididos entre los metros de papel (los milímetros divididos entre 1000) |
| `max(..., ...)` | de los dos denominadores, a lo ancho y a lo alto, tomamos el mayor: con él, el municipio cabe en los dos sentidos |
| `abs(map_item.scale() - expected_scale) > 1` | `abs` es el valor de un número sin signo; si las escalas difieren en más de una unidad, el script se detiene |
| `{map_item.scale():.0f}` | la escala en una f-string, sin decimales |
| `result != QgsLayoutExporter.Success` | si el exportador no ha respondido `Success`, no hay archivo, y el script se detiene |

## Lo ejecutamos

Guardamos el script del diseño (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
layers on the map: buildings_points, lines_btn, lines_osm, lines_ideas, boundary
the old layout LineReach bands removed from the project
layout LineReach bands: page 210 x 297 mm, map 190 x 277 mm, scale 1:117480
saved: lena_bands.pdf, 413 KB
```

La segunda línea aparece porque el diseño de impresión con este nombre ya lo habíamos montado en la consola: el script lo ha quitado y lo ha construido de nuevo. La escala es la misma, 1:117 480, y el archivo, el mismo, 413 kilobytes. Guardamos el proyecto (**Project → Save**).

## Comprobamos el resultado por una segunda vía

**La escala, a mano.** La escala es cuántos metros de terreno corresponden a un metro de papel. El mapa del diseño mide 190 milímetros de ancho, es decir, 0,190 metros, y 277 milímetros de alto, 0,277 metros. Dividimos las dimensiones del municipio entre las dimensiones del mapa:

```python
round(boundary.extent().width() / 0.190), round(boundary.extent().height() / 0.277)
```

```
(117480, 96900)
```

A lo ancho, el municipio cabe con una escala de 1:117 480; a lo alto, ya con 1:96 900. Para que quepa en los dos sentidos hace falta el denominador mayor, es decir, la escala más pequeña, 1:117 480. Es exactamente la que ha elegido QGIS. Esto explica también las franjas de arriba y de abajo: a lo alto, al municipio le bastaría una escala mayor.

**El diseño de impresión, en el proyecto.** Le pedimos al administrador de diseños los nombres de todos los diseños de impresión del proyecto:

```python
[layout.name() for layout in QgsProject.instance().layoutManager().layouts()]
```

```
['LineReach bands']
```

Un solo diseño de impresión, el nuestro: el antiguo, el de la consola, lo ha quitado el script, y no hay dos iguales.

**El tamaño de la página, en el propio PDF.** Dentro de un archivo PDF, el tamaño de cada página está escrito en la línea `/MediaBox [...]`: cuatro números, la esquina inferior izquierda y la superior derecha de la página [5]. Leemos el archivo como bytes y buscamos esas líneas. `read_bytes()` lee el archivo entero como bytes. Para buscar usamos `re`, el módulo de Python para buscar en un texto con un patrón (regular expression, expresión regular) [8]. La consola de QGIS 4.4 lo carga ella misma al arrancar, igual que `sys` y `Path`, así que aquí no hace falta `import`. Si la consola responde aun así `NameError: name 're' is not defined`, ejecutamos `import re` y repetimos la línea. `re.findall(patrón, texto)` busca en un texto todos los sitios que encajan con el patrón y responde con la lista de ellos. Nuestro patrón es todo lo que va entre corchetes después de `/MediaBox`. Se lee por partes:

| Parte del patrón | Qué significa |
|---|---|
| `/MediaBox` y un espacio | esos caracteres, tal cual |
| `\[` | el corchete de apertura; la barra invertida de delante quiere decir «el corchete mismo», porque sin ella los corchetes tienen una función propia dentro de un patrón |
| `(` y `)` | a la respuesta solo va lo que queda entre los paréntesis |
| `[^\]]*` | cualquier carácter que no sea el corchete de cierre, tantos seguidos como haya |
| `\]` | el corchete de cierre |

Delante de las comillas del patrón hay dos letras. La `b` indica que el patrón también es de bytes, como el archivo. La `r` (raw, «tal cual») le pide a Python que no toque las barras invertidas del patrón y se las pase al módulo `re` sin cambios.

```python
pdf_file = Path(QgsProject.instance().homePath()) / "output" / "lena_bands.pdf"
```

```python
re.findall(rb"/MediaBox \[([^\]]*)\]", pdf_file.read_bytes())
```

```
[b'0 0 595.000000 842.000000', b' 0 0 595 842 ']
```

La página va del punto 0, 0 al punto 595, 842. En la respuesta hay dos anotaciones, aunque la página es una sola; el tamaño es el mismo en las dos, y solo cambia la forma de escribir los números. Ocurre que el archivo se ha escrito en dos veces. Primero, QGIS ha pasado la hoja a PDF. Después ha añadido al final del archivo los datos que dicen a qué lugar del terreno corresponde el mapa y, con ellos, una copia nueva de la descripción de la página [3]. En PDF es lo habitual: los cambios se añaden al final del archivo sin borrar lo anterior, y el programa que abre el archivo toma la última anotación [5]. Estos números no son milímetros: en PDF, las longitudes se miden en puntos, y un punto es 1/72 de pulgada [5]. Una pulgada tiene 25,4 milímetros, así que los puntos se pasan a milímetros así: se dividen entre 72 y se multiplican por 25,4.

```python
round(595 / 72 * 25.4), round(842 / 72 * 25.4)
```

```
(210, 297)
```

210 por 297 milímetros: un A4 vertical, la hoja que indicamos.

**A simple vista.** Abrimos `output/lena_bands.pdf` (doble clic sobre el archivo en el Finder de macOS, en el Explorador de archivos de Windows o en el gestor de archivos de Linux). Una hoja vertical, márgenes blancos alrededor del mapa, el límite de Lena ocupa el mapa a lo ancho, y arriba y abajo se ve una franja fuera del límite. Los puntos de los edificios quedan encima de las líneas, y el límite, de fondo. Los colores de las líneas y del límite son los que tienen esas capas en el proyecto; sus símbolos los definiremos junto con la leyenda. La misma hoja en QGIS: **Project → Layouts → LineReach bands**.

```{figure} ../images/ch06-04-draft-pdf.png
:alt: El PDF de borrador del mapa de intervalos: una hoja A4 vertical, el municipio de Lena ocupando el mapa a lo ancho, los edificios residenciales como puntos con los colores de los intervalos, las tres capas de líneas y el límite del municipio; en la hoja todavía no hay leyenda, ni barra de escala, ni atribuciones de las fuentes. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

El PDF de borrador del mapa de intervalos: una hoja A4 vertical, el municipio de Lena ocupando el mapa a lo ancho, los edificios residenciales como puntos con los colores de los intervalos, las tres capas de líneas y el límite del municipio; en la hoja todavía no hay leyenda, ni barra de escala, ni atribuciones de las fuentes. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Dato curioso

¿Por qué la hoja A4 mide justo 210 por 297 milímetros? Los números parecen casuales, pero detrás hay una geometría sencilla. Las dimensiones de la serie A las fija la norma internacional ISO 216 [4]. Todas las hojas de esta serie son semejantes entre sí: el lado largo es al corto como la raíz de dos. Precisamente con esa proporción, una hoja cortada por la mitad, en perpendicular al lado largo, da dos hojas de las mismas proporciones: un A3 por la mitad da dos A4, y un A4 por la mitad, dos A5 [7]. Lo comprobamos con el A4:

```python
297 / 210, 2 ** 0.5
```

```
(1.4142857142857144, 1.4142135623730951)
```

La proporción de los lados del A4 y la raíz de dos coinciden hasta la cuarta cifra decimal: los lados están redondeados al milímetro.

La hoja mayor de la serie, el A0, se eligió para que su superficie fuera un metro cuadrado, y cada hoja siguiente es la mitad de la anterior [7]. El A0 mide 841 por 1189 milímetros. Su superficie en milímetros cuadrados:

```python
841 * 1189
```

```
999949
```

Un millón menos 51 milímetros cuadrados, es decir, un metro cuadrado. Un A4 es un A0 cortado por la mitad cuatro veces: la dieciseisava parte de un metro cuadrado. Por eso el papel se vende por el peso del metro cuadrado: un paquete de A4 de 80 gramos por metro cuadrado son 5 gramos por hoja.

Para nosotros, esto tiene una ventaja práctica. Un mapa montado en A4 se amplía sin deformarse a A3 o A2: las proporciones de la hoja son las mismas, y solo cambia la escala.

## Secretos del programador

**En la hoja, milímetros; en el terreno, metros.** La posición y el tamaño de los objetos del diseño de impresión se dan en milímetros de papel, y la extensión del mapa, en metros del sistema de referencia de coordenadas de las capas. Lo único que los une es la escala. Si se confunden, el mapa saldrá de kilómetros o de fracciones de milímetro.

**El orden de las capas en el mapa del diseño es el orden de la lista.** La primera capa de `setLayers` se dibuja encima. Los puntos van primero; el fondo, el último.

**Un diseño de impresión que se puede repetir.** Un script que añade algo al proyecto añadiría en la segunda ejecución otro igual. Por eso, el script busca primero un diseño de impresión con el mismo nombre y lo quita. Así el script se puede ejecutar cuantas veces se quiera, y en el proyecto siempre hay un solo diseño.

**Una medida, un sitio.** Las dimensiones de la hoja y los márgenes están una sola vez en el apartado de los datos, y el tamaño del mapa lo calcula el script a partir de ellos. Si apetecen márgenes de 15 milímetros, cambia una línea, y el mapa se hace más pequeño solo.

## Términos nuevos

| Término | Qué significa |
|---|---|
| diseño de impresión (print layout), `QgsPrintLayout(proyecto)` | una hoja para imprimir con objetos en ella; se guarda en el proyecto de QGIS |
| `initializeDefaults()` | pone en un diseño de impresión vacío una página de tamaño estándar |
| `pageCollection().page(0)` | la primera página del diseño de impresión |
| `QgsLayoutSize(anchura, altura)` | un tamaño en la hoja, por defecto en milímetros |
| `QgsLayoutPoint(x, y)` | un punto de la hoja: la distancia al borde izquierdo y al superior, por defecto en milímetros |
| mapa del diseño, `QgsLayoutItemMap(diseño)` | el objeto del diseño de impresión que muestra un mapa |
| `attemptMove`, `attemptResize` | colocar un objeto en la hoja y darle su tamaño |
| `setLayers(lista)` | qué capas dibuja el mapa del diseño; la primera, encima |
| `zoomToExtent(extensión)` | elegir la escala para que la extensión entera quepa en el mapa del diseño |
| `scale()` | el denominador de la escala del mapa del diseño |
| `addLayoutItem(objeto)` | poner un objeto en la hoja |
| administrador de diseños, `layoutManager()` | donde el proyecto guarda sus diseños de impresión: `addLayout`, `layoutByName`, `removeLayout`, `layouts` |
| `QgsLayoutExporter(diseño)` | convierte un diseño de impresión en un archivo |
| `exportToPdf(ruta, ajustes)` | guarda el diseño de impresión en PDF; la respuesta `Success` significa que el archivo se ha escrito |
| punto (point) | la unidad de longitud en PDF: 1/72 de pulgada |
| patrón de búsqueda (regular expression), `re.findall(patrón, texto)` | la forma de escribir qué se busca en un texto; `re.findall` responde con la lista de todos los sitios que encajan con él |

## Si algo falla

**`ValueError: the project has no layer buildings_points`**: en el proyecto no está la capa de puntos o una de las capas de líneas. Lo más frecuente es que no se guardara el proyecto después del script de colores. Ejecutamos el script de colores, guardamos el proyecto y volvemos a ejecutar el script del diseño.

**Un segundo diseño de impresión con el mismo nombre no se añade.** El administrador de diseños no acepta dos diseños de impresión con el mismo nombre:

```python
second = QgsPrintLayout(QgsProject.instance())
```

```python
second.setName("LineReach bands")
```

```python
QgsProject.instance().layoutManager().addLayout(second)
```

```
False
```

`False`: el diseño de impresión no se ha añadido, y no llegará al PDF. Por eso, el script del diseño quita el diseño antiguo antes de añadir el nuevo.

**El mapa del diseño ha salido de otro tamaño.** El mapa tiene una segunda forma de mostrar un trozo de terreno, `setExtent`. Muestra exactamente el rectángulo de terreno indicado, sin franjas, pero para eso cambia el tamaño del propio mapa del diseño:

```python
test_layout = QgsPrintLayout(QgsProject.instance())
```

```python
test_map = QgsLayoutItemMap(test_layout)
```

```python
test_map.attemptResize(QgsLayoutSize(190, 277))
```

```python
test_map.setExtent(boundary.extent())
```

```python
test_map.sizeWithUnits().width(), test_map.sizeWithUnits().height()
```

```
(190.0, 228.47634247998457)
```

Pedimos un mapa de 277 milímetros de alto y hemos obtenido 228,5: `setExtent` ha ajustado la altura del mapa a las proporciones del municipio. Cuando el tamaño del mapa del diseño importa, y siempre importa si en la hoja hay otros objetos, usamos `zoomToExtent`: cambia la escala y no toca el tamaño del mapa.

**El PDF sale vacío, sin mapa.** El mapa se ha creado, pero no se ha puesto en la hoja: se ha olvidado `layout.addLayoutItem(map_item)`. Un objeto que no está en la hoja no llega al PDF.

## Sus datos

El script del diseño funciona para cualquier municipio que tenga la capa de puntos, las capas de líneas y la capa del límite. Con sus datos, merece la pena mirar tres cosas.

**Hoja vertical u horizontal.** Calcule la escala para las dos posiciones de la hoja, como en el apartado «Comprobamos el resultado por una segunda vía»: para cada una, dos divisiones, a lo ancho y a lo alto, y de las dos respuestas, la mayor. La hoja que dé el denominador menor es la buena: en ella, el mapa sale más grande. Para Lena, la hoja vertical da 1:117 480. En la horizontal, el mapa mediría 277 milímetros de ancho y 190 de alto:

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.190))
```

```
141270
```

1:141 270, una escala 1,2 veces más pequeña: para Lena es mejor la hoja vertical. Si el municipio es alargado de oeste a este, ganará la horizontal, y entonces, en el apartado de los datos del script, la anchura y la altura de la hoja se intercambian.

**Cuánto terreno queda fuera del límite.** Mire `map_item.extent()` después de `zoomToExtent`: cuánto mayor es que la extensión del límite y por qué lados. Unas franjas grandes significan que la forma de la hoja se ajusta mal a la forma del municipio.

**Si sale pequeño.** A una escala de 1:117 480, un milímetro de la hoja son unos 117 metros. Un punto de 1,2 milímetros cubre sobre el terreno unos 140 metros. Para una vista general del municipio es suficiente; para distinguir calles concretas hace falta una hoja mayor o un mapa de un trozo de terreno más pequeño.

## Tres preguntas para pensar

1. ¿Por qué la posición y el tamaño del mapa del diseño se dan en milímetros, y el trozo de terreno, en metros?

:::{dropdown} Respuesta
Son dos cosas distintas. Los milímetros son el tamaño del papel: una hoja A4 es igual para cualquier mapa. Los metros son el tamaño del terreno en el sistema de referencia de coordenadas de las capas. Lo que los une es la escala: cuántos metros de terreno corresponden a un milímetro de la hoja.
:::

2. ¿Por qué en el mapa de Lena en una hoja vertical han quedado franjas de terreno arriba y abajo, y a los lados no?

:::{dropdown} Respuesta
Las proporciones son distintas: el mapa del diseño es más alargado que el municipio. QGIS elige una escala con la que el municipio quepa en los dos sentidos. A lo ancho toca exactamente los bordes, y a lo alto queda sitio, que ocupa el terreno de fuera del límite.
:::

3. ¿Por qué nuestro PDF todavía no se puede entregar a nadie?

:::{dropdown} Respuesta
En la hoja no están las atribuciones de las fuentes de los datos, y las licencias del catastro, la BTN, OpenStreetMap e IDEAS exigen que la atribución esté junto a los datos. Tampoco están la leyenda y la barra de escala, sin las cuales el mapa no se puede leer: no se entiende qué significa el color de un punto ni qué distancia de terreno corresponde a un centímetro.
:::

## Tres ejercicios

1. ¿Qué escala tendría el mapa en una hoja A3 vertical, de 297 por 420 milímetros, con los mismos márgenes de 10 milímetros? Calcúlelo en la consola, sin diseño de impresión; la capa del límite es `boundary`.

:::{dropdown} Respuesta
El mapa del diseño medirá 297 − 20 = 277 milímetros de ancho y 420 − 20 = 400 de alto, es decir, 0,277 y 0,400 metros.

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.400))
```

```
80582
```

1:80 582. La escala es mayor que en el A4, 1:117 480, 1,46 veces mayor: un poco más que la raíz de dos (1,41). También en el A3 el municipio toca los bordes a lo ancho, y los márgenes siguen siendo de 10 milímetros, así que en una hoja grande ocupan una parte menor: el ancho del mapa ha pasado de 190 a 277 milímetros, 277 / 190 = 1,46 veces.
:::

2. ¿Cuántos edificios residenciales de Lena están a menos de 25 metros de una línea? Cuéntelo con la capa de puntos.

:::{dropdown} Respuesta
```python
points = QgsProject.instance().mapLayersByName("buildings_points")[0]
```

```python
len([f for f in points.getFeatures() if f["band"] <= 2])
```

```
228
```

228 edificios: los intervalos 1 y 2, a menos de 10 metros y de 10 a 25. Es una cifra exploratoria.
:::

3. ¿Cuántas viviendas hay en los edificios del primer intervalo, a menos de 10 metros de una línea? Cuéntelo con la capa de puntos `points`.

:::{dropdown} Respuesta
```python
sum(f["numberOfDwellings"] for f in points.getFeatures() if f["band"] == 1)
```

```
151
```

151 viviendas. `sum` suma el número de viviendas de todos los edificios cuyo `band` es igual a 1. La capa de puntos ha heredado los campos de la capa de intervalos, así que con ella se cuenta lo mismo que con los edificios.
:::

## Notas y fuentes

1. LineReach, pliego de condiciones `docs/SPEC.md`: apartado 5 (resultado 1), apartado 7 (la capa con cada edificio se queda en manos del usuario). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. QGIS User Guide 4.4, Laying out the maps. <https://docs.qgis.org/4.4/en/docs/user_manual/print_composer/index.html> (consultado el 21.12.2026).
3. QGIS Python API 4.4: `QgsPrintLayout` <https://qgis.org/pyqgis/4.4/core/QgsPrintLayout.html> ; `QgsLayoutItemMap` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemMap.html> ; `QgsLayoutSize` <https://qgis.org/pyqgis/4.4/core/QgsLayoutSize.html> ; `QgsLayoutPoint` <https://qgis.org/pyqgis/4.4/core/QgsLayoutPoint.html> ; `QgsLayoutExporter` <https://qgis.org/pyqgis/4.4/core/QgsLayoutExporter.html> ; `QgsLayoutManager` <https://qgis.org/pyqgis/4.4/core/QgsLayoutManager.html> (consultado el 21.12.2026). El ajuste `appendGeoreference` de `QgsLayoutExporter.PdfExportSettings` está activado por defecto: código fuente de QGIS 4.4, `src/core/layout/qgslayoutexporter.h`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/layout/qgslayoutexporter.h> (consultado el 27.12.2026).
4. ISO 216:2007, Writing paper and certain classes of printed matter — Trimmed sizes — A and B series, and indication of machine direction. <https://www.iso.org/standard/36631.html>
5. ISO 32000-1:2008, Document management — Portable document format — Part 1: PDF 1.7, apartado 8.3.2.3 (la unidad de longitud por defecto es 1/72 de pulgada), el diccionario de página con `MediaBox` y el apartado 7.5.6 «Incremental Updates» (los cambios se añaden al final del archivo); copia libre de Adobe. <https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf>
6. Las respuestas del código las obtuvimos el 21.12.2026 en QGIS 4.4.0 (macOS) con la capa de puntos (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026). Las celdas añadidas después se ejecutaron el 27.12.2026 en Python 3.13: son Python puro y sus respuestas no dependen de la versión.
7. M. Kuhn, International standard paper sizes: la proporción de los lados es la raíz de dos, y la superficie del A0, un metro cuadrado. <https://www.cl.cam.ac.uk/~mgk25/iso-paper.html> (consultado el 21.12.2026).
8. Python Software Foundation, The Python Standard Library, «re — Regular expression operations», `re.findall`. <https://docs.python.org/3/library/re.html> (consultado el 27.12.2026).
