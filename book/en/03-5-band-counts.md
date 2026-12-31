---
title: "How many buildings in each band"
---

## Where we left off

The `scripts` folder of the workspace `linereach_lena` holds `linereach_core.py` – the LineReach core. It has a list of seven test distances from a building to a line: 4.2; 10.0; 24.9; 25.0; 99.99; 100.0 and 250.0 m. A `for` loop goes through the list. An if statement inside the loop sorts each distance into five bands: 0–10, 10–25, 25–50, 50–100 m and from 100 m onwards. The answers are collected in the list `bands`, and at the end the file prints `[1, 2, 2, 3, 4, 5, 5]` and `3 of 7 buildings are closer than 25 m`.

And in the tool folder, in `linereach/config`, there are two settings files: the bands file `distance_bands.csv`, with the boundaries and labels of the bands, and the speeds file `road_speeds.csv`, with the speeds by road class.

## What we want to know

For a report the list `[1, 2, 2, 3, 4, 5, 5]` is awkward: in the real calculation there will be as many such numbers as buildings. We need a table: band – how many buildings are in it. The same kind of table, in which a person looks up a value by its name, is also needed for the tool's second task, travel time. The speed on a stretch of road depends on the class of the road, and the speeds by class are in the speeds file. From the name of the class we have to find the speed, and from the speed calculate the minutes.

Both tasks use one and the same Python tool: the **dictionary**. The code again belongs to the core; no map is needed. The steps:

1. **Take the data** – the band labels and the speeds by road class from the bands file and the speeds file, and the class and length of one stretch of road.
2. **Calculate** – the number of buildings in each band and the time on the stretch.
3. **Check the result** – the total over the bands against the number of buildings, and the time calculated by hand.

By the end of the lesson the file will print the table `band 1 (under or beside the conductors): 1` … `band 5 (beyond 100 m): 2`, the check `7 buildings in all bands, 0 without a band, 7 distances` and the time `tertiary road, 2.4 km at 80 km/h -> 1.8 min`.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to look |
|---|---|---|---|---|
| Band labels | LineReach bands file `config/distance_bands.csv`, column `label` | our file | not applicable | the tool folder `linereach` |
| Speed by road class, km/h | LineReach speeds file `config/road_speeds.csv`, column `speed_kmh`; the source of each value is in the column `source` | our file | not applicable | the tool folder `linereach` |
| Road classes | OpenStreetMap, key `highway` | as of 06.12.2026 | not applicable | <https://wiki.openstreetmap.org/wiki/Key:highway> |
| A stretch of road for the example: class `tertiary`, 2.4 km | our test value | 06.12.2026 | not applicable | in the text of the lesson |

Nothing needs to be downloaded: both settings files are in our tool folder. We open them in VS Code and copy the values into the code by hand. Code that reads such files by itself will appear when the calculation gets that far.

We recall what the numbers in `road_speeds.csv` are. They are the speed limits of the Spanish road traffic regulations for lorries, by road type. Every line has an article of the law in the column `source`, and where there is no law, the words "none: our choice" [2][9]. A time calculated from the limits is almost always a lower bound of the real time; the two exceptions are written in assumption A7 [6]. The road classes are the values of the `highway` tag in OpenStreetMap: `primary` is a main road, `tertiary` a road between villages, `track` an unpaved road for farm and forest vehicles [5].

## The picture of the lesson: a look-up sheet

We picture a sheet on a dispatcher's desk: on the left the road class, on the right the speed. To find the speed, the dispatcher does not count lines but looks for the right word in the left column:

```
road_speeds_kmh   (key  ->  value)
"primary"         ->  80
"tertiary"        ->  80
"residential"     ->  50
"track"           ->  30
```

That is a dictionary: pairs of **key** → **value**. By the key we find the value. The list from the last lesson answers the question "what stands at number 3?", the dictionary the question "what stands next to the word `tertiary`?".

The second look-up sheet we fill in ourselves. It is a notebook where a tally mark is put against each band for each building:

```
band_counts   (band -> buildings)
1  ->  |          = 1
2  ->  ||         = 2
3  ->  |          = 1
4  ->  |          = 1
5  ->  ||         = 2
```

The whole work of the lesson is two things: **find a value by its key** and **add or change the value at a key**. Below are five building blocks: a dictionary and look-up by key; what to do if the key is not there; how to write into a dictionary and count tally marks; how to go through a dictionary; how to go through the band numbers in order.

We type the examples of the building blocks in the console, **Plugins → Python Console**, one cell at a time and in the order in which they stand. The console carries out each line separately: if a line gives an error, Python shows it and waits for the next one, and everything before it is kept. In a file it is different: the very first error stops the whole file, and the lines below it are not carried out. So we never move lines that deliberately give an error into the file. Only what is put together in "Into the file" goes into the file.

## Building block 1. A dictionary: a value by its key

We open **Plugins → Python Console** and write part of the look-up sheet of speeds:

```python
road_speeds_kmh = {"primary": 80, "secondary": 80, "tertiary": 80, "residential": 50, "track": 30}
```

```python
type(road_speeds_kmh)
```

```
<class 'dict'>
```

```python
len(road_speeds_kmh)
```

```
5
```

A dictionary is written in **curly** brackets. Inside, separated by commas, stand the pairs; the key and the value are separated by a colon: `"tertiary": 80`. The type is called `dict`, from dictionary [3]. `len` answers how many pairs the dictionary has.

A value is found by its key in square brackets, like a list element by its number, only instead of a number the key itself stands there:

```python
road_speeds_kmh["tertiary"]
```

```
80
```

**Keys can be texts or numbers, but the type of the key matters.** In the dictionary of band labels the keys are numbers:

```python
band_labels = {1: "under or beside the conductors", 2: "very close"}
```

```python
band_labels[1]
```

```
'under or beside the conductors'
```

```python
band_labels["1"]
```

```
KeyError: '1'
```

The number `1` and the text `"1"` are different keys, just as they are different values. We will meet this again: when the bands are read from the file, the numbers will arrive as text.

**Each key in a dictionary occurs once.** If one key is written twice, the last value remains, and Python gives no warning:

```python
d = {"a": 1, "a": 2}
```

```python
d
```

```
{'a': 2}
```

## Building block 2. The key is not there: `KeyError`, `get` and `in`

OpenStreetMap has roads that are not in our table of speeds. For example, `path` – a footpath: people walk along it, ride bicycles or horses [5]. We ask for its speed:

```python
road_speeds_kmh["path"]
```

```
KeyError: 'path'
```

When the key is missing, square brackets stop the program. Sometimes that is right, but often it is more convenient to ask gently. This is what the method `get` does [4]:

```python
road_speeds_kmh.get("tertiary")
```

```
80
```

```python
print(road_speeds_kmh.get("path"))
```

```
None
```

**In short:** `get` answers with the value if the key is there, and with `None` if it is not. The program does not fail. As a second argument we can give our own answer for the case of absence, for example 0:

```python
road_speeds_kmh.get("path", 0)
```

```
0
```

Whether a key is there can also be checked with the word `in`:

```python
"path" in road_speeds_kmh
```

```
False
```

For the speed we will take `get` without a second argument. We get `None`, check for `None` and honestly say that there is no speed for this class. Zero in place of a speed would be dangerous: a length cannot be divided by zero, while `None` honestly says "there is no value".

## Building block 3. Writing into a dictionary and counting tally marks

Writing into a dictionary is done the same way, with square brackets, only to the left of `=`:

```python
road_speeds_kmh["track"] = 25
```

```python
road_speeds_kmh["service"] = 20
```

```python
road_speeds_kmh
```

```
{'primary': 80, 'secondary': 80, 'tertiary': 80, 'residential': 50, 'track': 25, 'service': 20}
```

If the key was there, the value has been replaced: `track` now has 25. If the key was not there, a new pair has appeared: `service` has been added at the end. A dictionary, like a list, changes in place.

Now the main thing in the lesson: a counter by band. This is the hardest line, so we go through it in detail. We read it with our eyes rather than run it: it contains the name `band_counts`, and we have no such dictionary yet.

```
band_counts[band] = band_counts.get(band, 0) + 1
```

**In short:** "take how many tally marks already stand against this band (if none, zero), add one and write it back".

Python, as always, first reduces the right side to one value, and then stores the result under what is on the left:
1. `band_counts.get(band, 0)` – how many have already been counted for this band, or 0 if it is not in the dictionary yet;
2. `+ 1` – a tally mark for this building;
3. `band_counts[band] = ...` – write the new number against this band.

Why `get` is needed here shows up if we try without it. Now in the console, one cell at a time: we take an empty dictionary and the first building in band 3.

**Without `get`:**

```python
band_counts = {}
```

```python
band_counts[3] = band_counts[3] + 1
```

```
KeyError: 3
```

This error is deliberate. Python first calculates the right side, `band_counts[3] + 1`. But band 3 is not in the empty dictionary, and the square brackets fail with an error. The console keeps working, and the dictionary is still empty.

**With `get`:**

```python
band_counts[3] = band_counts.get(3, 0) + 1
```

```python
band_counts
```

```
{3: 1}
```

For the missing key, `get(3, 0)` gave 0, plus one tally mark makes 1. We record two more buildings, in bands 1 and 3:

```python
band_counts[1] = band_counts.get(1, 0) + 1
```

```python
band_counts[3] = band_counts.get(3, 0) + 1
```

```python
band_counts
```

```
{3: 2, 1: 1}
```

We follow these three buildings step by step:

| Building in band | `band_counts.get(band, 0)` | `+ 1` | Dictionary after writing |
|---|---|---|---|
| 3 | `0` – band 3 is not there yet | 1 | `{3: 1}` |
| 1 | `0` – band 1 is not there yet | 1 | `{3: 1, 1: 1}` |
| 3 | `1` – one tally mark is already there | 2 | `{3: 2, 1: 1}` |

We note the order: band 3 stands first in the dictionary, because it was met first. A dictionary keeps its pairs in the order in which they were written. For a table in a report this is awkward, and the fifth building block solves it.

## Building block 4. Going through a dictionary: `items` and `values`

A dictionary, like a list, can be gone through with a loop. The method `items` gives the pairs "key, value" [4]:

The next loop, like any loop in the console, is typed with a shift in the second line and finished by pressing **Enter** on an empty line.

```python
for band, count in band_counts.items():
    print(band, count)
```

```
3 2
1 1
```

What is new here is **two names** after `for`. Each pair consists of two values, and Python lays them out into two names: the first value under `band`, the second under `count`. As if each line of a field book had two columns and we read both at once.

If only the values are needed, without the keys, there is the method `values`. The sum of the counter's values is all the tally marks, that is, all the buildings:

```python
sum(band_counts.values())
```

```
3
```

Three buildings, three tally marks. In our file the total over the bands will be a check: it must equal the number of buildings. Every building falls into exactly one band, so if the total differs from the number of buildings, some building has been left without a band or counted twice. Only we will count it more strictly than with `values`: by the band numbers from 1 to 5. The next building block shows why.

## Building block 5. `range`: the band numbers in order

The counter keeps the bands in the order they appeared: `{3: 2, 1: 1}`. And it has no bands where there are zero buildings. But the table in a report should go in order, from 1 to 5, and show the zeros. So we have to go not through the dictionary but through the band numbers. The numbers in order are given by the built-in `range` [7]:

```python
list(range(1, 6))
```

```
[1, 2, 3, 4, 5]
```

`range(1, 6)` is a sequence of whole numbers from 1 to 6, and **6 is not included**. This is again a half-open interval, as with our distances and with list slices: the start belongs, the end does not. So for the numbers from 1 to 5 we write `range(1, 6)`. If the start is not given, counting begins at zero: `range(5)` is 0, 1, 2, 3, 4. `range` itself is not a list but a rule, "from where, up to where". `list(...)` is needed here only to show the numbers.

We go through the numbers and ask the counter for each one with `get`, with zero as the default:

```python
for band_number in range(1, 6):
    print(band_number, band_counts.get(band_number, 0))
```

```
1 1
2 0
3 2
4 0
5 0
```

Step by step:

| `band_number` | is the key in `{3: 2, 1: 1}` | `get(band_number, 0)` |
|---|---|---|
| 1 | yes | 1 |
| 2 | no | 0 |
| 3 | yes | 2 |
| 4 | no | 0 |
| 5 | no | 0 |

The table goes in order, and the empty bands show as zeros. Without `get(..., 0)`, with square brackets, number 2 would give the error `KeyError: 2`.

The same pass over the numbers also gives the total over the bands, and here it is more exact than `values`. To see the difference, we add a building with no band to the counter. Such a building, for example one with a negative distance, has `None` in the list `bands`, and the counter honestly opens a separate line for it: `None` can be a dictionary key too.

```python
band_counts[None] = band_counts.get(None, 0) + 1
```

```python
band_counts
```

```
{3: 2, 1: 1, None: 1}
```

```python
sum(band_counts.values())
```

```
4
```

Four tally marks for four buildings: `values` adds up every line of the counter, and the total agrees with the number of buildings although one of them has no band. Such a check would have noticed nothing. Now we add up only what stands against the numbers from 1 to 5. It is a list comprehension with `sum`, the same technique with which we counted the buildings closer than 25 metres:

```python
sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
```

```
3
```

```python
band_counts.get(None, 0)
```

```
1
```

Three buildings in the bands and one with no band. Three is not four, and the difference shows at once. This is how we will write the check into the file: the total by band number and, separately, the number of buildings with no band.

## Into the file

**Take the data.** We add two look-up sheets and one stretch of road. The band labels we copy from the column `label` of the bands file [1], and the speeds – all 16 lines of `road_speeds.csv` [2]. A long dictionary is convenient to write as a column: one pair per line, shifted, with the closing bracket on a line of its own. Python allows this: inside brackets a line break does no harm.

```python
band_labels = {
    1: "under or beside the conductors",
    2: "very close",
    3: "close",
    4: "near",
    5: "beyond 100 m",
}

road_speeds_kmh = {
    "motorway": 90,
    "motorway_link": 90,
    "trunk": 90,
    "trunk_link": 90,
    "primary": 80,
    "primary_link": 80,
    "secondary": 80,
    "secondary_link": 80,
    "tertiary": 80,
    "tertiary_link": 80,
    "unclassified": 80,
    "road": 80,
    "residential": 50,
    "track": 30,
    "living_street": 20,
    "service": 20,
}
```

We note the comma after the last pair, before the closing bracket. It is not required: `{1: "a", 2: "b",}` and `{1: "a", 2: "b"}` are one and the same dictionary. We check it in the console:

```python
{1: "a", 2: "b",} == {1: "a", 2: "b"}
```

```
True
```

The comma is put out of habit when each pair stands on its own line. This is what the Python style guide, PEP 8, recommends: if the elements are written as a column and the closing bracket stands on a separate line, a comma goes after every element, the last one too [8]. Why shows up when a new line is added to the dictionary. If the last pair had no comma, it is easy to forget:

```
band_labels = {
    4: "near",
    5: "beyond 100 m"
    6: "far"
}
```

```
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

With a comma at the end, every line already has its own comma, and a new line is simply added in the same way, without touching its neighbours. But if the whole dictionary is written on one line, as in the building blocks above, the comma at the end is not needed.

After the list of distances comes the stretch of road for the example:

```python
road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment
```

At the end of the header of the file we add three lines: where the speeds come from and in which assumption they are described:

```python
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

**Calculate.** First the counter by band. It comes after the loop in which the list `bands` was filled:

```python
band_counts = {}                  # band -> number of buildings
for band in bands:
    band_counts[band] = band_counts.get(band, 0) + 1
```

Here the counter line stands after `band_counts = {}` and inside the loop over `bands`, so by this line both names already exist. We take all seven buildings through this loop. The list `bands` is `[1, 2, 2, 3, 4, 5, 5]`:

| Pass | `band` | `get(band, 0)` | Dictionary after writing |
|---|---|---|---|
| 1 | 1 | 0 | `{1: 1}` |
| 2 | 2 | 0 | `{1: 1, 2: 1}` |
| 3 | 2 | 1 | `{1: 1, 2: 2}` |
| 4 | 3 | 0 | `{1: 1, 2: 2, 3: 1}` |
| 5 | 4 | 0 | `{1: 1, 2: 2, 3: 1, 4: 1}` |
| 6 | 5 | 0 | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 1}` |
| 7 | 5 | 1 | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}` |

The name `band` here is the same as in the first loop. That does no harm: the new loop puts values under `band` afresh, now from the list `bands`.

Then the time on the stretch:

```python
speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = None                              # None: no travel time yet
if speed_kmh is not None:
    segment_min = segment_km / speed_kmh * 60   # hours -> minutes
```

The formula for the time, as it stands in the code:

```
segment_min = segment_km / speed_kmh * 60
```

- `segment_km` – the length of the stretch, km;
- `speed_kmh` – the speed, km/h; length divided by speed gives hours;
- `* 60` – hours are converted to minutes;
- `segment_min` – the time on the stretch, min.

The order of the lines is the same as in the if statement for the bands. First we honestly write down "no time yet", `segment_min = None`. We calculate the time only if the speed was found. We take two stretches through these lines: our `tertiary` and, for comparison, `path`, which is not in the table.

| Line | `tertiary`, 2.4 km | `path`, 0.8 km |
|---|---|---|
| `speed_kmh = road_speeds_kmh.get(road_class)` | `80` | `None` – the key is not there |
| `segment_min = None` | `None` | `None` |
| `if speed_kmh is not None:` | yes | no, the line below is skipped |
| `segment_min = segment_km / speed_kmh * 60` | `1.7999999999999998` | — |

Without the check for `None`, `path` would give the division `0.8 / None` and an error. With the check the time stays `None`, and we say so in the output. The long tail `1.7999999999999998` is the same binary error of fractional numbers that is already familiar from the margin calculation. When printing, we round to tenths.

**Check the result.** We print the counter as it is, then the table by band number with labels, the total check with the number of buildings with no band, and the time:

```python
print(band_counts)
for band_number in range(1, 6):
    print(f"band {band_number} ({band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

The table line has two dictionary look-ups at once. `band_labels[band_number]` takes the label: square brackets here, because every one of the five bands has a label, and its absence would be an error in the data. `band_counts.get(band_number, 0)` takes the number of buildings: `get` with zero here, because a band may turn out to have no buildings at all. The two lines under the table prepare the check. `in_bands_count` adds up the numbers of buildings by band number from 1 to 5, as we have just done in the console. `no_band_count` is the number of buildings with no band: `band_counts.get(None, 0)` asks the counter for the key `None` and answers zero if there is no such key. The last line prints both numbers next to the number of distances.

The whole file:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

band_labels = {
    1: "under or beside the conductors",
    2: "very close",
    3: "close",
    4: "near",
    5: "beyond 100 m",
}

road_speeds_kmh = {
    "motorway": 90,
    "motorway_link": 90,
    "trunk": 90,
    "trunk_link": 90,
    "primary": 80,
    "primary_link": 80,
    "secondary": 80,
    "secondary_link": 80,
    "tertiary": 80,
    "tertiary_link": 80,
    "unclassified": 80,
    "road": 80,
    "residential": 50,
    "track": 30,
    "living_street": 20,
    "service": 20,
}

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment

# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV

bands = []                        # one band per building, in the same order
near_count = 0                    # buildings in bands 1 and 2
for distance_m in distances_m:
    band = None                   # None: no band found yet
    if distance_m < 0:
        print(f"distance {distance_m} m is negative: check the measurement")
    elif band1_from_m <= distance_m < band1_to_m:
        band = 1
    elif band2_from_m <= distance_m < band2_to_m:
        band = 2
    elif band3_from_m <= distance_m < band3_to_m:
        band = 3
    elif band4_from_m <= distance_m < band4_to_m:
        band = 4
    elif band5_from_m <= distance_m:      # the last band has no upper boundary
        band = 5
    else:
        print(f"distance {distance_m} m fits no band: check the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)
    if band is not None and band <= 2:
        near_count = near_count + 1

near_count_short = sum([band is not None and band <= 2 for band in bands])

band_counts = {}                  # band -> number of buildings
for band in bands:
    band_counts[band] = band_counts.get(band, 0) + 1

speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = None                              # None: no travel time yet
if speed_kmh is not None:
    segment_min = segment_km / speed_kmh * 60   # hours -> minutes

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))

print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")
print(f"the same count in one line: {near_count_short}")

print(band_counts)
for band_number in range(1, 6):
    print(f"band {band_number} ({band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

We save it (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux; for those two systems this is from the documentation: we have not tested it) and run it with the **Run Script** button:

```
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
distance 10.0 m -> band 2
distance 24.9 m -> band 2
distance 25.0 m -> band 3
distance 99.99 m -> band 4
distance 100.0 m -> band 5
distance 250.0 m -> band 5
5.0
5.0
6.1
1.0999999999999996
1.1
['30000', '12000']
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 5, 5]
3 of 7 buildings are closer than 25 m
the same count in one line: 3
{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 0 without a band, 7 distances
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

## Checking the result a second way

**The table against the list, by eye.** The list `[1, 2, 2, 3, 4, 5, 5]` has one 1, two 2s, one 3, one 4 and two 5s. The table has 1, 2, 1, 1, 2. They agree.

**The total over the bands against the number of buildings.** 1 + 2 + 1 + 1 + 2 = 7, there are 7 buildings, and none is left with no band. So every building fell into exactly one band: none was lost, none was counted twice. This is the very rule for which the bands are half-open, and now it is checked with one line.

**A building with no band.** We check the check itself too. We add the distance `-3.0` at the start of the list `distances_m`, save and run. Among other lines, the output has these:

```
{None: 1, 1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 1 without a band, 8 distances
```

The counter has a line with the key `None`, the bands hold seven buildings of eight, and one is named outright: no band. We put the list back as it was.

**The time by hand.** 80 km/h is 80 km in 60 minutes. So one kilometre takes 60 / 80 = 0.75 minutes, and 2.4 km takes 2.4 × 0.75 = 1.8 minutes. The code gave 1.8.

**A class that is not there.** We change the file to `road_class = "path"` and run it. The last line will be `road class path has no speed in the settings`: there is no error, and the absence of a speed is visible. We put back `"tertiary"`.

## Did you know

That a dictionary remembers the order in which pairs were written into it was not a rule of the language for a long time. In old versions of Python the order of the pairs in a dictionary could be anything. Insertion order became an official part of the language in version 3.7, in 2018 [10]. That is why our counter prints as `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}`: the bands came up in our list in order. But it is still not worth relying on this for a report: in real data buildings come in any order. So we print the table by `range(1, 6)`.

## Programmer's secrets

**Square brackets or `get` is a decision, not a matter of taste.** If the key must be there (a label for each of the five bands), we use square brackets. A missing key is an error in the data, and the program should stop and say so. If the key may be absent (a road class not in the table, an empty band), we use `get` and decide what to do.

**A counter is always one line.** `counts[key] = counts.get(key, 0) + 1` is a standard technique. It is recognised at first glance in any Python code.

**Units in the name.** `road_speeds_kmh`, `segment_km`, `segment_min`. When the unit is written in the name, an error of the kind "metres divided by km/h" can be seen without running the code.

**We keep the key type the same.** If the keys are numbers, we ask with numbers. Especially when reading from a file: everything that comes from a CSV comes as text, and `"1"` will not find the key `1`.

**A comma after the last element in a column.** If the elements each stand on their own line, a comma after the last one saves us from two errors: the loud `Perhaps you forgot a comma?` and the silent joining of texts.

## New terms

| Term | What it is in plain words |
|---|---|
| dictionary, `dict` | a look-up sheet of "key → value" pairs in curly brackets |
| key | what is looked up by; each key occurs once in a dictionary |
| value | what stands against a key |
| `KeyError` | an error: there is no such key in the dictionary |
| `get` | a dictionary method: the value by its key, or `None` (or our own answer as the second argument) if the key is not there |
| `in` (for a dictionary) | the question "is there such a key?" |
| counter | a dictionary in which a number accumulates against each key: `counts[key] = counts.get(key, 0) + 1` |
| `items` | a dictionary method: the "key, value" pairs for a loop |
| `values` | a dictionary method: the values only |
| unpacking | two names after `for`: `for band, count in ...` – each pair is laid out into two names |
| `range` | a sequence of whole numbers `range(start, stop)`; `stop` is not included |
| trailing comma | a comma after the last element; not required, put when the elements are written as a column |

## If something goes wrong

All the messages are real, from Python 3.12 inside QGIS 4.4.

**The key is not in the dictionary:**

```
KeyError: 'path'
```

If the key may be absent, we use `get`.

**A counter without `get`.** The line `band_counts[3] = band_counts[3] + 1` on an empty dictionary:

```
KeyError: 3
```

The right side is calculated first, and band 3 is not there yet.

**The counter line before the dictionary.** If the line `band_counts[band] = band_counts.get(band, 0) + 1` is put in the file before `band_counts = {}`, the file stops at it:

```
NameError: name 'band_counts' is not defined
```

Python carries out the lines from top to bottom, and a name has to appear before it is asked for.

**Text instead of a number.** The keys are numbers, but we asked with text:

```
KeyError: '1'
```

The quotation marks in the message give away that the text `'1'` was looked for.

**Different letters.** Dictionary keys tell capital and small letters apart:

```
KeyError: 'Tertiary'
```

Road classes in OpenStreetMap are written in small letters.

**A list as a key:**

```
TypeError: unhashable type: 'list'
```

Only something that does not change can be a key: a number, a text. A list changes in place, so it cannot be a key.

**A repeated key** is a silent error. In the line `{"a": 1, "a": 2}` only `'a': 2` remains, with no warning. If the speed for a class is written twice, the last one applies. When copying a table by hand, we check that the `len` of the dictionary equals the number of lines in the file: 16 for us.

**A forgotten comma in a list of texts** is also a silent error. Python joins two texts that stand next to each other with no comma:

```
x = [
    "primary",
    "tertiary"
    "track",
]
```

There will be no error, but the list will hold:

```
['primary', 'tertiarytrack']
```

Two road classes have merged into one that does not exist. So in a column we put a comma after every element.

## Your data

Open <https://www.openstreetmap.org> in the browser, find a road along which help drives to a building in your municipality, and click it (the data layer is switched on with the layers icon on the right, **Map Data**). The **Tags** table will have the tag `highway`; that is the class of the road. Estimate the length of the stretch against the scale bar in the bottom left corner of the map: for this exercise an accuracy of a hundred metres or so is enough. Put the class and length into `road_class` and `segment_km` and run the file. If the class is not in the table of speeds, the file says so, and that is an answer too: think about whether a vehicle can get through there.

## Three questions to think about

1. How is looking up in a dictionary different from looking up in a list?

:::{dropdown} Answer
In a list an element is looked up by number, by its place in the row: `distances_m[3]`. In a dictionary a value is looked up by key, by name: `road_speeds_kmh["tertiary"]`. A number says "where it stands", a key "what it is called". For the table "road class → speed" a key is exactly what is needed: the line number means nothing, while the class does.
:::

2. Why does the counter have `band_counts.get(band, 0)` and not `band_counts[band]`?

:::{dropdown} Answer
For the first building in each band, that band is not in the dictionary yet. `band_counts[band]` would fail with a `KeyError`, while `get(band, 0)` answers "zero so far". Zero plus one tally mark is one, and the band appears in the dictionary.
:::

3. Why is the table printed by `range(1, 6)` and not with a loop over `band_counts.items()`?

:::{dropdown} Answer
The dictionary keeps the bands in the order they appeared, and in real data the buildings come in any order. Besides, a band with zero buildings is not in the counter at all. `range(1, 6)` goes through the numbers 1, 2, 3, 4, 5 in order, and `get(band_number, 0)` shows zero for an empty band. The 6 in `range(1, 6)` is not included: it is the end of a half-open interval.
:::

## Three exercises

1. A stretch of unpaved `track` 0.8 km long. How many minutes does it take at the speed from the table? Compare it with the 2.4 km `tertiary` stretch.

:::{dropdown} Answer
```python
road_speeds_kmh = {"tertiary": 80, "track": 30}
```

```python
speed_kmh = road_speeds_kmh.get("track")
```

```python
0.8 / speed_kmh * 60
```

```
1.6
```

1.6 minutes, almost as much as 2.4 km on a `tertiary` road (1.8 minutes). By the speed limits, a kilometre of unpaved road costs almost three kilometres of a conventional road: 80 / 30 ≈ 2.7. So for the travel time what matters is not only the length of the route but also the class of each stretch.
:::

2. With one list comprehension, get the distances of the buildings in the fifth band, from 100 metres onwards.

:::{dropdown} Answer
```python
[d for d in [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0] if d >= 100.0]
```

```
[100.0, 250.0]
```

Exactly 100 metres is included: the lower boundary belongs to the band, so it is `>=`, not `>`. Two buildings – as many as the table shows for band 5.
:::

3. A line's tag is `voltage = 45000`. Get the voltage in kilovolts.

:::{dropdown} Answer
```python
voltage_tag = "45000"
```

```python
int(voltage_tag.split(";")[0]) / 1000
```

```
45.0
```

There is no semicolon, so `split` returns a list of one piece, `[0]` takes it, `int` turns the text into a number, and dividing by 1000 converts volts to kilovolts.
:::

## Notes and sources

1. LineReach, bands file `config/distance_bands.csv`; to compare: <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
2. LineReach, speeds file `config/road_speeds.csv`: speed limits for lorries, the source of each value in the column `source`; to compare: <https://github.com/ElviraGD-lab/linereach/blob/main/config/road_speeds.csv> In the repository the file is newer: it already has 17 lines; we will add the class `pedestrian` later, when we come to pedestrian streets.
3. Python Software Foundation, "The Python Tutorial", 5.5 Dictionaries. <https://docs.python.org/3/tutorial/datastructures.html#dictionaries>
4. Python Software Foundation, "Built-in Types", Mapping Types — dict (`get`, `items`, `values`). <https://docs.python.org/3/library/stdtypes.html> ; "The Python Tutorial", 5.6 Looping Techniques. <https://docs.python.org/3/tutorial/datastructures.html#looping-techniques>
5. OpenStreetMap Wiki, Key:highway (the values `primary`, `tertiary`, `track`, `path`), accessed 06.12.2026. <https://wiki.openstreetmap.org/wiki/Key:highway>
6. LineReach, the tool's assumptions `docs/ASSUMPTIONS.md`, A7 "Road speeds are a setting". <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
7. Python Software Foundation, "The Python Tutorial", 4.3 The range() Function. <https://docs.python.org/3/tutorial/controlflow.html#the-range-function>
8. G. van Rossum, B. Warsaw, A. Coghlan, "PEP 8 — Style Guide for Python Code", section "When to Use Trailing Commas". <https://peps.python.org/pep-0008/#when-to-use-trailing-commas>
9. Real Decreto 1428/2003, Reglamento General de Circulación, consolidated text, articles 48 and 50. BOE-A-2003-23514. <https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514>
10. Python Software Foundation, "What's New In Python 3.7": insertion order in a dictionary declared part of the language. <https://docs.python.org/3/whatsnew/3.7.html>
