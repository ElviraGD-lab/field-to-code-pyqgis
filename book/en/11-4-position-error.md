---
title: "How far the number depends on the error of the map"
site:
  hide_footer_links: true
---

## Where we left off

Version 0.4.1 of the tool ran on the second municipality, Cabrales, with no changes. On the two municipalities we took two steps of the LineReach study. The first: the three open line maps do not agree everywhere, and they disagree on the small lines, the ones that go to the houses. The second: because of this, the number of dwellings nearer than 25 m to a line differs between maps 1.8 times in Cabrales and 2.6 times in Lena.

Both steps were about one error of the map: a line may be missing from it. Today is the third step, and it is about another error [1]. Suppose we have chosen a map, and the line is on it. But it is not drawn precisely: according to the description of the BTN map itself, it may lie a few metres from its real place [2]. How far does our answer change because of this?

This lesson ends the checks. At the end we declare version 0.9.

Files of the lesson. There is one new name:

| File | What we call it | What it is |
|---|---|---|
| `scripts/11_04_position_error.py` | **positional error script** | new script: a thousand recalculations with shifted lines; it lies in `scripts` of both projects |

The files we edit today:

| File | What changes in it | Where in the lesson |
|---|---|---|
| the changelog `linereach/CHANGELOG.md` | the rule of the calculation, then its outcome and the heading of the version | building blocks 3 and 7 |
| the plugin description file `linereach/metadata.txt` | the version number | building block 7 |
| `linereach/README.md` | the line about the version | building block 7 |

We do not touch the code of the calculation or the settings files: they are frozen by the Git tag `v0.4.1`.

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The LineReach study has four steps: the agreement of the maps (RQ1), dwellings by map (RQ2), the positional error (RQ3), and the test on the calls to the 112 service across the 78 municipalities of Asturias (H1). The first two are done, and today is the third. Question RQ3 is this: how far does the number of dwellings nearer than 25 m to a line change if the lines are shifted within the stated accuracy of BTN [1]. In the version plan, after it comes version 0.9: all the checks have been run and reported [3].

## Preparation

**QGIS 4.4** is open with the project `linereach_cabrales.qgz`, the LineReach plugin is installed, and the Python console is open.

**VS Code** is open with the tool folder `linereach`; `git status` answers `nothing to commit, working tree clean`.

## What we want to know

How far the number of dwellings nearer than 25 m to a line depends on the line being drawn on the map with an error.

**Why we need to know this.** A number calculated from a line map has two different errors.

```
   completeness                              position
   the line is not on the map                the line is on the map, a few metres aside

   on the ground   ------------------        on the ground   ------------------
   on the map      (nothing)                 on the map       - - - - - - - - - -   3 m away

   measured by comparing the maps            cannot be seen by comparing maps;
   and counting dwellings by map             measured today: shift the lines within
   (RQ1 and RQ2)                             the stated accuracy and count again (RQ3)
```

The diagram reads from left to right. On the left is the completeness error: the line exists on the ground, but it is not on the map. We measured it by comparing the maps with each other and counting the dwellings from each. On the right is the positional error: the line is on the map, but to one side of its real place. It cannot be measured by comparing maps: none of them knows the real place.

We need to know both errors, and above all which of them is larger. What someone who counts from open maps should do depends on it. If the positional error is larger, they need more accurate maps. If the completeness error is larger, they need more complete maps or a second map, and accuracy to the metre will change little. Until the second error is measured, the choice cannot be made.

There is also a second reason. After comparing the maps, a doubt remains: perhaps the number of dwellings differs between maps simply because each draws the same lines slightly in the wrong place? Today's calculation will show how many dwellings an inaccuracy within the stated limits can carry across the threshold, and this number will stand next to the disagreement of the maps.

We give the outcome at once, so that it is clear where we are going: the positional error moves the number of dwellings by a few per cent, while the choice of map changes it by a factor of about two or more. What follows is how this comes about.

**How to approach the calculation.** There are two naive answers, and they are opposite. The first: the error is three metres, the threshold twenty-five, this is a trifle, nothing will change. The second: there are many houses right at the 25 m limit; shift the line by three metres, and half of them will end up on the other side. Both answers are guesses. They can be checked only by counting.

The difficulty is that we do not know the real position of the line. We know only what the error is like: the description of BTN says that the root mean square error of position is 3 m, and the maximum is 5 m [2]. So we can do this: shift the lines many times at random, but in the way this accuracy allows, and recount the dwellings each time. The result is not one number but a thousand, and from them we can see within what limits the answer wanders.

The picture of the lesson:

```
   lines as mapped  ------------------------------>  one count
        |
        |  shift every line by a random vector
        |  (normal on each axis, never longer than 5 m)
        v
   lines, realisation 1     ->  count 1
   lines, realisation 2     ->  count 2
   ...
   lines, realisation 1000  ->  count 1000
                                    |
                                    v
                 median, 2.5th and 97.5th percentiles of the 1000 counts
```

The diagram reads from top to bottom. At the top is the usual calculation: the lines as on the map, one number. Below it is the same thing a thousand times, and each time all the lines are slightly shifted. At the bottom we fold the thousand numbers into three: the middle, and the limits between which 95% of the answers lie.

This approach is called the **Monte Carlo method**: many random trials instead of a formula.

Seven building blocks:

1. **The model of the error.**
2. **Random numbers that can be repeated.**
3. **The rule before the calculation.**
4. **One house at the threshold.**
5. **The script.**
6. **What came out.**
7. **Version 0.9.**

The check of the lesson: the number of buildings that a shift can reach, counted by hand, coincides with the column of the script; the "as mapped" number from the script coincides with the number from the dwellings by map script; a second run of the script gives the same numbers; the saved file with the thousand answers gives the same median.

## Data for this lesson

There are no new data. The script takes three layers from the project: `residential_buildings`, `lines_btn`, `lines_osm`.

## Building block 1. The model of the error

We need to turn two figures from the description of the map, 3 m and 5 m, into a rule by which a line is shifted.

A shift is a vector: how many metres to the east, `dx`, and how many to the north, `dy`. The length of the shift is the square root of `(dx² + dy²)`. The root mean square error of 3 m speaks of the length. If the error is the same on each axis and the axes are independent, then each axis gets the square root of two times less:

```python
round(3 / 2 ** 0.5, 2)
```

```
2.12
```

This number is written in the plan of the study: the shift on each axis is a random quantity with a normal distribution, mean 0, standard deviation 2.12 m [1]. A normal distribution means: small shifts are frequent, large ones rare, to the left and to the right equally.

The second figure, 5 m, is a cap. A normal distribution occasionally gives large values too, while the map promises that the error is never larger than 5 m. So we throw away a vector longer than 5 m and draw again.

And the last decision: a line is shifted as a whole, all its points by one and the same vector. The shape of the line is kept. That is how a map errs: if a line was drawn three metres too far north, then the whole of it, not each tower separately.

**In short:** the shift of a line is a vector; on each axis a normal distribution, 2.12 m; it is never longer than 5 m; the line is shifted as a whole.

## Building block 2. Random numbers that can be repeated

In Python random numbers are given by the module `random`. We need not just a random calculation, but one that anyone can repeat and get the same numbers. For this a random number generator has a **seed**: the number it starts from. A generator given the same seed follows the very same sequence of numbers from run to run [4].

```python
import random
```

```python
generator = random.Random(1)
```

```python
generator.gauss(0, 2.12)
```

```
2.7309516766895814
```

`random.Random(1)` creates a generator of our own with the seed 1. Its method `gauss` receives a mean and a standard deviation and draws one value of a normally distributed quantity with them [4]. We ask again:

```python
generator.gauss(0, 2.12)
```

```
3.0728246904435146
```

The number is different: the generator goes on along its sequence. And now we create a second generator with the same seed:

```python
again = random.Random(1)
```

```python
again.gauss(0, 2.12)
```

```
2.7309516766895814
```

The same number as the first time. The whole sequence is determined by the seed.

We look at how often the 5 m cap comes into play. We draw a hundred thousand vectors and count the share of long ones:

```python
vectors = [(generator.gauss(0, 2.12), generator.gauss(0, 2.12)) for i in range(100000)]
```

```python
long_ones = [v for v in vectors if (v[0] ** 2 + v[1] ** 2) ** 0.5 > 5]
```

```python
round(100 * len(long_ones) / len(vectors), 1)
```

```
6.1
```

About six vectors in a hundred are longer than 5 m. Without the cap, the longest of the hundred thousand would be this:

```python
round(max((v[0] ** 2 + v[1] ** 2) ** 0.5 for v in vectors), 1)
```

```
10.6
```

More than ten metres: twice as far as the map allows. The cap is needed.

**In short:** a generator with a seed gives one and the same sequence; six vectors in a hundred are longer than 5 m, and we draw them again.

## Building block 3. The rule before the calculation

This calculation has many places where one can choose differently: the seed, the number of realisations, which maps to shift, what to count as the outcome. We write all of this down and push it to GitHub before the first run. The reason is the same as for the robustness rule: if one chooses afterwards, one can, without noticing, choose what looks nicer.

The decisions are these.

1. **The seed:** 20261229, today's date. A number with no particular meaning, and that is good: it cannot be suspected of being picked.
2. **Realisations:** 1000, as in the plan [1].
3. **Which maps.** Two sets. BTN alone: the accuracy is recorded precisely for it. And BTN together with OpenStreetMap: that is how the tool calculates. OpenStreetMap has no stated accuracy of its own, so we apply the figures of BTN to it and openly call this an assumption.
4. **What we count.** In each realisation, the dwellings in the buildings nearer than 25 m to the nearest shifted line.
5. **What we report.** The "as mapped" number, and from the thousand answers the median and two percentiles: the 2.5th and the 97.5th. Between them lie 95% of the answers.

**Edit: the changelog.** We open `linereach/CHANGELOG.md`.

*Where.* The section `## Towards 0.9`, after the last entry. The new entry:

```markdown
- Position error of the lines (RQ3 of the study): the seed, 20261229, and the rule of the simulation are fixed before it is made: 1,000 realisations; every line feature shifted as a whole by a random vector, normal with a standard deviation of 2.12 m on each axis and never longer than 5 m (the stated accuracy of BTN); line inputs BTN alone, and BTN and OpenStreetMap together; in each realisation the dwellings nearer than 25 m to a line; reported as the median and the 2.5th and 97.5th percentiles.
```

We save, record and push:

```
git add CHANGELOG.md
git commit -m "Position error of the lines: seed and rule of the simulation fixed before it is made"
git push
```

**In short:** the seed, the number of realisations, the sets of maps and the form of the outcome are written down and pushed before the calculation.

## Building block 4. One house at the threshold

The rule is written down and pushed, and now the data can be opened. Before writing a script for a thousand realisations, we make one shift by hand, for one building. That way we can see exactly what the script repeats.

In the console, with the Cabrales project open. We take the residential buildings layer, and the BTN lines as a list of geometries:

```python
project = QgsProject.instance()
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
btn_lines = [line.geometry() for line in project.mapLayersByName("lines_btn")[0].getFeatures()]
```

For each building we find the distance to the nearest line and put it into a dictionary: the key is the number of the building in the layer, the value is metres.

```python
distance_of = {building.id(): min(line.distance(building.geometry()) for line in btn_lines) for building in buildings.getFeatures()}
```

```python
len(distance_of)
```

```
3025
```

```python
len([d for d in distance_of.values() if d < 25])
```

```
115
```

115 buildings nearer than 25 m to a BTN line as mapped: the same number as in the table of dwellings by map.

Now the main question of this building block: for which buildings can a shift of the line change anything at all? A line is shifted by no more than 5 m. So the distance from a building to it also changes by no more than 5 m. We sort the buildings into three groups:

```python
len([d for d in distance_of.values() if d < 20])
```

```
74
```

```python
len([d for d in distance_of.values() if 20 <= d < 30])
```

```
74
```

```python
len([d for d in distance_of.values() if d >= 30])
```

```
2877
```

74 buildings stand closer than 20 m: however the line is moved, they will stay closer than 25. 2877 buildings stand farther than 30 m: they will never come closer than 25. And only 74 buildings, between 20 and 30 m, can cross the threshold in one direction or the other. They create the whole spread of the answer: 74 buildings of 3025.

We take one building right at the threshold:

```python
at_edge = [number for number, d in distance_of.items() if 23 <= d < 25]
```

```python
len(at_edge)
```

```
23
```

```python
one = buildings.getFeature(at_edge[0]).geometry()
```

```python
round(distance_of[at_edge[0]], 1)
```

```
23.9
```

23.9 m to the line. The building counts as standing near the line, but it has a margin of only a little more than a metre.

To shift the line by a vector and measure the distance to the building is the same as to leave the line in place and shift the building by the opposite vector: the distance between them does not change. A building is a small polygon, and it is simpler to move. We write a function for this. In the console a function is typed whole, as one console entry, and after the last line we press Enter once more:

```python
def distance_after_shift(building, lines, dx, dy):
    moved = QgsGeometry(building)
    moved.translate(-dx, -dy)
    return min(line.distance(moved) for line in lines)
```

`QgsGeometry(building)` makes a copy of the geometry, so that the building itself stays in place. The method `translate` shifts the copy: by `-dx` metres to the east and by `-dy` to the north. We check the function on a zero shift, which should change nothing:

```python
round(distance_after_shift(one, btn_lines, 0, 0), 1)
```

```
23.9
```

Now one random shift. We take a generator with the seed 1:

```python
generator = random.Random(1)
```

```python
dx, dy = generator.gauss(0, 2.12), generator.gauss(0, 2.12)
```

```python
round(dx, 1), round(dy, 1)
```

```
(2.7, 3.1)
```

These are the same two numbers the generator with the seed 1 started with in the previous building block. The line is shifted 2.7 m to the east and 3.1 m to the north. The length of such a shift:

```python
round((dx * dx + dy * dy) ** 0.5, 1)
```

```
4.1
```

Less than 5 m, so the vector will do. The distance from the building to the shifted line:

```python
round(distance_after_shift(one, btn_lines, dx, dy), 1)
```

```
24.3
```

It was 23.9, and now it is 24.3. The building stayed nearer than 25 m. Ten more shifts in a row:

```python
ten = [round(distance_after_shift(one, btn_lines, generator.gauss(0, 2.12), generator.gauss(0, 2.12)), 1) for i in range(10)]
```

```python
ten
```

```
[24.9, 22.0, 23.9, 24.1, 25.9, 24.0, 20.6, 21.5, 24.4, 25.8]
```

```python
len([d for d in ten if d < 25])
```

```
8
```

In eight cases out of ten the building is near the line, and in two it no longer is: 25.9 and 25.8 m. One and the same building, one and the same map, and it gets into the count one time and not the next. We did not apply the 5 m cap in these ten shifts: this is a trial, not the calculation.

The script does the same, only for all the buildings that a shift can reach, for all the lines at once, with the 5 m cap and a thousand times. From here on we call such buildings the buildings in reach.

**In short:** a shift of a line can change the count only through the buildings between 20 and 30 m from it; in Cabrales, with BTN, there are 74 of them out of 3025.

## Building block 5. The script

We create the file `11_04_position_error.py` in the folder `scripts` of the Cabrales project.

The script repeats the trial with one house for all the buildings and all the lines, a thousand times. Done head-on, this would come to millions of heavy operations: a thousand times shifting all the lines and a thousand times finding anew the distance from each of three thousand buildings. Two ideas from the trial make the calculation fast.

The first. Buildings farther than 30 m from any line do not care about a shift; we have just counted this. They can be thrown out once, before all the realisations. And for the rest, it is enough to remember not the whole line, kilometres long, but only its piece near the building.

The second. We shift not the line but a copy of the building, by the opposite vector, as in the function `distance_after_shift`.

**Part one: the settings.**

```python
# How much does the number of dwellings near lines change when the lines are shifted within the accuracy
# of the map? (question RQ3 of the LineReach study)
# 1,000 times every line is moved as a whole by a random vector: normal on each axis, never longer than 5 m.
# Each time the dwellings in the residential buildings nearer than 25 m to the nearest moved line are counted.
# Two line inputs: BTN alone, and BTN and OpenStreetMap together (what the tool uses).
# Printed: the count with the lines as mapped, and the median, the 2.5th and 97.5th percentiles, the smallest
# and the largest of the 1,000 counts. The 1,000 counts are saved to output/position_error. Only totals of the municipality.
# The seed and this rule were fixed before the simulation. The same script runs in the project of any municipality.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open. About a minute.

import random
import statistics
from pathlib import Path

from qgis.core import QgsFeature, QgsGeometry, QgsProject, QgsSpatialIndex

from linereach import linereach_results        # the installed plugin: the same choice of overhead lines as the tool makes

SEED = 20261229
REALISATIONS = 1000
SIGMA_M = 2.12              # standard deviation on each axis: the RMSE of BTN, 3 m, divided by the square root of 2
MAX_SHIFT_M = 5.0           # the maximum error of BTN: a longer vector is drawn again
NEAR_M = 25.0               # the registered threshold
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"BTN": ["lines_btn"], "BTN+OSM": ["lines_btn", "lines_osm"]}
```

The line `from linereach import linereach_results` takes the results module from the installed plugin. We need one function from it, `overhead_lines`: it takes out the conductors inside substations in the same way as the tool itself does.

**Part two: one random shift.**

```python
def shift_vector(generator: random.Random) -> tuple[float, float]:
    """One random shift of a line in metres: normal on each axis, drawn again while it is longer than the maximum."""
    while True:
        dx = generator.gauss(0, SIGMA_M)
        dy = generator.gauss(0, SIGMA_M)
        if (dx * dx + dy * dy) ** 0.5 <= MAX_SHIFT_M:
            return dx, dy
```

There is a new construction here: `while True:`. It is a loop with no stopping condition: it repeats until it is interrupted from inside. It is interrupted by `return`: as soon as the vector is no longer than 5 m, the function gives it back and ends. If the vector is long, `return` does not fire, and the loop draws a new one. This is the "draw again".

**Part three: the buildings that a shift can reach.**

```python
def buildings_in_reach(buildings, lines: list) -> list:
    """The buildings that a shift can bring nearer than NEAR_M to a line.

    For each of them: its dwellings, its geometry, and the pieces of the lines around it with the number of their line.
    A line farther than NEAR_M + MAX_SHIFT_M can never come nearer than NEAR_M, so it is left out.
    """
    reach = NEAR_M + MAX_SHIFT_M
    index = QgsSpatialIndex()
    for number, line in enumerate(lines):
        feature = QgsFeature()
        feature.setId(number)
        feature.setGeometry(line)
        index.addFeature(feature)
    found = []
    for building in buildings.getFeatures():
        geometry = building.geometry()
        around = geometry.buffer(reach + 1, 8)      # 1 m more: the buffer is drawn with straight pieces
        pieces = [(number, lines[number].intersection(around))
                  for number in index.intersects(around.boundingBox()) if lines[number].distance(geometry) < reach]
        if pieces:
            found.append((building[DWELLINGS_FIELD] or 0, geometry, pieces))
    return found
```

The lines come as a list of geometries. We build the spatial index ourselves: each line gets a number, its place in the list. For each building we draw an area of 31 m around it, ask the index which lines may touch it, and keep those that are less than 30 m from the building. From each such line we take only the piece inside the area, `intersection`. The extra metre is needed because QGIS draws a round area with short straight segments, and it comes out slightly smaller than the real one.

The function gives back a list: for each building, its dwellings, its geometry and the pieces of the lines with their numbers.

**Part four: the count for one set of shifts.**

```python
def dwellings_near(found: list, shifts: list) -> int:
    """Dwellings in the buildings nearer than NEAR_M to a line, when line number i is moved by shifts[i]."""
    dwellings = 0
    for building_dwellings, geometry, pieces in found:
        for number, piece in pieces:
            dx, dy = shifts[number]
            moved = QgsGeometry(geometry)
            moved.translate(-dx, -dy)                # moving the line by (dx, dy) is moving the building by (-dx, -dy)
            if moved.distance(piece) < NEAR_M:
                dwellings += building_dwellings
                break
    return dwellings
```

`shifts` is a list of vectors, one for each line. For each building we go through the pieces of the lines near it. We shift a copy of the building by the vector opposite to the shift of that line, and measure the distance to the piece. If it is less than 25 m, the dwellings of the building go into the count, and `break` stops going through the pieces: the building has already been counted, and it must not be counted a second time.

**Part five: data, calculation, outcome.**

```python
# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
result_folder = project_folder / "output" / "position_error"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found_layers = project.mapLayersByName(name)
    if not found_layers:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found_layers[0]
result_folder.mkdir(exist_ok=True)

# Calculate
print(f"seed {SEED}, {REALISATIONS} realisations, shift: normal, {SIGMA_M} m on each axis, at most {MAX_SHIFT_M:g} m")
print(f"{'lines':8} {'features':>8} {'in reach':>8} {'as mapped':>9} {'median':>7} {'2.5 %':>7} {'97.5 %':>7} {'smallest':>8} {'largest':>8}")
for label, line_names in RUNS.items():
    lines = []
    for name in line_names:
        kept, left_out = linereach_results.overhead_lines(layers[name])
        lines += [line.geometry() for line in kept.getFeatures()]
    found = buildings_in_reach(layers["residential_buildings"], lines)
    as_mapped = dwellings_near(found, [(0, 0)] * len(lines))
    generator = random.Random(SEED)
    counts = []
    for realisation in range(REALISATIONS):
        shifts = [shift_vector(generator) for line in lines]
        counts.append(dwellings_near(found, shifts))

    # Check the result
    if len(counts) != REALISATIONS:
        raise ValueError(f"{label}: {len(counts)} counts, expected {REALISATIONS}")
    cuts = statistics.quantiles(counts, n=40, method="inclusive")     # 39 cut points: the first is 2.5 %, the last 97.5 %
    print(f"{label:8} {len(lines):8} {len(found):8} {as_mapped:9} {statistics.median(counts):7g} {cuts[0]:7g} {cuts[-1]:7g} {min(counts):8} {max(counts):8}")

    # Save
    (result_folder / f"counts_{label.replace('+', '_')}.csv").write_text(
        "dwellings_nearer_than_25_m\n" + "\n".join(str(count) for count in counts) + "\n", encoding="utf-8")
print(f"saved: {len(RUNS)} files in output/position_error")
```

The script builds the list of layers that must be in the project from `RUNS` itself: `needed` gets the buildings layer and each line layer name once.

For each set of maps: we gather the lines, find the buildings in reach, calculate the "as mapped" number (all shifts zero), create a generator with the seed, and a thousand times draw the shifts for all the lines and count the dwellings.

The outcome is folded up by `statistics.quantiles`. From a list of numbers we get from it cut points, one fewer than the number of parts `n` [5]. With `n=40` there are 39 points, with a step of 2.5% between them: the first is the 2.5th percentile, the last the 97.5th. How this works can be seen on a small example with `n=4`:

```python
import statistics
```

```python
statistics.quantiles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], n=4, method="inclusive")
```

```
[3.5, 6.0, 8.5]
```

Three points divide eleven numbers into four equal parts; the middle point, 6, is the median.

We save the file and press **Run Script**. The calculation takes about ten seconds. The answer for Cabrales:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            16      148       147     145     137     152      131      157
BTN+OSM        64      282       261     260     245     272      228      278
saved: 2 files in output/position_error
```

The column `in reach` in the row `BTN` is 148 buildings. These are our 74 and 74 from the trial with one house: all those closer than 30 m to a BTN line.

We copy the file into `linereach_lena/scripts`, open the project `linereach_lena.qgz` and run it:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            57      205       272     274     266     292      262      299
BTN+OSM       189      300       397     404     393     423      364      431
saved: 2 files in output/position_error
```

And we go back to the Cabrales project.

**In short:** the script selects the buildings within 30 m of the lines once, then a thousand times shifts the lines and counts the dwellings; this way a thousand recalculations take seconds.

## Building block 6. What came out

The columns: how many lines the set has; how many buildings are in reach; the dwellings nearer than 25 m "as mapped"; the median of the thousand answers; the 2.5th and 97.5th percentiles; the smallest and the largest answer.

**Cabrales, the two maps together.** As mapped, 261 dwellings. The median of the thousand answers, 260. In 95% of cases the answer lies between 245 and 272. The most extreme of the thousand are 228 and 278.

**Lena, the two maps together.** As mapped, 397. The median, 404; 95% of the answers between 393 and 423; the extremes 364 and 431.

**BTN alone.** Cabrales: 147, median 145, from 137 to 152. Lena: 272, median 274, from 266 to 292.

The first naive answer did not hold: the number changes. Nor did the second: it changes not twofold but by percentages. The width of the interval in which 95% of the answers lie is from 15 to 30 dwellings. What share of the number itself this is, for the two maps together in Cabrales and in Lena:

```python
round(100 * (272 - 245) / 261, 1)
```

```
10.3
```

```python
round(100 * (423 - 393) / 397, 1)
```

```
7.6
```

And for BTN alone, in the same order:

```python
round(100 * (152 - 137) / 147, 1)
```

```
10.2
```

```python
round(100 * (292 - 266) / 272, 1)
```

```
9.6
```

From 7.6 to 10.3% of the number.

**Three answers side by side.** Now we have answers to all three questions of the study about the maps, and they can be put in one table:

| Question | Lena | Cabrales |
|---|---|---|
| RQ1. What share of the line length of one map another confirms, tolerance 10 m | from 71.5 to 86.5% | from 78.8 to 98.5% |
| RQ2. Dwellings nearer than 25 m to a line, by different maps | from 204 to 540 | from 147 to 261 |
| RQ3. The same number for BTN and OpenStreetMap together, when the lines are shifted within the accuracy of the map (95% of the answers) | from 393 to 423, as mapped 397 | from 245 to 272, as mapped 261 |

The second and third rows can be compared directly: how many times the largest number is greater than the smallest. For the choice of map, Lena and Cabrales:

```python
round(540 / 204, 1)
```

```
2.6
```

```python
round(261 / 147, 1)
```

```
1.8
```

For the positional error, in the same order:

```python
round(423 / 393, 2)
```

```
1.08
```

```python
round(272 / 245, 2)
```

```
1.11
```

With the choice of map, the number of dwellings near lines changes 1.8–2.6 times. With the positional error on the chosen map, 1.08–1.11 times. Which lines are on the map matters more than how precisely they are drawn on it.

One observation about Lena. The "as mapped" number, 397, lies at the lower edge of the interval 393–423: with almost any shift, more dwellings come out near lines, not fewer. If the map errs the way it says it does, the count from the map in Lena underestimates the answer rather than overestimating it. In Cabrales there is nothing like this: 261 lies in the middle.

**Answer to the third question.** Within the stated accuracy of BTN, the number of dwellings nearer than 25 m to a line changes by a few per cent: 95% of the answers fit into an interval from 7.6 to 10.3% of the number wide.

What this answer does not cover. The accuracy of BTN is recorded for clearly identifiable points, not for lines, and under forest the error is probably larger [2]. To OpenStreetMap we applied someone else's figures. Shifting a whole line is a simplification: the real error may differ from section to section. So "a few per cent" is the answer at the stated accuracy, not an upper bound.

**What follows from this.**

- *For whoever counts from an open map.* At the stated accuracy, the weak point of open line maps is not the metres but completeness: which lines are missing from the map. A second map, and knowing where the maps disagree, give more than a more precise drawing of the lines already mapped. The number itself is reported with the name of the map and with its spread: 261 dwellings, and at the stated accuracy of the map from 245 to 272.
- *For the study.* An inaccuracy of drawing within the stated limits moves the count by a few per cent, while between maps the count differs by a factor of about two or more. So the disagreement of the maps is mainly different lines, not the same lines drawn slightly in the wrong place.
- *For those who go further.* We have not found a work that compared several open maps of distribution lines with each other to an accuracy of metres and showed how the number of dwellings near lines changes with the choice of map and with the positional error; we have not yet searched systematically [1]. The method is open and can be repeated in any place that has OpenStreetMap, a second line map and buildings. Our answer was obtained for two municipalities of one mountain region, and it must not be carried over to other places without the same calculation.

**What remains.** Three steps have said how far the number of dwellings near lines can be trusted as a measurement. The last step of the study, the test H1, will say whether this number means anything in practice: whether there are more calls to the 112 service about trees on wires, fallen wires and outages where the share of dwellings near lines is larger. It needs all 78 municipalities of Asturias.

**In short:** the positional error moves the answer by a few per cent, the choice of map by a factor of about two or more.

## Checking the result a second way

**The buildings in reach.** In the trial with one house we counted by hand: 74 and 74 buildings stand closer than 30 m to a BTN line in Cabrales, 148 together. The script selects such buildings in its own way, through the spatial index and an area around the building, and its column `in reach` has the same 148.

**The "as mapped" number.** The dwellings by map script gave for Cabrales 147 dwellings from BTN and 261 from the two maps, and for Lena 272 and 397. Today's script calculates the same thing quite differently, through pieces of lines, and with zero shifts it gives the same four numbers. So the selection of buildings and pieces lost nothing.

**Repeatability.** We run the script in the Cabrales project once more. The answer is the same down to the last digit:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            16      148       147     145     137     152      131      157
BTN+OSM        64      282       261     260     245     272      228      278
saved: 2 files in output/position_error
```

The seed does its job.

**The saved thousand.** We read the file with the answers and count ourselves:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
sorted(path.name for path in (home / "output" / "position_error").iterdir())
```

```
['counts_BTN.csv', 'counts_BTN_OSM.csv']
```

```python
counts = [int(text) for text in (home / "output" / "position_error" / "counts_BTN_OSM.csv").read_text(encoding="utf-8").split("\n")[1:-1]]
```

```python
len(counts), statistics.median(counts), min(counts), max(counts)
```

```
(1000, 260.0, 228, 278)
```

A thousand answers, median 260, extremes 228 and 278: as in the table. And how many times out of the thousand did exactly the same number come out as on the map?

```python
sum(1 for count in counts if count == 261)
```

```
60
```

Sixty times out of a thousand. The number on the map is one of the possible answers, and far from the only one.

## Building block 7. Version 0.9

All six checks have been run and reported, the three questions of the study about the maps have answers, and the tests run by themselves. In the version plan this is version 0.9 [3].

**Edit: the changelog.** We open `linereach/CHANGELOG.md`. There are two edits.

**The first: the outcome of the calculation.** *Where.* After the entry about the rule of the calculation, which we added in building block 3. The new entry:

```markdown
- Position error of the lines (RQ3), 1,000 realisations with seed 20261229: dwellings nearer than 25 m with the lines as mapped, then the median and the 2.5th and 97.5th percentiles of the 1,000 counts. Lena: BTN alone 272, then 274 and 266 to 292; BTN and OpenStreetMap together 397, then 404 and 393 to 423. Cabrales: BTN alone 147, then 145 and 137 to 152; BTN and OpenStreetMap together 261, then 260 and 245 to 272. The error of position moves the count by a few per cent, far less than the choice of the map does.
```

**The second: the heading of the version.** *Why.* The section was called "towards 0.9"; the way has been travelled.

Before:

```markdown
## Towards 0.9

### <date>
```

After:

```markdown
## 0.9, <date>

The fifth version. It is not a release. The six checks of `CHECKS.md` have been run and reported: totals (the dwellings by sub-area equal the dwellings by building: Lena 8,196, Cabrales 3,260), dwellings against the census (passed), travel time (not failed), robustness (passed), portability (the run on Cabrales with no change to the code: passed), and distances, which did not reach its threshold (70 of 100 buildings confirmed against 90) because the line maps do not hold every line seen on the orthophoto, not because of the calculation. The tests run on GitHub after every push. The code of the calculation and the settings files are those of the tag `v0.4.1`: version 0.9 changes the version number and the documents only.

### <date>
```

In place of `<date>` in the heading goes the day the last check was finished; for us `29 December 2026`. The paragraph honestly names the outcome of each check, including the one that did not reach its threshold.

**Edit: the plugin description file.** We open `linereach/metadata.txt`.

Before:

```ini
version=0.4.1
```

After:

```ini
version=0.9
```

**Edit: README.** We open `linereach/README.md`, the section `## Status`.

Before:

```markdown
Version 0.4 is complete (29 December 2026, `CHANGELOG.md`): all six outputs of the specification for one municipality in one run of the plugin, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

After:

```markdown
Version 0.9 is complete (29 December 2026, `CHANGELOG.md`): every check of `CHECKS.md` run and reported, the run on a second municipality with no change to the code among them, and the tests run on GitHub after every push. The next version is in `docs/ROADMAP.md`. There is no release yet.
```

We save the three files. Tests, record, Git tag, push:

```
python3 -m unittest discover -s tests
git add CHANGELOG.md README.md metadata.txt
git commit -m "Version 0.9: every check run and reported; position error of the lines for Lena and Cabrales"
git tag -a v0.9 -m "Version 0.9: every check run and reported"
git push
git push origin v0.9
```

We check the promise we made when we put on the first Git tag: the code of the calculation and the settings have not changed since.

```
git diff v0.4.1 --stat -- "*.py" config
```

The answer is empty. Between `v0.4.1` and `v0.9` there is not a single difference in the code and settings files; the version number and the documents have changed.

```
git tag -n1
```

```
v0.4.1          Version 0.4.1: development on Lena ends here
v0.9            Version 0.9: every check run and reported
```

We build the plugin archive again with the same command `git archive`, move the old one into `output/archive` with the date in its name, and install the new one through **Install from ZIP**. In the console:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.9'
```

**In short:** the outcome of the calculation and the outcome of every check are in the changelog; version 0.9 has its Git tag; the code of the calculation is the same as under the Git tag `v0.4.1`.

## What we show and what we do not

What goes outside are six numbers for each set of maps: the count as mapped, the median, two percentiles, the smallest and the largest answer. The files with the thousand answers can also be shown: they hold only totals for the municipality. Exactly which houses cross the 25 m limit, the script neither prints nor saves. In the trial with one house we printed only distances: neither the number of the building nor its place.

## Did you know

The method got its name at the end of the 1940s at the Los Alamos laboratory. The article from which its history is usually traced is called simply "The Monte Carlo Method": it was published by Nicholas Metropolis and Stanislaw Ulam in September 1949 in the journal of the American Statistical Association [6]. And the name, as Metropolis himself remembered, came from Ulam's family history: trips to Monte Carlo were the passion of his uncle, who borrowed money from relatives for them [7]. The casino fits here: there, as here, the answer is obtained not by reasoning but by a large number of random trials.

## Programmer's secrets

**The seed is part of the result.** A calculation with random numbers and no recorded seed cannot be checked: another person will get other numbers, and it will be impossible to tell whether that is an error or chance. The seed is written into the code, the report and the log.

**First throw out what cannot have an effect.** A thousand recalculations took seconds because the heavy work was done once: the buildings within 30 m of the lines and the pieces of lines near them were selected. Before speeding up a loop, it is worth asking what can be taken out of it.

**One number is not yet an answer.** A number calculated from a map with an error has a spread. It is honestly reported together with the number: 261, and at the stated accuracy of the map, from 245 to 272.

## New terms

| Term | What it means |
|---|---|
| Monte Carlo method | an answer from a large number of random trials |
| realisation | one recalculation with one set of random shifts |
| seed | the number from which a random number generator starts its sequence |
| normal distribution | small deviations are frequent, large ones rare, equally in both directions |
| standard deviation | a measure of spread; for us 2.12 m on each axis |
| percentile | the value below which a given share of the numbers lies |
| completeness of the map | whether the map has everything that exists on the ground |
| positional accuracy | how close what is drawn on the map is to the real place |

## If something goes wrong

There were no errors today. The messages the script will give if something is missing:

| What we see | Why | What to do |
|---|---|---|
| `ValueError: the project has no layer lines_osm: run the script that makes it first` | the wrong project is open, or a layer has been renamed | open the project of the municipality; the layer names are as in the preparation scripts |
| `ModuleNotFoundError: No module named 'linereach'` | the LineReach plugin is not installed or is switched off | **Plugins → Manage and Install Plugins**: install it from ZIP, put the tick on |

The second message is the usual answer of Python to a missing package; we did not cause it ourselves today.

## Your data

- **What the project needs.** A layer `residential_buildings`: polygons of residential buildings with a numeric dwellings field, whose name stands in `DWELLINGS_FIELD`. Line layers with the names from the dictionary `RUNS`. All the layers in one coordinate system in metres. The LineReach plugin installed: the script takes the selection of overhead lines from it.
- **One map.** Leave one line in `RUNS`, for example `RUNS = {"OSM": ["lines_osm"]}`. The script builds the list of needed layers from `RUNS` itself.
- **Another line map.** Take its stated accuracy. The root mean square error divided by the square root of two goes into `SIGMA_M`, and the maximum error into `MAX_SHIFT_M`.
- **Another threshold.** `NEAR_M`. The script calculates the reach itself, as the threshold plus the largest shift.
- **Your own seed.** Write it down before the run, somewhere the record has a date.
- **The map has no stated accuracy.** That too is a result: it is written down as such, and the calculation is made with someone else's figures as an assumption.

## Three questions to think about

1. Why do we throw away a vector longer than 5 m and draw again, rather than shorten it to 5 m?

:::{dropdown} Answer
If they were shortened, all the long vectors would turn into shifts of exactly 5 m, and there would be implausibly many such shifts, six in a hundred. When we draw again, the long vectors simply do not appear, and the rest keep their shares.
:::

2. The "as mapped" number for Cabrales is 261, and the median of the thousand answers is 260. Does this mean the shifts change almost nothing?

:::{dropdown} Answer
No. The median is close to the number on the map, but the answers themselves lie from 228 to 278, and exactly 261 came out only 60 times out of a thousand. The middle stayed in place, but there is a spread.
:::

3. The number of dwellings counted from a line map has two errors: of completeness and of position. Which of them is larger in our two municipalities, and how can this be seen?

:::{dropdown} Answer
The completeness error. Between different maps the number of dwellings differs 1.8 times in Cabrales and 2.6 times in Lena. With a shift of the lines within the stated accuracy, it changes 1.08–1.11 times.
:::

## Three exercises

1. In Cabrales a shift of the BTN lines can carry only 74 buildings out of 3025 across the 25 m threshold. What share is this, in per cent?

:::{dropdown} Answer
```python
round(100 * 74 / 3025, 1)
```

```
2.4
```
:::

2. The generator `random.Random(7)` was asked for `gauss(0, 2.12)` three times. Then a new generator `random.Random(7)` was created and asked once. Which of the first three numbers will the answer coincide with, and why?

:::{dropdown} Answer
With the first. A generator with the same seed starts the same sequence from the beginning.
:::

3. In the dwellings by map script, the number "nearer than 25 m" was taken from the distance bands rather than written as the number 25. Which line of the list `bands` from the file `config/distance_bands.csv` sets this limit, and why is it more reliable to take it from the file?

:::{dropdown} Answer
The second band, `2,10,25,very close`: its upper limit is 25 m. If the limits in the file are changed, a script that reads the file stays consistent with the tool, while a number written into the code would quietly diverge from it.
:::

## Notes and sources

1. LineReach study, registration on OSF: "Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan", sections 1–4 (the task and what is missing), 5 (question RQ3), 8.5 (the method) and 12 (the seed is published before the calculation). <https://doi.org/10.17605/OSF.IO/2CF6X>
2. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones", section 4.1 "Exactitud posicional": 4.1.1, a root mean square error of 3 m; 4.1.2, a maximum error of 5 m; both quantities are measured on clearly identifiable points. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026).
3. LineReach: the version plan `docs/ROADMAP.md`, the check rules `CHECKS.md`, the assumptions `docs/ASSUMPTIONS.md` (A3). <https://github.com/ElviraGD-lab/linereach>
4. Python, documentation of the module `random`: the class `Random`, the seed, the function `gauss`. <https://docs.python.org/3/library/random.html> (accessed 29.12.2026).
5. Python, documentation of the module `statistics`: the function `quantiles`. <https://docs.python.org/3/library/statistics.html> (accessed 29.12.2026).
6. Metropolis N., Ulam S. The Monte Carlo Method. Journal of the American Statistical Association, 1949, vol. 44, no. 247, pp. 335–341.
7. Metropolis N. The Beginning of the Monte Carlo Method. Los Alamos Science, special issue, 1987, pp. 125–130. <https://mcnp.lanl.gov/pdf_files/Article_1987_LAS_Metropolis_125--130.pdf> (accessed 30.12.2026).
8. The runs and calculations of the lesson: QGIS 4.4.0, Python 3.12.11, 29.12.2026; data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21.
