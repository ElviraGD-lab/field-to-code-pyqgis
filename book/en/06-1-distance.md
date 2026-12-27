---
title: "Distance from the wall of a building to the line"
---

## Where we left off

We already have all the parts that make up the tool's answer. The residential buildings layer of Lena: 4,183 buildings with their number of dwellings. The BTN lines layer: 57 lines, each with its voltage class code in the field `tensi_0710`. The OSM lines layer: 132 lines, with the voltage as text in the field `voltage`. The parishes layer with its totals. All layers are in EPSG:25830, in metres.

The main number is missing: how far each building is from the line. The rules by which we measure it were written in the specification long ago:

- from the wall of the building, that is, from the building outline, not from its centre;
- to the line on the map, that is, to the line's axis, not to the outermost conductor (assumption A2);
- if there are two maps, we take the nearest line from either of them and record which map it comes from and which voltage class it has.

Today we calculate this distance for every residential building.

Files and layers of the lesson. Two names are new, and this is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `residential_buildings` | **residential buildings layer** | the residential buildings of Lena with their number of dwellings |
| layers `lines_btn`, `lines_osm` | **BTN lines layer**, **OSM lines layer** | the lines of the two maps in the 1 km zone, from the lines file `output/lines.gpkg` |
| `scripts/linereach_core.py` | **core** | our rules in plain Python; today we need `parse_voltage` and `voltage_class` from it |
| `scripts/06_01_distance.py` | **distance script** | new script: calculates the distance from every residential building to the nearest line and saves it |
| layer `buildings_distance` | **distances layer** | new layer in the buildings file `output/buildings.gpkg`: the residential buildings with the distance, the map and the class of the nearest line |

## Preparation: three layers

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [5]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need `residential_buildings`, `lines_btn` and `lines_osm`. If one is missing, we open the script that makes it in the editor, press **Run Script** and save the project. For `residential_buildings` it is the buildings script `scripts/05_08_buildings.py`, for `lines_btn` the BTN lines script `scripts/05_01_lines_btn.py`, for `lines_osm` the OSM lines script `scripts/05_02_lines_osm.py`.

We take the three layers by name:

```python
buildings = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

And ask each for its number of features and its coordinate reference system:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [buildings, lines_btn, lines_osm]]
```

```
[('residential_buildings', 4183, 'EPSG:25830'), ('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

All three are in EPSG:25830: the distances will come out in metres.

## What we want to know

For every residential building: the distance from its wall to the nearest line, which map that line comes from and which voltage class it has.

The picture of the lesson:

```
one building
   |
   |-- nearest BTN line (spatial index)  -> distance_btn, class from tensi_0710
   |-- nearest OSM line (spatial index)  -> distance_osm, class from voltage
   |
   v
the smaller distance wins  ->  distance_m, line_source, voltage_class  ->  three new fields
```

Step by step:

1. **One building, one line.** What "distance from the wall" means for a building outline and a line.
2. **The nearest line.** A spatial index finds it, one index per map.
3. **The class of the line.** BTN records it; for OpenStreetMap it has to be derived from the voltage text.
4. **All buildings.** The same calculation in a loop, the answers into a dictionary.
5. **The answers into the layer's fields.** Three new fields and writing into them.

The new skill of the lesson is the distance from every feature of one layer to the nearest feature of another layer, with the fields of that nearest feature. The code belongs to the QGIS layer. From the core we take the ready-made voltage class rules.

The check of the lesson: another QGIS tool, `native:joinbynearest`, calculates the same distances its own way, and they agree with ours.

## Data for this lesson

There are no new data: we work with the residential buildings layer (cadastre, release of 21.08.2026), the BTN lines layer (release of 26.06.2026) and the OSM lines layer (data up to 13.12.2026), all in EPSG:25830. Attributions:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
```

## Building block 1. Distance from the wall

We take the first residential building of the layer:

```python
first = next(buildings.getFeatures())
```

```python
first["numberOfDwellings"], QgsWkbTypes.displayString(first.geometry().wkbType())
```

```
(2, 'MultiPolygon')
```

A building with two dwellings; the outline is a multipart polygon. How do we measure the distance from a polygon to a line at all?

The geometry method `distance` answers with the smallest distance between two geometries: of all the pairs "a point of one, a point of the other" it takes the closest [2]. For a building outline, the point nearest to the line always lies on its boundary, that is, on the wall. So `distance` from the outline is exactly the distance from the wall. And if the line on the map runs straight across the outline, the two geometries share a point, and the distance is zero.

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

To compare the distance from the wall and from the centre on a real house, we need the line nearest to it. We find it with a spatial index. This is a catalogue of boxes, the bounding boxes around the lines: with it the nearest line is found without going through all the lines one after another. With the flag `FlagStoreFeatureGeometries` the index also stores the lines themselves, so it measures the distance to the real line, not to its box. We build the index separately for each map.

We put the flag into a variable so as not to repeat the long name:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

The index of the BTN lines:

```python
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=flags)
```

The index of the OSM lines:

```python
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=flags)
```

`QgsSpatialIndex` is Qgs (QGIS) + Spatial Index; `lines_btn.getFeatures()` hands it all the lines of the layer.

The BTN line nearest to the first building. The method `nearestNeighbor` ("nearest neighbour") takes a geometry and how many neighbours are needed, and answers with a list of line numbers:

```python
index_btn.nearestNeighbor(first.geometry(), 1)
```

```
[57]
```

Line number 57. The distance from the building to it. `index_btn.geometry(57)` gets the geometry of this line from the index:

```python
index_btn.geometry(57).distance(first.geometry())
```

```
62.8530476112149
```

62.9 metres. Now the nearest OpenStreetMap line:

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

15.7 metres. And what if we measured from the centre of the building? `centroid()` gives the centre of the outline, a point:

```python
first.geometry().centroid().distance(index_osm.geometry(118))
```

```
21.97098703088268
```

22.0 metres from the centre against 15.7 from the wall. Even for a small house the difference is more than six metres, and for a long building it can be several times larger. That is why we measure from the wall.

What lines are these? We ask the BTN line for its class code, and the OpenStreetMap line for the kind of line and the voltage text. `getFeature(number)` takes a feature of the layer by its number:

```python
lines_btn.getFeature(57)["tensi_0710"], lines_osm.getFeature(118)["power"], lines_osm.getFeature(118)["voltage"]
```

```
('04', 'minor_line', '13200')
```

According to BTN, the line nearest to the house is 400 kV, 63 metres away. According to OpenStreetMap, it is a small 13.2 kV distribution line (`minor_line`), 16 metres away. This small line near the house is not on the BTN map. That is why the tool takes the nearest line from both maps at once: neither map sees every line.

**In short:** `distance` from a building outline is the distance from the wall, 0 if the line crosses the outline; `nearestNeighbor` finds the nearest line, with one index per map.

## Building block 2. The nearest line in one function

For every building and every map the same thing repeats: ask the index, take the geometry, measure. We put this into a function. Sometimes the index answers not with one number but with several: this happens when two lines are at the same distance from the building. So we measure to each and take the smallest. The function is one cell of three lines; after the last line we press **Enter** once more, on an empty line.

```python
def nearest_line(index, geometry):
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])
```

| Line | What it does |
|---|---|
| `def nearest_line(index, geometry):` | the function receives the index and the building geometry |
| `ids = index.nearestNeighbor(geometry, 1)` | the numbers of the nearest lines, usually one |
| `[(... .distance(geometry), line_id) for line_id in ids]` | a list of "distance, line number" pairs |
| `min([...])` | the smallest pair; `min` compares pairs by their first element, the distance |
| `return` | the function answers with a pair: the distance and the line number |

We try it on the first building, for both maps at once:

```python
nearest_line(index_btn, first.geometry()), nearest_line(index_osm, first.geometry())
```

```
((62.8530476112149, 57), (15.697937471936324, 118))
```

The same numbers we got step by step.

**In short:** `nearest_line` answers with the "distance, line number" pair for the nearest line of the index.

## Building block 3. The voltage class of an OpenStreetMap line

For a BTN line we take the class straight from the field `tensi_0710`. For an OpenStreetMap line the field `voltage` holds text in volts, for example `"13200"` or `"30000;12000"`, or there may be nothing at all. The core knows how to turn the text into a BTN class code: `parse_voltage` gives kilovolts (the highest of the circuit voltages), `voltage_class` gives the class code, or `None` if BTN has no class for that voltage.

We bring in the core. We show the console the `scripts` folder and import the module:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

Now the function `class_of_tag`: for any voltage text it answers with the class code or with words saying why there is no class. It is the same function we wrote when we compared the maps by voltage class. The console remembers a function only until QGIS is closed, so in a new session we type it in again, as one cell:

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

| Line | What it does |
|---|---|
| `if not voltage_tag: return "no tag"` | there is no tag (`None` or empty text) |
| `try: ... except ValueError: return "unreadable"` | the tag is not a number, `parse_voltage` stops with `ValueError`; we answer "unreadable" and move on |
| `if code is None: return "other"` | the voltage was read, but BTN has no such class |
| `return code` | the class code: `"01"`, `"02"`, `"03"` or `"04"` |

We try it on two cases:

```python
class_of_tag("20000"), class_of_tag(None)
```

```
('01', 'no tag')
```

20 kV is class `01`, below 100 kV. An empty tag gives `no tag`.

**In short:** the class of a BTN line comes from the field `tensi_0710`; the class of an OpenStreetMap line from `class_of_tag` applied to the `voltage` text.

## Building block 4. All buildings

Now the loop over all buildings. We put the answers into a dictionary. As the key we take the building's cadastral reference, `localId`, not the feature number in the layer. The same building can have different feature numbers in different layers: when a Processing tool makes a new layer, it numbers the features afresh. A building's cadastral reference is the same everywhere.

An empty dictionary:

```python
results = {}
```

The loop, one cell:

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

| Line | What it does |
|---|---|
| `distance_btn, id_btn = nearest_line(...)` | the function answers with a pair, and the pair is unpacked into two names at once |
| `if distance_btn <= distance_osm:` | the BTN line is nearer or at the same distance |
| `results[...] = (distance_btn, "BTN", ...)` | we record the distance, the map and the class from `tensi_0710` |
| `else: ... (distance_osm, "OSM", class_of_tag(...))` | the OpenStreetMap line is nearer: the class comes from the voltage text |

Why `<=` and not `<`? If both maps give the same distance, we have to decide which map to record. We record BTN: it has a description with a stated accuracy. The rule is written in the code explicitly; it does not happen by accident.

How many buildings have been calculated:

```python
len(results)
```

```
4183
```

The answer for the first building:

```python
results[first["localId"]]
```

```
(15.697937471936324, 'OSM', '01')
```

15.7 metres, an OpenStreetMap line, class `01`. And how many buildings does the mapped line run straight across, with distance zero?

```python
len([r for r in results.values() if r[0] == 0])
```

```
11
```

11 buildings. `r[0]` is the first element of the triple, the distance. Does this mean conductors hang over these houses? Not necessarily. The line on the map lies a few metres from the real one (assumption A3 [1]), and zero can mean either a conductor over the roof or an inaccuracy of the map. These are places to check on the orthophoto, not a conclusion.

**In short:** the loop gives every building a "distance, map, class" triple; the key is the cadastral reference; for 11 buildings the mapped line crosses the outline.

## Building block 5. The answers into the layer's fields

The dictionary lives only in the console. We need a layer where every building has its own fields with the answers. We do this in two steps: first empty fields, then writing into them.

**An empty field.** A new field from an expression is made by the tool `native:fieldcalculator`. The expression here is `NULL`, "empty": the field appears, but has no values yet. We show it with one field, the distance:

```python
with_distance = processing.run("native:fieldcalculator", {"INPUT": buildings, "FIELD_NAME": "distance_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 10, "FIELD_PRECISION": 2, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parameter | What it means |
|---|---|
| `"FIELD_NAME": "distance_m"` | the field name: distance in metres |
| `"FIELD_TYPE": 0` | the field type as a number: `0`, decimal number (`2` would be text) |
| `"FIELD_LENGTH": 10`, `"FIELD_PRECISION": 2` | up to 10 digits in all, 2 after the decimal point: centimetres |
| `"FORMULA": "NULL"` | the value from the expression: empty |

```python
with_distance.fields().names()
```

```
['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m']
```

The field is in place, the last one.

**The field number.** We will write values not by field name but by its number among the layer's fields. `fields().indexOf(name)` gives the number:

```python
position = with_distance.fields().indexOf("distance_m")
```

```python
position
```

```
4
```

Fields are counted from zero: `fid` is 0, `localId` 1, … `distance_m` 4.

**Writing.** A layer's data are kept by its provider, the one that reads and writes the data. For our layer in memory it is the memory provider. `dataProvider()` gets the layer's provider, and its method `changeAttributeValues` writes new values. It takes a dictionary of dictionaries: feature number → {field number: value}. We build it for all buildings in one line:

```python
changes = {feature.id(): {position: results[feature["localId"]][0]} for feature in with_distance.getFeatures()}
```

| Part | What it is |
|---|---|
| `{key: value for feature in ...}` | a dictionary built in a loop, like a list in square brackets, only in curly ones |
| `feature.id()` | the feature number in this layer |
| `{position: ...}` | the inner dictionary: into field number 4, write … |
| `results[feature["localId"]][0]` | … the distance of this building: the first element of the triple from `results` |

```python
len(changes)
```

```
4183
```

We write everything in one call:

```python
with_distance.dataProvider().changeAttributeValues(changes)
```

```
True
```

`True`: the write went through. We check the first building:

```python
next(with_distance.getFeatures())["distance_m"]
```

```
15.7
```

It was 15.6979…, now it is 15.7. The field holds two digits after the decimal point, and when written the value was rounded to the centimetre: 15.70. Centimetres here are the precision of the record, not the accuracy of the data: the line on the BTN map is itself off by metres.

In the script there are three fields: the distance, the map (`line_source`, text) and the class (`voltage_class`, text), and the write goes into all three fields at once.

**In short:** `native:fieldcalculator` with `NULL` makes an empty field; `fields().indexOf` gives its number; `dataProvider().changeAttributeValues` writes the values of all features in one call.

## Into the script file

We put everything together in the distance script. What is new compared with the console:

- **The functions `class_of_tag` and `nearest_line` with type hints** and a docstring.
- **Three fields in a loop:** the list `new_fields` holds the name, type, length and precision of each field; `native:fieldcalculator` runs three times, each time on the result of the previous run.
- **Writing into the three fields in one call** to `changeAttributeValues`.
- **Checks of the result:** every building has a distance, and there are as many answers as buildings.
- **Totals in the printout:** how many buildings got a BTN line and how many an OSM one, how many buildings a line crosses, and how many buildings and dwellings are near the lines of each class.
- **The distances layer goes into the buildings file** next to the residential buildings layer: `"OVERWRITE": False` adds the layer without touching the others.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` of the workspace under the name `06_01_distance.py`. This is the **distance script**, and that is what we will call it until the end of the book.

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

What is new in the script, line by line:

| Line | What it does |
|---|---|
| `def nearest_line(index: QgsSpatialIndex, geometry) -> tuple[float, int]:` | a type hint: the function answers with a "decimal number, whole number" pair |
| `new_fields = [("distance_m", 0, 10, 2), ...]` | the list of fields: name, type, length, precision |
| `for name, field_type, length, precision in new_fields:` | each group of four is unpacked into four names at once |
| `layer = processing.run(... "INPUT": layer ...)` | each run takes the result of the previous one: three runs, three fields |
| `[... .indexOf(name) for name, _, _, _ in new_fields]` | the numbers of the three fields; `_` is a name for a value we do not need |
| `distance_m, source, voltage = results[...]` | the triple is unpacked into three names |
| `changes[feature.id()] = {positions[0]: ..., positions[1]: ..., positions[2]: ...}` | every building gets three values in three fields |
| `row = by_class.setdefault(feature["voltage_class"], [0, 0])` | the totals row of the class; if it does not exist yet, the dictionary creates it with the value `[0, 0]` |
| `row[0] += 1`, `row[1] += ...` | add the building and its dwellings: `+=` means "add to what is there" |

## Running it

We save the distance script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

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

We save the project (**Project → Save**). On the second run the last line will be `the project already has the layer buildings_distance: nothing to add`.

How to read these numbers. These are exploratory numbers for Lena: under the plan of the LineReach study they do not count as evidence [6]. For 2,244 buildings the nearest line comes from the BTN map, for 1,939 from the OpenStreetMap map: both maps are needed. For most houses the nearest line is a distribution line, class `01`, below 100 kV: that is as it should be, since these are the lines that reach houses. For 321 buildings the nearest line is an OpenStreetMap line without a voltage tag, and its class is unknown.

The class is not recorded for decoration. We measure to the line's axis, and the conductors hang on both sides of it. On 220 and 400 kV lines the outermost conductor may hang several metres from the axis. That is more than the root mean square error of the BTN map, 3 metres [4]. This is how assumption A2 records it [1]; we do not yet have a documented source for crossarm widths. So for such houses the real distance to the conductor is smaller than ours. Until there is a correction for the width of the crossarm, we show the totals by class, and they show how many houses this affects: classes `03` and `04` together have 796 buildings.

## Checking the result a second way

QGIS has its own tool for the same task: `native:joinbynearest`, in the **Processing Toolbox** panel **Join attributes by nearest** [3]. For every feature it finds the nearest feature of another layer, joins its fields and writes the distance into the field `distance`. Inside it is built its own way; it does not repeat our code. We compare the two.

The saved distances layer:

```python
saved = QgsProject.instance().mapLayersByName("buildings_distance")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class'])
```

The nearest BTN line, with the QGIS tool:

```python
nearest_btn = processing.run("native:joinbynearest", {"INPUT": buildings, "INPUT_2": lines_btn, "FIELDS_TO_COPY": ["tensi_0710"], "DISCARD_NONMATCHING": False, "PREFIX": "btn_", "NEIGHBORS": 1, "OUTPUT": "memory:"})["OUTPUT"]
```

| Parameter | What it means |
|---|---|
| `"INPUT_2": lines_btn` | where to look for the nearest feature |
| `"FIELDS_TO_COPY": ["tensi_0710"]` | which fields of the nearest line to join |
| `"PREFIX": "btn_"` | add `btn_` to the names of the joined fields |
| `"NEIGHBORS": 1` | how many nearest features to look for |

```python
nearest_btn.featureCount(), nearest_btn.fields().names()
```

```
(4184, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'btn_tensi_0710', 'n', 'distance', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y'])
```

4,184 features, one more than there are buildings. Where does the extra one come from? We count how many times each building appears in the answer:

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

One building appears twice: the tool returned two BTN lines for it. Our function takes one. Whether its two rows hold the same distance the next check will show: it goes through all the rows.

Now the distances themselves. We calculate the distance to BTN for every building with our function, into a dictionary keyed by cadastral reference:

```python
ours_btn = {b["localId"]: nearest_line(index_btn, b.geometry())[0] for b in buildings.getFeatures()}
```

The largest difference between the tool's answer and ours:

```python
max(abs(f["distance"] - ours_btn[f["localId"]]) for f in nearest_btn.getFeatures())
```

```
4.552873633656418e-10
```

`4.55e-10` is 0.000 000 000 455 metres. `abs` removes the sign of the difference, `max` takes the largest. The difference is in the last digits of the decimal number; the distances are the same. The comparison went through all 4,184 rows, so through both rows of the building that appears twice as well. Both match our distance, and so each other: two BTN lines are at the same distance from this building, and the tool returned both.

The same for OpenStreetMap:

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

4,212 features, 29 extra rows: OpenStreetMap has more buildings for which the tool returned more than one line. And the distances are again the same in every row, so here too the extra rows are lines at the same distance from the building.

And finally: does what is written in the distances layer match the smaller of the two?

```python
max(abs(f["distance_m"] - min(ours_btn[f["localId"]], ours_osm[f["localId"]])) for f in saved.getFeatures())
```

```
0.004999104114972397
```

The largest difference is half a centimetre. That is the rounding to the centimetre when writing into the field, nothing more.

**With the mouse.** Right-click the layer `buildings_distance` and **Open Attribute Table**: the window title shows 4,183 features; a click on the `distance_m` column header sorts the buildings by distance, and the 11 buildings with zero come to the top.

## Did you know

The field `distance_m` holds centimetres, and the QGIS tool calculated the distances to billionths of a metre. Neither says anything about the accuracy of the data themselves. The BTN map states a maximum positional error of 5 metres [4], and OpenStreetMap lines have no stated accuracy at all. So a house 8 metres and a house 12 metres from the line on the map may stand at the same distance on the ground. This is why the tool groups houses not by metres but by distance bands, and the first band runs from 0 to 10 metres.

## Programmer's secrets

**The key is something that does not change.** A feature's number in a layer changes when a tool makes a new layer. A building's cadastral reference never changes. Answers that move from layer to layer are kept by such a key.

**First the dictionary of changes, then one call.** `changeAttributeValues` with one large dictionary writes all the values at once. 4,183 separate calls would give the same result, only more slowly.

**The tie rule, explicit in the code.** `<=` instead of `<` is the decision "on a tie, BTN", not an accident. Such decisions can be seen in the code and explained.

**Check with someone else's tool.** Your own code is best checked with something built differently: `native:joinbynearest` does not know our function, but it has to give the same distances.

## New terms

| Term | What it means |
|---|---|
| `geometry.distance(other)` | the smallest distance between two geometries; from a building outline, from the wall |
| `centroid()` | the centre of the outline, a point |
| `min` on pairs | compares pairs by their first element, and on a tie by the second |
| dictionary in curly brackets with `for` | a dictionary built in a loop: `{key: value for ... in ...}` |
| `feature.id()` | the feature number in the layer |
| `fields().indexOf(name)` | the field's number among the layer's fields, from zero |
| layer provider, `dataProvider()` | what reads and writes the layer's data |
| `changeAttributeValues(dictionary)` | write field values to many features at once |
| `native:joinbynearest` | Processing tool: join the fields of the nearest feature and the distance to it |
| `setdefault(key, value)` | take the value for a key, and if the key is not there, first record it with this value |
| `+=` | add to what is there |

## If something goes wrong

**`native:joinbynearest` returns more features than there are buildings.** This is not an error: some buildings have two lines at the same distance, and the tool returns both. When comparing with it, we look up by cadastral reference, not by the order of the features.

**The written distance differs from the calculated one in the last digits.** The field `distance_m` holds two digits after the decimal point. The value is rounded to the centimetre when written; the difference is up to half a centimetre.

**`ValueError: the project has no layer lines_osm: run the script that makes it first`**: one of the three layers is missing from the project. We run the script that makes it (the buildings script, the BTN lines script or the OSM lines script), save the project and run the distance script again.

**`NameError: name 'core' is not defined`** when calling `class_of_tag` in the console. The two cells that bring in the core have not been run: `sys.path.append(...)` and `import linereach_core as core`.

## Your data

The distance script works for any municipality that has a residential buildings layer and BTN and OSM lines layers. On your data, look at four things.

**Which map is closer to the houses.** If almost all houses got a line from one map, the other map is incomplete in your area. That is worth knowing before trusting the totals.

**Houses with zero.** Open them on the PNOA orthophoto: conductors over the roof or an inaccuracy of the map? If there are many such houses along one line, the line on the map is most likely shifted.

**Class `no tag`.** The more houses whose nearest line has no class, the less the classes show where the distance to the conductor is smaller than the distance to the axis.

**If there is only one map.** The distance script is built for two maps and will stop without one of them. If your area has only one map of lines, the calculation is exactly the same, only without comparing two distances; for that, the lines for the second map are removed from the script. In the plugin, the choice of maps will become a setting.

## Three questions to think about

1. Why do we measure the distance from the building outline, not from its centre?

:::{dropdown} Answer
The wall, not the centre, is closest to the line. For the first building of Lena the difference is 15.7 metres from the wall against 22.0 from the centre, and for a long building it can be several times larger. Measuring from the centre would mean moving houses that stand right by the conductors away from the line.
:::

2. Why record for every building not only the distance but also the map and the class of the nearest line?

:::{dropdown} Answer
The map is needed to see which source gives the answer: for one house the nearest line exists only in OpenStreetMap, for another only in BTN. The class is needed because of assumption A2: we measure to the axis, and on 220 and 400 kV lines the conductors hang several metres from it. The class shows for how many houses the real distance to the conductor is smaller than the recorded one.
:::

3. Why is the key in the dictionary of answers the cadastral reference and not the feature number `feature.id()`?

:::{dropdown} Answer
The answers are calculated on one layer and written into another, made by a Processing tool. The new layer may number the features afresh, and the building's feature number will change. A building's cadastral reference is the same in all layers, so with it the answer always reaches its own building.
:::

## Three exercises

1. Count how many dwellings there are in the buildings that the mapped line crosses (distance 0).

:::{dropdown} Answer
```python
sum(f["numberOfDwellings"] for f in saved.getFeatures() if f["distance_m"] == 0)
```

```
69
```

The 11 buildings have 69 dwellings. This is an exploratory number for Lena, and all these houses are places to check on the orthophoto.
:::

2. Which voltage class will an OpenStreetMap line with the tag `voltage` = `"30000;12000"` fall into? The core has already been brought in.

:::{dropdown} Answer
```python
core.voltage_class(core.parse_voltage("30000;12000"))
```

```
'01'
```

`parse_voltage` takes the highest voltage of the two circuits, 30 kV, and `voltage_class` puts it into class `01`, below 100 kV.
:::

3. Use the function `urlencode` to build the parameter string of a query to the parishes service that returns only the number of parishes of the municipality of Aller.

:::{dropdown} Answer
```python
from urllib.parse import urlencode
```

```python
urlencode({"where": "concejo = 'ALLER'", "returnCountOnly": "true", "f": "json"})
```

```
'where=concejo+%3D+%27ALLER%27&returnCountOnly=true&f=json'
```

The name is in capital letters, as the service writes it; `returnCountOnly=true` asks for the number instead of the features.
:::

## Notes and sources

1. LineReach, assumptions document `docs/ASSUMPTIONS.md`: A2 (distance to the line's axis, not to the outermost conductor) and A3 (the line on the map lies a few metres from the real one). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
2. QGIS Python API 4.4, `QgsGeometry.distance`: the smallest distance between two geometries. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html> ; `QgsSpatialIndex`. <https://qgis.org/pyqgis/4.4/core/QgsSpatialIndex.html> ; `QgsVectorDataProvider.changeAttributeValues`. <https://qgis.org/pyqgis/4.4/core/QgsVectorDataProvider.html> (accessed 19.12.2026).
3. QGIS User Guide 4.4, Processing algorithms, Vector general: Join attributes by nearest. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html#join-attributes-by-nearest> (accessed 19.12.2026).
4. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN)… Especificaciones": positional accuracy, voltage classes 0710 L. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 13.12.2026).
5. Code answers obtained by us on 19.12.2026 in QGIS 4.4.0 (macOS) on the residential buildings layer (cadastre, release of 21.08.2026), the BTN lines layer (release of 26.06.2026) and the OSM lines layer (data up to 13.12.2026).
6. LineReach study, registration on OSF (the record is dated 7 December 2026), analysis plan, section 10: Lena is the exploratory municipality, Cabrales the confirmatory one. <https://doi.org/10.17605/OSF.IO/2CF6X>
