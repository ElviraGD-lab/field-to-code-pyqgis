---
title: "The orthophoto and the sample for checking the distances"
---

## Where we left off

Every residential building in Lena has a distance to the nearest line and a band. The bands layer `buildings_bands` holds 4183 buildings with the fields `distance_m` (the distance from the wall to the axis of the nearest line in metres) and `band` (the band number from 1 to 5). The bands map is ready and saved as a PDF with a legend, a scale bar and source attributions.

All of this has been calculated from maps: the lines come from the BTN and OpenStreetMap maps, the buildings from the cadastre. But a map is not the ground. A line may have been drawn a few metres from the real one; a building may have been demolished or built after the survey. Does a house that for us stands closer than 10 metres to a line really stand that close?

Today we prepare the check that answers this question: we bring in an aerial image and, honestly and at random, choose the houses we will check on it by eye.

Files and layers of the lesson. Four names are new, and that is what we will call them for the rest of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace `linereach_lena` |
| layer `buildings_bands` | **bands layer** | the residential buildings of Lena with distance and band |
| layer `pnoa` | **orthophoto layer** | new: the PNOA orthophoto from the IGN map service; not downloaded to disk |
| `config/checks.csv` in the tool folder `linereach` | **checks file** | new: sample sizes, thresholds and the random seed for the checks |
| `scripts/06_06_check_sample.py` | **sample script** | new: chooses the houses to check and saves them |
| layer `check_sample` in the file `output/checks.gpkg` | **sample layer** | new: 100 houses to check, with two empty fields for what we see on the orthophoto |

## Where we are in the project

LineReach answers the question: which residential buildings stand close to overhead power lines, and how far away help is. The first version of the tool, 0.1, answers the first half: who lives near the lines. The distances are calculated, the table and the map are ready. One last thing remains, without which these numbers cannot be trusted: checking them against an independent source.

How exactly to check them we decided in advance, before the first calculation, and wrote it in the tool's check rules file `CHECKS.md`, and then in the registration of the LineReach study on OSF. The rule is this: a random sample of houses near the lines and far from them is checked by eye on the PNOA orthophoto; the check fails if the image clearly shows a house in a different band from the one the tool calculated. On 16 December the rule became measurable: 20 houses from each band, 100 in all, chosen at random with a recorded seed; the check fails if fewer than 90 of the 100 turn out to be in their band.

The check goes in three steps. Today, the orthophoto, the selection rule and the sample itself: 100 houses. Then the manual work: finding each of the 100 houses on the orthophoto and measuring the distance to the line. After that, the count: how many houses were confirmed, how precisely we know it, and the result of the check. After that, one last step remains for version 0.1: a map of where the three line maps disagree.

Why so strict, with a seed recorded in advance and a "blind" check? Because a check that is fitted to the result proves nothing. If we choose the houses ourselves, we will without meaning to take the ones where everything is clearly visible. If we know which band the tool calculated, we will without meaning to measure so that it matches. A random selection with a seed published before the draw, and a measurement with no hint, close both holes. For the LineReach study this is the first of the registered checks, and its result is a result of the study, whatever it turns out to be. Lena is the exploratory municipality, so the result of the check on Lena is exploratory too [6].

## Preparation: the project and the bands layer

We open the project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**) (the answers in this lesson are ours [7]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

The order of the names may differ. We need the bands layer `buildings_bands`. The computer must be connected to the internet: we will look at the orthophoto directly from the IGN map service.

```python
project = QgsProject.instance()
```

## What we want to know

How to choose 100 houses for the check so that the choice is random, repeatable and independent of us, and how to prepare them for a check by eye on the orthophoto without seeing the calculated distances.

The picture of the lesson:

```
config/checks.csv: buildings_per_band 20, seed 20261222   <- written and published BEFORE the draw
        |
buildings_bands: 4183 buildings, field band
        |  the localId of every band, sorted
        |  random.Random(seed).sample(ids, 20)   for band 1, 2, 3, 4, 5
        v
check_sample in output/checks.gpkg: 100 outlines, only localId
        + seen_distance_m (empty) + seen_note (empty)
        |
        |  by eye on the PNOA orthophoto, blind: no band, no distance in view
        v
100 distances measured on the orthophoto  ->  then: compared with the computed bands
```

The diagram reads from top to bottom. At the top is the checks file: it holds how many houses to take from each band and the random seed. The arrow to the left says the main thing: the seed is written down and published before the houses are chosen. Below is the bands layer: 4183 buildings, each with its band number. From each band we take the cadastral references of the buildings, sort them and choose 20 at random, for bands 1 to 5 in turn. The result is the sample layer: 100 building outlines, which keep only the cadastral reference and get two empty fields, for the distance and for a note. The sample layer has no distance and no band: the check is done blind. Then comes the manual work on the orthophoto, and at the bottom the 100 measured distances, which we will compare with the calculated ones later.

Step by step:

1. **The orthophoto.** A layer from the map service, and the date of the image.
2. **The random seed.** Why randomness that can be repeated is not a contradiction.
3. **The rule before the sample.** We write down the seed and the check rule and publish them.
4. **The sample.** 20 houses from each band, and a layer for the blind check.

The new skill of the lesson is bringing in a raster layer from a map service and drawing a random sample that can be repeated. The code belongs to the QGIS layer, and the sample itself to the rules of the study.

The check of the lesson: the sample has exactly 20 houses from each band, all different, and the same sample comes out again from the same seed.

## Data for this lesson

There is one new source: the PNOA orthophoto (Plan Nacional de Ortofotografía Aérea), aerial images of the whole of Spain corrected to fit the map, so that distances can be measured on them. IGN publishes it through the WMS map service `https://www.ign.es/wms-inspire/pnoa-ma`, layer `OI.OrthoimageCoverage` [1]. We download nothing: QGIS asks the service for an image of the place that is on screen at the moment. The licence is CC BY 4.0, and the attribution, as the service itself writes it:

```
CC BY 4.0 scne.es
```

The other data are the bands layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026) in EPSG:25830.

## Building block 1. The orthophoto

A raster layer, a layer made of an image rather than of points, lines and areas, is `QgsRasterLayer` in PyQGIS [3]. Like a vector layer, it gets three things: where to take the data from, the name of the layer and the provider, which knows how to read those data. For a WMS map service the provider is called `"wms"`, and the "where from" is a string with the request settings:

```python
uri = "crs=EPSG:25830&format=image/jpeg&layers=OI.OrthoimageCoverage&styles=&url=https://www.ign.es/wms-inspire/pnoa-ma"
```

| Part of the string | What it means |
|---|---|
| `crs=EPSG:25830` | which coordinate system to ask for the image in: ours, in metres |
| `format=image/jpeg` | which format: images in JPEG are lighter |
| `layers=OI.OrthoimageCoverage` | which layer of the service: the orthophoto |
| `styles=` | the style of the layer; empty means the default style |
| `url=https://www.ign.es/wms-inspire/pnoa-ma` | the address of the service |
| `&` | the separator between settings |

```python
ortho = QgsRasterLayer(uri, "pnoa", "wms")
```

```python
ortho.isValid(), ortho.crs().authid(), ortho.providerType()
```

```
(True, 'EPSG:25830', 'wms')
```

The layer opened, the coordinate system is ours, the provider is WMS. We add it to the project:

```python
project.addMapLayer(ortho)
```

```
<QgsRasterLayer: 'pnoa' (wms)>
```

The new layer appears at the top of the **Layers** panel and covers everything else. We drag `pnoa` with the mouse to the very bottom of the list of layers: the image must be the base layer.

The PNOA image is not a single flight but a mosaic of images from different years and of different resolutions [1]. Which image lies under Lena? The same service has a second layer, `OI.MosaicElement`: the boundaries of the pieces of the mosaic, with the date and resolution of each. We open it as a layer, but do not add it to the project:

```python
dates = QgsRasterLayer("crs=EPSG:25830&format=image/png&layers=OI.MosaicElement&styles=&url=https://www.ign.es/wms-inspire/pnoa-ma", "pnoa_dates", "wms")
```

```python
dates.isValid()
```

```
True
```

We ask this layer what lies at the centre of the municipality. The centre is the middle of the extent of the boundary layer, `extent().center()`:

```python
centre = project.mapLayersByName("boundary")[0].extent().center()
```

The provider's method `identify` answers with what the service knows about this point; `Qgis.RasterIdentifyFormat.Text` asks for the answer as plain text:

```python
answer = dates.dataProvider().identify(centre, Qgis.RasterIdentifyFormat.Text)
```

`answer.results()` is the dictionary of the answer: it has one entry for each layer of the service we asked about [3]. We asked about one, and its key is `0`. `print` shows the text under that key as it is, with its line breaks:

```python
print(answer.results()[0])
```

```
GetFeatureInfo results:

Layer 'OI.MosaicElement'
  Feature 29: 
    FECHA = '2023-09'
    RESOLUCION = '0.25'
```

At the centre of Lena the image is from September 2023 (`FECHA` is the date), with a resolution of 0.25 metres (`RESOLUCION`): one pixel of the image is a square of 25 by 25 centimetres on the ground. That is enough to see the line supports and their shadows. We also note something else: the image is from 2023, and the cadastre from 2026. A house built after the image was taken will not be found on it, and that will have to be recorded too.

**In short:** a raster layer from a map service is `QgsRasterLayer(request string, name, "wms")`; the date and resolution of the image at a point come from the layer `OI.MosaicElement` of the same service through `identify`.

## Building block 2. The random seed

We will choose the houses at random. Random numbers in Python come from the module `random` [4]. We bring it in:

```python
import random
```

A random number generator in a computer is a formula: each next number is obtained from the one before. The number the formula starts from is called the **seed**. We create a generator with the seed `20261222` and ask it for two random numbers from 0 to 1:

```python
rng = random.Random(20261222)
```

```python
rng.random(), rng.random()
```

```
(0.49389909891675343, 0.18969927050933622)
```

We create the generator again with the same seed:

```python
rng = random.Random(20261222)
```

```python
rng.random(), rng.random()
```

```
(0.49389909891675343, 0.18969927050933622)
```

The same two numbers. And with another seed, different ones:

```python
rng = random.Random(20261223)
```

```python
rng.random(), rng.random()
```

```
(0.6676783304610716, 0.5077166010769291)
```

That is why "random" and "repeatable" do not contradict each other. The numbers the generator produces behave as random: we cannot predict them, and they do not depend on which houses we like. But anyone who knows the seed gets the same sequence and can check that the sample was not picked by hand.

There is one reservation. Python promises the same result only for the `random()` numbers themselves; other functions of the module, including choosing from a list, may change in a new version of Python [4]. So together with the seed we record the version of Python:

```python
import sys
```

```python
sys.version.split()[0]
```

```
'3.12.11'
```

Python 3.12 is the one inside QGIS 4.4. `sys.version` is the full version string, `split()` cuts it at the spaces, and `[0]` takes the first word, the number.

The seed we take is `20261222`, the date on which the sample is drawn. This is no trick: any number will do, as long as it is written down and published before the draw. The date is simply convenient: it shows when the sample was drawn.

**In short:** `random.Random(seed)` is a random number generator; with the same seed it gives the same sequence, so the sample can be repeated and checked.

## Building block 3. The rule before the sample

The seed, and how we will judge each house, must be written down and published **before** the houses are chosen. Otherwise nobody can be sure that we did not try several seeds and keep the one that gave convenient houses.

The sample sizes and the failure thresholds have been written in the tool's check rules `CHECKS.md` since 16 December 2026, before a single building was processed for the study [2]. The numbers themselves the rules keep in a settings file. We create it in our tool folder and add the seed to it. We open the tool folder `linereach` in VS Code, create the file `checks.csv` in the folder `config` (**File → New File**, then **File → Save As…**, name `checks.csv`) and type nine lines into it, the header line and eight settings, exactly like this; there are no spaces after the commas that separate the fields:

```
check,parameter,value,unit,reason
distances,buildings_per_band,20,buildings,our choice: 100 buildings in all give the share in the right band to about 6 percentage points either way (95 %) when the share is near 90 %
distances,min_correct,90,buildings out of 100,our choice: at most one building in ten in another band
dwellings,max_difference,10,percent,our choice: the cadastre and the census count dwellings differently; a larger difference must be explained
travel_time,pairs,30,station-building pairs,our choice
travel_time,max_ratio,10,times,the rule names a time of a different order of magnitude
robustness,top_sections,20,line sections,our choice
robustness,min_kept,10,line sections,our choice: at least half of the top sections stay
distances,seed,20261222,number,our choice: the date on which the sample is drawn; recorded and published before the draw
```

This is the **checks file**. Each line is one setting of one check: which check (`check`), which setting (`parameter`), the value (`value`), the units (`unit`) and why (`reason`). The last line is new: the seed.

We check that the console reads the file as we expect. We build the path to the file from the project folder, as in the table script:

```python
checks_file = Path(project.homePath()).parent / "linereach" / "config" / "checks.csv"
```

```python
import csv
```

We open the file with `with`, which closes it itself when the block ends. From the lines of the file we keep those of the distance check. This is one console entry of two lines; after the last line we press **Enter** once more, on the empty line:

```python
with open(checks_file, newline="", encoding="utf-8") as f:
    rows = [row for row in csv.DictReader(f) if row["check"] == "distances"]
```

```python
[(row["parameter"], row["value"]) for row in rows]
```

```
[('buildings_per_band', '20'), ('min_correct', '90'), ('seed', '20261222')]
```

The three settings of the distance check: 20 houses per band, a threshold of 90, the seed.

Now the rules. First the entry on sample sizes and thresholds, the one of 16 December. We open the check rules file `CHECKS.md` of the tool folder and, in the section `## Changes to these rules`, in place of the line `None yet.` we write:

```
- **16 December 2026.** Sample sizes and failure thresholds are fixed, as section 9 of the registered analysis plan requires ("sample sizes are fixed in the tool's settings before the confirmatory runs"). The values are in `config/checks.csv`, each with its reason; they are our choice. Distances: 20 residential buildings per distance band, drawn at random with a recorded seed, 100 in all; failure if fewer than 90 of them lie in the computed band on the orthophoto. Dwellings: failure if the cadastre total of the municipality differs from the INE 2021 census count by more than 10 % and the difference is not explained. Travel time: 30 station-building pairs drawn at random; failure if any pair differs from openrouteservice by a factor of more than 10 (an order of magnitude). Robustness: failure if fewer than 10 of the 20 top-priority line sections stay among the top 20. The wording of the rules above does not change; these numbers make them measurable.
```

The entry holds all four checks with their numbers. Distances: 20 residential buildings from each band, 100 in all; the check fails if fewer than 90 of them are in the calculated band. Dwellings: it fails if the cadastre differs from the INE census of 2021 by more than 10% and the difference is not explained. Travel time: 30 station–building pairs; it fails if any pair differs from openrouteservice by a factor of more than 10. Robustness: it fails if fewer than 10 of the 20 top-priority line sections stay among the top 20. These are the same numbers as in the checks file. The dates in the entries are ours; anyone repeating the work on their own data puts the day of writing.

Now the rule for judging each house. At the end of the same section we add:

```
- **22 December 2026.** Distances: how the sample is drawn and how each building is judged, fixed and published before the draw. The seed is recorded in `config/checks.csv` (20261222). For each distance band, the identifiers (`localId`) of its residential buildings are sorted, and 20 are drawn with `random.Random(seed).sample` in Python 3.12 (the Python of QGIS 4.4), band 1 first and band 5 last, from one generator. Each building is judged on the PNOA orthophoto without its computed distance or band in view. The distance from the building to the nearest overhead line seen on the orthophoto (pylons, poles or conductors) is measured and recorded in metres; where it is clear that no line runs within 100 m, 100 m is recorded; where a line cannot be seen clearly enough to measure, nothing is recorded and the reason is noted. A building is confirmed when its measured distance falls in its computed band; a building with no measurement is not confirmed. The failure threshold does not change: fewer than 90 of 100 confirmed. The first draw is made on Lena, the exploratory municipality, and its result is reported as exploratory.
```

We go through what we have written. From each band we sort the cadastral references of the buildings and choose 20 with one generator and our seed, starting with band 1. We look at each house on the orthophoto without seeing the calculated distance and band. We measure the distance from the house to the nearest line visible in the image, by its supports or conductors, and record it in metres. If it is clear that there is no line closer than 100 metres, we record 100. If a line cannot be made out well enough to measure, we record nothing and note the reason. A house is confirmed if the measured distance falls in the calculated band; a house without a measurement is not confirmed. The threshold is unchanged: fewer than 90 confirmed out of 100 is a failure.

The last rule is strict, and deliberately not in our favour. A house whose line cannot be seen we could simply drop from the count, and the share of confirmed houses would go up. But then we would be deciding ourselves which houses count: exactly what a random sample protects against.

And we record it in the data register `docs/DATA.md`, in the table `## Downloads`, in place of the line `| D5 | not yet | | | |`:

```
| D5 | IGN map service (WMS) `https://www.ign.es/wms-inspire/pnoa-ma`, layer `OI.OrthoimageCoverage`; the flight date and resolution of each part are given by the layer `OI.MosaicElement` of the same service | PNOA máxima actualidad: at the centre of Lena, flight of 2023-09, 0.25 m | 2026-12-22 | viewed through the service, not downloaded; EPSG:25830; attribution `CC BY 4.0 scne.es`, as the service states (`AccessConstraints`) |
```

We save all three files (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux). Now the main thing: publishing them before the draw. We make a commit and push it to GitHub, with commands we already know:

```
git add config/checks.csv CHECKS.md docs/DATA.md
git commit -m "Checks: sample sizes and thresholds; distance check: the seed and how each building is judged, before the draw; data register: the PNOA orthophoto"
git push
```

The date of the commit on GitHub is the evidence that the seed and the rule existed before the sample. Only after this do we move on to the next building block.

**In short:** we write the seed and the judging rule in the checks file and in `CHECKS.md` and publish them with a commit before we choose the houses.

## Building block 4. The sample

We take the bands layer and group the cadastral references of the buildings by band. The dictionary `ids`: the key is the band number, the value is the list of building references. `setdefault(band, [])` answers with the list of that band, and if there is none yet, first puts an empty list into the dictionary. The loop is the third console entry, of two lines; after the last line we press **Enter** once more, on the empty line:

```python
buildings = project.mapLayersByName("buildings_bands")[0]
```

```python
ids = {}
```

```python
for building in buildings.getFeatures():
    ids.setdefault(building["band"], []).append(building["localId"])
```

```python
sorted(ids), [len(ids[band]) for band in sorted(ids)]
```

```
([1, 2, 3, 4, 5], [53, 175, 395, 950, 2610])
```

Five bands, with 53, 175, 395, 950 and 2610 buildings: the same numbers as in the table of bands.

We sort each list. Why: the order in which QGIS returns the buildings is not promised and may depend on the file. The generator chooses "the fifth, the twelfth, …" by position in the list, so the list must be in the same order for everyone who repeats the sample. Sorting by reference gives such an order.

```python
for band in ids:
    ids[band].sort()
```

Now the choice. `rng.sample(list, 20)` chooses 20 different elements from a list at random. One generator with our seed, the bands in turn from 1 to 5, as written in the rule:

```python
rng = random.Random(20261222)
```

```python
chosen = []
```

```python
for band in sorted(ids):
    chosen += rng.sample(ids[band], 20)
```

`chosen += …` adds the 20 chosen references to the end of the list `chosen`. How many references came out, and are they all different? A `set` keeps each element once:

```python
len(chosen), len(set(chosen))
```

```
(100, 100)
```

100 references, all different. We do not print the references themselves: they are the cadastral references of individual houses.

Now we take these 100 buildings from the bands layer. We know how to extract features by a condition: `native:extractbyexpression`. The condition in the QGIS expression language is `"localId" IN ('…', '…', …)`: the building reference is in the list. We build such a condition as a string: the references in single quotes, separated by commas.

```python
expression = '"localId" IN (' + ", ".join("'" + local_id + "'" for local_id in chosen) + ")"
```

```python
len(expression)
```

```
1813
```

A string of 1813 characters: a hundred references in quotes. We extract:

```python
sample = processing.run("native:extractbyexpression", {"INPUT": buildings, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.featureCount(), sample.fields().names()
```

```
(100, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

100 buildings, and they have all the fields of the bands layer, including `distance_m` and `band`. These have to go: the check is blind. The algorithm `native:retainfields` keeps only the listed fields [2]:

```python
sample = processing.run("native:retainfields", {"INPUT": sample, "FIELDS": ["localId"], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.fields().names()
```

```
['localId']
```

Only the cadastral reference is left: through it we will later join what was measured to what was calculated. We add two empty fields: `seen_distance_m`, the distance measured on the orthophoto, a number with one decimal place, and `seen_note`, the outcome of the check, as text. Empty fields are made by the field calculator we know, with the expression `NULL`, "nothing"; `FIELD_TYPE` 0 is a decimal number, 2 is text:

```python
sample = processing.run("native:fieldcalculator", {"INPUT": sample, "FIELD_NAME": "seen_distance_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 10, "FIELD_PRECISION": 1, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample = processing.run("native:fieldcalculator", {"INPUT": sample, "FIELD_NAME": "seen_note", "FIELD_TYPE": 2, "FIELD_LENGTH": 200, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.featureCount(), sample.fields().names()
```

```
(100, ['localId', 'seen_distance_m', 'seen_note'])
```

100 buildings, each with its reference and two empty fields. This layer is still temporary, in memory. The script will save it, once.

**In short:** we sort the building references of each band and choose with `rng.sample(list, 20)` from one generator with the recorded seed; `native:extractbyexpression` takes these buildings, `native:retainfields` removes the distance and the band, and the field calculator adds empty fields for the check.

## Into the script file

We gather everything into the sample script. What is new in it compared with the console:

- **The seed and the number of houses come from the checks file**, rather than being typed into the script: what was published and what was used for the choice are one and the same.
- **The sample is drawn once.** If the file `output/checks.gpkg` already exists, the script stops: running it again must neither choose other houses nor wipe what we have already measured.
- **Input check:** every band has at least as many houses as need to be chosen.
- **Result check:** exactly 20 × 5 houses, and the only fields are the reference and the two empty ones.
- **The sample layer** is saved to the file `output/checks.gpkg`, added to the project and drawn as a red outline with no fill: the image shows through it. **The orthophoto layer** is added if it is not in the project yet.

We open a new file in the console editor (**New Editor**), type the text and save it in `scripts` in the workspace under the name `06_06_check_sample.py`. This is the **sample script**; that is what we will call it for the rest of the book.

```python
# The sample for the distance check: residential buildings drawn at random, the same number
# from every distance band, with the seed recorded in the checks file before the draw.
# Saved to output/checks.gpkg as the layer check_sample, with two empty fields to fill in by eye
# on the PNOA orthophoto. The sample is drawn once: if output/checks.gpkg exists, the script stops.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layer
# buildings_bands in the project.
# Orthophoto: PNOA máxima actualidad, IGN, WMS service pnoa-ma, CC BY 4.0 scne.es

import csv
import random
from pathlib import Path

import processing
from qgis.core import QgsFillSymbol, QgsProject, QgsRasterLayer, QgsVectorLayer

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres
ortho_uri = ("crs=EPSG:25830&format=image/jpeg&layers=OI.OrthoimageCoverage&styles="
             "&url=https://www.ign.es/wms-inspire/pnoa-ma")

project = QgsProject.instance()
project_folder = Path(project.homePath())
checks_file = project_folder.parent / "linereach" / "config" / "checks.csv"
sample_file = project_folder / "output" / "checks.gpkg"

settings = {}
with open(checks_file, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["check"] == "distances":
            settings[row["parameter"]] = int(row["value"])
per_band = settings["buildings_per_band"]
seed = settings["seed"]

# Check the input
if sample_file.exists():
    raise ValueError(f"{sample_file.name} exists: the sample is drawn once and is not drawn again")
found = project.mapLayersByName("buildings_bands")
if not found:
    raise ValueError("the project has no layer buildings_bands")
buildings = found[0]
if buildings.crs().authid() != target_crs:
    raise ValueError(f"buildings_bands is in {buildings.crs().authid()}, expected {target_crs}")
ids = {}
for building in buildings.getFeatures():
    ids.setdefault(building["band"], []).append(building["localId"])
for band in ids:
    ids[band].sort()                     # a fixed order, so that the seed always gives the same draw
    if len(ids[band]) < per_band:
        raise ValueError(f"band {band} has {len(ids[band])} buildings, fewer than {per_band}")
print(f"seed {seed}, {per_band} buildings from each of the bands {sorted(ids)}")

# Calculate
rng = random.Random(seed)
chosen = []
for band in sorted(ids):
    chosen += rng.sample(ids[band], per_band)
expression = '"localId" IN (' + ", ".join("'" + local_id + "'" for local_id in chosen) + ")"
sample = processing.run("native:extractbyexpression", {
    "INPUT": buildings, "EXPRESSION": expression, "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:retainfields", {
    "INPUT": sample, "FIELDS": ["localId"],  # no distance and no band: the check is done blind
    "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_distance_m", "FIELD_TYPE": 0,   # decimal
    "FIELD_LENGTH": 10, "FIELD_PRECISION": 1, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_note", "FIELD_TYPE": 2,         # text
    "FIELD_LENGTH": 200, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample.setName("check_sample")

# Check the result
if sample.featureCount() != per_band * len(ids):
    raise ValueError(f"{sample.featureCount()} buildings in the sample, expected {per_band * len(ids)}")
if sample.fields().names() != ["localId", "seen_distance_m", "seen_note"]:
    raise ValueError(f"unexpected fields: {sample.fields().names()}")
print(f"check_sample: {sample.featureCount()} buildings, fields {sample.fields().names()}")

# Save
processing.run("native:package", {"LAYERS": [sample], "OUTPUT": str(sample_file), "OVERWRITE": False})
print(f"saved: {sample_file.name}, layer check_sample")

saved = QgsVectorLayer(f"{sample_file}|layername=check_sample", "check_sample", "ogr")
if not saved.isValid():
    raise ValueError(f"the layer check_sample did not open from {sample_file.name}")
saved.renderer().setSymbol(QgsFillSymbol.createSimple({
    "style": "no", "outline_color": "#e31a1c", "outline_width": "0.6",
}))
project.addMapLayer(saved)
print(f"added to the project: check_sample, {saved.featureCount()} buildings")
if project.mapLayersByName("pnoa"):
    print("the layer pnoa is already in the project")
else:
    ortho = QgsRasterLayer(ortho_uri, "pnoa", "wms")
    if not ortho.isValid():
        raise ValueError("the PNOA orthophoto did not open: check the internet connection")
    project.addMapLayer(ortho)
    print("added to the project: pnoa")
```

Lines that were not in the console:

| Line | What it does |
|---|---|
| `settings[row["parameter"]] = int(row["value"])` | gathers the settings of the distance check into a dictionary; `int` makes a whole number from the text |
| `if sample_file.exists():` | the sample file already exists, so the sample has been drawn, and we do not draw it again |
| `ids[band].sort()` inside the checking loop | we sort and at once check that the band has enough houses |
| `"OVERWRITE": False` | add the layer to the file without wiping anything; the file is new, so it will hold one layer |
| `QgsFillSymbol.createSimple({"style": "no", ...})` | a red outline with no fill: the image shows through the building |

## Running it

Before running it, we keep the choice made in the console under a name of its own. A script run with **Run Script** leaves its names in the console, and after the run `chosen` will be the script's list. `list(chosen)` makes a copy of the list:

```python
chosen_console = list(chosen)
```

We save the sample script and press **Run Script**:

```
seed 20261222, 20 buildings from each of the bands [1, 2, 3, 4, 5]
check_sample: 100 buildings, fields ['localId', 'seen_distance_m', 'seen_note']
saved: checks.gpkg, layer check_sample
added to the project: check_sample, 100 buildings
the layer pnoa is already in the project
```

We added the orthophoto layer in the console, so the script did not add it again. We run the script a second time, on purpose:

```
Traceback (most recent call last):
  ...
ValueError: checks.gpkg exists: the sample is drawn once and is not drawn again
```

That is how it is meant to be: the sample has already been drawn, and the script leaves it alone. We save the project (**Project → Save**).

## Checking the result a second way

**20 from each band.** The sample layer has no band: we removed it. We find the bands without looking at individual houses: we put the bands of all the buildings into a dictionary by reference and count how many buildings of the sample are in each band. `Counter` from the module `collections` counts how many times each value occurs:

```python
saved = QgsProject.instance().mapLayersByName("check_sample")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(100, ['fid', 'localId', 'seen_distance_m', 'seen_note'])
```

In the file the layer has gained a service field `fid`, the record number, which GeoPackage adds.

```python
band_of = {b["localId"]: b["band"] for b in buildings.getFeatures()}
```

```python
from collections import Counter
```

```python
sorted(Counter(band_of[f["localId"]] for f in saved.getFeatures()).items())
```

```
[(1, 20), (2, 20), (3, 20), (4, 20), (5, 20)]
```

20 buildings from each band. We saw only the totals by band, not the band of each house: the check stays blind.

**The same sample again.** In the console we chose with the same steps and the same seed, and that choice is in `chosen_console`. Do the houses in the saved layer match those chosen in the console?

```python
set(f["localId"] for f in saved.getFeatures()) == set(chosen_console)
```

```
True
```

They match: the seed gives the same sample.

**The fields are empty.** The value of an empty field in Python is `None`:

```python
[f["seen_distance_m"] for f in saved.getFeatures()][:3]
```

```
[None, None, None]
```

```python
len([f for f in saved.getFeatures() if f["seen_distance_m"] is None])
```

```
100
```

All 100 are waiting to be measured.

## Preparing the table for the check

By hand we type only one thing into the table: a number, the measured distance. Everything else is chosen from a ready-made list. Free text comes out different for each house: "trees", "line hidden by trees", "hidden, trees?". It cannot be counted afterwards, and it is easy to get wrong. Five ready-made outcomes are five criteria, the same for all 100 houses, and later we can count how many houses fell under each.

| What we choose in the list | What is written to the field `seen_note` | What we write in `seen_distance_m` |
|---|---|---|
| measured: a line is seen and the distance is measured | `measured` | the measured distance in metres |
| no line: clearly no line within 100 m (write 100) | `no_line_100m` | `100` |
| not measured: the line is hidden by trees | `hidden_trees` | nothing |
| not measured: shadow, blur or image quality | `image_quality` | nothing |
| not measured: the building is not on the orthophoto | `no_building` | nothing |

The first two outcomes give a distance, and from it the house is confirmed or not. The last three are a house without a measurement, which by the rule is not confirmed; the outcome says why.

**A list in the field.** Every field of a layer has a **field widget**: how the field is shown and edited in the attribute table and in the feature form. In the QGIS window it is the tab **Layer Properties → Attributes Form**. At the moment `seen_note` has the widget "text field". We need the **Value Map** widget, a drop-down list: it shows a clear line, and a short value is written to the field. We take the sample layer and the number of the field `seen_note`:

```python
layer = QgsProject.instance().mapLayersByName("check_sample")[0]
```

```python
note = layer.fields().indexOf("seen_note")
```

```python
note
```

```
3
```

The field `seen_note` is the fourth: `fid`, `localId`, `seen_distance_m`, `seen_note`, counting from zero. The list of outcomes is a list of dictionaries, one per line of the drop-down: the key is what we see, the value is what is written. The order of the dictionaries is the order of the lines in the list:

```python
choices = [
    {"measured: a line is seen and the distance is measured": "measured"},
    {"no line: clearly no line within 100 m (write 100)": "no_line_100m"},
    {"not measured: the line is hidden by trees": "hidden_trees"},
    {"not measured: shadow, blur or image quality": "image_quality"},
    {"not measured: the building is not on the orthophoto": "no_building"},
]
```

The widget setting is described by `QgsEditorWidgetSetup(type, config)`; Value Map has one setting, `"map"`, our list. `setEditorWidgetSetup(field number, setup)` sets it on the field:

```python
layer.setEditorWidgetSetup(note, QgsEditorWidgetSetup("ValueMap", {"map": choices}))
```

We check what widget the field has now and what values it writes:

```python
layer.editorWidgetSetup(note).type()
```

```
'ValueMap'
```

```python
[list(choice.values())[0] for choice in layer.editorWidgetSetup(note).config()["map"]]
```

```
['measured', 'no_line_100m', 'hidden_trees', 'image_quality', 'no_building']
```

`config()["map"]` is our list of dictionaries; `choice.values()` is the values of a dictionary, and `list(...)[0]` the first and only one of them.

**The selected house in a striking colour.** When we click a row in the table, the house is selected on the map. By default QGIS fills a selected feature with the yellow selection colour, and the fill covers the roof and everything around it. We draw the selection with our own symbol instead: a thick cyan outline with no fill. The house shows through it, and it cannot be mixed up with its neighbour. How a layer draws selected features is kept in its **selection properties**, `selectionProperties()`:

```python
selection = layer.selectionProperties()
```

The mode `CustomSymbol` means drawing the selection with our own symbol:

```python
selection.setSelectionRenderingMode(Qgis.SelectionRenderingMode.CustomSymbol)
```

```python
selection.setSelectionSymbol(QgsFillSymbol.createSimple({"style": "no", "outline_color": "#00ffff", "outline_width": "1.2"}))
```

We check the colour. A symbol is made of symbol layers; ours has one, `symbolLayer(0)`, and `strokeColor()` gives the colour of its outline:

```python
selection.selectionSymbol().symbolLayer(0).strokeColor().name()
```

```
'#00ffff'
```

`#00ffff` is cyan: it stands out on the green and grey image and does not look like the red outline of the other houses in the sample. The widget and the selection symbol are settings of the layer in the project, not in the sample file, so we save the project (**Project → Save**).

**How many rows are not ready yet.** The rule "outcome and distance agree" can be written as a QGIS expression. A row is ready if it has `measured` and a distance greater than zero, or `no_line_100m` and a distance of 100, or one of the three outcomes without a measurement and an empty distance:

```python
not_ready = "NOT coalesce((\"seen_note\" = 'measured' AND \"seen_distance_m\" > 0) OR (\"seen_note\" = 'no_line_100m' AND \"seen_distance_m\" = 100) OR (\"seen_note\" IN ('hidden_trees', 'image_quality', 'no_building') AND \"seen_distance_m\" IS NULL), false)"
```

`NOT` turns the condition round: we select the rows that are **not** ready. `coalesce(…, false)` is needed because of the empty fields: in QGIS a comparison with an empty value gives not "no" but "empty", and without `coalesce` the empty rows would fall into neither the ready nor the not-ready ones. `coalesce` replaces "empty" with `false`. We select the rows that are not ready and count them:

```python
layer.selectByExpression(not_ready)
```

```python
layer.selectedFeatureCount()
```

```
100
```

None of the 100 is ready yet. We will repeat these two console entries at the end of the check: there the answer should be 0. If it is not 0, in the attribute table at the bottom left we choose **Show Selected Features**, and only the rows that need fixing remain. We clear the selection before starting work: **Edit → Select → Deselect Features from All Layers**.

## How to check one house

This is work by hand, on the orthophoto, house by house. The first houses go slowly: the eye does not yet know what to look for. Then it gets used to it, and a house takes one or two minutes.

**Which lines we look for.** On an image with a 25 cm pixel the conductors are almost invisible. A line is recognised by its supports.

- **Metal towers** are lattice structures. From above, they are a light square or rectangle a few metres across, with a lacy shadow beside it. The shadow is long, and the tower is easier to see by its shadow than by itself. The towers stand in a straight line at equal intervals, and in a forest an even clearing runs under the line.
- **The shadow of a tower or pole** starts at its base and falls to one side, the same side as the shadows of the houses. At the end of the shadow a crossarm can often be seen, a letter "T": the conductors hang from it. The tower itself stands where the shadow **starts**.
- **Wooden and concrete poles inside villages** cannot be told apart from a lamp post on the image. So we do not mark such lines: what we cannot recognise with confidence, we do not record.

```{figure} ../images/ch06-06-pylon.png
:alt: A metal tower of a line on the PNOA orthophoto at high zoom: a light lattice structure with a wide crossarm among trees; there are no houses in the image. Ortofoto PNOA CC BY 4.0 scne.es
:width: 80%

A metal tower of a line on the PNOA orthophoto at high zoom: a light lattice structure with a wide crossarm among trees; there are no houses in the image. Ortofoto PNOA CC BY 4.0 scne.es.
```

So we mark only lines of several conductors on metal towers. The line runs in a straight line between the **bases** of two neighbouring towers. One tower does not prove a line: at least two in a row are needed.

**We prepare the map.**

1. In the **Layers** panel we untick **all** the layers except the sample layer `check_sample` and the orthophoto layer. We switch off the layers with bands and distances, and the three lines layers too. We first find and mark the line on the image, and only then, if we want, look at whether it is on the maps. Otherwise the map would hint where to look, and the check would stop being independent.
2. Right-click `check_sample` → **Open Attribute Table**. A table of 100 rows opens.
3. In the table we press the pencil button **Toggle Editing Mode**: now the fields can be filled in.
4. We switch on the measuring tool: **View → Measure → Measure Line** (**Cmd+Shift+M** on macOS, **Ctrl+Shift+M** on Windows and Linux). In its window, at the bottom, we set the units to **meters** and choose **Cartesian**: this way the tool measures on the plane of the map, as our script calculates. We do not close the window but move it to a corner.

**For each row of the table.**

1. We click the row number on the left: the house gets a cyan outline.
2. We press **Cmd+J** on macOS (**Ctrl+J** on Windows and Linux): the map moves to the house.
3. In the status bar at the bottom of the QGIS window, in the **Scale** field, we type `2000` and press **Enter**. Now about 150 m can be seen in every direction from the house. To make out a tower, we set `1000` or `500`.
4. We look for the line on metal towers nearest to the house. If there is certainly none closer than 100 m, we go to step 6.
5. We measure. In the measuring window we press **New**. One left click on the wall of the cyan house nearest to the line. A second left click on the straight line between the bases of two towers, at the point nearest to the house; if the tower itself is nearest, on its base. A right click, without moving the mouse, ends the measurement. The **Segments** column should have one row; we read the **Total**.
6. We record: in the field `seen_note` we choose the outcome from the list, with a double click on the cell. If `measured`, we type the distance in `seen_distance_m` with one decimal place and a decimal point: `23.5`. If `no_line_100m`, we type `100`. For the other three outcomes we leave the distance empty.
7. Every ten houses we save: the **Save Edits** button in the table.

When in doubt, we do not guess. Something that looks like a tower, but where it is not clear whether it is a line, gets the outcome `image_quality` with no distance. A guessed number is worse than an empty one: an empty one honestly says "cannot be seen", and we will count such houses later.

When all 100 rows are filled in, we press **Save Edits** once more and switch editing off with the **Toggle Editing Mode** button. We repeat in the console the two entries from the section "Preparing the table for the check": `layer.selectByExpression(not_ready)` and `layer.selectedFeatureCount()`. The answer should be 0. If it is not 0, we leave only the selected rows in the table (**Show Selected Features**) and fix them. We save the project.

Two things must not be done. The layers with bands and distances must not be switched on until the check is finished: then the check would stop being blind. And a measurement already recorded must not be changed after seeing the calculated distance: if we made a mistake, we correct it only before the count.

**What we changed on the way, and wrote down.** The rule in `CHECKS.md` speaks of the nearest line of any type. In practice we marked only lines on metal towers: poles in villages cannot be recognised on the image. So we measured not quite what we promised. This happens in real work, and there is only one way out: write down what was actually done, with the date and the reason. We open `CHECKS.md` of the tool folder and, at the end of the section `## Changes to these rules`, we add:

```
- **23 December 2026.** Distances: how the check was carried out (22 and 23 December 2026, after the draw). The outcome for each building was recorded as one of five values chosen from a list in the sample layer, fixed before the first building was measured: `measured` (a line is seen on the orthophoto and the distance is measured), `no_line_100m` (no line within 100 m; 100 m is recorded), `hidden_trees`, `image_quality` and `no_building` (no distance is recorded). The check was made blind: every other layer, the line maps included, was switched off, and each line was first recorded on the orthophoto and only afterwards compared with the maps. Only lines with several conductors on metal pylons were recorded. Lines on wooden poles inside villages and towns were not, because on the orthophoto such a pole cannot be told from a street lamp. This narrows the rule of the entry of 22 December 2026, which names the nearest overhead line of any kind. How the measured distances are compared with the computed bands is fixed in a separate dated entry before the two are joined.
```

The entry says three things. The five outcomes of the list, fixed before the first measurement. The blind check: every other layer, the line maps included, was switched off, and we first marked each line on the image and only afterwards compared it with the maps. And the deviation itself: only lines of several conductors on metal towers were marked, which is narrower than the rule of 22 December. The last sentence is a promise: which calculated distance our measurements are to be compared with, we will write down in a separate dated entry, before we join what was measured to what was calculated. We save the file and record the change in the history:

```
git add CHECKS.md
git commit -m "Distance check carried out: five fixed outcomes, blind, lines on metal pylons only"
git push
```

We recorded the same deviation in the study's registration log, `docs/OSF-LOG.md`: we keep it for the registered LineReach study, and it is in the LineReach repository [8]. Anyone repeating the work on their own data without a registered study does not need to keep one.

## Did you know

The generator in the module `random` is called the Mersenne Twister. It was described in 1998 by Makoto Matsumoto and Takuji Nishimura [5]. The sequence it produces repeats only after 2^19937 − 1 numbers [4], a number of six thousand digits. The number is so large that no computer will reach a repeat in the whole lifetime of the Universe. The name comes from Mersenne numbers: that is what numbers of the form 2^n − 1 are called, and 2^19937 − 1 is one of them, and a prime as well [5].

For us something else matters more. This generator is good for simulation and sampling, but the Python documentation forbids using it for passwords and ciphers [4]: there unpredictability is needed. In our task it is the other way round: anyone who knows the seed must be able to repeat the sample, and repeatability is exactly what is needed.

## Programmer's secrets

**First order, then randomness.** A random choice from a list takes elements by their position in the list. If the order of the list is not fixed, the same seed on another computer gives other houses. So `sort()` before `sample()`.

**What is done once is protected.** A script that can be run again will one day be run again. For a sample that is dangerous: a new sample, or wiped measurements. So the sample script checks that the file does not exist yet, and otherwise stops.

**A blind check means fields that are not there.** The most reliable way not to peek at the calculated band is not to have it in the layer. We can join what was measured to what was calculated later, by cadastral reference.

**A choice instead of text.** Where the answer is one of a few options, it belongs in a list, not in free text. A list allows no typos, keeps the same criteria for every feature and can be counted afterwards with one line of code.

**The rule is published, not the houses.** The seed and the rule are in the public repository. The cadastral references of the chosen houses are not published: they can be used to find individual houses. Anyone who wants to check the sample repeats it from the seed on the same data.

## New terms

| Term | What it means |
|---|---|
| orthophoto | an aerial image corrected to fit the map: distances can be measured on it |
| raster layer, `QgsRasterLayer(string, name, provider)` | a layer made of an image; for a map service the provider is `"wms"` |
| map service (WMS) | a service that returns an image of a given place on request |
| `identify(point, format)` | ask the provider what it knows about this point |
| seed | the number from which a random number generator starts its sequence |
| `random.Random(seed)` | a random number generator with a given seed |
| `rng.sample(list, n)` | choose n different elements from a list at random |
| `setdefault(key, [])` | the value for a key; if the key is missing, first put in an empty list |
| `native:retainfields` | a Processing algorithm: keep only the listed fields of a layer |
| checks file, `config/checks.csv` | sample sizes, thresholds and the seed for the tool's checks |
| blind check | a check in which the answer being checked cannot be seen |
| field widget | how a field is shown and edited in the attribute table and the feature form (**Layer Properties → Attributes Form**) |
| Value Map, `QgsEditorWidgetSetup("ValueMap", {"map": list})` | a list widget: a clear line is shown, a short value is written |
| `setEditorWidgetSetup(field number, setup)` | set a widget on a field |
| `selectionProperties()` | how a layer draws selected features; `CustomSymbol` means with its own symbol |
| `coalesce(value, replacement)` | a QGIS expression: if the value is empty, take the replacement |
| `Counter` | counts how many times each value occurs |
| symbol layer, `symbolLayer(0)` | a symbol is made of symbol layers; `strokeColor()` is the colour of a layer's outline |

## If something goes wrong

**`ValueError: checks.gpkg exists: the sample is drawn once and is not drawn again`**: the sample has already been drawn. This is not an error but a safeguard. If the sample file is damaged and we need to start again, we cannot simply delete it and run the script: a new sample with the same seed gives the same houses, but what has already been measured is lost. In that case we write in `CHECKS.md` what happened, and only then draw the sample again.

**`ValueError: the PNOA orthophoto did not open: check the internet connection`**: there is no connection to the IGN service. The orthophoto is not downloaded to disk; it comes from the service. We check the internet and run the script again; if the sample file has already been written, the script stops at the first check, and then we add the orthophoto layer in the console, as in the first building block.

**The image loads slowly: after every move of the map we have to wait.** The service sends the image again on every pan and zoom. This is not an error: it is how a WMS service works. It does not spoil the check, it only makes it longer. For our own 100 houses we saved squares of the image, 400 × 400 m around each house, to disk, from the same layer of the service and at the same resolution of 0.25 m (this is recorded in the tool's data register, D5 [9]), and looked at them instead of the service. The check does not need this: the image in the service and in the saved squares is the same.

**`KeyError: 'seed'`**: the checks file has no line with the seed, or the line has a typo. The line must start with `distances,seed,`.

**The house is not on the image.** The image is from 2023, the cadastre from 2026. A new house may not be found on the image. We choose the outcome `no_building` and leave the distance field empty.

## Your data

The sample script works for any municipality in Spain: the PNOA service covers the whole country. On other data we look at three things.

**Are there enough houses in the first band.** In Lena there are 53 buildings closer than 10 metres to the lines, and 20 of them is more than a third. If the first band has fewer than 20 buildings, the script stops. Then this has to be written in `CHECKS.md` before the draw: for example, take all the buildings of the band.

**How old the image is.** We ask the layer `OI.MosaicElement` for the date of the image at several places in the municipality, not only at the centre: the mosaic can come from different flights. The older the image, the more houses will not be found.

**Can the lines be seen.** High-voltage lines on metal towers can be seen on any image. Low-voltage lines, on wooden poles, often along roads and under trees, are harder to see. If there are many such lines, there will be more houses without a measurement, and by our rule they count against the tool.

## Three questions to think about

1. Why write down and publish the seed before the draw, if the sample is random anyway?

:::{dropdown} Answer
Without a record, nobody can check that the seed was not picked: one could have tried several seeds and kept the one that gave convenient houses. A seed published before the draw shows that the choice was made in one way, and in advance.
:::

2. Why are the distance and the band removed from the sample layer?

:::{dropdown} Answer
So that the check is blind. Knowing the calculated band, one measures without meaning to so that it matches: puts the point on the wall or on the line a little differently. If the field is not there, there is nothing to peek at.
:::

3. Why is a house whose line cannot be seen counted as not confirmed, rather than dropped from the count?

:::{dropdown} Answer
If such houses are dropped, we ourselves decide which houses count, and the share of confirmed houses rises by itself. That is what a random sample protects against. The strict rule works against the tool, but the result can be trusted.
:::

## Three exercises

1. How many buildings of the first band did not get into the sample? Use the dictionary `ids` from the lesson.

:::{dropdown} Answer
```python
len(ids[1]) - 20
```

```
33
```

33 out of 53.
:::

2. What share of the buildings of the first band got into the sample, and what share of the fifth, as percentages?

:::{dropdown} Answer
```python
round(20 / len(ids[1]) * 100, 1), round(20 / len(ids[5]) * 100, 1)
```

```
(37.7, 0.8)
```

From the first band we will check more than a third of the buildings, from the fifth less than one per cent. That is why the sample "20 from each band" was chosen. If we had taken 100 houses at random from all 4183, on average one house would have fallen into the first band (53 out of 4183, a little over one per cent), and more than sixty into the fifth. The most important houses, the ones closest to the lines, would hardly have been checked.
:::

3. How many dwellings are in the buildings of the fifth band, 100 metres and more from a line? The bands layer is `buildings`.

:::{dropdown} Answer
```python
sum(f["numberOfDwellings"] for f in buildings.getFeatures() if f["band"] == 5)
```

```
5886
```

5886 dwellings.
:::

## Notes and sources

1. IGN, WMS service "Ortofotos PNOA máxima actualidad" (`pnoa-ma`): service description (`GetCapabilities`): a mosaic of different dates and resolutions, the layer `OI.MosaicElement` with the date of the image, the licence "CC BY 4.0 scne.es". <https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.3.0> (accessed 22.12.2026).
2. LineReach, check rules `CHECKS.md` (sample sizes and thresholds: the entry of 16 December 2026) and QGIS User Guide 4.4, Processing algorithms, Vector table: Retain fields. <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html#retain-fields>
3. QGIS Python API 4.4: `QgsRasterLayer` <https://qgis.org/pyqgis/4.4/core/QgsRasterLayer.html> ; `QgsRasterDataProvider.identify` <https://qgis.org/pyqgis/4.4/core/QgsRasterDataProvider.html> (accessed 22.12.2026); `QgsRasterIdentifyResult.results` <https://qgis.org/pyqgis/4.4/core/QgsRasterIdentifyResult.html> (accessed 27.12.2026).
4. Python 3.12, module `random`: Mersenne Twister, period 2^19937 − 1, not suitable for cryptography; what is promised for repeatability between versions. <https://docs.python.org/3.12/library/random.html>
5. M. Matsumoto, T. Nishimura, "Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator", ACM Transactions on Modeling and Computer Simulation, 8 (1), 1998, pp. 3–30. <https://doi.org/10.1145/272991.272995>
6. LineReach study, registration on OSF (the record is dated 7 December 2026): analysis plan, section 9 (checks), section 10 (Lena is the exploratory municipality). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. The code answers were obtained by us on 22.12.2026 in QGIS 4.4.0 (macOS) on the bands layer (cadastre, release of 21.08.2026; BTN lines, release of 26.06.2026; OpenStreetMap lines, data up to 13.12.2026) and in the IGN PNOA service. The cells added later were run in the same place on 27.12.2026.
8. LineReach, the study's registration log `docs/OSF-LOG.md`: the deviation of 23 December 2026 (section 9, check of distances). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
9. LineReach, data register `docs/DATA.md`, D5: the PNOA orthophoto, saved to disk on 22 December 2026 as squares of 400 × 400 m around the buildings of the sample. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/DATA.md>
