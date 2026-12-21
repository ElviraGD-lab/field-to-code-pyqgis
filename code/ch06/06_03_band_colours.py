# One point on every residential building, coloured by its distance band, saved to
# output/buildings.gpkg as the layer buildings_points and added to the project.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer buildings_bands in the project.
# Colours: ColorBrewer, scheme YlOrRd (bands 1-4), grey for band 5 (colorbrewer2.org).
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import (QgsCategorizedSymbolRenderer, QgsMarkerSymbol, QgsProject,
                       QgsRendererCategory, QgsVectorLayer)

import linereach_core as core

# Take the data
band_colours = {1: "#bd0026", 2: "#f03b20", 3: "#fd8d3c", 4: "#fecc5c", 5: "#bdbdbd"}
point_size_mm = 1.2
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
project_folder = Path(project.homePath())
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
buildings_file = project_folder / "output" / "buildings.gpkg"

# Check the input
found = project.mapLayersByName("buildings_bands")
if not found:
    raise ValueError("the project has no layer buildings_bands: run the table script first")
buildings = found[0]
if buildings.crs().authid() != target_crs:
    raise ValueError(f"buildings_bands is in {buildings.crs().authid()}, expected {target_crs}")
bands = core.read_bands(bands_file)
if sorted(band_colours) != [band.band for band in bands]:
    raise ValueError(f"colours for bands {sorted(band_colours)}, but the bands file has {[band.band for band in bands]}")
print(f"buildings: {buildings.featureCount()}, bands: {len(bands)}")

# Calculate
points = processing.run("native:pointonsurface", {
    "INPUT": buildings,
    "ALL_PARTS": False,                  # one point per building, even if the outline has several parts
    "OUTPUT": "memory:",
})["OUTPUT"]
points.setName("buildings_points")

categories = []
for band in bands:
    symbol = QgsMarkerSymbol.createSimple({
        "name": "circle",
        "color": band_colours[band.band],
        "size": str(point_size_mm),      # millimetres on the map
        "outline_style": "no",
    })
    if band.to_m is None:
        label = f"{band.band}: {band.from_m:g} m and more, {band.label}"
    else:
        label = f"{band.band}: {band.from_m:g}-{band.to_m:g} m, {band.label}"
    categories.append(QgsRendererCategory(band.band, symbol, label))
renderer = QgsCategorizedSymbolRenderer("band", categories)

# Check the result
if points.featureCount() != buildings.featureCount():
    raise ValueError(f"{points.featureCount()} points for {buildings.featureCount()} buildings")
outlines = {b["localId"]: b.geometry() for b in buildings.getFeatures()}
outside = [p for p in points.getFeatures() if not p.geometry().intersects(outlines[p["localId"]])]
if outside:
    raise ValueError(f"{len(outside)} points are not on their building")
counts = core.count_by_band([f["band"] for f in points.getFeatures()])
for band in bands:
    print(f"  {renderer.categories()[renderer.categoryIndexForValue(band.band)].label():50} {counts.get(band.band, 0):5} points")
print(f"buildings_points: {points.featureCount()} points, {points.crs().authid()}, {len(renderer.categories())} colours")

# Save
processing.run("native:package", {
    "LAYERS": [points],
    "OUTPUT": str(buildings_file),
    "OVERWRITE": False,
})
print(f"saved: {buildings_file.name}, layer {points.name()}")

found = project.mapLayersByName("buildings_points")
if found:
    saved_layer = found[0]
    print("the project already has the layer buildings_points: colours set again")
else:
    saved_layer = QgsVectorLayer(f"{buildings_file}|layername=buildings_points", "buildings_points", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_points did not open from {buildings_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_points, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
saved_layer.setRenderer(renderer.clone())
saved_layer.triggerRepaint()
