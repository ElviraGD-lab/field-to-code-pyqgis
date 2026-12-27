---
title: "Three maps, six directions"
---

## Where we left off

The lines file holds three maps of the same ground, Lena and the 1 km zone around it: BTN (57 lines, 221.8 km), OpenStreetMap (132 lines, 231.0 km) and the regional map IDEAS 1:5000 (381 lines, 252.5 km). Two of them, BTN and OpenStreetMap, we have already compared. We marked every line of one map with points every 5 metres, found for each point the distance to the nearest line of the other map through the spatial index, and counted the share of points closer than 5 and 10 metres. The result: for 83.0% of the length of the BTN lines an OpenStreetMap line is no more than 5 metres away, for 86.9% no more than 10; in the other direction, 80.2% and 84.4%.

The IDEAS map has not been compared with anything yet. Today we compare all three maps with one another, each with the other two, and write the comparison into a script so that the tool can repeat it for any municipality.

Files and layers of the lesson:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| `output/lines.gpkg` | **lines file** | result file: the lines in the zone, one layer per source |
| layers `lines_btn`, `lines_osm`, `lines_ideas` | **BTN lines layer**, **OSM lines layer**, **IDEAS lines layer** | the lines of the three maps in the 1 km zone |
| `scripts/05_06_compare_lines.py` | **map comparison script** | a new script: compares the three maps, each with the other two |

## Preparation: three layers

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [4]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need all three lines layers: `lines_btn`, `lines_osm`, `lines_ideas`.

**If a layer is missing**, we run the script that makes it, the BTN lines script, the OSM lines script or the IDEAS lines script (which needs the internet), and save the project.

We take the layers by name. `mapLayersByName` answers with a list of the layers with that name, and `[0]` takes the first:

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
lines_ideas = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

We check the number of lines and the coordinate system:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm, lines_ideas]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830'), ('lines_ideas', 381, 'EPSG:25830')]
```

And the length of each map in kilometres, rounded to tenths (`round(number, 1)`):

```python
[round(sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000, 1) for layer in [lines_btn, lines_osm, lines_ideas]]
```

```
[221.8, 231.0, 252.5]
```

All three are in EPSG:25830, in metres. IDEAS has three times as many lines as OpenStreetMap, but its length is only 21 km greater: its lines are shorter on average.

## What we want to know

How far the three maps agree with one another, each with the other two.

Why can we not make do with one number per pair of maps? Because the question "is there a line of the other map nearby" is not symmetric. We take two maps, A and B. If A has a line that B does not, then in the direction "from A to B" its points are left without a match, while in the direction "from B to A" it simply does not appear: B has no points where it has no lines. So we count every pair in both directions.

```text
                      to BTN       to OSM       to IDEAS
      from BTN          -          BTN->OSM     BTN->IDEAS
      from OSM       OSM->BTN         -         OSM->IDEAS
      from IDEAS    IDEAS->BTN   IDEAS->OSM         -

3 maps x 2 others = 6 directions; a map is not compared with itself
```

Three maps, each with two others: six directions. For each, the share of points closer than 5 and closer than 10 metres, and how many kilometres of line are left without a match beyond 10 metres. The tolerances of 5 and 10 metres are set in the plan of the LineReach study [1].

The lesson has three questions:

1. How to write one function that compares any pair of maps.
2. How to go through all six directions without writing the code six times.
3. How to check that the general function counts the same as what we counted before, and that its numbers are right.

The new code belongs to the QGIS layer: it works with layers and geometry. At the end of the lesson it goes into the map comparison script.

The check of the lesson: the direction BTN → OpenStreetMap gives the same 83.0% and 86.9%, and one new number, BTN → IDEAS within 10 m, matches a second way, through a buffer and a clip.

## Data for this lesson

There are no new data: we work with the BTN lines layer (release of 26.06.2026), the OSM lines layer (data up to 13.12.2026) and the IDEAS lines layer (survey of 2003) from the lines file, all in EPSG:25830. Source attributions: "Obra derivada de BTN 2026 CC-BY 4.0 ign.es"; "© OpenStreetMap contributors", <https://www.openstreetmap.org/copyright>; "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)".

## The picture of the lesson

```text
three layers  ->  points every 5 m  ->  one function for any pair  ->  6 directions  ->  table
  BTN              BTN points            nearest_distances(          BTN->OSM ...      within 5 m
  OSM              OSM points               points, lines)           ...               within 10 m
  IDEAS            IDEAS points                                       IDEAS->OSM        beyond 10 m, km
```

The comparison method is the same as for two maps. There is one new thing in the lesson: code that does not know in advance which maps it compares. We give it maps, and it compares them.

## Building block 1. The maps in one dictionary

The three layers sit under three names: `lines_btn`, `lines_osm`, `lines_ideas`. To go through them in a loop, we gather them into a dictionary. The key is the short name of the map, the value is the layer itself:

```python
layers = {"BTN": lines_btn, "OSM": lines_osm, "IDEAS": lines_ideas}
```

A dictionary value can be anything, not only a number or text. Here the values are QGIS layers. By the key we get the layer and ask it whatever we want:

```python
layers["IDEAS"].featureCount()
```

```
381
```

`list(dictionary)` gives the list of keys, in the order we wrote them:

```python
list(layers)
```

```
['BTN', 'OSM', 'IDEAS']
```

The loop `for name in layers:` goes through these three names in turn.

**In short:** the dictionary `layers` links the short name of a map to its layer; from here on all the code works with the names `"BTN"`, `"OSM"`, `"IDEAS"`.

## Building block 2. Points for each map

The Processing tool `native:pointsalonglines` places points every 5 metres [2]:

| Tool field | What we put in it |
|---|---|
| `INPUT` | the lines layer |
| `DISTANCE` | 5: the step between points in metres |
| `OUTPUT` | `"memory:"`: we keep the result in memory, without a file |

Each point stands for 5 metres of its line, so the share of points is the share of length. All three maps need points. We create an empty dictionary and fill it in a loop:

```python
points = {}
```

```python
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {"INPUT": layers[name], "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

After the last line we press **Enter** once more, on an empty line. The loop calls the tool three times, for `"BTN"`, `"OSM"`, `"IDEAS"`, and each time puts the points layer into the dictionary `points` under the same name.

How many points each map has:

```python
{name: points[name].featureCount() for name in points}
```

```
{'BTN': 44396, 'OSM': 46258, 'IDEAS': 50693}
```

This line is a dictionary built the same way as a list in square brackets: "for each name in `points`, the pair name: number of points". The difference from a list is the curly brackets and the colon between key and value.

We check one number by hand: 221,848 metres of BTN lines with a point every 5 metres give about 221,848 / 5 ≈ 44,370 points. We got 44,396: the difference of a few dozen builds up at the ends of the lines, since each of the 57 lines has a point at its very start and an incomplete last step.

## Building block 3. One function for any pair of maps

For two maps we wrote a nearest-distance function that used an index built beforehand, under the name `index`. Such a function can compare only with the map the index was built on. For three maps we need a function we can give any pair: the points of one map and the lines of another.

```python
def nearest_distances(points_layer, lines_layer):
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances
```

| Line | What it does |
|---|---|
| `def nearest_distances(points_layer, lines_layer):` | the function "nearest distances"; it is given two layers: which points to measure from and which lines to measure to |
| `index = QgsSpatialIndex(..., flags=...FlagStoreFeatureGeometries)` | a spatial index on the lines of the second layer: a catalogue of boxes around the lines, together with the geometries themselves |
| `distances = []` | an empty list for the answers |
| `for point in points_layer.getFeatures():` | for each point of the first layer |
| `ids = index.nearestNeighbor(point.geometry(), 1)` | the numbers of the nearest lines; usually one, several with equal distances |
| `distances.append(min([...]))` | the distance to each of these lines; the smallest goes to the end of the list |
| `return distances` | the function answers with a list: one distance per point, in metres |

The main thing about this function: it receives everything it needs in the brackets. It builds the index itself, once per call, on the lines it was given. So one and the same function compares BTN with OpenStreetMap, OpenStreetMap with IDEAS, and any other pair.

```text
nearest_distances(points["BTN"], layers["OSM"])
                  ^ from where    ^ to which lines

inside:  index of OSM lines  ->  for every BTN point: nearest OSM line  ->  list of 44396 distances
```

We check the function on a familiar pair. BTN points, OpenStreetMap lines:

```python
btn_to_osm = nearest_distances(points["BTN"], layers["OSM"])
```

```python
len(btn_to_osm)
```

```
44396
```

One distance for each BTN point. Now the shares. The share function, "what part of the distances is not larger than the limit":

```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

| Line | What it does |
|---|---|
| `def share_within(distances, limit):` | the function "share within": a list of distances and a limit in metres |
| `near = [d for d in distances if d <= limit]` | only the distances not larger than the limit |
| `return len(near) / len(distances)` | their share of all of them |

```python
share_within(btn_to_osm, 5), share_within(btn_to_osm, 10)
```

```
(0.8304802234435534, 0.8688395350932516)
```

83.0% and 86.9%: the same numbers as before, when the function knew only one pair of maps. The general function counts correctly.

**In short:** `nearest_distances(points, lines)` builds an index on the lines and answers with a list of distances from each point to the nearest line. It works for any pair of layers.

## Building block 4. Six directions

### The list of directions

A direction is a pair of names: from where and to where. We get all the pairs with two loops, one inside the other, and skip the pairs of a map with itself:

```python
directions = []
```

```python
for name in layers:
    for other in layers:
        if name != other:
            directions.append((name, other))
```

How it works:

```text
name = "BTN"    other = "BTN"   -> same map, skipped
                other = "OSM"   -> ("BTN", "OSM")
                other = "IDEAS" -> ("BTN", "IDEAS")
name = "OSM"    other = "BTN"   -> ("OSM", "BTN")
                other = "OSM"   -> same map, skipped
                other = "IDEAS" -> ("OSM", "IDEAS")
name = "IDEAS"  ...             -> ("IDEAS", "BTN"), ("IDEAS", "OSM")
```

The sign `!=` means "not equal". `(name, other)` in round brackets is a **tuple**: several values put together into one, like a pair of coordinates. We have already seen tuples in console answers, for example `(36870, 38573)`.

```python
len(directions)
```

```
6
```

```python
directions
```

```
[('BTN', 'OSM'), ('BTN', 'IDEAS'), ('OSM', 'BTN'), ('OSM', 'IDEAS'), ('IDEAS', 'BTN'), ('IDEAS', 'OSM')]
```

Six pairs, as in the diagram.

### Distances for each direction

We create a dictionary for the results:

```python
results = {}
```

And go through all the directions:

```python
for name, other in directions:
    distances = nearest_distances(points[name], layers[other])
    results[f"{name} -> {other}"] = distances
```

`for name, other in directions:` unpacks each pair into two names at once: on the first pass `name` gets `"BTN"` and `other` gets `"OSM"`. The dictionary key is text such as `"BTN -> OSM"`, put together by an f-string.

Six calls of the function, each with its own index and tens of thousands of points. We wait until the prompt `>>>` appears again.

### The table

We print the shares for each direction:

```python
for key in results:
    distances = results[key]
    print(f"{key:14} within 5 m {share_within(distances, 5):.1%}   within 10 m {share_within(distances, 10):.1%}")
```

```
BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%
BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%
OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%
OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%
IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%
IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%
```

Two new notations inside the f-string:

| Notation | What it does |
|---|---|
| `{key:14}` | the text takes 14 characters, padded with spaces; this lines the columns up |
| `{...:.1%}` | the number is printed as a percentage with one decimal place: 0.8688 → `86.9%` |

And the kilometres left without a match beyond 10 metres. Each such point is 5 metres of line:

```python
for key in results:
    distances = results[key]
    far_km = len([d for d in distances if d > 10]) * 5 / 1000
    print(f"{key:14} beyond 10 m {far_km:.1f} km")
```

```
BTN -> OSM     beyond 10 m 29.1 km
BTN -> IDEAS   beyond 10 m 40.0 km
OSM -> BTN     beyond 10 m 36.1 km
OSM -> IDEAS   beyond 10 m 51.8 km
IDEAS -> BTN   beyond 10 m 69.5 km
IDEAS -> OSM   beyond 10 m 73.8 km
```

We bring it all into one table:

| Direction | ≤ 5 m | ≤ 10 m | without a match beyond 10 m |
|---|---|---|---|
| BTN → OSM | 83.0% | 86.9% | 29.1 km |
| BTN → IDEAS | 77.1% | 82.0% | 40.0 km |
| OSM → BTN | 80.2% | 84.4% | 36.1 km |
| OSM → IDEAS | 70.8% | 77.6% | 51.8 km |
| IDEAS → BTN | 68.1% | 72.6% | 69.5 km |
| IDEAS → OSM | 64.8% | 70.9% | 73.8 km |

What we see:

- **BTN and OpenStreetMap agree best**: 84–87% within 10 metres in both directions.
- **IDEAS agrees with the others less well, and not symmetrically.** From BTN to IDEAS it is 82.0%, but from IDEAS to BTN only 72.6%. So IDEAS has many lines that BTN does not: 69.5 km. BTN lines missing from IDEAS are fewer: 40.0 km.
- **Why, these numbers cannot tell.** The table says only where the maps disagree, not which one is right. The IDEAS map is drawn from the 2003 flight, the other two are 2026 releases: a line built after 2003 is only on the new maps, and a line removed since then may remain only on IDEAS. Besides, the maps hold different parts of the network: IDEAS does not know the voltage and may include village lines on poles; this is how it is recorded in the assumptions of the tool, in the LineReach repository [3]. Which cause is at work is checked on the orthophoto, on a sample of the places where the maps disagree.

And one caveat about the table itself: the edge of the zone. All three maps are clipped to the same 1 km zone. A line that runs along the very edge may end up inside the zone on one map and a few metres outside it on another. Then its points are left without a match although the line is on both maps, and so the shares in the table may be understated. By how much, we have not estimated for Lena; how to estimate it is explained in the section "Your data".

These are exploratory numbers for Lena: under the plan of the LineReach study they do not count as proof [1].

**In short:** two nested loops give six directions; one and the same function counts the distances for each; agreement is not symmetric, so every pair is counted in both directions.

## Checking the result a second way

**A familiar number.** The general function inside the loop must give for BTN → OpenStreetMap the same list as the separate call in building block 3:

```python
results["BTN -> OSM"] == btn_to_osm
```

```
True
```

All 44,396 distances match.

**A new number by another way.** We take BTN → IDEAS within 10 metres, 82.0%, and count it without points. We build a 10-metre strip (a buffer) around the IDEAS lines, clip the BTN lines with it and compare the length of what was clipped with the length of all the BTN lines.

| Tool | What it does | Fields |
|---|---|---|
| `native:buffer` | a strip of a given width around the lines | `DISTANCE`: 10 m; `SEGMENTS`: 30, how many segments per quarter circle in the rounded parts; `DISSOLVE`: `True`, merge everything into one strip |
| `native:clip` | keeps only the parts of the lines inside the strip | `INPUT`: what we cut; `OVERLAY`: what we cut with |

```python
near_ideas = processing.run("native:buffer", {"INPUT": lines_ideas, "DISTANCE": 10, "SEGMENTS": 30, "DISSOLVE": True, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
btn_near_ideas = processing.run("native:clip", {"INPUT": lines_btn, "OVERLAY": near_ideas, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
near_km = sum(feature.geometry().length() for feature in btn_near_ideas.getFeatures()) / 1000
```

```python
total_km = sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```python
near_km, total_km, near_km / total_km
```

```
(181.84530525200176, 221.84793353212825, 0.8196844674492617)
```

181.8 km out of 221.8 is 82.0%. With points it also came to 82.0%. The ways are different: one counts points, the other cuts lines with a strip. The answer is the same.

## Into the script file

We gather the comparison into a script. What it has compared with the console:

- **The layer names are in a dictionary at the start of the script**, next to the 5-metre step, the tolerances of 5 and 10 metres and the coordinate system. Everything that can be changed sits at the top.
- **Input check:** the project must know each layer, and each must be in EPSG:25830. Otherwise the script stops and says what is wrong.
- **Result check:** each direction has as many distances as the map it was measured from has points.
- **One line per direction:** the share within 5 and 10 metres and the kilometres without a match.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` under the name `05_06_compare_lines.py`. This is the **map comparison script**; that is what we will call it for the rest of the book.

```python
# Do the three maps of power lines agree? For each map, the share of its length
# that has a line of another map within 5 m and within 10 m, inside the 1 km zone.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers lines_btn, lines_osm and lines_ideas in the project.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer


def nearest_distances(points_layer: QgsVectorLayer, lines_layer: QgsVectorLayer) -> list[float]:
    """Distance in metres from every point of points_layer to the nearest line of lines_layer."""
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances


def share_within(distances: list[float], limit: float) -> float:
    """Share of the distances that are not larger than limit."""
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)


# Take the data
layer_names = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
step_m = 5                  # one point every 5 m of line: each point stands for 5 m
tolerances_m = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
target_crs = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(layer_names[name])
    if not found:
        raise ValueError(f"the project has no layer {layer_names[name]}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{layer_names[name]} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]

# Calculate
points = {}
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {
        "INPUT": layers[name],
        "DISTANCE": step_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    km = sum(feature.geometry().length() for feature in layers[name].getFeatures()) / 1000
    print(f"{name}: {layers[name].featureCount()} lines, {km:.1f} km, {points[name].featureCount()} points")

results = {}
for name in layers:
    for other in layers:
        if name != other:
            results[f"{name} -> {other}"] = nearest_distances(points[name], layers[other])

# Check the result
for key in results:
    name = key.split(" -> ")[0]
    if len(results[key]) != points[name].featureCount():
        raise ValueError(f"{key}: {len(results[key])} distances for {points[name].featureCount()} points")

print("share of the length of the first map that has a line of the second map nearby:")
for key in results:
    shares = [share_within(results[key], limit) for limit in tolerances_m]
    far_km = len([d for d in results[key] if d > max(tolerances_m)]) * step_m / 1000
    print(f"  {key:14} within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}   beyond {max(tolerances_m)} m {far_km:.1f} km")
```

What is new compared with the console, line by line:

| Line | What it does |
|---|---|
| `-> list[float]` and `: QgsVectorLayer` in the function | type hints: what the function receives and what it answers with; they do not affect how it works, but they help whoever reads it |
| `"""Distance in metres ..."""` | the description of the function: the first line under `def` |
| `layer_names = {"BTN": "lines_btn", ...}` | a dictionary "short name → name of the layer in the project" |
| `found = project.mapLayersByName(...)` | the list of layers with that name; empty if there is no such layer |
| `if not found:` | the list is empty: there is no layer, so we stop with a clear message |
| `results[f"{name} -> {other}"] = ...` | the two loops fill in the results directly, without a separate list of directions |
| `name = key.split(" -> ")[0]` | from the key `"BTN -> OSM"` we take the first map: `split` cuts the text at `" -> "`, and `[0]` takes the first piece |
| `if len(results[key]) != points[name].featureCount():` | there are not as many distances as points: something went wrong, so we stop |
| `shares = [share_within(results[key], limit) for limit in tolerances_m]` | the shares for each tolerance in the list: `[share within 5 m, share within 10 m]` |
| `max(tolerances_m)` | the largest tolerance, 10 m: beyond it a point is "without a match" |
| `within {tolerances_m[0]} m`, `beyond {max(tolerances_m)} m` in the print line | the captions come from the same list of tolerances as the shares: if we change a tolerance at the top, the caption changes too |

## Running it

In the editor with the map comparison script open, we press **Run Script**. For a while the console is silent, then it prints:

```
BTN: 57 lines, 221.8 km, 44396 points
OSM: 132 lines, 231.0 km, 46258 points
IDEAS: 381 lines, 252.5 km, 50693 points
share of the length of the first map that has a line of the second map nearby:
  BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%   beyond 10 m 29.1 km
  BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%   beyond 10 m 40.0 km
  OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%   beyond 10 m 36.1 km
  OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%   beyond 10 m 51.8 km
  IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%   beyond 10 m 69.5 km
  IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%   beyond 10 m 73.8 km
```

The same numbers as in the console. The script saves nothing to a file: it answers a question, it does not make a layer.

## Did you know

The three maps of Lena were drawn at different times. IDEAS 1:5000 comes from the 2003 survey [5], BTN is the release of June 2026, OpenStreetMap has data up to 13 December 2026. Between the IDEAS flight and the releases of the other two maps there are 23 years: in that time a line can be built, moved, put underground or removed altogether. So a disagreement between maps is not always an error in one of them. Sometimes it is just different dates, and both maps are right, each for its own date.

## Programmer's secrets

**A function receives everything it needs in the brackets.** The first nearest-distance function took the index from outside, and could not compare with another map. The new one receives both layers as arguments and works with any pair. If a function needs something, it is better to give it explicitly than to hope that the right name is lying around outside.

**Similar things go into a dictionary, not into separate names.** While the layers were called `lines_btn`, `lines_osm`, `lines_ideas`, each pair would have had to be written by hand. In a dictionary a loop goes through them, and a fourth map is added with one line.

**After generalising, the old answer first.** The general function must first repeat what other code has already counted: 83.0% and 86.9%. Only then can its new numbers be trusted.

**Settings go at the top of the script.** The step, the tolerances, the coordinate system and the layer names stand at the start. To try a tolerance of 25 metres, there is no need to hunt for it in the code: we change the number in the list `tolerances_m`, and the captions in the print lines change with it.

## New terms

| Term | What it means |
|---|---|
| direction of the comparison | which map we measure from and which to: "BTN → OSM" is not the same as "OSM → BTN" |
| dictionary of layers | a dictionary where the key is the short name of a map and the value is the QGIS layer itself |
| tuple | several values put together into one, in round brackets: `("BTN", "OSM")` |
| `for a, b in pair_list:` | a loop that unpacks each pair into two names at once |
| `{key: value for ... in ...}` | a dictionary built the same way as a list in square brackets |
| `{text:14}` in an f-string | print the text 14 characters wide |
| `{number:.1%}` in an f-string | print a share as a percentage with one decimal place |

## If something goes wrong

**The layers are given to the function in the wrong order, and there is no error.** The function `nearest_distances` expects points first, then lines. If we mix them up, Python does not stop: it measures from each OpenStreetMap line to the nearest BTN point.

```python
wrong = nearest_distances(layers["OSM"], points["BTN"])
```

```python
len(wrong)
```

```
132
```

132 distances, one per line rather than per point. There will be numbers, but they answer a different question. Hence the rule: check that there are as many distances as points. In the script this check sits in the section `# Check the result`.

**The script stops: `ValueError: the project has no layer lines_ideas: run the script that makes it first`.** One of the three layers is missing from the project. We run the script that makes it (IDEAS needs the internet), save the project and run the map comparison script again.

**After `def` or `for` the console shows `...` and nothing happens.** The console is waiting for the end of the block. We press **Enter** on an empty line.

## Your data

The map comparison script does not know that this is Lena: it takes three lines layers from the project. If your three layers were made for your own municipality with the same scripts, the comparison script works without changes.

On your own data, check **the edge of the zone**. All three maps are clipped to the same 1 km zone. A line that runs along the very edge of the zone may end up inside it on one map and a few metres outside on another, and its points are left without a match, although the line is on both maps. To see how much is lost this way, clip the second map with a zone 10 metres wider (a 10 m buffer around the zone) and compare the shares. If they have hardly changed, the edge of the zone does not affect your result.

## Three questions to think about

1. Why does BTN → IDEAS give 82.0%, but IDEAS → BTN only 72.6%, although it is the same pair of maps?

:::{dropdown} Answer
The directions answer different questions. "BTN → IDEAS" asks whether there is an IDEAS line near each BTN line; "IDEAS → BTN" asks whether there is a BTN line near each IDEAS line. IDEAS has more lines that BTN does not have (69.5 km) than the other way round (40.0 km), so the second number is lower.
:::

2. Why does the function `nearest_distances` need the layers in its brackets, if the first nearest-distance function worked without them?

:::{dropdown} Answer
The first function took a ready index from outside, and that index had been built on one map, OpenStreetMap. It could not compare with another map. The new one receives both layers and builds the index itself on the lines it is given, so it works for any of the six pairs.
:::

3. Is the 86.9% agreement between BTN and OpenStreetMap the accuracy of the maps?

:::{dropdown} Answer
No. It is the share of length where the two maps draw the line in the same place to within 10 metres. Agreement does not say where the line really is: the two maps may be wrong together, or they may disagree because they were drawn at different times. Where the truth is, the orthophoto shows.
:::

## Three exercises

1. Print the share within 25 metres for all six directions.

:::{dropdown} Answer
```python
for key in results:
    print(f"{key:14} within 25 m {share_within(results[key], 25):.1%}")
```

```
BTN -> OSM     within 25 m 89.1%
BTN -> IDEAS   within 25 m 87.7%
OSM -> BTN     within 25 m 88.1%
OSM -> IDEAS   within 25 m 84.2%
IDEAS -> BTN   within 25 m 78.7%
IDEAS -> OSM   within 25 m 76.6%
```

Between 10 and 25 metres the share rises by another 2.2–6.6 percentage points: some lines are drawn on the two maps with a shift of more than 10 metres.
:::

2. Find the median of the distances (the middle value when they are put in ascending order) for the directions BTN → IDEAS, OSM → IDEAS and BTN → OSM. Hint: `sorted` and the number of the middle, `len(list) // 2`; the sign `//` is whole-number division.

:::{dropdown} Answer
```python
sorted(results["BTN -> IDEAS"])[len(results["BTN -> IDEAS"]) // 2], sorted(results["OSM -> IDEAS"])[len(results["OSM -> IDEAS"]) // 2], sorted(results["BTN -> OSM"])[len(results["BTN -> OSM"]) // 2]
```

```
(1.372448236808397, 1.9510469066682419, 1.163193763858169)
```

1.4, 2.0 and 1.2 metres. For half of the points the line of the other map is closer than two metres: where the maps agree, they agree closely.
:::

3. Count with a dictionary how many IDEAS lines have each value of the field `TIPO`.

:::{dropdown} Answer
```python
tipo_counts = {}
```

```python
for feature in lines_ideas.getFeatures():
    tipo = feature["TIPO"]
    tipo_counts[tipo] = tipo_counts.get(tipo, 0) + 1
```

```python
tipo_counts
```

```
{'Línea eléctrica': 381}
```

One value for all 381 lines: IDEAS has no voltage class, so it cannot be compared by class.
:::

## Notes and sources

1. LineReach study, registration on OSF (the record is dated 7 December 2026), analysis plan, section 8.3 (points every 5 m, tolerances of 5 and 10 m, both directions); section 10: Lena is the exploratory municipality, Cabrales the test municipality. <https://doi.org/10.17605/OSF.IO/2CF6X>
2. QGIS User Guide 4.4, Processing algorithms: Points along geometry (Vector geometry), Buffer (Vector geometry), Clip (Vector overlay). <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> (accessed 17.12.2026).
3. LineReach, assumptions of the tool in the LineReach repository, A4 "Not every mapped line is overhead". <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. The code answers were obtained by us on 17.12.2026 in QGIS 4.4.0 (macOS) on the layers of the lines file: BTN release of 26.06.2026, the OpenStreetMap extract with data up to 13.12.2026, and the IDEAS 1:5000 lines (survey of 2003), read from the service on 14.12.2026.
5. IDEAS, service "Servicios e Instalaciones", layer 6 "Líneas eléctricas": description, survey year 2003. <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> (accessed 14.12.2026).
