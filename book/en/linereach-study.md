---
title: "Our study"
---

This book does more than teach us to write code for QGIS. Together with the tool we are carrying out a real scientific study: we are finding out whether open maps allow us to count honestly how many dwellings stand near overhead power lines. Everything we learn in the book is needed for this study.

## Where it came from

The idea is mine, the author's. I live in a village in the mountains of Asturias. When a storm comes, I see the lights go out, and I know what waiting means: no heating, no phone, sometimes for more than a day.

I see something else as well. Asturias does a great deal for its mountains: tarmac reaches almost every village, fire stations work across the region, and the 112 service brings everyone together. But a mountain stays a mountain. A line runs through a forest, a tree falls on the conductors, and the road to the fault is blocked by that same tree.

I am a surveyor. I decided to learn modern geo-engineering from scratch, to bring maps and energy together for people's benefit, and to devote my further work to this. This book is the diary of that learning. My big project, Pajares, is about where trees fall on lines in a storm, and it is planned for a year. I decided to begin with a small, clear question: which homes stand near lines, and how long help takes to reach them.

## Why there is no answer to this question yet

The exact diagram of the lines is known to the companies that own them. As far as we know, these data are closed in most countries, Spain included: the network is considered important for security. Researchers, municipalities and fire services cannot see them [1].

What remains are open maps. For Asturias there are three: OpenStreetMap, the national BTN database and the regional map of 2003. In the work we have found, such maps have almost always been checked for large transmission lines. But the lines that pass village homes are different ones, distribution lines, and, as far as we know, hardly anyone has measured how accurately they are drawn [1].

Hence the rarity of such work. Closed data cannot be studied, and it is unclear how far open data can be trusted.

## What "a real study" means

It differs from a training exercise not in difficulty but in its rules. We have five:

- **A question that has no answer yet.** We have not found any work that compares open maps of such lines with each other to within metres and shows how the number of homes near lines changes with the choice of map [1]. So far our search has not been systematic (December 2026); we will do a systematic search before the paper.
- **The plan is written down before the data.** What we compare, how we calculate and what will count as the answer are decided in advance.
- **We check ourselves first.** On Lena we build the tool and learn. The proof will be Cabrales: we have not opened its lines, buildings or distances, and the finished tool has to run there without a single edit; if an edit is needed, we will record it as a failure of the check.
- **Any result is published.** Both the one we expected and the one we did not.
- **The work can be repeated.** The data are open, and every step is written down in this book.

## How we fixed the plan

When the data are already in front of us, it is easy, without noticing, to bend the conclusion towards what we want to see. That is why the plan is recorded in an open register before the calculations begin.

We registered the plan on 7 December 2026 on OSF, an open website for scientific plans. The record received a permanent address, and its date and text cannot be quietly changed [1]. If we have to depart from the plan, we will say so, with the date and the reason.

One thing is worth saying plainly. Before the registration, on 29 November 2026, we tried an early draft of the calculation on Lena once, to see whether it answered the question at all. This is recorded in the registration [1]. So for us Lena is a place to learn, not a proof.

## What we are asking

There are three questions:

- How far the three open maps agree with each other: where the lines are on them and how long they are.
- How far the number of dwellings closer than 25 metres to a line depends on which map is used.
- How far this number changes if the lines are shifted within the stated accuracy of BTN.

And one hypothesis, which we will test once, on all 78 municipalities of Asturias. Where the share of dwellings near lines is larger, the 112 service receives more calls per thousand dwellings about trees on wires, fallen wires and towers, and power cuts.

## What the study will not say

It speaks about areas, not about individual homes. Calls to 112 are calls, not verified damage. We do not reconstruct the network diagram, do not say who will be left without electricity, and do not draw up a list of its weak points. The results for each building stay with whoever runs the tool.

The work is independent and voluntary. It has no funding and is not carried out on anyone's commission [1].

## What there will be at the end

- An open tool, LineReach, that anyone can install.
- A measured answer: how far open maps of lines can be trusted in mountainous rural areas.
- Results useful for planning emergency services: we will send them to the 112 service of Asturias [1].
- This book, by which the whole path can be repeated.
- A scientific paper with the results, whatever they turn out to be.

## What we will learn

By the end of the book we will not only have made a plugin and learned PyQGIS. We will have gone along the whole path of a real study: posing a question, writing the plan in advance, checking our own method, saying honestly where the answer ends, and writing about the result so that someone else can check it.

## What it is called in the book

From here on the study has one name in the book: the **LineReach study**. Wherever this name appears, it means the study: its questions, the plan on OSF and everything we do for it.

## Notes and sources

1. LineReach study, registration on OSF: "Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan", the registered file is version 0.2 (date in the file: 8 December 2026; the OSF record is dated 7 December 2026, UTC). <https://doi.org/10.17605/OSF.IO/2CF6X>
