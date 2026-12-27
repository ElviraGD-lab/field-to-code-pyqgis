---
title: "Модуль слоя QGIS: каждая функция на своём месте"
---

## Где мы остановились

Ядро инструмента лежит в папке инструмента `linereach`, рядом с описанием инструмента и настройками. В ядре правила и расчёты, которым не нужна карта: интервалы расстояния, напряжение из тега OpenStreetMap, класс напряжения, скрытие малых клеток таблицы, время на отрезке дороги. У ядра есть тесты: девять проверок, которые одной командой в терминале VS Code отвечают `OK`.

Но в инструменте есть и функции, которым карта нужна. Они пока живут внутри учебных скриптов, каждая в своём: функция поиска муниципалитета по коду — в одном скрипте, функция ближайшей линии — в другом, почти такая же функция — в третьем. Сегодня мы соберём их в одно место и разложим по двум модулям инструмента.

Файлы урока. Новое имя одно:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach/linereach_core.py` | **ядро** | модуль: правила и расчёты без карты |
| `linereach/tests/test_core.py` | **тесты ядра** | проверки функций ядра для терминала |
| `linereach/linereach_qgis.py` | **модуль слоя QGIS** | новый: функции, которые работают со слоями и геометрией QGIS; так мы будем называть его до конца книги |
| `linereach_lena/scripts/04_02_find_municipality.py` | **скрипт поиска муниципалитета** | скрипт с функцией `find_by_code` |
| `linereach_lena/scripts/06_01_distance.py` | **скрипт расстояний** | скрипт с функциями `class_of_tag` и `nearest_line` |
| `linereach_lena/scripts/06_08_line_completeness.py` | **скрипт полноты** | скрипт с функцией `nearest_distance` |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Версия 0.1 готова: её результаты дают учебные скрипты, которые мы запускаем по одному. Сейчас идёт версия 0.2: тот же расчёт должен стать инструментом, который запускается одной кнопкой в панели Processing, с настройками в файлах и отчётом о запуске, и работать в QGIS 3.44 и 4.x [1].

У инструмента два слоя кода [1]. **Ядро** — обычный Python без QGIS; его мы уже перенесли в папку инструмента и проверили тестами. **Слой QGIS** — всё, что читает слои, ищет объекты и мерит геометрию. У ядра есть свой файл, у слоя QGIS его пока нет: его функции разбросаны по скриптам. Сегодня слой QGIS получает свой модуль. Без этого шага инструменту не на что опереться: алгоритм Processing возьмёт функции из двух модулей, а не из скриптов.

## Подготовка

Чтобы Python не взял старую копию модулей, которую помнит с прошлой работы, начнём с чистого QGIS:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS | закрыть QGIS полностью: **QGIS → Quit QGIS** на macOS, **Project → Exit QGIS** на Windows и Linux | окно QGIS закрылось |
| 2 | Finder (Проводник на Windows) | открыть рабочую папку `linereach_lena` и двойным щелчком открыть `linereach_lena.qgz` | открылся проект QGIS со слоями проекта |
| 3 | QGIS | **Plugins → Python Console** | внизу открылась консоль Python |
| 4 | VS Code | **File → Open Folder…** → папка инструмента `linereach` → **Open** | слева список файлов папки инструмента |

Слой муниципалитетов приходит из службы IDEAS по интернету, поэтому интернет нужен.

Первым делом спросим консоль, где лежит папка инструмента. Ответы в этом уроке — наши [6].

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
tool_folder.exists(), (tool_folder / "linereach_core.py").exists()
```

```
(True, True)
```

`project.homePath()` — папка проекта QGIS, то есть рабочая папка `linereach_lena`. `.parent` — папка на уровень выше, общая для рабочей папки и папки инструмента. `/ "linereach"` — папка инструмента. Оба ответа `True`: папка есть, ядро в ней лежит. Если хоть один ответ `False`, значит папка инструмента лежит не рядом с рабочей папкой; её надо переложить так, чтобы обе папки были в одной общей папке.

## Что мы хотим узнать

Как разложить функции, которые сейчас живут в учебных скриптах, по двум модулям инструмента так, чтобы каждая функция была в одном экземпляре и чтобы любой код мог взять её без запуска чужого скрипта.

Картина урока:

```
functions written inside the scripts
   find_by_code        (municipality search script)
   class_of_tag        (distance script)
   nearest_line        (distance script)
   nearest_distance    (completeness script)
        |
        |  one question for each: does it need QGIS?
        v
   no  -> linereach/linereach_core.py   (core)            + a test in tests/test_core.py
   yes -> linereach/linereach_qgis.py   (QGIS layer)      new module
        |
        v
console: sys.path.append(tool folder), import linereach_core, import linereach_qgis
check:   the module gives the same distance and the same voltage class as the distance script
```

Схема читается сверху вниз. Наверху — четыре функции, которые сейчас написаны внутри трёх учебных скриптов. Для каждой задаём один вопрос: нужен ли ей QGIS? Если нет, функция идёт в ядро и получает тест. Если да, функция идёт в новый модуль слоя QGIS. Ниже — как консоль берёт оба модуля: добавляем папку инструмента в список, где Python ищет модули, и пишем `import`. Внизу — проверка: функции из модуля дают те же расстояния и те же классы напряжения, что записал скрипт расстояний.

По шагам:

1. **Какие функции живут в скриптах.** Найдём функции трёх скриптов и решим, куда идёт каждая.
2. **Функция без QGIS — в ядро.** `class_of_tag` переезжает в ядро и получает тест.
3. **Модуль слоя QGIS.** Новый файл с функциями `find_by_code` и `nearest_line`.
4. **Модуль в работе.** Берём его в консоли и проверяем на всех 4183 зданиях.

Новое умение урока — решать, к какому слою инструмента относится функция, и держать каждую функцию в одном модуле. Код урока относится к обоим слоям.

Проверка урока: тесты ядра проходят, а функции модуля на всех зданиях дают те же числа, что записаны в слое расстояний.

## Данные урока

Новых данных нет. Работаем со слоями проекта QGIS в EPSG:25830: слой муниципалитетов (служба WFS IDEAS, Unidades Administrativas; «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0»; límites municipales: Instituto Geográfico Nacional), слой расстояний `buildings_distance` в файле зданий (кадастр, выпуск 21.08.2026; «Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21»), слои линий `lines_btn` (BTN, выпуск 26.06.2026; «Obra derivada de BTN 2026 CC-BY 4.0 ign.es») и `lines_osm` (данные до 13.12.2026; © OpenStreetMap contributors).

## Кирпичик 1. Какие функции живут в скриптах

Функция в Python начинается со слова `def`, и это слово стоит в самом начале строки. Значит, найти все функции файла можно так: прочитать файл построчно и оставить строки, которые начинаются с `def `. Функции есть в нескольких учебных скриптах. Мы берём три из них — те, чьи функции нужны инструменту дальше: поиск объекта по коду, класс напряжения линии и расстояние до ближайшей линии. Функции скрипта площади, скрипта сравнения карт и скрипта итога проверки считают то, что нужно только своему скрипту, — площадь муниципалитета, совпадение карт, итог проверки, — и остаются в нём.

```python
scripts = Path(project.homePath()) / "scripts"
```

```python
for name in ["04_02_find_municipality.py", "06_01_distance.py", "06_08_line_completeness.py"]:
    for line in (scripts / name).read_text(encoding="utf-8").splitlines():
        if line.startswith("def "):
            print(name + ":", line.split("(")[0])
```

Цикл — одна ячейка из четырёх строк. После последней строки нажимаем **Enter** ещё раз, на пустой строке: она говорит консоли, что цикл закончился.

```
04_02_find_municipality.py: def find_by_code
06_01_distance.py: def class_of_tag
06_01_distance.py: def nearest_line
06_08_line_completeness.py: def nearest_distance
```

Разберём цикл:

- `scripts / name` — путь к скрипту в папке `scripts`;
- `.read_text(encoding="utf-8")` — весь текст файла одной строкой;
- `.splitlines()` — тот же текст, разрезанный на строки файла;
- `line.startswith("def ")` — `True`, если строка начинается с `def` и пробела;
- `line.split("(")[0]` — строка, разрезанная по скобкам, и её первая часть, всё до первой скобки: `def` и имя функции без параметров.

Четыре функции в трёх файлах. Почему это плохо, видно на первой же. Функция поиска муниципалитета `find_by_code` написана внутри скрипта поиска муниципалитета. Скрипт площади ею пользуется, но своей копии у него нет. Поэтому скрипт площади работает, только если перед ним в той же сессии QGIS запустили скрипт поиска; иначе он останавливается с `NameError: name 'find_by_code' is not defined`. Это ловушка: правильный код падает только потому, что не запустили другой файл.

Вторая беда — копии. `nearest_distance` в скрипте полноты делает то же самое, что `nearest_line` в скрипте расстояний, только отдаёт одно расстояние без номера линии. Две функции для одного правила однажды разойдутся: поправят одну, забудут другую.

Теперь решим, куда идёт каждая функция. Вопрос один: **нужен ли функции QGIS?** Смотрим на то, с чем она работает:

| Функция | С чем работает | Нужен QGIS? | Куда |
|---|---|---|---|
| `find_by_code` | слой `QgsVectorLayer`, запрос `QgsFeatureRequest`, объект `QgsFeature` | да | модуль слоя QGIS |
| `class_of_tag` | текст тега и функции ядра `parse_voltage`, `voltage_class` | нет | ядро |
| `nearest_line` | пространственный индекс `QgsSpatialIndex` и геометрия | да | модуль слоя QGIS |
| `nearest_distance` | то же, что `nearest_line` | да | не нужна: её ответ — первое число ответа `nearest_line` |

Имена, которые начинаются с `Qgs`, — это классы QGIS: Qgs (QGIS) + Vector + Layer, векторный слой; Qgs + Feature + Request, запрос объектов; Qgs + Feature, объект слоя; Qgs + Spatial + Index, пространственный индекс. Где они есть, функция без QGIS не работает.

**Коротко:** в трёх скриптах четыре функции: одна идёт в ядро, две — в новый модуль слоя QGIS, одна лишняя.

## Кирпичик 2. Функция без QGIS — в ядро

`class_of_tag` получает тег `voltage` из OpenStreetMap — текст вроде `"132000"` или `"30000;12000"` — и отдаёт класс напряжения BTN или причину, почему класса нет:

- `"no tag"` — тега нет или он пустой;
- `"unreadable"` — тег не число вольт, например `"30 kV"`;
- `"other"` — напряжение не подходит ни к одному классу BTN, например 300 кВ;
- иначе — класс BTN: `"01"`, `"02"`, `"03"` или `"04"`.

Карта ей не нужна: она работает с текстом и двумя функциями ядра. Значит, её место в ядре, и там у неё будет тест.

Откроем ядро `linereach_core.py` в VS Code (оно в списке слева) и найдём строку `def to_number(text: str, where: str) -> float | None:`. Прямо перед ней, после функции `voltage_class`, вставим:

```python
def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none.

    "no tag" when the tag is empty, "unreadable" when a part is not a whole number of volts,
    "other" when the voltage fits no BTN class.
    """
    if not voltage_tag:
        return "no tag"
    try:
        code = voltage_class(parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code
```

Между `class_of_tag` и `def to_number`, как и перед `def class_of_tag`, оставим две пустые строки: так в ядре отделены все функции. Сохраним: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux.

Разберём по строкам:

- `voltage_tag: str | None` — тег может быть текстом или `None`: у линии без тега в поле пусто;
- `if not voltage_tag:` — `not` даёт `True` и для `None`, и для пустого текста `""`; в обоих случаях тега по сути нет;
- `try:` и `except ValueError:` — пробуем прочитать напряжение; если `parse_voltage` останавливается с ошибкой `ValueError` (в теге не число), выполняется блок под `except` и функция отвечает `"unreadable"`;
- `voltage_class(parse_voltage(voltage_tag))` — сначала напряжение в кВ, потом его класс; внутри ядра функции ядра вызываются без приставки `core.`, потому что они в том же файле;
- `if code is None:` — `voltage_class` отвечает `None`, если класса нет.

В скрипте расстояний функция вызывала `core.voltage_class` и `core.parse_voltage`. В ядре приставка `core.` не нужна и даже мешает: имени `core` внутри ядра нет.

**Тест.** Функция переехала в ядро — значит, у неё должен быть тест. Откроем тесты ядра `tests/test_core.py` и найдём в классе `TestVoltage` функцию `test_voltage_classes`. После её последней строки, с тем же отступом, что у `def test_voltage_classes`, добавим:

```python
    def test_class_of_tag(self):
        tags = [None, "", "30 kV", "300000", "132000", "30000;12000"]
        expected = ["no tag", "no tag", "unreadable", "other", "02", "01"]
        self.assertEqual([core.class_of_tag(t) for t in tags], expected)
```

Ожидаемые ответы посчитаем по правилу, без функции:

| Тег | Что с ним | Ответ |
|---|---|---|
| `None` | тега нет | `"no tag"` |
| `""` | тег пустой | `"no tag"` |
| `"30 kV"` | не число вольт | `"unreadable"` |
| `"300000"` | 300 кВ, такого класса BTN нет | `"other"` |
| `"132000"` | 132 кВ, от 100 до 150 кВ | `"02"` |
| `"30000;12000"` | две цепи, берём большее: 30 кВ, ниже 100 кВ | `"01"` |

Сохраним тесты и запустим их в терминале VS Code (**View → Terminal**; терминал открывается в папке инструмента). Python берём тот, что внутри QGIS; у нас это `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`, у вашего QGIS имя программы может быть другим:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.001s

OK
```

```{figure} ../images/ch07-02-tests-ok.png
:alt: Терминал VS Code в папке инструмента `linereach`: команда запуска тестов Python'ом из QGIS 4.4, десять строк с `ok`, итог `Ran 10 tests in 0.001s` и `OK`
:width: 80%

Терминал VS Code в папке инструмента `linereach`: команда запуска тестов Python'ом из QGIS 4.4, десять строк с `ok`, итог `Ran 10 tests in 0.001s` и `OK`.
```

Тестов стало десять, новый `test_class_of_tag` прошёл [5]. Время у вас может быть другим. На Windows и Linux тесты запускаются тем Python, с которым установлен QGIS; на нашем компьютере это не проверено.

Теперь проверим ядро в консоли QGIS. Добавим папку инструмента в список, где Python ищет модули, — `sys.path`, — и возьмём ядро прямо оттуда:

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
Path(core.__file__).parent == tool_folder
```

```
True
```

`core.__file__` — путь к файлу, из которого Python взял модуль; его папка — папка инструмента. `str(tool_folder)` нужен потому, что `sys.path` — список строк, а `tool_folder` — путь `Path` [4].

```python
[core.class_of_tag(tag) for tag in [None, "30 kV", "300000", "132000"]]
```

```
['no tag', 'unreadable', 'other', '02']
```

Те же ответы, что в таблице выше.

**Коротко:** функция без QGIS живёт в ядре и проверяется тестом в терминале.

## Кирпичик 3. Модуль слоя QGIS

Две функции, которым нужен QGIS, — `find_by_code` и `nearest_line` — получат свой файл рядом с ядром. Создадим его в VS Code:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | VS Code, список файлов слева | правый щелчок по пустому месту под файлами → **New File…** | появилось поле для имени файла |
| 2 | поле имени | вписать `linereach_qgis.py` и нажать **Enter** | файл открылся пустым справа; в списке он стоит рядом с `linereach_core.py` |
| 3 | файл `linereach_qgis.py` | вписать текст ниже | текст в файле |
| 4 | VS Code | **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux | точка у имени файла на вкладке исчезла: файл сохранён |

Это **модуль слоя QGIS**, так мы будем называть его до конца книги. Как и ядро, он только определяет функции и ничего не печатает.

```python
"""LineReach QGIS layer: functions that work with QGIS layers and geometries.

A module: it only defines functions, and prints nothing.
The rules that need no map live in the core, linereach_core.py, next to this file.
"""

from qgis.core import QgsFeature, QgsFeatureRequest, QgsGeometry, QgsSpatialIndex, QgsVectorLayer


def find_by_code(layer: QgsVectorLayer, code_field: str, code: int) -> QgsFeature:
    """The one feature of the layer whose code field equals the code.

    Stops with a clear message if the layer has no such field,
    or if the code matches no feature or more than one.
    """
    if code_field not in layer.fields().names():
        raise ValueError(f"{layer.name()}: no field {code_field}, the fields are {layer.fields().names()}")
    request = QgsFeatureRequest().setFilterExpression(f'"{code_field}" = {code}')
    found = list(layer.getFeatures(request))
    if len(found) != 1:
        raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
    return found[0]


def nearest_line(index: QgsSpatialIndex, geometry: QgsGeometry) -> tuple[float, int]:
    """Distance in metres from geometry to the nearest line of the index, and the id of that line.

    The index must store the geometries of the lines (flag FlagStoreFeatureGeometries),
    and the geometry must be in the same projected CRS as the lines.
    """
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])
```

Разберём файл сверху вниз.

**Описание модуля.** Текст в тройных кавычках в начале файла — описание модуля: что в нём лежит и где лежит остальное.

**Строка `from qgis.core import …`.** В консоли QGIS классы `QgsVectorLayer`, `QgsFeatureRequest` и другие известны сразу: консоль сама загружает их при запуске. Файл модуля консоли не принадлежит. Когда Python берёт модуль через `import`, он выполняет его файл с чистого листа, и там известно только то, что файл загрузил сам. Без этой строки Python остановился бы уже на `import linereach_qgis`, с `NameError: name 'QgsVectorLayer' is not defined`: подсказки типов в первой строке функции он читает сразу, когда выполняет строку `def`. `qgis.core` — часть QGIS со слоями, объектами, геометрией; из неё берём пять классов, которые нужны двум функциям.

**`find_by_code`.** Ищет в слое один объект по коду. Параметры:

| Параметр | Что это | Пример |
|---|---|---|
| `layer` | слой, где ищем | слой муниципалитетов |
| `code_field` | имя поля с кодом | `"CODIGO_INE"` |
| `code` | код | `33033` — Lena |

Внутри три правила:

1. `if code_field not in layer.fields().names():` — если такого поля в слое нет, остановиться и перечислить поля, которые есть. `layer.fields().names()` — список имён полей слоя.
2. `QgsFeatureRequest().setFilterExpression(…)` — запрос объектов слоя с условием на языке выражений QGIS, как в окне **Select by Expression**. Условие получается из f-строки: для поля `CODIGO_INE` и кода `33033` это `"CODIGO_INE" = 33033` [3]. Имя поля стоит в двойных кавычках — так выражения QGIS отличают поле от текста. `layer.getFeatures(request)` отдаёт объекты, подходящие под условие; `list(…)` собирает их в список.
3. `if len(found) != 1:` — если подошло ноль объектов или больше одного, остановиться: функция обещает ровно один объект. Иначе отдать его, `found[0]`.

**`nearest_line`.** Расстояние от геометрии до ближайшей линии и номер этой линии. Параметры:

| Параметр | Что это |
|---|---|
| `index` | пространственный индекс `QgsSpatialIndex` по слою линий, который хранит и геометрии линий |
| `geometry` | геометрия здания `QgsGeometry` в той же системе координат, что и линии |

Внутри две строки:

1. `index.nearestNeighbor(geometry, 1)` — индекс отдаёт номер ближайшей линии. Индекс сравнивает прямоугольники вокруг геометрий, а не сами геометрии, поэтому при равенстве он может отдать несколько номеров; число `1` — сколько ближайших мы просим.
2. `min([(расстояние, номер) for line_id in ids])` — для каждого номера настоящее расстояние `index.geometry(line_id).distance(geometry)` и сам номер; `min` по парам выбирает пару с самым маленьким расстоянием. Функция отдаёт эту пару: `tuple[float, int]` — два значения, число с точкой и целое.

Расстояние от геометрии до геометрии `distance` мерится в единицах системы координат. В EPSG:25830 это метры, поэтому важно, чтобы здания и линии были в одной метрической системе: так и написано в описании функции.

Расчёт в функциях переписан слово в слово из скриптов. Изменились две вещи, и обе в `nearest_line`. У параметра `geometry` появилась подсказка типа `QgsGeometry`: в скрипте её не было, а в модуле инструмента подсказка должна быть у каждого параметра, чтобы по первой строке функции было видно, что она принимает. И описание функции стало длиннее на две строки: про флаг индекса и про систему координат.

**Коротко:** модуль слоя QGIS — файл рядом с ядром; он сам загружает нужные классы QGIS и держит функции, которым нужна карта.

## Кирпичик 4. Модуль в работе

Папка инструмента уже в списке `sys.path`, поэтому модуль слоя QGIS берётся так же, как ядро:

```python
import linereach_qgis
```

```python
Path(linereach_qgis.__file__).parent == tool_folder
```

```
True
```

Модуль взят из папки инструмента. Пишем его полное имя без сокращения: в коде сразу видно, из какого модуля функция.

**Поиск муниципалитета.** Возьмём слой муниципалитетов и найдём Lena по коду INE:

```python
municipalities = project.mapLayersByName("municipalities")[0]
```

```python
municipalities.isValid(), municipalities.featureCount()
```

```
(True, 78)
```

```python
lena = linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 33033)
```

```python
lena["CONCEJO"], lena["CODIGO_INE"]
```

```
('LENA', 33033)
```

Слой загружен, в нём все 78 муниципалитетов Asturias, и функция нашла Lena. Название в поле `CONCEJO` записано заглавными буквами — так его хранит служба.

Главное здесь не ответ, а то, чего мы не делали: мы не запускали скрипт поиска муниципалитета. Функция пришла из модуля. Ловушка с `NameError: name 'find_by_code' is not defined` больше не грозит никакому новому коду: каждый, кому нужна функция, берёт её из модуля сам.

Посмотрим, как функция ведёт себя с кодом, которого нет:

```python
linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 99999)
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File "/Users/<name>/linereach/linereach_qgis.py", line 21, in find_by_code
    raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
ValueError: municipalities: 0 features with CODIGO_INE = 99999, expected exactly 1
```

Сообщение ошибки теперь показывает и файл модуля, и строку в нём: ошибка пришла из `linereach_qgis.py`, строка 21. Если бы функция молча отдала пустой ответ, следующий шаг упал бы где-то дальше с непонятной ошибкой.

**Ближайшая линия.** Возьмём слой расстояний `buildings_distance` — в нём у каждого жилого здания поле `distance_m`, расстояние до ближайшей линии BTN или OpenStreetMap, — и два слоя линий. Перед пространственным шагом спросим системы координат:

```python
buildings = project.mapLayersByName("buildings_distance")[0]
```

```python
lines = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm"]}
```

```python
[(layer.name(), layer.crs().authid()) for layer in [buildings, *lines.values()]]
```

```
[('buildings_distance', 'EPSG:25830'), ('lines_btn', 'EPSG:25830'), ('lines_osm', 'EPSG:25830')]
```

Все три слоя в EPSG:25830, в метрах. `*lines.values()` вставляет оба слоя линий из словаря в список прямо за слоем зданий. Строим по пространственному индексу на каждый слой линий; флаг `FlagStoreFeatureGeometries` велит индексу хранить сами геометрии линий, без него `index.geometry(line_id)` ничего не отдаст:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in lines.items()}
```

Сначала одно здание руками — первое в слое:

```python
building = next(buildings.getFeatures())
```

```python
[round(linereach_qgis.nearest_line(index[name], building.geometry())[0], 2) for name in index], round(building["distance_m"], 2)
```

```
([62.85, 15.7], 15.7)
```

До ближайшей линии BTN 62,85 м, до ближайшей линии OpenStreetMap 15,7 м. Меньшее из двух — 15,7 м, и ровно это записано в поле `distance_m`. `[0]` после вызова берёт первое значение пары — расстояние; номер линии здесь не нужен.

## Проверяем результат вторым способом

Одно здание совпало. Теперь все: для каждого здания найдём расстояние функцией модуля и сравним с полем `distance_m`, которое записал скрипт расстояний. Это проверка, устроенная иначе: поле считал скрипт своей копией функции, а теперь считает модуль.

```python
differences = []
```

```python
for f in buildings.getFeatures():
    distance = min(linereach_qgis.nearest_line(index[name], f.geometry())[0] for name in index)
    differences.append(abs(distance - f["distance_m"]))
```

Цикл — одна ячейка из трёх строк. После последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
len(differences), max(differences)
```

```
(4183, 0.004999104114972397)
```

Все 4183 жилых здания, и самое большое расхождение — 0,004999 м, меньше пяти миллиметров. Откуда оно? Поле `distance_m` хранит расстояние с двумя знаками после запятой, то есть до сантиметра. При округлении до сантиметра число сдвигается самое большее на полсантиметра, 0,005 м. Значит, все расхождения — это округление поля, а не разница в расчёте:

```python
max(differences) <= 0.005
```

```
True
```

Так же проверим перенесённую в ядро `class_of_tag`. У зданий, чья ближайшая линия из OpenStreetMap, скрипт расстояний записал класс напряжения этой линии в поле `voltage_class`. Найдём ближайшую линию OpenStreetMap функцией модуля, возьмём её тег `voltage`, посчитаем класс функцией ядра и сравним:

```python
mismatches = 0
```

```python
osm_buildings = 0
```

```python
for f in buildings.getFeatures():
    if f["line_source"] == "OSM":
        osm_buildings += 1
        line_id = linereach_qgis.nearest_line(index["osm"], f.geometry())[1]
        if core.class_of_tag(lines["osm"].getFeature(line_id)["voltage"]) != f["voltage_class"]:
            mismatches += 1
```

Цикл — одна ячейка из шести строк. После последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
osm_buildings, mismatches
```

```
(1939, 0)
```

У 1939 зданий ближайшая линия из OpenStreetMap, и ни у одного класс не разошёлся. `[1]` после вызова берёт второе значение пары — номер линии; `lines["osm"].getFeature(line_id)` достаёт саму линию по номеру, `["voltage"]` — её тег.

Функции переехали и считают так же, как в скриптах.

Осталось дописать новый файл в описание инструмента. В `README.md` в таблицу файлов, после строки `linereach_core.py`, добавим:

```
| `linereach_qgis.py` | the QGIS layer: functions that work with layers and geometry |
```

Сохраним и запишем сделанное в историю — рабочий круг git в терминале VS Code. Сначала `git status` и `git diff`, потом:

```
git add linereach_qgis.py linereach_core.py tests/test_core.py README.md
git commit -m "QGIS layer module; class_of_tag in the core with its test"
git push
```

Учебные скрипты мы не трогаем: это записи пройденных шагов, и они работают как раньше со своими копиями функций. Весь новый код инструмента берёт функции только из двух модулей.

## Это интересно

Сам QGIS устроен так же. Его библиотека для Python поделена на модули: `core`, `gui`, `analysis`, `server`, `processing` и `_3d` [2]. В `core` — слои, объекты, геометрия, отрисовка карты; в `gui` — то, что живёт в окне программы: инструменты карты, таблица атрибутов. Поэтому мы и пишем `from qgis.core import …`: нашим функциям нужны слои и геометрия, а окно программы — нет.

## Секреты программиста

**Один вопрос раскладывает код.** «Нужен ли этому коду QGIS?» — по ответу функция идёт в ядро или в модуль слоя QGIS. Ядро проверяется тестами за доли секунды без QGIS; поэтому всё, что можно сделать без QGIS, делаем без него.

**Функция живёт в одном месте.** Как только функция нужна второму файлу, её место — модуль, а не копия. Копии расходятся, а ошибку, найденную в одной копии, исправляют только в ней.

**Модуль загружает сам всё, что ему нужно.** Консоль QGIS загружает классы QGIS заранее, а модуль, взятый через `import`, видит только то, что загрузил сам. Код, который работает в консоли, но падает из модуля с `NameError`, почти всегда забыл строку `import`.

**Подсказки типов у каждого параметра.** `geometry: QgsGeometry` ничего не меняет в расчёте, но по первой строке функции видно, что ей передавать.

## Новые термины

| Термин | Что значит |
|---|---|
| модуль слоя QGIS, `linereach_qgis.py` | файл в папке инструмента с функциями, которым нужны слои и геометрия QGIS |

Остальные имена урока уже встречались и разобраны в тексте заново: `sys.path`, `__file__`, `try` и `except`, `from qgis.core import …`, `QgsFeatureRequest`, `QgsSpatialIndex`.

## Возможные ошибки

**`ModuleNotFoundError: No module named 'linereach_qgis'`** — папку инструмента не добавили в `sys.path` или файл назван иначе. Проверяем `tool_folder.exists()` и имя файла в списке VS Code.

**`NameError: name 'QgsVectorLayer' is not defined` на строке `import linereach_qgis`** — в модуле нет строки `from qgis.core import …` или в ней пропущен класс. Сообщение показывает файл `linereach_qgis.py` и строку с `def`, где класс понадобился.

**`AttributeError: module 'linereach_core' has no attribute 'class_of_tag'`** — Python помнит ядро, загруженное до правки. Закрываем QGIS, открываем проект заново и повторяем `sys.path.append` и `import`.

**`NameError: name 'core' is not defined` при вызове `core.class_of_tag`** — внутри ядра в `class_of_tag` написано `core.voltage_class`; в ядре функции ядра вызываются без приставки `core.`.

**`IndexError: list index out of range` после `mapLayersByName(...)[0]`** — в проекте нет слоя с таким именем. Проверяем, что открыт проект `linereach_lena.qgz`, а в панели **Layers** есть `municipalities`, `buildings_distance`, `lines_btn` и `lines_osm`.

## Проверьте на своих данных

**Свой муниципалитет.** `find_by_code` работает с любым слоем, где код объекта — целое число: достаточно передать слой, имя поля с кодом и код. С кодом из букв и цифр, как кадастровый номер, функция в таком виде не сработает: текст в выражении QGIS пишется в одинарных кавычках, а функция их не ставит.

**Свои функции.** Если вы дописали в свой скрипт функцию, задайте ей тот же вопрос: нужен ли ей QGIS? Если нет — её место в ядре, рядом с тестом; если да — в модуле слоя QGIS.

**Свои слои линий.** `nearest_line` работает с любым слоем линий в метрической системе координат: например, с данными сетевой компании. Достаточно построить по нему индекс с флагом `FlagStoreFeatureGeometries`.

## Три вопроса

1. Почему `class_of_tag` ушла в ядро, а `find_by_code` — в модуль слоя QGIS?

:::{dropdown} Ответ
`class_of_tag` работает только с текстом тега и функциями ядра; QGIS ей не нужен, и в ядре её можно проверять тестами без QGIS. `find_by_code` работает со слоем, запросом и объектом QGIS — без QGIS она не может.
:::

2. Почему в модуле слоя QGIS нужна строка `from qgis.core import …`, хотя в консоли те же классы известны без неё?

:::{dropdown} Ответ
Консоль загружает классы QGIS сама при запуске, но модуль ей не принадлежит. Через `import` Python выполняет файл модуля с чистого листа, и в нём известно только то, что файл загрузил сам.
:::

3. Расхождение между функцией модуля и полем `distance_m` — 0,004999 м. Почему это не ошибка?

:::{dropdown} Ответ
Поле хранит расстояние до сантиметра. Округление до сантиметра сдвигает число самое большее на полсантиметра, 0,005 м. Расхождение меньше этого — значит, это округление поля, а расчёт тот же.
:::

## Три задания

1. Найдите функцией модуля слоя QGIS муниципалитет с кодом INE 33044 и выведите его название из поля `CONCEJO`.

:::{dropdown} Ответ
```python
linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 33044)["CONCEJO"]
```

```
'OVIEDO'
```
:::

2. Какой класс BTN у тегов `"20000;20000"` и `"110000"`? Сначала по правилу, потом функцией ядра.

:::{dropdown} Ответ
`"20000;20000"` — две цепи по 20 кВ, большее 20 кВ, ниже 100 кВ: `"01"`. `"110000"` — 110 кВ, от 100 до 150 кВ: `"02"`.

```python
core.class_of_tag("20000;20000"), core.class_of_tag("110000")
```

```
('01', '02')
```
:::

3. Сколько жилых зданий в слое расстояний стоят ближе 10 м к линии? Посчитайте списком с условием.

:::{dropdown} Ответ
```python
len([f for f in buildings.getFeatures() if f["distance_m"] < 10])
```

```
53
```

53 жилых здания. Это разведочное число Lena.
:::

## Источники

1. LineReach, задание `docs/SPEC.md`, раздел 8 (два слоя кода: ядро без QGIS и слой QGIS), и план версий `docs/ROADMAP.md`, версия 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Python API 4.4, содержание: модули `core`, `gui`, `analysis`, `server`, `processing`, `_3d`. <https://qgis.github.io/pyqgis-api-docs-builder/4.4/> (открыто 24.12.2026).
3. QGIS Python API 4.4: `QgsFeatureRequest` <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> ; `QgsSpatialIndex` <https://qgis.org/pyqgis/4.4/core/QgsSpatialIndex.html> ; `QgsGeometry` <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
4. Python 3.12: `sys.path` <https://docs.python.org/3.12/library/sys.html#sys.path> ; инструкция `try` <https://docs.python.org/3.12/reference/compound_stmts.html#the-try-statement>
5. Python 3.12, модуль `unittest`. <https://docs.python.org/3.12/library/unittest.html>
6. Ответы получены у нас 24.12.2026: консоль — QGIS 4.4.0 (macOS) на слоях проекта (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026; слой муниципалитетов службы IDEAS); тесты — Python 3.12.11 из QGIS 4.4.0 в терминале VS Code.
