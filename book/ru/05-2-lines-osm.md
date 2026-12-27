---
title: "Линии OpenStreetMap"
---

## Где мы остановились

В файле линий лежит первый слой: линии BTN в зоне 1 км вокруг Lena, 57 объектов и 221,8 км. Это одна карта. Мы решили брать две, потому что заранее не знаем, одну ли сеть они показывают. Второй карты у нас пока нет.

Файлы и слои урока. Три имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `zone_1km` | **слой зоны 1 км** | граница Lena, расширенная на 1 км |
| `scripts/linereach_core.py` | **ядро** | наши правила на чистом Python; в нём функция `parse_voltage` |
| `output/lines.gpkg` | **файл линий** | файл результата: линии в зоне, по слою на источник |
| `data/asturias-latest.osm.pbf` | **файл OSM** | новый: выгрузка OpenStreetMap для Asturias |
| `scripts/05_02_lines_osm.py` | **скрипт линий OSM** | новый скрипт: берёт линии из файла OSM, оставляет те, что в зоне, и сохраняет |
| слой `lines_osm` | **слой линий OSM** | новый слой: линии OpenStreetMap в зоне 1 км |

## Подготовка: проект и файл линий

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). Ответы в этом уроке — наши [8]. Спросим, какие слои есть в проекте:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'municipalities', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужны `zone_1km` и `boundary`.

**Если `zone_1km` в списке нет**, откроем в редакторе скрипт зон `scripts/04_04_zones.py`, нажмём **Run Script** и сохраним проект.

## Что мы хотим узнать

Где в Lena и на километр вокруг проходят воздушные линии по карте OpenStreetMap и что эта карта знает об их напряжении.

OpenStreetMap устроен иначе, чем BTN. У BTN был слой линий электропередачи с готовым полем напряжения. В OpenStreetMap все линии мира лежат вместе: дороги, реки, заборы, провода. Что есть что, говорят теги: пары «ключ и значение», которые ставят картографы. Поэтому вопросов сегодня четыре:

1. Что лежит в файле OSM и где в нём теги.
2. Как отобрать по тегам только воздушные линии электропередачи.
3. Как достать из тегов напряжение и что делать, если его нет.
4. Как убедиться, что результат верный.

Новый код относится к слою QGIS. Ядро мы сегодня не меняем, а впервые применяем его функцию к настоящим данным.

Проверка урока:
- в файле линий два слоя, `lines_btn` и `lines_osm`;
- слой `lines_osm` в EPSG:25830, и ни одна линия не выходит за зону 1 км;
- длина линий внутри границы Lena совпадает с числом из регистрации LineReach study или близка к нему: на выгрузке другого дня возможна разница.

## Данные урока

| Что | Источник | Версия | Система координат | Где взять |
|---|---|---|---|---|
| Все объекты OpenStreetMap в Asturias | OpenStreetMap; выгрузку делает Geofabrik | данные до 13.12.2026, 21:20:59 UTC | EPSG:4326 | сайт Geofabrik, скачиваем ниже |
| Зона 1 км | слой зоны 1 км | наш файл | EPSG:25830 | уже в проекте QGIS |

Лицензия OpenStreetMap — ODbL 1.0. Подпись записана в нашем реестре данных:

```
© OpenStreetMap contributors
```

### Скачиваем файл

Открываем страницу выгрузки Asturias: <https://download.geofabrik.de/europe/spain/asturias.html> [1].

На странице нам нужны три вещи:

- ссылка **asturias-latest.osm.pbf**: это сам файл, около 35 МБ;
- фраза рядом с ней о том, до какого момента в файле собраны данные OpenStreetMap. На странице она выглядит как «… hours ago»: наведём мышь на эти слова, и браузер покажет точную дату и время. Эту дату записываем: она пойдёт в реестр данных;
- ссылка **.md5** рядом с файлом: контрольная сумма, которой мы проверим скачанное.

Скачиваем файл и кладём его в папку `data` рабочей папки, не меняя имени. Этот файл мы называем **файлом OSM** до конца книги.

OpenStreetMap правят каждый день, и Geofabrik каждый день собирает выгрузку заново. Поэтому числа этого урока зависят от дня скачивания. Наши получены на данных до 13 декабря 2026 года. У вас файл будет новее, и числа могут немного отличаться: это не ошибка.

### Проверяем, что файл дошёл целым

```python
osm_file = Path(QgsProject.instance().homePath()) / "data" / "asturias-latest.osm.pbf"
```

```python
osm_file.exists()
```

```
True
```

Контрольная сумма — короткая строка, посчитанная из всех байтов файла. Если в файле изменится хоть один байт, сумма выйдет другой. Считает её модуль `hashlib`, он входит в Python [6]:

```python
import hashlib
```

```python
hashlib.md5(osm_file.read_bytes()).hexdigest()
```

```
'621548d1a4e6157a91048d63859c9aab'
```

Читаем изнутри наружу:

| Часть | Что делает |
|---|---|
| `osm_file.read_bytes()` | читает весь файл как байты |
| `hashlib.md5(...)` | считает из них сумму способом MD5 |
| `.hexdigest()` | отдаёт сумму текстом из цифр и букв |

Откроем на странице Geofabrik ссылку **.md5** и сравним строку с нашей. У нас совпало. Если строки разные, файл скачался не полностью: скачиваем заново.

Подписи на картах и в таблицах этого урока ведут к владельцам данных: Instituto Geográfico Nacional, <https://www.ign.es/>; Administración del Principado de Asturias, <https://www.asturias.es/>; OpenStreetMap, <https://www.openstreetmap.org/copyright>.

## Картина урока: от всех линий Asturias к проводам у Lena

```
OSM file                    layer "lines"                 power lines             our zone

5 layers, all Asturias  ->  roads, rivers, fences,   ->   tag power is       ->   lines inside zone_1km
EPSG:4326, degrees          wires: all together           line or minor_line      EPSG:25830, metres
                            tags in one text field        3169 features           fields power, voltage

         choose the layer          select by tag               reproject, clip, tags into fields
```

Дальше по кирпичикам: что в файле, теги, отбор по тегу, зона, теги в поля, напряжение.

## Кирпичик 1. Что лежит в файле

Спросим список слоёв тем же способом, каким смотрели файл BTN:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(osm_file))
```

Цикл в консоли заканчиваем как обычно: после последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
for sublayer in sublayers:
    print(sublayer.name(), "|", QgsWkbTypes.displayString(sublayer.wkbType()))
```

```
points | Point
lines | LineString
multilinestrings | MultiLineString
multipolygons | MultiPolygon
other_relations | GeometryCollection
```

Слоёв пять, и делит на них не OpenStreetMap, а библиотека GDAL, через которую QGIS читает этот формат [2]. Деление идёт по геометрии, а не по смыслу. Провода, дороги и реки попадают в один слой, `lines`.

```python
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
```

```python
osm.isValid(), osm.crs().authid()
```

```
(True, 'EPSG:4326')
```

Слой открылся. Система координат — EPSG:4326, градусы. Значит, перед любым расчётом длины нас ждёт перепроецирование.

```python
osm.featureCount()
```

```
-1
```

Минус один — не ошибка, а честный ответ «не знаю». В файле `.pbf` нет готового списка линий: линии собираются из точек по ходу чтения. Сколько их, станет известно, только когда файл прочитан до конца. Это стоит запомнить: `featureCount()` у такого слоя проверкой служить не может.

```python
osm.fields().names()
```

```
['osm_id', 'name', 'highway', 'waterway', 'aerialway', 'barrier', 'man_made', 'railway', 'z_order', 'other_tags']
```

Поля `power` здесь нет. Посмотрим на первый объект:

```python
first = next(osm.getFeatures())
```

```python
first.attributes()
```

```
['407780', 'Carretera Lugones - Porceyo', 'secondary', None, None, None, None, None, 6, '"lanes"=>"1","old_ref"=>"AS-18;N-630;AS-266","oneway"=>"yes","ref"=>"AS-381","surface"=>"asphalt"']
```

Первый объект — дорога. У неё заполнено поле `highway`, а в последнем поле, `other_tags`, лежит длинный текст.

## Кирпичик 2. Теги

У объекта OpenStreetMap может быть сколько угодно тегов. Сделать поле для каждого нельзя: ключей тысячи. Поэтому GDAL делает поля только для ключей из своего файла настроек `osmconf.ini`, а все остальные теги складывает в одно текстовое поле `other_tags` [2]:

```python
first["other_tags"]
```

```
'"lanes"=>"1","old_ref"=>"AS-18;N-630;AS-266","oneway"=>"yes","ref"=>"AS-381","surface"=>"asphalt"'
```

Запись читается так: ключ в кавычках, стрелка `=>`, значение в кавычках, пары через запятую. Для человека понятно, для кода пока просто текст. Превратить его в словарь умеет QGIS:

```python
tags = QgsHstoreUtils.parse(first["other_tags"])
```

```python
tags
```

```
{'lanes': '1', 'old_ref': 'AS-18;N-630;AS-266', 'oneway': 'yes', 'ref': 'AS-381', 'surface': 'asphalt'}
```

`QgsHstoreUtils.parse` принимает такой текст и отдаёт обычный словарь Python [5]. Слово hstore — название этого способа записи пар. Теперь с тегами можно работать как с любым словарём:

```python
tags["surface"]
```

```
'asphalt'
```

```python
tags.get("power")
```

Ответа нет: у дороги нет тега `power`, и `get` вернул `None`, а `None` консоль не печатает.

**Коротко:** теги объекта OSM лежат текстом в поле `other_tags`; `QgsHstoreUtils.parse` делает из этого текста словарь.

## Кирпичик 3. Отбор по тегу

Какие теги нам нужны, записано в нашем допущении A4. Воздушные линии в OpenStreetMap отмечают двумя значениями ключа `power`: `line` — большие линии на опорах, `minor_line` — линии поменьше, обычно распределительная сеть [4]. Кабели, `power=cable`, мы не берём: они, как правило, под землёй.

Отбирать будем выражением QGIS. В языке выражений есть функция с тем же смыслом, что `parse` в Python: `hstore_to_map` превращает текст тегов в набор пар, а квадратные скобки достают значение по ключу [3]:

```python
expression = """hstore_to_map("other_tags")['power'] IN ('line', 'minor_line')"""
```

Здесь три вида кавычек, и у каждого своя работа:

| Кавычки | Чьи они | Что отмечают |
|---|---|---|
| `"""` в начале и в конце | Python | границы текста; внутри такого текста можно ставить и двойные, и одинарные кавычки |
| `"other_tags"` | язык выражений QGIS | имя поля |
| `'power'`, `'line'` | язык выражений QGIS | текст |

Всё выражение читается так: в поле `other_tags` значение ключа `power` — одно из двух, `line` или `minor_line`.

Проверим запись и отберём. Инструмент тот же, которым мы вырезали Lena из слоя муниципалитетов:

```python
QgsExpression(expression).hasParserError()
```

```
False
```

```python
power_lines = processing.run("native:extractbyexpression", {"INPUT": osm, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
```

Строка работает несколько секунд: инструмент читает все линии Asturias и у каждой разбирает теги.

```python
power_lines.featureCount(), power_lines.crs().authid()
```

```
(3169, 'EPSG:4326')
```

У слоя в памяти счёт уже настоящий: 3169 воздушных линий на всю Asturias. Посмотрим на первую:

```python
line = next(power_lines.getFeatures())
```

```python
line["osm_id"], line["name"], line["other_tags"]
```

```
('63146819', 'Carrió-Aceralia', '"cables"=>"6","circuits"=>"2","power"=>"line","voltage"=>"220000"')
```

Линия с названием, двумя цепями, шестью проводами и напряжением 220 000 вольт. Сколько линий каждого вида? Считаем словарём. Словарь заводим заново, пустым, под своим именем: консоль помнит все имена, пока QGIS открыт, и под старым именем могли остаться числа прежнего расчёта.

```python
power_counts = {}
```

```python
for feature in power_lines.getFeatures():
    power = QgsHstoreUtils.parse(feature["other_tags"])["power"]
    power_counts[power] = power_counts.get(power, 0) + 1
```

```python
power_counts
```

```
{'line': 983, 'minor_line': 2186}
```

983 + 2186 = 3169. И честный счёт того, что мы не взяли:

```python
cables = processing.run("native:extractbyexpression", {"INPUT": osm, "EXPRESSION": """hstore_to_map("other_tags")['power'] = 'cable'""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
cables.featureCount()
```

```
340
```

В Asturias на карте 340 кабелей. В расчёт они не идут, и это число стоит записать рядом с результатом.

Допущение A4 не берёт ещё один случай: линию, у которой стоит тег `location=underground`, «под землёй». Спросим, есть ли такие среди наших 3169:

```python
underground = [feature for feature in power_lines.getFeatures() if QgsHstoreUtils.parse(feature["other_tags"]).get("location") == "underground"]
```

```python
len(underground)
```

```
0
```

В Asturias таких линий нет. В другом месте они могут быть, поэтому в скрипт это условие мы запишем.

## Кирпичик 4. Перепроецировать и обрезать

Эти шаги мы уже делали с линиями BTN: сначала в метры, потом по зоне. Строк с кодом три, и каждая нужна следующей.

Первая берёт из проекта слой зоны 1 км:

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

Вторая переводит отобранные линии из градусов в метры. Её результат получает имя `osm_utm`:

```python
osm_utm = processing.run("native:reprojectlayer", {"INPUT": power_lines, "TARGET_CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

Третья обрезает `osm_utm` по зоне. Если вторую строку пропустить, Python остановится: имени `osm_utm` он не знает.

```python
clipped = processing.run("native:clip", {"INPUT": osm_utm, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
clipped.featureCount(), clipped.crs().authid()
```

```
(132, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in clipped.getFeatures()) / 1000
```

```
230.97016038914836
```

В зоне 132 объекта и 231,0 км. У BTN было 57 объектов и 221,8 км. Объектов больше в два с лишним раза, а длина почти та же: OpenStreetMap режет линии на более короткие куски.

## Кирпичик 5. Теги в поля

Каждый раз разбирать текст тегов неудобно. Вынесем два нужных тега в свои поля. Новое поле по выражению делает инструмент `native:fieldcalculator` [3]:

| Поле инструмента | Что вписываем |
|---|---|
| `INPUT` | слой |
| `FIELD_NAME` | имя нового поля |
| `FIELD_TYPE` | тип поля числом: `2` — текст |
| `FIELD_LENGTH` | наибольшая длина текста |
| `FORMULA` | выражение, по которому считается значение |
| `OUTPUT` | куда записать |

```python
with_power = processing.run("native:fieldcalculator", {"INPUT": clipped, "FIELD_NAME": "power", "FIELD_TYPE": 2, "FIELD_LENGTH": 20, "FORMULA": """hstore_to_map("other_tags")['power']""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_osm = processing.run("native:fieldcalculator", {"INPUT": with_power, "FIELD_NAME": "voltage", "FIELD_TYPE": 2, "FIELD_LENGTH": 40, "FORMULA": """hstore_to_map("other_tags")['voltage']""", "OUTPUT": "memory:"})["OUTPUT"]
```

Инструмент запускаем дважды: один запуск — одно поле. Второй берёт на вход результат первого.

```python
lines_osm.fields().names()
```

```
['osm_id', 'name', 'highway', 'waterway', 'aerialway', 'barrier', 'man_made', 'railway', 'z_order', 'other_tags', 'power', 'voltage']
```

В конце списка два новых поля. Поле `voltage` мы оставили текстом, как его записал картограф. Число из него сделает ядро.

## Кирпичик 6. Напряжение

Посмотрим, что картографы записали в тег `voltage` у наших 132 линий:

```python
voltage_tags = {}
```

```python
for feature in lines_osm.getFeatures():
    tag = feature["voltage"]
    voltage_tags[tag] = voltage_tags.get(tag, 0) + 1
```

```python
voltage_tags
```

```
{None: 39, '132000': 8, '220000': 5, '12000': 36, '30000': 25, '400000': 5, '20000': 3, '45000': 4, '30000;12000': 1, '13200': 5, '3000': 1}
```

Три вещи видны сразу.

Напряжение записано в вольтах: `220000`, а не `220`. Так требует правило OpenStreetMap: вольты, без единицы и без разделителей [4].

У одной линии два значения, `30000;12000`: на одних опорах висят две цепи. По тому же правилу значения разделяют точкой с запятой и первым пишут наибольшее [4].

И у 39 линий тега нет совсем: ключ `None`.

Перевод тега в киловольты у нас уже написан: это функция `parse_voltage` в ядре. Покажем консоли папку `scripts` и подключим ядро:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
core.parse_voltage("220000")
```

```
220.0
```

```python
core.parse_voltage("30000;12000")
```

```
30.0
```

Работает: из двух значений взято первое. А теперь линия без тега:

```python
core.parse_voltage(None)
```

```
AttributeError: 'NoneType' object has no attribute 'split'
```

Функция остановилась: у `None` нет метода `split`, делить нечего. И это правильное поведение. Ядро не должно молча превращать «неизвестно» в ноль или в какое-то «обычное» напряжение. Решать, что делать с линией без напряжения, будет тот, кто вызывает функцию: сначала спрашиваем, есть ли тег, и только потом зовём ядро.

Длину складываем в новый пустой словарь, снова под своим именем:

```python
osm_length_km = {}
```

```python
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        voltage_kv = core.parse_voltage(voltage_tag)
    else:
        voltage_kv = None
    osm_length_km[voltage_kv] = osm_length_km.get(voltage_kv, 0) + feature.geometry().length() / 1000
```

`if voltage_tag:` значит «если тег не пустой». Линии без тега получают `None` и складываются под этим ключом отдельно.

Посмотрим на словарь, округлив километры до одного знака:

```python
{voltage_kv: round(km, 1) for voltage_kv, km in osm_length_km.items()}
```

```
{None: 22.1, 132.0: 2.7, 220.0: 31.6, 12.0: 47.6, 30.0: 37.2, 400.0: 58.1, 20.0: 17.6, 45.0: 10.3, 13.2: 3.3, 3.0: 0.4}
```

Ключи идут в том порядке, в каком напряжения встретились в слое. Те же числа соберём в таблицу, по возрастанию напряжения:

| Напряжение | Длина в зоне |
|---|---|
| 3 кВ | 0,4 км |
| 12 кВ | 47,6 км |
| 13,2 кВ | 3,3 км |
| 20 кВ | 17,6 км |
| 30 кВ | 37,2 км |
| 45 кВ | 10,3 км |
| 132 кВ | 2,7 км |
| 220 кВ | 31,6 км |
| 400 кВ | 58,1 км |
| тега нет | 22,1 км |
| всего | 231,0 км |

Слагаемые в таблице округлены, поэтому их сумма даёт 230,9; итог посчитан по неокруглённым числам. Те же числа напечатает скрипт линий OSM.

У BTN было четыре класса, здесь девять точных значений. OpenStreetMap знает напряжение подробнее, но не везде: у 22,1 км из 231,0 оно не записано. Линии 400 кВ на обеих картах дают 58,1 км. Это ещё не сравнение карт, только первый взгляд: сравнивать нужно не суммы, а сами линии, место за местом.

## В файл скрипта

Соберём всё в скрипт линий OSM. Что в нём нового по сравнению с консолью:

- **Ядро подключено обычной строкой** `import linereach_core as core`. Скрипт лежит в той же папке `scripts`, что и ядро. Когда мы нажимаем **Run Script**, QGIS сам показывает Python папку запущенного файла, поэтому строка с `sys.path` в скрипте не нужна.
- **Второе условие отбора:** линии с тегом `location=underground` не берём (допущение A4). В Asturias таких нет, но скрипт должен работать и там, где они есть.
- **Проверка тегов:** у каждой линии результата значение `power` — одно из двух разрешённых.
- **Результат дописывается в файл линий.** В `lines.gpkg` уже лежит слой `lines_btn`. С `OVERWRITE: False` он останется на месте, а рядом появится `lines_osm`.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` под именем `05_02_lines_osm.py`. Это **скрипт линий OSM**, так мы будем называть его до конца книги.

```python
# Power lines of OpenStreetMap inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
power_values = ["line", "minor_line"]    # overhead lines in OpenStreetMap; power=cable and location=underground are not taken
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")


# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
if "other_tags" not in osm.fields().names():
    raise ValueError(f"lines: no field other_tags, the fields are {osm.fields().names()}")
print(f"{osm.name()}: {osm.crs().authid()}, fields {len(osm.fields())}")

# Select
expression = """hstore_to_map("other_tags")['power'] IN ('line', 'minor_line')
    AND coalesce(hstore_to_map("other_tags")['location'], '') <> 'underground'"""
power_lines = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": expression,
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"power lines of Asturias: {power_lines.featureCount()} features")
osm_utm = processing.run("native:reprojectlayer", {
    "INPUT": power_lines,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": osm_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_power = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "power",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['power']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm = processing.run("native:fieldcalculator", {
    "INPUT": with_power,
    "FIELD_NAME": "voltage",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 40,
    "FORMULA": """hstore_to_map("other_tags")['voltage']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm.setName("lines_osm")

length_km = {}                           # voltage in kV, or None when the tag is missing -> kilometres
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        voltage_kv = core.parse_voltage(voltage_tag)
    else:
        voltage_kv = None
    length_km[voltage_kv] = length_km.get(voltage_kv, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_osm.featureCount() == 0:
    raise ValueError("no OpenStreetMap power line inside zone_1km")
if lines_osm.crs().authid() != target_crs:
    raise ValueError(f"lines_osm is in {lines_osm.crs().authid()}, expected {target_crs}")
wrong_power = [feature["osm_id"] for feature in lines_osm.getFeatures() if feature["power"] not in power_values]
if wrong_power:
    raise ValueError(f"lines whose tag power is not in {power_values}: {wrong_power}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_osm.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['osm_id']} goes outside zone_1km")
print(f"lines_osm: {lines_osm.featureCount()} features, {lines_osm.crs().authid()}, {total_km:.1f} km")
for voltage_kv in sorted([key for key in length_km if key is not None]):
    print(f"  {voltage_kv} kV: {length_km[voltage_kv]:.1f} km")
if None in length_km:
    print(f"  no voltage tag: {length_km[None]:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_osm],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_osm.name()}")

if project.mapLayersByName("lines_osm"):
    print("the project already has the layer lines_osm: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_osm", "lines_osm", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_osm did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_osm, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Строки, которые читаются не сразу:

| Строка | Что делает |
|---|---|
| `import linereach_core as core` | подключает ядро под коротким именем `core` |
| `… AND …` | `AND` — «и»: должны выполняться оба условия сразу, и про `power`, и про `location` |
| `coalesce(..., '') <> 'underground'` | `<>` — «не равно». У линии без тега `location` значения нет, и сравнение «нет значения» с текстом не даёт ни «да», ни «нет»: такая линия выпала бы из отбора. `coalesce` подставляет вместо «нет значения» пустой текст, и линия остаётся |
| `if voltage_tag:` | тег есть и не пустой? |
| `feature["power"] not in power_values` | значение `power` не входит в список разрешённых |
| `sorted([key for key in length_km if key is not None])` | ключи словаря без `None`, по возрастанию: `None` с числами не сравнить, поэтому его печатаем отдельно |
| `if None in length_km:` | были ли линии без тега |

## Запускаем

Сохраняем скрипт линий OSM и нажимаем **Run Script**:

```
osm_asturias: EPSG:4326, fields 10
power lines of Asturias: 3169 features
lines_osm: 132 features, EPSG:25830, 231.0 km
  3.0 kV: 0.4 km
  12.0 kV: 47.6 km
  13.2 kV: 3.3 km
  20.0 kV: 17.6 km
  30.0 kV: 37.2 km
  45.0 kV: 10.3 km
  132.0 kV: 2.7 km
  220.0 kV: 31.6 km
  400.0 kV: 58.1 km
  no voltage tag: 22.1 km
saved: lines.gpkg, layer lines_osm
added to the project: lines_osm, 132 features, EPSG:25830
```

В списке слоёв появился `lines_osm`. Дадим двум слоям линий разные цвета: правый щелчок по слою → **Properties… → Symbology**. А потом посмотрим на карту дважды, меняя слои местами в списке.

```{figure} ../images/ch05-02-btn-on-top.png
:alt: Слой `lines_btn` (зелёный) лежит поверх слоя `lines_osm` (белый): белым видны линии, которые есть только на OpenStreetMap. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Слой `lines_btn` (зелёный) лежит поверх слоя `lines_osm` (белый): белым видны линии, которые есть только на OpenStreetMap. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

```{figure} ../images/ch05-02-osm-on-top.png
:alt: Слой `lines_osm` (белый) лежит поверх слоя `lines_btn` (зелёный): зелёным видны линии, которые есть только в BTN. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Слой `lines_osm` (белый) лежит поверх слоя `lines_btn` (зелёный): зелёным видны линии, которые есть только в BTN. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Большая часть линий есть на обеих картах, но не все: у каждой карты нашлись линии, которых нет на другой. Ради этого мы и берём две.

Запустим скрипт ещё раз: всё то же, последняя строка другая.

```
the project already has the layer lines_osm: nothing to add
```

Сохраним проект: **Project → Save**.

## Проверяем результат вторым способом

**Число из регистрации.** В плане LineReach study записано, что было известно до расчёта: длина линий OpenStreetMap в Lena — 205,1 км [7]. Это число внутри границы муниципалитета. Посчитаем то же по нашему слою:

```python
saved = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
205.1
```

Совпадает.

**Оба слоя на месте.** Скрипт дописал слой в файл, где уже был другой. Проверим, что первый не пострадал:

```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

```python
for name in ["lines_btn", "lines_osm"]:
    layer = QgsVectorLayer(f"{lines_file}|layername={name}", name, "ogr")
    km = sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000
    print(f"{name}: {layer.featureCount()} features, {km:.1f} km")
```

```
lines_btn: 57 features, 221.8 km
lines_osm: 132 features, 231.0 km
```

**Мышкой.** Инструментом **Identify Features** щёлкнем по любой линии слоя `lines_osm`. В окне результатов видны поля `power` и `voltage` и рядом поле `other_tags` с тем же, записанным текстом. Значения должны совпадать.

## Записываем скачивание в реестр данных

Откроем в VS Code папку инструмента `linereach`, файл `docs/DATA.md`. В таблице «Downloads» заменим строку D2. Вместо `<data date>` пишем момент со страницы Geofabrik, вместо `<date>` день скачивания, вместо `<md5>` свою контрольную сумму:

```markdown
| D2 | Geofabrik, extract of Asturias: file `asturias-latest.osm.pbf`, layer `lines` | OpenStreetMap data up to <data date> | <date> | MD5 `<md5>`; EPSG:4326; kept in `data/` of the workspace, not in this folder |
```

Наверху файла обновим строку версии: `Version 0.4` и дата. Потом рабочий круг git в терминале VS Code:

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
git commit -m "Data register: OpenStreetMap extract downloaded"
```

```bash
git push
```

## Это интересно

Правило «наибольшее напряжение первым» держится на аккуратности картографов, и проверить его можно на всей Asturias. Найдём теги с несколькими значениями, где первое не наибольшее:

```python
odd_tags = []
```

```python
for feature in power_lines.getFeatures():
    tag = QgsHstoreUtils.parse(feature["other_tags"]).get("voltage")
    if tag and ";" in tag:
        parts = [int(part) for part in tag.split(";")]
        if parts[0] != max(parts):
            odd_tags.append(tag)
```

```python
odd_tags
```

```
['24000;50000']
```

Одна линия из 3169, и она не в нашей зоне. Для неё ядро ответило бы 24 кВ вместо 50. Сегодня на результат это не влияет, но теперь мы знаем размер риска числом, а не на словах.

## Секреты программиста

**`featureCount()` бывает `-1`.** Это значит «источник не знает». Счёт берём у слоя, который уже прочитан в память.

**Теги — словарь.** В Python его даёт `QgsHstoreUtils.parse`, в выражении QGIS — `hstore_to_map`. Смысл один.

**«Неизвестно» не превращаем в число.** Линия без тега `voltage` остаётся линией без напряжения. Её длину считаем отдельно и показываем.

**Сначала спросить, потом звать ядро.** Функция ядра честно останавливается на пустом значении. Проверка «есть ли тег» стоит перед вызовом.

**Новому счёту — новое имя и пустой словарь.** Консоль помнит имена, пока открыт QGIS. Счётчик под старым именем продолжит старый счёт.

**Что не взяли, тоже считаем.** 340 кабелей не в расчёте, и это число записано.

## Новые термины

| Термин | Что значит |
|---|---|
| tag (тег) | пара «ключ и значение» у объекта OpenStreetMap: `power=line` |
| `.osm.pbf` | сжатый формат выгрузки OpenStreetMap |
| extract (выгрузка) | кусок OpenStreetMap на одну территорию в одном файле |
| checksum (контрольная сумма) | короткая строка, посчитанная из всех байтов файла |
| `hashlib` | модуль Python для контрольных сумм |
| `read_bytes()` | прочитать файл целиком как байты |
| `other_tags` | поле, куда GDAL складывает теги, для которых нет своего поля |
| hstore | способ записать пары «ключ и значение» одним текстом |
| `QgsHstoreUtils.parse` | из текста hstore сделать словарь Python |
| `hstore_to_map` | то же в языке выражений QGIS |
| `native:fieldcalculator` | инструмент Processing: новое поле по выражению |
| `power=line`, `power=minor_line` | воздушные линии в OpenStreetMap: большие и поменьше |

## Возможные ошибки

**Контрольная сумма не совпала.** Файл скачался не полностью, или на сайте уже лежит новая выгрузка, а сумму мы смотрим от неё. Скачиваем файл и открываем `.md5` в один заход.

**`NameError: name 'osm_utm' is not defined`.** Python не знает этого имени: строка, которая его заводит, не выполнена, или в имени опечатка. Ищем выше строку, где это имя стоит слева от знака `=`, и выполняем её.

**В словаре счёта оказались лишние ключи**, например `'01'` и `'02'` рядом с `'line'`. Имя словаря осталось от прежнего расчёта, и новый счёт дописался к старому. Заводим словарь заново, пустым, и повторяем цикл.

**`power_lines.featureCount()` отвечает `0`.** Скорее всего, в выражении перепутаны кавычки. `hasParserError()` здесь не поможет: для QGIS запись правильная, просто `"line"` в двойных кавычках он считает именем поля, а не текстом. Сверяем кавычки по таблице: имя поля в двойных, текст в одинарных.

**`SyntaxError` в строке с выражением.** Текст выражения начат одной парой кавычек, а внутри встретились такие же. Берём тройные кавычки `"""`.

**`AttributeError: 'NoneType' object has no attribute 'split'`.** Ядро позвали для линии без тега `voltage`. Перед вызовом нужен `if voltage_tag:`.

**`ModuleNotFoundError: No module named 'linereach_core'`.** В консоли не выполнена строка с `sys.path`, или скрипт линий OSM сохранён не в папку `scripts`, где лежит ядро.

**В файле линий пропал слой `lines_btn`.** В сохранении стоит `"OVERWRITE": True`: файл был удалён и создан заново. Ставим `False` и запускаем сначала скрипт линий BTN, потом скрипт линий OSM.

**Числа не такие, как в уроке.** Выгрузка другого дня. Это нормально: записываем свою дату данных.

## Проверьте на своих данных

Geofabrik делает выгрузки по регионам и странам. Для своего муниципалитета найдите на сайте свой регион, скачайте его файл и поменяйте в скрипте линий OSM одно имя файла. Посмотрите на три числа: сколько линий в зоне, какая доля длины без тега `voltage` и есть ли теги с несколькими значениями. Там, где карту рисуют меньше, линий `minor_line` может почти не быть: это не значит, что их нет на земле.

## Три вопроса

1. Почему `osm.featureCount()` ответил `-1`, а `power_lines.featureCount()` — `3169`?

:::{dropdown} Ответ
В файле `.pbf` линии собираются из точек по ходу чтения, и готового счёта в нём нет: `-1` значит «не знаю». Слой `power_lines` лежит в памяти, он уже прочитан целиком, и число его объектов известно.
:::

2. Зачем мы оставили поле `voltage` текстом, а не сразу записали число?

:::{dropdown} Ответ
В теге бывает несколько значений через точку с запятой, а бывает, что тега нет. Текст хранит то, что записал картограф, без потерь. Число из него делает одно место, функция ядра `parse_voltage`, и её правило можно проверить и поменять, не трогая данные.
:::

3. Почему ядро на линии без напряжения останавливается, а не отвечает нулём?

:::{dropdown} Ответ
Ноль — это утверждение «напряжение равно нулю», а мы знаем только то, что оно не записано. Молчаливый ноль ушёл бы в расчёт как настоящее число. Остановка заставляет решить явно: такие линии мы считаем отдельно и показываем их длину.
:::

## Три задания

1. Сколько воздушных линий всей Asturias не имеют тега `voltage`? Слой `power_lines` в консоли уже есть.

:::{dropdown} Ответ
```python
no_tag = 0
```

```python
for feature in power_lines.getFeatures():
    if "voltage" not in QgsHstoreUtils.parse(feature["other_tags"]):
        no_tag += 1
```

```python
no_tag, power_lines.featureCount()
```

```
(1137, 3169)
```

1137 линий из 3169, больше трети. `"voltage" not in словарь` спрашивает, нет ли в словаре такого ключа.
:::

2. Сколько линий слоя `lines_osm` длиннее 5 километров?

:::{dropdown} Ответ
```python
saved = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature.geometry().length() > 5000])
```

```
10
```

Десять линий из 132. Длина в метрах, поэтому сравниваем с 5000.
:::

3. В зоне 231,0 км линий OpenStreetMap, из них 22,1 км без тега напряжения. Какая это доля в процентах? Напечатайте ответ f-строкой с одним знаком после запятой.

:::{dropdown} Ответ
```python
print(f"{22.1 / 231.0 * 100:.1f} %")
```

```
9.6 %
```

Почти десятая часть длины. Для этих линий мы знаем, где они, но не знаем, какие они.
:::

## Источники

1. Geofabrik, выгрузка OpenStreetMap для Asturias: файл, момент данных, контрольная сумма, лицензия ODbL 1.0. <https://download.geofabrik.de/europe/spain/asturias.html> (открыто 14.12.2026).
2. GDAL, «OSM – OpenStreetMap XML and PBF»: пять слоёв, поле `other_tags`. <https://gdal.org/en/stable/drivers/vector/osm.html> (открыто 14.12.2026).
3. QGIS User Guide 4.4: функция `hstore_to_map` в списке функций выражений; инструмент Field calculator. <https://docs.qgis.org/4.4/en/docs/user_manual/expressions/functions_list.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html> (открыто 14.12.2026).
4. OpenStreetMap Wiki: «Key:voltage» (вольты, несколько значений через точку с запятой, наибольшее первым); «Tag:power=minor_line». <https://wiki.openstreetmap.org/wiki/Key:voltage> ; <https://wiki.openstreetmap.org/wiki/Tag:power%3Dminor_line> (открыто 14.12.2026).
5. QGIS Python API 4.4, класс `QgsHstoreUtils`. <https://qgis.org/pyqgis/4.4/core/QgsHstoreUtils.html> (открыто 14.12.2026).
6. Python, модуль `hashlib`. <https://docs.python.org/3/library/hashlib.html> (открыто 14.12.2026).
7. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года), план анализа, раздел 10 «Prior knowledge of the data». <https://doi.org/10.17605/OSF.IO/2CF6X>
8. Ответы кода получены у нас 14.12.2026 в QGIS 4.4.0 (Python 3.12.11, macOS) на выгрузке с данными до 13.12.2026, 21:20:59 UTC. © OpenStreetMap contributors. Ячейки, добавленные позже, выполнены там же 27.12.2026.
