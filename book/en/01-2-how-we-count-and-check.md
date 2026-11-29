---
title: "Lesson 1.2: How we calculate and how we check"
---

## Where we left off


We've decided who we're building the tool for, what it takes in and what it produces. But the specification still has words we haven't defined: 'close to a line', 'how many people', 'how long it takes', 'what to inspect first'. A computer can't calculate words.

## What we want to know


The question for this lesson: **how do we turn each of these words into something we can measure, and how do we then check that the result can be trusted?**

The main idea: **every measurement has an error, and we say in advance which way it pulls the result.** Then whoever uses the tool knows what to trust.

Here's how we'll go about it:

1. what 'close to a line' means;
2. how many people live nearby;
3. how long it takes help to arrive, and where to start inspecting;
4. how we'll check the result.

How will we know if we've got it wrong? If, for any of the words, we can't say what data and what method we'll use to get it, the specification isn't ready.

This lesson has no code, but it does have one calculation: in the first step, we'll work out the distance set by the regulation.

## Starting data


All the numbers come from one document: the application guide for the ITC-LAT 07 regulation [1].

| Quantity | Symbol | Value | Where in the document |
|---|---|---|---|
| Additional distance to buildings | D_add | 3.3 m | section 5.12.2 |
| Minimum permitted distance | D_min | 5 m | section 5.12.2 |
| Electrical distance for a 20 kV line | D_el | 0.22 m | table 15 |
| Electrical distance for a 220 kV line | D_el | 1.70 m | table 15 |
| Electrical distance for a 400 kV line | D_el | 2.80 m | table 15 |

## Step 1: What 'close to a line' means


Let's start with what the regulation says. It prohibits building in the strip under the conductors, and for a certain distance on either side of it. That distance is worked out like this:

**D = D_add + D_el, but no less than D_min**

- **D** is the distance from the outermost conductor within which there should be no buildings, in metres;
- **D_add** is the additional distance, the same for every line: 3.3 m;
- **D_el** is the electrical distance: the higher the line's voltage, the larger it is;
- **D_min** is the minimum value: 5 m.

What's happening physically? The higher the voltage, the greater the distance over which a discharge from the conductor can occur. So a line with a higher voltage needs a larger distance.

We expect the distance for a 400 kV line to be much larger than for a 20 kV line. Let's check.

| Line | D_add + D_el | Compared with 5 m | D |
|---|---|---|---|
| 20 kV | 3.3 + 0.22 = 3.52 m | less than 5 | **5 m** |
| 220 kV | 3.3 + 1.70 = 5.00 m | equal to 5 | **5 m** |
| 400 kV | 3.3 + 2.80 = 6.10 m | more than 5 | **6.1 m** |

Let's check it a second way. The formula gives more than 5 m only when D_el is greater than 5 − 3.3 = 1.7 m. There's only one such value in our table: 2.80 m, for the 400 kV line. It adds up.

**Our expectation wasn't confirmed.** For every line up to 220 kV, the distance is the same: 5 m. For the 400 kV line, it's 6.1 m. The difference between the weakest line and the most powerful one is only 1.1 metres.

Now let's look at what we know about the line itself. There are three difficulties here.

1. **The regulation measures from the outermost conductor**, and from where the wind has swung it out, at that. But on the map, a line is a single stroke, roughly along its centre line. The conductors hang to either side of it, and the open data doesn't say how far out.
2. **Every map has a position error.** The line was put on the map from aerial images, and it may sit a few metres off to one side. We'll find out what error our data has when we open its description.
3. **A line may be missing from the data altogether.**

The 1.1-metre difference is smaller than each of these inaccuracies. Comparing homes 'by the edge of the safety strip from the regulation' would mean claiming an accuracy we don't have.

**So we do something simpler and more honest: we measure the distance from the wall of a home to the line on the map, and divide it into bands.**

| Distance band | What it means |
|---|---|
| 0–10 m | the home is under the conductors or right next to them |
| 10–25 m | very close |
| 25–50 m | close |
| 50–100 m | nearby |
| more than 100 m | far |

Why is the first boundary at 10 m? It's well beyond the safety strip from the regulation, and it leaves a margin for the conductors hanging to one side of the centre line and for the line being drawn inaccurately. The boundaries are our own decision, not the law: they sit in the settings file, and later we'll check how much the result changes if we move them.

Three more decisions:

- **We measure from the wall, not from the centre of the building.** The danger starts at the wall.
- **We underestimate how close homes are.** The real conductor is closer to the home than the stroke on the map. We say so openly.
- **We take two sources of lines at once.** We don't know yet which one is more complete. For each home, the nearest line from either source is used, and the completeness map will show where the sources disagree.

**So a home in the nearest band isn't a breach of the rules. It's a place worth checking.**

## Step 2: How many people live nearby


The open data doesn't tell us how many people live in each home. The closest thing to it is the **number of dwellings**: the cadastre records it for every building.

But a dwelling isn't a person. Let's think about which way we'll be wrong:

- in villages with lots of empty houses and holiday homes, there are **fewer** people than dwellings;
- in care homes and hotels, there are **more** people.

So we don't trust the cadastre blindly. We'll compare it with another official count of dwellings for the same area. If the numbers roughly agree, we can trust the cadastre. If they don't, we work out why.

## Step 3: How long it takes help to arrive, and where to start


To calculate travel time, we need two things: where crews set out from, and which roads they take.

1. **Where from.** We need a table of fire stations: where they are and what hours they're staffed. At night, only the ones staffed round the clock send crews out. That's why we calculate the time twice: by day and by night.
2. **Which roads.** We set the speed for a fire engine, separately for each road class.

**There's a boundary trap here.** The nearest fire station may sit in the next municipality, and the fastest route may run through a neighbour too. If we clip the roads exactly to the boundary, the times will be wrong, and the software won't show a single error.

**So we take the homes and lines inside the municipality, and the roads and fire stations with a margin around it.**

And one limitation. We only calculate driving time, on clear roads: no call handling, no time to turn out, no snow and no fallen trees. The real time is always longer. **Our travel time is a lower bound:** help definitely won't arrive any faster.

Now every home has two numbers: the distance to the line and the travel time. How do we get one decision out of two numbers – what to inspect first?

We could come up with a weighted formula. But with a formula, we can't see why a section came first. We use a table instead, the **urgency matrix**:

- along one side, the distance band;
- along the other, the travel time band;
- where they meet, a class from 1 (inspect first) to 5.

With a table like this, we can see straight away why a section got class 1: the homes are right next to the line, and it takes a long time to get there. The table sits in a separate file, and the company can adapt it to its own needs without touching the code.

The matrix isn't the probability of a fault. It shows how bad things will be **if** one happens.

## Step 4: How we'll check the result


A result that can't be checked is no use to anyone. So we need to know in advance how we'll check it.

The key word here is 'in advance'. It's tempting to calculate first and then choose a check the result will pass. To stop that happening, we wrote the checking rules into the tool's repository **before the first calculation**. The date they were written shows that the rules came before the result [2].

| What we check | How | What counts as a failure |
|---|---|---|
| Distances | a random sample of buildings near the lines and far from them, checked by eye on an aerial photograph | on the photograph, a home is clearly in a different band from the calculated one |
| Totals | dwellings totalled by sub-area against dwellings totalled by building | the totals don't match exactly |
| Dwellings | the cadastre against another official count | large discrepancies that we can't explain |
| Travel time | a few routes worked out by hand, and an independent formula | a time of a different order of magnitude |
| Portability | the same tool on another municipality, Cabrales, without changing a single line of code | we have to change the code |
| Robustness | recalculating with different band boundaries and speeds | the list of sections to inspect first changes completely |

**Whatever a check shows is a result of the work on the project, even if we don't like it.**

## What the tool doesn't do


Let's write this down too, so we don't promise more than we deliver later on:

- it doesn't check whether the regulation is being met: for that, we'd need to know where the conductors really hang;
- it doesn't work out who loses power: that needs the network layout;
- it doesn't assess electromagnetic fields;
- it doesn't claim that every line in the data is overhead: some may be underground;
- it doesn't say how likely a fault is.

## What we found


Every word in the specification can now be measured, and for each one, we know which way the error pulls:

| Word | How we calculate it | Which way the error pulls |
|---|---|---|
| 'close to a line' | the distance from the wall to the line on the map, in bands | the real conductor is closer |
| 'how many people' | the number of dwellings from the cadastre, with a cross-check | in villages, there are fewer people than dwellings |
| 'how long it takes' | a fire engine's time on clear roads | the real time is longer |
| 'what to inspect first' | the class from the urgency matrix | — |

The surprise was the first step. We thought we'd rely on the distance from the regulation, but the calculation showed it's almost the same for every line. So the bands became the basis instead.

The specification is ready. It gives us the order of work:

1. the municipal boundary;
2. lines from two sources, and the completeness map;
3. residential buildings and dwellings;
4. the distance from each home to the line – the first version of the tool;
5. travel time;
6. urgency and line sections;
7. checks;
8. the plugin.

## Your data


For our own area, the things we usually change are:

- the boundaries of the distance and time bands;
- the speeds for each road class, to suit our own terrain;
- the urgency matrix, if the company has its own rules.

All of these sit in settings files; there's no need to change the code. In another country, the regulation and its distances will be different, but the reasoning is the same: first work out what the regulation gives, and then compare it with the accuracy of our own data.

## Summary


**New terms**

- **Distance band:** a step of distance from a home to the line. *Example:* 10–25 m.
- **Lower bound:** a value the real quantity can't be smaller than. *Example:* our travel time.
- **Urgency matrix:** a 'distance band × time band → class' table. *Example:* a home right next to the line, a long way to drive – class 1.
- **Completeness map:** a map that shows where the sources of line data agree and where they disagree.

**Key points**

- Every word in the specification has to be turned into something we can measure.
- The regulation gives 5 m for lines up to 220 kV and 6.1 m for 400 kV. That difference is smaller than the inaccuracy of the data, so we compare homes by distance band.
- For every measurement, we say which way it's wrong.
- We take the roads and fire stations with a margin beyond the municipal boundary.
- The checking rules were written down before the calculation.

## Questions for an engineer

1. **Why don't we compare homes by the distance from the regulation, if the regulation is the law?**

:::{dropdown} Answer
The regulation gives 5 m for every line up to 220 kV and 6.1 m for 400 kV. The difference is 1.1 m. But we don't know where the outermost conductors hang, and the line on the map is drawn with an error. Our inaccuracies are larger than the thing we'd like to tell apart.
:::

2. **Why can't we clip the roads exactly to the municipal boundary?**

:::{dropdown} Answer
The nearest fire station and the fastest route may lie beyond the boundary. A clipped road network will give the wrong times, and the software won't show a single error.
:::

3. **Why are the checking rules written down before the calculation?**

:::{dropdown} Answer
The date they were written proves that the rules came before the result. That protects us from the temptation to bend the checks to fit whatever we get.
:::

## Exercises

1. **Recall.** From what to what do we measure the distance, and why is the real distance to the conductor smaller? [Answer](#en-sol-1-2-1)

2. **Fill the gap.** Some words are missing: 'We take the homes and lines inside the municipality, and the roads and fire stations ______.' [Answer](#en-sol-1-2-2)

3. **Recall: what depends on the place.** Where do we keep what only holds true for one municipality – in the code or outside it – and why? [Answer](#en-sol-1-2-3)

## The open question


The specification is ready, and before any calculation, we need the area itself: the municipal boundary. How do we get it in QGIS with code rather than with the mouse? And where does code start, anyway: where do we write it, and how do we run it?

## Notes and sources


1. Ministerio de Industria, Comercio y Turismo, 'Guía Técnica de Aplicación: ITC-LAT 07. Líneas aéreas con conductores desnudos', April 2019, revision 2: section 5.12.2 (distance to buildings) and table 15 (electrical distances).
2. LineReach repository, file `CHECKS.md`. <https://github.com/ElviraGD-lab/linereach>
