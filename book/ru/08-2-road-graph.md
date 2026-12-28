---
title: "Граф дорог и кратчайшее время"
---

## Где мы остановились

У нас есть всё сырьё для времени доезда. Таблица частей `data/fire_stations.csv`: 21 пожарная часть Asturias, у каждой служба, часы дежурства, точка и источник. Для Lena в пределах 20 км от границы стоят три части SEPA: Mieres, Proaza и San Martín del Rey Aurelio. Слой дорог `roads` в файле `output/roads.gpkg`: 22 197 отрезков вокруг Lena, у каждого класс, скорость `speed_kmh`, минуты `minutes` и тег одностороннего движения `oneway`.

Но минуты отдельных отрезков ещё не время доезда. Пожарная машина едет не по одному отрезку, а по цепочке из сотен отрезков, и из всех возможных цепочек ей нужна самая быстрая. Сегодня мы научим компьютер находить такую цепочку.

Файлы урока. Новых имён пять:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| граф дорог | **граф** | дороги, превращённые в узлы и рёбра: живёт только в памяти, пока работает скрипт |
| модуль `qgis.analysis` | **библиотека сетевого анализа** | часть QGIS, которая строит граф из слоя линий и ищет кратчайшие пути |
| `linereach_lena/scripts/08_02_travel_time.py` | **скрипт времени** | новый скрипт: время от ближайшей части до каждого узла дорог, днём и ночью |
| слой `road_times` в `output/roads.gpkg` | **слой времени** | новый слой: точка на каждом узле дорог, минуты и ближайшая часть днём и ночью |
| слой `route_check` | **проверочный маршрут** | временный слой: один самый долгий маршрут в Lena, для проверки вручную |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Расстояние до линий посчитано для всех 4183 жилых зданий Lena. Для времени доезда мы собрали части и дороги. Сегодня — кратчайшее время по дорогам от ближайшей части до каждой точки дорожной сети. Дальше останется путь от дороги до самого дома и проверка времени независимым сервисом маршрутов; тогда в первом результате инструмента не будет хватать только класса срочности.

Код урока — слой QGIS: граф строит библиотека QGIS, а наши правила (какая служба, какой запас, какие части ночью) приходят из таблицы частей и из настроек скрипта.

В папке инструмента `linereach` сегодня меняется один документ: допущения `docs/ASSUMPTIONS.md`.

## Подготовка

Перезапускать QGIS не нужно: ядро сегодня не меняется. Откроем проект `linereach_lena.qgz` и консоль Python.

```python
project = QgsProject.instance()
```

Нужны слои `roads` и `boundary`:

```python
[name for name in ["roads", "boundary"] if not project.mapLayersByName(name)]
```

```
[]
```

Пустой список: оба слоя в проекте. Если в ответе есть имя, добавим слой из файла, где его сохранил скрипт:

```python
for name, file_name in [("roads", "roads.gpkg"), ("boundary", "boundary.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке. Если файла `roads.gpkg` нет, сначала запустим скрипт дорог `08_01_roads.py`, а если нет `boundary.gpkg` — скрипт зон `04_04_zones.py`.

Классы библиотеки сетевого анализа консоль уже знает: при запуске она подключает модуль `qgis.analysis` целиком. Строку импорта всё равно выполним: в скрипте она обязательна, и по ней видно, какие пять классов понадобятся сегодня:

```python
from qgis.analysis import QgsGraph, QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
```

Что делает каждый, разберём по ходу урока.

## Что мы хотим узнать

Сколько минут едет пожарная машина от ближайшей части до каждой точки дорог Lena и какая часть ближайшая, днём и ночью.

Картина урока:

```
roads layer: 22,197 segments with speed_kmh and oneway
        |
        |  QgsVectorLayerDirector + QgsNetworkSpeedStrategy + QgsGraphBuilder
        v
graph: nodes (road ends and bends) and edges (pieces of road), each edge costs seconds
        |
        |  stations tied to the nearest road;  QgsGraphAnalyzer.dijkstra from each station
        v
seconds from each station to every node
        |
        |  the smallest of the stations, by day (all) and by night (staffed 24 h)
        v
road_times layer: minutes and the nearest station at every node
        |
        v
check: the longest route in Lena rebuilt and its minutes counted again from the roads layer
```

Схема читается сверху вниз. Вверху слой дорог. Три класса библиотеки превращают его в граф: узлы — концы и изгибы дорог, рёбра — куски дороги между ними, и у каждого ребра есть цена — секунды проезда. Части привязываются к ближайшей дороге, и от каждой части алгоритм Дейкстры находит самое быстрое время до каждого узла. Для каждого узла берём меньшее из времён всех частей — днём из всех частей, ночью только из круглосуточных. Результат — слой времени. Внизу проверка: самый долгий маршрут в Lena восстанавливаем и считаем его минуты заново, прямо по слою дорог.

По шагам:

1. **Граф и Дейкстра на маленьком примере.** Четыре узла, ответ считаем вручную, потом компьютером.
2. **Граф из слоя дорог.** Направление движения, скорость, привязка части.
3. **Время от одной части.** Куда можно доехать и за сколько.
4. **Ближайшая из нескольких частей.** День и ночь.
5. **Скрипт времени** и проверка одного маршрута вручную.

Новое умение урока — искать кратчайший по времени путь в дорожной сети. Это новая мысль, поэтому начнём с примера, который можно проверить в уме.

Проверка урока: на маленьком графе ответы совпадают с ручным расчётом; у самого долгого маршрута в Lena минуты из графа и минуты, посчитанные по слою дорог, совпадают до нескольких секунд.

## Данные урока

Новых данных нет.

| Слой или файл | Где | Что в нём |
|---|---|---|
| `roads` | `output/roads.gpkg` | 22 197 отрезков дорог OpenStreetMap в зоне 20 км, поля `highway`, `maxspeed`, `oneway`, `speed_kmh`, `minutes`; EPSG:25830 |
| `boundary` | `output/boundary.gpkg` | граница Lena, EPSG:25830 |
| `fire_stations.csv` | `linereach_lena/data` | 21 часть: служба, часы, точка, источник |

## Кирпичик 1. Граф и Дейкстра на маленьком примере

**Что такое граф.** Представим дорожную карту, с которой убрали всё, кроме перекрёстков и дорог между ними. Перекрёсток — **узел**. Кусок дороги между двумя узлами — **ребро**. У каждого ребра есть **цена**: сколько стоит по нему проехать. Для нас цена — время. Такую схему называют **граф**.

Возьмём маленький граф, четыре узла A, B, C и D:

```
        C ---------- 7 ---------- D
       / \                       /
      2   2                     4
     /     \                   /
    A --5-- B ----------------
```

Схема читается так. От A до B прямая дорога за 5 минут. От A до C — 2 минуты, от C до B — 2 минуты. От B до D — 4 минуты, от C до D — 7 минут. Все дороги двусторонние.

Как быстрее всего добраться из A в каждый узел? В уме:

| Узел | Пути | Самый быстрый |
|---|---|---|
| A | стоим на месте | 0 |
| C | A–C: 2 | 2 |
| B | A–B: 5; A–C–B: 2 + 2 = 4 | 4, через C |
| D | A–B–D: 5 + 4 = 9; A–C–B–D: 4 + 4 = 8; A–C–D: 2 + 7 = 9 | 8, через C и B |

Две вещи видны уже здесь. Прямая дорога не всегда самая быстрая: в B быстрее через C. И самый быстрый путь в D начинается с самого быстрого пути в B: лучший путь состоит из лучших кусков.

**Алгоритм Дейкстры** делает этот перебор по порядку и не проверяет лишнего [1]. Он идёт от начального узла волной. Сначала знает только начало: 0. Потом смотрит на все рёбра от тех узлов, время до которых уже окончательно известно, и выбирает узел, до которого ближе всего. Этот узел становится известным, и волна идёт дальше. Узлы становятся известными в порядке времени: A (0), C (2), B (4), D (8). Для каждого узла алгоритм запоминает ещё и ребро, по которому в него пришёл, — так потом можно восстановить весь путь.

Построим этот граф в QGIS. `QgsGraph` — пустой граф [2]. Узлы добавляем с точками (координаты здесь условные, для порядка), рёбра — по номерам узлов: A — 0, B — 1, C — 2, D — 3.

```python
toy = QgsGraph()
```

```python
for x, y in [(0, 0), (2, 0), (1, 1), (3, 1)]:
    vertex = toy.addVertex(QgsPointXY(x, y))

```

После строки цикла нажимаем **Enter** ещё раз, на пустой строке: так консоль узнаёт, что цикл закончен. `addVertex` добавляет узел и возвращает его номер. Номер мы кладём в имя `vertex`, иначе консоль печатала бы его на каждом шаге цикла.

```python
for start, end, minutes in [(0, 1, 5), (0, 2, 2), (2, 1, 2), (1, 3, 4), (2, 3, 7)]:
    edge = toy.addEdge(start, end, [minutes])
    edge = toy.addEdge(end, start, [minutes])

```

Ребро в графе QGIS одностороннее: из одного узла в другой. Двустороннюю дорогу записываем двумя рёбрами, туда и обратно. Цена ребра — в квадратных скобках, списком: у одного ребра может быть несколько цен, например время и длина; у нас одна.

```python
toy.vertexCount(), toy.edgeCount()
```

```
(4, 10)
```

Четыре узла и десять рёбер: пять дорог, каждая в две стороны.

```python
toy_tree, toy_cost = QgsGraphAnalyzer.dijkstra(toy, 0, 0)
```

`QgsGraphAnalyzer.dijkstra(граф, начальный узел, номер цены)` [2]. Начинаем из узла 0 (A), цена номер 0 — единственная. Ответ — две таблицы, по одному числу на каждый узел:

```python
toy_cost
```

```
[0.0, 4.0, 2.0, 8.0]
```

Время до A, B, C и D: 0, 4, 2 и 8 — как в нашей таблице.

```python
toy_tree
```

```
[-1, 4, 2, 6]
```

Вторая таблица — **дерево путей**: для каждого узла номер ребра, по которому в него пришли. У начального узла такого ребра нет: −1. Номера рёбер — в порядке добавления, от 0. По ребру можно узнать, из какого узла оно идёт:

```python
toy.edge(toy_tree[3]).fromVertex(), toy.edge(toy_tree[1]).fromVertex()
```

```
(1, 2)
```

В D (узел 3) пришли из B (узел 1), а в B — из C (узел 2). Идя так назад, получаем весь путь: D ← B ← C ← A. Это тот самый путь за 8 минут.

**Коротко:** граф — узлы и рёбра с ценой; `dijkstra` даёт время от начального узла до каждого узла и дерево путей, по которому путь восстанавливается назад.

## Кирпичик 2. Граф из слоя дорог

Строить граф дорог вручную, ребро за ребром, не нужно: это делают три класса библиотеки [2].

**Директор** `QgsVectorLayerDirector` читает слой линий и решает, как по каждой линии можно ехать. Для этого ему нужно поле направления и три значения: что значит «по направлению линии», «против» и «в обе стороны». У нас это поле `oneway` со значениями OpenStreetMap: `yes` — только по направлению, в котором нарисована линия; `-1` — только против; `no` — в обе стороны [3]. Последний параметр — что делать, если значение пустое: `DirectionBoth`, в обе стороны. В OpenStreetMap тег `oneway` ставят там, где ехать можно только в одну сторону, поэтому дорога без него обычно двусторонняя. Исключения мы записали, когда делали слой дорог: у автомагистрали (`highway=motorway`) и у кольцевой развязки (`junction=roundabout`) одностороннее движение подразумевается само собой, и тег `oneway` на них необязателен [3]. Директор смотрит только в поле `oneway`: ни класс дороги, ни тег `junction` он не читает. Поэтому автомагистраль или кольцевую развязку без тега `oneway` наш граф считает двусторонними. Время от этого может стать только меньше: у графа появляется лишний разрешённый путь, а запрещённым ни один не становится. Для нижней границы времени это ошибка в безопасную сторону.

```python
roads = project.mapLayersByName("roads")[0]
```

```python
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no", QgsVectorLayerDirector.DirectionBoth)
```

`roads.fields().indexOf("oneway")` — номер поля `oneway` в слое: директор просит номер, а не имя.

У одного отрезка в слое значение `reversible` — направление меняют по расписанию. Это не `yes`, не `-1` и не `no`; такой отрезок директор считает двусторонним, как пустой. На один отрезок в зоне 20 км это не влияет на результат заметно, и мы это помним.

**Стратегия** говорит, что считать ценой ребра. `QgsNetworkSpeedStrategy` считает время: длину ребра делит на скорость из поля [2]. Скорость у нас в км/ч, а длина в метрах. Чтобы получить секунды, скорость переводим в метры в секунду: 1 км/ч = 1000 м за 3600 секунд. Этот множитель, `1000 / 3600`, и есть третий параметр. Второй, `0`, — скорость, если поле пустое; пустых скоростей в слое дорог нет: скрипт дорог остановился бы, если бы хоть у одной дороги скорости не было.

```python
director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))
```

**Строитель** `QgsGraphBuilder` собирает граф. Ему нужна система координат слоя.

```python
builder = QgsGraphBuilder(roads.crs())
```

**Привязка части.** Часть стоит не на дороге, а рядом с ней. Чтобы алгоритм знал, откуда начинать, точку части нужно привязать к графу. Это делает сам директор, когда строит граф: каждую дополнительную точку он привязывает к ближайшему узлу или к ближайшему ребру, а ребро в этом месте делит на два и ставит новый узел [2]. Возьмём часть Mieres из таблицы частей и переведём её точку в метры:

```python
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
```

```python
stations = QgsVectorLayer(f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
```

```python
mieres = to_utm.transform(next(station for station in stations.getFeatures() if station["name"] == "Mieres").geometry().asPoint())
```

Теперь построим граф. `makeGraph` получает строителя и список точек для привязки и возвращает список привязанных точек:

```python
tied = director.makeGraph(builder, [mieres])
```

```python
graph = builder.graph()
```

```python
graph.vertexCount(), graph.edgeCount()
```

```
(294340, 579158)
```

294 340 узлов и 579 158 рёбер. Узлов намного больше, чем отрезков в слое дорог: узел стоит не только на перекрёстке, но и на каждом изгибе линии. Рёбер почти вдвое больше узлов, потому что двусторонний кусок дороги — два ребра.

```python
round(tied[0].distance(mieres), 1)
```

```
18.1
```

Точка части привязана к дороге в 18,1 м от самой части. Эти 18 метров от ворот части до дороги в расчёт не входят — пара секунд, мы их не считаем.

**Записываем в допущения.** Граф построен, и одностороннее движение в нём учтено. А в допущениях инструмента всё ещё сказано, что этих правил пока нет. Откроем в VS Code папку инструмента `linereach`, файл `docs/ASSUMPTIONS.md`, раздел `## A6. Travel time is a lower bound`, первое предложение первого абзаца. Из него уходят слова `no one-way rules yet, ` — вместе с запятой и пробелом после неё.

Было:

```markdown
Free roads, one speed per road class, no call handling or turnout time, no one-way rules yet, the building joined to the nearest road in a straight line.
```

Стало:

```markdown
Free roads, one speed per road class, no call handling or turnout time, the building joined to the nearest road in a straight line.
```

Остальные предложения абзаца не трогаем. Строка версии под заголовком файла: номер на единицу больше, дата сегодняшняя; у нас было `Version 0.5`, стало `Version 0.6`.

Сохраним (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и запишем изменение в историю — рабочий круг git в терминале VS Code. Сначала `git status` и `git diff`, потом:

```
git add docs/ASSUMPTIONS.md
git commit -m "Assumption A6: one-way roads are followed"
git push
```

**Коротко:** директор читает слой и направление движения, стратегия делает ценой ребра секунды, строитель собирает граф; части привязываются к ближайшей дороге при постройке графа.

## Кирпичик 3. Время от одной части

```python
tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied[0]), 0)
```

`graph.findVertex(точка)` — номер узла, который стоит в этой точке: начинаем с узла привязки части Mieres. Секунды до каждого узла — в `cost`. Сколько узлов недостижимы?

```python
len(cost), sum(1 for seconds in cost if seconds == float("inf"))
```

```
(294340, 5516)
```

`float("inf")` — бесконечность: так `dijkstra` отмечает узел, к которому не ведёт ни одна дорога от начала. В документации это значение названо DOUBLE_MAX, «самое большое число» [2]; у нас в QGIS 4.4 это именно `inf` — по нему мы их и посчитали. Недостижимы 5516 узлов из 294 340, 1,9 %. Это кусочки дорог, не соединённые с остальной сетью: например, частная дорога, обрезанная краем зоны 20 км, или дорога, у которой в OpenStreetMap нет общего узла с соседней. Дома у таких дорог понадобится разобрать отдельно, когда будем привязывать к дорогам сами дома.

Время от Mieres до узла у центра Lena. Центр Lena — центроид границы; узел — ближайший к нему:

```python
lena = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
centre = lena.centroid().asPoint()
```

```python
node = min(range(graph.vertexCount()), key=lambda i: graph.vertex(i).point().distance(centre))
```

`range(graph.vertexCount())` — номера всех узлов; `min(…, key=…)` выбирает тот, у которого точка ближе всего к центру. `graph.vertex(i).point()` — точка узла `i`.

```python
round(graph.vertex(node).point().distance(centre)), round(cost[node] / 60, 1)
```

```
(263, 20.6)
```

Ближайший узел — в 263 м от центра Lena, и от Mieres до него 20,6 минуты.

**Коротко:** `dijkstra` от узла части даёт секунды до каждого узла; `inf` — сюда не ведёт ни одна дорога.

## Кирпичик 4. Ближайшая из нескольких частей

**Ближайшая — самая быстрая.** Для каждого узла нам нужна не Mieres, а та часть, от которой доехать быстрее всего. Правило простое: запускаем `dijkstra` от каждой части и для каждого узла берём меньшее время. Как в маленьком примере: если бы частей было две, в A и в D, время до C было бы меньшим из «2 от A» и «6 от D» (из D быстрее через B: 4 + 2), то есть 2, и ближайшей для C была бы часть в A.

**День и ночь.** Днём работают все части, ночью — только круглосуточные. Значит, ночное время — то же правило, но меньшее берётся только из круглосуточных частей. Запускать `dijkstra` заново не нужно: времена от каждой части уже посчитаны, меняется только набор частей, из которых выбираем.

Для Lena это три части SEPA, и все три круглосуточные (по таблице частей). Значит, ночью для Lena ответ будет тем же, что днём. Код при этом всё равно считает оба: в другом муниципалитете рядом может оказаться часть, которая ночью закрыта, например Caso или Somiedo.

Всё это делает скрипт времени: выбирает части по правилам, которые мы проверяли с таблицей частей (ответственная служба, запас 20 км), строит граф, привязывает все выбранные части, считает время от каждой и сохраняет для каждого узла меньшее время днём и ночью и название части.

## В файл скрипта

Создадим в папке `linereach_lena/scripts` файл `08_02_travel_time.py` и впишем:

```python
# Travel time from the nearest fire station to every node of the road graph, by day and by night,
# saved to output/roads.gpkg as the layer road_times.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers roads and boundary in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv).

from pathlib import Path

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateTransform, QgsFeature, QgsGeometry, QgsProject,
                       QgsVectorLayer)

# Take the data
service = "SEPA"                         # the fire service responsible for the municipality
margin_m = 20000                         # stations are taken up to this distance from the boundary
target_crs = "EPSG:25830"

project = QgsProject.instance()
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
output_file = Path(project.homePath()) / "output" / "roads.gpkg"
roads_found = project.mapLayersByName("roads")
boundaries = project.mapLayersByName("boundary")

# Check the input
if not roads_found or not boundaries:
    raise ValueError("the project needs the layers roads and boundary: run the roads and zones scripts first")
roads = roads_found[0]
boundary = boundaries[0]
for layer in [roads, boundary]:
    if layer.crs().authid() != target_crs:
        raise ValueError(f"{layer.name()} is in {layer.crs().authid()}, expected {target_crs}")
for name in ["speed_kmh", "oneway"]:
    if roads.fields().indexOf(name) == -1:
        raise ValueError(f"the layer roads has no field {name}: run the roads script again")
uri = f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326"
stations = QgsVectorLayer(uri, "fire_stations", "delimitedtext")
if not stations.isValid():
    raise ValueError(f"the table {stations_file.name} did not open as a layer")

# Select
municipality = next(boundary.getFeatures()).geometry()
to_utm = QgsCoordinateTransform(stations.crs(), roads.crs(), project)
chosen = {}                              # station name -> (point in metres, staffed 24 h?)
for station in stations.getFeatures():
    point = to_utm.transform(station.geometry().asPoint())
    if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
        chosen[station["name"]] = (point, station["hours"] == "24 h")
if not chosen:
    raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
night_names = [name for name in chosen if chosen[name][1]]
print(f"stations by day: {list(chosen)}")
print(f"stations by night: {night_names}")

# Calculate
director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                  QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))   # cost: seconds
builder = QgsGraphBuilder(roads.crs())
names = list(chosen)
tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
graph = builder.graph()
print(f"graph: {graph.vertexCount()} nodes, {graph.edgeCount()} edges")

seconds = {}                             # station name -> seconds to every node
for name, tied in zip(names, tied_points):
    print(f"  {name}: tied to the road {tied.distance(chosen[name][0]):.1f} m from the station")
    tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
    seconds[name] = cost


def nearest(node: int, station_names: list[str]) -> tuple[float, str | None]:
    """Minutes from the nearest of these stations to the node, and its name; inf if no road leads there."""
    best = min((seconds[name][node], name) for name in station_names)
    if best[0] == float("inf"):
        return float("inf"), None
    return best[0] / 60, best[1]


road_times = QgsVectorLayer(f"Point?crs={target_crs}&field=minutes_day:double&field=station_day:string"
                            "&field=minutes_night:double&field=station_night:string", "road_times", "memory")
features = []
unreachable = 0
for node in range(graph.vertexCount()):
    minutes_day, station_day = nearest(node, names)
    if station_day is None:
        unreachable += 1
        continue
    minutes_night, station_night = nearest(node, night_names) if night_names else (float("inf"), None)
    feature = QgsFeature(road_times.fields())
    feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
    feature.setAttributes([minutes_day, station_day,
                           minutes_night if station_night else None, station_night])
    features.append(feature)
road_times.dataProvider().addFeatures(features)

# Check the result
if road_times.featureCount() + unreachable != graph.vertexCount():
    raise ValueError("some nodes were lost")
inside = [f for f in road_times.getFeatures() if municipality.contains(f.geometry())]
print(f"road_times: {road_times.featureCount()} nodes reached, {unreachable} nodes no road leads to")
print(f"nodes inside the municipality: {len(inside)}, "
      f"longest time by day {max(f['minutes_day'] for f in inside):.1f} min")

# Save
processing.run("native:package", {
    "LAYERS": [road_times],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {road_times.name()}")

if project.mapLayersByName("road_times"):
    print("the project already has the layer road_times: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=road_times", "road_times", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer road_times did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: road_times, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Сохраним. Большая часть знакома: выбор частей — те же правила, что мы проверяли в консоли с таблицей частей; граф — те же три класса, что в кирпичике 2 этого урока. Разберём новое:

| Строка | Что делает |
|---|---|
| `service = "SEPA"`, `margin_m = 20000` | настройки скрипта: ответственная служба и запас; для другого муниципалитета меняются здесь, а не в коде ниже |
| `chosen[station["name"]] = (point, station["hours"] == "24 h")` | для каждой выбранной части — точка в метрах и `True`, если часть круглосуточная |
| `night_names = [name for name in chosen if chosen[name][1]]` | части ночного дежурства |
| `director.makeGraph(builder, [chosen[name][0] for name in names])` | граф строится один раз, и к нему сразу привязываются все выбранные части |
| `for name, tied in zip(names, tied_points):` | `zip` идёт по двум спискам сразу: название части и её привязанная точка — в том же порядке, в каком мы отдали точки директору |
| `seconds[name] = cost` | секунды от этой части до каждого узла |
| `def nearest(node, station_names)` | для одного узла: меньшее время из этих частей и название части; `inf` и `None`, если ни одна дорога не ведёт сюда |
| `min((seconds[name][node], name) for name in station_names)` | `min` от пар «время, название» сравнивает сначала время; так вместе с меньшим временем приходит и название части |
| `QgsVectorLayer(f"Point?crs=…&field=minutes_day:double&field=station_day:string…", "road_times", "memory")` | новый слой точек в памяти: после `?` — система координат и поля, имя и тип через двоеточие (`double` — дробное число, `string` — текст) |
| `QgsFeature(road_times.fields())`, `setGeometry`, `setAttributes` | новый объект с полями слоя времени: точка узла и четыре значения в порядке полей |
| `if station_day is None: … continue` | недостижимые узлы в слой не идут, их только считаем |
| `minutes_night if station_night else None` | если ночью ни одна часть не доезжает, поле остаётся пустым, а не бесконечностью |
| `road_times.featureCount() + unreachable != graph.vertexCount()` | каждый узел либо в слое, либо в счёте недостижимых: ни один не потерян |

## Запускаем

Откроем скрипт в редакторе консоли Python и нажмём **Run Script**. Постройка графа и три поиска на почти трёхстах тысячах узлов занимают заметное время.

```
stations by day: ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
stations by night: ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 294341 nodes, 579160 edges
  Mieres: tied to the road 18.1 m from the station
  Proaza: tied to the road 22.0 m from the station
  San Martín del Rey Aurelio: tied to the road 19.8 m from the station
road_times: 288825 nodes reached, 5516 nodes no road leads to
nodes inside the municipality: 36413, longest time by day 42.9 min
saved: roads.gpkg, layer road_times
added to the project: road_times, 288825 features, EPSG:25830
```

Днём и ночью — одни и те же три части. В графе на один узел и два ребра больше, чем когда мы привязывали одну Mieres. Точка, которая ложится на ребро, делит его: это новый узел и два новых ребра, ведь двусторонний кусок дороги — два ребра. Новых точек две, а узел прибавился один; значит, одна из них разделила ребро, а другая пришлась точно на уже существующий узел, и граф от неё не вырос. Все три части привязаны к дорогам в 18–22 м от самих частей. До 288 825 узлов дорога ведёт, до 5516 — нет. Внутри Lena 36 413 узлов, самый долгий путь до узла в Lena — 42,9 минуты.

Какая часть ближайшая для узлов Lena? Скрипт оставил в консоли список `inside` — узлы внутри муниципалитета:

```python
{feature["station_day"] for feature in inside}
```

```
{'Mieres'}
```

Для каждого из 36 413 узлов Lena ближайшая часть — Mieres. Proaza и San Martín del Rey Aurelio, хотя и стоят в пределах 20 км, до узлов Lena по дорогам всегда дальше. Типичное время — середина отсортированного списка, **медиана**:

```python
round(sorted(feature["minutes_day"] for feature in inside)[len(inside) // 2], 1)
```

```
17.2
```

Половина узлов Lena ближе 17,2 минуты к Mieres, половина дальше. `len(inside) // 2` — целая часть от деления пополам: номер серединного элемента. И ночь:

```python
sum(1 for feature in inside if feature["minutes_night"] != feature["minutes_day"])
```

```
0
```

Ни один узел Lena ночью не отличается от дня — как мы и ждали.

```{figure} ../images/ch08-02-road-times.png
:alt: Карта QGIS: слой `road_times` поверх `boundary`, масштаб всей Lena, и проверочный маршрут `route_check` (после проверки ниже) поверх них. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Карта QGIS: слой `road_times` поверх `boundary`, масштаб всей Lena, и проверочный маршрут `route_check` (после проверки ниже) поверх них. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Проверяем результат вторым способом

Время из графа — результат библиотеки, которую мы не писали. Проверим один маршрут сами: возьмём узел Lena с самым долгим временем, восстановим путь до него по дереву путей, как в маленьком примере, и посчитаем минуты этого пути заново, прямо по слою дорог.

```python
far = max((feature for feature in project.mapLayersByName("road_times")[0].getFeatures() if lena.contains(feature.geometry())), key=lambda feature: feature["minutes_day"])
```

```python
round(far["minutes_day"], 1), far["station_day"]
```

```
(42.9, 'Mieres')
```

Самый дальний узел Lena — 42,9 минуты от Mieres. Скрипт сохранил времена, но не деревья путей. Запустим `dijkstra` от Mieres ещё раз на графе скрипта: граф, привязанные точки и список частей остались в консоли под именами `graph`, `tied_points` и `names`.

```python
tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied_points[names.index(far["station_day"])]), 0)
```

`names.index("Mieres")` — номер Mieres в списке частей; под тем же номером её привязанная точка.

```python
end = graph.findVertex(far.geometry().asPoint())
```

```python
round(cost[end] / 60, 2)
```

```
42.9
```

То же время, 42,90 минуты. Теперь путь назад по дереву, от конца к части:

```python
route_edges = []
```

```python
node = end
```

```python
while tree[node] != -1:
    route_edges.append(graph.edge(tree[node]))
    node = route_edges[-1].fromVertex()

```

После последней строки снова нажимаем **Enter** на пустой строке. `while` — «пока»: цикл повторяется, пока условие верно. Пока у узла есть входящее ребро (не −1), кладём это ребро в список и переходим в узел, из которого оно пришло. На узле части входящего ребра нет — цикл кончается.

```python
len(route_edges)
```

```
1106
```

Путь из 1106 рёбер. Соберём из него линию: точка начала, потом конец каждого ребра — в порядке от части к узлу, поэтому список рёбер переворачиваем (`reversed`):

```python
points = [graph.vertex(node).point()] + [graph.vertex(edge.toVertex()).point() for edge in reversed(route_edges)]
```

```python
route = QgsGeometry.fromPolylineXY(points)
```

`QgsGeometry.fromPolylineXY(точки)` — линия через эти точки по порядку.

```python
round(route.length() / 1000, 2), round(route.length() / 1000 / (cost[end] / 3600), 1)
```

```
(38.14, 53.3)
```

38,14 км за 42,9 минуты — в среднем 53,3 км/ч: часть пути по шоссе со скоростью 80–90, часть по деревенским дорогам и грунтовкам. Правдоподобно.

**Минуты вручную.** Пройдём по слою дорог и для каждой дороги, которую пересекает маршрут, возьмём общий кусок: длину куска делим на скорость этой дороги и переводим в минуты.

```python
by_hand = 0
```

```python
shared_km = 0
```

```python
for road in roads.getFeatures():
    if road.geometry().boundingBox().intersects(route.boundingBox()):
        shared = road.geometry().intersection(route).length() / 1000
        shared_km += shared
        by_hand += shared / road["speed_kmh"] * 60

```

`boundingBox()` — прямоугольник вокруг геометрии. Сравнить прямоугольники быстро, поэтому сначала отбрасываем дороги, чей прямоугольник не задевает прямоугольник маршрута, и только для остальных считаем `intersection` — общую часть дороги и маршрута. Если дорога только пересекает маршрут поперёк, общая часть — точка, её длина 0.

```python
round(shared_km, 2), round(by_hand, 2)
```

```
(38.12, 42.85)
```

Вручную — 42,85 минуты, у графа — 42,90. Разница 0,05 минуты, три секунды. Откуда она. Мы и граф по-разному мерим длину, и причин тут две.

Первая. Общие куски дорог и маршрута дали 38,12 км, а сам маршрут — 38,14 км: общую часть двух линий `intersection` находит не везде до метра и на весь путь теряет около двадцати метров. Двадцать метров — это от одной секунды на шоссе, где мы считаем 80–90 км/ч, до трёх с половиной на подъездной дороге класса `service`, где 20 км/ч. На столько ручной счёт меньше.

Вторая причина тянет в обратную сторону. Строитель графа мерит каждое ребро не на плоскости карты, а на эллипсоиде: у `QgsGraphBuilder` для этого есть параметр `ellipsoidID`, и по умолчанию он равен `"WGS84"` [5]. А `length()` и `intersection` считают на плоскости UTM, которая в Lena чуть растянута: когда мы мерили длину линий BTN, на плоскости вышло 221,85 км, а на эллипсоиде 221,79 км, разница 0,03 %. Для нашего маршрута в 38 км это около десяти метров, а для 43 минут — меньше секунды. Проверим: спросим у строителя, каким эллипсоидом он мерил и на сколько метров маршрут на плоскости длиннее, чем по его мерке. Скрипт оставил строителя в консоли под именем `builder`; его измерительный инструмент, `distanceArea()`, — уже знакомый нам `QgsDistanceArea`:

```python
builder.distanceArea().ellipsoid(), round(route.length() - builder.distanceArea().measureLength(route), 1)
```

```
('WGS84', 8.6)
```

Первое в ответе — эллипсоид, второе — метры: на столько маршрут на плоскости длиннее, чем на эллипсоиде. Граф считал время по меньшей длине, поэтому оно чуть меньше, чем вышло бы по длине на плоскости.

Обе причины — в способе измерения длины, и обе дают секунды. Правило «длина / скорость» граф и ручной подсчёт применили одинаково, и результат сошёлся до трёх секунд на 43 минутах.

Покажем маршрут на карте временным слоем:

```python
route_layer = QgsVectorLayer("LineString?crs=EPSG:25830", "route_check", "memory")
```

```python
route_feature = QgsFeature()
```

```python
route_feature.setGeometry(route)
```

```python
route_layer.dataProvider().addFeatures([route_feature])[0]
```

```
True
```

`addFeatures` возвращает пару: удалось ли и добавленные объекты; `[0]` — только «удалось ли».

```python
project.addMapLayer(route_layer).name()
```

```
'route_check'
```

На карте видно, как маршрут идёт от Mieres по долине на юг через Lena. Слой временный: при закрытии проекта он пропадёт, и это нормально.

## Это интересно

Алгоритм, который сегодня нашёл почти триста тысяч путей, придуман без бумаги и карандаша. В интервью 2001 года Эдсгер Дейкстра рассказал, что придумал его примерно за двадцать минут: утром ходил с невестой по магазинам в Amsterdam, они устали и сели выпить кофе на террасе кафе [4]. Задачу он ставил так: какой путь из Rotterdam в Groningen самый короткий. Придуман алгоритм в 1956 году, а опубликован в 1959-м: статья на три страницы в первом томе журнала Numerische Mathematik [1].

## Секреты программиста

**Сначала проверяемый пример.** Прежде чем доверить алгоритму триста тысяч узлов, мы дали ему четыре и сверили с ответом в уме. Если бы ответ не совпал, искать ошибку на четырёх узлах было бы легко.

**Чужая библиотека — тоже под проверкой.** Граф и Дейкстру мы не писали. Поэтому один маршрут восстановили и посчитали заново по слою дорог. Совпадение до трёх секунд — повод доверять остальному.

**Бесконечность — не ошибка, а ответ.** `inf` честно говорит: сюда дороги нет. Такой узел не идёт в слой с выдуманным временем, а считается отдельно.

**Посчитать один раз, выбрать много раз.** Ночное время не требует новых поисков: времена от каждой части уже есть, меняется только набор частей.

## Новые термины

| Термин | Что значит |
|---|---|
| граф, узел, ребро, цена | схема дорог: точки, куски дороги между ними и стоимость проезда по каждому куску |
| алгоритм Дейкстры | поиск самого дешёвого пути от одного узла до всех: волной, узлы становятся известными в порядке времени |
| дерево путей | для каждого узла — ребро, по которому в него пришли; по нему путь восстанавливается назад |
| `QgsGraph`, `addVertex`, `addEdge` | граф QGIS: добавить узел, добавить одностороннее ребро с ценами |
| `QgsGraphAnalyzer.dijkstra(граф, узел, номер цены)` | время до каждого узла и дерево путей |
| `QgsVectorLayerDirector` | директор: читает слой линий и правила направления движения |
| `QgsNetworkSpeedStrategy(поле скорости, скорость по умолчанию, множитель)` | стратегия: цена ребра — время, длина / скорость |
| `QgsGraphBuilder` | строитель графа |
| привязка точки, `makeGraph(строитель, точки)` | точка присоединяется к ближайшему узлу или ребру графа |
| `float("inf")` | бесконечность: так отмечен недостижимый узел |
| `zip(список, список)` | идти по двум спискам сразу, парами |
| `while условие:` | цикл, который повторяется, пока условие верно |
| медиана | середина отсортированного списка: половина значений меньше, половина больше |
| `QgsGeometry.fromPolylineXY(точки)` | линия через точки по порядку |
| `boundingBox()` | прямоугольник вокруг геометрии |

## Возможные ошибки

**`ValueError: the layer roads has no field oneway`** — слой дорог сделан старой версией скрипта дорог, без тега одностороннего движения. Удалим слой `roads` из проекта, перенесём `output/roads.gpkg` в папку `archive` и запустим скрипт дорог заново.

**Все времена `inf` или почти все узлы недостижимы** — часть привязана к кусочку дороги, не соединённому с сетью, или в поле скорости нули. Посмотрим, к какой дороге привязана точка части (`tied`), и проверим поле `speed_kmh` слоя дорог.

**`NameError: name 'graph' is not defined`** в проверке маршрута — скрипт времени не запускали в этом сеансе QGIS, или QGIS перезапускали после него. Проверка использует граф, который скрипт оставил в консоли: запустим скрипт ещё раз.

**Скрипт идёт долго.** Это нормально: граф почти из трёхсот тысяч узлов и три поиска. Если QGIS кажется зависшим, подождём: в журнале консоли строки появятся по мере работы.

## Проверьте на своих данных

**Свой маленький граф.** Нарисуйте на бумаге пять-шесть узлов с ценами, посчитайте в уме самый быстрый путь до каждого, потом постройте этот граф в консоли и сравните с `dijkstra`.

**Другая служба или запас.** Поменяйте в скрипте `service` и `margin_m`, например запас 30 км, и сравните самое долгое время внутри муниципалитета. Если оно изменилось, запаса в 20 км не хватало.

**Ночь.** Если у вас рядом есть часть дневного дежурства, посчитайте, у скольких узлов ночное время больше дневного и на сколько.

## Три вопроса

1. Почему у графа дорог почти вдвое больше рёбер, чем узлов?

:::{dropdown} Ответ
Двусторонний кусок дороги — два ребра, туда и обратно; одностороннее ребро в графе QGIS ведёт только в одну сторону.
:::

2. Что значит время `inf` у узла и почему такие узлы не идут в слой времени?

:::{dropdown} Ответ
От начальной части к этому узлу не ведёт ни одна дорога. Записать туда число было бы выдумкой; такие узлы считаются отдельно и разбираются, когда к дорогам привязываются дома.
:::

3. Почему для ночного времени не нужно запускать `dijkstra` заново?

:::{dropdown} Ответ
Время от каждой части до каждого узла уже посчитано. Ночью меняется только набор частей, из которых выбираем меньшее время.
:::

## Три задания

1. Сколько узлов дорог Lena дальше 30 минут от ближайшей части?

:::{dropdown} Ответ
В консоли после скрипта: `sum(1 for feature in inside if feature["minutes_day"] > 30)` → `2538` из 36 413, около 7 %.
:::

2. С какой скоростью едет машина по грунтовой дороге `track` со знаком `maxspeed` 20, и сколько минут займут 3 км? Сначала по правилу, потом функциями ядра.

:::{dropdown} Ответ
Предел класса `track` — 30 км/ч, знак строже: 20 км/ч. 3 км / 20 км/ч × 60 = 9 минут. В консоли: `core.road_speed("track", "20", speeds)` → `20.0`; `core.segment_minutes(3.0, 20.0)` → `9.0` (ядро загружается из папки инструмента: `tool_folder = Path(project.homePath()).parent / "linereach"`, `sys.path.append(str(tool_folder))`, `import linereach_core as core`, `speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")`).
:::

3. В какой интервал расстояния попадёт здание ровно в 25,0 м от линии?

:::{dropdown} Ответ
Нижняя граница входит в интервал: 25,0 м — начало третьего. `core.band_for_distance(25.0, core.read_bands(tool_folder / "config" / "distance_bands.csv"))` → `3`.
:::

## Источники

1. Dijkstra E. W. A note on two problems in connexion with graphs. Numerische Mathematik, 1959, vol. 1, pp. 269–271. <https://doi.org/10.1007/BF01386390>
2. PyQGIS Developer Cookbook, Network analysis library: `QgsVectorLayerDirector`, стратегии (`QgsNetworkSpeedStrategy`: поле скорости, скорость по умолчанию, множитель перевода), `QgsGraphBuilder`, привязка точек в `makeGraph`, `QgsGraphAnalyzer.dijkstra` (дерево путей, −1 без входящего ребра, DOUBLE_MAX для недостижимых). <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/network_analysis.html>
3. OpenStreetMap Wiki, Key:oneway: значения `yes`, `-1`, `no`, `reversible`; раздел «Implied oneway restriction»: `junction=roundabout` и `highway=motorway` подразумевают `oneway=yes`, и тег на них необязателен; открыто 27.12.2026. <https://wiki.openstreetmap.org/wiki/Key:oneway>
4. Frana P. L., Misa T. J. An interview with Edsger W. Dijkstra. Communications of the ACM, 2010, vol. 53, no. 8, pp. 41–47. <https://doi.org/10.1145/1787234.1787249>
5. QGIS, исходный код библиотеки сетевого анализа, ветка `release-4_4`, файл `src/analysis/network/qgsgraphbuilderinterface.h`: параметр `ellipsoidID` — эллипсоид для измерения рёбер, по умолчанию `"WGS84"`; открыто 27.12.2026. <https://github.com/qgis/QGIS/blob/release-4_4/src/analysis/network/qgsgraphbuilderinterface.h>
6. Ответы получены у нас 26.12.2026: консоль и скрипт — QGIS 4.4.0 (macOS). Ячейки, добавленные позже, выполнены там же 27.12.2026.
