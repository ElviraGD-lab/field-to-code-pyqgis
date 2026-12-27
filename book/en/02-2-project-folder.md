---
title: "The workspace and the first file of code"
---

## Where we left off

QGIS 4.4 is installed. We opened the Python Console in it and asked QGIS its first questions: what version it is, which Python is inside it and where the profile with our settings lies. We typed each line in the console, and the answer appeared at once. But everything we typed will vanish as soon as we close QGIS, and we have not yet decided where the project's data and results will live.

## What we want to know

In this lesson we set up the place where the whole project will live: a folder with a clear order inside, a QGIS project with the right coordinate reference system, and the first file of code, which can be saved and run again. At the same time we agree on how we will work with each lesson from now on, so that a month from now we are not hunting for where things are.

By the end of the lesson we will have the workspace `linereach_lena`, and in it the QGIS project `linereach_lena.qgz` and the file `02_02_project.py`, which asks the project where it lies and which coordinate reference system it is in.

## Why order matters from the first day

While the project has one file, order seems unnecessary. But very soon we will have downloaded boundaries, lines from two sources, buildings from the cadastre, dozens of intermediate layers and files of code for every lesson. If all of this lies in one heap, within a week it is no longer clear which file was downloaded and which was calculated, and whether it can be deleted.

So from the start we divide everything into three kinds of things, each with its own folder. Source data – what we downloaded: we never edit it, because it is the reference point we can always return to. Results – everything we calculated: these can be deleted at any moment and calculated again, as long as there is code. And the code itself – the files by which the result is obtained from the data. It is the code that is the most valuable thing in the folder: data can be downloaded again and results can be recalculated, but the way we obtained them is kept only in the code.

## Folder structure

```
linereach_lena/
├── linereach_lena.qgz
├── data/
├── output/
└── scripts/
```

- `data/` – downloaded data, as they came. Read only.
- `output/` – everything we calculated.
- `scripts/` – files of code, one per lesson.
- `linereach_lena.qgz` – the QGIS project: which layers are open, how they are drawn, which coordinate reference system the map is in.

From this lesson on, the folder and the project have fixed names. We call the folder `linereach_lena` the **workspace**: it is where we work on Lena. We call the file `linereach_lena.qgz` the **QGIS project**. We will call them so until the end of the book.

We write the names in English, in lower case, without spaces and without accented letters, and we join words with an underscore. It is not about looks. In code, the path to a file is text, and a space or the letter `ñ` in that text will sooner or later break a calculation somewhere, especially when the same code is run on another system.

## Creating the folder

The most convenient place for the folder is the user's home folder. We create it the usual way, with the mouse, and inside it three empty folders: `data`, `output`, `scripts`. Code that creates folders by itself we will write later, when we get to working with files.

**macOS:** in Finder the home folder is the folder with the user's name; the path will be `/Users/<name>/linereach_lena`, with that name in place of `<name>`.

**Windows:** in File Explorer the home folder is `C:\Users\<name>`; the path will be `C:\Users\<name>\linereach_lena`. In Windows the parts of a path are separated by a backslash `\`, not by `/`. (not tested on our computer)

**Linux:** the home folder is `/home/<name>`; the path will be `/home/<name>/linereach_lena`. (not tested on our computer)

## The QGIS project

We open QGIS 4.4 and start a new project: **Project → New**.

Straight away we set the project's coordinate reference system. We open **Project → Properties…**, the **CRS** tab, search for `25830` and choose **ETRS89 / UTM zone 30N**. This is the same system in which we will calculate distances. The project's coordinate reference system determines how the map is drawn on the screen; the data in the layers do not change because of it, and each layer keeps its own. But when the map on the screen is in metres rather than degrees, the measuring tool and everything we see with our own eyes agree with what we calculate.

Now we save: **Project → Save As…**, choose the folder `linereach_lena` and the file name `linereach_lena`. QGIS adds the extension `.qgz` by itself.

```{figure} ../images/ch02-02-project-crs.png
:alt: The Project Properties window, CRS tab, with ETRS89 / UTM zone 30N selected (EPSG:25830)
:width: 80%

The **Project Properties** window, **CRS** tab, with **ETRS89 / UTM zone 30N** selected (EPSG:25830).
```

The project has one setting worth knowing from the very beginning: how it remembers where the layer files are. It can record the full path, from the root of the disk, or the path relative to the workspace, for example `data/boundary.gpkg`. With full paths the project breaks as soon as the folder is moved to another computer or another place. With relative ones it opens anywhere, as long as the folder moved as a whole. In QGIS 4.4 relative paths are the default; the setting is in **Project → Properties… → General**, on the **Save paths** line.

## Asking the project about itself

We open the Python Console (**Plugins → Python Console**) and ask the project where it lies (the answers in this lesson are ours [1]):

```python
QgsProject.instance().fileName()
```

The answer is the full path to `linereach_lena.qgz`. On macOS it looks like this, only with the user name instead of `<name>`; on Windows and Linux the path will be as in the section "Creating the folder":

```
'/Users/<name>/linereach_lena/linereach_lena.qgz'
```

Everyone's path will be different: with a different user name and wherever their folder lies. If we had asked this before saving, the answer would have been an empty string `''`: an unsaved project has no file yet.

We go through the words. `QgsProject` is the QGIS project, the one open in the window now. The prefix `Qgs`, as always, says that this is a part of QGIS. `instance()` means "instance": in QGIS only one project is open at a time, and `instance()` returns exactly that one [2]. The brackets, as before, mean "do it". Then comes a dot and `fileName()` – "file name": from the open project, do "give the file name".

Two more questions in the same way. The first: which folder the project lies in.

```python
QgsProject.instance().homePath()
```

The answer on macOS:

```
'/Users/<name>/linereach_lena'
```

`homePath()` is the project's "home path", that is, the folder in which its file lies. All relative paths are counted from it. The second question: which coordinate reference system the project is in.

```python
QgsProject.instance().crs().authid()
```

```
'EPSG:25830'
```

`crs()` is the project's coordinate reference system, and `authid()` is its code in the EPSG registry [3]. Here the chain is longer, with three dots, and it is read in order, from left to right: take the open project, from it the coordinate reference system, and from that the code.

## From the console to a file

The console is good for asking a question and seeing the answer at once, but it remembers nothing after QGIS is closed. Code that has to stay we write into a file.

For this QGIS has an editor. It opens with the **Show Editor** button on the Python Console toolbar and appears to the right of the console. We create a new file in it and type:

```python
# Lesson 2.2: ask the open QGIS project about itself.
# Run it from the Python Console editor with the project linereach_lena.qgz open.

print(QgsProject.instance().fileName())
print(QgsProject.instance().homePath())
print(QgsProject.instance().crs().authid())
```

Lines that start with a hash sign `#` are comments. Python skips them; they are written for people: what the file does and how to run it. We write them in English, like all the code of the book.

And a new word, `print`. In the console the answer appeared by itself, but when a file runs, Python shows nothing until asked to. `print(...)` means "print what is in the brackets". Inside the brackets is the same question to the project as in the console, so there are two pairs of brackets here: the outer pair belongs to `print`, the inner one to the question itself.

A file of code that is run as a whole is called a **script**. We will call this file the **project script** `02_02_project.py`: it asks the QGIS project about itself.

We save the file with the **Save As…** button on the editor toolbar: in the window we choose the `scripts` folder and give the file the name `02_02_project.py`. Then we run it with the **Run Script** button on the same toolbar. Three lines appear in the console. On macOS they are:

```
/Users/<name>/linereach_lena/linereach_lena.qgz
/Users/<name>/linereach_lena
EPSG:25830
```

The answers are the same as in the console, but without quotation marks. The console shows a value the way it is written in code, and in code text is written in quotation marks. `print` prints the text itself and needs no quotation marks.

Before the answer one more long line appears in the console, starting with `exec(compile(Path(`. No person typed it: this is how QGIS itself runs our file. If the file is not saved yet (its name on the editor tab has an asterisk `*`), QGIS runs a temporary copy, and this line will contain the path to a temporary folder, not to `scripts`. It does not affect the answer, but it is better to save the file before running it: then `scripts` holds exactly the code we ran.

## How we work with each lesson

Now we can agree on the routine we will keep through the whole book.

For each lesson with code we create one file in `scripts/`. The name starts with the number of the chapter and the number of the lesson, as in `02_02_project.py`: the first number is the chapter, the second is the lesson. Then the files line up in order by themselves, and the name shows where the code comes from.

We type the code by hand, run it and compare the answer with what is shown in the lesson. If it does not match, we first look for the difference ourselves: that is the quickest way to learn to read code. And if we do not find it, the book's repository has, in the `code/` folder, the reference file of the lesson under the same name, and we can compare line by line.

What we download goes into `data/` and is not touched again. What we calculate we write to `output/`. We save the project before closing QGIS.

## Did you know

A `.qgz` file is actually an archive, like `.zip`. If we open our `linereach_lena.qgz` with an archiver, inside there are two files: `linereach_lena.qgs`, the project itself as text in XML format, and `linereach_lena.qgd`, a small SQLite database for the auxiliary data of the project; if there are no such data, it is empty [4]. QGIS used to save projects directly as `.qgs`, and this can still be done by choosing a different file type when saving. The text `.qgs` takes more space, but it can be opened in any text editor to see what QGIS recorded about each layer.

## Programmer's secrets

The workspace is handy to add to the favourites of the **Browser** panel in QGIS: right-click the folder → **Add as a Favorite**. Then the data and results are always at hand, and there is no need to look for them through the file-open window every time.

The rule "nothing in `data/` is edited" is worth keeping strictly, even when we badly want to fix one value by hand. If the source file is edited, a month later nobody will recall that it differs from the downloaded one, and the result cannot be repeated. An edit is always code that reads the source file and writes the corrected one to `output/`.

## New terms

| Term | What it is |
|---|---|
| project file `.qgz` | the QGIS project file: an archive holding the project description in XML and a small database of auxiliary data |
| `.qgs` | the same project without compression, an ordinary text file |
| project CRS | the project's coordinate reference system: the map on the screen is drawn in it |
| relative path | a path counted from the workspace, for example `data/boundary.gpkg` |
| absolute path | a full path, from the root of the disk |
| `QgsProject` | the QGIS project that is open now |
| `instance()` | returns the one project that is open |
| `fileName()` | the path to the project file; an empty string if the project is not saved |
| `homePath()` | the folder in which the project file lies |
| `crs()` | the coordinate reference system |
| `authid()` | the code of the coordinate reference system, for example `EPSG:25830` |
| `print()` | print a value in the console |
| comment | a line with `#` that Python skips |
| script | a file of code that is run as a whole |
| editor | the code editor in QGIS, opened from the Python Console |

## If something goes wrong

**An empty answer `''`.** `fileName()` and `homePath()` returned an empty string, which means the project is not saved yet, or another, new project is open. We save the project or open `linereach_lena.qgz` and run again.

**`AttributeError: 'builtin_function_or_method' object has no attribute 'fileName'`.** We forgot the brackets after `instance` and wrote `QgsProject.instance.fileName()`. Without brackets `instance` is not executed, and Python tries to find `fileName` on the action itself rather than on the project. Correct: `QgsProject.instance().fileName()`.

**`AttributeError: 'QgsProject' object has no attribute 'filename'`.** A small `n` in `filename`. The project has only `fileName`, with a capital `N`. At the end of the message Python itself suggests a similar name: `Did you mean: 'fileName'?`.

**The answer `'EPSG:4326'` instead of `'EPSG:25830'`.** The project's coordinate reference system is the wrong one. This means we did not change it in **Project → Properties… → CRS**, or another project is open.

**The file does not run.** There are usually two causes. If we press **Run Script** on a new tab where nothing has been typed yet, the editor answers `Empty scripts cannot be run!`: there is nothing to run. And if the code has a typo that keeps Python from even reading it, for example an unclosed bracket, the editor marks the line with the error, puts the cursor on it and does not run the file at all; we correct that line and run again [5]. An unsaved file is no obstacle: it runs as a temporary copy, as said above. (from the QGIS source code, not tested on our computer)

## Your data

Set up the same kind of folder for your own municipality: `linereach_` followed by its name in Latin letters, in lower case, without spaces or accents. Take the coordinate reference system in which your region publishes its official data, not the one that follows from longitude. In Asturias that is EPSG:25830 for the whole region, including the western municipalities beyond 6° W. Elsewhere it may be EPSG:25829 (ETRS89 / UTM zone 29N), as in Galicia, or EPSG:25831 (zone 31N), as in Catalunya. Run the same file `02_02_project.py`. The third line should show the code of your coordinate reference system.

## Three questions to think about

1. Why do we never edit the source data in `data/` by hand?

:::{dropdown} Answer
Because they are the reference point. If they are edited, the result can no longer be repeated: nobody will know that the file differs from the downloaded one. Any edit is made by code that reads the source file and writes the corrected one to `output/`; then the edit itself is recorded and repeatable.
:::

2. Why does the project need relative paths if everything works on our computer with full ones too?

:::{dropdown} Answer
So that the project opens on another computer or after the folder is moved. A full path is tied to one place on one disk. A relative one is counted from the workspace and stays correct wherever the folder is moved as a whole.
:::

3. Why is `print` needed in a file but not in the console?

:::{dropdown} Answer
The console itself shows the result of the last line we typed. When a file runs, Python executes the lines one after another and shows nothing until asked. `print` is that request.
:::

## Three exercises

1. Add to the file `02_02_project.py` a line that prints not the code but the full name of the project's coordinate reference system. A hint is in the name: the English word for it is `description`.

:::{dropdown} Answer
```python
print(QgsProject.instance().crs().description())
```

For us this line printed:

```
ETRS89 / UTM zone 30N
```

It is the same name we chose in **Project Properties**.
:::

2. Add to the same file a line that prints the QGIS version, so that the output shows which version the code was run in.

:::{dropdown} Answer
```python
print(Qgis.version())
```

For us it printed:

```
4.4.0-Auckland
```

Recording the version next to the result is the same idea as in the LineReach run report: later it lets us understand why a result differs on another version.
:::

3. Why did we choose EPSG:25830 for the distances from buildings to lines, and not EPSG:4326, in which the OpenStreetMap data arrive?

:::{dropdown} Answer
In EPSG:4326 the coordinates are degrees of latitude and longitude, and a distance in it comes out in fractions of a degree; moreover, a degree of longitude and a degree of latitude are different numbers of metres. EPSG:25830 is a projection in metres for zone 30, in which Lena lies, and a distance in it is metres on the ground. So before distances are calculated, all layers are transformed to EPSG:25830.
:::

## Notes and sources

1. The code answers and error messages were obtained by us on 02.12.2026 in QGIS 4.4.0 (Python from QGIS, macOS, Intel processor): the empty answers of the unsaved project; after saving, the file path, the workspace, `EPSG:25830`, `ETRS89 / UTM zone 30N`; relative paths by default; the contents of the `.qgz` archive; the texts of the two `AttributeError` messages. The cells added later were run in the same place on 27.12.2026.
2. QGIS Python API, class `QgsProject`. <https://qgis.org/pyqgis/4.4/core/QgsProject.html> (accessed 27.12.2026).
3. EPSG registry: EPSG:25830, ETRS89 / UTM zone 30N. <https://epsg.org/crs_25830/ETRS89-UTM-zone-30N.html> (accessed 27.12.2026).
4. QGIS User Guide, "QGIS File Formats": a QGZ file is a zip archive with a QGS and a QGD file; QGD is an SQLite database with the auxiliary data of the project. <https://docs.qgis.org/4.4/en/docs/user_manual/appendices/qgis_file_formats.html> (accessed 27.12.2026).
5. QGIS, source code of the Python console editor, branch `release-4_4`, `python/console/console_editor.py`, functions `runScriptCode` and `syntaxCheck`: an empty file is not run (message `Empty scripts cannot be run!`), a file with a syntax error is not run, and an unsaved file is run as a temporary copy. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_editor.py> (accessed 27.12.2026).
