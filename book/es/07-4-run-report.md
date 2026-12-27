---
title: "El informe de ejecución: qué, con qué datos y con qué ajustes"
---

## Dónde lo dejamos

La herramienta tiene un algoritmo de Processing, «Distance to power lines». En su ventana, la persona elige los edificios residenciales, una o varias capas de líneas y el sistema de coordenadas, pulsa **Run** y obtiene una capa: en cada edificio, la distancia a la línea más cercana, la capa donde se ha encontrado esa línea y el intervalo de distancia. El cálculo se hace con las funciones del núcleo y del módulo de la capa QGIS, y el recuento por intervalos se escribe en el log de la ventana.

Pero después del cálculo no queda ninguna huella con la que se pueda repetir. Dentro de un mes nadie sabrá decir qué archivos de edificios y de líneas había en la entrada, qué límites de intervalo estaban en el archivo de intervalos ni en qué versión de QGIS se calculó todo. El log de la ventana desaparece con la ventana.

Hoy el algoritmo aprende a escribir un **informe de ejecución**: un archivo de texto breve donde queda anotado qué se ejecutó, con qué archivos, con qué ajustes y qué salió. Cada archivo de entrada se identifica en el informe por su suma de comprobación.

Los archivos de la lección. Hay un nombre nuevo:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/linereach_algorithm.py` | **módulo del algoritmo** | módulo: el algoritmo de Processing y el grupo LineReach del panel Processing Toolbox |
| `linereach/linereach_core.py` | **núcleo** | módulo: reglas y cálculos sin mapa |
| `linereach/config/distance_bands.csv` | **archivo de intervalos** | archivo de ajustes: los límites de los intervalos de distancia |
| `output/run_report.txt` | **informe de ejecución** | nuevo: un archivo de texto que el algoritmo escribe en cada ejecución; así lo llamaremos hasta el final del libro |
| `linereach_lena.qgz` | **proyecto QGIS** | archivo del proyecto en la carpeta de trabajo `linereach_lena` |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La versión 0.2 convierte los scripts en una herramienta: el mismo cálculo con un solo algoritmo de Processing, con los ajustes en archivos y un **informe de ejecución**, en QGIS 3.44 y 4.x [1].

En el pliego de condiciones, el informe de ejecución es el resultado 6: los datos de entrada, sus fechas y versiones, la versión de la herramienta y los parámetros; el formato es texto; lo necesita quien repite el cálculo [1]. Es el único resultado nuevo de la versión 0.2 [1].

Para LineReach study el informe es una prueba. Según el registro, la herramienta se desarrolla en Lena y después se ejecuta sin cambios en Cabrales [6]. Ese «sin cambios» hay que poder demostrarlo: la misma versión de la herramienta, el mismo archivo de intervalos, el mismo sistema de coordenadas. Dos informes de ejecución puestos lado a lado lo muestran línea por línea.

## Preparación

El módulo del algoritmo va a cambiar, y Python recuerda el módulo cargado antes. Por eso empezamos con un QGIS limpio.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS | cerrar QGIS del todo: **QGIS → Quit QGIS** en macOS, **Project → Exit QGIS** en Windows y Linux | la ventana de QGIS se ha cerrado |
| 2 | Finder en macOS, el Explorador en Windows, el gestor de archivos en Linux | abrir la carpeta de trabajo `linereach_lena` y abrir `linereach_lena.qgz` con doble clic | se ha abierto el proyecto QGIS con las capas del proyecto |
| 3 | QGIS | **Plugins → Python Console** | abajo se ha abierto la consola de Python |
| 4 | VS Code | **File → Open Folder…** → carpeta de la herramienta `linereach` → **Open** | a la izquierda, la lista de archivos de la carpeta de la herramienta |

Las respuestas de esta lección son nuestras [7].

## Qué queremos saber

Qué hay que anotar de una ejecución para poder repetirla y comprobarla, y cómo lo escribe el propio algoritmo en un archivo.

La idea de la lección:

```
Run  (the window or processing.run)
  form:  BUILDINGS, LINES, CRS, NOTE (new)  ->  OUTPUT, REPORT (new)
  work:  the same calculation for every building
  at the end the algorithm writes run_report.txt:
     tool        LineReach 0.2.dev0, algorithm linereach:distances
     run         date and time of the run
     QGIS        version of QGIS
     Python      version of Python
     area and data dates   the note from the form
     CRS of the run
     buildings   layer, features, file, SHA-256 of the file
     lines       one line for every line layer
     settings    config/distance_bands.csv, SHA-256
     result      buildings by band
```

El esquema se lee de arriba abajo. La ejecución, desde la ventana o desde la consola, es la misma que antes. En el formulario hay dos campos nuevos. El primero, `NOTE`, es la nota de la persona: qué territorio y de qué fechas son los datos. El segundo, `REPORT`, es dónde dejar el informe de ejecución. El trabajo del algoritmo no cambia: el mismo cálculo para cada edificio. Al final de todo, el algoritmo escribe el informe. En el informe hay diez tipos de líneas, de arriba abajo: la herramienta y su versión, la hora de la ejecución, las versiones de QGIS y de Python, la nota sobre el territorio y las fechas, el sistema de coordenadas, la capa de edificios de entrada, una línea por cada capa de líneas, el archivo de intervalos y el resultado del cálculo. Los archivos de entrada y el archivo de intervalos aparecen con su suma de comprobación SHA-256.

Paso a paso:

1. **Qué anotar de una ejecución.** Qué líneas necesita quien repite el cálculo, y por qué.
2. **La suma de comprobación, la huella de un archivo.** Cómo saber que un archivo es el mismo.
3. **Dos campos nuevos en el formulario.** Un campo de texto y un campo del archivo de resultado.
4. **El algoritmo escribe el informe.** Las líneas nuevas del módulo del algoritmo.
5. **La ejecución y el informe.** Desde la consola y desde la ventana.

La habilidad nueva de la lección es anotar qué se ha calculado exactamente: las versiones, los archivos de entrada con sus sumas de comprobación, los ajustes y el resultado. El código de la lección pertenece a la capa QGIS.

La comprobación de la lección: las sumas de comprobación del informe coinciden con las que calcula otro programa, `shasum` en el terminal; una segunda ejecución con los mismos archivos da el mismo informe, salvo la línea de la hora.

## Datos de partida

No hay datos nuevos. Trabajamos con las capas del proyecto QGIS en EPSG:25830:

| Capa | De dónde | Atribución |
|---|---|---|
| `residential_buildings` en `output/buildings.gpkg` | catastro, edición del 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` en `output/lines.gpkg` | BTN, edición del 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` en `output/lines.gpkg` | OpenStreetMap, datos hasta el 13.12.2026 | © OpenStreetMap contributors |

Estas son las fechas que anotaremos en la nota del informe.

## Pieza 1. Qué anotar de una ejecución

Imaginemos a alguien que, dentro de medio año, recibe nuestra capa de edificios con intervalos y quiere repetir el cálculo: un ingeniero de la distribuidora, un revisor del artículo o nosotros mismos en Cabrales. ¿Qué necesita saber?

| Pregunta de quien repite | Línea del informe | De dónde lo saca el algoritmo |
|---|---|---|
| ¿Con qué herramienta se calculó? | `tool`: nombre, versión y dirección completa del algoritmo | la versión está escrita en el módulo del algoritmo; la dirección, en `self.id()` |
| ¿Cuándo? | `run`: fecha y hora de la ejecución | el reloj del ordenador |
| ¿En qué programa? | `QGIS`, `Python`: las versiones | `Qgis.version()`, `platform.python_version()` |
| ¿Qué territorio, datos de qué fechas? | `area and data dates`: la nota | el campo del formulario `NOTE`: lo escribe la persona |
| ¿En qué sistema de coordenadas se midió? | `CRS of the run` | el campo del formulario `CRS` |
| ¿Con qué archivos? | `buildings`, `lines`: capa, número de objetos, archivo, suma de comprobación | las capas del formulario |
| ¿Con qué límites de intervalo? | `settings`: el archivo de intervalos y su suma de comprobación | el archivo de intervalos de la carpeta de la herramienta |
| ¿Qué salió? | `result`: edificios por intervalo | la misma línea que en el log de la ventana |

Dos líneas necesitan una explicación.

**La versión de la herramienta.** Hasta ahora LineReach no tenía un número de versión escrito. Lo escribimos en el módulo del algoritmo: `TOOL_VERSION = "0.2.dev0"`. Así se escribe un número de versión según las reglas de Python, la PEP 440: la terminación `.dev0` significa «trabajo hacia la versión, todavía no la versión misma»; según estas reglas, `0.2.dev0` va antes que `0.2` [5]. Cuando la versión 0.2 esté lista, el número será `"0.2"`.

**La nota sobre el territorio y las fechas.** La fecha de edición del catastro o de la BTN no está escrita en ninguna parte dentro del archivo `buildings.gpkg`: el algoritmo no puede saberla. Tampoco conoce el código del municipio: los edificios le llegan ya seleccionados. Por eso esos datos los escribe la persona en un campo del formulario, y el algoritmo los pasa al informe tal cual. El algoritmo no puede comprobar la nota. Lo que sí puede es identificar sin ambigüedad los propios archivos: es la pieza siguiente.

**En pocas palabras:** el informe de ejecución responde a las preguntas «con qué, cuándo, en qué programa, con qué archivos, con qué ajustes y qué salió»; lo que el algoritmo no puede saber, el territorio y las fechas de los datos, lo escribe la persona.

## Pieza 2. La suma de comprobación, la huella de un archivo

El nombre de un archivo no demuestra nada: puede haber un `buildings.gpkg` en dos carpetas con contenidos distintos. La fecha de modificación tampoco: dice cuándo se tocó el archivo, no qué contiene. Necesitamos una forma de decir «es el mismo archivo, byte a byte».

Esa forma es la **suma de comprobación**. Un programa lee todos los bytes del archivo y, con una regla especial, calcula a partir de ellos una cadena corta. La regla SHA-256 da una cadena de 64 caracteres: cifras y letras de la a a la f. La propiedad por la que se calcula: si cambia aunque sea un byte, la suma es otra, y no se parece en nada a la anterior. Por eso, en la práctica, dos archivos con sumas iguales son archivos iguales.

Lo comprobamos con dos palabras que se diferencian en una letra. El módulo `hashlib`, que calcula estas sumas, viene con Python sin instalar nada [4]:

```python
import hashlib
```

```python
hashlib.sha256(b"LineReach").hexdigest()
```

```
'20632105654da6aa7b03e442b834c4146c025f912414f8e8412ca50734834c7e'
```

```python
hashlib.sha256(b"Linereach").hexdigest()
```

```
'14f8740aa7841fe56d019c6dd04764e2ea6a86e89030573bfa3874881378986b'
```

`b"LineReach"` no es una cadena, sino **bytes**: la letra `b` delante de las comillas le dice a Python que son bytes en bruto, como en un archivo. `hashlib.sha256(...)` calcula a partir de los bytes la suma con el método SHA-256, y `hexdigest()` la escribe con cifras y letras. Una letra minúscula en lugar de una mayúscula, y de la suma anterior no queda nada en común.

Ahora, la suma de un archivo de verdad. Tomamos la carpeta `output` del proyecto:

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
```

```python
hashlib.sha256((output_folder / "buildings.gpkg").read_bytes()).hexdigest()
```

```
'76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940'
```

`read_bytes()` lee todos los bytes del archivo. Es la huella de nuestro archivo de edificios: cualquier otro archivo en el que haya cambiado aunque sea un edificio tendrá otra suma.

Su suma será otra, y no es un error. El archivo `buildings.gpkg` de su ordenador lo han escrito sus propias ejecuciones de los scripts, y un GeoPackage guarda dentro la hora de la última escritura [10]. Los edificios son los mismos, pero los bytes del archivo son distintos en cada ordenador y, por tanto, también la suma.

Hay una particularidad. Un archivo GeoPackage puede contener varias capas: en `lines.gpkg` están las líneas de la BTN y las de OpenStreetMap. La suma se calcula sobre el archivo entero, así que las dos capas de líneas tendrán la misma. Y si cambia cualquiera de esas capas, cambiará la suma de las dos.

**En pocas palabras:** la suma de comprobación SHA-256 es la huella de un archivo en 64 caracteres; sumas iguales, archivos iguales; cambia un byte, cambia la suma.

## Pieza 3. Dos campos nuevos en el formulario

En el formulario del algoritmo aparecerán dos campos. Sus clases las encontramos igual que cualquier campo: en un algoritmo de QGIS ya hecho con un campo parecido.

**El campo de texto.** Necesitamos un campo donde la persona escriba una cadena. Ese campo lo tiene la calculadora de campos: allí se escribe el nombre del campo nuevo.

```python
registry = QgsApplication.processingRegistry()
```

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:fieldcalculator").parameterDefinitions()][:2]
```

```
[('INPUT', 'QgsProcessingParameterFeatureSource'), ('FIELD_NAME', 'QgsProcessingParameterString')]
```

El campo de texto es `QgsProcessingParameterString` (String, «cadena») [3].

**El campo del archivo de resultado.** Necesitamos un campo donde la persona elija dónde guardar un archivo. El algoritmo Basic statistics for fields calcula la estadística de un campo y la guarda en un archivo HTML:

```python
[(p.name(), type(p).__name__) for p in registry.algorithmById("native:basicstatisticsforfields").parameterDefinitions()]
```

```
[('INPUT_LAYER', 'QgsProcessingParameterFeatureSource'), ('FIELD_NAME', 'QgsProcessingParameterField'), ('OUTPUT', 'QgsProcessingParameterFeatureSink'), ('OUTPUT_HTML_FILE', 'QgsProcessingParameterFileDestination')]
```

El campo del archivo de resultado es `QgsProcessingParameterFileDestination` (File Destination, «dónde escribir el archivo») [3]. Es pariente del destino de objetos: el destino recibe los objetos de una capa, y este campo da la ruta en la que el propio algoritmo escribirá el archivo.

En el módulo del algoritmo, en el método `initAlgorithm`, se escriben así (son líneas del archivo, no órdenes para la consola):

```python
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
```

```python
        self.addParameter(QgsProcessingParameterFileDestination(
            "REPORT", "Run report", "Text files (*.txt)"))
```

En el campo de texto, como en todos, va primero el nombre para el código y después la etiqueta para la ventana. `optional=True` hace que el campo sea opcional: el algoritmo se ejecutará también con la nota vacía, y en el informe pondrá `not given`. En la ventana, QGIS añadirá él solo `[optional]` a la etiqueta de un campo así. En el campo del archivo de resultado, el tercer argumento dice qué archivos proponer en la ventana de guardar: de texto, con la terminación `.txt` [3].

Los valores de los campos se toman en el trabajo del algoritmo igual que los demás, con los métodos `parameterAs…`:

| Campo | Método | Qué devuelve |
|---|---|---|
| `NOTE` | `self.parameterAsString(parameters, "NOTE", context)` | la cadena de la nota, vacía si no se ha escrito nada |
| `REPORT` | `self.parameterAsFileOutput(parameters, "REPORT", context)` | la ruta del archivo del informe |
| `BUILDINGS` | `self.parameterAsVectorLayer(parameters, "BUILDINGS", context)` | la propia capa de edificios: se le puede preguntar de qué archivo viene |

La tercera fila hace falta porque la fuente de objetos, que el algoritmo ya toma para el cálculo, devuelve los objetos pero no dice de qué archivo vienen. La capa, sí [3].

**En pocas palabras:** la nota es un campo de texto `QgsProcessingParameterString`, opcional; el lugar del informe, un campo del archivo de resultado `QgsProcessingParameterFileDestination`; sus valores se toman con los métodos `parameterAsString` y `parameterAsFileOutput`.

## Pieza 4. El algoritmo escribe el informe

¿Cómo sabe una capa cuál es su archivo? Cada capa de QGIS tiene el método `source()`, la dirección de su fuente [3]. En una capa de un GeoPackage, la dirección tiene dos partes separadas por la barra vertical `|`: la ruta del archivo y el nombre de la capa dentro del archivo. Vemos la segunda parte y el nombre del archivo de la primera:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
buildings.source().split("|")[1]
```

```
'layername=residential_buildings'
```

```python
Path(buildings.source().split("|")[0]).name
```

```
'buildings.gpkg'
```

`split("|")` corta la dirección por la barra vertical; `[0]` es la ruta del archivo; `Path(...).name`, solo el nombre del archivo, sin carpetas. Al informe irá el nombre del archivo, no la ruta completa: la ruta contiene el nombre de usuario del ordenador y es distinta para cada uno, y para identificar el archivo bastan el nombre y la suma de comprobación.

Ahora, el texto nuevo del módulo del algoritmo. Hay cambios en seis sitios:

| Dónde, en el módulo | Qué hay de nuevo |
|---|---|
| la descripción del módulo, arriba | una línea: cada ejecución escribe un informe |
| `import` | `datetime`, `hashlib`, `platform`; dos clases de campos: `QgsProcessingParameterFileDestination`, `QgsProcessingParameterString` |
| después de `import` | `TOOL_VERSION` y dos funciones: `sha256_of`, la suma de comprobación de un archivo, y `describe_layer`, la línea del informe sobre una capa |
| `shortHelpString` | una frase sobre el informe |
| `initAlgorithm` | los campos `NOTE` y `REPORT` |
| `processAlgorithm` | tomar la nota, la ruta del informe y la capa de edificios; el resultado, a la variable `summary`; al final, el paso `# Save`: reunir y escribir el informe; devolver también `REPORT` |

El propio cálculo, el bucle por los edificios, no cambia ni en una línea.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | VS Code, lista de archivos de la izquierda | clic en `linereach_algorithm.py` | el archivo se ha abierto a la derecha |
| 2 | archivo `linereach_algorithm.py` | seleccionar todo el texto: **Cmd+A** en macOS, **Ctrl+A** en Windows y Linux | todo el texto está seleccionado |
| 3 | archivo `linereach_algorithm.py` | pegar en su lugar todo el texto de abajo | el texto nuevo está en el archivo |
| 4 | VS Code | **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux | el punto junto al nombre del archivo en la pestaña ha desaparecido: el archivo está guardado |

```python
"""LineReach algorithm for QGIS Processing: distance from every residential building to the nearest power line.

A module: it defines the algorithm and its provider, and prints nothing.
The calculation uses the core (linereach_core.py) and the QGIS layer module (linereach_qgis.py) next to this file.
Every run writes a run report: what was run, on which files, with which settings.
"""

from datetime import datetime
from pathlib import Path
import hashlib
import platform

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
    QgsProcessingParameterFileDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterString,
    QgsProcessingProvider,
    QgsSpatialIndex,
)
from qgis.PyQt.QtCore import QMetaType

import linereach_core as core
import linereach_qgis

# Version of LineReach as PEP 440 writes it: "0.2.dev0" is the work towards version 0.2.
TOOL_VERSION = "0.2.dev0"
BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"


def sha256_of(path: Path) -> str:
    """The SHA-256 checksum of a file, in letters and digits."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe_layer(layer, count: int) -> str:
    """One line of the run report about an input layer: its name, features, file and the checksum of the file."""
    path = Path(layer.source().split("|")[0])
    if not path.is_file():
        return f"{layer.name()}, {count} features, not saved in a file"
    return f"{layer.name()}, {count} features, file {path.name}, SHA-256 {sha256_of(path)}"


class DistanceToLines(QgsProcessingAlgorithm):
    """For every residential building: the distance to the nearest line of any given layer, its layer and the band."""

    def name(self):
        return "distances"

    def displayName(self):
        return "Distance to power lines"

    def shortHelpString(self):
        return ("For every residential building, the distance in metres from its wall to the nearest line "
                "of any of the given line layers, the name of that layer and the distance band "
                "from config/distance_bands.csv. The distance is measured in the projected CRS of the run. "
                "The run report records the versions, the note on the area and data dates, the input files "
                "with their checksums, the settings and the result.")

    def createInstance(self):
        return DistanceToLines()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "BUILDINGS", "Residential buildings", [Qgis.ProcessingSourceType.VectorPolygon]))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterCrs(
            "CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Buildings with distance and band"))
        self.addParameter(QgsProcessingParameterFileDestination(
            "REPORT", "Run report", "Text files (*.txt)"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        buildings = self.parameterAsSource(parameters, "BUILDINGS", context)
        buildings_layer = self.parameterAsVectorLayer(parameters, "BUILDINGS", context)
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        report_path = self.parameterAsFileOutput(parameters, "REPORT", context)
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
        summary = f"{len(building_bands)} buildings of {total}; buildings by band: {dict(sorted(counts.items()))}"
        feedback.pushInfo(summary)

        # Save
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"buildings: {describe_layer(buildings_layer, total)}",
        ]
        report += [f"lines: {describe_layer(layer, layer.featureCount())}" for layer in line_layers]
        report.append(f"settings: config/distance_bands.csv, SHA-256 {sha256_of(BANDS_FILE)}")
        report.append(f"result: {summary}")
        Path(report_path).write_text("\n".join(report) + "\n", encoding="utf-8")
        return {"OUTPUT": dest_id, "REPORT": report_path}


class LineReachProvider(QgsProcessingProvider):
    """The LineReach group in the Processing Toolbox."""

    def id(self):
        return "linereach"

    def name(self):
        return "LineReach"

    def loadAlgorithms(self):
        self.addAlgorithm(DistanceToLines())
```

Repasamos lo nuevo de arriba abajo.

**`sha256_of(path)`** es la misma suma de comprobación que en la segunda pieza, solo que dentro de una función: ruta del archivo → 64 caracteres. La función hace falta en dos sitios: para las capas y para el archivo de intervalos.

**`describe_layer(layer, count)`** compone la línea del informe sobre una capa de entrada: el nombre de la capa, el número de objetos, el nombre del archivo y su suma de comprobación. El número de objetos llega como argumento aparte: en la capa de edificios contamos los objetos de la fuente, `total`; si la persona ha marcado en la ventana **Selected features only**, es el número de edificios seleccionados, no el de todos. Si la capa no está en un archivo (por ejemplo, una capa temporal en memoria), la comprobación `path.is_file()` lo notará, y en el informe pondrá `not saved in a file`: no hay de qué calcular la suma de comprobación.

**Tomamos los datos.** Tres líneas nuevas: la capa de edificios `buildings_layer`, la nota `note` y la ruta del informe `report_path`.

**Comprobamos el resultado.** La línea del resultado se guarda ahora primero en la variable `summary`: hace falta en el log y en el informe.

**Guardamos.** El informe es la lista de líneas `report`. Cada línea es una f-string con una etiqueta y un valor:
- `self.id()` es la dirección completa del algoritmo, `linereach:distances`: QGIS la compone con el nombre del grupo y el nombre del algoritmo;
- `datetime.now().astimezone().isoformat(timespec='seconds')` es la fecha y la hora de la ejecución en formato ISO 8601, con la zona horaria, hasta el segundo [4];
- `Qgis.version()` y `platform.python_version()` son las versiones de QGIS y de Python [3, 4];
- `note or 'not given'` es la nota, y si está vacía, las palabras `not given`: para `or`, una cadena vacía cuenta como «no», y entonces se toma lo que hay a la derecha;
- `report += [... for layer in line_layers]` añade una línea por cada capa de líneas, tantas como se hayan dado;
- `"\n".join(report)` une las líneas de la lista poniendo entre ellas un salto de línea `\n`;
- `Path(report_path).write_text(..., encoding="utf-8")` escribe el texto en el archivo: es la pareja del conocido `read_text` [4].

Ahora el algoritmo devuelve dos resultados: `{"OUTPUT": dest_id, "REPORT": report_path}`.

**En pocas palabras:** dos funciones, la suma de comprobación y la línea sobre una capa; al final del trabajo, el algoritmo reúne la lista de líneas del informe y la escribe en un archivo; el cálculo no cambia.

## Pieza 5. La ejecución y el informe

El módulo del algoritmo está en la carpeta de la herramienta. Añadimos la carpeta a `sys.path`, tomamos el módulo y comprobamos que es el texto nuevo: tiene versión.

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
linereach_algorithm.TOOL_VERSION
```

```
'0.2.dev0'
```

Registramos el grupo LineReach en el registro y vemos el formulario del algoritmo:

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

El grupo lo guardamos primero en la variable `provider` y después se lo damos al registro. La variable mantiene el grupo mientras QGIS está abierto. Si le damos al registro el grupo sin variable, Python puede descartarlo por innecesario, y entonces la ejecución del algoritmo terminará con el error `Error creating algorithm from createInstance()`. Así se hace en los complementos de QGIS: el grupo se guarda en una variable [9].

```python
algorithm = registry.algorithmById("linereach:distances")
```

```python
[(p.name(), p.description()) for p in algorithm.parameterDefinitions()]
```

```
[('BUILDINGS', 'Residential buildings'), ('LINES', 'Power line layers'), ('CRS', 'Projected CRS of the run'), ('NOTE', 'Area and data dates, for the run report'), ('OUTPUT', 'Buildings with distance and band'), ('REPORT', 'Run report')]
```

Seis campos: los cuatro de antes y dos nuevos.

**La ejecución desde la consola.** Las capas de líneas y la nota:

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

En la nota está el territorio, con el código INE del municipio de Lena, 33033, y las fechas de los datos, las de la tabla de datos de la lección. El informe lo dejamos en la carpeta `output` del proyecto:

```python
report_file = output_folder / "run_report.txt"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(report_file)})
```

El cálculo tarda unos segundos. El algoritmo ha devuelto la ruta del informe, la que le dimos:

```python
result["REPORT"] == str(report_file)
```

```
True
```

Leemos el informe:

```python
print(report_file.read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.2.dev0, algorithm linereach:distances
run: 2026-12-25T20:44:42+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
```

Todo está en su sitio. Nuestra herramienta, versión `0.2.dev0`, y la dirección completa del algoritmo. La hora de la ejecución, que en su caso será otra. QGIS 4.4.0 y Python 3.12.11. La nota sobre el territorio y las fechas. El sistema de coordenadas EPSG:25830. 4183 edificios del archivo `buildings.gpkg`, 57 líneas de la BTN y 132 líneas de OpenStreetMap, las dos capas de `lines.gpkg`, por eso tienen la misma suma. El archivo de intervalos con su suma. Y el resultado: los mismos 53, 175, 395, 950 y 2610 edificios por intervalo que en el log.

Sus sumas de comprobación serán otras y no coincidirán con las nuestras. No es un error. Los archivos `buildings.gpkg` y `lines.gpkg` los han escrito sus propias ejecuciones de los scripts, y un GeoPackage guarda dentro la hora de la última escritura [10]: los edificios y las líneas son los mismos, pero los bytes son distintos en cada ordenador. El archivo de intervalos es texto, y en él cambia la suma hasta lo que no se ve: un espacio al final de una línea u otro carácter de fin de línea. Lo que tiene que coincidir es otra cosa, y lo comprobamos más abajo: las sumas de su informe con las que calcule otro programa sobre esos mismos archivos, y sus dos ejecuciones entre sí.

**La ejecución desde la ventana.**

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS | **Processing → Toolbox** | se ha abierto el panel Processing Toolbox |
| 2 | Processing Toolbox | desplegar el grupo **LineReach** y hacer doble clic en **Distance to power lines** | se ha abierto la ventana del algoritmo; en ella están los campos nuevos **Area and data dates, for the run report [optional]** y, al final del apartado **Outputs**, **Run report** |
| 3 | campo **Residential buildings** | elegir `residential_buildings` | la capa está elegida |
| 4 | campo **Power line layers** | botón **…** a la derecha del campo → marcar `lines_btn` y `lines_osm` → **OK** | en el campo pone `2 input(s) selected` |
| 5 | campo **Area and data dates, for the run report [optional]** | escribir `Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13` | la nota está en el campo |
| 6 | campos **Buildings with distance and band** y **Run report** | no cambiar nada | en el campo de la capa pone `[Create temporary layer]`: la capa será temporal, en memoria; el informe lo dejará QGIS en un archivo de una carpeta temporal |
| 7 | ventana del algoritmo | **Run** | la ventana pasa a la pestaña **Log**; en el log aparece la línea `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}` y, en el apartado **Results**, `REPORT:` y la ruta del archivo `REPORT.txt` en la carpeta temporal de QGIS; la ruta es un enlace, y al hacer clic se abre la carpeta con ese archivo (en nuestro macOS, en el Finder) |

```{figure} ../images/ch07-04-report-fields.png
:alt: La ventana del algoritmo Distance to Power Lines, pestaña Parameters, después del paso 5: el campo Area and data dates, for the run report con la nota escrita y, debajo, el apartado Outputs con los campos Buildings with distance and band y Run report
:width: 80%

La ventana del algoritmo Distance to Power Lines, pestaña Parameters, después del paso 5: el campo Area and data dates, for the run report con la nota escrita y, debajo, el apartado Outputs con los campos Buildings with distance and band y Run report.
```

```{figure} ../images/ch07-04-run-log.png
:alt: La ventana del algoritmo después del paso 7, pestaña Log: los parámetros de la ejecución con la nota `NOTE`, la línea `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}` y, en el apartado Results, `REPORT:` con el enlace al archivo `REPORT.txt` en la carpeta temporal de QGIS
:width: 80%

La ventana del algoritmo después del paso 7, pestaña Log: los parámetros de la ejecución con la nota `NOTE`, la línea `4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}` y, en el apartado Results, `REPORT:` con el enlace al archivo `REPORT.txt` en la carpeta temporal de QGIS.
```

**En pocas palabras:** desde la consola, el informe va adonde le dijimos con la clave `REPORT`; desde la ventana, QGIS lo deja en una carpeta temporal y muestra la ruta en el log; el texto del informe es el mismo.

## Comprobamos el resultado por una segunda vía

**Las sumas, con otro programa.** Las sumas de comprobación del informe las ha calculado Python. Las calculamos con un programa del sistema operativo y comparamos. En nuestro macOS es `shasum`; las órdenes para Linux y Windows están en la tabla que sigue a la respuesta.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | VS Code | **Terminal → New Terminal** | abajo se ha abierto el terminal en la carpeta de la herramienta `linereach` |
| 2 | terminal | escribir la orden de su sistema y pulsar **Enter**; en nuestro caso, en macOS, la orden de abajo | tres líneas: la suma y el nombre del archivo |

```bash
shasum -a 256 ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv
```

```
76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940  ../linereach_lena/output/buildings.gpkg
5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659  ../linereach_lena/output/lines.gpkg
dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97  config/distance_bands.csv
```

```{figure} ../images/ch07-04-shasum.png
:alt: El terminal de VS Code en la carpeta `linereach`: la orden `shasum -a 256` y las tres sumas, las mismas que en el informe
:width: 80%

El terminal de VS Code en la carpeta `linereach`: la orden `shasum -a 256` y las tres sumas, las mismas que en el informe.
```

`-a 256` es el método SHA-256; `../`, la carpeta de arriba, donde la carpeta de trabajo `linereach_lena` está junto a la carpeta de la herramienta. Las tres sumas coinciden con el informe carácter por carácter. Sus sumas serán otras, pero se comparan igual: con las líneas `buildings`, `lines` y `settings` de su informe.

La misma comprobación en los tres sistemas:

| Sistema | Orden en el terminal de VS Code, en la carpeta de la herramienta `linereach` | Comprobado |
|---|---|---|
| macOS | `shasum -a 256 ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv` | por nosotros |
| Linux | `sha256sum ../linereach_lena/output/buildings.gpkg ../linereach_lena/output/lines.gpkg config/distance_bands.csv` [11] | según la documentación; no comprobado en nuestro ordenador |
| Windows, PowerShell | `Get-FileHash ..\linereach_lena\output\buildings.gpkg, ..\linereach_lena\output\lines.gpkg, config\distance_bands.csv` [8] | según la documentación; no comprobado en nuestro ordenador |

`Get-FileHash` calcula SHA-256 por defecto y escribe la suma con letras mayúsculas, de la `A` a la `F` en lugar de `a`–`f` [8]: los caracteres son los mismos, y al comparar no importa que las letras sean mayúsculas o minúsculas.

**Una segunda ejecución, el mismo informe.** Ejecutamos el algoritmo otra vez con los mismos archivos, con el informe en otro archivo, y comparamos los dos informes línea a línea:

```python
second_file = output_folder / "run_report_2.txt"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(second_file)})
```

```python
first = report_file.read_text(encoding="utf-8").splitlines()
```

```python
second = second_file.read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(first, second) if line != other]
```

```
['run']
```

`splitlines()` corta el texto en una lista de líneas. `zip(first, second)` recorre las dos listas por parejas: la primera línea con la primera, la segunda con la segunda. Nos quedamos con las parejas en las que las líneas son distintas e imprimimos la etiqueta de la línea, lo que va antes de los dos puntos. Solo ha cambiado la línea `run`: la hora de la ejecución. Las versiones, los archivos, las sumas, los ajustes y el resultado son los mismos. Eso es lo que significa «ejecución repetida sin cambios».

El módulo del algoritmo ha cambiado: lo anotamos en el historial. En el terminal de VS Code, en la carpeta de la herramienta, primero `git status` y `git diff`, y después las órdenes que ya conocemos:

```
git add linereach_algorithm.py
git commit -m "Run report: versions, note on area and data dates, input files with SHA-256, settings and result"
git push
```

## Dato curioso

Un algoritmo con formulario no solo se puede ejecutar de uno en uno. Con **Processing → Model Designer**, a partir de los algoritmos del panel Processing Toolbox se monta un modelo: una cadena de pasos que se ejecuta como un solo algoritmo y se repite con otros datos de entrada [2]. No cualquier algoritmo puede entrar: tiene que tener las entradas y las salidas conocidas de antemano [2]. El nuestro las tiene, los seis campos del formulario, así que «Distance to power lines» puede ser un paso de una cadena así, por ejemplo después de seleccionar los edificios de un municipio.

## Secretos del programador

**Lo que el código no puede saber, se le pregunta a la persona y se anota tal cual.** El algoritmo no sabrá la fecha de edición de los datos, pero una nota de la persona en el informe es mejor que nada. Y la suma de comprobación a su lado ata la nota a los archivos sin ambigüedad.

**En el informe, el nombre del archivo, no la ruta.** La ruta completa es distinta para cada uno y delata el nombre de usuario del ordenador. Para identificar el archivo bastan el nombre y la suma de comprobación.

**La suma, sobre el archivo entero.** En un archivo GeoPackage con varias capas, la suma es común: si cambia una capa, cambia la suma de todas las capas de ese archivo. Para el informe es lo honesto: el archivo ya no es el mismo.

**La hora, con zona horaria.** `astimezone()` añade a la hora la zona horaria, `+01:00`. Sin zona, «17:07» en Madrid y «17:07» en Londres son momentos distintos.

## Términos nuevos

| Término | Qué significa |
|---|---|
| informe de ejecución | archivo de texto que el algoritmo escribe en cada ejecución: versiones, nota, sistema de coordenadas, archivos de entrada con sus sumas de comprobación, ajustes y resultado; el resultado 6 de la herramienta |
| suma de comprobación, SHA-256 | cadena corta calculada a partir de todos los bytes de un archivo; con SHA-256 tiene 64 caracteres; si cambia un byte, la suma es otra |
| bytes, `b"…"` | el contenido en bruto de un archivo o de un texto, tal como está en el disco; la letra `b` delante de las comillas |
| campo de texto, `QgsProcessingParameterString` | campo del formulario para una cadena que escribe la persona |
| campo del archivo de resultado, `QgsProcessingParameterFileDestination` | campo del formulario: dónde escribirá el algoritmo un archivo |
| versión de la herramienta, `TOOL_VERSION` | el número de versión de LineReach según las reglas de la PEP 440; `0.2.dev0` es el trabajo hacia la versión 0.2 |

## Si algo falla

**`AttributeError: module 'linereach_algorithm' has no attribute 'TOOL_VERSION'`**: Python ha tomado el módulo cargado antes, sin los cambios, o el archivo no está guardado. Guardamos el archivo, cerramos QGIS, volvemos a abrir el proyecto y repetimos `sys.path.append`, `import` y el registro del grupo con `provider`.

**`QgsProcessingException: Unable to execute algorithm` e `Incorrect parameter value for REPORT`**: en `processing.run` falta la clave `REPORT`. El campo del informe es obligatorio: damos la ruta de un archivo.

**`FileNotFoundError: [Errno 2] No such file or directory: …/run_report.txt`**: no existe la carpeta en la que debe ir el informe. El algoritmo no crea carpetas: damos una ruta en una carpeta que exista, por ejemplo `output`.

**`NameError: name 'hashlib' is not defined`**: en la consola no se ha ejecutado `import hashlib`.

**En el informe pone `area and data dates: not given`**: no se ha escrito la nota. El cálculo no cambia por ello, pero el informe pierde el territorio y las fechas de los datos: volvemos a ejecutar con la nota.

**`QgsProcessingException: Error creating algorithm from createInstance()`**: se le dio al registro el grupo sin variable, `registry.addProvider(linereach_algorithm.LineReachProvider())`, y Python lo descartó. Cerramos QGIS, volvemos a abrir el proyecto y registramos el grupo con la variable `provider`.

## Sus datos

**Sus fechas.** Escriba en la nota el territorio y las fechas de sus datos: la fecha de edición del catastro, la fecha de edición del mapa de líneas, la fecha de descarga de OpenStreetMap y, si los tiene, la de los datos de la distribuidora. Dentro de medio año, solo esa línea dirá de qué momento era la imagen.

**Los datos de la distribuidora.** Dé su capa en el campo **Power line layers**. En el informe aparecerá una línea `lines` más, con el nombre de esa capa, su archivo y su suma. Si la capa no está guardada en un archivo, en la línea pondrá `not saved in a file`: guarde la capa en un GeoPackage para que el informe tenga su huella.

**Dos municipios lado a lado.** Ejecute el algoritmo en otro municipio y ponga los dos informes uno junto al otro. Las líneas `tool`, `CRS of the run` y `settings` tienen que coincidir: eso es precisamente «sin cambios».

## Tres preguntas para pensar

1. ¿Por qué hace falta la suma de comprobación en el informe, si ya está el nombre del archivo?

:::{dropdown} Respuesta
El nombre no dice nada del contenido: un archivo con el mismo nombre puede estar en otra carpeta o haber cambiado. La suma cambia si cambia aunque sea un byte, por eso sumas iguales significan archivos iguales.
:::

2. ¿Por qué las capas `lines_btn` y `lines_osm` tienen la misma suma en el informe?

:::{dropdown} Respuesta
Las dos capas están en el mismo archivo, `lines.gpkg`, y la suma se calcula sobre el archivo entero.
:::

3. ¿Por qué la fecha de edición del catastro la escribe la persona y no el algoritmo?

:::{dropdown} Respuesta
Esa fecha no está escrita dentro del archivo de edificios, y el algoritmo no puede saberla. La persona la conoce por la fuente de los datos; el algoritmo pasa la nota al informe tal cual, y la suma de comprobación la ata al archivo.
:::

## Tres ejercicios

1. Calcule en la consola la suma de comprobación del archivo de intervalos con la función del módulo del algoritmo y compárela con la línea `settings` del informe.

:::{dropdown} Respuesta
```python
linereach_algorithm.sha256_of(linereach_algorithm.BANDS_FILE)
```

```
'dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97'
```

La misma suma que en la línea `settings`. La suya puede ser distinta de la nuestra: lo que importa es que la respuesta de la celda coincida con la línea `settings` de su informe.
:::

2. ¿En cuántos edificios se ha encontrado la línea más cercana en la capa de líneas de OpenStreetMap? Tome la capa de resultado de la última ejecución.

:::{dropdown} Respuesta
```python
output = result["OUTPUT"]
```

```python
sum(1 for f in output.getFeatures() if f["line_source"] == "lines_osm")
```

```
1939
```

En 1939 edificios de 4183. Son cifras exploratorias de Lena.
:::

3. ¿En qué intervalo cae un edificio a 100 m justos? Primero según la regla, después con la función del núcleo y el archivo de intervalos del módulo del algoritmo.

:::{dropdown} Respuesta
El límite inferior pertenece al intervalo, y el superior, no. El cuarto intervalo va de 50 a 100 m, sin incluir 100; el quinto empieza en 100 m.

```python
import linereach_core as core
```

```python
core.band_for_distance(100.0, core.read_bands(linereach_algorithm.BANDS_FILE))
```

```
5
```
:::

## Notas y fuentes

1. LineReach, pliego de condiciones `docs/SPEC.md`, versión 0.8: apartado 5 (resultado 6, informe de ejecución); plan de versiones `docs/ROADMAP.md`, versión 0.2 (+ resultado 6). <https://github.com/ElviraGD-lab/linereach>
2. QGIS User Guide: Writing new Processing algorithms as Python scripts <https://docs.qgis.org/4.4/en/docs/user_manual/processing/scripts.html> ; The graphical modeler (Model Designer, qué algoritmos pueden entrar en un modelo) <https://docs.qgis.org/4.4/en/docs/user_manual/processing/modeler.html> (consultado el 25.12.2026).
3. QGIS Python API 4.4: `QgsProcessingParameterString` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterString.html> ; `QgsProcessingParameterFileDestination` <https://qgis.org/pyqgis/4.4/core/QgsProcessingParameterFileDestination.html> ; `QgsProcessingAlgorithm` (`parameterAsString`, `parameterAsFileOutput`, `parameterAsVectorLayer`, `id`) <https://qgis.org/pyqgis/4.4/core/QgsProcessingAlgorithm.html> ; `QgsMapLayer.source` <https://qgis.org/pyqgis/4.4/core/QgsMapLayer.html> ; `Qgis.version` <https://qgis.org/pyqgis/4.4/core/Qgis.html>
4. Python 3.12: `hashlib` <https://docs.python.org/3.12/library/hashlib.html> ; `pathlib.Path.write_text` <https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.write_text> ; `datetime.astimezone`, `isoformat` <https://docs.python.org/3.12/library/datetime.html> ; `platform.python_version` <https://docs.python.org/3.12/library/platform.html#platform.python_version>
5. PEP 440 — Version Identification and Dependency Specification: developmental releases (`X.Y.devN`, van antes que la versión `X.Y`). <https://peps.python.org/pep-0440/>
6. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): apartados 12.1–12.2 (desarrollo en Lena, ejecución sin cambios en Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Las respuestas las obtuvimos el 25.12.2026 en QGIS 4.4.0 (macOS) con las capas del proyecto (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026).
8. Microsoft, PowerShell: `Get-FileHash` (algoritmo por defecto SHA256; el parámetro `-Path` admite varios archivos; la suma se escribe con mayúsculas). <https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash>
9. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: el proveedor se guarda en una variable (`self.provider = Provider()`) y se pasa a `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html> (consultado el 25.12.2026).
10. OGC GeoPackage Encoding Standard, versión 1.4: tabla `gpkg_contents`, columna `last_change`, la hora del último cambio del contenido. <https://www.geopackage.org/spec/> (consultado el 27.12.2026).
11. GNU Coreutils, manual: sha2 utilities (`sha256sum`). <https://www.gnu.org/software/coreutils/manual/html_node/sha2-utilities.html> (consultado el 27.12.2026).
