# Distance band of every residential building, and the table of buildings and dwellings
# by parish and band, with the small numbers hidden so that they cannot be found again.
# Saves the layer buildings_bands to output/buildings.gpkg and the table to output/table_by_parish.csv.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers buildings_distance and parishes in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
min_buildings = 5                        # fewer residential buildings than this: the numbers are hidden
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
project_folder = Path(project.homePath())
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
buildings_file = project_folder / "output" / "buildings.gpkg"
table_file = project_folder / "output" / "table_by_parish.csv"

# Check the input
layers = {}
for name in ["buildings_distance", "parishes"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["buildings_distance"]
parishes = layers["parishes"]
bands = core.read_bands(bands_file)
print(f"buildings: {buildings.featureCount()}, parishes: {parishes.featureCount()}, bands: {len(bands)}")

# Calculate
building_band = {}                       # localId -> band
for building in buildings.getFeatures():
    band = core.band_for_distance(building["distance_m"], bands)
    if band is None:
        raise ValueError(f"no band for the distance {building['distance_m']}")
    building_band[building["localId"]] = band

buildings_bands = processing.run("native:fieldcalculator", {
    "INPUT": buildings,
    "FIELD_NAME": "band",
    "FIELD_TYPE": 1,                     # 1: whole number
    "FIELD_LENGTH": 2,
    "FIELD_PRECISION": 0,
    "FORMULA": "NULL",                   # empty for now, filled from building_band below
    "OUTPUT": "memory:",
})["OUTPUT"]
buildings_bands.setName("buildings_bands")
position = buildings_bands.fields().indexOf("band")
changes = {f.id(): {position: building_band[f["localId"]]} for f in buildings_bands.getFeatures()}
buildings_bands.dataProvider().changeAttributeValues(changes)

with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings_bands,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]

cells = {}                               # (parish code, band) -> [buildings, dwellings]
for feature in with_parish.getFeatures():
    row = cells.setdefault((feature["code"], feature["band"]), [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]

parish_rows = sorted((f["topo_ofi"], f["code"]) for f in parishes.getFeatures())
parish_rows.append(("outside every parish", None))
codes = [code for name, code in parish_rows]
band_numbers = [band.band for band in bands]
hidden = core.cells_to_hide(cells, codes, band_numbers, min_buildings)

table = []                               # one row per parish and band
for parish_name, code in parish_rows:
    for band in bands:
        n_buildings, n_dwellings = cells.get((code, band.band), [0, 0])
        is_hidden = (code, band.band) in hidden
        table.append({
            "parish_code": code if code is not None else "",
            "parish": parish_name,
            "band": band.band,
            "band_label": band.label,
            "buildings": "" if is_hidden else n_buildings,
            "dwellings": "" if is_hidden else n_dwellings,
            "hidden": "yes" if is_hidden else "no",
        })

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_cells = sum(row[1] for row in cells.values())
if in_cells != all_dwellings:
    raise ValueError(f"dwellings in the table {in_cells} != dwellings by building {all_dwellings}")
if len(table) != len(parish_rows) * len(bands):
    raise ValueError(f"{len(table)} rows, expected {len(parish_rows) * len(bands)}")
for code in codes:
    if len([band for band in band_numbers if (code, band) in hidden]) == 1:
        raise ValueError(f"parish {code}: one hidden cell could be found by subtraction")
for band in band_numbers:
    if len([code for code in codes if (code, band) in hidden]) == 1:
        raise ValueError(f"band {band}: one hidden cell could be found by subtraction")
print(f"buildings_bands: {buildings_bands.featureCount()} buildings, {buildings_bands.crs().authid()}")
print("  by band, all of Lena:")
for band in bands:
    n_buildings = sum(row[0] for (code, b), row in cells.items() if b == band.band)
    n_dwellings = sum(row[1] for (code, b), row in cells.items() if b == band.band)
    print(f"    {band.band} {band.label:31} {n_buildings:5} buildings {n_dwellings:5} dwellings")
print(f"table: {len(table)} rows ({len(parish_rows)} parish rows x {len(bands)} bands), dwellings {in_cells} = {all_dwellings}")
small = len([key for key in hidden if cells.get(key, [0, 0])[0] < min_buildings])
print(f"  hidden: {len(hidden)} rows ({small} with fewer than {min_buildings} residential buildings, {len(hidden) - small} so that they cannot be found by subtraction)")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_bands],
    "OUTPUT": str(buildings_file),
    "OVERWRITE": False,
})
print(f"saved: {buildings_file.name}, layer {buildings_bands.name()}")

with open(table_file, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
    writer.writeheader()
    writer.writerows(table)
print(f"saved: {table_file.name}, {len(table)} rows")

if project.mapLayersByName("buildings_bands"):
    print("the project already has the layer buildings_bands: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{buildings_file}|layername=buildings_bands", "buildings_bands", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_bands did not open from {buildings_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_bands, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
