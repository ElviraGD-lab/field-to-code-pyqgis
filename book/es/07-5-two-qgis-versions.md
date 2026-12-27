---
title: "Un mismo código para QGIS 3.44 y 4.4"
---

## Dónde lo dejamos

La herramienta tiene un algoritmo de Processing, «Distance to power lines». Calcula la distancia de cada edificio residencial a la línea más cercana, la fuente de esa línea y el intervalo de distancia, y al final escribe un informe de ejecución: las versiones, la nota sobre el territorio y las fechas, los archivos de entrada con sus sumas de comprobación, el archivo de intervalos y el resultado. Todo esto lo hemos escrito y comprobado en QGIS 4.4.

Pero la herramienta no es solo para quienes ya se han pasado a QGIS 4. Muchas organizaciones siguen trabajando con QGIS 3.44: es la versión de largo plazo de la serie 3, y se mantiene en el canal de versiones de largo plazo hasta el 26 de marzo de 2027 [2]. Una distribuidora o el servicio 112 bien pueden ejecutar LineReach en 3.44.

Hoy ejecutamos el mismo módulo del algoritmo en QGIS 3.44, sin tocar nada, y comparamos el resultado con QGIS 4.4 edificio por edificio. Si todo coincide, la herramienta tendrá su **versión 0.2**.

Los archivos de la lección. Solo tienen nombre nuevo los archivos que aparecen hoy:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/linereach_algorithm.py` | **módulo del algoritmo** | módulo: el algoritmo de Processing y el grupo LineReach |
| `output/run_report_qgis44.txt`, `output/run_report_qgis344.txt` | **informes de ejecución** | los informes de dos ejecuciones: en QGIS 4.4 y en QGIS 3.44 |
| `output/distances_qgis344.gpkg` | **capa de edificios de QGIS 3.44** | el resultado de la ejecución en QGIS 3.44, guardado en un archivo para compararlo en QGIS 4.4 |
| `linereach/CHANGELOG.md` | **registro de cambios** | las anotaciones de las versiones de la herramienta; hoy recibe la anotación de la versión 0.2 |
| `linereach_lena.qgz` | **proyecto QGIS** | archivo del proyecto en la carpeta de trabajo `linereach_lena` |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. En el pliego de condiciones, la plataforma está escrita así: QGIS 3.44 y 4.x; el desarrollo y la comprobación, en 4.4, y la comprobación también en 3.44, porque es la que usa la mayoría de las organizaciones mientras la serie 4 no entre en el canal de versiones de largo plazo [1].

Según el plan de versiones, la versión 0.2 es el núcleo con pruebas, el mismo cálculo con un solo algoritmo de Processing, los ajustes en archivos, el informe de ejecución y el funcionamiento en QGIS 3.44 y 4.x [1]. Todo, salvo lo último, ya está. Lo último lo comprobamos hoy.

Para LineReach study también importa: el registro exige ejecutar la herramienta en Cabrales sin cambios en el código [6]. Si el código funciona sin tocarlo en dos versiones de QGIS, es una primera confirmación de que no depende del ordenador ni del programa en que se ejecute.

## Preparación

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS 4.4 | cerrar QGIS del todo: **QGIS → Quit QGIS** en macOS, **Project → Exit QGIS** en Windows y Linux | la ventana de QGIS se ha cerrado |
| 2 | Finder en macOS, el menú **Start** en Windows, el menú de aplicaciones en Linux | iniciar QGIS 4.4 como programa, no con doble clic en el archivo del proyecto: cuando en el ordenador hay dos versiones de QGIS, el doble clic puede abrir el proyecto en la otra | se ha abierto QGIS 4.4 con un proyecto vacío |
| 3 | QGIS 4.4 | **Project → Open…** → carpeta de trabajo `linereach_lena` → `linereach_lena.qgz` → **Open** | se ha abierto el proyecto con sus capas |
| 4 | QGIS 4.4 | **Plugins → Python Console** | abajo se ha abierto la consola de Python |

En qué versión estamos lo dice siempre el propio programa: la celda `Qgis.version()` en la consola. Con ella empezamos tanto en QGIS 4.4 como en QGIS 3.44.

**La segunda versión de QGIS.** Nosotros ya tenemos QGIS 3.44 instalado junto a 4.4: las dos versiones pueden convivir en un mismo ordenador, porque tienen carpetas de perfil distintas, `QGIS3` y `QGIS4` [5]. Si no tiene 3.44, se instala desde la página de descargas de QGIS, apartado Long Term Release [8]:

| Sistema | Qué instalar | Cómo iniciar QGIS 3.44 | Comprobado |
|---|---|---|---|
| macOS | el archivo `qgis_ltr_final-3_44_16.dmg`: abrirlo y arrastrar QGIS a la carpeta **Applications** | Finder → **Applications** → doble clic en la aplicación de la versión 3.44 | nosotros tenemos 3.44 y 4.4 instalados uno junto al otro; no hemos comprobado con qué nombre deja la aplicación el instalador actual: en nuestro ordenador la versión 3.44 se llama **QGIS**, y la versión 4.4, **QGIS-final-4_4_0** |
| Windows | el instalador en red `osgeo4w-setup.exe`, pensado para tener varias versiones a la vez: en él, la versión de largo plazo es el paquete `qgis-ltr`, y la última, el paquete `qgis` [8, 9]. También existe el instalador independiente `QGIS-OSGeo4W-3.44.16-1.msi`; la página de descargas no dice si se instala junto a 4.4 | desde el menú **Start** | según la documentación; no comprobado en nuestro ordenador |
| Linux | el paquete `qgis` del repositorio de la versión de largo plazo del proyecto QGIS: `https://qgis.org/debian-ltr` para Debian, `https://qgis.org/ubuntu-ltr` para Ubuntu [9]. El paquete de la última versión se llama igual, y la guía de instalación no dice si pueden estar los dos a la vez | desde el menú de aplicaciones | según la documentación; no comprobado en nuestro ordenador |

El número `16` de los nombres de archivo corresponde a la versión de corrección vigente el día en que consultamos la página; con el tiempo aumenta [8]. Si las dos versiones no pueden convivir en un mismo ordenador, la ejecución en 3.44 se puede hacer en otro, llevando allí las dos carpetas, `linereach_lena` y `linereach`: todo lo que hace falta para la comparación lo guarda la ejecución en 3.44 en archivos de la carpeta `output`, y solo queda traerlos de vuelta.

## Qué queremos saber

Si un mismo módulo del algoritmo funciona en QGIS 3.44 y en 4.4 y da lo mismo en las dos versiones, y qué hay en el código que lo hace posible.

La idea de la lección:

```
linereach_algorithm.py   (one file, no changes)
      |                              |
QGIS 4.4                         QGIS 3.44
Qt 6, PyQt6                      Qt 5, PyQt5
      |                              |
run_report_qgis44.txt            run_report_qgis344.txt
buildings in memory              distances_qgis344.gpkg
      \                              /
       compare in QGIS 4.4:
         report lines that differ
         distance, band, line source of every building
```

El esquema se lee de arriba abajo. Un solo archivo del módulo del algoritmo, sin cambios, se ejecuta en dos programas. En QGIS 4.4, las ventanas están dibujadas con la biblioteca Qt 6, y Python habla con ella a través de PyQt6. En QGIS 3.44, con Qt 5 y PyQt5. Cada ejecución escribe su propio informe; la ejecución en 3.44 guarda además la capa de edificios en un archivo. Después, en QGIS 4.4, comparamos: qué líneas de los dos informes son distintas, y si coinciden en cada edificio la distancia, el intervalo y la fuente de la línea.

Paso a paso:

1. **En qué se diferencia QGIS 3.44 de 4.4 para el código.** Qt 5 y Qt 6.
2. **La regla: Qt, solo a través de `qgis.PyQt`.** Por qué nuestro módulo sobrevivirá al cambio de Qt.
3. **La ejecución en QGIS 3.44.** El mismo módulo, el mismo cálculo.
4. **La comparación de las dos versiones.** Los informes y cada edificio.

La habilidad nueva de la lección es comprobar que la herramienta funciona igual en dos versiones de QGIS. El código de la lección pertenece a la capa QGIS.

La comprobación de la lección: en los 4183 edificios, la distancia, el intervalo y la fuente de la línea coinciden en QGIS 3.44 y en 4.4; en los informes solo difieren las líneas de la hora y de la versión de QGIS.

## Datos de partida

No hay datos nuevos. Trabajamos con las capas del proyecto QGIS en EPSG:25830:

| Capa | De dónde | Atribución |
|---|---|---|
| `residential_buildings` en `output/buildings.gpkg` | catastro, edición del 21.08.2026 | Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21 |
| `lines_btn` en `output/lines.gpkg` | BTN, edición del 26.06.2026 | Obra derivada de BTN 2026 CC-BY 4.0 ign.es |
| `lines_osm` en `output/lines.gpkg` | OpenStreetMap, datos hasta el 13.12.2026 | © OpenStreetMap contributors |

## Pieza 1. En qué se diferencia QGIS 3.44 de 4.4 para el código

Las ventanas de QGIS (botones, campos, menús) están dibujadas con la biblioteca **Qt**. Python habla con Qt a través del paquete **PyQt**. La gran diferencia entre las dos versiones, para quien programa: QGIS 3.44 está construido sobre Qt 5, y QGIS 4.4, sobre Qt 6 [7]. Preguntamos a QGIS 4.4 sobre qué está construido:

```python
Qgis.version()
```

```
'4.4.0-Auckland'
```

La respuesta empieza por `4.4`: estamos en la versión que queríamos. Ahora, Qt:

```python
from qgis.PyQt import QtCore
```

```python
QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR
```

```
('6.12.0', '6.11.3')
```

El primer número es la versión de PyQt; el segundo, la de la propia Qt: la serie 6. La misma pregunta en QGIS 3.44 dará la serie 5; lo veremos en la tercera pieza.

¿Por qué importa? Los paquetes para Qt 5 y para Qt 6 se llaman distinto: `PyQt5` y `PyQt6`. Intentamos tomar en QGIS 4.4 el paquete de la serie 5:

```python
import PyQt5
```

```
ImportError: PyQt5 classes cannot be imported in a QGIS build based on Qt6.
Use PyQt6 or preferably the version independent qgis.PyQt import instead (where available).
```

QGIS 4.4 se niega y él mismo indica la salida: tomar Qt a través de `qgis.PyQt`, que no depende de la versión.

**En pocas palabras:** QGIS 3.44 está construido sobre Qt 5 y PyQt5, y QGIS 4.4, sobre Qt 6 y PyQt6; un código que toma `PyQt5` o `PyQt6` directamente funciona solo en una de las dos.

## Pieza 2. La regla: Qt, solo a través de `qgis.PyQt`

`qgis.PyQt` es un adaptador que trae cada QGIS. Dentro de QGIS 3.44 lleva a PyQt5; dentro de QGIS 4.4, a PyQt6: en el archivo del adaptador, `qgis/PyQt/QtCore.py`, la versión 3.44 tiene la línea `from PyQt5.QtCore import *`, y la 4.4, `from PyQt6.QtCore import *` [3]. El código escribe siempre lo mismo, `from qgis.PyQt.QtCore import ...`, y el paquete que corresponde lo pone el propio QGIS.

Vemos qué toma nuestro módulo del algoritmo de Qt. Abrimos en VS Code el archivo `linereach_algorithm.py` y buscamos la línea:

```python
from qgis.PyQt.QtCore import QMetaType
```

Es el único sitio donde el módulo recurre a Qt, y lo hace a través del adaptador. `QMetaType` hace falta para los tipos de los campos nuevos: `QMetaType.Type.Double`, `QMetaType.Type.QString`, `QMetaType.Type.Int`. En el núcleo no hay Qt en absoluto: el núcleo es Python puro.

Lo segundo que se mira en un cambio de versión es cómo están escritas las **enumeraciones**, es decir, los conjuntos de valores con nombre, como el tipo de capa o el indicador de un índice. Desde el principio las escribimos con su **nombre completo**, con el nombre del conjunto en medio:

| En el módulo | Conjunto | Valor |
|---|---|---|
| `Qgis.ProcessingSourceType.VectorPolygon` | `ProcessingSourceType`, tipo de fuente | capa de polígonos |
| `QgsSpatialIndex.Flag.FlagStoreFeatureGeometries` | `Flag`, indicador del índice | guardar la geometría en el índice |
| `QgsFeatureSink.Flag.FastInsert` | `Flag`, indicador del destino | inserción rápida |
| `QMetaType.Type.Double` | `Type`, tipo de campo | número decimal |

También existe la escritura corta, sin el nombre del conjunto: `QgsSpatialIndex.FlagStoreFeatureGeometries`. No la usamos: el nombre completo funciona en las dos versiones y no depende de que QGIS mantenga o no el corto en el futuro.

Así que, por el código, el módulo debería funcionar en QGIS 3.44 sin cambios. Lo comprobamos ejecutándolo.

**En pocas palabras:** Qt lo tomamos solo a través de `qgis.PyQt`, y las enumeraciones las escribimos con el nombre completo; nuestro módulo está escrito así desde el principio.

## Pieza 3. La ejecución en QGIS 3.44

Primero ejecutamos el algoritmo aquí, en QGIS 4.4, con el informe en un archivo aparte: lo necesitaremos para comparar. El módulo, el grupo, las capas:

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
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
registry = QgsApplication.processingRegistry()
```

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

El grupo lo mantiene la variable `provider`, para que Python no lo descarte [4].

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(output_folder / "run_report_qgis44.txt")})
```

```python
output_44 = result["OUTPUT"]
```

La capa de resultado de QGIS 4.4 queda en memoria con el nombre `output_44`, y el informe, en `output/run_report_qgis44.txt`. QGIS 4.4 no lo cerramos: en él compararemos después.

Ahora, QGIS 3.44.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | Finder en macOS, el menú **Start** en Windows, el menú de aplicaciones en Linux | iniciar QGIS 3.44; en nuestro macOS es un doble clic en **QGIS**, en la carpeta **Applications** (Aplicaciones): así se llama en nuestro ordenador la versión 3.44, y la versión 4.4, **QGIS-final-4_4_0**; en su ordenador los nombres pueden ser otros | se ha abierto QGIS con un proyecto vacío; que es la versión 3.44 lo comprobamos con la primera celda de la consola |
| 2 | QGIS 3.44 | **Project → Open…** → carpeta de trabajo `linereach_lena` → `linereach_lena.qgz` → **Open** | se ha abierto el mismo proyecto; QGIS 3.44 avisa de que el proyecto se guardó con una versión más nueva y de que quizá no se abran todas las capas; es lo esperado: nuestras capas de edificios y de líneas se abren |
| 3 | QGIS 3.44 | **Plugins → Python Console** | abajo se ha abierto la consola de Python de QGIS 3.44 |

El proyecto abierto en 3.44 **no lo guardamos**: está guardado en 4.4, y no tiene sentido guardarlo con la versión antigua.

En la consola de QGIS 3.44, primero, la misma pregunta sobre las versiones:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

La respuesta empieza por `3.44`: se ha abierto el programa que queríamos. Si empezara por `4.4`, sería una segunda copia de QGIS 4.4: se cierra y se inicia la otra aplicación.

```python
from qgis.PyQt import QtCore
```

```python
QtCore.PYQT_VERSION_STR, QtCore.QT_VERSION_STR
```

```
('5.15.10', '5.15.19')
```

La serie 5 de Qt. Y la comprobación en espejo: aquí el que se lleva el rechazo es el paquete de la serie 6:

```python
import PyQt6
```

```
ImportError: PyQt6 classes cannot be imported in a QGIS build based on Qt5.
Use PyQt5 or preferably the version independent qgis.PyQt import instead (where available).
```

Ahora, el mismo módulo del algoritmo, de la misma carpeta de la herramienta, con las mismas líneas que en 4.4:

```python
project = QgsProject.instance()
```

Primero nos aseguramos de que en QGIS 3.44 está abierto precisamente nuestro proyecto: la ruta de la carpeta de la herramienta se calcula a partir de su carpeta.

```python
Path(project.fileName()).name
```

```
'linereach_lena.qgz'
```

Si la respuesta son unas comillas vacías, `''`, el proyecto no está abierto en QGIS 3.44: entonces la carpeta del proyecto también está vacía, y la ruta de la carpeta de la herramienta saldrá mal. Abrimos el proyecto (paso 2 de la tabla de arriba) y repetimos las líneas desde `project = QgsProject.instance()`.

```python
output_folder = Path(project.homePath()) / "output"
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
registry = QgsApplication.processingRegistry()
```

```python
provider = linereach_algorithm.LineReachProvider()
```

```python
registry.addProvider(provider)
```

```
True
```

El módulo se ha cargado y el grupo se ha registrado, en QGIS 3.44, sin tocar nada. Ejecutamos con las mismas capas y la misma nota, pero la capa de resultado la guardamos en un archivo: la memoria de QGIS 3.44 no se ve desde QGIS 4.4.

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": str(output_folder / "distances_qgis344.gpkg"), "REPORT": str(output_folder / "run_report_qgis344.txt")})
```

```python
print((output_folder / "run_report_qgis344.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.2.dev0, algorithm linereach:distances
run: 2026-12-25T22:41:50+01:00
QGIS: 3.44.16-Solothurn
Python: 3.12.11
area and data dates: Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
buildings: residential_buildings, 4183 features, file buildings.gpkg, SHA-256 76c1186792f7a19024d2d9e950e2dd5d0dec2e6d96237cbcfd2d5422cbe85940
lines: lines_btn, 57 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
lines: lines_osm, 132 features, file lines.gpkg, SHA-256 5642f5f222719e5af2e0cf77377737b75a84249c2b5fd69a4f45a1852022e659
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}
```

```{figure} ../images/ch07-05-qgis344-report.png
:alt: La consola de Python de QGIS 3.44 con el informe de ejecución impreso: las líneas desde `LineReach run report` hasta `result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, con la línea `QGIS: 3.44.16-Solothurn`
:width: 80%

La consola de Python de QGIS 3.44 con el informe de ejecución impreso: las líneas desde `LineReach run report` hasta `result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}`, con la línea `QGIS: 3.44.16-Solothurn`.
```

La línea `QGIS` dice `3.44.16-Solothurn`, y lo demás nos resulta conocido: las mismas sumas de los archivos, el mismo resultado de 53, 175, 395, 950 y 2610.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS 3.44 | cerrar QGIS 3.44: **QGIS → Quit QGIS** en macOS, **Project → Exit QGIS** en Windows y Linux; si QGIS pregunta si guardar el proyecto, no guardarlo | QGIS 3.44 se ha cerrado y el proyecto no se ha guardado |

**En pocas palabras:** el módulo del algoritmo, sin cambios, se ha cargado y ha calculado en QGIS 3.44; la capa de resultado ha ido a `distances_qgis344.gpkg`, y el informe, a `run_report_qgis344.txt`.

## Pieza 4. La comparación de las dos versiones

Volvemos a la consola de QGIS 4.4, donde nos esperan `output_44` y el informe de 4.4.

**Los informes.** Leemos los dos informes como listas de líneas y buscamos las líneas que se diferencian:

```python
report_44 = (output_folder / "run_report_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344 = (output_folder / "run_report_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

Solo difieren la hora de la ejecución y la versión de QGIS. La versión de la herramienta, Python, la nota, el sistema de coordenadas, los archivos con sus sumas, el archivo de intervalos y el resultado son los mismos.

**Cada edificio.** El recuento por intervalos ha coincidido, pero que coincida el recuento no significa todavía que haya coincidido cada edificio: dos edificios podrían haberse intercambiado los intervalos. Comparamos edificio por edificio. Abrimos la capa de QGIS 3.44 con `QgsVectorLayer(ruta, nombre de la capa en el proyecto, "ogr")`; `"ogr"` es el método de lectura de los archivos GeoPackage:

```python
layer_344 = QgsVectorLayer(str(output_folder / "distances_qgis344.gpkg"), "qgis344", "ogr")
```

```python
layer_344.featureCount()
```

```
4183
```

Construimos un diccionario: referencia catastral del edificio → su objeto en la capa de 3.44. Con la referencia `localId` buscaremos la pareja de cada edificio:

```python
by_id = {f["localId"]: f for f in layer_344.getFeatures()}
```

La referencia tiene que ser distinta en cada edificio: si dos edificios tuvieran la misma, el diccionario se quedaría solo con el segundo sin avisar, y la comparación quedaría incompleta. Comprobamos que en el diccionario hay tantos edificios como en la capa:

```python
len(by_id)
```

```
4183
```

4183, como en la capa: las referencias no se repiten.

La mayor diferencia de distancias en todos los edificios:

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.0
```

Cero: las distancias coinciden hasta el último decimal. Cuántos edificios han recibido un intervalo distinto y una fuente de línea distinta:

```python
sum(1 for f in output_44.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

```python
sum(1 for f in output_44.getFeatures() if f["line_source"] != by_id[f["localId"]]["line_source"])
```

```
0
```

Ninguno. En los 4183 edificios, QGIS 3.44 y 4.4 han dado la misma distancia, el mismo intervalo y la misma capa de la línea más cercana.

**La versión 0.2.** Todo lo que el plan de versiones promete para la 0.2 ya está, y comprobado [1]. Lo anotamos en tres sitios: en el módulo del algoritmo, en el registro de cambios y en el historial de git.

Primero, el módulo:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | VS Code, archivo `linereach_algorithm.py` | en la línea `TOOL_VERSION = "0.2.dev0"`, cambiar `"0.2.dev0"` por `"0.2"` | la línea: `TOOL_VERSION = "0.2"` |
| 2 | VS Code, la línea de comentario que está encima de `TOOL_VERSION` | sustituir el texto del comentario por `# Version of LineReach as PEP 440 writes it.` | el comentario ya no habla del trabajo hacia la 0.2 |
| 3 | VS Code | **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux | el archivo está guardado |

En el QGIS 4.4 abierto, este cambio todavía no se nota: el módulo del algoritmo ya está cargado, y Python recuerda el módulo cargado antes. El informe pondrá `tool: LineReach 0.2` solo después de reiniciar QGIS, cuando el módulo se cargue de nuevo. Ahora no reiniciamos QGIS: las variables de la consola todavía hacen falta para los ejercicios.

Ahora, el registro de cambios. El archivo `CHANGELOG.md` de la carpeta de la herramienta ya existe, con la anotación de la versión 0.1. Lo abrimos en VS Code y, entre la línea `# Changelog` y la anotación `## 0.1, …`, escribimos la anotación de la versión 0.2: en el registro, lo nuevo va arriba:

```markdown
## 0.2, <date>

The second version. It is not a release: the first release, with a DOI, is planned for 1.0. The core in plain Python with tests; the calculation of distance and band as one Processing algorithm, "Distance to power lines", with any number of line layers (the open maps, the network operator's data or both), settings in files and a run report (output 6). The same module runs unchanged in QGIS 3.44.16 and 4.4.0; checked on Lena: on all 4183 residential buildings the distance, the band and the line source are identical in both, and the two run reports differ only in the time of the run and the version of QGIS.
```

En lugar de `<date>` escribimos, en inglés, el día en que se hizo la comparación de las dos versiones; el nuestro es `25 December 2026`. La anotación dice que la versión 0.2 todavía no es una publicación; qué incluye: el núcleo en Python puro con pruebas, el cálculo de la distancia y del intervalo con un solo algoritmo de Processing y cualquier número de capas de líneas, los ajustes en archivos y el informe de ejecución; y qué se ha comprobado hoy: un mismo módulo, sin cambios, funciona en QGIS 3.44.16 y 4.4.0, en los 4183 edificios residenciales de Lena coinciden la distancia, el intervalo y la fuente de la línea, y los informes solo difieren en la hora y en la versión de QGIS. Si sus versiones de QGIS o su número de edificios son otros, se escriben los suyos.

Junto con el registro de cambios actualizamos la descripción de la herramienta. En `README.md`, en el apartado `## Status`, sustituimos entero su único párrafo. Ahora empieza por `Version 0.1 is complete`. El párrafo nuevo:

```markdown
Version 0.2 is complete (<date>, `CHANGELOG.md`): the distance and band of every residential building as one Processing algorithm with a run report, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

En lugar de `<date>` escribimos la misma fecha que en el título de la anotación de la versión 0.2.

Guardamos los dos archivos y anotamos la versión en el historial. En el terminal de VS Code, en la carpeta de la herramienta, primero `git status` y `git diff`, y después:

```
git add linereach_algorithm.py CHANGELOG.md README.md
git commit -m "Version 0.2: the same module runs in QGIS 3.44 and 4.4"
git push
```

**En pocas palabras:** en los dos informes solo difieren la hora y la versión de QGIS; en cada uno de los 4183 edificios, la distancia, el intervalo y la fuente de la línea son iguales en las dos versiones: la herramienta tiene la versión 0.2, anotada en el módulo, en el registro de cambios y en el historial de git.

## Comprobamos el resultado por una segunda vía

Ya lo hemos comprobado por dos vías independientes. Los informes de ejecución comparan lo que el propio algoritmo ha anotado sobre las entradas y el resultado: los mismos archivos, las mismas sumas, el mismo recuento por intervalos. La comparación por `localId` va por fuera de los informes, directamente sobre las capas, edificio por edificio. Las dos vías han dado lo mismo: la diferencia está solo en la hora y en la versión de QGIS. Como comprobación adicional, el número de edificios del primer intervalo en la capa de 3.44, el primer ejercicio de la lección: 53, como en los dos informes.

## Dato curioso

QGIS 4.4 pasará a ser la versión de largo plazo el 26 de marzo de 2027, ya como 4.4.4 [2]. Hasta ese día, en el canal de versiones de largo plazo sigue la 3.44; por eso comprobamos las dos. Cuando 4.4 ocupe su lugar, la comprobación en 3.44 hará falta cada vez menos, pero no hará daño: la regla «Qt a través de `qgis.PyQt`» funciona en las dos.

## Secretos del programador

**Comprobar en la versión que tiene el usuario.** Nosotros escribimos en 4.4, pero el usuario ejecutará en la que tenga instalada. Una pasada en la versión de largo plazo anterior detecta lo que no se ve en la nueva.

**No comparar solo el resultado global.** Que coincidan 53, 175, 395, 950 y 2610 no demuestra todavía que haya coincidido cada edificio. La comparación por una clave, `localId`, sí lo demuestra.

**Un proyecto, en la versión antigua, solo se lee.** El proyecto está guardado en 4.4; en 3.44 lo abrimos, calculamos y lo cerramos sin guardar, para que en el archivo del proyecto no cambie nada.

## Términos nuevos

| Término | Qué significa |
|---|---|
| Qt | la biblioteca con la que están dibujadas las ventanas de QGIS; en QGIS 3.44, Qt 5; en QGIS 4.4, Qt 6 |
| PyQt | el paquete a través del cual Python trabaja con Qt: `PyQt5` para Qt 5, `PyQt6` para Qt 6 |
| `qgis.PyQt` | el adaptador de QGIS: en cada versión lleva a su PyQt; el código de la herramienta toma Qt solo a través de él |
| enumeración | conjunto de valores con nombre, como el tipo de fuente o el indicador de un índice; la escribimos con su nombre completo, con el nombre del conjunto: `QgsFeatureSink.Flag.FastInsert` |

## Si algo falla

**`ImportError: PyQt5 classes cannot be imported in a QGIS build based on Qt6.`** (o lo mismo con `PyQt6` en QGIS 3.44): en algún sitio del código se toma Qt directamente. Cambiamos `from PyQt5...` o `from PyQt6...` por `from qgis.PyQt...`.

**`QgsProcessingException: Error creating algorithm from createInstance()`**: se le dio al registro el grupo sin variable. Cerramos QGIS, volvemos a abrir el proyecto y registramos el grupo con `provider`.

**`ModuleNotFoundError: No module named 'linereach_algorithm'` en QGIS 3.44**: en QGIS 3.44 no está abierto el proyecto. Sin proyecto, `project.homePath()` está vacío, y `tool_folder` no apunta a la carpeta de la herramienta, sino simplemente a la palabra `linereach`. La comprobación: `Path(project.fileName()).name` responde `''`. Abrimos el proyecto con **Project → Open…** y repetimos las líneas desde `project = QgsProject.instance()`.

**`KeyError` en la comparación de los edificios**: en la capa de 3.44 no hay ningún edificio con ese `localId`: es decir, las ejecuciones se hicieron con capas de edificios distintas. Miramos la línea `buildings` en los dos informes: las sumas de los archivos tienen que coincidir.

## Sus datos

**Su versión de QGIS.** Si tiene instalada otra versión de largo plazo de la serie 3, ejecute el algoritmo en ella y compare el informe y los edificios de la misma manera. Si algo no se carga, el mensaje de error indicará qué línea no toma Qt a través de `qgis.PyQt`.

## Tres preguntas para pensar

1. ¿Por qué en el código de la herramienta no se puede escribir `from PyQt6.QtCore import QMetaType`?

:::{dropdown} Respuesta
En QGIS 3.44 no existe el paquete PyQt6, porque está construido sobre Qt 5 y PyQt5, y esa línea detendría el módulo. `from qgis.PyQt.QtCore import QMetaType` funciona en las dos: el paquete que corresponde lo pone el propio QGIS.
:::

2. ¿Por qué no basta con que el recuento por intervalos haya coincidido en las dos versiones?

:::{dropdown} Respuesta
El recuento son cinco números para 4183 edificios. Dos edificios podrían haberse intercambiado los intervalos, y el recuento seguiría igual. La comparación por `localId` comprueba cada edificio.
:::

3. ¿Por qué la capa de resultado la guardamos en un archivo en QGIS 3.44 y la dejamos en memoria en QGIS 4.4?

:::{dropdown} Respuesta
Una capa temporal vive en la memoria del programa que la ha creado. QGIS 4.4 no ve la memoria de QGIS 3.44, pero sí ve un archivo.
:::

## Tres ejercicios

1. ¿Cuántos edificios del primer intervalo, a menos de 10 m, hay en la capa de QGIS 3.44?

:::{dropdown} Respuesta
```python
sum(1 for f in layer_344.getFeatures() if f["band"] == 1)
```

```
53
```
:::

2. ¿Qué versión de Python tiene QGIS 4.4? Compare la respuesta con la línea `Python` del informe de QGIS 3.44.

:::{dropdown} Respuesta
```python
import platform
```

```python
platform.python_version()
```

```
'3.12.11'
```

La misma que en el informe de 3.44: estas dos compilaciones de QGIS para macOS llevan el mismo Python. Por eso, en nuestro caso, la diferencia entre las versiones está solo en Qt.
:::

3. ¿Cuántos edificios de la capa de QGIS 3.44 han encontrado la línea más cercana en la capa BTN?

:::{dropdown} Respuesta
```python
sum(1 for f in layer_344.getFeatures() if f["line_source"] == "lines_btn")
```

```
2244
```

2244 de 4183; los otros 1939, en la capa de OpenStreetMap. Son cifras exploratorias de Lena.
:::

## Notas y fuentes

1. LineReach, pliego de condiciones `docs/SPEC.md`, versión 0.8: apartado 8 (plataforma: QGIS 3.44 y 4.x); plan de versiones `docs/ROADMAP.md`, versión 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Roadmap: QGIS 4.4, primera versión de largo plazo de la serie 4, entrada en el canal de versiones de largo plazo el 26.03.2027 (4.4.4); hasta entonces, la 3.44. <https://qgis.org/resources/roadmap/>
3. QGIS 4.4.0 y QGIS 3.44.16: el archivo del adaptador `qgis/PyQt/QtCore.py` en los programas instalados (`from PyQt6.QtCore import *` y `from PyQt5.QtCore import *`); el mismo código en el repositorio de QGIS <https://github.com/qgis/QGIS/tree/master/python/PyQt> (consultado el 25.12.2026).
4. QGIS 4.4, PyQGIS Developer Cookbook, Writing a Processing plugin: el proveedor se guarda en una variable y se pasa a `addProvider`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/processing.html>
5. QGIS Python API, clase `QgsUserProfileManager` (perfiles de usuario). <https://qgis.org/pyqgis/4.4/core/QgsUserProfileManager.html> ; las carpetas `QGIS3` y `QGIS4` en `~/Library/Application Support/QGIS/`, en nuestro macOS.
6. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): apartados 12.1–12.2 (desarrollo en Lena, ejecución sin cambios en Cabrales). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Las respuestas las obtuvimos el 25.12.2026 en QGIS 4.4.0 y QGIS 3.44.16 (macOS) con las capas del proyecto (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026). Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
8. QGIS, página de descargas: Long Term Release 3.44.16, archivos `qgis_ltr_final-3_44_16.dmg` (macOS) y `QGIS-OSGeo4W-3.44.16-1.msi` (Windows); el instalador en red de OSGeo4W, `osgeo4w-setup.exe`, permite tener varias versiones en el ordenador. <https://qgis.org/download/> (consultado el 27.12.2026).
9. QGIS, guía de instalación: OSGeo4W, paquetes `qgis` y `qgis-ltr`, varias versiones en paralelo; Debian y Ubuntu, repositorios `https://qgis.org/debian-ltr` y `https://qgis.org/ubuntu-ltr`, paquete `qgis`. <https://qgis.org/resources/installation-guide/> (consultado el 27.12.2026).
