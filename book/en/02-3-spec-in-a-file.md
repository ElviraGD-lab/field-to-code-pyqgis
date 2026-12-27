---
title: "The specification in a file"
---

## Where we left off

We have the workspace `linereach_lena`. In it are the QGIS project `linereach_lena.qgz` in the coordinate reference system ETRS89 / UTM zone 30N and three folders: `data` for what we download, `output` for what we calculate and `scripts` for the code. The first file, the project script `02_02_project.py`, is already in `scripts`. The workspace is our place for Lena: here we will calculate, try things out and make mistakes.

We also have decisions about the tool itself: what it calculates, for whom, what it receives as input and what it does not do, how we measure the distance, why buildings are sorted into distance bands and how we will check ourselves. But all these decisions so far exist only in our heads and in the text of the book. They are in no folder.

## What we want to know

Today we move the decisions into files. We start with the main document, the specification: it alone records what the tool does. Next to it we put a short version plan, the order in which the tool will grow. There is no code in this lesson. Instead, a second working tool after QGIS appears, a code editor, and we learn to write text in Markdown format, in which all the documents of the tool will be written.

But first we have to decide where to put these documents. By the end of the lesson a second folder, `linereach`, will appear next to the folder `linereach_lena`, and in it a folder `docs` with two files, `SPEC.md` and `ROADMAP.md`.

## Two folders: the tool and the workspace

Until now we had one folder, `linereach_lena`, and it seems natural to put the documents there too. But the tool is not the same thing as the calculation for Lena. The specification we are about to write will say: the tool contains nothing that is true only for one municipality. So it should also live separately from Lena. That is why we will have two folders. They relate to each other like a fair copy and a rough draft, but in the book we call them more precisely: the **tool folder** and the **workspace**. We will call them so until the end of the book. In English the first is called the project repository once it goes into git, and the second the workspace.

`linereach_lena` is the workspace. It is the learning and working folder for Lena: the QGIS project, the downloaded data, the results, the lesson files, the trials and errors. Here we can try anything. If we want to calculate another municipality, it gets a folder of its own like this, for example `linereach_cabrales`.

`linereach` is the tool folder. It is the tool itself, the future plugin, and everything that belongs to it: the specification, the assumptions, the rules of checking, the data register, the settings files, and later also the code that has already been checked. Only what has been decided and checked goes in here. There is one such folder for all municipalities: for Lena, for any other, and for the whole of Asturias.

| Folder | What it is | What is in it |
|---|---|---|
| `linereach` | the tool folder: the future plugin | documents, settings, checked code |
| `linereach_lena` | the workspace: calculations for Lena, trials and errors | QGIS project, data, results, trials |

Later, when we get to git, the folder `linereach` will become a repository, and it is the only repository needed to release our own plugin. The workspace does not go into the repository: it holds data that do not need to be, or must not be, published, and intermediate results.

## What to write with: a code editor

The documents of the tool are simple text files, with no fonts, colours or pictures. Writing them in Word is awkward: Word saves not the text but its own format, inside which the text is hidden. The built-in simple editors let us down too. TextEdit on macOS by default writes not plain text but formatted text, and replaces straight quotation marks with typographic ones by itself. For a document this is a trifle, but for code and settings files it is an error: the program expects a straight quotation mark and does not recognise the other kind.

So we install a code editor. This is a program that writes exactly the characters we typed, shows the structure of the folder and can highlight code and Markdown. We take Visual Studio Code, VS Code for short. It is free and runs on macOS, Windows and Linux. According to the Stack Overflow 2026 developer survey, VS Code remains the most used editor: 70.9% of those who answered the question about the development environment named it [1]. So we will meet it in any company, and help for it is the easiest to find.

We install it from the page <https://code.visualstudio.com/download>.

**macOS:** we download the `.dmg` image, open it and drag `Visual Studio Code.app` into the **Applications** folder, then open VS Code with a double click. There are builds for Macs with an Intel processor and with Apple silicon, and the universal build includes both [2]. Ours is version 1.139.

**Windows:** for most people the User setup installer, `VSCodeUserSetup-{version}.exe`, is the right one: it does not need administrator rights [3]. (from the documentation, not tested on our computer)

**Linux:** on Debian and Ubuntu we download the `.deb` package and install it through the software centre or with the command `sudo apt install ./<file>.deb`. There is another way too: the command `sudo snap install --classic code` [4]. (from the documentation, not tested on our computer)

Now we create the tool folder. It goes next to `linereach_lena`, in the same home folder, and is created the usual way, with the mouse.

**macOS:** `/Users/<name>/linereach`

**Windows:** `C:\Users\<name>\linereach` (from the documentation, not tested on our computer)

**Linux:** `/home/<name>/linereach` (from the documentation, not tested on our computer)

We open VS Code and in it the tool folder: **File → Open Folder…** and choose `linereach`. VS Code opens a new folder cautiously, in **Restricted Mode**: a bar with that name appears at the top of the window, because the editor does not yet know whether the files in the folder can be trusted. This does not stop us writing text, but some features, the terminal for example, are switched off in this mode. The folder is ours, so we press **Manage** in the bar and, on the tab that opens, **Trust** [5]. If instead of the bar VS Code asks straight away whether we trust the authors of the files in this folder, we answer that we do. (from the documentation, not tested on our computer)

On the left the **Explorer** panel appears with the tree of this folder, empty for now. VS Code now works inside `linereach`, and everything we create will go there.

We create a folder for the documents. In the **Explorer** panel we move the mouse over the name of the folder: small buttons appear next to it. We press **New Folder…** and name the folder `docs`. Then we select `docs`, press **New File…** and name the file `SPEC.md`. It opens on the right, empty.

## Markdown: text that reads well even without formatting

The extension `.md` means that the file is written in Markdown. It is ordinary text with just a few conventions for marking headings, lists and tables. The main idea of Markdown is that the file is easy to read without any formatting at all, by eye, in any editor. And GitHub and VS Code can also show it as a nicely formatted page.

We will need only a few conventions:

```markdown
# Title of the document

## A section

A paragraph is plain text. An empty line starts a new paragraph.

- an item of a list
- another item

**bold text**, and `code or a file name`

| Column | Another column |
|---|---|
| a cell | another cell |
```

- A hash sign `#` at the start of a line makes a heading: one hash is the title of the document, two a section.
- An empty line separates one paragraph from another.
- A line that starts with a hyphen and a space is a list item.
- Two asterisks on both sides make text bold.
- Backticks mark code and the names of files and fields. On the keyboard this is the `` ` `` key, usually to the left of the 1 or next to Enter. A Spanish keyboard has no separate key for it: it is the grave accent key to the right of P. That is a dead key, which waits for the next letter in order to put the accent on it, so after it we press the space bar and the sign itself appears.
- A table is drawn with vertical bars `|`. The first line is the column headings, the second a separator of hyphens, and then come the rows of the table. Every row has as many cells as there are columns.

VS Code itself shows what the formatted page will look like. The preview is opened with **Cmd+Shift+V** on macOS and **Ctrl+Shift+V** on Windows and Linux. And the preview beside the text is opened with **Cmd+K**, then **V** on macOS and **Ctrl+K**, then **V** on Windows and Linux [6]. The second way is the most convenient: we write on the left and see the result on the right straight away.

## Writing the specification

We write the specification in English, like the code. The tool is open to engineers of any country, and the document that explains what the tool does has to be readable by each of them.

We go section by section. Each section is one decision, or a group of decisions, that we have already made.

**Title and version line.** The first line is the name of the document. Below it, after an empty line, come the version and the date, and with every change to the specification they change. The rule is there too: if the book, the code and the specification disagree, the specification is corrected first. In place of `<date>` we write today's date, for example `2026-12-06`.

**1. The question.** The question of the tool in one sentence. And straight away an important clarification: the tool shows the consequences of a fault, not its probability.

**2. Users and what each one needs.** Three users, and for each one the decision they make and the level of result they need for it: line sections, buildings or sub-areas.

**3. Inputs.** Everything that depends on the place comes from outside. A table: what the tool receives, in what form and where it usually comes from in Spain. The fire stations row records a decision we have already made: only stations of the service responsible for the municipality are used, even if a station of a neighbouring region is nearer by road. Here too are the three settings files. None of them exists yet: two we will write soon, and the urgency matrix when we have travel times. Under the table is the margin around the municipality: a kilometre for lines, 20 kilometres for roads and fire stations.

**4. Calculation.** The six steps of the calculation, in order: the distance from the wall to the nearest line in metres, the band by the rule "the lower boundary belongs", the dwellings, the travel time by day and by night as a lower bound, the urgency class, the line sections.

**5. Outputs.** Six outputs: what, in what format and for whom.

**6. What the tool does not do.** Five refusals, each as a separate item.

**7. Privacy.** The layer with every building stays with whoever runs the tool. Only totals go out, and where there are fewer than five buildings there is no number.

**8. Platform.** Which versions of QGIS the tool runs on and the two parts its code consists of: the core in plain Python, the rules that need no map, and the part that works with QGIS.

**9. Acceptance.** When we will consider the tool finished. This gives an honest finish line: all checks passed on Lena, and the tool has run on a second municipality, Cabrales, without any change to the code.

The whole file `docs/SPEC.md` in the folder `linereach`:

```markdown
# LineReach: specification

Version 0.1, <date>. This is the single statement of what the tool does. If the book, the code and this file disagree, this file is corrected first and the others follow.

## 1. The question

For one municipality: **which residential buildings stand close to overhead power lines, and how long does help take to reach them?**

The tool measures consequences, not probability. It says where a line failure would touch homes and how far those homes are from a fire station. It does not say how likely a failure is.

## 2. Users and what each one needs

| User | Decision | Level of the result |
|---|---|---|
| Distribution company | Which line sections to patrol and clear first | Line sections |
| Fire service and 112 | Which homes near lines are far from help | Buildings |
| Municipality | Where in the territory homes are both near lines and far from help | Sub-areas and a grid |

## 3. Inputs

Everything that depends on the place is an input. Nothing in the code is true only for one municipality.

| Input | Form | Default source in Spain |
|---|---|---|
| Municipality boundary | polygon layer | regional or national boundary service |
| Power lines | one or more line layers, with an optional voltage field | OpenStreetMap and BTN (IGN) |
| Residential buildings | polygon layer with a dwellings field | Cadastre INSPIRE Buildings |
| Roads | line layer with a road class field | OpenStreetMap regional extract |
| Fire stations | point layer or CSV with operating hours and the responsible service | the user's table; only stations of the service responsible for the municipality are used, even if a station of a neighbouring region is nearer by road |
| Sub-areas (optional) | any polygon layer: parishes, census sections, districts | the user's layer |
| Road speeds | `config/road_speeds.csv` | settings file, each value with its source |
| Distance bands | `config/distance_bands.csv` | settings file |
| Urgency matrix | `config/urgency_matrix.csv` | defined when travel times exist |

Buildings and lines are taken inside the municipality (lines also 1 km around it). Roads and fire stations are taken with a margin around it, 20 km by default, because the nearest station and the fastest road may lie outside.

## 4. Calculation

1. **Distance.** For each residential building, the distance from its wall to the nearest line, in metres, in a projected CRS: the one in which the region publishes its official data, a setting of the run (EPSG:25830 for Asturias). When two line sources are given, the distance to the nearest line in either source is used, and the source is recorded.
2. **Distance band.** The distance is placed in a band from `distance_bands.csv`. A band includes its lower boundary and excludes its upper one (`from_m <= distance < to_m`), so a building exactly on a boundary falls into the farther band and every building falls into exactly one band; the last band has no upper boundary. Bands, not a regulatory strip, are the basis of comparison.
3. **Dwellings.** The number of dwellings of each building, from the buildings layer.
4. **Travel time.** The time for a fire engine to drive from the nearest station to the building along free roads, by day (all stations) and by night (stations staffed 24 h). It is a lower bound: no call handling, no turnout, no snow, no fallen trees.
5. **Urgency class.** From the urgency matrix: distance band × travel-time band → class 1 (first) to 5.
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.

## 5. Outputs

| # | Output | Format | For whom |
|---|---|---|---|
| 1 | Residential buildings with distance, band, dwellings, travel time, class | GeoPackage | fire service, 112 |
| 2 | Line sections with dwellings nearby, longest travel time, class | GeoPackage | distribution company |
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoTIFF | municipality, public |
| 5 | Completeness map of the line data | GeoPackage | everyone |
| 6 | Run report: inputs, their dates and versions, tool version, parameters | text | anyone who repeats the run |

## 6. What the tool does not do

- It does not check compliance with ITC-LAT 07: that needs the real conductor geometry and sag.
- It does not say who loses power: that needs the network topology, which is not open.
- It does not assess electromagnetic fields.
- It does not claim that every mapped line is overhead.
- It does not estimate the probability of a line failure.

## 7. Privacy

The building layer stays with whoever runs the tool. Publications carry only totals by territory, and the number is not shown for cells or sub-areas with fewer than 5 buildings.

## 8. Platform

QGIS 3.44 and 4.x. Developed and verified on 4.4, the first long-term release of the 4 series, and checked on 3.44, the long-term release that most organisations run until the 4 series enters the long-term channel. A Processing algorithm packaged as a plugin, with no Python dependencies beyond QGIS. Code under GPL-2.0-or-later.

The code has two layers. The **core** holds the rules and calculations that need no map (the regulatory strip, distance bands, voltage parsing, settings, the urgency matrix); it is plain Python with no QGIS imports, so it is tested on its own. The **QGIS layer** reads layers, measures geometry, builds the road graph, writes the outputs and provides the algorithm and the plugin.

## 9. Acceptance

Version 1.0 is accepted when every check in `CHECKS.md` has been run on Lena and reported, and the tool has run on Cabrales without any change to the code.
```

We save: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux. Until the file is saved, its name on the tab has a white dot.

## The version plan

The tool will not appear all at once. It will grow in versions, and after each there should be something left that can be shown and checked. Without such a plan, the work easily turns into an endless "just a little more to finish".

We create a second file in `docs`, `ROADMAP.md`. It holds a table: the version number, what the tool can do by then, and which outputs of the specification are already ready. The output numbers are the same as in section 5 of the specification. There are no dates in the plan, and this is deliberate: a version comes out when its checks are passed, not when a day arrives. In the last row of the table, for version 1.0, stands a DOI – a permanent identifier by which the release of the plugin can be cited in an article. And under the table is what will be done together with version 1.0: a calculation for all 78 municipalities of Asturias, to test the hypothesis written in the plan of the LineReach study against the 112 calls about trees on lines. That is why the tool was conceived as a single one for all municipalities.

```markdown
# Roadmap

The tool grows in versions. Each version leaves a result that can be shown and checked. There are no promised dates: a version is released when its checks are done.

| Version | What the tool can do | Outputs of the specification |
|---|---|---|
| 0.1 | Distance from every residential building to the nearest line of two sources, distance bands, table by sub-area, completeness map of the line data | 1 (without travel time), 3, 5 |
| 0.2 | Core in plain Python with tests; the same calculation as one Processing algorithm, with settings in files and a run report; runs in QGIS 3.44 and 4.x | + 6 |
| 0.3 | Travel time from fire stations, urgency class, line sections | 1 and 2 complete |
| 0.4 | Grid of zones with no individual buildings | + 4 |
| 0.9 | Every check in `CHECKS.md` run and reported, the run on Cabrales without any change to the code among them; tests run automatically on every commit | |
| 1.0 | Plugin in the QGIS plugin repository, DOI | all six |

With 1.0: a run on all 78 municipalities of Asturias, for the test of the preregistered hypothesis against the 112 calls about trees on lines.
```

## Checking the result

We open the preview of the specification beside the text. The formatted page should show:
- the title of the document and nine numbered sections;
- three tables with even columns: users, inputs and outputs;
- the question in bold in the first section.

If a table is shown not as a table but as lines with bars, there is a markup error in it (how to find it is in "If something goes wrong").

We also look at both folders in the home folder. The tool folder so far holds only the folder `docs` with two files; the workspace has stayed as it was:

```
<home>/
├── linereach/
│   └── docs/
│       ├── ROADMAP.md
│       └── SPEC.md
└── linereach_lena/
    ├── linereach_lena.qgz
    ├── data/
    ├── output/
    └── scripts/
```

And one last check, this time of the meaning. We take each of the six outputs in the specification and look at the column "For whom": each must name whoever needs it. For the first three these are the users of section 2; the grid, the completeness map and the report have a wider addressee – everyone who looks at the result, and whoever repeats the run. Then we take each input in section 3 and find where it is used. The lines and the buildings are used in step 1 of section 4, the roads and the fire stations in step 4, the bands file in step 2, the urgency matrix in step 5. The road speeds are needed by step 4: without them the time cannot be calculated, although the file is not named there. The municipality boundary is used in the paragraph under the table of inputs, which says what is taken inside it and what with a margin, and the sub-areas in output 3 of section 5. If something has no partner, it is either superfluous or forgotten, and we correct the specification now, while that is cheap.

Our specification and version plan are also in the LineReach repository, and our own files can be compared with them [7]. There they are newer than in this lesson: new decisions are added to the specification as the book goes on, and the repository already holds its latest version, while the version plan also records which versions are done. So it is best to compare section by section, without expecting a word-for-word match.

## Did you know

Markdown was invented by John Gruber, the author of the Daring Fireball website. He set one goal: the markup should be as readable as possible, so that a document could be published as plain text without looking marked up with tags [8]. The first Markdown had no tables at all. GitHub added them in its own variant of the language, GitHub Flavored Markdown: in its specification tables stand in the section "Tables (extension)", and a table consists of a header row, a separator row and the data rows [9]. It is this variant that GitHub and VS Code understand, and that is why our tables look the same in both.

## Programmer's secrets

**Preview alongside.** We write on the left and look on the right: **Cmd+K**, then **V** on macOS; **Ctrl+K**, then **V** on Windows and Linux. This way an error in a table shows up at once, not after publication.

**No vague words.** A specification has no room for words like "where possible", "approximately" and "preferably". If a decision has not been made yet, we write exactly that: "defined when travel times exist". This is more honest than a vague phrase that everyone will read in their own way.

**Document file names in capitals.** `SPEC.md`, `ROADMAP.md`, `CHECKS.md`, `README.md` – this is the usual way to name the main documents of a project, and they stand out at once among the code in the list of files.

**The version changes with the text.** When we correct the specification, we change the date and, if a decision has changed, the version number. A small change of wording need not be marked, but a change of decision always is.

**The tool folder is cleaner than the workspace.** We put nothing "just to try" into `linereach`. Trying things happens in `linereach_lena`, and into the tool folder we move what has worked and been checked.

## New terms

| Term | What it is in plain words |
|---|---|
| code editor | a program for plain text files: writes exactly the characters typed, shows the open folder |
| Visual Studio Code, VS Code | a free code editor from Microsoft for macOS, Windows and Linux |
| Explorer | the panel on the left in VS Code with the tree of the open folder |
| plain text | text without formatting: characters only |
| Markdown | a simple text format with conventions for headings, lists and tables; an `.md` file |
| preview | how a Markdown file looks as a formatted page |
| GitHub Flavored Markdown | the variant of Markdown that GitHub and VS Code understand; it has tables |
| roadmap | the order in which the tool grows and what is ready for each version |
| acceptance | the conditions under which the tool is considered finished |
| DOI | a permanent identifier of a publication, by which it is cited |

## If something goes wrong

**A table shows as lines with bars, not as a table.** Most often the second row, the separator `|---|---|`, is missing, or there is no empty line before the table. In Markdown a table starts only after an empty line.

**The table columns are out of line.** One of the rows has more or fewer cells than the header. We count the vertical bars in each row: there should be the same number.

**A heading did not become a heading.** There is no space after the hash: `##Inputs` instead of `## Inputs`. A space is needed.

**The file got the name `SPEC.md.txt`.** This happens if the file was created not in VS Code but in a simple Windows editor, which added `.txt` by itself. And Windows File Explorer hides extensions by default, so the error cannot be seen. We create files in VS Code, through **New File…**, and check the name in **Explorer**. (from the documentation, not tested on our computer)

**The documents ended up in the workspace.** If the folder open in VS Code is `linereach_lena` and not `linereach`, the folder `docs` will appear in the workspace. We look at the heading of the **Explorer** panel: it shows the name of the open folder. If the wrong one is open, we open `linereach` through **File → Open Folder…** and move `docs` there with the mouse, in Finder, File Explorer or a file manager.

**A file ended up in the wrong folder inside the tool folder.** If the folder `docs` is not selected before **New File…**, the file appears at the top level of `linereach`. It can be dragged into `docs` with the mouse right in the **Explorer** panel.

**The quotation marks became "smart".** If the text was copied from Word or from TextEdit with formatting, straight quotation marks may turn into typographic ones. In a document this is not obvious at once, but in code and settings files it is an error. That is why we write in a code editor.

## Your data

The specification is written the same way for any municipality, but reread the lines that depend on the place with your own in mind. In section 3, the inputs, check the sources. If the municipality is in País Vasco or Navarra, the buildings will come not from the Catastro but from the cadastral service of that territory, and this is worth writing down. If the region has no parishes, the sub-areas row will have districts or census sections. And in section 9, acceptance, write your own second municipality for the portability check instead of Cabrales. Name the workspace for your municipality after it: `linereach_<municipality>`.

## Three questions to think about

1. Why do we write the documents of the tool in a code editor and not in Word or TextEdit?

:::{dropdown} Answer
A code editor saves plain text, exactly the characters we typed. Word saves its own format, and TextEdit by default writes formatted text and replaces straight quotation marks with typographic ones by itself. In code and settings files such a replacement turns into an error, while plain text can be read by any program.
:::

2. Why does the specification have an "Acceptance" section if the checks are already written down separately?

:::{dropdown} Answer
The checks say how we check the result. Acceptance says when the work is finished: all checks passed on Lena and the tool run on a second municipality, Cabrales, without any change to the code. Without acceptance there is no honest finish line, and the finishing touches can go on for ever.
:::

3. Why are the documents of the tool in `linereach` and not in `linereach_lena`?

:::{dropdown} Answer
Because there is one tool for all municipalities, while `linereach_lena` is the workspace for one of them: the QGIS project, the data and results for Lena, the trials and errors. If the documents were put there, for Cabrales they would have to be copied into a new folder, and the copies would drift apart. The tool folder `linereach` holds only what belongs to the tool itself and has already been decided.
:::

## Three exercises

1. Make a Markdown table with three columns – band, from, to – for our five distance bands, and look at it in the preview.

:::{dropdown} Answer
```markdown
| Band | From, m | To, m |
|---|---|---|
| 1 | 0 | 10 |
| 2 | 10 | 25 |
| 3 | 25 | 50 |
| 4 | 50 | 100 |
| 5 | 100 | |
```

The fifth band has no upper boundary, so the last cell is empty, but the vertical bar at the end of the row is there: a row has as many cells as there are columns.
:::

2. Open the project `linereach_lena.qgz` and ask in the Python Console which coordinate reference system the project is in. What should come out, and why this system?

:::{dropdown} Answer
```python
QgsProject.instance().crs().authid()
```

```
'EPSG:25830'
```

This is ETRS89 / UTM zone 30N. Lena lies entirely within this projection, and a distance on the map in it is metres on the ground. In a system in degrees, the "distance" would come out in fractions of a degree, and a degree of longitude there is not the same number of metres as a degree of latitude.
:::

3. Which of the simplifications we agreed on understate the number of buildings by the lines or their closeness, and which overstate it?

:::{dropdown} Answer
Two understate. We measure the distance to the stroke on the map, not to the outermost conductor, so in reality the buildings are closer. And a line missed by both maps gives no buildings at all. Two overstate as well: an underground cable drawn as an overhead line, and a line that remains on one of the maps although it no longer exists on the ground. Both add buildings that the line does not threaten. And the positional error of a line moves a building closer or further. So "at least this many" is an honest reading for most of our numbers, but not for all.
:::

## Notes and sources

1. Visual Studio Magazine, "Stack Overflow 2026 Survey: VS Code Leads, Visual Studio Takes Third", 06.10.2026. <https://visualstudiomagazine.com/articles/2026/10/06/stack-overflow-2026-survey-vs-code-leads-visual-studio-takes-third.aspx> (accessed 27.12.2026).
2. Visual Studio Code, "Visual Studio Code on macOS". <https://code.visualstudio.com/docs/setup/mac> (accessed 27.12.2026).
3. Visual Studio Code, "Visual Studio Code on Windows". <https://code.visualstudio.com/docs/setup/windows> (accessed 27.12.2026).
4. Visual Studio Code, "Visual Studio Code on Linux". <https://code.visualstudio.com/docs/setup/linux> (accessed 27.12.2026).
5. Visual Studio Code, "Workspace Trust": a new folder opens in Restricted Mode; the bar with the Manage link and the Trust button. <https://code.visualstudio.com/docs/editing/workspaces/workspace-trust> (accessed 27.12.2026).
6. Visual Studio Code, "Markdown and Visual Studio Code". <https://code.visualstudio.com/docs/languages/markdown> (accessed 27.12.2026).
7. LineReach, specification (`docs/SPEC.md`) and version plan (`docs/ROADMAP.md`), for comparison. <https://github.com/ElviraGD-lab/linereach/tree/main/docs>
8. J. Gruber, "Markdown", Daring Fireball. <https://daringfireball.net/projects/markdown/> (accessed 27.12.2026).
9. GitHub, "GitHub Flavored Markdown Spec", 4.10 Tables (extension). <https://github.github.com/gfm/> (accessed 27.12.2026).
