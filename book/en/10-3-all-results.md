---
title: "All the results in one run"
---

## Where we left off

LineReach is installed in QGIS as a plugin, but so far it can do one thing: the algorithm "Distance to power lines" calculates the distance from each residential building to the nearest line, and the distance band. Everything else (the travel time, the urgency class, the line sections, the table by parish, the completeness map and the grid) we calculated with scripts in the workspace `linereach_lena`. The scripts know our project by its names: the layer `boundary`, the layer `parishes`, the file `data/asturias-latest.osm.pbf`. In another municipality they will not run until they are rewritten.

Today the calculations of the scripts move into the tool folder and become one algorithm of the plugin: what goes in are the layers a person chooses, and what comes out is a folder with the six outputs of the specification. There are no new calculations: we have already written and checked every block of code. What is new is the way a block is unhooked from our project. At the end we compare: a run of the plugin must give the same numbers for Lena as the scripts gave, building by building.

Files of the lesson. There are four new names:

| File | What we call it | What it is |
|---|---|---|
| `linereach/linereach_results.py` | **results module** | new file: one function for each calculation that works with layers |
| `linereach/linereach_municipality.py` | **module of the general algorithm** | new file: the algorithm "All results for one municipality" |
| `linereach_lena/output/lena_0_4/` | **results folder** | new folder: everything the run wrote for Lena in QGIS 4.4 |
| `linereach_lena/output/lena_0_4_qgis344/` | **results folder of QGIS 3.44** | the same from QGIS 3.44, for comparison |

The files we edit today:

| File | What changes in it | Where in the lesson |
|---|---|---|
| the algorithm module `linereach/linereach_algorithm.py` | five small edits | building block 6 |
| the plugin description file `linereach/metadata.txt` | the description and the version | the section "Version 0.4" |
| `linereach/README.md` | four rows of the table of files and the line about the version | the section "Version 0.4" |
| the changelog `linereach/CHANGELOG.md` | the entry for version 0.4 | the section "Version 0.4" |

The core `linereach_core.py` and the QGIS layer module `linereach_qgis.py` do not change.

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The tool's specification has six outputs: the buildings, the line sections, the table by parts of the municipality, the grid, the map of the completeness of the line data and the run report [1]. We have all six for Lena. But the acceptance condition in the same specification is something else: the tool must run on a second municipality, Cabrales, without a single change to the code. The scripts cannot do that; the algorithm will be able to.

At the same time we keep a promise from the tool's assumptions: the conductors inside substations, which OpenStreetMap marks `line=busbar` and `line=bay`, do not go into the calculation, and the report says how many were taken out [2]. Until now this was only written down.

After the lesson version 0.4 is ready.

## Preparation

**QGIS 4.4** is open with the project `linereach_lena.qgz`. The project has the layers needed for the run and for the comparison: `boundary`, `residential_buildings`, `lines_btn`, `lines_osm`, `lines_ideas`, `parishes`, and also the results of the scripts, `buildings_urgency`, `line_sections` and `grid_1km`.

**The tool folder is clean.** In the VS Code terminal, from the folder `linereach`:

```
git status
```

The answer is `nothing to commit, working tree clean`.

**The run takes about a minute and a half**, and the QGIS window freezes for that time. That is how it should be; why, we see in building block 7.

## What we want to know

How to make one algorithm for any municipality out of six scripts tied to one project, and whether its result for Lena coincides with the result of the scripts.

The picture of the lesson:

```
     scripts of the working folder                 the tool folder
  08_03_building_times.py   ----------+
  09_01_urgency.py          ----------+     linereach_results.py
  06_02_bands_table.py      ----------+---> one function for each calculation:
  06_08_line_completeness.py ---------+     layers in, layers and numbers out
  10_01_grid.py             ----------+               |
                                                      v
  layers chosen by a person  ----------->  linereach_municipality.py
  (boundary, buildings, lines, roads,      the algorithm "All results for one municipality"
   fire stations, sub-areas)                          |
                                                      v
                                           a folder with the six outputs:
                                           buildings.gpkg  sections.gpkg  table_by_subarea.csv
                                           grid.gpkg + 2 rasters  completeness.gpkg  run_report.txt
```

The diagram reads from left to right and from top to bottom. The calculation of each script becomes a function of the results module: it receives layers and settings and gives back layers and numbers. The algorithm receives the layers from a person, calls the functions in turn and writes the results into a folder.

Eleven building blocks:

1. **From a script to a function.** Three rules of the move, and two helpers.
2. **Lines inside substations.** The filter of overhead lines.
3. **The travel time.**
4. **Urgency and sections.**
5. **The table, completeness, the grid.**
6. **Edits of the algorithm module.**
7. **The general algorithm.**
8. **The reading check, tests, recording, the archive.**
9. **Installing, and a trial of the filter.**
10. **The run on Lena.**
11. **QGIS 3.44.**

We do not type the code of building blocks 1–5 and 7 again: these are blocks of our scripts, and they come into the lesson as ready parts. We paste each part into the file and read it: where it comes from and what has changed in it.

The check of the lesson: for all 4183 buildings of Lena the distance, the band, the time, the class and the section from the plugin coincide with the result of the scripts; the sections, the grid and the table coincide; QGIS 3.44 and 4.4 give the same.

## Data for this lesson

There are no new data. The run takes the same layers and files that the scripts took: the boundary and the parishes of Asturias [3], the residential buildings of the cadastre [4], the BTN [5] and OpenStreetMap lines, the roads from the OpenStreetMap extract for Asturias [6] and our fire stations table `data/fire_stations.csv`.

## Building block 1. From a script to a function

A script and a function calculate the same thing, but they find out differently what to calculate on and where to put the result. There are three rules for the move.

| In the script | In the function | Why |
|---|---|---|
| a layer is taken from the project by its name: `project.mapLayersByName("boundary")` | a layer comes as an argument: `boundary` | everyone names their layers differently |
| a file is taken by its path from the project folder | the file is already open as a layer, or read as settings, and comes as an argument | the function does not know where things are |
| totals are printed, a layer is saved to a file and added to the project | a layer and numbers are given back with `return` | what to print and where to save is decided by whoever called it |

There is also a fourth difference, and it concerns the buildings. The scripts recognised a building by its cadastral reference `localId`: they calculated a dictionary "reference → values" and then laid the values out into the layer by reference. The field `localId` exists in the Spanish cadastre and nowhere else, and the specification says that the code holds nothing that is true for only one place [1]. In QGIS, every feature of any layer has a number of its own: `feature.id()`. The functions use it.

Hence an order that is the same in all the functions: first we make a copy of the layer with empty new fields, then we go through the features of this copy, calculate the values and keep them by `id()`, and then we write them in one action. Two actions from this order, adding a field and writing values, were repeated dozens of times in the scripts. In the results module they are written once, as two small functions.

We create the file `linereach_results.py` in the folder `linereach`: in VS Code, a click on the folder `linereach`, the button **New File…**, the name `linereach_results.py`, **Enter**. The first part of the file:

```python
"""LineReach results: the calculations of the tool that work with layers, one function for each result.

A module: it only defines functions, and prints nothing.
A function takes layers and settings and gives back layers and numbers. It knows nothing about the project,
about the files of a run or about the place: everything that depends on the place comes in as an argument.
All layers must be in the projected CRS of the run.
"""

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsGeometry,
                       QgsProject, QgsRectangle, QgsSpatialIndex, QgsVectorLayer)

from . import linereach_core as core
from . import linereach_qgis

SUBSTATION_LINES = ["busbar", "bay"]     # OpenStreetMap values of the tag line: conductors inside substations


def add_field(layer, name: str, field_type: int, length: int, precision: int, formula: str = "NULL"):
    """A copy of the layer in memory with one more field. field_type: 0 decimal number, 1 whole number, 2 text."""
    return processing.run("native:fieldcalculator", {
        "INPUT": layer, "FIELD_NAME": name, "FIELD_TYPE": field_type, "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision, "FORMULA": formula, "OUTPUT": "memory:"})["OUTPUT"]


def fill_fields(layer, names: list[str], values: dict) -> None:
    """Write values into the named fields of a memory layer. values: feature id -> list of values, in the order of names."""
    positions = [layer.fields().indexOf(name) for name in names]
    layer.dataProvider().changeAttributeValues(
        {feature_id: dict(zip(positions, row)) for feature_id, row in values.items()})
```

| What | Where it comes from and why |
|---|---|
| the module header | states the main rule: a function receives layers and gives back layers and numbers; all the layers are in the coordinate system of the run |
| the `import` block | the same classes that were in the headers of the time, urgency and grid scripts |
| `from . import linereach_core as core` | the module lives in a package and takes its neighbours through a dot |
| `SUBSTATION_LINES` | two values of the OpenStreetMap tag `line`; building block 2 is about them |
| `add_field` | one call of the algorithm `native:fieldcalculator`: a copy of the layer in memory with a new field. The numbers of the field type are the same as in the scripts: 0 is a decimal number, 1 a whole number, 2 text. The default formula is `"NULL"`: the field is empty |
| `fill_fields` | writing values into a layer: `values` is a dictionary "feature number → list of values", `names` the names of the fields in the same order. Inside are the same `indexOf`, `zip` and `changeAttributeValues` as in the scripts |

After the first part we leave two empty lines. The same after each following part, if it ends a function: there are two empty lines between functions.

**How to paste the parts.** On a new empty line VS Code puts the cursor at an indent by itself, where by its reckoning the code will continue. If a part is pasted from such a place, its first line gets this indent on top of its own, while the other lines land correctly, and the difference is hardly visible to the eye. So before each paste we put the cursor, with a click, at the very beginning of the empty line and look at the status bar at the bottom of the window: it should say `Col 1`. After pasting we compare the indent of the first line of the part with the lesson.

**In short:** a function receives layers as arguments and gives back the result; buildings are told apart by `id()`, not by a cadastre field; adding a field and writing values are taken out into `add_field` and `fill_fields`.

## Building block 2. Lines inside substations

In OpenStreetMap an overhead line is recorded with the tag `power=line` or `power=minor_line`. But the short conductors inside substations are marked with the same `power=line`: busbars (`line=busbar`) and bays (`line=bay`). A house next to a substation would turn out to be "near a line", although there is no line above it. The tool's assumptions record that such conductors are excluded [2]. We write this into the code.

Where to look for the OpenStreetMap tag `line` depends on the layer. A layer read from the OpenStreetMap extract keeps the rare tags in one text field, `other_tags`, of the form `"line"=>"busbar","power"=>"line"`. The tag is got out of it by the expression function `hstore_to_map`; we have already used it to get `maxspeed`. A layer prepared by hand may have an ordinary field `line`. The BTN layer has neither, and there is nothing to take out of it.

The second part of the file is two functions:

```python
def overhead_filter(layer) -> str:
    """Expression that leaves out the conductors inside substations of an OpenStreetMap layer.

    A layer read from an OpenStreetMap extract keeps the tag line inside the field other_tags;
    a layer prepared by hand may have a field line. A layer with neither field gets an empty expression.
    """
    names = layer.fields().names()
    if "line" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce("line", '') NOT IN ({values})"""
    if "other_tags" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ({values})"""
    return ""


def overhead_lines(layer):
    """The layer without the conductors inside substations, and the number of lines left out."""
    expression = overhead_filter(layer)
    if not expression:
        return layer, 0
    kept = processing.run("native:extractbyexpression", {
        "INPUT": layer, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
    kept.setName(layer.name())
    return kept, layer.featureCount() - kept.featureCount()
```

`overhead_filter` gives back the text of a QGIS expression by which a line stays in the calculation. For a layer with the field `other_tags` it is: `coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ('busbar', 'bay')`.

We read it from the inside out. `hstore_to_map("other_tags")['line']` is the value of the tag `line`; an ordinary line has no such tag, and the answer is empty, `NULL`. Comparing `NULL` with anything gives neither "yes" nor "no" but `NULL` again, and the filter would lose such a line. So the value is wrapped in `coalesce(..., '')`: the answer of this function is the first non-empty value of those listed [7]: the tag itself, and if there is none, empty text. `NOT IN ('busbar', 'bay')` means "not one of the two".

`overhead_lines` applies the expression with the algorithm `native:extractbyexpression` and gives back two values: the layer of the remaining lines and the number of lines taken out. If the expression is empty, the layer is given back as it was.

**In short:** we recognise substation conductors by the OpenStreetMap tag `line`; `overhead_filter` builds an expression to suit the fields of the layer, and `overhead_lines` takes the lines out and counts them.

## Building block 3. The travel time

The third part is the start of the function `travel_times`: the zone, the roads with their speeds, the fire stations. This is the block "Take the data" of the building times script `08_03_building_times.py`.

```python
def travel_times(buildings, boundary, roads_osm, stations, service: str, margin_m: float, speeds: dict):
    """Travel time from the nearest fire station of the service to every building, by day and by night.

    roads_osm: the layer lines of an OpenStreetMap extract (fields highway and other_tags).
    stations: points with the fields name, service and hours ("24 h" for a station staffed at night).
    Gives back the buildings with seven new fields, and the numbers for the run report.
    """
    crs = buildings.crs()

    # Select: the zone, its roads with speeds, its stations
    zone = processing.run("native:buffer", {
        "INPUT": boundary, "DISTANCE": margin_m, "SEGMENTS": 5, "OUTPUT": "memory:"})["OUTPUT"]
    classes = ", ".join(f"'{road_class}'" for road_class in speeds)
    roads = processing.run("native:extractbyexpression", {
        "INPUT": roads_osm, "EXPRESSION": f'"highway" IN ({classes})', "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:clip", {"INPUT": roads, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
    for tag in ["maxspeed", "oneway"]:
        roads = add_field(roads, tag, 2, 20, 0, f"""hstore_to_map("other_tags")['{tag}']""")
    roads = add_field(roads, "speed_kmh", 0, 6, 1)
    fill_fields(roads, ["speed_kmh"], {
        road.id(): [core.road_speed(road["highway"], road["maxspeed"], speeds)] for road in roads.getFeatures()})

    municipality = next(boundary.getFeatures()).geometry()
    to_crs = QgsCoordinateTransform(stations.crs(), crs, QgsProject.instance())
    chosen = {}                              # station name -> (point in metres, staffed 24 h?)
    for station in stations.getFeatures():
        point = to_crs.transform(station.geometry().asPoint())
        if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
            chosen[station["name"]] = (point, station["hours"] == "24 h")
    if not chosen:
        raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
    names = list(chosen)
    night_names = [name for name in names if chosen[name][1]]
```

| In the script | In the function |
|---|---|
| `boundary` and `buildings` are layers of the project | the arguments `boundary` and `buildings` |
| `osm = QgsVectorLayer(f"{osm_file}\|layername=lines", ...)` | the argument `roads_osm`: the layer `lines` of the OpenStreetMap extract is already open |
| `stations` is opened from `fire_stations.csv` | the argument `stations`: a points layer with the fields `name`, `service`, `hours` |
| `service`, `margin_m`, `speeds` are settings at the start of the script | arguments |
| `target_crs = "EPSG:25830"` | `crs = buildings.crs()`: the coordinate system of the run is the one the buildings came in |
| the fields `maxspeed`, `oneway`, `speed_kmh`: three calls of `native:fieldcalculator` | three calls of `add_field` |
| the speed is written with `changeAttributeValues` | with `fill_fields` |
| `print(...)` about the zone and the stations | no printing: the numbers are given back at the end |

The calculation itself is as before: the zone is a buffer of the boundary by `margin_m`; the roads are the classes from the speeds file, in the coordinate system of the run, clipped by the zone; the speed of each segment is the core rule `core.road_speed`; the stations are only those of the right service and no farther than `margin_m` from the boundary.

The fourth part is the continuation of the same function: the graph, the time from each station, the tying of the buildings. This part starts with four spaces, because it is inside the function. We put the cursor at the beginning of the empty line under the third part, in the first column (`Col 1` in the status bar), and paste; between the third and the fourth part there is one empty line.

```python
    # Calculate: the graph, the time from each station to every node
    director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                      QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
    director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))   # cost: seconds
    builder = QgsGraphBuilder(crs)
    tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
    graph = builder.graph()
    seconds = {}                             # station name -> seconds to every node
    for name, tied in zip(names, tied_points):
        tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
        seconds[name] = cost

    def nearest_station(node: int, station_names: list[str]) -> tuple[float | None, str | None]:
        """Minutes from the nearest of these stations to the node, and its name; (None, None) if no road leads there."""
        if not station_names:
            return None, None
        best = min((seconds[name][node], name) for name in station_names)
        if best[0] == float("inf"):
            return None, None
        return best[0] / 60, best[1]

    # Calculate: every building joined in a straight line to the nearest node that a station reaches
    nodes = QgsVectorLayer(f"Point?crs={crs.authid()}&field=node:integer", "nodes", "memory")
    node_features = []
    for node in range(graph.vertexCount()):
        if nearest_station(node, names)[0] is None:
            continue                         # no road from a station leads to this node
        feature = QgsFeature(nodes.fields())
        feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
        feature.setAttributes([node])
        node_features.append(feature)
    nodes.dataProvider().addFeatures(node_features)
    node_index = QgsSpatialIndex(nodes.getFeatures())

    new_fields = [("minutes_day", 0, 8, 2), ("station_day", 2, 40, 0), ("minutes_night", 0, 8, 2), ("station_night", 2, 40, 0),
                  ("access_m", 0, 8, 1), ("road_x", 0, 12, 2), ("road_y", 0, 12, 2)]   # name, type, length, precision
    result = buildings
    for name, field_type, length, precision in new_fields:
        result = add_field(result, name, field_type, length, precision)
    values = {}                              # feature id -> the seven values
    for building in result.getFeatures():
        point = building.geometry().pointOnSurface().asPoint()
        nearest_node = nodes.getFeature(node_index.nearestNeighbor(point, 1)[0])
        node = nearest_node["node"]
        road_point = nearest_node.geometry().asPoint()
        minutes_day, station_day = nearest_station(node, names)
        minutes_night, station_night = nearest_station(node, night_names)
        values[building.id()] = [minutes_day, station_day, minutes_night, station_night,
                                 point.distance(road_point), road_point.x(), road_point.y()]
    fill_fields(result, [name for name, _, _, _ in new_fields], values)

    numbers = {"road segments": roads.featureCount(), "stations by day": names, "stations by night": night_names,
               "graph nodes": graph.vertexCount(), "graph edges": graph.edgeCount(),
               "buildings with a travel time": sum(1 for row in values.values() if row[0] is not None)}
    return result, numbers
```

| In the script | In the function |
|---|---|
| `def nearest_station(...)` stands separately in the script | the same function stands inside `travel_times`, with an indent |
| `points = processing.run("native:pointonsurface", ...)`, then a dictionary by `localId` | the point is taken from the building itself: `building.geometry().pointOnSurface().asPoint()`; the dictionary `values` is by `building.id()` |
| seven empty fields, then writing by `localId` | seven calls of `add_field`, then one `fill_fields` |
| printing the totals and the list of buildings without a time | the dictionary `numbers`: the numbers for the run report |
| saving into `buildings.gpkg` and adding to the project | `return result, numbers` |

A function inside a function is new. `nearest_station` is written inside `travel_times`, and so it sees its names: the dictionary `seconds` does not have to be passed to it as an argument. Outside `travel_times` this function does not exist. This is what is done with a helper that is needed in one place and relies on what has already been calculated there.

`return result, numbers` gives back two values at once, separated by a comma; whoever calls it takes them in the same way, separated by a comma: `layer, time_numbers = results.travel_times(...)`.

**In short:** `travel_times` is the block of the building times script; the layers and settings come as arguments, the buildings are told apart by `id()`, and instead of printing and saving there is a layer and a dictionary of numbers.

## Building block 4. Urgency and sections

The fifth part is the start of the function `urgency_and_sections`: the lines are cut into sections. This is the block of the urgency script `09_01_urgency.py`.

```python
def urgency_and_sections(buildings, line_layers: list, section_m: float, bands: list, urgency: dict, dwellings_field: str):
    """Urgency class of every building, and the lines cut into sections with the buildings near them.

    buildings must have the fields distance_m, band and minutes_night.
    Gives back the buildings with the fields urgency and section, the layer of sections, and the numbers for the run report.
    """
    crs = buildings.crs()
    last_band = bands[-1].band               # beyond its lower boundary a building is not near a line

    # Calculate: the lines cut into sections
    parts = []
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": section_m, "OUTPUT": "memory:"})["OUTPUT"]
        parts.append(add_field(pieces, "line_source", 2, 40, 0, f"'{layer.name()}'"))
    sections = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    sections = processing.run("native:retainfields", {"INPUT": sections, "FIELDS": ["line_source"], "OUTPUT": "memory:"})["OUTPUT"]
    new_fields = [("section", 1, 6, 0, "$id"), ("length_m", 0, 8, 1, "length($geometry)"), ("buildings", 1, 6, 0, "0"),
                  ("dwellings", 1, 6, 0, "0"), ("longest_min", 0, 8, 2, "NULL"), ("urgency", 1, 1, 0, "NULL")]
    for name, field_type, length, precision, formula in new_fields:
        sections = add_field(sections, name, field_type, length, precision, formula)
    sections.setName("line_sections")
```

| In the script | In the function |
|---|---|
| two layers by name: `[("lines_btn", "BTN"), ("lines_osm", "OSM")]` | the list of layers `line_layers`, however many there are |
| the source of a section is `'BTN'` or `'OSM'` | the name of the layer: `f"'{layer.name()}'"` |
| `section_m`, `bands`, `urgency` come from the start of the script | arguments |
| `numberOfDwellings` | the argument `dwellings_field`: the name of the field with the number of dwellings |

The last row of the table is the same rule as with `localId`. `numberOfDwellings` is the name of a field in the cadastre; buildings from another source will have another name, and a person will name it in the algorithm window.

The sixth part is the continuation of the function: the class of every building, and the counters of the sections. We paste from the first column, after one empty line:

```python
    # Calculate: the class of every building, and its section if it is near a line
    result = add_field(add_field(buildings, "urgency", 1, 6, 0), "section", 1, 6, 0)
    result.setName("buildings")
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = QgsSpatialIndex(sections.getFeatures(), flags=flags)
    section_of_id = {section.id(): section["section"] for section in sections.getFeatures()}
    values = {}                              # feature id -> [urgency class, section or None]
    groups = {}                              # section -> [buildings, dwellings, longest minutes, most urgent class]
    largest_difference = 0
    for building in result.getFeatures():
        urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)
        if urgency_class is None:
            raise ValueError("a building has no urgency class: check its band and the urgency matrix")
        section = None
        if building["band"] < last_band:
            distance, section_id = linereach_qgis.nearest_line(index, building.geometry())
            largest_difference = max(largest_difference, abs(distance - building["distance_m"]))
            section = section_of_id[section_id]
            group = groups.setdefault(section, [0, 0, None, 5])
            group[0] += 1
            group[1] += building[dwellings_field]
            if building["minutes_night"] is not None and (group[2] is None or building["minutes_night"] > group[2]):
                group[2] = building["minutes_night"]
            group[3] = min(group[3], urgency_class)
        values[building.id()] = [urgency_class, section]
    fill_fields(result, ["urgency", "section"], values)
    fill_fields(sections, ["buildings", "dwellings", "longest_min", "urgency"], {
        section.id(): groups[section["section"]] for section in sections.getFeatures() if section["section"] in groups})

    # Check the result
    if largest_difference > 0.006:
        raise ValueError(f"the nearest section is {largest_difference:.3f} m off the distance to the nearest line")
    near = sum(1 for row in values.values() if row[1] is not None)
    by_class = {}                            # class -> [buildings, dwellings]
    for building in result.getFeatures():
        row = by_class.setdefault(building["urgency"], [0, 0])
        row[0] += 1
        row[1] += building[dwellings_field]
    numbers = {"buildings near a line": near, "sections": sections.featureCount(),
               "sections with buildings": len(groups), "by class": by_class}
    return result, sections, numbers
```

| In the script | In the function |
|---|---|
| the dictionary `building_values` by `localId` | the dictionary `values` by `building.id()` |
| `building["numberOfDwellings"]` | `building[dwellings_field]` |
| a building without a class is checked after the loop | it is checked at once, in the loop: `raise ValueError(...)` |
| printing the classes with the small numbers hidden | the dictionary `by_class` is given back as it is; what to show from it is decided by the algorithm |
| two files and two layers into the project | `return result, sections, numbers` |

The check "the nearest section is the nearest line" stayed inside: if the distance to the section differs from the recorded distance to the line by more than 6 mm, the function stops.

**In short:** `urgency_and_sections` is the block of the urgency script; there can be any number of line layers, and the dwellings field is named by an argument.

## Building block 5. The table, completeness, the grid

Three functions, three parts in a row.

The seventh part is the table by parts of the municipality, the block of the table script `06_02_bands_table.py`:

```python
def table_by_subarea(buildings, subareas, name_field: str, bands: list, dwellings_field: str, min_buildings: int):
    """Buildings and dwellings by sub-area and distance band, with the small numbers hidden.

    A building belongs to the sub-area with which it overlaps most. Gives back the rows of the table
    (one for every sub-area and band) and the numbers for the run report.
    """
    joined = processing.run("native:joinattributesbylocation", {
        "INPUT": buildings, "JOIN": subareas, "PREDICATE": [0],      # 0: intersects
        "JOIN_FIELDS": [name_field], "METHOD": 2,                    # 2: the sub-area with the largest overlap
        "DISCARD_NONMATCHING": False, "PREFIX": "subarea_", "OUTPUT": "memory:"})["OUTPUT"]
    cells = {}                               # (sub-area, band) -> [buildings, dwellings]
    for feature in joined.getFeatures():
        row = cells.setdefault((feature["subarea_" + name_field], feature["band"]), [0, 0])
        row[0] += 1
        row[1] += feature[dwellings_field]
    names = sorted(feature[name_field] for feature in subareas.getFeatures()) + [None]   # None: outside every sub-area
    band_numbers = [band.band for band in bands]
    hidden = core.cells_to_hide(cells, names, band_numbers, min_buildings)
    table = []
    for name in names:
        for band in bands:
            n_buildings, n_dwellings = cells.get((name, band.band), [0, 0])
            is_hidden = (name, band.band) in hidden
            table.append({
                "sub_area": name if name is not None else "outside every sub-area",
                "band": band.band,
                "band_label": band.label,
                "buildings": "" if is_hidden else n_buildings,
                "dwellings": "" if is_hidden else n_dwellings,
                "hidden": "yes" if is_hidden else "no",
            })
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the table do not add up to the buildings of the layer")
    return table, {"rows": len(table), "hidden rows": len(hidden)}
```

| In the script | In the function |
|---|---|
| the layer `parishes`, the fields `code` and `topo_ofi` | any polygon layer `subareas`, and the name of the field with the name, `name_field` |
| the rows of the table: `parish_code`, `parish`, ... | `sub_area`, `band`, `band_label`, `buildings`, `dwellings`, `hidden` |
| writing the CSV | `return table, ...`: a list of rows; the file will be written by the algorithm |

The rule is the same: a building belongs to the part it overlaps most, and the small numbers are hidden by `core.cells_to_hide`. The parishes have become "parts": in another municipality they may be districts or census tracts.

The eighth part is the completeness map, the block of the completeness script `06_08_line_completeness.py`:

```python
def completeness(line_layers: list, boundary, piece_m: float, tolerance_m: float):
    """Completeness map of the line data: every line cut into pieces, each piece with the number of layers
    that hold a line within the tolerance of its middle. Only the pieces inside the boundary are kept.
    Gives back the layer and the kilometres by layer and number of layers.
    """
    crs = boundary.crs()
    municipality = next(boundary.getFeatures()).geometry()
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = {layer.name(): QgsSpatialIndex(layer.getFeatures(), flags=flags) for layer in line_layers}
    parts = []
    kilometres = {}                          # (layer name, number of layers) -> km
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": piece_m, "OUTPUT": "memory:"})["OUTPUT"]
        pieces = add_field(add_field(pieces, "source", 2, 40, 0), "on_maps", 1, 1, 0)
        values = {}
        for piece in pieces.getFeatures():
            geometry = piece.geometry()
            middle = geometry.interpolate(geometry.length() / 2)
            if not municipality.contains(middle):
                continue                     # outside the municipality: the other layers may be cut off there
            count = 1 + sum(1 for other in index
                            if other != layer.name() and linereach_qgis.nearest_line(index[other], middle)[0] <= tolerance_m)
            values[piece.id()] = [layer.name(), count]
            key = (layer.name(), count)
            kilometres[key] = kilometres.get(key, 0) + geometry.length() / 1000
        fill_fields(pieces, ["source", "on_maps"], values)
        parts.append(pieces)
    merged = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:extractbyexpression", {
        "INPUT": merged, "EXPRESSION": '"on_maps" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:retainfields", {
        "INPUT": result, "FIELDS": ["source", "on_maps"], "OUTPUT": "memory:"})["OUTPUT"]
    result.setName("line_completeness")
    return result, kilometres
```

| In the script | In the function |
|---|---|
| three maps by name: `btn`, `osm`, `ideas` | the list `line_layers` |
| its own function `nearest_distance` | `linereach_qgis.nearest_line(...)[0]` from the QGIS layer module: it does the same |
| a renderer that colours the layer in three colours | no renderer: that is a matter for the project, not for the calculation |

The ninth part is the grid, the block of the grid script `10_01_grid.py`, and the raster:

```python
def grid(buildings, dwellings_field: str, cell_m: int, grid_crs: str, min_buildings: int):
    """Grid of zones with no individual buildings: the buildings counted by the cells of the grid.

    buildings must have the field urgency. A cell with fewer buildings than min_buildings carries no numbers.
    Gives back the layer of cells and the numbers for the run report.
    """
    to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), QgsProject.instance())
    cells = {}                               # lower-left corner of the cell -> [buildings, dwellings, most urgent class]
    for building in buildings.getFeatures():
        point = building.geometry().pointOnSurface()
        point.transform(to_grid)
        cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)
        row = cells.setdefault(cell, [0, 0, 5])
        row[0] += 1
        row[1] += building[dwellings_field]
        row[2] = min(row[2], building["urgency"])
    hidden = core.cells_to_hide({("all", cell): cells[cell][:2] for cell in cells}, ["all"], sorted(cells), min_buildings)
    result = QgsVectorLayer(f"Polygon?crs={grid_crs}&field=cell:string(20)&field=buildings:integer"
                            "&field=dwellings:integer&field=urgency:integer", "grid_1km", "memory")
    squares = []
    for (x0, y0), row in sorted(cells.items()):
        square = QgsFeature(result.fields())
        square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))
        if ("all", (x0, y0)) in hidden:
            square.setAttributes([core.cell_code(x0, y0), None, None, None])
        else:
            square.setAttributes([core.cell_code(x0, y0)] + row)
        squares.append(square)
    result.dataProvider().addFeatures(squares)
    result.updateExtents()
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the cells do not add up to the buildings of the layer")
    return result, {"cells": len(cells), "cells shown": len(cells) - len(hidden)}


def grid_raster(grid_layer, field: str, cell_m: int, no_data: int, raster_file: str) -> None:
    """One raster of the grid: a pixel for every cell, the value of the field in it, no_data where a cell has no number."""
    extent = grid_layer.extent()
    frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_layer.crs().authid()}]"
    with_numbers = processing.run("native:extractbyexpression", {
        "INPUT": grid_layer, "EXPRESSION": '"buildings" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    processing.run("gdal:rasterize", {
        "INPUT": with_numbers, "FIELD": field, "UNITS": 1, "WIDTH": cell_m, "HEIGHT": cell_m,   # 1: the size of a pixel in metres
        "EXTENT": frame, "NODATA": no_data, "INIT": no_data, "OUTPUT": raster_file})
```

`grid` repeats the script from counting the buildings by cell to the layer of squares. `grid_raster` is the last step of the script, one raster per call: which field to burn and which file to write into come as arguments.

The file now has 335 lines. We save it.

**In short:** the table, completeness and the grid are the same three calculations, but the parishes have become any parts, the three maps any number of layers, and the files are not written by the function.

## Building block 6. Edits of the algorithm module

We open the algorithm module `linereach/linereach_algorithm.py`. There are five edits.

**The first: one more class in the import list.**

*Why.* It will be needed in the third edit.

*Where.* The list `from qgis.core import (...)`, the line `QgsProcessingProvider,`. The new line goes right under it.

Before:

```python
    QgsProcessingProvider,
    QgsSpatialIndex,
```

After:

```python
    QgsProcessingProvider,
    QgsProviderRegistry,
    QgsSpatialIndex,
```

*What changed.* The line `QgsProviderRegistry,` was added, with four spaces at the start.

**The second: importing the results module.**

*Why.* The distance algorithm needs the line filter from building block 2.

*Where.* The two lines `from . import ...` under the QGIS import list. The new line is the third.

Before:

```python
from . import linereach_core as core
from . import linereach_qgis
```

After:

```python
from . import linereach_core as core
from . import linereach_qgis
from . import linereach_results as results
```

*What changed.* A third line was added. The results module got the short name `results`.

**The third: the file of a layer, by the rules of QGIS.**

*Why.* The function `describe_layer` writes into the report the name of the layer's file and its checksum. It got the name of the file by cutting off everything after the sign `|` from the source of the layer. For GeoPackage files this worked. A layer from a CSV has its source built differently, and such a layer would get into the report as "not saved in a file"; and for a layer from the OpenStreetMap extract, QGIS does not know the number of features in advance and answers `-1`. QGIS has a general way to take apart the source of any layer: `decodeUri` gives back a dictionary of its parts, and the path to the file is in it under the key `"path"` [8].

*Where.* The function `describe_layer`, the four lines under its description.

Before:

```python
    path = Path(layer.source().split("|")[0])
    if not path.is_file():
        return f"{layer.name()}, {count} features, not saved in a file"
    return f"{layer.name()}, {count} features, file {path.name}, SHA-256 {sha256_of(path)}"
```

After:

```python
    parts = QgsProviderRegistry.instance().decodeUri(layer.providerType(), layer.source())
    path = Path(parts.get("path") or "no file")
    features = f"{count} features" if count >= 0 else "features not counted"
    if not path.is_file():
        return f"{layer.name()}, {features}, not saved in a file"
    return f"{layer.name()}, {features}, file {path.name}, SHA-256 {sha256_of(path)}"
```

*What changed.* The path is taken from the dictionary `parts`. `parts.get("path") or "no file"` is a trick with `or`: if there is no key, or the value is empty, the text on the right is taken, and `Path` gets a name under which there is certainly no file. The number of features has become the text `features`: with `-1` the report will say `features not counted`.

**The fourth: the distance algorithm takes out the substation conductors.**

*Why.* The algorithm "Distance to power lines" can also be run on its own, and it must calculate on the same lines.

*Where.* The method `processAlgorithm` of the class `DistanceToLines`, the block `# Calculate`, the line that starts with `indexes = {layer.name(): QgsSpatialIndex(`. It is replaced by eight lines. The indent of all of them is eight spaces.

Before:

```python
        indexes = {layer.name(): QgsSpatialIndex(layer.getFeatures(request), flags=flags) for layer in line_layers}
```

After:

```python
        indexes = {}
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            line_request = QgsFeatureRequest(request)
            expression = results.overhead_filter(layer)
            if expression:
                line_request.setFilterExpression(expression)
            indexes[layer.name()] = QgsSpatialIndex(layer.getFeatures(line_request), flags=flags)
            left_out[layer.name()] = layer.featureCount() - sum(1 for line in layer.getFeatures(line_request))
```

*What changed.* The dictionary of indexes is built by a loop. `QgsFeatureRequest(request)` makes a copy of the common request, and the filter expression is added to the copy if it is not empty. Only the lines that passed the filter get into the index. The number taken out is a difference: all the lines of the layer minus those that passed.

And the report line about the lines, in the block `# Save` of the same method.

Before:

```python
        report += [f"lines: {describe_layer(layer, layer.featureCount())}" for layer in line_layers]
```

After:

```python
        report += [f"lines: {describe_layer(layer, layer.featureCount())}; "
                   f"conductors inside substations left out: {left_out[layer.name()]}" for layer in line_layers]
```

*What changed.* The number of conductors taken out was added to the line about each line layer.

**The fifth: the group gets a second algorithm.**

*Why.* So that the general algorithm appears in the LineReach group.

*Where.* The class `LineReachProvider`, the method `loadAlgorithms`, at the very end of the file.

Before:

```python
    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

After:

```python
    def loadAlgorithms(self):
        from .linereach_municipality import Municipality
        self.addAlgorithm(DistanceToLines())
        self.addAlgorithm(Municipality())
```

*What changed.* Two new lines. The import stands inside the method, and not for neatness. The module of the general algorithm itself takes the functions `describe_layer` and `sha256_of` from the algorithm module. If the algorithm module also took it in its header, there would be a circle: the first module is not read to the end because it is waiting for the second, and the second is waiting for the first. An import inside a method runs later, when both modules have already been read.

We save the file.

**In short:** the report finds the file of a layer through `decodeUri`; the distance algorithm takes out the substation conductors and writes their number; the group loads a second algorithm.

## Building block 7. The general algorithm

We create the file `linereach_municipality.py` in the folder `linereach`. It has five parts.

The first is the header, the import, the settings and one small function:

```python
"""LineReach algorithm for QGIS Processing: all the results of the tool for one municipality, in one run.

A module: it defines the algorithm, and prints nothing.
The calculations are the functions of the results module (linereach_results.py); the distance and the band
come from the algorithm "Distance to power lines" (linereach_algorithm.py). The run writes its results
to a folder as new files, and a run report with them.
"""

from datetime import datetime
from pathlib import Path
import csv
import platform

import processing
from qgis.core import (
    Qgis,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterField,
    QgsProcessingParameterFolderDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterNumber,
    QgsProcessingParameterString,
    QgsProcessingParameterVectorLayer,
)

from . import linereach_core as core
from . import linereach_results as results
from .linereach_algorithm import BANDS_FILE, TOOL_FOLDER, TOOL_VERSION, describe_layer, sha256_of

SPEEDS_FILE = TOOL_FOLDER / "config" / "road_speeds.csv"
URGENCY_FILE = TOOL_FOLDER / "config" / "urgency_matrix.csv"

MIN_BUILDINGS = 5                        # fewer residential buildings than this: the number is not shown
CELL_M = 1000                            # the European 1 km grid
GRID_CRS = "EPSG:3035"                   # ETRS89-LAEA Europe, the CRS of the European grid
NO_DATA = -1                             # value of a raster pixel with no number
PIECE_M = 10                             # completeness map: length of a piece of line, metres
TOLERANCE_M = 10                         # completeness map: a line of another layer this near is the same line
RESULT_FILES = ["buildings.gpkg", "sections.gpkg", "grid.gpkg", "grid_urgency.tif", "grid_dwellings.tif",
                "table_by_subarea.csv", "completeness.gpkg", "run_report.txt"]


def save_layer(layer, path: Path) -> None:
    """Save a memory layer to a new GeoPackage file, under the name of the layer."""
    processing.run("native:package", {"LAYERS": [layer], "OUTPUT": str(path), "OVERWRITE": False})
```

| What | Why |
|---|---|
| `from .linereach_algorithm import BANDS_FILE, TOOL_FOLDER, TOOL_VERSION, describe_layer, sha256_of` | everything needed for the run report is already in the algorithm module: we take it from there instead of writing it a second time |
| `SPEEDS_FILE`, `URGENCY_FILE` | two settings files that only the scripts knew before |
| `MIN_BUILDINGS` ... `TOLERANCE_M` | the numbers that stood at the start of the scripts: the small-numbers threshold, the grid, the "no data" value, the length of a piece and the tolerance of the completeness map. These are decisions of the tool, and a person does not change them in the window |
| `RESULT_FILES` | the names of all the files the run may write |
| `save_layer` | one call of `native:package`: a layer from memory into a new file |

The second part is the start of the class, and the parameters:

```python
class Municipality(QgsProcessingAlgorithm):
    """All the results of the tool for one municipality, in one run."""

    def name(self):
        return "municipality"

    def displayName(self):
        return "All results for one municipality"

    def shortHelpString(self):
        return ("For one municipality, in one run: the residential buildings with the distance to the nearest "
                "power line, the distance band, the travel time of a fire engine by day and by night and the "
                "urgency class; the lines cut into sections with the buildings near them; the grid of zones "
                "with no individual buildings, as a layer and as two rasters; the table by sub-area, if a layer "
                "of sub-areas is given; the completeness map of the line data, if two or more line layers are "
                "given; and the run report. Roads: the layer lines of an OpenStreetMap extract. Fire stations: "
                "points with the fields name, service and hours. The results are written to a folder as new "
                "files; the run stops if the folder already holds a file with one of their names.")

    def createInstance(self):
        return Municipality()

    def flags(self):
        return super().flags() | Qgis.ProcessingAlgorithmFlag.NoThreading

    def initAlgorithm(self, config=None):
        polygons = [Qgis.ProcessingSourceType.VectorPolygon]
        self.addParameter(QgsProcessingParameterVectorLayer("BOUNDARY", "Municipality boundary", polygons))
        self.addParameter(QgsProcessingParameterVectorLayer("BUILDINGS", "Residential buildings", polygons))
        self.addParameter(QgsProcessingParameterField(
            "DWELLINGS", "Field with the number of dwellings", "numberOfDwellings", "BUILDINGS",
            Qgis.ProcessingFieldParameterDataType.Numeric))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "ROADS", "Roads: the layer lines of an OpenStreetMap extract", [Qgis.ProcessingSourceType.VectorLine]))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "STATIONS", "Fire stations", [Qgis.ProcessingSourceType.VectorPoint]))
        self.addParameter(QgsProcessingParameterString("SERVICE", "Fire service responsible for the municipality"))
        self.addParameter(QgsProcessingParameterVectorLayer("SUBAREAS", "Sub-areas", polygons, optional=True))
        self.addParameter(QgsProcessingParameterField(
            "SUBAREA_NAME", "Field with the name of the sub-area", None, "SUBAREAS", optional=True))
        self.addParameter(QgsProcessingParameterCrs("CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterNumber(
            "MARGIN", "Margin for roads and fire stations, metres", Qgis.ProcessingNumberParameterType.Double, 20000))
        self.addParameter(QgsProcessingParameterNumber(
            "SECTION", "Length of a line section, metres", Qgis.ProcessingNumberParameterType.Double, 500))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFolderDestination("FOLDER", "Folder for the results"))
```

The name, the title, the description and `createInstance` are built in the same way as in the distance algorithm. What is new is the method `flags` and four parameter classes.

| Parameter class | What a person sees in the window | Ours |
|---|---|---|
| `QgsProcessingParameterVectorLayer` | a list of the project's layers of the right kind | the boundary, the buildings, the roads, the stations, the parts of the municipality |
| `QgsProcessingParameterField` | a list of the fields of the layer named by the fourth argument | the dwellings field of the buildings, the name field of the parts of the municipality |
| `QgsProcessingParameterNumber` | a box for a number | the margin for the roads and the stations, the length of a section |
| `QgsProcessingParameterFolderDestination` | a choice of folder | the results folder |

`optional=True` on the layer of the parts of the municipality and on the field with their names means that they can be left out: then the run does without the table.

**The method `flags`.** Usually QGIS runs an algorithm in the background so that the window does not freeze. That does not suit our algorithm: it works with the layers of the open project and itself runs other algorithms, and this is safe only in the main thread of the program. The flag `NoThreading` tells QGIS: this algorithm must not be run in the background [8]. `super().flags()` are the flags that any algorithm has; the sign `|` adds one more to them. The price is that the QGIS window freezes for the time of the run.

The third part is the start of the method `processAlgorithm`: we take the data, check the input, and bring the layers into one coordinate system. The indent of the first line is four spaces:

```python
    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        given = {name: self.parameterAsVectorLayer(parameters, name, context)
                 for name in ["BOUNDARY", "BUILDINGS", "ROADS", "STATIONS", "SUBAREAS"]}
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        dwellings_field = self.parameterAsString(parameters, "DWELLINGS", context)
        subarea_field = self.parameterAsString(parameters, "SUBAREA_NAME", context)
        service = self.parameterAsString(parameters, "SERVICE", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        margin_m = self.parameterAsDouble(parameters, "MARGIN", context)
        section_m = self.parameterAsDouble(parameters, "SECTION", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        folder = Path(self.parameterAsString(parameters, "FOLDER", context))
        bands = core.read_bands(BANDS_FILE)
        speeds = core.read_speeds(SPEEDS_FILE)
        urgency = core.read_urgency(URGENCY_FILE)

        # Check the input
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if given["BOUNDARY"].featureCount() != 1:
            raise QgsProcessingException(f"the boundary has {given['BOUNDARY'].featureCount()} features, expected exactly 1")
        if given["SUBAREAS"] is not None and not subarea_field:
            raise QgsProcessingException("sub-areas are given without the field with their names")
        if sorted(urgency) != [band.band for band in bands]:
            raise QgsProcessingException("the urgency matrix and the bands file have different distance bands")
        folder.mkdir(parents=True, exist_ok=True)
        present = [name for name in RESULT_FILES if (folder / name).exists()]
        if present:
            raise QgsProcessingException(f"{folder} already holds {present}: give an empty folder")

        # Select: every layer in the CRS of the run; the conductors inside substations left out
        def in_run_crs(layer):
            copy = processing.run("native:reprojectlayer", {"INPUT": layer, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
            copy.setName(layer.name())
            return copy

        boundary = in_run_crs(given["BOUNDARY"])
        buildings = in_run_crs(given["BUILDINGS"])
        lines = []
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            kept, left_out[layer.name()] = results.overhead_lines(in_run_crs(layer))
            lines.append(kept)
```

| Step | What happens |
|---|---|
| Take the data | `given` is a dictionary of five layers by the names of the parameters, as a person chose them; a layer that was not given is `None` in it. The settings are read by the core from three files of the folder `config` |
| Check the input | the coordinate system is in metres; there is at least one line layer; the boundary is exactly one feature; the parts are given together with the name field; the bands in the urgency matrix and in the bands file are the same; the results folder holds no files with our names |
| Select | `in_run_crs` is a function inside the method: a copy of the layer in the coordinate system of the run, under the same name. The substation conductors are taken out of each line layer, and the number taken out is kept |

The algorithm creates the results folder itself, and never touches existing files: if the folder already holds even one file with the name of a result, the run stops. The result of an earlier run cannot be overwritten by mistake.

The fourth part is the calculation and the check of the result. The indent is eight spaces:

```python
        # Calculate
        try:
            feedback.pushInfo("distance and band")
            layer = processing.run("linereach:distances", {
                "BUILDINGS": buildings, "LINES": lines, "CRS": crs, "NOTE": note,
                "OUTPUT": "memory:", "REPORT": "TEMPORARY_OUTPUT"})["OUTPUT"]
            feedback.setProgress(15)
            feedback.pushInfo("travel time")
            layer, time_numbers = results.travel_times(
                layer, boundary, given["ROADS"], given["STATIONS"], service, margin_m, speeds)
            feedback.setProgress(60)
            feedback.pushInfo("urgency class and line sections")
            layer, sections, urgency_numbers = results.urgency_and_sections(
                layer, lines, section_m, bands, urgency, dwellings_field)
            feedback.setProgress(75)
            feedback.pushInfo("grid")
            grid, grid_numbers = results.grid(layer, dwellings_field, CELL_M, GRID_CRS, MIN_BUILDINGS)
            table = None
            if given["SUBAREAS"] is not None:
                feedback.pushInfo("table by sub-area")
                table, table_numbers = results.table_by_subarea(
                    layer, in_run_crs(given["SUBAREAS"]), subarea_field, bands, dwellings_field, MIN_BUILDINGS)
            completeness = None
            if len(lines) > 1:
                feedback.pushInfo("completeness map")
                completeness, kilometres = results.completeness(lines, boundary, PIECE_M, TOLERANCE_M)
            feedback.setProgress(90)
        except ValueError as error:
            raise QgsProcessingException(str(error)) from None

        # Check the result
        if layer.featureCount() != given["BUILDINGS"].featureCount():
            raise QgsProcessingException(f"{layer.featureCount()} buildings in the result, {given['BUILDINGS'].featureCount()} given")
        by_class = urgency_numbers["by class"]
        classes = sorted(by_class)
        hidden = core.cells_to_hide({("all", number): by_class[number] for number in classes}, ["all"], classes, MIN_BUILDINGS)
        class_text = ", ".join(
            f"class {number}: not shown" if ("all", number) in hidden
            else f"class {number}: {by_class[number][0]} buildings, {by_class[number][1]} dwellings" for number in classes)
        band_counts = core.count_by_band([building["band"] for building in layer.getFeatures()])
        summary = [
            f"buildings: {layer.featureCount()}; by band: {dict(sorted(band_counts.items()))}",
            f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
            f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
            f"buildings with a travel time: {time_numbers['buildings with a travel time']}",
            f"urgency: {class_text}",
            f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
            f"{urgency_numbers['sections with buildings']} with buildings near them; "
            f"buildings near a line: {urgency_numbers['buildings near a line']}",
            f"grid: {grid_numbers['cells']} cells with residential buildings, {grid_numbers['cells shown']} shown",
        ]
        if table is not None:
            summary.append(f"table by sub-area: {table_numbers['rows']} rows, {table_numbers['hidden rows']} hidden")
        if completeness is not None:
            for source in [line.name() for line in lines]:
                row = {count: km for (name, count), km in kilometres.items() if name == source}
                summary.append(f"completeness, {source}: " + ", ".join(
                    f"on {count} of {len(lines)} layers {row[count]:.1f} km" for count in sorted(row, reverse=True)))
        for line in summary:
            feedback.pushInfo(line)
```

The calculation is six calls in a row, and each one receives the layer of the one before.

| Call | What it gives back |
|---|---|
| `processing.run("linereach:distances", ...)` | the buildings with the distance, the line source and the band |
| `results.travel_times(...)` | the same buildings with the travel time by day and by night |
| `results.urgency_and_sections(...)` | the buildings with the class and the section; the sections layer |
| `results.grid(...)` | the grid layer |
| `results.table_by_subarea(...)` | the rows of the table, if the parts of the municipality are given |
| `results.completeness(...)` | the completeness map, if there is more than one line layer |

The first call is an algorithm calling an algorithm. The distance and the band can already be calculated by "Distance to power lines", and the general algorithm runs it with the same line `processing.run` that we use to run it from the console. That run does not need a report of its own: `"REPORT": "TEMPORARY_OUTPUT"` sends it to a temporary file.

`feedback.pushInfo` writes a line into the run window, and `feedback.setProgress` moves the progress bar.

The whole calculation stands inside `try`. The functions of the results module stop with a `ValueError` when the input is bad. The algorithm catches this error and raises a `QgsProcessingException` with the same text in its place: the Processing window shows such a message as one clear line.

The check of the result includes the small-numbers rule. The dictionary `by_class` from the urgency function holds the buildings and dwellings of each class, including the classes with fewer than five buildings. Such numbers do not go into the run report: `core.cells_to_hide` finds what to hide, and `not shown` is written in place of the numbers. The report can be shared.

The line about the length of a section has `{section_m:g}`. The letter `g` in the format prints a number without unnecessary zeros: `500`, not `500.0`.

The fifth part is saving and the report. The indent is eight spaces:

```python
        # Save
        save_layer(layer, folder / "buildings.gpkg")
        save_layer(sections, folder / "sections.gpkg")
        save_layer(grid, folder / "grid.gpkg")
        for field in ["urgency", "dwellings"]:
            results.grid_raster(grid, field, CELL_M, NO_DATA, str(folder / f"grid_{field}.tif"))
        if table is not None:
            with open(folder / "table_by_subarea.csv", "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
                writer.writeheader()
                writer.writerows(table)
        if completeness is not None:
            save_layer(completeness, folder / "completeness.gpkg")
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"boundary: {describe_layer(given['BOUNDARY'], 1)}",
            f"buildings: {describe_layer(given['BUILDINGS'], given['BUILDINGS'].featureCount())}; dwellings field {dwellings_field}",
        ]
        report += [f"lines: {describe_layer(line, line.featureCount())}; "
                   f"conductors inside substations left out: {left_out[line.name()]}" for line in line_layers]
        report.append(f"roads: {describe_layer(given['ROADS'], given['ROADS'].featureCount())}")
        report.append(f"fire stations: {describe_layer(given['STATIONS'], given['STATIONS'].featureCount())}; service {service}")
        if given["SUBAREAS"] is not None:
            report.append(f"sub-areas: {describe_layer(given['SUBAREAS'], given['SUBAREAS'].featureCount())}; name field {subarea_field}")
        report.append(f"settings: margin {margin_m:g} m, line section {section_m:g} m, grid cell {CELL_M} m in {GRID_CRS}, "
                      f"numbers below {MIN_BUILDINGS} buildings not shown")
        report += [f"settings: config/{path.name}, SHA-256 {sha256_of(path)}" for path in [BANDS_FILE, SPEEDS_FILE, URGENCY_FILE]]
        report += [f"result: {line}" for line in summary]
        report.append(f"files: {[name for name in RESULT_FILES if (folder / name).exists()] + ['run_report.txt']}")
        report_path = folder / "run_report.txt"
        report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
        feedback.setProgress(100)
        return {"FOLDER": str(folder), "REPORT": str(report_path)}
```

The six outputs of the specification go into the folder under fixed names:

| No. | Output of the specification | File |
|---|---|---|
| 1 | the buildings with distance, band, dwellings, time and class | `buildings.gpkg`, layer `buildings` |
| 2 | the line sections | `sections.gpkg`, layer `line_sections` |
| 3 | the table by parts of the municipality | `table_by_subarea.csv` |
| 4 | the grid with no individual houses | `grid_urgency.tif`, `grid_dwellings.tif` and the layer in `grid.gpkg` |
| 5 | the map of the completeness of the line data | `completeness.gpkg`, layer `line_completeness` |
| 6 | the run report | `run_report.txt` |

The report is built like that of the distance algorithm, only longer: the version and the time, each input layer with its file and checksum, the settings, the three settings files with their checksums, the lines of totals and the list of files written.

The file has 247 lines. We save it.

**In short:** the general algorithm receives the layers from a person, checks the input, calls the distance algorithm and five functions of the results module, and writes the six outputs into a folder; it runs in the main thread and does not overwrite other files.

## Building block 8. The reading check, tests, recording, the archive

**The reading check.** The two new files have six hundred lines pasted in parts, and one extra space at the start of a line will make a file unreadable for Python. It is better to find out about it now than from the QGIS window. Python has the module `py_compile`: it reads a file in the same way as on import, but runs nothing. In the VS Code terminal, from the folder `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m py_compile linereach_results.py linereach_municipality.py linereach_algorithm.py
```

The command is silent if all three files can be read. If not, it names the file, the line number and the error, most often `IndentationError`: then we look at the indent in that line and compare the part with the lesson.

**Tests.**

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

The last lines of the answer:

```
Ran 16 tests in 0.003s

OK
```

The core has not changed, and there are still sixteen tests.

**Recording it in the history.**

```
git status
```

The answer shows one modified file, `linereach_algorithm.py`, and two new ones: `linereach_municipality.py`, `linereach_results.py`.

```
git add linereach_algorithm.py linereach_results.py linereach_municipality.py
git commit -m "All results for one municipality in one algorithm; conductors inside substations left out"
git push
```

**The archive.** With the same command as before, from the folder `linereach`. First we move the old archive: in the workspace folder `linereach_lena/output` we create a folder `archive` if there is none, drag `linereach.zip` into it and add the date to its name, for example `linereach_2026-12-28.zip`: without the date, the next move would overwrite this file. Then:

```
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

**In short:** `py_compile` checks that the files can be read; the tests passed; the code was recorded in one commit, and a new archive was built from it.

## Building block 9. Installing, and a trial of the filter

We install the new archive over the old plugin: **Plugins → Manage and Install Plugins… → Install from ZIP** → `linereach_lena/output/linereach.zip` → **Install Plugin** → **Yes**. QGIS replaces the plugin folder. We close the Plugins window.

In the QGIS 4.4 console:

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances', 'linereach:municipality']
```

The group has two algorithms. We open the second one with a double click in the Processing Toolbox panel, **LineReach → All results for one municipality**: the window has fourteen parameters, from the boundary to the results folder. We will not run it from the window; we close it with the button **Close**.

```{figure} ../images/ch10-03-municipality-dialog.png
:alt: The window of the algorithm All Results for One Municipality in QGIS 4.4, the tab Parameters: the parameters from Municipality boundary to Area and data dates; below them the section Outputs begins, with the results folder; on the right, the description of the algorithm
:width: 80%

The window of the algorithm All Results for One Municipality in QGIS 4.4, the tab Parameters: the parameters from Municipality boundary to Area and data dates; below them the section Outputs begins, with the results folder; on the right, the description of the algorithm.
```

**A trial of the filter.** In Lena there are no substation conductors on the map, and on our data the filter will take nothing out. Whether it works, we check on a layer of three invented lines: one ordinary, one busbar, one bay.

```python
import linereach
```

```python
results = linereach.linereach_results
```

```python
trial = QgsVectorLayer("LineString?crs=EPSG:25830&field=name:string(20)&field=other_tags:string(200)", "trial", "memory")
```

```python
tags = ['"power"=>"line"', '"line"=>"busbar","power"=>"line"', '"line"=>"bay","power"=>"line"']
```

```python
features = []
```

We type the loop whole and press **Enter** once more on an empty line:

```python
for number, tag in enumerate(tags):
    feature = QgsFeature(trial.fields())
    feature.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(0, number), QgsPointXY(10, number)]))
    feature.setAttributes([f"line {number}", tag])
    features.append(feature)
```

```python
done = trial.dataProvider().addFeatures(features)
```

```python
trial.featureCount()
```

```
3
```

Three lines of ten metres, one above the other; `fromPolylineXY` builds a line from a list of points. The expression for this layer:

```python
results.overhead_filter(trial)
```

```
'coalesce(hstore_to_map("other_tags")[\'line\'], \'\') NOT IN (\'busbar\', \'bay\')'
```

The console shows text in single quotes and so puts a backslash in front of the quotes inside it; the expression itself is the one we read in building block 2.

```python
kept, left_out = results.overhead_lines(trial)
```

```python
kept.featureCount(), left_out
```

```
(1, 2)
```

```python
[feature["name"] for feature in kept.getFeatures()]
```

```
['line 0']
```

One line remains, the ordinary one; two were taken out. Now our layers:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "lines_ideas", "parishes"]}
```

`layer_of` is a dictionary "name → layer of the project": six layers in one line.

```python
results.overhead_filter(layer_of["lines_btn"])
```

```
''
```

The BTN layer has neither a field `line` nor a field `other_tags`: the expression is empty.

```python
results.overhead_lines(layer_of["lines_osm"])[1]
```

```
0
```

Of the 132 OpenStreetMap lines in Lena, not one was taken out. The numbers of Lena will not change because of the filter.

**In short:** the new archive is installed, and the group has two algorithms; the filter takes out the busbar and the bay and keeps the line; in Lena there is nothing to take out.

## Building block 10. The run on Lena

The algorithm needs two layers that are not in the project: the roads and the fire stations. The time script opened them itself. We open them with the same lines in the console; we do not add them to the project.

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
osm_lines.isValid()
```

```
True
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
stations.featureCount()
```

```
21
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
folder = home / "output" / "lena_0_4"
```

The run. The line is long because there are fourteen parameters; after **Enter** QGIS will freeze for about a minute and a half:

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": note, "FOLDER": str(folder)})
```

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

Eight files: the six outputs, the grid among them as three files. The report:

```python
print((folder / "run_report.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.4.dev0, algorithm linereach:municipality
run: 2026-12-29T01:22:23+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
boundary: boundary, 1 features, file boundary.gpkg, SHA-256 ef40b6763ece3f126ffcbc2526438a808793e91a2a3df955aff1d135a724a334
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 6996b0c0078f930f5e487b904fd6ccbc58d02bd0dfccec38538b40447f77afa4; dwellings field numberOfDwellings
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659; conductors inside substations left out: 0
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659; conductors inside substations left out: 0
roads: osm_lines, features not counted, file asturias-latest.osm.pbf, SHA-256 de3596125e030686ad867f56065e668d8f038eae267aef0a519ce89e519d93f5
fire stations: fire_stations, 21 features, file fire_stations.csv, SHA-256 e3d209c8fb64d1a3ae759d626005b5497e2a1852a0f359063023a105695ccd26; service SEPA
sub-areas: parishes, 24 features, file parishes.gpkg, SHA-256 87b838df987629c7bbb1ea893e0ccc698e81b44f3b3cd8648bebea5abf8dd731; name field topo_ofi
settings: margin 20000 m, line section 500 m, grid cell 1000 m in EPSG:3035, numbers below 5 buildings not shown
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
settings: config/road_speeds.csv, SHA-256 e30a61f18014cb29e6e6c0fe69715ed11f3357e9e8e73e086114fe35911d4a61
settings: config/urgency_matrix.csv, SHA-256 020aec63c2ebfeeda4a9dfdcbbf2efbcb56af45d8e3f384cd4af590fa3497e80
result: buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
result: travel time: stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']; 22898 road segments, 296565 nodes, 584214 edges; buildings with a travel time: 4183
result: urgency: class 1: not shown, class 2: not shown, class 3: 184 buildings, 284 dwellings, class 4: 504 buildings, 584 dwellings, class 5: 3456 buildings, 7287 dwellings
result: line sections: 1011 of at most 500 m, 219 with buildings near them; buildings near a line: 1573
result: grid: 97 cells with residential buildings, 79 shown
result: table by sub-area: 125 rows, 55 hidden
result: completeness, lines_btn: on 2 of 2 layers 175.1 km, on 1 of 2 layers 27.4 km
result: completeness, lines_osm: on 2 of 2 layers 176.4 km, on 1 of 2 layers 28.8 km
files: ['buildings.gpkg', 'sections.gpkg', 'grid.gpkg', 'grid_urgency.tif', 'grid_dwellings.tif', 'table_by_subarea.csv', 'completeness.gpkg', 'run_report.txt']
```

The line `run` is different for every run. We read the report part by part.

The inputs. Every layer has its file and checksum named; the roads have `features not counted` in place of the number of features, and the fire stations have their CSV file named: that is the third edit of building block 6. Both line layers have `conductors inside substations left out: 0`.

The totals. 4183 buildings, by band 53, 175, 395, 950 and 2610. The three SEPA stations by day, and the same ones at night; all 4183 buildings have a time. Classes 1 and 2 are not shown; class 3 has 184 buildings and 284 dwellings. 1011 sections, 219 of them with houses nearby; 1573 houses near a line. The grid has 97 cells, of which 79 are shown. The table has 125 rows, 55 of them hidden. We have already obtained all these numbers with the scripts, one by one.

The `completeness` lines are new: the completeness script compared three maps, while the run calculated on the two line layers we gave it. 175.1 km of the BTN lines and 176.4 km of the OpenStreetMap lines lie on both maps; 27.4 and 28.8 km lie only on their own map.

**In short:** one run wrote the six outputs and the report into the folder; the numbers of the report coincide with the totals of the scripts.

## Checking the result a second way

Totals that coincide do not yet mean that every building coincided. We compare the results of the plugin with the results of the scripts, feature by feature. The scripts are an independent calculation: they were written earlier, and one by one.

**The buildings.** The new layer, and the building urgency layer `buildings_urgency` from the project:

```python
new = QgsVectorLayer(f"{folder / 'buildings.gpkg'}|layername=buildings", "new_buildings", "ogr")
```

```python
new.featureCount()
```

```
4183
```

```python
old = project.mapLayersByName("buildings_urgency")[0]
```

```python
by_id = {f["localId"]: f for f in old.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

For the comparison the cadastral reference will do: it is in both layers. The distance:

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in new.getFeatures())
```

```
0.004999104114972397
```

Half a centimetre: the script kept the distance with two decimal places. The band:

```python
sum(1 for f in new.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

The time by day and at night:

```python
max(abs(f["minutes_day"] - by_id[f["localId"]]["minutes_day"]) for f in new.getFeatures())
```

```
0.0
```

```python
max(abs(f["minutes_night"] - by_id[f["localId"]]["minutes_night"]) for f in new.getFeatures())
```

```
0.0
```

The urgency class and the number of the section:

```python
sum(1 for f in new.getFeatures() if f["urgency"] != by_id[f["localId"]]["urgency"])
```

```
0
```

```python
sum(1 for f in new.getFeatures() if f["section"] != by_id[f["localId"]]["section"])
```

```
0
```

**The sections.** By the number of the section we compare the number of houses, of dwellings and the class:

```python
new_sections = QgsVectorLayer(f"{folder / 'sections.gpkg'}|layername=line_sections", "new_sections", "ogr")
```

```python
old_sections = {f["section"]: f for f in project.mapLayersByName("line_sections")[0].getFeatures()}
```

```python
new_sections.featureCount(), len(old_sections)
```

```
(1011, 1011)
```

```python
sum(1 for f in new_sections.getFeatures() if [f["buildings"], f["dwellings"], f["urgency"]] != [old_sections[f["section"]][name] for name in ["buildings", "dwellings", "urgency"]])
```

```
0
```

**The grid.** By the cell code:

```python
new_grid = QgsVectorLayer(f"{folder / 'grid.gpkg'}|layername=grid_1km", "new_grid", "ogr")
```

```python
old_grid = {f["cell"]: f for f in project.mapLayersByName("grid_1km")[0].getFeatures()}
```

```python
new_grid.featureCount(), len(old_grid)
```

```
(97, 97)
```

```python
sum(1 for f in new_grid.getFeatures() if [f["buildings"], f["dwellings"], f["urgency"]] != [old_grid[f["cell"]][name] for name in ["buildings", "dwellings", "urgency"]])
```

```
0
```

```python
raster = QgsRasterLayer(str(folder / "grid_urgency.tif"), "new_urgency")
```

```python
raster.width(), raster.height(), raster.crs().authid()
```

```
(17, 23, 'EPSG:3035')
```

**The table.** We read both CSV files as lists of rows; after each `with` block, **Enter** on an empty line:

```python
import csv
```

```python
with open(folder / "table_by_subarea.csv", encoding="utf-8", newline="") as f:
    new_rows = list(csv.DictReader(f))
```

```python
with open(home / "output" / "table_by_parish.csv", encoding="utf-8", newline="") as f:
    old_rows = list(csv.DictReader(f))
```

```python
len(new_rows), len(old_rows)
```

```
(125, 125)
```

```python
new_rows[2]
```

```
{'sub_area': 'CABEZÓN', 'band': '3', 'band_label': 'close', 'buildings': '9', 'dwellings': '9', 'hidden': 'no'}
```

The key of the comparison is the name of the parish and the band. The row "outside every parish" was called `outside every parish` in the old table and `outside every sub-area` in the new one; `replace` turns one into the other:

```python
old_cells = {(row["parish"].replace("parish", "sub-area"), row["band"]): [row["buildings"], row["dwellings"], row["hidden"]] for row in old_rows}
```

```python
sum(1 for row in new_rows if old_cells[(row["sub_area"], row["band"])] != [row["buildings"], row["dwellings"], row["hidden"]])
```

```
0
```

**Completeness.** The run calculated on two maps and the script on three, so they cannot be compared directly. But the function can also be called on its own, with three layers, as the script did; it takes about a minute:

```python
three = [layer_of["lines_btn"], layer_of["lines_osm"], layer_of["lines_ideas"]]
```

```python
layer, kilometres = results.completeness(three, layer_of["boundary"], 10, 10)
```

```python
layer.featureCount()
```

```
63605
```

```python
{key: round(value, 1) for key, value in sorted(kilometres.items())}
```

```
{('lines_btn', 1): 10.5, ('lines_btn', 2): 41.2, ('lines_btn', 3): 150.8, ('lines_ideas', 1): 47.1, ('lines_ideas', 2): 28.6, ('lines_ideas', 3): 150.7, ('lines_osm', 1): 18.0, ('lines_osm', 2): 35.7, ('lines_osm', 3): 151.5}
```

63,605 pieces, and the same kilometres as in the completeness script: for BTN, 150.8 km on three maps, 41.2 on two, and 10.5 only on its own.

Not one difference in any of the five outputs. The move did not change the calculation.

## Building block 11. QGIS 3.44

The same archive and the same run in the second version. We do not close QGIS 4.4.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | QGIS 3.44 | **Plugins → Manage and Install Plugins… → Installed** → the plugin **Processing** has a tick; if it has none, we put one | Processing is switched on |
| 2 | the same window | **Install from ZIP** → the same `linereach.zip` → **Install Plugin** → **Yes** | the message **Plugin installed successfully** appears for a few seconds |
| 3 | the Plugins window | **Close** | the window is closed |
| 4 | QGIS 3.44 | **Project → Open…** → `linereach_lena.qgz` | the same project has opened; we will not save it in 3.44 |
| 5 | QGIS 3.44 | **Plugins → Python Console** | the Python console of QGIS 3.44 has opened |

```{figure} ../images/ch10-03-qgis344-plugin-installed.png
:alt: The Plugins window of QGIS 3.44, the page Install from ZIP, right after installing: the green line Plugin installed successfully
:width: 80%

The Plugins window of QGIS 3.44, the page Install from ZIP, right after installing: the green line Plugin installed successfully.
```

The first step is needed for this reason. The algorithms with the prefix `native:` are built into QGIS itself. The `gdal:` algorithms, among them `gdal:rasterize`, with which we write the grid rasters, are brought by the Processing plugin. If it is switched off, the calculation will get almost to the end, write three layers and stop at the first raster.

In the QGIS 3.44 console:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances', 'linereach:municipality']
```

The same lines as in QGIS 4.4, only the folder is different:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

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
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
folder = home / "output" / "lena_0_4_qgis344"
```

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": note, "FOLDER": str(folder)})
```

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

We close QGIS 3.44: **QGIS → Quit QGIS** on macOS, **Project → Exit QGIS** on Windows and Linux; we decline to save the project.

We go back to the QGIS 4.4 console. There `folder` is still `lena_0_4`.

```python
folder_344 = home / "output" / "lena_0_4_qgis344"
```

```python
report_44 = (folder / "run_report.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344 = (folder_344 / "run_report.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

In the reports only the time and the version of QGIS are different. The buildings, by ten fields at once:

```python
other = QgsVectorLayer(f"{folder_344 / 'buildings.gpkg'}|layername=buildings", "buildings_qgis344", "ogr")
```

```python
by_id = {f["localId"]: f for f in other.getFeatures()}
```

```python
names = ["distance_m", "line_source", "band", "minutes_day", "station_day", "minutes_night", "station_night", "access_m", "urgency", "section"]
```

```python
sum(1 for f in new.getFeatures() if [f[name] for name in names] != [by_id[f["localId"]][name] for name in names])
```

```
0
```

The table, the whole file:

```python
(folder / "table_by_subarea.csv").read_text(encoding="utf-8") == (folder_344 / "table_by_subarea.csv").read_text(encoding="utf-8")
```

```
True
```

**In short:** in QGIS 3.44 the same archive gave the same report, the same values for all 4183 buildings and the same table.

## Version 0.4

One run of the plugin gives all six outputs of the specification, in two versions of QGIS, with the same numbers. This is version 0.4.

**Edits: the plugin description file.** We open `linereach/metadata.txt`. There are two edits.

*Why.* The description speaks only of the distance, while the plugin can do more; the version number stops being "in progress".

*Where.* The line that starts with `about=`, and the line `version=`.

Before, the start of the line `about`:

```ini
about=For one municipality: the distance from every residential building to the nearest overhead power line, the distance band and a run report. Everything that depends on the place is an input.
```

After:

```ini
about=For one municipality, in one run: residential buildings with the distance to the nearest overhead power line, the travel time of a fire engine and an urgency class; line sections with the buildings near them; a table by sub-area; a 1 km grid with no individual buildings; a completeness map of the line data; a run report. Everything that depends on the place is an input.
```

*What changed.* The first sentence of the line. The second sentence, `Everything that depends on the place is an input.`, and the third, about consequences and probability, stay as they were; it is still one line.

Before:

```ini
version=0.4.dev0
```

After:

```ini
version=0.4
```

**Edits: README.** We open `linereach/README.md`. There are three edits.

**The first: two settings files.**

*Why.* The folder `config` has four files, while the table names two.

*Where.* The table of files, under the line `config/road_speeds.csv`.

Before:

```markdown
| `config/road_speeds.csv` | road speeds |
```

After:

```markdown
| `config/road_speeds.csv` | road speeds |
| `config/urgency_matrix.csv` | urgency matrix: distance band and travel-time band give the urgency class |
| `config/checks.csv` | settings of the checks: sample sizes, thresholds and seeds |
```

**The second: two new modules.**

*Where.* The same table, between the rows `linereach_algorithm.py` and `linereach_plugin.py`.

Before:

```markdown
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
```

After:

```markdown
| `linereach_results.py` | the results: one function for each calculation that works with layers |
| `linereach_municipality.py` | the Processing algorithm "All results for one municipality" |
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
```

**The third: the line about the version.**

*Where.* The section `## Status`, its only paragraph.

Before, in our case:

```markdown
Version 0.3 is complete (27 December 2026, `CHANGELOG.md`): distance, band, travel time and urgency class for every residential building, and line sections with the buildings near them. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

After:

```markdown
Version 0.4 is complete (<date>, `CHANGELOG.md`): all six outputs of the specification for one municipality in one run of the plugin, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

In place of `<date>` goes the day the comparison was made; for us `29 December 2026`.

**Edits: the changelog.** We open `linereach/CHANGELOG.md`.

*Where.* Under the title `# Changelog`, in front of the section `## 0.3`. We insert a new section; after it, one empty line.

```markdown
## 0.4, <date>

The fourth version. It is not a release. The tool is a QGIS plugin, installed from a ZIP file in QGIS 3.44 and 4.x. One algorithm, "All results for one municipality", gives all six outputs of the specification in one run: the buildings with distance, band, travel time and urgency class; the line sections; the table by sub-area; the grid of zones with no individual buildings, as a layer and as two rasters; the completeness map of the line data; the run report. Lines that OpenStreetMap tags as conductors inside substations (`line=busbar`, `line=bay`) are left out and counted in the run report. The version of the tool is written in one place, `metadata.txt`. For Lena the run gives the same numbers as the separate calculations before it, in both versions of QGIS.
```

We save the three files.

**Recording it in the history, and building the archive of the version.**

```
git add metadata.txt README.md CHANGELOG.md
git commit -m "Version 0.4: all six outputs in one run of the plugin"
git push
```

Once again we move the archive from the previous step into `output/archive`, also with the date in its name, build a new one with the same command `git archive` and install it in QGIS 4.4 through **Install from ZIP**. In the QGIS 4.4 console:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4'
```

```python
[algorithm.displayName() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['Distance to power lines', 'All results for one municipality']
```

The plugin of version 0.4 is installed. The reports in the results folders were written by version `0.4.dev0`, and that is how it should be: the version is declared after the check, not before it.

## What we show and what we do not

The results folder stays with whoever ran the tool: in `buildings.gpkg` every row is a particular house. What goes outside is the grid, the table with the small numbers closed, and the completeness map. The run report can also be shown: the numbers of the classes that stand for fewer than five buildings are not named in it.

## Did you know

The name `layername=lines` in the line with which we open the roads is not accidental. An OpenStreetMap extract in the format `.osm.pbf` is one file, but QGIS sees five layers in it: `points`, `lines`, `multilinestrings`, `multipolygons` and `other_relations`. Roads, rivers, railways and power lines all lie in the one layer `lines` and differ only in their tags. That is why we gave one and the same layer to the algorithm as the roads, and why from it, some time ago, we selected the lines `power=line`.

## Programmer's secrets

**A function does not know where it is.** There is no layer name, no file path and no field name inside the function: everything came as arguments. Such a function can be called on any municipality and checked on its own, as we called `completeness` with three maps.

**A move is checked by comparison.** The old result is the best check of new code: if after the move nothing has changed for 4183 buildings, the move was done right. That is why we do not remove the scripts and their results.

**Repetition is taken out into a helper.** `add_field` and `fill_fields` replaced a score of identical calls. A mistake in such a call can now be made in only one place.

**Overwrite nothing.** The algorithm writes only new files and stops if a name is taken. Losing the result of an earlier run costs more than giving a new folder.

**First read, then install.** `py_compile` finds in a second what would otherwise be found after the commit, the archive and the installation.

## New terms

| Term | What it is |
|---|---|
| results module, `linereach_results.py` | the functions of the calculations that work with layers |
| module of the general algorithm, `linereach_municipality.py` | the algorithm "All results for one municipality" |
| results folder | the folder into which one run writes the six outputs and the report |
| conductors inside substations | OpenStreetMap lines with the OpenStreetMap tag `line=busbar` or `line=bay`; they do not go into the calculation |
| `coalesce` | a QGIS expression function: the first non-empty one of the values |
| function inside a function | a helper that is seen only where it is written, and sees the names of the outer function |
| `decodeUri` | a QGIS method: takes the source of a layer apart; the path to the file is under the key `"path"` |
| `NoThreading` | an algorithm flag: run only in the main thread of the program |
| layer parameter, field parameter, number parameter, folder parameter | the classes `QgsProcessingParameterVectorLayer`, `...Field`, `...Number`, `...FolderDestination` |
| `py_compile` | a Python module: check that a file can be read, without running it |
| circular import | two modules take each other in their headers, and neither can be read to the end |

## If something goes wrong

**`IndentationError` or `SyntaxError` from `py_compile`**: the named line has an extra or a missing indent. Most often it is the first line of a pasted part: the cursor was not in the first column when pasting, and the line got its indent twice. We compare the start of the part with the lesson.

**The plugin does not switch on, and the last line of the message is `ModuleNotFoundError: No module named 'linereach.linereach_results'` (or `linereach.linereach_municipality`)**: the new file was not recorded in the history and did not get into the archive. We check `git status`.

**`ImportError: cannot import name ... (most likely due to a circular import)`**: the line `from .linereach_municipality import Municipality` stands in the header of the algorithm module, not inside the method `loadAlgorithms`.

**`QgsProcessingException: ... already holds [...]: give an empty folder`**: files of an earlier run are left in the results folder. We move the folder into `output/archive` or give the folder another name.

**`QgsProcessingException: no station of SEPA within 20.0 km of the boundary`**: the fire stations table has no stations of this service near the municipality, or the name of the service is written differently from the field `service`.

**`QgsProcessingException: the boundary has 0 features, expected exactly 1`**: the boundary layer is empty, or it has several polygons.

**`IndexError: list index out of range` during the comparison**: the project has no layer with the result of a script. We add it from the file `output/buildings.gpkg`, `output/sections.gpkg` or `output/grid.gpkg`.

**`NameError: name 'project' is not defined`** (or `home`, `layer_of`, `folder`, `new`): the console or QGIS was closed, and the names are gone. We type again the line in which the name appeared.

**The LineReach group has one algorithm**: QGIS is running the old copy of the plugin. The command `git archive` takes the files from the last record in the history, not from the folder: if the archive was built before `git commit`, it holds the old plugin. We check `git status`, record the changes, build the archive again and install it.

**`QgsProcessingException: Error: Algorithm gdal:rasterize not found`**: the Processing plugin is switched off: it is what brings the `gdal:` algorithms. By this time the calculation has already written three layers. We switch Processing on in the Plugins window, move the results folder with its three files into `output/archive` and run it again.

## Your data

- In the run report, every input layer has your file named; so do the roads and the fire stations table.
- You have already seen every number of the `result` lines in the totals of your scripts.
- All five comparisons with the layers of the scripts give zero differences; the distance differs by no more than half a centimetre.
- The two versions of QGIS gave one and the same report, apart from the lines `run` and `QGIS`.

## Three questions to think about

1. Why do the functions of the results module tell buildings apart by `feature.id()` and not by `localId`, although we made the comparison with the scripts by `localId`?

:::{dropdown} Answer
`localId` is a field of the Spanish cadastre; buildings from another source do not have it, and the tool must work on any layers. Every feature of any layer has `id()`. For comparing two results for the same buildings of Lena, `localId` will do: it is in both layers and does not depend on the order of the features.
:::

2. What happens if the algorithm is run a second time with the same results folder?

:::{dropdown} Answer
The run stops at the check of the input, with a message that the folder already holds result files. The algorithm writes only new files and overwrites nothing.
:::

3. Why is the value of the tag wrapped in `coalesce(..., '')`?

:::{dropdown} Answer
An ordinary line has no OpenStreetMap tag `line`, the value is empty, and comparing an empty value with a list gives neither "yes" nor "no". Such a line would not pass the filter and would drop out of the calculation. `coalesce` puts empty text in place of the empty value, and empty text is certainly neither `busbar` nor `bay`.
:::

## Three exercises

1. A line layer prepared by hand has the tag written in an ordinary field `line`. What expression will `overhead_filter` build for it? Check it on an empty layer in memory.

:::{dropdown} Answer
A layer with no features, but with a field `line`:

```python
by_hand = QgsVectorLayer("LineString?crs=EPSG:25830&field=name:string(20)&field=line:string(20)", "by_hand", "memory")
```

```python
results.overhead_filter(by_hand)
```

```
'coalesce("line", \'\') NOT IN (\'busbar\', \'bay\')'
```

The field is named directly, without `hstore_to_map`.
:::

2. How many cells of the new grid have the third class as their most urgent class?

:::{dropdown} Answer
A sum with a condition over the layer `new_grid`:

```python
sum(1 for f in new_grid.getFeatures() if f["urgency"] == 3)
```

```
24
```
:::

3. How many rows of the new table are hidden, and how many different parts of the municipality does the table have?

:::{dropdown} Answer
From the list of rows `new_rows`:

```python
sum(1 for row in new_rows if row["hidden"] == "yes")
```

```
55
```

```python
len({row["sub_area"] for row in new_rows})
```

```
25
```

55 hidden rows: the same number as in the run report. There are 25 parts: twenty-four parishes and the row "outside every parish".
:::

## Notes and sources

1. LineReach: the specification `docs/SPEC.md` (section 3: everything that depends on the place comes as input; section 5: the six outputs; section 9: acceptance), the version plan `docs/ROADMAP.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach: the assumptions `docs/ASSUMPTIONS.md`, A4: the lines `line=busbar` and `line=bay` are conductors inside substations and are excluded.
3. Administración del Principado de Asturias, Unidades Administrativas, 2026 (Origen de los datos: Administración del Principado de Asturias, CC BY 4.0).
4. Dirección General del Catastro, INSPIRE Buildings, Lena, release of 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
5. Instituto Geográfico Nacional, BTN, theme "Energia", release of 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
6. OpenStreetMap, Geofabrik extract for Asturias, data up to 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
7. QGIS Documentation, User Manual, "List of functions": `coalesce` returns the first value of the list that is not NULL. Accessed 28.12.2026. <https://docs.qgis.org/latest/en/docs/user_manual/expressions/functions_list.html>
8. QGIS 4.4.0, the built-in PyQGIS documentation, read on 28.12.2026: `QgsProviderRegistry.decodeUri` (the parts of a layer's source, the key `path`), `Qgis.ProcessingAlgorithmFlag.NoThreading` (the algorithm must not be run in a background thread), `QgsProcessingParameterFolderDestination`.
9. The answers were obtained by us on 28 and 29.12.2026: the console in QGIS 4.4.0 and QGIS 3.44.16 (macOS); the reading check and the tests with the Python of QGIS 4.4.0 in the VS Code terminal.
