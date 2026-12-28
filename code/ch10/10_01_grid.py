# Grid of zones with no individual buildings: output 4 of the tool.
# Every residential building is counted in the cell of the European 1 km grid (Grid_ETRS89-LAEA, EPSG:3035)
# that holds its point on surface. A cell gets its buildings, its dwellings and its most urgent class.
# A cell with fewer than 5 residential buildings carries no numbers.
# Saved to output/grid.gpkg (layer grid_1km) and to two rasters with one pixel for every cell:
# output/grid_urgency.tif and output/grid_dwellings.tif.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer buildings_urgency in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsGeometry,
                       QgsProject, QgsRasterLayer, QgsRectangle, QgsVectorLayer)

import linereach_core as core

# Take the data
cell_m = 1000                            # size of a grid cell, metres: the European 1 km grid
grid_crs = "EPSG:3035"                   # ETRS89-LAEA Europe, the CRS of the European grid
min_buildings = 5                        # fewer residential buildings than this: the cell carries no numbers
no_data = -1                             # value of a pixel with no number

project = QgsProject.instance()
home = Path(project.homePath())
grid_file = home / "output" / "grid.gpkg"

# Check the input
found = project.mapLayersByName("buildings_urgency")
if not found:
    raise ValueError("the project has no layer buildings_urgency: run the urgency script first")
buildings = found[0]
to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), project)

# Calculate: every building counted in its cell
cells = {}                               # lower-left corner of the cell -> [buildings, dwellings, most urgent class]
for building in buildings.getFeatures():
    point = building.geometry().pointOnSurface()
    point.transform(to_grid)
    cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)
    row = cells.setdefault(cell, [0, 0, 5])
    row[0] += 1
    row[1] += building["numberOfDwellings"]
    row[2] = min(row[2], building["urgency"])

# Calculate: the cells that carry no numbers
hidden = core.cells_to_hide({("all", cell): cells[cell][:2] for cell in cells}, ["all"], sorted(cells), min_buildings)

# Calculate: the grid layer, one square for every cell with buildings
grid = QgsVectorLayer(f"Polygon?crs={grid_crs}&field=cell:string(20)&field=buildings:integer"
                      "&field=dwellings:integer&field=urgency:integer", "grid_1km", "memory")
squares = []
for (x0, y0), row in sorted(cells.items()):
    square = QgsFeature(grid.fields())
    square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))
    if ("all", (x0, y0)) in hidden:
        square.setAttributes([core.cell_code(x0, y0), None, None, None])
    else:
        square.setAttributes([core.cell_code(x0, y0)] + row)
    squares.append(square)
grid.dataProvider().addFeatures(squares)
grid.updateExtents()

# Check the result
shown = [square for square in grid.getFeatures() if square["buildings"] is not None]
if sum(row[0] for row in cells.values()) != buildings.featureCount():
    raise ValueError("the buildings of the cells do not add up to the buildings of the layer")
if any(square["buildings"] < min_buildings for square in shown):
    raise ValueError(f"a shown cell has fewer than {min_buildings} buildings")
print(f"grid_1km: {grid.featureCount()} cells with residential buildings; shown: {len(shown)}, "
      f"with no numbers: {grid.featureCount() - len(shown)}")
print(f"  buildings in the shown cells: {sum(square['buildings'] for square in shown)} of {buildings.featureCount()}; "
      f"dwellings: {sum(square['dwellings'] for square in shown)} of {sum(row[1] for row in cells.values())}")
for urgency_class in sorted({square["urgency"] for square in shown}):
    print(f"  most urgent class {urgency_class}: {sum(1 for square in shown if square['urgency'] == urgency_class)} cells")

# Save
processing.run("native:package", {"LAYERS": [grid], "OUTPUT": str(grid_file), "OVERWRITE": False})
print(f"saved: {grid_file.name}, layer {grid.name()}")
extent = grid.extent()
frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_crs}]"
with_numbers = processing.run("native:extractbyexpression", {
    "INPUT": grid, "EXPRESSION": '"buildings" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
for field in ["urgency", "dwellings"]:
    raster_file = home / "output" / f"grid_{field}.tif"
    processing.run("gdal:rasterize", {
        "INPUT": with_numbers, "FIELD": field, "UNITS": 1, "WIDTH": cell_m, "HEIGHT": cell_m,   # 1: the size of a pixel in metres
        "EXTENT": frame, "NODATA": no_data, "INIT": no_data, "OUTPUT": str(raster_file)})
    raster = QgsRasterLayer(str(raster_file), f"grid_{field}")
    if not raster.isValid():
        raise ValueError(f"the raster did not open from {raster_file.name}")
    print(f"saved: {raster_file.name}, {raster.width()} x {raster.height()} pixels of {raster.rasterUnitsPerPixelX():.0f} m, {raster.crs().authid()}")
if project.mapLayersByName(grid.name()):
    print(f"the project already has the layer {grid.name()}: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{grid_file}|layername={grid.name()}", grid.name(), "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer {grid.name()} did not open from {grid_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: {grid.name()}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
