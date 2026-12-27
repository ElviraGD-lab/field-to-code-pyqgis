---
title: "Алгоритм Processing: расчёт одной кнопкой"
---

## Где мы остановились

У инструмента два модуля в папке инструмента `linereach`. В ядре — правила без карты: интервалы расстояния, класс напряжения, скрытие малых клеток, время на отрезке дороги; у ядра десять тестов. В модуле слоя QGIS — функции, которым нужна карта: поиск объекта по коду `find_by_code` и ближайшая линия `nearest_line`.

Но считать по-прежнему приходится скриптами: открыть скрипт расстояний в редакторе консоли, нажать **Run Script**, потом так же запустить скрипт таблицы. Имена слоёв и система координат записаны внутри скриптов. Человеку, который не пишет код, — инженеру сетевой компании, диспетчеру 112 — так работать нельзя.

Сегодня расчёт расстояний и интервалов станет **алгоритмом Processing**: окном с полями, где выбирают слои и систему координат, кнопкой **Run**, полосой хода работы и кнопкой отмены. Таким же, как любой алгоритм в панели Processing Toolbox.

Файлы урока. Новое имя одно:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach/linereach_core.py` | **ядро** | модуль: правила и расчёты без карты |
| `linereach/linereach_qgis.py` | **модуль слоя QGIS** | модуль: функции со слоями и геометрией QGIS |
| `linereach/config/distance_bands.csv` | **файл интервалов** | файл настроек: границы интервалов расстояния |
| `linereach/linereach_algorithm.py` | **модуль алгоритма** | новый: алгоритм Processing и группа LineReach в панели Processing Toolbox; так мы будем называть его до конца книги |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Версия 0.1 готова и считается скриптами. Версия 0.2 делает из скриптов инструмент: тот же расчёт одним алгоритмом Processing, с настройками в файлах и отчётом о запуске, в QGIS 3.44 и 4.x [1].

Сегодня первый результат инструмента — здания с расстоянием до ближайшей линии и интервалом — получает свой алгоритм. По заданию это результат 1, пока без времени доезда [1]. Алгоритм ничего не считает сам: он берёт функции ядра и модуля слоя QGIS. Его работа — спросить у человека входные данные, прогнать расчёт по всем зданиям, показать ход работы и отдать слой.

Одна вещь в задании стала особенно важной после проверки по ортофото: открытые карты линий неполные, и пользователь должен иметь возможность дать свои данные о линиях, например от сетевой компании [1]. Поэтому слои линий в нашем алгоритме — не два заранее названных слоя, а любой список слоёв линий, сколько их ни есть.

Для LineReach study алгоритм тоже важен: расчёт с параметрами в окне можно повторить на другом муниципалитете, ничего не меняя в коде. Это и есть условие регистрации: инструмент разрабатывается на Lena, а потом запускается без изменений на Cabrales [6].

## Подготовка

Начнём с чистого QGIS: Python помнит модули, загруженные раньше.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS | закрыть QGIS полностью: **QGIS → Quit QGIS** на macOS, **Project → Exit QGIS** на Windows и Linux | окно QGIS закрылось |
| 2 | Finder (Проводник на Windows) | открыть рабочую папку `linereach_lena` и двойным щелчком открыть `linereach_lena.qgz` | открылся проект QGIS со слоями проекта |
| 3 | QGIS | **Plugins → Python Console** | внизу открылась консоль Python |
| 4 | VS Code | **File → Open Folder…** → папка инструмента `linereach` → **Open** | слева список файлов папки инструмента |

Ответы в этом уроке — наши [7].

## Что мы хотим узнать

Как превратить расчёт в алгоритм Processing: что QGIS требует от алгоритма, как алгоритм спрашивает входные данные, как показывает ход работы и как останавливается по кнопке.

Картина урока:

```
linereach_algorithm.py
  class DistanceToLines(QgsProcessingAlgorithm)
     name, displayName, createInstance      who the algorithm is
     initAlgorithm      the form:  BUILDINGS, LINES, CRS  ->  OUTPUT
     processAlgorithm   the work:  for every building
                                      nearest_line (QGIS layer module)
                                      band_for_distance (core)
                                      feedback: progress, cancel, log
  class LineReachProvider(QgsProcessingProvider)
     the group "LineReach" in the Processing Toolbox
        |
        |  console: registry.addProvider(...)
        v
Processing Toolbox -> LineReach -> Distance to power lines -> Run
        |
        v
layer: every building with distance_m, line_source, band
```

Схема читается сверху вниз. Модуль алгоритма держит два класса. Первый, `DistanceToLines`, — сам алгоритм. У него три части:
- кто он: имя и название;
- форма: что спросить у человека — здания, слои линий, система координат — и что отдать;
- работа: по каждому зданию найти ближайшую линию функцией модуля слоя QGIS и интервал функцией ядра, по ходу сообщать, сколько сделано, проверять, не нажата ли отмена, и в конце записать итог в журнал.

Второй класс, `LineReachProvider`, — группа LineReach в панели Processing Toolbox. Одной командой в консоли мы регистрируем группу в QGIS, и алгоритм появляется в панели. Внизу — результат: слой, где у каждого здания есть расстояние, источник линии и интервал.

По шагам:

1. **Что такое алгоритм Processing.** Класс, его части и что требует QGIS.
2. **Алгоритм пишут не с нуля: шаблон QGIS.** Откуда берутся каркас, поля формы и расчёт.
3. **Форма: параметры.** Как алгоритм спрашивает входные данные.
4. **Работа: расчёт и обратная связь.** Цикл по зданиям, ход работы, отмена, журнал.
5. **Группа в панели и запуск.** Регистрируем, запускаем из консоли и из окна.

Новое умение урока — делать из расчёта алгоритм Processing. Код урока относится к слою QGIS.

Проверка урока: алгоритм даёт у всех 4183 зданий те же расстояния и те же интервалы, что скрипты.

## Данные урока

Новых данных нет. Работаем со слоями проекта QGIS в EPSG:25830:

| Слой | Откуда | Подпись |
|---|---|---|
| `residential_buildings` | кадастр, выпуск 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` | BTN, выпуск 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` | OpenStreetMap, данные до 13.12.2026 | © OpenStreetMap contributors |
| `buildings_distance`, `buildings_bands` | слои, которые посчитали скрипт расстояний и скрипт таблицы из тех же данных | нужны для второй проверки |

## Кирпичик 1. Что такое алгоритм Processing

Каждый инструмент в панели Processing Toolbox — Buffer, Clip, Join attributes by location — это **алгоритм Processing**: объект, который умеет три вещи. Сказать, кто он такой. Описать, какие входные данные ему нужны и что он отдаст. Выполнить работу. По этим описаниям QGIS сам рисует окно с полями, кнопку **Run**, полосу хода работы и кнопку отмены. Тот же алгоритм можно запустить из консоли командой `processing.run` и вставить в модель — цепочку алгоритмов, которую собирают в окне **Processing → Model Designer** [10].

Свой алгоритм пишется как **класс**. Класс — это описание вида объектов: какие у них функции. Функции внутри класса называются методами [5]. Ядро уже держит один класс, `DistanceBand`: описание интервала с методом `contains`. Алгоритм Processing — тоже класс, но не с нуля: мы строим его на готовом классе QGIS `QgsProcessingAlgorithm` (Qgs + Processing + Algorithm). Запись выглядит так:

```python
class DistanceToLines(QgsProcessingAlgorithm):
```

Слово в скобках — класс, на котором строится наш. Всё, что умеет любой алгоритм QGIS, — показываться в окне, принимать параметры, сообщать ход работы — наш класс получает от него готовым. Нам остаётся написать методы, которые у каждого алгоритма свои. Обязательных пять [2]:

| Метод | Что отдаёт | У нас |
|---|---|---|
| `name` | короткое имя для кода, без пробелов | `"distances"` |
| `displayName` | название в панели и в окне | `"Distance to power lines"` |
| `createInstance` | новую копию алгоритма | `DistanceToLines()` |
| `initAlgorithm` | форму: параметры алгоритма | здания, слои линий, система координат, слой результата |
| `processAlgorithm` | работу: сам расчёт | расстояние и интервал каждого здания |

Зачем `createInstance`? QGIS запускает каждый расчёт на своей копии алгоритма: можно открыть два окна одного алгоритма, и они не мешают друг другу. Копию он просит у этого метода.

Первым параметром у каждого метода стоит `self` — сам объект алгоритма. Через него алгоритм обращается к своим же методам: `self.addParameter(...)`, `self.parameterAsSource(...)`.

**Коротко:** алгоритм Processing — класс на основе `QgsProcessingAlgorithm` с пятью обязательными методами: имя, название, копия, форма, работа.

## Кирпичик 2. Алгоритм пишут не с нуля: шаблон QGIS

Модуль алгоритма длинный, и в нём много новых имён. Честный вопрос: можно ли написать такой файл, зная только то, что уже было? Целиком из головы — нет. И не нужно: файл складывается из трёх частей, и у каждой свой источник:

| Часть файла | Откуда берётся |
|---|---|
| каркас: пять методов, взять источник, создать приёмник, цикл с отменой и ходом работы, `return` | шаблон, который даёт сам QGIS; одинаков в любом алгоритме |
| поля формы: какой класс параметра для какого поля | справочник классов `QgsProcessingParameter…` и параметры готовых алгоритмов QGIS |
| сам расчёт внутри цикла | наши модули: `nearest_line`, `band_for_distance`, `count_by_band` |

Разберём эти источники по очереди. Потом, когда мы будем писать файл, каждая его строка окажется знакомой.

**Мы уже стоим по ту сторону формы.** Каждый раз, когда мы писали в консоли `processing.run("native:buffer", {...})`, мы запускали чужой алгоритм Processing и заполняли его форму словарём. Ключи словаря — `"INPUT"`, `"DISTANCE"`, `"OUTPUT"` — это имена его параметров. Все алгоритмы QGIS записаны в **реестре Processing** — `QgsApplication.processingRegistry()`. Спросим реестр про алгоритм буфера:

```python
registry = QgsApplication.processingRegistry()
```

```python
buffer = registry.algorithmById("native:buffer")
```

```python
buffer.displayName(), buffer.provider().name()
```

```
('Buffer', 'QGIS (native c++)')
```

```python
[p.name() for p in buffer.parameterDefinitions()]
```

```
['INPUT', 'DISTANCE', 'SEGMENTS', 'END_CAP_STYLE', 'JOIN_STYLE', 'MITER_LIMIT', 'DISSOLVE', 'SEPARATE_DISJOINT', 'OUTPUT']
```

Вот она, форма буфера: девять параметров, и среди них те, что мы заполняли в словаре. Буфер живёт в группе «QGIS (native c++)» — это алгоритмы QGIS, написанные на языке C++. Наш алгоритм будет устроен точно так же: имя, группа, параметры. Разница одна — его пишем мы.

**Шаблон QGIS.** У QGIS есть готовый образец алгоритма — шаблон, с которого удобно начинать свой. Откроем его [8]:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | открылась панель Processing Toolbox |
| 2 | панель Processing Toolbox, ряд значков сверху | значок Python (второй слева) → **Create New Script from Template…** | открылось окно редактора скриптов с готовым текстом алгоритма `ExampleProcessingAlgorithm` |
| 3 | окно редактора | прочитать текст, ничего не сохранять | — |
| 4 | окно редактора | закрыть окно; если QGIS спросит **Save Script?**, нажать кнопку отказа: на macOS **Don't Save**, в Windows и Linux **Discard** | окно закрылось, ничего не сохранено |

Сохранять шаблон не нужно: сохранённый скрипт попадёт в папку профиля QGIS и появится в панели отдельным алгоритмом.

Алгоритм-образец берёт слой и копирует его объекты в новый слой. Ничего полезного он не считает, зато в нём есть весь каркас. Положим рядом то, что в шаблоне, и то, что будет у нас:

| Что | В шаблоне QGIS | В модуле алгоритма |
|---|---|---|
| имя и название | `"myscript"`, `"My Script"` | `"distances"`, `"Distance to power lines"` |
| группа (`group`, `groupId`), подсказка при наведении (`shortDescription`) | есть | нет: группу в панели даёт второй класс модуля, `LineReachProvider`, о нём ниже |
| справка `shortHelpString` | `"Example algorithm description"` | наш текст о расчёте |
| форма `initAlgorithm` | `INPUT` (источник объектов) и `OUTPUT` (приёмник) | те же два и ещё `LINES` (несколько слоёв) и `CRS` (система координат) |
| начало работы | `parameterAsSource`, `parameterAsSink` с полями и системой координат источника | то же, но к полям добавлены три новых, а система координат — из формы |
| цикл | `enumerate`, проверка отмены `isCanceled` и `break`, `addFeature` с `FastInsert`, `setProgress` | то же, и внутри наш расчёт |
| конец | `return {self.OUTPUT: dest_id}` | `return {"OUTPUT": dest_id}` |
| копия | `createInstance` | `createInstance` |

Каркас совпадает почти строка в строку. Значит, большую часть файла мы не придумываем, а берём из шаблона и меняем имена.

**Классы параметров — по справочнику и по образцам.** Для каждого поля формы есть свой класс `QgsProcessingParameter…`; у каждого своя страница в справочнике PyQGIS [3]. Но проще подсмотреть у готового алгоритма, где есть такое же поле. Нам нужно поле, где выбирают несколько слоёв. Такое поле есть у алгоритма Merge vector layers, который объединяет слои:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:mergevectorlayers").parameterDefinitions()][:1]
```

```
[('LAYERS', 'QgsProcessingParameterMultipleLayers')]
```

`type(p)` — класс объекта, `.__name__` — имя этого класса. Поле нескольких слоёв — `QgsProcessingParameterMultipleLayers`. Поле системы координат подсмотрим у алгоритма Reproject layer, который перепроецирует слой:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:reprojectlayer").parameterDefinitions()][:2]
```

```
[('INPUT', 'QgsProcessingParameterFeatureSource'), ('TARGET_CRS', 'QgsProcessingParameterCrs')]
```

Входной слой у него — тот же источник объектов, что в шаблоне, а система координат — `QgsProcessingParameterCrs`. Так находится любое поле: ищем в панели алгоритм, у которого в окне есть похожее поле, и спрашиваем реестр, какой у этого поля класс.

**Расчёт — наш.** Внутри цикла не будет ничего нового: ближайшая линия — функция модуля слоя QGIS `nearest_line`, интервал — функция ядра `band_for_distance`, счёт по интервалам — `count_by_band`. Это тот же расчёт, что в скрипте расстояний и скрипте таблицы.

Отсюда и универсальность. Каркас и способ найти поле подходят к любому расчёту: меняем поля формы и внутренность цикла — получаем другой алгоритм.

**Коротко:** алгоритм Processing = каркас из шаблона QGIS + поля формы из справочника или по образцу готовых алгоритмов + наш расчёт из модулей.

## Кирпичик 3. Форма: параметры

Создадим модуль алгоритма в VS Code:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | VS Code, список файлов слева | правый щелчок по пустому месту под файлами → **New File…** | появилось поле для имени файла |
| 2 | поле имени | вписать `linereach_algorithm.py` и нажать **Enter** | файл открылся пустым справа; в списке он стоит рядом с `linereach_core.py` и `linereach_qgis.py` |
| 3 | файл `linereach_algorithm.py` | вписать весь текст ниже | текст в файле |
| 4 | VS Code | **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux | точка у имени файла на вкладке исчезла: файл сохранён |

Это **модуль алгоритма**, так мы будем называть его до конца книги.

```python
"""LineReach algorithm for QGIS Processing: distance from every residential building to the nearest power line.

A module: it defines the algorithm and its provider, and prints nothing.
The calculation uses the core (linereach_core.py) and the QGIS layer module (linereach_qgis.py) next to this file.
"""

from pathlib import Path

from qgis.core import (
    Qgis,
    QgsFeature,
    QgsFeatureRequest,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingProvider,
    QgsSpatialIndex,
)
from qgis.PyQt.QtCore import QMetaType

import linereach_core as core
import linereach_qgis

BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"


class DistanceToLines(QgsProcessingAlgorithm):
    """For every residential building: the distance to the nearest line of any given layer, its layer and the band."""

    def name(self):
        return "distances"

    def displayName(self):
        return "Distance to power lines"

    def shortHelpString(self):
        return ("For every residential building, the distance in metres from its wall to the nearest line "
                "of any of the given line layers, the name of that layer and the distance band "
                "from config/distance_bands.csv. The distance is measured in the projected CRS of the run.")

    def createInstance(self):
        return DistanceToLines()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "BUILDINGS", "Residential buildings", [Qgis.ProcessingSourceType.VectorPolygon]))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterCrs(
            "CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Buildings with distance and band"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        buildings = self.parameterAsSource(parameters, "BUILDINGS", context)
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        bands = core.read_bands(BANDS_FILE)

        # Check the input
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")

        # Calculate
        request = QgsFeatureRequest().setDestinationCrs(crs, context.transformContext())
        flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
        indexes = {layer.name(): QgsSpatialIndex(layer.getFeatures(request), flags=flags) for layer in line_layers}

        fields = QgsFields(buildings.fields())
        fields.append(QgsField("distance_m", QMetaType.Type.Double))
        fields.append(QgsField("line_source", QMetaType.Type.QString))
        fields.append(QgsField("band", QMetaType.Type.Int))
        sink, dest_id = self.parameterAsSink(parameters, "OUTPUT", context, fields, buildings.wkbType(), crs)

        total = buildings.featureCount()
        building_bands = []
        for i, building in enumerate(buildings.getFeatures(request)):
            if feedback.isCanceled():
                break
            geometry = building.geometry()
            distance, source = min((linereach_qgis.nearest_line(index, geometry)[0], name) for name, index in indexes.items())
            band = core.band_for_distance(distance, bands)
            building_bands.append(band)
            feature = QgsFeature(fields)
            feature.setGeometry(geometry)
            feature.setAttributes(building.attributes() + [distance, source, band])
            sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)
            feedback.setProgress(100 * (i + 1) / total)

        # Check the result
        counts = core.count_by_band(building_bands)
        feedback.pushInfo(f"{len(building_bands)} buildings of {total}; buildings by band: {dict(sorted(counts.items()))}")
        return {"OUTPUT": dest_id}


class LineReachProvider(QgsProcessingProvider):
    """The LineReach group in the Processing Toolbox."""

    def id(self):
        return "linereach"

    def name(self):
        return "LineReach"

    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

Файл длинный, но устроен по той же картине, что в схеме. Пойдём сверху вниз, по частям.

**Начало файла.** Описание модуля и строки `import`. Классы QGIS модуль загружает сам: консоли он не принадлежит. `QMetaType` из `qgis.PyQt.QtCore` — названия типов полей: число с точкой, текст, целое. `import linereach_core as core` и `import linereach_qgis` — наши два модуля; они лежат в той же папке, и Python найдёт их, когда папка инструмента в списке `sys.path`.

**`BANDS_FILE`.** Путь к файлу интервалов. `Path(__file__).resolve().parent` — папка, где лежит сам модуль алгоритма, то есть папка инструмента; дальше — `config/distance_bands.csv`. Путь строится от модуля, а не от проекта QGIS, поэтому алгоритм найдёт файл интервалов, какой бы проект ни был открыт.

**Кто он.** `name`, `displayName`, `createInstance` — по таблице кирпичика 1. `shortHelpString` — необязательный метод: текст справки, который QGIS показывает в окне алгоритма справа.

**Форма — `initAlgorithm`.** Здесь алгоритм перечисляет свои параметры. Каждый параметр — объект одного из классов `QgsProcessingParameter…`, и у всех одинаковое начало: сначала **имя** для кода, заглавными буквами, потом **подпись** для окна. Дальше у каждого своё:

| Параметр | Класс | Что за поле в окне | Дополнительно |
|---|---|---|---|
| `BUILDINGS` | `QgsProcessingParameterFeatureSource` (источник объектов) | список слоёв проекта | `[Qgis.ProcessingSourceType.VectorPolygon]` — в списке только слои полигонов |
| `LINES` | `QgsProcessingParameterMultipleLayers` (несколько слоёв) | кнопка выбора нескольких слоёв | `Qgis.ProcessingSourceType.VectorLine` — только слои линий |
| `CRS` | `QgsProcessingParameterCrs` (система координат) | выбор системы координат | `"EPSG:25830"` — значение, которое стоит в поле сразу |
| `OUTPUT` | `QgsProcessingParameterFeatureSink` (приёмник объектов) | куда записать результат: временный слой или файл | — |

`self.addParameter(...)` добавляет параметр в форму. Из этих четырёх строк QGIS сам рисует окно с четырьмя полями — ни одной строки кода для окна мы не пишем.

Слово «источник» (source) и «приёмник» (sink) здесь буквальные: из источника объекты текут в расчёт, в приёмник — вытекают. Приёмник не знает заранее, временный это слой или файл GeoPackage: это выбирает человек в окне, а алгоритм просто кладёт в приёмник объекты.

**Коротко:** форма — это список параметров; у каждого имя для кода и подпись для окна, а окно QGIS рисует сам.

## Кирпичик 4. Работа: расчёт и обратная связь

**`processAlgorithm(self, parameters, context, feedback)`** — работа. QGIS вызывает его, когда человек нажал **Run**, и передаёт три вещи:

| Параметр метода | Что это |
|---|---|
| `parameters` | что человек выбрал в окне, по именам параметров |
| `context` | обстановка запуска: проект, правила пересчёта координат |
| `feedback` | связь с человеком: полоса хода работы, кнопка отмены, журнал |

Метод разделён теми же подписями, что все наши скрипты.

**Берём данные.** `self.parameterAsSource(parameters, "BUILDINGS", context)` превращает выбор человека в источник объектов зданий. `parameterAsLayerList` — в список слоёв линий, `parameterAsCrs` — в систему координат. Интервалы читает функция ядра `read_bands` из файла интервалов.

**Проверяем вход.** Две проверки:
- слоёв линий нет совсем — считать не от чего;
- система координат в градусах (`crs.isGeographic()` даёт `True`), например EPSG:4326, — расстояние в градусах нельзя сравнить с интервалами в метрах.

Остановка — через `raise QgsProcessingException(...)`, особую ошибку Processing. QGIS сам покажет её текст там, где запущен алгоритм: в окне алгоритма, в модели или в консоли [2].

**Считаем.** Сначала подготовка:

- `QgsFeatureRequest().setDestinationCrs(crs, context.transformContext())` — запрос объектов, который отдаёт их геометрии уже пересчитанными в систему координат запуска. Если здания или линии лежат в другой системе, алгоритм сам переведёт их в метрическую систему; если в той же — ничего не изменится [4];
- по пространственному индексу на каждый слой линий — словарь `indexes`: имя слоя → индекс. Флаг `FlagStoreFeatureGeometries` велит индексу хранить геометрии линий: без них `nearest_line` не посчитает расстояние;
- поля результата `fields`: все поля слоя зданий (`QgsFields(buildings.fields())` — их копия) и три новых, `QgsField(имя, тип)`: `distance_m` — число с точкой, `line_source` — текст, `band` — целое;
- приёмник: `self.parameterAsSink(...)` отдаёт два значения — сам приёмник `sink` и его адрес `dest_id`, который алгоритм вернёт в конце. Приёмнику передаём поля, тип геометрии зданий и систему координат.

Потом цикл по зданиям. `enumerate(...)` даёт вместе с каждым зданием его номер по порядку `i`, с нуля: он нужен для хода работы [5].

1. `if feedback.isCanceled(): break` — нажата ли кнопка отмены? Если да, `break` выходит из цикла. Проверка стоит в начале каждого прохода, поэтому отмена срабатывает между двумя зданиями [2].
2. `min((nearest_line(...)[0], name) for name, index in indexes.items())` — для каждого слоя линий пара (расстояние до ближайшей линии этого слоя, имя слоя); `min` выбирает пару с самым маленьким расстоянием. Получаем расстояние и источник. Сколько слоёв дано — два, один или пять, — столько пар и сравнивается.
3. `core.band_for_distance(distance, bands)` — интервал по правилу ядра.
4. `QgsFeature(fields)` — новый объект с полями результата; ему ставим геометрию здания и значения: все прежние поля здания и три новых (`building.attributes() + [...]` — два списка подряд).
5. `sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)` — кладём объект в приёмник. `FastInsert` — быстрая запись, без лишних проверок на каждом объекте.
6. `feedback.setProgress(100 * (i + 1) / total)` — сколько процентов сделано; по этому числу движется полоса хода работы [2].

**Проверяем результат.** `feedback.pushInfo(...)` пишет строку в журнал запуска: сколько зданий посчитано и сколько в каждом интервале [2]. `core.count_by_band` считает здания по интервалам; `dict(sorted(...))` ставит интервалы по порядку. Если человек нажал отмену, первое число в строке будет меньше второго — сразу видно, что расчёт неполный.

`return {"OUTPUT": dest_id}` — что отдаёт алгоритм: адрес слоя результата под именем параметра `OUTPUT`.

Расстояние и интервал считаются так же, как в скрипте расстояний и скрипте таблицы. Отличий три. Имена слоёв и система координат больше не записаны в коде: их выбирает человек. В поле `line_source` стоит не `BTN` или `OSM`, а имя слоя, в котором нашлась ближайшая линия: слои теперь любые, и другого имени у слоя нет. И поля `voltage_class`, которое писал скрипт расстояний, в результате алгоритма нет. У каждого слоя линий напряжение записано по-своему: у BTN — кодом класса, у OpenStreetMap — тегом, а в данных сетевой компании поле может называться как угодно или его может не быть вовсе. Чтобы писать класс, алгоритму нужно знать поле напряжения каждого слоя, а такого параметра у него нет. Класс напряжения ближайшей линии по-прежнему даёт скрипт расстояний.

**`LineReachProvider`** — группа LineReach в панели Processing Toolbox. Это класс на основе `QgsProcessingProvider` (Qgs + Processing + Provider — поставщик алгоритмов) [3]. У него три метода: `id` — короткое имя группы для кода, `name` — название в панели, `loadAlgorithms` — какие алгоритмы в группе: `self.addAlgorithm(DistanceToLines())`. Полный адрес алгоритма для кода складывается из имени группы и имени алгоритма: `linereach:distances`.

**Коротко:** работа — это наш расчёт, где имена слоёв пришли из формы, а `feedback` по ходу двигает полосу, проверяет отмену и пишет итог в журнал.

## Кирпичик 5. Группа в панели и запуск

Модуль алгоритма лежит в папке инструмента. Добавим папку в список `sys.path` и возьмём модуль:

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_algorithm
```

```python
Path(linereach_algorithm.__file__).parent == tool_folder
```

```
True
```

```python
linereach_algorithm.BANDS_FILE.exists()
```

```
True
```

Модуль взят из папки инструмента, и файл интервалов он видит.

**Регистрируем группу.** Все алгоритмы QGIS записаны в реестре Processing — в том самом `registry`, у которого мы спрашивали форму буфера. Добавим туда свою группу:

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

Группу мы сначала кладём в переменную `provider`, а потом отдаём реестру. Переменная держит группу, пока открыт QGIS. Если отдать реестру группу без переменной, Python может её выбросить как ненужную, и тогда запуск алгоритма кончится ошибкой `Error creating algorithm from createInstance()`. Так и делают в плагинах QGIS: группа хранится в переменной [9].

`True` — группа зарегистрирована. Спросим реестр об алгоритме по полному адресу:

```python
algorithm = registry.algorithmById("linereach:distances")
```

```python
algorithm.displayName(), algorithm.provider().name()
```

```
('Distance to power lines', 'LineReach')
```

```python
[(p.name(), p.description()) for p in algorithm.parameterDefinitions()]
```

```
[('BUILDINGS', 'Residential buildings'), ('LINES', 'Power line layers'), ('CRS', 'Projected CRS of the run'), ('OUTPUT', 'Buildings with distance and band')]
```

Алгоритм в реестре, в группе LineReach, с четырьмя параметрами нашей формы: имя для кода и подпись для окна.

Если зарегистрировать группу второй раз, реестр откажет:

```python
registry.addProvider(linereach_algorithm.LineReachProvider())
```

```
False
```

Группа с именем `linereach` уже есть. Регистрация живёт до закрытия QGIS: после перезапуска эти команды повторяются. Постоянной группа станет, когда инструмент станет плагином.

**Запуск из консоли.** `processing.run` принимает адрес алгоритма и словарь параметров — тех же, что в форме:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

`"memory:"` для `OUTPUT` — временный слой в памяти. Расчёт идёт несколько секунд. Посмотрим, что пришло:

```python
output = result["OUTPUT"]
```

```python
output.featureCount(), output.crs().authid(), output.fields().names()[-3:]
```

```
(4183, 'EPSG:25830', ['distance_m', 'line_source', 'band'])
```

```python
sorted({f["line_source"] for f in output.getFeatures()})
```

```
['lines_btn', 'lines_osm']
```

Все 4183 жилых здания, в EPSG:25830, с тремя новыми полями в конце (`[-3:]` — три последних имени списка). Источник линии — имя слоя, в котором нашлась ближайшая линия: у части зданий это BTN, у части OpenStreetMap. `{...}` с одним значением внутри — множество: каждое значение в нём один раз.

**Как алгоритм останавливается на плохом входе.** Дадим систему координат в градусах:

```python
processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:4326", "OUTPUT": "memory:"})
```

```
_core.QgsProcessingException: EPSG:4326 is in degrees: give a projected CRS in metres
```

Последняя строка длинного сообщения — наш текст. Над ней QGIS показывает, через какие свои файлы прошёл запуск; читать их не нужно.

И без слоёв линий:

```python
processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": [], "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

```
_core.QgsProcessingException: no power line layer given
```

**Запуск из окна.** Теперь так, как будет работать инженер, который не пишет код:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | открылась панель Processing Toolbox |
| 2 | Processing Toolbox | найти в списке групп **LineReach** и раскрыть её стрелкой слева | под ней алгоритм **Distance to power lines** |
| 3 | Processing Toolbox | двойной щелчок по **Distance to power lines** | открылось окно алгоритма: четыре поля слева, справа текст справки из `shortHelpString` |
| 4 | поле **Residential buildings** | выбрать `residential_buildings` | слой выбран |
| 5 | поле **Power line layers** | кнопка **…** справа от поля → отметить `lines_btn` и `lines_osm` → **OK** | в поле написано `2 input(s) selected` |
| 6 | поле **Projected CRS of the run** | оставить `EPSG:25830` | — |
| 7 | поле **Buildings with distance and band** | оставить `[Create temporary layer]` — временный слой | — |
| 8 | окно алгоритма | **Run** | окно переходит на вкладку **Log**, полоса хода работы идёт до 100 %; в журнале строка `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`; в проекте появился новый слой |

```{figure} ../images/ch07-03-algorithm-dialog.png
:alt: Окно алгоритма Distance to Power Lines перед запуском, вкладка Parameters: в поле Residential buildings выбран `residential_buildings [EPSG:25830]`, в поле Power line layers — `2 input(s) selected`, система координат `EPSG:25830 - ETRS89 / UTM zone 30N`, результат `[Create temporary layer]`; справа текст справки
:width: 80%

Окно алгоритма Distance to Power Lines перед запуском, вкладка Parameters: в поле Residential buildings выбран `residential_buildings [EPSG:25830]`, в поле Power line layers — `2 input(s) selected`, система координат `EPSG:25830 - ETRS89 / UTM zone 30N`, результат `[Create temporary layer]`; справа текст справки.
```

```{figure} ../images/ch07-03-algorithm-log.png
:alt: То же окно после запуска, вкладка Log: версии QGIS и библиотек, время начала, параметры запуска с путями к файлам слоёв, строка `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, время выполнения и имя временного слоя результата
:width: 80%

То же окно после запуска, вкладка Log: версии QGIS и библиотек, время начала, параметры запуска с путями к файлам слоёв, строка `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, время выполнения и имя временного слоя результата.
```

Строка журнала — та самая, что пишет `feedback.pushInfo`. В журнале QGIS добавит и свои строки: параметры запуска, время выполнения, результат. Кнопка **Cancel** над кнопкой **Run** работает, пока идёт расчёт; на Lena расчёт идёт несколько секунд, поэтому успеть нажать её непросто, но если успеть, первое число в строке журнала будет меньше 4183.

## Проверяем результат вторым способом

Скрипт расстояний и скрипт таблицы уже посчитали то же самое и записали в слои `buildings_distance` и `buildings_bands`. Сравним с ними результат алгоритма у каждого здания. Чтобы найти здание по его кадастровому номеру, соберём словарь: номер → объект результата.

```python
by_id = {f["localId"]: f for f in output.getFeatures()}
```

```python
distance_layer = project.mapLayersByName("buildings_distance")[0]
```

```python
bands_layer = project.mapLayersByName("buildings_bands")[0]
```

```python
max(abs(by_id[f["localId"]]["distance_m"] - f["distance_m"]) for f in distance_layer.getFeatures())
```

```
0.004999104114972397
```

```python
sum(1 for f in bands_layer.getFeatures() if by_id[f["localId"]]["band"] != f["band"])
```

```
0
```

Расстояния расходятся не больше чем на полсантиметра: поле скрипта хранит расстояние до сантиметра, а округление до сантиметра сдвигает число самое большее на 0,005 м. Интервалы не разошлись ни у одного здания. Алгоритм считает то же, что скрипты, и числа в журнале — 53, 175, 395, 950 и 2610 зданий по интервалам — те же, что дала таблица интервалов. Это разведочные числа Lena.

Допишем модуль алгоритма в описание инструмента. В `README.md` в таблицу файлов, после строки `linereach_qgis.py`, добавим:

```
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
```

Сохраним и запишем сделанное в историю — рабочий круг git в терминале VS Code (**View → Terminal**). Сначала `git status` и `git diff`, потом:

```
git add linereach_algorithm.py README.md
git commit -m "Processing algorithm Distance to power lines and the LineReach group"
git push
```

## Это интересно

Алгоритм, запущенный из панели Processing Toolbox, QGIS по умолчанию выполняет в отдельном потоке — в фоне, — чтобы окно программы не замирало, пока идёт расчёт [2]. Поэтому во время расчёта можно двигать карту, а кнопка отмены нажимается. Тем же устройством пользуются и другие алгоритмы Processing: наш алгоритм получил его вместе с классом `QgsProcessingAlgorithm`, не написав для этого ни строки.

## Секреты программиста

**Ничего, что зависит от места, в коде.** Имена слоёв, система координат, муниципалитет — параметры, а не строки в коде. Код, в котором записано `lines_btn`, работает только в нашем проекте; код с параметром — в любом.

**Отмена — в начале каждого прохода.** Проверка `feedback.isCanceled()` в начале цикла стоит почти ничего, а человек не ждёт конца расчёта, который ему уже не нужен.

**Ошибка Processing вместо обычной.** `QgsProcessingException` QGIS показывает человеку как понятное сообщение в окне алгоритма; обычная ошибка Python выглядит как поломка программы.

**Итог в журнал.** Одна строка `pushInfo` с числами в конце расчёта — первая проверка, которую человек видит, не открывая слой.

## Новые термины

| Термин | Что значит |
|---|---|
| алгоритм Processing, `QgsProcessingAlgorithm` | класс: кто он, форма (параметры) и работа (расчёт); окно QGIS рисует сам |
| параметр алгоритма, `QgsProcessingParameter…` | одно поле формы: имя для кода, подпись для окна; источник, несколько слоёв, система координат, приёмник |
| приёмник объектов (feature sink) | куда алгоритм кладёт объекты результата: временный слой или файл, по выбору человека |
| `feedback` | связь алгоритма с человеком: ход работы `setProgress`, отмена `isCanceled`, журнал `pushInfo` |
| `QgsProcessingException` | ошибка, которой алгоритм останавливается с понятным сообщением |
| группа алгоритмов, `QgsProcessingProvider` | поставщик алгоритмов: группа LineReach в панели Processing Toolbox |
| модуль алгоритма, `linereach_algorithm.py` | файл в папке инструмента с алгоритмом и группой LineReach |
| реестр Processing | `QgsApplication.processingRegistry()`: список всех групп и алгоритмов QGIS |
| шаблон алгоритма | образец алгоритма QGIS (**Create New Script from Template…**): каркас из пяти методов, источника, приёмника и цикла |

## Возможные ошибки

**`ModuleNotFoundError: No module named 'linereach_algorithm'`** — папку инструмента не добавили в `sys.path` или файл назван иначе.

**`registry.addProvider(...)` отвечает `False`** — группа `linereach` уже зарегистрирована в этом сеансе QGIS. Если модуль алгоритма поправили, закрываем QGIS, открываем проект заново и повторяем `sys.path.append`, `import` и регистрацию группы через `provider`.

**`QgsProcessingException: EPSG:4326 is in degrees: give a projected CRS in metres`** — в поле системы координат выбрана система в градусах. Выбираем метрическую: для Asturias EPSG:25830.

**`QgsProcessingException: no power line layer given`** — в поле слоёв линий ничего не выбрано.

**Группы LineReach нет в панели Processing Toolbox** — группу не зарегистрировали в этом сеансе: регистрация живёт до закрытия QGIS.

**`QgsProcessingException: Error creating algorithm from createInstance()`** — группу отдали реестру без переменной, `registry.addProvider(linereach_algorithm.LineReachProvider())`, и Python её выбросил. Закрываем QGIS, открываем проект заново и регистрируем группу через переменную `provider`.

## Проверьте на своих данных

**Данные сетевой компании.** Если у вас есть слой линий от сетевой компании, добавьте его в поле **Power line layers** вместе с открытыми картами или вместо них. В поле `line_source` будет видно, у каких зданий ближайшая линия нашлась только в этих данных.

**Своя система координат.** За пределами Asturias выберите в поле **Projected CRS of the run** метрическую систему, в которой ваш регион публикует официальные данные: алгоритм сам пересчитает здания и линии в неё.

**Свои интервалы.** Алгоритм читает файл интервалов из папки инструмента. Поменяйте границы в `config/distance_bands.csv` и запустите алгоритм снова — ни строки кода менять не нужно.

## Три вопроса

1. Зачем алгоритму `createInstance`, если класс уже есть?

:::{dropdown} Ответ
QGIS запускает каждый расчёт на отдельной копии алгоритма, чтобы два окна одного алгоритма не мешали друг другу. Копию он получает от `createInstance`.
:::

2. Почему слои линий в форме — список, а не два поля «BTN» и «OpenStreetMap»?

:::{dropdown} Ответ
Открытые карты неполные, и пользователь может дать свои данные о линиях, например от сетевой компании. Список принимает сколько угодно слоёв; алгоритм ищет ближайшую линию во всех и записывает, в каком слое она нашлась.
:::

3. Почему проверка `feedback.isCanceled()` стоит внутри цикла, а не один раз перед ним?

:::{dropdown} Ответ
Человек нажимает отмену во время расчёта. Проверка перед циклом увидела бы кнопку ещё не нажатой; проверка в начале каждого прохода останавливает расчёт между двумя зданиями.
:::

## Три задания

1. Запустите алгоритм из консоли только со слоем линий BTN. Сколько зданий окажется в первом интервале, ближе 10 м?

:::{dropdown} Ответ
```python
result_btn = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": [lines[0]], "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

```python
sum(1 for f in result_btn["OUTPUT"].getFeatures() if f["band"] == 1)
```

```
31
```

31 здание вместо 53: без OpenStreetMap у 22 зданий ближайшая линия ближе 10 м пропадает. От того, какие слои линий даны, результат меняется — поэтому данные сетевой компании так важны. Это разведочные числа Lena.
:::

2. В какой интервал попадает здание ровно в 25 м? Сначала по правилу, потом функцией ядра с файлом интервалов из модуля алгоритма.

:::{dropdown} Ответ
Нижняя граница входит в интервал, верхняя нет: 25 м — начало третьего интервала.

```python
import linereach_core as core
```

```python
core.band_for_distance(25.0, core.read_bands(linereach_algorithm.BANDS_FILE))
```

```
3
```
:::

3. Сколько линий в слое линий BTN и в слое линий OpenStreetMap?

:::{dropdown} Ответ
```python
lines[0].featureCount(), lines[1].featureCount()
```

```
(57, 132)
```
:::

## Источники

1. LineReach, задание `docs/SPEC.md`, версия 0.8: раздел 3 (входные данные: слои линий, в том числе данные сетевой компании), раздел 5 (результат 1), раздел 8 (два слоя кода); план версий `docs/ROADMAP.md`, версия 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS User Guide, Writing new Processing algorithms as Python scripts: обязательные методы, `feedback` (отмена, ход работы, журнал), `QgsProcessingException`, выполнение в отдельном потоке. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/scripts.html> (открыто 24.12.2026).
3. QGIS Python API 4.4: `QgsProcessingAlgorithm` <https://qgis.org/pyqgis/4.4/core/QgsProcessingAlgorithm.html> ; `QgsProcessingProvider` <https://qgis.org/pyqgis/4.4/core/QgsProcessingProvider.html> ; `QgsProcessingParameterFeatureSink` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterFeatureSink.html> ; `QgsProcessingParameterMultipleLayers` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterMultipleLayers.html> ; `QgsProcessingParameterCrs` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterCrs.html>
4. QGIS Python API 4.4: `QgsFeatureRequest.setDestinationCrs` <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html>
5. Python 3.12: классы <https://docs.python.org/3.12/tutorial/classes.html> ; `enumerate` <https://docs.python.org/3.12/library/functions.html#enumerate>
6. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): раздел 12.1–12.2 (разработка на Lena, запуск без изменений на Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Ответы получены у нас 24.12.2026 в QGIS 4.4.0 (macOS) на слоях проекта (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026).
8. QGIS 4.4.0: шаблон алгоритма `python/plugins/processing/script/ScriptTemplate.py` и пункт меню Create New Script from Template… (`AddScriptFromTemplateAction.py`) в установленной программе; тот же код в репозитории QGIS <https://github.com/qgis/QGIS/tree/master/python/plugins/processing/script> (открыто 25.12.2026).
9. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: провайдер хранится в переменной (`self.provider = Provider()`) и передаётся в `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html> (открыто 25.12.2026).
10. QGIS User Guide 4.4, The model designer: модель — цепочка алгоритмов, которая запускается как один алгоритм; окно открывается из меню Processing → Model Designer. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/modeler.html> (открыто 27.12.2026).
