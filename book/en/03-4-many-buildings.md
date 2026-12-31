---
title: "Not one building but a hundred"
---

## Where we left off

The `scripts` folder of the workspace `linereach_lena` holds `linereach_core.py` – the LineReach core, the rules that need no map. It can do three things:
- under the ITC-LAT 07 regulation it calculates the margin from the outermost conductor (`5.0`, `5.0`, `6.1` for 20, 220 and 400 kV lines);
- it turns the `voltage` tag from OpenStreetMap, the text `"30000;12000"`, into 30.0 kV;
- it sorts a building into a distance band.

There are five bands: 0–10, 10–25, 25–50, 50–100 metres and from 100 metres onwards [1]. The lower boundary belongs to the band, the upper one does not [2]. For this the file has the if statement `if` / `elif` / `else`, and for `distance_m = 25.0` it prints `distance 25.0 m -> band 3`.

But the file has only one distance. To check eight distances, seven ordinary ones and one negative, −3.0, we had to change the number and run the file again eight times.

## What we want to know

In the real calculation there will be not seven buildings, like the test distances in today's list, but as many as there are residential buildings in the municipality, and the tool has to sort each of them into a band. So we need to be able to do two things. The first is to keep all the distances together, under one name. The second is to tell Python once: "do with each of them what you do with one". And at the end we sum up: how many buildings turned out to be closer than 25 metres, that is, in the first and second bands.

The new code again belongs to the core: a list of numbers in, a list of bands and one number, the total, out. No map is needed. The steps:

1. **Take the data** – a list of distances.
2. **Check the input** – how many distances there are and within what limits.
3. **Calculate** – we sort each distance into a band and count the buildings that are close.
4. **Check the result** – we count the same number a second way and compare the list with the answer found by hand.

By the end of the lesson the file will print the band of each building, the list `[1, 2, 2, 3, 4, 5, 5]` and the line `3 of 7 buildings are closer than 25 m`.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to look |
|---|---|---|---|---|
| Seven distances from a building to a line: 4.2; 10.0; 24.9; 25.0; 99.99; 100.0; 250.0 m | our test values: chosen at the band boundaries, where errors are most likely | 05.12.2026 | not applicable | in the text of the lesson |
| Band boundaries | LineReach bands file `config/distance_bands.csv` | our file | not applicable | the tool folder `linereach` |

To be honest: these are not measured buildings but test numbers. The real distances will come from the geometry of buildings and lines when we open the map. The code we write today will not change then. Only where the list comes from will change.

## The picture of the lesson: a column in the field book

We think of a field book. In a column, from top to bottom, the measurements are written, one per line. Processing the field book is a pass down the column: we take a line, do the same thing with it, and move to the next. At the bottom of the page we keep a total, and after each line it grows. The whole work of the lesson is to carry this routine over into Python:

```
distances_m  (one column, one name)       for each row...          ...the same steps        running total
[0]   4.2    ───────────────────────────► distance_m = 4.2   ──►  band 1  ──► near? yes   near_count = 1
[1]  10.0    ───────────────────────────► distance_m = 10.0  ──►  band 2  ──► near? yes   near_count = 2
[2]  24.9    ───────────────────────────► distance_m = 24.9  ──►  band 2  ──► near? yes   near_count = 3
[3]  25.0    ───────────────────────────► distance_m = 25.0  ──►  band 3  ──► near? no    near_count = 3
 ...                                       ...                                            ...
```

The column is a **list**: all the values under one name, in order. The pass down the column is a **`for` loop**: Python puts each value in turn under the same name and carries out the same lines. The total at the bottom of the page is an **accumulator**: a name that is set up before the loop and changed inside it on every pass.

There are five new building blocks: a list and its parts; the `for` loop; the accumulator and the collector; a loop with an if statement inside it; short forms that do the same in one line.

## Building block 1. A list: a column under one name

We have already met a list: the method `split` returned one when it cut the text of the tag into pieces. Our own list is written the same way Python shows it: values separated by commas in square brackets [3]. We open **Plugins → Python Console**:

```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
```

```python
type(distances_m)
```

```
<class 'list'>
```

```python
len(distances_m)
```

```
7
```

The built-in function `len` (from length) answers how many elements the list has. We write the name of the list in the plural, `distances_m`, because it holds many distances. One distance will be called `distance_m`. This convention will be useful in a minute.

An element is taken by its number in square brackets. The number is counted from zero: "how many steps from the start". The last of the seven elements has the number 6:

```python
distances_m[0]
```

```
4.2
```

```python
distances_m[6]
```

```
250.0
```

```python
distances_m[7]
```

```
IndexError: list index out of range
```

There is also counting from the end, with negative numbers: `-1` is the last element, `-2` the one before it. This is handy when the length of the list is not known in advance:

```python
distances_m[-1]
```

```
250.0
```

What is new here is the **slice**: not one element but a piece of the list. In the brackets stand two numbers separated by a colon, "from which" and "up to which":

```python
distances_m[0:3]
```

```
[4.2, 10.0, 24.9]
```

We got three elements, numbered 0, 1 and 2. The element numbered 3 was not included. This is the same rule as for our bands: **the start belongs, the end does not.** Python uses the half-open interval everywhere, and here for the same reason. The length of a slice equals the difference of the numbers, 3 − 0 = 3, and two neighbouring slices `[0:3]` and `[3:7]` join with no overlap and no gap. If the first number is left out, the slice starts at the beginning; if the second, it runs to the end:

```python
distances_m[:3]
```

```
[4.2, 10.0, 24.9]
```

```python
distances_m[3:]
```

```
[25.0, 99.99, 100.0, 250.0]
```

A slice, like `split`, does not change the original list; it returns a new one.

## Building block 2. The `for` loop: a pass down the column

Now the main thing. We want to do the same thing with each distance. A loop is written like this [4]:

```python
for distance_m in distances_m:
    print(distance_m)
```

In the console the loop is typed in two lines. After the first one, with the colon, the console shows `...` and waits for more. We type the second line shifted by four spaces, and then press **Enter** once more, on an empty line: that is how the console knows the loop is finished, and it runs it:

```
4.2
10.0
24.9
25.0
99.99
100.0
250.0
```

It reads like English: "for each `distance_m` in `distances_m`". Word by word:

- **`for`** opens the loop.
- **`distance_m`** is the name under which Python will put the next value. It is an ordinary name that we invent ourselves. Such a name is called the loop variable. The singular says that it holds one distance at a time.
- **`in distances_m`** is what we go through: our list.
- **a colon and a shifted block** say what to do with each value. The shift and the colon work just as in an if statement: a block is the lines shifted by four spaces under the line with the colon.

Here is what Python does, step by step:

| Pass | What Python does | What is under the name `distance_m` | What is printed |
|---|---|---|---|
| 1 | takes element `[0]` | `4.2` | `4.2` |
| 2 | takes element `[1]` | `10.0` | `10.0` |
| 3 | takes element `[2]` | `24.9` | `24.9` |
| … | … | … | … |
| 7 | takes element `[6]` | `250.0` | `250.0` |
| — | there are no more elements, the loop is over | `250.0` remains | on to the lines after the loop |

On each pass Python stores the next value under `distance_m` anew and carries out the whole block. The block is written once but is carried out seven times, once per element. After the loop, `distance_m` keeps the last value. This matters: it is the source of a silent error, worked through in "If something goes wrong".

Nowhere did we write how many times the loop will run: as many times as there are elements in the list. Whether the list has seven distances or seven thousand, the code is the same.

## Building block 3. The accumulator and the collector: the total at the bottom of the page

A loop by itself remembers nothing: each pass overwrites `distance_m` with the next value. For something to remain from the passes, we need a name that lives **outside** the loop. We need two such names.

**The accumulator is a counter.** We set it up before the loop with the value 0, and inside the loop, when a building is close, we add one:

```python
near_count = 0
```

```python
near_count = near_count + 1
```

```python
near_count
```

```
1
```

The line `near_count = near_count + 1` would be nonsense in mathematics, but in Python it is natural. We recall the rule: Python first reduces the right side to one value (it takes what is stored under `near_count` and adds 1), and then stores the result under the name on the left. The old value is replaced by the new one, one larger. This line has a short form that turns up in any code:

```python
near_count += 1
```

```python
near_count
```

```
2
```

`+=` means "add to what is stored under the name". It does the same thing; in the file we keep the full form, which is clearer.

**The collector is a list that grows.** We need the band of each building, in the same order as the distances. Before the loop we set up an empty list, and inside it we add the next answer to its end. This is done by the method `append` ("add to the end"):

```python
bands = []
```

```python
bands.append(1)
```

```python
bands.append(2)
```

```python
bands
```

```
[1, 2]
```

`[]` is an empty list, with zero elements. Each `append` adds one element at the end.

And here there is an important difference from everything before. The method `split` did not change the text; it returned a new value. A slice did not change the list. But **`append` changes the list itself**, in place, and returns nothing. More precisely, it returns `None`:

```python
result = bands.append(3)
```

```python
print(result)
```

```
None
```

```python
bands
```

```
[1, 2, 3]
```

The three was added to the list `bands`, and `result` got "nothing". So `append` is written on its own line, not after the sign `=`. A list can be changed in place, a text cannot, and this is a difference between the types, not an accident [3].

## Building block 4. An if statement inside a loop

Now we put it all together. We already have the if statement that sorts one distance into a band. For it to work for each distance, we put it **inside** the loop: we shift it four spaces to the right, into the `for` block. Inside the if statement are its own blocks, shifted four more. This gives two levels. In the console we type this block as a whole, as one loop, and after the last line press **Enter** once more, on an empty line:

```python
for d in [4.2, 25.0]:
    if d < 10.0:
        b = 1
    else:
        b = 3
    print(d, b)
```

```
4.2 1
25.0 3
```

The shift reads as nesting. Lines shifted by four spaces belong to the loop and are carried out on every pass. Lines shifted by eight belong to the if statement inside the loop and are carried out only if the answer to its question is "yes". The line `print(d, b)` is shifted by four again: it is already outside the if statement but still inside the loop. So it is carried out on every pass, whichever path the if statement chose. The shift is the only thing that tells Python where a block ends. So here every space matters.

## Building block 5. Short forms: the same thing in one line

Many operations with lists are so common that Python has ready-made functions and a short notation for them. First the built-in functions, which are simple:

```python
min(distances_m)
```

```
4.2
```

```python
max(distances_m)
```

```
250.0
```

```python
sorted([25.0, 4.2, 250.0, 10.0])
```

```
[4.2, 10.0, 25.0, 250.0]
```

```python
sorted([25.0, 4.2, 250.0, 10.0], reverse=True)
```

```
[250.0, 25.0, 10.0, 4.2]
```

`min` is the nearest distance, `max` the furthest. `sorted` returns a new list in ascending order and does not touch the original [5]. The notation `reverse=True` inside the brackets is a keyword argument. It tells the function "the other way round, in descending order". Keyword arguments are written when a function has optional settings.

Now the short notation of a loop, the **list comprehension** [3]. It is a loop written in one line in square brackets; it collects a new list:

```python
[d for d in distances_m if d < 50.0]
```

```
[4.2, 10.0, 24.9, 25.0]
```

It reads starting from the middle: "for each `d` in `distances_m`, if `d < 50.0`, put `d` into the new list". It is the same loop with a collector as in building block 3, only without the empty list at the start and without `append`. The part with `if` is optional. Without it, what stands before `for` goes into the list for each element:

```python
[d < 25.0 for d in distances_m]
```

```
[True, True, True, False, False, False, False]
```

For each distance, the answer to the question "closer than 25 metres?". And here the fact that `True` in Python behaves like 1 and `False` like 0 comes into play. The sum of a list of answers is the number of "yes" answers:

```python
sum([d < 25.0 for d in distances_m])
```

```
3
```

The built-in `sum` adds up all the elements of a list [5]. Three buildings are closer than 25 metres, and this is one line instead of a loop with a counter.

Why the long loop, then? Because every step can be seen in it: we can print the intermediate results, put in an if statement with five bands, find an error. Short forms are good when there is one simple step. In the tool we will have both, and today we use the short form as the second way of checking.

## Into the file

We rebuild `linereach_core.py`. The single distance becomes a list, and the if statement moves inside the loop.

**Take the data.** We replace the line with one distance, `distance_m = 25.0`, with a list:

```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
```

**Check the input.** Before, we checked one number. Now we print how many distances came in and within what limits: we replace the line `distance_ok = distance_m >= 0` with a new one. If a different number came in than we expected, or the smallest distance is negative, it shows at once:

```python
# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")
```

A negative distance is still also caught by the if statement itself, for each building separately.

**Calculate.** Before the loop we set up the collector and the accumulator. Inside the loop stands the same if statement that sorted one distance, only shifted one level to the right. Under it come three actions: print the answer for this building (this line was there before; now it is inside the loop), add the band to the collector, and add one to the counter if the building is close.

```python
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
```

We go through what has changed and why. First, two simple changes.

- **The first question is `if distance_m < 0:`.** Before, the answer to "is the distance usable?" was kept under a separate name, `distance_ok`. Now the question is asked directly in the if statement, separately for each building.
- **`bands.append(band)` stands after the if statement, at the level of the loop.** So it is carried out on every pass, and `bands` will have exactly as many elements as there are distances. Even if no band was found, `None` goes into the list, and the order is not thrown off.

Now three lines that need an example.

**Why `band = None` at the start of each pass.** In short: before each building we wipe out the answer left over from the previous one.

The name `band` is one cell for all buildings, and on each pass of the loop the answer for the next building is written into it. We do not confuse it with the boundaries `band1_from_m`, `band2_to_m` and the rest: the boundaries are set once at the start and are the same for all buildings, while `band` is the answer for one building. Only a band branch writes the answer. The "negative distance" branch has no `band = ...` line. We take two buildings: A at 4.2 m and B at −3.0 m, a measurement error.

Without `band = None`:

| Building | What the if statement does | What is in `band` |
|---|---|---|
| A, 4.2 m | sets band 1 | `1` |
| B, −3.0 m | prints a warning, does not touch `band` | `1` – left over from building A |

The list would get `[1, 1]`, and the building with the wrong distance would silently get its neighbour's band. With `band = None` at the start of the pass, the answer for B is `None`, an honest "no band".

**Why `band <= 2`.** In short: 2 here is a band number, not metres. "Number 1 or 2" is exactly "the building is closer than 25 metres".

| `band` | `band <= 2` | What it means |
|---|---|---|
| 1 | yes | 0–10 m, under or beside the conductors |
| 2 | yes | 10–25 m, very close |
| 3 | no | 25–50 m |
| 4 | no | 50–100 m |
| 5 | no | 100 m and beyond |

`<=` means "less than or equal", so band 2 is included too. The check `band is not None` comes first for a building with no band: Python cannot compare "nothing" with a number, and short-circuit evaluation will not let it reach that comparison.

**How the last line, `near_count_short`, works.** In short: next to each building we write "yes" or "no" and count the "yes" answers. Python does this in two steps. First the square brackets ask each element of `bands` the same question, "band 1 or 2?", and collect the answers into a new list:

| `band` | answer |
|---|---|
| 1 | `True` |
| 2 | `True` |
| 2 | `True` |
| 3 | `False` |
| 4 | `False` |
| 5 | `False` |
| 5 | `False` |

Then `sum` adds up the column of answers: `True` counts as 1, `False` as 0, 3 in all. It is the same number that the counter in the loop counts, only by another route, and so it is good for checking. Inside the square brackets `band` is the list comprehension's own name: it takes the values from `bands` in turn and is not visible outside the brackets.

Now we take two buildings through the whole loop, line by line. We take the third and the fourth, 24.9 and 25.0 metres. Before them, `bands` already holds `[1, 2]`, and `near_count` holds 2:

| Line | Building at 24.9 m | Building at 25.0 m |
|---|---|---|
| `band = None` | no answer | no answer |
| if statement | band 1? no; band 2, `10.0 <= 24.9 < 25.0`? yes → `band = 2` | band 1? no; band 2, `10.0 <= 25.0 < 25.0`? no; band 3, `25.0 <= 25.0 < 50.0`? yes → `band = 3` |
| `print(...)` | `distance 24.9 m -> band 2` | `distance 25.0 m -> band 3` |
| `bands.append(band)` | `[1, 2, 2]` | `[1, 2, 2, 3]` |
| `band is not None and band <= 2` | `2 <= 2` → yes | `3 <= 2` → no |
| counter | `near_count` = 3 | `near_count` stays 3 |

Each pass does the same thing; only the distance and the answers change. After the seventh building, `bands` holds seven bands, and `near_count` holds 3.

**Check the result.** The line with a single band has moved into the loop; in its place we write three:

```python
print(bands)
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")
print(f"the same count in one line: {near_count_short}")
```

The whole file:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.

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

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries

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
```

The lines come in the order in which Python meets them. First comes the input check. Then the loop prints a line per building while it counts. After them come the earlier margin and voltage calculations, and at the end the totals.

## Checking the result a second way

There are three checks, and each catches its own error.

**Each building's band against the answer by hand.** For these same seven distances we found the band one by one, by hand, by the rule "the lower boundary belongs, the upper one does not": 4.2 → 1; 10.0 → 2; 24.9 → 2; 25.0 → 3; 99.99 → 4; 100.0 → 5; 250.0 → 5. The loop gave the same, in order: `[1, 2, 2, 3, 4, 5, 5]`.

**Each building got exactly one answer.** `bands` has seven elements (`len(bands)` in the final line), as many as there are distances. If `append` had by mistake ended up inside one of the branches of the if statement or outside the loop, the lengths would differ.

**The total was counted in two independent ways.** The loop with a counter and the list comprehension with `sum` are written differently, and both gave 3. And by hand: closer than 25 metres stand 4.2, 10.0 and 24.9, three buildings. The building at 25.0 metres is already in the third band.

## Did you know

In many older programming languages a loop is built as a counter. The programmer sets up a number, sets the step and the stopping condition, and takes an element by its number. The Python documentation says plainly that its `for` works differently: it goes through the elements of a sequence themselves, a list or a text, in the order in which they stand [4]. So our loop has no number at all, and there is nowhere in it to be off by one, taking an extra element or losing the last one. For processing data this is very convenient: we think "for each building", and the code says the same.

## Programmer's secrets

**The list in the plural, the element in the singular.** `distances_m` and `distance_m`, `bands` and `band`. The line `for distance_m in distances_m:` then reads by itself: "for each distance in the distances". A month later, opening the file, we see at once where the column is and where one value from it is.

**Length out against length in.** If each input should give exactly one answer, we compare the `len` of the two lists. This one-line check catches a whole class of errors: an answer lost, an answer written twice, `append` at the wrong level of shift.

**Printing inside the loop is the best way to debug.** If the total is wrong, we put a `print` inside the loop, like our `print(f"distance ... -> band ...")`, and look at which building the answer first differs from what we expected. In the tool there will be fewer such lines, but during development they save hours.

**The loop first, the short form after.** If a list comprehension does not work out, we write an ordinary loop with a collector and `append`. When it works, it is easy to compress into one line. The opposite way is harder.

## New terms

| Term | What it is in plain words |
|---|---|
| list literal | values separated by commas in square brackets: `[4.2, 10.0]`; `[]` is an empty list |
| `len` | a built-in function: how many elements a list has (or characters a text has) |
| negative index | `[-1]` is the last element, `[-2]` the one before it |
| slice | a piece of a list, `[start:stop]`; the start belongs, the end does not |
| `for` loop | carries out a block once for each element of a list |
| loop variable | the name under which the loop puts the next element: `distance_m` |
| accumulator | a name set up before the loop and changed on every pass: a counter, a sum |
| `+=` | short for `x = x + ...` |
| `append` | a list method: adds an element at the end, changes the list itself, returns `None` |
| nested block | a block inside a block: an if statement in a loop, shifted by 8 spaces |
| `sorted` | a built-in function: a new list in ascending order; `reverse=True` for descending |
| keyword argument | an argument written as `name=value`: `reverse=True` |
| list comprehension | a loop that collects a list, in one line: `[d for d in distances_m if d < 50.0]` |
| `sum` | a built-in function: the sum of the elements of a list |

## If something goes wrong

All the messages are real, from Python 3.12 inside QGIS 4.4.

**A forgotten colon after `for`:**

```
SyntaxError: expected ':'
```

**A loop block with no shift:**

```
IndentationError: expected an indented block after 'for' statement on line 1
```

**`append` after the sign `=`.** The line `bands = bands.append(band)` gives no error at once, but `bands` ends up holding `None`, because `append` returns nothing. On the next pass:

```
AttributeError: 'NoneType' object has no attribute 'append'
```

That is: a NoneType object has no attribute `append`; "nothing" has no list methods. We simply write `bands.append(band)`.

**A number past the end of the list:**

```
IndexError: list index out of range
```

In a list of seven elements the last number is 6, or `-1`.

**A typo in a name.** For example, `distance` instead of `distance_m`:

```
NameError: name 'distance' is not defined. Did you mean: 'distance_m'?
```

That is: the name `distance` is not defined. Python knows only the names that have been given something, and it suggests a similar one itself.

**`None` in a list given to `min` or `sum`.** If `bands` contains `None` (a building with no band), then:

```
TypeError: '<' not supported between instances of 'NoneType' and 'int'
```

for `min`, and

```
TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'
```

for `sum`. That is why our counts have the check `band is not None`.

The next three errors are silent: there is no message, but the answer is wrong.

**The accumulator set up inside the loop.** If `near_count = 0` stands inside the `for` block, the counter is reset on every pass, and at the end it holds 0 or 1, depending on the last building. For the distances `4.2, 10.0, 24.9, 25.0` such code prints `0`. The accumulator is set up **before** the loop.

**The if statement with no shift, after the loop.** If the if statement was not shifted inside `for`, the loop runs idle, and the if statement is carried out once, after it. It will work with the last value of `distance_m` left there. Instead of seven bands there will be one, the band of the last building.

**`append` with no shift, after the loop.** The same: `bands` will have one element instead of seven. The length check catches this error at once.

## Your data

Estimate the distances from five to ten buildings in your municipality to the nearest power line. Our QGIS project has no layers yet, so a map in the browser is enough: on <https://www.openstreetmap.org> a distance can be judged against the scale bar in the bottom left corner of the map. Write the distances as a list in `distances_m` and run the file. The input check line shows how many numbers came in and within what limits. Compare it with your own notes. Look at how many buildings turned out to be closer than 25 metres and find the nearest one with `min`.

## Three questions to think about

1. Why do `bands = []` and `near_count = 0` stand before the loop, while `band = None` is inside it?

:::{dropdown} Answer
`bands` and `near_count` gather the result of all the passes, so they are set up once, before the loop. If they were set up inside, they would be reset on every pass, and nothing would remain from the earlier buildings. But `band` is the answer for one building. It has to be reset at the start of each pass. Otherwise a building for which no band was found would get the band of the previous building.
:::

2. How is `append` different from `split` and from a slice?

:::{dropdown} Answer
`split` and a slice do not change the original value; they return a new one, which has to be stored under a name. `append` changes the list itself in place and returns `None`. So `append` is written on its own line, and the line `bands = bands.append(band)` turns the list into `None`.
:::

3. Why is the sum of the list `[True, True, True, False, False, False, False]` equal to 3?

:::{dropdown} Answer
In Python `bool` is a kind of whole number: `True` behaves like 1, `False` like 0. The sum is the number of `True` values, that is, the number of buildings for which the answer to the question was "yes".
:::

## Three exercises

1. With one list comprehension, get the list of distances closer than 50 metres, that is, of buildings in the first three bands, and find out how many there are.

:::{dropdown} Answer
```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
```

```python
[d for d in distances_m if d < 50.0]
```

```
[4.2, 10.0, 24.9, 25.0]
```

```python
len([d for d in distances_m if d < 50.0])
```

```
4
```

The part `if d < 50.0` selects the distances, and `len` counts the selected ones. The building at 25.0 metres is included: it is in the third band, which is still closer than 50.
:::

2. Which band will our code put a building exactly 50 metres from the line into, and why? Answer first without running it, then check by adding `50.0` to the list.

:::{dropdown} Answer
Into the fourth. 50 metres is the upper boundary of the third band (25–50) and the lower boundary of the fourth (50–100). The upper boundary does not belong to the band; the lower one does. In the if statement, `25.0 <= 50.0 < 50.0` gives `False`, `50.0 <= 50.0 < 100.0` gives `True`. We check it: in the file we add `50.0` to the list,

```python
distances_m = [4.2, 10.0, 24.9, 25.0, 50.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
```

save and run it with the **Run Script** button:

```
8 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
distance 10.0 m -> band 2
distance 24.9 m -> band 2
distance 25.0 m -> band 3
distance 50.0 m -> band 4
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
[1, 2, 2, 3, 4, 4, 5, 5]
3 of 8 buildings are closer than 25 m
the same count in one line: 3
```

The fifth line of the loop is `distance 50.0 m -> band 4`. There are now eight distances, and still three buildings closer than 25 metres. After the check we put the list back as it was.
:::

3. A line's tag is `voltage = 400000;220000`. Get the highest voltage in kilovolts.

:::{dropdown} Answer
```python
voltage_tag = "400000;220000"
```

```python
int(voltage_tag.split(";")[0]) / 1000
```

```
400.0
```

`split(";")` cuts the text into the list `['400000', '220000']`, and `[0]` takes the first piece: by the OpenStreetMap rule the highest voltage is written first [6]. `int` turns the text into a number, and dividing by 1000 converts volts to kilovolts.
:::

## Notes and sources

1. LineReach, bands file `config/distance_bands.csv`; to compare: <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
2. LineReach, the tool's specification `docs/SPEC.md`, the section on the calculation (the band rule); to compare: <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
3. Python Software Foundation, "The Python Tutorial", 3.1.3 Lists and 5.1 More on Lists (`append`), 5.1.3 List Comprehensions. <https://docs.python.org/3/tutorial/introduction.html#lists> ; <https://docs.python.org/3/tutorial/datastructures.html#more-on-lists> ; <https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions>
4. Python Software Foundation, "The Python Tutorial", 4.2 for Statements. <https://docs.python.org/3/tutorial/controlflow.html#for-statements>
5. Python Software Foundation, "Built-in Functions": `len`, `min`, `max`, `sorted`, `sum`. <https://docs.python.org/3/library/functions.html>
6. OpenStreetMap Wiki, Key:voltage (the rule "highest voltage first", for exercise 3). <https://wiki.openstreetmap.org/wiki/Key:voltage>
