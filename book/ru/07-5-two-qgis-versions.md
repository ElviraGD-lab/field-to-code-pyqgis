---
title: "Один код для QGIS 3.44 и 4.4"
---

## Где мы остановились

У инструмента есть алгоритм Processing «Distance to power lines». Он считает расстояние от каждого жилого здания до ближайшей линии, источник этой линии и интервал расстояния, а в конце пишет отчёт о запуске: версии, заметку о территории и датах, входные файлы с контрольными суммами, файл интервалов и итог. Всё это мы писали и проверяли в QGIS 4.4.

Но инструмент нужен не только тем, кто уже перешёл на QGIS 4. Многие организации до сих пор работают в QGIS 3.44: это долгосрочная версия серии 3, и она остаётся в канале долгосрочных версий до 26 марта 2027 года [2]. Сетевая компания или служба 112 вполне может запустить LineReach в 3.44.

Сегодня мы запустим тот же модуль алгоритма в QGIS 3.44, без единой правки, и сравним результат с QGIS 4.4 здание за зданием. Если всё совпадёт, у инструмента будет **версия 0.2**.

Файлы урока. Новые имена — только у файлов, которые появятся сегодня:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach/linereach_algorithm.py` | **модуль алгоритма** | модуль: алгоритм Processing и группа LineReach |
| `output/run_report_qgis44.txt`, `output/run_report_qgis344.txt` | **отчёты о запуске** | отчёты двух запусков: в QGIS 4.4 и в QGIS 3.44 |
| `output/distances_qgis344.gpkg` | **слой зданий из QGIS 3.44** | результат запуска в QGIS 3.44, сохранённый в файл, чтобы сравнить его в QGIS 4.4 |
| `linereach/CHANGELOG.md` | **журнал изменений** | записи о версиях инструмента; сегодня в нём появится запись о версии 0.2 |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. В задании платформа записана так: QGIS 3.44 и 4.x; разработка и проверка — в 4.4, проверка и в 3.44, потому что на ней работает большинство организаций, пока серия 4 не вошла в канал долгосрочных версий [1].

По плану версий версия 0.2 — это ядро с тестами, тот же расчёт одним алгоритмом Processing, настройки в файлах, отчёт о запуске и работа в QGIS 3.44 и 4.x [1]. Всё, кроме последнего, уже есть. Последнее мы сегодня проверим.

Для LineReach study это тоже важно: регистрация требует запустить инструмент на Cabrales без изменений в коде [6]. Если код без правок идёт в двух версиях QGIS, это первое подтверждение, что он не зависит от того, на каком компьютере и в какой программе его запускают.

## Подготовка

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS 4.4 | закрыть QGIS полностью: **QGIS → Quit QGIS** на macOS, **Project → Exit QGIS** на Windows и Linux | окно QGIS закрылось |
| 2 | Finder на macOS, меню **Start** на Windows, меню программ на Linux | запустить QGIS 4.4 как программу, не двойным щелчком по файлу проекта: когда на компьютере две версии QGIS, двойной щелчок может открыть проект не в той | открылся QGIS 4.4 с пустым проектом |
| 3 | QGIS 4.4 | **Project → Open…** → рабочая папка `linereach_lena` → `linereach_lena.qgz` → **Open** | открылся проект со слоями проекта |
| 4 | QGIS 4.4 | **Plugins → Python Console** | внизу открылась консоль Python |

В какой версии мы оказались, всегда говорит сама программа: ячейка `Qgis.version()` в консоли. С неё мы начнём и в QGIS 4.4, и в QGIS 3.44.

**Вторая версия QGIS.** QGIS 3.44 у нас уже стоит рядом с 4.4: обе версии можно держать на одном компьютере, у них разные папки профилей — `QGIS3` и `QGIS4` [5]. Если 3.44 у вас нет, её ставят со страницы загрузки QGIS, из раздела Long Term Release [8]:

| Система | Что поставить | Как запустить QGIS 3.44 | Проверено |
|---|---|---|---|
| macOS | файл `qgis_ltr_final-3_44_16.dmg`: открыть его и перетащить QGIS в папку **Applications** | Finder → **Applications** → двойной щелчок по приложению версии 3.44 | у нас 3.44 и 4.4 стоят рядом; с каким именем ставит приложение нынешний установщик, мы не проверяли: у нас версия 3.44 называется **QGIS**, а версия 4.4 — **QGIS-final-4_4_0** |
| Windows | сетевой установщик `osgeo4w-setup.exe`, он рассчитан на несколько версий сразу: долгосрочная версия в нём — пакет `qgis-ltr`, последняя — пакет `qgis` [8, 9]. Есть и отдельный установщик `QGIS-OSGeo4W-3.44.16-1.msi`; встанет ли он рядом с 4.4, страница загрузки не говорит | из меню **Start** | по документации, на нашем компьютере не проверено |
| Linux | пакет `qgis` из репозитория долгосрочной версии проекта QGIS: `https://qgis.org/debian-ltr` для Debian, `https://qgis.org/ubuntu-ltr` для Ubuntu [9]. Пакет последней версии называется так же, и руководство по установке не говорит, можно ли держать оба рядом | из меню программ | по документации, на нашем компьютере не проверено |

Номер `16` в именах файлов — выпуск исправлений на день, когда мы открывали страницу; со временем он растёт [8]. Если две версии на одном компьютере не уживаются, запуск в 3.44 можно сделать на другом компьютере, перенеся туда обе папки, `linereach_lena` и `linereach`: всё, что нужно для сравнения, запуск в 3.44 сохраняет в файлы папки `output`, и их остаётся вернуть обратно.

## Что мы хотим узнать

Работает ли один и тот же модуль алгоритма в QGIS 3.44 и 4.4 и даёт ли он в обеих версиях одно и то же — и что в коде делает это возможным.

Картина урока:

```
linereach_algorithm.py   (one file, no changes)
      |                              |
QGIS 4.4                         QGIS 3.44
Qt 6, PyQt6                      Qt 5, PyQt5
      |                              |
run_report_qgis44.txt            run_report_qgis344.txt
buildings in memory              distances_qgis344.gpkg
      \                              /
       compare in QGIS 4.4:
         report lines that differ
         distance, band, line source of every building
```

Схема читается сверху вниз. Один файл модуля алгоритма, без правок, запускается в двух программах. В QGIS 4.4 окна нарисованы библиотекой Qt 6, и Python говорит с ней через PyQt6. В QGIS 3.44 — Qt 5 и PyQt5. Каждый запуск пишет свой отчёт; запуск в 3.44 ещё и сохраняет слой зданий в файл. Потом в QGIS 4.4 сравниваем: какие строки двух отчётов разные, и совпадают ли у каждого здания расстояние, интервал и источник линии.

По шагам:

1. **Чем QGIS 3.44 отличается от 4.4 для кода.** Qt 5 и Qt 6.
2. **Правило: Qt — только через `qgis.PyQt`.** Почему наш модуль переживёт смену Qt.
3. **Запуск в QGIS 3.44.** Тот же модуль, тот же расчёт.
4. **Сравнение двух версий.** Отчёты и каждое здание.

Новое умение урока — проверять, что инструмент работает в двух версиях QGIS одинаково. Код урока относится к слою QGIS.

Проверка урока: у всех 4183 зданий расстояние, интервал и источник линии в QGIS 3.44 и 4.4 совпадают; в отчётах разные только строки времени и версии QGIS.

## Данные урока

Новых данных нет. Работаем со слоями проекта QGIS в EPSG:25830:

| Слой | Откуда | Подпись |
|---|---|---|
| `residential_buildings` в `output/buildings.gpkg` | кадастр, выпуск 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` в `output/lines.gpkg` | BTN, выпуск 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` в `output/lines.gpkg` | OpenStreetMap, данные до 13.12.2026 | © OpenStreetMap contributors |

## Кирпичик 1. Чем QGIS 3.44 отличается от 4.4 для кода

Окна QGIS — кнопки, поля, меню — нарисованы библиотекой **Qt**. Python говорит с Qt через пакет **PyQt**. Главная разница двух версий для программиста: QGIS 3.44 построена на Qt 5, QGIS 4.4 — на Qt 6 [7]. Спросим у QGIS 4.4, на чём она стоит:

```python
Qgis.version()
```

```
'4.4.0-Auckland'
```

Ответ начинается с `4.4`: мы в нужной версии. Теперь о Qt:

```python
from qgis.PyQt import QtCore
```

```python
QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR
```

```
('6.12.0', '6.11.3')
```

Первое число — версия PyQt, второе — версия самой Qt: шестая серия. Тот же вопрос в QGIS 3.44 даст пятую серию — мы увидим это в третьем кирпичике.

Почему это важно? Пакеты для Qt 5 и Qt 6 называются по-разному: `PyQt5` и `PyQt6`. Попробуем в QGIS 4.4 взять пакет пятой серии:

```python
import PyQt5
```

```
ImportError: PyQt5 classes cannot be imported in a QGIS build based on Qt6.
Use PyQt6 or preferably the version independent qgis.PyQt import instead (where available).
```

QGIS 4.4 отказывает и сам подсказывает выход: брать Qt через `qgis.PyQt`, который не зависит от версии.

**Коротко:** QGIS 3.44 стоит на Qt 5 и PyQt5, QGIS 4.4 — на Qt 6 и PyQt6; код, который берёт `PyQt5` или `PyQt6` напрямую, работает только в одной из них.

## Кирпичик 2. Правило: Qt — только через `qgis.PyQt`

`qgis.PyQt` — переходник, который есть в каждом QGIS. Внутри QGIS 3.44 он ведёт к PyQt5, внутри QGIS 4.4 — к PyQt6: в файле переходника `qgis/PyQt/QtCore.py` у 3.44 стоит строка `from PyQt5.QtCore import *`, у 4.4 — `from PyQt6.QtCore import *` [3]. Код пишет одно и то же — `from qgis.PyQt.QtCore import ...`, — а нужный пакет подставляет сам QGIS.

Посмотрим, что наш модуль алгоритма берёт из Qt. Откроем в VS Code файл `linereach_algorithm.py` и найдём строку:

```python
from qgis.PyQt.QtCore import QMetaType
```

Это единственное место, где модуль обращается к Qt, и оно идёт через переходник. `QMetaType` нужен для типов новых полей — `QMetaType.Type.Double`, `QMetaType.Type.QString`, `QMetaType.Type.Int`. В ядре Qt нет вообще: ядро — чистый Python.

Второе, на что смотрят при переходе, — как записаны **перечисления**, то есть наборы именованных значений вроде типа слоя или флага индекса. Мы с самого начала пишем их **полным именем** — с названием набора посередине:

| В модуле | Набор | Значение |
|---|---|---|
| `Qgis.ProcessingSourceType.VectorPolygon` | `ProcessingSourceType` — тип источника | слой полигонов |
| `QgsSpatialIndex.Flag.FlagStoreFeatureGeometries` | `Flag` — флаг индекса | хранить геометрию в индексе |
| `QgsFeatureSink.Flag.FastInsert` | `Flag` — флаг приёмника | быстрая вставка |
| `QMetaType.Type.Double` | `Type` — тип поля | дробное число |

Бывает и короткая запись, без названия набора: `QgsSpatialIndex.FlagStoreFeatureGeometries`. Мы ею не пользуемся: полное имя работает в обеих версиях и не зависит от того, оставит ли QGIS короткое и дальше.

Значит, по коду модуль должен пойти в QGIS 3.44 без правок. Проверим запуском.

**Коротко:** Qt берём только через `qgis.PyQt`, перечисления пишем полным именем; наш модуль так написан с самого начала.

## Кирпичик 3. Запуск в QGIS 3.44

Сначала запустим алгоритм здесь, в QGIS 4.4, с отчётом в отдельный файл — он понадобится для сравнения. Модуль, группа, слои:

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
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
registry = QgsApplication.processingRegistry()
```

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

Группу держит переменная `provider`, чтобы Python её не выбросил [4].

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
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(output_folder / "run_report_qgis44.txt")})
```

```python
output_44 = result["OUTPUT"]
```

Слой результата QGIS 4.4 лежит в памяти под именем `output_44`, отчёт — в `output/run_report_qgis44.txt`. QGIS 4.4 не закрываем: в ней мы потом сравним.

Теперь QGIS 3.44.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | Finder на macOS, меню **Start** на Windows, меню программ на Linux | запустить QGIS 3.44; у нас на macOS это двойной щелчок по **QGIS** в папке **Applications** (Программы): так у нас называется версия 3.44, а версия 4.4 — **QGIS-final-4_4_0**; у вас имена могут быть другими | открылся QGIS с пустым проектом; что это версия 3.44, проверим первой ячейкой в консоли |
| 2 | QGIS 3.44 | **Project → Open…** → рабочая папка `linereach_lena` → `linereach_lena.qgz` → **Open** | открылся тот же проект; QGIS 3.44 предупреждает, что проект сохранён в более новой версии и, возможно, откроются не все слои, — это ожидаемо: наши слои зданий и линий открываются |
| 3 | QGIS 3.44 | **Plugins → Python Console** | внизу открылась консоль Python QGIS 3.44 |

Проект, открытый в 3.44, **не сохраняем**: он сохранён в 4.4, и сохранять его в старой версии незачем.

В консоли QGIS 3.44 сначала тот же вопрос о версиях:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

Ответ начинается с `3.44`: открылась нужная программа. Если бы он начинался с `4.4`, это была бы вторая копия QGIS 4.4: её закрывают и запускают другое приложение.

```python
from qgis.PyQt import QtCore
```

```python
QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR
```

```
('5.15.10', '5.15.19')
```

Пятая серия Qt. И зеркальная проверка — здесь отказ получит пакет шестой серии:

```python
import PyQt6
```

```
ImportError: PyQt6 classes cannot be imported in a QGIS build based on Qt5.
Use PyQt5 or preferably the version independent qgis.PyQt import instead (where available).
```

Теперь тот же модуль алгоритма из той же папки инструмента — те же строки, что в 4.4:

```python
project = QgsProject.instance()
```

Сначала убедимся, что в QGIS 3.44 открыт именно наш проект: от его папки считается путь к папке инструмента.

```python
Path(project.fileName()).name
```

```
'linereach_lena.qgz'
```

Если ответ — пустые кавычки `''`, проект в QGIS 3.44 не открыт: тогда и папка проекта пустая, и путь к папке инструмента получится неверным. Открываем проект (шаг 2 таблицы выше) и повторяем строки с `project = QgsProject.instance()`.

```python
output_folder = Path(project.homePath()) / "output"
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
registry = QgsApplication.processingRegistry()
```

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

Модуль загрузился, группа зарегистрировалась — в QGIS 3.44, без единой правки. Запускаем с теми же слоями и заметкой, но слой результата сохраняем в файл: память QGIS 3.44 из QGIS 4.4 не видна.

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
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": str(output_folder / "distances_qgis344.gpkg"), "REPORT": str(output_folder / "run_report_qgis344.txt")})
```

```python
print((output_folder / "run_report_qgis344.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.2.dev0, algorithm linereach:distances
run: 2026-12-25T22:41:50+01:00
QGIS: 3.44.16-Solothurn
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
```

```{figure} ../images/ch07-05-qgis344-report.png
:alt: Консоль Python QGIS 3.44 с напечатанным отчётом о запуске: строки от `LineReach run report` до `result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, строка `QGIS: 3.44.16-Solothurn`
:width: 80%

Консоль Python QGIS 3.44 с напечатанным отчётом о запуске: строки от `LineReach run report` до `result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, строка `QGIS: 3.44.16-Solothurn`.
```

Строка `QGIS` говорит `3.44.16-Solothurn`, остальное выглядит знакомо: те же суммы файлов, тот же итог 53, 175, 395, 950 и 2610.

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | QGIS 3.44 | закрыть QGIS 3.44: **QGIS → Quit QGIS** на macOS, **Project → Exit QGIS** на Windows и Linux; если QGIS спросит, сохранить ли проект, — отказаться от сохранения | QGIS 3.44 закрылся, проект не сохранён |

**Коротко:** модуль алгоритма без правок загрузился и посчитал в QGIS 3.44; слой результата лёг в `distances_qgis344.gpkg`, отчёт — в `run_report_qgis344.txt`.

## Кирпичик 4. Сравнение двух версий

Возвращаемся в консоль QGIS 4.4, где ждут `output_44` и отчёт 4.4.

**Отчёты.** Прочитаем оба отчёта списками строк и найдём строки, которые отличаются:

```python
report_44 = (output_folder / "run_report_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344 = (output_folder / "run_report_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

Разные только время запуска и версия QGIS. Версия инструмента, Python, заметка, система координат, файлы с суммами, файл интервалов и итог — одни и те же.

**Каждое здание.** Итог по интервалам совпал, но совпадение итога ещё не значит, что совпало каждое здание: два здания могли поменяться интервалами. Сравним здание за зданием. Откроем слой из QGIS 3.44 — `QgsVectorLayer(путь, имя слоя в проекте, "ogr")`, `"ogr"` — способ чтения файлов GeoPackage:

```python
layer_344 = QgsVectorLayer(str(output_folder / "distances_qgis344.gpkg"), "qgis344", "ogr")
```

```python
layer_344.featureCount()
```

```
4183
```

Соберём словарь: кадастровый номер здания → его объект из слоя 3.44. По номеру `localId` мы будем искать пару каждому зданию:

```python
by_id = {f["localId"]: f for f in layer_344.getFeatures()}
```

Номер должен быть у каждого здания свой: если два здания получат один номер, словарь молча оставит только второе, и сравнение станет неполным. Проверим, что в словаре столько же зданий, сколько в слое:

```python
len(by_id)
```

```
4183
```

4183, как в слое: номера не повторяются.

Самая большая разница расстояний по всем зданиям:

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.0
```

Ноль: расстояния совпадают до последнего знака. Сколько зданий получили разный интервал и разный источник линии:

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

Ни одного. У всех 4183 зданий QGIS 3.44 и 4.4 дали одно и то же расстояние, тот же интервал и тот же слой ближайшей линии.

**Версия 0.2.** Всё, что план версий обещает для 0.2, теперь есть и проверено [1]. Запишем это в трёх местах: в модуле алгоритма, в журнале изменений и в истории git.

Сначала модуль:

| № | Где | Что сделать | Что должно получиться |
|---|---|---|---|
| 1 | VS Code, файл `linereach_algorithm.py` | в строке `TOOL_VERSION = "0.2.dev0"` заменить `"0.2.dev0"` на `"0.2"` | строка: `TOOL_VERSION = "0.2"` |
| 2 | VS Code, строка комментария над `TOOL_VERSION` | заменить текст комментария на `# Version of LineReach as PEP 440 writes it.` | комментарий без слов о работе над 0.2 |
| 3 | VS Code | **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux | файл сохранён |

В открытом QGIS 4.4 от этой правки пока ничего не изменилось: модуль алгоритма уже загружен, а Python помнит модуль, загруженный раньше. Отчёт напишет `tool: LineReach 0.2` только после перезапуска QGIS, когда модуль будет загружен заново. Сейчас QGIS не перезапускаем: переменные консоли ещё понадобятся в заданиях.

Теперь журнал изменений. Файл `CHANGELOG.md` в папке инструмента у нас есть, в нём запись о версии 0.1. Откроем его в VS Code и между строкой `# Changelog` и записью `## 0.1, …` впишем запись о версии 0.2 — новое в журнале идёт сверху:

```markdown
## 0.2, <date>

The second version. It is not a release: the first release, with a DOI, is planned for 1.0. The core in plain Python with tests; the calculation of distance and band as one Processing algorithm, "Distance to power lines", with any number of line layers (the open maps, the network operator's data or both), settings in files and a run report (output 6). The same module runs unchanged in QGIS 3.44.16 and 4.4.0; checked on Lena: on all 4183 residential buildings the distance, the band and the line source are identical in both, and the two run reports differ only in the time of the run and the version of QGIS.
```

Вместо `<date>` пишем по-английски день, когда сделано сравнение двух версий; у нас это `25 December 2026`. В записи сказано, что версия 0.2 — ещё не выпуск; что в неё вошло: ядро на обычном Python с тестами, расчёт расстояния и интервала одним алгоритмом Processing с любым числом слоёв линий, настройки в файлах и отчёт о запуске; и что проверено сегодня: один и тот же модуль без правок идёт в QGIS 3.44.16 и 4.4.0, у всех 4183 жилых зданий Lena расстояние, интервал и источник линии совпали, а отчёты отличаются только временем и версией QGIS. Если ваши версии QGIS или число зданий другие, пишем свои.

Вместе с журналом обновим описание инструмента. В `README.md`, в разделе `## Status`, заменим единственный абзац целиком. Сейчас он начинается словами `Version 0.1 is complete`. Новый абзац:

```markdown
Version 0.2 is complete (<date>, `CHANGELOG.md`): the distance and band of every residential building as one Processing algorithm with a run report, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Вместо `<date>` пишем ту же дату, что в заголовке записи о версии 0.2.

Сохраним оба файла и запишем версию в историю. В терминале VS Code, в папке инструмента, сначала `git status` и `git diff`, потом:

```
git add linereach_algorithm.py CHANGELOG.md README.md
git commit -m "Version 0.2: the same module runs in QGIS 3.44 and 4.4"
git push
```

**Коротко:** в двух отчётах разные только время и версия QGIS; у каждого из 4183 зданий расстояние, интервал и источник линии в двух версиях одинаковы — у инструмента версия 0.2, записанная в модуле, в журнале изменений и в истории git.

## Проверяем результат вторым способом

Мы уже проверили двумя независимыми способами. Отчёты о запуске сравнивают то, что алгоритм сам записал о входах и итоге: те же файлы, те же суммы, тот же итог по интервалам. Сравнение по `localId` идёт мимо отчётов — прямо по слоям, здание за зданием. Оба способа дали одно и то же: разница только во времени и версии QGIS. Ещё одна сверка — число зданий первого интервала в слое из 3.44, первое задание урока: 53, как в обоих отчётах.

## Это интересно

QGIS 4.4 станет долгосрочной версией 26 марта 2027 года, уже как 4.4.4 [2]. До этого дня в канале долгосрочных версий остаётся 3.44 — поэтому мы и проверяем обе. После того как 4.4 займёт её место, проверка в 3.44 станет нужна всё реже, но вреда от неё не будет: правило «Qt через `qgis.PyQt`» работает в обеих.

## Секреты программиста

**Проверять в той версии, которая есть у пользователя.** Мы пишем в 4.4, а пользователь запустит в той, что у него стоит. Один прогон в старой долгосрочной версии ловит то, чего не видно в новой.

**Сравнивать не только итог.** Совпавшие 53, 175, 395, 950 и 2610 ещё не доказывают, что совпало каждое здание. Сравнение по ключу — `localId` — доказывает.

**Проект в старой версии только читать.** Проект сохранён в 4.4; в 3.44 мы его открываем, считаем и закрываем без сохранения, чтобы в файле проекта ничего не поменялось.

## Новые термины

| Термин | Что значит |
|---|---|
| Qt | библиотека, которой нарисованы окна QGIS; в QGIS 3.44 — Qt 5, в QGIS 4.4 — Qt 6 |
| PyQt | пакет, через который Python работает с Qt: `PyQt5` для Qt 5, `PyQt6` для Qt 6 |
| `qgis.PyQt` | переходник QGIS: в каждой версии ведёт к своему PyQt; код инструмента берёт Qt только через него |
| перечисление | набор именованных значений, например тип источника или флаг индекса; пишем его полным именем, с названием набора: `QgsFeatureSink.Flag.FastInsert` |

## Возможные ошибки

**`ImportError: PyQt5 classes cannot be imported in a QGIS build based on Qt6.`** (или то же с `PyQt6` в QGIS 3.44) — где-то в коде Qt взят напрямую. Меняем `from PyQt5...` или `from PyQt6...` на `from qgis.PyQt...`.

**`QgsProcessingException: Error creating algorithm from createInstance()`** — группу отдали реестру без переменной. Закрываем QGIS, открываем проект заново и регистрируем группу через `provider`.

**`ModuleNotFoundError: No module named 'linereach_algorithm'` в QGIS 3.44** — в QGIS 3.44 не открыт проект. Без проекта `project.homePath()` пустой, и `tool_folder` указывает не на папку инструмента, а просто на слово `linereach`. Проверка: `Path(project.fileName()).name` отвечает `''`. Открываем проект через **Project → Open…** и повторяем строки с `project = QgsProject.instance()`.

**`KeyError` в сравнении зданий** — в слое из 3.44 нет здания с таким `localId`: значит, запуски шли на разных слоях зданий. Смотрим строку `buildings` в двух отчётах: суммы файлов должны совпадать.

## Проверьте на своих данных

**Своя версия QGIS.** Если у вас стоит другая долгосрочная версия серии 3, запустите алгоритм в ней и сравните отчёт и здания так же. Если что-то не загрузится, сообщение об ошибке подскажет, какая строка взята не через `qgis.PyQt`.

## Три вопроса

1. Почему в коде инструмента нельзя писать `from PyQt6.QtCore import QMetaType`?

:::{dropdown} Ответ
В QGIS 3.44 пакета PyQt6 нет — она стоит на Qt 5 и PyQt5, и такая строка остановит модуль. `from qgis.PyQt.QtCore import QMetaType` работает в обеих: нужный пакет подставляет сам QGIS.
:::

2. Почему не хватает того, что итог по интервалам в двух версиях совпал?

:::{dropdown} Ответ
Итог — пять чисел на 4183 здания. Два здания могли поменяться интервалами, и итог остался бы прежним. Сравнение по `localId` проверяет каждое здание.
:::

3. Почему слой результата в QGIS 3.44 мы сохранили в файл, а в QGIS 4.4 оставили в памяти?

:::{dropdown} Ответ
Временный слой живёт в памяти той программы, которая его создала. QGIS 4.4 не видит память QGIS 3.44, а файл видит.
:::

## Три задания

1. Сколько зданий первого интервала, ближе 10 м, в слое из QGIS 3.44?

:::{dropdown} Ответ
```python
sum(1 for f in layer_344.getFeatures() if f["band"] == 1)
```

```
53
```
:::

2. Какая версия Python у QGIS 4.4? Ответ сравните со строкой `Python` в отчёте QGIS 3.44.

:::{dropdown} Ответ
```python
import platform
```

```python
platform.python_version()
```

```
'3.12.11'
```

Та же, что в отчёте 3.44: у этих двух сборок QGIS для macOS один и тот же Python. Поэтому разница версий у нас — только в Qt.
:::

3. Сколько зданий в слое из QGIS 3.44 нашли ближайшую линию в слое BTN?

:::{dropdown} Ответ
```python
sum(1 for f in layer_344.getFeatures() if f["line_source"] == "lines_btn")
```

```
2244
```

2244 из 4183; остальные 1939 — в слое OpenStreetMap. Это разведочные числа Lena.
:::

## Источники

1. LineReach, задание `docs/SPEC.md`, версия 0.8: раздел 8 (платформа: QGIS 3.44 и 4.x); план версий `docs/ROADMAP.md`, версия 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Roadmap: QGIS 4.4 — первая долгосрочная версия серии 4, вход в канал долгосрочных версий 26.03.2027 (4.4.4); до этого — 3.44. <https://qgis.org/resources/roadmap/>
3. QGIS 4.4.0 и QGIS 3.44.16: файл переходника `qgis/PyQt/QtCore.py` в установленных программах (`from PyQt6.QtCore import *` и `from PyQt5.QtCore import *`); тот же код в репозитории QGIS <https://github.com/qgis/QGIS/tree/master/python/PyQt> (открыто 25.12.2026).
4. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: провайдер хранится в переменной и передаётся в `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html>
5. QGIS Python API, класс `QgsUserProfileManager` (профили пользователя). <https://qgis.org/pyqgis/4.4/core/QgsUserProfileManager.html> ; папки `QGIS3` и `QGIS4` в `~/Library/Application Support/QGIS/` — у нас на macOS.
6. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): раздел 12.1–12.2 (разработка на Lena, запуск без изменений на Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Ответы получены у нас 25.12.2026 в QGIS 4.4.0 и QGIS 3.44.16 (macOS) на слоях проекта (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026). Ячейки, добавленные позже, выполнены там же 27.12.2026.
8. QGIS, страница загрузки: Long Term Release 3.44.16 — файлы `qgis_ltr_final-3_44_16.dmg` (macOS) и `QGIS-OSGeo4W-3.44.16-1.msi` (Windows); сетевой установщик OSGeo4W `osgeo4w-setup.exe` позволяет держать на компьютере несколько версий. <https://qgis.org/download/> (открыто 27.12.2026).
9. QGIS, руководство по установке: OSGeo4W — пакеты `qgis` и `qgis-ltr`, несколько версий параллельно; Debian и Ubuntu — репозитории `https://qgis.org/debian-ltr` и `https://qgis.org/ubuntu-ltr`, пакет `qgis`. <https://qgis.org/resources/installation-guide/> (открыто 27.12.2026).
