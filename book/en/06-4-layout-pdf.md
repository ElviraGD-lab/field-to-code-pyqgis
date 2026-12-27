---
title: "The layout sheet, the map on it and the PDF"
---

## Where we left off

Every residential building in Lena has a distance band to the nearest line, and on the project map these buildings are shown as points in the colours of the bands. The points layer `buildings_points` holds 4183 points, one on each residential building, with the fields of the bands layer: number of dwellings (`numberOfDwellings`), distance to the axis of the nearest line (`distance_m`), the map that line comes from (`line_source`), voltage class (`voltage_class`) and band number (`band`). Dark red points are closer than 10 metres, grey ones 100 metres and beyond. Next to them in the project are the three lines layers, `lines_btn`, `lines_osm` and `lines_ideas`, and the municipal boundary `boundary`. All the layers are in EPSG:25830, in metres.

So far this map lives only in the QGIS window. We cannot send a QGIS window to the fire service or 112: they need a file that opens on any computer and prints on an ordinary sheet of paper.

Today we put the bands map on an A4 sheet and save that sheet as a PDF.

Files and layers of the lesson. Three names are new, and that is what we will call them for the rest of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `buildings_points` | **points layer** | one point on each residential building, in the colours of the bands; it lives in the buildings file `output/buildings.gpkg` |
| layers `lines_btn`, `lines_osm`, `lines_ideas` | **lines layers** | the BTN, OpenStreetMap and IDEAS lines from the lines file `output/lines.gpkg` |
| layer `boundary` | **boundary layer** | the boundary of the municipality of Lena |
| print layout `LineReach bands` | **print layout** | new: an A4 sheet with the bands map; kept in the QGIS project |
| `scripts/06_04_layout_pdf.py` | **layout script** | new: builds the print layout and saves it as a PDF |
| `output/lena_bands.pdf` | **bands map PDF** | new: the layout sheet in a PDF file |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The first version of the tool, 0.1, answers the first half of the question: who lives near the lines. Everything it needs has already been calculated: the distance from each residential building to the nearest line, the band of each building, the table by parish with the small numbers hidden, and the bands map in the QGIS window.

Now the result has to be handed to people. Those who will act, the fire service, 112, the distribution company, the municipality, need a map they can open, print and put on the table. In QGIS such a map is assembled on a sheet called a **print layout**: the sheet holds the map, the legend, the scale, the source attributions, and the whole sheet is saved as a PDF [1, 2].

We assemble the print layout in two steps. Today, the sheet itself, the map on it and the PDF. The next step is the legend, the scale bar and the source attributions of the data. Until that step our PDF is a draft for ourselves, and we do not hand it out: the licences of the cadastre, BTN, OpenStreetMap and IDEAS require the source attribution to stand next to the data, and today's sheet does not have it yet. After the print layout comes the check of the distances on the orthophoto, and then version 0.1 will be ready.

For the LineReach study it matters that the sheet is assembled by a script, not by hand in the QGIS window. Such a map can be built again on any day, on new data or for another municipality, and it comes out the same: anyone who repeats the calculation gets the same sheet.

## Preparation: the project and the layers

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need five layers: `buildings_points`, `lines_btn`, `lines_osm`, `lines_ideas` and `boundary`. If the points layer `buildings_points` is missing (for example, the project was not saved after the colours script `scripts/06_03_band_colours.py`), we run the colours script again: it adds the layer to the project. Then we save the project (**Project → Save**).

We will need the project on every line of the lesson, so we give it a short name:

```python
project = QgsProject.instance()
```

`QgsProject.instance()` is the QGIS project open right now. We now have it in the console under the name `project`.

## What we want to know

How to put the bands map on a sheet of paper of the right size and save that sheet to a file that opens on any computer.

The picture of the lesson:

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

The diagram reads from top to bottom. At the top is the sheet: an empty rectangle of A4 paper, standing upright, 210 by 297 millimetres. On the sheet we place the rectangle of the map. This rectangle has four settings, all written to its right: where its top left corner is, how big it is, which layers are drawn in it and which piece of ground it shows. The position and size are in millimetres on the sheet, the piece of ground in metres on the ground. The sheet with the map becomes a print layout named `LineReach bands` and is kept in the QGIS project. At the bottom is the last step: the print layout is turned into a PDF file.

The word "sheet" here is literal. A print layout is a sheet of paper on which we lay out items, and each item is described just as on a real sheet: its distance from the edge and its size, in millimetres. The map is one of these items. Today it will be the only one; the legend, the scale bar and the attributions are items of the same kind, and we put them on the sheet in the next step.

Step by step:

1. **The sheet.** An empty print layout and the size of its page.
2. **The map item.** The rectangle of the map: where it is, how big it is, which layers it holds and which piece of ground.
3. **The sheet into a PDF file.** Saving the print layout as a PDF.

The new skill of the lesson is assembling a print layout with code and saving it as a PDF. The code belongs to the QGIS layer: a print layout is part of a QGIS project and does not exist without QGIS.

The check of the lesson: the scale of the map on the sheet calculated by QGIS matches the scale calculated by hand from the size of the municipality and the size of the map rectangle; and the PDF file itself records an A4 page size.

## Data for this lesson

There are no new data: the sheet shows the points layer (cadastre, release of 21.08.2026), the lines layers (BTN, release of 26.06.2026; OpenStreetMap, data up to 13.12.2026; IDEAS, 1:5000 map, survey of 2003) and the boundary layer (IDEAS service, Unidades Administrativas), all in EPSG:25830. Attributions:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

These are the lines that will have to stand on the sheet before the PDF can be given to anyone.

## Building block 1. The sheet

A print layout in PyQGIS is `QgsPrintLayout` [3]. It needs to know the project it takes the layers from:

```python
layout = QgsPrintLayout(project)
```

A new print layout is completely empty: it does not even have a page. The method `initializeDefaults` puts one page of standard size into it:

```python
layout.initializeDefaults()
```

The pages of a print layout are kept in its page collection, `pageCollection()`, and can be taken by number, like the elements of a list, starting from zero. We take the first and only one:

```python
page = layout.pageCollection().page(0)
```

We ask for its size: width, height and units:

```python
page.pageSize().width(), page.pageSize().height(), page.pageSize().units()
```

```
(297.0, 210.0, <LayoutUnit.Millimeters: 0>)
```

297 by 210 millimetres is an A4 sheet lying on its side: the width is greater than the height. The units are millimetres: in a print layout everything is measured in millimetres of paper, not in metres of ground.

A landscape sheet does not suit us. We look at why. We take the boundary layer and ask for its extent, the rectangle the boundary fits into, with its width and height in metres:

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
boundary.extent().width(), boundary.extent().height()
```

```
(22321.122399999993, 26841.30740000028)
```

The municipality of Lena is 22.3 kilometres from west to east and 26.8 kilometres from north to south: it is taller than it is wide. Such a shape is better placed on a portrait sheet; otherwise empty margins remain at the sides and the map itself comes out smaller. How much smaller we calculate in "Your data"; for now we simply turn the sheet.

A size on the sheet is given by a pair of numbers, width and height. For this PyQGIS has `QgsLayoutSize`: a size in millimetres [3]. A portrait A4 is 210 wide and 297 high:

```python
page.setPageSize(QgsLayoutSize(210, 297))
```

```python
page.pageSize().width(), page.pageSize().height()
```

```
(210.0, 297.0)
```

The sheet is upright. The last thing is the name. Under this name the print layout will be visible in the QGIS project:

```python
layout.setName("LineReach bands")
```

```python
layout.name()
```

```
'LineReach bands'
```

**In short:** `QgsPrintLayout` is a print layout, a sheet for printing; `initializeDefaults` puts an A4 page on it, and `setPageSize(QgsLayoutSize(width, height))` changes its size in millimetres.

## Building block 2. The map item

There is nothing on the sheet yet. A map on the sheet is the layout item `QgsLayoutItemMap` [3]. It is created for a particular print layout:

```python
map_item = QgsLayoutItemMap(layout)
```

Every item on a sheet raises two questions: where it stands and how big it is.

Where it stands is the position of the item's top left corner, its distance from the left and top edges of the sheet. The position is given by `QgsLayoutPoint`: a point on the sheet, also in millimetres [3]. We leave 10 millimetres from the edges:

```python
map_item.attemptMove(QgsLayoutPoint(10, 10))
```

How big it is: again `QgsLayoutSize`. The sheet is 210 millimetres wide; if we leave 10 on the left and on the right, 210 − 20 = 190 remain for the map. In height, 297 − 20 = 277:

```python
map_item.attemptResize(QgsLayoutSize(190, 277))
```

The method names contain the word "attempt": an attempt to move and to resize. An attempt, because some items have their own limits on position and size, and the print layout may adjust both. A map has no such limits. We check what we got. `positionWithUnits()` answers with the position of the item on the sheet, `sizeWithUnits()` with its size, both in the units of the sheet, for us millimetres:

```python
map_item.positionWithUnits().x(), map_item.positionWithUnits().y(), map_item.sizeWithUnits().width(), map_item.sizeWithUnits().height()
```

```
(10.0, 10.0, 190.0, 277.0)
```

The corner of the map is 10 millimetres from the left and top edges, and the map itself is 190 by 277 millimetres.

The third question is which layers to draw. If we say nothing, the map item draws all the visible layers of the project, and the project has twelve, among them the zones, the municipalities of Asturias and the parishes. On a sheet for the fire service they are not needed. We list the layers we want ourselves. We build the list the same way as the list of layer names at the start of the lesson, only now we take the layers themselves by name:

```python
layers = [project.mapLayersByName(name)[0] for name in ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]]
```

`mapLayersByName(name)` answers with a list of the layers with that name, and `[0]` takes the first of them. We give the list to the map:

```python
map_item.setLayers(layers)
```

```python
[layer.name() for layer in map_item.layers()]
```

```
['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary']
```

The order in this list is the drawing order: the first layer is drawn on top of all the others, the last beneath them all. So the building points come first, and nothing covers them, and the boundary comes last, lying underneath everything else.

The fourth question is which piece of ground to show. We need the whole municipality, that is, the extent of the boundary layer `boundary`, which we already took in the first building block. The method `zoomToExtent` picks the scale of the map so that this whole rectangle fits into the rectangle of the map item:

```python
map_item.zoomToExtent(boundary.extent())
```

What scale did we get?

```python
round(map_item.scale())
```

```
117480
```

A scale of 1:117,480: one millimetre on the sheet is 117.48 metres on the ground. And what piece of ground does the map show now?

```python
map_item.extent().width(), map_item.extent().height()
```

```
(22321.122399999993, 32541.846867368557)
```

In width, exactly the width of the municipality, 22,321 metres. In height, 32,542 metres, more than the height of the municipality, 26,841 metres. Why? The proportions of the map item and of the municipality are different. The map item is more elongated: 277 to 190, while the municipality is 26,841 to 22,321. QGIS takes the scale at which the municipality fits both in width and in height; in width it touches the edges exactly, and above and below a strip of ground beyond the boundary remains.

All that is left is to put the map on the sheet and keep the print layout in the project. An item is put on the sheet with the method `addLayoutItem`:

```python
layout.addLayoutItem(map_item)
```

And the print layouts of a project are kept by its layout manager, `layoutManager()`. We add ours to it:

```python
project.layoutManager().addLayout(layout)
```

```
True
```

`True`: the print layout has been added. Now it is visible in QGIS: **Project → Layouts → LineReach bands** opens it in the layout window. There we can see what the sheet looks like, and even move the map with the mouse. We save the project (**Project → Save**): the print layout is kept in the project file.

**In short:** the map item is the layout item `QgsLayoutItemMap`; `attemptMove(QgsLayoutPoint(x, y))` places its corner, `attemptResize(QgsLayoutSize(width, height))` sets its size, `setLayers` the layers (the first on top), `zoomToExtent` the piece of ground; `addLayoutItem` puts it on the sheet, and `layoutManager().addLayout` keeps the print layout in the project.

## Building block 3. The sheet into a PDF file

The print layout so far lives in the QGIS project. To get a file, it is exported: this is the job of `QgsLayoutExporter` [3]. First we decide where to put the file. Its place is in the results folder `output` of the workspace, next to the buildings file:

```python
pdf_file = Path(project.homePath()) / "output" / "lena_bands.pdf"
```

`project.homePath()` is the folder of the QGIS project, `Path` makes a path of it, and `/` adds a folder and a file name to the path.

The exporter is created for a particular print layout:

```python
exporter = QgsLayoutExporter(layout)
```

And it saves it as a PDF with the method `exportToPdf`. This needs the path to the file as text and the PDF settings. The default settings suit us: `QgsLayoutExporter.PdfExportSettings()` is them.

```python
exporter.exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
```

```
<ExportResult.Success: 0>
```

`Success`: the file has been written. Is it on the disk, and how big is it, in kilobytes?

```python
pdf_file.exists(), pdf_file.stat().st_size // 1024
```

```
(True, 413)
```

The file is there, 413 kilobytes. `stat().st_size` is the size of a file in bytes, and `// 1024` divides it by 1024 as whole numbers, giving kilobytes.

**In short:** `QgsLayoutExporter(layout).exportToPdf(path, settings)` saves a print layout as a PDF and answers `Success` if everything worked.

## Into the script file

We gather everything into the layout script. What is new in it compared with the console:

- **The sheet size, the margins and the list of layers are in the data section.** The script works out the size of the map item itself from the sheet size and the margins.
- **Input check:** all five layers are in the project and all are in EPSG:25830.
- **Running it again.** A project cannot have two print layouts with the same name. If the print layout `LineReach bands` already exists, the script first removes it from the project and then builds it again.
- **Result check:** the scale of the map matches the scale calculated by hand, and the print layout is in the project.
- **Saving:** the bands map PDF, with a check that the file has been written.
- **A warning in the header:** this is a draft, with no legend, scale bar or source attributions, and it is not handed out.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` in the workspace under the name `06_04_layout_pdf.py`. This is the **layout script**; that is what we will call it for the rest of the book.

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

Lines that were not in the console:

| Line | What it does |
|---|---|
| `', '.join(map_layers)` | joins the names in the list into one string, separated by a comma and a space, for printing |
| `manager.layoutByName(layout_name)` | the print layout with that name, if the project has one; if not, `None` |
| `if old_layout:` | the condition holds when the print layout was found; `None` does not pass it |
| `manager.removeLayout(old_layout)` | removes the old print layout from the project, so that the new one can take its place |
| `page_width_mm - 2 * margin_mm` | the width of the map: the sheet without the two margins, left and right |
| `boundary.extent().width() / (map_width_mm / 1000)` | the scale denominator at which the municipality fits the map exactly in width: metres of ground divided by metres of paper (millimetres divided by 1000) |
| `max(..., ...)` | of the two denominators, by width and by height, we take the larger: with it the municipality fits both ways |
| `abs(map_item.scale() - expected_scale) > 1` | `abs` is the size of a number without its sign; if the scales differ by more than one, the script stops |
| `{map_item.scale():.0f}` | the scale in an f-string with no decimal places |
| `result != QgsLayoutExporter.Success` | if the exporter did not answer `Success`, there is no file, and the script stops |

## Running it

We save the layout script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

```
layers on the map: buildings_points, lines_btn, lines_osm, lines_ideas, boundary
the old layout LineReach bands removed from the project
layout LineReach bands: page 210 x 297 mm, map 190 x 277 mm, scale 1:117480
saved: lena_bands.pdf, 413 KB
```

The second line appeared because we had already assembled a print layout with this name in the console: the script removed it and built it again. The scale is the same, 1:117,480, and the file is the same, 413 kilobytes. We save the project (**Project → Save**).

## Checking the result a second way

**The scale by hand.** A scale is how many metres of ground fall on one metre of paper. The map item is 190 millimetres wide, that is, 0.190 metres, and 277 millimetres high, 0.277 metres. We divide the size of the municipality by the size of the map:

```python
round(boundary.extent().width() / 0.190), round(boundary.extent().height() / 0.277)
```

```
(117480, 96900)
```

In width the municipality fits at a scale of 1:117,480, in height already at 1:96,900. To fit both ways, the larger denominator is needed, that is, the smaller scale, 1:117,480. That is exactly what QGIS chose. It also explains the strips above and below: in height a larger scale would have been enough for the municipality.

**The print layout is in the project.** We ask the layout manager for the names of all the print layouts of the project:

```python
[layout.name() for layout in QgsProject.instance().layoutManager().layouts()]
```

```
['LineReach bands']
```

One print layout, ours: the script removed the old one from the console, and there are not two with the same name.

**The page size in the PDF itself.** Inside a PDF file the size of each page is recorded in a line `/MediaBox [...]`: four numbers, the lower left and upper right corners of the page [5]. We read the file as bytes and find these lines. `read_bytes()` reads the whole file as bytes. For the search we use `re`, the Python module for searching a text by a pattern (a regular expression) [8]. The QGIS 4.4 console loads it by itself at start-up, like `sys` and `Path`, so no `import` is needed here. If the console still answers `NameError: name 're' is not defined`, we run `import re` and repeat the line. `re.findall(pattern, text)` finds all the places in a text that match the pattern and answers with a list of them. Our pattern is everything in square brackets after `/MediaBox`. It reads part by part:

| Part of the pattern | What it means |
|---|---|
| `/MediaBox` and a space | these characters, as they are |
| `\[` | an opening square bracket; the backslash before it means "the bracket itself", because without it square brackets have a special role in a pattern |
| `(` and `)` | only what stands between the round brackets goes into the answer |
| `[^\]]*` | any characters except a closing square bracket, as many in a row as there are |
| `\]` | a closing square bracket |

Two letters stand before the quotes of the pattern. `b` means the pattern is also made of bytes, like the file. `r` (raw) tells Python to leave the backslashes in the pattern alone and pass them to the `re` module unchanged.

```python
pdf_file = Path(QgsProject.instance().homePath()) / "output" / "lena_bands.pdf"
```

```python
re.findall(rb"/MediaBox \[([^\]]*)\]", pdf_file.read_bytes())
```

```
[b'0 0 595.000000 842.000000', b' 0 0 595 842 ']
```

The page runs from the point 0, 0 to the point 595, 842. The answer has two entries although there is one page; the size is the same in both, only the numbers are written differently. The reason is that the file was written in two passes. First QGIS put the sheet into the PDF. Then it added to the end of the file the data that say which place on the ground the map corresponds to, and with them a new copy of the description of the page [3]. This is the usual way in PDF: changes are appended to the end of the file, the old content is not erased, and a program that opens the file takes the last entry [5]. These numbers are not millimetres: in PDF lengths are measured in points, and a point is 1/72 of an inch [5]. An inch is 25.4 millimetres, so points are turned into millimetres like this: divide by 72 and multiply by 25.4.

```python
round(595 / 72 * 25.4), round(842 / 72 * 25.4)
```

```
(210, 297)
```

210 by 297 millimetres: a portrait A4, the sheet we set.

**By eye.** We open `output/lena_bands.pdf` (a double click on the file in Finder on macOS, in File Explorer on Windows or in the file manager on Linux). A portrait sheet with white margins around the map; the boundary of Lena fills the map in width, and above and below a strip beyond the boundary can be seen. The building points lie above the lines, the boundary underneath. The colours of the lines and the boundary are whatever these layers have in the project; we set symbols for them together with the legend. The same sheet in QGIS: **Project → Layouts → LineReach bands**.

```{figure} ../images/ch06-04-draft-pdf.png
:alt: The draft bands map PDF: a portrait A4 sheet, the municipality of Lena across the width of the map, residential buildings as points in the colours of the bands, three lines layers and the municipal boundary; the legend, scale bar and source attributions are not on the sheet yet. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The draft bands map PDF: a portrait A4 sheet, the municipality of Lena across the width of the map, residential buildings as points in the colours of the bands, three lines layers and the municipal boundary; the legend, scale bar and source attributions are not on the sheet yet. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Did you know

Why is an A4 sheet exactly 210 by 297 millimetres? The numbers look random, but there is simple geometry behind them. The sizes of the A series are set by the international standard ISO 216 [4]. All the sheets of this series are similar to one another: the long side is to the short side as the square root of two. Only at this ratio does a sheet cut in half across its long side give two sheets of the same proportions: A3 in half is two A4, A4 in half is two A5 [7]. We check it on A4:

```python
297 / 210, 2 ** 0.5
```

```
(1.4142857142857144, 1.4142135623730951)
```

The ratio of the sides of A4 and the square root of two agree to the fourth digit: the sides are rounded to a whole millimetre.

The largest sheet of the series, A0, is chosen so that its area is one square metre, and each next one is half of the one before [7]. A0 is 841 by 1189 millimetres. Its area in square millimetres:

```python
841 * 1189
```

```
999949
```

51 square millimetres short of a million, that is, of a square metre. A4 is A0 cut in half four times: a sixteenth of a square metre. That is why paper is sold by the weight of a square metre: a pack of A4 at 80 grams per square metre means 5 grams per sheet.

For us this has one practical advantage. A map assembled on A4 can be enlarged to A3 or A2 without distortion: the proportions of the sheet are the same, only the scale changes.

## Programmer's secrets

**Millimetres on the sheet, metres on the ground.** The position and size of layout items are given in millimetres of paper, and the extent of the map in metres of the layers' coordinate system. Only the scale links them. Mix them up, and the map comes out kilometres in size or a fraction of a millimetre.

**The order of layers in the map item is the order of the list.** The first layer in `setLayers` is drawn on top. Points go first, the base layer last.

**A print layout that can be repeated.** A script that adds something to a project would add a second copy on its second run. So the script first looks for a print layout with the same name and removes it. That way the script can be run as many times as we like, and the project always has one print layout.

**One measure, one place.** The sheet size and the margins stand once in the data section, and the script works out the size of the map from them. If we want 15-millimetre margins, one line changes, and the map becomes smaller by itself.

## New terms

| Term | What it means |
|---|---|
| print layout, `QgsPrintLayout(project)` | a sheet for printing with items on it; kept in the QGIS project |
| `initializeDefaults()` | puts one page of standard size into an empty print layout |
| `pageCollection().page(0)` | the first page of a print layout |
| `QgsLayoutSize(width, height)` | a size on the sheet, in millimetres by default |
| `QgsLayoutPoint(x, y)` | a point on the sheet: distance from the left and top edges, in millimetres by default |
| map item, `QgsLayoutItemMap(layout)` | a layout item that shows a map |
| `attemptMove`, `attemptResize` | place an item on the sheet and set its size |
| `setLayers(list)` | which layers the map item draws; the first on top |
| `zoomToExtent(extent)` | pick the scale so that the extent fits entirely into the map item |
| `scale()` | the scale denominator of the map item |
| `addLayoutItem(item)` | put an item on the sheet |
| layout manager, `layoutManager()` | where a project keeps its print layouts: `addLayout`, `layoutByName`, `removeLayout`, `layouts` |
| `QgsLayoutExporter(layout)` | turns a print layout into a file |
| `exportToPdf(path, settings)` | saves a print layout as a PDF; the answer `Success` means the file has been written |
| point | the unit of length in PDF: 1/72 of an inch |
| search pattern (regular expression), `re.findall(pattern, text)` | a way of writing what to look for in a text; `re.findall` answers with a list of all the places that match it |

## If something goes wrong

**`ValueError: the project has no layer buildings_points`**: the project has no points layer, or is missing one of the lines layers. Most often the project was not saved after the colours script. We run the colours script, save the project and run the layout script again.

**A second print layout with the same name is not added.** The layout manager does not accept two print layouts with one name:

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

`False`: the print layout was not added, and it will not get into the PDF. That is why the layout script removes the old print layout before adding the new one.

**The map item came out the wrong size.** A map has a second way of showing a piece of ground, `setExtent`. It shows exactly the given rectangle of ground, with no strips, but to do so it changes the size of the map item itself:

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

We asked for a map 277 millimetres high and got 228.5: `setExtent` fitted the height of the map to the proportions of the municipality. When the size of the map item matters, and it always matters if there are other items on the sheet, we use `zoomToExtent`: it changes the scale and leaves the size of the map alone.

**The PDF is empty, with no map.** The map was created but not put on the sheet: `layout.addLayoutItem(map_item)` was forgotten. An item that is not on the sheet does not get into the PDF.

## Your data

The layout script works for any municipality that has a points layer, lines layers and a boundary layer. On other data we look at three things.

**Portrait or landscape sheet.** We calculate the scale for both positions of the sheet, as in "Checking the result a second way": for each, two divisions, by width and by height, and the larger of the two answers. Whichever sheet gives the smaller denominator is the one to take: on it the map is larger. For Lena the portrait sheet gives 1:117,480. On a landscape sheet the map would be 277 millimetres wide and 190 high:

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.190))
```

```
141270
```

1:141,270, a scale 1.2 times smaller: for Lena the portrait sheet is better. If the municipality stretches from west to east, landscape wins, and then the width and height of the sheet swap places in the data section of the script.

**How much ground beyond the boundary.** We look at `map_item.extent()` after `zoomToExtent`: how much bigger it is than the extent of the boundary, and on which sides. Wide strips mean the shape of the sheet suits the shape of the municipality badly.

**Is it too small.** At a scale of 1:117,480 one millimetre on the sheet is about 117 metres. A dot 1.2 millimetres across covers about 140 metres of ground. That is enough for an overview of the municipality; to make out individual streets, a bigger sheet or a map of a smaller piece of ground is needed.

## Three questions to think about

1. Why are the position and size of the map item given in millimetres, but the piece of ground in metres?

:::{dropdown} Answer
They are two different things. Millimetres are the size of the paper: an A4 sheet is the same for any map. Metres are the size of the ground in the layers' coordinate system. The scale links them: how many metres of ground fall on one millimetre of sheet.
:::

2. Why did the map of Lena on a portrait sheet keep strips of ground above and below, but not at the sides?

:::{dropdown} Answer
The proportions differ: the map item is more elongated than the municipality. QGIS chooses a scale at which the municipality fits both ways. In width it touches the edges exactly, while in height space is left over, and the ground beyond the boundary fills it.
:::

3. Why can our PDF not be given to anyone yet?

:::{dropdown} Answer
The sheet has no source attributions for the data, and the licences of the cadastre, BTN, OpenStreetMap and IDEAS require the attribution to stand next to the data. There is also no legend or scale bar, without which the map cannot be read: it is not clear what the colour of a point means, or what distance on the ground falls on a centimetre.
:::

## Three exercises

1. What would the scale be if the map were put on a portrait A3 sheet, 297 by 420 millimetres, with the same 10-millimetre margins? Calculate it in the console, without a print layout; the boundary layer is `boundary`.

:::{dropdown} Answer
The map item would be 297 − 20 = 277 millimetres wide and 420 − 20 = 400 high, that is, 0.277 and 0.400 metres.

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.400))
```

```
80582
```

1:80,582. The scale is larger than on A4, 1:117,480, by a factor of 1.46: a little more than the square root of two (1.41). On A3, too, the municipality touches the width of the sheet, and the margins are still 10 millimetres, so on a larger sheet they take a smaller share: the width of the map has grown from 190 to 277 millimetres, 277 / 190 = 1.46 times.
:::

2. How many residential buildings in Lena stand closer than 25 metres to a line? Count them on the points layer.

:::{dropdown} Answer
```python
points = QgsProject.instance().mapLayersByName("buildings_points")[0]
```

```python
len([f for f in points.getFeatures() if f["band"] <= 2])
```

```
228
```

228 buildings, bands 1 and 2: closer than 10 metres and from 10 to 25. This is an exploratory number.
:::

3. How many dwellings are in the buildings of the first band, closer than 10 metres to a line? Count them on the points layer `points`.

:::{dropdown} Answer
```python
sum(f["numberOfDwellings"] for f in points.getFeatures() if f["band"] == 1)
```

```
151
```

151 dwellings. `sum` adds up the numbers of dwellings of all the buildings whose `band` equals 1. The points layer inherited the fields of the bands layer, so the same things can be counted on it as on the buildings.
:::

## Notes and sources

1. LineReach, specification `docs/SPEC.md`: section 5 (result 1), section 7 (the layer with every building stays with the user). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. QGIS User Guide 4.4, Laying out the maps. <https://docs.qgis.org/4.4/en/docs/user_manual/print_composer/index.html> (accessed 21.12.2026).
3. QGIS Python API 4.4: `QgsPrintLayout` <https://qgis.org/pyqgis/4.4/core/QgsPrintLayout.html> ; `QgsLayoutItemMap` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemMap.html> ; `QgsLayoutSize` <https://qgis.org/pyqgis/4.4/core/QgsLayoutSize.html> ; `QgsLayoutPoint` <https://qgis.org/pyqgis/4.4/core/QgsLayoutPoint.html> ; `QgsLayoutExporter` <https://qgis.org/pyqgis/4.4/core/QgsLayoutExporter.html> ; `QgsLayoutManager` <https://qgis.org/pyqgis/4.4/core/QgsLayoutManager.html> (accessed 21.12.2026). The setting `appendGeoreference` of `QgsLayoutExporter.PdfExportSettings` is on by default: QGIS 4.4 source code, `src/core/layout/qgslayoutexporter.h`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/layout/qgslayoutexporter.h> (accessed 27.12.2026).
4. ISO 216:2007, Writing paper and certain classes of printed matter — Trimmed sizes — A and B series, and indication of machine direction. <https://www.iso.org/standard/36631.html>
5. ISO 32000-1:2008, Document management — Portable document format — Part 1: PDF 1.7, section 8.3.2.3 (the default unit of length is 1/72 of an inch), the page dictionary with `MediaBox`, and section 7.5.6 "Incremental Updates" (changes are appended to the end of the file); free copy from Adobe. <https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf>
6. The code answers were obtained by us on 21.12.2026 in QGIS 4.4.0 (macOS) on the points layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026). The cells added later were run on 27.12.2026 in Python 3.13: they are plain Python, and their answers do not depend on the version.
7. M. Kuhn, International standard paper sizes: the ratio of the sides is the square root of two, the area of A0 is one square metre. <https://www.cl.cam.ac.uk/~mgk25/iso-paper.html> (accessed 21.12.2026).
8. Python Software Foundation, The Python Standard Library, "re — Regular expression operations", `re.findall`. <https://docs.python.org/3/library/re.html> (accessed 27.12.2026).
