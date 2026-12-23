# The completeness map of the line data: every line of each map (BTN, OpenStreetMap, IDEAS) cut into
# pieces of 10 m; each piece inside the municipality gets the number of maps that hold a line within
# 10 m of its middle: 3 (all maps agree), 2, or 1 (the line is only on this map).
# Saved to output/completeness.gpkg as the layer line_completeness, drawn in three colours.
# A line that is on none of the maps cannot appear here: only the network operator's data show it.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas,
# Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

from pathlib import Path

import processing
from qgis.core import (QgsCategorizedSymbolRenderer, QgsLineSymbol, QgsProject, QgsRendererCategory,
                       QgsSpatialIndex, QgsVectorLayer)

piece_length = 10                         # metres
tolerance = 10                            # metres: a line of another map this near counts as the same line
target_crs = "EPSG:25830"


def nearest_distance(index: QgsSpatialIndex, geometry) -> float:
    """Distance in metres from geometry to the nearest line of the index."""
    ids = index.nearestNeighbor(geometry, 1)
    return min(index.geometry(line_id).distance(geometry) for line_id in ids)


# Take the data
project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "completeness.gpkg"
names = {"btn": "BTN", "osm": "OpenStreetMap", "ideas": "IDEAS"}

# Check the input
maps = {}
for name in names:
    found = project.mapLayersByName("lines_" + name)
    if not found:
        raise ValueError(f"the project has no layer lines_{name}")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"lines_{name} is in {found[0].crs().authid()}, expected {target_crs}")
    maps[name] = found[0]
boundary = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
if output_file.exists():
    raise ValueError(f"{output_file.name} exists: move it to archive/ before making it again")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
parts = []
kilometres = {}                           # (map, number of maps) -> km
for name, layer in maps.items():
    pieces = processing.run("native:splitlinesbylength", {
        "INPUT": layer, "LENGTH": piece_length, "OUTPUT": "memory:"})["OUTPUT"]
    for field_name, field_type, length in [("source", 2, 20), ("on_maps", 1, 1)]:
        pieces = processing.run("native:fieldcalculator", {
            "INPUT": pieces, "FIELD_NAME": field_name, "FIELD_TYPE": field_type,   # 1: whole number, 2: text
            "FIELD_LENGTH": length, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
    source_index = pieces.fields().indexOf("source")
    count_index = pieces.fields().indexOf("on_maps")
    changes = {}
    for piece in pieces.getFeatures():
        geometry = piece.geometry()
        middle = geometry.interpolate(geometry.length() / 2)
        if not boundary.contains(middle):
            continue                      # outside the municipality: the other maps may be cut off there
        count = 1 + sum(1 for other in maps if other != name and nearest_distance(index[other], middle) <= tolerance)
        changes[piece.id()] = {source_index: names[name], count_index: count}
        key = (names[name], count)
        kilometres[key] = kilometres.get(key, 0) + geometry.length() / 1000
    pieces.dataProvider().changeAttributeValues(changes)
    parts.append(pieces)
merged = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
completeness = processing.run("native:extractbyexpression", {
    "INPUT": merged, "EXPRESSION": '"on_maps" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
completeness = processing.run("native:retainfields", {
    "INPUT": completeness, "FIELDS": ["source", "on_maps"], "OUTPUT": "memory:"})["OUTPUT"]
completeness.setName("line_completeness")

# Check the result
total = sum(kilometres.values())
in_layer = sum(f.geometry().length() for f in completeness.getFeatures()) / 1000
if abs(total - in_layer) > 0.001:
    raise ValueError(f"{in_layer:.3f} km in the layer, {total:.3f} km counted")
if sorted({f["on_maps"] for f in completeness.getFeatures()}) != [1, 2, 3]:
    raise ValueError("on_maps must be 1, 2 or 3")
print(f"line_completeness: {completeness.featureCount()} pieces, {in_layer:.1f} km inside the municipality")
for label in names.values():
    row = [kilometres.get((label, count), 0) for count in (3, 2, 1)]
    print(f"  {label:14} on 3 maps {row[0]:6.1f} km, on 2 {row[1]:6.1f} km, only here {row[2]:6.1f} km "
          f"({100 * row[2] / sum(row):.1f} %)")

# Save
processing.run("native:package", {"LAYERS": [completeness], "OUTPUT": str(output_file), "OVERWRITE": False})
saved = QgsVectorLayer(f"{output_file}|layername=line_completeness", "line_completeness", "ogr")
if not saved.isValid():
    raise ValueError(f"the layer line_completeness did not open from {output_file.name}")
categories = []
for count, colour, label in [(3, "#969696", "on all three maps"), (2, "#fd8d3c", "on two maps"),
                             (1, "#d7301f", "only on one map")]:
    symbol = QgsLineSymbol.createSimple({"color": colour, "width": "0.8"})
    categories.append(QgsRendererCategory(count, symbol, label))
saved.setRenderer(QgsCategorizedSymbolRenderer("on_maps", categories))
project.addMapLayer(saved)
print(f"saved: {output_file.name}, layer line_completeness; added to the project")
