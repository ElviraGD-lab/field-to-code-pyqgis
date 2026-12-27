---
title: "La leyenda, la escala y las atribuciones de las fuentes"
---

## Dónde lo dejamos

El mapa de intervalos ya está en la hoja. En el proyecto de QGIS está el diseño de impresión `LineReach bands`: una hoja A4 vertical, de 210 por 297 milímetros, y en ella un mapa de 190 por 277 milímetros a escala 1:117 480. En el mapa hay cinco capas: la capa de puntos `buildings_points` (los edificios residenciales con los colores de los intervalos), las tres capas de líneas `lines_btn`, `lines_osm`, `lines_ideas` y la capa del límite `boundary`. El script del diseño guarda esta hoja en el PDF del mapa de intervalos, `output/lena_bands.pdf`.

Pero este PDF es un borrador. En la hoja no hay ni una palabra: no se entiende qué significan los colores de los puntos y de las líneas, cuántos metros hay en un centímetro del mapa ni de dónde salen los datos. Una hoja así no se puede entregar a los bomberos, y las condiciones de uso de los datos directamente prohíben mostrarlos sin la atribución de la fuente.

Hoy ponemos en la hoja todo lo que convierte una imagen en un mapa: el título, la leyenda, la barra de escala y las atribuciones de las fuentes. Después, el PDF se podrá entregar.

Los archivos y las capas de la lección. Un nombre es nuevo, y así lo llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `buildings_points` | **capa de puntos** | un punto en cada edificio residencial, con los colores de los intervalos |
| capas `lines_btn`, `lines_osm`, `lines_ideas` | **capas de líneas** | las líneas BTN, OpenStreetMap e IDEAS |
| capa `boundary` | **capa del límite** | el límite del municipio de Lena |
| diseño de impresión `LineReach bands` | **diseño de impresión** | la hoja A4 con el mapa de intervalos; se guarda en el proyecto de QGIS |
| `scripts/06_04_layout_pdf.py` | **script del diseño** | construye la hoja de borrador: solo el mapa |
| `scripts/06_05_print_map.py` | **script del mapa para imprimir** | nuevo: construye la hoja terminada (título, mapa, leyenda, barra de escala y atribuciones de las fuentes) y la guarda en PDF |
| `output/lena_bands.pdf` | **PDF del mapa de intervalos** | la hoja del diseño de impresión en PDF; hoy, el script del mapa para imprimir escribirá en su lugar la hoja terminada |

## Dónde estamos en el proyecto

LineReach responde a la pregunta: qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La primera versión de la herramienta, la 0.1, responde a la primera mitad de la pregunta: quién vive cerca de las líneas. Ya está todo calculado: la distancia de cada edificio residencial a la línea más cercana, el intervalo de cada edificio y la tabla por parroquias con las cifras pequeñas suprimidas. También hay una hoja de borrador con el mapa.

Hoy, el mapa se convierte en un resultado que se puede entregar: a los bomberos, al 112, a la distribuidora y al municipio. Para eso, en la hoja tiene que haber tres cosas. La leyenda, para que quien vea el mapa por primera vez entienda qué significa cada color. La barra de escala, para que en una copia impresa se pueda estimar una distancia a ojo. Y las atribuciones de las fuentes, porque lo exigen las condiciones de uso de los datos del catastro, la BTN, OpenStreetMap e IDEAS: los datos se pueden usar solo si junto a ellos se nombra la fuente [1, 4, 6].

Después de esto, para la versión 0.1 quedarán dos pasos. El primero, la comprobación de las distancias en la ortofoto: si lo que ha calculado la herramienta coincide con lo que se ve en la imagen. El segundo, un mapa de dónde no coinciden los tres mapas de líneas. Con ellos, la versión 0.1 estará lista.

Para el LineReach study, la hoja terminada también importa: las atribuciones de las fuentes y la escala son parte obligatoria de cualquier mapa de un artículo científico, y una hoja montada con un script se puede volver a construir para cualquier municipio.

## Preparación: el proyecto, las capas y el diseño de impresión de borrador

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [7]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta cinco capas: la capa de puntos, las tres capas de líneas y la capa del límite. Comprobamos también el diseño de impresión de borrador: en **Project → Layouts**, en la lista tiene que estar `LineReach bands`. Si no está (por ejemplo, porque no se guardó el proyecto después del script del diseño), abrimos en el editor de la consola el script del diseño `scripts/06_04_layout_pdf.py` y pulsamos **Run Script**.

Damos nombres cortos al proyecto, a las cinco capas y a la capa del límite:

```python
project = QgsProject.instance()
```

```python
layers = [project.mapLayersByName(name)[0] for name in ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]]
```

```python
boundary = layers[-1]
```

`mapLayersByName(name)` responde con una lista de las capas con ese nombre, y `[0]` toma la primera. La lista `layers` va en el orden en que las capas se dibujarán en el mapa del diseño: la primera, encima. La capa del límite es la última, la número `-1`. Su extensión, la anchura y la altura en metros, nos hará falta para comprobar la escala:

```python
boundary.extent().width(), boundary.extent().height()
```

```
(22321.122399999993, 26841.30740000028)
```

## Qué queremos saber

Cómo conseguir que quien vea la hoja por primera vez lo entienda todo con ella: qué se muestra, qué significa cada color, qué distancia hay en un centímetro y de dónde salen los datos.

La idea de la lección:

```
the sheet, A4 portrait
+--------------------------------------------+
| title          QgsLayoutItemLabel          |  10 mm
| +----------------------------------------+ |  20 mm
| |                                        | |
| |  map           QgsLayoutItemMap        | |
| |  (symbols of the lines and boundary:   | |
| |   QgsLineSymbol, QgsFillSymbol)        | |
| |                                        | |
| +----------------------------------------+ |  200 mm
| legend         QgsLayoutItemLegend         |  204 mm
| scale bar      QgsLayoutItemScaleBar       |  252 mm
| attributions   QgsLayoutItemLabel          |  270 mm
+--------------------------------------------+  297 mm
```

El esquema es la propia hoja, dibujada de arriba abajo, y a la derecha, a qué distancia del borde superior empieza cada objeto. Arriba, a 10 milímetros del borde, el título. Debajo, de 20 a 200 milímetros, el mapa. Es más bajo que en la hoja de borrador: debajo hace falta sitio para tres objetos. A partir de 204 milímetros, la leyenda; a partir de 252, la barra de escala; a partir de 270, las atribuciones de las fuentes. El título y las atribuciones son el mismo objeto, una etiqueta, solo que con distinto texto y distinto tamaño de letra. Entre paréntesis, dentro del mapa, están los símbolos de las líneas y del límite: hay que definirlos antes que la leyenda, porque la leyenda muestra los símbolos que tienen las capas.

Paso a paso:

1. **Los símbolos de las líneas y del límite.** Cada mapa de líneas, su color; el límite, solo el contorno.
2. **La hoja y el mapa.** Lo mismo que en la hoja de borrador, solo que el mapa es más bajo.
3. **Las etiquetas.** El título y las atribuciones de las fuentes.
4. **La leyenda.** Solo las cinco capas del mapa, con nombres comprensibles.
5. **La barra de escala.** Tres segmentos de 2 kilómetros.

La habilidad nueva de la lección es poner en la hoja, además del mapa, otros tres objetos, las etiquetas, la leyenda y la barra de escala [2], y unir la leyenda y la barra de escala con el mapa. El código pertenece a la capa de QGIS.

La comprobación de la lección: la escala del mapa calculada a mano coincide con la de QGIS, y la longitud de un segmento de la barra de escala en la hoja, con la calculada a mano; en la leyenda hay exactamente cinco filas de capas con nuestros nombres; las atribuciones de la hoja coinciden palabra por palabra con las atribuciones de los datos.

## Datos de partida

No hay datos nuevos: en la hoja van la capa de puntos (catastro, edición del 21.08.2026), las capas de líneas (BTN, edición del 26.06.2026; OpenStreetMap, datos hasta el 13.12.2026; IDEAS, mapa 1:5000, vuelo de 2003) y la capa del límite (servicio de IDEAS, Unidades Administrativas), todas en EPSG:25830. Las atribuciones son las que hoy irán a la hoja:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

Los colores de las líneas los tomamos del esquema cualitativo Paired de ColorBrewer [5].

## Pieza 1. Los símbolos de las líneas y del límite

La leyenda muestra cada capa con su símbolo. Vemos cómo están coloreadas ahora nuestras cinco capas:

```python
[layer.renderer().type() for layer in layers]
```

```
['categorizedSymbol', 'singleSymbol', 'singleSymbol', 'singleSymbol', 'singleSymbol']
```

La capa de puntos tiene un renderizador por categorías, por intervalos, que definimos nosotros. Las otras cuatro tienen un renderizador de símbolo único (`singleSymbol`): todos los objetos de la capa se dibujan igual. El símbolo mismo lo eligió QGIS al azar cuando se añadió la capa al proyecto, así que ahora las líneas y el límite tienen colores aleatorios, y el límite, además, un relleno sólido.

El símbolo para puntos ya lo hicimos: `QgsMarkerSymbol.createSimple` con un diccionario de propiedades. Los símbolos de las líneas y de las superficies son de la misma familia, con el mismo método `createSimple` [3]: para las líneas, `QgsLineSymbol`; para las superficies, `QgsFillSymbol`. Hacemos el símbolo de las líneas BTN, una línea azul de 0,4 milímetros de grosor:

```python
line_btn = QgsLineSymbol.createSimple({"color": "#1f78b4", "width": "0.4"})
```

```python
line_btn.color().name(), line_btn.width(), line_btn.type()
```

```
('#1f78b4', 0.4, <SymbolType.Line: 1>)
```

El color, el grosor en milímetros y el tipo: un símbolo para líneas (`Line`). Le damos este símbolo al renderizador de la capa de líneas BTN. El renderizador de símbolo único guarda un solo símbolo, y el método `setSymbol` lo sustituye:

```python
layers[1].renderer().setSymbol(line_btn)
```

```python
layers[1].renderer().symbol().color().name()
```

```
'#1f78b4'
```

Ahora, las líneas de OpenStreetMap, en verde, y las de IDEAS, en morado. El símbolo se puede hacer directamente dentro de los paréntesis de `setSymbol`, sin darle nombre:

```python
layers[2].renderer().setSymbol(QgsLineSymbol.createSimple({"color": "#33a02c", "width": "0.4"}))
```

```python
layers[3].renderer().setSymbol(QgsLineSymbol.createSimple({"color": "#6a3d9a", "width": "0.4"}))
```

Por qué justo estos colores. Los tres mapas de líneas son tres fuentes, no tres escalones de una misma magnitud: ninguna es «mayor» que otra. Para categorías así, sin orden, se usa un esquema cualitativo, en el que los colores se distinguen por el tono, no por la luminosidad. El azul, el verde y el morado son del esquema Paired [5]; se distinguen enseguida de los puntos rojos y amarillos de los intervalos.

Queda el límite. No le hace falta relleno: debajo están las líneas y los puntos, y un color sólido solo estorba. Un símbolo para superficies sin relleno, con un contorno negro de 0,4 milímetros:

```python
outline = QgsFillSymbol.createSimple({"style": "no", "outline_color": "#000000", "outline_width": "0.4"})
```

```python
outline.type()
```

```
<SymbolType.Fill: 2>
```

| Propiedad | Qué significa |
|---|---|
| `"style": "no"` | sin relleno: la superficie es transparente |
| `"outline_color": "#000000"` | el color del contorno: negro |
| `"outline_width": "0.4"` | el grosor del contorno en milímetros del mapa |

```python
boundary.renderer().setSymbol(outline)
```

Comprobamos los colores de las tres capas de líneas con una sola instrucción. `layers[1:4]` es un trozo de la lista del número 1 al número 4, sin incluir el 4: las tres capas de líneas.

```python
[layer.renderer().symbol().color().name() for layer in layers[1:4]]
```

```
['#1f78b4', '#33a02c', '#6a3d9a']
```

Los símbolos cambian en las propias capas del proyecto: la ventana del mapa de QGIS también dibujará las líneas y el límite con los símbolos nuevos. Es justo lo que queremos: el mapa de la ventana y el mapa del diseño, iguales.

**En pocas palabras:** los símbolos de líneas y de superficies son `QgsLineSymbol.createSimple` y `QgsFillSymbol.createSimple`, de la misma familia que el símbolo de puntos; `renderer().setSymbol(símbolo)` le pone el símbolo a una capa con renderizador de símbolo único.

## Pieza 2. La hoja y el mapa

La hoja la montamos igual que la de borrador: el diseño de impresión, una página A4 vertical y el nombre.

```python
layout = QgsPrintLayout(project)
```

```python
layout.initializeDefaults()
```

```python
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(210, 297))
```

```python
layout.setName("LineReach bands")
```

El mapa del diseño empieza ahora a 20 milímetros del borde superior, no a 10: encima irá el título. Y es más bajo, 180 milímetros en lugar de 277: debajo hace falta sitio para la leyenda, la barra de escala y las atribuciones.

```python
map_item = QgsLayoutItemMap(layout)
```

```python
map_item.attemptMove(QgsLayoutPoint(10, 20))
```

```python
map_item.attemptResize(QgsLayoutSize(190, 180))
```

```python
map_item.setLayers(layers)
```

```python
map_item.zoomToExtent(boundary.extent())
```

```python
layout.addLayoutItem(map_item)
```

```python
round(map_item.scale())
```

```
149118
```

La escala se ha hecho más pequeña: 1:149 118 en lugar de 1:117 480. El mapa es más bajo, y el municipio es más alto que ancho: ahora toca los bordes del mapa a lo alto. Es el precio del sitio para la leyenda, y lo comprobaremos a mano al final de la lección.

**En pocas palabras:** la hoja y el mapa, como en la hoja de borrador; el mapa es más bajo, así que la escala es más pequeña.

## Pieza 3. Las etiquetas

Cualquier texto de la hoja es un objeto `QgsLayoutItemLabel` (label, etiqueta) [3]. Empezamos por el título:

```python
title = QgsLayoutItemLabel(layout)
```

```python
title.setText("Lena: residential buildings by distance to the nearest power line")
```

¿Con qué tipo de letra escribirá la etiqueta este texto? El aspecto del texto se guarda en el formato de texto, `textFormat()`. Le preguntamos el tamaño de letra y las unidades:

```python
title.textFormat().size(), title.textFormat().sizeUnit()
```

```
(10.0, <RenderUnit.Points: 4>)
```

10 puntos. El punto es una unidad tipográfica, 1/72 de pulgada, unos 0,35 milímetros. Para el título hacemos las letras más grandes, de 12 puntos. El formato de texto es un objeto aparte: lo tomamos de la etiqueta, cambiamos el tamaño y se lo devolvemos.

```python
title_format = title.textFormat()
```

```python
title_format.setSize(12)
```

```python
title.setTextFormat(title_format)
```

Ponemos la etiqueta en la hoja y la colocamos a 10 milímetros de los bordes izquierdo y superior:

```python
layout.addLayoutItem(title)
```

```python
title.attemptMove(QgsLayoutPoint(10, 10))
```

El tamaño de una etiqueta es incómodo de dar a mano: depende del texto y del tipo de letra. El método `adjustSizeToText` ajusta el tamaño del objeto al texto:

```python
title.adjustSizeToText()
```

```python
round(title.sizeWithUnits().width()), round(title.sizeWithUnits().height())
```

```
(111, 5)
```

El título ocupa 111 por 5 milímetros: cabe entre el borde superior de la hoja y el mapa.

Las atribuciones de las fuentes son una etiqueta igual, solo que con un texto de cinco líneas y letras más pequeñas. Primero ponemos las cinco líneas de las atribuciones en una lista, exactamente como están escritas en «Datos de partida»:

```python
credit_lines = ["Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21", "Obra derivada de BTN 2026 CC-BY 4.0 ign.es", "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright", "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)", "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)"]
```

La etiqueta necesita un solo texto, y tenemos una lista de cadenas. El método `join` une las cadenas de la lista en una sola, poniendo entre ellas aquello sobre lo que se llama. Aquí es `"\n"`, el carácter de salto de línea: cada atribución irá en su propia línea.

```python
credits = QgsLayoutItemLabel(layout)
```

```python
credits.setText("\n".join(credit_lines))
```

Las letras, de 7 puntos: las atribuciones tienen que leerse, pero sin disputarle la atención al mapa.

```python
credits_format = credits.textFormat()
```

```python
credits_format.setSize(7)
```

```python
credits.setTextFormat(credits_format)
```

```python
layout.addLayoutItem(credits)
```

```python
credits.attemptMove(QgsLayoutPoint(10, 270))
```

```python
credits.adjustSizeToText()
```

```python
round(credits.sizeWithUnits().width()), round(credits.sizeWithUnits().height())
```

```
(169, 15)
```

El primer número es la anchura de la etiqueta: la marca la línea más larga, y tiene que ser menor de 190 milímetros, la anchura de la hoja sin los márgenes. El segundo es la altura, 15 milímetros: las atribuciones empiezan a 270 milímetros y terminan hacia 285, y la hoja mide 297. Hasta el borde inferior quedan 12 milímetros.

**En pocas palabras:** cualquier texto de la hoja es un `QgsLayoutItemLabel`; `setText` da el texto; `textFormat()` y `setTextFormat`, el tipo de letra y su tamaño en puntos, y `adjustSizeToText` ajusta el tamaño de la etiqueta al texto.

## Pieza 4. La leyenda

La leyenda es un objeto `QgsLayoutItemLegend` [3]. Tiene que saber qué mapa explica: se une al mapa con el método `setLinkedMap`.

```python
legend = QgsLayoutItemLegend(layout)
```

```python
legend.setLinkedMap(map_item)
```

¿Qué mostrará la leyenda? Sus filas salen del árbol de capas, el mismo que vemos en el panel **Layers**. La raíz de ese árbol es `model().rootGroup()`, y `children()`, lo que contiene:

```python
legend_root = legend.model().rootGroup()
```

```python
[node.name() for node in legend_root.children()]
```

```
['buildings_points', 'buildings_bands', 'lines_ideas', 'lines_osm', 'lines_btn', 'buildings_distance', 'residential_buildings', 'parishes', 'boundary', 'zone_1km', 'zone_20km', 'municipalities']
```

Las doce capas del proyecto. Por defecto, la leyenda repite todo el árbol de capas del proyecto y lo sigue: si aparece una capa en el proyecto, aparece también en la leyenda. A nosotros solo nos hacen falta las cinco capas del mapa, y con nombres nuestros. Para eso, la leyenda se pasa al modo manual, `Manual`: hace una copia del árbol de capas y a partir de ahí trabaja solo con la copia.

```python
legend.setSyncMode(Qgis.LegendSyncMode.Manual)
```

Es importante tomar la raíz de nuevo, ya de la copia. El nombre antiguo `legend_root` sigue apuntando al árbol de capas del propio proyecto, y todo lo que quitáramos de él desaparecería del proyecto.

```python
legend_root = legend.model().rootGroup()
```

Ahora quitamos de la copia todas las capas que no están en el mapa. El bucle recorre todas las capas del proyecto; `layer not in layers` es «la capa no está en nuestra lista», y `removeLayer` la quita del árbol de la leyenda. Es una sola celda de la consola, de tres líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
for layer in project.mapLayers().values():
    if layer not in layers:
        legend_root.removeLayer(layer)
```

```python
[node.name() for node in legend_root.children()]
```

```
['buildings_points', 'lines_ideas', 'lines_osm', 'lines_btn', 'boundary']
```

Las cinco capas del mapa. Pero a una persona en un parque de bomberos `lines_osm` no le dice nada. Damos nombres comprensibles a las filas de la leyenda. Los ponemos en un diccionario: la clave es el nombre de la capa, y el valor, el nombre en la leyenda.

```python
legend_names = {"buildings_points": "Residential buildings, distance to the nearest line", "lines_btn": "Power lines, BTN", "lines_osm": "Power lines, OpenStreetMap", "lines_ideas": "Power lines, IDEAS 1:5000", "boundary": "Municipal boundary"}
```

Aquí hay una trampa. Cada fila del árbol es un nodo de capa, y el nodo tiene un nombre. Pero por defecto el nodo no tiene nombre propio: muestra el nombre de la propia capa, y `setName`, en un nodo así, cambia el nombre de la propia capa en el proyecto [3]. Si renombráramos directamente el nodo `lines_btn`, en el proyecto desaparecería la capa `lines_btn`, y todos nuestros scripts que buscan la capa por su nombre dejarían de encontrarla. Tomamos el nodo de la capa de líneas BTN y le preguntamos de quién es el nombre que muestra:

```python
node = legend_root.findLayer(layers[1])
```

```python
node.name(), node.useLayerName()
```

```
('lines_btn', True)
```

`useLayerName()` es `True`: el nodo muestra el nombre de la capa. Primero le decimos que va a tener un nombre propio, y solo después le damos ese nombre:

```python
node.setUseLayerName(False)
```

```python
node.setName("Power lines, BTN")
```

```python
node.name(), layers[1].name()
```

```
('Power lines, BTN', 'lines_btn')
```

El nodo de la leyenda tiene un nombre nuevo, y la capa del proyecto, el mismo de antes. Queda un último paso: la leyenda construye sus filas de antemano, y la fila de esta capa hay que reconstruirla con el nombre nuevo:

```python
legend.model().refreshLayerLegend(node)
```

Lo mismo para las cinco capas: un bucle, una sola celda de cinco líneas; después de la última, otra vez **Enter** en la línea vacía:

```python
for layer in layers:
    node = legend_root.findLayer(layer)
    node.setUseLayerName(False)
    node.setName(legend_names[layer.name()])
    legend.model().refreshLayerLegend(node)
```

```python
[node.name() for node in legend_root.children()]
```

```
['Residential buildings, distance to the nearest line', 'Power lines, IDEAS 1:5000', 'Power lines, OpenStreetMap', 'Power lines, BTN', 'Municipal boundary']
```

Y los nombres de las capas del proyecto, los mismos de antes:

```python
[layer.name() for layer in layers]
```

```
['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary']
```

Debajo del nombre de la capa de puntos, la leyenda mostrará por su cuenta cinco filas de intervalos: son las etiquetas de las categorías del renderizador, que definimos al colorear los puntos.

Lo último: el título de la leyenda no hace falta, porque la hoja ya tiene título, y la leyenda tiene diez filas, que en una sola columna ocuparían demasiado sitio. Hacemos dos columnas:

```python
legend.setTitle("")
```

```python
legend.setColumnCount(2)
```

```python
layout.addLayoutItem(legend)
```

```python
legend.attemptMove(QgsLayoutPoint(10, 204))
```

El tamaño de la leyenda no lo damos: la leyenda lo calcula sola a partir de sus filas.

**En pocas palabras:** la leyenda es un `QgsLayoutItemLegend` unido al mapa con `setLinkedMap`; en el modo manual, `Manual`, trabaja con una copia del árbol de capas; las capas que sobran se quitan con `removeLayer`, el nombre de una fila se cambia con `setUseLayerName(False)` y `setName`, y la fila se reconstruye con `refreshLayerLegend`; el nombre de la capa en el proyecto no cambia.

## Pieza 5. La barra de escala

La barra de escala es un objeto `QgsLayoutItemScaleBar` (scale bar, barra de escala) [3]. También se une al mapa: la longitud de sus segmentos la calcula con la escala de ese mapa.

```python
scale_bar = QgsLayoutItemScaleBar(layout)
```

El estilo de la barra, `"Single Box"`: una franja de segmentos negros y blancos alternos.

```python
scale_bar.setStyle("Single Box")
```

```python
scale_bar.setLinkedMap(map_item)
```

El método `applyDefaultSize` elige para la barra una longitud razonable en las unidades indicadas. Le pedimos kilómetros y vemos qué ha elegido:

```python
scale_bar.applyDefaultSize(Qgis.DistanceUnit.Kilometers)
```

```python
scale_bar.units(), scale_bar.unitsPerSegment(), scale_bar.numberOfSegments()
```

```
(<DistanceUnit.Kilometers: 1>, 2.5, 2)
```

Dos segmentos de 2,5 kilómetros. Contar de cabeza con saltos de 2,5 es incómodo; hacemos tres segmentos de 2 kilómetros, una barra de hasta 6 kilómetros:

```python
scale_bar.setUnitsPerSegment(2)
```

```python
scale_bar.setNumberOfSegments(3)
```

`setNumberOfSegmentsLeft(0)` quita los segmentos fraccionarios a la izquierda del cero: sirven cuando hay que medir partes de un segmento, y a nosotros nos bastan los kilómetros enteros.

```python
scale_bar.setNumberOfSegmentsLeft(0)
```

La etiqueta de las unidades, junto a la última cifra:

```python
scale_bar.setUnitLabel("km")
```

```python
layout.addLayoutItem(scale_bar)
```

```python
scale_bar.attemptMove(QgsLayoutPoint(10, 252))
```

**En pocas palabras:** la barra de escala es un `QgsLayoutItemScaleBar` unido al mapa con `setLinkedMap`; las unidades, `applyDefaultSize(Qgis.DistanceUnit.Kilometers)`; la longitud de un segmento, `setUnitsPerSegment`, y el número de segmentos, `setNumberOfSegments`.

## El diseño de impresión, al proyecto

Todos los objetos están en la hoja. Falta guardar el diseño de impresión en el proyecto. Pero en el proyecto ya está el diseño de borrador con el mismo nombre, `LineReach bands`, y el administrador de diseños no acepta dos diseños de impresión con el mismo nombre. Buscamos el antiguo y lo quitamos:

```python
old_layout = project.layoutManager().layoutByName("LineReach bands")
```

```python
old_layout.name()
```

```
'LineReach bands'
```

```python
project.layoutManager().removeLayout(old_layout)
```

```
True
```

```python
project.layoutManager().addLayout(layout)
```

```
True
```

Comprobamos otra vez que las capas del proyecto están en su sitio y que sus nombres no se han tocado:

```python
len(project.mapLayers()), [layer.name() for layer in layers]
```

```
(12, ['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary'])
```

Doce capas, y las cinco nuestras, con los mismos nombres. La hoja terminada: **Project → Layouts → LineReach bands**.

## Al archivo del script

Lo reunimos todo en el script del mapa para imprimir. El script construye la hoja entera, desde cero, así que el script del diseño de borrador no le hace falta. Qué tiene de nuevo respecto a la consola:

- **Todo lo que se puede cambiar, en el apartado de los datos:** el título, las dimensiones, los colores de las líneas, los nombres de la leyenda, los segmentos de la barra de escala y las atribuciones de las fuentes.
- **La comprobación de la entrada:** cada capa del mapa tiene su nombre en la leyenda.
- **La posición de la leyenda, la barra de escala y las atribuciones se calcula a partir del mapa:** la leyenda, 4 milímetros por debajo del mapa; la barra de escala, 52; las atribuciones, 70. Si cambia la altura del mapa, todo lo que está debajo se desplaza solo. Las tres distancias también están en el apartado de los datos: `legend_below_map_mm`, `scale_bar_below_map_mm` y `credits_below_map_mm`.
- **La comprobación del resultado:** la escala coincide con la calculada a mano; en la leyenda hay exactamente nuestros cinco nombres; las capas del proyecto no han perdido sus nombres; las atribuciones de la hoja coinciden con las atribuciones de los datos, y las atribuciones no se salen por el margen inferior.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `06_05_print_map.py`. Es el **script del mapa para imprimir**, y así lo llamaremos hasta el final del libro.

```python
# The map of distance bands ready to hand over: an A4 sheet with a title, the map, a legend,
# a scale bar and the attributions of every data source. Kept in the project as the layout
# "LineReach bands" and exported to output/lena_bands.pdf (the draft of the layout script is replaced).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layers
# buildings_points, lines_btn, lines_osm, lines_ideas and boundary in the project.
# Line colours: ColorBrewer, scheme Paired (colorbrewer2.org).

from pathlib import Path

from qgis.core import (Qgis, QgsFillSymbol, QgsLayoutExporter, QgsLayoutItemLabel,
                       QgsLayoutItemLegend, QgsLayoutItemMap, QgsLayoutItemScaleBar,
                       QgsLayoutPoint, QgsLayoutSize, QgsLineSymbol, QgsPrintLayout, QgsProject)

# Take the data
layout_name = "LineReach bands"
page_width_mm = 210                      # A4, portrait
page_height_mm = 297
margin_mm = 10
title_text = "Lena: residential buildings by distance to the nearest power line"
map_top_mm = 20
map_height_mm = 180
legend_below_map_mm = 4                  # from the bottom edge of the map down to the legend,
scale_bar_below_map_mm = 52              # to the scale bar
credits_below_map_mm = 70                # and to the attributions
map_layers = ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]  # the first is drawn on top
line_colours = {"lines_btn": "#1f78b4", "lines_osm": "#33a02c", "lines_ideas": "#6a3d9a"}
legend_names = {
    "buildings_points": "Residential buildings, distance to the nearest line",
    "lines_btn": "Power lines, BTN",
    "lines_osm": "Power lines, OpenStreetMap",
    "lines_ideas": "Power lines, IDEAS 1:5000",
    "boundary": "Municipal boundary",
}
km_per_segment = 2
segments = 3
credit_lines = [
    "Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21",
    "Obra derivada de BTN 2026 CC-BY 4.0 ign.es",
    "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
    "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 "
    "(Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)",
    "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 "
    "(Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)",
]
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
if sorted(legend_names) != sorted(map_layers):
    raise ValueError("every layer on the map needs a name in the legend")
print(f"layers on the map: {', '.join(map_layers)}")

# Calculate
for layer in layers:
    if layer.name() in line_colours:
        layer.renderer().setSymbol(QgsLineSymbol.createSimple({
            "color": line_colours[layer.name()],
            "width": "0.4",                  # millimetres on the map
        }))
        layer.triggerRepaint()
boundary.renderer().setSymbol(QgsFillSymbol.createSimple({
    "style": "no",                           # no fill: only the outline
    "outline_color": "#000000",
    "outline_width": "0.4",
}))
boundary.triggerRepaint()

manager = project.layoutManager()
old_layout = manager.layoutByName(layout_name)
if old_layout:
    manager.removeLayout(old_layout)
    print(f"the old layout {layout_name} removed from the project")
layout = QgsPrintLayout(project)
layout.initializeDefaults()
layout.setName(layout_name)
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(page_width_mm, page_height_mm))

title = QgsLayoutItemLabel(layout)
title.setText(title_text)
title_format = title.textFormat()
title_format.setSize(12)                 # points
title.setTextFormat(title_format)
layout.addLayoutItem(title)
title.attemptMove(QgsLayoutPoint(margin_mm, margin_mm))
title.adjustSizeToText()

map_width_mm = page_width_mm - 2 * margin_mm
map_item = QgsLayoutItemMap(layout)
map_item.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm))
map_item.attemptResize(QgsLayoutSize(map_width_mm, map_height_mm))
map_item.setLayers(layers)
map_item.zoomToExtent(boundary.extent())
layout.addLayoutItem(map_item)

legend = QgsLayoutItemLegend(layout)
legend.setLinkedMap(map_item)
legend.setSyncMode(Qgis.LegendSyncMode.Manual)
legend_root = legend.model().rootGroup()
for layer in project.mapLayers().values():
    if layer not in layers:
        legend_root.removeLayer(layer)
for layer in layers:
    node = legend_root.findLayer(layer)
    node.setUseLayerName(False)          # the legend gets its own name; the layer keeps its name
    node.setName(legend_names[layer.name()])
    legend.model().refreshLayerLegend(node)  # rebuild the lines of this layer in the legend
legend.setTitle("")
legend.setColumnCount(2)
layout.addLayoutItem(legend)
legend.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + legend_below_map_mm))

scale_bar = QgsLayoutItemScaleBar(layout)
scale_bar.setStyle("Single Box")
scale_bar.setLinkedMap(map_item)
scale_bar.applyDefaultSize(Qgis.DistanceUnit.Kilometers)
scale_bar.setUnitsPerSegment(km_per_segment)
scale_bar.setNumberOfSegments(segments)
scale_bar.setNumberOfSegmentsLeft(0)
scale_bar.setUnitLabel("km")
layout.addLayoutItem(scale_bar)
scale_bar.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + scale_bar_below_map_mm))

credits = QgsLayoutItemLabel(layout)
credits.setText("\n".join(credit_lines))
credits_format = credits.textFormat()
credits_format.setSize(7)                # points
credits.setTextFormat(credits_format)
layout.addLayoutItem(credits)
credits.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + credits_below_map_mm))
credits.adjustSizeToText()
manager.addLayout(layout)

# Check the result
expected_scale = max(boundary.extent().width() / (map_width_mm / 1000),
                     boundary.extent().height() / (map_height_mm / 1000))
if abs(map_item.scale() - expected_scale) > 1:
    raise ValueError(f"scale 1:{map_item.scale():.0f}, expected 1:{expected_scale:.0f}")
shown = [node.name() for node in legend.model().rootGroup().children()]
if sorted(shown) != sorted(legend_names.values()):
    raise ValueError(f"the legend shows {shown}")
for name in map_layers:
    if not project.mapLayersByName(name):
        raise ValueError(f"the layer {name} has lost its name in the project")
if credits.text().split("\n") != credit_lines:
    raise ValueError("the attributions on the sheet are not the attributions of the data")
bottom_mm = credits.positionWithUnits().y() + credits.sizeWithUnits().height()
if bottom_mm > page_height_mm - margin_mm:
    raise ValueError(f"the attributions end at {bottom_mm:.0f} mm, below the margin")
print(f"layout {layout.name()}: map {map_width_mm} x {map_height_mm} mm, scale 1:{round(map_item.scale())}")
print(f"legend: {len(shown)} entries; scale bar: {segments} x {km_per_segment} km; "
      f"attributions: {len(credit_lines)} lines, end at {bottom_mm:.0f} mm")

# Save
result = QgsLayoutExporter(layout).exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
if result != QgsLayoutExporter.Success:
    raise ValueError(f"the PDF was not written: {result}")
print(f"saved: {pdf_file.name}, {pdf_file.stat().st_size // 1024} KB")
```

Líneas que en la consola no estaban:

| Línea | Qué hace |
|---|---|
| `if layer.name() in line_colours:` | el símbolo de línea se pone solo a las capas que tienen color en el diccionario de colores: las tres capas de líneas |
| `layer.triggerRepaint()` | le pide a QGIS que vuelva a dibujar la capa en la ventana del mapa con el símbolo nuevo |
| `"Origen ... CC BY 4.0 "` y `"(Líneas ...)"` en dos líneas | Python une en una sola dos cadenas entre comillas seguidas: así, una atribución larga cabe a lo ancho de la pantalla |
| `map_top_mm + map_height_mm + legend_below_map_mm` | la parte superior de la leyenda: el borde inferior del mapa más la distancia del apartado de los datos, 4 milímetros |
| `credits.text().split("\n") != credit_lines` | `split("\n")` vuelve a cortar el texto de la etiqueta en líneas, y se comparan con la lista de atribuciones |
| `credits.positionWithUnits().y() + credits.sizeWithUnits().height()` | dónde terminan las atribuciones en la hoja: la parte superior de la etiqueta más su altura |

## Lo ejecutamos

Guardamos el script del mapa para imprimir (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
layers on the map: buildings_points, lines_btn, lines_osm, lines_ideas, boundary
the old layout LineReach bands removed from the project
layout LineReach bands: map 190 x 180 mm, scale 1:149118
legend: 5 entries; scale bar: 3 x 2 km; attributions: 5 lines, end at 285 mm
saved: lena_bands.pdf, 734 KB
```

La segunda línea: el script ha quitado el diseño de impresión que montamos en la consola y lo ha construido de nuevo. Escala 1:149 118, cinco nombres de capas en la leyenda, una barra de escala de tres segmentos de 2 kilómetros, y cinco líneas de atribuciones que terminan a 285 milímetros. El tamaño del archivo puede ser algo distinto: depende de los tipos de letra instalados en el sistema. Guardamos el proyecto (**Project → Save**): ahora contiene el diseño de impresión terminado y los nuevos símbolos de las líneas y del límite.

## Comprobamos el resultado por una segunda vía

**Qué hay en la hoja.** Tomamos del proyecto el diseño de impresión guardado y enumeramos de qué tipos son los objetos que tiene. `type(item).__name__` es el nombre del tipo del objeto:

```python
saved_layout = QgsProject.instance().layoutManager().layoutByName("LineReach bands")
```

```python
items = [type(item).__name__ for item in saved_layout.items()]
```

```python
sorted(items)
```

```
['QGraphicsRectItem', 'QgsLayoutItemLabel', 'QgsLayoutItemLabel', 'QgsLayoutItemLegend', 'QgsLayoutItemMap', 'QgsLayoutItemPage', 'QgsLayoutItemScaleBar']
```

Dos etiquetas, una leyenda, un mapa y una barra de escala. `QgsLayoutItemPage` es la propia página, y `QGraphicsRectItem`, el rectángulo auxiliar de la cuadrícula de la página: en él dibuja QGIS la cuadrícula de ayuda en la ventana del diseño, cuando está activada; en el PDF no está [8].

**La escala y la barra de escala, a mano.** Tomamos del diseño de impresión el mapa y la barra de escala. `isinstance(item, QgsLayoutItemMap)` responde `True` si el objeto es un mapa:

```python
scale_bars = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemScaleBar)]
```

```python
maps = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemMap)]
```

```python
round(maps[0].scale())
```

```
149118
```

A mano: el mapa mide 190 por 180 milímetros, 0,190 y 0,180 metros. Dividimos la anchura y la altura del municipio en metros entre la anchura y la altura del mapa en metros:

```python
round(boundary.extent().width() / 0.190), round(boundary.extent().height() / 0.180)
```

```
(117480, 149118)
```

A lo ancho, el municipio cabría con 1:117 480; a lo alto hace falta 1:149 118. Tomamos el denominador mayor, 1:149 118, exactamente como QGIS.

Si la barra de escala está unida precisamente a este mapa, y qué segmentos tiene:

```python
scale_bars[0].linkedMap() == maps[0], scale_bars[0].units(), scale_bars[0].unitsPerSegment(), scale_bars[0].numberOfSegments()
```

```
(True, <DistanceUnit.Kilometers: 1>, 2.0, 3)
```

Está unida, en kilómetros, con tres segmentos de 2. ¿Cuántos milímetros de la hoja tiene que ocupar un segmento? 2 kilómetros son 2000 metros, y a escala 1:149 118 eso son en la hoja 2000 / 149 118 metros; multiplicados por 1000, milímetros:

```python
round(2000 / maps[0].scale() * 1000, 1)
```

```
13.4
```

13,4 milímetros por segmento, y la barra entera, unos 40 milímetros. Ponemos una regla sobre la copia impresa o medimos en un programa para PDF al 100 %: el segmento de 0 a 2 medirá 13–14 milímetros.

**La leyenda.** Los nombres de las filas de la leyenda en el diseño de impresión guardado:

```python
legends = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemLegend)]
```

```python
[node.name() for node in legends[0].model().rootGroup().children()]
```

```
['Residential buildings, distance to the nearest line', 'Power lines, IDEAS 1:5000', 'Power lines, OpenStreetMap', 'Power lines, BTN', 'Municipal boundary']
```

Nuestros cinco nombres.

**Las atribuciones.** La primera línea de cada etiqueta de la hoja:

```python
labels = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemLabel)]
```

```python
[label.text().split("\n")[0] for label in labels]
```

```
['Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21', 'Lena: residential buildings by distance to the nearest power line']
```

Las atribuciones de las fuentes y el título. Y que las cinco líneas de las atribuciones coinciden palabra por palabra con las atribuciones de los datos ya lo ha comprobado el propio script.

**A simple vista.** Abrimos `output/lena_bands.pdf`. Arriba, el título. El mapa: el límite del municipio con un contorno negro sin relleno; las líneas BTN, azules; las de OpenStreetMap, verdes; las de IDEAS, moradas; y encima, los puntos de los edificios con los colores de los intervalos. Debajo del mapa, la leyenda en dos columnas: a la izquierda, los cinco intervalos; a la derecha, los tres mapas de líneas y el límite. Más abajo, la barra de escala 0–2–4–6 km y las cinco líneas de las atribuciones de las fuentes.

```{figure} ../images/ch06-05-print-map.png
:alt: El PDF terminado del mapa de intervalos: una hoja A4 vertical con el título, el mapa del municipio de Lena (los edificios residenciales como puntos con los colores de los intervalos, las líneas BTN, OpenStreetMap e IDEAS en colores distintos y el límite del municipio), la leyenda en dos columnas, la barra de escala y las atribuciones de las fuentes. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

El PDF terminado del mapa de intervalos: una hoja A4 vertical con el título, el mapa del municipio de Lena (los edificios residenciales como puntos con los colores de los intervalos, las líneas BTN, OpenStreetMap e IDEAS en colores distintos y el límite del municipio), la leyenda en dos columnas, la barra de escala y las atribuciones de las fuentes. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Dato curioso

¿Por qué las atribuciones de las fuentes suenan tan distintas, y por qué no se pueden abreviar en un solo «fuentes: catastro, IGN, OSM»? Cada atribución la dictan las condiciones de uso de sus datos.

Las líneas BTN y las de IDEAS se entregan con la licencia Creative Commons Attribution 4.0, CC BY 4.0. Su condición principal es la que está en su nombre, attribution, el reconocimiento de la autoría: quien comparte los datos tiene que conservar el nombre del autor, indicar si los datos se han modificado y dar un enlace a la licencia [6]. Por eso, la atribución de la BTN empieza con las palabras «Obra derivada»: no mostramos la BTN tal cual, la hemos procesado. OpenStreetMap entrega los datos con otra licencia, la Open Database License, y pide la atribución «© OpenStreetMap contributors» con un enlace a la página de derechos de autor [4]. Y el catastro pone su propia condición: nombrar a la Dirección General del Catastro como autora y titular de los datos [1].

Por eso, en la hoja hay cinco líneas, y no una. Cada una cumple la condición de su fuente, y si se quita, el uso de los datos pasa a ser una infracción, aunque todo lo demás esté bien hecho.

## Secretos del programador

**La familia `createSimple`.** Los puntos, las líneas y las superficies son tres símbolos de una misma familia: `QgsMarkerSymbol`, `QgsLineSymbol` y `QgsFillSymbol`. Todos tienen el mismo método `createSimple` con un diccionario de propiedades; las propiedades dependen del tipo: el punto tiene forma y tamaño; la línea, grosor; la superficie, relleno y contorno.

**El modo manual de la leyenda, antes de cualquier cambio.** Mientras la leyenda no está en modo manual, su árbol es el árbol de capas del propio proyecto. Todo lo que quitemos de él o renombremos se quitará o se renombrará en el proyecto. Por eso, primero `setSyncMode(Qgis.LegendSyncMode.Manual)`, después la raíz se toma de nuevo, y solo después se cambia.

**El nombre en la leyenda no es el nombre de la capa.** El nombre de la capa lo conocen nuestros scripts: con él la buscan. El nombre en la leyenda lo ve quien mira el mapa. Son dos cosas distintas, y `setUseLayerName(False)` las separa.

**Todo lo que está debajo del mapa se cuenta a partir del mapa.** La posición de la leyenda, la barra de escala y las atribuciones está escrita en el script con `map_top_mm + map_height_mm`: a partir del borde inferior del mapa. Si se cambia la altura del mapa, todo lo de debajo se desplaza solo, y nada se monta encima de nada.

## Términos nuevos

| Término | Qué significa |
|---|---|
| `QgsLineSymbol.createSimple(propiedades)` | un símbolo para líneas: color y grosor en milímetros |
| `QgsFillSymbol.createSimple(propiedades)` | un símbolo para superficies: relleno (`"style": "no"`, sin relleno), color y grosor del contorno |
| `renderer().setSymbol(símbolo)` | le pone el símbolo a una capa con renderizador de símbolo único |
| etiqueta, `QgsLayoutItemLabel(diseño)` | un texto en la hoja: `setText`, `textFormat()`, `setTextFormat`, `adjustSizeToText` |
| punto (point) | unidad del tamaño de letra: 1/72 de pulgada, unos 0,35 milímetros |
| `"\n".join(lista)` | une las cadenas de una lista en una sola, cada una en una línea nueva |
| leyenda, `QgsLayoutItemLegend(diseño)` | explica los símbolos del mapa; se une al mapa con `setLinkedMap` |
| modo manual de la leyenda, `setSyncMode(Qgis.LegendSyncMode.Manual)` | la leyenda trabaja con su propia copia del árbol de capas, no con el árbol del proyecto |
| nodo de capa, `findLayer(capa)` | la fila del árbol de capas que corresponde a esa capa |
| `setUseLayerName(False)`, `setName(nombre)` | un nombre propio del nodo en lugar del nombre de la capa; el nombre de la capa no cambia |
| `refreshLayerLegend(nodo)` | reconstruye las filas de la leyenda de esa capa |
| barra de escala, `QgsLayoutItemScaleBar(diseño)` | la barra de escala unida al mapa; `setUnitsPerSegment`, `setNumberOfSegments`, `setUnitLabel` |
| `isinstance(objeto, tipo)` | `True` si el objeto es de ese tipo |

## Si algo falla

**La leyenda muestra las doce capas del proyecto.** La leyenda no se ha pasado al modo manual o no se han quitado las capas que sobran. Una leyenda nueva, unida al mapa, sin modo manual:

```python
test_legend = QgsLayoutItemLegend(saved_layout)
```

```python
test_legend.setLinkedMap(maps[0])
```

```python
len(test_legend.model().rootGroup().children())
```

```
12
```

Doce filas: unir la leyenda al mapa no selecciona las capas por sí solo. Modo manual, y después `removeLayer` para las que sobran.

**Después del script, en el proyecto «ha desaparecido» una capa, y otro script da el error `ValueError: the project has no layer lines_btn`.** El nodo de la capa se ha renombrado sin `setUseLayerName(False)`: `setName`, en un nodo que muestra el nombre de la capa, cambia el nombre de la propia capa [3]. La capa está en su sitio, pero con el nombre «Power lines, BTN», y con el nombre antiguo no se encuentra. Para devolverle el nombre: clic derecho en la capa en el panel **Layers** → **Rename Layer** y el nombre de antes. En el script del mapa para imprimir esta trampa está cerrada, y la comprobación del resultado detendrá el script si alguna capa pierde su nombre.

**En la leyenda, las líneas tienen los nombres de las capas, y no los nuestros.** Los nombres se han cambiado, pero las filas de la leyenda no se han reconstruido. Después de `setName` hace falta `legend.model().refreshLayerLegend(node)`.

**La barra de escala muestra metros y las cifras se montan unas encima de otras.** `applyDefaultSize()` sin unidades elige la barra en metros. Damos las unidades de forma explícita: `applyDefaultSize(Qgis.DistanceUnit.Kilometers)`, y solo después indicamos los segmentos.

## Sus datos

El script del mapa para imprimir funciona para cualquier municipio que tenga la capa de puntos, las capas de líneas y la capa del límite. Con sus datos, merece la pena mirar tres cosas.

**Si cabe la leyenda.** La leyenda tiene diez filas en dos columnas. Si tiene más intervalos o nombres más largos, la leyenda será más alta y puede montarse sobre la barra de escala. Mire la hoja en la ventana del diseño (**Project → Layouts → LineReach bands**) y, si hace falta, desplace hacia abajo la barra de escala y las atribuciones: en el apartado de los datos del script son dos números, `scale_bar_below_map_mm` y `credits_below_map_mm`. Si entonces las atribuciones se salen por el margen inferior, la comprobación del resultado detendrá el script; en ese caso, reduzca la altura del mapa, `map_height_mm`: todo lo que está debajo subirá con su borde inferior.

**Si la barra de escala es cómoda.** Tres segmentos de 2 kilómetros van bien para un municipio de 20–30 kilómetros. Para un municipio pequeño, use segmentos de 500 metros; para uno grande, de 5 kilómetros: la barra de escala debe medir en la hoja unos cuantos centímetros.

**Si todas las atribuciones son las suyas.** Si tiene otros datos, por ejemplo, sin líneas de IDEAS, o con un límite de otra fuente, la lista de atribuciones del apartado de los datos tiene que coincidir línea por línea con sus fuentes. La atribución de una fuente que no está en el mapa es tan incorrecta como la falta de atribución.

## Tres preguntas para pensar

1. ¿Por qué los símbolos de las líneas y del límite se definen antes que la leyenda, y no después?

:::{dropdown} Respuesta
La leyenda muestra los símbolos que tienen las capas. Si primero se monta la leyenda y después se cambian los símbolos, en la leyenda quedarán los colores aleatorios antiguos, y en el mapa, los nuevos, y la leyenda explicará otro mapa.
:::

2. ¿Por qué para los tres mapas de líneas se han tomado colores de tonos distintos, y para los intervalos, colores del rojo oscuro al amarillo?

:::{dropdown} Respuesta
Los intervalos son escalones de una misma magnitud, las distancias: lo oscuro y cálido significa «más cerca», y el orden de los colores se lee como un orden de magnitudes. Los tres mapas de líneas son tres fuentes sin orden, ninguna «mayor» que otra, así que los colores se distinguen por el tono, no por la luminosidad.
:::

3. ¿Por qué en la leyenda no se puede simplemente renombrar el nodo de una capa con `setName`, y hace falta antes `setUseLayerName(False)`?

:::{dropdown} Respuesta
Un nodo que muestra el nombre de la capa, con `setName`, cambia el nombre de la propia capa en el proyecto. Entonces, los scripts que buscan la capa por su nombre dejarán de encontrarla. `setUseLayerName(False)` da al nodo su propio nombre y deja el nombre de la capa como estaba.
:::

## Tres ejercicios

1. ¿Cuántos milímetros de la hoja ocupa un kilómetro a la escala de nuestro mapa? El mapa del diseño de impresión es `maps[0]`.

:::{dropdown} Respuesta
```python
round(1000 / maps[0].scale() * 1000, 1)
```

```
6.7
```

6,7 milímetros: dividimos 1000 metros entre el denominador de la escala y pasamos los metros de la hoja a milímetros. Un segmento de la barra de escala de 2 kilómetros mide el doble, 13,4 milímetros.
:::

2. ¿Qué escala saldría si se pusiera el mapa en una hoja A4 horizontal, de 297 por 210 milímetros, con márgenes de 10 milímetros y sin sitio para la leyenda? La capa del límite es `boundary`.

:::{dropdown} Respuesta
El mapa ocupará 297 − 20 = 277 milímetros de ancho y 210 − 20 = 190 de alto.

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.190))
```

```
141270
```

1:141 270, más pequeña que en la hoja vertical sin leyenda, 1:117 480. Para un municipio alargado de norte a sur, la hoja vertical sale más a cuenta.
:::

3. ¿Cuántos objetos hay en la capa de líneas BTN?

:::{dropdown} Respuesta
```python
QgsProject.instance().mapLayersByName("lines_btn")[0].featureCount()
```

```
57
```

57 objetos. La capa se sigue encontrando por el nombre `lines_btn`: la leyenda ha recibido su propio nombre, y el nombre de la capa no ha cambiado.
:::

## Notas y fuentes

1. Dirección General del Catastro, canal ATOM de los edificios INSPIRE, elemento `<rights>` (condición: indicar a la Dirección General del Catastro como autora y titular de los datos). <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml>
2. QGIS User Guide 4.4, Laying out the maps: Map Items — Label, Legend, Scale Bar. <https://docs.qgis.org/4.4/en/docs/user_manual/print_composer/composer_items/index.html> (consultado el 22.12.2026).
3. QGIS Python API 4.4: `QgsLineSymbol` <https://qgis.org/pyqgis/4.4/core/QgsLineSymbol.html> ; `QgsFillSymbol` <https://qgis.org/pyqgis/4.4/core/QgsFillSymbol.html> ; `QgsLayoutItemLabel` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemLabel.html> ; `QgsLayoutItemLegend` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemLegend.html> ; `QgsLayoutItemScaleBar` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemScaleBar.html> ; `QgsLayerTreeLayer` (`setName`: «Sets the layer's name»; `setUseLayerName`) <https://qgis.org/pyqgis/4.4/core/QgsLayerTreeLayer.html> (consultado el 22.12.2026).
4. OpenStreetMap, Copyright and License: la atribución «© OpenStreetMap contributors», licencia ODbL. <https://www.openstreetmap.org/copyright>
5. C. Brewer, M. Harrower, ColorBrewer 2.0: esquema cualitativo Paired. <https://colorbrewer2.org/> (consultado el 22.12.2026).
6. Creative Commons, Attribution 4.0 International, texto legal, apartado 3(a): condiciones del reconocimiento de la autoría. <https://creativecommons.org/licenses/by/4.0/legalcode>
7. Las respuestas del código las obtuvimos el 22.12.2026 en QGIS 4.4.0 (macOS) con la capa de puntos (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026; líneas de IDEAS 1:5000). Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
8. QGIS, código fuente, rama `release-4_4`, `src/core/layout/qgslayoutitempage.cpp`: la clase `QgsLayoutItemPageGrid`, derivada de `QGraphicsRectItem`, dibuja la cuadrícula de la página, y solo en la ventana del diseño. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/layout/qgslayoutitempage.cpp> (consultado el 27.12.2026).
