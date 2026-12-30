---
title: "Насколько число зависит от ошибки карты"
---

## Где мы остановились

Инструмент версии 0.4.1 отработал на втором муниципалитете, Cabrales, без правок. На двух муниципалитетах мы сделали два шага исследования LineReach study. Первый: три открытые карты линий согласны не везде, и расходятся они на малых линиях, тех, что идут к домам. Второй: из-за этого число жилищ ближе 25 м к линии по разным картам различается в 1,8 раза в Cabrales и в 2,6 раза в Lena.

Оба шага были об одной ошибке карты: линии на ней может не быть. Сегодня третий шаг, и он о другой ошибке [1]. Допустим, карту мы выбрали, и линия на ней есть. Но нарисована она не точно: по описанию самой карты BTN, она может лежать в нескольких метрах от настоящего места [2]. Насколько от этого меняется наш ответ?

Этим уроком кончаются проверки. В конце мы объявляем версию 0.9.

Файлы урока. Новое имя одно:

| Файл | Как мы его называем | Что это |
|---|---|---|
| `scripts/11_04_position_error.py` | **скрипт ошибки положения** | новый скрипт: тысяча пересчётов со сдвинутыми линиями; лежит в `scripts` обоих проектов |

Файлы, которые сегодня правим:

| Файл | Что в нём меняется | Где в уроке |
|---|---|---|
| журнал изменений `linereach/CHANGELOG.md` | правило расчёта, потом его итог и заголовок версии | кирпичики 3 и 7 |
| файл описания плагина `linereach/metadata.txt` | номер версии | кирпичик 7 |
| `linereach/README.md` | строка о версии | кирпичик 7 |

Код расчёта и файлы настроек не трогаем: они заморожены меткой `v0.4.1`.

## Где мы в проекте

LineReach отвечает на вопрос, какие жилые дома стоят близко к воздушным линиям электропередачи и как далеко до них помощь. В исследовании LineReach study четыре шага: согласие карт (RQ1), жилища по картам (RQ2), ошибка положения (RQ3) и проверка на звонках службы 112 по 78 муниципалитетам Asturias (H1). Первые два сделаны, сегодня третий. Вопрос RQ3 звучит так: насколько число жилищ ближе 25 м к линии меняется, если сдвигать линии в пределах заявленной точности BTN [1]. По плану версий после него идёт версия 0.9: все проверки сделаны и описаны [3].

## Подготовка

**QGIS 4.4** открыт с проектом `linereach_cabrales.qgz`, плагин LineReach установлен, открыта консоль Python.

**VS Code** открыт с папкой инструмента `linereach`; `git status` отвечает `nothing to commit, working tree clean`.

## Что мы хотим узнать

Насколько число жилищ ближе 25 м к линии зависит от того, что линия на карте нарисована с ошибкой.

**Зачем это знать.** У числа, посчитанного по карте линий, две разные ошибки.

```
   completeness                              position
   the line is not on the map                the line is on the map, a few metres aside

   on the ground   ------------------        on the ground   ------------------
   on the map      (nothing)                 on the map       - - - - - - - - - -   3 m away

   measured by comparing the maps            cannot be seen by comparing maps;
   and counting dwellings by map             measured today: shift the lines within
   (RQ1 and RQ2)                             the stated accuracy and count again (RQ3)
```

Схема читается слева направо. Слева ошибка полноты: линия на местности есть, а на карте её нет. Её мы измерили, сравнив карты между собой и посчитав жилища по каждой. Справа ошибка положения: линия на карте есть, но в стороне от настоящего места. Сравнением карт её не измерить: настоящего места не знает ни одна из них.

Знать нужно обе ошибки, и главное — какая из них больше. От этого зависит, что делать тому, кто считает по открытым картам. Если больше ошибка положения, ему нужны более точные карты. Если больше ошибка полноты, ему нужны более полные карты или вторая карта, а точность до метра мало что изменит. Пока вторая ошибка не измерена, выбрать нельзя.

Есть и вторая причина. После сравнения карт остаётся сомнение: может быть, число жилищ по разным картам расходится просто потому, что каждая рисует одни и те же линии немного не там? Сегодняшний расчёт покажет, сколько жилищ способна перенести через порог неточность в пределах заявленного, и это число встанет рядом с расхождением карт.

Итог скажем сразу, чтобы было видно, куда мы идём: ошибка положения двигает число жилищ на несколько процентов, а выбор карты — в разы. Дальше о том, как это получается.

**Как подойти к расчёту.** Наивных ответов два, и они противоположны. Первый: ошибка три метра, порог двадцать пять, это мелочь, ничего не изменится. Второй: домов у самой границы 25 м много, сдвинь линию на три метра, и половина из них окажется по другую сторону. Оба ответа — догадки. Проверить их можно только счётом.

Трудность в том, что настоящего положения линии мы не знаем. Знаем только, какой бывает ошибка: в описании BTN сказано, что средняя квадратическая ошибка положения — 3 м, а наибольшая — 5 м [2]. Значит, можно сделать так: много раз сдвинуть линии случайно, но так, как позволяет эта точность, и каждый раз пересчитать жилища. Получится не одно число, а тысяча, и по ней видно, в каких пределах ответ гуляет.

Картина урока:

```
   lines as mapped  ------------------------------>  one count
        |
        |  shift every line by a random vector
        |  (normal on each axis, never longer than 5 m)
        v
   lines, realisation 1     ->  count 1
   lines, realisation 2     ->  count 2
   ...
   lines, realisation 1000  ->  count 1000
                                    |
                                    v
                 median, 2.5th and 97.5th percentiles of the 1000 counts
```

Схема читается сверху вниз. Вверху обычный расчёт: линии как на карте, одно число. Ниже то же самое тысячу раз, и каждый раз все линии чуть сдвинуты. Внизу мы сворачиваем тысячу чисел в три: середину и границы, между которыми лежат 95 % ответов.

Такой способ называют **методом Монте-Карло**: вместо формулы — много случайных проб.

Семь кирпичиков:

1. **Модель ошибки.**
2. **Случайные числа, которые можно повторить.**
3. **Правило раньше расчёта.**
4. **Один дом у порога.**
5. **Скрипт.**
6. **Что получилось.**
7. **Версия 0.9.**

Проверка урока: число зданий, до которых сдвиг может дотянуться, посчитанное руками, совпадает со столбцом скрипта; число «как на карте» из скрипта совпадает с числом из скрипта жилищ по картам; повторный запуск скрипта даёт те же числа; сохранённый файл с тысячей ответов даёт ту же медиану.

## Данные урока

Новых данных нет. Скрипт берёт из проекта три слоя: `residential_buildings`, `lines_btn`, `lines_osm`.

## Кирпичик 1. Модель ошибки

Нам нужно превратить две цифры из описания карты, 3 м и 5 м, в правило, по которому сдвигается линия.

Сдвиг — это вектор: сколько метров на восток, `dx`, и сколько на север, `dy`. Длина сдвига — `(dx² + dy²)` под корнем. Средняя квадратическая ошибка 3 м говорит о длине. Если ошибка по каждой оси одинакова и оси независимы, то на каждую ось приходится в корень из двух раз меньше:

```python
round(3 / 2 ** 0.5, 2)
```

```
2.12
```

Это число записано в плане исследования: сдвиг по каждой оси — случайная величина с нормальным распределением, среднее 0, стандартное отклонение 2,12 м [1]. Нормальное распределение значит: маленькие сдвиги часты, большие редки, влево и вправо одинаково.

Вторая цифра, 5 м, — потолок. Нормальное распределение изредка даёт и большие значения, а карта обещает, что ошибка больше 5 м не бывает. Поэтому вектор длиннее 5 м мы выбрасываем и тянем заново.

И последнее решение: сдвигается линия целиком, все её точки на один и тот же вектор. Форма линии сохраняется. Так и ошибается карта: если линию нарисовали на три метра севернее, то всю, а не каждую опору отдельно.

**Коротко:** сдвиг линии — вектор; по каждой оси нормальное распределение, 2,12 м; длиннее 5 м не бывает; линия сдвигается целиком.

## Кирпичик 2. Случайные числа, которые можно повторить

Случайные числа в Python даёт модуль `random`. Нам нужен не просто случайный расчёт, а такой, который любой может повторить и получить те же числа. Для этого у генератора случайных чисел есть **зерно**, по-английски seed: число, с которого он начинает. Генератор, которому дали то же зерно, от запуска к запуску идёт по той же самой последовательности чисел [4].

```python
import random
```

```python
generator = random.Random(1)
```

```python
generator.gauss(0, 2.12)
```

```
2.7309516766895814
```

`random.Random(1)` создаёт свой генератор с зерном 1. Его метод `gauss` получает среднее и стандартное отклонение и вытягивает по ним одно значение нормально распределённой величины [4]. Спросим ещё раз:

```python
generator.gauss(0, 2.12)
```

```
3.0728246904435146
```

Число другое: генератор идёт дальше по своей последовательности. А теперь создадим второй генератор с тем же зерном:

```python
again = random.Random(1)
```

```python
again.gauss(0, 2.12)
```

```
2.7309516766895814
```

То же число, что в первый раз. Последовательность целиком определяется зерном.

Посмотрим, как часто срабатывает потолок 5 м. Вытянем сто тысяч векторов и сосчитаем долю длинных:

```python
vectors = [(generator.gauss(0, 2.12), generator.gauss(0, 2.12)) for i in range(100000)]
```

```python
long_ones = [v for v in vectors if (v[0] ** 2 + v[1] ** 2) ** 0.5 > 5]
```

```python
round(100 * len(long_ones) / len(vectors), 1)
```

```
6.1
```

Около шести векторов из ста длиннее 5 м. Без потолка самый длинный из ста тысяч был бы таким:

```python
round(max((v[0] ** 2 + v[1] ** 2) ** 0.5 for v in vectors), 1)
```

```
10.6
```

Больше десяти метров: вдвое дальше, чем карта допускает. Потолок нужен.

**Коротко:** генератор с зерном даёт одну и ту же последовательность; шесть векторов из ста длиннее 5 м, их тянем заново.

## Кирпичик 3. Правило раньше расчёта

В этом расчёте много мест, где можно выбрать по-разному: зерно, число повторов, какие карты сдвигать, что считать итогом. Всё это мы записываем и отправляем на GitHub до первого запуска. Причина та же, что у правила устойчивости: если выбирать после, можно, сам того не заметив, выбрать то, что красивее.

Решения такие.

1. **Зерно:** 20261229, сегодняшняя дата. Число без особого смысла, и это хорошо: его нельзя заподозрить в подборе.
2. **Повторов:** 1000, как в плане [1].
3. **Какие карты.** Два набора. BTN одна: точность записана именно для неё. И BTN вместе с OpenStreetMap: так считает инструмент. У OpenStreetMap своей заявленной точности нет, поэтому мы применяем к ней цифры BTN и прямо называем это допущением.
4. **Что считаем.** В каждом повторе — жилища в зданиях ближе 25 м к ближайшей сдвинутой линии.
5. **Что сообщаем.** Число «как на карте», а из тысячи ответов — медиану и два процентиля: 2,5-й и 97,5-й. Между ними лежат 95 % ответов.

**Правка: журнал изменений.** Откроем `linereach/CHANGELOG.md`.

*Где.* Раздел `## Towards 0.9`, после последней записи. Новая запись:

```markdown
- Position error of the lines (RQ3 of the study): the seed, 20261229, and the rule of the simulation are fixed before it is made: 1,000 realisations; every line feature shifted as a whole by a random vector, normal with a standard deviation of 2.12 m on each axis and never longer than 5 m (the stated accuracy of BTN); line inputs BTN alone, and BTN and OpenStreetMap together; in each realisation the dwellings nearer than 25 m to a line; reported as the median and the 2.5th and 97.5th percentiles.
```

Сохраним, запишем и отправим:

```
git add CHANGELOG.md
git commit -m "Position error of the lines: seed and rule of the simulation fixed before it is made"
git push
```

**Коротко:** зерно, число повторов, наборы карт и вид итога записаны и отправлены до расчёта.

## Кирпичик 4. Один дом у порога

Правило записано и отправлено, теперь можно открыть данные. Прежде чем писать скрипт на тысячу повторов, сделаем один сдвиг руками, для одного здания. Так будет видно, что именно скрипт повторяет.

В консоли, с открытым проектом Cabrales. Берём слой жилых зданий и линии BTN списком геометрий:

```python
project = QgsProject.instance()
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
btn_lines = [line.geometry() for line in project.mapLayersByName("lines_btn")[0].getFeatures()]
```

Для каждого здания находим расстояние до ближайшей линии и складываем в словарь: ключ — номер здания в слое, значение — метры.

```python
distance_of = {building.id(): min(line.distance(building.geometry()) for line in btn_lines) for building in buildings.getFeatures()}
```

```python
len(distance_of)
```

```
3025
```

```python
len([d for d in distance_of.values() if d < 25])
```

```
115
```

115 зданий ближе 25 м к линии BTN как на карте: то же число, что в таблице жилищ по картам.

Теперь главный вопрос этого кирпичика: каким зданиям сдвиг линии вообще может что-то изменить? Линия сдвигается не больше чем на 5 м. Значит, и расстояние от здания до неё меняется не больше чем на 5 м. Разложим здания на три группы:

```python
len([d for d in distance_of.values() if d < 20])
```

```
74
```

```python
len([d for d in distance_of.values() if 20 <= d < 30])
```

```
74
```

```python
len([d for d in distance_of.values() if d >= 30])
```

```
2877
```

74 здания стоят ближе 20 м: как линию ни двигай, они останутся ближе 25. 2877 зданий стоят дальше 30 м: ближе 25 они не окажутся никогда. И только 74 здания, между 20 и 30 м, могут перейти через порог в ту или другую сторону. Весь разброс ответа создают они: 74 здания из 3025.

Возьмём одно здание у самого порога:

```python
at_edge = [number for number, d in distance_of.items() if 23 <= d < 25]
```

```python
len(at_edge)
```

```
23
```

```python
one = buildings.getFeature(at_edge[0]).geometry()
```

```python
round(distance_of[at_edge[0]], 1)
```

```
23.9
```

До линии 23,9 м. Здание считается стоящим у линии, но запаса у него чуть больше метра.

Сдвинуть линию на вектор и измерить расстояние до здания — то же самое, что оставить линию на месте, а здание сдвинуть на противоположный вектор: расстояние между ними от этого не меняется. Здание — маленький многоугольник, и двигать его проще. Напишем для этого функцию. В консоли функцию печатаем целиком, одной ячейкой, и после последней строки нажимаем Enter ещё раз:

```python
def distance_after_shift(building, lines, dx, dy):
    moved = QgsGeometry(building)
    moved.translate(-dx, -dy)
    return min(line.distance(moved) for line in lines)
```

`QgsGeometry(building)` делает копию геометрии, чтобы само здание осталось на месте. Метод `translate` сдвигает копию: на `-dx` метров к востоку и на `-dy` к северу. Проверим функцию на нулевом сдвиге, он не должен ничего изменить:

```python
round(distance_after_shift(one, btn_lines, 0, 0), 1)
```

```
23.9
```

Теперь один случайный сдвиг. Генератор берём с зерном 1:

```python
generator = random.Random(1)
```

```python
dx, dy = generator.gauss(0, 2.12), generator.gauss(0, 2.12)
```

```python
round(dx, 1), round(dy, 1)
```

```
(2.7, 3.1)
```

Это те же два числа, с которых генератор с зерном 1 начинал в прошлом кирпичике. Линия сдвинута на 2,7 м к востоку и на 3,1 м к северу. Длина такого сдвига:

```python
round((dx * dx + dy * dy) ** 0.5, 1)
```

```
4.1
```

Меньше 5 м, вектор годится. Расстояние от здания до сдвинутой линии:

```python
round(distance_after_shift(one, btn_lines, dx, dy), 1)
```

```
24.3
```

Было 23,9, стало 24,3. Здание осталось ближе 25 м. Ещё десять сдвигов подряд:

```python
ten = [round(distance_after_shift(one, btn_lines, generator.gauss(0, 2.12), generator.gauss(0, 2.12)), 1) for i in range(10)]
```

```python
ten
```

```
[24.9, 22.0, 23.9, 24.1, 25.9, 24.0, 20.6, 21.5, 24.4, 25.8]
```

```python
len([d for d in ten if d < 25])
```

```
8
```

В восьми случаях из десяти здание у линии, в двух уже нет: 25,9 и 25,8 м. Одно и то же здание, одна и та же карта, а в счёт оно то попадает, то не попадает. Потолок 5 м мы в этих десяти сдвигах не ставили: это опыт, а не расчёт.

Скрипт делает то же самое, только для всех зданий, до которых сдвиг может дотянуться, для всех линий сразу, с потолком 5 м и тысячу раз. Такие здания мы дальше называем зданиями в досягаемости.

**Коротко:** сдвиг линии может изменить счёт только за счёт зданий между 20 и 30 м от неё; в Cabrales по BTN их 74 из 3025.

## Кирпичик 5. Скрипт

Создадим файл `11_04_position_error.py` в папке `scripts` проекта Cabrales.

Скрипт повторяет опыт с одним домом для всех зданий и всех линий, тысячу раз. Если делать это в лоб, выйдут миллионы тяжёлых операций: тысячу раз сдвинуть все линии и тысячу раз заново найти расстояние от каждого из трёх тысяч зданий. Две мысли из опыта делают расчёт быстрым.

Первая. Зданиям дальше 30 м от любой линии сдвиг безразличен, мы это только что посчитали. Их можно отбросить один раз, до всех повторов. А для остальных достаточно помнить не всю линию длиной в километры, а только её кусок рядом со зданием.

Вторая. Сдвигаем не линию, а копию здания, на противоположный вектор, как в функции `distance_after_shift`.

**Часть первая: настройки.**

```python
# How much does the number of dwellings near lines change when the lines are shifted within the accuracy
# of the map? (question RQ3 of the LineReach study)
# 1,000 times every line is moved as a whole by a random vector: normal on each axis, never longer than 5 m.
# Each time the dwellings in the residential buildings nearer than 25 m to the nearest moved line are counted.
# Two line inputs: BTN alone, and BTN and OpenStreetMap together (what the tool uses).
# Printed: the count with the lines as mapped, and the median, the 2.5th and 97.5th percentiles, the smallest
# and the largest of the 1,000 counts. The 1,000 counts are saved to output/position_error. Only totals of the municipality.
# The seed and this rule were fixed before the simulation. The same script runs in the project of any municipality.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open. About a minute.

import random
import statistics
from pathlib import Path

from qgis.core import QgsFeature, QgsGeometry, QgsProject, QgsSpatialIndex

from linereach import linereach_results        # the installed plugin: the same choice of overhead lines as the tool makes

SEED = 20261229
REALISATIONS = 1000
SIGMA_M = 2.12              # standard deviation on each axis: the RMSE of BTN, 3 m, divided by the square root of 2
MAX_SHIFT_M = 5.0           # the maximum error of BTN: a longer vector is drawn again
NEAR_M = 25.0               # the registered threshold
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"BTN": ["lines_btn"], "BTN+OSM": ["lines_btn", "lines_osm"]}
```

Строка `from linereach import linereach_results` берёт у установленного плагина модуль результатов. Из него нам нужна одна функция, `overhead_lines`: она убирает проводники внутри подстанций так же, как это делает сам инструмент.

**Часть вторая: один случайный сдвиг.**

```python
def shift_vector(generator: random.Random) -> tuple[float, float]:
    """One random shift of a line in metres: normal on each axis, drawn again while it is longer than the maximum."""
    while True:
        dx = generator.gauss(0, SIGMA_M)
        dy = generator.gauss(0, SIGMA_M)
        if (dx * dx + dy * dy) ** 0.5 <= MAX_SHIFT_M:
            return dx, dy
```

Здесь новая конструкция: `while True:`. Это цикл без условия остановки: он повторяется, пока его не прервут изнутри. Прерывает его `return`: как только вектор не длиннее 5 м, функция его отдаёт и заканчивается. Если вектор длинный, `return` не срабатывает, и цикл тянет новый. Это и есть «тянем заново».

**Часть третья: здания, до которых сдвиг может дотянуться.**

```python
def buildings_in_reach(buildings, lines: list) -> list:
    """The buildings that a shift can bring nearer than NEAR_M to a line.

    For each of them: its dwellings, its geometry, and the pieces of the lines around it with the number of their line.
    A line farther than NEAR_M + MAX_SHIFT_M can never come nearer than NEAR_M, so it is left out.
    """
    reach = NEAR_M + MAX_SHIFT_M
    index = QgsSpatialIndex()
    for number, line in enumerate(lines):
        feature = QgsFeature()
        feature.setId(number)
        feature.setGeometry(line)
        index.addFeature(feature)
    found = []
    for building in buildings.getFeatures():
        geometry = building.geometry()
        around = geometry.buffer(reach + 1, 8)      # 1 m more: the buffer is drawn with straight pieces
        pieces = [(number, lines[number].intersection(around))
                  for number in index.intersects(around.boundingBox()) if lines[number].distance(geometry) < reach]
        if pieces:
            found.append((building[DWELLINGS_FIELD] or 0, geometry, pieces))
    return found
```

Линии приходят списком геометрий. Пространственный индекс строим сами: каждой линии даём номер, её место в списке. Для каждого здания рисуем вокруг него область на 31 м, спрашиваем у индекса, какие линии могут её задевать, и оставляем те, до которых от здания меньше 30 м. От каждой такой линии берём только кусок внутри области, `intersection`. Лишний метр нужен потому, что круглую область QGIS рисует короткими прямыми отрезками, и она чуть меньше настоящей.

Функция отдаёт список: у каждого здания его жилища, его геометрия и куски линий с номерами.

**Часть четвёртая: счёт для одного набора сдвигов.**

```python
def dwellings_near(found: list, shifts: list) -> int:
    """Dwellings in the buildings nearer than NEAR_M to a line, when line number i is moved by shifts[i]."""
    dwellings = 0
    for building_dwellings, geometry, pieces in found:
        for number, piece in pieces:
            dx, dy = shifts[number]
            moved = QgsGeometry(geometry)
            moved.translate(-dx, -dy)                # moving the line by (dx, dy) is moving the building by (-dx, -dy)
            if moved.distance(piece) < NEAR_M:
                dwellings += building_dwellings
                break
    return dwellings
```

`shifts` — список векторов, по одному на каждую линию. Для каждого здания перебираем куски линий рядом с ним. Копию здания сдвигаем на вектор, противоположный сдвигу этой линии, и меряем расстояние до куска. Если оно меньше 25 м, жилища здания идут в счёт, и `break` прекращает перебор кусков: здание уже посчитано, второй раз его считать нельзя.

**Часть пятая: данные, расчёт, итог.**

```python
# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
result_folder = project_folder / "output" / "position_error"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found_layers = project.mapLayersByName(name)
    if not found_layers:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found_layers[0]
result_folder.mkdir(exist_ok=True)

# Calculate
print(f"seed {SEED}, {REALISATIONS} realisations, shift: normal, {SIGMA_M} m on each axis, at most {MAX_SHIFT_M:g} m")
print(f"{'lines':8} {'features':>8} {'in reach':>8} {'as mapped':>9} {'median':>7} {'2.5 %':>7} {'97.5 %':>7} {'smallest':>8} {'largest':>8}")
for label, line_names in RUNS.items():
    lines = []
    for name in line_names:
        kept, left_out = linereach_results.overhead_lines(layers[name])
        lines += [line.geometry() for line in kept.getFeatures()]
    found = buildings_in_reach(layers["residential_buildings"], lines)
    as_mapped = dwellings_near(found, [(0, 0)] * len(lines))
    generator = random.Random(SEED)
    counts = []
    for realisation in range(REALISATIONS):
        shifts = [shift_vector(generator) for line in lines]
        counts.append(dwellings_near(found, shifts))

    # Check the result
    if len(counts) != REALISATIONS:
        raise ValueError(f"{label}: {len(counts)} counts, expected {REALISATIONS}")
    cuts = statistics.quantiles(counts, n=40, method="inclusive")     # 39 cut points: the first is 2.5 %, the last 97.5 %
    print(f"{label:8} {len(lines):8} {len(found):8} {as_mapped:9} {statistics.median(counts):7g} {cuts[0]:7g} {cuts[-1]:7g} {min(counts):8} {max(counts):8}")

    # Save
    (result_folder / f"counts_{label.replace('+', '_')}.csv").write_text(
        "dwellings_nearer_than_25_m\n" + "\n".join(str(count) for count in counts) + "\n", encoding="utf-8")
print(f"saved: {len(RUNS)} files in output/position_error")
```

Список слоёв, которые должны быть в проекте, скрипт собирает из `RUNS` сам: в `needed` попадают слой зданий и каждое имя слоя линий по одному разу.

Для каждого набора карт: собираем линии, находим здания в досягаемости, считаем число «как на карте» (все сдвиги нулевые), создаём генератор с зерном и тысячу раз тянем сдвиги для всех линий и считаем жилища.

Итог сворачивает `statistics.quantiles`. Из списка чисел мы получаем от неё точки разреза, которых на одну меньше, чем частей `n` [5]. С `n=40` точек 39, шаг между ними 2,5 %: первая — 2,5-й процентиль, последняя — 97,5-й. Как это работает, видно на маленьком примере с `n=4`:

```python
import statistics
```

```python
statistics.quantiles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], n=4, method="inclusive")
```

```
[3.5, 6.0, 8.5]
```

Три точки делят одиннадцать чисел на четыре равные части; средняя точка, 6, — медиана.

Сохраним файл и нажмём **Run Script**. Расчёт идёт секунд десять. Ответ для Cabrales:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            16      148       147     145     137     152      131      157
BTN+OSM        64      282       261     260     245     272      228      278
saved: 2 files in output/position_error
```

Столбец `in reach` в строке `BTN` — 148 зданий. Это наши 74 и 74 из опыта с одним домом: все, кто ближе 30 м к линии BTN.

Копируем файл в `linereach_lena/scripts`, открываем проект `linereach_lena.qgz`, запускаем:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            57      205       272     274     266     292      262      299
BTN+OSM       189      300       397     404     393     423      364      431
saved: 2 files in output/position_error
```

И возвращаемся в проект Cabrales.

**Коротко:** скрипт один раз отбирает здания в 30 м от линий, потом тысячу раз сдвигает линии и считает жилища; так тысяча пересчётов занимает секунды.

## Кирпичик 6. Что получилось

Столбцы: сколько линий в наборе; сколько зданий в досягаемости; жилища ближе 25 м «как на карте»; медиана тысячи ответов; 2,5-й и 97,5-й процентили; самый маленький и самый большой ответ.

**Cabrales, две карты вместе.** Как на карте — 261 жилище. Медиана тысячи ответов — 260. В 95 % случаев ответ лежит между 245 и 272. Самые крайние из тысячи — 228 и 278.

**Lena, две карты вместе.** Как на карте — 397. Медиана — 404, 95 % ответов между 393 и 423, крайние 364 и 431.

**BTN одна.** Cabrales: 147, медиана 145, от 137 до 152. Lena: 272, медиана 274, от 266 до 292.

Первый наивный ответ не подтвердился: число меняется. Второй тоже: оно меняется не вдвое, а на проценты. Ширина интервала, в котором лежат 95 % ответов, — от 15 до 30 жилищ. Какая это доля самого числа, для двух карт вместе в Cabrales и в Lena:

```python
round(100 * (272 - 245) / 261, 1)
```

```
10.3
```

```python
round(100 * (423 - 393) / 397, 1)
```

```
7.6
```

И для одной BTN, в том же порядке:

```python
round(100 * (152 - 137) / 147, 1)
```

```
10.2
```

```python
round(100 * (292 - 266) / 272, 1)
```

```
9.6
```

От 7,6 до 10,3 % числа.

**Три ответа рядом.** Теперь у нас есть ответы на все три вопроса исследования о картах, и их можно поставить в одну таблицу:

| Вопрос | Lena | Cabrales |
|---|---|---|
| RQ1. Какую долю длины линий одной карты подтверждает другая, допуск 10 м | от 71,5 до 86,5 % | от 78,8 до 98,5 % |
| RQ2. Жилища ближе 25 м к линии по разным картам | от 204 до 540 | от 147 до 261 |
| RQ3. То же число по BTN и OpenStreetMap вместе, когда линии сдвинуты в пределах точности карты (95 % ответов) | от 393 до 423, на карте 397 | от 245 до 272, на карте 261 |

Вторую и третью строку можно сравнить прямо: во сколько раз самое большое число больше самого малого. Для выбора карты, Lena и Cabrales:

```python
round(540 / 204, 1)
```

```
2.6
```

```python
round(261 / 147, 1)
```

```
1.8
```

Для ошибки положения, в том же порядке:

```python
round(423 / 393, 2)
```

```
1.08
```

```python
round(272 / 245, 2)
```

```
1.11
```

От выбора карты число жилищ у линий меняется в 1,8–2,6 раза. От ошибки положения на выбранной карте — в 1,08–1,11 раза. Какие линии есть на карте, важнее, чем то, насколько точно они на ней нарисованы.

Одно наблюдение по Lena. Число «как на карте», 397, лежит у нижнего края интервала 393–423: почти при любом сдвиге жилищ у линий получается больше, а не меньше. Если карта ошибается так, как она сама о себе говорит, то счёт по карте в Lena скорее занижает ответ, чем завышает. В Cabrales такого нет: 261 лежит в середине.

**Ответ на третий вопрос.** В пределах заявленной точности BTN число жилищ ближе 25 м к линии меняется на несколько процентов: 95 % ответов укладываются в интервал шириной от 7,6 до 10,3 % от числа.

Что этот ответ не покрывает. Точность BTN записана для чётко опознаваемых точек, а не для линий, и под лесом ошибка, вероятно, больше [2]. К OpenStreetMap мы применили чужие цифры. Сдвиг целой линии — упрощение: настоящая ошибка может быть разной на разных участках. Поэтому «несколько процентов» — это ответ при заявленной точности, а не верхняя граница.

**Что из этого следует.**

- *Для того, кто считает по открытой карте.* При заявленной точности слабое место открытых карт линий — не метры, а полнота: каких линий на карте нет. Вторая карта и знание, где карты расходятся, дают больше, чем более точная отрисовка уже нанесённых линий. Само число сообщают с именем карты и с разбросом: 261 жилище, а при заявленной точности карты от 245 до 272.
- *Для исследования.* Неточность отрисовки в пределах заявленного двигает счёт на несколько процентов, а карты расходятся в разы. Значит, расхождение карт — это в основном разные линии, а не одни и те же линии, нарисованные немного не там.
- *Для тех, кто пойдёт дальше.* Мы не нашли работы, которая сравнила бы несколько открытых карт распределительных линий между собой с точностью до метров и показала, как от выбора карты и от ошибки положения меняется число жилищ у линий; искали мы пока не систематически [1]. Способ открыт и повторяется на любом месте, где есть OpenStreetMap, вторая карта линий и здания. Наш ответ получен для двух муниципалитетов одного горного региона, и переносить его на другие места без такого же расчёта нельзя.

**Что остаётся.** Три шага сказали, насколько числу жилищ у линий можно верить как измерению. Последний шаг исследования, проверка H1, скажет, значит ли это число что-нибудь на деле: больше ли звонков в службу 112 о деревьях на проводах, упавших проводах и отключениях там, где больше доля жилищ у линий. Для него нужны все 78 муниципалитетов Asturias.

**Коротко:** ошибка положения двигает ответ на проценты, выбор карты — в разы.

## Проверяем результат вторым способом

**Здания в досягаемости.** В опыте с одним домом мы посчитали руками: ближе 30 м к линии BTN в Cabrales стоят 74 и 74 здания, вместе 148. Скрипт отбирает такие здания по-своему, через пространственный индекс и область вокруг здания, и в столбце `in reach` у него те же 148.

**Число «как на карте».** Скрипт жилищ по картам давал для Cabrales 147 жилищ по BTN и 261 по двум картам, для Lena — 272 и 397. Сегодняшний скрипт считает то же самое совсем иначе, через куски линий, и при нулевых сдвигах даёт те же четыре числа. Значит, отбор зданий и кусков ничего не потерял.

**Повторяемость.** Запускаем скрипт в проекте Cabrales ещё раз. Ответ тот же до последней цифры:

```
seed 20261229, 1000 realisations, shift: normal, 2.12 m on each axis, at most 5 m
lines    features in reach as mapped  median   2.5 %  97.5 % smallest  largest
BTN            16      148       147     145     137     152      131      157
BTN+OSM        64      282       261     260     245     272      228      278
saved: 2 files in output/position_error
```

Зерно делает своё дело.

**Сохранённая тысяча.** Читаем файл с ответами и считаем сами:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
sorted(path.name for path in (home / "output" / "position_error").iterdir())
```

```
['counts_BTN.csv', 'counts_BTN_OSM.csv']
```

```python
counts = [int(text) for text in (home / "output" / "position_error" / "counts_BTN_OSM.csv").read_text(encoding="utf-8").split("\n")[1:-1]]
```

```python
len(counts), statistics.median(counts), min(counts), max(counts)
```

```
(1000, 260.0, 228, 278)
```

Тысяча ответов, медиана 260, крайние 228 и 278: как в таблице. А сколько раз из тысячи получилось ровно столько же, сколько на карте?

```python
sum(1 for count in counts if count == 261)
```

```
60
```

Шестьдесят раз из тысячи. Число на карте — один из возможных ответов, и далеко не единственный.

## Кирпичик 7. Версия 0.9

Все шесть проверок сделаны и описаны, на три вопроса исследования о картах есть ответы, тесты запускаются сами. По плану версий это версия 0.9 [3].

**Правка: журнал изменений.** Откроем `linereach/CHANGELOG.md`. Правок две.

**Первая: итог расчёта.** *Где.* После записи о правиле расчёта, которую мы добавили в кирпичике 3. Новая запись:

```markdown
- Position error of the lines (RQ3), 1,000 realisations with seed 20261229: dwellings nearer than 25 m with the lines as mapped, then the median and the 2.5th and 97.5th percentiles of the 1,000 counts. Lena: BTN alone 272, then 274 and 266 to 292; BTN and OpenStreetMap together 397, then 404 and 393 to 423. Cabrales: BTN alone 147, then 145 and 137 to 152; BTN and OpenStreetMap together 261, then 260 and 245 to 272. The error of position moves the count by a few per cent, far less than the choice of the map does.
```

**Вторая: заголовок версии.** *Зачем.* Раздел назывался «на пути к 0.9»; путь пройден.

Было:

```markdown
## Towards 0.9

### <date>
```

Стало:

```markdown
## 0.9, <date>

The fifth version. It is not a release. The six checks of `CHECKS.md` have been run and reported: totals (the dwellings by sub-area equal the dwellings by building: Lena 8,196, Cabrales 3,260), dwellings against the census (passed), travel time (not failed), robustness (passed), portability (the run on Cabrales with no change to the code: passed), and distances, which did not reach its threshold (70 of 100 buildings confirmed against 90) because the line maps do not hold every line seen on the orthophoto, not because of the calculation. The tests run on GitHub after every push. The code of the calculation and the settings files are those of the tag `v0.4.1`: version 0.9 changes the version number and the documents only.

### <date>
```

Вместо `<date>` в заголовке — день, когда закончена последняя проверка; у нас `29 December 2026`. Абзац честно называет исход каждой проверки, в том числе той, что не прошла свой порог.

**Правка: файл описания плагина.** Откроем `linereach/metadata.txt`.

Было:

```ini
version=0.4.1
```

Стало:

```ini
version=0.9
```

**Правка: README.** Откроем `linereach/README.md`, раздел `## Status`.

Было:

```markdown
Version 0.4 is complete (29 December 2026, `CHANGELOG.md`): all six outputs of the specification for one municipality in one run of the plugin, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Стало:

```markdown
Version 0.9 is complete (29 December 2026, `CHANGELOG.md`): every check of `CHECKS.md` run and reported, the run on a second municipality with no change to the code among them, and the tests run on GitHub after every push. The next version is in `docs/ROADMAP.md`. There is no release yet.
```

Сохраним три файла. Тесты, запись, метка, отправка:

```
python3 -m unittest discover -s tests
git add CHANGELOG.md README.md metadata.txt
git commit -m "Version 0.9: every check run and reported; position error of the lines for Lena and Cabrales"
git tag -a v0.9 -m "Version 0.9: every check run and reported"
git push
git push origin v0.9
```

Проверим обещание, которое мы дали, когда ставили первую метку: код расчёта и настройки с тех пор не менялись.

```
git diff v0.4.1 --stat -- "*.py" config
```

Ответ пустой. Между `v0.4.1` и `v0.9` в файлах кода и настроек нет ни одного отличия; изменились номер версии и документы.

```
git tag -n1
```

```
v0.4.1          Version 0.4.1: development on Lena ends here
v0.9            Version 0.9: every check run and reported
```

Архив плагина собираем заново той же командой `git archive`, прежний переносим в `output/archive` с датой в имени, новый ставим через **Install from ZIP**. В консоли:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.9'
```

**Коротко:** итог расчёта и исход всех проверок в журнале изменений; версия 0.9 с меткой; код расчёта тот же, что под меткой `v0.4.1`.

## Что мы показываем, а что нет

Наружу идут шесть чисел на каждый набор карт: счёт как на карте, медиана, два процентиля, наименьший и наибольший ответ. Файлы с тысячей ответов тоже можно показывать: в них только суммы по муниципалитету. Какие именно дома переходят через границу 25 м, скрипт не печатает и не сохраняет. В опыте с одним домом мы печатали только расстояния: ни номера здания, ни его места.

## Это интересно

Метод получил имя в конце 1940-х годов в лаборатории Los Alamos. Статья, от которой обычно ведут его историю, называется просто «The Monte Carlo Method»: её напечатали Николас Метрополис и Станислав Улам в сентябре 1949 года в журнале Американской статистической ассоциации [6]. А название, по воспоминаниям самого Метрополиса, появилось из семейной истории Улама: поездки в Монте-Карло были страстью его дяди, и ради них тот одалживался у родственников [7]. Казино здесь к месту: и там, и здесь ответ получают не рассуждением, а большим числом случайных проб.

## Секреты программиста

**Зерно — часть результата.** Расчёт со случайными числами без записанного зерна нельзя проверить: у другого человека получатся другие числа, и не понять, ошибка это или случай. Зерно пишут в код, в отчёт и в журнал.

**Сначала отбросить то, что не может повлиять.** Тысяча пересчётов заняла секунды, потому что тяжёлая работа сделана один раз: отобраны здания в 30 м от линий и куски линий рядом с ними. Прежде чем ускорять цикл, стоит спросить, что из него можно вынести.

**Одно число — это ещё не ответ.** У числа, посчитанного по карте с ошибкой, есть разброс. Его честно сообщают вместе с числом: 261, а при заявленной точности карты — от 245 до 272.

## Новые термины

| Термин | Что значит |
|---|---|
| метод Монте-Карло, Monte Carlo method | ответ из большого числа случайных проб |
| повтор, realisation | один пересчёт с одним набором случайных сдвигов |
| зерно, seed | число, с которого генератор случайных чисел начинает последовательность |
| нормальное распределение, normal distribution | малые отклонения часты, большие редки, в обе стороны одинаково |
| стандартное отклонение, standard deviation | мера разброса; у нас 2,12 м по каждой оси |
| процентиль, percentile | значение, ниже которого лежит данная доля чисел |
| полнота карты, completeness | есть ли на карте всё, что есть на местности |
| точность положения, positional accuracy | насколько близко нарисованное на карте к настоящему месту |

## Возможные ошибки

Сегодня у нас ошибок не было. Сообщения, которые даст скрипт, если чего-то не хватает:

| Что видим | Почему | Что делать |
|---|---|---|
| `ValueError: the project has no layer lines_osm: run the script that makes it first` | открыт не тот проект или слой переименован | открыть проект муниципалитета; имена слоёв — как в скриптах подготовки |
| `ModuleNotFoundError: No module named 'linereach'` | плагин LineReach не установлен или выключен | **Plugins → Manage and Install Plugins**: установить из ZIP, поставить галочку |

Второе сообщение — обычный ответ Python на отсутствующий пакет; сами мы его сегодня не вызывали.

## Проверьте на своих данных

- **Что нужно проекту.** Слой `residential_buildings`: многоугольники жилых зданий с числовым полем жилищ, имя поля стоит в `DWELLINGS_FIELD`. Слои линий с именами из словаря `RUNS`. Все слои в одной системе координат в метрах. Плагин LineReach установлен: из него скрипт берёт отбор воздушных линий.
- **Карта одна.** Оставьте в `RUNS` одну строку, например `RUNS = {"OSM": ["lines_osm"]}`. Список нужных слоёв скрипт собирает из `RUNS` сам.
- **Другая карта линий.** Возьмите её заявленную точность. Средняя квадратическая ошибка, делённая на корень из двух, идёт в `SIGMA_M`, наибольшая ошибка — в `MAX_SHIFT_M`.
- **Другой порог.** `NEAR_M`. Досягаемость скрипт считает сам, как порог плюс наибольший сдвиг.
- **Своё зерно.** Запишите его до запуска туда, где у записи есть дата.
- **У карты нет заявленной точности.** Это тоже результат: так и пишут, а расчёт делают с чужими цифрами как с допущением.

## Три вопроса

1. Почему вектор длиннее 5 м мы выбрасываем и тянем заново, а не укорачиваем до 5 м?

:::{dropdown} Ответ
Если укорачивать, все длинные векторы превратятся в сдвиги ровно на 5 м, и таких сдвигов станет неправдоподобно много, шесть из ста. Когда тянем заново, длинные векторы просто не появляются, а остальные сохраняют свои доли.
:::

2. Число «как на карте» для Cabrales — 261, а медиана тысячи ответов — 260. Значит ли это, что сдвиги почти ничего не меняют?

:::{dropdown} Ответ
Нет. Медиана близка к числу на карте, но сами ответы лежат от 228 до 278, и ровно 261 получилось только 60 раз из тысячи. Середина осталась на месте, а разброс есть.
:::

3. У числа жилищ, посчитанного по карте линий, две ошибки: полноты и положения. Какая из них больше в наших двух муниципалитетах и откуда это видно?

:::{dropdown} Ответ
Ошибка полноты. По разным картам число жилищ различается в 1,8 раза в Cabrales и в 2,6 раза в Lena. От сдвига линий в пределах заявленной точности оно меняется в 1,08–1,11 раза.
:::

## Три задания

1. В Cabrales сдвиг линий BTN может перенести через порог 25 м только 74 здания из 3025. Какая это доля, в процентах?

:::{dropdown} Ответ
```python
round(100 * 74 / 3025, 1)
```

```
2.4
```
:::

2. Генератор `random.Random(7)` спросили `gauss(0, 2.12)` три раза. Потом создали новый генератор `random.Random(7)` и спросили один раз. С каким из трёх первых чисел совпадёт ответ и почему?

:::{dropdown} Ответ
С первым. Генератор с тем же зерном начинает ту же последовательность с начала.
:::

3. В скрипте жилищ по картам число «ближе 25 м» бралось из интервалов расстояния, а не писалось числом 25. Какой строкой списка `bands` из файла `config/distance_bands.csv` задана эта граница и почему брать её из файла надёжнее?

:::{dropdown} Ответ
Вторым интервалом, `2,10,25,very close`: его верхняя граница — 25 м. Если границы в файле поменяют, скрипт, который читает файл, останется согласован с инструментом, а число, вписанное в код, тихо разойдётся с ним.
:::

## Источники

1. LineReach study, регистрация на OSF: «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», разделы 1–4 (задача и чего не хватает), 5 (вопрос RQ3), 8.5 (метод) и 12 (зерно публикуется до расчёта). <https://doi.org/10.17605/OSF.IO/2CF6X>
2. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», раздел 4.1 «Exactitud posicional»: 4.1.1 — средняя квадратическая ошибка 3 м, 4.1.2 — наибольшая ошибка 5 м; обе величины измеряют на чётко опознаваемых точках. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (открыто 02.12.2026).
3. LineReach: план версий `docs/ROADMAP.md`, правила проверки `CHECKS.md`, допущения `docs/ASSUMPTIONS.md` (A3). <https://github.com/ElviraGD-lab/linereach>
4. Python, документация модуля `random`: класс `Random`, зерно, функция `gauss`. <https://docs.python.org/3/library/random.html> (открыто 29.12.2026).
5. Python, документация модуля `statistics`: функция `quantiles`. <https://docs.python.org/3/library/statistics.html> (открыто 29.12.2026).
6. Metropolis N., Ulam S. The Monte Carlo Method. Journal of the American Statistical Association, 1949, т. 44, № 247, с. 335–341.
7. Metropolis N. The Beginning of the Monte Carlo Method. Los Alamos Science, специальный выпуск, 1987, с. 125–130. <https://mcnp.lanl.gov/pdf_files/Article_1987_LAS_Metropolis_125--130.pdf> (открыто 30.12.2026).
8. Запуски и расчёты урока: QGIS 4.4.0, Python 3.12.11, 29.12.2026; данные: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21.
