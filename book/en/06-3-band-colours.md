---
title: "Band colours on the map"
---

## Where we left off

Every residential building in Lena has a distance band to the line. The bands layer holds 4183 buildings: number of dwellings (`numberOfDwellings`), distance to the axis of the nearest line (`distance_m`), the map that line comes from (`line_source`), its voltage class (`voltage_class`) and the band number from 1 to 5 (`band`). In the first band, closer than 10 metres, there are 53 buildings; in the second, from 10 to 25 metres, 175; in the third, 395; in the fourth, 950; in the fifth, 100 metres and beyond, 2610. There is also the table by parish, with the small numbers hidden. All the layers are in EPSG:25830, in metres.

So far all these answers are numbers in an attribute table. To see where exactly in the municipality the houses near the lines stand, we have to show them on a map, in such a way that the band can be read from the colour.

Today we colour the residential buildings by band, with code.

Files and layers of the lesson. Two names are new, and that is what we will call them for the rest of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `buildings_bands` | **bands layer** | the residential buildings of Lena with distance and band, from the buildings file `output/buildings.gpkg` |
| `config/distance_bands.csv` in the tool folder `linereach` | **bands file** | the limits and labels of the five bands |
| `scripts/linereach_core.py` | **core** | our rules in plain Python; today we need `read_bands` and `count_by_band` from it |
| `scripts/06_03_band_colours.py` | **colours script** | a new script: puts a point on every building and colours the points by band |
| layer `buildings_points` | **points layer** | a new layer in the buildings file: one point on every residential building, with the fields of the bands layer and the colours of the bands |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The first version of the tool, 0.1, answers the first half of the question: who lives near the lines. For it we already have the three maps of lines and their comparison, the residential buildings of the cadastre, the parishes, the distance from each building to the line, the band of each building and the table by parish.

What remains is to show the result and check it. Today, the band colours on the map. After that, the print layout: a map with a legend, source attributions and a scale bar, which can be saved as a PDF and handed over. Then the check of the distances on the orthophoto: does what the tool calculated match what can be seen in the image? After that version 0.1 is ready.

Who needs such a map? The fire service, 112, the distribution company and the municipality, that is, those who will act. The points layer is a view of result 1, the layer with every building, and it stays with whoever runs the tool [1]: every house can be seen in it. For open publication, in the book and on the website, we give such a map only at a small scale: the whole municipality or most of it. At that scale a house is a coloured dot a millimetre across, and no single house can be recognised from it.

The LineReach study needs this map too, not as a number but as a way of seeing a pattern: do the houses near the lines stand in clusters, in a few valleys, or are they scattered over the whole municipality? The study's numbers are already calculated in the table; the map helps to understand what lies behind them.

## Preparation: the bands layer and the core

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need `buildings_bands`. If it is missing (for example, the project was not saved after the table script), we run the table script `scripts/06_02_bands_table.py` again: it adds the layer to the project. Then we save the project (**Project → Save**).

We take the bands layer:

```python
buildings = QgsProject.instance().mapLayersByName("buildings_bands")[0]
```

```python
buildings.featureCount(), buildings.crs().authid(), QgsWkbTypes.displayString(buildings.wkbType())
```

```
(4183, 'EPSG:25830', 'MultiPolygon')
```

4183 buildings in EPSG:25830; the geometry is multipart polygons, the outlines of the buildings. `QgsWkbTypes.displayString` turns the code of a geometry type into its name.

We bring in the core and read the bands from the bands file:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

`sys.path.append` shows the console the folder `scripts`, where the core lives. `read_bands` reads the bands file, checks it and answers with a list of five bands: each has a number `band`, a lower limit `from_m`, an upper limit `to_m` and a label `label`.

## What we want to know

How to make every residential building visible on the map, with its band readable from the colour.

The picture of the lesson:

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

The diagram reads from top to bottom. At the top is the bands layer: the outlines of the buildings with the field `band`. The first arrow puts one point on every building, giving a points layer with the same fields. Why points and not outlines, we work out in the first building block. Then the renderer is assembled from three parts. The symbol is one coloured dot. A category links a value of the field `band` to its symbol and to a text for the legend; there are five categories, one per band. The renderer tells the layer: look at the field `band` and draw each feature with the symbol of its category. At the bottom is the same points layer, now in the colours of the bands.

Step by step:

1. **A point on every building.** Why a point, and why not the centre of the building.
2. **One symbol.** A coloured dot in code.
3. **A symbol for each band.** Five categories.
4. **The layer's renderer.** The layer draws each point in the colour of its band.

The new skill of the lesson is setting a layer's symbology with code: each feature gets its own symbol according to the value of a field. The code belongs to the QGIS layer. From the core we take the bands, so that the number of categories and their labels come from the bands file rather than being typed in by hand.

The check of the lesson: the number of points of each colour, counted by a selection on the field, matches the number of buildings in each band, and every point has the same band as its building.

## Data for this lesson

There are no new data: we work with the bands layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026) and with the municipality boundary layer (IDEAS service, Unidades Administrativas) in EPSG:25830. Attributions:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

We take the band colours from ColorBrewer, a set of colour schemes for maps; more about it in "Did you know" [4].

## Building block 1. A point on every building

Why not colour the outlines of the buildings themselves? We look at the sizes. We take the layer of the municipal boundary and ask for its extent, the rectangle the layer fits into, with its width `width()` and height `height()` in metres:

```python
boundary = QgsProject.instance().mapLayersByName("boundary")[0]
```

```python
round(boundary.extent().width()), round(boundary.extent().height())
```

```
(22321, 26841)
```

Lena is 22 kilometres from west to east and almost 27 from north to south. An A4 sheet is 297 millimetres long. To fit 26,841 metres on it, they have to be laid into about 270 millimetres: one millimetre of map is about a hundred metres of ground, a scale of about 1:100,000. Across the width it comes out smaller still: the sheet is 210 millimetres wide, about 190 of them are left for the map, and 22,321 metres fit into them at a scale of about 1:120,000. A house 10 by 10 metres at that scale is about a tenth of a millimetre; it cannot be seen, whatever its colour. But a point whose size is set in millimetres on the map can be seen at any scale. So on the overview map we show every building as a point.

The first thing that comes to mind is the centre of the building. Processing has `native:centroids` for this, in the **Processing Toolbox** panel **Centroids** [2]. It makes a points layer: for each feature, a point at the centroid of its geometry, with the same fields.

So that we can compare the points with the outlines later, we put the outlines into a dictionary by cadastral reference:

```python
outlines = {b["localId"]: b.geometry() for b in buildings.getFeatures()}
```

The centres of the buildings:

```python
centroids = processing.run("native:centroids", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
```

| Parameter | What it means |
|---|---|
| `"INPUT": buildings` | which layer to place points for |
| `"ALL_PARTS": False` | one point per building, even if the outline is multipart; with `True` a point would go on every part |
| `"OUTPUT": "memory:"` | the result is a temporary layer in memory |

```python
centroids.featureCount(), QgsWkbTypes.displayString(centroids.wkbType()), centroids.fields().names()
```

```
(4183, 'Point', ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

4183 points with the same fields as the buildings. But does the centre always lie on the building itself? We count the points that do not touch the outline of their building. `intersects`, which we already know, answers `True` if two geometries have a point in common:

```python
len([c for c in centroids.getFeatures() if not c.geometry().intersects(outlines[c["localId"]])])
```

```
75
```

75 centres lie outside their buildings. And how far away is the farthest one?

```python
max(c.geometry().distance(outlines[c["localId"]]) for c in centroids.getFeatures())
```

```
55.18609163196671
```

55 metres. This happens with multipart outlines and with outlines shaped like a U or an L: the centroid of such a shape falls between its parts, in a yard or on a street.

```
   +---+       +---+
   |   |       |   |
   |   |   x   |   |      x: the centroid, in the yard
   |   +-------+   |
   |               |
   +---------------+
```

The diagram shows a U-shaped building: two wings joined at the bottom. The centroid of the whole shape, the cross, falls in the empty yard between the wings. A point there would mean "the house stands in the yard", and that is not true.

On the overview map 55 metres is half a millimetre, invisible to the eye. But a point that does not stand on its own house is an error that will show up at the first zoom. There is another tool for this: `native:pointonsurface`, **Point on surface** [2]. It places a point that is guaranteed to lie on the geometry itself.

```python
points = processing.run("native:pointonsurface", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
```

The parameters are the same as for the centroids.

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

Not one point outside its building. These are the points we will use.

**In short:** on the overview map we show a building as a point, because an outline cannot be seen at that scale; `native:centroids` puts the point off the house for 75 buildings, `native:pointonsurface` always on the house.

## Building block 2. One symbol

How QGIS draws a point is decided by the symbol. The symbol for points in PyQGIS is `QgsMarkerSymbol` (a marker is a sign on a map). The simplest way to make one is the method `createSimple`: it is given a dictionary of properties, with keys and values as text [3].

```python
symbol = QgsMarkerSymbol.createSimple({"name": "circle", "color": "#bd0026", "size": "1.2", "outline_style": "no"})
```

| Property | What it means |
|---|---|
| `"name": "circle"` | the shape of the symbol: a circle |
| `"color": "#bd0026"` | the fill colour in hexadecimal notation: `#` and three pairs of digits, red, green, blue, from `00` to `ff`; `bd0026` is dark red |
| `"size": "1.2"` | the size of the symbol in millimetres on the map: the dot will be 1.2 mm at any scale |
| `"outline_style": "no"` | no outline: with thousands of points, outlines merge into a grey mess |

We ask the symbol what we got:

```python
symbol.color().name(), symbol.size(), symbol.type()
```

```
('#bd0026', 1.2, <SymbolType.Marker: 0>)
```

The colour we set, a size of 1.2 millimetres, and the type is a symbol for points (`Marker`).

**In short:** `QgsMarkerSymbol.createSimple` makes a symbol for points from a dictionary of properties: shape, colour, size in millimetres, outline.

## Building block 3. A symbol for each band

We need five symbols, one per band. And each symbol has to know which value of the field it belongs to and what to say about it in the legend. QGIS calls this bundle a category: `QgsRendererCategory`, a value, a symbol and a label [3].

One category, for band 1:

```python
category = QgsRendererCategory(1, symbol, "1: 0-10 m, under or beside the conductors")
```

```python
category.value(), category.label()
```

```
(1, '1: 0-10 m, under or beside the conductors')
```

The value 1 is what sits in the field `band` of the buildings in the first band. The label will go into the legend.

We put the colours of the five bands into a dictionary: the key is the band number, the value is the colour.

```python
band_colours = {1: "#bd0026", 2: "#f03b20", 3: "#fd8d3c", 4: "#fecc5c", 5: "#bdbdbd"}
```

The first four run from dark red to yellow, from the YlOrRd scheme (yellow, orange, red) of the ColorBrewer set [4]. The closer to the line, the darker and redder the dot: the eye notices dark and warm colours first. The fifth band, 100 metres and beyond, is grey: these houses are on the map too, but they do not compete for attention with those near the lines.

Now the five categories in a loop. First an empty list:

```python
categories = []
```

And a loop over the bands from the bands file, one console entry of three lines; after the last line we press **Enter** once more, on the empty line:

```python
for band in bands:
    band_symbol = QgsMarkerSymbol.createSimple({"name": "circle", "color": band_colours[band.band], "size": "1.2", "outline_style": "no"})
    categories.append(QgsRendererCategory(band.band, band_symbol, str(band.band)))
```

| Line | What it does |
|---|---|
| `for band in bands:` | each band from the bands file, in turn |
| `band_colours[band.band]` | the colour of this band from the dictionary |
| `QgsMarkerSymbol.createSimple(...)` | a new symbol for this band: every category needs its own symbol |
| `QgsRendererCategory(band.band, band_symbol, str(band.band))` | a category: field value, symbol, label; in the console, for brevity, the label is just the number; in the script it will be the full one |
| `categories.append(...)` | add the category to the list |

```python
len(categories), [c.value() for c in categories]
```

```
(5, [1, 2, 3, 4, 5])
```

Five categories, values from 1 to 5.

In the script the labels will be full, with the limits of the band. So that a limit prints without a needless zero, `10` and not `10.0`, we write the format `:g` in the f-string:

```python
f"{bands[4].from_m:g}", f"{bands[0].to_m:g}", f"{10.5:g}"
```

```
('100', '10', '10.5')
```

`:g` drops the zero after the decimal point if the number is whole, and keeps the fractional part if there is one.

**In short:** `QgsRendererCategory` links a field value to a symbol and a label for the legend; we build the five categories in a loop over the bands from the bands file.

## Building block 4. The layer's renderer

The last part is the renderer: the rule by which the layer chooses a symbol for each feature. The renderer by categories is `QgsCategorizedSymbolRenderer`: it is given the name of a field and a list of categories [3]. For each feature it looks at the value of that field, finds the category with that value and draws the feature with its symbol.

```python
renderer = QgsCategorizedSymbolRenderer("band", categories)
```

```python
renderer.classAttribute(), len(renderer.categories())
```

```
('band', 5)
```

The renderer looks at the field `band`, and there are five categories: `classAttribute()` answers with the name of the field by which the renderer divides the features, `categories()` with the list of its categories. How will it find the category for a feature? The method `categoryIndexForValue` answers with the position of the category in the list for a given value:

```python
renderer.categoryIndexForValue(2), renderer.categoryIndexForValue(7)
```

```
(1, -1)
```

For the value 2, category number 1: counting in the list starts from zero, so the first category is number 0 and the second is number 1. For the value 7 there is no category, and the answer is -1: the renderer will not draw a feature with that value at all. So every value in the field must have its own category. We build the categories from the bands in the bands file, and the script will check that a colour is set for each of them.

A renderer is set on a layer with the method `setRenderer`. The script will do this: it saves the points layer to the buildings file and sets the renderer on the saved layer.

**In short:** `QgsCategorizedSymbolRenderer(field, categories)` draws each feature with the symbol of the category of its value; a value without a category is not drawn.

## Into the script file

We gather everything into the colours script. What is new in it compared with the console:

- **The colours and the dot size are in the data section**, with the source of the colours in the comment at the top.
- **Input check:** colours are set for exactly the bands that are in the bands file. If a sixth band appears in the file, the script stops and says so, instead of drawing some of the houses invisible.
- **Full category labels** with the band limits: `1: 0-10 m, under or beside the conductors`; the last band has no upper limit, and its label is different: `5: 100 m and more, beyond 100 m`. The label is made of two parts: the limits, which the script takes from the numbers in the bands file, and the words from the `label` column of the same file. For the last band the two parts say the same thing; we leave it so, so that all five labels are built alike.
- **Result check:** as many points as buildings, and every point lies on its building.
- **The points layer goes into the buildings file** (`"OVERWRITE": False` adds the layer without touching the others), is added to the project, and the renderer is set on the saved layer. `renderer.clone()` is a copy of the renderer for this layer. `triggerRepaint()` asks QGIS to redraw the layer.
- **A second run** does not add a second layer, but sets the colours again: this is handy if we have changed the colours at the start of the script.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` in the workspace under the name `06_03_band_colours.py`. This is the **colours script**; that is what we will call it for the rest of the book.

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

A few lines that were not in the console:

| Line | What it does |
|---|---|
| `from qgis.core import (... )` | several names from `qgis.core` in one import; the brackets let the list continue onto a second line |
| `sorted(band_colours) != [band.band for band in bands]` | `sorted` of a dictionary gives its keys in order, `[1, 2, 3, 4, 5]`; we compare them with the band numbers from the file |
| `"size": str(point_size_mm)` | symbol properties are text, so we turn the number into text |
| `if band.to_m is None:` | the last band has no upper limit, so the label says "100 m and more" |
| `core.count_by_band([...])` | a core function: how many points in each band |
| `renderer.categories()[...].label()` | the label of the category of this band, for printing |
| `saved_layer.setRenderer(renderer.clone())` | set a copy of the renderer on the saved layer |

## Running it

We save the colours script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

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

There are as many points in each band as there are buildings in it. We save the project (**Project → Save**): the renderer is stored in the project file, and next time the project opens the layer will have the same colours. On a second run of the script the last line will be `the project already has the layer buildings_points: colours set again`.

So that the points are not hidden under other layers, we drag the layer `buildings_points` to the top of the list in the **Layers** panel: QGIS draws layers from the bottom up, and the top layer ends up above the rest. To see the whole municipality, we right-click the layer `boundary` and choose **Zoom to Layer(s)**.

## Checking the result a second way

**The colours of the saved layer.** We take the points layer from the project:

```python
saved = QgsProject.instance().mapLayersByName("buildings_points")[0]
```

```python
saved.featureCount(), saved.renderer().type(), saved.renderer().classAttribute()
```

```
(4183, 'categorizedSymbol', 'band')
```

A renderer by categories, on the field `band`. Its categories, with value, colour and label:

```python
[(c.value(), c.symbol().color().name(), c.label()) for c in saved.renderer().categories()]
```

```
[(1, '#bd0026', '1: 0-10 m, under or beside the conductors'), (2, '#f03b20', '2: 10-25 m, very close'), (3, '#fd8d3c', '3: 25-50 m, close'), (4, '#fecc5c', '4: 50-100 m, near'), (5, '#bdbdbd', '5: 100 m and more, beyond 100 m')]
```

Five colours, in the order we set them.

**The number of points of each colour, by selection.** The script counted the points by band with a core function. We count them another way, with a request to the layer, which we already know. `QgsFeatureRequest` is a request for the features of a layer, and `setFilterExpression` sets a condition in the QGIS expression language, as in the **Select by Expression** window: a field name in double quotes.

```python
request = QgsFeatureRequest().setFilterExpression('"band" = 1')
```

```python
len(list(saved.getFeatures(request)))
```

```
53
```

53 points in the first band. The same for all five:

```python
[len(list(saved.getFeatures(QgsFeatureRequest().setFilterExpression(f'"band" = {b}')))) for b in [1, 2, 3, 4, 5]]
```

```
[53, 175, 395, 950, 2610]
```

The same numbers the script printed, and the same as in the bands layer.

**Every point has the band of its building.** We put the bands of the buildings into a dictionary by cadastral reference and look for points whose band is different:

```python
band_of = {b["localId"]: b["band"] for b in buildings.getFeatures()}
```

```python
len([p for p in saved.getFeatures() if p["band"] != band_of[p["localId"]]])
```

```
0
```

Not one: each point got the fields of its building unchanged.

**By eye.** On the map the building points are coloured by band: dark red and red right next to the lines, orange and yellow farther away, grey from 100 metres. We look at where the dark points gather: along the valleys the lines run through, or all over the municipality.

```{figure} ../images/ch06-03-band-colours.png
:alt: The municipality of Lena in the QGIS project, at a scale of about 1:70,000: residential buildings as points in the colours of their distance band to the line (dark red, closer than 10 m; grey, 100 m and beyond), the three lines layers, the parishes and the municipal boundary. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The municipality of Lena in the QGIS project, at a scale of about 1:70,000: residential buildings as points in the colours of their distance band to the line (dark red, closer than 10 m; grey, 100 m and beyond), the three lines layers, the parishes and the municipal boundary. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Did you know

The ColorBrewer colour schemes were made by the cartographer Cynthia Brewer of Penn State (USA). In 2003 she and Mark Harrower described them in a cartographic journal: the schemes are chosen so that neighbouring colours on a map can be told apart by eye, and so that the order of the colours reads as the order of the values [5]. There are three kinds of scheme: sequential, for values from small to large, like our bands; diverging, when the middle matters and the departures from it in both directions; and qualitative, for categories with no order, such as the BTN, OpenStreetMap and IDEAS line maps. On the website each scheme is marked as suitable or not for printing and for people with colour vision deficiency [4]. These schemes are also in QGIS itself, among the colour ramps: the class `QgsColorBrewerColorRamp` [3]. We ask it for the five-colour YlOrRd scheme:

```python
ramp = QgsColorBrewerColorRamp("YlOrRd", 5)
```

```python
[ramp.color(i / 4).name() for i in range(5)]
```

```
['#ffffb2', '#fecc5c', '#fd8d3c', '#f03b20', '#bd0026']
```

`color` takes a colour by its position on the ramp from 0 to 1, so the five positions are 0, 0.25, 0.5, 0.75 and 1. The last four colours are exactly our colours for bands 4, 3, 2 and 1. The lightest, `#ffffb2`, we replaced with grey for the fifth band: pale yellow dots on a light map are hardly visible.

## Programmer's secrets

**Symbol properties are text.** `createSimple` takes a dictionary in which numbers too are written as text: `"size": "1.2"`. That is also how QGIS stores symbology in the project file.

**We keep the list of categories in a variable.** `renderer.categories()` returns a new copy of the list every time. If we take a symbol from such a copy in one line, `renderer.categories()[2].symbol()`, the copy disappears right after the line, and the symbol with it. It is safer to put the list into a variable first and then take from it. How this shows up is in "If something goes wrong".

**Colours in one place.** The dictionary `band_colours` in the data section is the only place where the colours are set. If we want another scheme, one line changes, and the input check makes sure there are as many colours as bands.

**Point on surface, not the centre.** When a point must stand on the feature and not somewhere near it, we use `pointonsurface`. The centroid is needed where the centre itself matters, for example to calculate distances between the centres of plots.

## New terms

| Term | What it means |
|---|---|
| symbol | how a feature is drawn: shape, colour, size |
| `QgsMarkerSymbol.createSimple(properties)` | a symbol for points from a dictionary of properties |
| category, `QgsRendererCategory(value, symbol, label)` | a bundle: field value, symbol, label in the legend |
| renderer | the rule by which a layer chooses a symbol for each feature |
| `QgsCategorizedSymbolRenderer(field, categories)` | a renderer by categories: the symbol by the value of a field |
| `setRenderer(renderer)` | set a renderer on a layer |
| `native:centroids` | a Processing tool: a point at the centroid of each feature |
| `native:pointonsurface` | a Processing tool: a point that always lies on the feature itself |
| format `:g` in an f-string | a number without a needless zero after the decimal point: `10`, not `10.0` |

## If something goes wrong

**`ValueError: the project has no layer buildings_bands: run the table script first`**: the project has no bands layer. Most often the project was not saved after the table script. We run the table script, save the project and run the colours script again.

**The colour of a category prints as `'#000000'`, black.** This happens if we take the symbol from a copy of the list of categories in one line:

```python
saved.renderer().categories()[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#000000'
```

The copy of the list disappeared before we asked for the colour. There is no need to repeat this line: the symbol belonged to a copy that no longer exists, and the answer in that case is not defined; we got black, but QGIS may just as well close with an error. We put the list into a variable and take from it:

```python
saved_categories = saved.renderer().categories()
```

```python
saved_categories[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#fd8d3c'
```

The colour of the third band is orange, as we set it.

**Some features are not drawn.** A renderer by categories does not draw a feature whose value has no category: `categoryIndexForValue` answers -1 for it. That is why the colours script compares the colours with the bands of the bands file before it builds the renderer.

## Your data

The colours script works for any municipality that has a bands layer. On other data we look at three things.

**Where the houses near the lines stand.** Are the dark red and red points gathered in a few places or scattered over the whole municipality? That decides what is needed more: clearing a few line sections or inspecting the whole network.

**How many centres would fall off the buildings.** We count on the buildings of that municipality, as in the first building block, how many centroids do not touch their outline. The more buildings of complex shape and multipart outlines a municipality has, the more of them there are.

**Other bands.** If the bands file does not have five bands, the dictionary `band_colours` must have as many colours. The script stops and says so if it does not. Colours for another number of bands can be taken from the same place, ColorBrewer: the YlOrRd scheme exists from three to nine colours.

## Three questions to think about

1. Why do we show buildings as points, not outlines, on the overview map of the municipality?

:::{dropdown} Answer
At the scale at which the whole municipality is visible, about 1:100,000 to 1:120,000, a house 10 by 10 metres is about a tenth of a millimetre and cannot be seen in any colour. The size of a point is set in millimetres of map, and it can be seen at any scale.
:::

2. Why is `native:pointonsurface` better than `native:centroids` for our points?

:::{dropdown} Answer
The centroid of a building of complex shape or made of several parts may fall outside the building: in a yard, on a street. In Lena there are 75 such buildings, and the farthest point is 55 metres from its house. `pointonsurface` always places the point on the feature itself.
:::

3. Why does the script compare the colours with the bands of the bands file before it builds the renderer?

:::{dropdown} Answer
A renderer by categories does not draw features whose value has no category. If a band without a colour appeared in the bands file, its houses would simply vanish from the map, and that is easy to miss. The input check stops the script with a clear message.
:::

## Three exercises

1. What colour are the points of the third band? Take the colour from the renderer of the points layer `saved`.

:::{dropdown} Answer
```python
saved_categories = saved.renderer().categories()
```

```python
saved_categories[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#fd8d3c'
```

Orange. We put the list of categories into a variable first: from a copy taken in one line, the symbol disappears.
:::

2. The core is brought in and the bands are read into `bands`. Which bands will houses exactly 25 and exactly 100 metres from the line fall into?

:::{dropdown} Answer
```python
core.band_for_distance(25, bands), core.band_for_distance(100, bands)
```

```
(3, 5)
```

The lower limit belongs to the band, the upper one does not: 25 metres is already the third band, 100 metres is already the fifth.
:::

3. How many residential buildings have their nearest line from the OpenStreetMap map? Count it on the points layer `saved`.

:::{dropdown} Answer
```python
len([f for f in saved.getFeatures() if f["line_source"] == "OSM"])
```

```
1939
```

1939 buildings. The points layer inherited all the fields of the bands layer, so everything that can be counted on the buildings can be counted on it.
:::

## Notes and sources

1. LineReach, specification `docs/SPEC.md`: section 5 (result 1), section 7 (the layer with every building stays with the user). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Centroids. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#centroids> ; Point on surface. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#point-on-surface> (accessed 20.12.2026).
3. QGIS Python API 4.4: `QgsMarkerSymbol` <https://qgis.org/pyqgis/4.4/core/QgsMarkerSymbol.html> ; `QgsRendererCategory` <https://qgis.org/pyqgis/4.4/core/QgsRendererCategory.html> ; `QgsCategorizedSymbolRenderer` <https://qgis.org/pyqgis/4.4/core/QgsCategorizedSymbolRenderer.html> ; `QgsColorBrewerColorRamp` <https://qgis.org/pyqgis/4.4/core/QgsColorBrewerColorRamp.html> (accessed 20.12.2026).
4. C. Brewer, M. Harrower, ColorBrewer 2.0: colour schemes for maps, scheme YlOrRd. <https://colorbrewer2.org/> (accessed 20.12.2026).
5. M. Harrower, C. A. Brewer, "ColorBrewer.org: An Online Tool for Selecting Colour Schemes for Maps", The Cartographic Journal, 40 (1), 2003, pp. 27–37. <https://doi.org/10.1179/000870403235002042>
6. The code answers were obtained by us on 20.12.2026 in QGIS 4.4.0 (macOS) on the bands layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026).
