---
title: "The core without QGIS, and the first tests"
---

## Where we left off

Version 0.1 of the tool is ready: the distance from each residential building to the nearest line, the band, the table by parish, the line completeness map and the distance check. All of this is done by the scripts in the folder `linereach_lena/scripts`. The scripts rest on the **core**, the module `linereach_core.py`: the rules and calculations that need no map. These are the distance bands, the voltage class, the suppression of small table cells, the time on a stretch of road.

So far the core has lived among the lesson scripts, and we checked it with a separate check script, by eye: we printed the answers and compared them with what we had worked out by hand.

Today the core moves to the tool folder, and it gets **tests**: checks that the computer runs itself and itself reports whether everything is in order.

Files of the lesson. There are three new names:

| File | What we call it | What it is |
|---|---|---|
| `linereach/linereach_core.py` | **core** | its new place: the tool folder |
| `linereach_lena/scripts/linereach_core.py` | **pointer to the core** | new: two lines that read the core from the tool folder |
| `linereach/tests/test_core.py` | **core tests** | new: nine checks of the core functions |
| the **Terminal** window in VS Code | **terminal** | the VS Code terminal, the same one we use for git: the window where we type commands to the computer |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. Version 0.1 works: it is made by scripts that we run one at a time in QGIS. Version 0.2 turns the scripts into a tool: a core with tests, one Processing algorithm with settings in files and a run report, and working in QGIS 3.44 and 4.x. Today is the first step: the core moves to the tool folder and gets tests.

Why start with the core? In the specification the code is split into two layers. The **core** is the rules and calculations without a map, plain Python without QGIS. The **QGIS layer** is everything that reads layers, measures geometry and writes results. The core is the easiest to check: it needs neither a map nor QGIS, which means it can be checked as many times as we like in a second. If the core makes a mistake, every result of the tool will be wrong, so we check it first [3].

## What we want to know

How to make the core live in one place, and the checks of the core run with one command and report by themselves whether everything is right.

The picture of the lesson:

```
linereach_lena/scripts/linereach_core.py   ->  moves to  linereach/linereach_core.py
        |
        |  the old place keeps a pointer: two lines that read the core from the tool folder
        v
the scripts in linereach_lena/scripts still say "import linereach_core" and still work
        |
linereach/tests/test_core.py: nine tests, each a case worked out by hand
        |
        |  VS Code, Terminal:  <Python of QGIS> -m unittest discover -s tests -v
        v
"Ran 9 tests ... OK"   or   "FAILED" with the test, the answer and what was expected
```

The diagram reads from top to bottom. The core moves from the scripts folder to the tool folder. In its old place a pointer remains: two lines that read the core from its new place. So all the old scripts that say `import linereach_core` work as before. Below is the tests file in the tool folder: nine tests, each with a case worked out by hand. At the bottom is the run: in the VS Code terminal one command runs all the tests with the Python from QGIS. The answer is either "Ran 9 tests … OK" or "FAILED" with the name of the test, the answer received and the one expected.

Step by step:

1. **The core in the tool folder.** The move and the pointer.
2. **What a test is.** The module `unittest`, a test class and the `assert…` checks.
3. **Running in the terminal.** One command, all the tests.
4. **A test that failed.** What a failure looks like and how to read it.

The new skill of the lesson is writing and running tests. The code belongs to the core.

The check of the lesson: all nine tests pass, and the old scripts still find the core.

## Data for this lesson

There are no new data. The tests read only the bands file `config/distance_bands.csv` of the tool folder.

## Building block 1. The core in the tool folder

**The move.** The core is the code of the tool, not a lesson script. Its place is in the tool folder `linereach`, next to the tool description, the settings and the check rules. Then whoever takes the tool gets the core with it.

1. We open the folder `linereach_lena/scripts` in Finder (File Explorer on Windows).
2. We copy the file `linereach_core.py` (**Cmd+C** on macOS, **Ctrl+C** on Windows and Linux) and paste it (**Cmd+V** or **Ctrl+V**) into the tool folder `linereach`, next to `README.md`.
3. We open the tool folder in VS Code: **File → Open Folder…** → `linereach`.

In VS Code the list of the folder's files opens on the left, and `linereach_core.py` is in it. We open it and amend two lines of description.

The first is at the very beginning of the file, in the description of the module. After the line `Scripts use it with "import linereach_core as core".` we add the line:

```python
It lives in the tool folder; the scripts folder holds only a pointer to it.
```

The second is in the description of the function `strip_width`, the width of the strip in which the rules forbid building. This function takes no part in the tool's calculation: we compare distance bands, not the strip (assumption A1 in `docs/ASSUMPTIONS.md`) [3]. Let this be said directly in the code. After the line `ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.` we add:

```python
For reference only: the calculation compares distance bands, not this strip (assumption A1).
```

We save the file: **Cmd+S** on macOS, **Ctrl+S** on Windows and Linux.

**The pointer.** Now the old copy of the core remains in the scripts folder. Two copies are dangerous: fix one, forget the other, and the scripts will calculate by the old rules. So we replace the old copy with a **pointer**: a file with the same name that calculates nothing itself but reads the core from the tool folder.

We open the file `linereach_lena/scripts/linereach_core.py` in VS Code (**File → Open File…**), select all the text (**Cmd+A** on macOS, **Ctrl+A** on Windows and Linux) and replace it with these four lines, two of comment and two of code:

```python
# The core of LineReach lives in the tool folder: linereach/linereach_core.py.
# This file only reads that file and runs it here, so the scripts in this folder keep working.
from pathlib import Path
exec((Path(__file__).resolve().parents[2] / "linereach" / "linereach_core.py").read_text(encoding="utf-8"))
```

We take the last line apart from the inside out:

- `__file__` is the path to this very file; Python knows it for every module.
- `.resolve()` is the full path, from the root of the disk.
- `.parents[2]` is the folder two levels above the file's folder. `parents[0]` is `scripts`, `parents[1]` is `linereach_lena`, `parents[2]` is the shared folder that holds both `linereach_lena` and `linereach`.
- `/ "linereach" / "linereach_core.py"` is the path to the core in the tool folder.
- `.read_text(encoding="utf-8")` is the text of the core as one string.
- `exec(…)` runs this text here, as if it were written in this file.

So all the classes and functions of the core appear in the pointer. A script that writes `import linereach_core as core` finds the pointer and gets the core, the one in the tool folder. There is one core, and it is edited in one place. We save the file.

The core check script `check_core.py`, the one that printed the answers of the core to compare by eye, stays where it is: it also works through the pointer.

**We check it in QGIS.** We open the Python console in QGIS. We add the scripts folder to the list where Python looks for modules, load the core and ask two things: where the module was loaded from, and whether it calculates a band correctly. If QGIS was already open and the core had been loaded in it, it is better to restart it: Python remembers a module loaded earlier.

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
Path(core.__file__).parent.name == "scripts", core.band_for_distance(10.0, core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv"))
```

```
(True, 2)
```

`core.__file__` is the path of the file from which Python took the module; `Path(…).parent` is the folder of that file, and `.name` is the name of the folder. The name is `scripts`: the module was loaded from the scripts folder, and that is the pointer. And the function `band_for_distance` came from the core in the tool folder: a building exactly 10 m away fell into the second band, as it should, since the lower limit belongs to the band [4].

**In short:** the core lives in the tool folder; the scripts folder has a pointer that reads it.

## Building block 2. What a test is

Until now we checked the core with a script that printed answers, and we compared them by eye with what we had worked out by hand. That works as long as there are few functions and we remember what to expect. A **test** does the same, but compares by itself: it holds both the call of the function and the answer worked out by hand in advance. The computer runs all the tests and says briefly: all passed, or which one failed.

Python has the standard module `unittest` for this [1]. It is part of Python itself, nothing needs installing, and the Python inside QGIS has it too. Tests are written like this:

- **a test class**: `class TestDistanceBands(unittest.TestCase):`. A class is a group of functions under one name. The word in brackets, `unittest.TestCase`, says that this is a group of tests. The name of the class starts with `Test`;
- **a test**: a function inside the class whose name starts with `test_`. Inside it there is a call of a core function and a check of the answer. Its first parameter is `self`: that is how functions inside a class are written; through `self` we call the checks;
- **checks**:

| Check | What it checks |
|---|---|
| `self.assertEqual(a, b)` | `a` equals `b` |
| `self.assertIsNone(a)` | `a` is `None` |
| `self.assertAlmostEqual(a, b)` | `a` and `b` are equal to seven decimal places: for decimal numbers |
| `with self.assertRaises(ValueError):` | the code in the block under `with` stops with a `ValueError` |

Why do decimal numbers have their own check? We ask the Python console in QGIS how many minutes 2.4 km take at 80 km/h:

```python
2.4 / 80 * 60
```

```
1.7999999999999998
```

Not exactly `1.8`. Decimal numbers are stored in binary with a tiny error, and `assertEqual` will not forgive that.

We create a folder `tests` in the tool folder: in VS Code, right-click on the empty space below the list of files on the left → **New Folder…** → `tests`. In it, a file `test_core.py`: right-click on the folder `tests` → **New File…** → `test_core.py`. We type:

```python
# Tests of the LineReach core: each test gives a function a case worked out by hand
# and checks the answer. The core needs no QGIS, so the tests need no QGIS either.
# Run from the tool folder:  <Python of QGIS> -m unittest discover -s tests -v

import sys
import unittest
from pathlib import Path

tool_folder = Path(__file__).resolve().parents[1]      # tests/ -> the tool folder
sys.path.insert(0, str(tool_folder))

import linereach_core as core

bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")


class TestDistanceBands(unittest.TestCase):

    def test_bands_file(self):
        self.assertEqual(len(bands), 5)
        self.assertEqual(bands[0].from_m, 0)
        self.assertIsNone(bands[-1].to_m)

    def test_band_boundaries(self):
        distances = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
        expected = [1, 2, 2, 3, 4, 5, 5]         # a band includes its lower boundary only
        self.assertEqual([core.band_for_distance(d, bands) for d in distances], expected)

    def test_negative_distance_has_no_band(self):
        self.assertIsNone(core.band_for_distance(-1.0, bands))

    def test_count_by_band(self):
        self.assertEqual(core.count_by_band([1, 1, 2, None]), {1: 2, 2: 1, None: 1})


class TestVoltage(unittest.TestCase):

    def test_two_circuits_take_the_highest(self):
        self.assertEqual(core.parse_voltage("30000;12000"), 30.0)

    def test_tag_that_is_not_a_number(self):
        with self.assertRaises(ValueError):
            core.parse_voltage("30 kV")

    def test_voltage_classes(self):
        voltages = [30, 132, 220, 400, 300]
        expected = ["01", "02", "03", "04", None]
        self.assertEqual([core.voltage_class(v) for v in voltages], expected)


class TestTableAndTime(unittest.TestCase):

    def test_one_small_cell_in_a_two_by_two_table(self):
        cells = {("A", "x"): [3, 5], ("A", "y"): [10, 20], ("B", "x"): [8, 16], ("B", "y"): [12, 30]}
        hidden = core.cells_to_hide(cells, ["A", "B"], ["x", "y"])
        self.assertEqual(sorted(hidden), [("A", "x"), ("A", "y"), ("B", "x"), ("B", "y")])

    def test_segment_minutes(self):
        self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.8)
        self.assertIsNone(core.segment_minutes(2.4, None))


if __name__ == "__main__":
    unittest.main()
```

We save the file. We go through where each expected answer came from. A test is good only if the answer in it was worked out independently of the function: by hand, from the rule.

**The start of the file.** The tests live in the folder `tests`, and the core one level up, in the tool folder. `Path(__file__).resolve().parents[1]` is the tool folder. `sys.path.insert(0, …)` puts it first in the list where Python looks for modules, so `import linereach_core` finds the core. The bands file is read once and is needed by several tests.

**`test_bands_file`.** The bands file has five lines. The first band starts at 0 m. The last has no upper limit.

**`test_band_boundaries`.** The distances are chosen right at the limits: 10.0 is exactly on the limit between the first and second, 24.9 just under 25, 25.0 exactly on it, 99.99 just under 100, 100.0 exactly on it. By the rule the lower limit belongs to the band and the upper one does not: 10.0 → 2, 25.0 → 3, 100.0 → 5. Errors live most often exactly at the limits.

**`test_negative_distance_has_no_band`.** A negative distance does not exist; the function answers `None` rather than inventing a band.

**`test_count_by_band`.** Two buildings in the first band, one in the second, one without a band: `{1: 2, 2: 1, None: 1}`.

**`test_two_circuits_take_the_highest`.** The OpenStreetMap tag `"30000;12000"` is two circuits on one line, 30 and 12 kV. By the rule we take the larger: 30 kV.

**`test_tag_that_is_not_a_number`.** The tag `"30 kV"` is not a number of volts. The function must stop with a clear error, not return something strange.

**`test_voltage_classes`.** The BTN classes: below 100 kV is `"01"`, from 100 to 150 is `"02"`, 220 is `"03"`, 400 is `"04"`. And 300 kV fits no class: `None`.

**`test_one_small_cell_in_a_two_by_two_table`.** A 2 × 2 table: rows A and B, columns x and y, each cell with a number of buildings and dwellings. Cell A–x has three buildings, fewer than five: we hide it. Now row A has one hidden cell, and its number can be found by subtraction from the row total. So we hide one more cell of row A, the one with the fewest buildings: A–y. Column x now has one hidden cell, A–x, so we hide B–x. Column y has one hidden cell, A–y, so we hide B–y. All four are hidden. That is how it goes: in a small table one small cell drags all the others along. `sorted` is needed because the function may return the cells in another order, and only the set of them matters.

**`test_segment_minutes`.** 2.4 km at 80 km/h: 2.4 / 80 × 60 = 1.8 minutes. Without a speed, `None`.

**The last two lines.** `if __name__ == "__main__":` means "if this file was run on its own, not loaded from another". Then `unittest.main()` runs the tests. We will run them differently, with a command for the whole folder, but these lines make it possible to run one file too.

**In short:** a test is a call of a function and an answer worked out by hand; `unittest.TestCase` gathers tests into a class, and `self.assert…` compares.

## Building block 3. Running in the terminal

Tests are run in the terminal, the same VS Code window for typed commands in which we work with git. We open it: **View → Terminal**. It already stands in the folder open in VS Code, the tool folder `linereach`.

We run the tests with the Python that is inside QGIS: then the version of Python is the same as that of the tool in QGIS. On macOS it lives inside the QGIS application. For us it is `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`; if QGIS has another name, the path will be different. First we ask for its version:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" --version
```

```
Python 3.12.11
```

The path is in quotes: that way the terminal does not get confused if there are spaces in the path. Now the tests:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.001s

OK
```

```{figure} ../images/ch07-01-tests-ok.png
:alt: The panel at the bottom of the VS Code window with the Terminal tab open (next to the tabs Problems, Output, Debug Console, Ports): the command with the Python version and the answer `Python 3.12.11`, the command that runs the tests, nine lines with `ok`, and the result `Ran 9 tests in 0.001s` and `OK`
:width: 80%

The panel at the bottom of the VS Code window with the Terminal tab open (next to the tabs Problems, Output, Debug Console, Ports): the command with the Python version and the answer `Python 3.12.11`, the command that runs the tests, nine lines with `ok`, and the result `Ran 9 tests in 0.001s` and `OK`.
```

The parts of the command:

| Part | What it means |
|---|---|
| `-m unittest` | run the module `unittest` as a program |
| `discover` | find the tests by itself: all files `test*.py` and all the `test_…` functions in them |
| `-s tests` | look in the folder `tests` |
| `-v` | in detail: one line per test |

Nine tests, each with `ok`, and `OK` at the end. The time may differ on another computer: thousandths of a second. On Windows and Linux the tests are run with the Python that QGIS is installed with; this has not been checked on our computer.

**In short:** one command in the terminal runs all the tests; `OK` means they all passed.

## Building block 4. A test that failed

We look at what a failure looks like, on purpose. Suppose someone decided that a building exactly on the 10 m limit belongs to the first band. We change the expected answer in `test_band_boundaries`: the second number in `expected`, from `2` to `1`:

```python
        expected = [1, 1, 2, 3, 4, 5, 5]         # a band includes its lower boundary only
```

We save and run the same command:

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... FAIL
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

======================================================================
FAIL: test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/<name>/linereach/tests/test_core.py", line 27, in test_band_boundaries
    self.assertEqual([core.band_for_distance(d, bands) for d in distances], expected)
AssertionError: Lists differ: [1, 2, 2, 3, 4, 5, 5] != [1, 1, 2, 3, 4, 5, 5]

First differing element 1:
2
1

- [1, 2, 2, 3, 4, 5, 5]
?        ---

+ [1, 1, 2, 3, 4, 5, 5]
?     +++


----------------------------------------------------------------------
Ran 9 tests in 0.001s

FAILED (failures=1)
```

We read it from top to bottom:

1. The test `test_band_boundaries` has `FAIL`; the other eight passed.
2. `File "…/tests/test_core.py", line 27`: where exactly, the file and the line.
3. `AssertionError: Lists differ`: the lists are different: on the left what the function answered, `[1, 2, 2, …]`, on the right what we expected, `[1, 1, 2, …]`.
4. `First differing element 1`: the first difference is in element number 1 (counting from zero), that is, the second: the function answered `2`, we expected `1`.
5. At the bottom, `FAILED (failures=1)`: one test failed.

Here it is the test that is wrong, not the core: the bands rule is written in the bands file and in the specification, and the lower limit belongs to the band. We put the `2` back, save and run again: `OK` once more.

It also happens the other way round: someone changes the core, and a test that used to pass starts failing. Then the test has caught an error before it reached the results. That is what tests are written for.

**In short:** `FAIL` shows the test, the line, the answer received and the one expected; we work out who is right, and the rule decides.

## Checking the result a second way

The tests passed: that is the first check. The second is the old scripts: in QGIS we loaded the core through the pointer and got `(True, 2)`. The pointer works, and the band is still calculated by the rule.

We add to the tool description. In `README.md`, at the end of the table of files, after the row `CHANGELOG.md`, we add two rows:

```
| `linereach_core.py` | the core: rules and calculations that need no map |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

We save and record what we have done in the history: the git working cycle, in the same terminal. First `git status` and `git diff`, then:

```
git add linereach_core.py tests/test_core.py README.md
git commit -m "Core in the tool folder with its first tests"
git push
```

Three files of the tool folder go into the history. The pointer lives in the workspace `linereach_lena`, which is not part of the repository.

## Did you know

Tests that check small pieces of code separately are called **unit tests**. The module `unittest` came into Python in version 2.1, in April 2001, under the name PyUnit; it was written by Steve Purcell [2]. It was made on the model of JUnit, a test library for the Java language, and JUnit in its turn repeats the test library that Kent Beck wrote for the Smalltalk language [2]. Hence the look of our tests: the test classes and the `assert…` checks follow the model of JUnit [1].

## Programmer's secrets

**The answer in a test is worked out by hand.** If the expected answer is obtained with the same function, the test checks only that the function agrees with itself. The answer must come from the rule: from the settings file, from the specification, from a recalculation on paper.

**Limits are the main place for tests.** 10.0 and 25.0 metres catch the error "less than" instead of "less than or equal to". In the middle of a band such an error cannot be seen.

**One source of truth.** Two copies of the core will one day drift apart. The pointer keeps a single copy, and the old scripts go on working.

**A test that cannot fail checks nothing.** That is why we deliberately broke the expectation and saw that the test really fails.

## New terms

| Term | What it means |
|---|---|
| test | a call of a function and an answer worked out in advance; the computer compares them itself |
| module `unittest` | the standard Python module for tests |
| test class, `unittest.TestCase` | a group of tests under one name; the tests are `test_…` functions |
| `self.assertEqual`, `assertIsNone`, `assertAlmostEqual`, `assertRaises` | checks: equal, is `None`, almost equal, stopped with an error |
| `python -m unittest discover -s tests -v` | find and run all the tests in the folder `tests`, in detail |
| pointer to the core | a file in the scripts folder that reads the core from the tool folder |
| `exec(text)` | run a text as Python code |

## If something goes wrong

**`ModuleNotFoundError: No module named 'linereach_core'`** in the terminal: the tests did not find the core: the file `linereach_core.py` was not copied to the tool folder `linereach`, or it has another name. The tests file itself puts the tool folder into the search list, so the trouble is with the core file: it has to lie next to `README.md`.

**`ImportError: Start directory is not importable: 'tests'`** in the terminal: the command was not run from the tool folder, and there is no folder `tests` beside it. VS Code must have the folder `linereach` open; where the terminal stands can be checked with the command `pwd`.

**`FileNotFoundError: … linereach/linereach_core.py`** in QGIS: the pointer did not find the core: the file was not copied to the tool folder, or the tool folder does not lie next to `linereach_lena`.

**`zsh: no such file or directory: /Applications/QGIS…`**: QGIS has a different application name on this computer. We look up the name in the **Applications** folder in Finder and correct the path.

**`Ran 0 tests`**: the tests were not found: the file is not named `test….py`, the functions do not start with `test_`, or the file is not in the folder `tests`.

## Your data

**Your settings, your tests.** If you have other bands in `distance_bands.csv`, the test `test_band_boundaries` will fail: it has the limits 10, 25 and 100 m. That is right: the test is saying that the rule has changed. Correct the distances near your limits and the expected bands in the test.

**Your own cases.** Found an unusual voltage tag in your data, for example `"20000;20000"` or `"110000"`? Add a check for it to the test `test_two_circuits_take_the_highest`, which checks `parse_voltage`, the function that reads the tag, or write a new test with an answer worked out by hand.

## Three questions to think about

1. Why can the expected answer in a test not be obtained with the same function that is being checked?

:::{dropdown} Answer
Then the test compares the function with itself and always passes, even if the function is wrong. The expected answer must come from the rule: from the settings, from the specification, from a calculation by hand.
:::

2. Why is there a pointer in the scripts folder if the core is already in the tool folder?

:::{dropdown} Answer
The old scripts write `import linereach_core` and look for the module in their own folder. The pointer with the same name reads the core from the tool folder. This way the scripts work, and the core stays in a single copy.
:::

3. Why did we use `assertAlmostEqual` for 1.8 minutes, and not `assertEqual`?

:::{dropdown} Answer
Decimal numbers are stored in a computer with a tiny error: 2.4 / 80 × 60 in Python gives 1.7999999999999998. `assertAlmostEqual` compares to seven decimal places and forgives such an error.
:::

## Three exercises

1. What answer will `band_for_distance` give for 50.0 m? First by the rule, then with a command: add the distance to the test `test_band_boundaries`.

:::{dropdown} Answer
By the rule the lower limit belongs to the band: 50.0 m is the start of the fourth band, so the answer is 4. We add the pair `50.0` and `4` to the lists `distances` and `expected`. The two lines of the test become:

```python
        distances = [4.2, 10.0, 24.9, 25.0, 50.0, 99.99, 100.0, 250.0]
        expected = [1, 2, 2, 3, 4, 4, 5, 5]      # a band includes its lower boundary only
```

We save the file and run the tests with the same command. The answer ends like this:

```
Ran 9 tests in 0.001s

OK
```

There are still nine tests, and they all pass: the function answered 4.
:::

2. Where in the core is it written that the lower limit belongs to the band and the upper one does not?

:::{dropdown} Answer
In the method `contains` of the class `DistanceBand`: `self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)`. On the left `<=`, on the right `<`. We check it in the QGIS console on the second band, from 10 to 25 m:

```python
band = core.DistanceBand(2, 10.0, 25.0, "very close")
```

```python
band.contains(10.0), band.contains(25.0)
```

```
(True, False)
```

10 m belongs to the band; 25 m no longer does.
:::

3. What voltage class does the tag `"132000"` have? Work it out yourself, then check in the QGIS console or in a test.

:::{dropdown} Answer
132 kV is between 100 and 150 kV, class `"02"`. In the QGIS console, where the core is already loaded under the name `core`:

```python
core.voltage_class(core.parse_voltage("132000"))
```

```
'02'
```

The function `parse_voltage` read the tag and gave 132 kV, and `voltage_class` found the class. In the test `test_voltage_classes` it is the second case: 132 → `"02"`.
:::

## Notes and sources

1. Python 3.12, module `unittest`: test classes, `assert…` checks, running with `python -m unittest discover`; the module was modelled on JUnit. <https://docs.python.org/3.12/library/unittest.html>
2. What's New in Python 2.1 (A. M. Kuchling): PyUnit added to the standard library, author Steve Purcell; modelled on JUnit, which in turn was modelled on Kent Beck's test library for Smalltalk; Python 2.1 was released on 17 April 2001. <https://docs.python.org/3/whatsnew/2.1.html>
3. LineReach, specification `docs/SPEC.md`, section 8: two layers of code, the core without QGIS; assumptions `docs/ASSUMPTIONS.md`, A1. <https://github.com/ElviraGD-lab/linereach>
4. The answers were obtained by us on 23.12.2026: the tests with Python 3.12.11 from QGIS 4.4.0 (macOS) in the VS Code terminal; the check of the pointer in the QGIS 4.4.0 console. The answers of the three exercises and of the cell `2.4 / 80 * 60` were obtained on 27.12.2026 with the same core functions and the same tests; they do not depend on the version of Python.
