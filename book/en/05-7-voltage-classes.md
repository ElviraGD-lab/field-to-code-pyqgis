---
title: "Voltage classes on two maps"
---

## Where we left off

The three maps of lines in Lena have been compared, each with the other two, in six directions. BTN and OpenStreetMap agree best: for 86.9% of the length of the BTN lines an OpenStreetMap line lies no more than 10 metres away, and in the other direction for 84.4%. This comparison is done by the map comparison script, `scripts/05_06_compare_lines.py`.

But that is one number for all the lines at once, from a village line on poles to a 400 kV transmission line. And these are different networks: different towers, different widths, different people drawing them. The agreement may depend strongly on the voltage class. Today we split the comparison by class.

For that both maps have to speak about voltage in the same language. In BTN the voltage is recorded as a class code in the field `tensi_0710`:

| Code | Voltage class |
|---|---|
| `01` | below 100 kV |
| `02` | 100–150 kV |
| `03` | 220 kV |
| `04` | 400 kV |

In OpenStreetMap it is text in the field `voltage`, in volts: `"220000"`, and if the towers carry several circuits, separated by semicolons: `"30000;12000"`. The function `parse_voltage` in the project core, `scripts/linereach_core.py`, turns this text into kilovolts.

Files and layers of the lesson:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| `output/lines.gpkg` | **lines file** | the lines in the zone, one layer per source |
| layers `lines_btn`, `lines_osm` | **BTN lines layer**, **OSM lines layer** | the lines of the two maps in the 1 km zone |
| `scripts/linereach_core.py` | **core** | our rules in plain Python; today `parse_voltage` changes in it and `voltage_class` appears |
| `scripts/05_06_compare_lines.py` | **map comparison script** | today a comparison by class appears in it |

## Preparation: two layers

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

We need `lines_btn` and `lines_osm`. If one is missing, we run the script that makes it and save the project.

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

## What we want to know

How far BTN and OpenStreetMap agree within each voltage class.

To count this, we need to know the class of the line for every point. The BTN points already have a class: the code from the field `tensi_0710`. The OpenStreetMap points have only the voltage text in volts. So we need a translation: text → kilovolts → BTN class code.

There are three places on this path where things can go wrong, and one building block for each:

1. **What counts as a line at all.** In OpenStreetMap, wires inside substations are drawn that are not power lines. They must not be taken into the comparison.
2. **Several circuits.** If the towers carry two circuits, the line belongs to the class of the higher voltage. The function must take the largest value, not the first.
3. **Unreadable text.** A mapper can write anything in `voltage`. Such values have to be found and shown, not lost silently.

The new skill of the lesson: bringing two maps to one language of classes and splitting the comparison by class. The new code lies in two layers: turning a voltage into a class belongs to the core, in plain Python; splitting the distances by class belongs to the QGIS layer, in the map comparison script.

The check of the lesson: the sum of the points by class equals the number of all the points, and the length of each BTN class counted by points matches the length counted from the lines themselves.

## Data for this lesson

There are no new data: we work with the BTN lines layer (release of 26.06.2026) and the OSM lines layer (data up to 13.12.2026) from the lines file, both in EPSG:25830. Source attributions: "Obra derivada de BTN 2026 CC-BY 4.0 ign.es"; "© OpenStreetMap contributors", <https://www.openstreetmap.org/copyright>.

## The picture of the lesson

```text
OSM point                      BTN point
voltage "30000;12000"          tensi_0710 "01"
   | parse_voltage
   v
30.0 kV
   | voltage_class
   v
"01"  ------------------- same language -------------------  "01"
```

On the left, an OpenStreetMap point: the text of its voltage passes through two functions of the core and becomes a class code. On the right, a BTN point: it already has the code. Once both points speak the same language, the distances can be split by class.

## Building block 1. Substation wires: checking the input

In OpenStreetMap, lines with the tag `power=line` can also have the key `line`: the value `busbar` is a busbar, and `bay` is a bay that connects an incoming circuit to the busbars [3]. Both are wires inside a substation, not lines between towers. For the LineReach study we recorded that we do not take such wires, and that we give their number in the report [5]. The entry is in the registration log of the study: the file `docs/OSF-LOG.md` in the LineReach repository, which we keep for our own registered study. Whoever repeats the work on their own data, without a registered study, does not need to keep one.

Where do we look for this key? The tags that have no field of their own in the layer sit in the field `other_tags` as one piece of text. The OSM lines script copied `power` and `voltage` into fields of their own, but they also stayed in `other_tags`. We look at one line:

```python
lines_osm.getFeature(2)["other_tags"]
```

```
'"cables"=>"3","circuits"=>"1","frequency"=>"50","power"=>"line","voltage"=>"132000"'
```

`getFeature(2)` takes a feature of the layer by its number. Each tag is written as `"key"=>"value"`. So a line with the key `line` will have the piece `"line"=>` in this text. We count such lines:

```python
len([feature for feature in lines_osm.getFeatures() if '"line"=>' in (feature["other_tags"] or "")])
```

```
0
```

Not one. Two details of the line:

| Part | What it does |
|---|---|
| `'"line"=>' in text` | whether this piece is inside the text: `True` or `False` |
| `(feature["other_tags"] or "")` | if the field is empty (`None`), we take empty text: `None` cannot be asked `in` |

The OSM lines layer of Lena has neither busbars nor bays: there is nothing to remove, and the layer does not change. We note that this is a check of the input, not a ready-made exclusion. We have no code that removes such lines by itself: the OSM lines script does not discard them, and the tool calculates with the lines layers it is given. So for another municipality this count is repeated before the comparison. If it is not zero, such lines are removed from the layer and their number is given in the report; how to do it is shown in the section "Your data".

**In short:** substation wires in OpenStreetMap are marked with the key `line`; Lena has 0 of them, and in another municipality this count is repeated before the comparison.

## Building block 2. Two circuits: we take the largest

We bring in the core. We show the console the folder `scripts` and import the module:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

How `parse_voltage` handles two circuits now:

```python
core.parse_voltage("30000;12000")
```

```
30.0
```

```python
core.parse_voltage("12000;30000")
```

```
12.0
```

The same line, the same two circuits, but in the second case we got 12 kV. The function takes the first value, because by the OpenStreetMap rule the largest is written first [4]. But the rule is followed by people, and if a mapper gets the order wrong, a 30 kV line goes into a lower class. It is safer not to rely on the order, and to take the largest.

We work out step by step how to do it:

```python
"12000;30000".split(";")
```

```
['12000', '30000']
```

`split(";")` cuts the text at the semicolon: we get a list of pieces.

```python
[int(part) for part in "12000;30000".split(";")]
```

```
[12000, 30000]
```

We turn each piece into a whole number: a list of numbers.

```python
max([int(part) for part in "12000;30000".split(";")])
```

```
30000
```

`max` takes the largest. The order no longer matters.

```text
"12000;30000" --split(";")--> ["12000", "30000"] --int()--> [12000, 30000] --max--> 30000 --/1000--> 30.0
```

Now we fix the core itself. We open `scripts/linereach_core.py` in the console editor (**Open Script…**), find the function `parse_voltage` and replace it entirely with the new one. Right after it we add a second function, `voltage_class`, which building block 4 explains. In the comment about sources at the top of the file, after the line about the `voltage` tag, we add a line about the source of the classes. We save the file (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux).

```python
# Voltage classes: BTN specification, class 0710 L, field TENSI_0710 (IGN).
```

```python
def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';'.
    The highest voltage is taken, in whatever order the parts are written.
    Stops with ValueError if a part is not a whole number of volts.
    """
    parts = voltage_tag.split(";")
    return max([int(part) for part in parts]) / 1000


def voltage_class(voltage_kv: float) -> str | None:
    """BTN voltage class (field TENSI_0710) of a voltage in kV.

    BTN specification, class 0710 L: 01 below 100 kV, 02 from 100 to 150 kV,
    03 220 kV, 04 400 kV. None for a voltage that fits no class.
    """
    if voltage_kv < 100:
        return "01"
    elif voltage_kv <= 150:
        return "02"
    elif voltage_kv == 220:
        return "03"
    elif voltage_kv == 400:
        return "04"
    else:
        return None
```

The file is saved, but the console does not know it:

```python
core.parse_voltage("12000;30000")
```

```
12.0
```

Still 12. Python read the module once, at `import`, and keeps the old version in memory. To make it read the file again, we need the familiar `importlib.reload`:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../linereach_lena/scripts/linereach_core.py'>
```

The path in the answer will be different on another computer. Now we check three tags:

```python
core.parse_voltage("12000;30000"), core.parse_voltage("30000;12000"), core.parse_voltage("220000")
```

```
(30.0, 30.0, 220.0)
```

30 kV in either order, and a line with one circuit works as before.

**In short:** `parse_voltage` now takes the largest of all the values in the tag; after editing the core file we reload the module with `importlib.reload(core)`.

## Building block 3. Unreadable text: find it and show it

What happens if the tag is not a number?

```python
core.parse_voltage("medium")
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../linereach_lena/scripts/linereach_core.py", line 76, in parse_voltage
    return max([int(part) for part in parts]) / 1000
                ^^^^^^^^^
ValueError: invalid literal for int() with base 10: 'medium'
```

The function stops: `int` cannot make a number out of the word `medium`. That is right. The core must not silently invent a voltage. But the code that calls the core for all the lines should not stop at the first such line: it should collect all the unreadable values and show them.

For this we have the familiar pair `try` and `except`: "try; if such-and-such an error happens, do this":

```python
unreadable = []
```

```python
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        try:
            core.parse_voltage(voltage_tag)
        except ValueError:
            unreadable.append(voltage_tag)
```

We paste the loop into the console as a whole; after the last line we press **Enter** once more, on an empty line.

| Line | What it does |
|---|---|
| `if voltage_tag:` | the tag is not empty; lines without a tag do not get here |
| `try:` | we try to carry out what follows |
| `core.parse_voltage(voltage_tag)` | turning the tag into kilovolts |
| `except ValueError:` | if the conversion stopped with `ValueError` |
| `unreadable.append(voltage_tag)` | we remember this tag and go on |

```python
unreadable
```

```
[]
```

An empty list: every tag in the OSM lines layer of Lena can be read. In another municipality the list may not be empty, and then we will see each such value.

**In short:** `try` / `except ValueError` catches the function stopping on one value and lets us go on; the unreadable tags are collected in a list.

## Building block 4. One language: the class code

The new core function `voltage_class` turns kilovolts into a BTN class code. It is the same rule as in the BTN table of classes [1], written with `if` and `elif`:

```text
voltage_kv < 100          -> "01"
voltage_kv <= 150         -> "02"     (from 100 to 150 kV)
voltage_kv == 220         -> "03"
voltage_kv == 400         -> "04"
anything else (e.g. 300)  -> None     (fits no class of BTN)
```

We check it on the voltages found in the OSM lines layer, and on one that is not in the BTN table:

```python
[core.voltage_class(kv) for kv in [3, 12, 45, 132, 220, 400, 300]]
```

```
['01', '01', '01', '02', '03', '04', None]
```

All as in the table, and 300 kV gets `None`: BTN has no such class, and we do not pretend it does.

Now we put the whole path from tag to class into one console function, `class_of_tag`. It is not in the core, because it decides what to do with empty and unreadable tags, and that is already work with the data of a layer:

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

| Answer | When |
|---|---|
| `"01"`…`"04"` | the voltage was read and falls into a BTN class |
| `"no tag"` | there is no tag |
| `"unreadable"` | there is a tag, but it cannot be read |
| `"other"` | the voltage was read, but falls into no BTN class |

```python
class_of_tag("132000"), class_of_tag(None), class_of_tag("medium"), class_of_tag("300000")
```

```
('02', 'no tag', 'unreadable', 'other')
```

All four cases. We count the OpenStreetMap lines by class:

```python
osm_line_classes = {}
```

```python
for feature in lines_osm.getFeatures():
    code = class_of_tag(feature["voltage"])
    osm_line_classes[code] = osm_line_classes.get(code, 0) + 1
```

```python
osm_line_classes
```

```
{'no tag': 39, '02': 8, '03': 5, '01': 75, '04': 5}
```

And the BTN lines, whose class is already there:

```python
btn_line_classes = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    btn_line_classes[code] = btn_line_classes.get(code, 0) + 1
```

```python
btn_line_classes
```

```
{'01': 43, '03': 3, '02': 6, '04': 5}
```

Both maps now speak the same language, except for 39 OpenStreetMap lines without a tag: their class is unknown, and we keep them as a separate group.

**In short:** `voltage_class` in the core turns kilovolts into a BTN class code; `class_of_tag` in the console goes the whole way from the text of the tag to the code and names the cases where there is no class.

## Building block 5. Distances by class

`native:pointsalonglines` places points every 5 metres [2]. Each point receives all the fields of its line, so a BTN point has `tensi_0710` and an OpenStreetMap point has `voltage`:

```python
points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_btn.fields().names()
```

```
['fid', 'id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta', 'distance', 'angle']
```

The field `tensi_0710` is there. To the fields of the line the tool added its own: `distance`, how many metres from the start of the line, and `angle`, the direction of the line at that point.

The same two functions as in the map comparison script: nearest distances through the spatial index, and the share within a limit:

```python
def nearest_distances(points_layer, lines_layer):
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances
```

```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

`nearest_distances` builds a catalogue of boxes around the lines and answers, for each point, with the distance to the nearest line; `share_within` answers with the share of distances not larger than the limit.

Distances in both directions:

```python
btn_to_osm = nearest_distances(points_btn, lines_osm)
```

```python
osm_to_btn = nearest_distances(points_osm, lines_btn)
```

And the classes of the points, in the same order in which the function went through the points:

```python
btn_codes = [point["tensi_0710"] for point in points_btn.getFeatures()]
```

```python
osm_codes = [class_of_tag(point["voltage"]) for point in points_osm.getFeatures()]
```

Now for each map we have two lists of the same length: distances and classes. The first distance belongs to the first point, and so does the first class. We check that the lengths match:

```python
len(btn_to_osm), len(btn_codes), len(osm_to_btn), len(osm_codes)
```

```
(44396, 44396, 46258, 46258)
```

```python
btn_codes[0], btn_to_osm[0]
```

```
('01', 33.10699808435468)
```

The first BTN point: class `01`, 33.1 metres to the nearest OpenStreetMap line.

Two lists are convenient to go through in pairs. `zip` does this: it takes one element from each list and puts them together into a pair, like the teeth of a zip:

```python
list(zip(btn_codes, btn_to_osm))[:2]
```

```
[('01', 33.10699808435468), ('01', 28.533175172674913)]
```

Now we sort the distances by class. The function:

```python
def split_by_class(distances, codes):
    groups = {}
    for distance, code in zip(distances, codes):
        if code not in groups:
            groups[code] = []
        groups[code].append(distance)
    return groups
```

| Line | What it does |
|---|---|
| `groups = {}` | a dictionary: class → list of distances of its points |
| `for distance, code in zip(distances, codes):` | we go in pairs: the distance of a point and its class |
| `if code not in groups:` | the dictionary does not have this class yet |
| `groups[code] = []` | we create an empty list for it |
| `groups[code].append(distance)` | we put the distance into the list of its class |

```python
btn_groups = split_by_class(btn_to_osm, btn_codes)
```

```python
sorted(btn_groups)
```

```
['01', '02', '03', '04']
```

Four classes. We print the shares:

```python
for code in sorted(btn_groups):
    km = len(btn_groups[code]) * 5 / 1000
    print(f"BTN -> OSM  class {code:10} {km:6.1f} km   within 5 m {share_within(btn_groups[code], 5):.1%}   within 10 m {share_within(btn_groups[code], 10):.1%}")
```

```
BTN -> OSM  class 01          127.0 km   within 5 m 74.4%   within 10 m 78.0%
BTN -> OSM  class 02            4.8 km   within 5 m 80.4%   within 10 m 89.7%
BTN -> OSM  class 03           32.0 km   within 5 m 93.9%   within 10 m 98.6%
BTN -> OSM  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
```

`{km:6.1f}` is a number 6 characters wide with one decimal place, so that the kilometres line up in a neat column.

And in the other direction:

```python
osm_groups = split_by_class(osm_to_btn, osm_codes)
```

```python
for code in sorted(osm_groups):
    km = len(osm_groups[code]) * 5 / 1000
    print(f"OSM -> BTN  class {code:10} {km:6.1f} km   within 5 m {share_within(osm_groups[code], 5):.1%}   within 10 m {share_within(osm_groups[code], 10):.1%}")
```

```
OSM -> BTN  class 01          116.6 km   within 5 m 76.2%   within 10 m 80.4%
OSM -> BTN  class 02            2.7 km   within 5 m 69.0%   within 10 m 86.4%
OSM -> BTN  class 03           31.6 km   within 5 m 94.3%   within 10 m 98.8%
OSM -> BTN  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
OSM -> BTN  class no tag       22.2 km   within 5 m 40.3%   within 10 m 44.7%
```

We bring it together:

| Class | BTN → OSM, ≤ 10 m | OSM → BTN, ≤ 10 m | BTN length | OSM length |
|---|---|---|---|---|
| 01, below 100 kV | 78.0% | 80.4% | 127.0 km | 116.6 km |
| 02, 100–150 kV | 89.7% | 86.4% | 4.8 km | 2.7 km |
| 03, 220 kV | 98.6% | 98.8% | 32.0 km | 31.6 km |
| 04, 400 kV | 99.6% | 99.6% | 58.1 km | 58.1 km |
| no tag | — | 44.7% | — | 22.2 km |

What we see:

- **The 220 and 400 kV transmission lines are almost identical on the two maps**: 98.6–99.6% within 10 metres in both directions, and the lengths almost match.
- **The lines below 100 kV disagree**: 78–80%. And they are more than half of the total length, and they are the lines that run past the villages.
- **The OpenStreetMap lines without a voltage tag agree with BTN worst of all**: 44.7%. More than half of their length is not on BTN. What these lines are, the numbers cannot tell; it is a question for a check on the orthophoto.
- **Class 02 is small**: 4.8 and 2.7 km. On such lengths the share changes with a single line, and it should not be read as a pattern.

And one caveat about this table. We counted a match if any line of the other map was nearby, whatever its class. Where a 30 kV line runs in the same corridor as a 400 kV line, a point of the 30 kV line on one map may find a match in the 400 kV line on the other, although its own 30 kV line is not there. So the agreement for class 01 may be overstated. By how much, we have not counted for Lena; how to check it is explained in the section "Your data".

The overall 86.9% was made up of very different parts. For transmission lines the maps are interchangeable, for distribution lines they are not. These are exploratory numbers for Lena: under the plan of the LineReach study they do not count as proof [5].

**In short:** `zip` goes through two lists in pairs; `split_by_class` sorts the distances by the class of their points; the agreement of the maps depends strongly on the class.

## Checking the result a second way

**Not one point lost.** The sum of the points over all classes must equal the number of all the points:

```python
sum(len(btn_groups[code]) for code in btn_groups) == len(btn_to_osm)
```

```
True
```

**The length of a class from the lines themselves.** By points, BTN class 01 is 127.0 km. We count the same from the lines, without points:

```python
btn_km = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    btn_km[code] = btn_km.get(code, 0) + feature.geometry().length() / 1000
```

```python
{code: round(btn_km[code], 1) for code in sorted(btn_km)}
```

```
{'01': 126.9, '02': 4.8, '03': 32.0, '04': 58.1}
```

126.9 against 127.0 km; the other classes match to the tenth. The difference builds up at the ends of the lines: by points, each of the 43 lines of class 01 gets its length to within one 5-metre step.

## Into the map comparison script

We add a section by class to the map comparison script `scripts/05_06_compare_lines.py`. What changes:

- **The core is brought in:** `import linereach_core as core`. The script lies in the same folder `scripts` as the core, so the script does not need the line with `sys.path`.
- **Two functions:** `class_of_tag` and `split_by_class`, the same as in the console, with type hints and a description.
- **Classes of the points:** the dictionary `codes`, a list of classes for the BTN points and for the OpenStreetMap points.
- **A new printing section:** for BTN → OSM and OSM → BTN, one line per class.

We open the map comparison script in the editor and bring it to this form (the new parts are the functions after `share_within`, the dictionary `codes` and the last loop):

```python
# Do the three maps of power lines agree? For each map, the share of its length
# that has a line of another map within 5 m and within 10 m, inside the 1 km zone;
# for BTN and OpenStreetMap also by voltage class.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers lines_btn, lines_osm and lines_ideas in the project.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core


def nearest_distances(points_layer: QgsVectorLayer, lines_layer: QgsVectorLayer) -> list[float]:
    """Distance in metres from every point of points_layer to the nearest line of lines_layer."""
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances


def share_within(distances: list[float], limit: float) -> float:
    """Share of the distances that are not larger than limit."""
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)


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


def split_by_class(distances: list[float], codes: list[str]) -> dict[str, list[float]]:
    """The distances grouped by the class of their point; both lists in the same order."""
    groups = {}
    for distance, code in zip(distances, codes):
        if code not in groups:
            groups[code] = []
        groups[code].append(distance)
    return groups


# Take the data
layer_names = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
step_m = 5                  # one point every 5 m of line: each point stands for 5 m
tolerances_m = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
target_crs = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(layer_names[name])
    if not found:
        raise ValueError(f"the project has no layer {layer_names[name]}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{layer_names[name]} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]

# Calculate
points = {}
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {
        "INPUT": layers[name],
        "DISTANCE": step_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    km = sum(feature.geometry().length() for feature in layers[name].getFeatures()) / 1000
    print(f"{name}: {layers[name].featureCount()} lines, {km:.1f} km, {points[name].featureCount()} points")

results = {}
for name in layers:
    for other in layers:
        if name != other:
            results[f"{name} -> {other}"] = nearest_distances(points[name], layers[other])

# Check the result
for key in results:
    name = key.split(" -> ")[0]
    if len(results[key]) != points[name].featureCount():
        raise ValueError(f"{key}: {len(results[key])} distances for {points[name].featureCount()} points")

codes = {
    "BTN": [point["tensi_0710"] for point in points["BTN"].getFeatures()],
    "OSM": [class_of_tag(point["voltage"]) for point in points["OSM"].getFeatures()],
}

print("share of the length of the first map that has a line of the second map nearby:")
for key in results:
    shares = [share_within(results[key], limit) for limit in tolerances_m]
    far_km = len([d for d in results[key] if d > max(tolerances_m)]) * step_m / 1000
    print(f"  {key:14} within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}   beyond {max(tolerances_m)} m {far_km:.1f} km")

print("by voltage class (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
for name, other in [("BTN", "OSM"), ("OSM", "BTN")]:
    groups = split_by_class(results[f"{name} -> {other}"], codes[name])
    for code in sorted(groups):
        shares = [share_within(groups[code], limit) for limit in tolerances_m]
        km = len(groups[code]) * step_m / 1000
        print(f"  {name} -> {other}  class {code:10} {km:6.1f} km   within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}")
```

What is new in the script, line by line:

| Line | What it does |
|---|---|
| `import linereach_core as core` | we bring in the core, which now has `voltage_class` |
| `def class_of_tag(...) -> str:` | the function receives the text of the tag or `None` and always answers with text |
| `codes = {"BTN": [...], "OSM": [...]}` | the classes of the points of each map, in the order the points come in |
| `for name, other in [("BTN", "OSM"), ("OSM", "BTN")]:` | we count by class only for the two maps that have classes; IDEAS has no voltage |
| `groups = split_by_class(results[...], codes[name])` | the distances of the given direction, sorted by the class of their points |

We save (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**. After a while:

```
BTN: 57 lines, 221.8 km, 44396 points
OSM: 132 lines, 231.0 km, 46258 points
IDEAS: 381 lines, 252.5 km, 50693 points
share of the length of the first map that has a line of the second map nearby:
  BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%   beyond 10 m 29.1 km
  BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%   beyond 10 m 40.0 km
  OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%   beyond 10 m 36.1 km
  OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%   beyond 10 m 51.8 km
  IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%   beyond 10 m 69.5 km
  IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%   beyond 10 m 73.8 km
by voltage class (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  BTN -> OSM  class 01          127.0 km   within 5 m 74.4%   within 10 m 78.0%
  BTN -> OSM  class 02            4.8 km   within 5 m 80.4%   within 10 m 89.7%
  BTN -> OSM  class 03           32.0 km   within 5 m 93.9%   within 10 m 98.6%
  BTN -> OSM  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
  OSM -> BTN  class 01          116.6 km   within 5 m 76.2%   within 10 m 80.4%
  OSM -> BTN  class 02            2.7 km   within 5 m 69.0%   within 10 m 86.4%
  OSM -> BTN  class 03           31.6 km   within 5 m 94.3%   within 10 m 98.8%
  OSM -> BTN  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
  OSM -> BTN  class no tag       22.2 km   within 5 m 40.3%   within 10 m 44.7%
```

The first part is the same as before; the second is what we counted today in the console.

## Did you know

The same towers can carry several circuits of different voltages. OpenStreetMap records their voltages in one tag, separated by semicolons [4], and in our layer we can see that mappers also write the number of circuits under a separate key: line number 2 has `"circuits"=>"1"` in `other_tags`. In BTN, on the other hand, one line has one class code. So "one line" on the two maps is not always the same thing: where OpenStreetMap has the tag `"30000;12000"`, the towers carry two circuits, but such a line has one class, that of the highest voltage.

## Programmer's secrets

**We do not rely on the order when we can do without it.** The rule "largest first" is followed by people, while `max` is followed by Python. Code that takes the largest itself does not make a mistake, even when the mapper did.

**The core stops, the caller decides.** `parse_voltage` honestly stops on the word `medium`. The decision "do not stop, collect them in a list" is taken by the code that goes through the whole layer, with `try` / `except`. That way the rule stays strict and the report stays complete.

**Before `zip`, the lengths of both lists.** `zip` silently stops at the end of the shorter list. If the lists differ in length, part of the data disappears without any error. So before `zip`, `len` of both.

**After editing a module, `reload`.** The console keeps in memory the version of the module it read at `import`. Until `importlib.reload` has been run, an edit in the file has no effect on the console.

## New terms

| Term | What it means |
|---|---|
| voltage class | a group of lines by voltage; in BTN, the codes 01–04 |
| circuit (of a line) | one three-phase line on towers; the same towers can carry several |
| busbar, bay (`line=busbar`, `line=bay`) | wires inside a substation, not lines between towers |
| `zip(list1, list2)` | go through two lists in pairs: first with first, second with second |
| `getFeature(number)` | a feature of a layer by its number |
| `text in other_text` | whether the first text is inside the second: `True` or `False` |

## If something goes wrong

**After editing the core, `parse_voltage("12000;30000")` still answers `12.0`.** The console is working with the old version of the module. We run `import importlib` and `importlib.reload(core)`. If it is still `12.0` after that, the core file has not been saved: we save it in the editor (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and repeat `importlib.reload(core)`.

**`ValueError: invalid literal for int() with base 10: 'medium'`** when calling `core.parse_voltage`. The tag is not a number. This is not an error in the core but a signal: such a tag has to be shown in the report. We call the core inside `try` / `except ValueError`, as in building block 3.

**Fewer classes than expected, and no error.** If the lists of distances and classes differ in length, `zip` takes as many pairs as there are elements in the shorter one:

```python
len(list(zip([1, 2, 3], ["a", "b"])))
```

```
2
```

The third element disappeared silently. Before `zip` we check the lengths: `len(btn_to_osm), len(btn_codes)`.

## Your data

The map comparison script by class works for any municipality, as long as the project has the three lines layers. On your own data, look at three things.

**Unreadable tags.** Run the loop from building block 3 on your own OSM lines layer. If the list `unreadable` is not empty, these are values that mappers did not write by the rule. Each is worth opening on the OpenStreetMap map to understand what was meant.

**False matches in shared corridors.** We counted a match if any line of the other map was nearby, whatever its class. But where a 30 kV line runs in the same corridor as a 400 kV line, a point of the 30 kV line on one map may find a match in the 400 kV line on the other, although its own 30 kV line is not there. That makes the agreement for class 01 too high. To check this, count a match only if the class of the nearest line is the same as the class of the point: for this the index is built separately on the lines of each class. If the shares have hardly changed, there are few shared corridors in your territory.

**Substation wires.** Run the count from building block 1 on your own OSM lines layer. If the answer is not zero, remove such lines before the comparison. The tool `native:extractbyexpression` does this, the same one the OSM lines script uses to select lines by their tags. The condition reads: the value of the key `line` is neither `busbar` nor `bay`; `NOT IN` means "not in this list", and `coalesce` gives empty text to the lines that have no key `line`, so that they stay in the selection:

```python
without_substations = processing.run("native:extractbyexpression", {"INPUT": lines_osm, "EXPRESSION": """coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ('busbar', 'bay')""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
without_substations.featureCount(), lines_osm.featureCount()
```

```
(132, 132)
```

In Lena the two numbers are equal: there is nothing to remove. On your own data the difference between them is the number of substation wires; that is the number given in the report. The comparison is then calculated without them: in the cells of building block 5, `without_substations` is taken instead of the layer `lines_osm`. For the map comparison script to calculate the same way, the same condition is added to the selection expression in the OSM lines script, next to the condition on `location=underground`.

## Three questions to think about

1. Why change `parse_voltage` if in Lena the only tag with two circuits, `"30000;12000"`, is written by the rule and the function already gave 30 kV?

:::{dropdown} Answer
The tool will count 78 municipalities, and the rule "largest first" is followed by people. If somewhere a mapper writes `"12000;30000"`, the old function will silently put a 30 kV line at 12 kV. The new one takes the largest, and the order does not matter.
:::

2. Why does `voltage_class(300)` answer `None` and not `"04"`?

:::{dropdown} Answer
BTN has no class for 300 kV: classes 01–04 are below 100, 100–150, 220 and 400 kV. Putting 300 kV with 400 would mean inventing a rule that is not in the source. `None` honestly says "no class", and such a line goes into the group `other`, which is visible in the report.
:::

3. The overall agreement BTN → OSM is 86.9% within 10 metres. Can we say that the lines near the villages agree by 87% on the two maps?

:::{dropdown} Answer
No. The lines near the villages are mostly class 01, below 100 kV, and their agreement is 78.0%. The overall number is raised by the 220 and 400 kV transmission lines, which are at almost 100%. A number for all the lines at once hides that for distribution lines the maps disagree noticeably more.
:::

## Three exercises

1. Print, for each BTN class, the share of distances to OpenStreetMap within 25 metres.

:::{dropdown} Answer
```python
for code in sorted(btn_groups):
    print(f"class {code}: within 25 m {share_within(btn_groups[code], 25):.1%}")
```

```
class 01: within 25 m 81.2%
class 02: within 25 m 94.4%
class 03: within 25 m 100.0%
class 04: within 25 m 100.0%
```

For 220 and 400 kV every point finds a match within 25 metres. For class 01, even at 25 metres almost a fifth of the length is left without a match.
:::

2. Build a spatial index on the OSM lines layer with stored geometries, find the OpenStreetMap line nearest to the first BTN point and compare its class with the class of the point itself.

:::{dropdown} Answer
```python
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

```python
first_point = next(points_btn.getFeatures())
```

```python
index_osm.nearestNeighbor(first_point.geometry(), 1)
```

```
[5]
```

```python
class_of_tag(lines_osm.getFeature(index_osm.nearestNeighbor(first_point.geometry(), 1)[0])["voltage"]), first_point["tensi_0710"]
```

```
('01', '01')
```

The nearest OpenStreetMap line is number 5, class 01, like the BTN line of this point.
:::

3. Count with a dictionary how many OpenStreetMap lines have each value of the field `power`.

:::{dropdown} Answer
```python
power_counts = {}
```

```python
for feature in lines_osm.getFeatures():
    power_counts[feature["power"]] = power_counts.get(feature["power"], 0) + 1
```

```python
power_counts
```

```
{'line': 65, 'minor_line': 67}
```
:::

## Notes and sources

1. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN)… Especificaciones": class 0710 L "Línea eléctrica", codes of the field `TENSI_0710`, pp. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 13.12.2026).
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Points along geometry. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> (accessed 17.12.2026).
3. OpenStreetMap Wiki, "Key:line": `line=busbar`, `line=bay`. <https://wiki.openstreetmap.org/wiki/Key:line> (accessed 17.12.2026).
4. OpenStreetMap Wiki, "Key:voltage": volts, several values separated by semicolons, the largest first. <https://wiki.openstreetmap.org/wiki/Key:voltage> (accessed 14.12.2026).
5. LineReach study, registration on OSF (the record is dated 7 December 2026): analysis plan, sections 8.3, 10 and 11; registration log `docs/OSF-LOG.md` in the LineReach repository, entry of 16 December 2026 on excluding `line=busbar` and `line=bay`. <https://doi.org/10.17605/OSF.IO/2CF6X> ; <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
6. The code answers were obtained by us on 17.12.2026 in QGIS 4.4.0 (macOS) on the layers of the lines file: BTN release of 26.06.2026 and the OpenStreetMap extract with data up to 13.12.2026. The cells added later were run in the same place on 27.12.2026.
