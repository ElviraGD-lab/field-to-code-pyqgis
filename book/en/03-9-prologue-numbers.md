---
title: "The numbers of the prologue with our own code"
---

## Where we left off

We have two folders, and they lie side by side:

```text
<home>/
├── linereach/                      <- tool folder
│   ├── CHECKS.md
│   ├── config/
│   │   ├── distance_bands.csv
│   │   └── road_speeds.csv
│   └── docs/
└── linereach_lena/                 <- workspace
    ├── linereach_lena.qgz
    ├── data/                       <- empty for now
    ├── output/
    └── scripts/
        ├── 02_02_project.py
        ├── linereach_core.py
        └── check_core.py
```

Today we need these files. The last two do not exist yet; we create them in this lesson:

| File or folder | What we call it | What it is |
|---|---|---|
| `linereach_lena` | **workspace** | the QGIS project, data and trials for Lena |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace |
| `scripts/linereach_core.py` | **core** | the module with the settings and functions of LineReach; among the functions is `to_number`, which reads a number from a cell or stops with an address |
| `data/sepa_112_trees_powerlines_2012_2026.csv` | **112 table** | a new file: the calls to the 112 service of Asturias |
| `scripts/03_09_prologue_numbers.py` | **prologue script** | a new file: the one-off script of this lesson |

## What we want to know

The prologue of the book opens with a number: from 15 June 2012 to 19 November 2026 the table of the 112 service of Asturias holds 35,461 records of incidents involving trees and lines, in all 78 municipalities of the region. We took this number from the service's reply. Today we recount it ourselves, from the service's own table, and on the way find out how many such records there are in our municipality, Lena.

Why count what the service has already counted? It is the same check as always: a number the book stands on has to agree when worked out a second way. Besides, the 112 table is the first real large file in the book: 32,847 rows, not six as in the bands file. It shows what happens with data that someone else prepared.

The code of this lesson is not part of the tool: LineReach does not read the 112 table. So this is a one-off script, and by the rule of the workspace its name starts with the lesson number: `03_09_prologue_numbers.py`. It imports the core in the same way as the check script, to take `to_number` from it.

The check of the lesson: the prologue script prints 35,461 records of incidents in 78 municipalities, from 2012-06-15 to 2026-11-19. The sums by type and by municipality agree with the total.

## Preparation: getting the 112 table

The table was sent by the 112 service of Asturias (SEPA) in reply to a request for access to information. The service allowed it to be reused on two conditions: every piece of work on these data carries the attribution "Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.", and the meaning of the data is not distorted [1]. We put an unchanged copy of the file in this book's repository, in the folder `data`, next to a description of how to read it [1]. So the book depends on no other website: everything its lessons need lies in its own repository.

1. We open the page of the file in the browser: <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/sepa_112_trees_powerlines_2012_2026.csv>
2. On the right, above the table, we press the **Download raw file** button (the icon with a downward arrow). If the button is not visible, we open the direct address <https://raw.githubusercontent.com/ElviraGD-lab/field-to-code-pyqgis/main/data/sepa_112_trees_powerlines_2012_2026.csv> and save the page: **File → Save As…**, format "Page Source" or "Raw". The extension of the name must stay `.csv`.
3. We move the downloaded file from the downloads folder into the folder `data` of the workspace. We do not change the name: `sepa_112_trees_powerlines_2012_2026.csv`.

We call this file the **112 table** until the end of the book. It lies in `data` because these are downloaded data: we only read them and never edit them. It does not go into the tool folder: data sent to us are never put there.

We open the 112 table in VS Code and look at the first lines:

```
Fecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias
15/06/2012;Villayón;ONETA;Caída de árbol;1
15/06/2012;Villayón;ONETA;Árbol o rama sobre vía o vehículo;1
02/07/2012;Lena;;Caída de árbol;1
```

Five columns: the date, the municipality (concejo), the locality (localidad, sometimes empty), the type of incident and the number of incidents. Already here we see three differences from the bands file: the columns are separated by a **semicolon**, the dates are written as **day/month/year**, and one row can hold **more than one** incident.

Before counting, we say honestly what these numbers are. They are calls handled by the service, not verified damage. One incident can enter the table under several types, for example as a tree on the road and as a tree on the wires. So the number of distinct incidents lies between 25,908 and 35,461, and the table does not allow us to say more precisely [1]. The type "Falta de suministro eléctrico" covers only calls to 112, not all power cuts.

## The picture of the lesson: accepting someone else's field book

We wrote the bands file ourselves and knew every comma in it. The 112 table was kept by another service, with its own habits. It is like a field book from another survey party: first we work out how it is written, and only then do we count.

```text
 sepa_112_...csv               how is it written?            count
 (someone else's book)   -->   - which separator?      -->   - total
                               - anything before the         - by municipality
                                 first column name?          - only Lena
                               - how are dates written?      - first and last date
```

| Question to someone else's field book | What we find in the 112 table | What we do in Python |
|---|---|---|
| what separates the columns? | `;`, not `,` | `csv.DictReader(f, delimiter=";")` |
| is there anything invisible at the start? | a BOM mark before the first word | `encoding="utf-8-sig"` |
| are the entries numbers? | text, as always in a CSV | `core.to_number`, then `int` |
| how are dates written? | day/month/year | we reorder them into year-month-day |

We type the building blocks in the console. We open the QGIS project `linereach_lena.qgz`, then **Plugins → Python Console**.

## Building block 1. The address of the table and the separator

We build the address of the 112 table from the QGIS project: it lies in the workspace, in `data`.

```python
project_folder = Path(QgsProject.instance().homePath())
```

```python
calls_file = project_folder / 'data' / 'sepa_112_trees_powerlines_2012_2026.csv'
```

```python
calls_file.exists()
```

```
True
```

If we get `False`, there is no file at this address. We check in Finder on macOS, File Explorer on Windows or the file manager on Linux that it lies in `linereach_lena/data` and is named exactly so, without `.txt` at the end.

We read the header in the same way as we read the bands file. First we import the module `csv`, as a command of its own:

```python
import csv
```

The `with` block is two lines: after the first, the one with the colon, the console shows `...`; we type the second shifted by four spaces and then press **Enter** once more, on an empty line.

```python
with open(calls_file, encoding='utf-8', newline='') as f:
    names = csv.DictReader(f).fieldnames

```

`fieldnames` are the column names that `DictReader` took from the first line.

```python
names
```

```
['\ufeffFecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias']
```

```python
len(names)
```

```
1
```

One column instead of five. By default `DictReader` cuts a line at the commas, and there are no commas here, so the whole line became one long name. This is how Spanish Excel saves a CSV: in Spain the comma is the decimal mark, and the semicolon becomes the separator. The separator is given with the argument named `delimiter` [2]:

```python
with open(calls_file, encoding='utf-8', newline='') as f:
    names = csv.DictReader(f, delimiter=';').fieldnames

```

```python
names
```

```
['\ufeffFecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias']
```

Five columns. But the first has something extra at the start: `\ufeff`.

## Building block 2. An invisible character at the start of the file

We look at the first name carefully:

```python
names[0]
```

```
'\ufeffFecha'
```

```python
len(names[0])
```

```
6
```

```python
names[0] == 'Fecha'
```

```
False
```

The word `Fecha` has five letters, but Python counted six. The sixth is an invisible character at the very start of the file, the BOM (byte order mark). Some programs put it there, for example Excel and Notepad on Windows, when they save a file in UTF-8: that is how they mark that the file is in this encoding. VS Code does not show it, while Python, reading in `utf-8`, honestly gives it back as a character of its own. Since it is invisible, in its output Python writes its code instead: `\ufeff`.

Why this is dangerous: the column is called not `'Fecha'` but `'\ufeffFecha'`. The line `row['Fecha']` will fail with `KeyError`, although our eyes see exactly "Fecha". For such files Python has the encoding `utf-8-sig`: it is the same UTF-8, only it removes the mark at the start [3]. We read the whole table, this time as it should be done:

```python
with open(calls_file, encoding='utf-8-sig', newline='') as f:
    reader = csv.DictReader(f, delimiter=';')
    rows = list(reader)

```

```python
reader.fieldnames
```

```
['Fecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias']
```

```python
len(rows)
```

```
32847
```

32,847 rows, as the description of the file says [1]. We look at the first row and at the third, the Lena row:

```python
rows[0]
```

```
{'Fecha': '15/06/2012', 'Concejo': 'Villayón', 'Localidad': 'ONETA', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
```

```python
rows[2]
```

```
{'Fecha': '02/07/2012', 'Concejo': 'Lena', 'Localidad': '', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
```

The column names are Spanish, with accents. They have to be typed exactly, letter for letter:

```python
rows[0]['Numero de incidencias']
```

```
KeyError: 'Numero de incidencias'
```

Here the accent in `Número` is missing. A key with an accent and one without are different keys. This error is deliberate: in the console we can keep typing after it.

## Building block 3. The sum of a column and a selection of rows

The numbers in the table are text, as in any CSV. First we look at how many incidents one row can hold:

```python
max([int(row['Número de incidencias']) for row in rows])
```

```
19
```

One row holds up to 19 records of incidents: a row is a day, a place and a type, not one record. So the number of rows and the number of records are different things. The total is the sum of the column:

```python
sum([int(row['Número de incidencias']) for row in rows])
```

```
35461
```

This is the number from the prologue.

Now we select the rows of Lena. This is a list comprehension with a condition: only the rows where the municipality equals `'Lena'` go into the new list.

```python
lena_rows = [row for row in rows if row['Concejo'] == 'Lena']
```

```python
len(lena_rows)
```

```
584
```

```python
sum([int(row['Número de incidencias']) for row in lena_rows])
```

```
617
```

Lena has 617 records of incidents in 584 rows. The comparison of texts is strict:

```python
'Lena' == 'lena'
```

```
False
```

A selection by `'lena'` with a small letter quietly gives an empty list, with no error. So we write the name exactly as it stands in the table, and always check the result of a selection by the number of rows.

How many municipalities are there in all? This is a counting dictionary: against each municipality we add up its incidents, and the number of keys is the number of municipalities. First we create an empty dictionary, then, as a separate command, we type the loop. A loop in the console is a block: the second line shifted, and after it we press **Enter** once more, on an empty line.

```python
counts = {}
```

```python
for row in rows:
    counts[row['Concejo']] = counts.get(row['Concejo'], 0) + int(row['Número de incidencias'])

```

```python
len(counts)
```

```
78
```

```python
counts['Lena'], counts['Gijón']
```

```
(617, 2593)
```

78 municipalities, as in the prologue.

## Building block 4. Dates as text

What is left is to check the period: from which date to which. The dates in the table are text of the form day/month/year. We try to find the earliest and the latest of three dates with `min` and `max`:

```python
min(['15/06/2012', '01/01/2026', '31/12/2012'])
```

```
'01/01/2026'
```

```python
max(['15/06/2012', '01/01/2026', '31/12/2012'])
```

```
'31/12/2012'
```

Both answers are wrong: the earliest date is 15/06/2012, the latest 01/01/2026. Python compares texts character by character from left to right, like words in a dictionary [4]. The first character of `'01/01/2026'` is a zero, of `'15/06/2012'` a one; zero is smaller, and there the comparison ends:

```python
'01/01/2026' < '15/06/2012'
```

```
True
```

So when dates are written day/month/year, the text is compared by the day, while the year stands at the very end and decides almost nothing. If instead we reorder the parts into year-month-day, the year is compared first, then the month, then the day. That is exactly the right order of dates, so dates in this form can be compared as texts [5]. The month and the day must then be written with two digits, `06`, not `6`. In the 112 table they are.

We cut the date at `/` and lay the three pieces out into three names at once. It is the same unpacking as in the loop `for band, count in ...`, only in a simple assignment [6]:

```python
day, month, year = '15/06/2012'.split('/')
```

```python
day, month, year
```

```
('15', '06', '2012')
```

```python
f'{year}-{month}-{day}'
```

```
'2012-06-15'
```

```python
min(['2012-06-15', '2026-01-01', '2012-12-31'])
```

```
'2012-06-15'
```

Now it is right. If there are not as many pieces as names, Python does not guess but stops:

```python
day, month = '15/06/2012'.split('/')
```

```
ValueError: too many values to unpack (expected 2)
```

This works in our favour: a date written another way will not slip through quietly.

## Into the file: the prologue script

We create a new file: in the console editor (the **Show Editor** button on the Python Console panel) we press **New Editor**, then straight away **Save As…**, and save it into the folder `scripts` of the workspace under the name `03_09_prologue_numbers.py`. It is the one-off script of the lesson, so its name starts with the lesson number. From now on we call this file the **prologue script**.

The core does not change: the function `to_number` is already in it.

The prologue script step by step:

1. **The header**: what the script does, how to run it and where the data come from, with the source attribution.
2. **The imports**: `csv`, `importlib`, `Path` and the core, as in the check script. The prologue script lies in the same folder `scripts` as the core, so with **Run Script** the core is found by itself.
3. **Take the data**: the address of the 112 table, the list of columns we expect, and the municipality. Reading with `delimiter=";"` and `utf-8-sig`, and before the rows are read, acceptance of the header, as in `read_bands`: if the columns are wrong, we stop with an address.
4. **Check the input**: the number of rows and the first row – we can see with our own eyes that the table has been read.
5. **Calculate**: one pass through the rows. In it every number is read through `core.to_number`, and an empty cell or a number below one stops the calculation with an address. Then, in the same pass: the total, the count by municipality, the count by type for all of Asturias and separately for our municipality, and the date in the form year-month-day.
6. **Check the result**: the total, the number of municipalities, the period, Lena, the table by type, both sums for comparison, and the source attribution.

The whole prologue script:

```python
# Recount the numbers of the prologue from the 112 table of Asturias.
# Run it from the Python Console editor (Run Script) after saving it,
# with the project linereach_lena.qgz open.
# Source: Servicio de Emergencias del Principado de Asturias (SEPA) - 112 Asturias,
# extraction of 19/11/2026. Calls handled by 112, not verified damage.

import csv
import importlib
from pathlib import Path

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
project_folder = Path(QgsProject.instance().homePath())          # .../linereach_lena
calls_file = project_folder / "data" / "sepa_112_trees_powerlines_2012_2026.csv"
columns = ["Fecha", "Concejo", "Localidad", "Tipo de incidencia", "Número de incidencias"]
municipality = "Lena"

with open(calls_file, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f, delimiter=";")
    if reader.fieldnames != columns:
        raise ValueError(f"{calls_file.name}: the columns must be {columns}, found {reader.fieldnames}")
    rows = list(reader)

# Check the input
print(f"{calls_file.name}: {len(rows)} rows")
print(f"first row: {rows[0]}")

# Calculate
total = 0                       # all incidents
by_municipality = {}            # municipality -> incidents
by_type = {}                    # type -> incidents in Asturias
local_by_type = {}              # type -> incidents in our municipality
local_rows = 0                  # rows of our municipality
dates = []                      # dates as year-month-day
for line_number, row in enumerate(rows, start=2):
    where = f"{calls_file.name}, line {line_number}"
    count = core.to_number(row["Número de incidencias"], where)
    if count is None or count < 1:
        raise ValueError(f"{where}: the number of incidents must be 1 or more")
    count = int(count)

    total = total + count
    name = row["Concejo"]
    by_municipality[name] = by_municipality.get(name, 0) + count
    incident_type = row["Tipo de incidencia"]
    by_type[incident_type] = by_type.get(incident_type, 0) + count
    if name == municipality:
        local_rows = local_rows + 1
        local_by_type[incident_type] = local_by_type.get(incident_type, 0) + count

    day, month, year = row["Fecha"].split("/")
    dates.append(f"{year}-{month}-{day}")

# Check the result
print(f"{total} incidents in {len(by_municipality)} municipalities, from {min(dates)} to {max(dates)}")
print(f"{municipality}: {by_municipality.get(municipality, 0)} incidents in {local_rows} rows")
for incident_type in by_type:
    print(f"  {incident_type}: {by_type[incident_type]} in Asturias, {local_by_type.get(incident_type, 0)} in {municipality}")
print(f"sum of the types: {sum(by_type.values())} in Asturias, {sum(local_by_type.values())} in {municipality}")
print(f"sum of the municipalities: {sum(by_municipality.values())}")
print("Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.")
```

The lines that do not read at once:

| Line | What it does |
|---|---|
| `enumerate(rows, start=2)` | the line number of the file for the note: the first line of the file is the header |
| `count = core.to_number(...)` | the core function: spaces at the edges removed, empty cell → `None`, not a number → stop with an address |
| `if count is None or count < 1:` | the number of incidents in a row cannot be empty or less than one; `is None` comes first, because otherwise the comparison `None < 1` would give an error |
| `count = int(count)` | `to_number` gives the fractional `1.0`, while incidents are whole: `1` |
| `municipality = "Lena"` | the municipality is one name in "Take the data"; to count another, we change only this line |
| `dates.append(f"{year}-{month}-{day}")` | each date goes into the list already in the form year-month-day, so that `min` and `max` work correctly |
| `for incident_type in by_type:` | a loop over a dictionary goes through its keys in the order in which they were written: the types are printed in the order in which they first appear in the 112 table |

We save the prologue script, make sure the QGIS project is open, and press **Run Script**:

```
sepa_112_trees_powerlines_2012_2026.csv: 32847 rows
first row: {'Fecha': '15/06/2012', 'Concejo': 'Villayón', 'Localidad': 'ONETA', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
35461 incidents in 78 municipalities, from 2012-06-15 to 2026-11-19
Lena: 617 incidents in 584 rows
  Caída de árbol: 12001 in Asturias, 195 in Lena
  Árbol o rama sobre vía o vehículo: 16910 in Asturias, 330 in Lena
  Falta de suministro eléctrico: 1513 in Asturias, 27 in Lena
  Caída de tendido eléctrico o poste: 4539 in Asturias, 55 in Lena
  Árbol o rama sobre tendido eléctrico: 498 in Asturias, 10 in Lena
sum of the types: 35461 in Asturias, 617 in Lena
sum of the municipalities: 35461
Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
```

## Checking the result a second way

**Against the official number.** In its reply to our request the 112 service gave 35,461 records of incidents in 78 municipalities for 15.06.2012–19.11.2026 [1]. The prologue script gave the same 35,461, the same 78 and the same period. The number of the prologue agrees with the data.

**One warning.** The series is not uniform over the years. We count the records by year in the console: after **Run Script** the list `rows` is still there. The year is the third piece of the date, `row['Fecha'].split('/')[2]`. First an empty dictionary, then the loop; after the last line of the loop we press **Enter** once more, on an empty line.

```python
by_year = {}
```

```python
for row in rows:
    year = row['Fecha'].split('/')[2]
    by_year[year] = by_year.get(year, 0) + int(row['Número de incidencias'])

```

```python
by_year
```

```
{'2012': 39, '2013': 940, '2014': 1688, '2015': 1586, '2016': 1490, '2017': 2170, '2018': 2705, '2019': 3373, '2020': 2463, '2021': 2327, '2022': 2081, '2023': 3956, '2024': 3385, '2025': 3210, '2026': 4048}
```

For 2012 (from 15 June) the table has 39 records, for 2013 it has 940, and after that between 1,490 and 4,048 a year. It seems the way of recording changed in the first years. So growth from year to year cannot be read as growth in falling trees, and years are best compared from 2014 on.

**The sums agree.** Each record of the table, one incident entered under one type, stands in exactly one row and in one municipality. So both the sum by type and the sum by municipality must give the same total. Both gave 35,461 records. Distinct incidents are as many or fewer: one incident could be entered under two types, so there are between 25,908 and 35,461. In Lena the sum by type is 195 + 330 + 27 + 55 + 10 = 617. This is the same number as the selection of the Lena rows in building block 3, reached by another route.

**Rows are not records of incidents.** Lena has 584 rows and 617 records. The difference comes from the rows where on one day, in one place and of one type there is more than one record. If we had counted rows, Lena would have "lost" 33 records.

## Did you know

In Lena most calls are of the type "tree or branch on a road or vehicle", 330 of 617. Trees on the wires are only 10. This does not mean that trees rarely fall on lines. A person who has a tree lying across the road calls 112. A tree on a wire in a forest is most likely noticed first by the electricity company itself, from the loss of voltage, and the calls about outages probably go mainly to the company too. This is our explanation, not data. The 112 table shows where 112 was called in a storm because of trees on roads. How many lines the storm damaged, it does not show. That is exactly why it cannot be retold as "617 trees fell".

## Programmer's secrets

**Someone else's file: the header first.** Before counting, we look at `fieldnames`: the separator, the BOM and typos in the column names are visible in the very first line.

**Acceptance here too.** The list of columns we expect is written in the script, and the comparison runs before the calculation. If the service sends a new table with a renamed column, the script stops with an address instead of counting nonsense.

**We check a selection by a number.** After every selection of rows we look at `len`. An empty list caused by a small letter gives no error.

**Dates as year-month-day.** In this form dates are compared and sorted as texts. Any date we are going to compare we turn into this form straight away.

**The source attribution goes into the output.** The last line of the prologue script prints the SEPA attribution. It will be in any output we copy into a report.

**The data lie next to the book.** The table on which the lesson stands lies in the repository of the book itself, with a description and a checksum. If any other website disappears, the lesson can still be repeated.

## New terms

| Term | What it is in plain words |
|---|---|
| delimiter | the character between the cells of a CSV; set with `csv.DictReader(f, delimiter=";")` |
| `fieldnames` | the column names that `DictReader` took from the first line |
| BOM | the invisible character at the start of some UTF-8 files; in the output of Python, `\ufeff` |
| `utf-8-sig` | an encoding: UTF-8 with the BOM mark at the start removed |
| unpacking | `day, month, year = ...`: the pieces are laid out into several names at once |
| lexicographic order | texts are compared character by character from left to right |
| ISO date | `2012-06-15`: in this form dates are compared as texts |
| received data | data that a service sent in reply to a request; the conditions of their use are written in its reply |

## If something goes wrong

All the messages are from Python 3.12 inside QGIS 4.4.

**All the columns stuck together into one** – there is no message, but `len(reader.fieldnames)` equals 1, and in the prologue script the acceptance steps in:

```
ValueError: sepa_112_trees_powerlines_2012_2026.csv: the columns must be ['Fecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias'], found ['Fecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias']
```

`delimiter=";"` has been forgotten.

**`KeyError: 'Fecha'`**, although the column is there: the file was read in `utf-8`, and the column is called `'\ufeffFecha'`. The encoding `utf-8-sig` is needed.

**`KeyError: 'Numero de incidencias'`**: the column name lacks the accent. We copy the name from `reader.fieldnames` rather than typing it from memory.

**Lena: 0 incidents in 0 rows** – there is no message. The name of the municipality is written differently from the table: `"lena"` or `"LENA"` instead of `"Lena"`. `list(by_municipality)` gives the list of all the names.

**`FileNotFoundError`**: the 112 table is not in `data` of the workspace, or the name got `.txt` at the end when it was downloaded. We look in Finder (on Windows, in File Explorer; on Linux, in the file manager) and check `calls_file.exists()`.

**`ValueError: too many values to unpack`** or **`not enough values to unpack`** on the line with `split("/")`: a date is not written as day/month/year. The 112 table has no such rows. If the error appears, the file is a different one.

**`ModuleNotFoundError: No module named 'linereach_core'`**: the prologue script was saved somewhere other than `scripts`, next to the core, or was run unsaved. If the core is already in memory, an unsaved script stops with another message: `spec not found for the module 'linereach_core'`.

## Your data

The 112 table covers all 78 municipalities of Asturias. In the prologue script, change the line `municipality = "Lena"` to your own municipality, written as it stands in the table, and run it. Take care: three names in the table are written differently from other open data, for example "Franco (El)" instead of "El Franco" [1]. If the municipality is not in Asturias, its 112 service has its own data and its own conditions: they have to be requested and read before the first calculation.

## Three questions to think about

1. Why does Lena have 584 rows but 617 records of incidents?

:::{dropdown} Answer
A row of the table is a day, a place and a type, and the column "Número de incidencias" holds the number of such records of incidents. Where there is more than one, there is one row but several records. So the total is the sum of the column, not the number of rows.
:::

2. Why reorder a date into year-month-day if it can be read as it is?

:::{dropdown} Answer
Python compares texts character by character from left to right. In the day/month/year form the day is compared first, and `'01/01/2026'` turns out to be "smaller" than `'15/06/2012'`. In the year-month-day form the year is compared first, then the month, then the day – which is exactly the order of dates. Then `min` and `max` give the first and the last date correctly.
:::

3. Why does the prologue script read a number through `core.to_number` and not simply through `int`?

:::{dropdown} Answer
On an empty cell or a cell with a letter, `int` stops with a message that names neither the file nor the line. `to_number` from the core removes the spaces, honestly returns an empty cell as `None`, and stops on something that is not a number with the address "file, line". In a table of 32,847 rows, the address is the only way to find the bad one quickly.
:::

## Three exercises

1. The prologue tells of 28 October 2018: early snow fell in the mountains of Asturias. How many calls about trees and lines did the 112 service take that day across Asturias, and how many in Lena? Run the prologue script and count in the console: after **Run Script** its list `rows` stays in the console.

:::{dropdown} Answer
```python
sum([int(row['Número de incidencias']) for row in rows if row['Fecha'] == '28/10/2018'])
```

```
259
```

```python
day_rows = [row for row in rows if row['Concejo'] == 'Lena' and row['Fecha'] == '28/10/2018']
```

```python
len(day_rows)
```

```
15
```

```python
sum([int(row['Número de incidencias']) for row in day_rows])
```

```
20
```

For that day there are 259 records of incidents across Asturias, and in Lena 20, in 15 rows. We compare the date as text in the form in which it stands in the table, `'28/10/2018'`: here we look for an exact match, not an order, and no reordering is needed. The conditions in the selection are joined by the word `and`: a row goes into the list only if both are true.
:::

2. Read the bands file with the core function `read_bands` and find out which band a building at exactly 50 m and a building at 49.99 m fall into.

:::{dropdown} Answer
After **Run Script** the console has `core` and `project_folder`. We type the commands one at a time.

```python
bands_file = project_folder.parent / 'linereach' / 'config' / 'distance_bands.csv'
```

```python
bands = core.read_bands(bands_file)
```

```python
core.band_for_distance(50.0, bands)
```

```
4
```

```python
core.band_for_distance(49.99, bands)
```

```
3
```

50 m is the lower boundary of the fourth band, and it belongs to that band. 49.99 m is less than the upper boundary of the third band, 50, so it is the third.
:::

3. How many minutes does a `primary` road segment 6 km long take? Take the speed from the core's dictionary of speeds, and work out the time with the core function.

:::{dropdown} Answer
```python
core.segment_minutes(6, core.road_speeds_kmh['primary'])
```

```
4.5
```

For `primary` the speed is 80 km/h: 6 / 80 × 60 = 4.5 minutes. This is almost always a lower bound: on a real road a lorry usually goes slower than the limit; the exceptions are in assumption A7.
:::

## Notes and sources

1. Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias, reply to a request for access to information, 24.11.2026: the number of incidents by day, municipality, locality and type, 15.06.2012–19.11.2026. Attribution: "Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026." An unchanged copy in the book's repository and a description of the file (number of rows, separator, BOM, how to read the numbers, differences in names, checksum): <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/README.md>
2. Python Software Foundation, "csv — CSV File Reading and Writing": `DictReader`, `fieldnames`, the parameter `delimiter`. <https://docs.python.org/3/library/csv.html>
3. Python Software Foundation, "codecs — Codec registry and base classes", section Encodings and Unicode: the encoding `utf-8-sig` and the BOM mark. <https://docs.python.org/3/library/codecs.html#encodings-and-unicode>
4. Python Software Foundation, "The Python Language Reference", 6.10.1 Value comparisons: texts are compared character by character, lexicographically. <https://docs.python.org/3/reference/expressions.html#value-comparisons>
5. Python Software Foundation, "datetime", `date.isoformat`: a date in the form `YYYY-MM-DD` (ISO 8601). <https://docs.python.org/3/library/datetime.html#datetime.date.isoformat>
6. Python Software Foundation, "The Python Tutorial", 5.3 Tuples and Sequences: sequence unpacking. <https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences>
