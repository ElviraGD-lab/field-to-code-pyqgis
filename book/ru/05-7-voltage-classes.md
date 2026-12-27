---
title: "Классы напряжения на двух картах"
---

## Где мы остановились

Три карты линий Lena сравнены каждая с каждой, в шести направлениях. Лучше всех совпадают BTN и OpenStreetMap: у 86,9 % длины линий BTN линия OpenStreetMap лежит не дальше 10 метров, в обратную сторону — у 84,4 %. Это сравнение делает скрипт сравнения карт, `scripts/05_06_compare_lines.py`.

Но это одно число на все линии сразу, от деревенской линии на столбах до магистрали 400 кВ. А это разные сети: разные опоры, разная ширина, разные люди их рисуют. Совпадение может сильно зависеть от класса напряжения. Сегодня разделим сравнение по классам.

Для этого обе карты должны говорить о напряжении на одном языке. У BTN напряжение записано кодом класса в поле `tensi_0710`:

| Код | Класс напряжения |
|---|---|
| `01` | меньше 100 кВ |
| `02` | 100–150 кВ |
| `03` | 220 кВ |
| `04` | 400 кВ |

У OpenStreetMap — текстом в поле `voltage`, в вольтах: `"220000"`, а если на опорах несколько цепей, то через точку с запятой: `"30000;12000"`. Переводит этот текст в киловольты функция `parse_voltage` в ядре проекта, `scripts/linereach_core.py`.

Файлы и слои урока:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| `output/lines.gpkg` | **файл линий** | линии в зоне, по слою на источник |
| слои `lines_btn`, `lines_osm` | **слой линий BTN**, **слой линий OSM** | линии двух карт в зоне 1 км |
| `scripts/linereach_core.py` | **ядро** | наши правила на чистом Python; сегодня в нём меняется `parse_voltage` и появляется `voltage_class` |
| `scripts/05_06_compare_lines.py` | **скрипт сравнения карт** | сегодня в нём появляется сравнение по классам |

## Подготовка: два слоя

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

Нужны `lines_btn` и `lines_osm`. Если какого-то нет, запускаем скрипт, который его делает, и сохраняем проект.

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

## Что мы хотим узнать

Насколько BTN и OpenStreetMap совпадают внутри каждого класса напряжения.

Чтобы это посчитать, нужно у каждой точки знать класс её линии. У точек BTN класс уже есть: это код из поля `tensi_0710`. У точек OpenStreetMap есть только текст напряжения в вольтах. Значит, нужен перевод: текст → киловольты → код класса BTN.

На этом пути три места, где можно ошибиться, и по одному кирпичику на каждое:

1. **Что вообще считается линией.** В OpenStreetMap внутри подстанций рисуют провода, которые линиями электропередачи не являются. В сравнение их брать нельзя.
2. **Несколько цепей.** Если на опорах две цепи, линия относится к классу более высокого напряжения. Функция должна взять наибольшее значение, а не первое.
3. **Нечитаемый текст.** Картограф может записать в `voltage` что угодно. Такие значения нужно найти и показать, а не потерять молча.

Новое умение урока: свести две карты к одному языку классов и разделить сравнение по классам. Новый код — в двух слоях: перевод напряжения в класс относится к ядру, на чистом Python; раздел расстояний по классам — к слою QGIS, в скрипт сравнения карт.

Проверка урока: сумма точек по классам равна числу всех точек, а длина каждого класса BTN по точкам совпадает с длиной, посчитанной по самим линиям.

## Данные урока

Новых данных нет: работаем со слоем линий BTN (выпуск 26.06.2026) и слоем линий OSM (данные до 13.12.2026) из файла линий, оба в EPSG:25830. Подписи источников: «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»; «© OpenStreetMap contributors», <https://www.openstreetmap.org/copyright>.

## Картина урока

```text
OSM point                      BTN point
voltage "30000;12000"          tensi_0710 "01"
   | parse_voltage
   v
30.0 kV
   | voltage_class
   v
"01"  ------------------- same language -------------------  "01"
```

Слева точка OpenStreetMap: текст её напряжения проходит через две функции ядра и становится кодом класса. Справа точка BTN: у неё код уже есть. Когда обе точки говорят на одном языке, расстояния можно разложить по классам.

## Кирпичик 1. Провода подстанций: проверяем вход

В OpenStreetMap у линий с тегом `power=line` бывает ещё ключ `line`: значение `busbar` — сборная шина, `bay` — ячейка, которая соединяет входящую цепь со сборными шинами [3]. И то и другое — провода внутри подстанции, а не линии между опорами. Для LineReach study мы записали, что такие провода не берём, а их число называем в отчёте [5]. Запись сделана в журнале регистрации исследования: это файл `docs/OSF-LOG.md` в репозитории LineReach, его ведём мы для своего зарегистрированного исследования. Тому, кто повторяет работу на своих данных без зарегистрированного исследования, вести его не нужно.

Где искать этот ключ? Теги, для которых у слоя нет своего поля, лежат в поле `other_tags` одним текстом. `power` и `voltage` скрипт линий OSM скопировал в отдельные поля, но в `other_tags` они тоже остались. Посмотрим на одну линию:

```python
lines_osm.getFeature(2)["other_tags"]
```

```
'"cables"=>"3","circuits"=>"1","frequency"=>"50","power"=>"line","voltage"=>"132000"'
```

`getFeature(2)` берёт объект слоя по его номеру. Каждый тег записан как `"ключ"=>"значение"`. Значит, у линии с ключом `line` в этом тексте будет кусок `"line"=>`. Посчитаем такие линии:

```python
len([feature for feature in lines_osm.getFeatures() if '"line"=>' in (feature["other_tags"] or "")])
```

```
0
```

Ни одной. Две детали строки:

| Часть | Что делает |
|---|---|
| `'"line"=>' in текст` | есть ли этот кусок внутри текста: `True` или `False` |
| `(feature["other_tags"] or "")` | если поле пустое (`None`), берём пустой текст: у `None` нельзя спросить `in` |

В слое линий OSM Lena нет ни сборных шин, ни ячеек: убирать нечего, и слой не меняется. Запомним, что это проверка входа, а не готовое исключение. Кода, который сам убирал бы такие линии, у нас нет: скрипт линий OSM их не отбрасывает, а инструмент считает по тем слоям линий, которые ему дали. Поэтому для другого муниципалитета этот счёт повторяют до сравнения. Если он не ноль, такие линии убирают из слоя, а их число называют в отчёте; как это сделать, показано в разделе «Проверьте на своих данных».

**Коротко:** провода подстанций в OpenStreetMap отмечены ключом `line`; в Lena их 0, а в другом муниципалитете этот счёт повторяют до сравнения.

## Кирпичик 2. Две цепи: берём наибольшее

Подключим ядро. Покажем консоли папку `scripts` и импортируем модуль:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

Как сейчас работает `parse_voltage` с двумя цепями:

```python
core.parse_voltage("30000;12000")
```

```
30.0
```

```python
core.parse_voltage("12000;30000")
```

```
12.0
```

Та же линия, те же две цепи, но во втором случае мы получили 12 кВ. Функция берёт первое значение, потому что по правилу OpenStreetMap наибольшее пишут первым [4]. Но правило выполняет человек, и если картограф ошибся в порядке, линия 30 кВ уйдёт в класс поменьше. Надёжнее не полагаться на порядок, а взять наибольшее.

Разберём по шагам, как это сделать:

```python
"12000;30000".split(";")
```

```
['12000', '30000']
```

`split(";")` режет текст по точке с запятой: получаем список кусков.

```python
[int(part) for part in "12000;30000".split(";")]
```

```
[12000, 30000]
```

Каждый кусок переводим в целое число: список чисел.

```python
max([int(part) for part in "12000;30000".split(";")])
```

```
30000
```

`max` берёт наибольшее. Порядок больше не важен.

```text
"12000;30000" --split(";")--> ["12000", "30000"] --int()--> [12000, 30000] --max--> 30000 --/1000--> 30.0
```

Теперь исправим само ядро. Откроем `scripts/linereach_core.py` в редакторе консоли (**Open Script…**), найдём функцию `parse_voltage` и заменим её целиком на новую. Сразу после неё допишем вторую функцию, `voltage_class`, о ней — в кирпичике 4. В комментарий об источниках наверху файла, после строки о теге `voltage`, добавим строку об источнике классов. Сохраним файл (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux).

```python
# Voltage classes: BTN specification, class 0710 L, field TENSI_0710 (IGN).
```

```python
def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';'.
    The highest voltage is taken, in whatever order the parts are written.
    Stops with ValueError if a part is not a whole number of volts.
    """
    parts = voltage_tag.split(";")
    return max([int(part) for part in parts]) / 1000


def voltage_class(voltage_kv: float) -> str | None:
    """BTN voltage class (field TENSI_0710) of a voltage in kV.

    BTN specification, class 0710 L: 01 below 100 kV, 02 from 100 to 150 kV,
    03 220 kV, 04 400 kV. None for a voltage that fits no class.
    """
    if voltage_kv < 100:
        return "01"
    elif voltage_kv <= 150:
        return "02"
    elif voltage_kv == 220:
        return "03"
    elif voltage_kv == 400:
        return "04"
    else:
        return None
```

Файл сохранён, но консоль этого не знает:

```python
core.parse_voltage("12000;30000")
```

```
12.0
```

Всё ещё 12. Python прочитал модуль один раз, при `import`, и держит в памяти старую версию. Чтобы он прочитал файл заново, нужен уже знакомый `importlib.reload`:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../linereach_lena/scripts/linereach_core.py'>
```

Путь в ответе у вас будет свой. Теперь проверим три тега:

```python
core.parse_voltage("12000;30000"), core.parse_voltage("30000;12000"), core.parse_voltage("220000")
```

```
(30.0, 30.0, 220.0)
```

В любом порядке 30 кВ, а линия с одной цепью работает как прежде.

**Коротко:** `parse_voltage` теперь берёт наибольшее из всех значений тега; после правки файла ядра модуль перечитываем `importlib.reload(core)`.

## Кирпичик 3. Нечитаемый текст: найти и показать

Что будет, если в теге не число?

```python
core.parse_voltage("medium")
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../linereach_lena/scripts/linereach_core.py", line 76, in parse_voltage
    return max([int(part) for part in parts]) / 1000
                ^^^^^^^^^
ValueError: invalid literal for int() with base 10: 'medium'
```

Функция останавливается: `int` не может сделать число из слова `medium`. Это правильно. Ядро не должно молча придумывать напряжение. А вот тот, кто вызывает ядро для всех линий, должен не останавливаться на первой такой линии, а собрать все нечитаемые значения и показать их.

Для этого у нас есть знакомая пара `try` и `except`: «попробуй; если случится вот такая ошибка, сделай вот это»:

```python
unreadable = []
```

```python
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        try:
            core.parse_voltage(voltage_tag)
        except ValueError:
            unreadable.append(voltage_tag)
```

Цикл вставляем в консоль целиком; после последней строки нажимаем **Enter** ещё раз, на пустой строке.

| Строка | Что делает |
|---|---|
| `if voltage_tag:` | тег не пустой; линии без тега сюда не попадают |
| `try:` | пробуем выполнить то, что ниже |
| `core.parse_voltage(voltage_tag)` | перевод тега в киловольты |
| `except ValueError:` | если перевод остановился с `ValueError` |
| `unreadable.append(voltage_tag)` | запоминаем этот тег и идём дальше |

```python
unreadable
```

```
[]
```

Пустой список: все теги слоя линий OSM Lena читаются. В другом муниципалитете список может оказаться не пустым, и тогда мы увидим каждое такое значение.

**Коротко:** `try` / `except ValueError` ловит остановку функции на одном значении и даёт пройти дальше; нечитаемые теги собираются в список.

## Кирпичик 4. Один язык: код класса

Новая функция ядра `voltage_class` переводит киловольты в код класса BTN. Это то же правило, что в таблице классов BTN [1], записанное через `if` и `elif`:

```text
voltage_kv < 100          -> "01"
voltage_kv <= 150         -> "02"     (from 100 to 150 kV)
voltage_kv == 220         -> "03"
voltage_kv == 400         -> "04"
anything else (e.g. 300)  -> None     (fits no class of BTN)
```

Проверим её на напряжениях, которые есть в слое линий OSM, и на одном, которого в таблице BTN нет:

```python
[core.voltage_class(kv) for kv in [3, 12, 45, 132, 220, 400, 300]]
```

```
['01', '01', '01', '02', '03', '04', None]
```

Всё по таблице, а 300 кВ получает `None`: такого класса у BTN нет, и мы не притворяемся, что он есть.

Теперь соберём весь путь от тега до класса в одну функцию консоли, `class_of_tag`. Она не стоит в ядре, потому что решает, что делать с пустыми и нечитаемыми тегами, а это уже работа с данными слоя:

```python
def class_of_tag(voltage_tag):
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code
```

| Ответ | Когда |
|---|---|
| `"01"`…`"04"` | напряжение прочитано и попало в класс BTN |
| `"no tag"` | тега нет |
| `"unreadable"` | тег есть, но не читается |
| `"other"` | напряжение прочитано, но в классы BTN не попадает |

```python
class_of_tag("132000"), class_of_tag(None), class_of_tag("medium"), class_of_tag("300000")
```

```
('02', 'no tag', 'unreadable', 'other')
```

Все четыре случая. Посчитаем линии OpenStreetMap по классам:

```python
osm_line_classes = {}
```

```python
for feature in lines_osm.getFeatures():
    code = class_of_tag(feature["voltage"])
    osm_line_classes[code] = osm_line_classes.get(code, 0) + 1
```

```python
osm_line_classes
```

```
{'no tag': 39, '02': 8, '03': 5, '01': 75, '04': 5}
```

И линии BTN, у них класс уже готов:

```python
btn_line_classes = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    btn_line_classes[code] = btn_line_classes.get(code, 0) + 1
```

```python
btn_line_classes
```

```
{'01': 43, '03': 3, '02': 6, '04': 5}
```

Обе карты теперь говорят на одном языке, кроме 39 линий OpenStreetMap без тега: их класс неизвестен, и мы держим их отдельной группой.

**Коротко:** `voltage_class` в ядре переводит киловольты в код класса BTN; `class_of_tag` в консоли проходит весь путь от текста тега до кода и называет случаи, где класса нет.

## Кирпичик 5. Расстояния по классам

Точки через 5 метров ставит `native:pointsalonglines` [2]. Каждая точка получает все поля своей линии, поэтому у точки BTN есть `tensi_0710`, а у точки OpenStreetMap — `voltage`:

```python
points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_btn.fields().names()
```

```
['fid', 'id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta', 'distance', 'angle']
```

Поле `tensi_0710` на месте. К полям линии инструмент добавил своё: `distance` — сколько метров от начала линии, `angle` — направление линии в этой точке.

Те же две функции, что в скрипте сравнения карт: ближайшие расстояния через пространственный индекс и доля в пределах:

```python
def nearest_distances(points_layer, lines_layer):
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances
```

```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

`nearest_distances` строит каталог коробок вокруг линий и для каждой точки отвечает расстоянием до ближайшей линии; `share_within` — долей расстояний не больше предела.

Расстояния в обе стороны:

```python
btn_to_osm = nearest_distances(points_btn, lines_osm)
```

```python
osm_to_btn = nearest_distances(points_osm, lines_btn)
```

И классы точек, в том же порядке, в каком функция шла по точкам:

```python
btn_codes = [point["tensi_0710"] for point in points_btn.getFeatures()]
```

```python
osm_codes = [class_of_tag(point["voltage"]) for point in points_osm.getFeatures()]
```

Теперь у нас для каждой карты два списка одной длины: расстояния и классы. Первое расстояние принадлежит первой точке, первый класс — тоже ей. Проверим, что длины совпадают:

```python
len(btn_to_osm), len(btn_codes), len(osm_to_btn), len(osm_codes)
```

```
(44396, 44396, 46258, 46258)
```

```python
btn_codes[0], btn_to_osm[0]
```

```
('01', 33.10699808435468)
```

Первая точка BTN: класс `01`, до ближайшей линии OpenStreetMap 33,1 метра.

Два списка удобно проходить парами. Это делает `zip`: он берёт по одному элементу из каждого списка и складывает их в пару, как зубцы застёжки-молнии:

```python
list(zip(btn_codes, btn_to_osm))[:2]
```

```
[('01', 33.10699808435468), ('01', 28.533175172674913)]
```

Теперь разложим расстояния по классам. Функция:

```python
def split_by_class(distances, codes):
    groups = {}
    for distance, code in zip(distances, codes):
        if code not in groups:
            groups[code] = []
        groups[code].append(distance)
    return groups
```

| Строка | Что делает |
|---|---|
| `groups = {}` | словарь: класс → список расстояний его точек |
| `for distance, code in zip(distances, codes):` | идём парами: расстояние точки и её класс |
| `if code not in groups:` | такого класса в словаре ещё нет |
| `groups[code] = []` | заводим для него пустой список |
| `groups[code].append(distance)` | кладём расстояние в список своего класса |

```python
btn_groups = split_by_class(btn_to_osm, btn_codes)
```

```python
sorted(btn_groups)
```

```
['01', '02', '03', '04']
```

Четыре класса. Печатаем доли:

```python
for code in sorted(btn_groups):
    km = len(btn_groups[code]) * 5 / 1000
    print(f"BTN -> OSM  class {code:10} {km:6.1f} km   within 5 m {share_within(btn_groups[code], 5):.1%}   within 10 m {share_within(btn_groups[code], 10):.1%}")
```

```
BTN -> OSM  class 01          127.0 km   within 5 m 74.4%   within 10 m 78.0%
BTN -> OSM  class 02            4.8 km   within 5 m 80.4%   within 10 m 89.7%
BTN -> OSM  class 03           32.0 km   within 5 m 93.9%   within 10 m 98.6%
BTN -> OSM  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
```

`{km:6.1f}` — число шириной 6 знаков с одним знаком после запятой, чтобы километры встали ровным столбцом.

И в обратную сторону:

```python
osm_groups = split_by_class(osm_to_btn, osm_codes)
```

```python
for code in sorted(osm_groups):
    km = len(osm_groups[code]) * 5 / 1000
    print(f"OSM -> BTN  class {code:10} {km:6.1f} km   within 5 m {share_within(osm_groups[code], 5):.1%}   within 10 m {share_within(osm_groups[code], 10):.1%}")
```

```
OSM -> BTN  class 01          116.6 km   within 5 m 76.2%   within 10 m 80.4%
OSM -> BTN  class 02            2.7 km   within 5 m 69.0%   within 10 m 86.4%
OSM -> BTN  class 03           31.6 km   within 5 m 94.3%   within 10 m 98.8%
OSM -> BTN  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
OSM -> BTN  class no tag       22.2 km   within 5 m 40.3%   within 10 m 44.7%
```

Сведём:

| Класс | BTN → OSM, ≤ 10 м | OSM → BTN, ≤ 10 м | Длина BTN | Длина OSM |
|---|---|---|---|---|
| 01, меньше 100 кВ | 78,0 % | 80,4 % | 127,0 км | 116,6 км |
| 02, 100–150 кВ | 89,7 % | 86,4 % | 4,8 км | 2,7 км |
| 03, 220 кВ | 98,6 % | 98,8 % | 32,0 км | 31,6 км |
| 04, 400 кВ | 99,6 % | 99,6 % | 58,1 км | 58,1 км |
| без тега | — | 44,7 % | — | 22,2 км |

Что видно:

- **Магистрали 220 и 400 кВ на двух картах почти одинаковы**: 98,6–99,6 % в пределах 10 метров в обе стороны, и длины почти совпадают.
- **Расходятся линии меньше 100 кВ**: 78–80 %. А это больше половины всей длины, и это те линии, что идут мимо деревень.
- **Линии OpenStreetMap без тега напряжения совпадают с BTN хуже всех**: 44,7 %. Больше половины их длины на BTN нет. Что это за линии, по числам не сказать; это вопрос для проверки на ортофото.
- **Класс 02 мал**: 4,8 и 2,7 км. Доля на таких длинах меняется от одной линии, её не стоит читать как закономерность.

И одна оговорка к этой таблице. Пару мы считали, если рядом есть любая линия другой карты, какого бы класса она ни была. Там, где линия 30 кВ идёт в одном коридоре с линией 400 кВ, точка линии 30 кВ на одной карте может найти пару в линии 400 кВ на другой, хотя своей линии 30 кВ там нет. Поэтому совпадение по классу 01 может быть завышено. Насколько, мы для Lena не считали; как это проверить, сказано в разделе «Проверьте на своих данных».

Общее число 86,9 % складывалось из очень разных частей. Для магистралей карты взаимозаменяемы, для распределительных линий — нет. Это разведочные числа Lena: по плану LineReach study доказательством они не считаются [5].

**Коротко:** `zip` проходит два списка парами; `split_by_class` раскладывает расстояния по классам точек; совпадение карт сильно зависит от класса.

## Проверяем результат вторым способом

**Ни одна точка не потерялась.** Сумма точек по всем классам должна равняться числу всех точек:

```python
sum(len(btn_groups[code]) for code in btn_groups) == len(btn_to_osm)
```

```
True
```

**Длина класса — по самим линиям.** По точкам класс 01 BTN — 127,0 км. Посчитаем то же по линиям, без точек:

```python
btn_km = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    btn_km[code] = btn_km.get(code, 0) + feature.geometry().length() / 1000
```

```python
{code: round(btn_km[code], 1) for code in sorted(btn_km)}
```

```
{'01': 126.9, '02': 4.8, '03': 32.0, '04': 58.1}
```

126,9 против 127,0 км, остальные классы совпадают до десятых. Разница набегает на концах линий: по точкам каждая из 43 линий класса 01 получает свою длину с точностью до одного шага в 5 метров.

## В скрипт сравнения карт

Добавим в скрипт сравнения карт `scripts/05_06_compare_lines.py` раздел по классам. Что меняется:

- **Ядро подключено:** `import linereach_core as core`. Скрипт лежит в той же папке `scripts`, что и ядро, поэтому строка с `sys.path` в скрипте не нужна.
- **Две функции:** `class_of_tag` и `split_by_class`, такие же, как в консоли, с подсказками типов и описанием.
- **Классы точек:** словарь `codes` — список классов для точек BTN и для точек OpenStreetMap.
- **Новый раздел печати:** для BTN → OSM и OSM → BTN — каждая строка класса.

Откроем скрипт сравнения карт в редакторе и приведём его к такому виду (новые части — функции после `share_within`, словарь `codes` и последний цикл):

```python
# Do the three maps of power lines agree? For each map, the share of its length
# that has a line of another map within 5 m and within 10 m, inside the 1 km zone;
# for BTN and OpenStreetMap also by voltage class.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers lines_btn, lines_osm and lines_ideas in the project.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core


def nearest_distances(points_layer: QgsVectorLayer, lines_layer: QgsVectorLayer) -> list[float]:
    """Distance in metres from every point of points_layer to the nearest line of lines_layer."""
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances


def share_within(distances: list[float], limit: float) -> float:
    """Share of the distances that are not larger than limit."""
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)


def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none."""
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code


def split_by_class(distances: list[float], codes: list[str]) -> dict[str, list[float]]:
    """The distances grouped by the class of their point; both lists in the same order."""
    groups = {}
    for distance, code in zip(distances, codes):
        if code not in groups:
            groups[code] = []
        groups[code].append(distance)
    return groups


# Take the data
layer_names = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
step_m = 5                  # one point every 5 m of line: each point stands for 5 m
tolerances_m = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
target_crs = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(layer_names[name])
    if not found:
        raise ValueError(f"the project has no layer {layer_names[name]}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{layer_names[name]} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]

# Calculate
points = {}
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {
        "INPUT": layers[name],
        "DISTANCE": step_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    km = sum(feature.geometry().length() for feature in layers[name].getFeatures()) / 1000
    print(f"{name}: {layers[name].featureCount()} lines, {km:.1f} km, {points[name].featureCount()} points")

results = {}
for name in layers:
    for other in layers:
        if name != other:
            results[f"{name} -> {other}"] = nearest_distances(points[name], layers[other])

# Check the result
for key in results:
    name = key.split(" -> ")[0]
    if len(results[key]) != points[name].featureCount():
        raise ValueError(f"{key}: {len(results[key])} distances for {points[name].featureCount()} points")

codes = {
    "BTN": [point["tensi_0710"] for point in points["BTN"].getFeatures()],
    "OSM": [class_of_tag(point["voltage"]) for point in points["OSM"].getFeatures()],
}

print("share of the length of the first map that has a line of the second map nearby:")
for key in results:
    shares = [share_within(results[key], limit) for limit in tolerances_m]
    far_km = len([d for d in results[key] if d > max(tolerances_m)]) * step_m / 1000
    print(f"  {key:14} within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}   beyond {max(tolerances_m)} m {far_km:.1f} km")

print("by voltage class (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
for name, other in [("BTN", "OSM"), ("OSM", "BTN")]:
    groups = split_by_class(results[f"{name} -> {other}"], codes[name])
    for code in sorted(groups):
        shares = [share_within(groups[code], limit) for limit in tolerances_m]
        km = len(groups[code]) * step_m / 1000
        print(f"  {name} -> {other}  class {code:10} {km:6.1f} km   within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}")
```

Новое в скрипте, построчно:

| Строка | Что делает |
|---|---|
| `import linereach_core as core` | подключаем ядро, в котором теперь есть `voltage_class` |
| `def class_of_tag(...) -> str:` | функция получает текст тега или `None` и всегда отвечает текстом |
| `codes = {"BTN": [...], "OSM": [...]}` | классы точек каждой карты, в том порядке, в каком идут точки |
| `for name, other in [("BTN", "OSM"), ("OSM", "BTN")]:` | по классам считаем только две карты, у которых классы есть; у IDEAS напряжения нет |
| `groups = split_by_class(results[...], codes[name])` | расстояния нужного направления, разложенные по классам точек |

Сохраняем (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**. Через какое-то время:

```
BTN: 57 lines, 221.8 km, 44396 points
OSM: 132 lines, 231.0 km, 46258 points
IDEAS: 381 lines, 252.5 km, 50693 points
share of the length of the first map that has a line of the second map nearby:
  BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%   beyond 10 m 29.1 km
  BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%   beyond 10 m 40.0 km
  OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%   beyond 10 m 36.1 km
  OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%   beyond 10 m 51.8 km
  IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%   beyond 10 m 69.5 km
  IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%   beyond 10 m 73.8 km
by voltage class (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  BTN -> OSM  class 01          127.0 km   within 5 m 74.4%   within 10 m 78.0%
  BTN -> OSM  class 02            4.8 km   within 5 m 80.4%   within 10 m 89.7%
  BTN -> OSM  class 03           32.0 km   within 5 m 93.9%   within 10 m 98.6%
  BTN -> OSM  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
  OSM -> BTN  class 01          116.6 km   within 5 m 76.2%   within 10 m 80.4%
  OSM -> BTN  class 02            2.7 km   within 5 m 69.0%   within 10 m 86.4%
  OSM -> BTN  class 03           31.6 km   within 5 m 94.3%   within 10 m 98.8%
  OSM -> BTN  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
  OSM -> BTN  class no tag       22.2 km   within 5 m 40.3%   within 10 m 44.7%
```

Первая часть — та же, что была; вторая — то, что мы посчитали сегодня в консоли.

## Это интересно

На одних опорах могут висеть несколько цепей разного напряжения. OpenStreetMap записывает их напряжения в одном теге через точку с запятой [4], а в нашем слое видно, что число цепей картографы пишут ещё и отдельным ключом: у линии номер 2 в `other_tags` стоит `"circuits"=>"1"`. У BTN же одна линия — один код класса. Поэтому «одна линия» на двух картах — не всегда одно и то же: там, где в OpenStreetMap стоит тег `"30000;12000"`, на опорах две цепи, а класс у такой линии один — по наибольшему напряжению.

## Секреты программиста

**На порядок не полагаемся, если можно без него.** Правило «наибольшее первым» выполняют люди, а `max` выполняет Python. Код, который берёт наибольшее сам, не ошибётся, даже когда ошибся картограф.

**Ядро останавливается, вызывающий решает.** `parse_voltage` на слове `medium` честно останавливается. Решение «не останавливаться, а собрать в список» принимает код, который проходит весь слой, через `try` / `except`. Так правило остаётся строгим, а отчёт — полным.

**Перед `zip` — длины обоих списков.** `zip` молча останавливается на конце более короткого списка. Если списки разной длины, часть данных пропадёт без всякой ошибки. Поэтому перед `zip` — `len` обоих.

**После правки модуля — `reload`.** Консоль держит в памяти ту версию модуля, которую прочитала при `import`. Пока не выполнен `importlib.reload`, правка в файле на консоль не действует.

## Новые термины

| Термин | Что значит |
|---|---|
| класс напряжения | группа линий по напряжению; у BTN — коды 01–04 |
| цепь (линии) | одна трёхфазная линия на опорах; на одних опорах их может быть несколько |
| сборная шина, ячейка (`line=busbar`, `line=bay`) | провода внутри подстанции, не линии между опорами |
| `zip(список1, список2)` | пройти два списка парами: первый с первым, второй со вторым |
| `getFeature(номер)` | объект слоя по его номеру |
| `текст in другой_текст` | есть ли первый текст внутри второго: `True` или `False` |

## Возможные ошибки

**После правки ядра `parse_voltage("12000;30000")` всё ещё отвечает `12.0`.** Консоль работает со старой версией модуля. Выполняем `import importlib` и `importlib.reload(core)`. Если и после этого `12.0`, файл ядра не сохранён: сохраняем его в редакторе (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и повторяем `importlib.reload(core)`.

**`ValueError: invalid literal for int() with base 10: 'medium'`** при вызове `core.parse_voltage`. В теге не число. Это не ошибка ядра, а сигнал: такой тег надо показать в отчёте. Вызываем ядро внутри `try` / `except ValueError`, как в кирпичике 3.

**Классов меньше, чем ожидали, и ошибки нет.** Если списки расстояний и классов разной длины, `zip` берёт столько пар, сколько элементов в коротком:

```python
len(list(zip([1, 2, 3], ["a", "b"])))
```

```
2
```

Третий элемент пропал молча. Перед `zip` проверяем длины: `len(btn_to_osm), len(btn_codes)`.

## Проверьте на своих данных

Скрипт сравнения карт по классам работает для любого муниципалитета, если в проекте есть три слоя линий. На своих данных посмотрите на три вещи.

**Нечитаемые теги.** Выполните цикл из кирпичика 3 на своём слое линий OSM. Если список `unreadable` не пустой, это значения, которые картографы записали не по правилу. Каждое стоит открыть на карте OpenStreetMap и понять, что имелось в виду.

**Ложные пары в общих коридорах.** Мы считали пару, если рядом есть любая линия другой карты, какого бы класса она ни была. Но там, где линия 30 кВ идёт в одном коридоре с линией 400 кВ, точка линии 30 кВ на одной карте может найти пару в линии 400 кВ на другой, хотя своей линии 30 кВ там нет. Так совпадение по классу 01 получается завышенным. Чтобы это проверить, считайте пару, только если класс ближайшей линии совпадает с классом точки: для этого индекс строят отдельно по линиям каждого класса. Если доли почти не изменились, общих коридоров на вашей территории мало.

**Провода подстанций.** Выполните на своём слое линий OSM счёт из кирпичика 1. Если ответ не ноль, уберите такие линии до сравнения. Это делает инструмент `native:extractbyexpression`, тот самый, которым скрипт линий OSM отбирает линии по тегам. Условие читается так: значение ключа `line` не `busbar` и не `bay`; `NOT IN` значит «не из этого списка», а `coalesce` подставляет пустой текст линиям, у которых ключа `line` нет, чтобы они остались в отборе:

```python
without_substations = processing.run("native:extractbyexpression", {"INPUT": lines_osm, "EXPRESSION": """coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ('busbar', 'bay')""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
without_substations.featureCount(), lines_osm.featureCount()
```

```
(132, 132)
```

В Lena оба числа равны: убирать нечего. На своих данных разница между ними — это число проводов подстанций; его и называют в отчёте. Сравнение считают уже без них: в ячейках кирпичика 5 вместо слоя `lines_osm` берут `without_substations`. Чтобы так же считал и скрипт сравнения карт, то же условие добавляют в выражение отбора в скрипте линий OSM, рядом с условием про `location=underground`.

## Три вопроса

1. Зачем менять `parse_voltage`, если в Lena единственный тег с двумя цепями, `"30000;12000"`, записан по правилу и функция уже давала 30 кВ?

:::{dropdown} Ответ
Инструмент будет считать 78 муниципалитетов, а правило «наибольшее первым» выполняют люди. Если где-то картограф напишет `"12000;30000"`, старая функция молча отнесёт линию 30 кВ к 12 кВ. Новая берёт наибольшее, и порядок не важен.
:::

2. Почему `voltage_class(300)` отвечает `None`, а не `"04"`?

:::{dropdown} Ответ
У BTN нет класса для 300 кВ: классы 01–04 — это меньше 100, 100–150, 220 и 400 кВ. Отнести 300 кВ к 400 значило бы придумать правило, которого в источнике нет. `None` честно говорит «класса нет», и такая линия попадает в группу `other`, которую видно в отчёте.
:::

3. Общее совпадение BTN → OSM — 86,9 % в пределах 10 метров. Можно ли сказать, что линии у деревень на двух картах совпадают на 87 %?

:::{dropdown} Ответ
Нет. Линии у деревень — это в основном класс 01, меньше 100 кВ, и у них совпадение 78,0 %. Общее число поднимают магистрали 220 и 400 кВ, у которых почти 100 %. Число на все линии сразу скрывает, что для распределительных линий карты расходятся заметно сильнее.
:::

## Три задания

1. Напечатайте для каждого класса BTN долю расстояний до OpenStreetMap в пределах 25 метров.

:::{dropdown} Ответ
```python
for code in sorted(btn_groups):
    print(f"class {code}: within 25 m {share_within(btn_groups[code], 25):.1%}")
```

```
class 01: within 25 m 81.2%
class 02: within 25 m 94.4%
class 03: within 25 m 100.0%
class 04: within 25 m 100.0%
```

Для 220 и 400 кВ в пределах 25 метров пару находит каждая точка. Для класса 01 даже при 25 метрах без пары остаётся почти пятая часть длины.
:::

2. Постройте пространственный индекс по слою линий OSM с сохранением геометрий, найдите ближайшую линию OpenStreetMap к первой точке BTN и сравните её класс с классом самой точки.

:::{dropdown} Ответ
```python
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

```python
first_point = next(points_btn.getFeatures())
```

```python
index_osm.nearestNeighbor(first_point.geometry(), 1)
```

```
[5]
```

```python
class_of_tag(lines_osm.getFeature(index_osm.nearestNeighbor(first_point.geometry(), 1)[0])["voltage"]), first_point["tensi_0710"]
```

```
('01', '01')
```

Ближайшая линия OpenStreetMap — номер 5, класса 01, как и линия BTN этой точки.
:::

3. Посчитайте словарём, сколько линий OpenStreetMap каждого значения поля `power`.

:::{dropdown} Ответ
```python
power_counts = {}
```

```python
for feature in lines_osm.getFeatures():
    power_counts[feature["power"]] = power_counts.get(feature["power"], 0) + 1
```

```python
power_counts
```

```
{'line': 65, 'minor_line': 67}
```
:::

## Источники

1. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN)… Especificaciones»: класс 0710 L «Línea eléctrica», коды поля `TENSI_0710`, с. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (открыто 13.12.2026).
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Points along geometry. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> (открыто 17.12.2026).
3. OpenStreetMap Wiki, «Key:line»: `line=busbar`, `line=bay`. <https://wiki.openstreetmap.org/wiki/Key:line> (открыто 17.12.2026).
4. OpenStreetMap Wiki, «Key:voltage»: вольты, несколько значений через точку с запятой, наибольшее первым. <https://wiki.openstreetmap.org/wiki/Key:voltage> (открыто 14.12.2026).
5. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): план анализа, разделы 8.3, 10 и 11; журнал регистрации `docs/OSF-LOG.md` в репозитории LineReach, запись от 16 декабря 2026 года об исключении `line=busbar` и `line=bay`. <https://doi.org/10.17605/OSF.IO/2CF6X> ; <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
6. Ответы кода получены у нас 17.12.2026 в QGIS 4.4.0 (macOS) на слоях файла линий: BTN выпуска 26.06.2026 и выгрузка OpenStreetMap с данными до 13.12.2026. Ячейки, добавленные позже, выполнены там же 27.12.2026.
