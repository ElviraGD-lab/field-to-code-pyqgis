---
title: "Инструмент становится плагином"
---

## Где мы остановились

LineReach — это папка `linereach`: ядро с правилами, модуль слоя QGIS, модуль алгоритма с алгоритмом «Distance to power lines» и группой LineReach. Чтобы алгоритм появился в панели Processing Toolbox, мы каждый раз делали в консоли четыре шага: добавляли папку инструмента в `sys.path`, импортировали модуль алгоритма, создавали группу и отдавали её реестру Processing. Закрыли QGIS — группа исчезла, и в следующий раз всё сначала.

Для нас это терпимо. Для инженера сетевой компании или пожарной службы — нет: он не будет открывать консоль. Ему нужен один файл, который ставится через меню QGIS, после чего инструмент просто есть. В QGIS такой способ один: **плагин**.

Сегодня папка инструмента станет плагином. Расчёт при этом не меняется ни на одну строку, и в конце мы это проверим: тот же алгоритм, поставленный плагином, должен дать те же числа в QGIS 4.4 и в QGIS 3.44.

Файлы урока. Новых имён шесть:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach/metadata.txt` | **файл описания плагина** | новый файл: имя, версия, для каких версий QGIS |
| `linereach/__init__.py` | **файл пакета** | новый файл: делает папку пакетом Python и отдаёт QGIS плагин |
| `linereach/linereach_plugin.py` | **модуль плагина** | новый файл: класс, который добавляет группу LineReach и убирает её |
| `linereach_lena/output/linereach.zip` | **архив плагина** | новый файл: папка инструмента одним файлом, его и ставят в QGIS |
| `output/run_report_plugin_qgis44.txt`, `output/run_report_plugin_qgis344.txt` | **отчёты о запуске из плагина** | отчёты двух запусков: в QGIS 4.4 и в QGIS 3.44 |
| `output/distances_plugin_qgis344.gpkg` | **слой зданий из QGIS 3.44** | результат запуска в QGIS 3.44, сохранённый в файл для сравнения |

Два файла сегодня правим:

| Файл | Что в нём меняется | Где в уроке |
|---|---|---|
| модуль алгоритма `linereach/linereach_algorithm.py` | три правки: новая строка импорта, импорт соседних модулей, версия | кирпичик 4 |
| `linereach/README.md` | три новые строки таблицы файлов и новый раздел об установке | кирпичик 5 |

Ядро `linereach_core.py` и модуль слоя QGIS `linereach_qgis.py` сегодня не трогаем.

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. В задании инструмента о платформе сказано: алгоритм Processing, упакованный как плагин, без зависимостей Python сверх самого QGIS, для QGIS 3.44 и 4.x [1]. Алгоритм у нас есть, в двух версиях QGIS он проверен. Упаковки нет.

Сегодня в плагин попадает то, что уже есть в папке инструмента: один алгоритм, расстояние и интервал. Время доезда, срочность, участки линий и сетка пока считаются скриптами в рабочей папке `linereach_lena`; алгоритмами они станут следующим шагом, и тогда будет готова версия 0.4. Поэтому версия у плагина сегодня — `0.4.dev0`: работа на пути к 0.4.

## Подготовка

**QGIS 4.4 открываем заново.** Если QGIS открыт и в этом сеансе мы уже регистрировали группу LineReach из консоли, закроем QGIS и откроем снова, с проектом `linereach_lena.qgz`. Сегодня группу должен добавить плагин, и вторая группа с тем же именем ему помешает.

**QGIS 3.44** стоит рядом с 4.4 с тех пор, как мы проверяли модуль алгоритма в двух версиях. Он понадобится в кирпичике 8.

**Папка инструмента чистая.** В терминале VS Code, из папки `linereach`:

```
git status
```

В ответе должно быть `nothing to commit, working tree clean`. Архив плагина мы соберём из истории Git, поэтому важно знать, что в папке нет забытых правок.

## Что мы хотим узнать

Что нужно добавить в папку инструмента, чтобы QGIS сам находил LineReach, включал его при запуске и выключал по галочке, — и считает ли плагин то же самое, что считал модуль из консоли.

Картина урока:

```
linereach/                      папка инструмента, репозиторий Git
  metadata.txt                  кто это и для каких версий QGIS
  __init__.py                   classFactory(iface) -> объект плагина
  linereach_plugin.py           initProcessing, initGui, unload
  linereach_algorithm.py        группа LineReach и алгоритм
  linereach_qgis.py, linereach_core.py, config/
        |
        |  git archive
        v
linereach_lena/output/linereach.zip
        |
        |  QGIS: Plugins -> Install from ZIP
        v
<папка профиля QGIS>/python/plugins/linereach/     копия, с ней работает QGIS
        |
        v
Processing Toolbox: LineReach -> Distance to power lines
```

Схема читается сверху вниз. В папке инструмента появляются три новых файла. Из записанного в Git состояния папки собирается один файл — архив. QGIS распаковывает архив в свою папку плагинов и дальше работает с этой копией. При каждом запуске QGIS сам добавляет группу LineReach в панель Processing Toolbox.

Восемь кирпичиков:

1. **Что QGIS называет плагином.** Папка, два обязательных файла, пять действий QGIS.
2. **Файл описания.** `metadata.txt` и как его читает Python.
3. **Пакет и плагин.** `__init__.py` и модуль плагина.
4. **Модуль алгоритма внутри пакета.** Импорт соседей и версия в одном месте.
5. **Запись и архив.** Тесты, README, коммит, `git archive`.
6. **Установка в QGIS 4.4.** Из ZIP; включить и выключить.
7. **Запуск из плагина.** Сверка с прежним отчётом.
8. **QGIS 3.44.** Тот же архив, то же сравнение.

Проверка урока: у всех 4183 зданий расстояние, интервал и источник линии из плагина в QGIS 3.44 и 4.4 совпадают; итог по интервалам тот же, что был до упаковки: 53, 175, 395, 950 и 2610.

## Данные урока

Новых данных нет. Алгоритм считает на тех же слоях проекта `linereach_lena.qgz`: жилые здания `residential_buildings` (4183) и линии `lines_btn` и `lines_osm` [6, 7, 8].

## Кирпичик 1. Что QGIS называет плагином

Плагин Python для QGIS — это папка. Она лежит в папке плагинов пользователя: внутри папки профиля QGIS, по пути `python/plugins`. Каждая папка там — один плагин, и имя папки — это имя, под которым QGIS и Python его знают. В папке обязаны быть два файла: `metadata.txt` и `__init__.py` [2].

Что QGIS делает с такой папкой, записано в его собственном коде [4]. Действий пять:

| № | Когда | Что делает QGIS | Что для этого нужно в папке |
|---|---|---|---|
| 1 | при запуске | читает `metadata.txt` каждой папки: имя, версию, границы версий QGIS | файл `metadata.txt` |
| 2 | если плагин включён | импортирует папку как пакет Python: `import linereach` | файл `__init__.py` |
| 3 | сразу после импорта | вызывает функцию пакета `classFactory(iface)` и запоминает объект, который она вернула | функция `classFactory` в `__init__.py` |
| 4 | следом | вызывает у этого объекта метод `initGui()` | класс с методом `initGui` |
| 5 | когда плагин выключают или QGIS закрывают | вызывает у объекта метод `unload()` | метод `unload` |

`iface` — тот самый объект окна QGIS, через который с окном говорит консоль. QGIS передаёт его плагину, чтобы плагин мог добавлять кнопки и меню. Нам кнопки не нужны: LineReach живёт в панели Processing Toolbox.

Сравним с тем, что мы делали руками:

| Наши шаги в консоли | Кто делает это в плагине |
|---|---|
| `sys.path.append(str(tool_folder))` | QGIS: папка плагинов уже в `sys.path` |
| `import linereach_algorithm` | QGIS импортирует пакет `linereach`, а пакет — свои модули |
| `provider = linereach_algorithm.LineReachProvider()` | метод `initProcessing` класса плагина |
| `registry.addProvider(provider)` | он же |

Ни одного нового расчёта. Плагин — это способ сказать QGIS: «вот что сделать при запуске и вот что убрать при выключении».

У папки профиля есть одна особенность, которая сегодня важна: у QGIS 3 и QGIS 4 она разная. Плагин, поставленный в QGIS 4.4, в QGIS 3.44 не появится, и наоборот. Ставить будем дважды.

Убедимся, что сейчас группы LineReach в QGIS нет. В консоли QGIS 4.4:

```python
registry = QgsApplication.processingRegistry()
```

```python
registry.providerById("linereach") is None
```

```
True
```

`providerById` ищет в реестре Processing группу по её короткому имени; `None` значит, что такой группы нет. QGIS только что открыт, из консоли мы ничего не регистрировали.

**Коротко:** плагин — папка в папке плагинов профиля с двумя обязательными файлами; QGIS читает описание, импортирует папку, получает объект плагина из `classFactory` и вызывает у него `initGui` при включении и `unload` при выключении.

## Кирпичик 2. Файл описания: `metadata.txt`

Начнём с файла, который QGIS читает первым.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | VS Code, список файлов слева | щелчок по папке `linereach`, затем кнопка **New File…** | появилось поле имени |
| 2 | поле имени | вписать `metadata.txt` и нажать **Enter** | файл открылся пустым справа; в списке он стоит рядом с `linereach_core.py` |
| 3 | файл `metadata.txt` | вписать текст ниже и сохранить | текст в файле |

```ini
[general]
name=LineReach
description=Residential buildings near overhead power lines, and how long help takes to reach them
about=For one municipality: the distance from every residential building to the nearest overhead power line, the distance band and a run report. Everything that depends on the place is an input. The tool measures consequences, not the probability of a line failure.
version=0.4.dev0
qgisMinimumVersion=3.44
qgisMaximumVersion=4.99
author=Elvira Gayanova
email=204414890+ElviraGD-lab@users.noreply.github.com
repository=https://github.com/ElviraGD-lab/linereach
tracker=https://github.com/ElviraGD-lab/linereach/issues
hasProcessingProvider=yes
```

В строках `author`, `email`, `repository` и `tracker` пишем своё имя, свой адрес и свой репозиторий. Каждая запись занимает одну строку, какой бы длинной она ни была: `about` — одна строка.

| Строка | Что она говорит | Обязательна [2] |
|---|---|---|
| `[general]` | название раздела; QGIS ищет записи именно в разделе `general` | да |
| `name` | имя плагина, как его увидит человек в окне Plugins | да |
| `description` | одна короткая фраза о плагине | да |
| `about` | подробнее: что делает и чего не делает | да |
| `version` | версия плагина; у нас `0.4.dev0`, работа на пути к 0.4 | да |
| `qgisMinimumVersion` | самая старая версия QGIS, в которой плагин работает | да |
| `qgisMaximumVersion` | самая новая | нет, но нам нужна, см. ниже |
| `author`, `email` | кто автор и куда ему писать; мы взяли адрес, который GitHub даёт вместо личной почты | да |
| `repository` | где лежит код | да |
| `tracker` | куда сообщать об ошибках | нет |
| `hasProcessingProvider` | «у плагина есть алгоритмы Processing» [3]; для таких плагинов в коде QGIS есть отдельный вызов `initProcessing`, который загружает одни алгоритмы, без окна [4] | нет |

Какие записи обязательны, сказано в таблице записей документации QGIS [2]; `qgisMaximumVersion`, `tracker` и `hasProcessingProvider` в ней необязательные.

**Границы версий.** QGIS сравнивает свою версию с двумя границами и включает плагин, только если она между ними: 3.44 ≤ 4.4.0 ≤ 4.99. Верхнюю границу можно не писать, но тогда QGIS подставит её сам: первая цифра нижней границы и `.99`, то есть `3.99` [4]. QGIS 4.4 назовёт такой плагин несовместимым и не включит его. Строкой `qgisMaximumVersion=4.99` мы говорим: проверено и в четвёртой серии. Это правда: модуль алгоритма мы проверяли в обеих версиях, и сегодня проверим ещё раз.

**Как этот файл читает Python.** Формат `metadata.txt` старый и простой: раздел в квадратных скобках, под ним строки «ключ=значение». Такие файлы называют INI-файлами, и в Python для них есть готовый модуль `configparser`. Он нам сейчас понадобится, поэтому сначала попробуем его в консоли.

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
import configparser
```

```python
metadata = configparser.ConfigParser()
```

`ConfigParser()` создаёт пустой объект, который умеет читать такие файлы. Файл ему даёт метод `read`:

```python
found = metadata.read(tool_folder / "metadata.txt", encoding="utf-8")
```

```python
len(found)
```

```
1
```

В `found` лежит список: имена файлов, которые `read` смог прочитать [5]. Один файл дали, один в списке. Что в файле:

```python
metadata.sections()
```

```
['general']
```

```python
metadata["general"]["version"]
```

```
'0.4.dev0'
```

Сначала раздел, потом ключ — как словарь в словаре.

```python
metadata["general"]["qgisMinimumVersion"]
```

```
'3.44'
```

Ответ в кавычках: число `3.44` пришло текстом. У `configparser` так с любым значением, и в число его превращаем сами, если нужно [5]. Для версии текст — то, что нужно.

Теперь главное, что надо знать о `read`. Дадим ему файл, которого нет:

```python
missing = configparser.ConfigParser()
```

```python
missing.read(tool_folder / "no_such_file.txt", encoding="utf-8")
```

```
[]
```

Ошибки нет, список пуст. Так `read` и задуман: об отсутствии файла он не сообщает, и узнать о нём можно только по списку [5]. Значит, после `read` вход проверяем сами: пустой список — файла нет.

**Коротко:** `metadata.txt` — INI-файл с разделом `general`; QGIS берёт из него имя, версию и границы версий QGIS; без `qgisMaximumVersion=4.99` плагин не включится в QGIS 4; Python читает такой файл модулем `configparser`, и отсутствие файла надо проверять самим.

## Кирпичик 3. Пакет и плагин

**Пакет.** До сих пор файлы в папке `linereach` были отдельными модулями: каждый импортировался по своему имени, `import linereach_core`. **Пакет** — это папка с модулями, которую Python импортирует целиком, по имени папки; модули внутри получают составные имена: `linereach.linereach_core`. Знак, по которому Python узнаёт пакет, — файл `__init__.py` в папке; его код выполняется при импорте пакета [9].

Внутри пакета модуль обращается к соседу через точку. `from . import linereach_core` значит «из этого же пакета взять модуль `linereach_core`», а `from .linereach_algorithm import LineReachProvider` — «из модуля `linereach_algorithm` этого же пакета взять класс». Точка — это и есть «этот же пакет». Такой импорт называют **относительным** [9].

Создадим в папке `linereach` файл `__init__.py` (два подчёркивания, `init`, два подчёркивания) тем же способом, что и `metadata.txt`:

```python
"""LineReach as a QGIS plugin: QGIS imports this folder as a package and asks it for the plugin."""


def classFactory(iface):
    """Called by QGIS when it loads the plugin; gives back the plugin object."""
    from .linereach_plugin import LineReachPlugin
    return LineReachPlugin(iface)
```

| Строка | Что она делает |
|---|---|
| `def classFactory(iface):` | функция с именем, которое QGIS ищет в пакете; имя менять нельзя |
| `from .linereach_plugin import LineReachPlugin` | берёт класс плагина из соседнего модуля; импорт стоит внутри функции, поэтому QGIS-части загружаются только тогда, когда QGIS сам попросил плагин |
| `return LineReachPlugin(iface)` | создаёт объект плагина и отдаёт его QGIS |

**Модуль плагина.** Теперь файл `linereach_plugin.py`, тоже в папке `linereach`. В нём две части.

Первая часть — заголовок, импорт и начало класса:

```python
"""LineReach plugin: adds the LineReach group to the Processing Toolbox and takes it away.

A module: it defines the plugin class, and prints nothing.
The algorithms and their group live in linereach_algorithm.py next to this file.
"""

from qgis.core import QgsApplication

from .linereach_algorithm import LineReachProvider


class LineReachPlugin:
    """The object QGIS keeps while the plugin is switched on."""

    def __init__(self, iface):
        self.iface = iface
        self.provider = None
```

Класс — бланк, `__init__` — функция, которую Python вызывает, когда заполняет новый лист. В листе две графы: `iface`, объект окна QGIS, и `provider`, группа LineReach. Пока группа не добавлена, в графе стоит `None`.

Вторая часть — три метода, сразу под `__init__`. Под строкой `self.provider = None` оставляем одну пустую строку, на следующей ставим курсор в самое начало, в первую колонку, и вставляем блок. Отступ в четыре пробела уже есть в самом блоке: если курсор стоит с отступом, первая строка `def initProcessing(self):` уедет вправо на восемь пробелов, и Python ответит `IndentationError`. После вставки все три `def` должны стоять ровно под `def __init__`:

```python
    def initProcessing(self):
        """Add the LineReach group to the Processing Toolbox."""
        provider = LineReachProvider()
        if QgsApplication.processingRegistry().addProvider(provider):
            self.provider = provider

    def initGui(self):
        """Called by QGIS when the plugin is switched on in the QGIS window."""
        self.initProcessing()

    def unload(self):
        """Called by QGIS when the plugin is switched off: take the group away."""
        if self.provider is not None:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None
```

| Метод | Кто его вызывает | Что он делает |
|---|---|---|
| `initProcessing` | наш `initGui`; сам QGIS — когда алгоритмы нужны без окна | создаёт группу и отдаёт её реестру Processing; это те же две строки, что мы вводили в консоли |
| `initGui` | QGIS, когда плагин включают в окне | у нас только вызывает `initProcessing`: кнопок и меню нет |
| `unload` | QGIS, когда плагин выключают | убирает группу из реестра |

Так устроен плагин с алгоритмами и в документации QGIS: группа хранится в графе объекта, `initGui` вызывает `initProcessing`, `unload` убирает группу [3]. Группа записана в `self.provider` по причине, которую мы уже знаем: реестр не держит группу сам, и без имени Python её выбросит.

Одна строка у нас своя: `if ... addProvider(provider):`. `addProvider` отвечает `True`, если группа добавлена, и `False`, если группа с таким коротким именем в реестре уже есть. При `False` мы группу не запоминаем, и тогда `unload` ничего не убирает: чужую группу плагин не трогает.

**Коротко:** `__init__.py` делает папку пакетом и содержит `classFactory`; модуль плагина содержит класс с тремя методами; соседние модули пакета берутся через точку.

## Кирпичик 4. Модуль алгоритма внутри пакета

Модуль алгоритма `linereach/linereach_algorithm.py` писался как отдельный модуль, а теперь он часть пакета. Правок три, все в начале файла.

**Первая: строка импорта.**

*Зачем.* Версию модуль будет читать из `metadata.txt`, для этого нужен `configparser`.

*Где.* Блок импорта стандартной библиотеки, сразу под заголовком модуля. Новая строка — между `pathlib` и `hashlib`.

Было:

```python
from datetime import datetime
from pathlib import Path
import hashlib
import platform
```

Стало:

```python
from datetime import datetime
from pathlib import Path
import configparser
import hashlib
import platform
```

*Что изменилось.* Добавлена одна строка: `import configparser`.

**Вторая: импорт соседних модулей.**

*Зачем.* `import linereach_core` работал, пока мы сами добавляли папку инструмента в `sys.path`. QGIS добавляет в `sys.path` папку плагинов, а не папку каждого плагина, и модуля с именем `linereach_core` Python там не найдёт: теперь его имя `linereach.linereach_core`.

*Где.* Две строки под блоком `from qgis.PyQt.QtCore import QMetaType`.

Было:

```python
import linereach_core as core
import linereach_qgis
```

Стало:

```python
from . import linereach_core as core
from . import linereach_qgis
```

*Что изменилось.* В обеих строках `import` заменён на `from . import`. Имена `core` и `linereach_qgis` остались прежними, поэтому ниже в файле ничего менять не нужно.

**Третья: версия.**

*Зачем.* В журнале изменений записано, что версия 0.3 готова, а в модуле алгоритма до сих пор стоит `"0.2"`, и это число уходит в каждый отчёт о запуске. Номер версии жил в двух местах, и одно из них забыли. С плагином мест стало бы три: ещё и `metadata.txt`. Оставляем одно — `metadata.txt`, его читает QGIS, а модуль алгоритма берёт номер оттуда.

*Где.* Три строки сразу под импортом соседних модулей: комментарий, `TOOL_VERSION` и `BANDS_FILE`.

Было:

```python
# Version of LineReach as PEP 440 writes it.
TOOL_VERSION = "0.2"
BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"
```

Стало:

```python
TOOL_FOLDER = Path(__file__).resolve().parent
BANDS_FILE = TOOL_FOLDER / "config" / "distance_bands.csv"

# The version of LineReach is written in one place, metadata.txt, as PEP 440 writes it:
# "0.4.dev0" is the work towards version 0.4.
metadata = configparser.ConfigParser()
if not metadata.read(TOOL_FOLDER / "metadata.txt", encoding="utf-8"):
    raise FileNotFoundError(f"no metadata.txt in {TOOL_FOLDER}")
TOOL_VERSION = metadata["general"]["version"]
```

*Что изменилось.* Папка модуля получила имя `TOOL_FOLDER`, и `BANDS_FILE` строится от него: путь тот же, что был. `TOOL_VERSION` больше не написан в коде, а прочитан из файла описания теми же строками, что мы пробовали в консоли. `if not metadata.read(...)` — проверка входа: пустой список значит, что файла нет, и модуль останавливается с понятным сообщением. После блока до строки `def sha256_of` — две пустые строки, как было.

Сохраним файл. У этой правки есть цена: модуль алгоритма больше нельзя импортировать сам по себе, строкой `import linereach_algorithm`. Точка в `from . import` требует пакета. Ядро и модуль слоя QGIS это не задело: они ничего не берут у соседей, и скрипты рабочей папки `linereach_lena`, которые импортируют `linereach_core` и `linereach_qgis`, работают как раньше.

**Коротко:** в пакете соседние модули берутся через `from . import`; номер версии записан один раз, в `metadata.txt`, и модуль алгоритма читает его оттуда.

## Кирпичик 5. Запись и архив

**Тесты.** Ядро мы не трогали, но в папке появился `__init__.py`, и привычка одна: перед записью в историю запускаем тесты. В терминале VS Code, из папки `linereach`, той же командой, что всегда:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

Последние строки ответа:

```
Ran 16 tests in 0.002s

OK
```

Шестнадцать тестов, как и было. Время в ответе у каждого запуска своё.

**Правки: README.** Откроем `linereach/README.md`. Правок две.

**Первая: новые строки таблицы файлов.**

*Зачем.* В таблице названы все файлы инструмента; три новых в ней должны быть.

*Где.* Таблица файлов, строка `linereach_algorithm.py`. Ставим курсор в конец этой строки, нажимаем **Enter** и пишем три новые строки.

Было:

```markdown
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

Стало:

```markdown
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
| `__init__.py` | makes the folder a Python package and gives QGIS the plugin |
| `metadata.txt` | what QGIS reads about the plugin: name, version, the versions of QGIS it runs in |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

*Что изменилось.* Между строками `linereach_algorithm.py` и `tests/test_core.py` появились три строки.

**Вторая: раздел об установке.**

*Зачем.* Человек, открывший репозиторий, должен узнать из README, как инструмент поставить.

*Где.* Перед разделом `## Status`. Ставим курсор в начало строки `## Status` и вставляем перед ней блок ниже. Между блоком и строкой `## Status` — одна пустая строка.

```markdown
## Install

LineReach is a QGIS plugin for QGIS 3.44 and 4.x. There is no release yet, so it is installed from a ZIP file of this repository:

    git archive --format=zip --prefix=linereach/ --output=linereach.zip HEAD

In QGIS: Plugins, Manage and Install Plugins, Install from ZIP. The algorithms appear in the Processing Toolbox, in the group LineReach.
```

*Что изменилось.* Новый раздел `## Install` из трёх абзацев; строка с командой начинается с четырёх пробелов, так Markdown показывает её как код. Раздел `## Status` не меняется: версия 0.3 готова, следующая в работе.

Сохраним файл.

**Записываем в историю.**

```
git status
```

В ответе два изменённых файла, `README.md` и `linereach_algorithm.py`, и три новых: `__init__.py`, `linereach_plugin.py`, `metadata.txt`.

```
git add README.md linereach_algorithm.py __init__.py linereach_plugin.py metadata.txt
git commit -m "LineReach as a QGIS plugin: metadata, package and plugin class; the version in one place"
git push
```

**Архив.** QGIS ставит плагин из файла ZIP, внутри которого лежит папка плагина. Собирать такой файл руками, сжимая папку в Finder или в проводнике, не будем: в архив попадёт всё, что лежит в папке, включая `__pycache__` и служебную папку `.git`. У Git есть команда, которая собирает архив из записанного состояния [10]:

```
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

| Часть команды | Что она значит |
|---|---|
| `git archive` | собрать архив из файлов, записанных в истории |
| `--format=zip` | формат архива |
| `--prefix=linereach/` | каждый путь в архиве начинается с `linereach/`: внутри архива всё лежит в папке `linereach`; косая черта в конце обязательна |
| `--output=../linereach_lena/output/linereach.zip` | куда записать файл: на уровень выше папки инструмента, в папку `output` рабочей папки |
| `HEAD` | какое состояние брать: последний коммит |

Команда ничего не печатает. В архив попадает ровно то, что записано в последнем коммите: правка, которую не записали, в архив не попадёт. Поэтому коммит был раньше архива.

Проверим архив из консоли QGIS. Имена `registry`, `project` и `tool_folder` мы дали консоли в кирпичиках 1 и 2. Консоль помнит имена, только пока открыта: если QGIS или консоль с тех пор закрывали, имён больше нет, и строка с `project` ответит `NameError: name 'project' is not defined`. Тогда сначала вернём их, теми же тремя строками:

```python
registry = QgsApplication.processingRegistry()
```

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

Модуль `zipfile` стандартной библиотеки читает оглавление архива, не распаковывая его:

```python
import zipfile
```

```python
zip_file = Path(project.homePath()) / "output" / "linereach.zip"
```

```python
names = zipfile.ZipFile(zip_file).namelist()
```

```python
len(names)
```

```
23
```

Двадцать три записи: 19 файлов и 4 папки. Все ли лежат внутри папки `linereach`:

```python
all(name.startswith("linereach/") for name in names)
```

```
True
```

`all` отвечает `True`, если условие верно для каждого элемента. Что лежит прямо в папке `linereach`, не глубже:

```python
[name for name in names if name.count("/") == 1]
```

```
['linereach/', 'linereach/.gitignore', 'linereach/CHANGELOG.md', 'linereach/CHECKS.md', 'linereach/README.md', 'linereach/__init__.py', 'linereach/linereach_algorithm.py', 'linereach/linereach_core.py', 'linereach/linereach_plugin.py', 'linereach/linereach_qgis.py', 'linereach/metadata.txt']
```

Оба обязательных файла на месте, `__pycache__` и `.git` нет. В архиве есть и то, что плагину для работы не нужно: документы, тесты. Для установки у себя это не мешает; что класть в архив выпуска, решается при выпуске.

**Коротко:** тесты прошли, README и код записаны одним коммитом; архив плагина собран из этого коммита командой `git archive` с папкой `linereach/` внутри.

## Кирпичик 6. Установка в QGIS 4.4

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS 4.4 | **Plugins → Manage and Install Plugins…** | открылось окно **Plugins** |
| 2 | список слева | **Install from ZIP** | справа поле **ZIP file** и кнопка **Install Plugin** |
| 3 | кнопка `…` справа от поля **ZIP file** | выбрать `linereach_lena/output/linereach.zip` → **Open** | путь к архиву стоит в поле |
| 4 | кнопка **Install Plugin** | нажать | окно с предупреждением: плагин из ненадёжного источника может навредить компьютеру; QGIS спрашивает, продолжать ли |
| 5 | окно предупреждения | **Yes**: этот плагин мы написали сами | в окне Plugins на несколько секунд появляется сообщение **Plugin installed successfully** |
| 6 | список слева | **Installed**, затем щелчок по строке **LineReach** | в списке **LineReach**, слева от имени стоит галочка; справа — описание плагина |
| 7 | окно Plugins | **Close** | окно закрыто |
| 8 | панель **Processing Toolbox** | в строке поиска набрать `LineReach` | группа **LineReach**, в ней алгоритм **Distance to power lines** |

Предупреждение на шаге 4 стоит прочитать всерьёз. Плагин — это код Python, который QGIS выполняет с правами пользователя: он может читать и удалять файлы. Из ZIP ставят только то, чему доверяют.

```{figure} ../images/ch10-02-install-from-zip.png
:alt: Окно Plugins QGIS 4.4, страница Install from ZIP: в поле ZIP file стоит путь к `linereach.zip`, ниже кнопка Install Plugin
:width: 80%

Окно Plugins QGIS 4.4, страница Install from ZIP: в поле ZIP file стоит путь к `linereach.zip`, ниже кнопка Install Plugin.
```

```{figure} ../images/ch10-02-installed-linereach.png
:alt: Окно Plugins QGIS 4.4, список Installed: строка LineReach с галочкой выделена; справа имя, описание, ссылки bug tracker и code repository, автор и строка Installed version 0.4.DEV0
:width: 80%

Окно Plugins QGIS 4.4, список Installed: строка LineReach с галочкой выделена; справа имя, описание, ссылки bug tracker и code repository, автор и строка Installed version 0.4.DEV0.
```

Правая часть окна на втором снимке — это наш `metadata.txt`, строка за строкой: заголовок из `name`, под ним `description`, абзац из `about`, ссылки **bug tracker** и **code repository** из `tracker` и `repository`, автор из `author`, версия из `version`. Версию окно показывает заглавными буквами, `0.4.DEV0`; в файле и в отчёте о запуске она остаётся как записана, `0.4.dev0`.

```{figure} ../images/ch10-02-toolbox-linereach.png
:alt: Панель Processing Toolbox QGIS 4.4: в строке поиска набрано LineReach, под ней группа LineReach с алгоритмом Distance to power lines
:width: 80%

Панель Processing Toolbox QGIS 4.4: в строке поиска набрано LineReach, под ней группа LineReach с алгоритмом Distance to power lines.
```

Группа появилась, а в консоли мы ничего не вводили. Посмотрим на то же из консоли. Список включённых плагинов QGIS держит в модуле `qgis.utils`:

```python
"linereach" in qgis.utils.active_plugins
```

```
True
```

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.dev0'
```

`pluginMetadata` отдаёт запись из `metadata.txt` плагина: QGIS прочитал наш файл. Объекты включённых плагинов лежат в словаре `qgis.utils.plugins`:

```python
type(qgis.utils.plugins["linereach"]).__name__
```

```
'LineReachPlugin'
```

Это тот объект, который вернула `classFactory`. И группа в реестре:

```python
provider = registry.providerById("linereach")
```

```python
[algorithm.id() for algorithm in provider.algorithms()]
```

```
['linereach:distances']
```

**С какой папкой работает QGIS.** Импортируем пакет и спросим, где он лежит:

```python
import linereach
```

```python
Path(linereach.__file__).parent.parent.name
```

```
'plugins'
```

```python
Path(linereach.__file__).parent == tool_folder
```

```
False
```

Пакет лежит в папке `plugins` профиля, и это не наша папка инструмента. QGIS работает с копией, распакованной из архива. Правка в папке инструмента до QGIS не дойдёт, пока мы не запишем её в историю, не соберём новый архив и не поставим его тем же способом: при повторной установке QGIS заменяет папку плагина целиком [4].

Внутри копии модули носят составные имена:

```python
linereach.linereach_algorithm.core.__name__
```

```
'linereach.linereach_core'
```

Ядро загружено как модуль пакета: относительный импорт сработал.

**Выключить и включить.** Проверим метод `unload`.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS 4.4 | **Plugins → Manage and Install Plugins…** → **Installed** | список установленных плагинов |
| 2 | строка **LineReach** | снять галочку | группа LineReach исчезла из панели Processing Toolbox |

Окно Plugins не закрываем, в консоли:

```python
"linereach" in qgis.utils.active_plugins
```

```
False
```

```python
registry.providerById("linereach") is None
```

```
True
```

QGIS вызвал `unload`, и группа ушла из реестра. Теперь поставим галочку обратно:

```python
registry.providerById("linereach") is None
```

```
False
```

Группа снова на месте: QGIS заново импортировал пакет, вызвал `classFactory` и `initGui`. Окно Plugins закроем. Имя `provider` в консоли осталось от прежней, уже убранной группы; им больше не пользуемся, а группу, когда она нужна, берём из реестра заново.

**Коротко:** плагин ставится из архива через окно Plugins; QGIS распаковывает его в папку плагинов профиля и работает с этой копией; галочка в списке вызывает `unload` и `initGui`.

## Кирпичик 7. Запуск из плагина

Запускаем алгоритм так же, как запускали из модуля: те же слои, та же заметка о территории и датах данных. Отчёт пишем в новый файл.

```python
output_folder = Path(project.homePath()) / "output"
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(output_folder / "run_report_plugin_qgis44.txt")})
```

```python
output_44 = result["OUTPUT"]
```

Прочитаем отчёт списком строк:

```python
report_44 = (output_folder / "run_report_plugin_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_44[1]
```

```
'tool: LineReach 0.4.dev0, algorithm linereach:distances'
```

Версия в отчёте — из `metadata.txt`. Последняя строка отчёта — итог:

```python
report_44[-1]
```

```
'result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}'
```

Те же 53, 175, 395, 950 и 2610. Сравним весь отчёт с отчётом `run_report_qgis44.txt`, который тот же алгоритм записал в QGIS 4.4 до упаковки, когда мы запускали модуль из консоли:

```python
before = (output_folder / "run_report_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, before) if line != other]
```

```
['tool', 'run', 'buildings']
```

Три строки разные, и каждую можно объяснить. `tool` — версия инструмента: тогда `0.2.dev0` (тот отчёт записан, когда версия 0.2 ещё была в работе), теперь `0.4.dev0`. `run` — время запуска. `buildings` — строка о файле зданий с его контрольной суммой: файл `buildings.gpkg` с тех пор изменился, в него добавились слои времени и срочности, а сумма считается по всему файлу. Сам слой `residential_buildings` в нём прежний, и итог это подтверждает. Строки о линиях, файле интервалов, системе координат и строка итога совпали.

**Коротко:** алгоритм из плагина дал тот же итог, что модуль до упаковки; в отчёте изменились только версия, время и сумма файла зданий, в который с тех пор добавлены слои.

## Кирпичик 8. QGIS 3.44

Тот же архив ставим во вторую версию. QGIS 4.4 не закрываем: в нём ждёт слой `output_44`.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | Finder на macOS, меню **Start** на Windows, меню программ на Linux | запустить QGIS 3.44 | открылось окно QGIS 3.44 |
| 2 | QGIS 3.44 | **Plugins → Manage and Install Plugins… → Install from ZIP** → тот же `linereach.zip` → **Install Plugin** → **Yes** | на несколько секунд появляется сообщение **Plugin installed successfully** |
| 3 | окно Plugins | слева **Installed**; посмотреть список и нажать **Close** | в списке есть **LineReach** с галочкой |
| 4 | QGIS 3.44 | **Project → Open…** → `linereach_lena.qgz` | открылся тот же проект; QGIS 3.44 предупреждает, что проект сохранён в более новой версии |
| 5 | QGIS 3.44 | **Plugins → Python Console** | открылась консоль Python QGIS 3.44 |

Проект, открытый в 3.44, не сохраняем. В консоли QGIS 3.44:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.dev0'
```

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances']
```

Плагин включён и здесь: QGIS 3.44 прочитал те же границы версий, 3.44 ≤ 3.44.16 ≤ 4.99. Запускаем с теми же слоями; слой результата сохраняем в файл, потому что память QGIS 3.44 из QGIS 4.4 не видна.

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": str(output_folder / "distances_plugin_qgis344.gpkg"), "REPORT": str(output_folder / "run_report_plugin_qgis344.txt")})
```

```python
report_344 = (output_folder / "run_report_plugin_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344[-1]
```

```
'result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}'
```

Закроем QGIS 3.44: **QGIS → Quit QGIS** на macOS, **Project → Exit QGIS** на Windows и Linux; если QGIS спросит, сохранить ли проект, — отказываемся от сохранения.

Возвращаемся в консоль QGIS 4.4. Сначала отчёты:

```python
report_344 = (output_folder / "run_report_plugin_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

Разные только время запуска и версия QGIS. Теперь каждое здание. Слой из QGIS 3.44 и словарь «кадастровый номер → объект»:

```python
layer_344 = QgsVectorLayer(str(output_folder / "distances_plugin_qgis344.gpkg"), "plugin_qgis344", "ogr")
```

```python
by_id = {f["localId"]: f for f in layer_344.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.0
```

```python
sum(1 for f in output_44.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

```python
sum(1 for f in output_44.getFeatures() if f["line_source"] != by_id[f["localId"]]["line_source"])
```

```
0
```

Самая большая разница расстояний — ноль; ни у одного здания не отличается интервал или источник линии.

**Коротко:** один архив поставлен в QGIS 3.44 и 4.4 без единой правки; у всех 4183 зданий обе версии дали одно и то же.

## Проверяем результат вторым способом

Плагин мы сравнивали с самим собой: с прежним отчётом того же алгоритма и с другой версией QGIS. Есть и независимый расчёт. Слой интервалов `buildings_bands` в проекте посчитан не алгоритмом, а скриптом расстояний, ещё до того, как появился модуль алгоритма. Сравним с ним, в консоли QGIS 4.4:

```python
bands_layer = project.mapLayersByName("buildings_bands")[0]
```

```python
by_id = {f["localId"]: f for f in bands_layer.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.004999104114972397
```

Половина сантиметра, и не больше. Причина известна: скрипт записывал расстояние в слой с двумя знаками после запятой, а алгоритм хранит его полностью. Округление до сантиметра сдвигает число самое большее на полсантиметра. Интервалы:

```python
sum(1 for f in output_44.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

Ни одного расхождения. Три сравнения — с прежним отчётом, с QGIS 3.44 и со скриптом — говорят одно: упаковка не изменила расчёт.

## Это интересно

Верхняя граница версий в `metadata.txt` — не формальность. Плагин, написанный для QGIS 3, у которого этой строки нет, в QGIS 4 не включится: QGIS подставит ему `3.99` [4]. Причина в том, что мы уже видели своими глазами: QGIS 3.44 стоит на Qt 5, а QGIS 4.4 — на Qt 6, и код, написанный под одну серию, в другой может не работать. Поэтому QGIS не решает за автора. Автор сам проверяет плагин в новой серии и поднимает границу, и строка `qgisMaximumVersion=4.99` — его подпись под словами «проверено». Наша проверка — кирпичики 7 и 8 этого урока.

## Секреты программиста

**Одно число — одно место.** Номер версии стоял в журнале изменений и в коде, и код отстал на версию. Третье место, `metadata.txt`, сделало бы хуже. Правило то же, что для скоростей дорог и интервалов: значение записано один раз, остальные его читают.

**Архив — из коммита, а не из папки.** `git archive` берёт только записанное в историю. В архив не попадут кэш Python, черновики и случайные файлы, и про каждый архив можно сказать, какому коммиту он соответствует.

**QGIS работает с копией.** После установки папок две: рабочая, где мы правим, и копия в профиле, которую выполняет QGIS. Если правка «не работает», первый вопрос — поставлен ли новый архив.

**Плагин не трогает чужое.** `unload` убирает только то, что добавил сам плагин. Поэтому `initProcessing` запоминает группу лишь тогда, когда реестр её действительно принял.

**Вход проверяют и у стандартной библиотеки.** `read` из `configparser` не сообщает об отсутствии файла. Одна строка `if not ...: raise` превращает молчание в понятное сообщение.

## Новые термины

| Термин | Что это |
|---|---|
| плагин | папка с кодом Python в папке плагинов профиля QGIS, которую QGIS сам включает при запуске |
| папка профиля | папка, где QGIS хранит настройки и плагины пользователя; у QGIS 3 и QGIS 4 она разная |
| файл описания плагина, `metadata.txt` | INI-файл с именем, версией и границами версий QGIS |
| INI-файл | текстовый файл настроек: разделы в квадратных скобках и строки «ключ=значение» |
| `configparser` | модуль стандартной библиотеки Python для чтения INI-файлов |
| пакет | папка с модулями и файлом `__init__.py`, которую Python импортирует по имени папки |
| относительный импорт | импорт соседнего модуля того же пакета через точку: `from . import linereach_core` |
| `classFactory` | функция пакета, которую вызывает QGIS, чтобы получить объект плагина |
| `initGui`, `unload` | методы объекта плагина: QGIS вызывает их при включении и выключении |
| `initProcessing` | метод, который добавляет группу алгоритмов; QGIS может вызвать его и без окна |
| архив плагина | файл ZIP, внутри которого лежит папка плагина |
| `git archive` | команда Git: собрать архив из состояния, записанного в истории |

## Возможные ошибки

**Плагин не включается, в сообщении QGIS последняя строка `ModuleNotFoundError: No module named 'linereach_core'`** — в модуле алгоритма остался прежний импорт `import linereach_core as core`. Исправьте на `from . import linereach_core as core`, запишите коммит, соберите архив заново и поставьте его.

**`NameError: name 'project' is not defined`** (или `registry`, `tool_folder`, `output_44`) — консоль или QGIS закрывали, и имена, данные раньше, пропали. Введите заново строку, в которой это имя появилось: для `project`, `registry` и `tool_folder` они собраны в кирпичике 5; `output_44` даёт запуск алгоритма в кирпичике 7.

**`ImportError: attempted relative import with no known parent package`** — модуль алгоритма импортируют по-старому, строкой `import linereach_algorithm` из консоли. Теперь он часть пакета: `import linereach`, затем `linereach.linereach_algorithm`.

**Плагин не включается, QGIS называет его несовместимым: `Plugin designed for QGIS 3.44 - 3.99`** — в `metadata.txt` нет строки `qgisMaximumVersion=4.99`.

**`The Zip file is not a valid QGIS python plugin. No root folder was found inside.`** — архив собран без `--prefix=linereach/`: файлы лежат в корне архива, а не в папке.

**Плагин включён, а группы LineReach в панели нет** — в этом сеансе QGIS группа уже была зарегистрирована из консоли, и реестр отказал второй. Закройте QGIS и откройте заново.

**`IndexError: list index out of range` в консоли QGIS 3.44, в строке со слоем `residential_buildings`** — в QGIS 3.44 не открыт проект `linereach_lena.qgz`, и слоя с таким именем нет.

**`FileNotFoundError: no metadata.txt in ...`** — это наше сообщение из модуля алгоритма: файл описания не записан в историю и не попал в архив. Проверьте `git status`.

**В отчёте о запуске прежняя версия** — QGIS выполняет старую копию. Соберите архив из нового коммита и поставьте его ещё раз.

## Проверьте на своих данных

- В `metadata.txt` стоят ваше имя, ваш адрес и ваш репозиторий.
- После установки `qgis.utils.pluginMetadata("linereach", "version")` отвечает тем же номером, что стоит в отчёте о запуске.
- Итог запуска из плагина совпадает с итогом вашего прежнего отчёта; каждую отличающуюся строку отчёта вы можете объяснить.
- Плагин поставлен в обе ваши версии QGIS, и у всех зданий они дали одно и то же.

## Три вопроса

1. Почему строка `import linereach_core as core` работала из консоли и перестала бы работать в плагине?

:::{dropdown} Ответ
В консоли мы сами добавляли папку инструмента в `sys.path`, и Python находил в ней файл `linereach_core.py`. QGIS добавляет в `sys.path` папку плагинов, а папка `linereach` в ней — пакет; модуль внутри пакета называется `linereach.linereach_core`, и изнутри пакета его берут через точку.
:::

2. Мы поправили модуль алгоритма в папке инструмента и сохранили файл. Почему QGIS считает по-старому?

:::{dropdown} Ответ
QGIS выполняет копию в папке плагинов профиля, распакованную из архива. Правку нужно записать коммитом, собрать новый архив командой `git archive` и поставить его через **Install from ZIP**.
:::

3. Зачем в `initProcessing` условие `if ... addProvider(provider):`?

:::{dropdown} Ответ
`addProvider` отвечает `False`, если группа с таким именем в реестре уже есть. Тогда плагин её не запоминает, и `unload` ничего не убирает. Без условия `unload` попытался бы убрать группу, которую плагин не добавлял.
:::

## Три задания

1. Какие файлы Python лежат в архиве плагина? Найдите их по оглавлению архива, не распаковывая его.

:::{dropdown} Ответ
Имена, которые заканчиваются на `.py`:

```python
[name for name in names if name.endswith(".py")]
```

```
['linereach/__init__.py', 'linereach/linereach_algorithm.py', 'linereach/linereach_core.py', 'linereach/linereach_plugin.py', 'linereach/linereach_qgis.py', 'linereach/tests/test_core.py']
```

Шесть файлов: пять модулей плагина и тесты ядра.
:::

2. В какой ячейке европейской сетки 1 км лежит точка с координатами x = 3 040 500, y = 2 363 500 в EPSG:3035? Ответьте двумя функциями ядра.

:::{dropdown} Ответ
Ядро по-прежнему импортируется из папки инструмента под своим именем:

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
x0, y0 = core.grid_cell(3040500, 2363500)
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2363E3040'
```

Это ячейка Lena с самым большим числом жилых зданий.
:::

3. Сколько жилых зданий Lena стоит ближе 25 м от линии, то есть в первых двух интервалах расстояния, и сколько в них жилищ? Посчитайте по слою `output_44`.

:::{dropdown} Ответ
Сумма по условию:

```python
sum(1 for f in output_44.getFeatures() if f["band"] <= 2)
```

```
228
```

```python
sum(f["numberOfDwellings"] for f in output_44.getFeatures() if f["band"] <= 2)
```

```
397
```

228 зданий — это 53 и 175 из итога отчёта; в них 397 жилищ.
:::

## Источники

1. LineReach: задание `docs/SPEC.md` (раздел 8, платформа), план версий `docs/ROADMAP.md`. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Documentation, PyQGIS Developer Cookbook, «Structuring Python Plugins»: обязательные файлы плагина, функция `classFactory`, таблица записей `metadata.txt`. Страница версии 3.44, открыта 28.12.2026. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/plugins/plugins.html>
3. QGIS Documentation, PyQGIS Developer Cookbook, «Writing a Processing plugin»: методы `initProcessing`, `initGui`, `unload`, запись `hasProcessingProvider=yes`. Открыта 28.12.2026. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/processing.html>
4. QGIS 4.4.0, код программы на нашем компьютере, прочитан 28.12.2026: `qgis/utils.py` (загрузка, включение и выключение плагина), `pyplugin_installer/installer.py` (установка из ZIP, сообщения), `pyplugin_installer/installer_data.py` (верхняя граница версии по умолчанию).
5. Python, документация стандартной библиотеки, `configparser`: метод `read` возвращает список прочитанных файлов и пропускает те, что не удалось открыть; значения хранятся как текст. <https://docs.python.org/3/library/configparser.html>
6. Dirección General del Catastro, INSPIRE Buildings, Lena, выпуск 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
7. Instituto Geográfico Nacional, BTN, тема «Energia», выпуск 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
8. OpenStreetMap, выгрузка Geofabrik для Asturias, данные до 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
9. Python, The Python Tutorial, раздел 6.4 «Packages» и 6.4.2 «Intra-package References»: файл `__init__.py`, импорт через точку. <https://docs.python.org/3/tutorial/modules.html>
10. Git, документация команды `git archive`: параметры `--format`, `--prefix`, `--output`; в архив идут файлы названного состояния. <https://git-scm.com/docs/git-archive>
11. Ответы получены у нас 28.12.2026: консоль — QGIS 4.4.0 и QGIS 3.44.16 (macOS); тесты — Python из QGIS 4.4.0 в терминале VS Code.
