---
title: "The tool becomes a plugin"
site:
  hide_footer_links: true
---

## Where we left off

LineReach is the folder `linereach`: the core with the rules, the QGIS layer module, and the algorithm module with the algorithm "Distance to power lines" and the LineReach group. To make the algorithm appear in the Processing Toolbox panel, each time we went through four steps in the console: we added the tool folder to `sys.path`, imported the algorithm module, created the group and handed it to the Processing registry. When we closed QGIS, the group disappeared, and the next time everything started again from the beginning.

For us this is bearable. For an engineer at a network company or a fire service it is not: such a person will not open the console. What they need is one file that is installed through a QGIS menu, after which the tool is simply there. In QGIS there is one way to do this: a **plugin**.

Today the tool folder becomes a plugin. The calculation does not change by a single line, and at the end we check this: the same algorithm, installed as a plugin, must give the same numbers in QGIS 4.4 and in QGIS 3.44.

Files of the lesson. There are six new names:

| File | What we call it | What it is |
|---|---|---|
| `linereach/metadata.txt` | **plugin description file** | new file: the name, the version, and which versions of QGIS it is for |
| `linereach/__init__.py` | **package file** | new file: it makes the folder a Python package and gives QGIS the plugin |
| `linereach/linereach_plugin.py` | **plugin module** | new file: a class that adds the LineReach group and takes it away |
| `linereach_lena/output/linereach.zip` | **plugin archive** | new file: the tool folder as one file; this is what is installed in QGIS |
| `output/run_report_plugin_qgis44.txt`, `output/run_report_plugin_qgis344.txt` | **run reports from the plugin** | the reports of two runs: in QGIS 4.4 and in QGIS 3.44 |
| `output/distances_plugin_qgis344.gpkg` | **buildings layer from QGIS 3.44** | the result of the run in QGIS 3.44, saved to a file for comparison |

Today we edit two files:

| File | What changes in it | Where in the lesson |
|---|---|---|
| the algorithm module `linereach/linereach_algorithm.py` | three edits: a new import line, the import of the neighbouring modules, the version | building block 4 |
| `linereach/README.md` | three new rows of the table of files and a new section on installing | building block 5 |

We do not touch the core `linereach_core.py` or the QGIS layer module `linereach_qgis.py` today.

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. On the platform, the tool's specification says: a Processing algorithm, packaged as a plugin, with no Python dependencies beyond QGIS itself, for QGIS 3.44 and 4.x [1]. We have the algorithm, and it has been checked in two versions of QGIS. We do not have the packaging.

Today what goes into the plugin is what is already in the tool folder: one algorithm, the distance and the band. The travel time, the urgency, the line sections and the grid are still calculated by scripts in the workspace `linereach_lena`; they will become algorithms in the next step, and then version 0.4 will be ready. That is why the version of the plugin today is `0.4.dev0`: work on the way to 0.4.

## Preparation

**We open QGIS 4.4 afresh.** If QGIS is open and in this session we have already registered the LineReach group from the console, we close QGIS and open it again, with the project `linereach_lena.qgz`. Today the group must be added by the plugin, and a second group with the same name would get in its way.

**QGIS 3.44** has been installed next to 4.4 since we checked the algorithm module in two versions. It will be needed in building block 8.

**The tool folder is clean.** In the VS Code terminal, from the folder `linereach`:

```
git status
```

The answer should be `nothing to commit, working tree clean`. We will build the plugin archive from the Git history, so it matters to know that there are no forgotten edits in the folder.

## What we want to know

What has to be added to the tool folder so that QGIS finds LineReach by itself, switches it on at start-up and switches it off when a tick is removed, and whether the plugin calculates the same as the module calculated from the console.

The picture of the lesson:

```
linereach/                      tool folder, Git repository
  metadata.txt                  who it is and for which versions of QGIS
  __init__.py                   classFactory(iface) -> the plugin object
  linereach_plugin.py           initProcessing, initGui, unload
  linereach_algorithm.py        the LineReach group and the algorithm
  linereach_qgis.py, linereach_core.py, config/
        |
        |  git archive
        v
linereach_lena/output/linereach.zip
        |
        |  QGIS: Plugins -> Install from ZIP
        v
<QGIS profile folder>/python/plugins/linereach/     a copy; QGIS works with it
        |
        v
Processing Toolbox: LineReach -> Distance to power lines
```

The diagram reads from top to bottom. Three new files appear in the tool folder. From the state of the folder recorded in Git, one file is built: the archive. QGIS unpacks the archive into its plugins folder and from then on works with this copy. Every time QGIS starts, it adds the LineReach group to the Processing Toolbox panel by itself.

Eight building blocks:

1. **What QGIS calls a plugin.** A folder, two required files, five actions of QGIS.
2. **The description file.** `metadata.txt`, and how Python reads it.
3. **The package and the plugin.** `__init__.py` and the plugin module.
4. **The algorithm module inside the package.** Importing the neighbours, and the version in one place.
5. **Recording and the archive.** Tests, README, commit, `git archive`.
6. **Installing in QGIS 4.4.** From ZIP; switching on and off.
7. **Running from the plugin.** A comparison with the earlier report.
8. **QGIS 3.44.** The same archive, the same comparison.

The check of the lesson: for all 4183 buildings the distance, the band and the line source from the plugin in QGIS 3.44 and 4.4 coincide; the total by band is the same as before packaging: 53, 175, 395, 950 and 2610.

## Data for this lesson

There are no new data. The algorithm calculates on the same layers of the project `linereach_lena.qgz`: the residential buildings `residential_buildings` (4183) and the lines `lines_btn` and `lines_osm` [6, 7, 8].

## Building block 1. What QGIS calls a plugin

A Python plugin for QGIS is a folder. It lives in the user's plugins folder: inside the QGIS profile folder, at the path `python/plugins`. Each folder there is one plugin, and the name of the folder is the name by which QGIS and Python know it. The folder must contain two files: `metadata.txt` and `__init__.py` [2].

What QGIS does with such a folder is written in its own code [4]. There are five actions:

| No. | When | What QGIS does | What the folder needs for it |
|---|---|---|---|
| 1 | at start-up | it reads the `metadata.txt` of every folder: the name, the version, the limits of the QGIS versions | the file `metadata.txt` |
| 2 | if the plugin is switched on | it imports the folder as a Python package: `import linereach` | the file `__init__.py` |
| 3 | right after the import | it calls the package function `classFactory(iface)` and keeps the object it returned | the function `classFactory` in `__init__.py` |
| 4 | next | it calls the method `initGui()` of this object | a class with the method `initGui` |
| 5 | when the plugin is switched off or QGIS is closed | it calls the method `unload()` of the object | the method `unload` |

`iface` is the same object of the QGIS window through which the console talks to the window. QGIS passes it to the plugin so that the plugin can add buttons and menus. We do not need buttons: LineReach lives in the Processing Toolbox panel.

We compare this with what we did by hand:

| Our steps in the console | Who does this in the plugin |
|---|---|
| `sys.path.append(str(tool_folder))` | QGIS: the plugins folder is already in `sys.path` |
| `import linereach_algorithm` | QGIS imports the package `linereach`, and the package imports its own modules |
| `provider = linereach_algorithm.LineReachProvider()` | the method `initProcessing` of the plugin class |
| `registry.addProvider(provider)` | the same method |

There is no new calculation here. A plugin is how we tell QGIS: "here is what to do on start, and here is what to take away when I am switched off".

The profile folder has one feature that matters today: it is different for QGIS 3 and QGIS 4. A plugin installed in QGIS 4.4 will not appear in QGIS 3.44, and the other way round. We will install it twice.

We make sure that there is no LineReach group in QGIS now. In the QGIS 4.4 console:

```python
registry = QgsApplication.processingRegistry()
```

```python
registry.providerById("linereach") is None
```

```
True
```

`providerById` looks in the Processing registry for a group by its short name; `None` means there is no such group. QGIS has only just been opened, and we have registered nothing from the console.

**In short:** a plugin is a folder in the plugins folder of the profile with two required files; QGIS reads the description, imports the folder, gets the plugin object from `classFactory` and calls its `initGui` when it is switched on and `unload` when it is switched off.

## Building block 2. The description file: `metadata.txt`

We start with the file that QGIS reads first.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | VS Code, the list of files on the left | click the folder `linereach`, then the button **New File…** | a name box has appeared |
| 2 | the name box | type `metadata.txt` and press **Enter** | the file has opened empty on the right; in the list it stands next to `linereach_core.py` |
| 3 | the file `metadata.txt` | type the text below and save | the text is in the file |

```ini
[general]
name=LineReach
description=Residential buildings near overhead power lines, and how long help takes to reach them
about=For one municipality: the distance from every residential building to the nearest overhead power line, the distance band and a run report. Everything that depends on the place is an input. The tool measures consequences, not the probability of a line failure.
version=0.4.dev0
qgisMinimumVersion=3.44
qgisMaximumVersion=4.99
author=Elvira Gayanova
email=204414890+ElviraGD-lab@users.noreply.github.com
repository=https://github.com/ElviraGD-lab/linereach
tracker=https://github.com/ElviraGD-lab/linereach/issues
hasProcessingProvider=yes
```

In the lines `author`, `email`, `repository` and `tracker` we write our own name, our own address and our own repository. Each entry takes one line, however long it is: `about` is one line.

| Line | What it says | Required [2] |
|---|---|---|
| `[general]` | the name of the section; QGIS looks for the entries precisely in the section `general` | yes |
| `name` | the name of the plugin, as a person will see it in the Plugins window | yes |
| `description` | one short phrase about the plugin | yes |
| `about` | more detail: what it does and what it does not do | yes |
| `version` | the version of the plugin; ours is `0.4.dev0`, work on the way to 0.4 | yes |
| `qgisMinimumVersion` | the oldest version of QGIS in which the plugin works | yes |
| `qgisMaximumVersion` | the newest | no, but we need it, see below |
| `author`, `email` | who the author is and where to write to them; we used the address that GitHub gives in place of a personal email | yes |
| `repository` | where the code is | yes |
| `tracker` | where to report errors | no |
| `hasProcessingProvider` | "the plugin has Processing algorithms" [3]; for such plugins the QGIS code has a separate call, `initProcessing`, which loads the algorithms alone, without the window [4] | no |

Which entries are required is said in the table of entries in the QGIS documentation [2]; `qgisMaximumVersion`, `tracker` and `hasProcessingProvider` are optional in it.

**The version limits.** QGIS compares its own version with the two limits and switches the plugin on only if its version lies between them: 3.44 ≤ 4.4.0 ≤ 4.99. The upper limit can be left out, but then QGIS fills it in by itself: the first digit of the lower limit and `.99`, that is, `3.99` [4]. QGIS 4.4 will call such a plugin incompatible and will not switch it on. With the line `qgisMaximumVersion=4.99` we say: checked in the fourth series too. This is true: we checked the algorithm module in both versions, and today we check it once more.

**How Python reads this file.** The `metadata.txt` format is old and simple: a section in square brackets, and under it lines of "key=value". Such files are called INI files, and Python has a ready module for them, `configparser`. We are going to need it shortly, so first we try it in the console.

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
import configparser
```

```python
metadata = configparser.ConfigParser()
```

`ConfigParser()` creates an empty object that can read such files. The file is given to it by the method `read`:

```python
found = metadata.read(tool_folder / "metadata.txt", encoding="utf-8")
```

```python
len(found)
```

```
1
```

`found` holds a list: the names of the files that `read` managed to read [5]. We gave it one file, and there is one in the list. What is in the file:

```python
metadata.sections()
```

```
['general']
```

```python
metadata["general"]["version"]
```

```
'0.4.dev0'
```

First the section, then the key: like a dictionary inside a dictionary.

```python
metadata["general"]["qgisMinimumVersion"]
```

```
'3.44'
```

The answer is in quotes: the number `3.44` came as text. With `configparser` this is so for any value, and if we need a number we convert it ourselves [5]. For a version, text is what we need.

Now the main thing to know about `read`. We give it a file that does not exist:

```python
missing = configparser.ConfigParser()
```

```python
missing.read(tool_folder / "no_such_file.txt", encoding="utf-8")
```

```
[]
```

There is no error, and the list is empty. That is how `read` is designed: it does not report a missing file, and the only way to find out is from the list [5]. So after `read` we check the input ourselves: an empty list means there is no file.

**In short:** `metadata.txt` is an INI file with the section `general`; QGIS takes from it the name, the version and the limits of the QGIS versions; without `qgisMaximumVersion=4.99` the plugin will not switch on in QGIS 4; Python reads such a file with the module `configparser`, and a missing file has to be checked for ourselves.

## Building block 3. The package and the plugin

**The package.** Until now the files in the folder `linereach` were separate modules: each was imported by its own name, `import linereach_core`. A **package** is a folder of modules that Python imports as a whole, by the name of the folder; the modules inside get compound names: `linereach.linereach_core`. The sign by which Python recognises a package is the file `__init__.py` in the folder; its code runs when the package is imported [9].

Inside a package, a module refers to its neighbour through a dot. `from . import linereach_core` means "take the module `linereach_core` from this same package", and `from .linereach_algorithm import LineReachProvider` means "take the class from the module `linereach_algorithm` of this same package". The dot is precisely "this same package". Such an import is called a **relative** import [9].

We create the file `__init__.py` in the folder `linereach` (two underscores, `init`, two underscores) in the same way as `metadata.txt`:

```python
"""LineReach as a QGIS plugin: QGIS imports this folder as a package and asks it for the plugin."""


def classFactory(iface):
    """Called by QGIS when it loads the plugin; gives back the plugin object."""
    from .linereach_plugin import LineReachPlugin
    return LineReachPlugin(iface)
```

| Line | What it does |
|---|---|
| `def classFactory(iface):` | a function with the name that QGIS looks for in the package; the name must not be changed |
| `from .linereach_plugin import LineReachPlugin` | takes the plugin class from the neighbouring module; the import stands inside the function, so the QGIS parts are loaded only when QGIS itself has asked for the plugin |
| `return LineReachPlugin(iface)` | creates the plugin object and gives it to QGIS |

**The plugin module.** Now the file `linereach_plugin.py`, also in the folder `linereach`. It has two parts.

The first part is the header, the import and the start of the class:

```python
"""LineReach plugin: adds the LineReach group to the Processing Toolbox and takes it away.

A module: it defines the plugin class, and prints nothing.
The algorithms and their group live in linereach_algorithm.py next to this file.
"""

from qgis.core import QgsApplication

from .linereach_algorithm import LineReachProvider


class LineReachPlugin:
    """The object QGIS keeps while the plugin is switched on."""

    def __init__(self, iface):
        self.iface = iface
        self.provider = None
```

A class is a form, and `__init__` is the function that Python calls when it fills in a new sheet. The sheet has two columns: `iface`, the object of the QGIS window, and `provider`, the LineReach group. Until the group has been added, the column holds `None`.

The second part is three methods, right under `__init__`. Under the line `self.provider = None` we leave one empty line, put the cursor on the next line at the very beginning, in the first column, and insert the block. The four-space indent is already in the block itself: if the cursor stands with an indent, the first line `def initProcessing(self):` will move eight spaces to the right, and Python will answer `IndentationError`. After inserting, all three `def` lines should stand exactly under `def __init__`:

```python
    def initProcessing(self):
        """Add the LineReach group to the Processing Toolbox."""
        provider = LineReachProvider()
        if QgsApplication.processingRegistry().addProvider(provider):
            self.provider = provider

    def initGui(self):
        """Called by QGIS when the plugin is switched on in the QGIS window."""
        self.initProcessing()

    def unload(self):
        """Called by QGIS when the plugin is switched off: take the group away."""
        if self.provider is not None:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None
```

| Method | Who calls it | What it does |
|---|---|---|
| `initProcessing` | our `initGui`; QGIS itself, when the algorithms are needed without the window | creates the group and gives it to the Processing registry; these are the same two lines we typed in the console |
| `initGui` | QGIS, when the plugin is switched on in the window | in our case it only calls `initProcessing`: there are no buttons or menus |
| `unload` | QGIS, when the plugin is switched off | takes the group out of the registry |

This is also how a plugin with algorithms is built in the QGIS documentation: the group is kept in a column of the object, `initGui` calls `initProcessing`, and `unload` takes the group away [3]. The group is written into `self.provider` for a reason we already know: the registry does not hold on to the group by itself, and without a name Python would throw it away.

One line is our own: `if ... addProvider(provider):`. `addProvider` answers `True` if the group has been added, and `False` if a group with that short name is already in the registry. On `False` we do not keep the group, and then `unload` takes nothing away: the plugin does not touch someone else's group.

**In short:** `__init__.py` makes the folder a package and holds `classFactory`; the plugin module holds a class with three methods; the neighbouring modules of the package are taken through a dot.

## Building block 4. The algorithm module inside the package

The algorithm module `linereach/linereach_algorithm.py` was written as a separate module, and now it is part of a package. There are three edits, all at the beginning of the file.

**The first: an import line.**

*Why.* The module is going to read the version from `metadata.txt`, and for that it needs `configparser`.

*Where.* The block of standard-library imports, right under the module header. The new line goes between `pathlib` and `hashlib`.

Before:

```python
from datetime import datetime
from pathlib import Path
import hashlib
import platform
```

After:

```python
from datetime import datetime
from pathlib import Path
import configparser
import hashlib
import platform
```

*What changed.* One line was added: `import configparser`.

**The second: the import of the neighbouring modules.**

*Why.* `import linereach_core` worked as long as we ourselves added the tool folder to `sys.path`. QGIS adds to `sys.path` the plugins folder, not the folder of each plugin, and Python will not find a module named `linereach_core` there: its name is now `linereach.linereach_core`.

*Where.* Two lines under the block `from qgis.PyQt.QtCore import QMetaType`.

Before:

```python
import linereach_core as core
import linereach_qgis
```

After:

```python
from . import linereach_core as core
from . import linereach_qgis
```

*What changed.* In both lines `import` was replaced with `from . import`. The names `core` and `linereach_qgis` stayed the same, so nothing further down in the file needs changing.

**The third: the version.**

*Why.* The changelog records that version 0.3 is ready, while the algorithm module still has `"0.2"`, and this number goes into every run report. The version number lived in two places, and one of them was forgotten. With the plugin there would be three places: `metadata.txt` as well. We keep one, `metadata.txt`, which QGIS reads, and the algorithm module takes the number from there.

*Where.* Three lines right under the import of the neighbouring modules: the comment, `TOOL_VERSION` and `BANDS_FILE`.

Before:

```python
# Version of LineReach as PEP 440 writes it.
TOOL_VERSION = "0.2"
BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"
```

After:

```python
TOOL_FOLDER = Path(__file__).resolve().parent
BANDS_FILE = TOOL_FOLDER / "config" / "distance_bands.csv"

# The version of LineReach is written in one place, metadata.txt, as PEP 440 writes it:
# "0.4.dev0" is the work towards version 0.4.
metadata = configparser.ConfigParser()
if not metadata.read(TOOL_FOLDER / "metadata.txt", encoding="utf-8"):
    raise FileNotFoundError(f"no metadata.txt in {TOOL_FOLDER}")
TOOL_VERSION = metadata["general"]["version"]
```

*What changed.* The folder of the module got the name `TOOL_FOLDER`, and `BANDS_FILE` is built from it: the path is the same as before. `TOOL_VERSION` is no longer written in the code; it is read from the description file with the same lines we tried in the console. `if not metadata.read(...)` is a check of the input: an empty list means there is no file, and the module stops with a clear message. After the block there are two empty lines before the line `def sha256_of`, as before.

We save the file. This edit has a price: the algorithm module can no longer be imported on its own, with the line `import linereach_algorithm`. The dot in `from . import` requires a package. The core and the QGIS layer module are not affected: they take nothing from their neighbours, and the scripts of the workspace `linereach_lena`, which import `linereach_core` and `linereach_qgis`, work as before.

**In short:** in a package the neighbouring modules are taken with `from . import`; the version number is written once, in `metadata.txt`, and the algorithm module reads it from there.

## Building block 5. Recording and the archive

**Tests.** We did not touch the core, but an `__init__.py` has appeared in the folder, and the habit is the same: before recording into the history we run the tests. In the VS Code terminal, from the folder `linereach`, with the same command as always:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

The last lines of the answer:

```
Ran 16 tests in 0.002s

OK
```

Sixteen tests, as before. The time in the answer is different for every run.

**Edits: README.** We open `linereach/README.md`. There are two edits.

**The first: new rows of the table of files.**

*Why.* The table names all the files of the tool; the three new ones must be in it.

*Where.* The table of files, the row `linereach_algorithm.py`. We put the cursor at the end of this row, press **Enter** and write three new rows.

Before:

```markdown
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

After:

```markdown
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
| `__init__.py` | makes the folder a Python package and gives QGIS the plugin |
| `metadata.txt` | what QGIS reads about the plugin: name, version, the versions of QGIS it runs in |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

*What changed.* Three rows appeared between the rows `linereach_algorithm.py` and `tests/test_core.py`.

**The second: a section on installing.**

*Why.* A person who opens the repository should learn from the README how to install the tool.

*Where.* In front of the section `## Status`. We put the cursor at the beginning of the line `## Status` and insert the block below in front of it. Between the block and the line `## Status` there is one empty line.

```markdown
## Install

LineReach is a QGIS plugin for QGIS 3.44 and 4.x. There is no release yet, so it is installed from a ZIP file of this repository:

    git archive --format=zip --prefix=linereach/ --output=linereach.zip HEAD

In QGIS: Plugins, Manage and Install Plugins, Install from ZIP. The algorithms appear in the Processing Toolbox, in the group LineReach.
```

*What changed.* A new section `## Install` of three paragraphs; the line with the command starts with four spaces, which is how Markdown shows it as code. The section `## Status` does not change: version 0.3 is ready, and the next one is in progress.

We save the file.

**Recording it in the history.**

```
git status
```

The answer shows two modified files, `README.md` and `linereach_algorithm.py`, and three new ones: `__init__.py`, `linereach_plugin.py`, `metadata.txt`.

```
git add README.md linereach_algorithm.py __init__.py linereach_plugin.py metadata.txt
git commit -m "LineReach as a QGIS plugin: metadata, package and plugin class; the version in one place"
git push
```

**The archive.** QGIS installs a plugin from a ZIP file that holds the plugin folder. We will not build such a file by hand, by compressing the folder in Finder or in File Explorer: everything in the folder would get into the archive, including `__pycache__` and the service folder `.git`. Git has a command that builds an archive from the recorded state [10]:

```
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

| Part of the command | What it means |
|---|---|
| `git archive` | build an archive from the files recorded in the history |
| `--format=zip` | the format of the archive |
| `--prefix=linereach/` | every path in the archive starts with `linereach/`: inside the archive everything lies in the folder `linereach`; the slash at the end is required |
| `--output=../linereach_lena/output/linereach.zip` | where to write the file: one level above the tool folder, in the folder `output` of the workspace |
| `HEAD` | which state to take: the last commit |

The command prints nothing. Exactly what is recorded in the last commit goes into the archive: an edit that was not recorded will not get into the archive. That is why the commit came before the archive.

We check the archive from the QGIS console. We gave the console the names `registry`, `project` and `tool_folder` in building blocks 1 and 2. The console remembers names only while it is open: if QGIS or the console has been closed since then, the names are gone, and the line with `project` will answer `NameError: name 'project' is not defined`. In that case we first bring them back, with the same three lines:

```python
registry = QgsApplication.processingRegistry()
```

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

The standard-library module `zipfile` reads the table of contents of an archive without unpacking it:

```python
import zipfile
```

```python
zip_file = Path(project.homePath()) / "output" / "linereach.zip"
```

```python
names = zipfile.ZipFile(zip_file).namelist()
```

```python
len(names)
```

```
23
```

Twenty-three entries: 19 files and 4 folders. Do they all lie inside the folder `linereach`:

```python
all(name.startswith("linereach/") for name in names)
```

```
True
```

`all` answers `True` if the condition holds for every element. What lies directly in the folder `linereach`, no deeper:

```python
[name for name in names if name.count("/") == 1]
```

```
['linereach/', 'linereach/.gitignore', 'linereach/CHANGELOG.md', 'linereach/CHECKS.md', 'linereach/README.md', 'linereach/__init__.py', 'linereach/linereach_algorithm.py', 'linereach/linereach_core.py', 'linereach/linereach_plugin.py', 'linereach/linereach_qgis.py', 'linereach/metadata.txt']
```

Both required files are there, and `__pycache__` and `.git` are not. The archive also holds things the plugin does not need in order to work: documents, tests. For installing it on our own computer this does no harm; what goes into a release archive is decided at release time.

**In short:** the tests passed, the README and the code were recorded in one commit; the plugin archive was built from this commit with the command `git archive`, with the folder `linereach/` inside.

## Building block 6. Installing in QGIS 4.4

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS 4.4 | **Plugins → Manage and Install Plugins…** | the **Plugins** window has opened |
| 2 | the list on the left | **Install from ZIP** | on the right, the box **ZIP file** and the button **Install Plugin** |
| 3 | the button `…` to the right of the box **ZIP file** | choose `linereach_lena/output/linereach.zip` → **Open** | the path to the archive is in the box |
| 4 | the button **Install Plugin** | press it | a window with a warning: a plugin from an untrusted source can harm the computer; QGIS asks whether to continue |
| 5 | the warning window | **Yes**: we wrote this plugin ourselves | the message **Plugin installed successfully** appears in the Plugins window for a few seconds |
| 6 | the list on the left | **Installed**, then a click on the row **LineReach** | **LineReach** is in the list, with a tick to the left of the name; on the right, the description of the plugin |
| 7 | the Plugins window | **Close** | the window is closed |
| 8 | the **Processing Toolbox** panel | type `LineReach` in the search box | the group **LineReach**, with the algorithm **Distance to power lines** in it |

The warning in step 4 is worth reading seriously. A plugin is Python code that QGIS runs with the user's rights: it can read and delete files. From ZIP we install only what we trust.

```{figure} ../images/ch10-02-install-from-zip.png
:alt: The Plugins window of QGIS 4.4, the page Install from ZIP: the box ZIP file holds the path to `linereach.zip`, and below it is the button Install Plugin
:width: 80%

The Plugins window of QGIS 4.4, the page Install from ZIP: the box ZIP file holds the path to `linereach.zip`, and below it is the button Install Plugin.
```

```{figure} ../images/ch10-02-installed-linereach.png
:alt: The Plugins window of QGIS 4.4, the list Installed: the row LineReach, with a tick, is selected; on the right the name, the description, the links bug tracker and code repository, the author and the line Installed version 0.4.DEV0
:width: 80%

The Plugins window of QGIS 4.4, the list Installed: the row LineReach, with a tick, is selected; on the right the name, the description, the links bug tracker and code repository, the author and the line Installed version 0.4.DEV0.
```

The right-hand part of the window in the second screenshot is our `metadata.txt`, line by line: the heading from `name`, under it `description`, a paragraph from `about`, the links **bug tracker** and **code repository** from `tracker` and `repository`, the author from `author`, the version from `version`. The window shows the version in capital letters, `0.4.DEV0`; in the file and in the run report it stays as written, `0.4.dev0`.

```{figure} ../images/ch10-02-toolbox-linereach.png
:alt: The Processing Toolbox panel of QGIS 4.4: LineReach is typed in the search box, and under it is the group LineReach with the algorithm Distance to power lines
:width: 80%

The Processing Toolbox panel of QGIS 4.4: LineReach is typed in the search box, and under it is the group LineReach with the algorithm Distance to power lines.
```

The group has appeared, and we typed nothing into the console. We look at the same thing from the console. QGIS keeps the list of switched-on plugins in the module `qgis.utils`:

```python
"linereach" in qgis.utils.active_plugins
```

```
True
```

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.dev0'
```

`pluginMetadata` gives an entry from the plugin's `metadata.txt`: QGIS has read our file. The objects of the switched-on plugins are kept in the dictionary `qgis.utils.plugins`:

```python
type(qgis.utils.plugins["linereach"]).__name__
```

```
'LineReachPlugin'
```

This is the object that `classFactory` returned. And the group in the registry:

```python
provider = registry.providerById("linereach")
```

```python
[algorithm.id() for algorithm in provider.algorithms()]
```

```
['linereach:distances']
```

**Which folder QGIS works with.** We import the package and ask where it lies:

```python
import linereach
```

```python
Path(linereach.__file__).parent.parent.name
```

```
'plugins'
```

```python
Path(linereach.__file__).parent == tool_folder
```

```
False
```

The package lies in the folder `plugins` of the profile, and it is not our tool folder. QGIS works with a copy unpacked from the archive. An edit in the tool folder will not reach QGIS until we record it in the history, build a new archive and install it in the same way: when a plugin is installed again, QGIS replaces the plugin folder as a whole [4].

Inside the copy, the modules carry compound names:

```python
linereach.linereach_algorithm.core.__name__
```

```
'linereach.linereach_core'
```

The core is loaded as a module of the package: the relative import worked.

**Switching off and on.** We check the method `unload`.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS 4.4 | **Plugins → Manage and Install Plugins…** → **Installed** | the list of installed plugins |
| 2 | the row **LineReach** | remove the tick | the LineReach group has disappeared from the Processing Toolbox panel |

We leave the Plugins window open, and in the console:

```python
"linereach" in qgis.utils.active_plugins
```

```
False
```

```python
registry.providerById("linereach") is None
```

```
True
```

QGIS called `unload`, and the group left the registry. Now we put the tick back:

```python
registry.providerById("linereach") is None
```

```
False
```

The group is back in its place: QGIS imported the package again and called `classFactory` and `initGui`. We close the Plugins window. The name `provider` in the console is left over from the earlier group, which has already been taken away; we do not use it any more, and when we need the group we take it from the registry afresh.

**In short:** the plugin is installed from the archive through the Plugins window; QGIS unpacks it into the plugins folder of the profile and works with this copy; the tick in the list calls `unload` and `initGui`.

## Building block 7. Running from the plugin

We run the algorithm in the same way as we ran it from the module: the same layers, the same note on the territory and the dates of the data. We write the report into a new file.

```python
output_folder = Path(project.homePath()) / "output"
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(output_folder / "run_report_plugin_qgis44.txt")})
```

```python
output_44 = result["OUTPUT"]
```

We read the report as a list of lines:

```python
report_44 = (output_folder / "run_report_plugin_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_44[1]
```

```
'tool: LineReach 0.4.dev0, algorithm linereach:distances'
```

The version in the report comes from `metadata.txt`. The last line of the report is the total:

```python
report_44[-1]
```

```
'result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}'
```

The same 53, 175, 395, 950 and 2610. We compare the whole report with the report `run_report_qgis44.txt` that the same algorithm wrote in QGIS 4.4 before packaging, when we ran the module from the console:

```python
before = (output_folder / "run_report_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, before) if line != other]
```

```
['tool', 'run', 'buildings']
```

Three lines are different, and each can be explained. `tool` is the tool version: `0.2.dev0` then (that report was written while version 0.2 was still in progress), `0.4.dev0` now. `run` is the time of the run. `buildings` is the line about the buildings file with its checksum: the file `buildings.gpkg` has changed since then, the building times layers and the building urgency layer were added to it, and the checksum is calculated over the whole file. The layer `residential_buildings` in it is the same as before, and the total confirms it. The lines about the lines, the bands file, the coordinate system, and the line with the total, coincided.

**In short:** the algorithm from the plugin gave the same total as the module before packaging; in the report only the version, the time and the checksum of the buildings file, to which layers have been added since, have changed.

## Building block 8. QGIS 3.44

We install the same archive in the second version. We do not close QGIS 4.4: the layer `output_44` is waiting in it.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | Finder on macOS, the **Start** menu on Windows, the applications menu on Linux | start QGIS 3.44 | the QGIS 3.44 window has opened |
| 2 | QGIS 3.44 | **Plugins → Manage and Install Plugins… → Install from ZIP** → the same `linereach.zip` → **Install Plugin** → **Yes** | the message **Plugin installed successfully** appears for a few seconds |
| 3 | the Plugins window | **Installed** on the left; look at the list and press **Close** | **LineReach** is in the list, with a tick |
| 4 | QGIS 3.44 | **Project → Open…** → `linereach_lena.qgz` | the same project has opened; QGIS 3.44 warns that the project was saved in a newer version |
| 5 | QGIS 3.44 | **Plugins → Python Console** | the Python console of QGIS 3.44 has opened |

We do not save the project opened in 3.44. In the QGIS 3.44 console:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.dev0'
```

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances']
```

The plugin is switched on here too: QGIS 3.44 read the same version limits, 3.44 ≤ 3.44.16 ≤ 4.99. We run it with the same layers; we save the result layer to a file, because the memory of QGIS 3.44 cannot be seen from QGIS 4.4.

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": str(output_folder / "distances_plugin_qgis344.gpkg"), "REPORT": str(output_folder / "run_report_plugin_qgis344.txt")})
```

```python
report_344 = (output_folder / "run_report_plugin_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344[-1]
```

```
'result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}'
```

We close QGIS 3.44: **QGIS → Quit QGIS** on macOS, **Project → Exit QGIS** on Windows and Linux; if QGIS asks whether to save the project, we decline.

We go back to the QGIS 4.4 console. First the reports:

```python
report_344 = (output_folder / "run_report_plugin_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

Only the time of the run and the version of QGIS are different. Now every building. The layer from QGIS 3.44, and a dictionary "cadastral reference → feature":

```python
layer_344 = QgsVectorLayer(str(output_folder / "distances_plugin_qgis344.gpkg"), "plugin_qgis344", "ogr")
```

```python
by_id = {f["localId"]: f for f in layer_344.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.0
```

```python
sum(1 for f in output_44.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

```python
sum(1 for f in output_44.getFeatures() if f["line_source"] != by_id[f["localId"]]["line_source"])
```

```
0
```

The largest difference in distance is zero; not one building has a different band or line source.

**In short:** one archive was installed in QGIS 3.44 and 4.4 without a single edit; for all 4183 buildings both versions gave exactly the same.

## Checking the result a second way

We have compared the plugin with itself: with an earlier report of the same algorithm, and with another version of QGIS. There is also an independent calculation. The bands layer `buildings_bands` in the project was calculated not by the algorithm but by the distance script, before the algorithm module existed. We compare with it, in the QGIS 4.4 console:

```python
bands_layer = project.mapLayersByName("buildings_bands")[0]
```

```python
by_id = {f["localId"]: f for f in bands_layer.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.004999104114972397
```

Half a centimetre, and no more. The reason is known: the script wrote the distance into the layer with two decimal places, while the algorithm keeps it in full. Rounding to the centimetre shifts a number by half a centimetre at most. The bands:

```python
sum(1 for f in output_44.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

Not one difference. Three comparisons, with the earlier report, with QGIS 3.44 and with the script, say one thing: the packaging did not change the calculation.

## Did you know

The upper version limit in `metadata.txt` is not a formality. A plugin written for QGIS 3 that lacks this line will not switch on in QGIS 4: QGIS fills in `3.99` for it [4]. The reason is something we have already seen with our own eyes: QGIS 3.44 is built on Qt 5 and QGIS 4.4 on Qt 6, and code written for one series may not work in the other. So QGIS does not decide for the author. The author checks the plugin in the new series and raises the limit, and the line `qgisMaximumVersion=4.99` is the author's signature under the words "checked". Our check is building blocks 7 and 8 of this lesson.

## Programmer's secrets

**One number, one place.** The version number stood in the changelog and in the code, and the code fell one version behind. A third place, `metadata.txt`, would have made it worse. The rule is the same as for the road speeds and the bands: a value is written once, and everything else reads it.

**The archive comes from a commit, not from the folder.** `git archive` takes only what is recorded in the history. The Python cache, drafts and stray files do not get into the archive, and for every archive we can say which commit it corresponds to.

**QGIS works with a copy.** After installing there are two folders: the working one, where we make edits, and the copy in the profile, which QGIS runs. If an edit "does not work", the first question is whether the new archive has been installed.

**A plugin does not touch what is not its own.** `unload` takes away only what the plugin itself added. That is why `initProcessing` keeps the group only when the registry has really accepted it.

**The input is checked even for the standard library.** `read` from `configparser` does not report a missing file. One line `if not ...: raise` turns silence into a clear message.

## New terms

| Term | What it is |
|---|---|
| plugin | a folder of Python code in the plugins folder of the QGIS profile, which QGIS switches on by itself at start-up |
| profile folder | the folder where QGIS keeps the user's settings and plugins; it is different for QGIS 3 and QGIS 4 |
| plugin description file, `metadata.txt` | an INI file with the name, the version and the limits of the QGIS versions |
| INI file | a text settings file: sections in square brackets and lines of "key=value" |
| `configparser` | a module of the Python standard library for reading INI files |
| package | a folder of modules with an `__init__.py` file, which Python imports by the name of the folder |
| relative import | importing a neighbouring module of the same package through a dot: `from . import linereach_core` |
| `classFactory` | the package function that QGIS calls to get the plugin object |
| `initGui`, `unload` | methods of the plugin object: QGIS calls them when the plugin is switched on and off |
| `initProcessing` | the method that adds the algorithm group; QGIS can also call it without the window |
| plugin archive | a ZIP file that holds the plugin folder |
| `git archive` | a Git command: build an archive from a state recorded in the history |

## If something goes wrong

**The plugin does not switch on, and the last line of the QGIS message is `ModuleNotFoundError: No module named 'linereach_core'`**: the old import `import linereach_core as core` is still in the algorithm module. We change it to `from . import linereach_core as core`, record a commit, build the archive again and install it.

**`NameError: name 'project' is not defined`** (or `registry`, `tool_folder`, `output_44`): the console or QGIS was closed, and the names given earlier are gone. We type again the line in which that name appeared: for `project`, `registry` and `tool_folder` they are gathered in building block 5; `output_44` comes from running the algorithm in building block 7.

**`ImportError: attempted relative import with no known parent package`**: the algorithm module is being imported the old way, with the line `import linereach_algorithm` from the console. It is now part of a package: `import linereach`, then `linereach.linereach_algorithm`.

**The plugin does not switch on, and QGIS calls it incompatible: `Plugin designed for QGIS 3.44 - 3.99`**: the line `qgisMaximumVersion=4.99` is missing from `metadata.txt`.

**`The Zip file is not a valid QGIS python plugin. No root folder was found inside.`**: the archive was built without `--prefix=linereach/`: the files lie at the root of the archive, not in a folder.

**The plugin is switched on, but there is no LineReach group in the panel**: in this QGIS session the group had already been registered from the console, and the registry refused the second one. We close QGIS and open it again.

**`IndexError: list index out of range` in the QGIS 3.44 console, in the line with the layer `residential_buildings`**: the project `linereach_lena.qgz` is not open in QGIS 3.44, and there is no layer with that name.

**`FileNotFoundError: no metadata.txt in ...`**: this is our own message from the algorithm module: the description file was not recorded in the history and did not get into the archive. We check `git status`.

**The run report shows the old version**: QGIS is running the old copy. We build the archive from the new commit and install it once more.

## Your data

- `metadata.txt` has your name, your address and your repository.
- After installing, `qgis.utils.pluginMetadata("linereach", "version")` answers with the same number that stands in the run report.
- The total of the run from the plugin coincides with the total of your earlier report; you can explain every line of the report that differs.
- The plugin is installed in both of your versions of QGIS, and for all the buildings they gave exactly the same.

## Three questions to think about

1. Why did the line `import linereach_core as core` work from the console, and why would it stop working in the plugin?

:::{dropdown} Answer
In the console we ourselves added the tool folder to `sys.path`, and Python found the file `linereach_core.py` in it. QGIS adds to `sys.path` the plugins folder, and the folder `linereach` in it is a package; a module inside the package is called `linereach.linereach_core`, and from inside the package it is taken through a dot.
:::

2. We edited the algorithm module in the tool folder and saved the file. Why does QGIS calculate the old way?

:::{dropdown} Answer
QGIS runs the copy in the plugins folder of the profile, unpacked from the archive. The edit has to be recorded in a commit, a new archive built with the command `git archive`, and that archive installed through **Install from ZIP**.
:::

3. Why does `initProcessing` have the condition `if ... addProvider(provider):`?

:::{dropdown} Answer
`addProvider` answers `False` if a group with that name is already in the registry. Then the plugin does not keep it, and `unload` takes nothing away. Without the condition, `unload` would try to take away a group that the plugin did not add.
:::

## Three exercises

1. Which Python files are in the plugin archive? Find them from the archive's table of contents, without unpacking it.

:::{dropdown} Answer
The names that end in `.py`:

```python
[name for name in names if name.endswith(".py")]
```

```
['linereach/__init__.py', 'linereach/linereach_algorithm.py', 'linereach/linereach_core.py', 'linereach/linereach_plugin.py', 'linereach/linereach_qgis.py', 'linereach/tests/test_core.py']
```

Six files: five modules of the plugin and the tests of the core.
:::

2. Which cell of the European 1 km grid holds the point with the coordinates x = 3,040,500, y = 2,363,500 in EPSG:3035? Answer with two functions of the core.

:::{dropdown} Answer
The core is still imported from the tool folder under its own name:

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
x0, y0 = core.grid_cell(3040500, 2363500)
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2363E3040'
```

This is the cell of Lena with the largest number of residential buildings.
:::

3. How many residential buildings of Lena stand closer than 25 m to a line, that is, in the first two distance bands, and how many dwellings do they hold? Count it from the layer `output_44`.

:::{dropdown} Answer
A sum with a condition:

```python
sum(1 for f in output_44.getFeatures() if f["band"] <= 2)
```

```
228
```

```python
sum(f["numberOfDwellings"] for f in output_44.getFeatures() if f["band"] <= 2)
```

```
397
```

228 buildings: the 53 and 175 from the total of the report; they hold 397 dwellings.
:::

## Notes and sources

1. LineReach: the specification `docs/SPEC.md` (section 8, platform), the version plan `docs/ROADMAP.md`. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Documentation, PyQGIS Developer Cookbook, "Structuring Python Plugins": the required files of a plugin, the function `classFactory`, the table of entries of `metadata.txt`. Page of version 3.44, accessed 28.12.2026. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/plugins/plugins.html>
3. QGIS Documentation, PyQGIS Developer Cookbook, "Writing a Processing plugin": the methods `initProcessing`, `initGui`, `unload`, the entry `hasProcessingProvider=yes`. Accessed 28.12.2026. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/processing.html>
4. QGIS 4.4.0, the program code on our computer, read on 28.12.2026: `qgis/utils.py` (loading, switching on and switching off a plugin), `pyplugin_installer/installer.py` (installing from ZIP, messages), `pyplugin_installer/installer_data.py` (the default upper version limit).
5. Python, standard library documentation, `configparser`: the method `read` returns the list of files read and skips those that could not be opened; values are stored as text. <https://docs.python.org/3/library/configparser.html>
6. Dirección General del Catastro, INSPIRE Buildings, Lena, release of 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
7. Instituto Geográfico Nacional, BTN, theme "Energia", release of 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
8. OpenStreetMap, Geofabrik extract for Asturias, data up to 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
9. Python, The Python Tutorial, section 6.4 "Packages" and 6.4.2 "Intra-package References": the file `__init__.py`, importing through a dot. <https://docs.python.org/3/tutorial/modules.html>
10. Git, documentation of the command `git archive`: the parameters `--format`, `--prefix`, `--output`; the files of the named state go into the archive. <https://git-scm.com/docs/git-archive>
11. The answers were obtained by us on 28.12.2026: the console in QGIS 4.4.0 and QGIS 3.44.16 (macOS); the tests with the Python of QGIS 4.4.0 in the VS Code terminal.
