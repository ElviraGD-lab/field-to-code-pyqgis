---
title: "Las líneas de OpenStreetMap"
---

## Dónde lo dejamos

En el archivo de líneas está la primera capa: las líneas de la BTN en la zona de 1 km alrededor de Lena, 57 objetos y 221,8 km. Es un solo mapa. Decidimos tomar dos, porque no sabemos de antemano si muestran la misma red. El segundo mapa todavía no lo tenemos.

Los archivos y las capas de la lección. Tres nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `zone_1km` | **capa de la zona de 1 km** | el límite de Lena ampliado 1 km |
| `scripts/linereach_core.py` | **núcleo** | nuestras reglas en Python puro; en él está la función `parse_voltage` |
| `output/lines.gpkg` | **archivo de líneas** | archivo de resultados: las líneas de la zona, una capa por fuente |
| `data/asturias-latest.osm.pbf` | **archivo OSM** | nuevo: un extracto de OpenStreetMap para Asturias |
| `scripts/05_02_lines_osm.py` | **script de líneas OSM** | script nuevo: toma las líneas del archivo OSM, deja las que están en la zona y las guarda |
| capa `lines_osm` | **capa de líneas OSM** | capa nueva: las líneas de OpenStreetMap en la zona de 1 km |

## Preparación: el proyecto y el archivo de líneas

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). Las respuestas de esta lección son las nuestras [8]. Preguntamos qué capas hay en el proyecto:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta `zone_1km` y `boundary`.

**Si `zone_1km` no está en la lista**, abrimos en el editor el script de zonas `scripts/04_04_zones.py`, pulsamos **Run Script** y guardamos el proyecto.

## Qué queremos saber

Por dónde pasan, en Lena y en un kilómetro a su alrededor, las líneas aéreas según el mapa de OpenStreetMap, y qué sabe ese mapa de su tensión.

OpenStreetMap está organizado de otra forma que la BTN. La BTN tenía una capa de líneas eléctricas con un campo de tensión ya hecho. En OpenStreetMap, todas las líneas del mundo están juntas: carreteras, ríos, vallas, tendidos eléctricos. Qué es cada cosa lo dicen las etiquetas: pares «clave y valor» que ponen los mapeadores. Por eso hoy las preguntas son cuatro:

1. Qué hay en el archivo OSM y dónde están en él las etiquetas.
2. Cómo seleccionar por las etiquetas solo las líneas eléctricas aéreas.
3. Cómo sacar la tensión de las etiquetas y qué hacer si no está.
4. Cómo asegurarnos de que el resultado es correcto.

El código nuevo pertenece a la capa de QGIS. El núcleo hoy no lo cambiamos, sino que aplicamos por primera vez una de sus funciones a datos reales.

La comprobación de la lección:
- en el archivo de líneas hay dos capas, `lines_btn` y `lines_osm`;
- la capa `lines_osm` está en EPSG:25830, y ninguna línea se sale de la zona de 1 km;
- la longitud de las líneas dentro del límite de Lena coincide con la cifra del plan registrado del LineReach study o se le acerca: con un extracto de otro día puede haber diferencia.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Todos los objetos de OpenStreetMap en Asturias | OpenStreetMap; el extracto lo prepara Geofabrik | datos hasta el 13.12.2026, 21:20:59 UTC | EPSG:4326 | sitio web de Geofabrik; lo descargamos más abajo |
| Zona de 1 km | capa de la zona de 1 km | nuestro archivo | EPSG:25830 | ya está en el proyecto de QGIS |

La licencia de OpenStreetMap es ODbL 1.0. La atribución está anotada en nuestro registro de datos:

```
© OpenStreetMap contributors
```

### Descargamos el archivo

Abrimos la página del extracto de Asturias: <https://download.geofabrik.de/europe/spain/asturias.html> [1].

En la página nos hacen falta tres cosas:

- el enlace **asturias-latest.osm.pbf**: es el propio archivo, de unos 35 MB;
- la frase que hay a su lado sobre hasta qué momento se han reunido en el archivo los datos de OpenStreetMap. En la página aparece como «… hours ago»: ponemos el ratón sobre esas palabras y el navegador muestra la fecha y la hora exactas. Esa fecha la anotamos: irá al registro de datos;
- el enlace **.md5** junto al archivo: la suma de comprobación con la que comprobaremos lo descargado.

Descargamos el archivo y lo ponemos en la carpeta `data` de la carpeta de trabajo, sin cambiarle el nombre. A este archivo lo llamamos **archivo OSM** hasta el final del libro.

OpenStreetMap se edita todos los días, y Geofabrik vuelve a preparar el extracto cada día. Por eso las cifras de esta lección dependen del día de la descarga. Las nuestras se obtuvieron con datos hasta el 13 de diciembre de 2026. Cada uno tendrá un archivo más reciente, y las cifras pueden variar un poco: no es un error.

### Comprobamos que el archivo ha llegado entero

```python
osm_file = Path(QgsProject.instance().homePath()) / "data" / "asturias-latest.osm.pbf"
```

```python
osm_file.exists()
```

```
True
```

Una suma de comprobación es una cadena corta calculada a partir de todos los bytes del archivo. Si en el archivo cambia aunque sea un byte, la suma sale distinta. La calcula el módulo `hashlib`, que viene con Python [6]:

```python
import hashlib
```

```python
hashlib.md5(osm_file.read_bytes()).hexdigest()
```

```
'621548d1a4e6157a91048d63859c9aab'
```

Lo leemos de dentro hacia fuera:

| Parte | Qué hace |
|---|---|
| `osm_file.read_bytes()` | lee todo el archivo como bytes |
| `hashlib.md5(...)` | calcula con ellos la suma por el método MD5 |
| `.hexdigest()` | entrega la suma como texto de cifras y letras |

Abrimos en la página de Geofabrik el enlace **.md5** y comparamos la cadena con la nuestra. A nosotros nos ha coincidido. Si las cadenas son distintas, el archivo no se ha descargado entero: lo descargamos de nuevo.

Las atribuciones de los mapas y las tablas de esta lección remiten a los titulares de los datos: Instituto Geográfico Nacional, <https://www.ign.es/>; Administración del Principado de Asturias, <https://www.asturias.es/>; OpenStreetMap, <https://www.openstreetmap.org/copyright>.

## La idea de la lección: de todas las líneas de Asturias a los tendidos junto a Lena

```
OSM file                    layer "lines"                 power lines             our zone

5 layers, all Asturias  ->  roads, rivers, fences,   ->   tag power is       ->   lines inside zone_1km
EPSG:4326, degrees          wires: all together           line or minor_line      EPSG:25830, metres
                            tags in one text field        3169 features           fields power, voltage

         choose the layer          select by tag               reproject, clip, tags into fields
```

Seguimos por piezas: qué hay en el archivo, las etiquetas, la selección por etiqueta, la zona, las etiquetas en campos y la tensión.

## Pieza 1. Qué hay en el archivo

Pedimos la lista de capas de la misma forma en que miramos el archivo BTN:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(osm_file))
```

El bucle se termina en la consola como siempre: después de la última línea pulsamos **Enter** otra vez, en una línea vacía.

```python
for sublayer in sublayers:
    print(sublayer.name(), "|", QgsWkbTypes.displayString(sublayer.wkbType()))
```

```
points | Point
lines | LineString
multilinestrings | MultiLineString
multipolygons | MultiPolygon
other_relations | GeometryCollection
```

Las capas son cinco, y quien hace esta división no es OpenStreetMap, sino la biblioteca GDAL, con la que QGIS lee este formato [2]. La división es por geometría, no por significado. Los tendidos eléctricos, las carreteras y los ríos van a parar a una misma capa, `lines`.

```python
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
```

```python
osm.isValid(), osm.crs().authid()
```

```
(True, 'EPSG:4326')
```

La capa se ha abierto. El sistema de referencia de coordenadas es EPSG:4326, en grados. Por tanto, antes de cualquier cálculo de longitud nos espera una reproyección.

```python
osm.featureCount()
```

```
-1
```

Menos uno no es un error, sino una respuesta honrada: «no lo sé». En un archivo `.pbf` no hay una lista de líneas ya hecha: las líneas se montan a partir de puntos a medida que se lee. Cuántas son solo se sabrá cuando el archivo se haya leído hasta el final. Conviene recordarlo: en una capa así, `featureCount()` no sirve como comprobación.

```python
osm.fields().names()
```

```
['osm_id', 'name', 'highway', 'waterway', 'aerialway', 'barrier', 'man_made', 'railway', 'z_order', 'other_tags']
```

Aquí no hay ningún campo `power`. Miramos el primer objeto:

```python
first = next(osm.getFeatures())
```

```python
first.attributes()
```

```
['407780', 'Carretera Lugones - Porceyo', 'secondary', None, None, None, None, None, 6, '"lanes"=>"1","old_ref"=>"AS-18;N-630;AS-266","oneway"=>"yes","ref"=>"AS-381","surface"=>"asphalt"']
```

El primer objeto es una carretera. Tiene relleno el campo `highway`, y en el último campo, `other_tags`, hay un texto largo.

## Pieza 2. Las etiquetas

Un objeto de OpenStreetMap puede tener tantas etiquetas como se quiera. No se puede hacer un campo para cada una: hay miles de claves. Por eso GDAL hace campos solo para las claves de su archivo de configuración `osmconf.ini`, y todas las demás etiquetas las mete en un solo campo de texto, `other_tags` [2]:

```python
first["other_tags"]
```

```
'"lanes"=>"1","old_ref"=>"AS-18;N-630;AS-266","oneway"=>"yes","ref"=>"AS-381","surface"=>"asphalt"'
```

Se lee así: la clave entre comillas, una flecha `=>`, el valor entre comillas, y los pares separados por comas. Para una persona se entiende; para el código, de momento, es solo un texto. Convertirlo en un diccionario lo sabe hacer QGIS:

```python
tags = QgsHstoreUtils.parse(first["other_tags"])
```

```python
tags
```

```
{'lanes': '1', 'old_ref': 'AS-18;N-630;AS-266', 'oneway': 'yes', 'ref': 'AS-381', 'surface': 'asphalt'}
```

`QgsHstoreUtils.parse` recibe un texto así y entrega un diccionario normal de Python [5]. La palabra hstore es el nombre de esta forma de escribir pares. Ahora con las etiquetas se puede trabajar como con cualquier diccionario:

```python
tags["surface"]
```

```
'asphalt'
```

```python
tags.get("power")
```

No hay respuesta: la carretera no tiene la etiqueta `power`, y `get` ha devuelto `None`, y `None` la consola no lo imprime.

**En pocas palabras:** las etiquetas de un objeto de OSM están como texto en el campo `other_tags`; `QgsHstoreUtils.parse` hace de ese texto un diccionario.

## Pieza 3. La selección por etiqueta

Qué etiquetas nos hacen falta está anotado en nuestro supuesto A4. Las líneas aéreas, en OpenStreetMap, se marcan con dos valores de la clave `power`: `line`, las líneas grandes sobre apoyos, y `minor_line`, las líneas más pequeñas, normalmente de la red de distribución [4]. Los cables, `power=cable`, no los tomamos: por lo general van bajo tierra.

Seleccionaremos con una expresión de QGIS. En el lenguaje de expresiones hay una función con el mismo sentido que `parse` en Python: `hstore_to_map` convierte el texto de las etiquetas en un conjunto de pares, y los corchetes sacan el valor por la clave [3]:

```python
expression = """hstore_to_map("other_tags")['power'] IN ('line', 'minor_line')"""
```

Aquí hay tres tipos de comillas, y cada uno tiene su función:

| Comillas | De quién son | Qué marcan |
|---|---|---|
| `"""` al principio y al final | de Python | los límites del texto; dentro de un texto así se pueden poner comillas dobles y simples |
| `"other_tags"` | del lenguaje de expresiones de QGIS | el nombre de un campo |
| `'power'`, `'line'` | del lenguaje de expresiones de QGIS | un texto |

Toda la expresión se lee así: en el campo `other_tags`, el valor de la clave `power` es uno de estos dos, `line` o `minor_line`.

Comprobamos la escritura y seleccionamos. La herramienta es la misma con la que extrajimos Lena de la capa de municipios:

```python
QgsExpression(expression).hasParserError()
```

```
False
```

```python
power_lines = processing.run("native:extractbyexpression", {"INPUT": osm, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
```

La línea tarda unos segundos: la herramienta lee todas las líneas de Asturias y en cada una analiza las etiquetas.

```python
power_lines.featureCount(), power_lines.crs().authid()
```

```
(3169, 'EPSG:4326')
```

En la capa en memoria la cuenta ya es real: 3169 líneas aéreas en toda Asturias. Miramos la primera:

```python
line = next(power_lines.getFeatures())
```

```python
line["osm_id"], line["name"], line["other_tags"]
```

```
('63146819', 'Carrió-Aceralia', '"cables"=>"6","circuits"=>"2","power"=>"line","voltage"=>"220000"')
```

Una línea con nombre, dos circuitos, seis conductores y una tensión de 220 000 voltios. ¿Cuántas líneas hay de cada tipo? Lo contamos con un diccionario. El diccionario lo creamos de nuevo, vacío, con su propio nombre: la consola recuerda todos los nombres mientras QGIS está abierto, y con un nombre antiguo podrían quedar cifras de un cálculo anterior.

```python
power_counts = {}
```

```python
for feature in power_lines.getFeatures():
    power = QgsHstoreUtils.parse(feature["other_tags"])["power"]
    power_counts[power] = power_counts.get(power, 0) + 1
```

```python
power_counts
```

```
{'line': 983, 'minor_line': 2186}
```

983 + 2186 = 3169. Y la cuenta honrada de lo que no hemos tomado:

```python
cables = processing.run("native:extractbyexpression", {"INPUT": osm, "EXPRESSION": """hstore_to_map("other_tags")['power'] = 'cable'""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
cables.featureCount()
```

```
340
```

En el mapa de Asturias hay 340 cables. No entran en el cálculo, y conviene anotar esta cifra junto al resultado.

El supuesto A4 deja fuera un caso más: la línea que lleva la etiqueta `location=underground`, «bajo tierra». Preguntamos si hay alguna entre nuestras 3169:

```python
underground = [feature for feature in power_lines.getFeatures() if QgsHstoreUtils.parse(feature["other_tags"]).get("location") == "underground"]
```

```python
len(underground)
```

```
0
```

En Asturias no hay ninguna. En otro lugar puede haberlas, así que en el script dejaremos escrita esta condición.

## Pieza 4. Reproyectar y recortar

Estos pasos ya los hicimos con las líneas de la BTN: primero a metros, y después por la zona. Hay tres líneas de código, y cada una hace falta para la siguiente.

La primera toma del proyecto la capa de la zona de 1 km:

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

La segunda pasa las líneas seleccionadas de grados a metros. Su resultado recibe el nombre `osm_utm`:

```python
osm_utm = processing.run("native:reprojectlayer", {"INPUT": power_lines, "TARGET_CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

La tercera recorta `osm_utm` por la zona. Si nos saltamos la segunda línea, Python se detendrá: no conoce el nombre `osm_utm`.

```python
clipped = processing.run("native:clip", {"INPUT": osm_utm, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
clipped.featureCount(), clipped.crs().authid()
```

```
(132, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in clipped.getFeatures()) / 1000
```

```
230.97016038914836
```

En la zona hay 132 objetos y 231,0 km. En la BTN había 57 objetos y 221,8 km. Hay más del doble de objetos, y la longitud es casi la misma: OpenStreetMap corta las líneas en trozos más cortos.

## Pieza 5. Las etiquetas, a campos

Analizar cada vez el texto de las etiquetas es incómodo. Sacamos las dos etiquetas que nos hacen falta a sus propios campos. Un campo nuevo a partir de una expresión lo hace la herramienta `native:fieldcalculator` [3]:

| Campo de la herramienta | Qué escribimos |
|---|---|
| `INPUT` | la capa |
| `FIELD_NAME` | el nombre del campo nuevo |
| `FIELD_TYPE` | el tipo del campo, como número: `2` es texto |
| `FIELD_LENGTH` | la longitud máxima del texto |
| `FORMULA` | la expresión con la que se calcula el valor |
| `OUTPUT` | dónde escribir |

```python
with_power = processing.run("native:fieldcalculator", {"INPUT": clipped, "FIELD_NAME": "power", "FIELD_TYPE": 2, "FIELD_LENGTH": 20, "FORMULA": """hstore_to_map("other_tags")['power']""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_osm = processing.run("native:fieldcalculator", {"INPUT": with_power, "FIELD_NAME": "voltage", "FIELD_TYPE": 2, "FIELD_LENGTH": 40, "FORMULA": """hstore_to_map("other_tags")['voltage']""", "OUTPUT": "memory:"})["OUTPUT"]
```

La herramienta la ejecutamos dos veces: una ejecución, un campo. La segunda toma como entrada el resultado de la primera.

```python
lines_osm.fields().names()
```

```
['osm_id', 'name', 'highway', 'waterway', 'aerialway', 'barrier', 'man_made', 'railway', 'z_order', 'other_tags', 'power', 'voltage']
```

Al final de la lista, los dos campos nuevos. El campo `voltage` lo hemos dejado como texto, tal como lo escribió el mapeador. El número lo sacará de él el núcleo.

## Pieza 6. La tensión

Miramos qué han escrito los mapeadores en la etiqueta `voltage` de nuestras 132 líneas:

```python
voltage_tags = {}
```

```python
for feature in lines_osm.getFeatures():
    tag = feature["voltage"]
    voltage_tags[tag] = voltage_tags.get(tag, 0) + 1
```

```python
voltage_tags
```

```
{None: 39, '132000': 8, '220000': 5, '12000': 36, '30000': 25, '400000': 5, '20000': 3, '45000': 4, '30000;12000': 1, '13200': 5, '3000': 1}
```

Se ven tres cosas enseguida.

La tensión está escrita en voltios: `220000`, no `220`. Así lo pide la regla de OpenStreetMap: en voltios, sin unidad y sin separadores [4].

Una línea tiene dos valores, `30000;12000`: en los mismos apoyos van dos circuitos. Según la misma regla, los valores se separan con punto y coma, y el mayor se escribe primero [4].

Y 39 líneas no tienen la etiqueta en absoluto: la clave `None`.

El paso de la etiqueta a kilovoltios ya lo tenemos escrito: es la función `parse_voltage` del núcleo. Le mostramos a la consola la carpeta `scripts` e importamos el núcleo:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
core.parse_voltage("220000")
```

```
220.0
```

```python
core.parse_voltage("30000;12000")
```

```
30.0
```

Funciona: de dos valores, ha tomado el primero. Y ahora una línea sin etiqueta:

```python
core.parse_voltage(None)
```

```
AttributeError: 'NoneType' object has no attribute 'split'
```

La función se ha detenido: `None` no tiene el método `split`, no hay nada que dividir. Y es el comportamiento correcto. El núcleo no debe convertir en silencio un «desconocido» en un cero o en una tensión «normal». Qué hacer con una línea sin tensión lo decidirá quien llama a la función: primero preguntamos si hay etiqueta, y solo después llamamos al núcleo.

La longitud la sumamos en un diccionario nuevo y vacío, otra vez con su propio nombre:

```python
osm_length_km = {}
```

```python
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        voltage_kv = core.parse_voltage(voltage_tag)
    else:
        voltage_kv = None
    osm_length_km[voltage_kv] = osm_length_km.get(voltage_kv, 0) + feature.geometry().length() / 1000
```

`if voltage_tag:` significa «si la etiqueta no está vacía». Las líneas sin etiqueta reciben `None` y se suman aparte, con esa clave.

Miramos el diccionario, con los kilómetros redondeados a un decimal:

```python
{voltage_kv: round(km, 1) for voltage_kv, km in osm_length_km.items()}
```

```
{None: 22.1, 132.0: 2.7, 220.0: 31.6, 12.0: 47.6, 30.0: 37.2, 400.0: 58.1, 20.0: 17.6, 45.0: 10.3, 13.2: 3.3, 3.0: 0.4}
```

Las claves van en el orden en que las tensiones han ido apareciendo en la capa. Las mismas cifras las reunimos en una tabla, por orden creciente de tensión:

| Tensión | Longitud en la zona |
|---|---|
| 3 kV | 0,4 km |
| 12 kV | 47,6 km |
| 13,2 kV | 3,3 km |
| 20 kV | 17,6 km |
| 30 kV | 37,2 km |
| 45 kV | 10,3 km |
| 132 kV | 2,7 km |
| 220 kV | 31,6 km |
| 400 kV | 58,1 km |
| sin etiqueta | 22,1 km |
| total | 231,0 km |

Los sumandos de la tabla están redondeados, por eso su suma da 230,9; el total está calculado con las cifras sin redondear. Las mismas cifras las imprimirá el script de líneas OSM.

En la BTN había cuatro clases; aquí, nueve valores exactos. OpenStreetMap conoce la tensión con más detalle, pero no en todas partes: en 22,1 km de 231,0 no está anotada. Las líneas de 400 kV dan 58,1 km en los dos mapas. Esto todavía no es una comparación de los mapas, solo un primer vistazo: no hay que comparar sumas, sino las propias líneas, sitio por sitio.

## Al archivo del script

Lo reunimos todo en el script de líneas OSM. Qué tiene de nuevo respecto a la consola:

- **El núcleo se importa con una línea normal**, `import linereach_core as core`. El script está en la misma carpeta `scripts` que el núcleo. Cuando pulsamos **Run Script**, QGIS le muestra por sí mismo a Python la carpeta del archivo ejecutado, así que en el script no hace falta la línea de `sys.path`.
- **La segunda condición de la selección:** las líneas con la etiqueta `location=underground` no se toman (supuesto A4). En Asturias no hay ninguna, pero el script tiene que funcionar también donde las haya.
- **La comprobación de las etiquetas:** en cada línea del resultado, el valor de `power` es uno de los dos permitidos.
- **El resultado se añade al archivo de líneas.** En `lines.gpkg` ya está la capa `lines_btn`. Con `OVERWRITE: False` se queda en su sitio, y a su lado aparece `lines_osm`.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` con el nombre `05_02_lines_osm.py`. Es el **script de líneas OSM**, y así lo llamaremos hasta el final del libro.

```python
# Power lines of OpenStreetMap inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
power_values = ["line", "minor_line"]    # overhead lines in OpenStreetMap; power=cable and location=underground are not taken
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")


# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
if "other_tags" not in osm.fields().names():
    raise ValueError(f"lines: no field other_tags, the fields are {osm.fields().names()}")
print(f"{osm.name()}: {osm.crs().authid()}, fields {len(osm.fields())}")

# Select
expression = """hstore_to_map("other_tags")['power'] IN ('line', 'minor_line')
    AND coalesce(hstore_to_map("other_tags")['location'], '') <> 'underground'"""
power_lines = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": expression,
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"power lines of Asturias: {power_lines.featureCount()} features")
osm_utm = processing.run("native:reprojectlayer", {
    "INPUT": power_lines,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": osm_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_power = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "power",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['power']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm = processing.run("native:fieldcalculator", {
    "INPUT": with_power,
    "FIELD_NAME": "voltage",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 40,
    "FORMULA": """hstore_to_map("other_tags")['voltage']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_osm.setName("lines_osm")

length_km = {}                           # voltage in kV, or None when the tag is missing -> kilometres
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        voltage_kv = core.parse_voltage(voltage_tag)
    else:
        voltage_kv = None
    length_km[voltage_kv] = length_km.get(voltage_kv, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_osm.featureCount() == 0:
    raise ValueError("no OpenStreetMap power line inside zone_1km")
if lines_osm.crs().authid() != target_crs:
    raise ValueError(f"lines_osm is in {lines_osm.crs().authid()}, expected {target_crs}")
wrong_power = [feature["osm_id"] for feature in lines_osm.getFeatures() if feature["power"] not in power_values]
if wrong_power:
    raise ValueError(f"lines whose tag power is not in {power_values}: {wrong_power}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_osm.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['osm_id']} goes outside zone_1km")
print(f"lines_osm: {lines_osm.featureCount()} features, {lines_osm.crs().authid()}, {total_km:.1f} km")
for voltage_kv in sorted([key for key in length_km if key is not None]):
    print(f"  {voltage_kv} kV: {length_km[voltage_kv]:.1f} km")
if None in length_km:
    print(f"  no voltage tag: {length_km[None]:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_osm],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_osm.name()}")

if project.mapLayersByName("lines_osm"):
    print("the project already has the layer lines_osm: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_osm", "lines_osm", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_osm did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_osm, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Las líneas que no se leen a la primera:

| Línea | Qué hace |
|---|---|
| `import linereach_core as core` | importa el núcleo con el nombre corto `core` |
| `… AND …` | `AND` es «y»: tienen que cumplirse las dos condiciones a la vez, la de `power` y la de `location` |
| `coalesce(..., '') <> 'underground'` | `<>` es «distinto de». Una línea sin la etiqueta `location` no tiene valor, y comparar «sin valor» con un texto no da ni «sí» ni «no»: esa línea quedaría fuera de la selección. `coalesce` pone un texto vacío en lugar de «sin valor», y la línea se queda |
| `if voltage_tag:` | ¿hay etiqueta y no está vacía? |
| `feature["power"] not in power_values` | el valor de `power` no está en la lista de permitidos |
| `sorted([key for key in length_km if key is not None])` | las claves del diccionario sin `None`, en orden creciente: `None` no se puede comparar con números, así que lo imprimimos aparte |
| `if None in length_km:` | si ha habido líneas sin etiqueta |

## Lo ejecutamos

Guardamos el script de líneas OSM y pulsamos **Run Script**:

```
osm_asturias: EPSG:4326, fields 10
power lines of Asturias: 3169 features
lines_osm: 132 features, EPSG:25830, 231.0 km
  3.0 kV: 0.4 km
  12.0 kV: 47.6 km
  13.2 kV: 3.3 km
  20.0 kV: 17.6 km
  30.0 kV: 37.2 km
  45.0 kV: 10.3 km
  132.0 kV: 2.7 km
  220.0 kV: 31.6 km
  400.0 kV: 58.1 km
  no voltage tag: 22.1 km
saved: lines.gpkg, layer lines_osm
added to the project: lines_osm, 132 features, EPSG:25830
```

En la lista de capas ha aparecido `lines_osm`. Damos colores distintos a las dos capas de líneas: clic derecho en la capa → **Properties… → Symbology**. Y después miramos el mapa dos veces, cambiando el orden de las capas en la lista.

```{figure} ../images/ch05-02-btn-on-top.png
:alt: La capa `lines_btn` (verde) está encima de la capa `lines_osm` (blanca): en blanco se ven las líneas que solo están en OpenStreetMap. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

La capa `lines_btn` (verde) está encima de la capa `lines_osm` (blanca): en blanco se ven las líneas que solo están en OpenStreetMap. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

```{figure} ../images/ch05-02-osm-on-top.png
:alt: La capa `lines_osm` (blanca) está encima de la capa `lines_btn` (verde): en verde se ven las líneas que solo están en la BTN. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

La capa `lines_osm` (blanca) está encima de la capa `lines_btn` (verde): en verde se ven las líneas que solo están en la BTN. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

La mayor parte de las líneas está en los dos mapas, pero no todas: cada mapa tiene líneas que no están en el otro. Para eso tomamos dos.

Ejecutamos el script otra vez: todo igual, y la última línea, distinta.

```
the project already has the layer lines_osm: nothing to add
```

Guardamos el proyecto: **Project → Save**.

## Comprobamos el resultado por una segunda vía

**La cifra del plan registrado.** En el plan del LineReach study está anotado lo que se sabía antes del cálculo: la longitud de las líneas de OpenStreetMap en Lena es de 205,1 km [7]. Es la cifra dentro del límite del municipio. Calculamos lo mismo con nuestra capa:

```python
saved = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
205.1
```

Coincide.

**Las dos capas, en su sitio.** El script ha añadido una capa a un archivo en el que ya había otra. Comprobamos que la primera no ha sufrido daños:

```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

```python
for name in ["lines_btn", "lines_osm"]:
    layer = QgsVectorLayer(f"{lines_file}|layername={name}", name, "ogr")
    km = sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000
    print(f"{name}: {layer.featureCount()} features, {km:.1f} km")
```

```
lines_btn: 57 features, 221.8 km
lines_osm: 132 features, 231.0 km
```

**Con el ratón.** Con la herramienta **Identify Features** hacemos clic en cualquier línea de la capa `lines_osm`. En la ventana de resultados se ven los campos `power` y `voltage` y, a su lado, el campo `other_tags` con el mismo texto anotado. Los valores tienen que coincidir.

## Anotamos la descarga en el registro de datos

Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/DATA.md`. En la tabla «Downloads» sustituimos la fila D2. En lugar de `<data date>` escribimos el momento que figura en la página de Geofabrik; en lugar de `<date>`, el día de la descarga; y en lugar de `<md5>`, nuestra suma de comprobación:

```markdown
| D2 | Geofabrik, extract of Asturias: file `asturias-latest.osm.pbf`, layer `lines` | OpenStreetMap data up to <data date> | <date> | MD5 `<md5>`; EPSG:4326; kept in `data/` of the workspace, not in this folder |
```

Arriba del archivo actualizamos la línea de la versión: `Version 0.4` y la fecha. Después, el ciclo de trabajo de git en el terminal de VS Code:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/DATA.md
```

```bash
git commit -m "Data register: OpenStreetMap extract downloaded"
```

```bash
git push
```

## Dato curioso

La regla de «la mayor tensión primero» depende del cuidado de los mapeadores, y se puede comprobar en toda Asturias. Buscamos las etiquetas con varios valores en las que el primero no es el mayor:

```python
odd_tags = []
```

```python
for feature in power_lines.getFeatures():
    tag = QgsHstoreUtils.parse(feature["other_tags"]).get("voltage")
    if tag and ";" in tag:
        parts = [int(part) for part in tag.split(";")]
        if parts[0] != max(parts):
            odd_tags.append(tag)
```

```python
odd_tags
```

```
['24000;50000']
```

Una línea de 3169, y no está en nuestra zona. Para ella, el núcleo respondería 24 kV en lugar de 50. Hoy no afecta al resultado, pero ahora conocemos el tamaño del riesgo con una cifra, no de palabra.

## Secretos del programador

**`featureCount()` puede dar `-1`.** Significa «la fuente no lo sabe». La cuenta la tomamos de una capa ya leída en memoria.

**Las etiquetas son un diccionario.** En Python lo da `QgsHstoreUtils.parse`; en una expresión de QGIS, `hstore_to_map`. El sentido es el mismo.

**Un «desconocido» no se convierte en un número.** Una línea sin la etiqueta `voltage` sigue siendo una línea sin tensión. Su longitud la calculamos aparte y la mostramos.

**Primero preguntar, después llamar al núcleo.** La función del núcleo se detiene honradamente ante un valor vacío. La comprobación «¿hay etiqueta?» va antes de la llamada.

**Una cuenta nueva, un nombre nuevo y un diccionario vacío.** La consola recuerda los nombres mientras QGIS está abierto. Un contador con un nombre antiguo continuará la cuenta antigua.

**Lo que no hemos tomado también se cuenta.** Los 340 cables no entran en el cálculo, y esa cifra está anotada.

## Términos nuevos

| Término | Qué significa |
|---|---|
| tag (etiqueta) | un par «clave y valor» de un objeto de OpenStreetMap: `power=line` |
| `.osm.pbf` | el formato comprimido de los extractos de OpenStreetMap |
| extract (extracto) | un trozo de OpenStreetMap para un territorio, en un solo archivo |
| checksum (suma de comprobación) | una cadena corta calculada a partir de todos los bytes de un archivo |
| `hashlib` | el módulo de Python para las sumas de comprobación |
| `read_bytes()` | leer un archivo entero como bytes |
| `other_tags` | el campo en el que GDAL mete las etiquetas que no tienen campo propio |
| hstore | una forma de escribir pares «clave y valor» en un solo texto |
| `QgsHstoreUtils.parse` | hacer un diccionario de Python a partir de un texto hstore |
| `hstore_to_map` | lo mismo en el lenguaje de expresiones de QGIS |
| `native:fieldcalculator` | herramienta de Processing: un campo nuevo a partir de una expresión |
| `power=line`, `power=minor_line` | las líneas aéreas en OpenStreetMap: las grandes y las más pequeñas |

## Si algo falla

**La suma de comprobación no coincide.** El archivo no se ha descargado entero, o en el sitio web ya hay un extracto nuevo y estamos mirando la suma de este. Descargamos el archivo y abrimos el `.md5` de una sola vez.

**`NameError: name 'osm_utm' is not defined`.** Python no conoce ese nombre: no se ha ejecutado la línea que lo crea, o hay una errata en el nombre. Buscamos más arriba la línea en la que ese nombre está a la izquierda del signo `=`, y la ejecutamos.

**En el diccionario de la cuenta han aparecido claves de más**, por ejemplo `'01'` y `'02'` junto a `'line'`. El nombre del diccionario venía de un cálculo anterior, y la cuenta nueva se ha sumado a la antigua. Creamos de nuevo el diccionario, vacío, y repetimos el bucle.

**`power_lines.featureCount()` responde `0`.** Lo más probable es que en la expresión las comillas estén cambiadas. `hasParserError()` aquí no ayuda: para QGIS la expresión está bien escrita, solo que `"line"` entre comillas dobles lo toma por el nombre de un campo y no por un texto. Cotejamos las comillas con la tabla: el nombre del campo, entre dobles; el texto, entre simples.

**`SyntaxError` en la línea de la expresión.** El texto de la expresión se ha abierto con un par de comillas, y dentro aparecen otras iguales. Usamos comillas triples, `"""`.

**`AttributeError: 'NoneType' object has no attribute 'split'`.** Se ha llamado al núcleo para una línea sin la etiqueta `voltage`. Antes de la llamada hace falta `if voltage_tag:`.

**`ModuleNotFoundError: No module named 'linereach_core'`.** En la consola no se ha ejecutado la línea de `sys.path`, o el script de líneas OSM no se ha guardado en la carpeta `scripts`, donde está el núcleo.

**En el archivo de líneas ha desaparecido la capa `lines_btn`.** Al guardar se ha puesto `"OVERWRITE": True`: el archivo se ha borrado y se ha creado de nuevo. Ponemos `False` y ejecutamos primero el script de líneas BTN, y después el script de líneas OSM.

**Las cifras no son las de la lección.** Es un extracto de otro día. Es normal: anotamos nuestra propia fecha de los datos.

## Sus datos

Geofabrik prepara extractos por regiones y por países. Para su municipio, busque en el sitio web su región, descargue el archivo y cambie en el script de líneas OSM un solo nombre de archivo. Mire tres cifras: cuántas líneas hay en la zona, qué parte de la longitud no tiene la etiqueta `voltage` y si hay etiquetas con varios valores. Donde se mapea menos, puede que casi no haya líneas `minor_line`: eso no significa que no existan sobre el terreno.

## Tres preguntas para pensar

1. ¿Por qué `osm.featureCount()` respondió `-1`, y `power_lines.featureCount()`, `3169`?

:::{dropdown} Respuesta
En un archivo `.pbf`, las líneas se montan a partir de puntos a medida que se lee, y no hay una cuenta ya hecha: `-1` significa «no lo sé». La capa `power_lines` está en memoria, ya se ha leído entera, y se sabe el número de sus objetos.
:::

2. ¿Para qué dejamos el campo `voltage` como texto, en lugar de escribir directamente un número?

:::{dropdown} Respuesta
En la etiqueta puede haber varios valores separados por punto y coma, y puede que no haya etiqueta. El texto guarda lo que escribió el mapeador, sin pérdidas. El número lo saca de él un solo sitio, la función del núcleo `parse_voltage`, y su regla se puede comprobar y cambiar sin tocar los datos.
:::

3. ¿Por qué el núcleo se detiene ante una línea sin tensión, en lugar de responder cero?

:::{dropdown} Respuesta
Cero es una afirmación: «la tensión es cero», y lo único que sabemos es que no está anotada. Un cero callado entraría en el cálculo como una cifra real. Detenerse obliga a decidir de forma explícita: esas líneas las contamos aparte y mostramos su longitud.
:::

## Tres ejercicios

1. ¿Cuántas líneas aéreas de toda Asturias no tienen la etiqueta `voltage`? La capa `power_lines` ya está en la consola.

:::{dropdown} Respuesta
```python
no_tag = 0
```

```python
for feature in power_lines.getFeatures():
    if "voltage" not in QgsHstoreUtils.parse(feature["other_tags"]):
        no_tag += 1
```

```python
no_tag, power_lines.featureCount()
```

```
(1137, 3169)
```

1137 líneas de 3169, más de un tercio. `"voltage" not in diccionario` pregunta si en el diccionario no está esa clave.
:::

2. ¿Cuántas líneas de la capa `lines_osm` miden más de 5 kilómetros?

:::{dropdown} Respuesta
```python
saved = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature.geometry().length() > 5000])
```

```
10
```

Diez líneas de 132. La longitud está en metros, así que comparamos con 5000.
:::

3. En la zona hay 231,0 km de líneas de OpenStreetMap, y de ellos, 22,1 km sin etiqueta de tensión. ¿Qué porcentaje es? Imprima la respuesta con una f-string, con un decimal.

:::{dropdown} Respuesta
```python
print(f"{22.1 / 231.0 * 100:.1f} %")
```

```
9.6 %
```

Casi una décima parte de la longitud. De esas líneas sabemos dónde están, pero no cómo son.
:::

## Notas y fuentes

1. Geofabrik, extracto de OpenStreetMap para Asturias: el archivo, el momento de los datos, la suma de comprobación, la licencia ODbL 1.0. <https://download.geofabrik.de/europe/spain/asturias.html> (consultado el 14.12.2026).
2. GDAL, «OSM – OpenStreetMap XML and PBF»: las cinco capas, el campo `other_tags`. <https://gdal.org/en/stable/drivers/vector/osm.html> (consultado el 14.12.2026).
3. QGIS User Guide 4.4: la función `hstore_to_map` en la lista de funciones de expresiones; la herramienta Field calculator. <https://docs.qgis.org/4.4/en/docs/user_manual/expressions/functions_list.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html> (consultado el 14.12.2026).
4. OpenStreetMap Wiki: «Key:voltage» (voltios, varios valores separados por punto y coma, el mayor primero); «Tag:power=minor_line». <https://wiki.openstreetmap.org/wiki/Key:voltage> ; <https://wiki.openstreetmap.org/wiki/Tag:power%3Dminor_line> (consultado el 14.12.2026).
5. QGIS Python API 4.4, clase `QgsHstoreUtils`. <https://qgis.org/pyqgis/4.4/core/QgsHstoreUtils.html> (consultado el 14.12.2026).
6. Python, módulo `hashlib`. <https://docs.python.org/3/library/hashlib.html> (consultado el 14.12.2026).
7. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026), plan de análisis, apartado 10 «Prior knowledge of the data». <https://doi.org/10.17605/OSF.IO/2CF6X>
8. Las respuestas del código las obtuvimos el 14.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS) con el extracto con datos hasta el 13.12.2026, 21:20:59 UTC. © OpenStreetMap contributors. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
