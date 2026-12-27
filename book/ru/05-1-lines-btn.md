---
title: "Линии BTN"
---

## Где мы остановились

У нас есть граница Lena и две зоны вокруг неё, и они лежат в файле на нашем диске. Но в рамке пока пусто: ни одной линии электропередачи мы ещё не видели. Без линий инструменту нечего считать.

Файлы и слои урока. Четыре имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `zone_1km` | **слой зоны 1 км** | граница Lena, расширенная на 1 км |
| `data/BTN_T_energia.gpkg` | **файл BTN** | новый: скачанный файл IGN, энергетика всей Испании |
| `scripts/05_01_lines_btn.py` | **скрипт линий BTN** | новый скрипт: берёт линии из файла BTN, оставляет те, что в зоне, и сохраняет |
| `output/lines.gpkg` | **файл линий** | новый файл результата: линии в зоне, по слою на источник |
| слой `lines_btn` | **слой линий BTN** | новый слой: линии BTN в зоне 1 км |

## Подготовка: слои зон и место для данных

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). Ответы в этом уроке — наши [5]. Спросим, какие слои есть в проекте:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'municipalities', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Важно, что есть `zone_1km`.

**Если `zone_1km` в списке нет**, откроем в редакторе скрипт зон `scripts/04_04_zones.py`, нажмём **Run Script** и сохраним проект.

В рабочей папке должны быть папки `data` и `output`. В `data` сегодня ляжет скачанный файл.

## Что мы хотим узнать

Где в Lena и на километр вокруг проходят воздушные линии электропередачи и какого они напряжения.

Источников линий у нас будет несколько, и сегодня первый: BTN, топографическая база Испании, которую ведёт Instituto Geográfico Nacional (IGN). Мы берём её первой, потому что у неё есть описание с заявленной точностью и у каждой линии записан класс напряжения.

Задача урока распадается на три вопроса:

1. Что лежит в скачанном файле и какой слой нам нужен.
2. Как оставить из линий всей Испании только те, что в нашей зоне.
3. Как убедиться, что результат в метрах и что он верный.

Новый код относится к слою QGIS: он работает со слоями и геометрией.

Проверка урока:
- в `output` лежит файл линий `lines.gpkg` со слоем `lines_btn`;
- слой в EPSG:25830, и ни одна линия не выходит за зону 1 км;
- длина линий внутри границы Lena совпадает с числом, которое записано в регистрации LineReach study.

## Данные урока

| Что | Источник | Версия | Система координат | Где взять |
|---|---|---|---|---|
| Линии электропередачи, вся Испания | BTN, IGN; раздаёт CNIG | выпуск от 26.06.2026 | EPSG:4258 | Centro de Descargas CNIG, скачиваем ниже |
| Зона 1 км | слой зоны 1 км из файла границ | наш файл | EPSG:25830 | уже в проекте QGIS |

Лицензия BTN — CC BY 4.0 [2]. Подпись мы записали в реестр данных заранее, с пустым местом для даты. Теперь дата известна:

```
BTN 2026 CC-BY 4.0 ign.es
```

Наш результат уже не сами данные, а сделанное из них, поэтому под ним подпись другая:

```
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
```

### Скачиваем файл

Открываем в браузере страницу BTN в Centro de Descargas: <https://centrodedescargas.cnig.es/CentroDescargas/btn> [2].

BTN раздают тремя способами: по темам на всю Испанию, по провинциям и по листам карты. Нам нужна одна тема, энергетика:

- в фильтре **Temática** выбираем **Tema**, в фильтре **Formato** — **GeoPackage**;
- в списке находим строку **BTN Tema - Energia**: GeoPackage, 37,73 МБ, дата 26/06/2026;
- скачиваем этот файл. Сайт попросит подтвердить, что запрос делает человек.

Скачается архив `BTN_T_Energia_gpkg.zip`. Распаковываем его и кладём файл `BTN_T_energia.gpkg` в папку `data` рабочей папки. Этот файл мы называем **файлом BTN** до конца книги.

Проверяем из консоли, что файл на месте:

```python
btn_file = Path(QgsProject.instance().homePath()) / "data" / "BTN_T_energia.gpkg"
```

```python
btn_file.exists()
```

```
True
```

Подписи на картах и в таблицах этого урока ведут к владельцам данных: линии BTN — к Instituto Geográfico Nacional, <https://www.ign.es/>, граница Lena — к Administración del Principado de Asturias, <https://www.asturias.es/> (служба Unidades Administrativas), и к Instituto Geográfico Nacional (сами линии границ муниципалитетов).

## Картина урока: от всей Испании к нашей зоне

```
BTN file                         one layer of it              our zone

7 layers, all Spain      ->      power lines          ->      lines inside zone_1km
EPSG:4258, degrees               18 505 features              EPSG:25830, metres

            choose the layer            reproject, then clip
```

Три шага:

1. **Выбрать слой.** В одном файле GeoPackage лежит несколько слоёв. Нужен один.
2. **Перепроецировать.** Линии записаны в градусах, зона — в метрах. Приводим линии к системе координат зоны.
3. **Обрезать по зоне.** Оставляем только то, что внутри зоны 1 км.

Дальше по кирпичикам: что в файле, слой линий, ловушка с градусами, перепроецирование, обрезка, что получилось.

## Кирпичик 1. Что лежит в файле

Слои, из которых состоит файл, QGIS называет подслоями (sublayers). Спросить их список можно у провайдера `ogr`, который читает файлы с векторными данными:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(btn_file))
```

Строка длинная, но читается слева направо, по точкам:

| Часть | Что это |
|---|---|
| `QgsProviderRegistry.instance()` | список всех провайдеров QGIS |
| `.providerMetadata("ogr")` | из него — сведения о провайдере `ogr` |
| `.querySublayers(str(btn_file))` | вопрос провайдеру: какие слои в этом файле? |

```python
len(sublayers)
```

```
7
```

Теперь имя и тип геометрии каждого подслоя. Цикл в консоли заканчиваем как обычно: после последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
for sublayer in sublayers:
    print(sublayer.name(), "|", QgsWkbTypes.displayString(sublayer.wkbType()))
```

```
btn0716p_tor_alt_ten | PointZ
btn0710l_lin_elec | LineStringZ
btn0701l_con_comb | LineStringZ
btn0713s_cen_elec | PolygonZ
btn0719s_tra_elec | PolygonZ
btn0725p_antena | PointZ
btn0704p_ext_comb | PointZ
```

Семь слоёв. Имена устроены одинаково, разберём наше, `btn0710l_lin_elec`:

| Часть | Что значит |
|---|---|
| `btn` | база BTN |
| `0710` | номер класса объектов в описании BTN |
| `l` | линия; у других слоёв `p` — точка, `s` — площадь |
| `lin_elec` | línea eléctrica, линия электропередачи |

Класс 0710 описание BTN определяет так: провода на опорах или столбах, по которым передают электричество. Подземные участки в базу не вносят [1]. Значит, всё, что есть в этом слое, — воздушные линии. Это то, что нам нужно.

Буква `Z` в типе геометрии значит, что у каждой точки линии записана ещё и высота. Нам она сегодня не нужна.

## Кирпичик 2. Слой линий

Открываем один слой из файла. Адрес слоя в GeoPackage — адрес файла, вертикальная черта и `layername=` с именем слоя:

```python
btn = QgsVectorLayer(f"{btn_file}|layername=btn0710l_lin_elec", "btn_spain", "ogr")
```

```python
btn.isValid(), btn.featureCount(), btn.crs().authid()
```

```
(True, 18505, 'EPSG:4258')
```

Слой открылся, в нём 18 505 линий. Система координат — EPSG:4258. Это ETRS89 в географических координатах: долгота и широта в градусах.

```python
btn.fields().names()
```

```
['id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta']
```

Нам нужны три поля: `id` — номер линии, `tensi_0710` — класс напряжения, `f_alta` — дата, когда линию внесли в базу. Посмотрим на первую линию:

```python
first = next(btn.getFeatures())
```

```python
first.attributes()
```

```
[23479576, None, '01', None, None, None, None, '2024/05/29', None]
```

Напряжение записано не числом, а кодом `'01'`. Что значат коды, в самом файле не сказано. Это написано в описании BTN [1]:

| Код | Класс напряжения |
|---|---|
| `01` | меньше 100 кВ |
| `02` | 100–150 кВ |
| `03` | 220 кВ |
| `04` | 400 кВ |

Посчитаем, сколько линий каждого класса. Приём знакомый: словарь, в котором ключ — код, а значение — счётчик.

```python
counts = {}
```

```python
for feature in btn.getFeatures():
    code = feature["tensi_0710"]
    counts[code] = counts.get(code, 0) + 1
```

```python
counts
```

```
{'01': 14533, '02': 2188, '03': 1231, '04': 553}
```

Все 18 505 линий имеют один из четырёх кодов: 14 533 + 2 188 + 1 231 + 553 = 18 505. Линий без класса нет.

## Кирпичик 3. Ловушка: градусы

Спросим длину первой линии:

```python
first.geometry().length()
```

```
0.28252777196229567
```

Длина 0,28. Но чего? Слой в градусах, и `length()` честно считает в единицах слоя. Получилось 0,28 градуса, а градус долготы и градус широты на местности разной длины. Такое число ничего не значит.

Проверить, в градусах ли слой, можно прямо:

```python
btn.crs().isGeographic()
```

```
True
```

Теперь главное. Попробуем сразу обрезать линии по зоне, не думая о координатах. Инструмент обрезки называется `native:clip`: `INPUT` — что режем, `OVERLAY` — чем режем [4].

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
wrong = processing.run("native:clip", {"INPUT": btn, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
wrong.featureCount(), wrong.crs().authid()
```

```
(57, 'EPSG:4258')
```

Ошибки нет. Инструмент сам привёл зону к координатам линий и вырезал 57 объектов. Но результат остался в градусах:

```python
sum(feature.geometry().length() for feature in wrong.getFeatures())
```

```
2.255701746892802
```

Сумма — 2,26: это градусы, а не километры. Внутри `sum(...)` стоит та же запись с `for`, что в квадратных скобках собирает список. Когда она — единственное, что передано функции, квадратные скобки можно не писать: `sum` получает длины по одной и складывает их, не собирая список.

**Коротко:** слой в градусах не выдаёт ошибок. Он молча даёт длины и расстояния, которые ничего не значат.

Наш инструмент мерит расстояние от дома до линии в метрах. Поэтому линии должны лежать в той же системе координат, что и всё остальное: EPSG:25830.

## Кирпичик 4. Перепроецирование

Перевод слоя из одной системы координат в другую делает инструмент `native:reprojectlayer` [4]. Нужных полей три: `INPUT` — слой, `TARGET_CRS` — куда переводим, `OUTPUT` — куда записать.

```python
btn_utm = processing.run("native:reprojectlayer", {"INPUT": btn, "TARGET_CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
btn_utm.featureCount(), btn_utm.crs().authid()
```

```
(18505, 'EPSG:25830')
```

Линий столько же, система координат новая. Та же первая линия:

```python
next(btn_utm.getFeatures()).geometry().length()
```

```
28095.85139097405
```

28 096 метров, 28 километров. Теперь число имеет смысл.

| | До перепроецирования | После |
|---|---|---|
| система координат | EPSG:4258, градусы | EPSG:25830, метры |
| длина первой линии | 0,2825 | 28 095,9 м |
| линий в слое | 18 505 | 18 505 |

Сами линии на местности не сдвинулись. Обе системы стоят на одной основе, ETRS89, и меняется только способ записать то же место: углами или метрами на плоскости.

## Кирпичик 5. Обрезка по зоне

Теперь режем правильный слой:

```python
lines_btn = processing.run("native:clip", {"INPUT": btn_utm, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_btn.featureCount(), lines_btn.crs().authid(), QgsWkbTypes.displayString(lines_btn.wkbType())
```

```
(57, 'EPSG:25830', 'MultiLineStringZ')
```

57 объектов в метрах. Тип стал `MultiLineStringZ`: линия, которую край зоны разрезал на несколько кусков, остаётся одним объектом из нескольких частей.

```python
sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```
221.84793353212825
```

В зоне 221,8 км линий.

**Обрезать или отобрать?** Есть похожий инструмент, `native:extractbylocation`: он не режет, а отбирает целиком объекты, у которых есть общие точки с зоной [4]. Сравним:

```python
touching = processing.run("native:extractbylocation", {"INPUT": btn_utm, "PREDICATE": [0], "INTERSECT": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

`PREDICATE: [0]` значит «пересекается»: у объекта и зоны есть хотя бы одна общая точка.

```python
touching.featureCount()
```

```
57
```

```python
sum(feature.geometry().length() for feature in touching.getFeatures()) / 1000
```

```
460.54208510377737
```

| | Отбор (`extractbylocation`) | Обрезка (`clip`) |
|---|---|---|
| объектов | 57 | 57 |
| длина | 460,5 км | 221,8 км |
| что с линией, которая уходит за зону | остаётся целиком | остаётся только кусок внутри |

Линии те же самые, но при отборе они тянутся далеко за зону: линия 400 кВ не кончается на границе муниципалитета. Больше половины длины лежит снаружи. Нам нужна длина линий в зоне, поэтому берём обрезку.

Дадим слою имя:

```python
lines_btn.setName("lines_btn")
```

Этот слой мы называем **слоем линий BTN** до конца книги.

## Кирпичик 6. Что получилось

Длина по классам напряжения. Тот же приём со словарём, только складываем не единицы, а километры:

```python
length_km = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    length_km[code] = length_km.get(code, 0) + feature.geometry().length() / 1000
```

```python
{code: round(km, 1) for code, km in sorted(length_km.items())}
```

```
{'01': 126.9, '02': 4.8, '03': 32.0, '04': 58.1}
```

Фигурные скобки с парой «ключ: значение» и словом `for` внутри собирают новый словарь, так же как квадратные собирают список: для каждой пары из `length_km`, по порядку кодов, код остаётся ключом, а километры округляются до одного знака.

| Класс | Длина в зоне |
|---|---|
| меньше 100 кВ | 126,9 км |
| 100–150 кВ | 4,8 км |
| 220 кВ | 32,0 км |
| 400 кВ | 58,1 км |
| всего | 221,8 км |

Больше половины — линии до 100 кВ. Но и линий высшего класса много: через Lena идут магистральные линии 400 кВ.

И дата данных. Файл выпущен в июне 2026 года, но каждая линия внесена в базу в свой день:

```python
sorted({feature["f_alta"] for feature in lines_btn.getFeatures()})
```

```
['2016/10/26', '2021/10/08', '2025/09/10']
```

Фигурные скобки собирают множество: каждое значение один раз. У наших 57 линий всего три даты, от 2016 до 2025 года. Это стоит помнить: «выпуск 2026 года» не значит, что каждую линию проверяли в 2026 году.

## В файл скрипта

Соберём всё в скрипт линий BTN. Что в нём нового по сравнению с консолью:

- **Коды напряжения — словарь** `voltage_classes`: код → класс. Он нужен и для печати, и для проверки: если в данных встретится код, которого нет в описании BTN, скрипт остановится.
- **Проверки результата в самом скрипте:** линии есть, система координат та, ни одна линия не выходит за зону.
- **Результат идёт в новый файл** `output/lines.gpkg`. Линии других источников лягут потом в тот же файл, каждый источник своим слоем.
- **Имена QGIS подключены явно:** строка `from qgis.core import QgsProject, QgsVectorLayer`. Консоль подключает их сама, но скрипт, в котором подключения записаны, не зависит от того, что подключено заранее.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `05_01_lines_btn.py`. Это **скрипт линий BTN**, так мы будем называть его до конца книги.

```python
# Power lines of the BTN inside the 1 km zone, saved to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: BTN 2026 CC-BY 4.0 ign.es (theme Energia, release of 26 June 2026).
# Result: Obra derivada de BTN 2026 CC-BY 4.0 ign.es

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
btn_layer_name = "btn0710l_lin_elec"     # BTN entity 0710L: power lines
voltage_field = "tensi_0710"             # voltage class of a line, a code
voltage_classes = {"01": "< 100 kV", "02": "100-150 kV", "03": "220 kV", "04": "400 kV"}   # BTN specification
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
btn_file = Path(project.homePath()) / "data" / "BTN_T_energia.gpkg"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")

# Check the input
if not btn_file.exists():
    raise ValueError(f"no file {btn_file}: download the BTN theme Energia and unpack it into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
btn = QgsVectorLayer(f"{btn_file}|layername={btn_layer_name}", "btn_spain", "ogr")
if not btn.isValid():
    raise ValueError(f"the layer {btn_layer_name} did not open from {btn_file.name}")
if voltage_field not in btn.fields().names():
    raise ValueError(f"{btn_layer_name}: no field {voltage_field}, the fields are {btn.fields().names()}")
print(f"{btn.name()}: {btn.featureCount()} features, {btn.crs().authid()}")

# Select
btn_utm = processing.run("native:reprojectlayer", {
    "INPUT": btn,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn = processing.run("native:clip", {
    "INPUT": btn_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn.setName("lines_btn")

# Calculate
length_km = {}                           # voltage code -> length of the lines in kilometres
for feature in lines_btn.getFeatures():
    code = feature[voltage_field]
    length_km[code] = length_km.get(code, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_btn.featureCount() == 0:
    raise ValueError("no BTN line inside zone_1km")
if lines_btn.crs().authid() != target_crs:
    raise ValueError(f"lines_btn is in {lines_btn.crs().authid()}, expected {target_crs}")
unknown_codes = [code for code in length_km if code not in voltage_classes]
if unknown_codes:
    raise ValueError(f"voltage codes that the specification does not list: {unknown_codes}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_btn.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['id']} goes outside zone_1km")
print(f"lines_btn: {lines_btn.featureCount()} features, {lines_btn.crs().authid()}, {total_km:.1f} km")
for code, km in sorted(length_km.items()):
    print(f"  {code} ({voltage_classes[code]}): {km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_btn],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_btn.name()}")

if project.mapLayersByName("lines_btn"):
    print("the project already has the layer lines_btn: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_btn", "lines_btn", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_btn did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_btn, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Строки, которые читаются не сразу:

| Строка | Что делает |
|---|---|
| `from qgis.core import QgsProject, QgsVectorLayer` | подключает из модуля `qgis.core` два имени, которыми скрипт пользуется |
| `"TARGET_CRS": target_crs` | система координат записана один раз, в настройках наверху, и используется в трёх местах |
| `[code for code in length_km if code not in voltage_classes]` | список кодов, которых нет в словаре классов; если он не пуст, скрипт останавливается |
| `.buffer(0.01, 5)` | зона, расширенная на 1 см: конец обрезанной линии лежит точно на краю зоны, и округление может вынести его наружу на доли миллиметра |
| `zone_with_tolerance.contains(feature.geometry())` | линия целиком внутри зоны? |
| `voltage_classes[code]` | по коду достаём название класса для печати |

## Запускаем

Сохраняем скрипт линий BTN и нажимаем **Run Script**:

```
btn_spain: 18505 features, EPSG:4258
lines_btn: 57 features, EPSG:25830, 221.8 km
  01 (< 100 kV): 126.9 km
  02 (100-150 kV): 4.8 km
  03 (220 kV): 32.0 km
  04 (400 kV): 58.1 km
saved: lines.gpkg, layer lines_btn
added to the project: lines_btn, 57 features, EPSG:25830
```

В списке слоёв появился `lines_btn`, на карте — линии внутри зоны.

```{figure} ../images/ch05-01-lines-btn.png
:alt: Карта проекта QGIS: граница Lena, зона 1 км вокруг неё, зона 20 км и линии слоя `lines_btn` поверх. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Карта проекта QGIS: граница Lena, зона 1 км вокруг неё, зона 20 км и линии слоя `lines_btn` поверх. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Запустим скрипт ещё раз: первые семь строк те же, последняя другая.

```
the project already has the layer lines_btn: nothing to add
```

Сохраним проект: **Project → Save**.

## Проверяем результат вторым способом

**Число из регистрации.** LineReach study — наше исследование на этом инструменте. Его план зарегистрирован до скачивания данных для расчёта, и в плане записано, что было известно заранее: длина линий BTN в Lena — 202,5 км [3]. Это число внутри границы муниципалитета, без километра вокруг. Посчитаем то же по нашему слою: у каждой линии берём только часть внутри границы.

```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
202.5
```

202,5 км: совпадает. Метод `intersection` возвращает общую часть двух геометрий, здесь — кусок линии внутри границы.

**Длина на эллипсоиде.** Длину мы считали на плоскости UTM. На эллипсоиде:

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(saved.crs(), QgsProject.instance().transformContext())
```

```python
distance_area.setEllipsoid(saved.crs().ellipsoidAcronym())
```

```
True
```

Площадь на эллипсоиде мы считали методом `measureArea`. Для длины у того же объекта есть метод `measureLength`: длина геометрии на эллипсоиде, в метрах [6].

```python
round(sum(distance_area.measureLength(feature.geometry()) for feature in saved.getFeatures()) / 1000, 2)
```

```
221.79
```

На эллипсоиде 221,79 км, на плоскости 221,85 км. Разница — несколько десятков метров на 222 километра: это растяжение проекции UTM в Lena.

**Мышкой.** Правый щелчок по слою `lines_btn` и **Open Attribute Table**: в заголовке окна 57 объектов, в поле `tensi_0710` только коды от `01` до `04`.

```{figure} ../images/ch05-01-attribute-table.png
:alt: Таблица атрибутов слоя `lines_btn`: в заголовке окна 57 объектов, в поле `tensi_0710` коды классов напряжения. Obra derivada de BTN 2026 CC-BY 4.0 ign.es
:width: 80%

Таблица атрибутов слоя `lines_btn`: в заголовке окна 57 объектов, в поле `tensi_0710` коды классов напряжения. Obra derivada de BTN 2026 CC-BY 4.0 ign.es.
```

## Записываем скачивание в реестр данных

Откроем в VS Code папку инструмента `linereach`, файл `docs/DATA.md`. В таблице «Downloads» заменим строку D3, вместо `<date>` пишем день скачивания:

```markdown
| D3 | CNIG Download Centre, BTN theme "Energia": file `BTN_T_energia.gpkg`, layer `btn0710l_lin_elec` | release of 26 June 2026 | <date> | 18,505 lines for all Spain, EPSG:4258; kept in `data/` of the workspace, not in this folder |
```

В разделе «Attribution» в строке D3 заменим `<date>` на `2026` в обеих формулах. Наверху файла обновим строку версии: `Version 0.3` и дата.

Папка инструмента теперь репозиторий, поэтому изменение записываем в историю. В терминале VS Code:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/DATA.md
```

```bash
git commit -m "Data register: BTN lines downloaded"
```

```bash
git push
```

## Это интересно

В спецификации BTN заявлена точность положения чётко опознаваемых точек: средняя квадратическая ошибка 3 м, наибольшая — 5 м [1]; у линий, особенно в лесу, ошибка, скорее всего, больше. Отсюда наш первый интервал расстояния, от 0 до 10 метров: это удвоенная наибольшая ошибка. Дом, который по карте стоит в 8 метрах от линии, на местности может стоять и в 3, и в 13. Точнее этот источник сказать не может, и мы не делаем вид, что может.

## Секреты программиста

**Первый вопрос к новому слою — `crs().authid()`.** До любой длины, расстояния и буфера.

**Градусы не ошибаются вслух.** Длина 0,28 и сумма 2,26 — такие же числа, как любые другие. Смысл проверяем сами: какого порядка должен быть ответ?

**Сначала привести к одной системе координат, потом считать.** Все слои инструмента — в EPSG:25830.

**Обрезка и отбор — разные вопросы.** «Что лежит внутри?» — обрезка. «Что пересекает зону?» — отбор. Число объектов может совпасть, длина — нет.

**Коды расшифровываем по описанию источника.** И проверяем, что в данных нет кодов, которых в описании нет.

## Новые термины

| Термин | Что значит |
|---|---|
| BTN | Base Topográfica Nacional, топографическая база Испании; ведёт IGN, раздаёт CNIG |
| sublayer (подслой) | один из слоёв внутри файла |
| `querySublayers` | вопрос провайдеру: какие слои в файле |
| EPSG:4258 | ETRS89 в географических координатах, градусы |
| `isGeographic()` | в градусах ли система координат |
| reproject (перепроецировать) | записать те же места в другой системе координат |
| `native:reprojectlayer` | инструмент Processing: перепроецировать слой |
| clip (обрезка) | оставить от объектов только части внутри другого слоя |
| `native:clip` | инструмент Processing: обрезка |
| `native:extractbylocation` | инструмент Processing: отобрать объекты по положению, целиком |
| MultiLineString | линия из нескольких частей как один объект |
| `intersection` | метод геометрии: общая часть двух геометрий |
| `measureLength` | метод `QgsDistanceArea`: длина геометрии на эллипсоиде |

## Возможные ошибки

**`btn_file.exists()` отвечает `False`.** Файл лежит не в `data` рабочей папки, не распакован из архива или называется иначе. Имя сверяем буква в букву: `BTN_T_energia.gpkg`.

**Слой не открылся (`isValid()` отвечает `False`).** Опечатка в имени слоя после `layername=`. Имена берём из списка подслоёв.

**Результат в градусах.** Обрезали исходный слой `btn`, а не `btn_utm`. Ошибки нет, но `crs().authid()` отвечает `'EPSG:4258'`, а длина — число около 2. В скрипте это ловит проверка системы координат.

**Забыли `TARGET_CRS`.** Инструмент не остановится, а возьмёт значение по умолчанию, EPSG:4326: слой снова в градусах. Проверяем `crs().authid()` после перепроецирования.

**`ValueError: the project has no layer zone_1km…`** — сначала скрипт зон, потом сохранить проект.

**Очень большая длина, около 460 км.** Взяли отбор вместо обрезки: линии посчитаны целиком, вместе с частями далеко за зоной.

**Перепроецирование идёт несколько секунд.** Это нормально: инструмент пересчитывает все 18 505 линий Испании.

## Проверьте на своих данных

Файл BTN покрывает всю Испанию, поэтому для другого муниципалитета Испании скрипт линий BTN не меняется совсем: меняется только зона, а её строит скрипт зон по коду муниципалитета. Посмотрите на три числа: сколько объектов в зоне, какова длина по классам и какие даты стоят в `f_alta`. Если в зоне ноль линий, скрипт остановится: проверьте на карте, действительно ли линий нет. Для другой страны нужен свой источник, со своими именами полей и своей таблицей кодов.

## Три вопроса

1. Почему обрезка исходного слоя не дала ошибки, хотя линии были в градусах, а зона в метрах?

:::{dropdown} Ответ
Инструмент сам привёл зону к системе координат линий и вырезал правильные объекты: их тоже 57. Но результат остался в системе координат входного слоя, в градусах, и длины в нём бессмысленны. Поэтому сначала перепроецируем линии, а после каждого шага спрашиваем `crs().authid()`.
:::

2. Чем отличаются 221,8 км, 460,5 км и 202,5 км?

:::{dropdown} Ответ
221,8 км — линии внутри зоны 1 км, обрезанные по её краю. 460,5 км — те же 57 линий целиком, вместе с частями за зоной. 202,5 км — части линий внутри самой границы Lena, без километра вокруг.
:::

3. Файл выпущен в 2026 году. Почему нельзя сказать, что линии показаны по состоянию на 2026 год?

:::{dropdown} Ответ
У каждой линии своя дата внесения в базу, поле `f_alta`. У линий нашей зоны эти даты — 2016, 2021 и 2025 годы. Год выпуска говорит, когда собран файл, а не когда проверена каждая линия.
:::

## Три задания

1. Сколько в слое линий BTN линий класса 400 кВ и какой длины самая длинная линия слоя?

:::{dropdown} Ответ
```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature["tensi_0710"] == "04"])
```

```
5
```

```python
lengths = {}
```

```python
for feature in saved.getFeatures():
    lengths[feature["id"]] = feature.geometry().length() / 1000
```

```python
longest = max(lengths, key=lengths.get)
```

```python
longest, round(lengths[longest], 1)
```

```
(226447024, 31.1)
```

Пять линий класса 400 кВ. Самая длинная линия слоя — номер 226447024, 31,1 км внутри зоны. `max(lengths, key=lengths.get)` находит ключ словаря с наибольшим значением.
:::

2. Какие слои лежат в файле линий `output/lines.gpkg`? Спросите тем же способом, каким мы смотрели файл BTN.

:::{dropdown} Ответ
```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(lines_file))
```

```python
[sublayer.name() for sublayer in sublayers]
```

```
['lines_btn']
```

Пока один слой. Линии других источников лягут в этот же файл.
:::

3. Зона 1 км построена вокруг границы. Проверьте числом, что длина линий в зоне больше длины линий внутри границы, и найдите, сколько километров линий лежит в кольце между границей и краем зоны.

:::{dropdown} Ответ
```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
in_zone_km = sum(feature.geometry().length() for feature in saved.getFeatures()) / 1000
```

```python
in_boundary_km = sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000
```

```python
in_zone_km > in_boundary_km, round(in_zone_km - in_boundary_km, 1)
```

```
(True, 19.4)
```

Обе длины считаем по слою: всю длину линий в зоне и длину частей внутри границы. Первое значение в ответе — `True`: в зоне линий больше, чем внутри границы. Второе — разность: в кольце шириной 1 км вокруг Lena лежит 19,4 км линий BTN. Эти линии стоят за границей муниципалитета, но могут оказаться ближе к дому у границы, чем любая линия внутри. Ради них зона и построена.
:::

## Источники

1. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones»: раздел 4.1, точность положения чётко опознаваемых точек, с. 4–5; класс 0710 L «Línea eléctrica», коды поля `TENSI_0710` и правило о подземных участках, с. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (открыто 13.12.2026).
2. Centro de Descargas del CNIG, BTN: темы, форматы, лицензия. <https://centrodedescargas.cnig.es/CentroDescargas/btn> (открыто 14.12.2026).
3. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года), план анализа, раздел 10 «Prior knowledge of the data». <https://doi.org/10.17605/OSF.IO/2CF6X>
4. QGIS User Guide 4.4, Processing algorithms: Reproject layer, Clip, Extract by location. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorselection.html> (открыто 14.12.2026).
5. Ответы кода получены у нас 14.12.2026 в QGIS 4.4.0 (Python 3.12.11, macOS) на файле BTN выпуска 26.06.2026, скачанном в тот же день. Ячейки, добавленные позже, выполнены там же 27.12.2026.
6. QGIS Python API 4.4, класс `QgsDistanceArea` (`measureLength`). <https://qgis.org/pyqgis/4.4/core/QgsDistanceArea.html> (открыто 27.12.2026).
