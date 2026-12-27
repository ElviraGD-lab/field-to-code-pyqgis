---
title: "Our own module: the core separate, the check separate"
---

## Where we left off

The `scripts` folder of the workspace `linereach_lena` holds `linereach_core.py`. It has three parts, from top to bottom:
- the data: settings (band boundaries, labels, speeds) and test numbers (seven distances, a voltage tag, a road stretch);
- five functions: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band`, `segment_minutes`;
- calculation and printing: 21 lines, among them `bands as worked out by hand: True`.

## What we want to know

The five functions are the rules of LineReach. Soon other files will use them: a script that reads the layers of Lena, then a Processing algorithm, then the plugin, then tests. But at the moment the rules are glued together with the test numbers and the printing in one file. It is not possible to take only the rules from it.

Today we cut the file in two:
- **`linereach_core.py`, the core.** The name stays the same, but the core stops being a script and becomes a **module**: a file that other files import. It holds only settings and functions. It calculates nothing and prints nothing.
- **`check_core.py`, the check script.** It holds the test numbers, the calls of the functions and the printing. It takes the rules from the core. It is a new file, and we call it the **check script** until the end of the book.

The check of the lesson is the same as always when reworking without changing the rules: the check script prints exactly the same 21 lines that the file printed before the split.

## The picture of the lesson: the standards folder and the computation sheet

Every survey office has a shared folder: tables of standards and blank calculation forms. It stands in a cabinet. For each job a computation sheet of its own is started, with its own starting data. The sheet does not copy out the forms and standards; it takes them from the folder. If a standard changes, it is corrected in one place, in the folder, and all new sheets are calculated by the new one.

| In the office | In Python |
|---|---|
| the shared folder of standards and forms | the core `linereach_core.py` |
| the computation sheet of a particular job | the check script `check_core.py` |
| take the folder from the cabinet to the desk | `import linereach_core` |
| the list of cabinets where we look for the folder | `sys.path` |
| the folder is already on the desk | the module in `sys.modules` |
| fetch a fresh folder when a sheet in the cabinet has been replaced | `importlib.reload` |

## First, one picture to correct

It is easy to imagine that `import` inserts the text of the module into the script, as if we had copied it. Or that Python reads the file afresh at every `import`. Both are wrong.

**In short:** at the first `import` Python runs the module file once, from top to bottom, builds a ready object from it and keeps this object in memory until the end of the session. All following `import`s in this session take the ready object and do not read the file.

| Moment | What Python does | What follows from it |
|---|---|---|
| first `import` | looks for the file in `sys.path`, runs it in full, puts the ready module into `sys.modules` | everything at the top level of the module is carried out once |
| second `import` | finds the module in `sys.modules` and hands it over at once | the file is not read, and printing in the module is not repeated |
| we edited and saved the module | nothing: the old version is in memory | until we fetch a fresh one (`importlib.reload`), the script calculates by the old one |

And one more thing that is easy to miss: **both the list of cabinets `sys.path` and the folders on the desk `sys.modules` live for one session only.** When QGIS is closed, the desk is cleared and the list of cabinets goes back to the start.

Hence three rules:
1. A module does nothing at the top level: it only writes down settings and defines functions.
2. After every edit of the core we have to take the fresh version.
3. In every new QGIS session we have to show the console again where the core is.

## Building block 1. A module is a file, and it has to be found

A module is an ordinary `.py` file. The module's name is the file name without `.py`: the file `linereach_core.py` is imported as `linereach_core`.

We open the project `linereach_lena.qgz`, then the console **Plugins → Python Console**, and ask for the core:

```python
import linereach_core
```

```
ModuleNotFoundError: No module named 'linereach_core'
```

The file is there, but the console did not find it. Python does not look for modules everywhere, but along the list of folders `sys.path`, the "list of cabinets" [2]. The `scripts` folder of the workspace is not in this list.

We add it. The QGIS project knows the address of the workspace, so the project has to be open:

```python
QgsProject.instance().homePath()
```

```
'/Users/<name>/linereach_lena'
```

The path will be different on another computer. On Windows it will start with a drive letter, on Linux with `/home/…` (from the documentation, not tested on our computer).

Now two lines that we will need more than once. We type them one at a time: the console takes one command at a time, so each line has a cell of its own.

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

The first builds the address of the `scripts` folder from the address of the project. The second adds it to the end of the list `sys.path`. The module `sys` is already imported in the QGIS console; there is no need to write `import sys` separately. We check that the folder is in the list:

```python
sys.path[-1]
```

```
'/Users/<name>/linereach_lena/scripts'
```

Now `import linereach_core` will work. But we look at what happens while the file has not been cut yet:

```python
import linereach_core
```

```
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
...
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

We asked only for the rules and got the whole calculation with its printing: at the first `import` Python ran the file in full. We type the same again:

```python
import linereach_core
```

Silence: the module is already in memory, and the file was not run again. This is why a module must not calculate or print anything. Otherwise it "fires" once, at the first import, and nobody knows exactly when.

Now we cut the file, so that the core stops firing.

## Building block 2. Cutting the file in two

We cut in such a way that nothing has to be typed again. For now we only edit and save; we will run things at the end of the lesson.

**Step 1. A copy under a new name.** In the console editor we open `scripts/linereach_core.py` and save it as `scripts/check_core.py` (**Save As**). Now we have two identical files.

**Step 2. The core.** We open `linereach_core.py` again:
- at the very start we insert a description of the module in triple quotation marks, in place of the first line of comment (`# LineReach core: …`); we keep the other comment lines with the sources;
- we replace the line `# Take the data` with `# Settings`;
- from the data we remove everything that belongs to the check: `d_el_…`, `voltage_tag`, `distances_m`, `expected_bands`, `road_class`, `segment_km`. What remains is the band boundaries, their labels and the speeds;
- we remove everything from `# Check the input` to the end of the file.

We save it. The whole core:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings and functions and prints nothing.
Scripts use it with "import linereach_core as core".
"""

# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

# Settings
band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

band_labels = {
    1: "under or beside the conductors",
    2: "very close",
    3: "close",
    4: "near",
    5: "beyond 100 m",
}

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


def band_for_distance(distance_m: float) -> int | None:
    """Distance band (1 to 5) of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    if band1_from_m <= distance_m < band1_to_m:
        return 1
    if band2_from_m <= distance_m < band2_to_m:
        return 2
    if band3_from_m <= distance_m < band3_to_m:
        return 3
    if band4_from_m <= distance_m < band4_to_m:
        return 4
    if band5_from_m <= distance_m:        # the last band has no upper boundary
        return 5
    return None                           # no band: check the band boundaries


def count_by_band(bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60
```

The core has not a single `print` and not a single calculation at the top level. This is what "the module is silent" means.

**Step 3. The script.** We open `check_core.py`:
- we replace the whole comment at the top of the file with three lines of our own: what the check script does and that it has to be saved before running (the sources of the rules have stayed in the core);
- under them we put the lines with `import` and `reload`. What they do we go through in building blocks 3 and 5;
- from the data we remove the settings: the band boundaries, the labels, the speeds. They now live in the core;
- we remove all five functions in full;
- in front of every function call, and also in front of `road_speeds_kmh` and `band_labels`, we add `core.`.

We save it. The whole script:

```python
# Check the LineReach core on test data.
# Run it from the Python Console editor (Run Script) after saving it,
# so that QGIS can find linereach_core.py in the same folder.

import importlib

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = core.strip_width(d_el_20kv)
strip_220kv = core.strip_width(d_el_220kv)
strip_400kv = core.strip_width(d_el_400kv)

voltage_kv = core.parse_voltage(voltage_tag)

bands = []                        # one band per building, in the same order
for distance_m in distances_m:
    band = core.band_for_distance(distance_m)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)

near_count = sum([band is not None and band <= 2 for band in bands])
band_counts = core.count_by_band(bands)

speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = core.segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"bands as worked out by hand: {bands == expected_bands}")
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")

print(band_counts)
for band_number in range(1, 6):
    print(f"band {band_number} ({core.band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

Why did the test numbers go into the check script, while the band boundaries stayed in the core? The boundaries are a rule of the tool; it is the same for any municipality. The seven distances and the answer worked out by hand are our particular check, its computation sheet. When distances from the map of Lena appear, they will go into another script, and the rule will stay one.

## Building block 3. Three ways to say `import`

Now the core is cut and saved. But QGIS still has the old, uncut core in memory: we imported it in the first building block. To start from a clean slate, **we close QGIS and open the project `linereach_lena.qgz` again.**

A new session means the list of cabinets is clean again. The first thing we do in the console is repeat the two lines from the first building block:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

Without them, any `import linereach_core` in the console gives `ModuleNotFoundError` again. This is a rule for as long as we work with the core from the console: **new QGIS session – these two lines first.**

Now we import the cut core:

```python
import linereach_core
```

Silence: the core is silent, as it should be.

A module can be referred to in three ways:

| How we import | How we call | Plus | Minus |
|---|---|---|---|
| `import linereach_core` | `linereach_core.band_for_distance(24.9)` | we can see where the function comes from | long |
| `import linereach_core as core` | `core.band_for_distance(24.9)` | we can see where the function comes from, and it is short | we have to remember that `core` is `linereach_core` |
| `from linereach_core import band_for_distance` | `band_for_distance(24.9)` | shortest of all | in a long file it is not visible where the name came from |

The dot between the module name and the function name reads as "from": `core.band_for_distance` is the function `band_for_distance` from the module `core`.

In the check script we took the second way: `import linereach_core as core`. The notation is short, and still every line shows that the rule came from the core and was not written right here. The word `as` means "under the name".

The third way is handy in the console when one or two functions are needed:

```python
from linereach_core import band_for_distance, strip_width
```

```python
band_for_distance(24.9)
```

```
2
```

```python
strip_width(1.70)
```

```
5.0
```

Python catches a typo in the function name and even suggests the right one:

```python
from linereach_core import band_for_distanse
```

```
ImportError: cannot import name 'band_for_distanse' from 'linereach_core' (…/scripts/linereach_core.py). Did you mean: 'band_for_distance'?
```

## Building block 4. The module is silent but can describe itself

The string in triple quotation marks at the start of the core is the description of the module, like the description of a function [8]. With it, `help` shows the whole module at once: the name, the description, all the functions with their type hints and descriptions, all the settings. In the same session (the two lines with `scripts_folder` have already been run):

```python
import linereach_core as core
```

```python
help(core)
```

```
Help on module linereach_core:

NAME
    linereach_core - LineReach core: rules and calculations that need no map.

DESCRIPTION
    A module: it only defines settings and functions and prints nothing.
    Scripts use it with "import linereach_core as core".

FUNCTIONS
    band_for_distance(distance_m: float) -> int | None
        Distance band (1 to 5) of a building; None if the distance is negative.
...
DATA
    band1_from_m = 0.0
...
```

This is the table of contents of our folder of standards. A month from now it will answer what is in the core faster than leafing through the file.

## Building block 5. How QGIS runs a script, and why it has to be saved

We run the script with the **Run Script** button in the console editor. What happens then is written in the source code of the QGIS console [6]:
1. the folder where the script file lies is added to `sys.path` for the duration of the run;
2. the file is run;
3. the folder is removed from `sys.path`.

**The first consequence.** The check script and the core lie in the same folder, `scripts`, so when the check script runs, the core is found by itself. The two lines with `scripts_folder` are not needed in the check script: they are needed only in the console.

**The second consequence, less obvious.** If the script has unsaved changes, QGIS runs not our file but a temporary copy of it in the system's temporary folder [7]. From that folder the core cannot be seen. If in this QGIS session the core has not yet been imported and the two lines with `scripts_folder` have not been run, for example right after QGIS starts, we get:

```
ModuleNotFoundError: No module named 'linereach_core'
```

In a session where the two lines with `scripts_folder` have already been run, the folder `scripts` is in `sys.path`, and an unsaved script does find the core. We cannot rely on that: in the next session those lines will not be there. So the order is always the same: **save** (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux), then **Run Script**.

**The third, the most treacherous: an edit of the core.** Picture this: the check script has already been run, and the core is in memory. We changed the boundary `band2_to_m = 25.0` in the core to `25.1` and saved the core. If the script had no `reload` line, it would print:

```
bands as worked out by hand: True
```

Although with the new boundary the building at 25.0 m should move into the second band, and the check has to fail. `import` took the old core from memory, and QGIS did not see the edit.

That is why the check script has this line under `import`:

```python
importlib.reload(core)   # while we are still editing the core: always use the saved version
```

`importlib.reload` runs the module file again and updates it in memory [1][3]. With this line the same experiment gives the true answer:

```
bands as worked out by hand: False
```

The `reload` line is needed while we are editing the core and checking it straight away. In the plugin it will not be there: there the core does not change while it is working.

## Running it

We take one building, at 24.9 m, through both files:

| Where | What happens | Answer |
|---|---|---|
| `check_core.py`: `import linereach_core as core` | Python finds the core in the folder `scripts` and runs it: writes down the settings, defines five functions | the module is in memory under the name `core` |
| `check_core.py`: `importlib.reload(core)` | the core is run once more, from the saved file | a fresh version |
| `check_core.py`: `core.band_for_distance(24.9)` | a call of a function from the core | — |
| `linereach_core.py`, inside the function: `band2_from_m <= 24.9 < band2_to_m` | the boundaries are taken from the core: 10.0 and 25.0 | `return 2` |
| `check_core.py`: `bands.append(band)` | the answer has come back to the check script | the list holds `[1, 2, 2]` |

We open `check_core.py` in the console editor, make sure both files are saved and press **Run Script**:

```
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

## Checking the result a second way

**Before and after.** The 21 lines agree word for word with the output of the single file, including `bands as worked out by hand: True`. We spread the code over two files and did not change a single answer.

**The core really is silent.** Right after **Run Script** we type in the console:

```python
import linereach_core as core
```

```python
core.band_for_distance(24.9)
```

```
2
```

`import` printed nothing, and the function answered. The lines with `scripts_folder` are not needed here: the check script has just imported the core, and it is in memory. But if QGIS has been restarted in the meantime, we first run the two lines with `scripts_folder`.

**The check catches an edit of the core.** We open the core, change `band2_to_m = 25.0` to `25.1`, save the core, run the check script: `bands as worked out by hand: False`. The check script sees the fresh core thanks to `reload`, and the check can fail. We put back `25.0`, save, run: `True` again.

## Did you know

Almost every Python textbook has a line like this at the end of a file:

```python
if __name__ == "__main__":
    ...
```

Every module has a name, `__name__`. When a file is run with the command `python file.py`, Python calls it `"__main__"`, and when it is imported with `import`, the name is the module's name. So the code under such a check is carried out only when the file is run directly [1]. This way one file can be both a module and a script.

In the QGIS console this technique does not work. The console is built on the standard interactive Python interpreter, and its working namespace is called `'__console__'` [5]:

```python
__name__
```

```
'__console__'
```

```python
core.__name__
```

```
'linereach_core'
```

So the code under `if __name__ == "__main__":` simply does not run at **Run Script**, without a single error. That is why we do not mix the roles: the core is always a module, the check always a separate script.

## Programmer's secrets

**A module is silent.** At the top level of a module there are only names and functions. No `print`, no calculations: they would be carried out once, at the first `import`, and nobody would be expecting that output.

**A new session, two lines.** When working with the core from the console: first `scripts_folder` and `sys.path.append`. For **Run Script** they are not needed.

**A module name is a valid Python name.** The name written after `import` follows the language's rule for names: letters, digits and underscores, with no digit as the first character and no spaces or hyphens [9]. On top of that, by convention module names are short and all lower case, with underscores where they make the name easier to read [4]. So `check_core.py`, not `03-07 check core.py`: such a file cannot be imported with `import`.

**Save, then run.** QGIS runs an unsaved script from a temporary folder, and the core is not found.

**`reload` only while we are editing.** While the core is changing as we work, the line is needed. In the finished tool it will not be there.

**A core without QGIS.** `linereach_core.py` has not a single `import qgis`. So the core can be checked with ordinary Python, without a QGIS window, and later tests will check it.

## New terms

| Term | What it is in plain words |
|---|---|
| module | a `.py` file with settings and functions that other files import |
| script | a file that is run so that it calculates and shows something |
| `import` | import a module: find it, run it once, keep it in memory until the end of the session |
| `import … as …` | import under a short name: `import linereach_core as core` |
| `from … import …` | take individual names from a module: `from linereach_core import band_for_distance` |
| `sys.path` | the list of folders where Python looks for modules; lives for one session |
| `sys.modules` | the modules already imported in this session |
| `importlib.reload` | run a module again and update it in memory |
| session | the time from starting QGIS to closing it |
| module docstring | the string in triple quotation marks at the start of a file; `help(module)` shows it |
| `__name__` | the name of a module; for a file run directly it is `"__main__"`, in the QGIS console `"__console__"` |
| temporary file | a copy of an unsaved script that QGIS runs from a temporary folder |

## If something goes wrong

All the messages are from Python 3.12 inside QGIS 4.4.

**The module is not found:**

```
ModuleNotFoundError: No module named 'linereach_core'
```

We check, in order:
- in the console: whether the two lines with `scripts_folder` have been run in this session, and whether the project is open;
- at **Run Script**: whether the check script is saved, and whether it lies in the same folder as the core;
- whether there is a typo in the name (`import linereach_cor` gives the same message).

**The script was run unsaved, and the core is already in memory:**

```
ModuleNotFoundError: spec not found for the module 'linereach_core'
```

It stops at the line `importlib.reload(core)`. The core was imported earlier in this session, so `import` passed, but `reload` looks for the core file again and does not find it from the temporary folder. The cause is the same as for the message above: the script is not saved. We save it and run it again.

**A typo in the function name with `from … import`:**

```
ImportError: cannot import name 'band_for_distanse' from 'linereach_core' (…). Did you mean: 'band_for_distance'?
```

**The function is not in the module:**

```
AttributeError: module 'linereach_core' has no attribute 'is_near'
```

Either the function really is not there, or it has just been added but the core was not saved or `reload` was not done.

**`core.` forgotten in front of a function:**

```
NameError: name 'band_for_distance' is not defined
```

The function is no longer in the check script; it is in the core. We write `core.band_for_distance`.

**The core prints when imported.** Then part of the calculation or a `print` is still at its top level. We look for lines without a shift below the functions.

**An edit of the core is not seen, the answer is the old one.** There is no line `importlib.reload(core)` in the check script, or the core is not saved.

## Your data

Add your own distances and the bands worked out by hand to `check_core.py`, as before. Do not touch the core: your computation sheet changes, while the rule stays the same for everyone. If you want to see how the answer depends on the band boundaries, change a boundary in the core, save it and run the script. One run shows which buildings the boundary matters for.

## Three questions to think about

1. Why must there be no `print` at the top level of the core?

:::{dropdown} Answer
The top-level code of a module is carried out at the first `import` in a session, and only then. Printing from the core would appear at a random moment: at the first import from any script, plugin or test. At the second import it would not appear. A module should only provide the rules; what to show to a person, and when, is decided by the script.
:::

2. We changed a boundary in the core and saved it, and without `importlib.reload` the check script would have shown the old answer. Why?

:::{dropdown} Answer
The core was imported at the first run and stayed in memory. At the next run `import` takes the ready module from `sys.modules` and does not read the file. `importlib.reload` makes Python run the file again and take the saved version.
:::

3. After QGIS is restarted, `import linereach_core` in the console gives `ModuleNotFoundError`, while **Run Script** for the saved `check_core.py` works. Why?

:::{dropdown} Answer
Python looks for modules along the list of folders `sys.path`, and this list lives for one session. After a restart the folder `scripts` is not in it until we run the two lines with `scripts_folder` again. At **Run Script**, QGIS itself adds the folder where the script lies for the duration of the run, and the core lies next to it. But if the script is not saved, QGIS runs a temporary copy from another folder, and the core is again not found.
:::

## Three exercises

1. Add the function `is_near` to the core: it answers whether a building is closer than 25 m, that is, in band 1 or 2. Write it into the core after the function `count_by_band`, separated by two empty lines:

```python
def is_near(band: int | None) -> bool:
    """True if the building is closer than 25 m (bands 1 and 2)."""
    return band is not None and band <= 2
```

Save the core. In the console, import it, check `is_near` on bands 2, 3 and `None`, and count how many of the seven test distances are closer than 25 m. What happens if the core was already imported before the function was added?

:::{dropdown} Answer
If QGIS has been restarted, we first show the console the folder and import the core:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

```python
import linereach_core as core
```

If the core was imported before we added the function, the old version without it is in memory:

```python
core.is_near(2)
```

```
AttributeError: module 'linereach_core' has no attribute 'is_near'
```

We take the fresh version and check:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../scripts/linereach_core.py'>
```

```python
core.is_near(2), core.is_near(3), core.is_near(None)
```

```
(True, False, False)
```

```python
sum([core.is_near(core.band_for_distance(d)) for d in [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]])
```

```
3
```

Three buildings: 4.2, 10.0 and 24.9 m, as before.
:::

2. How many road classes in the core's table of speeds have a speed of 80 km/h, and which are they? Answer with one list comprehension over the dictionary `core.road_speeds_kmh`.

:::{dropdown} Answer
```python
[road for road, speed in core.road_speeds_kmh.items() if speed == 80]
```

```
['primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link', 'unclassified', 'road']
```

Eight classes. `items()` gives the "key – value" pairs, and we keep those where the value is 80. These are all the conventional roads outside built-up areas: under the Reglamento General de Circulación the limit for a lorry there is 80 km/h.
:::

3. What will `core.parse_voltage('400000;220000')` answer, and why exactly this number?

:::{dropdown} Answer
```python
core.parse_voltage('400000;220000')
```

```
400.0
```

`split(";")` cuts the text at the semicolon into `['400000', '220000']`, `[0]` takes the first piece, `int` turns it into the number 400,000 volts, and dividing by 1000 gives kilovolts. In an OpenStreetMap tag the highest voltage is written first, so that is the one we take to estimate the margin.
:::

## Notes and sources

1. Python Software Foundation, "The Python Tutorial", 6. Modules: More on Modules (a module is imported once per session, `importlib.reload`); Executing modules as scripts (`__name__ == "__main__"`). <https://docs.python.org/3/tutorial/modules.html>
2. Same, 6.1.2 The Module Search Path: where Python looks for modules, `sys.path`. <https://docs.python.org/3/tutorial/modules.html#the-module-search-path>
3. Python Software Foundation, "importlib", `importlib.reload`. <https://docs.python.org/3/library/importlib.html#importlib.reload>
4. G. van Rossum, B. Warsaw, A. Coghlan, "PEP 8 — Style Guide for Python Code": Package and Module Names. <https://peps.python.org/pep-0008/#package-and-module-names>
5. Python Software Foundation, "code — Interpreter base classes", `InteractiveInterpreter`: the name of the working namespace `'__console__'`. <https://docs.python.org/3/library/code.html>
6. QGIS, source code of the Python console, branch `release-4_4`, `python/console/console_sci.py`, method `runFile`: the script's folder is added to `sys.path` for the duration of the run. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_sci.py>
7. QGIS, `python/console/console_editor.py`, branch `release-4_4`, methods `runScriptCode` and `createTempFile`: an unsaved script is run from a temporary file. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_editor.py>
8. G. van Rossum, D. Goodger, "PEP 257 — Docstring Conventions": the module docstring. <https://peps.python.org/pep-0257/>
9. Python Software Foundation, "The Python Language Reference", Names (identifiers and keywords): which characters a name is made of; The import statement: `import` is followed by a name. <https://docs.python.org/3/reference/lexical_analysis.html#identifiers> ; <https://docs.python.org/3/reference/simple_stmts.html#the-import-statement>
