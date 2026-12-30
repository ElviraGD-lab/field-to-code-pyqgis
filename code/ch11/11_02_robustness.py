# The check "Robustness" of CHECKS.md: the run on the municipality with one settings file changed at a time.
# For each of the four runs: how many of the 20 top-priority line sections of the unchanged run (output/lena_checks)
# are again among the first 20. Only the four counts are printed; the list of sections is not shown.
# The settings are changed in the folder of the installed plugin and put back at the end, whatever happens.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Dirección General del Catastro, INSPIRE Buildings; fire stations: our table (data/fire_stations.csv).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open. Four runs: several minutes.

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach                                 # the installed plugin: we need the folder it was installed to

SETTINGS = ["distance_bands.csv", "road_speeds.csv", "urgency_matrix.csv"]

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
plugin_config = Path(linereach.__file__).parent / "config"
base_folder = project_folder / "output" / "lena_checks"
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: float(row["value"]) for row in csv.DictReader(f) if row["check"] == "robustness"}
top_sections = int(settings["top_sections"])
min_kept = int(settings["min_kept"])
layer_of = {name: project.mapLayersByName(name)[0]
            for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
roads = QgsVectorLayer(f"{project_folder / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
stations = QgsVectorLayer(f"{(project_folder / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326",
                          "fire_stations", "delimitedtext")
runs = [("bands_low", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_low"]),
        ("bands_high", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_high"]),
        ("speeds_low", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_low"]),
        ("speeds_high", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_high"])]

# Check the input
for name in SETTINGS:
    if (plugin_config / name).read_text(encoding="utf-8") != (tool_folder / "config" / name).read_text(encoding="utf-8"):
        raise ValueError(f"{name} of the installed plugin differs from the one in the tool folder")
if not (base_folder / "sections.gpkg").exists():
    raise ValueError(f"no sections.gpkg in {base_folder}: run the plugin first")
for label, name, columns, factor in runs:
    if (project_folder / "output" / "robustness" / label).exists():
        raise ValueError(f"output/robustness/{label} already exists: move it away first")


def first_sections(folder: Path) -> list:
    """The top-priority sections of a run, in the order of CHECKS.md: class, then dwellings, then travel time."""
    layer = QgsVectorLayer(str(folder / "sections.gpkg"), "sections", "ogr")
    rows = [(s["urgency"], -s["dwellings"], -(s["longest_min"] or 0), s["line_source"], s["section"])
            for s in layer.getFeatures() if s["buildings"] > 0]
    rows.sort()
    return [(row[3], row[4]) for row in rows[:top_sections]]


def write_scaled(name: str, columns: list, factor: float) -> None:
    """Writes to the plugin folder the settings file with the given columns multiplied by factor."""
    with open(tool_folder / "config" / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for column in columns:
            if row[column] != "":
                row[column] = f"{float(row[column]) * factor:g}"
    with open(plugin_config / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# Calculate
base = first_sections(base_folder)
kept = {}
try:
    for label, name, columns, factor in runs:
        write_scaled(name, columns, factor)
        folder = project_folder / "output" / "robustness" / label
        processing.run("linereach:municipality", {
            "BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"],
            "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]],
            "ROADS": roads, "STATIONS": stations, "SERVICE": "SEPA",
            "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830",
            "MARGIN": 20000, "SECTION": 500, "NOTE": f"Lena (INE 33033); robustness, {label}: {name} times {factor:g}",
            "FOLDER": str(folder)})
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
        changed = first_sections(folder)
        kept[label] = sum(1 for section in base if section in changed)
finally:
    for name in SETTINGS:
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")

# Check the result
if len(base) != top_sections:
    raise ValueError(f"the unchanged run has only {len(base)} sections with buildings")
for label, name, columns, factor in runs:
    print(f"{label:12} {name:20} times {factor:g}: {kept[label]:2} of {top_sections} stay among the first {top_sections}")
worst = min(kept.values())
print(f"smallest count: {worst}; threshold: at least {min_kept}; the check {'passed' if worst >= min_kept else 'failed'}")
