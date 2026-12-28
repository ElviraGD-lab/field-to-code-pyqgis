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


# Calculate: every building joined in a straight line to the nearest node that a station reaches
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    if nearest_station(node, names)[0] is None:
        continue                         # no road from a station leads to this node: buildings are not joined to it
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
    