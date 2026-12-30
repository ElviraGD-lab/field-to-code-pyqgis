---
title: "From Field to Code: PyQGIS from Scratch"
site:
  hide_footer_links: true
---

**We're building a real tool for QGIS, and learning to write code along the way – from scratch.**

This is the diary of one project. We're field engineers: we know maps and QGIS, but we've never written code. We have a problem to solve: finding out which residential buildings stand close to overhead power lines, and how long it takes help to reach them. We didn't find a ready-made open tool for this, so we're building our own. It's called **LineReach**.

Step by step, we go the whole way: from the question 'what exactly do we want to calculate?' to a QGIS plugin that works for any municipality. We learn Python and PyQGIS only as far as this problem needs.

Whoever comes along with us gets two things at the end:

- a working tool, run on their own area;
- the ability to break a problem down into steps, find the right tool and check the result.

The book is being written now: new lessons appear as the project moves forward. The tool's code is open: <https://github.com/ElviraGD-lab/linereach>

## Contents

- [Prologue. Homes by the lines and the road to them](00-prologue.md)
- [Our study](linereach-study.md)
- [How to work with this book](how-to-work.md)
- [What we build and for whom](01-1-what-we-build.md)
- [How we count, and how we will know the calculation can be trusted](01-2-how-we-count.md)
- [Installing QGIS 4.4 and finding the Python inside it](02-1-install-qgis.md)
- [The workspace and the first file of code](02-2-project-folder.md)
- [The specification in a file](02-3-spec-in-a-file.md)
- [Assumptions and rules of checking](02-4-assumptions-and-checks.md)
- [The data register and licences](02-5-data-register.md)
- [Settings files](02-6-settings-files.md)
- [Calculating the regulation's margin with our own code](03-1-strip-from-the-norm.md)
- [In OpenStreetMap the voltage is written as text](03-2-voltage-as-text.md)
- [Which band a building falls into](03-3-which-band.md)
- [Not one building but a hundred](03-4-many-buildings.md)
- [How many buildings in each band](03-5-band-counts.md)
- [Our own function: one rule in one place](03-6-own-function.md)
- [Our own module: the core separate, the check separate](03-7-own-module.md)
- [Settings from a file: acceptance first, then calculation](03-8-settings-from-file.md)
- [The numbers of the prologue with our own code](03-9-prologue-numbers.md)
- [What QGIS objects are made of](03-10-qgis-objects.md)
- [The first layer from a web service: the municipalities of Asturias](04-1-first-web-layer.md)
- [Finding Lena among 78](04-2-find-lena.md)
- [The area of Lena: ours and the official one](04-3-lena-area.md)
- [A zone with a margin and the first result file](04-4-zones.md)
- [Code with a history: git](04-5-git.md)
- [The history on GitHub](04-6-github.md)
- [BTN lines](05-1-lines-btn.md)
- [OpenStreetMap lines](05-2-lines-osm.md)
- [The third map: IDEAS lines](05-3-lines-ideas.md)
- [Do two maps agree?](05-4-two-maps.md)
- [Fast counting: the spatial index](05-5-spatial-index.md)
- [Three maps, six directions](05-6-three-maps.md)
- [Voltage classes on two maps](05-7-voltage-classes.md)
- [Residential buildings from the cadastre](05-8-residential-buildings.md)
- [Parishes and the sums check](05-9-parishes.md)
- [Distance from the wall of a building to the line](06-1-distance.md)
- [Distance bands and the table by parish](06-2-bands-table.md)
- [Band colours on the map](06-3-band-colours.md)
- [The layout sheet, the map on it and the PDF](06-4-layout-pdf.md)
- [Legend, scale and source attributions](06-5-legend-scale-credits.md)
- [The orthophoto and the sample for checking the distances](06-6-check-sample.md)
- [The result of the distance check: completeness of the line maps](06-7-check-result.md)
- [The line completeness map and version 0.1](06-8-line-completeness.md)
- [The core without QGIS, and the first tests](07-1-core-tests.md)
- [The QGIS layer module: every function in its place](07-2-qgis-module.md)
- [A Processing algorithm: the calculation with one button](07-3-processing-algorithm.md)
- [The run report: what, on what data and with which settings](07-4-run-report.md)
- [One code for QGIS 3.44 and 4.4](07-5-two-qgis-versions.md)
- [Roads and fire stations](08-1-roads-fire-stations.md)
- [The road graph and the shortest time](08-2-road-graph.md)
- [From the road to the house, and a check of the time](08-3-building-times.md)
- [Urgency: the class of a house and the line sections](09-1-urgency-sections.md)
- [A grid of zones: not one individual house](10-1-grid-zones.md)
- [The tool becomes a plugin](10-2-plugin.md)
- [All the results in one run](10-3-all-results.md)
- [The tests run by themselves on GitHub](11-1-tests-on-github.md)
- [Can the tool be trusted](11-2-can-we-trust-the-tool.md)
- [Cabrales: the same tool in a new place](11-3-cabrales.md)
- [How far the number depends on the error of the map](11-4-position-error.md)
