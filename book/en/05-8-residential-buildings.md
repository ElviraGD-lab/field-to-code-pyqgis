---
title: "Residential buildings from the cadastre"
---

## Where we left off

We have the Lena boundary, two zones around it and three maps of lines in the 1 km zone: BTN, OpenStreetMap and IDEAS. The maps have been compared with each other, by voltage class too. But the tool's question is this: which residential buildings are close to the lines. The lines we have; buildings, not a single one yet.

The rule by which the tool recognises a residential building has been written in the specification for a long time. We take the buildings from the cadastre, and a building counts as residential if its `currentUse` field (current use) holds `1_residential`. Buildings with the field empty are not taken. We count not buildings but dwellings, that is, flats and houses: the cadastre records their number for every building. Back then we also agreed that the rule has a cost. There are dwellings in buildings with another current use too, for example a flat above a shop. Our rule will not see those dwellings, and how many there are we will only learn from the data itself. Today the cadastre data arrives, and we will count it.

Files and layers of the lesson. Four names are new, and this is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `boundary` | **boundary layer** | the Lena boundary, from the boundaries file `output/boundary.gpkg` |
| `data/A.ES.SDGC.BU.33033.zip` | **cadastre archive** | new: the downloaded ZIP archive with the buildings of Lena, exactly as the cadastre distributes it |
| `scripts/05_08_buildings.py` | **buildings script** | new script: takes the buildings from the cadastre archive, keeps the residential ones and saves them |
| `output/buildings.gpkg` | **buildings file** | new results file |
| layer `residential_buildings` | **residential buildings layer** | new layer: the residential buildings of Lena with their number of dwellings |

In the tool folder `linereach` two documents change today: the data register `docs/DATA.md` and the assumptions `docs/ASSUMPTIONS.md`.

## Preparation: the boundary layer and a place for the cadastre archive

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names may differ. Today we need `boundary`.

**If `boundary` is not in the list**, we open the zones script `scripts/04_04_zones.py` in the editor, press **Run Script** and save the project.

The cadastre archive will go into the `data` folder of the workspace, where the BTN file and the OpenStreetMap file already are.

## What we want to know

How many residential buildings and how many dwellings Lena has under our rule, how many dwellings the rule loses, and whether all the cadastre buildings of Lena lie inside our boundary.

The picture of the lesson, in three steps:

```
cadastre archive (ZIP)          layer of buildings              residential buildings

3 GML files, as published  ->   5155 buildings, every use  ->   currentUse = '1_residential'
                                currentUse, dwellings            dwellings kept
           open inside the ZIP            count by use, check the rule
```

1. **Open.** The cadastre archive is a ZIP with several files. We need one of them, and it can be opened straight inside the ZIP.
2. **Count.** How many buildings there are of each use and how many dwellings they hold. This shows at once what our rule takes and what it loses.
3. **Check against the boundary.** The buildings come from the cadastre, and the boundary from another source. We will see where they disagree.

The new code belongs to the QGIS layer: it works with a layer, its fields and its geometry. The core does not change today.

The check of the lesson: the number of residential buildings in the saved layer and their number of dwellings match what was counted over all buildings, and the buildings, added up over all uses, give the number of buildings in the whole file.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| Buildings of Lena: outline, use, number of dwellings | Dirección General del Catastro, INSPIRE Buildings dataset | release of 21.08.2026 | EPSG:25830 | cadastre download service; we download it below |
| Lena boundary | boundary layer from the boundaries file | our file | EPSG:25830 | already in the QGIS project |

The cadastre's conditions are in the data register. Three matter to us: the results may be shown, the original files may not be redistributed in any form, and our result may not be called "información catastral" [2]. The licence itself does not require attribution, but the ATOM feed states a condition for every dataset: the Dirección General del Catastro is to be mentioned as author and owner of the information [10]. So we cite the source in a way that makes clear this is our result made from cadastre data:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
```

### Downloading the cadastre archive

The cadastre distributes the buildings under the INSPIRE standard through a download service. Each archive is one municipality, and the lists of archives are grouped by territorial office of the cadastre [1]. A list is an ATOM feed, an ordinary XML file: in it each municipality has a name, a date and the address of its ZIP archive.

The feed of office 33 (Oviedo), which includes Lena, is at:

<https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml>

The number `33` in the address is the office number; for the Oviedo office it is the same as the province number. We open this address in the browser. The browser shows text with tags in angle brackets: that is what XML looks like. We search it for Lena (**Cmd+F** on macOS, **Ctrl+F** on Windows and Linux) by the code `33033`. For Lena, the code in the cadastre feed is the same as the INE code we used to find its boundary. That is not always so: Oviedo (INE code 33044) appears in the feed as `33900-OVIEDO` [10].

Lena has three lines in the feed that we need:

| Tag | What it holds | For Lena |
|---|---|---|
| `<title>` | the code and name of the municipality | `33033-LENA buildings` |
| `<link ... href="...">` | the address of the ZIP archive | `https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/33/33033-LENA/A.ES.SDGC.BU.33033.zip` |
| `<updated>` | the release date of the data | `2026-08-21T00:00:00Z` |

The date in `<updated>` is the data version we will record in the register: 21 August 2026. We copy the ZIP address from `href`, without the quotation marks, paste it into the browser's address bar and press **Enter**. The file `A.ES.SDGC.BU.33033.zip` downloads.

**The ZIP is not unpacked.** We put it as it is into the `data` folder of the workspace. We call this file the **cadastre archive** until the end of the book.

**macOS, Safari:** Safari may unpack the ZIP by itself straight after downloading if **Open "safe" files after downloading** is ticked in **Safari → Settings → General**. Then the downloads folder will hold a folder instead of the ZIP. We untick that box and download the file again. In Chrome and Firefox the ZIP stays a ZIP.

From the console we check that the cadastre archive is in place:

```python
cadastre_file = Path(QgsProject.instance().homePath()) / "data" / "A.ES.SDGC.BU.33033.zip"
```

```python
cadastre_file.exists()
```

```
True
```

And its size in bytes:

```python
cadastre_file.stat().st_size
```

```
1746160
```

`stat()` asks the system for the file's details, and `st_size` is the size recorded in them. About 1.7 MB.

## Building block 1. What is in the cadastre archive

Normally a ZIP is unpacked first and the files are opened afterwards. But QGIS reads files with the GDAL library, and GDAL can look inside a ZIP without unpacking it. For that, the prefix `/vsizip/` is put in front of the ZIP path [3]:

```
/vsizip/ + path to the ZIP + / + file inside the ZIP
```

`vsi` is virtual system interface, GDAL's "virtual file system", and `zip` is the archive type. For GDAL the ZIP becomes a folder, and the files in it become ordinary files.

Why does this help us? The cadastre archive stays exactly as the cadastre distributed it. We have no second, unpacked copy which a month later nobody can say where it came from or whether it was touched. And with the register, anyone can download the same ZIP from the cadastre and open it with the same path.

We ask the `ogr` provider which layers the cadastre archive holds. It is the same question as for any file with several layers, only the path starts with `/vsizip/`:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(f"/vsizip/{cadastre_file}")
```

| Part | What it is |
|---|---|
| `QgsProviderRegistry.instance()` | the list of all QGIS providers |
| `.providerMetadata("ogr")` | from it, the details of the `ogr` provider, which reads files with vector data |
| `.querySublayers(...)` | the question to the provider: which layers are at this path? |
| `f"/vsizip/{cadastre_file}"` | an f-string: the prefix `/vsizip/` followed by the path of the cadastre archive |

We print the names:

```python
for sublayer in sublayers:
    print(sublayer.name())
```

```
A.ES.SDGC.BU.33033.building.gml
A.ES.SDGC.BU.33033.buildingpart.gml
A.ES.SDGC.BU.33033.otherconstruction.gml
```

Three GML files. GML is XML for geographic data: every feature is written as text, with its outline and its fields. The names are built the same way:

| Part | What it means |
|---|---|
| `A` | the file type of the download service |
| `ES.SDGC` | Spain (ES) and the cadastre: SDGC is Spanish Directorate General for Cadastre, the English name of the Dirección General del Catastro in the description of its INSPIRE datasets [11] |
| `BU` | Buildings, the INSPIRE theme "buildings" |
| `33033` | the municipality code |
| `building` / `buildingpart` / `otherconstruction` | what the file holds |

`building` holds the buildings themselves, one record per building, with the use and the number of dwellings. `buildingpart` holds the parts of buildings: a building may have parts with different numbers of floors, and each is recorded separately. `otherconstruction` holds structures that are not buildings, for example open-air swimming pools. We need the first file, `building`.

The ZIP has a fourth file too, `A.ES.SDGC.BU.MD.33033.xml`, with the description of the dataset (MD, metadata). It has no layers, so it is not in the list.

**In short:** `/vsizip/` opens a file inside a ZIP without unpacking it; the buildings are in the `building` file.

## Building block 2. The buildings layer

We open the `building` file from the cadastre archive as a layer. The path is the same, with `/vsizip/`, only after the ZIP we add the name of the file inside it:

```python
buildings = QgsVectorLayer(f"/vsizip/{cadastre_file}/A.ES.SDGC.BU.33033.building.gml", "buildings", "ogr")
```

`QgsVectorLayer` is Qgs (QGIS) + Vector + Layer, a vector layer. Three arguments: where the data are, what we call the layer and which provider reads it.

The first three questions to a new layer are whether it opened, how many features it has and which coordinate reference system it is in:

```python
buildings.isValid(), buildings.featureCount(), buildings.crs().authid()
```

```
(True, 5155, 'EPSG:25830')
```

5,155 buildings of every kind, and the coordinate reference system is the same as our boundary's: EPSG:25830, ETRS89 / UTM zone 30N, in metres.

The fields of the layer:

```python
buildings.fields().names()
```

```
['gml_id', 'lowerCorner', 'upperCorner', 'beginLifespanVersion', 'conditionOfConstruction', 'beginning', 'end', 'endLifespanVersion', 'informationSystem', 'reference', 'localId', 'namespace', 'horizontalGeometryEstimatedAccuracy', 'horizontalGeometryEstimatedAccuracy_uom', 'horizontalGeometryReference', 'referenceGeometry', 'currentUse', 'numberOfBuildingUnits', 'numberOfDwellings', 'numberOfFloorsAboveGround', 'documentLink', 'format', 'sourceStatus', 'officialAreaReference', 'value', 'value_uom']
```

There are 26 fields, and we need almost none of them. The tool needs three:

| Field | What it holds |
|---|---|
| `localId` | the cadastral reference of the building; with it the building can be found |
| `currentUse` | the current use of the building |
| `numberOfDwellings` | the number of dwellings in the building |

One more field will help us understand what we see: `conditionOfConstruction`, the condition of the construction.

We look at three of these fields for the first building of the layer. The cadastral reference we do not print: it locates a specific building, and we do not show data about specific buildings in the book. `getFeatures()` hands over the buildings one by one, and `next` takes the first:

```python
first = next(buildings.getFeatures())
```

```python
first["currentUse"], first["numberOfDwellings"], first["conditionOfConstruction"]
```

```
('1_residential', 2, 'functional')
```

A residential building with two dwellings, in working condition (`functional`). The number of dwellings arrived as a number, not as text: we can count with it straight away.

**In short:** 5,155 buildings in EPSG:25830; we need the fields `localId`, `currentUse` and `numberOfDwellings`.

## Building block 3. How many buildings of each use

Before selecting the residential buildings, we look at the whole `currentUse` field. Selecting blindly is dangerous: if the value were written, say, as `residential` without the number, the rule would find not a single building, and there would be no error.

We count with a dictionary: the key is the field value, and the dictionary value is the number of buildings. First an empty dictionary:

```python
buildings_by_use = {}
```

Then we go through all the buildings. It is one cell of three lines; after the last line we press **Enter** once more, on an empty line:

```python
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    buildings_by_use[use] = buildings_by_use.get(use, 0) + 1
```

| Line | What it does |
|---|---|
| `for feature in buildings.getFeatures():` | we take the buildings one by one |
| `use = feature["currentUse"]` | the field value of this building |
| `buildings_by_use.get(use, 0)` | how many of these we have counted so far; if none, the dictionary answers `0` |
| `... + 1` | we add this building and store the result again under the same key |

```python
buildings_by_use
```

```
{'1_residential': 4183, '3_industrial': 485, '4_3_publicServices': 110, None: 256, '4_2_retail': 61, '2_agriculture': 56, '4_1_office': 4}
```

Six field values, exactly the six the cadastre describes [4]:

| Value | What it means | Buildings in Lena |
|---|---|---|
| `1_residential` | residential | 4,183 |
| `2_agriculture` | agricultural | 56 |
| `3_industrial` | industrial | 485 |
| `4_1_office` | offices | 4 |
| `4_2_retail` | retail | 61 |
| `4_3_publicServices` | public services | 110 |
| `None` | field not filled in | 256 |

`None` is not a seventh value but the empty field: 256 buildings have no use recorded. The value `1_residential` is written exactly as it appears in our rule.

Did every building fall into some row?

```python
sum(buildings_by_use.values())
```

```
5155
```

Yes: 5,155, as many as the layer holds.

**In short:** 4,183 residential buildings out of 5,155; 256 buildings have no use recorded.

## Building block 4. Dwellings and the cost of the rule

Now the same again, but instead of one we add the building's number of dwellings. An empty dictionary:

```python
dwellings_by_use = {}
```

The pass over the buildings, one cell:

```python
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    dwellings_by_use[use] = dwellings_by_use.get(use, 0) + feature["numberOfDwellings"]
```

The difference from the previous loop is only at the end of the third line: `+ feature["numberOfDwellings"]` instead of `+ 1`.

```python
dwellings_by_use
```

```
{'1_residential': 8196, '3_industrial': 0, '4_3_publicServices': 0, None: 4, '4_2_retail': 15, '2_agriculture': 4, '4_1_office': 0}
```

The residential buildings hold 8,196 dwellings. But there are dwellings in other rows too: 15 in retail buildings, 4 in agricultural ones and 4 in buildings with no use recorded. These are exactly the ones our rule does not see.

How many dwellings the file has in total:

```python
all_dwellings = sum(dwellings_by_use.values())
```

```python
all_dwellings
```

```
8219
```

How many the rule loses:

```python
all_dwellings - dwellings_by_use["1_residential"]
```

```
23
```

And what share that is, as a percentage:

```python
round((all_dwellings - dwellings_by_use["1_residential"]) / all_dwellings * 100, 2)
```

```
0.28
```

In how many buildings are those 23 dwellings? A condition in two parts: the use is not residential and there are more than zero dwellings. `!=` means "not equal to", and `and` means "both":

```python
len([f for f in buildings.getFeatures() if f["currentUse"] != "1_residential" and f["numberOfDwellings"] > 0])
```

```
12
```

This is the cost of our rule in Lena: 23 dwellings in 12 buildings, 0.28% of all dwellings. That is fewer than three dwellings in a thousand. The rule is simple, easy to check and to explain, and it costs little. We keep it. But if in another area the share turns out large, the rule will have to be reviewed, so the script will print it on every run.

Two more questions about the number of dwellings remain.

**Residential buildings without dwellings.** Can a residential building have zero dwellings?

```python
len([f for f in buildings.getFeatures() if f["currentUse"] == "1_residential" and f["numberOfDwellings"] == 0])
```

```
137
```

137 buildings. Why the cadastre recorded them this way cannot be seen from the data, and we will not guess. What to do with them we decided in advance, before the download, in the plan of the LineReach study: such a building stays in the residential buildings layer, contributes zero dwellings, and the number of such buildings is given in the report [5]. A building without dwellings does not affect the number of dwellings near the lines, but removing it silently would hide information about the data.

**The dwellings field empty.** Are there buildings where the number of dwellings is not recorded at all, that is, `None`?

```python
len([f for f in buildings.getFeatures() if f["numberOfDwellings"] is None])
```

```
0
```

Not one. It had to be checked: had a `None` turned up among the numbers, the loop above would have stopped with an error in the sum. The words `is None` ask whether the field is empty.

**In short:** under the rule, 4,183 residential buildings and 8,196 dwellings; the rule loses 23 dwellings out of 8,219 (0.28%); the 137 residential buildings without dwellings stay in the layer.

## Building block 5. The buildings and the boundary

The buildings and the boundary come from different sources. The buildings from the cadastre, and the cadastre archive is already grouped by municipality. The boundary is the Concejos layer of the IDEAS service, and its geometry is maintained by the Instituto Geográfico Nacional. Will they agree?

First, about the accuracy of the boundary. The description of the Concejos layer says that the geometry of the boundary lines has at best the accuracy of the 1:25,000 scale, except for lines that have been staked out on the ground. It also says that some lines or parts of them may be "provisional", that is, without legal force, because the parties have not agreed [7]. On a 1:25,000 map one millimetre is 25 metres on the ground.

We take the geometry of the boundary. The boundary layer has a single feature:

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

The list of residential buildings:

```python
residential = [f for f in buildings.getFeatures() if f["currentUse"] == "1_residential"]
```

```python
len(residential)
```

```
4183
```

Which of them are not entirely inside the boundary? `contains` asks the boundary geometry whether it contains the building completely; `not` turns the answer round:

```python
not_inside = [f for f in residential if not boundary_geometry.contains(f.geometry())]
```

```python
len(not_inside)
```

```
4
```

Four buildings out of 4,183. We look at them one by one: how many dwellings each has, whether it touches the boundary (`intersects`) and how far from it it is (`distance`, in metres; a building that touches the boundary is at distance zero):

```python
for f in not_inside:
    print(f["numberOfDwellings"], boundary_geometry.intersects(f.geometry()), round(f.geometry().distance(boundary_geometry), 1))
```

```
1 False 148.1
1 False 8.4
2 True 0.0
1 True 0.0
```

| Building | Dwellings | Touches the boundary | Distance to the boundary, m |
|---|---|---|---|
| the first | 1 | no | 148.1 |
| the second | 1 | no | 8.4 |
| the third | 2 | yes, crosses it | 0 |
| the fourth | 1 | yes, crosses it | 0 |

Three of the four buildings cross the boundary line or lie a few metres outside it. 8.4 metres is a third of a millimetre on a 1:25,000 map. A boundary of that accuracy can easily produce such a discrepancy. The first building lies 148 metres outside the boundary, about six millimetres on a 1:25,000 map. That can no longer be explained by the drawing accuracy of the boundary alone. Why the cadastre assigns this building to Lena cannot be seen in our data, and we do not know the cause.

Now the decision. We could keep only the buildings strictly inside our boundary. But then these four buildings, with five dwellings, would disappear. And not only from Lena: the cadastre distributes each municipality in a separate archive, and they are not in the neighbour's archive. In a calculation for all of Asturias they would end up nowhere. So we take the buildings as the cadastre has divided them between municipalities: in the Lena archive, the buildings of Lena. Each building goes into exactly one municipality, none is lost and none is counted twice. The boundary is used to take the lines and to check the buildings: the script will print how many residential buildings are not inside it.

This is an assumption. We will record it in the assumptions document under the next free number, A8: the numbers A1 to A7 are already taken.

**In short:** 4 residential buildings with 5 dwellings are not inside the IDEAS boundary; three of them sit right at the boundary line, and one is 148 m outside; we take the buildings by the cadastre archive and show how many are outside the boundary.

## Building block 6. One feature, made of several parts

Before saving, one more detail. We count the buildings by geometry type, with the same dictionary. `QgsWkbTypes.displayString` turns the geometry type into a word:

```python
geometry_types = {}
```

```python
for feature in buildings.getFeatures():
    name = QgsWkbTypes.displayString(feature.geometry().wkbType())
    geometry_types[name] = geometry_types.get(name, 0) + 1
```

```python
geometry_types
```

```
{'Polygon': 4777, 'MultiPolygon': 378}
```

For 4,777 buildings the outline is a single polygon (Polygon). For 378 it is several polygons in one feature (MultiPolygon): the building is one, but on the plan it has several outlines. Such a building cannot be split into parts, because its dwellings would be counted several times.

In a GeoPackage file a layer has one geometry type for all its features, and we have two. If multipart outlines are written into a layer of simple polygons, GDAL warns that the GeoPackage standard does not allow it. So before saving we make every outline multipart: the tool `native:promotetomulti` turns a Polygon into a MultiPolygon with a single part and changes nothing in those that are already multipart [8]. The number of features and their shape stay the same.

**In short:** 378 buildings are multipart (MultiPolygon); before saving we make every outline multipart, without splitting any building.

## Into the script file

We put everything together in the buildings script. What is new compared with the console:

- **Selection by the rule with a Processing tool**, `native:extractbyexpression`. The expression is our rule itself: `"currentUse" = '1_residential'`.
- **Reprojection to EPSG:25830, always.** The Lena buildings are already in EPSG:25830, and this step will change nothing. But the cadastre distributes each municipality in the UTM projection of its own zone [12], and the reference systems of the dataset include not only EPSG:25830 but also EPSG:25829: that is zone 29, the next one to the west of ours [11]. The script has to work for any municipality, so it brings the buildings into the calculation's coordinate reference system by itself.
- **Only the fields we need.** The tool `native:retainfields` keeps the listed fields and removes the rest [8]. Of the 26 cadastre fields, three will remain in the residential buildings layer. The layer becomes our result, not a copy of the cadastre file.
- **The lesson's figures are printed on every run:** residential buildings and dwellings, buildings without dwellings, dwellings the rule loses and buildings outside the boundary.
- **The checks of the result, in the script itself:** every building is counted, the selection and the count give the same number of buildings and dwellings, and the coordinate reference system is the right one.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` of the workspace under the name `05_08_buildings.py`. This is the **buildings script**, and that is what we will call it until the end of the book.

```python
# Residential buildings of the municipality from the cadastre, saved to output/buildings.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer boundary in the project.
# Data: Dirección General del Catastro, INSPIRE Buildings, municipality 33033 (Lena), release of 21 August 2026.
# Result: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_code = "33033"              # Lena, the code in the name of the cadastre file
residential_rule = "\"currentUse\" = '1_residential'"   # our rule: the main use of the building is residential
kept_fields = ["localId", "currentUse", "numberOfDwellings"]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
cadastre_file = Path(project.homePath()) / "data" / f"A.ES.SDGC.BU.{municipality_code}.zip"
gml_name = f"A.ES.SDGC.BU.{municipality_code}.building.gml"
output_file = Path(project.homePath()) / "output" / "buildings.gpkg"
boundaries = project.mapLayersByName("boundary")

# Check the input
if not cadastre_file.exists():
    raise ValueError(f"no file {cadastre_file}: download the cadastre buildings and put the ZIP into the folder data")
if not boundaries:
    raise ValueError("the project has no layer boundary: run the zones script first")
boundary_layer = boundaries[0]
if boundary_layer.crs().authid() != target_crs:
    raise ValueError(f"boundary is in {boundary_layer.crs().authid()}, expected {target_crs}")
buildings = QgsVectorLayer(f"/vsizip/{cadastre_file}/{gml_name}", "buildings", "ogr")
if not buildings.isValid():
    raise ValueError(f"the layer {gml_name} did not open from {cadastre_file.name}")
for field in kept_fields:
    if field not in buildings.fields().names():
        raise ValueError(f"{gml_name}: no field {field}")
print(f"{gml_name}: {buildings.featureCount()} buildings, {buildings.crs().authid()}")

# Select
selected = processing.run("native:extractbyexpression", {
    "INPUT": buildings,
    "EXPRESSION": residential_rule,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_utm = processing.run("native:reprojectlayer", {
    "INPUT": selected,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_multi = processing.run("native:promotetomulti", {
    "INPUT": selected_utm,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings = processing.run("native:retainfields", {
    "INPUT": selected_multi,
    "FIELDS": kept_fields,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings.setName("residential_buildings")

# Calculate
buildings_by_use = {}                    # current use -> number of buildings
dwellings_by_use = {}                    # current use -> number of dwellings
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    buildings_by_use[use] = buildings_by_use.get(use, 0) + 1
    dwellings_by_use[use] = dwellings_by_use.get(use, 0) + feature["numberOfDwellings"]
all_dwellings = sum(dwellings_by_use.values())
our_dwellings = dwellings_by_use["1_residential"]
without_dwellings = len([f for f in residential_buildings.getFeatures() if f["numberOfDwellings"] == 0])
boundary_geometry = next(boundary_layer.getFeatures()).geometry()
not_inside = [f for f in residential_buildings.getFeatures() if not boundary_geometry.contains(f.geometry())]

# Check the result
if sum(buildings_by_use.values()) != buildings.featureCount():
    raise ValueError("the buildings counted by use do not add up to all buildings")
if residential_buildings.featureCount() != buildings_by_use["1_residential"]:
    raise ValueError("the selection and the count by use disagree on residential buildings")
if sum(f["numberOfDwellings"] for f in residential_buildings.getFeatures()) != our_dwellings:
    raise ValueError("the dwellings of the selection and of the count by use disagree")
if residential_buildings.crs().authid() != target_crs:
    raise ValueError(f"residential_buildings is in {residential_buildings.crs().authid()}, expected {target_crs}")
print(f"residential_buildings: {residential_buildings.featureCount()} buildings, {our_dwellings} dwellings, {residential_buildings.crs().authid()}")
print(f"  residential buildings with 0 dwellings: {without_dwellings}")
print(f"  dwellings in buildings of other use, not counted: {all_dwellings - our_dwellings} of {all_dwellings} ({(all_dwellings - our_dwellings) / all_dwellings:.2%})")
print(f"  residential buildings not inside the boundary: {len(not_inside)}, with {sum(f['numberOfDwellings'] for f in not_inside)} dwellings")

# Save
processing.run("native:package", {
    "LAYERS": [residential_buildings],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {residential_buildings.name()}")

if project.mapLayersByName("residential_buildings"):
    print("the project already has the layer residential_buildings: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=residential_buildings", "residential_buildings", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer residential_buildings did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: residential_buildings, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

What is new in the script, line by line:

| Line | What it does |
|---|---|
| `municipality_code = "33033"` | the municipality code is written once; the ZIP name and the name of the file inside it are built from it |
| `residential_rule = "\"currentUse\" = '1_residential'"` | our rule as a QGIS expression. The field name goes in double quotes and the value in single quotes. The outer quotes of the Python string are double too, so the double quotes inside are written as `\"`: the backslash tells Python that the string does not end there |
| `kept_fields = [...]` | the three fields that will remain in the layer; the same list is checked on input |
| `f"/vsizip/{cadastre_file}/{gml_name}"` | the `building` file inside the cadastre archive, without unpacking |
| `for field in kept_fields: ... if field not in ...` | if the file lacks a required field, the script stops and names the field |
| `"native:extractbyexpression"` | selects the features for which the expression is true: the residential buildings |
| `"native:reprojectlayer"` | brings the layer to EPSG:25830; for Lena it changes nothing, and the buildings of a municipality in zone 29 it converts from EPSG:25829 |
| `"native:promotetomulti"` | makes every outline multipart, MultiPolygon, without splitting anything |
| `"native:retainfields"`, `"FIELDS": kept_fields` | keeps only three fields in the layer |
| `dwellings_by_use[use] = ... + feature["numberOfDwellings"]` | a single loop counts the buildings and the dwellings of each use |
| `not_inside = [...]` | the residential buildings that the boundary does not contain entirely |
| the four `if ... != ...: raise ValueError` | the first three: the selection and the count must agree in the number of all buildings, of residential buildings and of dwellings; the fourth checks the coordinate reference system of the result |
| `"OVERWRITE": False` | if the buildings file already exists, the layer is replaced inside it, and the file is not deleted |

## Running it

We save the buildings script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

```
A.ES.SDGC.BU.33033.building.gml: 5155 buildings, EPSG:25830
residential_buildings: 4183 buildings, 8196 dwellings, EPSG:25830
  residential buildings with 0 dwellings: 137
  dwellings in buildings of other use, not counted: 23 of 8219 (0.28%)
  residential buildings not inside the boundary: 4, with 5 dwellings
saved: buildings.gpkg, layer residential_buildings
added to the project: residential_buildings, 4183 features, EPSG:25830
```

All the figures are the same as those we got in the console, block by block. The residential buildings layer has appeared in the project. We save the project (**Project → Save**).

If we run the script a second time, the last line will be different:

```
the project already has the layer residential_buildings: nothing to add
```

The layer in the buildings file has been overwritten, and it has not been added to the project a second time.

## Checking the result a second way

**What ended up in the file.** We take the saved layer from the project and ask it directly:

```python
saved = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
saved.featureCount(), saved.fields().names(), saved.crs().authid()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings'], 'EPSG:25830')
```

4,183 buildings, our three fields and `fid`. `fid` is the feature number, and GeoPackage adds it to every layer by itself.

The geometry type of the layer:

```python
QgsWkbTypes.displayString(saved.wkbType())
```

```
'MultiPolygon'
```

**The sum of dwellings a second way.** In the script we added up the dwellings with a Python loop. The layer has its own way of computing a summary value of a field, `aggregate`: QGIS computes it, on the file itself, without our loop [9]:

```python
saved.aggregate(Qgis.Aggregate.Sum, "numberOfDwellings")
```

```
(8196.0, True)
```

| Part | What it is |
|---|---|
| `saved.aggregate(...)` | a layer method: a summary value of a field or an expression |
| `Qgis.Aggregate.Sum` | which value: the sum; there are also `Count`, `Min`, `Max`, `Mean` |
| `"numberOfDwellings"` | of which field |
| the answer `(8196.0, True)` | the sum itself and `True`: it could be computed |

8,196, as in the loop. The sum came with a point, `8196.0`: `aggregate` answers with a decimal number, whatever the field.

**With the mouse.** Right-click the layer `residential_buildings` and **Open Attribute Table**: the window title should show 4,183 features, and the `currentUse` column only `1_residential`.

## Recording the download and assumption A8 in the data register

The register needs the checksum of the cadastre archive: with it, whoever downloads the archive later can check that they have exactly the same file. It is computed by the module `hashlib`, which comes with Python:

```python
import hashlib
```

```python
hashlib.sha256(cadastre_file.read_bytes()).hexdigest()
```

```
'dbe62c85a8263a498dbbb9633997303392096f203767df4f2f5676b3fd4239ae'
```

`read_bytes()` reads all the bytes of the file, `hashlib.sha256(...)` computes the sum from them with the SHA-256 method, and `hexdigest()` writes it out in letters and digits.

In VS Code we open the tool folder `linereach`, file `docs/DATA.md`. In the "Downloads" table we replace row D4; instead of `<date>` we write the day of the download:

```markdown
| D4 | Catastro INSPIRE download service, ATOM feed of territorial office 33 (Oviedo): file `A.ES.SDGC.BU.33033.zip`, layer `building` | release of 21 August 2026 | <date> | 5,155 buildings, of which 4,183 residential, EPSG:25830; SHA-256 `dbe62c85a8263a498dbbb9633997303392096f203767df4f2f5676b3fd4239ae`; opened inside the ZIP, never unpacked; kept in `data/` of the workspace, not in this folder |
```

In the "Attribution" section, in row D4, we replace `<date>` with `2026-08-21`. At the top of the file we update the version line: `Version 0.6` and the date.

Now the file `docs/ASSUMPTIONS.md`. At the end we add the new assumption:

```markdown
## A8. Buildings belong to the municipality the cadastre assigns them to; the boundary is not exact

The description of the boundary layer (IDEAS, Unidades Administrativas, layer Concejos; geometry of the Instituto Geográfico Nacional) says that the geometry of the boundary lines has, at best, the precision of scale 1:25,000, except where a line has been set out on the ground, and that some lines or stretches may be provisional.

**Decision.** Buildings are taken from the cadastre file of the municipality: the cadastre publishes one file per municipality, so every building belongs to exactly one municipality. The boundary is used to take the lines (with 1 km around it) and to check the buildings.

**Effect.** No building is lost or counted twice between municipalities. Lengths of line reported "inside the boundary" carry the imprecision of the boundary. In Lena, 4 of 4,183 residential buildings (5 dwellings) are not inside the boundary: two cross it, one lies 8.4 m and one 148.1 m beyond it. The last distance is more than the stated precision explains; we do not know why.

**Check.** The number of residential buildings not inside the boundary, printed by the buildings script and stated in the run report.
```

At the top of the file we update the version line: `Version 0.4` and the date.

We record the changes in the history. In the VS Code terminal:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/DATA.md docs/ASSUMPTIONS.md
```

```bash
git commit -m "Data register: cadastre buildings downloaded; assumption A8"
```

```bash
git push
```

The cadastre archive itself does not go into the tool folder: it may not be redistributed, and the register records where to get it and how to check that it is the same file.

## Did you know

The cadastre updates its INSPIRE datasets twice a year [1]. That is why, on every LineReach run, the register carries the cadastre's release date and not only the day of the download. Download the Lena archive half a year from now, and there may be a few dwellings more or a few fewer. Without the release date two such answers have no explanation; with it, it is clear that the difference lies in the data, not in the code.

## Programmer's secrets

**First all the values of the field, then the selection.** A "value → count" dictionary shows in a single cell how the values are really written. A rule with a typo in the value does not fail with an error; it silently finds zero features.

**The original file is untouchable.** We read the cadastre archive with `/vsizip/` and change nothing in it. Everything we do with the data is in a separate results file.

**The console and the script share names.** A script run with the **Run Script** button works in the same memory as the console. If the script and the console have a variable with the same name, after the script runs the console will hold the script's value. That is why in the script the rule is called `residential_rule` and not `residential`: that is the name of the console variable with the list of residential buildings.

**The figures a decision rests on go into what the script prints.** The cost of the rule and the buildings outside the boundary are printed on every run. In another area everyone will see them, not only whoever once computed them in the console.

## New terms

| Term | What it means |
|---|---|
| `/vsizip/` | a path prefix: GDAL reads a file inside a ZIP without unpacking it |
| GML | XML for geographic data: features, their outlines and their fields, written as text |
| ATOM feed | a list of files to download in the form of XML: each file with its name, date and address |
| `currentUse` | INSPIRE cadastre field: the current use of the building |
| `numberOfDwellings` | INSPIRE cadastre field: the number of dwellings in the building |
| `is None` | the check that a value is empty |
| MultiPolygon | an outline of several polygons in one feature |
| `native:promotetomulti` | Processing tool: makes a geometry multipart, without splitting anything |
| `native:retainfields` | Processing tool: keeps only the listed fields in the layer |
| `aggregate` | a layer method: a summary value of a field (sum, count, minimum, maximum, mean) |
| `stat().st_size` | the size of a file in bytes |

## If something goes wrong

**`cadastre_file.exists()` answers `False`.** The cadastre archive is not in `data` of the workspace, has another name or has been unpacked. We check the name letter by letter: `A.ES.SDGC.BU.33033.zip`. If a folder appeared in the downloads instead of the ZIP, the browser unpacked it by itself (Safari, the setting **Open "safe" files after downloading**).

**The layer did not open (`isValid()` answers `False`).** Most often it is a mistake in the path. The path starts with `/vsizip/`, then comes the full path of the ZIP, a slash and the name of the file inside: `.../A.ES.SDGC.BU.33033.zip/A.ES.SDGC.BU.33033.building.gml`. The names of the files inside the ZIP we take from the list of sublayers.

**`TypeError: string indices must be integers, not 'str'`** in the console after running the script, in a cell that goes through the list `residential`. It means the script stored a text under the name `residential`, and the console's list of residential buildings is gone. It happens if the rule in the script is called `residential`. In the lesson's script the rule is called `residential_rule`. If the error has already happened, we run the cell `residential = [...]` again.

**`ValueError: no file ...: download the cadastre buildings and put the ZIP into the folder data`**: the script did not find the cadastre archive. See the first item.

**`ValueError: the project has no layer boundary: run the zones script first`**: first the zones script, then save the project.

## Your data

For another municipality in Spain, one line of the buildings script changes, `municipality_code`. The number in the feed address is the number of the cadastre's territorial office, which is not always the province. Asturias has two: 33 (Oviedo) and 52 (Gijón: Carreño, Colunga, Gijón, Gozón and Villaviciosa). All offices are listed in the general feed <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml>. In the feed of your office, look for the municipality by name and take the code from the feed: in the cadastre it is not always the INE code. Note the release date and download the ZIP into `data`.

Three lines of the script's printout are worth a look.

**The cost of the rule.** The share of dwellings the rule loses. In Lena it is 0.28%. If in your municipality it is much larger, look at which uses the buildings with those dwellings have: the loop with `dwellings_by_use` shows it at once. In a town with shops on the ground floors the share may be very different.

**Buildings outside the boundary.** How many residential buildings are not inside your boundary and how far from it they are. Distances of a few metres are explained by the accuracy of the boundary lines; a few hundred metres are not. Open those buildings on the orthophoto and see where they are.

**The coordinate reference system.** It is in the first line the script prints. If your municipality lies in UTM zone 29, like western Asturias and Galicia, that line may show EPSG:25829 [11, 12]. The script will bring the buildings to EPSG:25830 by itself. If your region publishes official data in another coordinate reference system, change `target_crs` in all the scripts at once.

In the Basque Country and Navarre the cadastre is run by those territories themselves [11, 12], and the buildings will come from their services, with their own field names. Then the rule's expression and the `kept_fields` list change too.

## Three questions to think about

1. Why do we keep a residential building that has zero dwellings in the cadastre in the residential buildings layer, instead of removing it?

:::{dropdown} Answer
It was decided in advance, in the plan of the LineReach study, before the data were downloaded: such a building contributes zero dwellings, and the number of such buildings is given in the report. It does not affect the number of dwellings near the lines, but removing it silently would hide information about the data. Lena has 137 such buildings.
:::

2. Why do we not keep only the buildings strictly inside the IDEAS boundary?

:::{dropdown} Answer
The cadastre distributes each municipality in a separate archive, and each building is in exactly one archive. If the buildings are clipped by a boundary whose accuracy is at best 1:25,000, a building at the boundary line disappears altogether: it is not in the neighbour's archive. In Lena, 4 residential buildings with 5 dwellings would disappear. So we take the buildings by the cadastre archive and show how many are outside the boundary (assumption A8).
:::

3. Our rule loses 23 dwellings out of 8,219. Can we conclude from this that the rule suits any municipality?

:::{dropdown} Answer
No. 0.28% is the figure for Lena, a mountain municipality where the dwellings are mostly in residential buildings. In a town with shops below the flats the share may be different. That is why the script prints the cost of the rule on every run: in every area it can be seen.
:::

## Three exercises

1. How many residential buildings in Lena does the cadastre record in the condition `ruin`, and how many dwellings do they have? The condition is in the field `conditionOfConstruction`.

:::{dropdown} Answer
```python
len([f for f in residential if f["conditionOfConstruction"] == "ruin"]), sum(f["numberOfDwellings"] for f in residential if f["conditionOfConstruction"] == "ruin")
```

```
(11, 12)
```

11 residential buildings are recorded as ruins, and they have 12 dwellings. Our rule takes them: it looks only at the use, not at the condition.
:::

2. Import the core and find out which BTN voltage class an OpenStreetMap line with the tag `voltage` = `"400000;220000"` falls into.

:::{dropdown} Answer
First we show the console the `scripts` folder and import the core:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
core.voltage_class(core.parse_voltage("400000;220000"))
```

```
'04'
```

`parse_voltage` takes the larger of the two voltages, 400 kV, and `voltage_class` puts 400 kV into class `04`.
:::

3. Compute the area of Lena in square kilometres from the boundary geometry, to one decimal place.

:::{dropdown} Answer
```python
round(boundary_geometry.area() / 1_000_000, 1)
```

```
318.4
```

`area()` gives the area in square metres, because the boundary is in EPSG:25830. A square kilometre is 1,000,000 m².
:::

## Notes and sources

1. Dirección General del Catastro, "Servicios INSPIRE de Cartografía Catastral": Buildings (BU) ATOM, download of complete datasets for each municipality, updated twice a year. <https://www.catastro.hacienda.gob.es/webinspire/index.html> ; feed of office 33 (Oviedo): <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> (accessed 18.12.2026; entry "33033-LENA buildings", updated 2026-08-21).
2. Dirección General del Catastro, "Licencia de acceso y uso de los servicios y conjuntos de datos INSPIRE de la Dirección General del Catastro", version 1.0, July 2016. <https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf>
3. GDAL documentation, "GDAL Virtual File Systems": `/vsizip/`. <https://gdal.org/en/stable/user/virtual_file_systems.html> (accessed 18.12.2026).
4. P. Gómez, A. Velasco, J. M. Olivares, F. Serrano (Dirección General del Catastro), "Conjunto de datos de edificios (BU) en la Dirección General del Catastro", JIIDE 2017: the values of the `currentUse` field. <https://www.idee.es/resources/presentaciones/JIIDE17/Apresentacoes_JIIDE2017_Conjunto_datos_edificios_BU_en_la_Direccion_General_del_Catastro_Pablo_Gomez_Dominguez.pdf>
5. LineReach study, OSF registration (the record is dated 7 December 2026): analysis plan, section 11 (buildings: residential use; a residential building without dwellings stays and contributes zero). <https://doi.org/10.17605/OSF.IO/2CF6X>
6. Code answers obtained by us on 18.12.2026 in QGIS 4.4.0 (macOS) with the Lena cadastre archive, release of 21.08.2026, and the boundaries file.
7. Gobierno del Principado de Asturias, SITPA-IDEAS, service "UnidadesAdministrativas", layer "Concejos", layer description (Copyright Text: Instituto Geográfico Nacional). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/layers> (accessed 18.12.2026).
8. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Promote to multipart; Vector table: Retain fields. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html> (accessed 18.12.2026).
9. QGIS Python API 4.4, `QgsVectorLayer.aggregate`. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html> (accessed 18.12.2026).
10. Dirección General del Catastro, ATOM feeds of buildings (BU): territorial office 33 (Oviedo), field `rights` ("…as long as that the D. G. of the Cadastre (Ministry of Finance) is mentioned as author and owner of the information"), entries `33033-LENA` and `33900-OVIEDO`; general feed with all offices. <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> ; <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml> (accessed 20.12.2026).
11. Catálogo Oficial de Datos y Servicios INSPIRE (CODSI), record ES_SDGC_BU "Buildings of DG Cadastre. Spain", description written by the Dirección General del Catastro: the name "Spanish Directorate General for Cadastre (SDGC)"; the reference systems of the dataset, among them EPSG:25829, EPSG:25830 and EPSG:25831; the dataset covers the territory the Dirección General del Catastro is responsible for, that is, all of Spain except the Basque Country and Navarre. <https://www.idee.es/csw-codsi-idee/srv/api/records/ES_SDGC_BU> (accessed 27.12.2026).
12. F. Goerlich (Ivie, Instituto Valenciano de Investigaciones Económicas), "Catastro INSPIRE", 12.02.2026: the cadastre files are distributed in the UTM projection of the zone each municipality is assigned to; Navarre and the provinces of the Basque Country have their own cadastres. <https://www.uv.es/goerlich/Ivie/CatastroINSPIRE.html> (accessed 27.12.2026).
