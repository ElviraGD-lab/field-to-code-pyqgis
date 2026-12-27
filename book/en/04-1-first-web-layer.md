---
title: "The first layer from a web service: the municipalities of Asturias"
---

## Where we left off

The LineReach core can calculate on numbers: bands, margins, time on a road segment. But it has no map: not a single layer, not a single building. Today the first real layer comes into the project: the 78 municipalities of Asturias.

The files and layers of the lesson. Two of them are new, and that is what we will call them until the end of the book:

| File or layer | What we call it | What it is |
|---|---|---|
| `linereach_lena` | **workspace** | the QGIS project, data and trials for Lena |
| `linereach_lena.qgz` | **QGIS project** | the project file in the workspace |
| `scripts/04_01_municipalities.py` | **municipalities script** | a new script: takes the municipalities from the service and puts them into the project |
| layer `municipalities` | **municipalities layer** | a new layer in the QGIS project, whose data come from the IDEAS service |

## Preparation: the project is open, the internet is on

We open the QGIS project `linereach_lena.qgz` and the Python console (**Plugins → Python Console**). We check that the console knows the project (the code answers in this lesson are ours [1]):

```python
QgsProject.instance().homePath()
```

```
'/Users/<name>/linereach_lena'
```

The path is different on every computer, but it must end in `linereach_lena`. **If the answer is an empty string `''`**, the project is not open or not saved: we open it (**Project → Open…**) and ask again.

The layer will come over the internet, so we need a connection. Whether the service itself works we check a little further on, when we look for its address.

## What we want to know

With the mouse, a layer from a service is added in a minute. We need code to do it: the same way every time, on any computer, and telling us itself if something did not arrive. For that we have to understand three things:
- where in PyQGIS the things we need are kept;
- how to read the documentation of a class to find out what it can do;
- where to get the address of a layer on a web service, and how that address is built.

The check of the lesson:
- the project has the municipalities layer: 78 features in the coordinate reference system EPSG:25830;
- after the project is saved and opened again, the layer is still there.

## The picture of the lesson: a warehouse, a catalogue and a delivery note

PyQGIS is a big warehouse. The warehouse is divided into departments: one holds everything for calculations, another everything for the program window. The API documentation is the warehouse catalogue: for each class it says how to get it and what it can do. And a web service is another warehouse, at the other end of the internet. For it to ship a layer to us, it needs a delivery note: the address of the warehouse, the exact name of the goods and the form in which to deliver them. In QGIS such a delivery note is the address string of a layer.

Then building block by building block: the departments of the warehouse, the catalogue, the address of the service, the delivery note, the layer itself.

## Building block 1. The departments of the warehouse: the PyQGIS modules

The PyQGIS classes are kept in several modules [4]. The QGIS console imported them all at start-up, so it knows their names. We ask the classes which module they come from. We print the answer with `print`: that way it is always visible, both in the console and in the editor after **Run Script**. We type each line separately in the bottom line of the console, `>>>`, and press **Enter**. Two of the classes also have a line `from … import …` before them. In the console it changes nothing, because the class is already imported, and the console answers nothing to it. We write it to show which module the class is imported from in a file that works without the console.

```python
print(QgsVectorLayer.__module__)
```

```
qgis._core
```

```python
print(QgsDistanceArea.__module__)
```

```
qgis._core
```

```python
from qgis.gui import QgsMapCanvas
```

```python
print(QgsMapCanvas.__module__)
```

```
qgis._gui
```

```python
from qgis.analysis import QgsNativeAlgorithms
```

```python
print(QgsNativeAlgorithms.__module__)
```

```
qgis._analysis
```

The underscore in `qgis._core` means that this is an internal part: the class itself is written in C++, and we import it as `qgis.core`. Here is the whole map:

| Module | What is in it | Example |
|---|---|---|
| `qgis.core` | everything that works without a window: the project, layers, geometry, coordinate reference systems, calculations | `QgsProject`, `QgsVectorLayer`, `QgsDistanceArea` |
| `qgis.gui` | the parts of the QGIS window: the map on the screen, panels, mouse tools | `QgsMapCanvas` |
| `qgis.analysis` | analysis algorithms, among them road network analysis | `QgsNativeAlgorithms` |
| `processing` | running the tools of the **Processing Toolbox** panel from code | `processing.run` |
| `iface` | not a module but an object: the open QGIS window itself; it exists only inside the running program | from the documentation, the class `QgisInterface` from `qgis.gui` [4] |

What matters to us is the boundary between the first row and the others. We will write the LineReach calculations on `qgis.core`: such code also works without a window, for example when it is checked on another computer. The window (`qgis.gui`, `iface`) will be needed only where something has to be shown.

## Building block 2. The catalogue: how to read the documentation of a class

We open the page of the class `QgsVectorLayer` in the browser: <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html> [2]. The page is large, but it can be read in three passes.

1. **Bases** – which classes this class descends from. The first one there is `QgsMapLayer`, the common form for all layers, both vector and raster. The methods `name()`, `crs()`, `extent()`, `isValid()` are described there, and the vector layer has inherited them [2]. If a method is not visible on the page of the class, we look for it on the page of the parent.
2. **The constructor** `__init__` – how to fill in a sheet. For a vector layer it is:

   ```
   __init__(path: str | None = '', baseName: str | None = '', providerLib: str | None = '', options: QgsVectorLayer.LayerOptions = QgsVectorLayer.LayerOptions())
   ```

   Three main parameters: `path` – where the data are, `baseName` – the name of the layer in the list of layers, `providerLib` – the **provider**, that is, who reads the data [2]. These are the same three columns as for the layer in memory: `QgsVectorLayer("Point?crs=EPSG:25830", "test points", "memory")`.
3. **Methods** – the rules of the form, each with its own answer. `featureCount()` returns the number of features, `fields()` the fields, `providerType()` the name of the provider.

## Building block 3. Where to get the address of the service

**WFS** (Web Feature Service) is a common standard by which a web service delivers vector features together with their fields [7]. The municipalities of Asturias are delivered by the service of the geoportal of the Principado de Asturias, IDEAS. We find its address ourselves, on the geoportal.

1. We open <https://ideas.asturias.es> in the browser.
2. In the menu we choose **Servicios web**: there is the list of all the IDEAS services [5].
3. In the filter **Tipo de servicio** we choose **WFS**. We need the features themselves with their fields, and those are delivered by WFS services.
4. In the search we type **Unidades Administrativas**. The service **"Unidades Administrativas - WFS"** is found, and it has a link to the service catalogue:

   ```
   https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer?request=GetCapabilities&service=WFS
   ```

5. We open this link. This is the **service catalogue**: a long page of text in XML format with the list of layers the service delivers. In it there are the lines `UnidadesAdministrativas:Asturias`, `UnidadesAdministrativas:Concejos` and `UnidadesAdministrativas:Localidades`. We need the municipalities, that is, `UnidadesAdministrativas:Concejos`. **If the page did not open**, there is no internet or the service is temporarily down. Then we put the lesson off: without an answer from the service there will be no layer.
6. The address of the service for the code is the part of the link only up to the `?` sign:

   ```
   https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer
   ```

   Before the `?` stands the address of the service itself. After the `?` comes a question to it: "send the catalogue" (`request=GetCapabilities`). QGIS asks the service the questions it needs by itself, so in the code we need only the address.

## Building block 4. The delivery note: the address of a layer on a WFS service

The address of a layer for the `WFS` provider is built from pairs `key='value'` [3]. We build it part by part:

```python
url = "https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer"
```

```python
uri = f"url='{url}' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'"
```

```python
print(uri)
```

```
url='https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'
```

| Key | What it means |
|---|---|
| `url` | the address of the service, the part of the link up to `?` |
| `typename` | which layer to take, exactly as in the service catalogue: `UnidadesAdministrativas:Concejos` |
| `srsname` | in which coordinate reference system to send the features; EPSG:25830 is ours, in metres |
| `version` | the version of the WFS standard in which we talk to the service |

The string `uri` is in double quotes, and the values inside it in single quotes. That way one kind of quote is not confused with the other.

## Building block 5. The layer: create it and check it

```python
municipalities = QgsVectorLayer(uri, "municipalities", "WFS")
```

First of all we ask whether the layer was created:

```python
municipalities.isValid()
```

```
True
```

```python
municipalities.providerType()
```

```
'WFS'
```

```python
municipalities.featureCount()
```

```
78
```

```python
municipalities.crs().authid()
```

```
'EPSG:25830'
```

```python
municipalities.fields().names()
```

```
['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
```

```python
QgsWkbTypes.displayString(municipalities.wkbType())
```

```
'MultiPolygon'
```

78 features, our coordinate reference system, six fields. Among the fields are the INE code (`CODIGO_INE`) and the name in two languages: `CONCEJO` in Spanish, `CONCEYU` in Asturian. The geometry type is a multipolygon: a municipality can have several separate parts. `wkbType()` returns the geometry type of the layer as a code, and `QgsWkbTypes.displayString` turns that code into a word.

Why `isValid()` first? We look at what happens with an error in one letter: `Concejo` instead of `Concejos`. The text method `replace` gives a copy of the text in which the first word is replaced by the second: this way we get the address with the typo without typing it again.

```python
wrong = QgsVectorLayer(uri.replace("Concejos", "Concejo"), "wrong", "WFS")
```

```python
wrong.isValid()
```

```
False
```

```python
wrong.featureCount()
```

```
0
```

No message, no stop. The broken layer simply answers "zero features", and that is easy to take for empty data. So the rule is: every layer created by code we check with `isValid()` at once, and if the answer is `False`, we stop ourselves.

## Into the file

Now the same thing as a script that puts the layer into the project. We open a new file in the console editor (**New Editor**), type in the text below and save it in `scripts` of the workspace under the name `04_01_municipalities.py`. This is the **municipalities script**, and that is what we will call it until the end of the book.

The script first checks whether the project already has a layer with that name: if it is run a second time, two identical layers will not appear.

```python
# Load the municipalities of Asturias from the IDEAS web service (WFS)
# and add them to the open QGIS project.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).

# Take the data
url = "https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer"
uri = f"url='{url}' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'"
layer_name = "municipalities"
project = QgsProject.instance()

if project.mapLayersByName(layer_name):
    print(f"the project already has the layer {layer_name}: nothing to add")
else:
    municipalities = QgsVectorLayer(uri, layer_name, "WFS")

    # Check the input
    if not municipalities.isValid():
        raise ValueError(f"the layer {layer_name} did not load: check the internet connection and the address {url}")

    # Check the result
    print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}, provider {municipalities.providerType()}")
    print(f"fields: {municipalities.fields().names()}")

    # Save
    project.addMapLayer(municipalities)
    print("added to the project: save the project to keep it")
```

| Line | What it does |
|---|---|
| `project.mapLayersByName(layer_name)` | the list of the project's layers with this name; for `if` an empty list is the same as "no" |
| `raise ValueError(...)` | if the layer was not created, we stop with a clear reason instead of going on with an empty layer |
| `project.addMapLayer(municipalities)` | we put the layer into the project; it appears in the list of layers and on the map |

## Running it

We save the script (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux) and press **Run Script**. The answer does not come at once: QGIS is waiting for the service.

```
municipalities: 78 features, EPSG:25830, provider WFS
fields: ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
added to the project: save the project to keep it
```

The boundaries of the municipalities have appeared on the map. If they are not all visible, we right-click the layer `municipalities` in the list of layers and choose **Zoom to Layer(s)**.

We run the script once more:

```
the project already has the layer municipalities: nothing to add
```

There is no second layer, as intended. Now we save the project: **Project → Save** (**Cmd+S** on macOS, **Ctrl+S** on Windows and Linux, when the map window is active).

## Checking the result a second way

**The layer lives in the project.** We close the project (**Project → Close**) and open `linereach_lena.qgz` again. In the console:

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

The project remembered not the features themselves but the delivery note, the address of the layer. Each time it is opened, QGIS asks the service again. So without the internet this layer will not open. Later we will save a copy of it to a file.

**78 – the same number, but from another source.** In the 112 table we counted 78 municipalities ourselves. The IDEAS service gave 78 features. Two different agencies, one count.

**Metres, not degrees.** The method `extent()` gives the extent of the layer: the rectangle the layer fits into. The rectangle has a width, `width()`, and a height, `height()`, in the units of the layer's coordinates. The extent of the layer in kilometres:

```python
layer.extent().width() / 1000, layer.extent().height() / 1000
```

```
(222.12859949272726, 98.84804893091228)
```

About 222 by 99 kilometres. This is the frame the service declares for the layer, with some margin around Asturias. What matters is that the number is in kilometres, not fractions of a degree: the coordinates really did come in metres, in EPSG:25830.

**With our own eyes.** We right-click the layer → **Open Attribute Table**. The title of the window gives the total number of features: 78.

## Data for this lesson

Unidades Administrativas, the IDEAS WFS service, Principado de Asturias. Licence CC BY 4.0: it can be used for any purpose, with attribution of the source [6]. The attribution under a map or table: "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)".

The holder of the data is the Administración del Principado de Asturias, <https://www.asturias.es/>.

## Did you know

The service from which we took the layer today is part of the spatial data infrastructure of Asturias, IDEAS. Services like this are run to common standards by public agencies all over Europe, so the same code with another `url` and `typename` will take a layer from another service. "Your data" shows how to find the service of another region.

## Programmer's secrets

**`isValid()` first.** A layer that did not load does not stop the code but answers with emptiness. A check with `isValid()` right after creation is cheap insurance against an hour of searching.

**A script that can be run many times.** If running it again spoils nothing (does not create a second layer, does not overwrite work), the script can be used with confidence. This is worth building in from the first line.

**The service catalogue before the code.** We take the address of the service and the `typename` from the geoportal and from the service catalogue (`GetCapabilities`), not from memory. One letter, and the layer will not load.

**When in doubt, `print`.** If the console answered nothing to an expression, we print it with `print(...)`: the answer will be visible both in the console and in the editor.

## New terms

| Term | What it means |
|---|---|
| WFS (Web Feature Service) | a standard by which a web service delivers vector features with their fields |
| GetCapabilities | a request to a service: "which layers do you have"; the answer is the service catalogue |
| service catalogue | the answer to GetCapabilities: the list of the service's layers, their names and coordinate reference systems |
| `typename` | the name of a layer on a WFS service, as in its catalogue |
| URI | the string by which a provider finds the data of a layer |
| provider | the part of QGIS that reads the data of a layer: `WFS`, `memory`, `ogr` |
| `isValid()` | the layer's answer: whether it loaded |
| base class | a class from which another descends and whose methods it has inherited: `QgsMapLayer` for `QgsVectorLayer` |
| `iface` | the object of the open QGIS window |

## If something goes wrong

**The console answered nothing to an expression**, for example to `QgsMapCanvas.__module__`. The line was typed in the editor rather than in the bottom console line `>>>`, or two lines were pasted as one cell. We type the lines one at a time in the `>>>` line, or print the answer with `print(...)`.

**`ValueError: the layer municipalities did not load…`** – `isValid()` answered `False`. The causes, in order: no internet; a typo in `typename` (we compare it with the service catalogue); the service is temporarily down (the catalogue does not open in the browser).

**The tail `?request=GetCapabilities&service=WFS` got into `url`** – the address was copied in full. In `url` we keep only the part up to `?`.

**`SyntaxError` in the line `uri`** – the quotes are mixed up. Double on the outside, single around each value inside.

**`NameError: name 'municipalities' is not defined`** in the console after **Run Script** – the script found the layer in the project and did not create a new one. We take the layer from the project: `QgsProject.instance().mapLayersByName("municipalities")[0]`.

**Two `municipalities` layers in the project** – the layer was added by hand in the console, with `addMapLayer` twice. We remove the extra one by right-clicking → **Remove Layer…**; the script itself does not do this.

**After the project is opened, the layer has a yellow triangle or is empty** – there is no connection to the service. We check the internet and open the project again.

## Your data

Another region of Spain needs its own service. The national catalogue of services is the IDEE geoportal (https://www.idee.es): it has WFS services for every region. Find the administrative units service of your region, open its catalogue (`GetCapabilities`), find the municipalities layer and change `url` and `typename` in the script. If the service does not deliver EPSG:25830, write `srsname` as it is in the catalogue; the transformation into our system we will do later, in code. And always look at the service's licence before the first run.

## Three questions to think about

1. Why is it better to write the LineReach calculations on `qgis.core` rather than on `iface`?

:::{dropdown} Answer
`qgis.core` works without the program window. Such code can be run on another computer, in a check, inside a module. `iface` exists only in the open QGIS window.
:::

2. The method `name()` is not visible on the page of `QgsVectorLayer`. Where does the layer get it from?

:::{dropdown} Answer
It is described in the parent class `QgsMapLayer`, which stands under **Bases**. The vector layer has inherited it together with `crs()`, `extent()` and `isValid()`.
:::

3. What is saved in the project when we have added a layer from a service: the features or something else? What follows from this?

:::{dropdown} Answer
The address of the layer is saved, and QGIS takes the features from the service anew each time the project is opened. So without the internet there will be no layer, and for the calculation we will need our own copy in a file.
:::

## Three exercises

1. The service also delivers the layer `UnidadesAdministrativas:Asturias`. Create it in the console under the name `region` and find out: did it load, how many features, which fields, which geometry type.

:::{dropdown} Answer
```python
region = QgsVectorLayer(f"url='{url}' typename='UnidadesAdministrativas:Asturias' srsname='EPSG:25830' version='2.0.0'", "region", "WFS")
```

```python
region.isValid(), region.featureCount()
```

```
(True, 1)
```

```python
region.fields().names()
```

```
['objectid', 'st_area_shape_', 'st_length_shape_']
```

```python
QgsWkbTypes.displayString(region.wkbType())
```

```
'MultiPolygon'
```

One feature: the whole of Asturias. The fields here are written in small letters, while the municipalities have them in capitals: each layer of the service has its own habits, so we always look at field names rather than guess them. If the console does not know `url`, we first type the line `url = ...` from building block 4.
:::

2. The address of a layer is always built by one scheme. Make a class-form `ServiceLayer` for it with `@dataclass`: the columns `url`, `typename` and `crs` with the default value `"EPSG:25830"`, and a method `uri()` that returns the finished address string. Check that a layer made from it gives 78 features.

:::{dropdown} Answer
```python
from dataclasses import dataclass
```

```python
@dataclass
class ServiceLayer:
    url: str
    typename: str
    crs: str = "EPSG:25830"
    def uri(self) -> str:
        return f"url='{self.url}' typename='{self.typename}' srsname='{self.crs}' version='2.0.0'"
```

```python
concejos = ServiceLayer(url, "UnidadesAdministrativas:Concejos")
```

```python
concejos
```

```
ServiceLayer(url='https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer', typename='UnidadesAdministrativas:Concejos', crs='EPSG:25830')
```

```python
QgsVectorLayer(concejos.uri(), "municipalities", "WFS").featureCount()
```

```
78
```

We paste the block from `@dataclass` to the line with `return` into the console in one piece and then press **Enter** once more, on an empty line. The column with a default value stands last. It is the same with functions: parameters with a default value come after the required ones.
:::

3. With a dictionary and a loop: for three layers of the service (`region` – `Asturias`, `municipalities` – `Concejos`, `localities` – `Localidades`) print one line per layer: did it load, how many features, the geometry type. The class `ServiceLayer` from the previous exercise should already be in the console.

:::{dropdown} Answer
```python
typenames = {"region": "UnidadesAdministrativas:Asturias", "municipalities": "UnidadesAdministrativas:Concejos", "localities": "UnidadesAdministrativas:Localidades"}
```

```python
for name, typename in typenames.items():
    layer = QgsVectorLayer(ServiceLayer(url, typename).uri(), name, "WFS")
    print(name, layer.isValid(), layer.featureCount(), QgsWkbTypes.displayString(layer.wkbType()))
```

```
region True 1 MultiPolygon
municipalities True 78 MultiPolygon
localities True 6663 Point
```

After the last line of the loop we press **Enter** once more, on an empty line. The service delivers the localities as points, 6,663 of them. The loop added nothing to the project: the layers were created only in the console.
:::

## Notes and sources

1. The answers of the code were obtained by us on 10.12.2026 in QGIS 4.4.0 (Python 3.12.11, macOS), and from the IDEAS WFS service on the same day.
2. QGIS Python API 4.4, class `QgsVectorLayer`: Bases, the constructor `__init__`, methods. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>; the parent class `QgsMapLayer`: <https://qgis.org/pyqgis/4.4/core/QgsMapLayer.html>
3. PyQGIS Developer Cookbook, Loading Layers: vector layers, the providers `WFS` and `memory`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/loadlayer.html>
4. QGIS Python API 4.4, main page: the modules `core`, `gui`, `analysis`; the class `QgisInterface`. <https://qgis.org/pyqgis/4.4/> ; <https://qgis.org/pyqgis/4.4/gui/QgisInterface.html>
5. IDEAS, Infraestructura de Datos Espaciales de Asturias, "Servicios web": the service "Unidades Administrativas - WFS" and the link to its catalogue. <https://ideas.asturias.es/recursos-y-productos/servicios-web> ; service catalogue: <https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer?request=GetCapabilities&service=WFS>
6. IDEAS, "Licencias y términos de uso": CC BY 4.0 and the words of the attribution, "Origen de los datos: Administración del Principado de Asturias". <https://ideas.asturias.es/licencias-terminos-uso> (accessed 14.12.2026).
7. Open Geospatial Consortium, Web Feature Service (WFS) Standard. <https://www.ogc.org/standards/wfs/>
