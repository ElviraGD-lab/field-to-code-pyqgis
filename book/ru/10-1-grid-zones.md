---
title: "Сетка зон: ни одного отдельного дома"
---

## Где мы остановились

У каждого жилого здания Lena есть расстояние до ближайшей линии, интервал расстояния, число жилищ, время доезда и класс срочности от 1 до 5. Всё это лежит в слое срочности зданий `buildings_urgency` в файле `output/buildings.gpkg`: 4183 здания. Линии разрезаны на участки, и у каждого участка записаны дома рядом с ним.

Оба результата — для тех, кто действует: здания нужны пожарной службе, участки — сетевой компании. Оба остаются у того, кто запускает инструмент, потому что за строкой слоя стоит конкретный дом. Муниципалитету и жителям нужен третий вид того же ответа: где на территории дома стоят у линий и далеко от помощи, — но так, чтобы ни одного отдельного дома на нём не было видно.

Файлы урока. Новых имён пять:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena/scripts/10_01_grid.py` | **скрипт сетки** | новый скрипт: здания считаются по ячейкам сетки |
| `output/grid.gpkg` | **файл сетки** | новый файл результата |
| слой `grid_1km` в файле сетки | **слой сетки** | квадраты 1 × 1 км, у каждого число зданий, жилищ и самый срочный класс |
| `output/grid_urgency.tif` | **растр срочности** | тот же результат картинкой из пикселей: один пиксель — одна ячейка, значение — класс |
| `output/grid_dwellings.tif` | **растр жилищ** | то же, значение — число жилищ |

Четыре файла сегодня правим:

| Файл | Что в нём меняется | Где в уроке |
|---|---|---|
| ядро `linereach/linereach_core.py` | две новые строки комментария и две новые функции | кирпичик 2 |
| тесты `linereach/tests/test_core.py` | новый класс тестов | кирпичик 2 |
| задание `linereach/docs/SPEC.md` | новый пункт расчёта и строка версии | раздел «Записываем» |
| допущения `linereach/docs/ASSUMPTIONS.md` | новое допущение A9 и строка версии | раздел «Записываем» |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. В задании инструмента шесть результатов [1]. Четыре готовы: здания с расстоянием, временем и классом; участки линий; таблица по частям муниципалитета; карта полноты данных о линиях. Есть и шестой, отчёт о запуске, — пока только у алгоритма расстояний. Сегодня делаем четвёртый по номеру: сетку зон срочности без отдельных зданий. По плану версий это содержание версии 0.4 [1].

Из результатов о зданиях этот — единственный, который задуман для публикации целиком; карта полноты тоже открыта всем, но в ней только линии. Таблицу по приходам мы уже печатали, но приходы у каждого муниципалитета свои, и два муниципалитета по ним не сравнить. Сетка одинакова везде.

Для LineReach study сетка — разведочный результат: в зарегистрированном плане среди разведочных анализов названы жилища по приходам и на сетке 1 км, со скрытыми ячейками, в которых меньше пяти зданий [2]. Там же записано правило публикации: наружу идут итоги по территории, и ни одно значение не показывается для ячейки, за которой меньше пяти зданий [2].

## Что мы хотим узнать

Сколько жилых зданий и жилищ Lena приходится на каждый квадратный километр, какой у этого квадрата самый срочный класс, и какие квадраты показывать нельзя.

Картина урока:

```
buildings_urgency (EPSG:25830)                European 1 km grid (EPSG:3035)
4183 buildings: dwellings, urgency            cells counted from the origin of the CRS
        |                                              |
        |  a point on every building,                  |  core: grid_cell(x, y) -> the corner of the cell
        |  transformed to EPSG:3035                    |        cell_code(x0, y0) -> its name
        +----------------------+-----------------------+
                               v
        cells: corner -> [buildings, dwellings, most urgent class]
                               |
                               |  core: cells_to_hide -> cells with fewer than 5 buildings
                               v
        grid_1km: one square for every cell; a hidden cell has no numbers
                               |
                               |  gdal:rasterize, one pixel = one cell
                               v
        grid_urgency.tif, grid_dwellings.tif
```

Схема читается сверху вниз. Слева вверху — то, что у нас есть: здания с жилищами и классом, в системе координат EPSG:25830. Справа вверху — то, чего пока нет: сетка. Она задана не файлом, а правилом, и это правило — две маленькие функции ядра. В середине они встречаются: у каждого здания берём одну точку, переводим её в систему координат сетки и спрашиваем ядро, в какой она ячейке. Получается словарь: ячейка и три её числа. Дальше правило малых чисел убирает числа у ячеек, где зданий меньше пяти. Из того, что осталось, строим слой квадратов, а из него — два растра.

По шагам:

1. **Какая сетка.** Европейская, 1 км, и почему именно она.
2. **Ячейка точки.** Арифметика, две функции ядра и два теста.
3. **Здание в ячейке.** Точка на здании, перевод координат, имя ячейки.
4. **Квадрат и растр.** Геометрия ячейки и пробный растр из двух квадратов.
5. **Скрипт сетки.** Всё вместе, шестью частями.

## Данные урока

Новых данных нет: работаем с тем, что уже посчитано.

| Слой или файл | Где | Что в нём |
|---|---|---|
| `buildings_urgency` | `output/buildings.gpkg` | 4183 жилых здания: `numberOfDwellings`, `urgency` и другие поля; EPSG:25830; из кадастра [5], классы посчитаны по линиям BTN и OpenStreetMap [6, 7] |
| `boundary` | `output/boundary.gpkg` | граница Lena, EPSG:25830 |

## Кирпичик 1. Какая сетка

**Зачем сетка.** Точка на карте — это дом. Тысяча точек — это тоже дома, каждый можно найти. Чтобы показать, где домов у линий много, и при этом не показать ни одного, дома надо сложить в единицы покрупнее. Приходы для этого подходят плохо: один приход Lena занимает долину с городом, другой — склон с тремя деревнями, и сравнивать их числа трудно. Квадраты одного размера сравниваются честно: в каждом ровно один квадратный километр.

**Какую сетку взять.** Нарисовать свою сетку легко: начать от угла муниципалитета и шагать по километру. Но тогда у соседнего муниципалитета будет другая сетка, и на границе квадраты не сойдутся. Поэтому в Европе договорились об одной сетке на всех. Она описана в спецификации INSPIRE и называется `Grid_ETRS89-LAEA` [3]. Правил у неё три.

Первое — система координат: ETRS89-LAEA, EPSG:3035. Это равновеликая проекция для всей Европы: квадрат со стороной 1000 м в ней занимает один квадратный километр и в Asturias, и в Финляндии. Наша рабочая система EPSG:25830 задана для одной зоны, а не для континента.

Второе — начало: ячейки отсчитываются от начала координат этой системы, от точки x = 0, y = 0. Границы ячеек километровой сетки проходят по координатам, кратным 1000 м. Ничего выбирать не нужно: сетка уже лежит на земле, одна на всех.

Третье — имя ячейки. Ячейку называют по её левому нижнему углу: сначала размер, потом координата y угла (northing), потом x (easting), обе в километрах. В спецификации дан пример: `1kmN2599E4695` — ячейка в 1 км, у которой левый нижний угол в точке y = 2 599 000 м, x = 4 695 000 м [3].

**Что получает ячейка.** Три числа: сколько в ней жилых зданий, сколько в них жилищ и какой самый срочный класс среди этих зданий. Самый срочный — значит наименьший номер.

**Чего ячейка не получает.** Если в ячейке меньше пяти жилых зданий, чисел у неё нет никаких. Это то же правило малых чисел, что в таблице по приходам: число, за которым стоит меньше пяти зданий, слишком близко к отдельному дому.

**Коротко:** берём европейскую сетку 1 км в EPSG:3035; ячейка названа по левому нижнему углу; у ячейки три числа, а при меньше чем пяти зданиях — ни одного.

## Кирпичик 2. Ячейка точки

**Арифметика.** Пусть у точки в EPSG:3035 координаты x = 3 041 276,4 м и y = 2 356 918,7 м. Это придуманная точка, не дом. В какой она ячейке? Левый край ячейки — ближайшая слева координата, кратная 1000. Её даёт деление нацело, в Python оно пишется двумя косыми чертами. Откроем QGIS, проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**).

```python
3041276.4 // 1000
```

```
3041.0
```

`//` делит и отбрасывает дробную часть: в 3 041 276,4 метра укладывается 3041 целая тысяча. Умножим обратно на 1000 и уберём `.0` функцией `int`:

```python
int(3041276.4 // 1000) * 1000
```

```
3041000
```

Левый край ячейки — x = 3 041 000 м. Так же для y: 2 356 000 м. Левый нижний угол ячейки — точка (3041000, 2356000).

Это правило не требует карты: на входе два числа, на выходе два числа. Значит, его место — ядро, обычный Python с тестами. Нужны две функции: одна по координатам точки отдаёт угол её ячейки, другая по углу пишет имя ячейки.

**Правки: ядро.** Откроем в VS Code `linereach/linereach_core.py`. Правок две.

**Первая: комментарий над кодом.**

*Зачем.* Наверху ядра записано, откуда взято каждое правило. У сетки источник — спецификация INSPIRE.

*Где.* Комментарий — строки с решёткой `#` в начале файла, под строками `import`. Он кончается двумя строками о срочности. Ставим курсор в конец последней из них, нажимаем **Enter** и пишем две новые строки.

Было, конец комментария:

```python
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
```

Стало:

```python
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
# Grid: the European 1 km grid, Grid_ETRS89-LAEA (INSPIRE D2.8.I.2, section 5.2.1): its cells are counted
# from the origin of EPSG:3035, and a cell is named by its lower-left corner, northing first.
```

Под комментарием, как и раньше, две пустые строки и строка `@dataclass`.

**Вторая: две новые функции.**

*Где.* Между функциями `urgency_class` и `band_for_distance`. Найдём строку, которая начинается с `def band_for_distance` (поиск: **Cmd+F** на macOS, **Ctrl+F** на Windows и Linux). Ставим курсор в её начало и вставляем перед ней блок ниже. Ни одну из старых строк не меняем.

```python
def grid_cell(x: float, y: float, cell_m: int = 1000) -> tuple[int, int]:
    """Lower-left corner, in metres, of the grid cell that holds the point (x, y).

    The cells are counted from the origin of the CRS of the grid.
    A cell includes its left and lower edges and excludes its right and upper ones.
    """
    return (int(x // cell_m) * cell_m, int(y // cell_m) * cell_m)


def cell_code(x0: int, y0: int) -> str:
    """Code of a 1 km cell of the European grid from its lower-left corner in EPSG:3035.

    Written as INSPIRE writes it: the size, then the northing and the easting in kilometres.
    """
    return f"1kmN{y0 // 1000}E{x0 // 1000}"
```

После вставленного блока до строки `def band_for_distance` — две пустые строки. Порядок функций в этом месте файла теперь такой: `urgency_class`, `grid_cell`, `cell_code`, `band_for_distance`. Между соседними функциями — ровно две пустые строки. Сохраним (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux).

| Строка | Что делает |
|---|---|
| `def grid_cell(x: float, y: float, cell_m: int = 1000) -> tuple[int, int]:` | на входе координаты точки и размер ячейки в метрах; если размер не назван, он 1000; на выходе пара целых чисел |
| `int(x // cell_m) * cell_m` | то, что мы только что сделали в консоли: сколько целых ячеек укладывается до точки, умноженное на размер ячейки |
| `def cell_code(x0: int, y0: int) -> str:` | на входе угол ячейки, на выходе текст |
| `f"1kmN{y0 // 1000}E{x0 // 1000}"` | имя по правилу INSPIRE: `1km`, буква `N` и километры по y, буква `E` и километры по x |

В описании `grid_cell` сказано, какие края входят в ячейку: левый и нижний входят, правый и верхний нет. Это то же правило, что у интервалов расстояния: точка ровно на границе попадает в одну ячейку, а не в две и не в ноль. Функция `cell_code` написана только для километровой сетки, и её имя в коде начинается с `1km`; для ячеек другого размера имя пишется иначе, и нам оно не нужно.

**Правка: тесты.** Откроем `linereach/tests/test_core.py`.

*Зачем.* У каждого правила ядра есть тест: случай, посчитанный вручную, и ответ функции.

*Где.* В конце файла, перед строкой `if __name__ == "__main__":`. Ставим курсор в начало этой строки и вставляем перед ней блок ниже. После блока до строки `if __name__` — две пустые строки. Остальной файл не трогаем.

```python
class TestGrid(unittest.TestCase):

    def test_grid_cell(self):
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9), (2913000, 2385000))
        self.assertEqual(core.grid_cell(2913000.0, 2386000.0), (2913000, 2386000))   # on the corner: this cell, not the one before
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9, 100), (2913200, 2385900))

    def test_cell_code(self):
        self.assertEqual(core.cell_code(4695000, 2599000), "1kmN2599E4695")           # the example of the INSPIRE specification
```

Ожидаемые ответы посчитаны вручную. Точка с x = 2 913 250,0 и y = 2 385 999,9 лежит в ячейке с углом (2913000, 2385000): по y ей не хватило десяти сантиметров до следующей. Точка ровно в углу (2913000, 2386000) принадлежит ячейке, которая в этом углу начинается. Та же первая точка на сетке 100 м — в ячейке (2913200, 2385900). А имя ячейки с углом x = 4 695 000, y = 2 599 000 — пример из спецификации INSPIRE, `1kmN2599E4695` [3]: тест сверяет нашу функцию с документом.

Сохраним и запустим тесты в терминале VS Code, из папки `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_cell_code (test_core.TestGrid.test_cell_code) ... ok
test_grid_cell (test_core.TestGrid.test_grid_cell) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_road_speed (test_core.TestTableAndTime.test_road_speed) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_speeds_file (test_core.TestTableAndTime.test_speeds_file) ... ok
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

Шестнадцать тестов, все прошли. Путь в команде — к Python из QGIS на macOS. На Windows и Linux тесты запускаются тем Python, с которым установлен QGIS; на нашем компьютере это не проверено.

Ядро изменилось, а QGIS мы уже открывали и считали в консоли. Ядро в этом запуске QGIS ещё не загружалось, поэтому перезапуск не нужен: первая же строка `import` прочитает новый файл. Если ядро в этом запуске уже загружали, QGIS надо закрыть и открыть заново.

**Коротко:** `grid_cell` по координатам точки отдаёт левый нижний угол её ячейки, `cell_code` по углу пишет имя ячейки; два новых теста, всего 16.

## Кирпичик 3. Здание в ячейке

Вернёмся в консоль QGIS. Проверим, что нужные слои есть в проекте:

```python
project = QgsProject.instance()
```

```python
[name for name in ["buildings_urgency", "boundary"] if not project.mapLayersByName(name)]
```

```
[]
```

Пустой список: оба слоя на месте. Если в списке есть имя, этого слоя в проекте нет: слой срочности зданий добавляет скрипт срочности, границу — скрипт зон.

Подключим ядро. Папку инструмента добавляем в список, где Python ищет модули:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
core.grid_cell(3041276.4, 2356918.7)
```

```
(3041000, 2356000)
```

```python
core.cell_code(3041000, 2356000)
```

```
'1kmN2356E3041'
```

Придуманная точка лежит в ячейке `1kmN2356E3041`: те же числа, что мы получили делением.

**Из одной системы координат в другую.** Здания лежат в EPSG:25830, сетка — в EPSG:3035. Координаты одной и той же точки в них разные, и перевести одни в другие умеет объект `QgsCoordinateTransform`. Ему нужны три вещи: откуда, куда и проект. Попробуем на точке, которую показывать можно, — на центре муниципалитета.

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
round(next(boundary.getFeatures()).geometry().area() / 1000000)
```

```
318
```

Площадь Lena — 318 квадратных километров; это число пригодится, когда будем читать результат.

```python
to_grid = QgsCoordinateTransform(boundary.crs(), QgsCoordinateReferenceSystem("EPSG:3035"), project)
```

```python
centre = next(boundary.getFeatures()).geometry().centroid()
```

```python
centre.asPoint().toString(0)
```

```
'270274,4772817'
```

Центр Lena в EPSG:25830: x около 270 км, y около 4773 км. Теперь переведём:

```python
centre.transform(to_grid)
```

```
<GeometryOperationResult.Success: 0>
```

```python
centre.asPoint().toString(0)
```

```
'3039548,2354096'
```

`transform` меняет саму геометрию и отвечает, удалось ли: `Success`. Та же точка в EPSG:3035 — x около 3040 км, y около 2354 км. Числа другие, потому что другое начало отсчёта: в EPSG:3035 оно вынесено далеко на юго-запад от Европы, чтобы координаты на всём континенте были положительными [4].

```python
x0, y0 = core.grid_cell(centre.asPoint().x(), centre.asPoint().y())
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2354E3039'
```

Центр муниципалитета лежит в ячейке `1kmN2354E3039`. Запись `x0, y0 = ...` раскладывает пару, которую отдаёт функция, сразу на два имени.

| Строка | Что делает |
|---|---|
| `QgsCoordinateTransform(откуда, куда, project)` | Qgs (QGIS) + Coordinate + Transform: перевод координат из одной системы в другую |
| `QgsCoordinateReferenceSystem("EPSG:3035")` | объект системы координат по её коду |
| `.geometry().centroid()` | центр тяжести геометрии, точка |
| `centre.transform(to_grid)` | перевести геометрию; меняется сама `centre` |
| `centre.asPoint().x()` | координата x точки |

**Теперь здание.** У здания геометрия — многоугольник, а ячейка нужна одна. Поэтому от здания берём одну точку. Центр тяжести не годится: у дома в форме буквы Г он может оказаться во дворе, за стеной. Берём **точку на поверхности** — точку, которая гарантированно лежит внутри многоугольника. Её даёт метод `pointOnSurface()`.

```python
buildings = project.mapLayersByName("buildings_urgency")[0]
```

```python
buildings.crs().authid() == boundary.crs().authid()
```

```
True
```

Здания и граница в одной системе координат, значит, перевод `to_grid` годится и для зданий.

```python
building = next(buildings.getFeatures())
```

```python
point = building.geometry().pointOnSurface()
```

```python
point.transform(to_grid)
```

```
<GeometryOperationResult.Success: 0>
```

```python
x0, y0 = core.grid_cell(point.asPoint().x(), point.asPoint().y())
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2351E3043'
```

Первое здание слоя лежит в ячейке `1kmN2351E3043`. Координаты самой точки мы не печатаем: по ним здание находится с точностью до метра, а имя ячейки говорит только, в каком оно квадратном километре.

**Коротко:** от здания берём точку на поверхности, переводим её в EPSG:3035 и спрашиваем у ядра ячейку.

## Кирпичик 4. Квадрат и растр

**Квадрат ячейки.** У ячейки есть угол и размер, а слою нужна геометрия. Прямоугольник по двум противоположным углам строит `QgsRectangle`, а геометрию из него делает `QgsGeometry.fromRect`. Построим квадрат ячейки нашего здания:

```python
square = QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + 1000, y0 + 1000))
```

```python
square.area() / 1000000, square.contains(point)
```

```
(1.0, True)
```

Площадь квадрата — ровно один квадратный километр, и точка здания внутри него. `contains` — вопрос «содержит ли»: геометрия слева содержит геометрию в скобках.

**Вектор и растр.** Слой квадратов — векторный: у каждого объекта геометрия и поля. Тот же результат можно записать **растром** — таблицей пикселей, как фотографию. У растра нет объектов и полей: есть ширина и высота в пикселях, размер пикселя на земле и одно число в каждом пикселе. Если пиксель сделать размером с ячейку, один пиксель и будет одной ячейкой. Растр сетки удобно публиковать: это маленький файл формата GeoTIFF, его открывает любая программа для карт, и в нём по построению нет ничего, кроме чисел по квадратам.

Из векторного слоя растр делает алгоритм `gdal:rasterize`: он «прожигает» в пикселях значение поля тех объектов, которые эти пиксели накрывают. Попробуем на двух придуманных квадратах с числами 3 и 5, между которыми одна пустая ячейка.

```python
trial = QgsVectorLayer("Polygon?crs=EPSG:3035&field=value:integer", "trial", "memory")
```

```python
features = []
```

```python
for x, value in [(3030000, 3), (3032000, 5)]:
    feature = QgsFeature(trial.fields())
    feature.setGeometry(QgsGeometry.fromRect(QgsRectangle(x, 2346000, x + 1000, 2347000)))
    feature.setAttributes([value])
    features.append(feature)

```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке.

```python
added = trial.dataProvider().addFeatures(features)
```

```python
trial.updateExtents()
```

```python
trial.featureCount(), trial.extent().toString(0)
```

```
(2, '3030000,2346000 : 3033000,2347000')
```

Слой в памяти с двумя квадратами. Его охват — три километра в ширину и один в высоту.

| Строка | Что делает |
|---|---|
| `"Polygon?crs=EPSG:3035&field=value:integer"` | слой в памяти: многоугольники, система координат, одно целое поле `value` |
| `QgsFeature(trial.fields())` | новый пустой объект с полями слоя |
| `feature.setGeometry(...)` | его геометрия — квадрат |
| `feature.setAttributes([value])` | значения его полей, списком по порядку полей |
| `added = trial.dataProvider().addFeatures(features)` | записать объекты в слой; ответ метода кладём в имя `added`, чтобы консоль его не печатала |
| `trial.updateExtents()` | пересчитать охват слоя после добавления объектов |

Теперь растр:

```python
trial_file = Path(project.homePath()) / "output" / "trial.tif"
```

```python
result = processing.run("gdal:rasterize", {"INPUT": trial, "FIELD": "value", "UNITS": 1, "WIDTH": 1000, "HEIGHT": 1000, "EXTENT": "3030000,3033000,2346000,2347000 [EPSG:3035]", "NODATA": -1, "INIT": -1, "OUTPUT": str(trial_file)})
```

```python
raster = QgsRasterLayer(str(trial_file), "trial")
```

```python
raster.width(), raster.height(), raster.rasterUnitsPerPixelX()
```

```
(3, 1, 1000.0)
```

Три пикселя в ширину, один в высоту, пиксель — 1000 м. Что в пикселях? Спросим значение в середине каждого:

```python
[raster.dataProvider().sample(QgsPointXY(x, 2346500), 1) for x in [3030500, 3031500, 3032500]]
```

```
[(3.0, True), (nan, False), (5.0, True)]
```

В первом пикселе 3, в третьем 5 — числа квадратов. В среднем числа нет: `nan` и `False`. Над ним не было квадрата, и растр честно говорит «данных нет».

| Параметр | Что значит |
|---|---|
| `"INPUT"`, `"FIELD"` | слой и поле, значение которого записывается в пиксели |
| `"UNITS": 1`, `"WIDTH": 1000`, `"HEIGHT": 1000` | размер пикселя задан в единицах системы координат: 1000 на 1000 м |
| `"EXTENT"` | охват растра: `xmin,xmax,ymin,ymax` и в квадратных скобках система координат; он задаёт, где проходят края пикселей |
| `"INIT": -1` | число, которым растр заполняется до прожигания |
| `"NODATA": -1` | это число объявляется значением «данных нет» |
| `"OUTPUT"` | файл GeoTIFF |

`INIT` и `NODATA` работают парой [9]. Сначала весь растр заполняется числом −1. Потом квадраты прожигают свои значения. Там, где квадратов не было, остаётся −1, а раз −1 объявлено значением «данных нет», программа показывает такой пиксель пустым. Число −1 выбрано потому, что ни класс, ни число жилищ отрицательными не бывают.

`sample` отвечает парой: значение и признак, есть ли оно. `1` в скобках — номер канала растра; у нашего растра канал один.

Сводку по всему растру даёт `bandStatistics`:

```python
stats = raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.sum
```

```
(2, 8.0)
```

Пикселей с данными два, сумма их значений 8: это 3 + 5. Пустой пиксель в счёт не идёт. Этими двумя числами мы потом проверим настоящие растры.

Файл `trial.tif` пробный, результатом он не является; его можно удалить из папки `output`.

**Коротко:** квадрат ячейки — `QgsGeometry.fromRect(QgsRectangle(...))`; `gdal:rasterize` делает из квадратов растр, где один пиксель — одна ячейка, а пиксель без квадрата — «данных нет».

## Кирпичик 5. Скрипт сетки

Всё, из чего состоит скрипт, мы сделали руками: ячейку точки, перевод координат, точку на здании, квадрат, растр. Счётчик «ячейка → числа» устроен так же, как счётчик участков линий в скрипте срочности, а правило малых чисел — та же функция ядра `cells_to_hide`, через которую проходят таблица по приходам и итоги по классам. Скрипт пишем шестью частями и запускаем один раз, в конце.

Создадим в VS Code, в папке `linereach_lena/scripts`, файл `10_01_grid.py`. Части вписываем одну под другой; между частями — одна пустая строка.

### Часть 1. Заголовок, настройки, данные

```python
# Grid of zones with no individual buildings: output 4 of the tool.
# Every residential building is counted in the cell of the European 1 km grid (Grid_ETRS89-LAEA, EPSG:3035)
# that holds its point on surface. A cell gets its buildings, its dwellings and its most urgent class.
# A cell with fewer than 5 residential buildings carries no numbers.
# Saved to output/grid.gpkg (layer grid_1km) and to two rasters with one pixel for every cell:
# output/grid_urgency.tif and output/grid_dwellings.tif.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer buildings_urgency in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsGeometry,
                       QgsProject, QgsRasterLayer, QgsRectangle, QgsVectorLayer)

import linereach_core as core

# Take the data
cell_m = 1000                            # size of a grid cell, metres: the European 1 km grid
grid_crs = "EPSG:3035"                   # ETRS89-LAEA Europe, the CRS of the European grid
min_buildings = 5                        # fewer residential buildings than this: the cell carries no numbers
no_data = -1                             # value of a pixel with no number

project = QgsProject.instance()
home = Path(project.homePath())
grid_file = home / "output" / "grid.gpkg"
```

| Строка | Что делает |
|---|---|
| `from qgis.core import (...)` | длинный список имён в скобках можно переносить на следующую строку |
| `import linereach_core as core` | ядро; в папке `scripts` лежит файл-указатель на ядро из папки инструмента |
| `cell_m = 1000`, `grid_crs = "EPSG:3035"` | размер ячейки и система координат европейской сетки |
| `min_buildings = 5` | порог малых чисел из задания |
| `no_data = -1` | число «данных нет» для растров |
| `grid_file` | файл результата |

На своих данных в этой части ничего не меняется, пока муниципалитет лежит в Европе: сетка одна на всех.

### Часть 2. Проверяем вход

```python
# Check the input
found = project.mapLayersByName("buildings_urgency")
if not found:
    raise ValueError("the project has no layer buildings_urgency: run the urgency script first")
buildings = found[0]
to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), project)
```

Слой срочности зданий должен быть в проекте; если его нет, скрипт останавливается и говорит, что запустить. Последняя строка готовит перевод координат из системы слоя зданий в систему сетки. Системой зданий может быть любая: перевод берёт её из самого слоя.

### Часть 3. Считаем здания по ячейкам

```python
# Calculate: every building counted in its cell
cells = {}                               # lower-left corner of the cell -> [buildings, dwellings, most urgent class]
for building in buildings.getFeatures():
    point = building.geometry().pointOnSurface()
    point.transform(to_grid)
    cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)
    row = cells.setdefault(cell, [0, 0, 5])
    row[0] += 1
    row[1] += building["numberOfDwellings"]
    row[2] = min(row[2], building["urgency"])

# Calculate: the cells that carry no numbers
hidden = core.cells_to_hide({("all", cell): cells[cell][:2] for cell in cells}, ["all"], sorted(cells), min_buildings)
```

Один проход по всем зданиям.

| Строка | Что делает |
|---|---|
| `point = building.geometry().pointOnSurface()` | точка на здании |
| `point.transform(to_grid)` | та же точка в EPSG:3035 |
| `cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)` | угол ячейки, в которой лежит точка |
| `row = cells.setdefault(cell, [0, 0, 5])` | счётчик этой ячейки: здания, жилища, самый срочный класс; если ячейки ещё нет в словаре, сначала кладётся пустой счётчик с классом 5, наименее срочным |
| `row[0] += 1`, `row[1] += ...` | ещё одно здание и его жилища |
| `row[2] = min(row[2], building["urgency"])` | самый срочный класс — наименьший номер |

В консоли мы пробовали `point.transform(to_grid)` и видели ответ `Success`. В скрипте та же строка ничего не печатает: консоль показывает ответ каждой строки, которую в неё ввели, а скрипт печатает только то, что велено через `print`.

Потом правило малых чисел:

| Строка | Что делает |
|---|---|
| `{("all", cell): cells[cell][:2] for cell in cells}` | таблица для правила: одна строка `all`, столбцы — ячейки; в клетке первые два числа счётчика, здания и жилища. `[:2]` — срез: первые два элемента списка |
| `core.cells_to_hide(..., ["all"], sorted(cells), min_buildings)` | функция ядра отвечает, какие клетки показывать нельзя |

Функция скрывает ячейки, в которых меньше пяти зданий. Если такая ячейка окажется одна, функция скроет и вторую — показанную ячейку с наименьшим числом зданий: иначе число единственной скрытой ячейки находилось бы вычитанием из итога.

На своих данных в этой части ничего не меняется.

### Часть 4. Строим слой сетки

```python
# Calculate: the grid layer, one square for every cell with buildings
grid = QgsVectorLayer(f"Polygon?crs={grid_crs}&field=cell:string(20)&field=buildings:integer"
                      "&field=dwellings:integer&field=urgency:integer", "grid_1km", "memory")
squares = []
for (x0, y0), row in sorted(cells.items()):
    square = QgsFeature(grid.fields())
    square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))
    if ("all", (x0, y0)) in hidden:
        square.setAttributes([core.cell_code(x0, y0), None, None, None])
    else:
        square.setAttributes([core.cell_code(x0, y0)] + row)
    squares.append(square)
grid.dataProvider().addFeatures(squares)
grid.updateExtents()
```

Слой в памяти с четырьмя полями: имя ячейки и три числа. Для каждой ячейки словаря — один квадрат.

| Строка | Что делает |
|---|---|
| `"...&field=cell:string(20)&field=buildings:integer" "&field=dwellings:integer..."` | описание слоя разбито на две части в кавычках; Python склеивает две соседние строки в одну |
| `for (x0, y0), row in sorted(cells.items()):` | перебор пар «угол, счётчик» по порядку углов; угол сразу раскладывается на `x0` и `y0` |
| `square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))` | квадрат ячейки |
| `if ("all", (x0, y0)) in hidden:` | ячейка скрыта — в поля идёт только имя, три числа пустые (`None`) |
| `square.setAttributes([core.cell_code(x0, y0)] + row)` | иначе имя и три числа счётчика; `+` склеивает два списка |
| `grid.dataProvider().addFeatures(squares)`, `grid.updateExtents()` | записать квадраты в слой и пересчитать его охват |

Скрытая ячейка остаётся в слое квадратом без чисел. Так видно, что в этом квадрате жилые дома есть, но сколько их и какого они класса, слой не говорит.

### Часть 5. Проверяем результат и печатаем итоги

```python
# Check the result
shown = [square for square in grid.getFeatures() if square["buildings"] is not None]
if sum(row[0] for row in cells.values()) != buildings.featureCount():
    raise ValueError("the buildings of the cells do not add up to the buildings of the layer")
if any(square["buildings"] < min_buildings for square in shown):
    raise ValueError(f"a shown cell has fewer than {min_buildings} buildings")
print(f"grid_1km: {grid.featureCount()} cells with residential buildings; shown: {len(shown)}, "
      f"with no numbers: {grid.featureCount() - len(shown)}")
print(f"  buildings in the shown cells: {sum(square['buildings'] for square in shown)} of {buildings.featureCount()}; "
      f"dwellings: {sum(square['dwellings'] for square in shown)} of {sum(row[1] for row in cells.values())}")
for urgency_class in sorted({square["urgency"] for square in shown}):
    print(f"  most urgent class {urgency_class}: {sum(1 for square in shown if square['urgency'] == urgency_class)} cells")
```

| Строка | Что делает |
|---|---|
| `shown = [square for square in grid.getFeatures() if square["buildings"] is not None]` | ячейки, у которых числа есть |
| первая остановка | здания по всем ячейкам должны в сумме дать все здания слоя: ни одно не потеряно и не посчитано дважды |
| вторая остановка | среди показанных ячеек не должно быть ни одной с числом зданий меньше порога |
| три `print` | сколько ячеек с жилыми зданиями, сколько показано и сколько без чисел; сколько зданий и жилищ в показанных; сколько показанных ячеек каждого класса |

### Часть 6. Сохраняем

```python
# Save
processing.run("native:package", {"LAYERS": [grid], "OUTPUT": str(grid_file), "OVERWRITE": False})
print(f"saved: {grid_file.name}, layer {grid.name()}")
extent = grid.extent()
frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_crs}]"
with_numbers = processing.run("native:extractbyexpression", {
    "INPUT": grid, "EXPRESSION": '"buildings" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
for field in ["urgency", "dwellings"]:
    raster_file = home / "output" / f"grid_{field}.tif"
    processing.run("gdal:rasterize", {
        "INPUT": with_numbers, "FIELD": field, "UNITS": 1, "WIDTH": cell_m, "HEIGHT": cell_m,   # 1: the size of a pixel in metres
        "EXTENT": frame, "NODATA": no_data, "INIT": no_data, "OUTPUT": str(raster_file)})
    raster = QgsRasterLayer(str(raster_file), f"grid_{field}")
    if not raster.isValid():
        raise ValueError(f"the raster did not open from {raster_file.name}")
    print(f"saved: {raster_file.name}, {raster.width()} x {raster.height()} pixels of {raster.rasterUnitsPerPixelX():.0f} m, {raster.crs().authid()}")
if project.mapLayersByName(grid.name()):
    print(f"the project already has the layer {grid.name()}: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{grid_file}|layername={grid.name()}", grid.name(), "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer {grid.name()} did not open from {grid_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: {grid.name()}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Сначала слой сетки пишется в файл сетки. Потом растры.

| Строка | Что делает |
|---|---|
| `frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_crs}]"` | охват всех ячеек в том виде, в каком его ждёт алгоритм: четыре числа и система координат |
| `native:extractbyexpression` с выражением `"buildings" IS NOT NULL` | слой только из ячеек с числами: скрытые ячейки в растр не идут и остаются в нём пустыми пикселями |
| `for field in ["urgency", "dwellings"]:` | два растра: класс и жилища |
| `gdal:rasterize` | тот же вызов, что в пробе: поле, пиксель 1000 м, охват, `INIT` и `NODATA` |
| `raster = QgsRasterLayer(...)`, `raster.isValid()` | открываем готовый растр и проверяем, что он открылся |
| `raster.width()`, `raster.height()`, `raster.rasterUnitsPerPixelX()` | его размер в пикселях и размер пикселя |

Охват обоим растрам задаём один и тот же, по всем ячейкам с домами, а не только по показанным. Тогда пиксели двух растров совпадают друг с другом и с ячейками европейской сетки.

В конце слой сетки добавляется в проект, если его там ещё нет.

Сохраним файл (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux). В файле должно получиться 102 строки. Откроем его в редакторе консоли Python и запустим (**Run Script**):

```
grid_1km: 97 cells with residential buildings; shown: 79, with no numbers: 18
  buildings in the shown cells: 4142 of 4183; dwellings: 8152 of 8196
  most urgent class 1: 1 cells
  most urgent class 2: 15 cells
  most urgent class 3: 24 cells
  most urgent class 4: 15 cells
  most urgent class 5: 24 cells
saved: grid.gpkg, layer grid_1km
saved: grid_urgency.tif, 17 x 23 pixels of 1000 m, EPSG:3035
saved: grid_dwellings.tif, 17 x 23 pixels of 1000 m, EPSG:3035
added to the project: grid_1km, 97 features, EPSG:3035
```

Прочитаем по порядку.

**Ячейки.** Жилые здания Lena стоят в 97 ячейках. Площадь муниципалитета — 318 квадратных километров, так что жилые дома есть меньше чем в трети его квадратов: Lena — горы, и жильё собрано в долинах. У 79 ячеек числа есть, у 18 зданий меньше пяти, и чисел у них нет.

**Что осталось за скрытыми ячейками.** В показанных ячейках 4142 здания из 4183 и 8152 жилища из 8196. Скрыто немного, и это видно сразу: правило убирает редкие дома на склонах, а не населённые места.

**Классы.** У одной показанной ячейки самый срочный класс 1, у пятнадцати — 2, у двадцати четырёх — 3, у пятнадцати — 4, у двадцати четырёх — 5.

**Растры.** Оба — 17 пикселей в ширину и 23 в высоту, пиксель 1000 м, EPSG:3035.

**Карта.** Скрипт добавил слой сетки в проект, и в панели **Layers** он стоит наверху. На карте квадраты тянутся цепочкой с севера на юг, вдоль дорог, а большая часть муниципалитета пуста. Все 97 квадратов нарисованы одним цветом: ячейку с числами по цвету не отличить от ячейки без чисел.

```{figure} ../images/ch10-01-grid-cells.png
:alt: Карта QGIS: слой `grid_1km` — жёлтые квадраты 1 × 1 км — поверх границы муниципалитета `boundary` (красная линия) и дорог `roads` (тёмно-синие); масштаб всей Lena; в панели Layers слой `grid_1km` стоит первым. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Карта QGIS: слой `grid_1km` — жёлтые квадраты 1 × 1 км — поверх границы муниципалитета `boundary` (красная линия) и дорог `roads` (тёмно-синие); масштаб всей Lena; в панели Layers слой `grid_1km` стоит первым. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Сохраним проект: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux.

**Коротко:** скрипт сетки считает здания, жилища и самый срочный класс по ячейкам европейской сетки, убирает числа у ячеек с менее чем пятью зданиями и сохраняет слой квадратов и два растра.

## Проверяем результат вторым способом

**Слой сетки.** Посчитаем ячейки без чисел и с числами прямо в сохранённом слое:

```python
grid_layer = project.mapLayersByName("grid_1km")[0]
```

```python
sum(1 for f in grid_layer.getFeatures() if f["buildings"] is None), sum(1 for f in grid_layer.getFeatures() if f["buildings"] is not None)
```

```
(18, 79)
```

18 и 79 — как напечатал скрипт.

**Растры.** В растре срочности пикселей с данными должно быть столько же, сколько показанных ячеек, а значения — от 1 до 5:

```python
urgency_raster = QgsRasterLayer(str(Path(project.homePath()) / "output" / "grid_urgency.tif"), "grid_urgency")
```

```python
stats = urgency_raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.minimumValue, stats.maximumValue
```

```
(79, 1.0, 5.0)
```

79 пикселей, классы от 1 до 5. Все остальные пиксели пустые: и там, где домов нет, и там, где ячейка скрыта. По растру одно от другого не отличить, и это правильно.

В растре жилищ сумма пикселей должна равняться жилищам показанных ячеек:

```python
dwellings_raster = QgsRasterLayer(str(Path(project.homePath()) / "output" / "grid_dwellings.tif"), "grid_dwellings")
```

```python
stats = dwellings_raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.sum
```

```
(79, 8152.0)
```

8152 — столько же, сколько в строке скрипта.

**Все жилища — из слоя зданий.**

```python
sum(f["numberOfDwellings"] for f in buildings.getFeatures())
```

```
8196
```

8196, как в строке скрипта. Разница 8196 − 8152 = 44 жилища приходится на 18 скрытых ячеек вместе.

**Одна ячейка — другим путём.** Скрипт находит ячейку здания арифметикой, делением координат. Проверим её геометрией: возьмём квадрат самой населённой ячейки и посчитаем здания, чья точка лежит внутри него.

```python
largest = sorted((f["buildings"], f["cell"]) for f in grid_layer.getFeatures() if f["buildings"] is not None)[-1]
```

```python
largest
```

```
(504, '1kmN2363E3040')
```

В самой населённой ячейке 504 жилых здания. Список пар «здания, имя» отсортирован, и `[-1]` берёт последнюю, с наибольшим числом зданий.

```python
square = next(f.geometry() for f in grid_layer.getFeatures() if f["cell"] == largest[1])
```

```python
inside = 0
```

```python
for f in buildings.getFeatures():
    point = f.geometry().pointOnSurface()
    done = point.transform(to_grid)
    if square.contains(point):
        inside += 1

```

После последней строки цикла — **Enter** на пустой строке. Ответ `transform` кладём в имя `done`: иначе консоль напечатала бы `Success` 4183 раза, по разу на здание.

```python
inside
```

```
504
```

504 здания внутри квадрата — столько же насчитала арифметика.

| Что | Чем | Итог |
|---|---|---|
| ни одно здание не потеряно | остановка в скрипте: сумма по ячейкам равна числу зданий слоя | 4183 |
| ячейки с числами и без | счёт по сохранённому слою | 79 и 18 |
| растр срочности | число пикселей с данными, наименьшее и наибольшее значение | 79; от 1 до 5 |
| растр жилищ | сумма пикселей | 8152 и 8152 |
| ячейка здания | геометрия вместо арифметики, самая населённая ячейка | 504 и 504 |

## Что мы показываем, а что нет

Слой сетки и два растра — первый результат о зданиях, который можно публиковать целиком, а не только итогами. В нём нет ни одного здания, а число есть только у ячейки, в которой зданий не меньше пяти. Так записано и в задании инструмента, и в плане LineReach study [1, 2].

Здесь стоит остановиться на одном месте. Когда мы считали классы срочности зданий, два самых срочных класса не печатались: в одном из них меньше пяти зданий. А сегодня скрипт напечатал, что у одной ячейки самый срочный класс 1. Противоречия нет, но разницу надо понимать. Число зданий первого класса мы по-прежнему не называем. Ячейка первого класса говорит другое: среди её зданий, которых не меньше пяти, есть хотя бы одно такое. Какое именно и сколько их, по сетке не узнать. Это и есть уровень подробности, на который рассчитан четвёртый результат.

У сетки есть своя цена. Дом на склоне, вдали от деревни, почти всегда попадает в ячейку, где зданий меньше пяти, и из результата исчезает. А такие дома часто и есть самые далёкие от помощи. Сетка отвечает муниципалитету на вопрос «где на территории», но не заменяет слой зданий для пожарной службы.

## Записываем

Сетка — новый шаг расчёта и новое допущение. Записываем оба.

**Правки: задание.** Откроем в VS Code `linereach/docs/SPEC.md`. Правок две.

**Первая: новый пункт расчёта.**

*Зачем.* В разделе о расчёте шесть шагов, от расстояния до участков линий. Сетка названа среди результатов, но как она считается, в задании не сказано.

*Где.* Раздел `## 4. Calculation`, нумерованный список. Последний пункт начинается словами `6. **Line sections.**`. Ставим курсор в конец этого пункта, нажимаем **Enter** и пишем новый пункт. Пустой строки между пунктами нет.

Было, конец списка:

```markdown
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.
```

Стало:

```markdown
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.
7. **Grid.** Residential buildings are counted by the cells of the European 1 km grid (Grid_ETRS89-LAEA, EPSG:3035); a building belongs to the cell that holds its point on surface. Each cell gets its buildings, its dwellings and its most urgent class.
```

**Вторая: строка версии.** Строка под заголовком файла; она начинается словом `Version`: номер на единицу больше, дата сегодняшняя.

Было, начало строки, у нас:

```
Version 0.4, 2026-12-27.
```

Стало:

```
Version 0.5, 2026-12-28.
```

Сохраним файл.

**Правки: допущения.** Откроем `linereach/docs/ASSUMPTIONS.md`. Правок две.

**Первая: новое допущение A9.**

*Зачем.* Сетка — упрощение: те же здания можно разложить по квадратам иначе, и числа ячеек будут другими. Это надо записать вместе с тем, куда оно сдвигает ответ.

*Где.* В самом конце файла, после последней строки допущения A8. Оставляем пустую строку и вписываем блок.

```markdown
## A9. The grid is one of many possible grids

The cells are those of the European 1 km grid; a building belongs to the cell that holds its point on surface. Another cell size or another origin would group the same buildings differently, and a hamlet cut by a cell edge may fall below 5 buildings in both cells.

**Effect.** The total of the municipality does not depend on the grid; the value of a single cell does. Cells with fewer than 5 residential buildings carry no numbers, so the dwellings shown on the grid are **fewer** than the dwellings of the municipality; isolated houses, often the farthest from help, are the ones that disappear.

**Check.** Totals: the buildings of all cells add up to the buildings of the layer; the grid script prints how many buildings and dwellings are in the shown cells.
```

В допущении три части, как во всех остальных: что упрощаем, куда это сдвигает ответ и какая проверка это показывает.

**Вторая: строка версии.**

Было, начало строки, у нас:

```
Version 0.8, 2026-12-27.
```

Стало:

```
Version 0.9, 2026-12-28.
```

Сохраним файл.

**Записываем в историю.** В терминале VS Code, из папки `linereach`:

```
git status
```

В ответе должно быть четыре изменённых файла: `docs/ASSUMPTIONS.md`, `docs/SPEC.md`, `linereach_core.py`, `tests/test_core.py`. Команда `git diff` покажет сами изменения; сверим их с блоками этого урока. Потом:

```
git add linereach_core.py tests/test_core.py docs/SPEC.md docs/ASSUMPTIONS.md
git commit -m "Grid cell and cell code in the core, with tests; the grid in the specification and in the assumptions"
git push
```

Номер версии инструмента сегодня не меняется, и записи в журнале изменений нет: версия 0.4 будет готова, когда сетка и остальные результаты станут алгоритмами. Скрипт сетки лежит в рабочей папке `linereach_lena`, она не репозиторий.

## Это интересно

У европейской сетки два способа писать имя ячейки, и они отличаются порядком координат. Спецификация INSPIRE ставит первой координату y: `1kmN2599E4695` [3]. А в описании опорной сетки Европейского агентства по окружающей среде, по которому имена и вошли в INSPIRE, пример записан наоборот, сначала x: `1kmE5432N4321` [4]. В обоих случаях буква перед числом говорит, какая это координата, так что прочитать имя можно всегда. Но сравнивать два набора данных по именам ячеек можно только после того, как проверен порядок букв в каждом.

## Секреты программиста

**Правило без карты — в ядро.** «В какой ячейке точка» выглядит как задача для геометрии, а решается одним делением. Всё, что можно посчитать без слоёв, живёт в ядре и проверяется тестом за тысячную долю секунды.

**Тест по примеру из документа.** Имя ячейки в тесте взято из спецификации. Если мы перепутаем порядок координат, тест провалится, и спорить придётся не с собственной памятью, а с документом.

**Ответ метода — в имя.** Консоль печатает ответ каждой введённой строки, и в цикле это тысячи строк. Строка вида `done = point.transform(to_grid)` делает то же самое и молчит.

**Один охват на все растры.** Растры одной сетки сравниваются пиксель в пиксель, только если у них одинаковые охват и размер пикселя. Поэтому охват считается один раз и передаётся обоим.

**Проба на двух квадратах.** Что делают `INIT` и `NODATA`, проще увидеть на растре из трёх пикселей, чем прочитать. Проба стоит минуту и остаётся в голове.

## Новые термины

| Термин | Что значит |
|---|---|
| сетка, `Grid_ETRS89-LAEA` | европейская сетка квадратных ячеек в системе координат EPSG:3035; ячейки отсчитываются от начала координат |
| ячейка сетки | квадрат сетки; у нас 1 × 1 км |
| имя ячейки | размер и левый нижний угол в километрах: `1kmN2354E3039` |
| `//` | деление нацело: дробная часть отбрасывается |
| `grid_cell`, `cell_code` | функции ядра: угол ячейки по координатам точки; имя ячейки по углу |
| точка на поверхности, `pointOnSurface()` | точка, которая гарантированно лежит внутри многоугольника |
| `QgsCoordinateTransform` | перевод координат из одной системы в другую |
| `QgsGeometry.fromRect(QgsRectangle(...))` | геометрия прямоугольника по двум углам |
| растр | таблица пикселей с одним числом в каждом; у нас один пиксель — одна ячейка |
| GeoTIFF | формат файла растра с привязкой к земле |
| `gdal:rasterize` | алгоритм: записать значение поля объектов в пиксели растра |
| «данных нет», `NODATA` | число, которым в растре помечен пиксель без значения |
| `bandStatistics`, `sample` | сводка по каналу растра; значение растра в точке |
| слой сетки, `grid_1km` | квадраты ячеек с числом зданий, жилищ и самым срочным классом |

## Возможные ошибки

**`AttributeError: module 'linereach_core' has no attribute 'grid_cell'`** — QGIS помнит ядро, загруженное до правок. Закройте QGIS и откройте заново. Или ядро сохранено не в папке инструмента `linereach`.

**`ValueError: the project has no layer buildings_urgency: run the urgency script first`** — в проекте нет слоя срочности зданий. Запустите скрипт срочности `scripts/09_01_urgency.py` и сохраните проект.

**Консоль печатает сотни строк `<GeometryOperationResult.Success: 0>`** — в цикле, введённом в консоль, строка `point.transform(to_grid)` стоит без имени слева. Ошибки нет, результат верный; чтобы консоль молчала, пишем `done = point.transform(to_grid)`.

**Имя ячейки начинается не с `1kmN23…E30…`, а с других чисел** — в `grid_cell` попали координаты в EPSG:25830: точка не переведена, пропущена строка `point.transform(to_grid)`. Ошибки Python не будет, ячейки просто окажутся не на европейской сетке.

**Растр из одного цвета, `stats.elementCount` равен числу всех пикселей** — в вызове `gdal:rasterize` нет `"INIT"` или `"NODATA"`: растр заполнен нулями, и ноль считается данными.

**`FAILED (failures=1)` в тесте `test_cell_code`** — в функции `cell_code` перепутан порядок: сначала идёт `N` с координатой `y0`, потом `E` с координатой `x0`.

## Проверьте на своих данных

Для другого муниципалитета Европы в скрипте сетки не меняется ничего: сетка та же, система координат зданий берётся из слоя. Что должно получиться:

- первая остановка скрипта не срабатывает: здания по ячейкам в сумме дают все здания слоя;
- у обоих растров пиксель 1000 м и EPSG:3035, а размеры в пикселях равны ширине и высоте охвата ячеек в километрах;
- число пикселей с данными в каждом растре равно числу показанных ячеек, а сумма растра жилищ — жилищам показанных ячеек.

Если муниципалитет лежит вне Европы, у него будет другая сетка и другая равновеликая проекция: меняются `grid_crs` в скрипте и правило имени ячейки в ядре.

Сколько ячеек окажется без чисел, зависит от того, как расселены люди. В Lena это 18 ячеек из 97 и 44 жилища из 8196. В муниципалитете из одиночных хуторов скрытых ячеек может быть большинство, и тогда об этом надо сказать рядом с картой.

## Три вопроса

1. Почему ячейки отсчитываются от начала координат EPSG:3035, а не от угла муниципалитета?

:::{dropdown} Ответ
Чтобы сетка была одна на всех. Если начать от угла муниципалитета, у соседнего будет своя сетка, и на границе квадраты не сойдутся; два муниципалитета нельзя будет ни сравнить, ни сложить. Сетка от начала координат уже лежит на земле, и любой, кто считает по ней, получит те же ячейки.
:::

2. В ячейке шесть жилых зданий, и её самый срочный класс — 1. Что из этого можно узнать об отдельном доме?

:::{dropdown} Ответ
Что среди шести зданий этого квадратного километра есть хотя бы одно первого класса. Какое именно и сколько их, по ячейке узнать нельзя. Правило малых чисел здесь на своей границе: шесть — немногим больше пяти, и чем меньше зданий в ячейке, тем ближе её значение к отдельному дому. Поэтому порог записан в задании и в настройке скрипта, а не спрятан в коде.
:::

3. Почему скрытые ячейки не попадают в растр, хотя в слое сетки они есть?

:::{dropdown} Ответ
В слое у скрытой ячейки есть квадрат и имя, но нет чисел, и это видно в таблице. В растре у пикселя только одно число, и «числа нет» можно записать единственным способом — значением «данных нет». Поэтому перед прожиганием скрипт отбирает ячейки с числами, а скрытые остаются пустыми пикселями, как и квадраты без домов.
:::

## Три задания

1. Порог малых чисел — настройка. Сколько ячеек Lena осталось бы без чисел при пороге 10 зданий? Посчитайте в консоли после запуска скрипта сетки: словарь `cells` скрипт оставил в консоли.

:::{dropdown} Ответ
Считаем ячейки, в которых зданий меньше десяти:

```python
sum(1 for row in cells.values() if row[0] < 10)
```

```
27
```

27 ячеек из 97 вместо 18. Чем выше порог, тем надёжнее закрыты отдельные дома и тем больше территории остаётся без чисел.
:::

2. Вспомним срочность. Какой класс у здания во втором интервале расстояния, до которого ночью ехать 25 минут? Ответьте по матрице и проверьте функцией ядра.

:::{dropdown} Ответ
Второй интервал расстояния, время от 20 до 30 минут — класс 2.

```python
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

```python
core.urgency_class(2, 25.0, urgency)
```

```
2
```
:::

3. Вспомним время на отрезке дороги. Сколько минут машина едет 2,4 км при скорости 50 км/ч? Посчитайте вручную и проверьте функцией ядра.

:::{dropdown} Ответ
2,4 / 50 × 60 = 2,88 минуты.

```python
core.segment_minutes(2.4, 50)
```

```
2.88
```
:::

## Источники

1. LineReach: задание `docs/SPEC.md` (раздел 5, результат 4; раздел 7 о малых числах), план версий `docs/ROADMAP.md` (версия 0.4), допущения `docs/ASSUMPTIONS.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, регистрация на OSF, план анализа: раздел 13 (разведочные анализы: жилища по приходам и на сетке 1 км, ячейки с менее чем пятью зданиями скрыты), раздел 15 (публикуются итоги по территории; ни одно значение не показывается для ячейки или части муниципалитета с менее чем пятью зданиями). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. INSPIRE, D2.8.I.2 Data Specification on Geographical Grid Systems – Technical Guidelines, версия 3.2.0 от 31.01.2023, раздел 5.2.1: сетка `Grid_ETRS89-LAEA`, начало сетки в начале координат ETRS89-LAEA, имя ячейки по левому нижнему углу, пример `1kmN2599E4695`. <https://inspire-mif.github.io/technical-guidelines/data/gg/dataspecification_gg.pdf> (открыто 27.12.2026).
4. European Environment Agency, H. Peifer, «About the EEA reference grid», сентябрь 2011 года: система координат EPSG:3035, правило имени ячейки, пример `1kmE5432N4321`. <https://www.eea.europa.eu/data-and-maps/data/eea-reference-grids-1/about-the-eea-reference-grid/eea_reference_grid_v1.pdf/at_download/file> (открыто 27.12.2026).
5. Dirección General del Catastro, INSPIRE Buildings, Lena, выпуск 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
6. Instituto Geográfico Nacional, BTN, тема «Energia», выпуск 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
7. OpenStreetMap, выгрузка Geofabrik для Asturias, данные до 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
8. Ответы получены у нас 27.12.2026: консоль и скрипт — QGIS 4.4.0 (macOS); тесты — Python из QGIS 4.4.0 в терминале VS Code.
9. GDAL, документация программы `gdal_rasterize`: параметры `-a` (поле со значением), `-init` (заполнение растра до прожигания), `-a_nodata` (значение «данных нет»), `-tr` (размер пикселя), `-te` (охват). <https://gdal.org/en/stable/programs/gdal_rasterize.html> (открыто 27.12.2026).
