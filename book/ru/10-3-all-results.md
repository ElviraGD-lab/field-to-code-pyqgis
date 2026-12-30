---
title: "Все результаты — одним запуском"
---

## Где мы остановились

LineReach ставится в QGIS как плагин, но умеет пока одно: алгоритм «Distance to power lines» считает расстояние от каждого жилого здания до ближайшей линии и интервал расстояния. Всё остальное — время доезда, класс срочности, участки линий, таблицу по приходам, карту полноты и сетку — мы посчитали скриптами в рабочей папке `linereach_lena`. Скрипты знают наш проект по именам: слой `boundary`, слой `parishes`, файл `data/asturias-latest.osm.pbf`. В другом муниципалитете они не запустятся, пока их не перепишешь.

Сегодня расчёты скриптов переезжают в папку инструмента и становятся одним алгоритмом плагина: на входе слои, которые выбирает человек, на выходе папка с шестью результатами задания. Новых расчётов нет: каждый блок кода мы уже писали и проверяли. Новое — то, как блок отвязывается от нашего проекта. В конце сравним: запуск плагина должен дать для Lena те же числа, что дали скрипты, здание за зданием.

Файлы урока. Новых имён четыре:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach/linereach_results.py` | **модуль результатов** | новый файл: по одной функции на каждый расчёт, который работает со слоями |
| `linereach/linereach_municipality.py` | **модуль общего алгоритма** | новый файл: алгоритм «All results for one municipality» |
| `linereach_lena/output/lena_0_4/` | **папка результатов** | новая папка: всё, что запуск записал для Lena в QGIS 4.4 |
| `linereach_lena/output/lena_0_4_qgis344/` | **папка результатов QGIS 3.44** | то же из QGIS 3.44, для сравнения |

Файлы, которые сегодня правим:

| Файл | Что в нём меняется | Где в уроке |
|---|---|---|
| модуль алгоритма `linereach/linereach_algorithm.py` | пять небольших правок | кирпичик 6 |
| файл описания плагина `linereach/metadata.txt` | описание и версия | раздел «Версия 0.4» |
| `linereach/README.md` | четыре строки таблицы файлов и строка о версии | раздел «Версия 0.4» |
| журнал изменений `linereach/CHANGELOG.md` | запись о версии 0.4 | раздел «Версия 0.4» |

Ядро `linereach_core.py` и модуль слоя QGIS `linereach_qgis.py` не меняются.

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. В задании инструмента шесть результатов: здания, участки линий, таблица по частям муниципалитета, сетка, карта полноты данных о линиях и отчёт о запуске [1]. Все шесть для Lena у нас есть. Но условие приёмки в том же задании другое: инструмент должен отработать на втором муниципалитете, Cabrales, без единой правки кода. Скрипты этого не могут, алгоритм сможет.

Заодно закрываем обещание из допущений инструмента: проводники внутри подстанций, которые OpenStreetMap помечает `line=busbar` и `line=bay`, в расчёт не идут, и отчёт называет, сколько их убрано [2]. До сих пор это было только написано.

После урока готова версия 0.4.

## Подготовка

**QGIS 4.4** открыт с проектом `linereach_lena.qgz`. В проекте есть слои, которые нужны для запуска и для сравнения: `boundary`, `residential_buildings`, `lines_btn`, `lines_osm`, `lines_ideas`, `parishes`, а также результаты скриптов `buildings_urgency`, `line_sections` и `grid_1km`.

**Папка инструмента чистая.** В терминале VS Code, из папки `linereach`:

```
git status
```

В ответе `nothing to commit, working tree clean`.

**Запуск длится около полутора минут**, и окно QGIS на это время замирает. Так и должно быть; почему — в кирпичике 7.

## Что мы хотим узнать

Как сделать из шести скриптов, привязанных к одному проекту, один алгоритм для любого муниципалитета, — и совпадает ли его результат для Lena с результатом скриптов.

Картина урока:

```
     scripts of the working folder                 the tool folder
  08_03_building_times.py   ----------+
  09_01_urgency.py          ----------+     linereach_results.py
  06_02_bands_table.py      ----------+---> one function for each calculation:
  06_08_line_completeness.py ---------+     layers in, layers and numbers out
  10_01_grid.py             ----------+               |
                                                      v
  layers chosen by a person  ----------->  linereach_municipality.py
  (boundary, buildings, lines, roads,      the algorithm "All results for one municipality"
   fire stations, sub-areas)                          |
                                                      v
                                           a folder with the six outputs:
                                           buildings.gpkg  sections.gpkg  table_by_subarea.csv
                                           grid.gpkg + 2 rasters  completeness.gpkg  run_report.txt
```

Схема читается слева направо и сверху вниз. Расчёт каждого скрипта становится функцией модуля результатов: она получает слои и настройки и возвращает слои и числа. Алгоритм получает слои от человека, вызывает функции по очереди и записывает результаты в папку.

Одиннадцать кирпичиков:

1. **Из скрипта в функцию.** Три правила переноса и два помощника.
2. **Линии внутри подстанций.** Фильтр воздушных линий.
3. **Время доезда.**
4. **Срочность и участки.**
5. **Таблица, полнота, сетка.**
6. **Правки модуля алгоритма.**
7. **Общий алгоритм.**
8. **Проверка чтения, тесты, запись, архив.**
9. **Установка и проба фильтра.**
10. **Запуск на Lena.**
11. **QGIS 3.44.**

Код в кирпичиках 1–5 и 7 мы не набираем заново: это блоки наших скриптов, и в урок они приходят готовыми частями. Каждую часть вставляем в файл и читаем: откуда она и что в ней изменилось.

Проверка урока: у всех 4183 зданий Lena расстояние, интервал, время, класс и участок из плагина совпадают с результатом скриптов; совпадают участки, сетка и таблица; QGIS 3.44 и 4.4 дают одно и то же.

## Данные урока

Новых данных нет. Запуск берёт те же слои и файлы, что брали скрипты: границу и приходы Asturias [3], жилые здания кадастра [4], линии BTN [5] и OpenStreetMap, дороги из выгрузки OpenStreetMap для Asturias [6] и нашу таблицу пожарных частей `data/fire_stations.csv`.

## Кирпичик 1. Из скрипта в функцию

Скрипт и функция считают одно и то же, но по-разному узнают, на чём считать и куда деть результат. Правил переноса три.

| В скрипте | В функции | Почему |
|---|---|---|
| слой берётся из проекта по имени: `project.mapLayersByName("boundary")` | слой приходит аргументом: `boundary` | имена слоёв у каждого свои |
| файл берётся по пути от папки проекта | файл уже открыт как слой или прочитан как настройки и приходит аргументом | функция не знает, где что лежит |
| итоги печатаются, слой сохраняется в файл и добавляется в проект | слой и числа возвращаются через `return` | что печатать и куда сохранять, решает тот, кто вызвал |

Есть и четвёртое отличие, оно касается зданий. Скрипты узнавали здание по кадастровому номеру `localId`: считали словарь «номер → значения» и потом по номеру раскладывали значения в слой. Поле `localId` есть в испанском кадастре и больше нигде, а в задании сказано, что в коде нет ничего, что верно только для одного места [1]. У QGIS свой номер есть у каждого объекта любого слоя: `feature.id()`. Функции пользуются им.

Отсюда порядок, одинаковый во всех функциях: сначала делаем копию слоя с пустыми новыми полями, потом идём по объектам этой копии, считаем значения и запоминаем их по `id()`, потом одним действием записываем. Два действия из этого порядка — добавить поле и записать значения — в скриптах повторялись десятки раз. В модуле результатов они записаны один раз, двумя маленькими функциями.

Создадим в папке `linereach` файл `linereach_results.py`: в VS Code щелчок по папке `linereach`, кнопка **New File…**, имя `linereach_results.py`, **Enter**. Первая часть файла:

```python
"""LineReach results: the calculations of the tool that work with layers, one function for each result.

A module: it only defines functions, and prints nothing.
A function takes layers and settings and gives back layers and numbers. It knows nothing about the project,
about the files of a run or about the place: everything that depends on the place comes in as an argument.
All layers must be in the projected CRS of the run.
"""

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsGeometry,
                       QgsProject, QgsRectangle, QgsSpatialIndex, QgsVectorLayer)

from . import linereach_core as core
from . import linereach_qgis

SUBSTATION_LINES = ["busbar", "bay"]     # OpenStreetMap values of the tag line: conductors inside substations


def add_field(layer, name: str, field_type: int, length: int, precision: int, formula: str = "NULL"):
    """A copy of the layer in memory with one more field. field_type: 0 decimal number, 1 whole number, 2 text."""
    return processing.run("native:fieldcalculator", {
        "INPUT": layer, "FIELD_NAME": name, "FIELD_TYPE": field_type, "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision, "FORMULA": formula, "OUTPUT": "memory:"})["OUTPUT"]


def fill_fields(layer, names: list[str], values: dict) -> None:
    """Write values into the named fields of a memory layer. values: feature id -> list of values, in the order of names."""
    positions = [layer.fields().indexOf(name) for name in names]
    layer.dataProvider().changeAttributeValues(
        {feature_id: dict(zip(positions, row)) for feature_id, row in values.items()})
```

| Что | Откуда и зачем |
|---|---|
| заголовок модуля | говорит главное правило: функция получает слои и возвращает слои и числа; все слои — в системе координат запуска |
| блок `import` | те же классы, что были в заголовках скриптов времени, срочности и сетки |
| `from . import linereach_core as core` | модуль живёт в пакете и берёт соседей через точку |
| `SUBSTATION_LINES` | два значения тега `line`, о них кирпичик 2 |
| `add_field` | один вызов алгоритма `native:fieldcalculator`: копия слоя в памяти с новым полем. Числа типа поля те же, что в скриптах: 0 — десятичное число, 1 — целое, 2 — текст. Формула по умолчанию `"NULL"`: поле пустое |
| `fill_fields` | запись значений в слой: `values` — словарь «номер объекта → список значений», `names` — имена полей в том же порядке. Внутри те же `indexOf`, `zip` и `changeAttributeValues`, что в скриптах |

После первой части оставляем две пустые строки. Так же после каждой следующей части, если она заканчивает функцию: между функциями две пустые строки.

**Как вставлять части.** VS Code на новой пустой строке сам ставит курсор с отступом — там, где, по его расчёту, продолжится код. Если вставить часть с такого места, её первая строка получит этот отступ поверх своего, а остальные строки встанут верно, и глазами разницу почти не видно. Поэтому перед каждой вставкой ставим курсор щелчком в самое начало пустой строки и смотрим в строку состояния внизу окна: там должно стоять `Col 1`. После вставки сверяем отступ первой строки части с уроком.

**Коротко:** функция получает слои аргументами и возвращает результат; здания различаем по `id()`, а не по полю кадастра; добавление поля и запись значений вынесены в `add_field` и `fill_fields`.

## Кирпичик 2. Линии внутри подстанций

В OpenStreetMap воздушная линия записана тегом `power=line` или `power=minor_line`. Но тем же `power=line` отмечены и короткие проводники внутри подстанций: шины (`line=busbar`) и ячейки (`line=bay`). Дом рядом с подстанцией оказался бы «у линии», хотя линии над ним нет. В допущениях инструмента записано, что такие проводники исключаются [2]. Запишем это в код.

Где искать тег `line`, зависит от слоя. Слой, прочитанный из выгрузки OpenStreetMap, держит редкие теги в одном текстовом поле `other_tags`, вида `"line"=>"busbar","power"=>"line"`. Достаёт тег оттуда функция выражений `hstore_to_map`, ею мы уже доставали `maxspeed`. У слоя, который подготовили вручную, может быть обычное поле `line`. У слоя BTN нет ни того, ни другого, и убирать из него нечего.

Вторая часть файла — две функции:

```python
def overhead_filter(layer) -> str:
    """Expression that leaves out the conductors inside substations of an OpenStreetMap layer.

    A layer read from an OpenStreetMap extract keeps the tag line inside the field other_tags;
    a layer prepared by hand may have a field line. A layer with neither field gets an empty expression.
    """
    names = layer.fields().names()
    if "line" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce("line", '') NOT IN ({values})"""
    if "other_tags" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ({values})"""
    return ""


def overhead_lines(layer):
    """The layer without the conductors inside substations, and the number of lines left out."""
    expression = overhead_filter(layer)
    if not expression:
        return layer, 0
    kept = processing.run("native:extractbyexpression", {
        "INPUT": layer, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
    kept.setName(layer.name())
    return kept, layer.featureCount() - kept.featureCount()
```

`overhead_filter` возвращает текст выражения QGIS, по которому линия остаётся в расчёте. Для слоя с полем `other_tags` он такой: `coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ('busbar', 'bay')`.

Читаем изнутри наружу. `hstore_to_map("other_tags")['line']` — значение тега `line`; у обычной линии такого тега нет, и ответ пустой, `NULL`. Сравнение `NULL` с чем угодно даёт не «да» и не «нет», а снова `NULL`, и такую линию фильтр бы потерял. Поэтому значение обёрнуто в `coalesce(..., '')`: ответом этой функции служит первое непустое значение из перечисленных [7]: сам тег, а если его нет — пустой текст. `NOT IN ('busbar', 'bay')` — «не одно из двух».

`overhead_lines` применяет выражение алгоритмом `native:extractbyexpression` и возвращает два значения: слой оставшихся линий и число убранных. Если выражение пустое, слой возвращается как был.

**Коротко:** проводники подстанций узнаём по тегу `line`; `overhead_filter` строит выражение под поля слоя, `overhead_lines` убирает линии и считает убранные.

## Кирпичик 3. Время доезда

Третья часть — начало функции `travel_times`: зона, дороги со скоростями, пожарные части. Это блок «Отбираем» скрипта времени зданий `08_03_building_times.py`.

```python
def travel_times(buildings, boundary, roads_osm, stations, service: str, margin_m: float, speeds: dict):
    """Travel time from the nearest fire station of the service to every building, by day and by night.

    roads_osm: the layer lines of an OpenStreetMap extract (fields highway and other_tags).
    stations: points with the fields name, service and hours ("24 h" for a station staffed at night).
    Gives back the buildings with seven new fields, and the numbers for the run report.
    """
    crs = buildings.crs()

    # Select: the zone, its roads with speeds, its stations
    zone = processing.run("native:buffer", {
        "INPUT": boundary, "DISTANCE": margin_m, "SEGMENTS": 5, "OUTPUT": "memory:"})["OUTPUT"]
    classes = ", ".join(f"'{road_class}'" for road_class in speeds)
    roads = processing.run("native:extractbyexpression", {
        "INPUT": roads_osm, "EXPRESSION": f'"highway" IN ({classes})', "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:clip", {"INPUT": roads, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
    for tag in ["maxspeed", "oneway"]:
        roads = add_field(roads, tag, 2, 20, 0, f"""hstore_to_map("other_tags")['{tag}']""")
    roads = add_field(roads, "speed_kmh", 0, 6, 1)
    fill_fields(roads, ["speed_kmh"], {
        road.id(): [core.road_speed(road["highway"], road["maxspeed"], speeds)] for road in roads.getFeatures()})

    municipality = next(boundary.getFeatures()).geometry()
    to_crs = QgsCoordinateTransform(stations.crs(), crs, QgsProject.instance())
    chosen = {}                              # station name -> (point in metres, staffed 24 h?)
    for station in stations.getFeatures():
        point = to_crs.transform(station.geometry().asPoint())
        if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
            chosen[station["name"]] = (point, station["hours"] == "24 h")
    if not chosen:
        raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
    names = list(chosen)
    night_names = [name for name in names if chosen[name][1]]
```

| В скрипте | В функции |
|---|---|
| `boundary` и `buildings` — слои проекта | аргументы `boundary` и `buildings` |
| `osm = QgsVectorLayer(f"{osm_file}\|layername=lines", ...)` | аргумент `roads_osm`: слой `lines` выгрузки OpenStreetMap уже открыт |
| `stations` открывается из `fire_stations.csv` | аргумент `stations`: слой точек с полями `name`, `service`, `hours` |
| `service`, `margin_m`, `speeds` — настройки в начале скрипта | аргументы |
| `target_crs = "EPSG:25830"` | `crs = buildings.crs()`: система координат запуска — та, в которой пришли здания |
| поля `maxspeed`, `oneway`, `speed_kmh` — три вызова `native:fieldcalculator` | три вызова `add_field` |
| скорость записывается через `changeAttributeValues` | через `fill_fields` |
| `print(...)` о зоне и частях | печати нет: числа вернутся в конце |

Сам расчёт прежний: зона — буфер границы на `margin_m`; дороги — классы из файла скоростей, в системе координат запуска, обрезанные зоной; скорость каждого отрезка — правило ядра `core.road_speed`; части — только нужной службы и не дальше `margin_m` от границы.

Четвёртая часть — продолжение той же функции: граф, время от каждой части, привязка зданий. Эта часть начинается с четырёх пробелов, потому что она внутри функции. Ставим курсор в начало пустой строки под третьей частью, в первую колонку (`Col 1` в строке состояния), и вставляем; между третьей и четвёртой частью — одна пустая строка.

```python
    # Calculate: the graph, the time from each station to every node
    director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                      QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
    director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))   # cost: seconds
    builder = QgsGraphBuilder(crs)
    tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
    graph = builder.graph()
    seconds = {}                             # station name -> seconds to every node
    for name, tied in zip(names, tied_points):
        tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
        seconds[name] = cost

    def nearest_station(node: int, station_names: list[str]) -> tuple[float | None, str | None]:
        """Minutes from the nearest of these stations to the node, and its name; (None, None) if no road leads there."""
        if not station_names:
            return None, None
        best = min((seconds[name][node], name) for name in station_names)
        if best[0] == float("inf"):
            return None, None
        return best[0] / 60, best[1]

    # Calculate: every building joined in a straight line to the nearest node that a station reaches
    nodes = QgsVectorLayer(f"Point?crs={crs.authid()}&field=node:integer", "nodes", "memory")
    node_features = []
    for node in range(graph.vertexCount()):
        if nearest_station(node, names)[0] is None:
            continue                         # no road from a station leads to this node
        feature = QgsFeature(nodes.fields())
        feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
        feature.setAttributes([node])
        node_features.append(feature)
    nodes.dataProvider().addFeatures(node_features)
    node_index = QgsSpatialIndex(nodes.getFeatures())

    new_fields = [("minutes_day", 0, 8, 2), ("station_day", 2, 40, 0), ("minutes_night", 0, 8, 2), ("station_night", 2, 40, 0),
                  ("access_m", 0, 8, 1), ("road_x", 0, 12, 2), ("road_y", 0, 12, 2)]   # name, type, length, precision
    result = buildings
    for name, field_type, length, precision in new_fields:
        result = add_field(result, name, field_type, length, precision)
    values = {}                              # feature id -> the seven values
    for building in result.getFeatures():
        point = building.geometry().pointOnSurface().asPoint()
        nearest_node = nodes.getFeature(node_index.nearestNeighbor(point, 1)[0])
        node = nearest_node["node"]
        road_point = nearest_node.geometry().asPoint()
        minutes_day, station_day = nearest_station(node, names)
        minutes_night, station_night = nearest_station(node, night_names)
        values[building.id()] = [minutes_day, station_day, minutes_night, station_night,
                                 point.distance(road_point), road_point.x(), road_point.y()]
    fill_fields(result, [name for name, _, _, _ in new_fields], values)

    numbers = {"road segments": roads.featureCount(), "stations by day": names, "stations by night": night_names,
               "graph nodes": graph.vertexCount(), "graph edges": graph.edgeCount(),
               "buildings with a travel time": sum(1 for row in values.values() if row[0] is not None)}
    return result, numbers
```

| В скрипте | В функции |
|---|---|
| `def nearest_station(...)` стоит в скрипте отдельно | та же функция стоит внутри `travel_times`, с отступом |
| `points = processing.run("native:pointonsurface", ...)`, затем словарь по `localId` | точка берётся у самого здания: `building.geometry().pointOnSurface().asPoint()`; словарь `values` — по `building.id()` |
| семь пустых полей, потом запись по `localId` | семь вызовов `add_field`, потом один `fill_fields` |
| печать итогов и список зданий без времени | словарь `numbers`: числа для отчёта о запуске |
| сохранение в `buildings.gpkg` и добавление в проект | `return result, numbers` |

Функция внутри функции — новое. `nearest_station` написана внутри `travel_times`, и поэтому видит её имена: словарь `seconds` ей не нужно передавать аргументом. Снаружи `travel_times` этой функции нет. Так поступают с помощником, который нужен в одном месте и опирается на то, что там уже посчитано.

`return result, numbers` возвращает два значения сразу, через запятую; тот, кто вызывает, так же через запятую их принимает: `layer, time_numbers = results.travel_times(...)`.

**Коротко:** `travel_times` — блок скрипта времени зданий; слои и настройки приходят аргументами, здания различаются по `id()`, вместо печати и сохранения — слой и словарь чисел.

## Кирпичик 4. Срочность и участки

Пятая часть — начало функции `urgency_and_sections`: линии режутся на участки. Это блок скрипта срочности `09_01_urgency.py`.

```python
def urgency_and_sections(buildings, line_layers: list, section_m: float, bands: list, urgency: dict, dwellings_field: str):
    """Urgency class of every building, and the lines cut into sections with the buildings near them.

    buildings must have the fields distance_m, band and minutes_night.
    Gives back the buildings with the fields urgency and section, the layer of sections, and the numbers for the run report.
    """
    crs = buildings.crs()
    last_band = bands[-1].band               # beyond its lower boundary a building is not near a line

    # Calculate: the lines cut into sections
    parts = []
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": section_m, "OUTPUT": "memory:"})["OUTPUT"]
        parts.append(add_field(pieces, "line_source", 2, 40, 0, f"'{layer.name()}'"))
    sections = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    sections = processing.run("native:retainfields", {"INPUT": sections, "FIELDS": ["line_source"], "OUTPUT": "memory:"})["OUTPUT"]
    new_fields = [("section", 1, 6, 0, "$id"), ("length_m", 0, 8, 1, "length($geometry)"), ("buildings", 1, 6, 0, "0"),
                  ("dwellings", 1, 6, 0, "0"), ("longest_min", 0, 8, 2, "NULL"), ("urgency", 1, 1, 0, "NULL")]
    for name, field_type, length, precision, formula in new_fields:
        sections = add_field(sections, name, field_type, length, precision, formula)
    sections.setName("line_sections")
```

| В скрипте | В функции |
|---|---|
| два слоя по именам: `[("lines_btn", "BTN"), ("lines_osm", "OSM")]` | список слоёв `line_layers`, сколько бы их ни было |
| источник участка — `'BTN'` или `'OSM'` | имя слоя: `f"'{layer.name()}'"` |
| `section_m`, `bands`, `urgency` — из начала скрипта | аргументы |
| `numberOfDwellings` | аргумент `dwellings_field`: имя поля с числом жилищ |

Последняя строка таблицы — то же правило, что с `localId`. `numberOfDwellings` — имя поля в кадастре; у зданий из другого источника оно будет другим, и человек назовёт его в окне алгоритма.

Шестая часть — продолжение функции: класс каждого здания и счётчики участков. Вставляем с первой колонки, через одну пустую строку:

```python
    # Calculate: the class of every building, and its section if it is near a line
    result = add_field(add_field(buildings, "urgency", 1, 6, 0), "section", 1, 6, 0)
    result.setName("buildings")
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = QgsSpatialIndex(sections.getFeatures(), flags=flags)
    section_of_id = {section.id(): section["section"] for section in sections.getFeatures()}
    values = {}                              # feature id -> [urgency class, section or None]
    groups = {}                              # section -> [buildings, dwellings, longest minutes, most urgent class]
    largest_difference = 0
    for building in result.getFeatures():
        urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)
        if urgency_class is None:
            raise ValueError("a building has no urgency class: check its band and the urgency matrix")
        section = None
        if building["band"] < last_band:
            distance, section_id = linereach_qgis.nearest_line(index, building.geometry())
            largest_difference = max(largest_difference, abs(distance - building["distance_m"]))
            section = section_of_id[section_id]
            group = groups.setdefault(section, [0, 0, None, 5])
            group[0] += 1
            group[1] += building[dwellings_field]
            if building["minutes_night"] is not None and (group[2] is None or building["minutes_night"] > group[2]):
                group[2] = building["minutes_night"]
            group[3] = min(group[3], urgency_class)
        values[building.id()] = [urgency_class, section]
    fill_fields(result, ["urgency", "section"], values)
    fill_fields(sections, ["buildings", "dwellings", "longest_min", "urgency"], {
        section.id(): groups[section["section"]] for section in sections.getFeatures() if section["section"] in groups})

    # Check the result
    if largest_difference > 0.006:
        raise ValueError(f"the nearest section is {largest_difference:.3f} m off the distance to the nearest line")
    near = sum(1 for row in values.values() if row[1] is not None)
    by_class = {}                            # class -> [buildings, dwellings]
    for building in result.getFeatures():
        row = by_class.setdefault(building["urgency"], [0, 0])
        row[0] += 1
        row[1] += building[dwellings_field]
    numbers = {"buildings near a line": near, "sections": sections.featureCount(),
               "sections with buildings": len(groups), "by class": by_class}
    return result, sections, numbers
```

| В скрипте | В функции |
|---|---|
| словарь `building_values` по `localId` | словарь `values` по `building.id()` |
| `building["numberOfDwellings"]` | `building[dwellings_field]` |
| здание без класса проверяется после цикла | проверяется сразу в цикле: `raise ValueError(...)` |
| печать классов со скрытием малых чисел | словарь `by_class` возвращается как есть; что из него показывать, решит алгоритм |
| два файла и два слоя в проект | `return result, sections, numbers` |

Проверка «ближайший участок — это ближайшая линия» осталась внутри: если расстояние до участка расходится с записанным расстоянием до линии больше чем на 6 мм, функция останавливается.

**Коротко:** `urgency_and_sections` — блок скрипта срочности; слоёв линий может быть сколько угодно, поле жилищ названо аргументом.

## Кирпичик 5. Таблица, полнота, сетка

Три функции, три части подряд.

Седьмая часть — таблица по частям муниципалитета, блок скрипта таблицы `06_02_bands_table.py`:

```python
def table_by_subarea(buildings, subareas, name_field: str, bands: list, dwellings_field: str, min_buildings: int):
    """Buildings and dwellings by sub-area and distance band, with the small numbers hidden.

    A building belongs to the sub-area with which it overlaps most. Gives back the rows of the table
    (one for every sub-area and band) and the numbers for the run report.
    """
    joined = processing.run("native:joinattributesbylocation", {
        "INPUT": buildings, "JOIN": subareas, "PREDICATE": [0],      # 0: intersects
        "JOIN_FIELDS": [name_field], "METHOD": 2,                    # 2: the sub-area with the largest overlap
        "DISCARD_NONMATCHING": False, "PREFIX": "subarea_", "OUTPUT": "memory:"})["OUTPUT"]
    cells = {}                               # (sub-area, band) -> [buildings, dwellings]
    for feature in joined.getFeatures():
        row = cells.setdefault((feature["subarea_" + name_field], feature["band"]), [0, 0])
        row[0] += 1
        row[1] += feature[dwellings_field]
    names = sorted(feature[name_field] for feature in subareas.getFeatures()) + [None]   # None: outside every sub-area
    band_numbers = [band.band for band in bands]
    hidden = core.cells_to_hide(cells, names, band_numbers, min_buildings)
    table = []
    for name in names:
        for band in bands:
            n_buildings, n_dwellings = cells.get((name, band.band), [0, 0])
            is_hidden = (name, band.band) in hidden
            table.append({
                "sub_area": name if name is not None else "outside every sub-area",
                "band": band.band,
                "band_label": band.label,
                "buildings": "" if is_hidden else n_buildings,
                "dwellings": "" if is_hidden else n_dwellings,
                "hidden": "yes" if is_hidden else "no",
            })
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the table do not add up to the buildings of the layer")
    return table, {"rows": len(table), "hidden rows": len(hidden)}
```

| В скрипте | В функции |
|---|---|
| слой `parishes`, поля `code` и `topo_ofi` | любой слой полигонов `subareas` и имя поля с названием `name_field` |
| строки таблицы: `parish_code`, `parish`, ... | `sub_area`, `band`, `band_label`, `buildings`, `dwellings`, `hidden` |
| запись CSV | `return table, ...`: список строк; файл запишет алгоритм |

Правило то же: здание относится к той части, с которой пересекается больше всего, малые числа прячет `core.cells_to_hide`. Приходы стали «частями»: в другом муниципалитете это могут быть районы или переписные участки.

Восьмая часть — карта полноты, блок скрипта полноты `06_08_line_completeness.py`:

```python
def completeness(line_layers: list, boundary, piece_m: float, tolerance_m: float):
    """Completeness map of the line data: every line cut into pieces, each piece with the number of layers
    that hold a line within the tolerance of its middle. Only the pieces inside the boundary are kept.
    Gives back the layer and the kilometres by layer and number of layers.
    """
    crs = boundary.crs()
    municipality = next(boundary.getFeatures()).geometry()
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = {layer.name(): QgsSpatialIndex(layer.getFeatures(), flags=flags) for layer in line_layers}
    parts = []
    kilometres = {}                          # (layer name, number of layers) -> km
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": piece_m, "OUTPUT": "memory:"})["OUTPUT"]
        pieces = add_field(add_field(pieces, "source", 2, 40, 0), "on_maps", 1, 1, 0)
        values = {}
        for piece in pieces.getFeatures():
            geometry = piece.geometry()
            middle = geometry.interpolate(geometry.length() / 2)
            if not municipality.contains(middle):
                continue                     # outside the municipality: the other layers may be cut off there
            count = 1 + sum(1 for other in index
                            if other != layer.name() and linereach_qgis.nearest_line(index[other], middle)[0] <= tolerance_m)
            values[piece.id()] = [layer.name(), count]
            key = (layer.name(), count)
            kilometres[key] = kilometres.get(key, 0) + geometry.length() / 1000
        fill_fields(pieces, ["source", "on_maps"], values)
        parts.append(pieces)
    merged = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:extractbyexpression", {
        "INPUT": merged, "EXPRESSION": '"on_maps" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:retainfields", {
        "INPUT": result, "FIELDS": ["source", "on_maps"], "OUTPUT": "memory:"})["OUTPUT"]
    result.setName("line_completeness")
    return result, kilometres
```

| В скрипте | В функции |
|---|---|
| три карты по именам: `btn`, `osm`, `ideas` | список `line_layers` |
| своя функция `nearest_distance` | `linereach_qgis.nearest_line(...)[0]` из модуля слоя QGIS: она делает то же |
| раскраска слоя в три цвета | раскраски нет: это дело проекта, а не расчёта |

Девятая часть — сетка, блок скрипта сетки `10_01_grid.py`, и растр:

```python
def grid(buildings, dwellings_field: str, cell_m: int, grid_crs: str, min_buildings: int):
    """Grid of zones with no individual buildings: the buildings counted by the cells of the grid.

    buildings must have the field urgency. A cell with fewer buildings than min_buildings carries no numbers.
    Gives back the layer of cells and the numbers for the run report.
    """
    to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), QgsProject.instance())
    cells = {}                               # lower-left corner of the cell -> [buildings, dwellings, most urgent class]
    for building in buildings.getFeatures():
        point = building.geometry().pointOnSurface()
        point.transform(to_grid)
        cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)
        row = cells.setdefault(cell, [0, 0, 5])
        row[0] += 1
        row[1] += building[dwellings_field]
        row[2] = min(row[2], building["urgency"])
    hidden = core.cells_to_hide({("all", cell): cells[cell][:2] for cell in cells}, ["all"], sorted(cells), min_buildings)
    result = QgsVectorLayer(f"Polygon?crs={grid_crs}&field=cell:string(20)&field=buildings:integer"
                            "&field=dwellings:integer&field=urgency:integer", "grid_1km", "memory")
    squares = []
    for (x0, y0), row in sorted(cells.items()):
        square = QgsFeature(result.fields())
        square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))
        if ("all", (x0, y0)) in hidden:
            square.setAttributes([core.cell_code(x0, y0), None, None, None])
        else:
            square.setAttributes([core.cell_code(x0, y0)] + row)
        squares.append(square)
    result.dataProvider().addFeatures(squares)
    result.updateExtents()
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the cells do not add up to the buildings of the layer")
    return result, {"cells": len(cells), "cells shown": len(cells) - len(hidden)}


def grid_raster(grid_layer, field: str, cell_m: int, no_data: int, raster_file: str) -> None:
    """One raster of the grid: a pixel for every cell, the value of the field in it, no_data where a cell has no number."""
    extent = grid_layer.extent()
    frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_layer.crs().authid()}]"
    with_numbers = processing.run("native:extractbyexpression", {
        "INPUT": grid_layer, "EXPRESSION": '"buildings" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    processing.run("gdal:rasterize", {
        "INPUT": with_numbers, "FIELD": field, "UNITS": 1, "WIDTH": cell_m, "HEIGHT": cell_m,   # 1: the size of a pixel in metres
        "EXTENT": frame, "NODATA": no_data, "INIT": no_data, "OUTPUT": raster_file})
```

`grid` повторяет скрипт от подсчёта зданий по ячейкам до слоя квадратов. `grid_raster` — последний шаг скрипта, один растр за вызов: какое поле прожигать и в какой файл писать, приходит аргументами.

В файле теперь 335 строк. Сохраним его.

**Коротко:** таблица, полнота и сетка — те же три расчёта, но приходы стали любыми частями, три карты — любым числом слоёв, а файлы пишет не функция.

## Кирпичик 6. Правки модуля алгоритма

Откроем модуль алгоритма `linereach/linereach_algorithm.py`. Правок пять.

**Первая: ещё один класс в списке импорта.**

*Зачем.* Он понадобится в третьей правке.

*Где.* Список `from qgis.core import (...)`, строка `QgsProcessingProvider,`. Новая строка — сразу под ней.

Было:

```python
    QgsProcessingProvider,
    QgsSpatialIndex,
```

Стало:

```python
    QgsProcessingProvider,
    QgsProviderRegistry,
    QgsSpatialIndex,
```

*Что изменилось.* Добавлена строка `QgsProviderRegistry,` с четырьмя пробелами в начале.

**Вторая: импорт модуля результатов.**

*Зачем.* Алгоритму расстояний нужен фильтр линий из кирпичика 2.

*Где.* Две строки `from . import ...` под списком импорта QGIS. Новая строка — третьей.

Было:

```python
from . import linereach_core as core
from . import linereach_qgis
```

Стало:

```python
from . import linereach_core as core
from . import linereach_qgis
from . import linereach_results as results
```

*Что изменилось.* Добавлена третья строка. Модуль результатов получил короткое имя `results`.

**Третья: файл слоя — по правилам QGIS.**

*Зачем.* Функция `describe_layer` пишет в отчёт имя файла слоя и его контрольную сумму. Имя файла она получала, отрезая от источника слоя всё после знака `|`. Для файлов GeoPackage это работало. У слоя из CSV источник устроен иначе, и такой слой попал бы в отчёт как «не сохранён в файле»; а у слоя из выгрузки OpenStreetMap QGIS не знает числа объектов заранее и отвечает `-1`. У QGIS есть общий способ разобрать источник любого слоя: `decodeUri` возвращает словарь его частей, и путь к файлу лежит в нём под ключом `"path"` [8].

*Где.* Функция `describe_layer`, четыре строки под её описанием.

Было:

```python
    path = Path(layer.source().split("|")[0])
    if not path.is_file():
        return f"{layer.name()}, {count} features, not saved in a file"
    return f"{layer.name()}, {count} features, file {path.name}, SHA-256 {sha256_of(path)}"
```

Стало:

```python
    parts = QgsProviderRegistry.instance().decodeUri(layer.providerType(), layer.source())
    path = Path(parts.get("path") or "no file")
    features = f"{count} features" if count >= 0 else "features not counted"
    if not path.is_file():
        return f"{layer.name()}, {features}, not saved in a file"
    return f"{layer.name()}, {features}, file {path.name}, SHA-256 {sha256_of(path)}"
```

*Что изменилось.* Путь берётся из словаря `parts`. `parts.get("path") or "no file"` — приём с `or`: если ключа нет или значение пустое, берётся текст справа, и `Path` получает имя, под которым файла заведомо нет. Число объектов стало текстом `features`: при `-1` в отчёте будет `features not counted`.

**Четвёртая: алгоритм расстояний убирает проводники подстанций.**

*Зачем.* Алгоритм «Distance to power lines» можно запустить и отдельно, и он должен считать по тем же линиям.

*Где.* Метод `processAlgorithm` класса `DistanceToLines`, блок `# Calculate`, строка, которая начинается с `indexes = {layer.name(): QgsSpatialIndex(`. Она заменяется восемью строками. Отступ у всех — восемь пробелов.

Было:

```python
        indexes = {layer.name(): QgsSpatialIndex(layer.getFeatures(request), flags=flags) for layer in line_layers}
```

Стало:

```python
        indexes = {}
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            line_request = QgsFeatureRequest(request)
            expression = results.overhead_filter(layer)
            if expression:
                line_request.setFilterExpression(expression)
            indexes[layer.name()] = QgsSpatialIndex(layer.getFeatures(line_request), flags=flags)
            left_out[layer.name()] = layer.featureCount() - sum(1 for line in layer.getFeatures(line_request))
```

*Что изменилось.* Словарь индексов строится циклом. `QgsFeatureRequest(request)` делает копию общего запроса, и к копии добавляется выражение фильтра, если оно не пустое. В индекс попадают только линии, прошедшие фильтр. Число убранных — разность: все линии слоя минус прошедшие.

И строка отчёта о линиях, в блоке `# Save` того же метода.

Было:

```python
        report += [f"lines: {describe_layer(layer, layer.featureCount())}" for layer in line_layers]
```

Стало:

```python
        report += [f"lines: {describe_layer(layer, layer.featureCount())}; "
                   f"conductors inside substations left out: {left_out[layer.name()]}" for layer in line_layers]
```

*Что изменилось.* К строке о каждом слое линий добавлено число убранных проводников.

**Пятая: группа получает второй алгоритм.**

*Зачем.* Чтобы общий алгоритм появился в группе LineReach.

*Где.* Класс `LineReachProvider`, метод `loadAlgorithms`, в самом конце файла.

Было:

```python
    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

Стало:

```python
    def loadAlgorithms(self):
        from .linereach_municipality import Municipality
        self.addAlgorithm(DistanceToLines())
        self.addAlgorithm(Municipality())
```

*Что изменилось.* Две новые строки. Импорт стоит внутри метода, и не из аккуратности. Модуль общего алгоритма сам берёт из модуля алгоритма функции `describe_layer` и `sha256_of`. Если бы и модуль алгоритма брал его в своём заголовке, получился бы круг: первый модуль не дочитан, потому что ждёт второй, а второй ждёт первый. Импорт внутри метода выполняется позже, когда оба модуля уже прочитаны.

Сохраним файл.

**Коротко:** отчёт узнаёт файл слоя через `decodeUri`; алгоритм расстояний убирает проводники подстанций и пишет их число; группа загружает второй алгоритм.

## Кирпичик 7. Общий алгоритм

Создадим в папке `linereach` файл `linereach_municipality.py`. В нём пять частей.

Первая — заголовок, импорт, настройки и одна маленькая функция:

```python
"""LineReach algorithm for QGIS Processing: all the results of the tool for one municipality, in one run.

A module: it defines the algorithm, and prints nothing.
The calculations are the functions of the results module (linereach_results.py); the distance and the band
come from the algorithm "Distance to power lines" (linereach_algorithm.py). The run writes its results
to a folder as new files, and a run report with them.
"""

from datetime import datetime
from pathlib import Path
import csv
import platform

import processing
from qgis.core import (
    Qgis,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterField,
    QgsProcessingParameterFolderDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterNumber,
    QgsProcessingParameterString,
    QgsProcessingParameterVectorLayer,
)

from . import linereach_core as core
from . import linereach_results as results
from .linereach_algorithm import BANDS_FILE, TOOL_FOLDER, TOOL_VERSION, describe_layer, sha256_of

SPEEDS_FILE = TOOL_FOLDER / "config" / "road_speeds.csv"
URGENCY_FILE = TOOL_FOLDER / "config" / "urgency_matrix.csv"

MIN_BUILDINGS = 5                        # fewer residential buildings than this: the number is not shown
CELL_M = 1000                            # the European 1 km grid
GRID_CRS = "EPSG:3035"                   # ETRS89-LAEA Europe, the CRS of the European grid
NO_DATA = -1                             # value of a raster pixel with no number
PIECE_M = 10                             # completeness map: length of a piece of line, metres
TOLERANCE_M = 10                         # completeness map: a line of another layer this near is the same line
RESULT_FILES = ["buildings.gpkg", "sections.gpkg", "grid.gpkg", "grid_urgency.tif", "grid_dwellings.tif",
                "table_by_subarea.csv", "completeness.gpkg", "run_report.txt"]


def save_layer(layer, path: Path) -> None:
    """Save a memory layer to a new GeoPackage file, under the name of the layer."""
    processing.run("native:package", {"LAYERS": [layer], "OUTPUT": str(path), "OVERWRITE": False})
```

| Что | Зачем |
|---|---|
| `from .linereach_algorithm import BANDS_FILE, TOOL_FOLDER, TOOL_VERSION, describe_layer, sha256_of` | всё, что нужно для отчёта о запуске, уже есть в модуле алгоритма: берём оттуда, а не пишем второй раз |
| `SPEEDS_FILE`, `URGENCY_FILE` | два файла настроек, которые раньше знали только скрипты |
| `MIN_BUILDINGS` ... `TOLERANCE_M` | числа, которые стояли в началах скриптов: порог малых чисел, сетка, значение «данных нет», длина куска и допуск карты полноты. Это решения инструмента, человек их в окне не меняет |
| `RESULT_FILES` | имена всех файлов, которые запуск может записать |
| `save_layer` | один вызов `native:package`: слой из памяти в новый файл |

Вторая часть — начало класса и параметры:

```python
class Municipality(QgsProcessingAlgorithm):
    """All the results of the tool for one municipality, in one run."""

    def name(self):
        return "municipality"

    def displayName(self):
        return "All results for one municipality"

    def shortHelpString(self):
        return ("For one municipality, in one run: the residential buildings with the distance to the nearest "
                "power line, the distance band, the travel time of a fire engine by day and by night and the "
                "urgency class; the lines cut into sections with the buildings near them; the grid of zones "
                "with no individual buildings, as a layer and as two rasters; the table by sub-area, if a layer "
                "of sub-areas is given; the completeness map of the line data, if two or more line layers are "
                "given; and the run report. Roads: the layer lines of an OpenStreetMap extract. Fire stations: "
                "points with the fields name, service and hours. The results are written to a folder as new "
                "files; the run stops if the folder already holds a file with one of their names.")

    def createInstance(self):
        return Municipality()

    def flags(self):
        return super().flags() | Qgis.ProcessingAlgorithmFlag.NoThreading

    def initAlgorithm(self, config=None):
        polygons = [Qgis.ProcessingSourceType.VectorPolygon]
        self.addParameter(QgsProcessingParameterVectorLayer("BOUNDARY", "Municipality boundary", polygons))
        self.addParameter(QgsProcessingParameterVectorLayer("BUILDINGS", "Residential buildings", polygons))
        self.addParameter(QgsProcessingParameterField(
            "DWELLINGS", "Field with the number of dwellings", "numberOfDwellings", "BUILDINGS",
            Qgis.ProcessingFieldParameterDataType.Numeric))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "ROADS", "Roads: the layer lines of an OpenStreetMap extract", [Qgis.ProcessingSourceType.VectorLine]))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "STATIONS", "Fire stations", [Qgis.ProcessingSourceType.VectorPoint]))
        self.addParameter(QgsProcessingParameterString("SERVICE", "Fire service responsible for the municipality"))
        self.addParameter(QgsProcessingParameterVectorLayer("SUBAREAS", "Sub-areas", polygons, optional=True))
        self.addParameter(QgsProcessingParameterField(
            "SUBAREA_NAME", "Field with the name of the sub-area", None, "SUBAREAS", optional=True))
        self.addParameter(QgsProcessingParameterCrs("CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterNumber(
            "MARGIN", "Margin for roads and fire stations, metres", Qgis.ProcessingNumberParameterType.Double, 20000))
        self.addParameter(QgsProcessingParameterNumber(
            "SECTION", "Length of a line section, metres", Qgis.ProcessingNumberParameterType.Double, 500))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFolderDestination("FOLDER", "Folder for the results"))
```

Имя, название, описание и `createInstance` устроены так же, как у алгоритма расстояний. Новое — метод `flags` и четыре класса параметров.

| Класс параметра | Что видит человек в окне | У нас |
|---|---|---|
| `QgsProcessingParameterVectorLayer` | список слоёв проекта нужного вида | граница, здания, дороги, части, части муниципалитета |
| `QgsProcessingParameterField` | список полей слоя, названного четвёртым аргументом | поле жилищ у зданий, поле названия у частей муниципалитета |
| `QgsProcessingParameterNumber` | поле для числа | запас для дорог и частей, длина участка |
| `QgsProcessingParameterFolderDestination` | выбор папки | папка результатов |

`optional=True` у слоя частей муниципалитета и у поля с их названиями значит, что их можно не давать: тогда запуск обойдётся без таблицы.

**Метод `flags`.** Обычно QGIS выполняет алгоритм в фоне, чтобы окно не замирало. Нашему алгоритму это не подходит: он работает со слоями открытого проекта и сам запускает другие алгоритмы, а это безопасно только в главном потоке программы. Флаг `NoThreading` говорит QGIS: этот алгоритм в фоне выполнять нельзя [8]. `super().flags()` — флаги, которые есть у любого алгоритма; знак `|` добавляет к ним ещё один. Цена — окно QGIS замирает на время запуска.

Третья часть — начало метода `processAlgorithm`: берём данные, проверяем вход, приводим слои к одной системе координат. Отступ первой строки — четыре пробела:

```python
    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        given = {name: self.parameterAsVectorLayer(parameters, name, context)
                 for name in ["BOUNDARY", "BUILDINGS", "ROADS", "STATIONS", "SUBAREAS"]}
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        dwellings_field = self.parameterAsString(parameters, "DWELLINGS", context)
        subarea_field = self.parameterAsString(parameters, "SUBAREA_NAME", context)
        service = self.parameterAsString(parameters, "SERVICE", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        margin_m = self.parameterAsDouble(parameters, "MARGIN", context)
        section_m = self.parameterAsDouble(parameters, "SECTION", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        folder = Path(self.parameterAsString(parameters, "FOLDER", context))
        bands = core.read_bands(BANDS_FILE)
        speeds = core.read_speeds(SPEEDS_FILE)
        urgency = core.read_urgency(URGENCY_FILE)

        # Check the input
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if given["BOUNDARY"].featureCount() != 1:
            raise QgsProcessingException(f"the boundary has {given['BOUNDARY'].featureCount()} features, expected exactly 1")
        if given["SUBAREAS"] is not None and not subarea_field:
            raise QgsProcessingException("sub-areas are given without the field with their names")
        if sorted(urgency) != [band.band for band in bands]:
            raise QgsProcessingException("the urgency matrix and the bands file have different distance bands")
        folder.mkdir(parents=True, exist_ok=True)
        present = [name for name in RESULT_FILES if (folder / name).exists()]
        if present:
            raise QgsProcessingException(f"{folder} already holds {present}: give an empty folder")

        # Select: every layer in the CRS of the run; the conductors inside substations left out
        def in_run_crs(layer):
            copy = processing.run("native:reprojectlayer", {"INPUT": layer, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
            copy.setName(layer.name())
            return copy

        boundary = in_run_crs(given["BOUNDARY"])
        buildings = in_run_crs(given["BUILDINGS"])
        lines = []
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            kept, left_out[layer.name()] = results.overhead_lines(in_run_crs(layer))
            lines.append(kept)
```

| Шаг | Что происходит |
|---|---|
| Берём данные | `given` — словарь пяти слоёв по именам параметров, как человек их выбрал; слой, который не дали, в нём `None`. Настройки читает ядро из трёх файлов папки `config` |
| Проверяем вход | система координат в метрах; есть хотя бы один слой линий; граница — ровно один объект; части даны вместе с полем названий; интервалы в матрице срочности и в файле интервалов одни и те же; в папке результатов нет файлов с нашими именами |
| Отбираем | `in_run_crs` — функция внутри метода: копия слоя в системе координат запуска, под тем же именем. Из каждого слоя линий убираются проводники подстанций, число убранных запоминается |

Папку результатов алгоритм создаёт сам, а существующие файлы не трогает никогда: если в папке уже лежит хоть один файл с именем результата, запуск останавливается. Результат прошлого запуска нельзя затереть по ошибке.

Четвёртая часть — расчёт и проверка результата. Отступ — восемь пробелов:

```python
        # Calculate
        try:
            feedback.pushInfo("distance and band")
            layer = processing.run("linereach:distances", {
                "BUILDINGS": buildings, "LINES": lines, "CRS": crs, "NOTE": note,
                "OUTPUT": "memory:", "REPORT": "TEMPORARY_OUTPUT"})["OUTPUT"]
            feedback.setProgress(15)
            feedback.pushInfo("travel time")
            layer, time_numbers = results.travel_times(
                layer, boundary, given["ROADS"], given["STATIONS"], service, margin_m, speeds)
            feedback.setProgress(60)
            feedback.pushInfo("urgency class and line sections")
            layer, sections, urgency_numbers = results.urgency_and_sections(
                layer, lines, section_m, bands, urgency, dwellings_field)
            feedback.setProgress(75)
            feedback.pushInfo("grid")
            grid, grid_numbers = results.grid(layer, dwellings_field, CELL_M, GRID_CRS, MIN_BUILDINGS)
            table = None
            if given["SUBAREAS"] is not None:
                feedback.pushInfo("table by sub-area")
                table, table_numbers = results.table_by_subarea(
                    layer, in_run_crs(given["SUBAREAS"]), subarea_field, bands, dwellings_field, MIN_BUILDINGS)
            completeness = None
            if len(lines) > 1:
                feedback.pushInfo("completeness map")
                completeness, kilometres = results.completeness(lines, boundary, PIECE_M, TOLERANCE_M)
            feedback.setProgress(90)
        except ValueError as error:
            raise QgsProcessingException(str(error)) from None

        # Check the result
        if layer.featureCount() != given["BUILDINGS"].featureCount():
            raise QgsProcessingException(f"{layer.featureCount()} buildings in the result, {given['BUILDINGS'].featureCount()} given")
        by_class = urgency_numbers["by class"]
        classes = sorted(by_class)
        hidden = core.cells_to_hide({("all", number): by_class[number] for number in classes}, ["all"], classes, MIN_BUILDINGS)
        class_text = ", ".join(
            f"class {number}: not shown" if ("all", number) in hidden
            else f"class {number}: {by_class[number][0]} buildings, {by_class[number][1]} dwellings" for number in classes)
        band_counts = core.count_by_band([building["band"] for building in layer.getFeatures()])
        summary = [
            f"buildings: {layer.featureCount()}; by band: {dict(sorted(band_counts.items()))}",
            f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
            f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
            f"buildings with a travel time: {time_numbers['buildings with a travel time']}",
            f"urgency: {class_text}",
            f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
            f"{urgency_numbers['sections with buildings']} with buildings near them; "
            f"buildings near a line: {urgency_numbers['buildings near a line']}",
            f"grid: {grid_numbers['cells']} cells with residential buildings, {grid_numbers['cells shown']} shown",
        ]
        if table is not None:
            summary.append(f"table by sub-area: {table_numbers['rows']} rows, {table_numbers['hidden rows']} hidden")
        if completeness is not None:
            for source in [line.name() for line in lines]:
                row = {count: km for (name, count), km in kilometres.items() if name == source}
                summary.append(f"completeness, {source}: " + ", ".join(
                    f"on {count} of {len(lines)} layers {row[count]:.1f} km" for count in sorted(row, reverse=True)))
        for line in summary:
            feedback.pushInfo(line)
```

Расчёт — шесть вызовов подряд, и каждый следующий получает слой предыдущего.

| Вызов | Что возвращает |
|---|---|
| `processing.run("linereach:distances", ...)` | здания с расстоянием, источником линии и интервалом |
| `results.travel_times(...)` | те же здания со временем доезда днём и ночью |
| `results.urgency_and_sections(...)` | здания с классом и участком; слой участков |
| `results.grid(...)` | слой сетки |
| `results.table_by_subarea(...)` | строки таблицы, если даны части муниципалитета |
| `results.completeness(...)` | карта полноты, если слоёв линий больше одного |

Первый вызов — алгоритм вызывает алгоритм. Расстояние и интервал уже умеет считать «Distance to power lines», и общий алгоритм запускает его той же строкой `processing.run`, какой мы запускаем его из консоли. Свой отчёт тому запуску не нужен: `"REPORT": "TEMPORARY_OUTPUT"` отправляет его во временный файл.

`feedback.pushInfo` пишет строку в окно запуска, `feedback.setProgress` двигает полосу.

Весь расчёт стоит внутри `try`. Функции модуля результатов при плохом входе останавливаются с `ValueError`. Алгоритм ловит эту ошибку и поднимает вместо неё `QgsProcessingException` с тем же текстом: окно Processing показывает такое сообщение одной понятной строкой.

В проверке результата — правило малых чисел. Словарь `by_class` из функции срочности хранит здания и жилища каждого класса, в том числе классов, где зданий меньше пяти. В отчёт о запуске такие числа не идут: `core.cells_to_hide` находит, что прятать, и вместо чисел пишется `not shown`. Отчётом можно делиться.

В строке о длине участка стоит `{section_m:g}`. Буква `g` в формате печатает число без лишних нулей: `500`, а не `500.0`.

Пятая часть — сохранение и отчёт. Отступ — восемь пробелов:

```python
        # Save
        save_layer(layer, folder / "buildings.gpkg")
        save_layer(sections, folder / "sections.gpkg")
        save_layer(grid, folder / "grid.gpkg")
        for field in ["urgency", "dwellings"]:
            results.grid_raster(grid, field, CELL_M, NO_DATA, str(folder / f"grid_{field}.tif"))
        if table is not None:
            with open(folder / "table_by_subarea.csv", "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
                writer.writeheader()
                writer.writerows(table)
        if completeness is not None:
            save_layer(completeness, folder / "completeness.gpkg")
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"boundary: {describe_layer(given['BOUNDARY'], 1)}",
            f"buildings: {describe_layer(given['BUILDINGS'], given['BUILDINGS'].featureCount())}; dwellings field {dwellings_field}",
        ]
        report += [f"lines: {describe_layer(line, line.featureCount())}; "
                   f"conductors inside substations left out: {left_out[line.name()]}" for line in line_layers]
        report.append(f"roads: {describe_layer(given['ROADS'], given['ROADS'].featureCount())}")
        report.append(f"fire stations: {describe_layer(given['STATIONS'], given['STATIONS'].featureCount())}; service {service}")
        if given["SUBAREAS"] is not None:
            report.append(f"sub-areas: {describe_layer(given['SUBAREAS'], given['SUBAREAS'].featureCount())}; name field {subarea_field}")
        report.append(f"settings: margin {margin_m:g} m, line section {section_m:g} m, grid cell {CELL_M} m in {GRID_CRS}, "
                      f"numbers below {MIN_BUILDINGS} buildings not shown")
        report += [f"settings: config/{path.name}, SHA-256 {sha256_of(path)}" for path in [BANDS_FILE, SPEEDS_FILE, URGENCY_FILE]]
        report += [f"result: {line}" for line in summary]
        report.append(f"files: {[name for name in RESULT_FILES if (folder / name).exists()] + ['run_report.txt']}")
        report_path = folder / "run_report.txt"
        report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
        feedback.setProgress(100)
        return {"FOLDER": str(folder), "REPORT": str(report_path)}
```

Шесть результатов задания ложатся в папку под постоянными именами:

| № | Результат задания | Файл |
|---|---|---|
| 1 | здания с расстоянием, интервалом, жилищами, временем и классом | `buildings.gpkg`, слой `buildings` |
| 2 | участки линий | `sections.gpkg`, слой `line_sections` |
| 3 | таблица по частям муниципалитета | `table_by_subarea.csv` |
| 4 | сетка без отдельных домов | `grid_urgency.tif`, `grid_dwellings.tif` и слой `grid.gpkg` |
| 5 | карта полноты данных о линиях | `completeness.gpkg`, слой `line_completeness` |
| 6 | отчёт о запуске | `run_report.txt` |

Отчёт устроен как у алгоритма расстояний, только длиннее: версия и время, каждый входной слой с файлом и контрольной суммой, настройки, три файла настроек с суммами, строки итогов и список записанных файлов.

В файле 247 строк. Сохраним его.

**Коротко:** общий алгоритм получает слои от человека, проверяет вход, вызывает алгоритм расстояний и пять функций модуля результатов и записывает шесть результатов в папку; он выполняется в главном потоке и чужих файлов не затирает.

## Кирпичик 8. Проверка чтения, тесты, запись, архив

**Проверка чтения.** В двух новых файлах шестьсот строк, вставленных частями, и один лишний пробел в начале строки сделает файл нечитаемым для Python. Узнать об этом лучше сейчас, а не из окна QGIS. У Python есть модуль `py_compile`: он читает файл так же, как при импорте, но ничего не выполняет. В терминале VS Code, из папки `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m py_compile linereach_results.py linereach_municipality.py linereach_algorithm.py
```

Команда молчит, если все три файла читаются. Если нет, она называет файл, номер строки и ошибку, чаще всего `IndentationError`: тогда смотрим отступ в этой строке и сверяем часть с уроком.

**Тесты.**

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

Последние строки ответа:

```
Ran 16 tests in 0.003s

OK
```

Ядро не менялось, тестов по-прежнему шестнадцать.

**Записываем в историю.**

```
git status
```

В ответе один изменённый файл, `linereach_algorithm.py`, и два новых: `linereach_municipality.py`, `linereach_results.py`.

```
git add linereach_algorithm.py linereach_results.py linereach_municipality.py
git commit -m "All results for one municipality in one algorithm; conductors inside substations left out"
git push
```

**Архив.** Той же командой, что и раньше, из папки `linereach`. Прежний архив сначала переносим: в рабочей папке `linereach_lena/output` создаём папку `archive`, если её нет, перетаскиваем туда `linereach.zip` и дописываем к его имени дату, например `linereach_2026-12-28.zip`: без даты следующий перенос затёр бы этот файл. Затем:

```
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

**Коротко:** `py_compile` проверяет, что файлы читаются; тесты прошли; код записан одним коммитом, из него собран новый архив.

## Кирпичик 9. Установка и проба фильтра

Ставим новый архив поверх прежнего плагина: **Plugins → Manage and Install Plugins… → Install from ZIP** → `linereach_lena/output/linereach.zip` → **Install Plugin** → **Yes**. QGIS заменит папку плагина. Окно Plugins закроем.

В консоли QGIS 4.4:

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances', 'linereach:municipality']
```

В группе два алгоритма. Откроем второй двойным щелчком в панели Processing Toolbox, **LineReach → All results for one municipality**: в окне четырнадцать параметров, от границы до папки результатов. Запускать из окна не будем, закроем его кнопкой **Close**.

```{figure} ../images/ch10-03-municipality-dialog.png
:alt: Окно алгоритма All Results for One Municipality в QGIS 4.4, вкладка Parameters: параметры от Municipality boundary до Area and data dates, ниже начинается раздел Outputs с папкой результатов; справа описание алгоритма
:width: 80%

Окно алгоритма All Results for One Municipality в QGIS 4.4, вкладка Parameters: параметры от Municipality boundary до Area and data dates, ниже начинается раздел Outputs с папкой результатов; справа описание алгоритма.
```

**Проба фильтра.** В Lena проводников подстанций на карте нет, и на наших данных фильтр ничего не уберёт. Работает ли он, проверим на слое из трёх придуманных линий: одна обычная, одна шина, одна ячейка.

```python
import linereach
```

```python
results = linereach.linereach_results
```

```python
trial = QgsVectorLayer("LineString?crs=EPSG:25830&field=name:string(20)&field=other_tags:string(200)", "trial", "memory")
```

```python
tags = ['"power"=>"line"', '"line"=>"busbar","power"=>"line"', '"line"=>"bay","power"=>"line"']
```

```python
features = []
```

Цикл вводим целиком и нажимаем **Enter** ещё раз на пустой строке:

```python
for number, tag in enumerate(tags):
    feature = QgsFeature(trial.fields())
    feature.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(0, number), QgsPointXY(10, number)]))
    feature.setAttributes([f"line {number}", tag])
    features.append(feature)
```

```python
done = trial.dataProvider().addFeatures(features)
```

```python
trial.featureCount()
```

```
3
```

Три линии по десять метров, одна над другой; `fromPolylineXY` строит линию из списка точек. Выражение для этого слоя:

```python
results.overhead_filter(trial)
```

```
'coalesce(hstore_to_map("other_tags")[\'line\'], \'\') NOT IN (\'busbar\', \'bay\')'
```

Консоль показывает текст в одинарных кавычках и поэтому ставит перед кавычками внутри него обратную черту; само выражение — то, что мы читали в кирпичике 2.

```python
kept, left_out = results.overhead_lines(trial)
```

```python
kept.featureCount(), left_out
```

```
(1, 2)
```

```python
[feature["name"] for feature in kept.getFeatures()]
```

```
['line 0']
```

Осталась одна линия, обычная; убраны две. Теперь наши слои:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "lines_ideas", "parishes"]}
```

`layer_of` — словарь «имя → слой проекта»: шесть слоёв одной строкой.

```python
results.overhead_filter(layer_of["lines_btn"])
```

```
''
```

У слоя BTN нет ни поля `line`, ни поля `other_tags`: выражение пустое.

```python
results.overhead_lines(layer_of["lines_osm"])[1]
```

```
0
```

Из 132 линий OpenStreetMap в Lena не убрано ни одной. Числа Lena от фильтра не изменятся.

**Коротко:** новый архив поставлен, в группе два алгоритма; фильтр убирает шину и ячейку и оставляет линию; в Lena убирать нечего.

## Кирпичик 10. Запуск на Lena

Алгоритму нужны два слоя, которых в проекте нет: дороги и пожарные части. Скрипт времени открывал их сам. Откроем их теми же строками в консоли; в проект добавлять не будем.

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
osm_lines.isValid()
```

```
True
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
stations.featureCount()
```

```
21
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
folder = home / "output" / "lena_0_4"
```

Запуск. Строка длинная, потому что параметров четырнадцать; после **Enter** QGIS замрёт примерно на полторы минуты:

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": note, "FOLDER": str(folder)})
```

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

Восемь файлов: шесть результатов, из них сетка — тремя файлами. Отчёт:

```python
print((folder / "run_report.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.4.dev0, algorithm linereach:municipality
run: 2026-12-29T01:22:23+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
boundary: boundary, 1 features, file boundary.gpkg, SHA-256 ef40b6763ece3f126ffcbc2526438a808793e91a2a3df955aff1d135a724a334
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 6996b0c0078f930f5e487b904fd6ccbc58d02bd0dfccec38538b40447f77afa4; dwellings field numberOfDwellings
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659; conductors inside substations left out: 0
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659; conductors inside substations left out: 0
roads: osm_lines, features not counted, file asturias-latest.osm.pbf, SHA-256 de3596125e030686ad867f56065e668d8f038eae267aef0a519ce89e519d93f5
fire stations: fire_stations, 21 features, file fire_stations.csv, SHA-256 e3d209c8fb64d1a3ae759d626005b5497e2a1852a0f359063023a105695ccd26; service SEPA
sub-areas: parishes, 24 features, file parishes.gpkg, SHA-256 87b838df987629c7bbb1ea893e0ccc698e81b44f3b3cd8648bebea5abf8dd731; name field topo_ofi
settings: margin 20000 m, line section 500 m, grid cell 1000 m in EPSG:3035, numbers below 5 buildings not shown
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
settings: config/road_speeds.csv, SHA-256 e30a61f18014cb29e6e6c0fe69715ed11f3357e9e8e73e086114fe35911d4a61
settings: config/urgency_matrix.csv, SHA-256 020aec63c2ebfeeda4a9dfdcbbf2efbcb56af45d8e3f384cd4af590fa3497e80
result: buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
result: travel time: stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']; 22898 road segments, 296565 nodes, 584214 edges; buildings with a travel time: 4183
result: urgency: class 1: not shown, class 2: not shown, class 3: 184 buildings, 284 dwellings, class 4: 504 buildings, 584 dwellings, class 5: 3456 buildings, 7287 dwellings
result: line sections: 1011 of at most 500 m, 219 with buildings near them; buildings near a line: 1573
result: grid: 97 cells with residential buildings, 79 shown
result: table by sub-area: 125 rows, 55 hidden
result: completeness, lines_btn: on 2 of 2 layers 175.1 km, on 1 of 2 layers 27.4 km
result: completeness, lines_osm: on 2 of 2 layers 176.4 km, on 1 of 2 layers 28.8 km
files: ['buildings.gpkg', 'sections.gpkg', 'grid.gpkg', 'grid_urgency.tif', 'grid_dwellings.tif', 'table_by_subarea.csv', 'completeness.gpkg', 'run_report.txt']
```

Строка `run` у каждого запуска своя. Прочитаем отчёт по частям.

Входы. У каждого слоя названы файл и его контрольная сумма, у дорог вместо числа объектов стоит `features not counted`, у пожарных частей назван файл CSV: это третья правка кирпичика 6. У обоих слоёв линий `conductors inside substations left out: 0`.

Итоги. 4183 здания, по интервалам 53, 175, 395, 950 и 2610. Три части SEPA днём и они же ночью; время есть у всех 4183 зданий. Классы 1 и 2 не показаны, в классе 3 — 184 здания и 284 жилища. 1011 участков, у 219 из них рядом есть дома; домов у линий 1573. В сетке 97 ячеек, показаны 79. В таблице 125 строк, скрыто 55. Все эти числа мы уже получали скриптами, по одному.

Строки `completeness` новые: скрипт полноты сравнивал три карты, а запуск считал по двум слоям линий, которые мы дали. На обеих картах лежит 175,1 км линий BTN и 176,4 км линий OpenStreetMap; только на своей — 27,4 и 28,8 км.

**Коротко:** один запуск записал в папку шесть результатов и отчёт; числа отчёта совпадают с итогами скриптов.

## Проверяем результат вторым способом

Совпадение итогов ещё не значит, что совпало каждое здание. Сравним результаты плагина с результатами скриптов объект за объектом. Скрипты — независимый расчёт: они писались раньше и по одному.

**Здания.** Новый слой и слой срочности зданий `buildings_urgency` из проекта:

```python
new = QgsVectorLayer(f"{folder / 'buildings.gpkg'}|layername=buildings", "new_buildings", "ogr")
```

```python
new.featureCount()
```

```
4183
```

```python
old = project.mapLayersByName("buildings_urgency")[0]
```

```python
by_id = {f["localId"]: f for f in old.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

Для сравнения кадастровый номер годится: он есть в обоих слоях. Расстояние:

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in new.getFeatures())
```

```
0.004999104114972397
```

Полсантиметра: скрипт хранил расстояние с двумя знаками после запятой. Интервал:

```python
sum(1 for f in new.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

Время днём и ночью:

```python
max(abs(f["minutes_day"] - by_id[f["localId"]]["minutes_day"]) for f in new.getFeatures())
```

```
0.0
```

```python
max(abs(f["minutes_night"] - by_id[f["localId"]]["minutes_night"]) for f in new.getFeatures())
```

```
0.0
```

Класс срочности и номер участка:

```python
sum(1 for f in new.getFeatures() if f["urgency"] != by_id[f["localId"]]["urgency"])
```

```
0
```

```python
sum(1 for f in new.getFeatures() if f["section"] != by_id[f["localId"]]["section"])
```

```
0
```

**Участки.** Сравниваем по номеру участка число домов, жилищ и класс:

```python
new_sections = QgsVectorLayer(f"{folder / 'sections.gpkg'}|layername=line_sections", "new_sections", "ogr")
```

```python
old_sections = {f["section"]: f for f in project.mapLayersByName("line_sections")[0].getFeatures()}
```

```python
new_sections.featureCount(), len(old_sections)
```

```
(1011, 1011)
```

```python
sum(1 for f in new_sections.getFeatures() if [f["buildings"], f["dwellings"], f["urgency"]] != [old_sections[f["section"]][name] for name in ["buildings", "dwellings", "urgency"]])
```

```
0
```

**Сетка.** По имени ячейки:

```python
new_grid = QgsVectorLayer(f"{folder / 'grid.gpkg'}|layername=grid_1km", "new_grid", "ogr")
```

```python
old_grid = {f["cell"]: f for f in project.mapLayersByName("grid_1km")[0].getFeatures()}
```

```python
new_grid.featureCount(), len(old_grid)
```

```
(97, 97)
```

```python
sum(1 for f in new_grid.getFeatures() if [f["buildings"], f["dwellings"], f["urgency"]] != [old_grid[f["cell"]][name] for name in ["buildings", "dwellings", "urgency"]])
```

```
0
```

```python
raster = QgsRasterLayer(str(folder / "grid_urgency.tif"), "new_urgency")
```

```python
raster.width(), raster.height(), raster.crs().authid()
```

```
(17, 23, 'EPSG:3035')
```

**Таблица.** Читаем оба файла CSV списками строк; после каждого блока `with` — **Enter** на пустой строке:

```python
import csv
```

```python
with open(folder / "table_by_subarea.csv", encoding="utf-8", newline="") as f:
    new_rows = list(csv.DictReader(f))
```

```python
with open(home / "output" / "table_by_parish.csv", encoding="utf-8", newline="") as f:
    old_rows = list(csv.DictReader(f))
```

```python
len(new_rows), len(old_rows)
```

```
(125, 125)
```

```python
new_rows[2]
```

```
{'sub_area': 'CABEZÓN', 'band': '3', 'band_label': 'close', 'buildings': '9', 'dwellings': '9', 'hidden': 'no'}
```

Ключ сравнения — название прихода и интервал. Строка «вне всех приходов» в старой таблице называлась `outside every parish`, в новой — `outside every sub-area`; `replace` приводит одно к другому:

```python
old_cells = {(row["parish"].replace("parish", "sub-area"), row["band"]): [row["buildings"], row["dwellings"], row["hidden"]] for row in old_rows}
```

```python
sum(1 for row in new_rows if old_cells[(row["sub_area"], row["band"])] != [row["buildings"], row["dwellings"], row["hidden"]])
```

```
0
```

**Полнота.** Запуск считал по двум картам, скрипт — по трём, и сравнить их напрямую нельзя. Но функцию можно вызвать и отдельно, с тремя слоями, как делал скрипт; ждать около минуты:

```python
three = [layer_of["lines_btn"], layer_of["lines_osm"], layer_of["lines_ideas"]]
```

```python
layer, kilometres = results.completeness(three, layer_of["boundary"], 10, 10)
```

```python
layer.featureCount()
```

```
63605
```

```python
{key: round(value, 1) for key, value in sorted(kilometres.items())}
```

```
{('lines_btn', 1): 10.5, ('lines_btn', 2): 41.2, ('lines_btn', 3): 150.8, ('lines_ideas', 1): 47.1, ('lines_ideas', 2): 28.6, ('lines_ideas', 3): 150.7, ('lines_osm', 1): 18.0, ('lines_osm', 2): 35.7, ('lines_osm', 3): 151.5}
```

63 605 кусков и те же километры, что у скрипта полноты: у BTN на трёх картах 150,8 км, на двух 41,2, только на своей 10,5.

Ни одного расхождения ни в одном из пяти результатов. Перенос не изменил расчёт.

## Кирпичик 11. QGIS 3.44

Тот же архив и тот же запуск во второй версии. QGIS 4.4 не закрываем.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS 3.44 | **Plugins → Manage and Install Plugins… → Installed** → у плагина **Processing** стоит галочка; если её нет, ставим | Processing включён |
| 2 | то же окно | **Install from ZIP** → тот же `linereach.zip` → **Install Plugin** → **Yes** | на несколько секунд появляется сообщение **Plugin installed successfully** |
| 3 | окно Plugins | **Close** | окно закрыто |
| 4 | QGIS 3.44 | **Project → Open…** → `linereach_lena.qgz` | открылся тот же проект; сохранять его в 3.44 не будем |
| 5 | QGIS 3.44 | **Plugins → Python Console** | открылась консоль Python QGIS 3.44 |

```{figure} ../images/ch10-03-qgis344-plugin-installed.png
:alt: Окно Plugins QGIS 3.44, страница Install from ZIP, сразу после установки: зелёная строка Plugin installed successfully
:width: 80%

Окно Plugins QGIS 3.44, страница Install from ZIP, сразу после установки: зелёная строка Plugin installed successfully.
```

Первый шаг нужен вот зачем. Алгоритмы с приставкой `native:` встроены в сам QGIS. Алгоритмы `gdal:` — среди них `gdal:rasterize`, которым мы пишем растры сетки, — приносит плагин Processing. Если он выключен, расчёт дойдёт почти до конца, запишет три слоя и остановится на первом растре.

В консоли QGIS 3.44:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances', 'linereach:municipality']
```

Те же строки, что в QGIS 4.4, только папка другая:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
```

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
folder = home / "output" / "lena_0_4_qgis344"
```

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": note, "FOLDER": str(folder)})
```

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

Закроем QGIS 3.44: **QGIS → Quit QGIS** на macOS, **Project → Exit QGIS** на Windows и Linux; от сохранения проекта отказываемся.

Возвращаемся в консоль QGIS 4.4. Там `folder` по-прежнему `lena_0_4`.

```python
folder_344 = home / "output" / "lena_0_4_qgis344"
```

```python
report_44 = (folder / "run_report.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344 = (folder_344 / "run_report.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

В отчётах разные только время и версия QGIS. Здания, по десяти полям сразу:

```python
other = QgsVectorLayer(f"{folder_344 / 'buildings.gpkg'}|layername=buildings", "buildings_qgis344", "ogr")
```

```python
by_id = {f["localId"]: f for f in other.getFeatures()}
```

```python
names = ["distance_m", "line_source", "band", "minutes_day", "station_day", "minutes_night", "station_night", "access_m", "urgency", "section"]
```

```python
sum(1 for f in new.getFeatures() if [f[name] for name in names] != [by_id[f["localId"]][name] for name in names])
```

```
0
```

Таблица, файл целиком:

```python
(folder / "table_by_subarea.csv").read_text(encoding="utf-8") == (folder_344 / "table_by_subarea.csv").read_text(encoding="utf-8")
```

```
True
```

**Коротко:** в QGIS 3.44 тот же архив дал тот же отчёт, те же значения у всех 4183 зданий и ту же таблицу.

## Версия 0.4

Один запуск плагина даёт все шесть результатов задания, в двух версиях QGIS, с теми же числами. Это версия 0.4.

**Правки: файл описания плагина.** Откроем `linereach/metadata.txt`. Правок две.

*Зачем.* Описание говорит только о расстоянии, а плагин умеет больше; номер версии перестаёт быть «в работе».

*Где.* Строка, которая начинается с `about=`, и строка `version=`.

Было, начало строки `about`:

```ini
about=For one municipality: the distance from every residential building to the nearest overhead power line, the distance band and a run report. Everything that depends on the place is an input.
```

Стало:

```ini
about=For one municipality, in one run: residential buildings with the distance to the nearest overhead power line, the travel time of a fire engine and an urgency class; line sections with the buildings near them; a table by sub-area; a 1 km grid with no individual buildings; a completeness map of the line data; a run report. Everything that depends on the place is an input.
```

*Что изменилось.* Первое предложение строки. Второе предложение, `Everything that depends on the place is an input.`, и третье, о последствиях и вероятности, остаются как были; строка по-прежнему одна.

Было:

```ini
version=0.4.dev0
```

Стало:

```ini
version=0.4
```

**Правки: README.** Откроем `linereach/README.md`. Правок три.

**Первая: два файла настроек.**

*Зачем.* В папке `config` четыре файла, а в таблице названы два.

*Где.* Таблица файлов, под строкой `config/road_speeds.csv`.

Было:

```markdown
| `config/road_speeds.csv` | road speeds |
```

Стало:

```markdown
| `config/road_speeds.csv` | road speeds |
| `config/urgency_matrix.csv` | urgency matrix: distance band and travel-time band give the urgency class |
| `config/checks.csv` | settings of the checks: sample sizes, thresholds and seeds |
```

**Вторая: два новых модуля.**

*Где.* Та же таблица, между строками `linereach_algorithm.py` и `linereach_plugin.py`.

Было:

```markdown
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
```

Стало:

```markdown
| `linereach_results.py` | the results: one function for each calculation that works with layers |
| `linereach_municipality.py` | the Processing algorithm "All results for one municipality" |
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
```

**Третья: строка о версии.**

*Где.* Раздел `## Status`, единственный абзац.

Было, у нас:

```markdown
Version 0.3 is complete (27 December 2026, `CHANGELOG.md`): distance, band, travel time and urgency class for every residential building, and line sections with the buildings near them. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Стало:

```markdown
Version 0.4 is complete (<date>, `CHANGELOG.md`): all six outputs of the specification for one municipality in one run of the plugin, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Вместо `<date>` — день, когда сделано сравнение; у нас `29 December 2026`.

**Правки: журнал изменений.** Откроем `linereach/CHANGELOG.md`.

*Где.* Под заголовком `# Changelog`, перед разделом `## 0.3`. Вставляем новый раздел; после него одна пустая строка.

```markdown
## 0.4, <date>

The fourth version. It is not a release. The tool is a QGIS plugin, installed from a ZIP file in QGIS 3.44 and 4.x. One algorithm, "All results for one municipality", gives all six outputs of the specification in one run: the buildings with distance, band, travel time and urgency class; the line sections; the table by sub-area; the grid of zones with no individual buildings, as a layer and as two rasters; the completeness map of the line data; the run report. Lines that OpenStreetMap tags as conductors inside substations (`line=busbar`, `line=bay`) are left out and counted in the run report. The version of the tool is written in one place, `metadata.txt`. For Lena the run gives the same numbers as the separate calculations before it, in both versions of QGIS.
```

Сохраним три файла.

**Записываем в историю и собираем архив версии.**

```
git add metadata.txt README.md CHANGELOG.md
git commit -m "Version 0.4: all six outputs in one run of the plugin"
git push
```

Архив с прошлого шага снова переносим в `output/archive`, тоже с датой в имени, собираем новый той же командой `git archive` и ставим его в QGIS 4.4 через **Install from ZIP**. В консоли QGIS 4.4:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4'
```

```python
[algorithm.displayName() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['Distance to power lines', 'All results for one municipality']
```

Плагин версии 0.4 стоит. Отчёты в папках результатов записаны версией `0.4.dev0`, и так и должно быть: версия объявлена после проверки, а не до неё.

## Что мы показываем, а что нет

Папка результатов остаётся у того, кто запускал инструмент: в `buildings.gpkg` каждая строка — конкретный дом. Наружу идут сетка, таблица с закрытыми малыми числами и карта полноты. Отчёт о запуске тоже можно показывать: числа классов, за которыми меньше пяти зданий, в нём не названы.

## Это интересно

Имя `layername=lines` в строке, которой мы открываем дороги, не случайное. Выгрузка OpenStreetMap в формате `.osm.pbf` — один файл, но QGIS видит в нём пять слоёв: `points`, `lines`, `multilinestrings`, `multipolygons` и `other_relations`. Дороги, реки, железные дороги и линии электропередачи лежат в одном слое `lines` и различаются только тегами. Поэтому один и тот же слой мы давали алгоритму как дороги, и из него же когда-то выбрали линии `power=line`.

## Секреты программиста

**Функция не знает, где она.** Ни имени слоя, ни пути к файлу, ни названия поля внутри функции нет: всё пришло аргументами. Такую функцию можно вызвать на любом муниципалитете и проверить отдельно, как мы вызвали `completeness` с тремя картами.

**Перенос проверяют сравнением.** Старый результат — лучшая проверка нового кода: если после переноса у 4183 зданий не изменилось ничего, перенос сделан верно. Поэтому скрипты и их результаты мы не убираем.

**Повтор выносят в помощника.** `add_field` и `fill_fields` заменили два десятка одинаковых вызовов. Ошибку в таком вызове теперь можно сделать только в одном месте.

**Ничего не затирать.** Алгоритм пишет только новые файлы и останавливается, если имя занято. Потерять результат прошлого запуска дороже, чем дать новую папку.

**Сначала прочитать, потом ставить.** `py_compile` за секунду находит то, что иначе нашлось бы после коммита, архива и установки.

## Новые термины

| Термин | Что это |
|---|---|
| модуль результатов, `linereach_results.py` | функции расчётов, которые работают со слоями |
| модуль общего алгоритма, `linereach_municipality.py` | алгоритм «All results for one municipality» |
| папка результатов | папка, в которую один запуск пишет шесть результатов и отчёт |
| проводники подстанций | линии OpenStreetMap с тегом `line=busbar` или `line=bay`; в расчёт не идут |
| `coalesce` | функция выражений QGIS: первое непустое из значений |
| функция внутри функции | помощник, который виден только там, где написан, и видит имена внешней функции |
| `decodeUri` | метод QGIS: разбирает источник слоя на части; путь к файлу — под ключом `"path"` |
| `NoThreading` | флаг алгоритма: выполнять только в главном потоке программы |
| параметр-слой, параметр-поле, параметр-число, параметр-папка | классы `QgsProcessingParameterVectorLayer`, `...Field`, `...Number`, `...FolderDestination` |
| `py_compile` | модуль Python: проверить, что файл читается, не выполняя его |
| круговой импорт | два модуля берут друг друга в заголовках, и ни один не может быть дочитан |

## Возможные ошибки

**`IndentationError` или `SyntaxError` от `py_compile`** — в названной строке лишний или пропущенный отступ. Чаще всего это первая строка вставленной части: курсор при вставке стоял не в первой колонке, и строка получила отступ дважды. Сверьте начало части с уроком.

**Плагин не включается, последняя строка сообщения `ModuleNotFoundError: No module named 'linereach.linereach_results'` (или `linereach.linereach_municipality`)** — новый файл не записан в историю и не попал в архив. Проверьте `git status`.

**`ImportError: cannot import name ... (most likely due to a circular import)`** — строка `from .linereach_municipality import Municipality` стоит в заголовке модуля алгоритма, а не внутри метода `loadAlgorithms`.

**`QgsProcessingException: ... already holds [...]: give an empty folder`** — в папке результатов остались файлы прошлого запуска. Перенесите папку в `output/archive` или дайте другое имя папки.

**`QgsProcessingException: no station of SEPA within 20.0 km of the boundary`** — в таблице частей нет частей этой службы рядом с муниципалитетом, или название службы написано иначе, чем в поле `service`.

**`QgsProcessingException: the boundary has 0 features, expected exactly 1`** — слой границы пуст или в нём несколько полигонов.

**`IndexError: list index out of range` при сравнении** — в проекте нет слоя результата скрипта. Добавьте его из файла `output/buildings.gpkg`, `output/sections.gpkg` или `output/grid.gpkg`.

**`NameError: name 'project' is not defined`** (или `home`, `layer_of`, `folder`, `new`) — консоль или QGIS закрывали, и имена пропали. Введите заново строку, в которой имя появилось.

**В группе LineReach один алгоритм** — QGIS выполняет прежнюю копию плагина. Команда `git archive` берёт файлы из последней записи в истории, а не из папки: если архив собран до `git commit`, в нём прежний плагин. Проверьте `git status`, запишите изменения, соберите архив заново и поставьте его.

**`QgsProcessingException: Error: Algorithm gdal:rasterize not found`** — выключен плагин Processing: алгоритмы `gdal:` приносит он. Расчёт к этому времени уже записал три слоя. Включите Processing в окне Plugins, перенесите папку результатов с тремя файлами в `output/archive` и запустите заново.

## Проверьте на своих данных

- В отчёте о запуске у каждого входного слоя назван ваш файл; у дорог и у таблицы частей тоже.
- Каждое число строк `result` вы уже видели в итогах своих скриптов.
- Все пять сравнений со слоями скриптов дают ноль расхождений; расстояние отличается не больше чем на полсантиметра.
- Две версии QGIS дали один и тот же отчёт, кроме строк `run` и `QGIS`.

## Три вопроса

1. Почему функции модуля результатов различают здания по `feature.id()`, а не по `localId`, хотя сравнение со скриптами мы сделали по `localId`?

:::{dropdown} Ответ
`localId` — поле испанского кадастра, у зданий из другого источника его нет, а инструмент должен работать на любых слоях. `id()` есть у объекта любого слоя. Для сравнения двух результатов по одним и тем же зданиям Lena `localId` годится: он есть в обоих слоях и не зависит от порядка объектов.
:::

2. Что случится, если запустить алгоритм второй раз с той же папкой результатов?

:::{dropdown} Ответ
Запуск остановится на проверке входа с сообщением, что папка уже содержит файлы результатов. Алгоритм пишет только новые файлы и ничего не затирает.
:::

3. Зачем значение тега обёрнуто в `coalesce(..., '')`?

:::{dropdown} Ответ
У обычной линии тега `line` нет, значение пустое, и сравнение пустого значения со списком даёт не «да» и не «нет». Такая линия не прошла бы фильтр и выпала бы из расчёта. `coalesce` подставляет вместо пустого значения пустой текст, а он точно не `busbar` и не `bay`.
:::

## Три задания

1. У слоя линий, подготовленного вручную, тег записан в обычном поле `line`. Какое выражение построит для него `overhead_filter`? Проверьте на пустом слое в памяти.

:::{dropdown} Ответ
Слой без объектов, но с полем `line`:

```python
by_hand = QgsVectorLayer("LineString?crs=EPSG:25830&field=name:string(20)&field=line:string(20)", "by_hand", "memory")
```

```python
results.overhead_filter(by_hand)
```

```
'coalesce("line", \'\') NOT IN (\'busbar\', \'bay\')'
```

Поле названо прямо, без `hstore_to_map`.
:::

2. У скольких ячеек новой сетки самый срочный класс — третий?

:::{dropdown} Ответ
Сумма по условию по слою `new_grid`:

```python
sum(1 for f in new_grid.getFeatures() if f["urgency"] == 3)
```

```
24
```
:::

3. Сколько строк новой таблицы скрыто и сколько в таблице разных частей муниципалитета?

:::{dropdown} Ответ
По списку строк `new_rows`:

```python
sum(1 for row in new_rows if row["hidden"] == "yes")
```

```
55
```

```python
len({row["sub_area"] for row in new_rows})
```

```
25
```

55 скрытых строк — то же число, что в отчёте о запуске. Частей 25: двадцать четыре прихода и строка «вне всех приходов».
:::

## Источники

1. LineReach: задание `docs/SPEC.md` (раздел 3 — всё, что зависит от места, приходит на вход; раздел 5 — шесть результатов; раздел 9 — приёмка), план версий `docs/ROADMAP.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach: допущения `docs/ASSUMPTIONS.md`, A4: линии `line=busbar` и `line=bay` — проводники внутри подстанций, исключаются.
3. Administración del Principado de Asturias, Unidades Administrativas, 2026 (Origen de los datos: Administración del Principado de Asturias, CC BY 4.0).
4. Dirección General del Catastro, INSPIRE Buildings, Lena, выпуск 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
5. Instituto Geográfico Nacional, BTN, тема «Energia», выпуск 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
6. OpenStreetMap, выгрузка Geofabrik для Asturias, данные до 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
7. QGIS Documentation, User Manual, «List of functions»: `coalesce` возвращает первое значение из списка, которое не равно NULL. Открыта 28.12.2026. <https://docs.qgis.org/latest/en/docs/user_manual/expressions/functions_list.html>
8. QGIS 4.4.0, встроенная документация PyQGIS, прочитана 28.12.2026: `QgsProviderRegistry.decodeUri` (части источника слоя, ключ `path`), `Qgis.ProcessingAlgorithmFlag.NoThreading` (алгоритм нельзя выполнять в фоновом потоке), `QgsProcessingParameterFolderDestination`.
9. Ответы получены у нас 28 и 29.12.2026: консоль — QGIS 4.4.0 и QGIS 3.44.16 (macOS); проверка чтения и тесты — Python из QGIS 4.4.0 в терминале VS Code.
