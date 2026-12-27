---
title: "Найти Lena среди 78"
---

## Где мы остановились

В проекте есть слой муниципалитетов: 78 объектов со службы IDEAS, в системе координат EPSG:25830. Мы знаем, сколько их и какие у них поля. Но ни в один объект мы ещё не заглянули и не умеем выбрать среди них один, нужный нам.

Файлы и слои урока. Один из них новый, и так мы будем называть его до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `municipalities` | **слой муниципалитетов** | слой в проекте QGIS, его данные приходят со службы IDEAS |
| `scripts/04_01_municipalities.py` | **скрипт муниципалитетов** | берёт муниципалитеты со службы и кладёт их в проект |
| `scripts/04_02_find_municipality.py` | **скрипт поиска муниципалитета** | новый скрипт: находит один муниципалитет по коду INE и выделяет его на карте |

## Подготовка: слой муниципалитетов в проекте?

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). В нижней строке консоли `>>>` (ответы кода в этом уроке — наши [1]):

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

**Если первая строка остановилась с `IndexError: list index out of range`**, слоя муниципалитетов в проекте нет. Откроем в редакторе скрипт муниципалитетов `scripts/04_01_municipalities.py`, нажмём **Run Script**, сохраним проект (**Project → Save**) и повторим обе строки.

**Если ответ `(False, 0)`**, слой в проекте есть, но служба не ответила. Проверим интернет и откроем проект заново.

## Что мы хотим узнать

Всё дальше в LineReach считается для одного муниципалитета: дома, линии и дороги берутся внутри его границы. Значит, первым делом инструмент должен уметь найти этот муниципалитет. И найти так, чтобы ошибиться было нельзя.

Сразу встаёт вопрос: по какому признаку искать? По названию кажется проще всего. Но одно и то же место в разных таблицах называют по-разному: «Lena», «LENA», по-астурийски «Llena». А в научной работе нам придётся сводить вместе несколько источников: границы IDEAS, таблицу 112, перепись INE. Нужен признак, который во всех источниках один и тот же.

Задание инструмента говорит то же самое: всё, что зависит от места, — входные данные, и в коде нет ничего, что верно только для одного муниципалитета. Муниципалитет будет параметром, а не строчкой, вписанной в код навсегда.

Проверка урока:
- скрипт поиска муниципалитета находит по коду INE `33033` ровно один объект — Lena — и выделяет его на карте;
- в официальном перечне муниципалитетов INE тот же код принадлежит Lena.

## Картина урока: картотека

Слой — это картотека. Объект слоя — одна карточка. На карточке есть поля: код, название по-испански, название по-астурийски, площадь. А ещё к ней приколот чертёж — геометрия.

Найти карточку можно двумя путями. Первый — перебрать все подряд и на каждой посмотреть название. Второй — попросить картотеку саму отдать карточки, у которых в графе «код» стоит нужное число. Второй путь быстрее и надёжнее. Но в обоих важно, по какой графе ищем: название на карточках разные люди пишут по-разному, а код ставит одно ведомство, по одному правилу.

Одно слово тут легко спутать. Поля объекта слоя — это его атрибуты в таблице атрибутов QGIS. Атрибуты объекта Python, графы нашего бланка вроде `band.to_m`, — другое. Сегодня речь о полях слоя.

Дальше по кирпичикам: одна карточка (объект слоя), перебор, запрос по выражению, выделение на карте.

## Кирпичик 1. Одна карточка: объект слоя

Слой отдаёт свои объекты методом `getFeatures()`. Это не готовый список, а раздача по одному: каждый раз, когда мы просим, приходит следующий объект. Взять один объект можно функцией `next`:

```python
features = layer.getFeatures()
```

```python
feature = next(features)
```

```python
type(feature)
```

```
<class 'qgis._core.QgsFeature'>
```

Объект слоя в PyQGIS — это объект класса `QgsFeature` [2]. Посмотрим на все его поля разом:

```python
feature.attributes()
```

```
[79, 33001, 'ALLANDE', 'ALLANDE', 339859611.5717509, 122852.58170491]
```

Значения идут в том же порядке, что и поля слоя: `OBJECTID`, `CODIGO_INE`, `CONCEJO`, `CONCEYU`, `st_area_shape_`, `st_length_shape_`. Одно поле читается по имени, в квадратных скобках:

```python
feature["CONCEJO"]
```

```
'ALLANDE'
```

```python
feature["CODIGO_INE"]
```

```
33001
```

```python
type(feature["CODIGO_INE"])
```

```
<class 'int'>
```

Код INE — целое число, а название записано заглавными буквами. Обе вещи нам скоро понадобятся.

У объекта есть ещё и номер внутри слоя:

```python
feature.id()
```

```
1
```

Попросим следующий объект:

```python
feature = next(features)
```

```python
feature["CONCEJO"]
```

```
'ALLER'
```

Раздача идёт дальше с того места, где остановилась.

## Кирпичик 2. Перебор: ищем по названию

Пройдём циклом по всем объектам и напечатаем тот, у которого название — «Lena». Цикл в консоли — блок: после его последней строки нажимаем **Enter** ещё раз, на пустой строке.

```python
for feature in layer.getFeatures():
    if feature["CONCEJO"] == "Lena":
        print(feature["CODIGO_INE"], feature["CONCEJO"])
```

Консоль ничего не напечатала. Lena на месте, но в этом слое её название записано заглавными буквами, `LENA`, а Python сравнивает текст буква в букву: `"Lena"` и `"LENA"` для него разные строки. Ошибки нет, ответа тоже нет — самый опасный случай.

Спросим заглавными, и сразу два муниципалитета, наш и проверочный. Слово `in` мы знаем по словарям: там оно спрашивало, есть ли такой ключ. Здесь справа от него в круглых скобках перечислены значения, и вопрос звучит так: «есть ли значение слева среди перечисленных?» Соберём ответ в список одной строкой, списковым выражением:

```python
[(feature["CODIGO_INE"], feature["CONCEJO"], feature["CONCEYU"]) for feature in layer.getFeatures() if feature["CONCEJO"] in ("LENA", "CABRALES")]
```

```
[(33008, 'CABRALES', 'CABRALES'), (33033, 'LENA', 'LLENA')]
```

Списковое выражение читается из трёх частей: что положить в список (what goes into the list), имя и откуда брать значения (for name in where from), условие (if condition):

```
[ what goes into the list     for name in where from              if condition ]
[ (feature["CODIGO_INE"], …)  for feature in layer.getFeatures()  if feature["CONCEJO"] in (…) ]
```

Имя `feature` стоит в нём несколько раз, потому что в середине, в `for feature`, оно появляется, а в начале и в конце им пользуются. Имя мы выбираем сами. То же самое обычным циклом:

```python
result = []
```

```python
for feature in layer.getFeatures():
    if feature["CONCEJO"] in ("LENA", "CABRALES"):
        result.append((feature["CODIGO_INE"], feature["CONCEJO"], feature["CONCEYU"]))
```

```python
result
```

```
[(33008, 'CABRALES', 'CABRALES'), (33033, 'LENA', 'LLENA')]
```

Нашлись оба. У Lena три имени: «Lena» в таблице 112, «LENA» и «LLENA» здесь. А код один: `33033`. Код INE муниципалитета — пятизначный: первые две цифры — провинция, у Asturias это `33`, остальные три — номер муниципалитета внутри неё [4]. Этот же код стоит у Lena в официальном перечне муниципалитетов INE: провинция 33, номер 033 [5]. Значит, по коду можно связать между собой границы, перепись и любые другие таблицы, где он есть. По названию — только если повезёт с написанием.

Решение отсюда простое: ищем по коду, а название печатаем, чтобы проверить глазами.

## Кирпичик 3. Запрос: картотека ищет сама

Перебирать все 78 объектов, чтобы найти один, необязательно. Слою можно передать условие, и он сам отдаст только те объекты, которые ему отвечают. Условие пишется на языке выражений QGIS — том же, что в окнах **Select by Expression** и **Field Calculator** [3]:

```python
expression = '"CODIGO_INE" = 33033'
```

В выражениях QGIS имя поля пишут в двойных кавычках, а текст — в одинарных. У нас справа число, поэтому оно без кавычек. Вся строка выражения в Python взята в одинарные кавычки, чтобы двойные кавычки поля остались внутри.

`QgsFeatureRequest` — бланк запроса к слою, а метод `setFilterExpression` вписывает в него наше условие [2]:

```python
request = QgsFeatureRequest().setFilterExpression(expression)
```

```python
found = list(layer.getFeatures(request))
```

```python
len(found)
```

```
1
```

`getFeatures(request)` раздаёт подходящие объекты по одному, а `list(...)` складывает их в список. Список остаётся списком, даже если в нём один объект, — как папка с одной карточкой:

```python
found
```

```
[<qgis._core.QgsFeature object at 0x10c7325d0>]
```

В квадратных скобках — один объект класса `QgsFeature`. Что на нём написано, Python сам не показывает, только адрес в памяти (число после `at` у каждого своё). Чтобы взять карточку из папки, пишем её номер в списке: `found[0]`, первый элемент, ведь номера в списках начинаются с нуля. А чтобы увидеть всю карточку с именами полей, у объекта есть метод `attributeMap()`: он отдаёт словарь «поле → значение».

```python
found[0].attributeMap()
```

```
{'CODIGO_INE': 33033, 'CONCEJO': 'LENA', 'CONCEYU': 'LLENA', 'OBJECTID': 112, 'st_area_shape_': 318355087.93067706, 'st_length_shape_': 95260.91763361}
```

Одно поле — по имени, как раньше:

```python
found[0]["CONCEJO"], found[0]["CONCEYU"], found[0].id()
```

```
('LENA', 'LLENA', 34)
```

Ровно один объект, и это Lena. Если написать `found["CONCEJO"]`, без `[0]`, Python остановится: у списка нет полей, у него есть только номера элементов.

Номер объекта у Lena здесь 34, а у первого объекта выше был 1. Номер объекта у слоя со службы — это порядок, в котором QGIS получил объекты от службы, а не постоянный паспорт: в другом сеансе, после нового открытия проекта, у той же Lena он может оказаться другим. Поэтому номер годится, чтобы выделить объект внутри одного сеанса, но запоминать и записывать в отчёт мы будем код INE.

**Какие ошибки QGIS ловит сам, а какие нет.** Испортим выражение нарочно, двумя разными способами, и посмотрим, что ответит QGIS.

Первый способ — ошибка в записи: поставим два знака равенства подряд. По правилам языка выражений так писать нельзя. Класс `QgsExpression` — выражение QGIS: в скобках ему дают текст выражения, и он его разбирает. Его метод `hasParserError()` отвечает на вопрос «есть ли ошибка в записи?»:

```python
QgsExpression('"CODIGO_INE" = = 33033').hasParserError()
```

```
True
```

`True` — да, есть. Какая, объясняет `parserErrorString()`:

```python
QgsExpression('"CODIGO_INE" = = 33033').parserErrorString()
```

```
'\nsyntax error, unexpected EQ'
```

`syntax error` — ошибка в записи, `unexpected EQ` — «не ждал знака равенства» (EQ — от equal, «равно»). После первого `=` QGIS ждал число, а встретил второй `=`. Такую ошибку QGIS ловит сам.

Второй способ — ошибка в смысле: запись правильная, но имя поля с опечаткой, `"CODIGO"` вместо `"CODIGO_INE"`. По правилам языка такое выражение верно, поэтому QGIS его выполняет:

```python
len(list(layer.getFeatures(QgsFeatureRequest().setFilterExpression('"CODIGO" = 33033'))))
```

```
0
```

Поля `CODIGO` в слое нет, ни один объект условию не отвечает, и ответ — ноль, без всякого сообщения. Снаружи это неотличимо от «такого муниципалитета нет». Такую ошибку QGIS не ловит, поэтому до запроса мы сами будем проверять, что поле в слое есть.

## Кирпичик 4. Выделить на карте

Найденный объект выделим, чтобы увидеть его на карте. Выделять можно сразу по выражению:

```python
layer.selectByExpression(expression)
```

```python
layer.selectedFeatureCount()
```

```
1
```

Lena на карте стала жёлтой: так QGIS показывает выделенные объекты.

```{figure} ../images/ch04-02-lena-selected.png
:alt: Слой муниципалитетов, Lena выделена жёлтым. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Слой муниципалитетов, Lena выделена жёлтым. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Снимем выделение:

```python
layer.removeSelection()
```

```python
layer.selectedFeatureCount()
```

```
0
```

Или выделим по номеру объекта, который мы только что получили:

```python
layer.selectByIds([found[0].id()])
```

```python
layer.selectedFeatureCount()
```

```
1
```

`selectByIds` принимает список номеров, поэтому один номер стоит в квадратных скобках. Чтобы приблизить карту к выделенному, нажмём на панели навигации кнопку **Zoom to Selection** (или **View → Zoom to Selection**).

## В файл

Теперь соберём всё в скрипт поиска муниципалитета. Сам поиск оформим функцией `find_by_code`. Код и поле она получает параметрами, поэтому подойдёт для любого муниципалитета и любого слоя с кодами. У функции три правила:
- поля, по которому ищем, в слое может не быть — тогда останавливаемся и называем поля, которые есть;
- код может не найтись или найтись дважды — тогда тоже останавливаемся: инструменту нужен ровно один муниципалитет;
- нашёлся один — отдаём его, `found[0]`.

У инструмента будет второй слой кода, слой QGIS: всё, что работает со слоями и геометрией. Функции вроде этой со временем переедут туда. Пока она живёт в скрипте.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `04_02_find_municipality.py`. Это **скрипт поиска муниципалитета**, так мы будем называть его до конца книги.

```python
# Find one municipality in the municipalities layer by its INE code
# and select it on the map.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).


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


# Take the data
layer_name = "municipalities"
code_field = "CODIGO_INE"        # INE municipality code, used by most Spanish open data
municipality_code = 33033        # Lena

layers = QgsProject.instance().mapLayersByName(layer_name)

# Check the input
if not layers:
    raise ValueError(f"the project has no layer {layer_name}: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError(f"the layer {layer_name} did not load: check the internet connection")
print(f"{municipalities.name()}: {municipalities.featureCount()} features")

# Select
municipality = find_by_code(municipalities, code_field, municipality_code)
municipalities.selectByIds([municipality.id()])

# Check the result
print(f"{code_field} {municipality_code}: {municipality['CONCEJO']} ({municipality['CONCEYU']}), feature id {municipality.id()}")
print(f"selected in the layer: {municipalities.selectedFeatureCount()}")
```

| Строка | Что делает |
|---|---|
| `-> QgsFeature` | подсказка типа: функция отдаёт объект слоя |
| `code_field not in layer.fields().names()` | `not in` — обратный вопрос к `in`: «нет ли имени поля среди имён полей слоя?» |
| `f'"{code_field}" = {code}'` | выражение собирается из параметров: f-строка в одинарных кавычках, имя поля внутри в двойных |
| `if len(found) != 1:` | ноль и два одинаково плохи: в обоих случаях мы не знаем, какой муниципалитет считать |
| `return found[0]` | из списка с одним объектом отдаём сам объект |
| `municipality_code = 33033` | единственная строка, которую меняем для другого муниципалитета |

## Запускаем

Сохраняем скрипт (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
municipalities: 78 features
CODIGO_INE 33033: LENA (LLENA), feature id 34
selected in the layer: 1
```

Lena выделена на карте. Номер объекта у каждого может быть свой, по причине из кирпичика 3. Код и названия будут те же.

Функция теперь в памяти консоли, и её можно испытать на плохих входах. Несуществующий код:

```python
find_by_code(municipalities, "CODIGO_INE", 99999)
```

```
ValueError: municipalities: 0 features with CODIGO_INE = 99999, expected exactly 1
```

Поле с опечаткой:

```python
find_by_code(municipalities, "CODIGO", 33033)
```

```
ValueError: municipalities: no field CODIGO, the fields are ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
```

Оба раза расчёт остановился, и по сообщению сразу ясно, что не так. Тихий ноль из кирпичика 3 больше пройти не может.

## Проверяем результат вторым способом

**Код против перечня INE.** В официальном перечне муниципалитетов INE на 1 января 2026 года в провинции 33 под номером 033 стоит Lena, а под номером 008 — Cabrales [5]. Наш поиск по коду 33033 дал Lena. Код и название сошлись в двух независимых источниках.

**Глазами.** Откроем таблицу атрибутов слоя (правой кнопкой по слою → **Open Attribute Table**) и внизу окна выберем **Show Selected Features**. В таблице одна строка: `33033`, `LENA`, `LLENA`.

**Коды все разные.** Если бы два муниципалитета делили один код, поиск по коду был бы ненадёжен. Проверим:

```python
codes = [feature["CODIGO_INE"] for feature in municipalities.getFeatures()]
```

Функция `set` делает из списка **множество** (set): набор, в котором каждое значение стоит только один раз, а повторы пропадают. Если бы в списке кодов были одинаковые, множество оказалось бы короче списка.

```python
len(codes), len(set(codes)), min(codes), max(codes)
```

```
(78, 78, 33001, 33078)
```

78 объектов, 78 разных кодов, от 33001 до 33078. Код однозначно указывает на муниципалитет.

## Данные урока

Unidades Administrativas, служба WFS IDEAS, Principado de Asturias, CC BY 4.0 [6]. Подпись под картой или таблицей: «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)». Для сверки кодов — официальный перечень муниципалитетов INE [5].

Подписи на картах и в таблицах этого урока ведут к владельцу данных: Administración del Principado de Asturias, <https://www.asturias.es/>.

## Это интересно

Код INE — общий ключ официальных данных о муниципалитетах: сам INE ведёт по нему перечень муниципалитетов в разделе о численности населения [4, 5], и тот же код стоит в слое границ IDEAS. Но есть он не во всех открытых данных. В таблице 112 кода нет, только название. Поэтому, когда мы будем сводить вызовы 112 с границами, понадобится отдельная таблица соответствия «название в 112 → код INE». В третьем задании видно, сколько названий в ней придётся проверить руками.

## Секреты программиста

**Ключ, а не название.** Для связи таблиц берём официальный код, а название — только для глаз человека. Названия меняются, пишутся по-разному и на разных языках, код — нет.

**Ровно один.** Если ищем один объект, проверяем, что нашёлся ровно один. Ноль и два — одинаково ошибка, и лучше остановиться сразу, чем считать не тот муниципалитет.

**Номер объекта — не паспорт.** `id()` годится внутри одного сеанса, но в отчёт и в настройки идёт постоянный код.

**Проверить поле до запроса.** Выражение с несуществующим полем QGIS выполнит без жалоб и вернёт ноль. Наличие поля проверяем сами.

**Чтобы увидеть объект целиком — `attributeMap()`.** Сам объект слоя в консоли показывает только адрес в памяти; словарь полей показывает всё.

## Новые термины

| Термин | Что значит |
|---|---|
| feature (объект слоя) | одна карточка слоя: значения полей и геометрия; в PyQGIS — `QgsFeature` |
| field (поле), атрибут объекта слоя | графа таблицы атрибутов слоя; не путать с атрибутом объекта Python |
| `getFeatures()` | раздача объектов слоя по одному; с запросом — только тех, что отвечают условию |
| `next()` | взять из раздачи следующий объект |
| `attributeMap()` | все поля объекта слоя словарём «поле → значение» |
| expression (выражение QGIS) | условие на языке QGIS: `"CODIGO_INE" = 33033`; поля в двойных кавычках, текст в одинарных |
| syntax error (ошибка в записи) | выражение написано не по правилам языка; QGIS ловит её сам |
| `QgsFeatureRequest` | бланк запроса к слою: какие объекты отдать |
| selection (выделение) | объекты, отмеченные в слое; на карте они жёлтые |
| set (множество) | набор значений без повторов; `set(...)` делает его из списка |
| код INE муниципалитета | пятизначный официальный код: две цифры провинции и три — номер муниципалитета |

## Возможные ошибки

**Цикл ничего не напечатал, а муниципалитет точно есть** — название в слое записано иначе (заглавными, с артиклем, на другом языке). Ищем по коду.

**`IndexError: list index out of range` в консоли, в строке с `[0]`** — в проекте нет слоя муниципалитетов. Скрипт поиска муниципалитета в том же случае останавливается сам, с причиной в сообщении: `ValueError: the project has no layer municipalities…`. В обоих случаях запускаем скрипт муниципалитетов и сохраняем проект.

**`TypeError: list indices must be integers or slices, not str`** — написали `found["CONCEJO"]` без `[0]`: сначала берём объект из списка, потом его поле.

**`ValueError: … 0 features with CODIGO_INE = …`** — такого кода в слое нет. Сверим код с таблицами INE: пять цифр, первые две — провинция.

**`ValueError: … no field …`** — опечатка в имени поля. Сообщение само перечисляет поля, которые есть.

**`SyntaxError` в строке с выражением** — перепутаны кавычки. Снаружи одинарные, имя поля внутри — в двойных.

## Проверьте на своих данных

Найдите свой муниципалитет: в скрипте поиска муниципалитета поменяйте одну строку, `municipality_code`, на его код INE. Если слой муниципалитетов взят с другой службы, поле с кодом может называться иначе: посмотрите имя поля в `fields().names()` и поменяйте `code_field`.

И обязательно посмотрите, какого типа там код. У первых девяти провинций код начинается с нуля: например, `01001`. Если поле числовое, этот ноль пропадёт, и код станет `1001`. Тогда в выражении пишите код без нуля и без кавычек. Если поле текстовое, код пишите целиком, с нулём, в одинарных кавычках: `'"CODIGO_INE" = \'01001\''`. Обратная черта перед кавычкой, `\'`, говорит Python, что это кавычка внутри строки, а не её конец.

## Три вопроса

1. Почему мы ищем Lena по коду, а не по названию?

:::{dropdown} Ответ
Название в разных источниках пишется по-разному: «Lena», «LENA», «LLENA». Код INE один и тот же в границах IDEAS, в переписи INE и в других официальных данных. По нему источники связываются без ошибок, а название мы печатаем, чтобы проверить глазами.
:::

2. Почему функция останавливается, если нашлось два объекта, а не берёт первый?

:::{dropdown} Ответ
Два объекта с одним кодом значат, что данные не такие, как мы думаем. Взять первый наугад — значит, возможно, посчитать не тот муниципалитет и не узнать об этом. Остановка с сообщением честнее.
:::

3. Почему в отчёт идёт код INE, а не номер объекта `id()`?

:::{dropdown} Ответ
Номер у слоя со службы — порядок, в котором QGIS получил объекты. В другом сеансе, после нового открытия проекта, у той же Lena он может оказаться другим. Код INE постоянный и одинаковый во всех источниках.
:::

## Три задания

1. Найдите проверочный муниципалитет, Cabrales, функцией `find_by_code`. Код INE у Cabrales — 33008. Скрипт поиска муниципалитета должен быть уже запущен: тогда функция и слой известны консоли.

:::{dropdown} Ответ
```python
cabrales = find_by_code(municipalities, "CODIGO_INE", 33008)
```

```python
cabrales["CONCEJO"], cabrales["CONCEYU"]
```

```
('CABRALES', 'CABRALES')
```

Та же функция, другой код — и никаких правок в коде функции. Так и должен работать инструмент: муниципалитет — это входные данные.
:::

2. Сделайте класс-бланк `Municipality` через `@dataclass` с графами `code` (целое), `name` и `name_ast` (текст) и заполните его для Lena из найденного объекта `municipality`. Как получить название Lena не заглавными, а как в обычном тексте?

:::{dropdown} Ответ
```python
from dataclasses import dataclass
```

```python
@dataclass
class Municipality:
    code: int
    name: str
    name_ast: str
```

```python
lena = Municipality(municipality["CODIGO_INE"], municipality["CONCEJO"], municipality["CONCEYU"])
```

```python
lena
```

```
Municipality(code=33033, name='LENA', name_ast='LLENA')
```

```python
lena.name.title()
```

```
'Lena'
```

Блок от `@dataclass` до последней графы вставляем в консоль целиком и после него нажимаем **Enter** ещё раз, на пустой строке. Метод строки `title()` делает первую букву каждого слова заглавной, остальные строчными. Для печати удобно, но для поиска не годится: у «Cangas de Onís» он сделает «Cangas De Onís».
:::

3. Сколько названий муниципалитетов в таблице 112 не совпадает с названиями IDEAS, даже если сравнивать всё заглавными? Соберите словарём названия IDEAS по кодам, множеством — названия из таблицы 112 и сравните.

:::{dropdown} Ответ
Названия IDEAS (после строки цикла нажимаем **Enter** ещё раз, на пустой строке):

```python
names_ideas = {}
```

```python
for feature in municipalities.getFeatures():
    names_ideas[feature["CODIGO_INE"]] = feature["CONCEJO"]
```

Названия таблицы 112 (таблица лежит в `data` рабочей папки). Запись в фигурных скобках `{… for … in …}` устроена как списковое выражение, только собирает она не список, а множество: каждое название попадает в него один раз, сколько бы строк таблицы его ни повторяло. Блок `with` вставляем в консоль целиком и после него тоже нажимаем **Enter** на пустой строке:

```python
import csv
```

```python
calls_file = Path(QgsProject.instance().homePath()) / "data" / "sepa_112_trees_powerlines_2012_2026.csv"
```

```python
with open(calls_file, encoding="utf-8-sig", newline="") as f:
    names_112 = {row["Concejo"] for row in csv.DictReader(f, delimiter=";")}
```

```python
len(names_112)
```

```
78
```

Сравним заглавными. Метод текста `upper()` отдаёт копию текста, в которой все буквы заглавные:

```python
upper_ideas = {name.upper() for name in names_ideas.values()}
```

```python
sorted(name for name in names_112 if name.upper() not in upper_ideas)
```

```
['Franco (El)', 'Regueras (Las)']
```

Два из 78. В таблице 112 артикль стоит в скобках после названия, а в IDEAS — впереди: «EL FRANCO», «LAS REGUERAS». Даже после выравнивания букв два названия не сходятся. Значит, связывать таблицу 112 с границами можно только через таблицу соответствия, проверенную руками. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
:::

## Источники

1. Ответы кода получены у нас 11.12.2026 в QGIS 4.4.0 (Python 3.12.11, macOS), служба WFS IDEAS — в тот же день.
2. QGIS Python API 4.4: `QgsFeature` (`attributes`, `attributeMap`, `id`, доступ к полю по имени), `QgsFeatureRequest` (`setFilterExpression`), `QgsVectorLayer` (`getFeatures`, `selectByExpression`, `selectByIds`, `selectedFeatureCount`, `removeSelection`). <https://qgis.org/pyqgis/4.4/core/QgsFeature.html> ; <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> ; <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>
3. PyQGIS Developer Cookbook, Expressions, Filtering and Calculating Values. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/expressions.html>
4. INE, Relación de municipios y sus códigos por provincias: код муниципалитета — пять цифр, две первые — провинция, три остальные — муниципалитет. <https://ine.es/daco/daco42/codmun/codmun00i.htm>
5. INE, Relación de municipios y sus códigos por provincias a 01-01-2026, файл diccionario26.xlsx: CPRO 33, CMUN 008 — Cabrales, CMUN 033 — Lena. <https://www.ine.es/daco/daco42/codmun/diccionario26.xlsx>
6. IDEAS, «Licencias y términos de uso»: CC BY 4.0. <https://ideas.asturias.es/licencias-terminos-uso>
