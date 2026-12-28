---
title: "Дороги и пожарные части"
---

## Где мы остановились

Версия 0.2 инструмента готова: один алгоритм Processing считает расстояние от каждого жилого здания до ближайшей воздушной линии, ставит интервал, пишет отчёт о запуске и работает в QGIS 3.44 и 4.x. Правила, которым не нужна карта, живут в **ядре** — модуле `linereach_core.py` в папке инструмента `linereach`, и у ядра есть тесты.

Первая половина вопроса LineReach — как близко дома к линиям — решена. Вторая половина — как далеко до них помощь. Чтобы посчитать время, нужны три вещи: откуда выезжают пожарные, по каким дорогам они едут и с какой скоростью. Сегодня мы соберём все три.

Файлы урока. Новых имён пять:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena/data/fire_stations.csv` | **таблица частей** | новый файл: пожарные части Asturias, их служба, часы дежурства, координаты и источник каждой строки |
| слой `fire_stations` | **слой частей** | точки частей в проекте QGIS, прочитанные прямо из таблицы частей |
| `linereach/config/road_speeds.csv` | **файл скоростей** | файл настроек: скорость для каждого класса дороги и её источник; он есть с самого начала, сегодня ядро начнёт его читать |
| `linereach_lena/scripts/08_01_roads.py` | **скрипт дорог** | новый скрипт: дороги вокруг Lena со скоростью и минутами на каждом отрезке |
| слой `roads` в `output/roads.gpkg` | **слой дорог** | новый слой: отрезки дорог в зоне 20 км, у каждого класс, скорость и минуты |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Расстояние до линий уже посчитано для всех 4183 жилых зданий Lena. Теперь начинается время доезда: сначала части и дороги, потом кратчайший путь по дорогам от ближайшей части, потом путь от дороги до самого дома и проверка времени независимым сервисом маршрутов. Когда время будет у каждого здания, первый результат инструмента — здания с расстоянием, интервалом, жилищами и временем — станет полным.

Сегодня собираем сырьё для расчёта времени. Код двух видов: правило скорости уходит в ядро (обычный Python, с тестами), а таблица частей и слой дорог — слой QGIS.

## Подготовка

Мы будем править ядро. Python в QGIS помнит модуль, который однажды загрузил, и не перечитывает его сам. Если ядро в открытом QGIS уже загружалось, после правок ядра QGIS придётся перезапустить; где именно, скажем в своём месте.

Откроем проект `linereach_lena.qgz` и консоль Python. Для урока нужны два слоя, граница Lena `boundary` и зона в 20 км вокруг неё `zone_20km`, и файл выгрузки OpenStreetMap. Проверим, всё ли на месте:

```python
project = QgsProject.instance()
```

```python
[name for name in ["boundary", "zone_20km"] if not project.mapLayersByName(name)]
```

```
[]
```

Пустой список: оба слоя в проекте. Если в ответе есть имя, слой когда-то удалили из проекта. Сам слой лежит в файле `output/boundary.gpkg`, куда его сохранил скрипт зон, и его можно добавить снова, как мы добавляли сохранённые слои в конце скриптов:

```python
for name in ["boundary", "zone_20km"]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/boundary.gpkg|layername={name}", name, "ogr"))

```

После последней строки цикла в консоли нажимаем **Enter** ещё раз, на пустой строке. Если файла `boundary.gpkg` нет, сначала запустим скрипт зон `04_04_zones.py`.

Дороги скрипт возьмёт прямо из файла выгрузки, слой OpenStreetMap в проекте для этого не нужен. Нужен только сам файл:

```python
(Path(project.homePath()) / "data" / "asturias-latest.osm.pbf").exists()
```

```
True
```

Если `False`, скачаем выгрузку Asturias с сайта Geofabrik в папку `linereach_lena/data`, как для скрипта линий OpenStreetMap [3].

## Что мы хотим узнать

Откуда могут выехать пожарные к домам Lena и сколько минут занимает каждый отрезок дороги вокруг Lena.

Картина урока:

```
fire_stations.csv  (our table: 21 stations, each row with its source)
        |
        |  QgsVectorLayer(..., "delimitedtext"): a point layer straight from the table
        v
fire_stations layer  ->  which stations may serve Lena: the responsible service, within 20 km
                                                               |
road_speeds.csv  ->  core.read_speeds()  ->  core.road_speed(class, maxspeed tag)
                                                               |
asturias-latest.osm.pbf, layer lines  ->  roads with a speed class, clipped to zone_20km
                                                               |
                                                               v
                     roads layer: every segment with speed_kmh and minutes
```

Схема читается сверху вниз. Вверху наша таблица частей: 21 строка, у каждой источник. QGIS читает её как слой точек без всякого преобразования. По слою частей решаем, какие части могут ехать в Lena: только части той службы, которая отвечает за муниципалитет, и только в пределах 20 км. Посередине — правило скорости. Ядро читает файл скоростей и для каждого отрезка дороги выбирает скорость по его классу или по знаку ограничения, если тот строже. Внизу — дороги из выгрузки OpenStreetMap: берём только классы, для которых есть скорость, и обрезаем по зоне 20 км. Итог — слой дорог, где у каждого отрезка записаны скорость и минуты.

По шагам:

1. **Таблица частей.** CSV-файл и слой из него.
2. **Какие части считаются для Lena.** Ответственная служба и запас 20 км.
3. **Скорость из файла.** В ядре `read_speeds` и `road_speed`, словарь скоростей убираем, тесты.
4. **Слой дорог.** Скрипт: дороги, скорость и минуты на каждом отрезке.

Новое умение урока — делать слой из таблицы с координатами и переносить правило из кода в файл настроек так, чтобы у правила остался один источник.

Проверка урока: 21 часть в слое, для Lena три части SEPA в пределах 20 км; 12 тестов ядра проходят; минуты длинного отрезка, пересчитанные вручную, совпадают с записанными в слое.

## Данные урока

| Данные | Откуда | Что берём |
|---|---|---|
| Пожарные части SEPA: место и часы | страницы 19 частей на сайте 112 Asturias, открыты 13.12.2026 [1] | название, «где» и часы дежурства |
| Адреса частей запада Asturias | объявление о конкурсе на уборку частей, TED, 2021 [2] | улица или посёлок, где стоит часть |
| Точки частей, точки посёлков, дороги | выгрузка OpenStreetMap для Asturias, Geofabrik, данные до 13.12.2026 [3] | здания частей, посёлки, линии с тегом `highway` |
| Скорости по классам дорог | файл скоростей `config/road_speeds.csv`, пределы для грузовиков по Reglamento General de Circulación [4, 16] | 16 классов дорог |

Данные в начале расчёта:

| Слой или файл | Где | Что в нём |
|---|---|---|
| `boundary` | `output/boundary.gpkg` | граница Lena, EPSG:25830 |
| `zone_20km` | `output/boundary.gpkg` | граница Lena с запасом 20 км, EPSG:25830 |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | выгрузка OpenStreetMap для всей Asturias, EPSG:4326 |
| `road_speeds.csv` | `linereach/config` | 16 классов дорог со скоростью и источником |
| `fire_stations.csv` | `linereach_lena/data` | создадим сейчас |

## Кирпичик 1. Таблица частей

**Что нужно знать о части.** Для времени доезда о каждой части нам нужно четыре вещи. Где она стоит — точка. Какая служба ею управляет — от этого зависит, поедет ли она в наш муниципалитет. Когда в ней дежурят — круглосуточно или днём: ночью едет только круглосуточная. И откуда мы всё это взяли — без источника строка ничего не стоит.

**Откуда данные.** В Asturias пожарных частей одной службы — SEPA, Servicio de Emergencias del Principado de Asturias — девятнадцать. У каждой на сайте 112 Asturias своя страница со словами, где она стоит, и часами дежурства [1]. Пятнадцать дежурят круглосуточно, четыре — днём и вечером: Caso, Grandas de Salime, Ibias и Somiedo. Координат на этих страницах нет. Поэтому точку каждой части мы взяли из OpenStreetMap: здание с тегом пожарной части, подписанное именем части или стоящее там, где его описывает страница [3]. Пятнадцать частей SEPA в OpenStreetMap нашлись. Как найти часть на openstreetmap.org самому, покажем ниже.

Четырёх частей в OpenStreetMap нет: Cangas del Narcea, Somiedo, Tineo и Valdés. Их адреса есть в объявлении о конкурсе на уборку частей запада Asturias [2]: часть Cangas del Narcea стоит в посёлке Tebongo, Somiedo — на Plaza del Mercado в Pola de Somiedo, Tineo — на calle El Pascón в Tineo, Valdés — на Avenida Argentina в Luarca. Для них мы взяли точку самого посёлка из OpenStreetMap и записали в таблицу, что это точка посёлка, а не здания. Насколько точка посёлка далеко от самой части, мы не измеряли: это могут быть сотни метров. Для расчёта времени по дорогам это немного, но мы это помним.

В Oviedo и Gijón свои городские пожарные службы, они не входят в SEPA. Обе части есть в OpenStreetMap [3]. У Gijón на сайте города сказано: «Abierto 24 horas», адрес Ctra. Carbonera (As-246), 96, и даны координаты 43.515687, -5.679437 [13]. У Oviedo на сайте города есть адрес, Edificio de Seguridad Ciudadana, C/ Camino de Rubín, 39, но часов дежурства нет [14]. Поэтому у Gijón пишем `24 h`, а у Oviedo — `unknown`: что служба большого города дежурит круглосуточно, очень вероятно, но источника у нас нет. Для Lena эти две части не нужны, а для расчёта по всем муниципалитетам Asturias пробел с Oviedo придётся закрыть.

**Таблица.** Каждая строка — одна часть. Столбцы:

| Столбец | Что в нём |
|---|---|
| `name` | название части, как на сайте службы |
| `service` | служба: `SEPA`, `Oviedo` или `Gijón` |
| `hours` | часы дежурства: `24 h`, промежуток вроде `11:20-22:00` или `unknown` |
| `lon`, `lat` | долгота и широта точки, градусы, EPSG:4326 |
| `location` | `station` — точка здания части; `village` — точка посёлка, где часть стоит |
| `location_source` | откуда точка: объект OpenStreetMap, например `OSM way/266118324` |
| `hours_source` | откуда часы |

Номер вида `way/266118324` — адрес объекта в OpenStreetMap: `way` — контур (здание), `node` — точка. По нему объект можно открыть на сайте openstreetmap.org: `https://www.openstreetmap.org/way/266118324` — здание части Mieres.

**Как найти часть и её точку самому.** Так собирается каждая строка таблицы. Покажем на части Mieres:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | браузер, сайт openstreetmap.org | в поле поиска слева вверху написать название части, `Parque de Bomberos de Mieres`, и нажать **Enter** | слева список **Search Results**; первая строка начинается словами `Fire Station`, за ними название и адрес; карта показывает здание части с красной меткой |
| 2 | адресная строка браузера | прочитать конец адреса | `#map=19/43.237773/-5.778956`: масштаб карты, широта, долгота центра найденного объекта |
| 3 | список результатов | щёлкнуть по строке `Fire Station …` | слева заголовок `Way: Parque de Bomberos de Mieres (266118324)`: тип объекта и его номер |

Широта и долгота из адресной строки — центр найденного объекта: у Mieres это 43.237773 и -5.778956. Их и можно записать в свою таблицу. В нашей таблице у Mieres стоят 43.237776 и -5.778977: это центр контура того же здания по данным выгрузки [3]. Разница — 0,000003° по широте и 0,000021° по долготе. Градус широты — около 111 км, градус долготы на широте Asturias — около 81 км, значит, точки расходятся примерно на 0,3 м и 1,7 м: меньше двух метров. Для времени по дорогам такая разница ничего не значит. В таблице долгота идёт первой (столбец `lon`), широта второй (`lat`), а в адресе браузера наоборот: сначала широта. Это частая ошибка, поэтому при записи строки смотрим, что долгота в Asturias отрицательная, около -5…-7, а широта около 43.

```{figure} ../images/ch08-01-osm-search.png
:alt: Сайт openstreetmap.org после щелчка по результату поиска `Parque de Bomberos de Mieres`: слева заголовок `Way: Parque de Bomberos de Mieres (266118324)` и теги объекта (`amenity` — `fire_station`), справа здание части, выделенное на карте. © OpenStreetMap contributors
:width: 80%

Сайт openstreetmap.org после щелчка по результату поиска `Parque de Bomberos de Mieres`: слева заголовок `Way: Parque de Bomberos de Mieres (266118324)` и теги объекта (`amenity` — `fire_station`), справа здание части, выделенное на карте. © OpenStreetMap contributors.
```

Часы дежурства — со страницы части на сайте службы, а для городских служб — со страницы города. Источник часов пишем в столбец `hours_source`.

**Как записать таблицу.** CSV — обычный текст: первая строка — имена столбцов через запятую, дальше по строке на часть, значения в том же порядке и тоже через запятую. После запятой пробела нет. Дробная часть числа отделяется точкой. Если в значении нужна запятая, его берут в кавычки; мы просто обходимся без запятых в названиях. Пустое значение — две запятые подряд; у нас пустых нет, а неизвестное мы пишем словом `unknown`.

Ниже наша таблица для Asturias. Это наши данные, собранные по нашим источникам. Для другой территории их не копируют: каждая строка пишется так же, по своим источникам, и в каждой строке остаётся источник.

Создадим файл в VS Code:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | VS Code, меню **File** | **Open Folder…** → рабочая папка `linereach_lena` → **Open** | слева в Explorer папка `linereach_lena` с папками `data`, `output`, `scripts` |
| 2 | Explorer | правый щелчок по папке `data` → **New File…**, написать имя `fire_stations.csv`, **Enter** | в папке `data` появился файл `fire_stations.csv`, справа открылась его пустая вкладка |
| 3 | вкладка `fire_stations.csv` | вставить текст таблицы ниже (**Cmd+V** на macOS, **Ctrl+V** на Windows и Linux) или написать свои строки | 22 строки: заголовок и 21 часть |
| 4 | VS Code | сохранить: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux | на вкладке нет белой точки несохранённых правок |

```{figure} ../images/ch08-01-stations-csv.png
:alt: VS Code: слева Explorer с рабочей папкой `linereach_lena`, справа вкладка `fire_stations.csv` с путём `data > fire_stations.csv` и первыми строками таблицы
:width: 80%

VS Code: слева Explorer с рабочей папкой `linereach_lena`, справа вкладка `fire_stations.csv` с путём `data > fire_stations.csv` и первыми строками таблицы.
```

Текст таблицы:

```
name,service,hours,lon,lat,location,location_source,hours_source
Avilés,SEPA,24 h,-5.914101,43.549159,station,OSM way/1106127661,112asturias.es parques-bomberos 2026-12-13
Barres (Castropol),SEPA,24 h,-6.987757,43.531285,station,OSM way/1069439870,112asturias.es parques-bomberos 2026-12-13
Cangas del Narcea,SEPA,24 h,-6.502405,43.238754,village,OSM node/989067324 (Tebongo),112asturias.es parques-bomberos 2026-12-13
Cangas de Onís,SEPA,24 h,-5.113189,43.350068,station,OSM node/2435847295,112asturias.es parques-bomberos 2026-12-13
Caso,SEPA,11:20-22:00,-5.384440,43.192385,station,OSM way/1243857204,112asturias.es parques-bomberos 2026-12-13
Grado,SEPA,24 h,-6.068092,43.385309,station,OSM way/296109476,112asturias.es parques-bomberos 2026-12-13
Grandas de Salime,SEPA,11:00-22:00,-6.877297,43.225744,station,OSM way/1529767926,112asturias.es parques-bomberos 2026-12-13
Ibias,SEPA,11:00-22:00,-6.884484,43.027109,station,OSM way/82000394,112asturias.es parques-bomberos 2026-12-13
La Morgal (Llanera),SEPA,24 h,-5.833368,43.435903,station,OSM node/472396838,112asturias.es parques-bomberos 2026-12-13
Llanes,SEPA,24 h,-4.759629,43.406897,station,OSM node/491464718,112asturias.es parques-bomberos 2026-12-13
Mieres,SEPA,24 h,-5.778977,43.237776,station,OSM way/266118324,112asturias.es parques-bomberos 2026-12-13
Piloña,SEPA,24 h,-5.325870,43.350415,station,OSM way/217316360,112asturias.es parques-bomberos 2026-12-13
Pravia,SEPA,24 h,-6.105482,43.488346,station,OSM way/441941319,112asturias.es parques-bomberos 2026-12-13
Proaza,SEPA,24 h,-6.013332,43.251969,station,OSM way/449768717,112asturias.es parques-bomberos 2026-12-13
San Martín del Rey Aurelio,SEPA,24 h,-5.628603,43.286530,station,OSM way/425692128,112asturias.es parques-bomberos 2026-12-13
Somiedo,SEPA,11:20-22:00,-6.257251,43.093150,village,OSM node/128529689 (Pola de Somiedo),112asturias.es parques-bomberos 2026-12-13
Tineo,SEPA,24 h,-6.416546,43.333974,village,OSM node/123743719 (Tineo),112asturias.es parques-bomberos 2026-12-13
Valdés,SEPA,24 h,-6.535741,43.543900,village,OSM node/101422863 (Luarca),112asturias.es parques-bomberos 2026-12-13
Villaviciosa,SEPA,24 h,-5.436773,43.485138,station,OSM way/425016689,112asturias.es parques-bomberos 2026-12-13
Oviedo,Oviedo,unknown,-5.823691,43.371481,station,OSM node/493427699,oviedo.es bomberos 2026-12-26 no hours
Gijón,Gijón,24 h,-5.679545,43.515340,station,OSM way/416149144,gijon.es directorio parque-de-bomberos 2026-12-26
```

Точка каждой строки — объект OpenStreetMap, номер которого записан в строке. У здания (`way`) точка — центр его контура.

**Слой из таблицы.** QGIS умеет читать таблицу с координатами как слой точек. Это делает **провайдер** `delimitedtext` — та часть QGIS, которая понимает текстовые таблицы с разделителем [5]. Провайдеру нужен адрес файла и несколько настроек. Откроем консоль Python в QGIS.

```python
project = QgsProject.instance()
```

```python
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
```

```python
stations_file.exists(), len(stations_file.read_text(encoding="utf-8").splitlines())
```

```
(True, 22)
```

Файл на месте, в нём 22 строки: заголовок и 21 часть.

Провайдер `delimitedtext` просит адрес файла не путём, а **URL** — в том виде, в каком адреса пишут в браузере. Путь превращает в URL метод `as_uri()` [6]:

```python
stations_file.as_uri()[:8]
```

```
'file:///'
```

URL файла на своём компьютере начинается с `file://`, а дальше идёт полный путь, тоже со своей косой чертой. Если в пути есть пробелы или буквы с ударением, `as_uri()` запишет их так, как требует URL.

После адреса, через знак `?`, — настройки, через `&`:

```python
uri = f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326"
```

| Настройка | Что значит |
|---|---|
| `delimiter=,` | столбцы разделены запятой |
| `xField=lon` | координата X — из столбца `lon` |
| `yField=lat` | координата Y — из столбца `lat` |
| `crs=EPSG:4326` | координаты — долгота и широта в градусах |

```python
stations = QgsVectorLayer(uri, "fire_stations", "delimitedtext")
```

```python
stations.isValid(), stations.featureCount(), stations.crs().authid()
```

```
(True, 21, 'EPSG:4326')
```

Слой открылся, в нём 21 точка, система координат — та, что мы указали. Какие поля получились:

```python
[field.name() for field in stations.fields()]
```

```
['name', 'service', 'hours', 'lon', 'lat', 'location', 'location_source', 'hours_source']
```

Столбцы таблицы стали полями слоя под теми же именами. Посчитаем части по службам:

```python
{service: sum(1 for station in stations.getFeatures() if station["service"] == service) for service in ["SEPA", "Oviedo", "Gijón"]}
```

```
{'SEPA': 19, 'Oviedo': 1, 'Gijón': 1}
```

`sum(1 for … if …)` — сколько раз условие выполнилось: на каждую подходящую часть прибавляем единицу. Девятнадцать частей SEPA, по одной у Oviedo и Gijón — столько, сколько мы записали.

Какие части дежурят не круглосуточно:

```python
{station["name"]: station["hours"] for station in stations.getFeatures() if station["hours"] != "24 h"}
```

```
{'Caso': '11:20-22:00', 'Grandas de Salime': '11:00-22:00', 'Ibias': '11:00-22:00', 'Somiedo': '11:20-22:00', 'Oviedo': 'unknown'}
```

Четыре части SEPA работают днём и вечером — как на их страницах [1]. Oviedo тоже попал в ответ: у него `unknown`, а это не `24 h`. Так и должно быть: про эту часть мы не знаем, что она круглосуточная, и код не должен считать её такой.

```python
[station["name"] for station in stations.getFeatures() if station["location"] == "village"]
```

```
['Cangas del Narcea', 'Somiedo', 'Tineo', 'Valdés']
```

Четыре части стоят в точках посёлков — те, которых нет в OpenStreetMap.

Сверим одну точку с независимым источником. Сайт Gijón даёт координаты части: 43.515687, -5.679437 [13]. Насколько они далеко от нашей точки из OpenStreetMap? Чтобы мерить в метрах, переведём обе точки в EPSG:25830:

```python
to_utm = QgsCoordinateTransform(stations.crs(), QgsCoordinateReferenceSystem("EPSG:25830"), project)
```

```python
gijon = next(station for station in stations.getFeatures() if station["name"] == "Gijón")
```

```python
gijon_page = QgsPointXY(-5.679437, 43.515687)
```

```python
round(QgsGeometry.fromPointXY(to_utm.transform(gijon.geometry().asPoint())).distance(QgsGeometry.fromPointXY(to_utm.transform(gijon_page))))
```

```
40
```

40 метров: точка сайта города стоит на территории той же части, только не в центре здания. Разберём новое:

- `QgsCoordinateTransform(…, QgsCoordinateReferenceSystem("EPSG:25830"), project)` — пересчёт из градусов слоя частей в метры EPSG:25830;
- `next(station for station in … if …)` — первая часть, для которой условие верно: здесь единственная часть с именем `Gijón`;
- `QgsPointXY(-5.679437, 43.515687)` — точка из двух чисел: сначала X, долгота, потом Y, широта;
- `to_utm.transform(…)` — точка в метрах; `QgsGeometry.fromPointXY(…)` — из точки геометрия, у которой есть `distance`; `round(…)` — до целого метра.

Добавим слой в проект:

```python
project.addMapLayer(stations).name()
```

```
'fire_stations'
```

```{figure} ../images/ch08-01-stations-map.png
:alt: Карта QGIS со слоем `fire_stations` поверх границы `boundary` и зоны `zone_20km`, масштаб всей Asturias; видна 21 точка частей. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Карта QGIS со слоем `fire_stations` поверх границы `boundary` и зоны `zone_20km`, масштаб всей Asturias; видна 21 точка частей. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

**Коротко:** таблица с координатами и источником в каждой строке; провайдер `delimitedtext` читает её как слой точек по адресу `file:///…?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326`.

## Кирпичик 2. Какие части считаются для Lena

**Правило службы.** Пожар в Lena тушит та служба, которая за Lena отвечает. SEPA обслуживает 76 из 78 муниципалитетов Asturias, все, кроме Oviedo и Gijón, у которых свои службы [7, 8]. Значит, для Lena считаются только части SEPA, даже если часть другой службы стоит ближе. То же правило стоит в допущениях LineReach, в A6: части берутся только у службы, ответственной за муниципалитет [4]. В нашем файле допущений этих слов пока нет — допишем их в конце урока. В коде инструмента нет слов «Lena» или «SEPA»: служба — это значение в таблице, а какая служба отвечает за муниципалитет — решение пользователя; в расчёте оно будет одной строкой настройки.

**Правило запаса.** Ближайшая часть может стоять за границей муниципалитета, и самая быстрая дорога тоже может идти снаружи. Поэтому части и дороги берутся с запасом вокруг муниципалитета, по умолчанию 20 км [4]. Зона `zone_20km` — это граница Lena, раздвинутая на 20 км. Часть, которая стоит не дальше 20 км от границы Lena, попадает в эту зону.

Посчитаем расстояние от каждой части до границы Lena. Граница — в метрах (EPSG:25830), части — в градусах (EPSG:4326). Мерить между разными системами нельзя: сначала переведём точку части в систему границы.

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
lena = next(boundary.getFeatures()).geometry()
```

```python
to_utm = QgsCoordinateTransform(stations.crs(), boundary.crs(), project)
```

`QgsCoordinateTransform` — пересчёт координат из одной системы в другую: из системы слоя частей в систему границы. Граница и так в EPSG:25830, поэтому пересчёт тот же, что для Gijón, но так код не зависит от того, в какой системе лежит граница.

```python
km = {station["name"]: round(lena.distance(QgsGeometry.fromPointXY(to_utm.transform(station.geometry().asPoint()))) / 1000, 1) for station in stations.getFeatures()}
```

Строка длинная, разберём её изнутри наружу:

- `station.geometry().asPoint()` — точка части, долгота и широта;
- `to_utm.transform(…)` — та же точка в метрах EPSG:25830;
- `QgsGeometry.fromPointXY(…)` — из точки делаем геометрию, как для Gijón;
- `lena.distance(…)` — кратчайшее расстояние от этой точки до границы Lena, метры; для точки внутри Lena было бы 0;
- `/ 1000` и `round(…, 1)` — километры с одним знаком;
- `{station["name"]: … for station in …}` — словарь: название части → километры.

Какие части стоят не дальше 20 км от Lena, любой службы:

```python
{name: distance for name, distance in km.items() if distance <= 20}
```

```
{'Mieres': 5.0, 'Proaza': 13.3, 'San Martín del Rey Aurelio': 16.2, 'Oviedo': 18.7}
```

Четыре части. Часть Oviedo тоже в пределах 20 км, но она не SEPA. Теперь с правилом службы. Ответственную службу запишем в переменную: это та строка, которую для другого муниципалитета меняет пользователь.

```python
service = "SEPA"
```

```python
[station["name"] for station in stations.getFeatures() if station["service"] == service and km[station["name"]] <= 20]
```

```
['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
```

Для Lena считаются три части SEPA: Mieres, Proaza и San Martín del Rey Aurelio. Все три дежурят круглосуточно, значит, ночью для Lena выбор тот же, что и днём.

Расстояние здесь — по прямой. По дороге всегда дальше, поэтому часть, которая по прямой в 22 км, по дороге может оказаться ближе той, что в 18 км по прямой, если к ней ведёт быстрая дорога. Запас нужен ровно на такой случай. Какие части SEPA лежат между 20 и 30 км:

```python
[station["name"] for station in stations.getFeatures() if station["service"] == service and 20 < km[station["name"]] <= 30]
```

```
['Caso', 'Grado', 'La Morgal (Llanera)', 'Somiedo']
```

Четыре части. Когда время по дорогам будет посчитано, мы пересчитаем его с запасом 30 км. Если хоть одно время изменится, запаса в 20 км не хватило [4].

**Коротко:** для муниципалитета считаются части ответственной службы в пределах запаса; расстояние мерим в одной системе координат, переведя точку части в систему границы.

## Кирпичик 3. Скорость из файла

**Два места для одного правила.** Скорость пожарной машины на каждом классе дороги записана в двух местах. В файле скоростей `config/road_speeds.csv` — с источником для каждой строки. И в ядре, в словаре `road_speeds_kmh`, — те же числа ещё раз. Пока они совпадают, всё хорошо. Но стоит кому-то поменять скорость в файле, а словарь забыть, и инструмент будет считать по старому, а в отчёте и в файле будет новое. С интервалами расстояния мы так уже поступили: границы живут только в файле интервалов, ядро их читает функцией `read_bands`. Теперь то же для скоростей.

Откроем файл скоростей в VS Code (папка `linereach`, файл `config/road_speeds.csv`):

```
road_class,speed_kmh,legal_type,source
motorway,90,autopista or autovía,RGC art. 48.1.a
motorway_link,90,autopista or autovía,RGC art. 48.1.a
trunk,90,autovía or conventional road: higher limit,RGC art. 48.1.a
trunk_link,90,autovía or conventional road: higher limit,RGC art. 48.1.a
primary,80,conventional road,RGC art. 48.1.a
primary_link,80,conventional road,RGC art. 48.1.a
secondary,80,conventional road,RGC art. 48.1.a
secondary_link,80,conventional road,RGC art. 48.1.a
tertiary,80,conventional road,RGC art. 48.1.a
tertiary_link,80,conventional road,RGC art. 48.1.a
unclassified,80,conventional road,RGC art. 48.1.a
road,80,unknown: conventional road assumed,RGC art. 48.1.a
residential,50,urban street: higher limit,RGC art. 50.1.c
track,30,unpaved road,RGC art. 48.1.f
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

Шестнадцать классов. `road_class` — значение тега `highway` в OpenStreetMap; `speed_kmh` — скорость; `legal_type` — какой тип дороги по правилам движения ему соответствует; `source` — статья правил или «наш выбор». Скорости — пределы для грузовиков из Reglamento General de Circulación, статьи 48 и 50 [16]: основная пожарная машина, цистерна с насосом, по правилам грузовик [4].

**Функция `read_speeds`.** Устроена так же, как `read_bands`: читает файл построчно, проверяет каждую строку и останавливается с понятным сообщением, если строка нарушает правила. Возвращает словарь: класс дороги → скорость.

Откроем ядро `linereach/linereach_core.py`. Сначала в комментарии над кодом заменим три строки про скорости:

```python
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

на такие:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

Ниже, под комментарием, стоит строка `# Settings` и словарь `road_speeds_kmh = { … }` из шестнадцати строк. Удалим их целиком, от `# Settings` до закрывающей скобки `}` включительно. Между комментарием и `@dataclass` должны остаться две пустые строки.

Теперь найдём функцию `read_bands` и сразу после неё, перед `def band_for_distance`, впишем две новые функции:

```python
def read_speeds(path: Path) -> dict[str, float]:
    """Road speeds from config/road_speeds.csv, checked before use: road class -> km/h.

    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["road_class", "speed_kmh", "legal_type", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        speeds = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            road_class = row["road_class"].strip()
            speed = to_number(row["speed_kmh"], where)
            if road_class == "":
                raise ValueError(f"{where}: road_class is empty")
            if road_class in speeds:
                raise ValueError(f"{where}: the class {road_class} is already in the file")
            if speed is None or speed <= 0:
                raise ValueError(f"{where}: speed_kmh must be a number above 0")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            speeds[road_class] = speed
    if not speeds:
        raise ValueError(f"{path.name}: no speeds")
    return speeds


def road_speed(road_class: str, maxspeed_tag: str | None, speeds: dict[str, float]) -> float | None:
    """Speed of one road segment, km/h: the speed of its class, or its maxspeed tag if that is lower.

    None if the class has no speed in the settings. A maxspeed tag that is not
    a whole number of km/h (for example "ES:urban" or "none") is not used.
    """
    speed = speeds.get(road_class)
    if speed is None:
        return None
    if maxspeed_tag and maxspeed_tag.strip().isdigit():
        speed = min(speed, float(maxspeed_tag.strip()))
    return speed
```

Сохраним файл.

**Как читает `read_speeds`.** Почти всё здесь знакомо по `read_bands`:

| Строка | Что делает |
|---|---|
| `csv.DictReader(f)` | читает CSV так, что каждая строка — словарь: имя столбца → текст |
| `reader.fieldnames != columns` | первая строка файла должна быть ровно такой; иначе файл чужой или испорчен |
| `enumerate(reader, start=2)` | номер строки в файле: первая строка — заголовок, данные начинаются со второй |
| `to_number(row["speed_kmh"], where)` | функция ядра: текст → число, `None` для пустого, понятная ошибка для «не числа» |
| `road_class in speeds` | класс уже встречался: две строки с одним классом — ошибка, иначе неясно, какая скорость верна |
| `speed is None or speed <= 0` | скорость обязательна и больше нуля: длину на нулевую скорость делить нельзя |
| `row["source"].strip() == ""` | у каждой скорости должен быть источник |

Последняя проверка — наше правило научной работы, записанное в код: строка без источника в расчёт не попадёт, файл не прочитается вовсе.

**Правило `road_speed`.** В OpenStreetMap у дороги бывает тег `maxspeed` — знак ограничения скорости, в км/ч [9]. Если знак строже предела для класса, пожарная машина по правилам должна ехать не быстрее знака. Если знак мягче — например, на улице стоит `70`, а предел для класса `residential` 50, — грузовик всё равно ограничен своим пределом. Значит, берём меньшее из двух: `min(speed, …)`.

Тег бывает и не числом: `ES:urban` — «предел для города в Испании», `none` — «без ограничения» [9]. Такой тег мы не используем и оставляем скорость класса. Проверяет это `isdigit()`: метод текста, который отвечает `True`, только если все знаки — цифры [10]. `strip()` перед ним убирает пробелы по краям, если они случайно попали в тег.

**Тесты.** Откроем `linereach/tests/test_core.py` и в класс `TestTableAndTime`, перед тестом `test_segment_minutes`, добавим два теста:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 16)
        self.assertEqual(speeds["residential"], 50)

    def test_road_speed(self):
        speeds = {"primary": 80, "residential": 50}
        tags = [("residential", None), ("primary", "60"), ("residential", "70"), ("primary", "ES:urban"), ("footway", "30")]
        expected = [50, 60, 50, 80, None]
        self.assertEqual([core.road_speed(c, m, speeds) for c, m in tags], expected)
```

Ожидаемые ответы — по правилу, вручную. В файле скоростей 16 строк данных, у `residential` — 50. Улица без знака — скорость класса, 50. Дорога `primary` со знаком 60 — меньшее из 80 и 60, то есть 60. Улица со знаком 70 — меньшее из 50 и 70, то есть 50. Знак `ES:urban` — не число, остаётся 80. Пешеходной дорожки `footway` в настройках нет — скорости нет, `None`, даже со знаком 30.

Во втором тесте словарь скоростей маленький и записан прямо в тесте. Так тест проверяет только правило `road_speed`, а не содержимое файла: если завтра в файле поменяется скорость, этот тест не должен падать.

Сохраним и запустим тесты в терминале VS Code, из папки `linereach`, той же командой, что и раньше. Python берём тот, что внутри QGIS; у нас на macOS это `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`, у вашего QGIS путь будет своим:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_road_speed (test_core.TestTableAndTime.test_road_speed) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_speeds_file (test_core.TestTableAndTime.test_speeds_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.002s

OK
```

```{figure} ../images/ch08-01-tests-ok.png
:alt: Панель Terminal в VS Code: команда запуска тестов, двенадцать строк с `ok`, среди них `test_road_speed` и `test_speeds_file`, итог `Ran 12 tests` и `OK`
:width: 80%

Панель Terminal в VS Code: команда запуска тестов, двенадцать строк с `ok`, среди них `test_road_speed` и `test_speeds_file`, итог `Ran 12 tests` и `OK`.
```

Двенадцать тестов, все `ok`. Время у вас может быть другим.

**Ядро в QGIS.** Если в этом сеансе QGIS ядро уже загружалось до правок, перезапустим QGIS: Python помнит старую версию модуля. Если ядро сегодня ещё не загружали, перезапуск не нужен.

После перезапуска консоль пустая: она не помнит ни `project`, ни `stations`, ни других имён, которые мы задали раньше. Поэтому начнём с проекта:

```python
project = QgsProject.instance()
```

Если слой `fire_stations` пропал из панели Layers (проект не сохраняли до перезапуска), добавим его снова теми же ячейками, что в первом кирпичике: `stations_file = …`, `uri = …`, `stations = …` и `project.addMapLayer(stations).name()`.

Теперь загрузим ядро из папки инструмента:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
```

```python
len(speeds), speeds["motorway"], speeds["residential"], speeds["track"]
```

```
(16, 90.0, 50.0, 30.0)
```

Шестнадцать классов. Скорости стали дробными, `90.0`: их прочитала из текста функция `to_number`, а она всегда даёт дробное число. Для расчёта времени это ничего не меняет.

```python
core.road_speed("primary", None, speeds), core.road_speed("primary", "60", speeds), core.road_speed("residential", "70", speeds)
```

```
(80.0, 60.0, 50.0)
```

```python
core.road_speed("primary", "ES:urban", speeds), core.road_speed("footway", "30", speeds)
```

```
(80.0, None)
```

Те же ответы, что в тесте. И время на отрезке: 1,2 км со знаком 60 на дороге `primary`.

```python
core.segment_minutes(1.2, core.road_speed("primary", "60", speeds))
```

```
1.2
```

1,2 км / 60 км/ч × 60 = 1,2 минуты: со скоростью 60 км/ч километр проезжается ровно за минуту. Словаря в ядре больше нет:

```python
hasattr(core, "road_speeds_kmh")
```

```
False
```

`hasattr(объект, "имя")` — есть ли у объекта такое имя. У ядра `road_speeds_kmh` больше нет.

**Кто ещё пользовался словарём.** Скрипт проверки ядра `linereach_lena/scripts/check_core.py` брал скорость из словаря. Откроем его в VS Code и найдём строку:

```python
speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
```

Заменим её двумя строками:

```python
speeds = core.read_speeds(project_folder.parent / "linereach" / "config" / "road_speeds.csv")
speed_kmh = speeds.get(road_class)                   # None if the class is not in the file
```

Сохраним и запустим скрипт в редакторе консоли QGIS (**Run Script**). Последняя строка вывода:

```
tertiary road, 2.4 km at 80.0 km/h -> 1.8 min
```

Как и раньше, 1,8 минуты, только скорость теперь из файла.

**Коротко:** правило живёт в одном месте; `read_speeds` читает и проверяет файл скоростей, `road_speed` берёт меньшее из скорости класса и числового знака `maxspeed`.

## Кирпичик 4. Слой дорог

**Что нужно от дорог.** Для каждого отрезка дороги вокруг Lena — класс, скорость и время проезда в минутах. Дороги берём из той же выгрузки OpenStreetMap, из которой брали линии электропередачи: слой `lines` файла `asturias-latest.osm.pbf`. В нём лежат все линейные объекты Asturias: дороги, тропы, реки, линии. Дорогу отличает тег `highway`, у которого есть отдельное поле.

Шаги скрипта те же, что у скрипта линий OpenStreetMap: отбираем по выражению, переводим в EPSG:25830, обрезаем по зоне, достаём теги из поля `other_tags`, сохраняем. Новое — три вещи. Отбираем не по одному значению, а по всем классам из файла скоростей. Достаём два тега: `maxspeed` для скорости и `oneway` для одностороннего движения. Направление движения понадобится, когда по дорогам будет строиться путь; сегодня мы его только записываем. И считаем скорость и минуты для каждого отрезка правилами ядра.

## В файл скрипта

Создадим в папке `linereach_lena/scripts` файл `08_01_roads.py` и впишем:

```python
# Roads of OpenStreetMap inside the 20 km zone, with the speed and the minutes of every segment,
# saved to output/roads.gpkg as the layer roads.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_20km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
speeds_file = Path(project.homePath()).parent / "linereach" / "config" / "road_speeds.csv"
output_file = Path(project.homePath()) / "output" / "roads.gpkg"
zones = project.mapLayersByName("zone_20km")
speeds = core.read_speeds(speeds_file)   # road class -> km/h, from the settings file

# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_20km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_20km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
print(f"speeds: {len(speeds)} road classes from {speeds_file.name}")

# Select
classes = ", ".join(f"'{road_class}'" for road_class in speeds)   # 'motorway', 'motorway_link', ...
roads_asturias = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": f'"highway" IN ({classes})',   # only the classes that have a speed
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"roads of Asturias with a speed: {roads_asturias.featureCount()} features")
roads_utm = processing.run("native:reprojectlayer", {
    "INPUT": roads_asturias,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": roads_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_maxspeed = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "maxspeed",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['maxspeed']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
with_oneway = processing.run("native:fieldcalculator", {
    "INPUT": with_maxspeed,
    "FIELD_NAME": "oneway",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 10,
    "FORMULA": """hstore_to_map("other_tags")['oneway']""",   # direction, used when routes are built
    "OUTPUT": "memory:",
})["OUTPUT"]
new_fields = [("speed_kmh", 0, 6, 1), ("minutes", 0, 10, 4)]   # name, type, length, precision
layer = with_oneway
for name, field_type, length, precision in new_fields:
    layer = processing.run("native:fieldcalculator", {
        "INPUT": layer,
        "FIELD_NAME": name,
        "FIELD_TYPE": field_type,         # 0: decimal number
        "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision,
        "FORMULA": "NULL",                # empty for now, filled below
        "OUTPUT": "memory:",
    })["OUTPUT"]
roads = layer
roads.setName("roads")
positions = [roads.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in roads.getFeatures():
    speed = core.road_speed(feature["highway"], feature["maxspeed"], speeds)   # the class or a stricter sign
    length_km = feature.geometry().length() / 1000
    changes[feature.id()] = {positions[0]: speed, positions[1]: core.segment_minutes(length_km, speed)}
roads.dataProvider().changeAttributeValues(changes)

# Check the result
if roads.featureCount() == 0:
    raise ValueError("no road inside zone_20km")
no_speed = [f["osm_id"] for f in roads.getFeatures() if f["speed_kmh"] is None]
if no_speed:
    raise ValueError(f"roads without a speed: {no_speed[:5]}")
lowered = [f for f in roads.getFeatures() if f["speed_kmh"] < speeds[f["highway"]]]
total_km = sum(f.geometry().length() for f in roads.getFeatures()) / 1000
total_hours = sum(f["minutes"] for f in roads.getFeatures()) / 60
print(f"roads: {roads.featureCount()} segments, {roads.crs().authid()}, {total_km:.1f} km")
one_way = [f for f in roads.getFeatures() if f["oneway"] in ("yes", "-1")]   # -1: against the line direction
print(f"segments slower than their class because of maxspeed: {len(lowered)}")
print(f"one-way segments: {len(one_way)}, {sum(f.geometry().length() for f in one_way) / 1000:.1f} km")
print(f"time to drive every segment once: {total_hours:.1f} h")

# Save
processing.run("native:package", {
    "LAYERS": [roads],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {roads.name()}")

if project.mapLayersByName("roads"):
    print("the project already has the layer roads: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=roads", "roads", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer roads did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: roads, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Сохраним. Разберём то, чего в скрипте линий не было:

| Строка | Что делает |
|---|---|
| `", ".join(f"'{road_class}'" for road_class in speeds)` | склеить тексты в один: `", ".join(…)` ставит между ними запятую с пробелом; `for road_class in speeds` перебирает ключи словаря скоростей, `f"'{road_class}'"` берёт каждый в одинарные кавычки; итог — `'motorway', 'motorway_link', …` |
| `f'"highway" IN ({classes})'` | выражение QGIS: значение поля `highway` — одно из перечисленных; так отбираются только дороги, для которых есть скорость |
| `hstore_to_map("other_tags")['oneway']` | тег одностороннего движения из поля `other_tags`, тем же способом, что тег `voltage` у линий |
| `for name, field_type, length, precision in new_fields:` с `"FORMULA": "NULL"` | два пустых поля, `speed_kmh` и `minutes`, одним циклом, как в скрипте расстояний: `NULL` — «пусто», значения запишем ниже одним вызовом `changeAttributeValues`; `"FIELD_PRECISION"` — сколько знаков после запятой |
| `for name, _, _, _ in new_fields` | из каждой четвёрки нужно только имя поля; `_` — имя для значения, которое нам не нужно |
| `core.road_speed(feature["highway"], feature["maxspeed"], speeds)` | скорость отрезка по правилу ядра: класс или знак, что строже |
| `core.segment_minutes(length_km, speed)` | минуты на отрезке: длина / скорость × 60 |
| `f["speed_kmh"] < speeds[f["highway"]]` | отрезки, где знак снизил скорость против предела класса |
| `f["oneway"] in ("yes", "-1")` | отрезки с явным тегом одностороннего движения: `yes` — по направлению линии, `-1` — против него [11] |
| `sum(f["minutes"] …) / 60` | время, за которое можно проехать каждый отрезок один раз, часы: грубая мера размера сети |

Классы в отборе берутся из файла скоростей. Если в файл добавить класс, скрипт сам начнёт его брать; если класс убрать, его дороги выпадут. Отдельного списка классов в коде нет, правило опять в одном месте.

Проверка «у каждого отрезка есть скорость» не может не пройти, если всё сделано верно: мы отобрали только классы из файла. Но если кто-то поменяет отбор и забудет про скорости, проверка остановит скрипт, а не запишет отрезки без времени.

## Запускаем

Откроем скрипт в редакторе консоли Python и нажмём **Run Script**. Выгрузка всей Asturias большая, поэтому расчёт идёт заметно дольше, чем у прежних скриптов.

```
speeds: 16 road classes from road_speeds.csv
roads of Asturias with a speed: 99040 features
roads: 22197 segments, EPSG:25830, 5574.3 km
segments slower than their class because of maxspeed: 1592
one-way segments: 4615, 535.7 km
time to drive every segment once: 138.9 h
saved: roads.gpkg, layer roads
added to the project: roads, 22197 features, EPSG:25830
```

Во всей Asturias 99 040 дорожных линий тех 16 классов. В зоне 20 км вокруг Lena — 22 197 отрезков общей длиной 5574,3 км. У 1592 отрезков знак `maxspeed` строже предела класса, и скорость взята по знаку. С явным тегом одностороннего движения — 4615 отрезков, 535,7 км. Если проехать каждый отрезок по одному разу, ушло бы 138,9 часа.

Слово «явным» здесь важно. По вики OpenStreetMap автомагистраль (`highway=motorway`) и кольцевая развязка (`junction=roundabout`) односторонние по определению, и тег `oneway` у них необязателен [11]. Если у такого отрезка тега нет, в счёт 4615 он не вошёл, и, когда по дорогам будет строиться путь, он пойдёт как двусторонний. Код мы из-за этого не меняем, а записываем как есть: лишнее разрешённое направление может путь только сократить, значит, время от этого бывает только меньше настоящего, и нижняя граница времени сохраняется.

```{figure} ../images/ch08-01-roads-map.png
:alt: Карта QGIS: слой `roads` поверх `boundary` и `zone_20km`, масштаб всей зоны; слева в Layers видны `roads`, `fire_stations`, `zone_20km`, `boundary`. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Карта QGIS: слой `roads` поверх `boundary` и `zone_20km`, масштаб всей зоны; слева в Layers видны `roads`, `fire_stations`, `zone_20km`, `boundary`. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Проверяем результат вторым способом

**Длина по классам.** Сложим длину отрезков по классам дороги и сравним сумму с длиной, которую напечатал скрипт. Если после перезапуска QGIS слоя `roads` нет в проекте, добавим его из файла, как добавляли слои границы в подготовке: `project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/roads.gpkg|layername=roads", "roads", "ogr"))`.

```python
roads = project.mapLayersByName("roads")[0]
```

```python
roads.featureCount(), roads.crs().authid()
```

```
(22197, 'EPSG:25830')
```

```python
by_class = {}
```

```python
for road in roads.getFeatures():
    by_class[road["highway"]] = by_class.get(road["highway"], 0) + road.geometry().length() / 1000

```

После последней строки цикла в консоли нажимаем **Enter** ещё раз, на пустой строке: так консоль понимает, что цикл закончен.

```python
sorted(((round(length, 1), road_class) for road_class, length in by_class.items()), reverse=True)[:5]
```

```
[(2189.0, 'track'), (1009.7, 'unclassified'), (697.4, 'residential'), (651.9, 'tertiary'), (393.5, 'service')]
```

```python
round(sum(by_class.values()), 1)
```

```
5574.3
```

Сумма по классам — 5574,3 км, как у скрипта. Больше всего вокруг Lena грунтовых дорог `track`: 2189 км, почти 40 % всей длины. По ним мы считаем 30 км/ч — предел для дорог без покрытия, хотя часть из них заасфальтирована [4].

**Какие значения у тегов.**

```python
sorted({road["maxspeed"] for road in roads.getFeatures() if road["maxspeed"]})
```

```
['10', '100', '120', '15', '20', '25', '30', '40', '5', '50', '60', '70', '80', '90']
```

Фигурные скобки без двоеточия — знакомое нам множество: как список, но каждое значение в нём один раз. Так мы видим, какие значения тега вообще встречаются, а не повторяем каждое тысячи раз. `sorted` превращает множество в упорядоченный список. В зоне вокруг Lena все знаки — числа. Текстовых знаков вроде `ES:urban` здесь нет, но в другом месте они могут быть, и правило `road_speed` к этому готово. Сортировка здесь — по тексту, поэтому `'100'` стоит раньше `'15'`: текст сравнивается знак за знаком, слева направо. Первый знак у обоих один, `1`; решает второй, а `0` идёт раньше `5`.

```python
sorted({road["oneway"] for road in roads.getFeatures() if road["oneway"]})
```

```
['-1', 'no', 'reversible', 'yes']
```

```python
sum(1 for road in roads.getFeatures() if road["oneway"] == "reversible")
```

```
1
```

`reversible` — дорога, где направление меняют по расписанию [11]. Такой отрезок один; что с ним делать, решим, когда будем строить путь по дорогам.

**Минуты вручную.** Возьмём самый длинный отрезок и пересчитаем его минуты.

```python
segment = max(roads.getFeatures(), key=lambda road: road.geometry().length())
```

`max(…, key=…)` выбирает элемент с наибольшим значением того, что считает `key`. `lambda road: road.geometry().length()` — маленькая функция без имени: для отрезка она возвращает его длину.

```python
segment["highway"], segment["maxspeed"], segment["speed_kmh"], round(segment.geometry().length()), round(segment["minutes"], 2)
```

```
('secondary', None, 80.0, 15377, 11.53)
```

Дорога `secondary`, знака нет, скорость 80 км/ч, длина 15 377 м, в слое 11,53 минуты. Вручную: 15,377 км / 80 км/ч × 60 = 11,53 минуты.

```python
round(segment.geometry().length() / 1000 / segment["speed_kmh"] * 60, 2)
```

```
11.53
```

Совпало. Сохраним проект: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux. Слой частей сохранится в проекте как ссылка на таблицу частей.

## Записываем таблицу частей в реестр данных

Таблица частей — наши данные, и у них, как у скачанных, должна быть запись в реестре: что это, откуда и на каких условиях. Лицензию для неё мы обещали выбрать, когда таблица появится. Её определил источник точек: точки взяты из OpenStreetMap, а условие уже записано в реестре, у D2: база, построенная на этих данных и переданная другим, отдаётся под лицензией ODbL.

Откроем в VS Code папку инструмента `linereach`, файл `docs/DATA.md`. В первой таблице, «Sources», заменим строку D6 целиком.

Было:

```markdown
| D6 | Fire stations | stations and their operating hours | our own table | ours |
```

Стало:

```markdown
| D6 | Fire stations | stations, operating hours and responsible service | our own table, compiled from the list of stations published by SEPA (Servicio de Emergencias del Principado de Asturias) and from the municipal fire services of Oviedo and Gijón; the source and the date it was read are written in each row; the points are taken from OpenStreetMap | ours; as the points come from OpenStreetMap, the table is offered under ODbL 1.0 |
```

В разделе «Conditions» после строки D2 допишем:

```markdown
- **D6.** Our table; its points come from OpenStreetMap, so the table is given under the ODbL 1.0 with the attribution of D2. A row whose hours are `unknown` is not counted as a station staffed 24 h.
```

И в таблице «Downloads» заменим строку `| D6 | not yet | | | |`:

```markdown
| D6 | `data/fire_stations.csv` in the workspace, 21 rows: the 19 stations of SEPA and the stations of the municipal services of Oviedo and Gijón | operating hours of SEPA read on 2026-12-13 from 112asturias.es (one page per station); Gijón read on 2026-12-26 from gijon.es ("Abierto 24 horas"); Oviedo: oviedo.es gives the address and no hours, written `unknown` | <date> | points from the Geofabrik extract of D2 (data up to 2026-12-13): the building of the station where OpenStreetMap has it (centre of its outline), otherwise the place node of the village whose address is given in TED notice 585083-2021 (Cangas del Narcea, Somiedo, Tineo, Valdés; column `location` = `village`); every point checked against the OpenStreetMap object named in its row; the point of Gijón lies 40 m from the coordinates on gijon.es |
```

Вместо `<date>` пишем день, когда таблица собрана. Для своей таблицы службы, даты и источники пишем свои. Строка версии под заголовком файла: номер на единицу больше, дата сегодняшняя; у нас было `Version 0.7`, стало `Version 0.8`.

## Обновляем допущение A6

Два правила второго кирпичика — допущения расчёта, и их место в файле допущений. Откроем `docs/ASSUMPTIONS.md`, раздел A6. Первые два предложения первого абзаца не трогаем. В его конец, после предложения `In a storm the real time is longer and some roads are closed.`, через пробел допишем два предложения:

```markdown
Only fire stations of the service responsible for the municipality are used; in Asturias these are the stations of SEPA and the municipal services of Oviedo and Gijón. Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened.
```

Первое предложение — правило службы: берутся только части службы, ответственной за муниципалитет; в Asturias это части SEPA и городских служб Oviedo и Gijón. Второе — правило запаса: дороги и части берутся в пределах 20 км, результат пересчитывается с 30 км, и если хоть одно время меняется, запас увеличивают. Для другого региона вместо служб Asturias пишем свои. Слова `no one-way rules yet` в этом абзаце пока остаются: тег `oneway` мы только записали, путь по дорогам ещё не строили. Строка версии под заголовком файла: номер на единицу больше, дата сегодняшняя; у нас было `Version 0.4`, стало `Version 0.5`.

Сохраним оба документа и запишем работу урока в историю. В терминале VS Code, в папке инструмента `linereach`, сначала `git status` и `git diff`, потом:

```
git add linereach_core.py tests/test_core.py docs/ASSUMPTIONS.md docs/DATA.md
git commit -m "Road speeds read from the settings file; road_speed rule and two tests"
git push
```

Таблица частей и скрипт дорог лежат в рабочей папке `linereach_lena`, а не в папке инструмента, поэтому в эту запись не входят.

## Это интересно

Круглосуточных частей в Asturias не всегда было пятнадцать. С 1 марта 2013 года к круглосуточному дежурству перешли семь частей: Pravia, Barres (Castropol), Tineo, Grado, Proaza, Villaviciosa и Piloña; после этого из 19 частей круглосуточно стали работать 15 [12]. Среди тех семи — Proaza, одна из трёх частей, которые сегодня считаются для Lena. Наша таблица, собранная по страницам частей в декабре 2026 года, даёт те же 15 и 4 [1]. Для времени доезда это значит: ночью вокруг четырёх частей дневного дежурства ближайшая часть другая, и время до домов там дольше.

## Секреты программиста

**Один источник правды.** Число, которое записано в двух местах, однажды разойдётся. Скорости теперь только в файле скоростей; ядро их читает, скрипт берёт из них и список классов.

**Источник в каждой строке данных.** Таблица частей — наши собственные данные. Столбцы `location_source` и `hours_source` позволяют любому проверить каждую строку и найти ту, что устарела.

**Честное «не знаем».** `unknown` в часах Oviedo лучше, чем догадка `24 h`. Догадка спряталась бы в расчёте, а `unknown` код увидит и не сможет молча посчитать.

**Место решения — данные и настройки, не код расчёта.** Службу каждой части хранит таблица, а какая служба отвечает за муниципалитет — одна строка настройки, `service = "SEPA"`. Для другого региона меняются таблица и эта строка, расчёт тот же.

**Тест правила — на своём маленьком словаре.** В `test_road_speed` скорости записаны в самом тесте. Так тест проверяет правило, а не файл настроек, и не упадёт, если кто-то поменяет скорость в файле.

## Новые термины

| Термин | Что значит |
|---|---|
| провайдер `delimitedtext` | часть QGIS, которая читает текстовую таблицу с разделителем как слой; с `xField` и `yField` — как слой точек |
| URL файла, `Path.as_uri()` | адрес файла в виде `file:///…`, как адрес в браузере |
| `QgsGeometry.fromPointXY(точка)` | геометрия из точки: у геометрии есть `distance` и другие измерения |
| `QgsPointXY(x, y)` | точка из двух чисел: X, потом Y; для градусов — долгота, потом широта |
| ответственная служба | служба, которая отвечает за муниципалитет; в расчёт идут только её части |
| запас 20 км | части и дороги берутся с этим запасом вокруг муниципалитета |
| `read_speeds` | функция ядра: читает и проверяет файл скоростей, класс → км/ч |
| `road_speed` | функция ядра: скорость отрезка — меньшее из скорости класса и числового знака `maxspeed` |
| тег `maxspeed` | знак ограничения скорости на дороге в OpenStreetMap, км/ч или текстовое значение |
| тег `oneway` | одностороннее движение в OpenStreetMap: `yes`, `-1`, `no`, `reversible`; у автомагистралей и кольцевых развязок оно подразумевается и без тега |
| `текст.isdigit()` | `True`, если все знаки текста — цифры |
| `hasattr(объект, "имя")` | есть ли у объекта такое имя |
| `max(…, key=…)` | наибольший элемент по значению, которое считает функция из `key` |

## Возможные ошибки

**`(False, 0, '')`** вместо `(True, 21, 'EPSG:4326')` — слой частей не открылся. Чаще всего неверен адрес: в начале должно быть `file:///`, поэтому пишем `stations_file.as_uri()`, а не просто путь. Если файл сохранён не в `linereach_lena/data`, `stations_file.exists()` ответит `False`.

**Названия частей с ударением выглядят как `AvilÃ©s`** — файл сохранён не в UTF-8. В VS Code кодировка видна в строке состояния внизу окна; щелчок по ней → **Save with Encoding** → **UTF-8**.

**`AttributeError: module 'linereach_core' has no attribute 'read_speeds'`** — QGIS помнит ядро, загруженное до правок. Перезапускаем QGIS. Или ядро сохранено не в папке инструмента `linereach`.

**`AttributeError: module 'linereach_core' has no attribute 'road_speeds_kmh'`** — какой-то скрипт ещё берёт скорость из словаря. Находим строку со словом `road_speeds_kmh` и заменяем её чтением файла скоростей, как в `check_core.py`.

**`ValueError: road_speeds.csv, line 5: source is empty`** — в строке файла скоростей нет источника. Это не ошибка кода: файл не прошёл проверку. Дописываем источник.

**Скрипт дорог запущен второй раз, а слой в проекте старый.** Слой `roads` в файле `roads.gpkg` заменяется новым, но слой, уже добавленный в проект, скрипт не трогает и пишет `the project already has the layer roads: nothing to add`. Чтобы увидеть новый результат, удаляем слой `roads` из проекта (правый щелчок → **Remove Layer…**) и запускаем скрипт ещё раз.

## Проверьте на своих данных

**Свой регион.** Соберите таблицу частей для своей территории с теми же столбцами, в VS Code, так же, как мы: список частей и часы — с сайта службы, точку — поиском на openstreetmap.org, источник — в каждой строке. Если части нет в OpenStreetMap, возьмите точку посёлка и напишите `village`. Сверьте хотя бы одну точку с независимым источником, как мы сверили Gijón.

**Своя служба.** Если ваш муниципалитет обслуживает другая служба, запишите её имя в переменную `service`: части отберутся по этому значению в столбце `service`. Посчитайте, какие части лежат в пределах 20 км, а какие между 20 и 30 км.

**Свои скорости.** Если у вас другие правила движения, поменяйте скорости и источники в файле скоростей и запустите тесты: `test_speeds_file` проверяет число строк и скорость `residential` — поправьте его под свой файл.

## Три вопроса

1. Почему часть Oviedo не считается для Lena, хотя стоит в 18,7 км от её границы?

:::{dropdown} Ответ
Lena обслуживает SEPA, а часть Oviedo принадлежит городской службе Oviedo. В расчёт идут только части службы, ответственной за муниципалитет.
:::

2. На улице класса `residential` стоит знак `70`. Какую скорость возьмёт `road_speed` и почему?

:::{dropdown} Ответ
50 км/ч. Предел для класса — 50, знак мягче, а пожарный грузовик ограничен своим пределом. Правило берёт меньшее из двух.
:::

3. Зачем убирать словарь скоростей из ядра, если числа в нём совпадали с файлом?

:::{dropdown} Ответ
Два места для одного правила однажды разойдутся: поправят файл, забудут словарь, и инструмент будет считать по старым скоростям. Теперь скорости в одном месте, и у каждой есть источник.
:::

## Три задания

1. Сколько отрезков дорог класса `track` в слое дорог и сколько у них минут вместе?

:::{dropdown} Ответ
```python
len([road for road in roads.getFeatures() if road["highway"] == "track"])
```

```
4170
```

```python
round(sum(road["minutes"] for road in roads.getFeatures() if road["highway"] == "track"), 1)
```

```
4384.8
```

4170 отрезков и 4384,8 минуты. Проверим вручную: длина класса — 2189,0 км, при 30 км/ч это 2189,0 / 30 × 60 = 4378 минут. В слое на 6,8 минуты больше: на некоторых грунтовых дорогах знак `maxspeed` строже 30, и там скорость ниже. Меньше 4378 сумма быть не может: правило `road_speed` скорость только снижает.
:::

2. На грунтовой дороге `track` длиной 3 км стоит знак `20`. Какую скорость возьмёт `road_speed` и сколько минут займёт отрезок? Ответьте по правилу и проверьте функциями ядра.

:::{dropdown} Ответ
Предел класса `track` — 30 км/ч, знак 20 строже: берём 20 км/ч. Время: 3 км / 20 км/ч × 60 = 9 минут. Без знака было бы 3 / 30 × 60 = 6 минут.

```python
core.road_speed("track", "20", speeds)
```

```
20.0
```

```python
core.segment_minutes(3.0, core.road_speed("track", "20", speeds))
```

```
9.0
```

Если консоль отвечает `NameError`, она не помнит `core` или `speeds`: повторите ячейки третьего кирпичика, от `tool_folder = …` до `speeds = …`.
:::

3. Ночью выезжает только часть с круглосуточным дежурством. Сколько частей SEPA могут выехать ночью? Сначала посчитайте по ответам урока, потом проверьте кодом по слою частей.

:::{dropdown} Ответ
Частей SEPA 19, из них четыре дежурят только днём и вечером: Caso, Grandas de Salime, Ibias и Somiedo. Остаётся 19 − 4 = 15.

```python
stations = project.mapLayersByName("fire_stations")[0]
```

```python
sum(1 for station in stations.getFeatures() if station["service"] == "SEPA" and station["hours"] == "24 h")
```

```
15
```

Те же 15. Часть Oviedo с её `unknown` в этот счёт не попала бы и без условия службы: `unknown` — не `24 h`.
:::

## Источники

1. 112 Asturias, пожарные части SEPA: список и страницы 19 частей, часы дежурства («Su horario de atención es…»); открыты 13.12.2026. <https://www.112asturias.es/parques-bomberos>
2. TED, объявление 585083-2021: Servicio de limpieza de las instalaciones de la Zona Occidente — адреса частей Valdés, Castropol, Grandas de Salime, Cangas del Narcea, Tineo, Somiedo, Ibias и других. <https://ted.europa.eu/en/notice/585083-2021/pdf>
3. OpenStreetMap, выгрузка Geofabrik для Asturias `asturias-latest.osm.pbf`, данные до 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
4. LineReach, задание `docs/SPEC.md`, версия 0.8, раздел 3 (входные данные, запас 20 км), и допущения `docs/ASSUMPTIONS.md`, версия 0.8, A6 (ответственная служба, пересчёт с 30 км) и A7 (скорости — пределы для грузовиков, RGC, статьи 48 и 50). <https://github.com/ElviraGD-lab/linereach>
5. PyQGIS Developer Cookbook, Loading Layers: слой из текстовой таблицы, провайдер `delimitedtext`, адрес `file://…` с настройками `delimiter`, `xField`, `yField`; настройку `crs` мы проверили запуском. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/loadlayer.html>
6. Python 3.12, модуль `pathlib`: `Path.as_uri()`. <https://docs.python.org/3.12/library/pathlib.html>
7. Área de Bomberos del SEPA, «La organización en la lucha contra los incendios forestales en Asturias», Revista Foresta, 2018, n.º 71, с. 32: консорциум Principado и 76 муниципалитетов, кроме Oviedo и Gijón, у которых свои службы. <https://www.forestales.net/revistas/articulos/287/completo/la_organizacion_en_la_lucha_contra_los_incendios_f.pdf>
8. elDiario.es, 13.04.2023, «Los Bomberos de Asturias retoman sus protestas…»: Bomberos de Asturias обслуживают 76 муниципалитетов, у Oviedo и Gijón свои службы. <https://www.eldiario.es/1_9a5cf4>
9. OpenStreetMap Wiki, Key:maxspeed: значение в км/ч по умолчанию, текстовые значения вроде `ES:urban` и `none`. <https://wiki.openstreetmap.org/wiki/Key:maxspeed>
10. Python 3.12, тип `str`: `str.isdigit()`, `str.strip()`. <https://docs.python.org/3.12/library/stdtypes.html#str.isdigit>
11. OpenStreetMap Wiki, Key:oneway: значения `yes`, `no`, `-1` (против направления линии), `reversible`; у `highway=motorway` и `junction=roundabout` одностороннее движение подразумевается по определению, тег необязателен. <https://wiki.openstreetmap.org/wiki/Key:oneway>
12. Asturias Mundial, 28.02.2013, «Quince parques de bomberos de Asturias amplían la guardia a 24 horas»: с пятницы 1 марта семь частей переходят на круглосуточное дежурство, всего круглосуточных 15 из 19. <https://www.asturiasmundial.com/noticia/39387/quince-parques-bomberos-asturias-amplian-guardia-24-horas/>
13. Ayuntamiento de Gijón, Directorio, «Bomberos»: «Abierto 24 horas», Ctra. Carbonera (As-246), 96, координаты 43.515687, -5.679437; открыто 26.12.2026. <https://www.gijon.es/es/directorio/parque-de-bomberos>
14. Ayuntamiento de Oviedo, «Bomberos»: Edificio de Seguridad Ciudadana, C/ Camino de Rubín, 39; часов дежурства на странице нет; открыто 26.12.2026. <https://www.oviedo.es/vive/seguridad-ciudadana/bomberos>
15. Ответы получены у нас 26.12.2026: консоль и скрипты — QGIS 4.4.0 (macOS); тесты — Python 3.12.11 из QGIS 4.4.0 в терминале VS Code; поиск на openstreetmap.org — 26.12.2026. Ячейки, добавленные позже, выполнены там же 27.12.2026.
16. Real Decreto 1428/2003, Reglamento General de Circulación, консолидированный текст: статьи 48 (предельные скорости вне населённых пунктов, 48.1.a и 48.1.f) и 50 (городские улицы и travesías). BOE-A-2003-23514. <https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514> (открыто 06.12.2026).
