---
title: "Легенда, масштаб и подписи источников"
---

## Где мы остановились

Карта интервалов уже лежит на листе. В проекте QGIS есть макет `LineReach bands`: вертикальный лист A4, 210 на 297 миллиметров, и на нём карта 190 на 277 миллиметров в масштабе 1:117 480. На карте — пять слоёв: слой точек `buildings_points` (жилые здания в цветах интервалов), три слоя линий `lines_btn`, `lines_osm`, `lines_ideas` и слой границы `boundary`. Скрипт макета сохраняет этот лист в PDF карты интервалов `output/lena_bands.pdf`.

Но этот PDF — черновик. На листе нет ни одного слова: непонятно, что значат цвета точек и линий, сколько метров в сантиметре карты и откуда взяты данные. Отдать такой лист пожарной службе нельзя, а условия, на которых выданы данные, и вовсе запрещают показывать их без подписи источника.

Сегодня мы положим на лист всё, что превращает картинку в карту: заголовок, легенду, масштабную линейку и подписи источников. После этого PDF можно отдавать.

Файлы и слои урока. Одно имя новое, и так мы будем называть его до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `buildings_points` | **слой точек** | по точке на каждом жилом здании, в цветах интервалов |
| слои `lines_btn`, `lines_osm`, `lines_ideas` | **слои линий** | линии BTN, OpenStreetMap и IDEAS |
| слой `boundary` | **слой границы** | граница муниципалитета Lena |
| макет `LineReach bands` | **макет** | лист A4 с картой интервалов; хранится в проекте QGIS |
| `scripts/06_04_layout_pdf.py` | **скрипт макета** | строит черновой лист: только карта |
| `scripts/06_05_print_map.py` | **скрипт карты для печати** | новый: строит готовый лист — заголовок, карта, легенда, масштабная линейка, подписи источников — и сохраняет его в PDF |
| `output/lena_bands.pdf` | **PDF карты интервалов** | лист макета в PDF; сегодня скрипт карты для печати запишет на его место готовый лист |

## Где мы в проекте

LineReach отвечает на вопрос: какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Первая версия инструмента, 0.1, отвечает на первую половину вопроса — кто живёт рядом с линиями. Посчитано всё: расстояние от каждого жилого здания до ближайшей линии, интервал каждого здания, таблица по приходам со скрытыми малыми числами. Есть и черновой лист с картой.

Сегодня карта становится результатом, который можно отдать: пожарной службе, 112, распределительной компании, муниципалитету. Для этого на листе должно быть три вещи. Легенда — чтобы человек, который видит карту впервые, понял, что значит каждый цвет. Масштабная линейка — чтобы на распечатке можно было на глаз оценить расстояние. Подписи источников — потому что этого требуют условия, на которых выданы данные кадастра, BTN, OpenStreetMap и IDEAS: данные можно использовать, только если рядом с ними назван источник [1, 4, 6].

После этого для версии 0.1 останутся два шага. Первый — проверка расстояний по ортофото: совпадает ли то, что посчитал инструмент, с тем, что видно на снимке. Второй — карта того, где три карты линий расходятся. После них версия 0.1 будет готова.

Для LineReach study готовый лист тоже важен: подписи источников и масштаб — обязательная часть любой карты в научной статье, а лист, собранный скриптом, можно построить заново для любого муниципалитета.

## Подготовка: проект, слои и черновой макет

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [7]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужны пять слоёв: слой точек, три слоя линий и слой границы. Проверим и черновой макет: **Project → Layouts** — в списке должен быть `LineReach bands`. Если его нет (например, проект не сохранили после скрипта макета), откроем в редакторе консоли скрипт макета `scripts/06_04_layout_pdf.py` и нажмём **Run Script**.

Дадим короткие имена проекту, пяти слоям и слою границы:

```python
project = QgsProject.instance()
```

```python
layers = [project.mapLayersByName(name)[0] for name in ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]]
```

```python
boundary = layers[-1]
```

`mapLayersByName(name)` отвечает списком слоёв с таким именем, `[0]` берёт первый. Список `layers` идёт в том порядке, в каком слои будут рисоваться на карте листа: первый — сверху. Слой границы — последний, номер `-1`. Его охват, ширина и высота в метрах, понадобится нам для проверки масштаба:

```python
boundary.extent().width(), boundary.extent().height()
```

```
(22321.122399999993, 26841.30740000028)
```

## Что мы хотим узнать

Как сделать так, чтобы человек, который видит лист впервые, понял по нему всё: что показано, что значит каждый цвет, какое расстояние в сантиметре и откуда взяты данные.

Картина урока:

```
the sheet, A4 portrait
+--------------------------------------------+
| title          QgsLayoutItemLabel          |  10 mm
| +----------------------------------------+ |  20 mm
| |                                        | |
| |  map           QgsLayoutItemMap        | |
| |  (symbols of the lines and boundary:   | |
| |   QgsLineSymbol, QgsFillSymbol)        | |
| |                                        | |
| +----------------------------------------+ |  200 mm
| legend         QgsLayoutItemLegend         |  204 mm
| scale bar      QgsLayoutItemScaleBar       |  252 mm
| attributions   QgsLayoutItemLabel          |  270 mm
+--------------------------------------------+  297 mm
```

Схема — это сам лист, нарисованный сверху вниз, а справа — на каком расстоянии от верхнего края начинается каждый предмет. Наверху, в 10 миллиметрах от края, — заголовок. Под ним, с 20 до 200 миллиметров, — карта. Она стала ниже, чем на черновом листе: под ней нужно место для трёх предметов. С 204 миллиметров — легенда, с 252 — масштабная линейка, с 270 — подписи источников. Заголовок и подписи — один и тот же предмет, надпись, только с разным текстом и разным размером букв. В скобках внутри карты — знаки линий и границы: их надо задать до легенды, потому что легенда показывает те знаки, которые у слоёв есть.

По шагам:

1. **Знаки линий и границы.** Каждой карте линий — свой цвет, границе — только контур.
2. **Лист и карта.** То же, что на черновом листе, только карта ниже.
3. **Надписи.** Заголовок и подписи источников.
4. **Легенда.** Только пять слоёв карты, с понятными названиями.
5. **Масштабная линейка.** Три отрезка по 2 километра.

Новое умение урока — положить на лист кроме карты три других предмета, надписи, легенду и масштабную линейку [2], и связать легенду и линейку с картой. Код относится к слою QGIS.

Проверка урока: масштаб карты от руки совпадает с масштабом QGIS, а длина отрезка линейки на листе — с длиной, посчитанной от руки; в легенде ровно пять строк слоёв с нашими названиями; подписи на листе совпадают с подписями данных слово в слово.

## Данные урока

Новых данных нет: на листе — слой точек (кадастр, выпуск 21.08.2026), слои линий (BTN, выпуск 26.06.2026; OpenStreetMap, данные до 13.12.2026; IDEAS, карта 1:5000, съёмка 2003 года) и слой границы (служба IDEAS, Unidades Administrativas), все в EPSG:25830. Подписи — те, что сегодня лягут на лист:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
```

Цвета линий мы берём из качественной схемы Paired набора ColorBrewer [5].

## Кирпичик 1. Знаки линий и границы

Легенда показывает каждый слой его знаком. Посмотрим, как сейчас раскрашены наши пять слоёв:

```python
[layer.renderer().type() for layer in layers]
```

```
['categorizedSymbol', 'singleSymbol', 'singleSymbol', 'singleSymbol', 'singleSymbol']
```

У слоя точек — раскраска по категориям, по интервалам, её мы задали сами. У остальных четырёх — раскраска одним знаком (`singleSymbol`): все объекты слоя рисуются одинаково. Сам знак QGIS выбрал случайно, когда слой добавляли в проект, поэтому линии и граница сейчас случайных цветов, а граница ещё и залита сплошной заливкой.

Знак для точек мы уже делали: `QgsMarkerSymbol.createSimple` со словарём свойств. У линий и площадей знаки той же семьи, с тем же методом `createSimple` [3]: для линий — `QgsLineSymbol`, для площадей — `QgsFillSymbol`. Сделаем знак для линий BTN — синюю линию толщиной 0,4 миллиметра:

```python
line_btn = QgsLineSymbol.createSimple({"color": "#1f78b4", "width": "0.4"})
```

```python
line_btn.color().name(), line_btn.width(), line_btn.type()
```

```
('#1f78b4', 0.4, <SymbolType.Line: 1>)
```

Цвет, толщина в миллиметрах и тип — знак для линий (`Line`). Отдадим этот знак раскраске слоя линий BTN. Раскраска одним знаком хранит один знак, и метод `setSymbol` его заменяет:

```python
layers[1].renderer().setSymbol(line_btn)
```

```python
layers[1].renderer().symbol().color().name()
```

```
'#1f78b4'
```

Теперь линии OpenStreetMap — зелёные, линии IDEAS — фиолетовые. Знак можно сделать прямо внутри скобок `setSymbol`, не давая ему имени:

```python
layers[2].renderer().setSymbol(QgsLineSymbol.createSimple({"color": "#33a02c", "width": "0.4"}))
```

```python
layers[3].renderer().setSymbol(QgsLineSymbol.createSimple({"color": "#6a3d9a", "width": "0.4"}))
```

Почему именно эти цвета. Три карты линий — это три источника, а не три ступени одной величины: ни один не «больше» другого. Для таких категорий без порядка берут качественную схему, где цвета различаются оттенком, а не светлотой. Синий, зелёный и фиолетовый — из схемы Paired [5]; от красно-жёлтых точек интервалов они отличаются сразу.

Остаётся граница. Ей заливка не нужна: под ней лежат линии и точки, и сплошной цвет только мешает. Знак для площади без заливки, с чёрным контуром 0,4 миллиметра:

```python
outline = QgsFillSymbol.createSimple({"style": "no", "outline_color": "#000000", "outline_width": "0.4"})
```

```python
outline.type()
```

```
<SymbolType.Fill: 2>
```

| Свойство | Что значит |
|---|---|
| `"style": "no"` | заливки нет: площадь прозрачная |
| `"outline_color": "#000000"` | цвет контура — чёрный |
| `"outline_width": "0.4"` | толщина контура в миллиметрах на карте |

```python
boundary.renderer().setSymbol(outline)
```

Проверим цвета трёх слоёв линий одной строкой. `layers[1:4]` — кусок списка с номера 1 до номера 4, не включая 4: три слоя линий.

```python
[layer.renderer().symbol().color().name() for layer in layers[1:4]]
```

```
['#1f78b4', '#33a02c', '#6a3d9a']
```

Знаки меняются у самих слоёв проекта: окно карты QGIS тоже перерисует линии и границу новыми знаками. Это нам и нужно: карта в окне и карта на листе одинаковые.

**Коротко:** знаки линий и площадей — `QgsLineSymbol.createSimple` и `QgsFillSymbol.createSimple`, той же семьи, что знак точек; `renderer().setSymbol(знак)` ставит знак слою с раскраской одним знаком.

## Кирпичик 2. Лист и карта

Лист собираем так же, как черновой: макет, страница A4 вертикально, имя.

```python
layout = QgsPrintLayout(project)
```

```python
layout.initializeDefaults()
```

```python
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(210, 297))
```

```python
layout.setName("LineReach bands")
```

Карта на листе теперь начинается в 20 миллиметрах от верхнего края, а не в 10: над ней встанет заголовок. И она ниже — 180 миллиметров вместо 277: под ней нужно место для легенды, линейки и подписей.

```python
map_item = QgsLayoutItemMap(layout)
```

```python
map_item.attemptMove(QgsLayoutPoint(10, 20))
```

```python
map_item.attemptResize(QgsLayoutSize(190, 180))
```

```python
map_item.setLayers(layers)
```

```python
map_item.zoomToExtent(boundary.extent())
```

```python
layout.addLayoutItem(map_item)
```

```python
round(map_item.scale())
```

```
149118
```

Масштаб стал мельче: 1:149 118 вместо 1:117 480. Карта стала ниже, а муниципалитет выше, чем шире, — теперь он упирается в карту по высоте. Это цена места под легенду, и мы проверим её от руки в конце урока.

**Коротко:** лист и карта — как на черновом листе; карта ниже, поэтому масштаб мельче.

## Кирпичик 3. Надписи

Любой текст на листе — предмет `QgsLayoutItemLabel` (label — надпись) [3]. Начнём с заголовка:

```python
title = QgsLayoutItemLabel(layout)
```

```python
title.setText("Lena: residential buildings by distance to the nearest power line")
```

Каким шрифтом надпись напишет этот текст? Оформление текста хранится в формате текста, `textFormat()`. Спросим размер букв и единицы:

```python
title.textFormat().size(), title.textFormat().sizeUnit()
```

```
(10.0, <RenderUnit.Points: 4>)
```

10 пунктов. Пункт — типографская единица, 1/72 дюйма, около 0,35 миллиметра. Для заголовка сделаем буквы крупнее, 12 пунктов. Формат текста — отдельный объект: берём его у надписи, меняем размер и отдаём обратно.

```python
title_format = title.textFormat()
```

```python
title_format.setSize(12)
```

```python
title.setTextFormat(title_format)
```

Кладём надпись на лист и ставим в 10 миллиметрах от левого и верхнего краёв:

```python
layout.addLayoutItem(title)
```

```python
title.attemptMove(QgsLayoutPoint(10, 10))
```

Размер надписи задавать руками неудобно: он зависит от текста и шрифта. Метод `adjustSizeToText` подгоняет размер предмета под текст:

```python
title.adjustSizeToText()
```

```python
round(title.sizeWithUnits().width()), round(title.sizeWithUnits().height())
```

```
(111, 5)
```

Заголовок занял 111 на 5 миллиметров — помещается между верхним краем листа и картой.

Подписи источников — такая же надпись, только текст в пять строк и буквы мельче. Сначала положим пять строк подписей в список, ровно как они записаны в «Данных урока»:

```python
credit_lines = ["Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21", "Obra derivada de BTN 2026 CC-BY 4.0 ign.es", "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright", "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)", "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)"]
```

Надписи нужен один текст, а у нас список строк. Метод `join` склеивает строки списка в одну, вставляя между ними то, у чего он вызван. Здесь это `"\n"` — знак перевода строки: каждая подпись встанет на свою строку.

```python
credits = QgsLayoutItemLabel(layout)
```

```python
credits.setText("\n".join(credit_lines))
```

Буквы — 7 пунктов: подписи должны читаться, но не спорить с картой.

```python
credits_format = credits.textFormat()
```

```python
credits_format.setSize(7)
```

```python
credits.setTextFormat(credits_format)
```

```python
layout.addLayoutItem(credits)
```

```python
credits.attemptMove(QgsLayoutPoint(10, 270))
```

```python
credits.adjustSizeToText()
```

```python
round(credits.sizeWithUnits().width()), round(credits.sizeWithUnits().height())
```

```
(169, 15)
```

Первое число — ширина надписи: её задаёт самая длинная строка, и она должна быть меньше 190 миллиметров — ширины листа без полей. Второе — высота, 15 миллиметров: подписи начинаются в 270 миллиметрах и кончаются около 285, а лист — 297. До нижнего края остаётся 12 миллиметров.

**Коротко:** любой текст на листе — `QgsLayoutItemLabel`; `setText` — текст, `textFormat()` и `setTextFormat` — шрифт и размер букв в пунктах, `adjustSizeToText` подгоняет размер надписи под текст.

## Кирпичик 4. Легенда

Легенда — предмет `QgsLayoutItemLegend` [3]. Она должна знать, какую карту объясняет: её связывают с картой методом `setLinkedMap`.

```python
legend = QgsLayoutItemLegend(layout)
```

```python
legend.setLinkedMap(map_item)
```

Что легенда покажет? Её строки берутся из дерева слоёв — того же, что мы видим в панели **Layers**. Корень этого дерева — `model().rootGroup()`, а `children()` — то, что в нём лежит:

```python
legend_root = legend.model().rootGroup()
```

```python
[node.name() for node in legend_root.children()]
```

```
['buildings_points', 'buildings_bands', 'lines_ideas', 'lines_osm', 'lines_btn', 'buildings_distance', 'residential_buildings', 'parishes', 'boundary', 'zone_1km', 'zone_20km', 'municipalities']
```

Все двенадцать слоёв проекта. По умолчанию легенда повторяет всё дерево слоёв проекта и следит за ним: появится слой в проекте — появится и в легенде. Нам нужны только пять слоёв карты и свои названия для них. Для этого легенду переводят в ручной режим, `Manual`: она делает себе копию дерева слоёв и дальше работает только с копией.

```python
legend.setSyncMode(Qgis.LegendSyncMode.Manual)
```

Важно взять корень заново, уже у копии. Старое имя `legend_root` всё ещё указывает на дерево слоёв самого проекта, и всё, что мы убрали бы из него, исчезло бы из проекта.

```python
legend_root = legend.model().rootGroup()
```

Теперь уберём из копии все слои, которых нет на карте. Цикл идёт по всем слоям проекта; `layer not in layers` — «слоя нет в нашем списке»; `removeLayer` убирает его из дерева легенды. Это одна ячейка из трёх строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
for layer in project.mapLayers().values():
    if layer not in layers:
        legend_root.removeLayer(layer)
```

```python
[node.name() for node in legend_root.children()]
```

```
['buildings_points', 'lines_ideas', 'lines_osm', 'lines_btn', 'boundary']
```

Пять слоёв карты. Но человеку на пожарной станции `lines_osm` ничего не скажет. Дадим строкам легенды понятные названия. Сложим их в словарь: ключ — имя слоя, значение — название в легенде.

```python
legend_names = {"buildings_points": "Residential buildings, distance to the nearest line", "lines_btn": "Power lines, BTN", "lines_osm": "Power lines, OpenStreetMap", "lines_ideas": "Power lines, IDEAS 1:5000", "boundary": "Municipal boundary"}
```

Здесь есть ловушка. Каждая строка дерева — узел слоя, и у узла есть имя. Но по умолчанию узел своего имени не имеет: он показывает имя самого слоя, а `setName` у такого узла меняет имя самого слоя в проекте [3]. Переименуй мы узел `lines_btn` напрямую, в проекте исчез бы слой `lines_btn`, и все наши скрипты, которые ищут слой по имени, перестали бы его находить. Возьмём узел слоя линий BTN и спросим, чьё имя он показывает:

```python
node = legend_root.findLayer(layers[1])
```

```python
node.name(), node.useLayerName()
```

```
('lines_btn', True)
```

`useLayerName()` — `True`: узел показывает имя слоя. Сначала скажем ему, что у него будет своё имя, и только потом дадим это имя:

```python
node.setUseLayerName(False)
```

```python
node.setName("Power lines, BTN")
```

```python
node.name(), layers[1].name()
```

```
('Power lines, BTN', 'lines_btn')
```

У узла легенды — новое название, у слоя в проекте — прежнее имя. Остался последний шаг: легенда строит свои строки заранее, и строку этого слоя надо перестроить под новое название:

```python
legend.model().refreshLayerLegend(node)
```

То же для всех пяти слоёв — цикл, одна ячейка из пяти строк; после последней строки снова **Enter** на пустой строке:

```python
for layer in layers:
    node = legend_root.findLayer(layer)
    node.setUseLayerName(False)
    node.setName(legend_names[layer.name()])
    legend.model().refreshLayerLegend(node)
```

```python
[node.name() for node in legend_root.children()]
```

```
['Residential buildings, distance to the nearest line', 'Power lines, IDEAS 1:5000', 'Power lines, OpenStreetMap', 'Power lines, BTN', 'Municipal boundary']
```

И имена слоёв проекта — те же, что были:

```python
[layer.name() for layer in layers]
```

```
['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary']
```

Под названием слоя точек легенда сама покажет пять строк интервалов: это подписи категорий раскраски, которые мы задали, когда раскрашивали точки.

Последнее: заголовок легенды не нужен — заголовок есть у листа, — а строк в легенде десять, и в один столбец она займёт слишком много места. Сделаем два столбца:

```python
legend.setTitle("")
```

```python
legend.setColumnCount(2)
```

```python
layout.addLayoutItem(legend)
```

```python
legend.attemptMove(QgsLayoutPoint(10, 204))
```

Размер легенды мы не задаём: легенда сама считает его по своим строкам.

**Коротко:** легенда — `QgsLayoutItemLegend`, связанная с картой `setLinkedMap`; в ручном режиме `Manual` она работает с копией дерева слоёв; лишние слои убираем `removeLayer`, название строки меняем `setUseLayerName(False)` и `setName` и перестраиваем строку `refreshLayerLegend` — имя слоя в проекте при этом не меняется.

## Кирпичик 5. Масштабная линейка

Масштабная линейка — предмет `QgsLayoutItemScaleBar` (scale bar — линейка масштаба) [3]. Её тоже связывают с картой: длину отрезков она считает по масштабу этой карты.

```python
scale_bar = QgsLayoutItemScaleBar(layout)
```

Вид линейки — `"Single Box"`: полоса из чередующихся чёрных и белых отрезков.

```python
scale_bar.setStyle("Single Box")
```

```python
scale_bar.setLinkedMap(map_item)
```

Метод `applyDefaultSize` подбирает линейке разумную длину в нужных единицах. Попросим километры и посмотрим, что он выбрал:

```python
scale_bar.applyDefaultSize(Qgis.DistanceUnit.Kilometers)
```

```python
scale_bar.units(), scale_bar.unitsPerSegment(), scale_bar.numberOfSegments()
```

```
(<DistanceUnit.Kilometers: 1>, 2.5, 2)
```

Два отрезка по 2,5 километра. Считать в уме по 2,5 неудобно; сделаем три отрезка по 2 километра — линейка до 6 километров:

```python
scale_bar.setUnitsPerSegment(2)
```

```python
scale_bar.setNumberOfSegments(3)
```

`setNumberOfSegmentsLeft(0)` убирает дробные отрезки слева от нуля: они нужны, когда надо мерить доли отрезка, а нам хватает целых километров.

```python
scale_bar.setNumberOfSegmentsLeft(0)
```

Подпись единиц возле последнего числа:

```python
scale_bar.setUnitLabel("km")
```

```python
layout.addLayoutItem(scale_bar)
```

```python
scale_bar.attemptMove(QgsLayoutPoint(10, 252))
```

**Коротко:** масштабная линейка — `QgsLayoutItemScaleBar`, связанная с картой `setLinkedMap`; единицы — `applyDefaultSize(Qgis.DistanceUnit.Kilometers)`, длина отрезка — `setUnitsPerSegment`, число отрезков — `setNumberOfSegments`.

## Макет в проект

Все предметы на листе. Осталось сохранить макет в проекте. Но в проекте уже есть черновой макет с тем же именем `LineReach bands`, а два макета с одним именем диспетчер макетов не примет. Найдём старый и уберём его:

```python
old_layout = project.layoutManager().layoutByName("LineReach bands")
```

```python
old_layout.name()
```

```
'LineReach bands'
```

```python
project.layoutManager().removeLayout(old_layout)
```

```
True
```

```python
project.layoutManager().addLayout(layout)
```

```
True
```

Проверим ещё раз, что слои проекта на месте и имена их не тронуты:

```python
len(project.mapLayers()), [layer.name() for layer in layers]
```

```
(12, ['buildings_points', 'lines_btn', 'lines_osm', 'lines_ideas', 'boundary'])
```

Двенадцать слоёв, пять наших — под прежними именами. Готовый лист: **Project → Layouts → LineReach bands**.

## В файл скрипта

Соберём всё в скрипт карты для печати. Скрипт строит лист целиком, с нуля, поэтому черновой скрипт макета ему не нужен. Что в нём нового по сравнению с консолью:

- **Всё, что можно менять, — в разделе данных:** заголовок, размеры, цвета линий, названия в легенде, отрезки линейки, подписи источников.
- **Проверка входа:** у каждого слоя карты есть название в легенде.
- **Положение легенды, линейки и подписей считается от карты:** легенда — на 4 миллиметра ниже карты, линейка — на 52, подписи — на 70. Если поменять высоту карты, всё под ней сдвинется само. Сами три расстояния тоже записаны в разделе данных: `legend_below_map_mm`, `scale_bar_below_map_mm` и `credits_below_map_mm`.
- **Проверка результата:** масштаб совпадает с масштабом от руки; в легенде ровно пять наших названий; слои проекта не потеряли свои имена; подписи на листе совпадают с подписями данных; подписи не вылезают за нижнее поле.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `06_05_print_map.py`. Это **скрипт карты для печати**, так мы будем называть его до конца книги.

```python
# The map of distance bands ready to hand over: an A4 sheet with a title, the map, a legend,
# a scale bar and the attributions of every data source. Kept in the project as the layout
# "LineReach bands" and exported to output/lena_bands.pdf (the draft of the layout script is replaced).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layers
# buildings_points, lines_btn, lines_osm, lines_ideas and boundary in the project.
# Line colours: ColorBrewer, scheme Paired (colorbrewer2.org).

from pathlib import Path

from qgis.core import (Qgis, QgsFillSymbol, QgsLayoutExporter, QgsLayoutItemLabel,
                       QgsLayoutItemLegend, QgsLayoutItemMap, QgsLayoutItemScaleBar,
                       QgsLayoutPoint, QgsLayoutSize, QgsLineSymbol, QgsPrintLayout, QgsProject)

# Take the data
layout_name = "LineReach bands"
page_width_mm = 210                      # A4, portrait
page_height_mm = 297
margin_mm = 10
title_text = "Lena: residential buildings by distance to the nearest power line"
map_top_mm = 20
map_height_mm = 180
legend_below_map_mm = 4                  # from the bottom edge of the map down to the legend,
scale_bar_below_map_mm = 52              # to the scale bar
credits_below_map_mm = 70                # and to the attributions
map_layers = ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]  # the first is drawn on top
line_colours = {"lines_btn": "#1f78b4", "lines_osm": "#33a02c", "lines_ideas": "#6a3d9a"}
legend_names = {
    "buildings_points": "Residential buildings, distance to the nearest line",
    "lines_btn": "Power lines, BTN",
    "lines_osm": "Power lines, OpenStreetMap",
    "lines_ideas": "Power lines, IDEAS 1:5000",
    "boundary": "Municipal boundary",
}
km_per_segment = 2
segments = 3
credit_lines = [
    "Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21",
    "Obra derivada de BTN 2026 CC-BY 4.0 ign.es",
    "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
    "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 "
    "(Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)",
    "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 "
    "(Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)",
]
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
if sorted(legend_names) != sorted(map_layers):
    raise ValueError("every layer on the map needs a name in the legend")
print(f"layers on the map: {', '.join(map_layers)}")

# Calculate
for layer in layers:
    if layer.name() in line_colours:
        layer.renderer().setSymbol(QgsLineSymbol.createSimple({
            "color": line_colours[layer.name()],
            "width": "0.4",                  # millimetres on the map
        }))
        layer.triggerRepaint()
boundary.renderer().setSymbol(QgsFillSymbol.createSimple({
    "style": "no",                           # no fill: only the outline
    "outline_color": "#000000",
    "outline_width": "0.4",
}))
boundary.triggerRepaint()

manager = project.layoutManager()
old_layout = manager.layoutByName(layout_name)
if old_layout:
    manager.removeLayout(old_layout)
    print(f"the old layout {layout_name} removed from the project")
layout = QgsPrintLayout(project)
layout.initializeDefaults()
layout.setName(layout_name)
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(page_width_mm, page_height_mm))

title = QgsLayoutItemLabel(layout)
title.setText(title_text)
title_format = title.textFormat()
title_format.setSize(12)                 # points
title.setTextFormat(title_format)
layout.addLayoutItem(title)
title.attemptMove(QgsLayoutPoint(margin_mm, margin_mm))
title.adjustSizeToText()

map_width_mm = page_width_mm - 2 * margin_mm
map_item = QgsLayoutItemMap(layout)
map_item.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm))
map_item.attemptResize(QgsLayoutSize(map_width_mm, map_height_mm))
map_item.setLayers(layers)
map_item.zoomToExtent(boundary.extent())
layout.addLayoutItem(map_item)

legend = QgsLayoutItemLegend(layout)
legend.setLinkedMap(map_item)
legend.setSyncMode(Qgis.LegendSyncMode.Manual)
legend_root = legend.model().rootGroup()
for layer in project.mapLayers().values():
    if layer not in layers:
        legend_root.removeLayer(layer)
for layer in layers:
    node = legend_root.findLayer(layer)
    node.setUseLayerName(False)          # the legend gets its own name; the layer keeps its name
    node.setName(legend_names[layer.name()])
    legend.model().refreshLayerLegend(node)  # rebuild the lines of this layer in the legend
legend.setTitle("")
legend.setColumnCount(2)
layout.addLayoutItem(legend)
legend.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + legend_below_map_mm))

scale_bar = QgsLayoutItemScaleBar(layout)
scale_bar.setStyle("Single Box")
scale_bar.setLinkedMap(map_item)
scale_bar.applyDefaultSize(Qgis.DistanceUnit.Kilometers)
scale_bar.setUnitsPerSegment(km_per_segment)
scale_bar.setNumberOfSegments(segments)
scale_bar.setNumberOfSegmentsLeft(0)
scale_bar.setUnitLabel("km")
layout.addLayoutItem(scale_bar)
scale_bar.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + scale_bar_below_map_mm))

credits = QgsLayoutItemLabel(layout)
credits.setText("\n".join(credit_lines))
credits_format = credits.textFormat()
credits_format.setSize(7)                # points
credits.setTextFormat(credits_format)
layout.addLayoutItem(credits)
credits.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + credits_below_map_mm))
credits.adjustSizeToText()
manager.addLayout(layout)

# Check the result
expected_scale = max(boundary.extent().width() / (map_width_mm / 1000),
                     boundary.extent().height() / (map_height_mm / 1000))
if abs(map_item.scale() - expected_scale) > 1:
    raise ValueError(f"scale 1:{map_item.scale():.0f}, expected 1:{expected_scale:.0f}")
shown = [node.name() for node in legend.model().rootGroup().children()]
if sorted(shown) != sorted(legend_names.values()):
    raise ValueError(f"the legend shows {shown}")
for name in map_layers:
    if not project.mapLayersByName(name):
        raise ValueError(f"the layer {name} has lost its name in the project")
if credits.text().split("\n") != credit_lines:
    raise ValueError("the attributions on the sheet are not the attributions of the data")
bottom_mm = credits.positionWithUnits().y() + credits.sizeWithUnits().height()
if bottom_mm > page_height_mm - margin_mm:
    raise ValueError(f"the attributions end at {bottom_mm:.0f} mm, below the margin")
print(f"layout {layout.name()}: map {map_width_mm} x {map_height_mm} mm, scale 1:{round(map_item.scale())}")
print(f"legend: {len(shown)} entries; scale bar: {segments} x {km_per_segment} km; "
      f"attributions: {len(credit_lines)} lines, end at {bottom_mm:.0f} mm")

# Save
result = QgsLayoutExporter(layout).exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
if result != QgsLayoutExporter.Success:
    raise ValueError(f"the PDF was not written: {result}")
print(f"saved: {pdf_file.name}, {pdf_file.stat().st_size // 1024} KB")
```

Строки, которых в консоли не было:

| Строка | Что делает |
|---|---|
| `if layer.name() in line_colours:` | знак линии ставим только тем слоям, у которых в словаре цветов есть цвет, — трём слоям линий |
| `layer.triggerRepaint()` | просит QGIS перерисовать слой в окне карты новым знаком |
| `"Origen ... CC BY 4.0 "` и `"(Líneas ...)"` на двух строках | две строки в кавычках подряд Python склеивает в одну: так длинная подпись помещается в ширину экрана |
| `map_top_mm + map_height_mm + legend_below_map_mm` | верх легенды: нижний край карты плюс расстояние из раздела данных, 4 миллиметра |
| `credits.text().split("\n") != credit_lines` | `split("\n")` режет текст надписи обратно на строки; их сравниваем со списком подписей |
| `credits.positionWithUnits().y() + credits.sizeWithUnits().height()` | где на листе кончаются подписи: верх надписи плюс её высота |

## Запускаем

Сохраняем скрипт карты для печати (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
layers on the map: buildings_points, lines_btn, lines_osm, lines_ideas, boundary
the old layout LineReach bands removed from the project
layout LineReach bands: map 190 x 180 mm, scale 1:149118
legend: 5 entries; scale bar: 3 x 2 km; attributions: 5 lines, end at 285 mm
saved: lena_bands.pdf, 734 KB
```

Вторая строка — скрипт убрал макет, который мы собрали в консоли, и построил его заново. Масштаб 1:149 118, пять названий слоёв в легенде, линейка из трёх отрезков по 2 километра, пять строк подписей кончаются на 285 миллиметрах. Размер файла может немного отличаться: он зависит от шрифтов в системе. Сохраним проект (**Project → Save**): в нём теперь и готовый макет, и новые знаки линий и границы.

## Проверяем результат вторым способом

**Что лежит на листе.** Возьмём сохранённый макет из проекта и перечислим, предметы каких видов на нём лежат. `type(item).__name__` — имя вида предмета:

```python
saved_layout = QgsProject.instance().layoutManager().layoutByName("LineReach bands")
```

```python
items = [type(item).__name__ for item in saved_layout.items()]
```

```python
sorted(items)
```

```
['QGraphicsRectItem', 'QgsLayoutItemLabel', 'QgsLayoutItemLabel', 'QgsLayoutItemLegend', 'QgsLayoutItemMap', 'QgsLayoutItemPage', 'QgsLayoutItemScaleBar']
```

Две надписи, легенда, карта, масштабная линейка. `QgsLayoutItemPage` — сама страница, а `QGraphicsRectItem` — служебный прямоугольник сетки страницы: в нём QGIS рисует вспомогательную сетку в окне макета, когда она включена; в PDF его нет [8].

**Масштаб и линейка — от руки.** Возьмём из макета карту и линейку. `isinstance(item, QgsLayoutItemMap)` отвечает `True`, если предмет — карта:

```python
scale_bars = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemScaleBar)]
```

```python
maps = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemMap)]
```

```python
round(maps[0].scale())
```

```
149118
```

От руки: карта 190 на 180 миллиметров, 0,190 и 0,180 метра. Разделим ширину и высоту муниципалитета в метрах на ширину и высоту карты в метрах:

```python
round(boundary.extent().width() / 0.190), round(boundary.extent().height() / 0.180)
```

```
(117480, 149118)
```

По ширине муниципалитет поместился бы при 1:117 480, по высоте нужен 1:149 118. Берём больший знаменатель — 1:149 118, ровно как у QGIS.

Связана ли линейка именно с этой картой, и какие у неё отрезки:

```python
scale_bars[0].linkedMap() == maps[0], scale_bars[0].units(), scale_bars[0].unitsPerSegment(), scale_bars[0].numberOfSegments()
```

```
(True, <DistanceUnit.Kilometers: 1>, 2.0, 3)
```

Связана, километры, три отрезка по 2. Сколько миллиметров на листе должен занять один отрезок? 2 километра — это 2000 метров, при масштабе 1:149 118 на листе это 2000 / 149 118 метра; умножим на 1000 — миллиметры:

```python
round(2000 / maps[0].scale() * 1000, 1)
```

```
13.4
```

13,4 миллиметра на отрезок, вся линейка — около 40 миллиметров. Приложим линейку к распечатке или измерим в программе для PDF при масштабе 100 %: отрезок от 0 до 2 будет 13–14 миллиметров.

**Легенда.** Названия строк легенды в сохранённом макете:

```python
legends = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemLegend)]
```

```python
[node.name() for node in legends[0].model().rootGroup().children()]
```

```
['Residential buildings, distance to the nearest line', 'Power lines, IDEAS 1:5000', 'Power lines, OpenStreetMap', 'Power lines, BTN', 'Municipal boundary']
```

Пять наших названий.

**Подписи.** Первая строка каждой надписи на листе:

```python
labels = [item for item in saved_layout.items() if isinstance(item, QgsLayoutItemLabel)]
```

```python
[label.text().split("\n")[0] for label in labels]
```

```
['Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21', 'Lena: residential buildings by distance to the nearest power line']
```

Подписи источников и заголовок. А то, что все пять строк подписей совпадают с подписями данных слово в слово, скрипт уже проверил сам.

**Глазами.** Откроем `output/lena_bands.pdf`. Наверху — заголовок. Карта: граница муниципалитета чёрным контуром без заливки, линии BTN синие, OpenStreetMap зелёные, IDEAS фиолетовые, поверх — точки зданий в цветах интервалов. Под картой — легенда в два столбца: слева пять интервалов, справа три карты линий и граница. Ниже — линейка 0–2–4–6 km и пять строк подписей источников.

```{figure} ../images/ch06-05-print-map.png
:alt: Готовый PDF карты интервалов: вертикальный лист A4 с заголовком, картой муниципалитета Lena (жилые здания — точки в цветах интервалов, линии BTN, OpenStreetMap и IDEAS разными цветами, граница муниципалитета), легендой в два столбца, масштабной линейкой и подписями источников. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Готовый PDF карты интервалов: вертикальный лист A4 с заголовком, картой муниципалитета Lena (жилые здания — точки в цветах интервалов, линии BTN, OpenStreetMap и IDEAS разными цветами, граница муниципалитета), легендой в два столбца, масштабной линейкой и подписями источников. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Это интересно

Почему подписи источников звучат так по-разному и почему их нельзя сократить до одного «источники: кадастр, IGN, OSM»? Каждую подпись диктуют условия, на которых выданы её данные.

Линии BTN и линии IDEAS выданы под лицензией Creative Commons Attribution 4.0, CC BY 4.0. Её главное условие — то, что стоит в её названии, attribution, указание авторства: кто делится данными, тот должен сохранить имя автора, указать, что данные изменены, если они изменены, и дать ссылку на лицензию [6]. Поэтому подпись BTN начинается со слов «Obra derivada», производная работа: мы не показываем BTN как есть, мы её обработали. OpenStreetMap выдаёт данные под другой лицензией, Open Database License, и просит подпись «© OpenStreetMap contributors» со ссылкой на страницу авторских прав [4]. А кадастр ставит своё условие: называть Dirección General del Catastro автором и владельцем данных [1].

Поэтому на листе пять строк, а не одна. Каждая выполняет условие своего источника, и если её убрать, использование данных станет нарушением, даже если всё остальное сделано правильно.

## Секреты программиста

**Знак семьи `createSimple`.** Точки, линии и площади — три знака одной семьи: `QgsMarkerSymbol`, `QgsLineSymbol`, `QgsFillSymbol`. У всех один метод `createSimple` со словарём свойств; свойства зависят от вида: у точки — форма и размер, у линии — толщина, у площади — заливка и контур.

**Ручной режим легенды — до любых изменений.** Пока легенда не в ручном режиме, её дерево — это дерево слоёв самого проекта. Всё, что мы уберём из него или переименуем, уберётся и переименуется в проекте. Поэтому сначала `setSyncMode(Qgis.LegendSyncMode.Manual)`, потом корень берём заново, и только потом меняем.

**Название в легенде — не имя слоя.** Имя слоя знают наши скрипты: по нему они слой и ищут. Название в легенде видит тот, кто смотрит на карту. Это две разные вещи, и `setUseLayerName(False)` их разделяет.

**Всё под картой отсчитывается от карты.** Положение легенды, линейки и подписей в скрипте записано через `map_top_mm + map_height_mm`: от нижнего края карты. Стоит поменять высоту карты — и всё ниже сдвинется само, ничего не налезет.

## Новые термины

| Термин | Что значит |
|---|---|
| `QgsLineSymbol.createSimple(свойства)` | знак для линий: цвет, толщина в миллиметрах |
| `QgsFillSymbol.createSimple(свойства)` | знак для площадей: заливка (`"style": "no"` — без заливки), цвет и толщина контура |
| `renderer().setSymbol(знак)` | ставит знак слою с раскраской одним знаком |
| надпись, `QgsLayoutItemLabel(макет)` | текст на листе: `setText`, `textFormat()`, `setTextFormat`, `adjustSizeToText` |
| пункт (point) | единица размера букв: 1/72 дюйма, около 0,35 миллиметра |
| `"\n".join(список)` | склеивает строки списка в одну, каждую с новой строки |
| легенда, `QgsLayoutItemLegend(макет)` | объясняет знаки карты; связывается с картой `setLinkedMap` |
| ручной режим легенды, `setSyncMode(Qgis.LegendSyncMode.Manual)` | легенда работает со своей копией дерева слоёв, а не с деревом проекта |
| узел слоя, `findLayer(слой)` | строка дерева слоёв, которая относится к этому слою |
| `setUseLayerName(False)`, `setName(название)` | своё название узла вместо имени слоя; имя слоя не меняется |
| `refreshLayerLegend(узел)` | перестраивает строки легенды для этого слоя |
| масштабная линейка, `QgsLayoutItemScaleBar(макет)` | линейка масштаба, связанная с картой; `setUnitsPerSegment`, `setNumberOfSegments`, `setUnitLabel` |
| `isinstance(предмет, вид)` | `True`, если предмет этого вида |

## Возможные ошибки

**Легенда показывает все двенадцать слоёв проекта.** Легенду не перевели в ручной режим или не убрали лишние слои. Новая легенда, связанная с картой, без ручного режима:

```python
test_legend = QgsLayoutItemLegend(saved_layout)
```

```python
test_legend.setLinkedMap(maps[0])
```

```python
len(test_legend.model().rootGroup().children())
```

```
12
```

Двенадцать строк: связь с картой сама по себе слои не отбирает. Ручной режим, затем `removeLayer` для лишних.

**После скрипта в проекте «пропал» слой, а другой скрипт пишет `ValueError: the project has no layer lines_btn`.** Узел слоя переименовали без `setUseLayerName(False)`: `setName` у узла, который показывает имя слоя, меняет имя самого слоя [3]. Слой на месте, но под именем «Power lines, BTN», и по старому имени его не найти. Вернуть имя: правый щелчок по слою в панели **Layers** → **Rename Layer** и прежнее имя. В скрипте карты для печати эта ловушка закрыта, а проверка результата остановит скрипт, если какой-то слой потеряет имя.

**В легенде у линий имена слоёв, а не наши названия.** Названия поменяли, а строки легенды не перестроили. После `setName` нужен `legend.model().refreshLayerLegend(node)`.

**Линейка показывает метры и цифры налезают друг на друга.** `applyDefaultSize()` без единиц подбирает линейку в метрах. Передаём единицы явно: `applyDefaultSize(Qgis.DistanceUnit.Kilometers)`, и только после этого задаём отрезки.

## Проверьте на своих данных

Скрипт карты для печати работает для любого муниципалитета, где есть слой точек, слои линий и слой границы. На своих данных посмотрите на три вещи.

**Помещается ли легенда.** В легенде десять строк в два столбца. Если интервалов у вас больше или названия длиннее, легенда станет выше и может налезть на линейку. Посмотрите на лист в окне макета (**Project → Layouts → LineReach bands**) и при необходимости сдвиньте линейку и подписи ниже: в разделе данных скрипта это два числа, `scale_bar_below_map_mm` и `credits_below_map_mm`. Если подписи при этом выйдут за нижнее поле, проверка результата остановит скрипт; тогда уменьшите высоту карты `map_height_mm`: всё под картой поднимется вместе с её нижним краем.

**Удобна ли линейка.** Три отрезка по 2 километра хороши для муниципалитета размером в 20–30 километров. Для маленького муниципалитета возьмите отрезки по 500 метров, для большого — по 5 километров: линейка на листе должна быть длиной в несколько сантиметров.

**Все ли подписи ваши.** Если у вас другие данные — например, нет линий IDEAS, или граница из другого источника, — список подписей в разделе данных должен совпадать с вашими источниками строка в строку. Подпись источника, которого нет на карте, так же неверна, как отсутствие подписи.

## Три вопроса

1. Почему знаки линий и границы задают до легенды, а не после?

:::{dropdown} Ответ
Легенда показывает те знаки, которые есть у слоёв. Если сначала собрать легенду, а потом поменять знаки, в легенде будут старые случайные цвета, а на карте новые, и легенда будет объяснять не ту карту.
:::

2. Почему для трёх карт линий взяты цвета разного оттенка, а для интервалов — цвета от тёмно-красного к жёлтому?

:::{dropdown} Ответ
Интервалы — ступени одной величины, расстояния: тёмное и тёплое значит «ближе», и порядок цветов читается как порядок величин. Три карты линий — три источника без порядка, ни один не «больше» другого, поэтому цвета различаются оттенком, а не светлотой.
:::

3. Почему в легенде нельзя просто переименовать узел слоя `setName`, а нужно сначала `setUseLayerName(False)`?

:::{dropdown} Ответ
Узел, который показывает имя слоя, при `setName` меняет имя самого слоя в проекте. Тогда скрипты, которые ищут слой по имени, перестанут его находить. `setUseLayerName(False)` даёт узлу своё название, а имя слоя оставляет прежним.
:::

## Три задания

1. Сколько миллиметров на листе занимает один километр при масштабе нашей карты? Карта из макета — `maps[0]`.

:::{dropdown} Ответ
```python
round(1000 / maps[0].scale() * 1000, 1)
```

```
6.7
```

6,7 миллиметра: 1000 метров делим на знаменатель масштаба и переводим метры листа в миллиметры. Отрезок линейки в 2 километра — вдвое больше, 13,4 миллиметра.
:::

2. Какой масштаб получился бы, если положить карту на горизонтальный лист A4 — 297 на 210 миллиметров — с полями по 10 миллиметров и без места под легенду? Слой границы — `boundary`.

:::{dropdown} Ответ
Карта займёт 297 − 20 = 277 миллиметров в ширину и 210 − 20 = 190 в высоту.

```python
round(max(boundary.extent().width() / 0.277, boundary.extent().height() / 0.190))
```

```
141270
```

1:141 270 — мельче, чем на вертикальном листе без легенды, 1:117 480. Для вытянутого с севера на юг муниципалитета вертикальный лист выгоднее.
:::

3. Сколько объектов в слое линий BTN?

:::{dropdown} Ответ
```python
QgsProject.instance().mapLayersByName("lines_btn")[0].featureCount()
```

```
57
```

57 объектов. Слой по-прежнему находится по имени `lines_btn`: легенда получила своё название, а имя слоя не изменилось.
:::

## Источники

1. Dirección General del Catastro, лента ATOM зданий INSPIRE, элемент `<rights>` (условие: указывать Dirección General del Catastro как автора и владельца данных). <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml>
2. QGIS User Guide 4.4, Laying out the maps: Map Items — Label, Legend, Scale Bar. <https://docs.qgis.org/4.4/en/docs/user_manual/print_composer/composer_items/index.html> (открыто 22.12.2026).
3. QGIS Python API 4.4: `QgsLineSymbol` <https://qgis.org/pyqgis/4.4/core/QgsLineSymbol.html> ; `QgsFillSymbol` <https://qgis.org/pyqgis/4.4/core/QgsFillSymbol.html> ; `QgsLayoutItemLabel` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemLabel.html> ; `QgsLayoutItemLegend` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemLegend.html> ; `QgsLayoutItemScaleBar` <https://qgis.org/pyqgis/4.4/core/QgsLayoutItemScaleBar.html> ; `QgsLayerTreeLayer` (`setName`: «Sets the layer's name»; `setUseLayerName`) <https://qgis.org/pyqgis/4.4/core/QgsLayerTreeLayer.html> (открыто 22.12.2026).
4. OpenStreetMap, Copyright and License: подпись «© OpenStreetMap contributors», лицензия ODbL. <https://www.openstreetmap.org/copyright>
5. C. Brewer, M. Harrower, ColorBrewer 2.0: качественная схема Paired. <https://colorbrewer2.org/> (открыто 22.12.2026).
6. Creative Commons, Attribution 4.0 International, юридический текст, раздел 3(a): условия указания авторства. <https://creativecommons.org/licenses/by/4.0/legalcode>
7. Ответы кода получены у нас 22.12.2026 в QGIS 4.4.0 (macOS) на слое точек (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026; линии IDEAS 1:5000). Ячейки, добавленные позже, выполнены там же 27.12.2026.
8. QGIS, исходный код, ветка `release-4_4`, `src/core/layout/qgslayoutitempage.cpp`: класс `QgsLayoutItemPageGrid`, наследник `QGraphicsRectItem`, рисует сетку страницы и только в окне макета. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/layout/qgslayoutitempage.cpp> (открыто 27.12.2026).
