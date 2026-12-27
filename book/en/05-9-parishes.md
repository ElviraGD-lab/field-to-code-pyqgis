---
title: "Parishes and the sums check"
---

## Where we left off

The project has the residential buildings layer of Lena: 4,183 buildings and 8,196 dwellings, one feature per building, with the fields `localId`, `currentUse` and `numberOfDwellings`. This layer stays with whoever runs the tool: we will not publish data on individual buildings. The open results will hold only totals by parts of the municipality, and where there are fewer than five residential buildings there will be no number at all.

The parts of a municipality in Asturias are the parishes. Today we take them and count the residential buildings and dwellings in each parish. From this also grows one of our check rules, "Sums": the dwellings added up by parish must give exactly as many as the dwellings added up by building. If the sums disagree, some building has been lost or counted twice.

Files and layers of the lesson. Three names are new, and this is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `residential_buildings` | **residential buildings layer** | the residential buildings of Lena with their number of dwellings, from the buildings file `output/buildings.gpkg` |
| `scripts/05_09_parishes.py` | **parishes script** | new script: takes the parishes from the service, counts the residential buildings and dwellings in each and saves them |
| `output/parishes.gpkg` | **parishes file** | new results file |
| layer `parishes` | **parishes layer** | new layer: the parishes of Lena with their number of residential buildings and dwellings |

In the tool folder `linereach` the data register `docs/DATA.md` changes today.

## Preparation: the residential buildings layer

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'residential_buildings', 'zone_1km', 'zone_20km']
```

The order of the names may differ. Today we need `residential_buildings`.

**If `residential_buildings` is not in the list**, we open the buildings script `scripts/05_08_buildings.py` in the editor, press **Run Script** and save the project.

## What we want to know

How many residential buildings and dwellings each parish of Lena has, and whether the sums by parish agree with the sum by building.

The picture of the lesson:

```
map service (REST)            each building gets its parish          each parish gets its totals

query -> answer in JSON  ->   building + code of the parish   ->     parish + count + sum
24 parishes of Lena           (join by location)                     (join by the field code)

                                            check: sum over parishes + outside = sum over buildings
```

Four steps:

1. **Take the parishes from the service.** The IDEAS map service answers a query with JSON text. First we read this answer with our own eyes, then we make a layer from it.
2. **Give each building its parish.** By location: a building gets the code of the parish it stands in.
3. **Add up the dwellings by parish and attach the totals to the parishes.** The totals sit in a separate table, and we join them to the parishes layer by a common field, the parish code.
4. **Check the sums.** The sum by parish plus whatever fell into no parish must give the sum by building.

The new code belongs to the QGIS layer: the service, layers, location, fields. The core does not change today.

The check of the lesson: the parishes file has 24 parishes, and the sum of dwellings by parish together with the dwellings outside every parish equals 8,196.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| Parishes of Lena | IDEAS, Principado de Asturias: map service "UnidadesAdministrativas", layer "Parroquias" | the state of the service on the day of the query | EPSG:25830 (that is how we ask the service for it) | the query below |
| Residential buildings | residential buildings layer from the buildings file | cadastre release of 21.08.2026 | EPSG:25830 | already in the QGIS project |

The parishes layer, according to its description, is made for statistics and is not an official boundary; it is revised once a year [1]. For our task this is just what we need: we add up dwellings by parts of the municipality, we do not decide whose land is whose. The service's licence is CC BY 4.0, and the attribution is the same as for the boundary, only without the mention of the IGN: the holder of the Parroquias layer is the Principado itself [1]:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)
```

Under the totals by parish, where the dwellings come from the cadastre, we also put a second attribution:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
```

## Building block 1. A query to the service is an address

The IDEAS map service is a server that answers questions asked as an address in the browser. Such services are called REST: the question is an address with parameters, the answer is text. Nothing needs installing; an ordinary browser works.

First we look at the parishes layer itself. We open in the browser:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3>

This is the page of layer number 3 of the service "UnidadesAdministrativas". On it:

| What is on the page | What the parishes have there |
|---|---|
| Name | Parroquias |
| Fields | among the fields: `concejo` (municipality), `code` (parish code), `topo_ofi` (name), `shape` (outline) |
| MaxRecordCount | 2000: the service never returns more than two thousand features in one answer |
| Supported Query Formats | JSON, geoJSON, PBF |

Questions to a layer are asked at the layer's address with `/query` added. The question itself is written as parameters after the `?` sign in the address [5]:

| Parameter | What it means | For us |
|---|---|---|
| `where` | the selection condition, as in a QGIS expression | `concejo = 'LENA'` |
| `outFields` | which fields to return | `code,topo_ofi` |
| `outSR` | which coordinate reference system to return the outlines in | `25830` |
| `f` | which format the answer comes in | `geojson` |

Spaces, quotation marks and commas cannot be written as they are in an address: there they have a meaning of their own. They are replaced by codes: a space by `+`, `'` by `%27`, `=` by `%3D`, `,` by `%2C`. Doing it by hand is awkward and easy to get wrong. The function `urlencode` from the module `urllib.parse`, which comes with Python, does it [2]. We import it:

```python
from urllib.parse import urlencode
```

The address where questions are asked:

```python
service = "https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query"
```

We write the parameters as a dictionary: the key is the parameter name, the value is what we ask for. To begin with, we write the municipality name the way we write it:

```python
query = {"where": "concejo = 'Lena'", "outFields": "code,topo_ofi", "outSR": "25830", "f": "geojson"}
```

We build the address. `urlencode(query)` turns the dictionary into a parameter string, and the f-string puts it after the service address and the `?` sign:

```python
url = f"{service}?{urlencode(query)}"
```

```python
url
```

```
'https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=concejo+%3D+%27Lena%27&outFields=code%2Ctopo_ofi&outSR=25830&f=geojson'
```

You can see how `urlencode` replaced the spaces, the quotation marks, the equals sign and the comma.

**In short:** a question to a REST service is an address with parameters; we write the parameters as a dictionary, and `urlencode` makes a correct address string from it.

## Building block 2. The answer: JSON and a layer

We make a layer from this address. The `ogr` provider can read the service's answer straight from the address, like a file:

```python
attempt = QgsVectorLayer(url, "parishes_service", "ogr")
```

```python
attempt.isValid(), attempt.featureCount()
```

```
(True, 0)
```

The layer opened, but it has zero parishes. There is no error: the service honestly answered that it has no parishes with `concejo = 'Lena'`. So how does it write the municipalities? We ask it for all the distinct values of the field `concejo`, without outlines. We open in the browser:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=1%3D1&outFields=concejo&returnDistinctValues=true&returnGeometry=false&f=json>

Here `where=1%3D1` is the condition `1=1`, true for every parish; `returnDistinctValues=true` returns each value once; `returnGeometry=false` returns no outlines. The answer holds 78 municipality names, and all of them are written in capital letters: `ALLANDE`, `ALLER`, …, `LENA`.

The `where` condition compares text letter by letter, and to the service `Lena` is not `LENA`. We correct the condition in the dictionary and build the address again:

```python
query["where"] = "concejo = 'LENA'"
```

```python
url = f"{service}?{urlencode(query)}"
```

Before making the layer, we look at the answer itself with our own eyes. We print the address (`url` in the console), copy it without the quotation marks and open it in the browser. The browser shows text. This is GeoJSON, a kind of JSON for geographic data. In short form it looks like this:

```
{"type": "FeatureCollection",
 "crs": {...},
 "features": [
   {"type": "Feature",
    "geometry": {"type": "Polygon", "coordinates": [[[x, y], [x, y], ...]]},
    "properties": {"code": "331500", "topo_ofi": "PIÑERA"}},
   ...
 ]}
```

JSON is built like Python dictionaries and lists: curly brackets are a "key: value" dictionary, square brackets a list. The answer is a dictionary. In it, under the key `features`, there is a list of features. Each feature has `geometry`, the outline with its coordinates, and `properties`, the fields we asked for. The `ogr` provider builds the QGIS layer from exactly this: a feature from each element of `features`, fields from `properties`, the outline from `geometry`.

Now the layer:

```python
parishes = QgsVectorLayer(url, "parishes_service", "ogr")
```

```python
parishes.isValid(), parishes.featureCount(), parishes.crs().authid()
```

```
(True, 24, 'EPSG:25830')
```

24 parishes, and in the coordinate reference system we asked for with the parameter `outSR`.

```python
parishes.fields().names()
```

```
['code', 'topo_ofi']
```

Exactly the two fields we asked for in `outFields`. The first parish:

```python
first_parish = next(parishes.getFeatures())
```

```python
first_parish["code"], first_parish["topo_ofi"]
```

```
('331500', 'PIÑERA')
```

**Is the answer complete?** The layer has a limit: 2,000 features per answer. There are 24 parishes, far below the limit. But what arrived is worth checking against what the service itself counts. For that there is the parameter `returnCountOnly`: the service answers not with features but with their number. We open in the browser:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=concejo%3D%27LENA%27&returnCountOnly=true&f=json>

The answer:

```
{"count":24}
```

The service knows 24 parishes of Lena, and 24 arrived in the layer.

**In short:** the service answers with JSON text; `ogr` makes a layer from the answer; the `where` condition compares text letter by letter; we check the number of features that arrived against the number the service gives.

## Building block 3. Each building gets its parish

Now we need to know which parish each residential building stands in. For this there is the Processing tool `native:joinattributesbylocation`; in the **Processing Toolbox** panel it is called **Join attributes by location** [3]. It takes the layer we join to (`INPUT`, for us the buildings) and the layer we take fields from (`JOIN`, for us the parishes). Each building gets the fields of the parish with which it has the required spatial relationship.

The residential buildings layer:

```python
buildings = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
buildings.featureCount(), buildings.crs().authid()
```

```
(4183, 'EPSG:25830')
```

Both layers are in EPSG:25830, so their locations can be compared.

We join. The line is long; it is one cell:

```python
with_parish = processing.run("native:joinattributesbylocation", {"INPUT": buildings, "JOIN": parishes, "PREDICATE": [0], "JOIN_FIELDS": ["code", "topo_ofi"], "METHOD": 2, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parameter | What it means |
|---|---|
| `"INPUT": buildings` | which layer we join to: the buildings |
| `"JOIN": parishes` | where we take the fields from: the parishes |
| `"PREDICATE": [0]` | which spatial relationship: `0`, intersects |
| `"JOIN_FIELDS": ["code", "topo_ofi"]` | which parish fields are written to the building |
| `"METHOD": 2` | if a building intersects two parishes, take the one with the larger shared area |
| `"DISCARD_NONMATCHING": False` | buildings without a parish are not thrown away: they stay with empty fields |
| `"PREFIX": ""` | add nothing to the names of the joined fields |

Why `METHOD: 2`? The tool has three ways of handling a building that intersects several parishes. `0`: create a separate feature for each parish; the building is duplicated, and its dwellings go into both parishes. `1`: take the first parish found. `2`: take the parish with the largest shared area. We need every building to go into exactly one parish, the one it mostly stands in. That is `2`.

And why `DISCARD_NONMATCHING: False`? If a building fell into no parish, we want to know about it, not lose it silently.

```python
with_parish.featureCount(), with_parish.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'code', 'topo_ofi'])
```

4,183 buildings, as many as there were, and each has gained the fields `code` and `topo_ofi`. Are there buildings that got no parish?

```python
outside = [f for f in with_parish.getFeatures() if f["code"] is None]
```

```python
len(outside), sum(f["numberOfDwellings"] for f in outside)
```

```
(2, 2)
```

Two buildings. The dwellings of these two buildings do not go into the open results, that is, into the table by sub-area: under the rule in the specification a total is not shown where there are fewer than five residential buildings. Here, in the check of the sums, this remainder is visible: without it the sums do not add up.

Which buildings are they? We look at how far each of them stands from the municipal boundary. First we take the boundary geometry from the layer `boundary`:

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

Then the distance from each of the two buildings to the boundary, in metres, to one decimal place:

```python
[round(f.geometry().distance(boundary_geometry), 1) for f in outside]
```

```
[148.1, 8.4]
```

8.4 and 148.1 metres: these are the two residential buildings from the Lena cadastre that stand entirely outside the municipal boundary. The parish map is fitted to the same boundary, and beyond it there are no Lena parishes. Assumption A8 records four residential buildings that are not inside the boundary: two stand outside it and two cross it. Only the first two were left without a parish. The buildings that cross the boundary line did get a parish: they intersect a Lena parish with their part inside the boundary.

**In short:** `native:joinattributesbylocation` gives each building the fields of the parish it stands in; `METHOD: 2` means exactly one parish per building; the 2 buildings outside the boundary were left without a parish.

## Building block 4. The sum of dwellings by parish

Now every building has a parish code. Adding up the dwellings by code could be done with a dictionary, as we have done more than once. But Processing has a tool that does it at once and returns a table: `native:statisticsbycategories` [4]. It splits the features into groups by the value of one field (the categories) and for each group computes summary values of another field.

```python
by_parish = processing.run("native:statisticsbycategories", {"INPUT": with_parish, "VALUES_FIELD_NAME": "numberOfDwellings", "CATEGORIES_FIELD_NAME": ["code"], "OUTPUT": "memory:"})["OUTPUT"]
```

| Parameter | What it means |
|---|---|
| `"VALUES_FIELD_NAME": "numberOfDwellings"` | what we count: the number of dwellings |
| `"CATEGORIES_FIELD_NAME": ["code"]` | which field splits the features into groups: the parish code |

```python
by_parish.featureCount(), by_parish.fields().names()
```

```
(25, ['code', 'count', 'unique', 'min', 'max', 'range', 'sum', 'mean', 'median', 'stddev', 'minority', 'majority', 'q1', 'q3', 'iqr'])
```

This is a table without outlines: one row per group. There are 25 rows: 24 parishes and one more group, about which below. Of all the columns we need two: `count`, how many features are in the group, that is, residential buildings, and `sum`, the sum of dwellings.

We look at two rows of the table: the group without a code and one parish, La Pola. We will find the parish row by its code. The code can be seen in the service answer we opened in the browser. We search it for `POLA, LA` (**Cmd+F** on macOS, **Ctrl+F** on Windows and Linux): that is how the service writes this name. Next to it, in the same `properties`, is the code `331600`. Now both rows. It is a loop of three lines, one cell. After the last line we press **Enter** once more, on an empty line.

```python
for f in by_parish.getFeatures():
    if f["code"] in [None, "331600"]:
        print(f["code"], f["count"], f["sum"])
```

```
None 2 2.0
331600 966 4550.0
```

The twenty-fifth group is `None`: the two buildings without a parish. The tool did not throw them away but gathered them into a group of their own. The sum came as a decimal number, `4550.0`: the tool always answers like that, whatever the field.

**In short:** `native:statisticsbycategories` splits the buildings by parish code and computes for each group the number of buildings (`count`) and the sum of dwellings (`sum`).

## Building block 5. Join by field value

The totals sit in a table, and the parishes in a layer with outlines. To get the parishes with their totals, each table row must be matched with its parish. What they have in common is the parish code: in the table it is in the field `code`, and in the parishes layer it is in the field `code` too.

Such a field is called a key field. Joining by a key field is what an engineer in the field does with two logbooks: one with the chainage pegs and their coordinates, the other with the pegs and their elevations, and the rows are matched by peg number. The Processing tool for this is `native:joinattributestable`, in the **Processing Toolbox** panel **Join attributes by field value** [3]:

```python
parishes_counted = processing.run("native:joinattributestable", {"INPUT": parishes, "FIELD": "code", "INPUT_2": by_parish, "FIELD_2": "code", "FIELDS_TO_COPY": ["count", "sum"], "METHOD": 1, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parameter | What it means |
|---|---|
| `"INPUT": parishes`, `"FIELD": "code"` | which layer we join to and its key field |
| `"INPUT_2": by_parish`, `"FIELD_2": "code"` | where we take the fields from and the key field there |
| `"FIELDS_TO_COPY": ["count", "sum"]` | which fields we carry over |
| `"METHOD": 1` | take only the first matching row: each code has one row of totals |
| `"DISCARD_NONMATCHING": False` | a parish for which no row of totals is found is not thrown away |

The table row with the code `None` matches no parish, so it does not go into the parishes layer. We account for it ourselves, in the sums check.

```python
parishes_counted.featureCount(), parishes_counted.fields().names()
```

```
(24, ['code', 'topo_ofi', 'count', 'sum'])
```

24 parishes with the fields `count` (residential buildings) and `sum` (dwellings). We print them all, from the most dwellings to the fewest. `sorted` puts the features in order, `key` says by which value, and `reverse=True` from largest to smallest:

```python
for f in sorted(parishes_counted.getFeatures(), key=lambda f: f["sum"], reverse=True):
    print(f["topo_ofi"], f["count"], int(f["sum"]))
```

```
POLA, LA 966 4550
CAMPUMANES 374 569
VIL.LAYANA 342 467
CASTIEL.LO 240 274
TEYEO 185 185
PAYARES 166 180
CARABANZO 149 167
XOMEZANA 159 161
ZUREA 152 152
FELGUERAS 145 152
MUÑÓN CIMIRU 150 149
CASORVÍA 138 143
PUENTES, LAS 119 131
ERÍAS 121 123
PIÑERA 113 116
MUÑÓN FONDIRU 110 112
COLUMBIEL.LO 108 107
SOTIEL.LO 89 91
CHANOS DE SOMERÓN 63 69
TUÍZA 70 68
PARANA 63 64
CONGOSTINAS 62 63
CABEZÓN 55 57
SAMIGUEL DEL RÍO 42 44
```

`lambda f: f["sum"]` is a small function without a name, written on the spot: it receives the parish `f` and answers with its sum of dwellings. By these answers `sorted` orders the parishes.

More than half of the dwellings of Lena are in one parish, La Pola, where the municipal capital stands: 4,550 out of 8,196. The other parishes have between 44 and 569. Everywhere except La Pola, Campumanes, Vil.layana and Castiel.lo there are almost as many dwellings as residential buildings: these are single houses. Lena has no parishes with fewer than five residential buildings, so no number needs hiding here.

**In short:** `native:joinattributestable` matches the table of totals with the parishes layer by the key field, the parish code; La Pola holds more than half of the dwellings of Lena.

## Building block 6. The "Sums" check

Now the check itself. Dwellings by parish:

```python
in_parishes = sum(f["sum"] for f in parishes_counted.getFeatures())
```

Dwellings by building:

```python
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
```

Three numbers side by side: by parish, outside every parish and by building:

```python
in_parishes, sum(f["numberOfDwellings"] for f in outside), all_dwellings
```

```
(8194.0, 2, 8196)
```

```python
in_parishes + sum(f["numberOfDwellings"] for f in outside) == all_dwellings
```

```
True
```

By parish 8,194, and together with the dwellings of the two buildings outside every parish, exactly 8,196. Not one dwelling has been lost and not one counted twice.

Why do we not simply compare "by parish" with "by building"? Because 8,194 is not 8,196, and the check in that form would fail. But the difference is not a calculation error: it is the two known buildings outside the boundary, which are recorded in the assumptions. So in the report the totals by parish will have one more row, "outside every parish", and the check requires exact equality of the whole sum. If the equality ever breaks, some building has been duplicated in the join or has gone missing, and that is an error.

**In short:** the dwellings by parish, 8,194, together with those of the two buildings outside every parish give exactly 8,196 by building; the row "outside every parish" is part of the report, not an error.

## Into the script file

We put everything together in the parishes script. What is new compared with the console:

- **The municipality name is one line**, `municipality_name = "LENA"`, in capital letters, as the service writes it. The `where` condition is built from it.
- **A check of the service's answer:** parishes arrived, and there are fewer than the service limit, 2,000. If there are zero, the script stops and suggests checking the name.
- **The sums check in the script itself:** if the sum by parish together with the dwellings outside every parish does not equal the sum by building, the script stops.
- **The script prints** how many parishes have fewer than five residential buildings: their numbers are not shown in publications.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` of the workspace under the name `05_09_parishes.py`. This is the **parishes script**, and that is what we will call it until the end of the book.

```python
# Parishes of the municipality from the IDEAS map service, with the residential buildings
# and dwellings of each parish, saved to output/parishes.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer residential_buildings in the project.
# Data: Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026);
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path
from urllib.parse import urlencode

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_name = "LENA"               # as the field concejo writes it: capital letters
service = "https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query"
max_records = 2000                       # MaxRecordCount of the layer Parroquias
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "parishes.gpkg"
query = {
    "where": f"concejo = '{municipality_name}'",
    "outFields": "code,topo_ofi",
    "outSR": "25830",
    "f": "geojson",
}
parishes = QgsVectorLayer(f"{service}?{urlencode(query)}", "parishes_service", "ogr")
found = project.mapLayersByName("residential_buildings")

# Check the input
if not found:
    raise ValueError("the project has no layer residential_buildings: run the buildings script first")
buildings = found[0]
if not parishes.isValid() or parishes.featureCount() == 0:
    raise ValueError(f"no parishes for concejo = '{municipality_name}': check the name, in capital letters")
if parishes.featureCount() >= max_records:
    raise ValueError(f"{parishes.featureCount()} parishes: the answer of the service may be cut")
for layer in [parishes, buildings]:
    if layer.crs().authid() != target_crs:
        raise ValueError(f"{layer.name()} is in {layer.crs().authid()}, expected {target_crs}")
print(f"parishes: {parishes.featureCount()}, {parishes.crs().authid()}")

# Calculate
with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
by_parish = processing.run("native:statisticsbycategories", {
    "INPUT": with_parish,
    "VALUES_FIELD_NAME": "numberOfDwellings",
    "CATEGORIES_FIELD_NAME": ["code"],
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted = processing.run("native:joinattributestable", {
    "INPUT": parishes,
    "FIELD": "code",
    "INPUT_2": by_parish,
    "FIELD_2": "code",
    "FIELDS_TO_COPY": ["count", "sum"],  # count: residential buildings; sum: dwellings
    "METHOD": 1,
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted.setName("parishes")

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_parishes = int(sum(f["sum"] or 0 for f in parishes_counted.getFeatures()))
outside = [f for f in with_parish.getFeatures() if f["code"] is None]
outside_dwellings = sum(f["numberOfDwellings"] for f in outside)
if in_parishes + outside_dwellings != all_dwellings:
    raise ValueError(f"dwellings by parish {in_parishes} + outside {outside_dwellings} != all {all_dwellings}")
print(f"dwellings: all {all_dwellings}, in parishes {in_parishes}, outside every parish {outside_dwellings} ({len(outside)} buildings)")
small = [f["topo_ofi"] for f in parishes_counted.getFeatures() if (f["count"] or 0) < 5]
print(f"parishes with fewer than 5 residential buildings (numbers not published): {len(small)}")

# Save
processing.run("native:package", {
    "LAYERS": [parishes_counted],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {parishes_counted.name()}")

if project.mapLayersByName("parishes"):
    print("the project already has the layer parishes: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=parishes", "parishes", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer parishes did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: parishes, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

What is new in the script, line by line:

| Line | What it does |
|---|---|
| `from urllib.parse import urlencode` | imports the function that builds the address parameter string |
| `municipality_name = "LENA"` | the municipality name as the service writes it |
| `query = {...}` with `f"concejo = '{municipality_name}'"` | the selection condition is built from the name |
| `QgsVectorLayer(f"{service}?{urlencode(query)}", ...)` | the layer straight from the service's answer |
| `if not parishes.isValid() or parishes.featureCount() == 0:` | `or` means "or": stop if the layer did not open or has zero parishes |
| `if parishes.featureCount() >= max_records:` | the answer may have been cut by the service limit |
| `for layer in [parishes, buildings]:` | one coordinate reference system check for both layers |
| `f["sum"] or 0` | if a parish has no totals (empty), take 0 |
| `int(...)` | the tool's sum is a decimal number; for printing and comparing we make it a whole number |
| `small = [...]` | the parishes with fewer than five residential buildings |

## Running it

We save the parishes script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

```
parishes: 24, EPSG:25830
dwellings: all 8196, in parishes 8194, outside every parish 2 (2 buildings)
parishes with fewer than 5 residential buildings (numbers not published): 0
saved: parishes.gpkg, layer parishes
added to the project: parishes, 24 features, EPSG:25830
```

The same numbers as in the console. We save the project (**Project → Save**). On the second run the last line will be `the project already has the layer parishes: nothing to add`.

Running it needs an internet connection: the script takes the parishes from the service every time.

## Checking the result a second way

**What ended up in the file:**

```python
saved = QgsProject.instance().mapLayersByName("parishes")[0]
```

```python
saved.featureCount(), saved.fields().names(), saved.crs().authid()
```

```
(24, ['fid', 'code', 'topo_ofi', 'count', 'sum'], 'EPSG:25830')
```

**The sum of dwellings, computed by QGIS.** The layer method `aggregate` computes a summary value of a field by itself, without our loop:

```python
saved.aggregate(Qgis.Aggregate.Sum, "sum")
```

```
(8194.0, True)
```

8,194, as in the script.

**One parish, without a join.** We take La Pola and count its buildings and dwellings by an entirely different route: straight from the geometry, asking each building whether it intersects the parish outline. We get the La Pola outline with a request that carries an expression:

```python
pola = next(saved.getFeatures(QgsFeatureRequest().setFilterExpression("\"topo_ofi\" = 'POLA, LA'"))).geometry()
```

`QgsFeatureRequest` is Qgs (QGIS) + Feature + Request, a request for features; `setFilterExpression` keeps the features for which the expression is true. Now the number of buildings and the sum of dwellings:

```python
len([f for f in buildings.getFeatures() if pola.intersects(f.geometry())]), sum(f["numberOfDwellings"] for f in buildings.getFeatures() if pola.intersects(f.geometry()))
```

```
(966, 4550)
```

966 buildings and 4,550 dwellings, as in the parishes layer. The rule here is not quite the one in the script: `intersects` also counts a building that reaches into La Pola only with an edge, while `METHOD: 2` would give such a building to the neighbouring parish if most of it stands there. In Lena the two counts match exactly. On other data they may differ by the buildings that cross a parish outline, and then those are the ones to look at.

**With the mouse.** Right-click the layer `parishes` and **Open Attribute Table**: the window title shows 24 features; a click on the `sum` column header sorts the parishes by number of dwellings.

The totals can be seen on the map too. We colour the parishes layer by the field `sum` and label each parish with its number of dwellings. Step by step:

1. Double-click the layer `parishes` in the **Layers** panel. The **Layer Properties** window opens.
2. On the left we choose the **Symbology** tab. In the list at the top we choose **Graduated** instead of **Single Symbol**: the colour of each parish will depend on the number in the field.
3. In **Value** we choose `sum` and press **Classify**. QGIS divides the numbers into classes and gives each class its own colour.
4. We press **Apply**. The map is recoloured, and the window stays open.
5. On the left we choose the **Labels** tab. In the list at the top we choose **Single Labels** instead of **No Labels**, and in **Value**, `sum`.
6. We press **OK**. The window closes, and each parish carries its number of dwellings.

```{figure} ../images/ch05-09-parishes.png
:alt: The parishes layer of Lena in the QGIS project; the colour and the label of each parish give its number of dwellings (field `sum`); around it, the 1 km zone and the lines of the three maps. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); límites municipales: Instituto Geográfico Nacional (IGN); Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors
:width: 80%

The parishes layer of Lena in the QGIS project; the colour and the label of each parish give its number of dwellings (field `sum`); around it, the 1 km zone and the lines of the three maps. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); límites municipales: Instituto Geográfico Nacional (IGN); Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors.
```

## Recording the query in the data register

In VS Code we open the tool folder `linereach`, file `docs/DATA.md`. In the "Downloads" table, after row D1, we add a second row of the same source, D1: the parishes. One source can have several downloads, one row for each. Instead of `<date>`, the day of the query:

```markdown
| D1 | IDEAS map service (REST) `UnidadesAdministrativas`, layer 3 `Parroquias`, the parishes of the municipality; saved as `output/parishes.gpkg` in the workspace | the state of the service on the day of download | <date> | 24 parishes, EPSG:25830; a statistical map, not an official boundary (description of the layer); the file is not kept in this folder |
```

At the top of the file we update the version line: `Version 0.7` and the date. We record the change in the history. In the VS Code terminal:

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
git commit -m "Data register: parishes of the municipality"
```

```bash
git push
```

## Did you know

Parishes in Asturias are not only church districts. The layer description says that it shows "entidades colectivas de población", collective population units, and in Asturias these are precisely the parishes. The map is kept by the regional statistics office SADEI, which revises it once a year together with its statistics [1]. That is why we too take the parishes from the service on every run instead of keeping an old copy.

## Programmer's secrets

**Text in a condition, letter by letter.** To the service, `'Lena'` and `'LENA'` are different words. An answer of "zero features" without an error most often means that the condition is not written the way the data are written. First we look at how the values are written, then we write the condition.

**Read the service's answer with your own eyes at least once.** Opening the query address in the browser takes half a minute. You see at once which fields arrived, in what form and whether anything arrived at all.

**The service's number against the number in the layer.** `returnCountOnly` returns how many features the service knows. If the layer has fewer, the answer has been cut.

**The remainder on a separate row.** When the parts do not add up to the whole, we do not force them to fit; we name the remainder and explain it. The sum "parts + remainder = whole" is the check.

## New terms

| Term | What it means |
|---|---|
| REST | a kind of web service: the question is an address with parameters, the answer is text |
| JSON | a text data format made of dictionaries `{}` and lists `[]` |
| GeoJSON | JSON for geographic data: features with `geometry` and `properties` |
| query parameter | the part of an address after `?`: `name=value`, separated by `&` |
| `urlencode` | Python function: turns a dictionary into an address parameter string |
| `returnCountOnly` | service parameter: return only the number of features |
| key field | the field by which the rows of two tables are matched |
| `native:joinattributesbylocation` | Processing tool: join fields by location |
| `native:statisticsbycategories` | Processing tool: summary values by group |
| `native:joinattributestable` | Processing tool: join fields by a key field |
| `lambda` | a small function without a name, written on the spot |
| `sorted(..., key=..., reverse=True)` | put in order by the value of `key`, from largest to smallest |

## If something goes wrong

**The layer opened, but `featureCount()` answers `0`.** The `where` condition matched no parish. Most often the name is not in capital letters: `'Lena'` instead of `'LENA'`. We look at how the service writes the names (building block 2) and correct the condition.

**`ValueError: no parishes for concejo = 'Lena': check the name, in capital letters`**: the same in the parishes script; in `municipality_name` the name is not as the service writes it.

**`isValid()` answers `False`.** There is no internet connection, the service is unavailable or the address has a typo. We open the address in the browser: if the browser gets no answer either, the problem is not in the code.

**`ValueError: the project has no layer residential_buildings: run the buildings script first`**: first the buildings script, then save the project.

## Your data

In Asturias the parishes script works for any municipality: one line changes, `municipality_name`, in capital letters, as the name appears in the field `concejo`. Look at three things.

**How many buildings are outside every parish.** These are the buildings that intersect no parish; usually they stand entirely outside the municipal boundary. A building that only crosses the boundary does get a parish. So there can be fewer buildings outside every parish than buildings that are not inside the boundary: in Lena, 2 of 4. If there are many, open them on the orthophoto.

**Parishes with fewer than five residential buildings.** The script gives their number. In the open results the numbers of these parishes are not shown.

**What the parts of your municipality are.** Parishes as statistical units do not exist all over Spain. INE calls such parts of a municipality "entidades colectivas de población" and says that they exist only in some regions: parishes, hermandades, concejos, diputaciones and others [7]. In other regions the parts will be districts or census sections (secciones censales), with their own source, their own fields and their own key field. Then the service address, the query parameters and the key field name change, but the three steps stay the same: give each building its part, add up by part, join the totals by the key field.

## Three questions to think about

1. Why did we choose `METHOD: 2` rather than `0` in the join by location?

:::{dropdown} Answer
With `0`, a building that intersects two parishes becomes two features, one per parish, and its dwellings go into both. The sum by parish would come out larger than the sum by building. `2` gives each building exactly one parish, the one it mostly stands in.
:::

2. The sum of dwellings by parish is 8,194, and by building 8,196. Why do we consider the "Sums" check passed?

:::{dropdown} Answer
Because the difference is the dwellings of two known buildings, which stand outside the municipal boundary, where there are no parishes. We do not force the sums to fit; we show the remainder on a separate row, "outside every parish". The check requires that by parish plus outside every parish gives exactly as much as by building, and this holds: together they come to exactly 8,196.
:::

3. Why check the number of parishes that arrived against the `returnCountOnly` answer, if there are only 24 parishes and the service limit is 2,000?

:::{dropdown} Answer
Today the answer is certainly complete. But the same code will work with other municipalities and perhaps with other layers and services, where there are more features than the limit. The service cuts the answer silently, without an error, so whenever data come from a service it is worth checking what arrived against what the service knows.
:::

## Three exercises

1. Find the parish of Lena with the most dwellings per residential building on average.

:::{dropdown} Answer
```python
max(saved.getFeatures(), key=lambda f: f["sum"] / f["count"])["topo_ofi"]
```

```
'POLA, LA'
```

`max` with `key` looks for the feature with the largest value of `key`: here, dwellings divided by residential buildings. La Pola is the municipal capital, with blocks of flats.
:::

2. Count how many residential buildings in Lena have 10 dwellings or more.

:::{dropdown} Answer
```python
sum(1 for f in buildings.getFeatures() if f["numberOfDwellings"] >= 10)
```

```
172
```

Each matching building gives a one, and `sum` adds up the ones.
:::

3. Compare the area of Lena from the sum of the parish areas and from the boundary layer, in square kilometres to one decimal place.

:::{dropdown} Answer
```python
round(sum(f.geometry().area() for f in saved.getFeatures()) / 1_000_000, 1)
```

```
318.4
```

```python
round(next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry().area() / 1_000_000, 1)
```

```
318.4
```

The same: the parish map is fitted to the same municipal boundary.
:::

## Notes and sources

1. Gobierno del Principado de Asturias, SITPA-IDEAS, service "UnidadesAdministrativas": layer "Parroquias", layer description (statistical map, not an official boundary; revised every year; compiled by SADEI; Copyright Text: CC-BY 4.0, Administración del Principado de Asturias). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3> ; <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/layers> (accessed 19.12.2026).
2. Python 3, module `urllib.parse`, function `urlencode`. <https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlencode> (accessed 19.12.2026).
3. QGIS User Guide 4.4, Processing algorithms, Vector general: Join attributes by location; Join attributes by field value. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html> (accessed 19.12.2026).
4. QGIS User Guide 4.4, Processing algorithms, Vector analysis: Statistics by categories. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoranalysis.html> (accessed 19.12.2026).
5. Esri, ArcGIS REST API, "Query (Map Service/Layer)": parameters `where`, `outFields`, `outSR`, `f`, `returnCountOnly`. <https://developers.arcgis.com/rest/services-reference/enterprise/query-map-service-layer/> (accessed 19.12.2026).
6. Code answers obtained by us on 19.12.2026 in QGIS 4.4.0 (macOS) on the residential buildings layer (cadastre, release of 21.08.2026) and the IDEAS service answer of the same day. The cells added later were run in the same place on 27.12.2026.
7. Instituto Nacional de Estadística (INE), "Nomenclátor. Población por unidad poblacional. Metodología": the entidad colectiva de población, a unit between the entidad singular and the municipality, exists in some regions. <https://ine.es/nomenclator/metodologia.htm> (accessed 27.12.2026).
