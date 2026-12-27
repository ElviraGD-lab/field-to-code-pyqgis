---
title: "Лист макета, карта на нём и PDF"
---

## Где мы остановились

У каждого жилого здания Lena есть интервал расстояния до ближайшей линии, и на карте проекта эти здания показаны точками в цветах интервалов. Слой точек `buildings_points` — 4183 точки, по одной на каждом жилом здании, с полями слоя интервалов: число жилищ (`numberOfDwellings`), расстояние до оси ближайшей линии (`distance_m`), карта этой линии (`line_source`), класс напряжения (`voltage_class`) и номер интервала (`band`). Тёмно-красные точки — ближе 10 метров, серые — 100 метров и дальше. Рядом в проекте лежат три слоя линий, `lines_btn`, `lines_osm` и `lines_ideas`, и граница муниципалитета `boundary`. Все слои в EPSG:25830, в метрах.

Пока эта карта живёт только в окне QGIS. Пожарной службе или 112 окно QGIS не отправишь: им нужен файл, который открывается на любом компьютере и печатается на обычном листе.

Сегодня мы положим карту интервалов на лист A4 и сохраним этот лист в PDF.

Файлы и слои урока. Три имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `buildings_points` | **слой точек** | по точке на каждом жилом здании, в цветах интервалов; лежит в файле зданий `output/buildings.gpkg` |
| слои `lines_btn`, `lines_osm`, `lines_ideas` | **слои линий** | линии BTN, OpenStreetMap и IDEAS из файла линий `output/lines.gpkg` |
| слой `boundary` | **слой границы** | граница муниципалитета Lena |
| макет `LineReach bands` | **макет** | новый: лист A4 с картой интервалов; хранится в проекте QGIS |
| `scripts/06_04_layout_pdf.py` | **скрипт макета** | новый: строит макет и сохраняет его в PDF |
| `output/lena_bands.pdf` | **PDF карты интервалов** | новый: лист макета в файле PDF |

## Где мы в проекте

LineReach отвечает на вопрос: какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Первая версия инструмента, 0.1, отвечает на первую половину вопроса — кто живёт рядом с линиями. Посчитано уже всё, что для неё нужно: расстояние от каждого жилого здания до ближайшей линии, интервал каждого здания, таблица по приходам, где малые числа скрыты, и карта интервалов в окне QGIS.

Теперь результат надо отдать людям. Тем, кто будет действовать, — пожарной службе, 112, распределительной компании, муниципалитету — нужна карта, которую можно открыть, распечатать и положить на стол. В QGIS такую карту собирают на листе, который называется **макет** (print layout): на листе лежат карта, легенда, масштаб, подписи источников, и весь лист сохраняется в PDF [1, 2].

Мы соберём макет в два шага. Сегодня — сам лист, карта на нём и PDF. Следующий шаг — легенда, масштабная линейка и подписи источников данных. До этого шага наш PDF — черновик для нас самих, и наружу мы его не отдаём: лицензии кадастра, BTN, OpenStreetMap и IDEAS требуют, чтобы подпись источника стояла рядом с данными, а на сегодняшнем листе её ещё нет. После макета останется проверка расстояний по ортофото, и версия 0.1 будет готова.

Для LineReach study важно, что лист собирается скриптом, а не руками в окне QGIS. Такую карту можно построить заново в любой день, на новых данных или для другого муниципалитета, и она выйдет такой же: любой, кто повторит расчёт, получит тот же лист.

## Подготовка: проект и слои

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужны пять слоёв: `buildings_points`, `lines_btn`, `lines_osm`, `lines_ideas` и `boundary`. Если слоя точек `buildings_points` нет (например, после скрипта цветов `scripts/06_03_band_colours.py` проект не сохранили), запускаем скрипт цветов ещё раз: он добавит слой в проект. Потом сохраняем проект (**Project → Save**).

Проект нам понадобится в каждой строке урока, поэтому дадим ему короткое имя:

```python
project = QgsProject.instance()
```

`QgsProject.instance()` — открытый сейчас проект QGIS. Под именем `project` он теперь у нас в консоли.

## Что мы хотим узнать

Как положить карту интервалов на лист бумаги нужного размера и сохранить этот лист в файл, который откроется на любом компьютере.

Картина урока:

```
QgsPrintLayout: the sheet, A4 portrait, 210 x 297 mm
        |
        | QgsLayoutItemMap: a rectangle on the sheet that shows the map
        |   attemptMove(QgsLayoutPoint(10, 10))      where its corner is, mm
        |   attemptResize(QgsLayoutSize(190, 277))   how big it is, mm
        |   setLayers([...])                         which layers it draws
        |   zoomToExtent(boundary)                   which part of the ground it shows
        v
the layout "LineReach bands" in the project
        |
        | QgsLayoutExporter: the sheet to a file
        v
output/lena_bands.pdf
```

Схема читается сверху вниз. Наверху — лист: пустой прямоугольник бумаги A4, поставленный вертикально, 210 на 297 миллиметров. На лист кладём прямоугольник карты. У этого прямоугольника четыре настройки, и все они записаны справа от него: где стоит его левый верхний угол, какого он размера, какие слои в нём нарисованы и какой кусок местности в нём виден. Положение и размер — в миллиметрах на листе, кусок местности — в метрах на земле. Лист с картой становится макетом с именем `LineReach bands` и сохраняется в проекте QGIS. Внизу — последний шаг: макет переводится в файл PDF.

Слово «лист» здесь буквальное. Макет — это лист бумаги, на котором мы раскладываем предметы, и каждый предмет описывается так же, как на настоящем листе: отступ от края и размер, в миллиметрах. Карта — один из таких предметов. Сегодня она будет единственной; легенда, масштабная линейка и подписи — такие же предметы, их мы положим на лист на следующем шаге.

По шагам:

1. **Лист.** Пустой макет и размер его страницы.
2. **Карта на листе.** Прямоугольник карты: где он, какого он размера, какие слои в нём и какой кусок местности.
3. **Лист в файл PDF.** Сохранение макета в PDF.

Новое умение урока — собрать макет кодом и сохранить его в PDF. Код относится к слою QGIS: макет — часть проекта QGIS, без QGIS его нет.

Проверка урока: масштаб карты на листе, который посчитал QGIS, совпадает с масштабом, посчитанным от руки из размеров муниципалитета и размера прямоугольника карты; а в самом файле PDF записан размер страницы A4.

## Данные урока

Новых данных нет: на листе — слой точек (кадастр, выпуск 21.08.2026), слои линий (BTN, выпуск 26.06.2026; OpenStreetMap, данные до 13.12.2026; IDEAS, карта 1:5000, съёмка 2003 года) и слой границы (служба IDEAS, Unidades Administrativas), все в EPSG:25830. Подписи:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

Именно эти строки должны будут стоять на листе, прежде чем PDF можно будет кому-то отдать.

## Кирпичик 1. Лист

Макет в PyQGIS — это `QgsPrintLayout` (print layout — макет для печати) [3]. Ему нужно знать проект, из которого он берёт слои:

```python
layout = QgsPrintLayout(project)
```

Новый макет совсем пустой: в нём нет даже страницы. Метод `initializeDefaults` кладёт в него одну страницу стандартного размера:

```python
layout.initializeDefaults()
```

Страницы макета лежат в его наборе страниц, `pageCollection()`, и их можно брать по номеру, как элементы списка, с нуля. Возьмём первую и единственную:

```python
page = layout.pageCollection().page(0)
```

Спросим её размер — ширину, высоту и единицы измерения:

```python
page.pageSize().width(), page.pageSize().height(), page.pageSize().units()
```

```
(297.0, 210.0, <LayoutUnit.Millimeters: 0>)
```

297 на 210 миллиметров — это лист A4, положенный горизонтально: ширина больше высоты. Единицы — миллиметры: в макете всё мерится в миллиметрах бумаги, а не в метрах местности.

Горизонтальный лист нам не подходит. Посмотрим, почему. Возьмём слой границы и спросим его охват — прямоугольник, в который граница вписана, — ширину и высоту в метрах:

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
boundary.extent().width(), boundary.extent().height()
```

```
(22321.122399999993, 26841.30740000028)
```

Муниципалитет Lena — 22,3 километра с запада на восток и 26,8 километра с севера на юг: он выше, чем шире. Такую фигуру лучше класть на вертикальный лист, иначе по бокам останутся пустые поля, а сама карта выйдет мельче. Насколько мельче, мы посчитаем в «Проверьте на своих данных», а сейчас просто перевернём лист.

Размер на листе задают парой чисел — ширина и высота. Для этого в PyQGIS есть `QgsLayoutSize`: размер в миллиметрах [3]. Вертикальный A4 — 210 в ширину и 297 в высоту:

```python
page.setPageSize(QgsLayoutSize(210, 297))
```

```python
page.pageSize().width(), page.pageSize().height()
```

```
(210.0, 297.0)
```

Лист стоит вертикально. Последнее — имя. Под этим именем макет будет виден в проекте QGIS:

```python
layout.setName("LineReach bands")
```

```python
layout.name()
```

```
'LineReach bands'
```

**Коротко:** `QgsPrintLayout` — макет, лист для печати; `initializeDefaults` кладёт на него страницу A4, `setPageSize(QgsLayoutSize(ширина, высота))` меняет её размер в миллиметрах.

## Кирпичик 2. Карта на листе

На листе пока ничего нет. Карта на листе — это предмет макета `QgsLayoutItemMap` (layout item — предмет на листе, map — карта) [3]. Он создаётся для определённого макета:

```python
map_item = QgsLayoutItemMap(layout)
```

У любого предмета на листе два вопроса: где он стоит и какого он размера.

Где стоит — это положение левого верхнего угла предмета, отступ от левого и от верхнего края листа. Положение задаёт `QgsLayoutPoint`: точка на листе, тоже в миллиметрах [3]. Отступим от краёв по 10 миллиметров:

```python
map_item.attemptMove(QgsLayoutPoint(10, 10))
```

Какого размера — снова `QgsLayoutSize`. Лист 210 миллиметров в ширину; если слева и справа оставить по 10, на карту остаётся 210 − 20 = 190. В высоту 297 − 20 = 277:

```python
map_item.attemptResize(QgsLayoutSize(190, 277))
```

В именах методов стоит слово attempt — «попытка»: передвинуть и изменить размер. Попытка, потому что у некоторых предметов есть свои ограничения на положение и размер, и макет может подправить то и другое. У карты таких ограничений нет. Проверим, что вышло. `positionWithUnits()` отвечает положением предмета на листе, `sizeWithUnits()` — его размером, оба в единицах листа, у нас в миллиметрах:

```python
map_item.positionWithUnits().x(), map_item.positionWithUnits().y(), map_item.sizeWithUnits().width(), map_item.sizeWithUnits().height()
```

```
(10.0, 10.0, 190.0, 277.0)
```

Угол карты в 10 миллиметрах от левого и верхнего краёв, сама карта 190 на 277 миллиметров.

Третий вопрос — какие слои рисовать. Если ничего не сказать, карта на листе нарисует все включённые слои проекта, а слоёв в проекте двенадцать, и среди них зоны, муниципалитеты Asturias и приходы. На листе для пожарной службы они лишние. Перечислим нужные слои сами. Список собираем так же, как список имён слоёв в начале урока, только теперь берём сами слои по именам:

```python
layers = [project.mapLayersByName(name)[0] for name in ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]]
```

`mapLayersByName(name)` отвечает списком слоёв с таким именем, и `[0]` берёт первый из них. Отдаём список карте:

```python
map_item.setLayers(layers)
```

```python
[layer.name() for layer in map_item.layers()]
```

```
['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary']
```

Порядок в этом списке — порядок рисования: первый слой рисуется поверх всех, последний — под всеми. Поэтому точки зданий стоят первыми, их ничто не закроет, а граница — последней, она лежит подложкой под всем остальным.

Четвёртый вопрос — какой кусок местности показать. Нам нужен весь муниципалитет, то есть охват слоя границы `boundary`, который мы уже взяли в первом кирпичике. Метод `zoomToExtent` подбирает масштаб карты так, чтобы весь этот прямоугольник поместился в прямоугольник карты на листе:

```python
map_item.zoomToExtent(boundary.extent())
```

Какой вышел масштаб?

```python
round(map_item.scale())
```

```
117480
```

Масштаб 1:117 480: один миллиметр на листе — 117,48 метра на местности. А какой кусок местности теперь виден в карте?

```python
map_item.extent().width(), map_item.extent().height()
```

```
(22321.122399999993, 32541.846867368557)
```

В ширину — ровно ширина муниципалитета, 22 321 метр. В высоту — 32 542 метра, больше, чем высота муниципалитета, 26 841 метр. Почему? Пропорции прямоугольника карты на листе и муниципалитета разные. Карта на листе вытянута сильнее: 277 к 190, а муниципалитет — 26 841 к 22 321. QGIS берёт тот масштаб, при котором муниципалитет помещается и по ширине, и по высоте, и по ширине он упёрся в края точно, а сверху и снизу осталась полоса местности за границей.

Осталось положить карту на лист и сохранить макет в проекте. Предмет кладут на лист методом `addLayoutItem`:

```python
layout.addLayoutItem(map_item)
```

А макеты проекта хранит его диспетчер макетов, `layoutManager()`. Добавим туда наш:

```python
project.layoutManager().addLayout(layout)
```

```
True
```

`True` — макет добавлен. Теперь он виден в QGIS: **Project → Layouts → LineReach bands** открывает его в окне макета. Там можно посмотреть, как выглядит лист, и даже двигать карту мышкой. Сохраним проект (**Project → Save**): макет хранится в файле проекта.

**Коротко:** карта на листе — предмет `QgsLayoutItemMap`; `attemptMove(QgsLayoutPoint(x, y))` ставит её угол, `attemptResize(QgsLayoutSize(ширина, высота))` задаёт размер, `setLayers` — слои (первый сверху), `zoomToExtent` — кусок местности; `addLayoutItem` кладёт её на лист, `layoutManager().addLayout` сохраняет макет в проекте.

## Кирпичик 3. Лист в файл PDF

Макет пока живёт в проекте QGIS. Чтобы получить файл, его переводят наружу: этим занимается `QgsLayoutExporter` (exporter — тот, кто вывозит наружу) [3]. Сначала решим, куда класть файл. Его место — в папке результатов `output` рабочей папки, рядом с файлом зданий:

```python
pdf_file = Path(project.homePath()) / "output" / "lena_bands.pdf"
```

`project.homePath()` — папка проекта QGIS, `Path` делает из неё путь, а `/` дописывает к пути папку и имя файла.

Переводчик создаётся для определённого макета:

```python
exporter = QgsLayoutExporter(layout)
```

И сохраняет его в PDF методом `exportToPdf`. Ему нужны путь к файлу текстом и настройки PDF. Настройки по умолчанию нам подходят: `QgsLayoutExporter.PdfExportSettings()` — это они.

```python
exporter.exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
```

```
<ExportResult.Success: 0>
```

`Success` — файл записан. Есть ли он на диске и какого он размера, в килобайтах:

```python
pdf_file.exists(), pdf_file.stat().st_size // 1024
```

```
(True, 413)
```

Файл есть, 413 килобайт. `stat().st_size` — размер файла в байтах, а `// 1024` делит нацело на 1024 и даёт килобайты.

**Коротко:** `QgsLayoutExporter(макет).exportToPdf(путь, настройки)` сохраняет макет в PDF и отвечает `Success`, если всё получилось.

## В файл скрипта

Соберём всё в скрипт макета. Что в нём нового по сравнению с консолью:

- **Размеры листа, поля и список слоёв — в разделе данных.** Размер карты на листе скрипт считает сам из размеров листа и полей.
- **Проверка входа:** все пять слоёв есть в проекте и все в EPSG:25830.
- **Повторный запуск.** Два макета с одним именем в проекте быть не могут. Если макет `LineReach bands` уже есть, скрипт сначала убирает его из проекта, а потом строит заново.
- **Проверка результата:** масштаб карты совпадает с масштабом, посчитанным от руки, и макет есть в проекте.
- **Сохранение:** PDF карты интервалов, с проверкой, что файл записан.
- **Предупреждение в заголовке:** это черновик, без легенды, масштабной линейки и подписей источников, и наружу его не отдают.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `06_04_layout_pdf.py`. Это **скрипт макета**, так мы будем называть его до конца книги.

```python
# A print layout: an A4 sheet with the map of distance bands of the municipality,
# kept in the project as the layout "LineReach bands" and exported to output/lena_bands.pdf.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layers
# buildings_points, lines_btn, lines_osm, lines_ideas and boundary in the project.
# A draft: legend, scale bar and data attributions are not on the sheet yet, so the PDF is not handed out.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003);
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)

from pathlib import Path

from qgis.core import (QgsLayoutExporter, QgsLayoutItemMap, QgsLayoutPoint, QgsLayoutSize,
                       QgsPrintLayout, QgsProject)

# Take the data
layout_name = "LineReach bands"
page_width_mm = 210                      # A4, portrait
page_height_mm = 297
margin_mm = 10
map_layers = ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]  # the first is drawn on top
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
pdf_file = Path(project.homePath()) / "output" / "lena_bands.pdf"

# Check the input
layers = []
for name in map_layers:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers.append(found[0])
boundary = layers[-1]
print(f"layers on the map: {', '.join(map_layers)}")

# Calculate
manager = project.layoutManager()
old_layout = manager.layoutByName(layout_name)
if old_layout:
    manager.removeLayout(old_layout)
    print(f"the old layout {layout_name} removed from the project")

layout = QgsPrintLayout(project)
layout.initializeDefaults()
layout.setName(layout_name)
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(page_width_mm, page_height_mm))

map_width_mm = page_width_mm - 2 * margin_mm
map_height_mm = page_height_mm - 2 * margin_mm
map_item = QgsLayoutItemMap(layout)
map_item.attemptMove(QgsLayoutPoint(margin_mm, margin_mm))
map_item.attemptResize(QgsLayoutSize(map_width_mm, map_height_mm))
map_item.setLayers(layers)
map_item.zoomToExtent(boundary.extent())
layout.addLayoutItem(map_item)
manager.addLayout(layout)

# Check the result
expected_scale = max(boundary.extent().width() / (map_width_mm / 1000),
                     boundary.extent().height() / (map_height_mm / 1000))
if abs(map_item.scale() - expected_scale) > 1:
    raise ValueError(f"scale 1:{map_item.scale():.0f}, expected 1:{expected_scale:.0f}")
if manager.layoutByName(layout_name) is None:
    raise ValueError(f"the layout {layout_name} is not in the project")
print(f"layout {layout.name()}: page {page_width_mm} x {page_height_mm} mm, "
      f"map {map_width_mm} x {map_height_mm} mm, scale 1:{round(map_item.scale())}")

# Save
result = QgsLayoutExporter(layout).exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
if result != QgsLayoutExporter.Success:
    raise ValueError(f"the PDF was not written: {result}")
print(f"saved: {pdf_file.name}, {pdf_file.stat().st_size // 1024} KB")
```

Строки, которых в консоли не было:

| Строка | Что делает |
|---|---|
| `', '.join(map_layers)` | склеивает имена из списка в одну строку через запятую с пробелом — для печати |
| `manager.layoutByName(layout_name)` | макет с таким именем, если он есть в проекте; если нет — `None` |
| `if old_layout:` | условие выполняется, когда макет нашёлся; `None` условие не пропускает |
| `manager.removeLayout(old_layout)` | убирает старый макет из проекта, чтобы на его место встал новый |
| `page_width_mm - 2 * margin_mm` | ширина карты: лист без двух полей, слева и справа |
| `boundary.extent().width() / (map_width_mm / 1000)` | знаменатель масштаба, при котором муниципалитет ровно входит в карту по ширине: метры местности делим на метры бумаги (миллиметры, делённые на 1000) |
| `max(..., ...)` | из двух знаменателей — по ширине и по высоте — берём больший: при нём муниципалитет помещается в обе стороны |
| `abs(map_item.scale() - expected_scale) > 1` | `abs` — величина числа без знака; если масштабы расходятся больше чем на единицу, скрипт останавливается |
| `{map_item.scale():.0f}` | масштаб в f-строке без знаков после запятой |
| `result != QgsLayoutExporter.Success` | если переводчик ответил не `Success`, файла нет, и скрипт останавливается |

## Запускаем

Сохраняем скрипт макета (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
layers on the map: buildings_points, lines_btn, lines_osm, lines_ideas, boundary
the old layout LineReach bands removed from the project
layout LineReach bands: page 210 x 297 mm, map 190 x 277 mm, scale 1:117480
saved: lena_bands.pdf, 413 KB
```

Вторая строка появилась потому, что макет с этим именем мы уже собрали в консоли: скрипт убрал его и построил заново. Масштаб тот же, 1:117 480, файл тот же, 413 килобайт. Сохраним проект (**Project → Save**).

## Проверяем результат вторым способом

**Масштаб — от руки.** Масштаб — это сколько метров местности приходится на метр бумаги. Карта на листе 190 миллиметров в ширину, то есть 0,190 метра, и 277 миллиметров в высоту, 0,277 метра. Разделим размеры муниципалитета на размеры карты:

```python
round(boundary.extent().width() / 0.190), round(boundary.extent().height() / 0.277)
```

```
(117480, 96900)
```

По ширине муниципалитет поместится при масштабе 1:117 480, по высоте — уже при 1:96 900. Чтобы поместился в обе стороны, нужен больший знаменатель, то есть более мелкий масштаб, 1:117 480. Ровно столько и выбрал QGIS. Это и объясняет полосы сверху и снизу: по высоте муниципалитету хватило бы и более крупного масштаба.

**Макет — в проекте.** Спросим у диспетчера макетов имена всех макетов проекта:

```python
[layout.name() for layout in QgsProject.instance().layoutManager().layouts()]
```

```
['LineReach bands']
```

Один макет, наш: старый, из консоли, скрипт убрал, и двух одинаковых нет.

**Размер страницы — в самом PDF.** Внутри файла PDF размер каждой страницы записан в строке `/MediaBox [...]`: четыре числа, левый нижний и правый верхний углы страницы [5]. Прочитаем файл как байты и найдём эти строки. `read_bytes()` читает весь файл как байты. Искать будем модулем `re`: это модуль Python для поиска в тексте по образцу (regular expression, регулярное выражение) [8]. Консоль QGIS 4.4 подключает его сама при запуске, как `sys` и `Path`, поэтому `import` здесь не нужен. Если консоль всё же ответит `NameError: name 're' is not defined`, выполняем `import re` и повторяем строку. `re.findall(образец, текст)` ищет в тексте все места, подходящие под образец, и отвечает их списком. Наш образец — всё, что стоит в квадратных скобках после `/MediaBox`. Он читается по частям:

| Часть образца | Что значит |
|---|---|
| `/MediaBox` и пробел | эти знаки, как есть |
| `\[` | открывающая квадратная скобка; обратная косая черта перед ней значит «сама скобка», потому что без черты квадратные скобки в образце — служебные знаки |
| `(` и `)` | в ответ попадает только то, что стоит между круглыми скобками |
| `[^\]]*` | любые знаки, кроме закрывающей квадратной скобки, сколько угодно подряд |
| `\]` | закрывающая квадратная скобка |

Перед кавычками образца стоят две буквы. `b` значит, что образец тоже из байтов, как и файл. `r` (raw, «как есть») просит Python не трогать обратные косые черты в образце и передать их модулю `re` без изменений.

```python
pdf_file = Path(QgsProject.instance().homePath()) / "output" / "lena_bands.pdf"
```

```python
re.findall(rb"/MediaBox \[([^\]]*)\]", pdf_file.read_bytes())
```

```
[b'0 0 595.000000 842.000000', b' 0 0 595 842 ']
```

Страница от точки 0, 0 до точки 595, 842. В ответе две записи, хотя страница одна; размер в них один и тот же, только числа записаны по-разному. Дело в том, что файл написан в два приёма. Сначала QGIS вывел в PDF лист. Потом он дописал в конец файла сведения о том, какому месту на земле соответствует карта, а вместе с ними новую копию описания страницы [3]. В PDF так принято: изменения дописываются в конец файла, старое не стирается, и программа, которая открывает файл, берёт последнюю запись [5]. Числа эти — не миллиметры: в PDF длины мерятся в пунктах, а пункт — 1/72 дюйма [5]. В дюйме 25,4 миллиметра, поэтому пункты в миллиметры переводят так: делят на 72 и умножают на 25,4.

```python
round(595 / 72 * 25.4), round(842 / 72 * 25.4)
```

```
(210, 297)
```

210 на 297 миллиметров — вертикальный A4, тот лист, который мы задали.

**Глазами.** Откроем `output/lena_bands.pdf` (двойной щелчок по файлу в Finder на macOS, в Проводнике на Windows или в диспетчере файлов на Linux). Вертикальный лист, вокруг карты белые поля, граница Lena занимает карту по ширине, сверху и снизу видна полоса за границей. Точки зданий лежат поверх линий, граница — подложкой. Цвета линий и границы такие, какие у этих слоёв в проекте; знаки для них мы зададим вместе с легендой. Тот же лист в QGIS: **Project → Layouts → LineReach bands**.

```{figure} ../images/ch06-04-draft-pdf.png
:alt: Черновой PDF карты интервалов: вертикальный лист A4, муниципалитет Lena по ширине карты, жилые здания — точки в цветах интервалов, три слоя линий и граница муниципалитета; легенды, масштабной линейки и подписей источников на листе ещё нет. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Черновой PDF карты интервалов: вертикальный лист A4, муниципалитет Lena по ширине карты, жилые здания — точки в цветах интервалов, три слоя линий и граница муниципалитета; легенды, масштабной линейки и подписей источников на листе ещё нет. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Это интересно

Почему лист A4 именно 210 на 297 миллиметров? Числа выглядят случайными, но за ними стоит простая геометрия. Размеры серии A задаёт международный стандарт ISO 216 [4]. Все листы этой серии подобны друг другу: длинная сторона относится к короткой как корень из двух. Именно при таком отношении лист, разрезанный пополам поперёк длинной стороны, даёт два листа тех же пропорций: A3 пополам — два A4, A4 пополам — два A5 [7]. Проверим на A4:

```python
297 / 210, 2 ** 0.5
```

```
(1.4142857142857144, 1.4142135623730951)
```

Отношение сторон A4 и корень из двух совпадают до четвёртого знака: стороны округлены до целого миллиметра.

Самый большой лист серии, A0, выбран так, чтобы его площадь была один квадратный метр, а каждый следующий — половина предыдущего [7]. A0 — 841 на 1189 миллиметров. Его площадь в квадратных миллиметрах:

```python
841 * 1189
```

```
999949
```

Без 51 квадратного миллиметра миллион, то есть квадратный метр. A4 — это A0, разрезанный пополам четыре раза: шестнадцатая часть квадратного метра. Поэтому бумагу и продают по весу квадратного метра: пачка A4 плотностью 80 граммов на квадратный метр — это 5 граммов на лист.

Для нас из этого следует одно удобство. Карта, собранная на A4, без искажений увеличивается до A3 или A2: пропорции листа те же, меняется только масштаб.

## Секреты программиста

**На листе — миллиметры, на земле — метры.** Положение и размер предметов макета задаются в миллиметрах бумаги, а охват карты — в метрах системы координат слоёв. Их связывает только масштаб. Если перепутать, карта получится размером в километры или в доли миллиметра.

**Порядок слоёв на карте листа — порядок списка.** Первый слой в `setLayers` рисуется сверху. Точки ставим первыми, подложку — последней.

**Макет с повтором.** Скрипт, который что-то добавляет в проект, при втором запуске добавил бы второе такое же. Поэтому скрипт сначала ищет макет с тем же именем и убирает его. Так скрипт можно запускать сколько угодно раз, а в проекте всегда один макет.

**Одна мера — одно место.** Размеры листа и поля стоят в разделе данных один раз, а размер карты скрипт считает из них. Захочется поля 15 миллиметров — меняется одна строка, и карта сама станет меньше.

## Новые термины

| Термин | Что значит |
|---|---|
| макет (print layout), `QgsPrintLayout(проект)` | лист для печати с предметами на нём; хранится в проекте QGIS |
| `initializeDefaults()` | кладёт в пустой макет одну страницу стандартного размера |
| `pageCollection().page(0)` | первая страница макета |
| `QgsLayoutSize(ширина, высота)` | размер на листе, по умолчанию в миллиметрах |
| `QgsLayoutPoint(x, y)` | точка на листе: отступ от левого и верхнего края, по умолчанию в миллиметрах |
| карта на листе, `QgsLayoutItemMap(макет)` | предмет макета, который показывает карту |
| `attemptMove`, `attemptResize` | поставить предмет на листе и задать его размер |
| `setLayers(список)` | какие слои рисует карта на листе; первый — сверху |
| `zoomToExtent(охват)` | подобрать масштаб так, чтобы охват целиком поместился в карту на листе |
| `scale()` | знаменатель масштаба карты на листе |
| `addLayoutItem(предмет)` | положить предмет на лист |
| диспетчер макетов, `layoutManager()` | где проект хранит свои макеты: `addLayout`, `layoutByName`, `removeLayout`, `layouts` |
| `QgsLayoutExporter(макет)` | переводит макет в файл |
| `exportToPdf(путь, настройки)` | сохраняет макет в PDF; ответ `Success` значит, что файл записан |
| пункт (point) | единица длины в PDF: 1/72 дюйма |
| образец поиска (regular expression), `re.findall(образец, текст)` | запись того, что искать в тексте; `re.findall` отвечает списком всех мест, которые под неё подходят |

## Возможные ошибки

**`ValueError: the project has no layer buildings_points`** — в проекте нет слоя точек или одного из слоёв линий. Чаще всего проект не сохранили после скрипта цветов. Запускаем скрипт цветов, сохраняем проект и запускаем скрипт макета снова.

**Второй макет с тем же именем не добавляется.** Диспетчер макетов не принимает два макета с одним именем:

```python
second = QgsPrintLayout(QgsProject.instance())
```

```python
second.setName("LineReach bands")
```

```python
QgsProject.instance().layoutManager().addLayout(second)
```

```
False
```

`False` — макет не добавлен, и в PDF он не попадёт. Поэтому скрипт макета убирает старый макет, прежде чем добавить новый.

**Карта на листе вышла не того размера.** У карты есть второй способ показать кусок местности, `setExtent`. Он показывает ровно заданный прямоугольник местности, без полос, но ради этого меняет размер самой карты на листе:

```python
test_layout = QgsPrintLayout(QgsProject.instance())
```

```python
test_map = QgsLayoutItemMap(test_layout)
```

```python
test_map.attemptResize(QgsLayoutSize(190, 277))
```

```python
test_map.setExtent(boundary.extent())
```

```python
test_map.sizeWithUnits().width(), test_map.sizeWithUnits().height()
```

```
(190.0, 228.47634247998457)
```

Мы просили карту высотой 277 миллиметров, а получили 228,5: `setExtent` подогнал высоту карты под пропорции муниципалитета. Когда размер карты на листе важен, а он важен всегда, если на листе есть другие предметы, берём `zoomToExtent`: он меняет масштаб, а размер карты не трогает.

**PDF пустой, без карты.** Карту создали, но не положили на лист: забыли `layout.addLayoutItem(map_item)`. Предмет, которого нет на листе, в PDF не попадает.

## Проверьте на своих данных

Скрипт макета работает для любого муниципалитета, у которого есть слой точек, слои линий и слой границы. На своих данных посмотрите на три вещи.

**Вертикальный или горизонтальный лист.** Посчитайте масштаб для обоих положений листа, как в разделе «Проверяем результат вторым способом»: для каждого — два деления, по ширине и по высоте, и из двух ответов больший. Какой лист даёт меньший знаменатель, тот и берите: на нём карта крупнее. Для Lena вертикальный лист даёт 1:117 480. На горизонтальном карта была бы 277 миллиметров в ширину и 190 в высоту:

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.190))
```

```
141270
```

1:141 270, в 1,2 раза мельче: для Lena вертикальный лист лучше. Если муниципалитет вытянут с запада на восток, выиграет горизонтальный, и тогда в разделе данных скрипта ширина и высота листа меняются местами.

**Сколько местности за границей.** Посмотрите на `map_item.extent()` после `zoomToExtent`: насколько он больше охвата границы и с каких сторон. Большие полосы значат, что форма листа плохо подходит к форме муниципалитета.

**Мелко ли.** При масштабе 1:117 480 один миллиметр на листе — около 117 метров. Точка размером 1,2 миллиметра покрывает на местности около 140 метров. Для обзора муниципалитета этого хватает; чтобы разглядеть отдельные улицы, нужен лист больше или карта меньшего куска местности.

## Три вопроса

1. Почему положение и размер карты на листе задают в миллиметрах, а кусок местности — в метрах?

:::{dropdown} Ответ
Это две разные вещи. Миллиметры — размер бумаги: лист A4 одинаков для любой карты. Метры — размер местности в системе координат слоёв. Связывает их масштаб: сколько метров местности приходится на миллиметр листа.
:::

2. Почему у карты Lena на вертикальном листе остались полосы местности сверху и снизу, а по бокам нет?

:::{dropdown} Ответ
Пропорции разные: карта на листе вытянута сильнее, чем муниципалитет. QGIS выбирает такой масштаб, чтобы муниципалитет поместился в обе стороны. По ширине он упирается в края точно, а по высоте остаётся место, и его заполняет местность за границей.
:::

3. Почему наш PDF пока нельзя никому отдавать?

:::{dropdown} Ответ
На листе нет подписей источников данных, а лицензии кадастра, BTN, OpenStreetMap и IDEAS требуют, чтобы подпись стояла рядом с данными. Нет и легенды с масштабной линейкой, без которых карту нельзя прочитать: непонятно, что значит цвет точки и какое расстояние на местности приходится на сантиметр.
:::

## Три задания

1. Какой будет масштаб, если положить карту на вертикальный лист A3 — 297 на 420 миллиметров — с теми же полями по 10 миллиметров? Посчитайте в консоли, без макета; слой границы — `boundary`.

:::{dropdown} Ответ
Карта на листе будет 297 − 20 = 277 миллиметров в ширину и 420 − 20 = 400 в высоту, то есть 0,277 и 0,400 метра.

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.400))
```

```
80582
```

1:80 582. Масштаб крупнее, чем на A4, 1:117 480, в 1,46 раза — чуть больше, чем корень из двух (1,41). Муниципалитет и на A3 упирается в ширину листа, а поля остались по 10 миллиметров и на большом листе отнимают меньшую долю: ширина карты выросла со 190 до 277 миллиметров, в 277 / 190 = 1,46 раза.
:::

2. Сколько жилых зданий Lena стоят ближе 25 метров к линии? Посчитайте по слою точек.

:::{dropdown} Ответ
```python
points = QgsProject.instance().mapLayersByName("buildings_points")[0]
```

```python
len([f for f in points.getFeatures() if f["band"] <= 2])
```

```
228
```

228 зданий — интервалы 1 и 2, ближе 10 метров и от 10 до 25. Это разведочное число.
:::

3. Сколько жилищ в зданиях первого интервала, ближе 10 метров к линии? Посчитайте по слою точек `points`.

:::{dropdown} Ответ
```python
sum(f["numberOfDwellings"] for f in points.getFeatures() if f["band"] == 1)
```

```
151
```

151 жилище. `sum` складывает числа жилищ всех зданий, у которых `band` равен 1. Слой точек унаследовал поля слоя интервалов, поэтому по нему считается то же, что по зданиям.
:::

## Источники

1. LineReach, задание `docs/SPEC.md`: раздел 5 (результат 1), раздел 7 (слой с каждым зданием остаётся у пользователя). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. QGIS User Guide 4.4, Laying out the maps. <https://docs.qgis.org/4.4/en/docs/user_manual/print_composer/index.html> (открыто 21.12.2026).
3. QGIS Python API 4.4: `QgsPrintLayout` <https://qgis.org/pyqgis/4.4/core/QgsPrintLayout.html> ; `QgsLayoutItemMap` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemMap.html> ; `QgsLayoutSize` <https://qgis.org/pyqgis/4.4/core/QgsLayoutSize.html> ; `QgsLayoutPoint` <https://qgis.org/pyqgis/4.4/core/QgsLayoutPoint.html> ; `QgsLayoutExporter` <https://qgis.org/pyqgis/4.4/core/QgsLayoutExporter.html> ; `QgsLayoutManager` <https://qgis.org/pyqgis/4.4/core/QgsLayoutManager.html> (открыто 21.12.2026). Настройка `appendGeoreference` в `QgsLayoutExporter.PdfExportSettings` включена по умолчанию: исходный код QGIS 4.4, `src/core/layout/qgslayoutexporter.h`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/layout/qgslayoutexporter.h> (открыто 27.12.2026).
4. ISO 216:2007, Writing paper and certain classes of printed matter — Trimmed sizes — A and B series, and indication of machine direction. <https://www.iso.org/standard/36631.html>
5. ISO 32000-1:2008, Document management — Portable document format — Part 1: PDF 1.7, раздел 8.3.2.3 (единица длины по умолчанию — 1/72 дюйма), словарь страницы с `MediaBox` и раздел 7.5.6 «Incremental Updates» (изменения дописываются в конец файла); свободная копия Adobe. <https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf>
6. Ответы кода получены у нас 21.12.2026 в QGIS 4.4.0 (macOS) на слое точек (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026). Ячейки, добавленные позже, выполнены 27.12.2026 в Python 3.13: это чистый Python, и их ответы от версии не зависят.
7. M. Kuhn, International standard paper sizes: отношение сторон корень из двух, площадь A0 — один квадратный метр. <https://www.cl.cam.ac.uk/~mgk25/iso-paper.html> (открыто 21.12.2026).
8. Python Software Foundation, The Python Standard Library, «re — Regular expression operations», `re.findall`. <https://docs.python.org/3/library/re.html> (открыто 27.12.2026).
