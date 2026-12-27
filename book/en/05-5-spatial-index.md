---
title: "Fast counting: the spatial index"
---

## Where we left off

The lines file holds three maps of the same ground: BTN (57 lines, 221.8 km), OpenStreetMap (132 lines, 231.0 km) and the regional map. Two of them, BTN and OpenStreetMap, we have already compared place by place. We marked every BTN line with points every 5 metres and, for each point, found the distance to the nearest OpenStreetMap line. The result: for 83.0% of the length of the BTN lines an OpenStreetMap line lies no more than 5 metres away, and for 86.9% no more than 10.

We counted this the most direct way: from each of the 44,396 points we measured the distance to each of the 132 lines and took the smallest. That is almost six million distances. For Lena and for two maps it is still manageable. But the tool will ask the same question, "how far is the nearest line", for every residential building, for all the maps at once and then for 78 municipalities. The time of the direct way grows as the number of points multiplied by the number of lines, and at those volumes it becomes too slow.

Today we learn to find the nearest line without measuring the distance to all of them.

Files and layers of the lesson. There are no new files today:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| `output/lines.gpkg` | **lines file** | result file: the lines in the zone, one layer per source |
| layer `lines_btn` | **BTN lines layer** | BTN lines in the 1 km zone |
| layer `lines_osm` | **OSM lines layer** | OpenStreetMap lines in the 1 km zone |

## Preparation: layers and points

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need `lines_btn` and `lines_osm`.

**If one of the two layers is missing**, we run the script that makes it, the BTN lines script or the OSM lines script, and save the project.

We take both layers by name. `mapLayersByName` answers with a list of the layers with that name, and `[0]` takes the first one from the list:

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

We check the number of lines and the coordinate system:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

57 and 132 lines, both maps in EPSG:25830, that is, in metres. Every distance today will be in metres.

Now the points along the BTN lines, every 5 metres. The Processing tool `native:pointsalonglines` places them [2]:

| Tool field | What we put in it |
|---|---|
| `INPUT` | the BTN lines layer |
| `DISTANCE` | 5: the step between points in metres |
| `OUTPUT` | `"memory:"`: we keep the result in memory, without a file |

```python
points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

We put all the points into an ordinary Python list and count them:

```python
all_points = list(points_btn.getFeatures())
```

```python
len(all_points)
```

```
44396
```

Each point stands for 5 metres of line, so the share of points is the share of length.

We will need two points for checks by hand: the first and the last in the list. `[0]` takes the first element of a list, `[-1]` the last:

```python
first_point = all_points[0]
```

```python
last_point = all_points[-1]
```

A point remembers the number of its BTN line in the field `id` and its place on the line in the field `distance`, in metres from the start of the line:

```python
first_point["id"], first_point["distance"], last_point["id"], last_point["distance"]
```

```
(87970023, 0.0, 250127638, 25680.0)
```

The first point stands at the very start of line 87970023, the last 25,680 metres from the start of line 250127638.

And the last step of the preparation: the geometries of the OpenStreetMap lines, once, into a list:

```python
osm_geometries = [line.geometry() for line in lines_osm.getFeatures()]
```

```python
len(osm_geometries)
```

```
132
```

## What we want to know

How to find the nearest OpenStreetMap line for every point without measuring the distance to each of the 132 lines, and still get exactly the same numbers.

We picture one point on the map of Lena. The OpenStreetMap lines are scattered across the whole municipality: tens of metres away from it, kilometres, tens of kilometres. We need one, the nearest. The direct way measures the distance to all 132 and only then chooses. Almost all that work goes on lines that are plainly far away.

An engineer looking at a map does not work like that. They look around the point, see two or three lines nearby and measure only to those. Today we teach the program to do the same. The tool for it is called a **spatial index**.

The lesson has three questions:

1. How much time the direct way takes, and what it spends it on.
2. How the index finds which lines to measure to and which to discard.
3. How to make sure the fast way gives exactly the same numbers as the direct one.

The new code belongs to the QGIS layer: it works with geometry.

The check of the lesson: the list of distances obtained through the index matches the list from the direct way number for number, and the shares for 5 and 10 metres come out the same: 83.0% and 86.9%.

## Data for this lesson

There are no new data: we work with the BTN lines layer (BTN, release of 26.06.2026) and the OSM lines layer (data up to 13.12.2026) from the lines file, both in EPSG:25830. Source attributions: "Obra derivada de BTN 2026 CC-BY 4.0 ign.es"; "© OpenStreetMap contributors", <https://www.openstreetmap.org/copyright>.

## The picture of the lesson

```text
the direct way (search):              the way with an index:

point ●                               point ●
  |                                     |
  +-- distance to line 1                +-- 1. which boxes are near?   (cheap)
  +-- distance to line 2                |      -> only a few lines
  +-- distance to line 3                |
  +-- ...                               +-- 2. distance only to the lines
  +-- distance to line 132                     in those boxes          (exact)
  |                                     |
  +-- the smallest of 132               +-- the smallest of a few

the same answer, much less work
```

The word "box" in the diagram is the key word of the lesson. What it is, and why it lets us skip measuring the other lines, we work out building block by building block.

## Building block 1. What the direct way costs

### One point

We ask the first point how far each OpenStreetMap line is from it:

```python
distances = [geometry.distance(first_point.geometry()) for geometry in osm_geometries]
```

It reads like this: for each geometry in the list of OpenStreetMap lines, measure the distance to the geometry of our point. The method `distance` gives the shortest straight-line distance from the point to the line, in metres.

The three smallest. `sorted` puts the numbers in ascending order, and `[:3]` takes the first three:

```python
sorted(distances)[:3]
```

```
[33.10699808435468, 35.60179272843346, 36.938571251590005]
```

The nearest line is 33.1 metres away. And how many lines lie closer than 100 metres at all?

```python
len([d for d in distances if d <= 100])
```

```
19
```

19 out of 132. The other 113 are more than 100 metres away, many of them kilometres, and still we measured to every one. That is the cost of the direct way: to find one line, it measures them all.

### The direct way in one function

So that we can compare the two ways fairly later, we write the direct way as a function. A function is a piece of code with a name: we give it a point, it answers with a number.

```python
def nearest_by_search(point):
    distances = [geometry.distance(point.geometry()) for geometry in osm_geometries]
    return min(distances)
```

After the last line we press **Enter** once more, on an empty line.

| Line | What it does |
|---|---|
| `def nearest_by_search(point):` | we create a function named `nearest_by_search` ("nearest by search"); whatever it is given is called `point` inside it |
| `distances = [...]` | the distances from this point to all 132 OpenStreetMap lines |
| `return min(distances)` | the function answers with the smallest of them |

We check it on two points:

```python
nearest_by_search(first_point), nearest_by_search(last_point)
```

```
(33.10699808435468, 0.39085866896311283)
```

The first point: the nearest OpenStreetMap line is 33.1 metres away, that is, OpenStreetMap has no such line at this place. The last: 39 centimetres away, the same line on two maps.

### Stopwatch

Now we time how long the direct way spends on all 44,396 points. For this Python has the module `time`, part of Python itself. A module is a set of ready-made functions; it is brought in with the word `import`. If we forget, Python does not know the name:

```python
time.perf_counter()
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
NameError: name 'time' is not defined. Did you forget to import 'time'
```

We bring it in:

```python
import time
```

```python
time.perf_counter()
```

```
2337386.218506375
```

`perf_counter` is a performance counter, a counter for timing [3]. It answers with a number of seconds since some moment in the past, and the number will be different on another computer. On its own this number means nothing. Only a difference makes sense: we take a reading before the calculation, take one after and subtract.

```text
start = time.perf_counter()        ->  1000.0   (some moment)
... the calculation ...
time.perf_counter()                ->  1027.3
time.perf_counter() - start        ->    27.3   seconds of calculation
```

There is one subtlety. If we take the reading on one line and start the calculation on the next, the time we spend moving to the next line also gets into the measurement. So we write all three actions on one line, separated by semicolons: Python carries them out one after another, with no pause.

```python
start = time.perf_counter(); nearest_m = [nearest_by_search(point) for point in all_points]; seconds_search = time.perf_counter() - start
```

| Part of the line | What it does |
|---|---|
| `start = time.perf_counter()` | we take a reading |
| `nearest_m = [nearest_by_search(point) for point in all_points]` | for each point, the nearest distance by the direct way; the answers go into the list `nearest_m` |
| `seconds_search = time.perf_counter() - start` | how many seconds have passed; we put it in `seconds_search` |

The console goes quiet and calculates; for us it takes about half a minute. We wait until the prompt `>>>` appears again.

```python
seconds_search
```

```
27.323048923164606
```

```python
len(nearest_m)
```

```
44396
```

27.3 seconds on our computer; another computer will give a different number. There are as many answers as points. And the number of distances the direct way measured:

```python
len(all_points) * len(osm_geometries)
```

```
5860272
```

Almost six million, and out of every 132 only one was needed.

**In short:** the direct way measures the distance from every point to every line. Its time grows as points × lines: twice as many lines, twice as long.

## Building block 2. A box around the line

To avoid measuring to faraway lines, we need some way of knowing they are far away without measuring the distance to them. For this every line has the simplest description of its place: the rectangle it fits into entirely. It is called a **bounding box**; from here on we say simply **box**.

```text
         y max  +-------------------------+
                |        ___              |
                |   ____/   \___          |
                |  /            \____     |
                | /                  \    |
         y min  +-------------------------+
              x min                     x max

the box: the smallest x and y of the line, the largest x and y of the line
```

The method `boundingBox` of a geometry gives the box of a line. We take the first OpenStreetMap line:

```python
box = osm_geometries[0].boundingBox()
```

```python
box
```

```
<QgsRectangle: 271554.10468247055541724 4784359.53279922250658274, 272043.04497412731871009 4784537.87216406129300594>
```

The answer is an object of type `QgsRectangle`: Qgs (QGIS) + Rectangle. It has two corners: lower left and upper right. Each corner can be asked for separately:

```python
box.xMinimum(), box.yMinimum(), box.xMaximum(), box.yMaximum()
```

```
(271554.10468247056, 4784359.5327992225, 272043.0449741273, 4784537.872164061)
```

And the size in metres:

```python
box.width(), box.height()
```

```
(488.9402916567633, 178.33936483878642)
```

The box of this line is 489 by 178 metres.

Why is a box better than the line itself? A line can consist of hundreds of segments, and to find the distance to it the program checks every segment. A box is always four numbers. The distance from a point to a rectangle takes a few comparisons.

And the main property of the box, on which the whole lesson rests:

```text
          +-----------------------+
          |      ____             |     the line is inside its box,
          |  ___/    \______      |     so every place of the line
          +-----------------------+     is at least as far from the point
                     ^                  as the box itself
                     |  20 m
                     ●  point
```

The line lies entirely inside its box. So no place on the line can be closer to the point than the box itself. If the box is 20 metres away, the line is 20 metres away or more.

From this comes the rule for discarding. Say we have already found a line 33 metres away. Any line whose box is more than 33 metres away cannot be closer, and there is no need to measure to it. It is discarded without being measured even once.

**In short:** a box is a rectangle around a line. The distance to the box is never greater than the distance to the line itself, so boxes allow faraway lines to be discarded without measuring to them.

## Building block 3. The index: a catalogue of boxes

The boxes have to be stored somewhere in a way that lets us find the nearest ones quickly. A **spatial index** does this.

A surveyor knows it as the map sheet index. To find which sheet of a 1:50,000 map a point lies on, nobody opens all the sheets one by one: we look at the sheet index, where each sheet is a rectangle, and see the right one at once. A spatial index is the same kind of sheet index, except that its rectangles are the boxes of our lines. It also gathers neighbouring boxes into groups, and groups into larger groups, and the search goes from the large groups to the small ones without going through everything in turn [4].

In QGIS the index is the class `QgsSpatialIndex`: Qgs (QGIS) + Spatial + Index. First we build it with the simplest call, giving it all the OpenStreetMap lines:

```python
boxes_only = QgsSpatialIndex(lines_osm.getFeatures())
```

The name `boxes_only` will explain itself in a minute. We ask the index for the line nearest to the first point. For this it has the method `nearestNeighbor`, "nearest neighbour":

```python
boxes_only.nearestNeighbor(first_point.geometry(), 1)
```

```
[3, 38, 6, 11, 53]
```

| Part | What it means |
|---|---|
| `first_point.geometry()` | the geometry we search from |
| `1` | how many nearest ones we need |
| answer `[3, 38, 6, 11, 53]` | a list of numbers of lines in the layer `lines_osm`. These are the numbers of the features inside the layer, the ones `feature.id()` answers with; not the number of a BTN line from the field `id` and not the OpenStreetMap number from the field `osm_id` |

We asked for one and got five. And the nearest line, by the direct way, was 33.1 metres away. What is happening here?

An index like this knows only the boxes. And the first point stands inside the boxes of five lines at once. For the index all five are at zero metres, equally close, and it honestly returns all five. How far the lines themselves are, it does not know: it does not have the lines.

The QGIS documentation says so directly: if the index was built without storing geometries, the nearest neighbour is searched by the boxes only, and for lines the true nearest one is not guaranteed [1].

So we build the index differently: we ask it to store the geometries themselves along with the boxes. For this there is the setting `flags` with the value `QgsSpatialIndex.Flag.FlagStoreFeatureGeometries`: "store the geometries of the features":

```python
index = QgsSpatialIndex(lines_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

The same question:

```python
index.nearestNeighbor(first_point.geometry(), 1)
```

```
[5]
```

One line, number 5. Now the index works as in building block 2: it uses the boxes to decide which lines to measure to, and then measures to the real geometries.

We check that those five lines really are not the nearest. The method `geometry` of the index returns the stored geometry of a line by its number. We measure to each of the five and round to tenths (`round(number, 1)`):

```python
[round(index.geometry(line_id).distance(first_point.geometry()), 1) for line_id in [3, 38, 6, 11, 53]]
```

```
[108.5, 86.9, 64.0, 1327.1, 52.8]
```

From 52.8 metres to 1.3 kilometres. The point is inside their boxes, but the lines themselves are far away. Line 3 shows why this happens. We compare its length with the size of its box:

```python
index.geometry(3).length(), index.geometry(3).boundingBox().width(), index.geometry(3).boundingBox().height()
```

```
(22329.302326505465, 5498.8285383094335, 18894.94562817458)
```

Line 3, 22.3 kilometres long, runs across the whole municipality, and its box is 5.5 by 18.9 kilometres. A huge part of Lena falls inside that box, although the line itself is a thin thread inside it.

```text
+------------------------------------------+   the box of line 3:
|  \                                       |   5.5 km x 18.9 km
|   \__                                    |
|      \_____                              |
|            \        ●  first point       |   inside the box,
|             \___                         |   108.5 m from the line
|                 \______                  |
+------------------------------------------+
```

**In short:** `QgsSpatialIndex` is a catalogue of boxes. To search for the real nearest line, and not the nearest box, we build the index with `FlagStoreFeatureGeometries`.

## Building block 4. One point through the index

We take the index's answer for the first point all the way through, by hand. The number of the nearest line is the first and only element of the list:

```python
nearest_id = index.nearestNeighbor(first_point.geometry(), 1)[0]
```

The distance to it:

```python
index.geometry(nearest_id).distance(first_point.geometry())
```

```
33.10699808435468
```

33.1 metres: the same number the direct way gave.

Now the last point:

```python
index.nearestNeighbor(last_point.geometry(), 1)
```

```
[11]
```

```python
index.geometry(11).distance(last_point.geometry())
```

```
0.39085866896311283
```

0.39 metres, the same again.

| Point | Direct way | With the index | OpenStreetMap line |
|---|---|---|---|
| `first_point` | 33.1 m | 33.1 m | 5 |
| `last_point` | 0.39 m | 0.39 m | 11 |

The index can answer with more than one nearest line. If we ask for three, it gives three numbers, from nearest to farthest:

```python
index.nearestNeighbor(first_point.geometry(), 3)
```

```
[5, 102, 13]
```

These are the lines at 33.1, 35.6 and 36.9 metres: the same three smallest distances we saw at the start of the lesson, when we measured to all of them.

**In short:** `index.nearestNeighbor(geometry, 1)` answers with a list of the numbers of the nearest lines; `index.geometry(number)` gives the geometry of the line we measure `distance` to.

## Building block 5. All the points through the index

We write the way with the index as a function, just like the direct one:

```python
def nearest_by_index(point):
    ids = index.nearestNeighbor(point.geometry(), 1)
    distances = [index.geometry(line_id).distance(point.geometry()) for line_id in ids]
    return min(distances)
```

| Line | What it does |
|---|---|
| `def nearest_by_index(point):` | the function "nearest by index" |
| `ids = index.nearestNeighbor(point.geometry(), 1)` | the numbers of the nearest lines; usually one |
| `distances = [...]` | the distance to each line in that list |
| `return min(distances)` | the smallest |

Why a list and `min` here, if there is usually one line? Because sometimes there are more. If two lines are at the same distance from the point, for example where two lines meet, the index returns both: it does not take it upon itself to decide which one is "first". Without `min` we would have to choose ourselves; with `min` there is one answer in any case. How many such points we have, we count a little further on.

We check the function on the two familiar points:

```python
nearest_by_index(first_point), nearest_by_index(last_point)
```

```
(33.10699808435468, 0.39085866896311283)
```

The same two numbers. Now all the points, with the stopwatch, using the same line as for the direct way:

```python
start = time.perf_counter(); nearest_fast = [nearest_by_index(point) for point in all_points]; seconds_index = time.perf_counter() - start
```

```python
seconds_index
```

```
4.258193476125598
```

```python
len(nearest_fast)
```

```
44396
```

4.3 seconds instead of 27.3. As many answers as points.

How many points got more than one line from the index? We ask each point for the length of its list of numbers and count where it is greater than one:

```python
len([point for point in all_points if len(index.nearestNeighbor(point.geometry(), 1)) > 1])
```

```
51
```

51 points out of 44,396. Few, but without `min` in the function those 51 answers would be open to dispute.

Why is the speed-up not tens of times, but only a little over six? We recall the box of line 3: 5.5 by 18.9 kilometres. Long winding lines give huge boxes, and for many points several such boxes turn out to be "at zero". The index has to measure to their lines for real. The smaller the boxes and the more closely they fit the lines, the more lines the index discards without measuring. How to get there is the subject of the first exercise of the lesson.

**In short:** the function with the index is built like the direct one, but measures the distance only to the lines the index could not discard by their boxes.

## Checking the result

A fast way is useful only if it gives the same answers. We compare the two lists in full. The sign `==` between two lists answers `True` only if they have the same length and each number equals the number in the same place:

```python
nearest_fast == nearest_m
```

```
True
```

All 44,396 distances match, to the last digit. The two ways are built differently: one measures to all the lines, the other picks them by their boxes. Their answer is the same.

And the numbers we are calculating all this for, the shares of BTN length that have an OpenStreetMap line no more than 5 and 10 metres away:

```python
within_5 = len([d for d in nearest_fast if d <= 5])
```

```python
within_10 = len([d for d in nearest_fast if d <= 10])
```

```python
within_5, within_10
```

```
(36870, 38573)
```

```python
within_5 / len(nearest_fast), within_10 / len(nearest_fast)
```

```
(0.8304802234435534, 0.8688395350932516)
```

83.0% and 86.9%, the same as the direct way gave. These are still exploratory numbers for Lena: under the plan of the LineReach study they do not count as proof [5].

How many times faster:

```python
seconds_search / seconds_index
```

```
6.416582308050743
```

| | Direct way | With the index |
|---|---|---|
| time for 44,396 points (ours) | 27.3 s | 4.3 s |
| points within 5 m | 36,870 | 36,870 |
| points within 10 m | 38,573 | 38,573 |
| list of distances | `nearest_m` | `nearest_fast`, equal to `nearest_m` |

## Did you know

At the heart of the spatial index of QGIS is the R-tree. It was invented by Antonin Guttman at Berkeley. In 1984 he described the R-tree: a catalogue of rectangles in which neighbouring rectangles are gathered into groups, and groups into larger groups [4]. He wrote it for computer-aided design and geographic data systems: ordinary database indexes could search by a single number, but not by a place on a plane. Eleven years later Roussopoulos, Kelley and Vincent showed how to search such a tree for the nearest neighbour: go from the near rectangles to the far ones and discard everything farther than the answer already found [7]. That is the rule from building block 2. QGIS itself builds a variant of this tree, the R\*-tree, described in 1990 by Beckmann, Kriegel, Schneider and Seeger [10].

There is an R-tree in our lines file too. The GeoPackage standard describes the extension `gpkg_rtree_index`: for each geometry it stores its smallest and largest x and y, that is, its box [8]. The GDAL library, through which QGIS writes GeoPackage, builds such an index for every new layer unless asked not to [9].

## Programmer's secrets

**Measure first, then speed up.** We did not guess whether it was slow: we timed 27.3 seconds and then compared it with 4.3. Without a measurement it is easy to spend a day speeding up something that is already fast.

**Timing goes on one line.** Take the reading, calculate and subtract, separated by semicolons, so that the pause between lines does not get into the measurement.

**A fast way is checked against a slow one on the same data.** The slow but simple way is the reference. Until `nearest_fast == nearest_m` has answered `True`, the fast way cannot be trusted.

**An index is built once.** Building it once is enough, and we ask it tens of thousands of times. Building the index inside the function, anew for every point, means losing the whole speed-up.

**Warnings in the documentation are worth reading.** That an index without stored geometries searches by boxes only is written in the help for `nearestNeighbor`. In the console it can be opened like this: `help(QgsSpatialIndex.nearestNeighbor)`.

## New terms

| Term | What it means |
|---|---|
| spatial index | a catalogue of the boxes of a layer's features, used to find quickly the features near a place |
| bounding box, box | the smallest rectangle with sides along the axes that a feature fits into entirely |
| `QgsRectangle` | a rectangle in QGIS: `xMinimum`, `yMinimum`, `xMaximum`, `yMaximum`, `width`, `height` |
| `boundingBox()` | a method of a geometry: its box |
| `QgsSpatialIndex` | the spatial index in QGIS |
| `FlagStoreFeatureGeometries` | an index setting: store the geometries of the features, not only the boxes |
| `nearestNeighbor(geometry, n)` | the numbers of the n nearest features; with equal distances there may be more |
| `index.geometry(number)` | the geometry of a feature stored in the index |
| `import time`, `time.perf_counter()` | the Python time module and the seconds counter for timing |
| `;` | separates several commands on one line |
| R-tree | how the index is built: rectangles gathered into groups and groups of groups |

## If something goes wrong

**`NameError: name 'time' is not defined. Did you forget to import 'time'`.** The time module has not been brought in. We run `import time` and repeat the line. After a restart of QGIS it has to be brought in again.

**`KeyError: 'No geometry with feature id 3 exists in the index.'`** on the line with `index.geometry(...)`. The index was built without `flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries`, and has no geometries. This is how the index `boxes_only` answers:

```python
boxes_only.geometry(3)
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
KeyError: 'No geometry with feature id 3 exists in the index.'
```

We build the index again, with the setting, and run the `def` of the function that uses it again.

**`TypeError: QgsSpatialIndex.nearestNeighbor(): arguments did not match any overloaded call`**, and below it `argument 1 has unexpected type 'QgsFeature'`. The index was given the whole point, a feature of the layer, but it expects a geometry:

```python
index.nearestNeighbor(first_point, 1)
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
TypeError: QgsSpatialIndex.nearestNeighbor(): arguments did not match any overloaded call:
  overload 1: argument 1 has unexpected type 'QgsFeature'
  overload 2: argument 1 has unexpected type 'QgsFeature'
```

We write `first_point.geometry()`.

**`nearestNeighbor(..., 1)` answers with several numbers.** This is not an error: with equal distances the index returns all the equal ones. With boxes and no geometries this happens often, with geometries rarely (51 points for us). The function with `min` gives one answer in any case.

**After `def` the console shows `...` and nothing happens.** The console is waiting for the end of the function. We press **Enter** on an empty line.

## Your data

The index does not depend on Lena: all it needs is a lines layer and points in the same coordinate system, in metres. The most useful check is the other direction, from the OpenStreetMap lines to the BTN lines. For it we need an index built on the BTN lines:

```python
points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

```python
def nearest_btn(point):
    ids = index_btn.nearestNeighbor(point.geometry(), 1)
    distances = [index_btn.geometry(line_id).distance(point.geometry()) for line_id in ids]
    return min(distances)
```

```python
nearest_back = [nearest_btn(point) for point in points_osm.getFeatures()]
```

```python
back_10 = len([d for d in nearest_back if d <= 10])
```

```python
len(nearest_back), back_10, back_10 / len(nearest_back)
```

```
(46258, 39034, 0.8438324181763155)
```

For 84.4% of the length of the OpenStreetMap lines a BTN line is no more than 10 metres away. On your own territory, compare the time of the direct way and of the way with the index: the more lines, the bigger the difference. And check with `==` that the lists match.

## Three questions to think about

1. The index without stored geometries answered with five lines for the first point, and none of them was the nearest. Why?

:::{dropdown} Answer
Such an index knows only the boxes. The first point lies inside the boxes of five lines, so for the index all five are at zero metres. The real nearest line, number 5, is 33.1 metres from the point, and its box is not at zero either. The index cannot compare the lines themselves: it does not have them.
:::

2. Why can a line be discarded by its box without measuring the distance to it?

:::{dropdown} Answer
The line lies entirely inside its box, so no place on it is closer to the point than the box itself. If the box is farther away than a line already found, the line inside it is farther too. There is no reason to measure to it.
:::

3. The way with the index turned out 6.4 times faster. What should be done with the data to make it faster still, and why?

:::{dropdown} Answer
Make the boxes smaller. A long winding line gives a huge box, which takes in thousands of points far from the line itself; the index has to measure to such a line. If the lines are cut into short pieces, the boxes fit the lines closely, and the index discards almost everything without measuring.
:::

## Three exercises

1. Cut the OpenStreetMap lines into segments between neighbouring vertices with the tool `native:explodelines` [2] (fields `INPUT` and `OUTPUT`), build an index on the segments, find the nearest distance for all the BTN points and time it. Does the list match `nearest_m`?

:::{dropdown} Answer
```python
pieces_osm = processing.run("native:explodelines", {"INPUT": lines_osm, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces_osm.featureCount()
```

```
1129
```

```python
index_pieces = QgsSpatialIndex(pieces_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

```python
def nearest_by_pieces(point):
    ids = index_pieces.nearestNeighbor(point.geometry(), 1)
    distances = [index_pieces.geometry(piece_id).distance(point.geometry()) for piece_id in ids]
    return min(distances)
```

```python
start = time.perf_counter(); nearest_pieces = [nearest_by_pieces(point) for point in all_points]; seconds_pieces = time.perf_counter() - start
```

```python
seconds_pieces
```

```
1.6511847963556647
```

```python
nearest_pieces == nearest_m
```

```
True
```

132 lines became 1129 segments. The time fell from 4.3 to 1.7 seconds, 16.5 times faster than the direct way, and the list is the same. The distance to a line is the distance to its nearest segment, so the answers do not change; only the boxes change: a short segment has a small box.
:::

2. Write a function `share_within(distances, limit)` that answers with the share of the distances in a list that are not larger than `limit`. Check it on `nearest_fast` for 5 and 10 metres.

:::{dropdown} Answer
```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

```python
share_within(nearest_fast, 5), share_within(nearest_fast, 10)
```

```
(0.8304802234435534, 0.8688395350932516)
```
:::

3. Print the time of the two ways on one line, with one decimal place, using an f-string, in the form `27.3 s against 4.3 s`.

:::{dropdown} Answer
```python
print(f"{seconds_search:.1f} s against {seconds_index:.1f} s")
```

```
27.3 s against 4.3 s
```

Your numbers will be different: the time depends on the computer.
:::

## Notes and sources

1. QGIS Python API, class `QgsSpatialIndex`: methods `nearestNeighbor` (the warning about searching by boxes only without `FlagStoreFeatureGeometries`; with equal distances there may be more numbers) and `geometry`. <https://qgis.org/pyqgis/master/core/QgsSpatialIndex.html> (accessed 17.12.2026); the same text is in `help(QgsSpatialIndex.nearestNeighbor)` in QGIS 4.4.0.
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Points along geometry, Explode lines. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> (accessed 17.12.2026).
3. Python 3.12 documentation, module `time`, function `perf_counter`. <https://docs.python.org/3.12/library/time.html#time.perf_counter>
4. A. Guttman, "R-trees: a dynamic index structure for spatial searching", Proceedings of the 1984 ACM SIGMOD International Conference on Management of Data, pp. 47–57. <https://doi.org/10.1145/602259.602266>
5. LineReach study, registration on OSF (the record is dated 7 December 2026), analysis plan, section 10: Lena is the exploratory municipality, Cabrales the test municipality. <https://doi.org/10.17605/OSF.IO/2CF6X>
6. The code answers were obtained by us on 17.12.2026 in QGIS 4.4.0 (macOS) on the layers of the lines file: BTN release of 26.06.2026 and the OpenStreetMap extract with data up to 13.12.2026. The calculation time depends on the computer.
7. N. Roussopoulos, S. Kelley, F. Vincent, "Nearest neighbor queries", Proceedings of the 1995 ACM SIGMOD International Conference on Management of Data, pp. 71–79. <https://doi.org/10.1145/223784.223794>
8. OGC GeoPackage Encoding Standard, version 1.4, annex F.3 "R-tree Spatial Indexes", extension `gpkg_rtree_index`. <https://www.geopackage.org/spec/> (accessed 17.12.2026).
9. GDAL, driver GPKG — GeoPackage vector, layer creation option `SPATIAL_INDEX` (default `YES`). <https://gdal.org/en/stable/drivers/vector/gpkg.html> (accessed 17.12.2026).
10. N. Beckmann, H.-P. Kriegel, R. Schneider, B. Seeger, "The R\*-tree: an efficient and robust access method for points and rectangles", Proceedings of the 1990 ACM SIGMOD International Conference on Management of Data, pp. 322–331. <https://doi.org/10.1145/93597.98741> ; QGIS source code, `src/core/qgsspatialindex.cpp`: variant `RTree::RV_RSTAR`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/qgsspatialindex.cpp> (accessed 20.12.2026).
