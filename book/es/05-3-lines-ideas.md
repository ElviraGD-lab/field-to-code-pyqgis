---
title: "El tercer mapa: las líneas de IDEAS"
---

## Dónde lo dejamos

En el archivo de líneas hay dos capas: las líneas de la BTN (57 objetos, 221,8 km) y las líneas de OpenStreetMap (132 objetos, 231,0 km). Los dos mapas son actuales. Hay además un tercero, regional: el mapa topográfico de Asturias a escala 1:5000. Es más antiguo, pero más detallado. La herramienta calcula con dos mapas, y el tercero lo necesita LineReach study: en su plan se comparan tres. Allí mismo está la condición: el tercer mapa se toma solo si su licencia lo permite [7].

Los archivos y las capas de la lección. Dos nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `zone_1km` | **capa de la zona de 1 km** | el límite de Lena ampliado 1 km |
| `output/lines.gpkg` | **archivo de líneas** | archivo de resultados: las líneas de la zona, una capa por fuente |
| `scripts/05_03_lines_ideas.py` | **script de líneas IDEAS** | script nuevo: toma las líneas del servicio de IDEAS, deja las que están en la zona y las guarda |
| capa `lines_ideas` | **capa de líneas IDEAS** | capa nueva: las líneas del mapa 1:5000 en la zona de 1 km |

## Preparación: el proyecto e internet

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). Las respuestas de esta lección son las nuestras [6]. Preguntamos qué capas hay en el proyecto:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta `zone_1km` y `boundary`. Hoy los datos llegan de un servicio, así que hace falta internet.

## Qué queremos saber

Por dónde pasan las líneas según el mapa 1:5000, y si hemos recibido todas las líneas.

La segunda pregunta suena rara: si pedimos una capa, ¿no la entregará entera el servicio? Hoy veremos que no siempre. Las preguntas son cuatro:

1. Si se puede tomar esta capa: qué dice su licencia.
2. Qué hay en la capa y qué no hay.
3. Cuántos objetos ha entregado el servicio y cuántos hay en realidad.
4. Cómo pedir para recibir todo lo que hace falta.

El código nuevo pertenece a la capa de QGIS.

La comprobación de la lección:
- en el archivo de líneas hay tres capas: `lines_btn`, `lines_osm`, `lines_ideas`;
- el número de objetos que hemos recibido del servicio es menor que su límite;
- el mismo número lo da el propio servicio cuando se lo preguntamos de otra forma, desde el navegador.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Líneas eléctricas del mapa 1:5000, toda Asturias | IDEAS, servicio «Servicios e Instalaciones», capa `Líneas_eléctricas` | vuelo de 2003 | EPSG:25830 | servicio WFS; lo abrimos desde el código |
| Zona de 1 km | capa de la zona de 1 km | nuestro archivo | EPSG:25830 | ya está en el proyecto de QGIS |

### Primero, la licencia

En el registro de datos esta fuente todavía no está: la anotaremos hoy, cuando confirmemos la licencia de la propia capa. La confirmación la buscamos en la fuente: en la descripción del servicio.

Abrimos en el navegador la página de la capa: <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> [1]. En ella hay tres líneas que nos hacen falta:

| Línea de la página | Qué pone | Qué significa para nosotros |
|---|---|---|
| **Description** | líneas eléctricas del Mapa Topográfico de Asturias 1:5.000, Fecha vuelo 2003 | el mapa se hizo con un vuelo de 2003 |
| **Copyright Text** | Servicio de Cartografía del Principado de Asturias | el titular de los datos |
| **MaxRecordCount** | 1000 | esta cifra la recordamos: nos hará falta |

La licencia la da el servicio en su descripción general, el catálogo del servicio: es su respuesta a la petición `GetCapabilities`. Lo abrimos en el navegador:

```
https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer?service=WFS&request=GetCapabilities&version=2.0.0
```

La respuesta es larga. Buscamos en ella, con la búsqueda en la página (**Cmd+F** en macOS, **Ctrl+F** en Windows y Linux), la palabra `AccessConstraints`: así se llama en el catálogo la línea con las condiciones de acceso a los datos. En ella figura «CC BY 4.0 Principado de Asturias» [2]. Si el navegador muestra la respuesta como texto seguido, sin palabras entre los signos `<` y `>`, buscamos las propias palabras «CC BY 4.0». Es la misma licencia que la de los límites municipales: se puede usar, y la atribución es obligatoria. Las condiciones de IDEAS piden citar la fuente con las palabras «Origen de los datos: Administración del Principado de Asturias», con un enlace a su sitio web, e indicar la fecha de la última actualización de los datos [3]. La licencia, el nombre de la capa y el año del vuelo los añadimos nosotros. Para nuestra capa:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)
```

El servicio no da una fecha de última actualización para esta capa: en su descripción solo está el año del vuelo, 2003 [1]. Ese es el que escribimos. La condición se cumple: tomamos la capa. Las cifras de esta lección se obtuvieron del servicio el 14.12.2026. El servicio está vivo: si actualizan sus datos, las cifras que obtengamos pueden ser otras, y no será un error del código.

Las atribuciones de los mapas y las tablas de esta lección remiten a los titulares de los datos: Instituto Geográfico Nacional, <https://www.ign.es/>; Administración del Principado de Asturias, <https://www.asturias.es/>; OpenStreetMap, <https://www.openstreetmap.org/copyright>.

## La idea de la lección: pedirlo todo o pedir lo nuestro

```
service: 11 138 lines                   service: 11 138 lines
        |                                       |
   "give me the layer"                    "give me this rectangle"
        |                                       |
  first 1000 lines only                   609 lines: all of the rectangle
        |                                       |
   clip by the zone                        clip by the zone
        |                                       |
  214 lines, 200.4 km                     381 lines, 252.5 km
  incomplete, no error                    complete
```

A la izquierda, el camino que parece natural. A la derecha, el camino que seguiremos al final. Seguimos por piezas: la capa, el primer intento, cuánto ha llegado, la petición por rectángulo y qué ha salido.

## Pieza 1. La capa del servicio

Una capa de un servicio WFS ya la abrimos cuando tomamos los municipios. La dirección consta de las mismas partes: la dirección del servicio, el nombre de la capa, el sistema de referencia de coordenadas y la versión.

```python
url = "https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer"
```

```python
uri = f"url='{url}' typename='ServiciosInstalaciones:Líneas_eléctricas' srsname='EPSG:25830' version='2.0.0'"
```

En el nombre de la capa hay dos letras con tilde: `Líneas_eléctricas`. Hay que teclearlas exactamente así. Con el nombre sin tildes, la capa no se abre.

```python
ideas = QgsVectorLayer(uri, "ideas_asturias", "WFS")
```

```python
ideas.isValid(), ideas.featureCount(), ideas.crs().authid()
```

```
(True, 11138, 'EPSG:25830')
```

La capa se ha abierto, tiene 11 138 líneas, y están ya en metros: el propio servicio entrega EPSG:25830. No hace falta reproyectar.

```python
ideas.fields().names()
```

```
['objectid', 'COD', 'TIPO', 'st_length_shape_']
```

```python
first = next(ideas.getFeatures())
```

```python
first.attributes()
```

```
[1, 90310, 'Línea eléctrica', 39.31554403]
```

Hay cuatro campos: el número, un código, el tipo en palabras y la longitud. No hay tensión. Este mapa sabe dónde está una línea, pero no cómo es.

## Pieza 2. El primer intento

Recortamos la capa por la zona, como hicimos con los otros dos mapas:

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
first_try = processing.run("native:clip", {"INPUT": ideas, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
first_try.featureCount(), first_try.crs().authid()
```

```
(214, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in first_try.getFeatures()) / 1000
```

```
200.4123580986945
```

214 líneas y 200,4 km. No hay errores. La cifra es del mismo orden que en la BTN y en OpenStreetMap, y parece verosímil: el mapa es antiguo, y podía haber menos líneas. Es fácil quedarse aquí.

## Pieza 3. Cuánto ha llegado en realidad

Comprobamos lo que normalmente no se comprueba. La capa dice que hay 11 138 líneas. Las pedimos todas y las contamos:

```python
received = list(ideas.getFeatures())
```

```python
len(received), ideas.featureCount()
```

```
(1000, 11138)
```

Han llegado exactamente mil de once mil. Es la misma cifra de la página de la capa, `MaxRecordCount`: el servicio no entrega más de 1000 objetos por petición. Los demás no los ha entregado. En su respuesta el servicio escribe las dos cifras: cuántos objetos cumplen la petición, `numberMatched` (11 138), y cuántos ha entregado, `numberReturned` (1000) [8]; de ahí sabe la capa sus 11 138. Pero QGIS no nos ha mostrado esa diferencia: ni un error ni un aviso.

Por tanto, el primer intento no recortó por la zona el mapa entero, sino solo sus mil primeras líneas, por orden de número. Los 200,4 km son la longitud de las líneas de la zona que tuvieron la suerte de caer entre las mil primeras.

**En pocas palabras:** el número de objetos de una capa y el número de objetos que han llegado son números distintos. Los cotejamos siempre que los datos vienen de un servicio.

Con los municipios no pasó, por una razón sencilla: son 78, menos de mil.

## Pieza 4. Pedir solo nuestro rectángulo

Toda Asturias no nos hace falta. Nos hacen falta las líneas cercanas a Lena. Le pedimos al servicio que entregue solo los objetos que caen en el rectángulo que rodea nuestra zona. Para eso se añade a la dirección de la capa una parte más:

```python
uri_rectangle = uri + " restrictToRequestBBOX='1'"
```

`restrictToRequestBBOX='1'` le dice a QGIS: cuando hagan falta los objetos de un rectángulo, pregunta al servicio precisamente por ese rectángulo, no por toda la capa. En la ventana de QGIS, el mismo ajuste se llama **Only request features overlapping the view extent** [4].

```python
ideas = QgsVectorLayer(uri_rectangle, "ideas_asturias", "WFS")
```

El rectángulo que rodea la zona lo entrega el método `extent()`:

```python
zone.extent().toString(0)
```

```
'257859,4759479 : 282170,4788313'
```

Dos esquinas del rectángulo, en metros: la inferior izquierda y la superior derecha. El método `toString(0)` muestra el rectángulo como texto; el 0 significa «sin decimales». Ahora, la petición. `QgsFeatureRequest` ya lo usamos con una expresión; también tiene la selección por rectángulo, `setFilterRect` [5]:

```python
in_rectangle = list(ideas.getFeatures(QgsFeatureRequest().setFilterRect(zone.extent())))
```

```python
len(in_rectangle)
```

```
609
```

609 líneas. Es menos de mil, así que el servicio ha entregado el rectángulo entero y no ha cortado nada. Ahora sí se puede recortar por la zona:

```python
lines_ideas = processing.run("native:clip", {"INPUT": ideas, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_ideas.featureCount(), lines_ideas.crs().authid()
```

```
(381, 'EPSG:25830')
```

```python
sum(feature.geometry().length() for feature in lines_ideas.getFeatures()) / 1000
```

```
252.48855345722976
```

| | La capa entera, y después el recorte | El rectángulo, y después el recorte |
|---|---|---|
| llegado del servicio | 1000 de 11 138 | 609 de 609 |
| líneas en la zona | 214 | 381 |
| longitud en la zona | 200,4 km | 252,5 km |
| error o aviso | no | no |

El primer intento perdió 52,1 km, la quinta parte de la longitud, y no dio ninguna señal.

Comprobamos el recorte con una cuenta. El rectángulo es más ancho que la zona, así que no todas las 609 líneas tienen puntos en común con ella. El método de la geometría `intersects` responde si dos geometrías tienen puntos en común:

```python
zone_geometry = next(zone.getFeatures()).geometry()
```

```python
len([feature for feature in in_rectangle if feature.geometry().intersects(zone_geometry)])
```

```
381
```

De las 609 líneas del rectángulo, 381 tienen puntos en común con la zona. El mismo número de objetos que ha dado el recorte.

## Pieza 5. Qué ha salido

```python
{feature["TIPO"] for feature in lines_ideas.getFeatures()}
```

```
{'Línea eléctrica'}
```

Las 381 líneas tienen un solo tipo. No hay por dónde dividirlas.

```python
lengths = sorted([feature.geometry().length() for feature in lines_ideas.getFeatures()])
```

```python
round(lengths[0], 1), round(lengths[-1], 1)
```

```
(4.3, 7007.1)
```

```python
len([length for length in lengths if length < 100])
```

```
100
```

El objeto más corto mide 4,3 metros; el más largo, 7 kilómetros; y cien objetos miden menos de cien metros. El mapa 1:5000 dibuja las líneas en trozos pequeños.

Los tres mapas, uno al lado del otro:

| Mapa | Objetos en la zona | Longitud en la zona | Qué sabe de la tensión | Antigüedad de los datos |
|---|---|---|---|---|
| BTN | 57 | 221,8 km | cuatro clases | líneas dadas de alta entre 2016 y 2025 |
| OpenStreetMap | 132 | 231,0 km | el valor exacto, pero no en todas | datos hasta el 13.12.2026 |
| IDEAS 1:5000 | 381 | 252,5 km | nada | vuelo de 2003 |

El mapa más antiguo es el que tiene más líneas. Por qué, no se puede decir solo con las sumas: puede que las líneas se hayan soterrado, desmantelado o, simplemente, no se hayan dibujado en los mapas nuevos. Es una pregunta para la comparación de los mapas sitio por sitio, no para tres cifras.

## Al archivo del script

Lo reunimos todo en el script de líneas IDEAS. Qué tiene de nuevo respecto a la consola:

- **El límite del servicio, escrito como configuración**: `service_limit = 1000`, con un comentario que dice qué es esa cifra. La tomamos de la página de la capa, de la línea **MaxRecordCount**.
- **El propio script comprueba que la respuesta está completa.** Si en el rectángulo hay 1000 objetos o más, se detiene: la respuesta del servicio podría estar cortada.
- **El recorte se coteja con una cuenta:** el número de objetos después del recorte es igual al número de líneas del rectángulo que tienen puntos en común con la zona.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` con el nombre `05_03_lines_ideas.py`. Es el **script de líneas IDEAS**, y así lo llamaremos hasta el final del libro.

```python
# Power lines of the 1:5000 map of Asturias (IDEAS) inside the 1 km zone, added to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project. The service needs the internet.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

from pathlib import Path

import processing
from qgis.core import QgsFeatureRequest, QgsProject, QgsVectorLayer

# Take the data
url = "https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer"
type_name = "ServiciosInstalaciones:Líneas_eléctricas"
service_limit = 1000                     # the service gives at most 1000 features per request
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")
uri = f"url='{url}' typename='{type_name}' srsname='{target_crs}' version='2.0.0' restrictToRequestBBOX='1'"

# Check the input
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
ideas = QgsVectorLayer(uri, "ideas_asturias", "WFS")
if not ideas.isValid():
    raise ValueError(f"the layer {type_name} did not open: check the internet and the name of the layer")
if ideas.crs().authid() != target_crs:
    raise ValueError(f"{type_name} came in {ideas.crs().authid()}, expected {target_crs}")
print(f"{ideas.name()}: {ideas.featureCount()} features in the service, {ideas.crs().authid()}")

# Select
in_rectangle = list(ideas.getFeatures(QgsFeatureRequest().setFilterRect(zone.extent())))
print(f"in the rectangle of zone_1km: {len(in_rectangle)} features, the limit of the service is {service_limit}")
if len(in_rectangle) >= service_limit:
    raise ValueError(f"the rectangle holds {len(in_rectangle)} features: the service cuts the answer at {service_limit}, the result would be incomplete")
lines_ideas = processing.run("native:clip", {
    "INPUT": ideas,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_ideas.setName("lines_ideas")

# Calculate
total_km = sum(feature.geometry().length() for feature in lines_ideas.getFeatures()) / 1000
zone_geometry = next(zone.getFeatures()).geometry()
touching = len([feature for feature in in_rectangle if feature.geometry().intersects(zone_geometry)])

# Check the result
if lines_ideas.featureCount() == 0:
    raise ValueError("no IDEAS power line inside zone_1km")
if lines_ideas.crs().authid() != target_crs:
    raise ValueError(f"lines_ideas is in {lines_ideas.crs().authid()}, expected {target_crs}")
if lines_ideas.featureCount() != touching:
    raise ValueError(f"the clip gave {lines_ideas.featureCount()} features, but {touching} features of the rectangle touch the zone")
zone_with_tolerance = zone_geometry.buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_ideas.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['objectid']} goes outside zone_1km")
print(f"lines_ideas: {lines_ideas.featureCount()} features, {lines_ideas.crs().authid()}, {total_km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_ideas],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_ideas.name()}")

if project.mapLayersByName("lines_ideas"):
    print("the project already has the layer lines_ideas: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_ideas", "lines_ideas", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_ideas did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_ideas, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Las líneas que no se leen a la primera:

| Línea | Qué hace |
|---|---|
| `QgsFeatureRequest().setFilterRect(zone.extent())` | la petición: solo los objetos del rectángulo que rodea la zona |
| `if len(in_rectangle) >= service_limit:` | ¿ha llegado tanto como lo máximo que entrega el servicio? Entonces la respuesta podría estar cortada |
| `feature.geometry().intersects(zone_geometry)` | si la línea tiene puntos en común con la zona |
| `lines_ideas.featureCount() != touching` | el recorte no ha dado tantos objetos como líneas tienen puntos en común con la zona |

## Lo ejecutamos

Guardamos el script de líneas IDEAS y pulsamos **Run Script**:

```
ideas_asturias: 11138 features in the service, EPSG:25830
in the rectangle of zone_1km: 609 features, the limit of the service is 1000
lines_ideas: 381 features, EPSG:25830, 252.5 km
saved: lines.gpkg, layer lines_ideas
added to the project: lines_ideas, 381 features, EPSG:25830
```

En la lista de capas ha aparecido `lines_ideas`. Le damos un tercer color.

```{figure} ../images/ch05-03-three-maps.png
:alt: Mapa del proyecto de QGIS: el límite de Lena, la zona de 1 km y tres capas de líneas de colores distintos, con `lines_ideas` encima. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa del proyecto de QGIS: el límite de Lena, la zona de 1 km y tres capas de líneas de colores distintos, con `lines_ideas` encima. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Ejecutamos el script otra vez: todo igual, y la última línea, distinta.

```
the project already has the layer lines_ideas: nothing to add
```

Guardamos el proyecto: **Project → Save**.

## Comprobamos el resultado por una segunda vía

**Preguntamos al servicio de otra forma.** El mismo servicio tiene una segunda entrada: no WFS, sino una página de consultas. Sabe responder con un solo número: cuántos objetos cumplen una condición. Abrimos en el navegador la dirección:

```
https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6/query?where=1%3D1&returnCountOnly=true&f=json
```

```
{"count":11138}
```

En total hay 11 138 líneas, como dijo la capa. Ahora, la misma pregunta para nuestro rectángulo. Sus esquinas ya las conocemos: `257859,4759479` y `282170,4788313`.

```
https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6/query?where=1%3D1&geometry=257859,4759479,282170,4788313&geometryType=esriGeometryEnvelope&inSR=25830&spatialRel=esriSpatialRelIntersects&returnCountOnly=true&f=json
```

```
{"count":609}
```

609: tantas como ha recibido nuestra petición desde QGIS. Dos entradas distintas del servicio dan el mismo número.

**Las tres capas, en su sitio.**

```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

El bucle se termina en la consola como siempre: después de la última línea pulsamos **Enter** otra vez, en una línea vacía.

```python
for name in ["lines_btn", "lines_osm", "lines_ideas"]:
    layer = QgsVectorLayer(f"{lines_file}|layername={name}", name, "ogr")
    km = sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000
    print(f"{name}: {layer.featureCount()} features, {km:.1f} km")
```

```
lines_btn: 57 features, 221.8 km
lines_osm: 132 features, 231.0 km
lines_ideas: 381 features, 252.5 km
```

**Con el ratón.** Clic derecho en la capa `lines_ideas` y **Open Attribute Table**: en el título de la ventana, 381 objetos; en el campo `TIPO`, el mismo valor en todas partes.

## Anotamos en el registro de datos

Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/DATA.md`. Esta fuente todavía no está en el registro, así que añadimos cuatro líneas y actualizamos la línea de la versión. MTA05, en la primera de ellas, es el nombre abreviado del mapa, Mapa Topográfico de Asturias 1:5.000.

En la primera tabla, «Sources», después de la fila D3 añadimos la fila D3b. La licencia la escribimos tal como la da el propio servicio y, en lugar de `<date>`, ponemos el día en que leímos su descripción:

```markdown
| D3b | IDEAS, Principado de Asturias: power lines of the 1:5000 topographic map of Asturias (MTA05), flight of 2003 | overhead lines | IDEAS, WFS service "Servicios e Instalaciones", layer `Líneas_eléctricas` | CC BY 4.0, as the service itself states (`AccessConstraints` of its WFS capabilities: "CC BY 4.0 Principado de Asturias"; read on <date>) |
```

En el apartado «Attribution» añadimos una línea:

```markdown
- D3b: `Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)`, linked to [asturias.es](https://www.asturias.es/)
```

En el apartado «Conditions» añadimos la línea D3b:

```markdown
- **D3b.** Licence confirmed for this layer before the download for the tool. The service returns at most 1,000 features per request: the layer is read by the rectangle of the zone, and the number of features received is checked against that limit.
```

En la tabla «Downloads», después de la fila D3, añadimos la fila D3b; en lugar de `<date>`, el día de la descarga:

```markdown
| D3b | IDEAS WFS, `ServiciosInstalaciones:Líneas_eléctricas`, read by the rectangle of the 1 km zone | flight of 2003 | <date> | 609 features in the rectangle, 381 inside the zone, EPSG:25830; the result is kept in `output/lines.gpkg` of the workspace, not in this folder |
```

Arriba del archivo actualizamos la línea de la versión: `Version 0.5` y la fecha. Después, el ciclo de trabajo de git:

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
git commit -m "Data register: IDEAS 1:5000 lines, licence confirmed and layer read"
```

```bash
git push
```

## Dato curioso

El límite de mil objetos no es un fallo del servicio, sino su protección: sin él, una sola petición de «dámelo todo» podría tener ocupado el servidor mucho tiempo. Muchos servicios tienen un límite así, y cada uno el suyo. Lo malo es otra cosa: en QGIS, una capa con la lista cortada tiene exactamente el mismo aspecto que una completa. Por eso la cifra de la página de la capa, `MaxRecordCount`, conviene leerla antes de la primera petición, y no después de un resultado raro.

## Secretos del programador

**Cuánto se ha prometido y cuánto ha llegado.** `featureCount()` dice cuántos objetos hay en la capa. `len(list(layer.getFeatures()))` dice cuántos nos han llegado. En un servicio, estos números pueden no coincidir.

**Pedir solo lo nuestro.** Una petición por rectángulo es más rápida, más ligera para el servicio y, sobre todo, cabe en su límite.

**Un número redondo en la respuesta es un motivo para pararse.** Exactamente 1000, exactamente 500, exactamente 10 000 objetos casi siempre significan un límite, no los datos.

**Un resultado verosímil no es un resultado correcto.** Los 200,4 km parecían razonables. El error no lo encontró la intuición, sino el cotejo de dos números.

**La licencia se lee en la fuente.** No en un artículo ajeno ni de memoria, sino en la descripción del propio servicio, y anotamos cuándo la leímos.

## Términos nuevos

| Término | Qué significa |
|---|---|
| IDEAS | Infraestructura de Datos Espaciales de Asturias, el servicio de datos geográficos del Principado de Asturias |
| MTA05 | Mapa Topográfico de Asturias a escala 1:5000 |
| `MaxRecordCount` | el número máximo de objetos que un servicio entrega por petición |
| bounding box (rectángulo envolvente) | el rectángulo con los lados paralelos a los ejes de coordenadas en el que cabe un objeto o una capa |
| `restrictToRequestBBOX` | parte de la dirección de una capa WFS: pedir al servicio solo el rectángulo que hace falta |
| `setFilterRect` | la selección por rectángulo en una petición `QgsFeatureRequest` |
| `intersects` | método de la geometría: si tiene puntos en común con otra geometría |
| `AccessConstraints` | la línea del catálogo del servicio (`GetCapabilities`) con las condiciones de acceso a los datos |
| `numberMatched`, `numberReturned` | dos cifras de la respuesta de un servicio WFS: cuántos objetos cumplen la petición y cuántos se han entregado |

## Si algo falla

**`isValid()` responde `False`.** No hay internet, o en el nombre de la capa faltan las tildes: `Lineas_electricas` en lugar de `Líneas_eléctricas`.

**En la zona hay 214 líneas y 200,4 km.** En la dirección de la capa falta `restrictToRequestBBOX='1'`: el servicio entregó las mil primeras líneas de toda Asturias, y el recorte se hizo sobre ellas.

**`ValueError: the rectangle holds … features…`**: en el rectángulo de la zona hay mil líneas o más, y la respuesta del servicio podría estar cortada. Con Lena no pasa. Con un municipio grande habrá que dividir el rectángulo en partes.

**El servicio tarda mucho en responder o no responde.** Los servicios de IDEAS a veces no están disponibles. Lo intentamos más tarde: el resultado de la ejecución anterior está en el archivo de líneas y ya no depende del servicio.

**En la tabla de atributos, las letras con tilde salen como símbolos raros.** Es la forma de mostrarlas, no los datos. Lo comprobamos con código: `first["TIPO"]` tiene que responder `'Línea eléctrica'`.

## Sus datos

Esta capa solo existe en Asturias. En otra región de España, busque el servicio de datos geográficos de su región: muchas tienen un mapa topográfico 1:5000 o 1:10 000 con líneas. Antes de tomar la capa, lea en la fuente tres cosas: la licencia, el año de los datos y el límite de objetos por petición. Después coteje cuántos objetos se han prometido y cuántos han llegado. Si no hay un mapa regional propio, la herramienta funciona también con dos fuentes.

## Tres preguntas para pensar

1. ¿Por qué el primer intento no dio ningún error, si perdió la quinta parte de las líneas?

:::{dropdown} Respuesta
Para el servicio, todo salió bien: se le preguntó, y entregó lo que entrega por petición. Para QGIS, también: recibió los objetos y los recortó. El servicio incluso escribió en su respuesta que entregaba 1000 de 11 138, pero QGIS no nos lo mostró. Solo puede notar la pérdida quien coteje el número de objetos prometidos con el de los que han llegado.
:::

2. ¿Por qué con los municipios no hubo esta trampa?

:::{dropdown} Respuesta
Son 78, menos que el límite del servicio de 1000 objetos. La petición de «toda la capa» cabía en una sola respuesta. La trampa aparece cuando en la capa hay más objetos de los que el servicio entrega de una vez.
:::

3. ¿Qué significa que en el rectángulo haya exactamente 1000 objetos?

:::{dropdown} Respuesta
Que no podemos fiarnos de la respuesta. Podía haber exactamente 1000 objetos, o más, y el servicio haber cortado el resto. Por la respuesta no se puede distinguir una cosa de la otra, así que en ese caso el script se detiene.
:::

## Tres ejercicios

1. ¿Cuántos kilómetros de líneas de IDEAS hay dentro del propio límite de Lena, sin el kilómetro de alrededor?

:::{dropdown} Respuesta
```python
saved = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
226.4
```

226,4 km. En la BTN, dentro del límite había 202,5 km, y en OpenStreetMap, 205,1 km.
:::

2. ¿Cuántas líneas de la capa `lines_ideas` miden más de 5 kilómetros? Compárelo con OpenStreetMap, donde había 10.

:::{dropdown} Respuesta
```python
saved = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature.geometry().length() > 5000])
```

```
5
```

Cinco de 381. Hay tres veces más líneas que en OpenStreetMap, y la mitad de líneas largas: el mapa 1:5000 corta las líneas en trozos más pequeños.
:::

3. El primer intento dio 200,4 km, y la respuesta correcta es 252,5 km. ¿Qué parte de la longitud obtuvo el primer intento? Imprímalo con una f-string, sin decimales.

:::{dropdown} Respuesta
```python
print(f"{200.4 / 252.5 * 100:.0f} %")
```

```
79 %
```

Cuatro quintas partes. La quinta parte de las líneas desapareció sin un solo mensaje.
:::

## Notas y fuentes

1. IDEAS, servicio «Servicios e Instalaciones», capa 6 «Líneas eléctricas»: la descripción, el año del vuelo, `MaxRecordCount`. <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> (consultado el 14.12.2026).
2. IDEAS, descripción del servicio WFS «Servicios e Instalaciones» (GetCapabilities): la fuente de los datos, MTA05; las condiciones de acceso, línea `AccessConstraints`: «CC BY 4.0 Principado de Asturias». <https://sig.asturias.es/servicios/services/ServiciosInstalaciones/MapServer/WFSServer?service=WFS&request=GetCapabilities&version=2.0.0> (consultado el 14.12.2026).
3. IDEAS, «Licencias y términos de uso»: CC BY 4.0, las palabras «Origen de los datos: Administración del Principado de Asturias» y la fecha de la última actualización. <https://ideas.asturias.es/licencias-terminos-uso> (consultado el 14.12.2026).
4. QGIS User Guide 4.4, «Working with OGC / ISO protocols», WFS: el ajuste «Only request features overlapping the view extent». <https://docs.qgis.org/4.4/en/docs/user_manual/working_with_ogc/ogc_client_support.html> (consultado el 14.12.2026).
5. QGIS Python API 4.4, clase `QgsFeatureRequest` (`setFilterRect`). <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> (consultado el 14.12.2026).
6. Las respuestas del código y del servicio las obtuvimos el 14.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS).
7. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026), plan de análisis, apartado 11, condición «IDEAS licence». <https://doi.org/10.17605/OSF.IO/2CF6X>
8. Open Geospatial Consortium, «OGC Web Feature Service 2.0 Interface Standard – With Corrigendum» (OGC 09-025r2), apartados 7.7.4.2 y 7.7.4.3: `numberMatched` y `numberReturned`. <https://docs.ogc.org/is/09-025r2/09-025r2.html> (consultado el 27.12.2026).
