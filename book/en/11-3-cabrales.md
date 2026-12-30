---
title: "Cabrales: the same tool in a new place"
---

## Where we left off

The LineReach tool is at version 0.4.1, and it carries the Git tag `v0.4.1`. The four checks of the calculation on Lena are done. Of the six checks written in `CHECKS.md`, one is left: **Portability**. The same tool must run on a second municipality, Cabrales, with no change to the code [1].

Until this minute we had not downloaded or opened either the buildings or the lines of Cabrales. That was the intention: Lena is the place where we learnt and tuned the tool, and Cabrales is the place where it must work first time [2]. So today there is one run, and whatever it shows, that is the result.

In the second half of the lesson the plugin stops being the goal and becomes an instrument. With it we take the first two steps of the LineReach study: we measure how far the three open line maps agree with each other, and how far the number of dwellings near lines depends on the choice of map. We have already compared the maps of Lena, so before calculating we say why the study is needed and how today's calculation differs from the earlier ones.

Files of the lesson. The new names:

| File or folder | What we call it | What it is |
|---|---|---|
| `linereach_cabrales/` | **Cabrales folder** | the new workspace of the second municipality, built like `linereach_lena` |
| `linereach_cabrales/linereach_cabrales.qgz` | **Cabrales project** | a new QGIS project |
| `scripts/11_03_line_maps.py` | **map agreement script** | new script: what share of the lines of one map is on another |
| `scripts/11_03_dwellings_by_map.py` | **dwellings by map script** | new script: the dwellings nearer than 25 m to a line, for four sets of maps |
| `scripts/11_03_time_by_band.py` | **time by band script** | new script: the travel time by distance band |

The three new scripts lie in the folder `scripts` of both projects and are run in each.

The files we edit today:

| File | What changes in it | Where in the lesson |
|---|---|---|
| three data preparation scripts in the Cabrales folder | the code and the name of the municipality | building block 2 |
| the data register `linereach/docs/DATA.md` | three records of downloads | building block 7 |
| the changelog `linereach/CHANGELOG.md` | two entries | building block 7 |

We do not open the code of the tool or the settings files at all today.

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. In the version plan, version 0.9 is all the checks of `CHECKS.md`, and the run on Cabrales is among them [1]. In the LineReach study, Lena is the exploratory municipality and Cabrales the confirmatory one [2]. We tuned the tool on Lena, so its answers to the questions RQ1 and RQ2 are preliminary, and the answers for Cabrales are the main ones.

## Why this study

Up to this point we have been building the tool. From the fourth building block another kind of work begins, the LineReach study, and in it the tool is only an instrument: it is used to measure. So first we say what we want to measure and who needs it.

**The task.** To prepare for a storm, we need to know where houses stand near overhead lines. The exact layout of the lines is known to the companies that own them, and as far as we know, in most countries, Spain included, these data are closed [2]. What remains are the open maps. OpenStreetMap exists for any place in the world, and often there is nothing else. In Spain the national base BTN is added to it, and in Asturias also the regional map IDEAS, surveyed in 2003.

**What is missing.** In the works we found, open line maps were checked almost always for the large transmission lines [2]. Other lines pass by rural houses, the distribution lines, and whether they are drawn correctly has hardly been measured by anyone. So the number "so many dwellings near lines", counted from an open map, has an unknown error. Anyone can calculate such a number. Whether it can be trusted, nobody can yet say.

**What we measure.** This error. It has several sources, and the study takes them one at a time, in four steps [2]:

| Step | Question | What it is about |
|---|---|---|
| RQ1 | Are the same lines drawn on different maps? | about the completeness of the map: a line may be missing from it |
| RQ2 | How far does the number of dwellings nearer than 25 m to a line change with the choice of map? | about what the gaps in a map do to the answer people need |
| RQ3 | How far does this number change because a line is drawn a few metres away from its real place? | about position: the line is on the map, but shifted |
| H1 | Are there more calls to the 112 service about trees on wires, fallen wires and outages where the share of dwellings near lines is larger? | about whether the calculated number is connected with what actually happens |

Today, the first two steps. The third and fourth need other calculations and come after.

**What we have already seen, and how today's calculation differs.** That the maps disagree is not news to us. We saw it when we first compared the three maps of Lena, and again when we checked the distances on the orthophoto: for 47 buildings out of 100, the line seen on the image was missing from at least one map (the tool's changelog, the entry of 23 December 2026 [1]). But then we were learning, and today we are measuring, and there are three differences.

- *The place.* Lena is the municipality on which we learnt and tuned the tool. A result from such a place is an example. Today Cabrales stands next to it, a municipality whose data we did not open until the code was frozen by a Git tag.
- *The conditions.* We built the comparison method step by step on the maps of Lena, and then we calculated it over a zone of 1 km around the municipality. Today the method is ready, and we apply it as the plan records: the maps are clipped to the boundary of the municipality, there are six pairs and two tolerances [2].
- *The next step.* Then we stopped at the words "the maps disagree". Today we turn the disagreement into dwellings. The percentage of matched length is what a cartographer needs. Whoever plans help needs another number: how many dwellings near lines they will not see if they take one map.

**What we get at the end.** Not one more map, but a measure of trust in the ones that exist: how far a count of dwellings from an open map can be wrong, and where this error comes from. The method carries over to any place that has OpenStreetMap, a second line map and buildings. The answer has a limit too, and it must be named at once: two municipalities of one mountain region are a measurement for two places, not a law for all.

## Preparation

**QGIS 4.4** is open, and the LineReach plugin is installed. In the console:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.1'
```

**The folder `linereach_lena`** is in place, and its `data` holds `BTN_T_energia.gpkg`, `asturias-latest.osm.pbf` and `fire_stations.csv`.

**VS Code** is open with the tool folder `linereach`; `git status` answers `nothing to commit, working tree clean`.

## What we want to know

Three questions, in order. The first is about the tool; the second and third are the study questions RQ1 and RQ2.

1. Will the tool work in a new place if the code is not touched?
2. How far do the three line maps agree with each other?
3. How far does the number of dwellings near lines depend on which map is taken?

For the second and third questions the naive answers suggest themselves. The maps draw one and the same network, so they should almost coincide. And if they do not coincide completely, the number of dwellings will differ by the same percentage. We check both answers by counting.

So that it is clear where we are going, we give the outcome at once. The tool passes the new place with no changes. The maps confirm from 71.5 to 98.5% of each other's line length. And the number of dwellings near lines differs between maps not by percentages: 1.8 times in Cabrales and 2.6 times in Lena. What follows is how we get this, and why it comes out so.

The picture of the lesson:

```
   linereach_lena                          linereach_cabrales (new)
   data, scripts, project                  data, scripts, project
        |                                        |
        |   the same scripts,                    |  boundary, zones, three line maps,
        |   two constants changed  ----------->  |  buildings, parishes
        |                                        |
        |                                        v
        |                             plugin 0.4.1, one run, no change to the code
        |                                        |
        v                                        v
   three study scripts  <------ the same ------>  three study scripts
   (line maps, dwellings by map, time by band)
        |                                        |
        +-------------------+--------------------+
                            v
              two columns of numbers: Lena and Cabrales
```

The diagram reads from top to bottom, in two columns. On the left is what we already have. On the right is what we build today: a second workspace with the same layout. The data preparation scripts move into it as they are; only the code and the name of the municipality change. Then one run of the plugin. Then three new scripts, the same for both projects.

Seven building blocks. The first three are about the tool, the fourth to the sixth are the study, and the seventh is the records:

1. **The Cabrales folder and project.**
2. **The data of Cabrales with the same scripts.**
3. **One run of the plugin.**
4. **The agreement of the three maps.**
5. **Dwellings by map.**
6. **Time by distance band.**
7. **The documents.**

The check of the lesson: the run on Cabrales wrote all eight result files; the number of buildings nearer than 25 m from the dwellings script coincides with the number from the plugin's report; the length of the BTN lines inside the boundary, calculated in the console another way, coincides with the length from the map agreement script; the dwellings near the lines of one map, counted by hand in the console, coincide with the row of the dwellings by map script.

## Data for this lesson

The sources are the same as for Lena; there are no new ones. We download again only what concerns Cabrales itself.

| Data | Where from | For Cabrales |
|---|---|---|
| boundary and parishes | the IDEAS services, over the network | the scripts take them themselves |
| BTN lines | `BTN_T_energia.gpkg`, all of Spain | the same file |
| OpenStreetMap lines and roads | `asturias-latest.osm.pbf`, all of Asturias | the same file |
| IDEAS lines 1:5000 | the IDEAS service, over the network | the script takes them itself |
| fire stations | `fire_stations.csv`, all of Asturias | the same file |
| cadastre buildings | the download service of the cadastre | **a new file** `A.ES.SDGC.BU.33008.zip` |

The INE code of Cabrales is 33008, and its name in the IDEAS service is `CABRALES`.

We download the buildings through the browser, by the same route as for Lena. We open the list of files of the cadastre office [3]:

<https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml>

We find the entry `33008-CABRALES buildings`. The date in its `<updated>` tag is `2026-08-21`: the same release as for Lena. The address of the archive from this entry:

```
https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/33/33008-CABRALES/A.ES.SDGC.BU.33008.zip
```

We paste it into the address bar of the browser and save the file; where to put it, we say in the first building block. Our file is 1,043,131 bytes. We do not unpack the archive.

The conditions of the cadastre are the same: the results may be shown, but the files themselves may not be passed on.

## Building block 1. The Cabrales folder and project

Next to the folder `linereach_lena` we create the folder `linereach_cabrales`, and in it three folders: `data`, `output`, `scripts`.

Into `linereach_cabrales/data` we copy three shared files from `linereach_lena/data`: `BTN_T_energia.gpkg`, `asturias-latest.osm.pbf`, `fire_stations.csv`. The downloaded `A.ES.SDGC.BU.33008.zip` goes here too.

Into `linereach_cabrales/scripts` we copy eight files from `linereach_lena/scripts`:

```
04_01_municipalities.py
04_04_zones.py
05_01_lines_btn.py
05_02_lines_osm.py
05_03_lines_ideas.py
05_08_buildings.py
05_09_parishes.py
linereach_core.py
```

The first seven are the scripts with which we prepared the data of Lena. The eighth, `linereach_core.py`, is the short file through which the scripts find the core in the tool folder.

Now the project. In QGIS: **Project → New**. Then **Project → Properties…**, the tab **CRS**, `25830` in the search box, and we choose **ETRS89 / UTM zone 30N**. Then **Project → Save As…**, the folder `linereach_cabrales`, the file name `linereach_cabrales`. We check in the console that the right project is open:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
home.name
```

```
'linereach_cabrales'
```

**In short:** the second workspace is built like the first; it holds the shared data, the buildings of Cabrales, the scripts and an empty project in EPSG:25830.

## Building block 2. The data of Cabrales with the same scripts

When we wrote the data preparation scripts, we put everything that depends on the place at the start of the file, in the step `# Take the data`. Now this pays off. In the seven scripts three lines have to be changed.

**Edit: the zones script.** We open `linereach_cabrales/scripts/04_04_zones.py`.

Before:

```python
municipality_code = 33033        # Lena
```

After:

```python
municipality_code = 33008        # Cabrales
```

**Edit: the buildings script.** We open `linereach_cabrales/scripts/05_08_buildings.py`.

Before:

```python
municipality_code = "33033"              # Lena, the code in the name of the cadastre file
```

After:

```python
municipality_code = "33008"              # Cabrales, the code in the name of the cadastre file
```

In the comment at the start of this file we also change `municipality 33033 (Lena)` to `municipality 33008 (Cabrales)`.

**Edit: the parishes script.** We open `linereach_cabrales/scripts/05_09_parishes.py`.

Before:

```python
municipality_name = "LENA"               # as the field concejo writes it: capital letters
```

After:

```python
municipality_name = "CABRALES"           # as the field concejo writes it: capital letters
```

In the other four scripts there is nothing to change: they take the zone and the boundary from the project. In the comments of all seven files we change the project name `linereach_lena.qgz` to `linereach_cabrales.qgz`, so that the file tells the truth about itself.

We run the scripts one by one, in this order. We open each in the console editor and press **Run Script**.

**The municipalities**, `04_01_municipalities.py`:

```
municipalities: 78 features, EPSG:25830, provider WFS
fields: ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
added to the project: save the project to keep it
```

**The boundary and the zones**, `04_04_zones.py`:

```
municipalities: 78 features, EPSG:25830
boundary: CABRALES (33008), 238.8 km2, perimeter 72.4 km
zone_1km: margin 1.0 km, 311.3 km2, between 238.8 and 314.3 km2
zone_20km: margin 20.0 km, 2756.1 km2, between 238.8 and 2943.0 km2
saved: boundary.gpkg, layers ['boundary', 'zone_1km', 'zone_20km']
added to the project: zone_20km, 1 feature, EPSG:25830
added to the project: zone_1km, 1 feature, EPSG:25830
added to the project: boundary, 1 feature, EPSG:25830
```

Cabrales is smaller than Lena: 238.8 km² against 318.4.

**The BTN lines**, `05_01_lines_btn.py`:

```
btn_spain: 18505 features, EPSG:4258
lines_btn: 16 features, EPSG:25830, 107.8 km
  01 (< 100 kV): 27.8 km
  02 (100-150 kV): 40.4 km
  03 (220 kV): 26.1 km
  04 (400 kV): 13.4 km
saved: lines.gpkg, layer lines_btn
added to the project: lines_btn, 16 features, EPSG:25830
```

**The OpenStreetMap lines**, `05_02_lines_osm.py`:

```
osm_asturias: EPSG:4326, fields 10
power lines of Asturias: 3169 features
lines_osm: 48 features, EPSG:25830, 122.9 km
  0.4 kV: 0.2 km
  24.0 kV: 12.2 km
  30.0 kV: 10.9 km
  132.0 kV: 30.8 km
  220.0 kV: 26.1 km
  400.0 kV: 13.4 km
  no voltage tag: 29.2 km
saved: lines.gpkg, layer lines_osm
added to the project: lines_osm, 48 features, EPSG:25830
```

**The IDEAS lines**, `05_03_lines_ideas.py`:

```
ideas_asturias: 11138 features in the service, EPSG:25830
in the rectangle of zone_1km: 135 features, the limit of the service is 1000
lines_ideas: 90 features, EPSG:25830, 120.1 km
saved: lines.gpkg, layer lines_ideas
added to the project: lines_ideas, 90 features, EPSG:25830
```

**The buildings**, `05_08_buildings.py`:

```
A.ES.SDGC.BU.33008.building.gml: 3562 buildings, EPSG:25830
residential_buildings: 3025 buildings, 3260 dwellings, EPSG:25830
  residential buildings with 0 dwellings: 195
  dwellings in buildings of other use, not counted: 3 of 3263 (0.09%)
  residential buildings not inside the boundary: 0, with 0 dwellings
saved: buildings.gpkg, layer residential_buildings
added to the project: residential_buildings, 3025 features, EPSG:25830
```

**The parishes**, `05_09_parishes.py`:

```
parishes: 9, EPSG:25830
dwellings: all 3260, in parishes 3260, outside every parish 0 (0 buildings)
parishes with fewer than 5 residential buildings (numbers not published): 0
saved: parishes.gpkg, layer parishes
added to the project: parishes, 9 features, EPSG:25830
```

We save the project: **Project → Save**.

The seven scripts passed first time. We can already see that Cabrales is built differently. In Lena there are 8196 dwellings in 4183 residential buildings: there is a town with blocks of flats. In Cabrales there are 3260 dwellings in 3025 buildings: almost everywhere one house is one dwelling. The lines in the zone come to between 108 and 123 km on each of the three maps, about half as much as in Lena. There are 9 parishes, not 24.

**In short:** the data of Cabrales are ready with the same scripts; three lines changed, and all three in the step `# Take the data`.

## Building block 3. One run of the plugin

This is the portability check itself. We have not opened the code of the tool. The settings are the same. Only the inputs change.

In the console, with the Cabrales project open:

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
```

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
folder = home / "output" / "cabrales_0_4_1"
```

The run. The line has the same fourteen parameters as for Lena; only the text `NOTE` is different. The fire station service is the same, `SEPA`: it is responsible for Cabrales, as for Lena.

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Cabrales (INE 33008); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13", "FOLDER": str(folder)})
```

QGIS freezes for a while and gives back the console prompt with no error.

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

All eight files are in place. The run report in full:

```python
print((folder / "run_report.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.4.1, algorithm linereach:municipality
run: 2026-12-29T20:01:43+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Cabrales (INE 33008); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
boundary: boundary, 1 features, file boundary.gpkg, SHA-256 e74759351c433d54b68fd528ce343f1a36d12594088028a1ff4d5a3e18f73864
buildings: residential_buildings, 3025 features, file buildings.gpkg, SHA-256 406df7158d1b1de4cf66b89b03935e3e110e5a468118a1dee96f2bef5976fd52; dwellings field numberOfDwellings
lines: lines_btn, 16 features, file lines.gpkg, SHA-256 7e4588812053eef1d42a6cdbc12e7d0bb38896ff8014944f98ce7926e8d92132; conductors inside substations left out: 0
lines: lines_osm, 48 features, file lines.gpkg, SHA-256 7e4588812053eef1d42a6cdbc12e7d0bb38896ff8014944f98ce7926e8d92132; conductors inside substations left out: 0
roads: osm_lines, features not counted, file asturias-latest.osm.pbf, SHA-256 de3596125e030686ad867f56065e668d8f038eae267aef0a519ce89e519d93f5
fire stations: fire_stations, 21 features, file fire_stations.csv, SHA-256 e3d209c8fb64d1a3ae759d626005b5497e2a1852a0f359063023a105695ccd26; service SEPA
sub-areas: parishes, 9 features, file parishes.gpkg, SHA-256 fb6b73a42d29a1edb77d5d2ef25ab36dab703f736fd72616820ddfcc2165336a; name field topo_ofi
settings: margin 20000 m, line section 500 m, grid cell 1000 m in EPSG:3035, numbers below 5 buildings not shown
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
settings: config/road_speeds.csv, SHA-256 e30a61f18014cb29e6e6c0fe69715ed11f3357e9e8e73e086114fe35911d4a61
settings: config/urgency_matrix.csv, SHA-256 020aec63c2ebfeeda4a9dfdcbbf2efbcb56af45d8e3f384cd4af590fa3497e80
result: buildings: 3025; by band: {1: 59, 2: 153, 3: 426, 4: 953, 5: 1434}
result: travel time: stations by day ['Cangas de Onís', 'Llanes'], by night ['Cangas de Onís', 'Llanes']; 9746 road segments, 162854 nodes, 326245 edges; buildings with a travel time: 3025
result: urgency: class 1: 110 buildings, 137 dwellings, class 2: 242 buildings, 260 dwellings, class 3: 509 buildings, 537 dwellings, class 4: 643 buildings, 787 dwellings, class 5: 1521 buildings, 1539 dwellings
result: line sections: 494 of at most 500 m, 79 with buildings near them; buildings near a line: 1591
result: grid: 53 cells with residential buildings, 35 shown
result: table by sub-area: 50 rows, 19 hidden
result: completeness, lines_btn: on 2 of 2 layers 94.1 km, on 1 of 2 layers 1.5 km
result: completeness, lines_osm: on 2 of 2 layers 94.5 km, on 1 of 2 layers 14.3 km
files: ['buildings.gpkg', 'sections.gpkg', 'grid.gpkg', 'grid_urgency.tif', 'grid_dwellings.tif', 'table_by_subarea.csv', 'completeness.gpkg', 'run_report.txt']
```

We read the report.

**Version and settings.** `LineReach 0.4.1`, and the three checksums of the settings files are the same as in the report for Lena: `dea403db…`, `e30a61f1…`, `020aec63…`. The tool and the settings are exactly those frozen by the Git tag.

**Distances.** 3025 buildings; 59 closer than 10 m to a line, 153 from 10 to 25 m.

**Time.** All 3025 buildings have a travel time. The nearest fire stations are Cangas de Onís and Llanes; both stand outside Cabrales.

**Urgency.** Here is the main difference from Lena. In Lena classes 1 and 2 together held 39 buildings, and one of them had fewer than five. In Cabrales class 1 has 110 buildings and class 2 has 242. There are about as many houses right next to the lines here as in Lena: 212 and 228 buildings nearer than 25 m. The difference lies elsewhere: they take longer to reach.

**The portability check passed:** the tool ran on the second municipality with no change to the code or the settings.

One caveat about the roads. Cabrales lies on the eastern edge of Asturias, and our OpenStreetMap extract covers only Asturias. It has no roads of the neighbouring regions. Today this did not affect the result: all the buildings got a time, and both fire stations stand in Asturias.

**In short:** one run, eight files, not one change; Cabrales has 352 buildings in the two most urgent classes.

## Building block 4. The agreement of the three maps

From here on we no longer check the tool. We use it.

**Question (RQ1).** How far do the three open maps agree on where the lines run [2]. This is a question about completeness: whether a line is on the map at all.

**The naive answer.** The maps draw one and the same network, so they should coincide. But they were made by different people at different times: BTN is kept by the national institute, OpenStreetMap is drawn by volunteers, the IDEAS map was surveyed in 2003. A line may be on one map and missing from another. One and the same line may be drawn on two maps a few metres apart.

**The naive way to measure it.** To compare lengths: how many kilometres of lines are on one map and how many on the other. It will not do. Equal lengths can be made up of different lines: the first map has one line and lacks another, the second the other way round, and the sum is the same. We need a measure that looks at place, not at the sum. We will see this on the numbers of Lena.

**The rule.** How to measure is written down in advance in the plan [2]. We replace every line of the first map by points every 5 m: one point stands for 5 m of line. For each point we find the distance to the nearest line of the second map. The share of points for which this distance is no more than 5 m is the share of the length of the first map that the second map confirms with a tolerance of 5 m. The second tolerance is 10 m. We count in both directions: "BTN to OSM" and "OSM to BTN" are different numbers, because each map may know what the other does not.

The tolerances are taken from the accuracy of BTN: 5 m is its largest stated error, and 10 m is twice that.

We clip all the maps to the boundary of the municipality. We recorded this decision in the log of the study before the version tag: the plan says "by municipality", while earlier, for Lena, we tried calculating over a zone of 1 km around it.

Next to the main calculation the script makes two additional, exploratory ones. The first: the second map is clipped 10 m wider than the boundary, so that a line running just outside along the boundary is not counted as missing. The second: for BTN and OpenStreetMap we look for a line of the second map of the same voltage class only.

We create the file `11_03_line_maps.py` in the folder `scripts` of the Cabrales project. We take it apart in parts.

**Part one: the settings.**

```python
# Do the three maps of power lines agree inside the municipality? (question RQ1 of the LineReach study)
# For each pair of maps: the share of the length of the first map that has a line of the second map
# within 5 m and within 10 m, both directions; for BTN and OpenStreetMap also by voltage class.
# As registered: every map clipped to the boundary of the municipality.
# Exploratory: the second map clipped 10 m wider than the boundary; and lines of the same voltage class only.
# The same script runs in the project of any municipality that has the four layers.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003; Unidades Administrativas, 2026)
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

LAYER_NAMES = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
STEP_M = 5                  # one point every 5 m of line: each point stands for 5 m
TOLERANCES_M = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
EDGE_M = 10                 # exploratory: the second map is clipped this much wider than the boundary
TARGET_CRS = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres
```

**Part two: four functions.**

```python
def clipped(lines: QgsVectorLayer, area: QgsVectorLayer) -> QgsVectorLayer:
    """The lines cut to the area."""
    return processing.run("native:clip", {"INPUT": lines, "OVERLAY": area, "OUTPUT": "memory:"})["OUTPUT"]


def nearest_distances(points: list, lines: list) -> list[float]:
    """Distance in metres from every point to the nearest of the lines; an empty list if there are no lines."""
    if not lines:
        return []
    index = QgsSpatialIndex(flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    for line in lines:
        index.addFeature(line)
    distances = []
    for point in points:
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min(index.geometry(line_id).distance(point.geometry()) for line_id in ids))
    return distances


def shares(distances: list[float]) -> str:
    """The shares of the distances within each tolerance, as text; a dash if there is nothing to compare with."""
    if not distances:
        return "       -          -"
    return "  ".join(f"{len([d for d in distances if d <= limit]) / len(distances):9.1%}" for limit in TOLERANCES_M)


def voltage_code(source: str, feature) -> str:
    """BTN voltage class of a line or of a point on it: the field of BTN, or the class of the OpenStreetMap tag."""
    if source == "BTN":
        return feature["tensi_0710"]
    return core.class_of_tag(feature["voltage"])
```

`clipped` cuts the lines to an area. `nearest_distances` is familiar from the comparison of the maps of Lena, with one difference: it receives not a layer but a list of lines, and builds a spatial index from it itself with the method `addFeature`. So it can be given not the whole map but only the lines of one class. `shares` turns a list of distances into two shares, for 5 and for 10 m. `voltage_code` gives the voltage class in BTN codes: for a BTN line it is in the field `tensi_0710`, and for an OpenStreetMap line it is calculated by the core function `class_of_tag` from the OpenStreetMap tag `voltage`.

**Part three: data, selection, calculation.**

```python
# Take the data
project = QgsProject.instance()

# Check the input
layers = {}
for name in ["boundary"] + list(LAYER_NAMES.values()):
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != TARGET_CRS:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {TARGET_CRS}")
    layers[name] = found[0]
boundary = layers["boundary"]
if boundary.featureCount() != 1:
    raise ValueError(f"boundary has {boundary.featureCount()} features, expected exactly 1")

# Select: every map inside the boundary, and inside the boundary made 10 m wider
wider = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": EDGE_M, "OUTPUT": "memory:"})["OUTPUT"]
inside = {source: clipped(layers[name], boundary) for source, name in LAYER_NAMES.items()}
inside_wider = {source: clipped(layers[name], wider) for source, name in LAYER_NAMES.items()}

# Calculate
points = {}
print("length of the lines inside the boundary:")
for source in LAYER_NAMES:
    layer = processing.run("native:pointsalonglines", {"INPUT": inside[source], "DISTANCE": STEP_M, "OUTPUT": "memory:"})["OUTPUT"]
    points[source] = list(layer.getFeatures())
    km = sum(line.geometry().length() for line in inside[source].getFeatures()) / 1000
    print(f"  {source:6} {inside[source].featureCount():4} lines  {km:6.1f} km  {len(points[source]):6} points")
pairs = [(first, second) for first in LAYER_NAMES for second in LAYER_NAMES if first != second]
lines_inside = {source: list(inside[source].getFeatures()) for source in LAYER_NAMES}
lines_wider = {source: list(inside_wider[source].getFeatures()) for source in LAYER_NAMES}
strict = {pair: nearest_distances(points[pair[0]], lines_inside[pair[1]]) for pair in pairs}
with_edge = {pair: nearest_distances(points[pair[0]], lines_wider[pair[1]]) for pair in pairs}
```

Three dictionaries with the same keys, `BTN`, `OSM`, `IDEAS`: the map inside the boundary, the map inside the boundary with a 10 m margin, and the points along the map. The list `pairs` is six pairs "first map, second map". For each pair the distances are calculated twice: `strict`, as recorded in the plan, and `with_edge`, with the margin.

**Part four: check and printing.**

```python
# Check the result
for pair in pairs:
    if len(strict[pair]) != len(points[pair[0]]) or len(with_edge[pair]) != len(points[pair[0]]):
        raise ValueError(f"{pair}: the number of distances differs from the number of points")
    if any(wide > narrow + 0.001 for narrow, wide in zip(strict[pair], with_edge[pair])):
        raise ValueError(f"{pair}: a distance grew when the second map was clipped wider")

header = "  ".join(f"within {limit:2} m" for limit in TOLERANCES_M)
print(f"share of the length of the first map with a line of the second map nearby ({header}):")
print("  as registered, both maps inside the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(strict[pair])}")
print(f"  exploratory, the second map {EDGE_M} m wider than the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(with_edge[pair])}")

print("by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
print("  class        km    as registered, any line of the second map    exploratory, lines of the same class only")
for first, second in [("BTN", "OSM"), ("OSM", "BTN")]:
    codes = [voltage_code(first, point) for point in points[first]]
    for code in sorted(set(codes)):
        of_class = [point for point, point_code in zip(points[first], codes) if point_code == code]
        to_any = [d for d, point_code in zip(strict[(first, second)], codes) if point_code == code]
        same_class = [line for line in lines_inside[second] if voltage_code(second, line) == code]
        to_same = nearest_distances(of_class, same_class)
        print(f"  {first:5} to {second:5} {code:10} {len(of_class) * STEP_M / 1000:6.1f}   {shares(to_any)}        {shares(to_same)}")
```

There are two checks. There must be as many distances as points. And a distance cannot grow when the second map is clipped wider: it has more lines, or as many.

We save the file and press **Run Script**. The answer for Cabrales:

```
length of the lines inside the boundary:
  BTN      15 lines    95.5 km   19115 points
  OSM      43 lines   108.8 km   21781 points
  IDEAS    80 lines   106.9 km   21429 points
share of the length of the first map with a line of the second map nearby (within  5 m  within 10 m):
  as registered, both maps inside the boundary:
    BTN   to OSM       96.4%      98.5%
    BTN   to IDEAS     78.2%      88.3%
    OSM   to BTN       84.8%      86.9%
    OSM   to IDEAS     74.2%      86.0%
    IDEAS to BTN       69.9%      78.8%
    IDEAS to OSM       75.4%      87.0%
  exploratory, the second map 10 m wider than the boundary:
    BTN   to OSM       96.4%      98.5%
    BTN   to IDEAS     78.2%      88.3%
    OSM   to BTN       84.8%      86.9%
    OSM   to IDEAS     74.2%      86.0%
    IDEAS to BTN       69.9%      78.8%
    IDEAS to OSM       75.4%      87.0%
by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  class        km    as registered, any line of the second map    exploratory, lines of the same class only
  BTN   to OSM   01           26.9       94.7%      98.2%            30.5%      34.2%
  BTN   to OSM   02           36.0       94.4%      97.3%            63.1%      66.0%
  BTN   to OSM   03           21.4      100.0%     100.0%           100.0%     100.0%
  BTN   to OSM   04           11.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   01           22.3       86.9%      91.1%            36.8%      41.3%
  OSM   to BTN   02           27.8       93.1%      96.8%            81.6%      85.4%
  OSM   to BTN   03           21.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   04           11.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   no tag       26.1       55.1%      56.2%               -          -
```

We copy the same file into `linereach_lena/scripts`, open the project `linereach_lena.qgz` and run it there. The answer for Lena:

```
length of the lines inside the boundary:
  BTN      40 lines   202.5 km   40512 points
  OSM     100 lines   205.1 km   41074 points
  IDEAS   271 lines   226.4 km   45428 points
share of the length of the first map with a line of the second map nearby (within  5 m  within 10 m):
  as registered, both maps inside the boundary:
    BTN   to OSM       82.7%      86.5%
    BTN   to IDEAS     77.9%      82.8%
    OSM   to BTN       81.7%      85.9%
    OSM   to IDEAS     72.1%      79.1%
    IDEAS to BTN       69.8%      74.3%
    IDEAS to OSM       65.3%      71.5%
  exploratory, the second map 10 m wider than the boundary:
    BTN   to OSM       82.7%      86.5%
    BTN   to IDEAS     77.9%      82.8%
    OSM   to BTN       81.7%      85.9%
    OSM   to IDEAS     72.1%      79.1%
    IDEAS to BTN       69.8%      74.3%
    IDEAS to OSM       65.3%      71.5%
by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  class        km    as registered, any line of the second map    exploratory, lines of the same class only
  BTN   to OSM   01          119.1       74.0%      77.7%            66.7%      70.1%
  BTN   to OSM   02            2.9       88.9%      89.8%               -          -
  BTN   to OSM   03           29.1       94.5%      99.1%            94.5%      99.1%
  BTN   to OSM   04           51.4       95.8%      99.5%            95.8%      99.5%
  OSM   to BTN   01          104.5       78.7%      82.9%            76.1%      80.1%
  OSM   to BTN   03           29.1       94.5%      99.1%            94.4%      99.0%
  OSM   to BTN   04           51.4       95.8%      99.5%            95.8%      99.5%
  OSM   to BTN   no tag       20.4       43.6%      48.1%               -          -
```

Then we open the Cabrales project again.

What the numbers say.

**Length.** Inside Cabrales the maps give 95.5, 108.8 and 106.9 km of lines; inside Lena, 202.5, 205.1 and 226.4 km. We look at BTN and OpenStreetMap in Lena. By how many per cent the second is longer than the first:

```python
round(100 * 205.1 / 202.5 - 100, 1)
```

```
1.3
```

By length these two maps are almost the same. But the rows `BTN to OSM` and `OSM to BTN` for Lena say something else: a line of the other map lies near a line of one map for only 82.7 and 81.7% of the length. More than a sixth of each map is lines that are not on the other. A comparison of lengths would not have seen this.

**Position.** In Cabrales almost everything BTN knows is also on OpenStreetMap: 96.4% within 5 m. The reverse is not true: only 84.8% of the OpenStreetMap lines have a BTN line nearby. Here OpenStreetMap knows more. In Lena the two maps agree less well, and equally in both directions: about 82% within 5 m. The pairs with the IDEAS map agree more weakly: within 5 m, from 65 to 78% in both municipalities.

**By voltage class.** The large lines, 220 and 400 kV, are seen the same way by the maps: from 94.5 to 100%. The disagreement sits in the lines below 100 kV and in the OpenStreetMap lines whose voltage is not recorded: such lines have a BTN line nearby in about half the cases. And it is precisely low-class lines that pass by village houses.

**The exploratory analyses.** The 10 m margin at the boundary did not change a single number: the rows of the second block repeat the first. The edge of the municipality does not affect the answer. The calculation "own class only" showed something else. In Cabrales, 94.7% of the length of the BTN lines below 100 kV has an OpenStreetMap line nearby, but a line of the same class only 30.5%. So the maps often agree on where a line runs, and disagree on what voltage it is, or the voltage is not recorded on OpenStreetMap.

**Answer to the first question.** The three maps do not show one and the same network. With a tolerance of 10 m, one map confirms from 71.5 to 86.5% of the length of another in Lena, and from 78.8 to 98.5% in Cabrales. The transmission lines coincide almost completely; the maps disagree where the lines go to the houses.

**What it means.** For whoever takes one open map, this is the first warning: one map is not the whole network, and what is missing from it are precisely the lines for which we are counting. But a percentage of length does not yet say how many dwellings are lost. That is the second question.

**In short:** the agreement of the maps is measured in both directions for six pairs; the large lines coincide, the small ones do not.

## Building block 5. Dwellings by map

**Question (RQ2).** How far does the number of dwellings nearer than 25 m to a line depend on which map is taken [2]. This is no longer a question about maps, but about the answer for which all this is done.

**The naive answer.** BTN and OpenStreetMap agree to 82–98%, so the number of dwellings from them will also differ by the same few per cent, at most by a fifth.

**Why it may be wrong.** It would be right if houses stood equally densely along all the lines. But we have just seen where exactly the maps disagree: the large lines coincide, while the lines below 100 kV do not. It is precisely low-class lines that go to the villages. A map that loses such lines loses few kilometres and, possibly, many houses.

**We check by hand on one pair of maps.** In the console, in the Cabrales project. We take the residential buildings layer, and the BTN lines as a list of geometries:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
btn_geometries = [line.geometry() for line in project.mapLayersByName("lines_btn")[0].getFeatures()]
```

```python
len(btn_geometries)
```

```
16
```

Now the buildings from which the nearest BTN line is less than 25 m away. For each building `min` takes the smallest of the sixteen distances:

```python
near_btn = [building for building in buildings.getFeatures() if min(line.distance(building.geometry()) for line in btn_geometries) < 25]
```

```python
len(near_btn)
```

```
115
```

```python
sum(building["numberOfDwellings"] or 0 for building in near_btn)
```

```
147
```

115 buildings, with 147 dwellings in them. The notation `or 0` counts an empty dwellings field as zero. The same for OpenStreetMap:

```python
osm_geometries = [line.geometry() for line in project.mapLayersByName("lines_osm")[0].getFeatures()]
```

```python
near_osm = [building for building in buildings.getFeatures() if min(line.distance(building.geometry()) for line in osm_geometries) < 25]
```

```python
len(near_osm)
```

```
207
```

```python
sum(building["numberOfDwellings"] or 0 for building in near_osm)
```

```
257
```

147 dwellings from BTN, 257 from OpenStreetMap. What share of the second number is the first:

```python
round(100 * 147 / 257, 1)
```

```
57.2
```

We put two numbers side by side for one and the same pair of maps in Cabrales. A BTN line lies within 5 m of 84.8% of the length of the OpenStreetMap lines. But BTN finds 57.2% of the dwellings that OpenStreetMap finds. 15% of the kilometres are missing, and 43% of the dwellings. The naive answer did not hold.

**The rule.** For all the maps we calculate as recorded in advance in the plan [2]. The buildings are the same. We calculate the distance to the nearest line four times: from OpenStreetMap only, from BTN only, from IDEAS only, and from BTN and OpenStreetMap together, as the tool itself does. Each time we add up the dwellings in the buildings nearer than 25 m. We do not need to calculate the distance anew: the plugin has the algorithm **Distance to power lines**, `linereach:distances`, and a list of line maps is its usual input.

The script does the same as we have just done by hand, but through the plugin's algorithm and for four sets of maps. From the algorithm it gets three things that our console entries did not have: the conductors inside substations are taken out, the buildings are laid out by distance band, and a report is written about each run.

We create `11_03_dwellings_by_map.py`.

**Part one: settings, data, input.**

```python
# How much does the number of dwellings near lines depend on the map of lines? (question RQ2 of the LineReach study)
# The algorithm "Distance to power lines" of the plugin runs four times on the same residential buildings:
# with OpenStreetMap alone, BTN alone, IDEAS alone, and BTN and OpenStreetMap together (what the tool uses).
# For each run: buildings and dwellings nearer than 25 m, dwellings by distance band, and the difference from
# the run with BTN and OpenStreetMap together. Only totals of the municipality; a count of 1 to 4 buildings is not shown.
# The same script runs in the project of any municipality that has the layers named in RUNS.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003);
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

from pathlib import Path

import processing
from qgis.core import QgsProject

import linereach_core as core

NEAR_M = 25                 # the registered threshold: dwellings nearer than 25 m to a mapped line
MIN_BUILDINGS = 5           # a count below this is not shown
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"OSM": ["lines_osm"], "BTN": ["lines_btn"], "IDEAS": ["lines_ideas"], "BTN+OSM": ["lines_btn", "lines_osm"]}
REFERENCE = "BTN+OSM"

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
near_bands = [band.band for band in bands if band.to_m is not None and band.to_m <= NEAR_M]
report_folder = project_folder / "output" / "dwellings_by_map"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found[0]
if not near_bands:
    raise ValueError(f"no distance band ends at or below {NEAR_M} m")
report_folder.mkdir(exist_ok=True)
```

`RUNS` is four runs: a name and a list of line layers. What "nearer than 25 m" means, the script learns from the bands file: it is the bands whose upper limit is no more than 25 m, for us the first and the second. Which layers must be in the project, the script works out from `RUNS` itself: the list `needed` gets the buildings layer and each line layer name once. So to add or remove a map it is enough to change `RUNS`.

**Part two: four runs.**

```python
# Calculate
table = {}                               # run -> band -> [buildings, dwellings]
for label, line_names in RUNS.items():
    result = processing.run("linereach:distances", {
        "BUILDINGS": layers["residential_buildings"], "LINES": [layers[name] for name in line_names],
        "CRS": "EPSG:25830", "NOTE": f"dwellings by map of lines: {label}",
        "OUTPUT": "memory:", "REPORT": str(report_folder / f"report_{label.replace('+', '_')}.txt")})
    by_band = {band.band: [0, 0] for band in bands}
    for building in result["OUTPUT"].getFeatures():
        by_band[building["band"]][0] += 1
        by_band[building["band"]][1] += building[DWELLINGS_FIELD] or 0
    table[label] = by_band
```

The result of each run is a buildings layer with the field `band` in memory, `"OUTPUT": "memory:"`; only the run report is written to disk, into the folder `output/dwellings_by_map`. For each band we gather two numbers: buildings and dwellings.

**Part three: check and printing.**

```python
# Check the result
totals = {label: (sum(row[0] for row in table[label].values()), sum(row[1] for row in table[label].values())) for label in RUNS}
if len(set(totals.values())) != 1:
    raise ValueError(f"the four runs do not hold the same buildings and dwellings: {totals}")
buildings_total, dwellings_total = totals[REFERENCE]
print(f"residential buildings {buildings_total}, dwellings {dwellings_total}; nearer than {NEAR_M} m: bands {near_bands}")
print(f"{'lines':8} {'buildings':>9} {'dwellings':>9} {'share':>6} {'difference':>10}   dwellings by band")
near_reference = sum(table[REFERENCE][band][1] for band in near_bands)
for label in RUNS:
    near_buildings = sum(table[label][band][0] for band in near_bands)
    near_dwellings = sum(table[label][band][1] for band in near_bands)
    by_band = [str(row[1]) if row[0] == 0 or row[0] >= MIN_BUILDINGS else "not shown" for row in table[label].values()]
    if 0 < near_buildings < MIN_BUILDINGS:
        print(f"{label:8} {'not shown':>9}")
    else:
        print(f"{label:8} {near_buildings:9} {near_dwellings:9} {near_dwellings / dwellings_total:6.1%} {near_dwellings - near_reference:+10}   {', '.join(by_band)}")
```

There is one check, but an important one: all four runs must have the same number of buildings and dwellings. The comparison makes sense only if one thing changes: the map. A count of one to four buildings is not printed by the script.

We save, **Run Script**. The answer for Cabrales:

```
residential buildings 3025, dwellings 3260; nearer than 25 m: bands [1, 2]
lines    buildings dwellings  share difference   dwellings by band
OSM            207       257   7.9%         -4   86, 171, 445, 1099, 1459
BTN            115       147   4.5%       -114   59, 88, 239, 669, 2205
IDEAS          152       171   5.2%        -90   46, 125, 306, 881, 1902
BTN+OSM        212       261   8.0%         +0   88, 173, 459, 1087, 1453
```

We copy the same file into `linereach_lena/scripts` and run it in the Lena project:

```
residential buildings 4183, dwellings 8196; nearer than 25 m: bands [1, 2]
lines    buildings dwellings  share difference   dwellings by band
OSM            153       204   2.5%       -193   41, 163, 335, 813, 6844
BTN            156       272   3.3%       -125   126, 146, 476, 1150, 6298
IDEAS          309       540   6.6%       +143   124, 416, 476, 1399, 5781
BTN+OSM        228       397   4.8%         +0   151, 246, 569, 1344, 5886
```

The columns: the buildings and dwellings nearer than 25 m, the share of all the dwellings of the municipality, the difference from the run `BTN+OSM`, and the dwellings by the five bands. The rows `BTN` and `OSM` for Cabrales repeat our count by hand: 115 buildings and 147 dwellings, 207 and 257.

**Cabrales.** With the two maps together, 261 dwellings are near lines. OpenStreetMap alone gives almost as many, 257. BTN alone, 147, a little more than half. IDEAS alone, 171.

**Lena.** With the two maps together, 397 dwellings. OpenStreetMap alone, 204; BTN alone, 272. And IDEAS alone, 540, more than the other two maps together.

Why the map of 2003 finds more dwellings near lines in Lena cannot be said from these numbers. Both explanations are possible: it has lines near houses that are not on the newer maps, or some of its lines have since been put underground. Only a check on the ground or on an image can tell one from the other.

**Answer to the second question.** The number of dwellings near lines depends strongly on the map. Relative to what the tool counts, one map gives from −114 to −4 dwellings in Cabrales and from −193 to +143 in Lena. Even the sign of the difference for one and the same map is different in the two municipalities: IDEAS undercounts in Cabrales and overcounts in Lena. That is why the tool takes two maps at once, and why it puts the completeness map next to the result.

How many times the largest number is greater than the smallest, in Cabrales and in Lena:

```python
round(261 / 147, 1)
```

```
1.8
```

```python
round(540 / 204, 1)
```

```
2.6
```

**The two answers together.** The maps confirm from 71.5 to 98.5% of each other's line length with a tolerance of 10 m. But the number of dwellings near lines from them differs 1.8 times in Cabrales and 2.6 times in Lena. A small disagreement of the maps gives a large disagreement of the answer, because the maps disagree where people live. For anyone who counts from one open map, the practical conclusion is this: the number of dwellings near lines is reported together with the name of the map, and one such number is an estimate, not a count.

**What we do not know yet.** Two steps of the study remain. A line that is on the map is drawn with an error of a few metres; how far this moves the number of dwellings is question RQ3. And whether the number of dwellings near lines is connected with what actually happens in a storm is the test H1 on the 78 municipalities of Asturias.

**In short:** the same buildings, four sets of maps; the answer differs almost twofold in Cabrales and more than twofold in Lena.

## Building block 6. Time by distance band

This building block answers none of the four questions of the study. It is an exploratory table that goes with it [2]: it describes two places, and no main conclusion is drawn from it. The plugin's report names the urgency classes, but does not show the time itself. We look at it by distance band.

We create `11_03_time_by_band.py`. It is short, and we read it whole.

```python
# Travel time of a fire engine by distance band, for the run of one municipality (exploratory in the LineReach study).
# For each distance band: residential buildings, dwellings, and the median and the longest travel time, by day and by night.
# Only totals; a band with 1 to 4 buildings is not shown. Travel time is a lower bound: the road at the legal speed limit only.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

RUN_FOLDER = "lena_checks"               # the folder of the run inside output/
MIN_BUILDINGS = 5                        # a count below this is not shown

# Take the data
project_folder = Path(QgsProject.instance().homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
buildings = QgsVectorLayer(str(project_folder / "output" / RUN_FOLDER / "buildings.gpkg"), "run_buildings", "ogr")

# Check the input
if not buildings.isValid():
    raise ValueError(f"no buildings.gpkg in output/{RUN_FOLDER}: run the plugin first, or correct RUN_FOLDER")

# Calculate
rows = {band.band: {"buildings": 0, "dwellings": 0, "day": [], "night": []} for band in bands}
no_time = 0
for building in buildings.getFeatures():
    row = rows[building["band"]]
    row["buildings"] += 1
    row["dwellings"] += building["numberOfDwellings"] or 0
    if building["minutes_day"] is None or building["minutes_night"] is None:
        no_time += 1
    else:
        row["day"].append(building["minutes_day"])
        row["night"].append(building["minutes_night"])

# Check the result
if sum(row["buildings"] for row in rows.values()) != buildings.featureCount():
    raise ValueError("the bands do not add up to the buildings of the run")
print(f"run {RUN_FOLDER}: {buildings.featureCount()} buildings, without a travel time {no_time}")
print(f"{'band':24} {'buildings':>9} {'dwellings':>9}   day: median, longest   night: median, longest (minutes)")
for band in bands:
    row = rows[band.band]
    label = f"{band.band}: {band.from_m:g}-{band.to_m:g} m" if band.to_m is not None else f"{band.band}: {band.from_m:g} m and more"
    if 0 < row["buildings"] < MIN_BUILDINGS or not row["day"]:
        print(f"{label:24} {'not shown':>9}")
    else:
        print(f"{label:24} {row['buildings']:9} {row['dwellings']:9}   {statistics.median(row['day']):11.1f} {max(row['day']):8.1f}   {statistics.median(row['night']):13.1f} {max(row['night']):8.1f}")
```

The script opens the buildings layer from the folder of the run and for each band gathers two lists of minutes, by day and at night. `statistics.median` gives the median: the time within which half the buildings can be reached. `max` gives the longest. The only thing that depends on the project is the name of the run folder, in the line `RUN_FOLDER`.

In the Cabrales project we set:

```python
RUN_FOLDER = "cabrales_0_4_1"            # the folder of the run inside output/
```

**Run Script**:

```
run cabrales_0_4_1: 3025 buildings, without a travel time 0
band                     buildings dwellings   day: median, longest   night: median, longest (minutes)
1: 0-10 m                       59        88          26.7     52.9            26.7     52.9
2: 10-25 m                     153       173          26.9     52.8            26.9     52.8
3: 25-50 m                     426       459          26.8     52.7            26.8     52.7
4: 50-100 m                    953      1087          26.4     53.0            26.4     53.0
5: 100 m and more             1434      1453          24.8     59.3            24.8     59.3
```

In the Lena project the file keeps `RUN_FOLDER = "lena_checks"`:

```
run lena_checks: 4183 buildings, without a travel time 0
band                     buildings dwellings   day: median, longest   night: median, longest (minutes)
1: 0-10 m                       53       151          11.1     20.9            11.1     20.9
2: 10-25 m                     175       246          12.8     27.5            12.8     27.5
3: 25-50 m                     395       569          14.1     26.9            14.1     26.9
4: 50-100 m                    950      1344          14.4     26.9            14.4     26.9
5: 100 m and more             2610      5886          10.1     27.6            10.1     27.6
```

By day and at night the time is the same in both municipalities: the nearest stations are staffed round the clock, and by day and at night they are the same stations.

The main thing is visible at once. In Lena, half the buildings near lines can be reached in 11–14 minutes, and the longest drive is about 27. In Cabrales the median is 25–27 minutes in every band, the longest drive near lines is 53 minutes, and away from the lines almost an hour. And this is a lower bound: the road alone, at the highest permitted speed, without snow and without a tree across the road.

That is where the 352 buildings in the first two urgency classes come from. There are about as many houses near lines in Cabrales as in Lena. But help there is twice as far away.

**In short:** the buildings of Cabrales take twice as long to reach as the buildings of Lena, in every distance band.

## Checking the result a second way

**Dwellings from one map.** In the console we counted by hand, without the plugin: from BTN 115 buildings and 147 dwellings, from OpenStreetMap 207 and 257. The dwellings by map script got the same numbers through the plugin's algorithm.

**Buildings nearer than 25 m.** The plugin's report for Cabrales gives 59 and 153 buildings in the first two bands, 212 together. The dwellings by map script gives 212 in the row `BTN+OSM`. Two different algorithms of the plugin agree. The same for Lena: 53 and 175 in the report, 228 in the script.

**The length of the BTN lines inside the boundary.** The map agreement script clips the lines with the algorithm `native:clip`. We calculate the same length another way: we intersect each line with the boundary as geometries and add up the lengths. In the console of the Cabrales project:

```python
boundary_geometry = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(line.geometry().intersection(boundary_geometry).length() for line in project.mapLayersByName("lines_btn")[0].getFeatures()) / 1000, 1)
```

```
95.5
```

In the script it is 95.5 km.

**Dwellings.** The parishes script has already reconciled the sums: all 3260 dwellings of Cabrales lie in parishes, and none outside them. This is the check "Sums" for the second municipality.

## Building block 7. The documents

**Edit: the data register.** We open `linereach/docs/DATA.md`.

*Why.* The register keeps a record of every download, and today there are three.

*Where.* The first line under the title: `Version 0.10, 2026-12-29.` → `Version 0.11, 2026-12-29.` (with the day of the edit in place of the date). And the table `## Downloads`: each new line goes after the last line of the same source.

After the second line `| D1 |`:

```markdown
| D1 | IDEAS WFS, `UnidadesAdministrativas:Concejos`, and IDEAS map service (REST) `UnidadesAdministrativas`, layer 3 `Parroquias`, for Cabrales (INE 33008); saved as `output/boundary.gpkg` and `output/parishes.gpkg` in the working folder of Cabrales | the state of the services on the day of download | 2026-12-29 | boundary 238.8 km2; 9 parishes; EPSG:25830; the files are not kept in this folder |
```

After the line `| D3b |`:

```markdown
| D3b | IDEAS WFS, `ServiciosInstalaciones:Líneas_eléctricas`, read by the rectangle of the 1 km zone of Cabrales | flight of 2003 | 2026-12-29 | 135 features in the rectangle, 90 inside the zone, EPSG:25830; the result is kept in `output/lines.gpkg` of the working folder of Cabrales, not in this folder |
```

After the line `| D4 |`:

```markdown
| D4 | Catastro INSPIRE download service, ATOM feed of territorial office 33 (Oviedo): file `A.ES.SDGC.BU.33008.zip` (Cabrales), layer `building` | release of 21 August 2026 | 2026-12-29 | 1,043,131 bytes; 3,562 buildings, of which 3,025 residential, EPSG:25830; SHA-256 `6ea8e8321c697e99ffadd8c973030a89a2664d60d0e0f72666e9e98dcc585372`; opened inside the ZIP, never unpacked; kept in `data/` of the working folder of Cabrales, not in this folder |
```

The numbers in the lines are ours; we put our own download date and checksum.

**Edit: the changelog.** We open `linereach/CHANGELOG.md`.

*Where.* The section `## Towards 0.9`, after the last entry. Two new entries:

```markdown
- Check "Portability": version 0.4.1 ran on Cabrales (INE 33008) with no change to the code or to the settings files, and wrote all its outputs: passed. Cabrales: 3,025 residential buildings with 3,260 dwellings; by distance band 59, 153, 426, 953 and 1,434 buildings; a travel time for every building; urgency classes 1 to 5: 110, 242, 509, 643 and 1,521 buildings; 494 line sections, 79 with buildings near them; grid: 53 cells, 35 shown; table by parish: 50 rows, 19 hidden.
- Data register: the downloads for Cabrales (boundary and parishes, IDEAS lines, cadastre buildings).
```

We save both files, record and push:

```
git add CHANGELOG.md docs/DATA.md
git commit -m "Cabrales: version 0.4.1 runs without changes; agreement of the line maps and dwellings by map for Lena and Cabrales"
git push
```

We make sure that after the Git tag the code and the settings have not changed:

```
git diff v0.4.1 --stat -- "*.py" config metadata.txt
```

The answer is empty: between the Git tag and the last record there is not a single difference in these files.

**In short:** the register has three records about the data of Cabrales, and the changelog the outcome of the portability check; the code is the same as under the Git tag.

## What we show and what we do not

What goes outside are the totals for the municipality: the shares of agreement of the maps, the lengths of the lines, the number of dwellings near lines by map, the time by band, the counts by class. All of these are sums that hold no fewer than five buildings; a smaller count is not printed by the scripts. The layers of buildings and sections of both municipalities stay in the workspaces. The cadastre files are passed on to no one.

## Did you know

The length numbers for Lena, 202.5 km for BTN and 205.1 km for OpenStreetMap, are written in the registration of the study itself. They came from a trial run of an early draft on 29 November 2026, made before the registration, and the registration says so plainly [2]. Today the same two numbers came out again, from other code, and for OpenStreetMap also from an extract downloaded later. This does not prove that they are right: the sources are the same. But it is a good sign that the work can be repeated.

## Programmer's secrets

**Everything that depends on the place goes at the start of the file.** Today this allowed us to move seven scripts to a new municipality by changing three lines. If the code `33033` had been scattered through the body of the scripts, we would have been looking for it all evening and would have missed something.

**Only what differs in one thing can be compared.** In the dwellings by map script a check makes sure that the buildings are the same in all four runs. Then the difference in the answer is the difference of the maps, and nothing else.

**One run means one.** When a result must prove something, it is not "tried in advance". First the code is frozen and the Git tag published, then the data are opened, then it is run. In this order any outcome is honest.

## New terms

| Term | What it means |
|---|---|
| portability | the tool works in another place with no change to the code |
| agreement of the maps | the share of the line length of one map that has a line of another nearby |
| tolerance | the distance within which two lines count as one |
| median | the value below which half the numbers of a list lie |
| exploratory analysis | a calculation that is reported, but from which the main conclusion is not drawn |
| transmission line | a high-voltage line that carries energy over long distances |
| distribution line | a line that takes energy from a substation to the houses |

## If something goes wrong

There were no errors today. Below are the messages of the input checks of the scripts, which will appear if one of the steps is skipped.

| What we see | Why | What to do |
|---|---|---|
| `ValueError: no file .../A.ES.SDGC.BU.33033.zip: download the cadastre buildings and put the ZIP into the folder data` | the buildings script still has the code of Lena | change `municipality_code` to the code of your municipality |
| `ValueError: no parishes for concejo = 'Cabrales': check the name, in capital letters` | the name is not written in capital letters | `"CABRALES"`, as the service writes it |
| `ValueError: the project has no layer zone_1km: run the zones script first` | the scripts were run out of order | run them in the order of building block 2 |
| `ValueError: no buildings.gpkg in output/lena_checks: run the plugin first, or correct RUN_FOLDER` | the time script still has the name of another project's folder | put the name of your own run folder in `RUN_FOLDER` |

## Your data

- **What the project needs for the two study scripts.** A layer `boundary` with one boundary polygon. Line layers with the names from the dictionaries `LAYER_NAMES` and `RUNS`. A layer `residential_buildings`: polygons of residential buildings with a numeric dwellings field, whose name stands in `DWELLINGS_FIELD`. All the layers in one coordinate system in metres; its code stands in `TARGET_CRS`. The LineReach plugin installed, and the tool folder next to the project folder.
- **Your own municipality of Asturias.** The INE code in two preparation scripts, the name in capital letters in the third, your own cadastre file. Nothing else.
- **Two maps, not three.** That will be the case in another region of Spain, where there is no IDEAS map. Remove `"IDEAS": "lines_ideas"` from `LAYER_NAMES` and the run `"IDEAS"` from `RUNS`. Both scripts take the list of needed layers from these dictionaries. Take the boundary and the parishes from your own source and give the layers the same names.
- **The second map is not BTN.** That will be the case in another country: OpenStreetMap and your own national or regional map. The main agreement table is calculated for any two line layers. The block by voltage class is written for the field `tensi_0710` of the BTN base and the OpenStreetMap tag `voltage`: for another map it is removed, or the function `voltage_code` is rewritten. We have not run this variant.
- **One map.** There is nothing to measure the agreement against. That too is a result, and it is said plainly: the number of dwellings was counted from one map, and there is nothing to check it with.
- **The fire station service.** `SERVICE` gets the one responsible for your municipality.
- **The tolerances.** 5 and 10 m are tied to the accuracy of BTN. For a map with a different accuracy, take its largest stated error and twice that.

## Three questions to think about

1. Why did we open the data of Cabrales only after putting on the version tag?

:::{dropdown} Answer
So that the run on Cabrales would be a check, not a fitting. If we had seen the data of Cabrales while writing and tuning the tool, we could, even without noticing, have adapted it to them. A tag with a date shows that the code was finished earlier.
:::

2. The row `BTN to OSM` in Cabrales is 96.4%, and the row `OSM to BTN` is 84.8%. What does this mean?

:::{dropdown} Answer
Almost all BTN lines have an OpenStreetMap line nearby, while the OpenStreetMap lines do not always have a BTN line nearby. In Cabrales OpenStreetMap knows lines that are not in BTN.
:::

3. Why does Cabrales have hundreds of buildings in the most urgent classes, while Lena has about forty, although there are about as many houses near lines in both?

:::{dropdown} Answer
The urgency class depends on two things: the distance to the line and the travel time. The distances are similar, while the time in Cabrales is twice as long: a median of 25–27 minutes against 11–14.
:::

## Three exercises

1. From the Cabrales table of the dwellings by map script, calculate what share of the dwellings found with the two maps together is found by BTN alone.

:::{dropdown} Answer
```python
round(100 * 147 / 261, 1)
```

```
56.3
```

A little more than half.
:::

2. The dictionary `RUNS` of the dwellings by map script has four runs. Add a fifth, with all three maps at once. With what line?

:::{dropdown} Answer
`"ALL": ["lines_btn", "lines_osm", "lines_ideas"]`. Nothing else needs changing: the loop will go through five runs, and the difference is still calculated from `BTN+OSM`.
:::

3. Write an expression in the console that gives the median of the list of minutes `[26.7, 52.9, 11.1, 20.9]`. Why is it not equal to any number of the list?

:::{dropdown} Answer
```python
round(statistics.median([26.7, 52.9, 11.1, 20.9]), 1)
```

```
23.8
```

The list has an even number of values, so the median is the mean of the two middle ones: 20.9 and 26.7. Before this, `import statistics` has to be run in the console.
:::

## Notes and sources

1. LineReach: the check rules `CHECKS.md`, the changelog `CHANGELOG.md`, the version plan `docs/ROADMAP.md`, the data register `docs/DATA.md`, the assumptions `docs/ASSUMPTIONS.md` (A3). <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registration on OSF: "Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan", sections 1–4 (the task, what is already known and what is missing), 5 (the questions), 8.3 and 8.4 (the method), 10 (what was known in advance), 12 (order of work), 13 (exploratory analyses). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. Dirección General del Catastro, INSPIRE download service, the list of files of office 33. <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> (accessed and downloaded 29.12.2026).
4. The runs and calculations of the lesson: QGIS 4.4.0, Python 3.12.11, LineReach 0.4.1, 29.12.2026; data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026; Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003).
