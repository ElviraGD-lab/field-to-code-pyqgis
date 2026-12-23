# The sample for the distance check: residential buildings drawn at random, the same number
# from every distance band, with the seed recorded in the checks file before the draw.
# Saved to output/checks.gpkg as the layer check_sample, with two empty fields to fill in by eye
# on the PNOA orthophoto. The sample is drawn once: if output/checks.gpkg exists, the script stops.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layer
# buildings_bands in the project.
# Orthophoto: PNOA máxima actualidad, IGN, WMS service pnoa-ma, CC BY 4.0 scne.es

import csv
import random
from pathlib import Path

import processing
from qgis.core import QgsFillSymbol, QgsProject, QgsRasterLayer, QgsVectorLayer

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres
ortho_uri = ("crs=EPSG:25830&format=image/jpeg&layers=OI.OrthoimageCoverage&styles="
             "&url=https://www.ign.es/wms-inspire/pnoa-ma")

project = QgsProject.instance()
project_folder = Path(project.homePath())
checks_file = project_folder.parent / "linereach" / "config" / "checks.csv"
sample_file = project_folder / "output" / "checks.gpkg"

settings = {}
with open(checks_file, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["check"] == "distances":
            settings[row["parameter"]] = int(row["value"])
per_band = settings["buildings_per_band"]
seed = settings["seed"]

# Check the input
if sample_file.exists():
    raise ValueError(f"{sample_file.name} exists: the sample is drawn once and is not drawn again")
found = project.mapLayersByName("buildings_bands")
if not found:
    raise ValueError("the project has no layer buildings_bands")
buildings = found[0]
if buildings.crs().authid() != target_crs:
    raise ValueError(f"buildings_bands is in {buildings.crs().authid()}, expected {target_crs}")
ids = {}
for building in buildings.getFeatures():
    ids.setdefault(building["band"], []).append(building["localId"])
for band in ids:
    ids[band].sort()                     # a fixed order, so that the seed always gives the same draw
    if len(ids[band]) < per_band:
        raise ValueError(f"band {band} has {len(ids[band])} buildings, fewer than {per_band}")
print(f"seed {seed}, {per_band} buildings from each of the bands {sorted(ids)}")

# Calculate
rng = random.Random(seed)
chosen = []
for band in sorted(ids):
    chosen += rng.sample(ids[band], per_band)
expression = '"localId" IN (' + ", ".join("'" + local_id + "'" for local_id in chosen) + ")"
sample = processing.run("native:extractbyexpression", {
    "INPUT": buildings, "EXPRESSION": expression, "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:retainfields", {
    "INPUT": sample, "FIELDS": ["localId"],  # no distance and no band: the check is done blind
    "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_distance_m", "FIELD_TYPE": 0,   # decimal
    "FIELD_LENGTH": 10, "FIELD_PRECISION": 1, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_note", "FIELD_TYPE": 2,         # text
    "FIELD_LENGTH": 200, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample.setName("check_sample")

# Check the result
if sample.featureCount() != per_band * len(ids):
    raise ValueError(f"{sample.featureCount()} buildings in the sample, expected {per_band * len(ids)}")
if sample.fields().names() != ["localId", "seen_distance_m", "seen_note"]:
    raise ValueError(f"unexpected fields: {sample.fields().names()}")
print(f"check_sample: {sample.featureCount()} buildings, fields {sample.fields().names()}")

# Save
processing.run("native:package", {"LAYERS": [sample], "OUTPUT": str(sample_file), "OVERWRITE": False})
print(f"saved: {sample_file.name}, layer check_sample")

saved = QgsVectorLayer(f"{sample_file}|layername=check_sample", "check_sample", "ogr")
if not saved.isValid():
    raise ValueError(f"the layer check_sample did not open from {sample_file.name}")
saved.renderer().setSymbol(QgsFillSymbol.createSimple({
    "style": "no", "outline_color": "#e31a1c", "outline_width": "0.6",
}))
project.addMapLayer(saved)
print(f"added to the project: check_sample, {saved.featureCount()} buildings")
if project.mapLayersByName("pnoa"):
    print("the layer pnoa is already in the project")
else:
    ortho = QgsRasterLayer(ortho_uri, "pnoa", "wms")
    if not ortho.isValid():
        raise ValueError("the PNOA orthophoto did not open: check the internet connection")
    project.addMapLayer(ortho)
    print("added to the project: pnoa")
