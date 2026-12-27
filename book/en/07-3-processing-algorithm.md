---
title: "A Processing algorithm: the calculation with one button"
---

## Where we left off

The tool has two modules in the tool folder `linereach`. The core holds the rules without a map: distance bands, voltage class, the suppression of small cells, the time on a stretch of road; the core has ten tests. The QGIS layer module holds the functions that need a map: finding a feature by its code, `find_by_code`, and the nearest line, `nearest_line`.

But the calculation still has to be done with scripts: open the distance script in the console editor, press **Run Script**, then run the table script in the same way. The layer names and the coordinate system are written inside the scripts. Someone who does not write code, an engineer at a network operator or a 112 dispatcher, cannot work like that.

Today the calculation of distances and bands becomes a **Processing algorithm**: a window with fields where the layers and the coordinate system are chosen, a **Run** button, a progress bar and a cancel button. Just like any algorithm in the Processing Toolbox panel.

Files of the lesson. There is one new name:

| File | What we call it | What it is |
|---|---|---|
| `linereach/linereach_core.py` | **core** | module: rules and calculations without a map |
| `linereach/linereach_qgis.py` | **QGIS layer module** | module: functions with QGIS layers and geometry |
| `linereach/config/distance_bands.csv` | **bands file** | settings file: the limits of the distance bands |
| `linereach/linereach_algorithm.py` | **algorithm module** | new: the Processing algorithm and the LineReach group in the Processing Toolbox panel; that is what we will call it for the rest of the book |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. Version 0.1 is ready and is calculated with scripts. Version 0.2 turns the scripts into a tool: the same calculation as one Processing algorithm, with settings in files and a run report, in QGIS 3.44 and 4.x [1].

Today the first result of the tool, the buildings with the distance to the nearest line and the band, gets its own algorithm. In the specification this is result 1, for now without travel time [1]. The algorithm calculates nothing itself: it takes the functions of the core and of the QGIS layer module. Its job is to ask a person for the input data, run the calculation over all the buildings, show the progress and hand over the layer.

One thing in the specification became especially important after the check on the orthophoto: the open line maps are incomplete, and the user must be able to supply their own line data, for example from a network operator [1]. So the lines layers in our algorithm are not two layers named in advance, but any list of lines layers, however many there are.

For the LineReach study the algorithm matters too: a calculation with its parameters in a window can be repeated on another municipality without changing anything in the code. That is the condition of the registration: the tool is developed on Lena and then run without changes on Cabrales [6].

## Preparation

We start with a clean QGIS: Python remembers modules loaded earlier.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS | close QGIS completely: **QGIS → Quit QGIS** on macOS, **Project → Exit QGIS** on Windows and Linux | the QGIS window has closed |
| 2 | Finder (File Explorer on Windows) | open the workspace `linereach_lena` and double-click `linereach_lena.qgz` | the QGIS project has opened with the project layers |
| 3 | QGIS | **Plugins → Python Console** | the Python console has opened at the bottom |
| 4 | VS Code | **File → Open Folder…** → the tool folder `linereach` → **Open** | the list of files of the tool folder on the left |

The answers in this lesson are ours [7].

## What we want to know

How to turn the calculation into a Processing algorithm: what QGIS requires of an algorithm, how the algorithm asks for its input data, how it shows its progress and how it stops when a button is pressed.

The picture of the lesson:

```
linereach_algorithm.py
  class DistanceToLines(QgsProcessingAlgorithm)
     name, displayName, createInstance      who the algorithm is
     initAlgorithm      the form:  BUILDINGS, LINES, CRS  ->  OUTPUT
     processAlgorithm   the work:  for every building
                                      nearest_line (QGIS layer module)
                                      band_for_distance (core)
                                      feedback: progress, cancel, log
  class LineReachProvider(QgsProcessingProvider)
     the group "LineReach" in the Processing Toolbox
        |
        |  console: registry.addProvider(...)
        v
Processing Toolbox -> LineReach -> Distance to power lines -> Run
        |
        v
layer: every building with distance_m, line_source, band
```

The diagram reads from top to bottom. The algorithm module holds two classes. The first, `DistanceToLines`, is the algorithm itself. It has three parts:
- who it is: its name and title;
- the form: what to ask the person for (the buildings, the lines layers, the coordinate system) and what to hand back;
- the work: for each building, find the nearest line with the QGIS layer module function and the band with the core function, report along the way how much has been done, check whether cancel has been pressed, and at the end write the result to the log.

The second class, `LineReachProvider`, is the LineReach group in the Processing Toolbox panel. With one command in the console we register the group in QGIS, and the algorithm appears in the panel. At the bottom is the result: a layer in which each building has a distance, a line source and a band.

Step by step:

1. **What a Processing algorithm is.** The class, its parts and what QGIS requires.
2. **An algorithm is not written from scratch: the QGIS template.** Where the skeleton, the form fields and the calculation come from.
3. **The form: parameters.** How the algorithm asks for its input data.
4. **The work: calculation and feedback.** The loop over the buildings, progress, cancelling, the log.
5. **The group in the panel, and running it.** We register it and run it from the console and from the window.

The new skill of the lesson is turning a calculation into a Processing algorithm. The code of the lesson belongs to the QGIS layer.

The check of the lesson: for all 4183 buildings the algorithm gives the same distances and the same bands as the scripts.

## Data for this lesson

There are no new data. We work with the layers of the QGIS project in EPSG:25830:

| Layer | Source | Attribution |
|---|---|---|
| `residential_buildings` | cadastre, release of 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` | BTN, release of 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` | OpenStreetMap, data up to 13.12.2026 | © OpenStreetMap contributors |
| `buildings_distance`, `buildings_bands` | the layers that the distance script and the table script calculated from the same data | needed for the second check |

## Building block 1. What a Processing algorithm is

Every tool in the Processing Toolbox panel, Buffer, Clip, Join attributes by location, is a **Processing algorithm**: an object that can do three things. Say who it is. Describe what input data it needs and what it will hand back. Do the work. From these descriptions QGIS itself draws a window with fields, a **Run** button, a progress bar and a cancel button. The same algorithm can be run from the console with the command `processing.run` and put into a model, a chain of algorithms assembled in the window **Processing → Model Designer** [10].

Our own algorithm is written as a **class**. A class is a description of a kind of object: what functions such objects have. Functions inside a class are called methods [5]. The core already holds one class, `DistanceBand`: the description of a band, with the method `contains`. A Processing algorithm is a class too, but not from scratch: we build it on the ready-made QGIS class `QgsProcessingAlgorithm` (Qgs + Processing + Algorithm). It is written like this:

```python
class DistanceToLines(QgsProcessingAlgorithm):
```

The word in brackets is the class ours is built on. Everything any QGIS algorithm can do (show itself in a window, take parameters, report progress) our class gets from it ready-made. What is left for us is to write the methods that are different for each algorithm. Five are required [2]:

| Method | What it returns | Ours |
|---|---|---|
| `name` | a short name for code, with no spaces | `"distances"` |
| `displayName` | the title in the panel and in the window | `"Distance to power lines"` |
| `createInstance` | a new copy of the algorithm | `DistanceToLines()` |
| `initAlgorithm` | the form: the algorithm parameters | buildings, lines layers, coordinate system, output layer |
| `processAlgorithm` | the work: the calculation itself | the distance and band of each building |

Why `createInstance`? QGIS runs each calculation on its own copy of the algorithm: two windows of the same algorithm can be open, and they do not get in each other's way. It asks this method for the copy.

The first parameter of each method is `self`, the algorithm object itself. Through it the algorithm calls its own methods: `self.addParameter(...)`, `self.parameterAsSource(...)`.

**In short:** a Processing algorithm is a class based on `QgsProcessingAlgorithm` with five required methods: name, title, copy, form, work.

## Building block 2. An algorithm is not written from scratch: the QGIS template

The algorithm module is long, and it has many new names. An honest question: could such a file be written knowing only what we have seen so far? Entirely from our heads, no. And there is no need: the file is made of three parts, and each has its own source:

| Part of the file | Where it comes from |
|---|---|
| the skeleton: five methods, take the source, create the sink, the loop with cancel and progress, `return` | the template that QGIS itself provides; the same in any algorithm |
| the form fields: which parameter class for which field | the reference of the `QgsProcessingParameter…` classes, and the parameters of ready-made QGIS algorithms |
| the calculation itself inside the loop | our modules: `nearest_line`, `band_for_distance`, `count_by_band` |

We take these sources one at a time. Later, when we write the file, every line of it will turn out to be familiar.

**We are already standing on the other side of the form.** Every time we wrote `processing.run("native:buffer", {...})` in the console, we ran someone else's Processing algorithm and filled in its form with a dictionary. The keys of the dictionary, `"INPUT"`, `"DISTANCE"`, `"OUTPUT"`, are the names of its parameters. All the QGIS algorithms are recorded in the **Processing registry**, `QgsApplication.processingRegistry()`. We ask the registry about the buffer algorithm:

```python
registry = QgsApplication.processingRegistry()
```

```python
buffer = registry.algorithmById("native:buffer")
```

```python
buffer.displayName(), buffer.provider().name()
```

```
('Buffer', 'QGIS (native c++)')
```

```python
[p.name() for p in buffer.parameterDefinitions()]
```

```
['INPUT', 'DISTANCE', 'SEGMENTS', 'END_CAP_STYLE', 'JOIN_STYLE', 'MITER_LIMIT', 'DISSOLVE', 'SEPARATE_DISJOINT', 'OUTPUT']
```

There it is, the form of the buffer: nine parameters, among them the ones we filled in the dictionary. The buffer lives in the group "QGIS (native c++)": the QGIS algorithms written in the C++ language. Our algorithm will be built in exactly the same way: a name, a group, parameters. There is only one difference: we write it.

**The QGIS template.** QGIS has a ready-made sample algorithm, a template that is convenient to start our own from. We open it [8]:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | the Processing Toolbox panel has opened |
| 2 | the Processing Toolbox panel, the row of icons at the top | the Python icon (second from the left) → **Create New Script from Template…** | the script editor window has opened with the ready-made text of the algorithm `ExampleProcessingAlgorithm` |
| 3 | the editor window | read the text, save nothing | — |
| 4 | the editor window | close the window; if QGIS asks **Save Script?**, press the button that refuses: on macOS **Don't Save**, on Windows and Linux **Discard** | the window has closed, nothing is saved |

There is no need to save the template: a saved script goes into the QGIS profile folder and appears in the panel as a separate algorithm.

The sample algorithm takes a layer and copies its features into a new layer. It calculates nothing useful, but it has the whole skeleton. We put side by side what is in the template and what will be in ours:

| What | In the QGIS template | In the algorithm module |
|---|---|---|
| name and title | `"myscript"`, `"My Script"` | `"distances"`, `"Distance to power lines"` |
| group (`group`, `groupId`), hover tip (`shortDescription`) | present | absent: the group in the panel is given by the second class of the module, `LineReachProvider`, described below |
| help `shortHelpString` | `"Example algorithm description"` | our text about the calculation |
| form `initAlgorithm` | `INPUT` (feature source) and `OUTPUT` (sink) | the same two, plus `LINES` (several layers) and `CRS` (coordinate system) |
| start of the work | `parameterAsSource`, `parameterAsSink` with the fields and coordinate system of the source | the same, but three new fields are added and the coordinate system comes from the form |
| loop | `enumerate`, the cancel check `isCanceled` and `break`, `addFeature` with `FastInsert`, `setProgress` | the same, with our calculation inside |
| end | `return {self.OUTPUT: dest_id}` | `return {"OUTPUT": dest_id}` |
| copy | `createInstance` | `createInstance` |

The skeleton matches almost line for line. So most of the file we do not invent: we take it from the template and change the names.

**Parameter classes from the reference and from examples.** Each form field has its own class `QgsProcessingParameter…`; each has its own page in the PyQGIS reference [3]. But it is simpler to look at a ready-made algorithm that has the same kind of field. We need a field where several layers are chosen. Such a field is in the algorithm Merge vector layers, which merges layers:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:mergevectorlayers").parameterDefinitions()][:1]
```

```
[('LAYERS', 'QgsProcessingParameterMultipleLayers')]
```

`type(p)` is the class of an object, and `.__name__` the name of that class. A field of several layers is `QgsProcessingParameterMultipleLayers`. We look up the coordinate system field in the algorithm Reproject layer, which reprojects a layer:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:reprojectlayer").parameterDefinitions()][:2]
```

```
[('INPUT', 'QgsProcessingParameterFeatureSource'), ('TARGET_CRS', 'QgsProcessingParameterCrs')]
```

Its input layer is the same feature source as in the template, and the coordinate system is `QgsProcessingParameterCrs`. This is how any field is found: we look in the panel for an algorithm whose window has a similar field, and ask the registry what class that field has.

**The calculation is ours.** Inside the loop there will be nothing new: the nearest line is the QGIS layer module function `nearest_line`, the band is the core function `band_for_distance`, the count by band is `count_by_band`. It is the same calculation as in the distance script and the table script.

Hence the universality. The skeleton and the way of finding a field suit any calculation: change the form fields and the inside of the loop, and we get another algorithm.

**In short:** a Processing algorithm = the skeleton from the QGIS template + form fields from the reference or after the example of ready-made algorithms + our calculation from the modules.

## Building block 3. The form: parameters

We create the algorithm module in VS Code:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | VS Code, the list of files on the left | right-click on the empty space below the files → **New File…** | a box for the file name has appeared |
| 2 | the name box | type `linereach_algorithm.py` and press **Enter** | the file has opened, empty, on the right; in the list it stands next to `linereach_core.py` and `linereach_qgis.py` |
| 3 | the file `linereach_algorithm.py` | type the whole text below | the text is in the file |
| 4 | VS Code | **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux | the dot by the file name on the tab has disappeared: the file is saved |

This is the **algorithm module**; that is what we will call it for the rest of the book.

```python
"""LineReach algorithm for QGIS Processing: distance from every residential building to the nearest power line.

A module: it defines the algorithm and its provider, and prints nothing.
The calculation uses the core (linereach_core.py) and the QGIS layer module (linereach_qgis.py) next to this file.
"""

from pathlib import Path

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
    QgsProcessingParameterMultipleLayers,
    QgsProcessingProvider,
    QgsSpatialIndex,
)
from qgis.PyQt.QtCore import QMetaType

import linereach_core as core
import linereach_qgis

BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"


class DistanceToLines(QgsProcessingAlgorithm):
    """For every residential building: the distance to the nearest line of any given layer, its layer and the band."""

    def name(self):
        return "distances"

    def displayName(self):
        return "Distance to power lines"

    def shortHelpString(self):
        return ("For every residential building, the distance in metres from its wall to the nearest line "
                "of any of the given line layers, the name of that layer and the distance band "
                "from config/distance_bands.csv. The distance is measured in the projected CRS of the run.")

    def createInstance(self):
        return DistanceToLines()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "BUILDINGS", "Residential buildings", [Qgis.ProcessingSourceType.VectorPolygon]))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterCrs(
            "CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Buildings with distance and band"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        buildings = self.parameterAsSource(parameters, "BUILDINGS", context)
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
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
        feedback.pushInfo(f"{len(building_bands)} buildings of {total}; buildings by band: {dict(sorted(counts.items()))}")
        return {"OUTPUT": dest_id}


class LineReachProvider(QgsProcessingProvider):
    """The LineReach group in the Processing Toolbox."""

    def id(self):
        return "linereach"

    def name(self):
        return "LineReach"

    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

The file is long, but it is built on the same picture as in the diagram. We go from top to bottom, part by part.

**The start of the file.** The module description and the `import` lines. The module loads the QGIS classes itself: it does not belong to the console. `QMetaType` from `qgis.PyQt.QtCore` gives the names of field types: decimal number, text, whole number. `import linereach_core as core` and `import linereach_qgis` are our two modules; they are in the same folder, and Python will find them when the tool folder is in the list `sys.path`.

**`BANDS_FILE`.** The path to the bands file. `Path(__file__).resolve().parent` is the folder where the algorithm module itself lies, that is, the tool folder; then `config/distance_bands.csv`. The path is built from the module, not from the QGIS project, so the algorithm finds the bands file whatever project is open.

**Who it is.** `name`, `displayName`, `createInstance`, as in the table of building block 1. `shortHelpString` is an optional method: the help text that QGIS shows on the right of the algorithm window.

**The form: `initAlgorithm`.** Here the algorithm lists its parameters. Each parameter is an object of one of the `QgsProcessingParameter…` classes, and they all start the same way: first the **name** for code, in capital letters, then the **label** for the window. After that, each has its own:

| Parameter | Class | What field it is in the window | In addition |
|---|---|---|---|
| `BUILDINGS` | `QgsProcessingParameterFeatureSource` (feature source) | a list of the project's layers | `[Qgis.ProcessingSourceType.VectorPolygon]`: only polygon layers in the list |
| `LINES` | `QgsProcessingParameterMultipleLayers` (several layers) | a button for choosing several layers | `Qgis.ProcessingSourceType.VectorLine`: only line layers |
| `CRS` | `QgsProcessingParameterCrs` (coordinate system) | a coordinate system selector | `"EPSG:25830"`: the value that stands in the field at once |
| `OUTPUT` | `QgsProcessingParameterFeatureSink` (feature sink) | where to write the result: a temporary layer or a file | — |

`self.addParameter(...)` adds a parameter to the form. From these four lines QGIS itself draws a window with four fields: we write not a single line of code for the window.

The words "source" and "sink" are literal here: features flow from the source into the calculation, and flow out into the sink. The sink does not know in advance whether it is a temporary layer or a GeoPackage file: the person chooses that in the window, and the algorithm simply puts features into the sink.

**In short:** the form is a list of parameters; each has a name for code and a label for the window, and QGIS draws the window itself.

## Building block 4. The work: calculation and feedback

**`processAlgorithm(self, parameters, context, feedback)`** is the work. QGIS calls it when the person has pressed **Run**, and passes it three things:

| Method parameter | What it is |
|---|---|
| `parameters` | what the person chose in the window, by parameter name |
| `context` | the setting of the run: the project, the rules for transforming coordinates |
| `feedback` | the link to the person: the progress bar, the cancel button, the log |

The method is divided by the same comments as all our scripts.

**Taking the data.** `self.parameterAsSource(parameters, "BUILDINGS", context)` turns the person's choice into a feature source of buildings. `parameterAsLayerList` turns it into a list of lines layers, `parameterAsCrs` into a coordinate system. The bands are read by the core function `read_bands` from the bands file.

**Checking the input.** Two checks:
- there are no lines layers at all: there is nothing to calculate from;
- the coordinate system is in degrees (`crs.isGeographic()` gives `True`), for example EPSG:4326: a distance in degrees cannot be compared with bands in metres.

The stop is made with `raise QgsProcessingException(...)`, a special Processing error. QGIS itself shows its text wherever the algorithm was run: in the algorithm window, in a model or in the console [2].

**Calculating.** First the preparation:

- `QgsFeatureRequest().setDestinationCrs(crs, context.transformContext())`: a request for features that returns their geometries already transformed into the coordinate system of the run. If the buildings or the lines are in another system, the algorithm itself transforms them into the metric system; if they are in the same one, nothing changes [4];
- a spatial index for each lines layer, in the dictionary `indexes`: layer name → index. The flag `FlagStoreFeatureGeometries` tells the index to store the geometries of the lines: without them `nearest_line` cannot calculate the distance;
- the output fields `fields`: all the fields of the buildings layer (`QgsFields(buildings.fields())` is a copy of them) and three new ones, `QgsField(name, type)`: `distance_m`, a decimal number, `line_source`, text, `band`, a whole number;
- the sink: `self.parameterAsSink(...)` returns two values, the sink itself, `sink`, and its address, `dest_id`, which the algorithm returns at the end. We give the sink the fields, the geometry type of the buildings and the coordinate system.

Then the loop over the buildings. `enumerate(...)` gives, together with each building, its sequence number `i`, from zero: it is needed for the progress [5].

1. `if feedback.isCanceled(): break`: has the cancel button been pressed? If so, `break` leaves the loop. The check stands at the start of every pass, so cancelling takes effect between two buildings [2].
2. `min((nearest_line(...)[0], name) for name, index in indexes.items())`: for each lines layer, a pair (the distance to the nearest line of that layer, the layer name); `min` picks the pair with the smallest distance. We get the distance and the source. However many layers are given, two, one or five, that many pairs are compared.
3. `core.band_for_distance(distance, bands)`: the band by the core rule.
4. `QgsFeature(fields)`: a new feature with the output fields; we give it the geometry of the building and the values: all the existing fields of the building and the three new ones (`building.attributes() + [...]` is two lists one after the other).
5. `sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)`: we put the feature into the sink. `FastInsert` is fast writing, without extra checks on each feature.
6. `feedback.setProgress(100 * (i + 1) / total)`: what percentage is done; the progress bar moves by this number [2].

**Checking the result.** `feedback.pushInfo(...)` writes a line to the run log: how many buildings were calculated and how many are in each band [2]. `core.count_by_band` counts the buildings by band; `dict(sorted(...))` puts the bands in order. If the person pressed cancel, the first number in the line will be smaller than the second: it is clear at once that the calculation is incomplete.

`return {"OUTPUT": dest_id}`: what the algorithm hands back: the address of the output layer under the name of the parameter `OUTPUT`.

The distance and the band are calculated in the same way as in the distance script and the table script. There are three differences. The layer names and the coordinate system are no longer written in the code: the person chooses them. The field `line_source` holds not `BTN` or `OSM` but the name of the layer in which the nearest line was found: any layer can be given now, and its name is the only one it has. And the field `voltage_class`, which the distance script wrote, is not in the result of the algorithm. Each lines layer records the voltage in its own way: BTN as a class code, OpenStreetMap as a tag, and in a network operator's data the field may have any name or not exist at all. To write the class the algorithm would have to know the voltage field of every layer, and it has no such parameter. The voltage class of the nearest line still comes from the distance script.

**`LineReachProvider`** is the LineReach group in the Processing Toolbox panel. It is a class based on `QgsProcessingProvider` (Qgs + Processing + Provider, a supplier of algorithms) [3]. It has three methods: `id`, the short name of the group for code; `name`, the title in the panel; `loadAlgorithms`, which algorithms are in the group: `self.addAlgorithm(DistanceToLines())`. The full address of the algorithm for code is made of the group name and the algorithm name: `linereach:distances`.

**In short:** the work is our calculation, in which the layer names came from the form, and `feedback` moves the bar along the way, checks for cancelling and writes the result to the log.

## Building block 5. The group in the panel, and running it

The algorithm module lies in the tool folder. We add the folder to the list `sys.path` and take the module:

```python
project = QgsProject.instance()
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
Path(linereach_algorithm.__file__).parent == tool_folder
```

```
True
```

```python
linereach_algorithm.BANDS_FILE.exists()
```

```
True
```

The module was taken from the tool folder, and it can see the bands file.

**Registering the group.** All the QGIS algorithms are recorded in the Processing registry, the same `registry` we asked about the form of the buffer. We add our group to it:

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

`True`: the group is registered. We ask the registry about the algorithm by its full address:

```python
algorithm = registry.algorithmById("linereach:distances")
```

```python
algorithm.displayName(), algorithm.provider().name()
```

```
('Distance to power lines', 'LineReach')
```

```python
[(p.name(), p.description()) for p in algorithm.parameterDefinitions()]
```

```
[('BUILDINGS', 'Residential buildings'), ('LINES', 'Power line layers'), ('CRS', 'Projected CRS of the run'), ('OUTPUT', 'Buildings with distance and band')]
```

The algorithm is in the registry, in the LineReach group, with the four parameters of our form: a name for code and a label for the window.

If we register the group a second time, the registry refuses:

```python
registry.addProvider(linereach_algorithm.LineReachProvider())
```

```
False
```

A group named `linereach` already exists. The registration lasts until QGIS is closed: after a restart these commands are repeated. The group will become permanent when the tool becomes a plugin.

**Running it from the console.** `processing.run` takes the address of the algorithm and a dictionary of parameters, the same as in the form:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

`"memory:"` for `OUTPUT` means a temporary layer in memory. The calculation takes a few seconds. We look at what came back:

```python
output = result["OUTPUT"]
```

```python
output.featureCount(), output.crs().authid(), output.fields().names()[-3:]
```

```
(4183, 'EPSG:25830', ['distance_m', 'line_source', 'band'])
```

```python
sorted({f["line_source"] for f in output.getFeatures()})
```

```
['lines_btn', 'lines_osm']
```

All 4183 residential buildings, in EPSG:25830, with three new fields at the end (`[-3:]` is the last three names of the list). The line source is the name of the layer in which the nearest line was found: for some buildings it is BTN, for others OpenStreetMap. `{...}` with a single value inside is a set: each value appears in it once.

**How the algorithm stops on bad input.** We give it a coordinate system in degrees:

```python
processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:4326", "OUTPUT": "memory:"})
```

```
_core.QgsProcessingException: EPSG:4326 is in degrees: give a projected CRS in metres
```

The last line of the long message is our text. Above it QGIS shows which of its own files the run went through; there is no need to read them.

And without lines layers:

```python
processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": [], "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

```
_core.QgsProcessingException: no power line layer given
```

**Running it from the window.** Now the way an engineer who does not write code will work:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | the Processing Toolbox panel has opened |
| 2 | Processing Toolbox | find **LineReach** in the list of groups and open it with the arrow on the left | under it is the algorithm **Distance to power lines** |
| 3 | Processing Toolbox | double-click **Distance to power lines** | the algorithm window has opened: four fields on the left, the help text from `shortHelpString` on the right |
| 4 | the field **Residential buildings** | choose `residential_buildings` | the layer is chosen |
| 5 | the field **Power line layers** | the **…** button to the right of the field → tick `lines_btn` and `lines_osm` → **OK** | the field says `2 input(s) selected` |
| 6 | the field **Projected CRS of the run** | leave `EPSG:25830` | — |
| 7 | the field **Buildings with distance and band** | leave `[Create temporary layer]`, a temporary layer | — |
| 8 | the algorithm window | **Run** | the window switches to the **Log** tab, the progress bar goes up to 100%; the log has the line `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`; a new layer has appeared in the project |

```{figure} ../images/ch07-03-algorithm-dialog.png
:alt: The Distance to Power Lines algorithm window before running, the Parameters tab: the Residential buildings field has `residential_buildings [EPSG:25830]` chosen, the Power line layers field says `2 input(s) selected`, the coordinate system is `EPSG:25830 - ETRS89 / UTM zone 30N`, the output is `[Create temporary layer]`; the help text is on the right
:width: 80%

The Distance to Power Lines algorithm window before running, the Parameters tab: the Residential buildings field has `residential_buildings [EPSG:25830]` chosen, the Power line layers field says `2 input(s) selected`, the coordinate system is `EPSG:25830 - ETRS89 / UTM zone 30N`, the output is `[Create temporary layer]`; the help text is on the right.
```

```{figure} ../images/ch07-03-algorithm-log.png
:alt: The same window after the run, the Log tab: the versions of QGIS and its libraries, the start time, the run parameters with the paths to the layer files, the line `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, the execution time and the name of the temporary result layer
:width: 80%

The same window after the run, the Log tab: the versions of QGIS and its libraries, the start time, the run parameters with the paths to the layer files, the line `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, the execution time and the name of the temporary result layer.
```

The log line is the very one that `feedback.pushInfo` writes. QGIS also adds its own lines to the log: the run parameters, the execution time, the result. The **Cancel** button above the **Run** button works while the calculation is going on; on Lena the calculation takes a few seconds, so pressing it in time is not easy, but if we manage it, the first number in the log line will be smaller than 4183.

## Checking the result a second way

The distance script and the table script have already calculated the same thing and written it to the layers `buildings_distance` and `buildings_bands`. We compare the result of the algorithm with them, building by building. To find a building by its cadastral reference, we build a dictionary: reference → output feature.

```python
by_id = {f["localId"]: f for f in output.getFeatures()}
```

```python
distance_layer = project.mapLayersByName("buildings_distance")[0]
```

```python
bands_layer = project.mapLayersByName("buildings_bands")[0]
```

```python
max(abs(by_id[f["localId"]]["distance_m"] - f["distance_m"]) for f in distance_layer.getFeatures())
```

```
0.004999104114972397
```

```python
sum(1 for f in bands_layer.getFeatures() if by_id[f["localId"]]["band"] != f["band"])
```

```
0
```

The distances differ by no more than half a centimetre: the script's field stores the distance to the centimetre, and rounding to the centimetre shifts a number by at most 0.005 m. The bands do not differ for a single building. The algorithm calculates the same as the scripts, and the numbers in the log, 53, 175, 395, 950 and 2610 buildings by band, are the same as those the table of bands gave. These are exploratory numbers for Lena.

We add the algorithm module to the tool description. In `README.md`, in the table of files, after the row `linereach_qgis.py`, we add:

```
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
```

We save and record what we have done in the history: the git working cycle in the VS Code terminal (**View → Terminal**). First `git status` and `git diff`, then:

```
git add linereach_algorithm.py README.md
git commit -m "Processing algorithm Distance to power lines and the LineReach group"
git push
```

## Did you know

An algorithm run from the Processing Toolbox panel is by default executed by QGIS in a separate thread, in the background, so that the program window does not freeze while the calculation runs [2]. That is why we can move the map during the calculation, and the cancel button can be pressed. Other Processing algorithms use the same mechanism: our algorithm got it together with the class `QgsProcessingAlgorithm`, without writing a single line for it.

## Programmer's secrets

**Nothing that depends on the place goes into the code.** Layer names, the coordinate system, the municipality are parameters, not strings in the code. Code with `lines_btn` written in it works only in our project; code with a parameter works in any.

**Cancelling at the start of every pass.** The check `feedback.isCanceled()` at the start of the loop costs almost nothing, and the person does not have to wait for the end of a calculation they no longer need.

**A Processing error instead of an ordinary one.** QGIS shows a `QgsProcessingException` to the person as a clear message in the algorithm window; an ordinary Python error looks like the program breaking.

**The result into the log.** One `pushInfo` line with numbers at the end of the calculation is the first check the person sees without opening the layer.

## New terms

| Term | What it means |
|---|---|
| Processing algorithm, `QgsProcessingAlgorithm` | a class: who it is, the form (parameters) and the work (calculation); QGIS draws the window itself |
| algorithm parameter, `QgsProcessingParameter…` | one field of the form: a name for code, a label for the window; source, several layers, coordinate system, sink |
| feature sink | where the algorithm puts the output features: a temporary layer or a file, as the person chooses |
| `feedback` | the algorithm's link to the person: progress `setProgress`, cancelling `isCanceled`, the log `pushInfo` |
| `QgsProcessingException` | the error with which an algorithm stops with a clear message |
| algorithm group, `QgsProcessingProvider` | a supplier of algorithms: the LineReach group in the Processing Toolbox panel |
| algorithm module, `linereach_algorithm.py` | the file in the tool folder with the algorithm and the LineReach group |
| Processing registry | `QgsApplication.processingRegistry()`: the list of all the QGIS groups and algorithms |
| algorithm template | the QGIS sample algorithm (**Create New Script from Template…**): a skeleton of five methods, a source, a sink and a loop |

## If something goes wrong

**`ModuleNotFoundError: No module named 'linereach_algorithm'`**: the tool folder was not added to `sys.path`, or the file has another name.

**`registry.addProvider(...)` answers `False`**: the group `linereach` is already registered in this QGIS session. If the algorithm module has been changed, we close QGIS, open the project again and repeat `sys.path.append`, `import` and the registration of the group through `provider`.

**`QgsProcessingException: EPSG:4326 is in degrees: give a projected CRS in metres`**: a coordinate system in degrees is chosen in the coordinate system field. We choose a metric one: for Asturias, EPSG:25830.

**`QgsProcessingException: no power line layer given`**: nothing is chosen in the lines layers field.

**The LineReach group is not in the Processing Toolbox panel**: the group has not been registered in this session: the registration lasts until QGIS is closed.

**`QgsProcessingException: Error creating algorithm from createInstance()`**: the group was handed to the registry without a variable, `registry.addProvider(linereach_algorithm.LineReachProvider())`, and Python threw it away. We close QGIS, open the project again and register the group through the variable `provider`.

## Your data

**A network operator's data.** If you have a lines layer from a network operator, add it to the **Power line layers** field together with the open maps or instead of them. The field `line_source` will show for which buildings the nearest line was found only in those data.

**Your own coordinate system.** Outside Asturias, choose in the **Projected CRS of the run** field the metric system in which your region publishes its official data: the algorithm itself transforms the buildings and lines into it.

**Your own bands.** The algorithm reads the bands file from the tool folder. Change the limits in `config/distance_bands.csv` and run the algorithm again: not a line of code needs changing.

## Three questions to think about

1. Why does an algorithm need `createInstance` if the class already exists?

:::{dropdown} Answer
QGIS runs each calculation on a separate copy of the algorithm, so that two windows of the same algorithm do not get in each other's way. It gets the copy from `createInstance`.
:::

2. Why are the lines layers in the form a list, and not two fields "BTN" and "OpenStreetMap"?

:::{dropdown} Answer
The open maps are incomplete, and the user may supply their own line data, for example from a network operator. A list takes any number of layers; the algorithm looks for the nearest line in all of them and records in which layer it was found.
:::

3. Why does the check `feedback.isCanceled()` stand inside the loop, and not once before it?

:::{dropdown} Answer
The person presses cancel during the calculation. A check before the loop would see the button not yet pressed; a check at the start of every pass stops the calculation between two buildings.
:::

## Three exercises

1. Run the algorithm from the console with only the BTN lines layer. How many buildings will be in the first band, closer than 10 m?

:::{dropdown} Answer
```python
result_btn = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": [lines[0]], "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

```python
sum(1 for f in result_btn["OUTPUT"].getFeatures() if f["band"] == 1)
```

```
31
```

31 buildings instead of 53: without OpenStreetMap, 22 buildings lose a nearest line closer than 10 m. The result changes with the lines layers that are given: that is why a network operator's data matter so much. These are exploratory numbers for Lena.
:::

2. Which band does a building exactly 25 m away fall into? First by the rule, then with the core function and the bands file from the algorithm module.

:::{dropdown} Answer
The lower limit belongs to the band, the upper one does not: 25 m is the start of the third band.

```python
import linereach_core as core
```

```python
core.band_for_distance(25.0, core.read_bands(linereach_algorithm.BANDS_FILE))
```

```
3
```
:::

3. How many lines are in the BTN lines layer and in the OpenStreetMap lines layer?

:::{dropdown} Answer
```python
lines[0].featureCount(), lines[1].featureCount()
```

```
(57, 132)
```
:::

## Notes and sources

1. LineReach, specification `docs/SPEC.md`, version 0.8: section 3 (input data: lines layers, including a network operator's data), section 5 (result 1), section 8 (two layers of code); version plan `docs/ROADMAP.md`, version 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS User Guide, Writing new Processing algorithms as Python scripts: required methods, `feedback` (cancelling, progress, log), `QgsProcessingException`, execution in a separate thread. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/scripts.html> (accessed 24.12.2026).
3. QGIS Python API 4.4: `QgsProcessingAlgorithm` <https://qgis.org/pyqgis/4.4/core/QgsProcessingAlgorithm.html> ; `QgsProcessingProvider` <https://qgis.org/pyqgis/4.4/core/QgsProcessingProvider.html> ; `QgsProcessingParameterFeatureSink` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterFeatureSink.html> ; `QgsProcessingParameterMultipleLayers` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterMultipleLayers.html> ; `QgsProcessingParameterCrs` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterCrs.html>
4. QGIS Python API 4.4: `QgsFeatureRequest.setDestinationCrs` <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html>
5. Python 3.12: classes <https://docs.python.org/3.12/tutorial/classes.html> ; `enumerate` <https://docs.python.org/3.12/library/functions.html#enumerate>
6. LineReach study, registration on OSF (the record is dated 7 December 2026): sections 12.1–12.2 (development on Lena, run without changes on Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. The answers were obtained by us on 24.12.2026 in QGIS 4.4.0 (macOS) on the project layers (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026).
8. QGIS 4.4.0: the algorithm template `python/plugins/processing/script/ScriptTemplate.py` and the menu item Create New Script from Template… (`AddScriptFromTemplateAction.py`) in the installed program; the same code in the QGIS repository <https://github.com/qgis/QGIS/tree/master/python/plugins/processing/script> (accessed 25.12.2026).
9. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: the provider is kept in a variable (`self.provider = Provider()`) and passed to `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html> (accessed 25.12.2026).
10. QGIS User Guide 4.4, The model designer: a model is a chain of algorithms that runs as a single algorithm; the window is opened from the menu Processing → Model Designer. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/modeler.html> (accessed 27.12.2026).
