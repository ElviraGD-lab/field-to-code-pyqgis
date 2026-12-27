---
title: "What QGIS objects are made of"
---

## Where we left off

The core reads the bands file and checks it against the band rule: line by line, with the exact address of any error. Each band is now stored as a dictionary:

```python
{"band": 1, "from_m": 0.0, "to_m": 10.0, "label": "under or beside the conductors"}
```

Today we need five files and folders. There will be no new files:

| File or folder | What we call it | What it is |
|---|---|---|
| `linereach_lena` | **workspace** | the QGIS project, data and trials for Lena |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace |
| `scripts/linereach_core.py` | **core** | a module: the settings and functions of LineReach; it prints nothing itself |
| `scripts/check_core.py` | **check script** | imports the core, calculates on the test numbers and prints 27 lines, among them `bands as worked out by hand: True` |
| `config/distance_bands.csv` in the tool folder `linereach` | **bands file** | a settings file: the boundaries and labels of the five distance bands |

## Preparation: does the check script work?

The whole lesson is a rebuild of the core, and we will check it by the answers not changing. So first we make sure that everything works now.

We open the QGIS project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). We press **Show Editor**, open the check script `scripts/check_core.py` and press **Run Script**. At the bottom 27 lines should appear. The first is `bands file: distance_bands.csv, 5 bands`, the last `tertiary road, 2.4 km at 80 km/h -> 1.8 min`, and somewhere in the middle `bands as worked out by hand: True`. We note these lines or copy them into a text file: at the end of the lesson we will compare against them.

**If the script stopped with an error or there are fewer lines**, we do not fix anything piece by piece. In the book's repository, in the folder `code/ch03`, both files lie in the state they should be in at the start of this work: the core, `03_08_linereach_core.py`, and the check script, `03_08_check_core.py` [8]. We copy their text into our own `linereach_core.py` and `check_core.py`, save, and come back to this step. The texts in "Into the file" below will not do here: in them the work of this lesson is already done. If the error says there is no file `distance_bands.csv`, we create it in the tool folder `linereach/config/`. It has six lines, with no spaces after the commas:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

## What we want to know

The dictionary serves us well, but it has two weaknesses.

The first is that the column names are written as strings. If in one place we write `band["to_m"]` and in another `band["to-m"]`, Python will not know about it until the moment that line runs. Then it stops with a `KeyError`, perhaps on someone else's municipality and half an hour into the calculation.

The second is that the band rule lives apart from the band itself. What a band is, we know from the dictionary. But how to decide whether a distance falls into it is known to the function `band_for_distance`, somewhere else in the core. The data and the rule about them are separated.

Today we make our own **class**, `DistanceBand`. It is a template from which Python will make bands: with columns declared in advance, and with the rule "does the distance fall into this band" inside. And along the way we will understand why everything in QGIS is written with dots and brackets, like `QgsProject.instance().homePath()`: the project and every layer in QGIS are also made from a class.

The check of the lesson:
- the check script prints the same 27 lines as before the rebuild;
- a band from the bands file shows itself in full in the console: `DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')`.

## The picture of the lesson: the printed form of a field book

We recall the field book for levelling. The printer prints a form: the columns "station", "backsight", "foresight", and at the bottom the rule for working out the height difference. There is one form. The sheets filled in on it number in the hundreds, and each has its own numbers.

A class is the form. An object, or **instance**, is a filled-in sheet. The columns of the form are called **attributes** in Python, and the rules printed on the form are called **methods**. A method works with the numbers of its own sheet: the height difference on sheet 12 is worked out from the readings of sheet 12, not 13.

A dictionary is a blank sheet on which we write the column names by hand every time. A mistake in a column name is noticed only when the calculation starts. On a form the columns are printed in advance, and it is hard to write something into the wrong column.

One word here is easy to confuse. In QGIS, "attributes" also means the values in a layer's attribute table: the fields of the features on the map. That is something else. Today an attribute is a column of our form, `first.from_m`.

Then building block by building block: first the form by hand (`class` and `__init__`), then a rule on the form (a method), then the same thing shorter (`@dataclass`), and at the end the same forms inside QGIS.

## Building block 1. The form: `class` and `__init__`

Everything in this and the next two building blocks we type in the console. A block of several lines we paste in whole and press **Enter** once more on an empty line: that is how the console knows the block is finished.

```python
class DistanceBand:
    def __init__(self, band, from_m, to_m, label):
        self.band = band
        self.from_m = from_m
        self.to_m = to_m
        self.label = label
```

The console answers nothing: we have only printed the form. We go through it line by line.

| Line | What it means |
|---|---|
| `class DistanceBand:` | we declare a class named `DistanceBand`; class names are usually written with a capital letter for each word, without underscores |
| `def __init__(self, band, from_m, to_m, label):` | a function inside the class that Python calls itself when it fills in a new sheet; two underscores on each side are a sign that the name is special and Python itself calls it |
| `self` | the sheet being filled in; Python itself passes it as the first parameter |
| `self.band = band` | into the column `band` of this sheet we write what was passed |

Now we fill in a sheet. We call the class like a function, and Python creates an empty object, calls `__init__` and passes this object as `self`:

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

The columns of the sheet are read with a dot:

```python
first.from_m
```

```
0.0
```

```python
first.label
```

```
'under or beside the conductors'
```

What has `first` become?

```python
type(first)
```

```
<class '__console__.DistanceBand'>
```

It is an object of the class `DistanceBand`. `__console__` is the name of the namespace in which the console's names live [4]. A class from a module would be named after the module.

A second sheet from the same form, for the last band, which has no upper boundary:

```python
last = DistanceBand(5, 100.0, None, "beyond 100 m")
```

```python
print(last.to_m)
```

```
None
```

```python
first.from_m, last.from_m
```

```
(0.0, 100.0)
```

One form, different sheets, and each has its own numbers.

And now the thing all this was for. We ask for a column that is not on the form:

```python
first.colour
```

```
AttributeError: 'DistanceBand' object has no attribute 'colour'
```

Or we try to fill in a sheet only partly:

```python
DistanceBand(1, 0.0, 10.0)
```

```
TypeError: DistanceBand.__init__() missing 1 required positional argument: 'label'
```

Python stopped at the filling-in itself and named the missing column. A dictionary without a label would have been created quietly.

## Building block 2. A rule on the form: a method

A method is a function written inside a class. As its first parameter it receives `self`, that is, its own sheet, and so it sees that sheet's columns. We add the band rule to the form: the lower boundary belongs, the upper one does not, and the last band has no upper boundary at all.

In the console a class cannot be extended bit by bit, so we type it again in full, with the method, and fill in the two sheets again. In the console we put no empty line between `__init__` and `contains`: at an empty line the console decides that the block is finished, and the method would end up outside the class. In a script file an empty line between methods is usual and does no harm.

```python
class DistanceBand:
    def __init__(self, band, from_m, to_m, label):
        self.band = band
        self.from_m = from_m
        self.to_m = to_m
        self.label = label
    def contains(self, distance_m):
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)
```

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```python
last = DistanceBand(5, 100.0, None, "beyond 100 m")
```

We ask a sheet whether a distance falls into it:

```python
first.contains(4.2)
```

```
True
```

```python
first.contains(10.0)
```

```
False
```

10 metres is the upper boundary of the first band, and it does not belong to the band. The rule holds.

```python
last.contains(250.0)
```

```
True
```

In the call `first.contains(4.2)` we passed one number, but the method has two parameters. The second, `self`, Python passed itself: it is `first`. Here is the same call written out in full:

```python
DistanceBand.contains(first, 4.2)
```

```
True
```

It is not usually written this way, but this way we see what really happens: the rule of the form, applied to the sheet `first`.

Our form still has two inconveniences. We show the whole sheet:

```python
print(first)
```

```
<__console__.DistanceBand object at 0x133937ad0>
```

Python does not know how we would like to see a band, so it shows the class and the address of the object in memory. The number after `at` is different on every computer and changes with every run.

And comparison:

```python
first == DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```
False
```

The numbers are the same, but the answer is `False`. Python compared not the numbers but whether it is one and the same object. These are two different sheets, even if filled in the same way.

The form can be taught to show itself and to compare by its numbers by writing two more special methods. But there is a shorter way.

## Building block 3. A shorter form: `@dataclass`

There are very many classes that mainly store numbers. So Python has the module `dataclasses`. It writes `__init__` itself, and can show an object and compare objects by their columns [3]. We import it:

```python
from dataclasses import dataclass
```

And we print the form again. As before, we paste the block whole and with no empty lines inside.

```python
@dataclass
class DistanceBand:
    band: int
    from_m: float
    to_m: float | None
    label: str
    def contains(self, distance_m: float) -> bool:
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)
```

What has changed:

| Line | What it means |
|---|---|
| `@dataclass` | a **decorator**: a line above the class that hands the class to the function `dataclass`, which writes `__init__` and two more special methods into it |
| `band: int` | a column of the form and its type; from these lines `dataclass` builds `__init__` with the parameters in the same order |
| `to_m: float \| None` | a column of type "number or `None`" – like the type hints of functions |
| `def contains(...)` | the method is written just as before |

The types here are a hint for a person and for the editor; Python does not check them when filling in [3]. We still check the numbers ourselves when accepting the bands file.

The same experiments:

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```python
print(first)
```

```
DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')
```

```python
first == DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```
True
```

```python
first.contains(10.0)
```

```
False
```

Now a sheet shows all its columns with their names, compares by numbers, and the band rule is in place. The columns can also be passed by name, like keyword arguments of a function. A long call then reads without a hint:

```python
DistanceBand(band=5, from_m=100.0, to_m=None, label="beyond 100 m")
```

```
DistanceBand(band=5, from_m=100.0, to_m=None, label='beyond 100 m')
```

## Building block 4. The same forms inside QGIS

Every day we already work with objects made from other people's forms. We look at them with the same eyes.

```python
project = QgsProject.instance()
```

```python
type(project)
```

```
<class 'qgis._core.QgsProject'>
```

`QgsProject` is a class, and our project is its object. The class is written in C++, and Python reaches it through the module `qgis._core` [5]. There is only one project open in QGIS, so we do not fill in the sheet ourselves but take the single ready one: the method `instance()` returns exactly that [5].

We already know a method of the project:

```python
project.homePath()
```

```
'/Users/<name>/linereach_lena'
```

The path to the workspace is different on every computer. On Windows it starts with a drive letter, for example `C:/Users/...`.

But a layer we create ourselves, by calling the class, as we called `DistanceBand(...)`. We take a layer that lives only in memory, with no file at all: points in our coordinate reference system EPSG:25830 [7].

```python
layer = QgsVectorLayer("Point?crs=EPSG:25830", "test points", "memory")
```

Three parameters, like three columns of a form: what kind of layer and where its data are, the name of the layer in QGIS, and the **provider**, that is, who reads the data (`memory`).

```python
type(layer)
```

```
<class 'qgis._core.QgsVectorLayer'>
```

```python
layer.isValid()
```

```
True
```

```python
layer.name()
```

```
'test points'
```

```python
layer.crs().authid()
```

```
'EPSG:25830'
```

```python
layer.featureCount()
```

```
0
```

The layer has been created, it has our name and our coordinate reference system, and it holds no features yet. We look at the brackets. For our band, `first.label` is a column, without brackets. For the layer, `layer.name()` is a method, with brackets [6]. In PyQGIS nearly everything we ask an object for is a method. If we forget the brackets, we get not the name but the method itself:

```python
layer.name
```

```
<built-in method name of QgsVectorLayer object at 0x13384b110>
```

`layer.crs().authid()` is two steps: the method `crs()` returns a coordinate reference system object, and that object has its own method `authid()`.

Which form an object was made from can be checked with the function `isinstance`:

```python
isinstance(layer, QgsVectorLayer)
```

```
True
```

```python
isinstance(first, QgsVectorLayer)
```

```
False
```

```python
isinstance(first, DistanceBand)
```

```
True
```

And here is the answer to the question of the lesson. A layer, a project, a coordinate reference system in QGIS are objects of classes. `QgsVectorLayer(...)` fills in a new sheet, the dot opens the columns and methods of the sheet, and the API documentation describes the form: which columns and rules are printed on it.

## Into the file

### The core

We move the class into the core. We open the core `scripts/linereach_core.py` in the console editor and change five things.

1. **The module description:** "settings and functions" → "settings, a class and functions".
2. **The imports:** as the first line we add `from dataclasses import dataclass`.
3. **The class `DistanceBand`** goes after the dictionary of speeds, before the first function. In the core the class and the method have descriptions (docstrings), like functions.
4. **`read_bands`** now collects not dictionaries but `DistanceBand` objects, by column name. The acceptance is the same, only the columns are read with a dot: `band.from_m` instead of `band["from_m"]`. The type hint of the answer: `list[DistanceBand]`.
5. **`band_for_distance`** no longer repeats the band rule but asks the band: `band.contains(distance_m)`. The rule is now written in one place, in the class.

If the core has its own function `is_near` from an exercise, we keep it. The whole core:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings, a class and functions, and prints nothing.
Scripts use it with "import linereach_core as core".
"""

from dataclasses import dataclass
from pathlib import Path
import csv

# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: read from the LineReach settings file config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

# Settings
road_speeds_kmh = {
    "motorway": 90,
    "motorway_link": 90,
    "trunk": 90,
    "trunk_link": 90,
    "primary": 80,
    "primary_link": 80,
    "secondary": 80,
    "secondary_link": 80,
    "tertiary": 80,
    "tertiary_link": 80,
    "unclassified": 80,
    "road": 80,
    "residential": 50,
    "track": 30,
    "living_street": 20,
    "service": 20,
}


@dataclass
class DistanceBand:
    """One distance band of the bands file.

    A band includes its lower boundary and excludes its upper one;
    to_m is None for the last band, which has no upper boundary.
    """
    band: int
    from_m: float
    to_m: float | None
    label: str

    def contains(self, distance_m: float) -> bool:
        """True if the distance falls into this band."""
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)


def strip_width(d_el: float, d_add: float = 3.3, strip_min: float = 5.0) -> float:
    """Width of the strip beside the outer conductor where buildings are not allowed, in metres.

    ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.
    """
    return max(d_add + d_el, strip_min)


def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';', the highest first.
    """
    first_part = voltage_tag.split(";")[0]
    return int(first_part) / 1000


def to_number(text: str, where: str) -> float | None:
    """A number read from a settings file; None if the cell is empty.

    Stops with a clear message if the cell holds something that is not a number.
    """
    text = text.strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"{where}: '{text}' is not a number") from None


def read_bands(path: Path) -> list[DistanceBand]:
    """Distance bands from config/distance_bands.csv, checked before use.

    One DistanceBand per line of the file.
    Stops with a clear message if the file breaks the band rule.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_m", "to_m", "label"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        bands = []
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band_number = to_number(row["band"], where)
            if band_number is None:
                raise ValueError(f"{where}: band is empty")
            bands.append(DistanceBand(
                band=int(band_number),
                from_m=to_number(row["from_m"], where),
                to_m=to_number(row["to_m"], where),
                label=row["label"].strip(),
            ))

    if not bands:
        raise ValueError(f"{path.name}: no bands")
    for number, band in enumerate(bands, start=1):
        where = f"{path.name}, band {band.band}"
        if band.band != number:
            raise ValueError(f"{where}: bands must be numbered 1, 2, 3... in order")
        if band.from_m is None:
            raise ValueError(f"{where}: from_m is empty")
        if number == 1 and band.from_m != 0:
            raise ValueError(f"{where}: the first band must start at 0 m")
        if number > 1 and band.from_m != bands[number - 2].to_m:
            raise ValueError(f"{where}: starts at {band.from_m} m, but the band before ends at {bands[number - 2].to_m} m")
        if number < len(bands) and band.to_m is None:
            raise ValueError(f"{where}: only the last band may have no upper boundary")
        if band.to_m is not None and band.to_m <= band.from_m:
            raise ValueError(f"{where}: to_m must be greater than from_m")
    return bands


def band_for_distance(distance_m: float, bands: list[DistanceBand]) -> int | None:
    """Distance band of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    for band in bands:
        if band.contains(distance_m):
            return band.band
    return None                           # no band: check the band boundaries


def count_by_band(building_bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in building_bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60
```

In `read_bands` the columns of a line of the file are still read with square brackets (`row["from_m"]`). That is as it should be: `row` is a dictionary given by the module `csv`, not our band.

### The check script

In the check script four lines change: the ones where it read the columns of a band in the dictionary way. Now it is `band.to_m`, `band.band`, `band.from_m`, `band.label`. The whole check script:

```python
# Check the LineReach core on test data.
# Run it from the Python Console editor (Run Script) after saving it,
# with the project linereach_lena.qgz open.

import importlib
from pathlib import Path

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
project_folder = Path(QgsProject.instance().homePath())          # .../linereach_lena
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
bands = core.read_bands(bands_file)

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


# Check the input
print(f"bands file: {bands_file.name}, {len(bands)} bands")
for band in bands:
    if band.to_m is None:
        print(f"band {band.band}: from {band.from_m} m and more, {band.label}")
    else:
        print(f"band {band.band}: from {band.from_m} m to {band.to_m} m, {band.label}")
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = core.strip_width(d_el_20kv)
strip_220kv = core.strip_width(d_el_220kv)
strip_400kv = core.strip_width(d_el_400kv)

voltage_kv = core.parse_voltage(voltage_tag)

building_bands = []               # one band per building, in the same order
for distance_m in distances_m:
    band = core.band_for_distance(distance_m, bands)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    building_bands.append(band)

near_count = sum([band is not None and band <= 2 for band in building_bands])
band_counts = core.count_by_band(building_bands)
band_labels = {}                  # band number -> label, from the settings file
for band in bands:
    band_labels[band.band] = band.label

speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = core.segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(building_bands)
print(f"bands as worked out by hand: {building_bands == expected_bands}")
print(f"{near_count} of {len(building_bands)} buildings are closer than 25 m")

print(band_counts)
for band_number in band_labels:
    print(f"band {band_number} ({band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in band_labels])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

## Running it

The QGIS project `linereach_lena.qgz` has to be open. We save both files, the core and the check script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux). We open the check script in the editor and press **Run Script**:

```
bands file: distance_bands.csv, 5 bands
band 1: from 0.0 m to 10.0 m, under or beside the conductors
band 2: from 10.0 m to 25.0 m, very close
band 3: from 25.0 m to 50.0 m, close
band 4: from 50.0 m to 100.0 m, near
band 5: from 100.0 m and more, beyond 100 m
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
distance 10.0 m -> band 2
distance 24.9 m -> band 2
distance 25.0 m -> band 3
distance 99.99 m -> band 4
distance 100.0 m -> band 5
distance 250.0 m -> band 5
strip: 20 kV 5.0 m, 220 kV 5.0 m, 400 kV 6.1 m
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 5, 5]
bands as worked out by hand: True
3 of 7 buildings are closer than 25 m
{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 0 without a band, 7 distances
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

Now that the core is in memory, we look at the bands from the bands file in the console. If QGIS has been restarted in the meantime and the console does not know `core`, we first run the check script (**Run Script**): it imports the core. The line with `bands` is long, but it fits in a single cell as a whole:

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
bands[0]
```

```
DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')
```

```python
bands[4]
```

```
DistanceBand(band=5, from_m=100.0, to_m=None, label='beyond 100 m')
```

```python
type(bands[0])
```

```
<class 'linereach_core.DistanceBand'>
```

A class from a module is named after the module, as we expected. We ask the band itself for the band rule, at its upper boundary:

```python
bands[1].contains(24.9), bands[1].contains(25.0)
```

```
(True, False)
```

## Checking the result a second way

**The same answers.** The rebuild was not supposed to change a single number, only the structure of the core. We compare the 27 output lines with the lines noted in "Preparation". They agree line by line. So `contains` calculates by the same rule as the earlier conditions in `band_for_distance`, and the acceptance reads the same bands file.

**The acceptance is in place.** We spoil the bands file as we did when building the acceptance: for the second band (the third line of the file) we put the lower boundary `12` instead of `10`, and save. **Run Script** stops:

```
ValueError: distance_bands.csv, band 2: starts at 12.0 m, but the band before ends at 10.0 m
```

The same message as before the rebuild, only the numbers are now read with a dot. We put `10` back and save the file.

## Did you know

In Python everything is an object, not just our sheets. The number `4.2` is an object of the class `float`, a text of the class `str`, a list of the class `list`. That is why a text has methods: `"30000;12000".split(";")` is the method `split` of the form `str`, and `text.strip()` in `to_number` is the method `strip` of the same form. In all the lessons up to now we used other people's classes. Today we printed our own for the first time.

## Programmer's secrets

**A class for data that have rules.** If the same columns travel together in the code (a band: number, from, to, label) and there is a rule about them, that is a candidate for a class. If it is just a set of numbers for one use, a dictionary is enough.

**`@dataclass` first.** For a class that mainly stores columns, `@dataclass` is shorter and more honest than a hand-written `__init__`: the columns are visible in one place, a sheet shows itself, and comparison goes by the numbers [3].

**A rebuild is checked by the earlier answer.** We changed the structure of the core, not its answers. The best check of such a rebuild is the same test numbers and the same output, line for line. That is why the output of the check script is worth saving before the edit.

**Brackets in PyQGIS.** If the answer shows `<built-in method ...>`, we have forgotten the brackets after a method.

## New terms

| Term | What it means |
|---|---|
| class | a form: which columns an object will have, and which rules about them |
| object, instance | a filled-in sheet made from a class |
| attribute | a column of an object: `first.from_m`; not to be confused with attributes in a QGIS layer's attribute table |
| method | a function inside a class; it receives its own object as the first parameter |
| `self` | the name of a method's first parameter: the object itself; it is a convention, not a keyword [2] |
| `__init__` | a special method that Python calls itself when an object is created |
| `@dataclass` | the decorator of the module `dataclasses`: it writes `__init__`, the display and the comparison of an object by its columns |
| decorator | a line `@name` above a class or function, which hands them to that function to be finished off |
| `isinstance` | a check of which class an object was made from |
| provider | the part of QGIS that reads the data of a layer: a file, a web service, memory (`memory`) |

## If something goes wrong

All the messages are from Python 3.12 inside QGIS 4.4 [1].

**`TypeError: DistanceBand.__init__() takes 4 positional arguments but 5 were given`** – `self` is missing in `def __init__`. Python passes the object first anyway, and there turns out to be one parameter more than written.

**`TypeError: DistanceBand.contains() takes 1 positional argument but 2 were given`** – the parameter `self` is missing in `def contains`. The cause is the same: Python passes the object first, and one value more arrives than there are parameters written.

**`TypeError: 'DistanceBand' object is not subscriptable`** – a band is read in the dictionary way, `band["to_m"]`. Now it is `band.to_m`. This most often happens in our own code written before the rebuild: in an exercise or in a script of our own.

**`AttributeError: 'DistanceBand' object has no attribute 'to_n'. Did you mean: 'to_m'?`** – a typo in a column name, `band.to_n`. Python itself suggests a similar name. We compare with the columns of the class: `band`, `from_m`, `to_m`, `label`.

**`SyntaxError: multiple statements found while compiling a single statement`** – two separate commands were pasted into one console cell, for example the line `x = {}` and a `for` loop under it. The console takes one command at a time: we paste them one after the other.

**`<built-in method name of QgsVectorLayer object at 0x...>`** instead of the name – the brackets are forgotten: `layer.name()`.

**`NameError: name 'dataclass' is not defined`** – the console or the core lacks the line `from dataclasses import dataclass`.

## Your data

The class `DistanceBand` does not depend on the municipality: it stores what is written in the bands file. If your area has other boundaries (in a town, say, `0, 5, 15, 30, 60`), change them in the bands file, not in the code. Run the check script: the lines `band ...: from ... m to ... m` show the new boundaries. The line `bands as worked out by hand` becomes `False`, because the expected answers `expected_bands` were worked out by hand for our boundaries. For the new boundaries they have to be worked out again by hand, by the same rule.

## Three questions to think about

1. How does a class differ from an object? Answer with the example of a field book.

:::{dropdown} Answer
A class is the form: which columns and rules every sheet will have. An object is a filled-in sheet with its own numbers. There is one `DistanceBand`, but five bands made from it, each with its own boundaries.
:::

2. Why is there one number in the call `first.contains(4.2)`, while the method has two parameters?

:::{dropdown} Answer
Python passes the first parameter, `self`, itself: it is the object before the dot, `first`. The call means the same as `DistanceBand.contains(first, 4.2)`.
:::

3. Why was the band rule moved from `band_for_distance` into the method `contains`?

:::{dropdown} Answer
So that the rule lives next to the data it belongs to and is written in one place. `band_for_distance` now only goes through the bands and asks each one, while the band itself knows how to decide. If the rule changes, we correct one line in the class.
:::

## Three exercises

1. Add to the class `DistanceBand` a method `width` that returns the width of the band in metres, and `None` for the last band, which has no upper boundary. Save the core, run the check script (it imports the new core) and get the widths of all the bands in the console in one line.

:::{dropdown} Answer
Into the class, after `contains`:

```python
    def width(self) -> float | None:
        """Width of the band in metres; None for the last band."""
        if self.to_m is None:
            return None
        return self.to_m - self.from_m
```

In the console, after **Run Script**:

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
[band.width() for band in bands]
```

```
[10.0, 15.0, 25.0, 50.0, None]
```

The widths grow from band to band: 10, 15, 25 and 50 metres.
:::

2. From the 112 table: how many records of incidents are there for Lena in each year? Run the prologue script `scripts/03_09_prologue_numbers.py` (**Run Script**): after it the console has the list of table rows `rows`. Count the records by year with a dictionary and check the sum a second way.

:::{dropdown} Answer
One after the other. Both loops are blocks: after the last line of each we press **Enter** once more, on an empty line.

```python
by_year = {}
```

```python
for row in rows:
    if row["Concejo"] == "Lena":
        year = row["Fecha"].split("/")[2]
        by_year[year] = by_year.get(year, 0) + int(row["Número de incidencias"])
```

```python
for year in sorted(by_year):
    print(year, by_year[year])
```

```
2012 1
2013 23
2014 28
2015 37
2016 31
2017 31
2018 98
2019 54
2020 27
2021 45
2022 46
2023 43
2024 43
2025 58
2026 52
```

```python
sum(by_year.values())
```

```
617
```

The sum by year equals the Lena total from the prologue script, 617 records. Lena has fewer rows, 584: one row can hold several records. Each record is counted in exactly one year. The year 2018 stands out, with 98 records. Twenty of them fall on a single day, 28 October 2018, the day of the early snow in the prologue. 2012 and 2013 cannot be compared with the others: it seems records were kept differently in the first years, and 2012 and 2026 are also incomplete: the table begins on 15 June 2012 and ends on 19 November 2026. And these are records of calls, not verified damage. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
:::

3. How many minutes does it take to drive 1.5 km along a street of class `residential`? Work it out with the core function `segment_minutes` and the speed from the dictionary of speeds, rounded to one decimal. What does the function answer for the class `footway`, and why?

:::{dropdown} Answer
```python
round(core.segment_minutes(1.5, core.road_speeds_kmh.get("residential")), 1)
```

```
1.8
```

1.5 / 50 × 60 = 1.8 minutes. Without `round` Python shows `1.7999999999999998`: the fraction 1.5 / 50 cannot be written exactly in binary.

```python
print(core.segment_minutes(1.5, core.road_speeds_kmh.get("footway")))
```

```
None
```

The class `footway` (a footpath) is not in the dictionary of speeds, `get` returns `None`, and `segment_minutes` honestly answers `None` to `None`. A fire engine does not drive along a footpath, and we should not work out a time for it.
:::

## Notes and sources

1. The answers of the code and the error messages were obtained by us on 10.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS). Object addresses (`0x...`) and paths differ from computer to computer. The cells added later were run on 27.12.2026 in Python 3.13: they are plain Python, and their answers do not depend on the version.
2. Python Software Foundation, "The Python Tutorial", 9. Classes, 9.3 A First Look at Classes: class syntax, `__init__`, attributes, methods, `self` as a convention. <https://docs.python.org/3/tutorial/classes.html>
3. Python Software Foundation, "dataclasses — Data Classes": the decorator `@dataclass`, the generated methods `__init__`, display and comparison; type annotations are not checked. <https://docs.python.org/3/library/dataclasses.html>
4. Python Software Foundation, "code — Interpreter base classes": `InteractiveInterpreter`, the namespace with `__name__ = '__console__'`. <https://docs.python.org/3/library/code.html>
5. QGIS Python API 4.4, class `QgsProject`, method `instance()`. <https://qgis.org/pyqgis/4.4/core/QgsProject.html>
6. QGIS Python API 4.4, class `QgsVectorLayer`: `isValid()`, `name()`, `crs()`, `featureCount()`. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>
7. PyQGIS Developer Cookbook, Using Vector Layers, Memory provider. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/vector.html>
8. The book's repository, reference files of the lessons: `code/ch03/03_08_linereach_core.py` and `code/ch03/03_08_check_core.py`. <https://github.com/ElviraGD-lab/field-to-code-pyqgis/tree/main/code/ch03>
