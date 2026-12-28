---
title: "От дороги до дома и проверка времени"
---

## Где мы остановились

Граф дорог построен: 294 341 узел вокруг Lena, у каждого узла — время от ближайшей пожарной части днём и ночью. Для узлов Lena ближайшая часть — Mieres, середина списка времён — 17,2 минуты, до самого дальнего узла — 42,9 минуты. Один маршрут мы восстановили и пересчитали по слою дорог вручную: совпало до трёх секунд.

Но LineReach спрашивает не про узлы дорог, а про дома. Сегодня каждое жилое здание получит своё время, мы проверим, хватает ли запаса в 20 км, и сверим наше время с независимым сервисом маршрутов.

Файлы урока. Новых имён пять:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena/scripts/08_03_building_times.py` | **скрипт времени зданий** | новый скрипт: от файлов до времени каждого здания, с запасом, который задаётся одной строкой |
| слой `buildings_time_20km` в `output/buildings.gpkg` | **слой времени зданий** | жилые здания Lena с временем днём и ночью, ближайшей частью и точкой на дороге |
| слой `buildings_time_30km` | **слой с запасом 30 км** | то же с запасом 30 км, для проверки запаса |
| openrouteservice | **сервис маршрутов** | открытый сервис HeiGIT, который считает маршруты по OpenStreetMap; для нас — независимая проверка |
| `output/travel_time_check.csv` | **таблица проверки времени** | 30 пар «часть — здание»: наше время, время сервиса маршрутов и их отношение |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. После этого урока в первом результате инструмента есть всё, кроме класса срочности: у каждого жилого здания Lena есть расстояние до линии, интервал и число жилищ, а время доезда — у 4174 зданий из 4183. И проверка «Travel time» из правил проверки инструмента проведена и не провалена: наше время сравнивается с независимым сервисом маршрутов на 30 случайных парах.

Код урока — слой QGIS. Правило скорости по-прежнему приходит из ядра, а размер выборки, зерно случая и порог проверки — из файла проверок `config/checks.csv`.

В папке инструмента `linereach` сегодня меняются четыре файла: файл проверок `config/checks.csv`, правила проверки `CHECKS.md`, реестр данных `docs/DATA.md` и допущения `docs/ASSUMPTIONS.md`.

## Подготовка

Перезапускать QGIS не нужно. Откроем проект `linereach_lena.qgz` и консоль Python.

```python
project = QgsProject.instance()
```

Нужны три слоя: граница `boundary`, жилые здания с интервалами `buildings_bands` и приходы `parishes`:

```python
[name for name in ["boundary", "buildings_bands", "parishes"] if not project.mapLayersByName(name)]
```

```
[]
```

Пустой список: все на месте. Если какого-то слоя нет, добавим его из файла, где его сохранил скрипт:

```python
for name, file_name in [("boundary", "boundary.gpkg"), ("buildings_bands", "buildings.gpkg"), ("parishes", "parishes.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке.

Скрипт урока берёт правило скорости из ядра. Чтобы Python нашёл ядро, папка инструмента должна быть в списке мест, где он ищет модули. Добавим её так же, как перед скриптом дорог; если в этом сеансе QGIS она уже добавлена, повтор не мешает:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

Для проверки времени нужен ключ сервиса маршрутов — длинная строка, которую сервис выдаёт после бесплатной регистрации: один аккаунт и один бесплатный ключ на человека [9]. Ключ — личный пароль к сервису. Мы держим его в отдельном файле `linereach_lena/data/ors_api_key.txt`, в рабочей папке; в репозиторий он никогда не попадает.

Получим ключ и создадим файл:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | браузер | открыть account.heigit.org и на странице входа нажать **Go sign up now** | форма **Sign Up** |
| 2 | форма **Sign Up** | вписать имя, фамилию, почту и пароль и выбрать в списке **Pick your use cases**, для чего нужен сервис; прочитать условия сервиса [3] и отметить согласие с ними; пройти проверку **I’m not a robot** и нажать **Register**. Если сервис попросит подтвердить адрес почты, сделать это по его письму | аккаунт создан |
| 3 | страница аккаунта (Account Dashboard) | войти в аккаунт, если сервис не впустил сам. Ключ показан не целиком, со звёздочками в середине: скопировать его кнопкой копирования рядом с ключом, а не выделять строку со звёздочками [9] | полный ключ в буфере обмена |
| 4 | VS Code, меню **File** | **Open Folder…** → рабочая папка `linereach_lena` → **Open**; в Explorer правый щелчок по папке `data` → **New File…**, написать имя `ors_api_key.txt`, **Enter** | в папке `data` появился файл `ors_api_key.txt`, справа открылась его пустая вкладка |
| 5 | вкладка `ors_api_key.txt` | вставить ключ (**Cmd+V** на macOS, **Ctrl+V** на Windows и Linux) и сохранить (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) | в файле одна строка, без пробелов и кавычек; на вкладке нет белой точки несохранённых правок |

Проверим из консоли QGIS, что файл на месте:

```python
(Path(project.homePath()) / "data" / "ors_api_key.txt").exists()
```

```
True
```

Если `False`, файл лежит не в папке `data` рабочей папки или назван иначе. Найдём его в Explorer, перетащим в `data` и проверим имя.

Последнее: в файл проверок инструмента `linereach/config/checks.csv` допишем строку **зерна** для проверки времени. Откроем файл в VS Code, в конце добавим строку и сохраним:

```
travel_time,seed,20261226,number,our choice: the date on which the pairs are drawn; recorded and published before the draw
```

Зачем — разберём в кирпичике о проверке.

## Что мы хотим узнать

Сколько минут едет пожарная машина от ближайшей части до каждого жилого здания Lena; есть ли дома, к которым дороги нет; хватает ли запаса в 20 км; и не ошибается ли наше время на порядок по сравнению с независимым сервисом маршрутов.

Картина урока:

```
files: boundary, buildings, roads extract, fire stations, road speeds
        |
        |  zone = boundary + margin_m;  roads and stations inside the zone;  graph;  Dijkstra from each station
        v
time from the nearest station to every node of the graph
        |
        |  each building joined in a straight line to its nearest node  (spatial index)
        v
buildings_time_20km: minutes by day and by night for every building, or "no road reaches it"
        |                                        |
        |  margin_m = 30000: same times?         |  30 random pairs, openrouteservice
        v                                        v
     the margin is enough               ratio of our time to theirs
```

Схема читается сверху вниз. Вверху — файлы, из которых скрипт сам собирает всё: зону вокруг муниципалитета, дороги и части в ней, граф и время от ближайшей части до каждого узла. Потом каждое здание соединяется прямой линией с ближайшим узлом графа и получает его время. Если до этого узла от частей дороги нет, здание попадает в список «дорога не доходит». Внизу две проверки. Слева: тот же расчёт с запасом 30 км — если ни одно время не изменилось, запаса в 20 км хватает. Справа: 30 случайных пар «часть — здание» отправляем в сервис маршрутов и сравниваем его время с нашим.

По шагам:

1. **Дом и дорога.** Каждое здание — к ближайшему узлу графа, через пространственный индекс.
2. **Скрипт времени зданий.** Весь путь от файлов до слоя, запас — одной строкой.
3. **Дома без дороги.** Кто они и почему.
4. **Хватает ли запаса.** Тот же расчёт с запасом 30 км.
5. **Проверка сервисом маршрутов.** Правило записано до жеребьёвки; запрос к сервису из Python.

Новое умение урока — запрос к сервису в интернете прямо из Python и честная проверка по правилу, записанному заранее. Всё остальное собрано из того, что мы уже умеем.

Проверка урока: у всех 4183 зданий есть время или запись «дорога не доходит»; с запасом 30 км ни одно время не меняется; ни одно отношение нашего времени к времени сервиса не выходит за пределы от 1/10 до 10.

## Данные урока

| Данные | Откуда | Что берём |
|---|---|---|
| Жилые здания с интервалами | слой `buildings_bands` в `output/buildings.gpkg`, из кадастра [1] | 4183 здания: `localId`, `numberOfDwellings`, `band` |
| Дороги | выгрузка OpenStreetMap для Asturias, Geofabrik, данные до 13.12.2026 [2] | линии с тегом `highway` |
| Части | таблица частей `data/fire_stations.csv` | служба, часы, точка |
| Время сервиса маршрутов | openrouteservice, HeiGIT, профиль `driving-hgv`, запросы 26.12.2026 [3, 4] | время по дороге для 30 пар |

Данные в начале расчёта:

| Слой или файл | Где | Что в нём |
|---|---|---|
| `boundary` | `output/boundary.gpkg` | граница Lena, EPSG:25830 |
| `buildings_bands` | `output/buildings.gpkg` | 4183 жилых здания с расстоянием до линии и интервалом, EPSG:25830 |
| `parishes` | `output/parishes.gpkg` | 24 прихода Lena, поле названия `topo_ofi` |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | выгрузка OpenStreetMap |
| `fire_stations.csv` | `linereach_lena/data` | 21 часть |
| `road_speeds.csv`, `checks.csv` | `linereach/config` | скорости по классам дорог; размер выборки, зерно и порог проверок |

## Кирпичик 1. Дом и дорога

Дом стоит не на дороге. Чтобы дать ему время, его нужно соединить с дорожной сетью. Мы соединяем каждое здание прямой линией с **ближайшим узлом графа** — ближайшим концом или изгибом дороги — и берём время этого узла. Путь по прямой от дома до узла во время не входит: это ещё одна причина, по которой наше время — нижняя граница, как и записано в допущениях инструмента [5].

Точку здания берём ту же, что ставили для карты интервалов: точку на поверхности контура, `native:pointonsurface`, — она всегда внутри здания.

Как найти ближайший узел среди почти трёхсот тысяч? Перебирать все узлы для каждого из 4183 зданий долго. Для этого у нас уже есть инструмент — **пространственный индекс** `QgsSpatialIndex`: он раскладывает объекты по клеткам и на вопрос «кто ближе всего к этой точке» отвечает, не перебирая всех. Мы строили его для линий, когда искали ближайшую линию к каждому зданию. Теперь построим такой же для узлов графа: сделаем из узлов слой точек в памяти, у каждой точки поле `node` с номером узла, и индекс по этому слою.

Можно было бы привязывать дом не к узлу, а к ближайшей точке ближайшей дороги — так директор графа привязывает части. Но для этого директор вставляет каждую точку в граф: ищет её отрезок, делит его и добавляет новый узел. Для трёх частей это незаметно, для четырёх тысяч зданий — долго, а пространственный индекс строится один раз и отвечает сразу. Да и выигрыш невелик: узлы дорог стоят часто — на каждом конце и изгибе, — поэтому ближайший узел почти всегда рядом с ближайшей точкой дороги. Насколько рядом, скрипт посчитает сам: расстояние от здания до его узла он запишет в поле `access_m` и напечатает середину списка. Если это несколько метров, разница во времени — секунды, и узла достаточно.

**Коротко:** каждое здание соединяется прямой с ближайшим узлом графа, найденным пространственным индексом, и получает время этого узла.

## Кирпичик 2. Скрипт времени зданий

До сих пор у нас было два скрипта: скрипт дорог — дороги из выгрузки — и скрипт времени — время на каждом узле графа. Для проверки запаса нам нужно повторить весь расчёт с другой зоной — 30 км вместо 20. Если зона задаётся одной строкой, а дороги, части и граф скрипт собирает сам из файлов, повторить расчёт — значит поменять одно число. Так и устроим скрипт времени зданий: все шаги, которые мы уже делали по отдельности, в одном файле, а запас — в настройке `margin_m`.

Создадим в папке `linereach_lena/scripts` файл `08_03_building_times.py` и впишем:

```python
# Travel time from the nearest fire station to every residential building, by day and by night,
# for a zone of roads and stations margin_m around the municipality,
# saved to output/buildings.gpkg as the layer buildings_time_<margin in km>km.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers boundary and buildings_bands in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv);
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateTransform, QgsFeature, QgsGeometry, QgsProject, QgsSpatialIndex,
                       QgsVectorLayer)

import linereach_core as core

# Take the data
service = "SEPA"                         # the fire service responsible for the municipality
margin_m = 20000                         # roads and stations are taken up to this distance from the boundary
target_crs = "EPSG:25830"

project = QgsProject.instance()
home = Path(project.homePath())
osm_file = home / "data" / "asturias-latest.osm.pbf"
stations_file = home / "data" / "fire_stations.csv"
speeds_file = home.parent / "linereach" / "config" / "road_speeds.csv"
output_file = home / "output" / "buildings.gpkg"
output_name = f"buildings_time_{margin_m // 1000}km"
speeds = core.read_speeds(speeds_file)

# Check the input
layers = {}
for name in ["boundary", "buildings_bands", "parishes"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
boundary, buildings, parishes = layers["boundary"], layers["buildings_bands"], layers["parishes"]
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
stations = QgsVectorLayer(f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326",
                          "fire_stations", "delimitedtext")
if not stations.isValid():
    raise ValueError(f"the table {stations_file.name} did not open as a layer")

# Select: the zone, its roads with speeds, its stations
zone = processing.run("native:buffer", {
    "INPUT": boundary,
    "DISTANCE": margin_m,
    "SEGMENTS": 5,
    "OUTPUT": "memory:",
})["OUTPUT"]
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
classes = ", ".join(f"'{road_class}'" for road_class in speeds)   # 'motorway', 'motorway_link', ...
roads = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": f'"highway" IN ({classes})',
    "OUTPUT": "memory:",
})["OUTPUT"]
roads = processing.run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
roads = processing.run("native:clip", {"INPUT": roads, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
for name, tag in [("maxspeed", "maxspeed"), ("oneway", "oneway")]:
    roads = processing.run("native:fieldcalculator", {
        "INPUT": roads,
        "FIELD_NAME": name,
        "FIELD_TYPE": 2,                 # 2: text
        "FIELD_LENGTH": 20,
        "FORMULA": f"""hstore_to_map("other_tags")['{tag}']""",
        "OUTPUT": "memory:",
    })["OUTPUT"]
roads = processing.run("native:fieldcalculator", {
    "INPUT": roads,
    "FIELD_NAME": "speed_kmh",
    "FIELD_TYPE": 0,                     # 0: decimal number
    "FIELD_LENGTH": 6,
    "FIELD_PRECISION": 1,
    "FORMULA": "NULL",                   # filled below by the rule of the core
    "OUTPUT": "memory:",
})["OUTPUT"]
speed_position = roads.fields().indexOf("speed_kmh")
roads.dataProvider().changeAttributeValues(
    {road.id(): {speed_position: core.road_speed(road["highway"], road["maxspeed"], speeds)} for road in roads.getFeatures()})

municipality = next(boundary.getFeatures()).geometry()
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
chosen = {}                              # station name -> (point in metres, staffed 24 h?)
for station in stations.getFeatures():
    point = to_utm.transform(station.geometry().asPoint())
    if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
        chosen[station["name"]] = (point, station["hours"] == "24 h")
if not chosen:
    raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
names = list(chosen)
night_names = [name for name in names if chosen[name][1]]
print(f"zone {margin_m / 1000:.0f} km: {roads.featureCount()} road segments; stations by day {names}, by night {night_names}")

# Calculate: the graph, the time from each station to every node
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                  QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
director.addStrategy(QgsNetworkSpeedStrategy(speed_position, 0, 1000 / 3600))   # cost: seconds
builder = QgsGraphBuilder(roads.crs())
tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
graph = builder.graph()
seconds = {}                             # station name -> seconds to every node
for name, tied in zip(names, tied_points):
    tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
    seconds[name] = cost
print(f"graph: {graph.vertexCount()} nodes, {graph.edgeCount()} edges")


def nearest_station(node: int, station_names: list[str]) -> tuple[float | None, str | None]:
    """Minutes from the nearest of these stations to the node, and its name; (None, None) if no road leads there."""
    if not station_names:
        return None, None
    best = min((seconds[name][node], name) for name in station_names)
    if best[0] == float("inf"):
        return None, None
    return best[0] / 60, best[1]


# Calculate: every building joined to the nearest node of the graph in a straight line
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    feature = QgsFeature(nodes.fields())
    feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
    feature.setAttributes([node])
    node_features.append(feature)
nodes.dataProvider().addFeatures(node_features)
node_index = QgsSpatialIndex(nodes.getFeatures())

points = processing.run("native:pointonsurface", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
results = {}                             # localId -> (minutes day, station day, minutes night, station night, access m, road x, road y)
for building in points.getFeatures():
    point = building.geometry().asPoint()
    nearest_node = nodes.getFeature(node_index.nearestNeighbor(point, 1)[0])
    node = nearest_node["node"]
    road_point = nearest_node.geometry().asPoint()
    minutes_day, station_day = nearest_station(node, names)
    minutes_night, station_night = nearest_station(node, night_names)
    results[building["localId"]] = (minutes_day, station_day, minutes_night, station_night,
                                    point.distance(road_point), road_point.x(), road_point.y())

new_fields = [("minutes_day", 0, 8, 2), ("station_day", 2, 40, 0), ("minutes_night", 0, 8, 2), ("station_night", 2, 40, 0),
              ("access_m", 0, 8, 1), ("road_x", 0, 12, 2), ("road_y", 0, 12, 2)]   # name, type, length, precision
layer = buildings
for name, field_type, length, precision in new_fields:
    layer = processing.run("native:fieldcalculator", {
        "INPUT": layer,
        "FIELD_NAME": name,
        "FIELD_TYPE": field_type,         # 0: decimal number, 2: text
        "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision,
        "FORMULA": "NULL",                # empty for now, filled from results below
        "OUTPUT": "memory:",
    })["OUTPUT"]
buildings_time = layer
buildings_time.setName(output_name)
positions = [buildings_time.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in buildings_time.getFeatures():
    changes[feature.id()] = dict(zip(positions, results[feature["localId"]]))
buildings_time.dataProvider().changeAttributeValues(changes)

# Check the result
if len(results) != buildings.featureCount():
    raise ValueError(f"{len(results)} results for {buildings.featureCount()} buildings")
reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is not None]
not_reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is None]
minutes = sorted(f["minutes_day"] for f in reached)
print(f"{output_name}: {buildings_time.featureCount()} buildings, {len(reached)} with a travel time, {len(not_reached)} that no road from a station reaches")
print(f"by day: median {minutes[len(minutes) // 2]:.1f} min, longest {minutes[-1]:.1f} min; "
      f"stations {sorted({f['station_day'] for f in reached})}")
print(f"buildings whose night time differs from the day time: {sum(1 for f in reached if f['minutes_night'] != f['minutes_day'])}")
print(f"distance from the building to its node: median {sorted(f['access_m'] for f in buildings_time.getFeatures())[buildings_time.featureCount() // 2]:.1f} m")
for f in not_reached:                    # listed one by one, never dropped
    parish = [p["topo_ofi"] for p in parishes.getFeatures() if p.geometry().contains(f.geometry().pointOnSurface())]
    print(f"  not reached: parish {parish[0] if parish else 'none'}, band {f['band']}, "
          f"{f['numberOfDwellings']} dwellings, {f['access_m']:.0f} m from its node")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_time],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {output_name}")

if project.mapLayersByName(output_name):
    print(f"the project already has the layer {output_name}: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername={output_name}", output_name, "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer {output_name} did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: {output_name}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Сохраним. Скрипт длинный, но почти весь знаком — это шаги, которые мы уже делали:

| Часть скрипта | Откуда мы её знаем |
|---|---|
| зона: `native:buffer` от границы на `margin_m` | так строили зоны 1 км и 20 км вокруг Lena |
| дороги: отбор по классам, перевод в EPSG:25830, обрезка по зоне, теги `maxspeed` и `oneway`, скорость по правилу ядра | скрипт дорог, теперь внутри этого скрипта; два тега достаём одним циклом |
| части: служба и запас | таблица частей и скрипт времени |
| граф, привязка частей, `dijkstra` от каждой части, `nearest_station` | скрипт времени |
| новые поля, `changeAttributeValues`, `native:package` | скрипт расстояний до линий |

Новое — немногое:

| Строка | Что делает |
|---|---|
| `output_name = f"buildings_time_{margin_m // 1000}km"` | имя слоя зависит от запаса: `buildings_time_20km`, `buildings_time_30km`; `//` — деление нацело |
| `nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", ...)` | слой точек в памяти с полем `node`: целое число, номер узла графа |
| `node_index = QgsSpatialIndex(nodes.getFeatures())` | пространственный индекс по узлам |
| `node_index.nearestNeighbor(point, 1)[0]` | номер объекта слоя узлов, ближайшего к точке здания |
| `nodes.getFeature(...)["node"]` | по этому объекту — номер узла графа |
| `point.distance(road_point)` | расстояние по прямой от точки здания до его узла, поле `access_m` |
| `road_point.x(), road_point.y()` | координаты узла: точка на дороге, где здание соединено с сетью; понадобятся для проверки |
| `dict(zip(positions, results[...]))` | словарь «номер поля → значение»: `zip` раскладывает семь значений здания по семи номерам полей |
| `nearest_station(node, night_names)` при пустом списке | если ночью в зоне нет круглосуточных частей, ночное время пустое |
| `for f in not_reached:` … `print(f"  not reached: ...")` | дома без дороги не выбрасываются, а печатаются по одному: приход, интервал, жилища, расстояние до узла |
| `p.geometry().contains(f.geometry().pointOnSurface())` | приход, внутри которого лежит точка здания |

Чего нет в выводе: ни `localId`, ни координат зданий. Номера и точки остаются в слое на нашем компьютере; печать и всё, что публикуется, — только итоги.

Запустим (**Run Script**):

```
zone 20 km: 22197 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 294341 nodes, 579160 edges
buildings_time_20km: 4183 buildings, 4174 with a travel time, 9 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 11.0 m
  not reached: parish POLA, LA, band 5, 1 dwellings, 11 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 8 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 18 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 21 m from its node
  not reached: parish POLA, LA, band 5, 2 dwellings, 43 m from its node
  not reached: parish POLA, LA, band 5, 5 dwellings, 34 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 21 m from its node
  not reached: parish POLA, LA, band 5, 8 dwellings, 18 m from its node
  not reached: parish POLA, LA, band 5, 12 dwellings, 20 m from its node
saved: buildings.gpkg, layer buildings_time_20km
added to the project: buildings_time_20km, 4183 features, EPSG:25830
```

Скрипт сам собрал те же 22 197 отрезков дорог и тот же граф, что скрипт дорог и скрипт времени: это и проверка того, что шаги перенесены верно. Из 4183 жилых зданий время есть у 4174. Середина списка — 12,1 минуты, самое долгое — 27,6 минуты; ближайшая часть для всех — Mieres. Ночь не отличается от дня. Здание отстоит от своего узла в середине списка на 11 м: даже по жилой улице на 30 км/ч это около секунды езды, так что привязка к узлу время почти не меняет. И 9 зданий, к которым дорога от частей не доходит, — все в приходе La Pola, все в пятом интервале, дальше 100 м от линий.

```{figure} ../images/ch08-03-buildings-time.png
:alt: Карта QGIS: слой `buildings_time_20km` поверх границы `boundary`, масштаб всей Lena; в панели Layers виден слой `buildings_time_20km`. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Карта QGIS: слой `buildings_time_20km` поверх границы `boundary`, масштаб всей Lena; в панели Layers виден слой `buildings_time_20km`. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

**Коротко:** скрипт времени зданий собирает зону, дороги, части и граф сам и даёт каждому зданию время его ближайшего узла; дома без дороги печатаются по одному.

## Кирпичик 3. Дома без дороги

Девять зданий в La Pola, главном посёлке Lena, — и к ним нет дороги? В посёлке, где дороги на каждом шагу, это подозрительно. Посмотрим, к чему они привязаны. Скрипт оставил в консоли слой времени зданий `buildings_time` и слой дорог зоны `roads`:

```python
not_reached = [f for f in buildings_time.getFeatures() if f["minutes_day"] is None]
```

```python
sum(f["numberOfDwellings"] for f in not_reached)
```

```
32
```

В девяти зданиях 32 жилища. К скольким узлам они привязаны?

```python
len({(f["road_x"], f["road_y"]) for f in not_reached})
```

```
2
```

Множество пар координат узлов: все девять зданий привязаны всего к двум узлам. Что за дорога у первого из них?

```python
[(road["highway"], round(road.geometry().length(), 1)) for road in roads.getFeatures() if road.geometry().distance(QgsGeometry.fromPointXY(QgsPointXY(not_reached[0]["road_x"], not_reached[0]["road_y"]))) < 0.5]
```

```
[('residential', 8.7)]
```

Кусочек жилой улицы длиной 8,7 м. Второй узел, скорее всего, — другой его конец; это мы сейчас проверим. Почему от частей до него нет пути? Посмотрим, какие линии OpenStreetMap проходят через наши два узла, — всех классов, а не только тех, что попали в граф. Для этого сделаем из двух узлов слой точек в памяти, как делали слой узлов:

```python
ends = QgsVectorLayer(f"Point?crs={target_crs}", "ends", "memory")
```

```python
for x, y in {(f["road_x"], f["road_y"]) for f in not_reached}:
    end = QgsFeature()
    end.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
    added = ends.dataProvider().addFeature(end)

```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке. `addFeature` — добавить один объект; он отвечает `True`, и чтобы консоль не печатала это на каждом шаге, ответ сохраняем в `added`.

```python
ends.featureCount()
```

```
2
```

Вокруг каждого узла — круг в 1 м, а из выгрузки `osm` (скрипт оставил её в консоли: все линии Asturias, всех классов) отберём линии, которые с этими кругами пересекаются. Отбор по положению — `native:extractbylocation`, `PREDICATE` 0 — «пересекает»; слою в градусах и кругам в метрах QGIS сам приведёт системы координат:

```python
around = processing.run("native:buffer", {"INPUT": ends, "DISTANCE": 1, "SEGMENTS": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
touching = processing.run("native:extractbylocation", {"INPUT": osm, "PREDICATE": [0], "INTERSECT": around, "OUTPUT": "memory:"})["OUTPUT"]
```

Отбор идёт по всей выгрузке, несколько секунд.

```python
sorted((line["highway"], line["osm_id"]) for line in touching.getFeatures())
```

```
[('pedestrian', '95851636'), ('pedestrian', '95851644'), ('residential', '436447816')]
```

Три линии: сам кусочек жилой улицы и две пешеходные улицы, `highway=pedestrian` [6]. Жилая улица в списке одна — значит, второй узел стоит на том же кусочке, что и первый. Номер `osm_id` — номер линии в OpenStreetMap; по нему любую из них можно открыть на openstreetmap.org. А в нашем файле скоростей класса `pedestrian` нет — значит, пешеходных улиц нет в графе, и кусочек между ними остался островом. Девять зданий стоят у этой пешеходной зоны, и ближайший к ним узел — на острове.

Что это значит. Это не ошибка кода: код сделал ровно то, что велит файл скоростей. Это следствие нашего выбора классов дорог. В жизни пожарная машина в экстренном случае может въехать на пешеходную улицу, если она достаточно широкая, — а может и не въехать. Решать, добавлять ли пешеходные улицы со своей скоростью, — значит менять настройки инструмента, и такое решение записывается с датой до расчёта по всем муниципалитетам. Пока результат честный: 9 зданий, 32 жилища — в списке «дорога от частей не доходит», а не выброшены и не получили выдуманное время.

**Коротко:** все 9 домов без дороги стоят у пешеходной зоны La Pola: ближайший к ним кусок улицы соединён с сетью только пешеходными улицами, которых нет в файле скоростей.

## Кирпичик 4. Хватает ли запаса

Части и дороги мы берём в пределах 20 км от границы. Вдруг до какого-то дома быстрее доехать из части, которая стоит дальше 20 км, или по дороге, которая выходит за зону? Правило инструмента, записанное в допущении A6: пересчитать с запасом 30 км; если хоть одно время изменится, запаса не хватало [5].

В скрипте времени зданий запас — одна строка. Поменяем её:

```python
margin_m = 30000                         # roads and stations are taken up to this distance from the boundary
```

Сохраним и запустим (**Run Script**):

```
zone 30 km: 36075 road segments; stations by day ['Caso', 'Grado', 'La Morgal (Llanera)', 'Mieres', 'Proaza', 'San Martín del Rey Aurelio', 'Somiedo'], by night ['Grado', 'La Morgal (Llanera)', 'Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 478960 nodes, 944327 edges
buildings_time_30km: 4183 buildings, 4174 with a travel time, 9 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 11.0 m
```

Дальше идут те же девять строк `not reached`, что и с запасом 20 км, и строки о сохранении слоя `buildings_time_30km`.

С запасом 30 км в расчёте 36 075 отрезков дорог и семь частей днём: к трём прежним добавились Caso, Grado, La Morgal и Somiedo. Ночью — пять: Caso и Somiedo ночью закрыты. Но итоги те же. Сравним каждое здание:

```python
day_20 = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_20km")[0].getFeatures()}
```

```python
day_30 = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_30km")[0].getFeatures()}
```

```python
sum(1 for local_id in day_20 if day_20[local_id] != day_30[local_id])
```

```
0
```

Ни у одного из 4183 зданий время не изменилось. Запаса в 20 км для Lena хватает. Вернём в скрипте `margin_m = 20000` и сохраним: дальше работаем с запасом 20 км.

**Коротко:** запас задаётся одной строкой; с 30 км ни одно время не изменилось — 20 км достаточно.

## Кирпичик 5. Проверка сервисом маршрутов

**Что проверяем и зачем.** Наше время — результат наших правил: класс дороги, скорость, граф. Правило проверки «Travel time» из правил проверки инструмента: сравнить наше время с независимым сервисом маршрутов, openrouteservice, на 30 случайных парах «часть — здание»; провал, если хоть одна пара отличается больше чем в 10 раз — на порядок [5]. Сервис тоже работает на дорогах OpenStreetMap, поэтому проверяет наш граф, алгоритм и скорости, но не сами дороги; это сказано в правилах и говорится везде, где показан результат.

**Правило — до жеребьёвки.** Какие 30 пар взять? Если выбирать самим, можно невольно выбрать удобные. Поэтому пары выбирает случай: **генератор случайных чисел** с заданным **зерном**. Зерно — число, с которого генератор начинает; с тем же зерном он каждый раз даёт ту же последовательность, и любой может повторить жеребьёвку. Поэтому как именно тянуть пары, что отправлять в сервис и что считать провалом, мы запишем в правила проверки и опубликуем до жеребьёвки и до первого запроса к сервису. Зерно уже стоит в файле проверок: строку `travel_time,seed,20261226` мы дописали в подготовке.

**Что отправляем.** Условия сервиса запрещают передавать личные данные [3]. Дом — это чьё-то жильё, поэтому ни здания, ни его номера, ни его координат мы не отправляем. В каждом запросе две точки: часть и узел дороги, к которому привязано здание, — та самая точка, до которой мы и считаем время. Ответ сервиса по его условиям — под лицензией CC BY-SA 4.0, с подписью «© openrouteservice by HeiGIT | Data from OpenStreetMap» [3]. Профиль — `driving-hgv`, грузовой автомобиль: основная пожарная машина, автоцистерна с насосом, — грузовик. Так записано в допущении A7 инструмента, и скорости в файле скоростей — пределы для грузовиков [5]. Бесплатный план разрешает 2000 запросов маршрута в день и 40 в минуту [4]; мы шлём один запрос в две секунды.

**Записываем правило и публикуем.** В файл правил проверки `CHECKS.md` папки инструмента, в конец раздела `## Changes to these rules`, допишем запись:

```
- **26 December 2026.** Travel time: how the pairs are drawn and compared, fixed and published before the draw and before any request to openrouteservice. Population: the residential buildings of the municipality whose travel time the tool computed (buildings that no road reaches are listed separately and are not drawn). Each building is joined to the nearest road in a straight line (`docs/ASSUMPTIONS.md`, A6); its travel time is the time by road from the nearest station of the responsible service, by day, to that point on the road. The identifiers (`localId`) of the population are sorted, and 30 are drawn with `random.Random(seed).sample` in Python 3.12 (the Python of QGIS 4.4), seed 20261226 (`config/checks.csv`). For each pair one request is sent to openrouteservice Directions V2, profile `driving-hgv` (a fire engine is a lorry, assumption A7), from the point of the station to the point on the road where the building is joined; no building coordinate or identifier is sent (data register, D8). The ratio of the tool's time to the time of openrouteservice is computed for each pair. Failure, as fixed on 16 December 2026: any ratio above 10 or below 1/10. The ratios are reported as a distribution (minimum, median, maximum) together with the pairs on which openrouteservice returns no route. The first draw is made on Lena, the exploratory municipality, and its result is reported as exploratory. Limit, as stated on 4 December 2026: openrouteservice also uses OpenStreetMap roads, so the check tests the graph, the algorithm and the speeds, not the road data.
```

Разберём, что мы записали. Тянем из жилых зданий, у которых есть время; здания без дороги идут отдельным списком и в жеребьёвку не входят. Кадастровые номера сортируем и 30 тянем `random.Random(зерно).sample` с зерном 20261226. Для каждой пары — один запрос к сервису маршрутов, профиль `driving-hgv`, от точки части до точки на дороге, где присоединено здание; ни координат, ни номеров зданий не отправляем. Для каждой пары считаем отношение нашего времени к времени сервиса. Провал — любое отношение больше 10 или меньше 1/10, как записано 16 декабря. Отношения показываем распределением — наименьшее, середина, наибольшее — и называем пары, для которых сервис маршрута не дал. Первая жеребьёвка — на Lena, разведочном муниципалитете, и её результат так и называется: разведочный. И граница проверки: сервис тоже работает на дорогах OpenStreetMap, поэтому проверяет граф, алгоритм и скорости, но не сами дороги.

Две даты в записи, 16 и 4 декабря, отсылают к более ранним записям в правилах проверки LineReach [5]. 16 декабря записаны размеры выборок и пороги: у нас это строки `travel_time,pairs` и `travel_time,max_ratio` файла проверок. А 4 декабря проверку времени по формуле заменили сравнением с сервисом маршрутов и тогда же назвали границу этой проверки; в нашем `CHECKS.md` она стоит отдельной фразой под таблицей правил.

**Записываем сервис в реестр данных.** В записи есть и ссылка `data register, D8`. Условия сервиса мы обещали записать в реестр данных, когда дойдём до времени в пути, и записать их нужно до первого запроса. Откроем `docs/DATA.md` и добавим три строки. Номер у сервиса D8, как в реестре LineReach: D6 там, как и у нас, — таблица пожарных частей, а D7 занят переписью INE, до которой мы ещё не дошли.

В таблицу «Sources», после строки D6:

```
| D8 | openrouteservice, HeiGIT | travel times for the check "Travel time" | public API with a personal key | terms of use and request limits to be read and recorded before the first request |
```

В раздел «Attribution»:

```
- D8: as the terms of service ask: `© openrouteservice by HeiGIT | Data from OpenStreetMap`, linked to [openstreetmap.org/copyright](https://openstreetmap.org/copyright); the travel times received are licensed under CC BY-SA 4.0
```

В раздел «Conditions» — сами условия [3, 4]; вместо `2026-12-26` ставим день, когда прочитали их сами:

```
- **D8.** HeiGIT terms of service and plans, read on 2026-12-26 (account.heigit.org, "Terms of Service" and "Plans"). Free Standard plan: Directions V2 at most 2,000 requests a day and 40 a minute; requests are sent at most one every 2 seconds. The terms forbid transmitting personal data: no building, no building identifier and no building coordinate is sent. Each request carries two points only: the fire station and the point on the road where the building is joined to the road network, which is also the end point of the travel time computed by the tool. Results from openrouteservice are licensed under CC BY-SA 4.0; the travel times received are kept with that licence and attribution. HeiGIT advises against openrouteservice as the primary or sole source for emergency routing; it is used here only as an independent check of the tool, never as its input.
```

В столбце лицензии первой строки стоит не лицензия, а обязательство: прочитать и записать условия до первого запроса. Строка в «Conditions» его выполняет. Строка версии под заголовком файла: номер на единицу больше, дата сегодняшняя; у нас было `Version 0.8`, стало `Version 0.9`.

Сохраним все три файла (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и опубликуем их до жеребьёвки — командами, которые мы уже знаем:

```
git add config/checks.csv CHECKS.md docs/DATA.md
git commit -m "Travel time check: how the 30 pairs are drawn and compared, fixed before the draw; openrouteservice terms (D8)"
git push
```

Дата коммита на GitHub — свидетельство, что зерно и правило появились раньше жеребьёвки. Только после этого тянем пары.

Читаем настройки проверки из файла проверок. Файл — таблица CSV, читаем знакомым `csv.DictReader`:

```python
import csv, json, random, ssl, time, urllib.request
```

```python
import certifi
```

`json`, `random`, `ssl`, `time` и `urllib.request` входят в сам Python; `certifi` — в Python из QGIS. Что делает каждый, разберём там, где он понадобится.

```python
checks_file = Path(project.homePath()).parent / "linereach" / "config" / "checks.csv"
```

```python
settings = {(row["check"], row["parameter"]): row["value"] for row in csv.DictReader(open(checks_file, encoding="utf-8"))}
```

Словарь, где ключ — пара «проверка, параметр», а значение — текст из столбца `value`.

```python
pairs, seed, max_ratio = int(settings[("travel_time", "pairs")]), int(settings[("travel_time", "seed")]), float(settings[("travel_time", "max_ratio")])
```

```python
pairs, seed, max_ratio
```

```
(30, 20261226, 10.0)
```

30 пар, зерно 20261226, порог — в 10 раз.

**Жеребьёвка.**

```python
buildings_time = project.mapLayersByName("buildings_time_20km")[0]
```

```python
reached = {f["localId"]: f for f in buildings_time.getFeatures() if f["minutes_day"] is not None}
```

```python
drawn = random.Random(seed).sample(sorted(reached), pairs)
```

`random.Random(seed)` — генератор с нашим зерном; `.sample(список, 30)` — 30 разных элементов из списка, выбранных случаем. Список номеров сортируем, чтобы жеребьёвка не зависела от порядка, в котором слой отдаёт здания.

```python
len(reached), len(drawn)
```

```
(4174, 30)
```

Тянули из 4174 зданий со временем; 9 без дороги в жеребьёвку не входят, так записано в правиле.

**Точки для запроса.** Сервис ждёт долготу и широту в градусах. Точки частей — из таблицы частей; узлы зданий — в EPSG:25830, их переведём в градусы:

```python
stations = QgsVectorLayer(f"{(Path(project.homePath()) / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
station_points = {s["name"]: s.geometry().asPoint() for s in stations.getFeatures()}
```

```python
to_degrees = QgsCoordinateTransform(buildings_time.crs(), stations.crs(), project)
```

**Запрос к сервису.** Раньше мы просили данные у веб-службы, собирая адрес с параметрами, и QGIS сам открывал ответ как слой. Сервис маршрутов работает иначе: ему отправляют **запрос POST** — письмо, в котором есть адрес, заголовки и тело. Тело — точки маршрута в формате **JSON**, текстовой записи словарей и списков, почти такой же, как в Python. В заголовке `Authorization` — наш ключ. Ответ сервиса — тоже JSON.

```python
key = (Path(project.homePath()) / "data" / "ors_api_key.txt").read_text(encoding="utf-8").strip()
```

Ключ читаем из файла и нигде не печатаем. `strip()` убирает перевод строки в конце.

```python
url = "https://api.heigit.org/openrouteservice/v2/directions/driving-hgv"
```

Адрес сервиса маршрутов для профиля `driving-hgv`. Прежний адрес, api.openrouteservice.org, сервис больше не обслуживает [7].

```python
context = ssl.create_default_context(cafile=certifi.where())
```

Связь с сервисом защищённая (`https`). Чтобы Python поверил, что на том конце настоящий сервис, ему нужен список доверенных удостоверяющих центров. Его даёт `certifi`: `certifi.where()` — путь к файлу с этим списком. `ssl.create_default_context` собирает настройки защищённой связи, а параметр `cafile=` говорит ей взять список из этого файла. Без этой строки Python из QGIS на macOS может отказаться соединяться.

Теперь функция одного запроса. Вставляем её целиком и после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
def ors_minutes(start, end):
    """Minutes by road from start to end (points in degrees) according to openrouteservice, profile driving-hgv."""
    body = json.dumps({"coordinates": [[start.x(), start.y()], [end.x(), end.y()]]}).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={"Authorization": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, context=context, timeout=60) as response:
            answer = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            message = json.loads(error.read().decode("utf-8"))["error"]["message"]
        except (ValueError, KeyError, TypeError):
            message = error.reason       # no message in the usual place: the short name of the error
        print(f"  openrouteservice: HTTP {error.code}, {message}")
        return None
    return answer["routes"][0]["summary"]["duration"] / 60

```

| Строка | Что делает |
|---|---|
| `json.dumps({...})` | словарь Python → текст JSON: `{"coordinates": [[долгота, широта], [долгота, широта]]}` |
| `.encode("utf-8")` | текст → байты: по сети идут байты |
| `urllib.request.Request(url, data=body, headers={...})` | запрос: адрес, тело и заголовки; если есть тело, это POST |
| `"Content-Type": "application/json"` | заголовок «тело — JSON» |
| `urllib.request.urlopen(request, context=context, timeout=60)` | отправить и получить ответ; ждать не больше 60 секунд |
| `json.loads(response.read().decode("utf-8"))` | байты ответа → текст → словарь Python |
| `try:` … `except urllib.error.HTTPError as error:` | если сервис ответил ошибкой (например, «маршрута нет»), не останавливаться, а напечатать его сообщение и вернуть `None` |
| `json.loads(error.read().decode("utf-8"))["error"]["message"]` | ответ с ошибкой — тоже JSON: текст сообщения лежит в нём по ключам `error` и `message` |
| `except (ValueError, KeyError, TypeError):` … `message = error.reason` | если ответ устроен иначе (это не JSON или сообщение лежит не там), берём короткое название ошибки, которое прислал сервер, например `Forbidden` |
| `error.code` | номер ошибки, например 404 |
| `answer["routes"][0]["summary"]["duration"]` | в ответе: первый маршрут, его сводка, длительность в секундах |

`try` / `except` — «попробуй; а если случится такая-то ошибка, сделай вот это». Без него первая же пара без маршрута остановила бы всю проверку, и остальные пары остались бы без ответа. Внутри обработчика стоит ещё один `try`, поменьше. В скобках после его `except` названы сразу три вида ошибок, и любая из них значит одно: сообщения в привычном месте нет.

**Тридцать запросов.**

```python
rows = []
```

```python
for number, local_id in enumerate(drawn, start=1):
    building = reached[local_id]
    road_point = to_degrees.transform(QgsPointXY(building["road_x"], building["road_y"]))
    ors = ors_minutes(station_points[building["station_day"]], road_point)
    rows.append({"pair": number, "localId": local_id, "station": building["station_day"], "tool_min": round(building["minutes_day"], 2),
                 "ors_min": round(ors, 2) if ors else None, "ratio": round(building["minutes_day"] / ors, 3) if ors else None})
    time.sleep(2)

```

```
  openrouteservice: HTTP 404, Could not find routable point within a radius of 350.0 meters of specified coordinate 1: -5.8289994 43.1130091.
```

Для каждой пары: узел здания в градусах, запрос от его ближайшей части к узлу, строка таблицы с нашим временем, временем сервиса и их отношением. `time.sleep(2)` — подождать две секунды до следующего запроса. Вся проверка идёт немногим больше минуты.

Один ответ — ошибка 404: сервис не нашёл для грузового профиля дороги в пределах 350 м от точки номер 1 — от нашего узла (точки считаются с нуля: 0 — часть, 1 — узел). В сообщении сервиса координаты — это узел дороги, не дом. Значит, сервис считает эту дорогу непригодной для грузовика, а мы — пригодной.

```python
len(rows)
```

```
30
```

```python
[row["pair"] for row in rows if row["ratio"] is None]
```

```
[21]
```

Без ответа — пара 21. Остальные 29:

```python
ratios = sorted(row["ratio"] for row in rows if row["ratio"] is not None)
```

```python
ratios[0], ratios[len(ratios) // 2], ratios[-1]
```

```
(0.528, 0.715, 1.011)
```

Отношение нашего времени к времени сервиса — от 0,528 до 1,011, в середине 0,715: наше время обычно на 20–50 % короче.

```python
[row["pair"] for row in rows if row["ratio"] is not None and (row["ratio"] > max_ratio or row["ratio"] < 1 / max_ratio)]
```

```
[]
```

Ни одной пары за пределами от 1/10 до 10. Проверка по правилу **не провалена**. Посмотрим на сами пары:

```python
[(row["pair"], row["tool_min"], row["ors_min"]) for row in rows]
```

```
[(1, 8.22, 11.99), (2, 12.27, 15.62), (3, 13.82, 18.05), (4, 17.16, 23.99), (5, 17.93, 26.45), (6, 9.78, 15.29), (7, 5.75, 10.9), (8, 12.15, 15.2), (9, 25.25, 31.97), (10, 7.63, 10.16), (11, 25.93, 37.89), (12, 17.61, 23.73), (13, 23.09, 33.29), (14, 8.23, 11.97), (15, 17.65, 22.12), (16, 12.27, 15.62), (17, 9.74, 15.16), (18, 21.29, 27.2), (19, 12.14, 15.19), (20, 6.91, 11.37), (21, 16.49, None), (22, 12.75, 17.2), (23, 6.43, 9.75), (24, 10.7, 18.37), (25, 8.25, 11.46), (26, 8.38, 11.84), (27, 15.0, 19.44), (28, 11.54, 11.42), (29, 8.21, 11.91), (30, 8.32, 12.03)]
```

Третье число в каждой тройке — время сервиса маршрутов: © openrouteservice by HeiGIT | Data from [OpenStreetMap](https://openstreetmap.org/copyright), лицензия CC BY-SA 4.0 [3].

Наше время короче у 28 пар из 29, и только у пары 28 длиннее, на 0,12 минуты. Так и должно быть: мы считаем по предельным скоростям для грузовиков, без светофоров, поворотов и разгона, — это нижняя граница, как записано в допущениях [5]. Сервис учитывает больше, и его время ближе к обычной поездке. Разница в разы — нет; разница на 20–50 % — да, и её надо называть, когда мы показываем время.

Сохраним таблицу проверки:

```python
check_file = Path(project.homePath()) / "output" / "travel_time_check.csv"
```

```python
writer_file = open(check_file, "w", encoding="utf-8", newline="")
```

```python
writer = csv.DictWriter(writer_file, fieldnames=list(rows[0]))
```

```python
writer.writeheader()
```

```
45
```

```python
writer.writerows(rows)
```

```python
writer_file.close()
```

`csv.DictWriter` — пара к знакомому `csv.DictReader`: пишет строки-словари в CSV. `fieldnames` — порядок столбцов, ключи первой строки; `writeheader()` пишет строку заголовка и отвечает, сколько символов записал: 45 — это 43 символа заголовка и два невидимых символа конца строки; `writerows(rows)` пишет все строки; `close()` закрывает файл, и всё записанное оказывается на диске. В таблице есть `localId`, поэтому она остаётся на нашем компьютере в папке `output` и не публикуется; публикуются только итоги.

**Записываем результат.** Перечитаем запись о правиле: в ней сказано, что здание присоединяется «к ближайшей дороге». Точнее — к ближайшему узлу графа: узел стоит на дороге, и именно его мы отправляли в сервис. Запись до жеребьёвки не правим — её смысл в том, что она опубликована раньше; уточнение пишем отдельной записью, вместе с результатом. В конец того же раздела `CHECKS.md` допишем:

```
- **26 December 2026.** Travel time: clarification of the entry above, written after the draw and the requests. The tool joins each building to the nearest node of the road graph (a road end or bend), which lies on a road, rather than to the nearest point of the nearest road; the node is the "point on the road where the building is joined" sent to openrouteservice. In Lena the median distance from a building to its node is 11.0 m. Result of the first draw (Lena, exploratory): openrouteservice returned a route for 29 of the 30 pairs; for pair 21 it found no routable point for the profile `driving-hgv` within 350 m of the point on the road. The ratios of the tool's time to the time of openrouteservice run from 0.528 to 1.011, median 0.715; none is above 10 or below 1/10, so the check is not failed. The tool's times are shorter than those of openrouteservice for 28 of the 29 pairs, as expected of a lower bound at legal speed limits (assumptions A6 and A7).
```

То же уточнение запишем в допущения инструмента. Откроем `docs/ASSUMPTIONS.md`, раздел `## A6. Travel time is a lower bound`, первый абзац. Правок три.

**Первая: первое предложение.** В нём здание присоединяется «к ближайшей дороге»; пишем точно — к ближайшему узлу графа, и записываем измеренную медиану расстояния до узла.

Было:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined to the nearest road in a straight line.
```

Стало:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined in a straight line to the nearest node of the road graph (a road end or bend; in Lena the median distance is 11.0 m).
```

Медиана `11.0 m` — нашего запуска; её печатает скрипт времени зданий в строке `distance from the building to its node`.

**Вторая: новое предложение в конце абзаца.** После последнего предложения абзаца, `Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened.`, через пробел дописываем предложение о домах без дороги:

```markdown
Buildings that no road reaches are listed one by one, not dropped.
```

**Третья: строка версии.** Строка версии под заголовком файла: номер на единицу больше, дата сегодняшняя; у нас было `Version 0.6`, стало `Version 0.7`.

Осталась последняя строка в реестре данных. В `docs/DATA.md`, в таблицу «Downloads», допишем строку D8: что и когда мы запросили у сервиса и где лежит ответ. Даты и числа в ней — нашего запуска; у другого запуска они свои:

```
| D8 | openrouteservice Directions V2, profile `driving-hgv`, 30 requests for the check "Travel time" (`CHECKS.md`, 26 December 2026) | the state of the service on the day of the requests | 2026-12-26 | terms read on 2026-12-26 (Conditions, D8); address `https://api.heigit.org/openrouteservice/v2/directions/driving-hgv`; 29 routes, one pair without a route; the times received (CC BY-SA 4.0) are kept in `output/travel_time_check.csv` of the workspace, with the building identifiers, and are not published in this folder |
```

Сохраним три файла и опубликуем:

```
git add CHECKS.md docs/ASSUMPTIONS.md docs/DATA.md
git commit -m "Travel time check on Lena: result; buildings joined to the nearest node of the road graph"
git push
```

**Коротко:** 30 пар вытянуты случаем по правилу, записанному заранее; запрос к сервису — POST с телом JSON и ключом в заголовке; 29 из 30 сравнены, отношения от 0,53 до 1,01 — проверка не провалена.

## Проверяем результат вторым способом

Весь урок — проверка. Сведём, что мы проверили и чем:

| Что | Чем | Итог |
|---|---|---|
| ни одно здание не потеряно | счёт: 4174 со временем + 9 без дороги = 4183 | сходится |
| скрипт собрал те же дороги и граф | 22 197 отрезков, 294 341 узел — как у скрипта дорог и скрипта времени | сходится |
| привязка к узлу, а не к точке дороги | расстояние от здания до узла, `access_m` | в середине 11 м — около секунды езды |
| почему 9 зданий без дороги | линии OpenStreetMap у двух узлов их отрезка | только пешеходные улицы, класса нет в файле скоростей |
| запас 20 км | пересчёт с 30 км | ни одно время не изменилось |
| время по графу | сервис маршрутов, 30 случайных пар | 29 пар, отношения 0,528–1,011; провала нет |

## Это интересно

Сервису маршрутов, которым мы проверяли время, почти два десятка лет: openrouteservice работает с апреля 2008 года, его делает институт HeiGIT в Heidelberg [8]. Его маршрутизатор построен на ответвлении GraphHopper — другого открытого маршрутизатора по данным OpenStreetMap [8]. Наш расчёт и сервис стоят на одних и тех же дорогах OpenStreetMap, но считают по ним по-разному: поэтому сравнение и проверяет наш способ счёта, а не сами дороги.

## Секреты программиста

**Правило — до результата.** Мы записали, как тянуть пары и что считать провалом, и опубликовали это до жеребьёвки. Иначе всегда остаётся подозрение, что правило подогнано под результат.

**Зерно делает случай повторимым.** С тем же зерном и тем же списком жеребьёвка даёт те же 30 пар у любого, кто её повторит.

**Одна настройка — один расчёт.** Запас — одна строка в скрипте. Проверить 30 км — значит поменять одно число, а не переписывать код.

**Чужому сервису — только необходимое.** Ни домов, ни их номеров, ни координат: только часть и точка на дороге. Ключ — в отдельном файле, вне репозитория, и не печатается.

**Ошибка сервиса — тоже результат.** Пара без маршрута не останавливает проверку и не выбрасывается молча: она названа и посчитана отдельно.

## Новые термины

| Термин | Что значит |
|---|---|
| ближайший узел | конец или изгиб дороги, ближайший к зданию; здание получает его время |
| `access_m` | расстояние по прямой от здания до его узла; во время не входит |
| запас | расстояние от границы муниципалитета, в пределах которого берутся дороги и части |
| сервис маршрутов, openrouteservice | открытый сервис HeiGIT, считает маршруты по OpenStreetMap |
| профиль `driving-hgv` | маршрут для грузового автомобиля |
| генератор случайных чисел, зерно | `random.Random(зерно)`: с тем же зерном — та же последовательность |
| `.sample(список, n)` | n разных элементов списка, выбранных случаем |
| запрос POST, тело, заголовок | запрос к сервису с данными в теле и служебными строками в заголовках |
| JSON, `json.dumps`, `json.loads` | текстовая запись словарей и списков; словарь → текст и текст → словарь |
| `urllib.request.Request`, `urlopen` | собрать запрос и отправить его |
| `ssl`, `certifi` | защищённая связь и список доверенных удостоверяющих центров |
| `try` / `except` | попробовать, а при такой-то ошибке сделать другое |
| `time.sleep(секунды)` | подождать |
| `csv.DictWriter` | записать строки-словари в CSV |

## Возможные ошибки

**`KeyError: ('travel_time', 'seed')`** — в файле проверок нет строки зерна. Допишем её, как в подготовке, и сохраним файл.

**`ModuleNotFoundError: No module named 'linereach_core'`** при запуске скрипта — QGIS перезапускали, и папки инструмента нет в списке мест, где Python ищет модули. Выполним две ячейки из подготовки: `tool_folder = …` и `sys.path.append(…)`.

**`openrouteservice: HTTP 401, Unauthorized`** или **`openrouteservice: HTTP 403, Forbidden`** в каждой из 30 строк — сервис не принял ключ: файл ключа пуст, ключ скопирован не целиком или исчерпан дневной предел запросов [9]. Откроем `ors_api_key.txt`: в нём должна быть одна строка ключа без пробелов и кавычек, скопированная кнопкой со страницы аккаунта.

**`openrouteservice: HTTP 410, Gone`** — запрос ушёл на старый адрес api.openrouteservice.org. Нужен `https://api.heigit.org/openrouteservice/v2/directions/driving-hgv`.

**`openrouteservice: HTTP 429, …`** — слишком много запросов за минуту [9]. `time.sleep(2)` не убираем.

**`urllib.error.URLError` со словами `CERTIFICATE_VERIFY_FAILED`** — Python не проверил подлинность сервиса. Проверим, что запрос идёт с `context=context`, где `context` собран из `certifi`.

**`ValueError: the project has no layer parishes`** — добавим слой приходов из `output/parishes.gpkg`, как в подготовке.

**Время сервиса для какой-то пары не такое, как в уроке: отличается на доли минуты** — сервис мог обновить свои дороги из OpenStreetMap. Правило проверки от этого не меняется: сравнивается порядок величины.

## Проверьте на своих данных

**Свой муниципалитет.** Запустите скрипт времени зданий и посмотрите на дома без дороги: где они, к каким дорогам привязаны, каких классов дорог не хватает в файле скоростей.

**Свой запас.** Пересчитайте с 30 км. Если время изменилось, увеличьте запас ещё и запишите, сколько понадобилось.

**Своя проверка.** Запишите правило и зерно до жеребьёвки, вытяните пары и сравните с сервисом маршрутов. Ни домов, ни их номеров в запросах.

## Три вопроса

1. Почему девять домов в La Pola остались без времени, хотя дороги вокруг есть?

:::{dropdown} Ответ
Их ближайший узел — на кусочке улицы длиной 8,7 м, который соединён с сетью только пешеходными улицами. Класса `pedestrian` нет в файле скоростей, поэтому пешеходных улиц нет в графе, и кусочек остался островом.
:::

2. Зачем зерно жеребьёвки записывать и публиковать до неё?

:::{dropdown} Ответ
С тем же зерном любой повторит ту же жеребьёвку и получит те же пары; а записанное заранее правило нельзя подогнать под результат.
:::

3. Почему наше время почти всегда короче времени сервиса маршрутов, и плохо ли это?

:::{dropdown} Ответ
Мы считаем по предельным скоростям для грузовиков, без светофоров, поворотов и разгона — это нижняя граница. Не плохо, если так и говорить: время доезда не меньше нашего. Провал был бы при расхождении на порядок.
:::

## Три задания

1. Сколько жилых зданий Lena в пределах 15 минут от ближайшей части?

:::{dropdown} Ответ
В консоли: `sum(1 for f in reached.values() if f["minutes_day"] <= 15)` → `2827` из 4174, около двух третей.
:::

2. В маленьком графе A, B, C, D с ценами A–B 5, A–C 2, C–B 2, B–D 4, C–D 7 дорога A–C стала дольше: 5 минут вместо 2. Какое теперь самое быстрое время из A в D и каким путём? Сначала в уме.

:::{dropdown} Ответ
B: прямо 5 или через C 5 + 2 = 7 — значит 5, прямо. D: через B 5 + 4 = 9, через C 5 + 7 = 12 — значит 9, путь A–B–D.

Теперь компьютером. Строим тот же маленький граф, только у дороги A–C цена 5, и спрашиваем время от A до каждого узла. `[1]` берёт из ответа `dijkstra` вторую таблицу, времена; узлы идут в порядке A, B, C, D, так что время до D — последнее число:

```python
from qgis.analysis import QgsGraph, QgsGraphAnalyzer
```

```python
toy2 = QgsGraph()
```

```python
for x, y in [(0, 0), (2, 0), (1, 1), (3, 1)]:
    vertex = toy2.addVertex(QgsPointXY(x, y))

```

```python
for start, end, minutes in [(0, 1, 5), (0, 2, 5), (2, 1, 2), (1, 3, 4), (2, 3, 7)]:
    edge = toy2.addEdge(start, end, [minutes])
    edge = toy2.addEdge(end, start, [minutes])

```

```python
QgsGraphAnalyzer.dijkstra(toy2, 0, 0)[1]
```

```
[0.0, 5.0, 5.0, 9.0]
```
:::

3. Какую скорость даст правило `road_speed` для улицы `residential` со знаком `maxspeed` 30?

:::{dropdown} Ответ
Предел класса 50 км/ч, знак строже — 30 км/ч. В консоли после загрузки ядра и файла скоростей: `core.road_speed("residential", "30", speeds)` → `30.0`.
:::

## Источники

1. Dirección General del Catastro, INSPIRE Buildings, Lena, выпуск 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
2. OpenStreetMap, выгрузка Geofabrik для Asturias, данные до 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
3. HeiGIT, Terms of Service: запрет передавать личные данные; подпись «© openrouteservice by HeiGIT | Data from OpenStreetMap»; результаты под CC BY-SA 4.0; не использовать как основной источник для экстренной навигации; прочитано 26.12.2026. <https://account.heigit.org/info/tos>
4. HeiGIT, Plans: бесплатный план Standard, Directions V2 — 2000 запросов в день, 40 в минуту; прочитано 26.12.2026. <https://account.heigit.org/info/plans>
5. LineReach: правила проверки `CHECKS.md` (проверка «Travel time», записи 4, 16 и 26 декабря 2026 года), `config/checks.csv`; допущения `docs/ASSUMPTIONS.md`, A6 и A7; реестр данных `docs/DATA.md`, D8. <https://github.com/ElviraGD-lab/linereach>
6. OpenStreetMap Wiki, Tag:highway=pedestrian: пешеходная улица. <https://wiki.openstreetmap.org/wiki/Tag:highway%3Dpedestrian>
7. openrouteservice forum, «Deprecating api.openrouteservice.org in favour of api.heigit.org»: новый адрес api.heigit.org/openrouteservice/v2/directions. <https://ask.openrouteservice.org/t/deprecating-api-openrouteservice-org-in-favour-of-api-heigit-org/7912>
8. OpenStreetMap Wiki, OpenRouteService: в сети с апреля 2008 года, разработчик HeiGIT; использует ответвление GraphHopper. <https://wiki.openstreetmap.org/wiki/OpenRouteService>
9. HeiGIT Account: страница регистрации Sign Up (один аккаунт и один бесплатный ключ на человека) и страница FAQ and Contact (ключ копируют кнопкой на странице аккаунта, Account Dashboard; ошибка 403 — исчерпан дневной предел или ключ передан неверно, 429 — слишком много запросов); открыто 27.12.2026. <https://account.heigit.org/signup> ; <https://account.heigit.org/info/faq-and-contact>
10. Ответы получены у нас 26.12.2026: консоль и скрипт — QGIS 4.4.0 (macOS); запросы к openrouteservice — 26.12.2026. Строки об ошибках 401, 403 и 410 из раздела «Возможные ошибки» — запросами без ключа, с неверным ключом и на старый адрес, 27.12.2026.
