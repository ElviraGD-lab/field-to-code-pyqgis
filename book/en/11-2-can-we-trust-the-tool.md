---
title: "Can the tool be trusted"
---

## Where we left off

The LineReach tool is at version 0.4: the plugin is installed from a ZIP file, and one run of the algorithm **All results for one municipality** gives all six outputs of the specification. The tests of the core run by themselves after every push of the history to GitHub.

Before the first calculation we wrote six checks into the tool's check rules, the file `CHECKS.md` [1]. Four of them check the calculation on Lena, and today we take them to the end. After that, the code of the calculation is frozen: a version tag is put on it, and from then on it does not change.

Files of the lesson. There are three new names:

| File | What we call it | What it is |
|---|---|---|
| `linereach_lena/data/59525.csv` | **census table** | new file: dwellings by municipality of Spain, the INE census of 2021 |
| `linereach_lena/scripts/11_02_checks.py` | **three checks script** | new script: dwellings, time, and distances by voltage class |
| `linereach_lena/scripts/11_02_robustness.py` | **robustness script** | new script: four runs with changed settings |

The files we edit today:

| File | What changes in it | Where in the lesson |
|---|---|---|
| the module of the general algorithm `linereach/linereach_municipality.py` | one check of the input | building block 1 |
| the plugin description file `linereach/metadata.txt` | the version number | building block 1 |
| the check rules `linereach/CHECKS.md` | one entry | building block 4 |
| the settings of the checks `linereach/config/checks.csv` | four lines | building block 4 |
| the data register `linereach/docs/DATA.md` | the INE census and one cell | building block 6 |
| the specification `linereach/docs/SPEC.md` | two cells of the table of outputs | building block 6 |
| the changelog `linereach/CHANGELOG.md` | a new section | building block 6 |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. In the version plan the next version, 0.9, is the checks: every check of `CHECKS.md` has been run and reported, including the run on a second municipality, Cabrales, with no change to the code [1].

Hence the order that we wrote down back in the plan of the study [2]: the tool is built and tuned only on Lena; development ends with a tagged version; and only this version is run on Cabrales. Today we reach the tag.

## Preparation

**QGIS 4.4** is open with the project `linereach_lena.qgz`, and the Python console is open.

**VS Code** is open with the tool folder `linereach`, the terminal is in that folder, and the folder is clean:

```
git status
```

The answer is `nothing to commit, working tree clean`.

**The project folder holds** `output/travel_time_check.csv` (30 "fire station–building" pairs with the time from openrouteservice) and the layer `check_sample` (100 buildings of the distance check, with the distance measured on the orthophoto).

## What we want to know

Whether the numbers of the tool on Lena can be trusted, and what would change in the answer if our own choices had been slightly different.

The six checks and their state:

| Check | What we compare | State |
|---|---|---|
| Distances | 100 buildings on the orthophoto | done; today we add a breakdown by voltage class |
| Totals | dwellings by parish and by building | done |
| Dwellings | the cadastre and the INE census | **today** |
| Travel time | routes by hand and openrouteservice | done; today we repeat it on the version we are freezing |
| Robustness | other band limits and other speeds | **today** |
| Portability | Cabrales with no change to the code | after the tag |

The picture of the lesson:

```
   the tool, version 0.4.1  ----->  one run on Lena (output/lena_checks)
                                        |
        +-------------------+-----------+-----------+----------------------+
        v                   v                       v                      v
   dwellings           travel time            distances by           robustness:
   cadastre vs INE     the same 30 pairs      voltage class          4 more runs, one
                                                                     settings file changed
        |                   |                       |                      |
        +-------------------+-----------+-----------+----------------------+
                                        v
                         results written down  ->  git tag v0.4.1
```

The diagram reads from top to bottom. We make one small edit in the tool, run it on Lena, carry out the checks on the results of this run, record the outcome and put on the tag.

Six building blocks:

1. **A check on the input, and version 0.4.1.**
2. **The run of the version we are freezing.**
3. **Three checks in one script.**
4. **Robustness: the rule first.**
5. **Robustness: four runs.**
6. **The documents, and the version tag.**

The check of the lesson: the number of dwellings from the script coincides with the sum calculated in the console and with the row in the census table; after the robustness script, the settings of the plugin are the same as in the tool folder.

## Data for this lesson

There is one new source: the population and housing census of 2021 of the National Statistics Institute of Spain, INE. The table "Total viviendas familiares convencionales por tipo de vivienda", from the section of results by municipality, gives three numbers for each municipality of Spain: all conventional family dwellings, and of them the main and the non-main ones [3]. The census data refer to 1 January 2021.

We read the terms of use before downloading. The legal notice of the INE site, in the section "Reutilización de la información contenida en este sitio web", says: the statistical information of INE is distributed under the licence CC BY 4.0; the attribution has two formulas, one for the table as it is and another for processed data [4]. We process the data, so our attribution is "Elaboración propia con datos extraídos del sitio web del INE: www.ine.es".

We download it through the browser. We paste the address of the file into the address bar:

```
https://www.ine.es/jaxi/files/tpx/es/csv_bdsc/59525.csv?nocab=1
```

We save the file under the name `59525.csv` in the folder `linereach_lena/data`. Our file is 1,356,480 bytes (downloaded on 29.12.2026). Inside is plain text: the values are separated by semicolons, and in the numbers a point separates the thousands.

The other data are the same as before: the cadastre buildings (release of 21.08.2026), the BTN lines (release of 26.06.2026) and the OpenStreetMap lines (data up to 13.12.2026), the OpenStreetMap roads, our fire stations table.

## Building block 1. A check on the input, and version 0.4.1

The general algorithm has a weak spot. It writes the two grid rasters with the algorithm `gdal:rasterize`, and this algorithm is brought into QGIS by the plugin **Processing**. If the Processing plugin is switched off, the run manages to write three layers and only then stops with the error `Algorithm gdal:rasterize not found`. A good tool checks its input before the calculation and says what to fix.

QGIS can be asked whether it has an algorithm in one line. In the console:

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is not None
```

```
True
```

`QgsApplication.processingRegistry()` is the list of all the Processing algorithms that QGIS knows right now. Its method `algorithmById` receives the name of an algorithm and gives back the algorithm itself, or `None` if there is no such algorithm. The Processing plugin is switched on for us, so the answer is `True`.

**Edit: the module of the general algorithm.** We open `linereach/linereach_municipality.py`. There are two edits.

**The first: a name in the import list.**

*Why.* The module does not know the name `QgsApplication` yet.

*Where.* The start of the file, the list `from qgis.core import (`.

Before:

```python
from qgis.core import (
    Qgis,
    QgsProcessingAlgorithm,
```

After:

```python
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsProcessingAlgorithm,
```

*What changed.* One new line, `    QgsApplication,`, with four spaces at the start, like its neighbours.

**The second: the check itself.**

*Why.* To stop before the calculation and say what to switch on.

*Where.* The method `processAlgorithm`, the step `# Check the input`, before the first check.

Before:

```python
        # Check the input
        if crs.isGeographic():
```

After:

```python
        # Check the input
        if QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is None:
            raise QgsProcessingException("the algorithm gdal:rasterize is missing: switch on the plugin Processing "
                                         "(Plugins > Manage and Install Plugins > Installed) and run again")
        if crs.isGeographic():
```

*What changed.* Three new lines between the comment and the old check. The indent of `if` is eight spaces, of `raise` twelve. The message is long and is written as two pieces in quotes in a row: Python joins such pieces into one string.

**Edit: the plugin description file.** We open `linereach/metadata.txt`.

*Why.* The code has changed, so it must have its own number. The calculation has not changed; one check of the input was added, so the third number changes: 0.4.1. This number will go into every run report.

Before:

```ini
version=0.4
```

After:

```ini
version=0.4.1
```

We save both files. The tests of the core, in the VS Code terminal:

```
python3 -m unittest discover -s tests
```

The last line of the answer:

```
OK
```

We record it in the history, push it and build the plugin archive. Before that we move the old `linereach.zip` into `output/archive`, adding the date to its name.

```
git add linereach_municipality.py metadata.txt
git commit -m "The run stops at its start when gdal:rasterize is missing; version 0.4.1"
git push
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

In QGIS: **Plugins → Manage and Install Plugins → Install from ZIP**, and we choose the new `linereach.zip`. In the console:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.1'
```

Whether the new check works, we see at the end of the next building block: a run of the algorithm needs all its inputs, and that is exactly where we prepare them.

**In short:** the check of the input stands before the calculation; the tool version is 0.4.1.

## Building block 2. The run of the version we are freezing

All of today's checks rest on one run of this version. In the QGIS console we prepare what the general algorithm needs: the project, the layers, the roads and the fire stations.

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
```

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
folder = home / "output" / "lena_checks"
```

The run. After **Enter** QGIS will freeze for about a minute:

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13", "FOLDER": str(folder)})
```

Four lines of the run report:

```python
[line for line in (home / "output" / "lena_checks" / "run_report.txt").read_text(encoding="utf-8").split("\n") if line.startswith(("tool:", "result: buildings", "result: urgency", "result: line sections"))]
```

```
['tool: LineReach 0.4.1, algorithm linereach:municipality', 'result: buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'result: urgency: class 1: not shown, class 2: not shown, class 3: 184 buildings, 284 dwellings, class 4: 504 buildings, 584 dwellings, class 5: 3456 buildings, 7287 dwellings', 'result: line sections: 1011 of at most 500 m, 219 with buildings near them; buildings near a line: 1573']
```

The report is signed by version 0.4.1, and the numbers are the same as version 0.4 gave: 4183 buildings, by band 53, 175, 395, 950 and 2610. That is how it should be: we did not touch the calculation.

But four lines are not the whole report. We compare it as a whole with the report of the earlier run. That one has been in the folder `output/lena_0_4` since the day we first got all six outputs in one run of the plugin.

```python
old = (home / "output" / "lena_0_4" / "run_report.txt").read_text(encoding="utf-8").split("\n")
```

```python
new = (home / "output" / "lena_checks" / "run_report.txt").read_text(encoding="utf-8").split("\n")
```

```python
len(old), len(new)
```

```
(28, 28)
```

The same number of lines. Now the pairs of lines that differ: `zip` takes one line from each report, and we keep a pair only if the lines are not equal.

```python
[(a, b) for a, b in zip(old, new) if a != b]
```

```
[('tool: LineReach 0.4.dev0, algorithm linereach:municipality', 'tool: LineReach 0.4.1, algorithm linereach:municipality'), ('run: 2026-12-29T01:22:23+01:00', 'run: 2026-12-29T16:16:36+01:00')]
```

Only two lines differ: the version and the time of the run. The earlier run is signed `0.4.dev0`: we declared the number 0.4 after it. Everything else coincided to the character: the input files with their checksums, the settings, the numbers of buildings, the classes, the sections, the grid, the table, the completeness of the maps. Your time of the run will be your own.

**We check the stop.** Now we look at how the new check of the input works. For this, QGIS must not have the algorithm `gdal:rasterize`. We remove the whole GDAL group from the list of algorithms: that is exactly what is missing when the Processing plugin is switched off.

```python
QgsApplication.processingRegistry().removeProvider("gdal")
```

```
True
```

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is None
```

```
True
```

The algorithm is gone. We run the general algorithm into a new folder:

```python
stop_folder = home / "output" / "lena_stop"
```

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Lena (INE 33033); stop without gdal:rasterize", "FOLDER": str(stop_folder)})
```

This time QGIS answers at once. The answer is several lines about which files the error went through, and a last line, our own:

```
_core.QgsProcessingException: the algorithm gdal:rasterize is missing: switch on the plugin Processing (Plugins > Manage and Install Plugins > Installed) and run again
```

```python
stop_folder.exists()
```

```
False
```

The algorithm stopped before the calculation, said what to switch on, and wrote nothing: the folder does not exist.

We bring the GDAL algorithms back. We close QGIS and open the project `linereach_lena.qgz` again: when QGIS starts, the Processing plugin adds them anew. In the console:

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is not None
```

```
True
```

After the restart the console is empty. We set again the two names that will be needed further on:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

**In short:** the folder `output/lena_checks` holds the run of version 0.4.1, and its report differs from the earlier one only in the version and the time; without the algorithm `gdal:rasterize` the run stops at once and writes nothing.

## Building block 3. Three checks in one script

For three checks the rule is already written in `CHECKS.md`, and the thresholds are in `config/checks.csv`. What is left for us is to calculate. We create the file `11_02_checks.py` in the folder `linereach_lena/scripts`. We take it apart in parts; there is one run, at the end.

**Part one: data and input.**

```python
# Three checks of CHECKS.md on the run of the version we are about to freeze (folder output/lena_checks):
# dwellings against the census of INE, travel time on the 30 pairs of the travel-time check,
# and the distance check by the voltage class of the nearest BTN line.
# Only totals are printed; nothing about single buildings.
# Data: INE, Censos de Población y Viviendas 2021 (Elaboración propia con datos extraídos del sitio web del INE: www.ine.es);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

INE_CODE = "33033"                               # Lena

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
run_folder = project_folder / "output" / "lena_checks"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {(row["check"], row["parameter"]): float(row["value"]) for row in csv.DictReader(f)}

# Check the input
layers = {}
for name in ["residential_buildings", "check_sample", "buildings_bands", "lines_btn"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
run_buildings = QgsVectorLayer(str(run_folder / "buildings.gpkg"), "run_buildings", "ogr")
if not run_buildings.isValid():
    raise ValueError(f"no buildings.gpkg in {run_folder}: run the plugin first")
```

There is one new thing here. We read the settings of the checks into a dictionary whose key is a pair "check, parameter": `settings[("dwellings", "max_difference")]` gives the threshold of the dwellings check, 10. The script takes the results of the run not from the project but straight from the file `output/lena_checks/buildings.gpkg`: `QgsVectorLayer` opens it as a layer, and the layer is not added to the project.

**Part two: dwellings.**

The question to the data: are there as many dwellings in the cadastre buildings as the census counted? The naive answer is "of course there are as many, they are the same houses". But these are two different counts. The cadastre records dwellings for taxes, and our release of it is from August 2026. The census counts dwellings on 1 January 2021, and by its own definitions. Besides, we take only the residential buildings from the cadastre. So an exact match cannot be expected, and the rule speaks of something else: a difference of more than 10% must be explained.

```python
# --- Dwellings: the cadastre against the census
ine_dwellings = None
with open(project_folder / "data" / "59525.csv", newline="", encoding="utf-8-sig") as f:
    for row in csv.reader(f, delimiter=";"):
        if row[1].startswith(INE_CODE + " ") and row[2] == "Total":
            ine_dwellings = int(row[3].replace(".", ""))
if ine_dwellings is None:
    raise ValueError(f"the table of INE has no row for {INE_CODE}")
cadastre_dwellings = sum(b["numberOfDwellings"] or 0 for b in layers["residential_buildings"].getFeatures())
difference = 100 * (cadastre_dwellings - ine_dwellings) / ine_dwellings
limit = settings[("dwellings", "max_difference")]
print(f"dwellings: cadastre {cadastre_dwellings}, INE 2021 {ine_dwellings}, difference {difference:+.1f} %")
print(f"threshold: {limit:.0f} %; the check {'passed' if abs(difference) <= limit else 'failed unless the difference is explained'}")
```

We read the census table line by line. A line has four cells: `Total Nacional`, the code and name of the municipality, the kind of dwelling, the number. The line we need starts with the code `33033` and a space, and has the kind `Total`. The number is written as `8.156`: we remove the point that separates the thousands and turn the text into a whole number. The file is opened with the encoding `utf-8-sig`: at the start of the INE file there is an invisible character with which programs mark the encoding, and `utf-8-sig` skips it.

**Part three: time.**

We made the time check when we first calculated the travel time to every building of Lena. Then we drew 30 "fire station–building" pairs, asked the independent routing service openrouteservice for the time of each, and saved the answers in `output/travel_time_check.csv`. The rule of this check and its outcome are recorded in `CHECKS.md`, in the entries of 26 December 2026 [1]. After it we corrected the time calculation twice: pedestrian streets got a speed of 10 km/h, and a building started to be joined to the nearest node of the roads that a fire station reaches. So we repeat the comparison on the version we are freezing. We make no new requests to the service: the pairs are the same, the time of the service is in `output/travel_time_check.csv`, and we take our own time from today's run.

```python
# --- Travel time: the 30 pairs of the check, with the times of this run
minutes_of = {b["localId"]: (b["minutes_day"], b["station_day"]) for b in run_buildings.getFeatures()}
ratios = []
no_route = other_station = changed = 0
with open(project_folder / "output" / "travel_time_check.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        minutes, station = minutes_of[row["localId"]]
        if station != row["station"]:
            other_station += 1
        if abs(minutes - float(row["tool_min"])) > 0.005:
            changed += 1
        if row["ors_min"] == "":
            no_route += 1
        else:
            ratios.append(minutes / float(row["ors_min"]))
max_ratio = settings[("travel_time", "max_ratio")]
outside = sum(1 for ratio in ratios if ratio > max_ratio or ratio < 1 / max_ratio)
print(f"travel time: {len(ratios)} pairs with a route, {no_route} without; another station: {other_station}; time changed: {changed}")
print(f"ratio tool / openrouteservice: minimum {min(ratios):.3f}, median {statistics.median(ratios):.3f}, maximum {max(ratios):.3f}")
print(f"outside 1/{max_ratio:.0f} to {max_ratio:.0f}: {outside}; the check {'not failed' if outside == 0 else 'failed'}")
```

The script counts three things that could quietly spoil the comparison: for how many pairs the tool has now chosen another fire station, for how many the time has changed, and how many pairs are left without a route from the service. The failure rule is as before: at least one ratio above 10 or below 1/10.

**Part four: distances by voltage class.**

We made the distance check when the tool got its first distances and bands. Then we drew 100 residential buildings, 20 from each band, measured for each the distance to the line on the orthophoto and recorded it in the layer `check_sample`. The rule, the course of the check and the way of comparing are recorded in `CHECKS.md`, in the entries of 22 and 23 December 2026 [1]. We compared in two ways: the main one against the distance to the nearest BTN line, the second against the band the tool calculated. The comparison rule requires both outcomes to be given also by the voltage class of the nearest BTN line. Every BTN line has its class recorded in the field `tensi_0710`: `01` is below 100 kV, `02` from 100 to 150 kV, `03` 220 kV, `04` 400 kV; the function `voltage_class` of our core reads these codes in the same way.

```python
# --- Distances: both comparisons by the voltage class of the nearest BTN line
index = QgsSpatialIndex(layers["lines_btn"].getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
class_of_line = {line.id(): line["tensi_0710"] for line in layers["lines_btn"].getFeatures()}
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures()}
table = {}                                       # voltage class -> [buildings, confirmed against BTN, confirmed against the tool]
for building in layers["check_sample"].getFeatures():
    geometry = building.geometry()
    nearest = min(index.nearestNeighbor(geometry, 5), key=lambda line_id: index.geometry(line_id).distance(geometry))
    btn_band = core.band_for_distance(index.geometry(nearest).distance(geometry), bands)
    seen = building["seen_distance_m"]
    seen_band = None if seen is None else core.band_for_distance(seen, bands)
    row = table.setdefault(class_of_line[nearest], [0, 0, 0])
    row[0] += 1
    row[1] += int(seen_band is not None and seen_band == btn_band)
    row[2] += int(seen_band is not None and seen_band == tool_band[building["localId"]])

# Check the result
if sum(row[0] for row in table.values()) != 100:
    raise ValueError("the classes do not add up to the 100 buildings of the sample")
print("distances by BTN voltage class: class, buildings, confirmed against BTN, confirmed against the tool")
for voltage_class in sorted(table):
    print(f"  {voltage_class}  {table[voltage_class][0]:3}  {table[voltage_class][1]:3}  {table[voltage_class][2]:3}")
print(f"  all {sum(row[0] for row in table.values()):3}  {sum(row[1] for row in table.values()):3}  {sum(row[2] for row in table.values()):3}")
```

For each building of the sample we find the nearest BTN line: the spatial index gives five candidates, and of them we take the one with the smaller distance. In the dictionary `table` each class has three counters: how many buildings, how many were confirmed in the main comparison, how many in the second. `int(...)` turns `True` into 1 and `False` into 0, so a counter grows only on a confirmed building.

We save the file. In the QGIS console editor we open `11_02_checks.py` and press **Run Script**. The answer:

```
dwellings: cadastre 8196, INE 2021 8156, difference +0.5 %
threshold: 10 %; the check passed
travel time: 29 pairs with a route, 1 without; another station: 0; time changed: 1
ratio tool / openrouteservice: minimum 0.528, median 0.715, maximum 1.011
outside 1/10 to 10: 0; the check not failed
distances by BTN voltage class: class, buildings, confirmed against BTN, confirmed against the tool
  01   76   59   62
  02    2    1    1
  03    3    3    3
  04   19    7    8
  all 100   70   74
```

We read it in order.

**Dwellings.** 8196 in the residential buildings of the cadastre against 8156 in the census, a difference of +0.5% against a threshold of 10%. The check passed. Forty dwellings of difference, with more than five years between the two counts, need no explaining.

**Time.** The stations are the same, the time changed for one pair, and the ratios are the same as before: from 0.528 to 1.011, median 0.715. Our time is shorter than the time of the service nearly everywhere, as befits a lower bound. The check is not failed.

**Distances by class.** The total line repeats what is known: 70 and 74 out of 100 against a threshold of 90; the distance check is not passed, and the reason lies in the line maps, not in the calculation. The breakdown adds one observation. For lines below 100 kV, 59 of 76 buildings are confirmed, while for 400 kV lines it is 7 of 19. In the classes 100–150 kV and 220 kV there are two and three buildings: nothing can be said from such numbers, and that is what we write.

**In short:** dwellings, passed; time, not failed; the distances by class are given.

## Building block 4. Robustness: the rule first

The tool holds many choices of our own: the limits of the distance bands, 10, 25, 50 and 100 m, the road speeds, the urgency table. The robustness check asks: if we had chosen slightly differently, would the answer have stayed the same? In `CHECKS.md` it is written like this: a recalculation with other limits and other speeds; failure is when the list of the most urgent line sections changes completely. There is also a threshold: of the first 20 sections, no fewer than 10 must remain.

But the rule does not say exactly which "other" limits and speeds we take, or in what order the sections stand. If this is decided after the recalculation, it is easy, without even noticing, to choose the variant in which the result looks better. So first we write down the rule and push it to GitHub, and only then do we calculate.

What has to be decided:

1. **The order of the sections.** First the urgency class, 1 being the most urgent. With equal class, where there are more dwellings nearby. With equal dwellings, where the drive is longer.
2. **What we change.** Four runs, in each of which one settings file changes: all the band limits multiplied by 0.8 (8, 20, 40 and 80 m) and by 1.2 (12, 30, 60 and 120 m); all the speeds multiplied by 0.8 and by 1.2. The urgency table does not change.
3. **What we count.** For each run, how many of the first 20 sections of the original run are again among the first 20.
4. **What we publish.** Only four numbers. The list of sections itself is not published: the study does not draw up a list of weak points of the network [2].

The factors 0.8 and 1.2 are our choice, and the settings file will say so.

**Edit: the settings of the checks.** We open `linereach/config/checks.csv`.

*Where.* The end of the file, after the line `travel_time,seed,...`. We add four lines; after the last, an empty line, as there was.

```csv
robustness,band_factor_low,0.8,times,our choice: every boundary of the distance bands a fifth nearer
robustness,band_factor_high,1.2,times,our choice: every boundary of the distance bands a fifth farther
robustness,speed_factor_low,0.8,times,our choice: every road speed a fifth lower
robustness,speed_factor_high,1.2,times,our choice: every road speed a fifth higher
```

**Edit: the check rules.** We open `linereach/CHECKS.md`.

*Where.* The end of the file, after the last entry of the section `## Changes to these rules`. We add one entry, as one line:

```markdown
- **29 December 2026.** Robustness: how the recalculation is done, fixed and published before it. The line sections with buildings near them are put in order: by urgency class, the most urgent first; within a class by the number of dwellings near the section, the largest first; then by the longest travel time, the longest first; sections still equal are ordered by the name of their line source and their number. The first 20 are the top-priority sections (`config/checks.csv`, `top_sections`). The run on the municipality is then made four more times, each time with one settings file changed and everything else as it is: every boundary of the distance bands multiplied by 0.8 (8, 20, 40 and 80 m) and by 1.2 (12, 30, 60 and 120 m); every speed of `config/road_speeds.csv` multiplied by 0.8 and by 1.2 (the `maxspeed` values carried by the roads stay as they are). The urgency matrix does not change. For each of the four runs we count how many of the 20 top-priority sections of the unchanged run are again among the first 20. Failure, with the threshold fixed on 16 December 2026: fewer than 10 in any of the four runs. The four counts are reported; the list of sections is not published (registered plan, section 15). The factors 0.8 and 1.2 are our choice (`config/checks.csv`). The recalculation is made on Lena, the exploratory municipality.
```

We save both files, record and push:

```
git add CHECKS.md config/checks.csv
git commit -m "Check of robustness: the recalculation fixed before it is made"
git push
```

Now the rule has a date on GitHub, and it is earlier than the recalculation.

**In short:** the order of the sections, the four runs and what is counted are written down and pushed before the calculation.

## Building block 5. Robustness: four runs

How do we run the tool with other settings? The tool reads its settings from the folder `config`, which lies next to its code. For the installed plugin this is a folder inside the QGIS profile. So the script does this: it writes a changed file there, runs the general algorithm, and puts the file back. Four times over.

There is a danger here. If a run fails halfway, a changed file is left in the plugin folder, and all the following calculations go on with someone else's limits, without our knowing. For such cases Python has the word `finally`. A `finally` block after `try` always runs: both when everything went well and when an error happened inside `try` [6]. That is where we put the restoring of the settings.

We create `linereach_lena/scripts/11_02_robustness.py`.

**Part one: data and input.**

```python
# The check "Robustness" of CHECKS.md: the run on the municipality with one settings file changed at a time.
# For each of the four runs: how many of the 20 top-priority line sections of the unchanged run (output/lena_checks)
# are again among the first 20. Only the four counts are printed; the list of sections is not shown.
# The settings are changed in the folder of the installed plugin and put back at the end, whatever happens.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Dirección General del Catastro, INSPIRE Buildings; fire stations: our table (data/fire_stations.csv).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open. Four runs: several minutes.

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach                                 # the installed plugin: we need the folder it was installed to

SETTINGS = ["distance_bands.csv", "road_speeds.csv", "urgency_matrix.csv"]

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
plugin_config = Path(linereach.__file__).parent / "config"
base_folder = project_folder / "output" / "lena_checks"
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: float(row["value"]) for row in csv.DictReader(f) if row["check"] == "robustness"}
top_sections = int(settings["top_sections"])
min_kept = int(settings["min_kept"])
layer_of = {name: project.mapLayersByName(name)[0]
            for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
roads = QgsVectorLayer(f"{project_folder / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
stations = QgsVectorLayer(f"{(project_folder / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326",
                          "fire_stations", "delimitedtext")
runs = [("bands_low", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_low"]),
        ("bands_high", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_high"]),
        ("speeds_low", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_low"]),
        ("speeds_high", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_high"])]

# Check the input
for name in SETTINGS:
    if (plugin_config / name).read_text(encoding="utf-8") != (tool_folder / "config" / name).read_text(encoding="utf-8"):
        raise ValueError(f"{name} of the installed plugin differs from the one in the tool folder")
if not (base_folder / "sections.gpkg").exists():
    raise ValueError(f"no sections.gpkg in {base_folder}: run the plugin first")
for label, name, columns, factor in runs:
    if (project_folder / "output" / "robustness" / label).exists():
        raise ValueError(f"output/robustness/{label} already exists: move it away first")
```

The line `import linereach` takes the installed plugin as an ordinary Python package: QGIS already loaded it when we installed the plugin. `linereach.__file__` is the path to the plugin's file `__init__.py`, and `.parent` is its folder, which holds `config`. The list `runs` is the four runs: a name, a settings file, the columns we multiply, and the factor from `checks.csv`.

There are three checks of the input. The settings of the installed plugin must coincide with the settings in the tool folder, otherwise it is unclear what we are measuring from. The original run must be in place. And the folders of the four runs must not exist yet: the general algorithm does not write into a folder that already holds results.

**Part two: two functions.**

```python
def first_sections(folder: Path) -> list:
    """The top-priority sections of a run, in the order of CHECKS.md: class, then dwellings, then travel time."""
    layer = QgsVectorLayer(str(folder / "sections.gpkg"), "sections", "ogr")
    rows = [(s["urgency"], -s["dwellings"], -(s["longest_min"] or 0), s["line_source"], s["section"])
            for s in layer.getFeatures() if s["buildings"] > 0]
    rows.sort()
    return [(row[3], row[4]) for row in rows[:top_sections]]


def write_scaled(name: str, columns: list, factor: float) -> None:
    """Writes to the plugin folder the settings file with the given columns multiplied by factor."""
    with open(tool_folder / "config" / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for column in columns:
            if row[column] != "":
                row[column] = f"{float(row[column]) * factor:g}"
    with open(plugin_config / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
```

`first_sections` opens the sections layer from the folder of a run and keeps the sections that have buildings near them. Each section becomes a set of five values, in the order in which we want to sort. Python compares such sets from left to right: first the urgency class, with equal class the second value, and so on. The dwellings and the time are written with a minus sign: sorting goes from smaller to larger, and we want more dwellings and a longer drive to come first. `s["longest_min"] or 0` puts a zero where there is no time. The function gives back the first 20 sections, each as a pair "line source, section number".

`write_scaled` reads a settings file from the tool folder, multiplies the right columns and writes the result into the plugin folder. It leaves an empty cell alone (the last band has no upper limit). The notation `f"{...:g}"` prints a number without unnecessary zeros: `8`, not `8.0`.

**Part three: the calculation.**

```python
# Calculate
base = first_sections(base_folder)
kept = {}
try:
    for label, name, columns, factor in runs:
        write_scaled(name, columns, factor)
        folder = project_folder / "output" / "robustness" / label
        processing.run("linereach:municipality", {
            "BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"],
            "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]],
            "ROADS": roads, "STATIONS": stations, "SERVICE": "SEPA",
            "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830",
            "MARGIN": 20000, "SECTION": 500, "NOTE": f"Lena (INE 33033); robustness, {label}: {name} times {factor:g}",
            "FOLDER": str(folder)})
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
        changed = first_sections(folder)
        kept[label] = sum(1 for section in base if section in changed)
finally:
    for name in SETTINGS:
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
```

Inside `try` there is a loop over the four runs: write the changed file, run the algorithm into its own folder, put the file back, count how many of the original sections stayed among the first. In `finally` all three settings files are copied once more from the tool folder into the plugin folder. If everything went well, this changes nothing. If a run failed, it restores the settings.

**Part four: the outcome.**

```python
# Check the result
if len(base) != top_sections:
    raise ValueError(f"the unchanged run has only {len(base)} sections with buildings")
for label, name, columns, factor in runs:
    print(f"{label:12} {name:20} times {factor:g}: {kept[label]:2} of {top_sections} stay among the first {top_sections}")
worst = min(kept.values())
print(f"smallest count: {worst}; threshold: at least {min_kept}; the check {'passed' if worst >= min_kept else 'failed'}")
```

We save the file, open it in the console editor and press **Run Script**. The four runs take about five minutes, and QGIS does not respond during that time. The answer:

```
bands_low    distance_bands.csv   times 0.8: 16 of 20 stay among the first 20
bands_high   distance_bands.csv   times 1.2: 16 of 20 stay among the first 20
speeds_low   road_speeds.csv      times 0.8: 12 of 20 stay among the first 20
speeds_high  road_speeds.csv      times 1.2: 16 of 20 stay among the first 20
smallest count: 12; threshold: at least 10; the check passed
```

In three runs of the four, 16 sections of 20 stay in place. In one, with the slow speeds, 12. The smallest number is 12, the threshold 10: the check passed.

Why slow speeds change the order most can be seen in the run reports:

```python
for label in ["bands_low", "bands_high", "speeds_low", "speeds_high"]:
    report = (home / "output" / "robustness" / label / "run_report.txt").read_text(encoding="utf-8").split("\n")
    print(label, [line[8:] for line in report if line.startswith(("result: buildings", "result: urgency"))])
```

After the last line, **Enter** twice.

```
bands_low ['buildings: 4183; by band: {1: 47, 2: 114, 3: 275, 4: 771, 5: 2976}', 'urgency: class 1: not shown, class 2: not shown, class 3: 123 buildings, 220 dwellings, class 4: 341 buildings, 355 dwellings, class 5: 3690 buildings, 7590 dwellings']
bands_high ['buildings: 4183; by band: {1: 70, 2: 230, 3: 513, 4: 1062, 5: 2308}', 'urgency: class 1: not shown, class 2: not shown, class 3: 244 buildings, 345 dwellings, class 4: 631 buildings, 734 dwellings, class 5: 3252 buildings, 7059 dwellings']
speeds_low ['buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'urgency: class 1: 11 buildings, 12 dwellings, class 2: 87 buildings, 167 dwellings, class 3: 243 buildings, 289 dwellings, class 4: 621 buildings, 757 dwellings, class 5: 3221 buildings, 6971 dwellings']
speeds_high ['buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'urgency: class 2: 32 buildings, 33 dwellings, class 3: 149 buildings, 251 dwellings, class 4: 404 buildings, 485 dwellings, class 5: 3598 buildings, 7427 dwellings']
```

When the limits change, the number of buildings in the bands changes (47 or 70 in the first instead of 53), and the order of the sections shifts moderately. When the speeds change, the bands stay as before, but the time changes. With speeds 20% lower, the time of many buildings crosses the limits of the urgency table, 10, 20 and 30 minutes: 11 buildings end up in class 1 and 87 in class 2, while in the original run the two classes together hold 39 buildings, and one of them has fewer than five. With speeds 20% higher, not one building is left in class 1. Other sections take the first places in the order.

What follows from this. The order of the sections is more sensitive to speed than to the band limits. Our time is a lower bound: in a storm an engine drives more slowly than the limit. So whoever uses the list of sections should look at it together with a run at reduced speeds. The tool allows this: the speeds are in a settings file.

**In short:** 16, 16, 12 and 16 out of 20; the robustness check passed; the order holds weakest at slow speeds.

## Checking the result a second way

**Dwellings.** We calculate the sum ourselves in the console, in one line, without the script:

```python
sum(b["numberOfDwellings"] or 0 for b in project.mapLayersByName("residential_buildings")[0].getFeatures())
```

```
8196
```

And we look at the Lena lines of the census table with our own eyes:

```python
[line for line in (home / "data" / "59525.csv").read_text(encoding="utf-8-sig").split("\n") if "33033" in line]
```

```
['Total Nacional;33033 Lena;Total;8.156', 'Total Nacional;33033 Lena;Vivienda principal;4.862', 'Total Nacional;33033 Lena;Vivienda no principal;3.294']
```

8196 and 8156: the script took the same numbers. We can also see that of the 8156 dwellings of the census, 4862 are main dwellings and 3294 are non-main, that is, empty dwellings and second homes. A dwelling is not the same thing as the household that lives in it.

**The settings are in place.** After the robustness script we compare the three files of the installed plugin with the files in the tool folder:

```python
import linereach
```

```python
tool_folder = home.parent / "linereach"
```

```python
[(Path(linereach.__file__).parent / "config" / name).read_text(encoding="utf-8") == (tool_folder / "config" / name).read_text(encoding="utf-8") for name in ["distance_bands.csv", "road_speeds.csv", "urgency_matrix.csv"]]
```

```
[True, True, True]
```

All three files have come back.

## Building block 6. The documents, and the version tag

**Edit: the data register.** We open `linereach/docs/DATA.md`. There are five edits: the new source D7 in four places of the file, and one cell for D8.

*Why.* The census is a new source, and the register keeps for every source its licence, attribution, conditions and a record of the download. For D8, the openrouteservice service, the table still says that the conditions are yet to be read, although we read them on the day of the requests.

**The first.** *Where.* The first line under the title. Before: `Version 0.9, 2026-12-26.` After: `Version 0.10, 2026-12-29.`, with the day of the edit in place of this date.

**The second.** *Where.* The table `## Sources`, after the line `| D6 | Fire stations |`. The new line:

```markdown
| D7 | INE, Censos de Población y Viviendas 2021 | number of dwellings by municipality, the independent count for the check "Dwellings" | INE website, municipal results of the census | CC BY 4.0 |
```

**The third.** *Where.* The same table, the line `| D8 | openrouteservice, HeiGIT |`, the last cell.

Before:

```markdown
terms of use and request limits to be read and recorded before the first request
```

After:

```markdown
terms of service of HeiGIT, read on 2026-12-26 (Conditions, D8); the travel times received: CC BY-SA 4.0
```

**The fourth.** *Where.* The section `## Attribution`, after the line `- D5:`; and the section `## Conditions`, after the line `- **D8.**`. Two new lines:

```markdown
- D7: `Elaboración propia con datos extraídos del sitio web del INE: www.ine.es`; the table as it is: `Fuente: Sitio web del INE: www.ine.es`
```

```markdown
- **D7.** Legal notice of the INE website, section "Reutilización de la información contenida en este sitio web", read on 2026-12-29 before the download: statistical information is offered under CC BY 4.0; the source is cited with the formulas above, together with the date of the last update where the original gives one, and nothing may suggest that INE takes part in or supports the reuse.
```

**The fifth.** *Where.* The table `## Downloads`, after the line `| D6 |`. The new line:

```markdown
| D7 | INE, Censo de Población y Viviendas 2021, municipal results, table "Total viviendas familiares convencionales por tipo de vivienda" (`https://www.ine.es/jaxi/Tabla.htm?tpx=59525`); file `59525.csv`, values separated by `;` | 1 January 2021 | 2026-12-29 | 1,356,480 bytes; all the municipalities of Spain, three rows for each (total, main, not main); Lena (33033): 8,156 dwellings; kept in `data/` of the working folder of the municipality, not in this folder |
```

**Edit: the specification.** We open `linereach/docs/SPEC.md`.

*Why.* The table of outputs differs from what the tool actually writes: the table by parish is a CSV file, and the grid is a GeoPackage layer and two GeoTIFF rasters. The specification is the only description of what the tool does, so we correct it.

*Where.* The first line under the title: `Version 0.5, 2026-12-28.` → `Version 0.6, 2026-12-29.` And the section `## 5. Outputs`, rows 3 and 4.

Before:

```markdown
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoTIFF | municipality, public |
```

After:

```markdown
| 3 | Table by sub-area | CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoPackage and GeoTIFF | municipality, public |
```

**Edit: the changelog.** We open `linereach/CHANGELOG.md`.

*Where.* Under the title `# Changelog`, in front of the section `## 0.4`. We insert a new section; after it, one empty line. In place of `<date>` goes the day the checks were made; for us `29 December 2026`.

```markdown
## Towards 0.9

### <date>
- Version 0.4.1, tag `v0.4.1`: the version with which development on Lena ends. From this tag to version 1.0 the code of the calculation and the settings files do not change.
- Algorithm "All results for one municipality": at the start of the run it checks that the algorithm `gdal:rasterize` is there, and stops with a message that says what to switch on. Until now a run with the Processing plugin switched off stopped at the first raster, after three layers were written. The calculation does not change: for Lena the run report is the same.
- Check "Dwellings" (Lena): 8,196 dwellings in the residential buildings of the cadastre (release of 21 August 2026) against 8,156 in the census of INE (1 January 2021), +0.5 %; threshold 10 %: passed.
- Check "Travel time" with this version, on the 30 pairs drawn on 26 December 2026 and the times received from openrouteservice that day: 29 pairs with a route; ratio of the tool's time to that of openrouteservice from 0.528 to 1.011, median 0.715; none outside 1/10 to 10: not failed.
- Check "Distances" by the voltage class of the nearest BTN line, as the rule of 23 December 2026 asks (buildings, confirmed against BTN, confirmed against the tool): below 100 kV 76, 59, 62; 100 to 150 kV 2, 1, 1; 220 kV 3, 3, 3; 400 kV 19, 7, 8. Two classes hold too few buildings to say anything; near the 400 kV lines 7 of 19 are confirmed.
- Check "Robustness" (Lena), by the rule fixed before the recalculation: of the 20 top-priority line sections, 16 stay among the first 20 with the band boundaries times 0.8, 16 with the boundaries times 1.2, 12 with the road speeds times 0.8 and 16 with the speeds times 1.2. Smallest count 12, threshold 10: passed.
- Documents: data register, INE census (D7) with its licence, attribution and download, the terms of openrouteservice (D8) as read on 26 December 2026; specification, section 5: the table by sub-area is a CSV file, the grid is a GeoPackage layer and two GeoTIFF rasters.
```

The numbers in the four entries about the checks are ours, for Lena. On other data there will be other numbers here.

We save the three files and record them:

```
git add CHANGELOG.md docs/DATA.md docs/SPEC.md
git commit -m "Checks on Lena reported: dwellings, travel time, distances by voltage class, robustness"
```

**The version tag.** Until now a version was an entry in the changelog. Now we need more: to be able to point at a particular record of the history and say "this code, and no other, was run on Cabrales". Git has a **tag** for this: a name attached to one record of the history. A tagged record is found by its name, not by a string of letters and digits.

There are two kinds of tags. A lightweight one is only a name. An **annotated tag** is itself kept in the history as an object: it records the date, the name and the email of whoever put it on, and a message [5]. We need the second kind: the date of the tag is part of the proof that the code was frozen before the run on Cabrales.

```
git tag -a v0.4.1 -m "Version 0.4.1: development on Lena ends here"
```

The key `-a` asks for an annotated tag, and after it comes the name of the tag; `-m` is the message. The tag is put on the last record of the history. We check:

```
git tag -n1
```

```
v0.4.1          Version 0.4.1: development on Lena ends here
```

We push the history and the tag. A tag does not go by itself with `git push`; it is pushed by its name:

```
git push
git push origin v0.4.1
```

The answer of the second command ends with the line:

```
 * [new tag]         v0.4.1 -> v0.4.1
```

On GitHub the tag appears in the list of the repository's tags, **Tags**.

From this minute the rule we set ourselves applies: from the tag to version 1.0, the code of the calculation and the settings files do not change. The documents, the description of the plugin and the packaging may change.

**In short:** the outcomes of the four checks are in the changelog; the data register and the specification have been brought in line with what exists; the record carries the Git tag `v0.4.1`.

## What we show and what we do not

What goes outside are only totals: the number of dwellings of the municipality, the distribution of the time ratios, the counters by voltage class, the four robustness numbers. The list of the most urgent sections stays with whoever ran the tool: the robustness script neither prints nor saves it. The identifiers of the buildings from `travel_time_check.csv` and from the layer `check_sample` do not appear in the answers of the scripts.

## Did you know

The 2021 census in Spain is not built the way we are used to thinking of censuses. According to INE's own description, the main methodological novelty of this census is that it is built mainly on administrative registers [7]. For our check this is an important caveat. We call the census an independent count, and it is independent in the sense that it is made by another institution, for another purpose and on another date. But exactly which registers it is based on, and whether the cadastre is among them, we have not checked. So the agreement to 0.5% says that we read the cadastre correctly and lost nothing in selecting the residential buildings. It does not prove that the cadastre itself counts dwellings correctly.

## Programmer's secrets

**The rule before the result.** Everything that can be chosen in different ways (a threshold, a sample, an order, a factor) is written down and published before the calculation. The date of the record on GitHub then protects the result better than any words: it can be seen that the rule was not fitted.

**`finally` for everything that has to be put back.** A script has temporarily changed a file, a setting, a folder: the restoring goes into `finally`. Then a failed run does not leave a mine behind it.

**The version in the report.** The version number stands in one place, `metadata.txt`, and goes into every run report. From the report it can always be seen what code produced the result, and with the Git tag that code can be taken out of the history.

## New terms

| Term | What it means |
|---|---|
| robustness | the answer changes little when our own choices change a little |
| tag | a name attached to one record of the Git history |
| annotated tag | a tag that keeps the date, the author and a message |
| frozen version | a tagged version whose code of the calculation no longer changes |
| `finally` clause | the part of `try` that always runs, whether there was an error or not |

## If something goes wrong

| What we see | Why | What to do |
|---|---|---|
| `the algorithm gdal:rasterize is missing: switch on the plugin Processing ...` | the Processing plugin is switched off in QGIS | **Plugins → Manage and Install Plugins → Installed**, tick Processing, run again |
| `ValueError: the table of INE has no row for 33033` | the folder `data` holds another table, or `INE_CODE` has another code | download the file from the address in the section "Data for this lesson"; check the code |
| `ValueError: distance_bands.csv of the installed plugin differs from the one in the tool folder` | the archive installed is from the wrong record of the history, or a changed file was left in the plugin folder | build the archive from the last record and install it again through **Install from ZIP** |
| `ValueError: output/robustness/bands_low already exists: move it away first` | the robustness script has already been run | move the folder `output/robustness` into `output/archive`, with the date in the name |

We see the first message ourselves today, when we check the stop. The other three do not come up today: they are the messages of the input checks of our scripts.

## Your data

- The census table is one for all of Spain: for another municipality only `INE_CODE` changes.
- The time check needs your own file of pairs with the time from the routing service; without it, the third part of the checks script has to be removed.
- The voltage class field `tensi_0710` exists for BTN lines all over Spain. In another country the lines will have another field and other classes.
- In the robustness script the names of the layers change, and so do the fire station service (`SERVICE`), the field with the names of the districts and the text `NOTE`. The factors are taken from `checks.csv`.

## Three questions to think about

1. Why did we push the robustness rule to GitHub before the recalculation, and not together with the result?

:::{dropdown} Answer
Because the rule had free choices: the order of the sections, the factors, what to count. If they are made after the recalculation, one can, even without wishing to, choose the variant in which the result is better. The date of the record shows that the rule appeared before the numbers.
:::

2. Why does the robustness script need a `finally` block, if the settings are put back after each run anyway?

:::{dropdown} Answer
The restoring line inside the loop runs only if the run has got to the end. If the algorithm stops with an error, that line is never reached, and a changed file is left in the plugin folder. `finally` runs in any case.
:::

3. The dwellings check passed with a difference of 0.5%. What exactly does it confirm?

:::{dropdown} Answer
That the number of dwellings we take from the cadastre for the residential buildings of Lena is close to the independently published number of the census, that is, we read the cadastre correctly and did not lose dwellings in the selection. It does not confirm that anyone lives in the dwellings: according to the census, 3294 of the 8156 dwellings of Lena are non-main.
:::

## Three exercises

1. Calculate in the console what share of the dwellings of Lena are non-main according to the census. Take the numbers from the lines of the census table that we printed during the check.

:::{dropdown} Answer
```python
round(100 * 3294 / 8156, 1)
```

```
40.4
```

About 40% of the dwellings of Lena are empty or second homes.
:::

2. In the file `config/distance_bands.csv` the band limits are 10, 25, 50 and 100 m. Without running the tool, say which band a house 9 m from a line falls into with the original limits, and with the limits multiplied by 0.8.

:::{dropdown} Answer
With the original ones, the first (from 0 to 10 m). With the multiplied ones the limits become 8, 20, 40 and 80 m; the lower limit belongs to the band and the upper one does not: 9 m falls into the second (from 8 to 20 m).
:::

3. Write a line in the console that, for the tuples `(class, dwellings)` of three sections `[(2, 14), (1, 3), (2, 30)]`, gives the order "the more urgent first, and with equal class, where there are more dwellings".

:::{dropdown} Answer
```python
sorted([(2, 14), (1, 3), (2, 30)], key=lambda row: (row[0], -row[1]))
```

```
[(1, 3), (2, 30), (2, 14)]
```
:::

## Notes and sources

1. LineReach: the check rules `CHECKS.md`, the settings of the checks `config/checks.csv`, the version plan `docs/ROADMAP.md`, the specification `docs/SPEC.md`, the data register `docs/DATA.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registration on OSF: "Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan", sections 9 (checks), 12 (order of work) and 15 (what the study does not do). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. INE, Censo de Población y Viviendas 2021, Resultados municipales, table "Total viviendas familiares convencionales por tipo de vivienda". <https://www.ine.es/jaxi/Tabla.htm?tpx=59525> (accessed and downloaded 29.12.2026). Elaboración propia con datos extraídos del sitio web del INE: www.ine.es
4. INE, Aviso legal, section "Reutilización de la información contenida en este sitio web". <https://www.ine.es/dyngs/AYU/index.htm?cid=125> (accessed 29.12.2026).
5. Git, documentation of the command `git tag`: annotated and lightweight tags. <https://git-scm.com/docs/git-tag> (accessed 29.12.2026).
6. Python, The Python Tutorial, section 8.7 "Defining Clean-up Actions". <https://docs.python.org/3/tutorial/errors.html> (accessed 29.12.2026).
7. INE, metadata of the operation "Censos de Población y Viviendas". <https://www.ine.es/dynt3/metadatos/RespuestaDatos.html?oper=8> (accessed 29.12.2026).
8. The runs and calculations of the lesson: QGIS 4.4.0, Python 3.12.11, 29.12.2026; data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); route times © openrouteservice by HeiGIT | Data from OpenStreetMap.
