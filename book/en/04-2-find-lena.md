---
title: "Finding Lena among 78"
---

## Where we left off

The project has the municipalities layer: 78 features from the IDEAS service, in the coordinate reference system EPSG:25830. We know how many there are and which fields they have. But we have not yet looked inside a single feature, and we cannot pick out among them the one we need.

The files and layers of the lesson. One of them is new, and that is what we will call it until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `municipalities` | **municipalities layer** | a layer in the QGIS project; its data come from the IDEAS service |
| `scripts/04_01_municipalities.py` | **municipalities script** | takes the municipalities from the service and puts them into the project |
| `scripts/04_02_find_municipality.py` | **municipality search script** | a new script: finds one municipality by its INE code and selects it on the map |

## Preparation: is the municipalities layer in the project?

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). In the bottom console line, `>>>` (the code answers in this lesson are ours [1]):

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

**If the first line stopped with `IndexError: list index out of range`**, the project has no municipalities layer. We open the municipalities script `scripts/04_01_municipalities.py` in the editor, press **Run Script**, save the project (**Project → Save**) and repeat both lines.

**If the answer is `(False, 0)`**, the layer is in the project, but the service did not answer. We check the internet and open the project again.

## What we want to know

Everything further on in LineReach is calculated for one municipality: buildings, lines and roads are taken inside its boundary. So the first thing the tool must be able to do is find that municipality. And find it in a way that leaves no room for error.

A question arises at once: by what do we search? By name seems simplest. But the same place is called differently in different tables: "Lena", "LENA", in Asturian "Llena". And in scientific work we will have to bring several sources together: the IDEAS boundaries, the 112 table, the INE census. We need a key that is the same in every source.

The tool's specification says the same: everything that depends on the place is input data, and the code holds nothing that is true for only one municipality. The municipality will be a parameter, not a line written into the code for ever.

The check of the lesson:
- the municipality search script finds by the INE code `33033` exactly one feature, Lena, and selects it on the map;
- in the official INE list of municipalities the same code belongs to Lena.

## The picture of the lesson: a card index

A layer is a card index. A feature of the layer is one card. The card has fields: code, name in Spanish, name in Asturian, area. And a drawing is pinned to it: the geometry.

A card can be found in two ways. The first is to go through them all in turn and look at the name on each. The second is to ask the card index itself to hand over the cards that have the required number in the "code" column. The second way is faster and more reliable. But in both, what matters is which column we search by: different people write the name on the cards differently, while the code is set by one agency, by one rule.

One word here is easy to confuse. The fields of a layer feature are its attributes in the QGIS attribute table. The attributes of a Python object, the columns of our form such as `band.to_m`, are something else. Today we are talking about the fields of a layer.

Then building block by building block: one card (a layer feature), going through them all, a query by expression, selection on the map.

## Building block 1. One card: a layer feature

A layer hands out its features with the method `getFeatures()`. This is not a ready list but a hand-out one at a time: each time we ask, the next feature comes. One feature can be taken with the function `next`:

```python
features = layer.getFeatures()
```

```python
feature = next(features)
```

```python
type(feature)
```

```
<class 'qgis._core.QgsFeature'>
```

A layer feature in PyQGIS is an object of the class `QgsFeature` [2]. We look at all its fields at once:

```python
feature.attributes()
```

```
[79, 33001, 'ALLANDE', 'ALLANDE', 339859611.5717509, 122852.58170491]
```

The values come in the same order as the fields of the layer: `OBJECTID`, `CODIGO_INE`, `CONCEJO`, `CONCEYU`, `st_area_shape_`, `st_length_shape_`. One field is read by name, in square brackets:

```python
feature["CONCEJO"]
```

```
'ALLANDE'
```

```python
feature["CODIGO_INE"]
```

```
33001
```

```python
type(feature["CODIGO_INE"])
```

```
<class 'int'>
```

The INE code is a whole number, and the name is written in capital letters. We will need both things soon.

A feature also has a number inside the layer:

```python
feature.id()
```

```
1
```

We ask for the next feature:

```python
feature = next(features)
```

```python
feature["CONCEJO"]
```

```
'ALLER'
```

The hand-out goes on from where it stopped.

## Building block 2. Going through them all: searching by name

We go through all the features with a loop and print the one whose name is "Lena". A loop in the console is a block: after its last line we press **Enter** once more, on an empty line.

```python
for feature in layer.getFeatures():
    if feature["CONCEJO"] == "Lena":
        print(feature["CODIGO_INE"], feature["CONCEJO"])
```

The console printed nothing. Lena is there, but in this layer its name is written in capitals, `LENA`, and Python compares text letter for letter: `"Lena"` and `"LENA"` are different strings for it. No error, and no answer either – the most dangerous case.

We ask in capitals, and for two municipalities at once, ours and the test one. We know the word `in` from dictionaries: there it asked whether a key exists. Here it has a list of values in round brackets on its right, and the question is: "is the value on the left among those listed?" We collect the answer into a list in one line, with a list comprehension:

```python
[(feature["CODIGO_INE"], feature["CONCEJO"], feature["CONCEYU"]) for feature in layer.getFeatures() if feature["CONCEJO"] in ("LENA", "CABRALES")]
```

```
[(33008, 'CABRALES', 'CABRALES'), (33033, 'LENA', 'LLENA')]
```

A list comprehension reads in three parts:

```
[ what goes into the list     for name in where from              if condition ]
[ (feature["CODIGO_INE"], …)  for feature in layer.getFeatures()  if feature["CONCEJO"] in (…) ]
```

The name `feature` appears in it several times, because in the middle, in `for feature`, it is introduced, and at the start and the end it is used. We choose the name ourselves. The same thing with an ordinary loop:

```python
result = []
```

```python
for feature in layer.getFeatures():
    if feature["CONCEJO"] in ("LENA", "CABRALES"):
        result.append((feature["CODIGO_INE"], feature["CONCEJO"], feature["CONCEYU"]))
```

```python
result
```

```
[(33008, 'CABRALES', 'CABRALES'), (33033, 'LENA', 'LLENA')]
```

Both were found. Lena has three names: "Lena" in the 112 table, "LENA" and "LLENA" here. But one code: `33033`. The INE code of a municipality has five digits: the first two are the province, `33` for Asturias, and the other three are the number of the municipality within it [4]. The same code stands next to Lena in the official INE list of municipalities: province 33, number 033 [5]. So by the code we can link together the boundaries, the census and any other tables that carry it. By name, only if we are lucky with the spelling.

The decision follows simply: we search by code, and print the name to check it with our own eyes.

## Building block 3. A query: the card index searches by itself

Going through all 78 features to find one is not necessary. A layer can be given a condition, and it will hand over only the features that meet it. The condition is written in the QGIS expression language – the same as in the **Select by Expression** and **Field Calculator** windows [3]:

```python
expression = '"CODIGO_INE" = 33033'
```

In QGIS expressions a field name is written in double quotes, and text in single quotes. On the right we have a number, so it has no quotes. The whole expression string is put in single quotes in Python, so that the double quotes of the field stay inside.

`QgsFeatureRequest` is a request form for a layer, and the method `setFilterExpression` writes our condition into it [2]:

```python
request = QgsFeatureRequest().setFilterExpression(expression)
```

```python
found = list(layer.getFeatures(request))
```

```python
len(found)
```

```
1
```

`getFeatures(request)` hands out the matching features one at a time, and `list(...)` puts them into a list. A list stays a list even if it holds one feature – like a folder with one card:

```python
found
```

```
[<qgis._core.QgsFeature object at 0x10c7325d0>]
```

In the square brackets is one object of the class `QgsFeature`. What is written on it, Python does not show by itself, only the address in memory (the number after `at` is different on every computer). To take the card out of the folder, we write its number in the list: `found[0]`, the first element, since numbers in lists start at zero. And to see the whole card with the field names, a feature has the method `attributeMap()`: it gives a dictionary "field → value".

```python
found[0].attributeMap()
```

```
{'CODIGO_INE': 33033, 'CONCEJO': 'LENA', 'CONCEYU': 'LLENA', 'OBJECTID': 112, 'st_area_shape_': 318355087.93067706, 'st_length_shape_': 95260.91763361}
```

One field by name, as before:

```python
found[0]["CONCEJO"], found[0]["CONCEYU"], found[0].id()
```

```
('LENA', 'LLENA', 34)
```

Exactly one feature, and it is Lena. If we write `found["CONCEJO"]`, without `[0]`, Python stops: a list has no fields, only the numbers of its elements.

The feature number of Lena here is 34, while the first feature above had 1. The feature number of a layer from a service is the order in which QGIS received the features from the service, not a permanent passport: in another session, after the project is opened again, the same Lena may have a different one. So the number is good for selecting a feature within one session, but what we remember and write into the report will be the INE code.

**Which errors QGIS catches by itself, and which it does not.** We spoil the expression on purpose, in two different ways, and look at what QGIS answers.

The first way is an error in the writing: we put two equals signs in a row. By the rules of the expression language this is not allowed. The class `QgsExpression` is a QGIS expression: in the brackets we give it the text of the expression, and it parses it. Its method `hasParserError()` answers the question "is there an error in the writing?":

```python
QgsExpression('"CODIGO_INE" = = 33033').hasParserError()
```

```
True
```

`True` – yes, there is. Which one, `parserErrorString()` explains:

```python
QgsExpression('"CODIGO_INE" = = 33033').parserErrorString()
```

```
'\nsyntax error, unexpected EQ'
```

`syntax error` is an error in the writing, `unexpected EQ` is "did not expect an equals sign" (EQ from equal). After the first `=` QGIS expected a number, but met a second `=`. QGIS catches such an error by itself.

The second way is an error in the meaning: the writing is correct, but the field name has a typo, `"CODIGO"` instead of `"CODIGO_INE"`. By the rules of the language such an expression is valid, so QGIS carries it out:

```python
len(list(layer.getFeatures(QgsFeatureRequest().setFilterExpression('"CODIGO" = 33033'))))
```

```
0
```

There is no field `CODIGO` in the layer, no feature meets the condition, and the answer is zero, without any message. From outside this cannot be told apart from "there is no such municipality". QGIS does not catch such an error, so before the query we will check ourselves that the field is in the layer.

## Building block 4. Selecting on the map

We select the feature we found, to see it on the map. Selection can be done straight from the expression:

```python
layer.selectByExpression(expression)
```

```python
layer.selectedFeatureCount()
```

```
1
```

Lena has turned yellow on the map: that is how QGIS shows selected features.

```{figure} ../images/ch04-02-lena-selected.png
:alt: The municipalities layer, Lena selected in yellow. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

The municipalities layer, Lena selected in yellow. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

We clear the selection:

```python
layer.removeSelection()
```

```python
layer.selectedFeatureCount()
```

```
0
```

Or we select by the feature number we have just got:

```python
layer.selectByIds([found[0].id()])
```

```python
layer.selectedFeatureCount()
```

```
1
```

`selectByIds` takes a list of numbers, so the single number stands in square brackets. To zoom the map to the selection, we press the **Zoom to Selection** button on the navigation toolbar (or **View → Zoom to Selection**).

## Into the file

Now we put everything together in the municipality search script. The search itself we write as a function, `find_by_code`. It receives the code and the field as parameters, so it will suit any municipality and any layer with codes. The function has three rules:
- the field we search by may not be in the layer – then we stop and name the fields that are there;
- the code may not be found, or be found twice – then we also stop: the tool needs exactly one municipality;
- one was found – we hand it over, `found[0]`.

The tool will have a second layer of code, the QGIS layer: everything that works with layers and geometry. Functions like this one will move there in time. For now it lives in the script.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` of the workspace under the name `04_02_find_municipality.py`. This is the **municipality search script**, and that is what we will call it until the end of the book.

```python
# Find one municipality in the municipalities layer by its INE code
# and select it on the map.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).


def find_by_code(layer: QgsVectorLayer, code_field: str, code: int) -> QgsFeature:
    """The one feature of the layer whose code field equals the code.

    Stops with a clear message if the layer has no such field,
    or if the code matches no feature or more than one.
    """
    if code_field not in layer.fields().names():
        raise ValueError(f"{layer.name()}: no field {code_field}, the fields are {layer.fields().names()}")
    request = QgsFeatureRequest().setFilterExpression(f'"{code_field}" = {code}')
    found = list(layer.getFeatures(request))
    if len(found) != 1:
        raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
    return found[0]


# Take the data
layer_name = "municipalities"
code_field = "CODIGO_INE"        # INE municipality code, used by most Spanish open data
municipality_code = 33033        # Lena

layers = QgsProject.instance().mapLayersByName(layer_name)

# Check the input
if not layers:
    raise ValueError(f"the project has no layer {layer_name}: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError(f"the layer {layer_name} did not load: check the internet connection")
print(f"{municipalities.name()}: {municipalities.featureCount()} features")

# Select
municipality = find_by_code(municipalities, code_field, municipality_code)
municipalities.selectByIds([municipality.id()])

# Check the result
print(f"{code_field} {municipality_code}: {municipality['CONCEJO']} ({municipality['CONCEYU']}), feature id {municipality.id()}")
print(f"selected in the layer: {municipalities.selectedFeatureCount()}")
```

| Line | What it does |
|---|---|
| `-> QgsFeature` | a type hint: the function hands back a layer feature |
| `code_field not in layer.fields().names()` | `not in` is the opposite question to `in`: "is the field name missing from the names of the layer's fields?" |
| `f'"{code_field}" = {code}'` | the expression is built from the parameters: an f-string in single quotes, the field name inside in double quotes |
| `if len(found) != 1:` | zero and two are equally bad: in both cases we do not know which municipality to calculate |
| `return found[0]` | from a list with one feature we hand back the feature itself |
| `municipality_code = 33033` | the only line we change for another municipality |

## Running it

We save the script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**:

```
municipalities: 78 features
CODIGO_INE 33033: LENA (LLENA), feature id 34
selected in the layer: 1
```

Lena is selected on the map. The feature number may be different on another computer, for the reason given in building block 3. The code and the names will be the same.

The function is now in the console's memory, and it can be tried on bad input. A code that does not exist:

```python
find_by_code(municipalities, "CODIGO_INE", 99999)
```

```
ValueError: municipalities: 0 features with CODIGO_INE = 99999, expected exactly 1
```

A field with a typo:

```python
find_by_code(municipalities, "CODIGO", 33033)
```

```
ValueError: municipalities: no field CODIGO, the fields are ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
```

Both times the calculation stopped, and the message makes clear at once what is wrong. The silent zero from building block 3 can no longer slip through.

## Checking the result a second way

**The code against the INE list.** In the official INE list of municipalities as at 1 January 2026, province 33, number 033 is Lena, and number 008 is Cabrales [5]. Our search by the code 33033 gave Lena. The code and the name agree in two independent sources.

**With our own eyes.** We open the attribute table of the layer (right-click the layer → **Open Attribute Table**) and at the bottom of the window choose **Show Selected Features**. The table has one row: `33033`, `LENA`, `LLENA`.

**All the codes are different.** If two municipalities shared one code, a search by code would be unreliable. We check:

```python
codes = [feature["CODIGO_INE"] for feature in municipalities.getFeatures()]
```

The function `set` turns a list into a **set**: a collection in which each value stands only once and repeats disappear. If the list of codes had equal values, the set would be shorter than the list.

```python
len(codes), len(set(codes)), min(codes), max(codes)
```

```
(78, 78, 33001, 33078)
```

78 features, 78 different codes, from 33001 to 33078. A code points to one municipality without ambiguity.

## Data for this lesson

Unidades Administrativas, the IDEAS WFS service, Principado de Asturias, CC BY 4.0 [6]. The attribution under a map or table: "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)". For checking the codes: the official INE list of municipalities [5].

The attributions on the maps and tables of this lesson lead to the holder of the data: Administración del Principado de Asturias, <https://www.asturias.es/>.

## Did you know

The INE code is the common key of official data about municipalities: INE itself keeps its list of municipalities by it, in its section on population [4, 5], and the same code stands in the IDEAS boundaries layer. But not all open data carry it. The 112 table has no code, only the name. So when we bring the 112 calls together with the boundaries, we will need a separate concordance table "name in 112 → INE code". The third exercise shows how many names in it will have to be checked by hand.

## Programmer's secrets

**A key, not a name.** To link tables we take the official code, and the name only for a person's eyes. Names change, are spelled differently and in different languages; the code does not.

**Exactly one.** If we are looking for one feature, we check that exactly one was found. Zero and two are equally an error, and it is better to stop at once than to calculate the wrong municipality.

**A feature number is not a passport.** `id()` is fine within one session, but the report and the settings get the permanent code.

**Check the field before the query.** QGIS carries out an expression with a non-existent field without complaint and returns zero. Whether the field exists, we check ourselves.

**To see a feature in full: `attributeMap()`.** A layer feature on its own shows only its address in memory in the console; the dictionary of fields shows everything.

## New terms

| Term | What it means |
|---|---|
| feature | one card of a layer: the values of the fields and the geometry; in PyQGIS, `QgsFeature` |
| field, attribute of a layer feature | a column of the layer's attribute table; not to be confused with an attribute of a Python object |
| `getFeatures()` | hands out the layer's features one at a time; with a request, only those that meet the condition |
| `next()` | takes the next feature from the hand-out |
| `attributeMap()` | all the fields of a layer feature as a dictionary "field → value" |
| expression | a condition in the QGIS language: `"CODIGO_INE" = 33033`; fields in double quotes, text in single quotes |
| syntax error | an expression not written by the rules of the language; QGIS catches it by itself |
| `QgsFeatureRequest` | a request form for a layer: which features to hand over |
| selection | the features marked in a layer; on the map they are yellow |
| set | a collection of values without repeats; `set(...)` makes one from a list |
| INE municipality code | the five-digit official code: two digits for the province and three for the number of the municipality |

## If something goes wrong

**The loop printed nothing, though the municipality is certainly there** – the name in the layer is written differently (in capitals, with an article, in another language). We search by code.

**`IndexError: list index out of range` in the console, in the line with `[0]`** – the project has no municipalities layer. In the same case the municipality search script stops by itself, with the reason in the message: `ValueError: the project has no layer municipalities…`. In both cases we run the municipalities script and save the project.

**`TypeError: list indices must be integers or slices, not str`** – `found["CONCEJO"]` was written without `[0]`: first we take the feature from the list, then its field.

**`ValueError: … 0 features with CODIGO_INE = …`** – there is no such code in the layer. We compare the code with the INE tables: five digits, the first two for the province.

**`ValueError: … no field …`** – a typo in the field name. The message itself lists the fields that exist.

**`SyntaxError` in the line with the expression** – the quotes are mixed up. Single on the outside, the field name inside in double quotes.

## Your data

Find your own municipality: in the municipality search script change one line, `municipality_code`, to its INE code. If the municipalities layer comes from another service, the field with the code may have another name: look up the field name in `fields().names()` and change `code_field`.

And always look at what type the code has there. For the first nine provinces the code starts with a zero: for example, `01001`. If the field is numeric, this zero disappears, and the code becomes `1001`. Then in the expression write the code without the zero and without quotes. If the field is text, write the code in full, with the zero, in single quotes: `'"CODIGO_INE" = \'01001\''`. The backslash before a quote, `\'`, tells Python that this is a quote inside the string, not its end.

## Three questions to think about

1. Why do we search for Lena by code and not by name?

:::{dropdown} Answer
The name is written differently in different sources: "Lena", "LENA", "LLENA". The INE code is the same in the IDEAS boundaries, in the INE census and in other official data. Through it the sources are linked without errors, and the name we print to check it with our own eyes.
:::

2. Why does the function stop if two features are found, instead of taking the first?

:::{dropdown} Answer
Two features with one code mean that the data are not what we think. Taking the first at random means possibly calculating the wrong municipality without knowing it. A stop with a message is more honest.
:::

3. Why does the report get the INE code and not the feature number `id()`?

:::{dropdown} Answer
The number of a layer from a service is the order in which QGIS received the features. In another session, after the project is opened again, the same Lena may have a different number. The INE code is permanent and the same in all sources.
:::

## Three exercises

1. Find the test municipality, Cabrales, with the function `find_by_code`. The INE code of Cabrales is 33008. The municipality search script must already have been run: then the console knows the function and the layer.

:::{dropdown} Answer
```python
cabrales = find_by_code(municipalities, "CODIGO_INE", 33008)
```

```python
cabrales["CONCEJO"], cabrales["CONCEYU"]
```

```
('CABRALES', 'CABRALES')
```

The same function, another code, and no edits in the function's code. That is how the tool should work: the municipality is input data.
:::

2. Make a class-form `Municipality` with `@dataclass`, with the columns `code` (whole number), `name` and `name_ast` (text), and fill it in for Lena from the feature found, `municipality`. How can the name of Lena be got not in capitals but as in ordinary text?

:::{dropdown} Answer
```python
from dataclasses import dataclass
```

```python
@dataclass
class Municipality:
    code: int
    name: str
    name_ast: str
```

```python
lena = Municipality(municipality["CODIGO_INE"], municipality["CONCEJO"], municipality["CONCEYU"])
```

```python
lena
```

```
Municipality(code=33033, name='LENA', name_ast='LLENA')
```

```python
lena.name.title()
```

```
'Lena'
```

We paste the block from `@dataclass` to the last column into the console in one piece and then press **Enter** once more, on an empty line. The string method `title()` makes the first letter of each word a capital and the rest small. Handy for printing, but no good for searching: "Cangas de Onís" becomes "Cangas De Onís".
:::

3. How many municipality names in the 112 table do not match the IDEAS names, even when everything is compared in capitals? Collect the IDEAS names by code in a dictionary and the names from the 112 table in a set, and compare them.

:::{dropdown} Answer
The IDEAS names (after the line of the loop we press **Enter** once more, on an empty line):

```python
names_ideas = {}
```

```python
for feature in municipalities.getFeatures():
    names_ideas[feature["CODIGO_INE"]] = feature["CONCEJO"]
```

The names in the 112 table (the table lies in `data` of the workspace). The notation in curly brackets, `{… for … in …}`, works like a list comprehension, only it collects a set rather than a list: each name goes into it once, however many rows of the table repeat it. We paste the `with` block into the console in one piece and after it also press **Enter** on an empty line:

```python
import csv
```

```python
calls_file = Path(QgsProject.instance().homePath()) / "data" / "sepa_112_trees_powerlines_2012_2026.csv"
```

```python
with open(calls_file, encoding="utf-8-sig", newline="") as f:
    names_112 = {row["Concejo"] for row in csv.DictReader(f, delimiter=";")}
```

```python
len(names_112)
```

```
78
```

We compare in capitals. The text method `upper()` gives a copy of the text with all its letters in capitals:

```python
upper_ideas = {name.upper() for name in names_ideas.values()}
```

```python
sorted(name for name in names_112 if name.upper() not in upper_ideas)
```

```
['Franco (El)', 'Regueras (Las)']
```

Two of 78. In the 112 table the article stands in brackets after the name, while in IDEAS it comes first: "EL FRANCO", "LAS REGUERAS". Even after the letters are brought into line, two names do not agree. So the 112 table can be linked to the boundaries only through a concordance table checked by hand. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
:::

## Notes and sources

1. The answers of the code were obtained by us on 11.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS), and from the IDEAS WFS service on the same day.
2. QGIS Python API 4.4: `QgsFeature` (`attributes`, `attributeMap`, `id`, access to a field by name), `QgsFeatureRequest` (`setFilterExpression`), `QgsVectorLayer` (`getFeatures`, `selectByExpression`, `selectByIds`, `selectedFeatureCount`, `removeSelection`). <https://qgis.org/pyqgis/4.4/core/QgsFeature.html> ; <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> ; <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>
3. PyQGIS Developer Cookbook, Expressions, Filtering and Calculating Values. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/expressions.html>
4. INE, Relación de municipios y sus códigos por provincias: the municipality code has five digits, the first two for the province, the other three for the municipality. <https://ine.es/daco/daco42/codmun/codmun00i.htm>
5. INE, Relación de municipios y sus códigos por provincias a 01-01-2026, file diccionario26.xlsx: CPRO 33, CMUN 008, Cabrales; CMUN 033, Lena. <https://www.ine.es/daco/daco42/codmun/diccionario26.xlsx>
6. IDEAS, "Licencias y términos de uso": CC BY 4.0. <https://ideas.asturias.es/licencias-terminos-uso>
