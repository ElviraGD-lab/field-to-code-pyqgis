---
title: "The line completeness map and version 0.1"
---

## Where we left off

The check on the orthophoto showed the main thing: the tool calculates the distance correctly, but the line maps are incomplete. For 47 buildings out of 100 the line on metal towers that can be seen on the photo is missing from at least one of the three maps, BTN, OpenStreetMap or IDEAS. For three the line of all three maps fell in a farther band than on the photo, but only 1.4 to 7.7 m farther: most probably it is the same line. The result of the check is recorded in the registration log of the study, `docs/OSF-LOG.md`: we keep it for the registered LineReach study, it lives in the LineReach repository [6], and anyone who repeats the work on their own data without a registered study does not need to keep one. The result also calls for an addition to the specification: the user can supply their own line data, for example from a network operator. We write it down today, when we close the version.

Today we make the last result of version 0.1, the **line completeness map**. It will show, across the whole territory of the municipality, where the three maps agree and where a line is on only one of them.

Files and layers of the lesson. There are four new names:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layers `lines_btn`, `lines_osm`, `lines_ideas` | **three lines layers** | the BTN, OpenStreetMap and IDEAS lines in the 1 km zone around Lena |
| layer `boundary` | **boundary layer** | the boundary of the municipality |
| `scripts/06_08_line_completeness.py` | **completeness script** | new: cuts the lines into pieces and counts on how many maps each piece is |
| layer `line_completeness` in `output/completeness.gpkg` | **completeness layer** | new: 10 m pieces of line with the number of maps they are on |
| the map of the completeness layer | **line completeness map** | new: result 5 of the tool, in three colours |
| `linereach/docs/SPEC.md` | **specification** | what the tool does; today we add the user's own line data to it |
| `linereach/CHANGELOG.md` | **changelog** | new: the entries for the versions of the tool, each with its date and what the version can do |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. Version 0.1 answers the first half. According to the specification it includes three results: buildings with distance and band (result 1 without travel time), the table by parish (result 3) and the line completeness map (result 5). The first two are ready. Today the third, and after it version 0.1 is finished [4].

The completeness map is needed by everyone who will use the tool. It shows where its distances can be trusted more and where less. Where all three maps agree, the line almost certainly stands where it is drawn. Where a line is on only one map, either the other two missed it or it is no longer there. The open data cannot tell these apart; only the network operator's data or a check on the ground can answer.

## Preparation

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). We take the three lines layers into a dictionary by short names and look at how many lines and kilometres each has:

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

BTN has 57 lines, OpenStreetMap 132, IDEAS 381. The number of lines differs between the maps, because each map cuts a line into parts in its own way, but the length is close: from 222 to 253 km. These are the lines in the 1 km zone around the municipality. We build the completeness map inside the municipality itself, so we also take the geometry of its boundary. The boundary layer has one feature; `next(…getFeatures())` takes the first:

```python
boundary = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

## What we want to know

On how many of the three maps each stretch of line is, and how many kilometres of line are on only one map.

The picture of the lesson:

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

The diagram reads from top to bottom. We take the three lines layers and cut each line into 10 m pieces. For each piece we find its middle point. For this point we ask the two other maps: do you have a line closer than 10 m? The number of maps the piece is on is the map itself plus those that answered "yes": 3, 2 or 1. We count only the pieces whose middle is inside the municipality. At the bottom is the completeness layer in the file `output/completeness.gpkg`, coloured in three colours: grey, the piece is on all three maps; orange, on two; red, on only one.

Step by step:

1. **Pieces of 10 m.** How to cut a line and find the middle of a piece.
2. **On how many maps.** The middle point and the two other maps.
3. **Kilometres and the map.** How many kilometres of each map are only on it, and the colouring.

The new skill of the lesson is cutting lines into equal pieces and judging each piece by its middle. The code belongs to the QGIS layer.

The check of the lesson: the kilometres of BTN inside the municipality, gathered from the pieces, match the length of BTN clipped to the boundary another way.

## Data for this lesson

There are no new data. The BTN lines (IGN, release of 26.06.2026; "Obra derivada de BTN 2026 CC-BY 4.0 ign.es"), OpenStreetMap (data up to 13.12.2026; © OpenStreetMap contributors, ODbL) and IDEAS 1:5000 (flight of 2003; "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0"); the municipal boundary from IDEAS and IGN. All in EPSG:25830.

## Building block 1. Pieces of 10 m

To compare the maps along the whole length of the lines, we cut each line into equal short pieces and judge each piece separately. The Processing algorithm `native:splitlinesbylength` cuts each line into pieces no longer than a given length [1]. The last piece of each line is shorter: what is left. We try it on BTN:

```python
pieces = processing.run("native:splitlinesbylength", {"INPUT": maps["btn"], "LENGTH": 10, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces.featureCount()
```

```
22212
```

22,212 pieces. We check the lengths: the longest, the shortest and the sum in kilometres:

```python
lengths = [f.geometry().length() for f in pieces.getFeatures()]
```

```python
round(max(lengths), 3), round(min(lengths), 3), round(sum(lengths) / 1000, 1)
```

```
(10.0, 0.148, 221.8)
```

The longest piece is exactly 10 m, the shortest 15 cm: the tail of some line. In total the same 221.8 km as the whole BTN lines: the cutting lost nothing and added nothing.

We judge each piece by its **middle**. The method `interpolate(distance)` returns the point on a line at a given distance from its start [2]. Half the length is the middle:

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

We got a point, and it lies on the piece itself: the distance to it is zero. We do not print the coordinates: they are not needed for the check.

**In short:** `native:splitlinesbylength` cuts the lines into 10 m pieces; `interpolate(length / 2)` gives the middle of a piece.

## Building block 2. On how many maps

For the middle of a piece we ask the two other maps whether they have a line closer than 10 m. Why 10 m: when we compared BTN and OpenStreetMap, we measured agreement with tolerances of 5 and 10 m. At 10 m an OpenStreetMap line was found nearby for 86.9% of the length of BTN [3]. Closer than 10 m means the same line, drawn by two maps a little differently.

The distance to the nearest line of each map is calculated, as always, through a spatial index with geometries:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
```

The function `nearest_distance` is the distance from a point to the nearest line of one map. One console entry of three lines; after the last one we press **Enter** once more, on the empty line:

```python
def nearest_distance(name, geometry):
    ids = index[name].nearestNeighbor(geometry, 1)
    return min(index[name].geometry(line_id).distance(geometry) for line_id in ids)
```

The function `on_maps(name, point)` gives on how many maps the piece of the map `name` with the middle `point` is. One is the map `name` itself. To it we add each other map that has a line closer than 10 m. `other != name` skips the map itself. One console entry of two lines; after the last one we press **Enter** once more, on the empty line:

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

The first piece of BTN is on two maps: on BTN itself and on one more.

Now all the pieces of BTN. We count only the pieces whose middle is inside the municipality: `boundary.contains(mid)`. At the edge of the zone the lines of the other maps are cut off, and a piece there could lose its match only because of the cut. The dictionary `kilometres`: the key is the number of maps, the value is kilometres. First we create the empty dictionary, then comes the loop, one console entry of six lines; after its last line we press **Enter** once more, on the empty line:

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

Of the BTN lines inside Lena, 150.8 km are on all three maps, 41.2 km on two, 10.5 km only on BTN.

**We check it a second way.** We add up the kilometres and compare them with the length of BTN clipped to the boundary by the algorithm `native:clip`:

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

202.4 km against 202.5 km. The difference of 100 m is the edges: where a line crosses the boundary, we take a piece or leave it out whole, by its middle, while clipping cuts exactly at the boundary. Each crossing gives up to 5 m of difference one way or the other.

**In short:** for the middle of a piece we ask the two other maps whether they have a line closer than 10 m; `on_maps` gives 3, 2 or 1.

## Building block 3. Kilometres and the map

The share of the kilometres of BTN that are only on BTN:

```python
round(100 * kilometres[1] / sum(kilometres.values()), 1)
```

```
5.2
```

5.2%. For OpenStreetMap and IDEAS the script will count it: the same for each map, and all the pieces into one layer.

How the script assembles the layer. To each layer of pieces the field calculator adds two empty fields: `source`, the name of the map, as text, and `on_maps`, the number of maps, a whole number (field type 1). Then the fields are filled with values from the calculation, as we did with the distances: `changeAttributeValues`. The pieces outside the municipality are left with an empty `on_maps`. The three layers are merged into one by the algorithm `native:mergevectorlayers` [1]. The pieces with an empty `on_maps` are thrown out, and the extra fields removed.

The renderer is by categories of the field `on_maps`, like the colours of the bands: `QgsRendererCategory(value, symbol, label)` for each of the three values and `QgsCategorizedSymbolRenderer` for the layer. The colours: grey `#969696`, on all three maps; orange `#fd8d3c`, on two; red `#d7301f`, only on one. Grey is chosen on purpose: where the maps agree there is nothing to look at, and red stands out at once.

**In short:** the script does the same for the three maps, merges the pieces into the completeness layer and colours it by the number of maps.

## Into the script file

What is new in the script compared with the console:

- **Input check:** the three lines layers are in the project and in EPSG:25830; the file `completeness.gpkg` does not exist yet.
- **Result check:** the kilometres in the layer equal the kilometres added up during the calculation; the field `on_maps` holds only 1, 2 and 3.
- **The result is printed** for each map: kilometres on three maps, on two and only on it, and the share of the last.
- **The layer is saved** to `output/completeness.gpkg`, coloured and added to the project.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` under the name `06_08_line_completeness.py`. This is the **completeness script**. Saving the file, with **Cmd+S** on macOS (**Ctrl+S** on Windows and Linux), has to happen before running it: what runs is what is written in the file.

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

Lines that were not in the console:

| Line | What it does |
|---|---|
| `for field_name, field_type, length in [("source", 2, 20), ("on_maps", 1, 1)]` | two empty fields in one loop: name, type (2 is text, 1 a whole number), length |
| `if not boundary.contains(middle):` with `continue` under it | the middle of the piece is outside the municipality: `continue` goes straight on to the next piece, and the rest of the loop is not run for this one |
| `changes[piece.id()] = {source_index: …, count_index: …}` | what to write into the two fields of this piece |
| `pieces.dataProvider().changeAttributeValues(changes)` | write all the values at once |
| `native:mergevectorlayers` | merge the three layers of pieces into one |
| `'"on_maps" IS NOT NULL'` | keep only the pieces inside the municipality: the others have an empty field |
| `QgsLineSymbol.createSimple({"color": …, "width": "0.8"})` | a line symbol: colour and width in millimetres |

## Running it

We save the script and press **Run Script**. The calculation takes about a minute: there are more than 60 thousand pieces.

```
line_completeness: 63605 pieces, 634.0 km inside the municipality
  BTN            on 3 maps  150.8 km, on 2   41.2 km, only here   10.5 km (5.2 %)
  OpenStreetMap  on 3 maps  151.5 km, on 2   35.7 km, only here   18.0 km (8.8 %)
  IDEAS          on 3 maps  150.7 km, on 2   28.6 km, only here   47.1 km (20.8 %)
saved: completeness.gpkg, layer line_completeness; added to the project
```

The BTN line matches what we got in the console: 150.8, 41.2 and 10.5 km. We run it again, on purpose:

```
Traceback (most recent call last):
  ...
ValueError: completeness.gpkg exists: move it to archive/ before making it again
```

That is how it is meant to be: the script does not overwrite a finished result. We save the project (**Project → Save**).

## Checking the result a second way

The kilometres of BTN gathered from the pieces we have already compared with the clip to the boundary: 202.4 and 202.5 km. We look at the saved layer:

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

63,605 pieces, each with two fields and the service number, a renderer by categories, all three maps present.

We switch off all the layers except `line_completeness` and `boundary` and look at the map.

```{figure} ../images/ch06-08-line-completeness.png
:alt: The line completeness map of Lena: the municipal boundary and the pieces of line of the three maps, grey where the line is on all three maps, orange where it is on two, red where it is on only one; the legend of the layer in the Layers panel. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
:width: 80%

The line completeness map of Lena: the municipal boundary and the pieces of line of the three maps, grey where the line is on all three maps, orange where it is on two, red where it is on only one; the legend of the layer in the Layers panel. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003).
```

## What the map shows

Most of the lines are grey: about 150 km of each map are on all three. These are the main lines, and on them the maps agree.

Each map has its own red: BTN 10.5 km (5.2% of its length in the municipality), OpenStreetMap 18.0 km (8.8%), IDEAS 47.1 km (20.8%). A red piece is a line that is not on the two other maps. Why it is missing cannot be said from these data: the two other maps may not have drawn it, or this map may have drawn something extra. IDEAS comes from a 2003 survey: some lines may have been removed or moved since then, and new ones may not have made it onto this map.

And the main limitation: **this map does not have the lines that are on none of the three maps.** Whether there are such lines in Lena we do not know: the check on the orthophoto did not find them for certain (for three buildings the line of all three maps lies only 1.4 to 7.7 m farther than on the photo), but it looked at only 100 buildings. The completeness map shows where the open maps disagree. Where they are all silent, it shows nothing. That is seen only in the network operator's data or in a check on the ground. That is why the tool takes a lines layer from the user.

## Version 0.1

All three results of version 0.1 are ready:

| Result | What | Where |
|---|---|---|
| 1 (without travel time) | residential buildings with the distance to the nearest line, the band and the number of dwellings | `output/buildings.gpkg` |
| 3 | the table by parish with a threshold of 5 buildings | `output/table_by_parish.csv` |
| 5 | the line completeness map | `output/completeness.gpkg` |

And the distance check is done: the rule was written down in advance, and the result is recorded in the registration log, together with the conclusion about the data. What is left is to write the version down in the tool folder `linereach`: the conclusion of the check in the specification, and the version itself in the changelog.

**The specification.** The check showed that the open line maps are incomplete, so the tool has to accept the network operator's own data as well. We open the tool folder in VS Code (**File → Open Folder…** → `linereach`), the file `docs/SPEC.md`. There are two edits.

**The first: the table of inputs.** Section `## 3. Inputs`, the row of the table that begins with `| Power lines`. Its second column changes; the first and the third stay.

Before:

```markdown
| Power lines | one or more line layers, with an optional voltage field | OpenStreetMap and BTN (IGN) |
```

After:

```markdown
| Power lines | one or more line layers, with an optional voltage field; the open maps are incomplete (distance check of <date>, `CHECKS.md`), so the user can give the network operator's own line data instead of them or with them | OpenStreetMap and BTN (IGN) |
```

Instead of `<date>` we write the day the distance check was made; ours is `23 December 2026`.

**The second: the version line.** The version line under the title of the file: the number goes up by one and the date is today's; ours goes from `Version 0.2` to `Version 0.3`. We save the file: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux.

**The changelog.** A version is an entry in the file `CHANGELOG.md` with the date and its contents: what the tool can do and what is known about it. The tool folder does not have this file yet. We create it: in VS Code, right-click on the empty space below the list of files on the left → **New File…** → `CHANGELOG.md`. The file has to end up in the tool folder itself, next to `README.md`, not inside `docs`. We type the heading and the entry for version 0.1:

```markdown
# Changelog

## 0.1, <date>

The first version. It is not a release: the first release, with a DOI, is planned for 1.0. For one municipality (Lena, the exploratory municipality of the study) it gives the distance from every residential building to the nearest line of BTN and OpenStreetMap, the distance band, the table by sub-area with small cells hidden, and the completeness map of the line data: outputs 1 (without travel time), 3 and 5 of the specification. The code is the scripts of chapters 5 and 6 of the book `field-to-code-pyqgis`, published with its lessons. The distance check reproduced the calculation and failed by the preregistered threshold because the open line maps are incomplete (`docs/OSF-LOG.md`, <date>).
```

Instead of `<date>` we write the date: in the heading, the day the version was finished; in the brackets at the end, the day of the entry in the registration log of the study. Both of ours are `23 December 2026`. Without a registered study, the last sentence ends with the word `incomplete` and a full stop, without the brackets. We save the file: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux.

We add the new file to the tool description. In `README.md`, in the table of files, after its last row, we add the row:

```
| `CHANGELOG.md` | what changed and when |
```

In the same file we bring the section `## Status` up to date. It still says that the code is being written, and the tool already has its first version. We replace the only paragraph of the section as a whole; the heading of the section stays.

Before:

```markdown
The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

After:

```markdown
Version 0.1 is complete (<date>, `CHANGELOG.md`): for one municipality, the distance from every residential building to the nearest power line of two maps, the distance band, the table by sub-area and the completeness map of the line data. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Instead of `<date>` we write the same date as in the heading of the changelog entry.

We save and record everything in the history: the git working cycle in the VS Code terminal (**View → Terminal**). First `git status` and `git diff`, then:

```
git add CHANGELOG.md README.md docs/SPEC.md
git commit -m "Version 0.1: changelog"
git push
```

Version 0.1 is recorded. A release on GitHub with a number and a DOI will come with version 1.0.

## Did you know

How often are the line maps updated? BTN has releases from the CNIG download centre; ours is from 26 June 2026. OpenStreetMap is edited all the time: our file is the state on 13 December 2026. And the IDEAS lines were taken from the 2003 aerial survey for a 1:5000 map; the service gives no update date, and the attribution names only the year of the survey [3]. So each map has its own "epoch": a line built after the survey will not be shown by an old map unless it has been updated, and a removed line may stay on an old map. The red colour on the completeness map often speaks not of a draughtsman's error but of a difference in time.

## Programmer's secrets

**Judge by the middle.** To decide something about a piece of line, it is convenient to take one point, the middle. A decision by the middle is fair: the piece is short, 10 m, and its middle is closest to all its points at once.

**Trim the edges not along the line but by the middle.** Where a line crosses the boundary, we do not cut the piece; we take it whole or leave it out according to where its middle is. This way each piece stays a 10 m piece, and the count is not confused by offcuts.

**Do not overwrite a finished result.** The script stops if the file already exists. To make the map again, we move the old file to `archive/` instead of deleting it.

## New terms

| Term | What it means |
|---|---|
| `native:splitlinesbylength` | a Processing algorithm: cut lines into pieces no longer than a given length |
| `interpolate(distance)` | the point on a line at a given distance from its start; half the length gives the middle |
| `native:mergevectorlayers` | a Processing algorithm: merge several layers into one |
| completeness layer | `line_completeness`: 10 m pieces of line with the number of maps they are on |
| line completeness map | the completeness layer in three colours, result 5 of the tool |
| completeness script | `scripts/06_08_line_completeness.py` |
| `continue` | in a loop: go straight on to the next pass without running the rest of this one |
| changelog, `CHANGELOG.md` | a file in the tool folder: one entry per version, with the date and what the tool can do |
| `read_text(encoding="utf-8")`, `splitlines()` | the whole text of a file as one string; the same text cut into the lines of the file |

## If something goes wrong

**`ValueError: completeness.gpkg exists: move it to archive/ before making it again`**: the map has already been made. If it needs to be made again, we move `output/completeness.gpkg` to `archive/` and run the script again.

**`StopIteration`** on the line with `boundary`: the boundary layer has no features. The boundary layer has to be made again with the zones script.

**The script runs for a very long time**: there are many lines, or they are very long. The number of pieces is the length in metres divided by 10. For 700 km that is 70 thousand pieces and about a minute. For a whole region, 25 m pieces can be taken: the number of pieces falls by a factor of two and a half.

## Your data

**How many line maps you have.** With two maps, `on_maps` is 1 or 2, and the check "only 1, 2 and 3" in the script stops it: replace it with a check based on the number of your maps.

**The tolerance.** 10 m suits maps that agree as closely as ours do. First look at the tolerance within which your maps agree, and take that.

**Red at the edge.** If your boundary runs along a river or a ridge that lines follow, check the red pieces at the edge: their matches may lie just beyond the boundary.

## Three questions to think about

1. Why do we judge a piece by its middle and not by all its points?

:::{dropdown} Answer
The piece is short, 10 m, and the middle represents it as a whole: no point of the piece is more than 5 m from it. One point instead of many makes the calculation simple and fast, and with a tolerance of 10 m the error from this simplification is small.
:::

2. A red piece is on only one map. Does that mean this map is wrong?

:::{dropdown} Answer
Not necessarily. Either the two other maps missed this line, or this map drew something extra, for example an old line that has since been removed. The open data cannot tell these apart; the network operator's data or a check on the ground can.
:::

3. What can the completeness map not show?

:::{dropdown} Answer
Lines that are on none of the three maps. Where all the maps are silent, it shows nothing. Such lines can be seen only on a photo, on the ground or in the network operator's data.
:::

## Three exercises

1. What share of the length of OpenStreetMap inside the municipality is only on OpenStreetMap? Use the completeness layer; give it as a percentage.

:::{dropdown} Answer
```python
round(100 * sum(f.geometry().length() for f in layer.getFeatures() if f["source"] == "OpenStreetMap" and f["on_maps"] == 1) / sum(f.geometry().length() for f in layer.getFeatures() if f["source"] == "OpenStreetMap"), 1)
```

```
8.8
```

8.8%, as in the output of the script.
:::

2. Read the second line of the check result table of the distance check: the main comparison. A hint: a `Path` has the method `read_text(encoding="utf-8")`, which gives the whole text of the file as one string, and a string has the method `splitlines()`, which cuts it into the lines of the file and returns them as a list.

:::{dropdown} Answer
```python
(Path(project.homePath()) / "output" / "check_distances.csv").read_text(encoding="utf-8").splitlines()[1]
```

```
'main: BTN,70,100,0.604,0.781'
```

The method `read_text` read the whole file, `splitlines` cut it into lines, and `[1]` took the second one: the first, number 0, is the header of the table. The line holds 70 confirmed out of 100 and the Wilson interval from 0.604 to 0.781.
:::

3. How many residential buildings are in the first band, closer than 10 m to a line? Use the bands layer.

:::{dropdown} Answer
```python
sum(1 for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["band"] == 1)
```

```
53
```

53 buildings.
:::

## Notes and sources

1. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Split lines by maximum length; Vector general: Merge vector layers. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html>
2. QGIS Python API 4.4: `QgsGeometry.interpolate`. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
3. LineReach, assumptions `docs/ASSUMPTIONS.md`, A3: agreement of the BTN and OpenStreetMap lines in Lena (83.0% and 86.9% of the BTN length within 5 and 10 m of OpenStreetMap); data register `docs/DATA.md`, D3b: the IDEAS layer has no update date, the attribution names the survey year. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. LineReach, specification `docs/SPEC.md`, version 0.8 (sections 3 and 5), the version plan `docs/ROADMAP.md` and the changelog `CHANGELOG.md` (the entry for version 0.1), for comparison. <https://github.com/ElviraGD-lab/linereach>
5. The code answers were obtained by us on 23.12.2026 in QGIS 4.4.0 (macOS) on the BTN lines (release of 26.06.2026), OpenStreetMap (data up to 13.12.2026), IDEAS 1:5000 (flight of 2003) and the municipal boundary of Lena.
6. LineReach study, registration log `docs/OSF-LOG.md` in the LineReach repository: the entries of 23 December 2026 on the result of the distance check. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
