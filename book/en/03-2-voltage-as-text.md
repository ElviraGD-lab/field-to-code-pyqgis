---
title: "In OpenStreetMap the voltage is written as text"
---

## Where we left off

The `scripts` folder of the workspace `linereach_lena` holds the file `linereach_core.py` – the start of the LineReach core, the part of the tool where the rules that need no map live. The file is divided into three steps: "Take the data", "Calculate", "Check the result". At the moment it calculates, under the ITC-LAT 07 regulation, the margin from the outermost conductor for 20, 220 and 400 kV lines and prints the three margins, `5.0`, `5.0` and `6.1`, followed by the difference between the 400 and 220 kV lines: first as Python stores it, then rounded to `1.1`. The claim in assumption A1 has been checked: under the regulation, the most powerful line differs from a 220 kV line by only 1.1 metres.

Everything the file knows we wrote into it by hand: numbers from the regulation's table. But in the tool the lines will come from open data, and their first source is the OpenStreetMap map. There every line has its voltage recorded in the tag `voltage`, and it is recorded not as a number but as text.

## What we want to know

The tool needs the voltage to say which line the buildings stand next to: a 400 kV line on powerful towers or a 12 kV distribution line running through a village. These are different networks and different companies. So from the OSM tag we have to get a number in kilovolts.

The difficulty is that the tag may hold more than one voltage. One line in Lena has `30000;12000` recorded: two circuits of different voltage hang on the same towers. Today we learn to turn such a record into the number 30.0 kV, and along the way we see how Python works with text.

The steps are the same as throughout the book:

1. **Take the data** – the `voltage` tag of a real line from OpenStreetMap.
2. **Calculate** – we turn the text of the tag into a voltage in kilovolts.
3. **Check the result** – we compare the answer with the tag itself and with the OpenStreetMap tagging rule.

The new code again belongs to the core: text in, a number out, no map needed. By the end of the lesson `linereach_core.py` will print two more lines: the list of pieces of the tag `['30000', '12000']` and the result `voltage tag 30000;12000 -> 30.0 kV`.

## Data for this lesson

| What | Source | Version | Coordinate reference system | Where to look |
|---|---|---|---|---|
| The `voltage` tag of four lines in Lena | OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0) | as of 04.12.2026 | not applicable | the lines' pages on openstreetmap.org, addresses below |
| The rule for writing the `voltage` tag | OpenStreetMap Wiki, Key:voltage | as of 04.12.2026 | not applicable | <https://wiki.openstreetmap.org/wiki/Key:voltage> |

Every line in OpenStreetMap is a **way**: a polyline with a number and a set of tags, that is, "key = value" pairs. Every line has its own page. Its address consists of the address of the site, the word way and the number of the line, separated by slashes. For example, line 1071447457 opens at <https://www.openstreetmap.org/way/1071447457> . A **Tags** table appears on the left of the page. Any browser will do; on macOS, Windows and Linux the page is the same. We opened four lines in Lena:

| Line number (way) | `voltage` tag | What it is |
|---|---|---|
| 192643724 | `"400000"` | 400 kV line, operator Red Eléctrica de España |
| 190088587 | `"132000"` | 132 kV line |
| 1071447457 | `"30000;12000"` | two circuits on the same towers, 30 and 12 kV |
| 189699061 | no tag | voltage not recorded |

We put the quotation marks in the table ourselves: this is how Python writes a value to show that it is text. On the OpenStreetMap page the tag value is shown without quotation marks, but there too it is text, not a number. The values were taken on 04.12.2026 [1]. The map is edited every day, so a month from now these lines may have something else recorded.

The rule for writing the tag is given in the OpenStreetMap wiki [2]. The voltage is written in volts, without units and without a thousands separator: a 15 kV line is written as `"15000"`. If there are several voltages, they are separated by semicolons, **the highest first**: `"275000;132000"`.

## The picture of the lesson: from text to number

The main idea of the lesson is simple. **Text is a value too**, just like a number: it can be stored under a name, passed to a function, received as an answer. But it is a value of a different kind, and Python cannot calculate with it as with a number. So the whole work of the lesson is a chain of transformations. Each link in the chain is a function or a sign that takes one value and returns a new one:

```
"30000;12000"  --split(";")-->  ["30000", "12000"]  --[0]-->  "30000"  --int()-->  30000  --/ 1000-->  30.0
    text                          list of texts                 text              whole number        kV
```

The diagram has five values and four transitions between them. We take each new idea in turn: text, turning text into a number, the method `split`, a list and its numbers. At the end we put the chain together in one line of code and follow how Python carries it out. The rule we already work by still holds: Python reduces every line to one value and, if there is a name on the left, stores the value under it.

## Building block 1. Text is a value too

We open **Plugins → Python Console** and store the tag of the line under a name:

```python
voltage_tag = "30000;12000"
```

The quotation marks tell Python: "this is text, take it as it is, character by character". Without quotation marks Python would try to understand what is written as code. We ask what is stored under the name, and what type it is:

```python
voltage_tag
```

```
'30000;12000'
```

```python
type(voltage_tag)
```

```
<class 'str'>
```

The console showed the value in quotation marks: this is how it tells text from a number. The type is called `str`, from string – "a string of characters" [3]. We compare it with a number:

```python
type(30000)
```

```
<class 'int'>
```

To the eye, `"30000"` and `30000` are the same, but for Python they are values of different types, and they behave differently. This is easiest to see with the sign `+`:

```python
30000 + 12000
```

```
42000
```

```python
"30000" + "12000"
```

```
'3000012000'
```

Plus adds numbers. Texts it **joins**: it attaches the second to the end of the first. This is not an error but a different operation for a different type. And if we mix text and a number, Python refuses:

```python
"30000" + 1
```

```
TypeError: can only concatenate str (not "int") to str
```

That is: only text can be joined to text, not a whole number. Python does not guess what we meant, adding or joining. So before calculating, the text has to be explicitly turned into a number.

## Building block 2. From text to number: `int`

For this there is the built-in function `int`. Its name is the same as the name of the type of whole numbers, and this is no accident: the function takes a value and returns it turned into a whole number [5].

```python
int("30000")
```

```
30000
```

```python
type(int("30000"))
```

```
<class 'int'>
```

By our rule, Python replaced the call `int("30000")` with its answer, the number `30000`, and `type` named the type of that answer. Now we can calculate with it:

```python
int("30000") + 1
```

```
30001
```

`int` can only turn text that as a whole looks like a whole number: digits, with spaces allowed at the edges. We try giving it the whole tag:

```python
int("30000;12000")
```

```
ValueError: invalid literal for int() with base 10: '30000;12000'
```

That is: an invalid record for `int()` in the decimal system. A semicolon is not a digit, and the function does not know what to do with it. So the tag first has to be **cut** into pieces, each holding one number.

## Building block 3. A method: a function that belongs to a value

Cutting text at a separator is what `split` does. It is written differently from the functions we have used so far:

```python
voltage_tag.split(";")
```

```
['30000', '12000']
```

First the name of the value, then a dot, then the name of the action and brackets. Such an action is called a **method**. A method is the same as a function (it takes arguments and returns one value), only it belongs to a particular type of value. In QGIS this is familiar: if we right-click a layer, actions appear that only layers have: **Export**, **Properties…**, **Open Attribute Table**. Text also has its own set of actions, and `split` is one of them. The dot reads as "on this value, do this action".

In the brackets is the argument `";"` – the text of the separator at which to cut. The help confirms what the method does:

```python
help(str.split)
```

```
Help on method_descriptor:

split(self, /, sep=None, maxsplit=-1) unbound builtins.str method
    Return a list of the substrings in the string, using sep as the separator string.

      sep
        The separator used to split the string.
    ...
```

The first line of the description: return a list of the pieces of the text, cut at the separator sep. `sep` (separator) is our `";"`. `str.split` means "the method split of the type str".

An important thing that is easy to miss: **a method does not change the original text**; it returns a new value. We check:

```python
voltage_parts = voltage_tag.split(";")
```

```python
voltage_tag
```

```
'30000;12000'
```

The tag stayed as it was. The result of `split` is not written anywhere by itself: if we do not store it under a name, it is lost. So we stored it under a new name, `voltage_parts`. This is also what kept the original tag for us: in a report we can always show what was in the data and what came out after parsing.

## Building block 4. A list and the number in it

The answer of `split` looks new:

```python
voltage_parts
```

```
['30000', '12000']
```

```python
type(voltage_parts)
```

```
<class 'list'>
```

It is a **list** (`list`): several values in order, in square brackets, separated by commas [4]. Each piece is still text: the quotation marks around `'30000'` show it. By cutting the text we got several texts, not numbers.

To take one piece from a list, a number in square brackets is put after the name of the list:

```python
voltage_parts[0]
```

```
'30000'
```

```python
voltage_parts[1]
```

```
'12000'
```

The first piece has the number 0, the second 1. This is easy to keep straight once we see that the number means not "which one in the count" but "how many steps from the start". The first element stands right at the start; from the start to it there are zero steps. To the second there is one step. It is the same in surveying: chainage 0 is the start of the route, not the first station after the start. If we ask for a number that is not there, Python says so directly:

```python
voltage_parts[2]
```

```
IndexError: list index out of range
```

That is: the number is outside the range of the list; it has two elements, numbered 0 and 1.

We need the first piece, `voltage_parts[0]`. By the OpenStreetMap rule the higher of the voltages is written first [2]. That is the one we take as the voltage of the line: in the regulation's table Del grows with the voltage [7], so the circuit with the higher voltage also needs the larger distance through the air.

## Putting the chain together

Now all the links are there. We write the chain in one line and follow how Python carries it out:

```python
voltage_kv = int(voltage_parts[0]) / 1000
```

```python
voltage_kv
```

```
30.0
```

| Move | What Python sees | What it did |
|---|---|---|
| 1 | `int(voltage_parts[0]) / 1000` | replaced the name with the list: `['30000', '12000']` |
| 2 | `int(['30000', '12000'][0]) / 1000` | took the element numbered 0: the text `'30000'` |
| 3 | `int('30000') / 1000` | ran the function `int`: the number `30000` |
| 4 | `30000 / 1000` | divided; division always gives a fractional number: `30.0` |
| 5 | `30.0` | stored it under the name `voltage_kv` |

The order of the moves is set by the brackets: first what is inside is carried out, then what is outside. Just as in the regulation's formula, where the sum inside `max` was calculated before the function itself.

Why is the answer fractional, `30.0`, and not the whole number `30`? A voltage is not always a multiple of a thousand volts: by the tagging rule a 13.2 kV line is written as `"13200"`. Division `/` in Python always gives a fractional number, so the decimal part is not lost:

```python
int("13200") / 1000
```

```
13.2
```

## Building block 5. Showing a number together with text: the f-string

What remains is to show the result in a readable way: with units and with the original tag. Text cannot be joined to a number with the sign `+`; we have already seen that:

```python
"voltage: " + voltage_kv
```

```
TypeError: can only concatenate str (not "float") to str
```

We could first turn the number into text with the function `str` (its name is also the same as the name of the type) and then join them. But when there are several values in a line, such code quickly becomes unreadable. For this Python has the **f-string** [6]: the letter `f` is put before the quotation marks, and inside the text, in curly brackets, go the names whose values are to be inserted:

```python
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

```
voltage tag 30000;12000 -> 30.0 kV
```

The letter `f` stands for formatted. Python goes through the text and replaces each place `{…}` with the value of what is inside the brackets, turned into text. Everything else stays as written. By our main rule, an f-string too reduces to one value, a text. `print` receives this text and prints it.

## Into the file

We add the new code to `linereach_core.py`, each line in its own step.

**Take the data.** The tag of the line is text in quotation marks. Next to it, a comment: where it comes from and what line it is. In the header of the file we add which units the voltage is in in OSM and whose data these are: the OpenStreetMap licence requires attribution.

We replace the second line of the header and add the fifth:

```python
# All distances are in metres; voltages in OpenStreetMap are in volts.
```

```python
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
```

```python
voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line
```

**Calculate.** Two lines of the chain: cut, then take the first piece, turn it into a number and convert it to kilovolts.

```python
voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV
```

**Check the result.** We print the list of pieces (to see the intermediate step) and the result with the original tag.

```python
print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

The whole file:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))

print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

We save it (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux; on those systems from the documentation, we have not tested it) and run it with the **Run Script** button:

```
5.0
5.0
6.1
1.0999999999999996
1.1
['30000', '12000']
voltage tag 30000;12000 -> 30.0 kV
```

The first five lines are the earlier margin calculation; the last two are the new one.

## Checking the result a second way

We open the line's page <https://www.openstreetmap.org/way/1071447457> and look at the **Tags** table. It has `voltage = 30000;12000`, and next to it two more tags: `circuits = 2` (two circuits) and `cables = 6` (six conductors). 30,000 volts is 30 kilovolts, and the code gave 30.0. By the OpenStreetMap rule the highest voltage comes first [2], and here the rule is kept: 30,000 is greater than 12,000.

But we rely on this rule. If a mapper wrote the voltages in a different order, the code will take the lower one. While we are parsing one line and can see its tag with our own eyes, we have checked the order ourselves. This assumption stays with us: it is written in the comment on the line of code (`first = highest`).

And one more honest limitation. Line 189699061 has no `voltage` tag at all. There is nothing to parse: the voltage of such a line cannot be learnt from OpenStreetMap. The distance calculation does not suffer from this: our distance bands do not depend on voltage. That is why the decision to sort buildings into distance bands, and not by the regulation's safety strip, is useful here too.

## Did you know

The tag `30000;12000` looks strange until we look at the neighbouring tags of the same line: `circuits = 2`, `cables = 6`. These are two independent three-phase circuits on the same towers, three conductors each, and they run at different voltages, 30 and 12 kV. For our tool it means that a building under such a line stands next to two circuits at once. Which of them feeds it, and whether either does, the map cannot tell: the tool only speaks about what is near.

## Programmer's secrets

**Checking a chain link by link.** If a long line like `int(voltage_parts[0]) / 1000` gives an error or a strange answer, we type its parts in the console one by one, from the inside out: `voltage_parts`, then `voltage_parts[0]`, then `int(voltage_parts[0])`. The error is at the link where the answer is first not what we expected.

**`help` works for methods too.** Help on a method is asked for through the name of the type: `help(str.split)`. The list of all the methods of text is shown by `help(str)`; it is long, but it is easy to find what we need in it by name.

**Keeping the source data intact.** We stored the result of `split` under a new name and left the tag as it was. Then at any moment we can see both what came from the data and what came out of it. For a check report this matters.

## New terms

| Term | What it is in plain words |
|---|---|
| string, `str` | a text value in quotation marks; Python keeps it character by character and does not calculate with it as with a number |
| concatenation | `+` for texts: the second text is attached to the end of the first |
| type conversion | the functions `int`, `float`, `str` return the same value as another type |
| method | a function that belongs to a type of value; written with a dot: `value.method(arguments)` |
| `split` | a method of text: cuts the text at a separator and returns a list of pieces |
| separator | the text at which `split` cuts; in the OSM tag it is `;` |
| list, `list` | several values in order, in square brackets |
| index | the number in square brackets after a list; counted from 0 – "how many steps from the start" |
| f-string | text with `f` before the quotation marks; the value is inserted in place of `{name}` |
| way | a polyline in OpenStreetMap with a number and tags |
| tag | a "key = value" pair on an OSM object: `voltage = 30000;12000` |

## If something goes wrong

All the messages below are real, from Python 3.12 inside QGIS 4.4. We read them from the last line.

**Text with a separator given to `int` whole:**

```
ValueError: invalid literal for int() with base 10: '30000;12000'
```

In quotation marks at the end of the message stands the very text that could not be turned into a number. First `split`, then `int` for one piece.

**Empty text.** If the data has a voltage, but it is empty:

```
ValueError: invalid literal for int() with base 10: ''
```

Two quotation marks with nothing between them are empty text. There is nothing to turn into a number.

**Text and a number with `+`:**

```
TypeError: can only concatenate str (not "float") to str
```

To show a number inside text, we use an f-string.

**A number that is not in the list:**

```
IndexError: list index out of range
```

The numbers are counted from 0: a list of two pieces has only `[0]` and `[1]`.

**A forgotten closing quotation mark.** `voltage_tag = "30000;12000` with no quotation mark at the end:

```
SyntaxError: unterminated string literal (detected at line 1)
```

That is, an unclosed text. Python read the line to the end and did not find where the text ends. The same for an f-string:

```
SyntaxError: unterminated f-string literal (detected at line 1)
```

**Forgotten quotation marks around the tag** – a silent error, and therefore a dangerous one. The line `voltage_tag = 30000;12000` gives no message, because a semicolon in Python separates two commands on one line. In a file, Python carries out `voltage_tag = 30000`, then simply evaluates `12000` and throws it away. The name ends up holding the number 30,000, and the second voltage is silently lost. If we take the tag from the data rather than typing it by hand, this does not threaten us, but when typing by hand the quotation marks are a must.

**The wrong separator.** `voltage_tag.split(",")` gives no error either:

```
['30000;12000']
```

There is no comma in the tag, so there is nothing to cut, and the list consists of one piece – the whole tag. The error surfaces later, at `int`. If after `split` the list has one element and we expected two, we check the separator.

## Your data

On <https://www.openstreetmap.org> find a line in your own municipality: zoom in on a power line, switch on the data layer (the layers icon on the right, **Map Data**) and click the line. The way number is in the heading on the left, and the `voltage` tag in the **Tags** table. Put this tag into `voltage_tag` in your file and run it. For one voltage the list will have one piece, and `[0]` takes it. For two, the highest comes first, if the mapper kept to the rule. If the line has no `voltage` tag, there is nothing to parse: such lines stay without a voltage in the tool.

## Three questions to think about

1. Why does `int("30000")` work while `int("30000;12000")` gives an error, although in both cases we pass text?

:::{dropdown} Answer
`int` turns into a whole number only text that as a whole looks like a whole number. `"30000"` has only digits. `"30000;12000"` has a semicolon, which is not a digit, and `int` does not know what to do with it: whether these are two numbers, or one with an error. So we first cut the text into pieces with `split` and give `int` one piece.
:::

2. After `voltage_tag.split(";")` the name `voltage_tag` still holds `'30000;12000'`. Why, and what does this mean for our code?

:::{dropdown} Answer
A method does not change the value on which it was called; it returns a new value. If this new result is not put anywhere, it is lost. So we store it under a new name, `voltage_parts`, and the original tag stays untouched, and the report always shows what was in the data.
:::

3. Why does the first piece of the list have the number 0 and not 1?

:::{dropdown} Answer
The number in a list means not "which one in the count" but "how many steps from the start". The first element stands right at the start, zero steps away; the second is one step away. Just as chainage 0 is the start of the route.
:::

## Three exercises

1. Line 190088587 in Lena has the tag `voltage = 132000`. Get its voltage in kilovolts with the same code and print the line `voltage tag 132000 -> 132.0 kV`.

:::{dropdown} Answer
We change only the data; the calculation stays the same. In the console, one line at a time:

```python
voltage_tag = "132000"  # OSM way 190088587, Lena
```

```python
voltage_parts = voltage_tag.split(";")
```

```python
voltage_kv = int(voltage_parts[0]) / 1000
```

```python
print(voltage_parts)
```

```
['132000']
```

```python
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

```
voltage tag 132000 -> 132.0 kV
```

There is no semicolon in the tag, so `split` returns a list of one piece – the whole text. `[0]` takes it. One and the same chain works for one voltage and for two, and that is its main strength.
:::

2. For the 30 kV line from this lesson, calculate the margin from the outermost conductor under the regulation. By table 1 of the regulation, a 30 kV network has the highest voltage Us = 36 kV, and by table 15, for 36 kV, Del = 0.35 m [7].

:::{dropdown} Answer
In the console, one line at a time:

```python
d_add = 3.3
```

```python
strip_min = 5.0
```

```python
d_el_30kv = 0.35  # 30 kV line: Us = 36 kV
```

```python
strip_30kv = max(d_add + d_el_30kv, strip_min)
```

```python
print(strip_30kv)
```

```
5.0
```

3.3 + 0.35 = 3.65, which is less than five, and `max` returns the larger argument, `5.0`. The minimum is written with a point so that the answer is fractional, like all distances.
:::

3. Without running the code, say which type each of the three lines returns, then check in the console: `type("400000")`, `type(400000)`, `type(400000 / 1000)`.

:::{dropdown} Answer
```python
type("400000")
```

```
<class 'str'>
```

```python
type(400000)
```

```
<class 'int'>
```

```python
type(400000 / 1000)
```

```
<class 'float'>
```

In quotation marks it is text, `str`. Digits without a point are a whole number, `int`. Division `/` in Python always gives a fractional number, `float`, even when it divides exactly.
:::

## Notes and sources

1. OpenStreetMap, the pages of the lines in Lena: <https://www.openstreetmap.org/way/192643724> , <https://www.openstreetmap.org/way/190088587> , <https://www.openstreetmap.org/way/1071447457> , <https://www.openstreetmap.org/way/189699061> (tags checked 04.12.2026). Data © OpenStreetMap contributors, licence ODbL 1.0: <https://www.openstreetmap.org/copyright>
2. OpenStreetMap Wiki, Key:voltage. <https://wiki.openstreetmap.org/wiki/Key:voltage> (accessed 04.12.2026).
3. Python Software Foundation, "The Python Tutorial", 3.1.2 Text. <https://docs.python.org/3/tutorial/introduction.html#text>
4. Python Software Foundation, "The Python Tutorial", 3.1.3 Lists. <https://docs.python.org/3/tutorial/introduction.html#lists>
5. Python Software Foundation, "Built-in Functions" (`int`, `str`) and "Built-in Types", `str.split`. <https://docs.python.org/3/library/functions.html> ; <https://docs.python.org/3/library/stdtypes.html#str.split>
6. Python Software Foundation, "The Python Tutorial", 7.1.1 Formatted String Literals. <https://docs.python.org/3/tutorial/inputoutput.html#formatted-string-literals>
7. Real Decreto 223/2008, ITC-LAT 07: § 1.2, table 1; § 5.2, table 15 (Del grows with the voltage; numbers for exercise 2). <https://www.boe.es/eli/es/rd/2008/02/15/223/con> ; checked against the text of the regulation in "Guía Técnica de Aplicación ITC-LAT 07", edition 2, 2019, pp. 2–3 and 49.
