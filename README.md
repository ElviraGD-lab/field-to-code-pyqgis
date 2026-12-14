# From Field to Code: PyQGIS from Scratch

The diary of one project: we build a real QGIS tool, from the first question to a working plugin, and learn Python and PyQGIS from scratch along the way.

Book 1 of the *From Field to Code* series. Written in Russian (the original), with Spanish and English versions.

> Status: work in progress (started November 2026). Lessons are published as the project moves forward.

- Read the book: https://elviragd-lab.github.io/field-to-code-pyqgis/
- The whole series: https://elviragd-lab.github.io

## What you build

**LineReach**, a QGIS tool (for QGIS 3.44 and 4.x) that answers one question for any municipality: which residential buildings stand close to overhead power lines, and how long fire crews take to reach them, by day and by night. It starts as a Processing algorithm and ends as a QGIS plugin. The worked example is Lena, in Asturias (Spain).

The tool has its own repository, with the specification, the assumptions, the data register and the checks: https://github.com/ElviraGD-lab/linereach

## What is in this repository

- `book/`: the pages of the book (MyST Markdown), in Spanish (`book/es/`), English (`book/en/`) and Russian (`book/ru/`).
- `code/`: a reference copy of the file written in each lesson, `code/chNN/NN_MM_name.py`.
- `data/`: the data the lessons use that are not openly published elsewhere, with a data passport (`data/README.md`).

## Found a mistake?

Please tell us through an issue. How to do it: [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licence

- Code: Apache License 2.0 (`LICENSE`)
- Text and figures: CC BY 4.0 (`LICENSE-docs`)

© 2026 Elvira Gayanova
