---
title: "Задание в файле"
---

## Где мы остановились

У нас есть рабочая папка `linereach_lena`. В ней проект QGIS `linereach_lena.qgz` в системе координат ETRS89 / UTM zone 30N и три папки: `data` для скачанного, `output` для посчитанного и `scripts` для кода. В `scripts` уже лежит первый файл, скрипт проекта `02_02_project.py`. Рабочая папка — наше место для Lena: в ней мы будем считать, пробовать и ошибаться.

Есть и решения о самом инструменте: что он считает, для кого, что получает на входе и чего не делает, как мы измеряем расстояние, почему дома раскладываются по интервалам и как мы будем себя проверять. Но все эти решения пока существуют только в нашей голове и в тексте книги. Ни в одной папке их нет.

## Что мы хотим узнать

Сегодня мы переносим решения в файлы. Начинаем с главного документа, задания: в нём одном записано, что инструмент делает. Рядом с ним положим короткий план версий, в каком порядке инструмент будет расти. Кода в уроке нет. Зато появится второй рабочий инструмент после QGIS, редактор кода, и мы научимся писать текст в формате Markdown, в котором будут все документы инструмента.

Но сначала нужно решить, куда эти документы класть. В конце урока рядом с папкой `linereach_lena` появится вторая папка, `linereach`, а в ней папка `docs` с двумя файлами, `SPEC.md` и `ROADMAP.md`.

## Две папки: инструмент и рабочая папка

До сих пор у нас была одна папка, `linereach_lena`, и кажется естественным сложить документы туда же. Но инструмент — не то же самое, что расчёт для Lena. В задании, которое мы сейчас запишем, будет сказано: в инструменте нет ничего, что верно только для одного муниципалитета. Значит, и жить он должен отдельно от Lena. Поэтому папок у нас будет две. Они относятся друг к другу как беловик и черновик, но в книге мы будем называть их точнее: **папка инструмента** и **рабочая папка**. Так мы будем называть их до конца книги. По-английски первую называют репозиторием проекта (project repository), когда она попадает в git, а вторую — рабочей папкой (workspace).

`linereach_lena` — рабочая папка. Это учебная и рабочая папка для Lena: проект QGIS, скачанные данные, результаты, файлы уроков, пробы и ошибки. Здесь можно пробовать что угодно. Если мы захотим посчитать другой муниципалитет, для него появится своя такая папка, например `linereach_cabrales`.

`linereach` — папка инструмента. Это сам инструмент, будущий плагин, и всё, что к нему относится: задание, допущения, правила проверки, реестр данных, файлы настроек, а позже и код, который уже проверен. Сюда попадает только то, что решено и проверено. Папка одна на все муниципалитеты: и на Lena, и на любой другой, и на всю Asturias.

| Папка | Что это | Что в ней |
|---|---|---|
| `linereach` | папка инструмента: будущий плагин | документы, настройки, проверенный код |
| `linereach_lena` | рабочая папка: расчёты для Lena, пробы и ошибки | проект QGIS, данные, результаты, пробы |

Позже, когда дойдём до git, папка `linereach` станет репозиторием, и это единственный репозиторий, который понадобится, чтобы выпустить свой плагин. Рабочая папка в репозиторий не идёт: в ней данные, которые не нужно или нельзя публиковать, и промежуточные результаты.

## Чем писать: редактор кода

Документы инструмента — это простые текстовые файлы, без шрифтов, цветов и картинок. Писать их в Word неудобно: Word сохраняет не текст, а свой формат, внутри которого текст спрятан. Встроенные простые редакторы тоже подводят. TextEdit на macOS по умолчанию пишет не простой текст, а форматированный, и сам заменяет прямые кавычки на типографские. Для документа это мелочь, а для кода и файлов настроек ошибка: программа ждёт прямую кавычку и не узнаёт другую.

Поэтому мы ставим редактор кода. Это программа, которая пишет ровно те символы, что мы набрали, показывает структуру папки и умеет подсвечивать код и Markdown. Мы берём Visual Studio Code, коротко VS Code. Он бесплатный и есть на macOS, Windows и Linux. По опросу разработчиков Stack Overflow 2026 года VS Code остаётся самым используемым редактором: его отметили 70,9% ответивших на вопрос о среде разработки [1]. Значит, он встретится в любой компании, и к нему проще всего найти помощь.

Ставим его со страницы <https://code.visualstudio.com/download>.

**macOS:** скачиваем образ `.dmg`, открываем его и перетаскиваем `Visual Studio Code.app` в папку **Applications**, потом открываем VS Code двойным щелчком. Есть сборки для Mac с процессором Intel и с Apple silicon, а универсальная сборка включает обе [2]. У нас стоит версия 1.139.

**Windows:** для большинства подходит установщик User setup, `VSCodeUserSetup-{version}.exe`: права администратора ему не нужны [3]. (по документации, на нашем компьютере не проверено)

**Linux:** на Debian и Ubuntu скачиваем пакет `.deb` и ставим его через центр приложений или командой `sudo apt install ./<file>.deb`. Есть и другой путь: команда `sudo snap install --classic code` [4]. (по документации, на нашем компьютере не проверено)

Теперь создадим папку инструмента. Она ложится рядом с `linereach_lena`, в ту же домашнюю папку, и создаётся обычным способом, мышкой.

**macOS:** `/Users/<name>/linereach`

**Windows:** `C:\Users\<name>\linereach` (по документации, на нашем компьютере не проверено)

**Linux:** `/home/<name>/linereach` (по документации, на нашем компьютере не проверено)

Открываем VS Code и в нём папку инструмента: **File → Open Folder…** и выбираем `linereach`. Новую папку VS Code открывает осторожно, в режиме **Restricted Mode**: наверху окна появляется полоса с этим названием, потому что редактор ещё не знает, можно ли доверять файлам папки. Писать текст это не мешает, но часть возможностей, например терминал, в этом режиме отключена. Папка наша, поэтому нажимаем в полосе **Manage** и на открывшейся вкладке — **Trust** [5]. Если вместо полосы VS Code сразу спросит, доверяем ли мы авторам файлов в этой папке, отвечаем, что доверяем. (по документации, на нашем компьютере не проверено)

Слева появится панель **Explorer** с деревом этой папки, пока пустым. VS Code теперь работает внутри `linereach`, и всё, что мы создадим, ляжет туда.

Создадим папку для документов. В панели **Explorer** наведём мышь на имя папки: рядом появятся маленькие кнопки. Нажмём **New Folder…** и назовём папку `docs`. Затем выделим `docs`, нажмём **New File…** и назовём файл `SPEC.md`. Он откроется справа, пустой.

## Markdown: текст, который читается и без оформления

Расширение `.md` значит, что файл написан в Markdown. Это обычный текст, только с несколькими договорённостями, как отмечать заголовки, списки и таблицы. Главная мысль Markdown в том, что файл легко читать и без всякого оформления, глазами в любом редакторе. А GitHub и VS Code умеют показать его ещё и красиво оформленной страницей.

Договорённостей нам понадобится немного:

```markdown
# Title of the document

## A section

A paragraph is plain text. An empty line starts a new paragraph.

- an item of a list
- another item

**bold text**, and `code or a file name`

| Column | Another column |
|---|---|
| a cell | another cell |
```

- Решётка `#` в начале строки делает заголовок: одна решётка — заголовок документа, две — раздел.
- Пустая строка отделяет один абзац от другого.
- Строка, которая начинается с дефиса и пробела, — пункт списка.
- Две звёздочки с двух сторон делают текст жирным.
- Обратные кавычки отмечают код, имена файлов и полей. На клавиатуре это знак `` ` ``, обычно слева от цифры 1 или рядом с Enter. На испанской клавиатуре отдельной клавиши для него нет: это клавиша с обратным ударением справа от буквы P. Она «мёртвая», то есть ждёт следующую букву, чтобы поставить над ней ударение, поэтому после неё нажимаем пробел, и появляется сам знак.
- Таблица рисуется вертикальными чертами `|`. Первая строка — заголовки столбцов, вторая — разделитель из дефисов, дальше строки таблицы. В каждой строке столько же ячеек, сколько столбцов.

Как будет выглядеть оформленная страница, VS Code показывает сам. Предпросмотр включается сочетанием **Cmd+Shift+V** на macOS и **Ctrl+Shift+V** на Windows и Linux. А просмотр рядом с текстом открывается сочетанием **Cmd+K**, затем **V** на macOS и **Ctrl+K**, затем **V** на Windows и Linux [6]. Удобнее всего второй способ: пишем слева, справа сразу видим результат.

## Пишем задание

Задание мы пишем по-английски, как и код. Инструмент открыт для инженеров любой страны, и документ, который объясняет, что инструмент делает, должен читать каждый из них.

Пойдём по разделам. Каждый раздел — одно решение или группа решений, которые мы уже приняли.

**Заголовок и строка версии.** Первая строка — название документа. Под ней, через пустую строку, — версия и дата, и при каждом изменении задания они меняются. Там же правило: если книга, код и задание разошлись, сначала исправляется задание. Вместо `<date>` пишем сегодняшнюю дату, например `2026-12-06`.

**1. The question.** Вопрос инструмента одной фразой. И сразу важное уточнение: инструмент показывает последствия аварии, а не её вероятность.

**2. Users and what each one needs.** Три пользователя, и у каждого записано решение, которое он принимает, и уровень результата, который ему для этого нужен: участки линий, здания или территории.

**3. Inputs.** Всё, что зависит от места, приходит снаружи. Таблица: что инструмент получает, в каком виде и откуда это обычно берут в Испании. В строке пожарных частей записано решение, которое мы уже приняли: берутся только части той службы, что отвечает за муниципалитет, даже если часть соседнего региона ближе по дороге. Здесь же три файла настроек. Их пока нет: два мы напишем скоро, а таблицу срочности — тогда, когда у нас появится время в пути. Под таблицей — запас вокруг муниципалитета: линии на километр, дороги и пожарные части на 20 километров.

**4. Calculation.** Шесть шагов расчёта, по порядку: расстояние от стены до ближайшей линии в метрах, интервал по правилу «нижняя граница входит», жилища, время в пути днём и ночью как нижняя граница, класс срочности, участки линий.

**5. Outputs.** Шесть результатов: что, в каком формате и для кого.

**6. What the tool does not do.** Пять отказов, каждый отдельным пунктом.

**7. Privacy.** Слой с каждым домом остаётся у того, кто запускает инструмент. Наружу идут только итоги, и там, где зданий меньше пяти, числа нет.

**8. Platform.** На каких версиях QGIS работает инструмент и из каких двух частей состоит код: ядро на чистом Python, правила без карты, и часть, которая работает с QGIS.

**9. Acceptance.** Когда мы будем считать инструмент готовым. Так появляется честный финиш: все проверки пройдены на Lena, и инструмент запустился на втором муниципалитете, Cabrales, без изменения кода.

Весь файл `docs/SPEC.md` в папке `linereach`:

```markdown
# LineReach: specification

Version 0.1, <date>. This is the single statement of what the tool does. If the book, the code and this file disagree, this file is corrected first and the others follow.

## 1. The question

For one municipality: **which residential buildings stand close to overhead power lines, and how long does help take to reach them?**

The tool measures consequences, not probability. It says where a line failure would touch homes and how far those homes are from a fire station. It does not say how likely a failure is.

## 2. Users and what each one needs

| User | Decision | Level of the result |
|---|---|---|
| Distribution company | Which line sections to patrol and clear first | Line sections |
| Fire service and 112 | Which homes near lines are far from help | Buildings |
| Municipality | Where in the territory homes are both near lines and far from help | Sub-areas and a grid |

## 3. Inputs

Everything that depends on the place is an input. Nothing in the code is true only for one municipality.

| Input | Form | Default source in Spain |
|---|---|---|
| Municipality boundary | polygon layer | regional or national boundary service |
| Power lines | one or more line layers, with an optional voltage field | OpenStreetMap and BTN (IGN) |
| Residential buildings | polygon layer with a dwellings field | Cadastre INSPIRE Buildings |
| Roads | line layer with a road class field | OpenStreetMap regional extract |
| Fire stations | point layer or CSV with operating hours and the responsible service | the user's table; only stations of the service responsible for the municipality are used, even if a station of a neighbouring region is nearer by road |
| Sub-areas (optional) | any polygon layer: parishes, census sections, districts | the user's layer |
| Road speeds | `config/road_speeds.csv` | settings file, each value with its source |
| Distance bands | `config/distance_bands.csv` | settings file |
| Urgency matrix | `config/urgency_matrix.csv` | defined when travel times exist |

Buildings and lines are taken inside the municipality (lines also 1 km around it). Roads and fire stations are taken with a margin around it, 20 km by default, because the nearest station and the fastest road may lie outside.

## 4. Calculation

1. **Distance.** For each residential building, the distance from its wall to the nearest line, in metres, in a projected CRS: the one in which the region publishes its official data, a setting of the run (EPSG:25830 for Asturias). When two line sources are given, the distance to the nearest line in either source is used, and the source is recorded.
2. **Distance band.** The distance is placed in a band from `distance_bands.csv`. A band includes its lower boundary and excludes its upper one (`from_m <= distance < to_m`), so a building exactly on a boundary falls into the farther band and every building falls into exactly one band; the last band has no upper boundary. Bands, not a regulatory strip, are the basis of comparison.
3. **Dwellings.** The number of dwellings of each building, from the buildings layer.
4. **Travel time.** The time for a fire engine to drive from the nearest station to the building along free roads, by day (all stations) and by night (stations staffed 24 h). It is a lower bound: no call handling, no turnout, no snow, no fallen trees.
5. **Urgency class.** From the urgency matrix: distance band × travel-time band → class 1 (first) to 5.
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.

## 5. Outputs

| # | Output | Format | For whom |
|---|---|---|---|
| 1 | Residential buildings with distance, band, dwellings, travel time, class | GeoPackage | fire service, 112 |
| 2 | Line sections with dwellings nearby, longest travel time, class | GeoPackage | distribution company |
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoTIFF | municipality, public |
| 5 | Completeness map of the line data | GeoPackage | everyone |
| 6 | Run report: inputs, their dates and versions, tool version, parameters | text | anyone who repeats the run |

## 6. What the tool does not do

- It does not check compliance with ITC-LAT 07: that needs the real conductor geometry and sag.
- It does not say who loses power: that needs the network topology, which is not open.
- It does not assess electromagnetic fields.
- It does not claim that every mapped line is overhead.
- It does not estimate the probability of a line failure.

## 7. Privacy

The building layer stays with whoever runs the tool. Publications carry only totals by territory, and the number is not shown for cells or sub-areas with fewer than 5 buildings.

## 8. Platform

QGIS 3.44 and 4.x. Developed and verified on 4.4, the first long-term release of the 4 series, and checked on 3.44, the long-term release that most organisations run until the 4 series enters the long-term channel. A Processing algorithm packaged as a plugin, with no Python dependencies beyond QGIS. Code under GPL-2.0-or-later.

The code has two layers. The **core** holds the rules and calculations that need no map (the regulatory strip, distance bands, voltage parsing, settings, the urgency matrix); it is plain Python with no QGIS imports, so it is tested on its own. The **QGIS layer** reads layers, measures geometry, builds the road graph, writes the outputs and provides the algorithm and the plugin.

## 9. Acceptance

Version 1.0 is accepted when every check in `CHECKS.md` has been run on Lena and reported, and the tool has run on Cabrales without any change to the code.
```

Сохраняем: **Cmd+S** на macOS, **Ctrl+S** на Windows и Linux. Пока файл не сохранён, у его имени на вкладке стоит белая точка.

## План версий

Инструмент не появится сразу целиком. Он будет расти версиями, и после каждой должно оставаться что-то, что можно показать и проверить. Если такого плана нет, работа легко превращается в бесконечное «ещё немного доделать».

Создадим в `docs` второй файл, `ROADMAP.md`. В нём таблица: номер версии, что инструмент к ней умеет и какие результаты задания уже готовы. Номера результатов — те же, что в разделе 5 задания. Дат в плане нет, и это сознательно: версия выходит, когда пройдены её проверки, а не когда наступил день. В последней строке таблицы, у версии 1.0, стоит DOI — постоянный идентификатор, по которому на выпуск плагина можно сослаться в статье. А под таблицей — то, что будет сделано вместе с версией 1.0: расчёт для всех 78 муниципалитетов Asturias, чтобы проверить на звонках 112 о деревьях на линиях предположение, записанное в плане LineReach study. Для этого инструмент и задуман одним на все муниципалитеты.

```markdown
# Roadmap

The tool grows in versions. Each version leaves a result that can be shown and checked. There are no promised dates: a version is released when its checks are done.

| Version | What the tool can do | Outputs of the specification |
|---|---|---|
| 0.1 | Distance from every residential building to the nearest line of two sources, distance bands, table by sub-area, completeness map of the line data | 1 (without travel time), 3, 5 |
| 0.2 | Core in plain Python with tests; the same calculation as one Processing algorithm, with settings in files and a run report; runs in QGIS 3.44 and 4.x | + 6 |
| 0.3 | Travel time from fire stations, urgency class, line sections | 1 and 2 complete |
| 0.4 | Grid of zones with no individual buildings | + 4 |
| 0.9 | Every check in `CHECKS.md` run and reported, the run on Cabrales without any change to the code among them; tests run automatically on every commit | |
| 1.0 | Plugin in the QGIS plugin repository, DOI | all six |

With 1.0: a run on all 78 municipalities of Asturias, for the test of the preregistered hypothesis against the 112 calls about trees on lines.
```

## Проверяем результат

Откроем предпросмотр задания рядом с текстом. На оформленной странице должно быть видно:
- заголовок документа и девять разделов с номерами;
- три таблицы с ровными столбцами: пользователи, входы и результаты;
- жирный вопрос в первом разделе.

Если таблица показана не таблицей, а строками с чёрточками, в ней ошибка разметки (как её найти, сказано в разделе «Возможные ошибки»).

Посмотрим и на обе папки в домашней папке. В папке инструмента пока одна папка `docs` с двумя файлами, рабочая папка осталась прежней:

```
<home>/
├── linereach/
│   └── docs/
│       ├── ROADMAP.md
│       └── SPEC.md
└── linereach_lena/
    ├── linereach_lena.qgz
    ├── data/
    ├── output/
    └── scripts/
```

И последняя проверка, уже по смыслу. Возьмём из задания каждый из шести результатов и посмотрим в столбец «For whom»: у каждого должен быть назван тот, кому он нужен. У первых трёх это пользователи из раздела 2; у сетки, карты полноты и отчёта адресат шире — все, кто смотрит на результат, и тот, кто повторяет расчёт. Затем возьмём каждый вход из раздела 3 и найдём место, где он используется. Линии и здания работают в шаге 1 раздела 4, дороги и пожарные части — в шаге 4, файл интервалов — в шаге 2, таблица срочности — в шаге 5. Скорости на дорогах нужны шагу 4: без них время не посчитать, хотя по имени файл там не назван. Граница муниципалитета работает в абзаце под таблицей входов, где сказано, что берётся внутри неё и что с запасом, а территории — в результате 3 раздела 5. Если чему-то пары не нашлось, это лишнее или забытое, и задание правим сейчас, пока это дёшево.

Наши задание и план версий лежат и в репозитории LineReach, с ними можно сверить свои файлы [7]. Там они новее, чем в этом уроке: в задание по ходу книги дописываются новые решения, и в репозитории оно уже последней версии, а в плане версий отмечено, какие версии готовы. Поэтому сверять стоит по разделам, не ожидая совпадения слово в слово.

## Это интересно

Markdown придумал Джон Грубер, автор сайта Daring Fireball. Цель он поставил одну: разметка должна быть как можно более читаемой, чтобы документ можно было опубликовать как обычный текст и он не выглядел размеченным тегами [8]. Таблиц в первом Markdown не было вовсе. Их добавил GitHub в своём варианте языка, GitHub Flavored Markdown: в его спецификации таблицы так и стоят в разделе «Tables (extension)», и таблица состоит из строки заголовков, строки-разделителя и строк с данными [9]. Именно этот вариант понимают GitHub и VS Code, и поэтому наши таблицы выглядят там одинаково.

## Секреты программиста

**Предпросмотр рядом.** Пишем слева, смотрим справа: **Cmd+K**, затем **V** на macOS, **Ctrl+K**, затем **V** на Windows и Linux. Ошибку в таблице так видно сразу, а не после публикации.

**Без расплывчатых слов.** В задании нет места словам «по возможности», «примерно» и «желательно». Если решение ещё не принято, так и пишем: «defined when travel times exist». Это честнее, чем расплывчатая фраза, которую каждый поймёт по-своему.

**Имена файлов документов — большими буквами.** `SPEC.md`, `ROADMAP.md`, `CHECKS.md`, `README.md` — так принято называть главные документы проекта, и в списке файлов их сразу видно среди кода.

**Версия меняется вместе с текстом.** Поправили задание — поменяли дату и, если изменилось решение, номер версии. Мелкую правку слов можно не отмечать, а изменение решения — обязательно.

**Папка инструмента чище рабочей.** В `linereach` не кладём ничего «на попробовать». Попробовать — в `linereach_lena`, а в папку инструмента переносим то, что получилось и проверено.

## Новые термины

| Термин | Что это простыми словами |
|---|---|
| code editor (редактор кода) | программа для простых текстовых файлов: пишет ровно набранные символы, показывает открытую папку |
| Visual Studio Code, VS Code | бесплатный редактор кода от Microsoft для macOS, Windows и Linux |
| Explorer (панель папки) | панель слева в VS Code с деревом открытой папки |
| plain text (простой текст) | текст без форматирования: только символы |
| Markdown | простой формат текста с договорённостями для заголовков, списков и таблиц; файл `.md` |
| preview (предпросмотр) | как Markdown-файл выглядит оформленной страницей |
| GitHub Flavored Markdown | вариант Markdown, который понимают GitHub и VS Code; в нём есть таблицы |
| roadmap (план версий) | в каком порядке инструмент растёт и что готово к каждой версии |
| acceptance (приёмка) | условия, при которых инструмент считается готовым |
| DOI | постоянный идентификатор публикации, по которому на неё ссылаются |

## Возможные ошибки

**Таблица видна строками с чёрточками, а не таблицей.** Чаще всего пропущена вторая строка, разделитель `|---|---|`, или перед таблицей нет пустой строки. Таблица в Markdown начинается только после пустой строки.

**Столбцы таблицы съехали.** В одной из строк больше или меньше ячеек, чем в заголовке. Посчитаем вертикальные черты в каждой строке: их должно быть поровну.

**Заголовок не стал заголовком.** После решётки нет пробела: `##Inputs` вместо `## Inputs`. Нужен пробел.

**Файл назвался `SPEC.md.txt`.** Так бывает, если файл создан не в VS Code, а в простом редакторе Windows, который сам добавил `.txt`. А Проводник Windows по умолчанию прячет расширения, и ошибку не видно. Создаём файлы в VS Code, через **New File…**, и проверяем имя в **Explorer**. (по документации, на нашем компьютере не проверено)

**Документы оказались в рабочей папке.** Если в VS Code открыта папка `linereach_lena`, а не `linereach`, папка `docs` появится в рабочей папке. Посмотрим на заголовок панели **Explorer**: там написано имя открытой папки. Если открыта не та, откроем `linereach` через **File → Open Folder…** и перенесём `docs` туда мышью, в Finder, Проводнике или файловом менеджере.

**Файл оказался не в той папке внутри папки инструмента.** Если перед **New File…** не выделить папку `docs`, файл появится в корне `linereach`. Его можно перетащить мышью в `docs` прямо в панели **Explorer**.

**Кавычки стали «умными».** Если текст скопирован из Word или из TextEdit с форматированием, прямые кавычки могут превратиться в типографские. В документе это видно не сразу, а в коде и файлах настроек это ошибка. Поэтому пишем в редакторе кода.

## Проверьте на своих данных

Задание пишется для любого муниципалитета одинаково, но строки, которые зависят от места, перечитайте под себя. В разделе 3, во входах, проверьте источники. Если муниципалитет в País Vasco или Navarra, здания придут не из Catastro, а из кадастровой службы своей территории, и это стоит записать. Если в регионе нет приходов, в строке территорий будут районы или участки переписи. А в разделе 9, в приёмке, вместо Cabrales впишите свой второй муниципалитет для проверки переносимости. Рабочую папку для своего муниципалитета назовите по его имени: `linereach_<municipality>`.

## Три вопроса

1. Почему документы инструмента мы пишем в редакторе кода, а не в Word или TextEdit?

:::{dropdown} Ответ
Редактор кода сохраняет простой текст, ровно те символы, что мы набрали. Word сохраняет свой формат, а TextEdit по умолчанию пишет форматированный текст и сам заменяет прямые кавычки на типографские. В коде и файлах настроек такая замена превращается в ошибку, а простой текст читается любой программой.
:::

2. Зачем в задании раздел «Acceptance», если проверки и так записаны отдельно?

:::{dropdown} Ответ
Проверки говорят, как мы проверяем результат. А приёмка говорит, когда работа закончена: все проверки пройдены на Lena и инструмент запущен на втором муниципалитете, Cabrales, без изменения кода. Без приёмки нет честного финиша, и доделывать можно бесконечно.
:::

3. Почему документы инструмента лежат в `linereach`, а не в `linereach_lena`?

:::{dropdown} Ответ
Потому что инструмент один на все муниципалитеты, а `linereach_lena` — рабочая папка для одного из них: проект QGIS, данные и результаты Lena, пробы и ошибки. Если сложить документы туда, для Cabrales пришлось бы копировать их в новую папку, и копии разошлись бы. В папке инструмента `linereach` лежит только то, что относится к самому инструменту и уже решено.
:::

## Три задания

1. Составьте в Markdown таблицу из трёх столбцов — интервал, от, до — для наших пяти интервалов расстояния и посмотрите её в предпросмотре.

:::{dropdown} Ответ
```markdown
| Band | From, m | To, m |
|---|---|---|
| 1 | 0 | 10 |
| 2 | 10 | 25 |
| 3 | 25 | 50 |
| 4 | 50 | 100 |
| 5 | 100 | |
```

У пятого интервала верхней границы нет, поэтому последняя ячейка пустая, но вертикальная черта в конце строки стоит: ячеек в строке столько же, сколько столбцов.
:::

2. Откройте проект `linereach_lena.qgz` и спросите в Python Console, в какой системе координат проект. Что должно получиться и почему именно эта система?

:::{dropdown} Ответ
```python
QgsProject.instance().crs().authid()
```

```
'EPSG:25830'
```

Это ETRS89 / UTM zone 30N. Lena лежит в этой проекции целиком, и расстояние на карте в ней — метры на земле. В системе с градусами «расстояние» вышло бы в долях градуса, а градус по долготе там — не столько же метров, сколько градус по широте.
:::

3. Какие из упрощений, о которых мы договорились, занижают число домов у линий или их близость, а какие завышают?

:::{dropdown} Ответ
Занижают два. Расстояние мы измеряем до черты на карте, а не до крайнего провода, поэтому на самом деле дома ближе. А линия, которую пропустили обе карты, не даст ни одного дома. Завышают тоже два: подземный кабель, нарисованный как воздушная линия, и линия, которая осталась на одной из карт, хотя на земле её уже нет. Оба добавят дома, которым линия не грозит. А ошибка положения линии сдвигает дом то ближе, то дальше. Поэтому «по крайней мере столько» — честное прочтение для большинства наших чисел, но не для всех.
:::

## Источники

1. Visual Studio Magazine, «Stack Overflow 2026 Survey: VS Code Leads, Visual Studio Takes Third», 06.10.2026. <https://visualstudiomagazine.com/articles/2026/10/06/stack-overflow-2026-survey-vs-code-leads-visual-studio-takes-third.aspx> (открыто 27.12.2026).
2. Visual Studio Code, «Visual Studio Code on macOS». <https://code.visualstudio.com/docs/setup/mac> (открыто 27.12.2026).
3. Visual Studio Code, «Visual Studio Code on Windows». <https://code.visualstudio.com/docs/setup/windows> (открыто 27.12.2026).
4. Visual Studio Code, «Visual Studio Code on Linux». <https://code.visualstudio.com/docs/setup/linux> (открыто 27.12.2026).
5. Visual Studio Code, «Workspace Trust»: новая папка открывается в режиме Restricted Mode; полоса со ссылкой Manage и кнопка Trust. <https://code.visualstudio.com/docs/editing/workspaces/workspace-trust> (открыто 27.12.2026).
6. Visual Studio Code, «Markdown and Visual Studio Code». <https://code.visualstudio.com/docs/languages/markdown> (открыто 27.12.2026).
7. LineReach, задание (`docs/SPEC.md`) и план версий (`docs/ROADMAP.md`) — для сверки. <https://github.com/ElviraGD-lab/linereach/tree/main/docs>
8. J. Gruber, «Markdown», Daring Fireball. <https://daringfireball.net/projects/markdown/> (открыто 27.12.2026).
9. GitHub, «GitHub Flavored Markdown Spec», 4.10 Tables (extension). <https://github.github.com/gfm/> (открыто 27.12.2026).
