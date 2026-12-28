# Urgency class of every residential building, and the line sections with the buildings near them.
# The class comes from the urgency matrix of the tool: distance band x travel-time band (the night time,
# the longer of the two). The lines of BTN and OpenStreetMap are cut into sections; every building closer
# to a line than the last distance band is joined to its nearest section; every section gets its buildings,
# its dwellings, the longest travel time among them and the most urgent class.
# Saved to output/buildings.gpkg (layer buildings_urgency) and output/sections.gpkg (layer line_sections).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers buildings_time_20km, lines_btn and lines_osm in the project.
# Data: BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

import sys
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

# Take the data
section_m = 500                          # length of a line section, metres: our choice
min_buildings = 5                        # fewer residential buildings than this: the numbers are not printed
target_crs = "EPSG:25830"

project = QgsProject.instance()
home = Path(project.homePath())
tool_folder = home.parent / "linereach"
if str(tool_folder) not in sys.path:
    sys.path.append(str(tool_folder))
import linereach_qgis

bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
buildings_file = home / "output" / "buildings.gpkg"
sections_file = home / "output" / "sections.gpkg"

# Check the input
layers = {}
for name in ["buildings_time_20km", "lines_btn", "lines_osm"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["buildings_time_20km"]
if sorted(urgency) != [band.band for band in bands]:
    raise ValueError(f"the urgency matrix has the distance bands {sorted(urgency)}, the bands file {[band.band for band in bands]}")
last_band = bands[-1].band               # beyond its lower boundary a building is not near a line

# Calculate: the lines cut into sections
parts = []
for name, source in [("lines_btn", "BTN"), ("lines_osm", "OSM")]:
    pieces = processing.run("native:splitlinesbylength", {
        "INPUT": layers[name], "LENGTH": section_m, "OUTPUT": "memory:"})["OUTPUT"]
    pieces = processing.run("native:fieldcalculator", {
        "INPUT": pieces, "FIELD_NAME": "line_source", "FIELD_TYPE": 2,          # 2: text
        "FIELD_LENGTH": 3, "FIELD_PRECISION": 0, "FORMULA": f"'{source}'", "OUTPUT": "memory:"})["OUTPUT"]
    parts.append(pieces)
sections = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
sections = processing.run("native:retainfields", {"INPUT": sections, "FIELDS": ["line_source"], "OUTPUT": "memory:"})["OUTPUT"]
new_fields = [("section", 1, 6, 0, "$id"), ("length_m", 0, 8, 1, "length($geometry)"), ("buildings", 1, 6, 0, "0"),
              ("dwellings", 1, 6, 0, "0"), ("longest_min", 0, 8, 2, "NULL"), ("urgency", 1, 1, 0, "NULL")]
for name, field_type, length, precision, formula in new_fields:      # type 0: decimal number, 1: whole number
    sections = processing.run("native:fieldcalculator", {
        "INPUT": sections, "FIELD_NAME": name, "FIELD_TYPE": field_type, "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision, "FORMULA": formula, "OUTPUT": "memory:"})["OUTPUT"]
sections.setName("line_sections")

# Calculate: the class of every building, and its section if it is near a line
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index = QgsSpatialIndex(sections.getFeatures(), flags=flags)
section_of_id = {section.id(): section["section"] for section in sections.getFeatures()}
building_values = {}                     # localId -> (urgency class, section or None)
groups = {}                              # section -> [buildings, dwellings, longest minutes, most urgent class]
largest_difference = 0
for building in buildings.getFeatures():
    urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)
    section = None
    if building["band"] < last_band:
        distance, section_id = linereach_qgis.nearest_line(index, building.geometry())
        largest_difference = max(largest_difference, abs(distance - building["distance_m"]))
        section = section_of_id[section_id]
        group = groups.setdefault(section, [0, 0, None, 5])
        group[0] += 1
        group[1] += building["numberOfDwellings"]
        if building["minutes_night"] is not None and (group[2] is None or building["minutes_night"] > group[2]):
            group[2] = building["minutes_night"]
        group[3] = min(group[3], urgency_class)
    building_values[building["localId"]] = (urgency_class, section)

positions = [sections.fields().indexOf(name) for name in ["buildings", "dwellings", "longest_min", "urgency"]]
sections.dataProvider().changeAttributeValues(
    {section.id(): dict(zip(positions, groups[section["section"]])) for section in sections.getFeatures() if section["section"] in groups})

buildings_urgency = buildings
for name in ["urgency", "section"]:
    buildings_urgency = processing.run("native:fieldcalculator", {
        "INPUT": buildings_urgency, "FIELD_NAME": name, "FIELD_TYPE": 1, "FIELD_LENGTH": 6,   # 1: whole number
        "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
buildings_urgency.setName("buildings_urgency")
positions = [buildings_urgency.fields().indexOf(name) for name in ["urgency", "section"]]
buildings_urgency.dataProvider().changeAttributeValues(
    {feature.id(): dict(zip(positions, building_values[feature["localId"]])) for feature in buildings_urgency.getFeatures()})

# Check the result
if any(value[0] is None for value in building_values.values()):
    raise ValueError("a building has no urgency class: check its band and the urgency matrix")
if largest_difference > 0.006:           # distance_m is stored to the centimetre
    raise ValueError(f"the nearest section is {largest_difference:.3f} m off the stored distance to the nearest line")
near = [feature for feature in buildings_urgency.getFeatures() if feature["section"] is not None]
in_sections = sum(section["dwellings"] for section in sections.getFeatures())
if in_sections != sum(feature["numberOfDwellings"] for feature in near):
    raise ValueError("the dwellings of the sections do not add up to the dwellings of the buildings near a line")

by_class = {}                            # class -> [buildings, dwellings]
for feature in buildings_urgency.getFeatures():
    row = by_class.setdefault(feature["urgency"], [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]
classes = sorted(by_class)
hidden = core.cells_to_hide({("all", urgency_class): by_class[urgency_class] for urgency_class in classes}, ["all"], classes, min_buildings)
print(f"buildings_urgency: {buildings_urgency.featureCount()} buildings; near a line (band below {last_band}): {len(near)}")
for urgency_class in classes:
    if ("all", urgency_class) in hidden:
        print(f"  class {urgency_class}: not shown (fewer than {min_buildings} buildings, or found by subtraction)")
    else:
        print(f"  class {urgency_class}: {by_class[urgency_class][0]} buildings, {by_class[urgency_class][1]} dwellings")
with_buildings = [section for section in sections.getFeatures() if section["buildings"] > 0]
km = {source: sum(section["length_m"] for section in sections.getFeatures() if section["line_source"] == source) / 1000 for source in ["BTN", "OSM"]}
print(f"line_sections: {sections.featureCount()} sections of at most {section_m} m; BTN {km['BTN']:.1f} km, OSM {km['OSM']:.1f} km; "
      f"with buildings near them: {len(with_buildings)}")
for urgency_class in sorted({section["urgency"] for section in with_buildings}):
    if ("all", urgency_class) in hidden:
        print(f"  class {urgency_class}: not shown, as for the buildings")
        continue
    chosen = [section for section in with_buildings if section["urgency"] == urgency_class]
    print(f"  class {urgency_class}: {len(chosen)} sections, {sum(section['length_m'] for section in chosen) / 1000:.1f} km")
print(f"check: the nearest section is the nearest line for all {len(near)} buildings (largest difference {largest_difference:.3f} m); "
      f"dwellings in the sections: {in_sections}")

# Save
for layer, file in [(buildings_urgency, buildings_file), (sections, sections_file)]:
    processing.run("native:package", {"LAYERS": [layer], "OUTPUT": str(file), "OVERWRITE": False})
    print(f"saved: {file.name}, layer {layer.name()}")
    if project.mapLayersByName(layer.name()):
        print(f"the project already has the layer {layer.name()}: nothing to add")
    else:
        saved_layer = QgsVectorLayer(f"{file}|layername={layer.name()}", layer.name(), "ogr")
        if not saved_layer.isValid():
            raise ValueError(f"the layer {layer.name()} did not open from {file.name}")
        project.addMapLayer(saved_layer)
        print(f"added to the project: {layer.name()}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
