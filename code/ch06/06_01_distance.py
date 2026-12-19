# Distance from the wall of every residential building to the nearest overhead line
# of BTN or OpenStreetMap, with the source and the voltage class of that line,
# saved to output/buildings.gpkg as the layer buildings_distance.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers residential_buildings, lines_btn and lines_osm in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core


def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none."""
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code


def nearest_line(index: QgsSpatialIndex, geometry) -> tuple[float, int]:
    """Distance in metres from geometry to the nearest line of the index, and the id of that line."""
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])


# Take the data
layer_names = ["residential_buildings", "lines_btn", "lines_osm"]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "buildings.gpkg"

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["residential_buildings"]
lines_btn = layers["lines_btn"]
lines_osm = layers["lines_osm"]
print(f"buildings: {buildings.featureCount()}, BTN lines: {lines_btn.featureCount()}, OSM lines: {lines_osm.featureCount()}")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=flags)
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=flags)

results = {}                             # localId -> (distance in metres, source, voltage class)
for building in buildings.getFeatures():
    geometry = building.geometry()
    distance_btn, id_btn = nearest_line(index_btn, geometry)
    distance_osm, id_osm = nearest_line(index_osm, geometry)
    if distance_btn <= distance_osm:
        results[building["localId"]] = (distance_btn, "BTN", lines_btn.getFeature(id_btn)["tensi_0710"])
    else:
        results[building["localId"]] = (distance_osm, "OSM", class_of_tag(lines_osm.getFeature(id_osm)["voltage"]))

new_fields = [("distance_m", 0, 10, 2), ("line_source", 2, 3, 0), ("voltage_class", 2, 10, 0)]   # name, type, length, precision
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
buildings_distance = layer
buildings_distance.setName("buildings_distance")

positions = [buildings_distance.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in buildings_distance.getFeatures():
    distance_m, source, voltage = results[feature["localId"]]
    changes[feature.id()] = {positions[0]: distance_m, positions[1]: source, positions[2]: voltage}
buildings_distance.dataProvider().changeAttributeValues(changes)

# Check the result
if len(results) != buildings.featureCount():
    raise ValueError(f"{len(results)} distances for {buildings.featureCount()} buildings")
empty = [f for f in buildings_distance.getFeatures() if f["distance_m"] is None]
if empty:
    raise ValueError(f"{len(empty)} buildings have no distance")
on_the_line = len([f for f in buildings_distance.getFeatures() if f["distance_m"] == 0])
by_class = {}                            # voltage class -> [buildings, dwellings]
for feature in buildings_distance.getFeatures():
    row = by_class.setdefault(feature["voltage_class"], [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]
print(f"buildings_distance: {buildings_distance.featureCount()} buildings, {buildings_distance.crs().authid()}")
print(f"  nearest line from BTN: {len([f for f in buildings_distance.getFeatures() if f['line_source'] == 'BTN'])}, from OSM: {len([f for f in buildings_distance.getFeatures() if f['line_source'] == 'OSM'])}")
print(f"  buildings that the mapped line crosses (distance 0): {on_the_line}")
print("  by voltage class of the nearest line (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
for code in sorted(by_class):
    print(f"    {code:10} {by_class[code][0]:5} buildings {by_class[code][1]:5} dwellings")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_distance],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {buildings_distance.name()}")

if project.mapLayersByName("buildings_distance"):
    print("the project already has the layer buildings_distance: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=buildings_distance", "buildings_distance", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_distance did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_distance, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
