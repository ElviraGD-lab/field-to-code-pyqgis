---
title: "Числа пролога своим кодом"
---

## Где мы остановились

У нас две папки, они лежат рядом:

```text
<home>/
├── linereach/                      <- tool folder
│   ├── CHECKS.md
│   ├── config/
│   │   ├── distance_bands.csv
│   │   └── road_speeds.csv
│   └── docs/
└── linereach_lena/                 <- workspace
    ├── linereach_lena.qgz
    ├── data/                       <- empty for now
    ├── output/
    └── scripts/
        ├── 02_02_project.py
        ├── linereach_core.py
        └── check_core.py
```

Сегодня нам нужны такие файлы. Двух последних ещё нет, их мы заведём в этом уроке:

| Файл или папка | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena` | **рабочая папка** | проект QGIS, данные и пробы для Lena |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке |
| `scripts/linereach_core.py` | **ядро** | модуль с настройками и функциями LineReach; среди функций `to_number`, которая читает число из ячейки или останавливается с адресом |
| `data/sepa_112_trees_powerlines_2012_2026.csv` | **таблица 112** | новый файл: вызовы службы 112 Asturias |
| `scripts/03_09_prologue_numbers.py` | **скрипт пролога** | новый файл: разовый скрипт этого урока |

## Что мы хотим узнать

Пролог книги начинается с числа: в таблице службы 112 Asturias с 15 июня 2012 года по 19 ноября 2026 года 35 461 запись о происшествиях, где были замешаны деревья и линии, во всех 78 муниципалитетах региона. Это число мы взяли из ответа службы. Сегодня пересчитаем его сами, из её же таблицы, и заодно узнаем, сколько таких записей в нашем муниципалитете, Lena.

Зачем считать то, что служба уже посчитала? Это та же проверка, что всегда: число, на котором стоит книга, должно сходиться вторым способом. Кроме того, таблица 112 — первый настоящий большой файл в книге: 32 847 строк, а не шесть, как в файле интервалов. На нём видно, что бывает с данными, которые готовил не ты.

Код урока не входит в инструмент: LineReach таблицу 112 не читает. Поэтому это разовый скрипт, и по правилу рабочей папки у него в начале имени номер урока: `03_09_prologue_numbers.py`. Ядро он подключает так же, как скрипт проверки, чтобы взять из него `to_number`.

Проверка урока: скрипт пролога печатает 35 461 запись о происшествиях в 78 муниципалитетах, с 2012-06-15 по 2026-11-19. Суммы по типам и по муниципалитетам сходятся с итогом.

## Подготовка: берём таблицу 112

Таблицу прислала служба 112 Asturias (SEPA) по запросу о доступе к информации. Служба разрешила использовать её повторно с двумя условиями: в каждой работе на этих данных стоит подпись «Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.», и смысл данных не искажается [1]. Неизменённую копию файла мы положили в репозиторий этой книги, в папку `data`, рядом с описанием, как её читать [1]. Так книга не зависит ни от какого другого сайта: всё, что нужно её урокам, лежит в её собственном репозитории.

1. Откроем в браузере страницу файла: <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/sepa_112_trees_powerlines_2012_2026.csv>
2. Справа над таблицей нажмём кнопку **Download raw file** (значок со стрелкой вниз). Если кнопку не видно, откроем прямой адрес <https://raw.githubusercontent.com/ElviraGD-lab/field-to-code-pyqgis/main/data/sepa_112_trees_powerlines_2012_2026.csv> и сохраним страницу: **File → Save As…**, формат «Page Source» или «Raw». Расширение имени должно остаться `.csv`.
3. Перенесём скачанный файл из папки загрузок в папку `data` рабочей папки. Имя не меняем: `sepa_112_trees_powerlines_2012_2026.csv`.

Этот файл мы называем **таблицей 112** до конца книги. Он лежит в `data`, потому что это скачанные данные: их мы только читаем и никогда не правим. В папку инструмента он не идёт: присланные данные туда не кладут никогда.

Откроем таблицу 112 в VS Code и посмотрим на первые строки:

```
Fecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias
15/06/2012;Villayón;ONETA;Caída de árbol;1
15/06/2012;Villayón;ONETA;Árbol o rama sobre vía o vehículo;1
02/07/2012;Lena;;Caída de árbol;1
```

Пять граф: дата, муниципалитет (concejo), населённый пункт (localidad, бывает пустым), тип происшествия и число происшествий. Уже здесь видно три отличия от файла интервалов: графы разделены **точкой с запятой**, даты записаны как **день/месяц/год**, и в одной строке может быть **больше одного** происшествия.

Прежде чем считать, скажем честно, что это за числа. Это вызовы, которые обработала служба, а не проверенный ущерб. Одно происшествие может попасть в таблицу под несколькими типами, например как дерево на дороге и как дерево на проводах. Поэтому различных происшествий от 25 908 до 35 461, и точнее по таблице не сказать [1]. Тип «Falta de suministro eléctrico» — только звонки в 112, а не все отключения света.

## Картина урока: приёмка чужого журнала

Файл интервалов мы писали сами и знали каждую его запятую. Таблицу 112 вела другая служба, со своими привычками. Это как полевой журнал из другой партии: сначала разбираемся, как в нём записано, а потом уже считаем.

```text
 sepa_112_...csv               how is it written?            count
 (someone else's book)   -->   - which separator?      -->   - total
                               - anything before the         - by municipality
                                 first column name?          - only Lena
                               - how are dates written?      - first and last date
```

| Вопрос к чужому журналу | Что мы найдём в таблице 112 | Что делаем в Python |
|---|---|---|
| чем разделены графы? | `;`, а не `,` | `csv.DictReader(f, delimiter=";")` |
| нет ли чего-то невидимого в начале? | метка BOM перед первым словом | `encoding="utf-8-sig"` |
| записи — числа? | текст, как всегда в CSV | `core.to_number`, потом `int` |
| как записаны даты? | день/месяц/год | переставляем в год-месяц-день |

Кирпичики набираем в консоли. Откроем проект QGIS `linereach_lena.qgz`, затем **Plugins → Python Console**.

## Кирпичик 1. Адрес таблицы и разделитель

Адрес таблицы 112 собираем от проекта QGIS: она лежит в рабочей папке, в `data`.

```python
project_folder = Path(QgsProject.instance().homePath())
```

```python
calls_file = project_folder / 'data' / 'sepa_112_trees_powerlines_2012_2026.csv'
```

```python
calls_file.exists()
```

```
True
```

Если пришло `False`, значит, файла по этому адресу нет. Проверим в Finder на macOS, в Проводнике на Windows или в файловом менеджере на Linux, что он лежит в `linereach_lena/data` и называется ровно так, без `.txt` в конце.

Прочитаем заголовок так же, как читали файл интервалов. Сначала подключаем модуль `csv`, отдельной командой:

```python
import csv
```

Блок `with` — две строки: после первой, с двоеточием, консоль покажет `...`, вторую набираем со сдвигом в четыре пробела, а потом нажимаем **Enter** ещё раз, на пустой строке.

```python
with open(calls_file, encoding='utf-8', newline='') as f:
    names = csv.DictReader(f).fieldnames

```

`fieldnames` — названия граф, которые `DictReader` взял из первой строки.

```python
names
```

```
['\ufeffFecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias']
```

```python
len(names)
```

```
1
```

Одна графа вместо пяти. `DictReader` по умолчанию режет строку по запятой, а запятых здесь нет, поэтому вся строка стала одним длинным названием. Так сохраняет CSV испанский Excel: в Испании запятая — десятичный знак, и разделителем становится точка с запятой. Разделитель указывают аргументом с именем `delimiter` [2]:

```python
with open(calls_file, encoding='utf-8', newline='') as f:
    names = csv.DictReader(f, delimiter=';').fieldnames

```

```python
names
```

```
['\ufeffFecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias']
```

Пять граф. Но у первой в начале стоит что-то лишнее: `\ufeff`.

## Кирпичик 2. Невидимый знак в начале файла

Посмотрим на первое название внимательно:

```python
names[0]
```

```
'\ufeffFecha'
```

```python
len(names[0])
```

```
6
```

```python
names[0] == 'Fecha'
```

```
False
```

В слове `Fecha` пять букв, а Python насчитал шесть. Шестая — невидимый знак в самом начале файла, BOM (byte order mark, «метка порядка байтов»). Его ставят некоторые программы, например Excel и Notepad на Windows, когда сохраняют файл в UTF-8: так они помечают, что файл в этой кодировке. VS Code его не показывает, а Python при чтении в `utf-8` честно отдаёт его как отдельный знак. Знак этот невидимый, поэтому в выводе Python пишет вместо него его код: `\ufeff`.

Чем это опасно: графа называется не `'Fecha'`, а `'\ufeffFecha'`. Строка `row['Fecha']` упадёт с `KeyError`, хотя глазами мы видим ровно «Fecha». Для таких файлов в Python есть кодировка `utf-8-sig`: это тот же UTF-8, только метку в начале она убирает [3]. Читаем всю таблицу, теперь как надо:

```python
with open(calls_file, encoding='utf-8-sig', newline='') as f:
    reader = csv.DictReader(f, delimiter=';')
    rows = list(reader)

```

```python
reader.fieldnames
```

```
['Fecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias']
```

```python
len(rows)
```

```
32847
```

32 847 строк, как сказано в описании файла [1]. Посмотрим на первую строку и на третью, строку Lena:

```python
rows[0]
```

```
{'Fecha': '15/06/2012', 'Concejo': 'Villayón', 'Localidad': 'ONETA', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
```

```python
rows[2]
```

```
{'Fecha': '02/07/2012', 'Concejo': 'Lena', 'Localidad': '', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
```

Названия граф испанские, с ударениями. Набирать их надо точно, буква в букву:

```python
rows[0]['Numero de incidencias']
```

```
KeyError: 'Numero de incidencias'
```

Здесь не хватает ударения в `Número`. Ключ с ударением и без — разные ключи. Эта ошибка нарочная: в консоли после неё можно набирать дальше.

## Кирпичик 3. Сумма графы и отбор строк

Числа в таблице — текст, как в любом CSV. Сначала посмотрим, сколько происшествий бывает в одной строке:

```python
max([int(row['Número de incidencias']) for row in rows])
```

```
19
```

В одной строке до 19 записей о происшествиях: строка — это день, место и тип, а не одна запись. Поэтому число строк и число записей — разные вещи. Итог — сумма графы:

```python
sum([int(row['Número de incidencias']) for row in rows])
```

```
35461
```

Это число из пролога.

Теперь отберём строки Lena. Это списковое выражение с условием: в новый список идут только строки, где муниципалитет равен `'Lena'`.

```python
lena_rows = [row for row in rows if row['Concejo'] == 'Lena']
```

```python
len(lena_rows)
```

```
584
```

```python
sum([int(row['Número de incidencias']) for row in lena_rows])
```

```
617
```

В Lena 617 записей о происшествиях в 584 строках. Сравнение текстов строгое:

```python
'Lena' == 'lena'
```

```
False
```

Отбор по `'lena'` с маленькой буквы молча даст пустой список, без ошибки. Поэтому название пишем так, как оно стоит в таблице, а результат отбора всегда проверяем числом строк.

Сколько всего муниципалитетов? Это счётчик-словарь: против каждого муниципалитета копим его происшествия, а число ключей и есть число муниципалитетов. Сначала заводим пустой словарь, потом, отдельной командой, набираем цикл. Цикл в консоли — блок: вторая строка со сдвигом, а после неё нажимаем **Enter** ещё раз, на пустой строке.

```python
counts = {}
```

```python
for row in rows:
    counts[row['Concejo']] = counts.get(row['Concejo'], 0) + int(row['Número de incidencias'])

```

```python
len(counts)
```

```
78
```

```python
counts['Lena'], counts['Gijón']
```

```
(617, 2593)
```

78 муниципалитетов, как в прологе.

## Кирпичик 4. Даты как текст

Осталось проверить период: с какой даты по какую. Даты в таблице — текст вида день/месяц/год. Попробуем найти самую раннюю и самую позднюю из трёх дат через `min` и `max`:

```python
min(['15/06/2012', '01/01/2026', '31/12/2012'])
```

```
'01/01/2026'
```

```python
max(['15/06/2012', '01/01/2026', '31/12/2012'])
```

```
'31/12/2012'
```

Оба ответа неверны: самая ранняя дата — 15/06/2012, самая поздняя — 01/01/2026. Тексты Python сравнивает по знакам слева направо, как слова в словаре [4]. Первый знак у `'01/01/2026'` — ноль, у `'15/06/2012'` — единица, ноль меньше, и на этом сравнение кончено:

```python
'01/01/2026' < '15/06/2012'
```

```
True
```

Получается, что при записи день/месяц/год текст сравнивается по дню, а год стоит в самом конце и почти ничего не решает. Если же переставить части в порядок год-месяц-день, первым будет сравниваться год, потом месяц, потом день. Это и есть правильный порядок дат, поэтому даты в таком виде можно сравнивать как тексты [5]. Месяц и день при этом должны быть записаны двумя цифрами, `06`, а не `6`. В таблице 112 так и есть.

Разрежем дату по `/` и разложим три куска по трём именам сразу. Это та же раскладка, что в цикле `for band, count in ...`, только в простом присваивании [6]:

```python
day, month, year = '15/06/2012'.split('/')
```

```python
day, month, year
```

```
('15', '06', '2012')
```

```python
f'{year}-{month}-{day}'
```

```
'2012-06-15'
```

```python
min(['2012-06-15', '2026-01-01', '2012-12-31'])
```

```
'2012-06-15'
```

Теперь верно. Если кусков не столько, сколько имён, Python не угадывает, а останавливается:

```python
day, month = '15/06/2012'.split('/')
```

```
ValueError: too many values to unpack (expected 2)
```

Это нам на руку: дата в другом виде не пройдёт молча.

## В файл: скрипт пролога

Создадим новый файл: в редакторе консоли (кнопка **Show Editor** на панели Python Console) нажмём **New Editor**, а потом сразу **Save As…** и сохраним его в папку `scripts` рабочей папки под именем `03_09_prologue_numbers.py`. Это разовый скрипт урока, поэтому в начале имени номер урока. Дальше мы называем этот файл **скриптом пролога**.

Ядро не меняется: функция `to_number` в нём уже есть.

Скрипт пролога по шагам:

1. **Шапка**: что делает скрипт, как его запускать и откуда данные, с подписью источника.
2. **Подключения**: `csv`, `importlib`, `Path` и ядро, как в скрипте проверки. Скрипт пролога лежит в той же папке `scripts`, что и ядро, поэтому при **Run Script** ядро находится само.
3. **Take the data**: адрес таблицы 112, список граф, которые мы ждём, и муниципалитет. Чтение с `delimiter=";"` и `utf-8-sig`, а перед чтением строк — приёмка заголовка, как в `read_bands`: если графы не те, останавливаемся с адресом.
4. **Check the input**: число строк и первая строка — глазами видно, что таблица прочиталась.
5. **Calculate**: один проход по строкам. В нём каждое число читается через `core.to_number`, и пустая ячейка или число меньше единицы останавливают расчёт с адресом. Дальше в том же проходе: итог, счётчик по муниципалитетам, счётчик по типам по всей Asturias и отдельно для нашего муниципалитета, дата в виде год-месяц-день.
6. **Check the result**: итог, число муниципалитетов, период, Lena, таблица по типам, обе суммы для сверки и подпись источника.

Скрипт пролога целиком:

```python
# Recount the numbers of the prologue from the 112 table of Asturias.
# Run it from the Python Console editor (Run Script) after saving it,
# with the project linereach_lena.qgz open.
# Source: Servicio de Emergencias del Principado de Asturias (SEPA) - 112 Asturias,
# extraction of 19/11/2026. Calls handled by 112, not verified damage.

import csv
import importlib
from pathlib import Path

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
project_folder = Path(QgsProject.instance().homePath())          # .../linereach_lena
calls_file = project_folder / "data" / "sepa_112_trees_powerlines_2012_2026.csv"
columns = ["Fecha", "Concejo", "Localidad", "Tipo de incidencia", "Número de incidencias"]
municipality = "Lena"

with open(calls_file, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f, delimiter=";")
    if reader.fieldnames != columns:
        raise ValueError(f"{calls_file.name}: the columns must be {columns}, found {reader.fieldnames}")
    rows = list(reader)

# Check the input
print(f"{calls_file.name}: {len(rows)} rows")
print(f"first row: {rows[0]}")

# Calculate
total = 0                       # all incidents
by_municipality = {}            # municipality -> incidents
by_type = {}                    # type -> incidents in Asturias
local_by_type = {}              # type -> incidents in our municipality
local_rows = 0                  # rows of our municipality
dates = []                      # dates as year-month-day
for line_number, row in enumerate(rows, start=2):
    where = f"{calls_file.name}, line {line_number}"
    count = core.to_number(row["Número de incidencias"], where)
    if count is None or count < 1:
        raise ValueError(f"{where}: the number of incidents must be 1 or more")
    count = int(count)

    total = total + count
    name = row["Concejo"]
    by_municipality[name] = by_municipality.get(name, 0) + count
    incident_type = row["Tipo de incidencia"]
    by_type[incident_type] = by_type.get(incident_type, 0) + count
    if name == municipality:
        local_rows = local_rows + 1
        local_by_type[incident_type] = local_by_type.get(incident_type, 0) + count

    day, month, year = row["Fecha"].split("/")
    dates.append(f"{year}-{month}-{day}")

# Check the result
print(f"{total} incidents in {len(by_municipality)} municipalities, from {min(dates)} to {max(dates)}")
print(f"{municipality}: {by_municipality.get(municipality, 0)} incidents in {local_rows} rows")
for incident_type in by_type:
    print(f"  {incident_type}: {by_type[incident_type]} in Asturias, {local_by_type.get(incident_type, 0)} in {municipality}")
print(f"sum of the types: {sum(by_type.values())} in Asturias, {sum(local_by_type.values())} in {municipality}")
print(f"sum of the municipalities: {sum(by_municipality.values())}")
print("Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.")
```

Строки, которые читаются не сразу:

| Строка | Что делает |
|---|---|
| `enumerate(rows, start=2)` | номер строки файла для пометки: первая строка файла — заголовок |
| `count = core.to_number(...)` | функция ядра: пробелы по краям убраны, пустая ячейка → `None`, не число → остановка с адресом |
| `if count is None or count < 1:` | число происшествий в строке не может быть пустым или меньше единицы; `is None` стоит первым, иначе сравнение `None < 1` дало бы ошибку |
| `count = int(count)` | `to_number` отдаёт дробное `1.0`, а происшествия — целые: `1` |
| `municipality = "Lena"` | муниципалитет — одно имя в «Take the data»; чтобы посчитать другой, меняем только эту строку |
| `dates.append(f"{year}-{month}-{day}")` | каждую дату кладём в список уже в виде год-месяц-день, чтобы `min` и `max` считали правильно |
| `for incident_type in by_type:` | цикл по словарю идёт по его ключам в том порядке, в каком их записали: типы печатаются в том порядке, в каком впервые встретились в таблице 112 |

Сохраним скрипт пролога, убедимся, что проект QGIS открыт, и нажмём **Run Script**:

```
sepa_112_trees_powerlines_2012_2026.csv: 32847 rows
first row: {'Fecha': '15/06/2012', 'Concejo': 'Villayón', 'Localidad': 'ONETA', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
35461 incidents in 78 municipalities, from 2012-06-15 to 2026-11-19
Lena: 617 incidents in 584 rows
  Caída de árbol: 12001 in Asturias, 195 in Lena
  Árbol o rama sobre vía o vehículo: 16910 in Asturias, 330 in Lena
  Falta de suministro eléctrico: 1513 in Asturias, 27 in Lena
  Caída de tendido eléctrico o poste: 4539 in Asturias, 55 in Lena
  Árbol o rama sobre tendido eléctrico: 498 in Asturias, 10 in Lena
sum of the types: 35461 in Asturias, 617 in Lena
sum of the municipalities: 35461
Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
```

## Проверяем результат вторым способом

**Против официального числа.** Служба 112 в ответе на наш запрос назвала 35 461 запись о происшествиях в 78 муниципалитетах за 15.06.2012–19.11.2026 [1]. Скрипт пролога дал те же 35 461, те же 78 и тот же период. Число пролога сошлось с данными.

**Одно предупреждение.** Ряд неоднороден по годам. Посчитаем записи по годам в консоли: после **Run Script** в ней остался список `rows`. Год — третий кусок даты, `row['Fecha'].split('/')[2]`. Сначала пустой словарь, потом цикл; после последней строки цикла нажимаем **Enter** ещё раз, на пустой строке.

```python
by_year = {}
```

```python
for row in rows:
    year = row['Fecha'].split('/')[2]
    by_year[year] = by_year.get(year, 0) + int(row['Número de incidencias'])

```

```python
by_year
```

```
{'2012': 39, '2013': 940, '2014': 1688, '2015': 1586, '2016': 1490, '2017': 2170, '2018': 2705, '2019': 3373, '2020': 2463, '2021': 2327, '2022': 2081, '2023': 3956, '2024': 3385, '2025': 3210, '2026': 4048}
```

За 2012 год (с 15 июня) в таблице 39 записей, за 2013-й — 940, а дальше от 1 490 до 4 048 в год. Похоже, в первые годы менялся способ записи. Поэтому рост по годам нельзя читать как рост падений деревьев, а сравнивать годы стоит начиная с 2014-го.

**Суммы сходятся.** Каждая запись таблицы — одно происшествие, учтённое под одним типом, — стоит ровно в одной строке и в одном муниципалитете. Поэтому и сумма по типам, и сумма по муниципалитетам обязаны дать один итог. Обе дали 35 461 запись. Различных происшествий столько же или меньше: одно происшествие могло попасть под два типа, поэтому их от 25 908 до 35 461. В Lena сумма по типам — 195 + 330 + 27 + 55 + 10 = 617. Это то же число, что и отбор строк Lena в кирпичике 3, полученное другим путём.

**Строки — не записи о происшествиях.** В Lena 584 строки и 617 записей. Разница — строки, где в один день, в одном месте и одного типа записей больше одной. Если бы мы считали строки, Lena «потеряла» бы 33 записи.

## Это интересно

В Lena больше всего вызовов типа «дерево или ветка на дороге или машине», 330 из 617. Деревьев на проводах — всего 10. Это не значит, что деревья редко падают на линии. Человек, у которого дерево лежит поперёк дороги, звонит в 112. А о дереве на проводе в лесу, скорее всего, первой узнаёт сама электрическая компания, по пропаже напряжения, и звонки об отключениях, по-видимому, тоже идут в основном к ней. Это наше объяснение, а не данные. Таблица 112 показывает, куда в шторм звали из-за деревьев на дорогах. Сколько линий повредил шторм, она не показывает. Именно поэтому её нельзя пересказывать как «упало 617 деревьев».

## Секреты программиста

**Чужой файл — сначала заголовок.** Прежде чем считать, смотрим `fieldnames`: разделитель, BOM и опечатки в названиях граф видны в первой же строке.

**Приёмка и здесь.** Список граф, которые мы ждём, записан в скрипте, и сверка идёт до расчёта. Если служба пришлёт новую таблицу с переименованной графой, скрипт остановится с адресом, а не посчитает ерунду.

**Отбор проверяем числом.** После каждого отбора строк смотрим `len`. Пустой список из-за маленькой буквы не даёт ошибки.

**Даты — год-месяц-день.** В таком виде даты сравниваются и сортируются как тексты. Любую дату, которую будем сравнивать, сразу переводим в этот вид.

**Подпись источника — в выводе.** Последняя строка скрипта пролога печатает подпись SEPA. Она окажется в любом выводе, который мы скопируем в отчёт.

**Данные — рядом с книгой.** Таблица, на которой стоит урок, лежит в репозитории самой книги, с описанием и контрольной суммой. Если пропадёт любой другой сайт, урок всё равно можно повторить.

## Новые термины

| Термин | Что это простыми словами |
|---|---|
| delimiter (разделитель) | знак между ячейками CSV; задаётся `csv.DictReader(f, delimiter=";")` |
| `fieldnames` | названия граф, которые `DictReader` взял из первой строки |
| BOM (метка порядка байтов) | невидимый знак в начале некоторых файлов UTF-8; в выводе Python — `\ufeff` |
| `utf-8-sig` | кодировка: UTF-8, у которого метка BOM в начале убирается |
| unpacking (раскладка) | `day, month, year = ...`: куски раскладываются по нескольким именам сразу |
| lexicographic order (порядок как в словаре) | тексты сравниваются по знакам слева направо |
| ISO date (дата год-месяц-день) | `2012-06-15`: в таком виде даты сравниваются как тексты |
| received data (присланные данные) | данные, которые служба прислала по запросу; условия их использования записаны в её ответе |

## Возможные ошибки

Все сообщения — из Python 3.12 внутри QGIS 4.4.

**Все графы слиплись в одну** — сообщения нет, но `len(reader.fieldnames)` равно 1, а в скрипте пролога сработает приёмка:

```
ValueError: sepa_112_trees_powerlines_2012_2026.csv: the columns must be ['Fecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias'], found ['Fecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias']
```

Забыт `delimiter=";"`.

**`KeyError: 'Fecha'`**, хотя графа на месте: файл прочитан в `utf-8`, и графа называется `'\ufeffFecha'`. Нужна кодировка `utf-8-sig`.

**`KeyError: 'Numero de incidencias'`**: в названии графы нет ударения. Копируем название из `reader.fieldnames`, а не набираем по памяти.

**Lena: 0 incidents in 0 rows** — сообщения нет. Название муниципалитета написано не так, как в таблице: `"lena"` или `"LENA"` вместо `"Lena"`. Список всех названий даст `list(by_municipality)`.

**`FileNotFoundError`**: таблицы 112 нет в `data` рабочей папки, или при скачивании имя получило `.txt` в конце. Смотрим в Finder (на Windows — в Проводнике, на Linux — в файловом менеджере) и проверяем `calls_file.exists()`.

**`ValueError: too many values to unpack`** или **`not enough values to unpack`** на строке с `split("/")`: дата записана не как день/месяц/год. В таблице 112 таких строк нет. Если ошибка появилась, значит, файл другой.

**`ModuleNotFoundError: No module named 'linereach_core'`**: скрипт пролога сохранён не в `scripts`, рядом с ядром, или запущен несохранённым. Если ядро уже в памяти, несохранённый скрипт остановится с другим сообщением: `spec not found for the module 'linereach_core'`.

## Проверьте на своих данных

Таблица 112 охватывает все 78 муниципалитетов Asturias. Поменяйте в скрипте пролога строку `municipality = "Lena"` на свой муниципалитет, написанный так, как он стоит в таблице, и запустите. Внимание: три названия в таблице записаны иначе, чем в других открытых данных, например «Franco (El)» вместо «El Franco» [1]. Если муниципалитет не в Asturias, у его службы 112 свои данные и свои условия: их нужно запросить и прочитать до первого расчёта.

## Три вопроса

1. Почему в Lena 584 строки, а записей о происшествиях 617?

:::{dropdown} Ответ
Строка таблицы — это день, место и тип, а в графе «Número de incidencias» стоит число таких записей о происшествиях. Где их больше одной, строка одна, а записей несколько. Поэтому итог — сумма графы, а не число строк.
:::

2. Зачем переставлять дату в вид год-месяц-день, если она и так читается?

:::{dropdown} Ответ
Тексты Python сравнивает по знакам слева направо. В записи день/месяц/год первым сравнивается день, и `'01/01/2026'` оказывается «меньше» `'15/06/2012'`. В записи год-месяц-день первым сравнивается год, потом месяц, потом день — это и есть порядок дат. Тогда `min` и `max` дают первую и последнюю дату правильно.
:::

3. Почему в скрипте пролога число читается через `core.to_number`, а не просто через `int`?

:::{dropdown} Ответ
`int` на пустой ячейке или ячейке с буквой остановится с сообщением, в котором нет ни файла, ни строки. `to_number` из ядра убирает пробелы, пустую ячейку честно возвращает как `None`, а не число останавливает с адресом «файл, строка». В таблице из 32 847 строк адрес — единственный способ быстро найти плохую.
:::

## Три задания

1. В прологе рассказано про 28 октября 2018 года: в горах Asturias выпал ранний снег. Сколько вызовов о деревьях и линиях в этот день приняла служба 112 по всей Asturias и сколько в Lena? Запустите скрипт пролога и посчитайте в консоли: после **Run Script** в консоли остаётся его список `rows`.

:::{dropdown} Ответ
```python
sum([int(row['Número de incidencias']) for row in rows if row['Fecha'] == '28/10/2018'])
```

```
259
```

```python
day_rows = [row for row in rows if row['Concejo'] == 'Lena' and row['Fecha'] == '28/10/2018']
```

```python
len(day_rows)
```

```
15
```

```python
sum([int(row['Número de incidencias']) for row in day_rows])
```

```
20
```

За тот день по всей Asturias 259 записей о происшествиях, в Lena — 20 в 15 строках. Дату сравниваем как текст в том виде, в каком она стоит в таблице, `'28/10/2018'`: здесь мы ищем точное совпадение, а не порядок, и перестановка не нужна. Условия в отборе соединены словом `and`: строка идёт в список, только если верны оба.
:::

2. Прочитайте файл интервалов функцией ядра `read_bands` и узнайте, в какой интервал попадает дом ровно на 50 м и дом на 49,99 м.

:::{dropdown} Ответ
После **Run Script** в консоли есть `core` и `project_folder`. Команды набираем по одной.

```python
bands_file = project_folder.parent / 'linereach' / 'config' / 'distance_bands.csv'
```

```python
bands = core.read_bands(bands_file)
```

```python
core.band_for_distance(50.0, bands)
```

```
4
```

```python
core.band_for_distance(49.99, bands)
```

```
3
```

50 м — нижняя граница четвёртого интервала, она входит в него. 49,99 м меньше верхней границы третьего интервала, 50, поэтому это третий.
:::

3. Сколько минут занимает участок дороги `primary` длиной 6 км? Скорость возьмите из словаря скоростей ядра, время посчитайте функцией ядра.

:::{dropdown} Ответ
```python
core.segment_minutes(6, core.road_speeds_kmh['primary'])
```

```
4.5
```

Для `primary` скорость 80 км/ч: 6 / 80 × 60 = 4,5 минуты. Почти всегда это нижняя граница: по настоящей дороге грузовик обычно едет медленнее предела; исключения записаны в допущении A7.
:::

## Источники

1. Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias, ответ на запрос о доступе к информации, 24.11.2026: число происшествий по дню, муниципалитету, населённому пункту и типу, 15.06.2012–19.11.2026. Подпись: «Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.» Неизменённая копия в репозитории книги и описание файла (число строк, разделитель, BOM, как читать числа, расхождения в названиях, контрольная сумма): <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/README.md>
2. Python Software Foundation, «csv — CSV File Reading and Writing»: `DictReader`, `fieldnames`, параметр `delimiter`. <https://docs.python.org/3/library/csv.html>
3. Python Software Foundation, «codecs — Codec registry and base classes», раздел Encodings and Unicode: кодировка `utf-8-sig` и метка BOM. <https://docs.python.org/3/library/codecs.html#encodings-and-unicode>
4. Python Software Foundation, «The Python Language Reference», 6.10.1 Value comparisons: тексты сравниваются по знакам, лексикографически. <https://docs.python.org/3/reference/expressions.html#value-comparisons>
5. Python Software Foundation, «datetime», `date.isoformat`: дата в виде `YYYY-MM-DD` (ISO 8601). <https://docs.python.org/3/library/datetime.html#datetime.date.isoformat>
6. Python Software Foundation, «The Python Tutorial», 5.3 Tuples and Sequences: раскладка (sequence unpacking). <https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences>
