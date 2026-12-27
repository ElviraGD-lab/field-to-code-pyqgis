---
title: "What we build and for whom"
---

## Where we left off

So far we have only a question and a place. The question: which residential buildings stand close to overhead power lines, and how long does help take to reach them. The place: the municipality of Lena in Asturias. The future tool has a name, LineReach. There is no code, we have not opened QGIS yet, and not a single decision has been written down.

## What we want to know

In this lesson we write no code. We sit down and agree on what exactly the code will have to do: what the tool receives as input, what it produces and for whom, and what it will not do. An agreement written down like this is called a specification. By the end of the lesson all the decisions for the specification will have been made. We can write them into a file as soon as we have set up the workplace.

## Why we do not start with code

The first impulse is understandable: open QGIS, load the lines and the buildings and see what comes out. But very soon, along the way, we would have to decide things that have nothing to do with programming. Which buildings count as residential? Where do we measure the distance from? From whom do we calculate the travel time? If these are decided on the go, the decisions stay inside the code, scattered across its lines. And a month later somebody asks why some buildings are in the result and others are not, and the answer has to be dug out of the program.

So such decisions are written down separately and in words, before the code. A document like this is called a specification. For LineReach it will be the file `docs/SPEC.md`. It is already in the tool's repository and can be opened for comparison [1]. The specification comes with a rule that we will keep for the whole book: if the book, the code and the specification disagree on something, we correct the specification first, and everything else after it. Then for the question "what is the tool supposed to do, anyway" there is always one place where the answer is.

## What hides in our question

If we read the question slowly, a decision sits in almost every word. We go through them one by one.

We start with the words "residential buildings". How does the tool know that a building is residential? From the cadastre. The Spanish cadastre publishes buildings under the European INSPIRE standard, and every building there has the field `currentUse`, its main use. This field has six values [2]:

| Value in the data | What it is |
|---|---|
| `1_residential` | residential |
| `2_agriculture` | agricultural |
| `3_industrial` | industrial |
| `4_1_office` | offices |
| `4_2_retail` | retail |
| `4_3_publicServices` | public services |

We take only `1_residential`, and buildings where the field is empty we do not take at all. This is not the only reasonable choice, and it is better to see its price straight away. There is housing in buildings with a different main use too: think of a flat above a shop in a building recorded as retail. Our rule will not see such dwellings. How many of them there are in Lena we will count ourselves once we download the cadastre. Then we will know what our rule costs in numbers. For now it has the merit of being simple: it is easy to check and easy to explain, and for a first version that matters more.

By the way, what we will count is not buildings but dwellings, that is, flats and detached houses. The cadastre records their number for every building. People, however, the cadastre does not know: five may live in one flat and nobody in another, if it is a summer house. So in the results we write "dwellings" and do not convert them into people.

Next, the word "close". The simplest thing would be to take the distance from the law. The Spanish regulation for overhead lines, ITC-LAT 07, forbids building under the conductors and for a margin to the side of the outermost conductor. This margin is made up of 3.3 metres plus the so-called electrical distance, which depends on the voltage of the line, and it is never less than five metres [3]. If we put in the numbers from the regulation's table, for all lines up to 220 kV the margin comes out at exactly five metres, and for 400 kV lines at 6.1 metres. At first that is how we intended to calculate, and only later did we see the catch. The whole difference between the most ordinary and the most powerful line is 1.1 metres. But a line on the map is drawn with an error of several metres: according to the specification of the national BTN database, the root mean square positional error of clearly identifiable points is 3 metres and the maximum 5 [4]. For a line, which is drawn through its towers, often hidden by forest, the error is probably larger. A boundary thinner than the error of the map itself divides nothing; it only displays a precision we do not have. So we sort the buildings into five distance bands: up to 10 metres, from 10 to 25, from 25 to 50, from 50 to 100 and beyond one hundred. A building in the first band does not thereby break the law. It is simply a place worth a closer look.

The words "overhead lines" make us admit honestly what we do not know. In open data a line is just a stroke on a map, and whether it runs on towers or lies underground is not always recorded. We cannot fix that. So the specification says directly: the tool does not claim that every line on the map is overhead.

We take the word "help" to mean the firefighters. Other services come too, but fire stations have permanent addresses from which a route can be calculated, and to begin with that is enough. Why not the crews of the electricity network, who repair the line? Their bases are not published, while the addresses of fire stations are. And trees fallen on roads and conductors are exactly what people call 112 about: 112 Asturias records such calls under their own types [5]. And since 2013, 112 itself and the fire stations of the region, except the municipal services of Oviedo and Gijón, have been one organisation, SEPA [6].

And the last, "how long". This is the time by road from the nearest fire station to the building, separately by day and by night, because not all stations work at night. Such a time is almost always smaller than the real one: we calculate only the road itself, without taking the call and assembling the crew, without snow and fallen trees. The few cases where it may come out longer we will record in the assumptions. So in the specification it is called a lower bound, and it must not be passed off as the arrival time.

## Who will look at the result

Our calculation is, in essence, a single one: for each residential building, the distance to a line and the time in which it can be reached. But different people will look at it, and each needs a different view of the result.

The engineer of the distribution company needs not the building but the line. He decides which line sections to inspect and clear first. He needs the line cut into sections and, for each section, how many dwellings are nearby and how long the drive to them is. The firefighters and the 112 service, on the contrary, need the buildings themselves: which ones stand by the lines and at the same time furthest from a station. And the municipality needs the picture by territory, in which of its parts both things come together, and also a map that can be shown to residents without revealing who lives where.

Out of these three people grew the first three outputs. Three more we added for other reasons. Here are all six:

| No. | What | In what form | For whom |
|---|---|---|---|
| 1 | Residential buildings: distance to a line, distance band, number of dwellings, travel time, urgency class | GeoPackage | firefighters, 112 |
| 2 | Line sections: dwellings nearby, longest travel time, urgency class | GeoPackage | distribution company |
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Zone grid, without individual buildings | GeoTIFF | municipality, everyone |
| 5 | Completeness map of the line data | GeoPackage | everyone |
| 6 | Run report: which data, of which date, which version of the tool, which settings | text | whoever repeats the calculation |

The first two rows mention an urgency class. It is a number from 1 to 5: class 1 is the one to look at first. The class is there to join our two measurements: a building right by a line that takes a long time to reach should come at the top of the list, and one far from any line and close to a fire station at the bottom. We will sort travel time into bands too, and each pair "distance band – travel-time band" will get its class. These pairs and their classes are written in the urgency matrix. We will draw up the matrix itself once we have travel times.

The zone grid is the same picture as the table by sub-area, only in even cells: the map is divided into equal squares, and each square, a zone, shows the urgency in that place rather than individual buildings. It can be published, because no individual building is visible in it. The completeness map is needed because we take the lines from two sources, and they do not always agree. Where one shows a line and the other does not, the result can be trusted less, and that has to be visible. The run report is needed for the future. The data change, and when somebody gets different numbers a year from now, the report will show what changed: the data, the settings or the tool itself.

## What the tool receives

Here one rule matters more than any list: everything that depends on the place comes from outside. Nothing may remain in the code that is true only for Lena.

So as input the tool receives layers: the municipality boundary; the power lines, one layer or several; the residential buildings with the number of dwellings; the roads with the road class; the fire stations with their working hours; and, if needed, the sub-areas – any layer of polygons into which the municipality is divided. And three settings files as well: the speeds by road class, the boundaries of the distance bands and the urgency matrix.

Buildings and lines we take inside the municipality, and lines also for a kilometre around it: a line beyond the boundary may turn out to be closer to a building than the lines inside. Roads and fire stations we take with a margin of 20 kilometres, because the nearest station and the fastest road may well turn out to be in the neighbouring municipality [1]. But we take only the stations of the service responsible for our municipality: a station of the neighbouring region may be nearer by road and still not be the one sent to us.

Why such strictness? For the simplest check there can be: run the tool on another municipality and not touch the code. If something has to be edited, then Lena is still somewhere inside.

## What the tool does not do

We consider this section of the specification very nearly the most important one. If we do not write down what the tool cannot do, sooner or later it will be used for anything and everything.

LineReach does not check whether the regulation is complied with: that takes the real conductors and how they sag, not a stroke on a map. It does not say who will be left without power, because that takes the network diagram, and it is not open. It does not assess electromagnetic fields and does not claim that every line on the map is overhead. And it does not say how likely a fault is. It shows whom a fault will affect if it happens [1].

## Did you know

We will take the buildings from the cadastre kept by the Dirección General del Catastro. It publishes its INSPIRE datasets for the whole of Spain except País Vasco and Navarra [7]. There the cadastre is kept by these territories themselves, and the building data come from their own services. For our tool this is a good lesson. If we had "hard-wired" into the code the download of buildings from one national service, LineReach could not be run in Navarra. So the buildings come in as a ready layer, and where that layer came from is decided by whoever runs the tool.

## Programmer's secrets

A specification is convenient to write in Markdown format. It is ordinary text with just a couple of conventions: a hash sign `#` at the start of a line makes a heading, and vertical bars draw a table. A file with the extension `.md` opens in any editor, and GitHub shows it as a formatted page. One and the same specification is convenient both to write and to read.

The first line of the specification carries the version and the date, and with every change they change. For now this seems a formality. But a month from now we may find ourselves with two different versions in front of us, and without a date there is no telling which is newer.

And one more habit: the section "what the tool does not do" is better written straight away, together with the first lines of the specification. When the work is already under way, giving up ideas is much harder.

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
| urgency class | a number from 1 (look first) to 5 that a building gets from the pair "distance band – travel-time band" |
| urgency matrix | the settings file that records the class for each such pair |
| zone grid | a map of equal squares; each shows the urgency in that place, with no individual buildings |
| line section | a piece of line; we cut the line into such pieces in order to compare them with one another |
| sub-area | any part of the municipality for which totals are calculated |
| run report | which data, version and settings gave this result |
| GeoPackage | a `.gpkg` file that holds layers with geometry and tables |
| GeoTIFF | a `.tif` file with a raster that knows its place on the map |
| CSV | a text file holding a table, where the values in a row are separated by a comma or a semicolon |
| Markdown | a simple text format for documents, an `.md` file |

## If something goes wrong

Errors in a specification give no messages, as errors in code do. They surface later, when fixing them already costs more. Three occur most often, and two of them were ours as well.

The first is an output that nobody is there to look at. It is easy to think up a handsome layer. So for every output in the table we fill in the column "for whom", and if there is nothing to put in it, the output is superfluous.

The second is a place hidden in the specification itself. In the first draft we had totals "by parish". But parishes as a unit of division exist only in Asturias and Galicia, and with such a specification the tool could not have been run in, for example, Cantabria. We replaced parishes with "sub-areas" – any layer of polygons that the user has [8].

The third is a precision that is not in the data. We started from the boundary of the safety strip in the regulation and only later realised that the difference between these boundaries is smaller than the error of the map. The switch to distance bands is recorded in the rules of checking, with the date and the reason [8].

## Your data

For your own municipality no data are needed yet, only a map and a search on the internet. Find out four things. Which company distributes electricity there? Where do the firefighters come from, and how many stations are nearby? Into which parts is the municipality divided in official statistics: parishes, districts, census sections? And is there an open layer of buildings with their use and number of dwellings? In Spain this is the cadastre, and in País Vasco and Navarra their own cadastral services.

If all four questions have an answer, the tool will work on this territory. If one of them does not, that is where the work will have to start.

## Three questions to think about

1. Why do we count dwellings and not people?

:::{dropdown} Answer
Because the cadastre records the number of dwellings in each building, but how many people live in each dwelling it does not know. We do not pass one off as the other: in some dwellings a family lives and others stand empty, so there may be more people than dwellings or fewer.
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

1. Write a specification for your own municipality in three lines: the question in one sentence; three users and the decision that each of them makes; one thing the tool will not do on this territory.

:::{dropdown} Answer
There is no single correct text, but a good one has three marks. The question has no words that can be understood in two ways: instead of "nearby" there is a distance, instead of "quickly" a travel time. For each user a decision is named, not an interest: not "it is important for the company to know" but "the company decides which sections to clear first". And the refusal is named directly, for example "does not say who will be left without power".
:::

2. By the regulation, the margin to the side of the outermost conductor is 3.3 metres plus the electrical distance, but not less than 5 metres. For a 400 kV line the electrical distance is 2.80 m, for a 20 kV line 0.22 m. Calculate the margin for both lines.

:::{dropdown} Answer
For 400 kV: 3.3 + 2.80 = 6.1 metres, which is more than five, so the margin is 6.1 m. For 20 kV: 3.3 + 0.22 = 3.52 metres, which is less than five, so the minimum applies and the margin is 5.0 m [3]. The difference between the lines is 1.1 metres.
:::

3. One building stands 18 metres from a line, a second 25 metres, a third 140. Which band does each fall into? Which of the three cases cannot be settled until we have agreed on the boundaries?

:::{dropdown} Answer
18 metres is the band from 10 to 25, and 140 metres is beyond one hundred. But 25 metres lies exactly on the boundary, and from the words "from 10 to 25" and "from 25 to 50" there is no telling where to put it. A rule is needed, for example this one: the lower boundary belongs to the band, the upper one does not. Then 25 metres falls into the band from 25 to 50. It is exactly such small things that the specification has to settle before the code.
:::

## Notes and sources

1. LineReach, specification (`docs/SPEC.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. Dirección General del Catastro, Servicios INSPIRE de Cartografía Catastral, buildings dataset (Buildings, BU). <https://www.catastro.hacienda.gob.es/webinspire/index.html> ; values of the field `currentUse`: P. Gómez Domínguez, "Conjunto de datos de edificios (BU) en la Dirección General del Catastro", JIIDE 2017. <https://www.idee.es/resources/presentaciones/JIIDE17/Apresentacoes_JIIDE2017_Conjunto_datos_edificios_BU_en_la_Direccion_General_del_Catastro_Pablo_Gomez_Dominguez.pdf> (presentation accessed 27.12.2026).
3. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 "Líneas aéreas con conductores desnudos": section 5.2, table 15, and section 5.12.2. BOE-A-2008-5269, consolidated text. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (accessed 02.12.2026). Explanations: "Guía Técnica de Aplicación ITC-LAT 07", Ministerio de Industria, edition 2, April 2019.
4. Instituto Geográfico Nacional, "Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones", section 4.1 "Exactitud posicional": 4.1.1, root mean square error 3 m; 4.1.2, maximum error 5 m; both are measured on clearly identifiable points, at least 40 per MTN50 sheet, against a reference accurate to 50 cm. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (accessed 02.12.2026).
5. Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias, number of incidents by day, municipality and type, 15.06.2012–19.11.2026; types "Caída de árbol", "Árbol o rama sobre vía o vehículo", "Árbol o rama sobre tendido eléctrico", "Caída de tendido eléctrico o poste", "Falta de suministro eléctrico". Extracción de 19/11/2026. <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/sepa_112_trees_powerlines_2012_2026.csv>
6. Ley del Principado de Asturias 1/2013, de 24 de mayo, de medidas de reestructuración del sector público autonómico: preamble, point 8, and article 3 – SEPA was created by merging 112 Asturias and Bomberos del Principado de Asturias. BOE-A-2013-8930. <https://www.boe.es/buscar/act.php?id=BOE-A-2013-8930>
7. datos.gob.es, "Servicio de Parcelas Catastrales (Inspire)": the Dirección General del Catastro provides INSPIRE datasets for the whole country except País Vasco and Navarra. <https://datos.gob.es/es/catalogo/e05250001-servicio-de-parcelas-catastrales-inspire>
8. LineReach, rules of checking, section "Changes to these rules", entries of 29.11.2026 (`CHECKS.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
