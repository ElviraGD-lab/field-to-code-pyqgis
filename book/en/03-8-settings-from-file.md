---
title: "Settings from a file: acceptance first, then calculation"
---

## Where we left off

We have two folders, and they lie side by side, in the same folder of the computer:

```text
<home>/
├── linereach/                      <- tool folder
│   ├── CHECKS.md
│   ├── config/
│   │   ├── distance_bands.csv
│   │   └── road_speeds.csv
│   └── docs/
└── linereach_lena/                 <- workspace
    ├── linereach_lena.qgz
    ├── data/
    ├── output/
    └── scripts/
        ├── 02_02_project.py
        ├── linereach_core.py
        └── check_core.py
```

Today we need seven of these files and folders. To avoid confusion, each has one name, and that is what we will call it until the end of the book:

| File or folder | What we call it | What it is |
|---|---|---|
| `linereach` | **tool folder** | the future plugin: documents, settings, checked code |
| `linereach_lena` | **workspace** | the QGIS project, data and trials for Lena |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace |
| `scripts/linereach_core.py` | **core** | a module: the settings and functions of LineReach; it prints nothing itself |
| `scripts/check_core.py` | **check script** | a file that imports the core, calculates on the test numbers and prints 21 lines, among them `bands as worked out by hand: True` |
| `config/distance_bands.csv` | **bands file** | a settings file: the boundaries and labels of the five distance bands |
| `config/road_speeds.csv` | **speeds file** | a settings file: the speed for each road class |

The core now has five functions: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band`, `segment_minutes`. If a sixth, `is_near`, was added to the core in an earlier exercise, we leave it: today it does no harm.

## Preparation: is the bands file in place?

The whole lesson is built on the bands file, so first we check that it is there. We open VS Code, in it **File → Open Folder…**, and choose the tool folder `linereach`. In the **Explorer** panel on the left there should be a folder `config`, and in it `distance_bands.csv`. We click the file. It has six lines:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

**If the folder `config` or the file is missing**, we create them now. We move the mouse over the folder name `LINEREACH` at the top of the **Explorer** panel, press **New Folder…** and name the folder `config`. We select it, press **New File…**, name the file `distance_bands.csv`, paste these six lines into it and save it (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux). We write the lines without spaces after the commas. In the fifth line there are two commas in a row between `100` and `beyond`: the fifth band has no upper boundary.

## What we want to know

At the moment the band boundaries are written in two places: in the bands file and in the core, as nine lines `band1_from_m = 0.0` and so on, plus the dictionary of labels `band_labels`. Two places for one rule is exactly what we moved away from when we made functions. If someone corrects the bands file and forgets the core, the tool will calculate by one set of boundaries and show another in the report.

Today the boundaries will stay only in the bands file, and the core will read them from there. But the file is written by a person, and people make mistakes: a letter O typed instead of a zero, a cell left out, a gap left between bands. So the core will not simply read the bands file but **accept** it: check every line against the band rule and, on an error, stop with an exact address.

The check of the lesson is twofold:
- the check script prints the same answers as before;
- a spoiled bands file stops the calculation with a message that shows at once which line is wrong and what is wrong in it.

## The picture of the lesson: accepting a field book

When a field book arrives at the office, nobody calculates from it straight away. First comes acceptance: are all the columns filled in, are the figures readable, is there no gap between stations, does the numbering run on. If something is wrong, the book is sent back with a note: "p. 3, column 'reading': illegible". The office does not make up the figure: an invented number would spoil everything calculated after it.

It is the same with the bands file:

```text
 distance_bands.csv          read_bands()                  band_for_distance()
 (the field book)      -->   (acceptance)            -->   (the calculation)
                             - is every cell readable?
                             - is the numbering 1, 2, 3...?
                             - no gap between bands?
                             - only the last band open?
                                   |
                                   | something is wrong
                                   v
                             STOP: "distance_bands.csv, line 3: '1O' is not a number"
```

| In the office | In Python |
|---|---|
| the field book | the bands file `distance_bands.csv` |
| find the book on the shelf | the path to the file: `Path` |
| open the book and close it after work | `with open(...)` |
| read the book column by column | the module `csv`: each line is a dictionary "column → entry" |
| an entry in pencil is not yet a number | a cell is always text; `float` makes a number from it |
| acceptance by the rules | the checks inside a new core function `read_bands` |
| send the book back with a note | `raise ValueError("...")` |
| "illegible" → a clear note of our own | `try` / `except` |

## First, one picture to correct

It seems natural that a good program should not fail with an error: if it sees a bad cell, it skips it and carries on. For settings this is wrong.

**In short:** an error in the settings should stop the calculation loudly, with an address. A quietly skipped error gives wrong numbers that look like right ones.

An example. In the second band line of the bands file there is `1O` instead of `10`: the letter O instead of a zero.

| | The program "does not fail" | The program stops |
|---|---|---|
| what it does with `1O` | skips the line or puts 0 | stops |
| what a person sees | a table of numbers, as usual | `distance_bands.csv, line 3: '1O' is not a number` |
| what happens to a building at 12 m | if the line was skipped, it falls into no band; if 0 was put, it falls into its own band only by chance. And nobody knows | no calculation until the file is fixed |
| what it costs to find the error | unknown: maybe it is never found | a minute: open the file, line 3 |

For a tool that is meant to help decide where to drive first, the silent variant is unacceptable. So today we learn not to avoid errors but to make them **loud and with an address**.

Where the new code goes: reading and accepting the bands file is a rule of the tool, and it needs no map, so it goes into the core. And the check script will take the path to the bands file from the QGIS project.

We type the building blocks in the console. We open the QGIS project `linereach_lena.qgz`, then **Plugins → Python Console**.

## Building block 1. Where the file lies: `Path`

A path to a file is not just text but an address made of parts: a folder, a folder inside it, a file inside that. Python has `Path` from the module `pathlib` for this [1]. In the QGIS console `Path` is already imported. In our own files we will import it with the line `from pathlib import Path`.

The starting point is the workspace. The QGIS project knows its address, so the project has to be open:

```python
project_folder = Path(QgsProject.instance().homePath())
```

```python
project_folder
```

```
PosixPath('/Users/<name>/linereach_lena')
```

On another computer the path will be different. All that matters is that the tool folder and the workspace lie side by side. `PosixPath` is how `Path` looks on macOS and Linux. On Windows it will be `WindowsPath('C:/...')` (from the documentation, not tested on our computer). From here on the code is the same on all systems.

A path has parts:

```python
project_folder.name
```

```
'linereach_lena'
```

```python
project_folder.parent
```

```
PosixPath('/Users/<name>')
```

`name` is the last part of the address, `parent` the folder in which it lies. Normally `parent` is the home folder. The tool folder lies next to the workspace, that is, inside the same `parent`. We build the address of the bands file:

```python
bands_file = project_folder.parent / 'linereach' / 'config' / 'distance_bands.csv'
```

```python
bands_file
```

```
PosixPath('/Users/<name>/linereach/config/distance_bands.csv')
```

The slash `/` between the parts is not division here but "go into": from the folder go into `linereach`, then into `config`, then take the file. On Windows Python itself puts backslashes into the address, and we always write `/` [1].

Before opening the file, we ask whether it is in place:

```python
bands_file.exists()
```

```
True
```

**If we get `False`**, there is no file at this address, and opening it is pointless: `open` will stop with `FileNotFoundError` and name the same address. We compare the address with what Finder on macOS, File Explorer on Windows or the file manager on Linux shows: do `linereach` and `linereach_lena` lie side by side, does `linereach` have a folder `config`, is the file named exactly so. If the file is missing, we create it as in "Preparation" and ask `exists()` again.

The name of the file and its extension:

```python
bands_file.name, bands_file.suffix
```

```
('distance_bands.csv', '.csv')
```

```text
<parent>                                                 <- project_folder.parent
├── linereach_lena                                       <- project_folder
│   └── linereach_lena.qgz
└── linereach
    └── config
        └── distance_bands.csv                           <- bands_file
```

Why do we build the address from the QGIS project instead of typing it out in full by hand? The full address starts with `/Users/<name>/...`, where `<name>` is the user name, different on every computer, and on Windows there is the drive `C:`. Built from the project, the address comes out right for everyone whose two folders lie side by side.

## Building block 2. Open and read: `with open` and `csv`

A file is opened, read and, without fail, closed. An open file takes up a place in the system, and a forgotten close is a common error. So files are opened with `with`: it closes the file itself when the block ends, even if an error happens inside [3].

There is no need to split a CSV at the commas by hand: Python has the module `csv` [2]. Its `DictReader` takes the first line of the file as the column names, and gives each following line as a dictionary "column → entry". First we import the module, as a command of its own:

```python
import csv
```

A `with` block takes two lines. In the console, after the first line, the one with the colon, `...` appears: the console is waiting for the continuation. We type the second line shifted by four spaces, and then press **Enter** once more, on an empty line: that is how the console knows the block is finished.

```python
with open(bands_file, encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))

```

We go through the line with `with`:
- `open(bands_file, ...)` opens the file;
- `encoding='utf-8'` – the encoding in which the letters are written. We always give it: otherwise on Windows Python may choose a different encoding (from the documentation, not tested on our computer);
- `newline=''` is what the documentation of the module `csv` tells us to do: it handles the line endings itself [2];
- `as f` – the open file gets the name `f`;
- the colon and the shift, as with `for` and `def`: everything shifted works with the open file.

In the second line `csv.DictReader(f)` reads the file column by column, and `list(...)` collects all the lines it gives into one list.

There are five lines: the header is not among them.

```python
len(rows)
```

```
5
```

```python
rows[0]
```

```
{'band': '1', 'from_m': '0', 'to_m': '10', 'label': 'under or beside the conductors'}
```

```python
rows[4]
```

```
{'band': '5', 'from_m': '100', 'to_m': '', 'label': 'beyond 100 m'}
```

We look at the quotation marks: `'1'`, `'0'`, `'10'`. **All entries are text**, even the digits. A file does not know what a number is; it holds only characters. The band number also came as text, `'1'`, while in the dictionary of labels the key was the number `1`: a number and a one-digit text are different keys. So the number will have to be turned into a number too. And for the fifth band `to_m` is an empty text `''`.

The file is already closed: the `with` block has ended.

```python
f.closed
```

```
True
```

## Building block 3. Text into a number, and an empty cell

`float` makes a number from text:

```python
float(rows[0]['to_m'])
```

```
10.0
```

But not from an empty cell, and not from the letter O:

```python
float(rows[4]['to_m'])
```

```
ValueError: could not convert string to float: ''
```

```python
float('1O')
```

```
ValueError: could not convert string to float: '1O'
```

These two errors are deliberate: in the console we can keep typing after them. They are two different cases, and they have to be handled differently:

| Cell | What it means | What we do |
|---|---|---|
| `'10'`, `' 25 '` | a number, perhaps with spaces | remove the spaces at the edges, turn it into a number |
| `''` | the column is empty on purpose: the last band has no upper boundary | answer `None`, a dash |
| `'1O'` | an error in the field book | stop and say where |

The spaces at the edges are removed by the text method `strip`:

```python
' very close '.strip()
```

```
'very close'
```

There is a catch with the third row of the table. `float` already stops, but its message `could not convert string to float: '1O'` does not say the main thing: in which file and on which line. To catch an error and replace its note with our own, there is the pair `try` / `except` [4]. It is a block of four lines: we type it with the shifts as written, and after the last line press **Enter** once more, on an empty line.

```python
try:
    float('1O')
except ValueError:
    print('not a number')

```

```
not a number
```

It reads like this: "**try** to carry out what is under `try`; if a `ValueError` happens there, carry out what is under `except` **instead** of stopping". The error is caught, and the program goes on.

But catching an error in order to go on is exactly what we must not do: the picture of the lesson says that a bad cell must stop the calculation. We catch it only in order to **stop again, but with our own note**. For this there is `raise`, "raise an error". This gives us a new core function, `to_number`. We will write it into the core in "Into the file"; for now we read it with our eyes:

```python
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
```

Step by step, for three cells:

| Line of the function | `' 25 '` | `''` | `'1O'` |
|---|---|---|---|
| `text = text.strip()` | `'25'` | `''` | `'1O'` |
| `if text == "": return None` | no | **yes** → `None`, end | no |
| `try: return float(text)` | **`25.0`**, end | — | a `ValueError` |
| `except ValueError: raise ...` | — | — | **stop** with our note |

`where` is the second parameter, "where we are": the file name and the line number. The function itself does not know where the cell came from; whoever calls it tells it.

`from None` at the end means "do not show the original `float` error". Our note already explains it, and two errors in a row only confuse.

We can check `to_number` in the console at the end of the lesson, once it is in the core.

## Building block 4. Our own acceptance: `raise` by the band rule

The cells can be read – that does not yet mean the field book is right. The bands file may hold real numbers and still break the band rule. For example, `3,30,50,close`: everything can be read, but between 25 and 30 metres there is a gap. A building at 27 m falls nowhere.

So after reading we check the whole field book. We turn the band rule from the tool's specification [6] into a list of checks:

| What we check | Why | Note on an error |
|---|---|---|
| the header columns are exactly `band, from_m, to_m, label` | otherwise the code looks for the wrong columns | `the columns must be [...], found [...]` |
| the numbers run 1, 2, 3… in order | a band's number is its name in the reports | `bands must be numbered 1, 2, 3... in order` |
| each has a `from_m` | there is always a lower boundary | `from_m is empty` |
| the first starts at 0 m | otherwise buildings right by the line fall nowhere | `the first band must start at 0 m` |
| each starts where the previous one ended | neither a gap nor an overlap | `starts at 30.0 m, but the band before ends at 25.0 m` |
| only the last has no upper boundary | otherwise nothing could come after it | `only the last band may have no upper boundary` |
| the upper boundary is greater than the lower one | a band cannot be empty or turned inside out | `to_m must be greater than from_m` |

Each check is an `if` and a `raise`, for example:

```python
if number > 1 and band["from_m"] != bands[number - 2]["to_m"]:
    raise ValueError(f"{where}: starts at {band['from_m']} m, but the band before ends at {bands[number - 2]['to_m']} m")
```

`raise` stops the function at once, like `return`, only instead of an answer it raises an error. The lines below are not carried out, and neither is the whole calculation. In the example `number` is the number of the band in order, from one, while positions in a list are counted from zero, so the previous band is `bands[number - 2]`.

For the note to name the line of the file, we need the line number. It is given by the built-in function `enumerate`, "number them" [5]:

```python
list(enumerate(['a', 'b', 'c'], start=2))
```

```
[(2, 'a'), (3, 'b'), (4, 'c')]
```

It gives pairs "number, element". We start at 2 because the first line of the file is the header, and band 1 is written on the second line. The two parts of each pair, like the pairs of a dictionary in a loop over `items()`, are laid out into two names: `for line_number, row in enumerate(...)`.

## Building block 5. How to read an error message

When `raise` stops the calculation, Python prints a **traceback**: through which lines of which files the code went before the error. Here is what happens if, in the second band line of the bands file, we type `1O` instead of `10` and run the check script:

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../scripts/check_core.py", line 15, in <module>
    bands = core.read_bands(bands_file)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 91, in read_bands
    "from_m": to_number(row["from_m"], where),
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 69, in to_number
    raise ValueError(f"{where}: '{text}' is not a number") from None
ValueError: distance_bands.csv, line 3: '1O' is not a number
```

The marks `^^^` under a line of code show which part of it was running when the error happened.

**We read it from the bottom up** [4]:

```text
ValueError: distance_bands.csv, line 3: '1O' is not a number   <- 1. WHAT went wrong (read this first)
  File ".../linereach_core.py", line 69, in to_number           <- 2. WHERE it stopped
  File ".../linereach_core.py", line 91, in read_bands          <- 3. who called it
  File ".../check_core.py", line 15, in <module>                <- 4. ...and who called that: our script
"most recent call last"                                         <- the newest step is at the bottom
```

1. **The last line says what happened.** It already holds everything we need: the file, the line, the bad entry. Most often there is no need to read further.
2. **The line above it says where it stopped**: the function `to_number`, line 69 of the core.
3. **Higher up is who called whom**: `to_number` was called by `read_bands`, and that was called by the check script on line 15.

The first line of the traceback, `File "<input>", line 1`, is the service line `exec(...)` with which QGIS runs the script. Line numbers may be different on another computer, for example if the core has comments of its own or empty lines above these functions. In the scheme above the lines with the `^^^` marks are left out, to keep it short.

If we had not caught the `float` error, the last line would read `could not convert string to float: '1O'`: what is wrong is clear, but not where. The whole work of building block 3 is there so that the very first line of the traceback we read answers both "what" and "where".

## Into the file

### The core

We open the core `scripts/linereach_core.py` in the console editor (the **Show Editor** button on the Python Console panel, then open the file) and change four things.

1. **Under the module description**, two import lines: `from pathlib import Path` (for a type hint) and `import csv` (for reading).
2. **From the settings we remove** the nine boundary lines `band1_from_m … band5_from_m` and the dictionary of labels `band_labels`: they now live only in the bands file. The speeds `road_speeds_kmh` stay in the core for now. In the comment above the settings we change the lines about the bands, as in the text below.
3. **We add two functions** after `parse_voltage`: `to_number` from building block 3, and `read_bands`, which reads the bands file and accepts it by the table of building block 4.
4. **We change `band_for_distance`**: instead of five `if`s with the boundaries written into the core, it receives the bands as a second parameter and goes through them with a loop. The rule is the same: the lower boundary belongs, the upper one does not. Only now there are as many bands as there are in the bands file.

And one small thing: the parameter of `count_by_band` was called `bands`. Now `bands` is the bands from the bands file, so the list of answers by building we rename `building_bands`, so that two different lists are not confused.

If the core has `is_near`, we leave it in place. The whole core:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings and functions and prints nothing.
Scripts use it with "import linereach_core as core".
"""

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


def read_bands(path: Path) -> list[dict]:
    """Distance bands from config/distance_bands.csv, checked before use.

    One dict per band: band, from_m, to_m (None for the last band), label.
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
            bands.append({
                "band": int(band_number),
                "from_m": to_number(row["from_m"], where),
                "to_m": to_number(row["to_m"], where),
                "label": row["label"].strip(),
            })

    if not bands:
        raise ValueError(f"{path.name}: no bands")
    for number, band in enumerate(bands, start=1):
        where = f"{path.name}, band {band['band']}"
        if band["band"] != number:
            raise ValueError(f"{where}: bands must be numbered 1, 2, 3... in order")
        if band["from_m"] is None:
            raise ValueError(f"{where}: from_m is empty")
        if number == 1 and band["from_m"] != 0:
            raise ValueError(f"{where}: the first band must start at 0 m")
        if number > 1 and band["from_m"] != bands[number - 2]["to_m"]:
            raise ValueError(f"{where}: starts at {band['from_m']} m, but the band before ends at {bands[number - 2]['to_m']} m")
        if number < len(bands) and band["to_m"] is None:
            raise ValueError(f"{where}: only the last band may have no upper boundary")
        if band["to_m"] is not None and band["to_m"] <= band["from_m"]:
            raise ValueError(f"{where}: to_m must be greater than from_m")
    return bands


def band_for_distance(distance_m: float, bands: list[dict]) -> int | None:
    """Distance band of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    for band in bands:
        if band["from_m"] <= distance_m and (band["to_m"] is None or distance_m < band["to_m"]):
            return band["band"]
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

`read_bands` step by step, from top to bottom:

| Part | What it does |
|---|---|
| `with open(...) as f:` | opens the field book; closes it itself when the block ends |
| `reader = csv.DictReader(f)` | reads the file column by column; the first line holds the column names |
| `if reader.fieldnames != columns: raise` | first we check the header: if the columns are wrong, reading further is pointless |
| `for line_number, row in enumerate(reader, start=2):` | through the lines of the file, with the line number |
| `where = f"{path.name}, line {line_number}"` | the address for the notes: "file, line" |
| `to_number(...)` for the three numeric columns | text → number, empty → `None`, error → stop with an address |
| `"band": int(band_number)` | the number came as the text `'1'`, `to_number` gave `1.0`, and `int` makes a whole `1` from it, like the keys of the labels |
| `bands.append({...})` | the band, as a dictionary, goes into the list |
| `if not bands: raise` | Python counts an empty list as "no": the file has no bands at all, there is nothing to calculate with |
| the second loop `for number, band in enumerate(bands, start=1):` | the field book has been read in full; we check the band rule by the table of building block 4 |
| `return bands` | we get here only if all the checks have passed |

Why are the checks in two places rather than one? A cell can be checked while its line is being read. But a gap between bands is visible only when both this band and the previous one exist. So first we read everything, then we check the links.

`band_for_distance` step by step, for a building at 24.9 m:

| Pass of the loop | Band | `from_m <= 24.9`? | `to_m is None or 24.9 < to_m`? | Result |
|---|---|---|---|---|
| 1 | 1: 0–10 | yes | 24.9 < 10 – no | next |
| 2 | 2: 10–25 | yes | 24.9 < 25 – yes | `return 2` |

We save the core: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux.

### The check script

We open the check script `scripts/check_core.py` and change four places.

1. **The header.** We replace the third comment line at the top: the check script now needs the QGIS project to be open, since it takes the address of the bands file from it.
2. **Under `import importlib`** we add `from pathlib import Path`.
3. **In "Take the data"**, as the first lines, come the address of the bands file and the reading of the bands. If the bands file is bad, the check script stops here, before any calculation. This is "acceptance first, then calculation".
4. **In "Check the input"** we print the bands that were read: a person sees by which boundaries the calculation will run. In the calculation, `band_for_distance` receives the bands as a second parameter, the list of answers is called `building_bands`, and the labels for the table are collected from the bands file. The table at the end is printed by the loop `for band_number in band_labels:` instead of the earlier `range(1, 6)`: a loop over a dictionary gives its keys in the order in which they were written [7], and `range(1, 6)` no longer fits, because there are now as many bands as there are in the bands file.

The whole check script:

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
    if band["to_m"] is None:
        print(f"band {band['band']}: from {band['from_m']} m and more, {band['label']}")
    else:
        print(f"band {band['band']}: from {band['from_m']} m to {band['to_m']} m, {band['label']}")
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
    band_labels[band["band"]] = band["label"]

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

The QGIS project `linereach_lena.qgz` has to be open: the check script takes the address from it. We save both files, the core and the check script. We open the check script in the editor and press **Run Script**:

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

Now that the core is in memory, we check `to_number` in the console on the three cells from building block 3. The check script has just imported the core, so the lines with `scripts_folder` are not needed now. But if QGIS has been restarted in the meantime, we first show the console where the core lies, with two lines, one at a time:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

We import the core under the name `core`:

```python
import linereach_core as core
```

And we check the three cells:

```python
core.to_number(' 25 ', 'test')
```

```
25.0
```

```python
print(core.to_number('', 'test'))
```

```
None
```

```python
core.to_number('1O', 'test')
```

```
ValueError: test: '1O' is not a number
```

## Checking the result a second way

**Before and after.** The last 21 lines agree word for word with the earlier output of the check script, including `bands as worked out by hand: True`. Six lines of "Check the input" have been added: the bands file and the five bands by which the calculation runs. The boundary at 25.0 m still sends a building into the third band: the rule has moved into the bands file and has not changed.

**Acceptance catches errors.** We open the bands file in VS Code and spoil it in four ways, one at a time. Each time we save the bands file and run the check script. The core does not change, so it does not need saving. The last line of the traceback:

| What we spoiled in the bands file | Last line of the traceback |
|---|---|
| `2,1O,25,very close` (the letter O) | `ValueError: distance_bands.csv, line 3: '1O' is not a number` |
| `3,30,50,close` (a gap at 25–30 m) | `ValueError: distance_bands.csv, band 3: starts at 30.0 m, but the band before ends at 25.0 m` |
| `2,10,,very close` (an empty upper boundary not on the last band) | `ValueError: distance_bands.csv, band 2: only the last band may have no upper boundary` |
| `from` instead of `from_m` in the header | `ValueError: distance_bands.csv: the columns must be ['band', 'from_m', 'to_m', 'label'], found ['band', 'from', 'to_m', 'label']` |

After each spoiling we put the line back as it was. Each time the calculation did not start, and the last line of the traceback said at once where to look. And if the bands file is renamed, it is `open` itself that stops:

```
FileNotFoundError: [Errno 2] No such file or directory: '/Users/<name>/linereach/config/distance_bands.csv'
```

We do not catch this error: its standard note already names the full address, and we could not say it better.

We give the bands file back its old name and the original six lines, save it and run the check script: `True` again.

## Did you know

`with` guarantees that the file is closed even if an error happened inside the block [3]. We look at `read_bands`: the `raise` from the header check stands inside the `with` block. The function stops in the middle of reading, but the file is still closed: `with` does this on any exit from the block, normal or through an error. Without `with` such code would leave the file open every time it found an error, that is, exactly when a person runs it again and again while correcting the field book.

## Programmer's secrets

**An error with an address is better than a silent answer.** If a function cannot honestly read a setting, it stops and names the file, the line and the entry.

**We catch only to add an address.** A `try` / `except` after which the calculation quietly carries on hides the error. Our `except` catches one error, `ValueError`, and at once raises it again, but more clearly.

**Acceptance first, then calculation.** Reading the settings is the first lines of the check script. A bad field book does not reach the calculation.

**The last line of the traceback first.** We read a traceback from the bottom up, and most often go no further than the first line we read.

**We build the address, we do not write it out.** `project_folder.parent / "linereach" / ...` works on any computer where the two folders lie side by side. An address written out in full works on one computer only.

**One rule, one place.** The band boundaries now live only in the bands file. They can be changed without opening the code, and the robustness check from the rules of checking comes down to a copy of the bands file with other numbers.

## New terms

| Term | What it is in plain words |
|---|---|
| path | the address of a file or folder made of parts: `Path`, the parts joined with `/` |
| `parent`, `name`, `suffix` | the folder in which the path lies; its last part; the file extension |
| `exists()` | whether such a file or folder exists |
| `with open(...) as f:` | open a file for the duration of the block; it closes itself, even on an error |
| encoding | how letters are written in a file as bytes; ours is always `utf-8` |
| `csv.DictReader` | reads a CSV column by column: the first line holds the column names, the others become dictionaries |
| `strip` | remove the spaces at the edges of a text |
| `enumerate` | number the elements: pairs "number, element" |
| exception | a stop of the program with a type and a note: `ValueError`, `FileNotFoundError` |
| `try` / `except` | try; if such-and-such an error happens, do something else |
| `raise` | stop the work with our own error and note |
| `from None` | at `raise`, do not show the original, caught error |
| traceback | what Python prints when it stops: the route through the lines of the files to the error; read from the bottom up |
| settings file | a file with numbers that the tool takes rather than keeping in the code; ours are the bands file and the speeds file |

## If something goes wrong

All the messages are from Python 3.12 inside QGIS 4.4.

**The bands file is not found:**

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../scripts/check_core.py", line 15, in <module>
    bands = core.read_bands(bands_file)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 78, in read_bands
    with open(path, encoding="utf-8", newline="") as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/Users/<name>/linereach/config/distance_bands.csv'
```

We check: whether the tool folder has a folder `config` with `distance_bands.csv` in it ("Preparation"); whether the tool folder and the workspace lie side by side; whether the folders and the file have exactly these names; whether the QGIS project `linereach_lena.qgz` is open – the address is built from it.

**A cell holds something that is not a number:**

```
ValueError: distance_bands.csv, line 3: '1O' is not a number
```

We open the bands file and look at line 3. Common causes are the letter O instead of a zero, or a stray character.

**An empty cell where there should not be one:**

```
ValueError: distance_bands.csv, band 2: only the last band may have no upper boundary
```

Only the upper boundary of the last band may be empty: two commas in a row, `5,100,,beyond 100 m`.

**A gap or an overlap:**

```
ValueError: distance_bands.csv, band 3: starts at 30.0 m, but the band before ends at 25.0 m
```

The lower boundary of each band equals the upper boundary of the previous one. A decimal comma gives the same message, only about another band. In the line `2,12,5,25,very close` the comma in the number `12,5` cuts it into two cells, and the cells to the right shift: the lower boundary becomes 12 and the upper one 5. The check script stops with `band 2: starts at 12.0 m, but the band before ends at 10.0 m`. A comma in the upper boundary is more treacherous: the line `2,10,25,5,very close` passes the acceptance. The extra, fifth cell is set aside by the module `csv` [2]; the boundaries are read as 10 and 25, and the label becomes `5`. It can be noticed only by eye, in the "Check the input" line: `band 2: from 10.0 m to 25.0 m, 5`. In a settings file we write fractional numbers with a point: `12.5`.

**A line has fewer than four cells:**

```
AttributeError: 'NoneType' object has no attribute 'strip'
```

This message comes from Python itself, not from a note of ours, so it names neither the file nor the line. It appears when a line of the bands file is missing a cell, for example `2,10,25` without the label. In place of the missing cell the module `csv` puts `None` [2], and `None` has no method `strip`. We open the bands file and count the commas: every line has three.

**A `float` error without our note:** if the last line of the traceback is `could not convert string to float`, a number from the file is being read without going through `to_number`. We read all numbers from settings files only through it.

**`TypeError: band_for_distance() missing 1 required positional argument: 'bands'`:** the function was called the old way, with a distance only. Now it also needs the bands: `core.band_for_distance(distance_m, bands)`.

**`AttributeError: module 'linereach_core' has no attribute 'read_bands'`:** the core is not saved, or the check script has no line `importlib.reload(core)`.

## Your data

In the folder `config`, make a copy of the bands file under another name, for example `distance_bands_test.csv`, with other boundaries: 0–15, 15–30, 30–60, 60–120 and beyond 120 m. In the check script, change the file name in the line `bands_file`. Run it. If the line `bands as worked out by hand` shows `False`, that is right: the answer by hand was worked out for the old boundaries. Work it out again for the new ones and compare. This is what the robustness check from the tool's rules of checking looks like: the same buildings, other boundaries – and you can see which buildings the boundary touches. Leave the bands file itself alone, and afterwards put the name in the check script back.

## Three questions to think about

1. Why does the core stop on the cell `1O` instead of skipping it or putting 0?

:::{dropdown} Answer
A boundary that is skipped or replaced with zero gives wrong bands, while the calculation looks as usual. Nobody will know that some buildings fell into no band at all, or into their own only by chance. A stop with an address costs a minute of work: open the file, fix the line. For a tool that is meant to help decide where to drive first, a silent error is unacceptable.
:::

2. Why does `to_number` catch the `ValueError` if it raises the error again at once anyway?

:::{dropdown} Answer
To change the note. `float` says only that the text is not a number. Our note also says in which file and on which line. The error stays an error, the calculation still stops, but the last line of the traceback answers both "what" and "where".
:::

3. Why does the check "no gap between bands" stand not in the loop that reads the lines but after it?

:::{dropdown} Answer
A gap is a link between two bands: the lower boundary of this one and the upper boundary of the previous one. While reading one line, we see only that line. So first we read the whole field book, then we check the links between the entries.
:::

## Three exercises

1. Write in the console a function `read_speeds(path)` that reads the speeds file `linereach/config/road_speeds.csv` into a dictionary "road class → speed". Read the speed through `core.to_number`, and do not let an empty speed through. Does what was read agree with the dictionary `core.road_speeds_kmh` in the core?

:::{dropdown} Answer
First we run the check script: after it, the console has `core` and `project_folder`. We type the commands one at a time. The function definition is a multi-line block: after its last line we press **Enter** once more, on an empty line.

```python
import csv
```

```python
speeds_file = project_folder.parent / 'linereach' / 'config' / 'road_speeds.csv'
```

```python
def read_speeds(path):
    speeds = {}
    with open(path, encoding='utf-8', newline='') as f:
        for line_number, row in enumerate(csv.DictReader(f), start=2):
            where = f'{path.name}, line {line_number}'
            speed = core.to_number(row['speed_kmh'], where)
            if speed is None:
                raise ValueError(f'{where}: speed_kmh is empty')
            speeds[row['road_class'].strip()] = speed
    return speeds

```

```python
speeds = read_speeds(speeds_file)
```

```python
len(speeds), speeds['tertiary'], speeds['track']
```

```
(16, 80.0, 30.0)
```

```python
speeds == core.road_speeds_kmh
```

```
True
```

Sixteen classes, and everything agrees. For Python `80.0 == 80` is true: a fractional and a whole number with the same value are equal. So the dictionary of speeds can also be moved from the core into the speeds file, like the bands.
:::

2. Why is one loop enough for the new `band_for_distance` instead of five `if`s, and what will it answer for `1000000` m and for `−1` m?

:::{dropdown} Answer
The five `if`s were five bands written into the code. Now the bands come as a list, and the loop asks each one the same question: "the lower boundary belongs, the upper one does not". There can be any number of bands, and the code does not change.

```python
core.band_for_distance(1000000, bands)
```

```
5
```

```python
print(core.band_for_distance(-1.0, bands))
```

```
None
```

The fifth band has no upper boundary, so any large distance falls into it. A negative one is stopped by the first check of the function, before the loop.
:::

3. With one list comprehension, collect the upper boundaries of all the bands from `bands`. What stands in the last place, and why?

:::{dropdown} Answer
```python
[band['to_m'] for band in bands]
```

```
[10.0, 25.0, 50.0, 100.0, None]
```

In the last place stands `None`: for the fifth band the column `to_m` in the bands file is empty, and `to_number` honestly answered with a dash, not an invented number.
:::

## Notes and sources

1. Python Software Foundation, "pathlib — Object-oriented filesystem paths". <https://docs.python.org/3/library/pathlib.html>
2. Python Software Foundation, "csv — CSV File Reading and Writing": `DictReader`, opening a file with `newline=''`. <https://docs.python.org/3/library/csv.html>
3. Python Software Foundation, "The Python Tutorial", 7.2 Reading and Writing Files: `with` closes the file even if an error happened inside. <https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files>
4. Python Software Foundation, "The Python Tutorial", 8. Errors and Exceptions: `try` / `except`, `raise`, an exception inside an exception and `from None`. <https://docs.python.org/3/tutorial/errors.html>
5. Python Software Foundation, "Built-in Functions": `enumerate`, `float`. <https://docs.python.org/3/library/functions.html>
6. LineReach, settings file `config/distance_bands.csv` and the tool's specification `docs/SPEC.md` (section 4, the band rule). <https://github.com/ElviraGD-lab/linereach>
7. Python Software Foundation, "Built-in Types", Mapping Types — dict: a loop over a dictionary goes through its keys (`iter(d)`); a dictionary keeps the order of writing. <https://docs.python.org/3/library/stdtypes.html#mapping-types-dict>
