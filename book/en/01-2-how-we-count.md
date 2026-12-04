---
title: "How we count, and how we will know the calculation can be trusted"
---

## Where we left off

We have a one-page specification for LineReach: the question, three users, six outputs, what the tool receives as input and what it does not do. The specification sits in the tool's repository, in the file `docs/SPEC.md`. There is still no code. The specification records *what* the tool calculates, but says almost nothing about *how*.

## What we want to know

This lesson has two questions. The first is how exactly we measure: from what to what we calculate the distance, why we sort buildings into distance bands and where their boundaries lie, and what to do with two sources of lines. The second is how we will later know that the numbers we get can be trusted.

At first sight the second question looks premature: there is nothing to check yet. But it holds the main idea of the lesson: the rules of checking are written down before the first result exists. By the end of the lesson we will have a rule for the distance bands, a list of simplifications with the direction in which each one shifts the answer, and six rules of checking.

## Data for this lesson

| What | Source | Date | Where |
|---|---|---|---|
| Formula and table of the regulation | Real Decreto 223/2008, ITC-LAT 07 | BOE consolidated text | sections 5.2 and 5.12.2 |
| Agreement between OSM and BTN lines in Lena | trial calculation with OpenStreetMap and BTN | 29.11.2026 | `linereach/docs/ASSUMPTIONS.md`, A3 |
| Band boundaries | the tool's settings file | 29.11.2026 | `linereach/config/distance_bands.csv` |
| Rules of checking | rules written down before the calculation | 19.11.2026 | `linereach/CHECKS.md` |

Our distances are always in metres, in the coordinate reference system EPSG:25830 (ETRS89 / UTM, zone 30 north). This is a projection in which Lena lies entirely and in which a distance on the map is metres on the ground, with an error small enough to ignore for our purposes. If we calculated in degrees, the "distance" would come out in fractions of a degree, and a degree of longitude there is not the same number of metres as a degree of latitude.

## Distance: from what to what

We start with the building. In the cadastre a building has an outline, and we measure the distance from the outline, that is, from the nearest wall, not from the centre of the building. The difference is not academic. For a long building the centre may stand fifteen to twenty metres further from the line than its end wall, and then a building that almost touches the line would, measured from its centre, fall into the second or third band.

Now the line. In open data an overhead line is a single stroke, drawn roughly along the axis, from tower to tower. The conductors, however, hang on crossarms to the sides of the axis, and on powerful lines the outermost conductor can be noticeably off to one side. So the real distance from a building to the nearest conductor is smaller than what we get to the stroke on the map. We cannot correct this: open data do not store the geometry of the crossarms. But we know which way we are wrong: buildings are in reality closer to the conductors than the calculation shows, and this matters most for the most powerful lines [3, A2].

## Why distance bands and not the boundary from the regulation

The regulation for overhead lines forbids building in the strip beneath the conductors, widened on each side by a margin [1, § 5.12.2]:

```
strip_m = max(3.3 + d_el, 5.0)
```

In the regulation itself this formula is written as `Dadd + Del`. Del is the smallest distance through the air at which a live conductor still does not discharge to an earthed object. Dadd is an addition to it, so that a person or an object does not end up closer than Del to the conductor; it is 3.3 m [1, § 5.2 and 5.12.2]. In our code these will be `d_el` and the number 3.3, while `max(…, 5.0)` says that the margin is never less than five metres.

Del depends on the voltage, and the regulation gives it in table 15 by the highest voltage of the network `Us` [1, § 5.2]:

| Line | `Us`, kV | `d_el`, m | `3.3 + d_el`, m | `strip_m`, m |
|---|---|---|---|---|
| 20 kV | 24 | 0.22 | 3.52 | 5.0 |
| 220 kV | 245 | 1.70 | 5.00 | 5.0 |
| 400 kV | 420 | 2.80 | 6.10 | 6.1 |

So from the most ordinary line to the most powerful, the margin changes by only 1.1 metres. And how accurately the line is drawn on the map was shown by our trial calculation for Lena. Where both sources drew the same line, half of the points of one source lie within 1.2 m of the other source's line, three quarters within 3 m, and roughly one in six lies more than 5 m away [3, A3]. That is already several metres of spread, and only between two maps, without any comparison with the ground.

Dividing buildings by a boundary of 5 or 6.1 metres with such a spread would mean pretending we know more than we do. So the buildings are sorted into five distance bands, and these are written not in the code but in a settings file [4]:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

Where these numbers came from is better said straight out. The first band, up to 10 metres, is deliberately wider than the spread between the maps, so that a building does not jump between groups because of a drawing error. The other boundaries roughly double, and this is our choice, not a requirement of the regulation or a result of a calculation. We wrote them down after the trial calculation of 29 November, and this too is recorded, with the date, in the rules of checking [2]. It is precisely because the boundaries were chosen by us that the list of checks includes a recalculation with other boundaries: if the answer depends strongly on them, we need to know.

One small thing remains, which in code turns into an error. A building standing exactly 25 metres away – is it in the second band or the third? We settle it like this: the lower boundary belongs to the band, the upper one does not. As a condition this will be:

```
from_m <= distance_m < to_m
```

Then 25 metres is the third band, exactly 100 metres is the fifth, and every building falls into exactly one group. The fifth band has no upper boundary at all, so in the file it is empty.

## Two sources of lines: what we add and what we lose

In the trial calculation each of the two sources knew lines the other did not: about 9% of BTN points had no OSM line within 100 metres, and about 5% of OSM points had no BTN line [3, A3]. So for each building we take the nearest line from either source and record which source it came from.

This decision has two sides, and both are worth seeing. We lose fewer buildings, because a line missed by one source may turn up in the other. But we also add things that should not be there: if one of the sources has a line that no longer exists, or an underground cable drawn as an overhead line, "extra" buildings will appear next to it [3, A4]. Where the sources disagree we do not hide it but show it on a separate completeness map: these are places worth checking on the ground.

## Which way we are wrong

A calculation like this cannot be done with no simplifications at all. But for each simplification we can say in which direction it shifts the answer, and then it is clear how to read the result.

| Simplification | How it shifts the answer |
|---|---|
| distance to the stroke on the map, not to the outermost conductor | buildings are really closer: closeness is **underestimated** |
| a line missed by both sources | the buildings next to it do not enter the calculation: the number of buildings is **underestimated** |
| an underground cable drawn as an overhead line | extra buildings: the number is **overestimated** |
| time by road only, without taking the call, assembling the crew, snow and trees | the real time is longer: the time is **underestimated** |
| dwellings instead of people | there are usually fewer people than dwellings |

Almost all the rows point the same way: in reality there are no fewer buildings by the lines than we counted, and the drive to them is no quicker. So our numbers are a lower bound: "at least this many". One row points the other way, underground cables, and we do not forget it: it mostly concerns village centres, where lines are more often put underground [3, A4].

## Why the rules of checking are written in advance

Suppose we first calculated, looked at the map, and only then thought up how to check it. Almost certainly we would pick the checks the map passes – not out of dishonesty, but because we already know the answer and unwittingly adjust to it. That is why in science the plan of checking is written down in advance and then shown together with the result.

Our rules were written on 19 November 2026, before any data were downloaded, and they are in git: the commit date is the proof that the rules appeared before the results [2]. There are six of them, and for each one it is said in advance what counts as a failure:

| What we check | How | What counts as a failure |
|---|---|---|
| Distances | a random sample of buildings near the lines and far from them, checked by eye on the PNOA orthophoto | on the orthophoto the building is clearly in a different band than in the calculation |
| Sums | dwellings by sub-area against dwellings by building | the sums do not agree exactly |
| Dwellings | cadastre dwellings against an independent official count for the same territory | large discrepancies that we cannot explain |
| Travel time | several routes by hand and a comparison with an independent routing engine (openrouteservice) on a random sample of station–building pairs | a time of a different order |
| Portability | the same tool on Cabrales without changing the code | the code has to be changed |
| Robustness | recalculation with other band boundaries and speeds | the list of priority line sections changes completely |

The rules can be changed, but only openly. On 29 November we changed them twice – we moved from the strip in the regulation to distance bands and replaced "parishes" with "sub-areas" – and both changes are recorded with the date and the reason [2]. On 4 December we changed one more: instead of an independent travel-time formula, for which we found none validated on mountain roads, we compare our times with an independent routing engine. It also works on OpenStreetMap roads, so it checks our graph, algorithm and speeds, but not the roads themselves; this is recorded too [2]. If a rule changes after results have appeared, the results have to be shown under both versions of the rule.

## Did you know

In the same part of the regulation that deals with buildings there are two cases that are usually forgotten. First, the strip is a ban on new construction, but by mutual agreement of the parties a line may also pass over a building; the regulation then requires a vertical distance to the conductor instead: 5.5 + Del, but not less than 6 metres, over places where people can go, and 3.3 + Del, but not less than 4 metres, over places they cannot reach [1, § 5.12.2]. So a building in our first band may stand there entirely legally. Second, for the fibre-optic communication cables hung on the towers of lines, Del is taken as zero: they do not conduct current. This is not in the regulation itself; it is an explanation from the ministry's guide to it [6, p. 67].

## Programmer's secrets

Numbers that may change are not written inside the code. The band boundaries sit in a separate CSV file, and to recalculate everything with other boundaries it is enough to change one line in that file. The code is not touched, which means nothing in it can be broken by accident. The robustness check from our list will be done exactly this way.

The rules of checking, the assumptions and the settings sit in git next to the code. Every change there has a date and a description, and a year from now the history will let us reconstruct what we decided and when. The command `git log` shows this history; we will use it when we get to git.

## New terms

| Term | What it is |
|---|---|
| projected CRS | a coordinate reference system on a plane, in which distances are in metres (ours is EPSG:25830) |
| positional error | how far a feature on the map is shifted from its place on the ground |
| Del | the smallest distance through the air from a conductor to an earthed object at which there is still no discharge; depends on the voltage |
| Dadd | the addition to Del that keeps a person or an object from coming closer to the conductor than Del; 3.3 m |
| Us | the highest voltage of the network, by which Del is chosen (24 kV for a 20 kV line) |
| servidumbre de vuelo | the strip beneath the conductors, over which the line passes |
| bias | a systematic error: the answer is always shifted in the same direction |
| lower bound | the real value is not less than this |
| half-open interval | an interval that includes its lower boundary but not its upper one: `from_m <= d < to_m` |
| pre-registration | rules of checking written down before the calculation |

## If something goes wrong

**Distance from the centre of the building.** If the centre gets into the calculation instead of the outline, buildings by the line drift into the far bands. The check is simple: for a building that almost touches the line on the map, the distance should be about zero, not ten to fifteen metres.

**Distance in degrees.** If one of the layers stayed in a coordinate reference system in degrees, for example EPSG:4326 for OpenStreetMap data, the "distance" will come out as a number like 0.0002. These are not metres, and such a result is obvious at once from its order of magnitude.

**A building on a band boundary.** If the condition is written as `from_m <= d <= to_m`, a building exactly 25 metres away will fall into two bands at once, and the sum over the bands will be larger than the number of buildings. This is exactly what our sums check is for.

**A rule quietly changed after the calculation.** The least noticeable error of all: the result was not liked, and a band boundary was "adjusted a little". To keep this from happening, every change to the rules is recorded with the date and the reason, and the result is shown under both versions.

## Your data

All of this can be felt by hand even before the code. We open our own municipality in QGIS, add the PNOA orthophoto and find a place where a line passes close to buildings. With the **Measure Line** tool we measure the distance from the nearest wall of a building to a tower, or to the conductors if they are visible in the image, and separately to the line on the OpenStreetMap map, if it is there. The difference between the two numbers is the very positional error we have been talking about. It is also worth checking the project's coordinate reference system in the bottom right corner of the QGIS window: for mainland Spain it should be a metric system, for example EPSG:25830, and for Canarias a system of its own.

## Three questions to think about

1. Why does measuring to the line on the map leave our closeness underestimated rather than overestimated?

:::{dropdown} Answer
The line on the map is roughly the axis, from tower to tower, while the conductors hang to the sides of it on crossarms. The outermost conductor is closer to the building than the axis, so the real distance to the conductor is smaller than the calculated one. Buildings are in reality closer to the conductors than the calculation shows.
:::

2. Why write down the rules of checking before the calculation, if they can simply be kept in our heads?

:::{dropdown} Answer
Because once we have seen the result, we unwittingly adjust the checking to it and choose the checks it passes. A rule written down, with its date in git, shows us and anyone else that the rule appeared before the result and was not tailored to it.
:::

3. How can using two sources of lines at once both reduce an error and add a new one?

:::{dropdown} Answer
It reduces an error because a line missed by one source may be in the other, and the buildings next to it are not lost. It adds one because any extra line in either source, for example a dismantled or underground one, also becomes the "nearest", and extra buildings appear next to it. That is why we show separately the places where the sources disagree.
:::

## Three exercises

We have no code yet, so the exercises are on paper again.

1. The distances from seven buildings to the nearest line are: 4.2 m; 10.0 m; 24.9 m; 25.0 m; 99.99 m; 100 m; 250 m. Using the rule `from_m <= distance_m < to_m` and the boundaries from the settings file, find the band of each building.

:::{dropdown} Answer
4.2 m – band 1 (0–10); 10.0 m – band 2 (10–25), because the lower boundary belongs to the band; 24.9 m – band 2; 25.0 m – band 3 (25–50); 99.99 m – band 4 (50–100); 100 m – band 5, which has no upper boundary; 250 m – also band 5. Each building fell into exactly one band, and the sum over the bands is seven.
:::

2. Of the six outputs of LineReach, choose the one the distribution company needs and the one that can safely be published for residents. Why these?

:::{dropdown} Answer
The company needs the line sections: it decides which sections to inspect and clear first, and what matters to it is the dwellings near each section and the time it takes to get there. For residents the zone grid works: it shows where closeness to the lines and distance from help come together, but no individual building is visible in it. The layer with every building stays with whoever runs the tool.
:::

3. In Lena, 8,219 dwellings are recorded in all cadastre buildings, and 8,196 in residential buildings [5]. What share of dwellings does the rule "residential buildings only" not see? How much is that as a percentage?

:::{dropdown} Answer
8,219 − 8,196 = 23 dwellings. Share: 23 / 8,219 ≈ 0.0028, that is, about 0.28%. This is roughly three dwellings in every thousand, so we keep the rule but record the number.
:::

## Notes and sources

1. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: section 5.2 (Del, Dpp, Dadd; table 15) and section 5.12.2. BOE-A-2008-5269, consolidated text. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (accessed 02.12.2026).
2. LineReach, rules of checking (`CHECKS.md`), first entry 19.11.2026, changes 29.11.2026 and 04.12.2026. <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
3. LineReach, assumptions (`docs/ASSUMPTIONS.md`), A2, A3, A4; the numbers in A3 are from the trial calculation for Lena of 29.11.2026. Data: © OpenStreetMap contributors (ODbL 1.0); BTN CC-BY 4.0 ign.es. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. LineReach, settings file `config/distance_bands.csv`. <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
5. Dirección General del Catastro, INSPIRE Buildings, Lena (33033), data of 21.08.2026: the number of dwellings in exercise 3 is our count.
6. Ministerio de Industria, Comercio y Turismo, «Guía Técnica de Aplicación ITC-LAT 07: Líneas aéreas con conductores desnudos», edition 2, April 2019, p. 67 – explanation of the regulation. The ministry's section on high-voltage lines: <https://industria.gob.es/Calidad-Industrial/seguridadindustrial/instalacionesindustriales/lineas-alta-tension/Paginas/lineas-alta-tension.aspx>
