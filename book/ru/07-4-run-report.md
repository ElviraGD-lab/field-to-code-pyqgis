---
title: "Отчёт о запуске: что, на чём и с какими настройками"
---

## Где мы остановились

У инструмента есть алгоритм Processing «Distance to power lines». В его окне человек выбирает жилые здания, один или несколько слоёв линий и систему координат, нажимает **Run** и получает слой: у каждого здания расстояние до ближайшей линии, слой, где эта линия нашлась, и интервал расстояния. Расчёт идёт на функциях ядра и модуля слоя QGIS, итог по интервалам пишется в журнал окна.

Но после расчёта не остаётся следа, по которому его можно было бы повторить. Через месяц никто не скажет, какие файлы зданий и линий были на входе, какие границы интервалов стояли в файле интервалов и в какой версии QGIS всё считалось. Журнал окна исчезает вместе с окном.

Сегодня алгоритм научится писать **отчёт о запуске**: короткий текстовый файл, где записано, что запускали, на каких файлах, с какими настройками и что получилось. Каждый входной файл в отчёте опознаётся по контрольной сумме.

Файлы урока. Новое имя одно:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach/linereach_algorithm.py` | **модуль алгоритма** | модуль: алгоритм Processing и группа LineReach в панели Processing Toolbox |
| `linereach/linereach_core.py` | **ядро** | модуль: правила и расчёты без карты |
| `linereach/config/distance_bands.csv` | **файл интервалов** | файл настроек: границы интервалов расстояния |
| `output/run_report.txt` | **отчёт о запуске** | новый: текстовый файл, который алгоритм пишет при каждом запуске; так мы будем называть его до конца книги |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Версия 0.2 делает из скриптов инструмент: тот же расчёт одним алгоритмом Processing, с настройками в файлах и **отчётом о запуске**, в QGIS 3.44 и 4.x [1].

В задании отчёт о запуске — результат 6: входные данные, их даты и версии, версия инструмента, параметры; формат — текст; нужен он тому, кто повторяет расчёт [1]. Это единственный новый результат версии 0.2 [1].

Для LineReach study отчёт — доказательство. По регистрации инструмент разрабатывается на Lena, а потом запускается без изменений на Cabrales [6]. «Без изменений» нужно уметь показать: та же версия инструмента, тот же файл интервалов, та же система координат. Два отчёта о запуске, положенные рядом, показывают это строка в строку.

## Подготовка

Модуль алгоритма изменится, а Python помнит модуль, загруженный раньше. Поэтому начнём с чистого QGIS.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS | закрыть QGIS полностью: **QGIS → Quit QGIS** на macOS, **Project → Exit QGIS** на Windows и Linux | окно QGIS закрылось |
| 2 | Finder на macOS, Проводник на Windows, файловый менеджер на Linux | открыть рабочую папку `linereach_lena` и двойным щелчком открыть `linereach_lena.qgz` | открылся проект QGIS со слоями проекта |
| 3 | QGIS | **Plugins → Python Console** | внизу открылась консоль Python |
| 4 | VS Code | **File → Open Folder…** → папка инструмента `linereach` → **Open** | слева список файлов папки инструмента |

Ответы в этом уроке — наши [7].

## Что мы хотим узнать

Что записать о запуске, чтобы его можно было повторить и проверить, и как алгоритм сам записывает это в файл.

Картина урока:

```
Run  (the window or processing.run)
  form:  BUILDINGS, LINES, CRS, NOTE (new)  ->  OUTPUT, REPORT (new)
  work:  the same calculation for every building
  at the end the algorithm writes run_report.txt:
     tool        LineReach 0.2.dev0, algorithm linereach:distances
     run         date and time of the run
     QGIS        version of QGIS
     Python      version of Python
     area and data dates   the note from the form
     CRS of the run
     buildings   layer, features, file, SHA-256 of the file
     lines       one line for every line layer
     settings    config/distance_bands.csv, SHA-256
     result      buildings by band
```

Схема читается сверху вниз. Запуск — из окна или из консоли — тот же, что раньше. В форме два новых поля. Первое, `NOTE`, — заметка человека: какая территория и каких дат данные. Второе, `REPORT`, — куда положить отчёт о запуске. Работа алгоритма не меняется: тот же расчёт по каждому зданию. В самом конце алгоритм пишет отчёт. В отчёте десять видов строк, сверху вниз: инструмент и его версия, время запуска, версии QGIS и Python, заметка о территории и датах, система координат, входной слой зданий, по строке на каждый слой линий, файл интервалов и итог расчёта. Входные файлы и файл интервалов записаны с контрольной суммой SHA-256.

По шагам:

1. **Что записать о запуске.** Какие строки нужны тому, кто повторяет расчёт, и почему.
2. **Контрольная сумма — отпечаток файла.** Как узнать, что файл тот же самый.
3. **Два новых поля формы.** Текстовое поле и поле файла результата.
4. **Алгоритм пишет отчёт.** Новые строки модуля алгоритма.
5. **Запуск и отчёт.** Из консоли и из окна.

Новое умение урока — записывать, что именно посчитано: версии, входные файлы с контрольными суммами, настройки и итог. Код урока относится к слою QGIS.

Проверка урока: контрольные суммы в отчёте совпадают с суммами, которые посчитает другая программа — `shasum` в терминале; второй запуск на тех же файлах даёт тот же отчёт, кроме строки времени.

## Данные урока

Новых данных нет. Работаем со слоями проекта QGIS в EPSG:25830:

| Слой | Откуда | Подпись |
|---|---|---|
| `residential_buildings` в `output/buildings.gpkg` | кадастр, выпуск 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` в `output/lines.gpkg` | BTN, выпуск 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` в `output/lines.gpkg` | OpenStreetMap, данные до 13.12.2026 | © OpenStreetMap contributors |

Эти даты мы и запишем в заметку отчёта.

## Кирпичик 1. Что записать о запуске

Представим человека, который через полгода получил наш слой зданий с интервалами и хочет повторить расчёт: инженера сетевой компании, рецензента статьи или нас самих на Cabrales. Что ему нужно знать?

| Вопрос того, кто повторяет | Строка отчёта | Откуда алгоритм это берёт |
|---|---|---|
| Каким инструментом считали? | `tool`: название, версия, полный адрес алгоритма | версия записана в модуле алгоритма; адрес — `self.id()` |
| Когда? | `run`: дата и время запуска | часы компьютера |
| В какой программе? | `QGIS`, `Python`: версии | `Qgis.version()`, `platform.python_version()` |
| Какая территория, данные каких дат? | `area and data dates`: заметка | поле формы `NOTE`: пишет человек |
| В какой системе координат мерили? | `CRS of the run` | поле формы `CRS` |
| На каких файлах? | `buildings`, `lines`: слой, число объектов, файл, контрольная сумма | слои из формы |
| С какими границами интервалов? | `settings`: файл интервалов и его контрольная сумма | файл интервалов в папке инструмента |
| Что получилось? | `result`: зданий по интервалам | та же строка, что в журнале окна |

Две строки требуют пояснения.

**Версия инструмента.** До сих пор у LineReach не было записанного номера версии. Запишем его в модуль алгоритма: `TOOL_VERSION = "0.2.dev0"`. Так номер версии пишут по правилам Python, PEP 440: окончание `.dev0` значит «работа над версией, ещё не сама версия»; по этим правилам `0.2.dev0` идёт раньше `0.2` [5]. Когда версия 0.2 будет готова, номер станет `"0.2"`.

**Заметка о территории и датах.** Дата выпуска кадастра или BTN нигде внутри файла `buildings.gpkg` не записана: алгоритм её не узнает. Код муниципалитета он тоже не знает: здания приходят уже отобранными. Поэтому эти сведения пишет человек в поле формы, а алгоритм переносит их в отчёт как есть. Проверить заметку алгоритм не может. Зато он может однозначно опознать сами файлы — это следующий кирпичик.

**Коротко:** отчёт о запуске отвечает на вопросы «чем, когда, в какой программе, на каких файлах, с какими настройками и что получилось»; то, чего алгоритм знать не может, — территорию и даты данных — пишет человек.

## Кирпичик 2. Контрольная сумма — отпечаток файла

Имя файла ничего не доказывает: `buildings.gpkg` может лежать в двух папках с разным содержимым. Дата изменения файла тоже: она говорит, когда файл трогали, а не что в нём лежит. Нужен способ сказать «это тот же самый файл, байт в байт».

Такой способ — **контрольная сумма**. Программа читает все байты файла и по особому правилу считает из них короткую строку. Правило SHA-256 даёт строку из 64 знаков — цифр и букв от a до f. Свойство, ради которого её считают: изменился хотя бы один байт — сумма другая, и совсем не похожая на прежнюю. Поэтому одинаковые суммы у двух файлов на практике значат, что файлы одинаковые.

Проверим на двух словах, которые отличаются одной буквой. Модуль `hashlib`, который считает такие суммы, есть в Python без установки [4]:

```python
import hashlib
```

```python
hashlib.sha256(b"LineReach").hexdigest()
```

```
'20632105654da6aa7b03e442b834c4146c025f912414f8e8412ca50734834c7e'
```

```python
hashlib.sha256(b"Linereach").hexdigest()
```

```
'14f8740aa7841fe56d019c6dd04764e2ea6a86e89030573bfa3874881378986b'
```

`b"LineReach"` — не строка, а **байты**: буква `b` перед кавычками говорит Python, что это сырые байты, как в файле. `hashlib.sha256(...)` считает из байтов сумму способом SHA-256, `hexdigest()` записывает её цифрами и буквами. Одна маленькая буква вместо большой — и от прежней суммы не осталось ничего общего.

Теперь сумма настоящего файла. Возьмём папку `output` проекта:

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
```

```python
hashlib.sha256((output_folder / "buildings.gpkg").read_bytes()).hexdigest()
```

```
'76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940'
```

`read_bytes()` читает все байты файла. Это отпечаток нашего файла зданий: у любого другого файла, в котором поменялось хоть одно здание, сумма будет другой.

У вас сумма будет другой, и это не ошибка. Файл `buildings.gpkg` на вашем компьютере записали ваши запуски скриптов, а GeoPackage хранит внутри время последней записи [10]. Здания те же, но байты файла у каждого свои, а значит, и сумма своя.

Одна особенность. В одном файле GeoPackage может лежать несколько слоёв: в `lines.gpkg` — и линии BTN, и линии OpenStreetMap. Сумма считается по всему файлу, поэтому у обоих слоёв линий она будет одна и та же. И если поменять любой из этих слоёв, сменится сумма у обоих.

**Коротко:** контрольная сумма SHA-256 — отпечаток файла из 64 знаков; одинаковые суммы — одинаковые файлы, изменился один байт — другая сумма.

## Кирпичик 3. Два новых поля формы

В форме алгоритма появятся два поля. Классы для них найдём так же, как любое поле: у готового алгоритма QGIS с похожим полем.

**Текстовое поле.** Нужно поле, куда человек впишет строку. Такое поле есть у калькулятора полей: туда пишут имя нового поля.

```python
registry = QgsApplication.processingRegistry()
```

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:fieldcalculator").parameterDefinitions()][:2]
```

```
[('INPUT', 'QgsProcessingParameterFeatureSource'), ('FIELD_NAME', 'QgsProcessingParameterString')]
```

Текстовое поле — `QgsProcessingParameterString` (String — «строка») [3].

**Поле файла результата.** Нужно поле, где человек выбирает, куда сохранить файл. Алгоритм Basic statistics for fields считает статистику поля и сохраняет её в файл HTML:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:basicstatisticsforfields").parameterDefinitions()]
```

```
[('INPUT_LAYER', 'QgsProcessingParameterFeatureSource'), ('FIELD_NAME', 'QgsProcessingParameterField'), ('OUTPUT', 'QgsProcessingParameterFeatureSink'), ('OUTPUT_HTML_FILE', 'QgsProcessingParameterFileDestination')]
```

Поле файла результата — `QgsProcessingParameterFileDestination` (File Destination — «куда записать файл») [3]. Это родственник приёмника объектов: приёмник принимает объекты слоя, а это поле даёт путь, по которому алгоритм сам запишет файл.

В модуле алгоритма, в методе `initAlgorithm`, они записываются так — это строки файла, а не команды для консоли:

```python
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
```

```python
        self.addParameter(QgsProcessingParameterFileDestination(
            "REPORT", "Run report", "Text files (*.txt)"))
```

У текстового поля, как у всех полей, сначала имя для кода, потом подпись для окна. `optional=True` делает поле необязательным: алгоритм запустится и с пустой заметкой, а в отчёте будет написано `not given`. В окне QGIS сам допишет к подписи такого поля `[optional]`. У поля файла результата третий аргумент — какие файлы предлагать в окне сохранения: текстовые, с окончанием `.txt` [3].

Значения полей в работе алгоритма берутся так же, как остальные, — методами `parameterAs…`:

| Поле | Метод | Что отдаёт |
|---|---|---|
| `NOTE` | `self.parameterAsString(parameters, "NOTE", context)` | строку заметки, пустую, если ничего не вписали |
| `REPORT` | `self.parameterAsFileOutput(parameters, "REPORT", context)` | путь к файлу отчёта |
| `BUILDINGS` | `self.parameterAsVectorLayer(parameters, "BUILDINGS", context)` | сам слой зданий: у него можно спросить, из какого он файла |

Третья строка нужна потому, что источник объектов, который алгоритм уже берёт для расчёта, отдаёт объекты, но не говорит, из какого файла они пришли. Слой — говорит [3].

**Коротко:** заметка — текстовое поле `QgsProcessingParameterString`, необязательное; место отчёта — поле файла результата `QgsProcessingParameterFileDestination`; их значения берутся методами `parameterAsString` и `parameterAsFileOutput`.

## Кирпичик 4. Алгоритм пишет отчёт

Откуда слой знает свой файл? У каждого слоя QGIS есть метод `source()` — адрес источника [3]. У слоя из GeoPackage адрес состоит из двух частей через вертикальную черту `|`: путь к файлу и имя слоя внутри файла. Посмотрим на вторую часть и на имя файла из первой:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
buildings.source().split("|")[1]
```

```
'layername=residential_buildings'
```

```python
Path(buildings.source().split("|")[0]).name
```

```
'buildings.gpkg'
```

`split("|")` режет адрес по вертикальной черте, `[0]` — путь к файлу, `Path(...).name` — только имя файла, без папок. В отчёт пойдёт имя файла, а не полный путь: путь содержит имя пользователя компьютера и у каждого свой, а для опознания файла хватает имени и контрольной суммы.

Теперь новый текст модуля алгоритма. Изменения — в шести местах:

| Где в модуле | Что нового |
|---|---|
| описание модуля сверху | строка: каждый запуск пишет отчёт |
| `import` | `datetime`, `hashlib`, `platform`; два класса полей: `QgsProcessingParameterFileDestination`, `QgsProcessingParameterString` |
| после `import` | `TOOL_VERSION` и две функции: `sha256_of` — контрольная сумма файла, `describe_layer` — строка отчёта о слое |
| `shortHelpString` | предложение об отчёте |
| `initAlgorithm` | поля `NOTE` и `REPORT` |
| `processAlgorithm` | взять заметку, путь отчёта и слой зданий; итог — в переменную `summary`; в конце шаг `# Save`: собрать и записать отчёт; вернуть и `REPORT` |

Сам расчёт — цикл по зданиям — не меняется ни в одной строке.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | VS Code, список файлов слева | щелчок по `linereach_algorithm.py` | файл открылся справа |
| 2 | файл `linereach_algorithm.py` | выделить весь текст: **Cmd+A** на macOS, **Ctrl+A** на Windows и Linux | весь текст выделен |
| 3 | файл `linereach_algorithm.py` | вставить вместо него весь текст ниже | новый текст в файле |
| 4 | VS Code | **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux | точка у имени файла на вкладке исчезла: файл сохранён |

```python
"""LineReach algorithm for QGIS Processing: distance from every residential building to the nearest power line.

A module: it defines the algorithm and its provider, and prints nothing.
The calculation uses the core (linereach_core.py) and the QGIS layer module (linereach_qgis.py) next to this file.
Every run writes a run report: what was run, on which files, with which settings.
"""

from datetime import datetime
from pathlib import Path
import hashlib
import platform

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
    QgsProcessingParameterFileDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterString,
    QgsProcessingProvider,
    QgsSpatialIndex,
)
from qgis.PyQt.QtCore import QMetaType

import linereach_core as core
import linereach_qgis

# Version of LineReach as PEP 440 writes it: "0.2.dev0" is the work towards version 0.2.
TOOL_VERSION = "0.2.dev0"
BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"


def sha256_of(path: Path) -> str:
    """The SHA-256 checksum of a file, in letters and digits."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe_layer(layer, count: int) -> str:
    """One line of the run report about an input layer: its name, features, file and the checksum of the file."""
    path = Path(layer.source().split("|")[0])
    if not path.is_file():
        return f"{layer.name()}, {count} features, not saved in a file"
    return f"{layer.name()}, {count} features, file {path.name}, SHA-256 {sha256_of(path)}"


class DistanceToLines(QgsProcessingAlgorithm):
    """For every residential building: the distance to the nearest line of any given layer, its layer and the band."""

    def name(self):
        return "distances"

    def displayName(self):
        return "Distance to power lines"

    def shortHelpString(self):
        return ("For every residential building, the distance in metres from its wall to the nearest line "
                "of any of the given line layers, the name of that layer and the distance band "
                "from config/distance_bands.csv. The distance is measured in the projected CRS of the run. "
                "The run report records the versions, the note on the area and data dates, the input files "
                "with their checksums, the settings and the result.")

    def createInstance(self):
        return DistanceToLines()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "BUILDINGS", "Residential buildings", [Qgis.ProcessingSourceType.VectorPolygon]))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterCrs(
            "CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Buildings with distance and band"))
        self.addParameter(QgsProcessingParameterFileDestination(
            "REPORT", "Run report", "Text files (*.txt)"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        buildings = self.parameterAsSource(parameters, "BUILDINGS", context)
        buildings_layer = self.parameterAsVectorLayer(parameters, "BUILDINGS", context)
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        report_path = self.parameterAsFileOutput(parameters, "REPORT", context)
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
        summary = f"{len(building_bands)} buildings of {total}; buildings by band: {dict(sorted(counts.items()))}"
        feedback.pushInfo(summary)

        # Save
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"buildings: {describe_layer(buildings_layer, total)}",
        ]
        report += [f"lines: {describe_layer(layer, layer.featureCount())}" for layer in line_layers]
        report.append(f"settings: config/distance_bands.csv, SHA-256 {sha256_of(BANDS_FILE)}")
        report.append(f"result: {summary}")
        Path(report_path).write_text("\n".join(report) + "\n", encoding="utf-8")
        return {"OUTPUT": dest_id, "REPORT": report_path}


class LineReachProvider(QgsProcessingProvider):
    """The LineReach group in the Processing Toolbox."""

    def id(self):
        return "linereach"

    def name(self):
        return "LineReach"

    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

Разберём новое сверху вниз.

**`sha256_of(path)`** — та же контрольная сумма, что во втором кирпичике, только в функции: путь к файлу → 64 знака. Функция нужна в двух местах — для слоёв и для файла интервалов.

**`describe_layer(layer, count)`** собирает строку отчёта о входном слое: имя слоя, число объектов, имя файла и его контрольная сумма. Число объектов приходит отдельным аргументом: у слоя зданий считаем объекты источника, `total`, — если человек отметил в окне **Selected features only**, это число выбранных зданий, а не всех. Если слой не лежит в файле — например, временный слой в памяти, — проверка `path.is_file()` это заметит, и в отчёте будет `not saved in a file`: контрольную сумму считать не из чего.

**Берём данные.** Три новые строки: слой зданий `buildings_layer`, заметка `note`, путь отчёта `report_path`.

**Проверяем результат.** Строка итога теперь сначала кладётся в переменную `summary`: она нужна и в журнале, и в отчёте.

**Сохраняем.** Отчёт — список строк `report`. Каждая строка — f-строка с подписью и значением:
- `self.id()` — полный адрес алгоритма, `linereach:distances`: QGIS складывает его из имени группы и имени алгоритма;
- `datetime.now().astimezone().isoformat(timespec='seconds')` — дата и время запуска в виде ISO 8601, с поясом времени, до секунды [4];
- `Qgis.version()` и `platform.python_version()` — версии QGIS и Python [3, 4];
- `note or 'not given'` — заметка, а если она пустая, слова `not given`: пустая строка для `or` — как «нет», и тогда берётся то, что справа;
- `report += [... for layer in line_layers]` — по строке на каждый слой линий, сколько их ни дали;
- `"\n".join(report)` склеивает строки списка, ставя между ними перенос строки `\n`;
- `Path(report_path).write_text(..., encoding="utf-8")` записывает текст в файл: пара к знакомому `read_text` [4].

Алгоритм возвращает теперь два результата: `{"OUTPUT": dest_id, "REPORT": report_path}`.

**Коротко:** две функции — контрольная сумма и строка о слое; в конце работы алгоритм собирает список строк отчёта и записывает его в файл; расчёт не меняется.

## Кирпичик 5. Запуск и отчёт

Модуль алгоритма лежит в папке инструмента. Добавим папку в `sys.path`, возьмём модуль и проверим, что это новый текст: у него есть версия.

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
linereach_algorithm.TOOL_VERSION
```

```
'0.2.dev0'
```

Регистрируем группу LineReach в реестре и смотрим форму алгоритма:

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

Группу мы сначала кладём в переменную `provider`, а потом отдаём реестру. Переменная держит группу, пока открыт QGIS. Если отдать реестру группу без переменной, Python может её выбросить как ненужную, и тогда запуск алгоритма кончится ошибкой `Error creating algorithm from createInstance()`. Так и делают в расширениях QGIS: группа хранится в переменной [9].

```python
algorithm = registry.algorithmById("linereach:distances")
```

```python
[(p.name(), p.description()) for p in algorithm.parameterDefinitions()]
```

```
[('BUILDINGS', 'Residential buildings'), ('LINES', 'Power line layers'), ('CRS', 'Projected CRS of the run'), ('NOTE', 'Area and data dates, for the run report'), ('OUTPUT', 'Buildings with distance and band'), ('REPORT', 'Run report')]
```

Шесть полей: четыре прежних и два новых.

**Запуск из консоли.** Слои линий и заметка:

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

В заметке территория с кодом муниципалитета Lena по INE, 33033, и даты данных — те, что в таблице данных урока. Отчёт положим в папку `output` проекта:

```python
report_file = output_folder / "run_report.txt"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(report_file)})
```

Расчёт идёт несколько секунд. Алгоритм вернул путь отчёта — тот, что мы дали:

```python
result["REPORT"] == str(report_file)
```

```
True
```

Прочитаем отчёт:

```python
print(report_file.read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.2.dev0, algorithm linereach:distances
run: 2026-12-25T20:44:42+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
```

Всё на месте. Наш инструмент, версия `0.2.dev0`, полный адрес алгоритма. Время запуска — у вас будет своё. QGIS 4.4.0 и Python 3.12.11. Заметка о территории и датах. Система координат EPSG:25830. 4183 здания из файла `buildings.gpkg`, 57 линий BTN и 132 линии OpenStreetMap — оба слоя из `lines.gpkg`, поэтому сумма у них одна. Файл интервалов с суммой. И итог — те же 53, 175, 395, 950 и 2610 зданий по интервалам, что в журнале.

Контрольные суммы у вас будут свои, и с нашими они не совпадут. Это не ошибка. Файлы `buildings.gpkg` и `lines.gpkg` записали ваши запуски скриптов, а GeoPackage хранит внутри время последней записи [10]: здания и линии те же, но байты у каждого свои. Файл интервалов — текст, и в нём сумму меняет даже невидимое: пробел в конце строки или другой знак конца строки. Совпасть должно другое, и это мы проверим ниже: суммы в вашем отчёте — с суммами, которые посчитает на тех же файлах другая программа, и два ваших запуска — между собой.

**Запуск из окна.**

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | открылась панель Processing Toolbox |
| 2 | Processing Toolbox | раскрыть группу **LineReach**, двойной щелчок по **Distance to power lines** | открылось окно алгоритма; в нём новые поля **Area and data dates, for the run report [optional]** и, внизу раздела **Outputs**, **Run report** |
| 3 | поле **Residential buildings** | выбрать `residential_buildings` | слой выбран |
| 4 | поле **Power line layers** | кнопка **…** справа от поля → отметить `lines_btn` и `lines_osm` → **OK** | в поле написано `2 input(s) selected` |
| 5 | поле **Area and data dates, for the run report [optional]** | вписать `Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13` | заметка в поле |
| 6 | поля **Buildings with distance and band** и **Run report** | ничего не менять | в поле слоя стоит `[Create temporary layer]`: слой будет временным, в памяти; отчёт QGIS сам положит в файл во временной папке |
| 7 | окно алгоритма | **Run** | окно переходит на вкладку **Log**; в журнале строка `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, а в разделе **Results** — `REPORT:` и путь к файлу `REPORT.txt` во временной папке QGIS; путь — ссылка, щелчок по ней открывает папку с этим файлом (у нас на macOS — в Finder) |

```{figure} ../images/ch07-04-report-fields.png
:alt: Окно алгоритма Distance to Power Lines, вкладка Parameters, после шага 5: поле Area and data dates, for the run report с вписанной заметкой, ниже раздел Outputs с полями Buildings with distance and band и Run report
:width: 80%

Окно алгоритма Distance to Power Lines, вкладка Parameters, после шага 5: поле Area and data dates, for the run report с вписанной заметкой, ниже раздел Outputs с полями Buildings with distance and band и Run report.
```

```{figure} ../images/ch07-04-run-log.png
:alt: Окно алгоритма после шага 7, вкладка Log: параметры запуска с заметкой `NOTE`, строка `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, в разделе Results — `REPORT:` и ссылка на файл `REPORT.txt` во временной папке QGIS
:width: 80%

Окно алгоритма после шага 7, вкладка Log: параметры запуска с заметкой `NOTE`, строка `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, в разделе Results — `REPORT:` и ссылка на файл `REPORT.txt` во временной папке QGIS.
```

**Коротко:** из консоли отчёт ложится туда, куда мы сказали ключом `REPORT`; из окна QGIS кладёт его во временную папку и показывает путь в журнале; текст отчёта один и тот же.

## Проверяем результат вторым способом

**Суммы другой программой.** Контрольные суммы в отчёте посчитал Python. Посчитаем их программой операционной системы и сравним. У нас на macOS это `shasum`; команды для Linux и Windows — в таблице под ответом.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | VS Code | **Terminal → New Terminal** | внизу открылся терминал в папке инструмента `linereach` |
| 2 | терминал | вписать команду своей системы и нажать **Enter**; у нас, на macOS, — команда ниже | три строки: сумма и имя файла |

```bash
shasum -a 256 ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv
```

```
76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940  ../linereach_lena/output/buildings.gpkg
5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659  ../linereach_lena/output/lines.gpkg
dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97  config/distance_bands.csv
```

```{figure} ../images/ch07-04-shasum.png
:alt: Терминал VS Code в папке `linereach`: команда `shasum -a 256` и три суммы — те же, что в отчёте
:width: 80%

Терминал VS Code в папке `linereach`: команда `shasum -a 256` и три суммы — те же, что в отчёте.
```

`-a 256` — способ SHA-256; `../` — на папку выше, туда, где рядом с папкой инструмента лежит рабочая папка `linereach_lena`. Все три суммы совпадают с отчётом знак в знак. У вас суммы свои, а сравнивать их надо так же: со строками `buildings`, `lines` и `settings` вашего отчёта.

Та же проверка в трёх системах:

| Система | Команда в терминале VS Code, в папке инструмента `linereach` | Проверено |
|---|---|---|
| macOS | `shasum -a 256 ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv` | у нас |
| Linux | `sha256sum ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv` [11] | по документации, на нашем компьютере не проверено |
| Windows, PowerShell | `Get-FileHash ..\linereach_lena\output\buildings.gpkg, ..\linereach_lena\output\lines.gpkg, config\distance_bands.csv` [8] | по документации, на нашем компьютере не проверено |

`Get-FileHash` по умолчанию считает SHA-256 и печатает сумму прописными буквами, от `A` до `F` вместо `a`–`f` [8]: знаки те же, регистр букв при сравнении не важен.

**Второй запуск — тот же отчёт.** Запустим алгоритм ещё раз на тех же файлах, с отчётом в другой файл, и сравним два отчёта построчно:

```python
second_file = output_folder / "run_report_2.txt"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(second_file)})
```

```python
first = report_file.read_text(encoding="utf-8").splitlines()
```

```python
second = second_file.read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(first, second) if line != other]
```

```
['run']
```

`splitlines()` режет текст на список строк. `zip(first, second)` идёт по двум спискам парами: первая строка с первой, вторая со второй. Отбираем пары, где строки разные, и печатаем подпись строки — то, что до двоеточия. Разошлась только строка `run`: время запуска. Версии, файлы, суммы, настройки и итог — те же. Это и значит «запуск повторён без изменений».

Модуль алгоритма изменился — запишем это в историю. В терминале VS Code, в папке инструмента, сначала `git status` и `git diff`, потом команды, которые мы уже знаем:

```
git add linereach_algorithm.py
git commit -m "Run report: versions, note on area and data dates, input files with SHA-256, settings and result"
git push
```

## Это интересно

Алгоритм с формой можно не только запускать по одному. Через **Processing → Model Designer** из алгоритмов панели Processing Toolbox собирают модель — цепочку шагов, которая сама запускается как один алгоритм и повторяется с другими входными данными [2]. Не всякий алгоритм туда попадает: у него должны быть заранее известны входы и выходы [2]. У нашего они известны — шесть полей формы, — так что «Distance to power lines» может стать одним шагом такой цепочки, например после отбора зданий одного муниципалитета.

## Секреты программиста

**Чего код знать не может — спроси у человека и запиши как есть.** Дату выпуска данных алгоритм не узнает, но заметка человека в отчёте лучше, чем ничего. А контрольная сумма рядом с ней однозначно привязывает заметку к файлам.

**В отчёт — имя файла, не путь.** Полный путь у каждого свой и выдаёт имя пользователя компьютера. Для опознания файла хватает имени и контрольной суммы.

**Сумма — по всему файлу.** У файла GeoPackage с несколькими слоями сумма общая: поменяли один слой — сменилась сумма у всех слоёв этого файла. Для отчёта это честно: файл уже не тот.

**Время — с поясом.** `astimezone()` добавляет к времени пояс, `+01:00`. Без пояса «17:07» в Мадриде и «17:07» в Лондоне — разные моменты.

## Новые термины

| Термин | Что значит |
|---|---|
| отчёт о запуске | текстовый файл, который алгоритм пишет при каждом запуске: версии, заметка, система координат, входные файлы с контрольными суммами, настройки, итог; результат 6 инструмента |
| контрольная сумма, SHA-256 | короткая строка, посчитанная по всем байтам файла; у SHA-256 в ней 64 знака; изменился один байт — сумма другая |
| байты, `b"…"` | сырое содержимое файла или текста, как оно лежит на диске; буква `b` перед кавычками |
| текстовое поле, `QgsProcessingParameterString` | поле формы для строки, которую пишет человек |
| поле файла результата, `QgsProcessingParameterFileDestination` | поле формы: куда алгоритм запишет файл |
| версия инструмента, `TOOL_VERSION` | номер версии LineReach по правилам PEP 440; `0.2.dev0` — работа над версией 0.2 |

## Возможные ошибки

**`AttributeError: module 'linereach_algorithm' has no attribute 'TOOL_VERSION'`** — Python взял модуль, загруженный раньше, до изменений, или файл не сохранён. Сохраняем файл, закрываем QGIS, открываем проект заново и повторяем `sys.path.append`, `import` и регистрацию группы через `provider`.

**`QgsProcessingException: Unable to execute algorithm` и `Incorrect parameter value for REPORT`** — в `processing.run` нет ключа `REPORT`. Поле отчёта обязательное: даём путь к файлу.

**`FileNotFoundError: [Errno 2] No such file or directory: …/run_report.txt`** — папки, в которую должен лечь отчёт, нет. Алгоритм папок не создаёт: даём путь в существующую папку, например `output`.

**`NameError: name 'hashlib' is not defined`** — в консоли не выполнили `import hashlib`.

**В отчёте `area and data dates: not given`** — заметку не вписали. Расчёт от этого не меняется, но отчёт теряет территорию и даты данных: запускаем снова с заметкой.

**`QgsProcessingException: Error creating algorithm from createInstance()`** — группу отдали реестру без переменной, `registry.addProvider(linereach_algorithm.LineReachProvider())`, и Python её выбросил. Закрываем QGIS, открываем проект заново и регистрируем группу через переменную `provider`.

## Проверьте на своих данных

**Свои даты.** Впишите в заметку территорию и даты своих данных: дату выпуска кадастра, дату выпуска карты линий, дату выгрузки OpenStreetMap и, если есть, данных сетевой компании. Через полгода только эта строка скажет, какого времени была картина.

**Данные сетевой компании.** Дайте их слой в поле **Power line layers**. В отчёте появится ещё одна строка `lines` — с именем этого слоя, его файлом и суммой. Если слой не сохранён в файл, в строке будет `not saved in a file`: сохраните слой в GeoPackage, чтобы у отчёта был отпечаток.

**Два муниципалитета рядом.** Запустите алгоритм на другом муниципалитете и положите два отчёта рядом. Строки `tool`, `CRS of the run` и `settings` должны совпасть: это и есть «без изменений».

## Три вопроса

1. Почему в отчёте нужна контрольная сумма, если уже есть имя файла?

:::{dropdown} Ответ
Имя ничего не говорит о содержимом: файл с тем же именем может лежать в другой папке или быть изменён. Сумма меняется, если поменялся хоть один байт, поэтому одинаковые суммы значат одинаковые файлы.
:::

2. Почему у слоёв `lines_btn` и `lines_osm` в отчёте одна и та же сумма?

:::{dropdown} Ответ
Оба слоя лежат в одном файле `lines.gpkg`, а сумма считается по всему файлу.
:::

3. Почему дату выпуска кадастра пишет человек, а не алгоритм?

:::{dropdown} Ответ
Внутри файла зданий эта дата не записана, и алгоритм её не узнает. Человек знает её из источника данных; алгоритм переносит заметку в отчёт как есть, а контрольная сумма привязывает её к файлу.
:::

## Три задания

1. Посчитайте в консоли контрольную сумму файла интервалов функцией модуля алгоритма и сравните со строкой `settings` отчёта.

:::{dropdown} Ответ
```python
linereach_algorithm.sha256_of(linereach_algorithm.BANDS_FILE)
```

```
'dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97'
```

Та же сумма, что в строке `settings`. У вас она может быть другой, чем у нас: важно, что ответ ячейки совпадает со строкой `settings` вашего отчёта.
:::

2. У скольких зданий ближайшая линия нашлась в слое линий OpenStreetMap? Возьмите слой результата последнего запуска.

:::{dropdown} Ответ
```python
output = result["OUTPUT"]
```

```python
sum(1 for f in output.getFeatures() if f["line_source"] == "lines_osm")
```

```
1939
```

У 1939 зданий из 4183. Это разведочные числа Lena.
:::

3. В какой интервал попадает здание ровно в 100 м? Сначала по правилу, потом функцией ядра с файлом интервалов из модуля алгоритма.

:::{dropdown} Ответ
Нижняя граница входит в интервал, верхняя нет. Четвёртый интервал — от 50 до 100 м, без 100; пятый начинается со 100 м.

```python
import linereach_core as core
```

```python
core.band_for_distance(100.0, core.read_bands(linereach_algorithm.BANDS_FILE))
```

```
5
```
:::

## Источники

1. LineReach, задание `docs/SPEC.md`, версия 0.8: раздел 5 (результат 6, отчёт о запуске); план версий `docs/ROADMAP.md`, версия 0.2 (+ результат 6). <https://github.com/ElviraGD-lab/linereach>
2. QGIS User Guide: Writing new Processing algorithms as Python scripts <https://docs.qgis.org/4.4/en/docs/user_manual/processing/scripts.html> ; The graphical modeler (Model Designer, какие алгоритмы попадают в модель) <https://docs.qgis.org/4.4/en/docs/user_manual/processing/modeler.html> (открыто 25.12.2026).
3. QGIS Python API 4.4: `QgsProcessingParameterString` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterString.html> ; `QgsProcessingParameterFileDestination` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterFileDestination.html> ; `QgsProcessingAlgorithm` (`parameterAsString`, `parameterAsFileOutput`, `parameterAsVectorLayer`, `id`) <https://qgis.org/pyqgis/4.4/core/QgsProcessingAlgorithm.html> ; `QgsMapLayer.source` <https://qgis.org/pyqgis/4.4/core/QgsMapLayer.html> ; `Qgis.version` <https://qgis.org/pyqgis/4.4/core/Qgis.html>
4. Python 3.12: `hashlib` <https://docs.python.org/3.12/library/hashlib.html> ; `pathlib.Path.write_text` <https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.write_text> ; `datetime.astimezone`, `isoformat` <https://docs.python.org/3.12/library/datetime.html> ; `platform.python_version` <https://docs.python.org/3.12/library/platform.html#platform.python_version>
5. PEP 440 — Version Identification and Dependency Specification: developmental releases (`X.Y.devN`, идут раньше версии `X.Y`). <https://peps.python.org/pep-0440/>
6. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): раздел 12.1–12.2 (разработка на Lena, запуск без изменений на Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Ответы получены у нас 25.12.2026 в QGIS 4.4.0 (macOS) на слоях проекта (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026).
8. Microsoft, PowerShell: `Get-FileHash` (алгоритм по умолчанию SHA256; параметр `-Path` принимает несколько файлов; сумма печатается прописными буквами). <https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash>
9. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: провайдер хранится в переменной (`self.provider = Provider()`) и передаётся в `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html> (открыто 25.12.2026).
10. OGC GeoPackage Encoding Standard, версия 1.4: таблица `gpkg_contents`, столбец `last_change` — время последнего изменения содержимого. <https://www.geopackage.org/spec/> (открыто 27.12.2026).
11. GNU Coreutils, руководство: sha2 utilities (`sha256sum`). <https://www.gnu.org/software/coreutils/manual/html_node/sha2-utilities.html> (открыто 27.12.2026).
