---
title: "Las líneas de la BTN"
---

## Dónde lo dejamos

Tenemos el límite de Lena y dos zonas a su alrededor, guardados en un archivo de nuestro disco. Pero dentro del marco, de momento, no hay nada: todavía no hemos visto ni una sola línea eléctrica. Sin líneas, la herramienta no tiene nada que calcular.

Los archivos y las capas de la lección. Cuatro nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `zone_1km` | **capa de la zona de 1 km** | el límite de Lena ampliado 1 km |
| `data/BTN_T_energia.gpkg` | **archivo BTN** | nuevo: el archivo descargado del IGN, la energía de toda España |
| `scripts/05_01_lines_btn.py` | **script de líneas BTN** | script nuevo: toma las líneas del archivo BTN, deja las que están en la zona y las guarda |
| `output/lines.gpkg` | **archivo de líneas** | archivo de resultados nuevo: las líneas de la zona, una capa por fuente |
| capa `lines_btn` | **capa de líneas BTN** | capa nueva: las líneas de la BTN en la zona de 1 km |

## Preparación: las capas de las zonas y un sitio para los datos

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). Las respuestas de esta lección son las nuestras [5]. Preguntamos qué capas hay en el proyecto:

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Lo importante es que esté `zone_1km`.

**Si `zone_1km` no está en la lista**, abrimos en el editor el script de zonas `scripts/04_04_zones.py`, pulsamos **Run Script** y guardamos el proyecto.

En la carpeta de trabajo tienen que estar las carpetas `data` y `output`. En `data` pondremos hoy el archivo descargado.

## Qué queremos saber

Por dónde pasan, en Lena y en un kilómetro a su alrededor, las líneas eléctricas aéreas, y de qué tensión son.

Tendremos varias fuentes de líneas, y hoy toca la primera: la BTN, la base topográfica de España que mantiene el Instituto Geográfico Nacional (IGN). La tomamos la primera porque tiene una descripción con una precisión declarada y porque en cada línea está anotada la clase de tensión.

La tarea de la lección se divide en tres preguntas:

1. Qué hay en el archivo descargado y qué capa nos hace falta.
2. Cómo quedarnos, de las líneas de toda España, solo con las que están en nuestra zona.
3. Cómo asegurarnos de que el resultado está en metros y es correcto.

El código nuevo pertenece a la capa de QGIS: trabaja con capas y geometría.

La comprobación de la lección:
- en `output` está el archivo de líneas `lines.gpkg` con la capa `lines_btn`;
- la capa está en EPSG:25830, y ninguna línea se sale de la zona de 1 km;
- la longitud de las líneas dentro del límite de Lena coincide con la cifra anotada en el plan registrado del LineReach study.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Líneas eléctricas, toda España | BTN, IGN; la distribuye el CNIG | edición del 26.06.2026 | EPSG:4258 | Centro de Descargas del CNIG; la descargamos más abajo |
| Zona de 1 km | capa de la zona de 1 km del archivo de límites | nuestro archivo | EPSG:25830 | ya está en el proyecto de QGIS |

La licencia de la BTN es CC BY 4.0 [2]. La atribución la anotamos de antemano en el registro de datos, con un hueco para la fecha. Ahora ya conocemos la fecha:

```
BTN 2026 CC-BY 4.0 ign.es
```

Nuestro resultado ya no son los datos en sí, sino algo hecho a partir de ellos, así que lleva otra atribución:

```
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
```

### Descargamos el archivo

Abrimos en el navegador la página de la BTN en el Centro de Descargas: <https://centrodedescargas.cnig.es/CentroDescargas/btn> [2].

La BTN se distribuye de tres formas: por temas para toda España, por provincias y por hojas del mapa. Nos hace falta un tema, la energía:

- en el filtro **Temática** elegimos **Tema**, y en el filtro **Formato**, **GeoPackage**;
- en la lista buscamos la fila **BTN Tema - Energia**: GeoPackage, 37,73 MB, fecha 26/06/2026;
- descargamos ese archivo. El sitio pedirá confirmar que quien hace la petición es una persona.

Se descargará el archivo comprimido `BTN_T_Energia_gpkg.zip`. Lo descomprimimos y ponemos el archivo `BTN_T_energia.gpkg` en la carpeta `data` de la carpeta de trabajo. A este archivo lo llamamos **archivo BTN** hasta el final del libro.

Comprobamos desde la consola que el archivo está en su sitio:

```python
btn_file = Path(QgsProject.instance().homePath()) / "data" / "BTN_T_energia.gpkg"
```

```python
btn_file.exists()
```

```
True
```

Las atribuciones de los mapas y las tablas de esta lección remiten a los titulares de los datos: las líneas de la BTN, al Instituto Geográfico Nacional, <https://www.ign.es/>; el límite de Lena, a la Administración del Principado de Asturias, <https://www.asturias.es/> (servicio Unidades Administrativas), y al Instituto Geográfico Nacional (las propias líneas de los límites municipales).

## La idea de la lección: de toda España a nuestra zona

```
BTN file                         one layer of it              our zone

7 layers, all Spain      ->      power lines          ->      lines inside zone_1km
EPSG:4258, degrees               18 505 features              EPSG:25830, metres

            choose the layer            reproject, then clip
```

Tres pasos:

1. **Elegir la capa.** En un solo archivo GeoPackage hay varias capas. Nos hace falta una.
2. **Reproyectar.** Las líneas están en grados, y la zona, en metros. Llevamos las líneas al sistema de referencia de coordenadas de la zona.
3. **Recortar por la zona.** Nos quedamos solo con lo que está dentro de la zona de 1 km.

Seguimos por piezas: qué hay en el archivo, la capa de líneas, la trampa de los grados, la reproyección, el recorte y qué ha salido.

## Pieza 1. Qué hay en el archivo

A las capas de las que consta un archivo, QGIS las llama subcapas (sublayers). Su lista se le puede pedir al proveedor `ogr`, que lee los archivos con datos vectoriales:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(btn_file))
```

La línea es larga, pero se lee de izquierda a derecha, punto a punto:

| Parte | Qué es |
|---|---|
| `QgsProviderRegistry.instance()` | la lista de todos los proveedores de QGIS |
| `.providerMetadata("ogr")` | de ella, los datos del proveedor `ogr` |
| `.querySublayers(str(btn_file))` | la pregunta al proveedor: ¿qué capas hay en este archivo? |

```python
len(sublayers)
```

```
7
```

Ahora, el nombre y el tipo de geometría de cada subcapa. El bucle se termina en la consola como siempre: después de la última línea pulsamos **Enter** otra vez, en una línea vacía.

```python
for sublayer in sublayers:
    print(sublayer.name(), "|", QgsWkbTypes.displayString(sublayer.wkbType()))
```

```
btn0716p_tor_alt_ten | PointZ
btn0710l_lin_elec | LineStringZ
btn0701l_con_comb | LineStringZ
btn0713s_cen_elec | PolygonZ
btn0719s_tra_elec | PolygonZ
btn0725p_antena | PointZ
btn0704p_ext_comb | PointZ
```

Siete capas. Los nombres están construidos igual; vemos el nuestro por partes, `btn0710l_lin_elec`:

| Parte | Qué significa |
|---|---|
| `btn` | la base BTN |
| `0710` | el número de la clase de objetos en la descripción de la BTN |
| `l` | línea; en otras capas, `p` es punto, y `s`, superficie |
| `lin_elec` | línea eléctrica |

La clase 0710 la define así la descripción de la BTN: conductores sobre apoyos o postes por los que se transporta la electricidad. Los tramos subterráneos no se incluyen en la base [1]. Por tanto, todo lo que hay en esta capa son líneas aéreas. Es justo lo que necesitamos.

La letra `Z` en el tipo de geometría significa que en cada punto de la línea está anotada además la altitud. Hoy no nos hace falta.

## Pieza 2. La capa de líneas

Abrimos una capa del archivo. La dirección de una capa en un GeoPackage es la dirección del archivo, una barra vertical y `layername=` con el nombre de la capa:

```python
btn = QgsVectorLayer(f"{btn_file}|layername=btn0710l_lin_elec", "btn_spain", "ogr")
```

```python
btn.isValid(), btn.featureCount(), btn.crs().authid()
```

```
(True, 18505, 'EPSG:4258')
```

La capa se ha abierto y tiene 18 505 líneas. El sistema de referencia de coordenadas es EPSG:4258. Es ETRS89 en coordenadas geográficas: longitud y latitud en grados.

```python
btn.fields().names()
```

```
['id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta']
```

Nos hacen falta tres campos: `id`, el número de la línea; `tensi_0710`, la clase de tensión; `f_alta`, la fecha en que la línea se dio de alta en la base. Miramos la primera línea:

```python
first = next(btn.getFeatures())
```

```python
first.attributes()
```

```
[23479576, None, '01', None, None, None, None, '2024/05/29', None]
```

La tensión no está anotada como un número, sino con un código, `'01'`. Qué significan los códigos no lo dice el propio archivo. Está escrito en la descripción de la BTN [1]:

| Código | Clase de tensión |
|---|---|
| `01` | menos de 100 kV |
| `02` | 100–150 kV |
| `03` | 220 kV |
| `04` | 400 kV |

Contamos cuántas líneas hay de cada clase. El método ya lo conocemos: un diccionario en el que la clave es el código, y el valor, un contador.

```python
counts = {}
```

```python
for feature in btn.getFeatures():
    code = feature["tensi_0710"]
    counts[code] = counts.get(code, 0) + 1
```

```python
counts
```

```
{'01': 14533, '02': 2188, '03': 1231, '04': 553}
```

Las 18 505 líneas tienen uno de los cuatro códigos: 14 533 + 2188 + 1231 + 553 = 18 505. No hay líneas sin clase.

## Pieza 3. La trampa: los grados

Preguntamos la longitud de la primera línea:

```python
first.geometry().length()
```

```
0.28252777196229567
```

Longitud: 0,28. Pero ¿de qué? La capa está en grados, y `length()` calcula honradamente en las unidades de la capa. Han salido 0,28 grados, y un grado de longitud y un grado de latitud no miden lo mismo sobre el terreno. Una cifra así no significa nada.

Si la capa está en grados se puede comprobar directamente:

```python
btn.crs().isGeographic()
```

```
True
```

Ahora, lo principal. Intentamos recortar directamente las líneas por la zona, sin pensar en las coordenadas. La herramienta de recorte se llama `native:clip`: `INPUT`, lo que recortamos; `OVERLAY`, con qué recortamos [4].

```python
zone = QgsProject.instance().mapLayersByName("zone_1km")[0]
```

```python
wrong = processing.run("native:clip", {"INPUT": btn, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
wrong.featureCount(), wrong.crs().authid()
```

```
(57, 'EPSG:4258')
```

No hay error. La herramienta ha llevado por su cuenta la zona a las coordenadas de las líneas y ha recortado 57 objetos. Pero el resultado se ha quedado en grados:

```python
sum(feature.geometry().length() for feature in wrong.getFeatures())
```

```
2.255701746892802
```

La suma es 2,26: son grados, no kilómetros. Dentro de `sum(...)` está la misma escritura con `for` que, entre corchetes, monta una lista. Cuando es lo único que se le pasa a la función, los corchetes se pueden omitir: `sum` recibe las longitudes de una en una y las suma sin montar la lista.

**En pocas palabras:** una capa en grados no da errores. Da en silencio longitudes y distancias que no significan nada.

Nuestra herramienta mide la distancia de un edificio a una línea en metros. Por eso las líneas tienen que estar en el mismo sistema de referencia de coordenadas que todo lo demás: EPSG:25830.

## Pieza 4. La reproyección

Pasar una capa de un sistema de referencia de coordenadas a otro lo hace la herramienta `native:reprojectlayer` [4]. Los campos que hacen falta son tres: `INPUT`, la capa; `TARGET_CRS`, a qué sistema la pasamos; `OUTPUT`, dónde escribir.

```python
btn_utm = processing.run("native:reprojectlayer", {"INPUT": btn, "TARGET_CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
btn_utm.featureCount(), btn_utm.crs().authid()
```

```
(18505, 'EPSG:25830')
```

El mismo número de líneas, y el sistema de referencia de coordenadas nuevo. La misma primera línea:

```python
next(btn_utm.getFeatures()).geometry().length()
```

```
28095.85139097405
```

28 096 metros, 28 kilómetros. Ahora la cifra tiene sentido.

| | Antes de reproyectar | Después |
|---|---|---|
| sistema de referencia de coordenadas | EPSG:4258, grados | EPSG:25830, metros |
| longitud de la primera línea | 0,2825 | 28 095,9 m |
| líneas en la capa | 18 505 | 18 505 |

Las líneas no se han movido sobre el terreno. Los dos sistemas se apoyan en la misma base, ETRS89, y solo cambia la forma de escribir el mismo lugar: con ángulos o con metros en el plano.

## Pieza 5. El recorte por la zona

Ahora recortamos la capa correcta:

```python
lines_btn = processing.run("native:clip", {"INPUT": btn_utm, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_btn.featureCount(), lines_btn.crs().authid(), QgsWkbTypes.displayString(lines_btn.wkbType())
```

```
(57, 'EPSG:25830', 'MultiLineStringZ')
```

57 objetos en metros. El tipo ha pasado a ser `MultiLineStringZ`: una línea que el borde de la zona ha cortado en varios trozos sigue siendo un solo objeto de varias partes.

```python
sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```
221.84793353212825
```

En la zona hay 221,8 km de líneas.

**¿Recortar o seleccionar?** Hay una herramienta parecida, `native:extractbylocation`: no recorta, sino que selecciona enteros los objetos que tienen puntos en común con la zona [4]. Comparamos:

```python
touching = processing.run("native:extractbylocation", {"INPUT": btn_utm, "PREDICATE": [0], "INTERSECT": zone, "OUTPUT": "memory:"})["OUTPUT"]
```

`PREDICATE: [0]` significa «interseca»: el objeto y la zona tienen al menos un punto en común.

```python
touching.featureCount()
```

```
57
```

```python
sum(feature.geometry().length() for feature in touching.getFeatures()) / 1000
```

```
460.54208510377737
```

| | Selección (`extractbylocation`) | Recorte (`clip`) |
|---|---|---|
| objetos | 57 | 57 |
| longitud | 460,5 km | 221,8 km |
| qué pasa con una línea que sale de la zona | se queda entera | solo se queda el trozo de dentro |

Las líneas son las mismas, pero con la selección se alargan mucho más allá de la zona: una línea de 400 kV no termina en el límite del municipio. Más de la mitad de la longitud queda fuera. Nos hace falta la longitud de las líneas en la zona, así que usamos el recorte.

Le damos un nombre a la capa:

```python
lines_btn.setName("lines_btn")
```

A esta capa la llamamos **capa de líneas BTN** hasta el final del libro.

## Pieza 6. Qué ha salido

La longitud por clases de tensión. El mismo método del diccionario, solo que no sumamos unos, sino kilómetros:

```python
length_km = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    length_km[code] = length_km.get(code, 0) + feature.geometry().length() / 1000
```

```python
{code: round(km, 1) for code, km in sorted(length_km.items())}
```

```
{'01': 126.9, '02': 4.8, '03': 32.0, '04': 58.1}
```

Las llaves con un par «clave: valor» y la palabra `for` dentro montan un diccionario nuevo, igual que los corchetes montan una lista: para cada par de `length_km`, por orden de códigos, el código queda como clave y los kilómetros se redondean a un decimal.

| Clase | Longitud en la zona |
|---|---|
| menos de 100 kV | 126,9 km |
| 100–150 kV | 4,8 km |
| 220 kV | 32,0 km |
| 400 kV | 58,1 km |
| total | 221,8 km |

Más de la mitad son líneas de hasta 100 kV. Pero también hay muchas líneas de la clase más alta: por Lena pasan líneas de transporte de 400 kV.

Y la fecha de los datos. El archivo se publicó en junio de 2026, pero cada línea se dio de alta en la base en su propio día:

```python
sorted({feature["f_alta"] for feature in lines_btn.getFeatures()})
```

```
['2016/10/26', '2021/10/08', '2025/09/10']
```

Las llaves reúnen un conjunto: cada valor, una sola vez. Nuestras 57 líneas tienen solo tres fechas, de 2016 a 2025. Conviene recordarlo: «edición de 2026» no significa que cada línea se haya comprobado en 2026.

## Al archivo del script

Lo reunimos todo en el script de líneas BTN. Qué tiene de nuevo respecto a la consola:

- **Los códigos de tensión, en un diccionario**, `voltage_classes`: código → clase. Sirve tanto para imprimir como para comprobar: si en los datos aparece un código que no está en la descripción de la BTN, el script se detiene.
- **Las comprobaciones del resultado, en el propio script:** hay líneas, el sistema de referencia de coordenadas es el que toca, y ninguna línea se sale de la zona.
- **El resultado va a un archivo nuevo**, `output/lines.gpkg`. Las líneas de otras fuentes irán después al mismo archivo, cada fuente en su capa.
- **Los nombres de QGIS se importan de forma explícita:** la línea `from qgis.core import QgsProject, QgsVectorLayer`. La consola los importa por sí sola, pero un script con las importaciones escritas no depende de lo que se haya importado antes.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `05_01_lines_btn.py`. Es el **script de líneas BTN**, y así lo llamaremos hasta el final del libro.

```python
# Power lines of the BTN inside the 1 km zone, saved to output/lines.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_1km in the project.
# Data: BTN 2026 CC-BY 4.0 ign.es (theme Energia, release of 26 June 2026).
# Result: Obra derivada de BTN 2026 CC-BY 4.0 ign.es

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
btn_layer_name = "btn0710l_lin_elec"     # BTN entity 0710L: power lines
voltage_field = "tensi_0710"             # voltage class of a line, a code
voltage_classes = {"01": "< 100 kV", "02": "100-150 kV", "03": "220 kV", "04": "400 kV"}   # BTN specification
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
btn_file = Path(project.homePath()) / "data" / "BTN_T_energia.gpkg"
output_file = Path(project.homePath()) / "output" / "lines.gpkg"
zones = project.mapLayersByName("zone_1km")

# Check the input
if not btn_file.exists():
    raise ValueError(f"no file {btn_file}: download the BTN theme Energia and unpack it into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_1km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_1km is in {zone.crs().authid()}, expected {target_crs}")
btn = QgsVectorLayer(f"{btn_file}|layername={btn_layer_name}", "btn_spain", "ogr")
if not btn.isValid():
    raise ValueError(f"the layer {btn_layer_name} did not open from {btn_file.name}")
if voltage_field not in btn.fields().names():
    raise ValueError(f"{btn_layer_name}: no field {voltage_field}, the fields are {btn.fields().names()}")
print(f"{btn.name()}: {btn.featureCount()} features, {btn.crs().authid()}")

# Select
btn_utm = processing.run("native:reprojectlayer", {
    "INPUT": btn,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn = processing.run("native:clip", {
    "INPUT": btn_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]
lines_btn.setName("lines_btn")

# Calculate
length_km = {}                           # voltage code -> length of the lines in kilometres
for feature in lines_btn.getFeatures():
    code = feature[voltage_field]
    length_km[code] = length_km.get(code, 0) + feature.geometry().length() / 1000
total_km = sum(length_km.values())

# Check the result
if lines_btn.featureCount() == 0:
    raise ValueError("no BTN line inside zone_1km")
if lines_btn.crs().authid() != target_crs:
    raise ValueError(f"lines_btn is in {lines_btn.crs().authid()}, expected {target_crs}")
unknown_codes = [code for code in length_km if code not in voltage_classes]
if unknown_codes:
    raise ValueError(f"voltage codes that the specification does not list: {unknown_codes}")
zone_with_tolerance = next(zone.getFeatures()).geometry().buffer(0.01, 5)   # 1 cm for rounding
for feature in lines_btn.getFeatures():
    if not zone_with_tolerance.contains(feature.geometry()):
        raise ValueError(f"the line {feature['id']} goes outside zone_1km")
print(f"lines_btn: {lines_btn.featureCount()} features, {lines_btn.crs().authid()}, {total_km:.1f} km")
for code, km in sorted(length_km.items()):
    print(f"  {code} ({voltage_classes[code]}): {km:.1f} km")

# Save
processing.run("native:package", {
    "LAYERS": [lines_btn],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {lines_btn.name()}")

if project.mapLayersByName("lines_btn"):
    print("the project already has the layer lines_btn: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=lines_btn", "lines_btn", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer lines_btn did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: lines_btn, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Las líneas que no se leen a la primera:

| Línea | Qué hace |
|---|---|
| `from qgis.core import QgsProject, QgsVectorLayer` | importa del módulo `qgis.core` los dos nombres que usa el script |
| `"TARGET_CRS": target_crs` | el sistema de referencia de coordenadas se escribe una sola vez, en la configuración de arriba, y se usa en tres sitios |
| `[code for code in length_km if code not in voltage_classes]` | la lista de códigos que no están en el diccionario de clases; si no está vacía, el script se detiene |
| `.buffer(0.01, 5)` | la zona ampliada 1 cm: el extremo de una línea recortada queda justo en el borde de la zona, y el redondeo puede sacarlo fuera fracciones de milímetro |
| `zone_with_tolerance.contains(feature.geometry())` | ¿está la línea entera dentro de la zona? |
| `voltage_classes[code]` | por el código sacamos el nombre de la clase para imprimirlo |

## Lo ejecutamos

Guardamos el script de líneas BTN y pulsamos **Run Script**:

```
btn_spain: 18505 features, EPSG:4258
lines_btn: 57 features, EPSG:25830, 221.8 km
  01 (< 100 kV): 126.9 km
  02 (100-150 kV): 4.8 km
  03 (220 kV): 32.0 km
  04 (400 kV): 58.1 km
saved: lines.gpkg, layer lines_btn
added to the project: lines_btn, 57 features, EPSG:25830
```

En la lista de capas ha aparecido `lines_btn`, y en el mapa, las líneas dentro de la zona.

```{figure} ../images/ch05-01-lines-btn.png
:alt: Mapa del proyecto de QGIS: el límite de Lena, la zona de 1 km a su alrededor, la zona de 20 km y, encima, las líneas de la capa `lines_btn`. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa del proyecto de QGIS: el límite de Lena, la zona de 1 km a su alrededor, la zona de 20 km y, encima, las líneas de la capa `lines_btn`. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Ejecutamos el script otra vez: las siete primeras líneas son las mismas, y la última, distinta.

```
the project already has the layer lines_btn: nothing to add
```

Guardamos el proyecto: **Project → Save**.

## Comprobamos el resultado por una segunda vía

**La cifra del plan registrado.** El LineReach study es nuestro estudio con esta herramienta. Su plan se registró antes de descargar los datos para el cálculo, y en el plan está anotado lo que se sabía de antemano: la longitud de las líneas de la BTN en Lena es de 202,5 km [3]. Es la cifra dentro del límite del municipio, sin el kilómetro de alrededor. Calculamos lo mismo con nuestra capa: de cada línea tomamos solo la parte de dentro del límite.

```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000, 1)
```

```
202.5
```

202,5 km: coincide. El método `intersection` devuelve la parte común de dos geometrías; aquí, el trozo de línea dentro del límite.

**La longitud sobre el elipsoide.** La longitud la hemos calculado en el plano UTM. Sobre el elipsoide:

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(saved.crs(), QgsProject.instance().transformContext())
```

```python
distance_area.setEllipsoid(saved.crs().ellipsoidAcronym())
```

```
True
```

La superficie sobre el elipsoide la calculamos con el método `measureArea`. Para la longitud, el mismo objeto tiene el método `measureLength`: la longitud de una geometría sobre el elipsoide, en metros [6].

```python
round(sum(distance_area.measureLength(feature.geometry()) for feature in saved.getFeatures()) / 1000, 2)
```

```
221.79
```

Sobre el elipsoide, 221,79 km; en el plano, 221,85 km. La diferencia, unas decenas de metros en 222 kilómetros, es el estiramiento de la proyección UTM en Lena.

**Con el ratón.** Clic derecho en la capa `lines_btn` y **Open Attribute Table**: en el título de la ventana, 57 objetos; en el campo `tensi_0710`, solo códigos del `01` al `04`.

```{figure} ../images/ch05-01-attribute-table.png
:alt: Tabla de atributos de la capa `lines_btn`: en el título de la ventana, 57 objetos; en el campo `tensi_0710`, los códigos de las clases de tensión. Obra derivada de BTN 2026 CC-BY 4.0 ign.es
:width: 80%

Tabla de atributos de la capa `lines_btn`: en el título de la ventana, 57 objetos; en el campo `tensi_0710`, los códigos de las clases de tensión. Obra derivada de BTN 2026 CC-BY 4.0 ign.es.
```

## Anotamos la descarga en el registro de datos

Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/DATA.md`. En la tabla «Downloads» sustituimos la fila D3; en lugar de `<date>` escribimos el día de la descarga:

```markdown
| D3 | CNIG Download Centre, BTN theme "Energia": file `BTN_T_energia.gpkg`, layer `btn0710l_lin_elec` | release of 26 June 2026 | <date> | 18,505 lines for all Spain, EPSG:4258; kept in `data/` of the workspace, not in this folder |
```

En el apartado «Attribution», en la fila D3, sustituimos `<date>` por `2026` en las dos fórmulas. Arriba del archivo actualizamos la línea de la versión: `Version 0.3` y la fecha.

La carpeta de la herramienta es ahora un repositorio, así que el cambio lo anotamos en el historial. En el terminal de VS Code:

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
git commit -m "Data register: BTN lines downloaded"
```

```bash
git push
```

## Dato curioso

En la especificación de la BTN se declara la precisión de posición de los puntos claramente identificables: un error cuadrático medio de 3 m y un máximo de 5 m [1]; en las líneas, sobre todo en el bosque, el error probablemente es mayor. De ahí sale nuestro primer intervalo de distancia, de 0 a 10 metros: es el doble del error máximo. Un edificio que en el mapa está a 8 metros de una línea puede estar sobre el terreno a 3 o a 13. Esta fuente no puede decirlo con más precisión, y no hacemos como si pudiera.

## Secretos del programador

**La primera pregunta a una capa nueva: `crs().authid()`.** Antes de cualquier longitud, distancia o buffer.

**Los grados no se equivocan en voz alta.** Una longitud de 0,28 y una suma de 2,26 son cifras como cualesquiera otras. El sentido lo comprobamos nosotros: ¿de qué orden tiene que ser la respuesta?

**Primero llevar todo al mismo sistema de referencia de coordenadas, y después calcular.** Todas las capas de la herramienta, en EPSG:25830.

**Recortar y seleccionar son preguntas distintas.** «¿Qué hay dentro?»: recorte. «¿Qué interseca la zona?»: selección. El número de objetos puede coincidir; la longitud, no.

**Los códigos se descifran con la descripción de la fuente.** Y comprobamos que en los datos no hay códigos que no estén en la descripción.

## Términos nuevos

| Término | Qué significa |
|---|---|
| BTN | Base Topográfica Nacional, la base topográfica de España; la mantiene el IGN y la distribuye el CNIG |
| sublayer (subcapa) | una de las capas de dentro de un archivo |
| `querySublayers` | la pregunta al proveedor: qué capas hay en el archivo |
| EPSG:4258 | ETRS89 en coordenadas geográficas, en grados |
| `isGeographic()` | si el sistema de referencia de coordenadas está en grados |
| reproject (reproyectar) | escribir los mismos lugares en otro sistema de referencia de coordenadas |
| `native:reprojectlayer` | herramienta de Processing: reproyectar una capa |
| clip (recorte) | dejar de los objetos solo las partes que están dentro de otra capa |
| `native:clip` | herramienta de Processing: el recorte |
| `native:extractbylocation` | herramienta de Processing: seleccionar objetos enteros por su posición |
| MultiLineString | una línea de varias partes como un solo objeto |
| `intersection` | método de la geometría: la parte común de dos geometrías |
| `measureLength` | método de `QgsDistanceArea`: la longitud de una geometría sobre el elipsoide |

## Si algo falla

**`btn_file.exists()` responde `False`.** El archivo no está en `data` de la carpeta de trabajo, no se ha descomprimido o se llama de otra forma. El nombre lo cotejamos letra por letra: `BTN_T_energia.gpkg`.

**La capa no se ha abierto (`isValid()` responde `False`).** Una errata en el nombre de la capa después de `layername=`. Los nombres los tomamos de la lista de subcapas.

**El resultado está en grados.** Se ha recortado la capa original, `btn`, y no `btn_utm`. No hay error, pero `crs().authid()` responde `'EPSG:4258'`, y la longitud es una cifra de alrededor de 2. En el script, esto lo atrapa la comprobación del sistema de referencia de coordenadas.

**Se ha olvidado `TARGET_CRS`.** La herramienta no se detiene, sino que toma el valor por defecto, EPSG:4326: la capa vuelve a estar en grados. Comprobamos `crs().authid()` después de reproyectar.

**`ValueError: the project has no layer zone_1km…`**: primero el script de zonas, y después guardar el proyecto.

**Una longitud enorme, de unos 460 km.** Se ha usado la selección en lugar del recorte: las líneas se han contado enteras, con las partes que quedan lejos de la zona.

**La reproyección tarda unos segundos.** Es normal: la herramienta recalcula las 18 505 líneas de España.

## Sus datos

El archivo BTN cubre toda España, así que, para otro municipio español, el script de líneas BTN no cambia en absoluto: solo cambia la zona, y esa la construye el script de zonas a partir del código del municipio. Mire tres cifras: cuántos objetos hay en la zona, qué longitud por clases y qué fechas figuran en `f_alta`. Si en la zona hay cero líneas, el script se detendrá: compruebe en el mapa si de verdad no hay líneas. Para otro país hace falta otra fuente, con sus propios nombres de campos y su propia tabla de códigos.

## Tres preguntas para pensar

1. ¿Por qué el recorte de la capa original no dio ningún error, si las líneas estaban en grados y la zona en metros?

:::{dropdown} Respuesta
La herramienta llevó por su cuenta la zona al sistema de referencia de coordenadas de las líneas y recortó los objetos correctos: también son 57. Pero el resultado se quedó en el sistema de referencia de coordenadas de la capa de entrada, en grados, y sus longitudes no tienen sentido. Por eso primero reproyectamos las líneas, y después de cada paso preguntamos `crs().authid()`.
:::

2. ¿En qué se diferencian 221,8 km, 460,5 km y 202,5 km?

:::{dropdown} Respuesta
221,8 km son las líneas dentro de la zona de 1 km, recortadas por su borde. 460,5 km son esas mismas 57 líneas enteras, con las partes de fuera de la zona. 202,5 km son las partes de las líneas dentro del propio límite de Lena, sin el kilómetro de alrededor.
:::

3. El archivo se publicó en 2026. ¿Por qué no se puede decir que las líneas se muestran según su estado en 2026?

:::{dropdown} Respuesta
Cada línea tiene su propia fecha de alta en la base, el campo `f_alta`. En las líneas de nuestra zona, esas fechas son de 2016, 2021 y 2025. El año de la edición dice cuándo se reunió el archivo, no cuándo se comprobó cada línea.
:::

## Tres ejercicios

1. ¿Cuántas líneas de la clase de 400 kV hay en la capa de líneas BTN, y qué longitud tiene la línea más larga de la capa?

:::{dropdown} Respuesta
```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
len([feature for feature in saved.getFeatures() if feature["tensi_0710"] == "04"])
```

```
5
```

```python
lengths = {}
```

```python
for feature in saved.getFeatures():
    lengths[feature["id"]] = feature.geometry().length() / 1000
```

```python
longest = max(lengths, key=lengths.get)
```

```python
longest, round(lengths[longest], 1)
```

```
(226447024, 31.1)
```

Cinco líneas de la clase de 400 kV. La línea más larga de la capa es la número 226447024, con 31,1 km dentro de la zona. `max(lengths, key=lengths.get)` encuentra la clave del diccionario con el valor mayor.
:::

2. ¿Qué capas hay en el archivo de líneas `output/lines.gpkg`? Pregúntelo de la misma forma en que miramos el archivo BTN.

:::{dropdown} Respuesta
```python
lines_file = Path(QgsProject.instance().homePath()) / "output" / "lines.gpkg"
```

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(str(lines_file))
```

```python
[sublayer.name() for sublayer in sublayers]
```

```
['lines_btn']
```

De momento, una sola capa. Las líneas de otras fuentes irán a este mismo archivo.
:::

3. La zona de 1 km está construida alrededor del límite. Compruebe con una cifra que la longitud de las líneas en la zona es mayor que la de las líneas dentro del límite, y averigüe cuántos kilómetros de líneas hay en el anillo entre el límite y el borde de la zona.

:::{dropdown} Respuesta
```python
saved = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
in_zone_km = sum(feature.geometry().length() for feature in saved.getFeatures()) / 1000
```

```python
in_boundary_km = sum(feature.geometry().intersection(boundary_geometry).length() for feature in saved.getFeatures()) / 1000
```

```python
in_zone_km > in_boundary_km, round(in_zone_km - in_boundary_km, 1)
```

```
(True, 19.4)
```

Las dos longitudes las calculamos con la capa: toda la longitud de las líneas en la zona y la de las partes de dentro del límite. El primer valor de la respuesta es `True`: en la zona hay más líneas que dentro del límite. El segundo es la diferencia: en el anillo de 1 km de anchura alrededor de Lena hay 19,4 km de líneas de la BTN. Esas líneas están fuera del límite del municipio, pero pueden quedar más cerca de un edificio junto al límite que cualquier línea de dentro. Para ellas se ha construido la zona.
:::

## Notas y fuentes

1. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones»: apartado 4.1, precisión de posición de puntos claramente identificables, págs. 4–5; clase 0710 L «Línea eléctrica», códigos del campo `TENSI_0710` y regla sobre los tramos subterráneos, págs. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 13.12.2026).
2. Centro de Descargas del CNIG, BTN: temas, formatos, licencia. <https://centrodedescargas.cnig.es/CentroDescargas/btn> (consultado el 14.12.2026).
3. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026), plan de análisis, apartado 10 «Prior knowledge of the data». <https://doi.org/10.17605/OSF.IO/2CF6X>
4. QGIS User Guide 4.4, Processing algorithms: Reproject layer, Clip, Extract by location. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorselection.html> (consultado el 14.12.2026).
5. Las respuestas del código las obtuvimos el 14.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS) con el archivo BTN de la edición del 26.06.2026, descargado ese mismo día. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
6. QGIS Python API 4.4, clase `QgsDistanceArea` (`measureLength`). <https://qgis.org/pyqgis/4.4/core/QgsDistanceArea.html> (consultado el 27.12.2026).
