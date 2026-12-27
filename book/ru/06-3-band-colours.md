---
title: "Цвета интервалов на карте"
---

## Где мы остановились

У каждого жилого здания Lena есть интервал расстояния до линии. Слой интервалов — 4183 здания: число жилищ (`numberOfDwellings`), расстояние до оси ближайшей линии (`distance_m`), карта этой линии (`line_source`), её класс напряжения (`voltage_class`) и номер интервала от 1 до 5 (`band`). В первом интервале, ближе 10 метров, 53 здания, во втором, от 10 до 25 метров, — 175, в третьем — 395, в четвёртом — 950, в пятом, 100 метров и дальше, — 2610. Есть и таблица по приходам, где малые числа скрыты. Все слои в EPSG:25830, в метрах.

Пока все эти ответы — числа в таблице атрибутов. Чтобы увидеть, где именно в муниципалитете стоят дома у линий, их надо показать на карте, и так, чтобы интервал читался по цвету.

Сегодня мы раскрасим жилые здания по интервалам кодом.

Файлы и слои урока. Два имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `buildings_bands` | **слой интервалов** | жилые здания Lena с расстоянием и интервалом, из файла зданий `output/buildings.gpkg` |
| `config/distance_bands.csv` в папке инструмента `linereach` | **файл интервалов** | границы и подписи пяти интервалов |
| `scripts/linereach_core.py` | **ядро** | наши правила на чистом Python; сегодня из него нужны `read_bands` и `count_by_band` |
| `scripts/06_03_band_colours.py` | **скрипт цветов** | новый скрипт: ставит точку на каждое здание и раскрашивает точки по интервалам |
| слой `buildings_points` | **слой точек** | новый слой в файле зданий: по точке на каждом жилом здании, с полями слоя интервалов и с цветами интервалов |

## Где мы в проекте

LineReach отвечает на вопрос: какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Первая версия инструмента, 0.1, отвечает на первую половину вопроса — кто живёт рядом с линиями. Для неё уже готовы три карты линий и их сравнение, жилые здания кадастра, приходы, расстояние от каждого здания до линии, интервал каждого здания и таблица по приходам.

Остаётся показать результат и проверить его. Сегодня — цвета интервалов на карте. Дальше — макет: карта с легендой, подписями источников и масштабом, которую можно сохранить в PDF и отдать. Потом — проверка расстояний по ортофото: совпадает ли то, что посчитал инструмент, с тем, что видно на снимке. После этого версия 0.1 готова.

Кому нужна такая карта? Пожарной службе, 112, распределительной компании и муниципалитету, то есть тем, кто будет действовать. Слой точек — это вид результата 1, слоя с каждым зданием, и он остаётся у того, кто запускает инструмент [1]: в нём видно каждый дом. В открытую публикацию, в книгу и на сайт, мы такую карту даём только в мелком масштабе: весь муниципалитет или большая его часть. В таком масштабе дом — цветная точка размером в миллиметр, и узнать по ней отдельный дом нельзя.

Исследованию LineReach study эта карта тоже нужна, но не как число, а как способ увидеть закономерность: стоят ли дома у линий кучно, в нескольких долинах, или рассыпаны по всему муниципалитету. Числа исследования уже посчитаны в таблице; карта помогает понять, что за ними стоит.

## Подготовка: слой интервалов и ядро

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужен `buildings_bands`. Если его нет (например, после скрипта таблицы проект не сохранили), запускаем скрипт таблицы `scripts/06_02_bands_table.py` ещё раз: он добавит слой в проект. Потом сохраняем проект (**Project → Save**).

Возьмём слой интервалов:

```python
buildings = QgsProject.instance().mapLayersByName("buildings_bands")[0]
```

```python
buildings.featureCount(), buildings.crs().authid(), QgsWkbTypes.displayString(buildings.wkbType())
```

```
(4183, 'EPSG:25830', 'MultiPolygon')
```

4183 здания в EPSG:25830; геометрия — составные многоугольники, контуры зданий. `QgsWkbTypes.displayString` переводит код типа геометрии в название.

Подключим ядро и прочитаем интервалы из файла интервалов:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

`sys.path.append` показывает консоли папку `scripts`, где лежит ядро. `read_bands` читает файл интервалов, проверяет его и отвечает списком из пяти интервалов: у каждого номер `band`, нижняя граница `from_m`, верхняя `to_m` и подпись `label`.

## Что мы хотим узнать

Как сделать так, чтобы каждое жилое здание на карте было видно и чтобы по цвету читалось, в каком оно интервале.

Картина урока:

```
buildings_bands (outlines, field band)
        |
        | native:pointonsurface: one point on every building
        v
buildings_points (points, same fields)
        |
        | QgsMarkerSymbol: one coloured dot
        | QgsRendererCategory: value of band -> dot -> legend text   (x 5)
        | QgsCategorizedSymbolRenderer: field band -> the 5 categories
        v
buildings_points coloured by band
```

Схема читается сверху вниз. Наверху — слой интервалов: контуры зданий с полем `band`. Первая стрелка ставит на каждое здание одну точку, и получается слой точек с теми же полями. Зачем точки, а не контуры, разберём в первом кирпичике. Дальше из трёх деталей собирается раскраска. Знак — одна цветная точка. Категория связывает значение поля `band` со своим знаком и с текстом для легенды; категорий пять, по одной на интервал. Раскраска говорит слою: смотри в поле `band` и рисуй каждый объект знаком его категории. Внизу — тот же слой точек, но уже в цветах интервалов.

По шагам:

1. **Точка на каждом здании.** Почему точка, и почему не центр здания.
2. **Один знак.** Цветная точка в коде.
3. **Знак для каждого интервала.** Пять категорий.
4. **Раскраска слоя.** Слой рисует каждую точку цветом её интервала.

Новое умение урока — задать слою символику кодом: по значению поля каждый объект получает свой знак. Код относится к слою QGIS. Из ядра мы берём интервалы, чтобы число категорий и их подписи шли из файла интервалов, а не были вписаны вручную.

Проверка урока: число точек каждого цвета, посчитанное отбором по полю, совпадает с числом зданий в интервалах, и у каждой точки тот же интервал, что у её здания.

## Данные урока

Новых данных нет: работаем со слоем интервалов (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026) и со слоем границы муниципалитета (служба IDEAS, Unidades Administrativas) в EPSG:25830. Подписи:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

Цвета интервалов мы берём из ColorBrewer — набора цветовых схем для карт, о нём в разделе «Это интересно» [4].

## Кирпичик 1. Точка на каждом здании

Почему не раскрасить сами контуры зданий? Посмотрим на размеры. Возьмём слой границы муниципалитета и спросим его охват — прямоугольник, в который слой вписан, — ширину `width()` и высоту `height()` в метрах:

```python
boundary = QgsProject.instance().mapLayersByName("boundary")[0]
```

```python
round(boundary.extent().width()), round(boundary.extent().height())
```

```
(22321, 26841)
```

Lena — 22 километра с запада на восток и почти 27 с севера на юг. Лист A4 — 297 миллиметров в длину. Чтобы 26 841 метр поместился на листе, его надо уложить примерно в 270 миллиметров: один миллиметр карты — около ста метров на местности, масштаб примерно 1:100 000. По ширине выходит ещё мельче: лист 210 миллиметров в ширину, на карту из них остаётся около 190, и 22 321 метр ложится в них при масштабе около 1:120 000. Дом 10 на 10 метров в таком масштабе — около десятой доли миллиметра, его не видно, какого бы цвета он ни был. А точка, размер которой задан в миллиметрах на карте, видна в любом масштабе. Поэтому на обзорной карте каждое здание мы покажем точкой.

Первое, что приходит в голову, — центр здания. В Processing для этого есть `native:centroids`, в панели **Processing Toolbox** — **Centroids** [2]. Он делает слой точек: на каждый объект — точка в центре тяжести его геометрии, с теми же полями.

Чтобы потом сравнить точки с контурами, сложим контуры в словарь по кадастровому номеру:

```python
outlines = {b["localId"]: b.geometry() for b in buildings.getFeatures()}
```

Центры зданий:

```python
centroids = processing.run("native:centroids", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
```

| Параметр | Что значит |
|---|---|
| `"INPUT": buildings` | для какого слоя ставить точки |
| `"ALL_PARTS": False` | одна точка на здание, даже если контур составной; с `True` точка встала бы на каждую часть |
| `"OUTPUT": "memory:"` | результат — временный слой в памяти |

```python
centroids.featureCount(), QgsWkbTypes.displayString(centroids.wkbType()), centroids.fields().names()
```

```
(4183, 'Point', ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

4183 точки с теми же полями, что у зданий. А всегда ли центр лежит на самом здании? Посчитаем точки, которые не касаются контура своего здания. `intersects`, уже знакомый нам, отвечает `True`, если у двух геометрий есть общая точка:

```python
len([c for c in centroids.getFeatures() if not c.geometry().intersects(outlines[c["localId"]])])
```

```
75
```

75 центров лежат вне своих зданий. И как далеко самый дальний?

```python
max(c.geometry().distance(outlines[c["localId"]]) for c in centroids.getFeatures())
```

```
55.18609163196671
```

55 метров. Так бывает с составными контурами и с контурами в форме буквы П или Г: центр тяжести такой фигуры попадает между её частями, во двор или на улицу.

```
   +---+       +---+
   |   |       |   |
   |   |   x   |   |      x: the centroid, in the yard
   |   +-------+   |
   |               |
   +---------------+
```

Схема показывает здание в форме буквы П: два крыла и перемычка снизу. Центр тяжести всей фигуры, крестик, приходится на пустой двор между крыльями. Точка там значила бы «дом стоит во дворе», а это неправда.

На обзорной карте 55 метров — полмиллиметра, глазом не заметно. Но точка, которая стоит не на своём доме, — ошибка, которая вылезет при первом же увеличении. Для этого есть другой инструмент: `native:pointonsurface`, **Point on surface** [2]. Он ставит точку, которая гарантированно лежит на самой геометрии.

```python
points = processing.run("native:pointonsurface", {"INPUT": buildings, "ALL_PARTS": False, "OUTPUT": "memory:"})["OUTPUT"]
```

Параметры те же, что у центроидов.

```python
points.featureCount(), QgsWkbTypes.displayString(points.wkbType())
```

```
(4183, 'Point')
```

```python
len([p for p in points.getFeatures() if not p.geometry().intersects(outlines[p["localId"]])])
```

```
0
```

Ни одной точки вне своего здания. Этими точками и будем пользоваться.

**Коротко:** на обзорной карте здание показываем точкой, потому что контур в таком масштабе не виден; `native:centroids` у 75 зданий ставит точку мимо дома, `native:pointonsurface` — всегда на дом.

## Кирпичик 2. Один знак

Как QGIS рисует точку, решает знак (symbol). Знак для точек в PyQGIS — `QgsMarkerSymbol` (marker — значок на карте). Проще всего сделать его методом `createSimple`: ему дают словарь свойств, ключи и значения — текстом [3].

```python
symbol = QgsMarkerSymbol.createSimple({"name": "circle", "color": "#bd0026", "size": "1.2", "outline_style": "no"})
```

| Свойство | Что значит |
|---|---|
| `"name": "circle"` | форма знака: круг |
| `"color": "#bd0026"` | цвет заливки в шестнадцатеричной записи: `#` и три пары цифр — красный, зелёный, синий, от `00` до `ff`; `bd0026` — тёмно-красный |
| `"size": "1.2"` | размер знака в миллиметрах на карте: точка будет 1,2 мм при любом масштабе |
| `"outline_style": "no"` | без обводки: при тысячах точек обводка сливается в серую кашу |

Спросим у знака, что получилось:

```python
symbol.color().name(), symbol.size(), symbol.type()
```

```
('#bd0026', 1.2, <SymbolType.Marker: 0>)
```

Цвет тот, что мы задали, размер 1,2 миллиметра, тип — знак для точек (`Marker`).

**Коротко:** `QgsMarkerSymbol.createSimple` делает знак для точек из словаря свойств: форма, цвет, размер в миллиметрах, обводка.

## Кирпичик 3. Знак для каждого интервала

Знаков нужно пять, по одному на интервал. И каждый знак должен знать, к какому значению поля он относится и что написать о нём в легенде. Эту связку QGIS называет категорией: `QgsRendererCategory` — значение, знак и подпись [3].

Одна категория — для интервала 1:

```python
category = QgsRendererCategory(1, symbol, "1: 0-10 m, under or beside the conductors")
```

```python
category.value(), category.label()
```

```
(1, '1: 0-10 m, under or beside the conductors')
```

Значение 1 — то, что лежит в поле `band` у зданий первого интервала. Подпись пойдёт в легенду.

Цвета пяти интервалов сложим в словарь: ключ — номер интервала, значение — цвет.

```python
band_colours = {1: "#bd0026", 2: "#f03b20", 3: "#fd8d3c", 4: "#fecc5c", 5: "#bdbdbd"}
```

Первые четыре — от тёмно-красного к жёлтому, из схемы YlOrRd (yellow — orange — red) набора ColorBrewer [4]. Чем ближе к линии, тем темнее и краснее точка: глаз сначала замечает тёмное и тёплое. Пятый интервал, 100 метров и дальше, — серый: эти дома тоже на карте, но не спорят за внимание с теми, что у линий.

Теперь пять категорий в цикле. Сначала пустой список:

```python
categories = []
```

И цикл по интервалам из файла интервалов, одна ячейка из трёх строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
for band in bands:
    band_symbol = QgsMarkerSymbol.createSimple({"name": "circle", "color": band_colours[band.band], "size": "1.2", "outline_style": "no"})
    categories.append(QgsRendererCategory(band.band, band_symbol, str(band.band)))
```

| Строка | Что делает |
|---|---|
| `for band in bands:` | по очереди каждый интервал из файла интервалов |
| `band_colours[band.band]` | цвет этого интервала из словаря |
| `QgsMarkerSymbol.createSimple(...)` | новый знак для этого интервала: каждой категории нужен свой знак |
| `QgsRendererCategory(band.band, band_symbol, str(band.band))` | категория: значение поля, знак, подпись; в консоли для краткости подпись — просто номер, в скрипте будет полная |
| `categories.append(...)` | добавить категорию в список |

```python
len(categories), [c.value() for c in categories]
```

```
(5, [1, 2, 3, 4, 5])
```

Пять категорий, значения от 1 до 5.

В скрипте подписи будут полные, с границами интервала. Чтобы граница печаталась без лишнего нуля, `10`, а не `10.0`, в f-строке пишем формат `:g`:

```python
f"{bands[4].from_m:g}", f"{bands[0].to_m:g}", f"{10.5:g}"
```

```
('100', '10', '10.5')
```

`:g` убирает ноль после запятой, если число целое, и оставляет дробную часть, если она есть.

**Коротко:** `QgsRendererCategory` связывает значение поля со знаком и подписью для легенды; пять категорий собираем в цикле по интервалам из файла интервалов.

## Кирпичик 4. Раскраска слоя

Последняя деталь — раскраска (renderer): правило, по которому слой выбирает знак для каждого объекта. Раскраска по категориям — `QgsCategorizedSymbolRenderer`: ей дают имя поля и список категорий [3]. Для каждого объекта она смотрит значение этого поля, находит категорию с таким значением и рисует объект её знаком.

```python
renderer = QgsCategorizedSymbolRenderer("band", categories)
```

```python
renderer.classAttribute(), len(renderer.categories())
```

```
('band', 5)
```

Раскраска смотрит в поле `band`, категорий пять: `classAttribute()` отвечает именем поля, по которому раскраска делит объекты, `categories()` — списком её категорий. Как она найдёт категорию для объекта? Метод `categoryIndexForValue` отвечает номером категории в списке для данного значения:

```python
renderer.categoryIndexForValue(2), renderer.categoryIndexForValue(7)
```

```
(1, -1)
```

Для значения 2 — категория номер 1: счёт в списке идёт с нуля, первая категория — номер 0, вторая — номер 1. Для значения 7 категории нет, и ответ -1: объект с таким значением раскраска не нарисует вовсе. Поэтому у каждого значения поля должна быть своя категория. Категории мы строим по интервалам из файла интервалов, и скрипт проверит, что цвет задан для каждого из них.

Раскраску ставят слою методом `setRenderer`. Это сделает скрипт: он сохранит слой точек в файл зданий и раскрасит сохранённый слой.

**Коротко:** `QgsCategorizedSymbolRenderer(поле, категории)` рисует каждый объект знаком категории его значения; значение без категории не рисуется.

## В файл скрипта

Соберём всё в скрипт цветов. Что в нём нового по сравнению с консолью:

- **Цвета и размер точки — в разделе данных**, рядом с источником цветов в комментарии наверху.
- **Проверка входа:** цвета заданы ровно для тех интервалов, что есть в файле интервалов. Если в файле появится шестой интервал, скрипт остановится и скажет об этом, а не нарисует часть домов невидимыми.
- **Полные подписи категорий** с границами интервалов: `1: 0-10 m, under or beside the conductors`; у последнего интервала верхней границы нет, и подпись другая — `5: 100 m and more, beyond 100 m`. Подпись складывается из двух частей: границ, которые скрипт берёт из чисел файла интервалов, и слов из столбца `label` того же файла. У последнего интервала обе части говорят одно и то же; оставляем так, чтобы все пять подписей были устроены одинаково.
- **Проверка результата:** точек столько же, сколько зданий, и каждая точка лежит на своём здании.
- **Слой точек ложится в файл зданий** (`"OVERWRITE": False` дописывает слой, не трогая остальные), добавляется в проект, и раскраска ставится уже сохранённому слою. `renderer.clone()` — копия раскраски для этого слоя. `triggerRepaint()` просит QGIS перерисовать слой.
- **Повторный запуск** не добавляет второй слой, а заново ставит цвета: это удобно, если вы поменяли цвета в начале скрипта.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `06_03_band_colours.py`. Это **скрипт цветов**, так мы будем называть его до конца книги.

```python
# One point on every residential building, coloured by its distance band, saved to
# output/buildings.gpkg as the layer buildings_points and added to the project.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer buildings_bands in the project.
# Colours: ColorBrewer, scheme YlOrRd (bands 1-4), grey for band 5 (colorbrewer2.org).
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import (QgsCategorizedSymbolRenderer, QgsMarkerSymbol, QgsProject,
                       QgsRendererCategory, QgsVectorLayer)

import linereach_core as core

# Take the data
band_colours = {1: "#bd0026", 2: "#f03b20", 3: "#fd8d3c", 4: "#fecc5c", 5: "#bdbdbd"}
point_size_mm = 1.2
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
project_folder = Path(project.homePath())
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
buildings_file = project_folder / "output" / "buildings.gpkg"

# Check the input
found = project.mapLayersByName("buildings_bands")
if not found:
    raise ValueError("the project has no layer buildings_bands: run the table script first")
buildings = found[0]
if buildings.crs().authid() != target_crs:
    raise ValueError(f"buildings_bands is in {buildings.crs().authid()}, expected {target_crs}")
bands = core.read_bands(bands_file)
if sorted(band_colours) != [band.band for band in bands]:
    raise ValueError(f"colours for bands {sorted(band_colours)}, but the bands file has {[band.band for band in bands]}")
print(f"buildings: {buildings.featureCount()}, bands: {len(bands)}")

# Calculate
points = processing.run("native:pointonsurface", {
    "INPUT": buildings,
    "ALL_PARTS": False,                  # one point per building, even if the outline has several parts
    "OUTPUT": "memory:",
})["OUTPUT"]
points.setName("buildings_points")

categories = []
for band in bands:
    symbol = QgsMarkerSymbol.createSimple({
        "name": "circle",
        "color": band_colours[band.band],
        "size": str(point_size_mm),      # millimetres on the map
        "outline_style": "no",
    })
    if band.to_m is None:
        label = f"{band.band}: {band.from_m:g} m and more, {band.label}"
    else:
        label = f"{band.band}: {band.from_m:g}-{band.to_m:g} m, {band.label}"
    categories.append(QgsRendererCategory(band.band, symbol, label))
renderer = QgsCategorizedSymbolRenderer("band", categories)

# Check the result
if points.featureCount() != buildings.featureCount():
    raise ValueError(f"{points.featureCount()} points for {buildings.featureCount()} buildings")
outlines = {b["localId"]: b.geometry() for b in buildings.getFeatures()}
outside = [p for p in points.getFeatures() if not p.geometry().intersects(outlines[p["localId"]])]
if outside:
    raise ValueError(f"{len(outside)} points are not on their building")
counts = core.count_by_band([f["band"] for f in points.getFeatures()])
for band in bands:
    print(f"  {renderer.categories()[renderer.categoryIndexForValue(band.band)].label():50} {counts.get(band.band, 0):5} points")
print(f"buildings_points: {points.featureCount()} points, {points.crs().authid()}, {len(renderer.categories())} colours")

# Save
processing.run("native:package", {
    "LAYERS": [points],
    "OUTPUT": str(buildings_file),
    "OVERWRITE": False,
})
print(f"saved: {buildings_file.name}, layer {points.name()}")

found = project.mapLayersByName("buildings_points")
if found:
    saved_layer = found[0]
    print("the project already has the layer buildings_points: colours set again")
else:
    saved_layer = QgsVectorLayer(f"{buildings_file}|layername=buildings_points", "buildings_points", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_points did not open from {buildings_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_points, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
saved_layer.setRenderer(renderer.clone())
saved_layer.triggerRepaint()
```

Несколько строк, которых в консоли не было:

| Строка | Что делает |
|---|---|
| `from qgis.core import (... )` | несколько имён из `qgis.core` в одном импорте; скобки позволяют перенести список на вторую строку |
| `sorted(band_colours) != [band.band for band in bands]` | `sorted` от словаря даёт его ключи по порядку, `[1, 2, 3, 4, 5]`; их сравниваем с номерами интервалов из файла |
| `"size": str(point_size_mm)` | свойства знака — текст, поэтому число переводим в текст |
| `if band.to_m is None:` | у последнего интервала нет верхней границы — подпись «100 m and more» |
| `core.count_by_band([...])` | функция ядра: сколько точек в каждом интервале |
| `renderer.categories()[...].label()` | подпись категории этого интервала — для печати |
| `saved_layer.setRenderer(renderer.clone())` | поставить сохранённому слою копию раскраски |

## Запускаем

Сохраняем скрипт цветов (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
buildings: 4183, bands: 5
  1: 0-10 m, under or beside the conductors             53 points
  2: 10-25 m, very close                               175 points
  3: 25-50 m, close                                    395 points
  4: 50-100 m, near                                    950 points
  5: 100 m and more, beyond 100 m                     2610 points
buildings_points: 4183 points, EPSG:25830, 5 colours
saved: buildings.gpkg, layer buildings_points
added to the project: buildings_points, 4183 features, EPSG:25830
```

Точек в каждом интервале столько же, сколько зданий в нём. Сохраним проект (**Project → Save**): раскраска хранится в файле проекта, и при следующем открытии слой будет в тех же цветах. При втором запуске скрипта последняя строка будет `the project already has the layer buildings_points: colours set again`.

Чтобы точки не прятались под другими слоями, перетащим слой `buildings_points` в панели **Layers** наверх списка: QGIS рисует слои снизу вверх, и верхний слой оказывается поверх остальных. Чтобы увидеть весь муниципалитет, правый щелчок по слою `boundary` и **Zoom to Layer(s)**.

## Проверяем результат вторым способом

**Цвета — у сохранённого слоя.** Возьмём слой точек из проекта:

```python
saved = QgsProject.instance().mapLayersByName("buildings_points")[0]
```

```python
saved.featureCount(), saved.renderer().type(), saved.renderer().classAttribute()
```

```
(4183, 'categorizedSymbol', 'band')
```

Раскраска по категориям, по полю `band`. Её категории — значение, цвет и подпись:

```python
[(c.value(), c.symbol().color().name(), c.label()) for c in saved.renderer().categories()]
```

```
[(1, '#bd0026', '1: 0-10 m, under or beside the conductors'), (2, '#f03b20', '2: 10-25 m, very close'), (3, '#fd8d3c', '3: 25-50 m, close'), (4, '#fecc5c', '4: 50-100 m, near'), (5, '#bdbdbd', '5: 100 m and more, beyond 100 m')]
```

Пять цветов в том порядке, в каком мы их задали.

**Число точек каждого цвета — отбором.** Скрипт считал точки по интервалам функцией ядра. Посчитаем другим способом — уже знакомым запросом к слою. `QgsFeatureRequest` — запрос объектов слоя, `setFilterExpression` задаёт условие на языке выражений QGIS, как в окне **Select by Expression**: имя поля в двойных кавычках.

```python
request = QgsFeatureRequest().setFilterExpression('"band" = 1')
```

```python
len(list(saved.getFeatures(request)))
```

```
53
```

53 точки первого интервала. То же для всех пяти:

```python
[len(list(saved.getFeatures(QgsFeatureRequest().setFilterExpression(f'"band" = {b}')))) for b in [1, 2, 3, 4, 5]]
```

```
[53, 175, 395, 950, 2610]
```

Те же числа, что напечатал скрипт, и те же, что в слое интервалов.

**У каждой точки — интервал её здания.** Сложим интервалы зданий в словарь по кадастровому номеру и найдём точки, у которых интервал другой:

```python
band_of = {b["localId"]: b["band"] for b in buildings.getFeatures()}
```

```python
len([p for p in saved.getFeatures() if p["band"] != band_of[p["localId"]]])
```

```
0
```

Ни одной: точка получила поля своего здания без изменений.

**Глазами.** На карте точки зданий окрасились по интервалам: тёмно-красные и красные — у самых линий, оранжевые и жёлтые — дальше, серые — от 100 метров. Посмотрите, где собраны тёмные точки: вдоль долин, по которым идут линии, или по всему муниципалитету.

```{figure} ../images/ch06-03-band-colours.png
:alt: Муниципалитет Lena в проекте QGIS, масштаб около 1:70 000: жилые здания — точки в цветах интервалов расстояния до линии (тёмно-красный — ближе 10 м, серый — 100 м и дальше), три слоя линий, приходы и граница муниципалитета. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Муниципалитет Lena в проекте QGIS, масштаб около 1:70 000: жилые здания — точки в цветах интервалов расстояния до линии (тёмно-красный — ближе 10 м, серый — 100 м и дальше), три слоя линий, приходы и граница муниципалитета. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Это интересно

Цветовые схемы ColorBrewer сделала картограф Синтия Брюэр из Penn State (США). В 2003 году она и Марк Харроуэр описали их в журнале картографов: схемы подобраны так, чтобы соседние цвета на карте различались глазом и чтобы порядок цветов читался как порядок величин [5]. Схемы бывают трёх видов: последовательные — для величин от малого к большому, как наши интервалы; расходящиеся — когда важна середина и отклонения от неё в обе стороны; качественные — для категорий без порядка, например карт линий BTN, OpenStreetMap и IDEAS. На сайте у каждой схемы отмечено, подходит ли она для печати и для людей с нарушением цветового зрения [4]. Эти схемы есть и в самом QGIS, среди цветовых шкал: класс `QgsColorBrewerColorRamp` [3]. Спросим у него схему YlOrRd из пяти цветов:

```python
ramp = QgsColorBrewerColorRamp("YlOrRd", 5)
```

```python
[ramp.color(i / 4).name() for i in range(5)]
```

```
['#ffffb2', '#fecc5c', '#fd8d3c', '#f03b20', '#bd0026']
```

`color` берёт цвет по месту на шкале от 0 до 1, поэтому пять мест — 0, 0,25, 0,5, 0,75 и 1. Четыре последних цвета — ровно наши цвета интервалов 4, 3, 2 и 1. Самый светлый, `#ffffb2`, мы заменили серым для пятого интервала: бледно-жёлтые точки на светлой карте почти не видны.

## Секреты программиста

**Свойства знака — текстом.** `createSimple` принимает словарь, где и числа записаны текстом: `"size": "1.2"`. Так QGIS хранит символику и в файле проекта.

**Список категорий держим в переменной.** `renderer.categories()` каждый раз отдаёт новую копию списка. Если взять из такой копии знак одной строкой, `renderer.categories()[2].symbol()`, копия исчезает сразу после строки, а вместе с ней и знак. Надёжнее сначала положить список в переменную, а потом брать из него. Как это проявляется, — в «Возможных ошибках».

**Цвета — в одном месте.** Словарь `band_colours` в разделе данных — единственное место, где заданы цвета. Захочется другую схему — меняется одна строка, а проверка входа следит, чтобы цветов было столько же, сколько интервалов.

**Точка на поверхности, а не центр.** Когда точка должна стоять на объекте, а не где-то рядом, — `pointonsurface`. Центр тяжести нужен там, где важен именно центр, например для расчёта расстояний между центрами участков.

## Новые термины

| Термин | Что значит |
|---|---|
| знак (symbol) | как рисуется объект: форма, цвет, размер |
| `QgsMarkerSymbol.createSimple(свойства)` | знак для точек из словаря свойств |
| категория, `QgsRendererCategory(значение, знак, подпись)` | связка: значение поля — знак — подпись в легенде |
| раскраска (renderer) | правило, по которому слой выбирает знак для каждого объекта |
| `QgsCategorizedSymbolRenderer(поле, категории)` | раскраска по категориям: знак по значению поля |
| `setRenderer(раскраска)` | поставить слою раскраску |
| `native:centroids` | инструмент Processing: точка в центре тяжести каждого объекта |
| `native:pointonsurface` | инструмент Processing: точка, которая всегда лежит на самом объекте |
| формат `:g` в f-строке | число без лишнего нуля после запятой: `10`, а не `10.0` |

## Возможные ошибки

**`ValueError: the project has no layer buildings_bands: run the table script first`** — в проекте нет слоя интервалов. Чаще всего проект не сохранили после скрипта таблицы. Запускаем скрипт таблицы, сохраняем проект и запускаем скрипт цветов снова.

**Цвет категории печатается как `'#000000'`, чёрный.** Так бывает, если взять знак из копии списка категорий одной строкой:

```python
saved.renderer().categories()[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#000000'
```

Копия списка исчезла раньше, чем мы спросили цвет. Повторять эту строку не нужно: знак принадлежал копии, которой уже нет, и ответ в таком случае не определён — у нас вышел чёрный цвет, но QGIS может и закрыться с ошибкой. Кладём список в переменную и берём из неё:

```python
saved_categories = saved.renderer().categories()
```

```python
saved_categories[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#fd8d3c'
```

Цвет третьего интервала — оранжевый, как мы и задавали.

**Часть объектов не рисуется.** Раскраска по категориям не рисует объект, для значения которого нет категории: `categoryIndexForValue` отвечает для него -1. Поэтому скрипт цветов сверяет цвета с интервалами файла интервалов до того, как строит раскраску.

## Проверьте на своих данных

Скрипт цветов работает для любого муниципалитета, где есть слой интервалов. На своих данных посмотрите на три вещи.

**Где стоят дома у линий.** Тёмно-красные и красные точки собраны в несколько мест или рассыпаны по всему муниципалитету? От этого зависит, что нужнее: расчистка нескольких участков линий или осмотр по всей сети.

**Сколько центров легло бы мимо зданий.** Посчитайте на своих зданиях, как в первом кирпичике, сколько центроидов не касаются своего контура. Чем больше в муниципалитете зданий сложной формы и составных контуров, тем их больше.

**Другие интервалы.** Если в вашем файле интервалов их не пять, в словаре `band_colours` должно быть столько же цветов. Скрипт остановится и скажет, если это не так. Цвета для другого числа интервалов можно взять там же, в ColorBrewer: схема YlOrRd есть от трёх до девяти цветов.

## Три вопроса

1. Почему на обзорной карте муниципалитета здания показываем точками, а не контурами?

:::{dropdown} Ответ
В масштабе, где виден весь муниципалитет, примерно от 1:100 000 до 1:120 000, дом 10 на 10 метров — около десятой доли миллиметра, его не видно никаким цветом. Размер точки задан в миллиметрах карты, и она видна в любом масштабе.
:::

2. Чем `native:pointonsurface` лучше `native:centroids` для наших точек?

:::{dropdown} Ответ
Центр тяжести у здания сложной формы или из нескольких частей может лечь вне здания: во двор, на улицу. В Lena таких зданий 75, самая дальняя точка — в 55 метрах от своего дома. `pointonsurface` всегда ставит точку на сам объект.
:::

3. Зачем скрипт сверяет цвета с интервалами файла интервалов до того, как строит раскраску?

:::{dropdown} Ответ
Раскраска по категориям не рисует объекты, для значения которых нет категории. Если в файле интервалов появится интервал без цвета, его дома просто пропадут с карты, и это легко не заметить. Проверка входа останавливает скрипт с понятным сообщением.
:::

## Три задания

1. Какого цвета точки третьего интервала? Возьмите цвет из раскраски слоя точек `saved`.

:::{dropdown} Ответ
```python
saved_categories = saved.renderer().categories()
```

```python
saved_categories[saved.renderer().categoryIndexForValue(3)].symbol().color().name()
```

```
'#fd8d3c'
```

Оранжевый. Список категорий сначала кладём в переменную: из копии, взятой одной строкой, знак исчезает.
:::

2. Ядро подключено, интервалы прочитаны в `bands`. В какие интервалы попадут дома ровно в 25 и ровно в 100 метрах от линии?

:::{dropdown} Ответ
```python
core.band_for_distance(25, bands), core.band_for_distance(100, bands)
```

```
(3, 5)
```

Нижняя граница входит в интервал, верхняя нет: 25 метров — уже третий интервал, 100 метров — уже пятый.
:::

3. У скольких жилых зданий ближайшая линия — с карты OpenStreetMap? Посчитайте по слою точек `saved`.

:::{dropdown} Ответ
```python
len([f for f in saved.getFeatures() if f["line_source"] == "OSM"])
```

```
1939
```

1939 зданий. Слой точек унаследовал все поля слоя интервалов, поэтому по нему можно считать всё то же, что по зданиям.
:::

## Источники

1. LineReach, задание `docs/SPEC.md`: раздел 5 (результат 1), раздел 7 (слой с каждым зданием остаётся у пользователя). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Centroids. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#centroids> ; Point on surface. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html#point-on-surface> (открыто 20.12.2026).
3. QGIS Python API 4.4: `QgsMarkerSymbol` <https://qgis.org/pyqgis/4.4/core/QgsMarkerSymbol.html> ; `QgsRendererCategory` <https://qgis.org/pyqgis/4.4/core/QgsRendererCategory.html> ; `QgsCategorizedSymbolRenderer` <https://qgis.org/pyqgis/4.4/core/QgsCategorizedSymbolRenderer.html> ; `QgsColorBrewerColorRamp` <https://qgis.org/pyqgis/4.4/core/QgsColorBrewerColorRamp.html> (открыто 20.12.2026).
4. C. Brewer, M. Harrower, ColorBrewer 2.0: цветовые схемы для карт, схема YlOrRd. <https://colorbrewer2.org/> (открыто 20.12.2026).
5. M. Harrower, C. A. Brewer, «ColorBrewer.org: An Online Tool for Selecting Colour Schemes for Maps», The Cartographic Journal, 40 (1), 2003, с. 27–37. <https://doi.org/10.1179/000870403235002042>
6. Ответы кода получены у нас 20.12.2026 в QGIS 4.4.0 (macOS) на слое интервалов (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026).
