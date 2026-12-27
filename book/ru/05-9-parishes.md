---
title: "Приходы и проверка сумм"
---

## Где мы остановились

В проекте есть слой жилых зданий Lena: 4183 здания и 8196 жилищ, по одному объекту на здание, с полями `localId`, `currentUse` и `numberOfDwellings`. Этот слой остаётся у того, кто запускает инструмент: публиковать данные по отдельным домам мы не будем. В открытых результатах будут только итоги по частям муниципалитета, и там, где жилых зданий меньше пяти, числа не будет совсем.

Части муниципалитета в Asturias — это приходы. Сегодня мы возьмём их и посчитаем жилые здания и жилища в каждом приходе. Отсюда же вырастает одно из наших правил проверки, «Суммы»: жилища, сложенные по приходам, должны дать ровно столько же, сколько жилища, сложенные по зданиям. Если суммы разошлись, значит, какой-то дом потерялся или посчитан дважды.

Файлы и слои урока. Три имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `residential_buildings` | **слой жилых зданий** | жилые здания Lena с числом жилищ, из файла зданий `output/buildings.gpkg` |
| `scripts/05_09_parishes.py` | **скрипт приходов** | новый скрипт: берёт приходы со службы, считает в каждом жилые здания и жилища и сохраняет |
| `output/parishes.gpkg` | **файл приходов** | новый файл результата |
| слой `parishes` | **слой приходов** | новый слой: приходы Lena с числом жилых зданий и жилищ |

В папке инструмента `linereach` сегодня меняется реестр данных `docs/DATA.md`.

## Подготовка: слой жилых зданий

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'residential_buildings', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Сегодня нужен `residential_buildings`.

**Если `residential_buildings` в списке нет**, откроем в редакторе скрипт зданий `scripts/05_08_buildings.py`, нажмём **Run Script** и сохраним проект.

## Что мы хотим узнать

Сколько жилых зданий и жилищ в каждом приходе Lena и сходятся ли суммы по приходам с суммой по зданиям.

Картина урока:

```
map service (REST)            each building gets its parish          each parish gets its totals

query -> answer in JSON  ->   building + code of the parish   ->     parish + count + sum
24 parishes of Lena           (join by location)                     (join by the field code)

                                            check: sum over parishes + outside = sum over buildings
```

Четыре шага:

1. **Взять приходы со службы.** Служба карт IDEAS отвечает на запрос текстом JSON. Сначала мы прочитаем этот ответ глазами, потом сделаем из него слой.
2. **Дать каждому дому его приход.** По положению: в каком приходе стоит здание, код того прихода оно и получает.
3. **Сложить жилища по приходам и приписать итоги приходам.** Итоги лежат в отдельной таблице, а к слою приходов их присоединяем по общему полю, коду прихода.
4. **Проверить суммы.** Сумма по приходам плюс то, что не попало ни в один приход, должна дать сумму по зданиям.

Новый код относится к слою QGIS: служба, слои, положение, поля. Ядро сегодня не меняется.

Проверка урока: в файле приходов 24 прихода, и сумма жилищ по приходам вместе с жилищами вне приходов равна 8196.

## Данные урока

| Что | Источник | Версия | Система координат | Где взять |
|---|---|---|---|---|
| Приходы Lena | IDEAS, Principado de Asturias: служба карт «UnidadesAdministrativas», слой «Parroquias» | состояние службы в день запроса | EPSG:25830 (так мы просим у службы) | запрос ниже |
| Жилые здания | слой жилых зданий из файла зданий | выпуск кадастра 21.08.2026 | EPSG:25830 | уже в проекте QGIS |

Слой приходов, по его описанию, сделан для статистики и не является официальной границей; его пересматривают раз в год [1]. Для нашей задачи это то, что нужно: мы складываем жилища по частям муниципалитета, а не решаем, чья земля. Лицензия у службы — CC BY 4.0, подпись та же, что у границы, только без добавки про IGN: правообладатель слоя Parroquias — сам Principado [1]:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)
```

Под итогами по приходам, где жилища взяты из кадастра, ставим и вторую подпись:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
```

## Кирпичик 1. Запрос к службе — это адрес

Служба карт IDEAS — это сервер, который отвечает на вопросы, заданные адресом в браузере. Такие службы называют REST: вопрос — это адрес с параметрами, ответ — текст. Ничего устанавливать не нужно, работает обычный браузер.

Сначала посмотрим на сам слой приходов. Открываем в браузере:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3>

Это страница слоя номер 3 службы «UnidadesAdministrativas». На ней:

| Что на странице | Что там у приходов |
|---|---|
| Name | Parroquias |
| Fields | среди полей: `concejo` (муниципалитет), `code` (код прихода), `topo_ofi` (название), `shape` (контур) |
| MaxRecordCount | 2000: больше двух тысяч объектов за один ответ служба не отдаёт |
| Supported Query Formats | JSON, geoJSON, PBF |

Вопросы слою задают по адресу слоя с добавкой `/query`. Сам вопрос пишется параметрами после знака `?` в адресе [5]:

| Параметр | Что значит | У нас |
|---|---|---|
| `where` | условие отбора, как в выражении QGIS | `concejo = 'LENA'` |
| `outFields` | какие поля вернуть | `code,topo_ofi` |
| `outSR` | в какой системе координат вернуть контуры | `25830` |
| `f` | в каком формате ответ | `geojson` |

В адресе нельзя писать пробелы, кавычки и запятые как есть: у них там свой смысл. Их заменяют кодами: пробел — `+`, `'` — `%27`, `=` — `%3D`, `,` — `%2C`. Делать это руками неудобно и легко ошибиться. Это делает функция `urlencode` из модуля `urllib.parse`, который входит в Python [2]. Подключим её:

```python
from urllib.parse import urlencode
```

Адрес места для вопросов:

```python
service = "https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query"
```

Параметры запишем словарём: ключ — имя параметра, значение — то, что просим. Для начала напишем название муниципалитета так, как его пишем мы:

```python
query = {"where": "concejo = 'Lena'", "outFields": "code,topo_ofi", "outSR": "25830", "f": "geojson"}
```

Соберём адрес. `urlencode(query)` превращает словарь в строку параметров, а f-строка ставит её после адреса службы и знака `?`:

```python
url = f"{service}?{urlencode(query)}"
```

```python
url
```

```
'https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=concejo+%3D+%27Lena%27&outFields=code%2Ctopo_ofi&outSR=25830&f=geojson'
```

Видно, как `urlencode` заменил пробелы, кавычки, знак равенства и запятую.

**Коротко:** вопрос к службе REST — это адрес с параметрами; параметры пишем словарём, а `urlencode` делает из него правильную строку адреса.

## Кирпичик 2. Ответ: JSON и слой

Сделаем из этого адреса слой. Провайдер `ogr` умеет читать ответ службы прямо по адресу, как файл:

```python
attempt = QgsVectorLayer(url, "parishes_service", "ogr")
```

```python
attempt.isValid(), attempt.featureCount()
```

```
(True, 0)
```

Слой открылся, но в нём ноль приходов. Ошибки нет: служба честно ответила, что приходов с `concejo = 'Lena'` у неё нет. Как же она пишет муниципалитеты? Спросим у неё все разные значения поля `concejo`, без контуров. Открываем в браузере:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=1%3D1&outFields=concejo&returnDistinctValues=true&returnGeometry=false&f=json>

Здесь `where=1%3D1` — условие `1=1`, верное для всех приходов, `returnDistinctValues=true` — каждое значение по одному разу, `returnGeometry=false` — без контуров. В ответе 78 названий муниципалитетов, и все они записаны заглавными буквами: `ALLANDE`, `ALLER`, …, `LENA`.

Условие `where` сравнивает текст буква в букву, и `Lena` для службы — не `LENA`. Исправим условие в словаре и соберём адрес заново:

```python
query["where"] = "concejo = 'LENA'"
```

```python
url = f"{service}?{urlencode(query)}"
```

Прежде чем делать слой, посмотрим на сам ответ глазами. Напечатаем адрес (`url` в консоли), скопируем его без кавычек и откроем в браузере. Браузер покажет текст. Это GeoJSON, разновидность JSON для географических данных. В сокращении он устроен так:

```
{"type": "FeatureCollection",
 "crs": {...},
 "features": [
   {"type": "Feature",
    "geometry": {"type": "Polygon", "coordinates": [[[x, y], [x, y], ...]]},
    "properties": {"code": "331500", "topo_ofi": "PIÑERA"}},
   ...
 ]}
```

JSON устроен как словари и списки Python: фигурные скобки — словарь «ключ: значение», квадратные — список. Ответ — словарь. В нём под ключом `features` лежит список объектов. У каждого объекта есть `geometry`, контур с координатами, и `properties`, поля, которые мы просили. Слой QGIS провайдер `ogr` строит ровно из этого: объект — из каждого элемента `features`, поля — из `properties`, контур — из `geometry`.

Теперь слой:

```python
parishes = QgsVectorLayer(url, "parishes_service", "ogr")
```

```python
parishes.isValid(), parishes.featureCount(), parishes.crs().authid()
```

```
(True, 24, 'EPSG:25830')
```

24 прихода, и в той системе координат, которую мы попросили параметром `outSR`.

```python
parishes.fields().names()
```

```
['code', 'topo_ofi']
```

Ровно два поля, которые мы просили в `outFields`. Первый приход:

```python
first_parish = next(parishes.getFeatures())
```

```python
first_parish["code"], first_parish["topo_ofi"]
```

```
('331500', 'PIÑERA')
```

**Полный ли ответ?** У слоя есть предел: 2000 объектов за ответ. Приходов 24, до предела далеко. Но то, что пришло, стоит сверить с тем, что служба считает сама. Для этого есть параметр `returnCountOnly`: служба отвечает не объектами, а их числом. Откроем в браузере:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=concejo%3D%27LENA%27&returnCountOnly=true&f=json>

Ответ:

```
{"count":24}
```

Служба знает 24 прихода Lena, и 24 пришли в слой.

**Коротко:** служба отвечает текстом JSON; `ogr` делает из ответа слой; условие `where` сравнивает текст буква в букву; число пришедших объектов сверяем с числом, которое называет служба.

## Кирпичик 3. Каждому дому — свой приход

Теперь нужно узнать, в каком приходе стоит каждое жилое здание. Для этого есть инструмент Processing `native:joinattributesbylocation`; в панели **Processing Toolbox** он называется **Join attributes by location** [3]. Он берёт слой, к которому присоединяем (`INPUT`, у нас здания), и слой, из которого берём поля (`JOIN`, у нас приходы). Каждое здание получает поля того прихода, с которым у него есть нужное отношение по положению.

Слой жилых зданий:

```python
buildings = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
buildings.featureCount(), buildings.crs().authid()
```

```
(4183, 'EPSG:25830')
```

Оба слоя в EPSG:25830, можно сравнивать положение.

Присоединяем. Строка длинная, это одна ячейка:

```python
with_parish = processing.run("native:joinattributesbylocation", {"INPUT": buildings, "JOIN": parishes, "PREDICATE": [0], "JOIN_FIELDS": ["code", "topo_ofi"], "METHOD": 2, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Параметр | Что значит |
|---|---|
| `"INPUT": buildings` | к какому слою присоединяем: здания |
| `"JOIN": parishes` | откуда берём поля: приходы |
| `"PREDICATE": [0]` | какое отношение по положению: `0` — пересекаются (intersects) |
| `"JOIN_FIELDS": ["code", "topo_ofi"]` | какие поля прихода записать зданию |
| `"METHOD": 2` | если здание пересекает два прихода, взять тот, с которым общая площадь больше |
| `"DISCARD_NONMATCHING": False` | здания без прихода не выбрасывать: они остаются с пустыми полями |
| `"PREFIX": ""` | к именам присоединённых полей ничего не добавлять |

Почему `METHOD: 2`? У инструмента три способа на случай, когда здание пересекает несколько приходов. `0` — создать отдельный объект на каждый приход: здание раздвоится, и его жилища попадут в оба прихода. `1` — взять первый попавшийся приход. `2` — взять приход с наибольшей общей площадью. Нам нужно, чтобы каждое здание попало ровно в один приход, и в тот, где оно стоит большей частью. Это `2`.

И почему `DISCARD_NONMATCHING: False`? Если здание не попало ни в один приход, мы хотим об этом знать, а не потерять его молча.

```python
with_parish.featureCount(), with_parish.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'code', 'topo_ofi'])
```

4183 здания, столько же, сколько было, и у каждого добавились поля `code` и `topo_ofi`. Есть ли здания, которым приход не достался?

```python
outside = [f for f in with_parish.getFeatures() if f["code"] is None]
```

```python
len(outside), sum(f["numberOfDwellings"] for f in outside)
```

```
(2, 2)
```

Два здания. В открытые результаты, то есть в таблицу по территориям, жилища этих двух зданий не идут: по правилу из задания итог не показывается там, где жилых зданий меньше пяти. Здесь, в проверке сумм, этот остаток виден: без него суммы не сойдутся.

Что это за здания? Посмотрим, как далеко каждое из них стоит от границы муниципалитета. Сначала берём геометрию границы из слоя `boundary`:

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

Потом расстояние от каждого из двух зданий до границы, в метрах, с одним знаком после запятой:

```python
[round(f.geometry().distance(boundary_geometry), 1) for f in outside]
```

```
[148.1, 8.4]
```

8,4 и 148,1 метра: это те два жилых здания кадастра Lena, которые целиком стоят за границей муниципалитета. Карта приходов подогнана к той же границе, и за ней приходов Lena нет. В допущении A8 записаны четыре жилых здания, которые не лежат внутри границы: два стоят за ней, два её пересекают. Без прихода остались только первые два. Здания, которые пересекают линию границы, приход получили: они пересекаются с приходом Lena своей частью внутри границы.

**Коротко:** `native:joinattributesbylocation` даёт каждому зданию поля прихода, в котором оно стоит; `METHOD: 2` — ровно один приход на здание; 2 здания за границей остались без прихода.

## Кирпичик 4. Сумма жилищ по приходам

Теперь у каждого здания есть код прихода. Сложить жилища по кодам можно словарём, как мы делали не раз. Но у Processing есть инструмент, который делает это сразу и выдаёт таблицу: `native:statisticsbycategories` [4]. Он делит объекты на группы по значению одного поля (категории) и для каждой группы считает сводные числа по другому полю.

```python
by_parish = processing.run("native:statisticsbycategories", {"INPUT": with_parish, "VALUES_FIELD_NAME": "numberOfDwellings", "CATEGORIES_FIELD_NAME": ["code"], "OUTPUT": "memory:"})["OUTPUT"]
```

| Параметр | Что значит |
|---|---|
| `"VALUES_FIELD_NAME": "numberOfDwellings"` | что считаем: число жилищ |
| `"CATEGORIES_FIELD_NAME": ["code"]` | по какому полю делим на группы: код прихода |

```python
by_parish.featureCount(), by_parish.fields().names()
```

```
(25, ['code', 'count', 'unique', 'min', 'max', 'range', 'sum', 'mean', 'median', 'stddev', 'minority', 'majority', 'q1', 'q3', 'iqr'])
```

Это таблица без контуров: по строке на группу. Строк 25: 24 прихода и ещё одна группа, о ней ниже. Из всех столбцов нам нужны два: `count` — сколько объектов в группе, то есть жилых зданий, и `sum` — сумма жилищ.

Посмотрим на две строки таблицы: на группу без кода и на один приход, La Pola. Строку прихода найдём по коду. Код видно в ответе службы, который мы открывали в браузере. Ищем там `POLA, LA` (**Cmd+F** на macOS, **Ctrl+F** на Windows и Linux): так служба пишет это название. Рядом, в тех же `properties`, стоит код `331600`. Теперь обе строки. Это цикл из трёх строк, одна ячейка. После последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
for f in by_parish.getFeatures():
    if f["code"] in [None, "331600"]:
        print(f["code"], f["count"], f["sum"])
```

```
None 2 2.0
331600 966 4550.0
```

Двадцать пятая группа — `None`: два здания без прихода. Инструмент не выбросил их, а собрал в свою группу. Сумма пришла дробным числом, `4550.0`: инструмент всегда отвечает так, какое бы поле ни было.

**Коротко:** `native:statisticsbycategories` делит здания по коду прихода и считает для каждой группы число зданий (`count`) и сумму жилищ (`sum`).

## Кирпичик 5. Присоединение по полю

Итоги лежат в таблице, а приходы — в слое с контурами. Чтобы получить приходы с итогами, нужно поставить каждой строке таблицы её приход. Общее у них — код прихода: в таблице он в поле `code`, в слое приходов тоже в поле `code`.

Такое поле называют ключом. Присоединение по ключу — то же, что в поле делает инженер с двумя журналами: в одном пикеты с координатами, в другом пикеты с отметками, и строки сводят по номеру пикета. Инструмент Processing для этого — `native:joinattributestable`, в панели **Processing Toolbox** — **Join attributes by field value** [3]:

```python
parishes_counted = processing.run("native:joinattributestable", {"INPUT": parishes, "FIELD": "code", "INPUT_2": by_parish, "FIELD_2": "code", "FIELDS_TO_COPY": ["count", "sum"], "METHOD": 1, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Параметр | Что значит |
|---|---|
| `"INPUT": parishes`, `"FIELD": "code"` | к какому слою присоединяем и его ключ |
| `"INPUT_2": by_parish`, `"FIELD_2": "code"` | откуда берём поля и ключ там |
| `"FIELDS_TO_COPY": ["count", "sum"]` | какие поля переносим |
| `"METHOD": 1` | брать только первую подходящую строку: у одного кода одна строка итогов |
| `"DISCARD_NONMATCHING": False` | приход, у которого не нашлось строки итогов, не выбрасывать |

Строка таблицы с кодом `None` ни к какому приходу не подходит, поэтому в слой приходов не попадёт. Её мы учтём сами, в проверке сумм.

```python
parishes_counted.featureCount(), parishes_counted.fields().names()
```

```
(24, ['code', 'topo_ofi', 'count', 'sum'])
```

24 прихода с полями `count` (жилых зданий) и `sum` (жилищ). Напечатаем все, от большего числа жилищ к меньшему. `sorted` расставляет объекты по порядку, `key` говорит, по какому значению, а `reverse=True` — от большего к меньшему:

```python
for f in sorted(parishes_counted.getFeatures(), key=lambda f: f["sum"], reverse=True):
    print(f["topo_ofi"], f["count"], int(f["sum"]))
```

```
POLA, LA 966 4550
CAMPUMANES 374 569
VIL.LAYANA 342 467
CASTIEL.LO 240 274
TEYEO 185 185
PAYARES 166 180
CARABANZO 149 167
XOMEZANA 159 161
ZUREA 152 152
FELGUERAS 145 152
MUÑÓN CIMIRU 150 149
CASORVÍA 138 143
PUENTES, LAS 119 131
ERÍAS 121 123
PIÑERA 113 116
MUÑÓN FONDIRU 110 112
COLUMBIEL.LO 108 107
SOTIEL.LO 89 91
CHANOS DE SOMERÓN 63 69
TUÍZA 70 68
PARANA 63 64
CONGOSTINAS 62 63
CABEZÓN 55 57
SAMIGUEL DEL RÍO 42 44
```

`lambda f: f["sum"]` — это маленькая функция без имени, записанная прямо на месте: получает приход `f` и отвечает его суммой жилищ. По этим ответам `sorted` и расставляет приходы.

Больше половины жилищ Lena — в одном приходе, La Pola, где стоит столица муниципалитета: 4550 из 8196. В остальных приходах от 44 до 569. Везде, кроме La Pola, Campumanes, Vil.layana и Castiel.lo, жилищ почти столько же, сколько жилых зданий: это отдельные дома. Приходов, где жилых зданий меньше пяти, в Lena нет, так что ни одно число здесь прятать не нужно.

**Коротко:** `native:joinattributestable` сводит таблицу итогов со слоем приходов по ключу, коду прихода; в La Pola больше половины жилищ Lena.

## Кирпичик 6. Проверка «Суммы»

Теперь сама проверка. Жилища по приходам:

```python
in_parishes = sum(f["sum"] for f in parishes_counted.getFeatures())
```

Жилища по зданиям:

```python
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
```

Три числа рядом: по приходам, вне приходов и по зданиям:

```python
in_parishes, sum(f["numberOfDwellings"] for f in outside), all_dwellings
```

```
(8194.0, 2, 8196)
```

```python
in_parishes + sum(f["numberOfDwellings"] for f in outside) == all_dwellings
```

```
True
```

По приходам 8194, а вместе с жилищами двух зданий вне приходов — ровно 8196. Ни одно жилище не потерялось и ни одно не посчитано дважды.

Почему мы сравниваем не просто «по приходам» и «по зданиям»? Потому что 8194 не равно 8196, и проверка в таком виде провалилась бы. Но разница не ошибка расчёта: это два известных здания за границей, о которых записано в допущениях. Поэтому в отчёте у итогов по приходам будет ещё одна строка, «вне приходов», и проверка требует точного равенства всей суммы. Если когда-нибудь равенство нарушится, значит, какое-то здание раздвоилось при присоединении или пропало, и это уже ошибка.

**Коротко:** жилища по приходам, 8194, вместе с жилищами двух зданий вне приходов дают ровно 8196 по зданиям; строка «вне приходов» — часть отчёта, а не погрешность.

## В файл скрипта

Соберём всё в скрипт приходов. Что в нём нового по сравнению с консолью:

- **Название муниципалитета — одна строка** `municipality_name = "LENA"`, заглавными буквами, как пишет служба. Из неё собирается условие `where`.
- **Проверка ответа службы:** приходы пришли, и их меньше предела службы, 2000. Если ноль, скрипт останавливается и подсказывает проверить название.
- **Проверка сумм в самом скрипте:** если сумма по приходам вместе с жилищами вне приходов не равна сумме по зданиям, скрипт останавливается.
- **Скрипт печатает,** сколько приходов, где жилых зданий меньше пяти: их числа в публикациях не показываются.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `05_09_parishes.py`. Это **скрипт приходов**, так мы будем называть его до конца книги.

```python
# Parishes of the municipality from the IDEAS map service, with the residential buildings
# and dwellings of each parish, saved to output/parishes.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer residential_buildings in the project.
# Data: Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026);
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path
from urllib.parse import urlencode

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_name = "LENA"               # as the field concejo writes it: capital letters
service = "https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query"
max_records = 2000                       # MaxRecordCount of the layer Parroquias
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "parishes.gpkg"
query = {
    "where": f"concejo = '{municipality_name}'",
    "outFields": "code,topo_ofi",
    "outSR": "25830",
    "f": "geojson",
}
parishes = QgsVectorLayer(f"{service}?{urlencode(query)}", "parishes_service", "ogr")
found = project.mapLayersByName("residential_buildings")

# Check the input
if not found:
    raise ValueError("the project has no layer residential_buildings: run the buildings script first")
buildings = found[0]
if not parishes.isValid() or parishes.featureCount() == 0:
    raise ValueError(f"no parishes for concejo = '{municipality_name}': check the name, in capital letters")
if parishes.featureCount() >= max_records:
    raise ValueError(f"{parishes.featureCount()} parishes: the answer of the service may be cut")
for layer in [parishes, buildings]:
    if layer.crs().authid() != target_crs:
        raise ValueError(f"{layer.name()} is in {layer.crs().authid()}, expected {target_crs}")
print(f"parishes: {parishes.featureCount()}, {parishes.crs().authid()}")

# Calculate
with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
by_parish = processing.run("native:statisticsbycategories", {
    "INPUT": with_parish,
    "VALUES_FIELD_NAME": "numberOfDwellings",
    "CATEGORIES_FIELD_NAME": ["code"],
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted = processing.run("native:joinattributestable", {
    "INPUT": parishes,
    "FIELD": "code",
    "INPUT_2": by_parish,
    "FIELD_2": "code",
    "FIELDS_TO_COPY": ["count", "sum"],  # count: residential buildings; sum: dwellings
    "METHOD": 1,
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted.setName("parishes")

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_parishes = int(sum(f["sum"] or 0 for f in parishes_counted.getFeatures()))
outside = [f for f in with_parish.getFeatures() if f["code"] is None]
outside_dwellings = sum(f["numberOfDwellings"] for f in outside)
if in_parishes + outside_dwellings != all_dwellings:
    raise ValueError(f"dwellings by parish {in_parishes} + outside {outside_dwellings} != all {all_dwellings}")
print(f"dwellings: all {all_dwellings}, in parishes {in_parishes}, outside every parish {outside_dwellings} ({len(outside)} buildings)")
small = [f["topo_ofi"] for f in parishes_counted.getFeatures() if (f["count"] or 0) < 5]
print(f"parishes with fewer than 5 residential buildings (numbers not published): {len(small)}")

# Save
processing.run("native:package", {
    "LAYERS": [parishes_counted],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {parishes_counted.name()}")

if project.mapLayersByName("parishes"):
    print("the project already has the layer parishes: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=parishes", "parishes", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer parishes did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: parishes, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Новое в скрипте, построчно:

| Строка | Что делает |
|---|---|
| `from urllib.parse import urlencode` | подключает функцию, которая собирает строку параметров адреса |
| `municipality_name = "LENA"` | название муниципалитета так, как его пишет служба |
| `query = {...}` с `f"concejo = '{municipality_name}'"` | условие отбора собирается из названия |
| `QgsVectorLayer(f"{service}?{urlencode(query)}", ...)` | слой прямо из ответа службы |
| `if not parishes.isValid() or parishes.featureCount() == 0:` | `or` — «или»: остановиться, если слой не открылся или в нём ноль приходов |
| `if parishes.featureCount() >= max_records:` | ответ мог быть обрезан пределом службы |
| `for layer in [parishes, buildings]:` | одна проверка системы координат для двух слоёв |
| `f["sum"] or 0` | если у прихода нет итогов (пусто), взять 0 |
| `int(...)` | сумма из инструмента дробная; для печати и сравнения делаем её целой |
| `small = [...]` | приходы, где жилых зданий меньше пяти |

## Запускаем

Сохраняем скрипт приходов (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
parishes: 24, EPSG:25830
dwellings: all 8196, in parishes 8194, outside every parish 2 (2 buildings)
parishes with fewer than 5 residential buildings (numbers not published): 0
saved: parishes.gpkg, layer parishes
added to the project: parishes, 24 features, EPSG:25830
```

Те же числа, что в консоли. Сохраним проект (**Project → Save**). При втором запуске последняя строка будет `the project already has the layer parishes: nothing to add`.

Для запуска нужен интернет: приходы скрипт каждый раз берёт у службы.

## Проверяем результат вторым способом

**Что легло в файл:**

```python
saved = QgsProject.instance().mapLayersByName("parishes")[0]
```

```python
saved.featureCount(), saved.fields().names(), saved.crs().authid()
```

```
(24, ['fid', 'code', 'topo_ofi', 'count', 'sum'], 'EPSG:25830')
```

**Сумма жилищ — силами QGIS.** Метод слоя `aggregate` считает сводное значение по полю сам, без нашего цикла:

```python
saved.aggregate(Qgis.Aggregate.Sum, "sum")
```

```
(8194.0, True)
```

8194, как и в скрипте.

**Один приход — без присоединения.** Возьмём La Pola и посчитаем её здания и жилища совсем другим путём: прямо по геометрии, спрашивая каждое здание, пересекается ли оно с контуром прихода. Контур La Pola достаём запросом с выражением:

```python
pola = next(saved.getFeatures(QgsFeatureRequest().setFilterExpression("\"topo_ofi\" = 'POLA, LA'"))).geometry()
```

`QgsFeatureRequest` — Qgs (QGIS) + Feature + Request, запрос объектов; `setFilterExpression` оставляет объекты, для которых выражение верно. Теперь число зданий и сумма жилищ:

```python
len([f for f in buildings.getFeatures() if pola.intersects(f.geometry())]), sum(f["numberOfDwellings"] for f in buildings.getFeatures() if pola.intersects(f.geometry()))
```

```
(966, 4550)
```

966 зданий и 4550 жилищ, как в слое приходов. Правило здесь чуть другое, чем в скрипте: `intersects` считает и здание, которое заходит в La Pola только краем, а `METHOD: 2` отдал бы такое здание соседнему приходу, если большая его часть стоит там. В Lena два счёта совпали точно. На других данных они могут разойтись на здания, которые пересекают границу прихода, и тогда смотреть нужно именно на них.

**Мышкой.** Правый щелчок по слою `parishes` и **Open Attribute Table**: в заголовке окна 24 объекта; щелчок по заголовку столбца `sum` расставит приходы по числу жилищ.

Итоги видно и на карте. Раскрасим слой приходов по полю `sum` и подпишем каждый приход его числом жилищ. По шагам:

1. Двойной щелчок по слою `parishes` в панели **Layers**. Откроется окно **Layer Properties**.
2. Слева выбираем вкладку **Symbology**. В списке наверху вместо **Single Symbol** выбираем **Graduated**: цвет прихода будет зависеть от числа в поле.
3. В **Value** выбираем `sum` и нажимаем **Classify**. QGIS делит числа на классы и даёт каждому классу свой цвет.
4. Нажимаем **Apply**. Карта перекрасилась, а окно осталось открытым.
5. Слева выбираем вкладку **Labels**. В списке наверху вместо **No Labels** выбираем **Single Labels**, в **Value** — `sum`.
6. Нажимаем **OK**. Окно закрылось, на каждом приходе стоит его число жилищ.

```{figure} ../images/ch05-09-parishes.png
:alt: Слой приходов Lena в проекте QGIS, цвет и подпись каждого прихода — число жилищ в нём (поле `sum`); вокруг — зона 1 км и линии трёх карт. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); límites municipales: Instituto Geográfico Nacional (IGN); Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors
:width: 80%

Слой приходов Lena в проекте QGIS, цвет и подпись каждого прихода — число жилищ в нём (поле `sum`); вокруг — зона 1 км и линии трёх карт. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); límites municipales: Instituto Geográfico Nacional (IGN); Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors.
```

## Записываем запрос в реестр данных

Откроем в VS Code папку инструмента `linereach`, файл `docs/DATA.md`. В таблице «Downloads» после строки D1 добавим вторую строку того же источника, D1: приходы. У одного источника может быть несколько скачиваний, по строке на каждое. Вместо `<date>` — день запроса:

```markdown
| D1 | IDEAS map service (REST) `UnidadesAdministrativas`, layer 3 `Parroquias`, the parishes of the municipality; saved as `output/parishes.gpkg` in the workspace | the state of the service on the day of download | <date> | 24 parishes, EPSG:25830; a statistical map, not an official boundary (description of the layer); the file is not kept in this folder |
```

Наверху файла обновим строку версии: `Version 0.7` и дата. Записываем изменение в историю. В терминале VS Code:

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
git commit -m "Data register: parishes of the municipality"
```

```bash
git push
```

## Это интересно

Приходы в Asturias — это не только церковные округа. В описании слоя сказано, что он показывает «entidades colectivas de población», коллективные единицы населения, и в Asturias это как раз приходы. Карту ведёт региональная статистическая служба SADEI и пересматривает её раз в год, вместе со своей статистикой [1]. Поэтому и мы берём приходы со службы при каждом запуске, а не храним старую копию.

## Секреты программиста

**Текст в условии — буква в букву.** `'Lena'` и `'LENA'` для службы разные слова. Ответ «ноль объектов» без ошибки чаще всего значит, что условие написано не так, как записаны данные. Сначала смотрим, как записаны значения, потом пишем условие.

**Ответ службы читаем глазами хотя бы раз.** Открыть адрес запроса в браузере — полминуты. Сразу видно, какие поля пришли, в каком виде и пришло ли что-нибудь вообще.

**Число от службы — против числа в слое.** `returnCountOnly` возвращает, сколько объектов служба знает. Если в слое меньше, ответ обрезан.

**Остаток — отдельной строкой.** Когда части не складываются в целое, не подгоняем, а называем остаток и объясняем его. Сумма «части + остаток = целое» и есть проверка.

## Новые термины

| Термин | Что значит |
|---|---|
| REST | вид веб-службы: вопрос — адрес с параметрами, ответ — текст |
| JSON | текстовый формат данных из словарей `{}` и списков `[]` |
| GeoJSON | JSON для географических данных: объекты с `geometry` и `properties` |
| параметр запроса | часть адреса после `?`: `имя=значение`, через `&` |
| `urlencode` | функция Python: делает из словаря строку параметров адреса |
| `returnCountOnly` | параметр службы: вернуть только число объектов |
| ключ (поле-ключ) | поле, по которому сводят строки двух таблиц |
| `native:joinattributesbylocation` | инструмент Processing: присоединить поля по положению |
| `native:statisticsbycategories` | инструмент Processing: сводные числа по группам |
| `native:joinattributestable` | инструмент Processing: присоединить поля по ключу |
| `lambda` | маленькая функция без имени, записанная на месте |
| `sorted(..., key=..., reverse=True)` | расставить по порядку по значению `key`, от большего к меньшему |

## Возможные ошибки

**Слой открылся, но `featureCount()` отвечает `0`.** Условие `where` не совпало ни с одним приходом. Чаще всего название написано не заглавными буквами: `'Lena'` вместо `'LENA'`. Смотрим, как служба пишет названия (кирпичик 2), и правим условие.

**`ValueError: no parishes for concejo = 'Lena': check the name, in capital letters`** — то же самое в скрипте приходов: в `municipality_name` название не так, как его пишет служба.

**`isValid()` отвечает `False`.** Нет интернета, служба недоступна или в адресе опечатка. Открываем адрес в браузере: если браузер тоже не получает ответа, дело не в коде.

**`ValueError: the project has no layer residential_buildings: run the buildings script first`** — сначала скрипт зданий, потом сохранить проект.

## Проверьте на своих данных

В Asturias скрипт приходов работает для любого муниципалитета: меняется одна строка, `municipality_name`, заглавными буквами, так, как название стоит в поле `concejo`. Посмотрите на три вещи.

**Сколько зданий вне приходов.** Это здания, которые не пересекаются ни с одним приходом; обычно они целиком стоят за границей муниципалитета. Здание, которое границу только пересекает, приход получает. Поэтому зданий вне приходов бывает меньше, чем зданий, которые не лежат внутри границы: в Lena их 2 из 4. Если их много, откройте их на ортофото.

**Приходы, где жилых зданий меньше пяти.** Скрипт называет их число. В открытых результатах числа этих приходов не показываются.

**Что такое части вашего муниципалитета.** Приходы как статистические единицы есть не во всей Испании. INE называет такие части муниципалитета «entidades colectivas de población» и пишет, что они существуют только в некоторых регионах: это приходы, hermandades, concejos, diputaciones и другие [7]. В других регионах частями будут районы или участки переписи (secciones censales), у которых свой источник, свои поля и свой ключ. Тогда меняются адрес службы, параметры запроса и имя поля-ключа, а три шага остаются прежними: дать каждому дому часть, сложить по частям, присоединить итоги по ключу.

## Три вопроса

1. Почему при присоединении по положению мы выбрали `METHOD: 2`, а не `0`?

:::{dropdown} Ответ
При `0` здание, которое пересекает два прихода, превращается в два объекта, по одному на приход, и его жилища попадают в оба. Сумма по приходам получилась бы больше суммы по зданиям. `2` даёт каждому зданию ровно один приход, тот, где здание стоит большей частью.
:::

2. Сумма жилищ по приходам — 8194, а по зданиям — 8196. Почему проверку «Суммы» мы считаем пройденной?

:::{dropdown} Ответ
Потому что разница — жилища двух известных зданий, которые стоят за границей муниципалитета, и приходов там нет. Мы не подгоняем суммы, а показываем остаток отдельной строкой «вне приходов». Проверка требует, чтобы по приходам плюс вне приходов было ровно столько же, сколько по зданиям, и это выполняется: вместе выходит ровно 8196.
:::

3. Зачем сверять число пришедших приходов с ответом `returnCountOnly`, если приходов всего 24, а предел службы — 2000?

:::{dropdown} Ответ
Сегодня ответ заведомо полный. Но тот же код будет работать с другими муниципалитетами и, может быть, с другими слоями и службами, где объектов больше предела. Служба обрезает ответ молча, без ошибки, поэтому сверять пришедшее с тем, что служба знает, стоит всегда, когда данные идут со службы.
:::

## Три задания

1. Найдите приход Lena, где на одно жилое здание в среднем приходится больше всего жилищ.

:::{dropdown} Ответ
```python
max(saved.getFeatures(), key=lambda f: f["sum"] / f["count"])["topo_ofi"]
```

```
'POLA, LA'
```

`max` с `key` ищет объект с наибольшим значением `key`: здесь это жилища, делённые на жилые здания. La Pola — столица муниципалитета, там многоквартирные дома.
:::

2. Посчитайте, сколько жилых зданий Lena имеют 10 жилищ и больше.

:::{dropdown} Ответ
```python
sum(1 for f in buildings.getFeatures() if f["numberOfDwellings"] >= 10)
```

```
172
```

Каждое подходящее здание даёт единицу, `sum` складывает единицы.
:::

3. Сравните площадь Lena по сумме площадей приходов и по слою границы, в квадратных километрах с точностью до десятых.

:::{dropdown} Ответ
```python
round(sum(f.geometry().area() for f in saved.getFeatures()) / 1_000_000, 1)
```

```
318.4
```

```python
round(next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry().area() / 1_000_000, 1)
```

```
318.4
```

Одинаково: карта приходов подогнана к той же границе муниципалитета.
:::

## Источники

1. Gobierno del Principado de Asturias, SITPA-IDEAS, служба «UnidadesAdministrativas»: слой «Parroquias», описание слоя (статистическая карта, не официальная граница; пересматривается ежегодно; составлена SADEI; Copyright Text: CC-BY 4.0, Administración del Principado de Asturias). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3> ; <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/layers> (открыто 19.12.2026).
2. Python 3, модуль `urllib.parse`, функция `urlencode`. <https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlencode> (открыто 19.12.2026).
3. QGIS User Guide 4.4, Processing algorithms, Vector general: Join attributes by location; Join attributes by field value. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html> (открыто 19.12.2026).
4. QGIS User Guide 4.4, Processing algorithms, Vector analysis: Statistics by categories. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoranalysis.html> (открыто 19.12.2026).
5. Esri, ArcGIS REST API, «Query (Map Service/Layer)»: параметры `where`, `outFields`, `outSR`, `f`, `returnCountOnly`. <https://developers.arcgis.com/rest/services-reference/enterprise/query-map-service-layer/> (открыто 19.12.2026).
6. Ответы кода получены у нас 19.12.2026 в QGIS 4.4.0 (macOS) на слое жилых зданий (кадастр, выпуск 21.08.2026) и ответе службы IDEAS в тот же день. Ячейки, добавленные позже, выполнены там же 27.12.2026.
7. Instituto Nacional de Estadística (INE), «Nomenclátor. Población por unidad poblacional. Metodología»: entidad colectiva de población, единица между entidad singular и муниципалитетом, есть в некоторых регионах. <https://ine.es/nomenclator/metodologia.htm> (открыто 27.12.2026).
