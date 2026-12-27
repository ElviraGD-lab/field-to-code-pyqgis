---
title: "The run report: what, on what data and with which settings"
---

## Where we left off

The tool has a Processing algorithm, "Distance to power lines". In its window a person chooses the residential buildings, one or more lines layers and a coordinate system, presses **Run** and gets a layer: for each building, the distance to the nearest line, the layer in which that line was found, and the distance band. The calculation runs on the functions of the core and the QGIS layer module, and the result by band is written to the window's log.

But after the calculation no trace is left by which it could be repeated. In a month nobody will be able to say which buildings file and lines file were the input, which band limits were in the bands file, or in which version of QGIS it was all calculated. The window's log disappears with the window.

Today the algorithm learns to write a **run report**: a short text file that records what was run, on which files, with which settings, and what came out. Each input file in the report is identified by its checksum.

Files of the lesson. There is one new name:

| File | What we call it | What it is |
|---|---|---|
| `linereach/linereach_algorithm.py` | **algorithm module** | module: the Processing algorithm and the LineReach group in the Processing Toolbox panel |
| `linereach/linereach_core.py` | **core** | module: rules and calculations without a map |
| `linereach/config/distance_bands.csv` | **bands file** | settings file: the limits of the distance bands |
| `output/run_report.txt` | **run report** | new: a text file that the algorithm writes on every run; that is what we will call it for the rest of the book |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. Version 0.2 turns the scripts into a tool: the same calculation as one Processing algorithm, with settings in files and a **run report**, in QGIS 3.44 and 4.x [1].

In the specification the run report is result 6: the input data, their dates and versions, the tool version, the parameters; the format is text; it is needed by whoever repeats the calculation [1]. It is the only new result of version 0.2 [1].

For the LineReach study the report is evidence. Under the registration the tool is developed on Lena and then run without changes on Cabrales [6]. "Without changes" has to be shown: the same tool version, the same bands file, the same coordinate system. Two run reports laid side by side show it line for line.

## Preparation

The algorithm module will change, and Python remembers a module loaded earlier. So we start with a clean QGIS.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS | close QGIS completely: **QGIS → Quit QGIS** on macOS, **Project → Exit QGIS** on Windows and Linux | the QGIS window has closed |
| 2 | Finder on macOS, File Explorer on Windows, the file manager on Linux | open the workspace `linereach_lena` and double-click `linereach_lena.qgz` | the QGIS project has opened with the project layers |
| 3 | QGIS | **Plugins → Python Console** | the Python console has opened at the bottom |
| 4 | VS Code | **File → Open Folder…** → the tool folder `linereach` → **Open** | the list of files of the tool folder on the left |

The answers in this lesson are ours [7].

## What we want to know

What to record about a run so that it can be repeated and checked, and how the algorithm writes this to a file itself.

The picture of the lesson:

```
Run  (the window or processing.run)
  form:  BUILDINGS, LINES, CRS, NOTE (new)  ->  OUTPUT, REPORT (new)
  work:  the same calculation for every building
  at the end the algorithm writes run_report.txt:
     tool        LineReach 0.2.dev0, algorithm linereach:distances
     run         date and time of the run
     QGIS        version of QGIS
     Python      version of Python
     area and data dates   the note from the form
     CRS of the run
     buildings   layer, features, file, SHA-256 of the file
     lines       one line for every line layer
     settings    config/distance_bands.csv, SHA-256
     result      buildings by band
```

The diagram reads from top to bottom. The run, from the window or from the console, is the same as before. The form has two new fields. The first, `NOTE`, is the person's note: which territory, and data of which dates. The second, `REPORT`, is where to put the run report. The work of the algorithm does not change: the same calculation for every building. At the very end the algorithm writes the report. The report has ten kinds of line, from top to bottom: the tool and its version, the time of the run, the QGIS and Python versions, the note on the territory and dates, the coordinate system, the input buildings layer, one line for each lines layer, the bands file and the result of the calculation. The input files and the bands file are recorded with their SHA-256 checksum.

Step by step:

1. **What to record about a run.** Which lines are needed by whoever repeats the calculation, and why.
2. **A checksum is a fingerprint of a file.** How to tell that a file is the very same one.
3. **Two new form fields.** A text field and an output file field.
4. **The algorithm writes the report.** The new lines of the algorithm module.
5. **The run and the report.** From the console and from the window.

The new skill of the lesson is recording exactly what was calculated: versions, input files with checksums, settings and the result. The code of the lesson belongs to the QGIS layer.

The check of the lesson: the checksums in the report match the sums calculated by another program, `shasum` in the terminal; a second run on the same files gives the same report, except for the line with the time.

## Data for this lesson

There are no new data. We work with the layers of the QGIS project in EPSG:25830:

| Layer | Source | Attribution |
|---|---|---|
| `residential_buildings` in `output/buildings.gpkg` | cadastre, release of 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` in `output/lines.gpkg` | BTN, release of 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` in `output/lines.gpkg` | OpenStreetMap, data up to 13.12.2026 | © OpenStreetMap contributors |

These are the dates we will write in the report's note.

## Building block 1. What to record about a run

We picture someone who, six months from now, has received our layer of buildings with bands and wants to repeat the calculation: an engineer at a network operator, a reviewer of the paper, or ourselves on Cabrales. What do they need to know?

| Question of whoever repeats it | Report line | Where the algorithm gets it from |
|---|---|---|
| Which tool was it calculated with? | `tool`: name, version, full address of the algorithm | the version is written in the algorithm module; the address is `self.id()` |
| When? | `run`: date and time of the run | the computer's clock |
| In which program? | `QGIS`, `Python`: versions | `Qgis.version()`, `platform.python_version()` |
| Which territory, data of which dates? | `area and data dates`: the note | the form field `NOTE`: the person writes it |
| In which coordinate system was it measured? | `CRS of the run` | the form field `CRS` |
| On which files? | `buildings`, `lines`: layer, number of features, file, checksum | the layers from the form |
| With which band limits? | `settings`: the bands file and its checksum | the bands file in the tool folder |
| What came out? | `result`: buildings by band | the same line as in the window's log |

Two lines need explaining.

**The tool version.** Until now LineReach had no recorded version number. We write it into the algorithm module: `TOOL_VERSION = "0.2.dev0"`. This is how a version number is written by the Python rules, PEP 440: the ending `.dev0` means "work towards a version, not yet the version itself"; by these rules `0.2.dev0` comes before `0.2` [5]. When version 0.2 is ready, the number becomes `"0.2"`.

**The note on the territory and dates.** The release date of the cadastre or of BTN is not recorded anywhere inside the file `buildings.gpkg`: the algorithm cannot find it out. Nor does it know the code of the municipality: the buildings arrive already selected. So the person writes this information in the form field, and the algorithm carries it into the report as it is. The algorithm cannot check the note. But it can identify the files themselves unambiguously: that is the next building block.

**In short:** the run report answers the questions "with what, when, in which program, on which files, with which settings, and what came out"; what the algorithm cannot know, the territory and the dates of the data, the person writes.

## Building block 2. A checksum is a fingerprint of a file

A file name proves nothing: `buildings.gpkg` can lie in two folders with different contents. Nor does the date the file was changed: it says when the file was touched, not what is in it. We need a way of saying "this is the very same file, byte for byte".

That way is a **checksum**. A program reads all the bytes of a file and, by a special rule, calculates a short string from them. The SHA-256 rule gives a string of 64 characters: digits and the letters a to f. The property for which it is calculated: if even one byte has changed, the sum is different, and not at all like the old one. So in practice equal sums for two files mean that the files are the same.

We check it on two words that differ in one letter. The module `hashlib`, which calculates such sums, comes with Python with nothing to install [4]:

```python
import hashlib
```

```python
hashlib.sha256(b"LineReach").hexdigest()
```

```
'20632105654da6aa7b03e442b834c4146c025f912414f8e8412ca50734834c7e'
```

```python
hashlib.sha256(b"Linereach").hexdigest()
```

```
'14f8740aa7841fe56d019c6dd04764e2ea6a86e89030573bfa3874881378986b'
```

`b"LineReach"` is not a string but **bytes**: the letter `b` before the quotes tells Python that these are raw bytes, as in a file. `hashlib.sha256(...)` calculates the sum of the bytes by the SHA-256 method, and `hexdigest()` writes it in digits and letters. One small letter instead of a capital, and nothing in common is left with the old sum.

Now the sum of a real file. We take the project folder `output`:

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
```

```python
hashlib.sha256((output_folder / "buildings.gpkg").read_bytes()).hexdigest()
```

```
'76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940'
```

`read_bytes()` reads all the bytes of a file. This is the fingerprint of our buildings file: any other file in which even one building has changed will have a different sum.

On another computer the sum will be different, and that is not a mistake. There the file `buildings.gpkg` was written by that computer's own runs of the scripts, and a GeoPackage stores inside it the time it was last written [10]. The buildings are the same, but the bytes of the file differ from one computer to the next, and so does the sum.

One peculiarity. One GeoPackage file can hold several layers: `lines.gpkg` holds both the BTN lines and the OpenStreetMap lines. The sum is calculated over the whole file, so both lines layers will have the same one. And if either of these layers changes, the sum changes for both.

**In short:** the SHA-256 checksum is a 64-character fingerprint of a file; equal sums mean equal files, and one changed byte gives a different sum.

## Building block 3. Two new form fields

Two fields will appear in the algorithm's form. We find their classes the same way as any field: in a ready-made QGIS algorithm with a similar field.

**A text field.** We need a field where the person types a string. The field calculator has one: the name of the new field is typed there.

```python
registry = QgsApplication.processingRegistry()
```

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:fieldcalculator").parameterDefinitions()][:2]
```

```
[('INPUT', 'QgsProcessingParameterFeatureSource'), ('FIELD_NAME', 'QgsProcessingParameterString')]
```

A text field is `QgsProcessingParameterString` (String) [3].

**An output file field.** We need a field where the person chooses where to save a file. The algorithm Basic statistics for fields calculates statistics of a field and saves them to an HTML file:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:basicstatisticsforfields").parameterDefinitions()]
```

```
[('INPUT_LAYER', 'QgsProcessingParameterFeatureSource'), ('FIELD_NAME', 'QgsProcessingParameterField'), ('OUTPUT', 'QgsProcessingParameterFeatureSink'), ('OUTPUT_HTML_FILE', 'QgsProcessingParameterFileDestination')]
```

An output file field is `QgsProcessingParameterFileDestination` (File Destination, where to write a file) [3]. It is a relative of the feature sink: the sink takes the features of a layer, while this field gives a path at which the algorithm itself writes a file.

In the algorithm module, in the method `initAlgorithm`, they are written like this; these are lines of the file, not commands for the console:

```python
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
```

```python
        self.addParameter(QgsProcessingParameterFileDestination(
            "REPORT", "Run report", "Text files (*.txt)"))
```

For the text field, as for all fields, first comes the name for code, then the label for the window. `optional=True` makes the field optional: the algorithm runs with an empty note too, and the report then says `not given`. In the window QGIS itself adds `[optional]` to the label of such a field. For the output file field the third argument is which files to offer in the save window: text files ending in `.txt` [3].

The values of the fields are taken in the algorithm's work in the same way as the others, with the `parameterAs…` methods:

| Field | Method | What it returns |
|---|---|---|
| `NOTE` | `self.parameterAsString(parameters, "NOTE", context)` | the note as a string, empty if nothing was typed |
| `REPORT` | `self.parameterAsFileOutput(parameters, "REPORT", context)` | the path to the report file |
| `BUILDINGS` | `self.parameterAsVectorLayer(parameters, "BUILDINGS", context)` | the buildings layer itself: it can be asked which file it comes from |

The third line is needed because the feature source, which the algorithm already takes for the calculation, returns features but does not say which file they came from. The layer does [3].

**In short:** the note is a text field, `QgsProcessingParameterString`, optional; the place of the report is an output file field, `QgsProcessingParameterFileDestination`; their values are taken with the methods `parameterAsString` and `parameterAsFileOutput`.

## Building block 4. The algorithm writes the report

How does a layer know its file? Every QGIS layer has the method `source()`, the address of its source [3]. For a layer from a GeoPackage the address has two parts separated by a vertical bar `|`: the path to the file and the name of the layer inside the file. We look at the second part and at the file name from the first:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
buildings.source().split("|")[1]
```

```
'layername=residential_buildings'
```

```python
Path(buildings.source().split("|")[0]).name
```

```
'buildings.gpkg'
```

`split("|")` cuts the address at the vertical bar, `[0]` is the path to the file, and `Path(...).name` is only the file name, without folders. The report gets the file name, not the full path: the path contains the name of the computer's user and is different for everyone, while the name and the checksum are enough to identify the file.

Now the new text of the algorithm module. The changes are in six places:

| Where in the module | What is new |
|---|---|
| the module description at the top | a line: every run writes a report |
| `import` | `datetime`, `hashlib`, `platform`; two field classes: `QgsProcessingParameterFileDestination`, `QgsProcessingParameterString` |
| after `import` | `TOOL_VERSION` and two functions: `sha256_of`, the checksum of a file, and `describe_layer`, the report line about a layer |
| `shortHelpString` | a sentence about the report |
| `initAlgorithm` | the fields `NOTE` and `REPORT` |
| `processAlgorithm` | take the note, the report path and the buildings layer; the result goes into the variable `summary`; at the end the step `# Save`: build and write the report; return `REPORT` too |

The calculation itself, the loop over the buildings, does not change in a single line.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | VS Code, the list of files on the left | click `linereach_algorithm.py` | the file has opened on the right |
| 2 | the file `linereach_algorithm.py` | select all the text: **Cmd+A** on macOS, **Ctrl+A** on Windows and Linux | all the text is selected |
| 3 | the file `linereach_algorithm.py` | paste the whole text below in its place | the new text is in the file |
| 4 | VS Code | **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux | the dot by the file name on the tab has disappeared: the file is saved |

```python
"""LineReach algorithm for QGIS Processing: distance from every residential building to the nearest power line.

A module: it defines the algorithm and its provider, and prints nothing.
The calculation uses the core (linereach_core.py) and the QGIS layer module (linereach_qgis.py) next to this file.
Every run writes a run report: what was run, on which files, with which settings.
"""

from datetime import datetime
from pathlib import Path
import hashlib
import platform

from qgis.core import (
    Qgis,
    QgsFeature,
    QgsFeatureRequest,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterFileDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterString,
    QgsProcessingProvider,
    QgsSpatialIndex,
)
from qgis.PyQt.QtCore import QMetaType

import linereach_core as core
import linereach_qgis

# Version of LineReach as PEP 440 writes it: "0.2.dev0" is the work towards version 0.2.
TOOL_VERSION = "0.2.dev0"
BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"


def sha256_of(path: Path) -> str:
    """The SHA-256 checksum of a file, in letters and digits."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe_layer(layer, count: int) -> str:
    """One line of the run report about an input layer: its name, features, file and the checksum of the file."""
    path = Path(layer.source().split("|")[0])
    if not path.is_file():
        return f"{layer.name()}, {count} features, not saved in a file"
    return f"{layer.name()}, {count} features, file {path.name}, SHA-256 {sha256_of(path)}"


class DistanceToLines(QgsProcessingAlgorithm):
    """For every residential building: the distance to the nearest line of any given layer, its layer and the band."""

    def name(self):
        return "distances"

    def displayName(self):
        return "Distance to power lines"

    def shortHelpString(self):
        return ("For every residential building, the distance in metres from its wall to the nearest line "
                "of any of the given line layers, the name of that layer and the distance band "
                "from config/distance_bands.csv. The distance is measured in the projected CRS of the run. "
                "The run report records the versions, the note on the area and data dates, the input files "
                "with their checksums, the settings and the result.")

    def createInstance(self):
        return DistanceToLines()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "BUILDINGS", "Residential buildings", [Qgis.ProcessingSourceType.VectorPolygon]))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterCrs(
            "CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Buildings with distance and band"))
        self.addParameter(QgsProcessingParameterFileDestination(
            "REPORT", "Run report", "Text files (*.txt)"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        buildings = self.parameterAsSource(parameters, "BUILDINGS", context)
        buildings_layer = self.parameterAsVectorLayer(parameters, "BUILDINGS", context)
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        report_path = self.parameterAsFileOutput(parameters, "REPORT", context)
        bands = core.read_bands(BANDS_FILE)

        # Check the input
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")

        # Calculate
        request = QgsFeatureRequest().setDestinationCrs(crs, context.transformContext())
        flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
        indexes = {layer.name(): QgsSpatialIndex(layer.getFeatures(request), flags=flags) for layer in line_layers}

        fields = QgsFields(buildings.fields())
        fields.append(QgsField("distance_m", QMetaType.Type.Double))
        fields.append(QgsField("line_source", QMetaType.Type.QString))
        fields.append(QgsField("band", QMetaType.Type.Int))
        sink, dest_id = self.parameterAsSink(parameters, "OUTPUT", context, fields, buildings.wkbType(), crs)

        total = buildings.featureCount()
        building_bands = []
        for i, building in enumerate(buildings.getFeatures(request)):
            if feedback.isCanceled():
                break
            geometry = building.geometry()
            distance, source = min((linereach_qgis.nearest_line(index, geometry)[0], name) for name, index in indexes.items())
            band = core.band_for_distance(distance, bands)
            building_bands.append(band)
            feature = QgsFeature(fields)
            feature.setGeometry(geometry)
            feature.setAttributes(building.attributes() + [distance, source, band])
            sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)
            feedback.setProgress(100 * (i + 1) / total)

        # Check the result
        counts = core.count_by_band(building_bands)
        summary = f"{len(building_bands)} buildings of {total}; buildings by band: {dict(sorted(counts.items()))}"
        feedback.pushInfo(summary)

        # Save
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"buildings: {describe_layer(buildings_layer, total)}",
        ]
        report += [f"lines: {describe_layer(layer, layer.featureCount())}" for layer in line_layers]
        report.append(f"settings: config/distance_bands.csv, SHA-256 {sha256_of(BANDS_FILE)}")
        report.append(f"result: {summary}")
        Path(report_path).write_text("\n".join(report) + "\n", encoding="utf-8")
        return {"OUTPUT": dest_id, "REPORT": report_path}


class LineReachProvider(QgsProcessingProvider):
    """The LineReach group in the Processing Toolbox."""

    def id(self):
        return "linereach"

    def name(self):
        return "LineReach"

    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

We go through what is new from top to bottom.

**`sha256_of(path)`** is the same checksum as in the second building block, only in a function: the path to a file → 64 characters. The function is needed in two places, for the layers and for the bands file.

**`describe_layer(layer, count)`** builds the report line about an input layer: the layer name, the number of features, the file name and its checksum. The number of features comes as a separate argument: for the buildings layer we count the features of the source, `total`; if the person ticked **Selected features only** in the window, this is the number of selected buildings, not of all. If the layer is not in a file, for example a temporary layer in memory, the check `path.is_file()` notices it, and the report says `not saved in a file`: there is nothing to calculate a checksum from.

**Taking the data.** Three new lines: the buildings layer `buildings_layer`, the note `note`, the report path `report_path`.

**Checking the result.** The result line is now first put into the variable `summary`: it is needed both in the log and in the report.

**Saving.** The report is a list of lines, `report`. Each line is an f-string with a label and a value:
- `self.id()` is the full address of the algorithm, `linereach:distances`: QGIS builds it from the group name and the algorithm name;
- `datetime.now().astimezone().isoformat(timespec='seconds')` is the date and time of the run in ISO 8601 form, with the time zone, to the second [4];
- `Qgis.version()` and `platform.python_version()` are the versions of QGIS and Python [3, 4];
- `note or 'not given'` is the note, or the words `not given` if it is empty: for `or` an empty string counts as "no", and then what is on the right is taken;
- `report += [... for layer in line_layers]` adds one line for each lines layer, however many were given;
- `"\n".join(report)` glues the lines of the list together, putting a newline `\n` between them;
- `Path(report_path).write_text(..., encoding="utf-8")` writes the text to the file: the partner of the familiar `read_text` [4].

The algorithm now returns two results: `{"OUTPUT": dest_id, "REPORT": report_path}`.

**In short:** two functions, the checksum and the line about a layer; at the end of its work the algorithm builds a list of report lines and writes it to a file; the calculation does not change.

## Building block 5. The run and the report

The algorithm module lies in the tool folder. We add the folder to `sys.path`, take the module and check that it is the new text: it has a version.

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
linereach_algorithm.TOOL_VERSION
```

```
'0.2.dev0'
```

We register the LineReach group in the registry and look at the form of the algorithm:

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

We first put the group into the variable `provider`, and then hand it to the registry. The variable holds the group while QGIS is open. If we hand the group to the registry without a variable, Python may throw it away as unneeded, and then running the algorithm ends with the error `Error creating algorithm from createInstance()`. That is how QGIS plugins do it: the group is kept in a variable [9].

```python
algorithm = registry.algorithmById("linereach:distances")
```

```python
[(p.name(), p.description()) for p in algorithm.parameterDefinitions()]
```

```
[('BUILDINGS', 'Residential buildings'), ('LINES', 'Power line layers'), ('CRS', 'Projected CRS of the run'), ('NOTE', 'Area and data dates, for the run report'), ('OUTPUT', 'Buildings with distance and band'), ('REPORT', 'Run report')]
```

Six fields: the four we had and two new ones.

**Running it from the console.** The lines layers and the note:

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

The note holds the territory, with the INE code of the municipality of Lena, 33033, and the dates of the data, the ones in the data table of the lesson. We put the report in the project folder `output`:

```python
report_file = output_folder / "run_report.txt"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(report_file)})
```

The calculation takes a few seconds. The algorithm returned the report path, the one we gave:

```python
result["REPORT"] == str(report_file)
```

```
True
```

We read the report:

```python
print(report_file.read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.2.dev0, algorithm linereach:distances
run: 2026-12-25T20:44:42+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
```

Everything is there. Our tool, version `0.2.dev0`, and the full address of the algorithm. The time of the run will be different on another computer. QGIS 4.4.0 and Python 3.12.11. The note on the territory and dates. The coordinate system EPSG:25830. 4183 buildings from the file `buildings.gpkg`, 57 BTN lines and 132 OpenStreetMap lines, both layers from `lines.gpkg`, so they have one sum. The bands file with its sum. And the result: the same 53, 175, 395, 950 and 2610 buildings by band as in the log.

On another computer the checksums will be different and will not match ours. That is not a mistake. There the files `buildings.gpkg` and `lines.gpkg` were written by that computer's own runs of the scripts, and a GeoPackage stores inside it the time it was last written [10]: the buildings and lines are the same, but the bytes differ from one computer to the next. The bands file is text, and there even what cannot be seen changes the sum: a space at the end of a line, or a different end-of-line character. What has to match is something else, and we check it below: the sums in the report against the sums that another program calculates from the same files, and two runs on the same computer against each other.

**Running it from the window.**

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | the Processing Toolbox panel has opened |
| 2 | Processing Toolbox | open the **LineReach** group, double-click **Distance to power lines** | the algorithm window has opened; it has the new fields **Area and data dates, for the run report [optional]** and, at the bottom of the **Outputs** section, **Run report** |
| 3 | the field **Residential buildings** | choose `residential_buildings` | the layer is chosen |
| 4 | the field **Power line layers** | the **…** button to the right of the field → tick `lines_btn` and `lines_osm` → **OK** | the field says `2 input(s) selected` |
| 5 | the field **Area and data dates, for the run report [optional]** | type `Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13` | the note is in the field |
| 6 | the fields **Buildings with distance and band** and **Run report** | change nothing | the layer field says `[Create temporary layer]`: the layer will be a temporary one, in memory; the report QGIS itself puts in a file in a temporary folder |
| 7 | the algorithm window | **Run** | the window switches to the **Log** tab; the log has the line `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, and in the **Results** section, `REPORT:` and the path to the file `REPORT.txt` in the QGIS temporary folder; the path is a link, and a click on it opens the folder with this file (on our macOS computer, in Finder) |

```{figure} ../images/ch07-04-report-fields.png
:alt: The Distance to Power Lines algorithm window, the Parameters tab, after step 5: the field Area and data dates, for the run report with the note typed in, and below it the Outputs section with the fields Buildings with distance and band and Run report
:width: 80%

The Distance to Power Lines algorithm window, the Parameters tab, after step 5: the field Area and data dates, for the run report with the note typed in, and below it the Outputs section with the fields Buildings with distance and band and Run report.
```

```{figure} ../images/ch07-04-run-log.png
:alt: The algorithm window after step 7, the Log tab: the run parameters with the note `NOTE`, the line `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}` and, in the Results section, `REPORT:` with the link to the file `REPORT.txt` in the QGIS temporary folder
:width: 80%

The algorithm window after step 7, the Log tab: the run parameters with the note `NOTE`, the line `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}` and, in the Results section, `REPORT:` with the link to the file `REPORT.txt` in the QGIS temporary folder.
```

**In short:** from the console the report goes where we told it with the key `REPORT`; from the window QGIS puts it in a temporary folder and shows the path in the log; the text of the report is the same.

## Checking the result a second way

**The sums with another program.** The checksums in the report were calculated by Python. We calculate them with a program of the operating system and compare. On our macOS computer it is `shasum`; the commands for Linux and Windows are in the table after the answer.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | VS Code | **Terminal → New Terminal** | a terminal has opened at the bottom, in the tool folder `linereach` |
| 2 | the terminal | type the command for the system in use and press **Enter**; ours, on macOS, is the one below | three lines: a sum and a file name |

```bash
shasum -a 256 ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv
```

```
76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940  ../linereach_lena/output/buildings.gpkg
5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659  ../linereach_lena/output/lines.gpkg
dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97  config/distance_bands.csv
```

```{figure} ../images/ch07-04-shasum.png
:alt: The VS Code terminal in the folder `linereach`: the command `shasum -a 256` and the three checksums, the same as in the report
:width: 80%

The VS Code terminal in the folder `linereach`: the command `shasum -a 256` and the three checksums, the same as in the report.
```

`-a 256` is the SHA-256 method; `../` goes one folder up, to where the workspace `linereach_lena` lies next to the tool folder. All three sums match the report character for character. On another computer the sums are different, but they are compared in the same way: with the lines `buildings`, `lines` and `settings` of the report written there.

The same check on the three systems:

| System | Command in the VS Code terminal, in the tool folder `linereach` | Checked |
|---|---|---|
| macOS | `shasum -a 256 ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv` | by us |
| Linux | `sha256sum ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv` [11] | from the documentation; not checked on our computer |
| Windows, PowerShell | `Get-FileHash ..\linereach_lena\output\buildings.gpkg, ..\linereach_lena\output\lines.gpkg, config\distance_bands.csv` [8] | from the documentation; not checked on our computer |

`Get-FileHash` calculates SHA-256 by default and prints the sum in capital letters, `A` to `F` instead of `a`–`f` [8]: the characters are the same, and upper or lower case does not matter in the comparison.

**A second run, the same report.** We run the algorithm again on the same files, with the report in another file, and compare the two reports line by line:

```python
second_file = output_folder / "run_report_2.txt"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(second_file)})
```

```python
first = report_file.read_text(encoding="utf-8").splitlines()
```

```python
second = second_file.read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(first, second) if line != other]
```

```
['run']
```

`splitlines()` cuts a text into a list of lines. `zip(first, second)` goes through two lists in pairs: first line with first, second with second. We pick the pairs where the lines differ and print the label of the line, what comes before the colon. Only the line `run` differs: the time of the run. The versions, files, sums, settings and result are the same. That is what "the run was repeated without changes" means.

The algorithm module has changed, so we record it in the history. In the VS Code terminal, in the tool folder, first `git status` and `git diff`, then the commands we already know:

```
git add linereach_algorithm.py
git commit -m "Run report: versions, note on area and data dates, input files with SHA-256, settings and result"
git push
```

## Did you know

An algorithm with a form can be run not only on its own. With **Processing → Model Designer**, the algorithms of the Processing Toolbox panel are assembled into a model: a chain of steps that runs as a single algorithm and can be repeated with other input data [2]. Not every algorithm can go into one: its inputs and outputs must be known in advance [2]. Ours are known, the six fields of the form, so "Distance to power lines" can become one step of such a chain, for example after selecting the buildings of one municipality.

## Programmer's secrets

**What code cannot know, ask the person and record it as it is.** The algorithm cannot find out the release date of the data, but the person's note in the report is better than nothing. And the checksum next to it ties the note to the files unambiguously.

**The report gets the file name, not the path.** The full path is different for everyone and gives away the name of the computer's user. The name and the checksum are enough to identify a file.

**The sum covers the whole file.** A GeoPackage file with several layers has one sum: change one layer, and the sum of every layer in the file changes. For a report that is honest: the file is no longer the same.

**Time with a time zone.** `astimezone()` adds the time zone to the time, `+01:00`. Without the zone, "17:07" in Madrid and "17:07" in London are different moments.

## New terms

| Term | What it means |
|---|---|
| run report | a text file that the algorithm writes on every run: versions, the note, the coordinate system, the input files with checksums, the settings, the result; result 6 of the tool |
| checksum, SHA-256 | a short string calculated from all the bytes of a file; with SHA-256 it has 64 characters; one changed byte gives a different sum |
| bytes, `b"…"` | the raw contents of a file or a text, as they lie on disk; the letter `b` before the quotes |
| text field, `QgsProcessingParameterString` | a form field for a string that the person types |
| output file field, `QgsProcessingParameterFileDestination` | a form field: where the algorithm will write a file |
| tool version, `TOOL_VERSION` | the version number of LineReach by the PEP 440 rules; `0.2.dev0` means work towards version 0.2 |

## If something goes wrong

**`AttributeError: module 'linereach_algorithm' has no attribute 'TOOL_VERSION'`**: Python took the module loaded earlier, before the changes, or the file is not saved. We save the file, close QGIS, open the project again and repeat `sys.path.append`, `import` and the registration of the group through `provider`.

**`QgsProcessingException: Unable to execute algorithm` and `Incorrect parameter value for REPORT`**: `processing.run` has no key `REPORT`. The report field is required: we give it a path to a file.

**`FileNotFoundError: [Errno 2] No such file or directory: …/run_report.txt`**: the folder the report should go into does not exist. The algorithm does not create folders: we give a path into an existing folder, for example `output`.

**`NameError: name 'hashlib' is not defined`**: `import hashlib` was not run in the console.

**The report says `area and data dates: not given`**: the note was not typed. The calculation does not change because of this, but the report loses the territory and the dates of the data: we run it again with the note.

**`QgsProcessingException: Error creating algorithm from createInstance()`**: the group was handed to the registry without a variable, `registry.addProvider(linereach_algorithm.LineReachProvider())`, and Python threw it away. We close QGIS, open the project again and register the group through the variable `provider`.

## Your data

**Our own dates.** In the note we write the territory and the dates of the data: the release date of the cadastre, the release date of the line map, the date of the OpenStreetMap extract and, if there are any, of the network operator's data. Six months later only this line will say what time the picture was from.

**A network operator's data.** We give their layer in the **Power line layers** field. The report gets one more `lines` line, with the name of that layer, its file and its sum. If the layer is not saved in a file, the line says `not saved in a file`: we save the layer to a GeoPackage, so that the report has a fingerprint.

**Two municipalities side by side.** We run the algorithm on another municipality and lay the two reports side by side. The lines `tool`, `CRS of the run` and `settings` must match: that is what "without changes" means.

## Three questions to think about

1. Why does the report need a checksum, if it already has the file name?

:::{dropdown} Answer
The name says nothing about the contents: a file with the same name can lie in another folder or have been changed. The sum changes if even one byte has changed, so equal sums mean equal files.
:::

2. Why do the layers `lines_btn` and `lines_osm` have the same sum in the report?

:::{dropdown} Answer
Both layers lie in one file, `lines.gpkg`, and the sum is calculated over the whole file.
:::

3. Why does the person, not the algorithm, write the release date of the cadastre?

:::{dropdown} Answer
This date is not recorded inside the buildings file, and the algorithm cannot find it out. The person knows it from the data source; the algorithm carries the note into the report as it is, and the checksum ties it to the file.
:::

## Three exercises

1. Calculate the checksum of the bands file in the console with the algorithm module function, and compare it with the `settings` line of the report.

:::{dropdown} Answer
```python
linereach_algorithm.sha256_of(linereach_algorithm.BANDS_FILE)
```

```
'dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97'
```

The same sum as in the `settings` line. Yours may differ from ours: what matters is that the answer matches the `settings` line of your report.
:::

2. For how many buildings was the nearest line found in the OpenStreetMap lines layer? Use the output layer of the last run.

:::{dropdown} Answer
```python
output = result["OUTPUT"]
```

```python
sum(1 for f in output.getFeatures() if f["line_source"] == "lines_osm")
```

```
1939
```

For 1939 buildings out of 4183. These are exploratory numbers for Lena.
:::

3. Which band does a building exactly 100 m away fall into? First by the rule, then with the core function and the bands file from the algorithm module.

:::{dropdown} Answer
The lower limit belongs to the band, the upper one does not. The fourth band is from 50 to 100 m, without 100; the fifth starts at 100 m.

```python
import linereach_core as core
```

```python
core.band_for_distance(100.0, core.read_bands(linereach_algorithm.BANDS_FILE))
```

```
5
```
:::

## Notes and sources

1. LineReach, specification `docs/SPEC.md`, version 0.8: section 5 (result 6, the run report); version plan `docs/ROADMAP.md`, version 0.2 (+ result 6). <https://github.com/ElviraGD-lab/linereach>
2. QGIS User Guide: Writing new Processing algorithms as Python scripts <https://docs.qgis.org/4.4/en/docs/user_manual/processing/scripts.html> ; The graphical modeler (Model Designer, which algorithms can go into a model) <https://docs.qgis.org/4.4/en/docs/user_manual/processing/modeler.html> (accessed 25.12.2026).
3. QGIS Python API 4.4: `QgsProcessingParameterString` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterString.html> ; `QgsProcessingParameterFileDestination` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterFileDestination.html> ; `QgsProcessingAlgorithm` (`parameterAsString`, `parameterAsFileOutput`, `parameterAsVectorLayer`, `id`) <https://qgis.org/pyqgis/4.4/core/QgsProcessingAlgorithm.html> ; `QgsMapLayer.source` <https://qgis.org/pyqgis/4.4/core/QgsMapLayer.html> ; `Qgis.version` <https://qgis.org/pyqgis/4.4/core/Qgis.html>
4. Python 3.12: `hashlib` <https://docs.python.org/3.12/library/hashlib.html> ; `pathlib.Path.write_text` <https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.write_text> ; `datetime.astimezone`, `isoformat` <https://docs.python.org/3.12/library/datetime.html> ; `platform.python_version` <https://docs.python.org/3.12/library/platform.html#platform.python_version>
5. PEP 440 — Version Identification and Dependency Specification: developmental releases (`X.Y.devN`, which come before version `X.Y`). <https://peps.python.org/pep-0440/>
6. LineReach study, registration on OSF (the record is dated 7 December 2026): sections 12.1–12.2 (development on Lena, run without changes on Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. The answers were obtained by us on 25.12.2026 in QGIS 4.4.0 (macOS) on the project layers (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026).
8. Microsoft, PowerShell: `Get-FileHash` (default algorithm SHA256; the parameter `-Path` takes several files; the sum is printed in capital letters). <https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash>
9. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: the provider is kept in a variable (`self.provider = Provider()`) and passed to `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html> (accessed 25.12.2026).
10. OGC GeoPackage Encoding Standard, version 1.4: table `gpkg_contents`, column `last_change`, the time of the last change to the content. <https://www.geopackage.org/spec/> (accessed 27.12.2026).
11. GNU Coreutils, manual: sha2 utilities (`sha256sum`). <https://www.gnu.org/software/coreutils/manual/html_node/sha2-utilities.html> (accessed 27.12.2026).
