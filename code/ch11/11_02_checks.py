# Three checks of CHECKS.md on the run of the version we are about to freeze (folder output/lena_checks):
# dwellings against the census of INE, travel time on the 30 pairs of the travel-time check,
# and the distance check by the voltage class of the nearest BTN line.
# Only totals are printed; nothing about single buildings.
# Data: INE, Censos de Población y Viviendas 2021 (Elaboración propia con datos extraídos del sitio web del INE: www.ine.es);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

INE_CODE = "33033"                               # Lena

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
run_folder = project_folder / "output" / "lena_checks"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {(row["check"], row["parameter"]): float(row["value"]) for row in csv.DictReader(f)}

# Check the input
layers = {}
for name in ["residential_buildings", "check_sample", "buildings_bands", "lines_btn"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
run_buildings = QgsVectorLayer(str(run_folder / "buildings.gpkg"), "run_buildings", "ogr")
if not run_buildings.isValid():
    raise ValueError(f"no buildings.gpkg in {run_folder}: run the plugin first")

# --- Dwellings: the cadastre against the census
ine_dwellings = None
with open(project_folder / "data" / "59525.csv", newline="", encoding="utf-8-sig") as f:
    for row in csv.reader(f, delimiter=";"):
        if row[1].startswith(INE_CODE + " ") and row[2] == "Total":
            ine_dwellings = int(row[3].replace(".", ""))
if ine_dwellings is None:
    raise ValueError(f"the table of INE has no row for {INE_CODE}")
cadastre_dwellings = sum(b["numberOfDwellings"] or 0 for b in layers["residential_buildings"].getFeatures())
difference = 100 * (cadastre_dwellings - ine_dwellings) / ine_dwellings
limit = settings[("dwellings", "max_difference")]
print(f"dwellings: cadastre {cadastre_dwellings}, INE 2021 {ine_dwellings}, difference {difference:+.1f} %")
print(f"threshold: {limit:.0f} %; the check {'passed' if abs(difference) <= limit else 'failed unless the difference is explained'}")

# --- Travel time: the 30 pairs of the check, with the times of this run
minutes_of = {b["localId"]: (b["minutes_day"], b["station_day"]) for b in run_buildings.getFeatures()}
ratios = []
no_route = other_station = changed = 0
with open(project_folder / "output" / "travel_time_check.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        minutes, station = minutes_of[row["localId"]]
        if station != row["station"]:
            other_station += 1
        if abs(minutes - float(row["tool_min"])) > 0.005:
            changed += 1
        if row["ors_min"] == "":
            no_route += 1
        else:
            ratios.append(minutes / float(row["ors_min"]))
max_ratio = settings[("travel_time", "max_ratio")]
outside = sum(1 for ratio in ratios if ratio > max_ratio or ratio < 1 / max_ratio)
print(f"travel time: {len(ratios)} pairs with a route, {no_route} without; another station: {other_station}; time changed: {changed}")
print(f"ratio tool / openrouteservice: minimum {min(ratios):.3f}, median {statistics.median(ratios):.3f}, maximum {max(ratios):.3f}")
print(f"outside 1/{max_ratio:.0f} to {max_ratio:.0f}: {outside}; the check {'not failed' if outside == 0 else 'failed'}")

# --- Distances: both comparisons by the voltage class of the nearest BTN line
index = QgsSpatialIndex(layers["lines_btn"].getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
class_of_line = {line.id(): line["tensi_0710"] for line in layers["lines_btn"].getFeatures()}
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures()}
table = {}                                       # voltage class -> [buildings, confirmed against BTN, confirmed against the tool]
for building in layers["check_sample"].getFeatures():
    geometry = building.geometry()
    nearest = min(index.nearestNeighbor(geometry, 5), key=lambda line_id: index.geometry(line_id).distance(geometry))
    btn_band = core.band_for_distance(index.geometry(nearest).distance(geometry), bands)
    seen = building["seen_distance_m"]
    seen_band = None if seen is None else core.band_for_distance(seen, bands)
    row = table.setdefault(class_of_line[nearest], [0, 0, 0])
    row[0] += 1
    row[1] += int(seen_band is not None and seen_band == btn_band)
    row[2] += int(seen_band is not None and seen_band == tool_band[building["localId"]])

# Check the result
if sum(row[0] for row in table.values()) != 100:
    raise ValueError("the classes do not add up to the 100 buildings of the sample")
print("distances by BTN voltage class: class, buildings, confirmed against BTN, confirmed against the tool")
for voltage_class in sorted(table):
    print(f"  {voltage_class}  {table[voltage_class][0]:3}  {table[voltage_class][1]:3}  {table[voltage_class][2]:3}")
print(f"  all {sum(row[0] for row in table.values()):3}  {sum(row[1] for row in table.values()):3}  {sum(row[2] for row in table.values()):3}")
