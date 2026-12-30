# Travel time of a fire engine by distance band, for the run of one municipality (exploratory in the LineReach study).
# For each distance band: residential buildings, dwellings, and the median and the longest travel time, by day and by night.
# Only totals; a band with 1 to 4 buildings is not shown. Travel time is a lower bound: the road at the legal speed limit only.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

RUN_FOLDER = "lena_checks"               # the folder of the run inside output/
MIN_BUILDINGS = 5                        # a count below this is not shown

# Take the data
project_folder = Path(QgsProject.instance().homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
buildings = QgsVectorLayer(str(project_folder / "output" / RUN_FOLDER / "buildings.gpkg"), "run_buildings", "ogr")

# Check the input
if not buildings.isValid():
    raise ValueError(f"no buildings.gpkg in output/{RUN_FOLDER}: run the plugin first, or correct RUN_FOLDER")

# Calculate
rows = {band.band: {"buildings": 0, "dwellings": 0, "day": [], "night": []} for band in bands}
no_time = 0
for building in buildings.getFeatures():
    row = rows[building["band"]]
    row["buildings"] += 1
    row["dwellings"] += building["numberOfDwellings"] or 0
    if building["minutes_day"] is None or building["minutes_night"] is None:
        no_time += 1
    else:
        row["day"].append(building["minutes_day"])
        row["night"].append(building["minutes_night"])

# Check the result
if sum(row["buildings"] for row in rows.values()) != buildings.featureCount():
    raise ValueError("the bands do not add up to the buildings of the run")
print(f"run {RUN_FOLDER}: {buildings.featureCount()} buildings, without a travel time {no_time}")
print(f"{'band':24} {'buildings':>9} {'dwellings':>9}   day: median, longest   night: median, longest (minutes)")
for band in bands:
    row = rows[band.band]
    label = f"{band.band}: {band.from_m:g}-{band.to_m:g} m" if band.to_m is not None else f"{band.band}: {band.from_m:g} m and more"
    if 0 < row["buildings"] < MIN_BUILDINGS or not row["day"]:
        print(f"{label:24} {'not shown':>9}")
    else:
        print(f"{label:24} {row['buildings']:9} {row['dwellings']:9}   {statistics.median(row['day']):11.1f} {max(row['day']):8.1f}   {statistics.median(row['night']):13.1f} {max(row['night']):8.1f}")
