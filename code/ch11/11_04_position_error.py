# How much does the number of dwellings near lines change when the lines are shifted within the accuracy
# of the map? (question RQ3 of the LineReach study)
# 1,000 times every line is moved as a whole by a random vector: normal on each axis, never longer than 5 m.
# Each time the dwellings in the residential buildings nearer than 25 m to the nearest moved line are counted.
# Two line inputs: BTN alone, and BTN and OpenStreetMap together (what the tool uses).
# Printed: the count with the lines as mapped, and the median, the 2.5th and 97.5th percentiles, the smallest
# and the largest of the 1,000 counts. The 1,000 counts are saved to output/position_error. Only totals of the municipality.
# The seed and this rule were fixed before the simulation. The same script runs in the project of any municipality.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open. About a minute.

import random
import statistics
from pathlib import Path

from qgis.core import QgsFeature, QgsGeometry, QgsProject, QgsSpatialIndex

from linereach import linereach_results        # the installed plugin: the same choice of overhead lines as the tool makes

SEED = 20261229
REALISATIONS = 1000
SIGMA_M = 2.12              # standard deviation on each axis: the RMSE of BTN, 3 m, divided by the square root of 2
MAX_SHIFT_M = 5.0           # the maximum error of BTN: a longer vector is drawn again
NEAR_M = 25.0               # the registered threshold
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"BTN": ["lines_btn"], "BTN+OSM": ["lines_btn", "lines_osm"]}


def shift_vector(generator: random.Random) -> tuple[float, float]:
    """One random shift of a line in metres: normal on each axis, drawn again while it is longer than the maximum."""
    while True:
        dx = generator.gauss(0, SIGMA_M)
        dy = generator.gauss(0, SIGMA_M)
        if (dx * dx + dy * dy) ** 0.5 <= MAX_SHIFT_M:
            return dx, dy


def buildings_in_reach(buildings, lines: list) -> list:
    """The buildings that a shift can bring nearer than NEAR_M to a line.

    For each of them: its dwellings, its geometry, and the pieces of the lines around it with the number of their line.
    A line farther than NEAR_M + MAX_SHIFT_M can never come nearer than NEAR_M, so it is left out.
    """
    reach = NEAR_M + MAX_SHIFT_M
    index = QgsSpatialIndex()
    for number, line in enumerate(lines):
        feature = QgsFeature()
        feature.setId(number)
        feature.setGeometry(line)
        index.addFeature(feature)
    found = []
    for building in buildings.getFeatures():
        geometry = building.geometry()
        around = geometry.buffer(reach + 1, 8)      # 1 m more: the buffer is drawn with straight pieces
        pieces = [(number, lines[number].intersection(around))
                  for number in index.intersects(around.boundingBox()) if lines[number].distance(geometry) < reach]
        if pieces:
            found.append((building[DWELLINGS_FIELD] or 0, geometry, pieces))
    return found


def dwellings_near(found: list, shifts: list) -> int:
    """Dwellings in the buildings nearer than NEAR_M to a line, when line number i is moved by shifts[i]."""
    dwellings = 0
    for building_dwellings, geometry, pieces in found:
        for number, piece in pieces:
            dx, dy = shifts[number]
            moved = QgsGeometry(geometry)
            moved.translate(-dx, -dy)                # moving the line by (dx, dy) is moving the building by (-dx, -dy)
            if moved.distance(piece) < NEAR_M:
                dwellings += building_dwellings
                break
    return dwellings


# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
result_folder = project_folder / "output" / "position_error"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found_layers = project.mapLayersByName(name)
    if not found_layers:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found_layers[0]
result_folder.mkdir(exist_ok=True)

# Calculate
print(f"seed {SEED}, {REALISATIONS} realisations, shift: normal, {SIGMA_M} m on each axis, at most {MAX_SHIFT_M:g} m")
print(f"{'lines':8} {'features':>8} {'in reach':>8} {'as mapped':>9} {'median':>7} {'2.5 %':>7} {'97.5 %':>7} {'smallest':>8} {'largest':>8}")
for label, line_names in RUNS.items():
    lines = []
    for name in line_names:
        kept, left_out = linereach_results.overhead_lines(layers[name])
        lines += [line.geometry() for line in kept.getFeatures()]
    found = buildings_in_reach(layers["residential_buildings"], lines)
    as_mapped = dwellings_near(found, [(0, 0)] * len(lines))
    generator = random.Random(SEED)
    counts = []
    for realisation in range(REALISATIONS):
        shifts = [shift_vector(generator) for line in lines]
        counts.append(dwellings_near(found, shifts))

    # Check the result
    if len(counts) != REALISATIONS:
        raise ValueError(f"{label}: {len(counts)} counts, expected {REALISATIONS}")
    cuts = statistics.quantiles(counts, n=40, method="inclusive")     # 39 cut points: the first is 2.5 %, the last 97.5 %
    print(f"{label:8} {len(lines):8} {len(found):8} {as_mapped:9} {statistics.median(counts):7g} {cuts[0]:7g} {cuts[-1]:7g} {min(counts):8} {max(counts):8}")

    # Save
    (result_folder / f"counts_{label.replace('+', '_')}.csv").write_text(
        "dwellings_nearer_than_25_m\n" + "\n".join(str(count) for count in counts) + "\n", encoding="utf-8")
print(f"saved: {len(RUNS)} files in output/position_error")
