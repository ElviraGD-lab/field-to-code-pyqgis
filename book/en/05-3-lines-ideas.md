---
title: "The third map: IDEAS lines"
---

## Where we left off

The lines file holds two layers: the BTN lines (57 features, 221.8 km) and the OpenStreetMap lines (132 features, 231.0 km). Both maps are recent. There is also a third one, a regional map: the topographic map of Asturias at 1:5000. It is older, but more detailed. The tool calculates with two maps, and the third is needed by the LineReach study: its plan compares three. The plan also sets a condition: the third map is taken only if its licence allows it [7].

The files and layers of the lesson. Two names are new, and that is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `zone_1km` | **1 km zone layer** | the boundary of Lena, widened by 1 km |
| `output/lines.gpkg` | **lines file** | the result file: the lines in the zone, one layer per source |
| `scripts/05_03_lines_ideas.py` | **IDEAS lines script** | a new script: takes the lines from the IDEAS service, keeps those in the zone and saves them |
| layer `lines_ideas` | **IDEAS lines layer** | a new layer: the lines of the 1:5000 map in the 1 km zone |

## Preparation: the project and the internet

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). The answers in this lesson are ours [6]. We ask which layers the project has:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names may be different. We need `zone_1km` and `boundary`. Today the data come from a service, so we need the internet.

## What we want to know

Where the lines run on the 1:5000 map, and whether we have received all the lines.

The second question sounds odd: if we ask for a layer, surely the service gives it in full? Today we will see that it does not always. There are four questions:

1. May we take this layer: what its licence says.
2. What is in the layer and what is not.
3. How many features the service handed over, and how many there really are.
4. How to ask so as to get everything we need.

The new code belongs to the QGIS layer.

The check of the lesson:
- the lines file holds three layers: `lines_btn`, `lines_osm`, `lines_ideas`;
- the number of features we received from the service is below its limit;
- the service itself gives the same number when we ask it another way, through the browser.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| Power lines of the 1:5000 map, all of Asturias | IDEAS, the service "Servicios e Instalaciones", layer `Líneas_eléctricas` | aerial survey of 2003 | EPSG:25830 | the WFS service, we open it from code |
| 1 km zone | the 1 km zone layer | our own file | EPSG:25830 | already in the QGIS project |

### First, the licence

This source is not in the data register yet: we will enter it today, once the licence is confirmed for the layer itself. We look for the confirmation at the source: in the description of the service.

We open the page of the layer in the browser: <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> [1]. It has three lines we need:

| Line on the page | What it says | What it means for us |
|---|---|---|
| **Description** | power lines from the Mapa Topográfico de Asturias 1:5.000, Fecha vuelo 2003 | the map was made from the aerial survey of 2003 |
| **Copyright Text** | Servicio de Cartografía del Principado de Asturias | the holder of the data |
| **MaxRecordCount** | 1000 | we remember this number: it will be needed |

The service names its licence in its general description, the service catalogue: this is its answer to the request `GetCapabilities`. We open it in the browser:

```
https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer?service=WFS&request=GetCapabilities&version=2.0.0
```

The answer is long. We search it with the browser's page search (**Cmd+F** on macOS, **Ctrl+F** on Windows and Linux) for the word `AccessConstraints`: that is what the catalogue calls the line with the conditions of access to the data. It says "CC BY 4.0 Principado de Asturias" [2]. If the browser shows the answer as running text, without words in angle brackets, we search for the words "CC BY 4.0" themselves. This is the same licence as for the municipal boundaries: use is allowed, attribution is required. The IDEAS conditions ask for the source to be named with the words "Origen de los datos: Administración del Principado de Asturias", with a link to its website, and for the date of the last update of the data to be given [3]. The licence, the name of the layer and the year of the survey we add ourselves. For our layer:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
```

The service gives no date of last update for this layer: its description holds only the year of the aerial survey, 2003 [1]. That is the one we write. The condition is met; we take the layer. The numbers in this lesson were obtained from the service on 14.12.2026. The service is live: if its data are updated, your numbers may differ, and that is not an error in the code.

The attributions on the maps and tables of this lesson lead to the holders of the data: Instituto Geográfico Nacional, <https://www.ign.es/>; Administración del Principado de Asturias, <https://www.asturias.es/>; OpenStreetMap, <https://www.openstreetmap.org/copyright>.

## The picture of the lesson: ask for everything, or ask for our own part

```
service: 11 138 lines                   service: 11 138 lines
        |                                       |
   "give me the layer"                    "give me this rectangle"
        |                                       |
  first 1000 lines only                   609 lines: all of the rectangle
        |                                       |
   clip by the zone                        clip by the zone
        |                                       |
  214 lines, 200.4 km                     381 lines, 252.5 km
  incomplete, no error                    complete
```

On the left is the path that seems natural. On the right is the path we will take in the end. Then building block by building block: the layer, the first attempt, how much arrived, a query by rectangle, what we got.

## Building block 1. The layer from the service

We have already opened a layer from a WFS service, when we took the municipalities. The address is made of the same parts: the address of the service, the name of the layer, the coordinate reference system, the version.

```python
url = "https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer"
```

```python
uri = f"url='{url}' typename='ServiciosInstalaciones:Líneas_eléctricas' srsname='EPSG:25830' version='2.0.0'"
```

The name of the layer has two accented letters: `Líneas_eléctricas`. They must be typed exactly like that. With the name without accents the layer does not open.

```python
ideas = QgsVectorLayer(uri, "ideas_asturias", "WFS")
```

```python
ideas.isValid(), ideas.featureCount(), ideas.crs().authid()
```

```
(True, 11138, 'EPSG:25830')
```

The layer opened, it has 11,138 lines, and they are in metres straight away: the service itself delivers EPSG:25830. There is no need to reproject.

```python
ideas.fields().names()
```

```
['objectid', 'COD', 'TIPO', 'st_length_shape_']
```

```python
first = next(ideas.getFeatures())
```

```python
first.attributes()
```

```
[1, 90310, 'Línea eléctrica', 39.31554403]
```

There are four fields: a number, a code, the type in words and the length. There is no voltage. This map knows where a line is and does not know what kind it is.

## Building block 2. The first attempt

We clip the layer by the zone, as we did with the two other maps:

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
first_try = processing.run("native:clip", {"INPUT": ideas, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
first_try.featureCount(), first_try.crs().authid()
```

```
(214, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in first_try.getFeatures()) / 1000
```

```
200.4123580986945
```

214 lines and 200.4 km. No errors. The number is of the same order as for BTN and OpenStreetMap, and it looks plausible: the map is old, there may have been fewer lines. It is easy to stop here.

## Building block 3. How much really arrived

We check what is not usually checked. The layer says there are 11,138 lines. We ask for all of them and count:

```python
received = list(ideas.getFeatures())
```

```python
len(received), ideas.featureCount()
```

```
(1000, 11138)
```

Exactly one thousand arrived, out of eleven thousand. This is the very number from the page of the layer, `MaxRecordCount`: the service gives no more than 1000 features per request. The rest it did not hand over. In its answer the service writes both numbers: how many features match, `numberMatched` (11,138), and how many it returned, `numberReturned` (1000) [8]; that is where the layer knows its 11,138 from. But QGIS did not show us this difference: neither an error nor a warning.

So the first attempt clipped by the zone not the whole map but only its first thousand lines, in order of their numbers. 200.4 km is the length of those lines of the zone that happened to fall into the first thousand.

**In short:** the number of features in a layer and the number of features that arrived are different numbers. We always compare them when the data come from a service.

With the municipalities this did not happen for a simple reason: there are 78 of them, fewer than a thousand.

## Building block 4. Asking only for our own rectangle

We do not need the whole of Asturias. We need the lines near Lena. We ask the service to hand over only the features that fall into the rectangle around our zone. For this one more part is added to the address of the layer:

```python
uri_rectangle = uri + " restrictToRequestBBOX='1'"
```

`restrictToRequestBBOX='1'` tells QGIS: when features in some rectangle are needed, ask the service for exactly that rectangle, not for the whole layer. In the QGIS window the same setting is called **Only request features overlapping the view extent** [4].

```python
ideas = QgsVectorLayer(uri_rectangle, "ideas_asturias", "WFS")
```

The rectangle around the zone is given by the method `extent()`:

```python
zone.extent().toString(0)
```

```
'257859,4759479 : 282170,4788313'
```

Two corners of the rectangle, in metres: the lower left and the upper right. The method `toString(0)` shows the rectangle as text; 0 means no decimal places. Now the query. We have already used `QgsFeatureRequest` with an expression; it also has a selection by rectangle, `setFilterRect` [5]:

```python
in_rectangle = list(ideas.getFeatures(QgsFeatureRequest().setFilterRect(zone.extent())))
```

```python
len(in_rectangle)
```

```
609
```

609 lines. This is less than a thousand, so the service handed over the whole rectangle and cut nothing off. Now we can clip by the zone:

```python
lines_ideas = processing.run("native:clip", {"INPUT": ideas, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_ideas.featureCount(), lines_ideas.crs().authid()
```

```
(381, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in lines_ideas.getFeatures()) / 1000
```

```
252.48855345722976
```

| | The whole layer, then clipping | The rectangle, then clipping |
|---|---|---|
| arrived from the service | 1000 of 11,138 | 609 of 609 |
| lines in the zone | 214 | 381 |
| length in the zone | 200.4 km | 252.5 km |
| error or warning | none | none |

The first attempt lost 52.1 km, a fifth of the length, and gave no sign of it.

We check the clipping by counting. The rectangle is wider than the zone, so not all of the 609 lines have points in common with it. The geometry method `intersects` answers whether two geometries have points in common:

```python
zone_geometry = next(zone.getFeatures()).geometry()
```

```python
len([feature for feature in in_rectangle if feature.geometry().intersects(zone_geometry)])
```

```
381
```

Of the 609 lines of the rectangle, 381 have points in common with the zone. The clip gave the same number of features.

## Building block 5. What we got

```python
{feature["TIPO"] for feature in lines_ideas.getFeatures()}
```

```
{'Línea eléctrica'}
```

All 381 lines have one type. There is nothing to divide them by.

```python
lengths = sorted([feature.geometry().length() for feature in lines_ideas.getFeatures()])
```

```python
round(lengths[0], 1), round(lengths[-1], 1)
```

```
(4.3, 7007.1)
```

```python
len([length for length in lengths if length < 100])
```

```
100
```

The shortest feature is 4.3 metres, the longest 7 kilometres, and a hundred features are shorter than a hundred metres. The 1:5000 map draws lines in small pieces.

The three maps side by side:

| Map | Features in the zone | Length in the zone | What it knows about voltage | Age of the data |
|---|---|---|---|---|
| BTN | 57 | 221.8 km | four classes | lines entered in 2016–2025 |
| OpenStreetMap | 132 | 231.0 km | the exact value, but not for all | data up to 13.12.2026 |
| IDEAS 1:5000 | 381 | 252.5 km | nothing | aerial survey of 2003 |

The oldest map has the most lines. Why, the sums alone cannot say: lines may have been put underground, taken down, or simply not drawn on the new maps. This is a question for comparing the maps place by place, not for three numbers.

## Into the script file

We put everything together in the IDEAS lines script. What is new in it compared with the console:

- **The limit of the service is written as a setting**, `service_limit = 1000`, with a comment saying what this number is. We take it from the page of the layer, from the line **MaxRecordCount**.
- **The script itself checks that the answer is complete.** If the rectangle holds 1000 features or more, it stops: the answer of the service may have been cut.
- **The clipping is checked against a count:** the number of features after clipping equals the number of lines of the rectangle that have points in common with the zone.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` under the name `05_03_lines_ideas.py`. This is the **IDEAS lines script**, and that is what we will call it until the end of the book.

```python
# Power lines of the 1:5000 map of Asturias (IDEAS) inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project. The service needs the internet.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

from pathlib import Path

import processing
from qgis.core import QgsFeatureRequest, QgsProject, QgsVectorLayer

# Take the data
url = "https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer"
type_name = "ServiciosInstalaciones:Líneas_eléctricas"
service_limit = 1000                     # the service gives at most 1000 features per request
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")
uri = f"url='{url}' typename='{type_name}' srsname='{target_crs}' version='2.0.0' restrictToRequestBBOX='1'"

# Check the input
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
ideas = QgsVectorLayer(uri, "ideas_asturias", "WFS")
if not ideas.isValid():
    raise ValueError(f"the layer {type_name} did not open: check the internet and the name of the layer")
if ideas.crs().authid() != target_crs:
    raise ValueError(f"{type_name} came in {ideas.crs().authid()}, expected {target_crs}")
print(f"{ideas.name()}: {ideas.featureCount()} features in the service, {ideas.crs().authid()}")

# Select
in_rectangle = list(ideas.getFeatures(QgsFeatureRequest().setFilterRect(zone.extent())))
print(f"in the rectangle of zone_1km: {len(in_rectangle)} features, the limit of the service is {service_limit}")
if len(in_rectangle) >= service_limit:
    raise ValueError(f"the rectangle holds {len(in_rectangle)} features: the service cuts the answer at {service_limit}, the result would be incomplete")
lines_ideas = processing.run("native:clip", {
    "INPUT": ideas,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_ideas.setName("lines_ideas")

# Calculate
total_km = sum(feature.geometry().length() for feature in lines_ideas.getFeatures()) / 1000
zone_geometry = next(zone.getFeatures()).geometry()
touching = len([feature for feature in in_rectangle if feature.geometry().intersects(zone_geometry)])

# Check the result
if lines_ideas.featureCount() == 0:
    raise ValueError("no IDEAS power line inside zone_1km")
if lines_ideas.crs().authid() != target_crs:
    raise ValueError(f"lines_ideas is in {lines_ideas.crs().authid()}, expected {target_crs}")
if lines_ideas.featureCount() != touching:
    raise ValueError(f"the clip gave {lines_ideas.featureCount()} features, but {touching} features of the rectangle touch the zone")
zone_with_tolerance = zone_geometry.buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_ideas.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['objectid']} goes outside zone_1km")
print(f"lines_ideas: {lines_ideas.featureCount()} features, {lines_ideas.crs().authid()}, {total_km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_ideas],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_ideas.name()}")

if project.mapLayersByName("lines_ideas"):
    print("the project already has the layer lines_ideas: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_ideas", "lines_ideas", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_ideas did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_ideas, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

The lines that do not read at once:

| Line | What it does |
|---|---|
| `QgsFeatureRequest().setFilterRect(zone.extent())` | a query: only the features in the rectangle around the zone |
| `if len(in_rectangle) >= service_limit:` | did as many arrive as the service gives at most? Then the answer may have been cut |
| `feature.geometry().intersects(zone_geometry)` | does the line have points in common with the zone? |
| `lines_ideas.featureCount() != touching` | the clip gave a different number of features from the number of lines that have points in common with the zone |

## Running it

We save the IDEAS lines script and press **Run Script**:

```
ideas_asturias: 11138 features in the service, EPSG:25830
in the rectangle of zone_1km: 609 features, the limit of the service is 1000
lines_ideas: 381 features, EPSG:25830, 252.5 km
saved: lines.gpkg, layer lines_ideas
added to the project: lines_ideas, 381 features, EPSG:25830
```

`lines_ideas` has appeared in the list of layers. We give it a third colour.

```{figure} ../images/ch05-03-three-maps.png
:alt: The map of the QGIS project: the boundary of Lena, the 1 km zone and three lines layers in different colours, `lines_ideas` on top. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The map of the QGIS project: the boundary of Lena, the 1 km zone and three lines layers in different colours, `lines_ideas` on top. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

We run the script once more: everything is the same, the last line is different.

```
the project already has the layer lines_ideas: nothing to add
```

We save the project: **Project → Save**.

## Checking the result a second way

**We ask the service another way.** The same service has a second entrance, not WFS but a query page. It can answer with a single number: how many features meet a condition. We open this address in the browser:

```
https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6/query?where=1%3D1&returnCountOnly=true&f=json
```

```
{"count":11138}
```

11,138 lines in all, as the layer said. Now the same question for our rectangle. We already know its corners: `257859,4759479` and `282170,4788313`.

```
https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6/query?where=1%3D1&geometry=257859,4759479,282170,4788313&geometryType=esriGeometryEnvelope&inSR=25830&spatialRel=esriSpatialRelIntersects&returnCountOnly=true&f=json
```

```
{"count":609}
```

609: the same as our query from QGIS received. Two different entrances of the service give the same number.

**The three layers are in place.**

```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

A loop in the console ends as usual: after the last line we press **Enter** once more, on an empty line.

```python
for name in ["lines_btn", "lines_osm", "lines_ideas"]:
    layer = QgsVectorLayer(f"{lines_file}|layername={name}", name, "ogr")
    km = sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000
    print(f"{name}: {layer.featureCount()} features, {km:.1f} km")
```

```
lines_btn: 57 features, 221.8 km
lines_osm: 132 features, 231.0 km
lines_ideas: 381 features, 252.5 km
```

**With the mouse.** We right-click the layer `lines_ideas` and choose **Open Attribute Table**: the title of the window says 381 features, and the field `TIPO` has the same value everywhere.

## Recording it in the data register

We open the tool folder `linereach` in VS Code, the file `docs/DATA.md`. This source is not in the register yet, so we add four lines and update the version line. MTA05 in the first of them is the short name of the map, Mapa Topográfico de Asturias 1:5.000.

In the first table, "Sources", after the D3 row we add the D3b row. We write the licence as the service itself states it, and instead of `<date>` we put the day on which we read its description:

```markdown
| D3b | IDEAS, Principado de Asturias: power lines of the 1:5000 topographic map of Asturias (MTA05), flight of 2003 | overhead lines | IDEAS, WFS service "Servicios e Instalaciones", layer `Líneas_eléctricas` | CC BY 4.0, as the service itself states (`AccessConstraints` of its WFS capabilities: "CC BY 4.0 Principado de Asturias"; read on <date>) |
```

To the "Attribution" section we add a line:

```markdown
- D3b: `Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)`, linked to [asturias.es](https://www.asturias.es/)
```

To the "Conditions" section we add the D3b line:

```markdown
- **D3b.** Licence confirmed for this layer before the download for the tool. The service returns at most 1,000 features per request: the layer is read by the rectangle of the zone, and the number of features received is checked against that limit.
```

To the "Downloads" table, after the D3 row, we add the D3b row; instead of `<date>`, the day of the download:

```markdown
| D3b | IDEAS WFS, `ServiciosInstalaciones:Líneas_eléctricas`, read by the rectangle of the 1 km zone | flight of 2003 | <date> | 609 features in the rectangle, 381 inside the zone, EPSG:25830; the result is kept in `output/lines.gpkg` of the workspace, not in this folder |
```

At the top of the file we update the version line: `Version 0.5` and the date. Then the git working cycle:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/DATA.md
```

```bash
git commit -m "Data register: IDEAS 1:5000 lines, licence confirmed and layer read"
```

```bash
git push
```

## Did you know

The limit of a thousand features is not a fault of the service but its protection: without it, a single "give me everything" request could tie up the server for a long time. Many services have such a limit, each its own. What is bad is something else: in QGIS a layer with a cut-off list looks exactly like a complete one. That is why the number on the page of the layer, `MaxRecordCount`, is worth reading before the first request, not after a strange result.

## Programmer's secrets

**How many were promised, and how many arrived.** `featureCount()` says how many features are in the layer. `len(list(layer.getFeatures()))` says how many reached us. For a service these numbers may differ.

**Ask only for our own part.** A query by rectangle is faster, lighter for the service and, above all, fits within its limit.

**A round number in an answer is a reason to stop.** Exactly 1000, exactly 500, exactly 10,000 features almost always mean a limit, not data.

**A plausible result is not a correct one.** 200.4 km looked reasonable. The error was found not by intuition but by comparing two numbers.

**We read the licence at the source.** Not in someone else's article and not from memory, but in the description of the service itself, and we record when we read it.

## New terms

| Term | What it means |
|---|---|
| IDEAS | Infraestructura de Datos Espaciales de Asturias, the geodata service of the Principado de Asturias |
| MTA05 | the Mapa Topográfico de Asturias at 1:5000 |
| `MaxRecordCount` | the largest number of features a service gives per request |
| bounding box | a rectangle with sides along the coordinate axes into which a feature or layer fits |
| `restrictToRequestBBOX` | a part of the address of a WFS layer: ask the service only for the rectangle needed |
| `setFilterRect` | a selection by rectangle in a `QgsFeatureRequest` query |
| `intersects` | a method of a geometry: whether it has points in common with another geometry |
| `AccessConstraints` | the line in the service catalogue (`GetCapabilities`) with the conditions of access to the data |
| `numberMatched`, `numberReturned` | two numbers in the answer of a WFS service: how many features match the request and how many were returned |

## If something goes wrong

**`isValid()` answers `False`.** There is no internet, or the accents in the layer name are missing: `Lineas_electricas` instead of `Líneas_eléctricas`.

**214 lines and 200.4 km in the zone.** The layer address lacks `restrictToRequestBBOX='1'`: the service handed over the first thousand lines of all Asturias, and the clipping was done on them.

**`ValueError: the rectangle holds … features…`** – the rectangle of the zone holds a thousand lines or more, and the answer of the service may have been cut. For Lena this does not happen. For a large municipality the rectangle will have to be divided into parts.

**The service answers slowly or not at all.** The IDEAS services are sometimes unavailable. We try later: the result of the previous run lies in the lines file and no longer depends on the service.

**Accented letters are shown as odd symbols in the attribute table.** This is the display, not the data. We check with code: `first["TIPO"]` should answer `'Línea eléctrica'`.

## Your data

This layer exists only in Asturias. In another region of Spain, look for the geodata service of that region: many have a topographic map at 1:5000 or 1:10,000 with lines. Before taking a layer, read three things at the source: the licence, the year of the data and the limit of features per request. Then compare how many features were promised and how many arrived. If there is no regional map, the tool also works with two sources.

## Three questions to think about

1. Why did the first attempt give no error, although it lost a fifth of the lines?

:::{dropdown} Answer
From the point of view of the service everything went right: it was asked, and it handed over as many as it gives per request. From the point of view of QGIS too: it received features and clipped them. The service even wrote in its answer that it returned 1000 of 11,138, but QGIS did not show us that. Only someone who compares the number of features promised with the number that arrived can notice the loss.
:::

2. Why was there no such trap with the municipalities?

:::{dropdown} Answer
There are 78 of them, below the service limit of 1000 features. The request "give me the whole layer" fitted into one answer. The trap appears when a layer has more features than the service gives at a time.
:::

3. What does it mean if the rectangle holds exactly 1000 features?

:::{dropdown} Answer
That the answer cannot be trusted. There may have been exactly 1000 features, or there may have been more, and the service cut off the rest. The answer does not tell one from the other, so in this case the script stops.
:::

## Three exercises

1. How many kilometres of IDEAS lines lie inside the boundary of Lena itself, without the kilometre around it?

:::{dropdown} Answer
```python
saved = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
226.4
```

226.4 km. Inside the boundary BTN had 202.5 km, OpenStreetMap 205.1 km.
:::

2. How many lines of the layer `lines_ideas` are longer than 5 kilometres? Compare with OpenStreetMap, where there were 10 such lines.

:::{dropdown} Answer
```python
saved = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature.geometry().length() > 5000])
```

```
5
```

Five out of 381. There are three times as many lines as in OpenStreetMap, but half as many long ones: the 1:5000 map cuts lines into smaller pieces.
:::

3. The first attempt gave 200.4 km, the correct answer 252.5 km. What share of the length did the first attempt get? Print it with an f-string, with no decimal places.

:::{dropdown} Answer
```python
print(f"{200.4 / 252.5 * 100:.0f} %")
```

```
79 %
```

Four fifths. A fifth of the lines vanished without a single message.
:::

## Notes and sources

1. IDEAS, the service "Servicios e Instalaciones", layer 6 "Líneas eléctricas": description, year of the survey, `MaxRecordCount`. <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> (accessed 14.12.2026).
2. IDEAS, description of the WFS service "Servicios e Instalaciones" (GetCapabilities): data source MTA05; access conditions, the line `AccessConstraints`: "CC BY 4.0 Principado de Asturias". <https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer?service=WFS&request=GetCapabilities&version=2.0.0> (accessed 14.12.2026).
3. IDEAS, "Licencias y términos de uso": CC BY 4.0, the words "Origen de los datos: Administración del Principado de Asturias" and the date of the last update. <https://ideas.asturias.es/licencias-terminos-uso> (accessed 14.12.2026).
4. QGIS User Guide 4.4, "Working with OGC / ISO protocols", WFS: the setting "Only request features overlapping the view extent". <https://docs.qgis.org/4.4/en/docs/user_manual/working_with_ogc/ogc_client_support.html> (accessed 14.12.2026).
5. QGIS Python API 4.4, class `QgsFeatureRequest` (`setFilterRect`). <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> (accessed 14.12.2026).
6. The answers of the code and of the service were obtained by us on 14.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS).
7. LineReach study, registration on OSF (the record is dated 7 December 2026), analysis plan, section 11, the condition "IDEAS licence". <https://doi.org/10.17605/OSF.IO/2CF6X>
8. Open Geospatial Consortium, "OGC Web Feature Service 2.0 Interface Standard – With Corrigendum" (OGC 09-025r2), clauses 7.7.4.2 and 7.7.4.3: `numberMatched` and `numberReturned`. <https://docs.ogc.org/is/09-025r2/09-025r2.html> (accessed 27.12.2026).
