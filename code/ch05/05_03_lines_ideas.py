# Power lines of the 1:5000 map of Asturias (IDEAS) inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project. The service needs the internet.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

from pathlib import Path

import processing
from qgis.core import QgsFeatureRequest, QgsProject, QgsVectorLayer

# Take the data
url = "https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer"
type_name = "ServiciosInstalaciones:Líneas_eléctricas"
service_limit = 1000                     # the service gives at most 1000 features per request
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")
uri = f"url='{url}' typename='{type_name}' srsname='{target_crs}' version='2.0.0' restrictToRequestBBOX='1'"

# Check the input
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
ideas = QgsVectorLayer(uri, "ideas_asturias", "WFS")
if not ideas.isValid():
    raise ValueError(f"the layer {type_name} did not open: check the internet and the name of the layer")
if ideas.crs().authid() != target_crs:
    raise ValueError(f"{type_name} came in {ideas.crs().authid()}, expected {target_crs}")
print(f"{ideas.name()}: {ideas.featureCount()} features in the service, {ideas.crs().authid()}")

# Select
in_rectangle = list(ideas.getFeatures(QgsFeatureRequest().setFilterRect(zone.extent())))
print(f"in the rectangle of zone_1km: {len(in_rectangle)} features, the limit of the service is {service_limit}")
if len(in_rectangle) >= service_limit:
    raise ValueError(f"the rectangle holds {len(in_rectangle)} features: the service cuts the answer at {service_limit}, the result would be incomplete")
lines_ideas = processing.run("native:clip", {
    "INPUT": ideas,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_ideas.setName("lines_ideas")

# Calculate
total_km = sum(feature.geometry().length() for feature in lines_ideas.getFeatures()) / 1000
zone_geometry = next(zone.getFeatures()).geometry()
touching = len([feature for feature in in_rectangle if feature.geometry().intersects(zone_geometry)])

# Check the result
if lines_ideas.featureCount() == 0:
    raise ValueError("no IDEAS power line inside zone_1km")
if lines_ideas.crs().authid() != target_crs:
    raise ValueError(f"lines_ideas is in {lines_ideas.crs().authid()}, expected {target_crs}")
if lines_ideas.featureCount() != touching:
    raise ValueError(f"the clip gave {lines_ideas.featureCount()} features, but {touching} features of the rectangle touch the zone")
zone_with_tolerance = zone_geometry.buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_ideas.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['objectid']} goes outside zone_1km")
print(f"lines_ideas: {lines_ideas.featureCount()} features, {lines_ideas.crs().authid()}, {total_km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_ideas],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_ideas.name()}")

if project.mapLayersByName("lines_ideas"):
    print("the project already has the layer lines_ideas: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_ideas", "lines_ideas", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_ideas did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_ideas, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
