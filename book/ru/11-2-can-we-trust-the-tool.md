---
title: "Можно ли инструменту верить"
---

## Где мы остановились

У инструмента LineReach версия 0.4: плагин ставится из ZIP-файла, и один запуск алгоритма **All results for one municipality** даёт все шесть результатов задания. Тесты ядра запускаются сами после каждой отправки истории на GitHub.

До первого расчёта мы записали в правилах проверки инструмента, файле `CHECKS.md`, шесть проверок [1]. Четыре из них проверяют расчёт на Lena, и сегодня мы доводим их до конца. После этого код расчёта замораживается: на нём ставится метка версии, и дальше он не меняется.

Файлы урока. Новых имён три:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena/data/59525.csv` | **таблица переписи** | новый файл: жилища по муниципалитетам Испании, перепись INE 2021 года |
| `linereach_lena/scripts/11_02_checks.py` | **скрипт трёх проверок** | новый скрипт: жилища, время и расстояния по классу напряжения |
| `linereach_lena/scripts/11_02_robustness.py` | **скрипт устойчивости** | новый скрипт: четыре запуска с изменёнными настройками |

Файлы, которые сегодня правим:

| Файл | Что в нём меняется | Где в уроке |
|---|---|---|
| модуль общего алгоритма `linereach/linereach_municipality.py` | одна проверка входа | кирпичик 1 |
| файл описания плагина `linereach/metadata.txt` | номер версии | кирпичик 1 |
| правила проверки `linereach/CHECKS.md` | одна запись | кирпичик 4 |
| настройки проверок `linereach/config/checks.csv` | четыре строки | кирпичик 4 |
| реестр данных `linereach/docs/DATA.md` | перепись INE и одна ячейка | кирпичик 6 |
| задание `linereach/docs/SPEC.md` | две ячейки таблицы результатов | кирпичик 6 |
| журнал изменений `linereach/CHANGELOG.md` | новый раздел | кирпичик 6 |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. По плану версий следующая версия, 0.9, — это проверки: каждая проверка из `CHECKS.md` выполнена и описана, в том числе запуск на втором муниципалитете, Cabrales, без единой правки кода [1].

Отсюда порядок, который мы записали ещё в плане исследования [2]: инструмент строится и настраивается только на Lena; разработка кончается версией с меткой; и только эта версия запускается на Cabrales. Сегодня мы доходим до метки.

## Подготовка

**QGIS 4.4** открыт с проектом `linereach_lena.qgz`, открыта консоль Python.

**VS Code** открыт с папкой инструмента `linereach`, терминал — в этой папке, папка чистая:

```
git status
```

В ответе `nothing to commit, working tree clean`.

**В папке проекта есть** `output/travel_time_check.csv` (30 пар «пожарная часть — здание» с временем от openrouteservice) и слой `check_sample` (100 зданий проверки расстояний с измеренным по ортофото расстоянием).

## Что мы хотим узнать

Можно ли верить числам инструмента на Lena — и что изменится в ответе, если наши собственные выборы были бы немного другими.

Шесть проверок и их состояние:

| Проверка | Что сравниваем | Состояние |
|---|---|---|
| Distances, расстояния | 100 зданий на ортофото | сделана; сегодня добавляем разбивку по классу напряжения |
| Totals, суммы | жилища по приходам и по зданиям | сделана |
| Dwellings, жилища | кадастр и перепись INE | **сегодня** |
| Travel time, время | маршруты вручную и openrouteservice | сделана; сегодня повторяем на версии, которую замораживаем |
| Robustness, устойчивость | другие границы интервалов и другие скорости | **сегодня** |
| Portability, переносимость | Cabrales без правок кода | после метки |

Картина урока:

```
   the tool, version 0.4.1  ----->  one run on Lena (output/lena_checks)
                                        |
        +-------------------+-----------+-----------+----------------------+
        v                   v                       v                      v
   dwellings           travel time            distances by           robustness:
   cadastre vs INE     the same 30 pairs      voltage class          4 more runs, one
                                                                     settings file changed
        |                   |                       |                      |
        +-------------------+-----------+-----------+----------------------+
                                        v
                         results written down  ->  git tag v0.4.1
```

Схема читается сверху вниз. Мы делаем одну маленькую правку в инструменте, запускаем его на Lena, на результатах этого запуска выполняем проверки, записываем итог и ставим метку.

Шесть кирпичиков:

1. **Проверка на входе и версия 0.4.1.**
2. **Запуск версии, которую замораживаем.**
3. **Три проверки одним скриптом.**
4. **Устойчивость: сначала правило.**
5. **Устойчивость: четыре запуска.**
6. **Документы и метка версии.**

Проверка урока: число жилищ из скрипта совпадает с суммой, посчитанной в консоли, и со строкой в таблице переписи; после скрипта устойчивости настройки плагина те же, что в папке инструмента.

## Данные урока

Новый источник один: перепись населения и жилищ 2021 года Национального института статистики Испании, INE. Таблица «Total viviendas familiares convencionales por tipo de vivienda» из раздела результатов по муниципалитетам даёт для каждого муниципалитета Испании три числа: все обычные семейные жилища, из них основные и неосновные [3]. Данные переписи относятся к 1 января 2021 года.

Условия использования мы читаем до скачивания. В правовом уведомлении сайта INE, раздел «Reutilización de la información contenida en este sitio web», сказано: статистическая информация INE распространяется по лицензии CC BY 4.0; у подписи две формулы: одна для таблицы как она есть, другая для обработанных данных [4]. Мы данные обрабатываем, поэтому наша подпись — «Elaboración propia con datos extraídos del sitio web del INE: www.ine.es».

Скачиваем через браузер. В адресную строку вставляем адрес файла:

```
https://www.ine.es/jaxi/files/tpx/es/csv_bdsc/59525.csv?nocab=1
```

Файл сохраняем под именем `59525.csv` в папку `linereach_lena/data`. Размер файла у нас 1 356 480 байт (скачан 29.12.2026). Внутри обычный текст: значения разделены точкой с запятой, в числах точка отделяет тысячи.

Остальные данные те же, что были: здания кадастра (выпуск 21.08.2026), линии BTN (выпуск 26.06.2026) и OpenStreetMap (данные до 13.12.2026), дороги OpenStreetMap, наша таблица пожарных частей.

## Кирпичик 1. Проверка на входе и версия 0.4.1

У общего алгоритма есть слабое место. Два растра сетки он пишет алгоритмом `gdal:rasterize`, а этот алгоритм приносит в QGIS плагин **Processing**. Если плагин Processing выключен, запуск успевает записать три слоя и только потом останавливается с ошибкой `Algorithm gdal:rasterize not found`. Хороший инструмент проверяет вход до расчёта и говорит, что исправить.

Спросить QGIS, есть ли у него алгоритм, можно одной строкой. В консоли:

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is not None
```

```
True
```

`QgsApplication.processingRegistry()` — это список всех алгоритмов Processing, которые сейчас знает QGIS. Его метод `algorithmById` получает имя алгоритма и отдаёт сам алгоритм, а если такого нет — `None`. У нас плагин Processing включён, поэтому ответ `True`.

**Правка: модуль общего алгоритма.** Откроем `linereach/linereach_municipality.py`. Правок две.

**Первая: имя в списке импорта.**

*Зачем.* Модуль пока не знает имени `QgsApplication`.

*Где.* Начало файла, список `from qgis.core import (`.

Было:

```python
from qgis.core import (
    Qgis,
    QgsProcessingAlgorithm,
```

Стало:

```python
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsProcessingAlgorithm,
```

*Что изменилось.* Одна новая строка, `    QgsApplication,`, с четырьмя пробелами в начале, как у соседних.

**Вторая: сама проверка.**

*Зачем.* Остановиться до расчёта и сказать, что включить.

*Где.* Метод `processAlgorithm`, шаг `# Check the input`, перед первой проверкой.

Было:

```python
        # Check the input
        if crs.isGeographic():
```

Стало:

```python
        # Check the input
        if QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is None:
            raise QgsProcessingException("the algorithm gdal:rasterize is missing: switch on the plugin Processing "
                                         "(Plugins > Manage and Install Plugins > Installed) and run again")
        if crs.isGeographic():
```

*Что изменилось.* Три новые строки между комментарием и прежней проверкой. Отступ у `if` — восемь пробелов, у `raise` — двенадцать. Сообщение длинное и записано двумя кусками в кавычках подряд: Python склеивает такие куски в одну строку.

**Правка: файл описания плагина.** Откроем `linereach/metadata.txt`.

*Зачем.* Код изменился, значит, у него должен быть свой номер. Расчёт не менялся, добавилась одна проверка входа, поэтому меняется третье число: 0.4.1. Этот номер попадёт в каждый отчёт о запуске.

Было:

```ini
version=0.4
```

Стало:

```ini
version=0.4.1
```

Сохраним оба файла. Тесты ядра, в терминале VS Code:

```
python3 -m unittest discover -s tests
```

Последняя строка ответа:

```
OK
```

Записываем в историю, отправляем и собираем архив плагина. Прежний `linereach.zip` перед этим переносим в `output/archive`, добавив к имени дату.

```
git add linereach_municipality.py metadata.txt
git commit -m "The run stops at its start when gdal:rasterize is missing; version 0.4.1"
git push
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

В QGIS: **Plugins → Manage and Install Plugins → Install from ZIP**, выбираем новый `linereach.zip`. В консоли:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.1'
```

Сработает ли новая проверка, посмотрим в конце следующего кирпичика: для запуска алгоритма нужны все его входы, а мы их как раз там готовим.

**Коротко:** проверка входа стоит до расчёта; версия инструмента 0.4.1.

## Кирпичик 2. Запуск версии, которую замораживаем

Все сегодняшние проверки опираются на один запуск этой версии. В консоли QGIS готовим то же, что нужно общему алгоритму: проект, слои, дороги и пожарные части.

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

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
folder = home / "output" / "lena_checks"
```

Запуск. После **Enter** QGIS замрёт примерно на минуту:

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13", "FOLDER": str(folder)})
```

Четыре строки отчёта о запуске:

```python
[line for line in (home / "output" / "lena_checks" / "run_report.txt").read_text(encoding="utf-8").split("\n") if line.startswith(("tool:", "result: buildings", "result: urgency", "result: line sections"))]
```

```
['tool: LineReach 0.4.1, algorithm linereach:municipality', 'result: buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'result: urgency: class 1: not shown, class 2: not shown, class 3: 184 buildings, 284 dwellings, class 4: 504 buildings, 584 dwellings, class 5: 3456 buildings, 7287 dwellings', 'result: line sections: 1011 of at most 500 m, 219 with buildings near them; buildings near a line: 1573']
```

Отчёт подписан версией 0.4.1, а числа те же, что давала версия 0.4: 4183 здания, по интервалам 53, 175, 395, 950 и 2610. Так и должно быть: расчёт мы не трогали.

Но четыре строки — это не весь отчёт. Сравним его целиком с отчётом прошлого запуска. Он лежит в папке `output/lena_0_4` с того дня, когда мы впервые получили все шесть результатов одним запуском плагина.

```python
old = (home / "output" / "lena_0_4" / "run_report.txt").read_text(encoding="utf-8").split("\n")
```

```python
new = (home / "output" / "lena_checks" / "run_report.txt").read_text(encoding="utf-8").split("\n")
```

```python
len(old), len(new)
```

```
(28, 28)
```

Строк поровну. Теперь пары строк, которые различаются: `zip` берёт по одной строке из каждого отчёта, и мы оставляем пару, только если строки не равны.

```python
[(a, b) for a, b in zip(old, new) if a != b]
```

```
[('tool: LineReach 0.4.dev0, algorithm linereach:municipality', 'tool: LineReach 0.4.1, algorithm linereach:municipality'), ('run: 2026-12-29T01:22:23+01:00', 'run: 2026-12-29T16:16:36+01:00')]
```

Различаются всего две строки: версия и время запуска. Прошлый запуск подписан `0.4.dev0`: номер 0.4 мы объявили уже после него. Всё остальное совпало до знака: входные файлы с их контрольными суммами, настройки, числа зданий, классы, участки, сетка, таблица, полнота карт. У вас время запуска будет своим.

**Проверяем остановку.** Теперь посмотрим, как работает новая проверка входа. Для этого у QGIS не должно быть алгоритма `gdal:rasterize`. Уберём из списка алгоритмов всю группу GDAL: именно её не хватает, когда плагин Processing выключен.

```python
QgsApplication.processingRegistry().removeProvider("gdal")
```

```
True
```

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is None
```

```
True
```

Алгоритма больше нет. Запускаем общий алгоритм в новую папку:

```python
stop_folder = home / "output" / "lena_stop"
```

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Lena (INE 33033); stop without gdal:rasterize", "FOLDER": str(stop_folder)})
```

На этот раз QGIS отвечает сразу. Ответ — несколько строк о том, через какие файлы QGIS шла ошибка, и последняя строка, наша:

```
_core.QgsProcessingException: the algorithm gdal:rasterize is missing: switch on the plugin Processing (Plugins > Manage and Install Plugins > Installed) and run again
```

```python
stop_folder.exists()
```

```
False
```

Алгоритм остановился до расчёта, сказал, что включить, и ничего не записал: папки нет.

Вернём алгоритмы GDAL. Закроем QGIS и откроем проект `linereach_lena.qgz` снова: при запуске QGIS плагин Processing добавляет их заново. В консоли:

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is not None
```

```
True
```

Консоль после перезапуска пустая. Два имени, которые понадобятся дальше, задаём заново:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

**Коротко:** в папке `output/lena_checks` лежит запуск версии 0.4.1, и его отчёт отличается от прошлого только версией и временем; без алгоритма `gdal:rasterize` запуск останавливается сразу и ничего не пишет.

## Кирпичик 3. Три проверки одним скриптом

У трёх проверок правило уже записано в `CHECKS.md`, пороги лежат в `config/checks.csv`. Нам остаётся посчитать. Создадим в папке `linereach_lena/scripts` файл `11_02_checks.py`. Разберём его по частям; запуск один, в конце.

**Часть первая: данные и вход.**

```python
# Three checks of CHECKS.md on the run of the version we are about to freeze (folder output/lena_checks):
# dwellings against the census of INE, travel time on the 30 pairs of the travel-time check,
# and the distance check by the voltage class of the nearest BTN line.
# Only totals are printed; nothing about single buildings.
# Data: INE, Censos de Población y Viviendas 2021 (Elaboración propia con datos extraídos del sitio web del INE: www.ine.es);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

INE_CODE = "33033"                               # Lena

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
run_folder = project_folder / "output" / "lena_checks"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {(row["check"], row["parameter"]): float(row["value"]) for row in csv.DictReader(f)}

# Check the input
layers = {}
for name in ["residential_buildings", "check_sample", "buildings_bands", "lines_btn"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
run_buildings = QgsVectorLayer(str(run_folder / "buildings.gpkg"), "run_buildings", "ogr")
if not run_buildings.isValid():
    raise ValueError(f"no buildings.gpkg in {run_folder}: run the plugin first")
```

Новое здесь одно. Настройки проверок мы читаем в словарь, у которого ключ — пара «проверка, параметр»: `settings[("dwellings", "max_difference")]` даёт порог проверки жилищ, 10. Результаты запуска скрипт берёт не из проекта, а прямо из файла `output/lena_checks/buildings.gpkg`: `QgsVectorLayer` открывает его как слой, в проект слой не добавляется.

**Часть вторая: жилища.**

Вопрос к данным: столько ли жилищ в зданиях кадастра, сколько насчитала перепись? Наивный ответ — «конечно, столько же, это одни и те же дома». Но это два разных подсчёта. Кадастр записывает жилища для налогов, и у нас его выпуск от августа 2026 года. Перепись считает жилища на 1 января 2021 года и по своим определениям. Мы к тому же берём из кадастра только жилые здания. Поэтому точного совпадения ждать нельзя, и правило говорит о другом: расхождение больше 10 % должно быть объяснено.

```python
# --- Dwellings: the cadastre against the census
ine_dwellings = None
with open(project_folder / "data" / "59525.csv", newline="", encoding="utf-8-sig") as f:
    for row in csv.reader(f, delimiter=";"):
        if row[1].startswith(INE_CODE + " ") and row[2] == "Total":
            ine_dwellings = int(row[3].replace(".", ""))
if ine_dwellings is None:
    raise ValueError(f"the table of INE has no row for {INE_CODE}")
cadastre_dwellings = sum(b["numberOfDwellings"] or 0 for b in layers["residential_buildings"].getFeatures())
difference = 100 * (cadastre_dwellings - ine_dwellings) / ine_dwellings
limit = settings[("dwellings", "max_difference")]
print(f"dwellings: cadastre {cadastre_dwellings}, INE 2021 {ine_dwellings}, difference {difference:+.1f} %")
print(f"threshold: {limit:.0f} %; the check {'passed' if abs(difference) <= limit else 'failed unless the difference is explained'}")
```

Таблицу переписи читаем построчно. В строке четыре ячейки: `Total Nacional`, код и название муниципалитета, вид жилища, число. Нужная строка начинается с кода `33033` и пробела и имеет вид `Total`. Число записано как `8.156`: точку, которая отделяет тысячи, убираем и превращаем текст в целое. Файл открыт с кодировкой `utf-8-sig`: в начале файла INE стоит невидимый знак, которым программы помечают кодировку, и `utf-8-sig` его пропускает.

**Часть третья: время.**

Проверку времени мы сделали, когда впервые посчитали время доезда до каждого здания Lena. Тогда мы вытянули жребием 30 пар «пожарная часть — здание», для каждой запросили время у независимой службы маршрутов openrouteservice и сохранили ответы в `output/travel_time_check.csv`. Правило этой проверки и её итог записаны в `CHECKS.md`, записи от 26 декабря 2026 года [1]. После неё мы дважды поправили расчёт времени: пешеходным улицам дали скорость 10 км/ч и стали присоединять здание к ближайшему узлу дорог, до которого доезжает пожарная часть. Поэтому сравнение повторяем на версии, которую замораживаем. Новых запросов к службе не делаем: пары те же, время службы лежит в `output/travel_time_check.csv`, а своё время берём из сегодняшнего запуска.

```python
# --- Travel time: the 30 pairs of the check, with the times of this run
minutes_of = {b["localId"]: (b["minutes_day"], b["station_day"]) for b in run_buildings.getFeatures()}
ratios = []
no_route = other_station = changed = 0
with open(project_folder / "output" / "travel_time_check.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        minutes, station = minutes_of[row["localId"]]
        if station != row["station"]:
            other_station += 1
        if abs(minutes - float(row["tool_min"])) > 0.005:
            changed += 1
        if row["ors_min"] == "":
            no_route += 1
        else:
            ratios.append(minutes / float(row["ors_min"]))
max_ratio = settings[("travel_time", "max_ratio")]
outside = sum(1 for ratio in ratios if ratio > max_ratio or ratio < 1 / max_ratio)
print(f"travel time: {len(ratios)} pairs with a route, {no_route} without; another station: {other_station}; time changed: {changed}")
print(f"ratio tool / openrouteservice: minimum {min(ratios):.3f}, median {statistics.median(ratios):.3f}, maximum {max(ratios):.3f}")
print(f"outside 1/{max_ratio:.0f} to {max_ratio:.0f}: {outside}; the check {'not failed' if outside == 0 else 'failed'}")
```

Скрипт считает три вещи, которые могли бы тихо испортить сравнение: у скольких пар инструмент теперь выбрал другую пожарную часть, у скольких изменилось время и сколько пар остались без маршрута службы. Правило провала прежнее: хотя бы одно отношение больше 10 или меньше 1/10.

**Часть четвёртая: расстояния по классу напряжения.**

Проверку расстояний мы сделали, когда у инструмента появились первые расстояния и интервалы. Тогда мы вытянули жребием 100 жилых зданий, по 20 из каждого интервала, измерили для каждого расстояние до линии по ортофото и записали его в слой `check_sample`. Правило, ход проверки и способ сравнения записаны в `CHECKS.md`, записи от 22 и 23 декабря 2026 года [1]. Сравнивали мы двумя способами: главный — с расстоянием до ближайшей линии BTN, второй — с интервалом, который посчитал инструмент. Правило сравнения требует назвать оба итога ещё и по классу напряжения ближайшей линии BTN. Класс записан у каждой линии BTN в поле `tensi_0710`: `01` — ниже 100 кВ, `02` — от 100 до 150 кВ, `03` — 220 кВ, `04` — 400 кВ; так же эти коды разбирает функция `voltage_class` нашего ядра.

```python
# --- Distances: both comparisons by the voltage class of the nearest BTN line
index = QgsSpatialIndex(layers["lines_btn"].getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
class_of_line = {line.id(): line["tensi_0710"] for line in layers["lines_btn"].getFeatures()}
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures()}
table = {}                                       # voltage class -> [buildings, confirmed against BTN, confirmed against the tool]
for building in layers["check_sample"].getFeatures():
    geometry = building.geometry()
    nearest = min(index.nearestNeighbor(geometry, 5), key=lambda line_id: index.geometry(line_id).distance(geometry))
    btn_band = core.band_for_distance(index.geometry(nearest).distance(geometry), bands)
    seen = building["seen_distance_m"]
    seen_band = None if seen is None else core.band_for_distance(seen, bands)
    row = table.setdefault(class_of_line[nearest], [0, 0, 0])
    row[0] += 1
    row[1] += int(seen_band is not None and seen_band == btn_band)
    row[2] += int(seen_band is not None and seen_band == tool_band[building["localId"]])

# Check the result
if sum(row[0] for row in table.values()) != 100:
    raise ValueError("the classes do not add up to the 100 buildings of the sample")
print("distances by BTN voltage class: class, buildings, confirmed against BTN, confirmed against the tool")
for voltage_class in sorted(table):
    print(f"  {voltage_class}  {table[voltage_class][0]:3}  {table[voltage_class][1]:3}  {table[voltage_class][2]:3}")
print(f"  all {sum(row[0] for row in table.values()):3}  {sum(row[1] for row in table.values()):3}  {sum(row[2] for row in table.values()):3}")
```

Для каждого здания выборки находим ближайшую линию BTN: пространственный индекс даёт пять кандидатов, из них берём ту, до которой расстояние меньше. В словаре `table` у каждого класса три счётчика: сколько зданий, сколько подтверждено в главном сравнении, сколько во втором. `int(...)` превращает `True` в 1 и `False` в 0, поэтому счётчик растёт только на подтверждённом здании.

Сохраним файл. В редакторе консоли QGIS откроем `11_02_checks.py` и нажмём **Run Script**. Ответ:

```
dwellings: cadastre 8196, INE 2021 8156, difference +0.5 %
threshold: 10 %; the check passed
travel time: 29 pairs with a route, 1 without; another station: 0; time changed: 1
ratio tool / openrouteservice: minimum 0.528, median 0.715, maximum 1.011
outside 1/10 to 10: 0; the check not failed
distances by BTN voltage class: class, buildings, confirmed against BTN, confirmed against the tool
  01   76   59   62
  02    2    1    1
  03    3    3    3
  04   19    7    8
  all 100   70   74
```

Читаем по порядку.

**Жилища.** 8196 в жилых зданиях кадастра против 8156 в переписи, разница +0,5 % при пороге 10 %. Проверка пройдена. Сорок жилищ разницы при пяти с лишним годах между двумя подсчётами объяснять не приходится.

**Время.** Части те же, время изменилось у одной пары, отношения те же, что были: от 0,528 до 1,011, медиана 0,715. Наше время короче времени службы почти везде, как и положено нижней границе. Проверка не провалена.

**Расстояния по классам.** Итоговая строка повторяет известное: 70 и 74 из 100 при пороге 90, проверка расстояний не пройдена, и причина этого в картах линий, а не в расчёте. Разбивка добавляет одно наблюдение. У линий ниже 100 кВ подтверждено 59 из 76 зданий, а у линий 400 кВ — 7 из 19. В классах 100–150 кВ и 220 кВ зданий два и три: по таким числам ничего сказать нельзя, и мы так и пишем.

**Коротко:** жилища — пройдена, время — не провалена, расстояния по классам названы.

## Кирпичик 4. Устойчивость: сначала правило

В инструменте много наших собственных выборов: границы интервалов расстояния 10, 25, 50 и 100 м, скорости на дорогах, таблица срочности. Проверка устойчивости спрашивает: если бы мы выбрали чуть иначе, остался бы ответ тем же? В `CHECKS.md` она записана так: пересчёт с другими границами и другими скоростями; провал — список самых срочных участков линий меняется полностью. Порог тоже есть: из 20 первых участков должно остаться не меньше 10.

Но в правиле не сказано, какие именно «другие» границы и скорости мы берём и в каком порядке стоят участки. Если решать это после пересчёта, легко, даже не заметив, выбрать тот вариант, при котором результат выглядит лучше. Поэтому сначала записываем правило и отправляем его на GitHub, и только потом считаем.

Что нужно решить:

1. **Порядок участков.** Сначала класс срочности, 1 — самый срочный. При равном классе — где больше жилищ рядом. При равных жилищах — где дольше ехать.
2. **Что меняем.** Четыре запуска, в каждом меняется один файл настроек: все границы интервалов умножены на 0,8 (8, 20, 40 и 80 м) и на 1,2 (12, 30, 60 и 120 м); все скорости умножены на 0,8 и на 1,2. Таблица срочности не меняется.
3. **Что считаем.** Для каждого запуска — сколько из 20 первых участков исходного запуска снова оказались среди первых 20.
4. **Что публикуем.** Только четыре числа. Сам список участков не публикуется: исследование не составляет списка слабых мест сети [2].

Множители 0,8 и 1,2 — наш выбор, и в файле настроек так и будет написано.

**Правка: настройки проверок.** Откроем `linereach/config/checks.csv`.

*Где.* Конец файла, после строки `travel_time,seed,...`. Добавляем четыре строки; после последней — пустая строка, как и была.

```csv
robustness,band_factor_low,0.8,times,our choice: every boundary of the distance bands a fifth nearer
robustness,band_factor_high,1.2,times,our choice: every boundary of the distance bands a fifth farther
robustness,speed_factor_low,0.8,times,our choice: every road speed a fifth lower
robustness,speed_factor_high,1.2,times,our choice: every road speed a fifth higher
```

**Правка: правила проверки.** Откроем `linereach/CHECKS.md`.

*Где.* Конец файла, после последней записи раздела `## Changes to these rules`. Добавляем одну запись, одной строкой:

```markdown
- **29 December 2026.** Robustness: how the recalculation is done, fixed and published before it. The line sections with buildings near them are put in order: by urgency class, the most urgent first; within a class by the number of dwellings near the section, the largest first; then by the longest travel time, the longest first; sections still equal are ordered by the name of their line source and their number. The first 20 are the top-priority sections (`config/checks.csv`, `top_sections`). The run on the municipality is then made four more times, each time with one settings file changed and everything else as it is: every boundary of the distance bands multiplied by 0.8 (8, 20, 40 and 80 m) and by 1.2 (12, 30, 60 and 120 m); every speed of `config/road_speeds.csv` multiplied by 0.8 and by 1.2 (the `maxspeed` values carried by the roads stay as they are). The urgency matrix does not change. For each of the four runs we count how many of the 20 top-priority sections of the unchanged run are again among the first 20. Failure, with the threshold fixed on 16 December 2026: fewer than 10 in any of the four runs. The four counts are reported; the list of sections is not published (registered plan, section 15). The factors 0.8 and 1.2 are our choice (`config/checks.csv`). The recalculation is made on Lena, the exploratory municipality.
```

Сохраним оба файла, запишем и отправим:

```
git add CHECKS.md config/checks.csv
git commit -m "Check of robustness: the recalculation fixed before it is made"
git push
```

Теперь у правила есть дата на GitHub, и она раньше пересчёта.

**Коротко:** порядок участков, четыре запуска и то, что считается, записаны и отправлены до расчёта.

## Кирпичик 5. Устойчивость: четыре запуска

Как запустить инструмент с другими настройками? Настройки инструмент читает из папки `config`, которая лежит рядом с его кодом. У установленного плагина это папка внутри профиля QGIS. Значит, скрипт делает так: записывает туда изменённый файл, запускает общий алгоритм, возвращает файл на место. И так четыре раза.

Тут есть опасность. Если запуск упадёт посередине, в папке плагина останется изменённый файл, и все следующие расчёты пойдут с чужими границами, а мы об этом не узнаем. Для таких случаев в Python есть слово `finally`. Блок `finally` после `try` выполняется всегда: и когда всё прошло, и когда внутри `try` случилась ошибка [6]. В него мы и положим возврат настроек.

Создадим `linereach_lena/scripts/11_02_robustness.py`.

**Часть первая: данные и вход.**

```python
# The check "Robustness" of CHECKS.md: the run on the municipality with one settings file changed at a time.
# For each of the four runs: how many of the 20 top-priority line sections of the unchanged run (output/lena_checks)
# are again among the first 20. Only the four counts are printed; the list of sections is not shown.
# The settings are changed in the folder of the installed plugin and put back at the end, whatever happens.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Dirección General del Catastro, INSPIRE Buildings; fire stations: our table (data/fire_stations.csv).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open. Four runs: several minutes.

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach                                 # the installed plugin: we need the folder it was installed to

SETTINGS = ["distance_bands.csv", "road_speeds.csv", "urgency_matrix.csv"]

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
plugin_config = Path(linereach.__file__).parent / "config"
base_folder = project_folder / "output" / "lena_checks"
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: float(row["value"]) for row in csv.DictReader(f) if row["check"] == "robustness"}
top_sections = int(settings["top_sections"])
min_kept = int(settings["min_kept"])
layer_of = {name: project.mapLayersByName(name)[0]
            for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
roads = QgsVectorLayer(f"{project_folder / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
stations = QgsVectorLayer(f"{(project_folder / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326",
                          "fire_stations", "delimitedtext")
runs = [("bands_low", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_low"]),
        ("bands_high", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_high"]),
        ("speeds_low", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_low"]),
        ("speeds_high", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_high"])]

# Check the input
for name in SETTINGS:
    if (plugin_config / name).read_text(encoding="utf-8") != (tool_folder / "config" / name).read_text(encoding="utf-8"):
        raise ValueError(f"{name} of the installed plugin differs from the one in the tool folder")
if not (base_folder / "sections.gpkg").exists():
    raise ValueError(f"no sections.gpkg in {base_folder}: run the plugin first")
for label, name, columns, factor in runs:
    if (project_folder / "output" / "robustness" / label).exists():
        raise ValueError(f"output/robustness/{label} already exists: move it away first")
```

Строка `import linereach` берёт установленный плагин как обычный пакет Python: QGIS уже загрузил его, когда мы поставили плагин. `linereach.__file__` — путь к файлу `__init__.py` плагина, `.parent` — его папка, в ней лежит `config`. Список `runs` — четыре запуска: имя, файл настроек, столбцы, которые умножаем, и множитель из `checks.csv`.

На входе три проверки. Настройки установленного плагина должны совпадать с настройками в папке инструмента, иначе непонятно, от чего мы отсчитываем. Исходный запуск должен быть на месте. И папок четырёх запусков ещё не должно быть: общий алгоритм не пишет в папку, где уже лежат результаты.

**Часть вторая: две функции.**

```python
def first_sections(folder: Path) -> list:
    """The top-priority sections of a run, in the order of CHECKS.md: class, then dwellings, then travel time."""
    layer = QgsVectorLayer(str(folder / "sections.gpkg"), "sections", "ogr")
    rows = [(s["urgency"], -s["dwellings"], -(s["longest_min"] or 0), s["line_source"], s["section"])
            for s in layer.getFeatures() if s["buildings"] > 0]
    rows.sort()
    return [(row[3], row[4]) for row in rows[:top_sections]]


def write_scaled(name: str, columns: list, factor: float) -> None:
    """Writes to the plugin folder the settings file with the given columns multiplied by factor."""
    with open(tool_folder / "config" / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for column in columns:
            if row[column] != "":
                row[column] = f"{float(row[column]) * factor:g}"
    with open(plugin_config / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
```

`first_sections` открывает слой участков из папки запуска и оставляет участки, рядом с которыми есть здания. Каждый участок превращается в набор из пяти значений в том порядке, в каком мы хотим сортировать. Python сравнивает такие наборы слева направо: сначала класс срочности, при равном классе — второе значение, и так далее. Жилища и время записаны с минусом: сортировка идёт от меньшего к большему, а нам нужно, чтобы больше жилищ и дольше дорога стояли раньше. `s["longest_min"] or 0` ставит ноль там, где времени нет. Функция отдаёт первые 20 участков, каждый как пару «источник линии, номер участка».

`write_scaled` читает файл настроек из папки инструмента, умножает нужные столбцы и пишет результат в папку плагина. Пустую ячейку (у последнего интервала нет верхней границы) не трогает. Запись `f"{...:g}"` печатает число без лишних нулей: `8`, а не `8.0`.

**Часть третья: расчёт.**

```python
# Calculate
base = first_sections(base_folder)
kept = {}
try:
    for label, name, columns, factor in runs:
        write_scaled(name, columns, factor)
        folder = project_folder / "output" / "robustness" / label
        processing.run("linereach:municipality", {
            "BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"],
            "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]],
            "ROADS": roads, "STATIONS": stations, "SERVICE": "SEPA",
            "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830",
            "MARGIN": 20000, "SECTION": 500, "NOTE": f"Lena (INE 33033); robustness, {label}: {name} times {factor:g}",
            "FOLDER": str(folder)})
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
        changed = first_sections(folder)
        kept[label] = sum(1 for section in base if section in changed)
finally:
    for name in SETTINGS:
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
```

Внутри `try` цикл по четырём запускам: записать изменённый файл, запустить алгоритм в свою папку, вернуть файл, сосчитать, сколько исходных участков осталось среди первых. В `finally` все три файла настроек ещё раз копируются из папки инструмента в папку плагина. Если всё прошло, это ничего не меняет. Если запуск упал, это возвращает настройки.

**Часть четвёртая: итог.**

```python
# Check the result
if len(base) != top_sections:
    raise ValueError(f"the unchanged run has only {len(base)} sections with buildings")
for label, name, columns, factor in runs:
    print(f"{label:12} {name:20} times {factor:g}: {kept[label]:2} of {top_sections} stay among the first {top_sections}")
worst = min(kept.values())
print(f"smallest count: {worst}; threshold: at least {min_kept}; the check {'passed' if worst >= min_kept else 'failed'}")
```

Сохраним файл, откроем его в редакторе консоли и нажмём **Run Script**. Четыре запуска идут около пяти минут, QGIS в это время не отвечает. Ответ:

```
bands_low    distance_bands.csv   times 0.8: 16 of 20 stay among the first 20
bands_high   distance_bands.csv   times 1.2: 16 of 20 stay among the first 20
speeds_low   road_speeds.csv      times 0.8: 12 of 20 stay among the first 20
speeds_high  road_speeds.csv      times 1.2: 16 of 20 stay among the first 20
smallest count: 12; threshold: at least 10; the check passed
```

В трёх запусках из четырёх на месте остаются 16 участков из 20. В одном, с медленными скоростями, — 12. Наименьшее число 12, порог 10: проверка пройдена.

Почему медленные скорости меняют порядок сильнее всего, видно в отчётах о запуске:

```python
for label in ["bands_low", "bands_high", "speeds_low", "speeds_high"]:
    report = (home / "output" / "robustness" / label / "run_report.txt").read_text(encoding="utf-8").split("\n")
    print(label, [line[8:] for line in report if line.startswith(("result: buildings", "result: urgency"))])
```

После последней строки два раза **Enter**.

```
bands_low ['buildings: 4183; by band: {1: 47, 2: 114, 3: 275, 4: 771, 5: 2976}', 'urgency: class 1: not shown, class 2: not shown, class 3: 123 buildings, 220 dwellings, class 4: 341 buildings, 355 dwellings, class 5: 3690 buildings, 7590 dwellings']
bands_high ['buildings: 4183; by band: {1: 70, 2: 230, 3: 513, 4: 1062, 5: 2308}', 'urgency: class 1: not shown, class 2: not shown, class 3: 244 buildings, 345 dwellings, class 4: 631 buildings, 734 dwellings, class 5: 3252 buildings, 7059 dwellings']
speeds_low ['buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'urgency: class 1: 11 buildings, 12 dwellings, class 2: 87 buildings, 167 dwellings, class 3: 243 buildings, 289 dwellings, class 4: 621 buildings, 757 dwellings, class 5: 3221 buildings, 6971 dwellings']
speeds_high ['buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'urgency: class 2: 32 buildings, 33 dwellings, class 3: 149 buildings, 251 dwellings, class 4: 404 buildings, 485 dwellings, class 5: 3598 buildings, 7427 dwellings']
```

Когда меняются границы, меняется число зданий в интервалах (в первом 47 или 70 вместо 53), и порядок участков сдвигается умеренно. Когда меняются скорости, интервалы остаются прежними, зато меняется время. При скоростях на 20 % ниже время у многих зданий переходит через границы таблицы срочности, 10, 20 и 30 минут: в классе 1 оказывается 11 зданий, в классе 2 — 87, а в исходном запуске в двух этих классах вместе 39 зданий, и в одном из них меньше пяти. При скоростях на 20 % выше в классе 1 не остаётся ни одного здания. Первые места в порядке занимают другие участки.

Что из этого следует. Порядок участков чувствительнее к скорости, чем к границам интервалов. Наше время — нижняя граница: в шторм машина едет медленнее предела. Значит, тому, кто пользуется списком участков, стоит смотреть на него вместе с запуском на сниженных скоростях. Инструмент это позволяет: скорости лежат в файле настроек.

**Коротко:** 16, 16, 12 и 16 из 20; проверка устойчивости пройдена; слабее всего порядок держится при медленных скоростях.

## Проверяем результат вторым способом

**Жилища.** Сумму считаем в консоли сами, одной строкой, без скрипта:

```python
sum(b["numberOfDwellings"] or 0 for b in project.mapLayersByName("residential_buildings")[0].getFeatures())
```

```
8196
```

И смотрим на строки Lena в таблице переписи глазами:

```python
[line for line in (home / "data" / "59525.csv").read_text(encoding="utf-8-sig").split("\n") if "33033" in line]
```

```
['Total Nacional;33033 Lena;Total;8.156', 'Total Nacional;33033 Lena;Vivienda principal;4.862', 'Total Nacional;33033 Lena;Vivienda no principal;3.294']
```

8196 и 8156: скрипт взял те же числа. Заодно видно, что из 8156 жилищ переписи основных 4862, а неосновных, то есть пустых и вторых домов, 3294. Жилище — не то же самое, что живущая в нём семья.

**Настройки на месте.** После скрипта устойчивости сравниваем три файла установленного плагина с файлами в папке инструмента:

```python
import linereach
```

```python
tool_folder = home.parent / "linereach"
```

```python
[(Path(linereach.__file__).parent / "config" / name).read_text(encoding="utf-8") == (tool_folder / "config" / name).read_text(encoding="utf-8") for name in ["distance_bands.csv", "road_speeds.csv", "urgency_matrix.csv"]]
```

```
[True, True, True]
```

Все три файла вернулись.

## Кирпичик 6. Документы и метка версии

**Правка: реестр данных.** Откроем `linereach/docs/DATA.md`. Правок пять: новый источник D7 в четырёх местах файла и одна ячейка у D8.

*Зачем.* Перепись — новый источник, а реестр хранит о каждом источнике лицензию, подпись, условия и запись о скачивании. У D8, службы openrouteservice, в таблице до сих пор написано, что условия ещё предстоит прочитать, хотя мы прочитали их в день запросов.

**Первая.** *Где.* Первая строка под заголовком. Было: `Version 0.9, 2026-12-26.` Стало: `Version 0.10, 2026-12-29.` — вместо этой даты день правки.

**Вторая.** *Где.* Таблица `## Sources`, после строки `| D6 | Fire stations |`. Новая строка:

```markdown
| D7 | INE, Censos de Población y Viviendas 2021 | number of dwellings by municipality, the independent count for the check "Dwellings" | INE website, municipal results of the census | CC BY 4.0 |
```

**Третья.** *Где.* Та же таблица, строка `| D8 | openrouteservice, HeiGIT |`, последняя ячейка.

Было:

```markdown
terms of use and request limits to be read and recorded before the first request
```

Стало:

```markdown
terms of service of HeiGIT, read on 2026-12-26 (Conditions, D8); the travel times received: CC BY-SA 4.0
```

**Четвёртая.** *Где.* Раздел `## Attribution`, после строки `- D5:`; и раздел `## Conditions`, после строки `- **D8.**`. Две новые строки:

```markdown
- D7: `Elaboración propia con datos extraídos del sitio web del INE: www.ine.es`; the table as it is: `Fuente: Sitio web del INE: www.ine.es`
```

```markdown
- **D7.** Legal notice of the INE website, section "Reutilización de la información contenida en este sitio web", read on 2026-12-29 before the download: statistical information is offered under CC BY 4.0; the source is cited with the formulas above, together with the date of the last update where the original gives one, and nothing may suggest that INE takes part in or supports the reuse.
```

**Пятая.** *Где.* Таблица `## Downloads`, после строки `| D6 |`. Новая строка:

```markdown
| D7 | INE, Censo de Población y Viviendas 2021, municipal results, table "Total viviendas familiares convencionales por tipo de vivienda" (`https://www.ine.es/jaxi/Tabla.htm?tpx=59525`); file `59525.csv`, values separated by `;` | 1 January 2021 | 2026-12-29 | 1,356,480 bytes; all the municipalities of Spain, three rows for each (total, main, not main); Lena (33033): 8,156 dwellings; kept in `data/` of the working folder of the municipality, not in this folder |
```

**Правка: задание.** Откроем `linereach/docs/SPEC.md`.

*Зачем.* Таблица результатов расходится с тем, что инструмент пишет на самом деле: таблица по приходам — это файл CSV, а сетка — слой GeoPackage и два растра GeoTIFF. Задание — единственное описание того, что делает инструмент, поэтому исправляем его.

*Где.* Первая строка под заголовком: `Version 0.5, 2026-12-28.` → `Version 0.6, 2026-12-29.` И раздел `## 5. Outputs`, строки 3 и 4.

Было:

```markdown
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoTIFF | municipality, public |
```

Стало:

```markdown
| 3 | Table by sub-area | CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoPackage and GeoTIFF | municipality, public |
```

**Правка: журнал изменений.** Откроем `linereach/CHANGELOG.md`.

*Где.* Под заголовком `# Changelog`, перед разделом `## 0.4`. Вставляем новый раздел; после него одна пустая строка. Вместо `<date>` — день, когда сделаны проверки; у нас `29 December 2026`.

```markdown
## Towards 0.9

### <date>
- Version 0.4.1, tag `v0.4.1`: the version with which development on Lena ends. From this tag to version 1.0 the code of the calculation and the settings files do not change.
- Algorithm "All results for one municipality": at the start of the run it checks that the algorithm `gdal:rasterize` is there, and stops with a message that says what to switch on. Until now a run with the Processing plugin switched off stopped at the first raster, after three layers were written. The calculation does not change: for Lena the run report is the same.
- Check "Dwellings" (Lena): 8,196 dwellings in the residential buildings of the cadastre (release of 21 August 2026) against 8,156 in the census of INE (1 January 2021), +0.5 %; threshold 10 %: passed.
- Check "Travel time" with this version, on the 30 pairs drawn on 26 December 2026 and the times received from openrouteservice that day: 29 pairs with a route; ratio of the tool's time to that of openrouteservice from 0.528 to 1.011, median 0.715; none outside 1/10 to 10: not failed.
- Check "Distances" by the voltage class of the nearest BTN line, as the rule of 23 December 2026 asks (buildings, confirmed against BTN, confirmed against the tool): below 100 kV 76, 59, 62; 100 to 150 kV 2, 1, 1; 220 kV 3, 3, 3; 400 kV 19, 7, 8. Two classes hold too few buildings to say anything; near the 400 kV lines 7 of 19 are confirmed.
- Check "Robustness" (Lena), by the rule fixed before the recalculation: of the 20 top-priority line sections, 16 stay among the first 20 with the band boundaries times 0.8, 16 with the boundaries times 1.2, 12 with the road speeds times 0.8 and 16 with the speeds times 1.2. Smallest count 12, threshold 10: passed.
- Documents: data register, INE census (D7) with its licence, attribution and download, the terms of openrouteservice (D8) as read on 26 December 2026; specification, section 5: the table by sub-area is a CSV file, the grid is a GeoPackage layer and two GeoTIFF rasters.
```

Числа в четырёх записях о проверках — наши, для Lena. На других данных здесь будут свои.

Сохраним три файла и запишем:

```
git add CHANGELOG.md docs/DATA.md docs/SPEC.md
git commit -m "Checks on Lena reported: dwellings, travel time, distances by voltage class, robustness"
```

**Метка версии.** До сих пор версия была записью в журнале изменений. Теперь нам нужно больше: чтобы на конкретную запись истории можно было показать и сказать «вот этот код, и никакой другой, запускался на Cabrales». В Git для этого есть **метка**, по-английски tag: имя, привязанное к одной записи истории. Запись с меткой находят по имени, а не по набору букв и цифр.

Метки бывают двух видов. Простая — это только имя. **Метка с описанием**, annotated tag, сама хранится в истории как объект: в ней записаны дата, имя и почта того, кто её поставил, и сообщение [5]. Нам нужна вторая: дата метки — часть доказательства, что код заморожен до запуска на Cabrales.

```
git tag -a v0.4.1 -m "Version 0.4.1: development on Lena ends here"
```

Ключ `-a` просит метку с описанием, после него имя метки; `-m` — сообщение. Метка ставится на последнюю запись истории. Проверим:

```
git tag -n1
```

```
v0.4.1          Version 0.4.1: development on Lena ends here
```

Отправляем историю и метку. Метка сама с `git push` не уходит, её отправляют по имени:

```
git push
git push origin v0.4.1
```

Ответ второй команды кончается строкой:

```
 * [new tag]         v0.4.1 -> v0.4.1
```

На GitHub метка появляется в списке меток репозитория, **Tags**.

С этой минуты действует правило, которое мы себе поставили: от метки до версии 1.0 код расчёта и файлы настроек не меняются. Меняться могут документы, описание плагина и упаковка.

**Коротко:** итоги четырёх проверок в журнале изменений; реестр данных и задание приведены к тому, что есть; на записи стоит метка `v0.4.1`.

## Что мы показываем, а что нет

Наружу идут только итоги: число жилищ муниципалитета, распределение отношений времени, счётчики по классам напряжения, четыре числа устойчивости. Список самых срочных участков остаётся у того, кто запускал инструмент: скрипт устойчивости его не печатает и не сохраняет. Идентификаторы зданий из `travel_time_check.csv` и слоя `check_sample` в ответах скриптов не появляются.

## Это интересно

Перепись 2021 года в Испании устроена не так, как мы привыкли думать о переписях. По описанию самой INE, главная методическая новость этой переписи в том, что она построена в основном на административных реестрах [7]. Для нашей проверки это важная оговорка. Мы называем перепись независимым подсчётом, и она независима в том смысле, что её делает другое учреждение, для другой цели и на другую дату. Но какие именно реестры лежат в её основе и нет ли среди них кадастра, мы не проверяли. Поэтому совпадение на 0,5 % говорит о том, что мы правильно прочитали кадастр и ничего не потеряли при отборе жилых зданий. Оно не доказывает, что сам кадастр считает жилища верно.

## Секреты программиста

**Правило раньше результата.** Всё, что можно выбрать по-разному (порог, выборку, порядок, множитель), записывают и публикуют до расчёта. Дата записи на GitHub потом защищает результат лучше любых слов: видно, что правило не подгоняли.

**`finally` для всего, что надо вернуть на место.** Скрипт временно изменил файл, настройку, папку — возврат кладут в `finally`. Тогда упавший запуск не оставляет после себя мину.

**Версия в отчёте.** Номер версии стоит в одном месте, в `metadata.txt`, и попадает в каждый отчёт о запуске. По отчёту всегда видно, каким кодом получен результат, а по метке этот код можно достать из истории.

## Новые термины

| Термин | Что значит |
|---|---|
| устойчивость, robustness | ответ мало меняется, когда немного меняются наши собственные выборы |
| метка, tag | имя, привязанное к одной записи истории Git |
| метка с описанием, annotated tag | метка, которая хранит дату, автора и сообщение |
| замороженная версия, frozen version | версия с меткой, код расчёта которой больше не меняется |
| блок `finally`, `finally` clause | часть `try`, которая выполняется всегда, была ошибка или нет |

## Возможные ошибки

| Что видим | Почему | Что делать |
|---|---|---|
| `the algorithm gdal:rasterize is missing: switch on the plugin Processing ...` | в QGIS выключен плагин Processing | **Plugins → Manage and Install Plugins → Installed**, поставить галочку у Processing, запустить снова |
| `ValueError: the table of INE has no row for 33033` | в `data` лежит другая таблица или в `INE_CODE` другой код | скачать файл по адресу из раздела «Данные урока»; проверить код |
| `ValueError: distance_bands.csv of the installed plugin differs from the one in the tool folder` | установлен архив не той записи истории, или в папке плагина остался изменённый файл | собрать архив из последней записи и поставить заново через **Install from ZIP** |
| `ValueError: output/robustness/bands_low already exists: move it away first` | скрипт устойчивости уже запускали | перенести папку `output/robustness` в `output/archive` с датой в имени |

Первое сообщение мы видим сегодня сами, когда проверяем остановку. Остальные три сегодня не возникают: это сообщения проверок входа из наших скриптов.

## Проверьте на своих данных

- Таблица переписи одна на всю Испанию: для другого муниципалитета меняется только `INE_CODE`.
- Для проверки времени нужен свой файл пар с временем от службы маршрутов; без него третью часть скрипта проверок нужно убрать.
- Поле класса напряжения `tensi_0710` есть у линий BTN по всей Испании. В другой стране у линий будет другое поле и другие классы.
- В скрипте устойчивости меняются имена слоёв, служба пожарных частей (`SERVICE`), поле с названиями районов и текст `NOTE`. Множители берутся из `checks.csv`.

## Три вопроса

1. Почему правило устойчивости мы отправили на GitHub до пересчёта, а не вместе с результатом?

:::{dropdown} Ответ
Потому что в правиле были свободные выборы: порядок участков, множители, что считать. Если делать их после пересчёта, можно, даже не желая того, выбрать вариант, при котором результат лучше. Дата записи показывает, что правило появилось раньше чисел.
:::

2. Зачем в скрипте устойчивости блок `finally`, если настройки и так возвращаются после каждого запуска?

:::{dropdown} Ответ
Строка возврата внутри цикла выполняется, только если запуск дошёл до конца. Если алгоритм остановится с ошибкой, до неё дело не дойдёт, и в папке плагина останется изменённый файл. `finally` выполняется в любом случае.
:::

3. Проверка жилищ пройдена с разницей 0,5 %. Что именно она подтверждает?

:::{dropdown} Ответ
Что число жилищ, которое мы берём из кадастра для жилых зданий Lena, близко к независимо опубликованному числу переписи, то есть мы верно прочитали кадастр и не потеряли жилища при отборе. Она не подтверждает, что в жилищах кто-то живёт: по переписи 3294 из 8156 жилищ Lena неосновные.
:::

## Три задания

1. Посчитайте в консоли, какая доля жилищ Lena по переписи неосновные. Числа возьмите из строк таблицы переписи, которые мы вывели при проверке.

:::{dropdown} Ответ
```python
round(100 * 3294 / 8156, 1)
```

```
40.4
```

Около 40 % жилищ Lena — пустые или вторые дома.
:::

2. В файле `config/distance_bands.csv` границы интервалов 10, 25, 50 и 100 м. Не запуская инструмент, скажите, в какой интервал попадёт дом в 9 м от линии при исходных границах и при границах, умноженных на 0,8.

:::{dropdown} Ответ
При исходных — в первый (от 0 до 10 м). При умноженных границы становятся 8, 20, 40 и 80 м, нижняя граница входит в интервал, верхняя нет: 9 м попадает во второй (от 8 до 20 м).
:::

3. Напишите в консоли строку, которая по кортежам `(класс, жилища)` для трёх участков `[(2, 14), (1, 3), (2, 30)]` даёт порядок «сначала срочнее, при равном классе — где больше жилищ».

:::{dropdown} Ответ
```python
sorted([(2, 14), (1, 3), (2, 30)], key=lambda row: (row[0], -row[1]))
```

```
[(1, 3), (2, 30), (2, 14)]
```
:::

## Источники

1. LineReach: правила проверки `CHECKS.md`, настройки проверок `config/checks.csv`, план версий `docs/ROADMAP.md`, задание `docs/SPEC.md`, реестр данных `docs/DATA.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, регистрация на OSF: «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», разделы 9 (проверки), 12 (порядок работы) и 15 (что исследование не делает). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. INE, Censo de Población y Viviendas 2021, Resultados municipales, таблица «Total viviendas familiares convencionales por tipo de vivienda». <https://www.ine.es/jaxi/Tabla.htm?tpx=59525> (открыто и скачано 29.12.2026). Elaboración propia con datos extraídos del sitio web del INE: www.ine.es
4. INE, Aviso legal, раздел «Reutilización de la información contenida en este sitio web». <https://www.ine.es/dyngs/AYU/index.htm?cid=125> (открыто 29.12.2026).
5. Git, документация команды `git tag`: метки с описанием и простые метки. <https://git-scm.com/docs/git-tag> (открыто 29.12.2026).
6. Python, The Python Tutorial, раздел 8.7 «Defining Clean-up Actions». <https://docs.python.org/3/tutorial/errors.html> (открыто 29.12.2026).
7. INE, метаданные операции «Censos de Población y Viviendas». <https://www.ine.es/dynt3/metadatos/RespuestaDatos.html?oper=8> (открыто 29.12.2026).
8. Запуски и расчёты урока: QGIS 4.4.0, Python 3.12.11, 29.12.2026; данные: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); время маршрутов © openrouteservice by HeiGIT | Data from OpenStreetMap.
