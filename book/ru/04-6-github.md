---
title: "История на GitHub"
---

## Где мы остановились

Папка инструмента `linereach` стала репозиторием: в её истории два коммита. Но вся история лежит в одной папке `.git` на одном компьютере. Сломается диск — пропадут и файлы, и история. И показать её никому нельзя.

Файлы и места урока. Одно имя новое, и так мы будем называть его до конца книги:

| Файл или место | Как мы его называем | Что это |
|---|---|---|
| `linereach` | **папка инструмента** | репозиторий на нашем компьютере |
| `README.md` | **описание инструмента** | первая страница папки инструмента |
| репозиторий `linereach` на GitHub | **репозиторий на GitHub** | новое: копия истории на сервере GitHub |

## Подготовка: два коммита и чистая папка

Откроем VS Code, в нём папку инструмента (**File → Open Folder…**, `linereach`) и терминал (**View → Terminal**). Спросим историю:

```bash
git log --oneline
```

```
53e3c98 (HEAD -> main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

Номера коммитов у каждого свои. Важно, что строк две и в первой стоит `(HEAD -> main)`.

```bash
git status
```

```
On branch main
nothing to commit, working tree clean
```

**Если вместо этого `fatal: not a git repository`**, папка ещё не репозиторий. Сначала делаем `git init`, файл исключений `.gitignore`, первый коммит и коммит с описанием инструмента, потом возвращаемся сюда.

**Если `git status` показывает изменённые файлы**, сначала разбираемся с ними: `git diff`, потом коммит или `git restore`.

## Что мы хотим узнать

Мы хотим, чтобы история инструмента хранилась не только у нас. Для этого у репозитория заводят вторую копию на сервере и после каждого коммита отправляют туда новое.

Сервером будет GitHub. Это сайт, на котором хранят репозитории git. Сегодня мы создадим там пустой репозиторий, свяжем с ним папку инструмента и отправим историю. Новый код сегодня не появляется: ни в ядре, ни в слое QGIS.

Проверка урока:
- `git status` говорит, что наша ветка совпадает с веткой на GitHub;
- на странице репозитория в браузере те же файлы и те же номера коммитов, что у нас;
- новый коммит попадает на GitHub одной командой.

## Данные урока

Новых данных сегодня нет. Работаем с папкой инструмента.

## Картина урока: два репозитория и одна команда

```
our computer                              GitHub

tool folder  linereach                    repository  linereach
  .git: the history                         the same history
  branch  main                              branch  main

        |------------ git push ------------>|
              sends the new commits

the name of the GitHub copy in our repository:  origin
its branch, as our git remembers it:            origin/main
```

- Репозиториев два, и оба полные: в каждом вся история.
- У нас GitHub записан под коротким именем. По обычаю это имя `origin` [2].
- `git push` отправляет на GitHub коммиты, которых там ещё нет [2].
- Наш git помнит, на каком коммите стоит ветка на GitHub. Эта память называется `origin/main`.

Работаем мы по-прежнему у себя. GitHub получает готовые коммиты.

Дальше по кирпичикам: учётная запись, пустой репозиторий, связь, первая отправка, рабочий круг.

## Кирпичик 1. Учётная запись на GitHub

Открываем в браузере <https://github.com> и создаём учётную запись: **Sign up**. Бесплатной хватает.

Сразу одна настройка, про адрес почты. В каждом нашем коммите записан адрес, и после отправки он окажется на GitHub. Чтобы не показывать личную почту, GitHub даёт служебный адрес. Нажимаем на свою картинку справа вверху, потом **Settings**, в боковом меню **Emails**, и включаем **Keep my email addresses private** [3]. Служебный адрес GitHub показывает там же.

Этот адрес записываем в настройки git. В кавычках ниже стоит образец, а не готовое значение: `name@users.noreply.github.com` заменяем тем служебным адресом, который GitHub показал нам на странице **Emails**. Сначала спросим, что записано сейчас: `git config --global user.email`. Если там уже служебный адрес, команду пропускаем. Если там другой адрес, который нужен остальным репозиториям, общую запись не трогаем: в папке инструмента выполняем ту же команду без `--global`, и служебный адрес будет действовать только в этом репозитории.

```bash
git config --global user.email "name@users.noreply.github.com"
```

Новый адрес попадёт в следующие коммиты. В двух уже сделанных останется прежний: коммит нельзя поправить, не изменив его номер. Если прежним был образец `name@example.com`, он ничего не раскрывает: эти два коммита просто не будут связаны с нашей учётной записью. Если же там стоял личный адрес, после отправки он окажется на GitHub. Пока репозиторий закрытый, эти коммиты видим только мы; вспомнить об этом стоит перед тем, как его открывать.

На той же странице **Emails** есть соседняя настройка, **Block command line pushes that expose my email**. Когда она включена, GitHub при каждой отправке смотрит на последний коммит и не принимает отправку, если в нём стоит адрес, который мы в учётной записи скрыли [9]. Образцу `name@example.com` эта настройка не мешает: это не наш адрес. А если последний коммит сделан с личным адресом, который мы скрыли, на время первой отправки её выключаем. Включить её можно позже, когда последним станет коммит со служебным адресом.

## Кирпичик 2. Пустой репозиторий на GitHub

Открываем страницу создания репозитория: <https://github.com/new>. Она называется **Create a new repository**.

```{figure} ../images/ch04-06-new-repository.png
:alt: Страница Create a new repository на GitHub: имя репозитория, видимость и три выключенных добавления
:width: 80%

Страница **Create a new repository** на GitHub: имя репозитория, видимость и три выключенных добавления.
```

Заполняем:

| Поле | Что ставим | Почему |
|---|---|---|
| **Repository name** | `linereach` | то же имя, что у папки инструмента |
| **Choose visibility** | **Private** вместо **Public** | пока репозиторий видим только мы |
| **Add README** | оставляем **Off** | описание инструмента у нас своё |
| **Add .gitignore** | оставляем **No .gitignore** | файл исключений у нас свой |
| **Add license** | оставляем **No license** | файл лицензии добавим сами |

Остальное не трогаем и нажимаем **Create repository**.

**Почему репозиторий пустой.** Если GitHub сам положит туда README, на сервере появится коммит, которого у нас нет. Истории разойдутся, и первая отправка не пройдёт [1].

**Почему закрытый.** В открытом репозитории любой видит все файлы и всю историю. Открытому инструменту нужен файл лицензии: без него действует обычное авторское право, и никто не вправе копировать и распространять код [8]. Лицензия для инструмента выбрана: GPL версии 2 или новее (GPL-2.0-or-later). Но файла `LICENSE` в репозитории ещё нет, поэтому пока он закрытый. Открыть его можно позже, в настройках.

После создания GitHub показывает страницу с адресом репозитория [1]. Нужен адрес, который начинается с `https://` и кончается на `.git`:

```
https://github.com/<name>/linereach.git
```

Вместо `<name>` там стоит имя учётной записи. Копируем адрес.

## Кирпичик 3. Связь: `git remote add`

Сначала попробуем отправить, ничего не настроив:

```bash
git push
```

```
fatal: No configured push destination.
Either specify the URL from the command-line or configure a remote repository using

    git remote add <name> <url>

and then push using the remote name

    git push <name>
```

Git не знает, куда отправлять, и сам подсказывает команду. Список известных ему серверов пуст:

```bash
git remote -v
```

Ответа нет. Добавляем GitHub под именем `origin`. Адрес вставляем свой:

```bash
git remote add origin https://github.com/<name>/linereach.git
```

```bash
git remote -v
```

```
origin	https://github.com/<name>/linereach.git (fetch)
origin	https://github.com/<name>/linereach.git (push)
```

Строк две: адрес, откуда брать (`fetch`), и адрес, куда отправлять (`push`). У нас они одинаковые.

**Коротко:** `git remote add` ничего не отправляет. Он только записывает в наш репозиторий адрес под коротким именем.

## Кирпичик 4. Первая отправка: `git push -u`

```bash
git push
```

```
fatal: The current branch main has no upstream branch.
To push the current branch and set the remote as upstream, use

    git push --set-upstream origin main

To have this happen automatically for branches without a tracking
upstream, see 'push.autoSetupRemote' in 'git help config'.
```

Адрес git теперь знает. Но он не знает, с какой веткой на GitHub связана наша `main`. В первый раз это говорят явно. Короткая запись `--set-upstream` — `-u`:

```bash
git push -u origin main
```

Читается так: отправь на `origin` ветку `main` и запомни эту связь.

В первый раз VS Code попросит войти в GitHub: откроется браузер, мы подтверждаем вход и возвращаемся в VS Code [4]. Если на этом компьютере вход уже делали, окно не появится: так было у нас [6].

```
Enumerating objects: 15, done.
Counting objects: 100% (15/15), done.
Delta compression using up to 16 threads
Compressing objects: 100% (14/14), done.
Writing objects: 100% (15/15), 8.43 KiB | 8.43 MiB/s, done.
Total 15 (delta 2), reused 0 (delta 0), pack-reused 0 (from 0)
To https://github.com/<name>/linereach.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

Читаем три последние строки, остальное — счёт упакованных данных:

| Строка | Что значит |
|---|---|
| `To https://github.com/…` | куда отправлено |
| `* [new branch]      main -> main` | на GitHub создана ветка `main` из нашей `main` |
| `branch 'main' set up to track 'origin/main'` | связь запомнена: дальше хватит `git push` |

Числа в первых строках у каждого свои [6]. Сообщения самого сервера git показывает с пометкой `remote:` в начале строки. При отправке на GitHub такие строки могут появиться среди остальных, это не ошибка.

## Кирпичик 5. Что изменилось у нас

```bash
git status
```

```
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

Появилась новая строка: наша ветка совпадает с `origin/main`.

```bash
git log --oneline
```

```
53e3c98 (HEAD -> main, origin/main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

В скобках теперь две метки на одном коммите: `HEAD -> main` — где стоим мы, `origin/main` — где стоит GitHub. Обе на последнем коммите: копии одинаковые.

## Кирпичик 6. Рабочий круг: коммит, потом push

Сделаем настоящее изменение. В описании инструмента сказано только, что инструмент строится. Допишем, что уже готово. Откроем `README.md` и добавим в конец:

```markdown

## Status

The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

Сохраняем и идём по кругу: что изменилось, какими строками, в индекс, в историю.

```bash
git status
```

```
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   README.md

no changes added to commit (use "git add" and/or "git commit -a")
```

```bash
git diff
```

```
diff --git a/README.md b/README.md
index 3d43fda..0c38764 100644
--- a/README.md
+++ b/README.md
@@ -13,3 +13,7 @@ The tool is under construction. What it must do is written in `docs/SPEC.md`, an
 | `docs/DATA.md` | data register |
 | `config/distance_bands.csv` | distance bands |
 | `config/road_speeds.csv` | road speeds |
+
+## Status
+
+The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

Четыре строки с плюсом, ни одной с минусом: мы только добавили.

```bash
git add README.md
```

```bash
git commit -m "Add status to README"
```

```
[main 092d5ad] Add status to README
 1 file changed, 4 insertions(+)
```

Коммит сделан. Где он сейчас?

```bash
git status
```

```
On branch main
Your branch is ahead of 'origin/main' by 1 commit.
  (use "git push" to publish your local commits)

nothing to commit, working tree clean
```

`ahead of 'origin/main' by 1 commit`: мы на один коммит впереди GitHub. То же видно в истории:

```bash
git log --oneline
```

```
092d5ad (HEAD -> main) Add status to README
53e3c98 (origin/main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

Метки разошлись: мы на новом коммите, GitHub на прежнем.

**Коротко:** коммит остаётся на нашем компьютере, пока мы его не отправим.

Отправляем, теперь уже короткой командой:

```bash
git push
```

```
Enumerating objects: 5, done.
Counting objects: 100% (5/5), done.
Delta compression using up to 16 threads
Compressing objects: 100% (3/3), done.
Writing objects: 100% (3/3), 418 bytes | 418.00 KiB/s, done.
Total 3 (delta 2), reused 0 (delta 0), pack-reused 0 (from 0)
To https://github.com/<name>/linereach.git
   53e3c98..092d5ad  main -> main
```

Последняя строка: ветка на GitHub передвинута с коммита `53e3c98` на `092d5ad`.

```bash
git log --oneline
```

```
092d5ad (HEAD -> main, origin/main) Add status to README
53e3c98 Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

Метки снова вместе.

| | До `git push` | После `git push` |
|---|---|---|
| `git status` | `ahead of 'origin/main' by 1 commit` | `up to date with 'origin/main'` |
| метка `origin/main` | на прежнем коммите | на новом, рядом с `HEAD -> main` |
| коммит на GitHub | нет | есть |

К рабочему кругу добавился пятый шаг:

| Шаг | Команда | Вопрос |
|---|---|---|
| 1 | `git status` | что изменилось? |
| 2 | `git diff` | какими строками? |
| 3 | `git add <file>` | что войдёт в запись? |
| 4 | `git commit -m "…"` | записать, с объяснением |
| 5 | `git push` | отправить на GitHub |

## Проверяем результат вторым способом

**В браузере.** Открываем страницу репозитория: `https://github.com/<name>/linereach`. Смотрим три вещи.

- Список файлов: `.gitignore`, `CHECKS.md`, `README.md`, папки `config` и `docs`. Файла `.DS_Store` нет.
- Под списком GitHub показывает описание инструмента оформленной страницей, с таблицей и новым разделом **Status**.
- Справа над списком файлов стоит число коммитов, у нас `3 Commits`. Нажимаем на него и сверяем номера с ответом `git log --oneline`: те же три, в том же порядке.

У нас сегодня в списке пять строк и `3 Commits`, а рядом с именем репозитория стоит пометка **Private**.

**Пустая отправка.** Если отправлять нечего, git так и говорит:

```bash
git push
```

```
Everything up-to-date
```

## Это интересно

Git — распределённая система: у каждого, кто работает с репозиторием, лежит не последний снимок файлов, а вся история целиком. Поэтому, если сервер погибнет, репозиторий можно восстановить с любого компьютера, где есть его копия [5]. Наш GitHub — не «главное» хранилище, а вторая полная копия.

## Секреты программиста

**Коммит — у нас, push — для всех.** Пока коммит не отправлен, его видим только мы. Сделал коммит — отправь.

**`git status` говорит и про GitHub.** Строка `ahead of 'origin/main'` значит: есть неотправленные коммиты.

**Пустой репозиторий на GitHub — действительно пустой.** Без README, `.gitignore` и лицензии от GitHub: иначе истории разойдутся с первого шага.

**Перед первым push — `git remote -v`.** Адрес проверяем глазами: имя учётной записи, имя репозитория, `.git` в конце.

**Что нельзя публиковать, не коммитим вовсе.** Отправленное остаётся в истории, даже если файл потом убрать.

## Новые термины

| Термин | Что значит |
|---|---|
| GitHub | сайт, на котором хранят репозитории git |
| remote | копия репозитория в другом месте, записанная у нас под коротким именем |
| `origin` | обычное имя для главной такой копии |
| `git remote add` | записать адрес копии под именем |
| `git remote -v` | показать записанные адреса |
| `git push` | отправить на сервер коммиты, которых там нет |
| `-u` (`--set-upstream`) | запомнить, с какой веткой на сервере связана наша |
| `origin/main` | где стоит ветка `main` на GitHub, как это помнит наш git |
| ahead | впереди: у нас есть коммиты, которых нет на сервере |
| Private / Public | закрытый репозиторий видим только мы; открытый — все |

## Возможные ошибки

**Связь уже записана:**

```
error: remote origin already exists.
```

`git remote add origin` выполнен дважды. Смотрим `git remote -v`: если адрес верный, ничего делать не нужно.

**Ветка называется не `main`:**

```
error: src refspec main does not match any
```

Команда урока отправляет ветку `main`, а у нас ветки с таким именем нет: она называется иначе, например `master`. Имя своей ветки — в первой строке `git status`, после слов `On branch`. Его и ставим в команду вместо `main`, например `git push -u origin master`. В ответах git дальше на месте `main` и `origin/main` будет стоять это имя.

**Опечатка в адресе или нет доступа:**

```
remote: Repository not found.
fatal: repository 'https://github.com/…/' not found
```

Сверяем адрес в `git remote -v` с адресом на странице репозитория. Для закрытого репозитория то же сообщение приходит, если мы вошли не под той учётной записью.

**GitHub отказал в первой отправке** — сообщение со словом `rejected`. Так бывает, если репозиторий на GitHub создан не пустым: в нём уже есть коммит, которого нет у нас [2]. Проще всего создать новый пустой репозиторий и записать его адрес.

**GitHub не принял отправку и предупреждает, что она откроет личный адрес почты.** На странице **Emails** включена настройка **Block command line pushes that expose my email**, а последний коммит сделан с адресом, который мы в учётной записи скрыли [9]. Выключаем её, повторяем отправку и включаем снова, когда последним станет коммит со служебным адресом.

**Окно входа не появилось, а терминал спрашивает имя и пароль.** Пароль от учётной записи здесь не подходит [7]. Закрываем запрос сочетанием **Ctrl+C** (на macOS это тоже клавиша **Control**, а не **Cmd**) и отправляем не командой, а из самого VS Code: в панели **Source Control** открываем меню **More Actions** (кнопка с тремя точками) и выбираем **Push**. VS Code попросит войти в GitHub через браузер, а если у ветки ещё нет связи с веткой на GitHub, сначала предложит опубликовать её: соглашаемся [4]. Если не помогло и это, остаётся путь для терминала: на запрос пароля вводят не пароль, а personal access token; как его создать, написано в документации GitHub [7].

## Проверьте на своих данных

Заведите репозиторий на GitHub для любой своей папки, которая уже под git. До первой отправки пройдите по списку `git ls-files` и спросите себя про каждый файл: можно ли его показать? Данные, полученные по запросу, пароли и ключи в репозиторий не идут никогда, даже в закрытый. Наша рабочая папка `linereach_lena` на GitHub не отправляется.

## Три вопроса

1. Чем отличаются `git commit` и `git push`?

:::{dropdown} Ответ
`git commit` записывает изменения в историю на нашем компьютере. `git push` отправляет на GitHub коммиты, которых там ещё нет. Между ними коммит существует только у нас: `git status` в это время пишет `ahead of 'origin/main'`.
:::

2. Что такое `origin/main` и почему эта метка может отстать от `HEAD -> main`?

:::{dropdown} Ответ
`origin/main` — место ветки `main` на GitHub, как его помнит наш git. Когда мы делаем коммит, наша ветка уходит вперёд, а на GitHub ничего не меняется, и метка остаётся на прежнем коммите. После `git push` обе метки снова на одном коммите.
:::

3. Почему репозиторий на GitHub мы создали пустым и закрытым?

:::{dropdown} Ответ
Пустым — чтобы на сервере не появился коммит, которого нет у нас: тогда истории расходятся и первая отправка не проходит. Закрытым — потому что в репозитории ещё нет файла лицензии, а открытый репозиторий показывает всем все файлы и всю историю.
:::

## Три задания

1. Добавьте в файл исключений `.gitignore` строку `*.pyc`, сделайте коммит и отправьте его. Перед отправкой посмотрите, что говорит `git status`.

:::{dropdown} Ответ
После правки и сохранения:

```bash
git add .gitignore
```

```bash
git commit -m "Ignore compiled Python files"
```

```bash
git status
```

Во второй строке ответа будет `Your branch is ahead of 'origin/main' by 1 commit.`

```bash
git push
```

После отправки `git status` снова пишет `Your branch is up to date with 'origin/main'.` Звёздочка в образце `*.pyc` значит «любое имя»: git не будет замечать файлы с расширением `.pyc`, которые Python создаёт рядом с модулями.
:::

2. В консоли Python в QGIS: напишите функцию `minutes(distance_km, speed_kmh)`, которая возвращает время в пути в минутах, и посчитайте 20 км при 50 км/ч.

:::{dropdown} Ответ
```python
def minutes(distance_km: float, speed_kmh: float) -> float:
    return distance_km / speed_kmh * 60
```

Определение функции занимает две строки: после второй нажимаем **Enter** ещё раз, на пустой строке.

```python
minutes(20, 50)
```

```
24.0
```

Расстояние, делённое на скорость, даёт часы, умножение на 60 — минуты.
:::

3. В консоли Python в QGIS: есть словарь `commits = {"66d5680": 8, "53e3c98": 1, "092d5ad": 1}` — номер коммита и число изменённых файлов. Посчитайте, сколько коммитов изменили ровно один файл.

:::{dropdown} Ответ
```python
commits = {"66d5680": 8, "53e3c98": 1, "092d5ad": 1}
```

```python
sum([files == 1 for files in commits.values()])
```

```
2
```

`values()` отдаёт значения словаря. Каждое значение сравниваем с 1 и получаем список из `True` и `False`. Функция `sum` складывает его: `True` считается как 1, `False` как 0.
:::

## Источники

1. GitHub Docs, «Adding locally hosted code to GitHub»: новый репозиторий без README, лицензии и `.gitignore`; `git remote add origin`, `git remote -v`, `git push -u origin main`. <https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github> (открыто 13.12.2026).
2. Pro Git, «Git Basics — Working with Remotes». <https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes> (открыто 13.12.2026).
3. GitHub Docs, «Setting your commit email address». <https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address> (открыто 13.12.2026).
4. Visual Studio Code, «Working with GitHub in VS Code»: вход в GitHub через браузер; «Working with repositories and remotes»: **More Actions** → **Push** в панели **Source Control**, публикация ветки без связи. <https://code.visualstudio.com/docs/sourcecontrol/github> (открыто 13.12.2026); <https://code.visualstudio.com/docs/sourcecontrol/repos-remotes> (открыто 27.12.2026).
5. Pro Git, «Getting Started — About Version Control». <https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control> (открыто 13.12.2026).
6. Команды и ответы git получены у нас 13.12.2026: git 2.50.1 (Apple Git-155), macOS, VS Code 1.139.1. В строке `To …` вместо адреса нашего репозитория записан общий вид адреса. Учётная запись GitHub и вход из VS Code были у нас настроены раньше, поэтому шаги для новой учётной записи (страница **Emails**, первый вход из VS Code, запрос имени и пароля в терминале) описаны по документации [3], [4], [7], [9] и на новой учётной записи нами не пройдены.
7. GitHub Docs, «About remote repositories»: при работе по адресу HTTPS на запрос пароля вводят не пароль учётной записи, а personal access token; «Managing your personal access tokens»: как его создать. <https://docs.github.com/en/get-started/git-basics/about-remote-repositories> (открыто 14.12.2026); <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens> (открыто 27.12.2026).
8. GitHub Docs, «Licensing a repository»: без лицензии действует обычное авторское право, и никто не вправе копировать, распространять код или делать из него производные работы. <https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository> (открыто 14.12.2026).
9. GitHub Docs, «Blocking command line pushes that expose your personal email address»: при включённой настройке GitHub при каждой отправке проверяет последний коммит и не принимает отправку, если адрес автора в нём — скрытый адрес учётной записи. <https://docs.github.com/en/account-and-profile/how-tos/email-preferences/blocking-command-line-pushes-that-expose-your-personal-email-address> (открыто 27.12.2026).
