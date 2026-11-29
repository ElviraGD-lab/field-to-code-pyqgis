---
title: "Prologue: When the lights go out"
---

Before we write any code, we need to understand the problem: what happens, who it affects and what exactly we want to calculate. Otherwise, it's easy to do a correct calculation that answers the wrong question.

So we don't start with QGIS. We start with what happens when the power goes off.

## A rare kind of outage


**28 April 2025, 12:33.** The whole of mainland Spain and Portugal lost power.[1]

Almost a year later, ENTSO-E, the association of Europe's transmission system operators, published its final report. The blackout didn't have a single cause: several factors came together, and it all began with an uncontrolled rise in voltage on the grid, which set off a chain of disconnections.[1] It wasn't a storm, a fire or a fallen tree.

An outage like this is rare. It happened under clear skies and hit everyone at once.

**An ordinary outage works differently.** It comes with the weather, starts in one place and lasts longer. Our work is about the ordinary outage.

## An ordinary outage: Asturias, 2018


Let's put two reports from Asturias, a region in the north of Spain, side by side.

**February 2018.** A snowstorm. By morning, 10,000 people in ten municipalities are without power.[2] The region's emergency service takes over the coordination of restoring power and telecoms where trees have come down and slopes have slid.[3]

Its statement contains the sentence that matters most to us. Both electricity companies say the same thing: the hardest part isn't the repair, but getting to the fault – fallen trees, landslides and mountain passes and roads closed by snow are in the way.[3]

**October 2018.** Wet snow. Around 15,000 homes are without power, most of them in the south-west of the region; snow and fallen trees have blocked about twenty roads.[4] And the companies name the same reason again: the main difficulty is getting to the fault.[5]

Two things happen in both reports:

1. **The storm brings down lines** – the power goes off.
2. **Trees and snow block the roads** – help can't get through.

**So in the mountains, the danger isn't just the fault itself. It's also how long it takes to reach it.**

## It isn't just Asturias


Could this be a local story? Let's look at two major storms in other countries.

1. **United Kingdom, November 2021, Storm Arwen.** More than a million customers lost power. The regulator, Ofgem, spent six months working out what had gone wrong. Its conclusion about the cause: most of the damage to the network came from strong winds and from trees and branches falling on the lines. Nearly 4,000 homes were without power for more than a week.[6]
2. **Portugal, January 2026, Storm Kristin.** At the peak, more than a million customers were without power, and over 6,000 km of network was damaged. Two weeks later, power had been restored to about 970,000 customers, but around 30,000 were still waiting.[7]

**So this is a common picture: a storm, trees, lines – and thousands of homes that wait longest for help.**

## What makes a line dangerous for the people who live nearby


It's easy to mix up two different things here. Let's separate them.

1. **The danger from the line itself.** A fallen conductor can stay live. After Storm Kristin, the company E-REDES made a special appeal to residents to keep away from fallen and damaged lines and to report them.[8] A fallen conductor can also set fire to whatever is beneath it: one American utility, analysing the fire risk on its network, names fallen conductors as the most common cause of sparks, most often after contact with a tree. The same utility notes that the longer fire crews take to arrive, the more the fire has time to spread.[9] The closer a home is to the line, the greater this danger.
2. **Who loses power.** That doesn't depend on distance from the line. It depends on the layout of the network: who is connected downstream of the fault. A house right under the line may keep its power, while a village three kilometres away loses it.

**We're dealing with the first:** who lives near a line, and how quickly help can reach them. The second needs the network layout, and that isn't publicly available.

One more clarification. When people talk about homes near high-voltage lines, they often mean electromagnetic fields and health. We don't cover that.

## What the regulation says, and what it leaves out


Spain's regulation for high-voltage overhead lines is called ITC-LAT 07. It prohibits building in the strip under the conductors and next to it, and it sets the width of that strip.[10]

The regulation says nothing about:

- where people live near lines that have already been built;
- how many minutes it takes help to get there;
- which line section to inspect first.

**That's the difference between complying with the rules and knowing where the risk is.** A company that knows where its lines come closest to homes, and where help takes longest to arrive, can start its work on those sections.

## What we'll build


We looked for an open tool that answers two questions at once for any municipality: which residential buildings stand close to overhead power lines, and how long it takes help to reach them. **We didn't find one.**

So we're building it ourselves – in QGIS, with Python. The tool is called **LineReach**.

It takes the municipal boundary and open data on lines, buildings and roads. As its output, it gives:

- residential buildings and the distance from each one to the nearest line;
- how many dwellings those buildings contain;
- how many minutes it takes fire crews to reach each building;
- the line sections where inspection should start;
- a map of where the open data on lines can be trusted and where it has gaps.

We don't know yet what numbers we'll get. We'll only find out once we've written the code and it has done the calculations.

**What the tool doesn't claim:**

- a home close to a line isn't a breach of the rules, just a place worth checking;
- we calculate travel time on clear roads, and in a real storm it'll be longer;
- the tool doesn't know who will lose power.

We'll work through the example of Lena, a mountain municipality in the south of Asturias. The same path works for any municipality with lines, homes and roads. Wherever we need to plug in our own data, we'll point it out.

## How we'll learn


We know QGIS, but we've never written code. So we start Python from scratch, right inside QGIS, and learn only what our task needs.

Each step of the project is a lesson:

1. first, we decide what we want to know;
2. then we write the code and go through it line by line;
3. then we look at what we've got and check whether we can trust it.

There'll be mistakes too. There's no learning, and no engineering, without them.

**This is the diary of one project: how to build a tool from scratch, and learn exactly what it takes along the way.**

## Notes and sources


All sources are open and were checked on 29 November 2026.

1. ENTSO-E, '28 April 2025 Blackout' and the expert panel's final report, 20 March 2026. <https://www.entsoe.eu/publications/blackout/28-april-2025-iberian-blackout/>
2. RTPA, 'Unos 8.000 asturianos afectaos por cortes eléctricos y de telefonía', February 2018. <https://www.rtpa.es/noticias-asturias-ast:Unos--8.000-asturianos-afectaos-por-cortes-electricos-y-de-telefonia_111517900706.html>
3. 112 Asturias, 'El 112 Asturias coordinará las actuaciones para el restablecimiento del suministro eléctrico y telefónico', February 2018. <https://www.112asturias.es/112-asturias-coordinara-actuaciones-para-restablecimiento-suministro-electrico-telefonico>
4. El Independiente, 'El temporal deja en España apagones, cortes de vías y trenes interrumpidos', October 2018. <https://www.elindependiente.com/?p=386542>
5. COPE, 'El temporal y un tornado dejan a más de 50.000 personas sin luz', 29 October 2018. <https://www.cope.es/actualidad/espana/noticias/temporal-tornado-dejan-mas-50000-personas-sin-luz-20181029_283981>
6. Ofgem, 'Ofgem publishes full report following six-month review into networks' response to Storm Arwen', 9 June 2022. <https://ofgem.gov.uk/publications/ofgem-publishes-full-report-following-six-month-review-networks-response-storm-arwen>
7. E-REDES, 'Depression Kristin' and 'Two weeks after Kristin Depression: 970,000 customers with power restored', 11 February 2026. <https://www.e-redes.pt/en/depression-kristin>
8. RTP, 'Perto de 6.500 clientes da E-Redes ainda aguardam regresso da eletricidade', 19 February 2026. <https://www.rtp.pt/noticias/pais/perto-de-6500-clientes-da-e-redes-ainda-aguardam-regresso-da-eletricidade_n1720086>
9. Clatskanie People's Utility District, 'Spatial analysis reduces wildfire risk for electric customers', published by Esri. <https://esri.com/en-us/lg/industry/electric-and-gas/stories/cpud-case-study>
10. Ministerio de Industria, Comercio y Turismo, 'Guía Técnica de Aplicación: ITC-LAT 07', April 2019, revision 2, section 5.12.2.
