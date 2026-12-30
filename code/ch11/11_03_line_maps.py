# Do the three maps of power lines agree inside the municipality? (question RQ1 of the LineReach study)
# For each pair of maps: the share of the length of the first map that has a line of the second map
# within 5 m and within 10 m, both directions; for BTN and OpenStreetMap also by voltage class.
# As registered: every map clipped to the boundary of the municipality.
# Exploratory: the second map clipped 10 m wider than the boundary; and lines of the same voltage class only.
# The same script runs in the project of any municipality that has the four layers.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003; Unidades Administrativas, 2026)
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

LAYER_NAMES = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
STEP_M = 5                  # one point every 5 m of line: each point stands for 5 m
TOLERANCES_M = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
EDGE_M = 10                 # exploratory: the second map is clipped this much wider than the boundary
TARGET_CRS = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres


def clipped(lines: QgsVectorLayer, area: QgsVectorLayer) -> QgsVectorLayer:
    """The lines cut to the area."""
    return processing.run("native:clip", {"INPUT": lines, "OVERLAY": area, "OUTPUT": "memory:"})["OUTPUT"]


def nearest_distances(points: list, lines: list) -> list[float]:
    """Distance in metres from every point to the nearest of the lines; an empty list if there are no lines."""
    if not lines:
        return []
    index = QgsSpatialIndex(flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    for line in lines:
        index.addFeature(line)
    distances = []
    for point in points:
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min(index.geometry(line_id).distance(point.geometry()) for line_id in ids))
    return distances


def shares(distances: list[float]) -> str:
    """The shares of the distances within each tolerance, as text; a dash if there is nothing to compare with."""
    if not distances:
        return "       -          -"
    return "  ".join(f"{len([d for d in distances if d <= limit]) / len(distances):9.1%}" for limit in TOLERANCES_M)


def voltage_code(source: str, feature) -> str:
    """BTN voltage class of a line or of a point on it: the field of BTN, or the class of the OpenStreetMap tag."""
    if source == "BTN":
        return feature["tensi_0710"]
    return core.class_of_tag(feature["voltage"])


# Take the data
project = QgsProject.instance()

# Check the input
layers = {}
for name in ["boundary"] + list(LAYER_NAMES.values()):
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != TARGET_CRS:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {TARGET_CRS}")
    layers[name] = found[0]
boundary = layers["boundary"]
if boundary.featureCount() != 1:
    raise ValueError(f"boundary has {boundary.featureCount()} features, expected exactly 1")

# Select: every map inside the boundary, and inside the boundary made 10 m wider
wider = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": EDGE_M, "OUTPUT": "memory:"})["OUTPUT"]
inside = {source: clipped(layers[name], boundary) for source, name in LAYER_NAMES.items()}
inside_wider = {source: clipped(layers[name], wider) for source, name in LAYER_NAMES.items()}

# Calculate
points = {}
print("length of the lines inside the boundary:")
for source in LAYER_NAMES:
    layer = processing.run("native:pointsalonglines", {"INPUT": inside[source], "DISTANCE": STEP_M, "OUTPUT": "memory:"})["OUTPUT"]
    points[source] = list(layer.getFeatures())
    km = sum(line.geometry().length() for line in inside[source].getFeatures()) / 1000
    print(f"  {source:6} {inside[source].featureCount():4} lines  {km:6.1f} km  {len(points[source]):6} points")
pairs = [(first, second) for first in LAYER_NAMES for second in LAYER_NAMES if first != second]
lines_inside = {source: list(inside[source].getFeatures()) for source in LAYER_NAMES}
lines_wider = {source: list(inside_wider[source].getFeatures()) for source in LAYER_NAMES}
strict = {pair: nearest_distances(points[pair[0]], lines_inside[pair[1]]) for pair in pairs}
with_edge = {pair: nearest_distances(points[pair[0]], lines_wider[pair[1]]) for pair in pairs}

# Check the result
for pair in pairs:
    if len(strict[pair]) != len(points[pair[0]]) or len(with_edge[pair]) != len(points[pair[0]]):
        raise ValueError(f"{pair}: the number of distances differs from the number of points")
    if any(wide > narrow + 0.001 for narrow, wide in zip(strict[pair], with_edge[pair])):
        raise ValueError(f"{pair}: a distance grew when the second map was clipped wider")

header = "  ".join(f"within {limit:2} m" for limit in TOLERANCES_M)
print(f"share of the length of the first map with a line of the second map nearby ({header}):")
print("  as registered, both maps inside the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(strict[pair])}")
print(f"  exploratory, the second map {EDGE_M} m wider than the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(with_edge[pair])}")

print("by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
print("  class        km    as registered, any line of the second map    exploratory, lines of the same class only")
for first, second in [("BTN", "OSM"), ("OSM", "BTN")]:
    codes = [voltage_code(first, point) for point in points[first]]
    for code in sorted(set(codes)):
        of_class = [point for point, point_code in zip(points[first], codes) if point_code == code]
        to_any = [d for d, point_code in zip(strict[(first, second)], codes) if point_code == code]
        same_class = [line for line in lines_inside[second] if voltage_code(second, line) == code]
        to_same = nearest_distances(of_class, same_class)
        print(f"  {first:5} to {second:5} {code:10} {len(of_class) * STEP_M / 1000:6.1f}   {shares(to_any)}        {shares(to_same)}")
