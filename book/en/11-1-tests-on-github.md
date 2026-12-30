---
title: "The tests run by themselves on GitHub"
---

## Where we left off

The LineReach tool is at version 0.4: one run of the plugin gives all six outputs of the specification. The core has sixteen tests, and until now we ran them ourselves, with a command in the terminal, whenever we remembered to. Today the tests start running without us: after every push of the history to GitHub, GitHub itself runs them, on a clean machine and on plain Python, without QGIS. Next to the tests stands a second check: a program that reads the code and looks for suspicious places in it.

There are no calculations today, and we will not need QGIS: all the work is done in VS Code and on the GitHub website.

Files of the lesson. There are two new names:

| File | What we call it | What it is |
|---|---|---|
| `linereach/.github/workflows/tests.yml` | **workflow file** | new file: what GitHub does after every push of the history |
| `linereach/pyproject.toml` | **check settings file** | new file: the settings of the program that checks the code |

The files we edit today:

| File | What changes in it | Where in the lesson |
|---|---|---|
| the module of the general algorithm `linereach/linereach_municipality.py` | two pairs of brackets | building block 4 |
| the results module `linereach/linereach_results.py` | one name | building block 4 |
| `linereach/README.md` | two rows of the table of files | building block 5 |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. In the version plan the next version, 0.9, is the checks: every check from the tool's check rules has been run and reported, and the tests run by themselves at every record in the history [1]. We do the second half of that sentence today. The version does not change because of it.

## Preparation

**VS Code** is open with the tool folder `linereach`, and the terminal is in that folder.

**The folder is clean:**

```
git status
```

The answer is `nothing to commit, working tree clean`.

**The tool's repository is on GitHub**, and `git push` sends the history there.

## What we want to know

How to make the tests run after every record in the history without us taking part, and what a program that checks our code without running it will say about it.

The picture of the lesson:

```
   our computer                              GitHub
   git commit, git push   --------------->   the repository gets the new commit
                                                    |
                                                    v
                                 a clean Linux machine, started for this push
                                   1. takes the files of the repository
                                   2. installs Python 3.12 (no QGIS)
                                   3. runs the tests of the core
                                   4. runs the linter over the code
                                                    |
                                                    v
                                 a green tick or a red cross next to the commit
```

The diagram reads from top to bottom. We record a change and push it to GitHub. GitHub sees the workflow file in the repository and does what is written in it: for this push it starts a clean machine with Linux, takes the files of the repository onto it, installs Python, runs the tests of the core and checks the code. The outcome can be seen on the page of the repository: a green tick if everything passed, a red cross if even one step did not pass.

A check like this has a name: **continuous integration**, CI for short. We need three things from it.

1. **The tests do not depend on our memory.** It is easy to forget to run them before a push. GitHub does not forget.
2. **A clean machine.** Our computer has QGIS installed, and our folders and settings. The GitHub machine has nothing but the files of the repository and Python. If the tests pass there, the core really does depend neither on QGIS nor on our computer. That is how we designed the core, and now it is checked every time.
3. **Everyone sees the outcome.** Whoever opens the repository sees the tick next to the last record.

Five building blocks:

1. **The tests on plain Python.** First on our own computer.
2. **The workflow file.** What GitHub does, and in what order.
3. **The linter.** A program that reads code, and what it said about ours.
4. **Three edits and the settings file.**
5. **We record, push, and look at GitHub.**

The check of the lesson: the tests pass on Python without QGIS; after the push there is a green tick next to the record on GitHub; a test broken on purpose gives a failure.

## Data for this lesson

There are no data: the tests of the core calculate on cases written in the tests themselves, and read only the settings files from the folder `config`.

## Building block 1. The tests on plain Python

Until now we ran the tests with the Python of QGIS: it lives inside the QGIS program and knows its libraries. There is no QGIS on the GitHub machine. So first we check on our own computer that the tests need nothing more than plain Python, installed in the system separately from QGIS.

In the VS Code terminal, from the folder `linereach`:

```bash
python3 --version
```

```
Python 3.14.6
```

For us this is Python 3.14, not the one in QGIS 4.4 (that one is 3.12). The number may be different; what matters is that it is a separate Python. On Windows a separate Python is called `python` or `py`; this is from the Python documentation, and we have not checked it on our computer [2].

The tests with this Python:

```bash
python3 -m unittest discover -s tests -v
```

The last lines of the answer:

```
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

Sixteen tests passed without QGIS. That is how it should be: the test file takes only the core, and the core has not a single `import` line from QGIS.

**In short:** the tests of the core need nothing more than plain Python; so they can be run on a machine that has no QGIS.

## Building block 2. The workflow file

GitHub looks in the repository for a folder `.github/workflows`. Every file in it ending in `.yml` describes one workflow: when to run it and what to do in it [3]. Such a file is called a workflow.

We create the folders and the file. In VS Code, in the **Explorer** panel: a click on the folder `linereach` → the button **New Folder…** → the name `.github` (with a dot at the start) → **Enter**. A click on the new folder `.github` → **New Folder…** → `workflows` → **Enter**. A click on the folder `workflows` → **New File…** → `tests.yml` → **Enter**.

We type into the file:

```yaml
# Runs on GitHub after every push: the tests of the core on plain Python, then the linter.
name: Tests

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - name: Tests of the core
        run: python -m unittest discover -s tests -v
      - name: Linter
        run: |
          python -m pip install ruff==0.17.8
          ruff check .
```

This file is written in the YAML language. In it, as in Python, nesting is given by indents, only here an indent is two spaces, and tabs are forbidden. So we paste the file whole into an empty file, from the first column (`Col 1` in the VS Code status bar), and leave the indents alone.

We read it from top to bottom.

| Line | What it means |
|---|---|
| `name: Tests` | the name of the workflow; it is seen on GitHub under this name |
| `on:` | when to run it |
| `push:` and `branches: [main]` | after every push to the branch `main` |
| `pull_request:` | and also when someone proposes a change to our repository |
| `permissions:` and `contents: read` | the workflow is allowed only to read the files of the repository; it cannot change anything in it |
| `jobs:` and `tests:` | the workflow has one job, and we called it `tests` |
| `runs-on: ubuntu-latest` | the job runs on a GitHub machine with Linux Ubuntu |
| `steps:` | the steps of the job, in order; each starts with a hyphen |
| `uses: actions/checkout@v7` | a ready-made GitHub step: take the files of the repository onto the machine |
| `uses: actions/setup-python@v7` and `python-version: "3.12"` | a ready-made GitHub step: install Python 3.12, the same version as in QGIS 4.4 [4] |
| `name: Tests of the core` and `run: …` | our step: the test command, the same one we have just run, only here Python is called `python` |
| `name: Linter` and `run: \|` | our step of two commands; the bar `\|` means that several lines follow |

The Python version number is in quotes: a version is text, not a number, and in the description of the action itself it is also written in quotes [4].

The words `actions/checkout@v7` and `actions/setup-python@v7` are the names of ready-made steps and the numbers of their versions. They are written and maintained by GitHub itself; the latest releases today are 7.0.1 and 7.1.0 [5].

The two steps we named ourselves are bound by one rule: **if a step ends with an error, the workflow is red.** The test command ends with an error when even one test has not passed. The second command, `ruff check .`, ends with an error when it has found even one remark in the code. The next building block is about it.

We save the file.

**In short:** the workflow file lives in `.github/workflows`; it says when to run the workflow and what steps it has; a step with an error makes the workflow red.

## Building block 3. The linter

Tests check code by running it. There is another way: to read the text of the code without running it and find the places that look like a mistake. A program that does this is called a **linter**. It does not know what the code is supposed to calculate; it knows what typical slips look like: a name was created and never used, a module was imported and forgotten, a comma has gone missing between two strings in a list.

We take the linter **ruff**: its authors describe it as an extremely fast linter for Python, written in Rust [6]. In the workflow file two lines are responsible for it: the first installs ruff version 0.17.8, the second runs the check of all the Python files in the folder (the dot at the end means "this folder").

We named the version exactly, `==0.17.8`. A linter's set of rules changes with every version, and without an exact version a workflow that is green today could turn red tomorrow without a single edit of ours.

We look at what ruff says about our code now. We ran the same version on the files of the tool; here is its answer in the short form, one line per remark:

```
linereach_algorithm.py:8:1: I001 [*] Import block is un-sorted or un-formatted
linereach_core.py:8:1: I001 [*] Import block is un-sorted or un-formatted
linereach_municipality.py:9:1: I001 [*] Import block is un-sorted or un-formatted
linereach_municipality.py:190:13: ISC004 Unparenthesized implicit string concatenation in collection
linereach_municipality.py:194:13: ISC004 Unparenthesized implicit string concatenation in collection
linereach_qgis.py:7:1: I001 [*] Import block is un-sorted or un-formatted
linereach_results.py:9:1: I001 [*] Import block is un-sorted or un-formatted
linereach_results.py:105:9: RUF059 Unpacked variable `tree` is never used
Found 8 errors.
```

Every line is built the same way: the file, the line number, the column number, the rule code and its words. There are eight remarks and three rules. We take each one apart and decide what to do with it: the linter advises, and we decide.

**`ISC004`, two remarks in the module of the general algorithm.** In the list of lines of totals we have long strings written as several pieces in a row:

```python
            f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
            f"{urgency_numbers['sections with buildings']} with buildings near them; "
            f"buildings near a line: {urgency_numbers['buildings near a line']}",
```

Python joins strings that stand next to each other without a comma into one. We use this on purpose: three pieces, one line of the report. But to the eye such a notation cannot be told from a list in which a comma has been forgotten. That is exactly what the rule is about: inside a list, joining without brackets looks too much like a missing comma; if it is intended, it should be put in brackets [7]. The remark is to the point. We put in the brackets.

**`RUF059`, one remark in the results module.** In the line

```python
        tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
```

`dijkstra` gives back two values, and we take both, but we never use `tree` afterwards: we need only the seconds, `cost`. The rule asks us to show that the name is unneeded on purpose, by starting it with an underscore [8]. Also to the point. The name will become `_tree`.

**`I001`, five remarks, one per file.** This is about the order of the `import` lines at the start of a file. To judge from the edit ruff proposes, its order is this: in each group first the lines `import …`, then `from … import …`, and a long list of names one name per line. Our order is different, and the same in all the files of the tool: first the lines `from … import …`, then `import …`. There is no error here, just two different customs. We will not change ours; instead we switch off the rule `I001` in the settings, and record the reason there as well.

The result of the review: three edits in the code, and one rule switched off with an explanation.

**In short:** a linter reads code without running it; ruff found eight remarks under three rules; we accept two rules and edit the code, and switch off one, because we have our own order of imports.

## Building block 4. Three edits and the settings file

**The first edit: brackets around the line about the travel time.**

*Why.* The remark `ISC004`: show that the three pieces are one line.

*Where.* The module of the general algorithm `linereach_municipality.py`, the method `processAlgorithm`, the list `summary = [`. Three lines in a row; the first starts with `f"travel time:`. We select them whole, from the start of the first line to the end of the third, and paste the new ones in their place.

Before:

```python
            f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
            f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
            f"buildings with a travel time: {time_numbers['buildings with a travel time']}",
```

After:

```python
            (f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
             f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
             f"buildings with a travel time: {time_numbers['buildings with a travel time']}"),
```

*What changed.* An opening bracket appeared before the first piece, and a closing one after the third, before the comma. The second and third lines moved one space to the right, so that the pieces stand exactly under one another. The indent of the first line is as before, twelve spaces.

**The second edit: brackets around the line about the sections.**

*Why.* The same remark.

*Where.* The same list, three lines further down: the first line starts with `f"line sections:`.

Before:

```python
            f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
            f"{urgency_numbers['sections with buildings']} with buildings near them; "
            f"buildings near a line: {urgency_numbers['buildings near a line']}",
```

After:

```python
            (f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
             f"{urgency_numbers['sections with buildings']} with buildings near them; "
             f"buildings near a line: {urgency_numbers['buildings near a line']}"),
```

*What changed.* The same two brackets, and the same shift of two lines by one space.

**The third edit: a name that is not used.**

*Why.* The remark `RUF059`.

*Where.* The results module `linereach_results.py`, the function `travel_times`, the loop `for name, tied in zip(names, tied_points):`. The line right under it.

Before:

```python
        tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
```

After:

```python
        _tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
```

*What changed.* An underscore appeared before `tree`. Here it is simpler not to paste the line but to put the cursor before the letter `t` and type one character.

We save both files.

**The check settings file.** In VS Code: a click on the folder `linereach` → **New File…** → `pyproject.toml` → **Enter**. We type:

```toml
# Settings of the tools that check the code of LineReach.

[tool.ruff]
target-version = "py312"                 # the Python of QGIS 4.4

[tool.ruff.lint]
ignore = ["I001"]                        # the order of imports: we keep our own, the same in every file
```

The file `pyproject.toml` is the accepted place for the settings of tools that work with Python code; ruff looks for its settings in it, in the section `[tool.ruff]` [9]. The format is called TOML: the name of a section in square brackets, under it lines of "name = value", and after `#` a comment.

| Line | What it means |
|---|---|
| `target-version = "py312"` | the code must work in Python 3.12: ruff will not suggest things that appeared in newer versions |
| `ignore = ["I001"]` | the rule `I001` is switched off; the reason is recorded next to it |

We save the file.

**We check that the edits broke nothing.** The reading check of the two changed files, and the tests:

```bash
python3 -m py_compile linereach_results.py linereach_municipality.py
```

The command is silent: both files can be read.

```bash
python3 -m unittest discover -s tests
```

```
................
----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

After these three edits and with this settings file, the same version of ruff answers on our files with one line:

```
All checks passed!
```

We also checked the plugin with the three edits by a run on Lena: the run report is the same, line for line, apart from the time of the run and the version number [10]. The brackets and the underscore change only the notation, and the calculation stays as before, so we do not rebuild the plugin archive today.

**In short:** two pairs of brackets and one underscore deal with three remarks; the rule about the order of imports is switched off in `pyproject.toml` with an explanation; the tests pass.

## Building block 5. We record, push, and look at GitHub

**Edit: README.** We open `linereach/README.md`.

*Why.* The folder has two new files, and the table of files must name them.

*Where.* The table of files, the last row, `tests/test_core.py`. The two new rows go right under it.

Before:

```markdown
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

After:

```markdown
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
| `.github/workflows/tests.yml` | on GitHub, after every push: the tests of the core on plain Python and the linter |
| `pyproject.toml` | settings of the linter |
```

*What changed.* Two rows were added.

We save the file.

**Recording it in the history.**

```
git status
```

The answer shows three modified files (`README.md`, `linereach_municipality.py`, `linereach_results.py`) and two new ones: `.github/` and `pyproject.toml`.

```
git add .github pyproject.toml README.md linereach_municipality.py linereach_results.py
git commit -m "Tests and linter run on GitHub after every push; three remarks of the linter fixed"
git push
```

**We look at GitHub.** The workflow starts by itself as soon as GitHub has received the record.

| No. | Where | What to do | What should happen |
|---|---|---|---|
| 1 | the browser | open the page of our repository `linereach` on GitHub | the page of the repository; under its name, a row of tabs |
| 2 | the page of the repository | the tab **Actions** | a list of workflow runs; the top one is named like our record, `Tests and linter run on GitHub…` |
| 3 | the list of workflow runs | wait until the yellow circle to the left of the record changes to a sign | a green tick: all the steps passed |
| 4 | the list of workflow runs | a click on the name of the workflow run, then on the job `tests` | the steps in order, each with a tick; the step **Tests of the core** opens into a log with sixteen `ok` lines, and the step **Linter** ends with the line `All checks passed!` |

The order "the Actions tab, the workflow run, the job, the log of the steps" follows the GitHub documentation [3]. Next to our steps, the job has service steps of GitHub itself: `Set up job` at the start, `Post …` and `Complete job` at the end; the two ready-made steps are called `Run actions/checkout@v7` and `Run actions/setup-python@v7`.

```{figure} ../images/ch11-01-actions-green.png
:alt: The page of a run of the workflow Tests on GitHub: the job `tests` with a green tick and the list of steps; the step Tests of the core is opened, with the last lines `Ran 16 tests` and `OK`
:width: 80%

The page of a run of the workflow Tests on GitHub: the job `tests` with a green tick and the list of steps; the step Tests of the core is opened, with the last lines `Ran 16 tests` and `OK`.
```

If there is a red cross instead of a tick, it is not a breakdown but the workflow doing its job: the step with the cross opens into a log, and it holds the same words we would see in the terminal. For a test it is a line `FAIL` with the name of the test; for the linter, a line with the file, the line number and the rule code.

**In short:** the history has one record with two new files and three edits; after `git push`, GitHub itself starts the workflow, and its outcome can be seen on the Actions tab.

## Checking the result a second way

A workflow that is always green proves nothing until we have seen that it can turn red. We check this on our own computer, with the same command that GitHub runs: we break one test on purpose.

We open `tests/test_core.py` and find the test `test_segment_minutes`. It has the line

```python
        self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.8)
```

A segment of 2.4 km at 80 km/h takes 1.8 minutes. We change `1.8` in this line to `1.9` and save the file. We run the tests:

```bash
python3 -m unittest discover -s tests
```

```
........F.......
======================================================================
FAIL: test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<tool folder>/tests/test_core.py", line 77, in test_segment_minutes
    self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.9)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1.7999999999999998 != 1.9 within 7 places (0.10000000000000009 difference)

----------------------------------------------------------------------
Ran 16 tests in 0.008s

FAILED (failures=1)
```

In place of `<tool folder>` the answer has the path to the tool folder on our computer. Fifteen dots and one letter `F`: one test of the sixteen did not pass. The answer names the test, the line and both numbers: the function gave 1.8, while the test expected 1.9. The command ended with an error, and on GitHub such a step would have made the workflow red.

We put `1.8` back (**Cmd+Z** on macOS, **Ctrl+Z** on Windows and Linux), save the file and make sure that everything is in place:

```bash
python3 -m unittest discover -s tests
```

```
................
----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

```
git status
```

The answer is `nothing to commit, working tree clean`: the broken test did not get into the history.

## What we show and what we do not

The repository and the workflow log hold not one building and not one data file: the tests calculate on invented cases. The workflow log of a public repository can be seen by everyone, and that is one more reason to keep the data out of the repository.

## Did you know

The word "linter" is older than Python. A program named `lint` appeared at Bell Laboratories: the document by Stephen C. Johnson, "Lint, a C Program Checker", is dated 26 July 1978. It read programs in the C language, found errors and unclear places in them, and checked types more strictly than the compiler did [11]. In English, lint is the fluff that gathers on clothes: a small thing that is brushed off before going out. The name has stayed with all programs of this kind.

## Programmer's secrets

**A check that can be forgotten is given to a machine.** The rule "run the tests before pushing" rests on memory. The workflow file holds by itself.

**A clean machine is more honest than our own.** On our own computer something is always installed and something is configured. Tests that pass where there is only the repository and Python prove more.

**Versions are named exactly.** `ruff==0.17.8`, `python-version: "3.12"`, `@v7`: a workflow must give the same answer for the same code, today and in a year.

**The linter advises, a person decides.** We accepted two rules and switched one off. The rule switched off is recorded in the settings file together with the reason: in a year it will be clear that this was a decision, not an oversight.

**A green workflow is trusted after a red one.** A check that has never failed is worth failing on purpose at least once.

## New terms

| Term | What it is |
|---|---|
| continuous integration, CI | checks that a server runs by itself after every push of the history |
| workflow | one such set of checks; described by a file in `.github/workflows` |
| workflow file, `tests.yml` | when to run the workflow and what steps it has |
| job, step | a job runs on one machine and is made of steps; a step is a ready-made action (`uses`) or our command (`run`) |
| YAML | the language of the workflow file: nesting by indents of two spaces |
| linter | a program that reads code without running it and finds suspicious places |
| ruff | the linter for Python that we use |
| linter rule | one checked property of code; each has its own code, for example `ISC004` |
| `pyproject.toml`, check settings file | the settings file of the tools that work with code; ours holds the settings of ruff |
| TOML | the format of this file: sections in square brackets and lines of "name = value" |

## If something goes wrong

**`python3: command not found`** (or on Windows `'python3' is not recognized`): there is no separate Python in the system, or it is called something else. On Windows we try `py`; if there is none, we install Python from python.org [2]. The tests still run with the Python of QGIS, and on GitHub Python is installed by the workflow itself.

**The Actions tab has no workflow runs at all**: the workflow file is in the wrong place or has the wrong name. The path must be exactly `.github/workflows/tests.yml`: the folder `.github` with a dot, in it `workflows`, in it the file. We check `git status`, and that the record has been pushed: `git push`.

**There is a workflow run, but with a red cross straight away, with no steps, and the words `Invalid workflow file`**: an indent in the workflow file is wrong, or there is a tab. We compare the file with the lesson: two spaces per level.

**A red cross on the step Tests of the core**: a test did not pass. We open the step: the log has a line `FAIL` or `ERROR` with the name of the test. We run the tests on our own computer with the same command.

**A red cross on the step Linter**: ruff found a linter remark. The log has the file, the line number and the rule code. Most often it is one of the three edits of building block 4, not done all the way, or the file `pyproject.toml` did not get into the record.

**`SyntaxError` from `py_compile` after the edits**: a bracket is not closed: in each of the two report lines the bracket opens before the first piece and closes after the third, before the comma.

## Your data

- The tests pass with the plain Python of your system, without QGIS.
- Next to your record on GitHub there is a green tick, and so does every step of the job `tests`.
- A test broken on purpose gives `FAILED (failures=1)`, and after putting it back `git status` is clean.

## Three questions to think about

1. Why run the tests on the GitHub machine if they pass on our computer?

:::{dropdown} Answer
Our computer has QGIS installed and our files on it; there the tests may pass thanks to something other people do not have. The GitHub machine has only the files of the repository and Python. If the tests pass there, the core depends neither on QGIS nor on our computer, and this is checked after every push, not when we remember.
:::

2. Why is the version of ruff named exactly in the workflow file, `ruff==0.17.8`?

:::{dropdown} Answer
A linter's set of rules changes from version to version. Without an exact version the workflow would take the newest one each time, and one day it would turn red without a single edit of ours: a rule has appeared, while the code is the same.
:::

3. How does the rule `I001` differ from the other two, and why did we switch it off rather than fix the code?

:::{dropdown} Answer
`ISC004` and `RUF059` point to places that look like a mistake: a missing comma and an unneeded name. `I001` speaks only about the order of the `import` lines; ours is our own and the same in all the files. These are two customs, not an error, so the rule is switched off in the settings, with the reason recorded.
:::

## Three exercises

1. Look at the section `on:` of the workflow file. Will the workflow run if a record is pushed to GitHub on a branch called `trial`?

:::{dropdown} Answer
No. The section says `push:` and `branches: [main]`: after a push the workflow runs only for the branch `main`. It will run when a change is proposed from the branch `trial` into `main`: the line `pull_request:` is responsible for that. This is from the GitHub documentation; we have not checked it on our repository [3].
:::

2. How many tests are there in the class `TestUrgency`? Run only those: the test command has a key `-k`, after which part of a name is written.

:::{dropdown} Answer
```bash
python3 -m unittest discover -s tests -v -k TestUrgency
```

```
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

Two tests: the urgency class from a band and minutes, and reading the urgency file.
:::

3. In the broken test the answer was `1.7999999999999998 != 1.9`. Why did the function give not exactly 1.8, and why does the correct test still pass?

:::{dropdown} Answer
A computer stores fractional numbers in binary form, and 2.4 / 80 × 60 comes out not as exactly 1.8 but as 1.7999999999999998. The test is written with `assertAlmostEqual`: it compares numbers to seven decimal places, and for it this is 1.8. With `assertEqual` the correct test would not pass.
:::

## Notes and sources

1. LineReach: the version plan `docs/ROADMAP.md` (version 0.9), the check rules `CHECKS.md`. <https://github.com/ElviraGD-lab/linereach>
2. Python Software Foundation, "Using Python on Windows": the commands `python` and `py`. <https://docs.python.org/3/using/windows.html> (accessed 29.12.2026).
3. GitHub Docs, "Quickstart for GitHub Actions": the workflow file lives in the folder `.github/workflows`; the workflow runs can be seen on the Actions tab, and the log of the steps in the job of a run. <https://docs.github.com/en/actions/writing-workflows/quickstart> "Workflow syntax for GitHub Actions": `on.push.branches`, `on.pull_request`, `permissions`. <https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions> (accessed 29.12.2026).
4. GitHub, the action `actions/setup-python`, description: the parameter `python-version` in quotes; it is advised to name the version explicitly. <https://github.com/actions/setup-python> (accessed 29.12.2026). The Python in QGIS 4.4.0 on our computer is 3.12.11, according to the tool's run report.
5. GitHub, releases of the actions: `actions/checkout` 7.0.1 of 20.07.2026, `actions/setup-python` 7.1.0 of 22.10.2026; ruff 0.17.8 of 17.12.2026. <https://github.com/actions/checkout/releases>, <https://github.com/actions/setup-python/releases>, <https://github.com/astral-sh/ruff/releases> (accessed 29.12.2026).
6. Astral, ruff documentation: "An extremely fast Python linter and code formatter, written in Rust". <https://docs.astral.sh/ruff/> (accessed 29.12.2026).
7. Astral, ruff documentation, the rule `ISC004` (implicit-string-concatenation-in-collection-literal): joining strings inside a list looks like a missing comma; an intended join is put in brackets. <https://docs.astral.sh/ruff/rules/implicit-string-concatenation-in-collection-literal/> (accessed 29.12.2026).
8. Astral, ruff documentation, the rule `RUF059` (unused-unpacked-variable): a name taken in unpacking and not used; an unneeded name is started with an underscore. <https://docs.astral.sh/ruff/rules/unused-unpacked-variable/> (accessed 29.12.2026).
9. Astral, ruff documentation, "Configuring Ruff" and "Default Rules": the settings in `pyproject.toml`, the section `[tool.ruff]`; the rules switched on without settings, among them `I001`, `ISC004`, `RUF059`. <https://docs.astral.sh/ruff/configuration/>, <https://docs.astral.sh/ruff/default-rules/> (accessed 29.12.2026).
10. The answers were obtained by us on 29.12.2026: the VS Code terminal, Python 3.14.6 (macOS); ruff 0.17.8 on the files of the tool before and after the edits (Linux, Python 3.13); the plugin with the three edits, a run on Lena in QGIS 4.4.0; the workflow on GitHub, a run on 29.12.2026 in the tool's repository: all the steps with a tick, sixteen tests and `All checks passed!` in the log.
11. S. C. Johnson, "Lint, a C Program Checker", Bell Laboratories, 26 July 1978. <https://wolfram.schneider.org/bsd/7thEdManVol2/lint/lint.pdf> (accessed 30.12.2026).
