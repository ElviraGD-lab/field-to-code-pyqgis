# Power lines of OpenStreetMap inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
power_values = ["line", "minor_line"]    # overhead lines in OpenStreetMap; power=cable and location=underground are not taken
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")


# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
if "other_tags" not in osm.fields().names():
    raise ValueError(f"lines: no field other_tags, the fields are {osm.fields().names()}")
print(f"{osm.name()}: {osm.crs().authid()}, fields {len(osm.fields())}")

# Select
expression = """hstore_to_map("other_tags")['power'] IN ('line', 'minor_line')
    AND coalesce(hstore_to_map("other_tags")['location'], '') <> 'underground'"""
power_lines = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": expression,
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"power lines of Asturias: {power_lines.featureCount()} features")
osm_utm = processing.run("native:reprojectlayer", {
    "INPUT": power_lines,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": osm_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_power = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "power",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['power']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm = processing.run("native:fieldcalculator", {
    "INPUT": with_power,
    "FIELD_NAME": "voltage",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 40,
    "FORMULA": """hstore_to_map("other_tags")['voltage']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm.setName("lines_osm")

length_km = {}                           # voltage in kV, or None when the tag is missing -> kilometres
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        voltage_kv = core.parse_voltage(voltage_tag)
    else:
        voltage_kv = None
    length_km[voltage_kv] = length_km.get(voltage_kv, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_osm.featureCount() == 0:
    raise ValueError("no OpenStreetMap power line inside zone_1km")
if lines_osm.crs().authid() != target_crs:
    raise ValueError(f"lines_osm is in {lines_osm.crs().authid()}, expected {target_crs}")
wrong_power = [feature["osm_id"] for feature in lines_osm.getFeatures() if feature["power"] not in power_values]
if wrong_power:
    raise ValueError(f"lines whose tag power is not in {power_values}: {wrong_power}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_osm.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['osm_id']} goes outside zone_1km")
print(f"lines_osm: {lines_osm.featureCount()} features, {lines_osm.crs().authid()}, {total_km:.1f} km")
for voltage_kv in sorted([key for key in length_km if key is not None]):
    print(f"  {voltage_kv} kV: {length_km[voltage_kv]:.1f} km")
if None in length_km:
    print(f"  no voltage tag: {length_km[None]:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_osm],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_osm.name()}")

if project.mapLayersByName("lines_osm"):
    print("the project already has the layer lines_osm: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_osm", "lines_osm", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_osm did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_osm, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
