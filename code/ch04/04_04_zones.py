# Boundary of one municipality and the zones around it, saved to output/boundary.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
# Margins: LineReach specification, section 3: lines 1 km, roads and fire stations 20 km.

import math
from pathlib import Path

import processing

# Take the data
municipality_code = 33033        # Lena
code_field = "CODIGO_INE"        # INE municipality code
zone_margins_m = {"zone_1km": 1000, "zone_20km": 20000}   # layer name -> margin in metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "boundary.gpkg"
layers = project.mapLayersByName("municipalities")

# Check the input
if not layers:
    raise ValueError("the project has no layer municipalities: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError("the layer municipalities did not load: check the internet connection")
if code_field not in municipalities.fields().names():
    raise ValueError(f"municipalities: no field {code_field}, the fields are {municipalities.fields().names()}")
if not output_file.parent.exists():
    raise ValueError(f"no folder {output_file.parent}: create the folder output in the workspace")
print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}")

# Select
boundary = processing.run("native:extractbyexpression", {
    "INPUT": municipalities,
    "EXPRESSION": f'"{code_field}" = {municipality_code}',
    "OUTPUT": "memory:",
})["OUTPUT"]
if boundary.featureCount() != 1:
    raise ValueError(f"{boundary.featureCount()} features with {code_field} = {municipality_code}, expected exactly 1")
boundary.setName("boundary")

# Calculate
zones = []                        # one zone layer per margin, in the same order
for zone_name, margin_m in zone_margins_m.items():
    zone = processing.run("native:buffer", {
        "INPUT": boundary,
        "DISTANCE": margin_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    zone.setName(zone_name)
    zones.append(zone)

# Check the result
boundary_feature = next(boundary.getFeatures())
boundary_geometry = boundary_feature.geometry()
boundary_km2 = boundary_geometry.area() / 1_000_000
perimeter_km = boundary_geometry.length() / 1000
print(f"boundary: {boundary_feature['CONCEJO']} ({municipality_code}), {boundary_km2:.1f} km2, perimeter {perimeter_km:.1f} km")
for zone in zones:
    margin_km = zone_margins_m[zone.name()] / 1000
    zone_geometry = next(zone.getFeatures()).geometry()
    zone_km2 = zone_geometry.area() / 1_000_000
    limit_km2 = boundary_km2 + perimeter_km * margin_km + math.pi * margin_km ** 2
    if not zone_geometry.contains(boundary_geometry):
        raise ValueError(f"{zone.name()} does not contain the boundary")
    if not boundary_km2 < zone_km2 <= limit_km2:
        raise ValueError(f"{zone.name()}: {zone_km2:.1f} km2 is outside the expected range, from {boundary_km2:.1f} to {limit_km2:.1f} km2")
    print(f"{zone.name()}: margin {margin_km} km, {zone_km2:.1f} km2, between {boundary_km2:.1f} and {limit_km2:.1f} km2")

# Save
processing.run("native:package", {
    "LAYERS": [boundary] + zones,
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layers {[layer.name() for layer in [boundary] + zones]}")

for layer_name in ["zone_20km", "zone_1km", "boundary"]:
    if project.mapLayersByName(layer_name):
        print(f"the project already has the layer {layer_name}: nothing to add")
    else:
        saved_layer = QgsVectorLayer(f"{output_file}|layername={layer_name}", layer_name, "ogr")
        if not saved_layer.isValid():
            raise ValueError(f"the layer {layer_name} did not open from {output_file.name}")
        project.addMapLayer(saved_layer)
        print(f"added to the project: {layer_name}, {saved_layer.featureCount()} feature, {saved_layer.crs().authid()}")
