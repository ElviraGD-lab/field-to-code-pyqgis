---
title: "How we count, and how we will know the calculation can be trusted"
---

## Where we left off

We have agreed on what we are building. The question of the tool, three users, six outputs, what it receives as input and what it does not do – all of this is decided, though so far only in words. There is no code. And if we look closely, our decisions say *what* the tool calculates, but almost nothing about *how*.

## What we want to know

This lesson has two questions. The first: how exactly we measure. From what to what we calculate the distance, why we sort buildings into distance bands and where their boundaries lie, and what to do about the lines being on two maps. The second question: how we will later know that the numbers we get can be trusted.

The second question seems premature, since there is nothing to check yet. But it holds the main idea of the lesson: the rules of checking are written down before the first result exists. By the end of the lesson we will have a rule for the distance bands, a list of simplifications with the direction in which each one shifts the answer, and six rules of checking.

## Data for this lesson

| What | Source | Date | Where |
|---|---|---|---|
| The margin from the conductor and the table of electrical distances | Real Decreto 223/2008, ITC-LAT 07 | BOE consolidated text | sections 5.2 and 5.12.2 |
| The accuracy of the lines on the BTN map | the BTN database specification, IGN | accessed 02.12.2026 | section 4.1 |

Our distances are always in metres, in the coordinate reference system EPSG:25830 (ETRS89 / UTM, zone 30 north). Lena lies entirely within this projection, and a distance on the map in it is metres on the ground, with an error small enough to ignore for our purposes. If we calculated in degrees, the "distance" would come out in fractions of a degree, and a degree of longitude there is not the same number of metres as a degree of latitude.

## Distance: from what to what

We start with the building. In the cadastre a building has an outline, and we measure the distance from the outline, that is, from the nearest wall, not from the centre of the building. The difference is not academic at all. Picture a long building whose end almost touches the line. Its centre may turn out to be some fifteen to twenty metres further from the line than that wall. Measured from the centre, a building standing right by the conductors would move into the second or third band.

Now the line. In open data an overhead line is a single stroke, drawn roughly along the axis, from tower to tower. The conductors, however, hang on crossarms to the sides of the axis, and on powerful lines the outermost conductor is noticeably off to one side. So the real distance from a building to the nearest conductor is smaller than what we get to the stroke on the map. We cannot correct this: open data do not store how the crossarms are built. But we know which way we are wrong: buildings are in reality closer to the conductors than the calculation shows, and this matters most for the most powerful lines (assumption A2 [1]).

## Why distance bands and not the boundary from the regulation

The regulation for overhead lines forbids building in the strip beneath the conductors, widened on each side by a margin (§ 5.12.2 [2]). In code we will write this margin like this:

```
strip_m = max(3.3 + d_el, 5.0)
```

In the regulation itself it is written as `Dadd + Del`. Del is the smallest distance through the air at which a live conductor still does not discharge to an earthed object. Dadd is an addition to it, so that a person or an object does not end up closer to the conductor than Del; it is 3.3 metres (§ 5.2 and 5.12.2 [2]). In our notation Del has become `d_el`, Dadd the number 3.3, and `max(…, 5.0)` means that the margin is never less than five metres.

Del depends on the voltage. The regulation gives it in table 15 by the highest voltage of the network `Us` (§ 5.2 [2]):

| Line | `Us`, kV | `d_el`, m | `3.3 + d_el`, m | `strip_m`, m |
|---|---|---|---|---|
| 20 kV | 24 | 0.22 | 3.52 | 5.0 |
| 220 kV | 245 | 1.70 | 5.00 | 5.0 |
| 400 kV | 420 | 2.80 | 6.10 | 6.1 |

From the most ordinary line to the most powerful, the margin changes by only 1.1 metres. Now we compare this with the accuracy of the map. According to the BTN database specification, the root mean square positional error of clearly identifiable points is 3 metres, and the maximum is 5 metres [3]; for lines through forest it is probably larger. How accurate the OpenStreetMap map is here in Lena nobody can say in advance: we will find out ourselves when we compare it with BTN. But it is already clear that a spread of several metres is larger than the difference between the margins in the regulation. Dividing buildings by a boundary of 5 or 6.1 metres with such a spread would mean pretending we know more than we do.

So we sort the buildings into five distance bands:

| Band | From, m | To, m | What we call it |
|---|---|---|---|
| 1 | 0 | 10 | under or beside the conductors |
| 2 | 10 | 25 | very close |
| 3 | 25 | 50 | close |
| 4 | 50 | 100 | near |
| 5 | 100 | — | beyond 100 m |

Where these numbers came from we say straight out. We deliberately made the first band, up to 10 metres, twice as wide as the maximum BTN error. Then a building right by the line will not drop out of the first band just because the line was drawn five metres to one side. The other boundaries roughly double. This is our choice, not a requirement of the regulation and not a result of a calculation. It is precisely because the boundaries were chosen by us that the rules of checking will include a recalculation with other boundaries: if the answer depends strongly on them, we need to know. We will write the boundaries not into the code but into a separate settings file, so that changing one line is enough for a recalculation.

One small thing remains, which in code turns into an error. A building standing exactly 25 metres away – is it in the second band or the third? We settle it like this: the lower boundary belongs to the band, the upper one does not. As a condition:

```
from_m <= distance_m < to_m
```

Then 25 metres is the third band, exactly 100 metres is the fifth, and every building falls into exactly one group. The fifth band has no upper boundary at all.

## Two maps of lines: what we gain and what we lose

Power lines across Spain are on two open maps, OpenStreetMap and BTN (for Asturias there is also a third, regional one, which we compare separately), and we do not know in advance whether they show the same network. Some line may be known to only one map. So for each building we will look for the nearest line on either of the two maps and record which one it was found on.

This decision has two sides, and both are worth seeing. We lose fewer buildings: a line missed by one map may turn up on the other. But we may also add things that should not be there. If one of the maps still has a line that no longer exists, or an underground cable drawn as an overhead line, "extra" buildings will appear next to it (assumption A4 [1]). Where the maps disagree we do not hide it but show it on a separate completeness map. These are places worth checking on the ground. How much the maps disagree here in Lena we will find out when we download and compare them.

## Which way we are wrong

A calculation like this cannot be done with no simplifications at all. But for each simplification we can say in which direction it shifts the answer, and then it is clear how to read the result:

| Simplification | How it shifts the answer |
|---|---|
| distance to the stroke on the map, not to the outermost conductor | buildings are really closer: closeness is **underestimated** |
| a line missed by both maps | the buildings next to it do not enter the calculation: the number of buildings is **underestimated** |
| an underground cable drawn as an overhead line | extra buildings: the number is **overestimated** |
| time by road only, without taking the call, assembling the crew, snow and trees | the real time is longer: the time is **underestimated** |
| dwellings instead of people | both ways: a family lives in a dwelling, and an empty house adds no one; this is not a counting error but a different quantity |

Most rows push the answer down: in reality there are no fewer buildings by the lines than we will count, and the drive to them is no quicker. Two things push it up. The first is underground cables drawn as overhead lines; most often in village centres, where lines are more readily put underground (assumption A4 [1]). The second is a line that remains on one of the maps although it no longer exists on the ground. And the positional error of a line moves a building closer or further, both ways. So "at least this many" is an honest reading for most of our numbers, but not for all, and where it does not hold we will say so separately.

## Why the rules of checking are written in advance

Suppose we first calculated, looked at the map, and only then thought up how to check it. Almost certainly we would pick the checks the map passes. Not out of dishonesty, but because we already know the answer and unwittingly adjust to it. That is why in science the plan of checking is written down in advance and then shown together with the result.

We do the same. We write the rules of checking down now, before the first calculation, and we will save them so that the date of the record can be seen. Our own were written on 19 November 2026: by that day we had not processed a single layer for the tool, and which data were already on disk is stated in the rules file itself [4]. Below they are as they stand now: some of them have been made more precise since then, and every change is recorded in the same file, with its date and reason. There are six rules, and for each one it is said in advance what counts as a failure:

| What we check | How | What counts as a failure |
|---|---|---|
| Distances | a random sample of buildings near the lines and far from them, checked by eye on the PNOA orthophoto | on the orthophoto the building is clearly in a different band than in the calculation |
| Sums | dwellings by sub-area against dwellings by building | the sums do not agree exactly |
| Dwellings | cadastre dwellings against an independent official count for the same territory | large discrepancies that we cannot explain |
| Travel time | several routes by hand and a comparison with an independent router (openrouteservice) on a random sample of "station – building" pairs | a time of a different order |
| Portability | the same tool on Cabrales without changing the code | the code has to be changed |
| Robustness | recalculation with other band boundaries and speeds | the list of priority line sections changes completely |

The PNOA orthophoto in the first row is aerial images of the whole of Spain corrected to fit the map, so that distances can be measured on them; IGN publishes it [5]. The independent router in the fourth row also builds routes on the OpenStreetMap roads. So it checks our road network, the method of calculation and the speeds, but not the roads themselves, and we will say so wherever we show the result [4].

The rules can be changed, but only openly: every change is recorded with the date and the reason. If a rule changes after results have appeared, the results have to be shown under both versions of the rule.

## Did you know

In the same part of the regulation that deals with buildings there are two cases that are usually forgotten. First, the strip is a ban on new construction, but by mutual agreement of the parties a line may also pass over a building. The regulation then requires a vertical distance to the conductor: 5.5 metres plus Del, but not less than 6 metres, over places where people can go, and 3.3 metres plus Del, but not less than 4 metres, over places they cannot reach (§ 5.12.2 [2]). So a building in our first band may stand there entirely legally. Second, for the fibre-optic communication cables hung on the towers of lines, Del is taken as zero: they do not conduct current. This is not in the regulation itself; it is an explanation from the ministry's guide to it (p. 67 [6]).

## Programmer's secrets

Numbers that may change are not written inside the code. The band boundaries will sit in a separate CSV file, and to recalculate everything with other boundaries it will be enough to change one line in that file. The code is not touched, which means nothing in it can be broken by accident. The robustness check from our list will be done exactly this way.

The rules of checking, the assumptions and the settings are kept next to the code and under version control, in git. Every change there has a date and a description, and a year from now the history will show what was decided and when. The command `git log` shows this history. We will use it when we get to git.

## New terms

| Term | What it is |
|---|---|
| projected CRS | a coordinate reference system on a plane, in which distances are in metres (ours is EPSG:25830) |
| positional error | how far a feature on the map is shifted from its place on the ground |
| Del | the smallest distance through the air from a conductor to an earthed object at which there is still no discharge; depends on the voltage |
| Dadd | the addition to Del that keeps a person or an object from coming closer to the conductor than Del; 3.3 m |
| Us | the highest voltage of the network, by which Del is chosen (24 kV for a 20 kV line) |
| bias | a systematic error: the answer is always shifted in the same direction |
| lower bound | the real value is not less than this |
| half-open interval | an interval that includes its lower boundary but not its upper one: `from_m <= d < to_m` |
| pre-registration | rules of checking written down before the calculation |

## If something goes wrong

**Distance from the centre of the building.** If the centre gets into the calculation instead of the outline, buildings by the line drift into the far bands. It is simple to check: for a building that almost touches the line on the map, the distance should be about zero, not ten to fifteen metres.

**Distance in degrees.** If one of the layers stayed in a coordinate reference system in degrees, for example EPSG:4326, in which the OpenStreetMap data arrive, the "distance" will come out as a number like 0.0002. These are not metres, and such a result is obvious at once from its order of magnitude.

**A building on a band boundary.** If the condition is written as `from_m <= d <= to_m`, a building exactly 25 metres away will fit two bands at once, and the sum over the bands will be larger than the number of buildings. This is easy to catch: add up the buildings in all the bands and compare with their total number; the two must agree exactly.

**A rule quietly changed after the calculation.** The least noticeable error of all: the result was not liked, and a band boundary was "adjusted a little". To keep this from happening, every change to the rules is recorded with the date and the reason, and the result is shown under both versions.

## Your data

All of this can be tried by hand even before the code. Only QGIS is needed: if it is already on your computer, any version will do; if not, come back to this exercise once you have installed it.

Add two background layers to the map. The OpenStreetMap map: in the **Browser** panel expand **XYZ Tiles** and double-click **OpenStreetMap**. The PNOA orthophoto: open **Layer → Add Layer → Add WMS/WMTS Layer…**, press **New**, give the connection a name, for example `PNOA`, type the address `https://www.ign.es/wms-inspire/pnoa-ma` into the **URL** field, press **Connect**, choose the layer `OI.OrthoimageCoverage` and add it to the map [5].

Find your municipality and a place where a line passes close to buildings. With the **Measure Line** tool, measure on the orthophoto the distance from the nearest wall of a building to a tower, or to the conductors if they are visible in the image. Then untick the orthophoto layer in the **Layers** panel, so that the OpenStreetMap map shows beneath it, and measure the distance from the same wall to the line drawn on it, if there is one. The difference between the two numbers is the very positional error we have been talking about. At the same time, look at the code of the project's coordinate reference system in the bottom right corner of the QGIS window. If it is EPSG:3857, as for the OpenStreetMap map, or a system in degrees, click the code and choose the metric system of your region: for mainland Spain that is, for example, EPSG:25830, and for Canarias a system of its own.

## Three questions to think about

1. Why does measuring to the line on the map leave our closeness underestimated rather than overestimated?

:::{dropdown} Answer
The line on the map is roughly the axis, from tower to tower, while the conductors hang to the sides of it on crossarms. The outermost conductor is closer to the building than the axis, so the real distance to the conductor is smaller than the calculated one. Buildings are in reality closer to the conductors than the calculation shows.
:::

2. Why write down the rules of checking before the calculation, if they can simply be kept in our heads?

:::{dropdown} Answer
Because once we have seen the result, we unwittingly adjust the checking to it and choose the checks it passes. A rule written down, with a visible date, shows us and anyone else that the rule appeared before the result and was not tailored to it.
:::

3. How can using two maps of lines at once both reduce an error and add a new one?

:::{dropdown} Answer
It reduces an error because a line missed by one map may be on the other, and the buildings next to it are not lost. It adds one because any extra line on either map, for example a dismantled or underground one, also becomes the "nearest", and extra buildings appear next to it. That is why we show separately the places where the maps disagree.
:::

## Three exercises

We have no code yet, so the exercises are on paper again.

1. The distances from seven buildings to the nearest line are: 4.2 m; 10.0 m; 24.9 m; 25.0 m; 99.99 m; 100 m; 250 m. Using the rule `from_m <= distance_m < to_m` and our boundaries, find the band of each building.

:::{dropdown} Answer
4.2 m – band 1 (0–10); 10.0 m – band 2 (10–25), because the lower boundary belongs to the band; 24.9 m – band 2; 25.0 m – band 3 (25–50); 99.99 m – band 4 (50–100); 100 m – band 5, which has no upper boundary; 250 m – also band 5. Each building fell into exactly one band, and the sum over the bands is seven.
:::

2. Of the six outputs of LineReach, choose the one the distribution company needs and the one that can safely be published for residents. Why these?

:::{dropdown} Answer
The company needs the line sections: it decides which sections to inspect and clear first, and what matters to it is the dwellings near each section and the time it takes to get there. For residents the zone grid works: it shows where closeness to the lines and distance from help come together, but no individual building is visible in it. The layer with every building stays with whoever runs the tool.
:::

3. Suppose a line on the BTN map is 5 metres from its real place, like the maximum error in the database specification. A building on the map stands 8 metres from the line. Within what limits can the real distance lie, and which bands can the building fall into? And if the map showed 3 metres?

:::{dropdown} Answer
If the line is shifted 5 metres towards the building or away from it, the real distance lies between 8 − 5 = 3 and 8 + 5 = 13 metres. So in reality the building may be in the first band (up to 10 m) or in the second (from 10 to 25 m). For 3 metres on the map the range is from 0 to 8 metres (a distance cannot be less than zero), so the building is certainly in the first band. This shows why the first band was made twice as wide as the maximum error: a building that is almost by the line on the map does not drop out of it because of a drawing error.
:::

## Notes and sources

1. LineReach, assumptions (`docs/ASSUMPTIONS.md`), A2 and A4. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
2. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 "Líneas aéreas con conductores desnudos": section 5.2 (Del, Dpp, Dadd; table 15) and section 5.12.2. BOE-A-2008-5269, consolidated text. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (accessed 02.12.2026).
3. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones", section 4.1 "Exactitud posicional": 4.1.1, root mean square error 3 m; 4.1.2, maximum error 5 m; both are measured on clearly identifiable points, at least 40 per MTN50 sheet, against a reference accurate to 50 cm. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026).
4. LineReach, rules of checking (`CHECKS.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
5. IGN, WMS map service of PNOA orthophotos (`pnoa-ma`), service description (GetCapabilities): layer `OI.OrthoimageCoverage`, "Ortofotos PNOA máxima actualidad". <https://www.ign.es/wms-inspire/pnoa-ma?request=GetCapabilities&service=WMS> (accessed 27.12.2026).
6. Ministerio de Industria, Comercio y Turismo, "Guía Técnica de Aplicación ITC-LAT 07: Líneas aéreas con conductores desnudos", edition 2, April 2019, p. 67 – explanation of the regulation. The ministry's section on high-voltage lines: <https://industria.gob.es/Calidad-Industrial/seguridadindustrial/instalacionesindustriales/lineas-alta-tension/Paginas/lineas-alta-tension.aspx> (accessed 27.12.2026).
