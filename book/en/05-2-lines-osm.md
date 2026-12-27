---
title: "OpenStreetMap lines"
---

## Where we left off

The lines file holds its first layer: the BTN lines in the 1 km zone around Lena, 57 features and 221.8 km. That is one map. We decided to take two, because we do not know in advance whether they show the same network. We do not have the second map yet.

The files and layers of the lesson. Three names are new, and that is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `zone_1km` | **1 km zone layer** | the boundary of Lena, widened by 1 km |
| `scripts/linereach_core.py` | **core** | our rules in plain Python; it has the function `parse_voltage` |
| `output/lines.gpkg` | **lines file** | the result file: the lines in the zone, one layer per source |
| `data/asturias-latest.osm.pbf` | **OSM file** | new: the OpenStreetMap extract for Asturias |
| `scripts/05_02_lines_osm.py` | **OSM lines script** | a new script: takes the lines from the OSM file, keeps those in the zone and saves them |
| layer `lines_osm` | **OSM lines layer** | a new layer: the OpenStreetMap lines in the 1 km zone |

## Preparation: the project and the lines file

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). The answers in this lesson are ours [8]. We ask which layers the project has:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names may be different. We need `zone_1km` and `boundary`.

**If `zone_1km` is not in the list**, we open the zones script `scripts/04_04_zones.py` in the editor, press **Run Script** and save the project.

## What we want to know

Where overhead lines run in Lena and for a kilometre around it on the OpenStreetMap map, and what this map knows about their voltage.

OpenStreetMap is built differently from BTN. BTN had a layer of power lines with a ready voltage field. In OpenStreetMap all the lines of the world lie together: roads, rivers, fences, wires. What each one is, the tags say: "key and value" pairs set by the mappers. So today there are four questions:

1. What is in the OSM file, and where the tags are in it.
2. How to select by tag only the overhead power lines.
3. How to get the voltage out of the tags, and what to do if it is missing.
4. How to make sure the result is correct.

The new code belongs to the QGIS layer. We do not change the core today; instead, for the first time, we apply its function to real data.

The check of the lesson:
- the lines file holds two layers, `lines_btn` and `lines_osm`;
- the layer `lines_osm` is in EPSG:25830, and no line goes outside the 1 km zone;
- the length of the lines inside the boundary of Lena matches the number from the registration of the LineReach study or is close to it: with an extract from another day there may be a difference.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| All OpenStreetMap features in Asturias | OpenStreetMap; the extract is made by Geofabrik | data up to 13.12.2026, 21:20:59 UTC | EPSG:4326 | the Geofabrik website, we download it below |
| 1 km zone | the 1 km zone layer | our own file | EPSG:25830 | already in the QGIS project |

The licence of OpenStreetMap is ODbL 1.0. The attribution is recorded in our data register:

```
© OpenStreetMap contributors
```

### Downloading the file

We open the page of the Asturias extract: <https://download.geofabrik.de/europe/spain/asturias.html> [1].

On the page we need three things:

- the link **asturias-latest.osm.pbf**: this is the file itself, about 35 MB;
- the phrase next to it saying up to which moment the OpenStreetMap data in the file were collected. On the page it reads "… hours ago": we hover the mouse over these words, and the browser shows the exact date and time. We write this date down: it goes into the data register;
- the link **.md5** next to the file: the checksum with which we will check the download.

We download the file and put it into the folder `data` of the workspace, without changing its name. We call this file the **OSM file** until the end of the book.

OpenStreetMap is edited every day, and Geofabrik builds the extract anew every day. So the numbers of this lesson depend on the day of the download. Ours were obtained on data up to 13 December 2026. A file downloaded later will be newer, and the numbers may differ slightly: this is not an error.

### Checking that the file arrived whole

```python
osm_file = Path(QgsProject.instance().homePath()) / "data" / "asturias-latest.osm.pbf"
```

```python
osm_file.exists()
```

```
True
```

A checksum is a short string calculated from all the bytes of a file. If a single byte of the file changes, the sum comes out different. It is calculated by the module `hashlib`, which is part of Python [6]:

```python
import hashlib
```

```python
hashlib.md5(osm_file.read_bytes()).hexdigest()
```

```
'621548d1a4e6157a91048d63859c9aab'
```

We read it from the inside out:

| Part | What it does |
|---|---|
| `osm_file.read_bytes()` | reads the whole file as bytes |
| `hashlib.md5(...)` | calculates the sum from them by the MD5 method |
| `.hexdigest()` | gives the sum as text of digits and letters |

We open the **.md5** link on the Geofabrik page and compare its string with ours. Ours matched. If the strings differ, the file did not download completely: we download it again.

The attributions on the maps and tables of this lesson lead to the holders of the data: Instituto Geográfico Nacional, <https://www.ign.es/>; Administración del Principado de Asturias, <https://www.asturias.es/>; OpenStreetMap, <https://www.openstreetmap.org/copyright>.

## The picture of the lesson: from all the lines of Asturias to the wires near Lena

```
OSM file                    layer "lines"                 power lines             our zone

5 layers, all Asturias  ->  roads, rivers, fences,   ->   tag power is       ->   lines inside zone_1km
EPSG:4326, degrees          wires: all together           line or minor_line      EPSG:25830, metres
                            tags in one text field        3169 features           fields power, voltage

         choose the layer          select by tag               reproject, clip, tags into fields
```

Then building block by building block: what is in the file, tags, selection by tag, the zone, tags into fields, voltage.

## Building block 1. What is in the file

We ask for the list of layers in the same way as we looked into the BTN file:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(osm_file))
```

A loop in the console ends as usual: after the last line we press **Enter** once more, on an empty line.

```python
for sublayer in sublayers:
    print(sublayer.name(), "|", QgsWkbTypes.displayString(sublayer.wkbType()))
```

```
points | Point
lines | LineString
multilinestrings | MultiLineString
multipolygons | MultiPolygon
other_relations | GeometryCollection
```

There are five layers, and it is not OpenStreetMap that divides them but the GDAL library, through which QGIS reads this format [2]. The division goes by geometry, not by meaning. Wires, roads and rivers go into the same layer, `lines`.

```python
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
```

```python
osm.isValid(), osm.crs().authid()
```

```
(True, 'EPSG:4326')
```

The layer opened. The coordinate reference system is EPSG:4326, degrees. So before any length calculation, reprojecting awaits us.

```python
osm.featureCount()
```

```
-1
```

Minus one is not an error but an honest "I do not know". A `.pbf` file has no ready list of lines: lines are assembled from points as the file is read. How many there are becomes known only when the file has been read to the end. This is worth remembering: for such a layer `featureCount()` cannot serve as a check.

```python
osm.fields().names()
```

```
['osm_id', 'name', 'highway', 'waterway', 'aerialway', 'barrier', 'man_made', 'railway', 'z_order', 'other_tags']
```

There is no field `power` here. We look at the first feature:

```python
first = next(osm.getFeatures())
```

```python
first.attributes()
```

```
['407780', 'Carretera Lugones - Porceyo', 'secondary', None, None, None, None, None, 6, '"lanes"=>"1","old_ref"=>"AS-18;N-630;AS-266","oneway"=>"yes","ref"=>"AS-381","surface"=>"asphalt"']
```

The first feature is a road. It has the field `highway` filled in, and the last field, `other_tags`, holds a long text.

## Building block 2. Tags

An OpenStreetMap feature can have any number of tags. A field for each is impossible: there are thousands of keys. So GDAL makes fields only for the keys listed in its settings file `osmconf.ini`, and puts all the other tags into one text field, `other_tags` [2]:

```python
first["other_tags"]
```

```
'"lanes"=>"1","old_ref"=>"AS-18;N-630;AS-266","oneway"=>"yes","ref"=>"AS-381","surface"=>"asphalt"'
```

The record reads like this: a key in quotes, the arrow `=>`, a value in quotes, the pairs separated by commas. Clear to a person; to code it is so far just text. QGIS can turn it into a dictionary:

```python
tags = QgsHstoreUtils.parse(first["other_tags"])
```

```python
tags
```

```
{'lanes': '1', 'old_ref': 'AS-18;N-630;AS-266', 'oneway': 'yes', 'ref': 'AS-381', 'surface': 'asphalt'}
```

`QgsHstoreUtils.parse` takes such a text and gives back an ordinary Python dictionary [5]. The word hstore is the name of this way of writing pairs. Now we can work with the tags as with any dictionary:

```python
tags["surface"]
```

```
'asphalt'
```

```python
tags.get("power")
```

There is no answer: the road has no `power` tag, and `get` returned `None`, and the console does not print `None`.

**In short:** the tags of an OSM feature lie as text in the field `other_tags`; `QgsHstoreUtils.parse` makes a dictionary out of that text.

## Building block 3. Selecting by tag

Which tags we need is recorded in our assumption A4. Overhead lines are marked in OpenStreetMap by two values of the key `power`: `line` – large lines on towers, `minor_line` – smaller lines, usually the distribution network [4]. Cables, `power=cable`, we do not take: as a rule they are underground.

We will select with a QGIS expression. The expression language has a function with the same meaning as `parse` in Python: `hstore_to_map` turns the text of the tags into a set of pairs, and square brackets take the value by its key [3]:

```python
expression = """hstore_to_map("other_tags")['power'] IN ('line', 'minor_line')"""
```

There are three kinds of quotes here, and each has its own job:

| Quotes | Whose they are | What they mark |
|---|---|---|
| `"""` at the start and the end | Python | the limits of the text; inside such a text both double and single quotes can be used |
| `"other_tags"` | the QGIS expression language | a field name |
| `'power'`, `'line'` | the QGIS expression language | text |

The whole expression reads: in the field `other_tags`, the value of the key `power` is one of two, `line` or `minor_line`.

We check the writing and select. The tool is the same one with which we extracted Lena from the municipalities layer:

```python
QgsExpression(expression).hasParserError()
```

```
False
```

```python
power_lines = processing.run("native:extractbyexpression", {"INPUT": osm, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
```

The line takes a few seconds to run: the tool reads all the lines of Asturias and takes apart the tags of each one.

```python
power_lines.featureCount(), power_lines.crs().authid()
```

```
(3169, 'EPSG:4326')
```

For a layer in memory the count is already real: 3169 overhead lines for all of Asturias. We look at the first one:

```python
line = next(power_lines.getFeatures())
```

```python
line["osm_id"], line["name"], line["other_tags"]
```

```
('63146819', 'Carrió-Aceralia', '"cables"=>"6","circuits"=>"2","power"=>"line","voltage"=>"220000"')
```

A line with a name, two circuits, six conductors and a voltage of 220,000 volts. How many lines are there of each kind? We count with a dictionary. We start the dictionary again, empty, under a name of its own: the console remembers all the names while QGIS is open, and under an old name there might still be the numbers of an earlier calculation.

```python
power_counts = {}
```

```python
for feature in power_lines.getFeatures():
    power = QgsHstoreUtils.parse(feature["other_tags"])["power"]
    power_counts[power] = power_counts.get(power, 0) + 1
```

```python
power_counts
```

```
{'line': 983, 'minor_line': 2186}
```

983 + 2186 = 3169. And an honest count of what we did not take:

```python
cables = processing.run("native:extractbyexpression", {"INPUT": osm, "EXPRESSION": """hstore_to_map("other_tags")['power'] = 'cable'""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
cables.featureCount()
```

```
340
```

In Asturias there are 340 cables on the map. They do not go into the calculation, and this number is worth recording next to the result.

Assumption A4 leaves out one more case: a line that carries the tag `location=underground`. We ask whether there are any among our 3169:

```python
underground = [feature for feature in power_lines.getFeatures() if QgsHstoreUtils.parse(feature["other_tags"]).get("location") == "underground"]
```

```python
len(underground)
```

```
0
```

There are none in Asturias. Elsewhere there may be, so we will write this condition into the script.

## Building block 4. Reproject and clip

We have already done these steps with the BTN lines: first into metres, then by the zone. There are three lines of code, and each is needed by the next.

The first takes the 1 km zone layer from the project:

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

The second converts the selected lines from degrees into metres. Its result gets the name `osm_utm`:

```python
osm_utm = processing.run("native:reprojectlayer", {"INPUT": power_lines, "TARGET_CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

The third clips `osm_utm` by the zone. If the second line is skipped, Python stops: it does not know the name `osm_utm`.

```python
clipped = processing.run("native:clip", {"INPUT": osm_utm, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
clipped.featureCount(), clipped.crs().authid()
```

```
(132, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in clipped.getFeatures()) / 1000
```

```
230.97016038914836
```

In the zone there are 132 features and 231.0 km. BTN had 57 features and 221.8 km. More than twice as many features, but almost the same length: OpenStreetMap cuts lines into shorter pieces.

## Building block 5. Tags into fields

Taking apart the text of the tags every time is inconvenient. We move the two tags we need into fields of their own. A new field from an expression is made by the tool `native:fieldcalculator` [3]:

| Field of the tool | What we write into it |
|---|---|
| `INPUT` | the layer |
| `FIELD_NAME` | the name of the new field |
| `FIELD_TYPE` | the type of the field as a number: `2` – text |
| `FIELD_LENGTH` | the greatest length of the text |
| `FORMULA` | the expression by which the value is calculated |
| `OUTPUT` | where to write |

```python
with_power = processing.run("native:fieldcalculator", {"INPUT": clipped, "FIELD_NAME": "power", "FIELD_TYPE": 2, "FIELD_LENGTH": 20, "FORMULA": """hstore_to_map("other_tags")['power']""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_osm = processing.run("native:fieldcalculator", {"INPUT": with_power, "FIELD_NAME": "voltage", "FIELD_TYPE": 2, "FIELD_LENGTH": 40, "FORMULA": """hstore_to_map("other_tags")['voltage']""", "OUTPUT": "memory:"})["OUTPUT"]
```

We run the tool twice: one run, one field. The second takes the result of the first as input.

```python
lines_osm.fields().names()
```

```
['osm_id', 'name', 'highway', 'waterway', 'aerialway', 'barrier', 'man_made', 'railway', 'z_order', 'other_tags', 'power', 'voltage']
```

At the end of the list are the two new fields. We left the field `voltage` as text, as the mapper recorded it. The core will make a number out of it.

## Building block 6. Voltage

We look at what the mappers recorded in the `voltage` tag of our 132 lines:

```python
voltage_tags = {}
```

```python
for feature in lines_osm.getFeatures():
    tag = feature["voltage"]
    voltage_tags[tag] = voltage_tags.get(tag, 0) + 1
```

```python
voltage_tags
```

```
{None: 39, '132000': 8, '220000': 5, '12000': 36, '30000': 25, '400000': 5, '20000': 3, '45000': 4, '30000;12000': 1, '13200': 5, '3000': 1}
```

Three things are visible at once.

The voltage is recorded in volts: `220000`, not `220`. This is what the OpenStreetMap rule requires: volts, without the unit and without separators [4].

One line has two values, `30000;12000`: two circuits hang on the same towers. By the same rule the values are separated by a semicolon, and the largest is written first [4].

And 39 lines have no tag at all: the key `None`.

Converting a tag into kilovolts is something we have already written: it is the function `parse_voltage` in the core. We show the console the folder `scripts` and import the core:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
core.parse_voltage("220000")
```

```
220.0
```

```python
core.parse_voltage("30000;12000")
```

```
30.0
```

It works: of the two values the first was taken. And now a line without a tag:

```python
core.parse_voltage(None)
```

```
AttributeError: 'NoneType' object has no attribute 'split'
```

The function stopped: `None` has no method `split`; there is nothing to divide. And this is the right behaviour. The core must not quietly turn "unknown" into zero or into some "usual" voltage. What to do with a line without a voltage will be decided by whoever calls the function: first we ask whether there is a tag, and only then call the core.

We add up the length in a new empty dictionary, again under a name of its own:

```python
osm_length_km = {}
```

```python
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        voltage_kv = core.parse_voltage(voltage_tag)
    else:
        voltage_kv = None
    osm_length_km[voltage_kv] = osm_length_km.get(voltage_kv, 0) + feature.geometry().length() / 1000
```

`if voltage_tag:` means "if the tag is not empty". Lines without a tag get `None` and are added up separately under that key.

We look at the dictionary, with the kilometres rounded to one decimal place:

```python
{voltage_kv: round(km, 1) for voltage_kv, km in osm_length_km.items()}
```

```
{None: 22.1, 132.0: 2.7, 220.0: 31.6, 12.0: 47.6, 30.0: 37.2, 400.0: 58.1, 20.0: 17.6, 45.0: 10.3, 13.2: 3.3, 3.0: 0.4}
```

The keys come in the order in which the voltages turned up in the layer. We put the same numbers into a table, in ascending order of voltage:

| Voltage | Length in the zone |
|---|---|
| 3 kV | 0.4 km |
| 12 kV | 47.6 km |
| 13.2 kV | 3.3 km |
| 20 kV | 17.6 km |
| 30 kV | 37.2 km |
| 45 kV | 10.3 km |
| 132 kV | 2.7 km |
| 220 kV | 31.6 km |
| 400 kV | 58.1 km |
| no tag | 22.1 km |
| total | 231.0 km |

The lengths in the table are rounded, so they add up to 230.9; the total is calculated from the unrounded numbers. The OSM lines script will print the same numbers.

BTN had four classes; here there are nine exact values. OpenStreetMap knows the voltage in more detail, but not everywhere: for 22.1 km out of 231.0 it is not recorded. The 400 kV lines give 58.1 km on both maps. This is not yet a comparison of the maps, only a first look: what has to be compared is not the sums but the lines themselves, place by place.

## Into the script file

We put everything together in the OSM lines script. What is new in it compared with the console:

- **The core is imported with an ordinary line**, `import linereach_core as core`. The script lies in the same folder `scripts` as the core. When we press **Run Script**, QGIS itself shows Python the folder of the file being run, so the line with `sys.path` is not needed in the script.
- **The second condition of the selection:** lines with the tag `location=underground` are not taken (assumption A4). There are none in Asturias, but the script has to work where there are some too.
- **A check of the tags:** every line of the result has a `power` value that is one of the two allowed ones.
- **The result is added to the lines file.** `lines.gpkg` already holds the layer `lines_btn`. With `OVERWRITE: False` it stays in place, and `lines_osm` appears next to it.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` under the name `05_02_lines_osm.py`. This is the **OSM lines script**, and that is what we will call it until the end of the book.

```python
# Power lines of OpenStreetMap inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
power_values = ["line", "minor_line"]    # overhead lines in OpenStreetMap; power=cable and location=underground are not taken
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")


# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
if "other_tags" not in osm.fields().names():
    raise ValueError(f"lines: no field other_tags, the fields are {osm.fields().names()}")
print(f"{osm.name()}: {osm.crs().authid()}, fields {len(osm.fields())}")

# Select
expression = """hstore_to_map("other_tags")['power'] IN ('line', 'minor_line')
    AND coalesce(hstore_to_map("other_tags")['location'], '') <> 'underground'"""
power_lines = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": expression,
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"power lines of Asturias: {power_lines.featureCount()} features")
osm_utm = processing.run("native:reprojectlayer", {
    "INPUT": power_lines,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": osm_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_power = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "power",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['power']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm = processing.run("native:fieldcalculator", {
    "INPUT": with_power,
    "FIELD_NAME": "voltage",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 40,
    "FORMULA": """hstore_to_map("other_tags")['voltage']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm.setName("lines_osm")

length_km = {}                           # voltage in kV, or None when the tag is missing -> kilometres
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        voltage_kv = core.parse_voltage(voltage_tag)
    else:
        voltage_kv = None
    length_km[voltage_kv] = length_km.get(voltage_kv, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_osm.featureCount() == 0:
    raise ValueError("no OpenStreetMap power line inside zone_1km")
if lines_osm.crs().authid() != target_crs:
    raise ValueError(f"lines_osm is in {lines_osm.crs().authid()}, expected {target_crs}")
wrong_power = [feature["osm_id"] for feature in lines_osm.getFeatures() if feature["power"] not in power_values]
if wrong_power:
    raise ValueError(f"lines whose tag power is not in {power_values}: {wrong_power}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_osm.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['osm_id']} goes outside zone_1km")
print(f"lines_osm: {lines_osm.featureCount()} features, {lines_osm.crs().authid()}, {total_km:.1f} km")
for voltage_kv in sorted([key for key in length_km if key is not None]):
    print(f"  {voltage_kv} kV: {length_km[voltage_kv]:.1f} km")
if None in length_km:
    print(f"  no voltage tag: {length_km[None]:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_osm],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_osm.name()}")

if project.mapLayersByName("lines_osm"):
    print("the project already has the layer lines_osm: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_osm", "lines_osm", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_osm did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_osm, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

The lines that do not read at once:

| Line | What it does |
|---|---|
| `import linereach_core as core` | imports the core under the short name `core` |
| `… AND …` | `AND` means "and": both conditions must hold at once, the one about `power` and the one about `location` |
| `coalesce(..., '') <> 'underground'` | `<>` means "not equal". A line without the tag `location` has no value, and comparing "no value" with a text gives neither "yes" nor "no": such a line would drop out of the selection. `coalesce` puts an empty text in place of "no value", and the line stays |
| `if voltage_tag:` | is there a tag, and is it not empty? |
| `feature["power"] not in power_values` | the value of `power` is not in the list of allowed values |
| `sorted([key for key in length_km if key is not None])` | the keys of the dictionary without `None`, in ascending order: `None` cannot be compared with numbers, so we print it separately |
| `if None in length_km:` | were there lines without a tag? |

## Running it

We save the OSM lines script and press **Run Script**:

```
osm_asturias: EPSG:4326, fields 10
power lines of Asturias: 3169 features
lines_osm: 132 features, EPSG:25830, 231.0 km
  3.0 kV: 0.4 km
  12.0 kV: 47.6 km
  13.2 kV: 3.3 km
  20.0 kV: 17.6 km
  30.0 kV: 37.2 km
  45.0 kV: 10.3 km
  132.0 kV: 2.7 km
  220.0 kV: 31.6 km
  400.0 kV: 58.1 km
  no voltage tag: 22.1 km
saved: lines.gpkg, layer lines_osm
added to the project: lines_osm, 132 features, EPSG:25830
```

`lines_osm` has appeared in the list of layers. We give the two lines layers different colours: right-click the layer → **Properties… → Symbology**. And then we look at the map twice, swapping the layers in the list.

```{figure} ../images/ch05-02-btn-on-top.png
:alt: The layer `lines_btn` (green) lies on top of the layer `lines_osm` (white): the lines that exist only on OpenStreetMap show in white. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The layer `lines_btn` (green) lies on top of the layer `lines_osm` (white): the lines that exist only on OpenStreetMap show in white. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

```{figure} ../images/ch05-02-osm-on-top.png
:alt: The layer `lines_osm` (white) lies on top of the layer `lines_btn` (green): the lines that exist only in BTN show in green. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The layer `lines_osm` (white) lies on top of the layer `lines_btn` (green): the lines that exist only in BTN show in green. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Most of the lines are on both maps, but not all: each map has lines that the other does not. That is why we take two.

We run the script once more: everything is the same, the last line is different.

```
the project already has the layer lines_osm: nothing to add
```

We save the project: **Project → Save**.

## Checking the result a second way

**The number from the registration.** The plan of the LineReach study records what was known before the calculation: the length of the OpenStreetMap lines in Lena is 205.1 km [7]. This number is inside the boundary of the municipality. We calculate the same from our layer:

```python
saved = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
205.1
```

It matches.

**Both layers are in place.** The script added a layer to a file that already held another. We check that the first one was not harmed:

```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

```python
for name in ["lines_btn", "lines_osm"]:
    layer = QgsVectorLayer(f"{lines_file}|layername={name}", name, "ogr")
    km = sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000
    print(f"{name}: {layer.featureCount()} features, {km:.1f} km")
```

```
lines_btn: 57 features, 221.8 km
lines_osm: 132 features, 231.0 km
```

**With the mouse.** With the **Identify Features** tool we click any line of the layer `lines_osm`. The results window shows the fields `power` and `voltage`, and next to them the field `other_tags` with the same values written in the text. The values should match.

## Recording the download in the data register

We open the tool folder `linereach` in VS Code, the file `docs/DATA.md`. In the "Downloads" table we replace the D2 row. Instead of `<data date>` we write the moment from the Geofabrik page, instead of `<date>` the day of the download, instead of `<md5>` our own checksum:

```markdown
| D2 | Geofabrik, extract of Asturias: file `asturias-latest.osm.pbf`, layer `lines` | OpenStreetMap data up to <data date> | <date> | MD5 `<md5>`; EPSG:4326; kept in `data/` of the workspace, not in this folder |
```

At the top of the file we update the version line: `Version 0.4` and the date. Then the git working cycle in the VS Code terminal:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/DATA.md
```

```bash
git commit -m "Data register: OpenStreetMap extract downloaded"
```

```bash
git push
```

## Did you know

The rule "the highest voltage first" rests on the care of the mappers, and it can be checked for the whole of Asturias. We find the tags with several values in which the first is not the largest:

```python
odd_tags = []
```

```python
for feature in power_lines.getFeatures():
    tag = QgsHstoreUtils.parse(feature["other_tags"]).get("voltage")
    if tag and ";" in tag:
        parts = [int(part) for part in tag.split(";")]
        if parts[0] != max(parts):
            odd_tags.append(tag)
```

```python
odd_tags
```

```
['24000;50000']
```

One line out of 3169, and it is not in our zone. For it the core would answer 24 kV instead of 50. Today this does not affect the result, but now we know the size of the risk as a number, not in words.

## Programmer's secrets

**`featureCount()` can be `-1`.** It means "the source does not know". We take the count from a layer that has already been read into memory.

**Tags are a dictionary.** In Python it is given by `QgsHstoreUtils.parse`, in a QGIS expression by `hstore_to_map`. The meaning is the same.

**We do not turn "unknown" into a number.** A line without a `voltage` tag stays a line without a voltage. We count its length separately and show it.

**First ask, then call the core.** The core function honestly stops on an empty value. The check "is there a tag" stands before the call.

**A new count gets a new name and an empty dictionary.** The console remembers names while QGIS is open. A counter under an old name continues the old count.

**What we did not take, we count too.** 340 cables are not in the calculation, and this number is recorded.

## New terms

| Term | What it means |
|---|---|
| tag | a "key and value" pair of an OpenStreetMap feature: `power=line` |
| `.osm.pbf` | the compressed format of an OpenStreetMap extract |
| extract | a piece of OpenStreetMap for one area in one file |
| checksum | a short string calculated from all the bytes of a file |
| `hashlib` | the Python module for checksums |
| `read_bytes()` | read a whole file as bytes |
| `other_tags` | the field where GDAL puts the tags that have no field of their own |
| hstore | a way of writing "key and value" pairs as one text |
| `QgsHstoreUtils.parse` | make a Python dictionary from hstore text |
| `hstore_to_map` | the same in the QGIS expression language |
| `native:fieldcalculator` | a Processing tool: a new field from an expression |
| `power=line`, `power=minor_line` | overhead lines in OpenStreetMap: large and smaller |

## If something goes wrong

**The checksum did not match.** The file did not download completely, or the site already holds a new extract and we are looking at its sum. We download the file and open `.md5` in one go.

**`NameError: name 'osm_utm' is not defined`.** Python does not know this name: the line that introduces it has not been run, or there is a typo in the name. We look further up for the line where this name stands to the left of the `=` sign, and run it.

**The counting dictionary has extra keys**, for example `'01'` and `'02'` next to `'line'`. The name of the dictionary was left over from an earlier calculation, and the new count was added to the old one. We start the dictionary again, empty, and repeat the loop.

**`power_lines.featureCount()` answers `0`.** Most likely the quotes in the expression are mixed up. `hasParserError()` does not help here: for QGIS the expression is written correctly, it simply takes `"line"` in double quotes for a field name, not a text. We compare the quotes with the table: the field name in double quotes, text in single quotes.

**`SyntaxError` in the line with the expression.** The text of the expression was started with one pair of quotes, and the same kind appeared inside. We use triple quotes `"""`.

**`AttributeError: 'NoneType' object has no attribute 'split'`.** The core was called for a line without a `voltage` tag. Before the call we need `if voltage_tag:`.

**`ModuleNotFoundError: No module named 'linereach_core'`.** The line with `sys.path` was not run in the console, or the OSM lines script was saved somewhere other than the folder `scripts`, where the core lies.

**The layer `lines_btn` has disappeared from the lines file.** The save has `"OVERWRITE": True`: the file was deleted and created anew. We set `False` and run first the BTN lines script, then the OSM lines script.

**The numbers are not as in the lesson.** An extract from another day. This is normal: we record our own data date.

## Your data

Geofabrik makes extracts by region and by country. For your own municipality, find its region on the site, download its file and change one file name in the OSM lines script. Look at three numbers: how many lines there are in the zone, what share of the length has no `voltage` tag, and whether there are tags with several values. Where the map is drawn less, there may be almost no `minor_line` lines: this does not mean there are none on the ground.

## Three questions to think about

1. Why did `osm.featureCount()` answer `-1`, while `power_lines.featureCount()` answered `3169`?

:::{dropdown} Answer
In a `.pbf` file lines are assembled from points as the file is read, and there is no ready count in it: `-1` means "I do not know". The layer `power_lines` lies in memory, it has already been read in full, and the number of its features is known.
:::

2. Why did we leave the field `voltage` as text rather than writing a number straight away?

:::{dropdown} Answer
A tag sometimes has several values separated by a semicolon, and sometimes there is no tag. Text keeps what the mapper recorded, without loss. One place makes a number out of it, the core function `parse_voltage`, and its rule can be checked and changed without touching the data.
:::

3. Why does the core stop on a line without a voltage instead of answering zero?

:::{dropdown} Answer
Zero is the statement "the voltage equals zero", while all we know is that it is not recorded. A silent zero would go into the calculation as a real number. The stop forces an explicit decision: we count such lines separately and show their length.
:::

## Three exercises

1. How many overhead lines of all of Asturias have no `voltage` tag? The layer `power_lines` is already in the console.

:::{dropdown} Answer
```python
no_tag = 0
```

```python
for feature in power_lines.getFeatures():
    if "voltage" not in QgsHstoreUtils.parse(feature["other_tags"]):
        no_tag += 1
```

```python
no_tag, power_lines.featureCount()
```

```
(1137, 3169)
```

1137 lines out of 3169, more than a third. `"voltage" not in dictionary` asks whether the dictionary has no such key.
:::

2. How many lines of the layer `lines_osm` are longer than 5 kilometres?

:::{dropdown} Answer
```python
saved = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature.geometry().length() > 5000])
```

```
10
```

Ten lines out of 132. The length is in metres, so we compare with 5000.
:::

3. The zone holds 231.0 km of OpenStreetMap lines, of which 22.1 km have no voltage tag. What share is that in percent? Print the answer with an f-string with one decimal place.

:::{dropdown} Answer
```python
print(f"{22.1 / 231.0 * 100:.1f} %")
```

```
9.6 %
```

Almost a tenth of the length. For these lines we know where they are, but not what they are.
:::

## Notes and sources

1. Geofabrik, OpenStreetMap extract for Asturias: the file, the data moment, the checksum, the licence ODbL 1.0. <https://download.geofabrik.de/europe/spain/asturias.html> (accessed 14.12.2026).
2. GDAL, "OSM – OpenStreetMap XML and PBF": five layers, the field `other_tags`. <https://gdal.org/en/stable/drivers/vector/osm.html> (accessed 14.12.2026).
3. QGIS User Guide 4.4: the function `hstore_to_map` in the list of expression functions; the Field calculator tool. <https://docs.qgis.org/4.4/en/docs/user_manual/expressions/functions_list.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html> (accessed 14.12.2026).
4. OpenStreetMap Wiki: "Key:voltage" (volts, several values separated by a semicolon, the largest first); "Tag:power=minor_line". <https://wiki.openstreetmap.org/wiki/Key:voltage> ; <https://wiki.openstreetmap.org/wiki/Tag:power%3Dminor_line> (accessed 14.12.2026).
5. QGIS Python API 4.4, class `QgsHstoreUtils`. <https://qgis.org/pyqgis/4.4/core/QgsHstoreUtils.html> (accessed 14.12.2026).
6. Python, module `hashlib`. <https://docs.python.org/3/library/hashlib.html> (accessed 14.12.2026).
7. LineReach study, registration on OSF (the record is dated 7 December 2026), analysis plan, section 10 "Prior knowledge of the data". <https://doi.org/10.17605/OSF.IO/2CF6X>
8. The answers of the code were obtained by us on 14.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS) on the extract with data up to 13.12.2026, 21:20:59 UTC. © OpenStreetMap contributors. The cells added later were run in the same place on 27.12.2026.
