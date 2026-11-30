---
title: "Lesson 1.1: Who the tool is for and what it produces"
---

## Where we left off


In the prologue, we saw the same picture in two reports from 2018: a storm brings down lines, trees and snow block the roads, and help can't get through. We looked for an open tool that shows, for any municipality, which homes stand close to the lines and how long it takes to reach them. We didn't find one.

So we're building it ourselves. But where do we start?

## What we want to know


Our first instinct is to open QGIS and start loading data. But that way, it's easy to get every number right and still answer the wrong question. That's why this lesson has no code.

The question for this lesson: **what should the tool produce so that someone can make a decision from its results?**

The main idea is simple: **first we decide who will do what with the result, and only then what to calculate.**

Here's how we'll go about it:

1. who will use the tool;
2. what the tool takes in;
3. what it produces;
4. what to do about private data.

How will we know if we've got it wrong?

- If we can't say what someone would do with a particular output, that output doesn't belong.
- If someone is missing something they need to make a decision, we've left it out.

Engineers call a document like this a **specification**. It's an agreement with ourselves: what we're building, and how we'll know when we've built it.

## Step 1: Who will use the tool


Let's think about who actually needs an answer to our question. In a winter storm in the mountains, three players come to mind straight away.

1. **The distribution company.** It's responsible for the lines: it clears trees along the routes, plans line patrols and decides where to send crews before a storm. It thinks in terms of lines, not homes. It needs to know **which line sections to inspect first**.
2. **Fire crews and the 112 emergency service.** If a conductor comes down and a fire starts, fire crews are usually the first to arrive. They need to know in advance **which homes stand near the lines, and how many minutes it takes to reach them**.
3. **The municipality.** It writes the emergency plan. It needs **the picture across its whole area**: which parts of it have homes near the lines and far from help.

They all share the same question, but each of them looks at it differently.

**So there's one calculation, but the results are needed at three levels: individual buildings, line sections and sub-areas.**

## Step 2: What the tool takes in


Now let's think about what the tool needs to work out the answer. We'll go through our question word by word.

- 'Which homes…': we need **residential buildings** and the number of dwellings in each one.
- '…close to the lines…': we need **overhead power lines**. By default, that's open data. But a company may have its own, more accurate layer, and the tool should accept it.
- '…in this municipality…': we need the **municipal boundary**.
- '…how long it takes help…': we need **fire stations** and **roads**. And a **speed** for each road class too: a fire engine travels differently on a main road and on a mountain road.
- '…what to inspect first…': we need a **rule** for turning distance and time into urgency.

There's one important rule here. **Everything that depends on the place, the tool gets from us; it doesn't keep it inside the code.** Why?

Let's say we wrote a speed into the code that suits Lena's mountain roads. Then someone runs the tool in a flat municipality. The code quietly calculates with the same speed, and the times come out wrong. The software won't show any error. But if the speed is written in a separate settings file, it's visible, and it's easy to change.

**So nothing should be left in the code that only holds true for Lena.**

## Step 3: What the tool produces


Let's go back to our three users and decide what each of them gets. And let's check each output straight away: what would someone do with it?

1. **A layer of residential buildings.** For each building: the distance to the nearest line, the number of dwellings, the fire crews' travel time and the urgency class.

   *Who uses it:* fire crews and 112, to see which homes near the lines are furthest from help.
2. **A layer of line sections.** We divide the lines into sections of equal length. For each section: how many homes are nearby, how long it takes to reach the furthest of them, and the urgency class.

   *Who uses it:* the company, to decide which section to start inspecting and clearing.
3. **A table by sub-area.** A municipality is divided into parts: parishes, districts, census tracts. The tool accepts any layer like this and works out a total for each part.

   *Who uses it:* the municipality, to see which parts of its area have homes near the lines.
4. **A zone map.** This is a grid of equal cells, with no individual homes.

   *Who uses it:* the municipality, and anyone who needs the whole picture but mustn't be shown individual homes.
5. **A completeness map of the line data.** Where we can trust the open data on lines, and where it has gaps.

   *Who uses it:* everyone. If a line is missing from the data somewhere, that doesn't mean it's missing in reality.
6. **A run report.** What data the tool received, how recent it was, and which version of the tool did the calculation.

   *Who uses it:* anyone who wants to check or repeat the calculation.

Every output is needed by someone; there's nothing extra.

## Step 4: What to do about private data


The buildings layer shows specific homes. That's private information, and we can't simply put it on the internet.

So we agree on this:

- the layer with every individual home stays with whoever runs the tool;
- anything published shows only totals by sub-area;
- if a figure is based on just a few homes, we suppress it: it could be used to identify a specific home.

## What we found


Let's compare this with what we wanted to know. We have the first half of the specification:

- **three users**, and what each of them needs;
- **what the tool takes in:** the boundary, lines, buildings, roads, fire stations, speeds and the urgency rule;
- **six outputs**, each with someone who uses it;
- **a rule for private data.**

The 'extra or missing' check passes: every output has a user.

But the specification has a lot of words we haven't defined yet. What does 'close to a line' mean? How do we find out how many people live in a home? How do we calculate travel time? How do we turn distance and time into urgency? For now, they're just words, and a computer can't calculate them.

## Your data


For our own municipality, we'll need:

- the municipal boundary;
- a line layer: open data or our own;
- a layer of residential buildings with the number of dwellings. In Spain, this comes from the cadastre; it's the same for the whole country, except Navarra and País Vasco, which have cadastres of their own [1];
- a table of fire stations: where they are and what hours they're staffed;
- a layer of the parts of the municipality we want totals for – any will do.

There's no need to download anything yet. It's enough to find out whether this data exists for our own area, and where.

## Summary


**New terms**

- **Specification:** an agreement about who we're building the tool for, what it takes in, what it produces and how we'll check the result. *Example:* the three users and six outputs in this lesson.
- **Dwelling:** a flat or a separate house where one household can live. *Example:* a building with six flats has six dwellings.
- **Line section:** a stretch of line of equal length that we work out a total for. *Example:* a section with homes nearby that takes a long time to reach.
- **Sub-area:** any part of the municipality we need a total for. *Example:* a parish in Asturias.
- **Run report:** a record of the data and the version of the tool used for a calculation.

**Key points**

- First the specification, then the code.
- One calculation, three levels of output: buildings, line sections and sub-areas.
- Everything that depends on the place, the tool gets from us; it doesn't keep it in the code.
- Every output must have someone who uses it.
- Anything published shows only totals by sub-area.

## Questions for an engineer

1. **Why don't we write the fire engine's speed straight into the code, even if we know it for Lena?**

:::{dropdown} Answer
In another municipality, the speed may be different. If it's written into the code, the tool will quietly calculate the wrong time and show no error at all. If the speed sits in a settings file, it's visible, and it's easy to change.
:::

2. **The company asks for a single list of homes, sorted by distance to the line. What will it be missing?**

:::{dropdown} Answer
The company plans its work by line section, not by home. And it needs the travel time: a home by a line close to a fire station is less urgent than the same home an hour's drive away. That's why, for the company, we make a layer of line sections with an urgency class.
:::

3. **Why do we need a run report, if the result is already on our disk?**

:::{dropdown} Answer
Data changes: the cadastre gets updated, and maps get filled in. Six months from now, the same run could give different numbers. The report shows which data and which version of the tool we used. Without it, the result can be neither repeated nor checked.
:::

## Exercises

1. **Recall.** Who are the tool's three users, and what does each of them need? [Answer](#en-sol-1-1-1)

2. **Fill the gap.** Some words are missing: 'Everything that depends on the place, the tool gets ______; it doesn't keep it ______.' [Answer](#en-sol-1-1-2)

3. **Recall: the two reports from 2018.** What two things happened in both? [Answer](#en-sol-1-1-3)

## The open question


We've written 'close to a line' many times. But how many metres is close? What do we measure the distance from: the wall of a home or its middle? And can we trust where the line is drawn on the map?

## Notes and sources


1. Dirección General del Catastro, INSPIRE Buildings service: buildings with their use, number of dwellings and year of construction. Navarra and País Vasco keep their own cadastres. <https://www.catastro.hacienda.gob.es/webinspire/index.html>
