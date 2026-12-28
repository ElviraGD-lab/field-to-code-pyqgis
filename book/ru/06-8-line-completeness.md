---
title: "Карта полноты линий и версия 0.1"
---

## Где мы остановились

Проверка по ортофото показала главное: инструмент считает расстояние верно, но карты линий неполные. У 47 зданий из 100 линии на металлических опорах, которую видно на фото, нет хотя бы на одной из трёх карт — BTN, OpenStreetMap или IDEAS. У трёх линия всех трёх карт попала в более далёкий интервал, чем на фото, но всего на 1,4–7,7 м дальше: скорее всего, это та же линия. Итог проверки записан в журнал регистрации исследования `docs/OSF-LOG.md`: его ведём мы для зарегистрированного LineReach study, он лежит в репозитории LineReach [6], и тому, кто повторяет работу на своих данных без зарегистрированного исследования, вести его не нужно. А в задание после такого итога нужно добавить: пользователь может дать свои данные о линиях, например от сетевой компании. Это мы сделаем сегодня, когда будем закрывать версию.

Сегодня мы сделаем последний результат версии 0.1 — **карту полноты линий**. Она покажет на всей территории муниципалитета, где три карты согласны, а где линия есть только на одной из них.

Файлы и слои урока. Новых имён четыре:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слои `lines_btn`, `lines_osm`, `lines_ideas` | **три слоя линий** | линии BTN, OpenStreetMap и IDEAS в зоне 1 км вокруг Lena |
| слой `boundary` | **слой границы** | граница муниципалитета |
| `scripts/06_08_line_completeness.py` | **скрипт полноты** | новый: режет линии на куски и считает, на скольких картах есть каждый кусок |
| слой `line_completeness` в `output/completeness.gpkg` | **слой полноты** | новый: куски линий по 10 м с числом карт, на которых они есть |
| карта по слою полноты | **карта полноты линий** | новая: результат 5 инструмента, в трёх цветах |
| `linereach/docs/SPEC.md` | **задание** | что делает инструмент; сегодня добавляем в него данные о линиях от пользователя |
| `linereach/CHANGELOG.md` | **журнал изменений** | новый: записи о версиях инструмента — дата и что версия умеет |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Версия 0.1 отвечает на первую половину. По заданию в неё входят три результата: здания с расстоянием и интервалом (результат 1 без времени доезда), таблица по приходам (результат 3) и карта полноты линий (результат 5). Первые два готовы. Сегодня третий, и после него версия 0.1 закончена [4].

Карта полноты нужна всем, кто будет пользоваться инструментом. Она показывает, где его расстояниям можно верить больше, а где меньше. Где все три карты согласны, линия почти наверняка стоит там, где нарисована. Где линия есть только на одной карте, её либо пропустили две другие, либо её уже нет на месте. По открытым данным этого не разделить; ответ дают только данные сетевой компании или проверка на месте.

## Подготовка

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). Возьмём три слоя линий в словарь по коротким именам и посмотрим, сколько в каждом линий и километров:

```python
project = QgsProject.instance()
```

```python
maps = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm", "ideas"]}
```

```python
[(name, layer.featureCount(), round(sum(f.geometry().length() for f in layer.getFeatures()) / 1000, 1)) for name, layer in maps.items()]
```

```
[('btn', 57, 221.8), ('osm', 132, 231.0), ('ideas', 381, 252.5)]
```

В BTN 57 линий, в OpenStreetMap 132, в IDEAS 381. Число линий у карт разное, потому что каждая карта по-своему режет линию на части, а длина близка: от 222 до 253 км. Это линии в зоне 1 км вокруг муниципалитета. Карту полноты мы строим внутри самого муниципалитета, поэтому возьмём ещё геометрию его границы. В слое границы один объект; `next(…getFeatures())` берёт первый:

```python
boundary = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

## Что мы хотим узнать

На скольких из трёх карт есть каждый участок линии — и сколько километров линий есть только на одной карте.

Картина урока:

```
lines_btn, lines_osm, lines_ideas
        |  each line cut into pieces of 10 m  (native:splitlinesbylength)
        v
one piece  ->  its middle point  (interpolate)
        |  is there a line of each other map within 10 m?  (spatial index)
        v
on_maps = 1 + number of other maps that have it:  3, 2 or 1
        |  only pieces whose middle is inside the municipality
        v
line_completeness in output/completeness.gpkg: grey 3, orange 2, red 1
```

Схема читается сверху вниз. Берём три слоя линий и режем каждую линию на куски по 10 м. У каждого куска находим среднюю точку. Для этой точки спрашиваем две другие карты: есть ли у вас линия ближе 10 м? Число карт, где кусок есть, — это сама карта плюс те, что ответили «да»: 3, 2 или 1. Учитываем только куски, середина которых внутри муниципалитета. Внизу — слой полноты в файле `output/completeness.gpkg`, раскрашенный в три цвета: серый — кусок есть на всех трёх картах, оранжевый — на двух, красный — только на одной.

По шагам:

1. **Куски по 10 м.** Как разрезать линию и найти середину куска.
2. **На скольких картах.** Средняя точка и две другие карты.
3. **Километры и карта.** Сколько километров каждой карты есть только на ней, и раскраска.

Новое умение урока — разрезать линии на равные куски и судить о каждом куске по его середине. Код относится к слою QGIS.

Проверка урока: километры BTN внутри муниципалитета, собранные из кусков, совпадают с длиной BTN, обрезанной по границе другим способом.

## Данные урока

Новых данных нет. Линии BTN (IGN, выпуск 26.06.2026; «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»), OpenStreetMap (данные до 13.12.2026; © OpenStreetMap contributors, ODbL) и IDEAS 1:5000 (полёт 2003 года; «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0»), граница муниципалитета — IDEAS и IGN. Всё в EPSG:25830.

## Кирпичик 1. Куски по 10 м

Чтобы сравнить карты по всей длине линий, разрежем каждую линию на одинаковые короткие куски и будем судить о каждом куске отдельно. Алгоритм Processing `native:splitlinesbylength` режет каждую линию на куски не длиннее заданной длины [1]. Последний кусок каждой линии короче — то, что осталось. Попробуем на BTN:

```python
pieces = processing.run("native:splitlinesbylength", {"INPUT": maps["btn"], "LENGTH": 10, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces.featureCount()
```

```
22212
```

22 212 кусков. Проверим длины: самый длинный, самый короткий и сумма в километрах:

```python
lengths = [f.geometry().length() for f in pieces.getFeatures()]
```

```python
round(max(lengths), 3), round(min(lengths), 3), round(sum(lengths) / 1000, 1)
```

```
(10.0, 0.148, 221.8)
```

Самый длинный кусок — ровно 10 м, самый короткий — 15 см: это хвост какой-то линии. В сумме те же 221,8 км, что у целых линий BTN: резка ничего не потеряла и не добавила.

О каждом куске будем судить по его **середине**. Метод `interpolate(расстояние)` возвращает точку на линии на заданном расстоянии от её начала [2]. Половина длины — середина:

```python
piece = next(pieces.getFeatures())
```

```python
middle = piece.geometry().interpolate(piece.geometry().length() / 2)
```

```python
middle.type() == Qgis.GeometryType.Point, round(piece.geometry().distance(middle), 6)
```

```
(True, 0.0)
```

Получилась точка, и лежит она на самом куске: расстояние до него ноль. Координаты не печатаем: для проверки они не нужны.

**Коротко:** `native:splitlinesbylength` режет линии на куски по 10 м; `interpolate(длина / 2)` даёт середину куска.

## Кирпичик 2. На скольких картах

Для середины куска спросим две другие карты, есть ли у них линия ближе 10 м. Почему 10 м: когда мы сравнивали BTN и OpenStreetMap, мерили совпадение с допуском 5 и 10 м. При 10 м у 86,9 % длины BTN линия OpenStreetMap нашлась рядом [3]. Ближе 10 м — это та же линия, нарисованная двумя картами чуть по-разному.

Расстояние до ближайшей линии каждой карты считаем, как всегда, через пространственный индекс с геометриями:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
```

Функция `nearest_distance` — расстояние от точки до ближайшей линии одной карты. Ячейка из трёх строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
def nearest_distance(name, geometry):
    ids = index[name].nearestNeighbor(geometry, 1)
    return min(index[name].geometry(line_id).distance(geometry) for line_id in ids)
```

Функция `on_maps(name, point)` — на скольких картах есть кусок карты `name` с серединой `point`. Единица — сама карта `name`. К ней прибавляем каждую другую карту, у которой линия ближе 10 м. `other != name` пропускает саму карту. Ячейка из двух строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
def on_maps(name, point):
    return 1 + sum(1 for other in maps if other != name and nearest_distance(other, point) <= 10)
```

```python
on_maps("btn", middle)
```

```
2
```

Первый кусок BTN есть на двух картах: на самой BTN и ещё на одной.

Теперь все куски BTN. Учитываем только куски, середина которых внутри муниципалитета: `boundary.contains(mid)`. У края зоны линии других карт обрезаны, и кусок там мог бы потерять пару только из-за обрезки. Словарь `kilometres`: ключ — число карт, значение — километры. Сначала заводим пустой словарь, потом цикл — ячейка из шести строк; после её последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
kilometres = {}
```

```python
for f in pieces.getFeatures():
    geometry = f.geometry()
    mid = geometry.interpolate(geometry.length() / 2)
    if boundary.contains(mid):
        count = on_maps("btn", mid)
        kilometres[count] = kilometres.get(count, 0) + geometry.length() / 1000
```

```python
sorted((count, round(km, 1)) for count, km in kilometres.items())
```

```
[(1, 10.5), (2, 41.2), (3, 150.8)]
```

Из линий BTN внутри Lena 150,8 км есть на всех трёх картах, 41,2 км — на двух, 10,5 км — только на BTN.

**Проверим вторым способом.** Сложим километры и сравним с длиной BTN, обрезанной по границе алгоритмом `native:clip`:

```python
round(sum(kilometres.values()), 1)
```

```
202.4
```

```python
clipped = processing.run("native:clip", {"INPUT": maps["btn"], "OVERLAY": project.mapLayersByName("boundary")[0], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
round(sum(f.geometry().length() for f in clipped.getFeatures()) / 1000, 1)
```

```
202.5
```

202,4 км против 202,5 км. Разница в 100 м — это края: где линия пересекает границу, мы берём или не берём кусок целиком по его середине, а обрезка режет точно по границе. Каждое пересечение даёт до 5 м разницы в ту или другую сторону.

**Коротко:** у середины куска спрашиваем две другие карты, есть ли линия ближе 10 м; `on_maps` даёт 3, 2 или 1.

## Кирпичик 3. Километры и карта

Доля километров BTN, которые есть только на BTN:

```python
round(100 * kilometres[1] / sum(kilometres.values()), 1)
```

```
5.2
```

5,2 %. Для OpenStreetMap и IDEAS посчитает скрипт: то же самое для каждой карты, и все куски — в один слой.

Как скрипт собирает слой. Каждому слою кусков калькулятор полей добавляет два пустых поля: `source` — имя карты, текст, и `on_maps` — число карт, целое (тип поля 1). Затем поля заполняются значениями из расчёта, как мы делали с расстояниями: `changeAttributeValues`. Куски вне муниципалитета остаются с пустым `on_maps`. Три слоя сливаются в один алгоритмом `native:mergevectorlayers` [1]. Куски с пустым `on_maps` выбрасываются, лишние поля убираются.

Раскраска — по категориям поля `on_maps`, как цвета интервалов: `QgsRendererCategory(значение, знак, подпись)` для каждого из трёх значений и `QgsCategorizedSymbolRenderer` для слоя. Цвета: серый `#969696` — на всех трёх картах; оранжевый `#fd8d3c` — на двух; красный `#d7301f` — только на одной. Серый выбран нарочно: где карты согласны, смотреть не на что, а красное сразу видно.

**Коротко:** скрипт делает то же для трёх карт, сливает куски в слой полноты и красит его по числу карт.

## В файл скрипта

Что в скрипте нового по сравнению с консолью:

- **Проверка входа:** три слоя линий есть в проекте и в EPSG:25830; файла `completeness.gpkg` ещё нет.
- **Проверка результата:** километры в слое равны километрам, сложенным при расчёте; в поле `on_maps` только 1, 2 и 3.
- **Итог печатается** по каждой карте: километры на трёх картах, на двух и только на ней, и доля последних.
- **Слой сохраняется** в `output/completeness.gpkg`, раскрашивается и добавляется в проект.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` под именем `06_08_line_completeness.py`. Это **скрипт полноты**. Сохранить файл — **Cmd+S** на macOS (**Ctrl+S** на Windows и Linux) — нужно до запуска: запускается то, что записано в файле.

```python
# The completeness map of the line data: every line of each map (BTN, OpenStreetMap, IDEAS) cut into
# pieces of 10 m; each piece inside the municipality gets the number of maps that hold a line within
# 10 m of its middle: 3 (all maps agree), 2, or 1 (the line is only on this map).
# Saved to output/completeness.gpkg as the layer line_completeness, drawn in three colours.
# A line that is on none of the maps cannot appear here: only the network operator's data show it.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas,
# Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

from pathlib import Path

import processing
from qgis.core import (QgsCategorizedSymbolRenderer, QgsLineSymbol, QgsProject, QgsRendererCategory,
                       QgsSpatialIndex, QgsVectorLayer)

piece_length = 10                         # metres
tolerance = 10                            # metres: a line of another map this near counts as the same line
target_crs = "EPSG:25830"


def nearest_distance(index: QgsSpatialIndex, geometry) -> float:
    """Distance in metres from geometry to the nearest line of the index."""
    ids = index.nearestNeighbor(geometry, 1)
    return min(index.geometry(line_id).distance(geometry) for line_id in ids)


# Take the data
project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "completeness.gpkg"
names = {"btn": "BTN", "osm": "OpenStreetMap", "ideas": "IDEAS"}

# Check the input
maps = {}
for name in names:
    found = project.mapLayersByName("lines_" + name)
    if not found:
        raise ValueError(f"the project has no layer lines_{name}")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"lines_{name} is in {found[0].crs().authid()}, expected {target_crs}")
    maps[name] = found[0]
boundary = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
if output_file.exists():
    raise ValueError(f"{output_file.name} exists: move it to archive/ before making it again")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
parts = []
kilometres = {}                           # (map, number of maps) -> km
for name, layer in maps.items():
    pieces = processing.run("native:splitlinesbylength", {
        "INPUT": layer, "LENGTH": piece_length, "OUTPUT": "memory:"})["OUTPUT"]
    for field_name, field_type, length in [("source", 2, 20), ("on_maps", 1, 1)]:
        pieces = processing.run("native:fieldcalculator", {
            "INPUT": pieces, "FIELD_NAME": field_name, "FIELD_TYPE": field_type,   # 1: whole number, 2: text
            "FIELD_LENGTH": length, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
    source_index = pieces.fields().indexOf("source")
    count_index = pieces.fields().indexOf("on_maps")
    changes = {}
    for piece in pieces.getFeatures():
        geometry = piece.geometry()
        middle = geometry.interpolate(geometry.length() / 2)
        if not boundary.contains(middle):
            continue                      # outside the municipality: the other maps may be cut off there
        count = 1 + sum(1 for other in maps if other != name and nearest_distance(index[other], middle) <= tolerance)
        changes[piece.id()] = {source_index: names[name], count_index: count}
        key = (names[name], count)
        kilometres[key] = kilometres.get(key, 0) + geometry.length() / 1000
    pieces.dataProvider().changeAttributeValues(changes)
    parts.append(pieces)
merged = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
completeness = processing.run("native:extractbyexpression", {
    "INPUT": merged, "EXPRESSION": '"on_maps" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
completeness = processing.run("native:retainfields", {
    "INPUT": completeness, "FIELDS": ["source", "on_maps"], "OUTPUT": "memory:"})["OUTPUT"]
completeness.setName("line_completeness")

# Check the result
total = sum(kilometres.values())
in_layer = sum(f.geometry().length() for f in completeness.getFeatures()) / 1000
if abs(total - in_layer) > 0.001:
    raise ValueError(f"{in_layer:.3f} km in the layer, {total:.3f} km counted")
if sorted({f["on_maps"] for f in completeness.getFeatures()}) != [1, 2, 3]:
    raise ValueError("on_maps must be 1, 2 or 3")
print(f"line_completeness: {completeness.featureCount()} pieces, {in_layer:.1f} km inside the municipality")
for label in names.values():
    row = [kilometres.get((label, count), 0) for count in (3, 2, 1)]
    print(f"  {label:14} on 3 maps {row[0]:6.1f} km, on 2 {row[1]:6.1f} km, only here {row[2]:6.1f} km "
          f"({100 * row[2] / sum(row):.1f} %)")

# Save
processing.run("native:package", {"LAYERS": [completeness], "OUTPUT": str(output_file), "OVERWRITE": False})
saved = QgsVectorLayer(f"{output_file}|layername=line_completeness", "line_completeness", "ogr")
if not saved.isValid():
    raise ValueError(f"the layer line_completeness did not open from {output_file.name}")
categories = []
for count, colour, label in [(3, "#969696", "on all three maps"), (2, "#fd8d3c", "on two maps"),
                             (1, "#d7301f", "only on one map")]:
    symbol = QgsLineSymbol.createSimple({"color": colour, "width": "0.8"})
    categories.append(QgsRendererCategory(count, symbol, label))
saved.setRenderer(QgsCategorizedSymbolRenderer("on_maps", categories))
project.addMapLayer(saved)
print(f"saved: {output_file.name}, layer line_completeness; added to the project")
```

Строки, которых в консоли не было:

| Строка | Что делает |
|---|---|
| `for field_name, field_type, length in [("source", 2, 20), ("on_maps", 1, 1)]` | два пустых поля одним циклом: имя, тип (2 — текст, 1 — целое число), длина |
| `if not boundary.contains(middle):` и под ним `continue` | середина куска вне муниципалитета: `continue` сразу переходит к следующему куску, и остаток цикла для этого куска не выполняется |
| `changes[piece.id()] = {source_index: …, count_index: …}` | что записать в два поля этого куска |
| `pieces.dataProvider().changeAttributeValues(changes)` | записать все значения разом |
| `native:mergevectorlayers` | слить три слоя кусков в один |
| `'"on_maps" IS NOT NULL'` | оставить только куски внутри муниципалитета: у остальных поле пустое |
| `QgsLineSymbol.createSimple({"color": …, "width": "0.8"})` | знак линии: цвет и толщина в миллиметрах |

## Запускаем

Сохраняем скрипт и нажимаем **Run Script**. Расчёт идёт около минуты: кусков больше 60 тысяч.

```
line_completeness: 63605 pieces, 634.0 km inside the municipality
  BTN            on 3 maps  150.8 km, on 2   41.2 km, only here   10.5 km (5.2 %)
  OpenStreetMap  on 3 maps  151.5 km, on 2   35.7 km, only here   18.0 km (8.8 %)
  IDEAS          on 3 maps  150.7 km, on 2   28.6 km, only here   47.1 km (20.8 %)
saved: completeness.gpkg, layer line_completeness; added to the project
```

Строка BTN совпала с тем, что мы получили в консоли: 150,8, 41,2 и 10,5 км. Запустим ещё раз — нарочно:

```
Traceback (most recent call last):
  ...
ValueError: completeness.gpkg exists: move it to archive/ before making it again
```

Так и задумано: готовый результат скрипт не перезаписывает. Сохраним проект (**Project → Save**).

## Проверяем результат вторым способом

Километры BTN, собранные из кусков, мы уже сверили с обрезкой по границе: 202,4 и 202,5 км. Посмотрим на сохранённый слой:

```python
layer = QgsProject.instance().mapLayersByName("line_completeness")[0]
```

```python
layer.featureCount(), layer.fields().names(), layer.renderer().type()
```

```
(63605, ['fid', 'source', 'on_maps'], 'categorizedSymbol')
```

```python
sorted(set(f["source"] for f in layer.getFeatures()))
```

```
['BTN', 'IDEAS', 'OpenStreetMap']
```

63 605 кусков, в каждом два поля и служебный номер, раскраска по категориям, все три карты на месте.

Выключим все слои, кроме `line_completeness` и `boundary`, и посмотрим на карту.

```{figure} ../images/ch06-08-line-completeness.png
:alt: Карта полноты линий Lena: граница муниципалитета и куски линий трёх карт — серые там, где линия есть на всех трёх картах, оранжевые — на двух, красные — только на одной; легенда слоя в панели Layers. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
:width: 80%

Карта полноты линий Lena: граница муниципалитета и куски линий трёх карт — серые там, где линия есть на всех трёх картах, оранжевые — на двух, красные — только на одной; легенда слоя в панели Layers. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003).
```

## Что показывает карта

Большая часть линий серая: около 150 км каждой карты есть на всех трёх. Это главные линии, и в них карты согласны.

Красного у каждой карты своё: у BTN 10,5 км (5,2 % её длины в муниципалитете), у OpenStreetMap 18,0 км (8,8 %), у IDEAS 47,1 км (20,8 %). Красный кусок — линия, которой нет на двух других картах. Почему её нет, по этим данным сказать нельзя: её могли не нанести две другие карты, а могла нарисовать лишнее сама эта карта. У IDEAS съёмка 2003 года: часть линий с тех пор могли снять или перенести, а новые на эту карту могли не попасть.

И главное ограничение: **на этой карте нет линий, которых нет ни на одной из трёх карт.** Есть ли такие в Lena, мы не знаем: проверка по ортофото твёрдо их не нашла — у трёх зданий линия всех трёх карт лежит лишь на 1,4–7,7 м дальше, чем на фото, — но она смотрела только на 100 зданий. Карта полноты показывает, где открытые карты расходятся. Где они все молчат, она не покажет ничего. Это видят только данные сетевой компании или проверка на месте. Поэтому инструмент принимает слой линий пользователя.

## Версия 0.1

Все три результата версии 0.1 готовы:

| Результат | Что | Где |
|---|---|---|
| 1 (без времени доезда) | жилые здания с расстоянием до ближайшей линии, интервалом и числом жилищ | `output/buildings.gpkg` |
| 3 | таблица по приходам с порогом в 5 зданий | `output/table_by_parish.csv` |
| 5 | карта полноты линий | `output/completeness.gpkg` |

И проверка расстояний сделана: правило записано заранее, итог записан в журнал регистрации, вместе с выводом о данных. Осталось записать версию в папке инструмента `linereach`: вывод проверки — в задание, саму версию — в журнал изменений.

**Задание.** Проверка показала, что открытые карты линий неполные, поэтому инструмент должен принимать и данные самой сетевой компании. Откроем в VS Code папку инструмента (**File → Open Folder…** → `linereach`), файл `docs/SPEC.md`. Правок две.

**Первая: таблица входов.** Раздел `## 3. Inputs`, строка таблицы, которая начинается словами `| Power lines`. Меняется её второй столбец, первый и третий остаются.

Было:

```markdown
| Power lines | one or more line layers, with an optional voltage field | OpenStreetMap and BTN (IGN) |
```

Стало:

```markdown
| Power lines | one or more line layers, with an optional voltage field; the open maps are incomplete (distance check of <date>, `CHECKS.md`), so the user can give the network operator's own line data instead of them or with them | OpenStreetMap and BTN (IGN) |
```

Вместо `<date>` пишем по-английски день, когда сделана проверка расстояний; у нас это `23 December 2026`.

**Вторая: строка версии.** Строка версии под заголовком файла: номер на единицу больше, дата сегодняшняя; у нас было `Version 0.2`, стало `Version 0.3`. Сохраним файл: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux.

**Журнал изменений.** Версия — это запись в файле `CHANGELOG.md` с датой и составом: что инструмент умеет и что о нём известно. Такого файла в папке инструмента ещё нет. Создадим его: в VS Code слева правый щелчок по пустому месту под списком файлов → **New File…** → `CHANGELOG.md`. Файл должен оказаться в самой папке инструмента, рядом с `README.md`, а не в папке `docs`. Впишем заголовок и запись о версии 0.1:

```markdown
# Changelog

## 0.1, <date>

The first version. It is not a release: the first release, with a DOI, is planned for 1.0. For one municipality (Lena, the exploratory municipality of the study) it gives the distance from every residential building to the nearest line of BTN and OpenStreetMap, the distance band, the table by sub-area with small cells hidden, and the completeness map of the line data: outputs 1 (without travel time), 3 and 5 of the specification. The code is the scripts of chapters 5 and 6 of the book `field-to-code-pyqgis`, published with its lessons. The distance check reproduced the calculation and failed by the preregistered threshold because the open line maps are incomplete (`docs/OSF-LOG.md`, <date>).
```

Вместо `<date>` пишем дату по-английски: в заголовке — день, когда версия закончена, в скобках в конце — день записи в журнале регистрации исследования. У нас обе даты — `23 December 2026`. Без зарегистрированного исследования последнее предложение кончается словом `incomplete` и точкой, без скобок. Сохраним файл: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux.

Новый файл допишем в описание инструмента. В `README.md` в таблицу файлов, после последней её строки, добавим строку:

```
| `CHANGELOG.md` | what changed and when |
```

В том же файле обновим раздел `## Status`. В нём до сих пор сказано, что код только пишется, а у инструмента уже есть первая версия. Заменим единственный абзац раздела целиком; заголовок раздела не трогаем.

Было:

```markdown
The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

Стало:

```markdown
Version 0.1 is complete (<date>, `CHANGELOG.md`): for one municipality, the distance from every residential building to the nearest power line of two maps, the distance band, the table by sub-area and the completeness map of the line data. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Вместо `<date>` пишем ту же дату, что в заголовке записи журнала изменений.

Сохраним и запишем всё в историю — рабочий круг git в терминале VS Code (**View → Terminal**). Сначала `git status` и `git diff`, потом:

```
git add CHANGELOG.md README.md docs/SPEC.md
git commit -m "Version 0.1: changelog"
git push
```

Версия 0.1 записана. Выпуск на GitHub с номером и DOI будет у версии 1.0.

## Это интересно

Как часто обновляются карты линий? У BTN — выпуски центра загрузки CNIG, наш — от 26 июня 2026 года. OpenStreetMap правят постоянно: наш файл — состояние на 13 декабря 2026 года. А линии IDEAS сняты с аэрофотосъёмки 2003 года для карты масштаба 1:5000; даты обновления служба не указывает, подпись называет только год съёмки [3]. Поэтому у каждой карты своя «эпоха»: линию, построенную после съёмки, старая карта не покажет, если её не обновляли; а снятая линия может остаться на старой карте. Красный цвет на карте полноты часто говорит не об ошибке рисовальщика, а о разнице во времени.

## Секреты программиста

**Судить по середине.** Чтобы решить что-то про кусок линии, удобно взять одну точку — середину. Решение по середине честное: кусок короткий, 10 м, и его середина ближе всего ко всем его точкам сразу.

**Края обрезать не по линии, а по середине.** Там, где линия пересекает границу, мы не режем кусок, а берём его целиком или не берём по положению середины. Так каждый кусок остаётся куском в 10 м, и подсчёт не путается из-за обрезков.

**Готовый результат не перезаписывать.** Скрипт останавливается, если файл уже есть. Чтобы сделать карту заново, старый файл переносим в `archive/`, а не удаляем.

## Новые термины

| Термин | Что значит |
|---|---|
| `native:splitlinesbylength` | алгоритм Processing: разрезать линии на куски не длиннее заданной длины |
| `interpolate(расстояние)` | точка на линии на заданном расстоянии от её начала; половина длины — середина |
| `native:mergevectorlayers` | алгоритм Processing: слить несколько слоёв в один |
| слой полноты | `line_completeness`: куски линий по 10 м с числом карт, на которых они есть |
| карта полноты линий | слой полноты в трёх цветах — результат 5 инструмента |
| скрипт полноты | `scripts/06_08_line_completeness.py` |
| `continue` | в цикле: сразу перейти к следующему проходу, не выполняя остаток этого |
| журнал изменений, `CHANGELOG.md` | файл в папке инструмента: запись о каждой версии — дата и что инструмент умеет |
| `read_text(encoding="utf-8")`, `splitlines()` | весь текст файла одной строкой; тот же текст, разрезанный на строки файла |

## Возможные ошибки

**`ValueError: completeness.gpkg exists: move it to archive/ before making it again`** — карта уже сделана. Если нужно сделать её заново, перенесём `output/completeness.gpkg` в `archive/` и запустим скрипт снова.

**`StopIteration`** на строке с `boundary` — в слое границы нет ни одного объекта. Слой границы надо сделать заново скриптом зон.

**Скрипт работает очень долго** — линий много или они очень длинные. Кусков получается длина в метрах, делённая на 10. Для 700 км это 70 тысяч кусков и около минуты. Для целой области можно взять куски по 25 м: число кусков уменьшится в два с половиной раза.

## Проверьте на своих данных

**Сколько у вас карт линий.** Если карты две, `on_maps` бывает 1 или 2, и проверка «только 1, 2 и 3» в скрипте остановит его: замените её на проверку по числу ваших карт.

**Допуск.** 10 м подходит, если карты совпадают так же, как у нас. Сначала посмотрите, в каком допуске совпадают ваши карты, и возьмите его.

**Красное у края.** Если у вас граница проходит по реке или хребту, вдоль которых идут линии, проверьте красные куски у края: может быть, их пары лежат сразу за границей.

## Три вопроса

1. Почему мы судим о куске по его середине, а не по всем его точкам?

:::{dropdown} Ответ
Кусок короткий, 10 м, и середина представляет его целиком: ни одна точка куска не дальше 5 м от неё. Одна точка вместо многих делает расчёт простым и быстрым, а при допуске 10 м ошибка от такого упрощения мала.
:::

2. Красный кусок есть только на одной карте. Значит ли это, что эта карта ошиблась?

:::{dropdown} Ответ
Не обязательно. Либо две другие карты эту линию пропустили, либо эта карта нарисовала лишнее — например, старую линию, которую уже сняли. По открытым данным этого не разделить; ответ дают данные сетевой компании или проверка на месте.
:::

3. Чего карта полноты не может показать?

:::{dropdown} Ответ
Линий, которых нет ни на одной из трёх карт. Где все карты молчат, она ничего не покажет. Такие линии видны только на фото, на месте или в данных сетевой компании.
:::

## Три задания

1. Какая доля длины OpenStreetMap внутри муниципалитета есть только на OpenStreetMap? Слой полноты, в процентах.

:::{dropdown} Ответ
```python
round(100 * sum(f.geometry().length() for f in layer.getFeatures() if f["source"] == "OpenStreetMap" and f["on_maps"] == 1) / sum(f.geometry().length() for f in layer.getFeatures() if f["source"] == "OpenStreetMap"), 1)
```

```
8.8
```

8,8 %, как и в выводе скрипта.
:::

2. Прочитайте вторую строку таблицы итога проверки расстояний — главное сравнение. Подсказка: у пути `Path` есть метод `read_text(encoding="utf-8")` — он отдаёт весь текст файла одной строкой, а у текста есть метод `splitlines()` — он режет текст на строки файла и отдаёт их списком.

:::{dropdown} Ответ
```python
(Path(project.homePath()) / "output" / "check_distances.csv").read_text(encoding="utf-8").splitlines()[1]
```

```
'main: BTN,70,100,0.604,0.781'
```

Метод `read_text` прочитал весь файл, `splitlines` разрезал его на строки, а `[1]` взял вторую: первая, с номером 0, — заголовок таблицы. В строке 70 подтверждённых из 100 и интервал Уилсона от 0,604 до 0,781.
:::

3. Сколько жилых зданий в первом интервале, ближе 10 м к линии? Слой интервалов.

:::{dropdown} Ответ
```python
sum(1 for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["band"] == 1)
```

```
53
```

53 здания.
:::

## Источники

1. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Split lines by maximum length; Vector general: Merge vector layers. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html>
2. QGIS Python API 4.4: `QgsGeometry.interpolate`. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
3. LineReach, допущения `docs/ASSUMPTIONS.md`, A3: совпадение линий BTN и OpenStreetMap в Lena (83,0 % и 86,9 % длины BTN в пределах 5 и 10 м от OpenStreetMap); реестр данных `docs/DATA.md`, D3b: у слоя IDEAS нет даты обновления, подпись называет год съёмки. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. LineReach, задание `docs/SPEC.md`, версия 0.8 (разделы 3 и 5), план версий `docs/ROADMAP.md` и журнал изменений `CHANGELOG.md` (запись о версии 0.1) — для сверки. <https://github.com/ElviraGD-lab/linereach>
5. Ответы кода получены у нас 23.12.2026 в QGIS 4.4.0 (macOS) на линиях BTN (выпуск 26.06.2026), OpenStreetMap (данные до 13.12.2026), IDEAS 1:5000 (полёт 2003 года) и границе муниципалитета Lena.
6. LineReach study, журнал регистрации `docs/OSF-LOG.md` в репозитории LineReach: записи от 23 декабря 2026 года об итоге проверки расстояний. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
