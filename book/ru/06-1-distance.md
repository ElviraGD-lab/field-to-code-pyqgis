---
title: "Расстояние от стены дома до линии"
---

## Где мы остановились

Все части, из которых складывается ответ инструмента, у нас уже есть. Слой жилых зданий Lena — 4183 здания с числом жилищ. Слой линий BTN — 57 линий, у каждой код класса напряжения в поле `tensi_0710`. Слой линий OSM — 132 линии, напряжение в поле `voltage` текстом. Слой приходов с итогами. Все слои в EPSG:25830, в метрах.

Не хватает главного числа: как далеко каждый дом от линии. Правила, по которым мы его мерим, записаны в задании давно:

- от стены дома, то есть от контура здания, а не от его центра;
- до линии на карте, то есть до оси линии, а не до крайнего провода (допущение A2);
- если карт две, берём ближайшую линию любой из них и записываем, с какой карты она и какого класса напряжения.

Сегодня мы посчитаем это расстояние для каждого жилого здания.

Файлы и слои урока. Два имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `residential_buildings` | **слой жилых зданий** | жилые здания Lena с числом жилищ |
| слои `lines_btn`, `lines_osm` | **слой линий BTN**, **слой линий OSM** | линии двух карт в зоне 1 км, из файла линий `output/lines.gpkg` |
| `scripts/linereach_core.py` | **ядро** | наши правила на чистом Python; сегодня из него нужны `parse_voltage` и `voltage_class` |
| `scripts/06_01_distance.py` | **скрипт расстояний** | новый скрипт: считает расстояние от каждого жилого здания до ближайшей линии и сохраняет |
| слой `buildings_distance` | **слой расстояний** | новый слой в файле зданий `output/buildings.gpkg`: жилые здания с расстоянием, картой и классом ближайшей линии |

## Подготовка: три слоя

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [5]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужны `residential_buildings`, `lines_btn` и `lines_osm`. Если какого-то нет, открываем в редакторе скрипт, который его делает, нажимаем **Run Script** и сохраняем проект. Для `residential_buildings` это скрипт зданий `scripts/05_08_buildings.py`, для `lines_btn` — скрипт линий BTN `scripts/05_01_lines_btn.py`, для `lines_osm` — скрипт линий OSM `scripts/05_02_lines_osm.py`.

Возьмём три слоя по именам:

```python
buildings = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

И спросим у каждого число объектов и систему координат:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [buildings, lines_btn, lines_osm]]
```

```
[('residential_buildings', 4183, 'EPSG:25830'), ('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

Все три в EPSG:25830: расстояния выйдут в метрах.

## Что мы хотим узнать

Для каждого жилого здания: расстояние от его стены до ближайшей линии, с какой карты эта линия и какого она класса напряжения.

Картина урока:

```
one building
   |
   |-- nearest BTN line (spatial index)  -> distance_btn, class from tensi_0710
   |-- nearest OSM line (spatial index)  -> distance_osm, class from voltage
   |
   v
the smaller distance wins  ->  distance_m, line_source, voltage_class  ->  three new fields
```

По шагам:

1. **Одно здание, одна линия.** Что значит «расстояние от стены» для контура здания и линии.
2. **Ближайшая линия.** Её находит пространственный индекс, по одному на каждую карту.
3. **Класс линии.** У BTN он записан, у OpenStreetMap его надо получить из текста напряжения.
4. **Все здания.** Тот же расчёт в цикле, ответы — в словарь.
5. **Ответы — в поля слоя.** Три новых поля и запись в них.

Новое умение урока — расстояние от каждого объекта одного слоя до ближайшего объекта другого слоя, с полями того, ближайшего, объекта. Код относится к слою QGIS. Из ядра мы берём готовые правила классов напряжения.

Проверка урока: другой инструмент QGIS, `native:joinbynearest`, считает те же расстояния своим способом, и они совпадают с нашими.

## Данные урока

Новых данных нет: работаем со слоем жилых зданий (кадастр, выпуск 21.08.2026), слоем линий BTN (выпуск 26.06.2026) и слоем линий OSM (данные до 13.12.2026), все в EPSG:25830. Подписи:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
```

## Кирпичик 1. Расстояние от стены

Возьмём первое жилое здание слоя:

```python
first = next(buildings.getFeatures())
```

```python
first["numberOfDwellings"], QgsWkbTypes.displayString(first.geometry().wkbType())
```

```
(2, 'MultiPolygon')
```

Здание с двумя жилищами, контур — составной многоугольник. Как вообще мерить расстояние от многоугольника до линии?

Метод геометрии `distance` отвечает наименьшим расстоянием между двумя геометриями: из всех пар «точка одной, точка другой» он берёт самую близкую [2]. Для контура здания ближайшая к линии точка всегда лежит на его границе, то есть на стене. Поэтому `distance` от контура и есть расстояние от стены. А если линия на карте проходит прямо через контур, у двух геометрий есть общая точка, и расстояние равно нулю.

```
        line
  ------------------------------
            ^
            | distance = from the nearest point of the wall
     +------+------+
     |             |
     |   building  |
     |      x      |   x: centre, farther away
     +-------------+
```

Чтобы сравнить расстояние от стены и от центра на настоящем доме, нужна ближайшая к нему линия. Найдём её пространственным индексом. Это каталог коробок, ограничивающих прямоугольников вокруг линий: по нему ближайшая линия находится без перебора всех линий подряд. С флагом `FlagStoreFeatureGeometries` индекс хранит и сами линии, поэтому мерит расстояние до настоящей линии, а не до её коробки. Индекс строим отдельно для каждой карты.

Флаг запишем в переменную, чтобы не повторять длинное имя:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

Индекс линий BTN:

```python
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=flags)
```

Индекс линий OSM:

```python
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=flags)
```

`QgsSpatialIndex` — Qgs (QGIS) + Spatial Index, пространственный индекс; `lines_btn.getFeatures()` отдаёт ему все линии слоя.

Ближайшая к первому зданию линия BTN. Метод `nearestNeighbor` («ближайший сосед») получает геометрию и сколько соседей нужно, а отвечает списком номеров линий:

```python
index_btn.nearestNeighbor(first.geometry(), 1)
```

```
[57]
```

Линия номер 57. Расстояние от здания до неё. `index_btn.geometry(57)` достаёт геометрию этой линии из индекса:

```python
index_btn.geometry(57).distance(first.geometry())
```

```
62.8530476112149
```

62,9 метра. Теперь ближайшая линия OpenStreetMap:

```python
index_osm.nearestNeighbor(first.geometry(), 1)
```

```
[118]
```

```python
index_osm.geometry(118).distance(first.geometry())
```

```
15.697937471936324
```

15,7 метра. А если бы мы мерили от центра здания? `centroid()` даёт центр контура, точку:

```python
first.geometry().centroid().distance(index_osm.geometry(118))
```

```
21.97098703088268
```

22,0 метра от центра против 15,7 от стены. Даже у небольшого дома разница больше шести метров, а у длинного она бывает в несколько раз больше. Поэтому и мерим от стены.

Что это за линии? У линии BTN спросим код класса, у линии OpenStreetMap — вид линии и текст напряжения. `getFeature(номер)` берёт объект слоя по его номеру:

```python
lines_btn.getFeature(57)["tensi_0710"], lines_osm.getFeature(118)["power"], lines_osm.getFeature(118)["voltage"]
```

```
('04', 'minor_line', '13200')
```

По BTN ближайшая к дому линия — 400 кВ, в 63 метрах. По OpenStreetMap — небольшая распределительная линия 13,2 кВ (`minor_line`), в 16 метрах. Этой небольшой линии у дома на карте BTN нет. Вот зачем инструмент берёт ближайшую линию из двух карт сразу: каждая карта видит не все линии.

**Коротко:** `distance` от контура здания — это расстояние от стены, 0, если линия пересекает контур; ближайшую линию находит `nearestNeighbor`, по индексу на каждую карту.

## Кирпичик 2. Ближайшая линия — одной функцией

Для каждого здания и каждой карты повторяется одно и то же: спросить индекс, взять геометрию, померить. Соберём это в функцию. Индекс иногда отвечает не одним номером, а несколькими: так бывает, когда две линии стоят от здания на одном расстоянии. Поэтому мерим до каждой и берём наименьшее. Функция — одна ячейка из трёх строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
def nearest_line(index, geometry):
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])
```

| Строка | Что делает |
|---|---|
| `def nearest_line(index, geometry):` | функция получает индекс и геометрию здания |
| `ids = index.nearestNeighbor(geometry, 1)` | номера ближайших линий, обычно один |
| `[(... .distance(geometry), line_id) for line_id in ids]` | список пар «расстояние, номер линии» |
| `min([...])` | наименьшая пара; пары `min` сравнивает по первому элементу, расстоянию |
| `return` | функция отвечает парой: расстояние и номер линии |

Проверим на первом здании, для обеих карт сразу:

```python
nearest_line(index_btn, first.geometry()), nearest_line(index_osm, first.geometry())
```

```
((62.8530476112149, 57), (15.697937471936324, 118))
```

Те же числа, что мы получили по шагам.

**Коротко:** `nearest_line` отвечает парой «расстояние, номер линии» до ближайшей линии индекса.

## Кирпичик 3. Класс напряжения линии OpenStreetMap

У линии BTN класс берём прямо из поля `tensi_0710`. У линии OpenStreetMap в поле `voltage` текст в вольтах, например `"13200"` или `"30000;12000"`, а может не быть ничего. Перевести текст в код класса BTN умеет ядро: `parse_voltage` даёт киловольты (наибольшее из напряжений цепей), `voltage_class` — код класса или `None`, если для такого напряжения у BTN класса нет.

Подключим ядро. Покажем консоли папку `scripts` и импортируем модуль:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

Теперь функция `class_of_tag`: для любого текста напряжения она отвечает кодом класса или словами, почему класса нет. Это та же функция, которую мы писали, когда сравнивали карты по классам напряжения. Консоль помнит функцию только до закрытия QGIS, поэтому в новом сеансе вводим её заново, одной ячейкой:

```python
def class_of_tag(voltage_tag):
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code
```

| Строка | Что делает |
|---|---|
| `if not voltage_tag: return "no tag"` | тега нет (`None` или пустой текст) |
| `try: ... except ValueError: return "unreadable"` | в теге не число, `parse_voltage` останавливается с `ValueError`; мы отвечаем «нечитаемо» и идём дальше |
| `if code is None: return "other"` | напряжение прочитано, но такого класса у BTN нет |
| `return code` | код класса: `"01"`, `"02"`, `"03"` или `"04"` |

Проверим на двух случаях:

```python
class_of_tag("20000"), class_of_tag(None)
```

```
('01', 'no tag')
```

20 кВ — класс `01`, меньше 100 кВ. Пустой тег — `no tag`.

**Коротко:** класс линии BTN — из поля `tensi_0710`; класс линии OpenStreetMap — `class_of_tag` из текста `voltage`.

## Кирпичик 4. Все здания

Теперь цикл по всем зданиям. Ответы складываем в словарь. Ключом берём кадастровый номер здания, `localId`, а не номер объекта в слое. Номер объекта у одного и того же здания в разных слоях может быть разным: когда инструмент Processing делает новый слой, он нумерует объекты заново. Кадастровый номер у здания один везде.

Пустой словарь:

```python
results = {}
```

Цикл, одна ячейка:

```python
for building in buildings.getFeatures():
    geometry = building.geometry()
    distance_btn, id_btn = nearest_line(index_btn, geometry)
    distance_osm, id_osm = nearest_line(index_osm, geometry)
    if distance_btn <= distance_osm:
        results[building["localId"]] = (distance_btn, "BTN", lines_btn.getFeature(id_btn)["tensi_0710"])
    else:
        results[building["localId"]] = (distance_osm, "OSM", class_of_tag(lines_osm.getFeature(id_osm)["voltage"]))
```

| Строка | Что делает |
|---|---|
| `distance_btn, id_btn = nearest_line(...)` | функция отвечает парой, и пара сразу раскладывается в два имени |
| `if distance_btn <= distance_osm:` | ближе линия BTN или на том же расстоянии |
| `results[...] = (distance_btn, "BTN", ...)` | записываем расстояние, карту и класс из `tensi_0710` |
| `else: ... (distance_osm, "OSM", class_of_tag(...))` | ближе линия OpenStreetMap: класс из текста напряжения |

Почему `<=`, а не `<`? Если обе карты дают одно и то же расстояние, нужно решить, какую карту записать. Мы записываем BTN: у неё есть описание с заявленной точностью. Правило стоит в коде явно, а не получается само собой.

Сколько зданий посчитано:

```python
len(results)
```

```
4183
```

Ответ для первого здания:

```python
results[first["localId"]]
```

```
(15.697937471936324, 'OSM', '01')
```

15,7 метра, линия OpenStreetMap, класс `01`. А сколько зданий, через которые линия на карте проходит прямо по контуру, с расстоянием ноль?

```python
len([r for r in results.values() if r[0] == 0])
```

```
11
```

11 зданий. `r[0]` — первый элемент тройки, расстояние. Значит ли это, что над этими домами висят провода? Не обязательно. Линия на карте лежит в нескольких метрах от настоящей (допущение A3 [1]), и ноль может значить и провод над крышей, и неточность карты. Это места для проверки по ортофото, а не вывод.

**Коротко:** цикл даёт каждому зданию тройку «расстояние, карта, класс»; ключ — кадастровый номер; у 11 зданий линия на карте пересекает контур.

## Кирпичик 5. Ответы — в поля слоя

Словарь живёт только в консоли. Нужен слой, где у каждого здания будут свои поля с ответами. Делаем это в два шага: сначала пустые поля, потом запись в них.

**Пустое поле.** Новое поле по выражению делает инструмент `native:fieldcalculator`. Выражение здесь — `NULL`, «пусто»: поле появится, но значений в нём пока не будет. Покажем на одном поле, расстоянии:

```python
with_distance = processing.run("native:fieldcalculator", {"INPUT": buildings, "FIELD_NAME": "distance_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 10, "FIELD_PRECISION": 2, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

| Параметр | Что значит |
|---|---|
| `"FIELD_NAME": "distance_m"` | имя поля: расстояние в метрах |
| `"FIELD_TYPE": 0` | тип поля числом: `0` — дробное число (`2` было бы текстом) |
| `"FIELD_LENGTH": 10`, `"FIELD_PRECISION": 2` | до 10 цифр всего, 2 после запятой: сантиметры |
| `"FORMULA": "NULL"` | значение по выражению: пусто |

```python
with_distance.fields().names()
```

```
['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m']
```

Поле на месте, последним.

**Номер поля.** Записывать значения будем не по имени поля, а по его номеру среди полей слоя. Номер даёт `fields().indexOf(имя)`:

```python
position = with_distance.fields().indexOf("distance_m")
```

```python
position
```

```
4
```

Поля считаются с нуля: `fid` — 0, `localId` — 1, … `distance_m` — 4.

**Запись.** Данные слоя хранит его провайдер, тот, кто читает и пишет данные. У нашего слоя в памяти это провайдер памяти. Спросить провайдер слоя — `dataProvider()`, записать новые значения — его метод `changeAttributeValues`. Он получает словарь словарей: номер объекта → {номер поля: значение}. Соберём его для всех зданий одной строкой:

```python
changes = {feature.id(): {position: results[feature["localId"]][0]} for feature in with_distance.getFeatures()}
```

| Часть | Что это |
|---|---|
| `{ключ: значение for feature in ...}` | словарь, собранный в цикле, как список в квадратных скобках, только в фигурных |
| `feature.id()` | номер объекта в этом слое |
| `{position: ...}` | внутренний словарь: в поле номер 4 записать … |
| `results[feature["localId"]][0]` | … расстояние этого здания: первый элемент тройки из `results` |

```python
len(changes)
```

```
4183
```

Записываем всё одним вызовом:

```python
with_distance.dataProvider().changeAttributeValues(changes)
```

```
True
```

`True` — запись прошла. Проверим первое здание:

```python
next(with_distance.getFeatures())["distance_m"]
```

```
15.7
```

Было 15,6979…, стало 15,7. Поле хранит две цифры после запятой, и при записи значение округлилось до сантиметра: 15,70. Сантиметры здесь — точность записи, а не точность данных: линия на карте BTN сама по себе ошибается на метры.

В скрипте полей три: расстояние, карта (`line_source`, текст) и класс (`voltage_class`, текст), и запись идёт сразу в три поля.

**Коротко:** `native:fieldcalculator` с `NULL` делает пустое поле; `fields().indexOf` даёт его номер; `dataProvider().changeAttributeValues` записывает значения всем объектам одним вызовом.

## В файл скрипта

Соберём всё в скрипт расстояний. Что в нём нового по сравнению с консолью:

- **Функции `class_of_tag` и `nearest_line` с подсказками типов** и строкой описания.
- **Три поля в цикле:** список `new_fields` — имя, тип, длина и точность каждого поля; `native:fieldcalculator` запускается трижды, каждый раз на результате предыдущего запуска.
- **Запись в три поля одним вызовом** `changeAttributeValues`.
- **Проверки результата:** у каждого здания есть расстояние, и ответов столько же, сколько зданий.
- **Итоги в печати:** сколько зданий получили линию BTN и сколько OSM, сколько зданий пересекает линия и сколько зданий и жилищ у линий каждого класса.
- **Слой расстояний ложится в файл зданий** рядом со слоем жилых зданий: `"OVERWRITE": False` дописывает слой, не трогая остальные.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `06_01_distance.py`. Это **скрипт расстояний**, так мы будем называть его до конца книги.

```python
# Distance from the wall of every residential building to the nearest overhead line
# of BTN or OpenStreetMap, with the source and the voltage class of that line,
# saved to output/buildings.gpkg as the layer buildings_distance.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers residential_buildings, lines_btn and lines_osm in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core


def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none."""
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code


def nearest_line(index: QgsSpatialIndex, geometry) -> tuple[float, int]:
    """Distance in metres from geometry to the nearest line of the index, and the id of that line."""
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])


# Take the data
layer_names = ["residential_buildings", "lines_btn", "lines_osm"]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "buildings.gpkg"

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["residential_buildings"]
lines_btn = layers["lines_btn"]
lines_osm = layers["lines_osm"]
print(f"buildings: {buildings.featureCount()}, BTN lines: {lines_btn.featureCount()}, OSM lines: {lines_osm.featureCount()}")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index_btn = QgsSpatialIndex(lines_btn.getFeatures(), flags=flags)
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=flags)

results = {}                             # localId -> (distance in metres, source, voltage class)
for building in buildings.getFeatures():
    geometry = building.geometry()
    distance_btn, id_btn = nearest_line(index_btn, geometry)
    distance_osm, id_osm = nearest_line(index_osm, geometry)
    if distance_btn <= distance_osm:
        results[building["localId"]] = (distance_btn, "BTN", lines_btn.getFeature(id_btn)["tensi_0710"])
    else:
        results[building["localId"]] = (distance_osm, "OSM", class_of_tag(lines_osm.getFeature(id_osm)["voltage"]))

new_fields = [("distance_m", 0, 10, 2), ("line_source", 2, 3, 0), ("voltage_class", 2, 10, 0)]   # name, type, length, precision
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
buildings_distance = layer
buildings_distance.setName("buildings_distance")

positions = [buildings_distance.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in buildings_distance.getFeatures():
    distance_m, source, voltage = results[feature["localId"]]
    changes[feature.id()] = {positions[0]: distance_m, positions[1]: source, positions[2]: voltage}
buildings_distance.dataProvider().changeAttributeValues(changes)

# Check the result
if len(results) != buildings.featureCount():
    raise ValueError(f"{len(results)} distances for {buildings.featureCount()} buildings")
empty = [f for f in buildings_distance.getFeatures() if f["distance_m"] is None]
if empty:
    raise ValueError(f"{len(empty)} buildings have no distance")
on_the_line = len([f for f in buildings_distance.getFeatures() if f["distance_m"] == 0])
by_class = {}                            # voltage class -> [buildings, dwellings]
for feature in buildings_distance.getFeatures():
    row = by_class.setdefault(feature["voltage_class"], [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]
print(f"buildings_distance: {buildings_distance.featureCount()} buildings, {buildings_distance.crs().authid()}")
print(f"  nearest line from BTN: {len([f for f in buildings_distance.getFeatures() if f['line_source'] == 'BTN'])}, from OSM: {len([f for f in buildings_distance.getFeatures() if f['line_source'] == 'OSM'])}")
print(f"  buildings that the mapped line crosses (distance 0): {on_the_line}")
print("  by voltage class of the nearest line (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
for code in sorted(by_class):
    print(f"    {code:10} {by_class[code][0]:5} buildings {by_class[code][1]:5} dwellings")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_distance],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {buildings_distance.name()}")

if project.mapLayersByName("buildings_distance"):
    print("the project already has the layer buildings_distance: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=buildings_distance", "buildings_distance", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_distance did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_distance, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Новое в скрипте, построчно:

| Строка | Что делает |
|---|---|
| `def nearest_line(index: QgsSpatialIndex, geometry) -> tuple[float, int]:` | подсказка типов: функция отвечает парой «дробное число, целое число» |
| `new_fields = [("distance_m", 0, 10, 2), ...]` | список полей: имя, тип, длина, точность |
| `for name, field_type, length, precision in new_fields:` | каждая четвёрка сразу раскладывается в четыре имени |
| `layer = processing.run(... "INPUT": layer ...)` | каждый запуск берёт результат прошлого: три запуска — три поля |
| `[... .indexOf(name) for name, _, _, _ in new_fields]` | номера трёх полей; `_` — имя для значения, которое нам не нужно |
| `distance_m, source, voltage = results[...]` | тройка раскладывается в три имени |
| `changes[feature.id()] = {positions[0]: ..., positions[1]: ..., positions[2]: ...}` | у каждого здания — три значения в три поля |
| `row = by_class.setdefault(feature["voltage_class"], [0, 0])` | строка итогов класса; если её ещё нет, словарь создаёт её со значением `[0, 0]` |
| `row[0] += 1`, `row[1] += ...` | прибавить здание и его жилища: `+=` значит «прибавить к тому, что есть» |

## Запускаем

Сохраняем скрипт расстояний (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
buildings: 4183, BTN lines: 57, OSM lines: 132
buildings_distance: 4183 buildings, EPSG:25830
  nearest line from BTN: 2244, from OSM: 1939
  buildings that the mapped line crosses (distance 0): 11
  by voltage class of the nearest line (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
    01          3005 buildings  6929 dwellings
    02            61 buildings    65 dwellings
    03           463 buildings   500 dwellings
    04           333 buildings   345 dwellings
    no tag       321 buildings   357 dwellings
saved: buildings.gpkg, layer buildings_distance
added to the project: buildings_distance, 4183 features, EPSG:25830
```

Сохраним проект (**Project → Save**). При втором запуске последняя строка будет `the project already has the layer buildings_distance: nothing to add`.

Как читать эти числа. Это разведочные числа Lena: по плану LineReach study доказательством они не считаются [6]. У 2244 зданий ближайшая линия — с карты BTN, у 1939 — с карты OpenStreetMap: обе карты нужны. У большинства домов ближайшая линия — распределительная, класса `01`, меньше 100 кВ: так и должно быть, к домам подходят именно такие линии. У 321 здания ближайшая линия — линия OpenStreetMap без тега напряжения, и её класс неизвестен.

Класс записан не для красоты. Мы мерим до оси линии, а провода висят по обе стороны от неё. У линий 220 и 400 кВ крайний провод может висеть в нескольких метрах от оси. Это больше средней квадратической ошибки карты BTN, 3 метра [4]. Так записано в допущении A2 [1]; документального источника ширины траверс у нас пока нет. Значит, у таких домов настоящее расстояние до провода меньше нашего. Пока поправки на ширину траверсы нет, итоги показываем по классам, и по ним видно, сколько домов это касается: у классов `03` и `04` вместе 796 зданий.

## Проверяем результат вторым способом

У QGIS есть свой инструмент для той же задачи: `native:joinbynearest`, в панели **Processing Toolbox** — **Join attributes by nearest** [3]. Он находит каждому объекту ближайший объект другого слоя, присоединяет его поля и записывает расстояние в поле `distance`. Устроен он внутри по-своему, наш код он не повторяет. Сравним.

Сохранённый слой расстояний:

```python
saved = QgsProject.instance().mapLayersByName("buildings_distance")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class'])
```

Ближайшая линия BTN — инструментом QGIS:

```python
nearest_btn = processing.run("native:joinbynearest", {"INPUT": buildings, "INPUT_2": lines_btn, "FIELDS_TO_COPY": ["tensi_0710"], "DISCARD_NONMATCHING": False, "PREFIX": "btn_", "NEIGHBORS": 1, "OUTPUT": "memory:"})["OUTPUT"]
```

| Параметр | Что значит |
|---|---|
| `"INPUT_2": lines_btn` | где искать ближайший объект |
| `"FIELDS_TO_COPY": ["tensi_0710"]` | какие поля ближайшей линии присоединить |
| `"PREFIX": "btn_"` | к именам присоединённых полей добавить `btn_` |
| `"NEIGHBORS": 1` | сколько ближайших объектов искать |

```python
nearest_btn.featureCount(), nearest_btn.fields().names()
```

```
(4184, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'btn_tensi_0710', 'n', 'distance', 'feature_x', 'feature_y', 'nearest_x', 'nearest_y'])
```

4184 объекта, на один больше, чем зданий. Откуда лишний? Посчитаем, сколько раз в ответе встречается каждое здание:

```python
counts = {}
```

```python
for f in nearest_btn.getFeatures():
    counts[f["localId"]] = counts.get(f["localId"], 0) + 1
```

```python
[n for n in counts.values() if n > 1]
```

```
[2]
```

Одно здание встречается дважды: инструмент отдал для него две линии BTN. Наша функция берёт одну. Одно ли расстояние стоит в двух его строках, покажет следующая проверка: она идёт по всем строкам.

Теперь сами расстояния. Посчитаем нашей функцией расстояние до BTN для каждого здания, в словарь по кадастровому номеру:

```python
ours_btn = {b["localId"]: nearest_line(index_btn, b.geometry())[0] for b in buildings.getFeatures()}
```

Наибольшая разница между ответом инструмента и нашим:

```python
max(abs(f["distance"] - ours_btn[f["localId"]]) for f in nearest_btn.getFeatures())
```

```
4.552873633656418e-10
```

`4.55e-10` — это 0,000 000 000 455 метра. `abs` убирает знак разности, `max` берёт наибольшую. Разница — в последних знаках дробного числа, расстояния одни и те же. Сравнение шло по всем 4184 строкам, значит, и по обеим строкам здания, которое встретилось дважды. Обе совпали с нашим расстоянием, а значит, и между собой: две линии BTN стоят от этого здания на одном расстоянии, и инструмент отдал обе.

То же для OpenStreetMap:

```python
nearest_osm = processing.run("native:joinbynearest", {"INPUT": buildings, "INPUT_2": lines_osm, "FIELDS_TO_COPY": ["voltage"], "DISCARD_NONMATCHING": False, "PREFIX": "osm_", "NEIGHBORS": 1, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
ours_osm = {b["localId"]: nearest_line(index_osm, b.geometry())[0] for b in buildings.getFeatures()}
```

```python
nearest_osm.featureCount(), max(abs(f["distance"] - ours_osm[f["localId"]]) for f in nearest_osm.getFeatures())
```

```
(4212, 4.6497916628140956e-10)
```

Объектов 4212, лишних строк 29: у OpenStreetMap зданий, которым инструмент отдал больше одной линии, больше. А расстояния снова те же во всех строках, значит, и здесь лишние строки — это линии на одном расстоянии от здания.

И последнее: совпадает ли записанное в слое расстояний с меньшим из двух?

```python
max(abs(f["distance_m"] - min(ours_btn[f["localId"]], ours_osm[f["localId"]])) for f in saved.getFeatures())
```

```
0.004999104114972397
```

Наибольшая разница — полсантиметра. Это округление до сантиметра при записи в поле, больше ничего.

**Мышкой.** Правый щелчок по слою `buildings_distance` и **Open Attribute Table**: в заголовке окна 4183 объекта; щелчок по заголовку столбца `distance_m` расставит здания по расстоянию, и наверху окажутся 11 зданий с нулём.

## Это интересно

Поле `distance_m` хранит сантиметры, а инструмент QGIS считал расстояния с точностью до миллиардных долей метра. Ни то, ни другое не говорит о точности самих данных. Карта BTN заявляет наибольшую ошибку положения 5 метров [4], а у линий OpenStreetMap заявленной точности нет вовсе. Поэтому дом в 8 метрах и дом в 12 метрах от линии на карте на местности могут стоять на одном расстоянии. Это и есть причина, по которой инструмент раскладывает дома не по метрам, а по интервалам расстояния, и первый интервал — от 0 до 10 метров.

## Секреты программиста

**Ключ — то, что не меняется.** Номер объекта в слое меняется, когда инструмент делает новый слой. Кадастровый номер здания не меняется никогда. Ответы, которые переносятся из слоя в слой, держим по такому ключу.

**Сначала словарь изменений, потом один вызов.** `changeAttributeValues` с одним большим словарём пишет все значения за раз. 4183 отдельных вызова дали бы тот же результат, только медленнее.

**Правило равенства — в коде явно.** `<=` вместо `<` — это решение «при равенстве — BTN», а не случайность. Такие решения видно в коде и можно объяснить.

**Проверять чужим инструментом.** Свой код удобно проверять тем, что устроен иначе: `native:joinbynearest` не знает нашей функции, но обязан дать те же расстояния.

## Новые термины

| Термин | Что значит |
|---|---|
| `geometry.distance(other)` | наименьшее расстояние между двумя геометриями; от контура здания — от стены |
| `centroid()` | центр контура, точка |
| `min` у пар | сравнивает пары по первому элементу, при равенстве — по второму |
| словарь в фигурных скобках с `for` | словарь, собранный в цикле: `{ключ: значение for ... in ...}` |
| `feature.id()` | номер объекта в слое |
| `fields().indexOf(имя)` | номер поля среди полей слоя, с нуля |
| провайдер слоя, `dataProvider()` | то, что читает и пишет данные слоя |
| `changeAttributeValues(словарь)` | записать значения полей сразу многим объектам |
| `native:joinbynearest` | инструмент Processing: присоединить поля ближайшего объекта и расстояние до него |
| `setdefault(ключ, значение)` | взять значение по ключу, а если ключа нет — сначала записать его с этим значением |
| `+=` | прибавить к тому, что есть |

## Возможные ошибки

**`native:joinbynearest` отдаёт объектов больше, чем зданий.** Это не ошибка: у некоторых зданий две линии стоят на одном расстоянии, и инструмент отдаёт обе. Сравнивая с ним, ищем по кадастровому номеру, а не по порядку объектов.

**Записанное расстояние отличается от посчитанного в последних знаках.** Поле `distance_m` хранит две цифры после запятой. Значение округляется до сантиметра при записи, разница — до полусантиметра.

**`ValueError: the project has no layer lines_osm: run the script that makes it first`** — в проекте нет одного из трёх слоёв. Запускаем скрипт, который его делает (скрипт зданий, скрипт линий BTN или скрипт линий OSM), сохраняем проект и запускаем скрипт расстояний снова.

**`NameError: name 'core' is not defined`** при вызове `class_of_tag` в консоли. Не выполнены две ячейки, которые подключают ядро: `sys.path.append(...)` и `import linereach_core as core`.

## Проверьте на своих данных

Скрипт расстояний работает для любого муниципалитета, где есть слой жилых зданий и слои линий BTN и OSM. На своих данных посмотрите на четыре вещи.

**Какая карта ближе к домам.** Если почти все дома получили линию одной карты, другая карта на вашей территории неполна. Это стоит знать до того, как верить итогам.

**Дома с нулём.** Откройте их на ортофото PNOA: провода над крышей или неточность карты? Если таких домов много у одной линии, линия на карте, скорее всего, смещена.

**Класс `no tag`.** Чем больше домов, у которых ближайшая линия без класса, тем меньше видно по классам, где расстояние до провода меньше расстояния до оси.

**Если карта одна.** Скрипт расстояний рассчитан на две карты и без одной из них остановится. Если на вашей территории есть только одна карта линий, расчёт тот же самый, только без сравнения двух расстояний; в скрипте для этого убираются строки второй карты. В плагине выбор карт станет настройкой.

## Три вопроса

1. Почему расстояние мерим от контура здания, а не от его центра?

:::{dropdown} Ответ
Ближе всего к линии стена, а не центр. У первого здания Lena разница — 15,7 метра от стены против 22,0 от центра, а у длинного здания она может быть в несколько раз больше. Мерить от центра значило бы отодвигать от линии дома, которые стоят у самых проводов.
:::

2. Зачем у каждого здания записывать не только расстояние, но и карту, и класс ближайшей линии?

:::{dropdown} Ответ
Карта нужна, чтобы видеть, какой источник даёт ответ: у одного дома ближайшая линия есть только в OpenStreetMap, у другого — только в BTN. Класс нужен из-за допущения A2: мы мерим до оси, а у линий 220 и 400 кВ провода висят в нескольких метрах от неё. По классу видно, у скольких домов настоящее расстояние до провода меньше записанного.
:::

3. Почему в словаре ответов ключ — кадастровый номер, а не номер объекта `feature.id()`?

:::{dropdown} Ответ
Ответы считаются на одном слое, а записываются в другой, сделанный инструментом Processing. Новый слой может пронумеровать объекты заново, и номер объекта у здания станет другим. Кадастровый номер у здания один во всех слоях, поэтому по нему ответ всегда попадает своему зданию.
:::

## Три задания

1. Посчитайте, сколько жилищ в тех зданиях, которые линия на карте пересекает (расстояние 0).

:::{dropdown} Ответ
```python
sum(f["numberOfDwellings"] for f in saved.getFeatures() if f["distance_m"] == 0)
```

```
69
```

В 11 зданиях 69 жилищ. Это разведочное число Lena, и все эти дома — места для проверки по ортофото.
:::

2. К какому классу напряжения отнесётся линия OpenStreetMap с тегом `voltage` = `"30000;12000"`? Ядро подключено.

:::{dropdown} Ответ
```python
core.voltage_class(core.parse_voltage("30000;12000"))
```

```
'01'
```

`parse_voltage` берёт наибольшее напряжение двух цепей, 30 кВ, а `voltage_class` относит его к классу `01`, меньше 100 кВ.
:::

3. Соберите функцией `urlencode` строку параметров запроса к службе приходов, который вернёт только число приходов муниципалитета Aller.

:::{dropdown} Ответ
```python
from urllib.parse import urlencode
```

```python
urlencode({"where": "concejo = 'ALLER'", "returnCountOnly": "true", "f": "json"})
```

```
'where=concejo+%3D+%27ALLER%27&returnCountOnly=true&f=json'
```

Название — заглавными буквами, как его пишет служба; `returnCountOnly=true` просит число вместо объектов.
:::

## Источники

1. LineReach, документ допущений `docs/ASSUMPTIONS.md`: A2 (расстояние до оси линии, а не до крайнего провода) и A3 (линия на карте лежит в нескольких метрах от настоящей). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
2. QGIS Python API 4.4, `QgsGeometry.distance`: наименьшее расстояние между двумя геометриями. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html> ; `QgsSpatialIndex`. <https://qgis.org/pyqgis/4.4/core/QgsSpatialIndex.html> ; `QgsVectorDataProvider.changeAttributeValues`. <https://qgis.org/pyqgis/4.4/core/QgsVectorDataProvider.html> (открыто 19.12.2026).
3. QGIS User Guide 4.4, Processing algorithms, Vector general: Join attributes by nearest. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html#join-attributes-by-nearest> (открыто 19.12.2026).
4. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN)… Especificaciones»: точность положения, классы напряжения 0710 L. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (открыто 13.12.2026).
5. Ответы кода получены у нас 19.12.2026 в QGIS 4.4.0 (macOS) на слое жилых зданий (кадастр, выпуск 21.08.2026), слое линий BTN (выпуск 26.06.2026) и слое линий OSM (данные до 13.12.2026).
6. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года), план анализа, раздел 10: Lena — разведочный муниципалитет, Cabrales — проверочный. <https://doi.org/10.17605/OSF.IO/2CF6X>
