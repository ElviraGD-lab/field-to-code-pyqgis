# Do the three maps of power lines agree? For each map, the share of its length
# that has a line of another map within 5 m and within 10 m, inside the 1 km zone.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers lines_btn, lines_osm and lines_ideas in the project.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer


def nearest_distances(points_layer: QgsVectorLayer, lines_layer: QgsVectorLayer) -> list[float]:
    """Distance in metres from every point of points_layer to the nearest line of lines_layer."""
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances


def share_within(distances: list[float], limit: float) -> float:
    """Share of the distances that are not larger than limit."""
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)


# Take the data
layer_names = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
step_m = 5                  # one point every 5 m of line: each point stands for 5 m
tolerances_m = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
target_crs = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(layer_names[name])
    if not found:
        raise ValueError(f"the project has no layer {layer_names[name]}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{layer_names[name]} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]

# Calculate
points = {}
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {
        "INPUT": layers[name],
        "DISTANCE": step_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    km = sum(feature.geometry().length() for feature in layers[name].getFeatures()) / 1000
    print(f"{name}: {layers[name].featureCount()} lines, {km:.1f} km, {points[name].featureCount()} points")

results = {}
for name in layers:
    for other in layers:
        if name != other:
            results[f"{name} -> {other}"] = nearest_distances(points[name], layers[other])

# Check the result
for key in results:
    name = key.split(" -> ")[0]
    if len(results[key]) != points[name].featureCount():
        raise ValueError(f"{key}: {len(results[key])} distances for {points[name].featureCount()} points")

print("share of the length of the first map that has a line of the second map nearby:")
for key in results:
    shares = [share_within(results[key], limit) for limit in tolerances_m]
    far_km = len([d for d in results[key] if d > max(tolerances_m)]) * step_m / 1000
    print(f"  {key:14} within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}   beyond {max(tolerances_m)} m {far_km:.1f} km")
