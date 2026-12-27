---
title: "Do two maps agree?"
---

## Where we left off

The lines file holds three maps of the same ground. Today we need two of them, the ones the tool calculates with: the BTN lines (57 features, 221.8 km) and the OpenStreetMap lines (132 features, 231.0 km).

The lengths are almost equal: a difference of 9 kilometres out of 230. It is tempting to say the maps agree. But the sum of the lengths does not prove it. Imagine two maps, each with 100 kilometres of lines, where not a single line of one map runs where the lines of the other do. The sums are equal, and the maps have nothing in common.

So what we must compare is not sums but places: here one map has a line; does the other map have one in the same place?

The files and layers of the lesson. There are no new files today:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| `output/lines.gpkg` | **lines file** | the result file: the lines in the zone, one layer per source |
| layer `lines_btn` | **BTN lines layer** | the BTN lines in the 1 km zone |
| layer `lines_osm` | **OSM lines layer** | the OpenStreetMap lines in the 1 km zone |
| `docs/ASSUMPTIONS.md` | **assumptions** | a document in the tool folder; today we refine A3 in it |

## Preparation: two layers in the project

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are our own [5]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

The order of the names may be different. We need `lines_btn` and `lines_osm`.

**If either of the two layers is missing**, we run the script that makes it, the BTN lines script or the OSM lines script, and save the project.

We take both layers by name:

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

`mapLayersByName` answers with a list of the layers with that name, and `[0]` takes the first from the list. We check that both layers are in place and both in metres:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

57 and 132 lines, both maps in EPSG:25830. This matters: everything we measure today is a distance, and a distance makes sense only in metres.

## What we want to know

How far the two maps agree with each other, place by place. This is the first question of the LineReach study.

First we work out how two maps of one line can differ at all. There are two cases.

**The first case: the line is on both maps, but drawn slightly differently.** The two maps were drawn by different people from different images. The same line falls on them almost the same way, but not point for point:

```text
BTN   ────────────────────────────────────────────
OSM   ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─     2-3 m apart: the same line
```

This is not an error but the ordinary inaccuracy of a map. Such maps we count as agreeing.

**The second case: the line is on one map only.**

```text
BTN   ────────────────────────────────────────────

OSM   (no line here at all)
```

Here the maps really disagree. One of them knows the line, the other does not.

We need a number that tells the first case from the second. We take this one: **what share of the length of one map's lines has a line of the other map nearby**. The word "nearby" will have to be defined exactly, as a number of metres. We deal with this number in the first building block.

We are not inventing the method today: it was written into the plan of the LineReach study in advance [1].

The lesson has four questions:

1. What "nearby" means: how many metres, and why.
2. How to walk along a line and ask about every place on it.
3. How to find the distance from a place on one map to the nearest line of the other.
4. How to make sure we have calculated correctly.

The new code belongs to the QGIS layer: it works with geometry.

The check of the lesson:
- the share we get with our own count matches the share calculated in a completely different way, with QGIS tools;
- the number of places where we asked agrees with the length of the lines.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| BTN lines in the 1 km zone | the BTN lines layer | BTN, release of 26.06.2026 | EPSG:25830 | the lines file, already in the QGIS project |
| OpenStreetMap lines in the 1 km zone | the OSM lines layer | data up to 13.12.2026 | EPSG:25830 | the lines file, already in the QGIS project |

There is nothing to download today: we made both layers ourselves. The source attributions: "Obra derivada de BTN 2026 CC-BY 4.0 ign.es"; "© OpenStreetMap contributors", <https://www.openstreetmap.org/copyright>.

## The picture of the lesson

```text
1. lines of BTN                       ──────────────────────────
                                              |
2. a point every 5 m                  ●────●────●────●────●────●
                                              |
3. for every point: how far is             ●
   the nearest line of OSM?                |  3.2 m
                                      ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─   OSM
                                              |
4. a list of distances                [3.2, 3.0, 2.8, 41.5, 44.0, ...]
                                              |
5. how many of them are within        within 5 m:  ... points
   5 m? within 10 m?                  within 10 m: ... points
                                              |
6. the share of the length            ... % of BTN has an OSM line nearby
```

Then the same in the opposite direction: we walk along the OpenStreetMap lines and ask about BTN. And at the end, a check by another method.

## Building block 1. What "nearby" means

There is no code in this building block. We have to agree on a number.

If both maps were perfect, the same line would lie on them point for point, and "nearby" would mean "at zero metres". But maps are inaccurate, and how inaccurate is stated by BTN itself. Its specification records the positional accuracy of clearly identifiable points: a root mean square error of 3 metres, a maximum of 5 metres [3]. There is no separate figure for lines, so we take this one as a guide: a line on the BTN map may lie several metres to one side of the real one, and 5 metres is a reasonable first tolerance.

Hence the first number: **5 metres**. If an OpenStreetMap line runs no more than 5 metres from a BTN line, the difference can be fully explained by the inaccuracy of BTN. Most likely it is the same line.

But OpenStreetMap has its own inaccuracy, and nobody has declared it. So we also take a second number, twice as large: **10 metres**. It allows for the error of both maps at once.

Such a number is called a **tolerance**: a difference within it we count as agreement.

```text
distance from a place on BTN to the nearest line of OSM:

0 m            5 m            10 m
|--------------|--------------|------------------------------------------>
|  within 5 m  |
|        within 10 m          |
                              |  farther than 10 m: here OSM has no such line
```

We note that whatever falls within 5 metres also falls within 10. So the number for 10 metres is never smaller than the number for 5.

Both tolerances were written into the plan of the LineReach study [1], and both come from the accuracy of BTN; they were not fitted to the result. This matters: if a tolerance is fitted while looking at the result, it is easy to choose the one that makes the result look better.

We also say what this does not settle. When the plan was registered, we already knew the shares of agreement at these two tolerances from a trial run on Lena. This is recorded in the registration log of the LineReach study [6]: that is our name for the file `docs/OSF-LOG.md` in the LineReach repository, where we enter, by date, the deviations from the registered plan, the decisions and the notes on it. We keep this log for our own registered study; whoever repeats the work on their own data does not need one. For this reason too, the comparison of the maps on Lena is exploratory.

**In short:** for us "nearby" means "no more than 5 metres" and "no more than 10 metres". We calculate for both.

## Building block 2. A line turns into points

A line is a continuous thing; it has infinitely many places. We cannot ask about each one. So we do as in surveying a route: we set out chainage pegs at equal intervals and ask about each peg.

We take an interval of 5 metres: it too is written in the plan [1]. Then each peg stands for its own 5 metres of line.

Points along lines are placed by the tool `native:pointsalonglines` [2]. It has three fields:

| Field of the tool | What we write into it |
|---|---|
| `INPUT` | the lines layer |
| `DISTANCE` | the interval between points, in the units of the layer; for us, metres |
| `OUTPUT` | where to write the result; `"memory:"` – to memory |

```python
points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

The result is a new layer, no longer of lines but of points. How many are there?

```python
points_btn.featureCount(), points_btn.crs().authid()
```

```
(44396, 'EPSG:25830')
```

44,396 points, in the same coordinate reference system. Before trusting this number, we look at one line to see that the tool did exactly what we think it did.

We take the first line of the layer:

```python
first_line = next(lines_btn.getFeatures())
```

```python
first_line["id"], first_line.geometry().length()
```

```
(87970023, 492.687646094109)
```

The number of the line in BTN is 87970023, its length 492.7 metres.

Now we find the points that stand on exactly this line. How do we recognise them? We look at which fields the points have:

```python
points_btn.fields().names()
```

```
['fid', 'id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta', 'distance', 'angle']
```

We have already seen the first ten fields: they are the fields of a BTN line. The tool copied them to every point. So each point remembers the number of its line in the field `id` and its voltage class in the field `tensi_0710`. The last two fields are new:

| Field | What it holds |
|---|---|
| `distance` | how many metres from the start of the line to this point |
| `angle` | which way the line runs at this place; we do not need it today |

We collect into a list the points whose line number is the same as that of the first line:

```python
on_first_line = [feature for feature in points_btn.getFeatures() if feature["id"] == first_line["id"]]
```

It reads: go through all the points of the layer and take into the list those whose field `id` equals the number of the first line.

```python
len(on_first_line)
```

```
99
```

There are 99 points on the first line. Where do they stand? We look at the field `distance` of the first four. The notation `[:4]` takes the first four elements of a list:

```python
[feature["distance"] for feature in on_first_line[:4]]
```

```
[0.0, 5.0, 10.0, 15.0]
```

And of the last one. The notation `[-1]` takes the last element of a list:

```python
on_first_line[-1]["distance"]
```

```
490.0
```

The first point stands at the very start of the line, at zero. Then every 5 metres: 5, 10, 15. The last is at 490 metres. We draw it:

```text
start of the line                                                  end of the line
   |                                                                      |
   ●─────●─────●─────●─────●───── ... ─────●─────●─────●──────────────────|
   0     5     10    15    20             480   485   490              492.7 m

   |<--->|                                             |<---------------->|
     5 m                                                the tail, 2.7 m:
                                                        no point of its own
```

From 490 to the end of the line there remain 2.7 metres. This is less than the interval, and this tail did not get a point of its own.

How many points should there be on a line 492.7 metres long? We divide the length by the interval: 492.7 / 5 = 98.5. Whole intervals: 98. And one more point stands at the start, at zero. Total 99. We check with code. `int` drops the fractional part of a number:

```python
int(first_line.geometry().length() / 5) + 1
```

```
99
```

It agrees with what the tool gave.

Now we check the whole layer. If each point stands for 5 metres, then 44,396 points make roughly this many kilometres:

```python
points_btn.featureCount() * 5 / 1000
```

```
221.98
```

And the real length of all the BTN lines:

```python
sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```
221.84793353212825
```

221.98 against 221.85: a difference of 130 metres in 222 kilometres. It builds up at the ends of the lines: each of the 57 lines has a point at its very start and a tail without a point at its end. For our count this is six hundredths of a percent.

**In short:** the layer `points_btn` is the BTN lines marked with chainage pegs every 5 metres. One point stands for 5 metres of line. So a share of the points is a share of the length.

## Building block 3. One point: how far the nearest line of the other map is

We take the first point of the first line and give it a name of its own, so as not to lose it:

```python
first_point = on_first_line[0]
```

```python
first_point["id"], first_point["distance"]
```

```
(87970023, 0.0)
```

This is a point on line 87970023, at zero metres from its start.

The question to it: how far from this place is the nearest OpenStreetMap line? We do not know in advance which of the 132 lines is the nearest. So we ask the distance to each and choose the smallest.

The distance between two geometries is given by the method `distance`. The distance from a point to a line is the distance to the nearest place on that line, in a straight line:

```text
                 a line of OSM
      ──────────────────────────────────────
                      ^
                      |   distance: the shortest way
                      |   from the point to the line
                      ●
                  the point
```

We collect the distances to all the OpenStreetMap lines into a list:

```python
distances = [line.geometry().distance(first_point.geometry()) for line in lines_osm.getFeatures()]
```

It reads: for each line of the OpenStreetMap layer, take its geometry and ask the distance to the geometry of our point.

```python
len(distances)
```

```
132
```

132 distances: one for each line. We look at the three smallest. `sorted` puts the numbers in ascending order, `[:3]` takes the first three:

```python
sorted(distances)[:3]
```

```
[33.10699808435468, 35.60179272843346, 36.938571251590005]
```

The three nearest OpenStreetMap lines are 33, 36 and 37 metres from the point. The smallest is given by `min`:

```python
min(distances)
```

```
33.10699808435468
```

```text
      ────────────────────────────────    a line of OSM, 36.9 m away

      ────────────────────────────────    a line of OSM, 33.1 m away   <- the nearest
                  ^
                  |  33.1 m
                  ●═══════════════════    BTN, line 87970023
             first_point
                  |
                  v  35.6 m
      ────────────────────────────────    a line of OSM, 35.6 m away
```

The answer for this point: the nearest OpenStreetMap line is 33.1 metres away. That is further than 10 metres. At this place BTN has a line, and OpenStreetMap has no such line: there are others nearby, but not this one.

For comparison we take another point, the very last in the layer. First we put all the points of the layer into an ordinary list; we will need it again:

```python
all_points = list(points_btn.getFeatures())
```

```python
len(all_points)
```

```
44396
```

```python
last_point = all_points[-1]
```

```python
last_point["id"], last_point["distance"]
```

```
(250127638, 25680.0)
```

This point stands on another line, number 250127638, 25,680 metres from its start. The same question to it. We use the name `distances` again: we no longer need the earlier list.

```python
distances = [line.geometry().distance(last_point.geometry()) for line in lines_osm.getFeatures()]
```

```python
sorted(distances)[:3]
```

```
[0.39085866896311283, 586.3726964277272, 943.6870536771212]
```

```python
min(distances)
```

```
0.39085866896311283
```

Here the picture is different: one OpenStreetMap line runs 39 centimetres from the point, and the next only at 586 metres. This is the first case from the start of the lesson: the same line on two maps, drawn almost the same.

| Point | Nearest OpenStreetMap line | Within 5 m | Within 10 m |
|---|---|---|---|
| `first_point` | 33.1 m | no | no |
| `last_point` | 0.39 m | yes | yes |

**In short:** for one point we measure the distance to every line of the other map and take the smallest. One number per point.

## Building block 4. All the points: a list of distances

Now we do the same for all 44,396 points. For each we get one number, the distance to the nearest OpenStreetMap line, and put these numbers into a list.

How many distances will have to be measured? 44,396 points, 132 lines:

```python
len(all_points) * lines_osm.featureCount()
```

```
5860272
```

Almost six million. The computer will manage, but not instantly: for us it takes from half a minute to a minute, depending on the computer.

So as not to read the lines layer anew for every point, we take out the geometries of the OpenStreetMap lines once and put them into a list:

```python
osm_geometries = [line.geometry() for line in lines_osm.getFeatures()]
```

```python
len(osm_geometries)
```

```
132
```

We start an empty list for the answers. Its name says what it holds: the distance to the nearest line, in metres.

```python
nearest_m = []
```

Now the loop. It holds exactly what we did for one point, only for each point in turn. There are three lines; after the last we press **Enter** once more, on an empty line.

```python
for point in all_points:
    distances = [geometry.distance(point.geometry()) for geometry in osm_geometries]
    nearest_m.append(min(distances))
```

| Line | What it does |
|---|---|
| `for point in all_points:` | we take the points one at a time; the current point is called `point` |
| `distances = [...]` | the distances from this point to each of the 132 OpenStreetMap lines |
| `nearest_m.append(min(distances))` | the smallest of them goes onto the end of the list of answers |

The console falls silent and calculates. We wait until the `>>>` prompt appears again.

We check that the list has turned out as it should:

```python
len(nearest_m)
```

```
44396
```

As many answers as points. The order in the list is the same as that of the points: the first number belongs to the first point, the last to the last. We already know the answer for these two points, so we compare:

```python
nearest_m[0], nearest_m[-1]
```

```
(33.10699808435468, 0.39085866896311283)
```

33.1 metres and 0.39 metres: the very numbers from building block 3. The loop calculates the same as we did by hand.

And the spread:

```python
min(nearest_m), max(nearest_m)
```

```
(2.4707970111333404e-08, 1203.015797053462)
```

The first number is written with `e-08`: it is 0.000000025 metres, that is, zero. At some place the lines of the two maps coincided exactly. The second number: there is a place on BTN from which the nearest OpenStreetMap line is 1203 metres away.

**In short:** `nearest_m` is a list of 44,396 numbers. Each says how far the nearest OpenStreetMap line is from one BTN chainage peg.

## Building block 5. Counting from the list

The longest part is behind us. Now we have a list, and we can ask it questions without recalculating the distances.

How many points fall within the 5-metre tolerance? We collect into a list the distances that are no more than 5, and ask its length. The letter `d` is one distance from the list:

```python
within_5 = len([d for d in nearest_m if d <= 5])
```

The same for 10 metres:

```python
within_10 = len([d for d in nearest_m if d <= 10])
```

```python
within_5, within_10
```

```
(36870, 38573)
```

For 36,870 points out of 44,396 an OpenStreetMap line is no more than 5 metres away. For 38,573, no more than 10. The second number is larger than the first, as it should be.

We convert to shares: we divide by the number of all the points.

```python
within_5 / len(nearest_m), within_10 / len(nearest_m)
```

```
(0.8304802234435534, 0.8688395350932516)
```

0.830 and 0.869, that is, 83.0% and 86.9%.

We say it in words, in full, because this sentence is easy to get muddled:

> 86.9% of the length of the BTN lines has an OpenStreetMap line no more than 10 metres away.

And the other way round: 13.1% of the length of the BTN lines has no such line nearby. How many kilometres is that? The points outside the tolerance are all minus those that fell within; each stands for 5 metres:

```python
(len(nearest_m) - within_10) * 5 / 1000
```

```
29.115
```

29 kilometres of lines that are in BTN and that, in these places, are not on OpenStreetMap.

We look at the list more widely: we ask the same question for several distances at once. The loop prints the distance and the number of points no further than it:

```python
for limit in [1, 5, 10, 25, 100, 1000]:
    print(limit, len([d for d in nearest_m if d <= limit]))
```

```
1 19910
5 36870
10 38573
25 39568
100 40413
1000 44105
```

The same numbers as a table, with shares (the number of points divided by 44,396):

| No further than | Points | Share of BTN length |
|---|---|---|
| 1 m | 19,910 | 44.8% |
| 5 m | 36,870 | 83.0% |
| 10 m | 38,573 | 86.9% |
| 25 m | 39,568 | 89.1% |
| 100 m | 40,413 | 91.0% |
| 1000 m | 44,105 | 99.3% |

This table shows the main thing.

Up to 5 metres the share grows fast: from 44.8% to 83.0%. This is the first case, the same line drawn slightly differently.

From 5 to 10 metres the gain is small: 38,573 − 36,870 = 1,703 points out of 44,396, that is 3.8 percentage points. And beyond that the share almost stands still: from 10 to 25 metres it gained 2.2 points, from 25 to 100 another 1.9.

What does this mean? If the maps disagreed because of a shift, they would "come together" with a somewhat larger tolerance. That does not happen. Most of the 13% of the length that did not fall within 10 metres does not fall within 100 either. This is the second case: the lines there are not shifted; OpenStreetMap simply does not have them.

**In short:** 83.0% of the length of the BTN lines is confirmed by the OpenStreetMap map within 5 metres, and 86.9% within 10 metres. The rest is mostly lines that OpenStreetMap does not have at all.

## Building block 6. The other way round

We walked along the BTN lines and asked: is there OpenStreetMap nearby? But we can also go the other way: along the OpenStreetMap lines, asking about BTN. This is a different question, and its answer is different. Why, a small example shows:

```text
BTN    ════════════════════════════         one line

OSM    ────────────────────────────         the same line, 1 m away
OSM                     ───────────────────────────    one more line, only on OSM


walking along BTN:  every point has a line of OSM nearby          -> 100 %
walking along OSM:  the points of the second line have no BTN     -> less than 100 %
```

Walking along BTN, we learn how much of what BTN knows OpenStreetMap knows too. About the extra OpenStreetMap line we learn nothing: we did not walk along it. To see it as well, we have to walk along OpenStreetMap.

We take the same steps from the other side. Points along the OpenStreetMap lines:

```python
points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_osm.featureCount()
```

```
46258
```

The geometries of the BTN lines, once:

```python
btn_geometries = [line.geometry() for line in lines_btn.getFeatures()]
```

```python
len(btn_geometries)
```

```
57
```

An empty list for the answers, with a different name, so as not to mix it up with the first:

```python
nearest_back = []
```

The loop is the same, only now the points are OpenStreetMap's and the lines BTN's. It runs faster: there are 57 lines, not 132.

```python
for point in points_osm.getFeatures():
    distances = [geometry.distance(point.geometry()) for geometry in btn_geometries]
    nearest_back.append(min(distances))
```

```python
len(nearest_back)
```

```
46258
```

We count from the list in the same way as in building block 5:

```python
back_5 = len([d for d in nearest_back if d <= 5])
```

```python
back_10 = len([d for d in nearest_back if d <= 10])
```

```python
back_5, back_10
```

```
(37089, 39034)
```

```python
back_5 / len(nearest_back), back_10 / len(nearest_back)
```

```
(0.8017856370789918, 0.8438324181763155)
```

80.2% and 84.4%. And the kilometres of OpenStreetMap lines with no BTN nearby:

```python
(len(nearest_back) - back_10) * 5 / 1000
```

```
36.12
```

Now both directions side by side:

| We walk along the lines of | We ask about | Points | Within 5 m | Within 10 m | Without a match within 10 m |
|---|---|---|---|---|---|
| BTN | OpenStreetMap | 44,396 | 83.0% | 86.9% | 29.1 km |
| OpenStreetMap | BTN | 46,258 | 80.2% | 84.4% | 36.1 km |

What the table says:

- Most of both maps agrees: about 85% of the length of each is confirmed by the other.
- Each map has something of its own: 29 kilometres are known only to BTN, 36 kilometres only to OpenStreetMap.
- Neither map contains the other completely. If we take only one, some lines will be lost.

That is why the tool takes both maps and counts the nearest line of either. Today this decision has a number behind it, calculated with our own code.

This is an exploratory count. Before the plan was registered we had already made a trial run on Lena, so in the plan of the LineReach study its numbers do not count as proof [1]. The test will be Cabrales: until then we do not open its data.

One caveat, and an important one. We compared the maps with each other, not with the ground. We do not know which of them is right where they disagree: a line may be real and missed on the second map, or it may have been taken down long ago and remain on the first.

## Checking the result a second way

We got the number 86.9% with our own loop. We check it by a method that has neither points nor a loop: with QGIS tools alone, by length.

The idea is this. We build a strip around the OpenStreetMap lines: 10 metres to each side. Everything inside the strip is, by definition, "no more than 10 metres from an OpenStreetMap line". Then we clip the BTN lines by this strip and measure how much length remains inside.

```text
          . . . . . . . . . . . . . . . . . . . . . . . . . . .
          .            10 m above the line of OSM              .
   OSM  ─────────────────────────────────────────────────────────
          .            10 m below the line of OSM              .
          . . . . . . . . . . . . . . . . . . . . . . . . . . .

   BTN  ═════════════════════════╗        inside the strip: counted
                                 ║
                                 ╚════════════════   outside the strip: not counted
```

The strip is built by the tool `native:buffer`, the same one we used to build the zones around the boundary. One field in it is new:

| Field of the tool | What we write into it |
|---|---|
| `INPUT` | the OpenStreetMap lines layer |
| `DISTANCE` | 10: the width of the strip to each side, in metres |
| `SEGMENTS` | 30: how many segments are used to draw a quarter circle at the rounded ends |
| `DISSOLVE` | new: `True` merges the strips of all 132 lines into one common feature |
| `OUTPUT` | `"memory:"` |

```python
near_osm = processing.run("native:buffer", {"INPUT": lines_osm, "DISTANCE": 10, "SEGMENTS": 30, "DISSOLVE": True, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
near_osm.featureCount()
```

```
1
```

One feature: all the strips have merged into one shape.

We clip the BTN lines by this strip with the tool `native:clip`, which we used to clip the lines by the zone: `INPUT` – what we cut, `OVERLAY` – what we cut with.

```python
btn_near_osm = processing.run("native:clip", {"INPUT": lines_btn, "OVERLAY": near_osm, "OUTPUT": "memory:"})["OUTPUT"]
```

The length of what remained inside the strip, and the length of all the BTN lines, in kilometres:

```python
near_km = sum(feature.geometry().length() for feature in btn_near_osm.getFeatures()) / 1000
```

```python
total_km = sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```python
near_km, total_km
```

```
(192.76574594130633, 221.84793353212825)
```

Of the 221.8 kilometres of BTN lines, 192.8 lie inside the strip. The share:

```python
near_km / total_km
```

```
0.8689093599936093
```

And the length of what remained outside:

```python
total_km - near_km
```

```
29.082187590821917
```

We compare the two methods:

| | Our loop over points | Strip and clip |
|---|---|---|
| share of BTN within 10 m of OpenStreetMap | 86.88% | 86.89% |
| length of BTN without a match | 29.1 km | 29.1 km |

Two methods built in completely different ways differ by one hundredth of a percentage point. That hundredth is the price of the 5-metre interval: with points we measure the length in pieces, while the clip measures it exactly. So the interval is fine enough, and our count can be trusted.

## Looking at the map

The layer `btn_near_osm` is the parts of the BTN lines that are confirmed by the OpenStreetMap map. We put it into the project above the BTN lines layer. Then, wherever a BTN line shows from underneath it, OpenStreetMap has no such line.

We give the layer a name and add it to the project:

```python
btn_near_osm.setName("btn_near_osm_10m")
```

```python
QgsProject.instance().addMapLayer(btn_near_osm)
```

```
<QgsVectorLayer: 'btn_near_osm_10m' (memory)>
```

The console answered with the layer itself: that is how it shows that the layer has been added.

Now we set up the look. Right-click the layer → **Properties… → Symbology**:

- the layer `lines_btn` we give a red colour and a width of 0.8;
- the layer `btn_near_osm_10m` we give a green colour and a width of 0.8; it should stand above `lines_btn` in the list of layers;
- the layers `lines_osm` and `lines_ideas` we switch off for a while with their tick boxes.

The green is the BTN lines confirmed by the OpenStreetMap map. The red that remains visible is those 29 kilometres that only BTN knows.

```{figure} ../images/ch05-04-btn-without-osm.png
:alt: The map of the QGIS project: the boundary of Lena and the BTN lines in two colours: the green parts are confirmed by the OpenStreetMap map within 10 metres, the red parts show where OpenStreetMap has no such line. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The map of the QGIS project: the boundary of Lena and the BTN lines in two colours: the green parts are confirmed by the OpenStreetMap map within 10 metres, the red parts show where OpenStreetMap has no such line. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

The layer `btn_near_osm_10m` lives in memory: its features will disappear together with QGIS, and the saved project would keep only the name of the layer, with no features. To avoid that, we remove it: right-click the layer → **Remove Layer…**. We switch `lines_osm` and `lines_ideas` back on and save the project: **Project → Save**.

## Recording it in the assumptions

Assumption A3 has the sentence: the accuracy of OpenStreetMap here is not known until we compare it with BTN. Today we compared them, and the sentence is out of date. We replace it with what we measured.

We open the tool folder `linereach` in VS Code, the file `docs/ASSUMPTIONS.md`, section A3. Its first paragraph is now this:

```markdown
BTN specification, section 4.1: root mean square error 3 m, maximum 5 m, measured on clearly identifiable points; for lines, above all in forest, the error is probably larger. The accuracy of OpenStreetMap here is not known until it is compared with BTN.
```

We replace it entirely. Instead of `<date>` we write the day on which we calculated:

```markdown
BTN specification, section 4.1: root mean square error 3 m, maximum 5 m, measured on clearly identifiable points; for lines, above all in forest, the error is probably larger. OpenStreetMap states no accuracy. Compared in Lena on <date>, inside the 1 km zone, with a point every 5 m of line: 83.0 % of the length of the BTN lines has an OpenStreetMap line within 5 m and 86.9 % within 10 m; 80.2 % and 84.4 % of the OpenStreetMap length has a BTN line that near. Each map has lines that the other lacks: 29 km of BTN and 36 km of OpenStreetMap have no line of the other map within 10 m. Lena is exploratory in the registered plan of the study (section 10); these figures are not a confirmatory result.
```

At the top of the file we update the version line: `Version 0.3` and today's date. We save the file.

We record the change in the history. In the VS Code terminal (**View → Terminal**) we look at what has changed:

```bash
git status
```

The answer should contain the line `modified:   docs/ASSUMPTIONS.md`. We put this file into the commit and make the commit:

```bash
git add docs/ASSUMPTIONS.md
```

```bash
git commit -m "Assumptions: A3 with the comparison of BTN and OpenStreetMap in Lena"
```

And push it to GitHub:

```bash
git push
```

## Did you know

The strip method was not invented by us. In 1997 Michael Goodchild and Gary Hunter proposed measuring the accuracy of a line on a map in exactly this way: build a strip around the more accurate line and count what share of the length of the line being tested falls into it [4]. Our case differs in one thing: they had an "accurate" map and a "tested" one. For us neither of the two is designated as accurate, so we count in both directions.

## Programmer's secrets

**First one point by hand, then the loop.** The two numbers we got for the first and the last point were later found at the start and at the end of the list. That is how we knew the loop does what was intended.

**A long calculation is done once and kept in a list.** The distances took a minute to calculate. Questions to the finished list (5 metres, 10, 25, 100) are answered instantly.

**Different things, different names.** We named `first_point` and `last_point` separately from `point`, over which the loop runs. After the loop, the name `point` holds the last point, and it is very easy to take it by accident instead of the one needed.

**The question "both ways".** The share of A that has B nearby and the share of B that has A nearby are different numbers.

**A tolerance is taken from the source, not from the result.** And where it comes from is recorded.

**A number is checked by a method built differently.** The loop over points and the clip by the strip share not a single line of code, yet their answer is the same.

## New terms

| Term | What it means |
|---|---|
| tolerance | the distance within which a difference between two maps is counted as agreement |
| `native:pointsalonglines` | a Processing tool: points along lines at a given interval |
| `distance` field of a point | how many metres from the start of the line to this point |
| `[:4]` | the first four elements of a list |
| `sorted` | the numbers of a list in ascending order |
| `DISSOLVE` | a field of the tool `native:buffer`: merge the result into one feature |
| strip around the line (buffer) | all the places no further than a given distance from the line |
| registration log (`docs/OSF-LOG.md`) | a file in the LineReach repository where we enter, by date, the deviations from the registered plan of the LineReach study, the decisions and the notes on it |

## If something goes wrong

**`IndexError: list index out of range`** in the line with `mapLayersByName(...)[0]`. There is no layer with that name in the project: the list is empty and has no first element. We run the script that makes this layer.

**The console takes a long time to answer after the loop.** This is normal: six million distances take from half a minute to a minute. We wait for the `>>>` prompt.

**After the loop the console shows `...`, and nothing happens.** The console is waiting for the end of the loop. We press **Enter** on an empty line.

**`nearest_m` holds twice as many numbers as there are points.** The loop was run a second time, and the list was not started again before it. We run `nearest_m = []` and repeat the loop.

**The shares are different: about 0.83 and 0.88 instead of 0.869 and 0.844.** The number of points of one map was divided by the number of points of the other. `within_10` is divided by `len(nearest_m)`, and `back_10` by `len(nearest_back)`.

**All the distances are huge, thousands and millions.** One of the layers is not in metres. We check `crs().authid()` for both: it should be `'EPSG:25830'`.

**After the project is opened, `btn_near_osm_10m` is in the list of layers, but its lines are not on the map.** The project was saved together with the layer from memory: the name remained, the features did not. We remove the layer and save the project.

## Your data

Nothing we have done depends on Lena: we need two lines layers in one coordinate reference system in metres. For your own area, look at three things. How much the shares differ in the two directions: a large difference means one map is noticeably more complete than the other. How the share grows from 5 metres to 10 and on to 25: if it hardly grows, the maps disagree not by a shift but by omissions. And how many kilometres each map alone knows: that is the price of giving up the second map.

## Three questions to think about

1. The sums of the lengths of the two maps are almost equal: 221.8 and 231.0 km. Why could we not conclude from this that the maps agree?

:::{dropdown} Answer
A sum does not say where the lines lie. BTN has 29 kilometres of lines that are not on OpenStreetMap, and OpenStreetMap has 36 kilometres that are not in BTN. In the sums these two numbers almost cancel each other out. They can be seen only by comparing place by place.
:::

2. From a tolerance of 10 metres to a tolerance of 100 metres the share grew only from 86.9% to 91.0%. What does this say about the cause of the disagreement?

:::{dropdown} Answer
If a line were on both maps but shifted, it would be found with a large tolerance. Since it is not found even at 100 metres, at that place the second map has no line at all. The main cause of the disagreement is omissions, not shifts.
:::

3. We found places where a line is in BTN and not on OpenStreetMap. Can we say that OpenStreetMap is wrong there?

:::{dropdown} Answer
No. We compared the maps with each other, not with the ground. Perhaps the line is real and was not drawn on OpenStreetMap. Perhaps the line was taken down long ago and remained in BTN. This can only be found out from an image of the ground or on site.
:::

## Three exercises

1. What share of the length of the OpenStreetMap lines has a BTN line no more than 25 metres away? And how many kilometres of OpenStreetMap lines do not have one even within 25 metres? The list `nearest_back` is already in the console.

:::{dropdown} Answer
```python
back_25 = len([d for d in nearest_back if d <= 25])
```

```python
back_25, back_25 / len(nearest_back)
```

```
(40768, 0.8813178261057547)
```

```python
(len(nearest_back) - back_25) * 5 / 1000
```

```
27.45
```

88.1% within 25 metres; 27.5 km of OpenStreetMap lines have no BTN line even there.
:::

2. How many lines of each voltage class are there in the BTN lines layer? Count them with a dictionary: the key is the class code from the field `tensi_0710`, the value a counter.

:::{dropdown} Answer
```python
counts = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    counts[code] = counts.get(code, 0) + 1
```

```python
counts
```

```
{'01': 43, '03': 3, '02': 6, '04': 5}
```

43 + 3 + 6 + 5 = 57: all the lines of the layer.
:::

3. Print the share `within_10` of all the points in one line, as a percentage with one decimal place, with an f-string.

:::{dropdown} Answer
```python
print(f"{within_10 / len(nearest_m) * 100:.1f} %")
```

```
86.9 %
```
:::

## Notes and sources

1. LineReach study, registration on OSF (the record is dated 7 December 2026), analysis plan, section 8.3 "Source agreement (RQ1)": points every 5 m, tolerances of 5 and 10 m, in both directions; section 10: Lena is the exploratory municipality, Cabrales the test municipality. <https://doi.org/10.17605/OSF.IO/2CF6X>
2. QGIS User Guide 4.4, Processing algorithms: Points along geometry, Buffer; Clip. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> (accessed 15.12.2026).
3. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones": section 4.1, positional accuracy of clearly identifiable points, pp. 4–5. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf>
4. M. F. Goodchild, G. J. Hunter, "A simple positional accuracy measure for linear features", International Journal of Geographical Information Science, 11(3), 1997, pp. 299–306. <https://doi.org/10.1080/136588197242419>
5. The answers of the code were obtained by us on 15.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS), on the layers of the lines file: BTN of the release of 26.06.2026 and the OpenStreetMap extract with data up to 13.12.2026.
6. LineReach study, registration log `docs/OSF-LOG.md` in the LineReach repository, entry of 16 December 2026 "prior knowledge, addition to section 10": the shares of agreement of BTN and OpenStreetMap at the tolerances of 5 and 10 m were known from a trial run when the tolerances were written into the registration. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
