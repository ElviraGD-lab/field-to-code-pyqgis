---
title: "Свой модуль: ядро отдельно, проверка отдельно"
---

## Где мы остановились

В папке `scripts` рабочей папки `linereach_lena` лежит `linereach_core.py`. В нём три части, сверху вниз:
- данные: настройки (границы интервалов, подписи, скорости) и проверочные числа (семь расстояний, тег напряжения, участок дороги);
- пять функций: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band`, `segment_minutes`;
- расчёт и печать: 21 строка, среди них `bands as worked out by hand: True`.

## Что мы хотим узнать

Пять функций — это правила LineReach. Скоро ими будут пользоваться другие файлы: скрипт, который читает слои Lena, потом алгоритм Processing, потом плагин, потом тесты. Но сейчас правила склеены с проверочными числами и печатью в один файл. Взять из него только правила нельзя.

Сегодня мы разрежем файл на два:
- **`linereach_core.py` — ядро.** Имя остаётся прежним, но ядро перестаёт быть скриптом и становится **модулем**: файлом, который подключают другие файлы. В нём только настройки и функции. Оно ничего не считает и ничего не печатает.
- **`check_core.py` — скрипт проверки.** В нём проверочные числа, вызовы функций и печать. Правила он берёт из ядра. Это новый файл, и мы называем его **скриптом проверки** до конца книги.

Проверка урока та же, что всегда при переделке без изменения правил: скрипт проверки печатает ровно те же 21 строку, что печатал файл до разделения.

## Картина урока: папка нормативов и ведомость

В любом геодезическом отделе есть общая папка: таблицы нормативов и чистые бланки вычислений. Она стоит в шкафу. Для каждой работы заводят свою ведомость, и в ней свои исходные данные. Бланки и нормативы ведомость не переписывает, а берёт из папки. Если норматив меняется, его правят в одном месте, в папке, и все новые ведомости считают уже по новому.

| В отделе | В Python |
|---|---|
| общая папка нормативов и бланков | ядро `linereach_core.py` |
| ведомость конкретной работы | скрипт проверки `check_core.py` |
| взять папку из шкафа на стол | `import linereach_core` |
| список шкафов, где ищем папку | `sys.path` |
| папка уже лежит на столе | модуль в `sys.modules` |
| сходить за свежей папкой, когда в шкафу заменили лист | `importlib.reload` |

## Сначала поправим одну картину

Легко представить, что `import` вставляет текст модуля в скрипт, как будто мы его скопировали. Или что при каждом `import` Python заново читает файл. И то и другое неверно.

**Коротко:** при первом `import` Python один раз выполняет файл модуля сверху вниз, собирает из него готовый объект и держит этот объект в памяти до конца сеанса. Все следующие `import` в этом сеансе берут готовый объект и файл не читают.

| Момент | Что делает Python | Что из этого следует |
|---|---|---|
| первый `import` | ищет файл в `sys.path`, выполняет его целиком, кладёт готовый модуль в `sys.modules` | всё, что в модуле стоит на верхнем уровне, выполнится один раз |
| второй `import` | находит модуль в `sys.modules` и сразу его отдаёт | файл не читается, печать в модуле не повторится |
| мы поправили и сохранили модуль | ничего: в памяти старая версия | пока не сходим за свежей (`importlib.reload`), скрипт считает по старому |

И ещё одно, что легко упустить: **и список шкафов `sys.path`, и папки на столе `sys.modules` живут только один сеанс.** Закрыли QGIS — стол убран, список шкафов вернулся к началу.

Отсюда три правила:
1. Модуль ничего не делает на верхнем уровне: только записывает настройки и определяет функции.
2. После каждой правки ядра нужно взять свежую версию.
3. В каждом новом сеансе QGIS консоли надо заново показать, где лежит ядро.

## Кирпичик 1. Модуль — это файл, и его надо найти

Модуль — это обычный файл `.py`. Имя модуля — имя файла без `.py`: файл `linereach_core.py` подключается как `linereach_core`.

Откроем проект `linereach_lena.qgz`, затем консоль **Plugins → Python Console**, и попросим ядро:

```python
import linereach_core
```

```
ModuleNotFoundError: No module named 'linereach_core'
```

Файл на месте, но консоль его не нашла. Python ищет модули не везде, а по списку папок `sys.path`, по «списку шкафов» [2]. Папки `scripts` из рабочей папки в этом списке нет.

Добавим её. Адрес рабочей папки знает проект QGIS, поэтому проект должен быть открыт:

```python
QgsProject.instance().homePath()
```

```
'/Users/<name>/linereach_lena'
```

У каждого будет свой путь. На Windows он начнётся с буквы диска, на Linux — с `/home/…` (по документации, на нашем компьютере не проверено).

Теперь две строки, которые нам ещё не раз понадобятся. Набираем их по одной: консоль принимает одну команду за раз, поэтому у каждой строки своя ячейка.

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

Первая собирает адрес папки `scripts` из адреса проекта. Вторая добавляет его в конец списка `sys.path`. Модуль `sys` в консоли QGIS уже подключён, отдельно писать `import sys` не нужно. Проверим, что папка в списке:

```python
sys.path[-1]
```

```
'/Users/<name>/linereach_lena/scripts'
```

Теперь `import linereach_core` сработает. Но посмотрим, что будет, пока файл ещё не разрезан:

```python
import linereach_core
```

```
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
...
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

Мы просили только правила, а получили весь расчёт с печатью: при первом `import` Python выполнил файл целиком. Наберём то же ещё раз:

```python
import linereach_core
```

Тишина: модуль уже в памяти, и файл больше не выполнялся. Вот почему модуль не должен ничего считать и печатать. Иначе он «стреляет» один раз, при первом подключении, и никто не знает, когда именно.

Сейчас мы разрежем файл, чтобы ядро перестало стрелять.

## Кирпичик 2. Режем файл на два

Резать будем так, чтобы ничего не набирать заново. Пока только правим и сохраняем, а запускать будем в конце урока.

**Шаг 1. Копия под новым именем.** В редакторе консоли откроем `scripts/linereach_core.py` и сохраним его как `scripts/check_core.py` (**Save As**). Теперь у нас два одинаковых файла.

**Шаг 2. Ядро.** Снова откроем `linereach_core.py`:
- в самое начало вставим описание модуля в тройных кавычках, вместо первой строки комментария (`# LineReach core: …`); остальные строки комментария с источниками оставим;
- строку `# Take the data` заменим на `# Settings`;
- из данных уберём всё, что относится к проверке: `d_el_…`, `voltage_tag`, `distances_m`, `expected_bands`, `road_class`, `segment_km`. Останутся границы интервалов, их подписи и скорости;
- уберём всё от `# Check the input` до конца файла.

Сохраним. Ядро целиком:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings and functions and prints nothing.
Scripts use it with "import linereach_core as core".
"""

# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

# Settings
band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

band_labels = {
    1: "under or beside the conductors",
    2: "very close",
    3: "close",
    4: "near",
    5: "beyond 100 m",
}

road_speeds_kmh = {
    "motorway": 90,
    "motorway_link": 90,
    "trunk": 90,
    "trunk_link": 90,
    "primary": 80,
    "primary_link": 80,
    "secondary": 80,
    "secondary_link": 80,
    "tertiary": 80,
    "tertiary_link": 80,
    "unclassified": 80,
    "road": 80,
    "residential": 50,
    "track": 30,
    "living_street": 20,
    "service": 20,
}


def strip_width(d_el: float, d_add: float = 3.3, strip_min: float = 5.0) -> float:
    """Width of the strip beside the outer conductor where buildings are not allowed, in metres.

    ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.
    """
    return max(d_add + d_el, strip_min)


def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';', the highest first.
    """
    first_part = voltage_tag.split(";")[0]
    return int(first_part) / 1000


def band_for_distance(distance_m: float) -> int | None:
    """Distance band (1 to 5) of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    if band1_from_m <= distance_m < band1_to_m:
        return 1
    if band2_from_m <= distance_m < band2_to_m:
        return 2
    if band3_from_m <= distance_m < band3_to_m:
        return 3
    if band4_from_m <= distance_m < band4_to_m:
        return 4
    if band5_from_m <= distance_m:        # the last band has no upper boundary
        return 5
    return None                           # no band: check the band boundaries


def count_by_band(bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60
```

В ядре нет ни одного `print` и ни одного расчёта на верхнем уровне. Это и есть «модуль молчит».

**Шаг 3. Скрипт.** Откроем `check_core.py`:
- весь комментарий в начале файла заменим тремя своими строками: что делает скрипт проверки и что его надо сохранить перед запуском (источники правил остались в ядре);
- под ними поставим строки с `import` и `reload`. Что они делают, разберём в кирпичиках 3 и 5;
- из данных уберём настройки: границы интервалов, подписи, скорости. Они теперь живут в ядре;
- уберём все пять функций целиком;
- перед каждым вызовом функции, а также перед `road_speeds_kmh` и `band_labels` допишем `core.`.

Сохраним. Скрипт целиком:

```python
# Check the LineReach core on test data.
# Run it from the Python Console editor (Run Script) after saving it,
# so that QGIS can find linereach_core.py in the same folder.

import importlib

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = core.strip_width(d_el_20kv)
strip_220kv = core.strip_width(d_el_220kv)
strip_400kv = core.strip_width(d_el_400kv)

voltage_kv = core.parse_voltage(voltage_tag)

bands = []                        # one band per building, in the same order
for distance_m in distances_m:
    band = core.band_for_distance(distance_m)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)

near_count = sum([band is not None and band <= 2 for band in bands])
band_counts = core.count_by_band(bands)

speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = core.segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"bands as worked out by hand: {bands == expected_bands}")
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")

print(band_counts)
for band_number in range(1, 6):
    print(f"band {band_number} ({core.band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

Почему проверочные числа ушли в скрипт проверки, а границы интервалов остались в ядре? Границы — это правило инструмента, оно одинаково для любого муниципалитета. Семь расстояний и ручной ответ — это наша конкретная проверка, её ведомость. Когда появятся расстояния с карты Lena, они придут в другой скрипт, а правило останется одно.

## Кирпичик 3. Три способа сказать `import`

Теперь ядро разрезано и сохранено. Но в памяти QGIS всё ещё лежит старое, неразрезанное ядро: мы подключили его в первом кирпичике. Чтобы начать честно, **закроем QGIS и откроем проект `linereach_lena.qgz` заново.**

Новый сеанс — значит, список шкафов снова чистый. Первым делом в консоли повторяем две строки из первого кирпичика:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

Без них любой `import linereach_core` в консоли снова даст `ModuleNotFoundError`. Это правило на всё время, пока мы работаем с ядром из консоли: **новый сеанс QGIS — сначала эти две строки.**

Теперь подключаем разрезанное ядро:

```python
import linereach_core
```

Тишина: ядро молчит, как и должно.

Обратиться к модулю можно тремя способами:

| Как подключаем | Как вызываем | Плюс | Минус |
|---|---|---|---|
| `import linereach_core` | `linereach_core.band_for_distance(24.9)` | видно, откуда функция | длинно |
| `import linereach_core as core` | `core.band_for_distance(24.9)` | видно, откуда функция, и коротко | нужно помнить, что `core` — это `linereach_core` |
| `from linereach_core import band_for_distance` | `band_for_distance(24.9)` | короче всего | в длинном файле не видно, откуда пришло имя |

Точка между именем модуля и именем функции читается как «из»: `core.band_for_distance` — функция `band_for_distance` из модуля `core`.

В скрипте проверки мы взяли второй способ: `import linereach_core as core`. Запись короткая, и всё равно на каждой строке видно, что правило пришло из ядра, а не написано здесь же. Слово `as` значит «под именем».

Третий способ удобен в консоли, когда нужны одна-две функции:

```python
from linereach_core import band_for_distance, strip_width
```

```python
band_for_distance(24.9)
```

```
2
```

```python
strip_width(1.70)
```

```
5.0
```

Опечатку в имени функции Python поймает и даже подскажет правильное:

```python
from linereach_core import band_for_distanse
```

```
ImportError: cannot import name 'band_for_distanse' from 'linereach_core' (…/scripts/linereach_core.py). Did you mean: 'band_for_distance'?
```

## Кирпичик 4. Модуль молчит, но умеет рассказать о себе

Строка в тройных кавычках в начале ядра — это описание модуля, как описание у функции [8]. По нему `help` показывает весь модуль разом: имя, описание, все функции с подсказками типов и их описаниями, все настройки. В том же сеансе (две строки со `scripts_folder` уже выполнены):

```python
import linereach_core as core
```

```python
help(core)
```

```
Help on module linereach_core:

NAME
    linereach_core - LineReach core: rules and calculations that need no map.

DESCRIPTION
    A module: it only defines settings and functions and prints nothing.
    Scripts use it with "import linereach_core as core".

FUNCTIONS
    band_for_distance(distance_m: float) -> int | None
        Distance band (1 to 5) of a building; None if the distance is negative.
...
DATA
    band1_from_m = 0.0
...
```

Это содержание нашей папки нормативов. Через месяц оно быстрее, чем пролистывание файла, ответит, что в ядре есть.

## Кирпичик 5. Как QGIS запускает скрипт, и почему его надо сохранить

Скрипт мы запускаем кнопкой **Run Script** в редакторе консоли. Что при этом происходит, записано в исходном коде консоли QGIS [6]:
1. папка, где лежит файл скрипта, на время запуска добавляется в `sys.path`;
2. файл выполняется;
3. папка убирается из `sys.path`.

**Первое следствие.** Скрипт проверки и ядро лежат в одной папке `scripts`, поэтому при запуске скрипта проверки ядро находится само. Две строки со `scripts_folder` в скрипте проверки не нужны: они нужны только в консоли.

**Второе следствие, менее очевидное.** Если в скрипте есть несохранённые изменения, QGIS запускает не наш файл, а его временную копию во временной папке системы [7]. Из той папки ядро не видно. Если в этом сеансе QGIS ядро ещё не подключали и две строки со `scripts_folder` не выполняли, например сразу после запуска QGIS, получим:

```
ModuleNotFoundError: No module named 'linereach_core'
```

В сеансе, где две строки со `scripts_folder` уже выполнены, папка `scripts` есть в `sys.path`, и несохранённый скрипт ядро найдёт. Рассчитывать на это нельзя: в следующем сеансе этих строк не будет. Поэтому порядок всегда один: **сохранить** (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux), потом **Run Script**.

**Третье, самое коварное: правка ядра.** Представим: скрипт проверки уже запускали, ядро лежит в памяти. Мы поправили в ядре границу `band2_to_m = 25.0` на `25.1` и сохранили ядро. Если бы в скрипте проверки не было строки `reload`, он напечатал бы:

```
bands as worked out by hand: True
```

Хотя при новой границе дом на 25,0 м должен уйти во второй интервал, и проверка обязана провалиться. `import` взял старое ядро из памяти, и правку QGIS не увидел.

Поэтому в скрипте проверки под `import` стоит строка:

```python
importlib.reload(core)   # while we are still editing the core: always use the saved version
```

`importlib.reload` заново выполняет файл модуля и обновляет его в памяти [1][3]. С этой строкой тот же опыт даёт честное:

```
bands as worked out by hand: False
```

Строка `reload` нужна, пока мы правим ядро и тут же проверяем. В плагине её не будет: там ядро во время работы не меняется.

## Запускаем

Проведём через оба файла один дом, 24,9 м:

| Где | Что происходит | Ответ |
|---|---|---|
| `check_core.py`: `import linereach_core as core` | Python находит ядро в папке `scripts`, выполняет его: записывает настройки, определяет пять функций | модуль в памяти под именем `core` |
| `check_core.py`: `importlib.reload(core)` | ядро выполняется ещё раз, из сохранённого файла | свежая версия |
| `check_core.py`: `core.band_for_distance(24.9)` | вызов функции из ядра | — |
| `linereach_core.py`, внутри функции: `band2_from_m <= 24.9 < band2_to_m` | границы берутся из ядра: 10.0 и 25.0 | `return 2` |
| `check_core.py`: `bands.append(band)` | ответ вернулся в скрипт проверки | в списке `[1, 2, 2]` |

Откроем `check_core.py` в редакторе консоли, убедимся, что оба файла сохранены, и нажмём **Run Script**:

```
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
distance 10.0 m -> band 2
distance 24.9 m -> band 2
distance 25.0 m -> band 3
distance 99.99 m -> band 4
distance 100.0 m -> band 5
distance 250.0 m -> band 5
strip: 20 kV 5.0 m, 220 kV 5.0 m, 400 kV 6.1 m
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 5, 5]
bands as worked out by hand: True
3 of 7 buildings are closer than 25 m
{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 0 without a band, 7 distances
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

## Проверяем результат вторым способом

**До и после.** 21 строка совпадает с выводом единого файла слово в слово, включая `bands as worked out by hand: True`. Мы разнесли код по двум файлам и не изменили ни одного ответа.

**Ядро действительно молчит.** Сразу после **Run Script** наберём в консоли:

```python
import linereach_core as core
```

```python
core.band_for_distance(24.9)
```

```
2
```

`import` ничего не напечатал, а функция ответила. Строки со `scripts_folder` здесь не нужны: скрипт проверки только что подключил ядро, и оно лежит в памяти. Если же QGIS успел перезапуститься, сначала выполним две строки со `scripts_folder`.

**Проверка ловит правку ядра.** Откроем ядро, поменяем `band2_to_m = 25.0` на `25.1`, сохраним ядро, запустим скрипт проверки: `bands as worked out by hand: False`. Скрипт проверки видит свежее ядро благодаря `reload`, а проверка может провалиться. Вернём `25.0`, сохраним, запустим: снова `True`.

## Это интересно

Почти в каждом учебнике по Python есть такая строка в конце файла:

```python
if __name__ == "__main__":
    ...
```

У каждого модуля есть имя `__name__`. Когда файл запускают командой `python file.py`, Python называет его `"__main__"`, а когда подключают через `import`, имя совпадает с именем модуля. Поэтому код под такой проверкой выполняется только при прямом запуске файла [1]. Так один файл бывает и модулем, и скриптом.

В консоли QGIS этот приём не работает. Консоль построена на стандартном интерактивном интерпретаторе Python, и его рабочее пространство называется `'__console__'` [5]:

```python
__name__
```

```
'__console__'
```

```python
core.__name__
```

```
'linereach_core'
```

Значит, код под `if __name__ == "__main__":` при **Run Script** просто не выполнится, без единой ошибки. Поэтому мы не смешиваем роли: ядро всегда модуль, проверка всегда отдельный скрипт.

## Секреты программиста

**Модуль молчит.** В модуле на верхнем уровне только имена и функции. Ни `print`, ни расчётов: они выполнятся один раз, при первом `import`, и никто не будет ждать этого вывода.

**Новый сеанс — две строки.** Работаем с ядром из консоли — сначала `scripts_folder` и `sys.path.append`. Для **Run Script** не нужно.

**Имя модуля — допустимое имя Python.** Имя, которое пишут после `import`, подчиняется правилу имён языка: буквы, цифры и подчёркивание, первым символом не цифра, без пробелов и дефисов [9]. Кроме того, имена модулей принято делать короткими и писать строчными буквами, с подчёркиванием там, где так легче читать [4]. Поэтому `check_core.py`, а не `03-07 check core.py`: такой файл нельзя подключить через `import`.

**Сохранил — запустил.** Несохранённый скрипт QGIS запускает из временной папки, и ядро не находится.

**`reload` — только пока правим.** Пока ядро меняется прямо во время работы, строка нужна. В готовом инструменте её не будет.

**Ядро без QGIS.** В `linereach_core.py` нет ни одного `import qgis`. Поэтому ядро можно проверять обычным Python, без окна QGIS, и позже его будут проверять тесты.

## Новые термины

| Термин | Что это простыми словами |
|---|---|
| module (модуль) | файл `.py` с настройками и функциями, которые подключают другие файлы |
| script (скрипт) | файл, который запускают, чтобы он что-то посчитал и показал |
| `import` | подключить модуль: найти, выполнить один раз, держать в памяти до конца сеанса |
| `import … as …` | подключить под коротким именем: `import linereach_core as core` |
| `from … import …` | взять из модуля отдельные имена: `from linereach_core import band_for_distance` |
| `sys.path` | список папок, где Python ищет модули; живёт один сеанс |
| `sys.modules` | модули, уже подключённые в этом сеансе |
| `importlib.reload` | выполнить модуль заново и обновить его в памяти |
| session (сеанс) | время от запуска QGIS до его закрытия |
| module docstring (описание модуля) | строка в тройных кавычках в начале файла; её показывает `help(модуль)` |
| `__name__` | имя модуля; у файла, запущенного напрямую, `"__main__"`, в консоли QGIS `"__console__"` |
| temporary file (временный файл) | копия несохранённого скрипта, которую QGIS запускает из временной папки |

## Возможные ошибки

Все сообщения — из Python 3.12 внутри QGIS 4.4.

**Модуль не найден:**

```
ModuleNotFoundError: No module named 'linereach_core'
```

Проверяем по порядку:
- в консоли: выполнены ли в этом сеансе две строки со `scripts_folder`, и открыт ли проект;
- при **Run Script**: сохранён ли скрипт проверки, и лежит ли он в той же папке, что ядро;
- нет ли опечатки в имени (`import linereach_cor` даст то же сообщение).

**Скрипт запущен несохранённым, а ядро уже в памяти:**

```
ModuleNotFoundError: spec not found for the module 'linereach_core'
```

Останавливает строка `importlib.reload(core)`. Ядро подключили раньше в этом сеансе, поэтому `import` прошёл, а `reload` ищет файл ядра заново и из временной папки его не находит. Причина та же, что у сообщения выше: скрипт не сохранён. Сохраняем и запускаем снова.

**Опечатка в имени функции при `from … import`:**

```
ImportError: cannot import name 'band_for_distanse' from 'linereach_core' (…). Did you mean: 'band_for_distance'?
```

**Функции нет в модуле:**

```
AttributeError: module 'linereach_core' has no attribute 'is_near'
```

Либо функции действительно нет, либо её только что дописали, но не сохранили ядро или не сделали `reload`.

**Забыли `core.` перед функцией:**

```
NameError: name 'band_for_distance' is not defined
```

В скрипте проверки функции больше нет, она в ядре. Пишем `core.band_for_distance`.

**Ядро печатает при подключении.** Значит, в нём осталась часть расчёта или `print` на верхнем уровне. Ищем строки без сдвига ниже функций.

**Правка ядра не видна, ответ старый.** Нет строки `importlib.reload(core)` в скрипте проверки, или ядро не сохранено.

## Проверьте на своих данных

Добавьте в `check_core.py` свои расстояния и ручные интервалы, как раньше. Ядро при этом не трогайте: ваша ведомость меняется, а правило остаётся одним для всех. Если захотите увидеть, как ответ зависит от границ интервалов, поменяйте границу в ядре, сохраните и запустите скрипт. Один запуск покажет, каким домам граница важна.

## Три вопроса

1. Почему в ядре не должно быть `print` на верхнем уровне?

:::{dropdown} Ответ
Код модуля на верхнем уровне выполняется при первом `import` в сеансе, и только тогда. Печать из ядра появлялась бы в случайный момент: при первом подключении из любого скрипта, плагина или теста. При втором подключении её бы не было. Модуль должен только давать правила, а что и когда показывать человеку, решает скрипт.
:::

2. Мы поправили границу в ядре и сохранили его, а скрипт проверки без `importlib.reload` показал бы старый ответ. Почему?

:::{dropdown} Ответ
Ядро было подключено ещё при первом запуске и осталось в памяти. `import` при следующем запуске берёт готовый модуль из `sys.modules` и файл не читает. `importlib.reload` заставляет Python выполнить файл заново и взять сохранённую версию.
:::

3. После перезапуска QGIS `import linereach_core` в консоли даёт `ModuleNotFoundError`, а **Run Script** для сохранённого `check_core.py` работает. Почему?

:::{dropdown} Ответ
Python ищет модули по списку папок `sys.path`, а этот список живёт один сеанс. После перезапуска папки `scripts` в нём нет, пока мы снова не выполним две строки со `scripts_folder`. При **Run Script** QGIS сам добавляет на время запуска папку, где лежит скрипт, а ядро лежит рядом. Если же скрипт не сохранён, QGIS запускает временную копию из другой папки, и ядро снова не находится.
:::

## Три задания

1. Добавьте в ядро функцию `is_near`: она отвечает, ближе ли дом 25 м, то есть в интервале ли он 1 или 2. Впишите её в ядро после функции `count_by_band`, отделив двумя пустыми строками:

```python
def is_near(band: int | None) -> bool:
    """True if the building is closer than 25 m (bands 1 and 2)."""
    return band is not None and band <= 2
```

Сохраните ядро. В консоли подключите его, проверьте `is_near` на интервалах 2, 3 и `None` и посчитайте, сколько из семи проверочных расстояний ближе 25 м. Что будет, если ядро уже было подключено до того, как вы дописали функцию?

:::{dropdown} Ответ
Если QGIS перезапускался, сначала показываем консоли папку и подключаем ядро:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

```python
import linereach_core as core
```

Если ядро было подключено ещё до того, как мы дописали функцию, в памяти старая версия без неё:

```python
core.is_near(2)
```

```
AttributeError: module 'linereach_core' has no attribute 'is_near'
```

Берём свежую версию и проверяем:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../scripts/linereach_core.py'>
```

```python
core.is_near(2), core.is_near(3), core.is_near(None)
```

```
(True, False, False)
```

```python
sum([core.is_near(core.band_for_distance(d)) for d in [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]])
```

```
3
```

Три дома: 4,2, 10,0 и 24,9 м, как и раньше.
:::

2. Сколько классов дорог в таблице скоростей ядра имеют скорость 80 км/ч, и какие это классы? Ответьте одним списковым выражением по словарю `core.road_speeds_kmh`.

:::{dropdown} Ответ
```python
[road for road, speed in core.road_speeds_kmh.items() if speed == 80]
```

```
['primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link', 'unclassified', 'road']
```

Восемь классов. `items()` отдаёт пары «ключ — значение», и мы оставляем те, где значение 80. Это все обычные дороги вне населённых пунктов: по Reglamento General de Circulación у грузовика там предел 80 км/ч.
:::

3. Что ответит `core.parse_voltage('400000;220000')` и почему именно это число?

:::{dropdown} Ответ
```python
core.parse_voltage('400000;220000')
```

```
400.0
```

`split(";")` режет текст по точке с запятой на `['400000', '220000']`, `[0]` берёт первый кусок, `int` превращает его в число 400 000 вольт, а деление на 1000 даёт киловольты. Первым в теге OpenStreetMap записывают наибольшее напряжение, поэтому для оценки запаса берём именно его.
:::

## Источники

1. Python Software Foundation, «The Python Tutorial», 6. Modules: More on Modules (модуль подключается один раз за сеанс, `importlib.reload`); Executing modules as scripts (`__name__ == "__main__"`). <https://docs.python.org/3/tutorial/modules.html>
2. Там же, 6.1.2 The Module Search Path: где Python ищет модули, `sys.path`. <https://docs.python.org/3/tutorial/modules.html#the-module-search-path>
3. Python Software Foundation, «importlib», `importlib.reload`. <https://docs.python.org/3/library/importlib.html#importlib.reload>
4. G. van Rossum, B. Warsaw, A. Coghlan, «PEP 8 — Style Guide for Python Code»: Package and Module Names. <https://peps.python.org/pep-0008/#package-and-module-names>
5. Python Software Foundation, «code — Interpreter base classes», `InteractiveInterpreter`: имя рабочего пространства `'__console__'`. <https://docs.python.org/3/library/code.html>
6. QGIS, исходный код консоли Python, ветка `release-4_4`, `python/console/console_sci.py`, метод `runFile`: папка скрипта добавляется в `sys.path` на время запуска. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_sci.py>
7. QGIS, `python/console/console_editor.py`, ветка `release-4_4`, методы `runScriptCode` и `createTempFile`: несохранённый скрипт запускается из временного файла. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_editor.py>
8. G. van Rossum, D. Goodger, «PEP 257 — Docstring Conventions»: описание модуля. <https://peps.python.org/pep-0257/>
9. Python Software Foundation, «The Python Language Reference», Names (identifiers and keywords): из каких знаков состоит имя; The import statement: после `import` стоит имя. <https://docs.python.org/3/reference/lexical_analysis.html#identifiers> ; <https://docs.python.org/3/reference/simple_stmts.html#the-import-statement>
