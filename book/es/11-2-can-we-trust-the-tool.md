---
title: "¿Se le puede creer a la herramienta?"
---

## Dónde lo dejamos

La herramienta LineReach está en la versión 0.4: el complemento se instala desde un archivo ZIP, y una sola ejecución del algoritmo **All results for one municipality** da los seis resultados del pliego de condiciones. Las pruebas del núcleo se lanzan solas después de cada envío del historial a GitHub.

Antes del primer cálculo anotamos en las reglas de comprobación de la herramienta, el archivo `CHECKS.md`, seis comprobaciones [1]. Cuatro de ellas comprueban el cálculo en Lena, y hoy las terminamos. Después, el código del cálculo se congela: se le pone la etiqueta de una versión, y a partir de ahí no cambia.

Los archivos de la lección. Hay tres nombres nuevos:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena/data/59525.csv` | **tabla del censo** | archivo nuevo: las viviendas por municipios de España, censo del INE de 2021 |
| `linereach_lena/scripts/11_02_checks.py` | **script de las tres comprobaciones** | script nuevo: las viviendas, el tiempo y las distancias por clase de tensión |
| `linereach_lena/scripts/11_02_robustness.py` | **script de robustez** | script nuevo: cuatro ejecuciones con los ajustes cambiados |

Los archivos que modificamos hoy:

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| módulo del algoritmo general `linereach/linereach_municipality.py` | una comprobación de la entrada | pieza 1 |
| archivo de descripción del complemento `linereach/metadata.txt` | el número de versión | pieza 1 |
| reglas de comprobación `linereach/CHECKS.md` | una entrada | pieza 4 |
| ajustes de las comprobaciones `linereach/config/checks.csv` | cuatro filas | pieza 4 |
| registro de datos `linereach/docs/DATA.md` | el censo del INE y una celda | pieza 6 |
| pliego de condiciones `linereach/docs/SPEC.md` | dos celdas de la tabla de resultados | pieza 6 |
| registro de cambios `linereach/CHANGELOG.md` | un apartado nuevo | pieza 6 |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. Según el plan de versiones, la versión siguiente, la 0.9, son las comprobaciones: cada comprobación de `CHECKS.md` está hecha y descrita, entre ellas la ejecución en un segundo municipio, Cabrales, sin cambiar ni una línea de código [1].

De ahí sale el orden que anotamos ya en el plan del estudio [2]: la herramienta se construye y se ajusta solo en Lena; el desarrollo termina con una versión etiquetada; y solo esa versión se ejecuta en Cabrales. Hoy llegamos hasta la etiqueta.

## Preparación

**QGIS 4.4** está abierto con el proyecto `linereach_lena.qgz`, y la consola de Python, abierta.

**VS Code** está abierto con la carpeta de la herramienta `linereach`, el terminal en esa carpeta, y la carpeta, limpia:

```
git status
```

En la respuesta aparece `nothing to commit, working tree clean`.

**En la carpeta del proyecto están** `output/travel_time_check.csv` (30 pares «parque de bomberos – edificio» con el tiempo de openrouteservice) y la capa `check_sample` (100 edificios de la comprobación de distancias, con la distancia medida sobre la ortofoto).

## Qué queremos saber

Si podemos creer las cifras de la herramienta en Lena, y qué cambiaría en la respuesta si nuestras propias elecciones hubieran sido un poco distintas.

Las seis comprobaciones y su estado:

| Comprobación | Qué comparamos | Estado |
|---|---|---|
| Distances, distancias | 100 edificios sobre la ortofoto | hecha; hoy añadimos el desglose por clase de tensión |
| Totals, sumas | las viviendas por parroquias y por edificios | hecha |
| Dwellings, viviendas | el Catastro y el censo del INE | **hoy** |
| Travel time, tiempo | rutas a mano y openrouteservice | hecha; hoy la repetimos sobre la versión que congelamos |
| Robustness, robustez | otros límites de los intervalos y otras velocidades | **hoy** |
| Portability, portabilidad | Cabrales sin cambiar el código | después de la etiqueta |

La idea de la lección:

```
   the tool, version 0.4.1  ----->  one run on Lena (output/lena_checks)
                                        |
        +-------------------+-----------+-----------+----------------------+
        v                   v                       v                      v
   dwellings           travel time            distances by           robustness:
   cadastre vs INE     the same 30 pairs      voltage class          4 more runs, one
                                                                     settings file changed
        |                   |                       |                      |
        +-------------------+-----------+-----------+----------------------+
                                        v
                         results written down  ->  git tag v0.4.1
```

El esquema se lee de arriba abajo. Hacemos un cambio pequeño en la herramienta, la ejecutamos en Lena, sobre los resultados de esa ejecución hacemos las comprobaciones, anotamos el resultado y ponemos la etiqueta.

Seis piezas:

1. **La comprobación a la entrada y la versión 0.4.1.**
2. **La ejecución de la versión que congelamos.**
3. **Tres comprobaciones en un solo script.**
4. **La robustez: primero, la regla.**
5. **La robustez: cuatro ejecuciones.**
6. **Los documentos y la etiqueta de la versión.**

La comprobación de la lección: el número de viviendas del script coincide con la suma calculada en la consola y con la fila de la tabla del censo; después del script de robustez, los ajustes del complemento son los mismos que en la carpeta de la herramienta.

## Datos de partida

La fuente nueva es una sola: el censo de población y viviendas de 2021 del Instituto Nacional de Estadística de España, el INE. La tabla «Total viviendas familiares convencionales por tipo de vivienda», del apartado de resultados municipales, da para cada municipio de España tres cifras: todas las viviendas familiares convencionales y, de ellas, las principales y las no principales [3]. Los datos del censo se refieren al 1 de enero de 2021.

Las condiciones de uso las leemos antes de descargar. En el aviso legal de la web del INE, en el apartado «Reutilización de la información contenida en este sitio web», se dice: la información estadística del INE se difunde con la licencia CC BY 4.0; la atribución tiene dos fórmulas, una para la tabla tal como está y otra para los datos elaborados [4]. Nosotros elaboramos los datos, así que nuestra atribución es «Elaboración propia con datos extraídos del sitio web del INE: www.ine.es».

Descargamos con el navegador. En la barra de direcciones pegamos la dirección del archivo:

```
https://www.ine.es/jaxi/files/tpx/es/csv_bdsc/59525.csv?nocab=1
```

El archivo lo guardamos con el nombre `59525.csv` en la carpeta `linereach_lena/data`. El tamaño del archivo, en nuestro caso, es de 1 356 480 bytes (descargado el 29.12.2026). Dentro hay texto normal: los valores van separados por punto y coma, y en los números el punto separa los miles.

Los demás datos son los mismos de antes: los edificios del Catastro (edición del 21.08.2026), las líneas de la BTN (edición del 26.06.2026) y de OpenStreetMap (datos hasta el 13.12.2026), las carreteras de OpenStreetMap y nuestra tabla de parques de bomberos.

## Pieza 1. La comprobación a la entrada y la versión 0.4.1

El algoritmo general tiene un punto débil. Los dos ráster de la cuadrícula los escribe con el algoritmo `gdal:rasterize`, y ese algoritmo lo trae a QGIS el complemento **Processing**. Si el complemento Processing está desactivado, la ejecución llega a escribir tres capas y solo después se detiene con el error `Algorithm gdal:rasterize not found`. Una buena herramienta comprueba la entrada antes del cálculo y dice qué hay que arreglar.

Preguntarle a QGIS si tiene un algoritmo se puede hacer con una sola línea. En la consola:

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is not None
```

```
True
```

`QgsApplication.processingRegistry()` es la lista de todos los algoritmos de Processing que QGIS conoce en este momento. Su método `algorithmById` recibe el nombre de un algoritmo y devuelve el propio algoritmo o, si no existe, `None`. En nuestro caso el complemento Processing está activado, y por eso la respuesta es `True`.

**Cambio: el módulo del algoritmo general.** Abrimos `linereach/linereach_municipality.py`. Hay dos cambios.

**La primera: un nombre en la lista de importación.**

*Para qué.* El módulo todavía no conoce el nombre `QgsApplication`.

*Dónde.* El comienzo del archivo, la lista `from qgis.core import (`.

Antes:

```python
from qgis.core import (
    Qgis,
    QgsProcessingAlgorithm,
```

Después:

```python
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsProcessingAlgorithm,
```

*Qué ha cambiado.* Una línea nueva, `    QgsApplication,`, con cuatro espacios al principio, como las de al lado.

**La segunda: la comprobación en sí.**

*Para qué.* Detenerse antes del cálculo y decir qué hay que activar.

*Dónde.* El método `processAlgorithm`, el paso `# Check the input`, antes de la primera comprobación.

Antes:

```python
        # Check the input
        if crs.isGeographic():
```

Después:

```python
        # Check the input
        if QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is None:
            raise QgsProcessingException("the algorithm gdal:rasterize is missing: switch on the plugin Processing "
                                         "(Plugins > Manage and Install Plugins > Installed) and run again")
        if crs.isGeographic():
```

*Qué ha cambiado.* Tres líneas nuevas entre el comentario y la comprobación anterior. La sangría de `if` es de ocho espacios, y la de `raise`, de doce. El mensaje es largo y está escrito en dos trozos entre comillas seguidos: Python une esos trozos en una sola línea.

**Cambio: el archivo de descripción del complemento.** Abrimos `linereach/metadata.txt`.

*Para qué.* El código ha cambiado, así que tiene que tener su propio número. El cálculo no ha cambiado; se ha añadido una comprobación de la entrada, y por eso cambia la tercera cifra: 0.4.1. Este número entrará en cada informe de ejecución.

Antes:

```ini
version=0.4
```

Después:

```ini
version=0.4.1
```

Guardamos los dos archivos. Las pruebas del núcleo, en el terminal de VS Code:

```
python3 -m unittest discover -s tests
```

La última línea de la respuesta:

```
OK
```

Lo anotamos en el historial, lo enviamos y montamos el archivo ZIP del complemento. Antes, el `linereach.zip` anterior lo apartamos en `output/archive`, añadiéndole la fecha al nombre.

```
git add linereach_municipality.py metadata.txt
git commit -m "The run stops at its start when gdal:rasterize is missing; version 0.4.1"
git push
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

En QGIS: **Plugins → Manage and Install Plugins → Install from ZIP**, y elegimos el `linereach.zip` nuevo. En la consola:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.1'
```

Si la comprobación nueva funciona, lo veremos al final de la pieza siguiente: para ejecutar el algoritmo hacen falta todas sus entradas, y precisamente allí las preparamos.

**En pocas palabras:** la comprobación de la entrada va antes del cálculo; la versión de la herramienta es la 0.4.1.

## Pieza 2. La ejecución de la versión que congelamos

Todas las comprobaciones de hoy se apoyan en una sola ejecución de esta versión. En la consola de QGIS preparamos lo mismo que necesita el algoritmo general: el proyecto, las capas, las carreteras y los parques de bomberos.

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
```

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
folder = home / "output" / "lena_checks"
```

La ejecución. Después de **Enter**, QGIS se quedará congelado alrededor de un minuto:

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13", "FOLDER": str(folder)})
```

Cuatro líneas del informe de ejecución:

```python
[line for line in (home / "output" / "lena_checks" / "run_report.txt").read_text(encoding="utf-8").split("\n") if line.startswith(("tool:", "result: buildings", "result: urgency", "result: line sections"))]
```

```
['tool: LineReach 0.4.1, algorithm linereach:municipality', 'result: buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'result: urgency: class 1: not shown, class 2: not shown, class 3: 184 buildings, 284 dwellings, class 4: 504 buildings, 584 dwellings, class 5: 3456 buildings, 7287 dwellings', 'result: line sections: 1011 of at most 500 m, 219 with buildings near them; buildings near a line: 1573']
```

El informe va firmado con la versión 0.4.1, y las cifras son las mismas que daba la versión 0.4: 4183 edificios; por intervalos, 53, 175, 395, 950 y 2610. Así tiene que ser: el cálculo no lo hemos tocado.

Pero cuatro líneas no son todo el informe. Lo comparamos entero con el informe de la ejecución anterior. Está en la carpeta `output/lena_0_4` desde el día en que obtuvimos por primera vez los seis resultados con una sola ejecución del complemento.

```python
old = (home / "output" / "lena_0_4" / "run_report.txt").read_text(encoding="utf-8").split("\n")
```

```python
new = (home / "output" / "lena_checks" / "run_report.txt").read_text(encoding="utf-8").split("\n")
```

```python
len(old), len(new)
```

```
(28, 28)
```

Hay las mismas líneas. Ahora, los pares de líneas que difieren: `zip` toma una línea de cada informe, y nos quedamos con el par solo si las líneas no son iguales.

```python
[(a, b) for a, b in zip(old, new) if a != b]
```

```
[('tool: LineReach 0.4.dev0, algorithm linereach:municipality', 'tool: LineReach 0.4.1, algorithm linereach:municipality'), ('run: 2026-12-29T01:22:23+01:00', 'run: 2026-12-29T16:16:36+01:00')]
```

Solo difieren dos líneas: la versión y la hora de la ejecución. La ejecución anterior está firmada con `0.4.dev0`: el número 0.4 lo declaramos después de ella. Todo lo demás ha coincidido hasta el último símbolo: los archivos de entrada con sus sumas de comprobación, los ajustes, las cifras de edificios, las clases, los tramos, la cuadrícula, la tabla, la completitud de los mapas. Su hora de ejecución será otra.

**Comprobamos la parada.** Ahora miramos cómo funciona la comprobación nueva de la entrada. Para ello, QGIS no tiene que tener el algoritmo `gdal:rasterize`. Quitamos de la lista de algoritmos todo el grupo GDAL: es justo el que falta cuando el complemento Processing está desactivado.

```python
QgsApplication.processingRegistry().removeProvider("gdal")
```

```
True
```

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is None
```

```
True
```

El algoritmo ya no está. Lanzamos el algoritmo general en una carpeta nueva:

```python
stop_folder = home / "output" / "lena_stop"
```

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Lena (INE 33033); stop without gdal:rasterize", "FOLDER": str(stop_folder)})
```

Esta vez QGIS responde enseguida. La respuesta son unas cuantas líneas sobre los archivos por los que pasó el error dentro de QGIS, y la última línea, que es la nuestra:

```
_core.QgsProcessingException: the algorithm gdal:rasterize is missing: switch on the plugin Processing (Plugins > Manage and Install Plugins > Installed) and run again
```

```python
stop_folder.exists()
```

```
False
```

El algoritmo se ha detenido antes del cálculo, ha dicho qué activar y no ha escrito nada: la carpeta no existe.

Devolvemos los algoritmos de GDAL. Cerramos QGIS y volvemos a abrir el proyecto `linereach_lena.qgz`: al arrancar QGIS, el complemento Processing los añade de nuevo. En la consola:

```python
QgsApplication.processingRegistry().algorithmById("gdal:rasterize") is not None
```

```
True
```

Después de reiniciar, la consola está vacía. Dos nombres que nos harán falta luego los volvemos a definir:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

**En pocas palabras:** en la carpeta `output/lena_checks` está la ejecución de la versión 0.4.1, y su informe solo difiere del anterior en la versión y la hora; sin el algoritmo `gdal:rasterize`, la ejecución se detiene enseguida y no escribe nada.

## Pieza 3. Tres comprobaciones en un solo script

Para tres comprobaciones, la regla ya está anotada en `CHECKS.md`, y los umbrales están en `config/checks.csv`. Nos queda calcular. Creamos en la carpeta `linereach_lena/scripts` el archivo `11_02_checks.py`. Lo analizamos por partes; la ejecución es una sola, al final.

**Primera parte: los datos y la entrada.**

```python
# Three checks of CHECKS.md on the run of the version we are about to freeze (folder output/lena_checks):
# dwellings against the census of INE, travel time on the 30 pairs of the travel-time check,
# and the distance check by the voltage class of the nearest BTN line.
# Only totals are printed; nothing about single buildings.
# Data: INE, Censos de Población y Viviendas 2021 (Elaboración propia con datos extraídos del sitio web del INE: www.ine.es);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

INE_CODE = "33033"                               # Lena

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
run_folder = project_folder / "output" / "lena_checks"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {(row["check"], row["parameter"]): float(row["value"]) for row in csv.DictReader(f)}

# Check the input
layers = {}
for name in ["residential_buildings", "check_sample", "buildings_bands", "lines_btn"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
run_buildings = QgsVectorLayer(str(run_folder / "buildings.gpkg"), "run_buildings", "ogr")
if not run_buildings.isValid():
    raise ValueError(f"no buildings.gpkg in {run_folder}: run the plugin first")
```

Aquí lo nuevo es una sola cosa. Los ajustes de las comprobaciones los leemos en un diccionario cuya clave es un par «comprobación, parámetro»: `settings[("dwellings", "max_difference")]` da el umbral de la comprobación de viviendas, 10. Los resultados de la ejecución el script no los toma del proyecto, sino directamente del archivo `output/lena_checks/buildings.gpkg`: `QgsVectorLayer` lo abre como capa, y la capa no se añade al proyecto.

**Segunda parte: las viviendas.**

La pregunta a los datos: ¿hay en los edificios del Catastro tantas viviendas como contó el censo? La respuesta ingenua es «claro que las mismas, son las mismas casas». Pero son dos recuentos distintos. El Catastro registra las viviendas para los impuestos, y nuestra edición es de agosto de 2026. El censo cuenta las viviendas a 1 de enero de 2021 y con sus propias definiciones. Además, del Catastro tomamos solo los edificios residenciales. Por eso no se puede esperar una coincidencia exacta, y la regla dice otra cosa: una diferencia de más del 10 % tiene que estar explicada.

```python
# --- Dwellings: the cadastre against the census
ine_dwellings = None
with open(project_folder / "data" / "59525.csv", newline="", encoding="utf-8-sig") as f:
    for row in csv.reader(f, delimiter=";"):
        if row[1].startswith(INE_CODE + " ") and row[2] == "Total":
            ine_dwellings = int(row[3].replace(".", ""))
if ine_dwellings is None:
    raise ValueError(f"the table of INE has no row for {INE_CODE}")
cadastre_dwellings = sum(b["numberOfDwellings"] or 0 for b in layers["residential_buildings"].getFeatures())
difference = 100 * (cadastre_dwellings - ine_dwellings) / ine_dwellings
limit = settings[("dwellings", "max_difference")]
print(f"dwellings: cadastre {cadastre_dwellings}, INE 2021 {ine_dwellings}, difference {difference:+.1f} %")
print(f"threshold: {limit:.0f} %; the check {'passed' if abs(difference) <= limit else 'failed unless the difference is explained'}")
```

La tabla del censo la leemos línea por línea. En cada línea hay cuatro celdas: `Total Nacional`, el código y el nombre del municipio, el tipo de vivienda y la cifra. La línea que nos hace falta empieza con el código `33033` y un espacio, y tiene el tipo `Total`. La cifra está escrita como `8.156`: quitamos el punto que separa los miles y convertimos el texto en un entero. El archivo se abre con la codificación `utf-8-sig`: al principio del archivo del INE hay un símbolo invisible con el que los programas marcan la codificación, y `utf-8-sig` se lo salta.

**Tercera parte: el tiempo.**

La comprobación del tiempo la hicimos cuando calculamos por primera vez el tiempo de llegada a cada edificio de Lena. Entonces sacamos por sorteo 30 pares «parque de bomberos – edificio», para cada uno pedimos el tiempo al servicio de rutas independiente openrouteservice y guardamos las respuestas en `output/travel_time_check.csv`. La regla de esta comprobación y su resultado están anotados en `CHECKS.md`, en las entradas del 26 de diciembre de 2026 [1]. Después de ella corregimos dos veces el cálculo del tiempo: a las calles peatonales les dimos una velocidad de 10 km/h y empezamos a enganchar cada edificio al nodo más cercano de las carreteras al que llega el parque de bomberos. Por eso repetimos la comparación sobre la versión que congelamos. No hacemos solicitudes nuevas al servicio: los pares son los mismos, el tiempo del servicio está en `output/travel_time_check.csv`, y nuestro tiempo lo tomamos de la ejecución de hoy.

```python
# --- Travel time: the 30 pairs of the check, with the times of this run
minutes_of = {b["localId"]: (b["minutes_day"], b["station_day"]) for b in run_buildings.getFeatures()}
ratios = []
no_route = other_station = changed = 0
with open(project_folder / "output" / "travel_time_check.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        minutes, station = minutes_of[row["localId"]]
        if station != row["station"]:
            other_station += 1
        if abs(minutes - float(row["tool_min"])) > 0.005:
            changed += 1
        if row["ors_min"] == "":
            no_route += 1
        else:
            ratios.append(minutes / float(row["ors_min"]))
max_ratio = settings[("travel_time", "max_ratio")]
outside = sum(1 for ratio in ratios if ratio > max_ratio or ratio < 1 / max_ratio)
print(f"travel time: {len(ratios)} pairs with a route, {no_route} without; another station: {other_station}; time changed: {changed}")
print(f"ratio tool / openrouteservice: minimum {min(ratios):.3f}, median {statistics.median(ratios):.3f}, maximum {max(ratios):.3f}")
print(f"outside 1/{max_ratio:.0f} to {max_ratio:.0f}: {outside}; the check {'not failed' if outside == 0 else 'failed'}")
```

El script cuenta tres cosas que podrían estropear la comparación sin que nos diéramos cuenta: en cuántos pares la herramienta ha elegido ahora otro parque de bomberos, en cuántos ha cambiado el tiempo y cuántos pares se han quedado sin ruta del servicio. La regla de fallo es la de antes: al menos un cociente mayor que 10 o menor que 1/10.

**Cuarta parte: las distancias por clase de tensión.**

La comprobación de las distancias la hicimos cuando la herramienta tuvo sus primeras distancias e intervalos. Entonces sacamos por sorteo 100 edificios residenciales, 20 de cada intervalo, medimos para cada uno la distancia a la línea sobre la ortofoto y la anotamos en la capa `check_sample`. La regla, el desarrollo de la comprobación y la manera de comparar están anotados en `CHECKS.md`, en las entradas del 22 y el 23 de diciembre de 2026 [1]. Comparamos de dos maneras: la principal, con la distancia a la línea de la BTN más próxima; la segunda, con el intervalo que calculó la herramienta. La regla de la comparación exige dar los dos resultados también por clase de tensión de la línea de la BTN más próxima. La clase está anotada en cada línea de la BTN en el campo `tensi_0710`: `01`, menos de 100 kV; `02`, de 100 a 150 kV; `03`, 220 kV; `04`, 400 kV; esos mismos códigos los interpreta la función `voltage_class` de nuestro núcleo.

```python
# --- Distances: both comparisons by the voltage class of the nearest BTN line
index = QgsSpatialIndex(layers["lines_btn"].getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
class_of_line = {line.id(): line["tensi_0710"] for line in layers["lines_btn"].getFeatures()}
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures()}
table = {}                                       # voltage class -> [buildings, confirmed against BTN, confirmed against the tool]
for building in layers["check_sample"].getFeatures():
    geometry = building.geometry()
    nearest = min(index.nearestNeighbor(geometry, 5), key=lambda line_id: index.geometry(line_id).distance(geometry))
    btn_band = core.band_for_distance(index.geometry(nearest).distance(geometry), bands)
    seen = building["seen_distance_m"]
    seen_band = None if seen is None else core.band_for_distance(seen, bands)
    row = table.setdefault(class_of_line[nearest], [0, 0, 0])
    row[0] += 1
    row[1] += int(seen_band is not None and seen_band == btn_band)
    row[2] += int(seen_band is not None and seen_band == tool_band[building["localId"]])

# Check the result
if sum(row[0] for row in table.values()) != 100:
    raise ValueError("the classes do not add up to the 100 buildings of the sample")
print("distances by BTN voltage class: class, buildings, confirmed against BTN, confirmed against the tool")
for voltage_class in sorted(table):
    print(f"  {voltage_class}  {table[voltage_class][0]:3}  {table[voltage_class][1]:3}  {table[voltage_class][2]:3}")
print(f"  all {sum(row[0] for row in table.values()):3}  {sum(row[1] for row in table.values()):3}  {sum(row[2] for row in table.values()):3}")
```

Para cada edificio de la muestra buscamos la línea de la BTN más próxima: el índice espacial da cinco candidatas, y de ellas tomamos aquella a la que la distancia es menor. En el diccionario `table`, cada clase tiene tres contadores: cuántos edificios, cuántos confirmados en la comparación principal y cuántos en la segunda. `int(...)` convierte `True` en 1 y `False` en 0, y por eso el contador solo crece en un edificio confirmado.

Guardamos el archivo. En el editor de la consola de QGIS abrimos `11_02_checks.py` y pulsamos **Run Script**. La respuesta:

```
dwellings: cadastre 8196, INE 2021 8156, difference +0.5 %
threshold: 10 %; the check passed
travel time: 29 pairs with a route, 1 without; another station: 0; time changed: 1
ratio tool / openrouteservice: minimum 0.528, median 0.715, maximum 1.011
outside 1/10 to 10: 0; the check not failed
distances by BTN voltage class: class, buildings, confirmed against BTN, confirmed against the tool
  01   76   59   62
  02    2    1    1
  03    3    3    3
  04   19    7    8
  all 100   70   74
```

La leemos por orden.

**Las viviendas.** 8196 en los edificios residenciales del Catastro frente a 8156 en el censo: una diferencia del +0,5 %, con un umbral del 10 %. La comprobación está superada. Cuarenta viviendas de diferencia, con más de cinco años entre los dos recuentos, no hace falta explicarlas.

**El tiempo.** Los parques son los mismos, el tiempo ha cambiado en un par, y los cocientes son los de antes: de 0,528 a 1,011, con una mediana de 0,715. Nuestro tiempo es más corto que el del servicio casi siempre, como corresponde a un límite inferior. La comprobación no ha fallado.

**Las distancias por clases.** La línea del total repite lo que ya sabíamos: 70 y 74 de 100, con un umbral de 90; la comprobación de distancias no está superada, y la causa está en los mapas de líneas, no en el cálculo. El desglose añade una observación. En las líneas de menos de 100 kV se han confirmado 59 edificios de 76, y en las de 400 kV, 7 de 19. En las clases de 100–150 kV y de 220 kV hay dos y tres edificios: con esas cifras no se puede decir nada, y así lo escribimos.

**En pocas palabras:** las viviendas, superada; el tiempo, no ha fallado; las distancias por clases, dadas.

## Pieza 4. La robustez: primero, la regla

En la herramienta hay muchas elecciones nuestras: los límites de los intervalos de distancia, 10, 25, 50 y 100 m; las velocidades en las carreteras; la tabla de urgencia. La comprobación de robustez pregunta: si hubiéramos elegido un poco distinto, ¿seguiría siendo la misma la respuesta? En `CHECKS.md` está anotada así: un nuevo cálculo con otros límites y otras velocidades; el fallo es que la lista de los tramos de línea más urgentes cambie por completo. También hay un umbral: de los 20 primeros tramos tienen que quedar al menos 10.

Pero la regla no dice qué límites y qué velocidades «otros» tomamos exactamente, ni en qué orden van los tramos. Si eso se decide después del nuevo cálculo, es fácil, sin darse cuenta siquiera, elegir la variante con la que el resultado tiene mejor aspecto. Por eso primero anotamos la regla y la enviamos a GitHub, y solo después calculamos.

Lo que hay que decidir:

1. **El orden de los tramos.** Primero, la clase de urgencia; la 1 es la más urgente. A igual clase, el que tiene más viviendas cerca. A igual número de viviendas, aquel al que se tarda más en llegar.
2. **Qué cambiamos.** Cuatro ejecuciones; en cada una cambia un archivo de ajustes: todos los límites de los intervalos multiplicados por 0,8 (8, 20, 40 y 80 m) y por 1,2 (12, 30, 60 y 120 m); todas las velocidades multiplicadas por 0,8 y por 1,2. La tabla de urgencia no cambia.
3. **Qué contamos.** Para cada ejecución, cuántos de los 20 primeros tramos de la ejecución de partida vuelven a estar entre los 20 primeros.
4. **Qué publicamos.** Solo cuatro cifras. La lista de tramos en sí no se publica: el estudio no elabora una lista de los puntos débiles de la red [2].

Los multiplicadores 0,8 y 1,2 son elección nuestra, y en el archivo de ajustes así constará.

**Cambio: los ajustes de las comprobaciones.** Abrimos `linereach/config/checks.csv`.

*Dónde.* El final del archivo, después de la fila `travel_time,seed,...`. Añadimos cuatro filas; después de la última, una línea vacía, como había.

```csv
robustness,band_factor_low,0.8,times,our choice: every boundary of the distance bands a fifth nearer
robustness,band_factor_high,1.2,times,our choice: every boundary of the distance bands a fifth farther
robustness,speed_factor_low,0.8,times,our choice: every road speed a fifth lower
robustness,speed_factor_high,1.2,times,our choice: every road speed a fifth higher
```

**Cambio: las reglas de comprobación.** Abrimos `linereach/CHECKS.md`.

*Dónde.* El final del archivo, después de la última entrada del apartado `## Changes to these rules`. Añadimos una entrada, en una sola línea:

```markdown
- **29 December 2026.** Robustness: how the recalculation is done, fixed and published before it. The line sections with buildings near them are put in order: by urgency class, the most urgent first; within a class by the number of dwellings near the section, the largest first; then by the longest travel time, the longest first; sections still equal are ordered by the name of their line source and their number. The first 20 are the top-priority sections (`config/checks.csv`, `top_sections`). The run on the municipality is then made four more times, each time with one settings file changed and everything else as it is: every boundary of the distance bands multiplied by 0.8 (8, 20, 40 and 80 m) and by 1.2 (12, 30, 60 and 120 m); every speed of `config/road_speeds.csv` multiplied by 0.8 and by 1.2 (the `maxspeed` values carried by the roads stay as they are). The urgency matrix does not change. For each of the four runs we count how many of the 20 top-priority sections of the unchanged run are again among the first 20. Failure, with the threshold fixed on 16 December 2026: fewer than 10 in any of the four runs. The four counts are reported; the list of sections is not published (registered plan, section 15). The factors 0.8 and 1.2 are our choice (`config/checks.csv`). The recalculation is made on Lena, the exploratory municipality.
```

Guardamos los dos archivos, lo anotamos y lo enviamos:

```
git add CHECKS.md config/checks.csv
git commit -m "Check of robustness: the recalculation fixed before it is made"
git push
```

Ahora la regla tiene una fecha en GitHub, y es anterior al nuevo cálculo.

**En pocas palabras:** el orden de los tramos, las cuatro ejecuciones y lo que se cuenta están anotados y enviados antes del cálculo.

## Pieza 5. La robustez: cuatro ejecuciones

¿Cómo se ejecuta la herramienta con otros ajustes? La herramienta lee los ajustes de la carpeta `config`, que está junto a su código. En el complemento instalado, esa carpeta está dentro del perfil de QGIS. Así que el script hace esto: escribe allí el archivo cambiado, lanza el algoritmo general y devuelve el archivo a su sitio. Y así cuatro veces.

Aquí hay un peligro. Si una ejecución se cae a la mitad, en la carpeta del complemento se quedará el archivo cambiado, y todos los cálculos siguientes irán con límites ajenos, sin que nos enteremos. Para estos casos, Python tiene la palabra `finally`. El bloque `finally` que va después de `try` se ejecuta siempre: cuando todo ha ido bien y cuando dentro de `try` ha habido un error [6]. Ahí ponemos la devolución de los ajustes.

Creamos `linereach_lena/scripts/11_02_robustness.py`.

**Primera parte: los datos y la entrada.**

```python
# The check "Robustness" of CHECKS.md: the run on the municipality with one settings file changed at a time.
# For each of the four runs: how many of the 20 top-priority line sections of the unchanged run (output/lena_checks)
# are again among the first 20. Only the four counts are printed; the list of sections is not shown.
# The settings are changed in the folder of the installed plugin and put back at the end, whatever happens.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Dirección General del Catastro, INSPIRE Buildings; fire stations: our table (data/fire_stations.csv).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open. Four runs: several minutes.

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach                                 # the installed plugin: we need the folder it was installed to

SETTINGS = ["distance_bands.csv", "road_speeds.csv", "urgency_matrix.csv"]

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
plugin_config = Path(linereach.__file__).parent / "config"
base_folder = project_folder / "output" / "lena_checks"
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: float(row["value"]) for row in csv.DictReader(f) if row["check"] == "robustness"}
top_sections = int(settings["top_sections"])
min_kept = int(settings["min_kept"])
layer_of = {name: project.mapLayersByName(name)[0]
            for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
roads = QgsVectorLayer(f"{project_folder / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
stations = QgsVectorLayer(f"{(project_folder / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326",
                          "fire_stations", "delimitedtext")
runs = [("bands_low", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_low"]),
        ("bands_high", "distance_bands.csv", ["from_m", "to_m"], settings["band_factor_high"]),
        ("speeds_low", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_low"]),
        ("speeds_high", "road_speeds.csv", ["speed_kmh"], settings["speed_factor_high"])]

# Check the input
for name in SETTINGS:
    if (plugin_config / name).read_text(encoding="utf-8") != (tool_folder / "config" / name).read_text(encoding="utf-8"):
        raise ValueError(f"{name} of the installed plugin differs from the one in the tool folder")
if not (base_folder / "sections.gpkg").exists():
    raise ValueError(f"no sections.gpkg in {base_folder}: run the plugin first")
for label, name, columns, factor in runs:
    if (project_folder / "output" / "robustness" / label).exists():
        raise ValueError(f"output/robustness/{label} already exists: move it away first")
```

La línea `import linereach` toma el complemento instalado como un paquete normal de Python: QGIS ya lo cargó cuando instalamos el complemento. `linereach.__file__` es la ruta del archivo `__init__.py` del complemento, y `.parent`, su carpeta, en la que está `config`. La lista `runs` son las cuatro ejecuciones: el nombre, el archivo de ajustes, las columnas que multiplicamos y el multiplicador de `checks.csv`.

A la entrada hay tres comprobaciones. Los ajustes del complemento instalado tienen que coincidir con los de la carpeta de la herramienta; si no, no está claro desde dónde contamos. La ejecución de partida tiene que estar en su sitio. Y las carpetas de las cuatro ejecuciones todavía no tienen que existir: el algoritmo general no escribe en una carpeta donde ya hay resultados.

**Segunda parte: dos funciones.**

```python
def first_sections(folder: Path) -> list:
    """The top-priority sections of a run, in the order of CHECKS.md: class, then dwellings, then travel time."""
    layer = QgsVectorLayer(str(folder / "sections.gpkg"), "sections", "ogr")
    rows = [(s["urgency"], -s["dwellings"], -(s["longest_min"] or 0), s["line_source"], s["section"])
            for s in layer.getFeatures() if s["buildings"] > 0]
    rows.sort()
    return [(row[3], row[4]) for row in rows[:top_sections]]


def write_scaled(name: str, columns: list, factor: float) -> None:
    """Writes to the plugin folder the settings file with the given columns multiplied by factor."""
    with open(tool_folder / "config" / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for column in columns:
            if row[column] != "":
                row[column] = f"{float(row[column]) * factor:g}"
    with open(plugin_config / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
```

`first_sections` abre la capa de tramos de la carpeta de una ejecución y se queda con los tramos que tienen edificios cerca. Cada tramo se convierte en un conjunto de cinco valores, en el orden en que queremos ordenarlos. Python compara esos conjuntos de izquierda a derecha: primero la clase de urgencia; a igual clase, el segundo valor; y así sucesivamente. Las viviendas y el tiempo van escritos con un signo menos: la ordenación va de menor a mayor, y nosotros necesitamos que más viviendas y un camino más largo vayan antes. `s["longest_min"] or 0` pone un cero donde no hay tiempo. La función devuelve los 20 primeros tramos, cada uno como un par «fuente de la línea, número de tramo».

`write_scaled` lee el archivo de ajustes de la carpeta de la herramienta, multiplica las columnas que tocan y escribe el resultado en la carpeta del complemento. Una celda vacía (el último intervalo no tiene límite superior) no la toca. La forma `f"{...:g}"` imprime el número sin ceros de sobra: `8`, y no `8.0`.

**Tercera parte: el cálculo.**

```python
# Calculate
base = first_sections(base_folder)
kept = {}
try:
    for label, name, columns, factor in runs:
        write_scaled(name, columns, factor)
        folder = project_folder / "output" / "robustness" / label
        processing.run("linereach:municipality", {
            "BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"],
            "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]],
            "ROADS": roads, "STATIONS": stations, "SERVICE": "SEPA",
            "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830",
            "MARGIN": 20000, "SECTION": 500, "NOTE": f"Lena (INE 33033); robustness, {label}: {name} times {factor:g}",
            "FOLDER": str(folder)})
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
        changed = first_sections(folder)
        kept[label] = sum(1 for section in base if section in changed)
finally:
    for name in SETTINGS:
        (plugin_config / name).write_text((tool_folder / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
```

Dentro de `try` hay un bucle por las cuatro ejecuciones: escribir el archivo cambiado, lanzar el algoritmo en su propia carpeta, devolver el archivo y contar cuántos de los tramos de partida han quedado entre los primeros. En `finally`, los tres archivos de ajustes se copian una vez más de la carpeta de la herramienta a la carpeta del complemento. Si todo ha ido bien, eso no cambia nada. Si una ejecución se ha caído, eso devuelve los ajustes.

**Cuarta parte: el resultado.**

```python
# Check the result
if len(base) != top_sections:
    raise ValueError(f"the unchanged run has only {len(base)} sections with buildings")
for label, name, columns, factor in runs:
    print(f"{label:12} {name:20} times {factor:g}: {kept[label]:2} of {top_sections} stay among the first {top_sections}")
worst = min(kept.values())
print(f"smallest count: {worst}; threshold: at least {min_kept}; the check {'passed' if worst >= min_kept else 'failed'}")
```

Guardamos el archivo, lo abrimos en el editor de la consola y pulsamos **Run Script**. Las cuatro ejecuciones duran alrededor de cinco minutos, y QGIS mientras tanto no responde. La respuesta:

```
bands_low    distance_bands.csv   times 0.8: 16 of 20 stay among the first 20
bands_high   distance_bands.csv   times 1.2: 16 of 20 stay among the first 20
speeds_low   road_speeds.csv      times 0.8: 12 of 20 stay among the first 20
speeds_high  road_speeds.csv      times 1.2: 16 of 20 stay among the first 20
smallest count: 12; threshold: at least 10; the check passed
```

En tres ejecuciones de cuatro siguen en su sitio 16 tramos de 20. En una, la de las velocidades lentas, 12. La cifra más baja es 12, y el umbral, 10: la comprobación está superada.

Por qué las velocidades lentas cambian más el orden se ve en los informes de ejecución:

```python
for label in ["bands_low", "bands_high", "speeds_low", "speeds_high"]:
    report = (home / "output" / "robustness" / label / "run_report.txt").read_text(encoding="utf-8").split("\n")
    print(label, [line[8:] for line in report if line.startswith(("result: buildings", "result: urgency"))])
```

Después de la última línea, dos veces **Enter**.

```
bands_low ['buildings: 4183; by band: {1: 47, 2: 114, 3: 275, 4: 771, 5: 2976}', 'urgency: class 1: not shown, class 2: not shown, class 3: 123 buildings, 220 dwellings, class 4: 341 buildings, 355 dwellings, class 5: 3690 buildings, 7590 dwellings']
bands_high ['buildings: 4183; by band: {1: 70, 2: 230, 3: 513, 4: 1062, 5: 2308}', 'urgency: class 1: not shown, class 2: not shown, class 3: 244 buildings, 345 dwellings, class 4: 631 buildings, 734 dwellings, class 5: 3252 buildings, 7059 dwellings']
speeds_low ['buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'urgency: class 1: 11 buildings, 12 dwellings, class 2: 87 buildings, 167 dwellings, class 3: 243 buildings, 289 dwellings, class 4: 621 buildings, 757 dwellings, class 5: 3221 buildings, 6971 dwellings']
speeds_high ['buildings: 4183; by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}', 'urgency: class 2: 32 buildings, 33 dwellings, class 3: 149 buildings, 251 dwellings, class 4: 404 buildings, 485 dwellings, class 5: 3598 buildings, 7427 dwellings']
```

Cuando cambian los límites, cambia el número de edificios de los intervalos (en el primero, 47 o 70 en lugar de 53), y el orden de los tramos se desplaza moderadamente. Cuando cambian las velocidades, los intervalos siguen siendo los de antes, pero cambia el tiempo. Con velocidades un 20 % más bajas, el tiempo de muchos edificios cruza los límites de la tabla de urgencia, 10, 20 y 30 minutos: en la clase 1 quedan 11 edificios y en la clase 2, 87, mientras que en la ejecución de partida las dos clases suman 39 edificios, y una de ellas tiene menos de cinco. Con velocidades un 20 % más altas, en la clase 1 no queda ni un edificio. Los primeros puestos del orden los ocupan otros tramos.

Qué se deduce de esto. El orden de los tramos es más sensible a la velocidad que a los límites de los intervalos. Nuestro tiempo es un límite inferior: en una tormenta, el vehículo va más despacio que el límite de velocidad. Así que a quien use la lista de tramos le conviene mirarla junto con la ejecución a velocidades reducidas. La herramienta lo permite: las velocidades están en un archivo de ajustes.

**En pocas palabras:** 16, 16, 12 y 16 de 20; la comprobación de robustez está superada; donde peor se sostiene el orden es con las velocidades lentas.

## Comprobamos el resultado por una segunda vía

**Las viviendas.** La suma la calculamos nosotros en la consola, en una sola línea, sin el script:

```python
sum(b["numberOfDwellings"] or 0 for b in project.mapLayersByName("residential_buildings")[0].getFeatures())
```

```
8196
```

Y miramos con nuestros propios ojos las filas de Lena en la tabla del censo:

```python
[line for line in (home / "data" / "59525.csv").read_text(encoding="utf-8-sig").split("\n") if "33033" in line]
```

```
['Total Nacional;33033 Lena;Total;8.156', 'Total Nacional;33033 Lena;Vivienda principal;4.862', 'Total Nacional;33033 Lena;Vivienda no principal;3.294']
```

8196 y 8156: el script ha tomado las mismas cifras. De paso se ve que, de las 8156 viviendas del censo, las principales son 4862, y las no principales, es decir, las vacías y las segundas residencias, 3294. Una vivienda no es lo mismo que la familia que vive en ella.

**Los ajustes, en su sitio.** Después del script de robustez, comparamos los tres archivos del complemento instalado con los de la carpeta de la herramienta:

```python
import linereach
```

```python
tool_folder = home.parent / "linereach"
```

```python
[(Path(linereach.__file__).parent / "config" / name).read_text(encoding="utf-8") == (tool_folder / "config" / name).read_text(encoding="utf-8") for name in ["distance_bands.csv", "road_speeds.csv", "urgency_matrix.csv"]]
```

```
[True, True, True]
```

Los tres archivos han vuelto.

## Pieza 6. Los documentos y la etiqueta de la versión

**Cambio: el registro de datos.** Abrimos `linereach/docs/DATA.md`. Hay cinco cambios: la fuente nueva D7, en cuatro sitios del archivo, y una celda de D8.

*Para qué.* El censo es una fuente nueva, y el registro guarda de cada fuente la licencia, la atribución, las condiciones y la anotación de la descarga. En D8, el servicio openrouteservice, la tabla sigue diciendo que las condiciones están por leer, aunque las leímos el día de las solicitudes.

**La primera.** *Dónde.* La primera línea bajo el título. Antes: `Version 0.9, 2026-12-26.` Después: `Version 0.10, 2026-12-29.`; en lugar de esa fecha, el día del cambio.

**La segunda.** *Dónde.* La tabla `## Sources`, después de la fila `| D6 | Fire stations |`. La fila nueva:

```markdown
| D7 | INE, Censos de Población y Viviendas 2021 | number of dwellings by municipality, the independent count for the check "Dwellings" | INE website, municipal results of the census | CC BY 4.0 |
```

**La tercera.** *Dónde.* La misma tabla, la fila `| D8 | openrouteservice, HeiGIT |`, la última celda.

Antes:

```markdown
terms of use and request limits to be read and recorded before the first request
```

Después:

```markdown
terms of service of HeiGIT, read on 2026-12-26 (Conditions, D8); the travel times received: CC BY-SA 4.0
```

**La cuarta.** *Dónde.* El apartado `## Attribution`, después de la línea `- D5:`; y el apartado `## Conditions`, después de la línea `- **D8.**`. Dos líneas nuevas:

```markdown
- D7: `Elaboración propia con datos extraídos del sitio web del INE: www.ine.es`; the table as it is: `Fuente: Sitio web del INE: www.ine.es`
```

```markdown
- **D7.** Legal notice of the INE website, section "Reutilización de la información contenida en este sitio web", read on 2026-12-29 before the download: statistical information is offered under CC BY 4.0; the source is cited with the formulas above, together with the date of the last update where the original gives one, and nothing may suggest that INE takes part in or supports the reuse.
```

**La quinta.** *Dónde.* La tabla `## Downloads`, después de la fila `| D6 |`. La fila nueva:

```markdown
| D7 | INE, Censo de Población y Viviendas 2021, municipal results, table "Total viviendas familiares convencionales por tipo de vivienda" (`https://www.ine.es/jaxi/Tabla.htm?tpx=59525`); file `59525.csv`, values separated by `;` | 1 January 2021 | 2026-12-29 | 1,356,480 bytes; all the municipalities of Spain, three rows for each (total, main, not main); Lena (33033): 8,156 dwellings; kept in `data/` of the working folder of the municipality, not in this folder |
```

**Cambio: el pliego de condiciones.** Abrimos `linereach/docs/SPEC.md`.

*Para qué.* La tabla de resultados no coincide con lo que la herramienta escribe en realidad: la tabla por parroquias es un archivo CSV, y la cuadrícula, una capa GeoPackage y dos ráster GeoTIFF. El pliego de condiciones es la única descripción de lo que hace la herramienta, así que lo corregimos.

*Dónde.* La primera línea bajo el título: `Version 0.5, 2026-12-28.` → `Version 0.6, 2026-12-29.` Y el apartado `## 5. Outputs`, las filas 3 y 4.

Antes:

```markdown
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoTIFF | municipality, public |
```

Después:

```markdown
| 3 | Table by sub-area | CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoPackage and GeoTIFF | municipality, public |
```

**Cambio: el registro de cambios.** Abrimos `linereach/CHANGELOG.md`.

*Dónde.* Bajo el título `# Changelog`, antes del apartado `## 0.4`. Pegamos el apartado nuevo; después de él, una línea vacía. En lugar de `<date>`, el día en que se hicieron las comprobaciones; en nuestro caso, `29 December 2026`.

```markdown
## Towards 0.9

### <date>
- Version 0.4.1, tag `v0.4.1`: the version with which development on Lena ends. From this tag to version 1.0 the code of the calculation and the settings files do not change.
- Algorithm "All results for one municipality": at the start of the run it checks that the algorithm `gdal:rasterize` is there, and stops with a message that says what to switch on. Until now a run with the Processing plugin switched off stopped at the first raster, after three layers were written. The calculation does not change: for Lena the run report is the same.
- Check "Dwellings" (Lena): 8,196 dwellings in the residential buildings of the cadastre (release of 21 August 2026) against 8,156 in the census of INE (1 January 2021), +0.5 %; threshold 10 %: passed.
- Check "Travel time" with this version, on the 30 pairs drawn on 26 December 2026 and the times received from openrouteservice that day: 29 pairs with a route; ratio of the tool's time to that of openrouteservice from 0.528 to 1.011, median 0.715; none outside 1/10 to 10: not failed.
- Check "Distances" by the voltage class of the nearest BTN line, as the rule of 23 December 2026 asks (buildings, confirmed against BTN, confirmed against the tool): below 100 kV 76, 59, 62; 100 to 150 kV 2, 1, 1; 220 kV 3, 3, 3; 400 kV 19, 7, 8. Two classes hold too few buildings to say anything; near the 400 kV lines 7 of 19 are confirmed.
- Check "Robustness" (Lena), by the rule fixed before the recalculation: of the 20 top-priority line sections, 16 stay among the first 20 with the band boundaries times 0.8, 16 with the boundaries times 1.2, 12 with the road speeds times 0.8 and 16 with the speeds times 1.2. Smallest count 12, threshold 10: passed.
- Documents: data register, INE census (D7) with its licence, attribution and download, the terms of openrouteservice (D8) as read on 26 December 2026; specification, section 5: the table by sub-area is a CSV file, the grid is a GeoPackage layer and two GeoTIFF rasters.
```

Las cifras de las cuatro entradas sobre las comprobaciones son las nuestras, para Lena. Con otros datos, aquí habrá otras.

Guardamos los tres archivos y lo anotamos:

```
git add CHANGELOG.md docs/DATA.md docs/SPEC.md
git commit -m "Checks on Lena reported: dwellings, travel time, distances by voltage class, robustness"
```

**La etiqueta de la versión.** Hasta ahora, una versión era una entrada en el registro de cambios. Ahora necesitamos más: poder señalar una anotación concreta del historial y decir «este código, y ningún otro, es el que se ejecutó en Cabrales». Para eso Git tiene la **etiqueta**, en inglés tag: un nombre asociado a una sola anotación del historial. La anotación con etiqueta se encuentra por el nombre, y no por una ristra de letras y números.

Las etiquetas son de dos tipos. La simple es solo un nombre. La **etiqueta anotada**, annotated tag, se guarda ella misma en el historial como un objeto: en ella constan la fecha, el nombre y el correo de quien la puso, y un mensaje [5]. Necesitamos la segunda: la fecha de la etiqueta forma parte de la prueba de que el código se congeló antes de la ejecución en Cabrales.

```
git tag -a v0.4.1 -m "Version 0.4.1: development on Lena ends here"
```

La opción `-a` pide una etiqueta anotada, y detrás va el nombre de la etiqueta; `-m` es el mensaje. La etiqueta se pone en la última anotación del historial. Lo comprobamos:

```
git tag -n1
```

```
v0.4.1          Version 0.4.1: development on Lena ends here
```

Enviamos el historial y la etiqueta. La etiqueta no se va sola con `git push`; se envía por su nombre:

```
git push
git push origin v0.4.1
```

La respuesta de la segunda orden termina con la línea:

```
 * [new tag]         v0.4.1 -> v0.4.1
```

En GitHub, la etiqueta aparece en la lista de etiquetas del repositorio, **Tags**.

Desde este momento rige la regla que nos pusimos: desde la etiqueta hasta la versión 1.0, el código del cálculo y los archivos de ajustes no cambian. Pueden cambiar los documentos, la descripción del complemento y el empaquetado.

**En pocas palabras:** los resultados de las cuatro comprobaciones están en el registro de cambios; el registro de datos y el pliego de condiciones están puestos de acuerdo con lo que hay; la anotación lleva la etiqueta `v0.4.1`.

## Qué mostramos y qué no

Hacia fuera salen solo los resultados: el número de viviendas del municipio, la distribución de los cocientes de tiempo, los contadores por clase de tensión y las cuatro cifras de robustez. La lista de los tramos más urgentes se queda con quien ha ejecutado la herramienta: el script de robustez no la imprime ni la guarda. Los identificadores de los edificios de `travel_time_check.csv` y de la capa `check_sample` no aparecen en las respuestas de los scripts.

## Dato curioso

El censo de 2021 en España no está hecho como solemos imaginar un censo. Según la descripción del propio INE, la principal novedad metodológica de este censo es que está construido sobre todo a partir de registros administrativos [7]. Para nuestra comprobación es una salvedad importante. Llamamos al censo un recuento independiente, y es independiente en el sentido de que lo hace otra institución, con otro fin y en otra fecha. Pero qué registros concretos están en su base, y si entre ellos está el Catastro, no lo hemos comprobado. Por eso la coincidencia del 0,5 % dice que hemos leído bien el Catastro y que no hemos perdido nada al seleccionar los edificios residenciales. No demuestra que el propio Catastro cuente bien las viviendas.

## Secretos del programador

**La regla antes que el resultado.** Todo lo que se puede elegir de distintas maneras (el umbral, la muestra, el orden, el multiplicador) se anota y se publica antes del cálculo. La fecha de la anotación en GitHub protege después el resultado mejor que cualquier palabra: se ve que la regla no se ajustó al resultado.

**`finally` para todo lo que hay que devolver a su sitio.** Si un script ha cambiado temporalmente un archivo, un ajuste o una carpeta, la devolución se pone en `finally`. Así una ejecución caída no deja detrás una mina.

**La versión en el informe.** El número de versión está en un solo sitio, en `metadata.txt`, y entra en cada informe de ejecución. Por el informe siempre se ve con qué código se obtuvo el resultado, y por la etiqueta ese código se puede sacar del historial.

## Términos nuevos

| Término | Qué significa |
|---|---|
| robustez, *robustness* | la respuesta cambia poco cuando cambian un poco nuestras propias elecciones |
| etiqueta, *tag* | un nombre asociado a una sola anotación del historial de Git |
| etiqueta anotada, *annotated tag* | una etiqueta que guarda la fecha, el autor y un mensaje |
| versión congelada, *frozen version* | una versión con etiqueta cuyo código de cálculo ya no cambia |
| bloque `finally`, *`finally` clause* | la parte de `try` que se ejecuta siempre, haya habido error o no |

## Si algo falla

| Qué vemos | Por qué | Qué hacer |
|---|---|---|
| `the algorithm gdal:rasterize is missing: switch on the plugin Processing ...` | en QGIS está desactivado el complemento Processing | **Plugins → Manage and Install Plugins → Installed**, marcar la casilla de Processing y volver a ejecutar |
| `ValueError: the table of INE has no row for 33033` | en `data` hay otra tabla, o en `INE_CODE` hay otro código | descargar el archivo de la dirección del apartado «Datos de partida»; comprobar el código |
| `ValueError: distance_bands.csv of the installed plugin differs from the one in the tool folder` | está instalado el archivo ZIP de otra anotación del historial, o en la carpeta del complemento ha quedado un archivo cambiado | montar el archivo ZIP a partir de la última anotación e instalarlo de nuevo con **Install from ZIP** |
| `ValueError: output/robustness/bands_low already exists: move it away first` | el script de robustez ya se había ejecutado | apartar la carpeta `output/robustness` en `output/archive`, con la fecha en el nombre |

El primer mensaje lo vemos hoy nosotros mismos, al comprobar la parada. Los otros tres no aparecen hoy: son mensajes de las comprobaciones de la entrada de nuestros scripts.

## Sus datos

- La tabla del censo es una sola para toda España: para otro municipio solo cambia `INE_CODE`.
- Para la comprobación del tiempo hace falta un archivo propio de pares con el tiempo de un servicio de rutas; sin él, hay que quitar la tercera parte del script de comprobaciones.
- El campo de clase de tensión `tensi_0710` lo tienen las líneas de la BTN en toda España. En otro país, las líneas tendrán otro campo y otras clases.
- En el script de robustez cambian los nombres de las capas, el servicio de los parques de bomberos (`SERVICE`), el campo con los nombres de las zonas y el texto `NOTE`. Los multiplicadores se toman de `checks.csv`.

## Tres preguntas para pensar

1. ¿Por qué la regla de robustez la enviamos a GitHub antes del nuevo cálculo, y no junto con el resultado?

:::{dropdown} Respuesta
Porque en la regla había elecciones libres: el orden de los tramos, los multiplicadores, qué contar. Si se hacen después del nuevo cálculo, se puede elegir, incluso sin quererlo, la variante con la que el resultado sale mejor. La fecha de la anotación muestra que la regla apareció antes que las cifras.
:::

2. ¿Para qué hace falta el bloque `finally` en el script de robustez, si los ajustes ya se devuelven después de cada ejecución?

:::{dropdown} Respuesta
La línea de devolución dentro del bucle solo se ejecuta si la ejecución ha llegado hasta el final. Si el algoritmo se detiene con un error, no se llega a ella, y en la carpeta del complemento se queda el archivo cambiado. `finally` se ejecuta en cualquier caso.
:::

3. La comprobación de viviendas está superada con una diferencia del 0,5 %. ¿Qué confirma exactamente?

:::{dropdown} Respuesta
Que el número de viviendas que tomamos del Catastro para los edificios residenciales de Lena está cerca de la cifra del censo, publicada de forma independiente; es decir, que hemos leído bien el Catastro y no hemos perdido viviendas al seleccionar. No confirma que en las viviendas viva alguien: según el censo, 3294 de las 8156 viviendas de Lena son no principales.
:::

## Tres ejercicios

1. Calcule en la consola qué proporción de las viviendas de Lena son no principales según el censo. Tome las cifras de las filas de la tabla del censo que mostramos en la comprobación.

:::{dropdown} Respuesta
```python
round(100 * 3294 / 8156, 1)
```

```
40.4
```

Alrededor del 40 % de las viviendas de Lena son vacías o segundas residencias.
:::

2. En el archivo `config/distance_bands.csv`, los límites de los intervalos son 10, 25, 50 y 100 m. Sin ejecutar la herramienta, ¿en qué intervalo caerá una casa a 9 m de la línea con los límites de partida y con los límites multiplicados por 0,8?

:::{dropdown} Respuesta
Con los de partida, en el primero (de 0 a 10 m). Con los multiplicados, los límites pasan a ser 8, 20, 40 y 80 m; el límite inferior entra en el intervalo y el superior no: 9 m cae en el segundo (de 8 a 20 m).
:::

3. Escriba en la consola una línea que, a partir de las tuplas `(clase, viviendas)` de tres tramos, `[(2, 14), (1, 3), (2, 30)]`, dé el orden «primero el más urgente; a igual clase, el que tiene más viviendas».

:::{dropdown} Respuesta
```python
sorted([(2, 14), (1, 3), (2, 30)], key=lambda row: (row[0], -row[1]))
```

```
[(1, 3), (2, 30), (2, 14)]
```
:::

## Notas y fuentes

1. LineReach: reglas de comprobación `CHECKS.md`, ajustes de las comprobaciones `config/checks.csv`, plan de versiones `docs/ROADMAP.md`, pliego de condiciones `docs/SPEC.md`, registro de datos `docs/DATA.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registro en OSF: «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», apartados 9 (las comprobaciones), 12 (el orden de trabajo) y 15 (lo que el estudio no hace). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. INE, Censo de Población y Viviendas 2021, Resultados municipales, tabla «Total viviendas familiares convencionales por tipo de vivienda». <https://www.ine.es/jaxi/Tabla.htm?tpx=59525> (consultada y descargada el 29.12.2026). Elaboración propia con datos extraídos del sitio web del INE: www.ine.es
4. INE, Aviso legal, apartado «Reutilización de la información contenida en este sitio web». <https://www.ine.es/dyngs/AYU/index.htm?cid=125> (consultado el 29.12.2026).
5. Git, documentación de la orden `git tag`: las etiquetas anotadas y las simples. <https://git-scm.com/docs/git-tag> (consultado el 29.12.2026).
6. Python, The Python Tutorial, apartado 8.7 «Defining Clean-up Actions». <https://docs.python.org/3/tutorial/errors.html> (consultado el 29.12.2026).
7. INE, metadatos de la operación «Censos de Población y Viviendas». <https://www.ine.es/dynt3/metadatos/RespuestaDatos.html?oper=8> (consultado el 29.12.2026).
8. Las ejecuciones y los cálculos de la lección: QGIS 4.4.0, Python 3.12.11, 29.12.2026; datos: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); los tiempos de las rutas, © openrouteservice by HeiGIT | Data from OpenStreetMap.
