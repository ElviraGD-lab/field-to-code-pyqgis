---
title: "Prologue. Homes by the lines and the road to them"
---

## How it all began

At the end of October 2018 snow fell in the mountains of Asturias, and on 28 October about 15,000 homes were left without electricity; about twenty roads were closed by snow and fallen trees [1]. Two days later the supply was back almost everywhere, but 820 customers were still waiting: 500 in Somiedo and 320 in Lena, on the stretch between Bueyes and Pajares [2, 3].

For us, what matters in this story is not the big number but the small one. Fifteen thousand homes got their power back quickly, while a few hundred waited longest of all, and 320 of them were on a single stretch near the pass. Why this happens is easy to see from a bulletin of the 112 Asturias emergency service about another snowfall, in February of the same year. At that time about 10,000 customers could have been left without power, about 2,500 of them in Mieres, Aller and Lena, and the service named as the main difficulty not the repair itself but the road to the site of the fault: fallen trees, landslides, closed passes [4]. A line is repaired quickly where it can be reached quickly, and those who wait longest are the ones who live by the line and far from help.

Both of these conditions can be seen on a map long before any snowfall. We know where the buildings stand, where the lines run, where the fire stations are and which roads lead from them. So a list of such buildings can be drawn up on a quiet day, not on the night of the outage, and out of that thought grew the question of the book: **which residential buildings stand close to overhead power lines, and how long does help take to drive to them?**

## How common this story is

We might conclude that 2018 was an exception, but the data of the 112 Asturias service say otherwise. From 15 June 2012 to 19 November 2026 the service recorded 35,461 incidents involving trees and lines, and they occur in all 78 municipalities of the region; in Lena alone there are 617 [5].

These numbers have to be read with care, and the service itself warns about this. They are calls, not verified damage, and one incident can appear in the table under several types – for example, as a tree on a road and as a tree on the conductors [5]. And a tree that fell where there was nobody to call did not get into the table at all. So we cannot say "617 trees fell in Lena". We can say something else, and it is enough: trees, lines and roads in these mountains collide all the time, year after year, and not only in the big storms.

## Why code is here

We are engineers from the field; maps and QGIS we know. And for Lena alone the answer, to be honest, can be had with no code at all: load the lines and the buildings, build a strip around the lines and select the buildings that fall inside it. That is one evening's work.

Code is needed when the evening has to be repeated. Asturias has 78 municipalities, and doing the same thing with the mouse seventy-eight times is a sure way to make a mistake somewhere and not notice it. The data change as well: the map of lines in OpenStreetMap is edited constantly, the cadastre is updated, and in half a year everything would have to be done again.

But for us the third reason matters more. After work with the mouse a result remains, but the way it was obtained does not: nobody, ourselves included, will be able to check afterwards what exactly was done. Code is that way, written down. It can be read, run again, run on another municipality, and an error can be found in it. For work that people have to trust, this is, in our view, the main thing.

That is why we build a tool for QGIS. It is called **LineReach**, and by the end of the book it will be a plugin that anyone can install. And on the way we will learn what we cannot yet do – write code.

## What we count as "close"

The first thing that comes to mind is to take the distance from the regulation. The Spanish regulation for overhead lines forbids building in the strip beneath the conductors plus a margin on each side, and that margin is calculated like this [6]:

```
strip_m = max(3.3 + d_el, 5.0)
```

Here `strip_m` is the margin to the side of the outermost conductor, in metres; `d_el` is the electrical distance from the table in the regulation, which depends on the voltage: 1.70 m for a 220 kV line and 2.80 m for 400 kV; and `max(…, 5.0)` means that the margin is never less than five metres. If we put the numbers in, we get 5.0 m for all lines up to 220 kV and 6.1 m for 400 kV.

It turns out that the weakest and the most powerful line differ, by the regulation, by only 1.1 metres. And the line itself is drawn on the map with an error of several metres: according to the specification of the BTN database, the root mean square positional error is 3 metres, and the maximum is 5 metres [7]. If we divide the buildings by such a boundary, we will be displaying a precision the data do not have. So we do it more simply and more honestly: we sort the buildings by distance into five groups – up to 10 metres, from 10 to 25, from 25 to 50, from 50 to 100 and beyond one hundred. A building in the first group does not thereby breach the regulation; it is simply a place worth a closer look.

## One network on two maps

Power lines in Spain are found in two open sources: on the OpenStreetMap map and in the BTN database of the national institute IGN. We intended to choose the better of the two, and the trial calculation of 29 November 2026 showed that we must not choose.

By total length the sources almost agree: in Lena, 205.1 km of lines in one and 202.5 km in the other. But when we looked at which residential buildings stand closer than 25 metres to a line, we got 153 buildings by the first source, 156 by the second and only 81 by both at once, and 228 in all [8]. That is, each source knows lines the other does not, and by taking only one we would have lost roughly a third of these buildings without even finding out. It seems to us that this is the most useful lesson of the trial calculation: "almost the same length" does not at all mean "the same lines".

So the tool takes both sources at once and, for each building, looks for the nearest line from either of them. And the places where the sources disagree it shows on a separate map: there somebody ought to go out and check on the ground. The trial calculation itself we will go through again in the book, step by step, and if the numbers come out different, we will say so.

## How long the drive is

For each building we calculate how many minutes it takes to drive to it from the nearest fire station – by day from any, by night only from those staffed round the clock. The truth about this number has to be told straight away: it is always smaller than the real one. We calculate a clear road, with no time for taking the call and assembling the crew, with no snow and no tree across it, and in a storm the drive takes longer. So we call it a lower bound and do not pass it off as the arrival time.

## How we will check

The easiest thing in work like this is to get a handsome map and believe it. To keep that from happening, we wrote down the rules of checking before we calculated the first distance; they are in the open repository, and the date of the entry is visible there [9].

The rules are simple. We will compare the distances against aerial photographs for randomly chosen buildings, and the number of dwellings against an independent official count. The sums over the parts of the municipality must agree exactly with the overall sum. We will calculate several routes by hand to check the travel time. We will run the tool on another municipality, Cabrales, without changing the code. And finally, we will recalculate everything with different group boundaries and different road speeds, to see whether the answer holds or falls apart under small changes. If some check does not pass, that is a result too, and it will be in the book.

## What the tool will not say

It will not say whether a tree will fall on a line: it shows whom a fault will affect if it happens, not how likely it is. Nor will it say who exactly will be left without power, because that takes the connection diagram of the lines, and it is not open. Whether the regulation is complied with, it does not check either: that takes the real conductors and their sag, not a line on a map.

And what it counts is not people but dwellings – as many as are recorded in the cadastre. Some of the houses stand empty, so there are usually fewer people. Finally, the map with every building stays with whoever runs the tool: in the book and in the open results there will be only totals by sub-area, and where there are fewer than five buildings there will be no number at all.

## Who needs this

The company that owns the lines has to decide which line sections to inspect and clear first, and it is sensible to start with those that have more housing nearby and take longer to reach. For the firefighters and the 112 service it is useful to know, before the storm, which buildings by the lines are furthest from help. The municipality needs the overall picture – in which parts of its territory both conditions come together.

And we need it ourselves no less. At the end we will have a working tool and the skill the book was written for: to take a task, break it into steps, write those steps down as code and check what came out.

## How the book is built

We start from zero and skip nothing. First we agree on what exactly we are building, then we set up the workplace. Then we learn the foundation of the Python language, and we do it on the numbers of the project itself: the first formula we write down as code is that same safety strip from the regulation. Next we work out how QGIS is built on the inside and how to control it from code. And after that comes the project itself: lines, buildings, distances, the first working version, roads and travel time, checks and, finally, the plugin.

Each lesson has one topic, worked through to the end, with code that we ran ourselves. The errors we ran into stay in the text, because they are what we learn from fastest. And each lesson says what to substitute in order to do the same thing on our own municipality. What is needed for the work and how a lesson is built is told on the next page, "How to work with this book".

## Notes and sources

1. El Independiente, «El temporal deja en España apagones, cortes de vías y trenes interrumpidos», 28.10.2018. <https://www.elindependiente.com/?p=386542> (accessed 01.12.2026).
2. La Voz del Trubia, «Quirós, Teverga y gran parte de Somiedo recuperan la luz», 30.10.2018. <https://lavozdeltrubia.es/2018/10/30/quiros-teverga-y-gran-parte-de-somiedo-recuperan-la-luz/> (accessed 01.12.2026).
3. Público, «Menorca recupera la electricidad pero más de 800 asturianos siguen sin luz por el temporal», October 2018. <https://www.publico.es/sociedad/menorca-recupera-electricidad-pero-800-asturianos-siguen-luz-temporal.html> (accessed 01.12.2026).
4. 112 Asturias, «El 112 Asturias coordinará las actuaciones para el restablecimiento del suministro eléctrico y telefónico», February 2018. <https://www.112asturias.es/112-asturias-coordinara-actuaciones-para-restablecimiento-suministro-electrico-telefonico> (accessed 01.12.2026).
5. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026. Number of incidents by day, municipality and type, 15.06.2012–19.11.2026; data obtained on request. The totals are our calculation from these data.
6. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: section 5.2, table 15, and section 5.12.2. BOE-A-2008-5269, consolidated text. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (accessed 2 December 2026). Explanations: «Guía Técnica de Aplicación ITC-LAT 07», Ministerio de Industria, edition 2, April 2019.
7. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», section 4.1 «Exactitud posicional»: 4.1.1, root mean square error 3 m; 4.1.2, maximum error 5 m. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026).
8. LineReach, assumptions (`docs/ASSUMPTIONS.md`, A3) and data register (`docs/DATA.md`). <https://github.com/ElviraGD-lab/linereach> Data: © OpenStreetMap contributors (ODbL 1.0); BTN CC-BY 4.0 ign.es; Dirección General del Catastro, INSPIRE Buildings.
9. LineReach, rules of checking (`CHECKS.md`); first entry 19.11.2026. <https://github.com/ElviraGD-lab/linereach>
