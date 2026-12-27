---
title: "The data register and licences"
---

## Where we left off

The tool folder `linereach` already holds four documents. The specification `docs/SPEC.md` describes what the tool does. The version plan `docs/ROADMAP.md` says in what order it will grow. The assumptions `docs/ASSUMPTIONS.md` list where the calculation is simpler than real life. And the rules of checking `CHECKS.md`, written in advance and dated, say what we will count as a failure.

The specification, in its inputs section, names the sources: OpenStreetMap, BTN, the cadastre. But it says nothing about whose data these are, on what terms they can be taken and what we owe in return. And this has to be known before the first download, not after the first publication.

## What we want to know

Today a fifth document appears in the tool folder, the data register `docs/DATA.md`. For each source it records what we take and where from. It also records the licence, the exact attribution and the conditions that follow from the licence for us. The last part of the register stays empty for now: we will fill it in on the day we download each source.

By the end of the lesson `linereach/docs` will hold the file `DATA.md`, and we will know three kinds of conditions that we will meet in Spain's open data.

## First, one picture to correct

The words "open data" are easy to read as "take it and do what you like". That is not so.

**In short:** open data can be taken free and without permission, but with conditions.

An example. We are making a figure for 112: the power lines of Lena on an orthophoto background, with the parts of the municipality coloured by the number of dwellings by the lines. All four layers in the figure are open. And yet each layer has an owner, and each owner has set a condition. One asks for the figure to be credited with exactly this phrase. Another asks for credit and one more thing: if we hand out a database built from their data, it can only be on the same terms. A third allows the results to be shown but forbids handing out its original files.

Such a condition can be broken without meaning any harm: simply by not knowing about it. So the conditions are written down in advance, in one place, and checked against this record before every publication.

## The picture of the lesson: a material's certificate

On a building site every batch of material comes with a certificate. It states what the material is, who made it, when, what grade it is and with what restrictions it may be used. Without a certificate concrete does not go into the work, even if it looks excellent. A year later, when a crack is found in the wall, the certificate makes it possible to trace where the material came from.

The data register is exactly such a certificate for every layer that the tool reads. A year from now it answers two questions: where a number in the result came from, and whether we had the right to show it like that.

| | Without a register | With a register |
|---|---|---|
| We are preparing a figure for a report | we try to recall where the layers came from and write the credit in our own words | we copy the exact attributions from the register |
| A company asks for the file with every building | it is unclear whether it can be given | the conditions of every source in this file can be seen |
| A year later we recalculate | it is unknown which date of data gave the previous answer | the register records the file, the date of the data and the date of download |
| Another person wants to repeat the calculation | asks us for the files | downloads them themselves from the register's records |

## What a data licence is

**In short:** a licence answers two questions: what we may do with the data and what we are obliged to do in return.

The licence is written by the owner of the data, and we accept it at the moment we download the data or use the service. Nobody signs a contract, but the conditions are no weaker for that. The cadastre, for example, says it plainly: the licence is granted automatically, and using the service means that its conditions are accepted [7].

We need three things from a licence, and we will carry them over into the register:

1. **Whether the data can be used in our work, commercial work included.** For all our sources they can.
2. **Attribution.** With which phrase, and where, the owner is named.
3. **Special conditions.** Everything else that restricts us: what must not be handed out, what the result must not be called, on what terms a derived database may be handed out.

In Spain's open data we will meet three kinds of conditions. We take them one by one, from simple to complex.

## Kind one: attribution only (CC BY 4.0)

**In short:** we can do anything, but with attribution exactly by the owner's formula.

CC BY 4.0 is the Creative Commons "attribution" licence. This is how IGN and CNIG (the Centro Nacional de Información Geográfica, the centre that distributes the data of the IGN) hand out their data: the BTN database, the PNOA orthophoto, boundaries. The basis is Orden FOM/2807/2015. Its article 4 says that the digital geographic products of the IGN may be used freely and at no cost, provided that the origin and the owner of the data are stated as the licence requires [4][5].

The IGN attribution is not written in our own words. The licence gives a formula: the product identifier, the date, `CC-BY 4.0` and the producer. An example from the licence itself:

```
BTN25 2014-2015 CC-BY 4.0 ign.es
```

The attribution has to be visible next to the data: under a map, a figure or in a viewing window [4]. For the BTN we will take, the formula is as follows. The date we will learn when we download the file:

```
BTN <date> CC-BY 4.0 ign.es
```

And if we have made something from the data rather than showing it as it is, "Obra derivada de" is added in front [4]. This is our case: distance bands to the BTN lines are already derived work.

```
Obra derivada de BTN <date> CC-BY 4.0 ign.es
```

Services have a detail of their own. The PNOA orthophoto we will not download but view through an IGN map service. Such a service sends, on request, a ready-made picture of the map of the place asked for; the standard it works by is called WMS (Web Map Service). For a service the licence says to take the formula from the service's own description [4]. For the PNOA orthophoto service it reads `CC BY 4.0 scne.es` [8].

The same licence, CC BY 4.0, is used by IDEAS, the spatial data infrastructure of the Principado de Asturias. From there we will take the municipality boundary and the parishes. The IDEAS terms ask us to cite the Administración del Principado de Asturias as the source of the data in these words: "Origen de los datos: Administración del Principado de Asturias", with a link to its official website, and to state the date of the last update of the data [6]. There is no ready formula with the product name there, as the IGN has. So we write the words of IDEAS exactly, and add the licence, the name of the service and the year ourselves:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, <year>)
```

One layer of this service, the municipal boundaries, names another holder in its description: the Instituto Geográfico Nacional [11]. When these boundaries are on the map or in the calculation, we add to the attribution: `límites municipales: Instituto Geográfico Nacional (IGN)`. This service gives no date of last update, so in its place we write the year in which we took the data.

## Kind two: attribution and "onwards on the same terms" (ODbL)

**In short:** attribution is always needed, and if we hand out a database built from these data, it can only be under the same licence.

This is the OpenStreetMap licence, the Open Database License, ODbL 1.0 [1]. Its attribution is simple. We have to name OpenStreetMap and make it clear that the data are under the ODbL. A link to the page `openstreetmap.org/copyright` is enough. The familiar form `© OpenStreetMap contributors` is also accepted [2].

The second condition is called share-alike. To understand when it applies, OpenStreetMap divides everything we make from its data into two kinds [3]:

| What we made | What it is called | What is required of us |
|---|---|---|
| A layer with every building and its distance to an OSM line | Derivative Database | if we give it to others, only under the ODbL |
| A map, a figure, a table of totals by parish | Produced Work | attribution; we choose the licence of the work itself |

And one more proviso. If we hand out a produced work, then at the recipient's request we have to offer them the data it was made from [3]. Everything that stays with us and is passed to nobody is not public use. In that case nothing has to be shared [3].

We go through an example. Suppose we have calculated for Lena the distances from buildings to OSM lines.

- **Case A, a public report.** We publish a table: how many dwellings are in each band in each parish. This is a produced work. Under the table we put `© OpenStreetMap contributors`.
- **Case B, a company's request.** The company asks for the layer with all the buildings and distances. This is a derivative database. If we give it, then under the ODbL, and the company too can hand it on only under the ODbL.

By the way, we do not give the layer with every building to anyone outside anyway: this is written in the specification, in the section on privacy. The register and the specification agree here, and that is good.

## Kind three: special conditions (the cadastre)

**In short:** results may be shown, the original files must not be handed out, and the result must not be passed off as the cadastre.

The cadastre's INSPIRE data have their own licence: "Licencia de acceso y uso de los servicios y conjuntos de datos INSPIRE de la Dirección General del Catastro", version 1.0, July 2016 [7]. Three of its conditions matter for us.

1. **Transformed information may be used, commercially too.** The licence allows public and commercial use of information that has been transformed. There is a transformation when the result is a different work [7]. A table of dwellings by distance band is a different work.
2. **The original files must not be handed out.** Neither on the internet nor in any other way, as long as they have not been transformed [7]. So the ZIP archive of Lena's buildings will never go into the tool folder or the repository.
3. **The result must not be called the cadastre.** New products must not present themselves as products of the cadastre. The licence says directly what this means: they must not be called "cartografía catastral", "información catastral" or similar words that could mislead [7].

This licence does not require attribution; its text has no such condition [7]. But we will name the source anyway: without it the calculation cannot be checked. Only we will name it so that it is clear that this is our result from cadastre data, not the cadastre itself.

A question arises at once: how will another person repeat the calculation if the cadastre files are not in our repository? The answer is the register. It records where the cadastre hands out buildings, of which date the data were and when we downloaded them. They download the same buildings themselves. This is even more honest than a copy in the repository: the data come from the owner, not from us.

## Our own data and data sent to us

That leaves data that are not openly available. We will put together the table of fire stations with their working hours ourselves. These are our own data, and we will choose a licence for them when we publish them. There are also data that an agency sends on request. Their conditions are then written in the agency's reply, and they are carried over into the register word for word. Such files themselves never go into the tool folder.

## The two halves of the register

**In short:** we write the first half now, the second on the day of download.

Now we know which sources are needed, their licences, attributions and conditions. This does not depend on when we download the data. But which exact file we took, of which date the data are and when they were downloaded will be known only at download time.

The two dates are easy to confuse, so we separate them straight away. Suppose in December we download a BTN file that IGN put together in June.

- **The date of the data** is June. It says what state of the world the file shows, and it is also part of the IGN attribution.
- **The date of download** is December. It says when this file reached us. If IGN publishes a new one tomorrow, it shows that ours is the previous one.

Both dates will later go into the run report, the sixth output of the specification.

## Writing `DATA.md`

We open the tool folder `linereach` in VS Code, select `docs` and create the file `DATA.md`. We write in English, like all the documents of the tool. Each source has a number – D1, D2… – like the assumptions A1, A2. That makes it easy to refer to a source from the code and the reports.

We will need one new Markdown convention, the link. The text of the link is written in square brackets, and the address straight after it in round brackets, with no space between the brackets:

```markdown
[OpenStreetMap](https://www.openstreetmap.org/copyright)
```

In the preview the word OpenStreetMap remains, and it can be followed to the page of conditions [9].

The table of sources has two names we have not met yet. Geofabrik is a German company that every day packs the OpenStreetMap data into ready-made files by region; such a file is called an extract. The CNIG Download Centre is the Centro de Descargas, the CNIG website from which the IGN files are downloaded.

Now the register itself:

```markdown
# Data register

Version 0.1, <date>. Every source the tool reads: what it is, where it is offered, its licence, the exact attribution and the conditions of use. The last table is filled in when each source is downloaded.

## Sources

| # | Source | What we take | Where it is offered | Licence |
|---|---|---|---|---|
| D1 | IDEAS, Principado de Asturias: Unidades Administrativas | municipality boundary; parishes as sub-areas | IDEAS map services | CC BY 4.0 |
| D2 | OpenStreetMap | overhead power lines (`power=line`, `power=minor_line`); roads (`highway=*`) | regional extract, Geofabrik | ODbL 1.0 |
| D3 | BTN, IGN | power lines, entity 0710L | CNIG Download Centre | CC BY 4.0 |
| D4 | Dirección General del Catastro, INSPIRE Buildings | buildings: current use, number of dwellings | INSPIRE download service, by territorial office of the cadastre | Cadastre INSPIRE licence 1.0, July 2016 |
| D5 | PNOA orthophoto, IGN | background for the distance check | IGN map service (WMS) | CC BY 4.0 |
| D6 | Fire stations | stations and their operating hours | our own table | ours |

## Attribution

Copied exactly; `<date>` and `<year>` are filled in from the downloaded data.

- D1: `Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, <year>)`, linked to [asturias.es](https://www.asturias.es/); the service states no date of last update, so `<year>` is the year in which the data were taken; for the municipal boundaries we add `límites municipales: Instituto Geográfico Nacional (IGN)`, the holder named in the description of that layer
- D2: `© OpenStreetMap contributors`, linked to [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright)
- D3: the data as it is: `BTN <date> CC-BY 4.0 ign.es`; our results: `Obra derivada de BTN <date> CC-BY 4.0 ign.es`
- D4: not required by the licence; we write `Derived from Dirección General del Catastro, INSPIRE Buildings, <date>`
- D5: the formula from the service description: `CC BY 4.0 scne.es`

## Conditions

- **D1, D3, D5.** Any use, commercial included. The attribution is visible next to the data: under a map, an image or a table.
- **D2.** Attribution on every map and table. A database built from these data and given to others is licensed under the ODbL. Maps and tables can carry any licence; on request, the data behind them are offered.
- **D4.** Public and commercial use only of information we have transformed. The original files are never redistributed: not in this repository, not on the web, not by any other means. Results are never called "cartografía catastral", "información catastral" or anything that could be confused with them.
- **Data received on request.** None yet. Their conditions are copied here word for word; the files never enter this folder.

## Downloads

| # | File or service | Date of the data | Downloaded | Notes |
|---|---|---|---|---|
| D1 | not yet | | | |
| D2 | not yet | | | |
| D3 | not yet | | | |
| D4 | not yet | | | |
| D5 | not yet | | | |
| D6 | not yet | | | |
```

In place of `<date>` in the version line we write today's date, for example `2026-12-06`. The other `<date>` and `<year>` we leave as they are. The date of the data will replace `<date>` when we learn it, and the year in which we take the data will replace the `<year>` of source D1: that service gives no date of update.

## Checking the result

First by eye. We open the preview beside the text and check three things. Both tables are shown as tables. The link to `openstreetmap.org/copyright` is blue and can be followed. Every source has a number.

Then the main check, of the meaning. We take the specification, section 3 "Inputs", and for each input find its source in the register:

| Input from the specification | Source in the register |
|---|---|
| Municipality boundary | D1 |
| Power lines | D2 and D3 |
| Residential buildings | D4 |
| Roads | D2 |
| Fire stations | D6 |
| Sub-areas | D1 |
| Road speeds, distance bands, urgency matrix | our settings files, not data |

Then we take `CHECKS.md`. The distance check needs the PNOA orthophoto, which is D5. The travel time check also has an independent routing service. It is not a data source but a service, and we will record its conditions when we get to travel time. For now we simply note this rather than hide it.

The last check goes the other way. The register must not contain a source that neither the specification nor the rules of checking use. An extra source means extra conditions that have to be kept.

The tree of the tool folder is now:

```
linereach/
├── CHECKS.md
└── docs/
    ├── ASSUMPTIONS.md
    ├── DATA.md
    ├── ROADMAP.md
    └── SPEC.md
```

Our data register is also in the LineReach repository, and our own file can be compared with it [10].

## Did you know

IGN data have not always been open. The present arrangement was set by Orden FOM/2807/2015 of 18 December 2015. It repealed and replaced the earlier FOM/956/2008 and made the digital products of the IGN free and at no cost on one strict condition: that their origin and owner be stated [4][5]. So the IGN attribution is not a courtesy but the whole price of these data. And we pay it by writing the formula exactly.

## Programmer's secrets

**An attribution is copied, not retold.** We take the formula from the licence page or from the service description and copy it into the register, and then from the register into the report. "IGN data" instead of `BTN <date> CC-BY 4.0 ign.es` is no longer the attribution that was asked for.

**The register before the data.** We record a source before we have downloaded the first file. If the conditions turn out to be unacceptable, we learn this before a calculation has been built on them.

**The tool folder holds descriptions of data, not the data.** The data sit in the workspace. The tool folder holds only information on where to get them. This protects against a licence error, as with the cadastre files, and keeps the repository light.

**An empty cell is better than an invented one.** "not yet" in the downloads table is more honest than an "approximate" date. An empty cell is visible; a wrong date is not.

## New terms

| Term | What it is in plain words |
|---|---|
| licence | the data owner's conditions: what may be done and what we are obliged to do in return |
| attribution | the exact phrase with which the owner asks to be named next to the data |
| CC BY 4.0 | a Creative Commons licence: any use on condition of attribution |
| ODbL | the OpenStreetMap database licence: attribution, and a derived database is handed out only under the ODbL |
| share-alike | whatever is made from the data and given to others stays under the same licence |
| Derivative Database | a database built from, changed from or added to OSM data |
| Produced Work | a map, figure or table made from the data |
| obra derivada | in the IGN attribution formula: a work made from IGN data |
| data register | a document recording for each source its origin, licence, attribution, conditions and dates |
| link | `[text](address)` in Markdown: the preview shows the text, which leads to the address |

## If something goes wrong

**An attribution in our own words.** "Source: IGN" instead of the formula. We replace it with the formula from the register, with the date of the data.

**Cadastre files in the tool folder.** An archive of buildings copied "so that others can repeat it" breaks the licence. We move it to the workspace and give others the line from the register.

**The date of download instead of the date of the data.** The IGN attribution needs the date of the data. We take it from the file itself or from the download page, not from the calendar.

**A link that did not become a link.** There is a space between `]` and `(`, or brackets of another kind. We write them right next to each other: `[text](address)`.

**The OpenStreetMap attribution forgotten on a screenshot.** If an OSM background or layer is visible in a figure, the attribution is needed there too. That is also a produced work.

## Your data

Go through the register with your own territory in mind. In another region, the boundary and the parts of the municipality will come from that region's spatial data infrastructure. Each such service has its own page of conditions and its own attribution formula. Find it and copy it into D1. If the municipality is in País Vasco or Navarra, the buildings will come not from the general cadastre but from the cadastral service of that territory. Then write D4 again, under its licence. And one honest remark: we are engineers, not lawyers. For the book and an open report the register is enough. If the tool is going to work for a company, the conditions are worth showing to a lawyer once.

## Three questions to think about

1. How are "open data" different from "do what you like"?

:::{dropdown} Answer
Open data can be taken free and without permission, but they have an owner and conditions. Usually this is an exact attribution, sometimes also "share on the same terms" or a ban on handing out the original files. The conditions are accepted at the moment of downloading or using the service, even if nothing has been signed.
:::

2. Why can the cadastre files not be put in the repository, and how will another person then repeat the calculation?

:::{dropdown} Answer
The cadastre licence forbids handing out the original information in any way without transformation. Another person will repeat the calculation from the register: it records where the cadastre hands out buildings, of which date the data were and when we downloaded them. They will download the same buildings from the owner themselves.
:::

3. Why does the register have two dates, the date of the data and the date of download?

:::{dropdown} Answer
The date of the data says what state of the world the file shows. It is part of the IGN attribution. The date of download says when the file reached us, and it shows whether a new version has come out since. Without both dates, two calculations with different answers cannot be explained.
:::

## Three exercises

1. We are preparing a figure for a 112 report. It shows OpenStreetMap and BTN lines over the PNOA orthophoto from the IGN service, and the parishes of Lena are coloured by the number of dwellings in the first band. Which attributions should appear under the figure? Write them from the register.

:::{dropdown} Answer
All the sources that are visible in the figure or went into the calculation:

```
© OpenStreetMap contributors (openstreetmap.org/copyright)
Obra derivada de BTN <date> CC-BY 4.0 ign.es
CC BY 4.0 scne.es
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, <year>)
Derived from Dirección General del Catastro, INSPIRE Buildings, <date>
```

The cadastre is not visible in the figure, but the number of dwellings was taken from it, so we name the source. At the same time we never call the figure "información catastral".
:::

2. Suppose we downloaded the BTN file on 10 January 2027, and the download page says it is the release of 26 June 2026. Fill in the D3 row of the "Downloads" table for this case and write the attribution that would go under a map with our results. Do not change your own `DATA.md` yet: we will fill in the real row on the day of download.

:::{dropdown} Answer
The date of the data is 26 June 2026; the date of download is 10 January 2027:

```markdown
| D3 | BTN file from the CNIG Download Centre | release of 26 June 2026 | 2027-01-10 | |
```

The IGN attribution takes the date of the data, not the date of download. In the licence's example the date is written as a year, so we too write the year of the data. The results are derived work, so "Obra derivada de" goes in front:

```
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
```

The file was downloaded in 2027, but the attribution says 2026: the attribution speaks about the data, not about the day we took them.
:::

3. This piece of the register has two markup errors. Find and fix them.

```markdown
##Conditions

-D4: original files are never redistributed.
```

:::{dropdown} Answer
A space is needed after the hashes and after the hyphen; otherwise the first line will not become a heading and the second will not become a list item:

```markdown
## Conditions

- D4: original files are never redistributed.
```
:::

## Notes and sources

1. OpenStreetMap, "Copyright and License": the data are under the Open Database License (ODbL). <https://www.openstreetmap.org/copyright> (accessed 06.12.2026).
2. OpenStreetMap Foundation, "Licence/Attribution Guidelines": the form and place of attribution. <https://osmfoundation.org/wiki/Licence/Attribution_Guidelines> (accessed 06.12.2026).
3. OpenStreetMap Foundation, "Licence and Legal FAQ": Derivative Database, Produced Work, public use. <https://osmfoundation.org/wiki/Licence/Licence_and_Legal_FAQ> (accessed 06.12.2026).
4. Instituto Geográfico Nacional, "Licencia de los productos y servicios de datos geográficos producidos por el IGN…": CC BY 4.0, the attribution formula, "Obra derivada de", the attribution of a service from `<AccessConstraints>`. <https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf> (accessed 06.12.2026).
5. Orden FOM/2807/2015, de 18 de diciembre, por la que se aprueba la política de difusión pública de la información geográfica generada por la Dirección General del Instituto Geográfico Nacional. BOE núm. 309, 26.12.2015. <https://www.boe.es/boe/dias/2015/12/26/pdfs/BOE-A-2015-14129.pdf>
6. IDEAS, Principado de Asturias, "Licencias y términos de uso": CC BY 4.0, the words "Origen de los datos: Administración del Principado de Asturias" and the date of the last update. <https://ideas.asturias.es/licencias-terminos-uso> (accessed 14.12.2026).
7. Dirección General del Catastro, "Licencia de acceso y uso de los servicios y conjuntos de datos INSPIRE de la Dirección General del Catastro", versión 1.0, julio 2016. <https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf> (accessed 06.12.2026).
8. IGN, WMS map service of PNOA orthophotos (`pnoa-ma`), service description (GetCapabilities): `<AccessConstraints>CC BY 4.0 scne.es</AccessConstraints>`. <https://www.ign.es/wms-inspire/pnoa-ma?request=GetCapabilities&service=WMS> (accessed 06.12.2026).
9. GitHub Flavored Markdown Spec, section "Links". <https://github.github.com/gfm/#links>
10. LineReach, data register (`docs/DATA.md`), for comparison. <https://github.com/ElviraGD-lab/linereach>
11. IDEAS, service "Unidades Administrativas", description of the layer "Concejos": holder, Instituto Geográfico Nacional (IGN). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/2> (accessed 14.12.2026).
