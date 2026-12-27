---
title: "Ортофото и выборка для проверки расстояний"
---

## Где мы остановились

У каждого жилого здания Lena есть расстояние до ближайшей линии и интервал. Слой интервалов `buildings_bands` — 4183 здания с полями `distance_m` (расстояние от стены до оси ближайшей линии в метрах) и `band` (номер интервала от 1 до 5). Карта интервалов готова и сохранена в PDF с легендой, масштабной линейкой и подписями источников.

Всё это посчитано по картам: линии взяты с карт BTN и OpenStreetMap, здания — из кадастра. Но карта — не местность. Линию могли нарисовать в нескольких метрах от настоящей, здание могли снести или построить после съёмки. Правда ли дом, который у нас стоит ближе 10 метров к линии, стоит так и на самом деле?

Сегодня мы подготовим проверку, которая ответит на этот вопрос: подключим аэрофотоснимок и честно, случайно выберем дома, которые проверим на нём глазами.

Файлы и слои урока. Четыре имени новые, и так мы будем называть их до конца книги:

| Файл или слой | Как мы его называем | Что это |
|---|---|---|
| `linereach_lena.qgz` | **проект QGIS** | файл проекта в рабочей папке `linereach_lena` |
| слой `buildings_bands` | **слой интервалов** | жилые здания Lena с расстоянием и интервалом |
| слой `pnoa` | **слой ортофото** | новый: ортофотоплан PNOA из картографической службы IGN; на диск не скачивается |
| `config/checks.csv` в папке инструмента `linereach` | **файл проверок** | новый: размеры выборок, пороги и зерно случайности для проверок |
| `scripts/06_06_check_sample.py` | **скрипт выборки** | новый: выбирает дома для проверки и сохраняет их |
| слой `check_sample` в файле `output/checks.gpkg` | **слой выборки** | новый: 100 домов для проверки, с двумя пустыми полями для того, что мы увидим на ортофото |

## Где мы в проекте

LineReach отвечает на вопрос: какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. Первая версия инструмента, 0.1, отвечает на первую половину: кто живёт рядом с линиями. Расстояния посчитаны, таблица и карта готовы. Осталось последнее, без чего этим числам нельзя верить: проверить их по независимому источнику.

Как именно проверять, мы решили заранее, до первого расчёта, и записали в файл правил проверки инструмента `CHECKS.md`, а потом в регистрацию LineReach study на OSF. Правило такое: случайная выборка домов у линий и вдали от них проверяется глазами на ортофотоплане PNOA; провал — если на снимке дом явно в другом интервале, чем посчитал инструмент. 16 декабря правило стало измеримым: по 20 домов из каждого интервала, всего 100, выбранных случайно с записанным зерном; проверка провалена, если в своём интервале окажется меньше 90 из 100.

Проверка идёт в три шага. Сегодня — ортофото, правило выбора и сама выборка: 100 домов. Потом — ручная работа: каждый из 100 домов найти на ортофото и измерить расстояние до линии. Затем — подсчёт: сколько домов подтвердилось, с какой точностью мы это знаем, и итог проверки. После него для версии 0.1 останется последний шаг — карта того, где три карты линий расходятся.

Почему всё это так строго — с зерном, записанным заранее, и проверкой «вслепую»? Потому что проверка, которую подгоняют под результат, ничего не доказывает. Если выбирать дома самим, невольно возьмёшь те, где всё видно хорошо. Если знать, какой интервал посчитал инструмент, невольно измеришь так, чтобы совпало. Случайный выбор с зерном, опубликованным до выбора, и измерение без подсказки закрывают обе дыры. Для LineReach study это первая проверка из зарегистрированных, и её итог — результат исследования, каким бы он ни был. Lena — разведочный муниципалитет, поэтому и итог проверки на Lena — разведочный [6].

## Подготовка: проект и слой интервалов

Откроем проект `linereach_lena.qgz` и консоль Python (**Plugins → Python Console**) (ответы в этом уроке — наши [7]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

Порядок имён может быть другим. Нужен слой интервалов `buildings_bands`. Компьютер должен быть подключён к интернету: ортофото мы будем смотреть прямо из картографической службы IGN.

```python
project = QgsProject.instance()
```

## Что мы хотим узнать

Как выбрать 100 домов для проверки так, чтобы выбор был случайным, повторяемым и не зависел от нас, и как подготовить их к проверке глазами на ортофото, не видя посчитанных расстояний.

Картина урока:

```
config/checks.csv: buildings_per_band 20, seed 20261222   <- written and published BEFORE the draw
        |
buildings_bands: 4183 buildings, field band
        |  the localId of every band, sorted
        |  random.Random(seed).sample(ids, 20)   for band 1, 2, 3, 4, 5
        v
check_sample in output/checks.gpkg: 100 outlines, only localId
        + seen_distance_m (empty) + seen_note (empty)
        |
        |  by eye on the PNOA orthophoto, blind: no band, no distance in view
        v
100 distances measured on the orthophoto  ->  then: compared with the computed bands
```

Схема читается сверху вниз. Наверху — файл проверок: в нём сколько домов брать из интервала и зерно случайности. Стрелка влево говорит главное: зерно записано и опубликовано до того, как дома выбраны. Ниже — слой интервалов: 4183 здания, у каждого номер интервала. Из каждого интервала берём кадастровые номера зданий, сортируем их и случайно выбираем 20 — для интервалов с 1 по 5 по очереди. Получается слой выборки: 100 контуров зданий, у которых оставлен только кадастровый номер и добавлены два пустых поля, для расстояния и для заметки. Расстояния и интервала в слое выборки нет: проверка идёт вслепую. Дальше — ручная работа на ортофото, и внизу — 100 измеренных расстояний, которые мы потом сравним с посчитанными.

По шагам:

1. **Ортофото.** Слой из картографической службы и дата съёмки.
2. **Зерно случайности.** Почему случайность, которую можно повторить, — не противоречие.
3. **Правило — до выборки.** Записываем зерно и правило проверки и публикуем их.
4. **Выборка.** 20 домов из каждого интервала и слой для проверки вслепую.

Новое умение урока — подключить растровый слой из картографической службы и сделать случайную выборку, которую можно повторить. Код относится к слою QGIS, а сама выборка — к правилам исследования.

Проверка урока: в выборке ровно по 20 домов из каждого интервала, все разные, и та же выборка получается заново из того же зерна.

## Данные урока

Новый источник один — ортофотоплан PNOA (Plan Nacional de Ortofotografía Aérea): аэрофотоснимки всей Испании, приведённые к карте, так что по ним можно мерить расстояния. Его публикует IGN через картографическую службу WMS `https://www.ign.es/wms-inspire/pnoa-ma`, слой `OI.OrthoimageCoverage` [1]. Мы ничего не скачиваем: QGIS запрашивает у службы картинку того места, которое сейчас на экране. Лицензия — CC BY 4.0, подпись, как её пишет сама служба:

```
CC BY 4.0 scne.es
```

Остальные данные — слой интервалов (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026) в EPSG:25830.

## Кирпичик 1. Ортофото

Растровый слой — слой из картинки, а не из точек, линий и площадей — в PyQGIS это `QgsRasterLayer` [3]. Как и векторный слой, он получает три вещи: откуда брать данные, имя слоя и провайдера — того, кто умеет эти данные читать. Для картографической службы WMS провайдер называется `"wms"`, а «откуда» — строка с настройками запроса:

```python
uri = "crs=EPSG:25830&format=image/jpeg&layers=OI.OrthoimageCoverage&styles=&url=https://www.ign.es/wms-inspire/pnoa-ma"
```

| Часть строки | Что значит |
|---|---|
| `crs=EPSG:25830` | в какой системе координат просить картинку — в нашей, в метрах |
| `format=image/jpeg` | в каком формате: снимки в JPEG легче |
| `layers=OI.OrthoimageCoverage` | какой слой службы: ортофото |
| `styles=` | стиль слоя; пусто — стиль по умолчанию |
| `url=https://www.ign.es/wms-inspire/pnoa-ma` | адрес службы |
| `&` | разделитель между настройками |

```python
ortho = QgsRasterLayer(uri, "pnoa", "wms")
```

```python
ortho.isValid(), ortho.crs().authid(), ortho.providerType()
```

```
(True, 'EPSG:25830', 'wms')
```

Слой открылся, система координат наша, провайдер — WMS. Добавим его в проект:

```python
project.addMapLayer(ortho)
```

```
<QgsRasterLayer: 'pnoa' (wms)>
```

Новый слой ляжет в панели **Layers** сверху и закроет всё остальное. Перетащим `pnoa` мышкой в самый низ списка слоёв: снимок должен быть подложкой.

Снимок PNOA — не один полёт, а мозаика из снимков разных лет и разного разрешения [1]. Какой снимок под Lena? У той же службы есть второй слой, `OI.MosaicElement`: границы кусков мозаики с датой съёмки и разрешением каждого. Откроем его как слой, но в проект добавлять не будем:

```python
dates = QgsRasterLayer("crs=EPSG:25830&format=image/png&layers=OI.MosaicElement&styles=&url=https://www.ign.es/wms-inspire/pnoa-ma", "pnoa_dates", "wms")
```

```python
dates.isValid()
```

```
True
```

Спросим у этого слоя, что лежит в центре муниципалитета. Центр — середина охвата слоя границы, `extent().center()`:

```python
centre = project.mapLayersByName("boundary")[0].extent().center()
```

Метод `identify` у провайдера отвечает, что служба знает об этой точке; `Qgis.RasterIdentifyFormat.Text` просит ответ простым текстом:

```python
answer = dates.dataProvider().identify(centre, Qgis.RasterIdentifyFormat.Text)
```

`answer.results()` — словарь ответа: в нём по записи на каждый слой службы, о котором мы спросили [3]. Мы спросили об одном, его ключ — `0`. `print` показывает текст под этим ключом как есть, с переводами строк:

```python
print(answer.results()[0])
```

```
GetFeatureInfo results:

Layer 'OI.MosaicElement'
  Feature 29: 
    FECHA = '2023-09'
    RESOLUCION = '0.25'
```

В центре Lena снимок сентября 2023 года (`FECHA` — дата), разрешение 0,25 метра (`RESOLUCION`): один пиксель снимка — квадрат 25 на 25 сантиметров на местности. Этого хватает, чтобы увидеть опоры линий и их тени. Запомним и другое: снимок 2023 года, а кадастр — 2026-го. Дом, построенный после съёмки, на снимке не найдётся, и это тоже надо будет записать.

**Коротко:** растровый слой из картографической службы — `QgsRasterLayer(строка запроса, имя, "wms")`; дату и разрешение снимка в точке даёт слой `OI.MosaicElement` той же службы через `identify`.

## Кирпичик 2. Зерно случайности

Выбирать дома мы будем случайно. Случайные числа в Python даёт модуль `random` [4]. Подключим его:

```python
import random
```

Генератор случайных чисел в компьютере — это формула: каждое следующее число получается из предыдущего. С какого числа формула начинает, называется **зерном** (seed). Создадим генератор с зерном `20261222` и попросим два случайных числа от 0 до 1:

```python
rng = random.Random(20261222)
```

```python
rng.random(), rng.random()
```

```
(0.49389909891675343, 0.18969927050933622)
```

Создадим генератор заново с тем же зерном:

```python
rng = random.Random(20261222)
```

```python
rng.random(), rng.random()
```

```
(0.49389909891675343, 0.18969927050933622)
```

Те же два числа. А с другим зерном — другие:

```python
rng = random.Random(20261223)
```

```python
rng.random(), rng.random()
```

```
(0.6676783304610716, 0.5077166010769291)
```

Вот почему «случайно» и «повторяемо» не противоречат друг другу. Числа, которые выдаёт генератор, ведут себя как случайные: мы не можем их предсказать, и они не зависят от того, какие дома нам нравятся. Но кто знает зерно, получит ту же последовательность и проверит, что выборка не подобрана руками.

Есть одна оговорка. Python обещает одно и то же только для самих чисел `random()`; другие функции модуля, в том числе выбор из списка, могут измениться в новой версии Python [4]. Поэтому вместе с зерном мы записываем и версию Python:

```python
import sys
```

```python
sys.version.split()[0]
```

```
'3.12.11'
```

Python 3.12 — тот, что внутри QGIS 4.4. `sys.version` — полная строка версии, `split()` режет её по пробелам, `[0]` берёт первое слово, номер.

Зерно мы возьмём `20261222` — дату, когда делается выборка. Это не хитрость: любое число годится, если оно записано и опубликовано до выбора. Дата просто удобна: по ней видно, когда выборку делали.

**Коротко:** `random.Random(зерно)` — генератор случайных чисел; с тем же зерном он даёт ту же последовательность, поэтому выборку можно повторить и проверить.

## Кирпичик 3. Правило — до выборки

Зерно и то, как мы будем судить о каждом доме, должны быть записаны и опубликованы **до** того, как дома выбраны. Иначе никто не сможет убедиться, что мы не перебрали несколько зёрен и не оставили то, которое дало удобные дома.

Размеры выборок и пороги провала записаны в правилах проверки инструмента `CHECKS.md` 16 декабря 2026 года, до того как для исследования было обработано хоть одно здание [2]. Сами числа правила хранят в файле настроек. Создадим его в своей папке инструмента и добавим в него зерно. Откроем в VS Code папку инструмента `linereach`, создадим в папке `config` файл `checks.csv` (**File → New File**, затем **File → Save As…**, имя `checks.csv`) и впишем в него девять строк — строку заголовка и восемь настроек — ровно так; после запятых, которые разделяют поля, пробелов нет:

```
check,parameter,value,unit,reason
distances,buildings_per_band,20,buildings,our choice: 100 buildings in all give the share in the right band to about 6 percentage points either way (95 %) when the share is near 90 %
distances,min_correct,90,buildings out of 100,our choice: at most one building in ten in another band
dwellings,max_difference,10,percent,our choice: the cadastre and the census count dwellings differently; a larger difference must be explained
travel_time,pairs,30,station-building pairs,our choice
travel_time,max_ratio,10,times,the rule names a time of a different order of magnitude
robustness,top_sections,20,line sections,our choice
robustness,min_kept,10,line sections,our choice: at least half of the top sections stay
distances,seed,20261222,number,our choice: the date on which the sample is drawn; recorded and published before the draw
```

Это **файл проверок**. Каждая строка — одна настройка одной проверки: какая проверка (`check`), какая настройка (`parameter`), значение (`value`), единицы (`unit`) и почему так (`reason`). Последняя строка — новая: зерно.

Проверим, что консоль читает файл так, как мы ждём. Путь к файлу собираем от папки проекта, как в скрипте таблицы:

```python
checks_file = Path(project.homePath()).parent / "linereach" / "config" / "checks.csv"
```

```python
import csv
```

Файл открываем через `with`, и он сам закроет файл, когда блок кончится. Из строк файла оставляем те, что относятся к проверке расстояний. Это одна ячейка из двух строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
with open(checks_file, newline="", encoding="utf-8") as f:
    rows = [row for row in csv.DictReader(f) if row["check"] == "distances"]
```

```python
[(row["parameter"], row["value"]) for row in rows]
```

```
[('buildings_per_band', '20'), ('min_correct', '90'), ('seed', '20261222')]
```

Три настройки проверки расстояний: 20 домов на интервал, порог 90, зерно.

Теперь правила. Сначала — запись о размерах выборок и порогах, та самая, от 16 декабря. Откроем файл правил проверки `CHECKS.md` папки инструмента и в разделе `## Changes to these rules` вместо строки `None yet.` впишем:

```
- **16 December 2026.** Sample sizes and failure thresholds are fixed, as section 9 of the registered analysis plan requires ("sample sizes are fixed in the tool's settings before the confirmatory runs"). The values are in `config/checks.csv`, each with its reason; they are our choice. Distances: 20 residential buildings per distance band, drawn at random with a recorded seed, 100 in all; failure if fewer than 90 of them lie in the computed band on the orthophoto. Dwellings: failure if the cadastre total of the municipality differs from the INE 2021 census count by more than 10 % and the difference is not explained. Travel time: 30 station-building pairs drawn at random; failure if any pair differs from openrouteservice by a factor of more than 10 (an order of magnitude). Robustness: failure if fewer than 10 of the 20 top-priority line sections stay among the top 20. The wording of the rules above does not change; these numbers make them measurable.
```

В записи — все четыре проверки с числами. Расстояния: по 20 жилых зданий из интервала, 100 всего; провал — меньше 90 из них в посчитанном интервале. Жилища: провал — кадастр расходится с переписью INE 2021 года больше чем на 10 % и расхождение не объяснено. Время в пути: 30 пар «пожарная часть — здание»; провал — хоть одна пара отличается от openrouteservice больше чем в 10 раз. Устойчивость: провал — из 20 участков линий с наивысшим приоритетом среди первых 20 осталось меньше 10. Это те же числа, что в файле проверок. В записях стоят наши даты; повторяя работу на своих данных, ставим день, когда пишем.

Теперь правило — как судить о каждом доме. В конец того же раздела допишем:

```
- **22 December 2026.** Distances: how the sample is drawn and how each building is judged, fixed and published before the draw. The seed is recorded in `config/checks.csv` (20261222). For each distance band, the identifiers (`localId`) of its residential buildings are sorted, and 20 are drawn with `random.Random(seed).sample` in Python 3.12 (the Python of QGIS 4.4), band 1 first and band 5 last, from one generator. Each building is judged on the PNOA orthophoto without its computed distance or band in view. The distance from the building to the nearest overhead line seen on the orthophoto (pylons, poles or conductors) is measured and recorded in metres; where it is clear that no line runs within 100 m, 100 m is recorded; where a line cannot be seen clearly enough to measure, nothing is recorded and the reason is noted. A building is confirmed when its measured distance falls in its computed band; a building with no measurement is not confirmed. The failure threshold does not change: fewer than 90 of 100 confirmed. The first draw is made on Lena, the exploratory municipality, and its result is reported as exploratory.
```

Разберём, что мы записали. Из каждого интервала сортируем кадастровые номера зданий и выбираем 20 одним генератором с нашим зерном, начиная с интервала 1. Каждый дом смотрим на ортофото, не видя посчитанного расстояния и интервала. Мерим расстояние от дома до ближайшей линии, которая видна на снимке, — по опорам или проводам — и записываем в метрах. Если ясно, что ближе 100 метров линии нет, пишем 100. Если линию нельзя разглядеть достаточно, чтобы мерить, не пишем ничего и записываем причину. Дом подтверждён, если измеренное расстояние попадает в посчитанный интервал; дом без измерения не подтверждён. Порог прежний: меньше 90 подтверждённых из 100 — провал.

Последнее правило — строгое и намеренно не в нашу пользу. Дом, у которого линия не видна, мы могли бы просто выбросить из подсчёта, и доля подтверждённых стала бы выше. Но тогда мы сами решали бы, какие дома считать, — ровно то, от чего защищает случайная выборка.

И запишем в реестр данных `docs/DATA.md`, в таблицу `## Downloads`, вместо строки `| D5 | not yet | | | |`:

```
| D5 | IGN map service (WMS) `https://www.ign.es/wms-inspire/pnoa-ma`, layer `OI.OrthoimageCoverage`; the flight date and resolution of each part are given by the layer `OI.MosaicElement` of the same service | PNOA máxima actualidad: at the centre of Lena, flight of 2023-09, 0.25 m | 2026-12-22 | viewed through the service, not downloaded; EPSG:25830; attribution `CC BY 4.0 scne.es`, as the service states (`AccessConstraints`) |
```

Сохраним все три файла (**Cmd+S** на macOS, **Ctrl+S** на Windows и Linux). Теперь главное: опубликовать их до выборки. Сделаем коммит и отправим его на GitHub — командами, которые мы уже знаем:

```
git add config/checks.csv CHECKS.md docs/DATA.md
git commit -m "Checks: sample sizes and thresholds; distance check: the seed and how each building is judged, before the draw; data register: the PNOA orthophoto"
git push
```

Дата коммита на GitHub — свидетельство, что зерно и правило появились раньше выборки. Только после этого переходим к следующему кирпичику.

**Коротко:** зерно и правило оценки записываем в файл проверок и в `CHECKS.md` и публикуем коммитом до того, как выбираем дома.

## Кирпичик 4. Выборка

Возьмём слой интервалов и разложим кадастровые номера зданий по интервалам. Словарь `ids`: ключ — номер интервала, значение — список номеров зданий. `setdefault(band, [])` отвечает списком этого интервала, а если его ещё нет — сначала кладёт в словарь пустой список. Цикл — третья ячейка, из двух строк; после последней строки нажимаем **Enter** ещё раз, на пустой строке:

```python
buildings = project.mapLayersByName("buildings_bands")[0]
```

```python
ids = {}
```

```python
for building in buildings.getFeatures():
    ids.setdefault(building["band"], []).append(building["localId"])
```

```python
sorted(ids), [len(ids[band]) for band in sorted(ids)]
```

```
([1, 2, 3, 4, 5], [53, 175, 395, 950, 2610])
```

Пять интервалов, в них 53, 175, 395, 950 и 2610 зданий — те же числа, что в таблице интервалов.

Отсортируем каждый список. Зачем: порядок, в котором QGIS отдаёт здания, не обещан и может зависеть от файла. Генератор выбирает «пятое, двенадцатое, …» по месту в списке, поэтому список должен быть в одном и том же порядке у всех, кто повторит выборку. Сортировка по номеру даёт такой порядок.

```python
for band in ids:
    ids[band].sort()
```

Теперь выбор. `rng.sample(список, 20)` выбирает из списка 20 разных элементов случайно. Один генератор с нашим зерном, интервалы по очереди с 1 по 5, как записано в правиле:

```python
rng = random.Random(20261222)
```

```python
chosen = []
```

```python
for band in sorted(ids):
    chosen += rng.sample(ids[band], 20)
```

`chosen += …` дописывает 20 выбранных номеров в конец списка `chosen`. Сколько номеров вышло и все ли разные — множество `set` оставляет каждый элемент один раз:

```python
len(chosen), len(set(chosen))
```

```
(100, 100)
```

100 номеров, все разные. Сами номера мы не печатаем: это кадастровые номера отдельных домов.

Теперь из слоя интервалов возьмём эти 100 зданий. Отбирать объекты по условию мы умеем — `native:extractbyexpression`. Условие на языке выражений QGIS: `"localId" IN ('…', '…', …)` — номер здания входит в список. Соберём такое условие строкой: номера в одинарных кавычках через запятую.

```python
expression = '"localId" IN (' + ", ".join("'" + local_id + "'" for local_id in chosen) + ")"
```

```python
len(expression)
```

```
1813
```

Строка в 1813 знаков: сто номеров в кавычках. Отбираем:

```python
sample = processing.run("native:extractbyexpression", {"INPUT": buildings, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.featureCount(), sample.fields().names()
```

```
(100, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

100 зданий, и у них все поля слоя интервалов, в том числе `distance_m` и `band`. Их надо убрать: проверка вслепую. Алгоритм `native:retainfields` оставляет только перечисленные поля [2]:

```python
sample = processing.run("native:retainfields", {"INPUT": sample, "FIELDS": ["localId"], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.fields().names()
```

```
['localId']
```

Остался только кадастровый номер — по нему мы потом соединим измеренное с посчитанным. Добавим два пустых поля: `seen_distance_m` — расстояние, измеренное на ортофото, число с одним знаком после запятой, и `seen_note` — исход проверки, текстом. Пустые поля делает калькулятор полей, который мы знаем, с выражением `NULL` — «ничего»; `FIELD_TYPE` 0 — дробное число, 2 — текст:

```python
sample = processing.run("native:fieldcalculator", {"INPUT": sample, "FIELD_NAME": "seen_distance_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 10, "FIELD_PRECISION": 1, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample = processing.run("native:fieldcalculator", {"INPUT": sample, "FIELD_NAME": "seen_note", "FIELD_TYPE": 2, "FIELD_LENGTH": 200, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.featureCount(), sample.fields().names()
```

```
(100, ['localId', 'seen_distance_m', 'seen_note'])
```

100 зданий, у каждого номер и два пустых поля. Этот слой ещё временный, в памяти. Сохранять будет скрипт — один раз.

**Коротко:** номера зданий каждого интервала сортируем и выбираем `rng.sample(список, 20)` одним генератором с записанным зерном; `native:extractbyexpression` берёт эти здания, `native:retainfields` убирает расстояние и интервал, калькулятор полей добавляет пустые поля для проверки.

## В файл скрипта

Соберём всё в скрипт выборки. Что в нём нового по сравнению с консолью:

- **Зерно и число домов берутся из файла проверок**, а не вписываются в скрипт: то, что опубликовано, и то, чем выбирали, — одно и то же.
- **Выборка делается один раз.** Если файл `output/checks.gpkg` уже есть, скрипт останавливается: повторный запуск не должен ни выбрать другие дома, ни стереть то, что мы уже измерили.
- **Проверка входа:** в каждом интервале не меньше домов, чем надо выбрать.
- **Проверка результата:** домов ровно 20 × 5, поля — только номер и два пустых.
- **Слой выборки** сохраняется в файл `output/checks.gpkg`, добавляется в проект и рисуется красным контуром без заливки: сквозь него виден снимок. **Слой ортофото** добавляется, если его ещё нет в проекте.

Откроем в редакторе консоли новый файл (**New Editor**), впишем текст и сохраним в `scripts` рабочей папки под именем `06_06_check_sample.py`. Это **скрипт выборки**, так мы будем называть его до конца книги.

```python
# The sample for the distance check: residential buildings drawn at random, the same number
# from every distance band, with the seed recorded in the checks file before the draw.
# Saved to output/checks.gpkg as the layer check_sample, with two empty fields to fill in by eye
# on the PNOA orthophoto. The sample is drawn once: if output/checks.gpkg exists, the script stops.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layer
# buildings_bands in the project.
# Orthophoto: PNOA máxima actualidad, IGN, WMS service pnoa-ma, CC BY 4.0 scne.es

import csv
import random
from pathlib import Path

import processing
from qgis.core import QgsFillSymbol, QgsProject, QgsRasterLayer, QgsVectorLayer

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres
ortho_uri = ("crs=EPSG:25830&format=image/jpeg&layers=OI.OrthoimageCoverage&styles="
             "&url=https://www.ign.es/wms-inspire/pnoa-ma")

project = QgsProject.instance()
project_folder = Path(project.homePath())
checks_file = project_folder.parent / "linereach" / "config" / "checks.csv"
sample_file = project_folder / "output" / "checks.gpkg"

settings = {}
with open(checks_file, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["check"] == "distances":
            settings[row["parameter"]] = int(row["value"])
per_band = settings["buildings_per_band"]
seed = settings["seed"]

# Check the input
if sample_file.exists():
    raise ValueError(f"{sample_file.name} exists: the sample is drawn once and is not drawn again")
found = project.mapLayersByName("buildings_bands")
if not found:
    raise ValueError("the project has no layer buildings_bands")
buildings = found[0]
if buildings.crs().authid() != target_crs:
    raise ValueError(f"buildings_bands is in {buildings.crs().authid()}, expected {target_crs}")
ids = {}
for building in buildings.getFeatures():
    ids.setdefault(building["band"], []).append(building["localId"])
for band in ids:
    ids[band].sort()                     # a fixed order, so that the seed always gives the same draw
    if len(ids[band]) < per_band:
        raise ValueError(f"band {band} has {len(ids[band])} buildings, fewer than {per_band}")
print(f"seed {seed}, {per_band} buildings from each of the bands {sorted(ids)}")

# Calculate
rng = random.Random(seed)
chosen = []
for band in sorted(ids):
    chosen += rng.sample(ids[band], per_band)
expression = '"localId" IN (' + ", ".join("'" + local_id + "'" for local_id in chosen) + ")"
sample = processing.run("native:extractbyexpression", {
    "INPUT": buildings, "EXPRESSION": expression, "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:retainfields", {
    "INPUT": sample, "FIELDS": ["localId"],  # no distance and no band: the check is done blind
    "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_distance_m", "FIELD_TYPE": 0,   # decimal
    "FIELD_LENGTH": 10, "FIELD_PRECISION": 1, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_note", "FIELD_TYPE": 2,         # text
    "FIELD_LENGTH": 200, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample.setName("check_sample")

# Check the result
if sample.featureCount() != per_band * len(ids):
    raise ValueError(f"{sample.featureCount()} buildings in the sample, expected {per_band * len(ids)}")
if sample.fields().names() != ["localId", "seen_distance_m", "seen_note"]:
    raise ValueError(f"unexpected fields: {sample.fields().names()}")
print(f"check_sample: {sample.featureCount()} buildings, fields {sample.fields().names()}")

# Save
processing.run("native:package", {"LAYERS": [sample], "OUTPUT": str(sample_file), "OVERWRITE": False})
print(f"saved: {sample_file.name}, layer check_sample")

saved = QgsVectorLayer(f"{sample_file}|layername=check_sample", "check_sample", "ogr")
if not saved.isValid():
    raise ValueError(f"the layer check_sample did not open from {sample_file.name}")
saved.renderer().setSymbol(QgsFillSymbol.createSimple({
    "style": "no", "outline_color": "#e31a1c", "outline_width": "0.6",
}))
project.addMapLayer(saved)
print(f"added to the project: check_sample, {saved.featureCount()} buildings")
if project.mapLayersByName("pnoa"):
    print("the layer pnoa is already in the project")
else:
    ortho = QgsRasterLayer(ortho_uri, "pnoa", "wms")
    if not ortho.isValid():
        raise ValueError("the PNOA orthophoto did not open: check the internet connection")
    project.addMapLayer(ortho)
    print("added to the project: pnoa")
```

Строки, которых в консоли не было:

| Строка | Что делает |
|---|---|
| `settings[row["parameter"]] = int(row["value"])` | собирает настройки проверки расстояний в словарь; `int` делает из текста целое число |
| `if sample_file.exists():` | файл выборки уже есть — значит, выборка сделана, и второй раз не делаем |
| `ids[band].sort()` внутри цикла проверки | сортируем и тут же проверяем, что в интервале хватает домов |
| `"OVERWRITE": False` | дописать слой в файл, ничего не стирая; файл новый, так что в нём будет один слой |
| `QgsFillSymbol.createSimple({"style": "no", ...})` | красный контур без заливки: сквозь здание виден снимок |

## Запускаем

Перед запуском запомним выбор, сделанный в консоли, под отдельным именем. Скрипт, запущенный кнопкой **Run Script**, оставляет в консоли свои имена, и после запуска `chosen` будет уже его списком. `list(chosen)` делает копию списка:

```python
chosen_console = list(chosen)
```

Сохраняем скрипт выборки и нажимаем **Run Script**:

```
seed 20261222, 20 buildings from each of the bands [1, 2, 3, 4, 5]
check_sample: 100 buildings, fields ['localId', 'seen_distance_m', 'seen_note']
saved: checks.gpkg, layer check_sample
added to the project: check_sample, 100 buildings
the layer pnoa is already in the project
```

Слой ортофото мы добавили в консоли, поэтому скрипт его не повторил. Запустим скрипт второй раз — нарочно:

```
Traceback (most recent call last):
  ...
ValueError: checks.gpkg exists: the sample is drawn once and is not drawn again
```

Так и задумано: выборка уже сделана, и скрипт её не трогает. Сохраним проект (**Project → Save**).

## Проверяем результат вторым способом

**По 20 из каждого интервала.** В слое выборки интервала нет — мы его убрали. Узнаем интервалы, не глядя на отдельные дома: сложим интервалы всех зданий в словарь по номеру и посчитаем, сколько зданий выборки в каждом интервале. `Counter` из модуля `collections` считает, сколько раз встречается каждое значение:

```python
saved = QgsProject.instance().mapLayersByName("check_sample")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(100, ['fid', 'localId', 'seen_distance_m', 'seen_note'])
```

В файле у слоя появилось служебное поле `fid` — номер записи, его добавляет GeoPackage.

```python
band_of = {b["localId"]: b["band"] for b in buildings.getFeatures()}
```

```python
from collections import Counter
```

```python
sorted(Counter(band_of[f["localId"]] for f in saved.getFeatures()).items())
```

```
[(1, 20), (2, 20), (3, 20), (4, 20), (5, 20)]
```

По 20 зданий из каждого интервала. Мы увидели только итог по интервалам, а не интервал каждого дома: проверка остаётся слепой.

**Та же выборка заново.** В консоли мы выбирали теми же шагами и с тем же зерном, и этот выбор лежит в `chosen_console`. Совпадают ли дома в сохранённом слое с теми, что выбраны в консоли:

```python
set(f["localId"] for f in saved.getFeatures()) == set(chosen_console)
```

```
True
```

Совпадают: зерно даёт ту же выборку.

**Поля пустые.** Значение пустого поля в Python — `None`:

```python
[f["seen_distance_m"] for f in saved.getFeatures()][:3]
```

```
[None, None, None]
```

```python
len([f for f in saved.getFeatures() if f["seen_distance_m"] is None])
```

```
100
```

Все 100 ждут измерения.

## Готовим таблицу к проверке

Руками в таблицу мы впишем только одно — число, измеренное расстояние. Всё остальное выбирается из готового списка. Свободный текст у каждого дома получается свой: «trees», «line hidden by trees», «hidden, trees?» — его потом не посчитать, и в нём легко ошибиться. Пять готовых исходов — это пять критериев, одинаковых для всех 100 домов, и потом мы сможем посчитать, сколько домов пришлось на каждый.

| Что выбираем в списке | Что записывается в поле `seen_note` | Что пишем в `seen_distance_m` |
|---|---|---|
| measured: a line is seen and the distance is measured | `measured` | измеренное расстояние в метрах |
| no line: clearly no line within 100 m (write 100) | `no_line_100m` | `100` |
| not measured: the line is hidden by trees | `hidden_trees` | ничего |
| not measured: shadow, blur or image quality | `image_quality` | ничего |
| not measured: the building is not on the orthophoto | `no_building` | ничего |

Первые два исхода дают расстояние, и по нему дом подтвердится или нет. Три последних — дом без измерения, по правилу он не подтверждён; исход говорит, почему.

**Список в поле.** У каждого поля слоя есть **виджет** — то, как поле показывается и правится в таблице атрибутов и в форме объекта. В окне QGIS это вкладка **Layer Properties → Attributes Form**. Сейчас у `seen_note` виджет «текстовое поле». Нам нужен виджет **Value Map** — выпадающий список: в нём видна понятная строка, а в поле записывается короткое значение. Возьмём слой выборки и номер поля `seen_note`:

```python
layer = QgsProject.instance().mapLayersByName("check_sample")[0]
```

```python
note = layer.fields().indexOf("seen_note")
```

```python
note
```

```
3
```

Поле `seen_note` — четвёртое: `fid`, `localId`, `seen_distance_m`, `seen_note`, счёт с нуля. Список исходов — это список словарей, по одному на строку списка: ключ — что видим, значение — что записывается. Порядок словарей и есть порядок строк в списке:

```python
choices = [
    {"measured: a line is seen and the distance is measured": "measured"},
    {"no line: clearly no line within 100 m (write 100)": "no_line_100m"},
    {"not measured: the line is hidden by trees": "hidden_trees"},
    {"not measured: shadow, blur or image quality": "image_quality"},
    {"not measured: the building is not on the orthophoto": "no_building"},
]
```

Настройку виджета описывает `QgsEditorWidgetSetup(тип, настройки)`; у Value Map настройка одна — `"map"`, наш список. `setEditorWidgetSetup(номер поля, настройка)` ставит её полю:

```python
layer.setEditorWidgetSetup(note, QgsEditorWidgetSetup("ValueMap", {"map": choices}))
```

Проверим: какой виджет теперь у поля и какие значения он записывает:

```python
layer.editorWidgetSetup(note).type()
```

```
'ValueMap'
```

```python
[list(choice.values())[0] for choice in layer.editorWidgetSetup(note).config()["map"]]
```

```
['measured', 'no_line_100m', 'hidden_trees', 'image_quality', 'no_building']
```

`config()["map"]` — наш список словарей; `choice.values()` — значения словаря, `list(...)[0]` — первое и единственное из них.

**Выделенный дом — заметным цветом.** Когда мы щёлкаем строку в таблице, дом на карте выделяется. По умолчанию QGIS заливает выделенный объект жёлтым цветом выделения, и заливка закрывает крышу и всё, что рядом. Сделаем выделение своим знаком: толстый голубой контур без заливки. Дом виден сквозь него, и его не спутать с соседним. Как слой рисует выделенные объекты, хранят его **свойства выделения**, `selectionProperties()`:

```python
selection = layer.selectionProperties()
```

Режим `CustomSymbol` — рисовать выделение своим знаком:

```python
selection.setSelectionRenderingMode(Qgis.SelectionRenderingMode.CustomSymbol)
```

```python
selection.setSelectionSymbol(QgsFillSymbol.createSimple({"style": "no", "outline_color": "#00ffff", "outline_width": "1.2"}))
```

Проверим цвет. Знак состоит из слоёв знака; у нашего слой один, `symbolLayer(0)`, а цвет его контура отдаёт `strokeColor()`:

```python
selection.selectionSymbol().symbolLayer(0).strokeColor().name()
```

```
'#00ffff'
```

`#00ffff` — голубой: на зелёном и сером снимке он заметен и не похож на красный контур остальных домов выборки. Виджет и знак выделения — настройки слоя в проекте, а не в файле выборки, поэтому сохраним проект (**Project → Save**).

**Сколько строк ещё не готово.** Правило «исход и расстояние согласованы» можно записать выражением QGIS. Строка готова, если в ней `measured` и расстояние больше нуля, или `no_line_100m` и расстояние 100, или один из трёх исходов без измерения и расстояние пустое:

```python
not_ready = "NOT coalesce((\"seen_note\" = 'measured' AND \"seen_distance_m\" > 0) OR (\"seen_note\" = 'no_line_100m' AND \"seen_distance_m\" = 100) OR (\"seen_note\" IN ('hidden_trees', 'image_quality', 'no_building') AND \"seen_distance_m\" IS NULL), false)"
```

`NOT` переворачивает условие: выбираем строки, которые **не** готовы. `coalesce(…, false)` нужен из-за пустых полей: сравнение с пустым значением в QGIS даёт не «нет», а «пусто», и без `coalesce` пустые строки не попали бы ни в готовые, ни в неготовые. `coalesce` заменяет «пусто» на `false`. Выделим неготовые строки и посчитаем их:

```python
layer.selectByExpression(not_ready)
```

```python
layer.selectedFeatureCount()
```

```
100
```

Пока не готово ни одной из 100. Эти две ячейки мы повторим в конце проверки: там должен получиться 0. Если выйдет не 0, в таблице атрибутов внизу слева выберем **Show Selected Features** — останутся только строки, которые надо поправить. Снимем выделение перед работой: **Edit → Select → Deselect Features from All Layers**.

## Как проверить один дом

Это работа руками, на ортофото, дом за домом. Первые дома идут медленно: глаз ещё не знает, что искать. Потом он привыкает, и на дом уходит одна-две минуты.

**Какие линии мы ищем.** На снимке с пикселем 25 см провода почти не видны. Линию узнают по опорам.

- **Металлические опоры** — решётчатые башни. Сверху это светлый квадрат или прямоугольник в несколько метров с ажурной тенью рядом. Тень длинная, и опору легче заметить по тени, чем по самой конструкции. Опоры стоят по прямой через равные промежутки, в лесу под линией идёт ровная просека.
- **Тень опоры или столба** начинается у основания и падает в одну сторону — туда же, куда тени домов. На конце тени часто видна перекладина, буква «Т»: на ней висят провода. Сама опора стоит там, где тень **начинается**.
- **Деревянные и бетонные столбы внутри деревень** на снимке не отличить от фонарного столба. Поэтому такие линии мы не отмечаем: что не можем узнать уверенно, не записываем.

```{figure} ../images/ch06-06-pylon.png
:alt: Металлическая опора линии на ортофото PNOA при сильном приближении: среди леса светлая решётчатая конструкция с широкой поперечной траверсой; домов на снимке нет. Ortofoto PNOA CC BY 4.0 scne.es
:width: 80%

Металлическая опора линии на ортофото PNOA при сильном приближении: среди леса светлая решётчатая конструкция с широкой поперечной траверсой; домов на снимке нет. Ortofoto PNOA CC BY 4.0 scne.es.
```

Итак, отмечаем только линии из нескольких проводов на металлических опорах. Линия проходит по прямой между **основаниями** двух соседних опор. Одна опора линию не доказывает: нужны хотя бы две в ряд.

**Подготовим карту.**

1. В панели **Layers** снимем галочки со **всех** слоёв, кроме слоя выборки `check_sample` и слоя ортофото. Выключаем и слои с интервалами и расстояниями, и три слоя линий. Линию мы сначала находим и отмечаем на снимке и только потом, если хотим, смотрим, есть ли она на картах. Иначе карта подсказывала бы, где искать, и проверка перестала бы быть независимой.
2. Правый щелчок по `check_sample` → **Open Attribute Table**. Откроется таблица из 100 строк.
3. В таблице нажмём кнопку с карандашом **Toggle Editing Mode**: теперь поля можно заполнять.
4. Включим линейку: **View → Measure → Measure Line** (**Cmd+Shift+M** на macOS, **Ctrl+Shift+M** на Windows и Linux). В её окне внизу поставим единицы **meters** и выберем **Cartesian**: так линейка мерит на плоскости карты, как считает наш скрипт. Окно не закрываем, а отодвигаем в угол.

**Для каждой строки таблицы.**

1. Щёлкнем по номеру строки слева — дом обведётся голубым.
2. Нажмём **Cmd+J** на macOS (**Ctrl+J** на Windows и Linux) — карта перейдёт к дому.
3. В строке состояния внизу окна QGIS, в поле **Scale**, впишем `2000` и нажмём **Enter**. Теперь видно примерно по 150 м во все стороны от дома. Чтобы разглядеть опору, ставим `1000` или `500`.
4. Ищем ближайшую к дому линию на металлических опорах. Если ближе 100 м её точно нет, переходим к шагу 6.
5. Мерим. В окне линейки нажмём **New**. Один левый щелчок — на стене голубого дома, ближайшей к линии. Второй левый щелчок — на прямой между основаниями двух опор, в точке, ближайшей к дому; если ближе всего сама опора — на её основании. Правый щелчок, не двигая мышь, заканчивает измерение. В колонке **Segments** должна быть одна строка; читаем **Total**.
6. Записываем: в поле `seen_note` выбираем исход из списка, двойным щелчком по ячейке. Если `measured` — в `seen_distance_m` вписываем расстояние с одним знаком после запятой, через точку: `23.5`. Если `no_line_100m` — вписываем `100`. При трёх остальных исходах расстояние оставляем пустым.
7. Каждые десять домов сохраняем: кнопка **Save Edits** в таблице.

Сомневаемся — не угадываем. Что-то похожее на опору, но непонятно, линия ли это, — исход `image_quality` без расстояния. Угаданное число хуже пустого: пустое честно говорит «не видно», и такие дома мы потом посчитаем.

Когда все 100 строк заполнены, ещё раз **Save Edits** и выключим редактирование кнопкой **Toggle Editing Mode**. Повторим в консоли две ячейки из раздела «Готовим таблицу к проверке»: `layer.selectByExpression(not_ready)` и `layer.selectedFeatureCount()`. Ответ должен быть 0. Если не 0, оставим в таблице только выделенные строки (**Show Selected Features**) и поправим их. Сохраним проект.

Две вещи, которых делать нельзя. Нельзя включать слои с интервалами и расстояниями, пока проверка не закончена: тогда проверка перестанет быть слепой. И нельзя менять уже записанное измерение после того, как увидели посчитанное расстояние: если ошиблись, исправляем только до подсчёта.

**Что мы изменили по ходу и записали.** Правило в `CHECKS.md` говорит о ближайшей линии любого типа. На деле мы отмечали только линии на металлических опорах: столбы в деревнях на снимке не узнать. Значит, мы измерили не совсем то, что обещали. Так в работе бывает, и выход один: записать, что сделали на самом деле, с датой и причиной. Откроем `CHECKS.md` папки инструмента и в конец раздела `## Changes to these rules` допишем:

```
- **23 December 2026.** Distances: how the check was carried out (22 and 23 December 2026, after the draw). The outcome for each building was recorded as one of five values chosen from a list in the sample layer, fixed before the first building was measured: `measured` (a line is seen on the orthophoto and the distance is measured), `no_line_100m` (no line within 100 m; 100 m is recorded), `hidden_trees`, `image_quality` and `no_building` (no distance is recorded). The check was made blind: every other layer, the line maps included, was switched off, and each line was first recorded on the orthophoto and only afterwards compared with the maps. Only lines with several conductors on metal pylons were recorded. Lines on wooden poles inside villages and towns were not, because on the orthophoto such a pole cannot be told from a street lamp. This narrows the rule of the entry of 22 December 2026, which names the nearest overhead line of any kind. How the measured distances are compared with the computed bands is fixed in a separate dated entry before the two are joined.
```

В записи три вещи. Пять исходов из списка, закреплённых до первого измерения. Проверка вслепую: все остальные слои, и карты линий тоже, были выключены, и каждую линию мы сначала отмечали на снимке и только потом сравнивали с картами. И само отклонение: отмечены только линии из нескольких проводов на металлических опорах, а это более узкое правило, чем записано 22 декабря. Последнее предложение — обещание: то, с каким посчитанным расстоянием сравнивать наши измерения, мы запишем отдельной записью с датой, до того как соединим измеренное с посчитанным. Сохраним файл и запишем изменение в историю:

```
git add CHECKS.md
git commit -m "Distance check carried out: five fixed outcomes, blind, lines on metal pylons only"
git push
```

Это же отклонение мы записали в журнал регистрации исследования `docs/OSF-LOG.md`: его ведём мы для зарегистрированного LineReach study, и он лежит в репозитории LineReach [8]. Тому, кто повторяет работу на своих данных без зарегистрированного исследования, вести его не нужно.

## Это интересно

Генератор в модуле `random` называется Mersenne Twister («вихрь Мерсенна»). Его описали в 1998 году Макото Мацумото и Такудзи Нисимура [5]. Последовательность, которую он выдаёт, повторяется лишь через 2^19937 − 1 чисел [4] — число из шести тысяч цифр. Число такое большое, что за всю жизнь Вселенной ни один компьютер не дойдёт до повтора. Название — от чисел Мерсенна: так называют числа вида 2^n − 1, а 2^19937 − 1 — одно из них, к тому же простое [5].

Для нас важнее другое. Этот генератор хорош для моделирования и выборок, но для паролей и шифров документация Python его использовать запрещает [4]: там нужна непредсказуемость. В нашей задаче всё наоборот: выборку должен уметь повторить любой, кто знает зерно, и повторяемость — именно то, что нужно.

## Секреты программиста

**Сначала порядок, потом случайность.** Случайный выбор из списка берёт элементы по месту в списке. Если порядок списка не закреплён, то же зерно на другом компьютере даст другие дома. Поэтому `sort()` до `sample()`.

**Что сделано один раз, то защищено.** Скрипт, который можно запустить ещё раз, однажды запустят ещё раз. Для выборки это опасно: новая выборка или стёртые измерения. Поэтому скрипт выборки проверяет, что файла ещё нет, и иначе останавливается.

**Слепая проверка — это поля, которых нет.** Самый надёжный способ не подсмотреть посчитанный интервал — не иметь его в слое. Соединить измеренное с посчитанным мы сможем потом, по кадастровому номеру.

**Выбор вместо текста.** Где ответ — один из немногих вариантов, ему место в списке, а не в свободном тексте. Список не даёт опечаток, держит одни и те же критерии для каждого объекта и потом считается одной строкой кода.

**Публикуется правило, а не дома.** Зерно и правило — в открытом репозитории. Кадастровые номера выбранных домов не публикуются: по ним можно найти отдельные дома. Тот, кто захочет проверить выборку, повторит её из зерна на тех же данных.

## Новые термины

| Термин | Что значит |
|---|---|
| ортофотоплан, ортофото | аэрофотоснимок, приведённый к карте: по нему можно мерить расстояния |
| растровый слой, `QgsRasterLayer(строка, имя, провайдер)` | слой из картинки; для картографической службы провайдер `"wms"` |
| картографическая служба WMS | служба, которая по запросу отдаёт картинку заданного места |
| `identify(точка, формат)` | спросить у провайдера, что он знает об этой точке |
| зерно (seed) | число, с которого генератор случайных чисел начинает последовательность |
| `random.Random(зерно)` | генератор случайных чисел с заданным зерном |
| `rng.sample(список, n)` | выбрать из списка n разных элементов случайно |
| `setdefault(ключ, [])` | значение по ключу; если ключа нет, сначала положить пустой список |
| `native:retainfields` | алгоритм Processing: оставить у слоя только перечисленные поля |
| файл проверок, `config/checks.csv` | размеры выборок, пороги и зерно для проверок инструмента |
| проверка вслепую | проверка, при которой не видно ответа, который проверяем |
| виджет поля | как поле показывается и правится в таблице атрибутов и форме объекта (**Layer Properties → Attributes Form**) |
| Value Map, `QgsEditorWidgetSetup("ValueMap", {"map": список})` | виджет-список: видна понятная строка, записывается короткое значение |
| `setEditorWidgetSetup(номер поля, настройка)` | поставить полю виджет |
| `selectionProperties()` | как слой рисует выделенные объекты; `CustomSymbol` — своим знаком |
| `coalesce(значение, замена)` | выражение QGIS: если значение пустое, взять замену |
| `Counter` | считает, сколько раз встречается каждое значение |
| слой знака, `symbolLayer(0)` | знак состоит из слоёв знака; `strokeColor()` — цвет контура слоя |

## Возможные ошибки

**`ValueError: checks.gpkg exists: the sample is drawn once and is not drawn again`** — выборка уже сделана. Это не ошибка, а защита. Если файл выборки испорчен и надо начать заново, нельзя просто удалить его и запустить скрипт: новая выборка по тому же зерну даст те же дома, но то, что уже измерено, пропадёт. Тогда пишем в `CHECKS.md`, что случилось, и только потом делаем выборку заново.

**`ValueError: the PNOA orthophoto did not open: check the internet connection`** — нет связи со службой IGN. Ортофото не скачано на диск, оно приходит из службы. Проверим интернет и запустим ещё раз; если файл выборки уже записан, скрипт остановится на первой проверке, — тогда добавим слой ортофото в консоли, как в первом кирпичике.

**Снимок грузится медленно: после каждого сдвига карты приходится ждать.** Служба присылает картинку заново при каждом сдвиге и зуме. Это не ошибка: так работает служба WMS. Проверку это не портит, только растягивает. Мы для своих 100 домов сохранили на диск квадраты снимка 400 × 400 м вокруг каждого дома — из того же слоя службы, с тем же разрешением 0,25 м; это записано в реестре данных инструмента, D5 [9] — и смотрели их вместо службы. Для проверки это не обязательно: снимок в службе и в сохранённых квадратах один и тот же.

**`KeyError: 'seed'`** — в файле проверок нет строки с зерном или в ней опечатка. Строка должна начинаться с `distances,seed,`.

**На снимке нет дома.** Снимок 2023 года, кадастр — 2026-го. Новый дом на снимке может не найтись. Выбираем исход `no_building`, поле расстояния оставляем пустым.

## Проверьте на своих данных

Скрипт выборки работает для любого муниципалитета Испании: служба PNOA покрывает всю страну. На своих данных посмотрите на три вещи.

**Хватает ли домов в первом интервале.** В Lena ближе 10 метров к линиям 53 здания, и 20 из них — больше трети. Если у вас в первом интервале меньше 20 зданий, скрипт остановится. Тогда это надо записать в `CHECKS.md` до выборки: например, брать все здания интервала.

**Какого года снимок.** Спросите у слоя `OI.MosaicElement` дату снимка в нескольких местах своего муниципалитета, не только в центре: мозаика бывает из разных полётов. Чем старше снимок, тем больше домов не найдётся.

**Видны ли линии.** Высоковольтные линии на металлических опорах видны на любом снимке. Низковольтные — на деревянных столбах, часто вдоль дорог и под деревьями — видны хуже. Если таких линий у вас много, домов без измерения будет больше, и по нашему правилу они идут против инструмента.

## Три вопроса

1. Зачем зерно записывать и публиковать до выборки, если выборка всё равно случайная?

:::{dropdown} Ответ
Без записи никто не может проверить, что зерно не подобрано: можно было попробовать несколько зёрен и оставить то, что дало удобные дома. Опубликованное до выборки зерно показывает, что выбор сделан одним способом и заранее.
:::

2. Почему из слоя выборки убраны расстояние и интервал?

:::{dropdown} Ответ
Чтобы проверка была слепой. Зная посчитанный интервал, невольно меришь так, чтобы совпало: ставишь точку на стене или на линии чуть иначе. Если поля нет, подсмотреть нечего.
:::

3. Почему дом, у которого линию не видно, считается неподтверждённым, а не выбрасывается из подсчёта?

:::{dropdown} Ответ
Если выбрасывать такие дома, мы сами решаем, какие дома считать, и доля подтверждённых растёт сама собой. Это то, от чего защищает случайная выборка. Строгое правило работает против инструмента, зато результату можно верить.
:::

## Три задания

1. Сколько зданий первого интервала не попало в выборку? Словарь `ids` из урока.

:::{dropdown} Ответ
```python
len(ids[1]) - 20
```

```
33
```

33 из 53.
:::

2. Какая доля зданий первого интервала попала в выборку, а какая — пятого, в процентах?

:::{dropdown} Ответ
```python
round(20 / len(ids[1]) * 100, 1), round(20 / len(ids[5]) * 100, 1)
```

```
(37.7, 0.8)
```

Из первого интервала проверим больше трети зданий, из пятого — меньше одного процента. Поэтому выборка «по 20 из каждого интервала» и выбрана. Если бы мы взяли 100 домов случайно из всех 4183, в первый интервал попал бы в среднем один дом (53 из 4183 — чуть больше одного процента), а в пятый — больше шестидесяти. Самые важные дома, ближайшие к линиям, почти не проверялись бы.
:::

3. Сколько жилищ в зданиях пятого интервала, 100 метров и дальше от линии? Слой интервалов — `buildings`.

:::{dropdown} Ответ
```python
sum(f["numberOfDwellings"] for f in buildings.getFeatures() if f["band"] == 5)
```

```
5886
```

5886 жилищ.
:::

## Источники

1. IGN, служба WMS «Ortofotos PNOA máxima actualidad» (`pnoa-ma`): описание службы (`GetCapabilities`): мозаика разных дат и разрешений, слой `OI.MosaicElement` с датой съёмки, лицензия «CC BY 4.0 scne.es». <https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.3.0> (открыто 22.12.2026).
2. LineReach, правила проверки `CHECKS.md` (размеры выборок и пороги — запись от 16 декабря 2026 года) и QGIS User Guide 4.4, Processing algorithms, Vector table: Retain fields. <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html#retain-fields>
3. QGIS Python API 4.4: `QgsRasterLayer` <https://qgis.org/pyqgis/4.4/core/QgsRasterLayer.html> ; `QgsRasterDataProvider.identify` <https://qgis.org/pyqgis/4.4/core/QgsRasterDataProvider.html> (открыто 22.12.2026); `QgsRasterIdentifyResult.results` <https://qgis.org/pyqgis/4.4/core/QgsRasterIdentifyResult.html> (открыто 27.12.2026).
4. Python 3.12, модуль `random`: Mersenne Twister, период 2^19937 − 1, не годится для криптографии; что обещано для повторяемости между версиями. <https://docs.python.org/3.12/library/random.html>
5. M. Matsumoto, T. Nishimura, «Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator», ACM Transactions on Modeling and Computer Simulation, 8 (1), 1998, с. 3–30. <https://doi.org/10.1145/272991.272995>
6. LineReach study, регистрация на OSF (запись датирована 7 декабря 2026 года): план анализа, раздел 9 (проверки), раздел 10 (Lena — разведочный муниципалитет). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Ответы кода получены у нас 22.12.2026 в QGIS 4.4.0 (macOS) на слое интервалов (кадастр, выпуск 21.08.2026; линии BTN, выпуск 26.06.2026; линии OpenStreetMap, данные до 13.12.2026) и в службе PNOA IGN. Ячейки, добавленные позже, выполнены там же 27.12.2026.
8. LineReach, журнал регистрации исследования `docs/OSF-LOG.md`: отклонение от 23 декабря 2026 года (раздел 9, проверка расстояний). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
9. LineReach, реестр данных `docs/DATA.md`, D5: ортофото PNOA, 22 декабря 2026 года сохранённое на диск квадратами 400 × 400 м вокруг зданий выборки. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/DATA.md>
