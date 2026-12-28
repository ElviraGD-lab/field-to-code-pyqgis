---
title: "Зона с запасом и первый файл результата"
---

## Где мы остановились

В проекте QGIS есть слой муниципалитетов: 78 объектов со службы IDEAS, в системе координат EPSG:25830. Мы умеем найти в нём Lena по коду INE и знаем её площадь. Но слой живёт на чужой службе: проект хранит только его адрес, и без интернета слоя нет. В папке `output` рабочей папки до сих пор пусто: ни одного результата мы ещё не сохранили.

Файлы и слои урока. Пять из них новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `municipalities` | **слой муниципалитетов** | слой в проекте QGIS, его данные приходят со службы IDEAS |
| `scripts/04_04_zones.py` | **скрипт зон** | новый скрипт: вырезает границу муниципалитета, строит зоны вокруг неё и сохраняет всё в файл |
| `output/boundary.gpkg` | **файл границ** | новый файл результата: три слоя в одном файле GeoPackage |
| слой `boundary` | **слой границы** | новый слой: граница одного муниципалитета, Lena |
| слой `zone_1km` | **слой зоны 1 км** | новый слой: граница, расширенная на 1 км |
| слой `zone_20km` | **слой зоны 20 км** | новый слой: граница, расширенная на 20 км |

## Подготовка: слой муниципалитетов и папка `output`

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**). В нижней строке консоли `>>>`:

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

**Если ответ `(False, 0)`**, служба не ответила. Проверим интернет и откроем проект заново.

Теперь папка для результатов:

```python
(Path(QgsProject.instance().homePath()) / "output").exists()
```

```
True
```

**Если ответ `False`**, создадим в рабочей папке `linereach_lena` пустую папку `output` обычным способом, мышкой, и спросим ещё раз.

## Что мы хотим узнать

В задании инструмента записано, где брать данные. Здания — внутри муниципалитета. Линии — внутри и ещё на километр вокруг: линия за границей может оказаться ближе к дому, чем линии внутри. Дороги и пожарные части — с запасом в 20 километров: ближайшая часть и самая быстрая дорога вполне могут лежать у соседей.

Значит, до любых линий и домов инструменту нужны три рамки: сама граница и две зоны вокруг неё. Мышкой это делается инструментом Buffer из панели Processing за минуту. Нам нужно, чтобы это делал код, и чтобы результат остался в файле на нашем диске, а не на чужой службе.

Сегодня мы научимся запускать из кода инструменты панели Processing. Это одно из главных умений всей книги: в панели сотни готовых инструментов, и каждый запускается одинаково. Новый код относится к слою QGIS, а не к ядру: он работает со слоями и геометрией.

Проверка урока:
- в `output` лежит файл границ `boundary.gpkg` с тремя слоями, в каждом один объект;
- зона 1 км содержит границу целиком, а её площадь лежит в пределах, которые мы посчитаем вручную до запуска;
- скрипт зон можно запустить второй раз, и ничего не задвоится.

## Данные урока

| Что | Источник | Версия | Система координат | Где взять |
|---|---|---|---|---|
| Граница Lena | слой муниципалитетов: Unidades Administrativas, служба WFS IDEAS, CC BY 4.0 | состояние службы в день урока | EPSG:25830 | уже в проекте QGIS |
| Запас 1 км и 20 км | задание инструмента, `docs/SPEC.md`, раздел 3 «Inputs» | наш файл | метры | папка инструмента `linereach` |

Расстояния считаем в EPSG:25830, в метрах. Растяжение этой проекции в Lena — 0,025 % длины: на километре это 25 сантиметров, на 20 километрах — 5 метров. Для рамки, внутри которой мы только отбираем данные, это ничего не меняет.

Подписи на картах и в таблицах этого урока ведут к владельцу данных: Administración del Principado de Asturias, <https://www.asturias.es/>.

## Картина урока: окно инструмента и его запись в коде

Вспомним, как Buffer запускается мышкой. Открываем окно инструмента. В нём поля: входной слой, расстояние, куда записать результат. Заполняем, нажимаем **Run**, получаем новый слой.

В коде то же самое, только окно записано словарём:

```
the Buffer window                      the same in code

Input layer   [ boundary     ]         {"INPUT":    boundary,
Distance      [ 1000         ]          "DISTANCE": 1000,
Buffered      [ memory layer ]          "OUTPUT":   "memory:"}

[ Run ]                                 processing.run("native:buffer", {...})

result: a new layer                     result: {"OUTPUT": <the new layer>}
```

Словарь нам знаком: пары «ключ → значение». Здесь ключ — имя поля окна, значение — то, что мы в это поле вписали. И ответ инструмента — тоже словарь: имя результата и сам результат.

Чтобы запустить любой инструмент, нужны три вещи:
1. **имя инструмента** для кода;
2. **имена его полей**: что он ждёт на входе и что отдаёт;
3. **запуск**: `processing.run`.

Дальше по кирпичикам: имя инструмента, его описание, запуск и ответ, зона, файл.

## Кирпичик 1. Как инструмент называется в коде

В панели инструмент называется Buffer. В коде у каждого инструмента есть своё короткое имя, **идентификатор**. Все инструменты записаны в одном списке QGIS, в **реестре** Processing [1]. Возьмём его:

```python
registry = QgsApplication.processingRegistry()
```

```python
len(registry.algorithms())
```

```
802
```

`QgsApplication` — сама запущенная программа QGIS. `processingRegistry()` возвращает реестр, а его метод `algorithms()` — список всех инструментов. В коде инструмент Processing называют **алгоритмом**. У нас их 802. Число зависит от установленных дополнений: в QGIS без дополнений их меньше, у нас 15 инструментов добавили два дополнения.

Пройдём по списку циклом и напечатаем те, у кого в идентификаторе есть слово `buffer` [2]. Цикл в консоли — блок: вторую и третью строку набираем со сдвигом, а после последней нажимаем **Enter** ещё раз, на пустой строке.

```python
for algorithm in registry.algorithms():
    if "buffer" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
gdal:buffervectors | Buffer vectors
gdal:onesidebuffer | One side buffer
grass:r.buffer | r.buffer
grass:r.buffer.lowmem | r.buffer.lowmem
grass:v.buffer | v.buffer
native:buffer | Buffer
native:bufferbym | Variable width buffer (by M value)
native:multiringconstantbuffer | Multi-ring buffer (constant distance)
native:singlesidedbuffer | Single sided buffer
native:taperedbuffer | Tapered buffers
native:wedgebuffers | Create wedge buffers
qgis:variabledistancebuffer | Variable distance buffer
```

Слово `in` между двумя текстами спрашивает: «есть ли первый текст внутри второго?» Метод `id()` отдаёт идентификатор, `displayName()` — название, как в панели.

Идентификатор состоит из двух частей через двоеточие: кто сделал инструмент и как он называется. `native` — инструменты самого QGIS, `gdal` и `grass` — инструменты других программ, которые QGIS умеет запускать. Наш — `native:buffer`.

Нам понадобятся ещё два инструмента. Один вырезает из слоя объекты по выражению, другой складывает несколько слоёв в один файл. Найдём их тем же способом:

```python
for algorithm in registry.algorithms():
    if "extract" in algorithm.id() and "expression" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
native:extractbyexpression | Extract by expression
```

```python
for algorithm in registry.algorithms():
    if "package" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
native:package | Package layers
```

## Кирпичик 2. Описание инструмента: какие у него поля

Имена полей окна в коде тоже свои. Их показывает функция `processing.algorithmHelp` [2]. Модуль `processing` консоль QGIS подключает сама.

```python
processing.algorithmHelp("native:buffer")
```

Ответ длинный. Вот его начало и строки, которые нужны нам; пропуски отмечены многоточием:

```
Buffer (native:buffer)

Computes a buffer area for all the features in an input layer, using a fixed or dynamic distance.
...
----------------
Input parameters
----------------

INPUT: Input layer

	Parameter type:	QgsProcessingParameterFeatureSource

	Accepted data types:
		- str: layer ID
		- str: layer name
		- str: layer source
		- QgsProcessingFeatureSourceDefinition
		- QgsProperty
		- QgsVectorLayer

DISTANCE: Distance

	Parameter type:	QgsProcessingParameterDistance

	Accepted data types:
		- int
		- float
		- QgsProperty

SEGMENTS: Segments
...
OUTPUT: Buffered

	Parameter type:	QgsProcessingParameterFeatureSink

	Accepted data types:
		- str: destination vector file, e.g. 'd:/test.shp'
		- str: 'memory:' to store result in temporary memory layer
...
----------------
Outputs
----------------

OUTPUT:  <QgsProcessingOutputVectorLayer>
	Buffered
```

Читается описание в три приёма:

1. **Input parameters** — поля окна. Слово заглавными буквами перед двоеточием (`INPUT`, `DISTANCE`, `OUTPUT`) — имя поля для кода, это и есть ключ словаря. После двоеточия — название поля, как в окне.
2. **Accepted data types** под каждым полем — что в него можно вписать. В `INPUT` годится сам слой, объект `QgsVectorLayer`. В `DISTANCE` — число. В `OUTPUT` — адрес файла или текст `'memory:'`: «результат не в файл, а во временный слой в памяти».
3. **Outputs** — что инструмент отдаёт. У Buffer один результат, под именем `OUTPUT`.

Полей у Buffer девять, а нужны нам три. У остальных есть значения по умолчанию, как у параметров функции: если поле не назвать, инструмент возьмёт своё значение. Например, `SEGMENTS` — сколькими отрезками рисовать четверть окружности на скруглениях, по умолчанию 5.

## Кирпичик 3. Запуск: словарь на входе, словарь на выходе

Начнём с вырезания Lena. У инструмента `native:extractbyexpression` три нужных нам поля: `INPUT` — слой, `EXPRESSION` — выражение на языке QGIS, `OUTPUT` — куда записать результат. Заполним окно словарём:

```python
parameters = {"INPUT": layer, "EXPRESSION": '"CODIGO_INE" = 33033', "OUTPUT": "memory:"}
```

Выражение то же, которым мы искали Lena: имя поля в двойных кавычках, число без кавычек, а вся строка выражения — в одинарных.

Нажимаем «Run»:

```python
result = processing.run("native:extractbyexpression", parameters)
```

`processing.run` получает два аргумента: идентификатор инструмента и словарь с полями [2]. Посмотрим, что вернулось:

```python
result
```

```
{'OUTPUT': <QgsVectorLayer: 'output' (memory)>}
```

```python
type(result)
```

```
<class 'dict'>
```

Ответ — словарь. В нём одна пара: ключ `'OUTPUT'`, как в разделе **Outputs** описания, а значение — слой. Достаём слой по ключу:

```python
boundary = result["OUTPUT"]
```

И сразу проверяем, как любой слой, созданный кодом:

```python
boundary.isValid(), boundary.featureCount(), boundary.crs().authid()
```

```
(True, 1, 'EPSG:25830')
```

```python
next(boundary.getFeatures())["CONCEJO"]
```

```
'LENA'
```

Слой получился, в нём один объект, и это Lena. Система координат та же, что у входного слоя.

Теперь две особенности этого слоя.

```python
boundary.name(), boundary.providerType()
```

```
('output', 'memory')
```

**Первая: слой живёт в памяти.** Провайдер `memory` значит, что у слоя нет файла. Закроем QGIS — слой исчезнет. Для промежуточного шага это удобно: диск не засоряется. Но результат, который должен остаться, нужно записать в файл, и это будет последний кирпичик.

**Вторая: слой называется `output`.** Имя ему дал инструмент, и у всех временных слоёв оно одинаковое. Дадим своё:

```python
boundary.setName("boundary")
```

```python
boundary.name()
```

```
'boundary'
```

Этот слой мы называем **слоем границы** до конца книги.

И ещё одно. В проект слой не попал: в списке слоёв QGIS его нет. `processing.run` отдаёт результат коду и ничего не добавляет на карту. Это как у наших функций: функция возвращает ответ, а что с ним делать, решает тот, кто её вызвал.

## Кирпичик 4. Зона: Buffer на 1 километр

Запускаем Buffer. Словарь впишем прямо в вызов, а из ответа сразу возьмём слой по ключу:

```python
zone = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": 1000, "OUTPUT": "memory:"})["OUTPUT"]
```

Строка читается слева направо: запусти Buffer с этими полями, из словаря-ответа возьми `"OUTPUT"`, запомни под именем `zone`. Расстояние — в единицах системы координат слоя. У EPSG:25830 это метры, значит, 1000 — один километр.

```python
zone.featureCount()
```

```
1
```

Один объект. Но правильный ли? Проверим тремя вопросами. Сначала достанем обе геометрии:

```python
boundary_geometry = next(boundary.getFeatures()).geometry()
```

```python
zone_geometry = next(zone.getFeatures()).geometry()
```

**Вопрос первый: зона больше границы?**

```python
boundary_geometry.area() / 1_000_000, zone_geometry.area() / 1_000_000
```

```
(318.35508793067146, 410.8970065571663)
```

Граница — 318,4 км², зона — 410,9 км². Больше.

**Вопрос второй: зона содержит границу целиком?** У геометрии есть метод `contains`, «содержит» [3]:

```python
zone_geometry.contains(boundary_geometry)
```

```
True
```

**Вопрос третий: площадь зоны — такая, какой должна быть?** Здесь нужна оценка, сделанная вручную. Представим, что мы обходим границу и везём рядом с собой рейку длиной 1 км, перпендикулярно границе, наружу. Рейка заметает полосу. Площадь полосы — примерно длина границы на ширину: периметр × 1 км. На выпуклых углах рейка поворачивается и заметает ещё сектор круга. У выпуклой фигуры все такие секторы складываются ровно в один круг радиусом 1 км. У изрезанной границы секторов больше, но там, где граница вогнута внутрь, полосы с двух сторон залива накладываются друг на друга, и это перекрытие отнимает не меньше, чем добавляют лишние секторы. Отсюда верхний предел:

```
zone_km2 <= boundary_km2 + perimeter_km * margin_km + pi * margin_km ** 2
```

- `boundary_km2` — площадь границы, км²;
- `perimeter_km` — периметр границы, км;
- `margin_km` — ширина запаса, км;
- `pi * margin_km ** 2` — площадь круга с радиусом, равным запасу; `**` в Python — возведение в степень.

Периметр Lena:

```python
boundary_geometry.length() / 1000
```

```
95.26091763360579
```

Считаем предел. Число π лежит в модуле `math` под именем `math.pi`; модуль `math` консоль QGIS тоже подключает сама.

```python
318.355 + 95.261 * 1 + math.pi * 1 ** 2
```

```
416.75759265358977
```

Зона должна быть больше 318,4 и не больше 416,8 км². У нас 410,9: в пределах, и ближе к верхнему, чем к нижнему. Так и должно быть при запасе в 1 км: на таком расстоянии заливы границы почти не перекрываются.

**Зачем третья проверка, если есть первые две.** Сделаем опечатку в имени поля: `DISTANSE` вместо `DISTANCE`.

```python
wrong = processing.run("native:buffer", {"INPUT": boundary, "DISTANSE": 1000, "OUTPUT": "memory:"})["OUTPUT"]
```

Ни ошибки, ни предупреждения. Посмотрим на площадь:

```python
next(wrong.getFeatures()).geometry().area() / 1_000_000
```

```
319.3071763902493
```

**Коротко:** поле с незнакомым именем `processing.run` молча пропускает, а для настоящего поля `DISTANCE` берёт значение по умолчанию, 10 метров.

Получилась зона шириной 10 метров вместо километра. Первые два вопроса она проходит: она больше границы и содержит её. Ловит её только третий: 319,3 км² формально лежит в пределах, но почти вплотную к нижнему, хотя при километре мы ждём около 411. Поэтому в скрипте мы напечатаем площадь зоны рядом с пределами, и глаз увидит, где она стоит.

| | С опечаткой `DISTANSE` | Правильно, `DISTANCE` |
|---|---|---|
| сообщение об ошибке | нет | нет |
| ширина зоны | 10 м (значение по умолчанию) | 1000 м |
| площадь | 319,3 км² | 410,9 км² |
| «больше границы», «содержит границу» | да | да |
| близко к ожидаемым 411 км² | нет | да |

Дадим зоне имя:

```python
zone.setName("zone_1km")
```

## Кирпичик 5. В файл: GeoPackage

Оба слоя пока в памяти. Запишем их в файл формата **GeoPackage**, с расширением `.gpkg`. Это один файл, в котором помещается много слоёв сразу, каждый под своим именем [4]. Нам это удобно: граница и зоны лежат вместе.

Адрес файла собираем от проекта QGIS:

```python
output_file = Path(QgsProject.instance().homePath()) / "output" / "boundary.gpkg"
```

```python
output_file.exists()
```

```
False
```

Файла ещё нет. Складывает слои в GeoPackage инструмент `native:package`. У него три нужных нам поля [5]:

| Поле | Что вписываем |
|---|---|
| `LAYERS` | список слоёв |
| `OUTPUT` | адрес файла, текстом |
| `OVERWRITE` | `True` — если файл уже есть, он сначала удаляется целиком и создаётся заново; `False` — слои дописываются в существующий файл |

Мы берём `False`. Что при этом происходит со слоем, имя которого в файле уже есть, документация не говорит [5]. Это мы проверим сами, когда запустим скрипт зон второй раз: если бы объекты дописывались в прежний слой, их стало бы в нём два.

```python
saved = processing.run("native:package", {"LAYERS": [boundary, zone], "OUTPUT": str(output_file), "OVERWRITE": False})
```

`str(output_file)` превращает адрес `Path` в обычный текст: поле `OUTPUT` ждёт текст. Слои в файле получают имена самих слоёв, `boundary` и `zone_1km`. Вот зачем мы давали слоям имена: два слоя с именем `output` в одном файле перепутались бы.

```python
output_file.exists()
```

```
True
```

Файл появился. Этот файл мы называем **файлом границ** до конца книги.

Теперь откроем слой из файла. Адрес слоя в GeoPackage — адрес файла, вертикальная черта и `layername=` с именем слоя. Провайдер — `ogr`: он читает файлы с векторными данными [6].

```python
from_file = QgsVectorLayer(f"{output_file}|layername=zone_1km", "zone_1km", "ogr")
```

```python
from_file.isValid(), from_file.featureCount(), from_file.providerType(), from_file.crs().authid()
```

```
(True, 1, 'ogr', 'EPSG:25830')
```

Слой открылся из файла: один объект, наша система координат. Этот слой уже не зависит ни от службы, ни от памяти.

## В файл скрипта

Соберём всё в скрипт зон. Что в нём нового по сравнению с консолью:

- **Запасы — словарь** `zone_margins_m`: имя слоя → запас в метрах. Зоны строит цикл по словарю. Понадобится третья зона — допишем в словарь одну пару.
- **Проверки стоят в самом скрипте** и останавливают его, если зона не содержит границу или её площадь вышла за пределы.
- **В конце скрипт кладёт слои из файла в проект**, если их там ещё нет. Порядок такой, чтобы сверху в списке слоёв оказалась граница, а большая зона — под ней.
- **Вверху три строки `import`.** Консоль QGIS 4.4 подключает `math`, `Path` и `processing` сама, но скрипт, в котором подключения записаны явно, не зависит от того, что и где подключено заранее.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `04_04_zones.py`. Это **скрипт зон**, так мы будем называть его до конца книги.

```python
# Boundary of one municipality and the zones around it, saved to output/boundary.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
# Margins: LineReach specification, section 3: lines 1 km, roads and fire stations 20 km.

import math
from pathlib import Path

import processing

# Take the data
municipality_code = 33033        # Lena
code_field = "CODIGO_INE"        # INE municipality code
zone_margins_m = {"zone_1km": 1000, "zone_20km": 20000}   # layer name -> margin in metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "boundary.gpkg"
layers = project.mapLayersByName("municipalities")

# Check the input
if not layers:
    raise ValueError("the project has no layer municipalities: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError("the layer municipalities did not load: check the internet connection")
if code_field not in municipalities.fields().names():
    raise ValueError(f"municipalities: no field {code_field}, the fields are {municipalities.fields().names()}")
if not output_file.parent.exists():
    raise ValueError(f"no folder {output_file.parent}: create the folder output in the workspace")
print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}")

# Select
boundary = processing.run("native:extractbyexpression", {
    "INPUT": municipalities,
    "EXPRESSION": f'"{code_field}" = {municipality_code}',
    "OUTPUT": "memory:",
})["OUTPUT"]
if boundary.featureCount() != 1:
    raise ValueError(f"{boundary.featureCount()} features with {code_field} = {municipality_code}, expected exactly 1")
boundary.setName("boundary")

# Calculate
zones = []                        # one zone layer per margin, in the same order
for zone_name, margin_m in zone_margins_m.items():
    zone = processing.run("native:buffer", {
        "INPUT": boundary,
        "DISTANCE": margin_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    zone.setName(zone_name)
    zones.append(zone)

# Check the result
boundary_feature = next(boundary.getFeatures())
boundary_geometry = boundary_feature.geometry()
boundary_km2 = boundary_geometry.area() / 1_000_000
perimeter_km = boundary_geometry.length() / 1000
print(f"boundary: {boundary_feature['CONCEJO']} ({municipality_code}), {boundary_km2:.1f} km2, perimeter {perimeter_km:.1f} km")
for zone in zones:
    margin_km = zone_margins_m[zone.name()] / 1000
    zone_geometry = next(zone.getFeatures()).geometry()
    zone_km2 = zone_geometry.area() / 1_000_000
    limit_km2 = boundary_km2 + perimeter_km * margin_km + math.pi * margin_km ** 2
    if not zone_geometry.contains(boundary_geometry):
        raise ValueError(f"{zone.name()} does not contain the boundary")
    if not boundary_km2 < zone_km2 <= limit_km2:
        raise ValueError(f"{zone.name()}: {zone_km2:.1f} km2 is outside the expected range, from {boundary_km2:.1f} to {limit_km2:.1f} km2")
    print(f"{zone.name()}: margin {margin_km} km, {zone_km2:.1f} km2, between {boundary_km2:.1f} and {limit_km2:.1f} km2")

# Save
processing.run("native:package", {
    "LAYERS": [boundary] + zones,
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layers {[layer.name() for layer in [boundary] + zones]}")

for layer_name in ["zone_20km", "zone_1km", "boundary"]:
    if project.mapLayersByName(layer_name):
        print(f"the project already has the layer {layer_name}: nothing to add")
    else:
        saved_layer = QgsVectorLayer(f"{output_file}|layername={layer_name}", layer_name, "ogr")
        if not saved_layer.isValid():
            raise ValueError(f"the layer {layer_name} did not open from {output_file.name}")
        project.addMapLayer(saved_layer)
        print(f"added to the project: {layer_name}, {saved_layer.featureCount()} feature, {saved_layer.crs().authid()}")
```

Строки, которые читаются не сразу:

| Строка | Что делает |
|---|---|
| `processing.run("...", {` … `})["OUTPUT"]` | словарь полей записан столбиком, по полю на строку; после закрывающих скобок из ответа берём слой по ключу |
| `f'"{code_field}" = {municipality_code}'` | выражение собирается из настроек: получается `"CODIGO_INE" = 33033` |
| `for zone_name, margin_m in zone_margins_m.items():` | по парам словаря: имя слоя и запас; каждая пара раскладывается по двум именам |
| `zone_margins_m[zone.name()]` | запас этой зоны находим в словаре по имени слоя |
| `if not boundary_km2 < zone_km2 <= limit_km2:` | двойное сравнение: площадь зоны больше площади границы и не больше предела; `not` — «если это не так» |
| `{zone_km2:.1f}` | число с одним знаком после запятой |
| `[boundary] + zones` | знак `+` склеивает два списка в один: граница и все зоны |
| `output_file.parent` | папка, в которой лежит файл: `output` |
| `output_file.name` | имя файла без папок: `boundary.gpkg` |

Проведём через цикл «Calculate» обе пары словаря:

| Проход | `zone_name` | `margin_m` | Что делает Buffer | `zones` после прохода |
|---|---|---|---|---|
| 1 | `"zone_1km"` | `1000` | граница + 1000 м | `[zone_1km]` |
| 2 | `"zone_20km"` | `20000` | граница + 20 000 м | `[zone_1km, zone_20km]` |

Обе зоны строятся от границы. Вторая не строится от первой: тогда вышло бы 21 км.

## Запускаем

Сохраняем скрипт зон (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
municipalities: 78 features, EPSG:25830
boundary: LENA (33033), 318.4 km2, perimeter 95.3 km
zone_1km: margin 1.0 km, 410.9 km2, between 318.4 and 416.8 km2
zone_20km: margin 20.0 km, 3118.5 km2, between 318.4 and 3480.2 km2
saved: boundary.gpkg, layers ['boundary', 'zone_1km', 'zone_20km']
added to the project: zone_20km, 1 feature, EPSG:25830
added to the project: zone_1km, 1 feature, EPSG:25830
added to the project: boundary, 1 feature, EPSG:25830
```

В списке слоёв появились три новых слоя, на карте — граница Lena и две рамки вокруг неё. Если большую зону не видно целиком, щёлкнем правой кнопкой по слою `zone_20km` и выберем **Zoom to Layer(s)**.

Запустим скрипт зон ещё раз. Первые пять строк те же, последние три другие:

```
the project already has the layer zone_20km: nothing to add
the project already has the layer zone_1km: nothing to add
the project already has the layer boundary: nothing to add
```

В проекте ничего не задвоилось. А что стало со слоями в файле границ? Откроем каждый слой из файла и посчитаем в нём объекты; имя `output_file` консоли после **Run Script** известно. После второй строки цикла нажимаем **Enter** ещё раз, на пустой строке.

```python
for layer_name in ["boundary", "zone_1km", "zone_20km"]:
    print(layer_name, QgsVectorLayer(f"{output_file}|layername={layer_name}", layer_name, "ogr").featureCount())
```

```
boundary 1
zone_1km 1
zone_20km 1
```

В каждом слое по-прежнему один объект: при `"OVERWRITE": False` слой с тем же именем заменяется новым, а не дополняется. Сохраним проект: **Project → Save**.

## Проверяем результат вторым способом

**Тот же буфер другой дорогой.** У геометрии есть свой метод `buffer`: расстояние и число отрезков на четверть окружности [3]. Инструмент Buffer по умолчанию берёт 5 отрезков. Если инструмент и метод считают одно и то же, площади совпадут. После **Run Script** имя `boundary_geometry` в консоли есть:

```python
boundary_geometry.buffer(1000, 5).area() / 1_000_000
```

```
410.8970065571663
```

```python
boundary_geometry.buffer(20000, 5).area() / 1_000_000
```

```
3118.490154516635
```

410,9 и 3118,5 км² — те же числа, что напечатал скрипт зон.

**Пределы, посчитанные до запуска.** Обе зоны лежат в своих пределах. Зона 20 км (3118,5) заметно ниже своего верхнего предела (3480,2), а зона 1 км почти достаёт до своего. Это понятно: при запасе в 20 км все заливы и изгибы границы шириной меньше 40 км перекрываются полосами с двух сторон, и зона сглаживается.

**Мышкой.** Включим привязку (**Project → Snapping Options…**, кнопка с магнитом, **All Layers**), затем инструмент **Measure Line** (**View → Measure → Measure Line**). В окне **Measure** выберем единицы **meters** и переключатель **Cartesian**: зону мы строили на плоскости, на ней и мерим. Щёлкнем по границе Lena на прямом участке, потом по краю слоя зоны 1 км точно напротив, и закончим правым щелчком.

```{figure} ../images/ch04-04-measure-1km.png
:alt: Окно Measure и линия измерения от границы Lena до края зоны 1 км: 1000,000 м. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Окно **Measure** и линия измерения от границы Lena до края зоны 1 км: 1000,000 м. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

По кратчайшему пути на прямом участке границы выходит 1000 м. Если второй щелчок попал не точно напротив, число будет больше: наискосок дальше.

У слоя зоны 20 км ровно 20 000 м мышкой не выходит. Причин две. Привязка ведёт линию от вершины к вершине, а это редко кратчайший путь. И сам край зоны на скруглениях проходит чуть ближе запаса: дугу инструмент рисует отрезками, а отрезок срезает дугу.

```{figure} ../images/ch04-04-measure-20km.png
:alt: Линия измерения от вершины на краю зоны 20 км до вершины границы Lena: 20 126,959 м. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Линия измерения от вершины на краю зоны 20 км до вершины границы Lena: 20 126,959 м. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Сколько срезает отрезок, посчитаем сами. Пять отрезков на четверть окружности — это 90° / 5 = 18° на каждый. Концы отрезка лежат на окружности, ровно на расстоянии запаса от угла границы. Середина отрезка к углу ближе: до неё запас, умноженный на косинус половины угла, то есть 9°. Функция `math.cos` ждёт угол в радианах, а градусы в радианы переводит `math.radians`:

```python
1000 * math.cos(math.radians(9))
```

```
987.6883405951378
```

При запасе 1000 м середина отрезка лежит в 987,7 м от угла: на 12 м, или на 1,2 %, ближе запаса.

Теперь измерим на самих зонах. Нужно самое короткое расстояние от границы до края зоны. Край полигона как линию отдаёт метод `convertToType`: ему говорят, в какой тип геометрии перевести, и `Qgis.GeometryType.Line` значит «линия». Зону берём ту же, что в первой проверке, `boundary_geometry.buffer(1000, 5)`:

```python
edge_1km = boundary_geometry.buffer(1000, 5).convertToType(Qgis.GeometryType.Line)
```

Метод `distance` отдаёт кратчайшее расстояние между двумя геометриями, в единицах их координат, у нас в метрах:

```python
boundary_geometry.distance(edge_1km)
```

```
973.5629463586273
```

То же для зоны 20 км:

```python
edge_20km = boundary_geometry.buffer(20000, 5).convertToType(Qgis.GeometryType.Line)
```

```python
boundary_geometry.distance(edge_20km)
```

```
19494.59597316987
```

В самом близком месте край зоны 1 км проходит в 974 м от границы, а край зоны 20 км — в 19 495 м. Это на 2,6 и 2,5 % ближе запаса: больше, чем 1,2 % из нашего расчёта. Значит, в этих местах отрезок стягивает дугу шире 18°. Какую именно, найдём обратным ходом: `math.acos` по косинусу отдаёт угол, а `math.degrees` переводит радианы в градусы.

```python
2 * math.degrees(math.acos(973.5629463586273 / 1000))
```

```
26.408006142413168
```

Около 26°. Причина в том, как буфер строится внутри. QGIS считает его библиотекой GEOS, а она на каждом выпуклом углу границы делит дугу скругления на целое число отрезков: угол, на который в этом месте поворачивает граница, делится на 18° и округляется до ближайшего целого [8]. Углу в 26,4° достаётся 26,4 / 18 ≈ 1,47, то есть один отрезок, а не два, и этот отрезок стягивает всю дугу. Один отрезок получают углы почти до 27°, дальше их уже два. Значит, самая широкая дуга под одним отрезком — 27°, и середина такого отрезка лежит от угла на расстоянии запаса, умноженного на косинус 13,5°:

```python
round(1000 * math.cos(math.radians(13.5)), 1)
```

```
972.4
```

При запасе 1000 м это 972,4 м: на скруглении отрезок может срезать до 2,8 % запаса. Наши 2,6 и 2,5 % — случай границы Lena, и в это правило они укладываются.

Для рамки, которой мы отбираем данные, этого достаточно. Точнее дугу делает поле `SEGMENTS`. Проверим на 30 отрезках на четверть окружности:

```python
edge_fine = boundary_geometry.buffer(20000, 30).convertToType(Qgis.GeometryType.Line)
```

```python
boundary_geometry.distance(edge_fine)
```

```
19987.978391726712
```

При 30 отрезках зона 20 км не дотягивает до запаса только на 12 м.

**Файл живёт без службы.** Закроем проект (**Project → Close**) и откроем `linereach_lena.qgz` снова. В консоли спросим имена всех слоёв проекта: `mapLayers()` отдаёт словарь слоёв проекта, а `values()` — сами слои.

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'municipalities', 'zone_1km', 'zone_20km']
```

Порядок имён в ответе может быть другим. Важно, что в списке есть `boundary`, `zone_1km` и `zone_20km`: три новых слоя теперь читаются из файла границ и откроются и без интернета.

## Записываем скачивание в реестр данных

Сегодня мы впервые сохранили у себя данные источника D1, границу со службы IDEAS. В реестре данных для этого дня оставлена таблица «Downloads». Откроем в VS Code папку инструмента `linereach`, файл `docs/DATA.md`, и заменим строку D1 в последней таблице. Вместо `<date>` пишем сегодняшнюю дату:

```markdown
| D1 | IDEAS WFS, `UnidadesAdministrativas:Concejos`; the boundary of the municipality is saved as `output/boundary.gpkg` in the workspace | the state of the service on the day of download | <date> | 78 municipalities, EPSG:25830; the file is not kept in this folder |
```

У службы нет даты версии, которую можно прочитать из слоя, поэтому честно пишем: состояние службы в день скачивания. Строку версии наверху файла тоже обновляем: `Version 0.2` и дата. Сохраняем файл.

## Это интересно

GeoPackage — открытый стандарт консорциума OGC. Сам стандарт описывает его как открытый, не зависящий от платформы, переносимый и самоописываемый формат для передачи геоданных [4]. Внутри это один файл базы данных SQLite: слои — таблицы, а в отдельных служебных таблицах записано, какие слои есть в файле и в какой они системе координат. Поэтому в одном `.gpkg` и лежат три наших слоя, а старому формату Shapefile на каждый слой нужно было несколько файлов с одинаковым именем.

## Секреты программиста

**Сначала описание, потом запуск.** `processing.algorithmHelp("...")` перед первым запуском нового инструмента: имена полей берём из описания, а не по памяти.

**Имя поля — буква в букву.** Незнакомое поле `processing.run` молча пропускает и берёт значение по умолчанию. Опечатка в имени поля не даёт ошибки, она даёт неверный результат.

**У результата инструмента спрашиваем число.** Сколько объектов, какая площадь, в каких пределах она должна лежать. Пределы считаем до запуска.

**Промежуточное — в память, итог — в файл.** `"memory:"` для шагов, которые нужны только следующему шагу. В файл идёт то, что должно остаться.

**Имя слою — сразу.** Временный слой называется `output`. Пока слой один, это не мешает; когда их три, без имён не разобраться, и в GeoPackage они лягут под этими именами.

## Новые термины

| Термин | Что значит |
|---|---|
| Processing | набор инструментов геообработки QGIS; из кода доступен через модуль `processing` |
| algorithm (алгоритм) | инструмент Processing, как его называют в коде |
| algorithm id (идентификатор алгоритма) | имя инструмента для кода: `native:buffer`; до двоеточия — кто его сделал |
| processing registry (реестр Processing) | список всех инструментов: `QgsApplication.processingRegistry()` |
| `processing.algorithmHelp` | описание инструмента: поля, что в них можно вписать, результаты |
| `processing.run` | запуск инструмента: идентификатор и словарь полей; ответ — словарь результатов |
| parameter (параметр алгоритма) | поле окна инструмента; в коде — ключ словаря: `INPUT`, `DISTANCE`, `OUTPUT` |
| memory layer (слой в памяти) | временный слой без файла, провайдер `memory`; исчезает при закрытии QGIS |
| buffer (буфер) | зона на заданном расстоянии вокруг геометрии |
| `contains` | метод геометрии: содержит ли она другую геометрию целиком |
| GeoPackage | формат `.gpkg`: один файл, в нём много слоёв |
| `ogr` | провайдер QGIS, который читает файлы с векторными данными |
| `math.pi` | число π из модуля `math` |
| `convertToType` | метод геометрии: перевести её в другой тип; из полигона в линию — получить его край |
| `distance` | метод геометрии: кратчайшее расстояние до другой геометрии |

## Возможные ошибки

Все сообщения — из QGIS 4.4 [7]; читаем их с последней строки.

**Опечатка в идентификаторе:**

```
_core.QgsProcessingException: Error: Algorithm native:bufer not found
```

Идентификатор сверяем со списком из реестра.

**В поле вписано не то.** Например, текст вместо числа в `DISTANCE`:

```
_core.QgsProcessingException: Unable to execute algorithm
Incorrect parameter value for DISTANCE
```

Последняя строка называет поле. Что в него можно вписать, смотрим в описании инструмента.

**Забыли поле `OUTPUT`:**

```
_core.QgsProcessingException: Unable to execute algorithm
Could not create destination layer for OUTPUT: no value specified for parameter
```

У `OUTPUT` нет значения по умолчанию: куда записать результат, говорим всегда.

**Во входе не слой.** Например, в `INPUT` вписан текст `"no such layer"`, а слоя с таким именем в проекте нет. В последней строке сообщения слова `no such layer` — это наш вписанный текст:

```
_core.QgsProcessingException: Unable to execute algorithm
Could not load source layer for INPUT: no such layer not found
```

**Опечатка в ключе ответа:**

```
KeyError: 'OUTPU'
```

Ответ — обычный словарь. Имя результата берём из раздела **Outputs** описания.

**Опечатка в имени поля** — ошибка тихая, сообщения нет. Зона строится со значением по умолчанию, 10 м. В скрипте зон её видно по строке с площадью: `319.3 km2` при пределах от 318.4 до 416.8 — почти на нижнем. Сверяем имена полей с описанием.

**`ValueError: no folder … output`** — в рабочей папке нет папки `output`. Создаём её и запускаем снова.

**`ValueError: the project has no layer municipalities…`** — сначала скрипт муниципалитетов, потом сохранить проект.

**Слой из файла не открылся (`isValid()` отвечает `False`)** — опечатка в имени слоя после `layername=`, или вместо вертикальной черты `|` стоит другой знак. Имена слоёв в файле — те, что были у слоёв при сохранении.

**Расстояние в градусах.** Если входной слой в системе координат с градусами, например EPSG:4326, то `DISTANCE: 1000` — это тысяча градусов. Перед буфером смотрим `crs().authid()`: у нас должна быть EPSG:25830.

## Проверьте на своих данных

В скрипте зон поменяйте одну строку, `municipality_code`, на код INE своего муниципалитета. Если слой муниципалитетов взят с другой службы, поменяйте и `code_field`, а система координат слоя должна быть в метрах. Посмотрите на строки с площадями: зона 1 км обычно лежит близко к верхнему пределу, зона 20 км — заметно ниже. Чем изрезаннее граница, тем дальше площадь зоны от верхнего предела. Имя файла `boundary.gpkg` не меняйте: он лежит в рабочей папке своего муниципалитета, и по папке видно, чья это граница.

## Три вопроса

1. Почему опечатка в идентификаторе инструмента останавливает код, а опечатка в имени поля нет? Что из этого следует?

:::{dropdown} Ответ
Инструмента с неизвестным идентификатором нет, и запускать нечего: `processing.run` останавливается с «Algorithm … not found». А словарь полей он читает по именам, которые знает: незнакомое имя пропускает, а для настоящего поля берёт значение по умолчанию. Запуск проходит, результат неверный. Поэтому имена полей берём из описания инструмента, а у результата всегда спрашиваем число, которое можно сравнить с ожидаемым.
:::

2. Зачем проверять площадь зоны по пределам, если мы уже проверили, что зона больше границы и содержит её?

:::{dropdown} Ответ
Первые две проверки проходит любая зона, даже шириной 10 метров. Они ловят грубую ошибку: зона не построилась или построилась не там. Пределы говорят, какой площадь должна быть при нашем запасе: при 1 км — около 411 км², чуть ниже верхнего предела 416,8. Зона в 319,3 км² формально в пределах, но стоит у нижнего, и по напечатанной строке это видно сразу.
:::

3. Чем слой в памяти отличается от слоя из файла границ, и почему в проект мы кладём второй?

:::{dropdown} Ответ
У слоя в памяти нет файла: он исчезает, когда закрывается QGIS, и проект не смог бы открыть его заново. Слой из файла границ читается с диска при каждом открытии проекта и не зависит ни от памяти, ни от службы. Поэтому промежуточные шаги держим в памяти, а в проект и в дальнейшую работу идёт то, что записано в файл.
:::

## Три задания

1. Постройте в консоли зону 5 км вокруг Lena и узнайте её площадь. До запуска посчитайте верхний предел. Скрипт зон должен быть уже запущен: тогда консоль знает слой `boundary`.

:::{dropdown} Ответ
Предел до запуска:

```python
round(318.355 + 95.261 * 5 + math.pi * 5 ** 2, 1)
```

```
873.2
```

Зона:

```python
zone_5km = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": 5000, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
round(next(zone_5km.getFeatures()).geometry().area() / 1_000_000, 1)
```

```
810.6
```

810,6 км²: больше границы (318,4) и меньше предела (873,2). От предела зона отстоит дальше, чем зона 1 км: при 5 км перекрывается больше изгибов границы. Чтобы зона попала в файл границ, в скрипте зон хватило бы дописать в словарь `zone_margins_m` пару `"zone_5km": 5000`.
:::

2. Площадь зоны 1 км мы считали на плоскости UTM. Какой она выйдет на эллипсоиде? Возьмите слой зоны 1 км из проекта и посчитайте обе площади.

:::{dropdown} Ответ
```python
zone_1km = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
zone_1km_geometry = next(zone_1km.getFeatures()).geometry()
```

```python
crs = zone_1km.crs()
```

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
```

```python
distance_area.setEllipsoid(crs.ellipsoidAcronym())
```

```
True
```

```python
round(zone_1km_geometry.area() / 1_000_000, 3), round(distance_area.measureArea(zone_1km_geometry) / 1_000_000, 3)
```

```
(410.897, 410.691)
```

На плоскости UTM — 410,897 км², на эллипсоиде — 410,691. Разница 0,2 км², те же 0,05 %, что у самой Lena: карта UTM здесь чуть растянута. `QgsDistanceArea` — измерение длин и площадей на эллипсоиде; эллипсоид берём у системы координат данных. Для рамки, которой мы отбираем данные, разница не важна, а для площади в отчёте брали бы эллипсоид.
:::

3. Запас для дорог — 20 км. Сколько минут занимают 20 км по дороге `primary` (80 км/ч), по улице `residential` (50 км/ч) и по грунтовой `track` (30 км/ч)? Посчитайте словарём и циклом.

:::{dropdown} Ответ
```python
speeds_kmh = {"primary": 80, "residential": 50, "track": 30}
```

```python
for road_class, speed_kmh in speeds_kmh.items():
    print(f"{road_class}: 20 km at {speed_kmh} km/h -> {20 / speed_kmh * 60:.0f} min")
```

```
primary: 20 km at 80 km/h -> 15 min
residential: 20 km at 50 km/h -> 24 min
track: 20 km at 30 km/h -> 40 min
```

После второй строки цикла нажимаем **Enter** ещё раз, на пустой строке. Длина, делённая на скорость, даёт часы, умножение на 60 — минуты; `:.0f` печатает число без знаков после запятой. По главной дороге 20 км — это четверть часа. Значит, запас в 20 км захватывает пожарные части примерно в 15 минутах езды от границы по хорошей дороге, и это нижний предел времени: по ограничениям скорости.
:::

## Источники

1. QGIS Python API 4.4, `QgsProcessingRegistry`: `algorithms`, `algorithmById`. <https://qgis.org/pyqgis/4.4/core/QgsProcessingRegistry.html>
2. QGIS User Guide 4.4, «Using processing algorithms from the console»: список алгоритмов из реестра, `processing.algorithmHelp`, `processing.run` со словарём параметров и словарём результатов, значение `'memory:'`. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/console.html> (открыто 12.12.2026).
3. QGIS Python API 4.4, `QgsGeometry`: `buffer`, `contains`, `area`, `length`. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
4. Open Geospatial Consortium, GeoPackage: открытый, не зависящий от платформы, переносимый, самоописываемый формат для передачи геоданных. <https://www.geopackage.org/> (открыто 12.12.2026).
5. QGIS User Guide 4.4, Processing algorithms: Package layers (параметр `OVERWRITE`), Buffer, Extract by expression. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/database.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorselection.html> (открыто 12.12.2026).
6. PyQGIS Developer Cookbook, Loading Layers: провайдер `ogr`, адрес слоя в GeoPackage с `|layername=`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/loadlayer.html> (открыто 12.12.2026).
7. Ответы кода и расстояния от края зон до границы получены у нас 12.12.2026 в QGIS 4.4.0 (Python 3.12.11, macOS), служба WFS IDEAS — в тот же день. LineReach, задание (`docs/SPEC.md`), раздел 3. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md> Ячейки, добавленные позже, выполнены там же 27.12.2026.
8. GEOS 3.15.0 (эта версия стоит в QGIS 4.4.0), исходный код построения буфера, файл `OffsetSegmentGenerator.cpp`, функция `addDirectedFillet`: число отрезков на углу — угол поворота, делённый на шаг (90° на число отрезков четверти окружности) и округлённый до целого. <https://github.com/libgeos/geos/blob/3.15.0/src/operation/buffer/OffsetSegmentGenerator.cpp> ; QGIS 4.4 считает буфер этой библиотекой: `QgsGeometry::buffer` вызывает `QgsGeos::buffer`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/geometry/qgsgeometry.cpp> (открыто 27 и 28.12.2026).
