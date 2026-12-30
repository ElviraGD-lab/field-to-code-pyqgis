# How much does the number of dwellings near lines depend on the map of lines? (question RQ2 of the LineReach study)
# The algorithm "Distance to power lines" of the plugin runs four times on the same residential buildings:
# with OpenStreetMap alone, BTN alone, IDEAS alone, and BTN and OpenStreetMap together (what the tool uses).
# For each run: buildings and dwellings nearer than 25 m, dwellings by distance band, and the difference from
# the run with BTN and OpenStreetMap together. Only totals of the municipality; a count of 1 to 4 buildings is not shown.
# The same script runs in the project of any municipality that has the layers named in RUNS.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003);
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

from pathlib import Path

import processing
from qgis.core import QgsProject

import linereach_core as core

NEAR_M = 25                 # the registered threshold: dwellings nearer than 25 m to a mapped line
MIN_BUILDINGS = 5           # a count below this is not shown
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"OSM": ["lines_osm"], "BTN": ["lines_btn"], "IDEAS": ["lines_ideas"], "BTN+OSM": ["lines_btn", "lines_osm"]}
REFERENCE = "BTN+OSM"

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
near_bands = [band.band for band in bands if band.to_m is not None and band.to_m <= NEAR_M]
report_folder = project_folder / "output" / "dwellings_by_map"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found[0]
if not near_bands:
    raise ValueError(f"no distance band ends at or below {NEAR_M} m")
report_folder.mkdir(exist_ok=True)

# Calculate
table = {}                               # run -> band -> [buildings, dwellings]
for label, line_names in RUNS.items():
    result = processing.run("linereach:distances", {
        "BUILDINGS": layers["residential_buildings"], "LINES": [layers[name] for name in line_names],
        "CRS": "EPSG:25830", "NOTE": f"dwellings by map of lines: {label}",
        "OUTPUT": "memory:", "REPORT": str(report_folder / f"report_{label.replace('+', '_')}.txt")})
    by_band = {band.band: [0, 0] for band in bands}
    for building in result["OUTPUT"].getFeatures():
        by_band[building["band"]][0] += 1
        by_band[building["band"]][1] += building[DWELLINGS_FIELD] or 0
    table[label] = by_band

# Check the result
totals = {label: (sum(row[0] for row in table[label].values()), sum(row[1] for row in table[label].values())) for label in RUNS}
if len(set(totals.values())) != 1:
    raise ValueError(f"the four runs do not hold the same buildings and dwellings: {totals}")
buildings_total, dwellings_total = totals[REFERENCE]
print(f"residential buildings {buildings_total}, dwellings {dwellings_total}; nearer than {NEAR_M} m: bands {near_bands}")
print(f"{'lines':8} {'buildings':>9} {'dwellings':>9} {'share':>6} {'difference':>10}   dwellings by band")
near_reference = sum(table[REFERENCE][band][1] for band in near_bands)
for label in RUNS:
    near_buildings = sum(table[label][band][0] for band in near_bands)
    near_dwellings = sum(table[label][band][1] for band in near_bands)
    by_band = [str(row[1]) if row[0] == 0 or row[0] >= MIN_BUILDINGS else "not shown" for row in table[label].values()]
    if 0 < near_buildings < MIN_BUILDINGS:
        print(f"{label:8} {'not shown':>9}")
    else:
        print(f"{label:8} {near_buildings:9} {near_dwellings:9} {near_dwellings / dwellings_total:6.1%} {near_dwellings - near_reference:+10}   {', '.join(by_band)}")
