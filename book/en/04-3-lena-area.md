---
title: "The area of Lena: ours and the official one"
---

## Where we left off

We can find a municipality by its INE code: the function `find_by_code` hands back exactly one layer feature, Lena. The feature has fields and a geometry, but we have not yet looked into the geometry. And it holds the area, the perimeter and everything else the tool will measure later.

The files and layers of the lesson. One of them is new, and that is what we will call it until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `municipalities` | **municipalities layer** | a layer in the QGIS project; its data come from the IDEAS service |
| `scripts/04_02_find_municipality.py` | **municipality search script** | finds a municipality by its INE code; provides the function `find_by_code` |
| `scripts/04_03_area.py` | **area script** | a new script: the area of a municipality in three ways, compared with the official one |

## Preparation: is Lena found?

We open the project `linereach_lena.qgz`, the Python console and, in the editor, the municipality search script `scripts/04_02_find_municipality.py`. We press **Run Script** (the code answers in this lesson are ours [1]):

```
municipalities: 78 features
CODIGO_INE 33033: LENA (LLENA), feature id 1
selected in the layer: 1
```

The feature number may be different on another computer. Now the console knows three things the lesson needs: the layer `municipalities`, the feature found, `municipality`, and the function `find_by_code`.

**If the script stopped with `ValueError: the project has no layer municipalities…`**, the project has no municipalities layer. We run the municipalities script `scripts/04_01_municipalities.py`, save the project and run the search script again.

## What we want to know

From here on the tool will measure: distances from buildings to lines, lengths of lines, areas of territories. Before we trust its measurements, we check them on a number for which there is an official answer: the area of the municipality itself.

Today we calculate the area of Lena with our own code and compare it with the official one. Along the way we find out why the same polygon can have several areas. And we decide which of them the tool trusts.

The check of the lesson:
- our area of Lena agrees with the official one to a thousandth of a square kilometre;
- we can explain where the difference comes from wherever we see one.

## The picture of the lesson: orange peel

The Earth is round, and a map is flat. A flat map cannot be made from the round Earth without distortion – just as orange peel cannot be flattened on a table without stretching or tearing it. Each projection chooses what it most wants to keep.

- **UTM**, our EPSG:25830, keeps shape and angles. Distances on it are almost right, but slightly stretched or shrunk, depending on the place. Areas too.
- An **equal-area projection** keeps areas. For Europe it is Lambert Azimuthal Equal Area, EPSG:3035.
- A **calculation on the ellipsoid** does without a projection altogether: QGIS calculates the area directly on the model of the Earth.

Then building block by building block: the geometry and its area; the official number; where the difference comes from; the area in an equal-area projection; the area on the ellipsoid.

## Building block 1. The geometry and its area

The geometry of a feature is its drawing: in our case, the boundary of Lena.

```python
geometry = municipality.geometry()
```

```python
type(geometry)
```

```
<class 'qgis._core.QgsGeometry'>
```

```python
QgsWkbTypes.displayString(geometry.wkbType())
```

```
'MultiPolygon'
```

A geometry has the methods `area()` and `length()` [2]:

```python
geometry.area()
```

```
318355087.93067145
```

```python
geometry.length()
```

```
95260.91763360579
```

In what units is this? In the units of the layer's coordinate reference system. For EPSG:25830 they are metres. So the area is in square metres, and `length()` of a polygon is the length of its boundary, the perimeter, in metres. We convert the area into square kilometres. A square kilometre holds 1000 × 1000 = 1,000,000 square metres:

```python
geometry.area() / 1_000_000
```

```
318.35508793067146
```

Python skips the underscores in `1_000_000`: they are there only for the eyes, so that we do not have to count zeros.

So by our drawing and in our coordinate reference system, Lena is 318.355 km².

## Building block 2. The official number

The official areas of the municipalities of Asturias are published by SADEI, the statistics service of the Principado. We take the number ourselves:

1. We open the table "Evolución de la superficie municipal": <https://www.sadei.es/sadei/pxweb/es/01/01__02__04/01020412.px> [5].
2. In the list **Ámbito territorial** we find and choose **33033 Lena**. The search box above the list makes this easy.
3. In the list **Periodo** we choose **2026**.
4. We press **Continuar**.

In the table: **Lena – 318.196 km²**. Below the table there is a note: since 2020 SADEI calculates areas from the IGN boundary lines, in the ETRS89 Lambert Azimutal Equivalente projection [5].

```{figure} ../images/ch04-03-sadei-lena.png
:alt: The SADEI table 'Evolución de la superficie municipal', 2026: Lena – 318.196 km², with the note on the method of calculation. Fuente: SADEI
:width: 80%

The SADEI table "Evolución de la superficie municipal", 2026: Lena – 318.196 km², with the note on the method of calculation. Fuente: SADEI.
```

Our number is 318.355. The difference is 0.159 km², almost 16 hectares. Not much, only 0.05%. But it is not a random error, and it has a cause.

## Building block 3. Where the difference comes from: UTM stretches

We look at the coordinate reference system of the layer. The method `toProj()` gives its description in one line, in the notation of PROJ, the library for transforming coordinates [3]:

```python
crs = municipalities.crs()
```

```python
crs.toProj()
```

```
'+proj=utm +zone=30 +ellps=GRS80 +units=m +no_defs'
```

UTM, zone 30, ellipsoid GRS80. A UTM zone is a strip 6 degrees of longitude wide. Down its middle runs the central meridian, for zone 30 it is 3° W. On the map this meridian has the coordinate x = 500,000 m [3]. Along the central meridian UTM deliberately shrinks the map slightly, by a factor of 0.9996: this number is the scale factor on the central meridian. And the further from it, the more the map is stretched [3, 4].

Where is Lena relative to the central meridian? We look at the x of the centre of its polygon. The line is read dot by dot, from left to right: `centroid()` gives a point geometry at the centre of the polygon, `asPoint()` takes out of it the point itself with its coordinates, and `x()` gives the x coordinate of that point.

```python
geometry.centroid().asPoint().x()
```

```
270274.4947831971
```

500,000 − 270,274 ≈ 230 km west of the central meridian. There the stretching of lengths is approximately 0.9996 × (1 + d² / 2R²), where d is the distance from the central meridian and R is the radius of the Earth, about 6371 km. This is a simplified form of the scale formula of the Transverse Mercator projection from Snyder's manual: we have dropped the correction for the flattening of the Earth, which changes the result by less than a thousandth of a percent [4]. We calculate: 230² / (2 × 6371²) ≈ 0.00065, and 0.9996 × 1.00065 ≈ 1.00025. Lengths are stretched by 0.025%. An area is a length times a length, so it is stretched twice as much: 1.00025² ≈ 1.0005, that is, by 0.05%. That is exactly what separates our 318.355 from the official 318.196: 318.196 × 1.0005 ≈ 318.355.

So our drawing is right. The area in UTM was simply calculated on a slightly stretched map.

## Building block 4. The area in an equal-area projection

To measure the area the same way as SADEI, we move the boundary into an equal-area projection. For this we need two objects: the coordinate reference system we move into, and the transformation that converts one system into the other [6].

```python
laea = QgsCoordinateReferenceSystem("EPSG:3035")
```

```python
laea.description()
```

```
'ETRS89-extended / LAEA Europe'
```

```python
transform = QgsCoordinateTransform(crs, laea, QgsProject.instance())
```

`QgsCoordinateTransform` receives three things: where from, where to, and the project. From the project it takes the transformation settings.

The method `transform` changes the geometry itself, in place. We do not want to spoil the boundary of Lena, so first we make a copy – a new `QgsGeometry` object from the old one – and move the copy:

```python
geometry_laea = QgsGeometry(geometry)
```

```python
geometry_laea.transform(transform)
```

```
<GeometryOperationResult.Success: 0>
```

`Success` – the move went through. The area of the copy:

```python
geometry_laea.area() / 1_000_000
```

```
318.19629976364683
```

**318.196** – as at SADEI. And the original boundary has not changed:

```python
geometry.area() / 1_000_000
```

```
318.35508793067146
```

## Building block 5. The area on the ellipsoid

There is also a way without a new projection: to calculate the area directly on the ellipsoid, on the model of the Earth. The class `QgsDistanceArea` does this [2]. It needs to know the coordinate reference system of the geometry and the ellipsoid:

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
```

`setSourceCrs` has two arguments: the coordinate reference system of the geometry and the project's `transformContext()`, that is, the transformation settings, the same ones that `QgsCoordinateTransform` took from the project. We take the ellipsoid from the layer's coordinate reference system itself:

```python
crs.ellipsoidAcronym()
```

```
'EPSG:7019'
```

EPSG:7019 is the GRS80 ellipsoid, on which the ETRS89 system is built.

```python
distance_area.setEllipsoid(crs.ellipsoidAcronym())
```

```
True
```

```python
distance_area.measureArea(geometry) / 1_000_000
```

```
318.1962896810872
```

Again **318.196**. The perimeter on the ellipsoid is also slightly smaller than on the UTM map:

```python
distance_area.measurePerimeter(geometry) / 1000
```

```
95.23674506331838
```

```python
geometry.length() / 1000
```

```
95.26091763360579
```

95.237 km against 95.261: the same 0.025% stretching of lengths.

Why do we take the ellipsoid from the coordinate reference system and not from the project? The project has its own ellipsoid, and it may be a different one:

```python
QgsProject.instance().ellipsoid()
```

```
'EPSG:7030'
```

EPSG:7030 is the WGS 84 ellipsoid. For the area of a municipality the difference between GRS80 and WGS 84 is negligible. But the tool must not depend on what is set in someone else's project. So it takes the ellipsoid from the data.

## Into the file

We put everything together in the area script. The area on the ellipsoid we write as a function, `area_km2`: it will serve wherever the area of a territory is needed. The official number goes into the settings of the script, with its source in a comment.

We open a new file in the console editor (**New Editor**), type in the text and save it in `scripts` of the workspace under the name `04_03_area.py`. This is the **area script**, and that is what we will call it until the end of the book. The script uses the function `find_by_code`, so first we run the municipality search script, and then the area script.

```python
# Area of one municipality, measured three ways, against the official figure.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open,
# after the municipality search script (it provides find_by_code).
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
# Official area: SADEI, Evolución de la superficie municipal, 2026 (from IGN boundary lines,
# ETRS89 Lambert Azimuthal Equal Area), Lena 318.196 km2.


def area_km2(geometry: QgsGeometry, crs: QgsCoordinateReferenceSystem) -> float:
    """Area of a geometry on the ellipsoid of its coordinate reference system, in km2."""
    distance_area = QgsDistanceArea()
    distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
    distance_area.setEllipsoid(crs.ellipsoidAcronym())
    return distance_area.measureArea(geometry) / 1_000_000


# Take the data
municipality_code = 33033        # Lena
official_km2 = 318.196           # SADEI 2026
laea = QgsCoordinateReferenceSystem("EPSG:3035")   # ETRS89 / LAEA Europe, equal area

municipalities = QgsProject.instance().mapLayersByName("municipalities")[0]
crs = municipalities.crs()

# Check the input
print(f"{municipalities.name()}: {municipalities.featureCount()} features, {crs.authid()}, ellipsoid {crs.ellipsoidAcronym()}")

# Select
municipality = find_by_code(municipalities, "CODIGO_INE", municipality_code)
geometry = municipality.geometry()

# Calculate
plane_km2 = geometry.area() / 1_000_000
geometry_laea = QgsGeometry(geometry)
geometry_laea.transform(QgsCoordinateTransform(crs, laea, QgsProject.instance()))
laea_km2 = geometry_laea.area() / 1_000_000
ellipsoid_km2 = area_km2(geometry, crs)

# Check the result
print(f"{municipality['CONCEJO']} ({municipality_code})")
for name, value in [("plane, UTM 30N", plane_km2), ("plane, LAEA Europe", laea_km2), ("ellipsoid", ellipsoid_km2)]:
    print(f"  {name}: {value:.3f} km2, {value - official_km2:+.3f} km2 against the official {official_km2}")
```

| Line | What it does |
|---|---|
| `-> float` | the function hands back a number: the area in km² |
| `QgsGeometry(geometry)` | a copy of the boundary: it is the copy we move into another projection, not the original |
| `for name, value in [(...), (...)]:` | a list of pairs "name of the method – area"; the loop lays each pair out into two names |
| `{value:.3f}` | a number with three decimal places |
| `{value - official_km2:+.3f}` | the difference with its sign: the plus is printed too, so we see at once whether it is larger or smaller |

## Running it

We save the script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux). We run first the municipality search script, then the area script (**Run Script**):

```
municipalities: 78 features, EPSG:25830, ellipsoid EPSG:7019
LENA (33033)
  plane, UTM 30N: 318.355 km2, +0.159 km2 against the official 318.196
  plane, LAEA Europe: 318.196 km2, +0.000 km2 against the official 318.196
  ellipsoid: 318.196 km2, +0.000 km2 against the official 318.196
```

Two methods agree with the official number to a thousandth of a square kilometre. The third, on the UTM map, is 0.159 km² larger, and we know why.

## Checking the result a second way

**The official number.** We got it by hand from the SADEI table, not from our own code. Agreement to 0.001 km² tells us two things at once. The IDEAS boundary is, in all likelihood, the same one by which SADEI calculates the area. And we measure in the same way.

**Another municipality, another stretching.** If the cause of the difference is the stretching of UTM, then for a municipality closer to the central meridian the difference should be different. This is checked in the first exercise, on Cabrales.

**All of Asturias.** The sum of the 78 areas on the ellipsoid should give the area of Asturias. This is checked in the second exercise.

## Data for this lesson

- Boundary: Unidades Administrativas, the IDEAS WFS service, CC BY 4.0. Attribution: "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)".
- Official area: SADEI, "Evolución de la superficie municipal", 2026, from IGN data [5]. The dataset is published by the Principado de Asturias in the national open data catalogue under the CC BY 4.0 licence: it can be used with attribution of the source [7].

The holder of the boundary data is the Administración del Principado de Asturias, <https://www.asturias.es/>.

## Did you know

Until 2020 the municipal areas in the SADEI table were taken from the Registro de Entidades Locales. In it, measurements made in three different geodetic systems and projections lived side by side: each number was updated only when IGN changed the boundary of a municipality. Since 2020 SADEI recalculates all the areas in one way, in one equal-area projection [5]. Our lesson shows on a small scale why this was needed: the same boundary gives a different area in different projections. That is why a scientific number always comes with the method by which it was obtained.

## Programmer's secrets

**Area on the ellipsoid or in an equal-area projection.** For areas in the tool we use `QgsDistanceArea` with the ellipsoid of the data's coordinate reference system.

**Distances at buildings can be measured in UTM.** The stretching of UTM in Lena is 0.025% of length. Over 100 metres that is 2.5 centimetres, far less than the error in the position of a line on the map. For distance bands UTM is good enough; for the area of a municipality the difference is already visible.

**A copy before the move.** `transform` changes the geometry in place. If the original is still needed, we move a copy: `QgsGeometry(geometry)`.

**Always say how the area was measured.** "318 km²" without the method is half an answer. "318.196 km² on the GRS80 ellipsoid" is the whole answer.

## New terms

| Term | What it means |
|---|---|
| geometry | the drawing of a layer feature: a point, a line, a polygon; in PyQGIS, `QgsGeometry` |
| `area()`, `length()` | the area and the length (for a polygon, the perimeter) in the units of the layer's coordinate reference system |
| central meridian | the meridian in the middle of a UTM zone; for zone 30, 3° W, on the map x = 500,000 m |
| scale factor | how many times a length on the map is larger than the true one; in UTM, 0.9996 on the central meridian and larger away from it |
| equal-area projection | a projection that keeps areas; for Europe, LAEA, EPSG:3035 |
| ellipsoid | a model of the shape of the Earth; for ETRS89, GRS80 (EPSG:7019) |
| `QgsCoordinateTransform` | the transformation of coordinates from one system into another |
| `QgsDistanceArea` | the measurement of lengths and areas on the ellipsoid |

## If something goes wrong

**`NameError: name 'find_by_code' is not defined`** – the area script was run without the municipality search script. We run that one first.

**The area came out tiny, for example `0.035`** – the geometry was moved into a system in degrees (EPSG:4326). An area in "square degrees" makes no sense. For area: the ellipsoid or an equal-area projection.

**After `transform` the original boundary "moved away"** – the original was moved, not a copy. We take the feature again: `municipality.geometry()`.

**The area on the ellipsoid matched the area in UTM** – `QgsDistanceArea` calculates on the plane if it has not been given an ellipsoid. We check `distance_area.willUseEllipsoid()`: it should be `True`.

## Your data

In the area script change `municipality_code` to your own INE code. Take the official area from the statistics service of your region or from IGN and write it into `official_km2`, with its source in a comment. About 180 km from the central meridian the shrinking by 0.9996 and the stretching balance out: 0.9996 × (1 + 180² / (2 × 6371²)) ≈ 1. If the municipality is closer to the central meridian, the area in UTM will be smaller than the official one. If further away, larger. And on the ellipsoid, if the boundary is the same, the area should agree.

## Three questions to think about

1. Why is the area of Lena in UTM larger than the official one, and not smaller?

:::{dropdown} Answer
Lena lies about 230 km west of the central meridian of zone 30. There the UTM map is stretched: lengths by about 0.025%, areas by about 0.05%. On a stretched map the area also comes out larger.
:::

2. Why make a copy of the geometry before `transform`?

:::{dropdown} Answer
`transform` changes the geometry in place. Without a copy we would lose the boundary in our coordinate reference system, and we need it later: for distances and for the map.
:::

3. Which area of a territory will the tool use, and why?

:::{dropdown} Answer
The area on the ellipsoid (`QgsDistanceArea`), with the ellipsoid from the data's coordinate reference system. It agrees with the official method and depends neither on where in the UTM zone the municipality lies nor on the project settings.
:::

## Three exercises

1. Calculate the area of the test municipality, Cabrales (code 33008), on the ellipsoid and in UTM. Is it larger or smaller in UTM, and why? The official area of Cabrales at SADEI for 2026 is 238.828 km² [5].

:::{dropdown} Answer
```python
cabrales = find_by_code(municipalities, "CODIGO_INE", 33008)
```

```python
round(area_km2(cabrales.geometry(), crs), 3)
```

```
238.828
```

```python
round(cabrales.geometry().area() / 1_000_000, 3)
```

```
238.766
```

```python
round(cabrales.geometry().centroid().asPoint().x())
```

```
351654
```

On the ellipsoid it is exactly the official area. In UTM the area is 0.062 km² smaller. Cabrales lies 500,000 − 351,654 ≈ 148 km from the central meridian, closer than Lena. There the shrinking by 0.9996 still outweighs the stretching: 0.9996 × (1 + 148² / (2 × 6371²)) ≈ 0.99987. For the area this is 0.99987² ≈ 0.99974, and 238.828 × 0.99974 ≈ 238.766. One cause explains both differences: the plus for Lena and the minus for Cabrales.
:::

2. The sum of the areas of all 78 municipalities on the ellipsoid: what is it, and how does it agree with the area of Asturias at SADEI (10,605.234 km² for 2026 [5])?

:::{dropdown} Answer
```python
areas = {}
```

```python
for feature in municipalities.getFeatures():
    areas[feature["CONCEJO"]] = area_km2(feature.geometry(), crs)
```

```python
round(sum(areas.values()), 3)
```

```
10605.23
```

After the line of the loop we press **Enter** once more, on an empty line. 10,605.230 against 10,605.234: a difference of 0.004 km², less than half a hectare for the whole of Asturias. Python does not print the last zero, so we see `10605.23`.
:::

3. The dictionary `areas` from the previous exercise is already in the console. With a list comprehension collect the municipalities that are larger than Lena. How many are there?

:::{dropdown} Answer
```python
bigger = [name for name, area in areas.items() if area > areas["LENA"]]
```

```python
len(bigger)
```

```
6
```

```python
bigger
```

```
['ALLANDE', 'ALLER', 'CANGAS DEL NARCEA', 'IBIAS', 'VALDÉS', 'TINEO']
```

Six municipalities are larger than Lena. The next in size, Caso, is already smaller: 306.619 km² by the same calculation on the ellipsoid (`round(areas["CASO"], 3)`).
:::

## Notes and sources

1. The answers of the code were obtained by us on 11.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS), and from the IDEAS WFS service on the same day.
2. QGIS Python API 4.4: `QgsGeometry` (`area`, `length`, `centroid`, `transform`), `QgsDistanceArea` (`setSourceCrs`, `setEllipsoid`, `measureArea`, `measurePerimeter`). <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html> ; <https://qgis.org/pyqgis/4.4/core/QgsDistanceArea.html>
3. PROJ, Universal Transverse Mercator (UTM): the central meridian of the zone, the false easting of 500,000 m, the scale 0.9996. <https://proj.org/en/stable/operations/projections/utm.html>
4. J. P. Snyder, "Map Projections — A Working Manual", U.S. Geological Survey Professional Paper 1395, 1987, "8. Transverse Mercator projection", p. 63, formula (8-16): the scale k as a function of x; k₀ = 0.9996 for UTM. <https://pubs.usgs.gov/pp/1395/report.pdf>
5. SADEI, "Evolución de la superficie municipal", 2026, km², with the note on the method of calculation (Líneas Límite IGN, ETRS89 LAEA). <https://www.sadei.es/sadei/pxweb/es/01/01__02__04/01020412.px>
6. PyQGIS Developer Cookbook, Projections Support. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/crs.html>
7. datos.gob.es, "Evolución de la superficie municipal en el Principado de Asturias": publisher Principado de Asturias, terms of use CC BY 4.0. <https://datos.gob.es/es/catalogo/a03002951-evolucion-superficie-municipal-asturias>
