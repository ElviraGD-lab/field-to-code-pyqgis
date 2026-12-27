---
title: "BTN lines"
---

## Where we left off

We have the boundary of Lena and two zones around it, and they lie in a file on our own disk. But the frame is still empty: we have not yet seen a single power line. Without lines the tool has nothing to calculate.

The files and layers of the lesson. Four names are new, and that is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `zone_1km` | **1 km zone layer** | the boundary of Lena, widened by 1 km |
| `data/BTN_T_energia.gpkg` | **BTN file** | new: the downloaded IGN file, energy for all of Spain |
| `scripts/05_01_lines_btn.py` | **BTN lines script** | a new script: takes the lines from the BTN file, keeps those in the zone and saves them |
| `output/lines.gpkg` | **lines file** | a new result file: the lines in the zone, one layer per source |
| layer `lines_btn` | **BTN lines layer** | a new layer: the BTN lines in the 1 km zone |

## Preparation: the zone layers and a place for the data

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). The answers in this lesson are ours [5]. We ask which layers the project has:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names may be different. What matters is that `zone_1km` is there.

**If `zone_1km` is not in the list**, we open the zones script `scripts/04_04_zones.py` in the editor, press **Run Script** and save the project.

The workspace should have the folders `data` and `output`. Today a downloaded file will go into `data`.

## What we want to know

Where overhead power lines run in Lena and for a kilometre around it, and what voltage they are.

We will have several sources of lines, and today is the first: BTN, the topographic database of Spain kept by the Instituto Geográfico Nacional (IGN). We take it first because it has a specification with a stated accuracy, and every line has a recorded voltage class.

The task of the lesson breaks down into three questions:

1. What is in the downloaded file, and which layer we need.
2. How to keep, out of the lines of all Spain, only those in our zone.
3. How to make sure the result is in metres and correct.

The new code belongs to the QGIS layer: it works with layers and geometry.

The check of the lesson:
- `output` holds the lines file `lines.gpkg` with the layer `lines_btn`;
- the layer is in EPSG:25830, and no line goes outside the 1 km zone;
- the length of the lines inside the boundary of Lena matches the number recorded in the registration of the LineReach study.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| Power lines, all of Spain | BTN, IGN; distributed by CNIG | release of 26.06.2026 | EPSG:4258 | Centro de Descargas CNIG, we download it below |
| 1 km zone | the 1 km zone layer from the boundary file | our own file | EPSG:25830 | already in the QGIS project |

The licence of BTN is CC BY 4.0 [2]. We wrote the attribution into the data register in advance, with a blank for the date. Now the date is known:

```
BTN 2026 CC-BY 4.0 ign.es
```

Our result is no longer the data themselves but something made from them, so it carries a different attribution:

```
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
```

### Downloading the file

We open the BTN page of the Centro de Descargas in the browser: <https://centrodedescargas.cnig.es/CentroDescargas/btn> [2].

BTN is distributed in three ways: by theme for all of Spain, by province and by map sheet. We need one theme, energy:

- in the filter **Temática** we choose **Tema**, in the filter **Formato**, **GeoPackage**;
- in the list we find the row **BTN Tema - Energia**: GeoPackage, 37.73 MB, date 26/06/2026;
- we download this file. The site asks us to confirm that the request is made by a person.

The archive `BTN_T_Energia_gpkg.zip` is downloaded. We unpack it and put the file `BTN_T_energia.gpkg` into the folder `data` of the workspace. We call this file the **BTN file** until the end of the book.

We check from the console that the file is in place:

```python
btn_file = Path(QgsProject.instance().homePath()) / "data" / "BTN_T_energia.gpkg"
```

```python
btn_file.exists()
```

```
True
```

The attributions on the maps and tables of this lesson lead to the holders of the data: the BTN lines to the Instituto Geográfico Nacional, <https://www.ign.es/>; the boundary of Lena to the Administración del Principado de Asturias, <https://www.asturias.es/> (Unidades Administrativas service), and to the Instituto Geográfico Nacional (the municipal boundary lines themselves).

## The picture of the lesson: from all of Spain to our zone

```
BTN file                         one layer of it              our zone

7 layers, all Spain      ->      power lines          ->      lines inside zone_1km
EPSG:4258, degrees               18 505 features              EPSG:25830, metres

            choose the layer            reproject, then clip
```

Three steps:

1. **Choose the layer.** One GeoPackage file holds several layers. We need one.
2. **Reproject.** The lines are recorded in degrees, the zone in metres. We bring the lines into the coordinate reference system of the zone.
3. **Clip by the zone.** We keep only what is inside the 1 km zone.

Then building block by building block: what is in the file, the lines layer, the trap with degrees, reprojecting, clipping, what we got.

## Building block 1. What is in the file

The layers that make up a file are called sublayers in QGIS. Their list can be asked of the provider `ogr`, which reads files with vector data:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(btn_file))
```

The line is long, but it reads from left to right, dot by dot:

| Part | What it is |
|---|---|
| `QgsProviderRegistry.instance()` | the list of all QGIS providers |
| `.providerMetadata("ogr")` | from it, the information about the provider `ogr` |
| `.querySublayers(str(btn_file))` | a question to the provider: which layers are in this file? |

```python
len(sublayers)
```

```
7
```

Now the name and the geometry type of each sublayer. A loop in the console ends as usual: after the last line we press **Enter** once more, on an empty line.

```python
for sublayer in sublayers:
    print(sublayer.name(), "|", QgsWkbTypes.displayString(sublayer.wkbType()))
```

```
btn0716p_tor_alt_ten | PointZ
btn0710l_lin_elec | LineStringZ
btn0701l_con_comb | LineStringZ
btn0713s_cen_elec | PolygonZ
btn0719s_tra_elec | PolygonZ
btn0725p_antena | PointZ
btn0704p_ext_comb | PointZ
```

Seven layers. The names are built the same way; we take ours apart, `btn0710l_lin_elec`:

| Part | What it means |
|---|---|
| `btn` | the BTN database |
| `0710` | the number of the feature class in the BTN specification |
| `l` | line; in other layers `p` is a point, `s` an area |
| `lin_elec` | línea eléctrica, power line |

The BTN specification defines class 0710 like this: conductors on towers or poles that carry electricity. Underground sections are not entered in the database [1]. So everything in this layer is overhead lines. That is what we need.

The letter `Z` in the geometry type means that each point of a line also has a height recorded. We do not need it today.

## Building block 2. The lines layer

We open one layer from the file. The address of a layer in a GeoPackage is the address of the file, a vertical bar and `layername=` with the name of the layer:

```python
btn = QgsVectorLayer(f"{btn_file}|layername=btn0710l_lin_elec", "btn_spain", "ogr")
```

```python
btn.isValid(), btn.featureCount(), btn.crs().authid()
```

```
(True, 18505, 'EPSG:4258')
```

The layer opened, and it has 18,505 lines. The coordinate reference system is EPSG:4258. This is ETRS89 in geographic coordinates: longitude and latitude in degrees.

```python
btn.fields().names()
```

```
['id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta']
```

We need three fields: `id` – the number of the line, `tensi_0710` – the voltage class, `f_alta` – the date the line was entered in the database. We look at the first line:

```python
first = next(btn.getFeatures())
```

```python
first.attributes()
```

```
[23479576, None, '01', None, None, None, None, '2024/05/29', None]
```

The voltage is recorded not as a number but as the code `'01'`. What the codes mean is not said in the file itself. It is written in the BTN specification [1]:

| Code | Voltage class |
|---|---|
| `01` | below 100 kV |
| `02` | 100–150 kV |
| `03` | 220 kV |
| `04` | 400 kV |

We count how many lines there are of each class. The technique is familiar: a dictionary in which the key is the code and the value a counter.

```python
counts = {}
```

```python
for feature in btn.getFeatures():
    code = feature["tensi_0710"]
    counts[code] = counts.get(code, 0) + 1
```

```python
counts
```

```
{'01': 14533, '02': 2188, '03': 1231, '04': 553}
```

All 18,505 lines have one of the four codes: 14,533 + 2,188 + 1,231 + 553 = 18,505. There are no lines without a class.

## Building block 3. The trap: degrees

We ask for the length of the first line:

```python
first.geometry().length()
```

```
0.28252777196229567
```

A length of 0.28. But of what? The layer is in degrees, and `length()` honestly calculates in the units of the layer. The result is 0.28 degrees, and a degree of longitude and a degree of latitude are of different lengths on the ground. Such a number means nothing.

Whether a layer is in degrees can be checked directly:

```python
btn.crs().isGeographic()
```

```
True
```

Now the main thing. We try to clip the lines by the zone straight away, without thinking about coordinates. The clipping tool is called `native:clip`: `INPUT` – what we cut, `OVERLAY` – what we cut with [4].

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
wrong = processing.run("native:clip", {"INPUT": btn, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
wrong.featureCount(), wrong.crs().authid()
```

```
(57, 'EPSG:4258')
```

No error. The tool itself brought the zone into the coordinates of the lines and cut out 57 features. But the result stayed in degrees:

```python
sum(feature.geometry().length() for feature in wrong.getFeatures())
```

```
2.255701746892802
```

The sum is 2.26: these are degrees, not kilometres. Inside `sum(...)` stands the same notation with `for` that builds a list in square brackets. When it is the only thing passed to the function, the square brackets may be left out: `sum` receives the lengths one by one and adds them up without building the list.

**In short:** a layer in degrees gives no errors. It quietly gives lengths and distances that mean nothing.

Our tool measures the distance from a home to a line in metres. So the lines must lie in the same coordinate reference system as everything else: EPSG:25830.

## Building block 4. Reprojecting

Converting a layer from one coordinate reference system to another is done by the tool `native:reprojectlayer` [4]. Three fields are needed: `INPUT` – the layer, `TARGET_CRS` – where to convert to, `OUTPUT` – where to write.

```python
btn_utm = processing.run("native:reprojectlayer", {"INPUT": btn, "TARGET_CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
btn_utm.featureCount(), btn_utm.crs().authid()
```

```
(18505, 'EPSG:25830')
```

The same number of lines, a new coordinate reference system. The same first line:

```python
next(btn_utm.getFeatures()).geometry().length()
```

```
28095.85139097405
```

28,096 metres, 28 kilometres. Now the number makes sense.

| | Before reprojecting | After |
|---|---|---|
| coordinate reference system | EPSG:4258, degrees | EPSG:25830, metres |
| length of the first line | 0.2825 | 28,095.9 m |
| lines in the layer | 18,505 | 18,505 |

The lines themselves have not moved on the ground. Both systems stand on the same basis, ETRS89, and only the way of recording the same place changes: as angles, or as metres on a plane.

## Building block 5. Clipping by the zone

Now we clip the right layer:

```python
lines_btn = processing.run("native:clip", {"INPUT": btn_utm, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_btn.featureCount(), lines_btn.crs().authid(), QgsWkbTypes.displayString(lines_btn.wkbType())
```

```
(57, 'EPSG:25830', 'MultiLineStringZ')
```

57 features in metres. The type has become `MultiLineStringZ`: a line that the edge of the zone has cut into several pieces stays one feature made of several parts.

```python
sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```
221.84793353212825
```

There are 221.8 km of lines in the zone.

**Clip or select?** There is a similar tool, `native:extractbylocation`: it does not cut, but selects, whole, the features that have points in common with the zone [4]. We compare:

```python
touching = processing.run("native:extractbylocation", {"INPUT": btn_utm, "PREDICATE": [0], "INTERSECT": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

`PREDICATE: [0]` means "intersects": the feature and the zone have at least one point in common.

```python
touching.featureCount()
```

```
57
```

```python
sum(feature.geometry().length() for feature in touching.getFeatures()) / 1000
```

```
460.54208510377737
```

| | Select (`extractbylocation`) | Clip (`clip`) |
|---|---|---|
| features | 57 | 57 |
| length | 460.5 km | 221.8 km |
| what happens to a line that leaves the zone | it stays whole | only the piece inside stays |

The lines are the same, but when selected they stretch far beyond the zone: a 400 kV line does not end at the boundary of the municipality. More than half the length lies outside. We need the length of the lines in the zone, so we take the clip.

We give the layer a name:

```python
lines_btn.setName("lines_btn")
```

We call this layer the **BTN lines layer** until the end of the book.

## Building block 6. What we got

The length by voltage class. The same dictionary technique, only now we add up kilometres instead of ones:

```python
length_km = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    length_km[code] = length_km.get(code, 0) + feature.geometry().length() / 1000
```

```python
{code: round(km, 1) for code, km in sorted(length_km.items())}
```

```
{'01': 126.9, '02': 4.8, '03': 32.0, '04': 58.1}
```

Curly brackets with a "key: value" pair and the word `for` inside build a new dictionary, just as square brackets build a list: for each pair from `length_km`, in order of the codes, the code stays as the key and the kilometres are rounded to one decimal place.

| Class | Length in the zone |
|---|---|
| below 100 kV | 126.9 km |
| 100–150 kV | 4.8 km |
| 220 kV | 32.0 km |
| 400 kV | 58.1 km |
| total | 221.8 km |

More than half are lines below 100 kV. But there are also many lines of the highest class: 400 kV transmission lines run through Lena.

And the date of the data. The file was released in June 2026, but each line was entered in the database on its own day:

```python
sorted({feature["f_alta"] for feature in lines_btn.getFeatures()})
```

```
['2016/10/26', '2021/10/08', '2025/09/10']
```

Curly brackets collect a set: each value once. Our 57 lines have only three dates, from 2016 to 2025. This is worth remembering: "the 2026 release" does not mean that every line was checked in 2026.

## Into the script file

We put everything together in the BTN lines script. What is new in it compared with the console:

- **The voltage codes are a dictionary**, `voltage_classes`: code → class. It is needed both for printing and for checking: if the data contain a code that the BTN specification does not list, the script stops.
- **The checks of the result are in the script itself:** there are lines, the coordinate reference system is the right one, no line goes outside the zone.
- **The result goes into a new file**, `output/lines.gpkg`. The lines of other sources will later go into the same file, each source as its own layer.
- **The QGIS names are imported explicitly:** the line `from qgis.core import QgsProject, QgsVectorLayer`. The console imports them by itself, but a script in which the imports are written out does not depend on what has been imported beforehand.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` of the workspace under the name `05_01_lines_btn.py`. This is the **BTN lines script**, and that is what we will call it until the end of the book.

```python
# Power lines of the BTN inside the 1 km zone, saved to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: BTN 2026 CC-BY 4.0 ign.es (theme Energia, release of 26 June 2026).
# Result: Obra derivada de BTN 2026 CC-BY 4.0 ign.es

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
btn_layer_name = "btn0710l_lin_elec"     # BTN entity 0710L: power lines
voltage_field = "tensi_0710"             # voltage class of a line, a code
voltage_classes = {"01": "< 100 kV", "02": "100-150 kV", "03": "220 kV", "04": "400 kV"}   # BTN specification
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
btn_file = Path(project.homePath()) / "data" / "BTN_T_energia.gpkg"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")

# Check the input
if not btn_file.exists():
    raise ValueError(f"no file {btn_file}: download the BTN theme Energia and unpack it into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
btn = QgsVectorLayer(f"{btn_file}|layername={btn_layer_name}", "btn_spain", "ogr")
if not btn.isValid():
    raise ValueError(f"the layer {btn_layer_name} did not open from {btn_file.name}")
if voltage_field not in btn.fields().names():
    raise ValueError(f"{btn_layer_name}: no field {voltage_field}, the fields are {btn.fields().names()}")
print(f"{btn.name()}: {btn.featureCount()} features, {btn.crs().authid()}")

# Select
btn_utm = processing.run("native:reprojectlayer", {
    "INPUT": btn,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn = processing.run("native:clip", {
    "INPUT": btn_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn.setName("lines_btn")

# Calculate
length_km = {}                           # voltage code -> length of the lines in kilometres
for feature in lines_btn.getFeatures():
    code = feature[voltage_field]
    length_km[code] = length_km.get(code, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_btn.featureCount() == 0:
    raise ValueError("no BTN line inside zone_1km")
if lines_btn.crs().authid() != target_crs:
    raise ValueError(f"lines_btn is in {lines_btn.crs().authid()}, expected {target_crs}")
unknown_codes = [code for code in length_km if code not in voltage_classes]
if unknown_codes:
    raise ValueError(f"voltage codes that the specification does not list: {unknown_codes}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_btn.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['id']} goes outside zone_1km")
print(f"lines_btn: {lines_btn.featureCount()} features, {lines_btn.crs().authid()}, {total_km:.1f} km")
for code, km in sorted(length_km.items()):
    print(f"  {code} ({voltage_classes[code]}): {km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_btn],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_btn.name()}")

if project.mapLayersByName("lines_btn"):
    print("the project already has the layer lines_btn: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_btn", "lines_btn", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_btn did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_btn, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

The lines that do not read at once:

| Line | What it does |
|---|---|
| `from qgis.core import QgsProject, QgsVectorLayer` | imports from the module `qgis.core` the two names the script uses |
| `"TARGET_CRS": target_crs` | the coordinate reference system is written once, in the settings at the top, and used in three places |
| `[code for code in length_km if code not in voltage_classes]` | the list of codes that are not in the dictionary of classes; if it is not empty, the script stops |
| `.buffer(0.01, 5)` | the zone widened by 1 cm: the end of a clipped line lies exactly on the edge of the zone, and rounding may put it outside by fractions of a millimetre |
| `zone_with_tolerance.contains(feature.geometry())` | is the line entirely inside the zone? |
| `voltage_classes[code]` | we take the name of the class by its code, for printing |

## Running it

We save the BTN lines script and press **Run Script**:

```
btn_spain: 18505 features, EPSG:4258
lines_btn: 57 features, EPSG:25830, 221.8 km
  01 (< 100 kV): 126.9 km
  02 (100-150 kV): 4.8 km
  03 (220 kV): 32.0 km
  04 (400 kV): 58.1 km
saved: lines.gpkg, layer lines_btn
added to the project: lines_btn, 57 features, EPSG:25830
```

`lines_btn` has appeared in the list of layers, and on the map the lines inside the zone.

```{figure} ../images/ch05-01-lines-btn.png
:alt: The map of the QGIS project: the boundary of Lena, the 1 km zone around it, the 20 km zone and the lines of the layer `lines_btn` on top. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The map of the QGIS project: the boundary of Lena, the 1 km zone around it, the 20 km zone and the lines of the layer `lines_btn` on top. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

We run the script once more: the first seven lines are the same, the last is different.

```
the project already has the layer lines_btn: nothing to add
```

We save the project: **Project → Save**.

## Checking the result a second way

**The number from the registration.** The LineReach study is our study built on this tool. Its plan was registered before the data for the calculation were downloaded, and the plan records what was known in advance: the length of the BTN lines in Lena is 202.5 km [3]. This number is inside the boundary of the municipality, without the kilometre around it. We calculate the same from our layer: of each line we take only the part inside the boundary.

```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
202.5
```

202.5 km: it matches. The method `intersection` returns the common part of two geometries, here the piece of a line inside the boundary.

**The length on the ellipsoid.** We calculated the length on the UTM plane. On the ellipsoid:

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(saved.crs(), QgsProject.instance().transformContext())
```

```python
distance_area.setEllipsoid(saved.crs().ellipsoidAcronym())
```

```
True
```

We calculated the area on the ellipsoid with the method `measureArea`. For length the same object has the method `measureLength`: the length of a geometry on the ellipsoid, in metres [6].

```python
round(sum(distance_area.measureLength(feature.geometry()) for feature in saved.getFeatures()) / 1000, 2)
```

```
221.79
```

On the ellipsoid 221.79 km, on the plane 221.85 km. The difference is a few tens of metres in 222 kilometres: that is the stretching of the UTM projection in Lena.

**With the mouse.** We right-click the layer `lines_btn` and choose **Open Attribute Table**: the title of the window says 57 features, and the field `tensi_0710` holds only the codes from `01` to `04`.

```{figure} ../images/ch05-01-attribute-table.png
:alt: The attribute table of the layer `lines_btn`: the window title shows 57 features, the field `tensi_0710` holds the codes of the voltage classes. Obra derivada de BTN 2026 CC-BY 4.0 ign.es
:width: 80%

The attribute table of the layer `lines_btn`: the window title shows 57 features, the field `tensi_0710` holds the codes of the voltage classes. Obra derivada de BTN 2026 CC-BY 4.0 ign.es.
```

## Recording the download in the data register

We open the tool folder `linereach` in VS Code, the file `docs/DATA.md`. In the "Downloads" table we replace the D3 row; instead of `<date>` we write the day of the download:

```markdown
| D3 | CNIG Download Centre, BTN theme "Energia": file `BTN_T_energia.gpkg`, layer `btn0710l_lin_elec` | release of 26 June 2026 | <date> | 18,505 lines for all Spain, EPSG:4258; kept in `data/` of the workspace, not in this folder |
```

In the "Attribution" section, in the D3 line, we replace `<date>` with `2026` in both formulas. At the top of the file we update the version line: `Version 0.3` and the date.

The tool folder is now a repository, so we record the change in the history. In the VS Code terminal:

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
git commit -m "Data register: BTN lines downloaded"
```

```bash
git push
```

## Did you know

The BTN specification states the positional accuracy of clearly identifiable points: a root mean square error of 3 m, a maximum of 5 m [1]; for lines, above all in forest, the error is probably larger. This is where our first distance band, from 0 to 10 metres, comes from: it is twice the maximum error. A home that stands 8 metres from a line on the map may on the ground stand 3 metres away, or 13. This source cannot say anything more precise, and we do not pretend it can.

## Programmer's secrets

**The first question to a new layer is `crs().authid()`.** Before any length, distance or buffer.

**Degrees do not make mistakes out loud.** A length of 0.28 and a sum of 2.26 are numbers like any others. We check the meaning ourselves: what order of magnitude should the answer be?

**First bring everything into one coordinate reference system, then calculate.** All the layers of the tool are in EPSG:25830.

**Clip and select are different questions.** "What lies inside?" is a clip. "What intersects the zone?" is a selection. The number of features may coincide; the length will not.

**We decode codes by the specification of the source.** And we check that the data contain no codes that the specification does not list.

## New terms

| Term | What it means |
|---|---|
| BTN | Base Topográfica Nacional, the topographic database of Spain; kept by IGN, distributed by CNIG |
| sublayer | one of the layers inside a file |
| `querySublayers` | a question to a provider: which layers are in the file |
| EPSG:4258 | ETRS89 in geographic coordinates, degrees |
| `isGeographic()` | whether a coordinate reference system is in degrees |
| reproject | record the same places in another coordinate reference system |
| `native:reprojectlayer` | a Processing tool: reproject a layer |
| clip | keep only the parts of features inside another layer |
| `native:clip` | a Processing tool: clip |
| `native:extractbylocation` | a Processing tool: select features by location, whole |
| MultiLineString | a line made of several parts, as one feature |
| `intersection` | a method of a geometry: the common part of two geometries |
| `measureLength` | a method of `QgsDistanceArea`: the length of a geometry on the ellipsoid |

## If something goes wrong

**`btn_file.exists()` answers `False`.** The file is not in `data` of the workspace, has not been unpacked from the archive, or has another name. We compare the name letter for letter: `BTN_T_energia.gpkg`.

**The layer did not open (`isValid()` answers `False`).** A typo in the layer name after `layername=`. We take the names from the list of sublayers.

**The result is in degrees.** The original layer `btn` was clipped instead of `btn_utm`. There is no error, but `crs().authid()` answers `'EPSG:4258'`, and the length is a number around 2. In the script the check of the coordinate reference system catches this.

**`TARGET_CRS` is forgotten.** The tool does not stop, but takes the default value, EPSG:4326: the layer is in degrees again. We check `crs().authid()` after reprojecting.

**`ValueError: the project has no layer zone_1km…`** – first the zones script, then save the project.

**A very large length, about 460 km.** A selection was taken instead of a clip: the lines were counted whole, together with the parts far outside the zone.

**Reprojecting takes a few seconds.** This is normal: the tool recalculates all 18,505 lines of Spain.

## Your data

The BTN file covers all of Spain, so for another municipality in Spain the BTN lines script does not change at all: only the zone changes, and the zones script builds it from the code of the municipality. Look at three numbers: how many features there are in the zone, what the length is by class, and which dates stand in `f_alta`. If there are no lines in the zone, the script stops: check on the map whether there really are no lines. Another country needs its own source, with its own field names and its own table of codes.

## Three questions to think about

1. Why did clipping the original layer give no error, although the lines were in degrees and the zone in metres?

:::{dropdown} Answer
The tool itself brought the zone into the coordinate reference system of the lines and cut out the right features: there are 57 of them too. But the result stayed in the coordinate reference system of the input layer, in degrees, and the lengths in it are meaningless. So we reproject the lines first, and after every step ask for `crs().authid()`.
:::

2. How do 221.8 km, 460.5 km and 202.5 km differ?

:::{dropdown} Answer
221.8 km is the lines inside the 1 km zone, clipped at its edge. 460.5 km is the same 57 lines whole, together with the parts outside the zone. 202.5 km is the parts of the lines inside the boundary of Lena itself, without the kilometre around it.
:::

3. The file was released in 2026. Why can we not say that the lines are shown as they were in 2026?

:::{dropdown} Answer
Each line has its own date of entry in the database, the field `f_alta`. For the lines of our zone these dates are 2016, 2021 and 2025. The year of release says when the file was put together, not when each line was checked.
:::

## Three exercises

1. How many lines of class 400 kV are there in the BTN lines layer, and what is the length of the longest line of the layer?

:::{dropdown} Answer
```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature["tensi_0710"] == "04"])
```

```
5
```

```python
lengths = {}
```

```python
for feature in saved.getFeatures():
    lengths[feature["id"]] = feature.geometry().length() / 1000
```

```python
longest = max(lengths, key=lengths.get)
```

```python
longest, round(lengths[longest], 1)
```

```
(226447024, 31.1)
```

Five lines of class 400 kV. The longest line of the layer is number 226447024, 31.1 km inside the zone. `max(lengths, key=lengths.get)` finds the dictionary key with the largest value.
:::

2. Which layers are in the lines file `output/lines.gpkg`? Ask in the same way as we looked into the BTN file.

:::{dropdown} Answer
```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(lines_file))
```

```python
[sublayer.name() for sublayer in sublayers]
```

```
['lines_btn']
```

One layer so far. The lines of other sources will go into the same file.
:::

3. The 1 km zone is built around the boundary. Check with a number that the length of the lines in the zone is larger than the length of the lines inside the boundary, and find how many kilometres of lines lie in the ring between the boundary and the edge of the zone.

:::{dropdown} Answer
```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
in_zone_km = sum(feature.geometry().length() for feature in saved.getFeatures()) / 1000
```

```python
in_boundary_km = sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000
```

```python
in_zone_km > in_boundary_km, round(in_zone_km - in_boundary_km, 1)
```

```
(True, 19.4)
```

We calculate both lengths from the layer: the whole length of the lines in the zone and the length of the parts inside the boundary. The first value in the answer is `True`: there are more lines in the zone than inside the boundary. The second is the difference: in the ring 1 km wide around Lena lie 19.4 km of BTN lines. These lines stand outside the boundary of the municipality, but may turn out to be closer to a home near the boundary than any line inside. That is what the zone was built for.
:::

## Notes and sources

1. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones": section 4.1, positional accuracy of clearly identifiable points, pp. 4–5; class 0710 L "Línea eléctrica", the codes of the field `TENSI_0710` and the rule on underground sections, pp. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 13.12.2026).
2. Centro de Descargas del CNIG, BTN: themes, formats, licence. <https://centrodedescargas.cnig.es/CentroDescargas/btn> (accessed 14.12.2026).
3. LineReach study, registration on OSF (the record is dated 7 December 2026), analysis plan, section 10 "Prior knowledge of the data". <https://doi.org/10.17605/OSF.IO/2CF6X>
4. QGIS User Guide 4.4, Processing algorithms: Reproject layer, Clip, Extract by location. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorselection.html> (accessed 14.12.2026).
5. The answers of the code were obtained by us on 14.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS), on the BTN file of the release of 26.06.2026, downloaded the same day. The cells added later were run in the same place on 27.12.2026.
6. QGIS Python API 4.4, class `QgsDistanceArea` (`measureLength`). <https://qgis.org/pyqgis/4.4/core/QgsDistanceArea.html> (accessed 27.12.2026).
