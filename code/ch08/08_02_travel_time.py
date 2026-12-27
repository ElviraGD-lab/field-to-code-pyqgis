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
