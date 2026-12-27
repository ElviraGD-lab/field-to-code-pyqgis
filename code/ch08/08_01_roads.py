# Roads of OpenStreetMap inside the 20 km zone, with the speed and the minutes of every segment,
# saved to output/roads.gpkg as the layer roads.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_20km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
speeds_file = Path(project.homePath()).parent / "linereach" / "config" / "road_speeds.csv"
output_file = Path(project.homePath()) / "output" / "roads.gpkg"
zones = project.mapLayersByName("zone_20km")
speeds = core.read_speeds(speeds_file)   # road class -> km/h, from the settings file

# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_20km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_20km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
print(f"speeds: {len(speeds)} road classes from {speeds_file.name}")

# Select
classes = ", ".join(f"'{road_class}'" for road_class in speeds)   # 'motorway', 'motorway_link', ...
roads_asturias = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": f'"highway" IN ({classes})',   # only the classes that have a speed
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"roads of Asturias with a speed: {roads_asturias.featureCount()} features")
roads_utm = processing.run("native:reprojectlayer", {
    "INPUT": roads_asturias,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": roads_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_maxspeed = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "maxspeed",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['maxspeed']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
with_oneway = processing.run("native:fieldcalculator", {
    "INPUT": with_maxspeed,
    "FIELD_NAME": "oneway",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 10,
    "FORMULA": """hstore_to_map("other_tags")['oneway']""",   # direction, used when routes are built
    "OUTPUT": "memory:",
})["OUTPUT"]
new_fields = [("speed_kmh", 0, 6, 1), ("minutes", 0, 10, 4)]   # name, type, length, precision
layer = with_oneway
for name, field_type, length, precision in new_fields:
    layer = processing.run("native:fieldcalculator", {
        "INPUT": layer,
        "FIELD_NAME": name,
        "FIELD_TYPE": field_type,         # 0: decimal number
        "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision,
        "FORMULA": "NULL",                # empty for now, filled below
        "OUTPUT": "memory:",
    })["OUTPUT"]
roads = layer
roads.setName("roads")
positions = [roads.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in roads.getFeatures():
    speed = core.road_speed(feature["highway"], feature["maxspeed"], speeds)   # the class or a stricter sign
    length_km = feature.geometry().length() / 1000
    changes[feature.id()] = {positions[0]: speed, positions[1]: core.segment_minutes(length_km, speed)}
roads.dataProvider().changeAttributeValues(changes)

# Check the result
if roads.featureCount() == 0:
    raise ValueError("no road inside zone_20km")
no_speed = [f["osm_id"] for f in roads.getFeatures() if f["speed_kmh"] is None]
if no_speed:
    raise ValueError(f"roads without a speed: {no_speed[:5]}")
lowered = [f for f in roads.getFeatures() if f["speed_kmh"] < speeds[f["highway"]]]
total_km = sum(f.geometry().length() for f in roads.getFeatures()) / 1000
total_hours = sum(f["minutes"] for f in roads.getFeatures()) / 60
print(f"roads: {roads.featureCount()} segments, {roads.crs().authid()}, {total_km:.1f} km")
one_way = [f for f in roads.getFeatures() if f["oneway"] in ("yes", "-1")]   # -1: against the line direction
print(f"segments slower than their class because of maxspeed: {len(lowered)}")
print(f"one-way segments: {len(one_way)}, {sum(f.geometry().length() for f in one_way) / 1000:.1f} km")
print(f"time to drive every segment once: {total_hours:.1f} h")

# Save
processing.run("native:package", {
    "LAYERS": [roads],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {roads.name()}")

if project.mapLayersByName("roads"):
    print("the project already has the layer roads: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=roads", "roads", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer roads did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: roads, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
