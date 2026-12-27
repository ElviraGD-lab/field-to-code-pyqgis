---
title: "Settings files"
---

## Where we left off

The tool folder `linereach` holds five documents: the specification, the version plan, the assumptions, the rules of checking and the data register. The specification, in its inputs section, names three settings files besides the data layers. Two of them are due now: `config/distance_bands.csv` with the boundaries of the distance bands and `config/road_speeds.csv` with the road speeds. The third, the urgency matrix `config/urgency_matrix.csv`, we will create when we have travel times. And in assumption A7 we promised that each speed would have a source. Neither of the first two files exists yet.

## What we want to know

Today a folder `config` with the first two files appears in the tool folder. For this we look at the CSV format: how to write a table as plain text that a person, an editor and a program will all understand the same way. And for the speeds we find an answer that can be cited: which speed to take on each road and why. At the end we update assumption A7: now we know where the speeds come from and which way they shift the time.

## First, one picture to correct

It seems simpler to write the numbers straight into the code: the line `speed = 80`, and that is it.

**In short:** a number in the code is hidden; a number in a settings file is visible and can be changed without editing the code.

An example. The rules of checking include a robustness check: recalculate the result with other speeds and see whether it changes much.

| | Speeds in the code | Speeds in a settings file |
|---|---|---|
| We need to recalculate with other speeds | we look for the numbers in the code and edit the code | we put in a different file |
| Someone asks where 80 km/h comes from | we read the code and hope to find a comment | next to the number is a column with its source |
| The tool is run in another country | we rewrite the code | we write our own file |

A surveyor knows this from the total station. We enter the prism constant, the temperature and the pressure into the instrument as settings. The instrument is the same, but the settings are different for each prism and each day, and the field book records which ones were entered. A settings file is the same kind of entered constants for the tool, only with their origin written down.

## The CSV format

**In short:** CSV is a table as plain text: one line is one record, commas separate the cells, the first line holds the column names.

CSV stands for comma-separated values. Here is a small table in this format:

```
band,from_m,to_m
1,0,10
2,10,25
```

It reads just as it would on paper. The first line holds the column headings: the band number, from how many metres, up to how many. Each following line is one band. The format is described in the document RFC 4180 [4]. We need three rules from it, and the fourth, about the decimal point, we add ourselves: the RFC says nothing about how numbers are written.

1. **Every line has as many cells as the header.** Even if a cell is empty.
2. **An empty cell is nothing between commas.** The line `5,100,` means: band 5, from 100 metres, no upper boundary.
3. **If the text of a cell contains a comma, the cell is put in double quotation marks.** Otherwise the comma cuts the cell in two. It is simplest to do without commas in the text, and in our files that is what we will do.
4. **The decimal part of a number is separated by a point, not a comma.** `2.5`, not `2,5`: the comma is already taken; it divides the cells.

We go through the rules with an example. We add a fourth column to the table, `label`, with a short label for the band: the header becomes `band,from_m,to_m,label`. Here are two lines of such a table with something wrong in them:

| Line | What is wrong | How it should be |
|---|---|---|
| `3,25,50,close, near` | a comma inside the text: five cells instead of four | `3,25,50,close or near` |
| `4,50,100` | three cells, but four in the header | `4,50,100,near` |

Why do we write CSV in VS Code and not in Excel? When saving as CSV, Excel takes the separator from the system's regional settings. In European countries the comma usually serves as the decimal sign, so there the separator becomes a semicolon [5]. Spain is just such a country. A file from Spanish Excel can easily come out like this:

```
band;from_m;to_m
1;0;10
```

A person reads it without trouble, but a program that expects commas sees one long cell in each line. In a code editor we see exactly the characters we typed, and there is no such surprise.

## The first file: distance bands

We open the tool folder `linereach` in VS Code. In the **Explorer** panel we move the mouse over the name of the folder, press **New Folder…** and name the folder `config`. We select it, press **New File…** and name the file `distance_bands.csv`.

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

Four columns: the band number, the lower boundary in metres, the upper boundary in metres and a short label for tables and maps. The unit is written right in the column name, `_m`: then nobody will ask whether these are metres or feet.

This file is a settings file: it holds the numbers the calculation depends on. From here on we call it the **bands file** until the end of the book.

We note the last line. The fifth band has no upper boundary, and the cell `to_m` is empty: between `100` and `beyond` there are two commas in a row.

The file does not say where these boundaries come from, and that is not an oversight. The boundaries are our decision, and its reason is already written in assumption A3: the first band is twice as wide as the maximum positional error of a line in BTN. The settings file keeps the numbers, and the assumptions keep the reasons.

The rule by which a building falls into a band is written in the specification: the lower boundary belongs, the upper one does not, `from_m <= distance < to_m`. For this rule to work, the file has to meet three conditions. We check them by eye:

| Condition | How to check | Ours |
|---|---|---|
| the first band starts at zero | `from_m` in the first line | 0 |
| no gaps or overlaps between bands | `to_m` of each line equals `from_m` of the next | 10 = 10, 25 = 25, 50 = 50, 100 = 100 |
| the last band is open at the top | `to_m` in the last line is empty | empty |

If the second line had `12,25`, a building at 11 metres would fall into no band. If it had `8,25`, a building at 9 metres would fall into two at once. That is why the code will later check exactly these three conditions when it reads the file, and for now we check them ourselves.

## The second file: road speeds

There are three questions here, and we answer them in turn.

### Question one: the speed of which vehicle?

**In short:** we calculate the time for the main fire engine, a lorry with water and a pump, and take the lorry speed limits for it.

Spanish law divides speed limits by type of vehicle: cars have their column, buses theirs, and lorries and vans theirs, which is the lowest [1]. Fire engines vary: under the European standard EN 1846-1 they are divided into classes by mass, the light class starts at 3 tonnes, the medium goes up to 16 tonnes, the heavy is over 16 tonnes [6]. We calculate the time for the main one, a tanker with a pump. It is a lorry, and for it the "lorries" column applies. This is our choice: if the station sends a vehicle that the law treats as a car, its limits are higher. We will write the choice into the assumption.

### Question two: where to take the speed from?

**In short:** from the speed limits of the Reglamento General de Circulación (RGC); the real speed is no higher than the limit, so the time from the limits is a lower bound.

First, one more picture to correct. A speed limit is not the speed at which a vehicle travels. It is an upper bound: faster is not allowed, slower is allowed and often necessary. On a mountain road in Lena a lorry will go noticeably below the limit.

But it is exactly this that makes the limit convenient for us. We have already promised to calculate the travel time as a lower bound (assumption A6). If on every road we put a speed no lower than the real one, the time comes out no greater than the real one. That is, a lower bound, as promised.

We compare two buildings. Building A is reached by the autovía towards Mieres, the municipality next to Lena. Autovía and autopista are the Spanish fast roads with a separate carriageway for each direction and no junctions on the level; we keep their Spanish names, as in the law. Building B is reached by a narrow road into the mountains.

| Road | Real speed | Speed in the file | Time from the file |
|---|---|---|---|
| building A: the autovía to Mieres | about the limit | the limit | close to the real one |
| building B: a narrow road into the mountains | noticeably below the limit | the limit | less than the real one |

For building A the time is almost right. For building B it is understated, and we know which way the error goes. An error with a known direction, as we agreed, is knowledge too.

The limits themselves are written in the RGC. We read it in the consolidated text, that is, with all the amendments worked in, on the website of the BOE, Spain's official gazette [1]. For lorries outside built-up areas, article 48.1.a:

| Road type | Limit for lorries |
|---|---|
| autopista and autovía | 90 km/h |
| conventional road (convencional) | 80 km/h |
| unpaved road (article 48.1.f) | 30 km/h |

In built-up areas, article 50.1, the limits are the same for all vehicles:

| Street | Limit |
|---|---|
| a single platform for vehicles and pedestrians | 20 km/h |
| one lane in each direction | 30 km/h |
| two or more lanes in each direction | 50 km/h |

These urban limits appeared in 2020: they were introduced by Real Decreto 970/2020 and have applied since 11 May 2021 [1][2].

And one honest proviso. A fire engine on a call is a priority vehicle. Article 68 of the RGC allows such vehicles, on their own responsibility and provided they endanger nobody, to depart from the rules of title II [1]. Speed belongs to this title. So by law a fire engine may drive faster than the limit. Where it really does, our time is greater than the real one and is no longer a lower bound. A heavy lorry on the mountain roads of Lena is unlikely to drive faster than the limit often, but this is our judgement, not a measurement. So it goes into the assumption, and the robustness check will recalculate the time with higher speeds as well.

### Question three: what road type does an OpenStreetMap class correspond to?

**In short:** an OSM class speaks of a road's role in the network, not of its legal type, so the correspondence between them is our decision, and we make it by one rule.

Our roads come from OpenStreetMap, and each has the tag `highway` with a class: `motorway`, `primary`, `tertiary`, `residential`… The description of this tag says directly that the value shows the road's role and importance in the network, and that official classifications serve as a guide but usually do not match the OSM classes exactly [3]. So an OSM class can be translated into a road type from the law only by a decision of ours.

So that the decision is not arbitrary, we adopt one rule: **if an OSM class can mean two legal types, we take the one with the higher limit.** Then the time stays a lower bound everywhere.

We go through the classes:

| OSM class | What road type it can be | Limit |
|---|---|---|
| `motorway` | autopista or autovía | 90 |
| `trunk` | autovía or conventional road: we take the higher | 90 |
| `primary`, `secondary`, `tertiary`, `unclassified` | conventional road | 80 |
| `road` | class unknown: conventional road | 80 |
| `residential` | street with one or two lanes: we take the higher | 50 |
| `track` | unpaved road | 30 |
| `living_street` | street with pedestrian priority | no limit of its own found |
| `service` | access road, yard, car park | no limit of its own |

Slip roads, the classes ending in `_link`, get the limit of their road: a slip road off an autovía is part of the autovía.

Two rows call for honesty. For `living_street` different sources give different limits, and we could not check it against the text of the law. And `service` has no limit of its own at all. For both classes we put 20 km/h and say plainly in the file that this is our choice, not the law. This is exactly what we promised in A7: where there is no source, the file says so.

And one more place where we do not apply the rule literally. Some forest and field roads, `track`, are paved. By the rule "we take the higher" they should get 80 km/h, like a conventional road. But 80 km/h on a forest road is no longer a bound but a fantasy. So `track` gets 30 km/h, the limit for an unpaved road. On a paved `track` our time may turn out greater than the real one. We will write this into the assumption too.

### Writing `road_speeds.csv`

We create the second settings file, `road_speeds.csv`, in the folder `config`. We call it the **speeds file** until the end of the book. Four columns: the OSM class, the speed, the legal road type and the source. There is not a single comma in the text; colons stand in their place, and quotation marks will not be needed.

```
road_class,speed_kmh,legal_type,source
motorway,90,autopista or autovía,RGC art. 48.1.a
motorway_link,90,autopista or autovía,RGC art. 48.1.a
trunk,90,autovía or conventional road: higher limit,RGC art. 48.1.a
trunk_link,90,autovía or conventional road: higher limit,RGC art. 48.1.a
primary,80,conventional road,RGC art. 48.1.a
primary_link,80,conventional road,RGC art. 48.1.a
secondary,80,conventional road,RGC art. 48.1.a
secondary_link,80,conventional road,RGC art. 48.1.a
tertiary,80,conventional road,RGC art. 48.1.a
tertiary_link,80,conventional road,RGC art. 48.1.a
unclassified,80,conventional road,RGC art. 48.1.a
road,80,unknown: conventional road assumed,RGC art. 48.1.a
residential,50,urban street: higher limit,RGC art. 50.1.c
track,30,unpaved road,RGC art. 48.1.f
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

## Updating assumption A7

In `docs/ASSUMPTIONS.md` we replace section A7 and change the version line at the top: `Version 0.2` and today's date. The assumption has become more precise, and that should be visible from the version.

```markdown
## A7. Road speeds are a setting

The speed for each road class is in `config/road_speeds.csv`, with its source. Speeds are the legal limits for lorries (Reglamento General de Circulación, RGC, articles 48 and 50): the main fire engine, a tanker with a pump, is a lorry. Where an OSM class can be more than one legal road type, the higher limit is taken. Two classes have no legal limit of their own (`living_street`, `service`); their values are our choice and the file says so.

**Effect.** Travel time is **understated** wherever the engine drives below the limit. Two exceptions: priority vehicles in an emergency may exceed the limits (RGC article 68), and a paved `track` is counted at the unpaved limit of 30 km/h. There the time may be overstated.

**Check.** Robustness: recalculation with other speeds, lower and higher.
```

## Checking the result

First the format. We open each file and run our eyes down the lines: each has as many commas as the header. In `distance_bands.csv` there are three commas in every line, and in `road_speeds.csv` three as well. The empty cell in the fifth band shows as two commas in a row.

Then the three band conditions from the table above: a start at zero, no gaps, the last band open at the top.

Then the meaning of the speeds. We go through the lines of `road_speeds.csv` and check for each one that the column `source` holds either an article of the law or the words "none: our choice". There must be no empty sources.

And the last check, one road by hand. A `tertiary` stretch 2.4 km long at 80 km/h:

```
2.4 / 80 * 60 = 1.8 minutes
```

Kilometres divided by kilometres per hour give hours, and multiplying by 60 gives minutes. If the lorry went 40 km/h there, it would come to 3.6 minutes. Our time is smaller, as a lower bound should be.

The tree of the tool folder is now:

```
linereach/
├── CHECKS.md
├── config/
│   ├── distance_bands.csv
│   └── road_speeds.csv
└── docs/
    ├── ASSUMPTIONS.md
    ├── DATA.md
    ├── ROADMAP.md
    └── SPEC.md
```

Our settings files are also in the LineReach repository, and our own files can be compared with them [7].

## Did you know

Urban speed limits in Spain changed quite recently. Until 2021, on most urban streets one could drive at 50 km/h. Real Decreto 970/2020 lowered the limit to 30 km/h on streets with one lane in each direction and to 20 km/h on streets with a single platform for vehicles and pedestrians [2]. For the tool this is a good example of why a speed is not written into the code. The law changed – we edit one line in the file, give the new article, and from then on all calculations follow the new law.

## Programmer's secrets

**Units in the column name.** `from_m`, `speed_kmh`. A column `speed` without units will be read as miles per hour a year from now.

**Numbers in the settings file, reasons in the documents.** The band boundaries are in the CSV, and why they are what they are is in assumption A3. There is no need to squeeze a paragraph of reasoning into a table cell.

**"Our choice" is a source too.** A value without a law behind it is nothing to be ashamed of if it is honestly labelled. What is shameful is an invented number that looks just like one taken from the law.

**One rule instead of sixteen decisions.** "If a class can be two types, we take the higher limit" is one sentence, and with it anyone can check any line of the file.

## New terms

| Term | What it is in plain words |
|---|---|
| CSV (comma-separated values) | a table as plain text: lines are records, commas are cell boundaries, the first line holds the column names |
| header | the first line of a CSV with the column names |
| delimiter | the character between cells; ours is a comma |
| settings file | a file with the numbers the calculation depends on, kept apart from the code |
| speed limit | the highest permitted speed; the real speed may be lower |
| priority vehicle | an emergency vehicle on a call with its signals on |
| RGC | Reglamento General de Circulación, the Spanish road traffic regulations |
| `highway` | the OpenStreetMap tag with the class of a road by its role in the network |

## If something goes wrong

**A semicolon instead of a comma.** The file was opened and saved in Excel with Spanish settings. We open the file in VS Code and look at the separator. We fix it in VS Code, not in Excel.

**A decimal comma.** `2,5` in a CSV turns into two cells, `2` and `5`. We write `2.5`.

**An extra comma in the text.** The label `close, near` is cut into two cells. We replace the comma with a word or a colon.

**A missing empty cell.** In the last line of the bands someone wrote `5,100,beyond 100 m`: the label slid into the column `to_m`, and no cell was left for the label. Two commas in a row are needed: `5,100,,beyond 100 m`.

**A space after a comma.** `1, 0, 10` looks neater, but the cells will hold strings with a leading space. We write without spaces.

**The file got the name `road_speeds.csv.txt`.** This happens if the file was created in a simple Windows text editor. We create files in VS Code.

## Your data

The speeds depend on a country's law, and ours is the same for the whole of Spain, so the speeds file will suit any Spanish municipality. But look at two places with your own territory in mind. If your municipality has many paved forest and field roads, the `track` exception weighs more than in Lena. And if the fire station sends a vehicle that the law treats as a car or a pick-up, another column of the law applies to it: 120 km/h on autopista and autovía and 90 km/h on a conventional road [1]. Write this decision into assumption A7; do not quietly edit it in the file.

## Three questions to think about

1. Why does the travel time from speed limits come out as a lower bound?

:::{dropdown} Answer
Because the real speed on a road is no higher than the limit, and on narrow and mountain roads it is noticeably lower. Time is length divided by speed: the higher the speed, the smaller the time. So the time from the limits is no greater than the real one. There are two exceptions, and they are written in A7: a priority vehicle may drive faster than the limit, and we count a paved `track` at 30 km/h.
:::

2. Why are decimal numbers in a CSV written with a point?

:::{dropdown} Answer
Because in a CSV the comma is already taken: it separates the cells. A program will read the number `2,5` as two cells, `2` and `5`.
:::

3. Why does `road_speeds.csv` have a `source` column if we write the reasons in the documents?

:::{dropdown} Answer
Because each speed is taken from its own place, and the link "number – where it comes from" should be visible in the same line. General reasons, like the rule "we take the higher limit", are written in A7. But a specific article of the law, or the words "our choice", stand next to the specific number.
:::

## Three exercises

1. The route from a fire station to a building runs along 6 km of `primary` and 1.5 km of `residential`. Calculate the travel time from our speeds file.

:::{dropdown} Answer
We calculate as for the `tertiary` stretch in the check: length divided by speed and multiplied by 60. The speed of `primary` is 80 km/h, and of `residential`, 50 km/h.

```
6 / 80 * 60 = 4.5 minutes
1.5 / 50 * 60 = 1.8 minutes
4.5 + 1.8 = 6.3 minutes
```

In all, 6.3 minutes. This is a lower bound: in real life it will most likely take longer.
:::

2. By the file `distance_bands.csv` and the rule "the lower boundary belongs, the upper one does not": which band will a building exactly at 25 metres fall into? And exactly at 100?

:::{dropdown} Answer
The building at 25 metres: 25 does not belong to the second band, because it is its upper boundary, but it belongs to the third, because it is its lower one. So the third band. The building at 100 metres falls into the fifth: for the fourth, 100 is the upper boundary, and for the fifth the lower one.
:::

3. This piece of the bands file has three format errors. Find and fix them.

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close, almost under
3,25,50
4,50,100,near
5,100,beyond 100 m
```

:::{dropdown} Answer
The errors are in the lines of bands 2, 3 and 5. In band 2 the comma inside the label has cut it into two cells: five cells instead of four. In band 3 there are three cells: the label is missing. We have added it; and if there were no label at all, the line would still end with a comma, `3,25,50,`, because an empty cell has to be marked too. In band 5 the empty cell `to_m` is missing, and the label has slid into its place. The corrected file:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close: almost under
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

The check is the same as before: every line has three commas, like the header.
:::

## Notes and sources

1. Real Decreto 1428/2003, Reglamento General de Circulación, consolidated text: articles 48 (speed limits outside built-up areas, 48.1.a and 48.1.f), 50 (urban streets and travesías), 68 (priority vehicles). BOE-A-2003-23514. <https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514> (accessed 06.12.2026).
2. Real Decreto 970/2020, de 10 de noviembre, por el que se modifican el Reglamento General de Circulación y el Reglamento General de Vehículos. BOE-A-2020-13969. <https://www.boe.es/eli/es/rd/2020/11/10/970>
3. OpenStreetMap Wiki, Key:highway: the value shows the role and importance of the road in the network; official classifications usually do not match the OSM classes. <https://wiki.openstreetmap.org/wiki/Key:highway> (accessed 06.12.2026).
4. Y. Shafranovich, "Common Format and MIME Type for Comma-Separated Values (CSV) Files", RFC 4180, 2005. <https://www.rfc-editor.org/rfc/rfc4180>
5. Microsoft Q&A: when saving as CSV, Excel takes the separator from the Windows regional settings; in European countries this is usually a semicolon. <https://learn.microsoft.com/en-us/answers/a/11242502> (accessed 06.12.2026).
6. DIN EN 1846-1:2011, Firefighting and rescue service vehicles — Part 1: Nomenclature and designation, description of the standard: mass classes L (from 3 t), M (up to 16 t), S (over 16 t). <https://www.din.de/en/wdc-beuth:din21:135920475> (accessed 06.12.2026).
7. LineReach, settings files `config/distance_bands.csv` and `config/road_speeds.csv`, for comparison. <https://github.com/ElviraGD-lab/linereach>
