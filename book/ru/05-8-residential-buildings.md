---
title: "Жилые здания кадастра"
---

## Где мы остановились

У нас есть граница Lena, две зоны вокруг неё и три карты линий в зоне 1 км: BTN, OpenStreetMap и IDEAS. Карты сравнены между собой, в том числе по классам напряжения. Но вопрос инструмента звучит так: какие жилые дома стоят близко к линиям. Линии у нас есть, а домов пока нет ни одного.

Правило, по которому инструмент узнаёт жилой дом, записано в задании давно. Дома мы берём из кадастра, и жилым считаем здание, у которого в поле `currentUse` (основное использование) стоит `1_residential`. Здания с пустым полем не берём. Считаем не здания, а жилища, то есть квартиры и отдельные дома: их число кадастр записывает у каждого здания. Тогда же мы договорились, что у правила есть цена. Жильё бывает и в зданиях с другим основным использованием, например квартира над магазином. Наше правило таких жилищ не увидит, и сколько их, мы узнаем только по самим данным. Сегодня данные кадастра придут к нам, и мы это посчитаем.

Файлы и слои урока. Четыре имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `boundary` | **слой границы** | граница Lena, из файла границ `output/boundary.gpkg` |
| `data/A.ES.SDGC.BU.33033.zip` | **архив кадастра** | новый: скачанный архив зданий Lena, как его раздаёт кадастр |
| `scripts/05_08_buildings.py` | **скрипт зданий** | новый скрипт: берёт здания из архива кадастра, оставляет жилые и сохраняет |
| `output/buildings.gpkg` | **файл зданий** | новый файл результата |
| слой `residential_buildings` | **слой жилых зданий** | новый слой: жилые здания Lena с числом жилищ |

В папке инструмента `linereach` сегодня меняются два документа: реестр данных `docs/DATA.md` и допущения `docs/ASSUMPTIONS.md`.

## Подготовка: слой границы и место для архива

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Сегодня нужен `boundary`.

**Если `boundary` в списке нет**, откроем в редакторе скрипт зон `scripts/04_04_zones.py`, нажмём **Run Script** и сохраним проект.

Архив кадастра ляжет в папку `data` рабочей папки, туда же, где лежат файл BTN и файл OpenStreetMap.

## Что мы хотим узнать

Сколько в Lena жилых зданий и жилищ по нашему правилу, сколько жилищ правило теряет и все ли здания кадастра Lena лежат внутри нашей границы.

Картина урока в трёх шагах:

```
cadastre archive (ZIP)          layer of buildings              residential buildings

3 GML files, as published  ->   5155 buildings, every use  ->   currentUse = '1_residential'
                                currentUse, dwellings            dwellings kept
           open inside the ZIP            count by use, check the rule
```

1. **Открыть.** Архив кадастра — это ZIP с несколькими файлами. Нам нужен один из них, и открыть его можно прямо внутри архива.
2. **Посчитать.** Сколько зданий каждого использования и сколько в них жилищ. Из этого сразу видно, что наше правило берёт и что теряет.
3. **Сверить с границей.** Здания приходят от кадастра, граница — из другого источника. Посмотрим, где они не сходятся.

Новый код относится к слою QGIS: он работает со слоем, полями и геометрией. Ядро сегодня не меняется.

Проверка урока: число жилых зданий в сохранённом слое и число жилищ в нём совпадают с тем, что посчитано по всем зданиям, а здания, сложенные по всем видам использования, дают число зданий во всём файле.

## Данные урока

| Что | Источник | Версия | Система координат | Где взять |
|---|---|---|---|---|
| Здания Lena: контур, использование, число жилищ | Dirección General del Catastro, набор INSPIRE Buildings | выпуск от 21.08.2026 | EPSG:25830 | служба скачивания кадастра, скачиваем ниже |
| Граница Lena | слой границы из файла границ | наш файл | EPSG:25830 | уже в проекте QGIS |

Условия кадастра стоят в реестре данных. Для нас важны три: результаты показывать можно, исходные файлы раздавать нельзя никаким способом, и наш результат нельзя называть «información catastral» [2]. Сама лицензия подписи не требует, но в ленте ATOM у каждого набора записано условие: упоминать Dirección General del Catastro как автора и владельца информации [10]. Поэтому мы называем источник так, чтобы было видно, что это наш результат из данных кадастра:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
```

### Скачиваем архив

Кадастр раздаёт здания по стандарту INSPIRE через службу скачивания. Каждый файл — один муниципалитет, а списки файлов собраны по территориальным офисам кадастра [1]. Список — это лента ATOM, обычный файл XML: в нём у каждого муниципалитета есть название, дата и адрес архива.

Лента офиса 33 (Oviedo), куда входит Lena, лежит по адресу:

<https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml>

Число `33` в адресе — номер офиса; у офиса Oviedo он совпадает с номером провинции. Открываем этот адрес в браузере. Браузер покажет текст с метками в угловых скобках: так выглядит XML. Ищем в нём Lena (**Cmd+F** на macOS, **Ctrl+F** на Windows и Linux) по коду `33033`. У Lena код в ленте кадастра совпадает с кодом INE, по которому мы искали её границу. Так бывает не всегда: Oviedo (код INE 33044) записан в ленте как `33900-OVIEDO` [10].

У Lena в ленте три строки, которые нам нужны:

| Метка | Что в ней | У Lena |
|---|---|---|
| `<title>` | код и название муниципалитета | `33033-LENA buildings` |
| `<link ... href="...">` | адрес архива | `https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/33/33033-LENA/A.ES.SDGC.BU.33033.zip` |
| `<updated>` | дата выпуска данных | `2026-08-21T00:00:00Z` |

Дата в `<updated>` и есть версия данных, которую мы запишем в реестр: 21 августа 2026 года. Копируем адрес архива из `href`, без кавычек, вставляем в адресную строку браузера и нажимаем **Enter**. Скачается файл `A.ES.SDGC.BU.33033.zip`.

**Архив не распаковываем.** Кладём его как есть в папку `data` рабочей папки. Этот файл мы называем **архивом кадастра** до конца книги.

**macOS, Safari:** Safari может сам распаковать архив сразу после скачивания, если в **Safari → Settings → General** включено **Open "safe" files after downloading**. Тогда в папке загрузок окажется папка вместо ZIP. Снимаем эту галочку и скачиваем архив ещё раз. В Chrome и Firefox архив остаётся архивом.

Проверим из консоли, что архив на месте:

```python
cadastre_file = Path(QgsProject.instance().homePath()) / "data" / "A.ES.SDGC.BU.33033.zip"
```

```python
cadastre_file.exists()
```

```
True
```

И его размер в байтах:

```python
cadastre_file.stat().st_size
```

```
1746160
```

`stat()` спрашивает у системы сведения о файле, а `st_size` — размер из этих сведений. Около 1,7 МБ.

## Кирпичик 1. Что лежит в архиве

Обычно архив сначала распаковывают, а потом открывают файлы. Но QGIS читает файлы через библиотеку GDAL, а она умеет заглядывать внутрь ZIP без распаковки. Для этого перед путём к архиву ставят приставку `/vsizip/` [3]:

```
/vsizip/ + path to the ZIP + / + file inside the ZIP
```

`vsi` — virtual system interface, «виртуальная файловая система» GDAL, `zip` — какой вид архива. Для GDAL архив становится папкой, а файлы в нём — обычными файлами.

Зачем нам это? Архив остаётся ровно таким, каким его раздал кадастр. У нас нет второй, распакованной копии, про которую через месяц уже непонятно, откуда она и не правили ли её. А по реестру любой человек скачивает тот же архив у кадастра и открывает его тем же путём.

Спросим провайдер `ogr`, какие слои лежат в архиве. Это тот же вопрос, что для любого файла с несколькими слоями, только путь начинается с `/vsizip/`:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(f"/vsizip/{cadastre_file}")
```

| Часть | Что это |
|---|---|
| `QgsProviderRegistry.instance()` | список всех провайдеров QGIS |
| `.providerMetadata("ogr")` | из него — сведения о провайдере `ogr`, который читает файлы с векторными данными |
| `.querySublayers(...)` | вопрос провайдеру: какие слои по этому пути? |
| `f"/vsizip/{cadastre_file}"` | f-строка: приставка `/vsizip/`, за ней путь к архиву |

Напечатаем имена:

```python
for sublayer in sublayers:
    print(sublayer.name())
```

```
A.ES.SDGC.BU.33033.building.gml
A.ES.SDGC.BU.33033.buildingpart.gml
A.ES.SDGC.BU.33033.otherconstruction.gml
```

Три файла GML. GML — это XML для географических данных: каждый объект записан текстом, вместе с контуром и полями. Имена устроены одинаково:

| Часть | Что значит |
|---|---|
| `A` | вид файла службы скачивания |
| `ES.SDGC` | España (ES) и кадастр: SDGC — Spanish Directorate General for Cadastre, так Dirección General del Catastro названа по-английски в описании её наборов INSPIRE [11] |
| `BU` | Buildings, тема INSPIRE «здания» |
| `33033` | код муниципалитета |
| `building` / `buildingpart` / `otherconstruction` | что в файле |

`building` — сами здания, одна запись на здание, с использованием и числом жилищ. `buildingpart` — части зданий: у одного здания бывают части разной этажности, и каждая записана отдельно. `otherconstruction` — сооружения, которые не являются зданиями, например открытые бассейны. Нам нужен первый файл, `building`.

В архиве лежит ещё четвёртый файл, `A.ES.SDGC.BU.MD.33033.xml`, с описанием набора (MD — metadata). Слоёв в нём нет, поэтому в списке его нет.

**Коротко:** `/vsizip/` открывает файл внутри архива без распаковки; здания лежат в файле `building`.

## Кирпичик 2. Слой зданий

Откроем как слой файл `building` из архива кадастра. Путь — тот же `/vsizip/`, только после архива добавляем имя файла внутри него:

```python
buildings = QgsVectorLayer(f"/vsizip/{cadastre_file}/A.ES.SDGC.BU.33033.building.gml", "buildings", "ogr")
```

`QgsVectorLayer` — Qgs (QGIS) + Vector + Layer, векторный слой. Три аргумента: где данные, как назвать слой у нас и каким провайдером читать.

Первые три вопроса к новому слою — открылся ли он, сколько в нём объектов и в какой он системе координат:

```python
buildings.isValid(), buildings.featureCount(), buildings.crs().authid()
```

```
(True, 5155, 'EPSG:25830')
```

5155 зданий всех видов, и система координат та же, что у нашей границы: EPSG:25830, ETRS89 / UTM, зона 30, в метрах.

Поля слоя:

```python
buildings.fields().names()
```

```
['gml_id', 'lowerCorner', 'upperCorner', 'beginLifespanVersion', 'conditionOfConstruction', 'beginning', 'end', 'endLifespanVersion', 'informationSystem', 'reference', 'localId', 'namespace', 'horizontalGeometryEstimatedAccuracy', 'horizontalGeometryEstimatedAccuracy_uom', 'horizontalGeometryReference', 'referenceGeometry', 'currentUse', 'numberOfBuildingUnits', 'numberOfDwellings', 'numberOfFloorsAboveGround', 'documentLink', 'format', 'sourceStatus', 'officialAreaReference', 'value', 'value_uom']
```

Полей 26, и почти все нам не нужны. Инструменту нужны три:

| Поле | Что в нём |
|---|---|
| `localId` | кадастровый номер здания, по нему здание можно найти |
| `currentUse` | основное использование здания |
| `numberOfDwellings` | число жилищ в здании |

Ещё одно поле пригодится, чтобы понимать, что мы видим: `conditionOfConstruction`, состояние постройки.

Посмотрим на три из этих полей у первого здания слоя. Кадастровый номер печатать не будем: по нему находится конкретный дом, а данные по отдельным домам мы в книге не показываем. `getFeatures()` отдаёт здания по одному, а `next` берёт первое:

```python
first = next(buildings.getFeatures())
```

```python
first["currentUse"], first["numberOfDwellings"], first["conditionOfConstruction"]
```

```
('1_residential', 2, 'functional')
```

Жилое здание с двумя жилищами, в рабочем состоянии (`functional`). Число жилищ пришло числом, а не текстом: с ним можно сразу считать.

**Коротко:** 5155 зданий в EPSG:25830; нужны поля `localId`, `currentUse`, `numberOfDwellings`.

## Кирпичик 3. Сколько зданий каждого использования

Прежде чем отбирать жилые здания, посмотрим на всё поле `currentUse` целиком. Отбирать вслепую опасно: если бы значение было записано, скажем, как `residential` без цифры, правило не нашло бы ни одного дома, и ошибки бы не было.

Считаем словарём: ключ — значение поля, значение словаря — число зданий. Сначала пустой словарь:

```python
buildings_by_use = {}
```

Потом проходим все здания. Это одна ячейка из трёх строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    buildings_by_use[use] = buildings_by_use.get(use, 0) + 1
```

| Строка | Что делает |
|---|---|
| `for feature in buildings.getFeatures():` | берём здания по одному |
| `use = feature["currentUse"]` | значение поля у этого здания |
| `buildings_by_use.get(use, 0)` | сколько таких уже насчитали; если ни одного, словарь отвечает `0` |
| `... + 1` | прибавляем это здание и записываем обратно под тем же ключом |

```python
buildings_by_use
```

```
{'1_residential': 4183, '3_industrial': 485, '4_3_publicServices': 110, None: 256, '4_2_retail': 61, '2_agriculture': 56, '4_1_office': 4}
```

Шесть значений поля, ровно те шесть, что описывает кадастр [4]:

| Значение | Что значит | Зданий в Lena |
|---|---|---|
| `1_residential` | жилое | 4183 |
| `2_agriculture` | сельскохозяйственное | 56 |
| `3_industrial` | промышленное | 485 |
| `4_1_office` | офисы | 4 |
| `4_2_retail` | торговля | 61 |
| `4_3_publicServices` | общественные службы | 110 |
| `None` | поле не заполнено | 256 |

`None` — это не седьмое значение, а пустое поле: у 256 зданий использование не записано. Значение `1_residential` записано именно так, как стоит в нашем правиле.

Все здания попали в какую-то строку?

```python
sum(buildings_by_use.values())
```

```
5155
```

Да: 5155, столько же, сколько в слое.

**Коротко:** жилых зданий 4183 из 5155; у 256 зданий использование не записано.

## Кирпичик 4. Жилища и цена правила

Теперь то же самое, но вместо единицы прибавляем число жилищ здания. Пустой словарь:

```python
dwellings_by_use = {}
```

Проход по зданиям, одна ячейка:

```python
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    dwellings_by_use[use] = dwellings_by_use.get(use, 0) + feature["numberOfDwellings"]
```

Отличие от прошлого цикла только в конце третьей строки: `+ feature["numberOfDwellings"]` вместо `+ 1`.

```python
dwellings_by_use
```

```
{'1_residential': 8196, '3_industrial': 0, '4_3_publicServices': 0, None: 4, '4_2_retail': 15, '2_agriculture': 4, '4_1_office': 0}
```

В жилых зданиях 8196 жилищ. Но жилища есть и в других строках: 15 в торговых зданиях, 4 в сельскохозяйственных и 4 в зданиях без записанного использования. Именно их наше правило и не видит.

Сколько всего жилищ в файле:

```python
all_dwellings = sum(dwellings_by_use.values())
```

```python
all_dwellings
```

```
8219
```

Сколько из них правило теряет:

```python
all_dwellings - dwellings_by_use["1_residential"]
```

```
23
```

И какая это доля, в процентах:

```python
round((all_dwellings - dwellings_by_use["1_residential"]) / all_dwellings * 100, 2)
```

```
0.28
```

В скольких зданиях лежат эти 23 жилища? Условие из двух частей: использование не жилое и жилищ больше нуля. `!=` значит «не равно», `and` — «и то и другое»:

```python
len([f for f in buildings.getFeatures() if f["currentUse"] != "1_residential" and f["numberOfDwellings"] > 0])
```

```
12
```

Вот и цена нашего правила для Lena: 23 жилища в 12 зданиях, 0,28 % всех жилищ. Это меньше трёх жилищ на тысячу. Правило простое, его легко проверить и объяснить, и стоит оно мало. Мы его оставляем. Но если на другой территории доля окажется большой, правило придётся пересмотреть, поэтому скрипт будет печатать её при каждом запуске.

Остались ещё два вопроса к числу жилищ.

**Жилые здания без жилищ.** Бывает ли у жилого здания ноль жилищ?

```python
len([f for f in buildings.getFeatures() if f["currentUse"] == "1_residential" and f["numberOfDwellings"] == 0])
```

```
137
```

137 зданий. Почему кадастр записал их так, по данным не видно, и гадать мы не будем. Как с ними поступать, мы решили заранее, ещё до скачивания, в плане LineReach study: такое здание остаётся в слое жилых зданий, даёт ноль жилищ, а число таких зданий называется в отчёте [5]. Здание без жилищ на число жилищ у линий не влияет, но выбросить его молча значило бы спрятать сведения о данных.

**Пустое поле жилищ.** Есть ли здания, у которых число жилищ не записано совсем, то есть `None`?

```python
len([f for f in buildings.getFeatures() if f["numberOfDwellings"] is None])
```

```
0
```

Ни одного. Проверять это нужно было: если бы среди чисел попался `None`, цикл выше остановился бы с ошибкой на сложении. Слова `is None` спрашивают, пусто ли поле.

**Коротко:** по правилу 4183 жилых здания и 8196 жилищ; правило теряет 23 жилища из 8219 (0,28 %); 137 жилых зданий без жилищ остаются в слое.

## Кирпичик 5. Здания и граница

Здания и граница пришли из разных источников. Здания — из кадастра, и файл кадастра уже сам собран по муниципалитету. Граница — слой Concejos службы IDEAS, а его геометрию ведёт Instituto Geográfico Nacional. Сойдутся ли они?

Сначала о точности границы. В описании слоя Concejos сказано: геометрия линий границы имеет в лучшем случае точность масштаба 1:25 000, кроме тех линий, которые вынесены на местность. Ещё там сказано, что некоторые линии или их участки могут быть «предварительными», то есть без юридической силы, потому что стороны о них не договорились [7]. На карте масштаба 1:25 000 один миллиметр — это 25 метров на местности.

Берём геометрию границы. В слое границы один объект:

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

Список жилых зданий:

```python
residential = [f for f in buildings.getFeatures() if f["currentUse"] == "1_residential"]
```

```python
len(residential)
```

```
4183
```

Какие из них не лежат внутри границы целиком? `contains` спрашивает у геометрии границы, содержит ли она здание полностью; `not` переворачивает ответ:

```python
not_inside = [f for f in residential if not boundary_geometry.contains(f.geometry())]
```

```python
len(not_inside)
```

```
4
```

Четыре здания из 4183. Посмотрим на каждое: сколько в нём жилищ, касается ли оно границы (`intersects`) и на каком расстоянии от неё стоит (`distance`, в метрах; у здания, которое касается границы, расстояние ноль):

```python
for f in not_inside:
    print(f["numberOfDwellings"], boundary_geometry.intersects(f.geometry()), round(f.geometry().distance(boundary_geometry), 1))
```

```
1 False 148.1
1 False 8.4
2 True 0.0
1 True 0.0
```

| Здание | Жилищ | Касается границы | Расстояние до границы, м |
|---|---|---|---|
| первое | 1 | нет | 148,1 |
| второе | 1 | нет | 8,4 |
| третье | 2 | да, пересекает | 0 |
| четвёртое | 1 | да, пересекает | 0 |

Три здания из четырёх пересекают линию границы или стоят в нескольких метрах за ней. 8,4 метра — это треть миллиметра на карте 1:25 000. Такое расхождение граница с такой точностью вполне может дать. Первое здание стоит в 148 метрах за границей, это около шести миллиметров на карте 1:25 000. Одной точностью рисунка границы этого уже не объяснить. Почему кадастр относит это здание к Lena, по нашим данным не видно, и причину мы не знаем.

Теперь решение. Можно было бы оставить только здания строго внутри нашей границы. Но тогда эти четыре здания с пятью жилищами пропали бы. Причём не только из Lena: кадастр раздаёт каждый муниципалитет отдельным файлом, и в файле соседа их нет. При расчёте всей Asturias они не попали бы никуда. Поэтому здания мы берём так, как их распределил по муниципалитетам кадастр: в файле Lena — здания Lena. Каждое здание попадает ровно в один муниципалитет, ни одно не теряется и ни одно не считается дважды. Граница нужна, чтобы взять линии, и как проверка зданий: сколько жилых зданий не лежит внутри неё, скрипт будет печатать.

Это допущение. Мы запишем его в документ допущений под следующим свободным номером, A8: номера с A1 по A7 в документе уже заняты.

**Коротко:** 4 жилых здания с 5 жилищами не лежат внутри границы IDEAS; три из них — у самой линии границы, одно — в 148 м за ней; здания берём по файлу кадастра, а их число за границей показываем.

## Кирпичик 6. Один объект — из нескольких частей

Перед сохранением ещё одна деталь. Посчитаем здания по виду геометрии, тем же словарём. `QgsWkbTypes.displayString` переводит вид геометрии в слово:

```python
geometry_types = {}
```

```python
for feature in buildings.getFeatures():
    name = QgsWkbTypes.displayString(feature.geometry().wkbType())
    geometry_types[name] = geometry_types.get(name, 0) + 1
```

```python
geometry_types
```

```
{'Polygon': 4777, 'MultiPolygon': 378}
```

У 4777 зданий контур — один многоугольник (Polygon). У 378 — несколько многоугольников в одном объекте (MultiPolygon): здание одно, а контуров на плане несколько. Делить такое здание на части нельзя, иначе его жилища посчитаются несколько раз.

В файле GeoPackage у слоя один вид геометрии на все объекты, а у нас их два. Если записать составные контуры в слой простых многоугольников, GDAL предупреждает, что так делать не положено по стандарту GeoPackage. Поэтому перед сохранением сделаем все контуры составными: инструмент `native:promotetomulti` превращает Polygon в MultiPolygon из одной части и ничего не меняет у тех, что уже составные [8]. Число объектов и их форма остаются прежними.

**Коротко:** 378 зданий составные (MultiPolygon); перед сохранением все контуры делаем составными, не деля здания.

## В файл скрипта

Соберём всё в скрипт зданий. Что в нём нового по сравнению с консолью:

- **Отбор по правилу — инструментом Processing** `native:extractbyexpression`. Выражение то же, что в нашем правиле: `"currentUse" = '1_residential'`.
- **Перепроецирование в EPSG:25830 — всегда.** Здания Lena уже в EPSG:25830, и этот шаг ничего не изменит. Но кадастр раздаёт каждый муниципалитет в проекции UTM его зоны [12], и среди систем координат набора есть не только EPSG:25830, но и EPSG:25829: это зона 29, соседняя с нашей с запада [11]. Скрипт должен работать для любого муниципалитета, поэтому приводит здания к системе координат расчёта сам.
- **Только нужные поля.** Инструмент `native:retainfields` оставляет перечисленные поля и убирает остальные [8]. Из 26 полей кадастра в слое жилых зданий останутся три. Сам слой становится нашим результатом, а не копией файла кадастра.
- **Числа урока печатаются при каждом запуске:** жилые здания и жилища, здания без жилищ, жилища, которые теряет правило, и здания за границей.
- **Проверки результата в самом скрипте:** все здания посчитаны, отбор и подсчёт дают одно и то же число зданий и жилищ, система координат та.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `05_08_buildings.py`. Это **скрипт зданий**, так мы будем называть его до конца книги.

```python
# Residential buildings of the municipality from the cadastre, saved to output/buildings.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer boundary in the project.
# Data: Dirección General del Catastro, INSPIRE Buildings, municipality 33033 (Lena), release of 21 August 2026.
# Result: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_code = "33033"              # Lena, the code in the name of the cadastre file
residential_rule = "\"currentUse\" = '1_residential'"   # our rule: the main use of the building is residential
kept_fields = ["localId", "currentUse", "numberOfDwellings"]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
cadastre_file = Path(project.homePath()) / "data" / f"A.ES.SDGC.BU.{municipality_code}.zip"
gml_name = f"A.ES.SDGC.BU.{municipality_code}.building.gml"
output_file = Path(project.homePath()) / "output" / "buildings.gpkg"
boundaries = project.mapLayersByName("boundary")

# Check the input
if not cadastre_file.exists():
    raise ValueError(f"no file {cadastre_file}: download the cadastre buildings and put the ZIP into the folder data")
if not boundaries:
    raise ValueError("the project has no layer boundary: run the zones script first")
boundary_layer = boundaries[0]
if boundary_layer.crs().authid() != target_crs:
    raise ValueError(f"boundary is in {boundary_layer.crs().authid()}, expected {target_crs}")
buildings = QgsVectorLayer(f"/vsizip/{cadastre_file}/{gml_name}", "buildings", "ogr")
if not buildings.isValid():
    raise ValueError(f"the layer {gml_name} did not open from {cadastre_file.name}")
for field in kept_fields:
    if field not in buildings.fields().names():
        raise ValueError(f"{gml_name}: no field {field}")
print(f"{gml_name}: {buildings.featureCount()} buildings, {buildings.crs().authid()}")

# Select
selected = processing.run("native:extractbyexpression", {
    "INPUT": buildings,
    "EXPRESSION": residential_rule,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_utm = processing.run("native:reprojectlayer", {
    "INPUT": selected,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_multi = processing.run("native:promotetomulti", {
    "INPUT": selected_utm,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings = processing.run("native:retainfields", {
    "INPUT": selected_multi,
    "FIELDS": kept_fields,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings.setName("residential_buildings")

# Calculate
buildings_by_use = {}                    # current use -> number of buildings
dwellings_by_use = {}                    # current use -> number of dwellings
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    buildings_by_use[use] = buildings_by_use.get(use, 0) + 1
    dwellings_by_use[use] = dwellings_by_use.get(use, 0) + feature["numberOfDwellings"]
all_dwellings = sum(dwellings_by_use.values())
our_dwellings = dwellings_by_use["1_residential"]
without_dwellings = len([f for f in residential_buildings.getFeatures() if f["numberOfDwellings"] == 0])
boundary_geometry = next(boundary_layer.getFeatures()).geometry()
not_inside = [f for f in residential_buildings.getFeatures() if not boundary_geometry.contains(f.geometry())]

# Check the result
if sum(buildings_by_use.values()) != buildings.featureCount():
    raise ValueError("the buildings counted by use do not add up to all buildings")
if residential_buildings.featureCount() != buildings_by_use["1_residential"]:
    raise ValueError("the selection and the count by use disagree on residential buildings")
if sum(f["numberOfDwellings"] for f in residential_buildings.getFeatures()) != our_dwellings:
    raise ValueError("the dwellings of the selection and of the count by use disagree")
if residential_buildings.crs().authid() != target_crs:
    raise ValueError(f"residential_buildings is in {residential_buildings.crs().authid()}, expected {target_crs}")
print(f"residential_buildings: {residential_buildings.featureCount()} buildings, {our_dwellings} dwellings, {residential_buildings.crs().authid()}")
print(f"  residential buildings with 0 dwellings: {without_dwellings}")
print(f"  dwellings in buildings of other use, not counted: {all_dwellings - our_dwellings} of {all_dwellings} ({(all_dwellings - our_dwellings) / all_dwellings:.2%})")
print(f"  residential buildings not inside the boundary: {len(not_inside)}, with {sum(f['numberOfDwellings'] for f in not_inside)} dwellings")

# Save
processing.run("native:package", {
    "LAYERS": [residential_buildings],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {residential_buildings.name()}")

if project.mapLayersByName("residential_buildings"):
    print("the project already has the layer residential_buildings: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=residential_buildings", "residential_buildings", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer residential_buildings did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: residential_buildings, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Новое в скрипте, построчно:

| Строка | Что делает |
|---|---|
| `municipality_code = "33033"` | код муниципалитета записан один раз; из него собираются имя архива и имя файла внутри него |
| `residential_rule = "\"currentUse\" = '1_residential'"` | наше правило как выражение QGIS. Имя поля стоит в двойных кавычках, значение — в одинарных. Внешние кавычки строки Python тоже двойные, поэтому двойные кавычки внутри записаны как `\"`: обратная косая черта говорит Python, что строка здесь не кончается |
| `kept_fields = [...]` | три поля, которые останутся в слое; тот же список проверяется на входе |
| `f"/vsizip/{cadastre_file}/{gml_name}"` | файл `building` внутри архива кадастра, без распаковки |
| `for field in kept_fields: ... if field not in ...` | если в файле нет нужного поля, скрипт останавливается и называет поле |
| `"native:extractbyexpression"` | отбирает объекты, для которых выражение верно: жилые здания |
| `"native:reprojectlayer"` | приводит слой к EPSG:25830; для Lena ничего не меняет, а здания муниципалитета из зоны 29 переводит из EPSG:25829 |
| `"native:promotetomulti"` | делает каждый контур составным, MultiPolygon, ничего не деля |
| `"native:retainfields"`, `"FIELDS": kept_fields` | оставляет в слое только три поля |
| `dwellings_by_use[use] = ... + feature["numberOfDwellings"]` | в одном цикле считаются и здания, и жилища каждого использования |
| `not_inside = [...]` | жилые здания, которые граница не содержит целиком |
| четыре `if ... != ...: raise ValueError` | первые три: отбор и подсчёт обязаны совпасть по числу всех зданий, жилых зданий и жилищ; четвёртая проверяет систему координат результата |
| `"OVERWRITE": False` | если файл зданий уже есть, слой в нём заменяется, а сам файл не удаляется |

## Запускаем

Сохраняем скрипт зданий (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux) и нажимаем **Run Script**:

```
A.ES.SDGC.BU.33033.building.gml: 5155 buildings, EPSG:25830
residential_buildings: 4183 buildings, 8196 dwellings, EPSG:25830
  residential buildings with 0 dwellings: 137
  dwellings in buildings of other use, not counted: 23 of 8219 (0.28%)
  residential buildings not inside the boundary: 4, with 5 dwellings
saved: buildings.gpkg, layer residential_buildings
added to the project: residential_buildings, 4183 features, EPSG:25830
```

Все числа — те же, что мы получили в консоли по кирпичикам. В проекте появился слой жилых зданий. Сохраним проект (**Project → Save**).

Если запустить скрипт второй раз, последняя строка будет другой:

```
the project already has the layer residential_buildings: nothing to add
```

Слой в файле зданий перезаписан, а в проект второй раз не добавлен.

## Проверяем результат вторым способом

**Что легло в файл.** Возьмём сохранённый слой из проекта и спросим его самого:

```python
saved = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
saved.featureCount(), saved.fields().names(), saved.crs().authid()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings'], 'EPSG:25830')
```

4183 здания, три наших поля и `fid`. `fid` — номер объекта, его GeoPackage добавляет к каждому слою сам.

Вид геометрии слоя:

```python
QgsWkbTypes.displayString(saved.wkbType())
```

```
'MultiPolygon'
```

**Сумма жилищ другим способом.** В скрипте мы складывали жилища циклом Python. У слоя есть свой способ посчитать сводное значение по полю, `aggregate`: считает его QGIS, по самому файлу, без нашего цикла [9]:

```python
saved.aggregate(Qgis.Aggregate.Sum, "numberOfDwellings")
```

```
(8196.0, True)
```

| Часть | Что это |
|---|---|
| `saved.aggregate(...)` | метод слоя: сводное значение по полю или выражению |
| `Qgis.Aggregate.Sum` | какое значение: сумма; бывают ещё `Count`, `Min`, `Max`, `Mean` |
| `"numberOfDwellings"` | по какому полю |
| ответ `(8196.0, True)` | сама сумма и `True`: посчитать удалось |

8196, как и в цикле. Сумма пришла с точкой, `8196.0`: `aggregate` отвечает дробным числом, какое бы поле ни было.

**Мышкой.** Правый щелчок по слою `residential_buildings` и **Open Attribute Table**: в заголовке окна должно стоять 4183 объекта, а в столбце `currentUse` — только `1_residential`.

## Записываем скачивание в реестр данных и допущение A8

Для реестра нужна контрольная сумма архива: по ней любой, кто скачает архив позже, проверит, что у него тот же самый файл. Считает её модуль `hashlib`, он входит в Python:

```python
import hashlib
```

```python
hashlib.sha256(cadastre_file.read_bytes()).hexdigest()
```

```
'dbe62c85a8263a498dbbb9633997303392096f203767df4f2f5676b3fd4239ae'
```

`read_bytes()` читает все байты файла, `hashlib.sha256(...)` считает из них сумму способом SHA-256, `hexdigest()` записывает её буквами и цифрами.

Откроем в VS Code папку инструмента `linereach`, файл `docs/DATA.md`. В таблице «Downloads» заменим строку D4, вместо `<date>` пишем день скачивания:

```markdown
| D4 | Catastro INSPIRE download service, ATOM feed of territorial office 33 (Oviedo): file `A.ES.SDGC.BU.33033.zip`, layer `building` | release of 21 August 2026 | <date> | 5,155 buildings, of which 4,183 residential, EPSG:25830; SHA-256 `dbe62c85a8263a498dbbb9633997303392096f203767df4f2f5676b3fd4239ae`; opened inside the ZIP, never unpacked; kept in `data/` of the workspace, not in this folder |
```

В разделе «Attribution» в строке D4 заменим `<date>` на `2026-08-21`. Наверху файла обновим строку версии: `Version 0.6` и дата.

Теперь файл `docs/ASSUMPTIONS.md`. В конец добавим новое допущение:

```markdown
## A8. Buildings belong to the municipality the cadastre assigns them to; the boundary is not exact

The description of the boundary layer (IDEAS, Unidades Administrativas, layer Concejos; geometry of the Instituto Geográfico Nacional) says that the geometry of the boundary lines has, at best, the precision of scale 1:25,000, except where a line has been set out on the ground, and that some lines or stretches may be provisional.

**Decision.** Buildings are taken from the cadastre file of the municipality: the cadastre publishes one file per municipality, so every building belongs to exactly one municipality. The boundary is used to take the lines (with 1 km around it) and to check the buildings.

**Effect.** No building is lost or counted twice between municipalities. Lengths of line reported "inside the boundary" carry the imprecision of the boundary. In Lena, 4 of 4,183 residential buildings (5 dwellings) are not inside the boundary: two cross it, one lies 8.4 m and one 148.1 m beyond it. The last distance is more than the stated precision explains; we do not know why.

**Check.** The number of residential buildings not inside the boundary, printed by the buildings script and stated in the run report.
```

Наверху файла обновим строку версии: `Version 0.4` и дата.

Записываем изменения в историю. В терминале VS Code:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/DATA.md docs/ASSUMPTIONS.md
```

```bash
git commit -m "Data register: cadastre buildings downloaded; assumption A8"
```

```bash
git push
```

Сам архив кадастра в папку инструмента не попадает: его нельзя раздавать, а в реестре записано, где его взять и как проверить, что это тот же файл.

## Это интересно

Кадастр обновляет свои наборы INSPIRE два раза в год [1]. Поэтому у каждого запуска LineReach в реестре стоит дата выпуска кадастра, а не только день скачивания. Если скачать архив Lena через полгода, жилищ может оказаться чуть больше или чуть меньше. Без даты выпуска два таких ответа не объяснить, а с ней видно, что разница в данных, а не в коде.

## Секреты программиста

**Сначала все значения поля, потом отбор.** Словарь «значение → число» за одну ячейку показывает, как значения записаны на самом деле. Правило с опечаткой в значении не падает с ошибкой, а молча находит ноль объектов.

**Исходный файл — неприкосновенный.** Читаем архив через `/vsizip/` и ничего в нём не меняем. Всё, что мы делаем с данными, лежит в отдельном файле результата.

**Консоль и скрипт делят одни имена.** Скрипт, запущенный кнопкой **Run Script**, работает в той же памяти, что и консоль. Если в скрипте и в консоли есть переменная с одним именем, после запуска скрипта в консоли окажется значение из скрипта. Поэтому в скрипте правило называется `residential_rule`, а не `residential`: так названа консольная переменная со списком жилых зданий.

**Числа, по которым решают, — в печать скрипта.** Цена правила и здания за границей печатаются при каждом запуске. На другой территории их увидит каждый, а не только тот, кто однажды посчитал их в консоли.

## Новые термины

| Термин | Что значит |
|---|---|
| `/vsizip/` | приставка к пути: GDAL читает файл внутри ZIP без распаковки |
| GML | XML для географических данных: объекты, их контуры и поля, записанные текстом |
| лента ATOM | список файлов для скачивания в виде XML: у каждого файла название, дата и адрес |
| `currentUse` | поле кадастра INSPIRE: основное использование здания |
| `numberOfDwellings` | поле кадастра INSPIRE: число жилищ в здании |
| `is None` | проверка, что значение пустое |
| MultiPolygon | контур из нескольких многоугольников в одном объекте |
| `native:promotetomulti` | инструмент Processing: делает геометрию составной, ничего не деля |
| `native:retainfields` | инструмент Processing: оставляет в слое только перечисленные поля |
| `aggregate` | метод слоя: сводное значение по полю (сумма, число, наименьшее, наибольшее, среднее) |
| `stat().st_size` | размер файла в байтах |

## Возможные ошибки

**`cadastre_file.exists()` отвечает `False`.** Архив лежит не в `data` рабочей папки, называется иначе или его распаковали. Имя сверяем буква в букву: `A.ES.SDGC.BU.33033.zip`. Если вместо архива в загрузках оказалась папка, браузер распаковал его сам (Safari, настройка **Open "safe" files after downloading**).

**Слой не открылся (`isValid()` отвечает `False`).** Чаще всего ошибка в пути. Путь начинается с `/vsizip/`, за ним полный путь к архиву, косая черта и имя файла внутри архива: `.../A.ES.SDGC.BU.33033.zip/A.ES.SDGC.BU.33033.building.gml`. Имена файлов внутри архива берём из списка подслоёв.

**`TypeError: string indices must be integers, not 'str'`** в консоли после запуска скрипта, на ячейке, которая проходит список `residential`. Значит, скрипт записал в имя `residential` текст, и консольный список жилых зданий пропал. Так случится, если в скрипте назвать правило `residential`. В скрипте урока правило называется `residential_rule`. Если ошибка уже случилась, заново выполняем ячейку `residential = [...]`.

**`ValueError: no file ...: download the cadastre buildings and put the ZIP into the folder data`** — скрипт не нашёл архив. Смотрим первый пункт.

**`ValueError: the project has no layer boundary: run the zones script first`** — сначала скрипт зон, потом сохранить проект.

## Проверьте на своих данных

Для другого муниципалитета Испании в скрипте зданий меняется одна строка, `municipality_code`. Число в адресе ленты — номер территориального офиса кадастра, а не всегда провинции. В Asturias офисов два: 33 (Oviedo) и 52 (Gijón: Carreño, Colunga, Gijón, Gozón и Villaviciosa). Все офисы перечислены в общей ленте <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml>. В ленте своего офиса найдите муниципалитет по названию и возьмите код из ленты: у кадастра он не всегда равен коду INE. Посмотрите дату выпуска и скачайте архив в `data`.

Посмотрите на три строки, которые печатает скрипт.

**Цена правила.** Доля жилищ, которые правило теряет. В Lena это 0,28 %. Если у вас она заметно больше, посмотрите, в зданиях какого использования лежат эти жилища: цикл с `dwellings_by_use` покажет это сразу. В городе с первыми этажами под магазинами доля может быть совсем другой.

**Здания за границей.** Сколько жилых зданий не лежит внутри вашей границы и на каком расстоянии от неё они стоят. Расстояния в несколько метров объясняет точность линий границы, а сотни метров — уже нет. Такие здания стоит открыть на ортофото и посмотреть, где они.

**Система координат.** Она стоит в первой строке, которую печатает скрипт. Если ваш муниципалитет лежит в зоне UTM 29, как запад Asturias и Galicia, там может стоять EPSG:25829 [11, 12]. Скрипт приведёт здания к EPSG:25830 сам. Если ваш регион публикует официальные данные в другой системе координат, поменяйте `target_crs` во всех скриптах сразу.

В País Vasco и Navarra кадастр ведут сами эти территории [11, 12], и здания придут из их служб, со своими именами полей. Тогда меняются и выражение правила, и список `kept_fields`.

## Три вопроса

1. Почему жилое здание, у которого в кадастре ноль жилищ, мы оставляем в слое жилых зданий, а не выбрасываем?

:::{dropdown} Ответ
Так решено заранее, в плане LineReach study, до скачивания данных: такое здание даёт ноль жилищ, а число таких зданий называется в отчёте. На число жилищ у линий оно не влияет, но выбросить его молча значило бы спрятать сведения о данных. В Lena таких зданий 137.
:::

2. Почему мы не оставили только здания, которые лежат строго внутри границы IDEAS?

:::{dropdown} Ответ
Кадастр раздаёт каждый муниципалитет отдельным файлом, и каждое здание лежит ровно в одном файле. Если отрезать здания по границе, точность которой в лучшем случае 1:25 000, здание у линии границы пропадёт совсем: в файле соседа его нет. В Lena пропали бы 4 жилых здания с 5 жилищами. Поэтому здания берём по файлу кадастра, а их число за границей показываем (допущение A8).
:::

3. Наше правило теряет 23 жилища из 8219. Можно ли отсюда заключить, что правило годится для любого муниципалитета?

:::{dropdown} Ответ
Нет. 0,28 % — это число Lena, муниципалитета в горах, где жильё в основном в жилых зданиях. В городе, где под жильём первые этажи с магазинами, доля может быть другой. Поэтому скрипт печатает цену правила при каждом запуске: на каждой территории её видно.
:::

## Три задания

1. Посчитайте, сколько жилых зданий Lena записано в кадастре в состоянии `ruin` (руина) и сколько в них жилищ. Состояние лежит в поле `conditionOfConstruction`.

:::{dropdown} Ответ
```python
len([f for f in residential if f["conditionOfConstruction"] == "ruin"]), sum(f["numberOfDwellings"] for f in residential if f["conditionOfConstruction"] == "ruin")
```

```
(11, 12)
```

11 жилых зданий записаны как руины, и в них 12 жилищ. Наше правило их берёт: смотрит только на использование, а не на состояние.
:::

2. Подключите ядро и узнайте, к какому классу напряжения BTN отнесётся линия OpenStreetMap с тегом `voltage` = `"400000;220000"`.

:::{dropdown} Ответ
Сначала показываем консоли папку `scripts` и подключаем ядро:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
core.voltage_class(core.parse_voltage("400000;220000"))
```

```
'04'
```

`parse_voltage` берёт наибольшее из двух напряжений, 400 кВ, а `voltage_class` относит 400 кВ к классу `04`.
:::

3. Посчитайте площадь Lena в квадратных километрах по геометрии границы, с точностью до десятых.

:::{dropdown} Ответ
```python
round(boundary_geometry.area() / 1_000_000, 1)
```

```
318.4
```

`area()` даёт площадь в квадратных метрах, потому что граница в EPSG:25830. В квадратном километре 1 000 000 м².
:::

## Источники

1. Dirección General del Catastro, «Servicios INSPIRE de Cartografía Catastral»: ATOM de Edificios (BU), скачивание полными наборами по муниципалитетам, обновление два раза в год. <https://www.catastro.hacienda.gob.es/webinspire/index.html> ; лента офиса 33 (Oviedo): <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> (открыто 18.12.2026; запись «33033-LENA buildings», updated 2026-08-21).
2. Dirección General del Catastro, «Licencia de acceso y uso de los servicios y conjuntos de datos INSPIRE de la Dirección General del Catastro», версия 1.0, июль 2016. <https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf>
3. GDAL documentation, «GDAL Virtual File Systems»: `/vsizip/`. <https://gdal.org/en/stable/user/virtual_file_systems.html> (открыто 18.12.2026).
4. P. Gómez, A. Velasco, J. M. Olivares, F. Serrano (Dirección General del Catastro), «Conjunto de datos de edificios (BU) en la Dirección General del Catastro», JIIDE 2017: значения поля `currentUse`. <https://www.idee.es/resources/presentaciones/JIIDE17/Apresentacoes_JIIDE2017_Conjunto_datos_edificios_BU_en_la_Direccion_General_del_Catastro_Pablo_Gomez_Dominguez.pdf>
5. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): план анализа, раздел 11 (здания: жилое использование; жилое здание без жилищ остаётся и даёт ноль). <https://doi.org/10.17605/OSF.IO/2CF6X>
6. Ответы кода получены у нас 18.12.2026 в QGIS 4.4.0 (macOS) на архиве кадастра Lena выпуска 21.08.2026 и на файле границ.
7. Gobierno del Principado de Asturias, SITPA-IDEAS, служба «UnidadesAdministrativas», слой «Concejos», описание слоя (Copyright Text: Instituto Geográfico Nacional). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/layers> (открыто 18.12.2026).
8. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Promote to multipart; Vector table: Retain fields. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html> (открыто 18.12.2026).
9. QGIS Python API 4.4, `QgsVectorLayer.aggregate`. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html> (открыто 18.12.2026).
10. Dirección General del Catastro, ленты ATOM зданий (BU): территориальный офис 33 (Oviedo), поле `rights` («…as long as that the D. G. of the Cadastre (Ministry of Finance) is mentioned as author and owner of the information»), записи `33033-LENA` и `33900-OVIEDO`; общая лента со всеми офисами. <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> ; <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml> (открыто 20.12.2026).
11. Catálogo Oficial de Datos y Servicios INSPIRE (CODSI), запись ES_SDGC_BU «Buildings of DG Cadastre. Spain», автор описания — Dirección General del Catastro: название «Spanish Directorate General for Cadastre (SDGC)»; системы координат набора, среди них EPSG:25829, EPSG:25830 и EPSG:25831; набор покрывает территорию, за которую отвечает Dirección General del Catastro, то есть всю Испанию, кроме País Vasco и Navarra. <https://www.idee.es/csw-codsi-idee/srv/api/records/ES_SDGC_BU> (открыто 27.12.2026).
12. F. Goerlich (Ivie, Instituto Valenciano de Investigaciones Económicas), «Catastro INSPIRE», 12.02.2026: файлы кадастра раздаются в проекции UTM той зоны, к которой отнесён муниципалитет; в Navarra и в провинциях País Vasco кадастр свой. <https://www.uv.es/goerlich/Ivie/CatastroINSPIRE.html> (открыто 27.12.2026).
