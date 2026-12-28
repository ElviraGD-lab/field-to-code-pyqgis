---
title: "Roads and fire stations"
---

## Where we left off

Version 0.2 of the tool is ready: one Processing algorithm calculates the distance from each residential building to the nearest overhead line, assigns the band, writes a run report and works in QGIS 3.44 and 4.x. The rules that need no map live in the **core**, the module `linereach_core.py` in the tool folder `linereach`, and the core has tests.

The first half of the LineReach question, how close the houses are to the lines, is answered. The second half is how far away help is. To calculate the time we need three things: where the firefighters set out from, which roads they drive along, and at what speed. Today we gather all three.

Files of the lesson. There are five new names:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena/data/fire_stations.csv` | **fire stations table** | new file: the fire stations of Asturias, their service, duty hours, coordinates and the source of each row |
| layer `fire_stations` | **fire stations layer** | the points of the stations in the QGIS project, read straight from the fire stations table |
| `linereach/config/road_speeds.csv` | **speeds file** | settings file: the speed for each road class and its source; it has been there from the start, and today the core starts reading it |
| `linereach_lena/scripts/08_01_roads.py` | **roads script** | new script: the roads around Lena with the speed and minutes of every segment |
| layer `roads` in `output/roads.gpkg` | **roads layer** | new layer: road segments in the 20 km zone, each with its class, speed and minutes |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The distance to the lines has been calculated for all 4183 residential buildings of Lena. Now the travel time begins: first the stations and the roads, then the shortest path by road from the nearest station, then the path from the road to the house itself, and a check of the time with an independent routing service. When every building has a time, the first result of the tool, buildings with distance, band, dwellings and time, will be complete.

Today we gather the raw material for the time calculation. The code is of two kinds: the speed rule goes into the core (plain Python, with tests), while the fire stations table and the roads layer belong to the QGIS layer.

## Preparation

We are going to edit the core. Python in QGIS remembers a module it has loaded once, and does not reread it by itself. If the core has already been loaded in the open QGIS, QGIS will have to be restarted after the core is edited; we will say exactly where when we get there.

We open the project `linereach_lena.qgz` and the Python console. The lesson needs two layers, the boundary of Lena `boundary` and the 20 km zone around it `zone_20km`, and the OpenStreetMap extract file. We check that everything is in place:

```python
project = QgsProject.instance()
```

```python
[name for name in ["boundary", "zone_20km"] if not project.mapLayersByName(name)]
```

```
[]
```

An empty list: both layers are in the project. If the answer contains a name, that layer was at some point removed from the project. The layer itself is in the file `output/boundary.gpkg`, where the zones script saved it, and it can be added again, as we added saved layers at the end of scripts:

```python
for name in ["boundary", "zone_20km"]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/boundary.gpkg|layername={name}", name, "ogr"))

```

After the last line of the loop we press **Enter** once more in the console, on an empty line. If there is no file `boundary.gpkg`, we first run the zones script `04_04_zones.py`.

The script will take the roads straight from the extract file; no OpenStreetMap layer is needed in the project for that. Only the file itself is needed:

```python
(Path(project.homePath()) / "data" / "asturias-latest.osm.pbf").exists()
```

```
True
```

If `False`, we download the Asturias extract from the Geofabrik site into the folder `linereach_lena/data`, as for the OpenStreetMap lines script [3].

## What we want to know

Where the firefighters can set out from to reach the houses of Lena, and how many minutes each road segment around Lena takes.

The picture of the lesson:

```
fire_stations.csv  (our table: 21 stations, each row with its source)
        |
        |  QgsVectorLayer(..., "delimitedtext"): a point layer straight from the table
        v
fire_stations layer  ->  which stations may serve Lena: the responsible service, within 20 km
                                                               |
road_speeds.csv  ->  core.read_speeds()  ->  core.road_speed(class, maxspeed tag)
                                                               |
asturias-latest.osm.pbf, layer lines  ->  roads with a speed class, clipped to zone_20km
                                                               |
                                                               v
                     roads layer: every segment with speed_kmh and minutes
```

The diagram reads from top to bottom. At the top is our fire stations table: 21 rows, each with a source. QGIS reads it as a points layer without any conversion. From the fire stations layer we decide which stations can go to Lena: only stations of the service responsible for the municipality, and only within 20 km. In the middle is the speed rule. The core reads the speeds file and, for each road segment, chooses the speed by its class, or by the speed limit sign if that is stricter. At the bottom are the roads from the OpenStreetMap extract: we take only the classes that have a speed, and clip them to the 20 km zone. The result is the roads layer, in which each segment has its speed and minutes recorded.

Step by step:

1. **The fire stations table.** A CSV file and a layer made from it.
2. **Which stations count for Lena.** The responsible service and the 20 km margin.
3. **Speed from a file.** `read_speeds` and `road_speed` in the core, the speeds dictionary removed, tests.
4. **The roads layer.** A script: roads, and the speed and minutes of every segment.

The new skill of the lesson is making a layer from a table with coordinates, and moving a rule from the code into a settings file so that the rule keeps a single source.

The check of the lesson: 21 stations in the layer, three SEPA stations within 20 km for Lena; the 12 core tests pass; the minutes of a long segment, recalculated by hand, match those recorded in the layer.

## Data for this lesson

| Data | Source | What we take |
|---|---|---|
| SEPA fire stations: location and hours | the pages of the 19 stations on the 112 Asturias site, accessed 13.12.2026 [1] | name, "where" and duty hours |
| Addresses of the stations in western Asturias | a call for tenders for cleaning the stations, TED, 2021 [2] | the street or village where the station stands |
| Station points, village points, roads | the OpenStreetMap extract for Asturias, Geofabrik, data up to 13.12.2026 [3] | station buildings, villages, lines with the tag `highway` |
| Speeds by road class | the speeds file `config/road_speeds.csv`, limits for lorries under the Reglamento General de Circulación [4, 16] | 16 road classes |

Data at the start of the calculation:

| Layer or file | Where | What it holds |
|---|---|---|
| `boundary` | `output/boundary.gpkg` | the boundary of Lena, EPSG:25830 |
| `zone_20km` | `output/boundary.gpkg` | the boundary of Lena with a 20 km margin, EPSG:25830 |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | the OpenStreetMap extract for the whole of Asturias, EPSG:4326 |
| `road_speeds.csv` | `linereach/config` | 16 road classes with speed and source |
| `fire_stations.csv` | `linereach_lena/data` | we create it now |

## Building block 1. The fire stations table

**What we need to know about a station.** For travel time we need four things about each station. Where it stands: a point. Which service runs it: that decides whether it will go to our municipality. When it is staffed: round the clock or by day; at night only a round-the-clock station goes out. And where we got all this from: without a source a row is worth nothing.

**Where the data come from.** In Asturias one service, SEPA, Servicio de Emergencias del Principado de Asturias, has nineteen fire stations. Each has its own page on the 112 Asturias site, with words saying where it stands and its duty hours [1]. Fifteen are staffed round the clock, four by day and evening: Caso, Grandas de Salime, Ibias and Somiedo. These pages have no coordinates. So we took the point of each station from OpenStreetMap: a building with the fire station tag, labelled with the name of the station or standing where the page describes it [3]. Fifteen SEPA stations were found in OpenStreetMap. How to find a station on openstreetmap.org ourselves, we show below.

Four stations are not in OpenStreetMap: Cangas del Narcea, Somiedo, Tineo and Valdés. Their addresses are in a call for tenders for cleaning the stations of western Asturias [2]: the Cangas del Narcea station stands in the village of Tebongo, Somiedo on the Plaza del Mercado in Pola de Somiedo, Tineo on calle El Pascón in Tineo, Valdés on Avenida Argentina in Luarca. For these we took the point of the village itself from OpenStreetMap and recorded in the table that it is the point of the village, not of the building. How far the point of the village is from the station itself we have not measured: it may be hundreds of metres. For a calculation of time by road this is not much, but we keep it in mind.

Oviedo and Gijón have their own municipal fire services, which are not part of SEPA. Both stations are in OpenStreetMap [3]. The Gijón city site says "Abierto 24 horas", gives the address Ctra. Carbonera (As-246), 96, and the coordinates 43.515687, -5.679437 [13]. The Oviedo city site has an address, Edificio de Seguridad Ciudadana, C/ Camino de Rubín, 39, but no duty hours [14]. So for Gijón we write `24 h`, and for Oviedo `unknown`: that the service of a large city is staffed round the clock is very likely, but we have no source. Lena does not need these two stations, but for the calculation over all the municipalities of Asturias the gap for Oviedo will have to be closed.

**The table.** Each row is one station. The columns:

| Column | What it holds |
|---|---|
| `name` | the name of the station, as on the service's site |
| `service` | the service: `SEPA`, `Oviedo` or `Gijón` |
| `hours` | duty hours: `24 h`, a span such as `11:20-22:00`, or `unknown` |
| `lon`, `lat` | longitude and latitude of the point, degrees, EPSG:4326 |
| `location` | `station`: the point of the station building; `village`: the point of the village where the station stands |
| `location_source` | where the point comes from: an OpenStreetMap object, for example `OSM way/266118324` |
| `hours_source` | where the hours come from |

A number of the form `way/266118324` is the address of an object in OpenStreetMap: `way` is an outline (a building), `node` a point. With it the object can be opened on the openstreetmap.org site: `https://www.openstreetmap.org/way/266118324` is the building of the Mieres station.

**How to find a station and its point ourselves.** This is how every row of the table is put together. We show it on the Mieres station:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | browser, the openstreetmap.org site | in the search box at the top left type the name of the station, `Parque de Bomberos de Mieres`, and press **Enter** | on the left a list **Search Results**; the first line starts with the words `Fire Station`, followed by the name and address; the map shows the station building with a red marker |
| 2 | the browser address bar | read the end of the address | `#map=19/43.237773/-5.778956`: the map zoom, then the latitude and longitude of the centre of the object found |
| 3 | the list of results | click the line `Fire Station …` | on the left the heading `Way: Parque de Bomberos de Mieres (266118324)`: the object type and its number |

The latitude and longitude in the address bar are the centre of the object found: for Mieres, 43.237773 and -5.778956. These are the values that can go into a table of our own. In our table Mieres has 43.237776 and -5.778977: the centre of the outline of the same building according to the data of the extract [3]. The difference is 0.000003° in latitude and 0.000021° in longitude. A degree of latitude is about 111 km, and a degree of longitude at the latitude of Asturias about 81 km, so the points are about 0.3 m and 1.7 m apart: less than two metres. For time by road such a difference means nothing. In the table the longitude comes first (column `lon`) and the latitude second (`lat`), while in the browser address it is the other way round: latitude first. This is a common mistake, so when writing a row we check that the longitude in Asturias is negative, about -5…-7, and the latitude about 43.

```{figure} ../images/ch08-01-osm-search.png
:alt: The openstreetmap.org site after clicking the search result `Parque de Bomberos de Mieres`: on the left the heading `Way: Parque de Bomberos de Mieres (266118324)` and the tags of the object (`amenity`, `fire_station`), on the right the station building highlighted on the map. © OpenStreetMap contributors
:width: 80%

The openstreetmap.org site after clicking the search result `Parque de Bomberos de Mieres`: on the left the heading `Way: Parque de Bomberos de Mieres (266118324)` and the tags of the object (`amenity`, `fire_station`), on the right the station building highlighted on the map. © OpenStreetMap contributors.
```

The duty hours come from the station's page on the service's site, and for the municipal services from the city's page. The source of the hours goes in the column `hours_source`.

**How to write the table.** A CSV is plain text: the first line holds the column names separated by commas, then one line per station, with the values in the same order, also separated by commas. There is no space after a comma. The decimal part of a number is separated by a point. If a value needs a comma, it is put in quotes; we simply manage without commas in the names. An empty value is two commas in a row; we have no empty values, and what is unknown we write as the word `unknown`.

Below is our table for Asturias. These are our data, gathered from our sources. For another territory they are not copied: each row is written in the same way, from its own sources, and each row keeps its source.

We create the file in VS Code:

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | VS Code, the **File** menu | **Open Folder…** → the workspace `linereach_lena` → **Open** | on the left, in Explorer, the folder `linereach_lena` with the folders `data`, `output`, `scripts` |
| 2 | Explorer | right-click the folder `data` → **New File…**, type the name `fire_stations.csv`, **Enter** | the file `fire_stations.csv` has appeared in the folder `data`, and its empty tab has opened on the right |
| 3 | the tab `fire_stations.csv` | paste the text of the table below (**Cmd+V** on macOS, **Ctrl+V** on Windows and Linux) or write our own rows | 22 lines: the header and 21 stations |
| 4 | VS Code | save: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux | the tab has no white dot for unsaved changes |

```{figure} ../images/ch08-01-stations-csv.png
:alt: VS Code: on the left, Explorer with the workspace `linereach_lena`; on the right, the tab `fire_stations.csv` with the path `data > fire_stations.csv` and the first lines of the table
:width: 80%

VS Code: on the left, Explorer with the workspace `linereach_lena`; on the right, the tab `fire_stations.csv` with the path `data > fire_stations.csv` and the first lines of the table.
```

The text of the table:

```
name,service,hours,lon,lat,location,location_source,hours_source
Avilés,SEPA,24 h,-5.914101,43.549159,station,OSM way/1106127661,112asturias.es parques-bomberos 2026-12-13
Barres (Castropol),SEPA,24 h,-6.987757,43.531285,station,OSM way/1069439870,112asturias.es parques-bomberos 2026-12-13
Cangas del Narcea,SEPA,24 h,-6.502405,43.238754,village,OSM node/989067324 (Tebongo),112asturias.es parques-bomberos 2026-12-13
Cangas de Onís,SEPA,24 h,-5.113189,43.350068,station,OSM node/2435847295,112asturias.es parques-bomberos 2026-12-13
Caso,SEPA,11:20-22:00,-5.384440,43.192385,station,OSM way/1243857204,112asturias.es parques-bomberos 2026-12-13
Grado,SEPA,24 h,-6.068092,43.385309,station,OSM way/296109476,112asturias.es parques-bomberos 2026-12-13
Grandas de Salime,SEPA,11:00-22:00,-6.877297,43.225744,station,OSM way/1529767926,112asturias.es parques-bomberos 2026-12-13
Ibias,SEPA,11:00-22:00,-6.884484,43.027109,station,OSM way/82000394,112asturias.es parques-bomberos 2026-12-13
La Morgal (Llanera),SEPA,24 h,-5.833368,43.435903,station,OSM node/472396838,112asturias.es parques-bomberos 2026-12-13
Llanes,SEPA,24 h,-4.759629,43.406897,station,OSM node/491464718,112asturias.es parques-bomberos 2026-12-13
Mieres,SEPA,24 h,-5.778977,43.237776,station,OSM way/266118324,112asturias.es parques-bomberos 2026-12-13
Piloña,SEPA,24 h,-5.325870,43.350415,station,OSM way/217316360,112asturias.es parques-bomberos 2026-12-13
Pravia,SEPA,24 h,-6.105482,43.488346,station,OSM way/441941319,112asturias.es parques-bomberos 2026-12-13
Proaza,SEPA,24 h,-6.013332,43.251969,station,OSM way/449768717,112asturias.es parques-bomberos 2026-12-13
San Martín del Rey Aurelio,SEPA,24 h,-5.628603,43.286530,station,OSM way/425692128,112asturias.es parques-bomberos 2026-12-13
Somiedo,SEPA,11:20-22:00,-6.257251,43.093150,village,OSM node/128529689 (Pola de Somiedo),112asturias.es parques-bomberos 2026-12-13
Tineo,SEPA,24 h,-6.416546,43.333974,village,OSM node/123743719 (Tineo),112asturias.es parques-bomberos 2026-12-13
Valdés,SEPA,24 h,-6.535741,43.543900,village,OSM node/101422863 (Luarca),112asturias.es parques-bomberos 2026-12-13
Villaviciosa,SEPA,24 h,-5.436773,43.485138,station,OSM way/425016689,112asturias.es parques-bomberos 2026-12-13
Oviedo,Oviedo,unknown,-5.823691,43.371481,station,OSM node/493427699,oviedo.es bomberos 2026-12-26 no hours
Gijón,Gijón,24 h,-5.679545,43.515340,station,OSM way/416149144,gijon.es directorio parque-de-bomberos 2026-12-26
```

The point of each row is the OpenStreetMap object whose number is recorded in the row. For a building (`way`) the point is the centre of its outline.

**A layer from the table.** QGIS can read a table with coordinates as a points layer. This is done by the **provider** `delimitedtext`, the part of QGIS that understands text tables with a delimiter [5]. The provider needs the address of the file and a few settings. We open the Python console in QGIS.

```python
project = QgsProject.instance()
```

```python
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
```

```python
stations_file.exists(), len(stations_file.read_text(encoding="utf-8").splitlines())
```

```
(True, 22)
```

The file is in place, and it has 22 lines: the header and 21 stations.

The provider `delimitedtext` asks for the address of the file not as a path but as a **URL**, in the form in which addresses are written in a browser. The method `as_uri()` turns a path into a URL [6]:

```python
stations_file.as_uri()[:8]
```

```
'file:///'
```

The URL of a file on our own computer starts with `file://`, followed by the full path, with its own slash. If the path contains spaces or accented letters, `as_uri()` writes them the way a URL requires.

After the address, following a `?` sign, come the settings, separated by `&`:

```python
uri = f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326"
```

| Setting | What it means |
|---|---|
| `delimiter=,` | the columns are separated by a comma |
| `xField=lon` | the X coordinate comes from the column `lon` |
| `yField=lat` | the Y coordinate comes from the column `lat` |
| `crs=EPSG:4326` | the coordinates are longitude and latitude in degrees |

```python
stations = QgsVectorLayer(uri, "fire_stations", "delimitedtext")
```

```python
stations.isValid(), stations.featureCount(), stations.crs().authid()
```

```
(True, 21, 'EPSG:4326')
```

The layer opened, it has 21 points, and the coordinate system is the one we gave. What fields did we get:

```python
[field.name() for field in stations.fields()]
```

```
['name', 'service', 'hours', 'lon', 'lat', 'location', 'location_source', 'hours_source']
```

The columns of the table have become fields of the layer under the same names. We count the stations by service:

```python
{service: sum(1 for station in stations.getFeatures() if station["service"] == service) for service in ["SEPA", "Oviedo", "Gijón"]}
```

```
{'SEPA': 19, 'Oviedo': 1, 'Gijón': 1}
```

`sum(1 for … if …)` is how many times the condition held: for each matching station we add one. Nineteen SEPA stations, one each for Oviedo and Gijón: as many as we wrote.

Which stations are not staffed round the clock:

```python
{station["name"]: station["hours"] for station in stations.getFeatures() if station["hours"] != "24 h"}
```

```
{'Caso': '11:20-22:00', 'Grandas de Salime': '11:00-22:00', 'Ibias': '11:00-22:00', 'Somiedo': '11:20-22:00', 'Oviedo': 'unknown'}
```

Four SEPA stations work by day and evening, as on their pages [1]. Oviedo also got into the answer: it has `unknown`, and that is not `24 h`. That is how it should be: we do not know that this station is staffed round the clock, and the code must not treat it as such.

```python
[station["name"] for station in stations.getFeatures() if station["location"] == "village"]
```

```
['Cangas del Narcea', 'Somiedo', 'Tineo', 'Valdés']
```

Four stations stand at the points of villages: the ones that are not in OpenStreetMap.

We compare one point with an independent source. The Gijón site gives the coordinates of the station: 43.515687, -5.679437 [13]. How far are they from our point from OpenStreetMap? To measure in metres, we transform both points into EPSG:25830:

```python
to_utm = QgsCoordinateTransform(stations.crs(), QgsCoordinateReferenceSystem("EPSG:25830"), project)
```

```python
gijon = next(station for station in stations.getFeatures() if station["name"] == "Gijón")
```

```python
gijon_page = QgsPointXY(-5.679437, 43.515687)
```

```python
round(QgsGeometry.fromPointXY(to_utm.transform(gijon.geometry().asPoint())).distance(QgsGeometry.fromPointXY(to_utm.transform(gijon_page))))
```

```
40
```

40 metres: the point from the city site stands on the grounds of the same station, just not at the centre of the building. We go through what is new:

- `QgsCoordinateTransform(…, QgsCoordinateReferenceSystem("EPSG:25830"), project)` transforms from the degrees of the fire stations layer into the metres of EPSG:25830;
- `next(station for station in … if …)` is the first station for which the condition holds: here, the only station named `Gijón`;
- `QgsPointXY(-5.679437, 43.515687)` is a point made of two numbers: first X, the longitude, then Y, the latitude;
- `to_utm.transform(…)` is the point in metres; `QgsGeometry.fromPointXY(…)` makes from the point a geometry, which has `distance`; `round(…)` rounds to the whole metre.

We add the layer to the project:

```python
project.addMapLayer(stations).name()
```

```
'fire_stations'
```

```{figure} ../images/ch08-01-stations-map.png
:alt: A QGIS map with the layer `fire_stations` over the boundary `boundary` and the zone `zone_20km`, at the scale of the whole of Asturias; the 21 station points can be seen. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

A QGIS map with the layer `fire_stations` over the boundary `boundary` and the zone `zone_20km`, at the scale of the whole of Asturias; the 21 station points can be seen. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

**In short:** a table with coordinates and a source in each row; the provider `delimitedtext` reads it as a points layer from the address `file:///…?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326`.

## Building block 2. Which stations count for Lena

**The service rule.** A fire in Lena is fought by the service responsible for Lena. SEPA covers 76 of the 78 municipalities of Asturias, all except Oviedo and Gijón, which have their own services [7, 8]. So for Lena only SEPA stations count, even if a station of another service stands closer. The same rule belongs in the LineReach assumptions, in A6: stations are taken only from the service responsible for the municipality [4]. Our assumptions file does not have these words yet: we add them at the end of the lesson. The tool's code has no words "Lena" or "SEPA": the service is a value in the table, and which service is responsible for the municipality is the user's decision; in the calculation that decision will be one settings line.

**The margin rule.** The nearest station may stand outside the boundary of the municipality, and the fastest road may also run outside. So stations and roads are taken with a margin around the municipality, 20 km by default [4]. The zone `zone_20km` is the boundary of Lena pushed out by 20 km. A station that stands no more than 20 km from the boundary of Lena falls inside this zone.

We calculate the distance from each station to the boundary of Lena. The boundary is in metres (EPSG:25830), the stations in degrees (EPSG:4326). We cannot measure between different systems: first we transform the station point into the system of the boundary.

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
lena = next(boundary.getFeatures()).geometry()
```

```python
to_utm = QgsCoordinateTransform(stations.crs(), boundary.crs(), project)
```

`QgsCoordinateTransform` transforms coordinates from one system into another: from the system of the fire stations layer into the system of the boundary. The boundary is in EPSG:25830 anyway, so the transformation is the same as for Gijón, but this way the code does not depend on which system the boundary is in.

```python
km = {station["name"]: round(lena.distance(QgsGeometry.fromPointXY(to_utm.transform(station.geometry().asPoint()))) / 1000, 1) for station in stations.getFeatures()}
```

The line is long; we take it apart from the inside out:

- `station.geometry().asPoint()` is the point of the station, longitude and latitude;
- `to_utm.transform(…)` is the same point in metres, EPSG:25830;
- `QgsGeometry.fromPointXY(…)` makes a geometry from the point, as for Gijón;
- `lena.distance(…)` is the shortest distance from this point to the boundary of Lena, in metres; for a point inside Lena it would be 0;
- `/ 1000` and `round(…, 1)` give kilometres with one decimal place;
- `{station["name"]: … for station in …}` is a dictionary: station name → kilometres.

Which stations, of any service, stand no more than 20 km from Lena:

```python
{name: distance for name, distance in km.items() if distance <= 20}
```

```
{'Mieres': 5.0, 'Proaza': 13.3, 'San Martín del Rey Aurelio': 16.2, 'Oviedo': 18.7}
```

Four stations. The Oviedo station is also within 20 km, but it is not SEPA. Now with the service rule. We put the responsible service into a variable: this is the line the user changes for another municipality.

```python
service = "SEPA"
```

```python
[station["name"] for station in stations.getFeatures() if station["service"] == service and km[station["name"]] <= 20]
```

```
['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
```

For Lena three SEPA stations count: Mieres, Proaza and San Martín del Rey Aurelio. All three are staffed round the clock, so at night the choice for Lena is the same as by day.

The distance here is in a straight line. By road it is always longer, so a station 22 km away in a straight line may turn out to be closer by road than one 18 km away in a straight line, if a fast road leads to it. The margin is there for exactly such a case. Which SEPA stations lie between 20 and 30 km:

```python
[station["name"] for station in stations.getFeatures() if station["service"] == service and 20 < km[station["name"]] <= 30]
```

```
['Caso', 'Grado', 'La Morgal (Llanera)', 'Somiedo']
```

Four stations. When the time by road has been calculated, we will recalculate it with a 30 km margin. If even one time changes, the 20 km margin was not enough [4].

**In short:** for a municipality, the stations of the responsible service within the margin count; we measure distance in one coordinate system, transforming the station point into the system of the boundary.

## Building block 3. Speed from a file

**Two places for one rule.** The speed of a fire engine on each road class is written in two places. In the speeds file `config/road_speeds.csv`, with a source for each row. And in the core, in the dictionary `road_speeds_kmh`, the same numbers once more. As long as they match, all is well. But if someone changes a speed in the file and forgets the dictionary, the tool will calculate with the old value, while the report and the file show the new one. We have already done this with the distance bands: the limits live only in the bands file, and the core reads them with the function `read_bands`. Now the same for the speeds.

We open the speeds file in VS Code (folder `linereach`, file `config/road_speeds.csv`):

```
road_class,speed_kmh,legal_type,source
motorway,90,autopista or autovía,RGC art. 48.1.a
motorway_link,90,autopista or autovía,RGC art. 48.1.a
trunk,90,autovía or conventional road: higher limit,RGC art. 48.1.a
trunk_link,90,autovía or conventional road: higher limit,RGC art. 48.1.a
primary,80,conventional road,RGC art. 48.1.a
primary_link,80,conventional road,RGC art. 48.1.a
secondary,80,conventional road,RGC art. 48.1.a
secondary_link,80,conventional road,RGC art. 48.1.a
tertiary,80,conventional road,RGC art. 48.1.a
tertiary_link,80,conventional road,RGC art. 48.1.a
unclassified,80,conventional road,RGC art. 48.1.a
road,80,unknown: conventional road assumed,RGC art. 48.1.a
residential,50,urban street: higher limit,RGC art. 50.1.c
track,30,unpaved road,RGC art. 48.1.f
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

Sixteen classes. `road_class` is the value of the `highway` tag in OpenStreetMap; `speed_kmh` is the speed; `legal_type` is the type of road it corresponds to under the traffic rules; `source` is the article of the rules, or "our choice". The speeds are the limits for lorries in the Reglamento General de Circulación, articles 48 and 50 [16]: the main fire engine, a tanker with a pump, is a lorry under the rules [4].

**The function `read_speeds`.** It is built like `read_bands`: it reads the file line by line, checks each line and stops with a clear message if a line breaks the rules. It returns a dictionary: road class → speed.

We open the core `linereach/linereach_core.py`. First, in the comment above the code, we replace the three lines about speeds:

```python
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

with these:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

Below, under the comment, are the line `# Settings` and the dictionary `road_speeds_kmh = { … }` of sixteen lines. We delete them entirely, from `# Settings` to the closing brace `}` inclusive. Two empty lines should remain between the comment and `@dataclass`.

Now we find the function `read_bands` and right after it, before `def band_for_distance`, we write two new functions:

```python
def read_speeds(path: Path) -> dict[str, float]:
    """Road speeds from config/road_speeds.csv, checked before use: road class -> km/h.

    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["road_class", "speed_kmh", "legal_type", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        speeds = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            road_class = row["road_class"].strip()
            speed = to_number(row["speed_kmh"], where)
            if road_class == "":
                raise ValueError(f"{where}: road_class is empty")
            if road_class in speeds:
                raise ValueError(f"{where}: the class {road_class} is already in the file")
            if speed is None or speed <= 0:
                raise ValueError(f"{where}: speed_kmh must be a number above 0")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            speeds[road_class] = speed
    if not speeds:
        raise ValueError(f"{path.name}: no speeds")
    return speeds


def road_speed(road_class: str, maxspeed_tag: str | None, speeds: dict[str, float]) -> float | None:
    """Speed of one road segment, km/h: the speed of its class, or its maxspeed tag if that is lower.

    None if the class has no speed in the settings. A maxspeed tag that is not
    a whole number of km/h (for example "ES:urban" or "none") is not used.
    """
    speed = speeds.get(road_class)
    if speed is None:
        return None
    if maxspeed_tag and maxspeed_tag.strip().isdigit():
        speed = min(speed, float(maxspeed_tag.strip()))
    return speed
```

We save the file.

**How `read_speeds` reads.** Almost everything here is familiar from `read_bands`:

| Line | What it does |
|---|---|
| `csv.DictReader(f)` | reads the CSV so that each line is a dictionary: column name → text |
| `reader.fieldnames != columns` | the first line of the file must be exactly this; otherwise the file is someone else's or damaged |
| `enumerate(reader, start=2)` | the line number in the file: the first line is the header, the data start on the second |
| `to_number(row["speed_kmh"], where)` | a core function: text → number, `None` for empty, a clear error for "not a number" |
| `road_class in speeds` | the class has already appeared: two lines with one class are an error, since otherwise it is unclear which speed is right |
| `speed is None or speed <= 0` | the speed is required and must be above zero: a length cannot be divided by a speed of zero |
| `row["source"].strip() == ""` | every speed must have a source |

The last check is our rule of scientific work, written into code: a line without a source will not get into the calculation, and the file will not be read at all.

**The rule `road_speed`.** In OpenStreetMap a road may have the tag `maxspeed`, a speed limit sign, in km/h [9]. If the sign is stricter than the limit for the class, the fire engine must by the rules go no faster than the sign. If the sign is looser (for example, a street has `70`, while the limit for the class `residential` is 50), the lorry is still bound by its own limit. So we take the smaller of the two: `min(speed, …)`.

The tag may also not be a number: `ES:urban` means "the urban limit in Spain", `none` means "no limit" [9]. We do not use such a tag and keep the speed of the class. This is checked by `isdigit()`: a text method that answers `True` only if all the characters are digits [10]. `strip()` before it removes spaces at the edges, in case they slipped into the tag.

**Tests.** We open `linereach/tests/test_core.py` and add two tests to the class `TestTableAndTime`, before the test `test_segment_minutes`:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 16)
        self.assertEqual(speeds["residential"], 50)

    def test_road_speed(self):
        speeds = {"primary": 80, "residential": 50}
        tags = [("residential", None), ("primary", "60"), ("residential", "70"), ("primary", "ES:urban"), ("footway", "30")]
        expected = [50, 60, 50, 80, None]
        self.assertEqual([core.road_speed(c, m, speeds) for c, m in tags], expected)
```

The expected answers come from the rule, by hand. The speeds file has 16 data lines, and `residential` has 50. A street with no sign: the speed of the class, 50. A `primary` road with a sign of 60: the smaller of 80 and 60, that is, 60. A street with a sign of 70: the smaller of 50 and 70, that is, 50. The sign `ES:urban` is not a number, so 80 remains. A `footway` is not in the settings: no speed, `None`, even with a sign of 30.

In the second test the speeds dictionary is small and written right in the test. This way the test checks only the rule `road_speed`, not the contents of the file: if a speed in the file changes tomorrow, this test should not fail.

We save and run the tests in the VS Code terminal, from the folder `linereach`, with the same command as before. The Python is the one inside QGIS; on our macOS computer it is `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`, and with another QGIS the path will be different:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_road_speed (test_core.TestTableAndTime.test_road_speed) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_speeds_file (test_core.TestTableAndTime.test_speeds_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.002s

OK
```

```{figure} ../images/ch08-01-tests-ok.png
:alt: The Terminal panel in VS Code: the command that runs the tests, twelve lines with `ok`, among them `test_road_speed` and `test_speeds_file`, and the result `Ran 12 tests` and `OK`
:width: 80%

The Terminal panel in VS Code: the command that runs the tests, twelve lines with `ok`, among them `test_road_speed` and `test_speeds_file`, and the result `Ran 12 tests` and `OK`.
```

Twelve tests, all `ok`. The time may differ on another computer.

**The core in QGIS.** If the core was already loaded in this QGIS session before the edits, we restart QGIS: Python remembers the old version of the module. If the core has not been loaded today yet, no restart is needed.

After a restart the console is empty: it remembers neither `project` nor `stations` nor any other names we set earlier. So we start with the project:

```python
project = QgsProject.instance()
```

If the layer `fire_stations` has disappeared from the Layers panel (the project was not saved before the restart), we add it again with the same console entries as in the first building block: `stations_file = …`, `uri = …`, `stations = …` and `project.addMapLayer(stations).name()`.

Now we load the core from the tool folder:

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
speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
```

```python
len(speeds), speeds["motorway"], speeds["residential"], speeds["track"]
```

```
(16, 90.0, 50.0, 30.0)
```

Sixteen classes. The speeds have become decimal numbers, `90.0`: they were read from text by the function `to_number`, which always gives a decimal number. For the time calculation this changes nothing.

```python
core.road_speed("primary", None, speeds), core.road_speed("primary", "60", speeds), core.road_speed("residential", "70", speeds)
```

```
(80.0, 60.0, 50.0)
```

```python
core.road_speed("primary", "ES:urban", speeds), core.road_speed("footway", "30", speeds)
```

```
(80.0, None)
```

The same answers as in the test. And the time on a segment: 1.2 km with a sign of 60 on a `primary` road.

```python
core.segment_minutes(1.2, core.road_speed("primary", "60", speeds))
```

```
1.2
```

1.2 km / 60 km/h × 60 = 1.2 minutes: at 60 km/h a kilometre takes exactly a minute. There is no longer a dictionary in the core:

```python
hasattr(core, "road_speeds_kmh")
```

```
False
```

`hasattr(object, "name")` asks whether an object has such a name. The core no longer has `road_speeds_kmh`.

**Who else used the dictionary.** The core check script `linereach_lena/scripts/check_core.py` took the speed from the dictionary. We open it in VS Code and find the line:

```python
speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
```

We replace it with two lines:

```python
speeds = core.read_speeds(project_folder.parent / "linereach" / "config" / "road_speeds.csv")
speed_kmh = speeds.get(road_class)                   # None if the class is not in the file
```

We save and run the script in the QGIS console editor (**Run Script**). The last line of output:

```
tertiary road, 2.4 km at 80.0 km/h -> 1.8 min
```

As before, 1.8 minutes, only now the speed comes from the file.

**In short:** the rule lives in one place; `read_speeds` reads and checks the speeds file, and `road_speed` takes the smaller of the speed of the class and the numeric `maxspeed` sign.

## Building block 4. The roads layer

**What we need from the roads.** For each road segment around Lena: the class, the speed and the time to drive it, in minutes. We take the roads from the same OpenStreetMap extract from which we took the power lines: the layer `lines` of the file `asturias-latest.osm.pbf`. It holds all the linear objects of Asturias: roads, paths, rivers, lines. A road is distinguished by the tag `highway`, which has a field of its own.

The steps of the script are the same as in the OpenStreetMap lines script: select by an expression, transform into EPSG:25830, clip to the zone, get the tags out of the field `other_tags`, save. Three things are new. We select not by one value but by all the classes in the speeds file. We get two tags: `maxspeed` for the speed, and `oneway` for one-way traffic. The direction of traffic will be needed when a path is built along the roads; today we only record it. And we calculate the speed and minutes of each segment with the rules of the core.

## Into the script file

We create the file `08_01_roads.py` in the folder `linereach_lena/scripts` and type:

```python
# Roads of OpenStreetMap inside the 20 km zone, with the speed and the minutes of every segment,
# saved to output/roads.gpkg as the layer roads.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_20km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
speeds_file = Path(project.homePath()).parent / "linereach" / "config" / "road_speeds.csv"
output_file = Path(project.homePath()) / "output" / "roads.gpkg"
zones = project.mapLayersByName("zone_20km")
speeds = core.read_speeds(speeds_file)   # road class -> km/h, from the settings file

# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_20km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_20km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
print(f"speeds: {len(speeds)} road classes from {speeds_file.name}")

# Select
classes = ", ".join(f"'{road_class}'" for road_class in speeds)   # 'motorway', 'motorway_link', ...
roads_asturias = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": f'"highway" IN ({classes})',   # only the classes that have a speed
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"roads of Asturias with a speed: {roads_asturias.featureCount()} features")
roads_utm = processing.run("native:reprojectlayer", {
    "INPUT": roads_asturias,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": roads_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_maxspeed = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "maxspeed",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['maxspeed']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
with_oneway = processing.run("native:fieldcalculator", {
    "INPUT": with_maxspeed,
    "FIELD_NAME": "oneway",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 10,
    "FORMULA": """hstore_to_map("other_tags")['oneway']""",   # direction, used when routes are built
    "OUTPUT": "memory:",
})["OUTPUT"]
new_fields = [("speed_kmh", 0, 6, 1), ("minutes", 0, 10, 4)]   # name, type, length, precision
layer = with_oneway
for name, field_type, length, precision in new_fields:
    layer = processing.run("native:fieldcalculator", {
        "INPUT": layer,
        "FIELD_NAME": name,
        "FIELD_TYPE": field_type,         # 0: decimal number
        "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision,
        "FORMULA": "NULL",                # empty for now, filled below
        "OUTPUT": "memory:",
    })["OUTPUT"]
roads = layer
roads.setName("roads")
positions = [roads.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in roads.getFeatures():
    speed = core.road_speed(feature["highway"], feature["maxspeed"], speeds)   # the class or a stricter sign
    length_km = feature.geometry().length() / 1000
    changes[feature.id()] = {positions[0]: speed, positions[1]: core.segment_minutes(length_km, speed)}
roads.dataProvider().changeAttributeValues(changes)

# Check the result
if roads.featureCount() == 0:
    raise ValueError("no road inside zone_20km")
no_speed = [f["osm_id"] for f in roads.getFeatures() if f["speed_kmh"] is None]
if no_speed:
    raise ValueError(f"roads without a speed: {no_speed[:5]}")
lowered = [f for f in roads.getFeatures() if f["speed_kmh"] < speeds[f["highway"]]]
total_km = sum(f.geometry().length() for f in roads.getFeatures()) / 1000
total_hours = sum(f["minutes"] for f in roads.getFeatures()) / 60
print(f"roads: {roads.featureCount()} segments, {roads.crs().authid()}, {total_km:.1f} km")
one_way = [f for f in roads.getFeatures() if f["oneway"] in ("yes", "-1")]   # -1: against the line direction
print(f"segments slower than their class because of maxspeed: {len(lowered)}")
print(f"one-way segments: {len(one_way)}, {sum(f.geometry().length() for f in one_way) / 1000:.1f} km")
print(f"time to drive every segment once: {total_hours:.1f} h")

# Save
processing.run("native:package", {
    "LAYERS": [roads],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {roads.name()}")

if project.mapLayersByName("roads"):
    print("the project already has the layer roads: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=roads", "roads", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer roads did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: roads, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

We save. We go through what was not in the lines script:

| Line | What it does |
|---|---|
| `", ".join(f"'{road_class}'" for road_class in speeds)` | glues texts into one: `", ".join(…)` puts a comma and a space between them; `for road_class in speeds` goes through the keys of the speeds dictionary, and `f"'{road_class}'"` puts each in single quotes; the result is `'motorway', 'motorway_link', …` |
| `f'"highway" IN ({classes})'` | a QGIS expression: the value of the field `highway` is one of those listed; this selects only the roads that have a speed |
| `hstore_to_map("other_tags")['oneway']` | the one-way tag from the field `other_tags`, in the same way as the `voltage` tag of the lines |
| `for name, field_type, length, precision in new_fields:` with `"FORMULA": "NULL"` | two empty fields, `speed_kmh` and `minutes`, in one loop, as in the distance script: `NULL` means "empty", and the values are written below in a single call to `changeAttributeValues`; `"FIELD_PRECISION"` is the number of decimal places |
| `for name, _, _, _ in new_fields` | of each group of four only the field name is needed; `_` is a name for a value we do not need |
| `core.road_speed(feature["highway"], feature["maxspeed"], speeds)` | the speed of the segment by the core rule: the class or the sign, whichever is stricter |
| `core.segment_minutes(length_km, speed)` | the minutes on the segment: length / speed × 60 |
| `f["speed_kmh"] < speeds[f["highway"]]` | the segments where a sign lowered the speed below the limit of the class |
| `f["oneway"] in ("yes", "-1")` | segments with an explicit one-way tag: `yes` in the direction of the line, `-1` against it [11] |
| `sum(f["minutes"] …) / 60` | the time it would take to drive each segment once, in hours: a rough measure of the size of the network |

The classes in the selection come from the speeds file. If a class is added to the file, the script starts taking it by itself; if a class is removed, its roads drop out. There is no separate list of classes in the code: once again the rule is in one place.

The check "every segment has a speed" cannot fail if everything is done right: we selected only the classes in the file. But if someone changes the selection and forgets about the speeds, the check stops the script instead of writing segments without a time.

## Running it

We open the script in the Python console editor and press **Run Script**. The extract of the whole of Asturias is large, so the calculation takes noticeably longer than for the earlier scripts.

```
speeds: 16 road classes from road_speeds.csv
roads of Asturias with a speed: 99040 features
roads: 22197 segments, EPSG:25830, 5574.3 km
segments slower than their class because of maxspeed: 1592
one-way segments: 4615, 535.7 km
time to drive every segment once: 138.9 h
saved: roads.gpkg, layer roads
added to the project: roads, 22197 features, EPSG:25830
```

In the whole of Asturias there are 99,040 road lines of those 16 classes. In the 20 km zone around Lena there are 22,197 segments with a total length of 5574.3 km. For 1592 segments the `maxspeed` sign is stricter than the limit of the class, and the speed is taken from the sign. With an explicit one-way tag: 4615 segments, 535.7 km. Driving each segment once would take 138.9 hours.

The word "explicit" matters. According to the OpenStreetMap wiki, a motorway (`highway=motorway`) and a roundabout (`junction=roundabout`) are one-way by definition, and for them the `oneway` tag is optional [11]. If such a segment has no tag, it is not among the 4615, and when a path is built along the roads it will count as two-way. We do not change the code for this; we record it as it is: one more permitted direction can only shorten a path, so the time can only come out shorter than the real one, and the lower bound of the time holds.

```{figure} ../images/ch08-01-roads-map.png
:alt: A QGIS map: the layer `roads` over `boundary` and `zone_20km`, at the scale of the whole zone; on the left, in Layers, `roads`, `fire_stations`, `zone_20km`, `boundary` can be seen. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

A QGIS map: the layer `roads` over `boundary` and `zone_20km`, at the scale of the whole zone; on the left, in Layers, `roads`, `fire_stations`, `zone_20km`, `boundary` can be seen. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Checking the result a second way

**Length by class.** We add up the length of the segments by road class and compare the sum with the length the script printed. If after a restart of QGIS the layer `roads` is not in the project, we add it from the file, as we added the boundary layers in the preparation: `project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/roads.gpkg|layername=roads", "roads", "ogr"))`.

```python
roads = project.mapLayersByName("roads")[0]
```

```python
roads.featureCount(), roads.crs().authid()
```

```
(22197, 'EPSG:25830')
```

```python
by_class = {}
```

```python
for road in roads.getFeatures():
    by_class[road["highway"]] = by_class.get(road["highway"], 0) + road.geometry().length() / 1000

```

After the last line of the loop we press **Enter** once more in the console, on an empty line: that is how the console understands that the loop has ended.

```python
sorted(((round(length, 1), road_class) for road_class, length in by_class.items()), reverse=True)[:5]
```

```
[(2189.0, 'track'), (1009.7, 'unclassified'), (697.4, 'residential'), (651.9, 'tertiary'), (393.5, 'service')]
```

```python
round(sum(by_class.values()), 1)
```

```
5574.3
```

The sum by class is 5574.3 km, as in the script. Around Lena there are more unpaved `track` roads than anything else: 2189 km, almost 40% of the whole length. For them we use 30 km/h, the limit for unpaved roads, although some of them are asphalted [4].

**What values the tags have.**

```python
sorted({road["maxspeed"] for road in roads.getFeatures() if road["maxspeed"]})
```

```
['10', '100', '120', '15', '20', '25', '30', '40', '5', '50', '60', '70', '80', '90']
```

Curly brackets without a colon make a set, which we already know: like a list, but each value appears in it once. This way we see which values of the tag occur at all, instead of repeating each one thousands of times. `sorted` turns the set into an ordered list. In the zone around Lena all the signs are numbers. There are no text signs such as `ES:urban` here, but elsewhere there may be, and the rule `road_speed` is ready for them. The sorting here is by text, so `'100'` comes before `'15'`: text is compared character by character, from left to right. The first character is the same in both, `1`; the second decides, and `0` comes before `5`.

```python
sorted({road["oneway"] for road in roads.getFeatures() if road["oneway"]})
```

```
['-1', 'no', 'reversible', 'yes']
```

```python
sum(1 for road in roads.getFeatures() if road["oneway"] == "reversible")
```

```
1
```

`reversible` is a road whose direction is changed according to a timetable [11]. There is one such segment; what to do with it, we will decide when we build a path along the roads.

**Minutes by hand.** We take the longest segment and recalculate its minutes.

```python
segment = max(roads.getFeatures(), key=lambda road: road.geometry().length())
```

`max(…, key=…)` picks the element with the largest value of what `key` calculates. `lambda road: road.geometry().length()` is a small function without a name: for a segment it returns its length.

```python
segment["highway"], segment["maxspeed"], segment["speed_kmh"], round(segment.geometry().length()), round(segment["minutes"], 2)
```

```
('secondary', None, 80.0, 15377, 11.53)
```

A `secondary` road, no sign, a speed of 80 km/h, a length of 15,377 m, 11.53 minutes in the layer. By hand: 15.377 km / 80 km/h × 60 = 11.53 minutes.

```python
round(segment.geometry().length() / 1000 / segment["speed_kmh"] * 60, 2)
```

```
11.53
```

It matches. We save the project: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux. The fire stations layer is saved in the project as a link to the fire stations table.

## Recording the fire stations table in the data register

The fire stations table is our own data and, like the downloaded data, it needs its entry in the register: what it is, where it comes from and on what conditions. We promised to choose its licence when the table existed. The source of the points has decided it: the points come from OpenStreetMap, and the condition is already written in the register, under D2: a database built from these data and given to others is licensed under the ODbL.

We open the tool folder `linereach` in VS Code, the file `docs/DATA.md`. In the first table, "Sources", we replace the whole D6 row.

Before:

```markdown
| D6 | Fire stations | stations and their operating hours | our own table | ours |
```

After:

```markdown
| D6 | Fire stations | stations, operating hours and responsible service | our own table, compiled from the list of stations published by SEPA (Servicio de Emergencias del Principado de Asturias) and from the municipal fire services of Oviedo and Gijón; the source and the date it was read are written in each row; the points are taken from OpenStreetMap | ours; as the points come from OpenStreetMap, the table is offered under ODbL 1.0 |
```

In the "Conditions" section, after the D2 line, we add:

```markdown
- **D6.** Our table; its points come from OpenStreetMap, so the table is given under the ODbL 1.0 with the attribution of D2. A row whose hours are `unknown` is not counted as a station staffed 24 h.
```

And in the "Downloads" table we replace the line `| D6 | not yet | | | |`:

```markdown
| D6 | `data/fire_stations.csv` in the workspace, 21 rows: the 19 stations of SEPA and the stations of the municipal services of Oviedo and Gijón | operating hours of SEPA read on 2026-12-13 from 112asturias.es (one page per station); Gijón read on 2026-12-26 from gijon.es ("Abierto 24 horas"); Oviedo: oviedo.es gives the address and no hours, written `unknown` | <date> | points from the Geofabrik extract of D2 (data up to 2026-12-13): the building of the station where OpenStreetMap has it (centre of its outline), otherwise the place node of the village whose address is given in TED notice 585083-2021 (Cangas del Narcea, Somiedo, Tineo, Valdés; column `location` = `village`); every point checked against the OpenStreetMap object named in its row; the point of Gijón lies 40 m from the coordinates on gijon.es |
```

Instead of `<date>` we write the day the table was put together. With a table for another territory, the services, dates and sources are that table's own. The version line under the title of the file: the number goes up by one and the date is today's; ours goes from `Version 0.7` to `Version 0.8`.

## Updating assumption A6

The two rules of the second building block are assumptions of the calculation, and their place is the assumptions file. We open `docs/ASSUMPTIONS.md`, section A6. The first two sentences of the first paragraph stay as they are. At its end, after the sentence `In a storm the real time is longer and some roads are closed.` and a space, we add two sentences:

```markdown
Only fire stations of the service responsible for the municipality are used; in Asturias these are the stations of SEPA and the municipal services of Oviedo and Gijón. Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened.
```

The first sentence is the service rule: only the stations of the service responsible for the municipality are used; in Asturias these are the stations of SEPA and of the municipal services of Oviedo and Gijón. The second is the margin rule: roads and stations are taken within 20 km, the result is recalculated with 30 km, and if any time changes the margin is widened. For another region we write its own services instead of those of Asturias. The words `no one-way rules yet` in that paragraph stay for now: we have only recorded the `oneway` tag, and no path along the roads has been built yet. The version line under the title of the file: the number goes up by one and the date is today's; ours goes from `Version 0.4` to `Version 0.5`.

We save both documents and record the work of the lesson in the history. In the VS Code terminal, in the tool folder `linereach`, first `git status` and `git diff`, then:

```
git add linereach_core.py tests/test_core.py docs/ASSUMPTIONS.md docs/DATA.md
git commit -m "Road speeds read from the settings file; road_speed rule and two tests"
git push
```

The fire stations table and the roads script lie in the workspace `linereach_lena`, not in the tool folder, so they are not part of this commit.

## Did you know

Asturias has not always had fifteen round-the-clock stations. On 1 March 2013 seven stations moved to round-the-clock duty: Pravia, Barres (Castropol), Tineo, Grado, Proaza, Villaviciosa and Piloña; after that, 15 of the 19 stations were staffed round the clock [12]. Among those seven is Proaza, one of the three stations that count for Lena today. Our table, gathered from the stations' pages in December 2026, gives the same 15 and 4 [1]. For travel time this means that at night, around the four day-duty stations, the nearest station is a different one, and the time to the houses there is longer.

## Programmer's secrets

**One source of truth.** A number written in two places will one day diverge. The speeds are now only in the speeds file; the core reads them, and the script takes the list of classes from them too.

**A source in every row of data.** The fire stations table is our own data. The columns `location_source` and `hours_source` let anyone check each row and find the one that is out of date.

**An honest "we don't know".** `unknown` in the hours of Oviedo is better than the guess `24 h`. A guess would hide in the calculation, while the code will see `unknown` and cannot quietly count it.

**The place for a decision is the data and the settings, not the code of the calculation.** The table holds the service of each station, and which service is responsible for the municipality is one settings line, `service = "SEPA"`. For another region the table and that line change, and the calculation stays the same.

**Test a rule on its own small dictionary.** In `test_road_speed` the speeds are written in the test itself. This way the test checks the rule, not the settings file, and will not fail if someone changes a speed in the file.

## New terms

| Term | What it means |
|---|---|
| provider `delimitedtext` | the part of QGIS that reads a text table with a delimiter as a layer; with `xField` and `yField`, as a points layer |
| file URL, `Path.as_uri()` | the address of a file in the form `file:///…`, like an address in a browser |
| `QgsGeometry.fromPointXY(point)` | a geometry made from a point: a geometry has `distance` and other measurements |
| `QgsPointXY(x, y)` | a point made of two numbers: X, then Y; for degrees, longitude, then latitude |
| responsible service | the service responsible for the municipality; only its stations go into the calculation |
| 20 km margin | stations and roads are taken with this margin around the municipality |
| `read_speeds` | a core function: reads and checks the speeds file, class → km/h |
| `road_speed` | a core function: the speed of a segment is the smaller of the speed of the class and the numeric `maxspeed` sign |
| tag `maxspeed` | a speed limit sign on a road in OpenStreetMap, in km/h or a text value |
| tag `oneway` | one-way traffic in OpenStreetMap: `yes`, `-1`, `no`, `reversible`; on motorways and roundabouts it is implied even without the tag |
| `text.isdigit()` | `True` if all the characters of the text are digits |
| `hasattr(object, "name")` | whether an object has such a name |
| `max(…, key=…)` | the largest element by the value that the function in `key` calculates |

## If something goes wrong

**`(False, 0, '')`** instead of `(True, 21, 'EPSG:4326')`: the fire stations layer did not open. Most often the address is wrong: it must start with `file:///`, so we write `stations_file.as_uri()`, not just the path. If the file is not saved in `linereach_lena/data`, `stations_file.exists()` answers `False`.

**Station names with accents look like `AvilÃ©s`**: the file was not saved in UTF-8. In VS Code the encoding can be seen in the status bar at the bottom of the window; click it → **Save with Encoding** → **UTF-8**.

**`AttributeError: module 'linereach_core' has no attribute 'read_speeds'`**: QGIS remembers the core as it was loaded before the edits. We restart QGIS. Or the core was not saved in the tool folder `linereach`.

**`AttributeError: module 'linereach_core' has no attribute 'road_speeds_kmh'`**: some script still takes the speed from the dictionary. We find the line with the word `road_speeds_kmh` and replace it with reading the speeds file, as in `check_core.py`.

**`ValueError: road_speeds.csv, line 5: source is empty`**: a line of the speeds file has no source. This is not an error in the code: the file did not pass the check. We add the source.

**The roads script was run a second time, but the layer in the project is the old one.** The layer `roads` in the file `roads.gpkg` is replaced by the new one, but the script does not touch the layer already added to the project, and writes `the project already has the layer roads: nothing to add`. To see the new result, we remove the layer `roads` from the project (right-click → **Remove Layer…**) and run the script again.

## Your data

**Another region.** We gather a fire stations table for that territory with the same columns, in VS Code, in the same way: the list of stations and the hours from the service's site, the point by a search on openstreetmap.org, a source in each row. If a station is not in OpenStreetMap, we take the point of the village and write `village`. We compare at least one point with an independent source, as we did for Gijón.

**Another service.** If the municipality is covered by another service, we put its name into the variable `service`: the stations are then selected by that value in the column `service`. We count which stations lie within 20 km, and which between 20 and 30 km.

**Other speeds.** If the traffic rules are different, we change the speeds and sources in the speeds file and run the tests: `test_speeds_file` checks the number of lines and the speed of `residential`, so we adjust it to the new file.

## Three questions to think about

1. Why does the Oviedo station not count for Lena, although it stands 18.7 km from its boundary?

:::{dropdown} Answer
Lena is covered by SEPA, while the Oviedo station belongs to the municipal service of Oviedo. Only the stations of the service responsible for the municipality go into the calculation.
:::

2. A street of class `residential` has a sign of `70`. What speed will `road_speed` take, and why?

:::{dropdown} Answer
50 km/h. The limit for the class is 50, the sign is looser, and a fire lorry is bound by its own limit. The rule takes the smaller of the two.
:::

3. Why remove the speeds dictionary from the core, if its numbers matched the file?

:::{dropdown} Answer
Two places for one rule will one day diverge: someone fixes the file, forgets the dictionary, and the tool calculates with the old speeds. Now the speeds are in one place, and each has a source.
:::

## Three exercises

1. How many road segments of class `track` are in the roads layer, and how many minutes do they have together?

:::{dropdown} Answer
```python
len([road for road in roads.getFeatures() if road["highway"] == "track"])
```

```
4170
```

```python
round(sum(road["minutes"] for road in roads.getFeatures() if road["highway"] == "track"), 1)
```

```
4384.8
```

4170 segments and 4384.8 minutes. We check by hand: the length of the class is 2189.0 km, which at 30 km/h is 2189.0 / 30 × 60 = 4378 minutes. The layer has 6.8 minutes more: on some unpaved roads the `maxspeed` sign is stricter than 30, and the speed there is lower. The sum cannot be less than 4378: the rule `road_speed` only ever lowers the speed.
:::

2. An unpaved `track` road 3 km long has a sign of `20`. What speed will `road_speed` take, and how many minutes will the segment take? Answer by the rule and check with the core functions.

:::{dropdown} Answer
The limit for the class `track` is 30 km/h, and the sign of 20 is stricter: we take 20 km/h. The time: 3 km / 20 km/h × 60 = 9 minutes. Without the sign it would be 3 / 30 × 60 = 6 minutes.

```python
core.road_speed("track", "20", speeds)
```

```
20.0
```

```python
core.segment_minutes(3.0, core.road_speed("track", "20", speeds))
```

```
9.0
```

If the console answers `NameError`, it does not remember `core` or `speeds`: repeat the console entries of the third building block, from `tool_folder = …` to `speeds = …`.
:::

3. At night only a station staffed round the clock goes out. How many SEPA stations can go out at night? First work it out from the answers of the lesson, then check with code on the fire stations layer.

:::{dropdown} Answer
SEPA has 19 stations, and four of them are staffed only by day and evening: Caso, Grandas de Salime, Ibias and Somiedo. That leaves 19 − 4 = 15.

```python
stations = project.mapLayersByName("fire_stations")[0]
```

```python
sum(1 for station in stations.getFeatures() if station["service"] == "SEPA" and station["hours"] == "24 h")
```

```
15
```

The same 15. The Oviedo station, with its `unknown`, would not get into this count even without the service condition: `unknown` is not `24 h`.
:::

## Notes and sources

1. 112 Asturias, SEPA fire stations: the list and the pages of the 19 stations, duty hours ("Su horario de atención es…"); accessed 13.12.2026. <https://www.112asturias.es/parques-bomberos>
2. TED, notice 585083-2021: Servicio de limpieza de las instalaciones de la Zona Occidente: the addresses of the stations of Valdés, Castropol, Grandas de Salime, Cangas del Narcea, Tineo, Somiedo, Ibias and others. <https://ted.europa.eu/en/notice/585083-2021/pdf>
3. OpenStreetMap, Geofabrik extract for Asturias `asturias-latest.osm.pbf`, data up to 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
4. LineReach, specification `docs/SPEC.md`, version 0.8, section 3 (input data, 20 km margin), and assumptions `docs/ASSUMPTIONS.md`, version 0.8, A6 (responsible service, recalculation with 30 km) and A7 (speeds are limits for lorries, RGC, articles 48 and 50). <https://github.com/ElviraGD-lab/linereach>
5. PyQGIS Developer Cookbook, Loading Layers: a layer from a text table, the provider `delimitedtext`, the address `file://…` with the settings `delimiter`, `xField`, `yField`; we checked the setting `crs` by running it. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/loadlayer.html>
6. Python 3.12, module `pathlib`: `Path.as_uri()`. <https://docs.python.org/3.12/library/pathlib.html>
7. Área de Bomberos del SEPA, "La organización en la lucha contra los incendios forestales en Asturias", Revista Foresta, 2018, no. 71, p. 32: the consortium of the Principado and 76 municipalities, all except Oviedo and Gijón, which have their own services. <https://www.forestales.net/revistas/articulos/287/completo/la_organizacion_en_la_lucha_contra_los_incendios_f.pdf>
8. elDiario.es, 13.04.2023, "Los Bomberos de Asturias retoman sus protestas…": Bomberos de Asturias cover 76 municipalities; Oviedo and Gijón have their own services. <https://www.eldiario.es/1_9a5cf4>
9. OpenStreetMap Wiki, Key:maxspeed: the value in km/h by default, text values such as `ES:urban` and `none`. <https://wiki.openstreetmap.org/wiki/Key:maxspeed>
10. Python 3.12, type `str`: `str.isdigit()`, `str.strip()`. <https://docs.python.org/3.12/library/stdtypes.html#str.isdigit>
11. OpenStreetMap Wiki, Key:oneway: the values `yes`, `no`, `-1` (against the direction of the line), `reversible`; for `highway=motorway` and `junction=roundabout` one-way traffic is implied by definition, and the tag is optional. <https://wiki.openstreetmap.org/wiki/Key:oneway>
12. Asturias Mundial, 28.02.2013, "Quince parques de bomberos de Asturias amplían la guardia a 24 horas": from Friday 1 March seven stations move to round-the-clock duty, making 15 of the 19 round-the-clock. <https://www.asturiasmundial.com/noticia/39387/quince-parques-bomberos-asturias-amplian-guardia-24-horas/>
13. Ayuntamiento de Gijón, Directorio, "Bomberos": "Abierto 24 horas", Ctra. Carbonera (As-246), 96, coordinates 43.515687, -5.679437; accessed 26.12.2026. <https://www.gijon.es/es/directorio/parque-de-bomberos>
14. Ayuntamiento de Oviedo, "Bomberos": Edificio de Seguridad Ciudadana, C/ Camino de Rubín, 39; no duty hours on the page; accessed 26.12.2026. <https://www.oviedo.es/vive/seguridad-ciudadana/bomberos>
15. The answers were obtained by us on 26.12.2026: the console and the scripts in QGIS 4.4.0 (macOS); the tests with Python 3.12.11 from QGIS 4.4.0 in the VS Code terminal; the search on openstreetmap.org on 26.12.2026. The cells added later were run in the same place on 27.12.2026.
16. Real Decreto 1428/2003, Reglamento General de Circulación, consolidated text: articles 48 (speed limits outside built-up areas, 48.1.a and 48.1.f) and 50 (urban streets and travesías). BOE-A-2003-23514. <https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514> (accessed 06.12.2026).
