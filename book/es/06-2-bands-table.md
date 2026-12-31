---
title: "Los intervalos de distancia y la tabla por parroquias"
---

## Dónde lo dejamos

Cada edificio residencial de Lena tiene ya su distancia a la línea más cercana. La capa de distancias son 4183 edificios, cada uno con su número de viviendas (`numberOfDwellings`), la distancia en metros de la pared al eje de la línea más cercana (`distance_m`), el mapa del que es esa línea (`line_source`) y su clase de tensión (`voltage_class`). La capa de parroquias son las 24 parroquias de Lena, cada una con su código (`code`), su nombre (`topo_ofi`), su número de edificios residenciales (`count`) y su número de viviendas (`sum`). Estos totales por parroquias son abiertos: se ven en el mapa de parroquias. Todas las capas están en EPSG:25830, en metros.

En el pliego de condiciones de la herramienta están escritos los resultados que entrega. Dos de ellos son resultados de la primera versión [1]:

- **el resultado 1**: los edificios residenciales con su distancia, su intervalo de distancia y su número de viviendas (el tiempo de llegada se añadirá más adelante);
- **el resultado 3**: una tabla por partes del municipio, en nuestro caso por parroquias. En el pliego tiene dos formas, GeoPackage y CSV; por ahora es un archivo CSV, y la capa GeoPackage con los mismos totales llegará más adelante.

La distancia ya la tienen los edificios. Faltan dos cosas. La primera es el intervalo: en el pliego, las casas no se reparten por metros, sino en cinco intervalos de distancia, porque el error de posición de la línea en el mapa es de metros. La segunda es la propia tabla, y además una que se pueda publicar. La capa con cada casa se queda en manos de quien ejecuta la herramienta; hacia fuera solo salen totales por territorios, y los totales que corresponden a menos de cinco edificios residenciales no se muestran [1, 2].

Hoy damos a cada edificio su intervalo, montamos la tabla «parroquia × intervalo» y suprimimos en ella las cifras de forma que no se puedan ni leer ni obtener restando del total de una fila o de una columna.

Los archivos y las capas de la lección. Tres nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `buildings_distance` | **capa de distancias** | los edificios residenciales de Lena con la distancia, el mapa y la clase de la línea más cercana, del archivo de edificios `output/buildings.gpkg` |
| capa `parishes` | **capa de parroquias** | las 24 parroquias de Lena con sus totales, del archivo de parroquias `output/parishes.gpkg` |
| `config/distance_bands.csv` en la carpeta de la herramienta `linereach` | **archivo de intervalos** | archivo de configuración: los límites y los nombres de los cinco intervalos de distancia |
| `scripts/linereach_core.py` | **núcleo** | nuestras reglas en Python puro; hoy se le añade una función |
| `scripts/06_02_bands_table.py` | **script de la tabla** | script nuevo: el intervalo de cada edificio y la tabla por parroquias |
| capa `buildings_bands` | **capa de intervalos** | capa nueva en el archivo de edificios: la capa de distancias más el intervalo de cada edificio; es el resultado 1 |
| `output/table_by_parish.csv` | **tabla por parroquias** | archivo nuevo: los edificios residenciales y las viviendas de cada parroquia e intervalo, con las cifras pequeñas suprimidas; es el resultado 3 |

## Dónde estamos en el proyecto

Recordamos todo el camino, para ver para qué sirve el paso de hoy.

LineReach responde a una sola pregunta: qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La herramienta calcula las consecuencias, no la probabilidad de una avería: dónde un árbol caído sobre la línea, un conductor roto o un incendio provocado por la línea alcanzarán casas, y cuánto tardará en llegar a ellas un camión de bomberos. Esto les sirve a quienes actúan de antemano: a la distribuidora, para saber qué tramos de línea revisar y despejar primero; a los bomberos y al 112, para saber qué casas junto a las líneas quedan lejos de la ayuda; al municipio, para saber dónde hay muchas casas así en su territorio.

El trabajo va por versiones. La primera versión, la 0.1, responde a la primera mitad de la pregunta: quién vive cerca de las líneas. Para ella ya tenemos tres mapas de líneas de Lena y su comparación, los edificios residenciales del catastro con su número de viviendas, las parroquias y la distancia de cada edificio a la línea más cercana. Hoy convertimos esa distancia en dos resultados de la primera versión: una capa en la que cada edificio tiene su intervalo de distancia y una tabla por parroquias. Después vendrán el mapa de estos resultados y la comprobación de las distancias en la ortofoto. Con eso, la versión 0.1 estará lista. La segunda mitad de la pregunta, el tiempo de llegada de la ayuda, la herramienta la tendrá en versiones posteriores.

En paralelo avanza el estudio LineReach study, cuyo plan se registró de antemano [2]. Las cifras de hoy también le hacen falta. La proporción de viviendas a menos de 25 metros de una línea es la medida que el estudio calculará para los 78 municipios de Asturias y comparará con las llamadas al 112 por árboles sobre las líneas, conductores rotos y cortes de suministro. Y la tabla de viviendas por parroquias, con las celdas de menos de cinco edificios suprimidas, figura expresamente en el plan entre los resultados exploratorios de Lena y Cabrales. En el estudio, Lena es el municipio exploratorio: con él construimos y ponemos a punto el método, y sus cifras no cuentan como prueba.

## A quién entrega qué la herramienta

Hoy suprimimos parte de las cifras, y enseguida puede surgir una pregunta: si la herramienta tiene que mostrar qué casas están en peligro, ¿por qué esconder nada? La respuesta es que la herramienta tiene dos resultados distintos para dos destinatarios distintos.

```
                     LineReach
                    /         \
      buildings_bands          table_by_parish.csv
      (result 1)               (result 3)
      every building,          totals by parish,
      nothing hidden           small numbers hidden
            |                          |
      112, fire service,       book, website, paper,
      distribution company,    open tables:
      municipality:            anyone
      who acts
```

El esquema se lee así. De la herramienta salen dos ramas.

La rama de la izquierda es la capa de intervalos, el resultado 1. En ella está cada edificio residencial: dónde está, cuántas viviendas tiene, a cuántos metros está de la línea, en qué intervalo de distancia, de qué mapa es la línea más cercana y de qué clase de tensión. En ella no se suprime nada. Esta capa se queda en manos de quien ejecuta la herramienta: los bomberos y el 112, la distribuidora, el municipio. Son quienes van a actuar, y les hace falta cada casa. En el pliego de condiciones de la herramienta está escrito así: los bomberos y el 112 trabajan a nivel de edificio, y la distribuidora, a nivel de tramo de línea [1].

La rama de la derecha es la tabla por parroquias, el resultado 3. Es lo que sale hacia fuera: al libro, a la web, al artículo, a las tablas abiertas, es decir, a cualquiera. Aquí, las cifras que corresponden a menos de cinco edificios residenciales no se muestran. En el pliego, el destinatario del resultado 3 es el municipio: es a él a quien le hacen falta los totales por partes del territorio [1]. Pero una tabla con las cifras pequeñas suprimidas sirve también para publicarla en abierto, y por eso en el esquema su destinatario es más amplio.

¿Por qué no se puede entregar todo hacia fuera? Hay tres razones.

La primera son las casas concretas. Una celda «tal parroquia, a menos de 10 metros de la línea: 2 edificios, 3 viviendas» en un pueblo pequeño señala casas concretas y familias concretas. Quien conozca el pueblo sabrá de quién se trata. Un vecino, una aseguradora o un comprador lo leerán como «estas casas están en zona peligrosa». No tenemos derecho a marcar públicamente las casas de otros.

La segunda es el compromiso del estudio. En el plan, registrado antes de cualquier cálculo, está escrito: en las publicaciones, solo totales por territorios; los valores de una celda o de una parte del municipio con menos de cinco edificios no se muestran [2]. Quien revise el artículo comprobará que se ha cumplido.

La tercera es la seguridad de la red. Un mapa abierto y detallado de «aquí hay casas bajo las líneas» no solo les sirve a los equipos de emergencia. Por eso, en el mismo plan está escrito que el estudio no elabora una clasificación de los elementos de la red según su vulnerabilidad [2].

Al público le queda lo principal, la magnitud del problema: cuántas viviendas de Lena están junto a las líneas y en qué parroquias hay muchas. Las direcciones el público no las ve. Las direcciones las ven quienes van a actuar.

## Preparación: dos capas y el núcleo

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_distance', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta `buildings_distance` y `parishes`. Si no está la capa de distancias, ejecutamos el script de distancias `scripts/06_01_distance.py`; si no está la capa de parroquias, el script de parroquias `scripts/05_09_parishes.py`. Después guardamos el proyecto (**Project → Save**).

Tomamos las dos capas por su nombre:

```python
buildings = QgsProject.instance().mapLayersByName("buildings_distance")[0]
```

```python
parishes = QgsProject.instance().mapLayersByName("parishes")[0]
```

Preguntamos a cada una su número de objetos y su sistema de referencia de coordenadas:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [buildings, parishes]]
```

```
[('buildings_distance', 4183, 'EPSG:25830'), ('parishes', 24, 'EPSG:25830')]
```

Y qué campos tienen:

```python
buildings.fields().names()
```

```
['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class']
```

```python
parishes.fields().names()
```

```
['fid', 'code', 'topo_ofi', 'count', 'sum']
```

`localId` es la referencia catastral del edificio; `distance_m`, la distancia; `numberOfDwellings`, las viviendas. En las parroquias, `code` es el código de la parroquia; `topo_ofi`, su nombre oficial; `count` y `sum`, los edificios residenciales y las viviendas de la parroquia.

Importamos el núcleo: le mostramos a la consola la carpeta `scripts` y cargamos el módulo:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

`sys.path` es la lista de carpetas donde Python busca los módulos; `homePath()` es la carpeta del proyecto, en nuestro caso `linereach_lena`. Después de `import`, todo lo que hay en el núcleo está disponible a través de `core.`.

## Qué queremos saber

Cuántos edificios residenciales y cuántas viviendas de cada parroquia de Lena hay en cada intervalo de distancia a la línea, y cuáles de esas cifras se pueden publicar.

La idea de la lección:

```
buildings_distance (distance_m)                 parishes (code)
        |                                              |
        | band_for_distance (core)                     |
        v                                              |
   band of every building  ---- join by location ------+
        |
        v
   cells: (parish, band) -> [buildings, dwellings]
        |
        | cells_to_hide (core): small numbers, and numbers that subtraction would give
        v
   table_by_parish.csv (result 3)        layer buildings_bands (result 1)
```

El esquema se lee de arriba abajo. Arriba a la izquierda está la capa de distancias: cada edificio residencial tiene su distancia a la línea más cercana. La regla del núcleo `band_for_distance` convierte esa distancia en un número de intervalo. A la derecha está la capa de parroquias, con el código de cada parroquia. La unión por localización asigna a cada edificio su parroquia. Después, los edificios se reparten en las celdas de la tabla: una celda es una pareja «parroquia, intervalo», y tiene dos cifras, los edificios y las viviendas. La función del núcleo `cells_to_hide` marca las celdas que no se pueden mostrar: las cifras pequeñas y las que se pueden obtener restando de los totales. Abajo hay dos resultados. A la izquierda, la tabla por parroquias `table_by_parish.csv`, el resultado 3, con esas celdas suprimidas. A la derecha, la capa de intervalos `buildings_bands`, el resultado 1, con cada edificio: se queda en manos de quien ejecuta la herramienta.

Paso a paso:

1. **El intervalo de un edificio.** La regla de los intervalos ya está en el núcleo; la comprobamos con un edificio y en los límites.
2. **El intervalo de cada edificio.** La misma regla en un bucle.
3. **La parroquia de cada edificio.** Los edificios reciben el código de su parroquia.
4. **Las celdas de la tabla.** Contamos los edificios y las viviendas por parejas «parroquia, intervalo».
5. **Qué cifras no se pueden publicar.** Las pequeñas, y las que se calculan restando de los totales abiertos.
6. **La regla, al núcleo.** Una función nueva del núcleo decide qué celdas suprimir.

La habilidad nueva de la lección es una tabla para publicar en la que las cifras pequeñas están suprimidas de forma que no se puedan obtener restando del total de su fila o de su columna. La regla de qué celdas suprimir es un cálculo sin mapa, así que va al núcleo. La capa de QGIS hace aquello para lo que hace falta un mapa: encuentra la parroquia de cada edificio.

La comprobación de la lección: otra herramienta de QGIS, `native:statisticsbycategories`, cuenta a su manera los edificios y las viviendas por intervalos, y las sumas por parroquias se cotejan con los totales de la capa de parroquias.

## Datos de partida

No hay datos nuevos: trabajamos con la capa de distancias (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026) y la capa de parroquias (servicio de IDEAS, capa Parroquias), todas en EPSG:25830. Las atribuciones:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
© OpenStreetMap contributors, https://www.openstreetmap.org/copyright
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)
```

## Pieza 1. El intervalo de un edificio

Los intervalos están escritos en el archivo de intervalos, en la carpeta de la herramienta `linereach`. La carpeta de la herramienta está junto a la carpeta de trabajo, así que la ruta la montamos desde la carpeta del proyecto: `parent` es la carpeta de arriba, es decir, la que contiene a las dos.

```python
bands_file = Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv"
```

La función del núcleo `read_bands` lee el archivo, lo comprueba y responde con una lista de intervalos:

```python
bands = core.read_bands(bands_file)
```

```python
len(bands), bands[0]
```

```
(5, DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors'))
```

Cinco intervalos. Cada uno es un objeto de la clase `DistanceBand` del núcleo: el número `band`, el límite inferior `from_m`, el superior `to_m` y el nombre `label`. Los cinco:

| `band` | `from_m` | `to_m` | `label` |
|---|---|---|---|
| 1 | 0 | 10 | under or beside the conductors |
| 2 | 10 | 25 | very close |
| 3 | 25 | 50 | close |
| 4 | 50 | 100 | near |
| 5 | 100 | ninguno | beyond 100 m |

La regla de los intervalos: el límite inferior pertenece al intervalo, y el superior, no. Una casa a 10 metros justos cae en el segundo intervalo, no en el primero. Así, cada casa cae exactamente en un intervalo. El último intervalo no tiene límite superior.

Tomamos el primer edificio de la capa de distancias:

```python
first = next(buildings.getFeatures())
```

```python
first["distance_m"], first["numberOfDwellings"]
```

```
(15.7, 2)
```

15,7 metros, dos viviendas. Su intervalo lo da la función del núcleo `band_for_distance`: recibe la distancia y la lista de intervalos y responde con el número de intervalo:

```python
core.band_for_distance(first["distance_m"], bands)
```

```
2
```

El intervalo 2, de 10 a 25 metros. Comprobamos la regla en los límites: cero, un poco menos de diez y diez justos.

```python
core.band_for_distance(0, bands), core.band_for_distance(9.99, bands), core.band_for_distance(10, bands)
```

```
(1, 1, 2)
```

Cero, el primer intervalo; 9,99, también el primero; 10, ya el segundo. La regla funciona tal como está escrita en el pliego.

Un apunte sobre la precisión. El campo `distance_m` guarda la distancia al centímetro, y el intervalo lo tomamos con esa cifra. Una casa a 9,996 metros está anotada como 10,00 y caerá en el segundo intervalo. Medio centímetro no significa nada al lado del error de posición de las líneas en el mapa: BTN declara hasta 5 metros y OpenStreetMap no declara ninguna precisión.

**En pocas palabras:** `core.read_bands` da los cinco intervalos del archivo de intervalos, y `core.band_for_distance`, el número de intervalo de una distancia; el límite inferior entra, el superior no.

## Pieza 2. El intervalo de cada edificio

Ahora lo mismo para todos los edificios. Las respuestas las guardamos en un diccionario: la clave es la referencia catastral, y el valor, el intervalo. La referencia catastral de un edificio es la misma en todas las capas, así que con ella la respuesta siempre llega a su edificio.

```python
building_band = {b["localId"]: core.band_for_distance(b["distance_m"], bands) for b in buildings.getFeatures()}
```

Es un diccionario montado en un bucle: para cada edificio `b` de la capa, la clave es `b["localId"]`, y el valor, el intervalo de su distancia.

```python
len(building_band)
```

```
4183
```

Cada uno de los 4183 edificios tiene su intervalo. ¿Cuántos edificios hay en cada intervalo? El núcleo tiene para eso la función `count_by_band`: recibe una lista de intervalos, uno por edificio, y responde con un diccionario «intervalo → número de edificios». `values()` entrega los valores del diccionario, y `list` hace con ellos una lista:

```python
core.count_by_band(list(building_band.values()))
```

```
{2: 175, 3: 395, 4: 950, 1: 53, 5: 2610}
```

El orden de las claves es el orden en que los intervalos han aparecido en la capa; no influye en las propias cifras. Las ponemos en orden:

| Intervalo | Distancia | Edificios residenciales |
|---|---|---|
| 1 | de 0 a 10 m | 53 |
| 2 | de 10 a 25 m | 175 |
| 3 | de 25 a 50 m | 395 |
| 4 | de 50 a 100 m | 950 |
| 5 | 100 m o más | 2610 |

En total, 4183. Son cifras exploratorias de Lena. Las viviendas por intervalos las contará el script de la tabla.

**En pocas palabras:** el diccionario `building_band` guarda el intervalo de cada edificio por su referencia catastral; `core.count_by_band` cuenta los edificios de cada intervalo.

## Pieza 3. La parroquia de cada edificio

Para contar por parroquias, cada edificio tiene que conocer su parroquia. Es una cuestión de localización: en qué parroquia está el contorno del edificio. Para eso está la herramienta de Processing `native:joinattributesbylocation`; en el panel **Processing Toolbox** se llama **Join attributes by location** [3]. Toma la capa a la que unimos (`INPUT`, en nuestro caso los edificios) y la capa de la que tomamos los campos (`JOIN`, en nuestro caso las parroquias). Cada edificio recibe los campos de la parroquia con la que tiene la relación de localización indicada.

La línea es larga; es una sola celda de la consola:

```python
with_parish = processing.run("native:joinattributesbylocation", {"INPUT": buildings, "JOIN": parishes, "PREDICATE": [0], "JOIN_FIELDS": ["code", "topo_ofi"], "METHOD": 2, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parámetro | Qué significa |
|---|---|
| `"INPUT": buildings` | a qué capa unimos: los edificios de la capa de distancias |
| `"JOIN": parishes` | de dónde tomamos los campos: las parroquias |
| `"PREDICATE": [0]` | qué relación de localización: `0`, se cortan (intersects) |
| `"JOIN_FIELDS": ["code", "topo_ofi"]` | qué campos de la parroquia se anotan en el edificio: el código y el nombre |
| `"METHOD": 2` | si el edificio corta dos parroquias, tomar aquella con la que comparte más superficie: cada edificio cae exactamente en una parroquia |
| `"DISCARD_NONMATCHING": False` | los edificios sin parroquia no se descartan: se quedan con los campos vacíos |
| `"PREFIX": ""` | no añadir nada a los nombres de los campos unidos |
| `"OUTPUT": "memory:"` | el resultado es una capa temporal en memoria |

```python
with_parish.featureCount(), with_parish.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'code', 'topo_ofi'])
```

Los mismos 4183 edificios, y a cada uno se le han añadido `code` y `topo_ofi`. ¿Cuántos edificios se han quedado sin parroquia?

```python
len([f for f in with_parish.getFeatures() if f["code"] is None])
```

```
2
```

Dos. Son los dos edificios residenciales del catastro de Lena que están fuera del límite del municipio: fuera del límite no hay parroquias de Lena. No los perdemos: los contamos en una fila aparte de la tabla, «fuera de toda parroquia». El número de edificios de esta fila, dos, sí lo decimos: sin él, los edificios de la tabla no cuadrarían con los de la capa. En cambio, sus viviendas no aparecerán en la tabla: la fila corresponde a menos de cinco edificios residenciales, y la regla del pliego vale para ella igual que para cualquier celda.

**En pocas palabras:** `native:joinattributesbylocation` con `METHOD: 2` da a cada edificio exactamente una parroquia; los 2 edificios de fuera del límite se quedan sin parroquia y van en una fila aparte.

## Pieza 4. Las celdas de la tabla

La tabla que queremos tiene esta forma: las filas son las parroquias, las columnas son los intervalos, y en cada celda hay dos cifras, los edificios residenciales y las viviendas.

```
                    band 1   band 2   band 3   band 4   band 5
parish A           [b, d]   [b, d]   [b, d]   [b, d]   [b, d]
parish B           [b, d]   ...
...
outside every
parish             [b, d]   ...                          b: buildings, d: dwellings
```

Hay 25 filas: 24 parroquias y la fila «fuera de toda parroquia». Las celdas son 25 × 5 = 125.

Cada celda se encuentra cómodamente por la pareja «código de parroquia, número de intervalo». Una pareja de valores entre paréntesis Python la llama tupla, y una tupla puede ser la clave de un diccionario. El valor es una lista de dos números: cuántos edificios y cuántas viviendas.

```
cells[("331600", 1)] = [20, 117]
        |         |      |    |
     parish     band   buildings dwellings
```

Un diccionario vacío:

```python
cells = {}
```

Y el bucle por los edificios con parroquia. Es una sola celda de la consola, de cuatro líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
for f in with_parish.getFeatures():
    row = cells.setdefault((f["code"], building_band[f["localId"]]), [0, 0])
    row[0] += 1
    row[1] += f["numberOfDwellings"]
```

| Línea | Qué hace |
|---|---|
| `for f in with_parish.getFeatures():` | cada edificio con parroquia, uno tras otro |
| `(f["code"], building_band[f["localId"]])` | la clave de la celda: el código de la parroquia del edificio y su intervalo, del diccionario `building_band` |
| `cells.setdefault(clave, [0, 0])` | la lista de la celda; si la celda todavía no existe, se anota antes con la lista `[0, 0]` |
| `row[0] += 1` | un edificio más en esta celda |
| `row[1] += f["numberOfDwellings"]` | y sus viviendas |

`setdefault` entrega la misma lista que está en el diccionario, no una copia. Por eso, `row[0] += 1` cambia la cifra directamente en la celda del diccionario.

¿Cuántas celdas han salido?

```python
len(cells)
```

```
106
```

106 de 125. Las otras 19 celdas están vacías: en esas parroquias e intervalos no hay edificios residenciales, y el bucle no se las ha encontrado ni una vez.

¿Han entrado en las celdas todos los edificios y todas las viviendas?

```python
sum(row[0] for row in cells.values()), sum(row[1] for row in cells.values())
```

```
(4183, 8196)
```

4183 edificios y 8196 viviendas, exactamente los mismos que en la capa de distancias.

Miramos una parroquia, La Pola, donde está el centro de Lena. Sus totales en la capa de parroquias:

```python
[(f["code"], f["topo_ofi"], f["count"], f["sum"]) for f in parishes.getFeatures() if f["topo_ofi"] == "POLA, LA"]
```

```
[('331600', 'POLA, LA', 966, 4550.0)]
```

Y sus celdas por intervalos. `cells.get(clave, [0, 0])` entrega la celda, y si no existe, `[0, 0]`:

```python
[cells.get(("331600", band), [0, 0]) for band in [1, 2, 3, 4, 5]]
```

```
[[20, 117], [27, 48], [52, 215], [136, 462], [731, 3708]]
```

Edificios: 20 + 27 + 52 + 136 + 731 = 966. Viviendas: 117 + 48 + 215 + 462 + 3708 = 4550. Las celdas de la parroquia suman su total.

**En pocas palabras:** el diccionario `cells`, con la tupla «código de parroquia, intervalo» como clave, guarda los edificios y las viviendas de cada celda de la tabla; las celdas suman los totales de las parroquias y del municipio.

## Pieza 5. Qué cifras no se pueden publicar

La regla está escrita en el pliego de condiciones y en el plan del estudio antes de cualquier cálculo: una cifra no se muestra si corresponde a menos de cinco edificios residenciales [1, 2]. El sentido es sencillo. En una celda «parroquia, intervalo 1» con dos casas, el número de viviendas habla de dos casas concretas junto a la línea. Quien conozca el pueblo reconocerá también las casas.

Las celdas con menos de cinco edificios:

```python
small = [key for key, row in cells.items() if row[0] < 5]
```

```python
len(small)
```

```
24
```

24 celdas con uno, dos, tres o cuatro edificios. Y otras 19 celdas vacías, con cero edificios. El cero también es menos de cinco, y la regla del pliego está formulada justamente así. Suprimir las celdas vacías también tiene sentido en el fondo: si las celdas vacías se muestran con un cero y las celdas con una casa se suprimen, cada celda suprimida querrá decir «de una a cuatro casas». Si se suprimen también los ceros, por una celda suprimida no se puede saber si allí hay casas siquiera.

Así que suprimimos 24 + 19 = 43 celdas. ¿Basta con eso? No, y este es el porqué.

Los totales de las parroquias son abiertos: están en la capa de parroquias y en el mapa de parroquias. Tomamos la parroquia de Cabezón:

```python
[(f["code"], f["topo_ofi"], f["count"], f["sum"]) for f in parishes.getFeatures() if f["topo_ofi"] == "CABEZÓN"]
```

```
[('330100', 'CABEZÓN', 55, 57.0)]
```

55 edificios residenciales, 57 viviendas. ¿En qué intervalos tiene menos de cinco edificios?

```python
[band for band in [1, 2, 3, 4, 5] if cells.get(("330100", band), [0, 0])[0] < 5]
```

```
[1]
```

Solo en el intervalo 1. Las otras cuatro celdas de Cabezón las mostraríamos. Entonces cualquiera puede tomar el total abierto de la parroquia y restarle las cuatro celdas mostradas. Comprobamos si eso da la cifra suprimida. Las cifras mismas no las imprimimos: en el libro tampoco se publican. Solo preguntamos si coinciden.

El total abierto de viviendas de la parroquia:

```python
parish_dwellings = [f["sum"] for f in parishes.getFeatures() if f["code"] == "330100"][0]
```

La suma de viviendas de las cuatro celdas mostradas:

```python
shown_dwellings = sum(cells[("330100", band)][1] for band in [2, 3, 4, 5])
```

El total menos lo mostrado, ¿es igual a la celda suprimida?

```python
parish_dwellings - shown_dwellings == cells.get(("330100", 1), [0, 0])[1]
```

```
True
```

Es igual. La cifra suprimida se reconstruye con una simple resta, y suprimirla solo con la regla «menos de cinco» no sirve de nada.

Así pasa siempre que en una fila (o en una columna) de la tabla hay exactamente una celda suprimida y el total de esa fila (o columna) está publicado. El total de una fila es el total de la parroquia. El de una columna, el total del intervalo en todo el municipio, que también publicamos.

```
             band 1  band 2  band 3  band 4  band 5   total (published)
parish        [ ? ]   shown   shown   shown   shown       shown
                ^
                |   total - shown cells = the hidden cell
```

La salida: en una fila así, suprimir otra celda. Entonces la resta del total de la fila da solo la suma de las dos celdas suprimidas, no cada una de ellas. Tomamos la más pequeña de las celdas mostradas de la fila: es la que menos información cuesta. Pero la nueva celda suprimida está también en su columna, y allí puede quedar exactamente una celda suprimida. Por eso repetimos la comprobación en todas las filas y columnas, hasta que no quede ni una fila ni una columna con una única celda suprimida.

**En pocas palabras:** suprimimos cada celda con menos de cinco edificios, también las vacías; y mientras en una fila o una columna quede exactamente una celda suprimida, se puede calcular con el total abierto, y hay que suprimir otra.

## Pieza 6. La regla, al núcleo

Qué celdas suprimir es una regla sin mapa: a la entrada, el diccionario de celdas, la lista de filas, la lista de columnas y el umbral. Las reglas así viven en nuestro núcleo. Le añadimos la función `cells_to_hide`.

Abrimos `scripts/linereach_core.py` en el editor de la consola (**Open Script…**). En el comentario sobre las fuentes, arriba del archivo, después de las líneas sobre los intervalos de distancia, añadimos dos líneas:

```python
# Small numbers: published tables hide cells with fewer than 5 residential
# buildings, and any cell whose value could be found by subtraction (specification, section 7).
```

Y después de la función `count_by_band`, antes de la función `segment_minutes`, escribimos la función nueva:

```python
def cells_to_hide(cells: dict[tuple, list[int]], rows: list, columns: list, min_buildings: int = 5) -> list[tuple]:
    """Cells of a table whose numbers are not published.

    cells: (row, column) -> [buildings, dwellings]; a cell that is not there has no buildings.
    First, every cell with fewer than min_buildings buildings is hidden.
    Then, while a row or a column has exactly one hidden cell, its value could be found
    by subtracting the shown cells from the published total, so the shown cell with
    the fewest buildings in that row or column is hidden too.
    """
    hidden = []
    for row in rows:
        for column in columns:
            if cells.get((row, column), [0, 0])[0] < min_buildings:
                hidden.append((row, column))

    lines = [[(row, column) for column in columns] for row in rows]       # one list per row
    lines += [[(row, column) for row in rows] for column in columns]      # one list per column
    changed = True
    while changed:
        changed = False
        for line in lines:
            hidden_here = [key for key in line if key in hidden]
            shown_here = [key for key in line if key not in hidden]
            if len(hidden_here) == 1 and shown_here:
                hidden.append(min(shown_here, key=lambda key: cells[key][0]))
                changed = True
    return hidden
```

Guardamos el archivo (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux).

La vemos por partes. La primera parte es el primer paso de la regla:

| Línea | Qué hace |
|---|---|
| `def cells_to_hide(cells, rows, columns, min_buildings=5)` | la función recibe el diccionario de celdas, la lista de filas (en nuestro caso, códigos de parroquia), la lista de columnas (números de intervalo) y el umbral; si no se indica el umbral, es 5 |
| `-> list[tuple]` | anotación: la función responde con una lista de tuplas, las claves de las celdas suprimidas |
| `hidden = []` | la lista de celdas suprimidas, de momento vacía |
| los dos `for` anidados | todas las parejas «fila, columna», es decir, las 125 celdas, también las vacías |
| `cells.get((row, column), [0, 0])[0]` | el número de edificios de la celda; una celda vacía no está en el diccionario, y `get` da `[0, 0]` |
| `if ... < min_buildings: hidden.append(...)` | por debajo del umbral, la celda se suprime |

La segunda parte son las líneas de la tabla. Una línea es una fila o una columna: la lista de las claves de sus celdas.

| Línea | Qué hace |
|---|---|
| `lines = [[(row, column) for column in columns] for row in rows]` | la lista de las filas de la tabla: para cada parroquia, las cinco claves de sus celdas |
| `lines += [[(row, column) for row in rows] for column in columns]` | se le añaden las columnas: para cada intervalo, 25 claves; `+=` en una lista añade al final |

La tercera parte es la repetición, mientras haya algo que suprimir. Aquí aparece una palabra nueva, `while`. El bucle `for` recorre una lista ya hecha y sabe cuántos pasos dará. El bucle `while` («mientras») repite sus líneas mientras la condición sea cierta, y cuántos pasos dará no se sabe de antemano [4].

```
changed = True
while changed:            <- go on while the last pass changed something
    changed = False       <- this pass has changed nothing yet
    for every line:
        exactly one hidden cell and some shown ones?
            hide the smallest shown cell
            changed = True    <- so one more pass is needed
```

| Línea | Qué hace |
|---|---|
| `changed = True` | para que el bucle empiece |
| `while changed:` | repetir mientras en la pasada anterior se haya suprimido algo |
| `changed = False` | al comienzo de la pasada: todavía no se ha suprimido nada |
| `hidden_here`, `shown_here` | las celdas suprimidas y las mostradas de esta línea |
| `if len(hidden_here) == 1 and shown_here:` | exactamente una celda suprimida, y hay algo más que suprimir |
| `min(shown_here, key=lambda key: cells[key][0])` | la celda mostrada con menos edificios; `lambda` es una pequeña función escrita en el mismo sitio: por la clave de una celda responde con su número de edificios |
| `changed = True` | después de esto hace falta otra pasada |
| `return hidden` | cuando una pasada no ha cambiado nada, todas las líneas están bien: entregamos la lista |

¿Por qué el bucle termina siempre? Cada pasada que cambia algo suprime al menos una celda nueva, y el número de celdas es finito, 125. En el peor de los casos se suprimirá todo, y entonces no quedará nada que cambiar.

La consola guarda en memoria la versión del núcleo que leyó al hacer `import`. Para que lea el archivo corregido hace falta `importlib.reload`:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../linereach_lena/scripts/linereach_core.py'>
```

En lugar de `...`, cada uno tendrá su propia ruta a la carpeta de trabajo.

Las filas de la tabla son los códigos de las 24 parroquias y la fila «fuera de toda parroquia», que no tiene código, `None`:

```python
codes = [f["code"] for f in parishes.getFeatures()] + [None]
```

```python
len(codes)
```

```
25
```

Qué celdas suprimir:

```python
hidden = core.cells_to_hide(cells, codes, [1, 2, 3, 4, 5])
```

```python
len(hidden)
```

```
55
```

55 celdas. De ellas, por el primer paso, «menos de cinco edificios»:

```python
len([key for key in hidden if cells.get(key, [0, 0])[0] < 5])
```

```
43
```

43, las mismas 24 pequeñas y 19 vacías. Otras 12 celdas se han suprimido en el segundo paso, para que lo suprimido no se pueda obtener restando del total de una fila o de una columna.

¿Qué ha pasado con Cabezón?

```python
[band for band in [1, 2, 3, 4, 5] if ("330100", band) in hidden]
```

```
[1, 2, 5]
```

El intervalo 1 se ha suprimido en el primer paso. ¿De dónde salen los otros dos? Lo vemos según la regla.

Después del primer paso, en la fila de Cabezón había una celda suprimida, la del intervalo 1. La regla suprime la más pequeña de las celdas mostradas de la fila. Cuál es lo preguntamos sin imprimir las cifras:

```python
min([b for b in [2, 3, 4, 5]], key=lambda b: cells[("330100", b)][0])
```

```
2
```

El intervalo 2. Ahora, las columnas. Cuántas celdas de cada columna suprimió el primer paso:

```python
{band: len([c for c in codes if cells.get((c, band), [0, 0])[0] < 5]) for band in [1, 2, 3, 4, 5]}
```

```
{1: 23, 2: 12, 3: 5, 4: 2, 5: 1}
```

En la columna del intervalo 5, después del primer paso, hay una celda suprimida, y el total del intervalo 5 en toda Lena lo publicamos. Es la celda de la fila «fuera de toda parroquia»:

```python
cells.get((None, 5), [0, 0])[0] < 5
```

```
True
```

Así que en la columna 5 hay que suprimir otra celda, la más pequeña de las mostradas:

```python
min([c for c in codes if cells.get((c, 5), [0, 0])[0] >= 5], key=lambda c: cells[(c, 5)][0])
```

```
'330100'
```

Es Cabezón. Así es como se han suprimido los intervalos 2 y 5 de la parroquia.

Comprobamos lo principal: si queda alguna fila o columna con una única celda suprimida. Las filas:

```python
[code for code in codes if len([b for b in [1, 2, 3, 4, 5] if (code, b) in hidden]) == 1]
```

```
[]
```

Las columnas:

```python
[b for b in [1, 2, 3, 4, 5] if len([code for code in codes if (code, b) in hidden]) == 1]
```

```
[]
```

Las dos listas están vacías. Y La Pola, donde hay muchas casas, la regla no la ha tocado:

```python
[(band, cells.get(("331600", band), [0, 0]), ("331600", band) in hidden) for band in [1, 2, 3, 4, 5]]
```

```
[(1, [20, 117], False), (2, [27, 48], False), (3, [52, 215], False), (4, [136, 462], False), (5, [731, 3708], False)]
```

**En pocas palabras:** `core.cells_to_hide` suprime las celdas por debajo del umbral y después, mientras en una fila o una columna quede una sola celda suprimida, suprime la mostrada más pequeña; en la tabla de Lena, 55 celdas suprimidas de 125.

## Al archivo del script

Lo reunimos todo en el script de la tabla. Qué tiene de nuevo respecto a la consola:

- **El campo `band` en la capa nueva.** Igual que los campos de la capa de distancias: `native:fieldcalculator` hace una copia de la capa con un campo vacío, y `changeAttributeValues` escribe en él los intervalos con una sola llamada. El tipo de campo `1` es número entero.
- **La parroquia la buscamos para la capa de intervalos**, y el intervalo de la celda lo tomamos de su campo `band`.
- **Las filas de la tabla, por orden alfabético.** `sorted` ordena las parejas «nombre, código» por el nombre de la parroquia; la fila «fuera de toda parroquia» la añadimos al final.
- **La tabla es una lista de diccionarios**, un diccionario por celda: el código de la parroquia, el nombre, el número y el nombre del intervalo, los edificios, las viviendas y la marca `hidden`.
- **Una celda suprimida lleva vacíos los edificios y las viviendas, y `hidden` = `yes`.** ¿Por qué no escribir «<5»? El umbral se refiere a los edificios, no a las viviendas. En una celda suprimida puede haber tres edificios y cuarenta viviendas, y un «<5» en la columna de viviendas sería falso.
- **La escritura en CSV.** `csv.DictWriter` escribe diccionarios como filas del archivo [4]: `fieldnames` son los nombres de las columnas en orden, `writeheader()` escribe la primera fila con los nombres, y `writerows(table)`, todas las filas de la tabla. `newline=""` al abrir el archivo lo necesita el módulo `csv` para que en Windows las filas no queden separadas por filas vacías de más.
- **Las comprobaciones del resultado:** las viviendas de todas las celdas son iguales a las viviendas de todos los edificios; la tabla tiene 25 × 5 filas; ni en una fila ni en una columna hay una única celda suprimida.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `06_02_bands_table.py`. Es el **script de la tabla**, y así lo llamaremos hasta el final del libro.

```python
# Distance band of every residential building, and the table of buildings and dwellings
# by parish and band, with the small numbers hidden so that they cannot be found again.
# Saves the layer buildings_bands to output/buildings.gpkg and the table to output/table_by_parish.csv.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers buildings_distance and parishes in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)

import csv
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
min_buildings = 5                        # fewer residential buildings than this: the numbers are hidden
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
project_folder = Path(project.homePath())
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
buildings_file = project_folder / "output" / "buildings.gpkg"
table_file = project_folder / "output" / "table_by_parish.csv"

# Check the input
layers = {}
for name in ["buildings_distance", "parishes"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["buildings_distance"]
parishes = layers["parishes"]
bands = core.read_bands(bands_file)
print(f"buildings: {buildings.featureCount()}, parishes: {parishes.featureCount()}, bands: {len(bands)}")

# Calculate
building_band = {}                       # localId -> band
for building in buildings.getFeatures():
    band = core.band_for_distance(building["distance_m"], bands)
    if band is None:
        raise ValueError(f"no band for the distance {building['distance_m']}")
    building_band[building["localId"]] = band

buildings_bands = processing.run("native:fieldcalculator", {
    "INPUT": buildings,
    "FIELD_NAME": "band",
    "FIELD_TYPE": 1,                     # 1: whole number
    "FIELD_LENGTH": 2,
    "FIELD_PRECISION": 0,
    "FORMULA": "NULL",                   # empty for now, filled from building_band below
    "OUTPUT": "memory:",
})["OUTPUT"]
buildings_bands.setName("buildings_bands")
position = buildings_bands.fields().indexOf("band")
changes = {f.id(): {position: building_band[f["localId"]]} for f in buildings_bands.getFeatures()}
buildings_bands.dataProvider().changeAttributeValues(changes)

with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings_bands,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]

cells = {}                               # (parish code, band) -> [buildings, dwellings]
for feature in with_parish.getFeatures():
    row = cells.setdefault((feature["code"], feature["band"]), [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]

parish_rows = sorted((f["topo_ofi"], f["code"]) for f in parishes.getFeatures())
parish_rows.append(("outside every parish", None))
codes = [code for name, code in parish_rows]
band_numbers = [band.band for band in bands]
hidden = core.cells_to_hide(cells, codes, band_numbers, min_buildings)

table = []                               # one row per parish and band
for parish_name, code in parish_rows:
    for band in bands:
        n_buildings, n_dwellings = cells.get((code, band.band), [0, 0])
        is_hidden = (code, band.band) in hidden
        table.append({
            "parish_code": code if code is not None else "",
            "parish": parish_name,
            "band": band.band,
            "band_label": band.label,
            "buildings": "" if is_hidden else n_buildings,
            "dwellings": "" if is_hidden else n_dwellings,
            "hidden": "yes" if is_hidden else "no",
        })

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_cells = sum(row[1] for row in cells.values())
if in_cells != all_dwellings:
    raise ValueError(f"dwellings in the table {in_cells} != dwellings by building {all_dwellings}")
if len(table) != len(parish_rows) * len(bands):
    raise ValueError(f"{len(table)} rows, expected {len(parish_rows) * len(bands)}")
for code in codes:
    if len([band for band in band_numbers if (code, band) in hidden]) == 1:
        raise ValueError(f"parish {code}: one hidden cell could be found by subtraction")
for band in band_numbers:
    if len([code for code in codes if (code, band) in hidden]) == 1:
        raise ValueError(f"band {band}: one hidden cell could be found by subtraction")
print(f"buildings_bands: {buildings_bands.featureCount()} buildings, {buildings_bands.crs().authid()}")
print("  by band, all of Lena:")
for band in bands:
    n_buildings = sum(row[0] for (code, b), row in cells.items() if b == band.band)
    n_dwellings = sum(row[1] for (code, b), row in cells.items() if b == band.band)
    print(f"    {band.band} {band.label:31} {n_buildings:5} buildings {n_dwellings:5} dwellings")
print(f"table: {len(table)} rows ({len(parish_rows)} parish rows x {len(bands)} bands), dwellings {in_cells} = {all_dwellings}")
small = len([key for key in hidden if cells.get(key, [0, 0])[0] < min_buildings])
print(f"  hidden: {len(hidden)} rows ({small} with fewer than {min_buildings} residential buildings, {len(hidden) - small} so that they cannot be found by subtraction)")

# Save
processing.run("native:package", {
    "LAYERS": [buildings_bands],
    "OUTPUT": str(buildings_file),
    "OVERWRITE": False,
})
print(f"saved: {buildings_file.name}, layer {buildings_bands.name()}")

with open(table_file, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
    writer.writeheader()
    writer.writerows(table)
print(f"saved: {table_file.name}, {len(table)} rows")

if project.mapLayersByName("buildings_bands"):
    print("the project already has the layer buildings_bands: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{buildings_file}|layername=buildings_bands", "buildings_bands", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer buildings_bands did not open from {buildings_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: buildings_bands, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Algunas líneas que en la consola no estaban:

| Línea | Qué hace |
|---|---|
| `min_buildings = 5` | el umbral, al principio del script, en el apartado de los datos: así se ve con qué umbral se ha obtenido la tabla |
| `"FIELD_TYPE": 1` | el tipo del campo nuevo es número entero; la distancia era `0`, decimal |
| `sorted((f["topo_ofi"], f["code"]) for f in ...)` | las parejas «nombre, código»; `sorted` compara las parejas por su primer elemento, el nombre |
| `codes = [code for name, code in parish_rows]` | los códigos en el mismo orden que las filas de la tabla; el último es `None` |
| `code if code is not None else ""` | en el archivo, la fila «fuera de toda parroquia» lleva el código vacío, no la palabra `None` |
| `"" if is_hidden else n_buildings` | una celda suprimida es un valor vacío |
| `list(table[0].keys())` | los nombres de las columnas son las claves del primer diccionario de la tabla, en orden |
| `with open(table_file, "w", encoding="utf-8", newline="") as f:` | abrir el archivo para escribir (`"w"`) con la codificación UTF-8; si el archivo existe, se escribe de nuevo |
| `(code, b), row in cells.items()` | cada clave, que es una tupla, se reparte enseguida en código e intervalo |

## Lo ejecutamos

Guardamos el script de la tabla (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
buildings: 4183, parishes: 24, bands: 5
buildings_bands: 4183 buildings, EPSG:25830
  by band, all of Lena:
    1 under or beside the conductors     53 buildings   151 dwellings
    2 very close                        175 buildings   246 dwellings
    3 close                             395 buildings   569 dwellings
    4 near                              950 buildings  1344 dwellings
    5 beyond 100 m                     2610 buildings  5886 dwellings
table: 125 rows (25 parish rows x 5 bands), dwellings 8196 = 8196
  hidden: 55 rows (43 with fewer than 5 residential buildings, 12 so that they cannot be found by subtraction)
saved: buildings.gpkg, layer buildings_bands
saved: table_by_parish.csv, 125 rows
added to the project: buildings_bands, 4183 features, EPSG:25830
```

Los edificios por intervalos son los mismos que en la consola. Guardamos el proyecto (**Project → Save**). En la segunda ejecución, la última línea será `the project already has the layer buildings_bands: nothing to add`, y el archivo de la tabla se escribirá de nuevo.

Cómo leer estas cifras. Son cifras exploratorias de Lena: según el plan del LineReach study, no cuentan como prueba. A menos de 10 metros del eje de una línea hay 53 edificios residenciales con 151 viviendas. A menos de 25 metros, en los intervalos 1 y 2, 228 edificios y 397 viviendas. La distancia se mide hasta el eje de la línea, y los conductores van a ambos lados de él, así que en las líneas de alta tensión la distancia real al conductor es menor que la anotada (supuesto A2).

En la tabla por parroquias hay 55 celdas suprimidas de 125.

## Comprobamos el resultado por una segunda vía

**Los intervalos, con otra herramienta.** `native:statisticsbycategories`, en el panel **Processing Toolbox**, **Statistics by categories** [3], agrupa los objetos de una capa por el valor de un campo y calcula para cada grupo el número de objetos (`count`) y la suma de otro campo (`sum`). No conoce nuestro diccionario.

La capa de intervalos guardada:

```python
saved = QgsProject.instance().mapLayersByName("buildings_bands")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

Agrupamos por el campo `band` y sumamos las viviendas:

```python
by_category = processing.run("native:statisticsbycategories", {"INPUT": saved, "VALUES_FIELD_NAME": "numberOfDwellings", "CATEGORIES_FIELD_NAME": ["band"], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
[(f["band"], f["count"], int(f["sum"])) for f in by_category.getFeatures()]
```

```
[(1, 53, 151), (2, 175, 246), (3, 395, 569), (4, 950, 1344), (5, 2610, 5886)]
```

Los mismos edificios y viviendas en cada intervalo que imprimió el script.

**La tabla, desde el propio archivo.** Leemos la tabla por parroquias tal como la leerá cualquiera que la reciba. El módulo `csv` hay que importarlo en la consola:

```python
import csv
```

```python
table_file = Path(QgsProject.instance().homePath()) / "output" / "table_by_parish.csv"
```

`csv.DictReader` lee las filas del archivo como diccionarios, con las claves tomadas de los nombres de la primera fila. Una sola celda de la consola, de dos líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
with open(table_file, encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
```

```python
len(rows), rows[0]
```

```
(125, {'parish_code': '330100', 'parish': 'CABEZÓN', 'band': '1', 'band_label': 'under or beside the conductors', 'buildings': '', 'dwellings': '', 'hidden': 'yes'})
```

125 filas. La primera es Cabezón, intervalo 1, suprimida. Del archivo, todos los valores llegan como texto: `'1'`, no `1`.

¿Cuántas filas están suprimidas?

```python
len([r for r in rows if r["hidden"] == "yes"])
```

```
55
```

Como en la consola. ¿Qué parroquias se muestran en el intervalo 1, justo al lado de las líneas?

```python
[r["parish"] for r in rows if r["band"] == "1" and r["hidden"] == "no"]
```

```
['CAMPUMANES', 'POLA, LA']
```

Solo dos, Campumanes y La Pola. En las demás parroquias, justo al lado de las líneas hay menos de cinco edificios residenciales o ninguno.

Las filas de La Pola:

```python
[(r["band"], r["buildings"], r["dwellings"]) for r in rows if r["parish"] == "POLA, LA"]
```

```
[('1', '20', '117'), ('2', '27', '48'), ('3', '52', '215'), ('4', '136', '462'), ('5', '731', '3708')]
```

Y Cabezón:

```python
[(r["band"], r["buildings"], r["dwellings"], r["hidden"]) for r in rows if r["parish"] == "CABEZÓN"]
```

```
[('1', '', '', 'yes'), ('2', '', '', 'yes'), ('3', '9', '9', 'no'), ('4', '27', '26', 'no'), ('5', '', '', 'yes')]
```

Tres celdas de Cabezón están vacías. Con el total de la parroquia, 57 viviendas, la resta da ahora solo la suma de las tres celdas suprimidas, no cada una de ellas. En el intervalo 4 hay menos viviendas que edificios: una parte de los edificios residenciales del catastro no tiene viviendas.

**Las sumas de las parroquias, frente a la capa de parroquias.** Para cada parroquia sumamos las viviendas de sus cinco celdas y las comparamos con el total `sum` de la capa de parroquias; en la lista entrarán las parroquias en las que no coincidan:

```python
[f["topo_ofi"] for f in parishes.getFeatures() if f["sum"] != sum(cells.get((f["code"], band), [0, 0])[1] for band in [1, 2, 3, 4, 5])]
```

```
[]
```

La lista está vacía: en las 24 parroquias, las celdas suman exactamente el total. Es la comprobación «Sumas» de las reglas de comprobación de la herramienta, solo que con las celdas de la tabla.

**A simple vista.** Abrimos la tabla por parroquias en VS Code: **File → Open…**, el archivo `output/table_by_parish.csv` de la carpeta de trabajo. Es texto normal. La primera fila son los nombres de las columnas; después vienen 125 filas, y en las suprimidas no hay nada entre las comas:

```
parish_code,parish,band,band_label,buildings,dwellings,hidden
330100,CABEZÓN,1,under or beside the conductors,,,yes
330100,CABEZÓN,2,very close,,,yes
330100,CABEZÓN,3,close,9,9,no
```

## Anotamos la regla en el pliego de condiciones

El segundo paso de la regla es algo nuevo en la herramienta, y hay que anotarlo en el pliego: el pliego es la única descripción de lo que hace la herramienta. Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/SPEC.md`, apartado `7. Privacy`. Después del texto que hay allí, añadimos:

```markdown
If a table is published together with its totals, more cells are hidden: while a row or a column has exactly one hidden cell, the shown cell with the fewest buildings in it is hidden too, so that no hidden number can be found by subtraction.
```

Arriba del archivo subimos el número de versión y ponemos la fecha.

La regla afecta también al estudio: en su plan está escrito que no se publica ningún valor de una celda o de una parte del municipio que corresponda a menos de cinco edificios [2]. Eso sigue en vigor, y el segundo paso solo hace la regla más estricta. Precisiones así se anotan en el diario de registro del estudio, el archivo `docs/OSF-LOG.md` del repositorio de LineReach [7], con la fecha del día en que se hacen. Ese diario lo llevamos nosotros, para el LineReach study registrado; quien repita el trabajo con sus datos sin un estudio registrado no necesita llevarlo. Nuestra anotación:

```markdown
- 20 December 2026. NOTE (privacy, section 15). Tables by sub-area are published together with their totals, so besides the cells with fewer than 5 residential buildings, more cells are hidden: while a row or a column has exactly one hidden cell, the shown cell with the fewest buildings in it is hidden too, so that no hidden number can be found by subtraction. The registered rule holds; this makes it stricter. To be stated in the update of the registration.
```

Anotamos el cambio del pliego en el historial. En el terminal de VS Code:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/SPEC.md
```

```bash
git commit -m "Specification: hidden cells cannot be found by subtraction"
```

```bash
git push
```

## Dato curioso

Los servicios de estadística suprimen las cifras pequeñas de las tablas con el mismo esquema, en dos pasos, y los pasos se llaman como los nuestros. Suprimir las celdas peligrosas es la supresión primaria (primary suppression). Suprimir celdas adicionales, para que las peligrosas no se puedan calcular con los totales, es la supresión secundaria (secondary suppression). Los servicios estadísticos europeos han reunido estos métodos en un manual común [5]. Allí se explica para qué sirve el segundo paso: se suprimen celdas adicionales para que las peligrosas no se puedan obtener restando de los totales publicados. Nuestros totales de parroquias e intervalos son abiertos, así que nos hace falta.

Nuestro segundo paso es la variante más sencilla: mira cada fila y cada columna por separado. Por eso promete justo eso y nada más: una cifra suprimida no se puede obtener restando del total de una sola fila o de una sola columna. Lo comprueba el propio script: ni en una fila ni en una columna queda una única celda suprimida. Frente a un cálculo con varios totales a la vez, sumando y restando totales de filas y de columnas, esta regla no da garantía. Tampoco cubre un caso sencillo: si la resta da cero como suma de las celdas suprimidas de una fila, está claro que todas están vacías. Y otro más: restar del total de una fila da siempre la suma de sus celdas suprimidas, y esa suma puede ser a su vez menor que cinco edificios. En la tabla de Lena ocurre en ocho de las 24 parroquias. Entonces se puede conocer la suma de intervalos vecinos suprimidos, por ejemplo «a menos de 25 metros», aunque no cada celda por separado. Los servicios de estadística usan para esto programas, por ejemplo τ-ARGUS, que eligen las celdas adicionales teniendo en cuenta todos los totales de la tabla a la vez y procurando perder la menor información posible [5]. El mismo manual describe cómo se comprueba una tabla ya protegida: para cada celda suprimida se calcula, con todos los totales, entre qué límites está su valor. Esa comprobación completa no está en nuestro script; una tabla que vaya a publicar un organismo o una empresa conviene pasarla por un programa así.

## Secretos del programador

**La tupla, clave de una tabla.** Cuando un valor depende de dos cosas, la parroquia y el intervalo, una clave de dos partes es más sencilla que dos diccionarios anidados: `cells[("331600", 1)]` se lee igual que la celda en el cruce de una fila y una columna.

**«Mientras cambie», para reglas que se arrastran unas a otras.** Una nueva celda suprimida puede estropear la línea vecina. Las reglas así se comprueban por pasadas, hasta que una pasada no cambie nada. Lo importante es asegurarse de que el bucle termina: aquí, cada pasada suprime al menos una celda, y su número es finito.

**Lo vacío es más honrado que lo aproximado.** Una celda vacía con la marca `hidden` dice exactamente lo que hay: la cifra no se publica. Un «<5» en una columna a la que no se refiere el umbral diría algo falso.

**Las cifras públicas, en un solo sitio.** Todo lo que sale hacia fuera pasa por una sola función, `cells_to_hide`. Si la regla cambia, se cambia en un sitio, no en cada script.

## Términos nuevos

| Término | Qué significa |
|---|---|
| intervalo de distancia | una de las cinco franjas de distancia a la línea del archivo de intervalos; el límite inferior entra, el superior no |
| celda de la tabla | el cruce de una fila (parroquia) y una columna (intervalo): los edificios y las viviendas |
| tupla como clave de un diccionario | una clave de varios valores: `cells[("331600", 1)]` |
| supresión primaria | suprimir las celdas con menos edificios que el umbral |
| supresión secundaria | suprimir más celdas, para que las suprimidas no se puedan calcular con los totales abiertos |
| `while condición:` | repetir las líneas del bucle mientras la condición sea cierta |
| `cells_to_hide` | función del núcleo: qué celdas de la tabla no se publican |
| `csv.DictWriter(f, fieldnames=...)` | escribe diccionarios como filas de un archivo CSV |
| `writeheader()`, `writerows(lista)` | escribir la fila de los nombres de las columnas; escribir todas las filas |
| `native:statisticsbycategories` | herramienta de Processing: el número de objetos y la suma de un campo para cada valor de otro campo |

## Si algo falla

**`AttributeError: module 'linereach_core' has no attribute 'cells_to_hide'`**, al llamar a la función en la consola o al ejecutar el script de la tabla. El núcleo se importó antes de que escribiéramos la función, y la consola guarda la versión antigua. Guardamos el archivo del núcleo, ejecutamos `importlib.reload(core)` y volvemos a lanzar.

**`TypeError: '<' not supported between instances of 'NoneType' and 'str'`**, si intentamos ordenar las claves del diccionario de celdas, por ejemplo con `sorted(cells)`. La fila «fuera de toda parroquia» tiene el código `None`, y las parroquias tienen un texto como código, y Python no sabe comparar `None` con un texto. Por eso, en el script ordenamos las parejas «nombre, código» por el nombre, y la fila «fuera de toda parroquia» la añadimos al final aparte.

**`ValueError: the project has no layer buildings_distance: run the script that makes it first`**: en el proyecto no está la capa de distancias. Ejecutamos el script de distancias, guardamos el proyecto y volvemos a ejecutar el script de la tabla. Lo mismo para la capa de parroquias y el script de parroquias.

## Sus datos

El script de la tabla funciona para cualquier municipio que tenga la capa de distancias y una capa de partes del municipio llamada `parishes`, con los campos `code` y `topo_ofi`. Con sus datos, merece la pena mirar tres cosas.

**Cuántas celdas se suprimen.** Si se suprime la mayor parte de la tabla, las partes del municipio son demasiado pequeñas para cinco intervalos. Entonces es mejor dar la tabla por esas partes con menos intervalos y dejar los detalles finos a la capa de edificios, que usted ya tiene.

**Otro umbral.** El umbral está al principio del script, `min_buildings`. Si en su organización la regla es más estricta, por ejemplo diez edificios, cambia una línea. Cómo afectaría a Lena se le puede preguntar a la función del núcleo directamente en la consola, pasándole el umbral como último argumento:

```python
len(core.cells_to_hide(cells, codes, [1, 2, 3, 4, 5], 10))
```

```
62
```

Con un umbral de 10 se suprimen 62 celdas de 125, siete más que con un umbral de 5.

**Otras partes del municipio.** En lugar de parroquias puede haber secciones censales o distritos. El script busca en el proyecto una capa llamada `parishes` y toma de ella dos campos: el código, `code`, y el nombre, `topo_ofi`. Si los nombres son otros, en el script cambian en cinco sitios: el nombre de la capa, en la lista de la comprobación de la entrada `["buildings_distance", "parishes"]` y en la línea `parishes = layers["parishes"]`; los nombres de los campos, en `JOIN_FIELDS`, en `feature["code"]` dentro del bucle de las celdas y en la línea `parish_rows`.

## Tres preguntas para pensar

1. ¿Por qué no basta con suprimir las celdas con menos de cinco edificios?

:::{dropdown} Respuesta
Porque los totales de las parroquias y de los intervalos son abiertos. Si en una fila o una columna hay exactamente una celda suprimida, su cifra se obtiene restando del total las celdas mostradas. En Cabezón pasaba así: el total de la parroquia menos las cuatro celdas mostradas daba la cifra suprimida. Por eso suprimimos otra celda, y la resta solo da la suma de las dos suprimidas.
:::

2. ¿Para qué suprimir también las celdas vacías, con cero edificios?

:::{dropdown} Respuesta
La regla del pliego dice «menos de cinco», y cero es menos de cinco. Y en el fondo: si los ceros se muestran, cada celda suprimida querrá decir «de una a cuatro casas». Si se suprimen también las celdas vacías, por una celda suprimida no se puede saber si allí hay casas siquiera.
:::

3. ¿Por qué en una celda suprimida escribimos un valor vacío y la marca `hidden`, y no «<5»?

:::{dropdown} Respuesta
El umbral se refiere al número de edificios, y en la celda hay dos cifras. En una celda suprimida puede haber tres edificios y muchas viviendas, por ejemplo un edificio de pisos. Un «<5» en la columna de viviendas sería falso. Un valor vacío con la marca dice exactamente lo que hay: la cifra no se publica.
:::

## Tres ejercicios

1. Cuente con el diccionario de celdas cuántas viviendas de toda Lena hay a menos de 25 metros de una línea, es decir, en los intervalos 1 y 2.

:::{dropdown} Respuesta
```python
sum(row[1] for (code, band), row in cells.items() if band <= 2)
```

```
397
```

La clave de cada celda se reparte en código e intervalo, y se toman las celdas con intervalo no mayor que 2. 397 viviendas: las mismas 151 + 246 que imprimió el script. Qué proporción son de todas las viviendas de Lena, en porcentaje:

```python
round(sum(row[1] for (code, band), row in cells.items() if band <= 2) / sum(row[1] for row in cells.values()) * 100, 1)
```

```
4.8
```

El 4,8 % de las viviendas de Lena está a menos de 25 metros del eje de una línea. Es una cifra exploratoria.
:::

2. ¿Cuántos edificios residenciales del intervalo 1 han recibido la línea más cercana del mapa de OpenStreetMap, y cuántos del mapa BTN? Use la capa de intervalos `saved`.

:::{dropdown} Respuesta
```python
len([f for f in saved.getFeatures() if f["band"] == 1 and f["line_source"] == "OSM"]), len([f for f in saved.getFeatures() if f["band"] == 1 and f["line_source"] == "BTN"])
```

```
(28, 25)
```

28 y 25, en total 53. En las casas más cercanas a las líneas, la línea más cercana la dan casi a partes iguales los dos mapas. Sin el mapa de OpenStreetMap, esas 28 casas habrían recibido la distancia a la línea BTN más cercana, que en su caso es mayor.
:::

3. El núcleo está importado. ¿A qué clase de tensión de la BTN pertenece una línea de OpenStreetMap con la etiqueta `voltage` = `"132000"`?

:::{dropdown} Respuesta
```python
core.voltage_class(core.parse_voltage("132000"))
```

```
'02'
```

`parse_voltage` convierte los voltios en kilovoltios, 132 kV, y `voltage_class` los asigna a la clase `02`, de 100 a 150 kV.
:::

## Notas y fuentes

1. LineReach, pliego de condiciones `docs/SPEC.md`: apartado 4 (intervalos de distancia, regla de los límites), apartado 5 (resultados 1 y 3), apartado 7 (las cifras pequeñas no se publican). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», apartado 15: «no value is shown for a cell or sub-area with fewer than 5 buildings». <https://doi.org/10.17605/OSF.IO/2CF6X>
3. QGIS User Guide 4.4, Processing algorithms: Vector general, Join attributes by location. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html#join-attributes-by-location> ; Vector analysis, Statistics by categories. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoranalysis.html#statistics-by-categories> (consultado el 20.12.2026).
4. Python Software Foundation, The Python Language Reference, «The while statement». <https://docs.python.org/3/reference/compound_stmts.html#the-while-statement> ; The Python Tutorial, «Tuples and Sequences». <https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences> ; «csv — CSV File Reading and Writing», `csv.DictWriter`. <https://docs.python.org/3/library/csv.html#csv.DictWriter> (consultado el 20.12.2026).
5. A. Hundepool, J. Domingo-Ferrer, L. Franconi, S. Giessing, R. Lenz, J. Naylor, E. Schulte Nordholt, G. Seri, P.-P. de Wolf, R. Tent, A. Młodak, J. Gussenbauer, K. Wilak, *Handbook on Statistical Disclosure Control*, segunda edición, 2026 (en la portada: «2026, June»). Capítulo 5 «Frequency tables», apartado 5.3 «Methods»: supresión primaria y secundaria, en breve. <https://sdctools.github.io/HandbookSDC/05-frequency-tables.html> ; capítulo 4 «Magnitude tabular data», apartados 4.2.2 «Secondary tabular data protection methods» y 4.3 «The τ-ARGUS Implementation of Cell Suppression»: la supresión secundaria en detalle, los límites entre los que se puede calcular una celda suprimida y el programa τ-ARGUS. <https://sdctools.github.io/HandbookSDC/04-magnitude-tabular-data.html> (consultado el 27.12.2026).
6. Las respuestas del código las obtuvimos el 20.12.2026 en QGIS 4.4.0 (macOS) con la capa de distancias (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026) y la capa de parroquias (servicio de IDEAS, consulta del 19.12.2026).
7. LineReach, diario de registro del estudio `docs/OSF-LOG.md`, anotación «20 December 2026. NOTE (privacy, section 15)». <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
