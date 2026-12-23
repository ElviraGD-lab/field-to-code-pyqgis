# The result of the distance check: the distances measured on the PNOA orthophoto (layer check_sample)
# against the computed ones, by the comparisons fixed in CHECKS.md before the join.
# First, the calculation itself: the distance to BTN computed here must equal the distance the tool
# recorded. Main comparison: the band of the measured distance against the band of the distance to the
# nearest BTN line. Second: against the band the tool computed (BTN and OpenStreetMap). Also: each line
# map on its own, the result by sampled band, and how complete the maps are: for how many buildings the
# line seen on the orthophoto is missing from one, two or all three maps.
# Only totals are saved, to output/check_distances.csv; nothing about single buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import math
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex

import linereach_core as core


def wilson(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a share, 95 % by default (Wilson 1927)."""
    share = successes / n
    centre = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    return round(centre - half, 3), round(centre + half, 3)


def nearest_distance(index: QgsSpatialIndex, geometry) -> float:
    """Distance in metres from geometry to the nearest line of the index, as the tool measures it."""
    ids = index.nearestNeighbor(geometry, 1)
    return min(index.geometry(line_id).distance(geometry) for line_id in ids)


# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: int(row["value"]) for row in csv.DictReader(f) if row["check"] == "distances"}
min_correct = settings["min_correct"]
result_file = project_folder / "output" / "check_distances.csv"

# Check the input
names = ["check_sample", "buildings_bands", "lines_btn", "lines_osm", "lines_ideas"]
layers = {}
for name in names:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
sample = layers["check_sample"]
outcomes = {"measured", "no_line_100m", "hidden_trees", "image_quality", "no_building"}
measured = {}
for building in sample.getFeatures():
    if building["seen_note"] not in outcomes:
        raise ValueError(f"an outcome outside the list: {building['seen_note']}")
    measured[building["localId"]] = building["seen_distance_m"]   # None: no measurement
if len(measured) != 100:
    raise ValueError(f"{len(measured)} buildings in check_sample, expected 100")
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
tool_record = {b["localId"]: (b["distance_m"], b["line_source"]) for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
if len(tool_band) != len(measured):
    raise ValueError("some sampled buildings are not in buildings_bands")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
map_band = {}
map_distance = {}
nearest_of_three = {}
for name in ["lines_btn", "lines_osm", "lines_ideas"]:
    index = QgsSpatialIndex(layers[name].getFeatures(), flags=flags)
    distances = {b["localId"]: nearest_distance(index, b.geometry()) for b in sample.getFeatures()}
    map_distance[name] = distances
    map_band[name] = {local_id: core.band_for_distance(d, bands) for local_id, d in distances.items()}
    for local_id, d in distances.items():
        nearest_of_three[local_id] = min(d, nearest_of_three.get(local_id, d))
seen_band = {local_id: None if d is None else core.band_for_distance(d, bands) for local_id, d in measured.items()}


def confirmed(reference: dict) -> int:
    """Buildings whose measured band equals the reference band; no measurement is not confirmed."""
    return sum(1 for local_id in measured if seen_band[local_id] is not None and seen_band[local_id] == reference[local_id])


rows = [("main: BTN", confirmed(map_band["lines_btn"]), len(measured)),
        ("second: tool (BTN and OpenStreetMap)", confirmed(tool_band), len(measured))]
for name, label in [("lines_btn", "BTN"), ("lines_osm", "OpenStreetMap"), ("lines_ideas", "IDEAS")]:
    rows.append((f"each map: {label}", confirmed(map_band[name]), len(measured)))
for band in range(1, len(bands) + 1):
    in_band = {local_id: b for local_id, b in tool_band.items() if b == band}
    ok = sum(1 for local_id in in_band if seen_band[local_id] == band)
    rows.append((f"sampled band {band}: tool", ok, len(in_band)))
# the calculation: the tool stores distances to the centimetre, so equal means within 0.01 m
largest_difference = max(abs(d - map_distance["lines_btn"][local_id])
                         for local_id, (d, source) in tool_record.items() if source == "BTN")
# completeness: how many maps hold no line as near as the line seen on the orthophoto
missing = {count: 0 for count in range(4)}
for local_id in measured:
    if seen_band[local_id] is not None:
        count = sum(1 for name in map_band if map_band[name][local_id] > seen_band[local_id])
        missing[count] += 1
gaps = sum(1 for local_id in measured if seen_band[local_id] is not None
           and seen_band[local_id] < core.band_for_distance(nearest_of_three[local_id], bands))
no_measurement = sum(1 for d in measured.values() if d is None)

# Check the result
if sum(n for label, ok, n in rows if label.startswith("sampled band")) != len(measured):
    raise ValueError("the sampled bands do not add up to the sample")
if largest_difference >= 0.01:
    raise ValueError(f"the distance to BTN differs from the tool's by {largest_difference:.3f} m")
print(f"the tool's calculation reproduced: largest difference {largest_difference:.3f} m")
main_ok = rows[0][1]
verdict = "passed" if main_ok >= min_correct else "failed"
print(f"no measurement: {no_measurement}; possible gaps in the maps: {gaps}")
print("line seen on the orthophoto missing from 0, 1, 2, 3 maps:", [missing[count] for count in range(4)])
for label, ok, n in rows:
    low, high = wilson(ok, n)
    print(f"{label:40} {ok:3} of {n:3}  95 % interval {low:.3f}-{high:.3f}")
print(f"threshold: at least {min_correct} of 100 confirmed in the main comparison; the check {verdict}")

# Save: totals only
with open(result_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["comparison", "confirmed", "buildings", "wilson_low", "wilson_high"])
    for label, ok, n in rows:
        writer.writerow([label, ok, n, *wilson(ok, n)])
    writer.writerow(["possible gaps in the maps", gaps, len(measured), "", ""])
    for count in range(4):
        writer.writerow([f"line seen missing from {count} of 3 maps", missing[count], len(measured), "", ""])
print(f"saved: {result_file.name}, {len(rows) + 5} rows")
