---
title: "A grid of zones: not one individual house"
---

## Where we left off

Every residential building of Lena has its distance to the nearest line, its distance band, its number of dwellings, its travel time and an urgency class from 1 to 5. All of this is in the building urgency layer `buildings_urgency` in the file `output/buildings.gpkg`: 4183 buildings. The lines are cut into sections, and every section has the houses near it recorded.

Both results are for the people who act: the buildings are needed by the fire service, the sections by the network company. Both stay with whoever runs the tool, because behind a row of the layer stands a particular house. The municipality and its residents need a third view of the same answer: where in the territory houses stand near the lines and far from help, but in such a way that not one individual house can be seen in it.

Files of the lesson. There are five new names:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena/scripts/10_01_grid.py` | **grid script** | new script: the buildings are counted by the cells of a grid |
| `output/grid.gpkg` | **grid file** | new output file |
| layer `grid_1km` in the grid file | **grid layer** | squares of 1 × 1 km, each with its number of buildings, its number of dwellings and its most urgent class |
| `output/grid_urgency.tif` | **urgency raster** | the same result as a picture made of pixels: one pixel is one cell, and its value is the class |
| `output/grid_dwellings.tif` | **dwellings raster** | the same, with the number of dwellings as the value |

Today we edit four files:

| File | What changes in it | Where in the lesson |
|---|---|---|
| the core `linereach/linereach_core.py` | two new comment lines and two new functions | building block 2 |
| the tests `linereach/tests/test_core.py` | a new test class | building block 2 |
| the specification `linereach/docs/SPEC.md` | a new calculation step and the version line | the section "Recording it" |
| the assumptions `linereach/docs/ASSUMPTIONS.md` | a new assumption A9 and the version line | the section "Recording it" |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The tool's specification has six outputs [1]. Four are ready: the buildings with distance, time and class; the line sections; the table by parts of the municipality; the map of the completeness of the line data. There is also the sixth, the run report, but for now only the distance algorithm has one. Today we make the fourth by number: the grid of urgency zones with no individual buildings. In the version plan this is the content of version 0.4 [1].

Of the outputs about buildings, this is the only one meant to be published in full; the completeness map is open to everyone too, but it holds only lines. We have already printed the table by parish, but every municipality has its own parishes, and two municipalities cannot be compared by them. The grid is the same everywhere.

For the LineReach study the grid is an exploratory result: the registered plan names, among the exploratory analyses, the dwellings by parish and on a 1 km grid, with the cells that hold fewer than five buildings hidden [2]. The same plan records the publication rule: what goes out are totals for the territory, and no value is shown for a cell that stands for fewer than five buildings [2].

## What we want to know

How many residential buildings and dwellings of Lena fall in each square kilometre, what the most urgent class of that square is, and which squares must not be shown.

The picture of the lesson:

```
buildings_urgency (EPSG:25830)                European 1 km grid (EPSG:3035)
4183 buildings: dwellings, urgency            cells counted from the origin of the CRS
        |                                              |
        |  a point on every building,                  |  core: grid_cell(x, y) -> the corner of the cell
        |  transformed to EPSG:3035                    |        cell_code(x0, y0) -> its name
        +----------------------+-----------------------+
                               v
        cells: corner -> [buildings, dwellings, most urgent class]
                               |
                               |  core: cells_to_hide -> cells with fewer than 5 buildings
                               v
        grid_1km: one square for every cell; a hidden cell has no numbers
                               |
                               |  gdal:rasterize, one pixel = one cell
                               v
        grid_urgency.tif, grid_dwellings.tif
```

The diagram reads from top to bottom. At the top left is what we have: the buildings with their dwellings and class, in the coordinate system EPSG:25830. At the top right is what we do not have yet: the grid. It is defined not by a file but by a rule, and that rule is two small functions of the core. In the middle the two meet: from each building we take one point, transform it into the coordinate system of the grid, and ask the core which cell it is in. The result is a dictionary: a cell and its three numbers. Then the small-numbers rule removes the numbers of the cells that have fewer than five buildings. From what remains we build a layer of squares, and from that layer two rasters.

Step by step:

1. **Which grid.** The European grid, 1 km, and why exactly this one.
2. **The cell of a point.** Arithmetic, two functions of the core and two tests.
3. **A building in its cell.** A point on the building, transforming the coordinates, the cell code.
4. **The square and the raster.** The geometry of a cell, and a trial raster made from two squares.
5. **The grid script.** Everything together, in six parts.

## Data for this lesson

There are no new data: we work with what has already been calculated.

| Layer or file | Where | What it holds |
|---|---|---|
| `buildings_urgency` | `output/buildings.gpkg` | 4183 residential buildings: `numberOfDwellings`, `urgency` and other fields; EPSG:25830; from the cadastre [5], with the classes calculated from the BTN and OpenStreetMap lines [6, 7] |
| `boundary` | `output/boundary.gpkg` | the boundary of Lena, EPSG:25830 |

## Building block 1. Which grid

**Why a grid.** A point on a map is a house. A thousand points are houses too, and each one can be found. To show where there are many houses near the lines, and at the same time show none of them, the houses have to be added up into larger units. Parishes do not suit this well: one parish of Lena takes up a valley with a town, another a hillside with three villages, and their numbers are hard to compare. Squares of one size can be compared fairly: each holds exactly one square kilometre.

**Which grid to take.** Drawing a grid of our own is easy: start from a corner of the municipality and step a kilometre at a time. But then the neighbouring municipality will have a different grid, and at the boundary the squares will not meet. So in Europe there is an agreement on one grid for everyone. It is described in the INSPIRE specification and is called `Grid_ETRS89-LAEA` [3]. It has three rules.

The first is the coordinate system: ETRS89-LAEA, EPSG:3035. This is an equal-area projection for the whole of Europe: a square with a side of 1000 m covers one square kilometre in it both in Asturias and in Finland. Our working system, EPSG:25830, is defined for one zone, not for the continent.

The second is the origin: the cells are counted from the origin of the coordinates of this system, from the point x = 0, y = 0. The edges of the cells of the kilometre grid run along coordinates that are multiples of 1000 m. There is nothing to choose: the grid already lies on the ground, one for everyone.

The third is the cell code. A cell is named after its lower-left corner: first the size, then the y coordinate of the corner (the northing), then the x coordinate (the easting), both in kilometres. The specification gives an example: `1kmN2599E4695` is a 1 km cell whose lower-left corner is at the point y = 2,599,000 m, x = 4,695,000 m [3].

**What a cell gets.** Three numbers: how many residential buildings it holds, how many dwellings there are in them, and what the most urgent class among these buildings is. The most urgent means the smallest number.

**What a cell does not get.** If a cell holds fewer than five residential buildings, it gets no numbers at all. This is the same small-numbers rule as in the table by parish: a number that stands for fewer than five buildings is too close to an individual house.

**In short:** we take the European 1 km grid in EPSG:3035; a cell is named after its lower-left corner; a cell has three numbers, and none if it has fewer than five buildings.

## Building block 2. The cell of a point

**Arithmetic.** Suppose a point in EPSG:3035 has the coordinates x = 3,041,276.4 m and y = 2,356,918.7 m. It is an invented point, not a house. Which cell is it in? The left edge of the cell is the nearest coordinate to the left that is a multiple of 1000. It is given by floor division, which in Python is written with two slashes. We open QGIS, the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**).

```python
3041276.4 // 1000
```

```
3041.0
```

`//` divides and throws away the fractional part: 3041 whole thousands fit into 3,041,276.4 metres. We multiply back by 1000 and remove the `.0` with the function `int`:

```python
int(3041276.4 // 1000) * 1000
```

```
3041000
```

The left edge of the cell is x = 3,041,000 m. In the same way for y: 2,356,000 m. The lower-left corner of the cell is the point (3041000, 2356000).

This rule needs no map: two numbers go in, two numbers come out. So its place is the core, plain Python with tests. We need two functions: one gives, from the coordinates of a point, the corner of its cell; the other writes the cell code from the corner.

**Edits: the core.** We open `linereach/linereach_core.py` in VS Code. There are two edits.

**The first: the comment above the code.**

*Why.* At the top of the core it is recorded where every rule comes from. The source for the grid is the INSPIRE specification.

*Where.* The comment is the lines starting with a hash `#` at the beginning of the file, under the `import` lines. It ends with two lines about urgency. We put the cursor at the end of the last of them, press **Enter** and write two new lines.

Before, the end of the comment:

```python
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
```

After:

```python
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
# Grid: the European 1 km grid, Grid_ETRS89-LAEA (INSPIRE D2.8.I.2, section 5.2.1): its cells are counted
# from the origin of EPSG:3035, and a cell is named by its lower-left corner, northing first.
```

Under the comment, as before, there are two empty lines and the line `@dataclass`.

**The second: two new functions.**

*Where.* Between the functions `urgency_class` and `band_for_distance`. We find the line that starts with `def band_for_distance` (search: **Cmd+F** on macOS, **Ctrl+F** on Windows and Linux). We put the cursor at its beginning and insert the block below in front of it. We change none of the old lines.

```python
def grid_cell(x: float, y: float, cell_m: int = 1000) -> tuple[int, int]:
    """Lower-left corner, in metres, of the grid cell that holds the point (x, y).

    The cells are counted from the origin of the CRS of the grid.
    A cell includes its left and lower edges and excludes its right and upper ones.
    """
    return (int(x // cell_m) * cell_m, int(y // cell_m) * cell_m)


def cell_code(x0: int, y0: int) -> str:
    """Code of a 1 km cell of the European grid from its lower-left corner in EPSG:3035.

    Written as INSPIRE writes it: the size, then the northing and the easting in kilometres.
    """
    return f"1kmN{y0 // 1000}E{x0 // 1000}"
```

After the inserted block there are two empty lines before the line `def band_for_distance`. The order of the functions in this place of the file is now: `urgency_class`, `grid_cell`, `cell_code`, `band_for_distance`. Between neighbouring functions there are exactly two empty lines. We save (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux).

| Line | What it does |
|---|---|
| `def grid_cell(x: float, y: float, cell_m: int = 1000) -> tuple[int, int]:` | the coordinates of a point and the size of the cell in metres go in; if the size is not given, it is 1000; a pair of whole numbers comes out |
| `int(x // cell_m) * cell_m` | what we have just done in the console: how many whole cells fit before the point, multiplied by the size of the cell |
| `def cell_code(x0: int, y0: int) -> str:` | the corner of the cell goes in, text comes out |
| `f"1kmN{y0 // 1000}E{x0 // 1000}"` | the code by the INSPIRE rule: `1km`, the letter `N` and the kilometres in y, the letter `E` and the kilometres in x |

The description of `grid_cell` says which edges belong to the cell: the left and lower ones do, the right and upper ones do not. This is the same rule as for the distance bands: a point exactly on an edge falls into one cell, not into two and not into none. The function `cell_code` is written only for the kilometre grid, and the code it writes starts with `1km`; for cells of another size the code is written differently, and we do not need it.

**Edit: the tests.** We open `linereach/tests/test_core.py`.

*Why.* Every rule of the core has a test: a case worked out by hand, and the answer of the function.

*Where.* At the end of the file, before the line `if __name__ == "__main__":`. We put the cursor at the beginning of that line and insert the block below in front of it. After the block there are two empty lines before the line `if __name__`. We leave the rest of the file alone.

```python
class TestGrid(unittest.TestCase):

    def test_grid_cell(self):
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9), (2913000, 2385000))
        self.assertEqual(core.grid_cell(2913000.0, 2386000.0), (2913000, 2386000))   # on the corner: this cell, not the one before
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9, 100), (2913200, 2385900))

    def test_cell_code(self):
        self.assertEqual(core.cell_code(4695000, 2599000), "1kmN2599E4695")           # the example of the INSPIRE specification
```

The expected answers were worked out by hand. The point with x = 2,913,250.0 and y = 2,385,999.9 lies in the cell with the corner (2913000, 2385000): in y it was ten centimetres short of the next one. The point exactly at the corner (2913000, 2386000) belongs to the cell that starts at that corner. The same first point on a 100 m grid is in the cell (2913200, 2385900). And the code of the cell with the corner x = 4,695,000, y = 2,599,000 is the example from the INSPIRE specification, `1kmN2599E4695` [3]: the test checks our function against the document.

We save and run the tests in the VS Code terminal, from the folder `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_cell_code (test_core.TestGrid.test_cell_code) ... ok
test_grid_cell (test_core.TestGrid.test_grid_cell) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_road_speed (test_core.TestTableAndTime.test_road_speed) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_speeds_file (test_core.TestTableAndTime.test_speeds_file) ... ok
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

Sixteen tests, all passed. The path in the command is to the Python of QGIS on macOS. On Windows and Linux the tests are run with the Python that QGIS is installed with; we have not checked this on our computer.

The core has changed, and we have already opened QGIS and calculated in its console. The core has not been loaded yet in this QGIS session, so no restart is needed: the first `import` line will read the new file. If the core has already been loaded in this session, QGIS has to be closed and opened again.

**In short:** `grid_cell` gives, from the coordinates of a point, the lower-left corner of its cell, and `cell_code` writes the cell code from the corner; two new tests, 16 in all.

## Building block 3. A building in its cell

We go back to the QGIS console. We check that the layers we need are in the project:

```python
project = QgsProject.instance()
```

```python
[name for name in ["buildings_urgency", "boundary"] if not project.mapLayersByName(name)]
```

```
[]
```

An empty list: both layers are in place. If the list contains a name, that layer is not in the project: the building urgency layer is added by the urgency script, the boundary by the zones script.

We connect the core. We add the tool folder to the list where Python looks for modules:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
core.grid_cell(3041276.4, 2356918.7)
```

```
(3041000, 2356000)
```

```python
core.cell_code(3041000, 2356000)
```

```
'1kmN2356E3041'
```

The invented point lies in the cell `1kmN2356E3041`: the same numbers we got by dividing.

**From one coordinate system into another.** The buildings are in EPSG:25830, the grid in EPSG:3035. The coordinates of one and the same point are different in them, and the object `QgsCoordinateTransform` can transform one into the other. It needs three things: from where, to where, and the project. We try it on a point that may be shown: the centre of the municipality.

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
round(next(boundary.getFeatures()).geometry().area() / 1000000)
```

```
318
```

The area of Lena is 318 square kilometres; this number will be useful when we read the result.

```python
to_grid = QgsCoordinateTransform(boundary.crs(), QgsCoordinateReferenceSystem("EPSG:3035"), project)
```

```python
centre = next(boundary.getFeatures()).geometry().centroid()
```

```python
centre.asPoint().toString(0)
```

```
'270274,4772817'
```

The centre of Lena in EPSG:25830: x about 270 km, y about 4773 km. Now we transform it:

```python
centre.transform(to_grid)
```

```
<GeometryOperationResult.Success: 0>
```

```python
centre.asPoint().toString(0)
```

```
'3039548,2354096'
```

`transform` changes the geometry itself and answers whether it succeeded: `Success`. The same point in EPSG:3035 has x about 3040 km and y about 2354 km. The numbers are different because the origin is different: in EPSG:3035 it is placed far to the south-west of Europe, so that the coordinates are positive over the whole continent [4].

```python
x0, y0 = core.grid_cell(centre.asPoint().x(), centre.asPoint().y())
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2354E3039'
```

The centre of the municipality lies in the cell `1kmN2354E3039`. The notation `x0, y0 = ...` unpacks the pair that the function gives back straight into two names.

| Line | What it does |
|---|---|
| `QgsCoordinateTransform(from, to, project)` | Qgs (QGIS) + Coordinate + Transform: transforms coordinates from one system into another |
| `QgsCoordinateReferenceSystem("EPSG:3035")` | a coordinate system object, from its code |
| `.geometry().centroid()` | the centroid of the geometry, a point |
| `centre.transform(to_grid)` | transform the geometry; `centre` itself changes |
| `centre.asPoint().x()` | the x coordinate of the point |

**Now a building.** The geometry of a building is a polygon, and we need one cell. So we take one point from the building. The centroid will not do: for an L-shaped house it can end up in the yard, outside the walls. We take the **point on surface**: a point that is guaranteed to lie inside the polygon. It is given by the method `pointOnSurface()`.

```python
buildings = project.mapLayersByName("buildings_urgency")[0]
```

```python
buildings.crs().authid() == boundary.crs().authid()
```

```
True
```

The buildings and the boundary are in the same coordinate system, so the transformation `to_grid` also works for the buildings.

```python
building = next(buildings.getFeatures())
```

```python
point = building.geometry().pointOnSurface()
```

```python
point.transform(to_grid)
```

```
<GeometryOperationResult.Success: 0>
```

```python
x0, y0 = core.grid_cell(point.asPoint().x(), point.asPoint().y())
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2351E3043'
```

The first building of the layer lies in the cell `1kmN2351E3043`. We do not print the coordinates of the point itself: they locate the building to the metre, while the cell code says only which square kilometre it is in.

**In short:** from a building we take the point on surface, transform it into EPSG:3035 and ask the core for its cell.

## Building block 4. The square and the raster

**The square of a cell.** A cell has a corner and a size, while a layer needs a geometry. `QgsRectangle` builds a rectangle from two opposite corners, and `QgsGeometry.fromRect` makes a geometry out of it. We build the square of the cell of our building:

```python
square = QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + 1000, y0 + 1000))
```

```python
square.area() / 1000000, square.contains(point)
```

```
(1.0, True)
```

The area of the square is exactly one square kilometre, and the point of the building is inside it. `contains` is the question "does it contain": the geometry on the left contains the geometry in brackets.

**Vector and raster.** The layer of squares is a vector layer: each feature has a geometry and fields. The same result can be written as a **raster**: a table of pixels, like a photograph. A raster has no features and no fields: it has a width and a height in pixels, the size of a pixel on the ground, and one number in each pixel. If a pixel is made the size of a cell, one pixel is one cell. A grid raster is convenient to publish: it is a small file in GeoTIFF format, any mapping program opens it, and by construction it holds nothing but numbers by squares.

A raster is made from a vector layer by the algorithm `gdal:rasterize`: it "burns" into the pixels the value of a field of the features that cover those pixels. We try it on two invented squares with the numbers 3 and 5, with one empty cell between them.

```python
trial = QgsVectorLayer("Polygon?crs=EPSG:3035&field=value:integer", "trial", "memory")
```

```python
features = []
```

```python
for x, value in [(3030000, 3), (3032000, 5)]:
    feature = QgsFeature(trial.fields())
    feature.setGeometry(QgsGeometry.fromRect(QgsRectangle(x, 2346000, x + 1000, 2347000)))
    feature.setAttributes([value])
    features.append(feature)

```

After the last line of the loop we press **Enter** once more, on an empty line.

```python
added = trial.dataProvider().addFeatures(features)
```

```python
trial.updateExtents()
```

```python
trial.featureCount(), trial.extent().toString(0)
```

```
(2, '3030000,2346000 : 3033000,2347000')
```

A layer in memory with two squares. Its extent is three kilometres wide and one high.

| Line | What it does |
|---|---|
| `"Polygon?crs=EPSG:3035&field=value:integer"` | a layer in memory: polygons, a coordinate system, one whole-number field `value` |
| `QgsFeature(trial.fields())` | a new empty feature with the fields of the layer |
| `feature.setGeometry(...)` | its geometry is a square |
| `feature.setAttributes([value])` | the values of its fields, as a list in the order of the fields |
| `added = trial.dataProvider().addFeatures(features)` | write the features into the layer; we put the answer of the method into the name `added` so that the console does not print it |
| `trial.updateExtents()` | recalculate the extent of the layer after adding features |

Now the raster:

```python
trial_file = Path(project.homePath()) / "output" / "trial.tif"
```

```python
result = processing.run("gdal:rasterize", {"INPUT": trial, "FIELD": "value", "UNITS": 1, "WIDTH": 1000, "HEIGHT": 1000, "EXTENT": "3030000,3033000,2346000,2347000 [EPSG:3035]", "NODATA": -1, "INIT": -1, "OUTPUT": str(trial_file)})
```

```python
raster = QgsRasterLayer(str(trial_file), "trial")
```

```python
raster.width(), raster.height(), raster.rasterUnitsPerPixelX()
```

```
(3, 1, 1000.0)
```

Three pixels wide, one high, and a pixel is 1000 m. What is in the pixels? We ask for the value in the middle of each:

```python
[raster.dataProvider().sample(QgsPointXY(x, 2346500), 1) for x in [3030500, 3031500, 3032500]]
```

```
[(3.0, True), (nan, False), (5.0, True)]
```

The first pixel holds 3, the third 5: the numbers of the squares. The middle one holds no number: `nan` and `False`. There was no square over it, and the raster says honestly: "no data".

| Parameter | What it means |
|---|---|
| `"INPUT"`, `"FIELD"` | the layer, and the field whose value is written into the pixels |
| `"UNITS": 1`, `"WIDTH": 1000`, `"HEIGHT": 1000` | the size of a pixel is given in units of the coordinate system: 1000 by 1000 m |
| `"EXTENT"` | the extent of the raster: `xmin,xmax,ymin,ymax` and, in square brackets, the coordinate system; it sets where the edges of the pixels run |
| `"INIT": -1` | the number the raster is filled with before burning |
| `"NODATA": -1` | this number is declared the "no data" value |
| `"OUTPUT"` | the GeoTIFF file |

`INIT` and `NODATA` work as a pair [9]. First the whole raster is filled with the number −1. Then the squares burn in their values. Where there were no squares, −1 remains, and since −1 is declared the "no data" value, a program shows such a pixel as empty. The number −1 was chosen because neither a class nor a number of dwellings is ever negative.

`sample` answers with a pair: the value, and a flag saying whether there is one. The `1` in brackets is the number of the raster band; our raster has one band.

A summary of the whole raster is given by `bandStatistics`:

```python
stats = raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.sum
```

```
(2, 8.0)
```

There are two pixels with data, and the sum of their values is 8: that is 3 + 5. The empty pixel does not count. With these two numbers we will later check the real rasters.

The file `trial.tif` is a trial and not a result; it can be deleted from the folder `output`.

**In short:** the square of a cell is `QgsGeometry.fromRect(QgsRectangle(...))`; `gdal:rasterize` makes from the squares a raster in which one pixel is one cell, and a pixel without a square is "no data".

## Building block 5. The grid script

We have done by hand everything the script is made of: the cell of a point, transforming the coordinates, the point on a building, the square, the raster. The counter "cell → numbers" works like the counter of the line sections in the urgency script, and the small-numbers rule is the same core function `cells_to_hide` that the table by parish and the totals by class go through. We write the script in six parts and run it once, at the end.

We create the file `10_01_grid.py` in VS Code, in the folder `linereach_lena/scripts`. We type the parts one below the other, with one empty line between parts.

### Part 1. Header, settings, data

```python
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
```

| Line | What it does |
|---|---|
| `from qgis.core import (...)` | a long list of names in brackets can be carried over to the next line |
| `import linereach_core as core` | the core; the folder `scripts` holds a file, the pointer to the core, that points to the core in the tool folder |
| `cell_m = 1000`, `grid_crs = "EPSG:3035"` | the size of a cell and the coordinate system of the European grid |
| `min_buildings = 5` | the small-numbers threshold from the specification |
| `no_data = -1` | the "no data" number for the rasters |
| `grid_file` | the output file |

On other data nothing changes in this part, as long as the municipality is in Europe: the grid is one for everyone.

### Part 2. We check the input

```python
# Check the input
found = project.mapLayersByName("buildings_urgency")
if not found:
    raise ValueError("the project has no layer buildings_urgency: run the urgency script first")
buildings = found[0]
to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), project)
```

The building urgency layer must be in the project; if it is not, the script stops and says what to run. The last line prepares the transformation of coordinates from the system of the buildings layer into the system of the grid. The system of the buildings can be any: the transformation takes it from the layer itself.

### Part 3. We count the buildings by cell

```python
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
```

One pass over all the buildings.

| Line | What it does |
|---|---|
| `point = building.geometry().pointOnSurface()` | a point on the building |
| `point.transform(to_grid)` | the same point in EPSG:3035 |
| `cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)` | the corner of the cell in which the point lies |
| `row = cells.setdefault(cell, [0, 0, 5])` | the counter of this cell: buildings, dwellings, the most urgent class; if the cell is not in the dictionary yet, an empty counter is put there first, with class 5, the least urgent |
| `row[0] += 1`, `row[1] += ...` | one more building, and its dwellings |
| `row[2] = min(row[2], building["urgency"])` | the most urgent class is the smallest number |

In the console we tried `point.transform(to_grid)` and saw the answer `Success`. In the script the same line prints nothing: the console shows the answer of every line typed into it, while a script prints only what it is told to with `print`.

Then the small-numbers rule:

| Line | What it does |
|---|---|
| `{("all", cell): cells[cell][:2] for cell in cells}` | the table for the rule: one row `all`, and the columns are the cells; a table cell holds the first two numbers of the counter, buildings and dwellings. `[:2]` is a slice: the first two elements of the list |
| `core.cells_to_hide(..., ["all"], sorted(cells), min_buildings)` | the core function answers which cells must not be shown |

The function hides the cells that have fewer than five buildings. If there turns out to be only one such cell, the function hides a second one too, the shown cell with the smallest number of buildings: otherwise the number of the only hidden cell could be found by subtraction from the total.

On other data nothing changes in this part.

### Part 4. We build the grid layer

```python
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
```

A layer in memory with four fields: the cell code and three numbers. For every cell of the dictionary there is one square.

| Line | What it does |
|---|---|
| `"...&field=cell:string(20)&field=buildings:integer" "&field=dwellings:integer..."` | the description of the layer is split into two parts in quotes; Python joins two neighbouring strings into one |
| `for (x0, y0), row in sorted(cells.items()):` | a loop over the pairs "corner, counter" in the order of the corners; the corner is unpacked straight into `x0` and `y0` |
| `square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))` | the square of the cell |
| `if ("all", (x0, y0)) in hidden:` | the cell is hidden: only the code goes into the fields, and the three numbers are empty (`None`) |
| `square.setAttributes([core.cell_code(x0, y0)] + row)` | otherwise the code and the three numbers of the counter; `+` joins two lists |
| `grid.dataProvider().addFeatures(squares)`, `grid.updateExtents()` | write the squares into the layer and recalculate its extent |

A hidden cell stays in the layer as a square without numbers. That way it can be seen that there are residential houses in this square, but the layer does not say how many or of what class.

### Part 5. We check the result and print the totals

```python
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
```

| Line | What it does |
|---|---|
| `shown = [square for square in grid.getFeatures() if square["buildings"] is not None]` | the cells that have numbers |
| the first stop | the buildings over all the cells must add up to all the buildings of the layer: not one lost, and not one counted twice |
| the second stop | among the shown cells there must not be one with fewer buildings than the threshold |
| three `print` lines | how many cells have residential buildings, how many are shown and how many have no numbers; how many buildings and dwellings are in the shown cells; how many shown cells have each class |

### Part 6. We save

```python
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
```

First the grid layer is written into the grid file. Then the rasters.

| Line | What it does |
|---|---|
| `frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_crs}]"` | the extent of all the cells in the form the algorithm expects: four numbers and the coordinate system |
| `native:extractbyexpression` with the expression `"buildings" IS NOT NULL` | a layer made only of the cells with numbers: the hidden cells do not go into the raster and stay in it as empty pixels |
| `for field in ["urgency", "dwellings"]:` | two rasters: the class and the dwellings |
| `gdal:rasterize` | the same call as in the trial: the field, a 1000 m pixel, the extent, `INIT` and `NODATA` |
| `raster = QgsRasterLayer(...)`, `raster.isValid()` | we open the finished raster and check that it opened |
| `raster.width()`, `raster.height()`, `raster.rasterUnitsPerPixelX()` | its size in pixels, and the size of a pixel |

We give both rasters the same extent, over all the cells with houses and not only over the shown ones. Then the pixels of the two rasters coincide with each other and with the cells of the European grid.

At the end the grid layer is added to the project, if it is not there yet.

We save the file (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux). The file should have 102 lines. We open it in the Python console editor and run it (**Run Script**):

```
grid_1km: 97 cells with residential buildings; shown: 79, with no numbers: 18
  buildings in the shown cells: 4142 of 4183; dwellings: 8152 of 8196
  most urgent class 1: 1 cells
  most urgent class 2: 15 cells
  most urgent class 3: 24 cells
  most urgent class 4: 15 cells
  most urgent class 5: 24 cells
saved: grid.gpkg, layer grid_1km
saved: grid_urgency.tif, 17 x 23 pixels of 1000 m, EPSG:3035
saved: grid_dwellings.tif, 17 x 23 pixels of 1000 m, EPSG:3035
added to the project: grid_1km, 97 features, EPSG:3035
```

We read it in order.

**The cells.** The residential buildings of Lena stand in 97 cells. The area of the municipality is 318 square kilometres, so residential houses are found in less than a third of its squares: Lena is mountains, and the housing is gathered in the valleys. 79 cells have numbers; 18 have fewer than five buildings and have no numbers.

**What stays behind the hidden cells.** The shown cells hold 4142 of the 4183 buildings and 8152 of the 8196 dwellings. Little is hidden, and this can be seen at once: the rule removes scattered houses on the hillsides, not inhabited places.

**The classes.** One shown cell has 1 as its most urgent class, fifteen have 2, twenty-four have 3, fifteen have 4 and twenty-four have 5.

**The rasters.** Both are 17 pixels wide and 23 high, with a 1000 m pixel, EPSG:3035.

**The map.** The script added the grid layer to the project, and it stands at the top of the **Layers** panel. On the map the squares stretch in a chain from north to south, along the roads, while most of the municipality is empty. All 97 squares are drawn in one colour: a cell with numbers cannot be told from a cell without numbers by its colour.

```{figure} ../images/ch10-01-grid-cells.png
:alt: A QGIS map: the layer `grid_1km`, yellow squares of 1 × 1 km, over the boundary of the municipality `boundary` (red line) and the roads `roads` (dark blue); at the scale of the whole of Lena; in the Layers panel the layer `grid_1km` is first. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

A QGIS map: the layer `grid_1km`, yellow squares of 1 × 1 km, over the boundary of the municipality `boundary` (red line) and the roads `roads` (dark blue); at the scale of the whole of Lena; in the Layers panel the layer `grid_1km` is first. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

We save the project: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux.

**In short:** the grid script counts the buildings, the dwellings and the most urgent class by the cells of the European grid, removes the numbers of the cells with fewer than five buildings, and saves a layer of squares and two rasters.

## Checking the result a second way

**The grid layer.** We count the cells without numbers and with numbers straight in the saved layer:

```python
grid_layer = project.mapLayersByName("grid_1km")[0]
```

```python
sum(1 for f in grid_layer.getFeatures() if f["buildings"] is None), sum(1 for f in grid_layer.getFeatures() if f["buildings"] is not None)
```

```
(18, 79)
```

18 and 79, as the script printed.

**The rasters.** In the urgency raster there should be as many pixels with data as there are shown cells, and the values should run from 1 to 5:

```python
urgency_raster = QgsRasterLayer(str(Path(project.homePath()) / "output" / "grid_urgency.tif"), "grid_urgency")
```

```python
stats = urgency_raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.minimumValue, stats.maximumValue
```

```
(79, 1.0, 5.0)
```

79 pixels, classes from 1 to 5. All the other pixels are empty: both where there are no houses and where a cell is hidden. The raster does not let us tell one from the other, and that is right.

In the dwellings raster the sum of the pixels should equal the dwellings of the shown cells:

```python
dwellings_raster = QgsRasterLayer(str(Path(project.homePath()) / "output" / "grid_dwellings.tif"), "grid_dwellings")
```

```python
stats = dwellings_raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.sum
```

```
(79, 8152.0)
```

8152, the same as in the script's line.

**All the dwellings, from the buildings layer.**

```python
sum(f["numberOfDwellings"] for f in buildings.getFeatures())
```

```
8196
```

8196, as in the script's line. The difference, 8196 − 8152 = 44 dwellings, falls on the 18 hidden cells together.

**One cell, another way.** The script finds the cell of a building by arithmetic, by dividing coordinates. We check it with geometry: we take the square of the most populated cell and count the buildings whose point lies inside it.

```python
largest = sorted((f["buildings"], f["cell"]) for f in grid_layer.getFeatures() if f["buildings"] is not None)[-1]
```

```python
largest
```

```
(504, '1kmN2363E3040')
```

The most populated cell holds 504 residential buildings. The list of pairs "buildings, code" is sorted, and `[-1]` takes the last one, with the largest number of buildings.

```python
square = next(f.geometry() for f in grid_layer.getFeatures() if f["cell"] == largest[1])
```

```python
inside = 0
```

```python
for f in buildings.getFeatures():
    point = f.geometry().pointOnSurface()
    done = point.transform(to_grid)
    if square.contains(point):
        inside += 1

```

After the last line of the loop, **Enter** on an empty line. We put the answer of `transform` into the name `done`: otherwise the console would print `Success` 4183 times, once for each building.

```python
inside
```

```
504
```

504 buildings inside the square: the same number the arithmetic counted.

| What | How | Result |
|---|---|---|
| not one building lost | the stop in the script: the sum over the cells equals the number of buildings in the layer | 4183 |
| cells with numbers and without | a count in the saved layer | 79 and 18 |
| the urgency raster | the number of pixels with data, the smallest and the largest value | 79; from 1 to 5 |
| the dwellings raster | the sum of the pixels | 8152 and 8152 |
| the cell of a building | geometry instead of arithmetic, the most populated cell | 504 and 504 |

## What we show and what we do not

The grid layer and the two rasters are the first output about buildings that can be published in full, and not only as totals. There is not one building in it, and only a cell with no fewer than five buildings has a number. This is recorded both in the tool's specification and in the plan of the LineReach study [1, 2].

It is worth stopping at one point here. When we calculated the urgency classes of the buildings, the two most urgent classes were not printed: one of them has fewer than five buildings. Yet today the script printed that one cell has 1 as its most urgent class. There is no contradiction, but the difference has to be understood. We still do not give the number of buildings of the first class. A cell of the first class says something else: among its buildings, of which there are no fewer than five, there is at least one of that class. Which one, and how many there are, cannot be learnt from the grid. That is exactly the level of detail the fourth output is designed for.

The grid has its own price. A house on a hillside, far from a village, almost always falls into a cell with fewer than five buildings, and disappears from the result. And such houses are often precisely the ones farthest from help. The grid answers the municipality's question "where in the territory", but it does not replace the buildings layer for the fire service.

## Recording it

The grid is a new step of the calculation and a new assumption. We record both.

**Edits: the specification.** We open `linereach/docs/SPEC.md` in VS Code. There are two edits.

**The first: a new calculation step.**

*Why.* The section on the calculation has six steps, from the distance to the line sections. The grid is named among the outputs, but the specification does not say how it is calculated.

*Where.* The section `## 4. Calculation`, the numbered list. The last item starts with the words `6. **Line sections.**`. We put the cursor at the end of this item, press **Enter** and write the new item. There is no empty line between the items.

Before, the end of the list:

```markdown
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.
```

After:

```markdown
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.
7. **Grid.** Residential buildings are counted by the cells of the European 1 km grid (Grid_ETRS89-LAEA, EPSG:3035); a building belongs to the cell that holds its point on surface. Each cell gets its buildings, its dwellings and its most urgent class.
```

**The second: the version line.** The line under the title of the file; it starts with the word `Version`: the number one higher, today's date.

Before, the start of the line, in our case:

```
Version 0.4, 2026-12-27.
```

After:

```
Version 0.5, 2026-12-28.
```

We save the file.

**Edits: the assumptions.** We open `linereach/docs/ASSUMPTIONS.md`. There are two edits.

**The first: a new assumption A9.**

*Why.* The grid is a simplification: the same buildings could be laid out over squares differently, and the numbers of the cells would be different. This has to be recorded together with the direction in which it shifts the answer.

*Where.* At the very end of the file, after the last line of assumption A8. We leave an empty line and type the block.

```markdown
## A9. The grid is one of many possible grids

The cells are those of the European 1 km grid; a building belongs to the cell that holds its point on surface. Another cell size or another origin would group the same buildings differently, and a hamlet cut by a cell edge may fall below 5 buildings in both cells.

**Effect.** The total of the municipality does not depend on the grid; the value of a single cell does. Cells with fewer than 5 residential buildings carry no numbers, so the dwellings shown on the grid are **fewer** than the dwellings of the municipality; isolated houses, often the farthest from help, are the ones that disappear.

**Check.** Totals: the buildings of all cells add up to the buildings of the layer; the grid script prints how many buildings and dwellings are in the shown cells.
```

The assumption has three parts, like all the others: what we simplify, in which direction it shifts the answer, and which check shows it.

**The second: the version line.**

Before, the start of the line, in our case:

```
Version 0.8, 2026-12-27.
```

After:

```
Version 0.9, 2026-12-28.
```

We save the file.

**Recording it in the history.** In the VS Code terminal, from the folder `linereach`:

```
git status
```

The answer should show four modified files: `docs/ASSUMPTIONS.md`, `docs/SPEC.md`, `linereach_core.py`, `tests/test_core.py`. The command `git diff` shows the changes themselves; we compare them with the blocks of this lesson. Then:

```
git add linereach_core.py tests/test_core.py docs/SPEC.md docs/ASSUMPTIONS.md
git commit -m "Grid cell and cell code in the core, with tests; the grid in the specification and in the assumptions"
git push
```

The tool version number does not change today, and there is no entry in the changelog: version 0.4 will be ready when the grid and the other outputs have become algorithms. The grid script is in the workspace `linereach_lena`, which is not a repository.

## Did you know

The European grid has two ways of writing a cell code, and they differ in the order of the coordinates. The INSPIRE specification puts the y coordinate first: `1kmN2599E4695` [3]. But in the description of the reference grid of the European Environment Agency, from which the codes came into INSPIRE, the example is written the other way round, with x first: `1kmE5432N4321` [4]. In both cases the letter in front of a number says which coordinate it is, so a code can always be read. But two datasets can be compared by their cell codes only after the order of the letters has been checked in each.

## Programmer's secrets

**A rule without a map goes into the core.** "Which cell is the point in" looks like a job for geometry, but it is solved by one division. Everything that can be calculated without layers lives in the core and is checked by a test in a thousandth of a second.

**A test from an example in a document.** The cell code in the test is taken from the specification. If we mix up the order of the coordinates, the test fails, and we have to argue not with our own memory but with the document.

**Put the answer of a method into a name.** The console prints the answer of every line typed into it, and in a loop that is thousands of lines. A line of the form `done = point.transform(to_grid)` does the same thing and stays silent.

**One extent for all the rasters.** Rasters of one grid can be compared pixel by pixel only if they have the same extent and pixel size. So the extent is calculated once and passed to both.

**A trial on two squares.** What `INIT` and `NODATA` do is easier to see on a raster of three pixels than to read about. The trial takes a minute and stays in the head.

## New terms

| Term | What it means |
|---|---|
| grid, `Grid_ETRS89-LAEA` | the European grid of square cells in the coordinate system EPSG:3035; the cells are counted from the origin of the coordinates |
| grid cell | a square of the grid; ours are 1 × 1 km |
| cell code | the size and the lower-left corner in kilometres: `1kmN2354E3039` |
| `//` | floor division: the fractional part is thrown away |
| `grid_cell`, `cell_code` | core functions: the corner of the cell from the coordinates of a point; the cell code from the corner |
| point on surface, `pointOnSurface()` | a point that is guaranteed to lie inside a polygon |
| `QgsCoordinateTransform` | transforms coordinates from one system into another |
| `QgsGeometry.fromRect(QgsRectangle(...))` | the geometry of a rectangle from two corners |
| raster | a table of pixels with one number in each; for us one pixel is one cell |
| GeoTIFF | a raster file format with georeferencing |
| `gdal:rasterize` | an algorithm: write the value of a field of the features into the pixels of a raster |
| "no data", `NODATA` | the number that marks a pixel without a value in a raster |
| `bandStatistics`, `sample` | a summary of a raster band; the value of a raster at a point |
| grid layer, `grid_1km` | the squares of the cells with the number of buildings, of dwellings and the most urgent class |

## If something goes wrong

**`AttributeError: module 'linereach_core' has no attribute 'grid_cell'`**: QGIS remembers the core as it was loaded before the edits. We close QGIS and open it again. Or the core was not saved in the tool folder `linereach`.

**`ValueError: the project has no layer buildings_urgency: run the urgency script first`**: the project has no building urgency layer. We run the urgency script `scripts/09_01_urgency.py` and save the project.

**The console prints hundreds of lines `<GeometryOperationResult.Success: 0>`**: in a loop typed into the console, the line `point.transform(to_grid)` stands with no name on its left. There is no error and the result is right; to keep the console silent, we write `done = point.transform(to_grid)`.

**The cell code starts not with `1kmN23…E30…` but with other numbers**: coordinates in EPSG:25830 went into `grid_cell`: the point was not transformed, and the line `point.transform(to_grid)` is missing. Python will give no error; the cells will simply not be on the European grid.

**A raster of a single colour, with `stats.elementCount` equal to the number of all the pixels**: the call to `gdal:rasterize` has no `"INIT"` or `"NODATA"`: the raster is filled with zeros, and zero counts as data.

**`FAILED (failures=1)` in the test `test_cell_code`**: the order is mixed up in the function `cell_code`: first comes `N` with the coordinate `y0`, then `E` with the coordinate `x0`.

## Your data

For another municipality in Europe nothing changes in the grid script: the grid is the same, and the coordinate system of the buildings is taken from the layer. What should happen:

- the first stop of the script does not fire: the buildings by cell add up to all the buildings of the layer;
- both rasters have a 1000 m pixel and EPSG:3035, and their sizes in pixels equal the width and height of the extent of the cells in kilometres;
- the number of pixels with data in each raster equals the number of shown cells, and the sum of the dwellings raster equals the dwellings of the shown cells.

If the municipality is outside Europe, it will have another grid and another equal-area projection: `grid_crs` in the script and the cell code rule in the core change.

How many cells end up without numbers depends on how people are settled. In Lena it is 18 cells of 97 and 44 dwellings of 8196. In a municipality of scattered farmsteads the hidden cells may be the majority, and then this has to be said next to the map.

## Three questions to think about

1. Why are the cells counted from the origin of the coordinates of EPSG:3035 and not from a corner of the municipality?

:::{dropdown} Answer
So that the grid is one for everyone. If we start from a corner of the municipality, the neighbouring one will have its own grid, and at the boundary the squares will not meet; two municipalities could be neither compared nor added together. The grid counted from the origin already lies on the ground, and anyone who counts by it gets the same cells.
:::

2. A cell holds six residential buildings, and its most urgent class is 1. What can be learnt from this about an individual house?

:::{dropdown} Answer
That among the six buildings of this square kilometre there is at least one of the first class. Which one, and how many there are, cannot be learnt from the cell. Here the small-numbers rule is at its limit: six is only a little more than five, and the fewer buildings a cell has, the closer its value is to an individual house. That is why the threshold is written in the specification and in a setting of the script, not hidden in the code.
:::

3. Why do the hidden cells not get into the raster, although they are in the grid layer?

:::{dropdown} Answer
In the layer a hidden cell has a square and a code but no numbers, and this can be seen in the table. In the raster a pixel has only one number, and "there is no number" can be written in only one way: with the "no data" value. So before burning, the script selects the cells with numbers, and the hidden ones stay as empty pixels, like the squares without houses.
:::

## Three exercises

1. The small-numbers threshold is a setting. How many cells of Lena would be left without numbers with a threshold of 10 buildings? Count it in the console after running the grid script: the script left the dictionary `cells` in the console.

:::{dropdown} Answer
We count the cells that have fewer than ten buildings:

```python
sum(1 for row in cells.values() if row[0] < 10)
```

```
27
```

27 cells of 97 instead of 18. The higher the threshold, the more securely individual houses are covered, and the more of the territory is left without numbers.
:::

2. Back to urgency. What class does a building in the second distance band have, if it takes 25 minutes to reach at night? Answer from the matrix and check with the core function.

:::{dropdown} Answer
The second distance band, a time from 20 to 30 minutes: class 2.

```python
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

```python
core.urgency_class(2, 25.0, urgency)
```

```
2
```
:::

3. Back to the time on a road segment. How many minutes does an engine take to drive 2.4 km at a speed of 50 km/h? Work it out by hand and check with the core function.

:::{dropdown} Answer
2.4 / 50 × 60 = 2.88 minutes.

```python
core.segment_minutes(2.4, 50)
```

```
2.88
```
:::

## Notes and sources

1. LineReach: the specification `docs/SPEC.md` (section 5, output 4; section 7 on small numbers), the version plan `docs/ROADMAP.md` (version 0.4), the assumptions `docs/ASSUMPTIONS.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registration on OSF, analysis plan: section 13 (exploratory analyses: dwellings by parish and on a 1 km grid, with cells of fewer than five buildings hidden), section 15 (totals for the territory are published; no value is shown for a cell or a part of the municipality with fewer than five buildings). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. INSPIRE, D2.8.I.2 Data Specification on Geographical Grid Systems – Technical Guidelines, version 3.2.0 of 31.01.2023, section 5.2.1: the grid `Grid_ETRS89-LAEA`, the origin of the grid at the origin of ETRS89-LAEA, the cell code from the lower-left corner, the example `1kmN2599E4695`. <https://inspire-mif.github.io/technical-guidelines/data/gg/dataspecification_gg.pdf> (accessed 27.12.2026).
4. European Environment Agency, H. Peifer, "About the EEA reference grid", September 2011: the coordinate system EPSG:3035, the cell code rule, the example `1kmE5432N4321`. <https://www.eea.europa.eu/data-and-maps/data/eea-reference-grids-1/about-the-eea-reference-grid/eea_reference_grid_v1.pdf/at_download/file> (accessed 27.12.2026).
5. Dirección General del Catastro, INSPIRE Buildings, Lena, release of 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
6. Instituto Geográfico Nacional, BTN, theme "Energia", release of 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
7. OpenStreetMap, Geofabrik extract for Asturias, data up to 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
8. The answers were obtained by us on 27.12.2026: the console and the script in QGIS 4.4.0 (macOS); the tests with the Python of QGIS 4.4.0 in the VS Code terminal.
9. GDAL, documentation of the program `gdal_rasterize`: the parameters `-a` (the field with the value), `-init` (filling the raster before burning), `-a_nodata` (the "no data" value), `-tr` (the pixel size), `-te` (the extent). <https://gdal.org/en/stable/programs/gdal_rasterize.html> (accessed 27.12.2026).
