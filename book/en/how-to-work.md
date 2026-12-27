---
title: "How to work with this book"
---

## What kind of book this is

This is not a Python textbook and not a QGIS reference, but the working diary of one project. In it we build a tool for QGIS and, along the way, learn exactly what that takes. Hence the unusual order: first the task, that is, what we need to do right now, then the tool that does it, and only then the code.

You can simply read the book, but it gives the most if you walk alongside us and do the same thing on your own municipality. Then at the end you will have not a set of notes but a working tool of your own and a result of your own.

## What you can learn here

First of all, the foundation of the Python language: numbers and text, lists and dictionaries, conditions and loops, functions, errors, files, modules and classes. You need no programming experience for this; everything starts from the first line. Everything else in the book rests on this foundation, so here we go through it without hurry and in detail.

Then, how QGIS is built on the inside. Everything you are used to doing with the mouse – opening a layer, looking at the table, building a buffer, styling a map – can be done with a command. What matters most here is not memorising commands but understanding what parts the program is made of, how to find the command you need and how to read its description. Then anything you forget can always be found again.

And finally, how to take a calculation all the way to a tool that another person can use. First it is a script, then an algorithm in the Processing panel, and in the end a plugin in the QGIS catalogue – with tests, settings and a description. On the way git, code checking and other habits appear, the ones nobody in a company works without.

There is a fourth thing too, although it is hard to name in one word. We keep doing the same thing over and over: we break the task into steps, name the data, check the result a second way and write down what can be trusted and what cannot. By the end of the book this becomes a habit, and it is perhaps the most useful thing you can take away from it.

## What you will not find here

QGIS from the very beginning: we assume that a layer, an attribute table and a coordinate reference system are already familiar to you.

All of Python and all of QGIS. From the language we take a solid foundation, from QGIS what our tool needs. What the tool does not need is not in the book, even if it is interesting.

And there will be no easy ride either. Nobody gets code right the first time. But every error we meet on the way is worked through in the book: what the program wrote, what it means and what to do about it.

## What you need to be able to do beforehand

Work in QGIS with the mouse: load a layer, open the attribute table, select features, run a tool from the Processing panel. Understand what a coordinate reference system is and why area cannot be calculated in degrees.

Read menu names and the program's short messages in English. The code, the commands and the button names in the book are in English, because that is how they look in the program itself and in the documentation, and it is easier to search for help by them.

You do not need to be able to write code – that is where we start.

## What you will need

A computer with macOS, Windows or Linux, and the internet: we take the data from open web services.

There is one program – QGIS version 4.4 or newer. It is free, and Python already sits inside it, so you do not need to install it separately. How to install QGIS on each of the three systems is covered at the beginning of the book, before the first line of code.

Later you will need two more free programs: a code editor, when we start writing the project documents, and git, when the script starts turning into a tool. We install those too at the moment they are needed, not in advance.

We ourselves work on macOS. Where something is done differently on Windows or Linux, this is said in the same place. If we did not carry out an action on another system ourselves but took it from the documentation, that is noted too.

The data in the book are Spanish: boundaries, lines, cadastre, roads. With them you can follow the whole route on any municipality in Spain. In another country you will need other sources of the same layers, while the tool itself does not depend on the country, because it receives the layers as input.

## How a lesson is built

Each lesson has one topic, worked through to the end, and everything it needs is said in the lesson itself – even if it has already come up before. The name of each command and its meaning are repeated every time the command appears. This is deliberate: code is not remembered the first time but the tenth.

The order of the sections is the same in every lesson, so that you can find your way around them easily. A lesson begins with where we left off – what is already on disk and which question is open – and with what we want to know and why the tool needs it. Then comes the explanation itself: which data we take, what we write, what each line means and what should come out after the run.

After the explanation come several short sections. "Did you know" has something curious on the topic of the lesson. "Programmer's secrets" has techniques that save time. "New terms" has all the new words of the lesson in one table. "If something goes wrong" has what most often breaks at exactly this point, and what to do about it. And "Your data" says what to substitute to do the same thing on your own municipality, and what you should get.

At the end there are three questions to think about and three exercises with code: one on the topic of the lesson and two on earlier topics, so that they are not forgotten. The answers are hidden behind a button. Last comes the list of sources, where for every number and fact it is said where it was taken from.

## How to learn so that it sticks

Type the code by hand rather than copying it. It is slower, but that is exactly why it works: the hands remember what the eyes skip. A typo is not a failure but part of the lesson – it is how you learn to read error messages.

Run each line and see what comes out, then change something in it and run it again: a different number, a different name. That is the quickest way to understand what each word does.

Answer the questions and exercises yourself first, even if your answer comes out incomplete, and only then open the button. Do not skip the exercises on earlier topics: they are the revision without which everything is forgotten within a week.

Do the same thing on your own data. Someone else's example is clear while you are looking at it, but your own makes you think, and that is usually when the real questions arise.

And it is not worth moving on until you have got what you were meant to get: the next step almost always rests on the previous one.

## Which files you can take

Everything is open, and you can use all of it.

In the book's repository, in the `code/` folder, there is a reference file for every lesson with code: `code/chNN/NN_MM_name.py`, where `NN` is the chapter number and `MM` is the lesson number. We ran each of these files in QGIS before publication, and the output shown in the lesson is the output of that very run. The files appear together with the lessons. They are there for comparison when your result does not agree with ours, but typing the code yourself is still more useful.

In the same repository, in the `data/` folder, are the data the lessons are built on, with a description of each file: where it comes from, under which conditions it may be used and how to read it. Here are the data that are not openly published, such as the 112 table: even if their source closes, the lessons built on them can still be repeated. The open layers (OpenStreetMap, BTN, cadastre) we download in the lessons themselves, from those who maintain them.

The tool has its own repository, `linereach`. It holds the same documents and settings that we write in our own tool folder as the book goes on: the specification, the assumptions, the data register with its licences, the rules for checking and the settings files, and, as the work goes on, the code itself. Like the reference files of the lessons, they are there to compare with; our own documents and settings we write ourselves.

The code of the lessons is released under the Apache 2.0 licence: you can use it, change it and include it in your own work, commercial work included. The code of the tool is under the GPL, version 2 or later, like QGIS itself: you can use and change it too, in commercial work as well, and a changed version that you distribute must stay under the same licence. The text and the figures are under CC BY 4.0: you can use and rework them too, only with credit to the author. The data have their own licences; they are recorded in the tool's data register, and they deserve the closest attention of all, especially if the result is published.

## If you find an error

The book is written as the work goes on, so there will be errors in it, and we very much want to know about them.

You can report an error in the book's repository by opening an issue. It helps us if you write four things: on which page and in which language; what exactly is wrong – a phrase, a number or a line of code; what it should be, if you know; and, if code does not run, the code itself, the full text of the error from the Python Console, your operating system and your QGIS version. The version is shown in the **About** window: **Help → About** on Windows and Linux, **QGIS → About QGIS** on macOS. The most exact way to name it is the answer of `Qgis.version()` in the Python Console.

We accept corrections through an issue, not through a pull request. The reason is simple: the pages in the three languages must stay the same. The Russian text is the original, and every correction is made in all three languages at once; if only one page is corrected, they drift apart.

You can write questions and ideas there too.

## Links

1. The book's repository and the reference files of the lessons: <https://github.com/ElviraGD-lab/field-to-code-pyqgis>
2. Report an error: <https://github.com/ElviraGD-lab/field-to-code-pyqgis/issues/new>
3. The LineReach tool repository: <https://github.com/ElviraGD-lab/linereach>
4. QGIS, download page: <https://qgis.org/download/> (accessed 27.12.2026).
5. Apache 2.0 licence: <https://www.apache.org/licenses/LICENSE-2.0> (accessed 27.12.2026).
6. CC BY 4.0 licence: <https://creativecommons.org/licenses/by/4.0/> (accessed 27.12.2026).
7. GPL licence, version 2 or later (GPL-2.0-or-later), the text on the SPDX page: <https://spdx.org/licenses/GPL-2.0-or-later.html> (accessed 15.12.2026).
8. QGIS User Guide, "QGIS GUI", the sections on the **Help** menu and on the **QGIS** menu of macOS: the **About** item. <https://docs.qgis.org/4.4/en/docs/user_manual/introduction/qgis_gui.html> (accessed 27.12.2026).
