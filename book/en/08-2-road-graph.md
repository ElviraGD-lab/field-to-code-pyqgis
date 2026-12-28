---
title: "The road graph and the shortest time"
---

## Where we left off

We have all the raw material for travel time. The fire stations table `data/fire_stations.csv`: 21 fire stations of Asturias, each with its service, duty hours, point and source. For Lena, three SEPA stations stand within 20 km of the boundary: Mieres, Proaza and San Martín del Rey Aurelio. The roads layer `roads` in the file `output/roads.gpkg`: 22,197 segments around Lena, each with its class, speed `speed_kmh`, minutes `minutes` and one-way tag `oneway`.

But the minutes of separate segments are not yet the travel time. A fire engine does not drive along one segment but along a chain of hundreds of segments, and of all the possible chains it needs the fastest. Today we teach the computer to find such a chain.

Files of the lesson. There are five new names:

| File or layer | What we call it | What it is |
|---|---|---|
| road graph | **graph** | the roads turned into nodes and edges: it lives only in memory while the script runs |
| module `qgis.analysis` | **network analysis library** | the part of QGIS that builds a graph from a line layer and searches for shortest paths |
| `linereach_lena/scripts/08_02_travel_time.py` | **travel time script** | new script: the time from the nearest station to every road node, by day and by night |
| layer `road_times` in `output/roads.gpkg` | **travel times layer** | new layer: a point at every road node, with the minutes and the nearest station by day and by night |
| layer `route_check` | **check route** | temporary layer: the single longest route in Lena, for checking by hand |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The distance to the lines has been calculated for all 4183 residential buildings of Lena. For travel time we have gathered the stations and the roads. Today comes the shortest time by road from the nearest station to every point of the road network. After that, what remains is the path from the road to the house itself and a check of the time with an independent routing service; then the first result of the tool will lack only the urgency class.

The code of the lesson belongs to the QGIS layer: the graph is built by a QGIS library, and our rules (which service, which margin, which stations at night) come from the fire stations table and from the settings of the script.

In the tool folder `linereach` one document changes today: the assumptions `docs/ASSUMPTIONS.md`.

## Preparation

There is no need to restart QGIS: the core does not change today. We open the project `linereach_lena.qgz` and the Python console.

```python
project = QgsProject.instance()
```

We need the layers `roads` and `boundary`:

```python
[name for name in ["roads", "boundary"] if not project.mapLayersByName(name)]
```

```
[]
```

An empty list: both layers are in the project. If the answer contains a name, we add the layer from the file where the script saved it:

```python
for name, file_name in [("roads", "roads.gpkg"), ("boundary", "boundary.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

After the last line of the loop we press **Enter** once more, on an empty line. If there is no file `roads.gpkg`, we first run the roads script `08_01_roads.py`, and if there is no `boundary.gpkg`, the zones script `04_04_zones.py`.

The console already knows the classes of the network analysis library: at start-up it imports the whole module `qgis.analysis`. We run the import line all the same: in the script it is required, and it shows which five classes we need today:

```python
from qgis.analysis import QgsGraph, QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
```

What each one does, we see as the lesson goes on.

## What we want to know

How many minutes a fire engine takes from the nearest station to every point of the roads of Lena, and which station is the nearest, by day and by night.

The picture of the lesson:

```
roads layer: 22,197 segments with speed_kmh and oneway
        |
        |  QgsVectorLayerDirector + QgsNetworkSpeedStrategy + QgsGraphBuilder
        v
graph: nodes (road ends and bends) and edges (pieces of road), each edge costs seconds
        |
        |  stations tied to the nearest road;  QgsGraphAnalyzer.dijkstra from each station
        v
seconds from each station to every node
        |
        |  the smallest of the stations, by day (all) and by night (staffed 24 h)
        v
road_times layer: minutes and the nearest station at every node
        |
        v
check: the longest route in Lena rebuilt and its minutes counted again from the roads layer
```

The diagram reads from top to bottom. At the top is the roads layer. Three classes of the library turn it into a graph: the nodes are the ends and bends of the roads, the edges are the pieces of road between them, and each edge has a cost: the seconds it takes to drive. The stations are tied to the nearest road, and from each station Dijkstra's algorithm finds the fastest time to every node. For each node we take the smallest of the times of all the stations: by day from all the stations, at night only from the round-the-clock ones. The result is the travel times layer. At the bottom is the check: we rebuild the longest route in Lena and count its minutes again, straight from the roads layer.

Step by step:

1. **A graph and Dijkstra on a small example.** Four nodes, the answer calculated by hand, then by the computer.
2. **A graph from the roads layer.** Direction of traffic, speed, tying a station.
3. **Time from one station.** Where we can get to, and how fast.
4. **The nearest of several stations.** Day and night.
5. **The travel time script**, and a check of one route by hand.

The new skill of the lesson is searching for the shortest path in time through a road network. This is a new idea, so we start with an example that can be checked in our heads.

The check of the lesson: on the small graph the answers match the calculation by hand; for the longest route in Lena the minutes from the graph and the minutes counted from the roads layer match to within a few seconds.

## Data for this lesson

There are no new data.

| Layer or file | Where | What it holds |
|---|---|---|
| `roads` | `output/roads.gpkg` | 22,197 OpenStreetMap road segments in the 20 km zone, fields `highway`, `maxspeed`, `oneway`, `speed_kmh`, `minutes`; EPSG:25830 |
| `boundary` | `output/boundary.gpkg` | the boundary of Lena, EPSG:25830 |
| `fire_stations.csv` | `linereach_lena/data` | 21 stations: service, hours, point, source |

## Building block 1. A graph and Dijkstra on a small example

**What a graph is.** We picture a road map from which everything has been removed except the junctions and the roads between them. A junction is a **node**. A piece of road between two nodes is an **edge**. Each edge has a **cost**: what it costs to drive along it. For us the cost is time. Such a diagram is called a **graph**.

We take a small graph, four nodes A, B, C and D:

```
        C ---------- 7 ---------- D
       / \                       /
      2   2                     4
     /     \                   /
    A --5-- B ----------------
```

The diagram reads like this. From A to B there is a direct road taking 5 minutes. From A to C, 2 minutes; from C to B, 2 minutes. From B to D, 4 minutes; from C to D, 7 minutes. All the roads are two-way.

What is the fastest way from A to each node? In our heads:

| Node | Paths | The fastest |
|---|---|---|
| A | we stay where we are | 0 |
| C | A–C: 2 | 2 |
| B | A–B: 5; A–C–B: 2 + 2 = 4 | 4, through C |
| D | A–B–D: 5 + 4 = 9; A–C–B–D: 4 + 4 = 8; A–C–D: 2 + 7 = 9 | 8, through C and B |

Two things can be seen already. The direct road is not always the fastest: it is faster to reach B through C. And the fastest path to D starts with the fastest path to B: the best path is made of the best pieces.

**Dijkstra's algorithm** goes through these options in order and checks nothing superfluous [1]. It moves out from the starting node like a wave. At first it knows only the start: 0. Then it looks at all the edges leaving the nodes whose time is already known for certain, and chooses the node that is closest. That node becomes known, and the wave moves on. The nodes become known in order of time: A (0), C (2), B (4), D (8). For each node the algorithm also remembers the edge by which it arrived there, so that the whole path can be rebuilt later.

We build this graph in QGIS. `QgsGraph` is an empty graph [2]. We add the nodes with points (the coordinates here are nominal, for order's sake), and the edges by the numbers of the nodes: A is 0, B is 1, C is 2, D is 3.

```python
toy = QgsGraph()
```

```python
for x, y in [(0, 0), (2, 0), (1, 1), (3, 1)]:
    vertex = toy.addVertex(QgsPointXY(x, y))

```

After the line of the loop we press **Enter** once more, on an empty line: that is how the console knows the loop has ended. `addVertex` adds a node and returns its number. We put the number into the name `vertex`, otherwise the console would print it at each step of the loop.

```python
for start, end, minutes in [(0, 1, 5), (0, 2, 2), (2, 1, 2), (1, 3, 4), (2, 3, 7)]:
    edge = toy.addEdge(start, end, [minutes])
    edge = toy.addEdge(end, start, [minutes])

```

An edge in a QGIS graph is one-way: from one node to another. We record a two-way road as two edges, there and back. The cost of an edge goes in square brackets, as a list: one edge can have several costs, for example time and length; ours has one.

```python
toy.vertexCount(), toy.edgeCount()
```

```
(4, 10)
```

Four nodes and ten edges: five roads, each in both directions.

```python
toy_tree, toy_cost = QgsGraphAnalyzer.dijkstra(toy, 0, 0)
```

`QgsGraphAnalyzer.dijkstra(graph, starting node, cost number)` [2]. We start from node 0 (A), cost number 0, the only one. The answer is two tables, with one number for each node:

```python
toy_cost
```

```
[0.0, 4.0, 2.0, 8.0]
```

The time to A, B, C and D: 0, 4, 2 and 8, as in our table.

```python
toy_tree
```

```
[-1, 4, 2, 6]
```

The second table is the **shortest-path tree**: for each node, the number of the edge by which it was reached. The starting node has no such edge: −1. The edges are numbered in the order they were added, from 0. From an edge we can find which node it comes from:

```python
toy.edge(toy_tree[3]).fromVertex(), toy.edge(toy_tree[1]).fromVertex()
```

```
(1, 2)
```

D (node 3) was reached from B (node 1), and B from C (node 2). Going back like this, we get the whole path: D ← B ← C ← A. This is the very path of 8 minutes.

**In short:** a graph is nodes and edges with a cost; `dijkstra` gives the time from the starting node to every node, and the shortest-path tree, along which a path is rebuilt backwards.

## Building block 2. A graph from the roads layer

There is no need to build the road graph by hand, edge by edge: three classes of the library do it [2].

The **director** `QgsVectorLayerDirector` reads a line layer and decides how each line can be driven. For this it needs a direction field and three values: the ones that mean "in the direction of the line", "against it" and "both ways". For us this is the field `oneway` with the OpenStreetMap values: `yes`, only in the direction in which the line is drawn; `-1`, only against it; `no`, both ways [3]. The last parameter says what to do if the value is empty: `DirectionBoth`, both ways. In OpenStreetMap the `oneway` tag is put where traffic may go in one direction only, so a road without it is usually two-way. We recorded the exceptions when we made the roads layer: on a motorway (`highway=motorway`) and on a roundabout (`junction=roundabout`) one-way traffic is implied, and the `oneway` tag is optional there [3]. The director looks only at the field `oneway`: it reads neither the road class nor the `junction` tag. So a motorway or a roundabout without the `oneway` tag counts as two-way in our graph. This can only make a time shorter: the graph gains an extra permitted path and loses none. For a lower bound on the time, that is an error on the safe side.

```python
roads = project.mapLayersByName("roads")[0]
```

```python
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no", QgsVectorLayerDirector.DirectionBoth)
```

`roads.fields().indexOf("oneway")` is the number of the field `oneway` in the layer: the director asks for the number, not the name.

One segment in the layer has the value `reversible`: its direction is changed according to a timetable. It is not `yes`, not `-1` and not `no`; the director treats such a segment as two-way, like an empty one. On one segment in the 20 km zone this does not noticeably affect the result, and we keep it in mind.

The **strategy** says what counts as the cost of an edge. `QgsNetworkSpeedStrategy` calculates time: it divides the length of the edge by the speed from a field [2]. Our speed is in km/h, and the length in metres. To get seconds, we convert the speed into metres per second: 1 km/h = 1000 m in 3600 seconds. This factor, `1000 / 3600`, is the third parameter. The second, `0`, is the speed if the field is empty; there are no empty speeds in the roads layer: the roads script would have stopped if even one road had no speed.

```python
director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))
```

The **graph builder** `QgsGraphBuilder` assembles the graph. It needs the coordinate system of the layer.

```python
builder = QgsGraphBuilder(roads.crs())
```

**Tying a station.** A station stands not on the road but next to it. For the algorithm to know where to start, the point of the station has to be tied to the graph. The director itself does this when it builds the graph: it ties each additional point to the nearest node or the nearest edge, and in the latter case splits the edge in two at that place and puts in a new node [2]. We take the Mieres station from the fire stations table and transform its point into metres:

```python
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
```

```python
stations = QgsVectorLayer(f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
```

```python
mieres = to_utm.transform(next(station for station in stations.getFeatures() if station["name"] == "Mieres").geometry().asPoint())
```

Now we build the graph. `makeGraph` takes the builder and a list of points to tie, and returns the list of tied points:

```python
tied = director.makeGraph(builder, [mieres])
```

```python
graph = builder.graph()
```

```python
graph.vertexCount(), graph.edgeCount()
```

```
(294340, 579158)
```

294,340 nodes and 579,158 edges. There are many more nodes than segments in the roads layer: a node stands not only at a junction but at every bend of a line. There are almost twice as many edges as nodes, because a two-way piece of road is two edges.

```python
round(tied[0].distance(mieres), 1)
```

```
18.1
```

The point of the station is tied to the road 18.1 m from the station itself. These 18 metres from the station gates to the road are not part of the calculation: a couple of seconds, which we do not count.

**We record it in the assumptions.** The graph is built, and it follows one-way traffic. But the tool's assumptions still say that there are no such rules yet. In VS Code we open the tool folder `linereach`, the file `docs/ASSUMPTIONS.md`, section `## A6. Travel time is a lower bound`, the first sentence of the first paragraph. The words `no one-way rules yet, ` go out of it, together with the comma and the space after it.

Before:

```markdown
Free roads, one speed per road class, no call handling or turnout time, no one-way rules yet, the building joined to the nearest road in a straight line.
```

After:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined to the nearest road in a straight line.
```

The other sentences of the paragraph stay as they are. The version line under the title of the file: the number goes up by one and the date is today's; ours goes from `Version 0.5` to `Version 0.6`.

We save (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and record the change in the history: the git working cycle in the VS Code terminal. First `git status` and `git diff`, then:

```
git add docs/ASSUMPTIONS.md
git commit -m "Assumption A6: one-way roads are followed"
git push
```

**In short:** the director reads the layer and the direction of traffic, the strategy makes seconds the cost of an edge, the graph builder assembles the graph; the stations are tied to the nearest road while the graph is built.

## Building block 3. Time from one station

```python
tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied[0]), 0)
```

`graph.findVertex(point)` is the number of the node that stands at this point: we start from the node to which the Mieres station is tied. The seconds to each node are in `cost`. How many nodes cannot be reached?

```python
len(cost), sum(1 for seconds in cost if seconds == float("inf"))
```

```
(294340, 5516)
```

`float("inf")` is infinity: this is how `dijkstra` marks a node that no road from the start leads to. In the documentation this value is called DOUBLE_MAX, "the largest number" [2]; in our QGIS 4.4 it is indeed `inf`, and that is what we counted them by. 5516 of the 294,340 nodes cannot be reached, which is 1.9%. These are bits of road not connected to the rest of the network: for example, a private road cut off by the edge of the 20 km zone, or a road that in OpenStreetMap has no node in common with its neighbour. The houses along such roads will need to be looked at separately when we tie the houses themselves to the roads.

The time from Mieres to the node near the centre of Lena. The centre of Lena is the centroid of the boundary; the node is the one nearest to it:

```python
lena = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
centre = lena.centroid().asPoint()
```

```python
node = min(range(graph.vertexCount()), key=lambda i: graph.vertex(i).point().distance(centre))
```

`range(graph.vertexCount())` is the numbers of all the nodes; `min(…, key=…)` picks the one whose point is closest to the centre. `graph.vertex(i).point()` is the point of node `i`.

```python
round(graph.vertex(node).point().distance(centre)), round(cost[node] / 60, 1)
```

```
(263, 20.6)
```

The nearest node is 263 m from the centre of Lena, and from Mieres it takes 20.6 minutes to reach it.

**In short:** `dijkstra` from the node of a station gives the seconds to every node; `inf` means no road leads there.

## Building block 4. The nearest of several stations

**The nearest is the fastest.** For each node we need not Mieres but whichever station can reach it fastest. The rule is simple: we run `dijkstra` from each station and, for each node, take the smallest time. As in the small example: if there were two stations, at A and at D, the time to C would be the smaller of "2 from A" and "6 from D" (from D it is faster through B: 4 + 2), that is 2, and the nearest station for C would be the one at A.

**Day and night.** By day all the stations work; at night only the round-the-clock ones. So the night time follows the same rule, but the smallest time is taken only from the round-the-clock stations. There is no need to run `dijkstra` again: the times from each station have already been calculated, and only the set of stations we choose from changes.

For Lena these are the three SEPA stations, and all three are staffed round the clock (according to the fire stations table). So at night the answer for Lena will be the same as by day. The code still calculates both: in another municipality there may be a station nearby that is closed at night, for example Caso or Somiedo.

All this is done by the travel time script: it chooses the stations by the rules we checked with the fire stations table (the responsible service, the 20 km margin), builds the graph, ties all the chosen stations, calculates the time from each and saves, for each node, the smallest time by day and by night and the name of the station.

## Into the script file

We create the file `08_02_travel_time.py` in the folder `linereach_lena/scripts` and type:

```python
# Travel time from the nearest fire station to every node of the road graph, by day and by night,
# saved to output/roads.gpkg as the layer road_times.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers roads and boundary in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv).

from pathlib import Path

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateTransform, QgsFeature, QgsGeometry, QgsProject,
                       QgsVectorLayer)

# Take the data
service = "SEPA"                         # the fire service responsible for the municipality
margin_m = 20000                         # stations are taken up to this distance from the boundary
target_crs = "EPSG:25830"

project = QgsProject.instance()
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
output_file = Path(project.homePath()) / "output" / "roads.gpkg"
roads_found = project.mapLayersByName("roads")
boundaries = project.mapLayersByName("boundary")

# Check the input
if not roads_found or not boundaries:
    raise ValueError("the project needs the layers roads and boundary: run the roads and zones scripts first")
roads = roads_found[0]
boundary = boundaries[0]
for layer in [roads, boundary]:
    if layer.crs().authid() != target_crs:
        raise ValueError(f"{layer.name()} is in {layer.crs().authid()}, expected {target_crs}")
for name in ["speed_kmh", "oneway"]:
    if roads.fields().indexOf(name) == -1:
        raise ValueError(f"the layer roads has no field {name}: run the roads script again")
uri = f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326"
stations = QgsVectorLayer(uri, "fire_stations", "delimitedtext")
if not stations.isValid():
    raise ValueError(f"the table {stations_file.name} did not open as a layer")

# Select
municipality = next(boundary.getFeatures()).geometry()
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
chosen = {}                              # station name -> (point in metres, staffed 24 h?)
for station in stations.getFeatures():
    point = to_utm.transform(station.geometry().asPoint())
    if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
        chosen[station["name"]] = (point, station["hours"] == "24 h")
if not chosen:
    raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
night_names = [name for name in chosen if chosen[name][1]]
print(f"stations by day: {list(chosen)}")
print(f"stations by night: {night_names}")

# Calculate
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                  QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))   # cost: seconds
builder = QgsGraphBuilder(roads.crs())
names = list(chosen)
tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
graph = builder.graph()
print(f"graph: {graph.vertexCount()} nodes, {graph.edgeCount()} edges")

seconds = {}                             # station name -> seconds to every node
for name, tied in zip(names, tied_points):
    print(f"  {name}: tied to the road {tied.distance(chosen[name][0]):.1f} m from the station")
    tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
    seconds[name] = cost


def nearest(node: int, station_names: list[str]) -> tuple[float, str | None]:
    """Minutes from the nearest of these stations to the node, and its name; inf if no road leads there."""
    best = min((seconds[name][node], name) for name in station_names)
    if best[0] == float("inf"):
        return float("inf"), None
    return best[0] / 60, best[1]


road_times = QgsVectorLayer(f"Point?crs={target_crs}&field=minutes_day:double&field=station_day:string"
                            "&field=minutes_night:double&field=station_night:string", "road_times", "memory")
features = []
unreachable = 0
for node in range(graph.vertexCount()):
    minutes_day, station_day = nearest(node, names)
    if station_day is None:
        unreachable += 1
        continue
    minutes_night, station_night = nearest(node, night_names) if night_names else (float("inf"), None)
    feature = QgsFeature(road_times.fields())
    feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
    feature.setAttributes([minutes_day, station_day,
                           minutes_night if station_night else None, station_night])
    features.append(feature)
road_times.dataProvider().addFeatures(features)

# Check the result
if road_times.featureCount() + unreachable != graph.vertexCount():
    raise ValueError("some nodes were lost")
inside = [f for f in road_times.getFeatures() if municipality.contains(f.geometry())]
print(f"road_times: {road_times.featureCount()} nodes reached, {unreachable} nodes no road leads to")
print(f"nodes inside the municipality: {len(inside)}, "
      f"longest time by day {max(f['minutes_day'] for f in inside):.1f} min")

# Save
processing.run("native:package", {
    "LAYERS": [road_times],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {road_times.name()}")

if project.mapLayersByName("road_times"):
    print("the project already has the layer road_times: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=road_times", "road_times", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer road_times did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: road_times, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

We save. Most of it is familiar: choosing the stations follows the same rules we checked in the console with the fire stations table; the graph uses the same three classes as in building block 2 of this lesson. We go through what is new:

| Line | What it does |
|---|---|
| `service = "SEPA"`, `margin_m = 20000` | settings of the script: the responsible service and the margin; for another municipality they are changed here, not in the code below |
| `chosen[station["name"]] = (point, station["hours"] == "24 h")` | for each chosen station, the point in metres and `True` if the station is staffed round the clock |
| `night_names = [name for name in chosen if chosen[name][1]]` | the stations on night duty |
| `director.makeGraph(builder, [chosen[name][0] for name in names])` | the graph is built once, and all the chosen stations are tied to it at the same time |
| `for name, tied in zip(names, tied_points):` | `zip` goes through two lists at once: the name of a station and its tied point, in the same order in which we gave the points to the director |
| `seconds[name] = cost` | the seconds from this station to every node |
| `def nearest(node, station_names)` | for one node: the smallest time from these stations and the name of the station; `inf` and `None` if no road leads here |
| `min((seconds[name][node], name) for name in station_names)` | `min` over "time, name" pairs compares the time first; so the name of the station comes along with the smallest time |
| `QgsVectorLayer(f"Point?crs=…&field=minutes_day:double&field=station_day:string…", "road_times", "memory")` | a new points layer in memory: after the `?` come the coordinate system and the fields, each with its name and type separated by a colon (`double` is a decimal number, `string` is text) |
| `QgsFeature(road_times.fields())`, `setGeometry`, `setAttributes` | a new feature with the fields of the travel times layer: the point of the node and four values in the order of the fields |
| `if station_day is None: … continue` | unreachable nodes do not go into the layer; we only count them |
| `minutes_night if station_night else None` | if no station reaches the node at night, the field stays empty rather than infinite |
| `road_times.featureCount() + unreachable != graph.vertexCount()` | every node is either in the layer or in the count of unreachable ones: not one is lost |

## Running it

We open the script in the Python console editor and press **Run Script**. Building the graph and three searches over almost three hundred thousand nodes take a noticeable time.

```
stations by day: ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
stations by night: ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 294341 nodes, 579160 edges
  Mieres: tied to the road 18.1 m from the station
  Proaza: tied to the road 22.0 m from the station
  San Martín del Rey Aurelio: tied to the road 19.8 m from the station
road_times: 288825 nodes reached, 5516 nodes no road leads to
nodes inside the municipality: 36413, longest time by day 42.9 min
saved: roads.gpkg, layer road_times
added to the project: road_times, 288825 features, EPSG:25830
```

By day and by night, the same three stations. The graph has one node and two edges more than when we tied Mieres alone. A point that falls on an edge splits it: that gives a new node and two new edges, since a two-way piece of road is two edges. There are two new points, and only one node has been added; so one of them split an edge, and the other fell exactly on an existing node, and the graph did not grow from it. All three stations are tied to roads 18–22 m from the stations themselves. A road leads to 288,825 nodes, and to 5516 none does. Inside Lena there are 36,413 nodes, and the longest path to a node in Lena is 42.9 minutes.

Which station is nearest for the nodes of Lena? The script left the list `inside` in the console: the nodes inside the municipality:

```python
{feature["station_day"] for feature in inside}
```

```
{'Mieres'}
```

For each of the 36,413 nodes of Lena the nearest station is Mieres. Proaza and San Martín del Rey Aurelio, although they stand within 20 km, are always further from the nodes of Lena by road. The typical time is the middle of the sorted list, the **median**:

```python
round(sorted(feature["minutes_day"] for feature in inside)[len(inside) // 2], 1)
```

```
17.2
```

Half the nodes of Lena are closer than 17.2 minutes to Mieres, half are further. `len(inside) // 2` is the whole part of division by two: the number of the middle element. And the night:

```python
sum(1 for feature in inside if feature["minutes_night"] != feature["minutes_day"])
```

```
0
```

Not one node of Lena differs at night from the day, as we expected.

```{figure} ../images/ch08-02-road-times.png
:alt: A QGIS map: the layer `road_times` over `boundary`, at the scale of the whole of Lena, with the check route `route_check` (after the check below) on top. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

A QGIS map: the layer `road_times` over `boundary`, at the scale of the whole of Lena, with the check route `route_check` (after the check below) on top. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Checking the result a second way

The time from the graph is the result of a library we did not write. We check one route ourselves: we take the node of Lena with the longest time, rebuild the path to it along the shortest-path tree, as in the small example, and count the minutes of this path again, straight from the roads layer.

```python
far = max((feature for feature in project.mapLayersByName("road_times")[0].getFeatures() if lena.contains(feature.geometry())), key=lambda feature: feature["minutes_day"])
```

```python
round(far["minutes_day"], 1), far["station_day"]
```

```
(42.9, 'Mieres')
```

The furthest node of Lena is 42.9 minutes from Mieres. The script saved the times but not the shortest-path trees. We run `dijkstra` from Mieres once more on the graph of the script: the graph, the tied points and the list of stations stayed in the console under the names `graph`, `tied_points` and `names`.

```python
tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied_points[names.index(far["station_day"])]), 0)
```

`names.index("Mieres")` is the position of Mieres in the list of stations; its tied point has the same position.

```python
end = graph.findVertex(far.geometry().asPoint())
```

```python
round(cost[end] / 60, 2)
```

```
42.9
```

The same time, 42.90 minutes. Now the path backwards along the tree, from the end to the station:

```python
route_edges = []
```

```python
node = end
```

```python
while tree[node] != -1:
    route_edges.append(graph.edge(tree[node]))
    node = route_edges[-1].fromVertex()

```

After the last line we again press **Enter** on an empty line. `while` means "as long as": the loop repeats as long as the condition holds. As long as the node has an incoming edge (not −1), we put that edge into the list and move to the node it came from. The node of the station has no incoming edge, and the loop ends.

```python
len(route_edges)
```

```
1106
```

A path of 1106 edges. We make a line from it: the starting point, then the end of each edge, in order from the station to the node, so we reverse the list of edges (`reversed`):

```python
points = [graph.vertex(node).point()] + [graph.vertex(edge.toVertex()).point() for edge in reversed(route_edges)]
```

```python
route = QgsGeometry.fromPolylineXY(points)
```

`QgsGeometry.fromPolylineXY(points)` is a line through these points in order.

```python
round(route.length() / 1000, 2), round(route.length() / 1000 / (cost[end] / 3600), 1)
```

```
(38.14, 53.3)
```

38.14 km in 42.9 minutes is an average of 53.3 km/h: part of the way on main roads at 80–90, part on village roads and unpaved tracks. Plausible.

**Minutes by hand.** We go through the roads layer and, for each road the route crosses, take the shared piece: we divide the length of the piece by the speed of that road and convert it into minutes.

```python
by_hand = 0
```

```python
shared_km = 0
```

```python
for road in roads.getFeatures():
    if road.geometry().boundingBox().intersects(route.boundingBox()):
        shared = road.geometry().intersection(route).length() / 1000
        shared_km += shared
        by_hand += shared / road["speed_kmh"] * 60

```

`boundingBox()` is the rectangle around a geometry. Comparing rectangles is fast, so first we discard the roads whose rectangle does not touch the rectangle of the route, and only for the rest do we calculate `intersection`, the shared part of the road and the route. If a road only crosses the route, the shared part is a point, and its length is 0.

```python
round(shared_km, 2), round(by_hand, 2)
```

```
(38.12, 42.85)
```

By hand, 42.85 minutes; from the graph, 42.90. The difference is 0.05 minutes, three seconds. Where does it come from? The graph and we measure length differently, and there are two reasons.

The first. The shared pieces of the roads and the route came to 38.12 km, while the route itself is 38.14 km: `intersection` does not find the shared part of two lines to the metre everywhere, and over the whole path it loses about twenty metres. Twenty metres is anything from one second on a main road, where we count 80–90 km/h, to three and a half seconds on an access road of the class `service`, where we count 20 km/h. The count by hand is short by that much.

The second reason pulls the other way. The graph builder measures each edge not on the plane of the map but on the ellipsoid: `QgsGraphBuilder` has the parameter `ellipsoidID` for this, and by default it is `"WGS84"` [5]. `length()` and `intersection`, by contrast, calculate on the UTM plane, which is slightly stretched in Lena: when we measured the length of the BTN lines, it came to 221.85 km on the plane and 221.79 km on the ellipsoid, a difference of 0.03%. For our route of 38 km that is about ten metres, and for 43 minutes less than a second. We check: we ask the builder which ellipsoid it measured on and by how many metres the route is longer on the plane than by its measure. The script left the builder in the console under the name `builder`; its measuring tool, `distanceArea()`, is the `QgsDistanceArea` we already know:

```python
builder.distanceArea().ellipsoid(), round(route.length() - builder.distanceArea().measureLength(route), 1)
```

```
('WGS84', 8.6)
```

The first item of the answer is the ellipsoid; the second is the metres: that is how much longer the route is on the plane than on the ellipsoid. The graph calculated the time from the smaller length, so its time is slightly smaller than it would be with the length on the plane.

Both reasons lie in the way length is measured, and both amount to seconds. The graph and the count by hand applied the "length / speed" rule in the same way, and the result agreed to within three seconds over 43 minutes.

We show the route on the map as a temporary layer:

```python
route_layer = QgsVectorLayer("LineString?crs=EPSG:25830", "route_check", "memory")
```

```python
route_feature = QgsFeature()
```

```python
route_feature.setGeometry(route)
```

```python
route_layer.dataProvider().addFeatures([route_feature])[0]
```

```
True
```

`addFeatures` returns a pair: whether it succeeded, and the features added; `[0]` takes only "whether it succeeded".

```python
project.addMapLayer(route_layer).name()
```

```
'route_check'
```

On the map we can see the route running from Mieres south along the valley through Lena. The layer is temporary: when the project is closed it will disappear, and that is fine.

## Did you know

The algorithm that found almost three hundred thousand paths today was invented without pencil and paper. In a 2001 interview Edsger Dijkstra said that he came up with it in about twenty minutes: one morning he was out shopping in Amsterdam with his fiancée, they were tired, and they sat down for a coffee on a café terrace [4]. He set himself the problem of the shortest way to travel from Rotterdam to Groningen. The algorithm was invented in 1956 and published in 1959: a three-page article in the first volume of the journal Numerische Mathematik [1].

## Programmer's secrets

**A checkable example first.** Before trusting the algorithm with three hundred thousand nodes, we gave it four and compared it with the answer worked out in our heads. Had the answer not matched, finding the error on four nodes would have been easy.

**Someone else's library is also under check.** We did not write the graph or Dijkstra. So we rebuilt one route and counted it again from the roads layer. Agreement to within three seconds is a reason to trust the rest.

**Infinity is not an error but an answer.** `inf` says honestly: there is no road here. Such a node does not go into the layer with an invented time; it is counted separately.

**Calculate once, choose many times.** The night time needs no new searches: the times from each station are already there; only the set of stations changes.

## New terms

| Term | What it means |
|---|---|
| graph, node, edge, cost | a diagram of the roads: points, the pieces of road between them, and the cost of driving along each piece |
| Dijkstra's algorithm | a search for the cheapest path from one node to all the others: like a wave, the nodes become known in order of time |
| shortest-path tree | for each node, the edge by which it was reached; along it a path is rebuilt backwards |
| `QgsGraph`, `addVertex`, `addEdge` | a QGIS graph: add a node, add a one-way edge with costs |
| `QgsGraphAnalyzer.dijkstra(graph, node, cost number)` | the time to every node and the shortest-path tree |
| `QgsVectorLayerDirector` | the director: reads a line layer and the rules for the direction of traffic |
| `QgsNetworkSpeedStrategy(speed field, default speed, factor)` | the strategy: the cost of an edge is time, length / speed |
| `QgsGraphBuilder` | the graph builder |
| tying a point, `makeGraph(builder, points)` | a point is attached to the nearest node or edge of the graph |
| `float("inf")` | infinity: this is how an unreachable node is marked |
| `zip(list, list)` | go through two lists at once, in pairs |
| `while condition:` | a loop that repeats as long as the condition holds |
| median | the middle of a sorted list: half the values are smaller, half larger |
| `QgsGeometry.fromPolylineXY(points)` | a line through the points in order |
| `boundingBox()` | the rectangle around a geometry |

## If something goes wrong

**`ValueError: the layer roads has no field oneway`**: the roads layer was made by an old version of the roads script, without the one-way tag. We remove the layer `roads` from the project, move `output/roads.gpkg` into the folder `archive` and run the roads script again.

**All the times are `inf`, or almost all the nodes are unreachable**: the station is tied to a bit of road not connected to the network, or the speed field has zeros. We look at which road the point of the station is tied to (`tied`), and check the field `speed_kmh` of the roads layer.

**`NameError: name 'graph' is not defined`** in the route check: the travel time script was not run in this QGIS session, or QGIS was restarted after it. The check uses the graph the script left in the console: we run the script again.

**The script takes a long time.** That is normal: a graph of almost three hundred thousand nodes and three searches. If QGIS seems to have frozen, we wait: the lines appear in the console log as the work goes on.

## Your data

**A small graph of our own.** We draw five or six nodes with costs on paper, work out the fastest path to each in our heads, then build this graph in the console and compare it with `dijkstra`.

**Another service or margin.** We change `service` and `margin_m` in the script, for example a 30 km margin, and compare the longest time inside the municipality. If it has changed, the 20 km margin was not enough.

**Night.** If there is a day-duty station nearby, we count how many nodes have a night time longer than the day time, and by how much.

## Three questions to think about

1. Why does the road graph have almost twice as many edges as nodes?

:::{dropdown} Answer
A two-way piece of road is two edges, there and back; an edge in a QGIS graph leads in one direction only.
:::

2. What does the time `inf` at a node mean, and why do such nodes not go into the travel times layer?

:::{dropdown} Answer
No road leads from the starting station to this node. Writing a number there would be an invention; such nodes are counted separately and looked at when the houses are tied to the roads.
:::

3. Why is there no need to run `dijkstra` again for the night time?

:::{dropdown} Answer
The time from each station to each node has already been calculated. At night only the set of stations from which we choose the smallest time changes.
:::

## Three exercises

1. How many road nodes of Lena are more than 30 minutes from the nearest station?

:::{dropdown} Answer
In the console after the script: `sum(1 for feature in inside if feature["minutes_day"] > 30)` → `2538` of 36,413, about 7%.
:::

2. At what speed does an engine drive along an unpaved `track` road with a `maxspeed` sign of 20, and how many minutes will 3 km take? First by the rule, then with the core functions.

:::{dropdown} Answer
The limit for the class `track` is 30 km/h; the sign is stricter: 20 km/h. 3 km / 20 km/h × 60 = 9 minutes. In the console: `core.road_speed("track", "20", speeds)` → `20.0`; `core.segment_minutes(3.0, 20.0)` → `9.0` (the core is loaded from the tool folder: `tool_folder = Path(project.homePath()).parent / "linereach"`, `sys.path.append(str(tool_folder))`, `import linereach_core as core`, `speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")`).
:::

3. Which distance band will a building exactly 25.0 m from a line fall into?

:::{dropdown} Answer
The lower limit belongs to the band: 25.0 m is the start of the third. `core.band_for_distance(25.0, core.read_bands(tool_folder / "config" / "distance_bands.csv"))` → `3`.
:::

## Notes and sources

1. Dijkstra E. W. A note on two problems in connexion with graphs. Numerische Mathematik, 1959, vol. 1, pp. 269–271. <https://doi.org/10.1007/BF01386390>
2. PyQGIS Developer Cookbook, Network analysis library: `QgsVectorLayerDirector`, strategies (`QgsNetworkSpeedStrategy`: speed field, default speed, conversion factor), `QgsGraphBuilder`, tying points in `makeGraph`, `QgsGraphAnalyzer.dijkstra` (shortest-path tree, −1 where there is no incoming edge, DOUBLE_MAX for unreachable nodes). <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/network_analysis.html>
3. OpenStreetMap Wiki, Key:oneway: the values `yes`, `-1`, `no`, `reversible`; section "Implied oneway restriction": `junction=roundabout` and `highway=motorway` imply `oneway=yes`, and the tag is optional on them; read on 27.12.2026. <https://wiki.openstreetmap.org/wiki/Key:oneway>
4. Frana P. L., Misa T. J. An interview with Edsger W. Dijkstra. Communications of the ACM, 2010, vol. 53, no. 8, pp. 41–47. <https://doi.org/10.1145/1787234.1787249>
5. QGIS, source code of the network analysis library, branch `release-4_4`, file `src/analysis/network/qgsgraphbuilderinterface.h`: the parameter `ellipsoidID`, the ellipsoid for edge measurement, is `"WGS84"` by default; read on 27.12.2026. <https://github.com/qgis/QGIS/blob/release-4_4/src/analysis/network/qgsgraphbuilderinterface.h>
6. The answers were obtained by us on 26.12.2026: the console and the script in QGIS 4.4.0 (macOS). The cells added later were run in the same place on 27.12.2026.
