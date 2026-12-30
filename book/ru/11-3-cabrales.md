---
title: "Cabrales: тот же инструмент на новом месте"
---

## Где мы остановились

У инструмента LineReach версия 0.4.1, и на ней стоит метка `v0.4.1`. Четыре проверки расчёта на Lena сделаны. Из шести проверок, записанных в `CHECKS.md`, осталась одна: **Portability**, переносимость. Тот же инструмент должен отработать на втором муниципалитете, Cabrales, без единой правки кода [1].

До этой минуты мы не скачивали и не открывали ни зданий, ни линий Cabrales. Так было задумано: Lena — место, где мы учились и настраивали инструмент, а Cabrales — место, где он должен сработать с первого раза [2]. Поэтому сегодня запуск один, и что бы он ни показал, это и есть результат.

Во второй половине урока плагин перестаёт быть целью и становится прибором. С ним мы делаем первые два шага исследования LineReach study: измеряем, насколько три открытые карты линий согласны между собой и насколько от выбора карты зависит число жилищ у линий. Карты Lena мы уже сравнивали, поэтому прежде чем считать, скажем, зачем исследование нужно и чем сегодняшний расчёт отличается от прежних.

Файлы урока. Новые имена:

| Файл или папка | Как мы это называем | Что это |
|---|---|---|
| `linereach_cabrales/` | **папка Cabrales** | новая рабочая папка второго муниципалитета, устроена как `linereach_lena` |
| `linereach_cabrales/linereach_cabrales.qgz` | **проект Cabrales** | новый проект QGIS |
| `scripts/11_03_line_maps.py` | **скрипт согласия карт** | новый скрипт: какая доля линий одной карты есть на другой |
| `scripts/11_03_dwellings_by_map.py` | **скрипт жилищ по картам** | новый скрипт: жилища ближе 25 м к линии для четырёх наборов карт |
| `scripts/11_03_time_by_band.py` | **скрипт времени по интервалам** | новый скрипт: время доезда по интервалам расстояния |

Три новых скрипта лежат в папке `scripts` обоих проектов и запускаются в каждом.

Файлы, которые сегодня правим:

| Файл | Что в нём меняется | Где в уроке |
|---|---|---|
| три скрипта подготовки данных в папке Cabrales | код и название муниципалитета | кирпичик 2 |
| реестр данных `linereach/docs/DATA.md` | три записи о скачивании | кирпичик 7 |
| журнал изменений `linereach/CHANGELOG.md` | две записи | кирпичик 7 |

Код инструмента и файлы настроек сегодня не открываем вообще.

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. По плану версий версия 0.9 — это все проверки `CHECKS.md`, и запуск на Cabrales среди них [1]. В исследовании LineReach study Lena — разведочный муниципалитет, Cabrales — проверочный [2]. На Lena мы инструмент настраивали, поэтому её ответы на вопросы RQ1 и RQ2 предварительные, а ответы для Cabrales — основные.

## Зачем это исследование

До этого места мы строили инструмент. С четвёртого кирпичика начинается другая работа, исследование LineReach study, и инструмент в ней только прибор: им меряют. Поэтому сначала скажем, что мы хотим измерить и кому это нужно.

**Задача.** Чтобы готовиться к шторму, нужно знать, где дома стоят у воздушных линий. Точную схему линий знают компании, которым они принадлежат, и, насколько нам известно, в большинстве стран, в Испании тоже, эти данные закрыты [2]. Остаются открытые карты. OpenStreetMap есть для любого места в мире, и часто кроме неё нет ничего. В Испании к ней добавляется национальная база BTN, а в Asturias ещё и региональная карта IDEAS, снятая в 2003 году.

**Чего не хватает.** В работах, которые мы нашли, открытые карты линий проверяли почти всегда для больших магистральных линий [2]. Мимо сельских домов идут другие линии, распределительные, и верно ли нарисованы они, почти никто не измерял. Поэтому у числа «столько-то жилищ у линий», посчитанного по открытой карте, ошибка неизвестна. Посчитать такое число может каждый. Сказать, можно ли ему верить, пока не может никто.

**Что мы измеряем.** Эту ошибку. Источников у неё несколько, и исследование берёт их по одному, в четыре шага [2]:

| Шаг | Вопрос | О чём он |
|---|---|---|
| RQ1 | Одни ли и те же линии нарисованы на разных картах? | о полноте карты: линии на ней может не быть |
| RQ2 | Насколько от выбора карты меняется число жилищ ближе 25 м к линии? | о том, что пропуски на карте делают с ответом, который нужен людям |
| RQ3 | Насколько это число меняется оттого, что линия нарисована в нескольких метрах от настоящего места? | о положении: линия на карте есть, но сдвинута |
| H1 | Больше ли звонков в службу 112 о деревьях на проводах, упавших проводах и отключениях там, где больше доля жилищ у линий? | о том, связано ли посчитанное число с тем, что происходит на самом деле |

Сегодня первые два шага. Третий и четвёртый требуют других расчётов и идут следом.

**Что мы уже видели и чем сегодняшний расчёт отличается.** Что карты расходятся, для нас не новость. Мы увидели это, когда впервые сравнивали три карты Lena, и ещё раз, когда проверяли расстояния по ортофото: у 47 зданий из 100 линии, видимой на снимке, не было хотя бы на одной карте (журнал изменений инструмента, запись от 23 декабря 2026 года [1]). Но тогда мы учились, а сегодня измеряем, и разницы три.

- *Место.* Lena — муниципалитет, на котором мы учились и настраивали инструмент. Результат с такого места — пример. Сегодня рядом встаёт Cabrales, данных которого мы не открывали, пока код не был заморожен меткой.
- *Условия.* Сам способ сравнения мы строили по шагам на картах Lena и считали тогда по зоне в 1 км вокруг муниципалитета. Сегодня способ готов, и мы применяем его так, как записано в плане: карты обрезаны по границе муниципалитета, пар шесть, допусков два [2].
- *Следующий шаг.* Тогда мы остановились на словах «карты расходятся». Сегодня переводим расхождение в жилища. Процент совпавшей длины нужен картографу. Тому, кто планирует помощь, нужно другое число: сколько жилищ у линий он не увидит, если возьмёт одну карту.

**Что получится в конце.** Не ещё одна карта, а мера доверия к тем, что есть: насколько может ошибаться счёт жилищ по открытой карте и откуда эта ошибка берётся. Способ переносится на любое место, где есть OpenStreetMap, вторая карта линий и здания. Граница у ответа тоже есть, и назвать её нужно сразу: два муниципалитета одного горного региона — это измерение для двух мест, а не закон для всех.

## Подготовка

**QGIS 4.4** открыт, плагин LineReach установлен. В консоли:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.1'
```

**Папка `linereach_lena`** на месте, в её `data` лежат `BTN_T_energia.gpkg`, `asturias-latest.osm.pbf` и `fire_stations.csv`.

**VS Code** открыт с папкой инструмента `linereach`; `git status` отвечает `nothing to commit, working tree clean`.

## Что мы хотим узнать

Три вопроса, по порядку. Первый об инструменте, второй и третий — вопросы исследования RQ1 и RQ2.

1. Сработает ли инструмент на новом месте, если не трогать код?
2. Насколько три карты линий согласны между собой?
3. Насколько число жилищ у линий зависит от того, какую карту взять?

На второй и третий вопрос наивные ответы напрашиваются сами. Карты рисуют одну и ту же сеть, значит, должны почти совпасть. А если совпадут не полностью, то и число жилищ разойдётся на столько же процентов. Оба ответа мы проверим счётом.

Чтобы было видно, куда мы идём, итог скажем сразу. Инструмент проходит новое место без правок. Карты подтверждают друг у друга от 71,5 до 98,5 % длины линий. А число жилищ у линий по разным картам различается не на проценты: в 1,8 раза в Cabrales и в 2,6 раза в Lena. Дальше о том, как мы это получаем и почему так выходит.

Картина урока:

```
   linereach_lena                          linereach_cabrales (new)
   data, scripts, project                  data, scripts, project
        |                                        |
        |   the same scripts,                    |  boundary, zones, three line maps,
        |   two constants changed  ----------->  |  buildings, parishes
        |                                        |
        |                                        v
        |                             plugin 0.4.1, one run, no change to the code
        |                                        |
        v                                        v
   three study scripts  <------ the same ------>  three study scripts
   (line maps, dwellings by map, time by band)
        |                                        |
        +-------------------+--------------------+
                            v
              two columns of numbers: Lena and Cabrales
```

Схема читается сверху вниз, в двух столбцах. Слева то, что у нас уже есть. Справа то, что мы строим сегодня: вторая рабочая папка с тем же устройством. Скрипты подготовки данных переходят в неё как есть, меняются только код и название муниципалитета. Потом один запуск плагина. Потом три новых скрипта, одни и те же для обоих проектов.

Семь кирпичиков. Первые три об инструменте, с четвёртого по шестой идёт исследование, в седьмом записи:

1. **Папка и проект Cabrales.**
2. **Данные Cabrales теми же скриптами.**
3. **Один запуск плагина.**
4. **Согласие трёх карт.**
5. **Жилища по картам.**
6. **Время по интервалам расстояния.**
7. **Документы.**

Проверка урока: запуск на Cabrales записал все восемь файлов результата; число зданий ближе 25 м из скрипта жилищ совпадает с числом из отчёта плагина; длина линий BTN внутри границы, посчитанная в консоли другим способом, совпадает с длиной из скрипта согласия карт; жилища у линий одной карты, посчитанные руками в консоли, совпадают со строкой скрипта жилищ по картам.

## Данные урока

Источники те же, что для Lena; новых нет. Скачиваем заново только то, что относится к самому Cabrales.

| Данные | Откуда | Для Cabrales |
|---|---|---|
| граница и приходы | службы IDEAS, по сети | скрипты берут сами |
| линии BTN | `BTN_T_energia.gpkg`, вся Испания | файл тот же |
| линии и дороги OpenStreetMap | `asturias-latest.osm.pbf`, вся Asturias | файл тот же |
| линии IDEAS 1:5000 | служба IDEAS, по сети | скрипт берёт сам |
| пожарные части | `fire_stations.csv`, вся Asturias | файл тот же |
| здания кадастра | служба скачивания кадастра | **новый файл** `A.ES.SDGC.BU.33008.zip` |

Код Cabrales по INE — 33008, название в службе IDEAS — `CABRALES`.

Здания скачиваем через браузер, тем же путём, что для Lena. Открываем список файлов офиса кадастра [3]:

<https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml>

Находим запись `33008-CABRALES buildings`. Дата в её метке `<updated>` — `2026-08-21`: тот же выпуск, что у Lena. Адрес архива из этой записи:

```
https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/33/33008-CABRALES/A.ES.SDGC.BU.33008.zip
```

Вставляем его в адресную строку браузера и сохраняем файл; куда положить, скажем в первом кирпичике. Размер файла у нас 1 043 131 байт. Архив не распаковываем.

Условия кадастра те же: результаты показывать можно, сами файлы раздавать нельзя.

## Кирпичик 1. Папка и проект Cabrales

Рядом с папкой `linereach_lena` создаём папку `linereach_cabrales`, в ней три папки: `data`, `output`, `scripts`.

В `linereach_cabrales/data` копируем из `linereach_lena/data` три общих файла: `BTN_T_energia.gpkg`, `asturias-latest.osm.pbf`, `fire_stations.csv`. Сюда же кладём скачанный `A.ES.SDGC.BU.33008.zip`.

В `linereach_cabrales/scripts` копируем из `linereach_lena/scripts` восемь файлов:

```
04_01_municipalities.py
04_04_zones.py
05_01_lines_btn.py
05_02_lines_osm.py
05_03_lines_ideas.py
05_08_buildings.py
05_09_parishes.py
linereach_core.py
```

Семь первых — скрипты, которыми мы готовили данные Lena. Восьмой, `linereach_core.py`, — короткий файл, через который скрипты находят ядро в папке инструмента.

Теперь проект. В QGIS: **Project → New**. Потом **Project → Properties…**, вкладка **CRS**, в поиске `25830`, выбираем **ETRS89 / UTM zone 30N**. Потом **Project → Save As…**, папка `linereach_cabrales`, имя файла `linereach_cabrales`. Проверим в консоли, что открыт нужный проект:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
home.name
```

```
'linereach_cabrales'
```

**Коротко:** вторая рабочая папка устроена как первая; в ней общие данные, здания Cabrales, скрипты и пустой проект в EPSG:25830.

## Кирпичик 2. Данные Cabrales теми же скриптами

Когда мы писали скрипты подготовки данных, всё, что зависит от места, мы выносили в начало файла, в шаг `# Take the data`. Сейчас это окупается. В семи скриптах нужно поменять три строки.

**Правка: скрипт зон.** Откроем `linereach_cabrales/scripts/04_04_zones.py`.

Было:

```python
municipality_code = 33033        # Lena
```

Стало:

```python
municipality_code = 33008        # Cabrales
```

**Правка: скрипт зданий.** Откроем `linereach_cabrales/scripts/05_08_buildings.py`.

Было:

```python
municipality_code = "33033"              # Lena, the code in the name of the cadastre file
```

Стало:

```python
municipality_code = "33008"              # Cabrales, the code in the name of the cadastre file
```

В комментарии в начале этого файла тоже меняем `municipality 33033 (Lena)` на `municipality 33008 (Cabrales)`.

**Правка: скрипт приходов.** Откроем `linereach_cabrales/scripts/05_09_parishes.py`.

Было:

```python
municipality_name = "LENA"               # as the field concejo writes it: capital letters
```

Стало:

```python
municipality_name = "CABRALES"           # as the field concejo writes it: capital letters
```

В четырёх остальных скриптах менять нечего: они берут зону и границу из проекта. В комментариях всех семи файлов имя проекта `linereach_lena.qgz` меняем на `linereach_cabrales.qgz`, чтобы файл говорил правду о себе.

Запускаем скрипты по одному, в этом порядке. Каждый открываем в редакторе консоли и нажимаем **Run Script**.

**Муниципалитеты**, `04_01_municipalities.py`:

```
municipalities: 78 features, EPSG:25830, provider WFS
fields: ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
added to the project: save the project to keep it
```

**Граница и зоны**, `04_04_zones.py`:

```
municipalities: 78 features, EPSG:25830
boundary: CABRALES (33008), 238.8 km2, perimeter 72.4 km
zone_1km: margin 1.0 km, 311.3 km2, between 238.8 and 314.3 km2
zone_20km: margin 20.0 km, 2756.1 km2, between 238.8 and 2943.0 km2
saved: boundary.gpkg, layers ['boundary', 'zone_1km', 'zone_20km']
added to the project: zone_20km, 1 feature, EPSG:25830
added to the project: zone_1km, 1 feature, EPSG:25830
added to the project: boundary, 1 feature, EPSG:25830
```

Cabrales меньше Lena: 238,8 км² против 318,4.

**Линии BTN**, `05_01_lines_btn.py`:

```
btn_spain: 18505 features, EPSG:4258
lines_btn: 16 features, EPSG:25830, 107.8 km
  01 (< 100 kV): 27.8 km
  02 (100-150 kV): 40.4 km
  03 (220 kV): 26.1 km
  04 (400 kV): 13.4 km
saved: lines.gpkg, layer lines_btn
added to the project: lines_btn, 16 features, EPSG:25830
```

**Линии OpenStreetMap**, `05_02_lines_osm.py`:

```
osm_asturias: EPSG:4326, fields 10
power lines of Asturias: 3169 features
lines_osm: 48 features, EPSG:25830, 122.9 km
  0.4 kV: 0.2 km
  24.0 kV: 12.2 km
  30.0 kV: 10.9 km
  132.0 kV: 30.8 km
  220.0 kV: 26.1 km
  400.0 kV: 13.4 km
  no voltage tag: 29.2 km
saved: lines.gpkg, layer lines_osm
added to the project: lines_osm, 48 features, EPSG:25830
```

**Линии IDEAS**, `05_03_lines_ideas.py`:

```
ideas_asturias: 11138 features in the service, EPSG:25830
in the rectangle of zone_1km: 135 features, the limit of the service is 1000
lines_ideas: 90 features, EPSG:25830, 120.1 km
saved: lines.gpkg, layer lines_ideas
added to the project: lines_ideas, 90 features, EPSG:25830
```

**Здания**, `05_08_buildings.py`:

```
A.ES.SDGC.BU.33008.building.gml: 3562 buildings, EPSG:25830
residential_buildings: 3025 buildings, 3260 dwellings, EPSG:25830
  residential buildings with 0 dwellings: 195
  dwellings in buildings of other use, not counted: 3 of 3263 (0.09%)
  residential buildings not inside the boundary: 0, with 0 dwellings
saved: buildings.gpkg, layer residential_buildings
added to the project: residential_buildings, 3025 features, EPSG:25830
```

**Приходы**, `05_09_parishes.py`:

```
parishes: 9, EPSG:25830
dwellings: all 3260, in parishes 3260, outside every parish 0 (0 buildings)
parishes with fewer than 5 residential buildings (numbers not published): 0
saved: parishes.gpkg, layer parishes
added to the project: parishes, 9 features, EPSG:25830
```

Сохраняем проект: **Project → Save**.

Семь скриптов прошли с первого раза. Уже видно, что Cabrales устроен иначе. В Lena на 4183 жилых здания приходится 8196 жилищ: там есть город с многоквартирными домами. В Cabrales на 3025 зданий 3260 жилищ: почти везде один дом — одно жилище. Линий в зоне от 108 до 123 км на каждой из трёх карт, примерно вдвое меньше, чем в Lena. Приходов 9, а не 24.

**Коротко:** данные Cabrales готовы теми же скриптами; поменялись три строки, и все три — в шаге `# Take the data`.

## Кирпичик 3. Один запуск плагина

Это и есть проверка переносимости. Код инструмента мы не открывали. Настройки те же. Меняются только входы.

В консоли, с открытым проектом Cabrales:

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
```

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
folder = home / "output" / "cabrales_0_4_1"
```

Запуск. В строке те же четырнадцать параметров, что для Lena; другой только текст `NOTE`. Служба пожарных частей та же, `SEPA`: она отвечает за Cabrales, как и за Lena.

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Cabrales (INE 33008); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13", "FOLDER": str(folder)})
```

QGIS на время замирает и возвращает приглашение консоли без ошибки.

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

Все восемь файлов на месте. Отчёт о запуске целиком:

```python
print((folder / "run_report.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.4.1, algorithm linereach:municipality
run: 2026-12-29T20:01:43+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Cabrales (INE 33008); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
boundary: boundary, 1 features, file boundary.gpkg, SHA-256 e74759351c433d54b68fd528ce343f1a36d12594088028a1ff4d5a3e18f73864
buildings: residential_buildings, 3025 features, file buildings.gpkg, SHA-256 406df7158d1b1de4cf66b89b03935e3e110e5a468118a1dee96f2bef5976fd52; dwellings field numberOfDwellings
lines: lines_btn, 16 features, file lines.gpkg, SHA-256 7e4588812053eef1d42a6cdbc12e7d0bb38896ff8014944f98ce7926e8d92132; conductors inside substations left out: 0
lines: lines_osm, 48 features, file lines.gpkg, SHA-256 7e4588812053eef1d42a6cdbc12e7d0bb38896ff8014944f98ce7926e8d92132; conductors inside substations left out: 0
roads: osm_lines, features not counted, file asturias-latest.osm.pbf, SHA-256 de3596125e030686ad867f56065e668d8f038eae267aef0a519ce89e519d93f5
fire stations: fire_stations, 21 features, file fire_stations.csv, SHA-256 e3d209c8fb64d1a3ae759d626005b5497e2a1852a0f359063023a105695ccd26; service SEPA
sub-areas: parishes, 9 features, file parishes.gpkg, SHA-256 fb6b73a42d29a1edb77d5d2ef25ab36dab703f736fd72616820ddfcc2165336a; name field topo_ofi
settings: margin 20000 m, line section 500 m, grid cell 1000 m in EPSG:3035, numbers below 5 buildings not shown
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
settings: config/road_speeds.csv, SHA-256 e30a61f18014cb29e6e6c0fe69715ed11f3357e9e8e73e086114fe35911d4a61
settings: config/urgency_matrix.csv, SHA-256 020aec63c2ebfeeda4a9dfdcbbf2efbcb56af45d8e3f384cd4af590fa3497e80
result: buildings: 3025; by band: {1: 59, 2: 153, 3: 426, 4: 953, 5: 1434}
result: travel time: stations by day ['Cangas de Onís', 'Llanes'], by night ['Cangas de Onís', 'Llanes']; 9746 road segments, 162854 nodes, 326245 edges; buildings with a travel time: 3025
result: urgency: class 1: 110 buildings, 137 dwellings, class 2: 242 buildings, 260 dwellings, class 3: 509 buildings, 537 dwellings, class 4: 643 buildings, 787 dwellings, class 5: 1521 buildings, 1539 dwellings
result: line sections: 494 of at most 500 m, 79 with buildings near them; buildings near a line: 1591
result: grid: 53 cells with residential buildings, 35 shown
result: table by sub-area: 50 rows, 19 hidden
result: completeness, lines_btn: on 2 of 2 layers 94.1 km, on 1 of 2 layers 1.5 km
result: completeness, lines_osm: on 2 of 2 layers 94.5 km, on 1 of 2 layers 14.3 km
files: ['buildings.gpkg', 'sections.gpkg', 'grid.gpkg', 'grid_urgency.tif', 'grid_dwellings.tif', 'table_by_subarea.csv', 'completeness.gpkg', 'run_report.txt']
```

Читаем отчёт.

**Версия и настройки.** `LineReach 0.4.1`, и три контрольные суммы файлов настроек те же, что в отчёте Lena: `dea403db…`, `e30a61f1…`, `020aec63…`. Инструмент и настройки ровно те, что заморожены меткой.

**Расстояния.** 3025 зданий; ближе 10 м к линии 59, от 10 до 25 м — 153.

**Время.** Время доезда есть у всех 3025 зданий. Ближайшие пожарные части — Cangas de Onís и Llanes; обе стоят за пределами Cabrales.

**Срочность.** Здесь главная разница с Lena. В Lena в классах 1 и 2 вместе было 39 зданий, и в одном из них меньше пяти. В Cabrales в классе 1 — 110 зданий, в классе 2 — 242. Домов у самых линий здесь примерно столько же, сколько в Lena: 212 и 228 зданий ближе 25 м. Разница в другом: до них дальше ехать.

**Проверка переносимости пройдена:** инструмент отработал на втором муниципалитете без единой правки кода и настроек.

Одна оговорка о дорогах. Cabrales лежит на восточном краю Asturias, а выгрузка OpenStreetMap у нас — только Asturias. Дорог соседних регионов в ней нет. На результат это сегодня не повлияло: время получили все здания, и обе пожарные части стоят в Asturias.

**Коротко:** один запуск, восемь файлов, ни одной правки; в Cabrales 352 здания в двух самых срочных классах.

## Кирпичик 4. Согласие трёх карт

С этого места мы больше не проверяем инструмент. Мы им пользуемся.

**Вопрос (RQ1).** Насколько три открытые карты согласны в том, где идут линии [2]. Это вопрос о полноте: есть ли линия на карте вообще.

**Наивный ответ.** Карты рисуют одну и ту же сеть, значит, должны совпасть. Но их делали разные люди в разное время: BTN ведёт национальный институт, OpenStreetMap рисуют добровольцы, карта IDEAS снята в 2003 году. Линия может быть на одной карте и отсутствовать на другой. Одна и та же линия может быть нарисована на двух картах в нескольких метрах друг от друга.

**Наивный способ измерить.** Сравнить длины: сколько километров линий на одной карте и сколько на другой. Он не годится. Одинаковые длины могут сложиться из разных линий: на первой карте есть одна линия и нет другой, на второй наоборот, а сумма та же. Нужна мера, которая смотрит на место, а не на сумму. На числах Lena мы это увидим.

**Правило.** Как измерять, записано в плане заранее [2]. Каждую линию первой карты заменяем точками через 5 м: одна точка стоит за 5 м линии. Для каждой точки находим расстояние до ближайшей линии второй карты. Доля точек, у которых это расстояние не больше 5 м, — это доля длины первой карты, которую вторая карта подтверждает с допуском 5 м. Второй допуск — 10 м. Считаем в обе стороны: «BTN to OSM» и «OSM to BTN» — разные числа, потому что каждая карта может знать то, чего не знает другая.

Допуски взяты из точности BTN: 5 м — её наибольшая заявленная ошибка, 10 м — вдвое больше.

Все карты обрезаем по границе муниципалитета. Это решение мы записали в журнал исследования до метки версии: в плане сказано «по муниципалитету», а раньше, для Lena, мы пробовали считать по зоне 1 км вокруг него.

Рядом с главным расчётом скрипт делает два дополнительных, разведочных. Первый: вторую карту обрезаем на 10 м шире границы, чтобы линия, идущая вдоль самой границы снаружи, не считалась пропавшей. Второй: для BTN и OpenStreetMap ищем линию второй карты только того же класса напряжения.

Создадим файл `11_03_line_maps.py` в папке `scripts` проекта Cabrales. Разберём по частям.

**Часть первая: настройки.**

```python
# Do the three maps of power lines agree inside the municipality? (question RQ1 of the LineReach study)
# For each pair of maps: the share of the length of the first map that has a line of the second map
# within 5 m and within 10 m, both directions; for BTN and OpenStreetMap also by voltage class.
# As registered: every map clipped to the boundary of the municipality.
# Exploratory: the second map clipped 10 m wider than the boundary; and lines of the same voltage class only.
# The same script runs in the project of any municipality that has the four layers.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003; Unidades Administrativas, 2026)
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

LAYER_NAMES = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
STEP_M = 5                  # one point every 5 m of line: each point stands for 5 m
TOLERANCES_M = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
EDGE_M = 10                 # exploratory: the second map is clipped this much wider than the boundary
TARGET_CRS = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres
```

**Часть вторая: четыре функции.**

```python
def clipped(lines: QgsVectorLayer, area: QgsVectorLayer) -> QgsVectorLayer:
    """The lines cut to the area."""
    return processing.run("native:clip", {"INPUT": lines, "OVERLAY": area, "OUTPUT": "memory:"})["OUTPUT"]


def nearest_distances(points: list, lines: list) -> list[float]:
    """Distance in metres from every point to the nearest of the lines; an empty list if there are no lines."""
    if not lines:
        return []
    index = QgsSpatialIndex(flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    for line in lines:
        index.addFeature(line)
    distances = []
    for point in points:
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min(index.geometry(line_id).distance(point.geometry()) for line_id in ids))
    return distances


def shares(distances: list[float]) -> str:
    """The shares of the distances within each tolerance, as text; a dash if there is nothing to compare with."""
    if not distances:
        return "       -          -"
    return "  ".join(f"{len([d for d in distances if d <= limit]) / len(distances):9.1%}" for limit in TOLERANCES_M)


def voltage_code(source: str, feature) -> str:
    """BTN voltage class of a line or of a point on it: the field of BTN, or the class of the OpenStreetMap tag."""
    if source == "BTN":
        return feature["tensi_0710"]
    return core.class_of_tag(feature["voltage"])
```

`clipped` обрезает линии по области. `nearest_distances` знакома по сравнению карт Lena, с одним отличием: она получает не слой, а список линий, и сама строит из него пространственный индекс методом `addFeature`. Так ей можно дать не всю карту, а только линии одного класса. `shares` превращает список расстояний в две доли, для 5 и для 10 м. `voltage_code` даёт класс напряжения в кодах BTN: у линии BTN он лежит в поле `tensi_0710`, а у линии OpenStreetMap его считает функция ядра `class_of_tag` по тегу `voltage`.

**Часть третья: данные, отбор, расчёт.**

```python
# Take the data
project = QgsProject.instance()

# Check the input
layers = {}
for name in ["boundary"] + list(LAYER_NAMES.values()):
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != TARGET_CRS:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {TARGET_CRS}")
    layers[name] = found[0]
boundary = layers["boundary"]
if boundary.featureCount() != 1:
    raise ValueError(f"boundary has {boundary.featureCount()} features, expected exactly 1")

# Select: every map inside the boundary, and inside the boundary made 10 m wider
wider = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": EDGE_M, "OUTPUT": "memory:"})["OUTPUT"]
inside = {source: clipped(layers[name], boundary) for source, name in LAYER_NAMES.items()}
inside_wider = {source: clipped(layers[name], wider) for source, name in LAYER_NAMES.items()}

# Calculate
points = {}
print("length of the lines inside the boundary:")
for source in LAYER_NAMES:
    layer = processing.run("native:pointsalonglines", {"INPUT": inside[source], "DISTANCE": STEP_M, "OUTPUT": "memory:"})["OUTPUT"]
    points[source] = list(layer.getFeatures())
    km = sum(line.geometry().length() for line in inside[source].getFeatures()) / 1000
    print(f"  {source:6} {inside[source].featureCount():4} lines  {km:6.1f} km  {len(points[source]):6} points")
pairs = [(first, second) for first in LAYER_NAMES for second in LAYER_NAMES if first != second]
lines_inside = {source: list(inside[source].getFeatures()) for source in LAYER_NAMES}
lines_wider = {source: list(inside_wider[source].getFeatures()) for source in LAYER_NAMES}
strict = {pair: nearest_distances(points[pair[0]], lines_inside[pair[1]]) for pair in pairs}
with_edge = {pair: nearest_distances(points[pair[0]], lines_wider[pair[1]]) for pair in pairs}
```

Три словаря с одинаковыми ключами, `BTN`, `OSM`, `IDEAS`: карта внутри границы, карта внутри границы с запасом 10 м и точки вдоль карты. Список `pairs` — шесть пар «первая карта, вторая карта». Для каждой пары расстояния считаются дважды: `strict` — как записано в плане, `with_edge` — с запасом.

**Часть четвёртая: проверка и печать.**

```python
# Check the result
for pair in pairs:
    if len(strict[pair]) != len(points[pair[0]]) or len(with_edge[pair]) != len(points[pair[0]]):
        raise ValueError(f"{pair}: the number of distances differs from the number of points")
    if any(wide > narrow + 0.001 for narrow, wide in zip(strict[pair], with_edge[pair])):
        raise ValueError(f"{pair}: a distance grew when the second map was clipped wider")

header = "  ".join(f"within {limit:2} m" for limit in TOLERANCES_M)
print(f"share of the length of the first map with a line of the second map nearby ({header}):")
print("  as registered, both maps inside the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(strict[pair])}")
print(f"  exploratory, the second map {EDGE_M} m wider than the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(with_edge[pair])}")

print("by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
print("  class        km    as registered, any line of the second map    exploratory, lines of the same class only")
for first, second in [("BTN", "OSM"), ("OSM", "BTN")]:
    codes = [voltage_code(first, point) for point in points[first]]
    for code in sorted(set(codes)):
        of_class = [point for point, point_code in zip(points[first], codes) if point_code == code]
        to_any = [d for d, point_code in zip(strict[(first, second)], codes) if point_code == code]
        same_class = [line for line in lines_inside[second] if voltage_code(second, line) == code]
        to_same = nearest_distances(of_class, same_class)
        print(f"  {first:5} to {second:5} {code:10} {len(of_class) * STEP_M / 1000:6.1f}   {shares(to_any)}        {shares(to_same)}")
```

Проверок две. Расстояний должно быть столько же, сколько точек. И расстояние не может вырасти, когда вторую карту обрезали шире: линий в ней стало больше или столько же.

Сохраним файл и нажмём **Run Script**. Ответ для Cabrales:

```
length of the lines inside the boundary:
  BTN      15 lines    95.5 km   19115 points
  OSM      43 lines   108.8 km   21781 points
  IDEAS    80 lines   106.9 km   21429 points
share of the length of the first map with a line of the second map nearby (within  5 m  within 10 m):
  as registered, both maps inside the boundary:
    BTN   to OSM       96.4%      98.5%
    BTN   to IDEAS     78.2%      88.3%
    OSM   to BTN       84.8%      86.9%
    OSM   to IDEAS     74.2%      86.0%
    IDEAS to BTN       69.9%      78.8%
    IDEAS to OSM       75.4%      87.0%
  exploratory, the second map 10 m wider than the boundary:
    BTN   to OSM       96.4%      98.5%
    BTN   to IDEAS     78.2%      88.3%
    OSM   to BTN       84.8%      86.9%
    OSM   to IDEAS     74.2%      86.0%
    IDEAS to BTN       69.9%      78.8%
    IDEAS to OSM       75.4%      87.0%
by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  class        km    as registered, any line of the second map    exploratory, lines of the same class only
  BTN   to OSM   01           26.9       94.7%      98.2%            30.5%      34.2%
  BTN   to OSM   02           36.0       94.4%      97.3%            63.1%      66.0%
  BTN   to OSM   03           21.4      100.0%     100.0%           100.0%     100.0%
  BTN   to OSM   04           11.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   01           22.3       86.9%      91.1%            36.8%      41.3%
  OSM   to BTN   02           27.8       93.1%      96.8%            81.6%      85.4%
  OSM   to BTN   03           21.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   04           11.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   no tag       26.1       55.1%      56.2%               -          -
```

Копируем этот же файл в `linereach_lena/scripts`, открываем проект `linereach_lena.qgz` и запускаем там. Ответ для Lena:

```
length of the lines inside the boundary:
  BTN      40 lines   202.5 km   40512 points
  OSM     100 lines   205.1 km   41074 points
  IDEAS   271 lines   226.4 km   45428 points
share of the length of the first map with a line of the second map nearby (within  5 m  within 10 m):
  as registered, both maps inside the boundary:
    BTN   to OSM       82.7%      86.5%
    BTN   to IDEAS     77.9%      82.8%
    OSM   to BTN       81.7%      85.9%
    OSM   to IDEAS     72.1%      79.1%
    IDEAS to BTN       69.8%      74.3%
    IDEAS to OSM       65.3%      71.5%
  exploratory, the second map 10 m wider than the boundary:
    BTN   to OSM       82.7%      86.5%
    BTN   to IDEAS     77.9%      82.8%
    OSM   to BTN       81.7%      85.9%
    OSM   to IDEAS     72.1%      79.1%
    IDEAS to BTN       69.8%      74.3%
    IDEAS to OSM       65.3%      71.5%
by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  class        km    as registered, any line of the second map    exploratory, lines of the same class only
  BTN   to OSM   01          119.1       74.0%      77.7%            66.7%      70.1%
  BTN   to OSM   02            2.9       88.9%      89.8%               -          -
  BTN   to OSM   03           29.1       94.5%      99.1%            94.5%      99.1%
  BTN   to OSM   04           51.4       95.8%      99.5%            95.8%      99.5%
  OSM   to BTN   01          104.5       78.7%      82.9%            76.1%      80.1%
  OSM   to BTN   03           29.1       94.5%      99.1%            94.4%      99.0%
  OSM   to BTN   04           51.4       95.8%      99.5%            95.8%      99.5%
  OSM   to BTN   no tag       20.4       43.6%      48.1%               -          -
```

Потом снова открываем проект Cabrales.

Что говорят числа.

**Длина.** Внутри Cabrales карты дают 95,5, 108,8 и 106,9 км линий; внутри Lena — 202,5, 205,1 и 226,4 км. Посмотрим на BTN и OpenStreetMap в Lena. На сколько процентов вторая длиннее первой:

```python
round(100 * 205.1 / 202.5 - 100, 1)
```

```
1.3
```

По длине эти две карты почти одинаковы. А строки `BTN to OSM` и `OSM to BTN` для Lena говорят другое: рядом с линией одной карты линия другой есть только у 82,7 и 81,7 % длины. Больше шестой части каждой карты — линии, которых на другой нет. Сравнение длин этого бы не увидело.

**Положение.** В Cabrales почти всё, что знает BTN, есть и на OpenStreetMap: 96,4 % в пределах 5 м. Обратное неверно: только 84,8 % линий OpenStreetMap имеют рядом линию BTN. OpenStreetMap здесь знает больше. В Lena две карты согласны хуже и поровну в обе стороны: около 82 % в пределах 5 м. Пары с картой IDEAS согласуются слабее: в пределах 5 м от 65 до 78 % в обоих муниципалитетах.

**По классу напряжения.** Большие линии, 220 и 400 кВ, карты видят одинаково: от 94,5 до 100 %. Расхождение сидит в линиях ниже 100 кВ и в линиях OpenStreetMap, у которых напряжение не записано: у таких линий линия BTN есть рядом примерно в половине случаев. А мимо деревенских домов идут как раз линии низкого класса.

**Разведочные расчёты.** Запас 10 м у границы не изменил ни одного числа: строки второго блока повторяют первый. Край муниципалитета на ответ не влияет. Расчёт «только своего класса» показал другое. В Cabrales у 94,7 % длины линий BTN ниже 100 кВ есть рядом линия OpenStreetMap, но линия того же класса — только у 30,5 %. Значит, карты часто согласны в том, где идёт линия, и не согласны в том, какого она напряжения, или напряжение на OpenStreetMap не записано.

**Ответ на первый вопрос.** Три карты не показывают одну и ту же сеть. С допуском 10 м одна карта подтверждает от 71,5 до 86,5 % длины другой в Lena и от 78,8 до 98,5 % в Cabrales. Магистральные линии совпадают почти полностью; расходятся карты там, где линии идут к домам.

**Что это значит.** Тому, кто берёт одну открытую карту, это первое предупреждение: одна карта — не вся сеть, и не хватает на ней как раз тех линий, ради которых мы считаем. Но процент длины ещё не говорит, сколько жилищ при этом теряется. Об этом второй вопрос.

**Коротко:** согласие карт измерено в обе стороны для шести пар; большие линии совпадают, малые — нет.

## Кирпичик 5. Жилища по картам

**Вопрос (RQ2).** Насколько число жилищ ближе 25 м к линии зависит от того, какую карту взять [2]. Это уже вопрос не о картах, а об ответе, ради которого всё делается.

**Наивный ответ.** BTN и OpenStreetMap согласны на 82–98 %, значит, и число жилищ по ним разойдётся на те же несколько процентов, самое большее на пятую часть.

**Почему он может быть неверен.** Он был бы верен, если бы дома стояли вдоль всех линий одинаково густо. Но мы только что видели, где именно карты расходятся: большие линии совпадают, а линии ниже 100 кВ нет. К деревням идут как раз линии низкого класса. Карта, которая теряет такие линии, теряет мало километров и, возможно, много домов.

**Проверим руками на одной паре карт.** В консоли, в проекте Cabrales. Берём слой жилых зданий и линии BTN списком геометрий:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
btn_geometries = [line.geometry() for line in project.mapLayersByName("lines_btn")[0].getFeatures()]
```

```python
len(btn_geometries)
```

```
16
```

Теперь здания, от которых до ближайшей линии BTN меньше 25 м. Для каждого здания `min` берёт наименьшее из шестнадцати расстояний:

```python
near_btn = [building for building in buildings.getFeatures() if min(line.distance(building.geometry()) for line in btn_geometries) < 25]
```

```python
len(near_btn)
```

```
115
```

```python
sum(building["numberOfDwellings"] or 0 for building in near_btn)
```

```
147
```

115 зданий, в них 147 жилищ. Запись `or 0` считает пустое поле жилищ нулём. То же самое для OpenStreetMap:

```python
osm_geometries = [line.geometry() for line in project.mapLayersByName("lines_osm")[0].getFeatures()]
```

```python
near_osm = [building for building in buildings.getFeatures() if min(line.distance(building.geometry()) for line in osm_geometries) < 25]
```

```python
len(near_osm)
```

```
207
```

```python
sum(building["numberOfDwellings"] or 0 for building in near_osm)
```

```
257
```

По BTN 147 жилищ, по OpenStreetMap 257. Какую долю второго числа составляет первое:

```python
round(100 * 147 / 257, 1)
```

```
57.2
```

Поставим рядом два числа для одной и той же пары карт в Cabrales. Линия BTN есть в пределах 5 м у 84,8 % длины линий OpenStreetMap. А жилищ BTN находит 57,2 % от того, что находит OpenStreetMap. Не хватает 15 % километров и 43 % жилищ. Наивный ответ не прошёл.

**Правило.** Для всех карт считаем так, как записано в плане заранее [2]. Здания одни и те же. Расстояние до ближайшей линии считаем четыре раза: только по OpenStreetMap, только по BTN, только по IDEAS и по BTN и OpenStreetMap вместе, как это делает сам инструмент. Каждый раз складываем жилища в зданиях ближе 25 м. Считать расстояние заново нам не нужно: у плагина есть алгоритм **Distance to power lines**, `linereach:distances`, и список карт линий — его обычный вход.

Скрипт делает то же, что мы сейчас сделали руками, но через алгоритм плагина и для четырёх наборов карт. От алгоритма он получает три вещи, которых в наших ячейках не было: проводники внутри подстанций убраны, здания разложены по интервалам расстояния, о каждом запуске записан отчёт.

Создадим `11_03_dwellings_by_map.py`.

**Часть первая: настройки, данные, вход.**

```python
# How much does the number of dwellings near lines depend on the map of lines? (question RQ2 of the LineReach study)
# The algorithm "Distance to power lines" of the plugin runs four times on the same residential buildings:
# with OpenStreetMap alone, BTN alone, IDEAS alone, and BTN and OpenStreetMap together (what the tool uses).
# For each run: buildings and dwellings nearer than 25 m, dwellings by distance band, and the difference from
# the run with BTN and OpenStreetMap together. Only totals of the municipality; a count of 1 to 4 buildings is not shown.
# The same script runs in the project of any municipality that has the layers named in RUNS.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003);
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

from pathlib import Path

import processing
from qgis.core import QgsProject

import linereach_core as core

NEAR_M = 25                 # the registered threshold: dwellings nearer than 25 m to a mapped line
MIN_BUILDINGS = 5           # a count below this is not shown
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"OSM": ["lines_osm"], "BTN": ["lines_btn"], "IDEAS": ["lines_ideas"], "BTN+OSM": ["lines_btn", "lines_osm"]}
REFERENCE = "BTN+OSM"

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
near_bands = [band.band for band in bands if band.to_m is not None and band.to_m <= NEAR_M]
report_folder = project_folder / "output" / "dwellings_by_map"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found[0]
if not near_bands:
    raise ValueError(f"no distance band ends at or below {NEAR_M} m")
report_folder.mkdir(exist_ok=True)
```

`RUNS` — четыре запуска: имя и список слоёв линий. Что значит «ближе 25 м», скрипт узнаёт из файла интервалов: это интервалы, у которых верхняя граница не больше 25 м, у нас первый и второй. Какие слои должны быть в проекте, скрипт выводит из `RUNS` сам: в список `needed` попадают слой зданий и каждое имя слоя линий по одному разу. Поэтому, чтобы добавить или убрать карту, достаточно поменять `RUNS`.

**Часть вторая: четыре запуска.**

```python
# Calculate
table = {}                               # run -> band -> [buildings, dwellings]
for label, line_names in RUNS.items():
    result = processing.run("linereach:distances", {
        "BUILDINGS": layers["residential_buildings"], "LINES": [layers[name] for name in line_names],
        "CRS": "EPSG:25830", "NOTE": f"dwellings by map of lines: {label}",
        "OUTPUT": "memory:", "REPORT": str(report_folder / f"report_{label.replace('+', '_')}.txt")})
    by_band = {band.band: [0, 0] for band in bands}
    for building in result["OUTPUT"].getFeatures():
        by_band[building["band"]][0] += 1
        by_band[building["band"]][1] += building[DWELLINGS_FIELD] or 0
    table[label] = by_band
```

Результат каждого запуска — слой зданий с полем `band` в памяти, `"OUTPUT": "memory:"`; на диск пишется только отчёт о запуске, в папку `output/dwellings_by_map`. Для каждого интервала копим два числа: здания и жилища.

**Часть третья: проверка и печать.**

```python
# Check the result
totals = {label: (sum(row[0] for row in table[label].values()), sum(row[1] for row in table[label].values())) for label in RUNS}
if len(set(totals.values())) != 1:
    raise ValueError(f"the four runs do not hold the same buildings and dwellings: {totals}")
buildings_total, dwellings_total = totals[REFERENCE]
print(f"residential buildings {buildings_total}, dwellings {dwellings_total}; nearer than {NEAR_M} m: bands {near_bands}")
print(f"{'lines':8} {'buildings':>9} {'dwellings':>9} {'share':>6} {'difference':>10}   dwellings by band")
near_reference = sum(table[REFERENCE][band][1] for band in near_bands)
for label in RUNS:
    near_buildings = sum(table[label][band][0] for band in near_bands)
    near_dwellings = sum(table[label][band][1] for band in near_bands)
    by_band = [str(row[1]) if row[0] == 0 or row[0] >= MIN_BUILDINGS else "not shown" for row in table[label].values()]
    if 0 < near_buildings < MIN_BUILDINGS:
        print(f"{label:8} {'not shown':>9}")
    else:
        print(f"{label:8} {near_buildings:9} {near_dwellings:9} {near_dwellings / dwellings_total:6.1%} {near_dwellings - near_reference:+10}   {', '.join(by_band)}")
```

Проверка одна, но важная: во всех четырёх запусках должно быть одно и то же число зданий и жилищ. Сравнение имеет смысл, только если меняется одна вещь — карта. Счёт от одного до четырёх зданий скрипт не печатает.

Сохраним, **Run Script**. Ответ для Cabrales:

```
residential buildings 3025, dwellings 3260; nearer than 25 m: bands [1, 2]
lines    buildings dwellings  share difference   dwellings by band
OSM            207       257   7.9%         -4   86, 171, 445, 1099, 1459
BTN            115       147   4.5%       -114   59, 88, 239, 669, 2205
IDEAS          152       171   5.2%        -90   46, 125, 306, 881, 1902
BTN+OSM        212       261   8.0%         +0   88, 173, 459, 1087, 1453
```

Тот же файл копируем в `linereach_lena/scripts` и запускаем в проекте Lena:

```
residential buildings 4183, dwellings 8196; nearer than 25 m: bands [1, 2]
lines    buildings dwellings  share difference   dwellings by band
OSM            153       204   2.5%       -193   41, 163, 335, 813, 6844
BTN            156       272   3.3%       -125   126, 146, 476, 1150, 6298
IDEAS          309       540   6.6%       +143   124, 416, 476, 1399, 5781
BTN+OSM        228       397   4.8%         +0   151, 246, 569, 1344, 5886
```

Столбцы: здания и жилища ближе 25 м, доля от всех жилищ муниципалитета, разница с запуском `BTN+OSM`, и жилища по пяти интервалам. Строки `BTN` и `OSM` для Cabrales повторяют наш счёт руками: 115 зданий и 147 жилищ, 207 и 257.

**Cabrales.** По двум картам вместе у линий 261 жилище. Одна OpenStreetMap даёт почти столько же, 257. Одна BTN — 147, чуть больше половины. Одна IDEAS — 171.

**Lena.** По двум картам вместе 397 жилищ. Одна OpenStreetMap — 204, одна BTN — 272. А одна IDEAS — 540, больше, чем две другие карты вместе.

Почему в Lena карта 2003 года находит у линий больше жилищ, по этим числам сказать нельзя. Возможны оба объяснения: на ней есть линии у домов, которых нет на новых картах, или часть её линий с тех пор убрали под землю. Отличить одно от другого может только проверка на месте или по снимку.

**Ответ на второй вопрос.** Число жилищ у линий зависит от карты сильно. Относительно того, что считает инструмент, одна карта даёт от −114 до −4 жилищ в Cabrales и от −193 до +143 в Lena. Даже знак разницы для одной и той же карты в двух муниципалитетах разный: IDEAS в Cabrales занижает, в Lena завышает. Поэтому инструмент и берёт две карты сразу, и поэтому рядом с результатом он кладёт карту полноты.

Во сколько раз самое большое число больше самого малого, в Cabrales и в Lena:

```python
round(261 / 147, 1)
```

```
1.8
```

```python
round(540 / 204, 1)
```

```
2.6
```

**Два ответа вместе.** Карты подтверждают друг у друга от 71,5 до 98,5 % длины линий с допуском 10 м. А число жилищ у линий по ним различается в 1,8 раза в Cabrales и в 2,6 раза в Lena. Небольшое расхождение карт даёт большое расхождение ответа, потому что расходятся карты там, где живут люди. Для любого, кто считает по одной открытой карте, отсюда практический вывод: число жилищ у линий сообщают вместе с именем карты, и одно такое число — оценка, а не счёт.

**Чего мы ещё не знаем.** Остаются два шага исследования. Линия, которая на карте есть, нарисована с ошибкой в несколько метров; насколько это двигает число жилищ — вопрос RQ3. И связано ли число жилищ у линий с тем, что на самом деле происходит в шторм, — проверка H1 на 78 муниципалитетах Asturias.

**Коротко:** те же здания, четыре набора карт; ответ различается почти вдвое в Cabrales и больше чем вдвое в Lena.

## Кирпичик 6. Время по интервалам расстояния

Этот кирпичик не отвечает ни на один из четырёх вопросов исследования. Это разведочная таблица при нём [2]: она описывает два места, а главного вывода по ней не делают. Отчёт плагина называет классы срочности, но не показывает само время. Посмотрим на него по интервалам расстояния.

Создадим `11_03_time_by_band.py`. Он короткий, читаем целиком.

```python
# Travel time of a fire engine by distance band, for the run of one municipality (exploratory in the LineReach study).
# For each distance band: residential buildings, dwellings, and the median and the longest travel time, by day and by night.
# Only totals; a band with 1 to 4 buildings is not shown. Travel time is a lower bound: the road at the legal speed limit only.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

RUN_FOLDER = "lena_checks"               # the folder of the run inside output/
MIN_BUILDINGS = 5                        # a count below this is not shown

# Take the data
project_folder = Path(QgsProject.instance().homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
buildings = QgsVectorLayer(str(project_folder / "output" / RUN_FOLDER / "buildings.gpkg"), "run_buildings", "ogr")

# Check the input
if not buildings.isValid():
    raise ValueError(f"no buildings.gpkg in output/{RUN_FOLDER}: run the plugin first, or correct RUN_FOLDER")

# Calculate
rows = {band.band: {"buildings": 0, "dwellings": 0, "day": [], "night": []} for band in bands}
no_time = 0
for building in buildings.getFeatures():
    row = rows[building["band"]]
    row["buildings"] += 1
    row["dwellings"] += building["numberOfDwellings"] or 0
    if building["minutes_day"] is None or building["minutes_night"] is None:
        no_time += 1
    else:
        row["day"].append(building["minutes_day"])
        row["night"].append(building["minutes_night"])

# Check the result
if sum(row["buildings"] for row in rows.values()) != buildings.featureCount():
    raise ValueError("the bands do not add up to the buildings of the run")
print(f"run {RUN_FOLDER}: {buildings.featureCount()} buildings, without a travel time {no_time}")
print(f"{'band':24} {'buildings':>9} {'dwellings':>9}   day: median, longest   night: median, longest (minutes)")
for band in bands:
    row = rows[band.band]
    label = f"{band.band}: {band.from_m:g}-{band.to_m:g} m" if band.to_m is not None else f"{band.band}: {band.from_m:g} m and more"
    if 0 < row["buildings"] < MIN_BUILDINGS or not row["day"]:
        print(f"{label:24} {'not shown':>9}")
    else:
        print(f"{label:24} {row['buildings']:9} {row['dwellings']:9}   {statistics.median(row['day']):11.1f} {max(row['day']):8.1f}   {statistics.median(row['night']):13.1f} {max(row['night']):8.1f}")
```

Скрипт открывает слой зданий из папки запуска и для каждого интервала собирает два списка минут, днём и ночью. `statistics.median` даёт медиану: время, меньше которого ехать до половины зданий. `max` — самое долгое. Единственное, что зависит от проекта, — имя папки запуска в строке `RUN_FOLDER`.

В проекте Cabrales ставим:

```python
RUN_FOLDER = "cabrales_0_4_1"            # the folder of the run inside output/
```

**Run Script**:

```
run cabrales_0_4_1: 3025 buildings, without a travel time 0
band                     buildings dwellings   day: median, longest   night: median, longest (minutes)
1: 0-10 m                       59        88          26.7     52.9            26.7     52.9
2: 10-25 m                     153       173          26.9     52.8            26.9     52.8
3: 25-50 m                     426       459          26.8     52.7            26.8     52.7
4: 50-100 m                    953      1087          26.4     53.0            26.4     53.0
5: 100 m and more             1434      1453          24.8     59.3            24.8     59.3
```

В проекте Lena в файле остаётся `RUN_FOLDER = "lena_checks"`:

```
run lena_checks: 4183 buildings, without a travel time 0
band                     buildings dwellings   day: median, longest   night: median, longest (minutes)
1: 0-10 m                       53       151          11.1     20.9            11.1     20.9
2: 10-25 m                     175       246          12.8     27.5            12.8     27.5
3: 25-50 m                     395       569          14.1     26.9            14.1     26.9
4: 50-100 m                    950      1344          14.4     26.9            14.4     26.9
5: 100 m and more             2610      5886          10.1     27.6            10.1     27.6
```

Днём и ночью время одинаковое в обоих муниципалитетах: ближайшие части дежурят круглосуточно, и днём и ночью это одни и те же части.

Главное видно сразу. В Lena до половины зданий у линий ехать 11–14 минут, самое долгое — около 27. В Cabrales медиана 25–27 минут в каждом интервале, самое долгое у линий — 53 минуты, а вдали от линий — почти час. И это нижняя граница: только дорога, на предельной разрешённой скорости, без снега и без дерева поперёк дороги.

Вот откуда 352 здания в двух первых классах срочности. Домов у линий в Cabrales примерно столько же, сколько в Lena. Но помощь там вдвое дальше.

**Коротко:** до зданий Cabrales ехать вдвое дольше, чем до зданий Lena, в любом интервале расстояния.

## Проверяем результат вторым способом

**Жилища по одной карте.** В консоли мы посчитали руками, без плагина: по BTN 115 зданий и 147 жилищ, по OpenStreetMap 207 и 257. Скрипт жилищ по картам получил те же числа через алгоритм плагина.

**Здания ближе 25 м.** Отчёт плагина по Cabrales даёт в первых двух интервалах 59 и 153 здания, вместе 212. Скрипт жилищ по картам в строке `BTN+OSM` даёт 212. Два разных алгоритма плагина сошлись. Для Lena так же: 53 и 175 в отчёте, 228 в скрипте.

**Длина линий BTN внутри границы.** Скрипт согласия карт обрезает линии алгоритмом `native:clip`. Посчитаем ту же длину иначе: пересечём каждую линию с границей как геометрии и сложим длины. В консоли проекта Cabrales:

```python
boundary_geometry = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(line.geometry().intersection(boundary_geometry).length() for line in project.mapLayersByName("lines_btn")[0].getFeatures()) / 1000, 1)
```

```
95.5
```

В скрипте — 95,5 км.

**Жилища.** Скрипт приходов уже сверил суммы: все 3260 жилищ Cabrales лежат в приходах, вне приходов ни одного. Это проверка «Суммы» для второго муниципалитета.

## Кирпичик 7. Документы

**Правка: реестр данных.** Откроем `linereach/docs/DATA.md`.

*Зачем.* Реестр хранит запись о каждом скачивании, а сегодня их три.

*Где.* Первая строка под заголовком: `Version 0.10, 2026-12-29.` → `Version 0.11, 2026-12-29.` (вместо даты — день правки). И таблица `## Downloads`: каждую новую строку ставим после последней строки того же источника.

После второй строки `| D1 |`:

```markdown
| D1 | IDEAS WFS, `UnidadesAdministrativas:Concejos`, and IDEAS map service (REST) `UnidadesAdministrativas`, layer 3 `Parroquias`, for Cabrales (INE 33008); saved as `output/boundary.gpkg` and `output/parishes.gpkg` in the working folder of Cabrales | the state of the services on the day of download | 2026-12-29 | boundary 238.8 km2; 9 parishes; EPSG:25830; the files are not kept in this folder |
```

После строки `| D3b |`:

```markdown
| D3b | IDEAS WFS, `ServiciosInstalaciones:Líneas_eléctricas`, read by the rectangle of the 1 km zone of Cabrales | flight of 2003 | 2026-12-29 | 135 features in the rectangle, 90 inside the zone, EPSG:25830; the result is kept in `output/lines.gpkg` of the working folder of Cabrales, not in this folder |
```

После строки `| D4 |`:

```markdown
| D4 | Catastro INSPIRE download service, ATOM feed of territorial office 33 (Oviedo): file `A.ES.SDGC.BU.33008.zip` (Cabrales), layer `building` | release of 21 August 2026 | 2026-12-29 | 1,043,131 bytes; 3,562 buildings, of which 3,025 residential, EPSG:25830; SHA-256 `6ea8e8321c697e99ffadd8c973030a89a2664d60d0e0f72666e9e98dcc585372`; opened inside the ZIP, never unpacked; kept in `data/` of the working folder of Cabrales, not in this folder |
```

Числа в строках — наши; дату скачивания и контрольную сумму ставим свои.

**Правка: журнал изменений.** Откроем `linereach/CHANGELOG.md`.

*Где.* Раздел `## Towards 0.9`, после последней записи. Две новые записи:

```markdown
- Check "Portability": version 0.4.1 ran on Cabrales (INE 33008) with no change to the code or to the settings files, and wrote all its outputs: passed. Cabrales: 3,025 residential buildings with 3,260 dwellings; by distance band 59, 153, 426, 953 and 1,434 buildings; a travel time for every building; urgency classes 1 to 5: 110, 242, 509, 643 and 1,521 buildings; 494 line sections, 79 with buildings near them; grid: 53 cells, 35 shown; table by parish: 50 rows, 19 hidden.
- Data register: the downloads for Cabrales (boundary and parishes, IDEAS lines, cadastre buildings).
```

Сохраним оба файла, запишем и отправим:

```
git add CHANGELOG.md docs/DATA.md
git commit -m "Cabrales: version 0.4.1 runs without changes; agreement of the line maps and dwellings by map for Lena and Cabrales"
git push
```

Убедимся, что после метки код и настройки не менялись:

```
git diff v0.4.1 --stat -- "*.py" config metadata.txt
```

Ответ пустой: между меткой и последней записью в этих файлах нет ни одного отличия.

**Коротко:** в реестре три записи о данных Cabrales, в журнале изменений итог проверки переносимости; код тот же, что под меткой.

## Что мы показываем, а что нет

Наружу идут итоги по муниципалитету: доли согласия карт, длины линий, число жилищ у линий по картам, время по интервалам, счёт по классам. Всё это суммы, в которых не меньше пяти зданий; меньший счёт скрипты не печатают. Слои зданий и участков обоих муниципалитетов остаются в рабочих папках. Файлы кадастра никуда не передаются.

## Это интересно

Числа длины для Lena, 202,5 км у BTN и 205,1 км у OpenStreetMap, записаны в самой регистрации исследования. Их дал пробный запуск раннего черновика 29 ноября 2026 года, сделанный до регистрации, и в ней об этом сказано прямо [2]. Сегодня те же два числа получились заново, другим кодом, а для OpenStreetMap ещё и из выгрузки, скачанной позже. Это не доказательство, что они верны: источники те же. Но это хороший признак того, что работа повторяется.

## Секреты программиста

**Всё, что зависит от места, — в начале файла.** Сегодня это позволило перенести семь скриптов на новый муниципалитет, поменяв три строки. Если бы код `33033` был разбросан по телу скриптов, мы бы искали его весь вечер и что-нибудь пропустили.

**Сравнивать можно только то, что отличается одним.** В скрипте жилищ по картам проверка следит, чтобы здания во всех четырёх запусках были одни и те же. Тогда разница в ответе — это разница карт, и ничего больше.

**Один запуск — значит один.** Когда результат должен что-то доказывать, его не «пробуют заранее». Сначала замораживают код и публикуют метку, потом открывают данные, потом запускают. В таком порядке любой исход честен.

## Новые термины

| Термин | Что значит |
|---|---|
| переносимость, portability | инструмент работает на другом месте без правок кода |
| согласие карт, agreement of the maps | доля длины линий одной карты, рядом с которой есть линия другой |
| допуск, tolerance | расстояние, в пределах которого две линии считаются одной |
| медиана, median | значение, меньше которого половина чисел списка |
| разведочный расчёт, exploratory analysis | расчёт, который сообщают, но по которому не делают главный вывод |
| магистральная линия, transmission line | линия высокого напряжения, которая передаёт энергию на большие расстояния |
| распределительная линия, distribution line | линия, которая разводит энергию от подстанции к домам |

## Возможные ошибки

Сегодня у нас ошибок не было. Ниже — сообщения проверок входа из скриптов, которые появятся, если пропустить один из шагов.

| Что видим | Почему | Что делать |
|---|---|---|
| `ValueError: no file .../A.ES.SDGC.BU.33033.zip: download the cadastre buildings and put the ZIP into the folder data` | в скрипте зданий остался код Lena | поменять `municipality_code` на код своего муниципалитета |
| `ValueError: no parishes for concejo = 'Cabrales': check the name, in capital letters` | название написано не заглавными буквами | `"CABRALES"`, как пишет его служба |
| `ValueError: the project has no layer zone_1km: run the zones script first` | скрипты запущены не по порядку | запускать в порядке кирпичика 2 |
| `ValueError: no buildings.gpkg in output/lena_checks: run the plugin first, or correct RUN_FOLDER` | в скрипте времени осталось имя папки другого проекта | поставить в `RUN_FOLDER` имя папки своего запуска |

## Проверьте на своих данных

- **Что нужно проекту для двух скриптов исследования.** Слой `boundary` с одним многоугольником границы. Слои линий с именами из словарей `LAYER_NAMES` и `RUNS`. Слой `residential_buildings`: многоугольники жилых зданий с числовым полем жилищ, имя поля стоит в `DWELLINGS_FIELD`. Все слои в одной системе координат в метрах; её код стоит в `TARGET_CRS`. Плагин LineReach установлен, папка инструмента лежит рядом с папкой проекта.
- **Свой муниципалитет Asturias.** Код INE в двух скриптах подготовки, название заглавными буквами в третьем, свой файл кадастра. Больше ничего.
- **Карт две, а не три.** Так будет в другом регионе Испании, где карты IDEAS нет. Уберите `"IDEAS": "lines_ideas"` из `LAYER_NAMES` и запуск `"IDEAS"` из `RUNS`. Список нужных слоёв оба скрипта берут из этих словарей. Границу и приходы возьмите из своего источника и дайте слоям те же имена.
- **Вторая карта не BTN.** Так будет в другой стране: OpenStreetMap и своя национальная или региональная карта. Главная таблица согласия считается для любых двух слоёв линий. Блок по классам напряжения написан под поле `tensi_0710` базы BTN и тег `voltage` OpenStreetMap: для другой карты его убирают или переписывают функцию `voltage_code`. Этого варианта мы не запускали.
- **Карта одна.** Согласие измерить не с чем. Это тоже результат, и его называют прямо: число жилищ посчитано по одной карте, и проверить его нечем.
- **Служба пожарных частей.** В `SERVICE` ставится та, что отвечает за ваш муниципалитет.
- **Допуски.** 5 и 10 м связаны с точностью BTN. Для карты с другой точностью возьмите её наибольшую заявленную ошибку и удвоенную.

## Три вопроса

1. Почему данные Cabrales мы открыли только после того, как поставили метку версии?

:::{dropdown} Ответ
Чтобы запуск на Cabrales был проверкой, а не подгонкой. Если бы мы видели данные Cabrales, пока писали и настраивали инструмент, мы могли бы, даже не замечая, приспособить его к ним. Метка с датой показывает, что код был закончен раньше.
:::

2. Строка `BTN to OSM` в Cabrales — 96,4 %, а строка `OSM to BTN` — 84,8 %. Что это значит?

:::{dropdown} Ответ
Почти у всех линий BTN есть рядом линия OpenStreetMap, а у линий OpenStreetMap линия BTN есть рядом не всегда. OpenStreetMap знает в Cabrales линии, которых нет в BTN.
:::

3. Почему в Cabrales в самых срочных классах сотни зданий, а в Lena четыре десятка, хотя домов у линий там примерно поровну?

:::{dropdown} Ответ
Класс срочности зависит от двух вещей: расстояния до линии и времени доезда. Расстояния похожи, а время в Cabrales вдвое больше: медиана 25–27 минут против 11–14.
:::

## Три задания

1. По таблице Cabrales из скрипта жилищ по картам посчитайте, какую долю жилищ, найденных по двум картам вместе, находит одна BTN.

:::{dropdown} Ответ
```python
round(100 * 147 / 261, 1)
```

```
56.3
```

Чуть больше половины.
:::

2. В словаре `RUNS` скрипта жилищ по картам четыре запуска. Допишите пятый, со всеми тремя картами сразу. Какой строкой?

:::{dropdown} Ответ
`"ALL": ["lines_btn", "lines_osm", "lines_ideas"]`. Больше ничего менять не нужно: цикл пройдёт по пяти запускам, а разница по-прежнему считается от `BTN+OSM`.
:::

3. Напишите в консоли выражение, которое по списку минут `[26.7, 52.9, 11.1, 20.9]` даёт медиану. Почему она не равна ни одному числу списка?

:::{dropdown} Ответ
```python
round(statistics.median([26.7, 52.9, 11.1, 20.9]), 1)
```

```
23.8
```

В списке чётное число значений, поэтому медиана — среднее двух средних: 20,9 и 26,7. Перед этим в консоли нужно выполнить `import statistics`.
:::

## Источники

1. LineReach: правила проверки `CHECKS.md`, журнал изменений `CHANGELOG.md`, план версий `docs/ROADMAP.md`, реестр данных `docs/DATA.md`, допущения `docs/ASSUMPTIONS.md` (A3). <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, регистрация на OSF: «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», разделы 1–4 (задача, что уже известно и чего не хватает), 5 (вопросы), 8.3 и 8.4 (метод), 10 (что было известно заранее), 12 (порядок работы), 13 (разведочные расчёты). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. Dirección General del Catastro, служба скачивания INSPIRE, список файлов офиса 33. <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> (открыто и скачано 29.12.2026).
4. Запуски и расчёты урока: QGIS 4.4.0, Python 3.12.11, LineReach 0.4.1, 29.12.2026; данные: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026; Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003).
