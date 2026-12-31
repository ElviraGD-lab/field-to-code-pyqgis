---
title: "Which band a building falls into"
---

## Where we left off

The `scripts` folder of the workspace `linereach_lena` holds `linereach_core.py` – the LineReach core, the rules that need no map. At the moment it can do two things:
- under the ITC-LAT 07 regulation it calculates the margin from the outermost conductor for 20, 220 and 400 kV lines (`5.0`, `5.0`, `6.1`);
- it turns the `voltage` tag from OpenStreetMap, the text `"30000;12000"`, into a voltage of 30.0 kV.

The file is divided into the steps "Take the data", "Calculate", "Check the result".

The main question of the tool has not been touched yet: how far a building is from the line. We sort buildings not by the safety strip from the regulation but into distance bands. The band boundaries are in the bands file, `config/distance_bands.csv` in the tool folder `linereach`. The rule is: the lower boundary belongs to the band, the upper one does not.

## What we want to know

The question of the lesson: which band does a building fall into if it is, say, 25 metres from the line? For a person looking at the table the answer is obvious. The computer has to reach it by itself, asking questions in turn – "less than 10?", "less than 25?" – and choosing the answer from the result. Today we teach Python to ask such questions and to choose a path by the answer.

The code again belongs to the core: a number in, the distance in metres, and the band number out. No map is needed. There are now four steps:

1. **Take the data** – the band boundaries from the bands file and the distance from the building to the line.
2. **Check the input** – a distance cannot be negative.
3. **Calculate** – we choose the band.
4. **Check the result** – we run distances at the trickiest places, the boundaries, and compare them with the answer found by hand.

By the end of the lesson `linereach_core.py` will print one more line: `distance 25.0 m -> band 3`.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to look |
|---|---|---|---|---|
| Distance band boundaries | LineReach bands file `config/distance_bands.csv` | our file | not applicable | the tool folder `linereach` |
| The rule "the lower boundary belongs, the upper one does not" | the LineReach specification, `docs/SPEC.md`, the section on the calculation | our file | not applicable | the tool folder `linereach` |

Nothing needs to be downloaded: the file is in our tool folder, and we open it in VS Code. Code that reads such files by itself will come when the calculation needs it. For now we copy its five lines into the code by hand, as we copied the numbers from the regulation's table before. Here is what it holds [1]:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

Each line is one band: the number (`band`), the lower boundary (`from_m`), the upper boundary (`to_m`) and a label. For the fifth band there is nothing between the two commas: **there is no upper boundary**, and the band stretches as far as we like. We will need this empty place later.

## The picture of the lesson: chainage from the line

We picture the distance from the line as a route with chainage marks. Zero stands at the conductor, and then come the marks at 10, 25, 50 and 100 metres. A building is one point on this route:

```
distance from the line, m
0          10             25                  50                        100
[--band 1--)[---band 2---)[------band 3------)[--------band 4---------)[------ band 5 ------>

[ = the boundary belongs to the band      ) = the boundary does not belong to it
```

A square bracket means "the boundary belongs", a round one "does not belong" [2]. So exactly 25 metres is already the third band, and every building falls into exactly one.

How do we find a building's band? We walk along the route from zero and at each band ask: "is the building here?" The answer is always one of two: yes or no. At the first "yes" we stop; that is the answer. The whole work of the lesson fits into three ideas:

1. **A comparison is a question to which Python answers with one value: `True` or `False`.** The rule we have worked by so far does not change: Python reduces an expression to one value. It is just that now this value is neither a number nor a text but an answer, "yes" or "no".
2. **`if` is a fork in the road.** By this answer Python chooses which lines to carry out.
3. **A chain of `if` / `elif` asks about the bands in order and stops at the first "yes".**

Below are five building blocks: comparison, chained comparison, the words `and`/`or`/`not`, "nothing" (`None`) and the if statement itself. Then we put the code together from them.

## Building block 1. A comparison answers "yes" or "no"

We open **Plugins → Python Console** and ask whether 25 is less than 50:

```python
25.0 < 50.0
```

```
True
```

```python
25.0 < 10.0
```

```
False
```

`True` ("true", yes) and `False` ("false", no) are values, just like numbers and texts. They have their own type:

```python
type(25.0 < 50.0)
```

```
<class 'bool'>
```

The type is called `bool`. It has exactly two values, and they are written with a capital letter, without quotation marks. `True` in quotation marks is already a text of four letters, not an answer.

There are six comparison signs:

| Sign | Question | Example | Answer |
|---|---|---|---|
| `<` | less than? | `24.9 < 25.0` | `True` |
| `<=` | less than or equal? | `25.0 <= 25.0` | `True` |
| `>` | greater than? | `25.0 > 25.0` | `False` |
| `>=` | greater than or equal? | `25.0 >= 25.0` | `True` |
| `==` | equal? | `10 == 10.0` | `True` |
| `!=` | not equal? | `25.0 != 25.0` | `False` |

The most important thing in this table is the difference between `=` and `==`. The single sign `=` means "store under the name"; it is a command. The double `==` means "are they equal?"; it is a question. If we mix them up inside an if statement, Python refuses to carry out the line and itself suggests what the matter is (the message is in "If something goes wrong").

We see how comparison behaves with different types:

```python
10 == 10.0
```

```
True
```

```python
"30000" == 30000
```

```
False
```

The whole `10` and the fractional `10.0` are equal: they are the same number. But the text `"30000"` and the number `30000` are not equal; they are values of different types. Python does not quietly turn one into the other.

And one trap that is already familiar from the margin calculation. Python calculates the difference between 6.1 and 5.0 as `1.0999999999999996`: fractional numbers are stored in binary with a tiny error. So:

```python
6.1 - 5.0 == 1.1
```

```
False
```

For distances this is no problem: we hardly ever ask "is it equal?"; we ask "is it less?". If we do need to compare for equality, we round first: `round(6.1 - 5.0, 2) == 1.1` gives `True`.

## Building block 2. Chained comparison: the band rule in one line

The band rule from the bands file says: the distance is not less than the lower boundary and less than the upper one. In Python it can be written almost as in a mathematics textbook:

```python
distance_m = 25.0
```

```python
10.0 <= distance_m < 25.0
```

```
False
```

```python
25.0 <= distance_m < 50.0
```

```
True
```

A building at 25 metres is not in the second band (10–25) but in the third (25–50): the lower boundary belongs, the upper one does not. Exactly as in the chainage diagram.

How does Python read a chained comparison? As two questions that must both get "yes" [5]. The notation `10.0 <= distance_m < 25.0` means the same as:

```python
10.0 <= distance_m and distance_m < 25.0
```

```
False
```

Here the word `and` has appeared, and it is the next building block.

## Building block 3. `and`, `or`, `not`: how to join answers

One question is often not enough. The words `and`, `or` and `not` put several answers together into one [4]:

- **`and`** gives `True` only if **both** answers are `True`;
- **`or`** gives `True` if **at least one** answer is `True`;
- **`not`** turns the answer over: `True` becomes `False`, and the other way round.

```python
True and False
```

```
False
```

```python
False or True
```

```
True
```

```python
not True
```

```
False
```

In our task it looks like this. A distance is usable if it is not negative: `distance_m >= 0`. So "the distance is not usable" is `not distance_m >= 0`:

```python
not distance_m >= 0
```

```
False
```

For 25 metres the answer is `False`: the distance is fine.

`and` and `or` have a property that will soon be very useful to us: **Python checks the left side first and does not touch the right side if the answer is already clear** [4]. If `True` stands to the left of `or`, the whole expression is already `True`, and Python does not evaluate the right side at all. If `False` stands to the left of `and`, everything is already `False`. This is called **short-circuit evaluation**. It will save us in the next building block.

## Building block 4. `None`: "there is nothing here"

We go back to the fifth band. In the file it has no upper boundary. How do we write "there is no boundary" in code? Not with a number: any number, even a very large one, is still a boundary. For "nothing" Python has a special value, **`None`** [6]:

```python
band5_to_m = None
```

```python
print(band5_to_m)
```

```
None
```

```python
type(band5_to_m)
```

```
<class 'NoneType'>
```

`None` is neither zero nor an empty text. It is a separate value with its own type, `NoneType`, and it means exactly one thing: "there is no value". One peculiarity of the console: if we type just `band5_to_m`, the console shows nothing. Python behaves like this with everything that is `None` – there is nothing to show. To see `None`, we need `print`.

Now the main point. Numbers cannot be compared with "nothing":

```python
250.0 < band5_to_m
```

```
TypeError: '<' not supported between instances of 'float' and 'NoneType'
```

That is: the sign `<` does not work between a fractional number and NoneType. And rightly so: the question "is 250 metres less than a missing boundary?" has no answer.

So a name that may hold `None` is handled in two steps: first we ask whether there is a value at all, and only if there is, we compare. The usual way to ask "is this `None`?" is the word `is` [7]:

```python
band5_to_m is None
```

```
True
```

Now we join the questions with `or`, and here short-circuit evaluation comes into play:

```python
band5_to_m is None or 250.0 < band5_to_m
```

```
True
```

Python reads from the left. `band5_to_m is None` gives `True`, so the whole expression is already `True`, and Python does not even start the dangerous comparison on the right. If the upper boundary were a number, the left side would give `False`, and Python would honestly compare the distance with the boundary.

**The order of the parts here is no accident.** We swap them:

```python
250.0 < band5_to_m or band5_to_m is None
```

```
TypeError: '<' not supported between instances of 'float' and 'NoneType'
```

Python started with the left side and failed on it; it never got to the check for `None`. Hence the rule: **first we ask whether there is a value, then we work with it.**

In our file `None` will be needed today in another role. Until a building's band is found, there is no answer yet, and the honest way to write this is `band = None`. If the band is never found, for example because the distance is negative, the answer stays `None`, and we will see it. And the rule "first whether there is one, then which" will come in handy in the first exercise of the lesson and later, when the bands are read from the file and we have to ask each one whether it has an upper boundary.

## Building block 5. The if statement `if` / `elif` / `else`

Everything is ready for Python to start choosing a path. An if statement is written like this [3]:

```python
if distance_m < 10.0:
    band = 1
elif distance_m < 25.0:
    band = 2
else:
    band = 3
```

It reads almost like English: "if… else if… else". We look at what it is made of:

- **`if`, then a question, then a colon.** The question is any expression that reduces to `True` or `False`. The colon says: "what follows is what to do if yes".
- **Lines shifted to the right** form a block, what is carried out when the answer is "yes". The shift is not decoration but part of the language: this is how Python knows where a block begins and where it ends. The custom is to shift by four spaces [7]. If the QGIS editor shifted the line after the colon by itself, good; if not, we put four spaces.
- **`elif`** (short for else if) is the next question. It is asked only if all the questions above got "no".
- **`else`** has no question. Its block is carried out if all the questions got "no".

The main rule of the if statement: **Python goes from top to bottom, carries out the block of the first question whose answer is `True` and skips everything else.** Even if further down there are other questions whose answer is "yes", their turn never comes.

This short if statement, by the way, also works. It relies on the order of the questions: only buildings that are already not less than 10 reach `elif distance_m < 25.0`. But in the tool we write each band with its full rule, the lower and the upper boundary, as in the bands file. Then every line of code can be checked against a line of the file, and the rule does not depend on the order in which the questions stand.

About the console: typing an if statement in the console is awkward. After a line with a colon the console waits for the continuation (`...` appears at the start of the line), and to finish, we have to press **Enter** on an empty line. So we write if statements in a file, in the editor.

## Into the file

We add the new code to `linereach_core.py`, each part in its own step. In the header of the file we add where the bands come from and what their rule is.

At the end of the header we add two lines:

```python
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
```

**Take the data.** Five bands, nine names: the first four have a lower and an upper boundary, the fifth only a lower one, because it has no upper one. We write the boundaries as fractional numbers, like all distances in our file. The last line is the distance from the building to the line. For now we write it in by hand; later it will come from the geometry.

```python
band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

distance_m = 25.0     # distance from a building to the nearest line
```

Nine names for five lines of the file look cumbersome, and that is true. Later we will learn to keep such data compactly and to read it from the file ourselves, but for now each name holds exactly one value, and each can be seen with our own eyes.

**Check the input.** A new step. We store the answer to the question "is the distance usable?" under a name; it will be useful in the if statement.

```python
# Check the input
distance_ok = distance_m >= 0     # a distance cannot be negative
```

The name `distance_ok` holds `True` or `False`. A name can hold the answer to a question just as it holds a number.

**Calculate.** First we honestly write down that there is no answer yet. Then comes the if statement: the input check and the five bands in order, each with its rule from the bands file. The last `else` catches a case that should not happen.

```python
band = None                       # None: no band found yet
if not distance_ok:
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
```

We go through the lines that do not read at once.

- `band = None` before the if statement. An answer appears only in a band branch: `band = 1`, `band = 2` and so on. But two branches give no answer: the negative distance and `else`. Without the first line the name `band` would get no value in these cases, and the last line of the file, which prints `band`, would fail with the error `NameError: name 'band' is not defined`. With it, the answer is an honest "no band".
- `if not distance_ok:` – "if the distance is not usable". This is the first question. For a negative distance we print a warning, and `band` stays `None`. The bands never get their turn.
- For bands 1–4 both boundaries are numbers, so the rule is written as a chained comparison, letter for letter as in the bands file.
- The fifth band has no upper boundary, so there is one question: "not less than 100?"
- With our boundaries, `else` will never fire: any non-negative distance falls into some band. It is there in case someone leaves a gap between the boundaries in the bands file. Then the code will not stay silent but will say so.

A fair question may arise here: why ask the fifth band "not less than 100?" at all, if only buildings at 100 metres or further reach this line? Why not write it shorter, `else: band = 5`?

**In short:** with correct settings the answers would be the same, and the question is there in case of a typo in the settings.

Suppose someone by mistake wrote 90 instead of 100 as the upper boundary of the fourth band. A gap has appeared on the route:

```
metres:   0 ──── 10 ──── 25 ──── 50 ──── 90 ░░░░ 100 ────────►
band:        1       2       3       4     hole       5
```

From 90 to 100 metres no band applies. We run a building at 95 metres, right in the gap, through the questions:

| Question | Answer for 95 m |
|---|---|
| from 0 to 10? | no |
| from 10 to 25? | no |
| from 25 to 50? | no |
| from 50 to 90? | no: 95 is more than 90 |
| not less than 100? | no: 95 is less than 100 |
| `else` | prints "check the band boundaries" |

We found out about the typo. With the short form `else: band = 5`, the building at 95 metres would silently have got the fifth band, "beyond 100 m". That is untrue, and nobody would have noticed. So every band, the last one too, has its own question, and `else` stays a trap for errors.

We follow the if statement for `distance_m = 25.0`, question by question:

| Question | How Python sees it | Answer | What next |
|---|---|---|---|
| `not distance_ok` | `not True` | `False` | on to the next |
| band 1 | `0.0 <= 25.0 < 10.0` | `False` | on to the next |
| band 2 | `10.0 <= 25.0 < 25.0` | `False` | on to the next |
| band 3 | `25.0 <= 25.0 < 50.0` | `True` | `band = 3`, the rest is skipped |

Python did not even check the fourth and fifth bands: the first "yes" had already been found.

**Check the result.** One new line at the end of the file:

```python
print(f"distance {distance_m} m -> band {band}")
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

distance_m = 25.0     # distance from a building to the nearest line

# Check the input
distance_ok = distance_m >= 0     # a distance cannot be negative

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV

band = None                       # None: no band found yet
if not distance_ok:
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

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))

print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(f"distance {distance_m} m -> band {band}")
```

We save it (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux; for those two systems this is from the documentation: we have not tested it) and run it with the **Run Script** button:

```
5.0
5.0
6.1
1.0999999999999996
1.1
['30000', '12000']
voltage tag 30000;12000 -> 30.0 kV
distance 25.0 m -> band 3
```

## Checking the result a second way

One correct answer proves nothing yet. Errors in code like this live at the boundaries: a `<` mixed up with `<=` shows only for a building exactly on a mark. So we check the trickiest distances: the marks at 10, 25 and 100 metres themselves, values just below the marks at 25 and 100 and, with them, a building inside the first band, a building far away and a negative number. First we find the answer by hand by the rule "the lower boundary belongs, the upper one does not", then we change the value of `distance_m` in the file, run it and compare the last line:

| `distance_m` | By hand | The code prints |
|---|---|---|
| `4.2` | 1 | `distance 4.2 m -> band 1` |
| `10.0` | 2 – the boundary 10 belongs to the second band | `distance 10.0 m -> band 2` |
| `24.9` | 2 | `distance 24.9 m -> band 2` |
| `25.0` | 3 – the boundary 25 belongs to the third band | `distance 25.0 m -> band 3` |
| `99.99` | 4 | `distance 99.99 m -> band 4` |
| `100.0` | 5 | `distance 100.0 m -> band 5` |
| `250.0` | 5 – there is no upper boundary | `distance 250.0 m -> band 5` |
| `-3.0` | no band | `distance -3.0 m is negative: check the measurement` and `distance -3.0 m -> band None` |

The warning for `-3.0` is the first line of the answer, above the margins: the fork runs before the step "Check the result".

All eight agree. Eight runs by hand are tedious, and that is a lesson too: soon we will teach Python to go through a list of distances by itself.

We also check the `else` safeguard. We spoil the settings on purpose: we write `band4_to_m = 90.0`, as if someone had made a mistake in the file, and run it for `distance_m = 95.0`. The code answers:

```
distance 95.0 m fits no band: check the band boundaries
```

and the last line reads `band None`. The gap in the settings did not pass silently. We put back `band4_to_m = 100.0`.

## Did you know

The type `bool` is named after the English mathematician George Boole. Boole was largely self-taught; in 1849, without a university degree, he was appointed professor of mathematics at Queen's College in Cork, in Ireland, and in 1854 he published "An Investigation of the Laws of Thought" [9]. In this book Boole wrote logic as algebra: for him a statement is either true or false, and with such values we can calculate as with numbers. Before Boole, logic rested on a catalogue of valid forms of reasoning; he applied the methods of symbolic algebra to it [9], and a hundred years later the whole of digital technology grew out of this.

In Python the link between `True`, `False` and counting is literal. `bool` is built as a kind of whole number [6]: `True` behaves like 1, `False` like 0.

```python
True + True
```

```
2
```

It sounds like a curiosity, but it will soon become a technique: if each building has the answer to "is it closer than 25 metres?", the sum of these answers is the number of such buildings.

## Programmer's secrets

**Boundaries first.** For any rule with bands, the most dangerous values are the boundary itself and its neighbours. If the code sorted 9.99, 10 and 10.01 correctly, it will almost certainly sort the middle of the band correctly too. This is how engineering programs are checked everywhere, and this is how we will check LineReach before release.

**`None` is asked about with the word `is`.** The Python style guide (PEP 8) says plainly: compare with `None` using `is` or `is not`, not `==` [7]. The habit is simple, and anyone reading the code sees at once that here we check "is there a value", not compare numbers.

**First "whether there is one", then "which".** Before comparing a value that may turn out to be `None`, we check it for `None` to the left of `or` or `and`. Short-circuit evaluation will not let Python reach the dangerous comparison.

**Four spaces, not a tab.** Shifting a block is part of the language, and Python treats a different shift in neighbouring lines as an error. We keep four spaces everywhere [7]. If code copied from somewhere gives an indentation error, the first thing we look at is whether spaces and tabs are mixed in it.

## New terms

| Term | What it is in plain words |
|---|---|
| comparison operator | `<`, `<=`, `>`, `>=`, `==`, `!=`: asks a question; the answer is `True` or `False` |
| `bool` | a type with two values, `True` and `False` |
| chained comparison | `a <= x < b`: two questions at once, both must get "yes" |
| `and`, `or`, `not` | join answers: "both", "at least one", "the opposite" |
| short-circuit evaluation | Python does not evaluate the right side of `and`/`or` if the answer is already clear from the left |
| `None` | a special value, "there is nothing here"; type `NoneType` |
| `is` | the question "is it that very value?"; this is the only way to compare with `None` |
| conditional statement | `if` / `elif` / `else`: carries out the block of the first question whose answer is `True` |
| block | the shifted lines under a line with a colon; they are carried out together |
| indentation | spaces at the start of a line; in Python they are part of the language, four by custom |
| half-open interval | the lower boundary belongs, the upper one does not: `from_m <= d < to_m` |

## If something goes wrong

All the messages are real, from Python 3.12 inside QGIS 4.4.

**`=` instead of `==` in a question.** The line `if distance_m = 25.0:`:

```
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```

Python itself suggests: "maybe you meant `==`?" A question needs the double sign.

**A forgotten colon.** `if distance_m < 10.0` without a colon at the end:

```
SyntaxError: expected ':'
```

**No shift under `if`.** The block is written from the start of the line:

```
IndentationError: expected an indented block after 'if' statement on line 2
```

That is: a shifted block was expected after `if` on line 2.

**A shift where none is expected.** A line is shifted although there is no colon above it:

```
IndentationError: unexpected indent
```

**`elif` shifted differently from `if`.** For example, `if` at the start of the line and `elif` two spaces to the right:

```
IndentationError: unindent does not match any outer indentation level
```

The `if`, `elif` and `else` of one if statement must have the same shift.

**`Else` with a capital letter.** Python's words are written in small letters; for Python, `Else` is simply an unknown name:

```
SyntaxError: invalid syntax
```

With `True`, `False` and `None` it is the other way round: only with a capital letter.

**Comparison with `None`.** If a name holds `None` and it is compared with a number without a check, for example `band <= 2` with `band = None`:

```
TypeError: '<=' not supported between instances of 'NoneType' and 'int'
```

First `band is not None`, then the comparison.

**The line `band = None` is missing.** If the distance is negative, no branch gives `band` a value, and the line that prints `band` fails:

```
NameError: name 'band' is not defined
```

That is: the name `band` is not defined. So the answer "not yet" is written before the if statement.

**`<=` instead of `<` at the upper boundary** is a silent error. If in the second band we write `band2_from_m <= distance_m <= band2_to_m`, a building exactly at 25 metres gets `band 2`, although by the rule it is in the third. There will be no message: the if statement stopped at the first "yes", and Python never even saw the second "yes", at the third band. Such an error can only be found by checking at the boundaries, as we did above.

## Your data

Take a building in your municipality with a power line passing close to it and estimate the distance from its wall to the line. Our QGIS project has no layers yet, so for now a map in the browser is enough: open <https://www.openstreetmap.org>, find the building and the line, and judge the distance against the scale bar in the bottom left corner of the map. Exact measurement in QGIS will come later, when the project has layers. Put the distance into `distance_m` and run the file. The bands are the same for any place: they are written in the tool's settings, not tied to Lena. Try to find a building that stands close to the 10 or 25 metre mark and think about how sure you can be of its band when the distance is known only to within a few metres.

## Three questions to think about

1. Why does a building exactly 25 metres from the line fall into the third band and not the second?

:::{dropdown} Answer
By the half-open interval rule, the lower boundary belongs to the band and the upper one does not. 25 metres is the upper boundary of the second band (10–25), so it does not belong to the second. And it is the lower boundary of the third (25–50), so it belongs to the third. In code: `10.0 <= 25.0 < 25.0` gives `False`, `25.0 <= 25.0 < 50.0` gives `True`. This way every building falls into exactly one band.
:::

2. Only buildings at 100 metres or further reach the question of the fifth band. Why, then, does the code have `elif band5_from_m <= distance_m:` and not simply `else: band = 5`?

:::{dropdown} Answer
In case of a typo in the settings. If there is a gap between the boundaries, for example the fourth band ends at 90 metres by mistake, a building at 95 metres fits none of the questions and falls into `else`, which prints "check the band boundaries". With `else: band = 5` this building would silently have got the fifth band, "beyond 100 m", and nobody would have noticed the error.
:::

3. How is `=` different from `==`?

:::{dropdown} Answer
`=` is a command: "store the value on the right under the name on the left". `==` is a question: "are the values on the left and on the right equal?"; the answer to it is `True` or `False`. Only a question can stand in the condition of an if statement, so `if distance_m = 25.0:` is a syntax error.
:::

## Three exercises

1. A report needs the flag "the building is in one of the two nearest bands", that is, in the first or the second. Write it under the name `near_line` as a single expression in `band`, so that it also works when `band` is `None`. Check it for `band = 2`, `band = 3` and `band = None`.

:::{dropdown} Answer
```python
band = 2
```

```python
band is not None and band <= 2
```

```
True
```

```python
band = 3
```

```python
band is not None and band <= 2
```

```
False
```

```python
band = None
```

```python
band is not None and band <= 2
```

```
False
```

In the file it is one line, `near_line = band is not None and band <= 2`. The check for `None` comes first: with `band = None` the left side gives `False`, and `and` no longer evaluates `band <= 2`. Without this check the result would be `TypeError: '<=' not supported between instances of 'NoneType' and 'int'`.
:::

2. A line with the tag `voltage = 220000`. Get the voltage in kilovolts and print `voltage tag 220000 -> 220.0 kV`.

:::{dropdown} Answer
```python
voltage_tag = "220000"
```

```python
voltage_parts = voltage_tag.split(";")
```

```python
voltage_kv = int(voltage_parts[0]) / 1000
```

```python
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

```
voltage tag 220000 -> 220.0 kV
```

There is no semicolon, so the list has one piece, and `[0]` takes it. The tag is text, so it is in quotation marks. `int` turns it into a number, and dividing by 1000 converts volts to kilovolts.
:::

3. Calculate under the regulation the margin from the outermost conductor for a 132 kV line. By table 1 of the regulation, a 132 kV network has the highest voltage Us = 145 kV, and by table 15, for 145 kV, Del = 1.20 m [8].

:::{dropdown} Answer
```python
d_add = 3.3
```

```python
strip_min = 5.0
```

```python
d_el_132kv = 1.20  # 132 kV line: Us = 145 kV
```

```python
strip_132kv = max(d_add + d_el_132kv, strip_min)
```

```python
print(strip_132kv)
```

```
5.0
```

3.3 + 1.2 = 4.5 metres, which is less than five, and `max` returns the regulation's minimum, 5.0 metres. Even for a 132 kV line the margin from the regulation does not go beyond five metres.
:::

## Notes and sources

1. LineReach, bands file `config/distance_bands.csv`; to compare: <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
2. LineReach, the tool's specification `docs/SPEC.md`, the section on the calculation (the band rule); to compare: <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
3. Python Software Foundation, "The Python Tutorial", 4.1 if Statements. <https://docs.python.org/3/tutorial/controlflow.html#if-statements>
4. Python Software Foundation, "The Python Tutorial", 5.7 More on Conditions (chained comparisons, `and`, `or`, `not`, short-circuit evaluation). <https://docs.python.org/3/tutorial/datastructures.html#more-on-conditions>
5. Python Software Foundation, "The Python Language Reference", 6.10 Comparisons and 6.11 Boolean operations. <https://docs.python.org/3/reference/expressions.html#comparisons> ; <https://docs.python.org/3/reference/expressions.html#boolean-operations>
6. Python Software Foundation, "Built-in Constants" (`None`) and "Built-in Types", Boolean Type — `bool` ("bool is a subclass of int"). <https://docs.python.org/3/library/constants.html> ; <https://docs.python.org/3/library/stdtypes.html#boolean-type-bool>
7. PEP 8 — Style Guide for Python Code: Indentation; Programming Recommendations (comparison with `None` using `is`). <https://peps.python.org/pep-0008/#indentation> ; <https://peps.python.org/pep-0008/#programming-recommendations>
8. Real Decreto 223/2008, ITC-LAT 07: § 1.2, table 1; § 5.2, table 15 (for exercise 3). <https://www.boe.es/eli/es/rd/2008/02/15/223/con> ; checked against the text of the regulation in "Guía Técnica de Aplicación ITC-LAT 07", edition 2, 2019, pp. 2–3 and 49.
9. Encyclopaedia Britannica, "George Boole". <https://www.britannica.com/biography/George-Boole> ; Stanford Encyclopedia of Philosophy, "George Boole". <https://plato.stanford.edu/entries/boole/>
