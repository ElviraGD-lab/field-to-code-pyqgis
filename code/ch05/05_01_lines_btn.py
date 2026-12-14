# Power lines of the BTN inside the 1 km zone, saved to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: BTN 2026 CC-BY 4.0 ign.es (theme Energia, release of 26 June 2026).
# Result: Obra derivada de BTN 2026 CC-BY 4.0 ign.es

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
btn_layer_name = "btn0710l_lin_elec"     # BTN entity 0710L: power lines
voltage_field = "tensi_0710"             # voltage class of a line, a code
voltage_classes = {"01": "< 100 kV", "02": "100-150 kV", "03": "220 kV", "04": "400 kV"}   # BTN specification
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
btn_file = Path(project.homePath()) / "data" / "BTN_T_energia.gpkg"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")

# Check the input
if not btn_file.exists():
    raise ValueError(f"no file {btn_file}: download the BTN theme Energia and unpack it into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
btn = QgsVectorLayer(f"{btn_file}|layername={btn_layer_name}", "btn_spain", "ogr")
if not btn.isValid():
    raise ValueError(f"the layer {btn_layer_name} did not open from {btn_file.name}")
if voltage_field not in btn.fields().names():
    raise ValueError(f"{btn_layer_name}: no field {voltage_field}, the fields are {btn.fields().names()}")
print(f"{btn.name()}: {btn.featureCount()} features, {btn.crs().authid()}")

# Select
btn_utm = processing.run("native:reprojectlayer", {
    "INPUT": btn,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn = processing.run("native:clip", {
    "INPUT": btn_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn.setName("lines_btn")

# Calculate
length_km = {}                           # voltage code -> length of the lines in kilometres
for feature in lines_btn.getFeatures():
    code = feature[voltage_field]
    length_km[code] = length_km.get(code, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_btn.featureCount() == 0:
    raise ValueError("no BTN line inside zone_1km")
if lines_btn.crs().authid() != target_crs:
    raise ValueError(f"lines_btn is in {lines_btn.crs().authid()}, expected {target_crs}")
unknown_codes = [code for code in length_km if code not in voltage_classes]
if unknown_codes:
    raise ValueError(f"voltage codes that the specification does not list: {unknown_codes}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_btn.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['id']} goes outside zone_1km")
print(f"lines_btn: {lines_btn.featureCount()} features, {lines_btn.crs().authid()}, {total_km:.1f} km")
for code, km in sorted(length_km.items()):
    print(f"  {code} ({voltage_classes[code]}): {km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_btn],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_btn.name()}")

if project.mapLayersByName("lines_btn"):
    print("the project already has the layer lines_btn: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_btn", "lines_btn", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_btn did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_btn, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
