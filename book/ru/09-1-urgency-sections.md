---
title: "Срочность: класс дома и участки линий"
---

## Где мы остановились

У каждого жилого здания Lena есть расстояние до ближайшей линии, интервал расстояния и число жилищ. Время доезда от ближайшей пожарной части есть у 4174 зданий из 4183. Девять зданий в La Pola остались без времени: ближайший к ним кусок улицы соединён с сетью только пешеходными улицами, а класса `pedestrian` в файле скоростей нет. Проверка времени независимым сервисом маршрутов проведена и не провалена.

Осталось два шага до ответа на вопрос инструмента целиком. Первый: соединить расстояние и время в одно число — **класс срочности**. Второй: собрать дома по **участкам линий**, потому что сетевой компании нужен не список домов, а список мест на линии.

Начнём с девяти домов без времени.

Файлы урока. Новых имён пять:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach/config/urgency_matrix.csv` | **файл срочности** | новый файл настроек: интервал расстояния × интервал времени → класс срочности |
| `linereach_lena/scripts/09_01_urgency.py` | **скрипт срочности** | новый скрипт: класс каждого здания и участки линий |
| слой `buildings_urgency` в `output/buildings.gpkg` | **слой срочности зданий** | жилые здания Lena с классом срочности и номером участка |
| `output/sections.gpkg` | **файл участков** | новый файл результата |
| слой `line_sections` в файле участков | **слой участков** | линии BTN и OpenStreetMap, разрезанные на участки, с домами у каждого |

Восемь файлов сегодня правим. Каждая правка в уроке записана одинаково: зачем, где, что было и что стало.

| Файл | Что в нём меняется | Где в уроке |
|---|---|---|
| файл скоростей `linereach/config/road_speeds.csv` | одна новая строка в конце | кирпичик 1 |
| скрипт времени зданий `linereach_lena/scripts/08_03_building_times.py` | одна строка заменена, две добавлены | кирпичик 2 |
| допущения `linereach/docs/ASSUMPTIONS.md` | одно место в разделе A6, одно в разделе A7, строка версии | кирпичик 2 |
| задание `linereach/docs/SPEC.md` | одна строка таблицы, строка версии и одно предложение в разделе 7 | кирпичик 3 и раздел «Что мы показываем, а что нет» |
| ядро `linereach/linereach_core.py` | две новые строки комментария и две новые функции | кирпичик 4 |
| тесты `linereach/tests/test_core.py` | три места | кирпичик 4 |
| журнал изменений `linereach/CHANGELOG.md` | новая запись наверху | раздел «Версия 0.3» |
| описание инструмента `linereach/README.md` | одно предложение в разделе `Status` | раздел «Версия 0.3» |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. По плану версий версия 0.3 — это время в пути, класс срочности и участки линий [1]. Время в пути есть. После сегодняшнего урока версия 0.3 готова: первый результат инструмента полный — у здания есть расстояние, интервал, жилища, время и класс, — и появляется второй результат, участки линий.

У каждого результата свой получатель. Здания с классом нужны пожарной службе и 112: какие дома у линий далеко от помощи. Участки линий нужны распределительной компании: какие места осматривать и расчищать первыми [1].

Для LineReach study классы срочности — разведочный результат: в зарегистрированном плане они названы среди разведочных анализов для Lena и Cabrales [2]. В том же плане записано, что исследование не составляет рейтинг объектов сети по уязвимости [2]. Поэтому сегодня мы ещё раз разделим то, что остаётся у пользователя инструмента, и то, что можно печатать и публиковать.

## Подготовка

Мы будем править ядро. Python в QGIS помнит модуль, который однажды загрузил, и не перечитывает его сам. Поэтому порядок такой: сначала работа, которой нужно старое ядро (первые два кирпичика), потом правка ядра, потом перезапуск QGIS.

Откроем проект `linereach_lena.qgz` и консоль Python.

```python
project = QgsProject.instance()
```

Нужны три слоя: слой времени зданий `buildings_time_20km` и линии двух карт, `lines_btn` и `lines_osm`:

```python
[name for name in ["buildings_time_20km", "lines_btn", "lines_osm"] if not project.mapLayersByName(name)]
```

```
[]
```

Пустой список: все на месте. Если какого-то слоя нет, добавим его из файла, где его сохранил скрипт:

```python
for name, file_name in [("buildings_time_20km", "buildings.gpkg"), ("lines_btn", "lines.gpkg"), ("lines_osm", "lines.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке.

## Что мы хотим узнать

Какой класс срочности у каждого жилого здания Lena; на какие участки делятся линии и сколько домов и жилищ стоит у каждого участка; и что из этого можно показывать наружу.

Картина урока:

```
road_speeds.csv + pedestrian          buildings_time_20km: band, minutes
        |                                      |
        |  rerun the building times            |  urgency_matrix.csv:  band x minutes -> class 1..5
        v                                      v
every building has a time            buildings_urgency: class of every building
                                               |
lines_btn, lines_osm                           |  buildings closer than 100 m
        |                                      |
        |  cut into sections of 500 m          |  each joined to its nearest section
        v                                      v
        line_sections: buildings, dwellings, longest time, most urgent class
```

Схема читается сверху вниз, двумя столбцами. Слева вверху — первый шаг: в файл скоростей добавляем класс пешеходных улиц и пересчитываем время, чтобы оно было у каждого здания. Справа — главная линия урока: из интервала расстояния и минут по файлу срочности получается класс от 1 до 5, и у каждого здания он записан в слое срочности зданий. Слева внизу — линии двух карт, разрезанные на участки по 500 м. Внизу столбцы сходятся: каждое здание ближе 100 м к линии присоединяется к своему ближайшему участку, и участок получает число зданий, число жилищ, самое долгое время и самый срочный класс.

По шагам:

1. **Пешеходные улицы.** Решение, запись, пересчёт — и неожиданный результат.
2. **Дом — к узлу, до которого доезжают.** Правим правило, а не симптом.
3. **Матрица срочности.** Таблица решений в файле настроек.
4. **Правило в ядре и тесты.** Две функции и два теста.
5. **Класс одного дома.** Руками, в консоли.
6. **Участки линий.** Резка, один дом, счётчик участка и поля участка — руками.
7. **Скрипт срочности.** Всё вместе, семью частями.

Новое умение урока — таблица решений: правило, которое не выводится формулой, а записывается таблицей в файле настроек, читается ядром и проверяется тестами. Всё остальное собрано из того, что мы уже умеем.

Проверка урока: время есть у всех 4183 зданий; у каждого здания есть класс; ближайший участок каждого дома — это его ближайшая линия, метр в метр; жилища по участкам в сумме равны жилищам домов ближе 100 м.

## Данные урока

Новых данных нет: работаем с тем, что уже скачано и посчитано.

| Слой или файл | Где | Что в нём |
|---|---|---|
| `buildings_time_20km` | `output/buildings.gpkg` | 4183 жилых здания: `band`, `numberOfDwellings`, `distance_m`, `line_source`, `minutes_day`, `minutes_night`; EPSG:25830; из кадастра [3] |
| `lines_btn` | `output/lines.gpkg` | 57 линий BTN в зоне 1 км, EPSG:25830 [4] |
| `lines_osm` | `output/lines.gpkg` | 132 линии OpenStreetMap в зоне 1 км, EPSG:25830 [5] |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | выгрузка OpenStreetMap: дороги [5] |
| `road_speeds.csv`, `distance_bands.csv` | `linereach/config` | скорости по классам дорог; интервалы расстояния |

## Кирпичик 1. Пешеходные улицы

**Решение.** Девять зданий La Pola стоят у пешеходной зоны. В OpenStreetMap такие улицы отмечены `highway=pedestrian` [6]. В нашем файле скоростей этого класса нет, поэтому пешеходных улиц нет и в графе. Пожарная машина по тревоге на пешеходную улицу въехать может; ехать по ней она будет медленно. Добавим класс со скоростью 10 км/ч: это скорость осторожной езды среди людей, вдвое ниже, чем у жилой зоны `living_street` в том же файле. Статьи закона, из которой это число можно взять, у нас нет. Поэтому в столбце источника пишем честно — `none: our choice`, как у классов `living_street` и `service`.

**Правка: файл скоростей.** Откроем в VS Code файл `linereach/config/road_speeds.csv`.

*Зачем.* В граф дорог попадают только дороги тех классов, у которых в этом файле есть скорость. Чтобы пешеходные улицы вошли в граф, нужна строка их класса.

*Где.* В самом конце файла. Последняя строка сейчас — класс `service`. Ставим курсор в её конец, нажимаем **Enter** и на новой строке пишем строку класса `pedestrian`. Остальные строки не трогаем.

Было, конец файла:

```
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

Стало:

```
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
pedestrian,10,pedestrian street,none: our choice
```

В новой строке четыре значения через запятую, как во всех остальных: класс дороги, скорость в км/ч, что это за дорога, источник числа. Сохраним (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux). Теперь в файле 17 классов.

**Запомним, что было.** Чтобы увидеть, что изменит новая строка, сохраним прежние времена в словарь: номер здания → минуты днём.

```python
before = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_20km")[0].getFeatures()}
```

```python
len(before), sum(1 for minutes in before.values() if minutes is None)
```

```
(4183, 9)
```

4183 здания, у девяти времени нет: `None`.

**Пересчёт.** Откроем в редакторе консоли скрипт времени зданий `scripts/08_03_building_times.py` и запустим (**Run Script**). Скрипт сам читает файл скоростей, поэтому новая строка уже в деле.

```
zone 20 km: 22898 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 296565 nodes, 584214 edges
buildings_time_20km: 4183 buildings, 4176 with a travel time, 7 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 10.9 m
  not reached: parish POLA, LA, band 5, 8 dwellings, 24 m from its node
  not reached: parish POLA, LA, band 5, 9 dwellings, 24 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 12 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 6 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 6 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 5 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 8 m from its node
saved: buildings.gpkg, layer buildings_time_20km
the project already has the layer buildings_time_20km: nothing to add
```

Отрезков дорог стало 22 898, на 701 больше прежнего: пешеходные улицы вошли в расчёт. Но домов без дороги не ноль, а семь. Те же это дома или другие? Скрипт оставил в консоли слой `buildings_time` с новыми временами:

```python
after = {f["localId"]: f["minutes_day"] for f in buildings_time.getFeatures()}
```

```python
sum(1 for local_id in after if after[local_id] is None and before[local_id] is None)
```

```
0
```

Ни одно здание не осталось без времени и раньше, и теперь. Значит, прежние девять время получили:

```python
sorted(round(after[local_id], 1) for local_id in before if before[local_id] is None)
```

```
[8.1, 8.2, 8.3, 8.3, 8.3, 8.3, 8.3, 8.3, 8.3]
```

Около восьми минут. А семь зданий без времени — новые. Раньше время у них было, те же восемь минут:

```python
sorted(round(before[local_id], 1) for local_id in after if after[local_id] is None)
```

```
[7.9, 7.9, 7.9, 7.9, 7.9, 7.9, 8.2]
```

Мы починили девять домов и сломали семь. Посмотрим, к каким дорогам привязаны эти семь. Скрипт оставил в консоли список `not_reached` и слой дорог зоны `roads`:

```python
{road["highway"] for f in not_reached for road in roads.getFeatures() if road.geometry().distance(QgsGeometry.fromPointXY(QgsPointXY(f["road_x"], f["road_y"]))) < 0.5}
```

```
{'pedestrian'}
```

Множество классов дорог, которые проходят через узлы этих семи зданий: только `pedestrian`. Вместе с пешеходными улицами в граф пришли их узлы. Для семи зданий ближайшим стал узел на пешеходной улице, до которой от частей пути нет: такой кусок соединён с остальной сетью дорожками и лестницами, которых в графе нет и быть не должно.

**Что это значит.** Причина была не в классе дороги. Какой бы класс мы ни добавили, в данных всегда найдётся кусок, оторванный от сети. Слабое место — само правило: «здание присоединяется к ближайшему узлу графа». Оно не спрашивает, можно ли до этого узла доехать.

**Коротко:** класс `pedestrian` добавлен как наш выбор; девять домов получили время, но семь других потеряли его — их ближайшим узлом стал оторванный кусок пешеходной улицы.

## Кирпичик 2. Дом — к узлу, до которого доезжают

Исправим правило. Здание присоединяется к ближайшему узлу, **до которого от части есть путь**. Узлы, до которых пути нет, для привязки зданий не годятся: по ним время не посчитать.

**Правка: скрипт времени зданий.** Скрипт `scripts/08_03_building_times.py` открыт в редакторе консоли.

*Зачем.* Скрипт собирает из узлов графа слой точек и потом для каждого здания ищет ближайшую точку. Сейчас в этот слой идут все узлы подряд. Нужно, чтобы шли только те, до которых от части есть путь.

*Где.* В скрипте одна строка начинается словами `# Calculate: every building joined`. Меняем её и цикл `for` двумя строками ниже. Больше в скрипте ничего не трогаем.

Было:

```python
# Calculate: every building joined to the nearest node of the graph in a straight line
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    feature = QgsFeature(nodes.fields())
```

Стало:

```python
# Calculate: every building joined in a straight line to the nearest node that a station reaches
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    if nearest_station(node, names)[0] is None:
        continue                         # no road from a station leads to this node: buildings are not joined to it
    feature = QgsFeature(nodes.fields())
```

Изменений два.

1. Первая строка, комментарий. Конец строки `to the nearest node of the graph in a straight line` заменён на `in a straight line to the nearest node that a station reaches`. Комментарий должен говорить то же, что делает код под ним.
2. Сразу под строкой `for node in range(graph.vertexCount()):` вставлены две новые строки. Первая начинается с четырёх пробелов: она стоит внутри цикла. Вторая — с восьми: она стоит внутри условия. Строка `feature = QgsFeature(nodes.fields())` и всё, что ниже, остаётся как было.

Что делают новые строки:

| Строка | Что делает |
|---|---|
| `nearest_station(node, names)` | функция этого же скрипта: минуты от ближайшей из частей `names` до узла и имя части; `(None, None)`, если пути нет |
| `[0]` | первое из двух значений — минуты |
| `is None` | пути нет |
| `continue` | перейти к следующему узлу, не выполняя остаток тела цикла: точка для этого узла не создаётся |

В слой `nodes` и в пространственный индекс теперь попадают только узлы, до которых доезжает хотя бы одна часть днём. Сохраним и запустим (**Run Script**):

```
zone 20 km: 22898 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 296565 nodes, 584214 edges
buildings_time_20km: 4183 buildings, 4183 with a travel time, 0 that no road from a station reaches
by day: median 12.0 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 10.9 m
saved: buildings.gpkg, layer buildings_time_20km
the project already has the layer buildings_time_20km: nothing to add
```

Время есть у всех 4183 зданий. Сравним с тем, что было до правок.

```python
after = {f["localId"]: f["minutes_day"] for f in buildings_time.getFeatures()}
```

```python
sum(1 for minutes in after.values() if minutes is None)
```

```
0
```

```python
sum(1 for local_id in before if before[local_id] is not None and abs(before[local_id] - after[local_id]) > 0.005)
```

```
66
```

Из 4174 зданий, у которых время было и раньше, оно изменилось у 66. Насколько?

```python
sorted(round(after[local_id] - before[local_id], 2) for local_id in before if before[local_id] is not None and abs(before[local_id] - after[local_id]) > 0.005)
```

```
[-0.35, -0.35, -0.35, -0.35, -0.35, -0.11, -0.06, 0.03, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.05, 0.05, 0.05, 0.05, 0.05, 0.06, 0.06, 0.06, 0.07, 0.08, 0.09, 0.09, 0.09, 0.09, 0.11, 0.11, 0.12, 0.12, 0.12, 0.12, 0.12, 0.13, 0.14, 0.14, 0.15, 0.16, 0.16, 0.17, 0.17, 0.18, 0.18, 0.18, 0.19, 0.2, 0.21, 0.22, 0.23, 0.26, 0.29, 0.3, 0.31, 0.31, 0.32, 0.32, 0.35, 0.35, 0.35, 0.35, 0.35, 0.36, 0.41]
```

От −0,35 до +0,41 минуты: меньше полминуты в обе стороны. Изменения могли прийти только от пешеходных улиц, другого нового в расчёте нет. Где время стало меньше, путь сократился через пешеходную улицу. Где больше — ближайшим к зданию стал новый узел на пешеходной улице, а последние метры до него машина едет со скоростью 10 км/ч.

**Что осталось за кадром.** Раньше правило само показывало дома, до которых не добраться: они шли списком «дорога не доходит». Теперь каждое здание привязано к достижимому узлу, даже если этот узел далеко. Поэтому посмотрим на расстояние от здания до его узла — поле `access_m`:

```python
access = sorted(f["access_m"] for f in buildings_time.getFeatures())
```

```python
round(access[-1]), sum(1 for metres in access if metres > 100)
```

```
(351, 21)
```

У 21 здания до узла больше 100 м, у самого дальнего — 351 м. Это дома в стороне от дорог: последние сотни метров к ним — тропа или двор, и в наше время этот путь не входит. Время по-прежнему нижняя граница, и для таких домов она ниже всего. Об этом надо говорить, когда показываем результат.

**Правки: допущения.** Правило привязки изменилось, и в файле скоростей появился ещё один класс без предела в законе. И то и другое — допущения расчёта, их место в файле допущений. Откроем в VS Code `linereach/docs/ASSUMPTIONS.md`. Правок три.

**Первая: раздел A6.**

*Зачем.* В разделе сказано, что здание присоединяется к ближайшему узлу графа. Теперь оно присоединяется к ближайшему узлу, до которого доезжает часть. Заодно записываем то, что только что измерили: медиану расстояния до узла и число домов дальше 100 м от него.

*Где.* Раздел `## A6. Travel time is a lower bound`, первый абзац, первое предложение. Меняется только его конец: от слов `the building joined` до точки.

Было:

```
the building joined in a straight line to the nearest node of the road graph (a road end or bend; in Lena the median distance is 11.0 m).
```

Стало:

```
the building joined in a straight line to the nearest node of the road graph that a station reaches (a road end or bend; in Lena the median distance is 10.9 m, and 21 of 4,183 buildings lie more than 100 m from their node).
```

Изменений три: после слов `road graph` добавлено `that a station reaches`; число `11.0` заменено на `10.9`; перед закрывающей скобкой добавлено `, and 21 of 4,183 buildings lie more than 100 m from their node`. Остальные предложения абзаца не трогаем. Весь абзац после правки:

```
Free roads, one speed per road class, no call handling or turnout time, the building joined in a straight line to the nearest node of the road graph that a station reaches (a road end or bend; in Lena the median distance is 10.9 m, and 21 of 4,183 buildings lie more than 100 m from their node). In a storm the real time is longer and some roads are closed. Only fire stations of the service responsible for the municipality are used; in Asturias these are the stations of SEPA and the municipal services of Oviedo and Gijón. Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened. Buildings that no road reaches are listed one by one, not dropped.
```

Числа в скобках — нашего запуска. На своих данных пишем свои: медиану печатает скрипт времени зданий в строке `distance from the building to its node`, а число домов дальше 100 м мы только что посчитали в консоли.

**Вторая: раздел A7.**

*Зачем.* В разделе названы классы дорог, у которых нет своего предела в законе. Их было два, стало три.

*Где.* Раздел `## A7. Road speeds are a setting`, первый абзац, последнее предложение.

Было:

```
Two classes have no legal limit of their own (`living_street`, `service`); their values are our choice and the file says so.
```

Стало:

```
Three classes have no legal limit of their own (`living_street`, `service`, `pedestrian`); their values are our choice and the file says so.
```

Изменений два: слово `Two` заменено на `Three`; в скобках после `service` добавлено `, pedestrian` в обратных апострофах, как у двух других классов.

**Третья: строка версии.**

*Зачем.* По номеру версии и дате видно, что документ менялся и когда.

*Где.* Строка под заголовком файла; она начинается словом `Version`. Последнюю цифру номера увеличиваем на единицу, дату ставим сегодняшнюю в виде год-месяц-день. Текст после даты не трогаем.

Было, начало строки, у нас:

```
Version 0.7, 2026-12-26.
```

Стало:

```
Version 0.8, 2026-12-27.
```

Сохраним файл.

**Коротко:** здание присоединяется к ближайшему узлу, до которого доезжает часть; время есть у всех 4183 зданий; у 66 оно сдвинулось меньше чем на полминуты; 21 здание стоит дальше 100 м от своего узла.

## Кирпичик 3. Матрица срочности

**Зачем одно число.** У здания два ответа: как близко линия и как далеко помощь. Тому, кто решает, куда ехать с проверкой в первую очередь, нужен порядок. Дом в 8 метрах от линии и в 25 минутах от части — раньше, чем дом в 80 метрах и в 6 минутах. А как сравнить дом в 8 метрах и в 6 минутах с домом в 40 метрах и в 25 минутах? Формулы, которая отвечала бы на это, нет ни в норме, ни в науке. Это решение, и принимает его тот, кто отвечает за результат.

Такие решения записывают **таблицей решений**: для каждого сочетания условий — готовый ответ. В задании инструмента она называется матрицей срочности: интервал расстояния × интервал времени → класс от 1 (первый) до 5 [1].

**Наша таблица.** Интервалы расстояния у нас есть. Время разделим на четыре интервала: до 10 минут, от 10 до 20, от 20 до 30, от 30 и больше.

| Интервал расстояния | до 10 мин | 10–20 мин | 20–30 мин | 30 мин и больше |
|---|---|---|---|---|
| 1: 0–10 м | 3 | 2 | 1 | 1 |
| 2: 10–25 м | 4 | 3 | 2 | 1 |
| 3: 25–50 м | 5 | 4 | 3 | 2 |
| 4: 50–100 м | 5 | 5 | 4 | 3 |
| 5: от 100 м | 5 | 5 | 5 | 5 |

Логика простая. Самый срочный угол — близко к линии и далеко от помощи: класс 1. Каждый шаг в сторону «дальше от линии» или «быстрее доехать» снижает срочность на один класс; номер класса при этом не выходит за пределы от 1 до 5, поэтому в углах таблицы числа повторяются. Последняя строка особая: дома дальше 100 м от линии мы считаем вне досягаемости аварии на линии, сколько бы до них ни ехать, — всегда класс 5. Сами 100 м — тоже наш выбор: это граница последнего интервала расстояния.

Все двадцать чисел — **наш выбор**. Это не измерение и не норма. Поэтому, во-первых, таблица лежит в файле настроек, а не в коде: пользователь инструмента может поставить свои границы и свои классы, не трогая программу. Во-вторых, она записана до расчёта. В-третьих, устойчивость ответа к нашим выборам проверяется отдельно: в правилах проверки инструмента есть проверка «Robustness» — пересчёт с другими границами интервалов и другими скоростями; она провалена, если из двадцати самых срочных участков в списке остаётся меньше десяти [1].

**Файл срочности.** В VS Code, в папке `linereach`: правый щелчок по папке `config` → **New File…**, имя `urgency_matrix.csv`. Впишем:

```
band,from_min,to_min,urgency_class,source
1,0,10,3,our choice
1,10,20,2,our choice
1,20,30,1,our choice
1,30,,1,our choice
2,0,10,4,our choice
2,10,20,3,our choice
2,20,30,2,our choice
2,30,,1,our choice
3,0,10,5,our choice
3,10,20,4,our choice
3,20,30,3,our choice
3,30,,2,our choice
4,0,10,5,our choice
4,10,20,5,our choice
4,20,30,4,our choice
4,30,,3,our choice
5,0,,5,our choice
```

Сохраним. В файле та же таблица, только развёрнутая в столбик: одна строка — одна клетка.

| Столбец | Что в нём |
|---|---|
| `band` | номер интервала расстояния, как в файле интервалов |
| `from_min`, `to_min` | интервал времени в минутах; нижняя граница входит, верхняя нет — то же правило, что у интервалов расстояния; пустая `to_min` — «и больше» |
| `urgency_class` | класс срочности, от 1 до 5 |
| `source` | откуда значение; у нас везде `our choice` |

У пятого интервала расстояния одна строка: от 0 минут и без верхней границы — класс 5 при любом времени.

**Правки: задание.** Матрица срочности названа в задании инструмента среди входов, и про неё там до сих пор стоит обещание: «определится, когда появится время в пути». Время есть, матрица записана — обещание заменяем фактом. Откроем `linereach/docs/SPEC.md`. Правок две.

**Первая: таблица входов.**

*Где.* Раздел `## 3. Inputs`, последняя строка таблицы, она начинается словами `| Urgency matrix`. Меняется только третий столбец — откуда берётся вход.

Было:

```
| Urgency matrix | `config/urgency_matrix.csv` | defined when travel times exist |
```

Стало:

```
| Urgency matrix | `config/urgency_matrix.csv` | settings file; time bands and classes are our choice |
```

**Вторая: строка версии.** Строка под заголовком файла, как в допущениях: номер на единицу больше, дата сегодняшняя.

Было, начало строки, у нас:

```
Version 0.3, 2026-12-23.
```

Стало:

```
Version 0.4, 2026-12-27.
```

Сохраним файл.

**Коротко:** срочность — таблица решений в файле настроек: 17 строк, каждая клетка — наш выбор, записанный до расчёта.

## Кирпичик 4. Правило в ядре и тесты

Правило срочности не требует карты: на входе номер интервала и минуты, на выходе класс. Значит, его место — ядро, обычный Python с тестами. Нужны две функции: одна читает файл срочности и проверяет его, другая по интервалу и минутам отвечает классом.

Откроем в VS Code ядро `linereach/linereach_core.py`. Правок две: комментарий наверху и две новые функции.

**Первая: комментарий над кодом.**

*Зачем.* Наверху ядра записано, откуда взято каждое правило и каждое число. У срочности тоже должен быть источник: файл настроек и наш выбор.

*Где.* Комментарий — строки с решёткой `#` в начале файла, под строками `import`. Он кончается тремя строками о скоростях; последняя из них — `# (assumption A7). Road classes are OpenStreetMap 'highway' values.` Ставим курсор в конец этой строки, нажимаем **Enter** и пишем две новые строки. Строки о скоростях не разрываем: новые идут после всех трёх.

Было, конец комментария:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

Стало:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
```

Под комментарием, как и раньше, две пустые строки и строка `@dataclass`.

**Вторая: две новые функции.**

*Зачем.* `read_urgency` читает файл срочности и проверяет его, `urgency_class` по интервалу и минутам отвечает классом.

*Где.* Между функциями `road_speed` и `band_for_distance`. Найдём строку, которая начинается с `def band_for_distance` (поиск: **Cmd+F** на macOS, **Ctrl+F** на Windows и Linux). Над ней две пустые строки, а выше — последняя строка функции `road_speed`. Ставим курсор в начало строки `def band_for_distance` и вставляем перед ней весь блок ниже. Ни одну из старых строк не меняем.

```python
def read_urgency(path: Path) -> dict[int, list[tuple[float, float | None, int]]]:
    """Urgency matrix from config/urgency_matrix.csv, checked before use.

    Distance band -> its travel-time bands in order, each as (from_min, to_min, urgency_class).
    A time band includes its lower boundary and excludes its upper one;
    to_min is None for the last time band of a distance band.
    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_min", "to_min", "urgency_class", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        urgency = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band = to_number(row["band"], where)
            from_min = to_number(row["from_min"], where)
            to_min = to_number(row["to_min"], where)
            value = to_number(row["urgency_class"], where)
            if band is None or from_min is None or value is None:
                raise ValueError(f"{where}: band, from_min and urgency_class must be filled")
            if value not in (1, 2, 3, 4, 5):
                raise ValueError(f"{where}: urgency_class must be a whole number from 1 to 5")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            times = urgency.setdefault(int(band), [])
            expected = times[-1][1] if times else 0
            if from_min != expected:
                raise ValueError(f"{where}: the time band starts at {from_min} min, expected {expected}")
            if to_min is not None and to_min <= from_min:
                raise ValueError(f"{where}: to_min must be greater than from_min")
            times.append((from_min, to_min, int(value)))
    if not urgency:
        raise ValueError(f"{path.name}: no rows")
    for band, times in urgency.items():
        if times[-1][1] is not None:
            raise ValueError(f"{path.name}, band {band}: the last time band must have no upper boundary")
    return urgency


def urgency_class(band: int | None, minutes: float | None,
                  urgency: dict[int, list[tuple[float, float | None, int]]]) -> int | None:
    """Urgency class of a building, 1 (first) to 5, from its distance band and its travel time in minutes.

    None if the matrix has no such distance band. A building that no road reaches
    (minutes is None) is placed in the last, slowest time band of its distance band.
    """
    times = urgency.get(band)
    if times is None:
        return None
    if minutes is None:
        return times[-1][2]
    for from_min, to_min, value in times:
        if from_min <= minutes and (to_min is None or minutes < to_min):
            return value
    return None                           # negative minutes: check the travel time
```

Проверим глазами, что получилось. Порядок функций в этом месте файла теперь такой: `road_speed`, `read_urgency`, `urgency_class`, `band_for_distance`. Между соседними функциями — ровно две пустые строки. Строка `def` каждой функции начинается от левого края, без пробелов. Сохраним.

**`read_urgency`** устроена так же, как `read_bands` и `read_speeds`: читает файл построчно, проверяет каждую строку и останавливается с понятным сообщением, если строка нарушает правила. Новое в ней — форма ответа и проверка стыков.

| Строка | Что делает |
|---|---|
| `-> dict[int, list[tuple[float, float \| None, int]]]` | подсказка: функция отдаёт словарь; ключ — номер интервала расстояния; значение — список троек «от, до, класс»; «до» может быть `None` |
| `value not in (1, 2, 3, 4, 5)` | класс — только целое от 1 до 5; `2.5` или `7` файл не пройдёт |
| `times = urgency.setdefault(int(band), [])` | список интервалов времени этого интервала расстояния; если его ещё нет в словаре, `setdefault` кладёт туда пустой список и отдаёт его |
| `expected = times[-1][1] if times else 0` | с чего должен начинаться следующий интервал времени: с верхней границы предыдущего (`times[-1]` — последняя тройка, `[1]` — её «до»); у первого — с нуля |
| `if from_min != expected: raise` | стыки без дыр и нахлёстов: каждый интервал начинается там, где кончился предыдущий. Заодно ловит строку после «и больше»: там `expected` — `None` |
| `times.append((from_min, to_min, int(value)))` | тройку — в конец списка |
| последний цикл | у каждого интервала расстояния последний интервал времени — без верхней границы; иначе для долгого времени не нашлось бы класса |

Запись `X if условие else Y` — развилка в одну строку: если условие выполнено, значение `X`, иначе `Y`. Пустой список в условии считается «нет».

**`urgency_class`** короткая. Берёт из словаря список троек своего интервала расстояния; если такого интервала в матрице нет — `None`. Если минут нет (до здания не доехать) — класс последнего, самого медленного интервала времени: дом без дороги не может оказаться «менее срочным», чем дом с долгой дорогой. В Lena после нашей правки время есть у каждого здания, но правило пишется для любых данных: ночью до узла здания может не доезжать ни одна круглосуточная часть, и тогда ночных минут нет. Иначе функция идёт по тройкам и отдаёт класс той, в чей интервал попали минуты. Запись `for from_min, to_min, value in times` раскладывает каждую тройку сразу на три имени.

**Тесты.** Откроем `linereach/tests/test_core.py`. Правок три.

**Первая: тест файла скоростей.**

*Зачем.* Тест проверяет, что в файле скоростей 16 классов. Мы добавили семнадцатый, и старый тест теперь должен провалиться. Меняем число и заодно проверяем скорость нового класса.

*Где.* Класс `TestTableAndTime`, функция `test_speeds_file`. В ней одно число заменяем и одну строку дописываем в конец.

Было:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 16)
        self.assertEqual(speeds["residential"], 50)
```

Стало:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 17)
        self.assertEqual(speeds["residential"], 50)
        self.assertEqual(speeds["pedestrian"], 10)
```

Изменений два: `16` заменено на `17`; после строки с `residential` добавлена строка с `pedestrian`. Новая строка начинается с восьми пробелов, как строки над ней. В функции должно получиться пять строк, как в блоке «Стало»; строк с `len(speeds)` — одна.

**Вторая: чтение файла срочности.**

*Зачем.* Тестам срочности нужна матрица. Читаем её один раз наверху файла, как интервалы.

*Где.* Верх файла, сразу под строкой, которая начинается с `bands = core.read_bands`.

Было:

```python
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
```

Стало:

```python
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

Под этими двумя строками остаются две пустые строки и первый класс тестов.

**Третья: новый класс тестов.**

*Зачем.* У каждого правила ядра есть тест: случай, посчитанный вручную, и ответ функции.

*Где.* В конце файла, перед строкой `if __name__ == "__main__":`. Ставим курсор в начало этой строки и вставляем перед ней блок ниже. После блока до строки `if __name__` — две пустые строки.

```python
class TestUrgency(unittest.TestCase):

    def test_urgency_file(self):
        self.assertEqual(sorted(urgency), [1, 2, 3, 4, 5])
        self.assertEqual(urgency[1], [(0, 10, 3), (10, 20, 2), (20, 30, 1), (30, None, 1)])

    def test_urgency_class(self):
        cases = [(1, 5.0), (1, 10.0), (1, 45.0), (2, 9.99), (4, 25.0), (5, 60.0), (1, None), (6, 5.0)]
        expected = [3, 2, 1, 4, 4, 5, 1, None]   # a time band includes its lower boundary only; no road: the slowest band
        self.assertEqual([core.urgency_class(b, m, urgency) for b, m in cases], expected)
```

Ожидаемые ответы — по таблице, вручную. Первый интервал расстояния и 5 минут — класс 3. Ровно 10 минут — уже второй интервал времени, класс 2: нижняя граница входит. 45 минут — «30 и больше», класс 1. Второй интервал и 9,99 минуты — ещё «до 10», класс 4. Четвёртый и 25 минут — класс 4. Пятый — всегда 5. Первый интервал без дороги — класс самого медленного времени, 1. Шестого интервала расстояния в матрице нет — `None`.

Сохраним и запустим тесты в терминале VS Code, из папки `linereach`:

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
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.001s

OK
```

Четырнадцать тестов, все прошли. Путь в команде — к Python из QGIS на macOS. На Windows и Linux тесты запускаются тем Python, с которым установлен QGIS; на нашем компьютере это не проверено.

**Коротко:** `read_urgency` читает и проверяет файл срочности, `urgency_class` по интервалу и минутам отвечает классом; два новых теста, всего 14.

## Кирпичик 5. Класс одного дома

Ядро изменилось. **Перезапустим QGIS** и откроем проект `linereach_lena.qgz`: Python помнит ядро, загруженное до правок. После перезапуска консоль пустая, поэтому начнём с проекта и с папки инструмента:

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

`sys.path` — список папок, где Python ищет модули; добавляем в него папку инструмента.

```python
import linereach_core as core
```

```python
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

Файл прочитан и принят. Что внутри?

```python
urgency[1]
```

```
[(0.0, 10.0, 3), (10.0, 20.0, 2), (20.0, 30.0, 1), (30.0, None, 1)]
```

Первый интервал расстояния: четыре тройки «от, до, класс», последняя без верхней границы.

```python
urgency[5]
```

```
[(0.0, None, 5)]
```

Пятый: одна тройка на любое время.

Теперь правило. Дом в первом интервале расстояния, ехать 25 минут:

```python
core.urgency_class(1, 25.0, urgency)
```

```
1
```

И три случая с границами: ровно 10 минут в первом интервале; 40 минут в пятом; второй интервал без дороги.

```python
core.urgency_class(1, 10.0, urgency), core.urgency_class(5, 40.0, urgency), core.urgency_class(2, None, urgency)
```

```
(2, 5, 1)
```

Всё по таблице. Теперь настоящий дом — первое здание слоя времени зданий:

```python
buildings = project.mapLayersByName("buildings_time_20km")[0]
```

```python
building = next(buildings.getFeatures())
```

```python
building["band"], round(building["minutes_night"], 1)
```

```
(2, 18.8)
```

`next` берёт из перебора объектов слоя первый. У этого здания второй интервал расстояния и 18,8 минуты. По таблице это строка 2, столбец «10–20 мин»: класс 3.

```python
core.urgency_class(building["band"], building["minutes_night"], urgency)
```

```
3
```

**Почему ночное время.** У здания два времени: днём от любой части ответственной службы, ночью только от круглосуточных. Ночное не может быть меньше дневного. Класс срочности считаем по ночному — по худшему случаю: авария не выбирает время суток. В Lena оба времени совпадают, все три части в зоне дежурят круглосуточно; в муниципалитете, где ближайшая часть работает только днём, разница будет заметной.

**Коротко:** класс здания — ответ `core.urgency_class(интервал, ночные минуты, матрица)`.

## Кирпичик 6. Участки линий

**Зачем участки.** Сетевой компании здание как единица не подходит: бригада едет не к дому, а на линию. Линия целиком тоже не подходит: в слое `lines_btn` 57 линий на 221,8 км, в среднем почти четыре километра каждая, и число жилищ у целой линии не говорит, куда ехать. Нужна единица между ними — кусок линии такой длины, чтобы его можно было осмотреть за один выезд и чтобы «у этого участка столько-то жилищ» было полезным ответом. Возьмём участки по 500 м. Это наш выбор, и в скрипте он будет одной настройкой.

**Режем.** Линии на куски заданной длины режет алгоритм QGIS `native:splitlinesbylength`: на входе слой линий и длина в единицах его системы координат, у нас в метрах. Попробуем на линиях BTN:

```python
lines_btn = project.mapLayersByName("lines_btn")[0]
```

```python
pieces = processing.run("native:splitlinesbylength", {"INPUT": lines_btn, "LENGTH": 500, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_btn.featureCount(), pieces.featureCount()
```

```
(57, 476)
```

Из 57 линий вышло 476 участков. Резка ничего не теряет и не добавляет? Сложим длины:

```python
round(sum(piece.geometry().length() for piece in pieces.getFeatures()) / 1000, 1), round(max(piece.geometry().length() for piece in pieces.getFeatures()), 1)
```

```
(221.8, 500.0)
```

221,8 км — столько же, сколько линий BTN в зоне, — и самый длинный участок ровно 500 м. Последний кусок каждой линии короче: что осталось.

**Один дом — к своему участку.** Ближайший участок ищет функция `nearest_line` из модуля слоя QGIS: ей нужен пространственный индекс, который хранит геометрии, и геометрия здания; отвечает она расстоянием и номером объекта.

```python
import linereach_qgis
```

```python
index = QgsSpatialIndex(pieces.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

Возьмём первое здание второго интервала, у которого ближайшая линия — с карты BTN:

```python
near = next(f for f in buildings.getFeatures() if f["band"] == 2 and f["line_source"] == "BTN")
```

```python
distance, piece_id = linereach_qgis.nearest_line(index, near.geometry())
```

```python
round(distance, 2), near["distance_m"]
```

```
(24.27, 24.27)
```

Расстояние до ближайшего участка равно расстоянию до ближайшей линии, которое записано у здания. Так и должно быть: участки — та же линия, только разрезанная. Это готовая проверка, и скрипт сделает её для каждого дома.

```python
round(pieces.getFeature(piece_id).geometry().length(), 1)
```

```
138.5
```

Участок этого дома — хвост линии длиной 138,5 м.

**Что получает участок.** К участку присоединяем дома, которые стоят к линии ближе начала последнего интервала расстояния, то есть ближе 100 м: дальше авария на линии дом не задевает. Каждый дом — ровно к одному участку, ближайшему. Участок получает четыре числа: сколько у него зданий, сколько в них жилищ, самое долгое время доезда среди них и самый срочный класс среди них.

**Счётчик участка — на трёх придуманных домах.** Четыре числа участка скрипт будет копить в списке из четырёх мест: здания, жилища, самое долгое время, самый срочный класс. Посмотрим, как такой список растёт, на трёх придуманных домах одного участка. У каждого дома три числа: жилища, минуты и класс. До первого дома в счётчике ноль зданий, ноль жилищ, времени нет, а класс — 5, наименее срочный: любой дом может его только улучшить.

```python
group = [0, 0, None, 5]
```

```python
for dwellings, minutes, urgency_class in [(1, 12.5, 4), (3, 14.0, 3), (1, 9.0, 5)]:
    group[0] += 1
    group[1] += dwellings
    if group[2] is None or minutes > group[2]:
        group[2] = minutes
    group[3] = min(group[3], urgency_class)

```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке.

```python
group
```

```
[3, 5, 14.0, 3]
```

Три дома, пять жилищ, самое долгое время 14 минут, самый срочный класс 3.

| Строка | Что делает |
|---|---|
| `for dwellings, minutes, urgency_class in [...]` | перебор трёх домов; тройка каждого дома сразу раскладывается на три имени |
| `group[0] += 1` | ещё одно здание |
| `group[1] += dwellings` | и его жилища |
| `if group[2] is None or minutes > group[2]:` | времени в счётчике ещё нет, или у этого дома оно дольше — тогда записываем его |
| `group[3] = min(group[3], urgency_class)` | самый срочный класс — наименьший номер |

В скрипте такой счётчик будет у каждого участка с домами, а лежать они будут в словаре «номер участка → счётчик».

Счётчик потом надо записать в четыре поля участка. Слой принимает значения словарём «номер поля → значение». Такой словарь собирает пара `zip` и `dict`. Пусть номера четырёх полей — 3, 4, 5 и 6:

```python
dict(zip([3, 4, 5, 6], group))
```

```
{3: 3, 4: 5, 5: 14.0, 6: 3}
```

`zip` соединяет два списка по порядку: первый номер с первым значением, второй со вторым. `dict` делает из этих пар словарь. Так же мы записывали время в скрипте времени зданий.

**Поля участка: три формулы.** У участка должны быть свои поля: из какой он карты, его номер и его длина. Пустые поля мы добавляли алгоритмом `native:fieldcalculator` с формулой `NULL`. Формула может и считать. Она пишется на языке выражений QGIS — том же, что в калькуляторе полей в окне программы. Попробуем на участках BTN три формулы подряд; результат каждого шага — вход следующего.

```python
trial = processing.run("native:fieldcalculator", {"INPUT": pieces, "FIELD_NAME": "line_source", "FIELD_TYPE": 2, "FIELD_LENGTH": 3, "FIELD_PRECISION": 0, "FORMULA": "'BTN'", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
trial = processing.run("native:fieldcalculator", {"INPUT": trial, "FIELD_NAME": "section", "FIELD_TYPE": 1, "FIELD_LENGTH": 6, "FIELD_PRECISION": 0, "FORMULA": "$id", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
trial = processing.run("native:fieldcalculator", {"INPUT": trial, "FIELD_NAME": "length_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 8, "FIELD_PRECISION": 1, "FORMULA": "length($geometry)", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
piece = next(trial.getFeatures())
```

```python
piece["line_source"], piece["section"], round(piece["length_m"], 1)
```

```
('BTN', 1, 492.7)
```

У первого участка слоя карта `BTN`, номер 1 и длина 492,7 м.

| Что в вызове | Что значит |
|---|---|
| `"FIELD_TYPE": 2` | тип поля — текст; `1` — целое число, `0` — число с дробной частью |
| `"FIELD_LENGTH"`, `"FIELD_PRECISION"` | сколько знаков в поле всего и сколько из них после запятой |
| `"FORMULA": "'BTN'"` | текст на языке выражений пишется в одинарных кавычках; двойные кавычки снаружи — кавычки Python |
| `"FORMULA": "$id"` | номер объекта в слое |
| `"FORMULA": "length($geometry)"` | длина геометрии объекта на плоскости, в единицах системы координат; у нас в метрах |

**Две карты — в один слой.** Линии OpenStreetMap режутся так же. Два слоя участков склеивает в один алгоритм `native:mergevectorlayers`:

```python
lines_osm = project.mapLayersByName("lines_osm")[0]
```

```python
pieces_osm = processing.run("native:splitlinesbylength", {"INPUT": lines_osm, "LENGTH": 500, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
both = processing.run("native:mergevectorlayers", {"LAYERS": [pieces, pieces_osm], "CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces.featureCount(), pieces_osm.featureCount(), both.featureCount()
```

```
(476, 535, 1011)
```

476 участков BTN и 535 участков OpenStreetMap, вместе 1011.

```python
len(both.fields())
```

```
25
```

В склеенном слое 25 полей: поля обеих карт и служебные поля склейки. Участку ни одно из них не нужно. Поэтому в скрипте каждая карта получит поле `line_source` до склейки, а после склейки алгоритм `native:retainfields` оставит из всех полей только его.

**Одна оговорка.** Инструмент читает две карты, и одна и та же настоящая линия часто нарисована на обеих. Участков поэтому больше, чем настоящих кусков линий: участок BTN и участок OpenStreetMap могут лежать рядом. Дом при этом не считается дважды: он присоединён к одному, ближайшему. Из какой карты участок, записано в поле `line_source`.

**Коротко:** линии режутся на участки по 500 м; дом ближе 100 м присоединяется к ближайшему участку; расстояние до участка обязано совпасть с расстоянием до линии; четыре числа участка копятся в счётчике; поля участка считает калькулятор полей; две карты склеиваются в один слой.

## Кирпичик 7. Скрипт срочности

Всё, из чего состоит скрипт, мы уже сделали руками: класс одного дома, резку линий, ближайший участок, счётчик участка, поля участка, склейку двух карт. Скрипт делает то же самое для всех домов и всех участков и добавляет проверки. Он длинный, поэтому пишем его семью частями, сверху вниз, и каждую часть разбираем сразу. Запускаем один раз, в конце: каждая часть опирается на предыдущие.

Строки скрипта знакомы нам по прежним скриптам папки `scripts`. Новое слово Python в нём одно — `any`. Попробуем его в консоли:

```python
any(value is None for value in [3, None, 5]), any(value is None for value in [3, 4, 5])
```

```
(True, False)
```

`any` отвечает на вопрос «есть ли хоть один»: `True`, если условие выполнено хотя бы для одного значения. В первом списке есть `None`, во втором нет.

Создадим в VS Code, в папке `linereach_lena/scripts`, файл `09_01_urgency.py`. Части вписываем в него одну под другой; между частями — одна пустая строка.

### Часть 1. Заголовок, настройки, данные

```python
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
```

Комментарий наверху отвечает на четыре вопроса: что скрипт считает, куда сохраняет, как его запускать и чьи данные в нём использованы.

| Строка | Что делает |
|---|---|
| `import processing` | алгоритмы QGIS: резка, калькулятор полей, склейка, запись в файл |
| `import linereach_core as core` | ядро; в папке `scripts` лежит файл-указатель на ядро из папки инструмента, поэтому этот `import` работает сразу |
| `section_m = 500` | длина участка в метрах: наш выбор |
| `min_buildings = 5` | порог малых чисел из задания: числа, за которыми меньше пяти жилых зданий, не печатаются |
| `home = Path(project.homePath())` | рабочая папка `linereach_lena` |
| `tool_folder = home.parent / "linereach"` | папка инструмента: она лежит рядом с рабочей |
| `if str(tool_folder) not in sys.path:` и строка под ней | добавляем папку инструмента в список, где Python ищет модули, если её там ещё нет |
| `import linereach_qgis` | модуль слоя QGIS лежит в папке инструмента; найти его Python может только после предыдущей строки, поэтому этот `import` стоит не наверху файла |
| `bands = core.read_bands(...)`, `urgency = core.read_urgency(...)` | интервалы расстояния и матрица срочности; ядро проверяет оба файла при чтении |
| `buildings_file`, `sections_file` | два файла результата |

На своих данных в этой части меняются три настройки: длина участка, порог и система координат.

### Часть 2. Проверяем вход

```python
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
```

Скрипту нужны три слоя проекта: здания со временем и линии двух карт.

| Строка | Что делает |
|---|---|
| `found = project.mapLayersByName(name)` | список слоёв проекта с таким именем |
| `if not found: raise ValueError(...)` | слоя нет — остановка с сообщением, что сделать |
| `if found[0].crs().authid() != target_crs: raise ...` | слой не в той системе координат — остановка: все три слоя должны лежать в одной системе координат с метрами, у нас это `EPSG:25830` |
| `layers[name] = found[0]` | словарь «имя → слой» |
| `sorted(urgency)` | номера интервалов расстояния из матрицы, по порядку: перебор словаря даёт его ключи |
| `[band.band for band in bands]` | номера интервалов из файла интервалов |
| `if sorted(urgency) != [...]: raise ...` | матрица и файл интервалов должны говорить об одних и тех же интервалах, иначе какому-то дому не найдётся класса |
| `last_band = bands[-1].band` | номер последнего интервала, у нас 5; дом в нём — «не у линии» |

На своих данных здесь меняются имена трёх слоёв.

### Часть 3. Режем линии на участки

```python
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
```

То, что мы пробовали в консоли, теперь идёт для обеих карт.

1. Цикл по двум картам. Каждую режет `native:splitlinesbylength`, потом калькулятор полей пишет в поле `line_source` имя карты, и слой участков уходит в список `parts`. Запись `f"'{source}'"` подставляет имя карты внутрь одинарных кавычек: получается формула `'BTN'` или `'OSM'`.
2. `native:mergevectorlayers` склеивает слои списка `parts` в один.
3. `native:retainfields` оставляет в нём одно поле — `line_source`.
4. Список `new_fields` описывает шесть новых полей участка. Каждое поле — пять значений: имя, тип, длина, число знаков после запятой, формула. Цикл раскладывает пятёрку на пять имён и для каждого поля один раз вызывает калькулятор полей.
5. `sections.setName("line_sections")` даёт слою имя.

Шесть полей участка:

| Поле | Тип | Формула | Что в нём |
|---|---|---|---|
| `section` | целое | `$id` | номер участка |
| `length_m` | дробное, один знак | `length($geometry)` | длина участка, м |
| `buildings` | целое | `0` | число домов у участка; пока ноль |
| `dwellings` | целое | `0` | число жилищ в них; пока ноль |
| `longest_min` | дробное, два знака | `NULL` | самое долгое время доезда среди этих домов; пока пусто |
| `urgency` | целое | `NULL` | самый срочный класс среди них; пока пусто |

У домов и жилищ начальное значение ноль, а у времени и класса — пусто, и это разные вещи. Участок без домов честно имеет ноль домов и ноль жилищ. А времени и класса у него нет совсем: ноль минут или класс 0 были бы неправдой.

На своих данных здесь меняются имена слоёв линий и названия карт в первой строке цикла. Если карта одна, в списке остаётся одна пара.

### Часть 4. Класс каждого дома и счётчики участков

```python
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
```

Это середина скрипта: один проход по всем зданиям.

Сначала три заготовки. `index` — пространственный индекс участков, который хранит их геометрии. `section_of_id` — словарь «номер объекта слоя → номер участка из поля `section`»: индекс отвечает номером объекта, а нам нужен номер участка. `building_values` и `groups` — два пустых словаря для результатов: в первый пойдут класс и участок каждого дома, во второй — счётчики участков.

Потом цикл. Для каждого здания:

| Строка | Что делает |
|---|---|
| `urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)` | класс здания по правилу ядра, по ночному времени |
| `section = None` | участка у здания пока нет |
| `if building["band"] < last_band:` | здание ближе 100 м к линии — только такие присоединяем к участкам |
| `distance, section_id = linereach_qgis.nearest_line(index, building.geometry())` | расстояние до ближайшего участка и номер его объекта |
| `largest_difference = max(largest_difference, abs(distance - building["distance_m"]))` | та самая проверка, которую мы сделали для одного дома: насколько расстояние до участка отличается от записанного расстояния до линии; запоминаем наибольшую разницу |
| `section = section_of_id[section_id]` | номер участка |
| `group = groups.setdefault(section, [0, 0, None, 5])` | счётчик этого участка; если его ещё нет в словаре, `setdefault` сначала кладёт туда пустой счётчик |
| четыре строки с `group[...]` | тот же счётчик, что на трёх придуманных домах |
| `building["minutes_night"] is not None and (...)` | у здания может не быть ночного времени; такое здание время участка не меняет |
| `building_values[building["localId"]] = (urgency_class, section)` | класс и участок здания — в словарь по его номеру; у дальних зданий участок `None` |

На своих данных в этой части ничего не меняется.

### Часть 5. Записываем числа в слои

```python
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
```

Посчитанное лежит в двух словарях. Теперь переносим его в слои.

**Участки.** `positions` — номера четырёх полей слоя участков. `changeAttributeValues` принимает словарь «номер объекта → {номер поля: значение}» и записывает всё одним вызовом. Этот словарь собирается для тех участков, у которых есть счётчик в `groups`; `dict(zip(positions, ...))` раскладывает четыре числа счётчика по четырём полям. Участки без домов остаются с начальными значениями: ноль, ноль, пусто, пусто.

**Здания.** Начинаем со слоя времени зданий. Калькулятор полей дважды добавляет к нему пустое целое поле: `urgency` и `section`. Каждый вызов отдаёт новый слой в памяти, исходный слой проекта не меняется. Потом слой получает имя `buildings_urgency`, и тем же способом — `positions`, `dict(zip(...))`, `changeAttributeValues` — в два поля каждого здания записываются его класс и его участок из словаря `building_values`.

На своих данных в этой части ничего не меняется.

### Часть 6. Проверяем результат и печатаем итоги

```python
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
```

Сначала три проверки. Каждая останавливает скрипт с понятным сообщением, и до сохранения дело не доходит.

| Проверка | Что ловит |
|---|---|
| `if any(value[0] is None for value in building_values.values()):` | хоть у одного здания нет класса |
| `if largest_difference > 0.006:` | ближайший участок оказался не той линией, до которой записано расстояние; поле `distance_m` хранится до сантиметра, поэтому разницу до 0,006 м допускаем |
| `if in_sections != sum(...)` | жилища, розданные участкам, не сходятся с жилищами зданий ближе 100 м: дом потерян или посчитан дважды |

Потом итоги по классам. Цикл копит в словаре `by_class` число зданий и жилищ каждого класса — тем же приёмом `setdefault`, что и счётчики участков. Перед печатью итоги проходят правило малых чисел:

| Строка | Что делает |
|---|---|
| `{("all", urgency_class): by_class[urgency_class] for urgency_class in classes}` | таблица для правила: одна строка `all`, столбцы — классы; в клетке число зданий и жилищ |
| `hidden = core.cells_to_hide(..., ["all"], classes, min_buildings)` | функция ядра отвечает, какие клетки печатать нельзя |
| `if ("all", urgency_class) in hidden:` | класс скрыт — вместо чисел печатаем, что он не показан |

Потом итоги по участкам: сколько участков всего, сколько километров у каждой карты, у скольких участков есть дома, и по классам — число участков и их длина. Класс, скрытый у зданий, не печатается и у участков: `continue` переходит к следующему классу.

| Строка | Что делает |
|---|---|
| `with_buildings = [section for section in sections.getFeatures() if section["buildings"] > 0]` | участки, у которых есть дома |
| `km = {source: sum(...) / 1000 for source in ["BTN", "OSM"]}` | словарь «карта → километры её участков» |
| `sorted({section["urgency"] for section in with_buildings})` | классы, которые встретились у участков, по порядку и без повторов |
| `{...:.1f}`, `{...:.3f}` | число с одним знаком после запятой; с тремя |

Последняя строка печати сообщает результат двух проверок: наибольшую разницу расстояний и сумму жилищ по участкам.

На своих данных в этой части ничего не меняется.

### Часть 7. Сохраняем

```python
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
```

Цикл идёт по двум парам «слой, файл»: слой срочности зданий — в файл зданий, слой участков — в файл участков.

| Строка | Что делает |
|---|---|
| `processing.run("native:package", {..., "OVERWRITE": False})` | пишет слой в файл GeoPackage; `False` значит «не стирать файл»: другие слои в нём остаются, а слой с тем же именем заменяется |
| `if project.mapLayersByName(layer.name()):` | слой с таким именем уже есть в проекте — добавлять нечего |
| `saved_layer = QgsVectorLayer(f"{file}\|layername={layer.name()}", layer.name(), "ogr")` | иначе открываем слой из файла |
| `if not saved_layer.isValid(): raise ...` | не открылся — остановка |
| `project.addMapLayer(saved_layer)` | добавляем в проект |

Сохраним файл (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux). В файле должно получиться 153 строки. Откроем его в редакторе консоли Python и запустим (**Run Script**):

```
buildings_urgency: 4183 buildings; near a line (band below 5): 1573
  class 1: not shown (fewer than 5 buildings, or found by subtraction)
  class 2: not shown (fewer than 5 buildings, or found by subtraction)
  class 3: 184 buildings, 284 dwellings
  class 4: 504 buildings, 584 dwellings
  class 5: 3456 buildings, 7287 dwellings
line_sections: 1011 sections of at most 500 m; BTN 221.8 km, OSM 231.0 km; with buildings near them: 219
  class 1: not shown, as for the buildings
  class 2: not shown, as for the buildings
  class 3: 59 sections, 24.8 km
  class 4: 68 sections, 31.0 km
  class 5: 69 sections, 32.1 km
check: the nearest section is the nearest line for all 1573 buildings (largest difference 0.005 m); dwellings in the sections: 2310
saved: buildings.gpkg, layer buildings_urgency
added to the project: buildings_urgency, 4183 features, EPSG:25830
saved: sections.gpkg, layer line_sections
added to the project: line_sections, 1011 features, EPSG:25830
```

Прочитаем по порядку.

**Здания.** Класс есть у всех 4183. Ближе 100 м к линии стоят 1573 здания. В третьем классе 184 здания и 284 жилища, в четвёртом 504 и 584. В пятом — 3456 зданий: это все дома дальше 100 м и те из ближних, до которых недалеко ехать.

**Две строки скрыты.** В одном из двух первых классов меньше пяти зданий, и по правилу задания такое число не печатается [1]. Но если скрыть только его, оно находится вычитанием: всего 4183, остальные классы напечатаны. Поэтому правило ядра скрыло и соседний класс — наименьший из показанных. Делает это функция ядра `cells_to_hide`: она получает таблицу «клетка → число зданий и жилищ», имена строк и столбцов и порог, а отдаёт множество клеток, которые печатать нельзя. Здесь таблица из одной строки `all`.

**Участки.** Линии двух карт разрезаны на 1011 участков. Длины сходятся с длинами линий в зоне: 221,8 км BTN и 231,0 км OpenStreetMap. Дома есть у 219 участков. Участки тех же двух классов скрипт тоже не печатает по отдельности: класс участка — это класс его самого срочного дома, и строка «один участок первого класса» рассказала бы о тех же нескольких зданиях.

**Проверка в скрипте.** Для всех 1573 домов расстояние до ближайшего участка совпало с записанным расстоянием до ближайшей линии, наибольшая разница — 0,005 м, это округление поля до сантиметра. Жилищ по участкам 2310.

Сохраним проект: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux.

**Коротко:** скрипт срочности даёт каждому зданию класс, режет линии на участки, присоединяет ближние дома к участкам и печатает только те числа, которые можно показывать.

## Проверяем результат вторым способом

**Класс — прямым условием.** Третий класс по таблице — это четыре клетки: первый интервал расстояния и меньше 10 минут; второй и от 10 до 20; третий и от 20 до 30; четвёртый и 30 минут или больше. Посчитаем такие здания без матрицы и без ядра, одним условием:

```python
result = project.mapLayersByName("buildings_urgency")[0]
```

```python
sum(1 for f in result.getFeatures() if (f["band"] == 1 and f["minutes_night"] < 10) or (f["band"] == 2 and 10 <= f["minutes_night"] < 20) or (f["band"] == 3 and 20 <= f["minutes_night"] < 30) or (f["band"] == 4 and f["minutes_night"] >= 30))
```

```
184
```

184 — столько же напечатал скрипт. Четвёртая клетка в Lena пуста: самое долгое время — 27,6 минуты.

**Два скрытых класса вместе.** Каждый по отдельности мы не печатаем, а сумма двух и так следует из напечатанного:

```python
sum(1 for f in result.getFeatures() if f["urgency"] <= 2), sum(f["numberOfDwellings"] for f in result.getFeatures() if f["urgency"] <= 2)
```

```
(39, 41)
```

39 зданий и 41 жилище в двух самых срочных классах. Проверим вычитанием: 4183 − 184 − 504 − 3456 = 39.

То же для участков:

```python
sections_layer = project.mapLayersByName("line_sections")[0]
```

```python
sum(1 for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 2), round(sum(s["length_m"] for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 2) / 1000, 1)
```

```
(23, 9.8)
```

23 участка двух самых срочных классов, 9,8 км линий из 452,8. У участков без домов класс пустой, поэтому в условии сначала стоит проверка `is not None`. Вычитанием: 219 − 59 − 68 − 69 = 23.

**Участки без домов и с домами.**

```python
sum(1 for s in sections_layer.getFeatures() if s["buildings"] == 0), sum(1 for s in sections_layer.getFeatures() if s["buildings"] > 0)
```

```
(792, 219)
```

792 и 219 — вместе 1011. Больше трёх четвертей участков идут там, где ближе 100 м нет ни одного жилого дома.

**Длины линий — из исходных слоёв.**

```python
round(sum(f.geometry().length() for f in lines_btn.getFeatures()) / 1000, 1), round(sum(f.geometry().length() for f in project.mapLayersByName("lines_osm")[0].getFeatures()) / 1000, 1)
```

```
(221.8, 231.0)
```

Те же километры, что у участков: резка ничего не потеряла.

**Жилища ближних домов — из слоя зданий.**

```python
sum(f["numberOfDwellings"] for f in result.getFeatures() if f["band"] < 5)
```

```
2310
```

Столько же жилищ в сумме по участкам.

| Что | Чем | Итог |
|---|---|---|
| время у каждого здания | счёт `None` после пересчёта | 0 из 4183 |
| класс по матрице | прямое условие для класса 3 | 184 и 184 |
| ближайший участок — ближайшая линия | разница расстояний у 1573 домов | не больше 0,005 м |
| резка не теряет длину | сумма длин исходных линий | 221,8 и 231,0 км |
| жилища по участкам | сумма по зданиям ближе 100 м | 2310 и 2310 |

## Что мы показываем, а что нет

Оба новых слоя — результаты для тех, кто действует. В слое срочности зданий у каждого дома записан класс. В слое участков у каждого куска линии — число домов и класс. Эти слои остаются у того, кто запускает инструмент.

Наружу — в книгу, на сайт, в статью — идут только итоги: сколько зданий и жилищ в классе, сколько участков и километров в классе. И даже итоги проходят правило малых чисел.

Список участков по порядку срочности и карту участков в цветах классов мы не печатаем и не публикуем. Причин две. Первая: за участком с одним-двумя домами стоят конкретные семьи. Вторая: такой список — это рейтинг мест сети, а в плане LineReach study записано, что исследование его не составляет [2]. Распределительная компания получит его сама, запустив инструмент на своих данных.

**Правка: задание, раздел о малых числах.** Сегодня правило малых чисел впервые сработало на таблице из одной строки, и на ней хорошо видно, от чего оно защищает: скрытое число находится, если из итога строки вычесть показанные числа. В задании цель правила записана шире, чем правило умеет: «чтобы ни одно скрытое число нельзя было найти вычитанием». Правило закрывает вычитание из итога строки или столбца, а не любое вычитание. Запишем точно.

*Где.* Файл `linereach/docs/SPEC.md`, раздел `## 7. Privacy`, конец последнего предложения.

Было:

```
so that no hidden number can be found by subtraction.
```

Стало:

```
so that no hidden number can be found by subtraction from the total of its row or column.
```

Изменение одно: перед точкой добавлены слова `from the total of its row or column`. Строку версии этого файла мы сегодня уже поменяли, второй раз её не трогаем. Сохраним файл.

## Версия 0.3

Время в пути, класс срочности и участки линий готовы: результаты 1 и 2 задания полные [1].

| Результат | Что | Где |
|---|---|---|
| 1 | жилые здания с расстоянием, интервалом, жилищами, временем доезда и классом | `output/buildings.gpkg`, слой `buildings_urgency` |
| 2 | участки линий с домами рядом, самым долгим временем и классом | `output/sections.gpkg`, слой `line_sections` |

**Правка: журнал изменений.** Откроем в VS Code `linereach/CHANGELOG.md`.

*Зачем.* Версия — это запись в журнале изменений: номер, дата и что инструмент теперь умеет.

*Где.* Наверху файла, между строкой заголовка `# Changelog` и записью о версии 0.2. Новое в журнале идёт сверху. Ставим курсор в начало строки `## 0.2, …` и вставляем перед ней три новые строки: заголовок записи, пустую строку, абзац. После абзаца — пустая строка. Запись о версии 0.2 и всё, что ниже, не трогаем.

Было, начало файла:

```markdown
# Changelog

## 0.2, 25 December 2026
```

Стало:

```markdown
# Changelog

## 0.3, 27 December 2026

The third version. It is not a release. Travel time from the nearest fire station of the responsible service for every residential building, by day and by night; the urgency class of every building from the urgency matrix, a settings file whose values are our choice; the lines cut into sections, each with the buildings and dwellings near it, the longest travel time among them and the most urgent class. Outputs 1 and 2 of the specification are complete.

## 0.2, 25 December 2026
```

Дата в заголовке — день, когда версия закончена; пишем её по-английски, у нас `27 December 2026`. В записи сказано, что версия 0.3 — ещё не выпуск, и что в неё вошло: время доезда днём и ночью, класс срочности по матрице из файла настроек, значения которой — наш выбор, и участки линий с домами, жилищами, самым долгим временем и самым срочным классом. Результаты 1 и 2 задания полные. Сохраним файл.

**Правка: описание инструмента.** Откроем в VS Code `linereach/README.md`.

*Зачем.* Описание — первое, что читает человек, открывший папку инструмента. В его разделе `Status` записано, какая версия готова и что она умеет. Вместе с записью в журнале изменений обновляем и эту запись.

*Где.* В конце файла, раздел `## Status`. В нём один абзац; заменяем его целиком. Заголовок раздела и всё, что выше, не трогаем.

Было, у нас:

```markdown
Version 0.2 is complete (25 December 2026, `CHANGELOG.md`): the distance and band of every residential building as one Processing algorithm with a run report, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Стало:

```markdown
Version 0.3 is complete (27 December 2026, `CHANGELOG.md`): distance, band, travel time and urgency class for every residential building, and line sections with the buildings near them. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Дату пишем свою, ту же, что в журнале изменений. Сохраним файл.

Константу `TOOL_VERSION` в модуле алгоритма сегодня не трогаем: она попадает в отчёт о запуске алгоритма «Distance to power lines», а сам алгоритм в панели Processing не менялся — время, срочность и участки пока считают скрипты рабочей папки.

**Записываем в историю.** В терминале VS Code, из папки `linereach`, сначала смотрим, что изменилось:

```
git status
```

В ответе должно быть восемь файлов. Семь изменённых: `CHANGELOG.md`, `README.md`, `config/road_speeds.csv`, `docs/ASSUMPTIONS.md`, `docs/SPEC.md`, `linereach_core.py`, `tests/test_core.py`. И один новый: `config/urgency_matrix.csv`. Если в списке есть другой файл или какого-то нет, сначала разбираемся почему. Команда `git diff` покажет сами изменения строка за строкой: убранные строки с минусом, новые с плюсом. Сверим их с блоками «Было» и «Стало» этого урока.

Потом записываем и публикуем:

```
git add config/road_speeds.csv config/urgency_matrix.csv linereach_core.py tests/test_core.py docs/ASSUMPTIONS.md docs/SPEC.md CHANGELOG.md README.md
git commit -m "Version 0.3: urgency matrix and urgency class in the core; pedestrian streets; buildings joined to the nearest node a station reaches"
git push
```

Скрипт срочности и поправленный скрипт времени зданий лежат в рабочей папке `linereach_lena`, она не репозиторий; в папку инструмента они придут, когда станут алгоритмами.

## Это интересно

Десять минут — граница нашего первого интервала времени — число не случайное для пожарных. Пожарная служба города Madrid в своей хартии услуг обязуется приезжать на срочные вызовы меньше чем за 10 минут в 75 % случаев и держать среднее время около семи с половиной минут; за 2023 год среднее вышло 6,48 минуты [8]. Это время от отправки машины до приезда, в большом городе с частью в каждом районе. В Lena одна только дорога, без сборов и без снега, для середины списка домов занимает 12 минут.

## Секреты программиста

**Чини правило, а не симптом.** Девять домов без дороги выглядели как нехватка одного класса в файле. Мы добавили класс — и получили семь других домов. Симптом переехал; причина осталась. Когда исправление сдвигает ошибку в соседнее место, искать надо на шаг глубже.

**Перед правкой — снимок «было».** Словарь `before` стоил одной строки, а без него мы бы не узнали ни про семь новых домов, ни про 66 изменившихся времён.

**Решение без формулы — в таблицу, таблицу — в файл.** Матрицу срочности можно было спрятать в код цепочкой `if`. В файле настроек её видно целиком, её может поменять пользователь, и у каждой клетки есть столбец «откуда».

**Правило скрытия — до `print`.** Скрипт печатает итоги через `cells_to_hide`. Тогда малое число не попадёт ни в консоль, ни в снимок экрана, ни в отчёт — даже по рассеянности.

**Проверка, которая ничего не стоит.** Участки — та же линия. Значит, расстояние до ближайшего участка обязано совпасть с уже записанным расстоянием. Такие совпадения «по построению» — самые дешёвые тесты: одна строка в цикле.

## Новые термины

| Термин | Что значит |
|---|---|
| класс срочности, `urgency` | число от 1 (первый) до 5: насколько срочно смотреть на дом или участок |
| матрица срочности, файл срочности | таблица решений в `config/urgency_matrix.csv`: интервал расстояния × интервал времени → класс |
| таблица решений | правило, записанное не формулой, а готовым ответом для каждого сочетания условий |
| интервал времени | промежуток минут в файле срочности: нижняя граница входит, верхняя нет |
| `read_urgency`, `urgency_class` | функции ядра: прочитать и проверить файл срочности; класс по интервалу и минутам |
| `X if условие else Y` | развилка в одну строку |
| `continue` | в цикле: перейти к следующему шагу, не выполняя остаток тела |
| `any(...)` | «есть ли хоть один» |
| участок линии, `line_sections` | кусок линии не длиннее заданной длины (у нас 500 м) с домами рядом |
| `section_m` | настройка скрипта: длина участка |
| `length($geometry)` | язык выражений QGIS: длина на плоскости, в единицах системы координат |
| `$id` | язык выражений QGIS: номер объекта в слое |
| `highway=pedestrian` | тег OpenStreetMap: пешеходная улица |
| достижимый узел | узел графа дорог, до которого от части есть путь |

## Возможные ошибки

**`AttributeError: module 'linereach_core' has no attribute 'read_urgency'`** — QGIS помнит ядро, загруженное до правок. Перезапустите QGIS. Или ядро сохранено не в папке инструмента `linereach`.

**`ValueError: urgency_matrix.csv: the columns must be ['band', 'from_min', 'to_min', 'urgency_class', 'source'], found [...]`** — в первой строке файла срочности опечатка или лишний пробел после запятой.

**`ValueError: urgency_matrix.csv, line 5: the time band starts at 30.0 min, expected 20.0`** — пропущена строка или перепутаны границы: каждый интервал времени должен начинаться там, где кончился предыдущий.

**`ValueError: urgency_matrix.csv, band 4: the last time band must have no upper boundary`** — у последней строки интервала расстояния заполнена `to_min`. Оставьте её пустой: две запятые подряд.

**`FAILED (failures=1)` в тесте `test_speeds_file`, строка `AssertionError: 16 != 17`** — строка `pedestrian` не дописана в файл скоростей или файл не сохранён.

**`ModuleNotFoundError: No module named 'linereach_qgis'`** — в консоли не выполнена строка `sys.path.append(str(tool_folder))`, или модуль слоя QGIS лежит не в папке инструмента.

**Скрипт времени зданий снова печатает строки `not reached`** — в цикле по узлам нет двух новых строк, или они стоят после строки `feature = QgsFeature(nodes.fields())`. Они должны быть первыми в теле цикла.

**`ValueError: the nearest section is ... m off the stored distance to the nearest line`** — слой времени зданий посчитан по другим линиям, чем лежат в проекте сейчас. Запустите заново скрипт расстояний и следующие за ним.

## Проверьте на своих данных

**Свои пешеходные улицы.** После добавления класса `pedestrian` сравните времена «до» и «после» словарём, как мы. Сколько зданий получили время, сколько его потеряли, у скольких оно изменилось?

**Свои дома вдали от дорог.** Посмотрите на `access_m`: сколько зданий дальше 100 м от своего узла и какое самое дальнее. Откройте несколько таких на ортофото: что ведёт к дому на самом деле?

**Своя матрица.** Обсудите таблицу с тем, кто будет пользоваться результатом: границы времени и классы — его решение. Запишите свой вариант в файл срочности до запуска и поставьте в столбец `source`, кто и когда так решил.

**Своя длина участка.** Поменяйте `section_m` на длину, удобную вашей бригаде, и посмотрите, как меняется число участков с домами.

## Три вопроса

1. Мы добавили класс `pedestrian`, и девять домов получили время. Почему этого оказалось мало?

:::{dropdown} Ответ
Потому что причина была не в классе дороги, а в правиле привязки: здание присоединялось к ближайшему узлу графа, даже если до этого узла нельзя доехать. Вместе с пешеходными улицами в граф пришли новые оторванные куски, и для семи других зданий ближайшим стал узел на таком куске. Исправлять пришлось правило: присоединять к ближайшему узлу, до которого доезжает часть.
:::

2. Почему матрица срочности лежит в файле настроек с пометкой `our choice`, а не записана формулой в коде?

:::{dropdown} Ответ
Потому что это решение, а не измерение: ни норма, ни наука не говорят, что срочнее — дом в 8 метрах и 6 минутах или дом в 40 метрах и 25 минутах. Решение должно быть на виду, с указанием, чьё оно, и тот, кто пользуется инструментом, должен иметь возможность записать своё, не трогая программу. А устойчивость ответа к этому выбору проверяется отдельно, пересчётом с другими границами.
:::

3. Скрипт скрыл число зданий не только в классе, где их меньше пяти, но и в соседнем. Зачем?

:::{dropdown} Ответ
Общее число зданий известно, и остальные классы напечатаны. Если скрыть одну клетку, её значение находится вычитанием. Поэтому, пока в строке ровно одна скрытая клетка, правило ядра скрывает ещё одну — наименьшую из показанных. Сумму двух скрытых узнать можно, каждое число по отдельности — нет.
:::

## Три задания

1. Сколько участков линий относится к трём самым срочным классам, от первого до третьего? Посчитайте по слою участков в консоли.

:::{dropdown} Ответ
У участков без домов класс пустой, поэтому сначала проверяем, что он есть.

```python
sum(1 for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 3)
```

```
82
```

82 участка: 23 в двух самых срочных классах вместе и 59 в третьем.
:::

2. Дом стоит ровно в 25,0 метра от линии. В какой интервал расстояния он попадёт? Проверьте функцией ядра.

:::{dropdown} Ответ
Нижняя граница входит в интервал, верхняя нет: 25,0 м — начало третьего интервала.

```python
core.band_for_distance(25.0, core.read_bands(tool_folder / "config" / "distance_bands.csv"))
```

```
3
```
:::

3. Посчитайте словарём, у скольких зданий слоя срочности зданий ближайшая линия с карты BTN и у скольких — с карты OpenStreetMap.

:::{dropdown} Ответ
Счёт словарём: `get` отдаёт прежнее число или ноль, если ключа ещё нет.

```python
counts = {}
```

```python
for f in result.getFeatures():
    counts[f["line_source"]] = counts.get(f["line_source"], 0) + 1

```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке.

```python
counts
```

```
{'OSM': 1939, 'BTN': 2244}
```

У 2244 зданий ближайшая линия с карты BTN, у 1939 — с карты OpenStreetMap; вместе 4183.
:::

## Источники

1. LineReach: задание `docs/SPEC.md` (вход «Urgency matrix», расчёт, результаты 1 и 2, раздел о малых числах), план версий `docs/ROADMAP.md`, правила проверки `CHECKS.md` (проверка «Robustness»), допущения `docs/ASSUMPTIONS.md`, A6 и A7. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, регистрация на OSF, план анализа: раздел 13 (разведочные анализы: время доезда по интервалам расстояния и классы срочности инструмента для Lena и Cabrales), раздел 15 (исследование не составляет рейтинг объектов сети по уязвимости; результаты по зданиям остаются у пользователя инструмента). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. Dirección General del Catastro, INSPIRE Buildings, Lena, выпуск 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
4. Instituto Geográfico Nacional, BTN, тема «Energia», выпуск 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
5. OpenStreetMap, выгрузка Geofabrik для Asturias, данные до 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
6. OpenStreetMap Wiki, Tag:highway=pedestrian: пешеходная улица. <https://wiki.openstreetmap.org/wiki/Tag:highway%3Dpedestrian>
7. Ответы получены у нас 27.12.2026: консоль и скрипты — QGIS 4.4.0 (macOS); тесты — Python из QGIS 4.4.0 в терминале VS Code.
8. Ayuntamiento de Madrid, «Carta de Servicios de Bomberos 2024», данные 2023 года: среднее время ответа на срочные вызовы 6,48 мин; обязательство — меньше 10 минут в 75 % срочных вызовов, среднее 7,5 минуты (время от отправки ресурсов до прибытия). <https://madrid.es/UnidadesDescentralizadas/Calidad/CARTAS%20SERVICIOS/SistemaCartasServicio/05%20CS_Bomberos/DEFINITIVA/ficheros/Folleto-CSBomberos2024.pdf> (открыто 27.12.2026).
