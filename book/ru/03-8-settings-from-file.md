---
title: "Настройки из файла: сначала приёмка, потом расчёт"
---

## Где мы остановились

У нас две папки, они лежат рядом, в одной и той же папке компьютера:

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
    ├── data/
    ├── output/
    └── scripts/
        ├── 02_02_project.py
        ├── linereach_core.py
        └── check_core.py
```

Сегодня нам нужны семь из этих файлов и папок. Чтобы не путаться, у каждого одно имя, и так мы будем называть его до конца книги:

| Файл или папка | Как мы его называем | Что это |
|---|---|---|
| `linereach` | **папка инструмента** | будущий плагин: документы, настройки, проверенный код |
| `linereach_lena` | **рабочая папка** | проект QGIS, данные и пробы для Lena |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке |
| `scripts/linereach_core.py` | **ядро** | модуль: настройки и функции LineReach, сам ничего не печатает |
| `scripts/check_core.py` | **скрипт проверки** | файл, который подключает ядро, считает на проверочных числах и печатает 21 строку, среди них `bands as worked out by hand: True` |
| `config/distance_bands.csv` | **файл интервалов** | файл настроек: границы и подписи пяти интервалов расстояния |
| `config/road_speeds.csv` | **файл скоростей** | файл настроек: скорость для каждого класса дороги |

В ядре сейчас пять функций: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band`, `segment_minutes`. Если в ядре уже есть шестая функция, `is_near`, из задания, её оставляем: сегодня она не мешает.

## Подготовка: файл интервалов на месте?

Весь урок построен на файле интервалов, поэтому сначала проверим, что он есть. Откроем VS Code, в нём **File → Open Folder…** и выберем папку инструмента `linereach`. В панели **Explorer** слева должна быть папка `config`, а в ней `distance_bands.csv`. Щёлкнем по файлу. В нём шесть строк:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

**Если папки `config` или файла нет**, создадим их сейчас. Наведём мышь на имя папки `LINEREACH` вверху панели **Explorer**, нажмём **New Folder…** и назовём папку `config`. Выделим её, нажмём **New File…**, назовём файл `distance_bands.csv`, вставим в него эти шесть строк и сохраним (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux). Строки пишем без пробелов после запятых. У пятой строки между `100` и `beyond` две запятые подряд: верхней границы у пятого интервала нет.

## Что мы хотим узнать

Сейчас границы интервалов записаны в двух местах: в файле интервалов и в ядре, девятью строками `band1_from_m = 0.0` и так далее, плюс словарь подписей `band_labels`. Два места для одного правила — то, от чего мы уходили, когда делали функции. Поправит кто-то файл интервалов, забудет про ядро — и инструмент будет считать по одним границам, а показывать в отчёте другие.

Сегодня границы останутся только в файле интервалов, а ядро будет читать их оттуда. Но файл пишет человек, а человек ошибается: вместо нуля напечатает букву O, пропустит ячейку, оставит щель между интервалами. Поэтому ядро будет не просто читать файл интервалов, а **принимать** его: проверять каждую строку по правилу интервалов и при ошибке останавливаться с точным адресом.

Проверка урока двойная:
- скрипт проверки печатает те же ответы, что и раньше;
- испорченный файл интервалов останавливает расчёт сообщением, по которому сразу видно, какая строка и что в ней не так.

## Картина урока: приёмка полевого журнала

Когда полевой журнал приходит в камеральную группу, его не считают сразу. Сначала приёмка: все ли графы заполнены, читаются ли цифры, нет ли пропуска между пикетами, сходится ли нумерация. Если что-то не так, журнал возвращают с пометкой «стр. 3, графа "отсчёт": неразборчиво». Камеральщик не додумывает цифру: выдуманное число испортит всё, что посчитают дальше.

С файлом интервалов то же самое:

```text
 distance_bands.csv          read_bands()                  band_for_distance()
 (the field book)      -->   (acceptance)            -->   (the calculation)
                             - is every cell readable?
                             - is the numbering 1, 2, 3...?
                             - no gap between bands?
                             - only the last band open?
                                   |
                                   | something is wrong
                                   v
                             STOP: "distance_bands.csv, line 3: '1O' is not a number"
```

| В камеральной группе | В Python |
|---|---|
| журнал | файл интервалов `distance_bands.csv` |
| найти журнал на полке | путь к файлу: `Path` |
| открыть журнал и закрыть после работы | `with open(...)` |
| читать журнал по графам | модуль `csv`: каждая строка — словарь «графа → запись» |
| запись карандашом — это ещё не число | ячейка всегда текст; число из неё делает `float` |
| приёмка по правилам | проверки внутри новой функции ядра `read_bands` |
| вернуть журнал с пометкой | `raise ValueError("...")` |
| «неразборчиво» → своя понятная пометка | `try` / `except` |

## Сначала поправим одну картину

Кажется естественным, что хорошая программа не должна падать с ошибкой: увидела плохую ячейку — пропустила её и поехала дальше. Для настроек это неверно.

**Коротко:** ошибка в настройках должна остановить расчёт громко, с адресом. Тихо пропущенная ошибка даёт неверные числа, которые выглядят как верные.

Пример. В файле интервалов во второй строке интервалов `1O` вместо `10`: буква O вместо нуля.

| | Программа «не падает» | Программа останавливается |
|---|---|---|
| что делает с `1O` | пропускает строку или ставит 0 | останавливается |
| что видит человек | таблицу с числами, как обычно | `distance_bands.csv, line 3: '1O' is not a number` |
| что с домом на 12 м | если строку пропустили, не попадает ни в один интервал; если поставили 0, попадает в свой лишь случайно. И никто об этом не знает | расчёта нет, пока файл не исправлен |
| сколько стоит найти ошибку | неизвестно: может, никогда | минута: открыть файл, строка 3 |

Для инструмента, который должен помогать решать, куда ехать первыми, тихий вариант недопустим. Поэтому сегодня мы учимся не избегать ошибок, а делать их **громкими и с адресом**.

Где будет новый код: чтение и приёмка файла интервалов — правило инструмента, карта для него не нужна, значит, оно пойдёт в ядро. А путь к файлу интервалов скрипт проверки возьмёт у проекта QGIS.

Кирпичики набираем в консоли. Откроем проект QGIS `linereach_lena.qgz`, затем **Plugins → Python Console**.

## Кирпичик 1. Где лежит файл: `Path`

Путь к файлу — это не просто текст, а адрес из частей: папка, в ней папка, в ней файл. В Python для этого есть `Path` из модуля `pathlib` [1]. В консоли QGIS `Path` уже подключён. В своих файлах мы подключим его строкой `from pathlib import Path`.

Отправная точка — рабочая папка. Её адрес знает проект QGIS, поэтому проект должен быть открыт:

```python
project_folder = Path(QgsProject.instance().homePath())
```

```python
project_folder
```

```
PosixPath('/Users/<name>/linereach_lena')
```

У каждого будет свой путь. Важно только, что папка инструмента и рабочая папка лежат рядом. `PosixPath` — так `Path` выглядит на macOS и Linux. На Windows будет `WindowsPath('C:/...')` (по документации, на нашем компьютере не проверено). Дальше код на всех системах один и тот же.

У пути есть части:

```python
project_folder.name
```

```
'linereach_lena'
```

```python
project_folder.parent
```

```
PosixPath('/Users/<name>')
```

`name` — последняя часть адреса, `parent` — папка, в которой она лежит. Обычно `parent` — домашняя папка. Папка инструмента лежит рядом с рабочей папкой, то есть внутри той же `parent`. Собираем адрес файла интервалов:

```python
bands_file = project_folder.parent / 'linereach' / 'config' / 'distance_bands.csv'
```

```python
bands_file
```

```
PosixPath('/Users/<name>/linereach/config/distance_bands.csv')
```

Косая черта `/` между частями здесь не деление, а «зайти в»: из папки зайти в `linereach`, потом в `config`, потом взять файл. На Windows Python сам поставит в адрес обратные косые, а мы всегда пишем `/` [1].

Прежде чем открывать, спросим, есть ли файл на месте:

```python
bands_file.exists()
```

```
True
```

**Если пришло `False`**, по этому адресу файла нет, и открывать его бесполезно: `open` остановится с `FileNotFoundError` и назовёт тот же адрес. Сравним адрес с тем, что видно в Finder на macOS, в Проводнике на Windows или в файловом менеджере на Linux: лежат ли `linereach` и `linereach_lena` рядом, есть ли в `linereach` папка `config`, так ли называется файл. Если файла нет, создадим его, как в разделе «Подготовка», и спросим `exists()` снова.

Имя файла и его расширение:

```python
bands_file.name, bands_file.suffix
```

```
('distance_bands.csv', '.csv')
```

```text
<parent>                                                 <- project_folder.parent
├── linereach_lena                                       <- project_folder
│   └── linereach_lena.qgz
└── linereach
    └── config
        └── distance_bands.csv                           <- bands_file
```

Почему адрес собираем от проекта QGIS, а не пишем целиком руками? Целый адрес начинается с `/Users/<name>/...`, где `<name>` — имя пользователя, у каждого своё, а на Windows там вообще диск `C:`. От проекта адрес собирается правильно у всех, у кого две папки лежат рядом.

## Кирпичик 2. Открыть и прочитать: `with open` и `csv`

Файл открывают, читают и обязательно закрывают. Открытый файл занимает место в системе, а забытое закрытие — частая ошибка. Поэтому открывают через `with`: он закроет файл сам, когда блок кончится, даже если внутри случится ошибка [3].

Разбирать CSV по запятым руками не нужно: в Python есть модуль `csv` [2]. Его `DictReader` берёт первую строку файла как названия граф, а каждую следующую строку отдаёт словарём «графа → запись». Сначала подключаем модуль, отдельной командой:

```python
import csv
```

Блок `with` занимает две строки. В консоли после первой строки, с двоеточием, появится `...`: консоль ждёт продолжения. Набираем вторую строку со сдвигом в четыре пробела, а потом нажимаем **Enter** ещё раз, на пустой строке: так консоль понимает, что блок закончен.

```python
with open(bands_file, encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))

```

Разберём строку с `with`:
- `open(bands_file, ...)` открывает файл;
- `encoding='utf-8'` — в какой кодировке записаны буквы. Указываем всегда: иначе на Windows Python может выбрать другую кодировку (по документации, на нашем компьютере не проверено);
- `newline=''` так велит делать документация модуля `csv`: переводы строк он разбирает сам [2];
- `as f` — открытый файл получает имя `f`;
- двоеточие и сдвиг, как у `for` и `def`: всё, что сдвинуто, работает с открытым файлом.

Во второй строке `csv.DictReader(f)` читает файл по графам, а `list(...)` собирает все строки, которые он отдаёт, в один список.

Строк пять: заголовок в них не входит.

```python
len(rows)
```

```
5
```

```python
rows[0]
```

```
{'band': '1', 'from_m': '0', 'to_m': '10', 'label': 'under or beside the conductors'}
```

```python
rows[4]
```

```
{'band': '5', 'from_m': '100', 'to_m': '', 'label': 'beyond 100 m'}
```

Посмотрим на кавычки: `'1'`, `'0'`, `'10'`. **Все записи — текст**, даже цифры. Файл не знает, что такое число, в нём только знаки. Номер интервала тоже пришёл текстом, `'1'`, а в словаре подписей ключом было число `1`: число и текст с одной цифрой — разные ключи. Значит, номер тоже придётся превращать в число. А у пятого интервала `to_m` — пустой текст `''`.

Файл уже закрыт: блок `with` кончился.

```python
f.closed
```

```
True
```

## Кирпичик 3. Текст в число и пустая ячейка

Из текста число делает `float`:

```python
float(rows[0]['to_m'])
```

```
10.0
```

А из пустой ячейки и из буквы O — нет:

```python
float(rows[4]['to_m'])
```

```
ValueError: could not convert string to float: ''
```

```python
float('1O')
```

```
ValueError: could not convert string to float: '1O'
```

Эти две ошибки нарочные: в консоли после них можно набирать дальше. Это два разных случая, и обращаться с ними надо по-разному:

| Ячейка | Что это значит | Что делаем |
|---|---|---|
| `'10'`, `' 25 '` | число, возможно с пробелами | убираем пробелы по краям, превращаем в число |
| `''` | графа нарочно пустая: у последнего интервала нет верхней границы | отвечаем `None`, прочерк |
| `'1O'` | ошибка в журнале | останавливаемся и говорим, где |

Пробелы по краям убирает метод текста `strip`:

```python
' very close '.strip()
```

```
'very close'
```

С третьей строкой таблицы есть загвоздка. `float` уже останавливается, но его сообщение `could not convert string to float: '1O'` не говорит главного: в каком файле и в какой строке. Чтобы поймать ошибку и заменить пометку на свою, есть пара `try` / `except` [4]. Это блок из четырёх строк: набираем со сдвигами, как написано, а после последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
try:
    float('1O')
except ValueError:
    print('not a number')

```

```
not a number
```

Читается так: «**попробуй** выполнить то, что под `try`; если там случится `ValueError`, **вместо** остановки выполни то, что под `except`». Ошибка поймана, программа пошла дальше.

Но ловить ошибку, чтобы идти дальше, нам как раз нельзя: картина урока говорит, что плохая ячейка должна остановить расчёт. Мы поймаем её только затем, чтобы **остановиться снова, но со своей пометкой**. Для этого есть `raise`, «поднять ошибку». Так получается новая функция ядра `to_number`. Её мы запишем в ядро в разделе «В файл», а пока прочитаем глазами:

```python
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
```

По шагам, для трёх ячеек:

| Строка функции | `' 25 '` | `''` | `'1O'` |
|---|---|---|---|
| `text = text.strip()` | `'25'` | `''` | `'1O'` |
| `if text == "": return None` | нет | **да** → `None`, конец | нет |
| `try: return float(text)` | **`25.0`**, конец | — | ошибка `ValueError` |
| `except ValueError: raise ...` | — | — | **остановка** с нашей пометкой |

`where` — второй параметр, «где мы»: имя файла и номер строки. Функция сама не знает, откуда пришла ячейка, это ей сообщает тот, кто её вызывает.

`from None` в конце значит «исходную ошибку `float` не показывать». Наша пометка её уже объясняет, а две ошибки подряд только путают.

Проверить `to_number` в консоли мы сможем в конце урока, когда она будет в ядре.

## Кирпичик 4. Своя приёмка: `raise` по правилу интервалов

Ячейки читаются — это ещё не значит, что журнал правильный. В файле интервалов могут стоять настоящие числа, но нарушать правило интервалов. Например, `3,30,50,close`: всё читается, но между 25 и 30 метрами щель. Дом на 27 м не попадёт никуда.

Поэтому после чтения проверяем весь журнал целиком. Правило интервалов из задания инструмента [6] превращаем в список проверок:

| Что проверяем | Почему | Пометка при ошибке |
|---|---|---|
| графы в заголовке ровно `band, from_m, to_m, label` | иначе код будет искать не те графы | `the columns must be [...], found [...]` |
| номера идут 1, 2, 3… подряд | номер интервала — его имя в отчётах | `bands must be numbered 1, 2, 3... in order` |
| у каждого есть `from_m` | нижняя граница есть всегда | `from_m is empty` |
| первый начинается с 0 м | иначе дома у самой линии не попадут никуда | `the first band must start at 0 m` |
| каждый начинается там, где кончился предыдущий | нет ни щели, ни нахлёста | `starts at 30.0 m, but the band before ends at 25.0 m` |
| без верхней границы только последний | иначе дальше него ничего не наступит | `only the last band may have no upper boundary` |
| верхняя граница больше нижней | интервал не может быть пустым или вывернутым | `to_m must be greater than from_m` |

Каждая проверка — `if` и `raise`, например:

```python
if number > 1 and band["from_m"] != bands[number - 2]["to_m"]:
    raise ValueError(f"{where}: starts at {band['from_m']} m, but the band before ends at {bands[number - 2]['to_m']} m")
```

`raise` сразу останавливает функцию, как `return`, только вместо ответа поднимает ошибку. Строки ниже не выполняются, и весь расчёт тоже. В примере `number` — номер интервала по порядку, с единицы, а места в списке считаются с нуля, поэтому предыдущий интервал — это `bands[number - 2]`.

Чтобы пометка называла строку файла, нужен номер строки. Его даёт встроенная функция `enumerate`, «пронумеровать» [5]:

```python
list(enumerate(['a', 'b', 'c'], start=2))
```

```
[(2, 'a'), (3, 'b'), (4, 'c')]
```

Она отдаёт пары «номер, элемент». Начинаем с 2, потому что первая строка файла — заголовок, а интервал 1 записан во второй строке. Две части каждой пары, как пары словаря в цикле по `items()`, раскладываются по двум именам: `for line_number, row in enumerate(...)`.

## Кирпичик 5. Как читать сообщение об ошибке

Когда `raise` останавливает расчёт, Python печатает **traceback**, «след»: по каким строкам каких файлов шёл код до ошибки. Вот что будет, если в файле интервалов во второй строке интервалов вместо `10` напечатать `1O` и запустить скрипт проверки:

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../scripts/check_core.py", line 15, in <module>
    bands = core.read_bands(bands_file)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 91, in read_bands
    "from_m": to_number(row["from_m"], where),
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 69, in to_number
    raise ValueError(f"{where}: '{text}' is not a number") from None
ValueError: distance_bands.csv, line 3: '1O' is not a number
```

Значки `^^^` под строкой кода показывают, какая именно её часть выполнялась, когда случилась ошибка.

**Читаем снизу вверх** [4]:

```text
ValueError: distance_bands.csv, line 3: '1O' is not a number   <- 1. WHAT went wrong (read this first)
  File ".../linereach_core.py", line 69, in to_number           <- 2. WHERE it stopped
  File ".../linereach_core.py", line 91, in read_bands          <- 3. who called it
  File ".../check_core.py", line 15, in <module>                <- 4. ...and who called that: our script
"most recent call last"                                         <- the newest step is at the bottom
```

1. **Последняя строка — что случилось.** В ней уже всё нужное: файл, строка, плохая запись. Чаще всего дальше читать не нужно.
2. **Строка над ней — где остановилось**: функция `to_number`, строка 69 ядра.
3. **Выше — кто кого вызвал**: `to_number` вызвана из `read_bands`, а ту вызвал скрипт проверки в строке 15.

Первая строка следа, `File "<input>", line 1`, — служебная строка `exec(...)`, которой QGIS запускает скрипт. Номера строк могут быть другими, например если в ядре выше этих функций есть свои комментарии или пустые строки. В схеме выше строки со значками `^^^` опущены, чтобы было короче.

Если бы мы не поймали ошибку `float`, последней строкой стояло бы `could not convert string to float: '1O'`: что не так, понятно, а где — нет. Вся работа кирпичика 3 нужна для того, чтобы первая же прочитанная строка следа отвечала и на «что», и на «где».

## В файл

### Ядро

Откроем ядро `scripts/linereach_core.py` в редакторе консоли (кнопка **Show Editor** на панели Python Console, затем открыть файл) и поменяем четыре вещи.

1. **Под описанием модуля** — две строки подключений: `from pathlib import Path` (для подсказки типа) и `import csv` (для чтения).
2. **Из настроек убираем** девять строк границ `band1_from_m … band5_from_m` и словарь подписей `band_labels`: теперь они живут только в файле интервалов. Скорости `road_speeds_kmh` пока остаются в ядре. В комментарии над настройками меняем строки про интервалы, как в тексте ниже.
3. **Добавляем две функции** после `parse_voltage`: `to_number` из кирпичика 3 и `read_bands`, которая читает файл интервалов и принимает его по таблице кирпичика 4.
4. **Меняем `band_for_distance`**: вместо пяти `if` с границами, записанными в ядре, она получает интервалы вторым параметром и проходит по ним циклом. Правило то же: нижняя граница входит, верхняя нет. Только интервалов теперь столько, сколько в файле интервалов.

И одна мелочь: у `count_by_band` параметр назывался `bands`. Теперь `bands` — это интервалы из файла интервалов, поэтому список ответов по домам переименуем в `building_bands`, чтобы два разных списка не путались.

Если в ядре есть `is_near`, её оставляем на месте. Ядро целиком:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings and functions and prints nothing.
Scripts use it with "import linereach_core as core".
"""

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


def read_bands(path: Path) -> list[dict]:
    """Distance bands from config/distance_bands.csv, checked before use.

    One dict per band: band, from_m, to_m (None for the last band), label.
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
            bands.append({
                "band": int(band_number),
                "from_m": to_number(row["from_m"], where),
                "to_m": to_number(row["to_m"], where),
                "label": row["label"].strip(),
            })

    if not bands:
        raise ValueError(f"{path.name}: no bands")
    for number, band in enumerate(bands, start=1):
        where = f"{path.name}, band {band['band']}"
        if band["band"] != number:
            raise ValueError(f"{where}: bands must be numbered 1, 2, 3... in order")
        if band["from_m"] is None:
            raise ValueError(f"{where}: from_m is empty")
        if number == 1 and band["from_m"] != 0:
            raise ValueError(f"{where}: the first band must start at 0 m")
        if number > 1 and band["from_m"] != bands[number - 2]["to_m"]:
            raise ValueError(f"{where}: starts at {band['from_m']} m, but the band before ends at {bands[number - 2]['to_m']} m")
        if number < len(bands) and band["to_m"] is None:
            raise ValueError(f"{where}: only the last band may have no upper boundary")
        if band["to_m"] is not None and band["to_m"] <= band["from_m"]:
            raise ValueError(f"{where}: to_m must be greater than from_m")
    return bands


def band_for_distance(distance_m: float, bands: list[dict]) -> int | None:
    """Distance band of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    for band in bands:
        if band["from_m"] <= distance_m and (band["to_m"] is None or distance_m < band["to_m"]):
            return band["band"]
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

`read_bands` по шагам, сверху вниз:

| Часть | Что делает |
|---|---|
| `with open(...) as f:` | открывает журнал; закроет сам, когда блок кончится |
| `reader = csv.DictReader(f)` | читает файл по графам; первая строка — названия граф |
| `if reader.fieldnames != columns: raise` | сначала сверяем заголовок: если графы не те, дальше читать бессмысленно |
| `for line_number, row in enumerate(reader, start=2):` | по строкам файла, с номером строки |
| `where = f"{path.name}, line {line_number}"` | адрес для пометок: «файл, строка» |
| `to_number(...)` для трёх числовых граф | текст → число, пустая → `None`, ошибка → остановка с адресом |
| `"band": int(band_number)` | номер пришёл текстом `'1'`, `to_number` дала `1.0`, `int` делает из неё целое `1`, как ключи подписей |
| `bands.append({...})` | интервал в виде словаря кладём в список |
| `if not bands: raise` | пустой список Python считает за «нет»: в файле нет ни одного интервала, считать нечем |
| второй цикл `for number, band in enumerate(bands, start=1):` | журнал прочитан целиком, проверяем правило интервалов по таблице кирпичика 4 |
| `return bands` | сюда доходим, только если все проверки пройдены |

Почему проверки в двух местах, а не в одном? Ячейку можно проверить, пока читаешь её строку. А щель между интервалами видна, только когда есть и этот интервал, и предыдущий. Поэтому сначала читаем всё, потом проверяем связи.

`band_for_distance` по шагам, для дома на 24,9 м:

| Проход цикла | Интервал | `from_m <= 24.9`? | `to_m is None or 24.9 < to_m`? | Итог |
|---|---|---|---|---|
| 1 | 1: 0–10 | да | 24.9 < 10 — нет | дальше |
| 2 | 2: 10–25 | да | 24.9 < 25 — да | `return 2` |

Сохраняем ядро: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux.

### Скрипт проверки

Откроем скрипт проверки `scripts/check_core.py` и поменяем четыре места.

1. **Шапка.** Третью строку комментария вверху заменяем: теперь скрипту проверки нужен открытый проект QGIS, от него он берёт адрес файла интервалов.
2. **Под `import importlib`** добавляем `from pathlib import Path`.
3. **В «Take the data»** первыми строками — адрес файла интервалов и чтение интервалов. Если файл интервалов плохой, скрипт проверки остановится здесь, до всякого расчёта. Это и есть «сначала приёмка, потом расчёт».
4. **В «Check the input»** печатаем прочитанные интервалы: человек видит, по каким границам будет считать. В расчёте `band_for_distance` получает интервалы вторым параметром, список ответов называется `building_bands`, а подписи для таблицы собираем из файла интервалов. Таблицу в конце печатает цикл `for band_number in band_labels:` вместо прежнего `range(1, 6)`: цикл по словарю отдаёт его ключи в том порядке, в каком их записали [7], а `range(1, 6)` больше не годится — интервалов теперь столько, сколько в файле интервалов.

Скрипт проверки целиком:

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
    if band["to_m"] is None:
        print(f"band {band['band']}: from {band['from_m']} m and more, {band['label']}")
    else:
        print(f"band {band['band']}: from {band['from_m']} m to {band['to_m']} m, {band['label']}")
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
    band_labels[band["band"]] = band["label"]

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

Проект QGIS `linereach_lena.qgz` должен быть открыт: скрипт проверки берёт адрес у него. Сохраняем оба файла, ядро и скрипт проверки. Открываем в редакторе скрипт проверки и нажимаем **Run Script**:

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

Теперь, когда ядро в памяти, проверим в консоли `to_number` на трёх ячейках из кирпичика 3. Скрипт проверки только что подключил ядро, поэтому строки с `scripts_folder` сейчас не нужны. Если же QGIS успел перезапуститься, сначала покажем консоли, где лежит ядро, двумя строками, по одной:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

Подключаем ядро под именем `core`:

```python
import linereach_core as core
```

И проверяем три ячейки:

```python
core.to_number(' 25 ', 'test')
```

```
25.0
```

```python
print(core.to_number('', 'test'))
```

```
None
```

```python
core.to_number('1O', 'test')
```

```
ValueError: test: '1O' is not a number
```

## Проверяем результат вторым способом

**До и после.** Последние 21 строка совпадают с прежним выводом скрипта проверки слово в слово, включая `bands as worked out by hand: True`. Добавились шесть строк «Check the input»: файл интервалов и пять интервалов, по которым идёт расчёт. Граница 25,0 м по-прежнему отправляет дом в третий интервал: правило переехало в файл интервалов и не изменилось.

**Приёмка ловит ошибки.** Откроем файл интервалов в VS Code и испортим его четырьмя способами, по одному. Каждый раз сохраняем файл интервалов и запускаем скрипт проверки. Ядро не меняется, поэтому сохранять его не нужно. Последняя строка следа:

| Что испортили в файле интервалов | Последняя строка следа |
|---|---|
| `2,1O,25,very close` (буква O) | `ValueError: distance_bands.csv, line 3: '1O' is not a number` |
| `3,30,50,close` (щель 25–30 м) | `ValueError: distance_bands.csv, band 3: starts at 30.0 m, but the band before ends at 25.0 m` |
| `2,10,,very close` (пустая верхняя граница не у последнего) | `ValueError: distance_bands.csv, band 2: only the last band may have no upper boundary` |
| в заголовке `from` вместо `from_m` | `ValueError: distance_bands.csv: the columns must be ['band', 'from_m', 'to_m', 'label'], found ['band', 'from', 'to_m', 'label']` |

После каждой порчи вернём строку как была. Каждый раз расчёт не начинался, а последняя строка следа сразу говорила, где искать. А если файл интервалов переименовать, остановит уже сам `open`:

```
FileNotFoundError: [Errno 2] No such file or directory: '/Users/<name>/linereach/config/distance_bands.csv'
```

Эту ошибку мы не ловим: её стандартная пометка уже называет полный адрес, лучше не скажешь.

Вернём файлу интервалов прежнее имя и исходные шесть строк, сохраним, запустим скрипт проверки: снова `True`.

## Это интересно

`with` гарантирует, что файл закроется, даже если внутри блока случилась ошибка [3]. Посмотрим на `read_bands`: `raise` из проверки заголовка стоит внутри блока `with`. Функция останавливается посередине чтения, но файл всё равно закрывается: `with` делает это при любом выходе из блока, обычном или через ошибку. Без `with` такой код оставлял бы файл открытым каждый раз, когда находит ошибку, то есть как раз тогда, когда человек будет запускать его снова и снова, исправляя журнал.

## Секреты программиста

**Ошибка с адресом лучше молчаливого ответа.** Если функция не может честно прочитать настройку, она останавливается и называет файл, строку и запись.

**Ловим, только чтобы добавить адрес.** `try` / `except`, после которого расчёт тихо идёт дальше, прячет ошибку. Наш `except` ловит одну ошибку, `ValueError`, и тут же поднимает её снова, но понятнее.

**Сначала приёмка, потом расчёт.** Чтение настроек — первые строки скрипта проверки. Плохой журнал не доходит до расчёта.

**Последняя строка следа — первой.** Читаем traceback снизу вверх и чаще всего дальше первой прочитанной строки не идём.

**Адрес собираем, а не пишем.** `project_folder.parent / "linereach" / ...` работает на любом компьютере, где две папки лежат рядом. Адрес, написанный целиком, работает только на одном компьютере.

**Одно правило — одно место.** Границы интервалов теперь живут только в файле интервалов. Их можно менять, не открывая код, а проверка устойчивости из правил проверки сводится к копии файла интервалов с другими числами.

## Новые термины

| Термин | Что это простыми словами |
|---|---|
| path (путь) | адрес файла или папки из частей: `Path`, части соединяются `/` |
| `parent`, `name`, `suffix` | папка, в которой лежит путь; его последняя часть; расширение файла |
| `exists()` | есть ли такой файл или папка |
| `with open(...) as f:` | открыть файл на время блока; закроется сам, даже при ошибке |
| encoding (кодировка) | как буквы записаны в файле байтами; у нас всегда `utf-8` |
| `csv.DictReader` | читает CSV по графам: первая строка — названия граф, остальные — словари |
| `strip` | убрать пробелы по краям текста |
| `enumerate` | пронумеровать элементы: пары «номер, элемент» |
| exception (исключение, ошибка) | остановка программы с типом и пометкой: `ValueError`, `FileNotFoundError` |
| `try` / `except` | попробовать; если случится такая-то ошибка, сделать другое |
| `raise` | остановить работу своей ошибкой с пометкой |
| `from None` | при `raise` не показывать исходную, пойманную ошибку |
| traceback (след) | что Python печатает при остановке: путь по строкам файлов до ошибки; читается снизу вверх |
| settings file (файл настроек) | файл с числами, которые инструмент берёт, а не держит в коде; у нас это файл интервалов и файл скоростей |

## Возможные ошибки

Все сообщения — из Python 3.12 внутри QGIS 4.4.

**Файл интервалов не найден:**

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../scripts/check_core.py", line 15, in <module>
    bands = core.read_bands(bands_file)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 78, in read_bands
    with open(path, encoding="utf-8", newline="") as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/Users/<name>/linereach/config/distance_bands.csv'
```

Проверяем: есть ли в папке инструмента папка `config` и в ней `distance_bands.csv` (раздел «Подготовка»); лежат ли папка инструмента и рабочая папка рядом; так ли называются папки и файл; открыт ли проект QGIS `linereach_lena.qgz` — адрес собирается от него.

**В ячейке не число:**

```
ValueError: distance_bands.csv, line 3: '1O' is not a number
```

Открываем файл интервалов, смотрим строку 3. Частые причины — буква O вместо нуля или лишний знак.

**Пустая ячейка там, где не должна:**

```
ValueError: distance_bands.csv, band 2: only the last band may have no upper boundary
```

Пустой может быть только верхняя граница последнего интервала: две запятые подряд, `5,100,,beyond 100 m`.

**Щель или нахлёст:**

```
ValueError: distance_bands.csv, band 3: starts at 30.0 m, but the band before ends at 25.0 m
```

Нижняя граница каждого интервала равна верхней границе предыдущего. То же сообщение, только про другой интервал, даёт десятичная запятая. В строке `2,12,5,25,very close` запятая в числе `12,5` режет его на две ячейки, и ячейки справа сдвигаются: нижней границей становится 12, верхней — 5. Скрипт проверки останавливается с `band 2: starts at 12.0 m, but the band before ends at 10.0 m`. Запятая в верхней границе коварнее: строку `2,10,25,5,very close` приёмка пропускает. Лишнюю, пятую ячейку модуль `csv` откладывает в сторону [2], границы читаются как 10 и 25, а подписью становится `5`. Заметить это можно только глазами, в строке «Check the input»: `band 2: from 10.0 m to 25.0 m, 5`. Дробные числа в файле настроек пишем с точкой: `12.5`.

**В строке меньше четырёх ячеек:**

```
AttributeError: 'NoneType' object has no attribute 'strip'
```

Это сообщение самого Python, а не наша пометка, поэтому в нём нет ни файла, ни строки. Так бывает, когда в строке файла интервалов не хватает ячейки, например `2,10,25` без подписи. На место недостающей ячейки модуль `csv` ставит `None` [2], а у `None` нет метода `strip`. Открываем файл интервалов и считаем запятые: в каждой строке их три.

**Ошибка `float` без нашей пометки:** если последняя строка следа `could not convert string to float`, значит, число из файла читается в обход `to_number`. Все числа из файлов настроек читаем только через неё.

**`TypeError: band_for_distance() missing 1 required positional argument: 'bands'`:** функцию вызвали по-старому, с одним расстоянием. Теперь ей нужны и интервалы: `core.band_for_distance(distance_m, bands)`.

**`AttributeError: module 'linereach_core' has no attribute 'read_bands'`:** ядро не сохранено, или в скрипте проверки нет строки `importlib.reload(core)`.

## Проверьте на своих данных

Сделайте в папке `config` копию файла интервалов под другим именем, например `distance_bands_test.csv`, с другими границами: 0–15, 15–30, 30–60, 60–120 и дальше 120 м. В скрипте проверки поменяйте имя файла в строке `bands_file`. Запустите. Если строка `bands as worked out by hand` показала `False`, это правильно: ручной ответ был выведен для старых границ. Выведите его заново для новых и сравните. Так выглядит проверка устойчивости из правил проверки инструмента: те же дома, другие границы — и видно, каких домов граница касается. Сам файл интервалов не трогайте, а имя в скрипте проверки потом верните.

## Три вопроса

1. Почему ядро останавливается на ячейке `1O`, а не пропускает её и не ставит 0?

:::{dropdown} Ответ
Пропущенная или заменённая нулём граница даёт неверные интервалы, а расчёт выглядит как обычно. Никто не узнает, что часть домов не попала ни в один интервал или попала в свой лишь случайно. Остановка с адресом стоит минуту работы: открыть файл, исправить строку. Для инструмента, по которому решают, куда ехать первыми, тихая ошибка недопустима.
:::

2. Зачем `to_number` ловит `ValueError`, если всё равно тут же поднимает ошибку снова?

:::{dropdown} Ответ
Чтобы поменять пометку. `float` говорит только, что текст не число. Наша пометка говорит ещё, в каком файле и в какой строке. Ошибка остаётся ошибкой, расчёт всё равно останавливается, но последняя строка следа отвечает и на «что», и на «где».
:::

3. Почему проверка «нет щели между интервалами» стоит не в цикле чтения строк, а после него?

:::{dropdown} Ответ
Щель — это связь двух интервалов: нижняя граница этого и верхняя граница предыдущего. Пока читаешь одну строку, видишь только её. Поэтому сначала читаем весь журнал, потом проверяем связи между записями.
:::

## Три задания

1. Напишите в консоли функцию `read_speeds(path)`, которая читает файл скоростей `linereach/config/road_speeds.csv` в словарь «класс дороги → скорость». Скорость читайте через `core.to_number`, пустую скорость не пропускайте. Совпадает ли прочитанное со словарём `core.road_speeds_kmh` в ядре?

:::{dropdown} Ответ
Сначала запустим скрипт проверки: после него в консоли есть `core` и `project_folder`. Команды набираем по одной. Определение функции — многострочный блок: после последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
import csv
```

```python
speeds_file = project_folder.parent / 'linereach' / 'config' / 'road_speeds.csv'
```

```python
def read_speeds(path):
    speeds = {}
    with open(path, encoding='utf-8', newline='') as f:
        for line_number, row in enumerate(csv.DictReader(f), start=2):
            where = f'{path.name}, line {line_number}'
            speed = core.to_number(row['speed_kmh'], where)
            if speed is None:
                raise ValueError(f'{where}: speed_kmh is empty')
            speeds[row['road_class'].strip()] = speed
    return speeds

```

```python
speeds = read_speeds(speeds_file)
```

```python
len(speeds), speeds['tertiary'], speeds['track']
```

```
(16, 80.0, 30.0)
```

```python
speeds == core.road_speeds_kmh
```

```
True
```

Шестнадцать классов, и всё совпадает. `80.0 == 80` для Python — да: дробное и целое число с одним значением равны. Значит, словарь скоростей тоже можно перенести из ядра в файл скоростей, как интервалы.
:::

2. Почему новой `band_for_distance` хватает одного цикла вместо пяти `if`, и что она ответит для `1000000` м и для `−1` м?

:::{dropdown} Ответ
Пять `if` были пятью интервалами, записанными в код. Теперь интервалы приходят списком, и цикл задаёт каждому один и тот же вопрос: «нижняя граница входит, верхняя нет». Интервалов может быть сколько угодно, код не меняется.

```python
core.band_for_distance(1000000, bands)
```

```
5
```

```python
print(core.band_for_distance(-1.0, bands))
```

```
None
```

У пятого интервала нет верхней границы, поэтому любое большое расстояние попадает в него. Отрицательное останавливает первая проверка функции, ещё до цикла.
:::

3. Одним списковым выражением соберите верхние границы всех интервалов из `bands`. Что стоит на последнем месте и почему?

:::{dropdown} Ответ
```python
[band['to_m'] for band in bands]
```

```
[10.0, 25.0, 50.0, 100.0, None]
```

На последнем месте `None`: у пятого интервала графа `to_m` в файле интервалов пустая, и `to_number` честно ответила прочерком, а не выдуманным числом.
:::

## Источники

1. Python Software Foundation, «pathlib — Object-oriented filesystem paths». <https://docs.python.org/3/library/pathlib.html>
2. Python Software Foundation, «csv — CSV File Reading and Writing»: `DictReader`, открытие файла с `newline=''`. <https://docs.python.org/3/library/csv.html>
3. Python Software Foundation, «The Python Tutorial», 7.2 Reading and Writing Files: `with` закрывает файл, даже если внутри случилась ошибка. <https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files>
4. Python Software Foundation, «The Python Tutorial», 8. Errors and Exceptions: `try` / `except`, `raise`, исключение внутри исключения и `from None`. <https://docs.python.org/3/tutorial/errors.html>
5. Python Software Foundation, «Built-in Functions»: `enumerate`, `float`. <https://docs.python.org/3/library/functions.html>
6. LineReach, файл настроек `config/distance_bands.csv` и задание инструмента `docs/SPEC.md` (раздел 4, правило интервалов). <https://github.com/ElviraGD-lab/linereach>
7. Python Software Foundation, «Built-in Types», Mapping Types — dict: цикл по словарю идёт по его ключам (`iter(d)`); словарь хранит порядок записи. <https://docs.python.org/3/library/stdtypes.html#mapping-types-dict>
