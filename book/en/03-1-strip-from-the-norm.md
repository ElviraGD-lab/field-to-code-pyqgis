---
title: "Calculating the regulation's margin with our own code"
---

## Where we left off

We have the workspace `linereach_lena` with the QGIS project `linereach_lena.qgz` in the coordinate reference system ETRS89 / UTM zone 30N (EPSG:25830). The `data` and `output` folders are still empty. The `scripts` folder holds one file, the project script `02_02_project.py`: it asks the open project where it lies and which coordinate reference system it is in. Our QGIS is version 4.4, and the Python inside it is 3.12. We do not have a single calculation of our own yet.

The LineReach specification, however, already contains a decision on which the whole tool rests. We sort buildings into distance bands from the line, not by the safety strip that the Spanish regulation for overhead lines sets. This decision rests on one claim, recorded in assumption A1. The regulation requires a margin of 5 metres from the outermost conductor for all lines up to 220 kV and 6.1 metres for 400 kV lines. So the weakest and the most powerful line differ by only 1.1 metres, and that is less than the error with which the lines are drawn on the map. Until now these numbers have only been calculated on paper.

## What we want to know

We want to check this claim with our own code and, along the way, understand how Python calculates at all. The task is deliberately simple: there is no map and no layers in it, only a formula. But it shows the mechanism on which any program stands, and everything after this will rest on it.

The solution takes three steps, and the same step names will appear in every lesson of the book:

1. **Take the data** – the numbers from the regulation.
2. **Calculate** – we write the regulation's formula as code for three lines: 20, 220 and 400 kV.
3. **Check the result** – we compare the answer with a calculation by hand and with the regulation's table, and we compare the difference of 1.1 metres with the accuracy of the map of lines.

By the end of the lesson we will have the file `linereach_core.py`, which prints the three margins, `5.0`, `5.0` and `6.1`, and the difference between the 400 and 220 kV lines. It is the first piece of the tool itself. LineReach will have two parts. One works with the map: layers, geometry, distances. The other works with rules that need no map: numbers in, a number out. The regulation's formula is exactly of this kind. We call this second part the **core**, hence the name of the file.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to get it |
|---|---|---|---|---|
| Del – the electrical distance for each highest voltage of the network Us | RD 223/2008, ITC-LAT 07, § 5.2, table 15 | BOE consolidated text | not applicable | <https://www.boe.es/eli/es/rd/2008/02/15/223/con> |
| The addition of 3.3 m and the minimum of 5 m | same, § 5.12.2 | same | not applicable | same |
| The highest voltage of the network for each nominal voltage | same, § 1.2, table 1 | same | not applicable | same |

Nothing needs to be downloaded today. The regulation is open on the website of the BOE, Spain's official gazette [1], and we copy five numbers from it by hand.

What the regulation says. Buildings are not built in the strip beneath the conductors, widened on each side by Dadd + Del = 3.3 + Del metres, but by no less than 5 metres [1, § 5.12.2]. In our code this will be one line:

```python
strip_m = max(3.3 + d_el, 5.0)
```

- `strip_m` – the margin on one side of the outermost conductor, in metres;
- `d_el` – Del, the electrical distance: the smallest distance through the air at which a live conductor still does not discharge to an earthed object;
- `3.3` – Dadd, the addition for buildings: it keeps a person or an object at a building from ending up closer than Del;
- `max(…, 5.0)` – the way of writing "no less than 5 metres"; what it means and why it is `max` here we go through in detail below.

Del depends on the voltage of the line, but not on the voltage the line is named by (20, 220, 400 kV). The regulation takes the **highest voltage of the network** Us: a slightly higher value that the equipment is designed for. The pairs "nominal → highest" are given in table 1 of the regulation [1, § 1.2], and Del for each Us in table 15 [1, § 5.2]. We need three rows:

| Line | Us, kV | Del, m |
|---|---|---|
| 20 kV | 24 | 0.22 |
| 220 kV | 245 | 1.70 |
| 400 kV | 420 | 2.80 |

The numbers were checked against the text of the regulation reproduced in the ministry's guide: table 1 on pp. 2–3, table 15 on p. 49, § 5.12.2 on pp. 66–67 [2].

## The picture of the lesson: how Python reads a line

Before typing any code, we agree on what Python does with each line. This is the main idea of the lesson, and everything else follows from it.

Python always does the same thing:

1. It takes what has to be calculated and reduces it to **one value**.
2. If there is a name and the sign `=` on the left, it stores this value under that name.
3. If there is no name on the left and we are in the console, it shows the value.

Three kinds of things can be calculated, and they fit together like building blocks:

- **numbers** – `3.3`, `5.0`;
- **names** – in place of a name, Python puts the value stored under it;
- **functions** – small ready-made calculations: they are given values, and they return one value.

As a diagram:

```
line:    name  =  right side
                  |  numbers stay numbers
                  |  names are replaced by their values
                  |  functions are replaced by their answers
                  v
               ONE value  ->  stored under the name
```

Next we take each building block in turn, and each time we come back to this diagram. In the end the regulation's formula is put together from these same blocks, and the file from the formula.

## Building block 1. A value: Python as a calculator

We open **Plugins → Python Console**. This menu is the same on macOS, Windows and Linux. A panel with the prompt `>>>` appears at the bottom of the window: the console is waiting for a line. We type the sum for a 220 kV line the way we would write it on paper and press Enter:

```python
3.3 + 1.70
```

```
5.0
```

By the diagram: Python reduced the right side to one value, `5.0`. There was no name on the left, so it simply showed the result. The signs of operations are the familiar ones: `+`, `-`, `*` (multiplication), `/` (division).

One difference from paper: the decimal part is separated by a **point**. In Spain and in most of Europe a comma is written on paper, and Windows with Spanish regional settings shows a comma too. Python pays no attention to this: in code it is always a point, on any system. A comma also means something in Python, but something quite different; what it leads to is shown in "If something goes wrong".

Numbers in Python come in two kinds. We look at three answers:

```python
7 - 2
```

```
5
```

```python
10 / 4
```

```
2.5
```

```python
10 / 5
```

```
2.0
```

The first answer has no point; the second and third do. Python distinguishes **whole** numbers (integer, in Python `int`) and **fractional** ones (floating point, in Python `float`) [3]. Subtracting two whole numbers gives a whole number. Division `/` always gives a fractional number, even when it divides exactly: `10 / 5` is `2.0`, not `2`. When a whole number and a fractional one meet in one operation, the result is fractional too [3]:

```python
5 + 0.5
```

```
5.5
```

For an engineer, 5 and 5.0 metres are the same distance. For Python they are values of different kinds, and a little further on we will see where this shows up in our formula.

## Building block 2. A name: storing a value

The number `1.70` by itself says nothing: a month from now, seeing it in the code, we will not recall what it is. In the field we keep it simple: we give a point a name in the field book, for example PR1, and from then on we write PR1, not its coordinates. In Python it is the same:

```python
d_add = 3.3
```

```python
d_el = 1.70
```

By the diagram: the right side is a number, which is already one value. There is a name on the left, so Python stores the value under that name and shows nothing: we did not ask anything. Such a line is called an **assignment**, and the name under which a value is kept is called a **variable**. The sign `=` here is not the equality of mathematics but a command: "store the value on the right under the name on the left".

Now the names can be used in a calculation:

```python
d_add + d_el
```

```
5.0
```

By the diagram: Python replaced each name with its value, got `3.3 + 1.70`, reduced it to one value and showed `5.0`.

The most useful property of names shows up when we change the value under one of them. We store Del for a 400 kV line under the same name and repeat the same line:

```python
d_el = 2.80
```

```python
d_add + d_el
```

```
6.1
```

The calculation line stayed the same, but the answer is different, because the name `d_el` now holds a different value. Python has forgotten the old value 1.70: at any moment one name holds one value. This is the main reason names are needed: the calculation is written once, and the data under it can be changed.

The rules for names are short:

- a name consists of letters, digits and the underscore `_`;
- it does not start with a digit and contains no spaces;
- capital and small letters are different: `d_el` and `D_el` are two different names.

By the common Python convention, names are written in small letters, with words joined by an underscore [6]. We chose the names themselves so that the code reads like the regulation: `d_el` is Del, `d_add` is Dadd.

## Building block 3. A function: a ready-made calculation with a name

The regulation's formula needs an operation for which there is no sign: "of two numbers, take the larger". There is no "larger of two" key on the keyboard, but Python has a ready-made calculation for it – a **function**.

A function is like a tool in the Processing panel that we know from working with the mouse. The Buffer tool has a name, parameters that we fill in, and a result that it returns. A function has the same:

| Processing tool | Python function |
|---|---|
| tool name: Buffer | function name: `max` |
| parameters: input layer, distance | **arguments** in brackets: the values to work with |
| the Run button | round brackets `( )` – "do it now" |
| the result is a new layer | the **return value** – one value |

We see how it works:

```python
max(3.52, 5.0)
```

```
5.0
```

We read the line like this: "function `max`, here are two values, 3.52 and 5.0; return the largest". Arguments are separated by commas. The function returned `5.0`.

**What `max` does inside.** It goes through the arguments from left to right and keeps in mind the largest of those it has already seen. When the arguments run out, it returns that one. With three arguments it goes like this:

```python
max(2, 9, 4)
```

```
9
```

First 2 is kept in mind. Then 9 arrives: it is larger, so now 9 is kept in mind. Then 4: smaller, so 9 stays. The arguments have run out, and the function returns 9. `max` has a twin, the function `min`: it works the same way but keeps the smallest in mind.

```python
min(3.52, 5.0)
```

```
3.52
```

**Where these functions come from.** `max`, `min` and `print`, with which we print text, are **built-in** functions: they come with Python and are always available; they do not need to be written or imported [5]. There are not many of them, a few dozen, and everything simple is done with them.

**How to find out what a function needs.** If a function has nothing to work with without arguments, Python says so itself:

```python
max()
```

```
TypeError: max expected at least 1 argument, got 0
```

That is, `max` expected at least one argument and got none. Every built-in function also has help right in the console:

```python
help(max)
```

```
Help on built-in function max in module builtins:

max(...)
    max(iterable, *[, default=obj, key=func]) -> value
    max(arg1, arg2, *args, *[, key=func]) -> value

    With a single iterable argument, return its biggest item. The
    default keyword-only argument specifies an object to return if
    the provided iterable is empty.
    With two or more arguments, return the largest argument.
```

We need the last line: "With two or more arguments, return the largest argument": with two or more arguments, `max` returns the largest one. That is our case. The two lines after `max(...)` are a short notation for the same ways of calling it. The help always matches the version of Python that sits inside our QGIS.

**A function's answer is a value too.** This is the key to how functions fit into our diagram. Python replaces the function call with its answer, and from then on that answer can be treated like any value: shown, stored under a name, used in another calculation.

We take one more built-in function, `type`. It returns the kind of a value, its **type**:

```python
type(5)
```

```
<class 'int'>
```

```python
type(5.0)
```

```
<class 'float'>
```

With it we can see a feature of `max` that matters for us. The function does not recalculate the numbers; it returns **the very argument** that turned out larger, together with its type:

```python
max(3.52, 5)
```

```
5
```

```python
type(max(3.52, 5))
```

```
<class 'int'>
```

In the second line one call sits inside another. By the diagram, Python first replaces the inner call with its answer, `max(3.52, 5)` → `5`, and then carries out the outer one: `type(5)` → `int`. Since five was written without a point, `max` returned a whole number. For a margin in metres this is wrong: for a 400 kV line the margin will be 6.1, and all margins should be of the same kind. So we always write the minimum with a point: `5.0`.

**Without brackets a function does not run.** If we write just the name, Python shows the function itself, not its answer:

```python
max
```

```
<built-in function max>
```

It is like selecting a tool in the Processing panel without pressing Run: the tool is there, the result is not.

## Putting the regulation's formula together

Now we have all three building blocks. We translate the words of the regulation into the language of code.

The regulation says: "3.3 + Del, with a minimum of 5 metres". The word "minimum" tempts us to write `min`, but we see what that gives for a 20 kV line:

```python
min(3.3 + 0.22, 5.0)
```

```
3.52
```

The margin came out less than five metres, and the regulation explicitly forbids a margin of less than five. The error is not in Python but in translating the words: "a minimum of 5 metres" means "no less than 5 metres". If the formula gave more than five, we keep the formula; if less, we take five. That is, of the two numbers – the formula and five – always the **larger**. That is `max`.

We write the formula with names and follow how Python calculates it. Let `d_add` hold 3.3 and `d_el` hold 2.80 (a 400 kV line):

```python
strip_m = max(d_add + d_el, 5.0)
```

```python
strip_m
```

```
6.1
```

Python carried out the first line in four moves, following our diagram:

| Move | What Python sees | What it did |
|---|---|---|
| 1 | `max(d_add + d_el, 5.0)` | replaced the names with values |
| 2 | `max(3.3 + 2.80, 5.0)` | calculated the sum |
| 3 | `max(6.1, 5.0)` | ran the function, which returned the larger |
| 4 | `6.1` | stored it under the name `strip_m` |

Nothing appeared on the screen at any move: there was a name on the left. So with the second line we asked for the name, and the console showed `6.1`.

The same line for a 20 kV line:

```python
d_el = 0.22
```

```python
max(d_add + d_el, 5.0)
```

```
5.0
```

The sum 3.52 is less than five, and `max` returned `5.0`. The formula works in both cases: when the regulation hits the minimum and when the formula exceeds it.

## From the console to a file

In the console we checked each building block, but it has two drawbacks. It remembers nothing after QGIS is closed. And one name holds one value: to calculate three lines we overwrote `d_el` and lost the previous number. A tool needs all three margins to exist at the same time and the calculation to be repeatable on any day. So we write a file.

A file of code (called a **script**) is the same lines we typed in the console, only written down in advance. Python carries them out **from top to bottom**, each by the same diagram: reduce the right side to one value, store it under the name. There are two differences from the console, and both follow from the fact that a file runs by itself, without us:

1. If a line uses a name, that name must appear **above** it: Python reads the file from top to bottom and does not know names it has not yet met.
2. The file shows nothing by itself. The console showed values because it was waiting for our question; nobody asks a file anything. To see a result, we need the function `print`: Python prints its argument in the console.

**Where the file goes.** On the Python Console panel we press the **Show Editor** button: the editor opens to the right of the console. We create a new file and save it straight away in the `scripts` folder of the workspace under the name `linereach_core.py`:

```
macOS:    /Users/<user>/linereach_lena/scripts/linereach_core.py
Windows:  C:\Users\<user>\linereach_lena\scripts\linereach_core.py
Linux:    /home/<user>/linereach_lena/scripts/linereach_core.py
```

On Windows and Linux we have not checked this path ourselves; it is as given in the systems' documentation.

We agree on the name right away. The file `linereach_core.py` is a script, like the project script, but its role is different. The project script was a one-off question to the QGIS project, and for such one-off scripts we still create a separate file in `scripts` with the lesson number at the start of its name. `linereach_core.py`, however, is the beginning of the tool itself: from now on we will not create new files but extend and rebuild this one. That is why its name has no lesson number. We call this file the **core** until the end of the book.

We build the file following our three steps.

**Step "Take the data".** We need three lines at the same time, so each has its own Del under its own name. Next to each number we write where it comes from: a number without a source cannot be checked a year from now. Everything after the sign `#` is a **comment**: Python skips it; it is written for people. We write the comments, like all the code, in English.

```python
# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV
```

We gave the minimum a name too, `strip_min`: then no "bare" numbers whose meaning has to be recalled are left in the formula.

**Step "Calculate".** The same formula as in the console, three times: for each line with its own Del. The result of each goes under its own name: instead of a single `strip_m` there are now `strip_20kv`, `strip_220kv` and `strip_400kv`. We no longer repeat the metres in these names: the units will be written once, in the header of the file.

```python
# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)
```

Each line is calculated in the same four moves: names → values, the sum, `max`, storing. All the names on the right have already appeared above, in the step "Take the data", so Python knows them.

**Step "Check the result".** We print the three margins and the difference between the most powerful line and the 220 kV line, which is what all this was for.

```python
# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
```

At the top of the file we add a header: what this file is, which units the distances are in and where the numbers come from. The whole file:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
```

We save the file: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux (on those systems from the documentation; we have not tested it). We run it with the **Run Script** button in the editor. In the console:

```
5.0
5.0
6.1
1.0999999999999996
```

Before the answer the console shows one more long service line starting with `exec(`: this is how QGIS runs our file. It does not affect the answer.

## Why the difference is 1.0999999999999996

The margins 5.0 and 6.1 are correct, but the difference came out as `1.0999999999999996` instead of 1.1. The reason is how a computer stores fractional numbers: in binary, and most decimal fractions cannot be written exactly in binary (just as 1/3 in decimal is 0.333… without end). Instead of 6.1, the memory holds the nearest binary fraction, and when we subtract, this tiny discrepancy shows up in the sixteenth digit [4]. It is a property of `float` numbers themselves, not an error in the regulation or in the code.

Hence a rule for the whole tool: **we round what we show, not what we calculate**. The built-in function `round` with two arguments – a number and the number of digits after the point – returns the rounded value [5]. Inside the calculation the number stays complete: if we rounded at every step, the rounding errors would start to add up. So we leave the line with the difference as it is, and at the end of the file, in the step "Check the result", we add one more print line:

```python
print(round(strip_400kv - strip_220kv, 2))
```

The whole file is now:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))
```

We save the file and run it once more with the **Run Script** button:

```
5.0
5.0
6.1
1.0999999999999996
1.1
```

The fourth line is the difference as Python stores it. The fifth is the same difference rounded to two digits after the point: `round(…, 2)` gave `1.1`.

## Checking the result a second way

We calculate the same thing by hand:

- 20 kV: 3.3 + 0.22 = 3.52; less than 5, so the margin is 5 metres;
- 220 kV: 3.3 + 1.70 = 5.00; exactly 5 metres;
- 400 kV: 3.3 + 2.80 = 6.10; more than 5, so 6.1 metres.

The calculation by hand agrees with the code. But assumption A1 says 5 metres for **all** lines up to 220 kV, and we calculated three. There is no need to check every row; it is enough to look at how table 15 is built: Del in it grows with the voltage, from 0.08 m at Us = 3.6 kV to 1.70 m at Us = 245 kV [2, p. 49]. So for any line up to 220 kV, Del is no more than 1.70, the sum 3.3 + Del is no more than 5.0, and `max` always picks five. The 220 kV line is the hardest case, and since it gave exactly 5.0, all lines below it give 5.0 too.

What remains is to compare the difference with the accuracy of the map. According to the specification of the BTN database of the IGN, the root mean square positional error of clearly identifiable points is 3 metres, and the maximum is 5 metres [7]; for lines it is probably larger. The difference under the regulation between 220 and 400 kV lines, 1.1 metres, is almost three times smaller than the mean error even for clearly identifiable points, and for lines the error is probably larger still. The claim in assumption A1 has been checked by our code, and the decision to sort buildings into distance bands rests on numbers.

## Did you know

`round` without a second argument rounds to a whole number, but not the way we were taught at school. When a number is exactly halfway, Python chooses the **even** one [5]:

```python
print(round(0.5), round(1.5), round(2.5), round(3.5))
```

```
0 2 2 4
```

`print` takes several values separated by commas and prints them on one line with a space between them. The point of rounding to even is that this way the rounding errors in a large sum cancel each other out. 0.5 + 1.5 + 2.5 + 3.5 = 8; rounding to even gives 0 + 2 + 2 + 4 = 8, while "half always up" would give 1 + 2 + 3 + 4 = 10.

## Programmer's secrets

**`help` instead of searching the internet.** `help(max)`, `help(round)` give the help for the version of Python that sits inside our QGIS. It is easiest to read from the end: that is usually where one sentence says what the function returns.

**The source next to the number.** The comment `# section 5.12.2` takes a second to write and later saves an hour, when someone (for example, we ourselves, half a year from now) asks where 2.80 came from.

**Units once, at the top of the file.** The line `# All distances are in metres.` seems unnecessary while the project has only metres. But a common error in engineering calculations is metres added to kilometres, or degrees taken for metres.

## New terms

| Term | What it is in plain words |
|---|---|
| value | what a program works with; Python reduces any line to one value |
| `int` | a whole number, without a point |
| `float` | a fractional number; it is stored in binary, so most decimal fractions in it are approximate |
| type | the kind of a value: `int`, `float` and others; the function `type` returns it |
| variable | a name under which a value is kept; at any moment it holds one value |
| assignment | the line `name = value`: "store the value on the right under the name on the left" |
| function | a ready-made calculation with a name: it takes arguments in brackets and returns one value |
| argument | a value we pass to a function in brackets; arguments are separated by commas |
| return value | the function's answer; Python puts it in place of the call |
| built-in function | a function that Python always has: `print`, `max`, `min`, `type`, `round`, `help` |
| comment | text after `#`; Python skips it |
| script | a file of code; Python carries out its lines from top to bottom |
| highest voltage of the network, Us | the voltage by which the regulation chooses Del; slightly higher than the nominal one |
| core | the part of LineReach with the rules and calculations that need no map, in plain Python |

## If something goes wrong

We read an error message from the **last line**: it holds the type of error and the explanation. If the error came from a file, above it stand the line number (`line 4`) and the line itself, with `^^^` marks under the place where Python stumbled. Line numbers are shown on the left in the editor. All the messages below are real, from Python 3.12 inside QGIS 4.4.

**A typo in a name.** Capital and small letters are different, so `d_el_20Kv` is an unknown name for Python:

```
NameError: name 'd_el_20Kv' is not defined. Did you mean: 'd_el_20kv'?
```

Python itself suggests a similar name. The same error happens if the assignment line was put below the line that uses the name: the file is read from top to bottom.

**A comma instead of a point.** `d_add = 3,3` gives no error, and that is what makes it treacherous: the comma separates values, and the name ends up holding a pair of numbers `(3, 3)`. The error appears later, in the formula:

```
TypeError: can only concatenate tuple (not "float") to tuple
```

`tuple` is such a pair (in general, a set of values separated by commas). If the error points to the line with the formula and the formula looks right, we check the lines where the numbers got their values.

**A space at the start of a line.** An extra space before `strip_min = 5.0`:

```
IndentationError: unexpected indent
```

An indent at the start of a line means something in Python, so a line cannot just be shifted. We remove the space.

**A formula to the left of the sign `=`.** `3.3 + 0.22 = strip_20kv`:

```
SyntaxError: cannot assign to expression here. Maybe you meant '==' instead of '='?
```

The name is always on the left, the value on the right: "under this name, store this".

**A name that starts with a digit.** `400kv = 2.80`:

```
SyntaxError: invalid decimal literal
```

Python saw digits and decided that a number was starting. Digits are allowed in a name, but not at the start: `d_el_400kv`.

**A forgotten comma between arguments.** `max(3.3 + 0.22 5.0)`:

```
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

**A function without arguments.** `max()`:

```
TypeError: max expected at least 1 argument, got 0
```

**Forgotten brackets.** If `<built-in function max>` was printed instead of a number, somewhere there is a function name without brackets: the function was shown, not run.

## Your data

Take the lines of your own municipality. Their voltage is usually recorded on the OpenStreetMap map in the tag `voltage`, in volts: a 132 kV line is recorded as `132000`. In table 1 of the regulation find the highest voltage of the network [1, § 1.2], and in table 15, Del [1, § 5.2]. The regulation marks the main network voltages in Spain as preferred: 20, 66, 132, 220 and 400 kV, with Us of 24; 72.5; 145; 245 and 420 kV [2, pp. 2–3].

Add one line to each step of the file: Del under its own name in "Take the data", the formula in "Calculate", `print` in "Check the result". For all lines with Us up to 245 kV the result should be `5.0`, and for 400 kV, `6.1`. If something else comes out, check that Del was taken from the Del column and not from the neighbouring Dpp (the distance between the conductors of the line itself), and that the number has a point, not a comma.

## Three questions to think about

1. In which moves does Python carry out the line `strip_220kv = max(d_add + d_el_220kv, strip_min)`, and why does nothing appear on the screen after it?

:::{dropdown} Answer
First it replaces the names with values: `max(3.3 + 1.70, 5.0)`. Then it calculates the sum: `max(5.0, 5.0)`. Then it runs the function, which returns the larger: `5.0`. In the last move it stores the value under the name `strip_220kv`. Nothing is on the screen because there is a name on the left: Python stored the value rather than showing it. To see it, we need `print` (in a file) or to ask for the name (in the console).
:::

2. The regulation says "with a minimum of 5 metres", while the code has `max`. Why not `min`?

:::{dropdown} Answer
"A minimum of 5 metres" means "no less than 5 metres": of the formula and five, the larger always remains. `max` goes through the arguments and returns the largest, `min` the smallest. With `min`, a 20 kV line came out at 3.52 m, a margin smaller than the regulation allows.
:::

3. In the console we managed with one name, `d_el`, and changed the value under it. Why does each line have its own name in the file: `d_el_20kv`, `d_el_220kv`, `d_el_400kv`?

:::{dropdown} Answer
One name holds one value at any moment; a new assignment wipes out the old one. In the console we calculated the lines one after another and looked at each answer straight away. In the file all three margins have to exist at the same time so that they can be printed and compared, so each Del and each margin has its own name.
:::

## Three exercises

1. Asturias has many 132 kV lines. Add such a line to `linereach_core.py` (Us = 145 kV, Del from table 15 is 1.20 m), calculate its margin and print it.

:::{dropdown} Answer
One line in each step of the file:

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

3.3 + 1.20 = 4.5, less than five, so the margin is 5 metres, as for all lines up to 220 kV. If `print(strip_132kv)` is put above the line that calculates `strip_132kv`, the result is a `NameError`: the file is read from top to bottom.
:::

2. Find out the QGIS version in the console, but instead of just showing it, store it under the name `qgis_version` and print it.

:::{dropdown} Answer
```python
qgis_version = Qgis.version()
```

```python
print(qgis_version)
```

```
4.4.0-Auckland
```

`Qgis` is the object of QGIS itself, with general information about the program. `version()` is its function that returns the version number; the brackets mean "do it". By the diagram of the lesson: Python replaces the call with its answer and stores it under the name `qgis_version`. That is why the first line shows nothing and the second prints.
:::

3. Open the project `linereach_lena.qgz`, store the code of the project's coordinate reference system under the name `project_crs`, then print it.

:::{dropdown} Answer
```python
project_crs = QgsProject.instance().crs().authid()
```

```python
print(project_crs)
```

```
EPSG:25830
```

We read the chain from left to right along the dots, and each move is a function whose answer is passed on. `QgsProject` is the QGIS project (Qgs means "part of QGIS"). `instance()` returns the project that is open now. On it, `crs()` returns the coordinate reference system. On that, `authid()` returns the code in the EPSG registry. Python stores the last answer under the name `project_crs`.
:::

## Notes and sources

1. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 "Líneas aéreas con conductores desnudos": § 1.2, table 1; § 5.2, table 15; § 5.12.2. BOE-A-2008-5269, consolidated text. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (accessed 03.12.2026).
2. Ministerio de Industria, "Guía Técnica de Aplicación ITC-LAT 07", edition 2, April 2019: the text of the regulation with explanations. Table 1 on pp. 2–3, table 15 on p. 49, § 5.12.2 on pp. 66–67. <https://industria.gob.es/Calidad-Industrial/seguridadindustrial/instalacionesindustriales/lineas-alta-tension/Paginas/lineas-alta-tension.aspx> (numbers checked 04.12.2026).
3. Python Software Foundation, "The Python Tutorial", 3.1.1 Numbers. <https://docs.python.org/3/tutorial/introduction.html#numbers>
4. Python Software Foundation, "The Python Tutorial", 15. Floating-Point Arithmetic: Issues and Limitations. <https://docs.python.org/3/tutorial/floatingpoint.html>
5. Python Software Foundation, "Built-in Functions": `max`, `min`, `round`, `type`, `print`, `help`. <https://docs.python.org/3/library/functions.html>
6. PEP 8 — Style Guide for Python Code, "Naming Conventions". <https://peps.python.org/pep-0008/#naming-conventions>
7. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones", § 4.1. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026).
