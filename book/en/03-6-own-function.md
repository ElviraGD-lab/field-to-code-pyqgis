---
title: "Our own function: one rule in one place"
---

## Where we left off

The `scripts` folder of the workspace `linereach_lena` holds `linereach_core.py`, the LineReach core in plain Python. At the moment it does five things in a row, from top to bottom:
- it calculates the margin from the regulation for 20, 220 and 400 kV lines;
- it converts the OpenStreetMap voltage tag `"30000;12000"` into kilovolts;
- it sorts seven test distances into five distance bands;
- it counts how many buildings are in each band;
- it calculates the time on one `tertiary` road stretch 2.4 km long.

The file prints `[1, 2, 2, 3, 4, 5, 5]`, a table by band and `tertiary road, 2.4 km at 80 km/h -> 1.8 min`.

## What we want to know

Each rule of the tool is now written once, right in the place where it is needed. The band rule, for example, is a chain of `if`/`elif` inside the loop over the seven distances. While there are seven distances and one file, this works. But soon the distances will come from the map, then from 78 municipalities, then from the plugin. The rule will be needed in several places.

Today we turn each rule of the core into a **function**: a named piece of code that receives data, calculates and gives back an answer. There will be five functions: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band` and `segment_minutes`. The code stays in the core; no map is needed.

We change the form of the code, but not its answers. So the main check of the lesson will be this: the file with functions prints the same numbers as the file without functions. And one more check: the bands the code gives agree with the bands worked out from the rule by hand.

## The picture of the lesson: a calculation form

Every surveyor has filled in calculation forms, for example a coordinate computation sheet. A form has a title. It has "given" boxes, where the starting numbers are written. It has an order of calculation, the same for any point. And it has an "answer" box. To calculate a new point, we do not invent the order again but take a blank form of the same kind and write other numbers into the "given" boxes.

A function in Python is built the same way:

```
def band_for_distance(distance_m):     <- name of the form, and the "given" box
    ...                                <- the procedure, the same for every building
    return 3                           <- the "answer" box
```

| Form | Function |
|---|---|
| title of the form | name of the function: `band_for_distance` |
| "given" box | parameter: `distance_m` |
| order of calculation | body of the function, the shifted lines |
| "answer" box | `return` and what follows it |
| take a blank form and write in the numbers | call the function: `band_for_distance(24.9)` |

Everything new in the lesson fits into this picture. Default values are boxes in which a number is already printed. A function's description is the instructions on the back of the form. Type hints are the labels on the boxes: "metres", "band number or a dash".

## First, one picture to correct

It is easy to decide that functions are needed by a programmer for elegance or to make the code shorter. That is not the main thing.

**In short:** a function is an engineering decision: one rule lives in one place, it has a name, and it can be checked separately from everything else.

We see what would happen to the band rule next if we left it where it is now:

| What happens | Rule inside the loop | Rule in a function |
|---|---|---|
| Distances start coming from the map, and the seven test ones have to be kept | the rule is copied into a second loop | both loops call one function |
| We recalculate with other band boundaries (the robustness check from the rules of checking) | the boundaries are edited in every copy; one is forgotten, and two copies quietly answer differently | the boundaries are edited in one place |
| We need to prove that the rule works, for example to a reviewer | the rule cannot be taken out of the loop; only the whole file can be checked | the function is called on boundary distances and compared with answers worked out by hand |
| A person reads the code | sees ten lines of comparisons and has to work out what they are | sees `band_for_distance(distance_m)` and reads it almost like a sentence of the specification |

The last row of the table is about why we can be trusted. The tool promises to sort buildings into bands by the rule "the lower boundary belongs, the upper one does not". While the rule is smeared across the loop, this promise cannot be checked separately. When the rule is a function, the check comes down to a comparison: here is the input, here is the function's answer, here is the answer worked out from the rule by hand. We do this today.

## Building block 1. `def` and `return`: the form and the "answer" box

We type the examples of the building blocks in the console, **Plugins → Python Console**. Defining a function takes several lines. After the first line the console waits for the continuation. We type the body shifted by four spaces, and after the last line we press **Enter** once more, on an empty line: that is how the console knows the definition is finished. Lines that deliberately give an error we do not move into the file.

We start with the simplest function of the core, the margin from the regulation:

```python
def strip_width(d_el):
    return max(3.3 + d_el, 5.0)
```

We go through it line by line:
- `def` means "define" [1]. It is followed by the name of the function, `strip_width`, and in brackets its parameter `d_el`: the "given" box.
- The colon at the end of the first line and the shift on the following ones, as with `if` and `for`: everything shifted is the body of the function.
- `return` means "give back": the value after it is the function's answer.

An important point: the definition by itself calculates nothing. It only prepares a blank form. What calculates is a **call**: the name of the function and, in brackets, the number for the "given" box.

```python
strip_width(0.22)
```

```
5.0
```

```python
strip_width(2.80)
```

```
6.1
```

What happens at the call `strip_width(2.80)`, step by step:

| Step | What Python does | Values |
|---|---|---|
| 1 | takes the form `strip_width` and writes the number 2.80 into the box `d_el` | `d_el = 2.80` |
| 2 | carries out the body: `max(3.3 + d_el, 5.0)` | `max(6.1, 5.0)` → `6.1` |
| 3 | `return` gives `6.1` back to where the function was called | the call is replaced by `6.1` |

The third step means this: the call `strip_width(2.80)` on any line can be mentally replaced by its answer, `6.1`. Python reduces it to one value just as it reduces `3.3 + 2.8`.

**How `return` differs from `print`.** This is the most common beginner's error, so we look at it up close. We write a form that, instead of an "answer" box, simply shows the number:

```python
def strip_width_printed(d_el):
    print(max(3.3 + d_el, 5.0))
```

```python
x = strip_width_printed(2.80)
```

```
6.1
```

```python
print(x)
```

```
None
```

We saw the number on the screen, but the function did not give back an answer. If a function has no `return`, it returns `None`. `None` is a special Python value meaning "no answer". It is not zero and not an empty text, but exactly a dash in the box. A dash cannot be calculated with further:

```python
strip_width_printed(2.80) + 1
```

```
6.1
TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
```

**In short:** `print` shows a number to a person, `return` gives it to the program. The functions of the core always give their answer through `return` and print nothing themselves. Why becomes clear from a simple calculation: the band rule will be called for every residential building of the municipality, and there are thousands of them. If the function prints, we get thousands of lines on the screen. If it gives back its answer, what to show and how is decided by whoever called it.

## Building block 2. Default parameters: boxes with ready numbers

The margin formula has three numbers, but only one changes. The addition of 3.3 m and the minimum margin of 5 m are set by the regulation the same for all lines. Only the electrical distance `d_el` changes; it depends on the voltage. On a form such numbers are printed in advance, right in the box. In a function they are **default values** [2]:

```python
def strip_width(d_el, d_add=3.3, strip_min=5.0):
    return max(d_add + d_el, strip_min)
```

Now the form has three boxes, but only the first one has to be filled in:

```python
strip_width(2.80)
```

```
6.1
```

Python sees that `d_add` and `strip_min` were not passed and takes the printed values 3.3 and 5.0. And if some day another number is needed, it can be written in by naming the box:

```python
strip_width(2.80, strip_min=7.0)
```

```
7.0
```

A number written in with the name of its box is a **keyword argument**. We have met one already: `reverse=True` in `sorted`. In the call `strip_width(2.80)` the number 2.80 goes into the first box by its place. That is a **positional argument**.

Two rules that are most often got wrong:

1. **A box without a ready number is required.** Without it the form cannot be filled in:

   ```python
   strip_width()
   ```

   ```
   TypeError: strip_width() missing 1 required positional argument: 'd_el'
   ```

2. **Boxes with ready numbers come after the required ones.** Otherwise Python cannot tell which number goes into which box:

   ```python
   def wrong(d_add=3.3, d_el):
       return d_add + d_el
   ```

   ```
   SyntaxError: parameter without a default follows parameter with a default
   ```

Why is it better to keep the regulation's numbers here rather than as separate names at the top of the file? This way they stand next to the formula in which they are used and are visible in the function's description. And there is no way to pass the wrong name into the function by accident.

## Building block 3. What lives inside a function

**In short:** names created inside a function live only while the function is running; outside it they do not exist.

```python
def total(a, b):
    result = a + b
    return result
```

```python
total(2, 3)
```

```
5
```

```python
result
```

```
NameError: name 'result' is not defined
```

It is like rough working in the margins of a form: we hand in only the "answer" box and throw the rough working away. Two consequences follow.

**Only what stands after `return` comes out.** If the answer is needed further on, it is stored under a name at the place of the call: `strip_400kv = strip_width(2.80)`.

**Inside, we can safely use short names.** Inside `count_by_band` there will be the name `counts`. It will not clash with any `counts` outside: each call has its own margins for rough working.

The reverse is worth knowing too. A function **sees** the names written in the file above it. Our `band_for_distance` will take the band boundaries `band1_from_m`, `band1_to_m`… straight from the file. That is an honest decision for today: the boundaries are written in the file as one block for now. When they start being read from `config/distance_bands.csv`, we will pass them into the function explicitly. We will never change the file's names from inside a function: a form does not rewrite the starting data of the field book.

## Building block 4. The description and the labels on the boxes

On the back of a form there are instructions, and the boxes have labels with units. For a function these are the **docstring** and the **type hints** [3][9]. We look at the band function. For the console it has only two bands for now, to keep it short:

```python
def band_for_distance(distance_m: float) -> int | None:
    """Distance band of a building; None if the distance is negative."""
    if distance_m < 0:
        return None
    if 0.0 <= distance_m < 10.0:
        return 1
    if 10.0 <= distance_m < 25.0:
        return 2
    return 9
```

**What `return 9` is.** It is a **stub**: a temporary value in place of code that does not exist yet. Bands 3, 4 and 5 are missing from this short version, but the function still has to answer something if a building is further than 25 m. We chose the nine on purpose: there is no band 9, and when we see it we understand at once that the building fell into neither the first nor the second band. The stub lives only in the console. In the file the other three bands will stand in its place, and the last line `return None`; we go through it below, in "Into the file".

What is new here is the labels and the description:

| What | How it is written | What it means |
|---|---|---|
| hint on the parameter | `distance_m: float` | the "given" box expects a fractional number, metres |
| hint on the answer | `-> int \| None` | the answer is a whole number or `None` |
| `->` | arrow after the brackets | "the function returns…" |
| `int \| None` | vertical bar | "or": one of the two |
| docstring | a string in triple quotation marks right under `def` | what the function does and what its answer means |

The notation `-> int | None` reads like this: "the function gives back a band number, but may sometimes answer with a dash". This is an honest warning to whoever calls it: the dash has to be handled. That is exactly what we do in the loop, where "fits no band" is printed for `None`.

Why a dash rather than zero? Zero would look like a real answer: "band 0" or "0 minutes". It is easy to add it to other numbers and not notice the error. `None` does not add up with numbers: the error surfaces at once, as we saw in the first building block.

Such labels appear in the file four more times:

| Where | Label | What it means |
|---|---|---|
| answer of `segment_minutes` | `-> float \| None` | minutes, or a dash if there is no speed |
| parameter of `segment_minutes` | `speed_kmh: float \| None` | even **on input** a dash may arrive: no speed is set for this road class |
| parameter of `count_by_band` | `bands: list[int \| None]` | a list holding band numbers and, possibly, dashes |
| answer of `count_by_band` | `-> dict[int \| None, int]` | a dictionary: the key is a band number or a dash (a building with no band), the value the number of buildings |

The description is read by the built-in function `help`:

```python
help(band_for_distance)
```

```
Help on function band_for_distance:

band_for_distance(distance_m: float) -> int | None
    Distance band of a building; None if the distance is negative.
```

A month from now, when we have forgotten what this function returns for a negative distance, the answer will be here, not in our memory.

**To be honest about type hints:** Python does not check them. They are labels for people and for special checking programs, not a lock on the box [5]. We pass a text instead of a number:

```python
band_for_distance("25")
```

```
TypeError: '<' not supported between instances of 'str' and 'int'
```

The error was given not by the type in the label but by the very first comparison in the body of the function: a text cannot be compared with a number. A whole number instead of a fractional one also passes without objection: `band_for_distance(12)` answers `2`, because 12 can be compared with the boundaries. Why the hints, then? They tell anyone reading the code, and the editor, what the function expects and what it gives back. VS Code shows the hint when we type a call. And checking programs find the error "a text was passed" before the code even runs.

The notation `int | None` works in Python 3.10 and newer [6]. In QGIS 4.4 on our computer it is Python 3.12.11. In QGIS 3.44 for macOS it is also 3.12 [8]. On old Linux systems, where Python is below 3.10, such a hint gives an error as soon as the function is defined (from the documentation, not tested on our computer).

**One more novelty in this function: `return` ends the work at once [4].** The chain of comparisons has not a single `elif`. None is needed: as soon as one condition is met, `return` gives back the answer, and the lines below are no longer carried out. We take three buildings through the function:

| Line | Building A, 4.2 m | Building B, 10.0 m | Building C, −3.0 m |
|---|---|---|---|
| `if distance_m < 0:` | no | no | **yes** → `return None`, end |
| `if 0.0 <= distance_m < 10.0:` | **yes** → `return 1`, end | no: 10 does not belong to the first band | — |
| `if 10.0 <= distance_m < 25.0:` | — | **yes** → `return 2`, end | — |
| answer | `1` | `2` | `None` |

```python
band_for_distance(4.2)
```

```
1
```

```python
band_for_distance(10.0)
```

```
2
```

```python
print(band_for_distance(-3.0))
```

```
None
```

We compare this with how it was in the loop. There we first had to put the value `None` into `band`, then go through the `elif`s and write the number in one of the branches. With a function this step is gone: each branch gives back the answer itself. It is shorter, and there are fewer places to make a mistake.

## Into the file

Now we rebuild `linereach_core.py`. The order of the parts of the file stays the same; only what stands in the middle changes.

**Take the data.** As before: the electrical distances, the voltage tag, the band boundaries and labels, the speeds, the test distances, the road stretch. Only `d_add` and `strip_min` go: they are now default values in the form `strip_width`. And one line is added, worth reading the lesson twice for:

```python
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule
```

These are the answers worked out **by hand** from the rule "the lower boundary belongs, the upper one does not" for the seven test distances: 4.2 m – the first band; 10.0 – the second, because 10 belongs to the second and not to the first; 24.9 – the second; 25.0 – the third; 99.99 – the fourth; 100.0 and 250.0 – the fifth. The code will later compare its answer with this list. This is how a check is born that does not depend on the code itself: if an error creeps into the function, the agreement disappears.

**Five forms.** Under the data we write the functions. Each is one rule of the core:

| Function | Given | Answer | Rule |
|---|---|---|---|
| `strip_width` | `d_el`, m (and the regulation's 3.3 and 5.0 by default) | width of the margin, m | ITC-LAT 07, § 5.12.2 |
| `parse_voltage` | OpenStreetMap `voltage` tag, text | voltage, kV | the first number is the highest; volts → kilovolts |
| `band_for_distance` | distance, m | band number or `None` | the lower boundary belongs, the upper one does not |
| `count_by_band` | list of bands | dictionary "band → number of buildings" | counter |
| `segment_minutes` | length, km; speed, km/h or `None` | minutes or `None` | time = length / speed × 60 |

Between functions we leave two empty lines. This is what the Python style guide, PEP 8, recommends [7]: the eye sees at once where one form ends and the next begins.

In the full file the first line of the functions has things the building blocks did not show. A box can carry a type hint and a default value at once: `d_add: float = 3.3` reads "the box `d_add`, a fractional number, 3.3 by default". The hint `str` on `parse_voltage` means "text", and `-> float` means "the answer is a fractional number". And the description of three functions takes several lines: the first says what the function gives back, after an empty line comes the detail, and the triple quotation marks open and close once each.

**Calculate.** The middle of the file has become short: each line is a call of a form.

```python
strip_20kv = strip_width(d_el_20kv)
strip_220kv = strip_width(d_el_220kv)
strip_400kv = strip_width(d_el_400kv)

voltage_kv = parse_voltage(voltage_tag)

bands = []                        # one band per building, in the same order
for distance_m in distances_m:
    band = band_for_distance(distance_m)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)

near_count = sum([band is not None and band <= 2 for band in bands])
band_counts = count_by_band(bands)

speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = segment_minutes(segment_km, speed_kmh)
```

We note the loop. The function prints nothing itself and simply answers `None` for a negative distance. The message "check the measurement" is printed by whoever called it. This is the division from the first building block: the function calculates, and the calling code decides what to tell a person.

The loop now has fewer lines, and that is worth saying too. The counter `near_count = near_count + 1` is gone: the nearby buildings are counted by the short form, the list comprehension with `sum`. Before, it served as a check on the counter and was called `near_count_short`; now its answer is `near_count` itself. And the two messages, "is negative" and "fits no band", have merged into one: for the function both are the same answer, `None`, so the loop prints one common message, "fits no band: check the measurement and the band boundaries".

**Check the result.** The printing becomes shorter. The three margins are now on one line. We remove four lines that were only needed for the explanations: the difference between the margins and its rounding, the list of parts of the tag and the second count of nearby buildings. The names `voltage_parts` and `near_count_short` are no longer in the file, and a line with them would give an error. We add one new line, the comparison with the answers worked out by hand:

```python
print(f"bands as worked out by hand: {bands == expected_bands}")
```

The sign `==` between two lists answers `True` only if the lists are the same length and agree element by element, in the same order.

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
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


def strip_width(d_el: float, d_add: float = 3.3, strip_min: float = 5.0) -> float:
    """Width of the strip beside the outer conductor where buildings are not allowed, in metres.

    ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.
    """
    return max(d_add + d_el, strip_min)


def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';', the highest first.
    """
    first_part = voltage_tag.split(";")[0]
    return int(first_part) / 1000


def band_for_distance(distance_m: float) -> int | None:
    """Distance band (1 to 5) of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    if band1_from_m <= distance_m < band1_to_m:
        return 1
    if band2_from_m <= distance_m < band2_to_m:
        return 2
    if band3_from_m <= distance_m < band3_to_m:
        return 3
    if band4_from_m <= distance_m < band4_to_m:
        return 4
    if band5_from_m <= distance_m:        # the last band has no upper boundary
        return 5
    return None                           # no band: check the band boundaries


def count_by_band(bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60


# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = strip_width(d_el_20kv)
strip_220kv = strip_width(d_el_220kv)
strip_400kv = strip_width(d_el_400kv)

voltage_kv = parse_voltage(voltage_tag)

bands = []                        # one band per building, in the same order
for distance_m in distances_m:
    band = band_for_distance(distance_m)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)

near_count = sum([band is not None and band <= 2 for band in bands])
band_counts = count_by_band(bands)

speed_kmh = road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"bands as worked out by hand: {bands == expected_bands}")
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")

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

**Two `return None` in `band_for_distance`.** In the full function the dash is given back from two different places, and each has its own job.

The first stands **at the entrance**: `if distance_m < 0: return None`. This is the gate. There is no such thing as a negative distance, so the data contain an error, and we do not let such a number any further.

The second stands **at the very end**, after all the bands. This is the last safety net: whatever did not fit any band ends up here. How is that possible, if the bands cover everything from zero upwards? In two ways.

- **The distance is not a number.** Python has a special value `nan` (not a number); it appears when a calculation has broken. The comparisons `<`, `<=`, `>`, `>=` and `==` with `nan` answer "no": `nan < 0` – no, `0.0 <= nan < 10.0` – no, and so on for all five bands. Python goes straight through all the checks and reaches the last line.
- **We made a mistake in the boundaries.** If a gap is left between bands, for example `band2_to_m = 25.0` and `band3_from_m = 30.0`, a building at 27 m will fall nowhere.

That is why the last line has the comment "check the band boundaries". If we ever see "fits no band" for an ordinary distance, the boundaries are where to look. We will check both cases in the console once the file has been run.

And one last thing. If a function reaches its end without meeting a `return`, Python returns `None` by itself, as it did with `strip_width_printed`. We still write the last `return None` explicitly: a month from now it will be clear that this is a decision, not a forgotten line.

We take one building through the whole assembled file, to see how the forms work together. The building at 24.9 m, third in the list:

| Where in the file | What Python sees | Answer |
|---|---|---|
| loop `for distance_m in distances_m:` | third pass | `distance_m = 24.9` |
| `band = band_for_distance(distance_m)` | call of the form, 24.9 written into the "given" box | — |
| inside: `if distance_m < 0:` | 24.9 < 0? | no |
| inside: `if band1_from_m <= distance_m < band1_to_m:` | 0.0 ≤ 24.9 < 10.0? | no |
| inside: `if band2_from_m <= distance_m < band2_to_m:` | 10.0 ≤ 24.9 < 25.0? | yes → `return 2` |
| back in the loop: `band = ...` | the call is replaced by the answer | `band = 2` |
| `if band is None:` | 2 is None? | no, no message |
| `bands.append(band)` | — | the list holds `[1, 2, 2]` |
| after the loop: `count_by_band(bands)` | the second form counts tally marks over the whole list | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}` |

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
strip: 20 kV 5.0 m, 220 kV 5.0 m, 400 kV 6.1 m
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 5, 5]
bands as worked out by hand: True
3 of 7 buildings are closer than 25 m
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

We have rewritten the code without changing the rules. Such work is called **refactoring**, and it has one check: the answers before and after must agree.

**Before and after.** We compare with what the file printed without functions:

| Result | Without functions | With functions |
|---|---|---|
| margin for 20, 220, 400 kV | 5.0, 5.0, 6.1 | 5.0, 5.0, 6.1 |
| voltage from the tag | 30.0 kV | 30.0 kV |
| bands | `[1, 2, 2, 3, 4, 5, 5]` | `[1, 2, 2, 3, 4, 5, 5]` |
| closer than 25 m | 3 of 7 | 3 of 7 |
| counter | `{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}` | the same |
| time on the stretch | 1.8 min | 1.8 min |

Everything agrees. Only the printing has changed. The three margins are now on one line. And we have removed four lines that were only needed for the explanations, while we were working through these rules: the difference between the margins for 400 and 220 kV (`1.0999999999999996`) and its rounding (`1.1`), the list of parts of the voltage tag (`['30000', '12000']`) and the line of the second count of nearby buildings (`the same count in one line: 3`). These lines did not change any rule.

**The code against the answer worked out by hand.** The line `bands as worked out by hand: True`. This is not the same as "the code agreed with itself": we worked out the list `expected_bands` from the rule in our heads, without running the code. The agreement means that the function does what the specification promises on all seven boundary distances.

**We spoil it on purpose, to check the check.** We change `band2_to_m = 25.0` in the file to `band2_to_m = 25.1` and run it. The building at 25.0 m moves into the second band, and the line becomes `bands as worked out by hand: False`. A check that cannot fail proves nothing, but this one can. We put back `25.0`.

**A negative distance.** We add `-3.0` at the start of the list, and `None` at the start of `expected_bands`, and run it. The first lines:

```
8 distances, from -3.0 m to 250.0 m
distance -3.0 m fits no band: check the measurement and the band boundaries
distance -3.0 m -> band None
```

The function answered `None`, and the message was printed by the loop. The total check sees this building too. Near the end of the output:

```
{None: 1, 1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 1 without a band, 8 distances
```

The bands hold seven buildings of eight, and the eighth is named separately: no band. We put the lists back as they were.

**Two cases of "fits no band".** A file run with the **Run Script** button leaves its names in the console: its function `band_for_distance` and its boundaries are there now. We check both cases from the part about the two `return None`. Just as `int` turns a text into a whole number, `float` turns a text into a fractional one, and the text `"nan"` into that special value "not a number"; this is how it is obtained on purpose, for a check:

```python
print(band_for_distance(float("nan")))
```

```
None
```

```python
band3_from_m = 30.0
```

```python
print(band_for_distance(27.0))
```

```
None
```

We put the boundary back: we type `band3_from_m = 25.0`.

## Did you know

In mathematics a function has exactly one answer for each input. The functions of the LineReach core are built the same way: the same input always gives the same answer, and they change nothing around them. Such functions are called pure; the Python documentation describes them like this: the function has no side effects, and its output depends only on its input [10]. They are the easiest to check: it is enough to compare input and answer, as we did with `expected_bands`. The part of the code that works with QGIS cannot always be built like that: loading a layer into a project changes the project. That is why we keep the rules and calculations in a pure core, and the work with the map separately.

## Programmer's secrets

**One function, one rule.** If a function's description does not fit into one sentence without "and also", it is two functions.

**A function gives back, it does not print.** Whoever called it prints. Then the function can be called for seven buildings or for seven thousand.

**A dash is better than an invented number.** If a function cannot answer honestly, it should answer `None` and say so in the hint `| None`. An invented zero quietly mixes with the real answers.

**Names are verbs and answers.** `band_for_distance` reads like the question "the band for this distance?", `count_by_band` like an action. Function names, like value names, are written in small letters with underscores [7].

**A description answers the question "what does it return, and when".** The most valuable part of the description of `band_for_distance` is "None if the distance is negative". That is what gets forgotten first.

**The answer by hand is written down before the run.** `expected_bands` is written while looking at the rule, not at the program's output. Otherwise the check turns into "the code agreed with itself".

## New terms

| Term | What it is in plain words |
|---|---|
| function | a named piece of code: it receives data, calculates, gives back an answer |
| `def` | the word with which a function definition begins |
| parameter | the "given" box in the definition: `d_el` |
| argument | the number written into the box at a call: `2.80` |
| call | `strip_width(2.80)`: the function calculates and gives back an answer |
| `return` | give back the answer and end the function's work at once |
| `None` | the special value "no answer", a dash in the box; a function without `return` also returns it |
| stub | a temporary value or code in place of what has not been written yet: `return 9` in the console |
| default value | a number written into the box in advance: `d_add=3.3` |
| keyword argument | an argument with the name of the box: `strip_min=7.0` |
| positional argument | an argument that goes into a box by its place |
| local name | a name inside a function; outside it, it does not exist |
| docstring | a string in triple quotation marks under `def`; `help` shows it |
| type hint | a label on a box and on the answer: `distance_m: float`, `-> int \| None`; `dict[int \| None, int]` is a dictionary "band → number of buildings"; Python does not check it |
| `nan` (not a number) | a special fractional value, "not a number"; the comparisons `<`, `<=`, `>`, `>=` and `==` with it answer "no" |
| refactoring | reworking code without changing its answers |
| pure function | a function whose answer depends only on its input and which changes nothing around it |

## If something goes wrong

All the messages are real, from Python 3.12 inside QGIS 4.4.

**The function prints but does not return.** The answer is `None`, and then:

```
TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'
```

We look for a `return` in the function. If there is none, the function returns `None`.

**A required box is not filled in:**

```
TypeError: strip_width() missing 1 required positional argument: 'd_el'
```

**A box with a ready number stands before a required one:**

```
SyntaxError: parameter without a default follows parameter with a default
```

**A name from inside the function is asked for outside:**

```
NameError: name 'result' is not defined
```

Only the answer after `return` comes out; it is stored under a name at the place of the call.

**The function was called before it was defined.** Python reads the file from top to bottom. If the line `strip_width(d_el_20kv)` stands above `def strip_width`, the result is `NameError: name 'strip_width' is not defined`. That is why the functions stand between the data and the calculation.

**Brackets forgotten at a call.** `band = band_for_distance` without brackets and without a number does not call the function but puts the form itself into `band`. There will be no error on this line. It surfaces further down, at the comparison `band <= 2`, with the message `TypeError: '<=' not supported between instances of 'function' and 'int'`. When we see `'function'` in the message, we look for a call without brackets.

**The shift has slipped.** A `return` line without a shift ends up outside the function: `SyntaxError: 'return' outside function`. All the lines of the body are shifted the same way, by four spaces.

**An ordinary distance "fits no band".** We look for a gap between the band boundaries: the upper boundary of one band must equal the lower boundary of the next.

## Your data

Add to the list `distances_m` distances from buildings in your municipality to a power line, and to `expected_bands` the bands you worked out for them by hand from the rule. While the QGIS project has no layers, a distance can be estimated in the browser, on <https://www.openstreetmap.org>, against the scale bar in the bottom left corner of the map. Run the file. If the line `bands as worked out by hand` shows `False`, find which building disagreed. The error may be in your working by hand, especially for a building exactly on a boundary. Or it may be in the band boundaries, if you changed them. Both cases are useful: this is what a real check looks like.

## Three questions to think about

1. How does `return` differ from `print`?

:::{dropdown} Answer
`print` shows a value to a person on the screen, and the function then returns `None`. `return` gives the value to the program: the answer takes the place of the call, and it can then be calculated with, compared, written into a list. The functions of the core give back their answer, and whoever called them prints.
:::

2. Why did `d_add` and `strip_min` become default values, while `d_el` did not?

:::{dropdown} Answer
The regulation sets 3.3 m and 5 m the same for all lines; they are almost never changed. So it is sensible to write them into the boxes in advance. `d_el` depends on the voltage and is different for each line, so this box is required. If it too had a default number, a forgotten voltage would quietly turn into somebody else's.
:::

3. Why is the line `bands as worked out by hand: True` more convincing than just the output `[1, 2, 2, 3, 4, 5, 5]`?

:::{dropdown} Answer
The output shows what the code calculated, but does not say whether it is right. The list `expected_bands` was worked out from the rule by hand, before the run. The agreement of two independent routes means that the function carries out the specification's rule on all seven boundary distances. And if a boundary is spoiled, the check shows `False`: it can fail, and that is why it can be trusted.
:::

## Three exercises

1. Write a function `is_near` that receives a band number (or `None`) and answers `True` if the building is closer than 25 metres, that is, in band 1 or 2. Use it to count how many of the seven buildings are closer than 25 m.

:::{dropdown} Answer
```python
def is_near(band: int | None) -> bool:
    """True if the building is closer than 25 m (bands 1 and 2)."""
    return band is not None and band <= 2
```

```python
bands = [1, 2, 2, 3, 4, 5, 5]
```

```python
sum([is_near(band) for band in bands])
```

```
3
```

The type hint `bool` means "the answer is `True` or `False`". The check `band is not None` comes first: for `None` the comparison `<= 2` would give an error, but this way it is never reached. And `is_near(None)` answers `False`.
:::

2. What is wrong with this line of `config/distance_bands.csv`, and how do we fix it?

```
5,100,beyond 100 m
```

:::{dropdown} Answer
The header of the file has four columns, `band,from_m,to_m,label`, but here there are three cells. The label has slid into the column `to_m`, the upper boundary of the fifth band has become a text, and no cell is left for the label. The cells can be counted with the familiar `split`, which cuts the line at the commas:

```python
"5,100,beyond 100 m".split(",")
```

```
['5', '100', 'beyond 100 m']
```

The fifth band has no upper boundary, so the cell `to_m` should be empty, that is, two commas in a row:

```python
"5,100,,beyond 100 m".split(",")
```

```
['5', '100', '', 'beyond 100 m']
```

Now there are four pieces, and the third is an empty text, `''`: that is the empty `to_m` cell.
:::

3. With one list comprehension, without the band function, count how many of the seven test distances are less than 25 metres. Does the answer agree with the answer from `is_near`?

:::{dropdown} Answer
```python
distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
```

```python
sum([d < 25 for d in distances_m])
```

```
3
```

It agrees: three buildings, at 4.2, 10.0 and 24.9 m. The building exactly at 25 m is not counted: 25 < 25 is false. It is the same rule, "the upper boundary does not belong". Two different routes, through the bands and directly by distance, gave one answer, and that is one more small check.
:::

## Notes and sources

1. Python Software Foundation, "The Python Tutorial", Defining Functions. <https://docs.python.org/3/tutorial/controlflow.html#defining-functions>
2. Python Software Foundation, "The Python Tutorial", Default Argument Values and Keyword Arguments. <https://docs.python.org/3/tutorial/controlflow.html#default-argument-values> ; <https://docs.python.org/3/tutorial/controlflow.html#keyword-arguments>
3. Python Software Foundation, "The Python Tutorial", Documentation Strings and Function Annotations. <https://docs.python.org/3/tutorial/controlflow.html#documentation-strings> ; <https://docs.python.org/3/tutorial/controlflow.html#function-annotations>
4. Python Software Foundation, "The Python Language Reference", The return statement. <https://docs.python.org/3/reference/simple_stmts.html#the-return-statement>
5. G. van Rossum, J. Lehtosalo, Ł. Langa, "PEP 484 — Type Hints": the hints are available while the program runs, but the types are not checked. <https://peps.python.org/pep-0484/>
6. Python Software Foundation, "Built-in Types", Union Type (`X | Y`, from Python 3.10); PEP 604. <https://docs.python.org/3/library/stdtypes.html#types-union> ; <https://peps.python.org/pep-0604/>
7. G. van Rossum, B. Warsaw, A. Coghlan, "PEP 8 — Style Guide for Python Code": blank lines and function names. <https://peps.python.org/pep-0008/>
8. M. Kuhn, "QGIS macOS builds for 3.44", qgis-psc mailing list, 19.11.2025: the QGIS 3.44 build for macOS has Python 3.12.11. <https://lists.osgeo.org/pipermail/qgis-psc/2025-November/010680.html>
9. Python Software Foundation, "PEP 257 — Docstring Conventions". <https://peps.python.org/pep-0257/>
10. A. M. Kuchling, "Functional Programming HOWTO", Python Software Foundation, section Introduction: functions with no side effects, whose output depends only on the input. <https://docs.python.org/3.12/howto/functional.html>
