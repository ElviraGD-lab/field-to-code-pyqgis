---
title: "Installing QGIS 4.4 and finding the Python inside it"
---

## Where we left off

We agreed on what we are building: the question, three users, six outputs. We also agreed on how we count: the distance from the wall of a building to the line on the map, in metres, in the coordinate reference system EPSG:25830, five distance bands, each with its lower boundary inside the band and its upper boundary outside. And we decided on six rules for checking the result before we had calculated anything at all. So far all of this is only our decisions: we have not installed any programs or written any code, and we do not have a single project file yet.

## What we want to know

From this lesson on, the work happens at the computer. So as not to stumble later, we first put the workplace itself in order: we install the right version of QGIS, work out why it is that one, and find inside QGIS the Python language in which we will write all the code of the book.

By the end of the lesson we will have QGIS 4.4 open and will have asked it our first three questions in code: which version of QGIS is installed, which Python is inside it and where QGIS keeps our settings.

## Which version of QGIS to install

The QGIS download page currently offers two versions. One, 3.44.16, is called the long-term release (Long Term Release, LTR). The other, 4.4.0, is the newest [1]. To choose, we need to understand how they differ.

New versions of QGIS come out every four months, and every third one is declared a long-term release: it is supported and fixed until the next long-term release comes out [2]. Companies and administrations usually install the long-term release. It does not have to change every few months, and its errors are put right in bug-fix releases, without new features.

QGIS 4.4.0 came out on 20 November 2026, and it is the first long-term release of the 4 series [2]. For now it is offered as the newest version; it will be moved to the long-term release channel on 26 March 2027, by then as 4.4.4, and until that date 3.44 stays there [2]. In the meantime the fixes 4.4.1, 4.4.2 and 4.4.3 are planned, roughly once a month [2].

We install 4.4, and here is why. The 4 series is built on a new version of the Qt library, with which all the windows of QGIS are drawn, and part of what a programmer sees has changed in it. The plugin we will make at the end of the book will live in QGIS 4. And 4.4 is the version of the 4 series that will become the long-term release and stay with users longest. If we learnt on 3.44 now, in a few months we would have to relearn.

There is an honest caveat too. The download page itself still recommends 3.44 to those for whom stability matters most [1]. For us this means one thing: in the first months 4.4 may have errors that will be fixed in 4.4.1 and later. If we run into such an error, we will show it.

## How to install QGIS 4.4

All the installers are on the QGIS download page [1]. They differ from system to system, while QGIS itself is the same once installed.

**macOS:** we download the file `qgis_pr_final-4_4_0.dmg`, open it and drag QGIS into the **Applications** folder. The installers for macOS are signed and verified by Apple, so the system opens them without extra questions [1]. On our computer (macOS, Intel processor) that is how it went: `QGIS-final-4_4_0` appeared in the **Applications** folder.

**Windows:** there are two ways [1]. The simplest is the installer `QGIS-OSGeo4W-4.4.0-1.msi`: download it, run it, click **Next**. The second is the network installer `osgeo4w-setup.exe`: it downloads the parts of QGIS one by one and suits those who want to keep several versions on one computer and update them. The ready-made MSI file does not include the additional grids for coordinate transformation. Since QGIS 3.20 only a 64-bit version is released [1]. (from the documentation, not tested on our computer)

**Linux:** QGIS is installed from the distribution's own packages or from the repositories of the QGIS project; the download page has instructions for Debian and Ubuntu, Fedora, openSUSE, Arch Linux and others, as well as a Flatpak package [1]. The version in a distribution's standard packages often lags behind, so it is worth checking that it really is 4.4 that gets installed. (from the documentation, not tested on our computer)

## Two versions on one computer

If another QGIS is already on the computer, there is no need to remove it. On macOS each version is installed as a separate application in the **Applications** folder, so two versions live side by side without trouble; the name of the application may or may not carry the version number: on our computer 4.4 is called `QGIS-final-4_4_0`, and 3.44 simply `QGIS`. On Windows the OSGeo4W network installer makes it possible to keep several versions side by side [1].

There is one thing worth knowing here: where the settings are kept. The next section is about that.

## The profile: where QGIS keeps our settings

Everything we set up in QGIS – the interface language, panels, connections to web services, installed plugins – QGIS keeps not inside the program but in a separate folder called the user profile [3]. There can be several profiles: for example, one for learning and one for work, each with its own plugins. If we do nothing, QGIS creates a profile named `default`.

On our computer, under macOS, the profiles are in the folder `~/Library/Application Support/QGIS/`, and inside it there are two folders: `QGIS3` for the 3 series and `QGIS4` for the 4 series. Hence a practical conclusion: 3.44 and 4.4 do not share settings, while all versions of the 4 series work with the same profiles. This is convenient, but if some plugin works in only one of the versions, it will still be visible in both.

There is no need to search for this folder by hand on each system: QGIS itself will tell us where the active profile lies. We do it with code: it will be the third of our first questions.

## Python inside QGIS

QGIS is written mainly in the C++ language, but it has Python inside it. The console, the script editor and almost all plugins work through Python: only a few of the built-in ones, such as Geometry Checker and Topology Checker, are written in C++ [4]. What matters is that Python comes with QGIS: there is no need to install it separately, and for now it is better not to – otherwise there will be two different Pythons on the computer, and it is easy to get confused about which one is running.

There are two places where we will write code. The Python Console is a window in which a line is executed as soon as we press **Enter**. It works like a calculator: handy for asking QGIS something and seeing the answer at once. And the script editor, in which code is written into a file and run as a whole. Today the console is enough for us.

We open QGIS 4.4 and choose **Plugins → Python Console** from the menu. A panel with the prompt `>>>` appears at the bottom of the window. This is the sign that the console is waiting for a command.

## The first three questions

The first question is about the version. We type the line and press **Enter** (the console answers in this lesson are ours [5]):

```python
Qgis.version()
```

QGIS answers:

```
'4.4.0-Auckland'
```

Here is what we wrote. `Qgis` is the name under which QGIS keeps a set of general information about the program itself. The console knows this name in advance: when it opens, it connects the main parts of QGIS by itself, so nothing needs to be added. The dot after the name means "take from it". `version` is what we take: the version. And the round brackets `()` mean "do it". Together: "from Qgis, do version". The answer is in quotation marks because it is text: the version number and its name, Auckland.

The second question: which Python is inside QGIS. Python keeps information about itself in the module `sys`. First we import it:

```python
import sys
```

There is no answer: the import happens silently, and the console simply shows a new prompt `>>>`. Now the question itself:

```python
sys.version
```

Our answer began like this:

```
'3.12.11 (main, Nov 18 2026, 16:24:39) ...
```

`import sys` means "import the module sys"; a module is a set of ready-made tools that sits in Python and waits to be called. The QGIS console imports `sys` by itself when it opens, together with the main parts of QGIS, so here the line `import sys` changes nothing [6]. We write it all the same: in plain Python, outside QGIS, the next line would give an error without it, because Python would not know the name `sys`. `sys.version` means: from the module sys, take version. There are no brackets here, and this is not a typo: `version` in `sys` is not an action but simply a ready value, so there is nothing to execute. We will learn to tell actions from values when we get to them in detail. For now it is enough to see that the Python inside our QGIS is version 3.12.

The third question: where the profile lies.

```python
QgsApplication.qgisSettingsDirPath()
```

The answer is the path to the folder of the active profile. On macOS it looks like this, only with the user name instead of `<name>`:

```
'/Users/<name>/Library/Application Support/QGIS/QGIS4/profiles/default/'
```

`QgsApplication` is the QGIS program itself, while it is running. The prefix `Qgs` stands in front of the names of almost all the parts of QGIS that can be reached from code. `qgisSettingsDirPath` means "path to the QGIS settings folder", and the brackets again say "do it".

At the end of the path is the name of the profile. If no profile has been created or renamed, it is `default`. Before it comes the `profiles` folder inside `QGIS4`, mentioned above. On any system the path will be different, and that is exactly why we ask QGIS for it instead of searching by hand.

## Did you know

A QGIS version has not only a number and a name but also an integer. We ask for it:

```python
Qgis.versionInt()
```

We got:

```
40400
```

For version 4.2.2 this number would be `40202`. The number is built from the version number: two digits for each part except the first. Why is such a number needed? Comparing the two texts "4.10" and "4.4" so that 4.10 comes out newer is not as simple as it seems, whereas anyone can compare 41000 and 40400. So plugins that care which version of QGIS they are running on check exactly this number. The name of the version can also be obtained separately: `Qgis.releaseName()` returned `'Auckland'` for us.

## Programmer's secrets

The console remembers what we typed. The up arrow key brings back the previous line, which can be corrected and executed again without retyping it.

In the console there is no need to write `print` to see the answer: it shows the result of the last expression by itself. In a script file it will not be like that; there the answer has to be printed explicitly. This matters as soon as the code moves from the console into a file.

When a QGIS version has to be named in the book or in an error report, it is better to copy the answer of `Qgis.version()` than to write it from memory. That is also how we will record the version in the LineReach run report.

## New terms

| Term | What it is |
|---|---|
| LTR (Long Term Release) | long-term release: supported and fixed for longer, the one installed in companies |
| Latest Release | the newest version |
| user profile | the folder where QGIS keeps settings and plugins |
| Python Console | a window in QGIS where a line of code is executed at once |
| `>>>` | the console prompt: the console is waiting for a command |
| `import` | to import a module |
| module | a set of ready-made tools that is imported by name |
| `Qgis` | general information about the QGIS program: version, name |
| `QgsApplication` | the running QGIS program itself |
| `Qgs` | the prefix on the names of the parts of QGIS available from code |
| Qt | the library on which the windows of QGIS are built; the 4 series moved to its new version |
| OSGeo4W | the installer for QGIS and related programs on Windows |

## If something goes wrong

**`AttributeError: module 'qgis' has no attribute 'version'`.** This happens if we type `qgis.version()` with a small letter. Python tells capital and small letters apart, and for it `qgis` and `Qgis` are different names. The console knows the name `qgis` too, but it has no version. Correct: `Qgis.version()`.

**`NameError: name 'sys' is not defined`.** This is what plain Python outside QGIS answers if we type `sys.version` without importing the module. Python 3.12 and later add a hint to this message: `Did you forget to import 'sys'?` [7]. In the QGIS console this error does not appear: the console imports `sys` by itself. The rule is the same: first `import sys`, then `sys.version`.

**`AttributeError: type object 'Qgis' has no attribute 'Version'`.** A typo in the name after the dot, here a capital letter in `Version`. Python writes that `Qgis` has no such thing. The way out is the same: compare every letter. At the end of the message Python itself suggests a similar name: `Did you mean: 'version'?`.

**The wrong version.** If `Qgis.version()` answers `'3.44...'`, the wrong QGIS is open. This happens when there are two versions on the computer and we started the old one out of habit.

## Your data

Here "your data" is your own computer. Run all the commands of the lesson in the console, one at a time – `Qgis.version()`, `import sys`, `sys.version`, `QgsApplication.qgisSettingsDirPath()` and `Qgis.versionInt()` – and write down the answers. If the system is different, the answers of `sys.version` and the profile path will be different, and that is normal. What matters is that the QGIS version starts with `4.4`. Then open the profile folder and look at what is in it: this will come in handy when we install plugins.

## Three questions to think about

1. Why did we choose QGIS 4.4 if the download page recommends 3.44 to those for whom stability matters?

:::{dropdown} Answer
Because the book teaches QGIS 4, and the plugin at the end of the book will work in QGIS 4. And 4.4 is the version of the 4 series that moves to the long-term channel on 26 March 2027 and will stay with users longest. Learning on 3.44 would mean relearning later. The price of the choice is possible errors in the first months, which will be fixed in 4.4.1 and later.
:::

2. Why ask QGIS for the profile path with code if it can be found in Finder or File Explorer?

:::{dropdown} Answer
Because the path is different on every system and for every user, while QGIS always knows which profile is active right now. Code gives the right answer on any computer, and the same technique will later come in handy in a tool that has to work not only for us.
:::

3. Why does `Qgis.version()` have brackets while `sys.version` does not?

:::{dropdown} Answer
`Qgis.version()` is an action: QGIS carries it out and returns an answer, and the brackets mean exactly "do it". `sys.version` is a ready value that Python simply keeps; there is nothing to carry out. If we put brackets after a value, Python answers with an error.
:::

## Three exercises

1. Run `Qgis.versionInt()` in the QGIS console. What is the number? What would it be for version 4.2.2 and for a future 4.6.0, and which of the three versions is the newest?

:::{dropdown} Answer
For 4.4.0 it is `40400`. For 4.2.2 it would be `40202`: 40202 is smaller than 40400, so 4.2.2 is older. The number is built from the parts of the version: the first part is written as it is, and each of the next ones with two digits. 4.4.0 gives 4, 04 and 00, together `40400`; 4.2.2 gives 4, 02 and 02, together `40202`. Version 4.6.0 should give `40600`, and it is the newest of the three.

```python
Qgis.versionInt()
```

```
40400
```
:::

2. A building stands 37 metres from a line. Which band does it fall into? And a building exactly 50 metres away?

:::{dropdown} Answer
37 metres is band 3 (from 25 to 50), because 25 ≤ 37 < 50. Exactly 50 metres is band 4 (from 50 to 100): the lower boundary belongs to the band, so 50 is no longer in the third band but in the fourth.
:::

3. Which of the six outputs of LineReach do the firefighters and the 112 service need, and why can it not be published as it is?

:::{dropdown} Answer
They need the layer of residential buildings: the distance from each to a line, the distance band, the number of dwellings, the travel time and the urgency class. It cannot be published as it is, because every building is visible in it. This layer stays with whoever runs the tool, and only the totals by sub-area and the zone grid go out.
:::

## Notes and sources

1. QGIS, download page (Download QGIS for your platform). <https://qgis.org/download/> (accessed 02.12.2026).
2. QGIS, Road Map: release schedule. <https://qgis.org/resources/roadmap/> (accessed 01.12.2026).
3. QGIS Python API, class `QgsUserProfileManager`. <https://qgis.org/pyqgis/4.4/core/QgsUserProfileManager.html> (accessed 05.12.2026).
4. QGIS, source code, branch `release-4_4`: the Python plugins are in the folder `python/plugins`, the C++ plugins in the folder `src/plugins` (`geometry_checker` and `topology` among them). <https://github.com/qgis/QGIS/tree/release-4_4> (accessed 27.12.2026).
5. The console answers (`'4.4.0-Auckland'`, `'3.12.11 …'`, the profile path, `40400`) were obtained by us on 02.12.2026 in the QGIS 4.4.0 window (Python Console); macOS, Intel processor. The cells added later were run in the same place on 27.12.2026.
6. QGIS, source code of the Python console, branch `release-4_4`, `python/console/console_sci.py`, list `_init_statements`: when it opens, the console imports `sys`, `os`, `Path`, `re`, `math` and the main parts of QGIS. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_sci.py> (accessed 09.12.2026).
7. Python, "What's New In Python 3.12", section "Improved Error Messages": the message `NameError: name 'sys' is not defined. Did you forget to import 'sys'?`. <https://docs.python.org/3.12/whatsnew/3.12.html> (accessed 27.12.2026).
