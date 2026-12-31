---
title: "A zone with a margin and the first result file"
---

## Where we left off

The QGIS project has the municipalities layer: 78 features from the IDEAS service, in the coordinate reference system EPSG:25830. We can find Lena in it by its INE code, and we know its area. But the layer lives on someone else's service: the project keeps only its address, and without the internet there is no layer. The folder `output` of the workspace is still empty: we have not yet saved a single result.

The files and layers of the lesson. Five of them are new, and that is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `municipalities` | **municipalities layer** | a layer in the QGIS project; its data come from the IDEAS service |
| `scripts/04_04_zones.py` | **zones script** | a new script: cuts out the boundary of a municipality, builds zones around it and saves everything to a file |
| `output/boundary.gpkg` | **boundary file** | a new result file: three layers in one GeoPackage file |
| layer `boundary` | **boundary layer** | a new layer: the boundary of one municipality, Lena |
| layer `zone_1km` | **1 km zone layer** | a new layer: the boundary widened by 1 km |
| layer `zone_20km` | **20 km zone layer** | a new layer: the boundary widened by 20 km |

## Preparation: the municipalities layer and the folder `output`

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). In the bottom console line, `>>>`:

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

**If the first line stopped with `IndexError: list index out of range`**, the project has no municipalities layer. We open the municipalities script `scripts/04_01_municipalities.py` in the editor, press **Run Script**, save the project (**Project → Save**) and repeat both lines.

**If the answer is `(False, 0)`**, the service did not answer. We check the internet and open the project again.

Now the folder for the results:

```python
(Path(QgsProject.instance().homePath()) / "output").exists()
```

```
True
```

**If the answer is `False`**, we create an empty folder `output` in the workspace `linereach_lena` in the usual way, with the mouse, and ask again.

## What we want to know

The tool's specification records where to take the data from. Buildings: inside the municipality. Lines: inside and a further kilometre around: a line beyond the boundary may turn out to be closer to a building than the lines inside. Roads and fire stations: with a margin of 20 kilometres: the nearest station and the fastest road may well lie in the neighbouring municipalities.

So before any lines and buildings, the tool needs three frames: the boundary itself and two zones around it. With the mouse this is done in a minute with the Buffer tool from the Processing panel. We need code to do it, and the result to stay in a file on our own disk, not on someone else's service.

Today we learn to run the tools of the Processing panel from code. This is one of the main skills of the whole book: the panel has hundreds of ready tools, and each one is run the same way. The new code belongs to the QGIS layer, not to the core: it works with layers and geometry.

The check of the lesson:
- `output` holds the boundary file `boundary.gpkg` with three layers, each with one feature;
- the 1 km zone contains the whole boundary, and its area lies within limits that we work out by hand before the run;
- the zones script can be run a second time, and nothing is duplicated.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| Boundary of Lena | the municipalities layer: Unidades Administrativas, the IDEAS WFS service, CC BY 4.0 | the state of the service on the day of the lesson | EPSG:25830 | already in the QGIS project |
| Margins of 1 km and 20 km | the tool's specification, `docs/SPEC.md`, section 3 "Inputs" | our own file | metres | the tool folder `linereach` |

We measure distances in EPSG:25830, in metres. The stretching of this projection in Lena is 0.025% of length: over a kilometre that is 25 centimetres, over 20 kilometres 5 metres. For a frame inside which we only select data, this changes nothing.

The attributions on the maps and tables of this lesson lead to the holder of the data: Administración del Principado de Asturias, <https://www.asturias.es/>.

## The picture of the lesson: the tool window and its record in code

We recall how Buffer is run with the mouse. We open the tool window. It has fields: the input layer, the distance, where to write the result. We fill them in, press **Run**, and get a new layer.

In code it is the same, only the window is written as a dictionary:

```
the Buffer window                      the same in code

Input layer   [ boundary     ]         {"INPUT":    boundary,
Distance      [ 1000         ]          "DISTANCE": 1000,
Buffered      [ memory layer ]          "OUTPUT":   "memory:"}

[ Run ]                                 processing.run("native:buffer", {...})

result: a new layer                     result: {"OUTPUT": <the new layer>}
```

We know the dictionary: pairs "key → value". Here the key is the name of a field of the window, and the value is what we wrote into that field. And the tool's answer is also a dictionary: the name of the result and the result itself.

To run any tool, we need three things:
1. **the name of the tool** for the code;
2. **the names of its fields**: what it expects as input and what it gives back;
3. **the run**: `processing.run`.

Then building block by building block: the name of the tool, its description, the run and the answer, the zone, the file.

## Building block 1. What a tool is called in code

In the panel the tool is called Buffer. In code each tool has its own short name, an **identifier**. All the tools are recorded in one QGIS list, the Processing **registry** [1]. We take it:

```python
registry = QgsApplication.processingRegistry()
```

```python
len(registry.algorithms())
```

```
802
```

`QgsApplication` is the running QGIS program itself. `processingRegistry()` returns the registry, and its method `algorithms()` the list of all the tools. In code a Processing tool is called an **algorithm**. We have 802 of them. The number depends on the installed plugins: QGIS without plugins has fewer; on our computer two plugins added 15 tools.

We go through the list with a loop and print those whose identifier contains the word `buffer` [2]. A loop in the console is a block: we type the second and third lines shifted, and after the last one press **Enter** once more, on an empty line.

```python
for algorithm in registry.algorithms():
    if "buffer" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
gdal:buffervectors | Buffer vectors
gdal:onesidebuffer | One side buffer
grass:r.buffer | r.buffer
grass:r.buffer.lowmem | r.buffer.lowmem
grass:v.buffer | v.buffer
native:buffer | Buffer
native:bufferbym | Variable width buffer (by M value)
native:multiringconstantbuffer | Multi-ring buffer (constant distance)
native:singlesidedbuffer | Single sided buffer
native:taperedbuffer | Tapered buffers
native:wedgebuffers | Create wedge buffers
qgis:variabledistancebuffer | Variable distance buffer
```

The word `in` between two texts asks: "is the first text inside the second?" The method `id()` gives the identifier, `displayName()` the name as in the panel.

The identifier has two parts separated by a colon: who made the tool and what it is called. `native` are the tools of QGIS itself; `gdal` and `grass` are tools of other programs that QGIS can run. Ours is `native:buffer`.

We will need two more tools. One cuts features out of a layer by an expression, the other puts several layers into one file. We find them the same way:

```python
for algorithm in registry.algorithms():
    if "extract" in algorithm.id() and "expression" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
native:extractbyexpression | Extract by expression
```

```python
for algorithm in registry.algorithms():
    if "package" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
native:package | Package layers
```

## Building block 2. The description of a tool: which fields it has

The names of the window's fields are also different in code. The function `processing.algorithmHelp` shows them [2]. The QGIS console imports the module `processing` by itself.

```python
processing.algorithmHelp("native:buffer")
```

The answer is long. Here is its beginning and the lines we need; gaps are marked with an ellipsis:

```
Buffer (native:buffer)

Computes a buffer area for all the features in an input layer, using a fixed or dynamic distance.
...
----------------
Input parameters
----------------

INPUT: Input layer

	Parameter type:	QgsProcessingParameterFeatureSource

	Accepted data types:
		- str: layer ID
		- str: layer name
		- str: layer source
		- QgsProcessingFeatureSourceDefinition
		- QgsProperty
		- QgsVectorLayer

DISTANCE: Distance

	Parameter type:	QgsProcessingParameterDistance

	Accepted data types:
		- int
		- float
		- QgsProperty

SEGMENTS: Segments
...
OUTPUT: Buffered

	Parameter type:	QgsProcessingParameterFeatureSink

	Accepted data types:
		- str: destination vector file, e.g. 'd:/test.shp'
		- str: 'memory:' to store result in temporary memory layer
...
----------------
Outputs
----------------

OUTPUT:  <QgsProcessingOutputVectorLayer>
	Buffered
```

The description is read in three passes:

1. **Input parameters** – the fields of the window. The word in capitals before the colon (`INPUT`, `DISTANCE`, `OUTPUT`) is the name of the field for the code; that is the dictionary key. After the colon comes the name of the field as in the window.
2. **Accepted data types** under each field – what can be written into it. `INPUT` takes the layer itself, a `QgsVectorLayer` object. `DISTANCE` takes a number. `OUTPUT` takes a file address or the text `'memory:'`: "the result not to a file but to a temporary layer in memory".
3. **Outputs** – what the tool gives back. Buffer has one result, under the name `OUTPUT`.

Buffer has nine fields, and we need three. The others have default values, like the parameters of a function: if a field is not named, the tool takes its own value. For example, `SEGMENTS` – how many segments are used to draw a quarter circle at the rounded corners, 5 by default.

## Building block 3. The run: a dictionary in, a dictionary out

We start with cutting out Lena. The tool `native:extractbyexpression` has three fields we need: `INPUT` – the layer, `EXPRESSION` – an expression in the QGIS language, `OUTPUT` – where to write the result. We fill in the window as a dictionary:

```python
parameters = {"INPUT": layer, "EXPRESSION": '"CODIGO_INE" = 33033', "OUTPUT": "memory:"}
```

The expression is the same one we used to find Lena: the field name in double quotes, the number without quotes, and the whole expression string in single quotes.

We press "Run":

```python
result = processing.run("native:extractbyexpression", parameters)
```

`processing.run` receives two arguments: the identifier of the tool and the dictionary of fields [2]. We look at what came back:

```python
result
```

```
{'OUTPUT': <QgsVectorLayer: 'output' (memory)>}
```

```python
type(result)
```

```
<class 'dict'>
```

The answer is a dictionary. It holds one pair: the key `'OUTPUT'`, as in the **Outputs** section of the description, and the value is a layer. We take the layer out by its key:

```python
boundary = result["OUTPUT"]
```

And check it at once, like any layer created by code:

```python
boundary.isValid(), boundary.featureCount(), boundary.crs().authid()
```

```
(True, 1, 'EPSG:25830')
```

```python
next(boundary.getFeatures())["CONCEJO"]
```

```
'LENA'
```

The layer has been created, it holds one feature, and it is Lena. The coordinate reference system is the same as that of the input layer.

Now two peculiarities of this layer.

```python
boundary.name(), boundary.providerType()
```

```
('output', 'memory')
```

**The first: the layer lives in memory.** The provider `memory` means the layer has no file. If we close QGIS, the layer disappears. For an intermediate step this is handy: the disk is not cluttered. But a result that must stay has to be written to a file, and that will be the last building block.

**The second: the layer is called `output`.** The tool gave it this name, and all temporary layers have the same one. We give it our own:

```python
boundary.setName("boundary")
```

```python
boundary.name()
```

```
'boundary'
```

We call this layer the **boundary layer** until the end of the book.

And one more thing. The layer did not get into the project: it is not in the QGIS list of layers. `processing.run` hands the result to the code and adds nothing to the map. It is like our functions: a function returns an answer, and what to do with it is decided by whoever called it.

## Building block 4. A zone: Buffer by 1 kilometre

We run Buffer. We write the dictionary straight into the call, and take the layer from the answer by its key at once:

```python
zone = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": 1000, "OUTPUT": "memory:"})["OUTPUT"]
```

The line reads from left to right: run Buffer with these fields, take `"OUTPUT"` from the answer dictionary, keep it under the name `zone`. The distance is in the units of the layer's coordinate reference system. For EPSG:25830 these are metres, so 1000 is one kilometre.

```python
zone.featureCount()
```

```
1
```

One feature. But is it the right one? We check with three questions. First we take out both geometries:

```python
boundary_geometry = next(boundary.getFeatures()).geometry()
```

```python
zone_geometry = next(zone.getFeatures()).geometry()
```

**The first question: is the zone larger than the boundary?**

```python
boundary_geometry.area() / 1_000_000, zone_geometry.area() / 1_000_000
```

```
(318.35508793067146, 410.8970065571663)
```

The boundary is 318.4 km², the zone 410.9 km². Larger.

**The second question: does the zone contain the whole boundary?** A geometry has the method `contains` [3]:

```python
zone_geometry.contains(boundary_geometry)
```

```
True
```

**The third question: is the area of the zone what it should be?** Here we need an estimate made by hand. Imagine walking along the boundary carrying a staff 1 km long beside us, perpendicular to the boundary, pointing outward. The staff sweeps a strip. The area of the strip is roughly the length of the boundary times the width: perimeter × 1 km. At convex corners the staff turns and sweeps a sector of a circle as well. For a convex shape all such sectors add up to exactly one full circle of radius 1 km. An indented boundary has more sectors, but where the boundary bends inward, the strips from the two sides of the inlet overlap, and this overlap takes away no less than the extra sectors add. Hence the upper limit:

```
zone_km2 <= boundary_km2 + perimeter_km * margin_km + pi * margin_km ** 2
```

- `boundary_km2` – the area of the boundary, km²;
- `perimeter_km` – the perimeter of the boundary, km;
- `margin_km` – the width of the margin, km;
- `pi * margin_km ** 2` – the area of a circle with a radius equal to the margin; `**` in Python is raising to a power.

The perimeter of Lena:

```python
boundary_geometry.length() / 1000
```

```
95.26091763360579
```

We work out the limit. The number π is in the module `math` under the name `math.pi`; the QGIS console imports the module `math` by itself too.

```python
318.355 + 95.261 * 1 + math.pi * 1 ** 2
```

```
416.75759265358977
```

The zone must be larger than 318.4 and no larger than 416.8 km². We have 410.9: within the limits, and closer to the upper one than to the lower. That is as it should be with a margin of 1 km: at such a distance the inlets of the boundary hardly overlap.

**Why the third check, when there are the first two.** We make a typo in the field name: `DISTANSE` instead of `DISTANCE`.

```python
wrong = processing.run("native:buffer", {"INPUT": boundary, "DISTANSE": 1000, "OUTPUT": "memory:"})["OUTPUT"]
```

No error, no warning. We look at the area:

```python
next(wrong.getFeatures()).geometry().area() / 1_000_000
```

```
319.3071763902493
```

**In short:** `processing.run` quietly skips a field with an unknown name, and for the real field `DISTANCE` takes the default value, 10 metres.

The result is a zone 10 metres wide instead of a kilometre. It passes the first two questions: it is larger than the boundary and contains it. Only the third catches it: 319.3 km² formally lies within the limits, but almost right at the lower one, while for a kilometre we expect about 411. That is why in the script we will print the area of the zone next to the limits, and the eye will see where it stands.

| | With the typo `DISTANSE` | Correct, `DISTANCE` |
|---|---|---|
| error message | none | none |
| width of the zone | 10 m (the default value) | 1000 m |
| area | 319.3 km² | 410.9 km² |
| "larger than the boundary", "contains the boundary" | yes | yes |
| close to the expected 411 km² | no | yes |

We give the zone a name:

```python
zone.setName("zone_1km")
```

## Building block 5. Into the file: GeoPackage

Both layers are still in memory. We write them to a file in **GeoPackage** format, with the extension `.gpkg`. It is one file that holds many layers at once, each under its own name [4]. This suits us: the boundary and the zones lie together.

We build the address of the file from the QGIS project:

```python
output_file = Path(QgsProject.instance().homePath()) / "output" / "boundary.gpkg"
```

```python
output_file.exists()
```

```
False
```

There is no file yet. Layers are put into a GeoPackage by the tool `native:package`. It has three fields we need [5]:

| Field | What we write into it |
|---|---|
| `LAYERS` | a list of layers |
| `OUTPUT` | the address of the file, as text |
| `OVERWRITE` | `True` – if the file already exists, it is first deleted entirely and created anew; `False` – the layers are added to the existing file |

We take `False`. What happens then to a layer whose name is already in the file, the documentation does not say [5]. We will check it ourselves when we run the zones script a second time: if the features were added to the old layer, there would be two of them in it.

```python
saved = processing.run("native:package", {"LAYERS": [boundary, zone], "OUTPUT": str(output_file), "OVERWRITE": False})
```

`str(output_file)` turns the `Path` address into ordinary text: the field `OUTPUT` expects text. The layers in the file get the names of the layers themselves, `boundary` and `zone_1km`. That is why we gave the layers names: two layers called `output` in one file would be mixed up.

```python
output_file.exists()
```

```
True
```

The file has appeared. We call this file the **boundary file** until the end of the book.

Now we open a layer from the file. The address of a layer in a GeoPackage is the address of the file, a vertical bar, and `layername=` with the name of the layer. The provider is `ogr`: it reads files with vector data [6].

```python
from_file = QgsVectorLayer(f"{output_file}|layername=zone_1km", "zone_1km", "ogr")
```

```python
from_file.isValid(), from_file.featureCount(), from_file.providerType(), from_file.crs().authid()
```

```
(True, 1, 'ogr', 'EPSG:25830')
```

The layer opened from the file: one feature, our coordinate reference system. This layer no longer depends on either the service or memory.

## Into the script file

We put everything together in the zones script. What is new in it compared with the console:

- **The margins are a dictionary**, `zone_margins_m`: layer name → margin in metres. The zones are built by a loop over the dictionary. If a third zone is needed, we add one pair to the dictionary.
- **The checks stand in the script itself** and stop it if a zone does not contain the boundary or its area falls outside the limits.
- **At the end the script puts the layers from the file into the project**, if they are not there yet. The order is such that the boundary ends up at the top of the list of layers, and the large zone below it.
- **At the top, three `import` lines.** The QGIS 4.4 console imports `math`, `Path` and `processing` by itself, but a script in which the imports are written out does not depend on what has been imported where beforehand.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` of the workspace under the name `04_04_zones.py`. This is the **zones script**, and that is what we will call it until the end of the book.

```python
# Boundary of one municipality and the zones around it, saved to output/boundary.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
# Margins: LineReach specification, section 3: lines 1 km, roads and fire stations 20 km.

import math
from pathlib import Path

import processing

# Take the data
municipality_code = 33033        # Lena
code_field = "CODIGO_INE"        # INE municipality code
zone_margins_m = {"zone_1km": 1000, "zone_20km": 20000}   # layer name -> margin in metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "boundary.gpkg"
layers = project.mapLayersByName("municipalities")

# Check the input
if not layers:
    raise ValueError("the project has no layer municipalities: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError("the layer municipalities did not load: check the internet connection")
if code_field not in municipalities.fields().names():
    raise ValueError(f"municipalities: no field {code_field}, the fields are {municipalities.fields().names()}")
if not output_file.parent.exists():
    raise ValueError(f"no folder {output_file.parent}: create the folder output in the workspace")
print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}")

# Select
boundary = processing.run("native:extractbyexpression", {
    "INPUT": municipalities,
    "EXPRESSION": f'"{code_field}" = {municipality_code}',
    "OUTPUT": "memory:",
})["OUTPUT"]
if boundary.featureCount() != 1:
    raise ValueError(f"{boundary.featureCount()} features with {code_field} = {municipality_code}, expected exactly 1")
boundary.setName("boundary")

# Calculate
zones = []                        # one zone layer per margin, in the same order
for zone_name, margin_m in zone_margins_m.items():
    zone = processing.run("native:buffer", {
        "INPUT": boundary,
        "DISTANCE": margin_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    zone.setName(zone_name)
    zones.append(zone)

# Check the result
boundary_feature = next(boundary.getFeatures())
boundary_geometry = boundary_feature.geometry()
boundary_km2 = boundary_geometry.area() / 1_000_000
perimeter_km = boundary_geometry.length() / 1000
print(f"boundary: {boundary_feature['CONCEJO']} ({municipality_code}), {boundary_km2:.1f} km2, perimeter {perimeter_km:.1f} km")
for zone in zones:
    margin_km = zone_margins_m[zone.name()] / 1000
    zone_geometry = next(zone.getFeatures()).geometry()
    zone_km2 = zone_geometry.area() / 1_000_000
    limit_km2 = boundary_km2 + perimeter_km * margin_km + math.pi * margin_km ** 2
    if not zone_geometry.contains(boundary_geometry):
        raise ValueError(f"{zone.name()} does not contain the boundary")
    if not boundary_km2 < zone_km2 <= limit_km2:
        raise ValueError(f"{zone.name()}: {zone_km2:.1f} km2 is outside the expected range, from {boundary_km2:.1f} to {limit_km2:.1f} km2")
    print(f"{zone.name()}: margin {margin_km} km, {zone_km2:.1f} km2, between {boundary_km2:.1f} and {limit_km2:.1f} km2")

# Save
processing.run("native:package", {
    "LAYERS": [boundary] + zones,
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layers {[layer.name() for layer in [boundary] + zones]}")

for layer_name in ["zone_20km", "zone_1km", "boundary"]:
    if project.mapLayersByName(layer_name):
        print(f"the project already has the layer {layer_name}: nothing to add")
    else:
        saved_layer = QgsVectorLayer(f"{output_file}|layername={layer_name}", layer_name, "ogr")
        if not saved_layer.isValid():
            raise ValueError(f"the layer {layer_name} did not open from {output_file.name}")
        project.addMapLayer(saved_layer)
        print(f"added to the project: {layer_name}, {saved_layer.featureCount()} feature, {saved_layer.crs().authid()}")
```

The lines that do not read at once:

| Line | What it does |
|---|---|
| `processing.run("...", {` … `})["OUTPUT"]` | the dictionary of fields is written in a column, one field per line; after the closing brackets we take the layer from the answer by its key |
| `f'"{code_field}" = {municipality_code}'` | the expression is built from the settings: it becomes `"CODIGO_INE" = 33033` |
| `for zone_name, margin_m in zone_margins_m.items():` | over the pairs of the dictionary: the layer name and the margin; each pair is laid out into two names |
| `zone_margins_m[zone.name()]` | the margin of this zone is found in the dictionary by the layer name |
| `if not boundary_km2 < zone_km2 <= limit_km2:` | a double comparison: the area of the zone is larger than the area of the boundary and no larger than the limit; `not` – "if this is not so" |
| `{zone_km2:.1f}` | a number with one decimal place |
| `[boundary] + zones` | the `+` sign joins two lists into one: the boundary and all the zones |
| `output_file.parent` | the folder in which the file lies: `output` |
| `output_file.name` | the name of the file without folders: `boundary.gpkg` |

We take both pairs of the dictionary through the "Calculate" loop:

| Pass | `zone_name` | `margin_m` | What Buffer does | `zones` after the pass |
|---|---|---|---|---|
| 1 | `"zone_1km"` | `1000` | boundary + 1000 m | `[zone_1km]` |
| 2 | `"zone_20km"` | `20000` | boundary + 20,000 m | `[zone_1km, zone_20km]` |

Both zones are built from the boundary. The second is not built from the first: that would give 21 km.

## Running it

We save the zones script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

```
municipalities: 78 features, EPSG:25830
boundary: LENA (33033), 318.4 km2, perimeter 95.3 km
zone_1km: margin 1.0 km, 410.9 km2, between 318.4 and 416.8 km2
zone_20km: margin 20.0 km, 3118.5 km2, between 318.4 and 3480.2 km2
saved: boundary.gpkg, layers ['boundary', 'zone_1km', 'zone_20km']
added to the project: zone_20km, 1 feature, EPSG:25830
added to the project: zone_1km, 1 feature, EPSG:25830
added to the project: boundary, 1 feature, EPSG:25830
```

Three new layers have appeared in the list of layers, and on the map the boundary of Lena and two frames around it. If the large zone is not all visible, we right-click the layer `zone_20km` and choose **Zoom to Layer(s)**.

We run the zones script once more. The first five lines are the same, the last three are different:

```
the project already has the layer zone_20km: nothing to add
the project already has the layer zone_1km: nothing to add
the project already has the layer boundary: nothing to add
```

Nothing in the project was duplicated. And what happened to the layers in the boundary file? We open each layer from the file and count its features; the console knows the name `output_file` after **Run Script**. After the second line of the loop we press **Enter** once more, on an empty line.

```python
for layer_name in ["boundary", "zone_1km", "zone_20km"]:
    print(layer_name, QgsVectorLayer(f"{output_file}|layername={layer_name}", layer_name, "ogr").featureCount())
```

```
boundary 1
zone_1km 1
zone_20km 1
```

Each layer still has one feature: with `"OVERWRITE": False` a layer with the same name is replaced by the new one, not added to. We save the project: **Project → Save**.

## Checking the result a second way

**The same buffer by another road.** A geometry has its own method `buffer`: the distance and the number of segments per quarter circle [3]. The Buffer tool takes 5 segments by default. If the tool and the method calculate the same thing, the areas will agree. After **Run Script** the console has the name `boundary_geometry`:

```python
boundary_geometry.buffer(1000, 5).area() / 1_000_000
```

```
410.8970065571663
```

```python
boundary_geometry.buffer(20000, 5).area() / 1_000_000
```

```
3118.490154516635
```

410.9 and 3118.5 km²: the same numbers the zones script printed.

**The limits worked out before the run.** Both zones lie within their limits. The 20 km zone (3118.5) is well below its upper limit (3480.2), while the 1 km zone almost reaches its own. This makes sense: with a margin of 20 km, all the inlets and bends of the boundary narrower than 40 km are covered by overlapping strips from both sides, and the zone is smoothed.

**With the mouse.** We turn on snapping (**Project → Snapping Options…**, the button with the magnet, **All Layers**), then the **Measure Line** tool (**View → Measure → Measure Line**). In the **Measure** window we choose the units **meters** and the **Cartesian** switch: we built the zone on the plane, so we measure on it. We click on the boundary of Lena on a straight stretch, then on the edge of the 1 km zone layer exactly opposite, and finish with a right-click.

```{figure} ../images/ch04-04-measure-1km.png
:alt: The Measure window and the measurement line from the boundary of Lena to the edge of the 1 km zone: 1,000.000 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The **Measure** window and the measurement line from the boundary of Lena to the edge of the 1 km zone: 1,000.000 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Along the shortest path on a straight stretch of the boundary it comes out at 1000 m. If the second click did not land exactly opposite, the number will be larger: on the slant it is further.

For the 20 km zone layer, exactly 20,000 m cannot be reached with the mouse. There are two reasons. Snapping takes the line from vertex to vertex, and that is rarely the shortest path. And the edge of the zone itself runs slightly closer than the margin at the rounded corners: the tool draws the arc with segments, and a segment cuts across the arc.

```{figure} ../images/ch04-04-measure-20km.png
:alt: The measurement line from a vertex on the edge of the 20 km zone to a vertex of the boundary of Lena: 20,126.959 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The measurement line from a vertex on the edge of the 20 km zone to a vertex of the boundary of Lena: 20,126.959 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

How much a segment cuts, we work out ourselves. Five segments per quarter circle are 90° / 5 = 18° each. The ends of a segment lie on the circle, exactly at the margin from the corner of the boundary. The middle of the segment is closer to the corner: the distance to it is the margin multiplied by the cosine of half the angle, that is, of 9°. The function `math.cos` expects the angle in radians, and `math.radians` turns degrees into radians:

```python
1000 * math.cos(math.radians(9))
```

```
987.6883405951378
```

With a margin of 1000 m, the middle of the segment lies 987.7 m from the corner: 12 m, or 1.2%, closer than the margin.

Now we measure on the zones themselves. We need the shortest distance from the boundary to the edge of the zone. The edge of a polygon as a line is given by the method `convertToType`: we tell it which geometry type to turn into, and `Qgis.GeometryType.Line` means a line. We take the same zone as in the first check, `boundary_geometry.buffer(1000, 5)`:

```python
edge_1km = boundary_geometry.buffer(1000, 5).convertToType(Qgis.GeometryType.Line)
```

The method `distance` gives the shortest distance between two geometries, in the units of their coordinates, here in metres:

```python
boundary_geometry.distance(edge_1km)
```

```
973.5629463586273
```

The same for the 20 km zone:

```python
edge_20km = boundary_geometry.buffer(20000, 5).convertToType(Qgis.GeometryType.Line)
```

```python
boundary_geometry.distance(edge_20km)
```

```
19494.59597316987
```

At the closest place, the edge of the 1 km zone runs 974 m from the boundary, and the edge of the 20 km zone 19,495 m. That is 2.6% and 2.5% closer than the margin: more than the 1.2% of our calculation. So in these places a segment spans an arc wider than 18°. How wide, we find by going backwards: `math.acos` gives the angle from the cosine, and `math.degrees` turns radians into degrees.

```python
2 * math.degrees(math.acos(973.5629463586273 / 1000))
```

```
26.408006142413168
```

About 26°. The reason lies in how the buffer is built inside. QGIS calculates it with the GEOS library, and at every convex corner of the boundary GEOS divides the arc of the rounded corner into a whole number of segments: the angle through which the boundary turns at that place is divided by 18° and rounded to the nearest whole number [8]. An angle of 26.4° gets 26.4 / 18 ≈ 1.47, that is, one segment and not two, and that segment spans the whole arc. Angles up to almost 27° get one segment; beyond that there are two. So the widest arc under one segment is 27°, and the distance from the corner to the middle of such a segment is the margin multiplied by the cosine of 13.5°:

```python
round(1000 * math.cos(math.radians(13.5)), 1)
```

```
972.4
```

For a margin of 1000 m that is 972.4 m: at a rounded corner a segment can cut off up to 2.8% of the margin. Our 2.6% and 2.5% are the case of the boundary of Lena, and they fit within this rule.

For a frame with which we select data, this is enough. The arc is made more precise by the field `SEGMENTS`. We check with 30 segments per quarter circle:

```python
edge_fine = boundary_geometry.buffer(20000, 30).convertToType(Qgis.GeometryType.Line)
```

```python
boundary_geometry.distance(edge_fine)
```

```
19987.978391726712
```

With 30 segments, the 20 km zone falls short of the margin by only 12 m.

**The file lives without the service.** We close the project (**Project → Close**) and open `linereach_lena.qgz` again. In the console we ask for the names of all the layers of the project: `mapLayers()` gives the dictionary of layers of the project, and `values()` the layers themselves.

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names in the answer may be different. What matters is that the list has `boundary`, `zone_1km` and `zone_20km`: the three new layers are now read from the boundary file and will open without the internet too.

## Recording the download in the data register

Today for the first time we saved data from source D1, the boundary from the IDEAS service, on our own disk. The data register has a "Downloads" table left for this day. We open the tool folder `linereach` in VS Code, the file `docs/DATA.md`, and replace the D1 row in the last table. Instead of `<date>` we write today's date:

```markdown
| D1 | IDEAS WFS, `UnidadesAdministrativas:Concejos`; the boundary of the municipality is saved as `output/boundary.gpkg` in the workspace | the state of the service on the day of download | <date> | 78 municipalities, EPSG:25830; the file is not kept in this folder |
```

The service has no version date that can be read from the layer, so we write honestly: the state of the service on the day of download. We also update the version line at the top of the file: `Version 0.2` and the date. We save the file.

## Did you know

GeoPackage is an open standard of the OGC consortium. The standard itself describes it as an open, platform-independent, portable, self-describing format for transferring geospatial data [4]. Inside it is a single SQLite database file: the layers are tables, and separate service tables record which layers are in the file and in which coordinate reference system they are. That is why our three layers lie in one `.gpkg`, while the old Shapefile format needed several files with the same name for each layer.

## Programmer's secrets

**The description first, then the run.** `processing.algorithmHelp("...")` before the first run of a new tool: we take the field names from the description, not from memory.

**A field name, letter for letter.** `processing.run` quietly skips an unknown field and takes the default value. A typo in a field name gives no error; it gives a wrong result.

**We ask a tool's result for a number.** How many features, what area, within which limits it should lie. We work out the limits before the run.

**Intermediate steps to memory, the final result to a file.** `"memory:"` for steps needed only by the next step. What must stay goes to a file.

**Name the layer at once.** A temporary layer is called `output`. While there is one layer, this does no harm; when there are three, there is no telling them apart without names, and in the GeoPackage they will be stored under these names.

## New terms

| Term | What it means |
|---|---|
| Processing | the set of QGIS geoprocessing tools; reached from code through the module `processing` |
| algorithm | a Processing tool, as it is called in code |
| algorithm id | the name of a tool for the code: `native:buffer`; before the colon is who made it |
| processing registry | the list of all the tools: `QgsApplication.processingRegistry()` |
| `processing.algorithmHelp` | the description of a tool: its fields, what can be written into them, its results |
| `processing.run` | the run of a tool: the identifier and the dictionary of fields; the answer is a dictionary of results |
| algorithm parameter | a field of the tool window; in code, a dictionary key: `INPUT`, `DISTANCE`, `OUTPUT` |
| memory layer | a temporary layer without a file, provider `memory`; it disappears when QGIS is closed |
| buffer | a zone at a given distance around a geometry |
| `contains` | a method of a geometry: whether it contains another geometry entirely |
| GeoPackage | the `.gpkg` format: one file holding many layers |
| `ogr` | the QGIS provider that reads files with vector data |
| `math.pi` | the number π from the module `math` |
| `convertToType` | a method of a geometry: turn it into another type; from polygon to line, to get its edge |
| `distance` | a method of a geometry: the shortest distance to another geometry |

## If something goes wrong

All the messages are from QGIS 4.4 [7]; we read them from the last line.

**A typo in the identifier:**

```
_core.QgsProcessingException: Error: Algorithm native:bufer not found
```

We compare the identifier with the list from the registry.

**The wrong thing written into a field.** For example, text instead of a number in `DISTANCE`:

```
_core.QgsProcessingException: Unable to execute algorithm
Incorrect parameter value for DISTANCE
```

The last line names the field. What can be written into it, we look up in the description of the tool.

**The field `OUTPUT` is forgotten:**

```
_core.QgsProcessingException: Unable to execute algorithm
Could not create destination layer for OUTPUT: no value specified for parameter
```

`OUTPUT` has no default value: we always say where to write the result.

**The input is not a layer.** For example, the text `"no such layer"` is put into `INPUT`, and the project has no layer with that name. In the last line of the message the words `no such layer` are the text we put in:

```
_core.QgsProcessingException: Unable to execute algorithm
Could not load source layer for INPUT: no such layer not found
```

**A typo in the key of the answer:**

```
KeyError: 'OUTPU'
```

The answer is an ordinary dictionary. We take the name of the result from the **Outputs** section of the description.

**A typo in a field name** – a silent error, with no message. The zone is built with the default value, 10 m. In the zones script it shows in the line with the area: `319.3 km2` with limits from 318.4 to 416.8 – almost at the lower one. We compare the field names with the description.

**`ValueError: no folder … output`** – the workspace has no folder `output`. We create it and run again.

**`ValueError: the project has no layer municipalities…`** – first the municipalities script, then save the project.

**A layer from the file did not open (`isValid()` answers `False`)** – a typo in the layer name after `layername=`, or some other character instead of the vertical bar `|`. The layer names in the file are the ones the layers had when they were saved.

**A distance in degrees.** If the input layer is in a coordinate reference system with degrees, for example EPSG:4326, then `DISTANCE: 1000` is a thousand degrees. Before the buffer we look at `crs().authid()`: ours should be EPSG:25830.

## Your data

In the zones script change one line, `municipality_code`, to the INE code of your own municipality. If the municipalities layer comes from another service, change `code_field` too, and the layer's coordinate reference system must be in metres. Look at the lines with the areas: the 1 km zone usually lies close to the upper limit, the 20 km zone well below it. The more indented the boundary, the further the area of the zone from the upper limit. Do not change the file name `boundary.gpkg`: it lies in the workspace of its own municipality, and the folder shows whose boundary it is.

## Three questions to think about

1. Why does a typo in the identifier of a tool stop the code, while a typo in a field name does not? What follows from this?

:::{dropdown} Answer
There is no tool with an unknown identifier, and nothing to run: `processing.run` stops with "Algorithm … not found". But it reads the dictionary of fields by the names it knows: an unknown name it skips, and for the real field it takes the default value. The run goes through, and the result is wrong. So we take the field names from the description of the tool, and always ask the result for a number that can be compared with the expected one.
:::

2. Why check the area of the zone against the limits, if we have already checked that the zone is larger than the boundary and contains it?

:::{dropdown} Answer
Any zone passes the first two checks, even one 10 metres wide. They catch a gross error: the zone was not built, or was built in the wrong place. The limits say what the area should be with our margin: with 1 km, about 411 km², just below the upper limit of 416.8. A zone of 319.3 km² is formally within the limits, but stands at the lower one, and the printed line shows this at once.
:::

3. How does a memory layer differ from a layer from the boundary file, and why do we put the second into the project?

:::{dropdown} Answer
A memory layer has no file: it disappears when QGIS is closed, and the project could not open it again. A layer from the boundary file is read from disk every time the project is opened and depends neither on memory nor on the service. So intermediate steps we keep in memory, and what goes into the project and into further work is what has been written to a file.
:::

## Three exercises

1. Build a 5 km zone around Lena in the console and find its area. Before the run, work out the upper limit. The zones script must already have been run: then the console knows the layer `boundary`.

:::{dropdown} Answer
The limit before the run:

```python
round(318.355 + 95.261 * 5 + math.pi * 5 ** 2, 1)
```

```
873.2
```

The zone:

```python
zone_5km = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": 5000, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
round(next(zone_5km.getFeatures()).geometry().area() / 1_000_000, 1)
```

```
810.6
```

810.6 km²: larger than the boundary (318.4) and smaller than the limit (873.2). The zone is further from the limit than the 1 km zone: with 5 km more bends of the boundary overlap. For the zone to get into the boundary file, it would be enough to add the pair `"zone_5km": 5000` to the dictionary `zone_margins_m` in the zones script.
:::

2. We calculated the area of the 1 km zone on the UTM plane. What will it be on the ellipsoid? Take the 1 km zone layer from the project and calculate both areas.

:::{dropdown} Answer
```python
zone_1km = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
zone_1km_geometry = next(zone_1km.getFeatures()).geometry()
```

```python
crs = zone_1km.crs()
```

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
```

```python
distance_area.setEllipsoid(crs.ellipsoidAcronym())
```

```
True
```

```python
round(zone_1km_geometry.area() / 1_000_000, 3), round(distance_area.measureArea(zone_1km_geometry) / 1_000_000, 3)
```

```
(410.897, 410.691)
```

On the UTM plane 410.897 km², on the ellipsoid 410.691. A difference of 0.2 km², the same 0.05% as for Lena itself: the UTM map is slightly stretched here. `QgsDistanceArea` measures lengths and areas on the ellipsoid; we take the ellipsoid from the data's coordinate reference system. For a frame with which we select data, the difference does not matter, but for an area in the report we would use the ellipsoid.
:::

3. The margin for roads is 20 km. How many minutes do 20 km take on a `primary` road (80 km/h), on a `residential` street (50 km/h) and on a `track` (30 km/h)? Work it out with a dictionary and a loop.

:::{dropdown} Answer
```python
speeds_kmh = {"primary": 80, "residential": 50, "track": 30}
```

```python
for road_class, speed_kmh in speeds_kmh.items():
    print(f"{road_class}: 20 km at {speed_kmh} km/h -> {20 / speed_kmh * 60:.0f} min")
```

```
primary: 20 km at 80 km/h -> 15 min
residential: 20 km at 50 km/h -> 24 min
track: 20 km at 30 km/h -> 40 min
```

After the second line of the loop we press **Enter** once more, on an empty line. Length divided by speed gives hours, and multiplying by 60 gives minutes; `:.0f` prints a number with no decimal places. On a main road, 20 km is a quarter of an hour. So the 20 km margin takes in fire stations about 15 minutes' drive from the boundary on a good road, and this is a lower bound on the time: by the speed limits.
:::

## Notes and sources

1. QGIS Python API 4.4, `QgsProcessingRegistry`: `algorithms`, `algorithmById`. <https://qgis.org/pyqgis/4.4/core/QgsProcessingRegistry.html>
2. QGIS User Guide 4.4, "Using processing algorithms from the console": the list of algorithms from the registry, `processing.algorithmHelp`, `processing.run` with a dictionary of parameters and a dictionary of results, the value `'memory:'`. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/console.html> (accessed 12.12.2026).
3. QGIS Python API 4.4, `QgsGeometry`: `buffer`, `contains`, `area`, `length`. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
4. Open Geospatial Consortium, GeoPackage: an open, platform-independent, portable, self-describing format for transferring geospatial data. <https://www.geopackage.org/> (accessed 12.12.2026).
5. QGIS User Guide 4.4, Processing algorithms: Package layers (the parameter `OVERWRITE`), Buffer, Extract by expression. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/database.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorselection.html> (accessed 12.12.2026).
6. PyQGIS Developer Cookbook, Loading Layers: the provider `ogr`, the address of a layer in a GeoPackage with `|layername=`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/loadlayer.html> (accessed 12.12.2026).
7. The answers of the code and the distances from the edge of the zones to the boundary were obtained by us on 12.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS), and from the IDEAS WFS service on the same day. LineReach, specification (`docs/SPEC.md`), section 3. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md> Some of the answers were obtained in the same place on 27.12.2026.
8. GEOS 3.15.0 (the version in QGIS 4.4.0), source code of the buffer construction, file `OffsetSegmentGenerator.cpp`, function `addDirectedFillet`: the number of segments at a corner is the turning angle divided by the step (90° over the number of segments per quarter circle) and rounded to a whole number. <https://github.com/libgeos/geos/blob/3.15.0/src/operation/buffer/OffsetSegmentGenerator.cpp> ; QGIS 4.4 calculates the buffer with this library: `QgsGeometry::buffer` calls `QgsGeos::buffer`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/geometry/qgsgeometry.cpp> (accessed 27 and 28.12.2026).
