---
title: "Три карты, шесть направлений"
---

## Где мы остановились

В файле линий лежат три карты одной местности, Lena и зоны 1 км вокруг неё: BTN (57 линий, 221,8 км), OpenStreetMap (132 линии, 231,0 км) и региональная карта IDEAS 1:5000 (381 линия, 252,5 км). Две из них, BTN и OpenStreetMap, мы уже сравнили. Каждую линию одной карты мы разметили точками через 5 метров, для каждой точки нашли расстояние до ближайшей линии другой карты через пространственный индекс и посчитали долю точек ближе 5 и 10 метров. Вышло так: у 83,0 % длины линий BTN линия OpenStreetMap не дальше 5 метров, у 86,9 % не дальше 10; в обратную сторону — 80,2 % и 84,4 %.

Карта IDEAS пока ни с чем не сравнивалась. Сегодня сравним все три карты друг с другом, каждую с каждой, и запишем это сравнение в скрипт, чтобы инструмент мог повторить его для любого муниципалитета.

Файлы и слои урока:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| `output/lines.gpkg` | **файл линий** | файл результата: линии в зоне, по слою на источник |
| слои `lines_btn`, `lines_osm`, `lines_ideas` | **слой линий BTN**, **слой линий OSM**, **слой линий IDEAS** | линии трёх карт в зоне 1 км |
| `scripts/05_06_compare_lines.py` | **скрипт сравнения карт** | новый скрипт: сравнивает три карты каждую с каждой |

## Подготовка: три слоя

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [4]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужны все три слоя линий: `lines_btn`, `lines_osm`, `lines_ideas`.

**Если какого-то слоя нет**, запускаем скрипт, который его делает: скрипт линий BTN, скрипт линий OSM или скрипт линий IDEAS (ему нужен интернет), и сохраняем проект.

Возьмём слои по именам. `mapLayersByName` отвечает списком слоёв с таким именем, `[0]` берёт первый:

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
lines_ideas = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

Проверим число линий и систему координат:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm, lines_ideas]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830'), ('lines_ideas', 381, 'EPSG:25830')]
```

И длину каждой карты в километрах, округлённую до десятых (`round(число, 1)`):

```python
[round(sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000, 1) for layer in [lines_btn, lines_osm, lines_ideas]]
```

```
[221.8, 231.0, 252.5]
```

Все три в EPSG:25830, в метрах. У IDEAS линий втрое больше, чем у OpenStreetMap, а длина больше всего на 21 км: её линии в среднем короче.

## Что мы хотим узнать

Насколько три карты совпадают друг с другом, каждая с каждой.

Почему нельзя обойтись одним числом на пару карт? Потому что вопрос «есть ли рядом линия другой карты» несимметричен. Возьмём две карты, A и B. Если на A есть линия, которой нет на B, то в направлении «от A к B» её точки останутся без пары, а в направлении «от B к A» её просто не будет: у B нет точек там, где нет её линий. Поэтому каждую пару считаем в обе стороны.

```text
                      to BTN       to OSM       to IDEAS
      from BTN          -          BTN->OSM     BTN->IDEAS
      from OSM       OSM->BTN         -         OSM->IDEAS
      from IDEAS    IDEAS->BTN   IDEAS->OSM         -

3 maps x 2 others = 6 directions; a map is not compared with itself
```

Три карты, у каждой две другие: шесть направлений. Для каждого — доля точек ближе 5 и ближе 10 метров и сколько километров линии осталось без пары дальше 10 метров. Допуски 5 и 10 метров записаны в плане LineReach study [1].

Вопросов урока три:

1. Как написать одну функцию, которая сравнит любую пару карт.
2. Как пройти все шесть направлений, не переписывая код шесть раз.
3. Как проверить, что общая функция считает то же, что мы считали раньше, и что её числа верны.

Новый код относится к слою QGIS: он работает со слоями и геометрией. В конце урока он ляжет в скрипт сравнения карт.

Проверка урока: направление BTN → OpenStreetMap даёт те же 83,0 % и 86,9 %, а одно новое число, BTN → IDEAS в пределах 10 м, совпадает со вторым способом, через буфер и обрезку.

## Данные урока

Новых данных нет: работаем со слоями линий BTN (выпуск 26.06.2026), OSM (данные до 13.12.2026) и IDEAS (съёмка 2003 года) из файла линий, все в EPSG:25830. Подписи источников: «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»; «© OpenStreetMap contributors», <https://www.openstreetmap.org/copyright>; «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)».

## Картина урока

```text
three layers  ->  points every 5 m  ->  one function for any pair  ->  6 directions  ->  table
  BTN              BTN points            nearest_distances(          BTN->OSM ...      within 5 m
  OSM              OSM points               points, lines)           ...               within 10 m
  IDEAS            IDEAS points                                       IDEAS->OSM        beyond 10 m, km
```

Метод сравнения тот же, что для двух карт. Новое в уроке одно: код, который не знает заранее, какие карты сравнивает. Ему дают карты, и он сравнивает.

## Кирпичик 1. Карты в одном словаре

Три слоя лежат под тремя именами: `lines_btn`, `lines_osm`, `lines_ideas`. Чтобы пройти их циклом, соберём их в словарь. Ключ — короткое имя карты, значение — сам слой:

```python
layers = {"BTN": lines_btn, "OSM": lines_osm, "IDEAS": lines_ideas}
```

Значением словаря может быть что угодно, не только число или текст. Здесь значения — слои QGIS. По ключу получаем слой и спрашиваем у него что хотим:

```python
layers["IDEAS"].featureCount()
```

```
381
```

`list(словарь)` даёт список ключей, в том порядке, в каком мы их записали:

```python
list(layers)
```

```
['BTN', 'OSM', 'IDEAS']
```

Цикл `for name in layers:` пройдёт эти три имени по очереди.

**Коротко:** словарь `layers` связывает короткое имя карты с её слоем; дальше весь код работает с именами `"BTN"`, `"OSM"`, `"IDEAS"`.

## Кирпичик 2. Точки для каждой карты

Точки через 5 метров ставит инструмент Processing `native:pointsalonglines` [2]:

| Поле инструмента | Что в него пишем |
|---|---|
| `INPUT` | слой линий |
| `DISTANCE` | 5: шаг между точками в метрах |
| `OUTPUT` | `"memory:"`: результат держим в памяти, без файла |

Каждая точка отвечает за 5 метров своей линии, поэтому доля точек — это доля длины. Точки нужны всем трём картам. Заведём пустой словарь и заполним его циклом:

```python
points = {}
```

```python
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {"INPUT": layers[name], "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

После последней строки нажимаем **Enter** ещё раз, на пустой строке. Цикл трижды вызывает инструмент: для `"BTN"`, `"OSM"`, `"IDEAS"`, и каждый раз кладёт слой точек в словарь `points` под тем же именем.

Сколько точек у каждой карты:

```python
{name: points[name].featureCount() for name in points}
```

```
{'BTN': 44396, 'OSM': 46258, 'IDEAS': 50693}
```

Эта строка — словарь, собранный так же, как список в квадратных скобках: «для каждого имени из `points` — пара имя: число точек». Отличие от списка — фигурные скобки и двоеточие между ключом и значением.

Проверим одно число руками: 221 848 метров линий BTN по точке на каждые 5 метров дают около 221 848 / 5 ≈ 44 370 точек. Вышло 44 396: разница в несколько десятков набегает на концах линий, у каждой из 57 линий есть точка в самом начале и неполный последний отрезок.

## Кирпичик 3. Одна функция для любой пары карт

Для двух карт мы писали функцию ближайшего расстояния, которая пользовалась индексом, построенным заранее, под именем `index`. Такая функция умеет сравнивать только с той картой, по которой построен этот индекс. Для трёх карт нужна функция, которой можно дать любую пару: точки одной карты и линии другой.

```python
def nearest_distances(points_layer, lines_layer):
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances
```

| Строка | Что делает |
|---|---|
| `def nearest_distances(points_layer, lines_layer):` | функция «ближайшие расстояния»; ей дают два слоя: от каких точек мерить и до каких линий |
| `index = QgsSpatialIndex(..., flags=...FlagStoreFeatureGeometries)` | пространственный индекс по линиям второго слоя: каталог коробок вокруг линий, вместе с самими геометриями |
| `distances = []` | пустой список для ответов |
| `for point in points_layer.getFeatures():` | для каждой точки первого слоя |
| `ids = index.nearestNeighbor(point.geometry(), 1)` | номера ближайших линий; обычно один, при равных расстояниях несколько |
| `distances.append(min([...]))` | расстояние до каждой из этих линий, наименьшее — в конец списка |
| `return distances` | функция отвечает списком: по расстоянию на каждую точку, в метрах |

Главное в этой функции: всё, что ей нужно, она получает в скобках. Индекс она строит сама, один раз на каждый вызов, по тем линиям, которые ей дали. Поэтому одна и та же функция сравнит BTN с OpenStreetMap, OpenStreetMap с IDEAS и любую другую пару.

```text
nearest_distances(points["BTN"], layers["OSM"])
                  ^ from where    ^ to which lines

inside:  index of OSM lines  ->  for every BTN point: nearest OSM line  ->  list of 44396 distances
```

Проверим функцию на знакомой паре. Точки BTN, линии OpenStreetMap:

```python
btn_to_osm = nearest_distances(points["BTN"], layers["OSM"])
```

```python
len(btn_to_osm)
```

```
44396
```

Одно расстояние на каждую точку BTN. Теперь доли. Функция доли, «какая часть расстояний не больше предела»:

```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

| Строка | Что делает |
|---|---|
| `def share_within(distances, limit):` | функция «доля в пределах»: список расстояний и предел в метрах |
| `near = [d for d in distances if d <= limit]` | только расстояния не больше предела |
| `return len(near) / len(distances)` | их доля от всех |

```python
share_within(btn_to_osm, 5), share_within(btn_to_osm, 10)
```

```
(0.8304802234435534, 0.8688395350932516)
```

83,0 % и 86,9 %: те же числа, что и раньше, когда функция знала только одну пару карт. Общая функция считает правильно.

**Коротко:** `nearest_distances(точки, линии)` строит индекс по линиям и отвечает списком расстояний от каждой точки до ближайшей линии. Работает для любой пары слоёв.

## Кирпичик 4. Шесть направлений

### Список направлений

Направление — это пара имён: откуда и куда. Получим все пары двумя циклами, один внутри другого, и пропустим пары карты с самой собой:

```python
directions = []
```

```python
for name in layers:
    for other in layers:
        if name != other:
            directions.append((name, other))
```

Как это работает:

```text
name = "BTN"    other = "BTN"   -> same map, skipped
                other = "OSM"   -> ("BTN", "OSM")
                other = "IDEAS" -> ("BTN", "IDEAS")
name = "OSM"    other = "BTN"   -> ("OSM", "BTN")
                other = "OSM"   -> same map, skipped
                other = "IDEAS" -> ("OSM", "IDEAS")
name = "IDEAS"  ...             -> ("IDEAS", "BTN"), ("IDEAS", "OSM")
```

Знак `!=` значит «не равно». `(name, other)` в круглых скобках — **кортеж** (tuple): несколько значений, сложенных в одно, как пара координат. Мы уже видели кортежи в ответах консоли, например `(36870, 38573)`.

```python
len(directions)
```

```
6
```

```python
directions
```

```
[('BTN', 'OSM'), ('BTN', 'IDEAS'), ('OSM', 'BTN'), ('OSM', 'IDEAS'), ('IDEAS', 'BTN'), ('IDEAS', 'OSM')]
```

Шесть пар, как на схеме.

### Расстояния для каждого направления

Заведём словарь для результатов:

```python
results = {}
```

И пройдём все направления:

```python
for name, other in directions:
    distances = nearest_distances(points[name], layers[other])
    results[f"{name} -> {other}"] = distances
```

`for name, other in directions:` раскладывает каждую пару на два имени сразу: в первом проходе `name` получает `"BTN"`, `other` — `"OSM"`. Ключ словаря — текст вроде `"BTN -> OSM"`, его собирает f-строка.

Шесть вызовов функции, каждый со своим индексом и десятками тысяч точек. Ждём, пока снова появится приглашение `>>>`.

### Таблица

Напечатаем доли для каждого направления:

```python
for key in results:
    distances = results[key]
    print(f"{key:14} within 5 m {share_within(distances, 5):.1%}   within 10 m {share_within(distances, 10):.1%}")
```

```
BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%
BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%
OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%
OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%
IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%
IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%
```

Две новые записи внутри f-строки:

| Запись | Что делает |
|---|---|
| `{key:14}` | текст занимает 14 знаков, недостающее добивается пробелами; так столбцы встают ровно |
| `{...:.1%}` | число печатается как процент с одним знаком после запятой: 0,8688 → `86.9%` |

И километры, которые остались без пары дальше 10 метров. Каждая такая точка — 5 метров линии:

```python
for key in results:
    distances = results[key]
    far_km = len([d for d in distances if d > 10]) * 5 / 1000
    print(f"{key:14} beyond 10 m {far_km:.1f} km")
```

```
BTN -> OSM     beyond 10 m 29.1 km
BTN -> IDEAS   beyond 10 m 40.0 km
OSM -> BTN     beyond 10 m 36.1 km
OSM -> IDEAS   beyond 10 m 51.8 km
IDEAS -> BTN   beyond 10 m 69.5 km
IDEAS -> OSM   beyond 10 m 73.8 km
```

Сведём всё в одну таблицу:

| Направление | ≤ 5 м | ≤ 10 м | без пары дальше 10 м |
|---|---|---|---|
| BTN → OSM | 83,0 % | 86,9 % | 29,1 км |
| BTN → IDEAS | 77,1 % | 82,0 % | 40,0 км |
| OSM → BTN | 80,2 % | 84,4 % | 36,1 км |
| OSM → IDEAS | 70,8 % | 77,6 % | 51,8 км |
| IDEAS → BTN | 68,1 % | 72,6 % | 69,5 км |
| IDEAS → OSM | 64,8 % | 70,9 % | 73,8 км |

Что видно:

- **Лучше всех совпадают BTN и OpenStreetMap**: 84–87 % в пределах 10 метров в обе стороны.
- **IDEAS совпадает с другими хуже, и несимметрично.** От BTN к IDEAS — 82,0 %, а от IDEAS к BTN — только 72,6 %. Значит, на IDEAS много линий, которых нет на BTN: 69,5 км. А линий BTN, которых нет на IDEAS, меньше: 40,0 км.
- **Почему так, по этим числам сказать нельзя.** Таблица говорит только, где карты расходятся, но не кто прав. Карта IDEAS нарисована по полёту 2003 года, две другие — выпуски 2026 года: линия, построенная после 2003 года, есть только на новых картах, а снятая с тех пор может остаться только на IDEAS. К тому же карты держат разные части сети: IDEAS напряжения не знает и может включать деревенские линии на столбах; так это записано в допущениях инструмента в репозитории LineReach [3]. Какая из причин работает, проверяется на ортофото, по выборке мест, где карты расходятся.

И одна оговорка к самой таблице: край зоны. Все три карты обрезаны по одной и той же зоне 1 км. Линия, которая идёт вдоль самого края, на одной карте может оказаться внутри зоны, а на другой — в нескольких метрах снаружи. Тогда её точки остаются без пары, хотя линия есть на обеих картах, и доли в таблице из-за этого могут быть занижены. Насколько, мы для Lena не оценивали; как это оценить, сказано в разделе «Проверьте на своих данных».

Это разведочные числа Lena: по плану LineReach study доказательством они не считаются [1].

**Коротко:** два вложенных цикла дают шесть направлений; одна и та же функция считает расстояния для каждого; совпадение несимметрично, поэтому каждая пара считается в обе стороны.

## Проверяем результат вторым способом

**Знакомое число.** Общая функция внутри цикла должна дать для BTN → OpenStreetMap тот же список, что и отдельный вызов в кирпичике 3:

```python
results["BTN -> OSM"] == btn_to_osm
```

```
True
```

Все 44 396 расстояний совпали.

**Новое число другим способом.** Возьмём BTN → IDEAS в пределах 10 метров, 82,0 %, и посчитаем его без точек. Построим вокруг линий IDEAS полосу 10 метров (буфер), обрежем по ней линии BTN и сравним длину обрезанного с длиной всех линий BTN.

| Инструмент | Что делает | Поля |
|---|---|---|
| `native:buffer` | полоса заданной ширины вокруг линий | `DISTANCE`: 10 м; `SEGMENTS`: 30 — сколько отрезков на четверть круга у скруглений; `DISSOLVE`: `True` — слить всё в одну полосу |
| `native:clip` | оставляет от линий только части внутри полосы | `INPUT`: что режем; `OVERLAY`: чем режем |

```python
near_ideas = processing.run("native:buffer", {"INPUT": lines_ideas, "DISTANCE": 10, "SEGMENTS": 30, "DISSOLVE": True, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
btn_near_ideas = processing.run("native:clip", {"INPUT": lines_btn, "OVERLAY": near_ideas, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
near_km = sum(feature.geometry().length() for feature in btn_near_ideas.getFeatures()) / 1000
```

```python
total_km = sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```python
near_km, total_km, near_km / total_km
```

```
(181.84530525200176, 221.84793353212825, 0.8196844674492617)
```

181,8 км из 221,8 — это 82,0 %. Точками вышло тоже 82,0 %. Способы разные: один считает точки, другой режет линии по полосе. Ответ один.

## В файл скрипта

Соберём сравнение в скрипт. Что в нём по сравнению с консолью:

- **Имена слоёв — в словаре в начале скрипта**, рядом с шагом 5 метров, допусками 5 и 10 метров и системой координат. Всё, что можно поменять, стоит наверху.
- **Проверка входа:** каждый слой проект должен знать, и каждый должен быть в EPSG:25830. Иначе скрипт останавливается и говорит, что не так.
- **Проверка результата:** у каждого направления столько расстояний, сколько точек у карты, от которой мерили.
- **Одна строка на направление:** доля в 5 и 10 метрах и километры без пары.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` под именем `05_06_compare_lines.py`. Это **скрипт сравнения карт**, так мы будем называть его до конца книги.

```python
# Do the three maps of power lines agree? For each map, the share of its length
# that has a line of another map within 5 m and within 10 m, inside the 1 km zone.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers lines_btn, lines_osm and lines_ideas in the project.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer


def nearest_distances(points_layer: QgsVectorLayer, lines_layer: QgsVectorLayer) -> list[float]:
    """Distance in metres from every point of points_layer to the nearest line of lines_layer."""
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances


def share_within(distances: list[float], limit: float) -> float:
    """Share of the distances that are not larger than limit."""
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)


# Take the data
layer_names = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
step_m = 5                  # one point every 5 m of line: each point stands for 5 m
tolerances_m = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
target_crs = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(layer_names[name])
    if not found:
        raise ValueError(f"the project has no layer {layer_names[name]}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{layer_names[name]} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]

# Calculate
points = {}
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {
        "INPUT": layers[name],
        "DISTANCE": step_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    km = sum(feature.geometry().length() for feature in layers[name].getFeatures()) / 1000
    print(f"{name}: {layers[name].featureCount()} lines, {km:.1f} km, {points[name].featureCount()} points")

results = {}
for name in layers:
    for other in layers:
        if name != other:
            results[f"{name} -> {other}"] = nearest_distances(points[name], layers[other])

# Check the result
for key in results:
    name = key.split(" -> ")[0]
    if len(results[key]) != points[name].featureCount():
        raise ValueError(f"{key}: {len(results[key])} distances for {points[name].featureCount()} points")

print("share of the length of the first map that has a line of the second map nearby:")
for key in results:
    shares = [share_within(results[key], limit) for limit in tolerances_m]
    far_km = len([d for d in results[key] if d > max(tolerances_m)]) * step_m / 1000
    print(f"  {key:14} within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}   beyond {max(tolerances_m)} m {far_km:.1f} km")
```

Новое по сравнению с консолью, построчно:

| Строка | Что делает |
|---|---|
| `-> list[float]` и `: QgsVectorLayer` у функции | подсказки типов: что функция получает и чем отвечает; на работу не влияют, читающему помогают |
| `"""Distance in metres ..."""` | описание функции: первая строка под `def` |
| `layer_names = {"BTN": "lines_btn", ...}` | словарь «короткое имя → имя слоя в проекте» |
| `found = project.mapLayersByName(...)` | список слоёв с таким именем; пустой, если слоя нет |
| `if not found:` | список пуст: слоя нет, останавливаемся с понятным сообщением |
| `results[f"{name} -> {other}"] = ...` | два цикла сразу заполняют результаты, без отдельного списка направлений |
| `name = key.split(" -> ")[0]` | из ключа `"BTN -> OSM"` берём первую карту: `split` режет текст по `" -> "`, `[0]` берёт первый кусок |
| `if len(results[key]) != points[name].featureCount():` | расстояний не столько, сколько точек: что-то пошло не так, останавливаемся |
| `shares = [share_within(results[key], limit) for limit in tolerances_m]` | доли для каждого допуска из списка: `[доля в 5 м, доля в 10 м]` |
| `max(tolerances_m)` | наибольший допуск, 10 м: дальше него — «без пары» |
| `within {tolerances_m[0]} m`, `beyond {max(tolerances_m)} m` в строке печати | подписи берутся из того же списка допусков, что и доли: поменяем допуск наверху — поменяется и подпись |

## Запускаем

В редакторе с открытым скриптом сравнения карт нажимаем **Run Script**. Какое-то время консоль молчит, потом печатает:

```
BTN: 57 lines, 221.8 km, 44396 points
OSM: 132 lines, 231.0 km, 46258 points
IDEAS: 381 lines, 252.5 km, 50693 points
share of the length of the first map that has a line of the second map nearby:
  BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%   beyond 10 m 29.1 km
  BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%   beyond 10 m 40.0 km
  OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%   beyond 10 m 36.1 km
  OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%   beyond 10 m 51.8 km
  IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%   beyond 10 m 69.5 km
  IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%   beyond 10 m 73.8 km
```

Те же числа, что в консоли. Скрипт ничего не сохраняет в файл: он отвечает на вопрос, а не делает слой.

## Это интересно

Три карты Lena нарисованы в разное время. IDEAS 1:5000 — по съёмке 2003 года [5], BTN — выпуск июня 2026 года, OpenStreetMap — данные до 13 декабря 2026 года. Между полётом IDEAS и выпусками двух других карт 23 года: за это время линию могут построить, перенести, убрать в землю или снять совсем. Поэтому расхождение карт — не всегда ошибка одной из них. Иногда это просто разные даты, и обе карты правы, каждая на свою дату.

## Секреты программиста

**Всё нужное функция получает в скобках.** Первая функция ближайшего расстояния брала индекс снаружи, и сравнить с другой картой она не могла. Новая получает оба слоя аргументами и работает с любой парой. Если функции что-то нужно, лучше дать ей это явно, чем надеяться, что снаружи лежит нужное имя.

**Похожие вещи — в словарь, а не в отдельные имена.** Пока слои назывались `lines_btn`, `lines_osm`, `lines_ideas`, каждую пару пришлось бы писать вручную. В словаре их проходит цикл, и четвёртая карта добавится одной строкой.

**После обобщения — сначала старый ответ.** Общая функция сначала должна повторить то, что уже было посчитано другим кодом: 83,0 % и 86,9 %. Только потом можно верить её новым числам.

**Настройки — наверху скрипта.** Шаг, допуски, система координат и имена слоёв стоят в начале. Чтобы попробовать допуск 25 метров, не нужно искать его в коде: меняем число в списке `tolerances_m`, и подписи в строках печати меняются вместе с ним.

## Новые термины

| Термин | Что значит |
|---|---|
| направление сравнения | от какой карты мерим и до какой: «BTN → OSM» не то же, что «OSM → BTN» |
| словарь слоёв | словарь, где ключ — короткое имя карты, а значение — сам слой QGIS |
| кортеж (tuple) | несколько значений, сложенных в одно, в круглых скобках: `("BTN", "OSM")` |
| `for a, b in список_пар:` | цикл, который раскладывает каждую пару сразу на два имени |
| `{ключ: значение for ... in ...}` | словарь, собранный так же, как список в квадратных скобках |
| `{текст:14}` в f-строке | напечатать текст шириной 14 знаков |
| `{число:.1%}` в f-строке | напечатать долю как процент с одним знаком после запятой |

## Возможные ошибки

**Слои в функцию даны в обратном порядке, и ошибки нет.** Функция `nearest_distances` сначала ждёт точки, потом линии. Если перепутать, Python не остановится: он померит от каждой линии OpenStreetMap до ближайшей точки BTN.

```python
wrong = nearest_distances(layers["OSM"], points["BTN"])
```

```python
len(wrong)
```

```
132
```

132 расстояния — по одному на линию, а не на точку. Числа будут, но это ответ на другой вопрос. Отсюда правило: проверять, что расстояний столько же, сколько точек. В скрипте эта проверка стоит в разделе `# Check the result`.

**Скрипт останавливается: `ValueError: the project has no layer lines_ideas: run the script that makes it first`.** В проекте нет одного из трёх слоёв. Запускаем скрипт, который его делает (для IDEAS нужен интернет), сохраняем проект и запускаем скрипт сравнения карт снова.

**После `def` или `for` в консоли стоит `...`, и ничего не происходит.** Консоль ждёт конца блока. Нажимаем **Enter** на пустой строке.

## Проверьте на своих данных

Скрипт сравнения карт не знает, что это Lena: он берёт три слоя линий из проекта. Если ваши три слоя сделаны для своего муниципалитета теми же скриптами, скрипт сравнения работает без изменений.

На своих данных проверьте **край зоны**. Все три карты обрезаны по одной и той же зоне 1 км. Линия, которая идёт вдоль самого края зоны, на одной карте может оказаться внутри, а на другой — в нескольких метрах снаружи, и её точки останутся без пары, хотя линия есть на обеих картах. Чтобы увидеть, сколько так теряется, обрежьте вторую карту зоной на 10 метров шире (буфер 10 м вокруг зоны) и сравните доли. Если они почти не изменились, край зоны на ваш результат не влияет.

## Три вопроса

1. Почему BTN → IDEAS даёт 82,0 %, а IDEAS → BTN только 72,6 %, хотя это одна и та же пара карт?

:::{dropdown} Ответ
Направления отвечают на разные вопросы. «BTN → IDEAS» спрашивает, есть ли рядом с каждой линией BTN линия IDEAS; «IDEAS → BTN» — есть ли рядом с каждой линией IDEAS линия BTN. На IDEAS больше линий, которых нет на BTN (69,5 км), чем наоборот (40,0 км), поэтому второе число ниже.
:::

2. Зачем функции `nearest_distances` слои в скобках, если первая функция ближайшего расстояния работала и без них?

:::{dropdown} Ответ
Первая функция брала готовый индекс снаружи, а он был построен по одной карте, OpenStreetMap. С другой картой она сравнивать не могла. Новая получает оба слоя и сама строит индекс по тем линиям, которые ей дали, поэтому работает для любой из шести пар.
:::

3. Совпадение 86,9 % BTN и OpenStreetMap — это точность карт?

:::{dropdown} Ответ
Нет. Это доля длины, где две карты рисуют линию в одном месте с точностью до 10 метров. Совпадение не говорит, где линия на самом деле: две карты могут вместе ошибаться, а могут расходиться потому, что нарисованы в разное время. Где правда, показывает ортофото.
:::

## Три задания

1. Напечатайте для всех шести направлений долю в пределах 25 метров.

:::{dropdown} Ответ
```python
for key in results:
    print(f"{key:14} within 25 m {share_within(results[key], 25):.1%}")
```

```
BTN -> OSM     within 25 m 89.1%
BTN -> IDEAS   within 25 m 87.7%
OSM -> BTN     within 25 m 88.1%
OSM -> IDEAS   within 25 m 84.2%
IDEAS -> BTN   within 25 m 78.7%
IDEAS -> OSM   within 25 m 76.6%
```

Между 10 и 25 метрами доля растёт ещё на 2,2–6,6 процентного пункта: часть линий нарисована на двух картах со сдвигом больше 10 метров.
:::

2. Найдите медиану расстояний (значение посередине, если расставить их по возрастанию) для направлений BTN → IDEAS, OSM → IDEAS и BTN → OSM. Подсказка: `sorted` и номер середины `len(список) // 2`; знак `//` делит нацело.

:::{dropdown} Ответ
```python
sorted(results["BTN -> IDEAS"])[len(results["BTN -> IDEAS"]) // 2], sorted(results["OSM -> IDEAS"])[len(results["OSM -> IDEAS"]) // 2], sorted(results["BTN -> OSM"])[len(results["BTN -> OSM"]) // 2]
```

```
(1.372448236808397, 1.9510469066682419, 1.163193763858169)
```

1,4, 2,0 и 1,2 метра. У половины точек линия другой карты ближе двух метров: где карты совпадают, они совпадают плотно.
:::

3. Посчитайте словарём, сколько линий IDEAS каждого значения поля `TIPO`.

:::{dropdown} Ответ
```python
tipo_counts = {}
```

```python
for feature in lines_ideas.getFeatures():
    tipo = feature["TIPO"]
    tipo_counts[tipo] = tipo_counts.get(tipo, 0) + 1
```

```python
tipo_counts
```

```
{'Línea eléctrica': 381}
```

Одно значение на все 381 линию: класса напряжения у IDEAS нет, поэтому сравнивать её по классам нельзя.
:::

## Источники

1. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года), план анализа, раздел 8.3 (точки через 5 м, допуски 5 и 10 м, обе стороны); раздел 10: Lena — разведочный муниципалитет, Cabrales — проверочный. <https://doi.org/10.17605/OSF.IO/2CF6X>
2. QGIS User Guide 4.4, Processing algorithms: Points along geometry (Vector geometry), Buffer (Vector geometry), Clip (Vector overlay). <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> (открыто 17.12.2026).
3. LineReach, допущения инструмента в репозитории LineReach, A4 «Not every mapped line is overhead». <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. Ответы кода получены у нас 17.12.2026 в QGIS 4.4.0 (macOS) на слоях файла линий: BTN выпуска 26.06.2026, выгрузка OpenStreetMap с данными до 13.12.2026, линии IDEAS 1:5000 (съёмка 2003 года), прочитанные со службы 14.12.2026.
5. IDEAS, служба «Servicios e Instalaciones», слой 6 «Líneas eléctricas»: описание, год съёмки 2003. <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> (открыто 14.12.2026).
