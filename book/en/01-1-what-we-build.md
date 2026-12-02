---
title: "What we build and for whom"
---

## Where we left off

So far we have a question – which residential buildings stand close to overhead power lines, and how long does help take to drive to them – and a place where we will answer it: the municipality of Lena in Asturias. The future tool has a name, LineReach, and a repository that holds nothing but documents. There is no code, and we have not opened QGIS yet.

## What we want to know

In this lesson we write no code. We agree on what exactly the code will have to do: what the tool receives as input, what it produces, for whom, and what it will not do. An agreement written down is called a specification, and by the end of the lesson we will have one, about a page long.

## Why we do not start with code

The first impulse is understandable: open QGIS, load the lines and the buildings and see what comes out. That is what we did when we were estimating whether this project would work at all, and the trial calculation was useful: it became clear that the data exist and that the calculation runs in principle. But on the way we had to decide several things that have nothing to do with programming – which buildings to count as residential, where to measure the distance from, from whom to calculate the travel time. We decided these as we went, and the decisions stayed inside the code. If a month later somebody had asked why we have 4,183 buildings and not 5,155, the answer would have had to be hunted for through the lines of the program.

So it is more convenient to write such decisions down separately and in words. LineReach has the file `docs/SPEC.md` for this [1]; a document of this kind is called a specification. And there is a rule we will keep for the whole book: if the book, the code and the specification disagree on something, the specification is corrected first, and everything else after it. Then for the question "what is the tool supposed to do, anyway" there is always one place where the answer is.

## What stands behind each word of the question

If we read our question slowly, five decisions are hidden in it, and they are worth going through one by one.

**Residential buildings.** In the cadastre every building has its main use recorded. The file for Lena dated 21 August 2026 has 5,155 buildings, and by use they are distributed like this [2]:

| Use (as in the data) | Buildings |
|---|---|
| `1_residential` | 4,183 |
| `3_industrial` | 485 |
| `4_3_publicServices` | 110 |
| `4_2_retail` | 61 |
| `2_agriculture` | 56 |
| `4_1_office` | 4 |
| not stated | 256 |
| total | 5,155 |

We take only `1_residential`, that is, 4,183 buildings. This is not the only reasonable choice: there is housing in buildings whose main use is something else, too, and below we will count how much of it there is. But the rule "residential only" is simple, easy to check and easy to explain, and for a first version that matters more.

What we will count is not buildings but dwellings, that is, flats and detached houses: the cadastre records their number for every building. People, however, the cadastre does not know. Five may live in one flat and nobody in another, if it is a summer house. So in the results we write "dwellings" and do not convert them into people.

**Close.** The simplest thing would be to take the distance from the regulation for overhead lines, ITC-LAT 07. The regulation forbids building in the strip beneath the conductors plus a margin on each side, and the margin is calculated like this [3]:

```
strip_m = max(3.3 + d_el, 5.0)
```

Here `strip_m` is the margin to the side of the outermost conductor, in metres. `d_el` is the electrical distance from the table in the regulation; it depends on the voltage of the line. And `max(…, 5.0)` means that the margin is never less than five metres. If we put in the numbers from the table, we get 5.0 m for all lines up to 220 kV and 6.1 m for 400 kV.

At first that is exactly what we were going to do, and only later did we see the problem. The difference between the weakest and the most powerful line is 1.1 metres, while the line itself is drawn on the map with an error of several metres: according to the specification of the BTN database, the root mean square positional error is 3 metres, and the maximum is 5 metres [4]. Dividing buildings by a boundary that is thinner than the error of the map itself means displaying a precision we do not have. So we sort the buildings into five distance bands: up to 10 metres, from 10 to 25, from 25 to 50, from 50 to 100 and beyond one hundred. A building in the first band does not thereby breach the regulation – it is simply a place worth a closer look.

**Overhead lines.** Here it is more honest to say straight away what we do not know. In open data a line is just a line, and whether it runs on towers or lies underground is not always recorded. We cannot fix that, so the specification says exactly this: the tool does not claim that every line on the map is overhead.

**Help.** We calculate the route from fire stations. Other services come to help as well, but fire stations have permanent addresses from which a route can be calculated, and to begin with that is enough for us.

**How long the drive is.** This is the time by road from the nearest station to the building, separately by day and by night, because not all stations work at night. This time is always smaller than the real one: we calculate only the road itself, without taking the call and assembling the crew, without snow and fallen trees. So in the specification it is called a lower bound, and it must not be passed off as the arrival time.

## Who will look at the result

Our calculation is, in essence, a single one: for each residential building, the distance to a line and the time in which it can be reached. But different people will look at it, and each is better served by a different cut.

The engineer of the distribution company needs not the building but the line. He decides which line sections to inspect and clear first, so he needs the line cut into sections and, for each section, how many dwellings are nearby and how long the drive to them is.

The firefighters and the 112 service need the buildings themselves: which ones stand by the lines and at the same time furthest from a station.

The municipality needs the picture by territory – in which of its parts both conditions come together – and a map that can be shown to residents without revealing who lives where.

Out of these three people came the first three outputs. Three more we added for other reasons. Here are all six:

| No. | What | In what form | For whom |
|---|---|---|---|
| 1 | Residential buildings: distance to a line, distance band, number of dwellings, travel time, urgency class | GeoPackage | firefighters, 112 |
| 2 | Line sections: dwellings nearby, longest travel time, urgency class | GeoPackage | distribution company |
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Zone grid, without individual buildings | GeoTIFF | municipality, everyone |
| 5 | Completeness map of the line data | GeoPackage | everyone |
| 6 | Run report: which data, of which date, which version of the tool, which settings | text | whoever repeats the calculation |

The zone grid is the same picture as the table by sub-area, only in even cells; it can be published, because no individual building is visible in it. The completeness map is needed because we take the lines from two sources, and they do not always agree: where one shows a line and the other does not, the result can be trusted less, and that has to be visible. The run report is needed for the future. The data change, and when somebody gets different numbers a year from now, the report will show what changed: the date of the data, the settings or the version of the tool.

## What the tool receives

Here one rule matters more than any list: everything that depends on the place comes from outside, and nothing remains in the code that is true only for Lena.

There are six layers at the input: the municipality boundary; the power lines (one layer or several); the residential buildings with the number of dwellings; the roads with the road class; the fire stations with their working hours; and, if needed, the sub-areas – any layer of polygons into which the municipality is divided. And three settings files: the speeds by road class, the boundaries of the distance bands and the urgency matrix.

Buildings and lines we take inside the municipality, but lines also for a kilometre around it, because a line beyond the boundary may turn out to be closer to a building than the lines inside. Roads and fire stations we take with a margin of 20 kilometres: the nearest station and the fastest road may well be in the neighbouring municipality [1].

This strictness is needed for the simplest check there can be: run the tool on another municipality and not touch the code. If something has to be edited, then Lena is still somewhere inside.

## What the tool does not do

We consider this section of the specification very nearly the most important one. If we do not write down what the tool cannot do, sooner or later it will be used for anything and everything.

LineReach does not check whether the regulation for lines is complied with: that takes the real conductors and their sag, not a line on a map. It does not say who will be left without power, because that takes the network diagram, and it is not open. It does not assess electromagnetic fields and does not claim that every line on the map is overhead. And it does not say how likely a fault is: it shows whom it will affect if it happens [1].

## Did you know

While we were counting buildings by use, we also added up the dwellings. In all 5,155 buildings of Lena there are 8,219 of them, and in the 4,183 residential ones 8,196 [2]. So 23 dwellings are recorded in buildings with a different main use, and our rule does not see them. What kind of buildings these are, we have not looked at yet. It is less than three tenths of a per cent, so we keep the rule, but now we know what it costs, in numbers.

## Programmer's secrets

A specification is convenient to write in Markdown format – it is ordinary text in which a hash sign `#` at the start of a line makes a heading and vertical bars draw a table. A file with the extension `.md` opens in any editor, and GitHub shows it as a formatted page, so one and the same specification is convenient both to write and to read.

The first line of the specification carries the version and the date, and with every change they change. This looks like a formality until, a month later, we find ourselves with two different versions in front of us and no way to tell which is newer.

And one more habit: the section "what the tool does not do" is better written straight away, together with the first lines. When the work is already under way, giving up ideas is much harder.

## New terms

| Term | What it is |
|---|---|
| specification | what the tool receives, what it calculates, what it produces and what it does not do |
| input | the data and settings that the tool receives from outside |
| output | the result: what the tool produces |
| dwelling | a flat or a detached house; their number is recorded in the cadastre for every building |
| distance band | one of the five groups a building falls into by its distance to a line |
| travel time | the road only, without taking the call and assembling the crew |
| lower bound | the real value is not less than this |
| line section | a piece of line; we cut the line into such pieces in order to compare them with one another |
| sub-area | any part of the municipality for which totals are calculated |
| run report | which data, version and settings gave this result |
| GeoPackage | a `.gpkg` file that holds layers with geometry and tables |
| GeoTIFF | a `.tif` file with a raster that knows its place on the map |
| CSV | a text file holding a table, where the values in a row are separated by a comma or a semicolon |
| Markdown | a simple text format for documents, an `.md` file |

## If something goes wrong

Errors in a specification give no error messages – they surface later, when fixing them already costs more. Here are the three that occur most often; two of them were ours as well.

The first is an output that nobody is there to look at. It is easy to think up a handsome layer, so for every output in the table we fill in the column "for whom". If there is nothing to put in it, the output is superfluous.

The second is a place hidden in the specification itself. In the first draft we had totals "by parish", and parishes as a unit of division exist only in Asturias and Galicia. With such a specification the tool could not have been run in, for example, Cantabria. We replaced parishes with "sub-areas" – any layer of polygons that the user has [5].

The third is a precision that is not in the data. We started from the boundary of the safety strip in the regulation and only later realised that the difference between these boundaries is smaller than the error of the map. The switch to distance bands is recorded in the rules of checking, with the date and the reason [5].

## Your data

For our own municipality no data are needed yet, only a map and a search engine. Four things are worth finding out: which company distributes electricity there; where the firefighters come from and how many stations are nearby; into which parts the municipality is divided in official statistics (parishes, districts, census sections); and whether there is an open layer of buildings with their use and number of dwellings – in Spain this is the cadastre.

If an answer was found to all four questions, the tool will work on this territory. If to one of them it was not, that is where we will have to start.

## Three questions to think about

1. Why do we count dwellings and not people?

:::{dropdown} Answer
Because the cadastre records the number of dwellings in each building, but how many people live in each dwelling it does not know. We do not pass one off as the other: because of empty and summer houses there may be noticeably fewer people than dwellings.
:::

2. Why does the tool need a run report if it adds nothing to the map?

:::{dropdown} Answer
So that the calculation can be repeated and compared with another one. The data change: the map of lines is edited constantly, the cadastre is updated. Without a record of which data, of which date and with which settings, gave the result, two different answers cannot be explained.
:::

3. What does it mean if the code had to be changed in order to run on another municipality?

:::{dropdown} Answer
That something true only for Lena was left in the code, that is, the main rule of the specification is broken: everything that depends on the place comes in as input. This is not a breakdown but a find: such a spot is fixed and the tool is run again.
:::

## Three exercises

There is no code in this lesson yet, so for now the exercises are on paper and with a calculator.

1. Write a specification for our own municipality in three lines: the question in one sentence; three users and the decision that each of them makes; one thing the tool will not do on this territory.

:::{dropdown} Answer
There is no single correct text, but a good one has three marks. The question has no words that can be understood in two ways: instead of "nearby" there is a distance, instead of "quickly" a travel time. For each user a decision is named, not an interest: not "it is important for the company to know" but "the company decides which sections to clear first". And the refusal is named directly, for example "does not say who will be left without power".
:::

2. The regulation sets the margin by the formula `strip_m = max(3.3 + d_el, 5.0)`, where for a 400 kV line `d_el` is 2.80 m. Calculate `strip_m` for such a line, and then for a line whose `d_el` is 0.22 m.

:::{dropdown} Answer
For 400 kV: 3.3 + 2.80 = 6.1; this is more than 5.0, so `strip_m` = 6.1 m. For the second line: 3.3 + 0.22 = 3.52; this is less than 5.0, so `max` picks 5.0, and `strip_m` = 5.0 m. The second line is 20 kV [3].
:::

3. One building stands 18 metres from a line, a second 25 metres, a third 140. Which band does each fall into? Which of the three cases cannot be settled until we have agreed on the boundaries?

:::{dropdown} Answer
18 metres is the band from 10 to 25, and 140 metres is beyond one hundred. But 25 metres lies exactly on the boundary, and from the words "from 10 to 25" and "from 25 to 50" there is no telling where to put it. A rule is needed, for example this one: the lower boundary belongs to the band, the upper one does not. Then 25 metres falls into the band from 25 to 50. It is exactly such small things that the specification has to settle before the code.
:::

## Notes and sources

1. LineReach, specification, version 0.1 (`docs/SPEC.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. Dirección General del Catastro, INSPIRE Buildings, municipality 33033 (Lena), file `A.ES.SDGC.BU.33033.building.gml`, data version 21.08.2026. The numbers of buildings and dwellings are our count from this file.
3. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: section 5.2, table 15, and section 5.12.2. BOE-A-2008-5269, consolidated text. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (accessed 2 December 2026). Explanations: «Guía Técnica de Aplicación ITC-LAT 07», Ministerio de Industria, edition 2, April 2019.
4. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», section 4.1 «Exactitud posicional»: 4.1.1, root mean square error 3 m; 4.1.2, maximum error 5 m. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026). How LineReach uses this figure: assumptions (`docs/ASSUMPTIONS.md`, A3).
5. LineReach, rules of checking, section «Changes to these rules», entries of 29.11.2026 (`CHECKS.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
