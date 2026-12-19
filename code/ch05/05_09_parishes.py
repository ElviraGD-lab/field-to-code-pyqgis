# Parishes of the municipality from the IDEAS map service, with the residential buildings
# and dwellings of each parish, saved to output/parishes.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer residential_buildings in the project.
# Data: Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026);
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path
from urllib.parse import urlencode

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_name = "LENA"               # as the field concejo writes it: capital letters
service = "https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query"
max_records = 2000                       # MaxRecordCount of the layer Parroquias
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "parishes.gpkg"
query = {
    "where": f"concejo = '{municipality_name}'",
    "outFields": "code,topo_ofi",
    "outSR": "25830",
    "f": "geojson",
}
parishes = QgsVectorLayer(f"{service}?{urlencode(query)}", "parishes_service", "ogr")
found = project.mapLayersByName("residential_buildings")

# Check the input
if not found:
    raise ValueError("the project has no layer residential_buildings: run the buildings script first")
buildings = found[0]
if not parishes.isValid() or parishes.featureCount() == 0:
    raise ValueError(f"no parishes for concejo = '{municipality_name}': check the name, in capital letters")
if parishes.featureCount() >= max_records:
    raise ValueError(f"{parishes.featureCount()} parishes: the answer of the service may be cut")
for layer in [parishes, buildings]:
    if layer.crs().authid() != target_crs:
        raise ValueError(f"{layer.name()} is in {layer.crs().authid()}, expected {target_crs}")
print(f"parishes: {parishes.featureCount()}, {parishes.crs().authid()}")

# Calculate
with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
by_parish = processing.run("native:statisticsbycategories", {
    "INPUT": with_parish,
    "VALUES_FIELD_NAME": "numberOfDwellings",
    "CATEGORIES_FIELD_NAME": ["code"],
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted = processing.run("native:joinattributestable", {
    "INPUT": parishes,
    "FIELD": "code",
    "INPUT_2": by_parish,
    "FIELD_2": "code",
    "FIELDS_TO_COPY": ["count", "sum"],  # count: residential buildings; sum: dwellings
    "METHOD": 1,
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted.setName("parishes")

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_parishes = int(sum(f["sum"] or 0 for f in parishes_counted.getFeatures()))
outside = [f for f in with_parish.getFeatures() if f["code"] is None]
outside_dwellings = sum(f["numberOfDwellings"] for f in outside)
if in_parishes + outside_dwellings != all_dwellings:
    raise ValueError(f"dwellings by parish {in_parishes} + outside {outside_dwellings} != all {all_dwellings}")
print(f"dwellings: all {all_dwellings}, in parishes {in_parishes}, outside every parish {outside_dwellings} ({len(outside)} buildings)")
small = [f["topo_ofi"] for f in parishes_counted.getFeatures() if (f["count"] or 0) < 5]
print(f"parishes with fewer than 5 residential buildings (numbers not published): {len(small)}")

# Save
processing.run("native:package", {
    "LAYERS": [parishes_counted],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {parishes_counted.name()}")

if project.mapLayersByName("parishes"):
    print("the project already has the layer parishes: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=parishes", "parishes", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer parishes did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: parishes, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
