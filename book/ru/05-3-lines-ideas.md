---
title: "Третья карта: линии IDEAS"
---

## Где мы остановились

В файле линий два слоя: линии BTN (57 объектов, 221,8 км) и линии OpenStreetMap (132 объекта, 231,0 км). Обе карты современные. Есть ещё третья, региональная: топографическая карта Asturias масштаба 1:5000. Она старше, зато подробнее. Инструмент считает по двум картам, а третья нужна LineReach study: в его плане сравниваются три. Там же стоит условие: третью карту берём, только если это позволит её лицензия [7].

Файлы и слои урока. Два имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `zone_1km` | **слой зоны 1 км** | граница Lena, расширенная на 1 км |
| `output/lines.gpkg` | **файл линий** | файл результата: линии в зоне, по слою на источник |
| `scripts/05_03_lines_ideas.py` | **скрипт линий IDEAS** | новый скрипт: берёт линии со службы IDEAS, оставляет те, что в зоне, и сохраняет |
| слой `lines_ideas` | **слой линий IDEAS** | новый слой: линии карты 1:5000 в зоне 1 км |

## Подготовка: проект и интернет

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). Ответы в этом уроке — наши [6]. Спросим, какие слои есть в проекте:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужны `zone_1km` и `boundary`. Сегодня данные приходят со службы, поэтому нужен интернет.

## Что мы хотим узнать

Где проходят линии по карте 1:5000 и все ли линии мы получили.

Второй вопрос звучит странно: если попросить слой, разве служба не отдаст его целиком? Сегодня мы увидим, что не всегда. Вопросов четыре:

1. Можно ли брать этот слой: что сказано в его лицензии.
2. Что в слое есть и чего в нём нет.
3. Сколько объектов служба отдала и сколько их на самом деле.
4. Как попросить так, чтобы получить всё, что нужно.

Новый код относится к слою QGIS.

Проверка урока:
- в файле линий три слоя: `lines_btn`, `lines_osm`, `lines_ideas`;
- число объектов, которое мы получили со службы, меньше её предела;
- то же число называет сама служба, когда мы спрашиваем её другим способом, через браузер.

## Данные урока

| Что | Источник | Версия | Система координат | Где взять |
|---|---|---|---|---|
| Линии электропередачи карты 1:5000, вся Asturias | IDEAS, служба «Servicios e Instalaciones», слой `Líneas_eléctricas` | съёмка 2003 года | EPSG:25830 | служба WFS, открываем из кода |
| Зона 1 км | слой зоны 1 км | наш файл | EPSG:25830 | уже в проекте QGIS |

### Сначала лицензия

В реестре данных этого источника ещё нет: мы внесём его сегодня, когда подтвердим лицензию для самого слоя. Подтверждение ищем у хозяина, в описании службы.

Откроем в браузере страницу слоя: <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> [1]. На ней три нужные строки:

| Строка на странице | Что в ней написано | Что это значит для нас |
|---|---|---|
| **Description** | линии электропередачи из Mapa Topográfico de Asturias 1:5.000, Fecha vuelo 2003 | карта составлена по съёмке 2003 года |
| **Copyright Text** | Servicio de Cartografía del Principado de Asturias | хозяин данных |
| **MaxRecordCount** | 1000 | это число запомним: оно понадобится |

Лицензию служба называет в своём общем описании, в каталоге службы: это её ответ на запрос `GetCapabilities`. Откроем его в браузере:

```
https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer?service=WFS&request=GetCapabilities&version=2.0.0
```

Ответ длинный. Ищем в нём поиском по странице (**Cmd+F** на macOS, **Ctrl+F** на Windows и Linux) слово `AccessConstraints`: так в каталоге называется строка с условиями доступа к данным. В ней стоит «CC BY 4.0 Principado de Asturias» [2]. Если браузер показывает ответ сплошным текстом, без слов в угловых скобках, ищем сами слова «CC BY 4.0». Это та же лицензия, что у границ муниципалитетов: пользоваться можно, подпись обязательна. Условия IDEAS просят назвать источник словами «Origen de los datos: Administración del Principado de Asturias», со ссылкой на её сайт, и указать дату последнего обновления данных [3]. Лицензию, название слоя и год съёмки дописываем сами. Для нашего слоя:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
```

Даты последнего обновления у этого слоя служба не называет: в его описании стоит только год съёмки, 2003 [1]. Его мы и пишем. Условие выполнено, слой берём. Числа этого урока получены со службы 14.12.2026. Служба живая: если данные на ней обновят, у вас числа могут быть другими, и это не ошибка кода.

Подписи на картах и в таблицах этого урока ведут к владельцам данных: Instituto Geográfico Nacional, <https://www.ign.es/>; Administración del Principado de Asturias, <https://www.asturias.es/>; OpenStreetMap, <https://www.openstreetmap.org/copyright>.

## Картина урока: спросить всё или спросить своё

```
service: 11 138 lines                   service: 11 138 lines
        |                                       |
   "give me the layer"                    "give me this rectangle"
        |                                       |
  first 1000 lines only                   609 lines: all of the rectangle
        |                                       |
   clip by the zone                        clip by the zone
        |                                       |
  214 lines, 200.4 km                     381 lines, 252.5 km
  incomplete, no error                    complete
```

Слева путь, который кажется естественным. Справа путь, которым мы пойдём в итоге. Дальше по кирпичикам: слой, первая попытка, сколько пришло, запрос по прямоугольнику, что получилось.

## Кирпичик 1. Слой со службы

Слой со службы WFS мы уже открывали, когда брали муниципалитеты. Адрес состоит из тех же частей: адрес службы, имя слоя, система координат, версия.

```python
url = "https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer"
```

```python
uri = f"url='{url}' typename='ServiciosInstalaciones:Líneas_eléctricas' srsname='EPSG:25830' version='2.0.0'"
```

В имени слоя две буквы с ударением: `Líneas_eléctricas`. Их нужно набрать именно так. С именем без ударений слой не откроется.

```python
ideas = QgsVectorLayer(uri, "ideas_asturias", "WFS")
```

```python
ideas.isValid(), ideas.featureCount(), ideas.crs().authid()
```

```
(True, 11138, 'EPSG:25830')
```

Слой открылся, в нём 11 138 линий, и они сразу в метрах: служба сама отдаёт EPSG:25830. Перепроецировать не нужно.

```python
ideas.fields().names()
```

```
['objectid', 'COD', 'TIPO', 'st_length_shape_']
```

```python
first = next(ideas.getFeatures())
```

```python
first.attributes()
```

```
[1, 90310, 'Línea eléctrica', 39.31554403]
```

Полей четыре: номер, код, тип словами и длина. Напряжения нет. Эта карта знает, где линия, и не знает, какая она.

## Кирпичик 2. Первая попытка

Обрежем слой по зоне, как делали с двумя другими картами:

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
first_try = processing.run("native:clip", {"INPUT": ideas, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
first_try.featureCount(), first_try.crs().authid()
```

```
(214, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in first_try.getFeatures()) / 1000
```

```
200.4123580986945
```

214 линий и 200,4 км. Ошибок нет. Число того же порядка, что у BTN и OpenStreetMap, и выглядит правдоподобно: карта старая, линий могло быть меньше. На этом легко остановиться.

## Кирпичик 3. Сколько на самом деле пришло

Проверим то, что обычно не проверяют. Слой говорит, что линий 11 138. Попросим их все и посчитаем:

```python
received = list(ideas.getFeatures())
```

```python
len(received), ideas.featureCount()
```

```
(1000, 11138)
```

Пришла ровно тысяча из одиннадцати тысяч. Это то самое число со страницы слоя, `MaxRecordCount`: служба отдаёт не больше 1000 объектов за один запрос. Остальные она не отдала. В своём ответе служба пишет оба числа: сколько объектов подходит, `numberMatched` (11 138), и сколько отдано, `numberReturned` (1000) [8]; отсюда слой и знает своё 11 138. Но QGIS это расхождение нам не показал: ни ошибки, ни предупреждения.

Значит, первая попытка резала по зоне не карту, а её первую тысячу линий по номерам. 200,4 км — длина тех линий зоны, которым повезло попасть в первую тысячу.

**Коротко:** число объектов в слое и число объектов, которые пришли, — разные числа. Сверяем их всегда, когда данные идут со службы.

С муниципалитетами этого не случилось по простой причине: их 78, меньше тысячи.

## Кирпичик 4. Спросить только свой прямоугольник

Вся Asturias нам не нужна. Нужны линии возле Lena. Попросим службу отдать только те объекты, которые попадают в прямоугольник вокруг нашей зоны. Для этого в адрес слоя добавляется ещё одна часть:

```python
uri_rectangle = uri + " restrictToRequestBBOX='1'"
```

`restrictToRequestBBOX='1'` говорит QGIS: когда нужны объекты в каком-то прямоугольнике, спрашивай у службы именно этот прямоугольник, а не весь слой. В окне QGIS та же настройка называется **Only request features overlapping the view extent** [4].

```python
ideas = QgsVectorLayer(uri_rectangle, "ideas_asturias", "WFS")
```

Прямоугольник вокруг зоны отдаёт метод `extent()`:

```python
zone.extent().toString(0)
```

```
'257859,4759479 : 282170,4788313'
```

Два угла прямоугольника в метрах: левый нижний и правый верхний. Метод `toString(0)` показывает прямоугольник текстом, 0 — без знаков после запятой. Теперь запрос. `QgsFeatureRequest` мы уже использовали с выражением; у него есть и отбор по прямоугольнику, `setFilterRect` [5]:

```python
in_rectangle = list(ideas.getFeatures(QgsFeatureRequest().setFilterRect(zone.extent())))
```

```python
len(in_rectangle)
```

```
609
```

609 линий. Это меньше тысячи, значит, служба отдала прямоугольник целиком и ничего не обрезала. Вот теперь можно резать по зоне:

```python
lines_ideas = processing.run("native:clip", {"INPUT": ideas, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_ideas.featureCount(), lines_ideas.crs().authid()
```

```
(381, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in lines_ideas.getFeatures()) / 1000
```

```
252.48855345722976
```

| | Слой целиком, потом обрезка | Прямоугольник, потом обрезка |
|---|---|---|
| пришло со службы | 1000 из 11 138 | 609 из 609 |
| линий в зоне | 214 | 381 |
| длина в зоне | 200,4 км | 252,5 км |
| ошибка или предупреждение | нет | нет |

Первая попытка потеряла 52,1 км, пятую часть длины, и ничем себя не выдала.

Проверим обрезку счётом. Прямоугольник шире зоны, поэтому общие точки с зоной есть не у всех 609 линий. Метод геометрии `intersects` отвечает, есть ли у двух геометрий общие точки:

```python
zone_geometry = next(zone.getFeatures()).geometry()
```

```python
len([feature for feature in in_rectangle if feature.geometry().intersects(zone_geometry)])
```

```
381
```

Из 609 линий прямоугольника общие точки с зоной есть у 381. Столько же объектов дала обрезка.

## Кирпичик 5. Что получилось

```python
{feature["TIPO"] for feature in lines_ideas.getFeatures()}
```

```
{'Línea eléctrica'}
```

У всех 381 линии один тип. Делить их не по чему.

```python
lengths = sorted([feature.geometry().length() for feature in lines_ideas.getFeatures()])
```

```python
round(lengths[0], 1), round(lengths[-1], 1)
```

```
(4.3, 7007.1)
```

```python
len([length for length in lengths if length < 100])
```

```
100
```

Самый короткий объект 4,3 метра, самый длинный 7 километров, и сто объектов короче ста метров. Карта 1:5000 рисует линии мелкими кусками.

Три карты рядом:

| Карта | Объектов в зоне | Длина в зоне | Что знает о напряжении | Возраст данных |
|---|---|---|---|---|
| BTN | 57 | 221,8 км | четыре класса | линии внесены в 2016–2025 годах |
| OpenStreetMap | 132 | 231,0 км | точное значение, но не у всех | данные до 13.12.2026 |
| IDEAS 1:5000 | 381 | 252,5 км | ничего | съёмка 2003 года |

У самой старой карты линий больше всего. Почему, по одним суммам не сказать: линии могли убрать под землю, снести или просто не нанести на новые карты. Это вопрос к сравнению карт место за местом, а не к трём числам.

## В файл скрипта

Соберём всё в скрипт линий IDEAS. Что в нём нового по сравнению с консолью:

- **Предел службы записан настройкой** `service_limit = 1000`, с комментарием о том, что это за число. Берём его со страницы слоя, из строки **MaxRecordCount**.
- **Скрипт сам проверяет, что ответ полный.** Если в прямоугольнике окажется 1000 объектов или больше, он остановится: ответ службы мог быть обрезан.
- **Обрезка сверяется со счётом:** число объектов после обрезки равно числу линий прямоугольника, у которых есть общие точки с зоной.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` под именем `05_03_lines_ideas.py`. Это **скрипт линий IDEAS**, так мы будем называть его до конца книги.

```python
# Power lines of the 1:5000 map of Asturias (IDEAS) inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project. The service needs the internet.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

from pathlib import Path

import processing
from qgis.core import QgsFeatureRequest, QgsProject, QgsVectorLayer

# Take the data
url = "https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer"
type_name = "ServiciosInstalaciones:Líneas_eléctricas"
service_limit = 1000                     # the service gives at most 1000 features per request
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")
uri = f"url='{url}' typename='{type_name}' srsname='{target_crs}' version='2.0.0' restrictToRequestBBOX='1'"

# Check the input
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
ideas = QgsVectorLayer(uri, "ideas_asturias", "WFS")
if not ideas.isValid():
    raise ValueError(f"the layer {type_name} did not open: check the internet and the name of the layer")
if ideas.crs().authid() != target_crs:
    raise ValueError(f"{type_name} came in {ideas.crs().authid()}, expected {target_crs}")
print(f"{ideas.name()}: {ideas.featureCount()} features in the service, {ideas.crs().authid()}")

# Select
in_rectangle = list(ideas.getFeatures(QgsFeatureRequest().setFilterRect(zone.extent())))
print(f"in the rectangle of zone_1km: {len(in_rectangle)} features, the limit of the service is {service_limit}")
if len(in_rectangle) >= service_limit:
    raise ValueError(f"the rectangle holds {len(in_rectangle)} features: the service cuts the answer at {service_limit}, the result would be incomplete")
lines_ideas = processing.run("native:clip", {
    "INPUT": ideas,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_ideas.setName("lines_ideas")

# Calculate
total_km = sum(feature.geometry().length() for feature in lines_ideas.getFeatures()) / 1000
zone_geometry = next(zone.getFeatures()).geometry()
touching = len([feature for feature in in_rectangle if feature.geometry().intersects(zone_geometry)])

# Check the result
if lines_ideas.featureCount() == 0:
    raise ValueError("no IDEAS power line inside zone_1km")
if lines_ideas.crs().authid() != target_crs:
    raise ValueError(f"lines_ideas is in {lines_ideas.crs().authid()}, expected {target_crs}")
if lines_ideas.featureCount() != touching:
    raise ValueError(f"the clip gave {lines_ideas.featureCount()} features, but {touching} features of the rectangle touch the zone")
zone_with_tolerance = zone_geometry.buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_ideas.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['objectid']} goes outside zone_1km")
print(f"lines_ideas: {lines_ideas.featureCount()} features, {lines_ideas.crs().authid()}, {total_km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_ideas],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_ideas.name()}")

if project.mapLayersByName("lines_ideas"):
    print("the project already has the layer lines_ideas: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_ideas", "lines_ideas", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_ideas did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_ideas, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Строки, которые читаются не сразу:

| Строка | Что делает |
|---|---|
| `QgsFeatureRequest().setFilterRect(zone.extent())` | запрос: только объекты в прямоугольнике вокруг зоны |
| `if len(in_rectangle) >= service_limit:` | пришло столько же, сколько служба отдаёт самое большее? Тогда ответ мог быть обрезан |
| `feature.geometry().intersects(zone_geometry)` | есть ли у линии общие точки с зоной |
| `lines_ideas.featureCount() != touching` | обрезка дала не столько объектов, сколько линий имеет общие точки с зоной |

## Запускаем

Сохраняем скрипт линий IDEAS и нажимаем **Run Script**:

```
ideas_asturias: 11138 features in the service, EPSG:25830
in the rectangle of zone_1km: 609 features, the limit of the service is 1000
lines_ideas: 381 features, EPSG:25830, 252.5 km
saved: lines.gpkg, layer lines_ideas
added to the project: lines_ideas, 381 features, EPSG:25830
```

В списке слоёв появился `lines_ideas`. Дадим ему третий цвет.

```{figure} ../images/ch05-03-three-maps.png
:alt: Карта проекта QGIS: граница Lena, зона 1 км и три слоя линий разных цветов, `lines_ideas` сверху. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Карта проекта QGIS: граница Lena, зона 1 км и три слоя линий разных цветов, `lines_ideas` сверху. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Запустим скрипт ещё раз: всё то же, последняя строка другая.

```
the project already has the layer lines_ideas: nothing to add
```

Сохраним проект: **Project → Save**.

## Проверяем результат вторым способом

**Спросим службу иначе.** У той же службы есть второй вход, не WFS, а страница запросов. Она умеет отвечать одним числом: сколько объектов подходит под условие. Откроем в браузере адрес:

```
https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6/query?where=1%3D1&returnCountOnly=true&f=json
```

```
{"count":11138}
```

Всего линий 11 138, как сказал слой. Теперь тот же вопрос для нашего прямоугольника. Его углы мы уже знаем: `257859,4759479` и `282170,4788313`.

```
https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6/query?where=1%3D1&geometry=257859,4759479,282170,4788313&geometryType=esriGeometryEnvelope&inSR=25830&spatialRel=esriSpatialRelIntersects&returnCountOnly=true&f=json
```

```
{"count":609}
```

609: столько же, сколько получил наш запрос из QGIS. Два разных входа службы называют одно число.

**Три слоя на месте.**

```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

Цикл в консоли заканчиваем как обычно: после последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
for name in ["lines_btn", "lines_osm", "lines_ideas"]:
    layer = QgsVectorLayer(f"{lines_file}|layername={name}", name, "ogr")
    km = sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000
    print(f"{name}: {layer.featureCount()} features, {km:.1f} km")
```

```
lines_btn: 57 features, 221.8 km
lines_osm: 132 features, 231.0 km
lines_ideas: 381 features, 252.5 km
```

**Мышкой.** Правый щелчок по слою `lines_ideas` и **Open Attribute Table**: в заголовке окна 381 объект, в поле `TIPO` везде одно значение.

## Записываем в реестр данных

Откроем в VS Code папку инструмента `linereach`, файл `docs/DATA.md`. Этого источника в реестре ещё нет, поэтому добавим четыре строки и обновим строку версии. MTA05 в первой из них — сокращённое имя карты, Mapa Topográfico de Asturias 1:5.000.

В первую таблицу, «Sources», после строки D3 добавим строку D3b. Лицензию пишем так, как её назвала сама служба, и вместо `<date>` ставим день, когда мы читали её описание:

```markdown
| D3b | IDEAS, Principado de Asturias: power lines of the 1:5000 topographic map of Asturias (MTA05), flight of 2003 | overhead lines | IDEAS, WFS service "Servicios e Instalaciones", layer `Líneas_eléctricas` | CC BY 4.0, as the service itself states (`AccessConstraints` of its WFS capabilities: "CC BY 4.0 Principado de Asturias"; read on <date>) |
```

В раздел «Attribution» добавим строку:

```markdown
- D3b: `Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)`, linked to [asturias.es](https://www.asturias.es/)
```

В раздел «Conditions» добавим строку D3b:

```markdown
- **D3b.** Licence confirmed for this layer before the download for the tool. The service returns at most 1,000 features per request: the layer is read by the rectangle of the zone, and the number of features received is checked against that limit.
```

В таблицу «Downloads» после строки D3 добавим строку D3b, вместо `<date>` день скачивания:

```markdown
| D3b | IDEAS WFS, `ServiciosInstalaciones:Líneas_eléctricas`, read by the rectangle of the 1 km zone | flight of 2003 | <date> | 609 features in the rectangle, 381 inside the zone, EPSG:25830; the result is kept in `output/lines.gpkg` of the workspace, not in this folder |
```

Наверху файла обновим строку версии: `Version 0.5` и дата. Потом рабочий круг git:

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
git commit -m "Data register: IDEAS 1:5000 lines, licence confirmed and layer read"
```

```bash
git push
```

## Это интересно

Предел в тысячу объектов не ошибка службы, а её защита: без него один запрос «дай всё» мог бы занять сервер надолго. Такой предел есть у многих служб, и у каждой свой. Плохо другое: в QGIS слой с обрезанным списком выглядит точно так же, как полный. Поэтому число на странице слоя, `MaxRecordCount`, стоит читать до первого запроса, а не после странного результата.

## Секреты программиста

**Сколько обещано и сколько пришло.** `featureCount()` говорит, сколько объектов в слое. `len(list(layer.getFeatures()))` говорит, сколько дошло до нас. У службы эти числа могут не совпасть.

**Спрашивать только своё.** Запрос по прямоугольнику быстрее, легче для службы и, главное, помещается в её предел.

**Круглое число в ответе — повод остановиться.** Ровно 1000, ровно 500, ровно 10 000 объектов почти всегда значат предел, а не данные.

**Правдоподобный результат не значит верный.** 200,4 км выглядели разумно. Ошибку нашла не интуиция, а сверка двух чисел.

**Лицензию читаем у хозяина.** Не в чужой статье и не по памяти, а в описании самой службы, и записываем, когда прочитали.

## Новые термины

| Термин | Что значит |
|---|---|
| IDEAS | Infraestructura de Datos Espaciales de Asturias, служба геоданных Principado de Asturias |
| MTA05 | Mapa Topográfico de Asturias масштаба 1:5000 |
| `MaxRecordCount` | наибольшее число объектов, которое служба отдаёт за один запрос |
| bounding box (прямоугольник охвата) | прямоугольник со сторонами по осям координат, в который вписан объект или слой |
| `restrictToRequestBBOX` | часть адреса слоя WFS: спрашивать у службы только нужный прямоугольник |
| `setFilterRect` | отбор по прямоугольнику в запросе `QgsFeatureRequest` |
| `intersects` | метод геометрии: есть ли общие точки с другой геометрией |
| `AccessConstraints` | строка в каталоге службы (`GetCapabilities`) с условиями доступа к данным |
| `numberMatched`, `numberReturned` | два числа в ответе службы WFS: сколько объектов подходит под запрос и сколько отдано |

## Возможные ошибки

**`isValid()` отвечает `False`.** Нет интернета, или в имени слоя пропущены ударения: `Lineas_electricas` вместо `Líneas_eléctricas`.

**В зоне 214 линий и 200,4 км.** В адресе слоя нет `restrictToRequestBBOX='1'`: служба отдала первую тысячу линий всей Asturias, и обрезка шла по ней.

**`ValueError: the rectangle holds … features…`** — в прямоугольнике зоны тысяча линий или больше, и ответ службы мог быть обрезан. Для Lena так не бывает. Для большого муниципалитета прямоугольник придётся делить на части.

**Служба отвечает долго или не отвечает.** Службы IDEAS иногда недоступны. Пробуем позже: результат прошлого запуска лежит в файле линий и от службы уже не зависит.

**В таблице атрибутов буквы с ударением показаны значками.** Это отображение, а не данные. Проверяем кодом: `first["TIPO"]` должно отвечать `'Línea eléctrica'`.

## Проверьте на своих данных

Этот слой есть только в Asturias. В другом регионе Испании ищите службу геоданных своего региона: у многих есть топографическая карта 1:5000 или 1:10 000 с линиями. Перед тем как брать слой, прочитайте у хозяина три вещи: лицензию, год данных и предел объектов на запрос. Потом сверьте, сколько объектов обещано и сколько пришло. Если своей региональной карты нет, инструмент работает и с двумя источниками.

## Три вопроса

1. Почему первая попытка не дала ошибки, хотя потеряла пятую часть линий?

:::{dropdown} Ответ
С точки зрения службы всё прошло правильно: её спросили, она отдала столько, сколько отдаёт за один запрос. С точки зрения QGIS тоже: он получил объекты и обрезал их. Служба даже написала в ответе, что отдала 1000 из 11 138, но QGIS нам этого не показал. Заметить потерю может только тот, кто сверит число обещанных объектов с числом пришедших.
:::

2. Почему с муниципалитетами этой ловушки не было?

:::{dropdown} Ответ
Их 78, меньше предела службы в 1000 объектов. Запрос «дай весь слой» помещался в один ответ. Ловушка появляется, когда объектов в слое больше, чем служба отдаёт за раз.
:::

3. Что значит, если в прямоугольнике окажется ровно 1000 объектов?

:::{dropdown} Ответ
Что ответу нельзя верить. Объектов могло быть ровно 1000, а могло быть больше, и служба отрезала остальные. Отличить одно от другого по ответу нельзя, поэтому скрипт в этом случае останавливается.
:::

## Три задания

1. Сколько километров линий IDEAS лежит внутри самой границы Lena, без километра вокруг?

:::{dropdown} Ответ
```python
saved = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
226.4
```

226,4 км. У BTN внутри границы было 202,5 км, у OpenStreetMap 205,1 км.
:::

2. Сколько линий слоя `lines_ideas` длиннее 5 километров? Сравните с OpenStreetMap, где таких было 10.

:::{dropdown} Ответ
```python
saved = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature.geometry().length() > 5000])
```

```
5
```

Пять из 381. Линий в три раза больше, чем у OpenStreetMap, а длинных вдвое меньше: карта 1:5000 режет линии мельче.
:::

3. Первая попытка дала 200,4 км, верный ответ 252,5 км. Какую долю длины получила первая попытка? Напечатайте f-строкой без знаков после запятой.

:::{dropdown} Ответ
```python
print(f"{200.4 / 252.5 * 100:.0f} %")
```

```
79 %
```

Четыре пятых. Пятая часть линий пропала без единого сообщения.
:::

## Источники

1. IDEAS, служба «Servicios e Instalaciones», слой 6 «Líneas eléctricas»: описание, год съёмки, `MaxRecordCount`. <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> (открыто 14.12.2026).
2. IDEAS, описание службы WFS «Servicios e Instalaciones» (GetCapabilities): источник данных MTA05; условия доступа, строка `AccessConstraints`: «CC BY 4.0 Principado de Asturias». <https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer?service=WFS&request=GetCapabilities&version=2.0.0> (открыто 14.12.2026).
3. IDEAS, «Licencias y términos de uso»: CC BY 4.0, слова «Origen de los datos: Administración del Principado de Asturias» и дата последнего обновления. <https://ideas.asturias.es/licencias-terminos-uso> (открыто 14.12.2026).
4. QGIS User Guide 4.4, «Working with OGC / ISO protocols», WFS: настройка «Only request features overlapping the view extent». <https://docs.qgis.org/4.4/en/docs/user_manual/working_with_ogc/ogc_client_support.html> (открыто 14.12.2026).
5. QGIS Python API 4.4, класс `QgsFeatureRequest` (`setFilterRect`). <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> (открыто 14.12.2026).
6. Ответы кода и службы получены у нас 14.12.2026 в QGIS 4.4.0 (Python 3.12.11, macOS).
7. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года), план анализа, раздел 11, условие «IDEAS licence». <https://doi.org/10.17605/OSF.IO/2CF6X>
8. Open Geospatial Consortium, «OGC Web Feature Service 2.0 Interface Standard – With Corrigendum» (OGC 09-025r2), разделы 7.7.4.2 и 7.7.4.3: `numberMatched` и `numberReturned`. <https://docs.ogc.org/is/09-025r2/09-025r2.html> (открыто 27.12.2026).
