---
title: "Urgency: the class of a house and the line sections"
---

## Where we left off

Every residential building of Lena has its distance to the nearest line, its distance band and its number of dwellings. The travel time from the nearest fire station is known for 4174 of the 4183 buildings. Nine buildings in La Pola were left without a time: the piece of street nearest to them is connected to the network only by pedestrian streets, and the speeds file has no class `pedestrian`. The check of the time with an independent routing service has been carried out and has not failed.

Two steps are left before the tool's question is answered in full. The first: to join the distance and the time into one number, the **urgency class**. The second: to gather the houses by **line sections**, because a network company needs not a list of houses but a list of places on the line.

We start with the nine houses without a time.

Files of the lesson. There are five new names:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach/config/urgency_matrix.csv` | **urgency file** | new settings file: distance band × time band → urgency class |
| `linereach_lena/scripts/09_01_urgency.py` | **urgency script** | new script: the class of each building, and the line sections |
| layer `buildings_urgency` in `output/buildings.gpkg` | **building urgency layer** | the residential buildings of Lena with their urgency class and the number of their section |
| `output/sections.gpkg` | **sections file** | new output file |
| layer `line_sections` in the sections file | **sections layer** | the BTN and OpenStreetMap lines, cut into sections, with the houses next to each |

Today we edit eight files. Every edit in the lesson is written down in the same way: why, where, what it was and what it became.

| File | What changes in it | Where in the lesson |
|---|---|---|
| the speeds file `linereach/config/road_speeds.csv` | one new line at the end | building block 1 |
| the building times script `linereach_lena/scripts/08_03_building_times.py` | one line replaced, two added | building block 2 |
| the assumptions `linereach/docs/ASSUMPTIONS.md` | one place in section A6, one in section A7, the version line | building block 2 |
| the specification `linereach/docs/SPEC.md` | one row of a table, the version line and one sentence in section 7 | building block 3 and the section "What we show and what we do not" |
| the core `linereach/linereach_core.py` | two new comment lines and two new functions | building block 4 |
| the tests `linereach/tests/test_core.py` | three places | building block 4 |
| the changelog `linereach/CHANGELOG.md` | a new entry at the top | the section "Version 0.3" |
| the tool description `linereach/README.md` | one sentence in the section `Status` | the section "Version 0.3" |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. In the version plan, version 0.3 is the travel time, the urgency class and the line sections [1]. We have the travel time. After today's lesson version 0.3 is ready: the first output of the tool is complete (a building has its distance, band, dwellings, time and class), and the second output, the line sections, appears.

Each output has its own recipient. The buildings with their class are needed by the fire service and by 112: which houses near the lines are far from help. The line sections are needed by the distribution company: which places to inspect and clear first [1].

For the LineReach study the urgency classes are an exploratory result: the registered plan names them among the exploratory analyses for Lena and Cabrales [2]. The same plan records that the study does not draw up a ranking of the network's assets by vulnerability [2]. So today we once again separate what stays with the user of the tool from what can be printed and published.

## Preparation

We are going to edit the core. Python in QGIS remembers a module it has loaded once, and does not reread it by itself. So the order is this: first the work that needs the old core (the first two building blocks), then the edit of the core, then a restart of QGIS.

We open the project `linereach_lena.qgz` and the Python console.

```python
project = QgsProject.instance()
```

We need three layers: the building times layer `buildings_time_20km`, and the lines of the two maps, `lines_btn` and `lines_osm`:

```python
[name for name in ["buildings_time_20km", "lines_btn", "lines_osm"] if not project.mapLayersByName(name)]
```

```
[]
```

An empty list: everything is in place. If a layer is missing, we add it from the file where the script saved it:

```python
for name, file_name in [("buildings_time_20km", "buildings.gpkg"), ("lines_btn", "lines.gpkg"), ("lines_osm", "lines.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

After the last line of the loop we press **Enter** once more, on an empty line.

## What we want to know

What urgency class each residential building of Lena has; into which sections the lines are divided, and how many houses and dwellings stand next to each section; and what of all this can be shown outside.

The picture of the lesson:

```
road_speeds.csv + pedestrian          buildings_time_20km: band, minutes
        |                                      |
        |  rerun the building times            |  urgency_matrix.csv:  band x minutes -> class 1..5
        v                                      v
every building has a time            buildings_urgency: class of every building
                                               |
lines_btn, lines_osm                           |  buildings closer than 100 m
        |                                      |
        |  cut into sections of 500 m          |  each joined to its nearest section
        v                                      v
        line_sections: buildings, dwellings, longest time, most urgent class
```

The diagram reads from top to bottom, in two columns. At the top left is the first step: we add the class of pedestrian streets to the speeds file and recalculate the time, so that every building has one. On the right is the main line of the lesson: from the distance band and the minutes, the urgency file gives a class from 1 to 5, and every building has it recorded in the building urgency layer. At the bottom left are the lines of the two maps, cut into sections of 500 m. At the bottom the columns meet: each building closer than 100 m to a line is joined to its nearest section, and the section gets the number of buildings, the number of dwellings, the longest time and the most urgent class.

Step by step:

1. **Pedestrian streets.** A decision, a record, a recalculation, and an unexpected result.
2. **A house goes to a node the engines can reach.** We fix the rule, not the symptom.
3. **The urgency matrix.** A decision table in a settings file.
4. **The rule in the core, and tests.** Two functions and two tests.
5. **The class of one house.** By hand, in the console.
6. **Line sections.** Cutting, one house, the counter of a section and the fields of a section, by hand.
7. **The urgency script.** Everything together, in seven parts.

The new skill of the lesson is the decision table: a rule that is not derived from a formula but written down as a table in a settings file, read by the core and checked by tests. Everything else is assembled from what we can already do.

The check of the lesson: every one of the 4183 buildings has a time; every building has a class; the nearest section of every house is its nearest line, to the metre; the dwellings by section add up to the dwellings of the houses closer than 100 m.

## Data for this lesson

There are no new data: we work with what has already been downloaded and calculated.

| Layer or file | Where | What it holds |
|---|---|---|
| `buildings_time_20km` | `output/buildings.gpkg` | 4183 residential buildings: `band`, `numberOfDwellings`, `distance_m`, `line_source`, `minutes_day`, `minutes_night`; EPSG:25830; from the cadastre [3] |
| `lines_btn` | `output/lines.gpkg` | 57 BTN lines in the 1 km zone, EPSG:25830 [4] |
| `lines_osm` | `output/lines.gpkg` | 132 OpenStreetMap lines in the 1 km zone, EPSG:25830 [5] |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | the OpenStreetMap extract: roads [5] |
| `road_speeds.csv`, `distance_bands.csv` | `linereach/config` | speeds by road class; distance bands |

## Building block 1. Pedestrian streets

**The decision.** The nine buildings of La Pola stand next to a pedestrian area. In OpenStreetMap such streets are marked `highway=pedestrian` [6]. Our speeds file has no such class, so the pedestrian streets are not in the graph either. A fire engine answering a call may drive into a pedestrian street; it will drive along it slowly. We add the class with a speed of 10 km/h: the speed of careful driving among people, half that of the residential zone `living_street` in the same file. We have no article of law from which this number could be taken. So in the source column we write honestly `none: our choice`, as for the classes `living_street` and `service`.

**Edit: the speeds file.** We open the file `linereach/config/road_speeds.csv` in VS Code.

*Why.* Only roads of the classes that have a speed in this file get into the road graph. For pedestrian streets to enter the graph, a line for their class is needed.

*Where.* At the very end of the file. The last line now is the class `service`. We put the cursor at its end, press **Enter** and on the new line write the line of the class `pedestrian`. We leave the other lines alone.

Before, the end of the file:

```
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

After:

```
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
pedestrian,10,pedestrian street,none: our choice
```

The new line has four values separated by commas, like all the others: the road class, the speed in km/h, what kind of road it is, and the source of the number. We save (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux). The file now has 17 classes.

**We note what was there.** To see what the new line will change, we keep the old times in a dictionary: building identifier → minutes by day.

```python
before = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_20km")[0].getFeatures()}
```

```python
len(before), sum(1 for minutes in before.values() if minutes is None)
```

```
(4183, 9)
```

4183 buildings, and nine of them have no time: `None`.

**The recalculation.** We open the building times script `scripts/08_03_building_times.py` in the console editor and run it (**Run Script**). The script reads the speeds file by itself, so the new line is already at work.

```
zone 20 km: 22898 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 296565 nodes, 584214 edges
buildings_time_20km: 4183 buildings, 4176 with a travel time, 7 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 10.9 m
  not reached: parish POLA, LA, band 5, 8 dwellings, 24 m from its node
  not reached: parish POLA, LA, band 5, 9 dwellings, 24 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 12 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 6 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 6 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 5 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 8 m from its node
saved: buildings.gpkg, layer buildings_time_20km
the project already has the layer buildings_time_20km: nothing to add
```

There are now 22,898 road segments, 701 more than before: the pedestrian streets have entered the calculation. But the houses without a road number not zero but seven. Are these the same houses or others? The script left the layer `buildings_time` with the new times in the console:

```python
after = {f["localId"]: f["minutes_day"] for f in buildings_time.getFeatures()}
```

```python
sum(1 for local_id in after if after[local_id] is None and before[local_id] is None)
```

```
0
```

Not one building was without a time both before and now. So the old nine have got a time:

```python
sorted(round(after[local_id], 1) for local_id in before if before[local_id] is None)
```

```
[8.1, 8.2, 8.3, 8.3, 8.3, 8.3, 8.3, 8.3, 8.3]
```

About eight minutes. And the seven buildings without a time are new ones. Before, they had a time, the same eight minutes:

```python
sorted(round(before[local_id], 1) for local_id in after if after[local_id] is None)
```

```
[7.9, 7.9, 7.9, 7.9, 7.9, 7.9, 8.2]
```

We have fixed nine houses and broken seven. We look at which roads these seven are tied to. The script left in the console the list `not_reached` and the roads layer of the zone, `roads`:

```python
{road["highway"] for f in not_reached for road in roads.getFeatures() if road.geometry().distance(QgsGeometry.fromPointXY(QgsPointXY(f["road_x"], f["road_y"]))) < 0.5}
```

```
{'pedestrian'}
```

The set of road classes that pass through the nodes of these seven buildings: only `pedestrian`. Together with the pedestrian streets, their nodes came into the graph. For seven buildings the nearest node became a node on a pedestrian street that no path leads to from the stations: such a piece is connected to the rest of the network by footpaths and steps, which are not in the graph and should not be.

**What this means.** The cause was not the road class. Whatever class we add, the data will always contain a piece cut off from the network. The weak point is the rule itself: "a building is joined to the nearest node of the graph". It does not ask whether that node can be reached by road.

**In short:** the class `pedestrian` is added as our choice; nine houses got a time, but seven others lost theirs: their nearest node became a cut-off piece of pedestrian street.

## Building block 2. A house goes to a node the engines can reach

We fix the rule. A building is joined to the nearest node **to which there is a path from a station**. Nodes that no path leads to are no good for tying buildings: no time can be calculated through them.

**Edit: the building times script.** The script `scripts/08_03_building_times.py` is open in the console editor.

*Why.* The script builds a points layer from the nodes of the graph, and then for each building looks for the nearest point. At the moment all the nodes go into this layer, one after another. Only those to which there is a path from a station should go in.

*Where.* In the script, one line starts with the words `# Calculate: every building joined`. We change it, and the `for` loop two lines below. Nothing else in the script is touched.

Before:

```python
# Calculate: every building joined to the nearest node of the graph in a straight line
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    feature = QgsFeature(nodes.fields())
```

After:

```python
# Calculate: every building joined in a straight line to the nearest node that a station reaches
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    if nearest_station(node, names)[0] is None:
        continue                         # no road from a station leads to this node: buildings are not joined to it
    feature = QgsFeature(nodes.fields())
```

There are two changes.

1. The first line, the comment. The end of the line, `to the nearest node of the graph in a straight line`, is replaced with `in a straight line to the nearest node that a station reaches`. A comment must say the same as the code under it does.
2. Right under the line `for node in range(graph.vertexCount()):` two new lines are inserted. The first starts with four spaces: it stands inside the loop. The second starts with eight: it stands inside the condition. The line `feature = QgsFeature(nodes.fields())` and everything below it stays as it was.

What the new lines do:

| Line | What it does |
|---|---|
| `nearest_station(node, names)` | a function of this same script: the minutes from the nearest of the stations `names` to the node, and the name of the station; `(None, None)` if there is no path |
| `[0]` | the first of the two values: the minutes |
| `is None` | there is no path |
| `continue` | go on to the next node without running the rest of the body of the loop: no point is created for this node |

Now only the nodes that at least one station reaches by day get into the layer `nodes` and into the spatial index. We save and run it (**Run Script**):

```
zone 20 km: 22898 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 296565 nodes, 584214 edges
buildings_time_20km: 4183 buildings, 4183 with a travel time, 0 that no road from a station reaches
by day: median 12.0 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 10.9 m
saved: buildings.gpkg, layer buildings_time_20km
the project already has the layer buildings_time_20km: nothing to add
```

Every one of the 4183 buildings has a time. We compare with what was there before the edits.

```python
after = {f["localId"]: f["minutes_day"] for f in buildings_time.getFeatures()}
```

```python
sum(1 for minutes in after.values() if minutes is None)
```

```
0
```

```python
sum(1 for local_id in before if before[local_id] is not None and abs(before[local_id] - after[local_id]) > 0.005)
```

```
66
```

Of the 4174 buildings that had a time before, it has changed for 66. By how much?

```python
sorted(round(after[local_id] - before[local_id], 2) for local_id in before if before[local_id] is not None and abs(before[local_id] - after[local_id]) > 0.005)
```

```
[-0.35, -0.35, -0.35, -0.35, -0.35, -0.11, -0.06, 0.03, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.05, 0.05, 0.05, 0.05, 0.05, 0.06, 0.06, 0.06, 0.07, 0.08, 0.09, 0.09, 0.09, 0.09, 0.11, 0.11, 0.12, 0.12, 0.12, 0.12, 0.12, 0.13, 0.14, 0.14, 0.15, 0.16, 0.16, 0.17, 0.17, 0.18, 0.18, 0.18, 0.19, 0.2, 0.21, 0.22, 0.23, 0.26, 0.29, 0.3, 0.31, 0.31, 0.32, 0.32, 0.35, 0.35, 0.35, 0.35, 0.35, 0.36, 0.41]
```

From −0.35 to +0.41 minutes: less than half a minute either way. The changes could only come from the pedestrian streets; there is nothing else new in the calculation. Where the time became shorter, the path was cut short through a pedestrian street. Where it became longer, the nearest node to the building is now a new node on a pedestrian street, and the engine drives the last metres to it at 10 km/h.

**What was left out of the picture.** Before, the rule itself showed the houses that could not be reached: they came as the list "no road reaches it". Now every building is tied to a reachable node, even if that node is far away. So we look at the distance from the building to its node, the field `access_m`:

```python
access = sorted(f["access_m"] for f in buildings_time.getFeatures())
```

```python
round(access[-1]), sum(1 for metres in access if metres > 100)
```

```
(351, 21)
```

21 buildings are more than 100 m from their node, and the farthest is 351 m away. These are houses away from the roads: the last hundreds of metres to them are a path or a yard, and that way is not part of our time. The time is still a lower bound, and for such houses it is lowest of all. This has to be said when we show the result.

**Edits: the assumptions.** The tying rule has changed, and the speeds file has one more class without a legal limit. Both are assumptions of the calculation, and their place is the assumptions file. We open `linereach/docs/ASSUMPTIONS.md` in VS Code. There are three edits.

**The first: section A6.**

*Why.* The section says that a building is joined to the nearest node of the graph. Now it is joined to the nearest node that a station reaches. At the same time we record what we have just measured: the median distance to the node and the number of houses more than 100 m from it.

*Where.* The section `## A6. Travel time is a lower bound`, the first paragraph, the first sentence. Only its end changes: from the words `the building joined` to the full stop.

Before:

```
the building joined in a straight line to the nearest node of the road graph (a road end or bend; in Lena the median distance is 11.0 m).
```

After:

```
the building joined in a straight line to the nearest node of the road graph that a station reaches (a road end or bend; in Lena the median distance is 10.9 m, and 21 of 4,183 buildings lie more than 100 m from their node).
```

There are three changes: after the words `road graph`, `that a station reaches` is added; the number `11.0` is replaced with `10.9`; before the closing bracket, `, and 21 of 4,183 buildings lie more than 100 m from their node` is added. We leave the other sentences of the paragraph alone. The whole paragraph after the edit:

```
Free roads, one speed per road class, no call handling or turnout time, the building joined in a straight line to the nearest node of the road graph that a station reaches (a road end or bend; in Lena the median distance is 10.9 m, and 21 of 4,183 buildings lie more than 100 m from their node). In a storm the real time is longer and some roads are closed. Only fire stations of the service responsible for the municipality are used; in Asturias these are the stations of SEPA and the municipal services of Oviedo and Gijón. Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened. Buildings that no road reaches are listed one by one, not dropped.
```

The numbers in brackets are those of our run. On other data we write our own: the median is printed by the building times script in the line `distance from the building to its node`, and the number of houses more than 100 m away we have just counted in the console.

**The second: section A7.**

*Why.* The section names the road classes that have no legal limit of their own. There were two of them; now there are three.

*Where.* The section `## A7. Road speeds are a setting`, the first paragraph, the last sentence.

Before:

```
Two classes have no legal limit of their own (`living_street`, `service`); their values are our choice and the file says so.
```

After:

```
Three classes have no legal limit of their own (`living_street`, `service`, `pedestrian`); their values are our choice and the file says so.
```

There are two changes: the word `Two` is replaced with `Three`; in the brackets after `service`, `, pedestrian` is added in backticks, like the two other classes.

**The third: the version line.**

*Why.* The version number and the date show that the document has changed, and when.

*Where.* The line under the title of the file; it starts with the word `Version`. We increase the last digit of the number by one and put today's date in the form year-month-day. We leave the text after the date alone.

Before, the start of the line, in our case:

```
Version 0.7, 2026-12-26.
```

After:

```
Version 0.8, 2026-12-27.
```

We save the file.

**In short:** a building is joined to the nearest node that a station reaches; every one of the 4183 buildings has a time; for 66 it shifted by less than half a minute; 21 buildings stand more than 100 m from their node.

## Building block 3. The urgency matrix

**Why one number.** A building has two answers: how close the line is, and how far away help is. Whoever decides where to go first with an inspection needs an order. A house 8 metres from a line and 25 minutes from a station comes before a house 80 metres away and 6 minutes away. But how do we compare a house 8 metres away and 6 minutes away with a house 40 metres away and 25 minutes away? There is no formula that answers this, in a standard or in science. It is a decision, and it is taken by whoever is responsible for the result.

Decisions like this are written down as a **decision table**: a ready answer for every combination of conditions. In the tool's specification it is called the urgency matrix: distance band × time band → a class from 1 (first) to 5 [1].

**Our table.** We already have the distance bands. We divide the time into four bands: up to 10 minutes, from 10 to 20, from 20 to 30, and 30 or more.

| Distance band | up to 10 min | 10–20 min | 20–30 min | 30 min or more |
|---|---|---|---|---|
| 1: 0–10 m | 3 | 2 | 1 | 1 |
| 2: 10–25 m | 4 | 3 | 2 | 1 |
| 3: 25–50 m | 5 | 4 | 3 | 2 |
| 4: 50–100 m | 5 | 5 | 4 | 3 |
| 5: from 100 m | 5 | 5 | 5 | 5 |

The logic is simple. The most urgent corner is close to the line and far from help: class 1. Each step towards "farther from the line" or "quicker to reach" lowers the urgency by one class; the class number does not go outside the limits of 1 to 5, so in the corners of the table the numbers repeat. The last row is special: we treat a house more than 100 m from the line as out of reach of a failure on the line, however long it takes to get there, so it is always class 5. The 100 m itself is our choice too: it is the boundary of the last distance band.

All twenty numbers are **our choice**. They are not a measurement and not a standard. So, first, the table lives in a settings file, not in the code: the user of the tool can set their own limits and their own classes without touching the program. Second, it was written down before the calculation. Third, how robust the answer is to our choices is checked separately: the tool's check rules include the "Robustness" check, a recalculation with other band limits and other speeds; it fails if fewer than ten of the twenty most urgent sections stay in the list [1].

**The urgency file.** In VS Code, in the folder `linereach`: right-click the folder `config` → **New File…**, name `urgency_matrix.csv`. We type:

```
band,from_min,to_min,urgency_class,source
1,0,10,3,our choice
1,10,20,2,our choice
1,20,30,1,our choice
1,30,,1,our choice
2,0,10,4,our choice
2,10,20,3,our choice
2,20,30,2,our choice
2,30,,1,our choice
3,0,10,5,our choice
3,10,20,4,our choice
3,20,30,3,our choice
3,30,,2,our choice
4,0,10,5,our choice
4,10,20,5,our choice
4,20,30,4,our choice
4,30,,3,our choice
5,0,,5,our choice
```

We save. The file holds the same table, only unrolled into a column: one line is one table cell.

| Column | What it holds |
|---|---|
| `band` | the number of the distance band, as in the bands file |
| `from_min`, `to_min` | the time band in minutes; the lower limit belongs to it and the upper one does not, the same rule as for the distance bands; an empty `to_min` means "or more" |
| `urgency_class` | the urgency class, from 1 to 5 |
| `source` | where the value comes from; for us it is `our choice` everywhere |

The fifth distance band has one line: from 0 minutes with no upper limit, class 5 for any time.

**Edits: the specification.** The urgency matrix is named in the tool's specification among the inputs, and there it still carries a promise: "to be defined when travel times exist". The time exists and the matrix is written down, so we replace the promise with the fact. We open `linereach/docs/SPEC.md`. There are two edits.

**The first: the table of inputs.**

*Where.* The section `## 3. Inputs`, the last row of the table; it starts with the words `| Urgency matrix`. Only the third column changes: where the input comes from.

Before:

```
| Urgency matrix | `config/urgency_matrix.csv` | defined when travel times exist |
```

After:

```
| Urgency matrix | `config/urgency_matrix.csv` | settings file; time bands and classes are our choice |
```

**The second: the version line.** The line under the title of the file, as in the assumptions: the number one higher, today's date.

Before, the start of the line, in our case:

```
Version 0.3, 2026-12-23.
```

After:

```
Version 0.4, 2026-12-27.
```

We save the file.

**In short:** urgency is a decision table in a settings file: 17 lines, and every table cell is our choice, written down before the calculation.

## Building block 4. The rule in the core, and tests

The urgency rule needs no map: a band number and minutes go in, a class comes out. So its place is the core, plain Python with tests. We need two functions: one reads the urgency file and checks it, the other answers with a class from a band and minutes.

We open the core `linereach/linereach_core.py` in VS Code. There are two edits: the comment at the top and two new functions.

**The first: the comment above the code.**

*Why.* At the top of the core it is recorded where every rule and every number comes from. Urgency must have a source too: a settings file and our choice.

*Where.* The comment is the lines starting with a hash `#` at the beginning of the file, under the `import` lines. It ends with three lines about speeds; the last of them is `# (assumption A7). Road classes are OpenStreetMap 'highway' values.` We put the cursor at the end of this line, press **Enter** and write two new lines. We do not break up the lines about speeds: the new ones come after all three.

Before, the end of the comment:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

After:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
```

Under the comment, as before, there are two empty lines and the line `@dataclass`.

**The second: two new functions.**

*Why.* `read_urgency` reads the urgency file and checks it; `urgency_class` answers with a class from a band and minutes.

*Where.* Between the functions `road_speed` and `band_for_distance`. We find the line that starts with `def band_for_distance` (search: **Cmd+F** on macOS, **Ctrl+F** on Windows and Linux). Above it there are two empty lines, and above them the last line of the function `road_speed`. We put the cursor at the beginning of the line `def band_for_distance` and insert the whole block below in front of it. We change none of the old lines.

```python
def read_urgency(path: Path) -> dict[int, list[tuple[float, float | None, int]]]:
    """Urgency matrix from config/urgency_matrix.csv, checked before use.

    Distance band -> its travel-time bands in order, each as (from_min, to_min, urgency_class).
    A time band includes its lower boundary and excludes its upper one;
    to_min is None for the last time band of a distance band.
    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_min", "to_min", "urgency_class", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        urgency = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band = to_number(row["band"], where)
            from_min = to_number(row["from_min"], where)
            to_min = to_number(row["to_min"], where)
            value = to_number(row["urgency_class"], where)
            if band is None or from_min is None or value is None:
                raise ValueError(f"{where}: band, from_min and urgency_class must be filled")
            if value not in (1, 2, 3, 4, 5):
                raise ValueError(f"{where}: urgency_class must be a whole number from 1 to 5")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            times = urgency.setdefault(int(band), [])
            expected = times[-1][1] if times else 0
            if from_min != expected:
                raise ValueError(f"{where}: the time band starts at {from_min} min, expected {expected}")
            if to_min is not None and to_min <= from_min:
                raise ValueError(f"{where}: to_min must be greater than from_min")
            times.append((from_min, to_min, int(value)))
    if not urgency:
        raise ValueError(f"{path.name}: no rows")
    for band, times in urgency.items():
        if times[-1][1] is not None:
            raise ValueError(f"{path.name}, band {band}: the last time band must have no upper boundary")
    return urgency


def urgency_class(band: int | None, minutes: float | None,
                  urgency: dict[int, list[tuple[float, float | None, int]]]) -> int | None:
    """Urgency class of a building, 1 (first) to 5, from its distance band and its travel time in minutes.

    None if the matrix has no such distance band. A building that no road reaches
    (minutes is None) is placed in the last, slowest time band of its distance band.
    """
    times = urgency.get(band)
    if times is None:
        return None
    if minutes is None:
        return times[-1][2]
    for from_min, to_min, value in times:
        if from_min <= minutes and (to_min is None or minutes < to_min):
            return value
    return None                           # negative minutes: check the travel time
```

We check by eye what we have. The order of the functions in this place of the file is now: `road_speed`, `read_urgency`, `urgency_class`, `band_for_distance`. Between neighbouring functions there are exactly two empty lines. The `def` line of each function starts at the left edge, with no spaces. We save.

**`read_urgency`** is built like `read_bands` and `read_speeds`: it reads the file line by line, checks each line and stops with a clear message if a line breaks the rules. What is new in it is the shape of the answer and the check of the joins.

| Line | What it does |
|---|---|
| `-> dict[int, list[tuple[float, float \| None, int]]]` | a hint: the function gives back a dictionary; the key is the number of the distance band; the value is a list of triples "from, to, class"; "to" can be `None` |
| `value not in (1, 2, 3, 4, 5)` | a class is only a whole number from 1 to 5; a file with `2.5` or `7` will not pass |
| `times = urgency.setdefault(int(band), [])` | the list of time bands of this distance band; if it is not in the dictionary yet, `setdefault` puts an empty list there and gives it back |
| `expected = times[-1][1] if times else 0` | where the next time band must start: at the upper limit of the previous one (`times[-1]` is the last triple, `[1]` is its "to"); the first one starts at zero |
| `if from_min != expected: raise` | joins without gaps or overlaps: every band starts where the previous one ended. It also catches a line after "or more": there `expected` is `None` |
| `times.append((from_min, to_min, int(value)))` | the triple goes to the end of the list |
| the last loop | for every distance band, the last time band has no upper limit; otherwise there would be no class for a long time |

The notation `X if condition else Y` is a fork in one line: if the condition holds, the value is `X`, otherwise `Y`. An empty list in a condition counts as "no".

**`urgency_class`** is short. It takes from the dictionary the list of triples of its distance band; if the matrix has no such band, `None`. If there are no minutes (the building cannot be reached), it gives the class of the last, slowest time band: a house without a road cannot turn out to be "less urgent" than a house with a long road. In Lena, after our edit, every building has a time, but the rule is written for any data: at night no round-the-clock station may reach the node of a building, and then there are no night minutes. Otherwise the function goes through the triples and gives the class of the one whose band the minutes fall into. The notation `for from_min, to_min, value in times` unpacks each triple straight into three names.

**Tests.** We open `linereach/tests/test_core.py`. There are three edits.

**The first: the test of the speeds file.**

*Why.* The test checks that the speeds file has 16 classes. We have added a seventeenth, and the old test must now fail. We change the number and at the same time check the speed of the new class.

*Where.* The class `TestTableAndTime`, the function `test_speeds_file`. In it we replace one number and add one line at the end.

Before:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 16)
        self.assertEqual(speeds["residential"], 50)
```

After:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 17)
        self.assertEqual(speeds["residential"], 50)
        self.assertEqual(speeds["pedestrian"], 10)
```

There are two changes: `16` is replaced with `17`; after the line with `residential`, a line with `pedestrian` is added. The new line starts with eight spaces, like the lines above it. The function should end up with five lines, as in the "After" block; there is one line with `len(speeds)`.

**The second: reading the urgency file.**

*Why.* The urgency tests need the matrix. We read it once at the top of the file, like the bands.

*Where.* The top of the file, right under the line that starts with `bands = core.read_bands`.

Before:

```python
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
```

After:

```python
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

Under these two lines there remain two empty lines and the first test class.

**The third: a new test class.**

*Why.* Every rule of the core has a test: a case worked out by hand, and the answer of the function.

*Where.* At the end of the file, before the line `if __name__ == "__main__":`. We put the cursor at the beginning of that line and insert the block below in front of it. After the block there are two empty lines before the line `if __name__`.

```python
class TestUrgency(unittest.TestCase):

    def test_urgency_file(self):
        self.assertEqual(sorted(urgency), [1, 2, 3, 4, 5])
        self.assertEqual(urgency[1], [(0, 10, 3), (10, 20, 2), (20, 30, 1), (30, None, 1)])

    def test_urgency_class(self):
        cases = [(1, 5.0), (1, 10.0), (1, 45.0), (2, 9.99), (4, 25.0), (5, 60.0), (1, None), (6, 5.0)]
        expected = [3, 2, 1, 4, 4, 5, 1, None]   # a time band includes its lower boundary only; no road: the slowest band
        self.assertEqual([core.urgency_class(b, m, urgency) for b, m in cases], expected)
```

The expected answers come from the table, by hand. The first distance band and 5 minutes: class 3. Exactly 10 minutes is already the second time band, class 2: the lower limit belongs to the band. 45 minutes is "30 or more", class 1. The second band and 9.99 minutes is still "up to 10", class 4. The fourth band and 25 minutes: class 4. The fifth is always 5. The first band without a road gets the class of the slowest time, 1. There is no sixth distance band in the matrix: `None`.

We save and run the tests in the VS Code terminal, from the folder `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_road_speed (test_core.TestTableAndTime.test_road_speed) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_speeds_file (test_core.TestTableAndTime.test_speeds_file) ... ok
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.001s

OK
```

Fourteen tests, all passed. The path in the command is to the Python of QGIS on macOS. On Windows and Linux the tests are run with the Python that QGIS is installed with; we have not checked this on our computer.

**In short:** `read_urgency` reads and checks the urgency file, and `urgency_class` answers with a class from a band and minutes; two new tests, 14 in all.

## Building block 5. The class of one house

The core has changed. **We restart QGIS** and open the project `linereach_lena.qgz`: Python remembers the core as it was loaded before the edits. After a restart the console is empty, so we start with the project and the tool folder:

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

`sys.path` is the list of folders where Python looks for modules; we add the tool folder to it.

```python
import linereach_core as core
```

```python
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

The file has been read and accepted. What is inside?

```python
urgency[1]
```

```
[(0.0, 10.0, 3), (10.0, 20.0, 2), (20.0, 30.0, 1), (30.0, None, 1)]
```

The first distance band: four triples "from, to, class", the last without an upper limit.

```python
urgency[5]
```

```
[(0.0, None, 5)]
```

The fifth: one triple for any time.

Now the rule. A house in the first distance band, 25 minutes away:

```python
core.urgency_class(1, 25.0, urgency)
```

```
1
```

And three cases at the limits: exactly 10 minutes in the first band; 40 minutes in the fifth; the second band without a road.

```python
core.urgency_class(1, 10.0, urgency), core.urgency_class(5, 40.0, urgency), core.urgency_class(2, None, urgency)
```

```
(2, 5, 1)
```

All as in the table. Now a real house: the first building of the building times layer:

```python
buildings = project.mapLayersByName("buildings_time_20km")[0]
```

```python
building = next(buildings.getFeatures())
```

```python
building["band"], round(building["minutes_night"], 1)
```

```
(2, 18.8)
```

`next` takes the first object from a loop over the features of the layer. This building is in the second distance band and 18.8 minutes away. In the table this is row 2, column "10–20 min": class 3.

```python
core.urgency_class(building["band"], building["minutes_night"], urgency)
```

```
3
```

**Why the night time.** A building has two times: by day from any station of the responsible service, at night only from the round-the-clock ones. The night time cannot be shorter than the day time. We calculate the urgency class from the night time, the worst case: a failure does not choose the time of day. In Lena both times coincide, because all three stations in the zone are staffed round the clock; in a municipality where the nearest station works only by day, the difference will be noticeable.

**In short:** the class of a building is the answer of `core.urgency_class(band, night minutes, matrix)`.

## Building block 6. Line sections

**Why sections.** For a network company a building does not work as a unit: a crew goes not to a house but to a line. A whole line does not work either: the layer `lines_btn` has 57 lines with 221.8 km, almost four kilometres each on average, and the number of dwellings along a whole line does not say where to go. A unit between the two is needed: a piece of line of such a length that it can be inspected in one trip, and that "this section has so many dwellings" is a useful answer. We take sections of 500 m. This is our choice, and in the script it will be one setting.

**Cutting.** Lines are cut into pieces of a given length by the QGIS algorithm `native:splitlinesbylength`: a line layer and a length in the units of its coordinate system, metres for us, go in. We try it on the BTN lines:

```python
lines_btn = project.mapLayersByName("lines_btn")[0]
```

```python
pieces = processing.run("native:splitlinesbylength", {"INPUT": lines_btn, "LENGTH": 500, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_btn.featureCount(), pieces.featureCount()
```

```
(57, 476)
```

The 57 lines gave 476 sections. Does the cutting lose nothing and add nothing? We add up the lengths:

```python
round(sum(piece.geometry().length() for piece in pieces.getFeatures()) / 1000, 1), round(max(piece.geometry().length() for piece in pieces.getFeatures()), 1)
```

```
(221.8, 500.0)
```

221.8 km, the same as the BTN lines in the zone, and the longest section is exactly 500 m. The last piece of each line is shorter: whatever was left over.

**One house to its section.** The nearest section is found by the function `nearest_line` from the QGIS layer module: it needs a spatial index that stores the geometries, and the geometry of the building; it answers with the distance and the number of the feature.

```python
import linereach_qgis
```

```python
index = QgsSpatialIndex(pieces.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

We take the first building of the second band whose nearest line comes from the BTN map:

```python
near = next(f for f in buildings.getFeatures() if f["band"] == 2 and f["line_source"] == "BTN")
```

```python
distance, piece_id = linereach_qgis.nearest_line(index, near.geometry())
```

```python
round(distance, 2), near["distance_m"]
```

```
(24.27, 24.27)
```

The distance to the nearest section equals the distance to the nearest line recorded for the building. That is how it should be: the sections are the same line, only cut up. This is a ready-made check, and the script will make it for every house.

```python
round(pieces.getFeature(piece_id).geometry().length(), 1)
```

```
138.5
```

This house's section is the tail of a line, 138.5 m long.

**What a section gets.** To a section we join the houses that stand closer to the line than the start of the last distance band, that is, closer than 100 m: farther away, a failure on the line does not touch a house. Each house goes to exactly one section, the nearest. The section gets four numbers: how many buildings it has, how many dwellings they hold, the longest travel time among them and the most urgent class among them.

**The counter of a section, on three invented houses.** The script will gather the four numbers of a section in a list of four places: buildings, dwellings, the longest time, the most urgent class. We look at how such a list grows on three invented houses of one section. Each house has three numbers: dwellings, minutes and class. Before the first house the counter holds zero buildings, zero dwellings, no time, and class 5, the least urgent: any house can only improve it.

```python
group = [0, 0, None, 5]
```

```python
for dwellings, minutes, urgency_class in [(1, 12.5, 4), (3, 14.0, 3), (1, 9.0, 5)]:
    group[0] += 1
    group[1] += dwellings
    if group[2] is None or minutes > group[2]:
        group[2] = minutes
    group[3] = min(group[3], urgency_class)

```

After the last line of the loop we press **Enter** once more, on an empty line.

```python
group
```

```
[3, 5, 14.0, 3]
```

Three houses, five dwellings, the longest time 14 minutes, the most urgent class 3.

| Line | What it does |
|---|---|
| `for dwellings, minutes, urgency_class in [...]` | a loop over three houses; the triple of each house is unpacked straight into three names |
| `group[0] += 1` | one more building |
| `group[1] += dwellings` | and its dwellings |
| `if group[2] is None or minutes > group[2]:` | there is no time in the counter yet, or this house's time is longer: then we write it down |
| `group[3] = min(group[3], urgency_class)` | the most urgent class is the smallest number |

In the script every section with houses will have such a counter, and they will be kept in a dictionary "section number → counter".

The counter then has to be written into four fields of the section. A layer accepts values as a dictionary "field number → value". Such a dictionary is built by the pair `zip` and `dict`. Suppose the numbers of the four fields are 3, 4, 5 and 6:

```python
dict(zip([3, 4, 5, 6], group))
```

```
{3: 3, 4: 5, 5: 14.0, 6: 3}
```

`zip` joins two lists in order: the first number with the first value, the second with the second. `dict` makes a dictionary out of these pairs. We wrote the time in the building times script in the same way.

**The fields of a section: three formulas.** A section must have fields of its own: which map it comes from, its number and its length. We have added empty fields with the algorithm `native:fieldcalculator` and the formula `NULL`. A formula can also calculate. It is written in the QGIS expression language, the same as in the field calculator in the program window. We try three formulas in a row on the BTN sections; the result of each step is the input of the next.

```python
trial = processing.run("native:fieldcalculator", {"INPUT": pieces, "FIELD_NAME": "line_source", "FIELD_TYPE": 2, "FIELD_LENGTH": 3, "FIELD_PRECISION": 0, "FORMULA": "'BTN'", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
trial = processing.run("native:fieldcalculator", {"INPUT": trial, "FIELD_NAME": "section", "FIELD_TYPE": 1, "FIELD_LENGTH": 6, "FIELD_PRECISION": 0, "FORMULA": "$id", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
trial = processing.run("native:fieldcalculator", {"INPUT": trial, "FIELD_NAME": "length_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 8, "FIELD_PRECISION": 1, "FORMULA": "length($geometry)", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
piece = next(trial.getFeatures())
```

```python
piece["line_source"], piece["section"], round(piece["length_m"], 1)
```

```
('BTN', 1, 492.7)
```

The first section of the layer has the map `BTN`, the number 1 and a length of 492.7 m.

| What is in the call | What it means |
|---|---|
| `"FIELD_TYPE": 2` | the type of the field is text; `1` is a whole number, `0` a number with a fractional part |
| `"FIELD_LENGTH"`, `"FIELD_PRECISION"` | how many digits the field has in all, and how many of them after the decimal point |
| `"FORMULA": "'BTN'"` | text in the expression language is written in single quotes; the double quotes outside are Python's quotes |
| `"FORMULA": "$id"` | the number of the feature in the layer |
| `"FORMULA": "length($geometry)"` | the length of the feature's geometry on the plane, in units of the coordinate system; metres for us |

**Two maps into one layer.** The OpenStreetMap lines are cut in the same way. The two layers of sections are merged into one by the algorithm `native:mergevectorlayers`:

```python
lines_osm = project.mapLayersByName("lines_osm")[0]
```

```python
pieces_osm = processing.run("native:splitlinesbylength", {"INPUT": lines_osm, "LENGTH": 500, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
both = processing.run("native:mergevectorlayers", {"LAYERS": [pieces, pieces_osm], "CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces.featureCount(), pieces_osm.featureCount(), both.featureCount()
```

```
(476, 535, 1011)
```

476 BTN sections and 535 OpenStreetMap sections, 1011 together.

```python
len(both.fields())
```

```
25
```

The merged layer has 25 fields: the fields of both maps and the service fields of the merge. A section needs none of them. So in the script each map will get the field `line_source` before the merge, and after the merge the algorithm `native:retainfields` will keep only that one of all the fields.

**One caveat.** The tool reads two maps, and one and the same real line is often drawn on both. So there are more sections than real pieces of line: a BTN section and an OpenStreetMap section can lie side by side. A house is still not counted twice: it is joined to one, the nearest. Which map a section comes from is recorded in the field `line_source`.

**In short:** the lines are cut into sections of 500 m; a house closer than 100 m is joined to its nearest section; the distance to the section must coincide with the distance to the line; the four numbers of a section are gathered in a counter; the fields of a section are calculated by the field calculator; the two maps are merged into one layer.

## Building block 7. The urgency script

We have already done by hand everything the script is made of: the class of one house, cutting the lines, the nearest section, the counter of a section, the fields of a section, merging the two maps. The script does the same for all the houses and all the sections, and adds checks. It is long, so we write it in seven parts, from top to bottom, and take each part apart right away. We run it once, at the end: each part relies on the ones before it.

The lines of the script are familiar to us from the earlier scripts of the folder `scripts`. There is one new Python word in it: `any`. We try it in the console:

```python
any(value is None for value in [3, None, 5]), any(value is None for value in [3, 4, 5])
```

```
(True, False)
```

`any` answers the question "is there at least one": `True` if the condition holds for at least one value. The first list has a `None`, the second does not.

We create the file `09_01_urgency.py` in VS Code, in the folder `linereach_lena/scripts`. We type the parts into it one below the other, with one empty line between parts.

### Part 1. Header, settings, data

```python
# Urgency class of every residential building, and the line sections with the buildings near them.
# The class comes from the urgency matrix of the tool: distance band x travel-time band (the night time,
# the longer of the two). The lines of BTN and OpenStreetMap are cut into sections; every building closer
# to a line than the last distance band is joined to its nearest section; every section gets its buildings,
# its dwellings, the longest travel time among them and the most urgent class.
# Saved to output/buildings.gpkg (layer buildings_urgency) and output/sections.gpkg (layer line_sections).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers buildings_time_20km, lines_btn and lines_osm in the project.
# Data: BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

import sys
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

# Take the data
section_m = 500                          # length of a line section, metres: our choice
min_buildings = 5                        # fewer residential buildings than this: the numbers are not printed
target_crs = "EPSG:25830"

project = QgsProject.instance()
home = Path(project.homePath())
tool_folder = home.parent / "linereach"
if str(tool_folder) not in sys.path:
    sys.path.append(str(tool_folder))
import linereach_qgis

bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
buildings_file = home / "output" / "buildings.gpkg"
sections_file = home / "output" / "sections.gpkg"
```

The comment at the top answers four questions: what the script calculates, where it saves, how to run it, and whose data it uses.

| Line | What it does |
|---|---|
| `import processing` | the QGIS algorithms: cutting, the field calculator, merging, writing to a file |
| `import linereach_core as core` | the core; the folder `scripts` holds a file, the pointer to the core, that points to the core in the tool folder, so this `import` works at once |
| `section_m = 500` | the length of a section in metres: our choice |
| `min_buildings = 5` | the small-numbers threshold from the specification: numbers that stand for fewer than five residential buildings are not printed |
| `home = Path(project.homePath())` | the workspace `linereach_lena` |
| `tool_folder = home.parent / "linereach"` | the tool folder: it lies next to the workspace |
| `if str(tool_folder) not in sys.path:` and the line under it | we add the tool folder to the list where Python looks for modules, if it is not there yet |
| `import linereach_qgis` | the QGIS layer module lies in the tool folder; Python can find it only after the previous line, which is why this `import` does not stand at the top of the file |
| `bands = core.read_bands(...)`, `urgency = core.read_urgency(...)` | the distance bands and the urgency matrix; the core checks both files as it reads them |
| `buildings_file`, `sections_file` | the two output files |

On other data three settings change in this part: the length of a section, the threshold and the coordinate system.

### Part 2. We check the input

```python
# Check the input
layers = {}
for name in ["buildings_time_20km", "lines_btn", "lines_osm"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["buildings_time_20km"]
if sorted(urgency) != [band.band for band in bands]:
    raise ValueError(f"the urgency matrix has the distance bands {sorted(urgency)}, the bands file {[band.band for band in bands]}")
last_band = bands[-1].band               # beyond its lower boundary a building is not near a line
```

The script needs three layers of the project: the buildings with times and the lines of the two maps.

| Line | What it does |
|---|---|
| `found = project.mapLayersByName(name)` | the list of the project's layers with this name |
| `if not found: raise ValueError(...)` | there is no layer: a stop with a message about what to do |
| `if found[0].crs().authid() != target_crs: raise ...` | the layer is not in the right coordinate system: a stop; all three layers must be in one coordinate system with metres, for us `EPSG:25830` |
| `layers[name] = found[0]` | a dictionary "name → layer" |
| `sorted(urgency)` | the numbers of the distance bands from the matrix, in order: a loop over a dictionary gives its keys |
| `[band.band for band in bands]` | the numbers of the bands from the bands file |
| `if sorted(urgency) != [...]: raise ...` | the matrix and the bands file must talk about the same bands, otherwise some house would find no class |
| `last_band = bands[-1].band` | the number of the last band, 5 for us; a house in it is "not near a line" |

On other data the names of the three layers change here.

### Part 3. We cut the lines into sections

```python
# Calculate: the lines cut into sections
parts = []
for name, source in [("lines_btn", "BTN"), ("lines_osm", "OSM")]:
    pieces = processing.run("native:splitlinesbylength", {
        "INPUT": layers[name], "LENGTH": section_m, "OUTPUT": "memory:"})["OUTPUT"]
    pieces = processing.run("native:fieldcalculator", {
        "INPUT": pieces, "FIELD_NAME": "line_source", "FIELD_TYPE": 2,          # 2: text
        "FIELD_LENGTH": 3, "FIELD_PRECISION": 0, "FORMULA": f"'{source}'", "OUTPUT": "memory:"})["OUTPUT"]
    parts.append(pieces)
sections = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
sections = processing.run("native:retainfields", {"INPUT": sections, "FIELDS": ["line_source"], "OUTPUT": "memory:"})["OUTPUT"]
new_fields = [("section", 1, 6, 0, "$id"), ("length_m", 0, 8, 1, "length($geometry)"), ("buildings", 1, 6, 0, "0"),
              ("dwellings", 1, 6, 0, "0"), ("longest_min", 0, 8, 2, "NULL"), ("urgency", 1, 1, 0, "NULL")]
for name, field_type, length, precision, formula in new_fields:      # type 0: decimal number, 1: whole number
    sections = processing.run("native:fieldcalculator", {
        "INPUT": sections, "FIELD_NAME": name, "FIELD_TYPE": field_type, "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision, "FORMULA": formula, "OUTPUT": "memory:"})["OUTPUT"]
sections.setName("line_sections")
```

What we tried in the console now runs for both maps.

1. A loop over the two maps. Each is cut by `native:splitlinesbylength`, then the field calculator writes the name of the map into the field `line_source`, and the layer of sections goes into the list `parts`. The notation `f"'{source}'"` puts the name of the map inside single quotes: the result is the formula `'BTN'` or `'OSM'`.
2. `native:mergevectorlayers` merges the layers of the list `parts` into one.
3. `native:retainfields` keeps one field in it: `line_source`.
4. The list `new_fields` describes six new fields of a section. Each field is five values: the name, the type, the length, the number of digits after the decimal point, the formula. The loop unpacks the five into five names and calls the field calculator once for each field.
5. `sections.setName("line_sections")` gives the layer its name.

The six fields of a section:

| Field | Type | Formula | What it holds |
|---|---|---|---|
| `section` | whole | `$id` | the number of the section |
| `length_m` | decimal, one digit | `length($geometry)` | the length of the section, m |
| `buildings` | whole | `0` | the number of houses next to the section; zero for now |
| `dwellings` | whole | `0` | the number of dwellings in them; zero for now |
| `longest_min` | decimal, two digits | `NULL` | the longest travel time among these houses; empty for now |
| `urgency` | whole | `NULL` | the most urgent class among them; empty for now |

For the houses and the dwellings the starting value is zero, while for the time and the class it is empty, and these are different things. A section without houses honestly has zero houses and zero dwellings. But it has no time and no class at all: zero minutes or class 0 would be untrue.

On other data the names of the line layers and the names of the maps in the first line of the loop change here. If there is one map, one pair remains in the list.

### Part 4. The class of every house, and the counters of the sections

```python
# Calculate: the class of every building, and its section if it is near a line
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index = QgsSpatialIndex(sections.getFeatures(), flags=flags)
section_of_id = {section.id(): section["section"] for section in sections.getFeatures()}
building_values = {}                     # localId -> (urgency class, section or None)
groups = {}                              # section -> [buildings, dwellings, longest minutes, most urgent class]
largest_difference = 0
for building in buildings.getFeatures():
    urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)
    section = None
    if building["band"] < last_band:
        distance, section_id = linereach_qgis.nearest_line(index, building.geometry())
        largest_difference = max(largest_difference, abs(distance - building["distance_m"]))
        section = section_of_id[section_id]
        group = groups.setdefault(section, [0, 0, None, 5])
        group[0] += 1
        group[1] += building["numberOfDwellings"]
        if building["minutes_night"] is not None and (group[2] is None or building["minutes_night"] > group[2]):
            group[2] = building["minutes_night"]
        group[3] = min(group[3], urgency_class)
    building_values[building["localId"]] = (urgency_class, section)
```

This is the middle of the script: one pass over all the buildings.

First three preparations. `index` is a spatial index of the sections that stores their geometries. `section_of_id` is a dictionary "number of the feature in the layer → number of the section from the field `section`": the index answers with the number of the feature, and we need the number of the section. `building_values` and `groups` are two empty dictionaries for the results: the class and the section of each house go into the first, the counters of the sections into the second.

Then the loop. For each building:

| Line | What it does |
|---|---|
| `urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)` | the class of the building by the core rule, from the night time |
| `section = None` | the building has no section yet |
| `if building["band"] < last_band:` | the building is closer than 100 m to a line: only such buildings are joined to sections |
| `distance, section_id = linereach_qgis.nearest_line(index, building.geometry())` | the distance to the nearest section and the number of its feature |
| `largest_difference = max(largest_difference, abs(distance - building["distance_m"]))` | the same check we made for one house: how much the distance to the section differs from the recorded distance to the line; we keep the largest difference |
| `section = section_of_id[section_id]` | the number of the section |
| `group = groups.setdefault(section, [0, 0, None, 5])` | the counter of this section; if it is not in the dictionary yet, `setdefault` first puts an empty counter there |
| four lines with `group[...]` | the same counter as on the three invented houses |
| `building["minutes_night"] is not None and (...)` | a building may have no night time; such a building does not change the time of the section |
| `building_values[building["localId"]] = (urgency_class, section)` | the class and the section of the building go into the dictionary under its identifier; for distant buildings the section is `None` |

On other data nothing changes in this part.

### Part 5. We write the numbers into the layers

```python
positions = [sections.fields().indexOf(name) for name in ["buildings", "dwellings", "longest_min", "urgency"]]
sections.dataProvider().changeAttributeValues(
    {section.id(): dict(zip(positions, groups[section["section"]])) for section in sections.getFeatures() if section["section"] in groups})

buildings_urgency = buildings
for name in ["urgency", "section"]:
    buildings_urgency = processing.run("native:fieldcalculator", {
        "INPUT": buildings_urgency, "FIELD_NAME": name, "FIELD_TYPE": 1, "FIELD_LENGTH": 6,   # 1: whole number
        "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
buildings_urgency.setName("buildings_urgency")
positions = [buildings_urgency.fields().indexOf(name) for name in ["urgency", "section"]]
buildings_urgency.dataProvider().changeAttributeValues(
    {feature.id(): dict(zip(positions, building_values[feature["localId"]])) for feature in buildings_urgency.getFeatures()})
```

What we calculated is in two dictionaries. Now we carry it over into the layers.

**The sections.** `positions` holds the numbers of the four fields of the sections layer. `changeAttributeValues` takes a dictionary "feature number → {field number: value}" and writes everything in one call. This dictionary is built for the sections that have a counter in `groups`; `dict(zip(positions, ...))` lays out the four numbers of the counter over the four fields. Sections without houses keep their starting values: zero, zero, empty, empty.

**The buildings.** We start from the building times layer. The field calculator adds an empty whole-number field to it twice: `urgency` and `section`. Each call gives back a new layer in memory; the original layer of the project does not change. Then the layer gets the name `buildings_urgency`, and in the same way (`positions`, `dict(zip(...))`, `changeAttributeValues`) the class and the section of each building from the dictionary `building_values` are written into its two fields.

On other data nothing changes in this part.

### Part 6. We check the result and print the totals

```python
# Check the result
if any(value[0] is None for value in building_values.values()):
    raise ValueError("a building has no urgency class: check its band and the urgency matrix")
if largest_difference > 0.006:           # distance_m is stored to the centimetre
    raise ValueError(f"the nearest section is {largest_difference:.3f} m off the stored distance to the nearest line")
near = [feature for feature in buildings_urgency.getFeatures() if feature["section"] is not None]
in_sections = sum(section["dwellings"] for section in sections.getFeatures())
if in_sections != sum(feature["numberOfDwellings"] for feature in near):
    raise ValueError("the dwellings of the sections do not add up to the dwellings of the buildings near a line")

by_class = {}                            # class -> [buildings, dwellings]
for feature in buildings_urgency.getFeatures():
    row = by_class.setdefault(feature["urgency"], [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]
classes = sorted(by_class)
hidden = core.cells_to_hide({("all", urgency_class): by_class[urgency_class] for urgency_class in classes}, ["all"], classes, min_buildings)
print(f"buildings_urgency: {buildings_urgency.featureCount()} buildings; near a line (band below {last_band}): {len(near)}")
for urgency_class in classes:
    if ("all", urgency_class) in hidden:
        print(f"  class {urgency_class}: not shown (fewer than {min_buildings} buildings, or found by subtraction)")
    else:
        print(f"  class {urgency_class}: {by_class[urgency_class][0]} buildings, {by_class[urgency_class][1]} dwellings")
with_buildings = [section for section in sections.getFeatures() if section["buildings"] > 0]
km = {source: sum(section["length_m"] for section in sections.getFeatures() if section["line_source"] == source) / 1000 for source in ["BTN", "OSM"]}
print(f"line_sections: {sections.featureCount()} sections of at most {section_m} m; BTN {km['BTN']:.1f} km, OSM {km['OSM']:.1f} km; "
      f"with buildings near them: {len(with_buildings)}")
for urgency_class in sorted({section["urgency"] for section in with_buildings}):
    if ("all", urgency_class) in hidden:
        print(f"  class {urgency_class}: not shown, as for the buildings")
        continue
    chosen = [section for section in with_buildings if section["urgency"] == urgency_class]
    print(f"  class {urgency_class}: {len(chosen)} sections, {sum(section['length_m'] for section in chosen) / 1000:.1f} km")
print(f"check: the nearest section is the nearest line for all {len(near)} buildings (largest difference {largest_difference:.3f} m); "
      f"dwellings in the sections: {in_sections}")
```

First three checks. Each one stops the script with a clear message, and the saving is never reached.

| Check | What it catches |
|---|---|
| `if any(value[0] is None for value in building_values.values()):` | at least one building has no class |
| `if largest_difference > 0.006:` | the nearest section turned out not to be the line to which the distance is recorded; the field `distance_m` is stored to the centimetre, so we allow a difference of up to 0.006 m |
| `if in_sections != sum(...)` | the dwellings handed out to the sections do not agree with the dwellings of the buildings closer than 100 m: a house has been lost or counted twice |

Then the totals by class. The loop gathers in the dictionary `by_class` the number of buildings and dwellings of each class, with the same `setdefault` technique as the counters of the sections. Before printing, the totals go through the small-numbers rule:

| Line | What it does |
|---|---|
| `{("all", urgency_class): by_class[urgency_class] for urgency_class in classes}` | the table for the rule: one row `all`, and the columns are the classes; a table cell holds the number of buildings and dwellings |
| `hidden = core.cells_to_hide(..., ["all"], classes, min_buildings)` | the core function answers which table cells must not be printed |
| `if ("all", urgency_class) in hidden:` | the class is hidden: instead of numbers we print that it is not shown |

Then the totals by section: how many sections in all, how many kilometres each map has, how many sections have houses, and by class, the number of sections and their length. A class hidden for the buildings is not printed for the sections either: `continue` moves on to the next class.

| Line | What it does |
|---|---|
| `with_buildings = [section for section in sections.getFeatures() if section["buildings"] > 0]` | the sections that have houses |
| `km = {source: sum(...) / 1000 for source in ["BTN", "OSM"]}` | a dictionary "map → kilometres of its sections" |
| `sorted({section["urgency"] for section in with_buildings})` | the classes found among the sections, in order and without repeats |
| `{...:.1f}`, `{...:.3f}` | a number with one digit after the decimal point; with three |

The last printed line gives the result of two checks: the largest difference in distance and the sum of the dwellings by section.

On other data nothing changes in this part.

### Part 7. We save

```python
# Save
for layer, file in [(buildings_urgency, buildings_file), (sections, sections_file)]:
    processing.run("native:package", {"LAYERS": [layer], "OUTPUT": str(file), "OVERWRITE": False})
    print(f"saved: {file.name}, layer {layer.name()}")
    if project.mapLayersByName(layer.name()):
        print(f"the project already has the layer {layer.name()}: nothing to add")
    else:
        saved_layer = QgsVectorLayer(f"{file}|layername={layer.name()}", layer.name(), "ogr")
        if not saved_layer.isValid():
            raise ValueError(f"the layer {layer.name()} did not open from {file.name}")
        project.addMapLayer(saved_layer)
        print(f"added to the project: {layer.name()}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

The loop goes over two pairs "layer, file": the building urgency layer into the buildings file, the sections layer into the sections file.

| Line | What it does |
|---|---|
| `processing.run("native:package", {..., "OVERWRITE": False})` | writes the layer into a GeoPackage file; `False` means "do not wipe the file": the other layers in it stay, and a layer with the same name is replaced |
| `if project.mapLayersByName(layer.name()):` | the project already has a layer with this name: there is nothing to add |
| `saved_layer = QgsVectorLayer(f"{file}\|layername={layer.name()}", layer.name(), "ogr")` | otherwise we open the layer from the file |
| `if not saved_layer.isValid(): raise ...` | it did not open: a stop |
| `project.addMapLayer(saved_layer)` | we add it to the project |

We save the file (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux). The file should have 153 lines. We open it in the Python console editor and run it (**Run Script**):

```
buildings_urgency: 4183 buildings; near a line (band below 5): 1573
  class 1: not shown (fewer than 5 buildings, or found by subtraction)
  class 2: not shown (fewer than 5 buildings, or found by subtraction)
  class 3: 184 buildings, 284 dwellings
  class 4: 504 buildings, 584 dwellings
  class 5: 3456 buildings, 7287 dwellings
line_sections: 1011 sections of at most 500 m; BTN 221.8 km, OSM 231.0 km; with buildings near them: 219
  class 1: not shown, as for the buildings
  class 2: not shown, as for the buildings
  class 3: 59 sections, 24.8 km
  class 4: 68 sections, 31.0 km
  class 5: 69 sections, 32.1 km
check: the nearest section is the nearest line for all 1573 buildings (largest difference 0.005 m); dwellings in the sections: 2310
saved: buildings.gpkg, layer buildings_urgency
added to the project: buildings_urgency, 4183 features, EPSG:25830
saved: sections.gpkg, layer line_sections
added to the project: line_sections, 1011 features, EPSG:25830
```

We read it in order.

**The buildings.** All 4183 have a class. 1573 buildings stand closer than 100 m to a line. The third class has 184 buildings and 284 dwellings, the fourth 504 and 584. The fifth has 3456 buildings: these are all the houses more than 100 m away, and those of the near ones that are not far to drive to.

**Two lines are hidden.** One of the first two classes has fewer than five buildings, and by the rule of the specification such a number is not printed [1]. But if only that one is hidden, it can be found by subtraction: the total is 4183, and the other classes are printed. So the core rule also hid the neighbouring class, the smallest of the shown ones. This is done by the core function `cells_to_hide`: it receives a table "table cell → number of buildings and dwellings", the names of the rows and columns, and the threshold, and gives back the set of table cells that must not be printed. Here the table has one row, `all`.

**The sections.** The lines of the two maps are cut into 1011 sections. The lengths agree with the lengths of the lines in the zone: 221.8 km of BTN and 231.0 km of OpenStreetMap. 219 sections have houses. The script does not print the sections of the same two classes separately either: the class of a section is the class of its most urgent house, and a line "one section of the first class" would tell about the same few buildings.

**The check in the script.** For all 1573 houses the distance to the nearest section coincided with the recorded distance to the nearest line; the largest difference is 0.005 m, which is the rounding of the field to the centimetre. The sections hold 2310 dwellings.

We save the project: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux.

**In short:** the urgency script gives every building a class, cuts the lines into sections, joins the near houses to the sections and prints only the numbers that may be shown.

## Checking the result a second way

**The class, by a direct condition.** By the table, the third class is four table cells: the first distance band and less than 10 minutes; the second and from 10 to 20; the third and from 20 to 30; the fourth and 30 minutes or more. We count such buildings without the matrix and without the core, with one condition:

```python
result = project.mapLayersByName("buildings_urgency")[0]
```

```python
sum(1 for f in result.getFeatures() if (f["band"] == 1 and f["minutes_night"] < 10) or (f["band"] == 2 and 10 <= f["minutes_night"] < 20) or (f["band"] == 3 and 20 <= f["minutes_night"] < 30) or (f["band"] == 4 and f["minutes_night"] >= 30))
```

```
184
```

184: the same as the script printed. The fourth table cell is empty in Lena: the longest time is 27.6 minutes.

**The two hidden classes together.** We do not print each one separately, and the sum of the two follows from what is printed anyway:

```python
sum(1 for f in result.getFeatures() if f["urgency"] <= 2), sum(f["numberOfDwellings"] for f in result.getFeatures() if f["urgency"] <= 2)
```

```
(39, 41)
```

39 buildings and 41 dwellings in the two most urgent classes. We check by subtraction: 4183 − 184 − 504 − 3456 = 39.

The same for the sections:

```python
sections_layer = project.mapLayersByName("line_sections")[0]
```

```python
sum(1 for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 2), round(sum(s["length_m"] for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 2) / 1000, 1)
```

```
(23, 9.8)
```

23 sections of the two most urgent classes, 9.8 km of lines out of 452.8. Sections without houses have an empty class, so the condition checks `is not None` first. By subtraction: 219 − 59 − 68 − 69 = 23.

**Sections without houses and with houses.**

```python
sum(1 for s in sections_layer.getFeatures() if s["buildings"] == 0), sum(1 for s in sections_layer.getFeatures() if s["buildings"] > 0)
```

```
(792, 219)
```

792 and 219: 1011 together. More than three quarters of the sections run where there is not one residential house within 100 m.

**The lengths of the lines, from the original layers.**

```python
round(sum(f.geometry().length() for f in lines_btn.getFeatures()) / 1000, 1), round(sum(f.geometry().length() for f in project.mapLayersByName("lines_osm")[0].getFeatures()) / 1000, 1)
```

```
(221.8, 231.0)
```

The same kilometres as for the sections: the cutting lost nothing.

**The dwellings of the near houses, from the buildings layer.**

```python
sum(f["numberOfDwellings"] for f in result.getFeatures() if f["band"] < 5)
```

```
2310
```

The same number of dwellings as the sum by section.

| What | How | Result |
|---|---|---|
| a time for every building | a count of `None` after the recalculation | 0 of 4183 |
| the class by the matrix | a direct condition for class 3 | 184 and 184 |
| the nearest section is the nearest line | the difference in distance for 1573 houses | no more than 0.005 m |
| the cutting loses no length | the sum of the lengths of the original lines | 221.8 and 231.0 km |
| the dwellings by section | the sum over the buildings closer than 100 m | 2310 and 2310 |

## What we show and what we do not

Both new layers are results for those who act. In the building urgency layer every house has its class recorded. In the sections layer every piece of line has its number of houses and its class. These layers stay with whoever runs the tool.

What goes outside, into the book, onto the website, into the paper, are only totals: how many buildings and dwellings there are in a class, how many sections and kilometres there are in a class. And even the totals go through the small-numbers rule.

We do not print or publish a list of the sections in order of urgency, or a map of the sections in the colours of the classes. There are two reasons. The first: behind a section with one or two houses stand particular families. The second: such a list is a ranking of places in the network, and the plan of the LineReach study records that the study does not draw one up [2]. The distribution company will get it for itself, by running the tool on its own data.

**Edit: the specification, the section on small numbers.** Today the small-numbers rule worked for the first time on a table of one row, and on it we can clearly see what it protects against: a hidden number can be found if the shown numbers are subtracted from the total of the row. The specification states the aim of the rule more broadly than the rule can deliver: "so that no hidden number can be found by subtraction". The rule closes subtraction from the total of a row or column, not every subtraction. We write it down precisely.

*Where.* The file `linereach/docs/SPEC.md`, the section `## 7. Privacy`, the end of the last sentence.

Before:

```
so that no hidden number can be found by subtraction.
```

After:

```
so that no hidden number can be found by subtraction from the total of its row or column.
```

There is one change: before the full stop the words `from the total of its row or column` are added. We have already changed the version line of this file today, so we do not touch it a second time. We save the file.

## Version 0.3

The travel time, the urgency class and the line sections are ready: outputs 1 and 2 of the specification are complete [1].

| Output | What | Where |
|---|---|---|
| 1 | residential buildings with distance, band, dwellings, travel time and class | `output/buildings.gpkg`, layer `buildings_urgency` |
| 2 | line sections with the houses next to them, the longest time and the class | `output/sections.gpkg`, layer `line_sections` |

**Edit: the changelog.** We open `linereach/CHANGELOG.md` in VS Code.

*Why.* A version is an entry in the changelog: a number, a date, and what the tool can now do.

*Where.* At the top of the file, between the title line `# Changelog` and the entry for version 0.2. New things in the changelog go at the top. We put the cursor at the beginning of the line `## 0.2, …` and insert three new lines in front of it: the heading of the entry, an empty line, a paragraph. After the paragraph there is an empty line. We leave the entry for version 0.2 and everything below it alone.

Before, the start of the file:

```markdown
# Changelog

## 0.2, 25 December 2026
```

After:

```markdown
# Changelog

## 0.3, 27 December 2026

The third version. It is not a release. Travel time from the nearest fire station of the responsible service for every residential building, by day and by night; the urgency class of every building from the urgency matrix, a settings file whose values are our choice; the lines cut into sections, each with the buildings and dwellings near it, the longest travel time among them and the most urgent class. Outputs 1 and 2 of the specification are complete.

## 0.2, 25 December 2026
```

The date in the heading is the day the version was finished; we write it in English, for us `27 December 2026`. The entry says that version 0.3 is not yet a release, and what went into it: the travel time by day and by night, the urgency class from a matrix in a settings file whose values are our choice, and the line sections with houses, dwellings, the longest time and the most urgent class. Outputs 1 and 2 of the specification are complete. We save the file.

**Edit: the tool description.** We open `linereach/README.md` in VS Code.

*Why.* The description is the first thing a person who opens the tool folder reads. Its section `Status` records which version is ready and what it can do. Together with the entry in the changelog, we update this entry too.

*Where.* At the end of the file, the section `## Status`. It has one paragraph; we replace it as a whole. We leave the heading of the section and everything above it alone.

Before, in our case:

```markdown
Version 0.2 is complete (25 December 2026, `CHANGELOG.md`): the distance and band of every residential building as one Processing algorithm with a run report, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

After:

```markdown
Version 0.3 is complete (27 December 2026, `CHANGELOG.md`): distance, band, travel time and urgency class for every residential building, and line sections with the buildings near them. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

We write our own date, the same as in the changelog. We save the file.

We do not touch the constant `TOOL_VERSION` in the algorithm module today: it goes into the run report of the algorithm "Distance to power lines", and that algorithm in the Processing panel has not changed; the time, the urgency and the sections are, for now, calculated by the scripts of the workspace.

**Recording it in the history.** In the VS Code terminal, from the folder `linereach`, we first look at what has changed:

```
git status
```

The answer should show eight files. Seven modified: `CHANGELOG.md`, `README.md`, `config/road_speeds.csv`, `docs/ASSUMPTIONS.md`, `docs/SPEC.md`, `linereach_core.py`, `tests/test_core.py`. And one new: `config/urgency_matrix.csv`. If the list has another file, or one is missing, we first work out why. The command `git diff` shows the changes themselves line by line: removed lines with a minus, new ones with a plus. We compare them with the "Before" and "After" blocks of this lesson.

Then we record and publish:

```
git add config/road_speeds.csv config/urgency_matrix.csv linereach_core.py tests/test_core.py docs/ASSUMPTIONS.md docs/SPEC.md CHANGELOG.md README.md
git commit -m "Version 0.3: urgency matrix and urgency class in the core; pedestrian streets; buildings joined to the nearest node a station reaches"
git push
```

The urgency script and the corrected building times script are in the workspace `linereach_lena`, which is not a repository; they will come into the tool folder when they become algorithms.

## Did you know

Ten minutes, the limit of our first time band, is not a random number for firefighters. The fire service of the city of Madrid, in its service charter, undertakes to arrive at urgent calls in less than 10 minutes in 75% of cases and to keep the average time at about seven and a half minutes; for 2023 the average came out at 6.48 minutes [8]. This is the time from dispatching the engine to arrival, in a large city with a station in every district. In Lena the road alone, without turnout and without snow, takes 12 minutes for the middle of the list of houses.

## Programmer's secrets

**Fix the rule, not the symptom.** The nine houses without a road looked like one class missing from a file. We added the class and got seven other houses. The symptom moved; the cause stayed. When a fix moves an error to a neighbouring place, we have to look one step deeper.

**Before an edit, a snapshot of "before".** The dictionary `before` cost one line, and without it we would have known about neither the seven new houses nor the 66 changed times.

**A decision without a formula goes into a table, and the table into a file.** The urgency matrix could have been hidden in the code as a chain of `if`s. In a settings file it can be seen as a whole, the user can change it, and every table cell has a "where from" column.

**The hiding rule comes before `print`.** The script prints the totals through `cells_to_hide`. Then a small number cannot get into the console, a screenshot or a report, not even through absent-mindedness.

**A check that costs nothing.** The sections are the same line. So the distance to the nearest section must coincide with the distance already recorded. Such coincidences "by construction" are the cheapest tests: one line in a loop.

## New terms

| Term | What it means |
|---|---|
| urgency class, `urgency` | a number from 1 (first) to 5: how urgently a house or a section should be looked at |
| urgency matrix, urgency file | a decision table in `config/urgency_matrix.csv`: distance band × time band → class |
| decision table | a rule written down not as a formula but as a ready answer for every combination of conditions |
| time band | a span of minutes in the urgency file: the lower limit belongs to it, the upper one does not |
| `read_urgency`, `urgency_class` | core functions: read and check the urgency file; the class from a band and minutes |
| `X if condition else Y` | a fork in one line |
| `continue` | in a loop: go on to the next step without running the rest of the body |
| `any(...)` | "is there at least one" |
| line section, `line_sections` | a piece of line no longer than a given length (500 m for us), with the houses next to it |
| `section_m` | a setting of the script: the length of a section |
| `length($geometry)` | QGIS expression language: the length on the plane, in units of the coordinate system |
| `$id` | QGIS expression language: the number of the feature in the layer |
| `highway=pedestrian` | an OpenStreetMap tag: a pedestrian street |
| reachable node | a node of the road graph to which there is a path from a station |

## If something goes wrong

**`AttributeError: module 'linereach_core' has no attribute 'read_urgency'`**: QGIS remembers the core as it was loaded before the edits. We restart QGIS. Or the core was not saved in the tool folder `linereach`.

**`ValueError: urgency_matrix.csv: the columns must be ['band', 'from_min', 'to_min', 'urgency_class', 'source'], found [...]`**: the first line of the urgency file has a typo or an extra space after a comma.

**`ValueError: urgency_matrix.csv, line 4: the time band starts at 30.0 min, expected 20.0`**: a line is missing or the limits are mixed up: every time band must start where the previous one ended.

**`ValueError: urgency_matrix.csv, band 4: the last time band must have no upper boundary`**: the last line of a distance band has `to_min` filled in. We leave it empty: two commas in a row.

**`FAILED (failures=1)` in the test `test_speeds_file`, with the line `AssertionError: 16 != 17`**: the line `pedestrian` was not added to the speeds file, or the file was not saved.

**`ModuleNotFoundError: No module named 'linereach_qgis'`**: the line `sys.path.append(str(tool_folder))` was not run in the console, or the QGIS layer module is not in the tool folder.

**The building times script prints `not reached` lines again**: the two new lines are missing from the loop over the nodes, or they stand after the line `feature = QgsFeature(nodes.fields())`. They must be first in the body of the loop.

**`ValueError: the nearest section is ... m off the stored distance to the nearest line`**: the building times layer was calculated from other lines than the ones now in the project. We run the distance script again, and the ones that follow it.

## Your data

**Your own pedestrian streets.** After adding the class `pedestrian`, compare the times "before" and "after" with a dictionary, as we did. How many buildings got a time, how many lost it, and for how many did it change?

**Your own houses far from the roads.** Look at `access_m`: how many buildings are more than 100 m from their node, and which is the farthest? Open a few of them on the orthophoto: what actually leads to the house?

**Your own matrix.** Discuss the table with whoever will use the result: the time limits and the classes are their decision. Write your version into the urgency file before the run, and put in the column `source` who decided it and when.

**Your own section length.** Change `section_m` to a length that suits your crew, and look at how the number of sections with houses changes.

## Three questions to think about

1. We added the class `pedestrian`, and nine houses got a time. Why was this not enough?

:::{dropdown} Answer
Because the cause was not the road class but the tying rule: a building was joined to the nearest node of the graph even if that node could not be reached by road. Together with the pedestrian streets, new cut-off pieces came into the graph, and for seven other buildings the nearest node became a node on such a piece. It was the rule that had to be fixed: join to the nearest node that a station reaches.
:::

2. Why does the urgency matrix live in a settings file marked `our choice`, rather than being written as a formula in the code?

:::{dropdown} Answer
Because it is a decision, not a measurement: neither a standard nor science says which is more urgent, a house 8 metres and 6 minutes away or a house 40 metres and 25 minutes away. The decision must be in plain sight, with a note of whose it is, and whoever uses the tool must be able to write their own without touching the program. And how robust the answer is to this choice is checked separately, by a recalculation with other limits.
:::

3. The script hid the number of buildings not only in the class with fewer than five of them but also in the neighbouring one. Why?

:::{dropdown} Answer
The total number of buildings is known, and the other classes are printed. If one table cell is hidden, its value can be found by subtraction. So, as long as a row has exactly one hidden table cell, the core rule hides one more, the smallest of the shown ones. The sum of the two hidden numbers can be learnt; each number on its own cannot.
:::

## Three exercises

1. How many line sections belong to the three most urgent classes, from the first to the third? Count it from the sections layer in the console.

:::{dropdown} Answer
Sections without houses have an empty class, so we first check that there is one.

```python
sum(1 for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 3)
```

```
82
```

82 sections: 23 in the two most urgent classes together and 59 in the third.
:::

2. A house stands exactly 25.0 metres from a line. Which distance band will it fall into? Check with the core function.

:::{dropdown} Answer
The lower limit belongs to the band and the upper one does not: 25.0 m is the start of the third band.

```python
core.band_for_distance(25.0, core.read_bands(tool_folder / "config" / "distance_bands.csv"))
```

```
3
```
:::

3. Count with a dictionary how many buildings of the building urgency layer have their nearest line from the BTN map, and how many from the OpenStreetMap map.

:::{dropdown} Answer
Counting with a dictionary: `get` gives back the previous number, or zero if the key is not there yet.

```python
counts = {}
```

```python
for f in result.getFeatures():
    counts[f["line_source"]] = counts.get(f["line_source"], 0) + 1

```

After the last line of the loop we press **Enter** once more, on an empty line.

```python
counts
```

```
{'OSM': 1939, 'BTN': 2244}
```

For 2244 buildings the nearest line comes from the BTN map, for 1939 from the OpenStreetMap map; 4183 together.
:::

## Notes and sources

1. LineReach: the specification `docs/SPEC.md` (the input "Urgency matrix", the calculation, outputs 1 and 2, the section on small numbers), the version plan `docs/ROADMAP.md`, the check rules `CHECKS.md` (the "Robustness" check), the assumptions `docs/ASSUMPTIONS.md`, A6 and A7. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registration on OSF, analysis plan: section 13 (exploratory analyses: travel time by distance band and the tool's urgency classes for Lena and Cabrales), section 15 (the study does not draw up a ranking of the network's assets by vulnerability; the results by building stay with the user of the tool). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. Dirección General del Catastro, INSPIRE Buildings, Lena, release of 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
4. Instituto Geográfico Nacional, BTN, theme "Energia", release of 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
5. OpenStreetMap, Geofabrik extract for Asturias, data up to 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
6. OpenStreetMap Wiki, Tag:highway=pedestrian: pedestrian street. <https://wiki.openstreetmap.org/wiki/Tag:highway%3Dpedestrian>
7. The answers were obtained by us on 27.12.2026: the console and the scripts in QGIS 4.4.0 (macOS); the tests with the Python of QGIS 4.4.0 in the VS Code terminal.
8. Ayuntamiento de Madrid, "Carta de Servicios de Bomberos 2024", data for 2023: average response time to urgent calls 6.48 min; commitment: less than 10 minutes in 75% of urgent calls, average 7.5 minutes (time from dispatching the resources to arrival). <https://madrid.es/UnidadesDescentralizadas/Calidad/CARTAS%20SERVICIOS/SistemaCartasServicio/05%20CS_Bomberos/DEFINITIVA/ficheros/Folleto-CSBomberos2024.pdf> (accessed 27.12.2026).
