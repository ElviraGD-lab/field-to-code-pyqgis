---
title: "Итог проверки расстояний: полнота карт линий"
---

## Где мы остановились

Из 4183 жилых зданий Lena мы случайно, с записанным заранее зерном, выбрали 100: по 20 из каждого интервала расстояния. Каждое из 100 зданий мы нашли на ортофотоплане PNOA и вслепую, не видя посчитанного расстояния, отметили ближайшую линию на металлических опорах. Итог лежит в слое выборки `check_sample` файла `output/checks.gpkg`. У каждого здания там два поля: `seen_note` — исход проверки, один из пяти, и `seen_distance_m` — измеренное расстояние в метрах.

По ходу проверки мы отклонились от правила: отмечали только линии на металлических опорах, потому что деревянный столб в деревне на снимке не отличить от фонаря. Отклонение записано с датой и причиной в правилах проверки инструмента `CHECKS.md`; мы записали его и в журнал регистрации LineReach study, `docs/OSF-LOG.md` [2].

Сегодня мы сравним измеренное с посчитанным и ответим на три вопроса: верно ли считает инструмент, совпадают ли карты линий с тем, что видно на фото, и если нет — чего в картах не хватает.

Файлы и слои урока. Новых имён два — скрипт итога и таблица итога:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `check_sample` | **слой выборки** | 100 зданий выборки с измеренными расстояниями |
| слой `buildings_bands` | **слой интервалов** | жилые здания Lena с посчитанным расстоянием и интервалом |
| слои `lines_btn`, `lines_osm`, `lines_ideas` | **три слоя линий** | линии BTN, OpenStreetMap и IDEAS |
| `config/distance_bands.csv` в папке инструмента | **файл интервалов** | границы интервалов: 10, 25, 50 и 100 м |
| `config/checks.csv` в папке инструмента | **файл проверок** | размеры выборок, пороги и зерно |
| `scripts/06_07_check_result.py` | **скрипт итога проверки** | новый: сравнивает измеренное с посчитанным и сохраняет итог |
| `output/check_distances.csv` | **таблица итога проверки** | новая: только итоговые числа, без отдельных зданий |

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Версия 0.1 инструмента отвечает на первую половину: расстояние от каждого жилого здания до ближайшей линии и интервал этого расстояния. Прежде чем назвать версию готовой, мы проверяем её числа по независимому источнику, как обещано в `CHECKS.md` и в регистрации исследования LineReach study на OSF, раздел 9 [1, 2].

Проверка расстояний идёт в три шага. Выборка сделана. Ручная проверка 100 зданий на ортофото сделана. Сегодня третий шаг — подсчёт. Его итог — первое число исследования для статьи, каким бы оно ни вышло. Lena — разведочный муниципалитет, поэтому итог разведочный. Сегодняшний итог касается не только проверки, но и устройства инструмента: он покажет, каких данных инструменту не хватает и что он должен уметь принимать. Дальше — карта полноты линий; с ней версия 0.1 будет готова.

## Подготовка: проект и ядро

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**):

```python
project = QgsProject.instance()
```

```python
sorted(layer.name() for layer in project.mapLayers().values())
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'check_sample', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'pnoa', 'pnoa_sample', 'residential_buildings', 'zone_1km', 'zone_20km']
```

`sorted` выдаёт имена по алфавиту. Нужны пять слоёв: `check_sample`, `buildings_bands` и три слоя линий. Слой `pnoa_sample` есть только в нашем проекте: это квадраты ортофото вокруг зданий выборки, которые мы сохранили на диск, чтобы не ждать службу при каждом сдвиге карты. У того, кто смотрел снимок прямо из службы, этого слоя нет; сегодня он не нужен.

Подключим ядро инструмента: добавим папку `scripts` в список папок, где Python ищет модули, и загрузим модуль `linereach_core`:

```python
sys.path.append(project.homePath() + "/scripts")
```

```python
import linereach_core as core
```

Прочитаем границы интервалов из файла интервалов. Функция ядра `read_bands` сама проверяет файл: интервалы идут подряд, без дыр:

```python
bands = core.read_bands(Path(project.homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
[(band.band, band.from_m, band.to_m) for band in bands]
```

```
[(1, 0.0, 10.0), (2, 10.0, 25.0), (3, 25.0, 50.0), (4, 50.0, 100.0), (5, 100.0, None)]
```

Пять интервалов: до 10 м, от 10 до 25, от 25 до 50, от 50 до 100 и от 100 м и дальше. Нижняя граница входит в интервал, верхняя нет: здание ровно в 10 м — во втором интервале. Поэтому `no_line_100m` с записанными 100 м попадает в пятый.

## Что мы хотим узнать

Верно ли инструмент считает расстояние; сколько из 100 зданий на ортофото оказались в том же интервале, что по картам, с какой точностью мы знаем эту долю и выдержан ли порог 90 из 100; и для скольких зданий видимой на фото линии нет на картах.

Картина урока:

```
check_sample: 100 buildings, measured distance  ->  measured band
                                                         |
buildings_bands: band computed by the tool  ------------>| compare, building by building
lines_btn: distance to the nearest BTN line -> band ---->|
lines_osm, lines_ideas: the same, each map on its own -->|
                                                         v
confirmed: the measured band equals the reference band
        |
        |  count, 95 % interval (Wilson), threshold 90 of 100
        v
output/check_distances.csv: totals only, and how complete each map is
```

Схема читается так. Слева сверху — слой выборки: у каждого здания измеренное расстояние, из него получается измеренный интервал. Ниже — то, с чем мы его сравниваем: интервал, который посчитал инструмент; интервал по расстоянию до ближайшей линии BTN; то же отдельно для OpenStreetMap и для IDEAS. Стрелки сходятся справа: здание за зданием мы ставим измеренный интервал рядом с каждым из этих. Здание **подтверждено**, если интервалы совпали. Ниже — подсчёт: сколько подтверждённых, доверительный интервал для этой доли и сравнение с порогом 90 из 100. Внизу — таблица итога: только итоговые числа и то, на скольких картах нет линии, видимой на фото.

По шагам:

1. **Правило сравнения.** С чем сравниваем и почему; оно записано до того, как мы соединили данные.
2. **Измеренное и посчитанное рядом.** Интервал по ортофото, интервал инструмента и расстояния до каждой карты для каждого здания.
3. **Счёт и точность.** Сколько подтверждено и что значит «70 из 100» при выборке из 100.
4. **Чего не хватает в картах.** Итог по интервалам, полнота каждой карты и линии, которые фото и карты считают по-разному.

Новое умение урока — посчитать долю совпадений и доверительный интервал для неё. Код итога относится к слою QGIS; формула интервала — чистый Python, но пока она лежит в скрипте итога проверки, а не в ядре.

Проверка урока: расстояние до BTN, посчитанное сегодня, совпадает с расстоянием, которое инструмент записал для зданий, у которых ближайшая линия из BTN. Так мы отделяем расчёт инструмента от данных, которые он получает.

## Данные урока

Новых данных нет. Слой выборки — наше измерение на ортофото PNOA (IGN, CC BY 4.0 scne.es). Слой интервалов — кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026; линии IDEAS 1:5000, полёт 2003 года. Всё в EPSG:25830.

Отдельных зданий урок не показывает: ни номеров, ни мест. Только итоговые числа.

## Кирпичик 1. Правило сравнения — до соединения

На ортофото мы отметили только линии на металлических опорах. Инструмент же считал расстояние до любой линии из двух карт, BTN и OpenStreetMap, — в том числе до линий на деревянных столбах в деревнях. Если сравнить напрямую, здание у деревенского столба выйдет «не подтверждено», хотя ошибки нет ни у карты, ни у нас: мы просто мерили до разных вещей.

В оценке точности карт это общее правило: карту сравнивают с эталоном, который сделан по тому же определению. То, по каким признакам эталон присваивает ответ, называется **планом ответа** (response design), и он должен совпадать с тем, что изображает карта [3, 4]. Кроме того, эталон сам может ошибаться, и это нужно говорить вместе с результатом [5].

Поэтому до того, как соединить измеренное с посчитанным, записываем в `CHECKS.md` и публикуем правило сравнения. В нём пять пунктов:

- **главное сравнение** — с интервалом расстояния до ближайшей линии BTN. Из трёх карт BTN ближе всего к тому, что мы отмечали: на ней линии на опорах и нет уличных сетей деревень;
- **второе сравнение**, тоже в отчёт, — с интервалом, который посчитал инструмент, как было записано изначально;
- **каждая карта отдельно** — BTN, OpenStreetMap, IDEAS, как описание, без порога;
- **возможные пропуски в картах** — здания, у которых линия на ортофото оказалась в более близком интервале, чем ближайшая линия всех трёх карт;
- порог прежний: меньше 90 подтверждённых из 100 — провал; здание без измерения не подтверждено.

Откроем `CHECKS.md` папки инструмента и в конец раздела `## Changes to these rules` допишем три записи:

```
- **23 December 2026.** Distances: how the measured distances are compared with the computed ones, fixed and published before the two are joined. Main comparison: the measured distance of each building is set against the distance from the building to the nearest BTN line of any voltage class, computed by the tool in the same way as the other distances; a building is confirmed when both fall in the same band of `config/distance_bands.csv`. Reason: the check recorded only lines on metal pylons (entry above), and of the three line maps BTN is the closest to that scope: it maps lines on towers or poles and holds no low-voltage street networks. Accuracy assessment compares a map with a reference made under the same definition (Olofsson et al. 2014, Remote Sensing of Environment 148:42-57; Stehman and Foody 2019, Remote Sensing of Environment 231:111199). Second comparison, also reported: against the distance computed from all three maps, as the rule of 22 December 2026 states. Unchanged: `no_line_100m` counts as 100 m, a building with no measurement is not confirmed, and fewer than 90 of 100 confirmed is a failure. A building whose measured line falls in a nearer band than the nearest line of all three maps is reported as a possible gap in the maps. The reference is itself imperfect (lines identified by eye on 0.25 m imagery, by one person; Foody 2024, Geomatics 4:81-90); this is stated wherever the result is reported.
- **23 December 2026.** Correction of the entry above, before any measured distance was joined with a computed one. The second comparison is against the band the tool computed, from the distance to the nearest line of BTN or OpenStreetMap: the tool reads these two maps, and the IDEAS lines are a source of the study only (data register). "All three maps" was wrong there. The rule on possible gaps keeps all three maps: a building is reported as a possible gap when its measured line falls in a nearer band than the nearest line of BTN, OpenStreetMap and IDEAS.
- **23 December 2026.** Distances: the measured distances are also compared with each line map on its own (BTN, OpenStreetMap, IDEAS), in the same way as the main comparison, and reported as a description with no threshold. Fixed before the join.
```

Вторая запись — поправка к первой. В первой второе сравнение названо неточно, «all three maps», хотя инструмент читает две карты, BTN и OpenStreetMap. Записанное правило мы не переписываем: поправка идёт отдельной записью с датой, тоже до соединения данных. Третья запись добавляет сравнение с каждой картой отдельно. Сохраним файл и опубликуем правило — до первого сравнения:

```
git add CHECKS.md
git commit -m "Distance check: how measured and computed distances are compared, fixed before they are joined"
git push
```

Дата коммита на GitHub — свидетельство, что правило сравнения появилось раньше, чем мы соединили данные.

Почему так строго «до»? Если сначала посмотреть на результат, а потом выбирать, с чем сравнивать, невольно выберешь сравнение, где совпадений больше. Записанное заранее правило закрывает эту возможность. Отклонения от плана бывают в любой работе; они допустимы, если описаны открыто и с причиной [8].

**Коротко:** сравниваем то, что мерили, с картой, которая изображает то же самое; правило записываем до соединения данных.

## Кирпичик 2. Измеренное и посчитанное рядом

**Что мы измерили.** Возьмём слой выборки и посчитаем исходы. `Counter` считает, сколько раз встречается каждое значение:

```python
sample = project.mapLayersByName("check_sample")[0]
```

```python
from collections import Counter
```

```python
Counter(f["seen_note"] for f in sample.getFeatures())
```

```
Counter({'measured': 81, 'no_line_100m': 19})
```

У 81 здания линия на металлических опорах нашлась ближе 100 м и измерена. У 19 таких линий ближе 100 м нет. Трёх исходов без измерения нет ни разу: каждое здание получило число. Сложим измерения в словарь: ключ — кадастровый номер здания, значение — измеренное расстояние:

```python
measured = {f["localId"]: f["seen_distance_m"] for f in sample.getFeatures()}
```

```python
len(measured), min(measured.values()), max(measured.values())
```

```
(100, 0.5, 100.0)
```

100 зданий. Самое близкое — в полуметре от линии: провода проходят прямо над ним или вплотную. Самое далёкое — 100 м, это исход `no_line_100m`.

Переведём каждое расстояние в интервал функцией ядра `band_for_distance`:

```python
seen_band = {local_id: core.band_for_distance(distance, bands) for local_id, distance in measured.items()}
```

```python
sorted(Counter(seen_band.values()).items())
```

```
[(1, 14), (2, 9), (3, 25), (4, 33), (5, 19)]
```

Это **измеренные интервалы**: 14 зданий ближе 10 м к линии на металлических опорах, 9 — от 10 до 25 м, и так далее.

**Что посчитал инструмент.** Из слоя интервалов возьмём интервал только у 100 зданий выборки: условие `if b["localId"] in measured` пропускает остальные 4083:

```python
tool_band = {b["localId"]: b["band"] for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
len(tool_band), sorted(Counter(tool_band.values()).items())
```

```
(100, [(1, 20), (2, 20), (3, 20), (4, 20), (5, 20)])
```

По 20 из каждого интервала — так выборка и делалась. Уже здесь видно расхождение: инструмент поставил в первый интервал 20 зданий, а на ортофото там 14.

**Расстояние до каждой карты.** Главное сравнение — с BTN, поэтому посчитаем расстояние от каждого здания выборки до ближайшей линии BTN, а заодно до OpenStreetMap и IDEAS. Делаем это так же, как инструмент считает расстояние: пространственный индекс с геометриями и `nearestNeighbor`. Словарь `maps` — три слоя линий по коротким именам, словарь `index` — индекс для каждого:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
maps = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm", "ideas"]}
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
```

Функция `nearest_distance` возвращает расстояние от здания до ближайшей линии одной карты. Индекс хранит сами линии, поэтому находит ближайшую по настоящей линии, а не по её коробке; расстояние от этой линии до стены считает `distance`. Если индекс вернул несколько линий на равном расстоянии, `min` берёт меньшее. Это одна ячейка из трёх строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
def nearest_distance(name, geometry):
    ids = index[name].nearestNeighbor(geometry, 1)
    return min(index[name].geometry(line_id).distance(geometry) for line_id in ids)
```

Теперь для каждого здания и каждой карты. `map_distance` — словарь словарей: `map_distance["btn"][номер здания]` — расстояние до BTN:

```python
map_distance = {name: {} for name in maps}
```

```python
for building in sample.getFeatures():
    for name in maps:
        map_distance[name][building["localId"]] = nearest_distance(name, building.geometry())
```

```python
[len(map_distance[name]) for name in maps]
```

```
[100, 100, 100]
```

**Расчёт инструмента верен.** У зданий, где ближайшая линия из BTN, инструмент уже записал расстояние до BTN в слое интервалов. Наше сегодняшнее должно с ним совпасть. В словаре `tool` значение — пара, расстояние и источник; во второй ячейке, в `for local_id, (distance, source) in tool.items()`, скобки раскладывают эту пару сразу на два имени:

```python
tool = {b["localId"]: (b["distance_m"], b["line_source"]) for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
from_btn = [local_id for local_id, (distance, source) in tool.items() if source == "BTN"]
```

```python
len(from_btn), max(abs(tool[local_id][0] - map_distance["btn"][local_id]) for local_id in from_btn)
```

```
(51, 0.004956713956403291)
```

У 51 здания выборки ближайшая линия из BTN, и наибольшая разница — полсантиметра. Это не ошибка: поле `distance_m` хранит расстояние с двумя знаками после запятой, то есть до сантиметра, и округление даёт разницу меньше 0,005 м. Значит, мы считаем расстояние до BTN так же, как инструмент.

**Коротко:** измеренный интервал, интервал инструмента и расстояние до каждой карты теперь лежат рядом в словарях по номеру здания.

## Кирпичик 3. Счёт и точность

**Главное сравнение.** Переведём расстояния до BTN в интервалы и посчитаем здания, у которых измеренный интервал совпал с интервалом BTN:

```python
btn_band = {local_id: core.band_for_distance(distance, bands) for local_id, distance in map_distance["btn"].items()}
```

```python
confirmed = sum(1 for local_id in measured if seen_band[local_id] == btn_band[local_id])
```

```python
confirmed
```

```
70
```

`sum(1 for … if …)` складывает единицу за каждое здание, где условие верно, — то есть считает такие здания. **70 из 100.**

**Второе сравнение** — с интервалом инструмента:

```python
confirmed_tool = sum(1 for local_id in measured if seen_band[local_id] == tool_band[local_id])
```

```python
confirmed_tool
```

```
74
```

**74 из 100.** Порог — 90. Оба сравнения ниже порога.

**Насколько точно мы знаем эту долю.** 70 из 100 — это то, что дала одна выборка. Другая случайная выборка дала бы, скажем, 66 или 75. **Доверительный интервал** говорит, в каких пределах, скорее всего, лежит настоящая доля. Привычная школьная формула — доля плюс-минус 1,96 стандартной ошибки, то есть меры того, насколько доля меняется от одной случайной выборки к другой, — для долей и небольших выборок ведёт себя плохо: её интервал накрывает настоящую долю заметно реже обещанных 95 % [7]. Для таких случаев рекомендуют **интервал Уилсона** (Wilson) [6, 7]. Формула длиннее, но каждая её часть простая:

- `share` — доля в выборке, `successes / n`;
- `z` — 1,96, число для 95 %;
- `centre` — середина интервала: доля, слегка сдвинутая к 0,5 (у краёв, около 0 и 1, разброс меньше, и формула это учитывает);
- `half` — полуширина интервала.

`math.sqrt` — квадратный корень, модуль `math` в консоли уже подключён. Функция возвращает нижнюю и верхнюю границу, округлённые до трёх знаков. Это одна ячейка из пяти строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
def wilson(successes, n, z=1.96):
    share = successes / n
    centre = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    return round(centre - half, 3), round(centre + half, 3)
```

```python
wilson(confirmed, 100)
```

```
(0.604, 0.781)
```

```python
wilson(confirmed_tool, 100)
```

```
(0.646, 0.816)
```

Главное сравнение: настоящая доля подтверждённых, скорее всего, между 60 % и 78 %. Второе: между 65 % и 82 %. «Настоящая» здесь значит долю при таком же выборе, по 20 зданий из каждого интервала, а не долю среди всех зданий муниципалитета; к этому мы вернёмся в разделе «Проверьте на своих данных». Для сравнения — каким был бы интервал, если бы подтвердилось ровно 90:

```python
wilson(90, 100)
```

```
(0.826, 0.945)
```

От 83 % до 95 %: около 12 процентных пунктов в ширину, в среднем по 6 в каждую сторону; интервал несимметричен: вниз от 90 % он шире, чем вверх. Именно это и записано в файле проверок как причина взять 100 зданий. Наши верхние границы, 78 % и 82 %, ниже 90 %: даже с учётом случайности выборки настоящая доля подтверждённых, скорее всего, ниже порога.

**Итог по правилу: проверка расстояний не пройдена.** «Не пройдена» не значит, что инструмент считает неверно: расчёт мы проверили. Что именно не совпало — следующий кирпичик.

**Коротко:** подтверждённые считаем `sum(1 for … if …)`; точность доли даёт интервал Уилсона; 70 из 100 (95 %: 60–78 %) ниже порога 90.

## Кирпичик 4. Чего не хватает в картах

Расчёт инструмента верен — это мы проверили во втором кирпичике. Значит, расхождение не в расчёте, а в данных, которые инструмент получает: в картах линий. Посмотрим, что именно в них не так.

**По интервалам.** Выборка делалась по 20 зданий из каждого интервала инструмента. Сколько подтвердилось в каждом? Цикл печатает номер интервала, сколько в нём зданий, сколько подтвердилось и интервал Уилсона:

```python
for band in range(1, 6):
    in_band = [local_id for local_id in measured if tool_band[local_id] == band]
    ok = sum(1 for local_id in in_band if seen_band[local_id] == tool_band[local_id])
    print(band, len(in_band), ok, wilson(ok, len(in_band)))
```

```
1 20 11 (0.342, 0.742)
2 20 9 (0.258, 0.658)
3 20 18 (0.699, 0.972)
4 20 20 (0.839, 1.0)
5 20 16 (0.584, 0.919)
```

Где ближайшая линия далеко, дальше 25 м, фото и карты почти всегда согласны: 18, 20 и 16 из 20. Где линия близко, ближе 25 м, согласна только половина: 11 и 9 из 20. Близко к дому значит рядом с ним, а рядом с домами линий больше всего, и они разные: несколько линий идут параллельно, пересекаются, рядом с линией на металлических опорах стоят столбы другой линии. Какую из них нанесла карта и какую видит фото — от этого и зависит интервал.

**Полнота карт.** Главный вопрос: есть ли на картах та линия, которую мы видели на фото? Для каждого здания посчитаем, на скольких из трёх карт **нет** линии так же близко, как на фото. Условие «интервал карты больше интервала фото» значит: ближайшая линия карты дальше той, что мы видели, то есть видимой линии на этой карте нет:

```python
missing = Counter(sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id]) for local_id in measured)
```

```python
sorted(missing.items())
```

```
[(0, 53), (1, 20), (2, 24), (3, 3)]
```

Читаем: у 53 зданий линия, которую мы видели на фото, есть на всех трёх картах. У 20 её нет на одной карте из трёх. У 24 — на двух. У 3 — на всех трёх: к этим трём зданиям мы вернёмся чуть ниже. Всего у 47 зданий из 100 хотя бы на одной карте нет линии на металлических опорах, которая стоит на месте. Каждая карта по отдельности неполная, и неполная по-своему. Отдельно для BTN, нашего главного сравнения:

```python
sum(1 for local_id in measured if core.band_for_distance(map_distance["btn"][local_id], bands) > seen_band[local_id])
```

```
22
```

У 22 зданий из 100 линии, которая видна на фото, в BTN нет.

**Три здания, где линии нет на всех трёх картах.** Наше условие строгое: оно сравнивает интервалы. Линия, которая нарисована на карте на пару метров дальше, чем мы намерили по фото, тоже может оказаться в соседнем интервале, и карта получит «линии нет», хотя линия на ней есть. Поэтому на эти три здания посмотрим отдельно. Соберём их в список:

```python
gaps = [local_id for local_id in measured if sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id]) == 3]
```

```python
len(gaps)
```

```
3
```

Что мы намерили по фото, в метрах:

```python
sorted(round(measured[local_id], 1) for local_id in gaps)
```

```
[8.7, 9.4, 9.7]
```

И насколько дальше лежит ближайшая линия карт:

```python
sorted(round(min(map_distance[name][local_id] for name in maps) - measured[local_id], 1) for local_id in gaps)
```

```
[1.4, 5.2, 7.7]
```

Все три дома по фото стоят ближе 10 м к линии, в первом интервале, а ближайшая линия карт у них на 1,4, 5,2 и 7,7 м дальше и попадает во второй. Такие разницы — в пределах точности самих карт: у BTN, по её же описанию, средняя квадратическая ошибка положения 3 м, наибольшая 5 м [11], и у измерения по фото тоже есть своя ошибка. Скорее всего, это одна и та же линия, нарисованная на карте на несколько метров в стороне. Значит, сказать про эти три здания «линии нет ни на одной карте» нельзя: по правилу это три возможных пропуска, но здания, у которого видимой линии на картах точно нет, проверка не нашла.

Остального это почти не меняет. Посчитаем ещё раз, но картой без линии будем считать только ту, чья ближайшая линия лежит и в более далёком интервале, и больше чем на 10 м дальше намеренного:

```python
sorted(Counter(sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id] and map_distance[name][local_id] - measured[local_id] > 10) for local_id in measured).items())
```

```
[(0, 56), (1, 19), (2, 25)]
```

Хотя бы на одной карте линии нет у 19 + 25 = 44 зданий вместо 47, на всех трёх — ни у одного. Этот второй счёт — описание, в правило проверки он не входит: правило записано до соединения и остаётся таким, как записано.

**Обратное направление.** Бывает и наоборот: на карте есть линия ближе той, что мы отметили. Какие это линии? Возьмём из слоя интервалов источник и класс напряжения ближайшей линии и посмотрим на здания, где интервал инструмента ближе интервала фото:

```python
info = {b["localId"]: (b["line_source"], b["voltage_class"]) for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
sorted(Counter(info[local_id] for local_id in measured if seen_band[local_id] > tool_band[local_id]).items())
```

```
[(('BTN', '01'), 5), (('OSM', '01'), 7), (('OSM', 'no tag'), 7)]
```

Всего 19 зданий. У всех ближайшая линия на карте — класса 01 (ниже 100 кВ) или без указанного напряжения; ни одной линии высших классов. Вероятно, это линии на бетонных или деревянных столбах: такие мы на фото не отмечали, мы отмечали только металлические опоры. Если так, карта здесь не ошибается — фото и карта просто считают разные линии. Тип опоры в слое интервалов не записан, поэтому пишем «вероятно».

**Каждая карта отдельно:**

```python
for name in maps:
    bands_of_map = {local_id: core.band_for_distance(distance, bands) for local_id, distance in map_distance[name].items()}
    print(name, sum(1 for local_id in measured if seen_band[local_id] == bands_of_map[local_id]))
```

```
btn 70
osm 56
ideas 63
```

Ни одна карта не совпадает с фото даже на три четверти. Числа отличаются, потому что у каждой карты свой набор линий: где-то нет линий на металлических опорах, где-то есть линии, которых мы на фото не отмечали.

**Коротко:** расчёт верен; расходятся данные. У 47 зданий из 100 видимой на фото линии на металлических опорах нет хотя бы на одной карте; у 3 она по правилу попала в более далёкий интервал на всех трёх картах, но всего на 1,4–7,7 м дальше намеренного, так что это, скорее всего, та же линия; у 19 на карте есть более близкая линия класса 01 или без напряжения, которую фото не отмечало, — вероятно, на столбах.

## В файл скрипта

Соберём всё в скрипт итога проверки. Что в нём нового по сравнению с консолью:

- **Порог берётся из файла проверок** (`min_correct`), а не вписывается в скрипт.
- **Проверка входа:** каждый исход — один из пяти; в слое выборки ровно 100 зданий; все они есть в слое интервалов.
- **Здание без измерения** получает интервал `None` и не подтверждается — так записано в правиле. В нашей выборке таких нет, но скрипт должен работать и там, где они будут.
- **Проверка результата:** интервалы выборки в сумме дают 100.
- **Расчёт проверяется первым:** расстояние до BTN, посчитанное заново, сравнивается с записанным инструментом; разница в сантиметр и больше останавливает скрипт.
- **Полнота карт:** для каждого здания — на скольких из трёх карт нет линии так же близко, как на фото.
- **Сохраняется только итог:** таблица `output/check_distances.csv` с числом подтверждённых, числом зданий и границами интервала Уилсона для каждого сравнения и с подсчётом полноты карт. Ни номеров, ни мест.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` под именем `06_07_check_result.py`. Это **скрипт итога проверки**.

```python
# The result of the distance check: the distances measured on the PNOA orthophoto (layer check_sample)
# against the computed ones, by the comparisons fixed in CHECKS.md before the join.
# First, the calculation itself: the distance to BTN computed here must equal the distance the tool
# recorded. Main comparison: the band of the measured distance against the band of the distance to the
# nearest BTN line. Second: against the band the tool computed (BTN and OpenStreetMap). Also: each line
# map on its own, the result by sampled band, and how complete the maps are: for how many buildings the
# line seen on the orthophoto is missing from one, two or all three maps.
# Only totals are saved, to output/check_distances.csv; nothing about single buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import math
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex

import linereach_core as core


def wilson(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a share, 95 % by default (Wilson 1927)."""
    share = successes / n
    centre = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    return round(centre - half, 3), round(centre + half, 3)


def nearest_distance(index: QgsSpatialIndex, geometry) -> float:
    """Distance in metres from geometry to the nearest line of the index, as the tool measures it."""
    ids = index.nearestNeighbor(geometry, 1)
    return min(index.geometry(line_id).distance(geometry) for line_id in ids)


# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: int(row["value"]) for row in csv.DictReader(f) if row["check"] == "distances"}
min_correct = settings["min_correct"]
result_file = project_folder / "output" / "check_distances.csv"

# Check the input
names = ["check_sample", "buildings_bands", "lines_btn", "lines_osm", "lines_ideas"]
layers = {}
for name in names:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
sample = layers["check_sample"]
outcomes = {"measured", "no_line_100m", "hidden_trees", "image_quality", "no_building"}
measured = {}
for building in sample.getFeatures():
    if building["seen_note"] not in outcomes:
        raise ValueError(f"an outcome outside the list: {building['seen_note']}")
    measured[building["localId"]] = building["seen_distance_m"]   # None: no measurement
if len(measured) != 100:
    raise ValueError(f"{len(measured)} buildings in check_sample, expected 100")
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
tool_record = {b["localId"]: (b["distance_m"], b["line_source"]) for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
if len(tool_band) != len(measured):
    raise ValueError("some sampled buildings are not in buildings_bands")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
map_band = {}
map_distance = {}
nearest_of_three = {}
for name in ["lines_btn", "lines_osm", "lines_ideas"]:
    index = QgsSpatialIndex(layers[name].getFeatures(), flags=flags)
    distances = {b["localId"]: nearest_distance(index, b.geometry()) for b in sample.getFeatures()}
    map_distance[name] = distances
    map_band[name] = {local_id: core.band_for_distance(d, bands) for local_id, d in distances.items()}
    for local_id, d in distances.items():
        nearest_of_three[local_id] = min(d, nearest_of_three.get(local_id, d))
seen_band = {local_id: None if d is None else core.band_for_distance(d, bands) for local_id, d in measured.items()}


def confirmed(reference: dict) -> int:
    """Buildings whose measured band equals the reference band; no measurement is not confirmed."""
    return sum(1 for local_id in measured if seen_band[local_id] is not None and seen_band[local_id] == reference[local_id])


rows = [("main: BTN", confirmed(map_band["lines_btn"]), len(measured)),
        ("second: tool (BTN and OpenStreetMap)", confirmed(tool_band), len(measured))]
for name, label in [("lines_btn", "BTN"), ("lines_osm", "OpenStreetMap"), ("lines_ideas", "IDEAS")]:
    rows.append((f"each map: {label}", confirmed(map_band[name]), len(measured)))
for band in range(1, len(bands) + 1):
    in_band = {local_id: b for local_id, b in tool_band.items() if b == band}
    ok = sum(1 for local_id in in_band if seen_band[local_id] == band)
    rows.append((f"sampled band {band}: tool", ok, len(in_band)))
# the calculation: the tool stores distances to the centimetre, so equal means within 0.01 m
largest_difference = max(abs(d - map_distance["lines_btn"][local_id])
                         for local_id, (d, source) in tool_record.items() if source == "BTN")
# completeness: how many maps hold no line as near as the line seen on the orthophoto
missing = {count: 0 for count in range(4)}
for local_id in measured:
    if seen_band[local_id] is not None:
        count = sum(1 for name in map_band if map_band[name][local_id] > seen_band[local_id])
        missing[count] += 1
gaps = sum(1 for local_id in measured if seen_band[local_id] is not None
           and seen_band[local_id] < core.band_for_distance(nearest_of_three[local_id], bands))
no_measurement = sum(1 for d in measured.values() if d is None)

# Check the result
if sum(n for label, ok, n in rows if label.startswith("sampled band")) != len(measured):
    raise ValueError("the sampled bands do not add up to the sample")
if largest_difference >= 0.01:
    raise ValueError(f"the distance to BTN differs from the tool's by {largest_difference:.3f} m")
print(f"the tool's calculation reproduced: largest difference {largest_difference:.3f} m")
main_ok = rows[0][1]
verdict = "passed" if main_ok >= min_correct else "failed"
print(f"no measurement: {no_measurement}; possible gaps in the maps: {gaps}")
print("line seen on the orthophoto missing from 0, 1, 2, 3 maps:", [missing[count] for count in range(4)])
for label, ok, n in rows:
    low, high = wilson(ok, n)
    print(f"{label:40} {ok:3} of {n:3}  95 % interval {low:.3f}-{high:.3f}")
print(f"threshold: at least {min_correct} of 100 confirmed in the main comparison; the check {verdict}")

# Save: totals only
with open(result_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["comparison", "confirmed", "buildings", "wilson_low", "wilson_high"])
    for label, ok, n in rows:
        writer.writerow([label, ok, n, *wilson(ok, n)])
    writer.writerow(["possible gaps in the maps", gaps, len(measured), "", ""])
    for count in range(4):
        writer.writerow([f"line seen missing from {count} of 3 maps", missing[count], len(measured), "", ""])
print(f"saved: {result_file.name}, {len(rows) + 5} rows")
```

Строки, которых в консоли не было:

| Строка | Что делает |
|---|---|
| `settings = {row["parameter"]: int(row["value"]) … if row["check"] == "distances"}` | настройки проверки расстояний из файла проверок одним словарём |
| `None if d is None else core.band_for_distance(d, bands)` | у здания без измерения интервала нет |
| `largest_difference = max(abs(…) for … if source == "BTN")` | наибольшая разница между нашим расстоянием до BTN и записанным инструментом |
| `missing = {count: 0 for count in range(4)}` | счётчики «линии с фото нет на 0, 1, 2, 3 картах» |
| `def confirmed(reference)` | одна функция для всех сравнений: меняется только то, с чем сравниваем |
| `nearest_of_three.get(local_id, d)` | значение по ключу, а если ключа ещё нет — `d`; так первая карта задаёт начальное значение |
| `f"{label:40} {ok:3} …"` | `:40` и `:3` — ширина поля в символах, чтобы столбцы стояли ровно |
| `writer.writerow([label, ok, n, *wilson(ok, n)])` | `*` раскладывает пару границ на два отдельных значения строки |
| `open(result_file, "w", …)` | `"w"` — записать файл заново: итог считается из тех же данных и выходит тем же |
| `outcomes = {"measured", …}`, `not in outcomes` | множество из пяти допустимых исходов; `not in` — «значения в нём нет» |
| `label.startswith("sampled band")` | `True`, если строка начинается с этих слов: так из всех строк итога берём пять строк по интервалам |
| `csv.writer(f)`, `writer.writerow(список)` | пишет таблицу списками значений: один `writerow` — одна строка файла; словарей у нас нет, поэтому `DictWriter` не нужен |

## Запускаем

Сохраняем скрипт и нажимаем **Run Script**:

```
the tool's calculation reproduced: largest difference 0.005 m
no measurement: 0; possible gaps in the maps: 3
line seen on the orthophoto missing from 0, 1, 2, 3 maps: [53, 20, 24, 3]
main: BTN                                 70 of 100  95 % interval 0.604-0.781
second: tool (BTN and OpenStreetMap)      74 of 100  95 % interval 0.646-0.816
each map: BTN                             70 of 100  95 % interval 0.604-0.781
each map: OpenStreetMap                   56 of 100  95 % interval 0.462-0.653
each map: IDEAS                           63 of 100  95 % interval 0.532-0.718
sampled band 1: tool                      11 of  20  95 % interval 0.342-0.742
sampled band 2: tool                       9 of  20  95 % interval 0.258-0.658
sampled band 3: tool                      18 of  20  95 % interval 0.699-0.972
sampled band 4: tool                      20 of  20  95 % interval 0.839-1.000
sampled band 5: tool                      16 of  20  95 % interval 0.584-0.919
threshold: at least 90 of 100 confirmed in the main comparison; the check failed
saved: check_distances.csv, 15 rows
```

## Проверяем результат вторым способом

Каждое число скрипта мы уже получили в консоли другим кодом: разницу в полсантиметра, 70 и 74, интервалы Уилсона, 70, 56 и 63 по картам, 11, 9, 18, 20 и 16 по интервалам, 53, 20, 24 и 3 для полноты карт. Числа совпали. Три «возможных пропуска» по правилу — это те же 3 здания, у которых линия всех трёх карт попала в более далёкий интервал, чем на фото.

Откроем таблицу итога в любом текстовом редакторе: 16 строк, первая — заголовок. Номеров зданий в ней нет.

## Что значит этот результат

**Инструмент считает верно.** Расстояние до BTN, посчитанное заново, совпало с расчётом инструмента до сантиметра. На тех картах, что у него есть, инструмент делает ровно то, что должен.

**Проверка по правилу не пройдена: 70 из 100 при пороге 90.** Это число записано в правиле заранее, и его мы не меняем: в этом смысл регистрации. Но причина провала — не расчёт, а данные:

1. **Карты линий неполные.** У 47 зданий из 100 линии на металлических опорах, которую видно на фото, нет хотя бы на одной из трёх карт (с запасом 10 м — у 44). Здания, у которого видимой линии точно нет ни на одной карте, проверка не нашла: три возможных пропуска по правилу — линии, нарисованные на 1,4–7,7 м дальше. Нанесённые линии в целом лежат там, где надо, — у 86,9 % длины линий BTN линия OpenStreetMap лежит в пределах 10 м [10], — но нанесены не все линии.
2. **Линии идут не по одной.** Рядом с домами часто проходят несколько линий параллельно и пересекаются, и карта с фото могут показывать разные линии одного коридора.
3. **Фото и карты считают разные линии.** У 19 зданий на карте есть более близкая линия класса 01 или без указанного напряжения — вероятно, на столбах, которые мы на фото сознательно не отмечали.

Lena — разведочный муниципалитет, поэтому это разведочный результат.

**Что из этого следует для инструмента.** Качество результата LineReach упирается в полноту карт линий, а не в расчёт. Открытые карты — BTN, OpenStreetMap, IDEAS — неполные. Полные данные о линиях есть у тех, кто ими владеет: у компаний, которые управляют электрическими сетями. Поэтому инструмент должен уметь принимать слой линий, который даёт пользователь, — например, полученный от сетевой компании, — вместо открытых карт или вместе с ними. Тогда тот же верный расчёт будет опираться на полные данные. Это требование мы запишем в задание `docs/SPEC.md` вместе с версией 0.1 и заложим в алгоритм Processing и в плагин: слой линий становится параметром запуска.

Результат мы не прячем и не подгоняем. Он идёт в задание, в статью и в журнал регистрации исследования `docs/OSF-LOG.md` — вместе с правилом, по которому получен, и с отклонением, которое мы сделали по ходу. Журнал ведём мы для зарегистрированного LineReach study, и он лежит в репозитории LineReach [2]; тому, кто повторяет работу на своих данных без зарегистрированного исследования, вести его не нужно.

## Это интересно

Эдвин Бидуэлл Уилсон предложил свой интервал в 1927 году в статье из четырёх страниц [6]. А учебники ещё долго давали простую формулу «доля плюс-минус 1,96 стандартной ошибки». В 2001 году Браун, Цай и Дасгупта показали, что эта формула ведёт себя хаотично: при некоторых долях и размерах выборки её «95-процентный» интервал накрывает настоящую долю гораздо реже, и учебные советы о том, когда ей можно верить, ненадёжны [7]. Для небольших выборок они рекомендовали интервал Уилсона.

Чем он лучше, видно на крайнем случае. Если подтвердились все 20 из 20, простая формула даёт интервал нулевой ширины: «ровно 100 %, никакой неопределённости». У Уилсона для 20 из 20 нижняя граница — 0,839: двадцать зданий не могут доказать, что ошибок не бывает вообще. Это ровно наш четвёртый интервал расстояния: 20 из 20.

## Секреты программиста

**Правило до данных.** Самая надёжная защита от подгонки — записать и опубликовать, с чем сравниваешь, до того, как увидишь результат. Дата публикации это и подтверждает.

**Одна функция — много сравнений.** `confirmed(reference)` считает одно и то же в пяти сравнениях. Если бы для каждого сравнения был свой цикл, рано или поздно в одном из них появилась бы опечатка, и числа перестали бы быть сравнимыми.

**Округление — не ошибка, но его надо узнать в лицо.** Разница в полсантиметра между двумя расчётами одного расстояния — это два знака после запятой в поле `distance_m`. Прежде чем искать ошибку, посмотрим, с какой точностью хранится число.

**Публикуются итоги, а не дома.** Таблица итога содержит только счёт. По ней нельзя найти ни одного здания.

## Новые термины

| Термин | Что значит |
|---|---|
| подтверждённое здание | здание, у которого интервал на ортофото совпал с интервалом эталона |
| план ответа (response design) | правило, по которому эталон присваивает ответ; должен совпадать с тем, что изображает карта |
| доверительный интервал, интервал Уилсона | пределы, в которых, скорее всего, лежит настоящая доля; для долей и небольших выборок — формула Уилсона |
| стандартная ошибка | мера того, насколько доля меняется от одной случайной выборки к другой |
| `math.sqrt(x)` | квадратный корень |
| `sum(1 for … if …)` | сколько элементов, для которых условие верно |
| полнота карты линий | есть ли на карте все линии, которые стоят на месте |
| возможный пропуск в картах | здание, у которого линия на снимке ближе любой линии трёх карт |
| скрипт итога проверки | `scripts/06_07_check_result.py` |
| таблица итога проверки | `output/check_distances.csv`, только итоговые числа |

## Возможные ошибки

**`TypeError: '<' not supported between instances of 'NoneType' and 'int'`** в консоли — в слое выборки есть здания без измерения (исходы `hidden_trees`, `image_quality`, `no_building`), и `band_for_distance` получила `None`. В консольных ячейках урока таких зданий нет; скрипт итога их учитывает: интервал `None`, здание не подтверждено.

**`ValueError: an outcome outside the list: None`** — у какого-то здания не выбран исход. Возвращаемся к таблице атрибутов слоя выборки и в поле `seen_note` выбираем исход из списка.

**`ValueError: some sampled buildings are not in buildings_bands`** — слой интервалов пересчитан после выборки, и номера зданий поменялись. Выборка и слой интервалов должны быть из одного расчёта.

**`KeyError: 'min_correct'`** — в файле проверок нет строки `distances,min_correct,…`.

## Проверьте на своих данных

**Сколько зданий без измерения.** Если у вас много исходов `hidden_trees` или `image_quality`, по правилу они идут против инструмента. Посчитайте их отдельно и напишите рядом с итогом: «не подтверждено, потому что не видно» — совсем не то же, что «не подтверждено, потому что далеко».

**Что изображает ваш эталон.** Если вы отмечали и линии на столбах, главным сравнением может быть интервал инструмента. Решите это до соединения данных и запишите.

**Итог по интервалам важнее общего числа.** В выборке по 20 зданий из каждого интервала, а в муниципалитете интервалы очень разного размера: в пятом у нас 2610 зданий, в первом 53. Поэтому «74 из 100» — это не доля верных интервалов среди всех зданий муниципалитета, а счёт по выборке с равными долями интервалов, как записано в правиле. Что выборка говорит о каждом интервале, показывает итог по интервалам.

## Три вопроса

1. Почему правило сравнения нужно было записать до того, как мы соединили измеренное с посчитанным?

:::{dropdown} Ответ
Иначе можно было бы посмотреть на результат и выбрать то сравнение, где совпадений больше. Записанное и опубликованное заранее правило показывает, что выбор сделан не по результату.
:::

2. Проверка по правилу не пройдена. Значит ли это, что инструмент считает неверно?

:::{dropdown} Ответ
Нет. Расстояние до BTN, посчитанное заново, совпало с расчётом инструмента до сантиметра. Расходятся данные: у 47 зданий из 100 линии, которая видна на фото, нет хотя бы на одной из трёх карт; а у 19 на карте есть более близкая линия, которую фото не отмечало, — вероятно, на столбах. Поэтому инструмент должен уметь принимать более полные данные о линиях, например от сетевой компании.
:::

3. Почему для доли подтверждённых мы берём интервал Уилсона, а не «долю плюс-минус 1,96 стандартной ошибки»?

:::{dropdown} Ответ
Простая формула для долей и небольших выборок накрывает настоящую долю реже обещанных 95 %, а при 20 из 20 даёт интервал нулевой ширины. Интервал Уилсона ведёт себя надёжнее; его рекомендуют для таких случаев.
:::

## Три задания

1. Каков интервал Уилсона для первого интервала инструмента, где подтвердилось 11 из 20 зданий? Функция `wilson` из урока.

:::{dropdown} Ответ
```python
wilson(11, 20)
```

```
(0.342, 0.742)
```

От 34 % до 74 %: на 20 зданиях интервал очень широкий.
:::

2. На сколько процентных пунктов главное сравнение не дотянуло до порога? После запуска скрипта имя `confirmed` в консоли занято его функцией; число подтверждённых в главном сравнении скрипт держит в `main_ok`.

:::{dropdown} Ответ
```python
100 * main_ok / len(measured) - 90
```

```
-20.0
```

На 20 пунктов: 70 % против 90 %.
:::

3. Сколько жилищ во всех зданиях первого интервала инструмента, ближе 10 м к линии, во всём муниципалитете? Слой интервалов.

:::{dropdown} Ответ
```python
sum(b["numberOfDwellings"] for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["band"] == 1)
```

```
151
```

151 жилище. В этом интервале фото и карты согласны только у 11 зданий из 20, меньше лишь во втором интервале, 9 из 20. Это самые близкие к линиям дома, и для них полнота карт важнее всего.
:::

## Источники

1. LineReach, правила проверки `CHECKS.md`: записи от 22 и 23 декабря 2026 года (выборка, как шла проверка, правило сравнения и поправка к нему). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
2. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): раздел 9 (проверки), раздел 10 (Lena — разведочный муниципалитет). <https://doi.org/10.17605/OSF.IO/2CF6X> ; журнал регистрации `docs/OSF-LOG.md` в репозитории LineReach: <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
3. P. Olofsson, G. M. Foody, M. Herold, S. V. Stehman, C. E. Woodcock, M. A. Wulder, «Good practices for estimating area and assessing accuracy of land change», Remote Sensing of Environment, 148, 2014, с. 42–57. <https://doi.org/10.1016/j.rse.2014.02.015>
4. S. V. Stehman, G. M. Foody, «Key issues in rigorous accuracy assessment of land cover products», Remote Sensing of Environment, 231, 2019, 111199. <https://doi.org/10.1016/j.rse.2019.05.018>
5. G. M. Foody, «Ground Truth in Classification Accuracy Assessment: Myth and Reality», Geomatics, 4, 2024, с. 81–90. <https://doi.org/10.3390/geomatics4010005>
6. E. B. Wilson, «Probable Inference, the Law of Succession, and Statistical Inference», Journal of the American Statistical Association, 22 (158), 1927, с. 209–212. <https://doi.org/10.1080/01621459.1927.10502953>
7. L. D. Brown, T. T. Cai, A. DasGupta, «Interval Estimation for a Binomial Proportion», Statistical Science, 16 (2), 2001, с. 101–133. <https://doi.org/10.1214/ss/1009213286>
8. E. C. Willroth, O. E. Atherton, «Best Laid Plans: A Guide to Reporting Preregistration Deviations», Advances in Methods and Practices in Psychological Science, 7 (1), 2024. <https://doi.org/10.1177/25152459231213802>
9. Ответы кода получены у нас 23.12.2026 в QGIS 4.4.0 (macOS) на слое выборки (измерения на ортофото PNOA 22–23.12.2026), слое интервалов (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026) и линиях IDEAS 1:5000 (полёт 2003 года). Ячейки о трёх возможных пропусках добавлены и выполнены 28.12.2026 в QGIS 4.4.0 на тех же слоях.
10. LineReach, допущения `docs/ASSUMPTIONS.md`, A3: совпадение линий BTN и OpenStreetMap в Lena (83,0 % и 86,9 % длины BTN в пределах 5 и 10 м от OpenStreetMap). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
11. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», раздел 4.1 «Exactitud posicional»: 4.1.1 — средняя квадратическая ошибка 3 м, 4.1.2 — наибольшая ошибка 5 м; обе величины измеряют на чётко опознаваемых точках. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (открыто 02.12.2026).
