---
title: "One code for QGIS 3.44 and 4.4"
---

## Where we left off

The tool has a Processing algorithm, "Distance to power lines". It calculates the distance from each residential building to the nearest line, the source of that line and the distance band, and at the end it writes a run report: versions, the note on the territory and dates, the input files with checksums, the bands file and the result. We wrote and checked all of this in QGIS 4.4.

But the tool is needed not only by those who have already moved to QGIS 4. Many organisations still work in QGIS 3.44: it is the long-term release of the 3 series, and it stays in the long-term release channel until 26 March 2027 [2]. A network operator or the 112 service may well run LineReach in 3.44.

Today we run the same algorithm module in QGIS 3.44, without a single edit, and compare the result with QGIS 4.4 building by building. If everything matches, the tool will have **version 0.2**.

Files of the lesson. New names are given only to the files that appear today:

| File | What we call it | What it is |
|---|---|---|
| `linereach/linereach_algorithm.py` | **algorithm module** | module: the Processing algorithm and the LineReach group |
| `output/run_report_qgis44.txt`, `output/run_report_qgis344.txt` | **run reports** | the reports of two runs: in QGIS 4.4 and in QGIS 3.44 |
| `output/distances_qgis344.gpkg` | **buildings layer from QGIS 3.44** | the result of the run in QGIS 3.44, saved to a file so that it can be compared in QGIS 4.4 |
| `linereach/CHANGELOG.md` | **changelog** | the entries for the versions of the tool; today it gets the entry for version 0.2 |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. In the specification the platform is written like this: QGIS 3.44 and 4.x; development and checks in 4.4, and checks in 3.44 as well, because most organisations work on it until the 4 series enters the long-term release channel [1].

By the version plan, version 0.2 is the core with tests, the same calculation as one Processing algorithm, settings in files, a run report, and working in QGIS 3.44 and 4.x [1]. All of it is there except the last item. The last item is what we check today.

For the LineReach study this matters too: the registration requires the tool to be run on Cabrales without changes to the code [6]. If the code runs without edits in two versions of QGIS, that is the first confirmation that it does not depend on the computer or the program it is run in.

## Preparation

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS 4.4 | close QGIS completely: **QGIS → Quit QGIS** on macOS, **Project → Exit QGIS** on Windows and Linux | the QGIS window has closed |
| 2 | Finder on macOS, the **Start** menu on Windows, the applications menu on Linux | start QGIS 4.4 as a program, not by double-clicking the project file: with two versions of QGIS on the computer, a double-click may open the project in the other one | QGIS 4.4 has opened with an empty project |
| 3 | QGIS 4.4 | **Project → Open…** → the workspace `linereach_lena` → `linereach_lena.qgz` → **Open** | the project has opened with its layers |
| 4 | QGIS 4.4 | **Plugins → Python Console** | the Python console has opened at the bottom |

Which version we are in is always told by the program itself: the console entry `Qgis.version()`. We start with it both in QGIS 4.4 and in QGIS 3.44.

**The second QGIS version.** We already have QGIS 3.44 installed next to 4.4: both versions can be kept on one computer, and they have different profile folders, `QGIS3` and `QGIS4` [5]. If 3.44 is not installed, it is installed from the QGIS download page, the Long Term Release section [8]:

| System | What to install | How to start QGIS 3.44 | Checked |
|---|---|---|---|
| macOS | the file `qgis_ltr_final-3_44_16.dmg`: open it and drag QGIS into the **Applications** folder | Finder → **Applications** → double-click the application of version 3.44 | we have 3.44 and 4.4 installed side by side; we have not checked what name the current installer gives the application: on our computer version 3.44 is called **QGIS**, and version 4.4 **QGIS-final-4_4_0** |
| Windows | the network installer `osgeo4w-setup.exe`, which is made for keeping several versions at once: in it the long-term release is the package `qgis-ltr`, and the latest release the package `qgis` [8, 9]. There is also the standalone installer `QGIS-OSGeo4W-3.44.16-1.msi`; the download page does not say whether it installs next to 4.4 | from the **Start** menu | from the documentation; not checked on our computer |
| Linux | the package `qgis` from the QGIS project's repository for the long-term release: `https://qgis.org/debian-ltr` for Debian, `https://qgis.org/ubuntu-ltr` for Ubuntu [9]. The package of the latest release has the same name, and the installation guide does not say whether the two can be kept side by side | from the applications menu | from the documentation; not checked on our computer |

The number `16` in the file names is the bug-fix release on the day we opened the page; it grows with time [8]. If the two versions cannot live on one computer, the run in 3.44 can be made on another one, taking both folders there, `linereach_lena` and `linereach`: everything the comparison needs is saved by the run in 3.44 to files in the folder `output`, and all that remains is to bring them back.

## What we want to know

Does one and the same algorithm module work in QGIS 3.44 and 4.4, and does it give the same result in both; and what in the code makes this possible.

The picture of the lesson:

```
linereach_algorithm.py   (one file, no changes)
      |                              |
QGIS 4.4                         QGIS 3.44
Qt 6, PyQt6                      Qt 5, PyQt5
      |                              |
run_report_qgis44.txt            run_report_qgis344.txt
buildings in memory              distances_qgis344.gpkg
      \                              /
       compare in QGIS 4.4:
         report lines that differ
         distance, band, line source of every building
```

The diagram reads from top to bottom. One algorithm module file, without edits, runs in two programs. In QGIS 4.4 the windows are drawn by the Qt 6 library, and Python talks to it through PyQt6. In QGIS 3.44 it is Qt 5 and PyQt5. Each run writes its own report; the run in 3.44 also saves the buildings layer to a file. Then we compare in QGIS 4.4: which lines of the two reports differ, and whether the distance, band and line source of every building match.

Step by step:

1. **How QGIS 3.44 differs from 4.4 for code.** Qt 5 and Qt 6.
2. **The rule: Qt only through `qgis.PyQt`.** Why our module will survive the change of Qt.
3. **Running in QGIS 3.44.** The same module, the same calculation.
4. **Comparing the two versions.** The reports, and every building.

The new skill of the lesson is checking that the tool works the same way in two versions of QGIS. The code of the lesson belongs to the QGIS layer.

The check of the lesson: for all 4183 buildings the distance, band and line source in QGIS 3.44 and 4.4 match; in the reports only the lines with the time and the QGIS version differ.

## Data for this lesson

There are no new data. We work with the layers of the QGIS project in EPSG:25830:

| Layer | Source | Attribution |
|---|---|---|
| `residential_buildings` in `output/buildings.gpkg` | cadastre, release of 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` in `output/lines.gpkg` | BTN, release of 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` in `output/lines.gpkg` | OpenStreetMap, data up to 13.12.2026 | © OpenStreetMap contributors |

## Building block 1. How QGIS 3.44 differs from 4.4 for code

The windows of QGIS, its buttons, fields and menus, are drawn by the library **Qt**. Python talks to Qt through the package **PyQt**. The main difference between the two versions for a programmer: QGIS 3.44 is built on Qt 5, QGIS 4.4 on Qt 6 [7]. We ask QGIS 4.4 what it stands on:

```python
Qgis.version()
```

```
'4.4.0-Auckland'
```

The answer starts with `4.4`: we are in the right version. Now Qt:

```python
from qgis.PyQt import QtCore
```

```python
QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR
```

```
('6.12.0', '6.11.3')
```

The first number is the version of PyQt, the second the version of Qt itself: the sixth series. The same question in QGIS 3.44 will give the fifth series; we will see this in the third building block.

Why does this matter? The packages for Qt 5 and Qt 6 have different names: `PyQt5` and `PyQt6`. We try to take the fifth-series package in QGIS 4.4:

```python
import PyQt5
```

```
ImportError: PyQt5 classes cannot be imported in a QGIS build based on Qt6.
Use PyQt6 or preferably the version independent qgis.PyQt import instead (where available).
```

QGIS 4.4 refuses, and itself suggests the way out: take Qt through `qgis.PyQt`, which does not depend on the version.

**In short:** QGIS 3.44 stands on Qt 5 and PyQt5, QGIS 4.4 on Qt 6 and PyQt6; code that takes `PyQt5` or `PyQt6` directly works in only one of them.

## Building block 2. The rule: Qt only through `qgis.PyQt`

The `qgis.PyQt` adapter is part of every QGIS. Inside QGIS 3.44 it leads to PyQt5, inside QGIS 4.4 to PyQt6: in the adapter file `qgis/PyQt/QtCore.py`, 3.44 has the line `from PyQt5.QtCore import *`, and 4.4 has `from PyQt6.QtCore import *` [3]. The code writes the same thing, `from qgis.PyQt.QtCore import ...`, and QGIS itself puts in the right package.

We look at what our algorithm module takes from Qt. We open the file `linereach_algorithm.py` in VS Code and find the line:

```python
from qgis.PyQt.QtCore import QMetaType
```

This is the only place where the module turns to Qt, and it goes through the adapter. `QMetaType` is needed for the types of the new fields: `QMetaType.Type.Double`, `QMetaType.Type.QString`, `QMetaType.Type.Int`. The core has no Qt at all: the core is plain Python.

The second thing to look at when moving between versions is how **enumerations** are written, that is, sets of named values such as the type of a layer or the flag of an index. From the very start we have written them with the **full name**, with the name of the set in the middle:

| In the module | Set | Value |
|---|---|---|
| `Qgis.ProcessingSourceType.VectorPolygon` | `ProcessingSourceType`, the source type | polygon layer |
| `QgsSpatialIndex.Flag.FlagStoreFeatureGeometries` | `Flag`, the index flag | store the geometry in the index |
| `QgsFeatureSink.Flag.FastInsert` | `Flag`, the sink flag | fast insertion |
| `QMetaType.Type.Double` | `Type`, the field type | decimal number |

There is also a short form, without the name of the set: `QgsSpatialIndex.FlagStoreFeatureGeometries`. We do not use it: the full name works in both versions and does not depend on whether QGIS keeps the short one in future.

So, by its code, the module should run in QGIS 3.44 without edits. We check it by running it.

**In short:** we take Qt only through `qgis.PyQt` and write enumerations with their full name; our module has been written like this from the start.

## Building block 3. Running in QGIS 3.44

First we run the algorithm here, in QGIS 4.4, with the report in a separate file: it will be needed for the comparison. The module, the group, the layers:

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_algorithm
```

```python
registry = QgsApplication.processingRegistry()
```

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

The variable `provider` holds the group, so that Python does not throw it away [4].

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
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(output_folder / "run_report_qgis44.txt")})
```

```python
output_44 = result["OUTPUT"]
```

The output layer of QGIS 4.4 is in memory under the name `output_44`, and the report is in `output/run_report_qgis44.txt`. We do not close QGIS 4.4: we will compare in it later.

Now QGIS 3.44.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | Finder on macOS, the **Start** menu on Windows, the applications menu on Linux | start QGIS 3.44; on our macOS computer this is a double-click on **QGIS** in the **Applications** folder: that is what version 3.44 is called on our computer, while version 4.4 is called **QGIS-final-4_4_0**; on another computer the names may differ | QGIS has opened with an empty project; that it is version 3.44 we check with the first console entry |
| 2 | QGIS 3.44 | **Project → Open…** → the workspace `linereach_lena` → `linereach_lena.qgz` → **Open** | the same project has opened; QGIS 3.44 warns that the project was saved in a newer version and that not all layers may open; this is expected: our buildings and lines layers open |
| 3 | QGIS 3.44 | **Plugins → Python Console** | the QGIS 3.44 Python console has opened at the bottom |

We do **not save** the project opened in 3.44: it was saved in 4.4, and there is no reason to save it in the older version.

In the QGIS 3.44 console, first the same question about versions:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

The answer starts with `3.44`: the right program has opened. If it started with `4.4`, it would be a second copy of QGIS 4.4: we would close it and start the other application.

```python
from qgis.PyQt import QtCore
```

```python
QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR
```

```
('5.15.10', '5.15.19')
```

The fifth series of Qt. And the mirror check: here it is the sixth-series package that is refused:

```python
import PyQt6
```

```
ImportError: PyQt6 classes cannot be imported in a QGIS build based on Qt5.
Use PyQt5 or preferably the version independent qgis.PyQt import instead (where available).
```

Now the same algorithm module from the same tool folder, with the same lines as in 4.4:

```python
project = QgsProject.instance()
```

First we make sure that it is our project that is open in QGIS 3.44: the path to the tool folder is counted from its folder.

```python
Path(project.fileName()).name
```

```
'linereach_lena.qgz'
```

If the answer is empty quotes, `''`, the project is not open in QGIS 3.44: then the project folder is empty too, and the path to the tool folder comes out wrong. We open the project (step 2 of the table above) and repeat the lines from `project = QgsProject.instance()`.

```python
output_folder = Path(project.homePath()) / "output"
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_algorithm
```

```python
registry = QgsApplication.processingRegistry()
```

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

The module loaded and the group registered, in QGIS 3.44, without a single edit. We run it with the same layers and note, but save the output layer to a file: the memory of QGIS 3.44 cannot be seen from QGIS 4.4.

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
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": str(output_folder / "distances_qgis344.gpkg"), "REPORT": str(output_folder / "run_report_qgis344.txt")})
```

```python
print((output_folder / "run_report_qgis344.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.2.dev0, algorithm linereach:distances
run: 2026-12-25T22:41:50+01:00
QGIS: 3.44.16-Solothurn
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
```

```{figure} ../images/ch07-05-qgis344-report.png
:alt: The QGIS 3.44 Python console with the run report printed: the lines from `LineReach run report` to `result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, and the line `QGIS: 3.44.16-Solothurn`
:width: 80%

The QGIS 3.44 Python console with the run report printed: the lines from `LineReach run report` to `result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, and the line `QGIS: 3.44.16-Solothurn`.
```

The `QGIS` line says `3.44.16-Solothurn`, and the rest looks familiar: the same file sums, the same result of 53, 175, 395, 950 and 2610.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS 3.44 | close QGIS 3.44: **QGIS → Quit QGIS** on macOS, **Project → Exit QGIS** on Windows and Linux; if QGIS asks whether to save the project, decline | QGIS 3.44 has closed, the project is not saved |

**In short:** the algorithm module loaded and calculated in QGIS 3.44 without edits; the output layer went into `distances_qgis344.gpkg`, the report into `run_report_qgis344.txt`.

## Building block 4. Comparing the two versions

We go back to the QGIS 4.4 console, where `output_44` and the 4.4 report are waiting.

**The reports.** We read both reports as lists of lines and find the lines that differ:

```python
report_44 = (output_folder / "run_report_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344 = (output_folder / "run_report_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

Only the time of the run and the QGIS version differ. The tool version, Python, the note, the coordinate system, the files with their sums, the bands file and the result are the same.

**Every building.** The result by band matched, but a matching result does not yet mean that every building matched: two buildings could have swapped bands. We compare building by building. We open the layer from QGIS 3.44, `QgsVectorLayer(path, layer name in the project, "ogr")`, where `"ogr"` is the way GeoPackage files are read:

```python
layer_344 = QgsVectorLayer(str(output_folder / "distances_qgis344.gpkg"), "qgis344", "ogr")
```

```python
layer_344.featureCount()
```

```
4183
```

We build a dictionary: the cadastral reference of the building → its feature from the 3.44 layer. By `localId` we will find the pair of each building:

```python
by_id = {f["localId"]: f for f in layer_344.getFeatures()}
```

The reference must be different for every building: if two buildings had the same one, the dictionary would silently keep only the second, and the comparison would be incomplete. We check that the dictionary holds as many buildings as the layer:

```python
len(by_id)
```

```
4183
```

4183, as in the layer: no reference is repeated.

The largest difference in distance over all the buildings:

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.0
```

Zero: the distances match to the last digit. How many buildings got a different band, and a different line source:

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

None. For all 4183 buildings QGIS 3.44 and 4.4 gave the same distance, the same band and the same layer for the nearest line.

**Version 0.2.** Everything the version plan promises for 0.2 is now there, and checked [1]. We record it in three places: in the algorithm module, in the changelog and in the git history.

First the module:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | VS Code, the file `linereach_algorithm.py` | in the line `TOOL_VERSION = "0.2.dev0"` replace `"0.2.dev0"` with `"0.2"` | the line reads `TOOL_VERSION = "0.2"` |
| 2 | VS Code, the comment line above `TOOL_VERSION` | replace the text of the comment with `# Version of LineReach as PEP 440 writes it.` | the comment no longer mentions the work towards 0.2 |
| 3 | VS Code | **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux | the file is saved |

In the open QGIS 4.4 this edit changes nothing yet: the algorithm module is already loaded, and Python remembers a module loaded earlier. The report will say `tool: LineReach 0.2` only after QGIS is restarted and the module is loaded afresh. We do not restart QGIS now: the console variables are still needed for the exercises.

Now the changelog. The file `CHANGELOG.md` in the tool folder already exists, with the entry for version 0.1. We open it in VS Code and, between the line `# Changelog` and the entry `## 0.1, …`, write the entry for version 0.2: in a changelog the newest goes on top:

```markdown
## 0.2, <date>

The second version. It is not a release: the first release, with a DOI, is planned for 1.0. The core in plain Python with tests; the calculation of distance and band as one Processing algorithm, "Distance to power lines", with any number of line layers (the open maps, the network operator's data or both), settings in files and a run report (output 6). The same module runs unchanged in QGIS 3.44.16 and 4.4.0; checked on Lena: on all 4183 residential buildings the distance, the band and the line source are identical in both, and the two run reports differ only in the time of the run and the version of QGIS.
```

Instead of `<date>` we write the day the two versions were compared; ours is `25 December 2026`. The entry says that version 0.2 is not yet a release; what it contains: the core in plain Python with tests, the calculation of distance and band as one Processing algorithm with any number of lines layers, settings in files and a run report; and what was checked today: one and the same module runs unchanged in QGIS 3.44.16 and 4.4.0, for all 4183 residential buildings of Lena the distance, band and line source match, and the reports differ only in the time and the QGIS version. With other QGIS versions or another number of buildings, we write our own.

Together with the changelog we bring the tool description up to date. In `README.md`, in the section `## Status`, we replace its only paragraph as a whole. It now begins with `Version 0.1 is complete`. The new paragraph:

```markdown
Version 0.2 is complete (<date>, `CHANGELOG.md`): the distance and band of every residential building as one Processing algorithm with a run report, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Instead of `<date>` we write the same date as in the heading of the entry for version 0.2.

We save both files and record the version in the history. In the VS Code terminal, in the tool folder, first `git status` and `git diff`, then:

```
git add linereach_algorithm.py CHANGELOG.md README.md
git commit -m "Version 0.2: the same module runs in QGIS 3.44 and 4.4"
git push
```

**In short:** in the two reports only the time and the QGIS version differ; for each of the 4183 buildings the distance, band and line source are the same in the two versions; the tool has version 0.2, recorded in the module, in the changelog and in the git history.

## Checking the result a second way

We have already checked in two independent ways. The run reports compare what the algorithm itself recorded about its inputs and result: the same files, the same sums, the same result by band. The comparison by `localId` goes past the reports, straight through the layers, building by building. Both ways gave the same answer: the only differences are the time and the QGIS version. As one more check, the number of buildings in the first band in the layer from 3.44, the first exercise of the lesson: 53, as in both reports.

## Did you know

QGIS 4.4 becomes the long-term release on 26 March 2027, as 4.4.4 [2]. Until that day 3.44 stays in the long-term release channel: that is why we check both. Once 4.4 takes its place, the check in 3.44 will be needed less and less, but it will do no harm: the rule "Qt through `qgis.PyQt`" works in both.

## Programmer's secrets

**Check in the version the user has.** We write in 4.4, but the user will run the tool in whatever version they have installed. One run in the older long-term release catches what cannot be seen in the new one.

**Compare more than the result.** Matching 53, 175, 395, 950 and 2610 does not yet prove that every building matched. A comparison by key, `localId`, does.

**In the older version, the project is only read.** The project was saved in 4.4; in 3.44 we open it, calculate and close it without saving, so that nothing changes in the project file.

## New terms

| Term | What it means |
|---|---|
| Qt | the library that draws the windows of QGIS; Qt 5 in QGIS 3.44, Qt 6 in QGIS 4.4 |
| PyQt | the package through which Python works with Qt: `PyQt5` for Qt 5, `PyQt6` for Qt 6 |
| `qgis.PyQt` | the QGIS adapter: in each version it leads to that version's PyQt; the tool's code takes Qt only through it |
| enumeration | a set of named values, such as the source type or the flag of an index; we write it with its full name, including the name of the set: `QgsFeatureSink.Flag.FastInsert` |

## If something goes wrong

**`ImportError: PyQt5 classes cannot be imported in a QGIS build based on Qt6.`** (or the same with `PyQt6` in QGIS 3.44): somewhere in the code Qt is taken directly. We change `from PyQt5...` or `from PyQt6...` to `from qgis.PyQt...`.

**`QgsProcessingException: Error creating algorithm from createInstance()`**: the group was handed to the registry without a variable. We close QGIS, open the project again and register the group through `provider`.

**`ModuleNotFoundError: No module named 'linereach_algorithm'` in QGIS 3.44**: the project is not open in QGIS 3.44. Without a project `project.homePath()` is empty, and `tool_folder` points not to the tool folder but simply to the word `linereach`. The check: `Path(project.fileName()).name` answers `''`. We open the project with **Project → Open…** and repeat the lines from `project = QgsProject.instance()`.

**`KeyError` in the comparison of buildings**: the layer from 3.44 has no building with that `localId`: so the runs were made on different buildings layers. We look at the `buildings` line in the two reports: the file sums must match.

## Your data

**Another QGIS version.** If another long-term release of the 3 series is installed, we run the algorithm in it and compare the report and the buildings in the same way. If something does not load, the error message will point to the line that does not go through `qgis.PyQt`.

## Three questions to think about

1. Why can the tool's code not say `from PyQt6.QtCore import QMetaType`?

:::{dropdown} Answer
QGIS 3.44 has no PyQt6 package: it stands on Qt 5 and PyQt5, and such a line would stop the module. `from qgis.PyQt.QtCore import QMetaType` works in both: QGIS itself puts in the right package.
:::

2. Why is it not enough that the result by band matched in the two versions?

:::{dropdown} Answer
The result is five numbers for 4183 buildings. Two buildings could have swapped bands, and the result would have stayed the same. The comparison by `localId` checks every building.
:::

3. Why did we save the output layer to a file in QGIS 3.44, but leave it in memory in QGIS 4.4?

:::{dropdown} Answer
A temporary layer lives in the memory of the program that created it. QGIS 4.4 cannot see the memory of QGIS 3.44, but it can see a file.
:::

## Three exercises

1. How many buildings of the first band, closer than 10 m, are in the layer from QGIS 3.44?

:::{dropdown} Answer
```python
sum(1 for f in layer_344.getFeatures() if f["band"] == 1)
```

```
53
```
:::

2. Which version of Python does QGIS 4.4 have? Compare the answer with the `Python` line in the QGIS 3.44 report.

:::{dropdown} Answer
```python
import platform
```

```python
platform.python_version()
```

```
'3.12.11'
```

The same as in the 3.44 report: these two QGIS builds for macOS have one and the same Python. So the difference between the versions, for us, is only in Qt.
:::

3. How many buildings in the layer from QGIS 3.44 found their nearest line in the BTN layer?

:::{dropdown} Answer
```python
sum(1 for f in layer_344.getFeatures() if f["line_source"] == "lines_btn")
```

```
2244
```

2244 out of 4183; the other 1939 in the OpenStreetMap layer. These are exploratory numbers for Lena.
:::

## Notes and sources

1. LineReach, specification `docs/SPEC.md`, version 0.8: section 8 (platform: QGIS 3.44 and 4.x); version plan `docs/ROADMAP.md`, version 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Roadmap: QGIS 4.4 is the first long-term release of the 4 series, entering the long-term release channel on 26.03.2027 (4.4.4); until then, 3.44. <https://qgis.org/resources/roadmap/>
3. QGIS 4.4.0 and QGIS 3.44.16: the adapter file `qgis/PyQt/QtCore.py` in the installed programs (`from PyQt6.QtCore import *` and `from PyQt5.QtCore import *`); the same code in the QGIS repository <https://github.com/qgis/QGIS/tree/master/python/PyQt> (accessed 25.12.2026).
4. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: the provider is kept in a variable and passed to `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html>
5. QGIS Python API, class `QgsUserProfileManager` (user profiles). <https://qgis.org/pyqgis/4.4/core/QgsUserProfileManager.html> ; the folders `QGIS3` and `QGIS4` in `~/Library/Application Support/QGIS/`, on our macOS computer.
6. LineReach study, registration on OSF (the record is dated 7 December 2026): sections 12.1–12.2 (development on Lena, run without changes on Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. The answers were obtained by us on 25.12.2026 in QGIS 4.4.0 and QGIS 3.44.16 (macOS) on the project layers (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026). The cells added later were run in the same place on 27.12.2026.
8. QGIS, download page: Long Term Release 3.44.16, the files `qgis_ltr_final-3_44_16.dmg` (macOS) and `QGIS-OSGeo4W-3.44.16-1.msi` (Windows); the OSGeo4W network installer `osgeo4w-setup.exe` allows several versions on one computer. <https://qgis.org/download/> (accessed 27.12.2026).
9. QGIS, installation guide: OSGeo4W, the packages `qgis` and `qgis-ltr`, several versions in parallel; Debian and Ubuntu, the repositories `https://qgis.org/debian-ltr` and `https://qgis.org/ubuntu-ltr`, the package `qgis`. <https://qgis.org/resources/installation-guide/> (accessed 27.12.2026).
