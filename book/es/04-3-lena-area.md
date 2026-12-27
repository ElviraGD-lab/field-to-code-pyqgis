---
title: "La superficie de Lena: la nuestra y la oficial"
---

## Dónde lo dejamos

Sabemos encontrar un municipio por su código INE: la función `find_by_code` entrega exactamente un objeto de la capa, Lena. El objeto tiene campos y una geometría, pero a la geometría todavía no nos hemos asomado. Y en ella están la superficie, el perímetro y todo lo que la herramienta medirá después.

Los archivos y las capas de la lección. Uno de ellos es nuevo, y así lo llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `municipalities` | **capa de municipios** | capa del proyecto de QGIS; sus datos llegan del servicio de IDEAS |
| `scripts/04_02_find_municipality.py` | **script de búsqueda del municipio** | encuentra un municipio por su código INE; aporta la función `find_by_code` |
| `scripts/04_03_area.py` | **script de la superficie** | script nuevo: la superficie del municipio por tres vías y su cotejo con la oficial |

## Preparación: ¿hemos encontrado Lena?

Abrimos el proyecto `linereach_lena.qgz`, la consola de Python y, en el editor, el script de búsqueda del municipio `scripts/04_02_find_municipality.py`. Pulsamos **Run Script** (las respuestas del código de esta lección son las nuestras [1]):

```
municipalities: 78 features
CODIGO_INE 33033: LENA (LLENA), feature id 1
selected in the layer: 1
```

El número del objeto puede salir distinto en cada caso. Ahora la consola conoce tres cosas que necesita la lección: la capa `municipalities`, el objeto encontrado `municipality` y la función `find_by_code`.

**Si el script se ha detenido con `ValueError: the project has no layer municipalities…`**, la capa de municipios no está en el proyecto. Ejecutamos el script de municipios `scripts/04_01_municipalities.py`, guardamos el proyecto y volvemos a ejecutar el script de búsqueda.

## Qué queremos saber

A partir de aquí la herramienta va a medir: distancias de los edificios a las líneas, longitudes de líneas, superficies de territorios. Antes de fiarnos de sus mediciones, las comprobamos con una cifra que tiene respuesta oficial: la superficie del propio municipio.

Hoy calculamos la superficie de Lena con nuestro propio código y la cotejamos con la oficial. De paso averiguamos por qué un mismo polígono puede tener varias superficies. Y decidimos de cuál se fía la herramienta.

La comprobación de la lección:
- nuestra superficie de Lena coincide con la oficial hasta la milésima de kilómetro cuadrado;
- sabemos explicar de dónde sale la diferencia allí donde la vemos.

## La idea de la lección: la piel de naranja

La Tierra es redonda, y el mapa, plano. Un mapa plano no se puede hacer de la Tierra redonda sin deformaciones, igual que no se puede extender sobre la mesa una piel de naranja sin estirarla ni romperla. Cada proyección elige qué le importa más conservar.

- **UTM**, nuestra EPSG:25830, conserva la forma y los ángulos. Las distancias en ella son casi exactas, pero un poco estiradas o encogidas, según el lugar. Las superficies, también.
- **Una proyección equivalente** conserva las superficies. Para Europa es la Lambert Azimuthal Equal Area, EPSG:3035.
- **El cálculo sobre el elipsoide** prescinde de la proyección: QGIS calcula la superficie directamente sobre el modelo de la Tierra.

Seguimos por piezas: la geometría y su superficie; la cifra oficial; de dónde sale la diferencia; la superficie en una proyección equivalente; la superficie sobre el elipsoide.

## Pieza 1. La geometría y su superficie

La geometría de un objeto es su plano: en nuestro caso, el límite de Lena.

```python
geometry = municipality.geometry()
```

```python
type(geometry)
```

```
<class 'qgis._core.QgsGeometry'>
```

```python
QgsWkbTypes.displayString(geometry.wkbType())
```

```
'MultiPolygon'
```

La geometría tiene los métodos `area()` y `length()` [2]:

```python
geometry.area()
```

```
318355087.93067145
```

```python
geometry.length()
```

```
95260.91763360579
```

¿En qué unidades está esto? En las unidades del sistema de referencia de coordenadas de la capa. En EPSG:25830 son metros. Por tanto, la superficie está en metros cuadrados, y `length()`, en un polígono, es la longitud de su límite, el perímetro, en metros. Pasamos la superficie a kilómetros cuadrados. En un kilómetro cuadrado hay 1000 × 1000 = 1 000 000 de metros cuadrados:

```python
geometry.area() / 1_000_000
```

```
318.35508793067146
```

Los guiones bajos de `1_000_000` Python los pasa por alto: solo sirven a los ojos, para no contar ceros.

Así pues, según nuestro plano y en nuestro sistema de referencia de coordenadas, Lena tiene 318,355 km².

## Pieza 2. La cifra oficial

Las superficies oficiales de los municipios de Asturias las publica SADEI, el servicio de estadística del Principado. Tomamos la cifra nosotros mismos:

1. Abrimos la tabla «Evolución de la superficie municipal»: <https://www.sadei.es/sadei/pxweb/es/01/01__02__04/01020412.px> [5].
2. En la lista **Ámbito territorial** buscamos y elegimos **33033 Lena**. Es cómodo hacerlo con el campo de búsqueda que hay encima de la lista.
3. En la lista **Periodo** elegimos **2026**.
4. Pulsamos **Continuar**.

En la tabla: **Lena, 318,196 km²**. Debajo de la tabla hay una nota: desde 2020, SADEI calcula las superficies con las líneas límite del IGN, en la proyección ETRS89 Lambert Azimutal Equivalente [5].

```{figure} ../images/ch04-03-sadei-lena.png
:alt: Tabla de SADEI «Evolución de la superficie municipal», 2026: Lena, 318,196 km², con la nota sobre el método de cálculo. Fuente: SADEI
:width: 80%

Tabla de SADEI «Evolución de la superficie municipal», 2026: Lena, 318,196 km², con la nota sobre el método de cálculo. Fuente: SADEI.
```

Nuestra cifra es 318,355. La diferencia es de 0,159 km², casi 16 hectáreas. No es mucho, solo un 0,05 %. Pero no es un error aleatorio, y tiene una causa.

## Pieza 3. De dónde sale la diferencia: UTM estira

Miramos qué sistema de referencia de coordenadas tiene la capa. El método `toProj()` da su descripción en una sola línea, en la notación de PROJ, la biblioteca de transformación de coordenadas [3]:

```python
crs = municipalities.crs()
```

```python
crs.toProj()
```

```
'+proj=utm +zone=30 +ellps=GRS80 +units=m +no_defs'
```

UTM, huso 30, elipsoide GRS80. Un huso UTM es una franja de 6 grados de longitud. Por su centro pasa el meridiano central, que en el huso 30 es el de 3° de longitud oeste. En el mapa, ese meridiano tiene la coordenada x = 500 000 m [3]. A lo largo del meridiano central, UTM encoge el mapa a propósito, un poco: lo multiplica por 0,9996, que es el factor de escala en el meridiano central. Y cuanto más lejos de él, más se estira el mapa [3, 4].

¿Dónde está Lena respecto al meridiano central? Miramos la x del centro de su polígono. La línea se lee por los puntos, de izquierda a derecha: `centroid()` da una geometría de punto en el centro del polígono, `asPoint()` saca de ella el propio punto con sus coordenadas, y `x()`, la coordenada x de ese punto.

```python
geometry.centroid().asPoint().x()
```

```
270274.4947831971
```

500 000 − 270 274 ≈ 230 km al oeste del meridiano central. Ahí el estiramiento de las longitudes es aproximadamente 0,9996 × (1 + d² / 2R²), donde d es la distancia al meridiano central y R, el radio de la Tierra, unos 6371 km. Es una forma simplificada de la fórmula de la escala de la proyección transversa de Mercator del manual de Snyder: hemos descartado la corrección por el achatamiento de la Tierra, que cambia el resultado menos de una milésima por ciento [4]. Calculamos: 230² / (2 × 6371²) ≈ 0,00065, y 0,9996 × 1,00065 ≈ 1,00025. Las longitudes están estiradas un 0,025 %. Una superficie es una longitud por otra longitud, así que está estirada el doble: 1,00025² ≈ 1,0005, es decir, un 0,05 %. Justo eso separa nuestros 318,355 de los 318,196 oficiales: 318,196 × 1,0005 ≈ 318,355.

Por tanto, nuestro plano es correcto. La superficie en UTM simplemente se ha calculado sobre un mapa un poco estirado.

## Pieza 4. La superficie en una proyección equivalente

Para medir la superficie igual que SADEI, pasamos el límite a una proyección equivalente. Para eso hacen falta dos objetos: el sistema de referencia de coordenadas al que lo pasamos y la transformación que convierte un sistema en otro [6].

```python
laea = QgsCoordinateReferenceSystem("EPSG:3035")
```

```python
laea.description()
```

```
'ETRS89-extended / LAEA Europe'
```

```python
transform = QgsCoordinateTransform(crs, laea, QgsProject.instance())
```

`QgsCoordinateTransform` recibe tres cosas: desde dónde, hacia dónde y el proyecto. Del proyecto toma la configuración de las transformaciones.

El método `transform` modifica la propia geometría, sin crear una copia. No queremos estropear el límite de Lena, así que primero hacemos una copia, un objeto `QgsGeometry` nuevo a partir del antiguo, y lo que transformamos es la copia:

```python
geometry_laea = QgsGeometry(geometry)
```

```python
geometry_laea.transform(transform)
```

```
<GeometryOperationResult.Success: 0>
```

`Success`: la transformación ha salido bien. La superficie de la copia:

```python
geometry_laea.area() / 1_000_000
```

```
318.19629976364683
```

**318,196**, como en SADEI. Y el límite original no ha cambiado:

```python
geometry.area() / 1_000_000
```

```
318.35508793067146
```

## Pieza 5. La superficie sobre el elipsoide

Hay también un camino sin una proyección nueva: calcular la superficie directamente sobre el elipsoide, sobre el modelo de la Tierra. Lo hace la clase `QgsDistanceArea` [2]. Necesita conocer el sistema de referencia de coordenadas de la geometría y el elipsoide:

```python
distance_area = QgsDistanceArea()
```

```python
distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
```

`setSourceCrs` tiene dos argumentos: el sistema de referencia de coordenadas de la geometría y el `transformContext()` del proyecto, es decir, la configuración de las transformaciones, la misma que `QgsCoordinateTransform` tomaba del proyecto. El elipsoide lo tomamos del propio sistema de referencia de coordenadas de la capa:

```python
crs.ellipsoidAcronym()
```

```
'EPSG:7019'
```

EPSG:7019 es el elipsoide GRS80, sobre el que está construido el sistema ETRS89.

```python
distance_area.setEllipsoid(crs.ellipsoidAcronym())
```

```
True
```

```python
distance_area.measureArea(geometry) / 1_000_000
```

```
318.1962896810872
```

Otra vez **318,196**. El perímetro sobre el elipsoide también es algo menor que en el mapa UTM:

```python
distance_area.measurePerimeter(geometry) / 1000
```

```
95.23674506331838
```

```python
geometry.length() / 1000
```

```
95.26091763360579
```

95,237 km frente a 95,261: el mismo 0,025 % de estiramiento de las longitudes.

¿Por qué tomamos el elipsoide del sistema de referencia de coordenadas y no del proyecto? El proyecto tiene su propio elipsoide, y puede ser otro:

```python
QgsProject.instance().ellipsoid()
```

```
'EPSG:7030'
```

EPSG:7030 es el elipsoide WGS 84. Para la superficie de un municipio, la diferencia entre GRS80 y WGS 84 es insignificante. Pero la herramienta no debe depender de lo que esté configurado en el proyecto de otra persona. Por eso toma el elipsoide de los datos.

## Al archivo

Lo reunimos todo en el script de la superficie. La superficie sobre el elipsoide la escribimos como una función, `area_km2`: servirá allí donde haga falta la superficie de un territorio. La cifra oficial la escribimos en la configuración del script, con la fuente en un comentario.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `04_03_area.py`. Es el **script de la superficie**, y así lo llamaremos hasta el final del libro. El script usa la función `find_by_code`, así que primero ejecutamos el script de búsqueda del municipio, y después el script de la superficie.

```python
# Area of one municipality, measured three ways, against the official figure.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open,
# after the municipality search script (it provides find_by_code).
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
# Official area: SADEI, Evolución de la superficie municipal, 2026 (from IGN boundary lines,
# ETRS89 Lambert Azimuthal Equal Area), Lena 318.196 km2.


def area_km2(geometry: QgsGeometry, crs: QgsCoordinateReferenceSystem) -> float:
    """Area of a geometry on the ellipsoid of its coordinate reference system, in km2."""
    distance_area = QgsDistanceArea()
    distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
    distance_area.setEllipsoid(crs.ellipsoidAcronym())
    return distance_area.measureArea(geometry) / 1_000_000


# Take the data
municipality_code = 33033        # Lena
official_km2 = 318.196           # SADEI 2026
laea = QgsCoordinateReferenceSystem("EPSG:3035")   # ETRS89 / LAEA Europe, equal area

municipalities = QgsProject.instance().mapLayersByName("municipalities")[0]
crs = municipalities.crs()

# Check the input
print(f"{municipalities.name()}: {municipalities.featureCount()} features, {crs.authid()}, ellipsoid {crs.ellipsoidAcronym()}")

# Select
municipality = find_by_code(municipalities, "CODIGO_INE", municipality_code)
geometry = municipality.geometry()

# Calculate
plane_km2 = geometry.area() / 1_000_000
geometry_laea = QgsGeometry(geometry)
geometry_laea.transform(QgsCoordinateTransform(crs, laea, QgsProject.instance()))
laea_km2 = geometry_laea.area() / 1_000_000
ellipsoid_km2 = area_km2(geometry, crs)

# Check the result
print(f"{municipality['CONCEJO']} ({municipality_code})")
for name, value in [("plane, UTM 30N", plane_km2), ("plane, LAEA Europe", laea_km2), ("ellipsoid", ellipsoid_km2)]:
    print(f"  {name}: {value:.3f} km2, {value - official_km2:+.3f} km2 against the official {official_km2}")
```

| Línea | Qué hace |
|---|---|
| `-> float` | la función entrega un número: la superficie en km² |
| `QgsGeometry(geometry)` | una copia del límite: lo que pasaremos a otra proyección es la copia, no el original |
| `for name, value in [(...), (...)]:` | una lista de pares «nombre de la vía — superficie»; el bucle reparte cada par entre dos nombres |
| `{value:.3f}` | el número con tres decimales |
| `{value - official_km2:+.3f}` | la diferencia con su signo: también se imprime el más, y se ve enseguida si es mayor o menor |

## Lo ejecutamos

Guardamos el script (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux). Ejecutamos primero el script de búsqueda del municipio, y después el script de la superficie (**Run Script**):

```
municipalities: 78 features, EPSG:25830, ellipsoid EPSG:7019
LENA (33033)
  plane, UTM 30N: 318.355 km2, +0.159 km2 against the official 318.196
  plane, LAEA Europe: 318.196 km2, +0.000 km2 against the official 318.196
  ellipsoid: 318.196 km2, +0.000 km2 against the official 318.196
```

Dos de las vías coinciden con la cifra oficial hasta la milésima de kilómetro cuadrado. La tercera, sobre el mapa UTM, da 0,159 km² más, y sabemos por qué.

## Comprobamos el resultado por una segunda vía

**La cifra oficial.** La hemos sacado a mano de la tabla de SADEI, no de nuestro código. Una coincidencia de hasta 0,001 km² dice dos cosas a la vez. El límite de IDEAS es, con toda probabilidad, el mismo con el que SADEI calcula la superficie. Y medimos de la misma manera.

**Otro municipio, otro estiramiento.** Si la causa de la diferencia es el estiramiento de UTM, en un municipio más cercano al meridiano central la diferencia tiene que ser otra. Se comprueba en el primer ejercicio, con Cabrales.

**Toda Asturias.** La suma de las 78 superficies sobre el elipsoide tiene que dar la superficie de Asturias. Se comprueba en el segundo ejercicio.

## Datos de partida

- El límite: Unidades Administrativas, servicio WFS de IDEAS, CC BY 4.0. Atribución: «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)».
- La superficie oficial: SADEI, «Evolución de la superficie municipal», 2026, con datos del IGN [5]. El conjunto lo ha publicado el Principado de Asturias en el catálogo nacional de datos abiertos con la licencia CC BY 4.0: se puede usar citando la fuente [7].

El titular de los datos de los límites es la Administración del Principado de Asturias, <https://www.asturias.es/>.

## Dato curioso

Hasta 2020, las superficies municipales de la tabla de SADEI se tomaban del Registro de Entidades Locales. En él convivían mediciones hechas en tres sistemas geodésicos y proyecciones distintos: cada cifra solo se actualizaba cuando el IGN cambiaba el límite del municipio. Desde 2020, SADEI recalcula todas las superficies de una sola manera, en una sola proyección equivalente [5]. Nuestra lección muestra a pequeña escala por qué hizo falta: un mismo límite da superficies distintas en proyecciones distintas. Por eso, junto a una cifra científica siempre se indica el método con que se ha obtenido.

## Secretos del programador

**La superficie, sobre el elipsoide o en una proyección equivalente.** Para las superficies, en la herramienta usamos `QgsDistanceArea` con el elipsoide del sistema de referencia de coordenadas de los datos.

**Las distancias junto a los edificios se pueden medir en UTM.** El estiramiento de UTM en Lena es del 0,025 % de la longitud. En 100 metros son 2,5 centímetros, mucho menos que el error de posición de una línea en el mapa. Para los intervalos de distancia, UTM sirve; para la superficie de un municipio, la diferencia ya se nota.

**Antes de transformar, una copia.** `transform` modifica la propia geometría, sin crear una copia. Si todavía hace falta el original, transformamos una copia: `QgsGeometry(geometry)`.

**Decir siempre cómo se ha medido la superficie.** «318 km²» sin el método es media respuesta. «318,196 km² sobre el elipsoide GRS80» es la respuesta entera.

## Términos nuevos

| Término | Qué significa |
|---|---|
| geometry (geometría) | el plano de un objeto de la capa: un punto, una línea, un polígono; en PyQGIS, `QgsGeometry` |
| `area()`, `length()` | la superficie y la longitud (en un polígono, el perímetro) en las unidades del sistema de referencia de coordenadas de la capa |
| meridiano central | el meridiano del centro de un huso UTM; en el huso 30, 3° O, y en el mapa, x = 500 000 m |
| factor de escala | cuántas veces es mayor la longitud en el mapa que la real; en UTM, 0,9996 en el meridiano central y mayor lejos de él |
| proyección equivalente | una proyección que conserva las superficies; para Europa, LAEA, EPSG:3035 |
| elipsoide | un modelo de la forma de la Tierra; el de ETRS89 es GRS80 (EPSG:7019) |
| `QgsCoordinateTransform` | la transformación de coordenadas de un sistema a otro |
| `QgsDistanceArea` | la medición de longitudes y superficies sobre el elipsoide |

## Si algo falla

**`NameError: name 'find_by_code' is not defined`**: se ha ejecutado el script de la superficie sin el script de búsqueda del municipio. Primero ejecutamos ese.

**La superficie sale diminuta, por ejemplo `0.035`**: la geometría se ha pasado a un sistema en grados (EPSG:4326). Una superficie en «grados cuadrados» no tiene sentido. Para la superficie, el elipsoide o una proyección equivalente.

**Después de `transform`, el límite original «se ha movido»**: no se ha transformado una copia, sino el original. Volvemos a tomar el objeto: `municipality.geometry()`.

**La superficie sobre el elipsoide coincide con la superficie en UTM**: `QgsDistanceArea` calcula en el plano si no se le ha indicado un elipsoide. Comprobamos `distance_area.willUseEllipsoid()`: tiene que dar `True`.

## Sus datos

En el script de la superficie cambie `municipality_code` por su código INE. Tome la superficie oficial del servicio de estadística de su región o del IGN y escríbala en `official_km2`, con la fuente en un comentario. A unos 180 km del meridiano central, la reducción de 0,9996 y el estiramiento se compensan: 0,9996 × (1 + 180² / (2 × 6371²)) ≈ 1. Si el municipio está más cerca del meridiano central, la superficie en UTM será menor que la oficial. Si está más lejos, mayor. Y sobre el elipsoide, si el límite es el mismo, la superficie tiene que cuadrar.

## Tres preguntas para pensar

1. ¿Por qué la superficie de Lena en UTM es mayor que la oficial y no menor?

:::{dropdown} Respuesta
Lena está unos 230 km al oeste del meridiano central del huso 30. Ahí el mapa UTM está estirado: las longitudes, aproximadamente un 0,025 %, y las superficies, aproximadamente un 0,05 %. En un mapa estirado, también la superficie sale mayor.
:::

2. ¿Para qué hacer una copia de la geometría antes de `transform`?

:::{dropdown} Respuesta
`transform` modifica la propia geometría. Sin una copia perderíamos el límite en nuestro sistema de referencia de coordenadas, y nos hace falta después: para las distancias y para el mapa.
:::

3. ¿Qué superficie de un territorio usará la herramienta, y por qué?

:::{dropdown} Respuesta
La superficie sobre el elipsoide (`QgsDistanceArea`), con el elipsoide del sistema de referencia de coordenadas de los datos. Coincide con el método oficial y no depende de en qué parte del huso UTM esté el municipio ni de la configuración del proyecto.
:::

## Tres ejercicios

1. Calcule la superficie del municipio de comprobación, Cabrales (código 33008), sobre el elipsoide y en UTM. ¿Es mayor o menor en UTM, y por qué? La superficie oficial de Cabrales en SADEI para 2026 es de 238,828 km² [5].

:::{dropdown} Respuesta
```python
cabrales = find_by_code(municipalities, "CODIGO_INE", 33008)
```

```python
round(area_km2(cabrales.geometry(), crs), 3)
```

```
238.828
```

```python
round(cabrales.geometry().area() / 1_000_000, 3)
```

```
238.766
```

```python
round(cabrales.geometry().centroid().asPoint().x())
```

```
351654
```

Sobre el elipsoide, exactamente la superficie oficial. En UTM, la superficie es 0,062 km² menor. Cabrales está a 500 000 − 351 654 ≈ 148 km del meridiano central, más cerca que Lena. Ahí la reducción de 0,9996 todavía pesa más que el estiramiento: 0,9996 × (1 + 148² / (2 × 6371²)) ≈ 0,99987. Para la superficie, eso es 0,99987² ≈ 0,99974, y 238,828 × 0,99974 ≈ 238,766. Una sola causa explica las dos diferencias: el más de Lena y el menos de Cabrales.
:::

2. La suma de las superficies de los 78 municipios sobre el elipsoide: ¿cuánto es, y cómo cuadra con la superficie de Asturias en SADEI (10 605,234 km² para 2026 [5])?

:::{dropdown} Respuesta
```python
areas = {}
```

```python
for feature in municipalities.getFeatures():
    areas[feature["CONCEJO"]] = area_km2(feature.geometry(), crs)
```

```python
round(sum(areas.values()), 3)
```

```
10605.23
```

Después de la línea del bucle pulsamos **Enter** una vez más, en una línea vacía. 10 605,230 frente a 10 605,234: una diferencia de 0,004 km², menos de media hectárea para toda Asturias. Python no imprime el último cero, por eso se ve `10605.23`.
:::

3. El diccionario `areas` del ejercicio anterior ya está en la consola. Reúna con una lista por comprensión los municipios mayores que Lena. ¿Cuántos son?

:::{dropdown} Respuesta
```python
bigger = [name for name, area in areas.items() if area > areas["LENA"]]
```

```python
len(bigger)
```

```
6
```

```python
bigger
```

```
['ALLANDE', 'ALLER', 'CANGAS DEL NARCEA', 'IBIAS', 'VALDÉS', 'TINEO']
```

Seis municipios son mayores que Lena. El siguiente por tamaño, Caso, ya es menor: 306,619 km² con el mismo cálculo sobre el elipsoide (`round(areas["CASO"], 3)`).
:::

## Notas y fuentes

1. Las respuestas del código las obtuvimos el 11.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS), y las del servicio WFS de IDEAS, el mismo día.
2. QGIS Python API 4.4: `QgsGeometry` (`area`, `length`, `centroid`, `transform`), `QgsDistanceArea` (`setSourceCrs`, `setEllipsoid`, `measureArea`, `measurePerimeter`). <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html> ; <https://qgis.org/pyqgis/4.4/core/QgsDistanceArea.html>
3. PROJ, Universal Transverse Mercator (UTM): el meridiano central del huso, el falso este de 500 000 m, la escala 0,9996. <https://proj.org/en/stable/operations/projections/utm.html>
4. J. P. Snyder, «Map Projections — A Working Manual», U.S. Geological Survey Professional Paper 1395, 1987, «8. Transverse Mercator projection», pág. 63, fórmula (8-16): la escala k en función de x; k₀ = 0,9996 para UTM. <https://pubs.usgs.gov/pp/1395/report.pdf>
5. SADEI, «Evolución de la superficie municipal», 2026, km², con la nota sobre el método de cálculo (Líneas Límite IGN, ETRS89 LAEA). <https://www.sadei.es/sadei/pxweb/es/01/01__02__04/01020412.px>
6. PyQGIS Developer Cookbook, Projections Support. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/crs.html>
7. datos.gob.es, «Evolución de la superficie municipal en el Principado de Asturias»: publicador, Principado de Asturias; condiciones de uso, CC BY 4.0. <https://datos.gob.es/es/catalogo/a03002951-evolucion-superficie-municipal-asturias>
