---
title: "The result of the distance check: completeness of the line maps"
---

## Where we left off

From the 4183 residential buildings of Lena we chose 100 at random, with a seed recorded in advance: 20 from each distance band. We found each of the 100 buildings on the PNOA orthophoto and, blind, without seeing the calculated distance, marked the nearest line on metal towers. The result is in the sample layer `check_sample` of the file `output/checks.gpkg`. Each building there has two fields: `seen_note`, the outcome of the check, one of five, and `seen_distance_m`, the measured distance in metres.

During the check we departed from the rule: we marked only lines on metal towers, because a wooden pole in a village cannot be told apart from a lamp post on the image. The deviation is recorded, with the date and the reason, in the tool's check rules `CHECKS.md`; we also recorded it in the registration log of the LineReach study, `docs/OSF-LOG.md` [2].

Today we compare what was measured with what was calculated and answer three questions: does the tool calculate correctly, do the line maps match what can be seen on the photo, and if not, what is missing from the maps.

Files and layers of the lesson. There are two new names, the check result script and the check result table:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `check_sample` | **sample layer** | the 100 buildings of the sample with the measured distances |
| layer `buildings_bands` | **bands layer** | the residential buildings of Lena with the calculated distance and band |
| layers `lines_btn`, `lines_osm`, `lines_ideas` | **three lines layers** | the BTN, OpenStreetMap and IDEAS lines |
| `config/distance_bands.csv` in the tool folder | **bands file** | the limits of the bands: 10, 25, 50 and 100 m |
| `config/checks.csv` in the tool folder | **checks file** | sample sizes, thresholds and the seed |
| `scripts/06_07_check_result.py` | **check result script** | new: compares what was measured with what was calculated and saves the result |
| `output/check_distances.csv` | **check result table** | new: only the totals, nothing about individual buildings |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. Version 0.1 of the tool answers the first half: the distance from each residential building to the nearest line, and the band of that distance. Before the version is called finished, its numbers are checked against an independent source, as promised in `CHECKS.md` and in the registration of the LineReach study on OSF, section 9 [1, 2].

The distance check goes in three steps. The sample has been drawn. The manual check of the 100 buildings on the orthophoto has been done. Today is the third step, the count. Its result is the study's first number for the paper, whatever it turns out to be. Lena is the exploratory municipality, so the result is exploratory. Today's result concerns not only the check but the design of the tool: it will show what data the tool lacks and what it must be able to take in. Next comes the line completeness map; with it version 0.1 will be ready.

## Preparation: the project and the core

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**):

```python
project = QgsProject.instance()
```

```python
sorted(layer.name() for layer in project.mapLayers().values())
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'check_sample', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'pnoa', 'pnoa_sample', 'residential_buildings', 'zone_1km', 'zone_20km']
```

`sorted` gives the names in alphabetical order. We need five layers: `check_sample`, `buildings_bands` and the three lines layers. The layer `pnoa_sample` is only in our project: it holds the squares of the orthophoto around the buildings of the sample, which we saved to disk so as not to wait for the service on every move of the map. Anyone who looked at the image directly from the service does not have this layer; we do not need it today.

We bring in the tool's core: we add the folder `scripts` to the list of folders where Python looks for modules, and load the module `linereach_core`:

```python
sys.path.append(project.homePath() + "/scripts")
```

```python
import linereach_core as core
```

We read the band limits from the bands file. The core function `read_bands` checks the file itself: the bands follow one another, with no gaps:

```python
bands = core.read_bands(Path(project.homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
[(band.band, band.from_m, band.to_m) for band in bands]
```

```
[(1, 0.0, 10.0), (2, 10.0, 25.0), (3, 25.0, 50.0), (4, 50.0, 100.0), (5, 100.0, None)]
```

Five bands: up to 10 m, from 10 to 25, from 25 to 50, from 50 to 100, and 100 m and beyond. The lower limit belongs to the band, the upper one does not: a building exactly 10 m away is in the second band. So `no_line_100m`, with 100 m recorded, falls into the fifth.

## What we want to know

Does the tool calculate the distance correctly; how many of the 100 buildings turned out on the orthophoto to be in the same band as on the maps, how precisely we know that share, and whether the threshold of 90 out of 100 was met; and for how many buildings the line seen on the photo is not on the maps.

The picture of the lesson:

```
check_sample: 100 buildings, measured distance  ->  measured band
                                                         |
buildings_bands: band computed by the tool  ------------>| compare, building by building
lines_btn: distance to the nearest BTN line -> band ---->|
lines_osm, lines_ideas: the same, each map on its own -->|
                                                         v
confirmed: the measured band equals the reference band
        |
        |  count, 95 % interval (Wilson), threshold 90 of 100
        v
output/check_distances.csv: totals only, and how complete each map is
```

The diagram reads like this. At the top left is the sample layer: each building has a measured distance, and from it comes a measured band. Below is what we compare it with: the band calculated by the tool; the band from the distance to the nearest BTN line; the same separately for OpenStreetMap and for IDEAS. The arrows meet on the right: building by building, we set the measured band next to each of these. A building is **confirmed** if the bands are the same. Below comes the count: how many are confirmed, a confidence interval for that share, and the comparison with the threshold of 90 out of 100. At the bottom is the result table: only the totals, and on how many maps the line seen on the photo is missing.

Step by step:

1. **The comparison rule.** What we compare with and why; it was written down before we joined the data.
2. **Measured and calculated side by side.** For each building, the band from the orthophoto, the tool's band and the distances to each map.
3. **The count and its precision.** How many are confirmed, and what "70 out of 100" means for a sample of 100.
4. **What is missing from the maps.** The result by band, the completeness of each map, and the lines that the photo and the maps count differently.

The new skill of the lesson is counting a share of matches and a confidence interval for it. The result code belongs to the QGIS layer; the interval formula is plain Python, but for now it lives in the check result script, not in the core.

The check of the lesson: the distance to BTN calculated today matches the distance the tool recorded for the buildings whose nearest line is from BTN. This way we separate the tool's calculation from the data it receives.

## Data for this lesson

There are no new data. The sample layer is our measurement on the PNOA orthophoto (IGN, CC BY 4.0 scne.es). The bands layer: cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026; IDEAS 1:5000 lines, flight of 2003. All in EPSG:25830.

The lesson shows no individual buildings: no references, no places. Only totals.

## Building block 1. The comparison rule, before the join

On the orthophoto we marked only lines on metal towers. The tool, however, calculated the distance to any line on the two maps, BTN and OpenStreetMap, including lines on wooden poles in villages. If we compared directly, a building next to a village pole would come out "not confirmed", although neither the map nor we would be wrong: we would simply have measured to different things.

In assessing the accuracy of maps this is a general rule: a map is compared with a reference made to the same definition. The criteria by which the reference assigns an answer are called the **response design**, and it must match what the map depicts [3, 4]. Besides, the reference itself can be wrong, and this has to be said together with the result [5].

So before joining what was measured to what was calculated, we write the comparison rule in `CHECKS.md` and publish it. It has five points:

- **the main comparison** is with the band of the distance to the nearest BTN line. Of the three maps, BTN is the closest to what we marked: it has lines on supports and no village street networks;
- **the second comparison**, also for the report, is with the band calculated by the tool, as originally written;
- **each map separately**, BTN, OpenStreetMap, IDEAS, as a description, with no threshold;
- **possible gaps in the maps**: buildings whose line on the orthophoto turned out to be in a closer band than the nearest line of all three maps;
- the threshold is unchanged: fewer than 90 confirmed out of 100 is a failure; a building without a measurement is not confirmed.

We open `CHECKS.md` of the tool folder and, at the end of the section `## Changes to these rules`, we add three entries:

```
- **23 December 2026.** Distances: how the measured distances are compared with the computed ones, fixed and published before the two are joined. Main comparison: the measured distance of each building is set against the distance from the building to the nearest BTN line of any voltage class, computed by the tool in the same way as the other distances; a building is confirmed when both fall in the same band of `config/distance_bands.csv`. Reason: the check recorded only lines on metal pylons (entry above), and of the three line maps BTN is the closest to that scope: it maps lines on towers or poles and holds no low-voltage street networks. Accuracy assessment compares a map with a reference made under the same definition (Olofsson et al. 2014, Remote Sensing of Environment 148:42-57; Stehman and Foody 2019, Remote Sensing of Environment 231:111199). Second comparison, also reported: against the distance computed from all three maps, as the rule of 22 December 2026 states. Unchanged: `no_line_100m` counts as 100 m, a building with no measurement is not confirmed, and fewer than 90 of 100 confirmed is a failure. A building whose measured line falls in a nearer band than the nearest line of all three maps is reported as a possible gap in the maps. The reference is itself imperfect (lines identified by eye on 0.25 m imagery, by one person; Foody 2024, Geomatics 4:81-90); this is stated wherever the result is reported.
- **23 December 2026.** Correction of the entry above, before any measured distance was joined with a computed one. The second comparison is against the band the tool computed, from the distance to the nearest line of BTN or OpenStreetMap: the tool reads these two maps, and the IDEAS lines are a source of the study only (data register). "All three maps" was wrong there. The rule on possible gaps keeps all three maps: a building is reported as a possible gap when its measured line falls in a nearer band than the nearest line of BTN, OpenStreetMap and IDEAS.
- **23 December 2026.** Distances: the measured distances are also compared with each line map on its own (BTN, OpenStreetMap, IDEAS), in the same way as the main comparison, and reported as a description with no threshold. Fixed before the join.
```

The second entry is a correction of the first. In the first, the second comparison is named inexactly, "all three maps", although the tool reads two maps, BTN and OpenStreetMap. We do not rewrite a rule once it is written: the correction goes in a separate dated entry, also before the data are joined. The third entry adds the comparison with each map on its own. We save the file and publish the rule, before the first comparison:

```
git add CHECKS.md
git commit -m "Distance check: how measured and computed distances are compared, fixed before they are joined"
git push
```

The date of the commit on GitHub is the evidence that the comparison rule existed before we joined the data.

Why so strictly "before"? If we first look at the result and then choose what to compare with, we will without meaning to choose the comparison with more matches. A rule written down in advance closes that door. Deviations from a plan happen in any work; they are acceptable if they are described openly and with a reason [8].

**In short:** we compare what we measured with a map that depicts the same thing; the rule is written down before the data are joined.

## Building block 2. Measured and calculated side by side

**What we measured.** We take the sample layer and count the outcomes. `Counter` counts how many times each value occurs:

```python
sample = project.mapLayersByName("check_sample")[0]
```

```python
from collections import Counter
```

```python
Counter(f["seen_note"] for f in sample.getFeatures())
```

```
Counter({'measured': 81, 'no_line_100m': 19})
```

For 81 buildings a line on metal towers was found closer than 100 m and measured. For 19 there is no such line closer than 100 m. None of the three outcomes without a measurement occurred: every building got a number. We put the measurements into a dictionary: the key is the cadastral reference of the building, the value is the measured distance:

```python
measured = {f["localId"]: f["seen_distance_m"] for f in sample.getFeatures()}
```

```python
len(measured), min(measured.values()), max(measured.values())
```

```
(100, 0.5, 100.0)
```

100 buildings. The closest is half a metre from a line: the conductors pass right over it or right next to it. The farthest is 100 m: that is the outcome `no_line_100m`.

We turn each distance into a band with the core function `band_for_distance`:

```python
seen_band = {local_id: core.band_for_distance(distance, bands) for local_id, distance in measured.items()}
```

```python
sorted(Counter(seen_band.values()).items())
```

```
[(1, 14), (2, 9), (3, 25), (4, 33), (5, 19)]
```

These are the **measured bands**: 14 buildings closer than 10 m to a line on metal towers, 9 from 10 to 25 m, and so on.

**What the tool calculated.** From the bands layer we take the band only of the 100 buildings of the sample: the condition `if b["localId"] in measured` skips the other 4083:

```python
tool_band = {b["localId"]: b["band"] for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
len(tool_band), sorted(Counter(tool_band.values()).items())
```

```
(100, [(1, 20), (2, 20), (3, 20), (4, 20), (5, 20)])
```

20 from each band: that is how the sample was drawn. A difference can already be seen here: the tool put 20 buildings in the first band, while on the orthophoto there are 14.

**The distance to each map.** The main comparison is with BTN, so we calculate the distance from each building of the sample to the nearest BTN line, and at the same time to OpenStreetMap and IDEAS. We do it the same way the tool calculates the distance: a spatial index with geometries and `nearestNeighbor`. The dictionary `maps` holds the three lines layers by short names, the dictionary `index` an index for each:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
maps = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm", "ideas"]}
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
```

The function `nearest_distance` returns the distance from a building to the nearest line of one map. The index stores the lines themselves, so it finds the nearest one by the real line, not by its box; `distance` calculates the distance from that line to the wall. If the index returned several lines at equal distance, `min` takes the smaller. This is one console entry of three lines; after the last line we press **Enter** once more, on the empty line:

```python
def nearest_distance(name, geometry):
    ids = index[name].nearestNeighbor(geometry, 1)
    return min(index[name].geometry(line_id).distance(geometry) for line_id in ids)
```

Now for each building and each map. `map_distance` is a dictionary of dictionaries: `map_distance["btn"][building reference]` is the distance to BTN:

```python
map_distance = {name: {} for name in maps}
```

```python
for building in sample.getFeatures():
    for name in maps:
        map_distance[name][building["localId"]] = nearest_distance(name, building.geometry())
```

```python
[len(map_distance[name]) for name in maps]
```

```
[100, 100, 100]
```

**The tool's calculation is correct.** For the buildings whose nearest line is from BTN, the tool has already recorded the distance to BTN in the bands layer. Today's number must match it. In the dictionary `tool` the value is a pair, the distance and the source; in the second console entry, in `for local_id, (distance, source) in tool.items()`, the brackets unpack that pair straight into two names:

```python
tool = {b["localId"]: (b["distance_m"], b["line_source"]) for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
from_btn = [local_id for local_id, (distance, source) in tool.items() if source == "BTN"]
```

```python
len(from_btn), max(abs(tool[local_id][0] - map_distance["btn"][local_id]) for local_id in from_btn)
```

```
(51, 0.004956713956403291)
```

For 51 buildings of the sample the nearest line is from BTN, and the largest difference is half a centimetre. This is not an error: the field `distance_m` stores the distance with two decimal places, that is, to the centimetre, and rounding gives a difference of less than 0.005 m. So we calculate the distance to BTN the same way as the tool.

**In short:** the measured band, the tool's band and the distance to each map now lie side by side in dictionaries by building reference.

## Building block 3. The count and its precision

**The main comparison.** We turn the distances to BTN into bands and count the buildings whose measured band is the same as the BTN band:

```python
btn_band = {local_id: core.band_for_distance(distance, bands) for local_id, distance in map_distance["btn"].items()}
```

```python
confirmed = sum(1 for local_id in measured if seen_band[local_id] == btn_band[local_id])
```

```python
confirmed
```

```
70
```

`sum(1 for … if …)` adds one for every building where the condition holds, that is, it counts those buildings. **70 out of 100.**

**The second comparison**, with the tool's band:

```python
confirmed_tool = sum(1 for local_id in measured if seen_band[local_id] == tool_band[local_id])
```

```python
confirmed_tool
```

```
74
```

**74 out of 100.** The threshold is 90. Both comparisons are below it.

**How precisely we know this share.** 70 out of 100 is what one sample gave. Another random sample would have given, say, 66 or 75. A **confidence interval** says within which limits the true share most probably lies. The familiar school formula, the share plus or minus 1.96 standard errors (the standard error measures how much the share changes from one random sample to another), behaves badly for shares and small samples: its interval covers the true share noticeably less often than the promised 95% [7]. For such cases the **Wilson interval** is recommended [6, 7]. The formula is longer, but each part of it is simple:

- `share` is the share in the sample, `successes / n`;
- `z` is 1.96, the number for 95%;
- `centre` is the middle of the interval: the share, shifted slightly towards 0.5 (near the edges, around 0 and 1, the spread is smaller, and the formula takes this into account);
- `half` is the half-width of the interval.

`math.sqrt` is the square root; the module `math` is already loaded in the console. The function returns the lower and upper limits, rounded to three places. This is one console entry of five lines; after the last line we press **Enter** once more, on the empty line:

```python
def wilson(successes, n, z=1.96):
    share = successes / n
    centre = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    return round(centre - half, 3), round(centre + half, 3)
```

```python
wilson(confirmed, 100)
```

```
(0.604, 0.781)
```

```python
wilson(confirmed_tool, 100)
```

```
(0.646, 0.816)
```

The main comparison: the true share of confirmed buildings most probably lies between 60% and 78%. The second: between 65% and 82%. "True" here means the share under the same draw, 20 buildings from each band, and not the share among all the buildings of the municipality; we come back to this in the section "Your data". For comparison, the interval if exactly 90 had been confirmed:

```python
wilson(90, 100)
```

```
(0.826, 0.945)
```

From 83% to 95%: about 12 percentage points wide, on average 6 either way; the interval is not symmetric: it is wider below 90% than above. That is exactly what is written in the checks file as the reason for taking 100 buildings. Our upper limits, 78% and 82%, are below 90%: even allowing for the randomness of the sample, the true share of confirmed buildings is most probably below the threshold.

**The result by the rule: the distance check failed.** "Failed" does not mean that the tool calculates wrongly: we have checked the calculation. What exactly did not match is the next building block.

**In short:** we count the confirmed buildings with `sum(1 for … if …)`; the Wilson interval gives the precision of the share; 70 out of 100 (95%: 60–78%) is below the threshold of 90.

## Building block 4. What is missing from the maps

The tool's calculation is correct: we checked that in the second building block. So the difference is not in the calculation but in the data the tool receives: in the line maps. We look at what exactly is wrong with them.

**By band.** The sample was drawn as 20 buildings from each band of the tool. How many were confirmed in each? The loop prints the band number, how many buildings are in it, how many were confirmed and the Wilson interval:

```python
for band in range(1, 6):
    in_band = [local_id for local_id in measured if tool_band[local_id] == band]
    ok = sum(1 for local_id in in_band if seen_band[local_id] == tool_band[local_id])
    print(band, len(in_band), ok, wilson(ok, len(in_band)))
```

```
1 20 11 (0.342, 0.742)
2 20 9 (0.258, 0.658)
3 20 18 (0.699, 0.972)
4 20 20 (0.839, 1.0)
5 20 16 (0.584, 0.919)
```

Where the nearest line is far, beyond 25 m, the photo and the maps almost always agree: 18, 20 and 16 out of 20. Where the line is close, within 25 m, only half agree: 11 and 9 out of 20. Close to a house means beside it, and beside houses there are the most lines, and they are different: several lines run in parallel, cross, and next to a line on metal towers stand the poles of another line. Which of them the map drew and which the photo shows is what decides the band.

**Completeness of the maps.** The main question: is the line we saw on the photo on the maps? For each building we count on how many of the three maps there is **no** line as close as on the photo. The condition "the band of the map is greater than the band of the photo" means that the nearest line of the map is farther than the one we saw, that is, the visible line is not on that map:

```python
missing = Counter(sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id]) for local_id in measured)
```

```python
sorted(missing.items())
```

```
[(0, 53), (1, 20), (2, 24), (3, 3)]
```

We read it: for 53 buildings the line we saw on the photo is on all three maps. For 20 it is missing from one map of the three. For 24, from two. For 3, from all three: we come back to these three buildings just below. In all, for 47 buildings out of 100 at least one map lacks a line on metal towers that stands on the ground. Each map on its own is incomplete, and incomplete in its own way. Separately for BTN, our main comparison:

```python
sum(1 for local_id in measured if core.band_for_distance(map_distance["btn"][local_id], bands) > seen_band[local_id])
```

```
22
```

For 22 buildings out of 100 the line that can be seen on the photo is not in BTN.

**The three buildings with no line on all three maps.** Our condition is strict: it compares bands. A line drawn on the map a couple of metres farther than we measured on the photo can also land in the next band, and the map gets "no line" although the line is on it. So we look at these three buildings separately. We collect them in a list:

```python
gaps = [local_id for local_id in measured if sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id]) == 3]
```

```python
len(gaps)
```

```
3
```

What we measured on the photo, in metres:

```python
sorted(round(measured[local_id], 1) for local_id in gaps)
```

```
[8.7, 9.4, 9.7]
```

And how much farther the nearest line of the maps lies:

```python
sorted(round(min(map_distance[name][local_id] for name in maps) - measured[local_id], 1) for local_id in gaps)
```

```
[1.4, 5.2, 7.7]
```

On the photo all three houses stand closer than 10 m to the line, in the first band, and the nearest line of the maps lies 1.4, 5.2 and 7.7 m farther and falls in the second. Differences like these are within the accuracy of the maps themselves: BTN, by its own specification, has a root mean square positional error of 3 m and a maximum error of 5 m [11], and a measurement on the photo has its own error too. Most probably it is the same line, drawn on the map a few metres to the side. So we cannot say of these three buildings that "the line is on none of the maps": by the rule they are three possible gaps, but the check found no building whose visible line is certainly missing from the maps.

For the rest this changes almost nothing. We count once more, but a map counts as lacking the line only when its nearest line is both in a farther band and more than 10 m farther than the measured one:

```python
sorted(Counter(sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id] and map_distance[name][local_id] - measured[local_id] > 10) for local_id in measured).items())
```

```
[(0, 56), (1, 19), (2, 25)]
```

At least one map lacks the line for 19 + 25 = 44 buildings instead of 47, and all three for none. This second count is a description and is not part of the check rule: the rule was written down before the join and stays as written.

**The other direction.** It also happens the other way round: the map has a line closer than the one we marked. What lines are these? We take from the bands layer the source and voltage class of the nearest line and look at the buildings where the tool's band is closer than the band of the photo:

```python
info = {b["localId"]: (b["line_source"], b["voltage_class"]) for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
sorted(Counter(info[local_id] for local_id in measured if seen_band[local_id] > tool_band[local_id]).items())
```

```
[(('BTN', '01'), 5), (('OSM', '01'), 7), (('OSM', 'no tag'), 7)]
```

19 buildings in all. For all of them the nearest line on the map is of class 01 (below 100 kV) or has no voltage given; none is of the higher classes. These are probably lines on concrete or wooden poles: we did not mark those on the photo, we marked only metal towers. If so, the map is not wrong here: the photo and the map simply count different lines. The type of support is not recorded in the bands layer, which is why we say "probably".

**Each map separately:**

```python
for name in maps:
    bands_of_map = {local_id: core.band_for_distance(distance, bands) for local_id, distance in map_distance[name].items()}
    print(name, sum(1 for local_id in measured if seen_band[local_id] == bands_of_map[local_id]))
```

```
btn 70
osm 56
ideas 63
```

No map agrees with the photo even three times out of four. The numbers differ because each map has its own set of lines: in one place lines on metal towers are missing, in another there are lines that we did not mark on the photo.

**In short:** the calculation is correct; the data differ. For 47 buildings out of 100 the line on metal towers seen on the photo is missing from at least one map; for 3 it falls, by the rule, in a farther band on all three maps, but only 1.4 to 7.7 m farther than measured, so most probably it is the same line; for 19 the map has a closer line of class 01 or with no voltage given that the photo did not mark, probably on poles.

## Into the script file

We gather everything into the check result script. What is new in it compared with the console:

- **The threshold comes from the checks file** (`min_correct`), rather than being typed into the script.
- **Input check:** each outcome is one of the five; the sample layer has exactly 100 buildings; all of them are in the bands layer.
- **A building without a measurement** gets the band `None` and is not confirmed, as the rule says. There are none in our sample, but the script must work where there will be some.
- **Result check:** the bands of the sample add up to 100.
- **The calculation is checked first:** the distance to BTN, calculated again, is compared with the one the tool recorded; a difference of a centimetre or more stops the script.
- **Completeness of the maps:** for each building, on how many of the three maps there is no line as close as on the photo.
- **Only the result is saved:** the table `output/check_distances.csv` with the number of confirmed buildings, the number of buildings and the limits of the Wilson interval for each comparison, and with the count of map completeness. No references, no places.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` under the name `06_07_check_result.py`. This is the **check result script**.

```python
# The result of the distance check: the distances measured on the PNOA orthophoto (layer check_sample)
# against the computed ones, by the comparisons fixed in CHECKS.md before the join.
# First, the calculation itself: the distance to BTN computed here must equal the distance the tool
# recorded. Main comparison: the band of the measured distance against the band of the distance to the
# nearest BTN line. Second: against the band the tool computed (BTN and OpenStreetMap). Also: each line
# map on its own, the result by sampled band, and how complete the maps are: for how many buildings the
# line seen on the orthophoto is missing from one, two or all three maps.
# Only totals are saved, to output/check_distances.csv; nothing about single buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import math
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex

import linereach_core as core


def wilson(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a share, 95 % by default (Wilson 1927)."""
    share = successes / n
    centre = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    return round(centre - half, 3), round(centre + half, 3)


def nearest_distance(index: QgsSpatialIndex, geometry) -> float:
    """Distance in metres from geometry to the nearest line of the index, as the tool measures it."""
    ids = index.nearestNeighbor(geometry, 1)
    return min(index.geometry(line_id).distance(geometry) for line_id in ids)


# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: int(row["value"]) for row in csv.DictReader(f) if row["check"] == "distances"}
min_correct = settings["min_correct"]
result_file = project_folder / "output" / "check_distances.csv"

# Check the input
names = ["check_sample", "buildings_bands", "lines_btn", "lines_osm", "lines_ideas"]
layers = {}
for name in names:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
sample = layers["check_sample"]
outcomes = {"measured", "no_line_100m", "hidden_trees", "image_quality", "no_building"}
measured = {}
for building in sample.getFeatures():
    if building["seen_note"] not in outcomes:
        raise ValueError(f"an outcome outside the list: {building['seen_note']}")
    measured[building["localId"]] = building["seen_distance_m"]   # None: no measurement
if len(measured) != 100:
    raise ValueError(f"{len(measured)} buildings in check_sample, expected 100")
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
tool_record = {b["localId"]: (b["distance_m"], b["line_source"]) for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
if len(tool_band) != len(measured):
    raise ValueError("some sampled buildings are not in buildings_bands")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
map_band = {}
map_distance = {}
nearest_of_three = {}
for name in ["lines_btn", "lines_osm", "lines_ideas"]:
    index = QgsSpatialIndex(layers[name].getFeatures(), flags=flags)
    distances = {b["localId"]: nearest_distance(index, b.geometry()) for b in sample.getFeatures()}
    map_distance[name] = distances
    map_band[name] = {local_id: core.band_for_distance(d, bands) for local_id, d in distances.items()}
    for local_id, d in distances.items():
        nearest_of_three[local_id] = min(d, nearest_of_three.get(local_id, d))
seen_band = {local_id: None if d is None else core.band_for_distance(d, bands) for local_id, d in measured.items()}


def confirmed(reference: dict) -> int:
    """Buildings whose measured band equals the reference band; no measurement is not confirmed."""
    return sum(1 for local_id in measured if seen_band[local_id] is not None and seen_band[local_id] == reference[local_id])


rows = [("main: BTN", confirmed(map_band["lines_btn"]), len(measured)),
        ("second: tool (BTN and OpenStreetMap)", confirmed(tool_band), len(measured))]
for name, label in [("lines_btn", "BTN"), ("lines_osm", "OpenStreetMap"), ("lines_ideas", "IDEAS")]:
    rows.append((f"each map: {label}", confirmed(map_band[name]), len(measured)))
for band in range(1, len(bands) + 1):
    in_band = {local_id: b for local_id, b in tool_band.items() if b == band}
    ok = sum(1 for local_id in in_band if seen_band[local_id] == band)
    rows.append((f"sampled band {band}: tool", ok, len(in_band)))
# the calculation: the tool stores distances to the centimetre, so equal means within 0.01 m
largest_difference = max(abs(d - map_distance["lines_btn"][local_id])
                         for local_id, (d, source) in tool_record.items() if source == "BTN")
# completeness: how many maps hold no line as near as the line seen on the orthophoto
missing = {count: 0 for count in range(4)}
for local_id in measured:
    if seen_band[local_id] is not None:
        count = sum(1 for name in map_band if map_band[name][local_id] > seen_band[local_id])
        missing[count] += 1
gaps = sum(1 for local_id in measured if seen_band[local_id] is not None
           and seen_band[local_id] < core.band_for_distance(nearest_of_three[local_id], bands))
no_measurement = sum(1 for d in measured.values() if d is None)

# Check the result
if sum(n for label, ok, n in rows if label.startswith("sampled band")) != len(measured):
    raise ValueError("the sampled bands do not add up to the sample")
if largest_difference >= 0.01:
    raise ValueError(f"the distance to BTN differs from the tool's by {largest_difference:.3f} m")
print(f"the tool's calculation reproduced: largest difference {largest_difference:.3f} m")
main_ok = rows[0][1]
verdict = "passed" if main_ok >= min_correct else "failed"
print(f"no measurement: {no_measurement}; possible gaps in the maps: {gaps}")
print("line seen on the orthophoto missing from 0, 1, 2, 3 maps:", [missing[count] for count in range(4)])
for label, ok, n in rows:
    low, high = wilson(ok, n)
    print(f"{label:40} {ok:3} of {n:3}  95 % interval {low:.3f}-{high:.3f}")
print(f"threshold: at least {min_correct} of 100 confirmed in the main comparison; the check {verdict}")

# Save: totals only
with open(result_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["comparison", "confirmed", "buildings", "wilson_low", "wilson_high"])
    for label, ok, n in rows:
        writer.writerow([label, ok, n, *wilson(ok, n)])
    writer.writerow(["possible gaps in the maps", gaps, len(measured), "", ""])
    for count in range(4):
        writer.writerow([f"line seen missing from {count} of 3 maps", missing[count], len(measured), "", ""])
print(f"saved: {result_file.name}, {len(rows) + 5} rows")
```

Lines that were not in the console:

| Line | What it does |
|---|---|
| `settings = {row["parameter"]: int(row["value"]) … if row["check"] == "distances"}` | the settings of the distance check from the checks file, in one dictionary |
| `None if d is None else core.band_for_distance(d, bands)` | a building without a measurement has no band |
| `largest_difference = max(abs(…) for … if source == "BTN")` | the largest difference between our distance to BTN and the one the tool recorded |
| `missing = {count: 0 for count in range(4)}` | counters for "the line from the photo is missing from 0, 1, 2, 3 maps" |
| `def confirmed(reference)` | one function for all comparisons: only what we compare with changes |
| `nearest_of_three.get(local_id, d)` | the value for a key, or `d` if there is no such key yet; this way the first map sets the starting value |
| `f"{label:40} {ok:3} …"` | `:40` and `:3` are field widths in characters, so that the columns line up |
| `writer.writerow([label, ok, n, *wilson(ok, n)])` | `*` unpacks the pair of limits into two separate values of the row |
| `open(result_file, "w", …)` | `"w"` means writing the file afresh: the result is calculated from the same data and comes out the same |
| `outcomes = {"measured", …}`, `not in outcomes` | the set of the five allowed outcomes; `not in` means "the value is not in it" |
| `label.startswith("sampled band")` | `True` if the string starts with these words: this way we take the five rows by band out of all the rows of the result |
| `csv.writer(f)`, `writer.writerow(list)` | writes the table as lists of values: one `writerow` is one line of the file; we have no dictionaries, so `DictWriter` is not needed |

## Running it

We save the script and press **Run Script**:

```
the tool's calculation reproduced: largest difference 0.005 m
no measurement: 0; possible gaps in the maps: 3
line seen on the orthophoto missing from 0, 1, 2, 3 maps: [53, 20, 24, 3]
main: BTN                                 70 of 100  95 % interval 0.604-0.781
second: tool (BTN and OpenStreetMap)      74 of 100  95 % interval 0.646-0.816
each map: BTN                             70 of 100  95 % interval 0.604-0.781
each map: OpenStreetMap                   56 of 100  95 % interval 0.462-0.653
each map: IDEAS                           63 of 100  95 % interval 0.532-0.718
sampled band 1: tool                      11 of  20  95 % interval 0.342-0.742
sampled band 2: tool                       9 of  20  95 % interval 0.258-0.658
sampled band 3: tool                      18 of  20  95 % interval 0.699-0.972
sampled band 4: tool                      20 of  20  95 % interval 0.839-1.000
sampled band 5: tool                      16 of  20  95 % interval 0.584-0.919
threshold: at least 90 of 100 confirmed in the main comparison; the check failed
saved: check_distances.csv, 15 rows
```

## Checking the result a second way

We have already obtained every number of the script in the console with other code: the difference of half a centimetre, 70 and 74, the Wilson intervals, 70, 56 and 63 by map, 11, 9, 18, 20 and 16 by band, 53, 20, 24 and 3 for map completeness. The numbers match. The three "possible gaps" by the rule are the same 3 buildings for which the line of all three maps fell in a farther band than on the photo.

We open the result table in any text editor: 16 lines, the first is the header. There are no building references in it.

## What this result means

**The tool calculates correctly.** The distance to BTN, calculated again, matched the tool's calculation to the centimetre. On the maps it has, the tool does exactly what it should.

**By the rule, the check failed: 70 out of 100 with a threshold of 90.** This number was written in the rule in advance, and we do not change it: that is the point of registration. But the cause of the failure is not the calculation but the data:

1. **The line maps are incomplete.** For 47 buildings out of 100 the line on metal towers that can be seen on the photo is missing from at least one of the three maps (with a margin of 10 m, for 44). The check found no building whose visible line is certainly on none of the maps: the three possible gaps by the rule are lines drawn 1.4 to 7.7 m farther. The lines that are drawn lie, on the whole, where they should: for 86.9% of the length of the BTN lines an OpenStreetMap line lies within 10 m [10]. But not all the lines are drawn.
2. **Lines do not run one at a time.** Near houses several lines often run in parallel and cross, and the map and the photo can show different lines of one corridor.
3. **The photo and the maps count different lines.** For 19 buildings the map has a closer line of class 01 or with no voltage given, probably on poles, which we deliberately did not mark on the photo.

Lena is the exploratory municipality, so this is an exploratory result.

**What follows for the tool.** The quality of the LineReach result depends on the completeness of the line maps, not on the calculation. The open maps, BTN, OpenStreetMap and IDEAS, are incomplete. Complete data on the lines are held by those who own them: the companies that operate the electricity networks. So the tool must be able to take a lines layer supplied by the user, for example one received from a network operator, instead of the open maps or together with them. Then the same correct calculation will rest on complete data. We will write this requirement into the specification, `docs/SPEC.md`, together with version 0.1, and build it into the Processing algorithm and the plugin: the lines layer becomes a run parameter.

We do not hide the result or adjust it. It goes into the specification, into the paper and into the study's registration log, `docs/OSF-LOG.md`, together with the rule by which it was obtained and the deviation we made along the way. We keep the log for the registered LineReach study, and it is in the LineReach repository [2]; anyone repeating the work on their own data without a registered study does not need to keep one.

## Did you know

Edwin Bidwell Wilson proposed his interval in 1927, in a four-page paper [6]. Yet textbooks went on for a long time giving the simple formula "the share plus or minus 1.96 standard errors". In 2001 Brown, Cai and DasGupta showed that this formula behaves erratically: for some shares and sample sizes its "95 per cent" interval covers the true share much less often, and the textbook advice on when it can be trusted is unreliable [7]. For small samples they recommended the Wilson interval.

What makes it better can be seen in the extreme case. If all 20 out of 20 were confirmed, the simple formula gives an interval of zero width: "exactly 100%, no uncertainty". For Wilson, 20 out of 20 gives a lower limit of 0.839: twenty buildings cannot prove that errors never happen. That is exactly our fourth distance band: 20 out of 20.

## Programmer's secrets

**The rule before the data.** The most reliable protection against fitting is to write down and publish what we compare with before we see the result. The date of publication confirms it.

**One function, many comparisons.** `confirmed(reference)` counts the same thing in five comparisons. If each comparison had its own loop, sooner or later one of them would get a typo, and the numbers would stop being comparable.

**Rounding is not an error, but it has to be recognised.** A difference of half a centimetre between two calculations of the same distance is the two decimal places of the field `distance_m`. Before looking for an error, we look at how precisely the number is stored.

**Totals are published, not houses.** The result table holds only counts. No building can be found from it.

## New terms

| Term | What it means |
|---|---|
| confirmed building | a building whose band on the orthophoto is the same as the band of the reference |
| response design | the rule by which the reference assigns an answer; it must match what the map depicts |
| confidence interval, Wilson interval | the limits within which the true share most probably lies; for shares and small samples, the Wilson formula |
| standard error | a measure of how much the share changes from one random sample to another |
| `math.sqrt(x)` | square root |
| `sum(1 for … if …)` | how many elements meet the condition |
| completeness of the line map | whether the map has all the lines that stand on the ground |
| possible gap in the maps | a building whose line in the image is closer than any line of the three maps |
| check result script | `scripts/06_07_check_result.py` |
| check result table | `output/check_distances.csv`, totals only |

## If something goes wrong

**`TypeError: '<' not supported between instances of 'NoneType' and 'int'`** in the console: the sample layer has buildings without a measurement (outcomes `hidden_trees`, `image_quality`, `no_building`), and `band_for_distance` received `None`. In the console entries of this lesson there are no such buildings; the check result script handles them: band `None`, building not confirmed.

**`ValueError: an outcome outside the list: None`**: some building has no outcome chosen. We go back to the attribute table of the sample layer and choose an outcome from the list in the field `seen_note`.

**`ValueError: some sampled buildings are not in buildings_bands`**: the bands layer was recalculated after the sample, and the building references changed. The sample and the bands layer must come from the same calculation.

**`KeyError: 'min_correct'`**: the checks file has no line `distances,min_correct,…`.

## Your data

**How many buildings have no measurement.** If there are many outcomes `hidden_trees` or `image_quality`, by the rule they count against the tool. We count them separately and write them next to the result: "not confirmed because it cannot be seen" is not at all the same as "not confirmed because it is far".

**What the reference depicts.** If lines on poles were marked too, the main comparison can be the tool's band. This is decided before the data are joined, and written down.

**The result by band matters more than the overall number.** The sample has 20 buildings from each band, while in the municipality the bands are of very different sizes: in the fifth we have 2610 buildings, in the first 53. So "74 out of 100" is not the share of correct bands among all the buildings of the municipality, but a count over a sample with equal shares of the bands, as the rule says. What the sample says about each band is shown by the result by band.

## Three questions to think about

1. Why did the comparison rule have to be written down before we joined what was measured to what was calculated?

:::{dropdown} Answer
Otherwise we could have looked at the result and chosen the comparison with more matches. A rule written down and published in advance shows that the choice was not made by the result.
:::

2. By the rule, the check failed. Does this mean that the tool calculates wrongly?

:::{dropdown} Answer
No. The distance to BTN, calculated again, matched the tool's calculation to the centimetre. It is the data that differ: for 47 buildings out of 100 the line that can be seen on the photo is missing from at least one of the three maps; and for 19 the map has a closer line that the photo did not mark, probably on poles. So the tool must be able to take more complete line data, for example from a network operator.
:::

3. Why do we use the Wilson interval for the share of confirmed buildings, and not "the share plus or minus 1.96 standard errors"?

:::{dropdown} Answer
For shares and small samples the simple formula covers the true share less often than the promised 95%, and at 20 out of 20 it gives an interval of zero width. The Wilson interval behaves more reliably; it is recommended for such cases.
:::

## Three exercises

1. What is the Wilson interval for the first band of the tool, where 11 out of 20 buildings were confirmed? Use the function `wilson` from the lesson.

:::{dropdown} Answer
```python
wilson(11, 20)
```

```
(0.342, 0.742)
```

From 34% to 74%: with 20 buildings the interval is very wide.
:::

2. By how many percentage points did the main comparison fall short of the threshold? After the script has run, the name `confirmed` in the console belongs to its function; the script keeps the number confirmed in the main comparison in `main_ok`.

:::{dropdown} Answer
```python
100 * main_ok / len(measured) - 90
```

```
-20.0
```

By 20 points: 70% against 90%.
:::

3. How many dwellings are in all the buildings of the tool's first band, closer than 10 m to a line, in the whole municipality? Use the bands layer.

:::{dropdown} Answer
```python
sum(b["numberOfDwellings"] for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["band"] == 1)
```

```
151
```

151 dwellings. In this band the photo and the maps agree for only 11 buildings out of 20; only the second band has fewer, 9 out of 20. These are the houses closest to the lines, and for them the completeness of the maps matters most.
:::

## Notes and sources

1. LineReach, check rules `CHECKS.md`: the entries of 22 and 23 December 2026 (the sample, how the check went, the comparison rule and the amendment to it). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
2. LineReach study, registration on OSF (the record is dated 7 December 2026): section 9 (checks), section 10 (Lena is the exploratory municipality). <https://doi.org/10.17605/OSF.IO/2CF6X> ; registration log `docs/OSF-LOG.md` in the LineReach repository: <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
3. P. Olofsson, G. M. Foody, M. Herold, S. V. Stehman, C. E. Woodcock, M. A. Wulder, "Good practices for estimating area and assessing accuracy of land change", Remote Sensing of Environment, 148, 2014, pp. 42–57. <https://doi.org/10.1016/j.rse.2014.02.015>
4. S. V. Stehman, G. M. Foody, "Key issues in rigorous accuracy assessment of land cover products", Remote Sensing of Environment, 231, 2019, 111199. <https://doi.org/10.1016/j.rse.2019.05.018>
5. G. M. Foody, "Ground Truth in Classification Accuracy Assessment: Myth and Reality", Geomatics, 4, 2024, pp. 81–90. <https://doi.org/10.3390/geomatics4010005>
6. E. B. Wilson, "Probable Inference, the Law of Succession, and Statistical Inference", Journal of the American Statistical Association, 22 (158), 1927, pp. 209–212. <https://doi.org/10.1080/01621459.1927.10502953>
7. L. D. Brown, T. T. Cai, A. DasGupta, "Interval Estimation for a Binomial Proportion", Statistical Science, 16 (2), 2001, pp. 101–133. <https://doi.org/10.1214/ss/1009213286>
8. E. C. Willroth, O. E. Atherton, "Best Laid Plans: A Guide to Reporting Preregistration Deviations", Advances in Methods and Practices in Psychological Science, 7 (1), 2024. <https://doi.org/10.1177/25152459231213802>
9. The code answers were obtained by us on 23.12.2026 in QGIS 4.4.0 (macOS) on the sample layer (measurements on the PNOA orthophoto, 22–23.12.2026), the bands layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026) and the IDEAS 1:5000 lines (flight of 2003). The cells about the three possible gaps were added and run on 28.12.2026 in QGIS 4.4.0 on the same layers.
10. LineReach, assumptions `docs/ASSUMPTIONS.md`, A3: agreement of the BTN and OpenStreetMap lines in Lena (83.0% and 86.9% of the BTN length within 5 and 10 m of OpenStreetMap). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
11. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones", section 4.1 "Exactitud posicional": 4.1.1, root mean square error 3 m; 4.1.2, maximum error 5 m; both are measured on clearly identifiable points. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026).
