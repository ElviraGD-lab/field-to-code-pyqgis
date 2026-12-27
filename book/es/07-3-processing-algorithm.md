---
title: "El algoritmo de Processing: el cálculo con un solo botón"
---

## Dónde lo dejamos

La herramienta tiene dos módulos en su carpeta, `linereach`. En el núcleo están las reglas sin mapa: los intervalos de distancia, la clase de tensión, la supresión de las celdas pequeñas y el tiempo en un tramo de carretera; el núcleo tiene diez pruebas. En el módulo de la capa QGIS están las funciones que necesitan el mapa: la búsqueda de un objeto por su código, `find_by_code`, y la línea más cercana, `nearest_line`.

Pero para calcular seguimos dependiendo de los scripts: abrir el script de distancias en el editor de la consola, pulsar **Run Script**, y después ejecutar igual el script de la tabla. Los nombres de las capas y el sistema de coordenadas están escritos dentro de los scripts. Alguien que no programa, un ingeniero de la distribuidora o quien atiende el 112, no puede trabajar así.

Hoy el cálculo de distancias e intervalos se convierte en un **algoritmo de Processing**: una ventana con campos donde se eligen las capas y el sistema de coordenadas, un botón **Run**, una barra de progreso y un botón para cancelar. Igual que cualquier algoritmo del panel Processing Toolbox.

Los archivos de la lección. Hay un nombre nuevo:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/linereach_core.py` | **núcleo** | módulo: reglas y cálculos sin mapa |
| `linereach/linereach_qgis.py` | **módulo de la capa QGIS** | módulo: funciones con capas y geometría de QGIS |
| `linereach/config/distance_bands.csv` | **archivo de intervalos** | archivo de ajustes: los límites de los intervalos de distancia |
| `linereach/linereach_algorithm.py` | **módulo del algoritmo** | nuevo: el algoritmo de Processing y el grupo LineReach del panel Processing Toolbox; así lo llamaremos hasta el final del libro |
| `linereach_lena.qgz` | **proyecto de QGIS** | archivo del proyecto en la carpeta de trabajo `linereach_lena` |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La versión 0.1 está lista y se calcula con scripts. La versión 0.2 convierte los scripts en una herramienta: el mismo cálculo con un solo algoritmo de Processing, con los ajustes en archivos y un informe de ejecución, en QGIS 3.44 y 4.x [1].

Hoy el primer resultado de la herramienta, los edificios con la distancia a la línea más cercana y su intervalo, recibe su propio algoritmo. En el pliego de condiciones es el resultado 1, de momento sin el tiempo de llegada [1]. El algoritmo no calcula nada por sí mismo: toma las funciones del núcleo y del módulo de la capa QGIS. Su trabajo es pedir a la persona los datos de entrada, pasar el cálculo por todos los edificios, mostrar el progreso y entregar la capa.

Hay algo en el pliego que se ha vuelto especialmente importante después de la comprobación con la ortofoto: los mapas abiertos de líneas están incompletos, y el usuario tiene que poder aportar sus propios datos de líneas, por ejemplo los de la distribuidora [1]. Por eso, en nuestro algoritmo, las capas de líneas no son dos capas con nombre fijo, sino una lista cualquiera de capas de líneas, tantas como haya.

Para LineReach study el algoritmo también importa: un cálculo con los parámetros en una ventana se puede repetir en otro municipio sin cambiar nada del código. Esa es precisamente la condición del registro: la herramienta se desarrolla en Lena y después se ejecuta sin cambios en Cabrales [6].

## Preparación

Empezamos con un QGIS limpio: Python recuerda los módulos cargados antes.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS | cerrar QGIS del todo: **QGIS → Quit QGIS** en macOS, **Project → Exit QGIS** en Windows y Linux | la ventana de QGIS se ha cerrado |
| 2 | Finder (el Explorador de archivos en Windows) | abrir la carpeta de trabajo `linereach_lena` y abrir `linereach_lena.qgz` con doble clic | se ha abierto el proyecto de QGIS con las capas del proyecto |
| 3 | QGIS | **Plugins → Python Console** | abajo se ha abierto la consola de Python |
| 4 | VS Code | **File → Open Folder…** → carpeta de la herramienta `linereach` → **Open** | a la izquierda, la lista de archivos de la carpeta de la herramienta |

Las respuestas de esta lección son nuestras [7].

## Qué queremos saber

Cómo convertir el cálculo en un algoritmo de Processing: qué le exige QGIS a un algoritmo, cómo pide el algoritmo los datos de entrada, cómo muestra el progreso y cómo se detiene al pulsar el botón.

La idea de la lección:

```
linereach_algorithm.py
  class DistanceToLines(QgsProcessingAlgorithm)
     name, displayName, createInstance      who the algorithm is
     initAlgorithm      the form:  BUILDINGS, LINES, CRS  ->  OUTPUT
     processAlgorithm   the work:  for every building
                                      nearest_line (QGIS layer module)
                                      band_for_distance (core)
                                      feedback: progress, cancel, log
  class LineReachProvider(QgsProcessingProvider)
     the group "LineReach" in the Processing Toolbox
        |
        |  console: registry.addProvider(...)
        v
Processing Toolbox -> LineReach -> Distance to power lines -> Run
        |
        v
layer: every building with distance_m, line_source, band
```

El esquema se lee de arriba abajo. El módulo del algoritmo contiene dos clases. La primera, `DistanceToLines`, es el propio algoritmo. Tiene tres partes:
- quién es: su nombre y su título;
- el formulario: qué pedir a la persona (los edificios, las capas de líneas, el sistema de coordenadas) y qué entregar;
- el trabajo: para cada edificio, buscar la línea más cercana con la función del módulo de la capa QGIS y el intervalo con la función del núcleo, ir informando de cuánto se lleva hecho, comprobar si se ha pulsado cancelar y, al final, escribir el resultado en el log.

La segunda clase, `LineReachProvider`, es el grupo LineReach del panel Processing Toolbox. Con una orden en la consola registramos el grupo en QGIS, y el algoritmo aparece en el panel. Abajo, el resultado: una capa en la que cada edificio tiene su distancia, la fuente de la línea y su intervalo.

Paso a paso:

1. **Qué es un algoritmo de Processing.** La clase, sus partes y lo que exige QGIS.
2. **Un algoritmo no se escribe desde cero: la plantilla de QGIS.** De dónde salen el esqueleto, los campos del formulario y el cálculo.
3. **El formulario: los parámetros.** Cómo pide el algoritmo los datos de entrada.
4. **El trabajo: el cálculo y la comunicación con la persona.** El bucle por los edificios, el progreso, la cancelación y el log.
5. **El grupo en el panel y la ejecución.** Lo registramos y lo ejecutamos desde la consola y desde la ventana.

La habilidad nueva de la lección es convertir un cálculo en un algoritmo de Processing. El código de la lección pertenece a la capa de QGIS.

La comprobación de la lección: el algoritmo da, en los 4183 edificios, las mismas distancias y los mismos intervalos que los scripts.

## Datos de partida

No hay datos nuevos. Trabajamos con las capas del proyecto de QGIS en EPSG:25830:

| Capa | De dónde | Atribución |
|---|---|---|
| `residential_buildings` | catastro, edición del 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` | BTN, edición del 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` | OpenStreetMap, datos hasta el 13.12.2026 | © OpenStreetMap contributors |
| `buildings_distance`, `buildings_bands` | capas que calcularon el script de distancias y el script de la tabla con los mismos datos | hacen falta para la segunda comprobación |

## Pieza 1. Qué es un algoritmo de Processing

Cada herramienta del panel Processing Toolbox (Buffer, Clip, Join attributes by location) es un **algoritmo de Processing**: un objeto que sabe hacer tres cosas. Decir quién es. Describir qué datos de entrada necesita y qué entregará. Hacer el trabajo. A partir de esas descripciones, QGIS dibuja por sí solo una ventana con campos, el botón **Run**, la barra de progreso y el botón para cancelar. El mismo algoritmo se puede ejecutar desde la consola con la orden `processing.run` y meter en un modelo, una cadena de algoritmos que se monta en la ventana **Processing → Model Designer** [10].

Un algoritmo propio se escribe como una **clase**. Una clase es la descripción de un tipo de objetos: qué funciones tienen. Las funciones de dentro de una clase se llaman métodos [5]. El núcleo ya contiene una clase, `DistanceBand`: la descripción de un intervalo, con el método `contains`. Un algoritmo de Processing también es una clase, pero no desde cero: lo construimos sobre una clase ya hecha de QGIS, `QgsProcessingAlgorithm` (Qgs + Processing + Algorithm). Se escribe así:

```python
class DistanceToLines(QgsProcessingAlgorithm):
```

La palabra entre paréntesis es la clase sobre la que se construye la nuestra. Todo lo que sabe hacer cualquier algoritmo de QGIS (mostrarse en una ventana, recibir parámetros, informar del progreso) nuestra clase lo recibe ya hecho de ella. Solo nos queda escribir los métodos que cada algoritmo tiene propios. Los obligatorios son cinco [2]:

| Método | Qué devuelve | En nuestro caso |
|---|---|---|
| `name` | un nombre corto para el código, sin espacios | `"distances"` |
| `displayName` | el título en el panel y en la ventana | `"Distance to power lines"` |
| `createInstance` | una copia nueva del algoritmo | `DistanceToLines()` |
| `initAlgorithm` | el formulario: los parámetros del algoritmo | edificios, capas de líneas, sistema de coordenadas, capa de resultado |
| `processAlgorithm` | el trabajo: el propio cálculo | la distancia y el intervalo de cada edificio |

¿Para qué `createInstance`? QGIS ejecuta cada cálculo con su propia copia del algoritmo: se pueden abrir dos ventanas del mismo algoritmo, y no se estorban. La copia se la pide a este método.

El primer parámetro de cada método es `self`, el propio objeto del algoritmo. A través de él, el algoritmo llama a sus propios métodos: `self.addParameter(...)`, `self.parameterAsSource(...)`.

**En pocas palabras:** un algoritmo de Processing es una clase basada en `QgsProcessingAlgorithm` con cinco métodos obligatorios: nombre, título, copia, formulario y trabajo.

## Pieza 2. Un algoritmo no se escribe desde cero: la plantilla de QGIS

El módulo del algoritmo es largo y tiene muchos nombres nuevos. Una pregunta honesta: ¿se puede escribir un archivo así sabiendo solo lo que ya hemos visto? Entero y de memoria, no. Y no hace falta: el archivo se compone de tres partes, y cada una tiene su fuente:

| Parte del archivo | De dónde sale |
|---|---|
| el esqueleto: cinco métodos, tomar la fuente, crear el destino, el bucle con cancelación y progreso, `return` | la plantilla que da el propio QGIS; es igual en cualquier algoritmo |
| los campos del formulario: qué clase de parámetro para cada campo | la referencia de las clases `QgsProcessingParameter…` y los parámetros de los algoritmos de QGIS ya hechos |
| el propio cálculo dentro del bucle | nuestros módulos: `nearest_line`, `band_for_distance`, `count_by_band` |

Repasamos estas fuentes una a una. Después, cuando escribamos el archivo, cada línea nos resultará conocida.

**Ya estamos al otro lado del formulario.** Cada vez que escribíamos en la consola `processing.run("native:buffer", {...})`, ejecutábamos un algoritmo de Processing ajeno y rellenábamos su formulario con un diccionario. Las claves del diccionario, `"INPUT"`, `"DISTANCE"`, `"OUTPUT"`, son los nombres de sus parámetros. Todos los algoritmos de QGIS están inscritos en el **registro de Processing**, `QgsApplication.processingRegistry()`. Preguntamos al registro por el algoritmo del buffer:

```python
registry = QgsApplication.processingRegistry()
```

```python
buffer = registry.algorithmById("native:buffer")
```

```python
buffer.displayName(), buffer.provider().name()
```

```
('Buffer', 'QGIS (native c++)')
```

```python
[p.name() for p in buffer.parameterDefinitions()]
```

```
['INPUT', 'DISTANCE', 'SEGMENTS', 'END_CAP_STYLE', 'JOIN_STYLE', 'MITER_LIMIT', 'DISSOLVE', 'SEPARATE_DISJOINT', 'OUTPUT']
```

Ahí está el formulario del buffer: nueve parámetros, y entre ellos los que rellenábamos en el diccionario. El buffer vive en el grupo «QGIS (native c++)»: son los algoritmos de QGIS escritos en el lenguaje C++. Nuestro algoritmo estará organizado exactamente igual: nombre, grupo, parámetros. La única diferencia es que lo escribimos nosotros.

**La plantilla de QGIS.** QGIS trae un ejemplo de algoritmo ya hecho, una plantilla desde la que conviene empezar el propio. La abrimos [8]:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | se ha abierto el panel Processing Toolbox |
| 2 | panel Processing Toolbox, fila de iconos de arriba | icono de Python (el segundo por la izquierda) → **Create New Script from Template…** | se ha abierto la ventana del editor de scripts con el texto ya hecho del algoritmo `ExampleProcessingAlgorithm` |
| 3 | ventana del editor | leer el texto, sin guardar nada | — |
| 4 | ventana del editor | cerrar la ventana; si QGIS pregunta **Save Script?**, pulsar el botón de no guardar: en macOS **Don't Save**, en Windows y Linux **Discard** | la ventana se ha cerrado y no se ha guardado nada |

No hace falta guardar la plantilla: un script guardado iría a la carpeta del perfil de QGIS y aparecería en el panel como un algoritmo aparte.

El algoritmo de ejemplo toma una capa y copia sus objetos en una capa nueva. No calcula nada útil, pero contiene todo el esqueleto. Ponemos lado a lado lo que hay en la plantilla y lo que tendremos nosotros:

| Qué | En la plantilla de QGIS | En el módulo del algoritmo |
|---|---|---|
| nombre y título | `"myscript"`, `"My Script"` | `"distances"`, `"Distance to power lines"` |
| grupo (`group`, `groupId`) y texto al pasar el ratón (`shortDescription`) | sí | no: el grupo del panel lo da la segunda clase del módulo, `LineReachProvider`, de la que hablamos más abajo |
| ayuda `shortHelpString` | `"Example algorithm description"` | nuestro texto sobre el cálculo |
| formulario `initAlgorithm` | `INPUT` (fuente de objetos) y `OUTPUT` (destino) | los mismos dos y además `LINES` (varias capas) y `CRS` (sistema de coordenadas) |
| comienzo del trabajo | `parameterAsSource`, `parameterAsSink` con los campos y el sistema de coordenadas de la fuente | lo mismo, pero a los campos se añaden tres nuevos, y el sistema de coordenadas sale del formulario |
| bucle | `enumerate`, la comprobación de cancelación `isCanceled` y `break`, `addFeature` con `FastInsert`, `setProgress` | lo mismo, y dentro nuestro cálculo |
| final | `return {self.OUTPUT: dest_id}` | `return {"OUTPUT": dest_id}` |
| copia | `createInstance` | `createInstance` |

El esqueleto coincide casi línea por línea. O sea, la mayor parte del archivo no la inventamos: la tomamos de la plantilla y cambiamos los nombres.

**Las clases de los parámetros, por la referencia y por los ejemplos.** Cada campo del formulario tiene su clase `QgsProcessingParameter…`, y cada una tiene su página en la referencia de PyQGIS [3]. Pero es más sencillo fijarse en un algoritmo ya hecho que tenga el mismo campo. Necesitamos un campo donde se eligen varias capas. Ese campo lo tiene el algoritmo Merge vector layers, que une capas:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:mergevectorlayers").parameterDefinitions()][:1]
```

```
[('LAYERS', 'QgsProcessingParameterMultipleLayers')]
```

`type(p)` es la clase del objeto, y `.__name__`, el nombre de esa clase. El campo de varias capas es `QgsProcessingParameterMultipleLayers`. El campo del sistema de coordenadas lo miramos en el algoritmo Reproject layer, que reproyecta una capa:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:reprojectlayer").parameterDefinitions()][:2]
```

```
[('INPUT', 'QgsProcessingParameterFeatureSource'), ('TARGET_CRS', 'QgsProcessingParameterCrs')]
```

Su capa de entrada es la misma fuente de objetos que en la plantilla, y el sistema de coordenadas es `QgsProcessingParameterCrs`. Así se encuentra cualquier campo: buscamos en el panel un algoritmo que tenga en su ventana un campo parecido y preguntamos al registro qué clase tiene ese campo.

**El cálculo es nuestro.** Dentro del bucle no habrá nada nuevo: la línea más cercana es la función del módulo de la capa QGIS `nearest_line`; el intervalo, la función del núcleo `band_for_distance`; el recuento por intervalos, `count_by_band`. Es el mismo cálculo que en el script de distancias y en el script de la tabla.

De ahí viene lo universal del método. El esqueleto y la manera de encontrar un campo sirven para cualquier cálculo: cambiamos los campos del formulario y el interior del bucle, y tenemos otro algoritmo.

**En pocas palabras:** un algoritmo de Processing = el esqueleto de la plantilla de QGIS + los campos del formulario según la referencia o a imagen de algoritmos ya hechos + nuestro cálculo con los módulos.

## Pieza 3. El formulario: los parámetros

Creamos el módulo del algoritmo en VS Code:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | VS Code, lista de archivos de la izquierda | clic derecho en el espacio vacío bajo los archivos → **New File…** | ha aparecido un campo para el nombre del archivo |
| 2 | campo del nombre | escribir `linereach_algorithm.py` y pulsar **Enter** | el archivo se ha abierto vacío a la derecha; en la lista está junto a `linereach_core.py` y `linereach_qgis.py` |
| 3 | archivo `linereach_algorithm.py` | escribir todo el texto de abajo | el texto está en el archivo |
| 4 | VS Code | **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux | el punto junto al nombre del archivo en la pestaña ha desaparecido: el archivo está guardado |

Es el **módulo del algoritmo**; así lo llamaremos hasta el final del libro.

```python
"""LineReach algorithm for QGIS Processing: distance from every residential building to the nearest power line.

A module: it defines the algorithm and its provider, and prints nothing.
The calculation uses the core (linereach_core.py) and the QGIS layer module (linereach_qgis.py) next to this file.
"""

from pathlib import Path

from qgis.core import (
    Qgis,
    QgsFeature,
    QgsFeatureRequest,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingProvider,
    QgsSpatialIndex,
)
from qgis.PyQt.QtCore import QMetaType

import linereach_core as core
import linereach_qgis

BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"


class DistanceToLines(QgsProcessingAlgorithm):
    """For every residential building: the distance to the nearest line of any given layer, its layer and the band."""

    def name(self):
        return "distances"

    def displayName(self):
        return "Distance to power lines"

    def shortHelpString(self):
        return ("For every residential building, the distance in metres from its wall to the nearest line "
                "of any of the given line layers, the name of that layer and the distance band "
                "from config/distance_bands.csv. The distance is measured in the projected CRS of the run.")

    def createInstance(self):
        return DistanceToLines()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "BUILDINGS", "Residential buildings", [Qgis.ProcessingSourceType.VectorPolygon]))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterCrs(
            "CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Buildings with distance and band"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        buildings = self.parameterAsSource(parameters, "BUILDINGS", context)
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        bands = core.read_bands(BANDS_FILE)

        # Check the input
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")

        # Calculate
        request = QgsFeatureRequest().setDestinationCrs(crs, context.transformContext())
        flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
        indexes = {layer.name(): QgsSpatialIndex(layer.getFeatures(request), flags=flags) for layer in line_layers}

        fields = QgsFields(buildings.fields())
        fields.append(QgsField("distance_m", QMetaType.Type.Double))
        fields.append(QgsField("line_source", QMetaType.Type.QString))
        fields.append(QgsField("band", QMetaType.Type.Int))
        sink, dest_id = self.parameterAsSink(parameters, "OUTPUT", context, fields, buildings.wkbType(), crs)

        total = buildings.featureCount()
        building_bands = []
        for i, building in enumerate(buildings.getFeatures(request)):
            if feedback.isCanceled():
                break
            geometry = building.geometry()
            distance, source = min((linereach_qgis.nearest_line(index, geometry)[0], name) for name, index in indexes.items())
            band = core.band_for_distance(distance, bands)
            building_bands.append(band)
            feature = QgsFeature(fields)
            feature.setGeometry(geometry)
            feature.setAttributes(building.attributes() + [distance, source, band])
            sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)
            feedback.setProgress(100 * (i + 1) / total)

        # Check the result
        counts = core.count_by_band(building_bands)
        feedback.pushInfo(f"{len(building_bands)} buildings of {total}; buildings by band: {dict(sorted(counts.items()))}")
        return {"OUTPUT": dest_id}


class LineReachProvider(QgsProcessingProvider):
    """The LineReach group in the Processing Toolbox."""

    def id(self):
        return "linereach"

    def name(self):
        return "LineReach"

    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

El archivo es largo, pero está organizado como en el esquema. Vamos de arriba abajo, por partes.

**El comienzo del archivo.** La descripción del módulo y las líneas `import`. Las clases de QGIS las carga el propio módulo: no pertenece a la consola. `QMetaType`, de `qgis.PyQt.QtCore`, da los nombres de los tipos de campo: número decimal, texto, entero. `import linereach_core as core` e `import linereach_qgis` son nuestros dos módulos; están en la misma carpeta, y Python los encontrará cuando la carpeta de la herramienta esté en la lista `sys.path`.

**`BANDS_FILE`.** La ruta del archivo de intervalos. `Path(__file__).resolve().parent` es la carpeta donde está el propio módulo del algoritmo, es decir, la carpeta de la herramienta; después viene `config/distance_bands.csv`. La ruta se construye a partir del módulo, no del proyecto de QGIS, así que el algoritmo encontrará el archivo de intervalos sea cual sea el proyecto abierto.

**Quién es.** `name`, `displayName` y `createInstance`, según la tabla de la pieza 1. `shortHelpString` es un método opcional: el texto de ayuda que QGIS muestra a la derecha en la ventana del algoritmo.

**El formulario: `initAlgorithm`.** Aquí el algoritmo enumera sus parámetros. Cada parámetro es un objeto de una de las clases `QgsProcessingParameter…`, y todos empiezan igual: primero el **nombre** para el código, en mayúsculas, y después la **etiqueta** para la ventana. A partir de ahí, cada uno tiene lo suyo:

| Parámetro | Clase | Qué campo es en la ventana | Además |
|---|---|---|---|
| `BUILDINGS` | `QgsProcessingParameterFeatureSource` (fuente de objetos) | lista de las capas del proyecto | `[Qgis.ProcessingSourceType.VectorPolygon]`: en la lista, solo capas de polígonos |
| `LINES` | `QgsProcessingParameterMultipleLayers` (varias capas) | botón para elegir varias capas | `Qgis.ProcessingSourceType.VectorLine`: solo capas de líneas |
| `CRS` | `QgsProcessingParameterCrs` (sistema de coordenadas) | selector del sistema de coordenadas | `"EPSG:25830"`: el valor que aparece ya puesto en el campo |
| `OUTPUT` | `QgsProcessingParameterFeatureSink` (destino de objetos) | dónde escribir el resultado: capa temporal o archivo | — |

`self.addParameter(...)` añade un parámetro al formulario. A partir de estas cuatro líneas, QGIS dibuja por sí solo una ventana con cuatro campos: no escribimos ni una línea de código para la ventana.

Las palabras «fuente» (source) y «destino» (sink) se toman aquí al pie de la letra: de la fuente, los objetos fluyen hacia el cálculo; al destino, salen de él. El destino no sabe de antemano si es una capa temporal o un archivo GeoPackage: eso lo elige la persona en la ventana, y el algoritmo simplemente deja los objetos en el destino.

**En pocas palabras:** el formulario es una lista de parámetros; cada uno tiene un nombre para el código y una etiqueta para la ventana, y la ventana la dibuja QGIS solo.

## Pieza 4. El trabajo: el cálculo y la comunicación con la persona

**`processAlgorithm(self, parameters, context, feedback)`** es el trabajo. QGIS lo llama cuando la persona ha pulsado **Run** y le pasa tres cosas:

| Parámetro del método | Qué es |
|---|---|
| `parameters` | lo que la persona ha elegido en la ventana, por los nombres de los parámetros |
| `context` | el entorno de la ejecución: el proyecto, las reglas de transformación de coordenadas |
| `feedback` | la comunicación con la persona: la barra de progreso, el botón para cancelar, el log |

El método está dividido con los mismos comentarios que todos nuestros scripts.

**Tomamos los datos.** `self.parameterAsSource(parameters, "BUILDINGS", context)` convierte la elección de la persona en una fuente de objetos de edificios. `parameterAsLayerList`, en una lista de capas de líneas; `parameterAsCrs`, en un sistema de coordenadas. Los intervalos los lee la función del núcleo `read_bands` del archivo de intervalos.

**Comprobamos la entrada.** Dos comprobaciones:
- no hay ninguna capa de líneas: no hay con qué calcular;
- el sistema de coordenadas está en grados (`crs.isGeographic()` da `True`), por ejemplo EPSG:4326: una distancia en grados no se puede comparar con intervalos en metros.

La detención se hace con `raise QgsProcessingException(...)`, un error especial de Processing. QGIS mostrará su texto allí donde se haya ejecutado el algoritmo: en la ventana del algoritmo, en un modelo o en la consola [2].

**Calculamos.** Primero, la preparación:

- `QgsFeatureRequest().setDestinationCrs(crs, context.transformContext())`: una consulta de objetos que devuelve sus geometrías ya transformadas al sistema de coordenadas de la ejecución. Si los edificios o las líneas están en otro sistema, el algoritmo los pasará él solo al sistema métrico; si están en el mismo, no cambiará nada [4];
- un índice espacial por cada capa de líneas, en el diccionario `indexes`: nombre de la capa → índice. La opción `FlagStoreFeatureGeometries` le dice al índice que guarde las geometrías de las líneas: sin ellas, `nearest_line` no podrá calcular la distancia;
- los campos del resultado, `fields`: todos los campos de la capa de edificios (`QgsFields(buildings.fields())` es una copia de ellos) y tres nuevos, `QgsField(nombre, tipo)`: `distance_m`, número decimal; `line_source`, texto; `band`, entero;
- el destino: `self.parameterAsSink(...)` devuelve dos valores, el propio destino `sink` y su dirección `dest_id`, que el algoritmo devolverá al final. Al destino le pasamos los campos, el tipo de geometría de los edificios y el sistema de coordenadas.

Después, el bucle por los edificios. `enumerate(...)` da, junto con cada edificio, su número de orden `i`, desde cero: lo necesitamos para el progreso [5].

1. `if feedback.isCanceled(): break`: ¿se ha pulsado el botón de cancelar? Si es así, `break` sale del bucle. La comprobación está al principio de cada pasada, así que la cancelación actúa entre dos edificios [2].
2. `min((nearest_line(...)[0], name) for name, index in indexes.items())`: para cada capa de líneas, una pareja (distancia a la línea más cercana de esa capa, nombre de la capa); `min` elige la pareja con la distancia más pequeña. Obtenemos la distancia y la fuente. Se comparan tantas parejas como capas se hayan dado: dos, una o cinco.
3. `core.band_for_distance(distance, bands)`: el intervalo según la regla del núcleo.
4. `QgsFeature(fields)`: un objeto nuevo con los campos del resultado; le ponemos la geometría del edificio y los valores: todos los campos anteriores del edificio y los tres nuevos (`building.attributes() + [...]`, dos listas seguidas).
5. `sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)`: dejamos el objeto en el destino. `FastInsert` es una escritura rápida, sin comprobaciones de más en cada objeto.
6. `feedback.setProgress(100 * (i + 1) / total)`: qué porcentaje se lleva hecho; con este número avanza la barra de progreso [2].

**Comprobamos el resultado.** `feedback.pushInfo(...)` escribe una línea en el log de la ejecución: cuántos edificios se han calculado y cuántos hay en cada intervalo [2]. `core.count_by_band` cuenta los edificios por intervalos; `dict(sorted(...))` pone los intervalos en orden. Si la persona ha pulsado cancelar, el primer número de la línea será menor que el segundo: se ve enseguida que el cálculo está incompleto.

`return {"OUTPUT": dest_id}`: lo que entrega el algoritmo, la dirección de la capa de resultado con el nombre del parámetro `OUTPUT`.

La distancia y el intervalo se calculan igual que en el script de distancias y en el script de la tabla. Hay tres diferencias. Los nombres de las capas y el sistema de coordenadas ya no están escritos en el código: los elige la persona. En el campo `line_source` no pone `BTN` u `OSM`, sino el nombre de la capa en la que se ha encontrado la línea más cercana: ahora vale cualquier capa, y ese es el único nombre que tiene. Y el campo `voltage_class`, que escribía el script de distancias, no está en el resultado del algoritmo. Cada capa de líneas anota la tensión a su manera: la BTN, con el código de la clase; OpenStreetMap, con una etiqueta, y en los datos de la distribuidora el campo puede llamarse de cualquier forma o no existir. Para escribir la clase, el algoritmo tendría que conocer el campo de tensión de cada capa, y no tiene ese parámetro. La clase de tensión de la línea más cercana la sigue dando el script de distancias.

**`LineReachProvider`** es el grupo LineReach del panel Processing Toolbox. Es una clase basada en `QgsProcessingProvider` (Qgs + Processing + Provider, proveedor de algoritmos) [3]. Tiene tres métodos: `id`, el nombre corto del grupo para el código; `name`, el título en el panel; `loadAlgorithms`, qué algoritmos hay en el grupo: `self.addAlgorithm(DistanceToLines())`. La dirección completa del algoritmo para el código se compone del nombre del grupo y del nombre del algoritmo: `linereach:distances`.

**En pocas palabras:** el trabajo es nuestro cálculo, con los nombres de las capas llegados del formulario, mientras `feedback` mueve la barra, comprueba la cancelación y escribe el resultado en el log.

## Pieza 5. El grupo en el panel y la ejecución

El módulo del algoritmo está en la carpeta de la herramienta. Añadimos la carpeta a la lista `sys.path` y tomamos el módulo:

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_algorithm
```

```python
Path(linereach_algorithm.__file__).parent == tool_folder
```

```
True
```

```python
linereach_algorithm.BANDS_FILE.exists()
```

```
True
```

El módulo se ha tomado de la carpeta de la herramienta, y ve el archivo de intervalos.

**Registramos el grupo.** Todos los algoritmos de QGIS están inscritos en el registro de Processing, el mismo `registry` al que preguntamos por el formulario del buffer. Añadimos allí nuestro grupo:

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

El grupo lo guardamos primero en la variable `provider` y después se lo damos al registro. La variable mantiene el grupo mientras QGIS está abierto. Si le damos al registro el grupo sin variable, Python puede descartarlo por inútil, y entonces la ejecución del algoritmo terminará con el error `Error creating algorithm from createInstance()`. Así se hace en los complementos de QGIS: el grupo se guarda en una variable [9].

`True`: el grupo está registrado. Preguntamos al registro por el algoritmo con su dirección completa:

```python
algorithm = registry.algorithmById("linereach:distances")
```

```python
algorithm.displayName(), algorithm.provider().name()
```

```
('Distance to power lines', 'LineReach')
```

```python
[(p.name(), p.description()) for p in algorithm.parameterDefinitions()]
```

```
[('BUILDINGS', 'Residential buildings'), ('LINES', 'Power line layers'), ('CRS', 'Projected CRS of the run'), ('OUTPUT', 'Buildings with distance and band')]
```

El algoritmo está en el registro, en el grupo LineReach, con los cuatro parámetros de nuestro formulario: el nombre para el código y la etiqueta para la ventana.

Si registramos el grupo por segunda vez, el registro se niega:

```python
registry.addProvider(linereach_algorithm.LineReachProvider())
```

```
False
```

Ya existe un grupo con el nombre `linereach`. La inscripción del grupo dura hasta que se cierra QGIS: después de reiniciarlo, estas órdenes se repiten. El grupo será permanente cuando la herramienta se convierta en un complemento.

**La ejecución desde la consola.** `processing.run` recibe la dirección del algoritmo y un diccionario de parámetros, los mismos que en el formulario:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

`"memory:"` para `OUTPUT` es una capa temporal en memoria. El cálculo tarda unos segundos. Vemos qué ha llegado:

```python
output = result["OUTPUT"]
```

```python
output.featureCount(), output.crs().authid(), output.fields().names()[-3:]
```

```
(4183, 'EPSG:25830', ['distance_m', 'line_source', 'band'])
```

```python
sorted({f["line_source"] for f in output.getFeatures()})
```

```
['lines_btn', 'lines_osm']
```

Los 4183 edificios residenciales, en EPSG:25830, con los tres campos nuevos al final (`[-3:]` son los tres últimos nombres de la lista). La fuente de la línea es el nombre de la capa en la que se ha encontrado la línea más cercana: en unos edificios es la BTN; en otros, OpenStreetMap. `{...}` con un solo valor dentro es un conjunto: cada valor aparece en él una sola vez.

**Cómo se detiene el algoritmo con una entrada mala.** Le damos un sistema de coordenadas en grados:

```python
processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:4326", "OUTPUT": "memory:"})
```

```
_core.QgsProcessingException: EPSG:4326 is in degrees: give a projected CRS in metres
```

La última línea del mensaje largo es nuestro texto. Por encima, QGIS muestra por qué archivos suyos ha pasado la ejecución; no hace falta leerlos.

Y sin capas de líneas:

```python
processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": [], "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

```
_core.QgsProcessingException: no power line layer given
```

**La ejecución desde la ventana.** Ahora, tal como trabajará un ingeniero que no programa:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | se ha abierto el panel Processing Toolbox |
| 2 | Processing Toolbox | buscar en la lista de grupos **LineReach** y desplegarlo con la flecha de la izquierda | debajo aparece el algoritmo **Distance to power lines** |
| 3 | Processing Toolbox | doble clic en **Distance to power lines** | se ha abierto la ventana del algoritmo: cuatro campos a la izquierda y, a la derecha, el texto de ayuda de `shortHelpString` |
| 4 | campo **Residential buildings** | elegir `residential_buildings` | la capa está elegida |
| 5 | campo **Power line layers** | botón **…** a la derecha del campo → marcar `lines_btn` y `lines_osm` → **OK** | en el campo pone `2 input(s) selected` |
| 6 | campo **Projected CRS of the run** | dejar `EPSG:25830` | — |
| 7 | campo **Buildings with distance and band** | dejar `[Create temporary layer]`, una capa temporal | — |
| 8 | ventana del algoritmo | **Run** | la ventana pasa a la pestaña **Log** y la barra de progreso llega al 100 %; en el log aparece la línea `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`; en el proyecto ha aparecido una capa nueva |

```{figure} ../images/ch07-03-algorithm-dialog.png
:alt: La ventana del algoritmo Distance to Power Lines antes de ejecutarlo, pestaña Parameters: en el campo Residential buildings está elegida `residential_buildings [EPSG:25830]`; en el campo Power line layers, `2 input(s) selected`; el sistema de coordenadas, `EPSG:25830 - ETRS89 / UTM zone 30N`; el resultado, `[Create temporary layer]`; a la derecha, el texto de ayuda
:width: 80%

La ventana del algoritmo Distance to Power Lines antes de ejecutarlo, pestaña Parameters: en el campo Residential buildings está elegida `residential_buildings [EPSG:25830]`; en el campo Power line layers, `2 input(s) selected`; el sistema de coordenadas, `EPSG:25830 - ETRS89 / UTM zone 30N`; el resultado, `[Create temporary layer]`; a la derecha, el texto de ayuda.
```

```{figure} ../images/ch07-03-algorithm-log.png
:alt: La misma ventana después de ejecutarlo, pestaña Log: las versiones de QGIS y de las bibliotecas, la hora de inicio, los parámetros de la ejecución con las rutas de los archivos de las capas, la línea `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, el tiempo de ejecución y el nombre de la capa temporal del resultado
:width: 80%

La misma ventana después de ejecutarlo, pestaña Log: las versiones de QGIS y de las bibliotecas, la hora de inicio, los parámetros de la ejecución con las rutas de los archivos de las capas, la línea `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, el tiempo de ejecución y el nombre de la capa temporal del resultado.
```

La línea del log es la misma que escribe `feedback.pushInfo`. En el log, QGIS añade también sus propias líneas: los parámetros de la ejecución, el tiempo que ha tardado y el resultado. El botón **Cancel**, encima del botón **Run**, funciona mientras dura el cálculo; en Lena el cálculo tarda unos segundos, así que no es fácil llegar a pulsarlo, pero si se consigue, el primer número de la línea del log será menor que 4183.

## Comprobamos el resultado por una segunda vía

El script de distancias y el script de la tabla ya calcularon lo mismo y lo guardaron en las capas `buildings_distance` y `buildings_bands`. Comparamos con ellas el resultado del algoritmo en cada edificio. Para encontrar un edificio por su referencia catastral, construimos un diccionario: referencia → objeto del resultado.

```python
by_id = {f["localId"]: f for f in output.getFeatures()}
```

```python
distance_layer = project.mapLayersByName("buildings_distance")[0]
```

```python
bands_layer = project.mapLayersByName("buildings_bands")[0]
```

```python
max(abs(by_id[f["localId"]]["distance_m"] - f["distance_m"]) for f in distance_layer.getFeatures())
```

```
0.004999104114972397
```

```python
sum(1 for f in bands_layer.getFeatures() if by_id[f["localId"]]["band"] != f["band"])
```

```
0
```

Las distancias difieren como mucho en medio centímetro: el campo del script guarda la distancia al centímetro, y el redondeo al centímetro desplaza un número como mucho 0,005 m. Los intervalos no han divergido en ningún edificio. El algoritmo calcula lo mismo que los scripts, y las cifras del log (53, 175, 395, 950 y 2610 edificios por intervalo) son las mismas que dio la tabla de intervalos. Son cifras exploratorias de Lena.

Añadimos el módulo del algoritmo a la descripción de la herramienta. En `README.md`, en la tabla de archivos, después de la fila `linereach_qgis.py`, añadimos:

```
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
```

Guardamos y anotamos lo hecho en el historial: el ciclo de trabajo de git en el terminal de VS Code (**View → Terminal**). Primero, `git status` y `git diff`; después:

```
git add linereach_algorithm.py README.md
git commit -m "Processing algorithm Distance to power lines and the LineReach group"
git push
```

## Dato curioso

Un algoritmo lanzado desde el panel Processing Toolbox, QGIS lo ejecuta por defecto en un hilo aparte, en segundo plano, para que la ventana del programa no se congele mientras dura el cálculo [2]. Por eso, durante el cálculo se puede mover el mapa y el botón de cancelar responde. Los demás algoritmos de Processing usan ese mismo mecanismo: nuestro algoritmo lo ha recibido junto con la clase `QgsProcessingAlgorithm`, sin escribir para ello ni una línea.

## Secretos del programador

**Nada que dependa del lugar en el código.** Los nombres de las capas, el sistema de coordenadas y el municipio son parámetros, no cadenas en el código. Un código en el que está escrito `lines_btn` funciona solo en nuestro proyecto; un código con un parámetro, en cualquiera.

**La cancelación, al principio de cada pasada.** La comprobación `feedback.isCanceled()` al principio del bucle no cuesta casi nada, y la persona no tiene que esperar al final de un cálculo que ya no necesita.

**Un error de Processing en lugar de uno normal.** QGIS muestra un `QgsProcessingException` a la persona como un mensaje comprensible en la ventana del algoritmo; un error normal de Python parece una avería del programa.

**El resultado, al log.** Una línea de `pushInfo` con cifras al final del cálculo es la primera comprobación que ve la persona, sin abrir la capa.

## Términos nuevos

| Término | Qué significa |
|---|---|
| algoritmo de Processing, `QgsProcessingAlgorithm` | clase: quién es, el formulario (parámetros) y el trabajo (cálculo); la ventana la dibuja QGIS solo |
| parámetro del algoritmo, `QgsProcessingParameter…` | un campo del formulario: nombre para el código y etiqueta para la ventana; fuente, varias capas, sistema de coordenadas, destino |
| destino de objetos (feature sink) | donde el algoritmo deja los objetos del resultado: una capa temporal o un archivo, a elección de la persona |
| `feedback` | la comunicación del algoritmo con la persona: el progreso `setProgress`, la cancelación `isCanceled`, el log `pushInfo` |
| `QgsProcessingException` | el error con el que el algoritmo se detiene con un mensaje comprensible |
| grupo de algoritmos, `QgsProcessingProvider` | proveedor de algoritmos: el grupo LineReach del panel Processing Toolbox |
| módulo del algoritmo, `linereach_algorithm.py` | archivo de la carpeta de la herramienta con el algoritmo y el grupo LineReach |
| registro de Processing | `QgsApplication.processingRegistry()`: la lista de todos los grupos y algoritmos de QGIS |
| plantilla del algoritmo | el ejemplo de algoritmo de QGIS (**Create New Script from Template…**): un esqueleto de cinco métodos, fuente, destino y bucle |

## Si algo falla

**`ModuleNotFoundError: No module named 'linereach_algorithm'`**: la carpeta de la herramienta no se ha añadido a `sys.path` o el archivo tiene otro nombre.

**`registry.addProvider(...)` responde `False`**: el grupo `linereach` ya está registrado en esta sesión de QGIS. Si se ha corregido el módulo del algoritmo, cerramos QGIS, volvemos a abrir el proyecto y repetimos `sys.path.append`, `import` y la inscripción del grupo con `provider`.

**`QgsProcessingException: EPSG:4326 is in degrees: give a projected CRS in metres`**: en el campo del sistema de coordenadas se ha elegido un sistema en grados. Elegimos uno métrico: para Asturias, EPSG:25830.

**`QgsProcessingException: no power line layer given`**: en el campo de las capas de líneas no se ha elegido nada.

**El grupo LineReach no está en el panel Processing Toolbox**: el grupo no se ha registrado en esta sesión: la inscripción del grupo dura hasta que se cierra QGIS.

**`QgsProcessingException: Error creating algorithm from createInstance()`**: se le dio al registro el grupo sin variable, `registry.addProvider(linereach_algorithm.LineReachProvider())`, y Python lo descartó. Cerramos QGIS, volvemos a abrir el proyecto y registramos el grupo con la variable `provider`.

## Sus datos

**Los datos de la distribuidora.** Si tiene una capa de líneas de la distribuidora, añádala en el campo **Power line layers** junto con los mapas abiertos o en su lugar. En el campo `line_source` se verá en qué edificios la línea más cercana solo aparece en esos datos.

**Su sistema de coordenadas.** Fuera de Asturias, elija en el campo **Projected CRS of the run** el sistema métrico en el que su región publica los datos oficiales: el algoritmo transformará él solo los edificios y las líneas a ese sistema.

**Sus intervalos.** El algoritmo lee el archivo de intervalos de la carpeta de la herramienta. Cambie los límites en `config/distance_bands.csv` y vuelva a ejecutar el algoritmo: no hay que cambiar ni una línea de código.

## Tres preguntas para pensar

1. ¿Para qué necesita el algoritmo `createInstance`, si la clase ya existe?

:::{dropdown} Respuesta
QGIS ejecuta cada cálculo con una copia aparte del algoritmo, para que dos ventanas del mismo algoritmo no se estorben. La copia la obtiene de `createInstance`.
:::

2. ¿Por qué las capas de líneas son, en el formulario, una lista y no dos campos, «BTN» y «OpenStreetMap»?

:::{dropdown} Respuesta
Los mapas abiertos están incompletos, y el usuario puede aportar sus propios datos de líneas, por ejemplo los de la distribuidora. Una lista admite tantas capas como se quiera; el algoritmo busca la línea más cercana en todas y anota en qué capa la ha encontrado.
:::

3. ¿Por qué la comprobación `feedback.isCanceled()` está dentro del bucle y no una sola vez antes de él?

:::{dropdown} Respuesta
La persona pulsa cancelar durante el cálculo. Una comprobación antes del bucle vería el botón todavía sin pulsar; una comprobación al principio de cada pasada detiene el cálculo entre dos edificios.
:::

## Tres ejercicios

1. Ejecute el algoritmo desde la consola solo con la capa de líneas BTN. ¿Cuántos edificios quedarán en el primer intervalo, a menos de 10 m?

:::{dropdown} Respuesta
```python
result_btn = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": [lines[0]], "CRS": "EPSG:25830", "OUTPUT": "memory:"})
```

```python
sum(1 for f in result_btn["OUTPUT"].getFeatures() if f["band"] == 1)
```

```
31
```

31 edificios en lugar de 53: sin OpenStreetMap, en 22 edificios desaparece la línea más cercana a menos de 10 m. El resultado cambia según las capas de líneas que se den; por eso los datos de la distribuidora son tan importantes. Son cifras exploratorias de Lena.
:::

2. ¿En qué intervalo cae un edificio a 25 m justos? Primero según la regla, después con la función del núcleo y el archivo de intervalos del módulo del algoritmo.

:::{dropdown} Respuesta
El límite inferior pertenece al intervalo, y el superior, no: 25 m es el comienzo del tercer intervalo.

```python
import linereach_core as core
```

```python
core.band_for_distance(25.0, core.read_bands(linereach_algorithm.BANDS_FILE))
```

```
3
```
:::

3. ¿Cuántas líneas hay en la capa de líneas BTN y en la capa de líneas de OpenStreetMap?

:::{dropdown} Respuesta
```python
lines[0].featureCount(), lines[1].featureCount()
```

```
(57, 132)
```
:::

## Notas y fuentes

1. LineReach, pliego de condiciones `docs/SPEC.md`, versión 0.8: apartado 3 (datos de entrada: capas de líneas, incluidos los datos de la distribuidora), apartado 5 (resultado 1), apartado 8 (dos capas de código); plan de versiones `docs/ROADMAP.md`, versión 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS User Guide, Writing new Processing algorithms as Python scripts: métodos obligatorios, `feedback` (cancelación, progreso, log), `QgsProcessingException`, ejecución en un hilo aparte. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/scripts.html> (consultado el 24.12.2026).
3. QGIS Python API 4.4: `QgsProcessingAlgorithm` <https://qgis.org/pyqgis/4.4/core/QgsProcessingAlgorithm.html> ; `QgsProcessingProvider` <https://qgis.org/pyqgis/4.4/core/QgsProcessingProvider.html> ; `QgsProcessingParameterFeatureSink` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterFeatureSink.html> ; `QgsProcessingParameterMultipleLayers` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterMultipleLayers.html> ; `QgsProcessingParameterCrs` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterCrs.html>
4. QGIS Python API 4.4: `QgsFeatureRequest.setDestinationCrs` <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html>
5. Python 3.12: clases <https://docs.python.org/3.12/tutorial/classes.html> ; `enumerate` <https://docs.python.org/3.12/library/functions.html#enumerate>
6. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): apartados 12.1–12.2 (desarrollo en Lena, ejecución sin cambios en Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Las respuestas las obtuvimos el 24.12.2026 en QGIS 4.4.0 (macOS) con las capas del proyecto (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026).
8. QGIS 4.4.0: la plantilla del algoritmo `python/plugins/processing/script/ScriptTemplate.py` y la opción de menú Create New Script from Template… (`AddScriptFromTemplateAction.py`) en el programa instalado; el mismo código en el repositorio de QGIS <https://github.com/qgis/QGIS/tree/master/python/plugins/processing/script> (consultado el 25.12.2026).
9. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: el proveedor se guarda en una variable (`self.provider = Provider()`) y se pasa a `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html> (consultado el 25.12.2026).
10. QGIS User Guide 4.4, The model designer: un modelo es una cadena de algoritmos que se ejecuta como un solo algoritmo; la ventana se abre con el menú Processing → Model Designer. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/modeler.html> (consultado el 27.12.2026).
