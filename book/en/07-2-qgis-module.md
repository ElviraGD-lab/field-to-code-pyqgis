---
title: "The QGIS layer module: every function in its place"
---

## Where we left off

The tool's core lives in the tool folder `linereach`, next to the tool description and the settings. The core holds the rules and calculations that need no map: distance bands, the voltage from an OpenStreetMap tag, the voltage class, the suppression of small table cells, the time on a stretch of road. The core has tests: nine checks that answer `OK` with one command in the VS Code terminal.

But the tool also has functions that do need a map. So far they live inside the lesson scripts, each in its own: the function that finds a municipality by its code in one script, the nearest-line function in another, an almost identical function in a third. Today we gather them in one place and sort them into the two modules of the tool.

Files of the lesson. There is one new name:

| File | What we call it | What it is |
|---|---|---|
| `linereach/linereach_core.py` | **core** | module: rules and calculations without a map |
| `linereach/tests/test_core.py` | **core tests** | checks of the core functions, for the terminal |
| `linereach/linereach_qgis.py` | **QGIS layer module** | new: functions that work with QGIS layers and geometry; that is what we will call it for the rest of the book |
| `linereach_lena/scripts/04_02_find_municipality.py` | **municipality search script** | the script with the function `find_by_code` |
| `linereach_lena/scripts/06_01_distance.py` | **distance script** | the script with the functions `class_of_tag` and `nearest_line` |
| `linereach_lena/scripts/06_08_line_completeness.py` | **completeness script** | the script with the function `nearest_distance` |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. Version 0.1 is ready: its results come from the lesson scripts, which we run one at a time. Now version 0.2 is under way: the same calculation must become a tool that runs with one button in the Processing panel, with settings in files and a run report, and works in QGIS 3.44 and 4.x [1].

The tool has two layers of code [1]. The **core** is plain Python without QGIS; we have already moved it to the tool folder and checked it with tests. The **QGIS layer** is everything that reads layers, finds features and measures geometry. The core has its own file; the QGIS layer does not have one yet: its functions are scattered across the scripts. Today the QGIS layer gets its own module. Without this step the tool has nothing to rest on: the Processing algorithm will take its functions from the two modules, not from the scripts.

## Preparation

So that Python does not take an old copy of the modules that it remembers from earlier work, we start with a clean QGIS:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS | close QGIS completely: **QGIS → Quit QGIS** on macOS, **Project → Exit QGIS** on Windows and Linux | the QGIS window has closed |
| 2 | Finder (File Explorer on Windows) | open the workspace `linereach_lena` and double-click `linereach_lena.qgz` | the QGIS project has opened with the project layers |
| 3 | QGIS | **Plugins → Python Console** | the Python console has opened at the bottom |
| 4 | VS Code | **File → Open Folder…** → the tool folder `linereach` → **Open** | the list of files of the tool folder on the left |

The municipalities layer comes from the IDEAS service over the internet, so an internet connection is needed.

First of all we ask the console where the tool folder is. The answers in this lesson are ours [6].

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
tool_folder.exists(), (tool_folder / "linereach_core.py").exists()
```

```
(True, True)
```

`project.homePath()` is the folder of the QGIS project, that is, the workspace `linereach_lena`. `.parent` is the folder one level up, shared by the workspace and the tool folder. `/ "linereach"` is the tool folder. Both answers are `True`: the folder exists and the core is in it. If either answer is `False`, the tool folder is not next to the workspace; it has to be moved so that both folders are in one shared folder.

## What we want to know

How to sort the functions that now live in the lesson scripts into the two modules of the tool, so that each function exists in a single copy and any code can take it without running someone else's script.

The picture of the lesson:

```
functions written inside the scripts
   find_by_code        (municipality search script)
   class_of_tag        (distance script)
   nearest_line        (distance script)
   nearest_distance    (completeness script)
        |
        |  one question for each: does it need QGIS?
        v
   no  -> linereach/linereach_core.py   (core)            + a test in tests/test_core.py
   yes -> linereach/linereach_qgis.py   (QGIS layer)      new module
        |
        v
console: sys.path.append(tool folder), import linereach_core, import linereach_qgis
check:   the module gives the same distance and the same voltage class as the distance script
```

The diagram reads from top to bottom. At the top are four functions that are now written inside three lesson scripts. For each we ask one question: does it need QGIS? If not, the function goes into the core and gets a test. If it does, the function goes into the new QGIS layer module. Below is how the console takes both modules: we add the tool folder to the list where Python looks for modules, and write `import`. At the bottom is the check: the functions from the module give the same distances and the same voltage classes that the distance script recorded.

Step by step:

1. **Which functions live in the scripts.** We find the functions of three scripts and decide where each one goes.
2. **A function without QGIS goes into the core.** `class_of_tag` moves to the core and gets a test.
3. **The QGIS layer module.** A new file with the functions `find_by_code` and `nearest_line`.
4. **The module at work.** We take it in the console and check it on all 4183 buildings.

The new skill of the lesson is deciding which layer of the tool a function belongs to, and keeping each function in one module. The code of the lesson belongs to both layers.

The check of the lesson: the core tests pass, and the functions of the module give, on all the buildings, the same numbers as are recorded in the distances layer.

## Data for this lesson

There are no new data. We work with the layers of the QGIS project in EPSG:25830: the municipalities layer (IDEAS WFS service, Unidades Administrativas; "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0"; límites municipales: Instituto Geográfico Nacional), the distances layer `buildings_distance` in the buildings file (cadastre, release of 21.08.2026; "Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21"), and the lines layers `lines_btn` (BTN, release of 26.06.2026; "Obra derivada de BTN 2026 CC-BY 4.0 ign.es") and `lines_osm` (data up to 13.12.2026; © OpenStreetMap contributors).

## Building block 1. Which functions live in the scripts

A function in Python starts with the word `def`, and this word stands at the very start of the line. So all the functions of a file can be found like this: read the file line by line and keep the lines that start with `def `. Several lesson scripts have functions. We take three of them, the ones whose functions the tool needs from here on: finding a feature by its code, the voltage class of a line and the distance to the nearest line. The functions of the area script, the map comparison script and the check result script calculate what only their own script needs (the area of the municipality, the agreement of the maps, the result of the check) and stay in it.

```python
scripts = Path(project.homePath()) / "scripts"
```

```python
for name in ["04_02_find_municipality.py", "06_01_distance.py", "06_08_line_completeness.py"]:
    for line in (scripts / name).read_text(encoding="utf-8").splitlines():
        if line.startswith("def "):
            print(name + ":", line.split("(")[0])
```

The loop is one console entry of four lines. After the last one we press **Enter** once more, on the empty line: it tells the console that the loop has ended.

```
04_02_find_municipality.py: def find_by_code
06_01_distance.py: def class_of_tag
06_01_distance.py: def nearest_line
06_08_line_completeness.py: def nearest_distance
```

We take the loop apart:

- `scripts / name` is the path to the script in the folder `scripts`;
- `.read_text(encoding="utf-8")` is the whole text of the file as one string;
- `.splitlines()` is the same text cut into the lines of the file;
- `line.startswith("def ")` is `True` if the line starts with `def` and a space;
- `line.split("(")[0]` is the line cut at the brackets, and its first part, everything up to the first bracket: `def` and the name of the function without its parameters.

Four functions in three files. Why this is bad can be seen from the very first one. The municipality search function `find_by_code` is written inside the municipality search script. The area script uses it, but has no copy of its own. So the area script works only if the search script has been run before it in the same QGIS session; otherwise it stops with `NameError: name 'find_by_code' is not defined`. This is a trap: correct code fails only because another file was not run.

The second problem is copies. `nearest_distance` in the completeness script does the same as `nearest_line` in the distance script, only it returns a single distance without the line number. Two functions for one rule will one day drift apart: one gets fixed, the other forgotten.

Now we decide where each function goes. There is one question: **does the function need QGIS?** We look at what it works with:

| Function | What it works with | Needs QGIS? | Where |
|---|---|---|---|
| `find_by_code` | the layer `QgsVectorLayer`, the request `QgsFeatureRequest`, the feature `QgsFeature` | yes | QGIS layer module |
| `class_of_tag` | the text of the tag and the core functions `parse_voltage`, `voltage_class` | no | core |
| `nearest_line` | the spatial index `QgsSpatialIndex` and geometry | yes | QGIS layer module |
| `nearest_distance` | the same as `nearest_line` | yes | not needed: its answer is the first number of the answer of `nearest_line` |

Names that start with `Qgs` are QGIS classes: Qgs (QGIS) + Vector + Layer, a vector layer; Qgs + Feature + Request, a request for features; Qgs + Feature, a feature of a layer; Qgs + Spatial + Index, a spatial index. Where they appear, the function does not work without QGIS.

**In short:** the three scripts hold four functions: one goes into the core, two into the new QGIS layer module, and one is superfluous.

## Building block 2. A function without QGIS goes into the core

`class_of_tag` receives the OpenStreetMap `voltage` tag, a text such as `"132000"` or `"30000;12000"`, and returns the BTN voltage class, or the reason why there is no class:

- `"no tag"`: there is no tag, or it is empty;
- `"unreadable"`: the tag is not a number of volts, for example `"30 kV"`;
- `"other"`: the voltage fits no BTN class, for example 300 kV;
- otherwise, the BTN class: `"01"`, `"02"`, `"03"` or `"04"`.

It needs no map: it works with text and two core functions. So its place is in the core, and there it will have a test.

We open the core `linereach_core.py` in VS Code (it is in the list on the left) and find the line `def to_number(text: str, where: str) -> float | None:`. Right before it, after the function `voltage_class`, we insert:

```python
def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none.

    "no tag" when the tag is empty, "unreadable" when a part is not a whole number of volts,
    "other" when the voltage fits no BTN class.
    """
    if not voltage_tag:
        return "no tag"
    try:
        code = voltage_class(parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code
```

Between `class_of_tag` and `def to_number`, as before `def class_of_tag`, we leave two empty lines: that is how all the functions in the core are separated. We save: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux.

We go through it line by line:

- `voltage_tag: str | None`: the tag can be text or `None`: a line without a tag has an empty field;
- `if not voltage_tag:`: `not` gives `True` both for `None` and for the empty text `""`; in both cases there is in effect no tag;
- `try:` and `except ValueError:`: we try to read the voltage; if `parse_voltage` stops with a `ValueError` (the tag is not a number), the block under `except` runs and the function answers `"unreadable"`;
- `voltage_class(parse_voltage(voltage_tag))`: first the voltage in kV, then its class; inside the core, core functions are called without the prefix `core.`, because they are in the same file;
- `if code is None:`: `voltage_class` answers `None` if there is no class.

In the distance script the function called `core.voltage_class` and `core.parse_voltage`. In the core the prefix `core.` is not needed and even gets in the way: there is no name `core` inside the core.

**The test.** The function has moved into the core, so it must have a test. We open the core tests `tests/test_core.py` and find, in the class `TestVoltage`, the function `test_voltage_classes`. After its last line, with the same indent as `def test_voltage_classes`, we add:

```python
    def test_class_of_tag(self):
        tags = [None, "", "30 kV", "300000", "132000", "30000;12000"]
        expected = ["no tag", "no tag", "unreadable", "other", "02", "01"]
        self.assertEqual([core.class_of_tag(t) for t in tags], expected)
```

We work out the expected answers by the rule, without the function:

| Tag | What it is | Answer |
|---|---|---|
| `None` | no tag | `"no tag"` |
| `""` | empty tag | `"no tag"` |
| `"30 kV"` | not a number of volts | `"unreadable"` |
| `"300000"` | 300 kV, BTN has no such class | `"other"` |
| `"132000"` | 132 kV, from 100 to 150 kV | `"02"` |
| `"30000;12000"` | two circuits, we take the larger: 30 kV, below 100 kV | `"01"` |

We save the tests and run them in the VS Code terminal (**View → Terminal**; the terminal opens in the tool folder). We use the Python that is inside QGIS; for us it is `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`, and the name of the QGIS application may be different on another computer:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.001s

OK
```

```{figure} ../images/ch07-02-tests-ok.png
:alt: The VS Code terminal in the tool folder `linereach`: the command that runs the tests with the Python of QGIS 4.4, ten lines with `ok` and the result `Ran 10 tests in 0.001s` and `OK`
:width: 80%

The VS Code terminal in the tool folder `linereach`: the command that runs the tests with the Python of QGIS 4.4, ten lines with `ok` and the result `Ran 10 tests in 0.001s` and `OK`.
```

There are now ten tests, and the new `test_class_of_tag` passed [5]. The time may differ on another computer. On Windows and Linux the tests are run with the Python that QGIS is installed with; this has not been checked on our computer.

Now we check the core in the QGIS console. We add the tool folder to the list where Python looks for modules, `sys.path`, and take the core straight from there:

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
Path(core.__file__).parent == tool_folder
```

```
True
```

`core.__file__` is the path to the file from which Python took the module; its folder is the tool folder. `str(tool_folder)` is needed because `sys.path` is a list of strings, while `tool_folder` is a `Path` [4].

```python
[core.class_of_tag(tag) for tag in [None, "30 kV", "300000", "132000"]]
```

```
['no tag', 'unreadable', 'other', '02']
```

The same answers as in the table above.

**In short:** a function without QGIS lives in the core and is checked by a test in the terminal.

## Building block 3. The QGIS layer module

The two functions that need QGIS, `find_by_code` and `nearest_line`, get their own file next to the core. We create it in VS Code:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | VS Code, the list of files on the left | right-click on the empty space below the files → **New File…** | a box for the file name has appeared |
| 2 | the name box | type `linereach_qgis.py` and press **Enter** | the file has opened, empty, on the right; in the list it stands next to `linereach_core.py` |
| 3 | the file `linereach_qgis.py` | type the text below | the text is in the file |
| 4 | VS Code | **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux | the dot by the file name on the tab has disappeared: the file is saved |

This is the **QGIS layer module**; that is what we will call it for the rest of the book. Like the core, it only defines functions and prints nothing.

```python
"""LineReach QGIS layer: functions that work with QGIS layers and geometries.

A module: it only defines functions, and prints nothing.
The rules that need no map live in the core, linereach_core.py, next to this file.
"""

from qgis.core import QgsFeature, QgsFeatureRequest, QgsGeometry, QgsSpatialIndex, QgsVectorLayer


def find_by_code(layer: QgsVectorLayer, code_field: str, code: int) -> QgsFeature:
    """The one feature of the layer whose code field equals the code.

    Stops with a clear message if the layer has no such field,
    or if the code matches no feature or more than one.
    """
    if code_field not in layer.fields().names():
        raise ValueError(f"{layer.name()}: no field {code_field}, the fields are {layer.fields().names()}")
    request = QgsFeatureRequest().setFilterExpression(f'"{code_field}" = {code}')
    found = list(layer.getFeatures(request))
    if len(found) != 1:
        raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
    return found[0]


def nearest_line(index: QgsSpatialIndex, geometry: QgsGeometry) -> tuple[float, int]:
    """Distance in metres from geometry to the nearest line of the index, and the id of that line.

    The index must store the geometries of the lines (flag FlagStoreFeatureGeometries),
    and the geometry must be in the same projected CRS as the lines.
    """
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])
```

We go through the file from top to bottom.

**The module description.** The text in triple quotes at the start of the file is the description of the module: what is in it, and where the rest is.

**The line `from qgis.core import …`.** In the QGIS console the classes `QgsVectorLayer`, `QgsFeatureRequest` and the others are known at once: the console loads them itself when it starts. The module file does not belong to the console. When Python takes a module through `import`, it runs its file from a clean slate, and there only what the file has loaded itself is known. Without this line Python would stop at `import linereach_qgis` already, with `NameError: name 'QgsVectorLayer' is not defined`: it reads the type hints in the first line of a function straight away, when it runs the `def` line. `qgis.core` is the part of QGIS with layers, features and geometry; from it we take the five classes the two functions need.

**`find_by_code`.** It finds one feature in a layer by its code. Parameters:

| Parameter | What it is | Example |
|---|---|---|
| `layer` | the layer we search in | the municipalities layer |
| `code_field` | the name of the field with the code | `"CODIGO_INE"` |
| `code` | the code | `33033`, Lena |

Inside there are three rules:

1. `if code_field not in layer.fields().names():`: if the layer has no such field, stop and list the fields it does have. `layer.fields().names()` is the list of the layer's field names.
2. `QgsFeatureRequest().setFilterExpression(…)`: a request for features of the layer with a condition in the QGIS expression language, as in the **Select by Expression** window. The condition comes from an f-string: for the field `CODIGO_INE` and the code `33033` it is `"CODIGO_INE" = 33033` [3]. The field name stands in double quotes: that is how QGIS expressions tell a field from text. `layer.getFeatures(request)` returns the features that meet the condition; `list(…)` gathers them into a list.
3. `if len(found) != 1:`: if no feature matched, or more than one, stop: the function promises exactly one feature. Otherwise return it, `found[0]`.

**`nearest_line`.** The distance from a geometry to the nearest line, and the number of that line. Parameters:

| Parameter | What it is |
|---|---|
| `index` | a spatial index `QgsSpatialIndex` on a lines layer, which also stores the geometries of the lines |
| `geometry` | the geometry of a building, `QgsGeometry`, in the same coordinate system as the lines |

Inside there are two lines:

1. `index.nearestNeighbor(geometry, 1)`: the index returns the number of the nearest line. The index compares the rectangles around geometries, not the geometries themselves, so in a tie it may return several numbers; the number `1` is how many nearest ones we ask for.
2. `min([(distance, number) for line_id in ids])`: for each number, the real distance `index.geometry(line_id).distance(geometry)` and the number itself; `min` over the pairs picks the pair with the smallest distance. The function returns this pair: `tuple[float, int]` means two values, a decimal number and a whole number.

The distance from geometry to geometry, `distance`, is measured in the units of the coordinate system. In EPSG:25830 those are metres, so it matters that the buildings and the lines are in the same metric system: the function description says exactly that.

The calculation in the functions is copied word for word from the scripts. Two things have changed, both in `nearest_line`. The parameter `geometry` has gained the type hint `QgsGeometry`: the script did not have it, and in a tool module every parameter must have a hint, so that the first line of the function shows what it accepts. And the description of the function is two lines longer: about the flag of the index and about the coordinate system.

**In short:** the QGIS layer module is a file next to the core; it loads the QGIS classes it needs itself and holds the functions that need a map.

## Building block 4. The module at work

The tool folder is already in the list `sys.path`, so the QGIS layer module is taken in the same way as the core:

```python
import linereach_qgis
```

```python
Path(linereach_qgis.__file__).parent == tool_folder
```

```
True
```

The module was taken from the tool folder. We write its full name, without shortening: the code then shows at once which module a function comes from.

**Finding the municipality.** We take the municipalities layer and find Lena by its INE code:

```python
municipalities = project.mapLayersByName("municipalities")[0]
```

```python
municipalities.isValid(), municipalities.featureCount()
```

```
(True, 78)
```

```python
lena = linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 33033)
```

```python
lena["CONCEJO"], lena["CODIGO_INE"]
```

```
('LENA', 33033)
```

The layer is loaded, it holds all 78 municipalities of Asturias, and the function found Lena. The name in the field `CONCEJO` is in capital letters: that is how the service stores it.

The main point here is not the answer but what we did not do: we did not run the municipality search script. The function came from the module. The trap with `NameError: name 'find_by_code' is not defined` no longer threatens any new code: everyone who needs the function takes it from the module themselves.

We look at how the function behaves with a code that does not exist:

```python
linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 99999)
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File "/Users/<name>/linereach/linereach_qgis.py", line 21, in find_by_code
    raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
ValueError: municipalities: 0 features with CODIGO_INE = 99999, expected exactly 1
```

The error message now shows both the module file and the line in it: the error came from `linereach_qgis.py`, line 21. If the function had quietly returned an empty answer, the next step would have failed somewhere further on with an unclear error.

**The nearest line.** We take the distances layer `buildings_distance`, in which each residential building has the field `distance_m`, the distance to the nearest BTN or OpenStreetMap line, and the two lines layers. Before the spatial step we ask for the coordinate systems:

```python
buildings = project.mapLayersByName("buildings_distance")[0]
```

```python
lines = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm"]}
```

```python
[(layer.name(), layer.crs().authid()) for layer in [buildings, *lines.values()]]
```

```
[('buildings_distance', 'EPSG:25830'), ('lines_btn', 'EPSG:25830'), ('lines_osm', 'EPSG:25830')]
```

All three layers are in EPSG:25830, in metres. `*lines.values()` inserts both lines layers from the dictionary into the list straight after the buildings layer. We build a spatial index on each lines layer; the flag `FlagStoreFeatureGeometries` tells the index to store the geometries of the lines themselves, and without it `index.geometry(line_id)` returns nothing:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in lines.items()}
```

First, one building by hand, the first in the layer:

```python
building = next(buildings.getFeatures())
```

```python
[round(linereach_qgis.nearest_line(index[name], building.geometry())[0], 2) for name in index], round(building["distance_m"], 2)
```

```
([62.85, 15.7], 15.7)
```

To the nearest BTN line it is 62.85 m, to the nearest OpenStreetMap line 15.7 m. The smaller of the two is 15.7 m, and that is exactly what is recorded in the field `distance_m`. `[0]` after the call takes the first value of the pair, the distance; the line number is not needed here.

## Checking the result a second way

One building matched. Now all of them: for each building we find the distance with the module function and compare it with the field `distance_m` that the distance script recorded. This check is built differently: the field was calculated by the script with its own copy of the function, and now the module calculates it.

```python
differences = []
```

```python
for f in buildings.getFeatures():
    distance = min(linereach_qgis.nearest_line(index[name], f.geometry())[0] for name in index)
    differences.append(abs(distance - f["distance_m"]))
```

The loop is one console entry of three lines. After the last one we press **Enter** once more, on the empty line.

```python
len(differences), max(differences)
```

```
(4183, 0.004999104114972397)
```

All 4183 residential buildings, and the largest difference is 0.004999 m, less than five millimetres. Where does it come from? The field `distance_m` stores the distance with two decimal places, that is, to the centimetre. Rounding to the centimetre shifts a number by at most half a centimetre, 0.005 m. So all the differences are the rounding of the field, not a difference in the calculation:

```python
max(differences) <= 0.005
```

```
True
```

In the same way we check `class_of_tag`, which moved into the core. For the buildings whose nearest line is from OpenStreetMap, the distance script recorded the voltage class of that line in the field `voltage_class`. We find the nearest OpenStreetMap line with the module function, take its `voltage` tag, calculate the class with the core function and compare:

```python
mismatches = 0
```

```python
osm_buildings = 0
```

```python
for f in buildings.getFeatures():
    if f["line_source"] == "OSM":
        osm_buildings += 1
        line_id = linereach_qgis.nearest_line(index["osm"], f.geometry())[1]
        if core.class_of_tag(lines["osm"].getFeature(line_id)["voltage"]) != f["voltage_class"]:
            mismatches += 1
```

The loop is one console entry of six lines. After the last one we press **Enter** once more, on the empty line.

```python
osm_buildings, mismatches
```

```
(1939, 0)
```

For 1939 buildings the nearest line is from OpenStreetMap, and not one has a different class. `[1]` after the call takes the second value of the pair, the line number; `lines["osm"].getFeature(line_id)` fetches the line itself by its number, and `["voltage"]` its tag.

The functions have moved and calculate the same as in the scripts.

What is left is to add the new file to the tool description. In `README.md`, in the table of files, after the row `linereach_core.py`, we add:

```
| `linereach_qgis.py` | the QGIS layer: functions that work with layers and geometry |
```

We save and record what we have done in the history: the git working cycle in the VS Code terminal. First `git status` and `git diff`, then:

```
git add linereach_qgis.py linereach_core.py tests/test_core.py README.md
git commit -m "QGIS layer module; class_of_tag in the core with its test"
git push
```

We do not touch the lesson scripts: they are records of the steps we have taken, and they work as before with their own copies of the functions. All the new code of the tool takes its functions only from the two modules.

## Did you know

QGIS itself is built the same way. Its Python library is divided into modules: `core`, `gui`, `analysis`, `server`, `processing` and `_3d` [2]. In `core` are the layers, features, geometry and map rendering; in `gui`, what lives in the program window: the map tools, the attribute table. That is why we write `from qgis.core import …`: our functions need layers and geometry, but not the program window.

## Programmer's secrets

**One question sorts the code.** "Does this code need QGIS?" By the answer, a function goes into the core or into the QGIS layer module. The core is checked by tests in a fraction of a second without QGIS; so everything that can be done without QGIS, we do without it.

**A function lives in one place.** As soon as a second file needs a function, its place is a module, not a copy. Copies drift apart, and an error found in one copy gets fixed only in that one.

**A module loads everything it needs itself.** The QGIS console loads the QGIS classes in advance, but a module taken through `import` sees only what it has loaded itself. Code that works in the console but fails from a module with `NameError` has almost always forgotten an `import` line.

**Type hints on every parameter.** `geometry: QgsGeometry` changes nothing in the calculation, but the first line of the function shows what to pass to it.

## New terms

| Term | What it means |
|---|---|
| QGIS layer module, `linereach_qgis.py` | a file in the tool folder with the functions that need QGIS layers and geometry |

The other names in the lesson have appeared before and are explained again in the text: `sys.path`, `__file__`, `try` and `except`, `from qgis.core import …`, `QgsFeatureRequest`, `QgsSpatialIndex`.

## If something goes wrong

**`ModuleNotFoundError: No module named 'linereach_qgis'`**: the tool folder was not added to `sys.path`, or the file has another name. We check `tool_folder.exists()` and the file name in the VS Code list.

**`NameError: name 'QgsVectorLayer' is not defined` on the line `import linereach_qgis`**: the module has no line `from qgis.core import …`, or a class is missing from it. The message shows the file `linereach_qgis.py` and the line with `def` where the class was needed.

**`AttributeError: module 'linereach_core' has no attribute 'class_of_tag'`**: Python remembers the core as it was loaded before the edit. We close QGIS, open the project again and repeat `sys.path.append` and `import`.

**`NameError: name 'core' is not defined` when calling `core.class_of_tag`**: inside the core, `class_of_tag` says `core.voltage_class`; in the core, core functions are called without the prefix `core.`.

**`IndexError: list index out of range` after `mapLayersByName(...)[0]`**: the project has no layer with that name. We check that the project `linereach_lena.qgz` is open and that the **Layers** panel has `municipalities`, `buildings_distance`, `lines_btn` and `lines_osm`.

## Your data

**Your municipality.** `find_by_code` works with any layer in which the code of a feature is a whole number: all it needs is the layer, the name of the code field and the code. With a code of letters and digits, such as a cadastral reference, the function as it stands will not work: in a QGIS expression text is written in single quotes, and the function does not add them.

**Your own functions.** If you have added a function to one of your scripts, ask it the same question: does it need QGIS? If not, its place is in the core, next to a test; if it does, in the QGIS layer module.

**Your own lines layers.** `nearest_line` works with any lines layer in a metric coordinate system: for example, with a network operator's data. All it needs is an index built on it with the flag `FlagStoreFeatureGeometries`.

## Three questions to think about

1. Why did `class_of_tag` go into the core, and `find_by_code` into the QGIS layer module?

:::{dropdown} Answer
`class_of_tag` works only with the text of the tag and core functions; it does not need QGIS, and in the core it can be checked by tests without QGIS. `find_by_code` works with a QGIS layer, request and feature: it cannot work without QGIS.
:::

2. Why does the QGIS layer module need the line `from qgis.core import …`, when in the console the same classes are known without it?

:::{dropdown} Answer
The console loads the QGIS classes itself when it starts, but the module does not belong to it. Through `import`, Python runs the module file from a clean slate, and in it only what the file has loaded itself is known.
:::

3. The difference between the module function and the field `distance_m` is 0.004999 m. Why is this not an error?

:::{dropdown} Answer
The field stores the distance to the centimetre. Rounding to the centimetre shifts a number by at most half a centimetre, 0.005 m. The difference is smaller than that, so it is the rounding of the field, and the calculation is the same.
:::

## Three exercises

1. Using the QGIS layer module function, find the municipality with INE code 33044 and print its name from the field `CONCEJO`.

:::{dropdown} Answer
```python
linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 33044)["CONCEJO"]
```

```
'OVIEDO'
```
:::

2. What BTN class do the tags `"20000;20000"` and `"110000"` have? First by the rule, then with the core function.

:::{dropdown} Answer
`"20000;20000"` is two circuits of 20 kV each; the larger is 20 kV, below 100 kV: `"01"`. `"110000"` is 110 kV, from 100 to 150 kV: `"02"`.

```python
core.class_of_tag("20000;20000"), core.class_of_tag("110000")
```

```
('01', '02')
```
:::

3. How many residential buildings in the distances layer stand closer than 10 m to a line? Count them with a list with a condition.

:::{dropdown} Answer
```python
len([f for f in buildings.getFeatures() if f["distance_m"] < 10])
```

```
53
```

53 residential buildings. This is an exploratory number for Lena.
:::

## Notes and sources

1. LineReach, specification `docs/SPEC.md`, section 8 (two layers of code: the core without QGIS and the QGIS layer), and the version plan `docs/ROADMAP.md`, version 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Python API 4.4, contents: the modules `core`, `gui`, `analysis`, `server`, `processing`, `_3d`. <https://qgis.github.io/pyqgis-api-docs-builder/4.4/> (accessed 24.12.2026).
3. QGIS Python API 4.4: `QgsFeatureRequest` <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> ; `QgsSpatialIndex` <https://qgis.org/pyqgis/4.4/core/QgsSpatialIndex.html> ; `QgsGeometry` <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
4. Python 3.12: `sys.path` <https://docs.python.org/3.12/library/sys.html#sys.path> ; the `try` statement <https://docs.python.org/3.12/reference/compound_stmts.html#the-try-statement>
5. Python 3.12, module `unittest`. <https://docs.python.org/3.12/library/unittest.html>
6. The answers were obtained by us on 24.12.2026: the console in QGIS 4.4.0 (macOS) on the project layers (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026; the municipalities layer of the IDEAS service); the tests with Python 3.12.11 from QGIS 4.4.0 in the VS Code terminal.
