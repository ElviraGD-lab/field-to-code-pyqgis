---
title: "Первый слой из веб-сервиса: муниципалитеты Asturias"
---

## Где мы остановились

Ядро LineReach умеет считать на числах: интервалы, запасы, время на отрезке дороги. Но карты в нём нет: ни одного слоя, ни одного дома. Сегодня в проект приходит первый настоящий слой — 78 муниципалитетов Asturias.

Файлы и слои урока. Два из них новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena` | **рабочая папка** | проект QGIS, данные и пробы для Lena |
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке |
| `scripts/04_01_municipalities.py` | **скрипт муниципалитетов** | новый скрипт: берёт муниципалитеты со службы и кладёт их в проект |
| слой `municipalities` | **слой муниципалитетов** | новый слой в проекте QGIS, данные которого приходят со службы IDEAS |

## Подготовка: проект открыт, интернет есть

Откроем в QGIS проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). Проверим, что консоль знает проект (ответы кода в этом уроке — наши [1]):

```python
QgsProject.instance().homePath()
```

```
'/Users/<name>/linereach_lena'
```

У каждого свой путь, но он должен кончаться на `linereach_lena`. **Если ответ — пустая строка `''`**, проект не открыт или не сохранён: откроем его (**Project → Open…**) и спросим ещё раз.

Слой придёт по интернету, поэтому нужна связь. Работает ли сама служба, проверим чуть ниже, когда будем искать её адрес.

## Что мы хотим узнать

Мышкой слой со службы добавляется за минуту. Нам нужно, чтобы это делал код: одинаково каждый раз, на любом компьютере, и чтобы он сам говорил, если что-то не пришло. Для этого надо понять три вещи:
- где в PyQGIS лежит то, что нам нужно;
- как прочитать документацию класса, чтобы узнать, что он умеет;
- где взять адрес слоя на веб-службе и как он устроен.

Проверка урока:
- в проекте есть слой муниципалитетов: 78 объектов в системе координат EPSG:25830;
- после сохранения и повторного открытия проекта слой на месте.

## Картина урока: склад, каталог и накладная

PyQGIS — большой склад. Склад разбит на отделы: в одном всё для расчётов, в другом всё для окна программы. Документация API — каталог склада: для каждого класса там сказано, как его получить и что он умеет. А веб-служба — другой склад, на другом конце интернета. Чтобы он отгрузил нам слой, нужна накладная: адрес склада, точное название товара и в каком виде его доставить. В QGIS такая накладная — строка адреса слоя.

Дальше по кирпичикам: отделы склада, каталог, адрес службы, накладная, сам слой.

## Кирпичик 1. Отделы склада: модули PyQGIS

Классы PyQGIS лежат в нескольких модулях [4]. Консоль QGIS при запуске уже подключила их все, поэтому их имена ей знакомы. Спросим у классов, из какого они модуля. Ответ печатаем через `print`: так он виден всегда, и в консоли, и в редакторе после **Run Script**. Каждую строку набираем в нижней строке консоли `>>>` отдельно и нажимаем **Enter**. Перед двумя классами стоит ещё строка `from … import …`. В консоли она ничего не меняет, ведь класс уже подключён, и консоль на неё ничего не отвечает. Мы пишем её, чтобы было видно, из какого модуля этот класс подключают в файле, который работает без консоли.

```python
print(QgsVectorLayer.__module__)
```

```
qgis._core
```

```python
print(QgsDistanceArea.__module__)
```

```
qgis._core
```

```python
from qgis.gui import QgsMapCanvas
```

```python
print(QgsMapCanvas.__module__)
```

```
qgis._gui
```

```python
from qgis.analysis import QgsNativeAlgorithms
```

```python
print(QgsNativeAlgorithms.__module__)
```

```
qgis._analysis
```

Подчёркивание в `qgis._core` значит, что это внутренняя часть: сам класс написан на C++, а подключаем мы его как `qgis.core`. Вот вся карта:

| Модуль | Что в нём | Пример |
|---|---|---|
| `qgis.core` | всё, что работает без окна: проект, слои, геометрия, системы координат, расчёты | `QgsProject`, `QgsVectorLayer`, `QgsDistanceArea` |
| `qgis.gui` | части окна QGIS: карта на экране, панели, инструменты мыши | `QgsMapCanvas` |
| `qgis.analysis` | алгоритмы анализа, среди них анализ сети дорог | `QgsNativeAlgorithms` |
| `processing` | запуск из кода инструментов панели **Processing Toolbox** | `processing.run` |
| `iface` | не модуль, а объект: само открытое окно QGIS; есть только внутри запущенной программы | по документации, класс `QgisInterface` из `qgis.gui` [4] |

Для нас важна граница между первой строкой и остальными. Расчёты LineReach будем писать на `qgis.core`: такой код работает и без окна, например при проверке на другом компьютере. Окно (`qgis.gui`, `iface`) понадобится только там, где нужно что-то показать.

## Кирпичик 2. Каталог: как читать документацию класса

Откроем в браузере страницу класса `QgsVectorLayer`: <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html> [2]. Страница большая, но читается в три приёма.

1. **Bases** — от каких классов этот класс произошёл. Первым там стоит `QgsMapLayer`, общий бланк для всех слоёв: и векторных, и растровых. Методы `name()`, `crs()`, `extent()`, `isValid()` описаны у него, и векторный слой их унаследовал [2]. Если метода не видно на странице класса, ищем на странице родителя.
2. **Конструктор** `__init__` — как заполнить лист. У векторного слоя он такой:

   ```
   __init__(path: str | None = '', baseName: str | None = '', providerLib: str | None = '', options: QgsVectorLayer.LayerOptions = QgsVectorLayer.LayerOptions())
   ```

   Три главных параметра: `path` — где данные, `baseName` — имя слоя в списке слоёв, `providerLib` — **провайдер**, то есть кто эти данные читает [2]. Это те же три графы, что у слоя в памяти: `QgsVectorLayer("Point?crs=EPSG:25830", "test points", "memory")`.
3. **Methods** — правила бланка, каждое со своим ответом. `featureCount()` возвращает число объектов, `fields()` — поля, `providerType()` — имя провайдера.

## Кирпичик 3. Где взять адрес службы

**WFS** (Web Feature Service) — общий стандарт, по которому веб-служба отдаёт векторные объекты вместе с их полями [7]. Муниципалитеты Asturias отдаёт служба геопортала Principado de Asturias, IDEAS. Её адрес найдём сами, на самом геопортале.

1. Откроем в браузере <https://ideas.asturias.es>.
2. В меню выберем **Servicios web**: там список всех служб IDEAS [5].
3. В фильтре **Tipo de servicio** выберем **WFS**. Нам нужны сами объекты с полями, а их отдают службы WFS.
4. В поиске наберём **Unidades Administrativas**. Найдётся служба **«Unidades Administrativas - WFS»**, а у неё ссылка на каталог службы:

   ```
   https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer?request=GetCapabilities&service=WFS
   ```

5. Откроем эту ссылку. Это **каталог службы**: длинная страница текста в формате XML со списком слоёв, которые служба отдаёт. В ней есть строки `UnidadesAdministrativas:Asturias`, `UnidadesAdministrativas:Concejos` и `UnidadesAdministrativas:Localidades`. Нам нужны муниципалитеты, то есть `UnidadesAdministrativas:Concejos`. **Если страница не открылась**, нет интернета или служба временно не работает. Тогда урок отложим: без ответа службы слоя не будет.
6. Адрес службы для кода — часть ссылки только до знака `?`:

   ```
   https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer
   ```

   До `?` стоит адрес самой службы. После `?` — вопрос к ней: «пришли каталог» (`request=GetCapabilities`). Нужные вопросы QGIS задаёт службе сам, поэтому в коде нам нужен только адрес.

## Кирпичик 4. Накладная: адрес слоя на службе WFS

Адрес слоя для провайдера `WFS` собирается из пар `ключ='значение'` [3]. Соберём его по частям:

```python
url = "https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer"
```

```python
uri = f"url='{url}' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'"
```

```python
print(uri)
```

```
url='https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'
```

| Ключ | Что значит |
|---|---|
| `url` | адрес службы, часть ссылки до `?` |
| `typename` | какой слой взять, точно как в каталоге службы: `UnidadesAdministrativas:Concejos` |
| `srsname` | в какой системе координат прислать объекты; EPSG:25830 — наша, в метрах |
| `version` | версия стандарта WFS, на которой говорим со службой |

Строка `uri` взята в двойные кавычки, а значения внутри — в одинарные. Так одни кавычки не путаются с другими.

## Кирпичик 5. Слой: создать и проверить

```python
municipalities = QgsVectorLayer(uri, "municipalities", "WFS")
```

Первым делом спросим, получился ли слой:

```python
municipalities.isValid()
```

```
True
```

```python
municipalities.providerType()
```

```
'WFS'
```

```python
municipalities.featureCount()
```

```
78
```

```python
municipalities.crs().authid()
```

```
'EPSG:25830'
```

```python
municipalities.fields().names()
```

```
['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
```

```python
QgsWkbTypes.displayString(municipalities.wkbType())
```

```
'MultiPolygon'
```

78 объектов, наша система координат, шесть полей. Среди полей — код INE (`CODIGO_INE`) и название на двух языках: `CONCEJO` по-испански, `CONCEYU` по-астурийски. Тип геометрии — мультиполигон: у муниципалитета может быть несколько отдельных частей. `wkbType()` отдаёт тип геометрии слоя кодом, а `QgsWkbTypes.displayString` переводит этот код в слово.

Почему `isValid()` первым? Посмотрим, что будет с ошибкой в одной букве: `Concejo` вместо `Concejos`. Метод текста `replace` отдаёт копию текста, в которой первое слово заменено вторым: так мы получаем адрес с опечаткой, не набирая его заново.

```python
wrong = QgsVectorLayer(uri.replace("Concejos", "Concejo"), "wrong", "WFS")
```

```python
wrong.isValid()
```

```
False
```

```python
wrong.featureCount()
```

```
0
```

Ни сообщения, ни остановки. Испорченный слой просто отвечает «ноль объектов», и это легко принять за пустые данные. Поэтому правило такое: каждый слой, созданный кодом, сразу проверяем через `isValid()`, и если ответ `False`, останавливаемся сами.

## В файл

Теперь то же самое — скриптом, который кладёт слой в проект. Откроем в редакторе консоли новый файл (**New Editor**), впишем текст ниже и сохраним в `scripts` рабочей папки под именем `04_01_municipalities.py`. Это **скрипт муниципалитетов**, так мы будем называть его до конца книги.

Скрипт сначала проверяет, нет ли уже в проекте слоя с таким именем: если запустить его второй раз, двух одинаковых слоёв не появится.

```python
# Load the municipalities of Asturias from the IDEAS web service (WFS)
# and add them to the open QGIS project.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).

# Take the data
url = "https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer"
uri = f"url='{url}' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'"
layer_name = "municipalities"
project = QgsProject.instance()

if project.mapLayersByName(layer_name):
    print(f"the project already has the layer {layer_name}: nothing to add")
else:
    municipalities = QgsVectorLayer(uri, layer_name, "WFS")

    # Check the input
    if not municipalities.isValid():
        raise ValueError(f"the layer {layer_name} did not load: check the internet connection and the address {url}")

    # Check the result
    print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}, provider {municipalities.providerType()}")
    print(f"fields: {municipalities.fields().names()}")

    # Save
    project.addMapLayer(municipalities)
    print("added to the project: save the project to keep it")
```

| Строка | Что делает |
|---|---|
| `project.mapLayersByName(layer_name)` | список слоёв проекта с таким именем; пустой список для `if` — то же, что «нет» |
| `raise ValueError(...)` | если слой не получился, останавливаемся с понятной причиной, а не идём дальше с пустым слоем |
| `project.addMapLayer(municipalities)` | кладём слой в проект; он появляется в списке слоёв и на карте |

## Запускаем

Сохраняем скрипт (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**. Ответ приходит не сразу: QGIS ждёт службу.

```
municipalities: 78 features, EPSG:25830, provider WFS
fields: ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
added to the project: save the project to keep it
```

На карте появились границы муниципалитетов. Если их не видно целиком, щёлкнем правой кнопкой по слою `municipalities` в списке слоёв и выберем **Zoom to Layer(s)**.

Запустим скрипт ещё раз:

```
the project already has the layer municipalities: nothing to add
```

Второго слоя нет, как и задумано. Теперь сохраним проект: **Project → Save** (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux, когда активно окно карты).

## Проверяем результат вторым способом

**Слой живёт в проекте.** Закроем проект (**Project → Close**) и откроем `linereach_lena.qgz` снова. В консоли:

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

Проект запомнил не сами объекты, а накладную, адрес слоя. При каждом открытии QGIS снова спрашивает службу. Поэтому без интернета этот слой не откроется. Позже мы сохраним с него копию в файл.

**78 — тем же числом, но из другого источника.** В таблице 112 мы сами насчитали 78 муниципалитетов. Служба IDEAS дала 78 объектов. Два разных ведомства, один счёт.

**Метры, а не градусы.** Метод `extent()` отдаёт охват слоя: прямоугольник, в который слой вписан. У прямоугольника есть ширина, `width()`, и высота, `height()`, в единицах координат слоя. Охват слоя в километрах:

```python
layer.extent().width() / 1000, layer.extent().height() / 1000
```

```
(222.12859949272726, 98.84804893091228)
```

Около 222 на 99 километров. Это рамка, в которую служба вписывает слой, с небольшим запасом вокруг Asturias. Главное, что число в километрах, а не в долях градуса: координаты действительно пришли в метрах, в EPSG:25830.

**Глазами.** Щёлкнем правой кнопкой по слою → **Open Attribute Table**. В заголовке окна указано общее число объектов: 78.

## Данные урока

Unidades Administrativas, служба WFS IDEAS, Principado de Asturias. Лицензия CC BY 4.0: использовать можно для любых целей, с подписью источника [6]. Подпись под картой или таблицей: «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)».

Владелец данных — Administración del Principado de Asturias, <https://www.asturias.es/>.

## Это интересно

Служба, с которой мы сегодня взяли слой, — часть инфраструктуры пространственных данных Asturias, IDEAS. Такие службы по общим стандартам ведут государственные ведомства по всей Европе, поэтому один и тот же код с другим `url` и `typename` возьмёт слой у другой службы. В «Проверьте на своих данных» — как найти своё.

## Секреты программиста

**Сначала `isValid()`.** Слой, который не загрузился, не останавливает код, а отвечает пустотой. Проверка `isValid()` сразу после создания — дешёвая страховка от часа поисков.

**Скрипт, который можно запускать много раз.** Если повторный запуск ничего не портит (не создаёт второй слой, не затирает работу), скриптом пользоваться спокойно. Это стоит закладывать с первой строки.

**Каталог службы раньше кода.** Адрес службы и имя `typename` берём с геопортала и из каталога службы (`GetCapabilities`), а не по памяти. Одна буква — и слой не загрузится.

**Когда сомневаемся — `print`.** Если консоль на выражение ничего не ответила, напечатаем его через `print(...)`: ответ будет виден и в консоли, и в редакторе.

## Новые термины

| Термин | Что значит |
|---|---|
| WFS (Web Feature Service) | стандарт, по которому веб-служба отдаёт векторные объекты с их полями |
| GetCapabilities | запрос к службе: «какие у тебя слои»; ответ — каталог службы |
| каталог службы | ответ на GetCapabilities: список слоёв службы, их имена и системы координат |
| `typename` | имя слоя на службе WFS, как в её каталоге |
| URI (адрес слоя) | строка, по которой провайдер находит данные слоя |
| provider (провайдер данных) | часть QGIS, которая читает данные слоя: `WFS`, `memory`, `ogr` |
| `isValid()` | ответ слоя: загрузился ли он |
| base class (родительский класс) | класс, от которого произошёл другой и чьи методы он унаследовал: `QgsMapLayer` для `QgsVectorLayer` |
| `iface` | объект открытого окна QGIS |

## Возможные ошибки

**Консоль ничего не ответила на выражение**, например на `QgsMapCanvas.__module__`. Строку набрали в редакторе, а не в нижней строке консоли `>>>`, или вставили две строки одной ячейкой. Наберём строки по одной в строке `>>>` или напечатаем ответ через `print(...)`.

**`ValueError: the layer municipalities did not load…`** — `isValid()` ответил `False`. Причины по порядку: нет интернета; опечатка в `typename` (сверим с каталогом службы); служба временно не работает (каталог в браузере не открывается).

**В `url` попал хвост `?request=GetCapabilities&service=WFS`** — адрес скопировали целиком. В `url` оставляем только часть до `?`.

**`SyntaxError` в строке `uri`** — перепутаны кавычки. Снаружи двойные, внутри у каждого значения одинарные.

**`NameError: name 'municipalities' is not defined`** в консоли после **Run Script** — скрипт нашёл слой в проекте и новый не создавал. Берём слой из проекта: `QgsProject.instance().mapLayersByName("municipalities")[0]`.

**Два слоя `municipalities` в проекте** — слой добавляли руками в консоли, `addMapLayer` два раза. Лишний удалим правой кнопкой → **Remove Layer…**; скрипт сам такого не делает.

**После открытия проекта слой с жёлтым треугольником или пустой** — нет связи со службой. Проверим интернет и откроем проект снова.

## Проверьте на своих данных

Для другого региона Испании нужна своя служба. Национальный каталог служб — геопортал IDEE (https://www.idee.es): там по каждому региону есть службы WFS. Найдите службу административных единиц своего региона, откройте её каталог (`GetCapabilities`), найдите слой муниципалитетов и поменяйте в скрипте `url` и `typename`. Если служба не отдаёт EPSG:25830, `srsname` пишите таким, какой есть в каталоге, а перевод в нашу систему мы сделаем позже, кодом. И всегда смотрите лицензию службы до первого запуска.

## Три вопроса

1. Почему расчёты LineReach лучше писать на `qgis.core`, а не на `iface`?

:::{dropdown} Ответ
`qgis.core` работает без окна программы. Такой код можно запустить на другом компьютере, в проверке, внутри модуля. `iface` есть только в открытом окне QGIS.
:::

2. На странице `QgsVectorLayer` не видно метода `name()`. Откуда он у слоя?

:::{dropdown} Ответ
Он описан у родительского класса `QgsMapLayer`, который стоит в **Bases**. Векторный слой унаследовал его вместе с `crs()`, `extent()` и `isValid()`.
:::

3. Что сохраняется в проекте, когда мы добавили слой со службы: объекты или что-то другое? Что из этого следует?

:::{dropdown} Ответ
Сохраняется адрес слоя, а объекты QGIS заново берёт у службы при каждом открытии проекта. Значит, без интернета слоя не будет, и для расчёта нужна будет своя копия в файле.
:::

## Три задания

1. Служба отдаёт ещё слой `UnidadesAdministrativas:Asturias`. Создайте его в консоли под именем `region` и узнайте: загрузился ли он, сколько в нём объектов, какие поля, какой тип геометрии.

:::{dropdown} Ответ
```python
region = QgsVectorLayer(f"url='{url}' typename='UnidadesAdministrativas:Asturias' srsname='EPSG:25830' version='2.0.0'", "region", "WFS")
```

```python
region.isValid(), region.featureCount()
```

```
(True, 1)
```

```python
region.fields().names()
```

```
['objectid', 'st_area_shape_', 'st_length_shape_']
```

```python
QgsWkbTypes.displayString(region.wkbType())
```

```
'MultiPolygon'
```

Один объект — вся Asturias. Поля здесь записаны маленькими буквами, а у муниципалитетов — большими: у каждого слоя службы свои привычки, поэтому имена полей всегда смотрим, а не угадываем. Если консоль не знает `url`, впишем сначала строку `url = ...` из кирпичика 4.
:::

2. Адрес слоя собирается всегда по одной схеме. Сделайте для него класс-бланк `ServiceLayer` через `@dataclass`: графы `url`, `typename` и `crs` со значением по умолчанию `"EPSG:25830"`, метод `uri()` возвращает готовую строку адреса. Проверьте, что слой по нему даёт 78 объектов.

:::{dropdown} Ответ
```python
from dataclasses import dataclass
```

```python
@dataclass
class ServiceLayer:
    url: str
    typename: str
    crs: str = "EPSG:25830"
    def uri(self) -> str:
        return f"url='{self.url}' typename='{self.typename}' srsname='{self.crs}' version='2.0.0'"
```

```python
concejos = ServiceLayer(url, "UnidadesAdministrativas:Concejos")
```

```python
concejos
```

```
ServiceLayer(url='https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer', typename='UnidadesAdministrativas:Concejos', crs='EPSG:25830')
```

```python
QgsVectorLayer(concejos.uri(), "municipalities", "WFS").featureCount()
```

```
78
```

Блок от `@dataclass` до строки с `return` вставляем в консоль целиком и после него нажимаем **Enter** ещё раз, на пустой строке. Графа со значением по умолчанию стоит последней. Так же и у функций: параметры со значением по умолчанию идут после обязательных.
:::

3. Словарём и циклом: для трёх слоёв службы (`region` — `Asturias`, `municipalities` — `Concejos`, `localities` — `Localidades`) напечатайте одной строкой на слой: загрузился ли он, сколько в нём объектов, тип геометрии. Класс `ServiceLayer` из прошлого задания должен быть уже в консоли.

:::{dropdown} Ответ
```python
typenames = {"region": "UnidadesAdministrativas:Asturias", "municipalities": "UnidadesAdministrativas:Concejos", "localities": "UnidadesAdministrativas:Localidades"}
```

```python
for name, typename in typenames.items():
    layer = QgsVectorLayer(ServiceLayer(url, typename).uri(), name, "WFS")
    print(name, layer.isValid(), layer.featureCount(), QgsWkbTypes.displayString(layer.wkbType()))
```

```
region True 1 MultiPolygon
municipalities True 78 MultiPolygon
localities True 6663 Point
```

После последней строки цикла нажимаем **Enter** ещё раз, на пустой строке. Населённые пункты служба отдаёт точками, их 6663. Цикл ничего не добавил в проект: слои созданы только в консоли.
:::

## Источники

1. Ответы кода получены у нас 10.12.2026 в QGIS 4.4.0 (Python 3.12.11, macOS), служба WFS IDEAS — в тот же день.
2. QGIS Python API 4.4, класс `QgsVectorLayer`: Bases, конструктор `__init__`, методы. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>; родительский класс `QgsMapLayer`: <https://qgis.org/pyqgis/4.4/core/QgsMapLayer.html>
3. PyQGIS Developer Cookbook, Loading Layers: векторные слои, провайдеры `WFS` и `memory`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/loadlayer.html>
4. QGIS Python API 4.4, главная страница: модули `core`, `gui`, `analysis`; класс `QgisInterface`. <https://qgis.org/pyqgis/4.4/> ; <https://qgis.org/pyqgis/4.4/gui/QgisInterface.html>
5. IDEAS, Infraestructura de Datos Espaciales de Asturias, «Servicios web»: служба «Unidades Administrativas - WFS» и ссылка на её каталог. <https://ideas.asturias.es/recursos-y-productos/servicios-web> ; каталог службы: <https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer?request=GetCapabilities&service=WFS>
6. IDEAS, «Licencias y términos de uso»: CC BY 4.0 и слова подписи «Origen de los datos: Administración del Principado de Asturias». <https://ideas.asturias.es/licencias-terminos-uso> (открыто 14.12.2026).
7. Open Geospatial Consortium, Web Feature Service (WFS) Standard. <https://www.ogc.org/standards/wfs/>
