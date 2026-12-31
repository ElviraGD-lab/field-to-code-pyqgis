---
title: "Distance bands and the table by parish"
---

## Where we left off

Every residential building in Lena now has a distance to the nearest line. The distances layer holds 4183 buildings, each with its number of dwellings (`numberOfDwellings`), the distance from its wall to the axis of the nearest line in metres (`distance_m`), the map that line comes from (`line_source`) and its voltage class (`voltage_class`). The parishes layer holds the 24 parishes of Lena, each with its code (`code`), its name (`topo_ofi`), its number of residential buildings (`count`) and its number of dwellings (`sum`). These parish totals are public: they can be seen on the parish map. All the layers are in EPSG:25830, in metres.

The tool's specification lists the results the tool delivers. Two of them are results of the first version [1]:

- **result 1**: the residential buildings with their distance, distance band and number of dwellings (travel time will be added later);
- **result 3**: a table by sub-area of the municipality, for us by parish. In the specification it has two forms, GeoPackage and CSV; for now it is a CSV file, and the GeoPackage layer with the same totals will come later.

The buildings already have their distance. Two things are missing. The first is the band: in the specification the houses are grouped not by metres but into five distance bands, because the error in the position of a line on a map is a matter of metres. The second is the table itself, and a table that can be published. The layer with every house stays with whoever runs the tool; only totals by territory go out, and totals that rest on fewer than five residential buildings are not shown [1, 2].

Today we give every building its band, build the table "parish × band" and hide numbers in it so that they can be neither read nor obtained by subtraction from the total of a row or a column.

Files and layers of the lesson. Three names are new, and that is what we will call them for the rest of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `buildings_distance` | **distances layer** | the residential buildings of Lena with the distance, map and class of the nearest line, from the buildings file `output/buildings.gpkg` |
| layer `parishes` | **parishes layer** | the 24 parishes of Lena with their totals, from the parishes file `output/parishes.gpkg` |
| `config/distance_bands.csv` in the tool folder `linereach` | **bands file** | settings file: the limits and labels of the five distance bands |
| `scripts/linereach_core.py` | **core** | our rules in plain Python; today one function is added to it |
| `scripts/06_02_bands_table.py` | **table script** | a new script: the band of every building and the table by parish |
| layer `buildings_bands` | **bands layer** | a new layer in the buildings file: the distances layer plus the band of every building; this is result 1 |
| `output/table_by_parish.csv` | **table by parish** | a new file: the residential buildings and dwellings in each parish and band, with the small numbers hidden; this is result 3 |

## Where we are in the project

We recall the whole path, to see why today's step is needed.

LineReach answers one question: which residential buildings stand close to overhead power lines, and how far away help is. The tool counts consequences, not the probability of a fault: where a tree falling on a line, a broken conductor or a fire started by a line would reach houses, and how long a fire engine takes to get to them. This is needed by those who act in advance: the distribution company, to know which line sections to inspect and clear first; the fire service and 112, to know which houses near lines are far from help; the municipality, to know where in its territory there are many such houses.

The work goes in versions. The first version, 0.1, answers the first half of the question: who lives near the lines. For it we already have three maps of the lines of Lena and their comparison, the residential buildings of the cadastre with their number of dwellings, the parishes, and the distance from each building to the nearest line. Today we turn the distance into two results of the first version: a layer in which every building has a distance band, and the table by parish. After that come a map of these results and a check of the distances on the orthophoto. Then version 0.1 will be ready. The second half of the question, the travel time of help, comes in later versions of the tool.

Alongside runs the research, the LineReach study, whose plan was registered in advance [2]. Today's numbers are needed for it too. The share of dwellings closer than 25 metres to a line is the measure the study will calculate for all 78 municipalities of Asturias and compare with the 112 calls about trees on lines, broken conductors and outages. And the table of dwellings by parish, with the cells of fewer than five buildings hidden, is named directly in the plan among the exploratory results for Lena and Cabrales. In the study Lena is the exploratory municipality: on it we build and debug the method, and its numbers do not count as proof.

## What the tool gives to whom

Today we will hide some of the numbers, and a question may come up at once: if the tool is meant to show which houses are at risk, why hide anything? The answer is that the tool has two different results for two different recipients.

```
                     LineReach
                    /         \
      buildings_bands          table_by_parish.csv
      (result 1)               (result 3)
      every building,          totals by parish,
      nothing hidden           small numbers hidden
            |                          |
      112, fire service,       book, website, paper,
      distribution company,    open tables:
      municipality:            anyone
      who acts
```

The diagram reads like this. Two branches come out of the tool.

The left branch is the bands layer, result 1. It holds every residential building: where it stands, how many dwellings it has, how many metres it is from the line, which distance band it is in, which map the nearest line comes from and what voltage class that line is. Nothing in it is hidden. This layer stays with whoever runs the tool: the fire service and 112, the distribution company, the municipality. They are the ones who will act, and they need every house. The tool's specification says exactly this: the fire service and 112 work at the level of buildings, the distribution company at the level of line sections [1].

The right branch is the table by parish, result 3. This is what goes out: into the book, onto the website, into the paper, into open tables, that is, to anyone. Here the numbers that rest on fewer than five residential buildings are not shown. In the specification the recipient of result 3 is the municipality: it is the one that needs totals by sub-area [1]. But a table with the small numbers hidden is also fit for open publication, so in the diagram its recipient is wider.

Why can everything not go out? There are three reasons.

The first is specific houses. A cell "such-and-such parish, closer than 10 metres to a line: 2 buildings, 3 dwellings" in a small village points to specific houses and specific families. Anyone who knows the village will understand who is meant. A neighbour, an insurance company, a buyer of the house will read it as "these houses are in a danger zone". We have no right to mark other people's houses in public.

The second is the study's commitment. The plan, registered before any calculation, says: publications show only totals by territory, and values for a cell or sub-area with fewer than five buildings are not shown [2]. A reviewer of the paper will check that this has been done.

The third is the security of the network. An open, detailed map of "here houses stand under the lines" is useful not only to rescuers. That is why the same plan states that the study does not draw up a ranking of network assets by vulnerability [2].

The public still keeps the main thing, the scale of the problem: how many dwellings in Lena stand near lines, and in which parishes there are many of them. The public does not see addresses. Addresses are seen by those who will act.

## Preparation: two layers and the core

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_distance', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need `buildings_distance` and `parishes`. If the distances layer is missing, we run the distance script `scripts/06_01_distance.py`; if the parishes layer is missing, the parishes script `scripts/05_09_parishes.py`. Then we save the project (**Project → Save**).

We take both layers by name:

```python
buildings = QgsProject.instance().mapLayersByName("buildings_distance")[0]
```

```python
parishes = QgsProject.instance().mapLayersByName("parishes")[0]
```

We ask each of them for its number of features and its coordinate system:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [buildings, parishes]]
```

```
[('buildings_distance', 4183, 'EPSG:25830'), ('parishes', 24, 'EPSG:25830')]
```

And what fields they have:

```python
buildings.fields().names()
```

```
['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class']
```

```python
parishes.fields().names()
```

```
['fid', 'code', 'topo_ofi', 'count', 'sum']
```

`localId` is the cadastral reference of the building, `distance_m` the distance, `numberOfDwellings` the dwellings. For the parishes, `code` is the parish code, `topo_ofi` the official name, and `count` and `sum` the residential buildings and dwellings of the parish.

We bring in the core. We show the console the folder `scripts` and import the module:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

`sys.path` is the list of folders where Python looks for modules; `homePath()` is the project folder, for us `linereach_lena`. After `import`, everything in the core is available through `core.`.

## What we want to know

How many residential buildings and dwellings in each parish of Lena stand in each distance band from the line, and which of these numbers can be published.

The picture of the lesson:

```
buildings_distance (distance_m)                 parishes (code)
        |                                              |
        | band_for_distance (core)                     |
        v                                              |
   band of every building  ---- join by location ------+
        |
        v
   cells: (parish, band) -> [buildings, dwellings]
        |
        | cells_to_hide (core): small numbers, and numbers that subtraction would give
        v
   table_by_parish.csv (result 3)        layer buildings_bands (result 1)
```

The diagram reads from top to bottom. At the top left is the distances layer: every residential building has a distance to the nearest line. The core rule `band_for_distance` turns this distance into a band number. On the right is the parishes layer, with the code of each parish. The join by location gives each building its parish. Then the buildings are sorted into the cells of the table: a cell is a pair "parish, band", and it holds two numbers, buildings and dwellings. The core function `cells_to_hide` marks the cells that must not be shown: small numbers, and those that can be obtained by subtraction from the totals. At the bottom are the two results. On the left, the table by parish `table_by_parish.csv`, result 3, in which these cells are hidden. On the right, the bands layer `buildings_bands`, result 1, with every building: it stays with whoever runs the tool.

Step by step:

1. **The band of one building.** The bands rule is already in the core; we check it on one building and at the limits.
2. **The band of every building.** The same rule in a loop.
3. **The parish of every building.** The buildings get the code of their parish.
4. **The table cells.** We count buildings and dwellings by the pairs "parish, band".
5. **Which numbers cannot be published.** The small ones, and those that can be worked out by subtraction from the public totals.
6. **The rule goes into the core.** A new core function decides which cells to hide.

The new skill of the lesson is a table for publication in which the small numbers are hidden so that they cannot be obtained by subtraction from the total of their row or column. The rule for which cells to hide is a calculation without a map, so it goes into the core. The QGIS layer does what needs a map: it finds the parish of every building.

The check of the lesson: another QGIS tool, `native:statisticsbycategories`, counts the buildings and dwellings by band in its own way, and the sums by parish are compared with the totals of the parishes layer.

## Data for this lesson

There are no new data: we work with the distances layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026) and the parishes layer (IDEAS service, layer Parroquias), all in EPSG:25830. Attributions:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)
```

## Building block 1. The band of one building

The bands are written in the bands file in the tool folder `linereach`. The tool folder sits next to the workspace, so we build the path from the project folder: `parent` is the folder above, that is, the one that holds both.

```python
bands_file = Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv"
```

The core function `read_bands` reads the file, checks it and answers with a list of bands:

```python
bands = core.read_bands(bands_file)
```

```python
len(bands), bands[0]
```

```
(5, DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors'))
```

Five bands. Each is an object of the class `DistanceBand` from the core: number `band`, lower limit `from_m`, upper limit `to_m` and label `label`. All five:

| `band` | `from_m` | `to_m` | `label` |
|---|---|---|---|
| 1 | 0 | 10 | under or beside the conductors |
| 2 | 10 | 25 | very close |
| 3 | 25 | 50 | close |
| 4 | 50 | 100 | near |
| 5 | 100 | none | beyond 100 m |

The bands rule: the lower limit belongs to the band, the upper one does not. A house exactly 10 metres away falls into the second band, not the first. That way every house falls into exactly one band. The last band has no upper limit.

We take the first building of the distances layer:

```python
first = next(buildings.getFeatures())
```

```python
first["distance_m"], first["numberOfDwellings"]
```

```
(15.7, 2)
```

15.7 metres, two dwellings. The core function `band_for_distance` gives its band: it receives a distance and the list of bands and answers with the band number:

```python
core.band_for_distance(first["distance_m"], bands)
```

```
2
```

Band 2, from 10 to 25 metres. We check the rule at the limits: zero, just under ten and exactly ten.

```python
core.band_for_distance(0, bands), core.band_for_distance(9.99, bands), core.band_for_distance(10, bands)
```

```
(1, 1, 2)
```

Zero is the first band, 9.99 is still the first, 10 is already the second. The rule works as written in the specification.

One remark on precision. The field `distance_m` stores the distance to the centimetre, and we take the band from that number. A house at 9.996 metres is recorded as 10.00 and goes into the second band. Half a centimetre means nothing next to the error in the position of the lines on the map: BTN states up to 5 metres, and OpenStreetMap states no accuracy at all.

**In short:** `core.read_bands` gives the five bands from the bands file, `core.band_for_distance` the band number for a distance; the lower limit belongs to the band, the upper one does not.

## Building block 2. The band of every building

Now the same for all the buildings. We put the answers into a dictionary: the key is the cadastral reference, the value is the band. A building has the same cadastral reference in every layer, so through it an answer always finds its building.

```python
building_band = {b["localId"]: core.band_for_distance(b["distance_m"], bands) for b in buildings.getFeatures()}
```

This is a dictionary built in a loop: for each building `b` of the layer, the key is `b["localId"]` and the value is the band of its distance.

```python
len(building_band)
```

```
4183
```

A band for each of the 4183 buildings. How many buildings are in each band? The core has the function `count_by_band` for this: it receives a list of bands, one per building, and answers with a dictionary "band → number of buildings". `values()` returns the values of a dictionary, and `list` makes a list of them:

```python
core.count_by_band(list(building_band.values()))
```

```
{2: 175, 3: 395, 4: 950, 1: 53, 5: 2610}
```

The order of the keys is the order in which the bands appeared in the layer; it does not affect the numbers themselves. We put them in order:

| Band | Distance | Residential buildings |
|---|---|---|
| 1 | from 0 to 10 m | 53 |
| 2 | from 10 to 25 m | 175 |
| 3 | from 25 to 50 m | 395 |
| 4 | from 50 to 100 m | 950 |
| 5 | 100 m and beyond | 2610 |

4183 in all. These are exploratory numbers for Lena. The table script will count the dwellings by band.

**In short:** the dictionary `building_band` holds the band of every building by its cadastral reference; `core.count_by_band` counts the buildings in each band.

## Building block 3. The parish of every building

To count by parish, every building has to know its parish. This is a question of position: which parish the outline of the building stands in. For it there is the Processing tool `native:joinattributesbylocation`; in the **Processing Toolbox** panel it is called **Join attributes by location** [3]. It takes the layer we join to (`INPUT`, for us the buildings) and the layer we take fields from (`JOIN`, for us the parishes). Every building gets the fields of the parish it has the required spatial relationship with.

The line is long, but it is one console entry:

```python
with_parish = processing.run("native:joinattributesbylocation", {"INPUT": buildings, "JOIN": parishes, "PREDICATE": [0], "JOIN_FIELDS": ["code", "topo_ofi"], "METHOD": 2, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parameter | What it means |
|---|---|
| `"INPUT": buildings` | which layer we join to: the buildings of the distances layer |
| `"JOIN": parishes` | where we take the fields from: the parishes |
| `"PREDICATE": [0]` | which spatial relationship: `0` is intersects |
| `"JOIN_FIELDS": ["code", "topo_ofi"]` | which parish fields to write to the building: the code and the name |
| `"METHOD": 2` | if a building intersects two parishes, take the one with the larger shared area: every building falls into exactly one parish |
| `"DISCARD_NONMATCHING": False` | do not throw away buildings without a parish: they stay, with empty fields |
| `"PREFIX": ""` | add nothing to the names of the joined fields |
| `"OUTPUT": "memory:"` | the result is a temporary layer in memory |

```python
with_parish.featureCount(), with_parish.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'code', 'topo_ofi'])
```

The same 4183 buildings, and each has gained `code` and `topo_ofi`. How many buildings are left without a parish?

```python
len([f for f in with_parish.getFeatures() if f["code"] is None])
```

```
2
```

Two. These are the two residential buildings of the Lena cadastre that stand outside the boundary of the municipality: outside the boundary there are no parishes of Lena. We do not lose them; we count them as a separate row of the table, "outside every parish". We do name the number of buildings in this row, two: without it the buildings in the table would not add up to the buildings in the layer. Its dwellings, however, will not appear in the table: the row rests on fewer than five residential buildings, and the rule of the specification applies to it as to any cell.

**In short:** `native:joinattributesbylocation` with `METHOD: 2` gives every building exactly one parish; the 2 buildings outside the boundary are left without a parish and go into a separate row.

## Building block 4. The table cells

The table we want looks like this: the rows are parishes, the columns are bands, and each cell holds two numbers, residential buildings and dwellings.

```
                    band 1   band 2   band 3   band 4   band 5
parish A           [b, d]   [b, d]   [b, d]   [b, d]   [b, d]
parish B           [b, d]   ...
...
outside every
parish             [b, d]   ...                          b: buildings, d: dwellings
```

There are 25 rows: 24 parishes and the row "outside every parish". There are 25 × 5 = 125 cells.

Each cell is convenient to find by the pair "parish code, band number". Python calls a pair of values in round brackets a tuple, and a tuple can be a dictionary key. The value is a list of two numbers: how many buildings and how many dwellings.

```
cells[("331600", 1)] = [20, 117]
        |         |      |    |
     parish     band   buildings dwellings
```

An empty dictionary:

```python
cells = {}
```

And a loop over the buildings with their parish. This is one console entry of four lines; after the last line we press **Enter** once more, on the empty line:

```python
for f in with_parish.getFeatures():
    row = cells.setdefault((f["code"], building_band[f["localId"]]), [0, 0])
    row[0] += 1
    row[1] += f["numberOfDwellings"]
```

| Line | What it does |
|---|---|
| `for f in with_parish.getFeatures():` | each building with its parish, in turn |
| `(f["code"], building_band[f["localId"]])` | the key of the cell: the code of the building's parish and its band from the dictionary `building_band` |
| `cells.setdefault(key, [0, 0])` | the list of the cell; if the cell does not exist yet, first write it with the list `[0, 0]` |
| `row[0] += 1` | one more building in this cell |
| `row[1] += f["numberOfDwellings"]` | and its dwellings |

`setdefault` returns the very list that sits in the dictionary, not a copy. That is why `row[0] += 1` changes the number directly in the cell of the dictionary.

How many cells did we get?

```python
len(cells)
```

```
106
```

106 out of 125. The other 19 cells are empty: in those parishes and bands there are no residential buildings, and the loop never met them.

Did all the buildings and dwellings get into the cells?

```python
sum(row[0] for row in cells.values()), sum(row[1] for row in cells.values())
```

```
(4183, 8196)
```

4183 buildings and 8196 dwellings, exactly as many as in the distances layer.

We look at one parish, La Pola, where the centre of Lena stands. Its totals in the parishes layer:

```python
[(f["code"], f["topo_ofi"], f["count"], f["sum"]) for f in parishes.getFeatures() if f["topo_ofi"] == "POLA, LA"]
```

```
[('331600', 'POLA, LA', 966, 4550.0)]
```

And its cells by band. `cells.get(key, [0, 0])` returns the cell, or `[0, 0]` if it is not there:

```python
[cells.get(("331600", band), [0, 0]) for band in [1, 2, 3, 4, 5]]
```

```
[[20, 117], [27, 48], [52, 215], [136, 462], [731, 3708]]
```

Buildings: 20 + 27 + 52 + 136 + 731 = 966. Dwellings: 117 + 48 + 215 + 462 + 3708 = 4550. The cells of the parish add up to its total.

**In short:** the dictionary `cells`, with the tuple "parish code, band" as its key, holds the buildings and dwellings of each table cell; the cells add up to the totals of the parishes and of the municipality.

## Building block 5. Which numbers cannot be published

The rule is written in the specification and in the study plan, before any calculation: a number is not shown if it rests on fewer than five residential buildings [1, 2]. The idea is simple. In a cell "parish, band 1" with two houses, the number of dwellings tells about two specific houses near the line. Anyone who knows the village will recognise the houses.

The cells with fewer than five buildings:

```python
small = [key for key, row in cells.items() if row[0] < 5]
```

```python
len(small)
```

```
24
```

24 cells with one, two, three or four buildings. And 19 more empty cells, with zero buildings. Zero is also fewer than five, and the rule in the specification is worded exactly that way. Hiding the empty cells also makes sense in substance: if the empty cells were shown as zero and the cells with one house were hidden, every hidden cell would mean "from one to four houses". When the zeros are hidden too, a hidden cell does not tell whether there are any houses there at all.

So we hide 24 + 19 = 43 cells. Is that enough? No, and here is why.

The parish totals are public: they are in the parishes layer and on the parish map. We take the parish of Cabezón:

```python
[(f["code"], f["topo_ofi"], f["count"], f["sum"]) for f in parishes.getFeatures() if f["topo_ofi"] == "CABEZÓN"]
```

```
[('330100', 'CABEZÓN', 55, 57.0)]
```

55 residential buildings, 57 dwellings. In which of its bands are there fewer than five buildings?

```python
[band for band in [1, 2, 3, 4, 5] if cells.get(("330100", band), [0, 0])[0] < 5]
```

```
[1]
```

Only in band 1. We would show the other four cells of Cabezón. Then anyone could take the public total of the parish and subtract the four shown cells from it. We check whether that gives the hidden number. We will not print the numbers themselves: they are not published in the book either. We ask only whether they match.

The public total of dwellings of the parish:

```python
parish_dwellings = [f["sum"] for f in parishes.getFeatures() if f["code"] == "330100"][0]
```

The sum of dwellings in the four shown cells:

```python
shown_dwellings = sum(cells[("330100", band)][1] for band in [2, 3, 4, 5])
```

Total minus what is shown: is it equal to the hidden cell?

```python
parish_dwellings - shown_dwellings == cells.get(("330100", 1), [0, 0])[1]
```

```
True
```

It is. The hidden number is recovered by simple subtraction, and hiding it with the rule "fewer than five" alone is useless.

This always happens when a row (or a column) of the table has exactly one hidden cell and the total of that row (or column) is published. For a row, the total is the parish total. For a column, it is the total of the band over the whole municipality, which we also publish.

```
             band 1  band 2  band 3  band 4  band 5   total (published)
parish        [ ? ]   shown   shown   shown   shown       shown
                ^
                |   total - shown cells = the hidden cell
```

The way out: in such a row, hide one more cell. Then subtraction from the row total gives only the sum of the two hidden cells, not each of them. We take the smallest of the shown cells in the row: it costs the least information. But the newly hidden cell also lies in its column, and that column may now have exactly one hidden cell. So we repeat the check over all the rows and columns until no row and no column is left with a single hidden cell.

**In short:** we hide every cell with fewer than five buildings, empty ones too; and as long as a row or column has exactly one hidden cell, it can be worked out from the public total, and one more cell has to be hidden.

## Building block 6. The rule goes into the core

Which cells to hide is a rule without a map: the input is the dictionary of cells, a list of rows, a list of columns and a threshold. Rules like that live in our core. We add the function `cells_to_hide` to it.

We open `scripts/linereach_core.py` in the console editor (**Open Script…**). In the comment about sources at the top of the file, after the lines about distance bands, we add two lines:

```python
# Small numbers: published tables hide cells with fewer than 5 residential
# buildings, and any cell whose value could be found by subtraction (specification, section 7).
```

And after the function `count_by_band`, before the function `segment_minutes`, we write the new function:

```python
def cells_to_hide(cells: dict[tuple, list[int]], rows: list, columns: list, min_buildings: int = 5) -> list[tuple]:
    """Cells of a table whose numbers are not published.

    cells: (row, column) -> [buildings, dwellings]; a cell that is not there has no buildings.
    First, every cell with fewer than min_buildings buildings is hidden.
    Then, while a row or a column has exactly one hidden cell, its value could be found
    by subtracting the shown cells from the published total, so the shown cell with
    the fewest buildings in that row or column is hidden too.
    """
    hidden = []
    for row in rows:
        for column in columns:
            if cells.get((row, column), [0, 0])[0] < min_buildings:
                hidden.append((row, column))

    lines = [[(row, column) for column in columns] for row in rows]       # one list per row
    lines += [[(row, column) for row in rows] for column in columns]      # one list per column
    changed = True
    while changed:
        changed = False
        for line in lines:
            hidden_here = [key for key in line if key in hidden]
            shown_here = [key for key in line if key not in hidden]
            if len(hidden_here) == 1 and shown_here:
                hidden.append(min(shown_here, key=lambda key: cells[key][0]))
                changed = True
    return hidden
```

We save the file (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux).

We go through it in parts. The first part is the first step of the rule:

| Line | What it does |
|---|---|
| `def cells_to_hide(cells, rows, columns, min_buildings=5)` | the function receives the dictionary of cells, a list of rows (for us parish codes), a list of columns (band numbers) and a threshold; if the threshold is not given, it is 5 |
| `-> list[tuple]` | a hint: the function answers with a list of tuples, the keys of the hidden cells |
| `hidden = []` | the list of hidden cells, empty for now |
| two nested `for` | all the pairs "row, column", that is, all 125 cells, empty ones included |
| `cells.get((row, column), [0, 0])[0]` | the number of buildings in the cell; an empty cell is not in the dictionary, and `get` gives `[0, 0]` |
| `if ... < min_buildings: hidden.append(...)` | below the threshold: we hide the cell |

The second part is the lines of the table. A line is one row or one column, a list of the keys of its cells:

| Line | What it does |
|---|---|
| `lines = [[(row, column) for column in columns] for row in rows]` | the list of the rows of the table: for each parish, the five keys of its cells |
| `lines += [[(row, column) for row in rows] for column in columns]` | add the columns to it: for each band, 25 keys; `+=` on a list appends at the end |

The third part is repetition, for as long as there is something to hide. Here there is a new word, `while`. A `for` loop goes through a ready list and knows how many steps there will be. A `while` loop repeats its lines as long as a condition is true, and how many steps there will be is not known in advance [4].

```
changed = True
while changed:            <- go on while the last pass changed something
    changed = False       <- this pass has changed nothing yet
    for every line:
        exactly one hidden cell and some shown ones?
            hide the smallest shown cell
            changed = True    <- so one more pass is needed
```

| Line | What it does |
|---|---|
| `changed = True` | so that the loop starts |
| `while changed:` | repeat as long as something was hidden on the previous pass |
| `changed = False` | at the start of a pass: nothing hidden yet |
| `hidden_here`, `shown_here` | the hidden and the shown cells of this line |
| `if len(hidden_here) == 1 and shown_here:` | exactly one hidden cell, and something left to hide |
| `min(shown_here, key=lambda key: cells[key][0])` | the shown cell with the fewest buildings; `lambda` is a small function written on the spot: given the key of a cell, it answers with its number of buildings |
| `changed = True` | after this another pass is needed |
| `return hidden` | when a pass has changed nothing, every line is in order: we return the list |

Why must the loop end? Every pass that changes something hides at least one new cell, and the number of cells is finite, 125. In the worst case everything will be hidden, and then there will be nothing left to change.

The console keeps in memory the version of the core it read at `import`. To make it read the corrected file, we need `importlib.reload`:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../linereach_lena/scripts/linereach_core.py'>
```

In place of `...` the path to the workspace will be different on each computer.

The rows of the table are the codes of the 24 parishes and the row "outside every parish", which has no code, `None`:

```python
codes = [f["code"] for f in parishes.getFeatures()] + [None]
```

```python
len(codes)
```

```
25
```

Which cells to hide:

```python
hidden = core.cells_to_hide(cells, codes, [1, 2, 3, 4, 5])
```

```python
len(hidden)
```

```
55
```

55 cells. Of these, by the first step, "fewer than five buildings":

```python
len([key for key in hidden if cells.get(key, [0, 0])[0] < 5])
```

```
43
```

43, the same 24 small and 19 empty ones. Another 12 cells are hidden by the second step, so that the hidden ones cannot be obtained by subtraction from the total of a row or a column.

What happened to Cabezón?

```python
[band for band in [1, 2, 3, 4, 5] if ("330100", band) in hidden]
```

```
[1, 2, 5]
```

Band 1 is hidden by the first step. Where do the other two come from? We go through the rule.

After the first step the row of Cabezón had one hidden cell, band 1. The rule hides the smallest of the shown cells in the row. Which cell that is, we ask without printing the numbers themselves:

```python
min([b for b in [2, 3, 4, 5]], key=lambda b: cells[("330100", b)][0])
```

```
2
```

Band 2. Now the columns. How many cells in each column the first step hid:

```python
{band: len([c for c in codes if cells.get((c, band), [0, 0])[0] < 5]) for band in [1, 2, 3, 4, 5]}
```

```
{1: 23, 2: 12, 3: 5, 4: 2, 5: 1}
```

In the column of band 5, after the first step, one cell is hidden, and we publish the total of band 5 for the whole of Lena. It is the cell of the row "outside every parish":

```python
cells.get((None, 5), [0, 0])[0] < 5
```

```
True
```

So in column 5 one more cell has to be hidden, the smallest of the shown ones:

```python
min([c for c in codes if cells.get((c, 5), [0, 0])[0] >= 5], key=lambda c: cells[(c, 5)][0])
```

```
'330100'
```

That is Cabezón. This is how bands 2 and 5 of the parish came to be hidden.

We check the main thing: is there a row or column left with a single hidden cell? The rows:

```python
[code for code in codes if len([b for b in [1, 2, 3, 4, 5] if (code, b) in hidden]) == 1]
```

```
[]
```

The columns:

```python
[b for b in [1, 2, 3, 4, 5] if len([code for code in codes if (code, b) in hidden]) == 1]
```

```
[]
```

Both lists are empty. And La Pola, with many houses, was not touched by the rule:

```python
[(band, cells.get(("331600", band), [0, 0]), ("331600", band) in hidden) for band in [1, 2, 3, 4, 5]]
```

```
[(1, [20, 117], False), (2, [27, 48], False), (3, [52, 215], False), (4, [136, 462], False), (5, [731, 3708], False)]
```

**In short:** `core.cells_to_hide` hides the cells below the threshold and then, as long as a row or column has a single hidden cell, hides the smallest shown one; in the table of Lena, 55 cells out of 125 are hidden.

## Into the script file

We gather everything into the table script. What is new in it compared with the console:

- **The field `band` in a new layer.** As with the fields of the distances layer: `native:fieldcalculator` makes a copy of the layer with an empty field, and `changeAttributeValues` writes the bands into it in one call. Field type `1` is a whole number.
- **The parish is found for the bands layer**, and the band of a cell is taken from its field `band`.
- **The rows of the table in alphabetical order.** `sorted` puts the pairs "name, code" in order of parish name; the row "outside every parish" is added at the end.
- **The table is a list of dictionaries**, one dictionary per cell: parish code, name, band number and label, buildings, dwellings and the mark `hidden`.
- **A hidden cell has empty buildings and dwellings and `hidden` = `yes`.** Why not write "<5"? The threshold applies to buildings, not to dwellings. A hidden cell may have three buildings and forty dwellings, and "<5" in the dwellings column would be untrue.
- **Writing the CSV.** `csv.DictWriter` writes dictionaries as lines of a file [4]: `fieldnames` are the names of the columns in order, `writeheader()` writes the first line with the names, `writerows(table)` all the rows of the table. `newline=""` when opening the file is needed by the module `csv`, so that the lines are not separated by extra empty lines on Windows.
- **Checks of the result:** the dwellings of all the cells equal the dwellings of all the buildings; the table has 25 × 5 rows; no row and no column has a single hidden cell.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` in the workspace under the name `06_02_bands_table.py`. This is the **table script**; that is what we will call it for the rest of the book.

```python
# Distance band of every residential building, and the table of buildings and dwellings
# by parish and band, with the small numbers hidden so that they cannot be found again.
# Saves the layer buildings_bands to output/buildings.gpkg and the table to output/table_by_parish.csv.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers buildings_distance and parishes in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
min_buildings = 5                        # fewer residential buildings than this: the numbers are hidden
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
project_folder = Path(project.homePath())
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
buildings_file = project_folder / "output" / "buildings.gpkg"
table_file = project_folder / "output" / "table_by_parish.csv"

# Check the input
layers = {}
for name in ["buildings_distance", "parishes"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["buildings_distance"]
parishes = layers["parishes"]
bands = core.read_bands(bands_file)
print(f"buildings: {buildings.featureCount()}, parishes: {parishes.featureCount()}, bands: {len(bands)}")

# Calculate
building_band = {}                       # localId -> band
for building in buildings.getFeatures():
    band = core.band_for_distance(building["distance_m"], bands)
    if band is None:
        raise ValueError(f"no band for the distance {building['distance_m']}")
    building_band[building["localId"]] = band

buildings_bands = processing.run("native:fieldcalculator", {
    "INPUT": buildings,
    "FIELD_NAME": "band",
    "FIELD_TYPE": 1,                     # 1: whole number
    "FIELD_LENGTH": 2,
    "FIELD_PRECISION": 0,
    "FORMULA": "NULL",                   # empty for now, filled from building_band below
    "OUTPUT": "memory:",
})["OUTPUT"]
buildings_bands.setName("buildings_bands")
position = buildings_bands.fields().indexOf("band")
changes = {f.id(): {position: building_band[f["localId"]]} for f in buildings_bands.getFeatures()}
buildings_bands.dataProvider().changeAttributeValues(changes)

with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings_bands,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]

cells = {}                               # (parish code, band) -> [buildings, dwellings]
for feature in with_parish.getFeatures():
    row = cells.setdefault((feature["code"], feature["band"]), [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]

parish_rows = sorted((f["topo_ofi"], f["code"]) for f in parishes.getFeatures())
parish_rows.append(("outside every parish", None))
codes = [code for name, code in parish_rows]
band_numbers = [band.band for band in bands]
hidden = core.cells_to_hide(cells, codes, band_numbers, min_buildings)

table = []                               # one row per parish and band
for parish_name, code in parish_rows:
    for band in bands:
        n_buildings, n_dwellings = cells.get((code, band.band), [0, 0])
        is_hidden = (code, band.band) in hidden
        table.append({
            "parish_code": code if code is not None else "",
            "parish": parish_name,
            "band": band.band,
            "band_label": band.label,
            "buildings": "" if is_hidden else n_buildings,
            "dwellings": "" if is_hidden else n_dwellings,
            "hidden": "yes" if is_hidden else "no",
        })

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_cells = sum(row[1] for row in cells.values())
if in_cells != all_dwellings:
    raise ValueError(f"dwellings in the table {in_cells} != dwellings by building {all_dwellings}")
if len(table) != len(parish_rows) * len(bands):
    raise ValueError(f"{len(table)} rows, expected {len(parish_rows) * len(bands)}")
for code in codes:
    if len([band for band in band_numbers if (code, band) in hidden]) == 1:
        raise ValueError(f"parish {code}: one hidden cell could be found by subtraction")
for band in band_numbers:
    if len([code for code in codes if (code, band) in hidden]) == 1:
        raise ValueError(f"band {band}: one hidden cell could be found by subtraction")
print(f"buildings_bands: {buildings_bands.featureCount()} buildings, {buildings_bands.crs().authid()}")
print("  by band, all of Lena:")
for band in bands:
    n_buildings = sum(row[0] for (code, b), row in cells.items() if b == band.band)
    n_dwellings = sum(row[1] for (code, b), row in cells.items() if b == band.band)
    print(f"    {band.band} {band.label:31} {n_buildings:5} buildings {n_dwellings:5} dwellings")
print(f"table: {len(table)} rows ({len(parish_rows)} parish rows x {len(bands)} bands), dwellings {in_cells} = {all_dwellings}")
small = len([key for key in hidden if cells.get(key, [0, 0])[0] < min_buildings])
print(f"  hidden: {len(hidden)} rows ({small} with fewer than {min_buildings} residential buildings, {len(hidden) - small} so that they cannot be found by subtraction)")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_bands],
    "OUTPUT": str(buildings_file),
    "OVERWRITE": False,
})
print(f"saved: {buildings_file.name}, layer {buildings_bands.name()}")

with open(table_file, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
    writer.writeheader()
    writer.writerows(table)
print(f"saved: {table_file.name}, {len(table)} rows")

if project.mapLayersByName("buildings_bands"):
    print("the project already has the layer buildings_bands: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{buildings_file}|layername=buildings_bands", "buildings_bands", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_bands did not open from {buildings_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_bands, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

A few lines that were not in the console:

| Line | What it does |
|---|---|
| `min_buildings = 5` | the threshold at the start of the script, in the data section: this shows which threshold the table was made with |
| `"FIELD_TYPE": 1` | the type of the new field is a whole number; for the distance it was `0`, a decimal |
| `sorted((f["topo_ofi"], f["code"]) for f in ...)` | the pairs "name, code"; `sorted` compares pairs by their first element, the name |
| `codes = [code for name, code in parish_rows]` | the codes in the same order as the rows of the table; the last one is `None` |
| `code if code is not None else ""` | in the file, the row "outside every parish" has an empty code, not the word `None` |
| `"" if is_hidden else n_buildings` | a hidden cell gets an empty value |
| `list(table[0].keys())` | the column names are the keys of the first dictionary of the table, in order |
| `with open(table_file, "w", encoding="utf-8", newline="") as f:` | open the file for writing (`"w"`) in UTF-8 encoding; if the file exists, it is written afresh |
| `(code, b), row in cells.items()` | each tuple key is unpacked straight away into code and band |

## Running it

We save the table script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

```
buildings: 4183, parishes: 24, bands: 5
buildings_bands: 4183 buildings, EPSG:25830
  by band, all of Lena:
    1 under or beside the conductors     53 buildings   151 dwellings
    2 very close                        175 buildings   246 dwellings
    3 close                             395 buildings   569 dwellings
    4 near                              950 buildings  1344 dwellings
    5 beyond 100 m                     2610 buildings  5886 dwellings
table: 125 rows (25 parish rows x 5 bands), dwellings 8196 = 8196
  hidden: 55 rows (43 with fewer than 5 residential buildings, 12 so that they cannot be found by subtraction)
saved: buildings.gpkg, layer buildings_bands
saved: table_by_parish.csv, 125 rows
added to the project: buildings_bands, 4183 features, EPSG:25830
```

The buildings by band are the same as in the console. We save the project (**Project → Save**). On a second run the last line will be `the project already has the layer buildings_bands: nothing to add`, and the table file will be written afresh.

How to read these numbers. These are exploratory numbers for Lena: under the plan of the LineReach study they do not count as proof. Closer than 10 metres to the axis of a line stand 53 residential buildings with 151 dwellings. Closer than 25 metres, in bands 1 and 2, there are 228 buildings and 397 dwellings. The distance is measured to the axis of the line, while the conductors hang on both sides of it, so for high-voltage lines the real distance to a conductor is smaller than the recorded one (assumption A2).

In the table by parish, 55 cells out of 125 are hidden.

## Checking the result a second way

**The bands with another tool.** `native:statisticsbycategories`, in the **Processing Toolbox** panel **Statistics by categories** [3], groups the features of a layer by the value of a field and counts for each group the number of features (`count`) and the sum of another field (`sum`). It knows nothing of our dictionary.

The saved bands layer:

```python
saved = QgsProject.instance().mapLayersByName("buildings_bands")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

We group by the field `band` and sum the dwellings:

```python
by_category = processing.run("native:statisticsbycategories", {"INPUT": saved, "VALUES_FIELD_NAME": "numberOfDwellings", "CATEGORIES_FIELD_NAME": ["band"], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
[(f["band"], f["count"], int(f["sum"])) for f in by_category.getFeatures()]
```

```
[(1, 53, 151), (2, 175, 246), (3, 395, 569), (4, 950, 1344), (5, 2610, 5886)]
```

The same buildings and dwellings in each band as the script printed.

**The table from the file itself.** We read the table by parish the way anyone who receives it will read it. The module `csv` has to be imported in the console:

```python
import csv
```

```python
table_file = Path(QgsProject.instance().homePath()) / "output" / "table_by_parish.csv"
```

`csv.DictReader` reads the lines of a file as dictionaries, with the names from the first line as keys. One console entry of two lines; after the last line we press **Enter** once more, on the empty line:

```python
with open(table_file, encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
```

```python
len(rows), rows[0]
```

```
(125, {'parish_code': '330100', 'parish': 'CABEZÓN', 'band': '1', 'band_label': 'under or beside the conductors', 'buildings': '', 'dwellings': '', 'hidden': 'yes'})
```

125 rows. The first is Cabezón, band 1, hidden. From a file every value comes as text: `'1'`, not `1`.

How many rows are hidden?

```python
len([r for r in rows if r["hidden"] == "yes"])
```

```
55
```

As in the console. Which parishes are shown in band 1, right next to the lines?

```python
[r["parish"] for r in rows if r["band"] == "1" and r["hidden"] == "no"]
```

```
['CAMPUMANES', 'POLA, LA']
```

Only two, Campumanes and La Pola. In the other parishes there are fewer than five residential buildings right next to the lines, or none at all.

The rows of La Pola:

```python
[(r["band"], r["buildings"], r["dwellings"]) for r in rows if r["parish"] == "POLA, LA"]
```

```
[('1', '20', '117'), ('2', '27', '48'), ('3', '52', '215'), ('4', '136', '462'), ('5', '731', '3708')]
```

And Cabezón:

```python
[(r["band"], r["buildings"], r["dwellings"], r["hidden"]) for r in rows if r["parish"] == "CABEZÓN"]
```

```
[('1', '', '', 'yes'), ('2', '', '', 'yes'), ('3', '9', '9', 'no'), ('4', '27', '26', 'no'), ('5', '', '', 'yes')]
```

Three cells of Cabezón are empty. From the parish total, 57 dwellings, subtraction now gives only the sum of the three hidden cells, not each of them. In band 4 there are fewer dwellings than buildings: some residential buildings of the cadastre have no dwellings.

**Parish sums against the parishes layer.** For each parish we add up the dwellings of its five cells and compare them with the total `sum` of the parishes layer; the list will contain the parishes where they differ:

```python
[f["topo_ofi"] for f in parishes.getFeatures() if f["sum"] != sum(cells.get((f["code"], band), [0, 0])[1] for band in [1, 2, 3, 4, 5])]
```

```
[]
```

The list is empty: for all 24 parishes the cells add up exactly to the total. This is the check "Sums" from the tool's check rules, only applied to the table cells.

**By eye.** We open the table by parish in VS Code: **File → Open…**, the file `output/table_by_parish.csv` in the workspace. It is plain text. The first line holds the column names, then come 125 lines; in the hidden ones there is nothing between the commas:

```
parish_code,parish,band,band_label,buildings,dwellings,hidden
330100,CABEZÓN,1,under or beside the conductors,,,yes
330100,CABEZÓN,2,very close,,,yes
330100,CABEZÓN,3,close,9,9,no
```

## Recording the rule in the specification

The second step of the rule is new in the tool, and it has to be recorded in the specification: the specification is the only description of what the tool does. We open the tool folder `linereach` in VS Code, the file `docs/SPEC.md`, section `7. Privacy`. After the text that is there, we add:

```markdown
If a table is published together with its totals, more cells are hidden: while a row or a column has exactly one hidden cell, the shown cell with the fewest buildings in it is hidden too, so that no hidden number can be found by subtraction.
```

At the top of the file we raise the version number and put the date.

The rule concerns the study too: its plan says that no value is published for a cell or sub-area with fewer than five buildings [2]. That stays in force, and the second step only makes the rule stricter. Such clarifications are written into the study's registration log, the file `docs/OSF-LOG.md` in the LineReach repository [7], dated the day they are made. We keep this log, for the registered LineReach study; anyone repeating the work on other data without a registered study does not need to keep one. Our entry:

```markdown
- 20 December 2026. NOTE (privacy, section 15). Tables by sub-area are published together with their totals, so besides the cells with fewer than 5 residential buildings, more cells are hidden: while a row or a column has exactly one hidden cell, the shown cell with the fewest buildings in it is hidden too, so that no hidden number can be found by subtraction. The registered rule holds; this makes it stricter. To be stated in the update of the registration.
```

We record the change to the specification in the history. In the VS Code terminal:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/SPEC.md
```

```bash
git commit -m "Specification: hidden cells cannot be found by subtraction"
```

```bash
git push
```

## Did you know

Statistical offices hide small numbers in tables by the same scheme, in two steps, and their steps have the same names as ours. Hiding the risky cells is primary suppression. Hiding additional cells, so that the risky ones cannot be worked out from the totals, is secondary suppression. The European statistical offices have gathered these methods into a common handbook [5]. It also explains why the second step exists: additional cells are hidden so that the risky ones cannot be derived by subtraction from the published totals. Our parish and band totals are public, so we need it.

Our second step is the simplest variant: it looks at each row and each column separately. So it promises exactly that much: a hidden number cannot be obtained by subtraction from the total of a single row or a single column. The script itself checks this: no row and no column is left with a single hidden cell. Against a calculation that uses several totals at once, adding and subtracting row and column totals together, this rule gives no guarantee. Nor does it cover one simple case: if subtraction gives zero as the sum of the hidden cells of a row, all of them are clearly empty. And one more: subtraction from the total of a row always gives the sum of its hidden cells, and that sum can itself be below five buildings. In the table of Lena this happens in eight of the 24 parishes. Then the sum of neighbouring hidden bands, "closer than 25 metres" for example, can be found, though not each cell separately. Statistical offices use programs for this, τ-ARGUS for example: they choose the additional cells with all the totals of the table in view, and so as to lose as little information as possible [5]. The same handbook describes how a protected table is checked: for every hidden cell, all the totals are used to calculate the limits between which its value lies. Our script has no such full check; a table that an office or a company is going to publish is worth putting through such a program.

## Programmer's secrets

**A tuple is the key for a table.** When a value depends on two things, parish and band, a two-part key is simpler than two nested dictionaries: `cells[("331600", 1)]` reads just like the cell where a row and a column cross.

**"While something changes" is for rules that set each other off.** A newly hidden cell can spoil a neighbouring line. Rules like that are checked in passes until a pass changes nothing. The main thing is to make sure the loop ends: here every pass hides at least one cell, and their number is finite.

**Empty is more honest than approximate.** An empty cell marked `hidden` says exactly what is the case: the number is not published. "<5" in a column the threshold does not apply to would say something untrue.

**Public numbers go through one place.** Everything that goes out passes through one function, `cells_to_hide`. If the rule changes, it is changed in one place, not in every script.

## New terms

| Term | What it means |
|---|---|
| distance band | one of the five ranges of distance to the line from the bands file; the lower limit belongs to it, the upper one does not |
| table cell | where a row (a parish) and a column (a band) cross: buildings and dwellings |
| tuple as a dictionary key | a key made of several values: `cells[("331600", 1)]` |
| primary suppression | hiding the cells with fewer buildings than the threshold |
| secondary suppression | hiding more cells, so that the hidden ones cannot be worked out from the public totals |
| `while condition:` | repeat the lines of the loop as long as the condition is true |
| `cells_to_hide` | a core function: which table cells not to publish |
| `csv.DictWriter(f, fieldnames=...)` | writes dictionaries as lines of a CSV file |
| `writeheader()`, `writerows(list)` | write the line of column names; write all the rows |
| `native:statisticsbycategories` | a Processing tool: the number of features and the sum of a field for each value of another field |

## If something goes wrong

**`AttributeError: module 'linereach_core' has no attribute 'cells_to_hide'`** when calling the function in the console or running the table script. The core was imported before we added the function, and the console keeps the old version. We save the core file, run `importlib.reload(core)` and try again.

**`TypeError: '<' not supported between instances of 'NoneType' and 'str'`** if we try to put the keys of the dictionary of cells in order, for example `sorted(cells)`. The row "outside every parish" has the code `None`, while the parish codes are text, and Python cannot compare `None` with text. That is why in the script we sort the pairs "name, code" by name and add the row "outside every parish" at the end separately.

**`ValueError: the project has no layer buildings_distance: run the script that makes it first`**: the project has no distances layer. We run the distance script, save the project and run the table script again. The same goes for the parishes layer and the parishes script.

## Your data

The table script works for any municipality that has a distances layer and a layer of sub-areas named `parishes` with the fields `code` and `topo_ofi`. On other data we look at three things.

**How many cells are hidden.** If most of the table is hidden, the sub-areas are too small for five bands. Then the table for those sub-areas is better given with fewer bands, leaving the fine detail to the buildings layer, which we have anyway.

**Another threshold.** The threshold is at the start of the script, `min_buildings`. If an organisation has a stricter rule, ten buildings for example, one line changes. How this would affect Lena can be asked of the core function directly in the console, passing the threshold as the last argument:

```python
len(core.cells_to_hide(cells, codes, [1, 2, 3, 4, 5], 10))
```

```
62
```

With a threshold of 10 there are 62 hidden cells out of 125, seven more than with a threshold of 5.

**Other sub-areas.** Instead of parishes there may be census tracts or districts. The script looks in the project for a layer named `parishes` and takes two fields from it: the code, `code`, and the name, `topo_ofi`. If the names are different, they change in five places in the script: the layer name in the list of the input check `["buildings_distance", "parishes"]` and in the line `parishes = layers["parishes"]`; the field names in `JOIN_FIELDS`, in `feature["code"]` in the loop over the cells, and in the line `parish_rows`.

## Three questions to think about

1. Why is it not enough to hide the cells with fewer than five buildings?

:::{dropdown} Answer
Because the parish and band totals are public. If a row or column has exactly one hidden cell, its number is obtained by subtracting the shown cells from the total. That is what happened with Cabezón: the parish total minus four shown cells gave the hidden number. So we hide one more cell, and subtraction gives only the sum of the two hidden ones.
:::

2. Why hide the empty cells too, those with zero buildings?

:::{dropdown} Answer
The rule in the specification says "fewer than five", and zero is fewer than five. And in substance: if the zeros were shown, every hidden cell would mean "from one to four houses". When the empty cells are hidden too, a hidden cell does not tell whether there are any houses there at all.
:::

3. Why do we write an empty value and the mark `hidden` in a hidden cell, and not "<5"?

:::{dropdown} Answer
The threshold applies to the number of buildings, but the cell holds two numbers. A hidden cell may have three buildings and many dwellings, a block of flats for example. "<5" in the dwellings column would be untrue. An empty value with the mark says exactly what is the case: the number is not published.
:::

## Three exercises

1. Using the dictionary of cells, count how many dwellings in the whole of Lena are closer than 25 metres to a line, that is, in bands 1 and 2.

:::{dropdown} Answer
```python
sum(row[1] for (code, band), row in cells.items() if band <= 2)
```

```
397
```

We unpack the key of each cell into code and band and take the cells with a band no greater than 2. 397 dwellings, the same 151 + 246 that the script printed. What share of all the dwellings of Lena this is, as a percentage:

```python
round(sum(row[1] for (code, band), row in cells.items() if band <= 2) / sum(row[1] for row in cells.values()) * 100, 1)
```

```
4.8
```

4.8% of the dwellings of Lena stand closer than 25 metres to the axis of a line. This is an exploratory number.
:::

2. How many residential buildings in band 1 got their nearest line from the OpenStreetMap map, and how many from the BTN map? Use the bands layer `saved`.

:::{dropdown} Answer
```python
len([f for f in saved.getFeatures() if f["band"] == 1 and f["line_source"] == "OSM"]), len([f for f in saved.getFeatures() if f["band"] == 1 and f["line_source"] == "BTN"])
```

```
(28, 25)
```

28 and 25: 53 in all. For the houses closest to the lines, the nearest line comes almost equally from both maps. Without the OpenStreetMap map these 28 houses would have got the distance to the nearest BTN line, which for them is greater.
:::

3. The core is brought in. Which BTN voltage class does an OpenStreetMap line with the tag `voltage` = `"132000"` belong to?

:::{dropdown} Answer
```python
core.voltage_class(core.parse_voltage("132000"))
```

```
'02'
```

`parse_voltage` turns the volts into kilovolts, 132 kV, and `voltage_class` puts them in class `02`, from 100 to 150 kV.
:::

## Notes and sources

1. LineReach, specification `docs/SPEC.md`: section 4 (distance bands, the limits rule), section 5 (results 1 and 3), section 7 (small numbers are not published). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. LineReach study, registration on OSF (the record is dated 7 December 2026): "Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan", section 15: "no value is shown for a cell or sub-area with fewer than 5 buildings". <https://doi.org/10.17605/OSF.IO/2CF6X>
3. QGIS User Guide 4.4, Processing algorithms: Vector general, Join attributes by location. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html#join-attributes-by-location> ; Vector analysis, Statistics by categories. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoranalysis.html#statistics-by-categories> (accessed 20.12.2026).
4. Python Software Foundation, The Python Language Reference, "The while statement". <https://docs.python.org/3/reference/compound_stmts.html#the-while-statement> ; The Python Tutorial, "Tuples and Sequences". <https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences> ; "csv — CSV File Reading and Writing", `csv.DictWriter`. <https://docs.python.org/3/library/csv.html#csv.DictWriter> (accessed 20.12.2026).
5. A. Hundepool, J. Domingo-Ferrer, L. Franconi, S. Giessing, R. Lenz, J. Naylor, E. Schulte Nordholt, G. Seri, P.-P. de Wolf, R. Tent, A. Młodak, J. Gussenbauer, K. Wilak, *Handbook on Statistical Disclosure Control*, second edition, 2026 (on the title page: "2026, June"). Chapter 5 "Frequency tables", section 5.3 "Methods": primary and secondary suppression, in brief. <https://sdctools.github.io/HandbookSDC/05-frequency-tables.html> ; chapter 4 "Magnitude tabular data", sections 4.2.2 "Secondary tabular data protection methods" and 4.3 "The τ-ARGUS Implementation of Cell Suppression": secondary suppression in detail, the limits within which a hidden cell can be calculated, and the program τ-ARGUS. <https://sdctools.github.io/HandbookSDC/04-magnitude-tabular-data.html> (accessed 27.12.2026).
6. The code answers were obtained by us on 20.12.2026 in QGIS 4.4.0 (macOS) on the distances layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026) and the parishes layer (IDEAS service, queried on 19.12.2026).
7. LineReach, registration log of the study `docs/OSF-LOG.md`, entry "20 December 2026. NOTE (privacy, section 15)". <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
