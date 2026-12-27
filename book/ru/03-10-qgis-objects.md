---
title: "Из чего сделаны объекты QGIS"
---

## Где мы остановились

Ядро читает файл интервалов и проверяет его по правилу интервалов: строка за строкой, с точным адресом ошибки. Каждый интервал сейчас хранится как словарь:

```python
{"band": 1, "from_m": 0.0, "to_m": 10.0, "label": "under or beside the conductors"}
```

Сегодня нам нужны пять файлов и папок. Новых файлов не будет:

| Файл или папка | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena` | **рабочая папка** | проект QGIS, данные и пробы для Lena |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке |
| `scripts/linereach_core.py` | **ядро** | модуль: настройки и функции LineReach, сам ничего не печатает |
| `scripts/check_core.py` | **скрипт проверки** | подключает ядро, считает на проверочных числах и печатает 27 строк, среди них `bands as worked out by hand: True` |
| `config/distance_bands.csv` в папке инструмента `linereach` | **файл интервалов** | файл настроек: границы и подписи пяти интервалов расстояния |

## Подготовка: скрипт проверки работает?

Весь урок — переделка ядра, и проверять мы её будем тем, что ответы не изменятся. Поэтому сначала убедимся, что сейчас всё работает.

Откроем в QGIS проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). Нажмём **Show Editor**, откроем скрипт проверки `scripts/check_core.py` и нажмём **Run Script**. Внизу должны появиться 27 строк. Первая — `bands file: distance_bands.csv, 5 bands`, последняя — `tertiary road, 2.4 km at 80 km/h -> 1.8 min`, где-то в середине — `bands as worked out by hand: True`. Эти строки запомним или скопируем в текстовый файл: в конце урока сравним с ними.

**Если скрипт остановился с ошибкой или строк меньше**, ничего не чиним по частям. В репозитории книги, в папке `code/ch03`, лежат оба файла в том виде, в каком они нужны к началу этой работы: ядро `03_08_linereach_core.py` и скрипт проверки `03_08_check_core.py` [8]. Скопируем их текст в свои `linereach_core.py` и `check_core.py`, сохраним и вернёмся к этому шагу. Тексты из раздела «В файл» ниже сюда не годятся: в них работа этого урока уже сделана. Если ошибка говорит, что нет файла `distance_bands.csv`, создадим его в папке инструмента `linereach/config/`. В нём шесть строк, без пробелов после запятых:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

## Что мы хотим узнать

Словарь служит нам хорошо, но у него две слабости.

Первая — имена граф записаны строками. Если в одном месте напишем `band["to_m"]`, а в другом `band["to-m"]`, Python об этом не узнает до той минуты, пока строка не выполнится. Тогда он остановится с `KeyError`, возможно, на чужом муниципалитете и через полчаса расчёта.

Вторая — правило интервала живёт отдельно от самого интервала. Что такое интервал, мы знаем из словаря. А как решить, попадает ли в него расстояние, знает функция `band_for_distance`, в другом месте ядра. Данные и правило о них разлучены.

Сегодня мы сделаем свой **класс** `DistanceBand`. Это заготовка, по которой Python будет делать интервалы: с заранее объявленными графами и с правилом «попадает ли расстояние в этот интервал» внутри. И заодно поймём, почему в QGIS всё пишется через точку и со скобками, как `QgsProject.instance().homePath()`: и проект, и каждый слой в QGIS тоже сделаны по классу.

Проверка урока:
- скрипт проверки печатает те же 27 строк, что и до переделки;
- интервал из файла интервалов в консоли показывает себя полностью: `DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')`.

## Картина урока: бланк полевого журнала

Вспомним полевой журнал нивелирования. Типография печатает бланк: графы «станция», «задний отсчёт», «передний отсчёт», а внизу правило — как считать превышение. Бланк один. Заполненных листов по нему — сотни, и на каждом свои числа.

Класс — это бланк. Объект, или **экземпляр**, — заполненный лист. Графы бланка в Python называются **атрибутами**, а правила, напечатанные на бланке, — **методами**. Метод работает с числами своего листа: превышение на листе 12 считается из отсчётов листа 12, а не 13.

Словарь — это чистый лист, на котором мы каждый раз сами пишем названия граф от руки. Ошибся в названии графы — заметишь, только когда станешь считать. На бланке графы напечатаны заранее, и вписать что-то не в ту графу трудно.

Одно слово здесь легко спутать. В QGIS «атрибутами» называют ещё и значения в таблице атрибутов слоя: поля объектов карты (features). Это другое. Сегодня атрибут — графа нашего бланка, `first.from_m`.

Дальше по кирпичикам: сначала бланк руками (`class` и `__init__`), потом правило на бланке (метод), потом то же самое короче (`@dataclass`), и в конце — те же бланки внутри QGIS.

## Кирпичик 1. Бланк: `class` и `__init__`

Всё в этом и следующих двух кирпичиках набираем в консоли. Блок из нескольких строк вставляем целиком и нажимаем **Enter** ещё раз на пустой строке: так консоль понимает, что блок закончен.

```python
class DistanceBand:
    def __init__(self, band, from_m, to_m, label):
        self.band = band
        self.from_m = from_m
        self.to_m = to_m
        self.label = label
```

Консоль ничего не отвечает: мы только напечатали бланк. Разберём по строкам.

| Строка | Что значит |
|---|---|
| `class DistanceBand:` | объявляем класс с именем `DistanceBand`; имена классов принято писать с большой буквы каждого слова, без подчёркиваний |
| `def __init__(self, band, from_m, to_m, label):` | функция внутри класса, которую Python вызывает сам, когда заполняет новый лист; два подчёркивания с каждой стороны — знак, что имя особое и его вызывает сам Python |
| `self` | сам заполняемый лист; Python подставляет его первым параметром сам |
| `self.band = band` | в графу `band` этого листа записываем то, что передали |

Теперь заполним лист. Вызываем класс как функцию, а Python создаёт пустой объект, вызывает `__init__` и подставляет этот объект в `self`:

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

Графы листа читаются через точку:

```python
first.from_m
```

```
0.0
```

```python
first.label
```

```
'under or beside the conductors'
```

Чем стал `first`?

```python
type(first)
```

```
<class '__console__.DistanceBand'>
```

Это объект класса `DistanceBand`. `__console__` — имя пространства, в котором живут имена консоли [4]. Класс из модуля назывался бы по имени модуля.

Второй лист по тому же бланку, для последнего интервала, у которого нет верхней границы:

```python
last = DistanceBand(5, 100.0, None, "beyond 100 m")
```

```python
print(last.to_m)
```

```
None
```

```python
first.from_m, last.from_m
```

```
(0.0, 100.0)
```

Бланк один, листы разные, и у каждого свои числа.

А теперь то, ради чего всё затевалось. Попросим графу, которой на бланке нет:

```python
first.colour
```

```
AttributeError: 'DistanceBand' object has no attribute 'colour'
```

Или попробуем заполнить лист не до конца:

```python
DistanceBand(1, 0.0, 10.0)
```

```
TypeError: DistanceBand.__init__() missing 1 required positional argument: 'label'
```

Python остановился на самом заполнении и назвал, какой графы не хватает. Словарь без подписи создался бы молча.

## Кирпичик 2. Правило на бланке: метод

Метод — это функция, записанная внутри класса. Первым параметром она получает `self`, то есть свой лист, и поэтому видит его графы. Добавим к бланку правило интервала: нижняя граница входит, верхняя нет, а у последнего интервала верхней границы нет совсем.

В консоли класс нельзя дописать по кусочку, поэтому напечатаем его целиком заново, с методом, и заново заполним два листа. В консоли между `__init__` и `contains` пустую строку не ставим: на пустой строке консоль решит, что блок закончен, и метод окажется вне класса. В файле скрипта пустая строка между методами обычна и ничему не мешает.

```python
class DistanceBand:
    def __init__(self, band, from_m, to_m, label):
        self.band = band
        self.from_m = from_m
        self.to_m = to_m
        self.label = label
    def contains(self, distance_m):
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)
```

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```python
last = DistanceBand(5, 100.0, None, "beyond 100 m")
```

Спросим лист, попадает ли в него расстояние:

```python
first.contains(4.2)
```

```
True
```

```python
first.contains(10.0)
```

```
False
```

10 метров — верхняя граница первого интервала, она в него не входит. Правило соблюдено.

```python
last.contains(250.0)
```

```
True
```

В вызове `first.contains(4.2)` мы передали одно число, а параметров у метода два. Второй, `self`, Python подставил сам: это `first`. Вот та же запись в полном виде:

```python
DistanceBand.contains(first, 4.2)
```

```
True
```

Обычно так не пишут, но так видно, что происходит на самом деле: правило бланка, применённое к листу `first`.

У нашего бланка пока два неудобства. Покажем лист целиком:

```python
print(first)
```

```
<__console__.DistanceBand object at 0x133937ad0>
```

Python не знает, как нам удобно смотреть на интервал, поэтому показывает класс и адрес объекта в памяти. Число после `at` у каждого своё и меняется при каждом запуске.

И сравнение:

```python
first == DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```
False
```

Числа одинаковые, а ответ `False`. Python сравнил не числа, а то, один ли это объект. Это два разных листа, пусть и заполненных одинаково.

Научить бланк показывать себя и сравнивать по числам можно, дописав ещё два особых метода. Но есть путь короче.

## Кирпичик 3. Бланк короче: `@dataclass`

Классов, которые в основном хранят числа, очень много. Поэтому в Python есть модуль `dataclasses`. Он сам пишет `__init__`, умеет показывать объект и сравнивать объекты по их графам [3]. Подключим его:

```python
from dataclasses import dataclass
```

И напечатаем бланк заново. Блок, как и прежде, вставляем целиком и без пустых строк внутри.

```python
@dataclass
class DistanceBand:
    band: int
    from_m: float
    to_m: float | None
    label: str
    def contains(self, distance_m: float) -> bool:
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)
```

Что поменялось:

| Строка | Что значит |
|---|---|
| `@dataclass` | **декоратор**: строка над классом, которая отдаёт класс функции `dataclass`, а та дописывает в него `__init__` и ещё два особых метода |
| `band: int` | графа бланка и её тип; из этих строк `dataclass` и строит `__init__` с параметрами в том же порядке |
| `to_m: float \| None` | графа с типом «число или `None`» — как подсказки типов у функций |
| `def contains(...)` | метод пишется так же, как раньше |

Типы здесь — подсказка для человека и для редактора, Python их при заполнении не проверяет [3]. Проверку чисел мы по-прежнему делаем сами при приёмке файла интервалов.

Те же опыты:

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```python
print(first)
```

```
DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')
```

```python
first == DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```
True
```

```python
first.contains(10.0)
```

```
False
```

Теперь лист показывает все свои графы с именами, сравнивается по числам, а правило интервала на месте. Графы можно передавать и по именам, как именованные аргументы функции. Так длинный вызов читается без подсказки:

```python
DistanceBand(band=5, from_m=100.0, to_m=None, label="beyond 100 m")
```

```
DistanceBand(band=5, from_m=100.0, to_m=None, label='beyond 100 m')
```

## Кирпичик 4. Те же бланки внутри QGIS

Каждый день мы уже работаем с объектами по чужим бланкам. Посмотрим на них теми же глазами.

```python
project = QgsProject.instance()
```

```python
type(project)
```

```
<class 'qgis._core.QgsProject'>
```

`QgsProject` — класс, а наш проект — его объект. Класс написан на C++, и Python получает к нему доступ через модуль `qgis._core` [5]. Проект в QGIS открыт один, поэтому лист мы не заполняем сами, а берём единственный готовый: метод `instance()` возвращает именно его [5].

Метод проекта мы уже знаем:

```python
project.homePath()
```

```
'/Users/<name>/linereach_lena'
```

У каждого здесь свой путь к рабочей папке. На Windows он начинается с буквы диска, например `C:/Users/...`.

А слой создадим сами, вызвав класс, как мы вызывали `DistanceBand(...)`. Возьмём слой, который живёт только в памяти, без всякого файла: точки в нашей системе координат EPSG:25830 [7].

```python
layer = QgsVectorLayer("Point?crs=EPSG:25830", "test points", "memory")
```

Три параметра — как три графы бланка: что за слой и где его данные, имя слоя в QGIS и **провайдер**, то есть кто эти данные читает (`memory` — память).

```python
type(layer)
```

```
<class 'qgis._core.QgsVectorLayer'>
```

```python
layer.isValid()
```

```
True
```

```python
layer.name()
```

```
'test points'
```

```python
layer.crs().authid()
```

```
'EPSG:25830'
```

```python
layer.featureCount()
```

```
0
```

Слой получился, у него наше имя и наша система координат, объектов карты (features) в нём пока ноль. Обратим внимание на скобки. У нашего интервала `first.label` — графа, без скобок. У слоя `layer.name()` — метод, со скобками [6]. В PyQGIS почти всё, что мы спрашиваем у объекта, — методы. Забудем скобки — получим не имя, а сам метод:

```python
layer.name
```

```
<built-in method name of QgsVectorLayer object at 0x13384b110>
```

`layer.crs().authid()` — две ступени: метод `crs()` возвращает объект системы координат, а у него есть свой метод `authid()`.

Проверить, по какому бланку сделан объект, можно функцией `isinstance`:

```python
isinstance(layer, QgsVectorLayer)
```

```
True
```

```python
isinstance(first, QgsVectorLayer)
```

```
False
```

```python
isinstance(first, DistanceBand)
```

```
True
```

Вот и ответ на вопрос урока. Слой, проект, система координат в QGIS — объекты классов. `QgsVectorLayer(...)` заполняет новый лист, точка открывает графы и методы листа, а документация API описывает бланк: какие графы и правила на нём напечатаны.

## В файл

### Ядро

Переносим класс в ядро. Откроем ядро `scripts/linereach_core.py` в редакторе консоли и поменяем пять вещей.

1. **Описание модуля:** «settings and functions» → «settings, a class and functions».
2. **Подключения:** первой строкой добавляем `from dataclasses import dataclass`.
3. **Класс `DistanceBand`** ставим после словаря скоростей, перед первой функцией. В ядре у класса и метода есть описания (docstring), как у функций.
4. **`read_bands`** собирает теперь не словари, а объекты `DistanceBand`, по именам граф. Приёмка та же, только графы читаются через точку: `band.from_m` вместо `band["from_m"]`. Подсказка типа ответа: `list[DistanceBand]`.
5. **`band_for_distance`** больше не повторяет правило интервала, а спрашивает интервал: `band.contains(distance_m)`. Правило теперь записано в одном месте — в классе.

Если в ядре есть своя функция `is_near` из задания, оставляем её. Ядро целиком:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings, a class and functions, and prints nothing.
Scripts use it with "import linereach_core as core".
"""

from dataclasses import dataclass
from pathlib import Path
import csv

# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: read from the LineReach settings file config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

# Settings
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


@dataclass
class DistanceBand:
    """One distance band of the bands file.

    A band includes its lower boundary and excludes its upper one;
    to_m is None for the last band, which has no upper boundary.
    """
    band: int
    from_m: float
    to_m: float | None
    label: str

    def contains(self, distance_m: float) -> bool:
        """True if the distance falls into this band."""
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)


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


def to_number(text: str, where: str) -> float | None:
    """A number read from a settings file; None if the cell is empty.

    Stops with a clear message if the cell holds something that is not a number.
    """
    text = text.strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"{where}: '{text}' is not a number") from None


def read_bands(path: Path) -> list[DistanceBand]:
    """Distance bands from config/distance_bands.csv, checked before use.

    One DistanceBand per line of the file.
    Stops with a clear message if the file breaks the band rule.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_m", "to_m", "label"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        bands = []
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band_number = to_number(row["band"], where)
            if band_number is None:
                raise ValueError(f"{where}: band is empty")
            bands.append(DistanceBand(
                band=int(band_number),
                from_m=to_number(row["from_m"], where),
                to_m=to_number(row["to_m"], where),
                label=row["label"].strip(),
            ))

    if not bands:
        raise ValueError(f"{path.name}: no bands")
    for number, band in enumerate(bands, start=1):
        where = f"{path.name}, band {band.band}"
        if band.band != number:
            raise ValueError(f"{where}: bands must be numbered 1, 2, 3... in order")
        if band.from_m is None:
            raise ValueError(f"{where}: from_m is empty")
        if number == 1 and band.from_m != 0:
            raise ValueError(f"{where}: the first band must start at 0 m")
        if number > 1 and band.from_m != bands[number - 2].to_m:
            raise ValueError(f"{where}: starts at {band.from_m} m, but the band before ends at {bands[number - 2].to_m} m")
        if number < len(bands) and band.to_m is None:
            raise ValueError(f"{where}: only the last band may have no upper boundary")
        if band.to_m is not None and band.to_m <= band.from_m:
            raise ValueError(f"{where}: to_m must be greater than from_m")
    return bands


def band_for_distance(distance_m: float, bands: list[DistanceBand]) -> int | None:
    """Distance band of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    for band in bands:
        if band.contains(distance_m):
            return band.band
    return None                           # no band: check the band boundaries


def count_by_band(building_bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in building_bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60
```

В `read_bands` графы строки файла по-прежнему читаются квадратными скобками (`row["from_m"]`). Так и должно быть: `row` — словарь, который выдаёт модуль `csv`, а не наш интервал.

### Скрипт проверки

В скрипте проверки меняются четыре строки — те, где он читал графы интервала по-словарному. Теперь `band.to_m`, `band.band`, `band.from_m`, `band.label`. Скрипт проверки целиком:

```python
# Check the LineReach core on test data.
# Run it from the Python Console editor (Run Script) after saving it,
# with the project linereach_lena.qgz open.

import importlib
from pathlib import Path

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
project_folder = Path(QgsProject.instance().homePath())          # .../linereach_lena
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
bands = core.read_bands(bands_file)

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


# Check the input
print(f"bands file: {bands_file.name}, {len(bands)} bands")
for band in bands:
    if band.to_m is None:
        print(f"band {band.band}: from {band.from_m} m and more, {band.label}")
    else:
        print(f"band {band.band}: from {band.from_m} m to {band.to_m} m, {band.label}")
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = core.strip_width(d_el_20kv)
strip_220kv = core.strip_width(d_el_220kv)
strip_400kv = core.strip_width(d_el_400kv)

voltage_kv = core.parse_voltage(voltage_tag)

building_bands = []               # one band per building, in the same order
for distance_m in distances_m:
    band = core.band_for_distance(distance_m, bands)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    building_bands.append(band)

near_count = sum([band is not None and band <= 2 for band in building_bands])
band_counts = core.count_by_band(building_bands)
band_labels = {}                  # band number -> label, from the settings file
for band in bands:
    band_labels[band.band] = band.label

speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = core.segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(building_bands)
print(f"bands as worked out by hand: {building_bands == expected_bands}")
print(f"{near_count} of {len(building_bands)} buildings are closer than 25 m")

print(band_counts)
for band_number in band_labels:
    print(f"band {band_number} ({band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in band_labels])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

## Запускаем

Проект QGIS `linereach_lena.qgz` должен быть открыт. Сохраняем оба файла: ядро и скрипт проверки (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux). Открываем в редакторе скрипт проверки и нажимаем **Run Script**:

```
bands file: distance_bands.csv, 5 bands
band 1: from 0.0 m to 10.0 m, under or beside the conductors
band 2: from 10.0 m to 25.0 m, very close
band 3: from 25.0 m to 50.0 m, close
band 4: from 50.0 m to 100.0 m, near
band 5: from 100.0 m and more, beyond 100 m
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

Теперь, когда ядро в памяти, посмотрим в консоли на интервалы из файла интервалов. Если QGIS успел перезапуститься и консоль не знает `core`, сначала запустим скрипт проверки (**Run Script**): он подключит ядро. Строка с `bands` длинная, она целиком помещается в одну ячейку:

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
bands[0]
```

```
DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')
```

```python
bands[4]
```

```
DistanceBand(band=5, from_m=100.0, to_m=None, label='beyond 100 m')
```

```python
type(bands[0])
```

```
<class 'linereach_core.DistanceBand'>
```

Класс из модуля называется по имени модуля, как мы и ожидали. Правило интервала спрашиваем у самого интервала, на его верхней границе:

```python
bands[1].contains(24.9), bands[1].contains(25.0)
```

```
(True, False)
```

## Проверяем результат вторым способом

**Те же ответы.** Переделка не должна была изменить ни одного числа, только устройство ядра. Сравним 27 строк вывода со строками, которые записали в «Подготовке». Они совпадают построчно. Значит, `contains` считает по тому же правилу, что и прежние условия в `band_for_distance`, а приёмка читает тот же файл интервалов.

**Приёмка на месте.** Испортим файл интервалов, как делали при приёмке: у второго интервала (третья строка файла) поставим нижнюю границу `12` вместо `10` и сохраним. **Run Script** остановится:

```
ValueError: distance_bands.csv, band 2: starts at 12.0 m, but the band before ends at 10.0 m
```

То же сообщение, что и до переделки, только числа теперь читаются через точку. Вернём `10` и сохраним файл.

## Это интересно

В Python объектом является всё, не только наши листы. Число `4.2` — объект класса `float`, текст — класса `str`, список — класса `list`. Поэтому у текста есть методы: `"30000;12000".split(";")` — метод `split` бланка `str`, а `text.strip()` в `to_number` — метод `strip` того же бланка. Все уроки до этого мы пользовались чужими классами. Сегодня впервые напечатали свой.

## Секреты программиста

**Класс для данных, у которых есть правила.** Если в коде одни и те же графы ходят вместе (интервал: номер, от, до, подпись) и про них есть правило, это кандидат в класс. Если это просто набор чисел на один раз, хватит словаря.

**Сначала `@dataclass`.** Для класса, который в основном хранит графы, `@dataclass` короче и честнее ручного `__init__`: графы видны в одном месте, лист показывает себя, сравнение идёт по числам [3].

**Переделка проверяется прежним ответом.** Мы поменяли устройство ядра, а не его ответы. Лучшая проверка такой переделки — те же проверочные числа и тот же вывод, строка в строку. Поэтому выход скрипта проверки и стоит сохранить до правки.

**Скобки в PyQGIS.** Если в ответе видно `<built-in method ...>`, мы забыли скобки после метода.

## Новые термины

| Термин | Что значит |
|---|---|
| class (класс) | бланк: какие графы будут у объекта и какие правила про них |
| object, instance (объект, экземпляр) | заполненный лист, сделанный по классу |
| attribute (атрибут объекта) | графа объекта: `first.from_m`; не путать с атрибутами в таблице атрибутов слоя QGIS |
| method (метод) | функция внутри класса, получает свой объект первым параметром |
| `self` | имя первого параметра метода: сам объект; так принято называть, это не ключевое слово [2] |
| `__init__` | особый метод, который Python вызывает сам при создании объекта |
| `@dataclass` | декоратор модуля `dataclasses`: сам пишет `__init__`, показ и сравнение объекта по графам |
| decorator (декоратор) | строка `@имя` над классом или функцией, которая отдаёт их этой функции на доработку |
| `isinstance` | проверка, по какому классу сделан объект |
| provider (провайдер) | часть QGIS, которая читает данные слоя: файл, веб-сервис, память (`memory`) |

## Возможные ошибки

Все сообщения — из Python 3.12 внутри QGIS 4.4 [1].

**`TypeError: DistanceBand.__init__() takes 4 positional arguments but 5 were given`** — в `def __init__` забыли `self`. Python всё равно подставляет объект первым, и параметров оказывается на один больше, чем написано.

**`TypeError: DistanceBand.contains() takes 1 positional argument but 2 were given`** — в `def contains` забыли параметр `self`. Причина та же: Python подставляет объект первым, и значений приходит на одно больше, чем написано параметров.

**`TypeError: 'DistanceBand' object is not subscriptable`** — интервал читаем по-словарному, `band["to_m"]`. Теперь это `band.to_m`. Так чаще всего бывает в своём коде, который писали до переделки: в задании или в собственном скрипте.

**`AttributeError: 'DistanceBand' object has no attribute 'to_n'. Did you mean: 'to_m'?`** — опечатка в имени графы, `band.to_n`. Python сам подсказывает похожее имя. Сравним с графами класса: `band`, `from_m`, `to_m`, `label`.

**`SyntaxError: multiple statements found while compiling a single statement`** — в одну ячейку консоли вставили две отдельные команды, например строку `x = {}` и цикл `for` под ней. Консоль принимает одну команду за раз: вставим их по очереди.

**`<built-in method name of QgsVectorLayer object at 0x...>`** вместо имени — забыли скобки: `layer.name()`.

**`NameError: name 'dataclass' is not defined`** — в консоли или в ядре нет строки `from dataclasses import dataclass`.

## Проверьте на своих данных

Класс `DistanceBand` от муниципалитета не зависит: он хранит то, что записано в файле интервалов. Если у вашей территории другие границы (в городе, скажем, `0, 5, 15, 30, 60`), поменяйте их в файле интервалов, а не в коде. Запустите скрипт проверки: строки `band ...: from ... m to ... m` покажут новые границы. Строка `bands as worked out by hand` станет `False`, потому что ожидаемые ответы `expected_bands` посчитаны вручную для наших границ. Для новых границ их надо пересчитать вручную по тому же правилу.

## Три вопроса

1. Чем класс отличается от объекта? Ответьте на примере полевого журнала.

:::{dropdown} Ответ
Класс — бланк: какие графы и правила будут у каждого листа. Объект — заполненный лист со своими числами. `DistanceBand` один, а интервалов по нему пять, у каждого свои границы.
:::

2. Почему в вызове `first.contains(4.2)` одно число, а у метода два параметра?

:::{dropdown} Ответ
Первый параметр, `self`, Python подставляет сам: это объект перед точкой, `first`. Вызов значит то же, что `DistanceBand.contains(first, 4.2)`.
:::

3. Зачем правило интервала перенесли из `band_for_distance` в метод `contains`?

:::{dropdown} Ответ
Чтобы правило жило рядом с данными, к которым относится, и было записано в одном месте. `band_for_distance` теперь только перебирает интервалы и спрашивает каждый, а как решать, знает сам интервал. Поменяется правило — поправим одну строку в классе.
:::

## Три задания

1. Добавьте в класс `DistanceBand` метод `width`, который возвращает ширину интервала в метрах, а для последнего интервала, без верхней границы, — `None`. Сохраните ядро, запустите скрипт проверки (он подключит новое ядро) и в консоли получите ширины всех интервалов одной строкой.

:::{dropdown} Ответ
В класс, после `contains`:

```python
    def width(self) -> float | None:
        """Width of the band in metres; None for the last band."""
        if self.to_m is None:
            return None
        return self.to_m - self.from_m
```

В консоли, после **Run Script**:

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
[band.width() for band in bands]
```

```
[10.0, 15.0, 25.0, 50.0, None]
```

Ширины растут от интервала к интервалу: 10, 15, 25 и 50 метров.
:::

2. По таблице 112: сколько записей о происшествиях в Lena за каждый год? Запустите скрипт пролога `scripts/03_09_prologue_numbers.py` (**Run Script**): после него в консоли есть список строк таблицы `rows`. Посчитайте записи по годам словарём и проверьте сумму вторым способом.

:::{dropdown} Ответ
По очереди. Оба цикла — блоки: после последней строки каждого нажимаем **Enter** ещё раз, на пустой строке.

```python
by_year = {}
```

```python
for row in rows:
    if row["Concejo"] == "Lena":
        year = row["Fecha"].split("/")[2]
        by_year[year] = by_year.get(year, 0) + int(row["Número de incidencias"])
```

```python
for year in sorted(by_year):
    print(year, by_year[year])
```

```
2012 1
2013 23
2014 28
2015 37
2016 31
2017 31
2018 98
2019 54
2020 27
2021 45
2022 46
2023 43
2024 43
2025 58
2026 52
```

```python
sum(by_year.values())
```

```
617
```

Сумма по годам равна итогу Lena из скрипта пролога, 617 записей. Строк у Lena меньше, 584: в одной строке бывает несколько записей. Каждая запись учтена ровно в одном году. 2018 год выделяется — 98 записей. Двадцать из них приходятся на один день, 28 октября 2018 года, — день раннего снега из пролога. Сравнивать 2012 и 2013 годы с остальными нельзя: похоже, в первые годы записи вели иначе, а 2012 и 2026 к тому же неполные — таблица начинается 15 июня 2012 года и кончается 19 ноября 2026 года. И это записи о вызовах, а не проверенный ущерб. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
:::

3. Сколько минут ехать 1,5 км по улице класса `residential`? Посчитайте функцией ядра `segment_minutes` и скоростью из словаря скоростей, округлив до десятых. Что ответит функция для класса `footway`, и почему?

:::{dropdown} Ответ
```python
round(core.segment_minutes(1.5, core.road_speeds_kmh.get("residential")), 1)
```

```
1.8
```

1,5 / 50 × 60 = 1,8 минуты. Без `round` Python покажет `1.7999999999999998`: дробь 1,5 / 50 в двоичном виде точно не записывается.

```python
print(core.segment_minutes(1.5, core.road_speeds_kmh.get("footway")))
```

```
None
```

Класса `footway` (пешеходная дорожка) в словаре скоростей нет, `get` возвращает `None`, а `segment_minutes` на `None` честно отвечает `None`. Пожарная машина по пешеходной дорожке не ездит, и считать ей время мы не должны.
:::

## Источники

1. Ответы кода и сообщения об ошибках получены у нас 10.12.2026 в QGIS 4.4.0 (Python 3.12.11, macOS). Адреса объектов (`0x...`) и пути у каждого свои. Ячейки, добавленные позже, выполнены 27.12.2026 в Python 3.13: это чистый Python, и их ответы от версии не зависят.
2. Python Software Foundation, «The Python Tutorial», 9. Classes, 9.3 A First Look at Classes: синтаксис класса, `__init__`, атрибуты, методы, `self` как соглашение. <https://docs.python.org/3/tutorial/classes.html>
3. Python Software Foundation, «dataclasses — Data Classes»: декоратор `@dataclass`, созданные методы `__init__`, показ и сравнение; аннотации типов не проверяются. <https://docs.python.org/3/library/dataclasses.html>
4. Python Software Foundation, «code — Interpreter base classes»: `InteractiveInterpreter`, пространство имён с `__name__ = '__console__'`. <https://docs.python.org/3/library/code.html>
5. QGIS Python API 4.4, класс `QgsProject`, метод `instance()`. <https://qgis.org/pyqgis/4.4/core/QgsProject.html>
6. QGIS Python API 4.4, класс `QgsVectorLayer`: `isValid()`, `name()`, `crs()`, `featureCount()`. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>
7. PyQGIS Developer Cookbook, Using Vector Layers, Memory provider. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/vector.html>
8. Репозиторий книги, эталонные файлы уроков: `code/ch03/03_08_linereach_core.py` и `code/ch03/03_08_check_core.py`. <https://github.com/ElviraGD-lab/field-to-code-pyqgis/tree/main/code/ch03>
