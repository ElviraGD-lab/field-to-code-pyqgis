---
title: "Ядро без QGIS и первые тесты"
---

## Где мы остановились

Версия 0.1 инструмента готова: расстояние от каждого жилого здания до ближайшей линии, интервал, таблица по приходам, карта полноты линий и проверка расстояний. Всё это делают скрипты в папке `linereach_lena/scripts`. Скрипты опираются на **ядро** — модуль `linereach_core.py`: правила и расчёты, которым не нужна карта. Это интервалы расстояния, класс напряжения, скрытие малых клеток таблицы, время на отрезке дороги.

Пока ядро лежит среди учебных скриптов, а проверяли мы его отдельным скриптом проверки, глазами: печатали ответы и сравнивали с тем, что посчитали вручную.

Сегодня ядро переедет в папку инструмента, и у него появятся **тесты** — проверки, которые компьютер делает сам и сам говорит, всё ли в порядке.

Файлы урока. Новых имён три:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `linereach/linereach_core.py` | **ядро** | новое место: папка инструмента |
| `linereach_lena/scripts/linereach_core.py` | **указатель на ядро** | новый: две строки, которые читают ядро из папки инструмента |
| `linereach/tests/test_core.py` | **тесты ядра** | новый: девять проверок функций ядра |
| окно **Terminal** в VS Code | **терминал** | терминал VS Code, тот же, что в работе с git: окно, где мы пишем команды компьютеру |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Версия 0.1 работает: её делают скрипты, которые мы запускаем по одному в QGIS. Версия 0.2 превращает скрипты в инструмент: ядро с тестами, один алгоритм Processing с настройками в файлах и отчётом о запуске, работа в QGIS 3.44 и 4.x. Сегодня первый шаг: ядро переезжает в папку инструмента и получает тесты.

Почему с ядра. В задании код разделён на два слоя. **Ядро** — правила и расчёты без карты, обычный Python без QGIS. **Слой QGIS** — всё, что читает слои, мерит геометрию и пишет результаты. Ядро проще всего проверить: ему не нужны ни карта, ни QGIS, а значит, его можно проверять сколько угодно раз за секунду. Если ядро ошибётся, ошибутся все результаты инструмента, поэтому проверяем его первым [3].

## Что мы хотим узнать

Как сделать так, чтобы ядро жило в одном месте, а проверки ядра запускались одной командой и сами говорили, всё ли верно.

Картина урока:

```
linereach_lena/scripts/linereach_core.py   ->  moves to  linereach/linereach_core.py
        |
        |  the old place keeps a pointer: two lines that read the core from the tool folder
        v
the scripts in linereach_lena/scripts still say "import linereach_core" and still work
        |
linereach/tests/test_core.py: nine tests, each a case worked out by hand
        |
        |  VS Code, Terminal:  <Python of QGIS> -m unittest discover -s tests -v
        v
"Ran 9 tests ... OK"   or   "FAILED" with the test, the answer and what was expected
```

Схема читается сверху вниз. Ядро переезжает из папки скриптов в папку инструмента. На старом месте остаётся указатель — две строки, которые читают ядро с нового места. Поэтому все прежние скрипты, где написано `import linereach_core`, работают как раньше. Ниже — файл тестов в папке инструмента: девять тестов, в каждом случай, посчитанный вручную. Внизу — запуск: в терминале VS Code одна команда запускает все тесты Python'ом из QGIS. Ответ — либо «Ran 9 tests … OK», либо «FAILED» с именем теста, полученным ответом и ожидаемым.

По шагам:

1. **Ядро в папке инструмента.** Перенос и указатель.
2. **Что такое тест.** Модуль `unittest`, класс тестов и проверки `assert…`.
3. **Запуск в терминале.** Одна команда — все тесты.
4. **Тест, который не прошёл.** Как выглядит ошибка и как её читать.

Новое умение урока — писать и запускать тесты. Код относится к ядру.

Проверка урока: все девять тестов проходят, и прежние скрипты по-прежнему находят ядро.

## Данные урока

Новых данных нет. Тесты читают только файл интервалов `config/distance_bands.csv` папки инструмента.

## Кирпичик 1. Ядро в папке инструмента

**Переносим.** Ядро — код инструмента, а не учебный скрипт. Его место — в папке инструмента `linereach`, рядом с описанием инструмента, настройками и правилами проверки. Тогда тот, кто возьмёт инструмент, получит ядро вместе с ним.

1. Откроем в Finder (в Проводнике на Windows) папку `linereach_lena/scripts`.
2. Скопируем файл `linereach_core.py` (**Cmd+C** на macOS, **Ctrl+C** на Windows и Linux) и вставим его (**Cmd+V** или **Ctrl+V**) в папку инструмента `linereach`, рядом с `README.md`.
3. Откроем папку инструмента в VS Code: **File → Open Folder…** → `linereach`.

В VS Code слева откроется список файлов папки, и в нём будет `linereach_core.py`. Откроем его и поправим две строки описания.

Первая — в самом начале файла, в описании модуля. После строки `Scripts use it with "import linereach_core as core".` добавим строку:

```python
It lives in the tool folder; the scripts folder holds only a pointer to it.
```

Вторая — в описании функции `strip_width`, ширины полосы, где по правилам нельзя строить. В расчёте инструмента эта функция не участвует: мы сравниваем интервалы расстояния, а не полосу (допущение A1 в `docs/ASSUMPTIONS.md`) [3]. Пусть это будет сказано прямо в коде. После строки `ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.` добавим:

```python
For reference only: the calculation compares distance bands, not this strip (assumption A1).
```

Сохраним файл: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux.

**Указатель.** Теперь в папке скриптов осталась старая копия ядра. Две копии — это опасно: поправишь одну, забудешь другую, и скрипты будут считать по старым правилам. Поэтому старую копию заменим **указателем**: файлом с тем же именем, который сам ничего не считает, а читает ядро из папки инструмента.

Откроем в VS Code файл `linereach_lena/scripts/linereach_core.py` (**File → Open File…**), выделим весь текст (**Cmd+A** на macOS, **Ctrl+A** на Windows и Linux) и заменим его этими четырьмя строками — двумя строками комментария и двумя строками кода:

```python
# The core of LineReach lives in the tool folder: linereach/linereach_core.py.
# This file only reads that file and runs it here, so the scripts in this folder keep working.
from pathlib import Path
exec((Path(__file__).resolve().parents[2] / "linereach" / "linereach_core.py").read_text(encoding="utf-8"))
```

Разберём последнюю строку изнутри наружу:

- `__file__` — путь к самому этому файлу; Python знает его у каждого модуля.
- `.resolve()` — полный путь, от корня диска.
- `.parents[2]` — папка на два уровня выше папки файла. `parents[0]` — `scripts`, `parents[1]` — `linereach_lena`, `parents[2]` — общая папка, где лежат и `linereach_lena`, и `linereach`.
- `/ "linereach" / "linereach_core.py"` — путь к ядру в папке инструмента.
- `.read_text(encoding="utf-8")` — текст ядра одной строкой.
- `exec(…)` — выполнить этот текст здесь, как если бы он был написан в этом файле.

Получается, что все классы и функции ядра появляются в указателе. Скрипт, который пишет `import linereach_core as core`, находит указатель и получает ядро — то, что лежит в папке инструмента. Ядро одно, и правят его в одном месте. Сохраним файл.

Скрипт проверки ядра `check_core.py` — тот, что печатал ответы ядра для сравнения глазами, — оставляем на месте: он тоже работает через указатель.

**Проверим в QGIS.** Откроем консоль Python в QGIS. Добавим папку скриптов в список, где Python ищет модули, загрузим ядро и спросим две вещи: откуда загружен модуль и правильно ли он считает интервал. Если QGIS уже был открыт и ядро в нём загружалось, его лучше перезапустить: Python помнит модуль, загруженный раньше.

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
Path(core.__file__).parent.name == "scripts", core.band_for_distance(10.0, core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv"))
```

```
(True, 2)
```

`core.__file__` — путь к файлу, из которого Python взял модуль; `Path(…).parent` — папка этого файла, а `.name` — её имя. Имя папки — `scripts`: модуль загружен из папки скриптов, это указатель. А функция `band_for_distance` пришла из ядра в папке инструмента: здание ровно в 10 м попало во второй интервал, как и должно, ведь нижняя граница входит в интервал [4].

**Коротко:** ядро живёт в папке инструмента; в папке скриптов — указатель, который его читает.

## Кирпичик 2. Что такое тест

До сих пор ядро мы проверяли скриптом, который печатал ответы, а мы сравнивали их глазами с тем, что посчитали вручную. Это работает, пока функций мало и мы помним, что ожидать. **Тест** делает то же, но сравнивает сам: в нём записан и вызов функции, и ответ, посчитанный заранее вручную. Компьютер запускает все тесты и говорит коротко: все прошли или какой не прошёл.

В Python для этого есть стандартный модуль `unittest` [1]. Он входит в сам Python, ставить ничего не нужно, и Python внутри QGIS его тоже содержит. Тесты записываются так:

- **класс тестов** — `class TestDistanceBands(unittest.TestCase):`. Класс — это группа функций под одним именем. Слово в скобках, `unittest.TestCase`, говорит, что это группа тестов. Название класса начинается с `Test`;
- **тест** — функция внутри класса, её имя начинается с `test_`. Внутри — вызов функции ядра и проверка ответа. Первым параметром у неё стоит `self` — так пишут функции внутри класса; через `self` мы вызываем проверки;
- **проверки**:

| Проверка | Что проверяет |
|---|---|
| `self.assertEqual(a, b)` | `a` равно `b` |
| `self.assertIsNone(a)` | `a` — это `None` |
| `self.assertAlmostEqual(a, b)` | `a` и `b` равны с точностью до семи знаков после запятой — для дробных чисел |
| `with self.assertRaises(ValueError):` | код в блоке под `with` останавливается с ошибкой `ValueError` |

Почему для дробных чисел своя проверка? Спросим консоль Python в QGIS, сколько минут занимают 2,4 км на скорости 80 км/ч:

```python
2.4 / 80 * 60
```

```
1.7999999999999998
```

Не ровно `1.8`. Дробные числа хранятся в двоичном виде с крошечной погрешностью, и `assertEqual` такое не простит.

Создадим в папке инструмента папку `tests`: в VS Code слева правый щелчок по пустому месту под списком файлов → **New Folder…** → `tests`. В ней — файл `test_core.py`: правый щелчок по папке `tests` → **New File…** → `test_core.py`. Впишем:

```python
# Tests of the LineReach core: each test gives a function a case worked out by hand
# and checks the answer. The core needs no QGIS, so the tests need no QGIS either.
# Run from the tool folder:  <Python of QGIS> -m unittest discover -s tests -v

import sys
import unittest
from pathlib import Path

tool_folder = Path(__file__).resolve().parents[1]      # tests/ -> the tool folder
sys.path.insert(0, str(tool_folder))

import linereach_core as core

bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")


class TestDistanceBands(unittest.TestCase):

    def test_bands_file(self):
        self.assertEqual(len(bands), 5)
        self.assertEqual(bands[0].from_m, 0)
        self.assertIsNone(bands[-1].to_m)

    def test_band_boundaries(self):
        distances = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
        expected = [1, 2, 2, 3, 4, 5, 5]         # a band includes its lower boundary only
        self.assertEqual([core.band_for_distance(d, bands) for d in distances], expected)

    def test_negative_distance_has_no_band(self):
        self.assertIsNone(core.band_for_distance(-1.0, bands))

    def test_count_by_band(self):
        self.assertEqual(core.count_by_band([1, 1, 2, None]), {1: 2, 2: 1, None: 1})


class TestVoltage(unittest.TestCase):

    def test_two_circuits_take_the_highest(self):
        self.assertEqual(core.parse_voltage("30000;12000"), 30.0)

    def test_tag_that_is_not_a_number(self):
        with self.assertRaises(ValueError):
            core.parse_voltage("30 kV")

    def test_voltage_classes(self):
        voltages = [30, 132, 220, 400, 300]
        expected = ["01", "02", "03", "04", None]
        self.assertEqual([core.voltage_class(v) for v in voltages], expected)


class TestTableAndTime(unittest.TestCase):

    def test_one_small_cell_in_a_two_by_two_table(self):
        cells = {("A", "x"): [3, 5], ("A", "y"): [10, 20], ("B", "x"): [8, 16], ("B", "y"): [12, 30]}
        hidden = core.cells_to_hide(cells, ["A", "B"], ["x", "y"])
        self.assertEqual(sorted(hidden), [("A", "x"), ("A", "y"), ("B", "x"), ("B", "y")])

    def test_segment_minutes(self):
        self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.8)
        self.assertIsNone(core.segment_minutes(2.4, None))


if __name__ == "__main__":
    unittest.main()
```

Сохраним файл. Разберём, откуда взялся каждый ожидаемый ответ. Тест хорош, только если ответ в нём посчитан независимо от функции — вручную, по правилу.

**Начало файла.** Тесты лежат в папке `tests`, а ядро — на уровень выше, в папке инструмента. `Path(__file__).resolve().parents[1]` — это папка инструмента. `sys.path.insert(0, …)` ставит её первой в список, где Python ищет модули, поэтому `import linereach_core` находит ядро. Файл интервалов читается один раз и нужен нескольким тестам.

**`test_bands_file`.** В файле интервалов пять строк. Первый интервал начинается с 0 м. У последнего нет верхней границы.

**`test_band_boundaries`.** Расстояния выбраны у самых границ: 10,0 — ровно на границе первого и второго, 24,9 — чуть меньше 25, 25,0 — ровно на ней, 99,99 — чуть меньше 100, 100,0 — ровно на ней. По правилу нижняя граница входит в интервал, верхняя нет: 10,0 → 2, 25,0 → 3, 100,0 → 5. Ошибки чаще всего живут именно на границах.

**`test_negative_distance_has_no_band`.** Отрицательного расстояния не бывает; функция отвечает `None`, а не придумывает интервал.

**`test_count_by_band`.** Два здания в первом интервале, одно во втором, одно без интервала: `{1: 2, 2: 1, None: 1}`.

**`test_two_circuits_take_the_highest`.** Тег OpenStreetMap `"30000;12000"` — две цепи на одной линии, 30 и 12 кВ. По правилу берём большее: 30 кВ.

**`test_tag_that_is_not_a_number`.** Тег `"30 kV"` — не число вольт. Функция должна остановиться с понятной ошибкой, а не вернуть что-то странное.

**`test_voltage_classes`.** Классы BTN: ниже 100 кВ — `"01"`, от 100 до 150 — `"02"`, 220 — `"03"`, 400 — `"04"`. А 300 кВ не подходит ни к одному классу: `None`.

**`test_one_small_cell_in_a_two_by_two_table`.** Таблица 2 × 2: строки A и B, столбцы x и y, в каждой клетке число зданий и жилищ. В клетке A–x три здания, меньше пяти: её скрываем. Теперь в строке A одна скрытая клетка, и её число можно найти вычитанием из итога строки. Поэтому скрываем ещё одну клетку строки A, с наименьшим числом зданий: A–y. В столбце x теперь одна скрытая клетка, A–x, — скрываем B–x. В столбце y одна скрытая, A–y, — скрываем B–y. Скрыты все четыре. Так и бывает: в маленькой таблице одна малая клетка тянет за собой все. `sorted` нужен, потому что функция может вернуть клетки в другом порядке, а важен только их набор.

**`test_segment_minutes`.** 2,4 км со скоростью 80 км/ч: 2,4 / 80 × 60 = 1,8 минуты. Без скорости — `None`.

**Последние две строки.** `if __name__ == "__main__":` — «если этот файл запустили сам по себе, а не загрузили из другого». Тогда `unittest.main()` запускает тесты. Мы будем запускать иначе, командой для всей папки, но эти строки позволяют запустить и один файл.

**Коротко:** тест — вызов функции и ответ, посчитанный вручную; `unittest.TestCase` собирает тесты в класс, `self.assert…` сравнивает.

## Кирпичик 3. Запуск в терминале

Тесты запускают в терминале — в том же окне VS Code для команд текстом, где мы работаем с git. Откроем его: **View → Terminal**. Он уже стоит в папке, открытой в VS Code, — в папке инструмента `linereach`.

Тесты запускаем тем Python, который внутри QGIS: тогда версия Python та же, что у инструмента в QGIS. На macOS он лежит внутри программы QGIS. У нас это `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`; если ваш QGIS называется иначе, путь будет другим. Сначала спросим его версию:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" --version
```

```
Python 3.12.11
```

Путь — в кавычках: так терминал не путается, если в пути есть пробелы. Теперь тесты:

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
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.001s

OK
```

```{figure} ../images/ch07-01-tests-ok.png
:alt: Панель внизу окна VS Code с открытой вкладкой Terminal (рядом вкладки Problems, Output, Debug Console, Ports): команда с версией Python и ответ `Python 3.12.11`, команда запуска тестов, девять строк с `ok`, итог `Ran 9 tests in 0.001s` и `OK`
:width: 80%

Панель внизу окна VS Code с открытой вкладкой Terminal (рядом вкладки Problems, Output, Debug Console, Ports): команда с версией Python и ответ `Python 3.12.11`, команда запуска тестов, девять строк с `ok`, итог `Ran 9 tests in 0.001s` и `OK`.
```

Части команды:

| Часть | Что значит |
|---|---|
| `-m unittest` | запустить модуль `unittest` как программу |
| `discover` | найти тесты самому: все файлы `test*.py` и в них все функции `test_…` |
| `-s tests` | искать в папке `tests` |
| `-v` | подробно: по строке на каждый тест |

Девять тестов, у каждого `ok`, в конце `OK`. Время у вас может быть другим: тысячные доли секунды. На Windows и Linux тесты запускаются тем Python, с которым установлен QGIS; на нашем компьютере это не проверено.

**Коротко:** одна команда в терминале запускает все тесты; `OK` — все прошли.

## Кирпичик 4. Тест, который не прошёл

Посмотрим, как выглядит неудача — нарочно. Допустим, кто-то решил, что здание ровно на границе 10 м относится к первому интервалу. Поменяем в `test_band_boundaries` ожидаемый ответ: вторую цифру в `expected` с `2` на `1`:

```python
        expected = [1, 1, 2, 3, 4, 5, 5]         # a band includes its lower boundary only
```

Сохраним и запустим ту же команду:

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... FAIL
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

======================================================================
FAIL: test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/<name>/linereach/tests/test_core.py", line 27, in test_band_boundaries
    self.assertEqual([core.band_for_distance(d, bands) for d in distances], expected)
AssertionError: Lists differ: [1, 2, 2, 3, 4, 5, 5] != [1, 1, 2, 3, 4, 5, 5]

First differing element 1:
2
1

- [1, 2, 2, 3, 4, 5, 5]
?        ---

+ [1, 1, 2, 3, 4, 5, 5]
?     +++


----------------------------------------------------------------------
Ran 9 tests in 0.001s

FAILED (failures=1)
```

Читаем сверху вниз:

1. У теста `test_band_boundaries` — `FAIL`, остальные восемь прошли.
2. `File "…/tests/test_core.py", line 27` — где именно: файл и строка.
3. `AssertionError: Lists differ` — списки разные: слева то, что ответила функция, `[1, 2, 2, …]`, справа то, что мы ждали, `[1, 1, 2, …]`.
4. `First differing element 1` — первое расхождение в элементе номер 1 (счёт с нуля), то есть во втором: функция ответила `2`, мы ждали `1`.
5. Внизу `FAILED (failures=1)` — один тест не прошёл.

Здесь ошибся тест, а не ядро: правило интервалов записано в файле интервалов и в задании, нижняя граница входит в интервал. Вернём `2` на место, сохраним и запустим ещё раз — снова `OK`.

Бывает и наоборот: кто-то поправит ядро, и тест, который раньше проходил, начнёт падать. Тогда тест поймал ошибку раньше, чем она попала в результаты. Ради этого тесты и пишут.

**Коротко:** `FAIL` показывает тест, строку, полученный и ожидаемый ответ; разбираемся, кто прав, — правило решает.

## Проверяем результат вторым способом

Тесты прошли — это первая проверка. Вторая — прежние скрипты: в QGIS мы загрузили ядро через указатель и получили `(True, 2)`. Указатель работает, и интервал по-прежнему считается по правилу.

Дополним описание инструмента. В `README.md` в конец таблицы файлов, после строки `CHANGELOG.md`, добавим две строки:

```
| `linereach_core.py` | the core: rules and calculations that need no map |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

Сохраним и запишем сделанное в историю — рабочий круг git в том же терминале. Сначала `git status` и `git diff`, потом:

```
git add linereach_core.py tests/test_core.py README.md
git commit -m "Core in the tool folder with its first tests"
git push
```

В историю идут три файла папки инструмента. Указатель лежит в рабочей папке `linereach_lena`, а она в репозиторий не входит.

## Это интересно

Тесты, которые проверяют маленькие куски кода по отдельности, называют **модульными** (unit tests). Модуль `unittest` пришёл в Python в версии 2.1, в апреле 2001 года, под именем PyUnit; его написал Стив Пёрселл [2]. Сделан он по образцу JUnit — библиотеки тестов для языка Java, а JUnit, в свою очередь, повторяет библиотеку тестов, которую Кент Бек написал для языка Smalltalk [2]. Отсюда и вид наших тестов: классы тестов и проверки `assert…` устроены по образцу JUnit [1].

## Секреты программиста

**Ответ в тесте — посчитанный вручную.** Если ожидаемый ответ получить той же функцией, тест проверит только то, что функция совпадает сама с собой. Ответ должен прийти из правила: из файла настроек, из задания, из пересчёта на бумаге.

**Границы — главное место для тестов.** 10,0 и 25,0 метров ловят ошибку «меньше» вместо «меньше или равно». В середине интервала такая ошибка не видна.

**Один источник правды.** Две копии ядра однажды разойдутся. Указатель оставляет копию одну, а старые скрипты продолжают работать.

**Тест, который не может упасть, ничего не проверяет.** Поэтому мы нарочно сломали ожидание и посмотрели, что тест действительно падает.

## Новые термины

| Термин | Что значит |
|---|---|
| тест | вызов функции и ответ, посчитанный заранее; компьютер сравнивает сам |
| модуль `unittest` | стандартный модуль Python для тестов |
| класс тестов, `unittest.TestCase` | группа тестов под одним именем; тесты — функции `test_…` |
| `self.assertEqual`, `assertIsNone`, `assertAlmostEqual`, `assertRaises` | проверки: равно, это `None`, почти равно, остановилось с ошибкой |
| `python -m unittest discover -s tests -v` | найти и запустить все тесты в папке `tests`, подробно |
| указатель на ядро | файл в папке скриптов, который читает ядро из папки инструмента |
| `exec(текст)` | выполнить текст как код Python |

## Возможные ошибки

**`ModuleNotFoundError: No module named 'linereach_core'`** в терминале — тесты не нашли ядро: файл `linereach_core.py` не скопирован в папку инструмента `linereach` или назван иначе. Папку инструмента файл тестов ставит в список поиска сам, поэтому дело в файле ядра: он должен лежать рядом с `README.md`.

**`ImportError: Start directory is not importable: 'tests'`** в терминале — команда запущена не из папки инструмента, и папки `tests` рядом нет. В VS Code должна быть открыта папка `linereach`; проверить, где стоит терминал, можно командой `pwd`.

**`FileNotFoundError: … linereach/linereach_core.py`** в QGIS — указатель не нашёл ядро: файл не скопирован в папку инструмента или папка инструмента лежит не рядом с `linereach_lena`.

**`zsh: no such file or directory: /Applications/QGIS…`** — у QGIS на этом компьютере другое имя программы. Смотрим в Finder имя в папке **Applications** и поправляем путь.

**`Ran 0 tests`** — тесты не найдены: файл называется не `test….py`, функции не начинаются с `test_` или файл лежит не в папке `tests`.

## Проверьте на своих данных

**Свои настройки — свои тесты.** Если у вас другие интервалы в `distance_bands.csv`, тест `test_band_boundaries` упадёт: в нём границы 10, 25 и 100 м. Это правильно: тест говорит, что правило изменилось. Поправьте в тесте расстояния у ваших границ и ожидаемые интервалы.

**Свои случаи.** Нашли в данных необычный тег напряжения, например `"20000;20000"` или `"110000"`? Добавьте проверку для него в тест `test_two_circuits_take_the_highest` — там проверяется `parse_voltage`, функция, которая читает тег, — или напишите новый тест с ответом, посчитанным вручную.

## Три вопроса

1. Почему ожидаемый ответ в тесте нельзя получить той же функцией, которую проверяем?

:::{dropdown} Ответ
Тогда тест сравнит функцию саму с собой и пройдёт всегда, даже если функция ошибается. Ожидаемый ответ должен прийти из правила: из настроек, из задания, из подсчёта вручную.
:::

2. Зачем в папке скриптов указатель, если ядро уже в папке инструмента?

:::{dropdown} Ответ
Прежние скрипты пишут `import linereach_core` и ищут модуль в своей папке. Указатель с тем же именем читает ядро из папки инструмента. Так скрипты работают, а ядро остаётся в одном экземпляре.
:::

3. Почему для 1,8 минуты мы взяли `assertAlmostEqual`, а не `assertEqual`?

:::{dropdown} Ответ
Дробные числа хранятся в компьютере с крошечной погрешностью: 2,4 / 80 × 60 в Python даёт 1,7999999999999998. `assertAlmostEqual` сравнивает с точностью до семи знаков после запятой и такую погрешность прощает.
:::

## Три задания

1. Какой ответ даст `band_for_distance` для 50,0 м? Сначала по правилу, потом командой: допишите расстояние в тест `test_band_boundaries`.

:::{dropdown} Ответ
По правилу нижняя граница входит в интервал: 50,0 м — начало четвёртого интервала, ответ 4. Добавим в списки `distances` и `expected` пару `50.0` и `4`. Две строки теста станут такими:

```python
        distances = [4.2, 10.0, 24.9, 25.0, 50.0, 99.99, 100.0, 250.0]
        expected = [1, 2, 2, 3, 4, 4, 5, 5]      # a band includes its lower boundary only
```

Сохраним файл и запустим тесты той же командой. Ответ кончается так:

```
Ran 9 tests in 0.001s

OK
```

Тестов по-прежнему девять, и все прошли: функция ответила 4.
:::

2. В каком месте ядра записано, что нижняя граница входит в интервал, а верхняя нет?

:::{dropdown} Ответ
В методе `contains` класса `DistanceBand`: `self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)`. Слева `<=`, справа `<`. Проверим в консоли QGIS на втором интервале, от 10 до 25 м:

```python
band = core.DistanceBand(2, 10.0, 25.0, "very close")
```

```python
band.contains(10.0), band.contains(25.0)
```

```
(True, False)
```

10 м входит в интервал, 25 м — уже нет.
:::

3. Какой класс напряжения у тега `"132000"`? Посчитайте сами, потом проверьте в консоли QGIS или в тесте.

:::{dropdown} Ответ
132 кВ — от 100 до 150 кВ, класс `"02"`. В консоли QGIS, где ядро уже загружено под именем `core`:

```python
core.voltage_class(core.parse_voltage("132000"))
```

```
'02'
```

Функция `parse_voltage` прочитала тег и отдала 132 кВ, а `voltage_class` нашла класс. В тесте `test_voltage_classes` это второй случай: 132 → `"02"`.
:::

## Источники

1. Python 3.12, модуль `unittest`: классы тестов, проверки `assert…`, запуск `python -m unittest discover`; образцом модуля был JUnit. <https://docs.python.org/3.12/library/unittest.html>
2. What's New in Python 2.1 (A. M. Kuchling): PyUnit добавлен в стандартную библиотеку, автор Steve Purcell; создан по образцу JUnit, а тот — по библиотеке тестов Кента Бека для Smalltalk; Python 2.1 вышел 17 апреля 2001 года. <https://docs.python.org/3/whatsnew/2.1.html>
3. LineReach, задание `docs/SPEC.md`, раздел 8: два слоя кода, ядро без QGIS; допущения `docs/ASSUMPTIONS.md`, A1. <https://github.com/ElviraGD-lab/linereach>
4. Ответы получены у нас 23.12.2026: тесты — Python 3.12.11 из QGIS 4.4.0 (macOS) в терминале VS Code; проверка указателя — в консоли QGIS 4.4.0. Ответы трёх заданий и ячейки `2.4 / 80 * 60` получены 27.12.2026 теми же функциями ядра и теми же тестами; от версии Python они не зависят.
