---
title: "Интервалы расстояния и таблица по приходам"
---

## Где мы остановились

У каждого жилого здания Lena теперь есть расстояние до ближайшей линии. Слой расстояний — 4183 здания, у каждого число жилищ (`numberOfDwellings`), расстояние от стены до оси ближайшей линии в метрах (`distance_m`), карта, с которой эта линия (`line_source`), и её класс напряжения (`voltage_class`). Слой приходов — 24 прихода Lena, у каждого код (`code`), название (`topo_ofi`), число жилых зданий (`count`) и число жилищ (`sum`). Эти итоги по приходам открытые: их видно на карте приходов. Все слои в EPSG:25830, в метрах.

В задании инструмента записаны результаты, которые он отдаёт. Два из них — результаты первой версии [1]:

- **результат 1** — жилые здания с расстоянием, интервалом расстояния и числом жилищ (время доезда добавится позже);
- **результат 3** — таблица по частям муниципалитета, у нас по приходам. В задании у неё два вида, GeoPackage и CSV; сейчас это файл CSV, а слой GeoPackage с теми же итогами появится позже.

Расстояние у зданий уже есть. Не хватает двух вещей. Первая — интервала: в задании дома раскладываются не по метрам, а по пяти интервалам расстояния, потому что ошибка положения линии на карте — метры. Вторая — самой таблицы, причём такой, которую можно опубликовать. Слой с каждым домом остаётся у того, кто запускает инструмент, а наружу идут только итоги по территориям, и итоги, за которыми стоит меньше пяти жилых зданий, не показываются [1, 2].

Сегодня мы дадим каждому зданию его интервал, соберём таблицу «приход × интервал» и спрячем в ней числа так, чтобы их нельзя было ни прочитать, ни получить вычитанием из итога строки или столбца.

Файлы и слои урока. Три имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `buildings_distance` | **слой расстояний** | жилые здания Lena с расстоянием, картой и классом ближайшей линии, из файла зданий `output/buildings.gpkg` |
| слой `parishes` | **слой приходов** | 24 прихода Lena с итогами, из файла приходов `output/parishes.gpkg` |
| `config/distance_bands.csv` в папке инструмента `linereach` | **файл интервалов** | файл настроек: границы и подписи пяти интервалов расстояния |
| `scripts/linereach_core.py` | **ядро** | наши правила на чистом Python; сегодня в него добавится одна функция |
| `scripts/06_02_bands_table.py` | **скрипт таблицы** | новый скрипт: интервал каждого здания и таблица по приходам |
| слой `buildings_bands` | **слой интервалов** | новый слой в файле зданий: слой расстояний и интервал каждого здания; это результат 1 |
| `output/table_by_parish.csv` | **таблица по приходам** | новый файл: жилые здания и жилища в каждом приходе и интервале, малые числа скрыты; это результат 3 |

## Где мы в проекте

Напомним весь путь, чтобы видеть, зачем нужен сегодняшний шаг.

LineReach отвечает на один вопрос: какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Инструмент считает последствия, а не вероятность аварии: где упавшее на линию дерево, оборванный провод или пожар от линии заденут дома и сколько ехать до них пожарной машине. Это нужно тем, кто действует заранее: распределительной компании — какие участки линий осматривать и расчищать первыми, пожарной службе и 112 — какие дома у линий далеко от помощи, муниципалитету — где на его территории таких домов много.

Работа идёт версиями. Первая версия, 0.1, отвечает на первую половину вопроса: кто живёт рядом с линиями. Для неё у нас уже есть три карты линий Lena и их сравнение, жилые здания кадастра с числом жилищ, приходы и расстояние от каждого здания до ближайшей линии. Сегодня мы превращаем расстояние в два результата первой версии: слой, где у каждого здания есть интервал расстояния, и таблицу по приходам. Дальше — карта этих результатов и проверка расстояний по ортофото. Тогда версия 0.1 будет готова. Вторую половину вопроса, время доезда помощи, инструмент получит в следующих версиях.

Параллельно идёт исследование LineReach study, его план зарегистрирован заранее [2]. Сегодняшние числа нужны и ему. Доля жилищ ближе 25 метров к линии — это мера, которую исследование посчитает для всех 78 муниципалитетов Asturias и сравнит с вызовами 112 о деревьях на линиях, оборванных проводах и отключениях. А таблица жилищ по приходам, где скрыты клетки меньше чем с пятью зданиями, прямо названа в плане среди разведочных результатов для Lena и Cabrales. Lena в исследовании — разведочный муниципалитет: на нём мы строим и отлаживаем метод, а его числа доказательством не считаются.

## Кому что отдаёт инструмент

Сегодня мы будем скрывать часть чисел, и сразу может возникнуть вопрос: если инструмент должен показать, какие дома под угрозой, зачем что-то скрывать? Ответ в том, что у инструмента два разных результата для двух разных получателей.

```
                     LineReach
                    /         \
      buildings_bands          table_by_parish.csv
      (result 1)               (result 3)
      every building,          totals by parish,
      nothing hidden           small numbers hidden
            |                          |
      112, fire service,       book, website, paper,
      distribution company,    open tables:
      municipality:            anyone
      who acts
```

Схема читается так. Из инструмента выходят две ветки.

Левая ветка — слой интервалов, результат 1. В нём каждое жилое здание: где оно стоит, сколько в нём жилищ, сколько метров до линии, в каком интервале расстояния, с какой карты ближайшая линия и какого она класса напряжения. В нём ничего не скрыто. Этот слой остаётся у того, кто запускает инструмент: у пожарной службы и 112, у распределительной компании, у муниципалитета. Это те, кто будет действовать, и им нужен каждый дом. В задании инструмента так и записано: пожарная служба и 112 работают на уровне зданий, распределительная компания — на уровне участков линий [1].

Правая ветка — таблица по приходам, результат 3. Это то, что уходит наружу: в книгу, на сайт, в статью, в открытые таблицы, то есть к кому угодно. Здесь числа, за которыми стоит меньше пяти жилых зданий, не показываются. В задании получателем результата 3 назван муниципалитет: итоги по частям территории нужны ему [1]. Но таблица, в которой малые числа скрыты, годится и для открытой публикации, поэтому на схеме её получатель шире.

Почему наружу нельзя отдавать всё? Причин три.

Первая — конкретные дома. Клетка «такой-то приход, ближе 10 метров к линии: 2 здания, 3 жилища» в маленькой деревне указывает на конкретные дома и конкретные семьи. Кто знает деревню, поймёт, о ком речь. Сосед, страховая компания, покупатель дома прочтут это как «эти дома в опасной зоне». Метить чужие дома публично мы не вправе.

Вторая — обязательство исследования. В плане, зарегистрированном ещё до расчётов, записано: в публикациях только итоги по территориям, значения для клетки или части муниципалитета меньше чем с пятью зданиями не показываются [2]. Рецензент статьи проверит, выполнено ли это.

Третья — безопасность сети. Открытая подробная карта «здесь дома стоят под линиями» полезна не только спасателям. Поэтому в том же плане записано, что исследование не составляет рейтинг объектов сети по уязвимости [2].

Публике при этом остаётся главное — масштаб: сколько жилищ в Lena стоит у линий и в каких приходах их много. Адресов публика не видит. Адреса видят те, кто будет действовать.

## Подготовка: два слоя и ядро

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_distance', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужны `buildings_distance` и `parishes`. Если слоя расстояний нет, запускаем скрипт расстояний `scripts/06_01_distance.py`; если нет слоя приходов — скрипт приходов `scripts/05_09_parishes.py`. Потом сохраняем проект (**Project → Save**).

Возьмём оба слоя по именам:

```python
buildings = QgsProject.instance().mapLayersByName("buildings_distance")[0]
```

```python
parishes = QgsProject.instance().mapLayersByName("parishes")[0]
```

Спросим у каждого число объектов и систему координат:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [buildings, parishes]]
```

```
[('buildings_distance', 4183, 'EPSG:25830'), ('parishes', 24, 'EPSG:25830')]
```

И какие у них поля:

```python
buildings.fields().names()
```

```
['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class']
```

```python
parishes.fields().names()
```

```
['fid', 'code', 'topo_ofi', 'count', 'sum']
```

`localId` — кадастровый номер здания, `distance_m` — расстояние, `numberOfDwellings` — жилища. У приходов `code` — код прихода, `topo_ofi` — официальное название, `count` и `sum` — жилые здания и жилища прихода.

Подключим ядро. Покажем консоли папку `scripts` и импортируем модуль:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

`sys.path` — список папок, где Python ищет модули; `homePath()` — папка проекта, у нас `linereach_lena`. После `import` всё, что лежит в ядре, доступно через `core.`.

## Что мы хотим узнать

Сколько жилых зданий и жилищ в каждом приходе Lena стоит в каждом интервале расстояния от линии, и какие из этих чисел можно публиковать.

Картина урока:

```
buildings_distance (distance_m)                 parishes (code)
        |                                              |
        | band_for_distance (core)                     |
        v                                              |
   band of every building  ---- join by location ------+
        |
        v
   cells: (parish, band) -> [buildings, dwellings]
        |
        | cells_to_hide (core): small numbers, and numbers that subtraction would give
        v
   table_by_parish.csv (result 3)        layer buildings_bands (result 1)
```

Схема читается сверху вниз. Слева наверху — слой расстояний: у каждого жилого здания есть расстояние до ближайшей линии. Правило ядра `band_for_distance` превращает это расстояние в номер интервала. Справа — слой приходов с кодом каждого прихода. Соединение по месту приписывает каждому зданию его приход. Дальше здания раскладываются по клеткам таблицы: клетка — пара «приход, интервал», и в ней два числа, здания и жилища. Функция ядра `cells_to_hide` отмечает клетки, которые нельзя показывать: малые числа и те, что можно получить вычитанием из итогов. Внизу два результата. Слева — таблица по приходам `table_by_parish.csv`, результат 3, где эти клетки скрыты. Справа — слой интервалов `buildings_bands`, результат 1, с каждым зданием: он остаётся у того, кто запускает инструмент.

По шагам:

1. **Интервал одного здания.** Правило интервалов уже есть в ядре; проверим его на одном здании и на границах.
2. **Интервал каждого здания.** То же правило в цикле.
3. **Приход каждого здания.** Здания получают код своего прихода.
4. **Клетки таблицы.** Здания и жилища считаем по парам «приход, интервал».
5. **Какие числа нельзя публиковать.** Маленькие — и те, что вычисляются вычитанием из открытых итогов.
6. **Правило — в ядро.** Новая функция ядра решает, какие клетки скрыть.

Новое умение урока — таблица для публикации, в которой малые числа скрыты так, что их нельзя получить вычитанием из итога строки или столбца. Правило, какие клетки скрыть, — расчёт без карты, поэтому оно уходит в ядро. Слой QGIS делает то, для чего нужна карта: находит приход каждого здания.

Проверка урока: другой инструмент QGIS, `native:statisticsbycategories`, считает здания и жилища по интервалам своим способом, а суммы по приходам сверяются с итогами слоя приходов.

## Данные урока

Новых данных нет: работаем со слоем расстояний (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026) и слоем приходов (служба IDEAS, слой Parroquias), все в EPSG:25830. Подписи:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)
```

## Кирпичик 1. Интервал одного здания

Интервалы записаны в файле интервалов в папке инструмента `linereach`. Папка инструмента лежит рядом с рабочей папкой, поэтому путь строим от папки проекта: `parent` — папка выше, то есть та, где лежат обе.

```python
bands_file = Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv"
```

Функция ядра `read_bands` читает файл, проверяет его и отвечает списком интервалов:

```python
bands = core.read_bands(bands_file)
```

```python
len(bands), bands[0]
```

```
(5, DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors'))
```

Пять интервалов. Каждый — объект класса `DistanceBand` из ядра: номер `band`, нижняя граница `from_m`, верхняя `to_m` и подпись `label`. Все пять:

| `band` | `from_m` | `to_m` | `label` |
|---|---|---|---|
| 1 | 0 | 10 | under or beside the conductors |
| 2 | 10 | 25 | very close |
| 3 | 25 | 50 | close |
| 4 | 50 | 100 | near |
| 5 | 100 | нет | beyond 100 m |

Правило интервалов: нижняя граница входит в интервал, верхняя нет. Дом ровно в 10 метрах попадает во второй интервал, а не в первый. Так каждый дом попадает ровно в один интервал. У последнего интервала верхней границы нет.

Возьмём первое здание слоя расстояний:

```python
first = next(buildings.getFeatures())
```

```python
first["distance_m"], first["numberOfDwellings"]
```

```
(15.7, 2)
```

15,7 метра, два жилища. Его интервал даёт функция ядра `band_for_distance`: она получает расстояние и список интервалов и отвечает номером интервала:

```python
core.band_for_distance(first["distance_m"], bands)
```

```
2
```

Интервал 2, от 10 до 25 метров. Проверим правило на границах: ноль, чуть меньше десяти и ровно десять.

```python
core.band_for_distance(0, bands), core.band_for_distance(9.99, bands), core.band_for_distance(10, bands)
```

```
(1, 1, 2)
```

Ноль — первый интервал, 9,99 — тоже первый, 10 — уже второй. Правило работает так, как записано в задании.

Одно замечание о точности. Поле `distance_m` хранит расстояние до сантиметра, и интервал мы берём по этому числу. Дом в 9,996 метра записан как 10,00 и попадёт во второй интервал. Полсантиметра ничего не значат рядом с ошибкой положения линий на карте: у BTN заявлено до 5 метров, у OpenStreetMap заявленной точности нет.

**Коротко:** `core.read_bands` даёт пять интервалов из файла интервалов, `core.band_for_distance` — номер интервала для расстояния; нижняя граница входит, верхняя нет.

## Кирпичик 2. Интервал каждого здания

Теперь то же для всех зданий. Ответы сложим в словарь: ключ — кадастровый номер, значение — интервал. Кадастровый номер у здания один во всех слоях, поэтому по нему ответ всегда найдёт своё здание.

```python
building_band = {b["localId"]: core.band_for_distance(b["distance_m"], bands) for b in buildings.getFeatures()}
```

Это словарь, собранный в цикле: для каждого здания `b` слоя ключом идёт `b["localId"]`, значением — интервал его расстояния.

```python
len(building_band)
```

```
4183
```

Интервал у каждого из 4183 зданий. Сколько зданий в каждом интервале? В ядре для этого есть функция `count_by_band`: она получает список интервалов, по одному на здание, и отвечает словарём «интервал → число зданий». `values()` отдаёт значения словаря, `list` делает из них список:

```python
core.count_by_band(list(building_band.values()))
```

```
{2: 175, 3: 395, 4: 950, 1: 53, 5: 2610}
```

Порядок ключей — тот, в котором интервалы встретились в слое, на сами числа он не влияет. Расставим по порядку:

| Интервал | Расстояние | Жилых зданий |
|---|---|---|
| 1 | от 0 до 10 м | 53 |
| 2 | от 10 до 25 м | 175 |
| 3 | от 25 до 50 м | 395 |
| 4 | от 50 до 100 м | 950 |
| 5 | 100 м и дальше | 2610 |

Вместе 4183. Это разведочные числа Lena. Жилища по интервалам посчитает скрипт таблицы.

**Коротко:** словарь `building_band` хранит интервал каждого здания по кадастровому номеру; `core.count_by_band` считает здания в интервалах.

## Кирпичик 3. Приход каждого здания

Чтобы считать по приходам, каждое здание должно знать свой приход. Это задача положения: в каком приходе стоит контур здания. Для неё есть инструмент Processing `native:joinattributesbylocation`; в панели **Processing Toolbox** он называется **Join attributes by location** [3]. Он берёт слой, к которому присоединяем (`INPUT`, у нас здания), и слой, из которого берём поля (`JOIN`, у нас приходы). Каждое здание получает поля того прихода, с которым у него есть нужное отношение по положению.

Строка длинная, это одна ячейка:

```python
with_parish = processing.run("native:joinattributesbylocation", {"INPUT": buildings, "JOIN": parishes, "PREDICATE": [0], "JOIN_FIELDS": ["code", "topo_ofi"], "METHOD": 2, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Параметр | Что значит |
|---|---|
| `"INPUT": buildings` | к какому слою присоединяем: здания слоя расстояний |
| `"JOIN": parishes` | откуда берём поля: приходы |
| `"PREDICATE": [0]` | какое отношение по положению: `0` — пересекаются (intersects) |
| `"JOIN_FIELDS": ["code", "topo_ofi"]` | какие поля прихода записать зданию: код и название |
| `"METHOD": 2` | если здание пересекает два прихода, взять тот, с которым общая площадь больше: каждое здание попадает ровно в один приход |
| `"DISCARD_NONMATCHING": False` | здания без прихода не выбрасывать: они остаются с пустыми полями |
| `"PREFIX": ""` | к именам присоединённых полей ничего не добавлять |
| `"OUTPUT": "memory:"` | результат — временный слой в памяти |

```python
with_parish.featureCount(), with_parish.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'code', 'topo_ofi'])
```

Те же 4183 здания, и у каждого добавились `code` и `topo_ofi`. Сколько зданий осталось без прихода?

```python
len([f for f in with_parish.getFeatures() if f["code"] is None])
```

```
2
```

Два. Это те два жилых здания кадастра Lena, которые стоят за границей муниципалитета: за границей приходов Lena нет. Их мы не теряем, а считаем отдельной строкой таблицы, «вне приходов». Число зданий этой строки, два, мы называем: без него число зданий в таблице не сошлось бы с числом зданий слоя. А числа её жилищ в таблице не будет: за строкой меньше пяти жилых зданий, и правило задания относится к ней так же, как к любой клетке.

**Коротко:** `native:joinattributesbylocation` с `METHOD: 2` даёт каждому зданию ровно один приход; 2 здания за границей остаются без прихода и идут отдельной строкой.

## Кирпичик 4. Клетки таблицы

Таблица, которую мы хотим, выглядит так: строки — приходы, столбцы — интервалы, в каждой клетке два числа, жилые здания и жилища.

```
                    band 1   band 2   band 3   band 4   band 5
parish A           [b, d]   [b, d]   [b, d]   [b, d]   [b, d]
parish B           [b, d]   ...
...
outside every
parish             [b, d]   ...                          b: buildings, d: dwellings
```

Строк 25: 24 прихода и строка «вне приходов». Клеток 25 × 5 = 125.

Каждую клетку удобно найти по паре «код прихода, номер интервала». Пару значений в круглых скобках Python называет кортежем, и кортеж может быть ключом словаря. Значение — список из двух чисел: сколько зданий и сколько жилищ.

```
cells[("331600", 1)] = [20, 117]
        |         |      |    |
     parish     band   buildings dwellings
```

Пустой словарь:

```python
cells = {}
```

И цикл по зданиям с приходом. Это одна ячейка из четырёх строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
for f in with_parish.getFeatures():
    row = cells.setdefault((f["code"], building_band[f["localId"]]), [0, 0])
    row[0] += 1
    row[1] += f["numberOfDwellings"]
```

| Строка | Что делает |
|---|---|
| `for f in with_parish.getFeatures():` | по очереди каждое здание с приходом |
| `(f["code"], building_band[f["localId"]])` | ключ клетки: код прихода здания и его интервал из словаря `building_band` |
| `cells.setdefault(ключ, [0, 0])` | список клетки; если клетки ещё нет, сначала записать её со списком `[0, 0]` |
| `row[0] += 1` | ещё одно здание в этой клетке |
| `row[1] += f["numberOfDwellings"]` | и его жилища |

`setdefault` отдаёт тот самый список, который лежит в словаре, а не копию. Поэтому `row[0] += 1` меняет число прямо в клетке словаря.

Сколько клеток получилось?

```python
len(cells)
```

```
106
```

106 из 125. Остальные 19 клеток пусты: в этих приходах и интервалах жилых зданий нет, и цикл их ни разу не встретил.

Все ли здания и жилища попали в клетки?

```python
sum(row[0] for row in cells.values()), sum(row[1] for row in cells.values())
```

```
(4183, 8196)
```

4183 здания и 8196 жилищ, ровно столько, сколько в слое расстояний.

Посмотрим на один приход, La Pola, где стоит центр Lena. Его итоги в слое приходов:

```python
[(f["code"], f["topo_ofi"], f["count"], f["sum"]) for f in parishes.getFeatures() if f["topo_ofi"] == "POLA, LA"]
```

```
[('331600', 'POLA, LA', 966, 4550.0)]
```

И его клетки по интервалам. `cells.get(ключ, [0, 0])` отдаёт клетку, а если её нет, то `[0, 0]`:

```python
[cells.get(("331600", band), [0, 0]) for band in [1, 2, 3, 4, 5]]
```

```
[[20, 117], [27, 48], [52, 215], [136, 462], [731, 3708]]
```

Здания: 20 + 27 + 52 + 136 + 731 = 966. Жилища: 117 + 48 + 215 + 462 + 3708 = 4550. Клетки прихода складываются в его итог.

**Коротко:** словарь `cells` с ключом-кортежем «код прихода, интервал» хранит здания и жилища каждой клетки таблицы; клетки складываются в итоги приходов и муниципалитета.

## Кирпичик 5. Какие числа нельзя публиковать

Правило записано в задании и в плане исследования до всякого расчёта: число не показывается, если за ним стоит меньше пяти жилых зданий [1, 2]. Смысл простой. В клетке «приход, интервал 1» с двумя домами число жилищ рассказывает о двух конкретных домах у линии. Кто знает деревню, узнает и дома.

Клетки, где зданий меньше пяти:

```python
small = [key for key, row in cells.items() if row[0] < 5]
```

```python
len(small)
```

```
24
```

24 клетки с одним, двумя, тремя или четырьмя зданиями. И ещё 19 пустых клеток, где зданий ноль. Ноль — тоже меньше пяти, и правило в задании сформулировано именно так. Скрывать пустые клетки полезно и по сути: если пустые клетки показать нулём, а клетки с одним домом скрыть, то каждая скрытая клетка будет значить «от одного до четырёх домов». Когда скрыты и нули, по скрытой клетке нельзя сказать, есть ли там дома вообще.

Значит, скрываем 24 + 19 = 43 клетки. Хватит ли этого? Нет, и вот почему.

Итоги приходов открыты: они в слое приходов и на карте приходов. Возьмём приход Cabezón:

```python
[(f["code"], f["topo_ofi"], f["count"], f["sum"]) for f in parishes.getFeatures() if f["topo_ofi"] == "CABEZÓN"]
```

```
[('330100', 'CABEZÓN', 55, 57.0)]
```

55 жилых зданий, 57 жилищ. В каких его интервалах меньше пяти зданий?

```python
[band for band in [1, 2, 3, 4, 5] if cells.get(("330100", band), [0, 0])[0] < 5]
```

```
[1]
```

Только в интервале 1. Остальные четыре клетки Cabezón мы бы показали. Тогда любой может взять открытый итог прихода и вычесть из него четыре показанные клетки. Проверим, даст ли это скрытое число. Сами числа печатать не будем: в книге они тоже не публикуются. Спросим только, совпадёт ли.

Открытый итог жилищ прихода:

```python
parish_dwellings = [f["sum"] for f in parishes.getFeatures() if f["code"] == "330100"][0]
```

Сумма жилищ в четырёх показанных клетках:

```python
shown_dwellings = sum(cells[("330100", band)][1] for band in [2, 3, 4, 5])
```

Итог минус показанное — равно ли скрытой клетке?

```python
parish_dwellings - shown_dwellings == cells.get(("330100", 1), [0, 0])[1]
```

```
True
```

Равно. Скрытое число восстанавливается простым вычитанием, и скрывать его одним только правилом «меньше пяти» бесполезно.

Так бывает всегда, когда в строке (или в столбце) таблицы ровно одна скрытая клетка, а итог этой строки (или столбца) опубликован. У строки итог — это итог прихода. У столбца — итог интервала по всему муниципалитету, его мы тоже публикуем.

```
             band 1  band 2  band 3  band 4  band 5   total (published)
parish        [ ? ]   shown   shown   shown   shown       shown
                ^
                |   total - shown cells = the hidden cell
```

Выход: в такой строке скрыть ещё одну клетку. Тогда вычитание из итога строки даёт только сумму двух скрытых клеток, а не каждую из них. Берём самую маленькую из показанных клеток строки: она стоит меньше всего информации. Но новая скрытая клетка лежит и в своём столбце, и там может оказаться ровно одна скрытая клетка. Поэтому проверку повторяем по всем строкам и столбцам, пока не останется ни одной строки и ни одного столбца с единственной скрытой клеткой.

**Коротко:** скрываем каждую клетку, где зданий меньше пяти, пустые тоже; а пока в строке или столбце остаётся ровно одна скрытая клетка, её можно вычислить из открытого итога, и надо скрыть ещё одну.

## Кирпичик 6. Правило — в ядро

Какие клетки скрыть — это правило без карты: на входе словарь клеток, список строк, список столбцов и порог. Такие правила у нас живут в ядре. Добавим туда функцию `cells_to_hide`.

Откроем `scripts/linereach_core.py` в редакторе консоли (**Open Script…**). В комментарий об источниках наверху файла, после строк об интервалах расстояния, добавим две строки:

```python
# Small numbers: published tables hide cells with fewer than 5 residential
# buildings, and any cell whose value could be found by subtraction (specification, section 7).
```

А после функции `count_by_band` и перед функцией `segment_minutes` впишем новую функцию:

```python
def cells_to_hide(cells: dict[tuple, list[int]], rows: list, columns: list, min_buildings: int = 5) -> list[tuple]:
    """Cells of a table whose numbers are not published.

    cells: (row, column) -> [buildings, dwellings]; a cell that is not there has no buildings.
    First, every cell with fewer than min_buildings buildings is hidden.
    Then, while a row or a column has exactly one hidden cell, its value could be found
    by subtracting the shown cells from the published total, so the shown cell with
    the fewest buildings in that row or column is hidden too.
    """
    hidden = []
    for row in rows:
        for column in columns:
            if cells.get((row, column), [0, 0])[0] < min_buildings:
                hidden.append((row, column))

    lines = [[(row, column) for column in columns] for row in rows]       # one list per row
    lines += [[(row, column) for row in rows] for column in columns]      # one list per column
    changed = True
    while changed:
        changed = False
        for line in lines:
            hidden_here = [key for key in line if key in hidden]
            shown_here = [key for key in line if key not in hidden]
            if len(hidden_here) == 1 and shown_here:
                hidden.append(min(shown_here, key=lambda key: cells[key][0]))
                changed = True
    return hidden
```

Сохраним файл (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux).

Разберём по частям. Первая часть — первый шаг правила:

| Строка | Что делает |
|---|---|
| `def cells_to_hide(cells, rows, columns, min_buildings=5)` | функция получает словарь клеток, список строк (у нас коды приходов), список столбцов (номера интервалов) и порог; если порог не указан, он 5 |
| `-> list[tuple]` | подсказка: функция отвечает списком кортежей, ключей скрытых клеток |
| `hidden = []` | список скрытых клеток, пока пустой |
| два вложенных `for` | все пары «строка, столбец», то есть все 125 клеток, и пустые тоже |
| `cells.get((row, column), [0, 0])[0]` | число зданий в клетке; пустой клетки в словаре нет, и `get` даёт `[0, 0]` |
| `if ... < min_buildings: hidden.append(...)` | меньше порога — клетку скрываем |

Вторая часть — линии таблицы. Линия — это одна строка или один столбец, список ключей его клеток:

| Строка | Что делает |
|---|---|
| `lines = [[(row, column) for column in columns] for row in rows]` | список строк таблицы: для каждого прихода — пять ключей его клеток |
| `lines += [[(row, column) for row in rows] for column in columns]` | дописать к нему столбцы: для каждого интервала — 25 ключей; `+=` у списка дописывает в конец |

Третья часть — повторение, пока есть что скрывать. Здесь новое слово `while`. Цикл `for` идёт по готовому списку и знает, сколько будет шагов. Цикл `while` («пока») повторяет свои строки, пока условие верно, и сколько будет шагов, заранее неизвестно [4].

```
changed = True
while changed:            <- go on while the last pass changed something
    changed = False       <- this pass has changed nothing yet
    for every line:
        exactly one hidden cell and some shown ones?
            hide the smallest shown cell
            changed = True    <- so one more pass is needed
```

| Строка | Что делает |
|---|---|
| `changed = True` | чтобы цикл начался |
| `while changed:` | повторять, пока за прошлый проход что-то скрыли |
| `changed = False` | в начале прохода: пока ничего не скрыли |
| `hidden_here`, `shown_here` | скрытые и показанные клетки этой линии |
| `if len(hidden_here) == 1 and shown_here:` | ровно одна скрытая клетка, и есть что ещё скрыть |
| `min(shown_here, key=lambda key: cells[key][0])` | показанная клетка с наименьшим числом зданий; `lambda` — маленькая функция на месте: по ключу клетки отвечает числом её зданий |
| `changed = True` | после этого нужен ещё один проход |
| `return hidden` | когда проход ничего не изменил, все линии в порядке: отдаём список |

Почему цикл обязательно кончится? Каждый проход, который что-то меняет, скрывает хотя бы одну новую клетку, а клеток конечное число, 125. В худшем случае скрыто будет всё, и тогда менять станет нечего.

Консоль держит в памяти ту версию ядра, которую прочитала при `import`. Чтобы она прочитала исправленный файл, нужен `importlib.reload`:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../linereach_lena/scripts/linereach_core.py'>
```

Вместо `...` у каждого будет свой путь к рабочей папке.

Строки таблицы — коды 24 приходов и строка «вне приходов», у которой кода нет, `None`:

```python
codes = [f["code"] for f in parishes.getFeatures()] + [None]
```

```python
len(codes)
```

```
25
```

Какие клетки скрыть:

```python
hidden = core.cells_to_hide(cells, codes, [1, 2, 3, 4, 5])
```

```python
len(hidden)
```

```
55
```

55 клеток. Из них по первому шагу, «меньше пяти зданий»:

```python
len([key for key in hidden if cells.get(key, [0, 0])[0] < 5])
```

```
43
```

43, те самые 24 маленькие и 19 пустых. Ещё 12 клеток скрыто вторым шагом, чтобы скрытое нельзя было получить вычитанием из итога строки или столбца.

Что стало с Cabezón?

```python
[band for band in [1, 2, 3, 4, 5] if ("330100", band) in hidden]
```

```
[1, 2, 5]
```

Интервал 1 скрыт первым шагом. Откуда ещё два? Разберём по правилу.

После первого шага в строке Cabezón была одна скрытая клетка, интервал 1. Правило скрывает самую маленькую из показанных клеток строки. Какая это клетка, спросим, не печатая самих чисел:

```python
min([b for b in [2, 3, 4, 5]], key=lambda b: cells[("330100", b)][0])
```

```
2
```

Интервал 2. Теперь столбцы. Сколько клеток в каждом столбце скрыл первый шаг:

```python
{band: len([c for c in codes if cells.get((c, band), [0, 0])[0] < 5]) for band in [1, 2, 3, 4, 5]}
```

```
{1: 23, 2: 12, 3: 5, 4: 2, 5: 1}
```

В столбце интервала 5 после первого шага скрыта одна клетка, а итог интервала 5 по всей Lena мы публикуем. Это клетка строки «вне приходов»:

```python
cells.get((None, 5), [0, 0])[0] < 5
```

```
True
```

Значит, в столбце 5 надо скрыть ещё одну клетку, самую маленькую из показанных:

```python
min([c for c in codes if cells.get((c, 5), [0, 0])[0] >= 5], key=lambda c: cells[(c, 5)][0])
```

```
'330100'
```

Это Cabezón. Так у прихода скрылись интервалы 2 и 5.

Проверим главное: не осталось ли строки или столбца с единственной скрытой клеткой. Строки:

```python
[code for code in codes if len([b for b in [1, 2, 3, 4, 5] if (code, b) in hidden]) == 1]
```

```
[]
```

Столбцы:

```python
[b for b in [1, 2, 3, 4, 5] if len([code for code in codes if (code, b) in hidden]) == 1]
```

```
[]
```

Оба списка пусты. А La Pola, где домов много, правило не тронуло:

```python
[(band, cells.get(("331600", band), [0, 0]), ("331600", band) in hidden) for band in [1, 2, 3, 4, 5]]
```

```
[(1, [20, 117], False), (2, [27, 48], False), (3, [52, 215], False), (4, [136, 462], False), (5, [731, 3708], False)]
```

**Коротко:** `core.cells_to_hide` скрывает клетки меньше порога, а потом, пока в строке или столбце остаётся одна скрытая клетка, скрывает самую маленькую показанную; в таблице Lena — 55 скрытых клеток из 125.

## В файл скрипта

Соберём всё в скрипт таблицы. Что в нём нового по сравнению с консолью:

- **Поле `band` в новом слое.** Как поля слоя расстояний: `native:fieldcalculator` делает копию слоя с пустым полем, `changeAttributeValues` пишет в него интервалы одним вызовом. Тип поля `1` — целое число.
- **Приход ищем для слоя интервалов**, а интервал клетки берём из его поля `band`.
- **Строки таблицы по алфавиту.** `sorted` расставляет пары «название, код» по названию прихода; строку «вне приходов» дописываем в конец.
- **Таблица — список словарей**, один словарь на клетку: код прихода, название, номер и подпись интервала, здания, жилища и пометка `hidden`.
- **Скрытая клетка — пустые здания и жилища и `hidden` = `yes`.** Почему не написать «<5»? Порог относится к зданиям, а не к жилищам. В скрытой клетке может быть три здания и сорок жилищ, и надпись «<5» в столбце жилищ была бы неправдой.
- **Запись в CSV.** `csv.DictWriter` пишет словари строками файла [4]: `fieldnames` — имена столбцов по порядку, `writeheader()` пишет первую строку с именами, `writerows(table)` — все строки таблицы. `newline=""` при открытии файла нужен модулю `csv`, чтобы строки не разделялись лишними пустыми строками на Windows.
- **Проверки результата:** жилища всех клеток равны жилищам всех зданий; строк в таблице 25 × 5; ни в одной строке и ни в одном столбце нет единственной скрытой клетки.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `06_02_bands_table.py`. Это **скрипт таблицы**, так мы будем называть его до конца книги.

```python
# Distance band of every residential building, and the table of buildings and dwellings
# by parish and band, with the small numbers hidden so that they cannot be found again.
# Saves the layer buildings_bands to output/buildings.gpkg and the table to output/table_by_parish.csv.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers buildings_distance and parishes in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
min_buildings = 5                        # fewer residential buildings than this: the numbers are hidden
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
project_folder = Path(project.homePath())
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
buildings_file = project_folder / "output" / "buildings.gpkg"
table_file = project_folder / "output" / "table_by_parish.csv"

# Check the input
layers = {}
for name in ["buildings_distance", "parishes"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["buildings_distance"]
parishes = layers["parishes"]
bands = core.read_bands(bands_file)
print(f"buildings: {buildings.featureCount()}, parishes: {parishes.featureCount()}, bands: {len(bands)}")

# Calculate
building_band = {}                       # localId -> band
for building in buildings.getFeatures():
    band = core.band_for_distance(building["distance_m"], bands)
    if band is None:
        raise ValueError(f"no band for the distance {building['distance_m']}")
    building_band[building["localId"]] = band

buildings_bands = processing.run("native:fieldcalculator", {
    "INPUT": buildings,
    "FIELD_NAME": "band",
    "FIELD_TYPE": 1,                     # 1: whole number
    "FIELD_LENGTH": 2,
    "FIELD_PRECISION": 0,
    "FORMULA": "NULL",                   # empty for now, filled from building_band below
    "OUTPUT": "memory:",
})["OUTPUT"]
buildings_bands.setName("buildings_bands")
position = buildings_bands.fields().indexOf("band")
changes = {f.id(): {position: building_band[f["localId"]]} for f in buildings_bands.getFeatures()}
buildings_bands.dataProvider().changeAttributeValues(changes)

with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings_bands,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]

cells = {}                               # (parish code, band) -> [buildings, dwellings]
for feature in with_parish.getFeatures():
    row = cells.setdefault((feature["code"], feature["band"]), [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]

parish_rows = sorted((f["topo_ofi"], f["code"]) for f in parishes.getFeatures())
parish_rows.append(("outside every parish", None))
codes = [code for name, code in parish_rows]
band_numbers = [band.band for band in bands]
hidden = core.cells_to_hide(cells, codes, band_numbers, min_buildings)

table = []                               # one row per parish and band
for parish_name, code in parish_rows:
    for band in bands:
        n_buildings, n_dwellings = cells.get((code, band.band), [0, 0])
        is_hidden = (code, band.band) in hidden
        table.append({
            "parish_code": code if code is not None else "",
            "parish": parish_name,
            "band": band.band,
            "band_label": band.label,
            "buildings": "" if is_hidden else n_buildings,
            "dwellings": "" if is_hidden else n_dwellings,
            "hidden": "yes" if is_hidden else "no",
        })

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_cells = sum(row[1] for row in cells.values())
if in_cells != all_dwellings:
    raise ValueError(f"dwellings in the table {in_cells} != dwellings by building {all_dwellings}")
if len(table) != len(parish_rows) * len(bands):
    raise ValueError(f"{len(table)} rows, expected {len(parish_rows) * len(bands)}")
for code in codes:
    if len([band for band in band_numbers if (code, band) in hidden]) == 1:
        raise ValueError(f"parish {code}: one hidden cell could be found by subtraction")
for band in band_numbers:
    if len([code for code in codes if (code, band) in hidden]) == 1:
        raise ValueError(f"band {band}: one hidden cell could be found by subtraction")
print(f"buildings_bands: {buildings_bands.featureCount()} buildings, {buildings_bands.crs().authid()}")
print("  by band, all of Lena:")
for band in bands:
    n_buildings = sum(row[0] for (code, b), row in cells.items() if b == band.band)
    n_dwellings = sum(row[1] for (code, b), row in cells.items() if b == band.band)
    print(f"    {band.band} {band.label:31} {n_buildings:5} buildings {n_dwellings:5} dwellings")
print(f"table: {len(table)} rows ({len(parish_rows)} parish rows x {len(bands)} bands), dwellings {in_cells} = {all_dwellings}")
small = len([key for key in hidden if cells.get(key, [0, 0])[0] < min_buildings])
print(f"  hidden: {len(hidden)} rows ({small} with fewer than {min_buildings} residential buildings, {len(hidden) - small} so that they cannot be found by subtraction)")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_bands],
    "OUTPUT": str(buildings_file),
    "OVERWRITE": False,
})
print(f"saved: {buildings_file.name}, layer {buildings_bands.name()}")

with open(table_file, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
    writer.writeheader()
    writer.writerows(table)
print(f"saved: {table_file.name}, {len(table)} rows")

if project.mapLayersByName("buildings_bands"):
    print("the project already has the layer buildings_bands: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{buildings_file}|layername=buildings_bands", "buildings_bands", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_bands did not open from {buildings_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_bands, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Несколько строк, которых в консоли не было:

| Строка | Что делает |
|---|---|
| `min_buildings = 5` | порог в начале скрипта, в разделе данных: так видно, с каким порогом получена таблица |
| `"FIELD_TYPE": 1` | тип нового поля — целое число; у расстояния был `0`, дробное |
| `sorted((f["topo_ofi"], f["code"]) for f in ...)` | пары «название, код»; `sorted` сравнивает пары по первому элементу, названию |
| `codes = [code for name, code in parish_rows]` | коды в том же порядке, что строки таблицы; у последней — `None` |
| `code if code is not None else ""` | в файле у строки «вне приходов» код пустой, а не слово `None` |
| `"" if is_hidden else n_buildings` | скрытая клетка — пустое значение |
| `list(table[0].keys())` | имена столбцов — ключи первого словаря таблицы, по порядку |
| `with open(table_file, "w", encoding="utf-8", newline="") as f:` | открыть файл для записи (`"w"`) в кодировке UTF-8; если файл есть, он пишется заново |
| `(code, b), row in cells.items()` | каждый ключ-кортеж сразу раскладываем на код и интервал |

## Запускаем

Сохраняем скрипт таблицы (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
buildings: 4183, parishes: 24, bands: 5
buildings_bands: 4183 buildings, EPSG:25830
  by band, all of Lena:
    1 under or beside the conductors     53 buildings   151 dwellings
    2 very close                        175 buildings   246 dwellings
    3 close                             395 buildings   569 dwellings
    4 near                              950 buildings  1344 dwellings
    5 beyond 100 m                     2610 buildings  5886 dwellings
table: 125 rows (25 parish rows x 5 bands), dwellings 8196 = 8196
  hidden: 55 rows (43 with fewer than 5 residential buildings, 12 so that they cannot be found by subtraction)
saved: buildings.gpkg, layer buildings_bands
saved: table_by_parish.csv, 125 rows
added to the project: buildings_bands, 4183 features, EPSG:25830
```

Здания по интервалам — те же, что в консоли. Сохраним проект (**Project → Save**). При втором запуске последняя строка будет `the project already has the layer buildings_bands: nothing to add`, а файл таблицы запишется заново.

Как читать эти числа. Это разведочные числа Lena: по плану LineReach study доказательством они не считаются. Ближе 10 метров к оси линии стоят 53 жилых здания со 151 жилищем. Ближе 25 метров, в интервалах 1 и 2, — 228 зданий и 397 жилищ. Расстояние мерится до оси линии, а провода висят по обе стороны от неё, поэтому у линий высокого напряжения настоящее расстояние до провода меньше записанного (допущение A2).

В таблице по приходам скрыто 55 клеток из 125.

## Проверяем результат вторым способом

**Интервалы — другим инструментом.** `native:statisticsbycategories`, в панели **Processing Toolbox** — **Statistics by categories** [3], группирует объекты слоя по значению поля и считает по каждой группе число объектов (`count`) и сумму другого поля (`sum`). Нашего словаря он не знает.

Сохранённый слой интервалов:

```python
saved = QgsProject.instance().mapLayersByName("buildings_bands")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

Группируем по полю `band`, суммируем жилища:

```python
by_category = processing.run("native:statisticsbycategories", {"INPUT": saved, "VALUES_FIELD_NAME": "numberOfDwellings", "CATEGORIES_FIELD_NAME": ["band"], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
[(f["band"], f["count"], int(f["sum"])) for f in by_category.getFeatures()]
```

```
[(1, 53, 151), (2, 175, 246), (3, 395, 569), (4, 950, 1344), (5, 2610, 5886)]
```

Те же здания и жилища в каждом интервале, что напечатал скрипт.

**Таблица — из самого файла.** Прочитаем таблицу по приходам так, как её прочитает любой, кто её получит. Модуль `csv` в консоли надо импортировать:

```python
import csv
```

```python
table_file = Path(QgsProject.instance().homePath()) / "output" / "table_by_parish.csv"
```

`csv.DictReader` читает строки файла словарями, ключи — имена из первой строки. Одна ячейка из двух строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
with open(table_file, encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
```

```python
len(rows), rows[0]
```

```
(125, {'parish_code': '330100', 'parish': 'CABEZÓN', 'band': '1', 'band_label': 'under or beside the conductors', 'buildings': '', 'dwellings': '', 'hidden': 'yes'})
```

125 строк. Первая — Cabezón, интервал 1, скрыта. Из файла все значения приходят текстом: `'1'`, а не `1`.

Сколько строк скрыто?

```python
len([r for r in rows if r["hidden"] == "yes"])
```

```
55
```

Как в консоли. Какие приходы показаны в интервале 1, у самых линий?

```python
[r["parish"] for r in rows if r["band"] == "1" and r["hidden"] == "no"]
```

```
['CAMPUMANES', 'POLA, LA']
```

Только два, Campumanes и La Pola. В остальных приходах у самых линий меньше пяти жилых зданий или их нет совсем.

Строки La Pola:

```python
[(r["band"], r["buildings"], r["dwellings"]) for r in rows if r["parish"] == "POLA, LA"]
```

```
[('1', '20', '117'), ('2', '27', '48'), ('3', '52', '215'), ('4', '136', '462'), ('5', '731', '3708')]
```

И Cabezón:

```python
[(r["band"], r["buildings"], r["dwellings"], r["hidden"]) for r in rows if r["parish"] == "CABEZÓN"]
```

```
[('1', '', '', 'yes'), ('2', '', '', 'yes'), ('3', '9', '9', 'no'), ('4', '27', '26', 'no'), ('5', '', '', 'yes')]
```

Три клетки Cabezón пусты. Из итога прихода, 57 жилищ, вычитанием теперь получается только сумма трёх скрытых клеток, а не каждая из них. В интервале 4 жилищ меньше, чем зданий: часть жилых зданий кадастра стоит без жилищ.

**Суммы приходов — против слоя приходов.** Для каждого прихода сложим жилища пяти клеток и сравним с итогом `sum` слоя приходов; в список попадут приходы, где они расходятся:

```python
[f["topo_ofi"] for f in parishes.getFeatures() if f["sum"] != sum(cells.get((f["code"], band), [0, 0])[1] for band in [1, 2, 3, 4, 5])]
```

```
[]
```

Список пуст: у всех 24 приходов клетки складываются ровно в итог. Это и есть проверка «Суммы» из правил проверки инструмента, только по клеткам таблицы.

**Глазами.** Откроем таблицу по приходам в VS Code: **File → Open…**, файл `output/table_by_parish.csv` в рабочей папке. Это обычный текст. Первая строка — имена столбцов, дальше 125 строк, у скрытых между запятыми пусто:

```
parish_code,parish,band,band_label,buildings,dwellings,hidden
330100,CABEZÓN,1,under or beside the conductors,,,yes
330100,CABEZÓN,2,very close,,,yes
330100,CABEZÓN,3,close,9,9,no
```

## Записываем правило в задание

Второй шаг правила — новое в инструменте, и его надо записать в задание: задание — единственное описание того, что делает инструмент. Откроем в VS Code папку инструмента `linereach`, файл `docs/SPEC.md`, раздел `7. Privacy`. После текста, который там стоит, допишем:

```markdown
If a table is published together with its totals, more cells are hidden: while a row or a column has exactly one hidden cell, the shown cell with the fewest buildings in it is hidden too, so that no hidden number can be found by subtraction.
```

Наверху файла поднимем номер версии и поставим дату.

Правило касается и исследования: в его плане записано, что не публикуется ни одно значение клетки или части муниципалитета, за которым меньше пяти зданий [2]. Это остаётся в силе, а второй шаг правило только усиливает. Такие уточнения записываются в журнал регистрации исследования — файл `docs/OSF-LOG.md` в репозитории LineReach [7], — датой того дня, когда сделаны. Этот журнал ведём мы, для зарегистрированного LineReach study; тому, кто повторяет работу на своих данных без зарегистрированного исследования, вести его не нужно. Наша запись:

```markdown
- 20 December 2026. NOTE (privacy, section 15). Tables by sub-area are published together with their totals, so besides the cells with fewer than 5 residential buildings, more cells are hidden: while a row or a column has exactly one hidden cell, the shown cell with the fewest buildings in it is hidden too, so that no hidden number can be found by subtraction. The registered rule holds; this makes it stricter. To be stated in the update of the registration.
```

Записываем изменение задания в историю. В терминале VS Code:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/SPEC.md
```

```bash
git commit -m "Specification: hidden cells cannot be found by subtraction"
```

```bash
git push
```

## Это интересно

Статистические службы скрывают малые числа в таблицах по той же схеме, в два шага, и шаги у них называются так же, как у нас. Скрыть опасные клетки — первичное скрытие (primary suppression). Скрыть дополнительные клетки, чтобы опасные нельзя было вычислить из итогов, — вторичное скрытие (secondary suppression). Европейские статистические службы собрали эти методы в общее руководство [5]. Там же объяснено, зачем нужен второй шаг: дополнительные клетки скрывают, чтобы опасные нельзя было получить вычитанием из опубликованных итогов. У нас итоги приходов и интервалов открыты, поэтому второй шаг нужен.

Наш второй шаг — самый простой вариант: он смотрит на каждую строку и каждый столбец по отдельности. Поэтому и обещает он ровно столько: скрытое число нельзя получить вычитанием из итога одной строки или одного столбца. Это проверяет сам скрипт: ни в одной строке и ни в одном столбце не остаётся единственной скрытой клетки. Защиты от расчёта по нескольким итогам сразу, когда итоги строк и столбцов складывают и вычитают вместе, это правило не гарантирует. Не закрывает оно и простой случай: если вычитание даёт для скрытых клеток строки сумму ноль, ясно, что все они пусты. И ещё один: вычитание из итога строки всегда даёт сумму её скрытых клеток, и эта сумма сама может оказаться меньше пяти зданий. В таблице Lena так выходит в восьми приходах из 24. Тогда сумму соседних скрытых интервалов, например «ближе 25 метров», узнать можно, хотя каждую клетку по отдельности нельзя. Статистические службы пользуются для этого программами, например τ-ARGUS: они выбирают дополнительные клетки, учитывая все итоги таблицы сразу, и так, чтобы потерять как можно меньше информации [5]. В том же руководстве описано, как проверяют готовую таблицу: для каждой скрытой клетки по всем итогам считают, в каких пределах лежит её значение. Такой полной проверки в нашем скрипте нет; таблицу, которую публикует служба или компания, стоит пропустить через такую программу.

## Секреты программиста

**Кортеж — ключ для таблицы.** Когда значение зависит от двух вещей, приход и интервал, ключ из двух частей проще двух вложенных словарей: `cells[("331600", 1)]` читается так же, как клетка на пересечении строки и столбца.

**«Пока меняется» — для правил, которые цепляют друг друга.** Новая скрытая клетка может испортить соседнюю линию. Такие правила проверяют проходами до тех пор, пока проход ничего не изменит. Главное — убедиться, что цикл кончится: здесь каждый проход скрывает хотя бы одну клетку, а их конечное число.

**Пустое — честнее, чем приблизительное.** Пустая клетка с пометкой `hidden` говорит ровно то, что есть: число не публикуется. Надпись «<5» в столбце, к которому порог не относится, сказала бы неправду.

**Публичные числа — в одном месте.** Всё, что выходит наружу, идёт через одну функцию `cells_to_hide`. Если правило поменяется, его поменяют в одном месте, а не в каждом скрипте.

## Новые термины

| Термин | Что значит |
|---|---|
| интервал расстояния | одна из пяти полос расстояния до линии из файла интервалов; нижняя граница входит, верхняя нет |
| клетка таблицы | пересечение строки (прихода) и столбца (интервала): здания и жилища |
| кортеж как ключ словаря | ключ из нескольких значений: `cells[("331600", 1)]` |
| первичное скрытие | скрыть клетки, где зданий меньше порога |
| вторичное скрытие | скрыть ещё клетки, чтобы скрытые нельзя было вычислить из открытых итогов |
| `while условие:` | повторять строки цикла, пока условие верно |
| `cells_to_hide` | функция ядра: какие клетки таблицы не публиковать |
| `csv.DictWriter(f, fieldnames=...)` | пишет словари строками файла CSV |
| `writeheader()`, `writerows(список)` | записать строку имён столбцов; записать все строки |
| `native:statisticsbycategories` | инструмент Processing: число объектов и сумма поля по каждому значению другого поля |

## Возможные ошибки

**`AttributeError: module 'linereach_core' has no attribute 'cells_to_hide'`** — при вызове функции в консоли или при запуске скрипта таблицы. Ядро было импортировано до того, как мы дописали функцию, и консоль держит старую версию. Сохраняем файл ядра, выполняем `importlib.reload(core)` и запускаем снова.

**`TypeError: '<' not supported between instances of 'NoneType' and 'str'`** — если попробовать расставить по порядку ключи словаря клеток, например `sorted(cells)`. У строки «вне приходов» код `None`, а у приходов код — текст, и Python не умеет сравнивать `None` с текстом. Поэтому в скрипте мы сортируем пары «название, код» по названию, а строку «вне приходов» дописываем в конец отдельно.

**`ValueError: the project has no layer buildings_distance: run the script that makes it first`** — в проекте нет слоя расстояний. Запускаем скрипт расстояний, сохраняем проект и запускаем скрипт таблицы снова. То же для слоя приходов и скрипта приходов.

## Проверьте на своих данных

Скрипт таблицы работает для любого муниципалитета, где есть слой расстояний и слой частей муниципалитета с именем `parishes` и полями `code` и `topo_ofi`. На своих данных посмотрите на три вещи.

**Сколько клеток скрыто.** Если скрыта бо́льшая часть таблицы, части муниципалитета слишком мелкие для пяти интервалов. Тогда таблицу по этим частям лучше давать по меньшему числу интервалов, а мелкие подробности оставить слою зданий, который у вас и так есть.

**Другой порог.** Порог — в начале скрипта, `min_buildings`. Если у вашей организации правило строже, например десять зданий, меняется одна строка. Как это скажется на Lena, можно спросить у функции ядра прямо в консоли, передав порог последним аргументом:

```python
len(core.cells_to_hide(cells, codes, [1, 2, 3, 4, 5], 10))
```

```
62
```

С порогом 10 скрыто 62 клетки из 125, на семь больше, чем с порогом 5.

**Другие части муниципалитета.** Вместо приходов могут быть участки переписи или районы. Скрипт ищет в проекте слой с именем `parishes` и берёт из него два поля: код `code` и название `topo_ofi`. Если имена другие, в скрипте они меняются в пяти местах: имя слоя — в списке проверки входа `["buildings_distance", "parishes"]` и в строке `parishes = layers["parishes"]`; имена полей — в `JOIN_FIELDS`, в `feature["code"]` в цикле клеток и в строке `parish_rows`.

## Три вопроса

1. Почему недостаточно скрыть клетки, где меньше пяти зданий?

:::{dropdown} Ответ
Потому что итоги приходов и интервалов открыты. Если в строке или столбце скрыта ровно одна клетка, её число получается вычитанием показанных клеток из итога. У Cabezón так и было: итог прихода минус четыре показанные клетки давал скрытое число. Поэтому скрываем ещё одну клетку, и вычитание даёт только сумму двух скрытых.
:::

2. Зачем скрывать и пустые клетки, где зданий ноль?

:::{dropdown} Ответ
Правило в задании говорит «меньше пяти», а ноль меньше пяти. И по сути: если нули показать, каждая скрытая клетка будет значить «от одного до четырёх домов». Когда скрыты и пустые клетки, по скрытой клетке нельзя сказать, есть ли там дома вообще.
:::

3. Почему в скрытой клетке мы пишем пустое значение и пометку `hidden`, а не «<5»?

:::{dropdown} Ответ
Порог относится к числу зданий, а в клетке два числа. В скрытой клетке может быть три здания и много жилищ, например многоквартирный дом. «<5» в столбце жилищ было бы неправдой. Пустое значение с пометкой говорит ровно то, что есть: число не публикуется.
:::

## Три задания

1. Посчитайте по словарю клеток, сколько жилищ во всей Lena ближе 25 метров к линии, то есть в интервалах 1 и 2.

:::{dropdown} Ответ
```python
sum(row[1] for (code, band), row in cells.items() if band <= 2)
```

```
397
```

Ключ каждой клетки раскладываем на код и интервал и берём клетки с интервалом не больше 2. 397 жилищ — те же 151 + 246, что напечатал скрипт. Какая это доля от всех жилищ Lena, в процентах:

```python
round(sum(row[1] for (code, band), row in cells.items() if band <= 2) / sum(row[1] for row in cells.values()) * 100, 1)
```

```
4.8
```

4,8 % жилищ Lena стоят ближе 25 метров к оси линии. Это разведочное число.
:::

2. Сколько жилых зданий интервала 1 получили ближайшую линию с карты OpenStreetMap, а сколько — с карты BTN? Возьмите слой интервалов `saved`.

:::{dropdown} Ответ
```python
len([f for f in saved.getFeatures() if f["band"] == 1 and f["line_source"] == "OSM"]), len([f for f in saved.getFeatures() if f["band"] == 1 and f["line_source"] == "BTN"])
```

```
(28, 25)
```

28 и 25, вместе 53. У самых близких к линиям домов ближайшую линию почти поровну дают обе карты. Без карты OpenStreetMap эти 28 домов получили бы расстояние до ближайшей линии BTN, а оно у них больше.
:::

3. Ядро подключено. К какому классу напряжения BTN относится линия OpenStreetMap с тегом `voltage` = `"132000"`?

:::{dropdown} Ответ
```python
core.voltage_class(core.parse_voltage("132000"))
```

```
'02'
```

`parse_voltage` переводит вольты в киловольты, 132 кВ, а `voltage_class` относит их к классу `02`, от 100 до 150 кВ.
:::

## Источники

1. LineReach, задание `docs/SPEC.md`: раздел 4 (интервалы расстояния, правило границ), раздел 5 (результаты 1 и 3), раздел 7 (малые числа не публикуются). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», раздел 15: «no value is shown for a cell or sub-area with fewer than 5 buildings». <https://doi.org/10.17605/OSF.IO/2CF6X>
3. QGIS User Guide 4.4, Processing algorithms: Vector general, Join attributes by location. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html#join-attributes-by-location> ; Vector analysis, Statistics by categories. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoranalysis.html#statistics-by-categories> (открыто 20.12.2026).
4. Python Software Foundation, The Python Language Reference, «The while statement». <https://docs.python.org/3/reference/compound_stmts.html#the-while-statement> ; The Python Tutorial, «Tuples and Sequences». <https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences> ; «csv — CSV File Reading and Writing», `csv.DictWriter`. <https://docs.python.org/3/library/csv.html#csv.DictWriter> (открыто 20.12.2026).
5. A. Hundepool, J. Domingo-Ferrer, L. Franconi, S. Giessing, R. Lenz, J. Naylor, E. Schulte Nordholt, G. Seri, P.-P. de Wolf, R. Tent, A. Młodak, J. Gussenbauer, K. Wilak, *Handbook on Statistical Disclosure Control*, второе издание, 2026 (на титульной странице: «2026, June»). Глава 5 «Frequency tables», раздел 5.3 «Methods»: первичное и вторичное скрытие, коротко. <https://sdctools.github.io/HandbookSDC/05-frequency-tables.html> ; глава 4 «Magnitude tabular data», разделы 4.2.2 «Secondary tabular data protection methods» и 4.3 «The τ-ARGUS Implementation of Cell Suppression»: вторичное скрытие подробно, пределы, в которых скрытую клетку можно вычислить, и программа τ-ARGUS. <https://sdctools.github.io/HandbookSDC/04-magnitude-tabular-data.html> (открыто 27.12.2026).
6. Ответы кода получены у нас 20.12.2026 в QGIS 4.4.0 (macOS) на слое расстояний (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026) и слое приходов (служба IDEAS, запрос 19.12.2026).
7. LineReach, журнал регистрации исследования `docs/OSF-LOG.md`, запись «20 December 2026. NOTE (privacy, section 15)». <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
