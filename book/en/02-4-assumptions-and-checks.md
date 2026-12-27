---
title: "Assumptions and rules of checking"
---

## Where we left off

We have two folders. `linereach_lena` is the workspace for Lena: the QGIS project, `data`, `output`, `scripts`. `linereach` is the tool folder, the future plugin. So far it holds one folder, `docs`, with two files: the specification `SPEC.md` and the version plan `ROADMAP.md`. The specification records what the tool does. But we already know that it does not do it perfectly: we measure the distance to the stroke on the map, not to the conductor, and we calculate the travel time without snow or fallen trees. These simplifications, and how we will catch errors, are not written down anywhere yet.

## What we want to know

Today two more documents appear in the tool folder. The first is the assumptions: every simplification we make, why, in which direction it shifts the answer, and which check can catch it. The second is the rules of checking: how we will check the result and what we count in advance as a failure. We write the second document now, before the data for the calculation are downloaded, and put a date on it. Why this matters so much we go through in detail.

By the end of the lesson `linereach` will hold `docs/ASSUMPTIONS.md` and `CHECKS.md`.

## The picture of the lesson: notes in the margin and an exam written in advance

We think of a surveyor's field book. A good field book differs from a bad one not in having no errors. There are always errors. In a good field book the margin records where a measurement was difficult, what had to be simplified and in which direction the error may go. Such a note in the margin is what we call an **assumption**.

And the **rules of checking** are like an exam whose questions were written before anyone saw the answers. If we first look at the result and then think up how to check it, the questions unwittingly get chosen to fit the answer. So the questions are written in advance, and a date is put on them.

The two documents are linked: every assumption should have a check that can catch it. At the end of the lesson we check exactly that.

## What an assumption is

**In short:** an assumption is an honest record of where the calculation is simpler than real life.

Each assumption in our file will have four parts:

1. **What we simplify** – in one sentence.
2. **Why** – where the simplification came from, with a reference to a source if there is one.
3. **How it shifts the answer** – whether it overstates or understates, and what exactly.
4. **Which check will catch it** – one of the rules of checking, or "no check needed" if it is a decision rather than a simplification.

The third part is the most important. An error about which we know only that it is "somewhere" gives us nothing. But an error whose direction is known tells us how to read the result. If almost all the simplifications understate the number of buildings by the lines, our number is "at least this many", and that is already useful knowledge.

An example, to make the difference visible.

**Bad:** "The distance is calculated approximately."

**Good:** "We measure the distance to the stroke on the map, not to the outermost conductor: open data do not store how the crossarms are built. The real distance to the conductor is smaller, so closeness is understated, most of all for 220 and 400 kV lines. A sample check on the orthophoto will catch it."

In the first record there is nothing to check. In the second we can see what was simplified, why, which way the answer goes and how to catch it.

## Our seven assumptions

We go through them one by one. All of them grew out of decisions we have already made.

**A1. The distance from the regulation is only context, not the basis of comparison.** The ITC-LAT 07 regulation gives a margin of 5 metres for all lines up to 220 kV and 6.1 metres for 400 kV [4]. The difference is smaller than the positional error of a line on the map, so we compare buildings by distance bands, not by the edge of the strip from the regulation. This is not a simplification but a decision, and it shifts nothing. But it is worth writing down, so that nobody reads the first band as a breach of the law.

**A2. Distance to the stroke on the map, not to the outermost conductor.** This is the example from the section above. Closeness is understated.

**A3. A line on the map is drawn with an error of a few metres.** According to the BTN database specification, the root mean square positional error of clearly identifiable points is 3 metres and the maximum is 5 metres [7]. For lines, above all in forest, the error is probably larger: towers under the canopy are harder to see, and where the route is lost, BTN ends the line at the last visible tower [1]. How accurate OpenStreetMap is here we will find out when we compare it with BTN. The decisions that grew out of this: we take both maps, the first band is 10 metres wide, twice the maximum BTN error, and we show a completeness map. How it shifts the answer: a building right at a band boundary may in reality be in the neighbouring band. In which direction cannot be said in advance.

**A4. Not every line on the map is overhead.** Here we rely on how the maps themselves describe lines. In the BTN specification a power line is a set of conductors on towers or poles for transmitting electricity, and if a line goes underground, the underground stretch is not mapped [1]. In OpenStreetMap every object on the map carries tags, which are "key = value" pairs. Overhead lines are marked with the tags `power=line` and `power=minor_line`, and insulated cables with the tag `power=cable`, which by default implies `location=underground` [2]. We do not take cables with `power=cable` or with `location=underground`. But a map can lag behind reality: a line has been put underground, but the map still shows it as overhead. Then extra buildings will appear next to it. Closeness is overstated, most often in village centres.

**A5. Dwellings are not people.** The cadastre knows the number of dwellings, not of residents. An ordinary dwelling houses a family, so people usually outnumber dwellings: by the 2021 census Spain has on average 1.8 inhabitants per dwelling, and that is counting empty and summer houses [6]. Empty and summer houses pull the number of people down, and care homes and hotels push it up. Some buildings may have no number of dwellings recorded at all. How many, we will count when we download the cadastre. The dwellings check will catch this: a comparison with an independent official count.

**A6. Travel time is a lower bound.** The roads are free, each road class has one speed, and there is no time for taking the call and assembling the crew. There are no one-way rules yet. The building is joined to the nearest road in a straight line. In a storm the real time is longer, and some roads are closed. Time is understated.

**A7. Road speeds are a setting.** The speed for each road class sits in a settings file, and each value will have its source given. Where there is no source, the file says so. The robustness check will catch this: a recalculation with other speeds.

## Writing `ASSUMPTIONS.md`

We open the tool folder `linereach` in VS Code, select `docs` and create the file `ASSUMPTIONS.md`. We write in English, like the specification. Each assumption is a numbered section, so that later it can be referred to briefly from the code and the reports: "A3".

```markdown
# Assumptions

Version 0.1, <date>. Every simplification is recorded here with its reason, the direction in which it biases the result, and the check that can reveal it.

## A1. The regulatory distance is context, not the basis of comparison

RD 223/2008, ITC-LAT 07, section 5.12.2 and table 15 in section 5.2: buildings shall not be built in the overflight strip increased on both sides by `3.3 + Del` metres, with a minimum of 5 m. This gives 5 m for every line up to 220 kV and 6.1 m at 400 kV.

**Decision.** Buildings are compared by distance bands, not by the distance to the edge of this strip: the difference between voltages (1.1 m) is smaller than the positional error of the line data (A3).

**Effect.** None on the numbers. A building in the nearest band is a place to inspect, not a breach of the regulation.

**Check.** None needed: this is a decision.

## A2. Distances are measured from the mapped line, not from the outer conductors

Open data gives one line per route, close to its axis. The conductors hang on crossarms on both sides of it, and no open dataset records the tower geometry.

**Effect.** The real distance to the nearest conductor is shorter: proximity is **understated**, most of all for 220 and 400 kV lines.

**Check.** Distances, on the PNOA orthophoto.

## A3. A mapped line is a few metres off its real position

BTN specification, section 4.1: root mean square error 3 m, maximum 5 m, measured on clearly identifiable points; for lines, above all in forest, the error is probably larger. The accuracy of OpenStreetMap here is not known until it is compared with BTN.

**Decision.** Both sources are used and the nearest line of either counts; the first band is 0–10 m, twice the maximum BTN error; the completeness map (output 5) shows where the sources disagree.

**Effect.** A building near a band boundary may belong to the neighbouring band; the direction is not known in advance.

**Check.** Distances, on the PNOA orthophoto; the comparison of the two sources when they are downloaded.

## A4. Not every mapped line is overhead

BTN maps lines on towers or poles and does not capture underground stretches (specification, entity 0710L). In OpenStreetMap, overhead lines are `power=line` and `power=minor_line`; `power=cable` is an insulated cable, by default underground. Ways tagged `power=cable` or `location=underground` are excluded. A map may still show as overhead a line that has been put underground.

**Effect.** Some buried lines may be counted as overhead: proximity is **overstated**, mostly in town centres.

**Check.** Distances, on the PNOA orthophoto: no poles where a line is mapped.

## A5. Dwellings are not people

The cadastre gives dwellings per building. A dwelling usually houses more than one person (Spain, 2021 census: 1.78 inhabitants per dwelling, all dwellings counted, INE); empty and second homes pull the number of people down, care homes and hotels push it up. Some buildings may have no dwellings recorded; how many is counted when the cadastre is downloaded.

**Effect.** Results are in dwellings and are not converted into people.

**Check.** Dwellings, against an independent official count.

## A6. Travel time is a lower bound

Free roads, one speed per road class, no call handling or turnout time, no one-way rules yet, the building joined to the nearest road in a straight line. In a storm the real time is longer and some roads are closed.

**Effect.** Travel time is **understated**.

**Check.** Travel time: routes by hand and an independent routing engine.

## A7. Road speeds are a setting

The speed for each road class is in `config/road_speeds.csv`. Every value carries its source; where there is none, the file says so.

**Effect.** Travel times depend on these values.

**Check.** Robustness: recalculation with other speeds.
```

## Why the rules of checking are written in advance

**In short:** if the exam questions are thought up after the answer is known, it is no longer an exam.

Suppose we have calculated, opened the map and seen that there are 412 buildings by the lines. We like the number. Now we think up how to check it. Without any ill intent at all, we will choose the checks that this number passes and put the awkward ones off "for later". This is how anyone's mind works: once the answer is known, it seems obvious, and the checking adjusts itself to it.

Science has known this trap for a long time. Brian Nosek and colleagues, in the article "The preregistration revolution", write that mixing up the testing of predictions with the explanation of what has already been seen is dangerous, and that this error is hard to avoid because of ordinary biases of thinking, such as hindsight bias. And they propose a way out: define the research questions and the analysis plan before the results are seen. This is called preregistration [3].

For us this means three things:
- we write the rules of checking now, before the first calculation;
- for each rule, what counts as a failure is written down in advance;
- the file carries a date, and the rules can be changed only openly: a record of the change with the date and the reason, and the result under both versions.

For now the date is only in the file itself, and it can be changed without anyone noticing. When we get to git, the first version of the file saved in its history will become evidence that cannot be adjusted so easily.

## Writing `CHECKS.md`

We put this file not in `docs` but directly at the top level of `linereach`, next to the folder `docs`. That way it is the first thing anyone sees when they open the folder. It holds a table of the six rules we discussed when we decided how we would count. The last section is for changes. For now there are none, and we write exactly that: "None yet".

```markdown
# Checks written before the first calculation

These rules were written on <date>, before any data was downloaded or processed. If a rule changes, the change and its reason are recorded below, and results are reported under both versions.

| What we check | How | What counts as a failure |
|---|---|---|
| Distances | A random sample of buildings near the lines and far from them, checked by eye on the PNOA orthophoto | On the orthophoto a building is clearly in a different distance band from the calculated one |
| Totals | Dwellings summed by sub-area against dwellings summed by building | The totals do not match exactly |
| Dwellings | Cadastre dwellings against an independent official count for the same territory | Large discrepancies that we cannot explain |
| Travel time | Several routes worked out by hand, and a comparison with an independent routing engine (openrouteservice) on a random sample of station–building pairs | A time of a different order of magnitude |
| Portability | The same tool run on Cabrales without changing any code | The code has to be changed |
| Robustness | Recalculation with different distance-band boundaries and road speeds | The list of top-priority line sections changes completely |

The routing engine also uses OpenStreetMap roads, so it tests our graph, algorithm and speeds, not the road data itself; this is stated wherever the result is reported.

Whatever a check shows is a result of the project, including a failure.

## Changes to these rules

None yet.
```

In place of `<date>` in both files we write today's date, for example `2026-12-06`.

## Checking the result

First by eye: we open both files in the preview and make sure that the table of rules in `CHECKS.md` is shown as a table and that every assumption in `ASSUMPTIONS.md` has a numbered heading.

Then the main check, of the meaning. We go through the assumptions and for each one find the rule in `CHECKS.md` that can catch it:

| Assumption | Which rule of checking will catch it |
|---|---|
| A1, the regulation as context | none needed: it is a decision |
| A2, the stroke instead of the conductor | distances on the orthophoto |
| A3, positional error | distances on the orthophoto; besides, the maps are compared with each other: this is the first question of the LineReach study, not a rule of checking |
| A4, not every line is overhead | distances on the orthophoto: no poles where the line is |
| A5, dwellings are not people | dwellings against the official count: it catches gaps in the cadastre, but not the difference between people and dwellings |
| A6, time is a lower bound | travel time |
| A7, speeds are a setting | robustness |

Almost every simplification has a check that can catch it. Where there is none, this is said plainly: A1 is our decision, and nothing will catch the difference between people and dwellings, because we do not count people. So no place where an error could hide is left unmarked. We also check the other way round: every rule of checking catches at least one assumption or a straightforward calculation error. For example, the totals check catches an error in the code where a building is counted twice or lost.

Now, how it went for us. We first wrote the LineReach rules of checking on 19 November 2026, when no calculation had yet been made for the tool. On 29 November the first changes came, one of them the switch from the regulation's safety strip to distance bands; in our file they are recorded in the section "Changes to these rules", with the date and the reason [5]. Whoever starts today has the bands from the first day, so in their file that section is still empty. And on 7 December 2026 we preregistered our study, the LineReach study, in the open registry OSF: doi:10.17605/OSF.IO/2CF6X. By that day there was no calculation from which conclusions are drawn, and the data of the second municipality, Cabrales, we had not opened at all. The registration holds the questions of the LineReach study, the analysis plan and these rules of checking, and the link to it is in `CHECKS.md` of the LineReach repository [5].

The registration also says what came before it. On 29 November 2026 we tried an early draft of the tool on Lena once: we summed the lengths of the lines on two maps, looked at how far the lines of one map agree with the lines of the other, and counted the buildings near the lines. The boundaries of the distance bands were chosen only after that trial. So in Lena we had seen something before we fixed the plan. That is why in the LineReach study the results for Lena are called exploratory: the tool is written and tuned on them, but they do not count as evidence. We will test the tool on a second municipality, Cabrales: we do not open its lines, buildings or distances until a numbered version of the tool is ready. In the book the whole calculation is done anew, step by step.

And the tree of the tool folder:

```
linereach/
├── CHECKS.md
└── docs/
    ├── ASSUMPTIONS.md
    ├── ROADMAP.md
    └── SPEC.md
```

Our assumptions and rules of checking are also in the LineReach repository, and our own files can be compared with them [5].

## Did you know

Preregistration came into science from medicine and psychology, where the price of a check fitted to the result is especially high. But the idea suits any engineering work. Nosek and his co-authors show it through a simple distinction: thinking up explanations for what has already been seen is one thing, and testing a prediction on new observations is quite another [3]. Our calculation for Lena is exactly such a prediction. We say in advance what exactly we will count as a failure, and then honestly look at whether the calculation passed.

## Programmer's secrets

**A number for every assumption.** A1, A2, A3… In a month the code will have a line that takes both maps of lines, and next to it a short comment `# A3`. Anyone reading the code will find the explanation in a second.

**Always the direction of the error.** If we cannot say which way a simplification shifts the answer, we have not understood it yet. Then we write exactly that, as in A3: "the direction is not known in advance". That is knowledge too.

**A failure is measurable.** "The result looks strange" is not a rule. "The totals do not match exactly" is a rule: it can be checked, with a "yes" or "no" as the answer.

**The changes section is visible, even when empty.** The line "None yet" tells everyone who opens the file that the rules have not been changed so far, and that they can be changed only by a record here.

## New terms

| Term | What it is in plain words |
|---|---|
| assumption | a record of a simplification: what we simplify, why, which way it shifts the answer, which check will catch it |
| bias | a shift of the answer always in the same direction |
| overstated / understated | the direction of the shift |
| failure criterion | a condition written down in advance under which a check counts as not passed |
| pre-registration | questions and a plan of checking written down before the result is seen |
| hindsight bias | once the answer is known it seems obvious, and the checking unwittingly adjusts to it |
| exploratory | a result on which the tool is written and tuned; it does not count as evidence |
| tag | a "key = value" pair on an object of the OpenStreetMap map |
| `power=line`, `power=minor_line`, `power=cable` | OpenStreetMap tags: overhead line, minor overhead line, insulated cable |

## If something goes wrong

**An assumption without a direction.** "The distance is calculated approximately" can be neither checked nor taken into account when reading the result. We add: which way it shifts the answer, and what exactly.

**A rule without a failure criterion.** "We will check by eye" is not a rule until it says what we see that counts as a failure. We fill in the last column of the table.

**A quiet change to the rules.** The result was not liked, and a rule in `CHECKS.md` was "adjusted a little". A change without a record in the changes section turns the exam into fitting. Every change is a line in "Changes to these rules", with the date and the reason.

**Files in the workspace.** If `linereach_lena` is open in VS Code, the new files will end up in the workspace. We look at the heading of the **Explorer** panel: it should say `LINEREACH`.

**`CHECKS.md` in the folder `docs`.** Nothing breaks, but we agreed to keep it at the top level of the tool folder. We drag the file with the mouse in **Explorer**.

## Your data

Reread the assumptions with your own territory in mind. If the municipality is urban, A4 becomes more important: in towns lines go underground more often. If it has many summer houses, A5 pulls dwellings and people further apart. If the roads are often closed in winter, A6 understates the time more than in Lena. None of the assumptions changes because of this, but in the report on your own municipality write which of them are the strongest for you.

## Three questions to think about

1. Why do we record, for each assumption, in which direction it shifts the answer?

:::{dropdown} Answer
To know how to read the result. If almost all the simplifications understate the number of buildings by the lines, our number is "at least this many". Without a direction an error is useless: all we know is that it is somewhere.
:::

2. Why is the failure criterion written before the calculation and not after?

:::{dropdown} Answer
Because after the calculation the answer is already known, and the criterion unwittingly adjusts to it: the checks that the result passes get chosen. A criterion written in advance and dated shows us and others that the check was not fitted.
:::

3. What do we do if a check does not pass?

:::{dropdown} Answer
Record it as a result of the project rather than hide it. Then find the cause: an error in the code, an assumption stronger than we thought, or data worse than expected. If a rule changes after this, the change is recorded with the date and the reason, and the result is shown under both versions of the rule.
:::

## Three exercises

1. We decided to take, for each building, the nearest line of any voltage, from a village line to 400 kV. Write this down as one more assumption in four parts: what we simplify, why, which way it shifts the answer, which check will catch it. There is no need to add it to the file `ASSUMPTIONS.md`: it is an exercise.

:::{dropdown} Answer
For example like this. **What:** closeness is measured to the nearest line of any voltage; the voltage does not affect the band. **Why:** the voltage is not recorded for all lines, and the difference between the margins in the regulation is smaller than the error of the map (A1, A3). **How it shifts the answer:** a building by a village line and a building by a 400 kV line at the same distance fall into the same band, although the consequences of a fault for them are different; this does not affect the number of buildings, but the meaning of a band mixes different lines. **Check:** no rule of checking catches this. So the results should keep the voltage of the nearest line where it is known, so that whoever reads the result can separate the buildings themselves. A good answer need not match word for word, but it has all four parts. In English, the way we write in the file, this assumption would look like this:

```markdown
## The nearest line of any voltage counts

For each building the nearest line is taken, whatever its voltage. The voltage is not recorded for every line, and the difference between the regulatory distances is smaller than the positional error of the line data (A1, A3).

**Effect.** None on the number of buildings in each band. But a band mixes buildings near a village line with buildings near a 400 kV line, although the consequences of a failure are not the same.

**Check.** None of the rules can reveal this. The voltage of the nearest line is kept in the results where it is known, so that the buildings can be separated later.
```
:::

2. The table below has a markup error: in the preview it shows as lines with bars. Find and fix it.

```markdown
| What we check | How |
| Distances | PNOA orthophoto |
| Totals | sums by sub-area |
```

:::{dropdown} Answer
The second row, the separator between the header and the data, is missing. The Markdown table should be:

```markdown
| What we check | How |
|---|---|
| Distances | PNOA orthophoto |
| Totals | sums by sub-area |
```
:::

3. A building on the map stands 22 metres from a line, and the line may be up to 5 metres off its real place. Which bands can the building really be in?

:::{dropdown} Answer
The real distance lies between 22 − 5 = 17 and 22 + 5 = 27 metres. So the building may be in the second band (from 10 to 25 metres) or in the third (from 25 to 50). It is exactly such buildings at band boundaries that assumption A3 describes.
:::

## Notes and sources

1. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones", entity 0710L "Línea eléctrica", pp. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf>
2. OpenStreetMap Wiki, Tag:power=cable (and the links from it to power=line and power=minor_line). <https://wiki.openstreetmap.org/wiki/Tag:power%3Dcable>
3. B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor, "The preregistration revolution", Proceedings of the National Academy of Sciences 115 (11), 2600–2606, 2018. <https://doi.org/10.1073/pnas.1708274114>
4. Real Decreto 223/2008, ITC-LAT 07: section 5.2, table 15, and section 5.12.2. BOE-A-2008-5269, consolidated text. <https://www.boe.es/eli/es/rd/2008/02/15/223/con>
5. LineReach, assumptions (`docs/ASSUMPTIONS.md`) and rules of checking (`CHECKS.md`), for comparison. <https://github.com/ElviraGD-lab/linereach>
6. INE, Population and Housing Census 2021, press release of 30.06.2023 (English version): 47,400,798 inhabitants and 26,623,708 dwellings on 1 January 2021, that is, 1.78 inhabitants per dwelling. <https://www.ine.es/en/prensa/censo_2021_jun_en.pdf>
7. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones", section 4.1 "Exactitud posicional": 4.1.1, root mean square error 3 m; 4.1.2, maximum error 5 m; both are measured on clearly identifiable points. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026).
