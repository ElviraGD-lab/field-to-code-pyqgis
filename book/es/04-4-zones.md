---
title: "La zona con margen y el primer archivo de resultados"
---

## Dónde lo dejamos

En el proyecto de QGIS está la capa de municipios: 78 objetos del servicio de IDEAS, en el sistema de referencia de coordenadas EPSG:25830. Sabemos encontrar en ella Lena por su código INE y conocemos su superficie. Pero la capa vive en un servicio ajeno: el proyecto solo guarda su dirección, y sin internet no hay capa. La carpeta `output` de la carpeta de trabajo sigue vacía: todavía no hemos guardado ni un solo resultado.

Los archivos y las capas de la lección. Cinco de ellos son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `municipalities` | **capa de municipios** | capa del proyecto de QGIS; sus datos llegan del servicio de IDEAS |
| `scripts/04_04_zones.py` | **script de zonas** | script nuevo: extrae el límite del municipio, construye zonas a su alrededor y lo guarda todo en un archivo |
| `output/boundary.gpkg` | **archivo de límites** | archivo de resultados nuevo: tres capas en un solo archivo GeoPackage |
| capa `boundary` | **capa del límite** | capa nueva: el límite de un municipio, Lena |
| capa `zone_1km` | **capa de la zona de 1 km** | capa nueva: el límite ampliado 1 km |
| capa `zone_20km` | **capa de la zona de 20 km** | capa nueva: el límite ampliado 20 km |

## Preparación: la capa de municipios y la carpeta `output`

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). En la línea inferior de la consola, `>>>`:

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

**Si la primera línea se ha detenido con `IndexError: list index out of range`**, la capa de municipios no está en el proyecto. Abrimos en el editor el script de municipios `scripts/04_01_municipalities.py`, pulsamos **Run Script**, guardamos el proyecto (**Project → Save**) y repetimos las dos líneas.

**Si la respuesta es `(False, 0)`**, el servicio no ha respondido. Comprobamos internet y volvemos a abrir el proyecto.

Ahora, la carpeta de los resultados:

```python
(Path(QgsProject.instance().homePath()) / "output").exists()
```

```
True
```

**Si la respuesta es `False`**, creamos en la carpeta de trabajo `linereach_lena` una carpeta vacía `output` de la forma habitual, con el ratón, y volvemos a preguntar.

## Qué queremos saber

En el pliego de condiciones de la herramienta está escrito de dónde tomar los datos. Los edificios, dentro del municipio. Las líneas, dentro y además en un kilómetro alrededor: una línea al otro lado del límite puede quedar más cerca de un edificio que las de dentro. Las carreteras y los parques de bomberos, con un margen de 20 kilómetros: el parque más cercano y la carretera más rápida pueden muy bien estar en los municipios vecinos.

Por tanto, antes de cualquier línea o edificio, la herramienta necesita tres marcos: el propio límite y dos zonas a su alrededor. Con el ratón, esto se hace en un minuto con la herramienta Buffer del panel de Processing. Nosotros necesitamos que lo haga el código, y que el resultado se quede en un archivo de nuestro disco, no en un servicio ajeno.

Hoy aprendemos a ejecutar desde el código las herramientas del panel de Processing. Es una de las habilidades principales de todo el libro: en el panel hay cientos de herramientas ya hechas, y todas se ejecutan igual. El código nuevo pertenece a la capa de QGIS, no al núcleo: trabaja con capas y geometría.

La comprobación de la lección:
- en `output` está el archivo de límites `boundary.gpkg` con tres capas, cada una con un objeto;
- la zona de 1 km contiene el límite entero, y su superficie está entre unas cotas que calcularemos a mano antes de ejecutar;
- el script de zonas se puede ejecutar una segunda vez sin que nada se duplique.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Límite de Lena | capa de municipios: Unidades Administrativas, servicio WFS de IDEAS, CC BY 4.0 | estado del servicio el día de la lección | EPSG:25830 | ya está en el proyecto de QGIS |
| Margen de 1 km y de 20 km | pliego de condiciones de la herramienta, `docs/SPEC.md`, apartado 3 «Inputs» | nuestro archivo | metros | carpeta de la herramienta `linereach` |

Las distancias las calculamos en EPSG:25830, en metros. El estiramiento de esta proyección en Lena es del 0,025 % de la longitud: en un kilómetro son 25 centímetros, y en 20 kilómetros, 5 metros. Para un marco dentro del cual solo seleccionamos datos, eso no cambia nada.

Las atribuciones de los mapas y las tablas de esta lección remiten al titular de los datos: Administración del Principado de Asturias, <https://www.asturias.es/>.

## La idea de la lección: la ventana de la herramienta y su escritura en código

Recordemos cómo se ejecuta Buffer con el ratón. Abrimos la ventana de la herramienta. En ella hay campos: la capa de entrada, la distancia, dónde escribir el resultado. Los rellenamos, pulsamos **Run** y obtenemos una capa nueva.

En el código es lo mismo, solo que la ventana se escribe como un diccionario:

```
the Buffer window                      the same in code

Input layer   [ boundary     ]         {"INPUT":    boundary,
Distance      [ 1000         ]          "DISTANCE": 1000,
Buffered      [ memory layer ]          "OUTPUT":   "memory:"}

[ Run ]                                 processing.run("native:buffer", {...})

result: a new layer                     result: {"OUTPUT": <the new layer>}
```

El diccionario ya lo conocemos: pares «clave → valor». Aquí la clave es el nombre del campo de la ventana, y el valor, lo que hemos escrito en ese campo. Y la respuesta de la herramienta también es un diccionario: el nombre del resultado y el propio resultado.

Para ejecutar cualquier herramienta hacen falta tres cosas:
1. **el nombre de la herramienta** para el código;
2. **los nombres de sus campos**: qué espera de entrada y qué entrega;
3. **la ejecución**: `processing.run`.

Seguimos por piezas: el nombre de la herramienta, su descripción, la ejecución y la respuesta, la zona y el archivo.

## Pieza 1. Cómo se llama la herramienta en el código

En el panel, la herramienta se llama Buffer. En el código, cada herramienta tiene su propio nombre corto, un **identificador**. Todas las herramientas están anotadas en una sola lista de QGIS, el **registro** de Processing [1]. Lo tomamos:

```python
registry = QgsApplication.processingRegistry()
```

```python
len(registry.algorithms())
```

```
802
```

`QgsApplication` es el propio programa QGIS en marcha. `processingRegistry()` devuelve el registro, y su método `algorithms()`, la lista de todas las herramientas. En el código, a una herramienta de Processing se le llama **algoritmo**. Nosotros tenemos 802. El número depende de los complementos instalados: en un QGIS sin complementos hay menos; a nosotros, dos complementos nos han añadido 15 herramientas.

Recorremos la lista con un bucle e imprimimos las que tienen la palabra `buffer` en el identificador [2]. Un bucle en la consola es un bloque: la segunda y la tercera línea las tecleamos con sangría y, después de la última, pulsamos **Enter** una vez más, en una línea vacía.

```python
for algorithm in registry.algorithms():
    if "buffer" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
gdal:buffervectors | Buffer vectors
gdal:onesidebuffer | One side buffer
grass:r.buffer | r.buffer
grass:r.buffer.lowmem | r.buffer.lowmem
grass:v.buffer | v.buffer
native:buffer | Buffer
native:bufferbym | Variable width buffer (by M value)
native:multiringconstantbuffer | Multi-ring buffer (constant distance)
native:singlesidedbuffer | Single sided buffer
native:taperedbuffer | Tapered buffers
native:wedgebuffers | Create wedge buffers
qgis:variabledistancebuffer | Variable distance buffer
```

La palabra `in` entre dos textos pregunta: «¿está el primer texto dentro del segundo?». El método `id()` entrega el identificador, y `displayName()`, el nombre tal como aparece en el panel.

El identificador consta de dos partes separadas por dos puntos: quién hizo la herramienta y cómo se llama. `native` son las herramientas del propio QGIS; `gdal` y `grass`, herramientas de otros programas que QGIS sabe ejecutar. La nuestra es `native:buffer`.

Nos harán falta otras dos herramientas. Una extrae de una capa los objetos que cumplen una expresión, y la otra reúne varias capas en un solo archivo. Las buscamos de la misma manera:

```python
for algorithm in registry.algorithms():
    if "extract" in algorithm.id() and "expression" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
native:extractbyexpression | Extract by expression
```

```python
for algorithm in registry.algorithms():
    if "package" in algorithm.id():
        print(algorithm.id(), "|", algorithm.displayName())
```

```
native:package | Package layers
```

## Pieza 2. La descripción de la herramienta: qué campos tiene

Los nombres de los campos de la ventana también son otros en el código. Los muestra la función `processing.algorithmHelp` [2]. El módulo `processing` lo importa la propia consola de QGIS.

```python
processing.algorithmHelp("native:buffer")
```

La respuesta es larga. Este es su principio, con las líneas que nos hacen falta; lo omitido se marca con puntos suspensivos:

```
Buffer (native:buffer)

Computes a buffer area for all the features in an input layer, using a fixed or dynamic distance.
...
----------------
Input parameters
----------------

INPUT: Input layer

	Parameter type:	QgsProcessingParameterFeatureSource

	Accepted data types:
		- str: layer ID
		- str: layer name
		- str: layer source
		- QgsProcessingFeatureSourceDefinition
		- QgsProperty
		- QgsVectorLayer

DISTANCE: Distance

	Parameter type:	QgsProcessingParameterDistance

	Accepted data types:
		- int
		- float
		- QgsProperty

SEGMENTS: Segments
...
OUTPUT: Buffered

	Parameter type:	QgsProcessingParameterFeatureSink

	Accepted data types:
		- str: destination vector file, e.g. 'd:/test.shp'
		- str: 'memory:' to store result in temporary memory layer
...
----------------
Outputs
----------------

OUTPUT:  <QgsProcessingOutputVectorLayer>
	Buffered
```

La descripción se lee en tres pasos:

1. **Input parameters**: los campos de la ventana. La palabra en mayúsculas antes de los dos puntos (`INPUT`, `DISTANCE`, `OUTPUT`) es el nombre del campo para el código, es decir, la clave del diccionario. Después de los dos puntos va el nombre del campo tal como aparece en la ventana.
2. **Accepted data types**, bajo cada campo: qué se puede escribir en él. En `INPUT` vale la propia capa, un objeto `QgsVectorLayer`. En `DISTANCE`, un número. En `OUTPUT`, la dirección de un archivo o el texto `'memory:'`: «el resultado no va a un archivo, sino a una capa temporal en memoria».
3. **Outputs**: qué entrega la herramienta. Buffer tiene un solo resultado, con el nombre `OUTPUT`.

Buffer tiene nueve campos, y nos hacen falta tres. Los demás tienen valores por defecto, como los parámetros de una función: si no se nombra un campo, la herramienta toma su propio valor. Por ejemplo, `SEGMENTS`: con cuántos segmentos se dibuja un cuarto de circunferencia en los redondeos; por defecto, 5.

## Pieza 3. La ejecución: un diccionario a la entrada, un diccionario a la salida

Empezamos extrayendo Lena. La herramienta `native:extractbyexpression` tiene tres campos que nos hacen falta: `INPUT`, la capa; `EXPRESSION`, una expresión en el lenguaje de QGIS; `OUTPUT`, dónde escribir el resultado. Rellenamos la ventana con un diccionario:

```python
parameters = {"INPUT": layer, "EXPRESSION": '"CODIGO_INE" = 33033', "OUTPUT": "memory:"}
```

La expresión es la misma con la que buscábamos Lena: el nombre del campo entre comillas dobles, el número sin comillas, y toda la cadena de la expresión entre comillas simples.

Pulsamos «Run»:

```python
result = processing.run("native:extractbyexpression", parameters)
```

`processing.run` recibe dos argumentos: el identificador de la herramienta y el diccionario con los campos [2]. Miramos qué ha devuelto:

```python
result
```

```
{'OUTPUT': <QgsVectorLayer: 'output' (memory)>}
```

```python
type(result)
```

```
<class 'dict'>
```

La respuesta es un diccionario. Tiene un solo par: la clave `'OUTPUT'`, como en el apartado **Outputs** de la descripción, y como valor, una capa. Sacamos la capa por su clave:

```python
boundary = result["OUTPUT"]
```

Y enseguida la comprobamos, como cualquier capa creada por código:

```python
boundary.isValid(), boundary.featureCount(), boundary.crs().authid()
```

```
(True, 1, 'EPSG:25830')
```

```python
next(boundary.getFeatures())["CONCEJO"]
```

```
'LENA'
```

La capa ha salido bien, tiene un objeto, y es Lena. El sistema de referencia de coordenadas es el mismo que el de la capa de entrada.

Ahora, dos particularidades de esta capa.

```python
boundary.name(), boundary.providerType()
```

```
('output', 'memory')
```

**La primera: la capa vive en memoria.** El proveedor `memory` significa que la capa no tiene archivo. Si cerramos QGIS, la capa desaparece. Para un paso intermedio, eso es cómodo: el disco no se llena de basura. Pero un resultado que tiene que quedarse hay que escribirlo en un archivo, y esa será la última pieza.

**La segunda: la capa se llama `output`.** El nombre se lo ha dado la herramienta, y todas las capas temporales lo tienen igual. Le damos uno propio:

```python
boundary.setName("boundary")
```

```python
boundary.name()
```

```
'boundary'
```

A esta capa la llamamos **capa del límite** hasta el final del libro.

Y una cosa más. La capa no ha entrado en el proyecto: en la lista de capas de QGIS no está. `processing.run` entrega el resultado al código y no añade nada al mapa. Es como en nuestras funciones: la función devuelve una respuesta, y qué hacer con ella lo decide quien la llama.

## Pieza 4. La zona: Buffer de 1 kilómetro

Ejecutamos Buffer. El diccionario lo escribimos directamente en la llamada, y de la respuesta tomamos enseguida la capa por su clave:

```python
zone = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": 1000, "OUTPUT": "memory:"})["OUTPUT"]
```

La línea se lee de izquierda a derecha: ejecuta Buffer con estos campos, del diccionario de respuesta toma `"OUTPUT"` y guárdalo con el nombre `zone`. La distancia va en las unidades del sistema de referencia de coordenadas de la capa. En EPSG:25830 son metros, así que 1000 es un kilómetro.

```python
zone.featureCount()
```

```
1
```

Un objeto. Pero ¿es el correcto? Lo comprobamos con tres preguntas. Primero sacamos las dos geometrías:

```python
boundary_geometry = next(boundary.getFeatures()).geometry()
```

```python
zone_geometry = next(zone.getFeatures()).geometry()
```

**Primera pregunta: ¿la zona es mayor que el límite?**

```python
boundary_geometry.area() / 1_000_000, zone_geometry.area() / 1_000_000
```

```
(318.35508793067146, 410.8970065571663)
```

El límite, 318,4 km²; la zona, 410,9 km². Mayor.

**Segunda pregunta: ¿la zona contiene el límite entero?** La geometría tiene el método `contains`, «contiene» [3]:

```python
zone_geometry.contains(boundary_geometry)
```

```
True
```

**Tercera pregunta: ¿la superficie de la zona es la que tiene que ser?** Aquí hace falta una estimación hecha a mano. Imaginemos que recorremos el límite llevando a nuestro lado un listón de 1 km de largo, perpendicular al límite y hacia fuera. El listón barre una franja. La superficie de la franja es, más o menos, la longitud del límite por la anchura: perímetro × 1 km. En las esquinas salientes, el listón gira y barre además un sector de círculo. En una figura convexa, todos esos sectores suman exactamente un círculo completo de 1 km de radio. Un límite recortado tiene más sectores, pero donde el límite se mete hacia dentro, las franjas de los dos lados del entrante se solapan, y ese solape quita al menos tanto como añaden los sectores de más. De aquí sale una cota superior:

```
zone_km2 <= boundary_km2 + perimeter_km * margin_km + pi * margin_km ** 2
```

- `boundary_km2`: la superficie del límite, en km²;
- `perimeter_km`: el perímetro del límite, en km;
- `margin_km`: la anchura del margen, en km;
- `pi * margin_km ** 2`: la superficie de un círculo de radio igual al margen; `**`, en Python, es la potencia.

El perímetro de Lena:

```python
boundary_geometry.length() / 1000
```

```
95.26091763360579
```

Calculamos la cota superior. El número π está en el módulo `math` con el nombre `math.pi`; el módulo `math` también lo importa la propia consola de QGIS.

```python
318.355 + 95.261 * 1 + math.pi * 1 ** 2
```

```
416.75759265358977
```

La zona tiene que ser mayor de 318,4 km² y no mayor de 416,8 km². La nuestra tiene 410,9: cumple, y está más cerca de la cota superior que de la inferior. Así tiene que ser con un margen de 1 km: a esa distancia, los entrantes del límite apenas se solapan.

**Para qué la tercera comprobación, si ya están las dos primeras.** Hacemos una errata en el nombre del campo: `DISTANSE` en lugar de `DISTANCE`.

```python
wrong = processing.run("native:buffer", {"INPUT": boundary, "DISTANSE": 1000, "OUTPUT": "memory:"})["OUTPUT"]
```

Ni error ni aviso. Miramos la superficie:

```python
next(wrong.getFeatures()).geometry().area() / 1_000_000
```

```
319.3071763902493
```

**En pocas palabras:** un campo con un nombre desconocido `processing.run` se lo salta en silencio, y para el campo de verdad, `DISTANCE`, toma el valor por defecto, 10 metros.

Ha salido una zona de 10 metros de anchura en lugar de un kilómetro. Las dos primeras preguntas las pasa: es mayor que el límite y lo contiene. Solo la atrapa la tercera: 319,3 km² está formalmente entre las cotas, pero casi pegado a la inferior, cuando con un kilómetro esperamos unos 411. Por eso, en el script, imprimiremos la superficie de la zona junto a sus cotas, y el ojo verá dónde está.

| | Con la errata `DISTANSE` | Bien, `DISTANCE` |
|---|---|---|
| mensaje de error | no | no |
| anchura de la zona | 10 m (valor por defecto) | 1000 m |
| superficie | 319,3 km² | 410,9 km² |
| «mayor que el límite», «contiene el límite» | sí | sí |
| cerca de los 411 km² esperados | no | sí |

Le damos un nombre a la zona:

```python
zone.setName("zone_1km")
```

## Pieza 5. Al archivo: GeoPackage

Las dos capas están de momento en memoria. Las escribimos en un archivo de formato **GeoPackage**, con la extensión `.gpkg`. Es un solo archivo en el que caben muchas capas a la vez, cada una con su nombre [4]. Nos viene bien: el límite y las zonas quedan juntos.

La dirección del archivo la montamos a partir del proyecto de QGIS:

```python
output_file = Path(QgsProject.instance().homePath()) / "output" / "boundary.gpkg"
```

```python
output_file.exists()
```

```
False
```

El archivo todavía no existe. Reúne capas en un GeoPackage la herramienta `native:package`. Tiene tres campos que nos hacen falta [5]:

| Campo | Qué escribimos |
|---|---|
| `LAYERS` | la lista de capas |
| `OUTPUT` | la dirección del archivo, como texto |
| `OVERWRITE` | `True`: si el archivo ya existe, primero se borra entero y se crea de nuevo; `False`: las capas se añaden al archivo existente |

Usamos `False`. Qué pasa en ese caso con una capa cuyo nombre ya está en el archivo, la documentación no lo dice [5]. Lo comprobaremos nosotros mismos cuando ejecutemos el script de zonas por segunda vez: si los objetos se añadieran a la capa anterior, en ella habría dos.

```python
saved = processing.run("native:package", {"LAYERS": [boundary, zone], "OUTPUT": str(output_file), "OVERWRITE": False})
```

`str(output_file)` convierte la dirección `Path` en un texto normal: el campo `OUTPUT` espera un texto. Las capas del archivo reciben los nombres de las propias capas, `boundary` y `zone_1km`. Para esto les dábamos nombres: dos capas llamadas `output` en un mismo archivo se confundirían.

```python
output_file.exists()
```

```
True
```

Ha aparecido el archivo. A este archivo lo llamamos **archivo de límites** hasta el final del libro.

Ahora abrimos una capa desde el archivo. La dirección de una capa en un GeoPackage es la dirección del archivo, una barra vertical y `layername=` con el nombre de la capa. El proveedor es `ogr`: lee los archivos con datos vectoriales [6].

```python
from_file = QgsVectorLayer(f"{output_file}|layername=zone_1km", "zone_1km", "ogr")
```

```python
from_file.isValid(), from_file.featureCount(), from_file.providerType(), from_file.crs().authid()
```

```
(True, 1, 'ogr', 'EPSG:25830')
```

La capa se ha abierto desde el archivo: un objeto, nuestro sistema de referencia de coordenadas. Esta capa ya no depende ni del servicio ni de la memoria.

## Al archivo del script

Lo reunimos todo en el script de zonas. Qué tiene de nuevo respecto a la consola:

- **Los márgenes, en un diccionario**, `zone_margins_m`: nombre de la capa → margen en metros. Las zonas las construye un bucle sobre el diccionario. Si hace falta una tercera zona, añadimos un par al diccionario.
- **Las comprobaciones están en el propio script** y lo detienen si la zona no contiene el límite o si su superficie se sale de las cotas.
- **Al final, el script pone en el proyecto las capas del archivo**, si todavía no están. El orden es tal que, en la lista de capas, el límite quede arriba y la zona grande, debajo.
- **Arriba, tres líneas `import`.** La consola de QGIS 4.4 importa `math`, `Path` y `processing` por sí sola, pero un script con las importaciones escritas de forma explícita no depende de qué se haya importado antes ni dónde.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `04_04_zones.py`. Es el **script de zonas**, y así lo llamaremos hasta el final del libro.

```python
# Boundary of one municipality and the zones around it, saved to output/boundary.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
# Margins: LineReach specification, section 3: lines 1 km, roads and fire stations 20 km.

import math
from pathlib import Path

import processing

# Take the data
municipality_code = 33033        # Lena
code_field = "CODIGO_INE"        # INE municipality code
zone_margins_m = {"zone_1km": 1000, "zone_20km": 20000}   # layer name -> margin in metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "boundary.gpkg"
layers = project.mapLayersByName("municipalities")

# Check the input
if not layers:
    raise ValueError("the project has no layer municipalities: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError("the layer municipalities did not load: check the internet connection")
if code_field not in municipalities.fields().names():
    raise ValueError(f"municipalities: no field {code_field}, the fields are {municipalities.fields().names()}")
if not output_file.parent.exists():
    raise ValueError(f"no folder {output_file.parent}: create the folder output in the workspace")
print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}")

# Select
boundary = processing.run("native:extractbyexpression", {
    "INPUT": municipalities,
    "EXPRESSION": f'"{code_field}" = {municipality_code}',
    "OUTPUT": "memory:",
})["OUTPUT"]
if boundary.featureCount() != 1:
    raise ValueError(f"{boundary.featureCount()} features with {code_field} = {municipality_code}, expected exactly 1")
boundary.setName("boundary")

# Calculate
zones = []                        # one zone layer per margin, in the same order
for zone_name, margin_m in zone_margins_m.items():
    zone = processing.run("native:buffer", {
        "INPUT": boundary,
        "DISTANCE": margin_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    zone.setName(zone_name)
    zones.append(zone)

# Check the result
boundary_feature = next(boundary.getFeatures())
boundary_geometry = boundary_feature.geometry()
boundary_km2 = boundary_geometry.area() / 1_000_000
perimeter_km = boundary_geometry.length() / 1000
print(f"boundary: {boundary_feature['CONCEJO']} ({municipality_code}), {boundary_km2:.1f} km2, perimeter {perimeter_km:.1f} km")
for zone in zones:
    margin_km = zone_margins_m[zone.name()] / 1000
    zone_geometry = next(zone.getFeatures()).geometry()
    zone_km2 = zone_geometry.area() / 1_000_000
    limit_km2 = boundary_km2 + perimeter_km * margin_km + math.pi * margin_km ** 2
    if not zone_geometry.contains(boundary_geometry):
        raise ValueError(f"{zone.name()} does not contain the boundary")
    if not boundary_km2 < zone_km2 <= limit_km2:
        raise ValueError(f"{zone.name()}: {zone_km2:.1f} km2 is outside the expected range, from {boundary_km2:.1f} to {limit_km2:.1f} km2")
    print(f"{zone.name()}: margin {margin_km} km, {zone_km2:.1f} km2, between {boundary_km2:.1f} and {limit_km2:.1f} km2")

# Save
processing.run("native:package", {
    "LAYERS": [boundary] + zones,
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layers {[layer.name() for layer in [boundary] + zones]}")

for layer_name in ["zone_20km", "zone_1km", "boundary"]:
    if project.mapLayersByName(layer_name):
        print(f"the project already has the layer {layer_name}: nothing to add")
    else:
        saved_layer = QgsVectorLayer(f"{output_file}|layername={layer_name}", layer_name, "ogr")
        if not saved_layer.isValid():
            raise ValueError(f"the layer {layer_name} did not open from {output_file.name}")
        project.addMapLayer(saved_layer)
        print(f"added to the project: {layer_name}, {saved_layer.featureCount()} feature, {saved_layer.crs().authid()}")
```

Las líneas que no se leen a la primera:

| Línea | Qué hace |
|---|---|
| `processing.run("...", {` … `})["OUTPUT"]` | el diccionario de campos se escribe en columna, un campo por línea; después de cerrar los paréntesis, tomamos de la respuesta la capa por su clave |
| `f'"{code_field}" = {municipality_code}'` | la expresión se monta a partir de la configuración: sale `"CODIGO_INE" = 33033` |
| `for zone_name, margin_m in zone_margins_m.items():` | recorre los pares del diccionario: el nombre de la capa y el margen; cada par se reparte entre dos nombres |
| `zone_margins_m[zone.name()]` | el margen de esta zona lo buscamos en el diccionario por el nombre de la capa |
| `if not boundary_km2 < zone_km2 <= limit_km2:` | una comparación doble: la superficie de la zona es mayor que la del límite y no mayor que la cota superior; `not` es «si no es así» |
| `{zone_km2:.1f}` | el número con un decimal |
| `[boundary] + zones` | el signo `+` une dos listas en una: el límite y todas las zonas |
| `output_file.parent` | la carpeta en la que está el archivo: `output` |
| `output_file.name` | el nombre del archivo sin carpetas: `boundary.gpkg` |

Pasamos por el bucle «Calculate» los dos pares del diccionario:

| Pasada | `zone_name` | `margin_m` | Qué hace Buffer | `zones` después de la pasada |
|---|---|---|---|---|
| 1 | `"zone_1km"` | `1000` | límite + 1000 m | `[zone_1km]` |
| 2 | `"zone_20km"` | `20000` | límite + 20 000 m | `[zone_1km, zone_20km]` |

Las dos zonas se construyen a partir del límite. La segunda no se construye a partir de la primera: entonces saldrían 21 km.

## Lo ejecutamos

Guardamos el script de zonas (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
municipalities: 78 features, EPSG:25830
boundary: LENA (33033), 318.4 km2, perimeter 95.3 km
zone_1km: margin 1.0 km, 410.9 km2, between 318.4 and 416.8 km2
zone_20km: margin 20.0 km, 3118.5 km2, between 318.4 and 3480.2 km2
saved: boundary.gpkg, layers ['boundary', 'zone_1km', 'zone_20km']
added to the project: zone_20km, 1 feature, EPSG:25830
added to the project: zone_1km, 1 feature, EPSG:25830
added to the project: boundary, 1 feature, EPSG:25830
```

En la lista de capas han aparecido tres capas nuevas, y en el mapa, el límite de Lena y dos marcos a su alrededor. Si la zona grande no se ve entera, hacemos clic con el botón derecho en la capa `zone_20km` y elegimos **Zoom to Layer(s)**.

Ejecutamos el script de zonas otra vez. Las cinco primeras líneas son las mismas, y las tres últimas, distintas:

```
the project already has the layer zone_20km: nothing to add
the project already has the layer zone_1km: nothing to add
the project already has the layer boundary: nothing to add
```

En el proyecto no se ha duplicado nada. ¿Y qué ha pasado con las capas del archivo de límites? Abrimos cada capa desde el archivo y contamos sus objetos; el nombre `output_file` la consola lo conoce después de **Run Script**. Después de la segunda línea del bucle pulsamos **Enter** una vez más, en una línea vacía.

```python
for layer_name in ["boundary", "zone_1km", "zone_20km"]:
    print(layer_name, QgsVectorLayer(f"{output_file}|layername={layer_name}", layer_name, "ogr").featureCount())
```

```
boundary 1
zone_1km 1
zone_20km 1
```

En cada capa sigue habiendo un solo objeto: con `"OVERWRITE": False`, una capa con el mismo nombre se sustituye por la nueva, no se amplía. Guardamos el proyecto: **Project → Save**.

## Comprobamos el resultado por una segunda vía

**El mismo buffer por otro camino.** La geometría tiene su propio método `buffer`: la distancia y el número de segmentos por cuarto de circunferencia [3]. La herramienta Buffer toma por defecto 5 segmentos. Si la herramienta y el método calculan lo mismo, las superficies coincidirán. Después de **Run Script**, el nombre `boundary_geometry` está en la consola:

```python
boundary_geometry.buffer(1000, 5).area() / 1_000_000
```

```
410.8970065571663
```

```python
boundary_geometry.buffer(20000, 5).area() / 1_000_000
```

```
3118.490154516635
```

410,9 y 3118,5 km²: las mismas cifras que ha impreso el script de zonas.

**Las cotas, calculadas antes de ejecutar.** Las dos zonas están entre sus cotas. La zona de 20 km (3118,5) queda bastante por debajo de su cota superior (3480,2), y la zona de 1 km casi llega a la suya. Se entiende: con un margen de 20 km, todos los entrantes y curvas del límite de menos de 40 km de anchura se solapan con las franjas de los dos lados, y la zona se suaviza.

**Con el ratón.** Activamos el ajuste (snapping) (**Project → Snapping Options…**, el botón del imán, **All Layers**) y después la herramienta **Measure Line** (**View → Measure → Measure Line**). En la ventana **Measure** elegimos las unidades **meters** y la opción **Cartesian**: la zona la hemos construido en el plano, y en él medimos. Hacemos clic en el límite de Lena en un tramo recto, después en el borde de la capa de la zona de 1 km justo enfrente, y terminamos con un clic derecho.

```{figure} ../images/ch04-04-measure-1km.png
:alt: Ventana Measure y línea de medición desde el límite de Lena hasta el borde de la zona de 1 km: 1000,000 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Ventana **Measure** y línea de medición desde el límite de Lena hasta el borde de la zona de 1 km: 1000,000 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Por el camino más corto, en un tramo recto del límite, salen 1000 m. Si el segundo clic no ha caído justo enfrente, la cifra será mayor: en diagonal hay más distancia.

En la capa de la zona de 20 km, exactamente 20 000 m con el ratón no salen. Hay dos razones. El ajuste lleva la línea de vértice a vértice, y eso rara vez es el camino más corto. Y el propio borde de la zona, en los redondeos, pasa un poco más cerca que el margen: la herramienta dibuja el arco con segmentos, y cada segmento recorta el arco.

```{figure} ../images/ch04-04-measure-20km.png
:alt: Línea de medición desde un vértice del borde de la zona de 20 km hasta un vértice del límite de Lena: 20 126,959 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Línea de medición desde un vértice del borde de la zona de 20 km hasta un vértice del límite de Lena: 20 126,959 m. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Cuánto recorta un segmento lo calculamos nosotros. Cinco segmentos por cuarto de circunferencia son 90° / 5 = 18° para cada uno. Los extremos del segmento están sobre la circunferencia, justo a la distancia del margen desde la esquina del límite. El punto medio del segmento está más cerca de la esquina: hasta él hay el margen multiplicado por el coseno de la mitad del ángulo, es decir, de 9°. La función `math.cos` espera el ángulo en radianes, y `math.radians` pasa los grados a radianes:

```python
1000 * math.cos(math.radians(9))
```

```
987.6883405951378
```

Con un margen de 1000 m, el punto medio del segmento queda a 987,7 m de la esquina: 12 m, o un 1,2 %, más cerca que el margen.

Ahora lo medimos en las propias zonas. Hace falta la distancia más corta entre el límite y el borde de la zona. El borde de un polígono como línea lo da el método `convertToType`: se le dice a qué tipo de geometría pasar, y `Qgis.GeometryType.Line` significa «línea». Tomamos la misma zona que en la primera comprobación, `boundary_geometry.buffer(1000, 5)`:

```python
edge_1km = boundary_geometry.buffer(1000, 5).convertToType(Qgis.GeometryType.Line)
```

El método `distance` da la distancia más corta entre dos geometrías, en las unidades de sus coordenadas, aquí en metros:

```python
boundary_geometry.distance(edge_1km)
```

```
973.5629463586273
```

Lo mismo para la zona de 20 km:

```python
edge_20km = boundary_geometry.buffer(20000, 5).convertToType(Qgis.GeometryType.Line)
```

```python
boundary_geometry.distance(edge_20km)
```

```
19494.59597316987
```

En el sitio más cercano, el borde de la zona de 1 km pasa a 974 m del límite, y el borde de la zona de 20 km, a 19 495 m. Es un 2,6 y un 2,5 % más cerca que el margen: más que el 1,2 % de nuestro cálculo. Entonces, en esos sitios el segmento abarca un arco de más de 18°. Cuánto, lo encontramos al revés: `math.acos` da el ángulo a partir del coseno, y `math.degrees` pasa los radianes a grados.

```python
2 * math.degrees(math.acos(973.5629463586273 / 1000))
```

```
26.408006142413168
```

Unos 26°. La causa está en cómo se construye el buffer por dentro. QGIS lo calcula con la biblioteca GEOS, y esta, en cada esquina saliente del límite, divide el arco del redondeo en un número entero de segmentos: el ángulo que gira el límite en ese sitio se divide entre 18° y se redondea al entero más próximo [8]. A un ángulo de 26,4° le corresponde 26,4 / 18 ≈ 1,47, es decir, un segmento y no dos, y ese segmento abarca todo el arco. Un solo segmento lo reciben los ángulos de hasta casi 27°; a partir de ahí ya son dos. Por tanto, el arco más ancho bajo un solo segmento es de 27°, y el punto medio de ese segmento queda de la esquina a la distancia del margen multiplicada por el coseno de 13,5°:

```python
round(1000 * math.cos(math.radians(13.5)), 1)
```

```
972.4
```

Con un margen de 1000 m son 972,4 m: en un redondeo, un segmento puede recortar hasta un 2,8 % del margen. Nuestros 2,6 y 2,5 % son el caso del límite de Lena, y caben en esa regla.

Para un marco con el que seleccionamos datos, eso basta. El arco lo hace más exacto el campo `SEGMENTS`. Lo comprobamos con 30 segmentos por cuarto de circunferencia:

```python
edge_fine = boundary_geometry.buffer(20000, 30).convertToType(Qgis.GeometryType.Line)
```

```python
boundary_geometry.distance(edge_fine)
```

```
19987.978391726712
```

Con 30 segmentos, la zona de 20 km solo se queda 12 m corta respecto al margen.

**El archivo vive sin el servicio.** Cerramos el proyecto (**Project → Close**) y volvemos a abrir `linereach_lena.qgz`. En la consola preguntamos los nombres de todas las capas del proyecto: `mapLayers()` entrega el diccionario de capas del proyecto, y `values()`, las propias capas.

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres en la respuesta puede ser otro. Lo importante es que en la lista están `boundary`, `zone_1km` y `zone_20km`: las tres capas nuevas se leen ahora del archivo de límites y se abrirán también sin internet.

## Anotamos la descarga en el registro de datos

Hoy hemos guardado por primera vez en nuestro disco datos de la fuente D1, el límite del servicio de IDEAS. En el registro de datos hay una tabla reservada para este día, «Downloads». Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/DATA.md`, y sustituimos la fila D1 de la última tabla. En lugar de `<date>` escribimos la fecha de hoy:

```markdown
| D1 | IDEAS WFS, `UnidadesAdministrativas:Concejos`; the boundary of the municipality is saved as `output/boundary.gpkg` in the workspace | the state of the service on the day of download | <date> | 78 municipalities, EPSG:25830; the file is not kept in this folder |
```

El servicio no tiene una fecha de versión que se pueda leer de la capa, así que escribimos con franqueza: el estado del servicio el día de la descarga. La línea de la versión de arriba del archivo también la actualizamos: `Version 0.2` y la fecha. Guardamos el archivo.

## Dato curioso

GeoPackage es un estándar abierto del consorcio OGC. El propio estándar lo describe como un formato abierto, independiente de la plataforma, portable y autodescriptivo para intercambiar datos geográficos [4]. Por dentro es un único archivo de base de datos SQLite: las capas son tablas, y en unas tablas auxiliares aparte se anota qué capas hay en el archivo y en qué sistema de referencia de coordenadas están. Por eso en un solo `.gpkg` caben nuestras tres capas, mientras que el viejo formato Shapefile necesitaba para cada capa varios archivos con el mismo nombre.

## Secretos del programador

**Primero la descripción, después la ejecución.** `processing.algorithmHelp("...")` antes de ejecutar por primera vez una herramienta nueva: los nombres de los campos se toman de la descripción, no de memoria.

**El nombre del campo, letra por letra.** Un campo desconocido `processing.run` se lo salta en silencio y toma el valor por defecto. Una errata en el nombre de un campo no da un error: da un resultado falso.

**Al resultado de una herramienta le preguntamos un número.** Cuántos objetos, qué superficie, entre qué cotas tiene que estar. Las cotas se calculan antes de ejecutar.

**Lo intermedio, en memoria; el resultado final, en un archivo.** `"memory:"` para los pasos que solo necesita el paso siguiente. A un archivo va lo que tiene que quedarse.

**El nombre de la capa, enseguida.** Una capa temporal se llama `output`. Mientras hay una sola, no estorba; cuando son tres, sin nombres no hay quien se aclare, y en el GeoPackage quedarán con esos nombres.

## Términos nuevos

| Término | Qué significa |
|---|---|
| Processing | el conjunto de herramientas de geoprocesamiento de QGIS; desde el código se accede con el módulo `processing` |
| algorithm (algoritmo) | una herramienta de Processing, tal como se la llama en el código |
| algorithm id (identificador del algoritmo) | el nombre de la herramienta para el código: `native:buffer`; antes de los dos puntos, quién la hizo |
| processing registry (registro de Processing) | la lista de todas las herramientas: `QgsApplication.processingRegistry()` |
| `processing.algorithmHelp` | la descripción de una herramienta: los campos, qué se puede escribir en ellos, los resultados |
| `processing.run` | la ejecución de una herramienta: el identificador y el diccionario de campos; la respuesta es un diccionario de resultados |
| parameter (parámetro del algoritmo) | un campo de la ventana de la herramienta; en el código, una clave del diccionario: `INPUT`, `DISTANCE`, `OUTPUT` |
| memory layer (capa en memoria) | una capa temporal sin archivo, con el proveedor `memory`; desaparece al cerrar QGIS |
| buffer (zona de influencia) | una zona a una distancia dada alrededor de una geometría |
| `contains` | método de la geometría: si contiene entera otra geometría |
| GeoPackage | el formato `.gpkg`: un solo archivo con muchas capas dentro |
| `ogr` | el proveedor de QGIS que lee archivos con datos vectoriales |
| `math.pi` | el número π del módulo `math` |
| `convertToType` | método de la geometría: pasarla a otro tipo; de polígono a línea, para obtener su borde |
| `distance` | método de la geometría: la distancia más corta hasta otra geometría |

## Si algo falla

Todos los mensajes son de QGIS 4.4 [7]; los leemos desde la última línea.

**Una errata en el identificador:**

```
_core.QgsProcessingException: Error: Algorithm native:bufer not found
```

El identificador lo cotejamos con la lista del registro.

**En un campo se ha escrito lo que no es.** Por ejemplo, un texto en lugar de un número en `DISTANCE`:

```
_core.QgsProcessingException: Unable to execute algorithm
Incorrect parameter value for DISTANCE
```

La última línea nombra el campo. Qué se puede escribir en él lo miramos en la descripción de la herramienta.

**Se ha olvidado el campo `OUTPUT`:**

```
_core.QgsProcessingException: Unable to execute algorithm
Could not create destination layer for OUTPUT: no value specified for parameter
```

`OUTPUT` no tiene valor por defecto: dónde escribir el resultado hay que decirlo siempre.

**A la entrada no hay una capa.** Por ejemplo, en `INPUT` se ha escrito el texto `"no such layer"`, y en el proyecto no hay ninguna capa con ese nombre. En la última línea del mensaje, las palabras `no such layer` son el texto que hemos escrito:

```
_core.QgsProcessingException: Unable to execute algorithm
Could not load source layer for INPUT: no such layer not found
```

**Una errata en la clave de la respuesta:**

```
KeyError: 'OUTPU'
```

La respuesta es un diccionario normal. El nombre del resultado se toma del apartado **Outputs** de la descripción.

**Una errata en el nombre de un campo**: el error es silencioso, no hay mensaje. La zona se construye con el valor por defecto, 10 m. En el script de zonas se ve por la línea de la superficie: `319.3 km2` con cotas de 318.4 a 416.8, casi en la inferior. Cotejamos los nombres de los campos con la descripción.

**`ValueError: no folder … output`**: en la carpeta de trabajo no está la carpeta `output`. La creamos y volvemos a ejecutar.

**`ValueError: the project has no layer municipalities…`**: primero el script de municipios, y después guardar el proyecto.

**La capa del archivo no se ha abierto (`isValid()` responde `False`)**: una errata en el nombre de la capa después de `layername=`, o en lugar de la barra vertical `|` hay otro signo. Los nombres de las capas del archivo son los que tenían las capas al guardarlas.

**La distancia en grados.** Si la capa de entrada está en un sistema de referencia de coordenadas en grados, por ejemplo EPSG:4326, `DISTANCE: 1000` son mil grados. Antes del buffer miramos `crs().authid()`: tiene que ser EPSG:25830.

## Sus datos

En el script de zonas cambie una línea, `municipality_code`, por el código INE de su municipio. Si la capa de municipios se ha tomado de otro servicio, cambie también `code_field`, y el sistema de referencia de coordenadas de la capa tiene que estar en metros. Mire las líneas con las superficies: la zona de 1 km suele quedar cerca de la cota superior, y la de 20 km, bastante por debajo. Cuanto más recortado sea el límite, más lejos quedará la superficie de la zona de la cota superior. No cambie el nombre del archivo `boundary.gpkg`: está en la carpeta de trabajo de su municipio, y por la carpeta se ve de quién es el límite.

## Tres preguntas para pensar

1. ¿Por qué una errata en el identificador de la herramienta detiene el código, y una errata en el nombre de un campo no? ¿Qué se deduce de ello?

:::{dropdown} Respuesta
Una herramienta con un identificador desconocido no existe, y no hay nada que ejecutar: `processing.run` se detiene con «Algorithm … not found». En cambio, el diccionario de campos lo lee por los nombres que conoce: se salta un nombre desconocido y, para el campo de verdad, toma el valor por defecto. La ejecución sale adelante, y el resultado es falso. Por eso los nombres de los campos los tomamos de la descripción de la herramienta, y al resultado siempre le preguntamos un número que se pueda comparar con el esperado.
:::

2. ¿Para qué comprobar la superficie de la zona con las cotas, si ya hemos comprobado que la zona es mayor que el límite y que lo contiene?

:::{dropdown} Respuesta
Las dos primeras comprobaciones las pasa cualquier zona, incluso una de 10 metros de anchura. Atrapan un error grueso: que la zona no se haya construido o que se haya construido en otro sitio. Las cotas dicen cuál tiene que ser la superficie con nuestro margen: con 1 km, unos 411 km², un poco por debajo de la cota superior de 416,8. Una zona de 319,3 km² está formalmente entre las cotas, pero junto a la inferior, y en la línea impresa se ve enseguida.
:::

3. ¿En qué se diferencia una capa en memoria de una capa del archivo de límites, y por qué ponemos en el proyecto la segunda?

:::{dropdown} Respuesta
La capa en memoria no tiene archivo: desaparece cuando se cierra QGIS, y el proyecto no podría volver a abrirla. La capa del archivo de límites se lee del disco cada vez que se abre el proyecto y no depende ni de la memoria ni del servicio. Por eso los pasos intermedios los tenemos en memoria, y al proyecto y al trabajo posterior va lo que está escrito en un archivo.
:::

## Tres ejercicios

1. Construya en la consola una zona de 5 km alrededor de Lena y averigüe su superficie. Antes de ejecutar, calcule la cota superior. El script de zonas tiene que estar ya ejecutado: así la consola conoce la capa `boundary`.

:::{dropdown} Respuesta
La cota superior, antes de ejecutar:

```python
round(318.355 + 95.261 * 5 + math.pi * 5 ** 2, 1)
```

```
873.2
```

La zona:

```python
zone_5km = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": 5000, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
round(next(zone_5km.getFeatures()).geometry().area() / 1_000_000, 1)
```

```
810.6
```

810,6 km²: mayor que el límite (318,4) y menor que la cota superior (873,2). La zona queda más lejos de la cota superior que la zona de 1 km: con 5 km se solapan más curvas del límite. Para que la zona entrara en el archivo de límites, en el script de zonas bastaría con añadir al diccionario `zone_margins_m` el par `"zone_5km": 5000`.
:::

2. La superficie de la zona de 1 km la hemos calculado en el plano UTM. ¿Cuánto saldrá sobre el elipsoide? Tome la capa de la zona de 1 km del proyecto y calcule las dos superficies.

:::{dropdown} Respuesta
```python
zone_1km = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
zone_1km_geometry = next(zone_1km.getFeatures()).geometry()
```

```python
crs = zone_1km.crs()
```

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
```

```python
distance_area.setEllipsoid(crs.ellipsoidAcronym())
```

```
True
```

```python
round(zone_1km_geometry.area() / 1_000_000, 3), round(distance_area.measureArea(zone_1km_geometry) / 1_000_000, 3)
```

```
(410.897, 410.691)
```

En el plano UTM, 410,897 km²; sobre el elipsoide, 410,691. Una diferencia de 0,2 km², el mismo 0,05 % que en la propia Lena: aquí el mapa UTM está un poco estirado. `QgsDistanceArea` mide longitudes y superficies sobre el elipsoide; el elipsoide lo tomamos del sistema de referencia de coordenadas de los datos. Para un marco con el que seleccionamos datos, la diferencia no importa, pero para una superficie en un informe tomaríamos el elipsoide.
:::

3. El margen para las carreteras es de 20 km. ¿Cuántos minutos se tarda en recorrer 20 km por una carretera `primary` (80 km/h), por una calle `residential` (50 km/h) y por un camino de tierra `track` (30 km/h)? Calcúlelo con un diccionario y un bucle.

:::{dropdown} Respuesta
```python
speeds_kmh = {"primary": 80, "residential": 50, "track": 30}
```

```python
for road_class, speed_kmh in speeds_kmh.items():
    print(f"{road_class}: 20 km at {speed_kmh} km/h -> {20 / speed_kmh * 60:.0f} min")
```

```
primary: 20 km at 80 km/h -> 15 min
residential: 20 km at 50 km/h -> 24 min
track: 20 km at 30 km/h -> 40 min
```

Después de la segunda línea del bucle pulsamos **Enter** una vez más, en una línea vacía. La longitud dividida entre la velocidad da horas, y multiplicada por 60, minutos; `:.0f` imprime el número sin decimales. Por una carretera principal, 20 km son un cuarto de hora. Por tanto, el margen de 20 km abarca los parques de bomberos que están a unos 15 minutos del límite por una buena carretera, y es una cota inferior del tiempo: con los límites de velocidad.
:::

## Notas y fuentes

1. QGIS Python API 4.4, `QgsProcessingRegistry`: `algorithms`, `algorithmById`. <https://qgis.org/pyqgis/4.4/core/QgsProcessingRegistry.html>
2. QGIS User Guide 4.4, «Using processing algorithms from the console»: la lista de algoritmos del registro, `processing.algorithmHelp`, `processing.run` con un diccionario de parámetros y un diccionario de resultados, el valor `'memory:'`. <https://docs.qgis.org/4.4/en/docs/user_manual/processing/console.html> (consultado el 12.12.2026).
3. QGIS Python API 4.4, `QgsGeometry`: `buffer`, `contains`, `area`, `length`. <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
4. Open Geospatial Consortium, GeoPackage: un formato abierto, independiente de la plataforma, portable y autodescriptivo para intercambiar datos geográficos. <https://www.geopackage.org/> (consultado el 12.12.2026).
5. QGIS User Guide 4.4, Processing algorithms: Package layers (el parámetro `OVERWRITE`), Buffer, Extract by expression. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/database.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorselection.html> (consultado el 12.12.2026).
6. PyQGIS Developer Cookbook, Loading Layers: el proveedor `ogr`, la dirección de una capa en un GeoPackage con `|layername=`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/loadlayer.html> (consultado el 12.12.2026).
7. Las respuestas del código y las distancias del borde de las zonas al límite las obtuvimos el 12.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS), y las del servicio WFS de IDEAS, el mismo día. LineReach, pliego de condiciones (`docs/SPEC.md`), apartado 3. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md> Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
8. GEOS 3.15.0 (la versión que lleva QGIS 4.4.0), código fuente de la construcción del buffer, archivo `OffsetSegmentGenerator.cpp`, función `addDirectedFillet`: el número de segmentos de una esquina es el ángulo de giro dividido entre el paso (90° entre el número de segmentos por cuarto de circunferencia) y redondeado al entero. <https://github.com/libgeos/geos/blob/3.15.0/src/operation/buffer/OffsetSegmentGenerator.cpp> ; QGIS 4.4 calcula el buffer con esta biblioteca: `QgsGeometry::buffer` llama a `QgsGeos::buffer`. <https://github.com/qgis/QGIS/blob/release-4_4/src/core/geometry/qgsgeometry.cpp> (consultado el 27 y el 28.12.2026).
