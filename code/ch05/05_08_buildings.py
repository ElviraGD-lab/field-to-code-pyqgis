# Residential buildings of the municipality from the cadastre, saved to output/buildings.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer boundary in the project.
# Data: Dirección General del Catastro, INSPIRE Buildings, municipality 33033 (Lena), release of 21 August 2026.
# Result: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_code = "33033"              # Lena, the code in the name of the cadastre file
residential_rule = "\"currentUse\" = '1_residential'"   # our rule: the main use of the building is residential
kept_fields = ["localId", "currentUse", "numberOfDwellings"]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
cadastre_file = Path(project.homePath()) / "data" / f"A.ES.SDGC.BU.{municipality_code}.zip"
gml_name = f"A.ES.SDGC.BU.{municipality_code}.building.gml"
output_file = Path(project.homePath()) / "output" / "buildings.gpkg"
boundaries = project.mapLayersByName("boundary")

# Check the input
if not cadastre_file.exists():
    raise ValueError(f"no file {cadastre_file}: download the cadastre buildings and put the ZIP into the folder data")
if not boundaries:
    raise ValueError("the project has no layer boundary: run the zones script first")
boundary_layer = boundaries[0]
if boundary_layer.crs().authid() != target_crs:
    raise ValueError(f"boundary is in {boundary_layer.crs().authid()}, expected {target_crs}")
buildings = QgsVectorLayer(f"/vsizip/{cadastre_file}/{gml_name}", "buildings", "ogr")
if not buildings.isValid():
    raise ValueError(f"the layer {gml_name} did not open from {cadastre_file.name}")
for field in kept_fields:
    if field not in buildings.fields().names():
        raise ValueError(f"{gml_name}: no field {field}")
print(f"{gml_name}: {buildings.featureCount()} buildings, {buildings.crs().authid()}")

# Select
selected = processing.run("native:extractbyexpression", {
    "INPUT": buildings,
    "EXPRESSION": residential_rule,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_utm = processing.run("native:reprojectlayer", {
    "INPUT": selected,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_multi = processing.run("native:promotetomulti", {
    "INPUT": selected_utm,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings = processing.run("native:retainfields", {
    "INPUT": selected_multi,
    "FIELDS": kept_fields,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings.setName("residential_buildings")

# Calculate
buildings_by_use = {}                    # current use -> number of buildings
dwellings_by_use = {}                    # current use -> number of dwellings
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    buildings_by_use[use] = buildings_by_use.get(use, 0) + 1
    dwellings_by_use[use] = dwellings_by_use.get(use, 0) + feature["numberOfDwellings"]
all_dwellings = sum(dwellings_by_use.values())
our_dwellings = dwellings_by_use["1_residential"]
without_dwellings = len([f for f in residential_buildings.getFeatures() if f["numberOfDwellings"] == 0])
boundary_geometry = next(boundary_layer.getFeatures()).geometry()
not_inside = [f for f in residential_buildings.getFeatures() if not boundary_geometry.contains(f.geometry())]

# Check the result
if sum(buildings_by_use.values()) != buildings.featureCount():
    raise ValueError("the buildings counted by use do not add up to all buildings")
if residential_buildings.featureCount() != buildings_by_use["1_residential"]:
    raise ValueError("the selection and the count by use disagree on residential buildings")
if sum(f["numberOfDwellings"] for f in residential_buildings.getFeatures()) != our_dwellings:
    raise ValueError("the dwellings of the selection and of the count by use disagree")
if residential_buildings.crs().authid() != target_crs:
    raise ValueError(f"residential_buildings is in {residential_buildings.crs().authid()}, expected {target_crs}")
print(f"residential_buildings: {residential_buildings.featureCount()} buildings, {our_dwellings} dwellings, {residential_buildings.crs().authid()}")
print(f"  residential buildings with 0 dwellings: {without_dwellings}")
print(f"  dwellings in buildings of other use, not counted: {all_dwellings - our_dwellings} of {all_dwellings} ({(all_dwellings - our_dwellings) / all_dwellings:.2%})")
print(f"  residential buildings not inside the boundary: {len(not_inside)}, with {sum(f['numberOfDwellings'] for f in not_inside)} dwellings")

# Save
processing.run("native:package", {
    "LAYERS": [residential_buildings],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {residential_buildings.name()}")

if project.mapLayersByName("residential_buildings"):
    print("the project already has the layer residential_buildings: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=residential_buildings", "residential_buildings", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer residential_buildings did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: residential_buildings, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
