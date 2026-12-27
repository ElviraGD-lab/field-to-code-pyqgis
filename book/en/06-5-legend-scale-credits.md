---
title: "Legend, scale and source attributions"
---

## Where we left off

The bands map is already on the sheet. The QGIS project has the print layout `LineReach bands`: a portrait A4, 210 by 297 millimetres, with a map 190 by 277 millimetres at a scale of 1:117,480. The map shows five layers: the points layer `buildings_points` (residential buildings in the colours of the bands), the three lines layers `lines_btn`, `lines_osm`, `lines_ideas` and the boundary layer `boundary`. The layout script saves this sheet as the bands map PDF `output/lena_bands.pdf`.

But this PDF is a draft. There is not a single word on the sheet: it is not clear what the colours of the points and lines mean, how many metres there are in a centimetre of map, or where the data come from. Such a sheet cannot be given to the fire service, and the terms on which the data are released do not allow them to be shown without a source attribution at all.

Today we put on the sheet everything that turns a picture into a map: a title, a legend, a scale bar and the source attributions. After that the PDF can be handed out.

Files and layers of the lesson. One name is new, and that is what we will call it for the rest of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `buildings_points` | **points layer** | one point on each residential building, in the colours of the bands |
| layers `lines_btn`, `lines_osm`, `lines_ideas` | **lines layers** | the BTN, OpenStreetMap and IDEAS lines |
| layer `boundary` | **boundary layer** | the boundary of the municipality of Lena |
| print layout `LineReach bands` | **print layout** | an A4 sheet with the bands map; kept in the QGIS project |
| `scripts/06_04_layout_pdf.py` | **layout script** | builds the draft sheet: the map only |
| `scripts/06_05_print_map.py` | **print map script** | new: builds the finished sheet (title, map, legend, scale bar, source attributions) and saves it as a PDF |
| `output/lena_bands.pdf` | **bands map PDF** | the layout sheet as a PDF; today the print map script writes the finished sheet in its place |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The first version of the tool, 0.1, answers the first half of the question: who lives near the lines. Everything has been calculated: the distance from each residential building to the nearest line, the band of each building, the table by parish with the small numbers hidden. There is also a draft sheet with the map.

Today the map becomes a result that can be handed over: to the fire service, 112, the distribution company, the municipality. For that the sheet needs three things. A legend, so that someone who sees the map for the first time understands what each colour means. A scale bar, so that distances can be judged by eye on a printout. Source attributions, because the terms of use of the cadastre, BTN, OpenStreetMap and IDEAS data require them: the data may be used only if the source is named next to them [1, 4, 6].

After this, two steps will remain for version 0.1. The first is the check of the distances on the orthophoto: does what the tool calculated match what can be seen in the image? The second is a map of where the three line maps disagree. With them version 0.1 will be ready.

The finished sheet matters for the LineReach study too: source attributions and a scale are a required part of any map in a scientific paper, and a sheet assembled by a script can be built again for any municipality.

## Preparation: the project, the layers and the draft print layout

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [7]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need five layers: the points layer, the three lines layers and the boundary layer. We also check the draft print layout: **Project → Layouts**, and `LineReach bands` should be in the list. If it is not (for example, the project was not saved after the layout script), we open the layout script `scripts/06_04_layout_pdf.py` in the console editor and press **Run Script**.

We give short names to the project, the five layers and the boundary layer:

```python
project = QgsProject.instance()
```

```python
layers = [project.mapLayersByName(name)[0] for name in ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]]
```

```python
boundary = layers[-1]
```

`mapLayersByName(name)` answers with a list of the layers with that name, and `[0]` takes the first. The list `layers` is in the order in which the layers will be drawn in the map item: the first on top. The boundary layer is the last one, number `-1`. Its extent, width and height in metres, we will need to check the scale:

```python
boundary.extent().width(), boundary.extent().height()
```

```
(22321.122399999993, 26841.30740000028)
```

## What we want to know

How to make a sheet from which someone who sees it for the first time understands everything: what is shown, what each colour means, what distance a centimetre stands for and where the data come from.

The picture of the lesson:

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

The diagram is the sheet itself, drawn from top to bottom, and on the right is the distance from the top edge at which each item starts. At the top, 10 millimetres from the edge, is the title. Below it, from 20 to 200 millimetres, is the map. It is shorter than on the draft sheet: below it there must be room for three items. From 204 millimetres comes the legend, from 252 the scale bar, from 270 the source attributions. The title and the attributions are the same kind of item, a label, only with different text and a different letter size. In brackets inside the map are the symbols of the lines and the boundary: they have to be set before the legend, because the legend shows the symbols the layers have.

Step by step:

1. **Symbols of the lines and the boundary.** Each line map gets its own colour, the boundary only an outline.
2. **The sheet and the map.** The same as on the draft sheet, only the map is shorter.
3. **Labels.** The title and the source attributions.
4. **The legend.** Only the five layers of the map, with clear names.
5. **The scale bar.** Three segments of 2 kilometres.

The new skill of the lesson is putting three other items on the sheet besides the map, labels, a legend and a scale bar [2], and linking the legend and the scale bar to the map. The code belongs to the QGIS layer.

The check of the lesson: the scale of the map calculated by hand matches the scale from QGIS, and the length of a scale bar segment on the sheet matches the length calculated by hand; the legend has exactly five layer entries with our names; the attributions on the sheet match the attributions of the data word for word.

## Data for this lesson

There are no new data: the sheet shows the points layer (cadastre, release of 21.08.2026), the lines layers (BTN, release of 26.06.2026; OpenStreetMap, data up to 13.12.2026; IDEAS, 1:5000 map, survey of 2003) and the boundary layer (IDEAS service, Unidades Administrativas), all in EPSG:25830. The attributions are the ones that go on the sheet today:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

We take the colours of the lines from the qualitative scheme Paired of the ColorBrewer set [5].

## Building block 1. Symbols of the lines and the boundary

The legend shows each layer by its symbol. We look at how our five layers are rendered now:

```python
[layer.renderer().type() for layer in layers]
```

```
['categorizedSymbol', 'singleSymbol', 'singleSymbol', 'singleSymbol', 'singleSymbol']
```

The points layer has a renderer by categories, by band, which we set ourselves. The other four have a single-symbol renderer (`singleSymbol`): every feature of the layer is drawn the same way. QGIS picked the symbol itself at random when the layer was added to the project, so the lines and the boundary are now in random colours, and the boundary has a solid fill as well.

We have already made a symbol for points: `QgsMarkerSymbol.createSimple` with a dictionary of properties. Lines and areas have symbols of the same family, with the same method `createSimple` [3]: `QgsLineSymbol` for lines and `QgsFillSymbol` for areas. We make a symbol for the BTN lines, a blue line 0.4 millimetres wide:

```python
line_btn = QgsLineSymbol.createSimple({"color": "#1f78b4", "width": "0.4"})
```

```python
line_btn.color().name(), line_btn.width(), line_btn.type()
```

```
('#1f78b4', 0.4, <SymbolType.Line: 1>)
```

The colour, the width in millimetres and the type, a symbol for lines (`Line`). We give this symbol to the renderer of the BTN lines layer. A single-symbol renderer holds one symbol, and the method `setSymbol` replaces it:

```python
layers[1].renderer().setSymbol(line_btn)
```

```python
layers[1].renderer().symbol().color().name()
```

```
'#1f78b4'
```

Now the OpenStreetMap lines in green and the IDEAS lines in purple. A symbol can be made right inside the brackets of `setSymbol`, without giving it a name:

```python
layers[2].renderer().setSymbol(QgsLineSymbol.createSimple({"color": "#33a02c", "width": "0.4"}))
```

```python
layers[3].renderer().setSymbol(QgsLineSymbol.createSimple({"color": "#6a3d9a", "width": "0.4"}))
```

Why these colours? The three line maps are three sources, not three steps of one quantity: none of them is "more" than another. For such categories with no order a qualitative scheme is used, in which the colours differ in hue rather than lightness. Blue, green and purple come from the Paired scheme [5]; they stand apart at once from the red and yellow points of the bands.

That leaves the boundary. It needs no fill: lines and points lie beneath it, and a solid colour only gets in the way. A symbol for an area with no fill and a black outline 0.4 millimetres wide:

```python
outline = QgsFillSymbol.createSimple({"style": "no", "outline_color": "#000000", "outline_width": "0.4"})
```

```python
outline.type()
```

```
<SymbolType.Fill: 2>
```

| Property | What it means |
|---|---|
| `"style": "no"` | no fill: the area is transparent |
| `"outline_color": "#000000"` | the colour of the outline: black |
| `"outline_width": "0.4"` | the width of the outline in millimetres on the map |

```python
boundary.renderer().setSymbol(outline)
```

We check the colours of the three lines layers with one line of code. `layers[1:4]` is a slice of the list from number 1 to number 4, not including 4: the three lines layers.

```python
[layer.renderer().symbol().color().name() for layer in layers[1:4]]
```

```
['#1f78b4', '#33a02c', '#6a3d9a']
```

The symbols change on the project layers themselves: the QGIS map window will also redraw the lines and the boundary with the new symbols. That is what we want: the map in the window and the map on the sheet are the same.

**In short:** the symbols for lines and areas are `QgsLineSymbol.createSimple` and `QgsFillSymbol.createSimple`, of the same family as the symbol for points; `renderer().setSymbol(symbol)` sets a symbol on a layer with a single-symbol renderer.

## Building block 2. The sheet and the map

We build the sheet just like the draft one: a print layout, a portrait A4 page, a name.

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

The map item now starts 20 millimetres from the top edge instead of 10: the title will stand above it. And it is shorter, 180 millimetres instead of 277: below it there must be room for the legend, the scale bar and the attributions.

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

The scale has become smaller: 1:149,118 instead of 1:117,480. The map is shorter, and the municipality is taller than it is wide, so now it touches the map in height. That is the price of the room for the legend, and we check it by hand at the end of the lesson.

**In short:** the sheet and the map are as on the draft sheet; the map is shorter, so the scale is smaller.

## Building block 3. Labels

Any text on the sheet is the item `QgsLayoutItemLabel` [3]. We start with the title:

```python
title = QgsLayoutItemLabel(layout)
```

```python
title.setText("Lena: residential buildings by distance to the nearest power line")
```

What font will the label write this text in? The look of the text is kept in the text format, `textFormat()`. We ask for the letter size and its units:

```python
title.textFormat().size(), title.textFormat().sizeUnit()
```

```
(10.0, <RenderUnit.Points: 4>)
```

10 points. A point is a typographic unit, 1/72 of an inch, about 0.35 millimetres. For the title we make the letters bigger, 12 points. The text format is a separate object: we take it from the label, change the size and give it back.

```python
title_format = title.textFormat()
```

```python
title_format.setSize(12)
```

```python
title.setTextFormat(title_format)
```

We put the label on the sheet and place it 10 millimetres from the left and top edges:

```python
layout.addLayoutItem(title)
```

```python
title.attemptMove(QgsLayoutPoint(10, 10))
```

Setting the size of a label by hand is awkward: it depends on the text and the font. The method `adjustSizeToText` fits the size of the item to the text:

```python
title.adjustSizeToText()
```

```python
round(title.sizeWithUnits().width()), round(title.sizeWithUnits().height())
```

```
(111, 5)
```

The title takes 111 by 5 millimetres: it fits between the top edge of the sheet and the map.

The source attributions are the same kind of label, only the text is five lines long and the letters are smaller. First we put the five attribution lines into a list, exactly as they are written in "Data for this lesson":

```python
credit_lines = ["Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21", "Obra derivada de BTN 2026 CC-BY 4.0 ign.es", "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright", "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)", "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)"]
```

A label needs one text, and we have a list of lines. The method `join` glues the lines of a list into one, putting between them whatever it is called on. Here that is `"\n"`, the newline character: each attribution goes on its own line.

```python
credits = QgsLayoutItemLabel(layout)
```

```python
credits.setText("\n".join(credit_lines))
```

The letters are 7 points: the attributions must be readable, but must not compete with the map.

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

The first number is the width of the label: it is set by the longest line, and it must be less than 190 millimetres, the width of the sheet without the margins. The second is the height, 15 millimetres: the attributions start at 270 millimetres and end at about 285, and the sheet is 297; there are 12 millimetres left to the bottom edge.

**In short:** any text on the sheet is a `QgsLayoutItemLabel`; `setText` sets the text, `textFormat()` and `setTextFormat` the font and letter size in points, and `adjustSizeToText` fits the size of the label to the text.

## Building block 4. The legend

A legend is the item `QgsLayoutItemLegend` [3]. It has to know which map it explains: it is linked to the map with the method `setLinkedMap`.

```python
legend = QgsLayoutItemLegend(layout)
```

```python
legend.setLinkedMap(map_item)
```

What will the legend show? Its entries come from the layer tree, the same one we see in the **Layers** panel. The root of this tree is `model().rootGroup()`, and `children()` is what lies in it:

```python
legend_root = legend.model().rootGroup()
```

```python
[node.name() for node in legend_root.children()]
```

```
['buildings_points', 'buildings_bands', 'lines_ideas', 'lines_osm', 'lines_btn', 'buildings_distance', 'residential_buildings', 'parishes', 'boundary', 'zone_1km', 'zone_20km', 'municipalities']
```

All twelve layers of the project. By default a legend repeats the whole layer tree of the project and follows it: a layer added to the project appears in the legend too. We need only the five layers of the map, with our own names for them. For this the legend is switched to manual legend mode, `Manual`: it makes itself a copy of the layer tree and from then on works only with the copy.

```python
legend.setSyncMode(Qgis.LegendSyncMode.Manual)
```

It is important to take the root again, this time from the copy. The old name `legend_root` still points to the layer tree of the project itself, and anything we removed from it would disappear from the project.

```python
legend_root = legend.model().rootGroup()
```

Now we remove from the copy all the layers that are not on the map. The loop goes through all the layers of the project; `layer not in layers` means "the layer is not in our list"; `removeLayer` removes it from the legend tree. This is one console entry of three lines; after the last line we press **Enter** once more, on the empty line:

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

The five layers of the map. But `lines_osm` means nothing to someone at the fire station. We give the legend entries clear names. We put them in a dictionary: the key is the layer name, the value is the name in the legend.

```python
legend_names = {"buildings_points": "Residential buildings, distance to the nearest line", "lines_btn": "Power lines, BTN", "lines_osm": "Power lines, OpenStreetMap", "lines_ideas": "Power lines, IDEAS 1:5000", "boundary": "Municipal boundary"}
```

There is a trap here. Each entry of the tree is a layer node, and a node has a name. But by default a node has no name of its own: it shows the name of the layer itself, and `setName` on such a node changes the name of the layer itself in the project [3]. If we renamed the node `lines_btn` directly, the layer `lines_btn` would vanish from the project, and all our scripts that look for the layer by name would stop finding it. We take the node of the BTN lines layer and ask whose name it shows:

```python
node = legend_root.findLayer(layers[1])
```

```python
node.name(), node.useLayerName()
```

```
('lines_btn', True)
```

`useLayerName()` is `True`: the node shows the name of the layer. First we tell it that it will have a name of its own, and only then give it that name:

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

The legend node has a new name, and the layer in the project keeps its old name. One last step: the legend builds its entries in advance, and the entry of this layer has to be rebuilt for the new name:

```python
legend.model().refreshLayerLegend(node)
```

The same for all five layers: a loop, one console entry of five lines; after the last line, **Enter** once more on the empty line:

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

And the names of the project layers are the same as before:

```python
[layer.name() for layer in layers]
```

```
['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary']
```

Under the name of the points layer the legend itself will show five entries for the bands: these are the category labels of the renderer, which we set when we coloured the points.

One last thing: the legend does not need a title, since the sheet has one, and the legend has ten entries, which in one column would take too much room. We make two columns:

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

We do not set the size of the legend: the legend works it out itself from its entries.

**In short:** a legend is a `QgsLayoutItemLegend`, linked to the map with `setLinkedMap`; in manual legend mode, `Manual`, it works with a copy of the layer tree; we remove the extra layers with `removeLayer`, change the name of an entry with `setUseLayerName(False)` and `setName`, and rebuild the entry with `refreshLayerLegend`; the name of the layer in the project does not change.

## Building block 5. The scale bar

A scale bar is the item `QgsLayoutItemScaleBar` [3]. It is also linked to the map: it works out the length of its segments from the scale of that map.

```python
scale_bar = QgsLayoutItemScaleBar(layout)
```

The style of the scale bar is `"Single Box"`: a strip of alternating black and white segments.

```python
scale_bar.setStyle("Single Box")
```

```python
scale_bar.setLinkedMap(map_item)
```

The method `applyDefaultSize` picks a sensible length for the scale bar in the units we want. We ask for kilometres and see what it chose:

```python
scale_bar.applyDefaultSize(Qgis.DistanceUnit.Kilometers)
```

```python
scale_bar.units(), scale_bar.unitsPerSegment(), scale_bar.numberOfSegments()
```

```
(<DistanceUnit.Kilometers: 1>, 2.5, 2)
```

Two segments of 2.5 kilometres. Counting in 2.5s in our heads is awkward; we make three segments of 2 kilometres, a scale bar up to 6 kilometres:

```python
scale_bar.setUnitsPerSegment(2)
```

```python
scale_bar.setNumberOfSegments(3)
```

`setNumberOfSegmentsLeft(0)` removes the fractional segments to the left of zero: they are needed when fractions of a segment have to be measured, and whole kilometres are enough for us.

```python
scale_bar.setNumberOfSegmentsLeft(0)
```

The unit label next to the last number:

```python
scale_bar.setUnitLabel("km")
```

```python
layout.addLayoutItem(scale_bar)
```

```python
scale_bar.attemptMove(QgsLayoutPoint(10, 252))
```

**In short:** a scale bar is a `QgsLayoutItemScaleBar`, linked to the map with `setLinkedMap`; the units are set with `applyDefaultSize(Qgis.DistanceUnit.Kilometers)`, the length of a segment with `setUnitsPerSegment` and the number of segments with `setNumberOfSegments`.

## The print layout into the project

All the items are on the sheet. What is left is to keep the print layout in the project. But the project already has the draft print layout with the same name, `LineReach bands`, and the layout manager will not accept two print layouts with one name. We find the old one and remove it:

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

We check once more that the project layers are in place and their names untouched:

```python
len(project.mapLayers()), [layer.name() for layer in layers]
```

```
(12, ['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary'])
```

Twelve layers, our five under their old names. The finished sheet: **Project → Layouts → LineReach bands**.

## Into the script file

We gather everything into the print map script. The script builds the sheet entirely, from scratch, so it does not need the draft layout script. What is new in it compared with the console:

- **Everything that can be changed is in the data section:** the title, the sizes, the colours of the lines, the names in the legend, the scale bar segments, the source attributions.
- **Input check:** every layer of the map has a name in the legend.
- **The positions of the legend, the scale bar and the attributions are counted from the map:** the legend is 4 millimetres below the map, the scale bar 52, the attributions 70. If the height of the map changes, everything below it moves by itself. The three distances are in the data section too: `legend_below_map_mm`, `scale_bar_below_map_mm` and `credits_below_map_mm`.
- **Result check:** the scale matches the scale calculated by hand; the legend has exactly our five names; the project layers have not lost their names; the attributions on the sheet match the attributions of the data; the attributions do not run past the bottom margin.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` in the workspace under the name `06_05_print_map.py`. This is the **print map script**; that is what we will call it for the rest of the book.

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

Lines that were not in the console:

| Line | What it does |
|---|---|
| `if layer.name() in line_colours:` | we set a line symbol only on the layers that have a colour in the dictionary of colours: the three lines layers |
| `layer.triggerRepaint()` | asks QGIS to redraw the layer in the map window with the new symbol |
| `"Origen ... CC BY 4.0 "` and `"(Líneas ...)"` on two lines | Python glues two quoted strings in a row into one: this way the long attribution fits the width of the screen |
| `map_top_mm + map_height_mm + legend_below_map_mm` | the top of the legend: the bottom edge of the map plus the distance from the data section, 4 millimetres |
| `credits.text().split("\n") != credit_lines` | `split("\n")` cuts the text of the label back into lines; we compare them with the list of attributions |
| `credits.positionWithUnits().y() + credits.sizeWithUnits().height()` | where on the sheet the attributions end: the top of the label plus its height |

## Running it

We save the print map script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

```
layers on the map: buildings_points, lines_btn, lines_osm, lines_ideas, boundary
the old layout LineReach bands removed from the project
layout LineReach bands: map 190 x 180 mm, scale 1:149118
legend: 5 entries; scale bar: 3 x 2 km; attributions: 5 lines, end at 285 mm
saved: lena_bands.pdf, 734 KB
```

The second line: the script removed the print layout we had assembled in the console and built it again. Scale 1:149,118, five layer names in the legend, a scale bar of three segments of 2 kilometres, five attribution lines ending at 285 millimetres. The file size may differ a little on another computer: it depends on the fonts in the system. We save the project (**Project → Save**): it now holds both the finished print layout and the new symbols of the lines and the boundary.

## Checking the result a second way

**What lies on the sheet.** We take the saved print layout from the project and list the kinds of items on it. `type(item).__name__` is the name of an item's kind:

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

Two labels, a legend, a map, a scale bar. `QgsLayoutItemPage` is the page itself, and `QGraphicsRectItem` is the helper rectangle of the page grid: QGIS draws the guide grid in it in the layout window, when the grid is switched on; it is not in the PDF [8].

**The scale and the scale bar by hand.** We take the map and the scale bar from the print layout. `isinstance(item, QgsLayoutItemMap)` answers `True` if the item is a map:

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

By hand: the map is 190 by 180 millimetres, 0.190 and 0.180 metres. We divide the width and height of the municipality in metres by the width and height of the map in metres:

```python
round(boundary.extent().width() / 0.190), round(boundary.extent().height() / 0.180)
```

```
(117480, 149118)
```

In width the municipality would fit at 1:117,480; in height 1:149,118 is needed. We take the larger denominator, 1:149,118, exactly as QGIS did.

Is the scale bar linked to this very map, and what are its segments?

```python
scale_bars[0].linkedMap() == maps[0], scale_bars[0].units(), scale_bars[0].unitsPerSegment(), scale_bars[0].numberOfSegments()
```

```
(True, <DistanceUnit.Kilometers: 1>, 2.0, 3)
```

Linked, kilometres, three segments of 2. How many millimetres on the sheet should one segment take? 2 kilometres is 2000 metres; at a scale of 1:149,118 that is 2000 / 149,118 metres on the sheet; multiplied by 1000, millimetres:

```python
round(2000 / maps[0].scale() * 1000, 1)
```

```
13.4
```

13.4 millimetres per segment, the whole scale bar about 40 millimetres. We put a ruler on the printout or measure in a PDF program at 100% zoom: the segment from 0 to 2 will be 13–14 millimetres.

**The legend.** The names of the legend entries in the saved print layout:

```python
legends = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemLegend)]
```

```python
[node.name() for node in legends[0].model().rootGroup().children()]
```

```
['Residential buildings, distance to the nearest line', 'Power lines, IDEAS 1:5000', 'Power lines, OpenStreetMap', 'Power lines, BTN', 'Municipal boundary']
```

Our five names.

**The attributions.** The first line of each label on the sheet:

```python
labels = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemLabel)]
```

```python
[label.text().split("\n")[0] for label in labels]
```

```
['Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21', 'Lena: residential buildings by distance to the nearest power line']
```

The source attributions and the title. The script itself has already checked that all five attribution lines match the attributions of the data word for word.

**By eye.** We open `output/lena_bands.pdf`. At the top is the title. The map: the municipal boundary as a black outline with no fill, the BTN lines blue, OpenStreetMap green, IDEAS purple, and on top the building points in the colours of the bands. Below the map is the legend in two columns: on the left the five bands, on the right the three line maps and the boundary. Below that, the scale bar 0–2–4–6 km and the five lines of source attributions.

```{figure} ../images/ch06-05-print-map.png
:alt: The finished bands map PDF: a portrait A4 sheet with a title, a map of the municipality of Lena (residential buildings as points in the colours of the bands, BTN, OpenStreetMap and IDEAS lines in different colours, the municipal boundary), a legend in two columns, a scale bar and the source attributions. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The finished bands map PDF: a portrait A4 sheet with a title, a map of the municipality of Lena (residential buildings as points in the colours of the bands, BTN, OpenStreetMap and IDEAS lines in different colours, the municipal boundary), a legend in two columns, a scale bar and the source attributions. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Did you know

Why do the source attributions sound so different from one another, and why can they not be shortened to a single "sources: cadastre, IGN, OSM"? Each attribution is dictated by the terms of use of its data.

The BTN lines and the IDEAS lines are released under the Creative Commons Attribution 4.0 licence, CC BY 4.0. Its main condition is the one in its name, attribution: whoever shares the data must keep the author's name, say that the data have been changed if they have, and link to the licence [6]. That is why the BTN attribution begins with the words "Obra derivada", a derived work: we do not show BTN as it is, we have processed it. OpenStreetMap releases its data under another licence, the Open Database License, and asks for the attribution "© OpenStreetMap contributors" with a link to its copyright page [4]. And the cadastre sets its own condition: Dirección General del Catastro is to be named as the author and owner of the data [1].

So there are five lines on the sheet, not one. Each meets the condition of its own source, and if it were removed, using the data would become a breach, even if everything else were done right.

## Programmer's secrets

**Symbols of the `createSimple` family.** Points, lines and areas have three symbols of one family: `QgsMarkerSymbol`, `QgsLineSymbol`, `QgsFillSymbol`. They all have the same method `createSimple` with a dictionary of properties; the properties depend on the kind: a point has a shape and a size, a line a width, an area a fill and an outline.

**Manual legend mode before any change.** Until the legend is in manual mode, its tree is the layer tree of the project itself. Anything we remove from it or rename will be removed or renamed in the project. So first `setSyncMode(Qgis.LegendSyncMode.Manual)`, then we take the root again, and only then do we make changes.

**The name in the legend is not the layer name.** Our scripts know the layer name: they use it to find the layer. The name in the legend is seen by whoever looks at the map. They are two different things, and `setUseLayerName(False)` separates them.

**Everything below the map is counted from the map.** The positions of the legend, the scale bar and the attributions are written in the script through `map_top_mm + map_height_mm`: from the bottom edge of the map. Change the height of the map, and everything below moves by itself, with nothing overlapping.

## New terms

| Term | What it means |
|---|---|
| `QgsLineSymbol.createSimple(properties)` | a symbol for lines: colour, width in millimetres |
| `QgsFillSymbol.createSimple(properties)` | a symbol for areas: fill (`"style": "no"` means no fill), colour and width of the outline |
| `renderer().setSymbol(symbol)` | sets a symbol on a layer with a single-symbol renderer |
| label, `QgsLayoutItemLabel(layout)` | text on the sheet: `setText`, `textFormat()`, `setTextFormat`, `adjustSizeToText` |
| point | the unit of letter size: 1/72 of an inch, about 0.35 millimetres |
| `"\n".join(list)` | glues the lines of a list into one, each on a new line |
| legend, `QgsLayoutItemLegend(layout)` | explains the symbols of the map; linked to the map with `setLinkedMap` |
| manual legend mode, `setSyncMode(Qgis.LegendSyncMode.Manual)` | the legend works with its own copy of the layer tree, not with the project's tree |
| layer node, `findLayer(layer)` | the entry of the layer tree that belongs to this layer |
| `setUseLayerName(False)`, `setName(name)` | a node's own name instead of the layer name; the layer name does not change |
| `refreshLayerLegend(node)` | rebuilds the legend entries for this layer |
| scale bar, `QgsLayoutItemScaleBar(layout)` | a bar showing the scale, linked to the map; `setUnitsPerSegment`, `setNumberOfSegments`, `setUnitLabel` |
| `isinstance(item, kind)` | `True` if the item is of this kind |

## If something goes wrong

**The legend shows all twelve layers of the project.** The legend was not switched to manual mode, or the extra layers were not removed. A new legend linked to the map, without manual mode:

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

Twelve entries: linking to the map does not by itself select the layers. Manual mode, then `removeLayer` for the extra ones.

**After the script a layer has "disappeared" from the project, and another script says `ValueError: the project has no layer lines_btn`.** A layer node was renamed without `setUseLayerName(False)`: `setName` on a node that shows the layer name changes the name of the layer itself [3]. The layer is still there, but under the name "Power lines, BTN", and it cannot be found by its old name. To restore the name: right-click the layer in the **Layers** panel → **Rename Layer** and the old name. In the print map script this trap is closed, and the result check stops the script if any layer loses its name.

**The legend shows layer names for the lines, not our names.** The names were changed, but the legend entries were not rebuilt. After `setName`, `legend.model().refreshLayerLegend(node)` is needed.

**The scale bar shows metres and the numbers run into each other.** `applyDefaultSize()` without units picks a scale bar in metres. We pass the units explicitly, `applyDefaultSize(Qgis.DistanceUnit.Kilometers)`, and only after that set the segments.

## Your data

The print map script works for any municipality that has a points layer, lines layers and a boundary layer. On other data we look at three things.

**Does the legend fit.** The legend has ten entries in two columns. With more bands or longer names, the legend becomes taller and may run into the scale bar. We look at the sheet in the layout window (**Project → Layouts → LineReach bands**) and, if needed, move the scale bar and the attributions down: in the data section of the script these are two numbers, `scale_bar_below_map_mm` and `credits_below_map_mm`. If the attributions then run past the bottom margin, the result check stops the script; in that case we reduce the height of the map, `map_height_mm`: everything below the map moves up with its bottom edge.

**Is the scale bar convenient.** Three segments of 2 kilometres suit a municipality 20–30 kilometres across. For a small municipality, segments of 500 metres; for a large one, 5 kilometres: the scale bar on the sheet should be a few centimetres long.

**Are all the attributions right for the data.** With other data (for example, no IDEAS lines, or a boundary from another source), the list of attributions in the data section must match the actual sources line for line. An attribution for a source that is not on the map is as wrong as a missing one.

## Three questions to think about

1. Why are the symbols of the lines and the boundary set before the legend, not after?

:::{dropdown} Answer
The legend shows the symbols the layers have. If the legend were assembled first and the symbols changed afterwards, the legend would have the old random colours and the map the new ones, and the legend would explain a different map.
:::

2. Why do the three line maps get colours of different hue, while the bands get colours from dark red to yellow?

:::{dropdown} Answer
The bands are steps of one quantity, distance: dark and warm means "closer", and the order of the colours reads as the order of the values. The three line maps are three sources with no order, none "more" than another, so their colours differ in hue, not in lightness.
:::

3. Why can a layer node in the legend not simply be renamed with `setName`, and `setUseLayerName(False)` is needed first?

:::{dropdown} Answer
A node that shows the layer name changes the name of the layer itself in the project on `setName`. Then the scripts that look for the layer by name stop finding it. `setUseLayerName(False)` gives the node a name of its own and leaves the layer name as it was.
:::

## Three exercises

1. How many millimetres on the sheet does one kilometre take at the scale of our map? The map from the print layout is `maps[0]`.

:::{dropdown} Answer
```python
round(1000 / maps[0].scale() * 1000, 1)
```

```
6.7
```

6.7 millimetres: 1000 metres divided by the scale denominator, with the metres of sheet turned into millimetres. A 2-kilometre segment of the scale bar is twice that, 13.4 millimetres.
:::

2. What scale would we get if the map were put on a landscape A4 sheet, 297 by 210 millimetres, with 10-millimetre margins and no room for a legend? The boundary layer is `boundary`.

:::{dropdown} Answer
The map would take 297 − 20 = 277 millimetres in width and 210 − 20 = 190 in height.

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.190))
```

```
141270
```

1:141,270: smaller than on a portrait sheet without a legend, 1:117,480. For a municipality stretched from north to south, a portrait sheet is the better choice.
:::

3. How many features are in the BTN lines layer?

:::{dropdown} Answer
```python
QgsProject.instance().mapLayersByName("lines_btn")[0].featureCount()
```

```
57
```

57 features. The layer is still found by the name `lines_btn`: the legend got its own name, and the layer name did not change.
:::

## Notes and sources

1. Dirección General del Catastro, ATOM feed of the INSPIRE buildings, element `<rights>` (condition: name Dirección General del Catastro as the author and owner of the data). <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml>
2. QGIS User Guide 4.4, Laying out the maps: Map Items — Label, Legend, Scale Bar. <https://docs.qgis.org/4.4/en/docs/user_manual/print_composer/composer_items/index.html> (accessed 22.12.2026).
3. QGIS Python API 4.4: `QgsLineSymbol` <https://qgis.org/pyqgis/4.4/core/QgsLineSymbol.html> ; `QgsFillSymbol` <https://qgis.org/pyqgis/4.4/core/QgsFillSymbol.html> ; `QgsLayoutItemLabel` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemLabel.html> ; `QgsLayoutItemLegend` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemLegend.html> ; `QgsLayoutItemScaleBar` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemScaleBar.html> ; `QgsLayerTreeLayer` (`setName`: "Sets the layer's name"; `setUseLayerName`) <https://qgis.org/pyqgis/4.4/core/QgsLayerTreeLayer.html> (accessed 22.12.2026).
4. OpenStreetMap, Copyright and License: the attribution "© OpenStreetMap contributors", the ODbL licence. <https://www.openstreetmap.org/copyright>
5. C. Brewer, M. Harrower, ColorBrewer 2.0: qualitative scheme Paired. <https://colorbrewer2.org/> (accessed 22.12.2026).
6. Creative Commons, Attribution 4.0 International, legal code, section 3(a): attribution conditions. <https://creativecommons.org/licenses/by/4.0/legalcode>
7. The code answers were obtained by us on 22.12.2026 in QGIS 4.4.0 (macOS) on the points layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026; IDEAS 1:5000 lines). The cells added later were run in the same place on 27.12.2026.
8. QGIS, source code, branch `release-4_4`, `src/core/layout/qgslayoutitempage.cpp`: the class `QgsLayoutItemPageGrid`, derived from `QGraphicsRectItem`, draws the page grid, and only in the layout window. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/layout/qgslayoutitempage.cpp> (accessed 27.12.2026).
