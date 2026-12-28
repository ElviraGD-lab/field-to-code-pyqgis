---
title: "From the road to the house, and a check of the time"
---

## Where we left off

The road graph is built: 294,341 nodes around Lena, and every node has the time from the nearest fire station by day and by night. For the nodes of Lena the nearest station is Mieres, the middle of the list of times is 17.2 minutes, and the furthest node is 42.9 minutes away. We rebuilt one route and recalculated it by hand from the roads layer: it agreed to within three seconds.

But LineReach asks not about road nodes but about houses. Today every residential building gets its own time, we check whether the 20 km margin is enough, and we compare our time with an independent routing service.

Files of the lesson. There are five new names:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena/scripts/08_03_building_times.py` | **building times script** | new script: from the files to the time of each building, with a margin set by a single line |
| layer `buildings_time_20km` in `output/buildings.gpkg` | **building times layer** | the residential buildings of Lena with their time by day and by night, the nearest station and the point on the road |
| layer `buildings_time_30km` | **30 km margin layer** | the same with a 30 km margin, for checking the margin |
| openrouteservice | **routing service** | an open service by HeiGIT that calculates routes over OpenStreetMap; for us, an independent check |
| `output/travel_time_check.csv` | **travel time check table** | 30 "station–building" pairs: our time, the time of the routing service and their ratio |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. After this lesson the first result of the tool has everything except the urgency class: every residential building of Lena has its distance to the line, its band and its number of dwellings, and 4174 buildings out of 4183 have a travel time. And the "Travel time" check from the tool's check rules has been run and is not failed: our time is compared with an independent routing service on 30 random pairs.

The code of the lesson belongs to the QGIS layer. The speed rule still comes from the core, while the sample size, the random seed and the check threshold come from the checks file `config/checks.csv`.

In the tool folder `linereach` four files change today: the checks file `config/checks.csv`, the check rules `CHECKS.md`, the data register `docs/DATA.md` and the assumptions `docs/ASSUMPTIONS.md`.

## Preparation

There is no need to restart QGIS. We open the project `linereach_lena.qgz` and the Python console.

```python
project = QgsProject.instance()
```

We need three layers: the boundary `boundary`, the residential buildings with bands `buildings_bands` and the parishes `parishes`:

```python
[name for name in ["boundary", "buildings_bands", "parishes"] if not project.mapLayersByName(name)]
```

```
[]
```

An empty list: everything is in place. If a layer is missing, we add it from the file where the script saved it:

```python
for name, file_name in [("boundary", "boundary.gpkg"), ("buildings_bands", "buildings.gpkg"), ("parishes", "parishes.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

After the last line of the loop we press **Enter** once more, on an empty line.

The script of the lesson takes the speed rule from the core. For Python to find the core, the tool folder has to be in the list of places where it looks for modules. We add it in the same way as before the roads script; if it has already been added in this QGIS session, repeating it does no harm:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

To check the time we need a key for the routing service: a long string that the service issues after free registration, one account and one free key per person [9]. The key is a personal password to the service. We keep it in a file of its own, `linereach_lena/data/ors_api_key.txt`, in the workspace; it never goes into the repository.

We get the key and create the file:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | the browser | open account.heigit.org and, on the login page, click **Go sign up now** | the **Sign Up** form |
| 2 | the **Sign Up** form | type the first name, last name, email and a password, and choose in the list **Pick your use cases** what the service is for; read the terms of service [3] and tick the box that accepts them; pass the check **I’m not a robot** and click **Register**. If the service asks to confirm the email address, do so from the message it sends | the account is created |
| 3 | the account page (Account Dashboard) | log in, if the service has not done so by itself. The key is shown incomplete, with asterisks in the middle: copy it with the copy button next to it, not by selecting the string with the asterisks [9] | the full key is on the clipboard |
| 4 | VS Code, the **File** menu | **Open Folder…** → the workspace `linereach_lena` → **Open**; in Explorer, right-click the folder `data` → **New File…**, type the name `ors_api_key.txt`, **Enter** | the file `ors_api_key.txt` has appeared in the folder `data`, and its empty tab has opened on the right |
| 5 | the tab `ors_api_key.txt` | paste the key (**Cmd+V** on macOS, **Ctrl+V** on Windows and Linux) and save (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) | the file holds a single line, without spaces or quotes; the tab has no white dot for unsaved changes |

We check from the QGIS console that the file is in place:

```python
(Path(project.homePath()) / "data" / "ors_api_key.txt").exists()
```

```
True
```

If `False`, the file is not in the folder `data` of the workspace, or it has another name. We find it in Explorer, drag it into `data` and check the name.

One last thing: in the tool's checks file `linereach/config/checks.csv` we add a **seed** line for the travel time check. We open the file in VS Code, add a line at the end and save:

```
travel_time,seed,20261226,number,our choice: the date on which the pairs are drawn; recorded and published before the draw
```

Why, we see in the building block about the check.

## What we want to know

How many minutes a fire engine takes from the nearest station to each residential building of Lena; whether there are houses that no road reaches; whether the 20 km margin is enough; and whether our time is out by an order of magnitude compared with an independent routing service.

The picture of the lesson:

```
files: boundary, buildings, roads extract, fire stations, road speeds
        |
        |  zone = boundary + margin_m;  roads and stations inside the zone;  graph;  Dijkstra from each station
        v
time from the nearest station to every node of the graph
        |
        |  each building joined in a straight line to its nearest node  (spatial index)
        v
buildings_time_20km: minutes by day and by night for every building, or "no road reaches it"
        |                                        |
        |  margin_m = 30000: same times?         |  30 random pairs, openrouteservice
        v                                        v
     the margin is enough               ratio of our time to theirs
```

The diagram reads from top to bottom. At the top are the files from which the script assembles everything by itself: the zone around the municipality, the roads and stations in it, the graph and the time from the nearest station to every node. Then each building is joined by a straight line to the nearest node of the graph and gets its time. If no road leads from the stations to that node, the building goes into the list "no road reaches it". At the bottom are two checks. On the left: the same calculation with a 30 km margin; if not one time has changed, the 20 km margin is enough. On the right: we send 30 random "station–building" pairs to the routing service and compare its time with ours.

Step by step:

1. **The house and the road.** Each building to the nearest node of the graph, through a spatial index.
2. **The building times script.** The whole way from the files to the layer, with the margin in a single line.
3. **Houses without a road.** Who they are, and why.
4. **Is the margin enough.** The same calculation with a 30 km margin.
5. **A check with the routing service.** The rule is written down before the draw; the request to the service is made from Python.

The new skill of the lesson is a request to a service on the internet straight from Python, and an honest check by a rule written down in advance. Everything else is assembled from what we can already do.

The check of the lesson: all 4183 buildings have a time or the entry "no road reaches it"; with a 30 km margin not one time changes; not one ratio of our time to the time of the service falls outside the limits of 1/10 to 10.

## Data for this lesson

| Data | Source | What we take |
|---|---|---|
| Residential buildings with bands | the layer `buildings_bands` in `output/buildings.gpkg`, from the cadastre [1] | 4183 buildings: `localId`, `numberOfDwellings`, `band` |
| Roads | the OpenStreetMap extract for Asturias, Geofabrik, data up to 13.12.2026 [2] | lines with the tag `highway` |
| Stations | the fire stations table `data/fire_stations.csv` | service, hours, point |
| Routing service time | openrouteservice, HeiGIT, profile `driving-hgv`, requests on 26.12.2026 [3, 4] | the time by road for 30 pairs |

Data at the start of the calculation:

| Layer or file | Where | What it holds |
|---|---|---|
| `boundary` | `output/boundary.gpkg` | the boundary of Lena, EPSG:25830 |
| `buildings_bands` | `output/buildings.gpkg` | 4183 residential buildings with the distance to the line and the band, EPSG:25830 |
| `parishes` | `output/parishes.gpkg` | the 24 parishes of Lena, name field `topo_ofi` |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | the OpenStreetMap extract |
| `fire_stations.csv` | `linereach_lena/data` | 21 stations |
| `road_speeds.csv`, `checks.csv` | `linereach/config` | speeds by road class; sample size, seed and threshold of the checks |

## Building block 1. The house and the road

A house does not stand on the road. To give it a time, we have to join it to the road network. We join each building by a straight line to the **nearest node** of the graph, the nearest end or bend of a road, and take the time of that node. The straight path from the house to the node is not part of the time: this is one more reason why our time is a lower bound, as the tool's assumptions say [5].

We take the same building point we used for the band map: the point on surface of the outline, `native:pointonsurface`, which is always inside the building.

How do we find the nearest node among almost three hundred thousand? Going through all the nodes for each of the 4183 buildings takes a long time. We already have a tool for this: the **spatial index** `QgsSpatialIndex`. It sorts the features into cells and answers the question "who is closest to this point" without going through them all. We built one for the lines when we searched for the nearest line to each building. Now we build the same for the nodes of the graph: we make a points layer in memory from the nodes, each point with a field `node` holding the number of the node, and an index on this layer.

We could tie a house not to a node but to the nearest point of the nearest road, the way the graph director ties the stations. But for that the director inserts each point into the graph: it finds its segment, splits it and adds a new node. For three stations this goes unnoticed; for four thousand buildings it takes a long time, while a spatial index is built once and answers at once. And there is little to gain: road nodes stand close together, at every end and bend, so the nearest node is almost always near the nearest point of the road. How near, the script calculates for itself: it writes the distance from the building to its node into the field `access_m` and prints the middle of the list. If it is a few metres, the difference in time is seconds, and the node is enough.

**In short:** each building is joined by a straight line to the nearest node of the graph, found with a spatial index, and gets the time of that node.

## Building block 2. The building times script

Until now we have had two scripts: the roads script (roads from the extract) and the travel time script (the time at every node of the graph). To check the margin we need to repeat the whole calculation with another zone: 30 km instead of 20. If the zone is set by a single line, and the script assembles the roads, the stations and the graph by itself from the files, repeating the calculation means changing one number. That is how we build the building times script: all the steps we have already made separately, in one file, with the margin in the setting `margin_m`.

We create the file `08_03_building_times.py` in the folder `linereach_lena/scripts` and type:

```python
# Travel time from the nearest fire station to every residential building, by day and by night,
# for a zone of roads and stations margin_m around the municipality,
# saved to output/buildings.gpkg as the layer buildings_time_<margin in km>km.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers boundary and buildings_bands in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv);
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateTransform, QgsFeature, QgsGeometry, QgsProject, QgsSpatialIndex,
                       QgsVectorLayer)

import linereach_core as core

# Take the data
service = "SEPA"                         # the fire service responsible for the municipality
margin_m = 20000                         # roads and stations are taken up to this distance from the boundary
target_crs = "EPSG:25830"

project = QgsProject.instance()
home = Path(project.homePath())
osm_file = home / "data" / "asturias-latest.osm.pbf"
stations_file = home / "data" / "fire_stations.csv"
speeds_file = home.parent / "linereach" / "config" / "road_speeds.csv"
output_file = home / "output" / "buildings.gpkg"
output_name = f"buildings_time_{margin_m // 1000}km"
speeds = core.read_speeds(speeds_file)

# Check the input
layers = {}
for name in ["boundary", "buildings_bands", "parishes"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
boundary, buildings, parishes = layers["boundary"], layers["buildings_bands"], layers["parishes"]
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
stations = QgsVectorLayer(f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326",
                          "fire_stations", "delimitedtext")
if not stations.isValid():
    raise ValueError(f"the table {stations_file.name} did not open as a layer")

# Select: the zone, its roads with speeds, its stations
zone = processing.run("native:buffer", {
    "INPUT": boundary,
    "DISTANCE": margin_m,
    "SEGMENTS": 5,
    "OUTPUT": "memory:",
})["OUTPUT"]
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
classes = ", ".join(f"'{road_class}'" for road_class in speeds)   # 'motorway', 'motorway_link', ...
roads = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": f'"highway" IN ({classes})',
    "OUTPUT": "memory:",
})["OUTPUT"]
roads = processing.run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
roads = processing.run("native:clip", {"INPUT": roads, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
for name, tag in [("maxspeed", "maxspeed"), ("oneway", "oneway")]:
    roads = processing.run("native:fieldcalculator", {
        "INPUT": roads,
        "FIELD_NAME": name,
        "FIELD_TYPE": 2,                 # 2: text
        "FIELD_LENGTH": 20,
        "FORMULA": f"""hstore_to_map("other_tags")['{tag}']""",
        "OUTPUT": "memory:",
    })["OUTPUT"]
roads = processing.run("native:fieldcalculator", {
    "INPUT": roads,
    "FIELD_NAME": "speed_kmh",
    "FIELD_TYPE": 0,                     # 0: decimal number
    "FIELD_LENGTH": 6,
    "FIELD_PRECISION": 1,
    "FORMULA": "NULL",                   # filled below by the rule of the core
    "OUTPUT": "memory:",
})["OUTPUT"]
speed_position = roads.fields().indexOf("speed_kmh")
roads.dataProvider().changeAttributeValues(
    {road.id(): {speed_position: core.road_speed(road["highway"], road["maxspeed"], speeds)} for road in roads.getFeatures()})

municipality = next(boundary.getFeatures()).geometry()
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
chosen = {}                              # station name -> (point in metres, staffed 24 h?)
for station in stations.getFeatures():
    point = to_utm.transform(station.geometry().asPoint())
    if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
        chosen[station["name"]] = (point, station["hours"] == "24 h")
if not chosen:
    raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
names = list(chosen)
night_names = [name for name in names if chosen[name][1]]
print(f"zone {margin_m / 1000:.0f} km: {roads.featureCount()} road segments; stations by day {names}, by night {night_names}")

# Calculate: the graph, the time from each station to every node
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                  QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
director.addStrategy(QgsNetworkSpeedStrategy(speed_position, 0, 1000 / 3600))   # cost: seconds
builder = QgsGraphBuilder(roads.crs())
tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
graph = builder.graph()
seconds = {}                             # station name -> seconds to every node
for name, tied in zip(names, tied_points):
    tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
    seconds[name] = cost
print(f"graph: {graph.vertexCount()} nodes, {graph.edgeCount()} edges")


def nearest_station(node: int, station_names: list[str]) -> tuple[float | None, str | None]:
    """Minutes from the nearest of these stations to the node, and its name; (None, None) if no road leads there."""
    if not station_names:
        return None, None
    best = min((seconds[name][node], name) for name in station_names)
    if best[0] == float("inf"):
        return None, None
    return best[0] / 60, best[1]


# Calculate: every building joined to the nearest node of the graph in a straight line
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    feature = QgsFeature(nodes.fields())
    feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
    feature.setAttributes([node])
    node_features.append(feature)
nodes.dataProvider().addFeatures(node_features)
node_index = QgsSpatialIndex(nodes.getFeatures())

points = processing.run("native:pointonsurface", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
results = {}                             # localId -> (minutes day, station day, minutes night, station night, access m, road x, road y)
for building in points.getFeatures():
    point = building.geometry().asPoint()
    nearest_node = nodes.getFeature(node_index.nearestNeighbor(point, 1)[0])
    node = nearest_node["node"]
    road_point = nearest_node.geometry().asPoint()
    minutes_day, station_day = nearest_station(node, names)
    minutes_night, station_night = nearest_station(node, night_names)
    results[building["localId"]] = (minutes_day, station_day, minutes_night, station_night,
                                    point.distance(road_point), road_point.x(), road_point.y())

new_fields = [("minutes_day", 0, 8, 2), ("station_day", 2, 40, 0), ("minutes_night", 0, 8, 2), ("station_night", 2, 40, 0),
              ("access_m", 0, 8, 1), ("road_x", 0, 12, 2), ("road_y", 0, 12, 2)]   # name, type, length, precision
layer = buildings
for name, field_type, length, precision in new_fields:
    layer = processing.run("native:fieldcalculator", {
        "INPUT": layer,
        "FIELD_NAME": name,
        "FIELD_TYPE": field_type,         # 0: decimal number, 2: text
        "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision,
        "FORMULA": "NULL",                # empty for now, filled from results below
        "OUTPUT": "memory:",
    })["OUTPUT"]
buildings_time = layer
buildings_time.setName(output_name)
positions = [buildings_time.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in buildings_time.getFeatures():
    changes[feature.id()] = dict(zip(positions, results[feature["localId"]]))
buildings_time.dataProvider().changeAttributeValues(changes)

# Check the result
if len(results) != buildings.featureCount():
    raise ValueError(f"{len(results)} results for {buildings.featureCount()} buildings")
reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is not None]
not_reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is None]
minutes = sorted(f["minutes_day"] for f in reached)
print(f"{output_name}: {buildings_time.featureCount()} buildings, {len(reached)} with a travel time, {len(not_reached)} that no road from a station reaches")
print(f"by day: median {minutes[len(minutes) // 2]:.1f} min, longest {minutes[-1]:.1f} min; "
      f"stations {sorted({f['station_day'] for f in reached})}")
print(f"buildings whose night time differs from the day time: {sum(1 for f in reached if f['minutes_night'] != f['minutes_day'])}")
print(f"distance from the building to its node: median {sorted(f['access_m'] for f in buildings_time.getFeatures())[buildings_time.featureCount() // 2]:.1f} m")
for f in not_reached:                    # listed one by one, never dropped
    parish = [p["topo_ofi"] for p in parishes.getFeatures() if p.geometry().contains(f.geometry().pointOnSurface())]
    print(f"  not reached: parish {parish[0] if parish else 'none'}, band {f['band']}, "
          f"{f['numberOfDwellings']} dwellings, {f['access_m']:.0f} m from its node")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_time],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {output_name}")

if project.mapLayersByName(output_name):
    print(f"the project already has the layer {output_name}: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername={output_name}", output_name, "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer {output_name} did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: {output_name}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

We save. The script is long, but almost all of it is familiar: these are steps we have already made:

| Part of the script | Where we know it from |
|---|---|
| zone: `native:buffer` around the boundary by `margin_m` | this is how we built the 1 km and 20 km zones around Lena |
| roads: selection by class, transformation into EPSG:25830, clipping to the zone, the tags `maxspeed` and `oneway`, the speed by the core rule | the roads script, now inside this script; the two tags are taken out in one loop |
| stations: service and margin | the fire stations table and the travel time script |
| graph, tying the stations, `dijkstra` from each station, `nearest_station` | the travel time script |
| new fields, `changeAttributeValues`, `native:package` | the distance script |

Not much is new:

| Line | What it does |
|---|---|
| `output_name = f"buildings_time_{margin_m // 1000}km"` | the name of the layer depends on the margin: `buildings_time_20km`, `buildings_time_30km`; `//` is whole-number division |
| `nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", ...)` | a points layer in memory with the field `node`: a whole number, the number of the graph node |
| `node_index = QgsSpatialIndex(nodes.getFeatures())` | a spatial index on the nodes |
| `node_index.nearestNeighbor(point, 1)[0]` | the number of the feature of the nodes layer nearest to the building point |
| `nodes.getFeature(...)["node"]` | from that feature, the number of the graph node |
| `point.distance(road_point)` | the straight-line distance from the building point to its node, the field `access_m` |
| `road_point.x(), road_point.y()` | the coordinates of the node: the point on the road where the building is joined to the network; needed for the check |
| `dict(zip(positions, results[...]))` | a dictionary "field number → value": `zip` lays out the seven values of the building over the seven field numbers |
| `nearest_station(node, night_names)` with an empty list | if there are no round-the-clock stations in the zone at night, the night time is empty |
| `for f in not_reached:` … `print(f"  not reached: ...")` | houses without a road are not thrown away but printed one by one: parish, band, dwellings, distance to the node |
| `p.geometry().contains(f.geometry().pointOnSurface())` | the parish within which the building point lies |

What is not in the output: neither `localId` nor the coordinates of the buildings. The numbers and points stay in the layer on our computer; the printout and everything that is published are totals only.

We run it (**Run Script**):

```
zone 20 km: 22197 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 294341 nodes, 579160 edges
buildings_time_20km: 4183 buildings, 4174 with a travel time, 9 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 11.0 m
  not reached: parish POLA, LA, band 5, 1 dwellings, 11 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 8 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 18 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 21 m from its node
  not reached: parish POLA, LA, band 5, 2 dwellings, 43 m from its node
  not reached: parish POLA, LA, band 5, 5 dwellings, 34 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 21 m from its node
  not reached: parish POLA, LA, band 5, 8 dwellings, 18 m from its node
  not reached: parish POLA, LA, band 5, 12 dwellings, 20 m from its node
saved: buildings.gpkg, layer buildings_time_20km
added to the project: buildings_time_20km, 4183 features, EPSG:25830
```

The script assembled by itself the same 22,197 road segments and the same graph as the roads script and the travel time script: this is also a check that the steps were carried over correctly. Of the 4183 residential buildings, 4174 have a time. The middle of the list is 12.1 minutes, the longest 27.6 minutes; the nearest station for all of them is Mieres. Night does not differ from day. The median distance of a building from its node is 11 m: even along a residential street at 30 km/h that is about a second of driving, so tying to the node hardly changes the time. And the 9 buildings that no road from the stations reaches are all in the parish of La Pola, all in the fifth band, more than 100 m from the lines.

```{figure} ../images/ch08-03-buildings-time.png
:alt: A QGIS map: the layer `buildings_time_20km` over the boundary `boundary`, at the scale of the whole of Lena; the layer `buildings_time_20km` can be seen in the Layers panel. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

A QGIS map: the layer `buildings_time_20km` over the boundary `boundary`, at the scale of the whole of Lena; the layer `buildings_time_20km` can be seen in the Layers panel. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

**In short:** the building times script assembles the zone, the roads, the stations and the graph by itself and gives each building the time of its nearest node; houses without a road are printed one by one.

## Building block 3. Houses without a road

Nine buildings in La Pola, the main town of Lena, and no road to them? In a town where there are roads at every step, this is suspicious. We look at what they are tied to. The script left in the console the building times layer `buildings_time` and the roads layer of the zone `roads`:

```python
not_reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is None]
```

```python
sum(f["numberOfDwellings"] for f in not_reached)
```

```
32
```

The nine buildings hold 32 dwellings. How many nodes are they tied to?

```python
len({(f["road_x"], f["road_y"]) for f in not_reached})
```

```
2
```

A set of pairs of node coordinates: all nine buildings are tied to just two nodes. What road is at the first of them?

```python
[(road["highway"], round(road.geometry().length(), 1)) for road in roads.getFeatures() if road.geometry().distance(QgsGeometry.fromPointXY(QgsPointXY(not_reached[0]["road_x"], not_reached[0]["road_y"]))) < 0.5]
```

```
[('residential', 8.7)]
```

A bit of residential street 8.7 m long. The second node is most likely its other end; we check that in a moment. Why is there no path to it from the stations? We look at which OpenStreetMap lines pass through our two nodes: of all classes, not only those that got into the graph. For this we make a points layer in memory from the two nodes, as we made the nodes layer:

```python
ends = QgsVectorLayer(f"Point?crs={target_crs}", "ends", "memory")
```

```python
for x, y in {(f["road_x"], f["road_y"]) for f in not_reached}:
    end = QgsFeature()
    end.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
    added = ends.dataProvider().addFeature(end)

```

After the last line of the loop we press **Enter** once more, on an empty line. `addFeature` adds one feature; it answers `True`, and so that the console does not print this at each step, we keep the answer in `added`.

```python
ends.featureCount()
```

```
2
```

Around each node we draw a circle of 1 m, and from the extract `osm` (the script left it in the console: all the lines of Asturias, of all classes) we select the lines that intersect these circles. Selection by location is `native:extractbylocation`, `PREDICATE` 0 meaning "intersects"; QGIS itself reconciles the coordinate systems of the layer in degrees and the circles in metres:

```python
around = processing.run("native:buffer", {"INPUT": ends, "DISTANCE": 1, "SEGMENTS": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
touching = processing.run("native:extractbylocation", {"INPUT": osm, "PREDICATE": [0], "INTERSECT": around, "OUTPUT": "memory:"})["OUTPUT"]
```

The selection runs over the whole extract, for a few seconds.

```python
sorted((line["highway"], line["osm_id"]) for line in touching.getFeatures())
```

```
[('pedestrian', '95851636'), ('pedestrian', '95851644'), ('residential', '436447816')]
```

Three lines: the bit of residential street itself and two pedestrian streets, `highway=pedestrian` [6]. The residential street is in the list only once, so the second node stands on the same bit of street as the first. The number `osm_id` is the number of the line in OpenStreetMap; with it any of them can be opened on openstreetmap.org. But our speeds file has no class `pedestrian`, so the pedestrian streets are not in the graph, and the bit between them was left as an island. The nine buildings stand next to this pedestrian area, and the node nearest to them is on the island.

What this means. It is not an error in the code: the code did exactly what the speeds file tells it. It is a consequence of our choice of road classes. In real life a fire engine in an emergency may drive into a pedestrian street if it is wide enough, or it may not. Deciding whether to add pedestrian streets with a speed of their own means changing the settings of the tool, and such a decision is recorded with its date before the calculation over all the municipalities. For now the result is honest: 9 buildings, 32 dwellings, are in the list "no road from the stations reaches it", rather than thrown away or given an invented time.

**In short:** all 9 houses without a road stand next to the pedestrian area of La Pola: the piece of street nearest to them is connected to the network only by pedestrian streets, which are not in the speeds file.

## Building block 4. Is the margin enough

We take the stations and roads within 20 km of the boundary. What if some house can be reached faster from a station more than 20 km away, or along a road that leaves the zone? The rule of the tool, written in assumption A6: recalculate with a 30 km margin; if even one time changes, the margin was not enough [5].

In the building times script the margin is a single line. We change it:

```python
margin_m = 30000                         # roads and stations are taken up to this distance from the boundary
```

We save and run it (**Run Script**):

```
zone 30 km: 36075 road segments; stations by day ['Caso', 'Grado', 'La Morgal (Llanera)', 'Mieres', 'Proaza', 'San Martín del Rey Aurelio', 'Somiedo'], by night ['Grado', 'La Morgal (Llanera)', 'Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 478960 nodes, 944327 edges
buildings_time_30km: 4183 buildings, 4174 with a travel time, 9 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 11.0 m
```

Then come the same nine `not reached` lines as with the 20 km margin, and the lines about saving the layer `buildings_time_30km`.

With a 30 km margin the calculation has 36,075 road segments and seven stations by day: Caso, Grado, La Morgal and Somiedo have joined the three from before. At night, five: Caso and Somiedo are closed at night. But the totals are the same. We compare each building:

```python
day_20 = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_20km")[0].getFeatures()}
```

```python
day_30 = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_30km")[0].getFeatures()}
```

```python
sum(1 for local_id in day_20 if day_20[local_id] != day_30[local_id])
```

```
0
```

Not one of the 4183 buildings has changed its time. The 20 km margin is enough for Lena. We set `margin_m = 20000` back in the script and save it: from here on we work with the 20 km margin.

**In short:** the margin is set by a single line; with 30 km not one time changed, so 20 km is enough.

## Building block 5. A check with the routing service

**What we check, and why.** Our time is the result of our rules: road class, speed, graph. The "Travel time" rule from the tool's check rules: compare our time with an independent routing service, openrouteservice, on 30 random "station–building" pairs; failure if even one pair differs by more than a factor of 10, an order of magnitude [5]. The service also works on OpenStreetMap roads, so it checks our graph, algorithm and speeds, but not the roads themselves; this is stated in the rules and said wherever the result is shown.

**The rule before the draw.** Which 30 pairs do we take? If we choose them ourselves, we may unwittingly choose convenient ones. So the pairs are chosen by chance: a **random number generator** with a given **seed**. The seed is the number the generator starts from; with the same seed it gives the same sequence every time, and anyone can repeat the draw. So exactly how to draw the pairs, what to send to the service and what counts as failure, we write into the check rules and publish before the draw and before the first request to the service. The seed is already in the checks file: we added the line `travel_time,seed,20261226` in the preparation.

**What we send.** The service's terms forbid passing on personal data [3]. A house is someone's home, so we send neither the building, nor its number, nor its coordinates. Each request has two points: the station and the road node to which the building is tied, the very point to which we calculate the time. The service's answer is, under its terms, licensed CC BY-SA 4.0, with the attribution "© openrouteservice by HeiGIT | Data from OpenStreetMap" [3]. The profile is `driving-hgv`, a heavy goods vehicle: the main fire engine, a tanker with a pump, is a lorry. Assumption A7 of the tool says so, and the speeds in the speeds file are the limits for lorries [5]. The free plan allows 2000 route requests a day and 40 a minute [4]; we send one request every two seconds.

**We write down the rule and publish it.** In the check rules file `CHECKS.md` in the tool folder, at the end of the section `## Changes to these rules`, we add an entry:

```
- **26 December 2026.** Travel time: how the pairs are drawn and compared, fixed and published before the draw and before any request to openrouteservice. Population: the residential buildings of the municipality whose travel time the tool computed (buildings that no road reaches are listed separately and are not drawn). Each building is joined to the nearest road in a straight line (`docs/ASSUMPTIONS.md`, A6); its travel time is the time by road from the nearest station of the responsible service, by day, to that point on the road. The identifiers (`localId`) of the population are sorted, and 30 are drawn with `random.Random(seed).sample` in Python 3.12 (the Python of QGIS 4.4), seed 20261226 (`config/checks.csv`). For each pair one request is sent to openrouteservice Directions V2, profile `driving-hgv` (a fire engine is a lorry, assumption A7), from the point of the station to the point on the road where the building is joined; no building coordinate or identifier is sent (data register, D8). The ratio of the tool's time to the time of openrouteservice is computed for each pair. Failure, as fixed on 16 December 2026: any ratio above 10 or below 1/10. The ratios are reported as a distribution (minimum, median, maximum) together with the pairs on which openrouteservice returns no route. The first draw is made on Lena, the exploratory municipality, and its result is reported as exploratory. Limit, as stated on 4 December 2026: openrouteservice also uses OpenStreetMap roads, so the check tests the graph, the algorithm and the speeds, not the road data.
```

We go through what we wrote. We draw from the residential buildings that have a time; buildings without a road go into a separate list and are not part of the draw. We sort the cadastral references and draw 30 with `random.Random(seed).sample`, seed 20261226. For each pair, one request to the routing service, profile `driving-hgv`, from the point of the station to the point on the road where the building is joined; we send neither coordinates nor numbers of buildings. For each pair we calculate the ratio of our time to the time of the service. Failure is any ratio above 10 or below 1/10, as recorded on 16 December. We show the ratios as a distribution (smallest, middle, largest) and name the pairs for which the service gave no route. The first draw is made on Lena, the exploratory municipality, and its result is called just that: exploratory. And the limit of the check: the service also works on OpenStreetMap roads, so it checks the graph, the algorithm and the speeds, but not the roads themselves.

The two dates in the entry, 16 and 4 December, point to earlier entries in the check rules of LineReach [5]. On 16 December the sample sizes and the thresholds were fixed: for us these are the lines `travel_time,pairs` and `travel_time,max_ratio` of the checks file. And on 4 December the check of the time by a formula was replaced by the comparison with a routing service, and the limit of this check was named then; in our `CHECKS.md` it stands as a separate sentence under the table of rules.

**We record the service in the data register.** The entry also points to `data register, D8`. We promised to record the conditions of the service in the data register when we got to travel time, and they have to be recorded before the first request. We open `docs/DATA.md` and add three lines. The service has the number D8, as in the register of LineReach: there D6 is, as in ours, the fire stations table, and D7 is taken by the INE census, which we have not reached yet.

In the table "Sources", after the row D6:

```
| D8 | openrouteservice, HeiGIT | travel times for the check "Travel time" | public API with a personal key | terms of use and request limits to be read and recorded before the first request |
```

In the section "Attribution":

```
- D8: as the terms of service ask: `© openrouteservice by HeiGIT | Data from OpenStreetMap`, linked to [openstreetmap.org/copyright](https://openstreetmap.org/copyright); the travel times received are licensed under CC BY-SA 4.0
```

In the section "Conditions", the conditions themselves [3, 4]; instead of `2026-12-26` we put the day on which we read them ourselves:

```
- **D8.** HeiGIT terms of service and plans, read on 2026-12-26 (account.heigit.org, "Terms of Service" and "Plans"). Free Standard plan: Directions V2 at most 2,000 requests a day and 40 a minute; requests are sent at most one every 2 seconds. The terms forbid transmitting personal data: no building, no building identifier and no building coordinate is sent. Each request carries two points only: the fire station and the point on the road where the building is joined to the road network, which is also the end point of the travel time computed by the tool. Results from openrouteservice are licensed under CC BY-SA 4.0; the travel times received are kept with that licence and attribution. HeiGIT advises against openrouteservice as the primary or sole source for emergency routing; it is used here only as an independent check of the tool, never as its input.
```

In the licence column of the first line there is not a licence but a commitment: to read and record the conditions before the first request. The line in "Conditions" keeps it. The version line under the title of the file: the number goes up by one and the date is today's; ours goes from `Version 0.8` to `Version 0.9`.

We save all three files (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and publish them before the draw, with commands we already know:

```
git add config/checks.csv CHECKS.md docs/DATA.md
git commit -m "Travel time check: how the 30 pairs are drawn and compared, fixed before the draw; openrouteservice terms (D8)"
git push
```

The date of the commit on GitHub is evidence that the seed and the rule appeared before the draw. Only after this do we draw the pairs.

We read the settings of the check from the checks file. The file is a CSV table, and we read it with the familiar `csv.DictReader`:

```python
import csv, json, random, ssl, time, urllib.request
```

```python
import certifi
```

`json`, `random`, `ssl`, `time` and `urllib.request` are part of Python itself; `certifi` comes with the Python of QGIS. What each one does, we see where it is needed.

```python
checks_file = Path(project.homePath()).parent / "linereach" / "config" / "checks.csv"
```

```python
settings = {(row["check"], row["parameter"]): row["value"] for row in csv.DictReader(open(checks_file, encoding="utf-8"))}
```

A dictionary whose key is a "check, parameter" pair and whose value is the text from the column `value`.

```python
pairs, seed, max_ratio = int(settings[("travel_time", "pairs")]), int(settings[("travel_time", "seed")]), float(settings[("travel_time", "max_ratio")])
```

```python
pairs, seed, max_ratio
```

```
(30, 20261226, 10.0)
```

30 pairs, seed 20261226, threshold a factor of 10.

**The draw.**

```python
buildings_time = project.mapLayersByName("buildings_time_20km")[0]
```

```python
reached = {f["localId"]: f for f in buildings_time.getFeatures() if f["minutes_day"] is not None}
```

```python
drawn = random.Random(seed).sample(sorted(reached), pairs)
```

`random.Random(seed)` is a generator with our seed; `.sample(list, 30)` is 30 different elements of the list, chosen by chance. We sort the list of identifiers so that the draw does not depend on the order in which the layer gives out the buildings.

```python
len(reached), len(drawn)
```

```
(4174, 30)
```

We drew from the 4174 buildings with a time; the 9 without a road are not part of the draw, as the rule says.

**Points for the request.** The service expects longitude and latitude in degrees. The station points come from the fire stations table; the nodes of the buildings are in EPSG:25830, and we transform them into degrees:

```python
stations = QgsVectorLayer(f"{(Path(project.homePath()) / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
station_points = {s["name"]: s.geometry().asPoint() for s in stations.getFeatures()}
```

```python
to_degrees = QgsCoordinateTransform(buildings_time.crs(), stations.crs(), project)
```

**The request to the service.** Before, we asked a web service for data by building an address with parameters, and QGIS opened the answer as a layer by itself. The routing service works differently: it is sent a **POST request**, a letter with an address, headers and a body. The body is the points of the route in **JSON** format, a text notation for dictionaries and lists, almost the same as in Python. The header `Authorization` holds our key. The answer of the service is also JSON.

```python
key = (Path(project.homePath()) / "data" / "ors_api_key.txt").read_text(encoding="utf-8").strip()
```

We read the key from the file and never print it. `strip()` removes the line break at the end.

```python
url = "https://api.heigit.org/openrouteservice/v2/directions/driving-hgv"
```

The address of the routing service for the profile `driving-hgv`. The old address, api.openrouteservice.org, is no longer served [7].

```python
context = ssl.create_default_context(cafile=certifi.where())
```

The connection to the service is a secure connection (`https`). For Python to trust that the real service is at the other end, it needs a list of trusted certificate authorities. `certifi` provides it: `certifi.where()` is the path to the file that holds the list. `ssl.create_default_context` builds the secure connection settings, and the parameter `cafile=` tells it to take the list from that file. Without this line the Python of QGIS on macOS may refuse to connect.

Now the function for one request. We paste it whole and, after the last line, press **Enter** once more, on an empty line:

```python
def ors_minutes(start, end):
    """Minutes by road from start to end (points in degrees) according to openrouteservice, profile driving-hgv."""
    body = json.dumps({"coordinates": [[start.x(), start.y()], [end.x(), end.y()]]}).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={"Authorization": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, context=context, timeout=60) as response:
            answer = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            message = json.loads(error.read().decode("utf-8"))["error"]["message"]
        except (ValueError, KeyError, TypeError):
            message = error.reason       # no message in the usual place: the short name of the error
        print(f"  openrouteservice: HTTP {error.code}, {message}")
        return None
    return answer["routes"][0]["summary"]["duration"] / 60

```

| Line | What it does |
|---|---|
| `json.dumps({...})` | Python dictionary → JSON text: `{"coordinates": [[longitude, latitude], [longitude, latitude]]}` |
| `.encode("utf-8")` | text → bytes: bytes are what travel over the network |
| `urllib.request.Request(url, data=body, headers={...})` | the request: address, body and headers; if there is a body, it is a POST |
| `"Content-Type": "application/json"` | the header "the body is JSON" |
| `urllib.request.urlopen(request, context=context, timeout=60)` | send and get the answer; wait no more than 60 seconds |
| `json.loads(response.read().decode("utf-8"))` | the bytes of the answer → text → Python dictionary |
| `try:` … `except urllib.error.HTTPError as error:` | if the service answers with an error (for example, "no route"), do not stop but print its message and return `None` |
| `json.loads(error.read().decode("utf-8"))["error"]["message"]` | the error answer is JSON too: the text of the message is under the keys `error` and `message` |
| `except (ValueError, KeyError, TypeError):` … `message = error.reason` | if the answer has another shape (it is not JSON, or the message is not there), we take the short name of the error sent by the server, for example `Forbidden` |
| `error.code` | the number of the error, for example 404 |
| `answer["routes"][0]["summary"]["duration"]` | in the answer: the first route, its summary, the duration in seconds |

`try` / `except` means "try this; and if such-and-such an error happens, do that". Without it, the first pair without a route would stop the whole check, and the remaining pairs would be left without an answer. Inside the handler there is one more `try`, a smaller one. The brackets after its `except` name three kinds of error at once, and any of them means the same thing: the message is not in the usual place.

**Thirty requests.**

```python
rows = []
```

```python
for number, local_id in enumerate(drawn, start=1):
    building = reached[local_id]
    road_point = to_degrees.transform(QgsPointXY(building["road_x"], building["road_y"]))
    ors = ors_minutes(station_points[building["station_day"]], road_point)
    rows.append({"pair": number, "localId": local_id, "station": building["station_day"], "tool_min": round(building["minutes_day"], 2),
                 "ors_min": round(ors, 2) if ors else None, "ratio": round(building["minutes_day"] / ors, 3) if ors else None})
    time.sleep(2)

```

```
  openrouteservice: HTTP 404, Could not find routable point within a radius of 350.0 meters of specified coordinate 1: -5.8289994 43.1130091.
```

For each pair: the node of the building in degrees, a request from its nearest station to the node, and a row of the table with our time, the time of the service and their ratio. `time.sleep(2)` waits two seconds before the next request. The whole check takes a little over a minute.

One answer is a 404 error: for the lorry profile, the service found no road within 350 m of point number 1, our node (the points are counted from zero: 0 is the station, 1 the node). The coordinates in the service's message are those of the road node, not of the house. So the service considers this road unsuitable for a lorry, and we consider it suitable.

```python
len(rows)
```

```
30
```

```python
[row["pair"] for row in rows if row["ratio"] is None]
```

```
[21]
```

Without an answer: pair 21. The other 29:

```python
ratios = sorted(row["ratio"] for row in rows if row["ratio"] is not None)
```

```python
ratios[0], ratios[len(ratios) // 2], ratios[-1]
```

```
(0.528, 0.715, 1.011)
```

The ratio of our time to the time of the service runs from 0.528 to 1.011, with 0.715 in the middle: our time is usually 20–50% shorter.

```python
[row["pair"] for row in rows if row["ratio"] is not None and (row["ratio"] > max_ratio or row["ratio"] < 1 / max_ratio)]
```

```
[]
```

Not one pair outside the limits of 1/10 to 10. By the rule, the check is **not failed**. We look at the pairs themselves:

```python
[(row["pair"], row["tool_min"], row["ors_min"]) for row in rows]
```

```
[(1, 8.22, 11.99), (2, 12.27, 15.62), (3, 13.82, 18.05), (4, 17.16, 23.99), (5, 17.93, 26.45), (6, 9.78, 15.29), (7, 5.75, 10.9), (8, 12.15, 15.2), (9, 25.25, 31.97), (10, 7.63, 10.16), (11, 25.93, 37.89), (12, 17.61, 23.73), (13, 23.09, 33.29), (14, 8.23, 11.97), (15, 17.65, 22.12), (16, 12.27, 15.62), (17, 9.74, 15.16), (18, 21.29, 27.2), (19, 12.14, 15.19), (20, 6.91, 11.37), (21, 16.49, None), (22, 12.75, 17.2), (23, 6.43, 9.75), (24, 10.7, 18.37), (25, 8.25, 11.46), (26, 8.38, 11.84), (27, 15.0, 19.44), (28, 11.54, 11.42), (29, 8.21, 11.91), (30, 8.32, 12.03)]
```

The third number in each triple is the routing service's time: © openrouteservice by HeiGIT | Data from [OpenStreetMap](https://openstreetmap.org/copyright), licence CC BY-SA 4.0 [3].

Our time is shorter for 28 pairs of the 29, and only for pair 28 is it longer, by 0.12 minutes. That is how it should be: we calculate at the speed limits for lorries, without traffic lights, turns or acceleration, which gives a lower bound, as the assumptions say [5]. The service takes more into account, and its time is closer to an ordinary journey. One time several times the other: no; a difference of 20–50%: yes, and it has to be stated whenever we show the time.

We save the check table:

```python
check_file = Path(project.homePath()) / "output" / "travel_time_check.csv"
```

```python
writer_file = open(check_file, "w", encoding="utf-8", newline="")
```

```python
writer = csv.DictWriter(writer_file, fieldnames=list(rows[0]))
```

```python
writer.writeheader()
```

```
45
```

```python
writer.writerows(rows)
```

```python
writer_file.close()
```

`csv.DictWriter` is the partner of the familiar `csv.DictReader`: it writes dictionary rows to a CSV. `fieldnames` is the order of the columns, the keys of the first row; `writeheader()` writes the header row and answers with the number of characters written: 45, which is the 43 characters of the header and two invisible end-of-line characters; `writerows(rows)` writes all the rows; `close()` closes the file, and everything written ends up on disk. The table contains `localId`, so it stays on our computer in the folder `output` and is not published; only the totals are published.

**We record the result.** We reread the entry about the rule: it says that the building is joined "to the nearest road". More precisely, to the nearest node of the graph: the node stands on the road, and it is the node we sent to the service. We do not edit the entry made before the draw, since its whole point is that it was published earlier; we write the clarification as a separate entry, together with the result. At the end of the same section of `CHECKS.md` we add:

```
- **26 December 2026.** Travel time: clarification of the entry above, written after the draw and the requests. The tool joins each building to the nearest node of the road graph (a road end or bend), which lies on a road, rather than to the nearest point of the nearest road; the node is the "point on the road where the building is joined" sent to openrouteservice. In Lena the median distance from a building to its node is 11.0 m. Result of the first draw (Lena, exploratory): openrouteservice returned a route for 29 of the 30 pairs; for pair 21 it found no routable point for the profile `driving-hgv` within 350 m of the point on the road. The ratios of the tool's time to the time of openrouteservice run from 0.528 to 1.011, median 0.715; none is above 10 or below 1/10, so the check is not failed. The tool's times are shorter than those of openrouteservice for 28 of the 29 pairs, as expected of a lower bound at legal speed limits (assumptions A6 and A7).
```

We record the same clarification in the tool's assumptions. We open `docs/ASSUMPTIONS.md`, section `## A6. Travel time is a lower bound`, the first paragraph. There are three edits.

**The first: the first sentence.** In it the building is joined "to the nearest road"; we write it exactly, to the nearest node of the graph, and record the measured median distance to the node.

Before:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined to the nearest road in a straight line.
```

After:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined in a straight line to the nearest node of the road graph (a road end or bend; in Lena the median distance is 11.0 m).
```

The median `11.0 m` is that of our run; the building times script prints it in the line `distance from the building to its node`.

**The second: a new sentence at the end of the paragraph.** After the last sentence of the paragraph, `Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened.`, and a space, we add the sentence about the houses without a road:

```markdown
Buildings that no road reaches are listed one by one, not dropped.
```

**The third: the version line.** The version line under the title of the file: the number goes up by one and the date is today's; ours goes from `Version 0.6` to `Version 0.7`.

One last line remains, in the data register. In `docs/DATA.md`, in the table "Downloads", we add the row D8: what we asked the service for, when, and where the answer is kept. The dates and figures in it are those of our run; another run has its own:

```
| D8 | openrouteservice Directions V2, profile `driving-hgv`, 30 requests for the check "Travel time" (`CHECKS.md`, 26 December 2026) | the state of the service on the day of the requests | 2026-12-26 | terms read on 2026-12-26 (Conditions, D8); address `https://api.heigit.org/openrouteservice/v2/directions/driving-hgv`; 29 routes, one pair without a route; the times received (CC BY-SA 4.0) are kept in `output/travel_time_check.csv` of the workspace, with the building identifiers, and are not published in this folder |
```

We save the three files and publish them:

```
git add CHECKS.md docs/ASSUMPTIONS.md docs/DATA.md
git commit -m "Travel time check on Lena: result; buildings joined to the nearest node of the road graph"
git push
```

**In short:** 30 pairs drawn by chance by a rule written down in advance; the request to the service is a POST with a JSON body and the key in a header; 29 of the 30 compared, ratios from 0.53 to 1.01: the check is not failed.

## Checking the result a second way

The whole lesson is a check. We put together what we checked, and how:

| What | How | Result |
|---|---|---|
| not one building lost | count: 4174 with a time + 9 without a road = 4183 | it adds up |
| the script assembled the same roads and graph | 22,197 segments, 294,341 nodes, as in the roads script and the travel time script | it matches |
| tying to a node, not to a point on the road | the distance from the building to the node, `access_m` | median 11 m, about a second of driving |
| why 9 buildings have no road | the OpenStreetMap lines at the two nodes of their segment | only pedestrian streets, a class not in the speeds file |
| the 20 km margin | recalculation with 30 km | not one time changed |
| the time from the graph | the routing service, 30 random pairs | 29 pairs, ratios 0.528–1.011; no failure |

## Did you know

The routing service we used to check the time is almost twenty years old: openrouteservice has been running since April 2008, and it is made by the HeiGIT institute in Heidelberg [8]. Its routing engine is built on a fork of GraphHopper, another open router working on OpenStreetMap data [8]. Our calculation and the service stand on the same OpenStreetMap roads but calculate over them differently: that is why the comparison tests our way of calculating, not the roads themselves.

## Programmer's secrets

**The rule before the result.** We wrote down how to draw the pairs and what counts as failure, and published it before the draw. Otherwise there always remains the suspicion that the rule was fitted to the result.

**A seed makes chance repeatable.** With the same seed and the same list, the draw gives the same 30 pairs to anyone who repeats it.

**One setting, one calculation.** The margin is a single line in the script. Checking 30 km means changing one number, not rewriting code.

**Only what is necessary for someone else's service.** No houses, no numbers, no coordinates: only the station and the point on the road. The key is in a separate file, outside the repository, and is never printed.

**An error from the service is also a result.** A pair without a route does not stop the check and is not quietly thrown away: it is named and counted separately.

## New terms

| Term | What it means |
|---|---|
| nearest node | the end or bend of a road nearest to the building; the building gets its time |
| `access_m` | the straight-line distance from the building to its node; not part of the time |
| margin | the distance from the boundary of the municipality within which roads and stations are taken |
| routing service, openrouteservice | an open service by HeiGIT that calculates routes over OpenStreetMap |
| profile `driving-hgv` | a route for a heavy goods vehicle |
| random number generator, seed | `random.Random(seed)`: with the same seed, the same sequence |
| `.sample(list, n)` | n different elements of a list, chosen by chance |
| POST request, request body, header | a request to a service with the data in the body and the accompanying details in the headers |
| JSON, `json.dumps`, `json.loads` | a text notation for dictionaries and lists; dictionary → text and text → dictionary |
| `urllib.request.Request`, `urlopen` | build a request and send it |
| `ssl`, `certifi` | a secure connection, and the list of trusted certificate authorities |
| `try` / `except` | try something, and on such-and-such an error do something else |
| `time.sleep(seconds)` | wait |
| `csv.DictWriter` | write dictionary rows to a CSV |

## If something goes wrong

**`KeyError: ('travel_time', 'seed')`**: the checks file has no seed line. We add it, as in the preparation, and save the file.

**`ModuleNotFoundError: No module named 'linereach_core'`** when the script is run: QGIS was restarted, and the tool folder is not in the list of places where Python looks for modules. We run the two console entries from the preparation: `tool_folder = …` and `sys.path.append(…)`.

**`openrouteservice: HTTP 401, Unauthorized`** or **`openrouteservice: HTTP 403, Forbidden`** in each of the 30 lines: the service did not accept the key, because the key file is empty, the key was not copied in full, or the daily limit of requests is used up [9]. We open `ors_api_key.txt`: it should hold a single line with the key, without spaces or quotes, copied with the button on the account page.

**`openrouteservice: HTTP 410, Gone`**: the request went to the old address api.openrouteservice.org. It has to be `https://api.heigit.org/openrouteservice/v2/directions/driving-hgv`.

**`openrouteservice: HTTP 429, …`**: too many requests in a minute [9]. We keep `time.sleep(2)`.

**`urllib.error.URLError` with the words `CERTIFICATE_VERIFY_FAILED`**: Python could not verify that the service is genuine. We check that the request goes with `context=context`, where `context` is built from `certifi`.

**`ValueError: the project has no layer parishes`**: we add the parishes layer from `output/parishes.gpkg`, as in the preparation.

**The service's time for some pair is not the one in the lesson: it differs by a fraction of a minute**: the service may have updated its roads from OpenStreetMap. The rule of the check does not change because of this: it compares the order of magnitude.

## Your data

**Another municipality.** We run the building times script and look at the houses without a road: where they are, which roads they are tied to, which road classes are missing from the speeds file.

**Another margin.** We recalculate with 30 km. If the time has changed, we increase the margin further and record how much was needed.

**A check of our own.** We write down the rule and the seed before the draw, draw the pairs and compare with the routing service. No houses and no house numbers in the requests.

## Three questions to think about

1. Why were nine houses in La Pola left without a time, although there are roads all around?

:::{dropdown} Answer
Their nearest node is on a bit of street 8.7 m long that is connected to the network only by pedestrian streets. The speeds file has no class `pedestrian`, so the pedestrian streets are not in the graph, and the bit of street was left as an island.
:::

2. Why write down and publish the seed of the draw before it is made?

:::{dropdown} Answer
With the same seed anyone can repeat the same draw and get the same pairs; and a rule written down in advance cannot be fitted to the result.
:::

3. Why is our time almost always shorter than the time of the routing service, and is that bad?

:::{dropdown} Answer
We calculate at the speed limits for lorries, without traffic lights, turns or acceleration: this is a lower bound. It is not bad, as long as we say so: the travel time is no less than ours. A failure would be a difference of an order of magnitude.
:::

## Three exercises

1. How many residential buildings of Lena are within 15 minutes of the nearest station?

:::{dropdown} Answer
In the console: `sum(1 for f in reached.values() if f["minutes_day"] <= 15)` → `2827` of 4174, about two thirds.
:::

2. In the small graph A, B, C, D with the costs A–B 5, A–C 2, C–B 2, B–D 4, C–D 7, the road A–C has become slower: 5 minutes instead of 2. What is now the fastest time from A to D, and by which path? First in your head.

:::{dropdown} Answer
B: directly 5, or through C 5 + 2 = 7, so 5, directly. D: through B 5 + 4 = 9, through C 5 + 7 = 12, so 9, by the path A–B–D.

Now with the computer. We build the same small graph, but with a cost of 5 on the road A–C, and ask for the time from A to each node. `[1]` takes the second table, the times, from the answer of `dijkstra`; the nodes go in the order A, B, C, D, so the time to D is the last number:

```python
from qgis.analysis import QgsGraph, QgsGraphAnalyzer
```

```python
toy2 = QgsGraph()
```

```python
for x, y in [(0, 0), (2, 0), (1, 1), (3, 1)]:
    vertex = toy2.addVertex(QgsPointXY(x, y))

```

```python
for start, end, minutes in [(0, 1, 5), (0, 2, 5), (2, 1, 2), (1, 3, 4), (2, 3, 7)]:
    edge = toy2.addEdge(start, end, [minutes])
    edge = toy2.addEdge(end, start, [minutes])

```

```python
QgsGraphAnalyzer.dijkstra(toy2, 0, 0)[1]
```

```
[0.0, 5.0, 5.0, 9.0]
```
:::

3. What speed will the rule `road_speed` give for a `residential` street with a `maxspeed` sign of 30?

:::{dropdown} Answer
The limit for the class is 50 km/h; the sign is stricter: 30 km/h. In the console, after loading the core and the speeds file: `core.road_speed("residential", "30", speeds)` → `30.0`.
:::

## Notes and sources

1. Dirección General del Catastro, INSPIRE Buildings, Lena, release of 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
2. OpenStreetMap, Geofabrik extract for Asturias, data up to 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
3. HeiGIT, Terms of Service: personal data must not be passed on; the attribution "© openrouteservice by HeiGIT | Data from OpenStreetMap"; results under CC BY-SA 4.0; not to be used as the primary source for emergency navigation; read on 26.12.2026. <https://account.heigit.org/info/tos>
4. HeiGIT, Plans: the free Standard plan, Directions V2: 2000 requests a day, 40 a minute; read on 26.12.2026. <https://account.heigit.org/info/plans>
5. LineReach: the check rules `CHECKS.md` (the "Travel time" check, entries of 4, 16 and 26 December 2026), `config/checks.csv`; the assumptions `docs/ASSUMPTIONS.md`, A6 and A7; the data register `docs/DATA.md`, D8. <https://github.com/ElviraGD-lab/linereach>
6. OpenStreetMap Wiki, Tag:highway=pedestrian: pedestrian street. <https://wiki.openstreetmap.org/wiki/Tag:highway%3Dpedestrian>
7. openrouteservice forum, "Deprecating api.openrouteservice.org in favour of api.heigit.org": the new address api.heigit.org/openrouteservice/v2/directions. <https://ask.openrouteservice.org/t/deprecating-api-openrouteservice-org-in-favour-of-api-heigit-org/7912>
8. OpenStreetMap Wiki, OpenRouteService: online since April 2008, developed by HeiGIT; uses a fork of GraphHopper. <https://wiki.openstreetmap.org/wiki/OpenRouteService>
9. HeiGIT Account: the registration page Sign Up (one account and one free key per person) and the page FAQ and Contact (the key is copied with the button on the account page, Account Dashboard; error 403 means the daily limit is used up or the key was sent wrongly, 429 means too many requests); read on 27.12.2026. <https://account.heigit.org/signup> ; <https://account.heigit.org/info/faq-and-contact>
10. The answers were obtained by us on 26.12.2026: the console and the script in QGIS 4.4.0 (macOS); the requests to openrouteservice on 26.12.2026. The lines for the errors 401, 403 and 410 in the section "If something goes wrong" come from requests without a key, with a wrong key and to the old address, on 27.12.2026.
