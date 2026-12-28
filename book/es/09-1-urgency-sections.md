---
title: "La urgencia: la clase de cada casa y los tramos de línea"
---

## Dónde lo dejamos

Cada edificio residencial de Lena tiene su distancia a la línea más cercana, su intervalo de distancia y su número de viviendas. El tiempo de llegada desde el parque de bomberos más cercano lo tienen 4174 edificios de 4183. Nueve edificios de La Pola se quedaron sin tiempo: el trozo de calle más cercano a ellos solo se une a la red por calles peatonales, y la clase `pedestrian` no está en el archivo de velocidades. La comprobación del tiempo con un servicio de rutas independiente está hecha y no ha fallado.

Quedan dos pasos para responder a la pregunta de la herramienta entera. El primero: unir la distancia y el tiempo en un solo número, la **clase de urgencia**. El segundo: agrupar las casas por **tramos de línea**, porque la distribuidora no necesita una lista de casas, sino una lista de lugares de la línea.

Empezamos por las nueve casas sin tiempo.

Los archivos de la lección. Hay cinco nombres nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/config/urgency_matrix.csv` | **archivo de urgencia** | archivo de ajustes nuevo: intervalo de distancia × intervalo de tiempo → clase de urgencia |
| `linereach_lena/scripts/09_01_urgency.py` | **script de urgencia** | script nuevo: la clase de cada edificio y los tramos de línea |
| capa `buildings_urgency` en `output/buildings.gpkg` | **capa de urgencia de los edificios** | los edificios residenciales de Lena con su clase de urgencia y el número de su tramo |
| `output/sections.gpkg` | **archivo de tramos** | archivo de resultado nuevo |
| capa `line_sections` del archivo de tramos | **capa de tramos** | las líneas de la BTN y de OpenStreetMap cortadas en tramos, cada uno con sus casas |

Hoy modificamos ocho archivos. Cada cambio de la lección está escrito de la misma forma: para qué, dónde, cómo estaba antes y cómo queda después.

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| archivo de velocidades `linereach/config/road_speeds.csv` | una línea nueva al final | pieza 1 |
| script de tiempos de los edificios `linereach_lena/scripts/08_03_building_times.py` | una línea sustituida y dos añadidas | pieza 2 |
| supuestos `linereach/docs/ASSUMPTIONS.md` | un sitio en el apartado A6, otro en el A7 y la línea de la versión | pieza 2 |
| pliego de condiciones `linereach/docs/SPEC.md` | una fila de tabla, la línea de la versión y una frase del apartado 7 | pieza 3 y apartado «Qué mostramos y qué no» |
| núcleo `linereach/linereach_core.py` | dos líneas nuevas de comentario y dos funciones nuevas | pieza 4 |
| pruebas `linereach/tests/test_core.py` | tres sitios | pieza 4 |
| registro de cambios `linereach/CHANGELOG.md` | una entrada nueva arriba | apartado «Versión 0.3» |
| descripción de la herramienta `linereach/README.md` | una frase del apartado `Status` | apartado «Versión 0.3» |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. Según el plan de versiones, la versión 0.3 son el tiempo de llegada, la clase de urgencia y los tramos de línea [1]. El tiempo de llegada ya está. Después de la lección de hoy, la versión 0.3 está lista: el primer resultado de la herramienta queda completo (cada edificio tiene su distancia, su intervalo, sus viviendas, su tiempo y su clase) y aparece el segundo resultado, los tramos de línea.

Cada resultado tiene su destinatario. Los edificios con su clase los necesitan el servicio de bomberos y el 112: qué casas cercanas a las líneas están lejos de la ayuda. Los tramos de línea los necesita la distribuidora: qué lugares revisar y despejar primero [1].

Para LineReach study, las clases de urgencia son un resultado exploratorio: en el plan registrado figuran entre los análisis exploratorios para Lena y Cabrales [2]. En el mismo plan está escrito que el estudio no elabora una clasificación de los elementos de la red por su vulnerabilidad [2]. Por eso hoy volvemos a separar lo que se queda en manos de quien usa la herramienta y lo que se puede imprimir y publicar.

## Preparación

Hoy modificamos el núcleo. El Python de QGIS recuerda el módulo que ha cargado una vez y no lo vuelve a leer por sí solo. Por eso el orden es este: primero, el trabajo que necesita el núcleo antiguo (las dos primeras piezas); después, el cambio del núcleo; y luego, reiniciar QGIS.

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python.

```python
project = QgsProject.instance()
```

Hacen falta tres capas: la capa de tiempos de los edificios, `buildings_time_20km`, y las líneas de los dos mapas, `lines_btn` y `lines_osm`:

```python
[name for name in ["buildings_time_20km", "lines_btn", "lines_osm"] if not project.mapLayersByName(name)]
```

```
[]
```

Lista vacía: están todas. Si falta alguna capa, la añadimos desde el archivo donde la guardó su script:

```python
for name, file_name in [("buildings_time_20km", "buildings.gpkg"), ("lines_btn", "lines.gpkg"), ("lines_osm", "lines.gpkg")]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/{file_name}|layername={name}", name, "ogr"))

```

Después de la última línea del bucle pulsamos **Enter** otra vez, en la línea vacía.

## Qué queremos saber

Qué clase de urgencia tiene cada edificio residencial de Lena; en qué tramos se dividen las líneas y cuántas casas y viviendas hay junto a cada tramo; y qué parte de todo esto se puede mostrar hacia fuera.

La idea de la lección:

```
road_speeds.csv + pedestrian          buildings_time_20km: band, minutes
        |                                      |
        |  rerun the building times            |  urgency_matrix.csv:  band x minutes -> class 1..5
        v                                      v
every building has a time            buildings_urgency: class of every building
                                               |
lines_btn, lines_osm                           |  buildings closer than 100 m
        |                                      |
        |  cut into sections of 500 m          |  each joined to its nearest section
        v                                      v
        line_sections: buildings, dwellings, longest time, most urgent class
```

El esquema se lee de arriba abajo, en dos columnas. Arriba a la izquierda, el primer paso: añadimos al archivo de velocidades la clase de las calles peatonales y recalculamos el tiempo, para que lo tenga cada edificio. A la derecha, la línea principal de la lección: a partir del intervalo de distancia y de los minutos, el archivo de urgencia da una clase de 1 a 5, que queda anotada para cada edificio en la capa de urgencia de los edificios. Abajo a la izquierda, las líneas de los dos mapas, cortadas en tramos de 500 m. Abajo, las columnas se juntan: cada edificio a menos de 100 m de una línea se une a su tramo más cercano, y el tramo recibe el número de edificios, el número de viviendas, el tiempo más largo y la clase más urgente.

Paso a paso:

1. **Las calles peatonales.** La decisión, la anotación, el recálculo… y un resultado inesperado.
2. **La casa, al nodo al que se llega.** Corregimos la regla, no el síntoma.
3. **La matriz de urgencia.** Una tabla de decisión en un archivo de ajustes.
4. **La regla en el núcleo, y las pruebas.** Dos funciones y dos pruebas.
5. **La clase de una casa.** A mano, en la consola.
6. **Los tramos de línea.** El corte, una casa, el contador de un tramo y los campos del tramo, a mano.
7. **El script de urgencia.** Todo junto, en siete partes.

La habilidad nueva de la lección es la tabla de decisión: una regla que no se deduce con una fórmula, sino que se escribe como una tabla en un archivo de ajustes, la lee el núcleo y la comprueban las pruebas. Todo lo demás está montado con lo que ya sabemos hacer.

La comprobación de la lección: todos los 4183 edificios tienen tiempo; cada edificio tiene clase; el tramo más cercano a cada casa es su línea más cercana, metro a metro; y las viviendas de todos los tramos suman las viviendas de las casas a menos de 100 m.

## Datos de partida

No hay datos nuevos: trabajamos con lo que ya está descargado y calculado.

| Capa o archivo | Dónde | Qué contiene |
|---|---|---|
| `buildings_time_20km` | `output/buildings.gpkg` | 4183 edificios residenciales: `band`, `numberOfDwellings`, `distance_m`, `line_source`, `minutes_day`, `minutes_night`; EPSG:25830; del catastro [3] |
| `lines_btn` | `output/lines.gpkg` | 57 líneas de la BTN en la zona de 1 km, EPSG:25830 [4] |
| `lines_osm` | `output/lines.gpkg` | 132 líneas de OpenStreetMap en la zona de 1 km, EPSG:25830 [5] |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | la descarga de OpenStreetMap: las carreteras [5] |
| `road_speeds.csv`, `distance_bands.csv` | `linereach/config` | las velocidades por clase de carretera; los intervalos de distancia |

## Pieza 1. Las calles peatonales

**La decisión.** Los nueve edificios de La Pola están junto a la zona peatonal. En OpenStreetMap esas calles están marcadas como `highway=pedestrian` [6]. En nuestro archivo de velocidades no está esta clase, así que las calles peatonales tampoco están en el grafo. Un camión de bomberos, en una emergencia, puede entrar en una calle peatonal; por ella irá despacio. Añadimos la clase con una velocidad de 10 km/h: es la velocidad de quien conduce con cuidado entre la gente, la mitad que en la zona residencial `living_street` del mismo archivo. No tenemos ningún artículo de la ley del que sacar esta cifra. Por eso en la columna de la fuente escribimos con honestidad `none: our choice`, como en las clases `living_street` y `service`.

**Cambio: el archivo de velocidades.** Abrimos en VS Code el archivo `linereach/config/road_speeds.csv`.

*Para qué.* En el grafo de carreteras solo entran las carreteras de las clases que tienen velocidad en este archivo. Para que las calles peatonales entren en el grafo, hace falta la línea de su clase.

*Dónde.* Al final del todo del archivo. La última línea es ahora la clase `service`. Ponemos el cursor al final de esa línea, pulsamos **Enter** y, en la línea nueva, escribimos la línea de la clase `pedestrian`. Las demás líneas no las tocamos.

Antes, el final del archivo:

```
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

Después:

```
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
pedestrian,10,pedestrian street,none: our choice
```

En la línea nueva hay cuatro valores separados por comas, como en todas las demás: la clase de carretera, la velocidad en km/h, qué tipo de vía es y la fuente de la cifra. Guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux). Ahora el archivo tiene 17 clases.

**Guardamos cómo estaba.** Para ver qué cambia la línea nueva, guardamos los tiempos anteriores en un diccionario: número del edificio → minutos de día.

```python
before = {f["localId"]: f["minutes_day"] for f in project.mapLayersByName("buildings_time_20km")[0].getFeatures()}
```

```python
len(before), sum(1 for minutes in before.values() if minutes is None)
```

```
(4183, 9)
```

4183 edificios, y nueve sin tiempo: `None`.

**El recálculo.** Abrimos en el editor de la consola el script de tiempos de los edificios, `scripts/08_03_building_times.py`, y lo ejecutamos (**Run Script**). El script lee por sí solo el archivo de velocidades, así que la línea nueva ya cuenta.

```
zone 20 km: 22898 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 296565 nodes, 584214 edges
buildings_time_20km: 4183 buildings, 4176 with a travel time, 7 that no road from a station reaches
by day: median 12.1 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 10.9 m
  not reached: parish POLA, LA, band 5, 8 dwellings, 24 m from its node
  not reached: parish POLA, LA, band 5, 9 dwellings, 24 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 12 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 6 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 6 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 5 m from its node
  not reached: parish POLA, LA, band 5, 1 dwellings, 8 m from its node
saved: buildings.gpkg, layer buildings_time_20km
the project already has the layer buildings_time_20km: nothing to add
```

Ahora hay 22 898 tramos de carretera, 701 más que antes: las calles peatonales han entrado en el cálculo. Pero las casas sin carretera no son cero, sino siete. ¿Son las mismas casas u otras? El script ha dejado en la consola la capa `buildings_time` con los tiempos nuevos:

```python
after = {f["localId"]: f["minutes_day"] for f in buildings_time.getFeatures()}
```

```python
sum(1 for local_id in after if after[local_id] is None and before[local_id] is None)
```

```
0
```

Ningún edificio se ha quedado sin tiempo antes y ahora. O sea, los nueve de antes han recibido su tiempo:

```python
sorted(round(after[local_id], 1) for local_id in before if before[local_id] is None)
```

```
[8.1, 8.2, 8.3, 8.3, 8.3, 8.3, 8.3, 8.3, 8.3]
```

Unos ocho minutos. Y los siete edificios sin tiempo son nuevos. Antes sí tenían tiempo, también de unos ocho minutos:

```python
sorted(round(before[local_id], 1) for local_id in after if after[local_id] is None)
```

```
[7.9, 7.9, 7.9, 7.9, 7.9, 7.9, 8.2]
```

Hemos arreglado nueve casas y hemos estropeado siete. Miramos a qué carreteras están enganchadas esas siete. El script ha dejado en la consola la lista `not_reached` y la capa de carreteras de la zona, `roads`:

```python
{road["highway"] for f in not_reached for road in roads.getFeatures() if road.geometry().distance(QgsGeometry.fromPointXY(QgsPointXY(f["road_x"], f["road_y"]))) < 0.5}
```

```
{'pedestrian'}
```

El conjunto de las clases de carretera que pasan por los nodos de esos siete edificios: solo `pedestrian`. Con las calles peatonales han llegado al grafo sus nodos. Para siete edificios, el nodo más cercano pasa a estar en una calle peatonal a la que no se llega desde los parques: ese trozo se une al resto de la red por sendas y escaleras, que no están en el grafo ni deben estar.

**Qué significa esto.** La causa no estaba en la clase de carretera. Añadamos la clase que añadamos, en los datos siempre habrá algún trozo separado de la red. El punto débil es la propia regla: «el edificio se une al nodo más cercano del grafo». No pregunta si a ese nodo se puede llegar.

**En pocas palabras:** la clase `pedestrian` se ha añadido como elección nuestra; nueve casas han recibido su tiempo, pero otras siete lo han perdido: su nodo más cercano ha pasado a ser un trozo suelto de calle peatonal.

## Pieza 2. La casa, al nodo al que se llega

Corregimos la regla. El edificio se une al nodo más cercano **al que se llega desde un parque**. Los nodos a los que no hay camino no sirven para enganchar edificios: con ellos no se puede calcular el tiempo.

**Cambio: el script de tiempos de los edificios.** El script `scripts/08_03_building_times.py` está abierto en el editor de la consola.

*Para qué.* El script reúne los nodos del grafo en una capa de puntos y luego busca, para cada edificio, el punto más cercano. Ahora a esa capa van todos los nodos, uno tras otro. Hace falta que vayan solo aquellos a los que se llega desde un parque.

*Dónde.* En el script hay una sola línea que empieza con las palabras `# Calculate: every building joined`. Cambiamos esa línea y el bucle `for` que está dos líneas más abajo. En el script no tocamos nada más.

Antes:

```python
# Calculate: every building joined to the nearest node of the graph in a straight line
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    feature = QgsFeature(nodes.fields())
```

Después:

```python
# Calculate: every building joined in a straight line to the nearest node that a station reaches
nodes = QgsVectorLayer(f"Point?crs={target_crs}&field=node:integer", "nodes", "memory")
node_features = []
for node in range(graph.vertexCount()):
    if nearest_station(node, names)[0] is None:
        continue                         # no road from a station leads to this node: buildings are not joined to it
    feature = QgsFeature(nodes.fields())
```

Hay dos cambios.

1. La primera línea, el comentario. El final de la línea, `to the nearest node of the graph in a straight line`, se ha sustituido por `in a straight line to the nearest node that a station reaches`. El comentario tiene que decir lo mismo que hace el código de debajo.
2. Justo debajo de la línea `for node in range(graph.vertexCount()):` se han insertado dos líneas nuevas. La primera empieza con cuatro espacios: está dentro del bucle. La segunda, con ocho: está dentro de la condición. La línea `feature = QgsFeature(nodes.fields())` y todo lo que hay debajo se quedan como estaban.

Qué hacen las líneas nuevas:

| Línea | Qué hace |
|---|---|
| `nearest_station(node, names)` | una función de este mismo script: los minutos desde el más cercano de los parques `names` hasta el nodo y el nombre del parque; `(None, None)` si no hay camino |
| `[0]` | el primero de los dos valores: los minutos |
| `is None` | no hay camino |
| `continue` | pasar al nodo siguiente sin ejecutar el resto del cuerpo del bucle: para este nodo no se crea punto |

A la capa `nodes` y al índice espacial solo entran ahora los nodos a los que llega de día al menos un parque. Guardamos y ejecutamos (**Run Script**):

```
zone 20 km: 22898 road segments; stations by day ['Mieres', 'Proaza', 'San Martín del Rey Aurelio'], by night ['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
graph: 296565 nodes, 584214 edges
buildings_time_20km: 4183 buildings, 4183 with a travel time, 0 that no road from a station reaches
by day: median 12.0 min, longest 27.6 min; stations ['Mieres']
buildings whose night time differs from the day time: 0
distance from the building to its node: median 10.9 m
saved: buildings.gpkg, layer buildings_time_20km
the project already has the layer buildings_time_20km: nothing to add
```

Todos los 4183 edificios tienen tiempo. Comparamos con lo que había antes de los cambios.

```python
after = {f["localId"]: f["minutes_day"] for f in buildings_time.getFeatures()}
```

```python
sum(1 for minutes in after.values() if minutes is None)
```

```
0
```

```python
sum(1 for local_id in before if before[local_id] is not None and abs(before[local_id] - after[local_id]) > 0.005)
```

```
66
```

De los 4174 edificios que ya tenían tiempo, ha cambiado en 66. ¿Cuánto?

```python
sorted(round(after[local_id] - before[local_id], 2) for local_id in before if before[local_id] is not None and abs(before[local_id] - after[local_id]) > 0.005)
```

```
[-0.35, -0.35, -0.35, -0.35, -0.35, -0.11, -0.06, 0.03, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.05, 0.05, 0.05, 0.05, 0.05, 0.06, 0.06, 0.06, 0.07, 0.08, 0.09, 0.09, 0.09, 0.09, 0.11, 0.11, 0.12, 0.12, 0.12, 0.12, 0.12, 0.13, 0.14, 0.14, 0.15, 0.16, 0.16, 0.17, 0.17, 0.18, 0.18, 0.18, 0.19, 0.2, 0.21, 0.22, 0.23, 0.26, 0.29, 0.3, 0.31, 0.31, 0.32, 0.32, 0.35, 0.35, 0.35, 0.35, 0.35, 0.36, 0.41]
```

De −0,35 a +0,41 minutos: menos de medio minuto en los dos sentidos. Los cambios solo pueden venir de las calles peatonales: en el cálculo no hay nada más nuevo. Donde el tiempo ha bajado, el camino se ha acortado por una calle peatonal. Donde ha subido, el nodo más cercano al edificio ha pasado a ser un nodo nuevo de una calle peatonal, y los últimos metros hasta él el camión los recorre a 10 km/h.

**Lo que ha quedado fuera de cuadro.** Antes, la propia regla mostraba las casas a las que no se puede llegar: iban en la lista «la carretera no llega». Ahora cada edificio está enganchado a un nodo alcanzable, aunque ese nodo esté lejos. Por eso miramos la distancia del edificio a su nodo, el campo `access_m`:

```python
access = sorted(f["access_m"] for f in buildings_time.getFeatures())
```

```python
round(access[-1]), sum(1 for metres in access if metres > 100)
```

```
(351, 21)
```

21 edificios están a más de 100 m de su nodo, y el más lejano, a 351 m. Son casas apartadas de las carreteras: los últimos cientos de metros hasta ellas son una senda o un patio, y ese trayecto no entra en nuestro tiempo. El tiempo sigue siendo un límite inferior, y para estas casas es donde más bajo queda. Hay que decirlo cuando mostremos el resultado.

**Cambios: los supuestos.** La regla de enganche ha cambiado, y en el archivo de velocidades ha aparecido otra clase sin límite en la ley. Las dos cosas son supuestos del cálculo, y su sitio es el archivo de supuestos. Abrimos en VS Code `linereach/docs/ASSUMPTIONS.md`. Hay tres cambios.

**El primero: el apartado A6.**

*Para qué.* El apartado dice que el edificio se une al nodo más cercano del grafo. Ahora se une al nodo más cercano al que llega un parque. De paso anotamos lo que acabamos de medir: la mediana de la distancia al nodo y el número de casas a más de 100 m de él.

*Dónde.* El apartado `## A6. Travel time is a lower bound`, primer párrafo, primera frase. Solo cambia su final: desde las palabras `the building joined` hasta el punto.

Antes:

```
the building joined in a straight line to the nearest node of the road graph (a road end or bend; in Lena the median distance is 11.0 m).
```

Después:

```
the building joined in a straight line to the nearest node of the road graph that a station reaches (a road end or bend; in Lena the median distance is 10.9 m, and 21 of 4,183 buildings lie more than 100 m from their node).
```

Hay tres cambios: después de las palabras `road graph` se ha añadido `that a station reaches`; la cifra `11.0` se ha sustituido por `10.9`; y antes del paréntesis de cierre se ha añadido `, and 21 of 4,183 buildings lie more than 100 m from their node`. Las demás frases del párrafo no las tocamos. El párrafo entero, después del cambio:

```
Free roads, one speed per road class, no call handling or turnout time, the building joined in a straight line to the nearest node of the road graph that a station reaches (a road end or bend; in Lena the median distance is 10.9 m, and 21 of 4,183 buildings lie more than 100 m from their node). In a storm the real time is longer and some roads are closed. Only fire stations of the service responsible for the municipality are used; in Asturias these are the stations of SEPA and the municipal services of Oviedo and Gijón. Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened. Buildings that no road reaches are listed one by one, not dropped.
```

Las cifras entre paréntesis son de nuestra ejecución. Con sus datos, se escriben las suyas: la mediana la imprime el script de tiempos de los edificios en la línea `distance from the building to its node`, y el número de casas a más de 100 m lo acabamos de calcular en la consola.

**El segundo: el apartado A7.**

*Para qué.* El apartado nombra las clases de carretera que no tienen un límite propio en la ley. Eran dos, y ahora son tres.

*Dónde.* El apartado `## A7. Road speeds are a setting`, primer párrafo, última frase.

Antes:

```
Two classes have no legal limit of their own (`living_street`, `service`); their values are our choice and the file says so.
```

Después:

```
Three classes have no legal limit of their own (`living_street`, `service`, `pedestrian`); their values are our choice and the file says so.
```

Hay dos cambios: la palabra `Two` se ha sustituido por `Three`; y entre paréntesis, después de `service`, se ha añadido `, pedestrian` entre comillas invertidas, como las otras dos clases.

**El tercero: la línea de la versión.**

*Para qué.* Por el número de versión y la fecha se ve que el documento ha cambiado y cuándo.

*Dónde.* La línea de debajo del título del archivo; empieza por la palabra `Version`. La última cifra del número sube una unidad, y la fecha es la de hoy, en la forma año-mes-día. El texto que va después de la fecha no lo tocamos.

Antes, el comienzo de la línea, en nuestro caso:

```
Version 0.7, 2026-12-26.
```

Después:

```
Version 0.8, 2026-12-27.
```

Guardamos el archivo.

**En pocas palabras:** el edificio se une al nodo más cercano al que llega un parque; todos los 4183 edificios tienen tiempo; en 66 ha cambiado menos de medio minuto; y 21 edificios están a más de 100 m de su nodo.

## Pieza 3. La matriz de urgencia

**Para qué un solo número.** Cada edificio tiene dos respuestas: a qué distancia está la línea y lo lejos que está la ayuda. Quien decide adónde ir primero a revisar necesita un orden. Una casa a 8 metros de la línea y a 25 minutos del parque va antes que una casa a 80 metros y a 6 minutos. ¿Pero cómo comparar una casa a 8 metros y a 6 minutos con otra a 40 metros y a 25 minutos? No hay ninguna fórmula que responda a eso, ni en la normativa ni en la ciencia. Es una decisión, y la toma quien responde del resultado.

Las decisiones así se escriben con una **tabla de decisión**: para cada combinación de condiciones, una respuesta ya dada. En el pliego de condiciones de la herramienta se llama matriz de urgencia: intervalo de distancia × intervalo de tiempo → clase de 1 (la primera) a 5 [1].

**Nuestra tabla.** Los intervalos de distancia ya los tenemos. El tiempo lo dividimos en cuatro intervalos: hasta 10 minutos, de 10 a 20, de 20 a 30, y de 30 en adelante.

| Intervalo de distancia | hasta 10 min | 10–20 min | 20–30 min | 30 min o más |
|---|---|---|---|---|
| 1: 0–10 m | 3 | 2 | 1 | 1 |
| 2: 10–25 m | 4 | 3 | 2 | 1 |
| 3: 25–50 m | 5 | 4 | 3 | 2 |
| 4: 50–100 m | 5 | 5 | 4 | 3 |
| 5: desde 100 m | 5 | 5 | 5 | 5 |

La lógica es sencilla. La esquina más urgente es cerca de la línea y lejos de la ayuda: clase 1. Cada paso en la dirección «más lejos de la línea» o «se llega antes» baja la urgencia una clase; el número de la clase no sale del intervalo de 1 a 5, por eso en las esquinas de la tabla los números se repiten. La última fila es especial: a una casa a más de 100 m de la línea la consideramos fuera del alcance de una avería en la línea, se tarde lo que se tarde en llegar; siempre es clase 5. Los 100 m también son elección nuestra: es el límite del último intervalo de distancia.

Las veinte cifras son **elección nuestra**. No es una medida ni una norma. Por eso, primero, la tabla está en un archivo de ajustes y no en el código: quien use la herramienta puede poner sus propios límites y sus propias clases sin tocar el programa. Segundo, está escrita antes del cálculo. Y tercero, la robustez de la respuesta frente a nuestras elecciones se comprueba aparte: en las reglas de comprobación de la herramienta está la comprobación «Robustness», un recálculo con otros límites de intervalo y otras velocidades; falla si de los veinte tramos más urgentes se quedan en la lista menos de diez [1].

**El archivo de urgencia.** En VS Code, en la carpeta `linereach`: clic derecho en la carpeta `config` → **New File…**, con el nombre `urgency_matrix.csv`. Escribimos:

```
band,from_min,to_min,urgency_class,source
1,0,10,3,our choice
1,10,20,2,our choice
1,20,30,1,our choice
1,30,,1,our choice
2,0,10,4,our choice
2,10,20,3,our choice
2,20,30,2,our choice
2,30,,1,our choice
3,0,10,5,our choice
3,10,20,4,our choice
3,20,30,3,our choice
3,30,,2,our choice
4,0,10,5,our choice
4,10,20,5,our choice
4,20,30,4,our choice
4,30,,3,our choice
5,0,,5,our choice
```

Guardamos. En el archivo está la misma tabla, solo que desplegada en columna: una línea es una casilla.

| Columna | Qué contiene |
|---|---|
| `band` | el número del intervalo de distancia, como en el archivo de intervalos |
| `from_min`, `to_min` | el intervalo de tiempo en minutos; el límite inferior pertenece al intervalo, y el superior, no, la misma regla que en los intervalos de distancia; un `to_min` vacío significa «y más» |
| `urgency_class` | la clase de urgencia, de 1 a 5 |
| `source` | de dónde sale el valor; en nuestro caso, siempre `our choice` |

El quinto intervalo de distancia tiene una sola línea: desde 0 minutos y sin límite superior, clase 5 con cualquier tiempo.

**Cambios: el pliego de condiciones.** La matriz de urgencia figura en el pliego de condiciones de la herramienta entre las entradas, y sobre ella sigue habiendo una promesa: «se definirá cuando exista el tiempo de llegada». El tiempo ya existe y la matriz está escrita: cambiamos la promesa por el hecho. Abrimos `linereach/docs/SPEC.md`. Hay dos cambios.

**El primero: la tabla de entradas.**

*Dónde.* El apartado `## 3. Inputs`, la última fila de la tabla, que empieza con las palabras `| Urgency matrix`. Solo cambia la tercera columna, de dónde sale la entrada.

Antes:

```
| Urgency matrix | `config/urgency_matrix.csv` | defined when travel times exist |
```

Después:

```
| Urgency matrix | `config/urgency_matrix.csv` | settings file; time bands and classes are our choice |
```

**El segundo: la línea de la versión.** La línea de debajo del título del archivo, como en los supuestos: el número sube una unidad, y la fecha es la de hoy.

Antes, el comienzo de la línea, en nuestro caso:

```
Version 0.3, 2026-12-23.
```

Después:

```
Version 0.4, 2026-12-27.
```

Guardamos el archivo.

**En pocas palabras:** la urgencia es una tabla de decisión en un archivo de ajustes: 17 líneas, y cada casilla es una elección nuestra, escrita antes del cálculo.

## Pieza 4. La regla en el núcleo, y las pruebas

La regla de la urgencia no necesita mapa: entran el número del intervalo y los minutos, y sale la clase. Así que su sitio es el núcleo, Python normal con pruebas. Hacen falta dos funciones: una lee el archivo de urgencia y lo comprueba; la otra, a partir del intervalo y de los minutos, responde con la clase.

Abrimos en VS Code el núcleo `linereach/linereach_core.py`. Hay dos cambios: el comentario de arriba y dos funciones nuevas.

**El primero: el comentario de encima del código.**

*Para qué.* Arriba del núcleo está escrito de dónde sale cada regla y cada cifra. La urgencia también tiene que tener su fuente: el archivo de ajustes y nuestra elección.

*Dónde.* El comentario son las líneas que empiezan por almohadilla `#` al principio del archivo, debajo de las líneas `import`. Termina con tres líneas sobre las velocidades; la última es `# (assumption A7). Road classes are OpenStreetMap 'highway' values.` Ponemos el cursor al final de esa línea, pulsamos **Enter** y escribimos dos líneas nuevas. Las líneas de las velocidades no las separamos: las nuevas van después de las tres.

Antes, el final del comentario:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

Después:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
```

Debajo del comentario, como antes, quedan dos líneas vacías y la línea `@dataclass`.

**El segundo: dos funciones nuevas.**

*Para qué.* `read_urgency` lee el archivo de urgencia y lo comprueba, y `urgency_class` responde con la clase a partir del intervalo y de los minutos.

*Dónde.* Entre las funciones `road_speed` y `band_for_distance`. Buscamos la línea que empieza por `def band_for_distance` (búsqueda: **Cmd+F** en macOS, **Ctrl+F** en Windows y Linux). Encima de ella hay dos líneas vacías, y más arriba, la última línea de la función `road_speed`. Ponemos el cursor al principio de la línea `def band_for_distance` y pegamos delante todo el bloque de abajo. No cambiamos ninguna de las líneas antiguas.

```python
def read_urgency(path: Path) -> dict[int, list[tuple[float, float | None, int]]]:
    """Urgency matrix from config/urgency_matrix.csv, checked before use.

    Distance band -> its travel-time bands in order, each as (from_min, to_min, urgency_class).
    A time band includes its lower boundary and excludes its upper one;
    to_min is None for the last time band of a distance band.
    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_min", "to_min", "urgency_class", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        urgency = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band = to_number(row["band"], where)
            from_min = to_number(row["from_min"], where)
            to_min = to_number(row["to_min"], where)
            value = to_number(row["urgency_class"], where)
            if band is None or from_min is None or value is None:
                raise ValueError(f"{where}: band, from_min and urgency_class must be filled")
            if value not in (1, 2, 3, 4, 5):
                raise ValueError(f"{where}: urgency_class must be a whole number from 1 to 5")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            times = urgency.setdefault(int(band), [])
            expected = times[-1][1] if times else 0
            if from_min != expected:
                raise ValueError(f"{where}: the time band starts at {from_min} min, expected {expected}")
            if to_min is not None and to_min <= from_min:
                raise ValueError(f"{where}: to_min must be greater than from_min")
            times.append((from_min, to_min, int(value)))
    if not urgency:
        raise ValueError(f"{path.name}: no rows")
    for band, times in urgency.items():
        if times[-1][1] is not None:
            raise ValueError(f"{path.name}, band {band}: the last time band must have no upper boundary")
    return urgency


def urgency_class(band: int | None, minutes: float | None,
                  urgency: dict[int, list[tuple[float, float | None, int]]]) -> int | None:
    """Urgency class of a building, 1 (first) to 5, from its distance band and its travel time in minutes.

    None if the matrix has no such distance band. A building that no road reaches
    (minutes is None) is placed in the last, slowest time band of its distance band.
    """
    times = urgency.get(band)
    if times is None:
        return None
    if minutes is None:
        return times[-1][2]
    for from_min, to_min, value in times:
        if from_min <= minutes and (to_min is None or minutes < to_min):
            return value
    return None                           # negative minutes: check the travel time
```

Comprobamos a ojo lo que ha salido. El orden de las funciones en esta parte del archivo es ahora: `road_speed`, `read_urgency`, `urgency_class`, `band_for_distance`. Entre dos funciones vecinas hay exactamente dos líneas vacías. La línea `def` de cada función empieza en el borde izquierdo, sin espacios. Guardamos.

**`read_urgency`** está hecha igual que `read_bands` y `read_speeds`: lee el archivo línea a línea, comprueba cada línea y se detiene con un mensaje comprensible si alguna incumple las reglas. Lo nuevo en ella es la forma de la respuesta y la comprobación de las juntas.

| Línea | Qué hace |
|---|---|
| `-> dict[int, list[tuple[float, float \| None, int]]]` | la indicación: la función devuelve un diccionario; la clave es el número del intervalo de distancia; el valor, una lista de tríos «desde, hasta, clase»; el «hasta» puede ser `None` |
| `value not in (1, 2, 3, 4, 5)` | la clase solo puede ser un entero de 1 a 5; con `2.5` o `7` el archivo no pasa |
| `times = urgency.setdefault(int(band), [])` | la lista de intervalos de tiempo de este intervalo de distancia; si todavía no está en el diccionario, `setdefault` pone allí una lista vacía y la devuelve |
| `expected = times[-1][1] if times else 0` | dónde debe empezar el siguiente intervalo de tiempo: en el límite superior del anterior (`times[-1]` es el último trío, y `[1]`, su «hasta»); el primero, en cero |
| `if from_min != expected: raise` | juntas sin huecos ni solapes: cada intervalo empieza donde terminó el anterior. De paso, detecta una línea después de un «y más»: ahí `expected` es `None` |
| `times.append((from_min, to_min, int(value)))` | el trío, al final de la lista |
| el último bucle | en cada intervalo de distancia, el último intervalo de tiempo no tiene límite superior; si no, para un tiempo largo no habría clase |

La escritura `X if condición else Y` es una bifurcación en una línea: si la condición se cumple, el valor es `X`, y si no, `Y`. Una lista vacía, en una condición, cuenta como «no».

**`urgency_class`** es corta. Toma del diccionario la lista de tríos de su intervalo de distancia; si ese intervalo no está en la matriz, `None`. Si no hay minutos (al edificio no se puede llegar), la clase del último intervalo de tiempo, el más lento: una casa sin carretera no puede resultar «menos urgente» que una casa con una carretera larga. En Lena, después de nuestro cambio, cada edificio tiene tiempo, pero la regla se escribe para cualquier dato: de noche puede que no llegue al nodo de un edificio ningún parque de 24 horas, y entonces no hay minutos de noche. Si no, la función recorre los tríos y devuelve la clase de aquel en cuyo intervalo caen los minutos. La escritura `for from_min, to_min, value in times` reparte cada trío en tres nombres a la vez.

**Las pruebas.** Abrimos `linereach/tests/test_core.py`. Hay tres cambios.

**El primero: la prueba del archivo de velocidades.**

*Para qué.* La prueba comprueba que el archivo de velocidades tiene 16 clases. Hemos añadido la decimoséptima, y la prueba antigua ahora tiene que fallar. Cambiamos el número y, de paso, comprobamos la velocidad de la clase nueva.

*Dónde.* La clase `TestTableAndTime`, la función `test_speeds_file`. En ella sustituimos un número y añadimos una línea al final.

Antes:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 16)
        self.assertEqual(speeds["residential"], 50)
```

Después:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 17)
        self.assertEqual(speeds["residential"], 50)
        self.assertEqual(speeds["pedestrian"], 10)
```

Hay dos cambios: `16` se ha sustituido por `17`; y después de la línea con `residential` se ha añadido una línea con `pedestrian`. La línea nueva empieza con ocho espacios, como las de encima. En la función tienen que quedar cinco líneas, como en el bloque «Después»; líneas con `len(speeds)`, una sola.

**El segundo: la lectura del archivo de urgencia.**

*Para qué.* Las pruebas de la urgencia necesitan la matriz. La leemos una sola vez arriba del archivo, como los intervalos.

*Dónde.* Arriba del archivo, justo debajo de la línea que empieza por `bands = core.read_bands`.

Antes:

```python
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
```

Después:

```python
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

Debajo de estas dos líneas quedan dos líneas vacías y la primera clase de pruebas.

**El tercero: una clase de pruebas nueva.**

*Para qué.* Cada regla del núcleo tiene su prueba: un caso calculado a mano y la respuesta de la función.

*Dónde.* Al final del archivo, antes de la línea `if __name__ == "__main__":`. Ponemos el cursor al principio de esa línea y pegamos delante el bloque de abajo. Entre el bloque y la línea `if __name__` quedan dos líneas vacías.

```python
class TestUrgency(unittest.TestCase):

    def test_urgency_file(self):
        self.assertEqual(sorted(urgency), [1, 2, 3, 4, 5])
        self.assertEqual(urgency[1], [(0, 10, 3), (10, 20, 2), (20, 30, 1), (30, None, 1)])

    def test_urgency_class(self):
        cases = [(1, 5.0), (1, 10.0), (1, 45.0), (2, 9.99), (4, 25.0), (5, 60.0), (1, None), (6, 5.0)]
        expected = [3, 2, 1, 4, 4, 5, 1, None]   # a time band includes its lower boundary only; no road: the slowest band
        self.assertEqual([core.urgency_class(b, m, urgency) for b, m in cases], expected)
```

Las respuestas esperadas, según la tabla, calculadas a mano. Primer intervalo de distancia y 5 minutos: clase 3. 10 minutos justos: ya es el segundo intervalo de tiempo, clase 2, porque el límite inferior pertenece al intervalo. 45 minutos: «30 o más», clase 1. Segundo intervalo y 9,99 minutos: todavía «hasta 10», clase 4. Cuarto intervalo y 25 minutos: clase 4. El quinto: siempre 5. Primer intervalo sin carretera: la clase del tiempo más lento, 1. El sexto intervalo de distancia no está en la matriz: `None`.

Guardamos y lanzamos las pruebas en el terminal de VS Code, desde la carpeta `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_road_speed (test_core.TestTableAndTime.test_road_speed) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_speeds_file (test_core.TestTableAndTime.test_speeds_file) ... ok
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.001s

OK
```

Catorce pruebas, todas superadas. La ruta de la orden es la del Python de QGIS en macOS. En Windows y Linux, las pruebas se lanzan con el Python con el que está instalado QGIS; en nuestro ordenador no lo hemos comprobado.

**En pocas palabras:** `read_urgency` lee y comprueba el archivo de urgencia, y `urgency_class` responde con la clase a partir del intervalo y de los minutos; dos pruebas nuevas, 14 en total.

## Pieza 5. La clase de una casa

El núcleo ha cambiado. **Reiniciamos QGIS** y abrimos el proyecto `linereach_lena.qgz`: Python recuerda el núcleo cargado antes de los cambios. Después de reiniciar, la consola está vacía, así que empezamos por el proyecto y por la carpeta de la herramienta:

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

`sys.path` es la lista de carpetas donde Python busca los módulos; le añadimos la carpeta de la herramienta.

```python
import linereach_core as core
```

```python
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

El archivo está leído y aceptado. ¿Qué hay dentro?

```python
urgency[1]
```

```
[(0.0, 10.0, 3), (10.0, 20.0, 2), (20.0, 30.0, 1), (30.0, None, 1)]
```

El primer intervalo de distancia: cuatro tríos «desde, hasta, clase», el último sin límite superior.

```python
urgency[5]
```

```
[(0.0, None, 5)]
```

El quinto: un solo trío para cualquier tiempo.

Ahora, la regla. Una casa del primer intervalo de distancia, a 25 minutos:

```python
core.urgency_class(1, 25.0, urgency)
```

```
1
```

Y tres casos con límites: 10 minutos justos en el primer intervalo; 40 minutos en el quinto; y el segundo intervalo sin carretera.

```python
core.urgency_class(1, 10.0, urgency), core.urgency_class(5, 40.0, urgency), core.urgency_class(2, None, urgency)
```

```
(2, 5, 1)
```

Todo según la tabla. Ahora, una casa de verdad: el primer edificio de la capa de tiempos de los edificios:

```python
buildings = project.mapLayersByName("buildings_time_20km")[0]
```

```python
building = next(buildings.getFeatures())
```

```python
building["band"], round(building["minutes_night"], 1)
```

```
(2, 18.8)
```

`next` toma el primero de los objetos de la capa. Este edificio está en el segundo intervalo de distancia y a 18,8 minutos. Según la tabla, es la fila 2, columna «10–20 min»: clase 3.

```python
core.urgency_class(building["band"], building["minutes_night"], urgency)
```

```
3
```

**Por qué el tiempo de noche.** Cada edificio tiene dos tiempos: de día, desde cualquier parque del servicio responsable; de noche, solo desde los de 24 horas. El de noche no puede ser menor que el de día. La clase de urgencia la calculamos con el de noche, con el peor caso: una avería no elige la hora del día. En Lena los dos tiempos coinciden, porque los tres parques de la zona tienen guardia las 24 horas; en un municipio cuyo parque más cercano solo trabaje de día, la diferencia se notará.

**En pocas palabras:** la clase de un edificio es la respuesta de `core.urgency_class(intervalo, minutos de noche, matriz)`.

## Pieza 6. Los tramos de línea

**Para qué los tramos.** Para la distribuidora, el edificio no sirve como unidad: la cuadrilla no va a una casa, sino a la línea. La línea entera tampoco sirve: en la capa `lines_btn` hay 57 líneas con 221,8 km, casi cuatro kilómetros de media cada una, y el número de viviendas de una línea entera no dice adónde ir. Hace falta una unidad intermedia: un trozo de línea de una longitud que se pueda revisar en una sola salida, y tal que «este tramo tiene tantas viviendas» sea una respuesta útil. Tomamos tramos de 500 m. Es una elección nuestra, y en el script será un solo ajuste.

**Cortamos.** Las líneas en trozos de una longitud dada las corta el algoritmo de QGIS `native:splitlinesbylength`: entran la capa de líneas y la longitud en las unidades de su sistema de coordenadas, en nuestro caso, metros. Lo probamos con las líneas de la BTN:

```python
lines_btn = project.mapLayersByName("lines_btn")[0]
```

```python
pieces = processing.run("native:splitlinesbylength", {"INPUT": lines_btn, "LENGTH": 500, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
lines_btn.featureCount(), pieces.featureCount()
```

```
(57, 476)
```

De 57 líneas han salido 476 tramos. ¿El corte no pierde ni añade nada? Sumamos las longitudes:

```python
round(sum(piece.geometry().length() for piece in pieces.getFeatures()) / 1000, 1), round(max(piece.geometry().length() for piece in pieces.getFeatures()), 1)
```

```
(221.8, 500.0)
```

221,8 km, lo mismo que las líneas de la BTN de la zona, y el tramo más largo mide exactamente 500 m. El último trozo de cada línea es más corto: lo que ha sobrado.

**Una casa, a su tramo.** El tramo más cercano lo busca la función `nearest_line` del módulo de la capa QGIS: necesita un índice espacial que guarde las geometrías, y la geometría del edificio; responde con la distancia y el número del objeto.

```python
import linereach_qgis
```

```python
index = QgsSpatialIndex(pieces.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

Tomamos el primer edificio del segundo intervalo cuya línea más cercana es del mapa de la BTN:

```python
near = next(f for f in buildings.getFeatures() if f["band"] == 2 and f["line_source"] == "BTN")
```

```python
distance, piece_id = linereach_qgis.nearest_line(index, near.geometry())
```

```python
round(distance, 2), near["distance_m"]
```

```
(24.27, 24.27)
```

La distancia al tramo más cercano es igual a la distancia a la línea más cercana que está anotada en el edificio. Así debe ser: los tramos son la misma línea, solo que cortada. Es una comprobación hecha, y el script la hará para cada casa.

```python
round(pieces.getFeature(piece_id).geometry().length(), 1)
```

```
138.5
```

El tramo de esta casa es la cola de una línea, de 138,5 m.

**Qué recibe un tramo.** Al tramo unimos las casas que están más cerca de la línea que el comienzo del último intervalo de distancia, es decir, a menos de 100 m: más lejos, una avería en la línea no afecta a la casa. Cada casa, a un solo tramo, el más cercano. El tramo recibe cuatro números: cuántos edificios tiene, cuántas viviendas hay en ellos, el tiempo de llegada más largo entre ellos y la clase más urgente entre ellos.

**El contador de un tramo, con tres casas inventadas.** Los cuatro números de un tramo el script los irá acumulando en una lista de cuatro posiciones: los edificios, las viviendas, el tiempo más largo y la clase más urgente. Vemos cómo crece una lista así con tres casas inventadas de un mismo tramo. Cada casa tiene tres números: las viviendas, los minutos y la clase. Antes de la primera casa, en el contador hay cero edificios, cero viviendas, no hay tiempo, y la clase es 5, la menos urgente: cualquier casa solo puede mejorarla.

```python
group = [0, 0, None, 5]
```

```python
for dwellings, minutes, urgency_class in [(1, 12.5, 4), (3, 14.0, 3), (1, 9.0, 5)]:
    group[0] += 1
    group[1] += dwellings
    if group[2] is None or minutes > group[2]:
        group[2] = minutes
    group[3] = min(group[3], urgency_class)

```

Después de la última línea del bucle pulsamos **Enter** otra vez, en la línea vacía.

```python
group
```

```
[3, 5, 14.0, 3]
```

Tres casas, cinco viviendas, el tiempo más largo es de 14 minutos y la clase más urgente, la 3.

| Línea | Qué hace |
|---|---|
| `for dwellings, minutes, urgency_class in [...]` | el recorrido por las tres casas; el trío de cada casa se reparte enseguida en tres nombres |
| `group[0] += 1` | un edificio más |
| `group[1] += dwellings` | y sus viviendas |
| `if group[2] is None or minutes > group[2]:` | en el contador todavía no hay tiempo, o el de esta casa es más largo: entonces lo anotamos |
| `group[3] = min(group[3], urgency_class)` | la clase más urgente es el número más bajo |

En el script habrá un contador así para cada tramo con casas, y estarán guardados en un diccionario «número del tramo → contador».

Después, el contador hay que escribirlo en los cuatro campos del tramo. La capa recibe los valores en un diccionario «número de campo → valor». Ese diccionario lo monta la pareja `zip` y `dict`. Supongamos que los números de los cuatro campos son 3, 4, 5 y 6:

```python
dict(zip([3, 4, 5, 6], group))
```

```
{3: 3, 4: 5, 5: 14.0, 6: 3}
```

`zip` une dos listas por orden: el primer número con el primer valor, el segundo con el segundo. `dict` hace con esas parejas un diccionario. Así escribimos el tiempo en el script de tiempos de los edificios.

**Los campos del tramo: tres fórmulas.** Un tramo tiene que tener sus propios campos: de qué mapa es, su número y su longitud. Los campos vacíos los añadíamos con el algoritmo `native:fieldcalculator` y la fórmula `NULL`. La fórmula también puede calcular. Se escribe en el lenguaje de expresiones de QGIS, el mismo de la calculadora de campos de la ventana del programa. Probamos con los tramos de la BTN tres fórmulas seguidas; el resultado de cada paso es la entrada del siguiente.

```python
trial = processing.run("native:fieldcalculator", {"INPUT": pieces, "FIELD_NAME": "line_source", "FIELD_TYPE": 2, "FIELD_LENGTH": 3, "FIELD_PRECISION": 0, "FORMULA": "'BTN'", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
trial = processing.run("native:fieldcalculator", {"INPUT": trial, "FIELD_NAME": "section", "FIELD_TYPE": 1, "FIELD_LENGTH": 6, "FIELD_PRECISION": 0, "FORMULA": "$id", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
trial = processing.run("native:fieldcalculator", {"INPUT": trial, "FIELD_NAME": "length_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 8, "FIELD_PRECISION": 1, "FORMULA": "length($geometry)", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
piece = next(trial.getFeatures())
```

```python
piece["line_source"], piece["section"], round(piece["length_m"], 1)
```

```
('BTN', 1, 492.7)
```

El primer tramo de la capa es del mapa `BTN`, tiene el número 1 y mide 492,7 m.

| Qué hay en la llamada | Qué significa |
|---|---|
| `"FIELD_TYPE": 2` | el tipo de campo es texto; `1` es un número entero, y `0`, un número con parte decimal |
| `"FIELD_LENGTH"`, `"FIELD_PRECISION"` | cuántas cifras tiene el campo en total y cuántas de ellas van detrás de la coma |
| `"FORMULA": "'BTN'"` | un texto en el lenguaje de expresiones se escribe entre comillas simples; las comillas dobles de fuera son las de Python |
| `"FORMULA": "$id"` | el número del objeto en la capa |
| `"FORMULA": "length($geometry)"` | la longitud de la geometría del objeto en el plano, en unidades del sistema de coordenadas; en nuestro caso, en metros |

**Dos mapas, en una capa.** Las líneas de OpenStreetMap se cortan igual. Las dos capas de tramos las une en una el algoritmo `native:mergevectorlayers`:

```python
lines_osm = project.mapLayersByName("lines_osm")[0]
```

```python
pieces_osm = processing.run("native:splitlinesbylength", {"INPUT": lines_osm, "LENGTH": 500, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
both = processing.run("native:mergevectorlayers", {"LAYERS": [pieces, pieces_osm], "CRS": "EPSG:25830", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
pieces.featureCount(), pieces_osm.featureCount(), both.featureCount()
```

```
(476, 535, 1011)
```

476 tramos de la BTN y 535 tramos de OpenStreetMap, 1011 en total.

```python
len(both.fields())
```

```
25
```

La capa unida tiene 25 campos: los campos de los dos mapas y los campos auxiliares de la unión. Ninguno le hace falta al tramo. Por eso, en el script, cada mapa recibirá el campo `line_source` antes de la unión, y después de la unión el algoritmo `native:retainfields` dejará de todos los campos solo ese.

**Una salvedad.** La herramienta lee dos mapas, y una misma línea real a menudo está dibujada en los dos. Por eso hay más tramos que trozos reales de línea: un tramo de la BTN y un tramo de OpenStreetMap pueden estar uno junto al otro. Pero una casa no se cuenta dos veces: está unida a uno solo, el más cercano. De qué mapa es cada tramo está anotado en el campo `line_source`.

**En pocas palabras:** las líneas se cortan en tramos de 500 m; una casa a menos de 100 m se une al tramo más cercano; la distancia al tramo tiene que coincidir con la distancia a la línea; los cuatro números del tramo se acumulan en un contador; los campos del tramo los calcula la calculadora de campos; y los dos mapas se unen en una sola capa.

## Pieza 7. El script de urgencia

Todo lo que forma el script ya lo hemos hecho a mano: la clase de una casa, el corte de las líneas, el tramo más cercano, el contador de un tramo, los campos del tramo y la unión de dos mapas. El script hace lo mismo para todas las casas y todos los tramos y añade comprobaciones. Es largo, así que lo escribimos en siete partes, de arriba abajo, y cada parte la desmontamos enseguida. Lo ejecutamos una sola vez, al final: cada parte se apoya en las anteriores.

Las líneas del script nos resultan conocidas de los scripts anteriores de la carpeta `scripts`. Solo hay una palabra nueva de Python: `any`. La probamos en la consola:

```python
any(value is None for value in [3, None, 5]), any(value is None for value in [3, 4, 5])
```

```
(True, False)
```

`any` responde a la pregunta «¿hay al menos uno?»: `True` si la condición se cumple al menos para un valor. En la primera lista hay un `None`; en la segunda, no.

Creamos en VS Code, en la carpeta `linereach_lena/scripts`, el archivo `09_01_urgency.py`. Escribimos las partes una debajo de otra; entre parte y parte, una línea vacía.

### Parte 1. Cabecera, ajustes y datos

```python
# Urgency class of every residential building, and the line sections with the buildings near them.
# The class comes from the urgency matrix of the tool: distance band x travel-time band (the night time,
# the longer of the two). The lines of BTN and OpenStreetMap are cut into sections; every building closer
# to a line than the last distance band is joined to its nearest section; every section gets its buildings,
# its dwellings, the longest travel time among them and the most urgent class.
# Saved to output/buildings.gpkg (layer buildings_urgency) and output/sections.gpkg (layer line_sections).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers buildings_time_20km, lines_btn and lines_osm in the project.
# Data: BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

import sys
from pathlib import Path

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

# Take the data
section_m = 500                          # length of a line section, metres: our choice
min_buildings = 5                        # fewer residential buildings than this: the numbers are not printed
target_crs = "EPSG:25830"

project = QgsProject.instance()
home = Path(project.homePath())
tool_folder = home.parent / "linereach"
if str(tool_folder) not in sys.path:
    sys.path.append(str(tool_folder))
import linereach_qgis

bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
buildings_file = home / "output" / "buildings.gpkg"
sections_file = home / "output" / "sections.gpkg"
```

El comentario de arriba responde a cuatro preguntas: qué calcula el script, dónde guarda, cómo se ejecuta y de quién son los datos que usa.

| Línea | Qué hace |
|---|---|
| `import processing` | los algoritmos de QGIS: el corte, la calculadora de campos, la unión, la escritura en un archivo |
| `import linereach_core as core` | el núcleo; en la carpeta `scripts` está el archivo puntero al núcleo de la carpeta de la herramienta, así que este `import` funciona enseguida |
| `section_m = 500` | la longitud del tramo en metros: elección nuestra |
| `min_buildings = 5` | el umbral de los números pequeños del pliego de condiciones: los números detrás de los cuales hay menos de cinco edificios residenciales no se imprimen |
| `home = Path(project.homePath())` | la carpeta de trabajo `linereach_lena` |
| `tool_folder = home.parent / "linereach"` | la carpeta de la herramienta: está junto a la de trabajo |
| `if str(tool_folder) not in sys.path:` y la línea de debajo | añadimos la carpeta de la herramienta a la lista donde Python busca los módulos, si todavía no está en ella |
| `import linereach_qgis` | el módulo de la capa QGIS está en la carpeta de la herramienta; Python solo puede encontrarlo después de la línea anterior, por eso este `import` no está arriba del archivo |
| `bands = core.read_bands(...)`, `urgency = core.read_urgency(...)` | los intervalos de distancia y la matriz de urgencia; el núcleo comprueba los dos archivos al leerlos |
| `buildings_file`, `sections_file` | los dos archivos de resultado |

Con sus datos, en esta parte cambian tres ajustes: la longitud del tramo, el umbral y el sistema de coordenadas.

### Parte 2. Comprobamos la entrada

```python
# Check the input
layers = {}
for name in ["buildings_time_20km", "lines_btn", "lines_osm"]:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]
buildings = layers["buildings_time_20km"]
if sorted(urgency) != [band.band for band in bands]:
    raise ValueError(f"the urgency matrix has the distance bands {sorted(urgency)}, the bands file {[band.band for band in bands]}")
last_band = bands[-1].band               # beyond its lower boundary a building is not near a line
```

El script necesita tres capas del proyecto: los edificios con tiempo y las líneas de los dos mapas.

| Línea | Qué hace |
|---|---|
| `found = project.mapLayersByName(name)` | la lista de las capas del proyecto con ese nombre |
| `if not found: raise ValueError(...)` | si no está la capa, se detiene con un mensaje que dice qué hacer |
| `if found[0].crs().authid() != target_crs: raise ...` | si la capa no está en el sistema de coordenadas correcto, se detiene: las tres capas tienen que estar en un mismo sistema de coordenadas en metros, en nuestro caso `EPSG:25830` |
| `layers[name] = found[0]` | un diccionario «nombre → capa» |
| `sorted(urgency)` | los números de los intervalos de distancia de la matriz, por orden: recorrer un diccionario da sus claves |
| `[band.band for band in bands]` | los números de los intervalos del archivo de intervalos |
| `if sorted(urgency) != [...]: raise ...` | la matriz y el archivo de intervalos tienen que hablar de los mismos intervalos; si no, para alguna casa no habría clase |
| `last_band = bands[-1].band` | el número del último intervalo, en nuestro caso el 5; una casa en él está «lejos de la línea» |

Con sus datos, aquí cambian los nombres de las tres capas.

### Parte 3. Cortamos las líneas en tramos

```python
# Calculate: the lines cut into sections
parts = []
for name, source in [("lines_btn", "BTN"), ("lines_osm", "OSM")]:
    pieces = processing.run("native:splitlinesbylength", {
        "INPUT": layers[name], "LENGTH": section_m, "OUTPUT": "memory:"})["OUTPUT"]
    pieces = processing.run("native:fieldcalculator", {
        "INPUT": pieces, "FIELD_NAME": "line_source", "FIELD_TYPE": 2,          # 2: text
        "FIELD_LENGTH": 3, "FIELD_PRECISION": 0, "FORMULA": f"'{source}'", "OUTPUT": "memory:"})["OUTPUT"]
    parts.append(pieces)
sections = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": target_crs, "OUTPUT": "memory:"})["OUTPUT"]
sections = processing.run("native:retainfields", {"INPUT": sections, "FIELDS": ["line_source"], "OUTPUT": "memory:"})["OUTPUT"]
new_fields = [("section", 1, 6, 0, "$id"), ("length_m", 0, 8, 1, "length($geometry)"), ("buildings", 1, 6, 0, "0"),
              ("dwellings", 1, 6, 0, "0"), ("longest_min", 0, 8, 2, "NULL"), ("urgency", 1, 1, 0, "NULL")]
for name, field_type, length, precision, formula in new_fields:      # type 0: decimal number, 1: whole number
    sections = processing.run("native:fieldcalculator", {
        "INPUT": sections, "FIELD_NAME": name, "FIELD_TYPE": field_type, "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision, "FORMULA": formula, "OUTPUT": "memory:"})["OUTPUT"]
sections.setName("line_sections")
```

Lo que probamos en la consola se hace ahora para los dos mapas.

1. Un bucle por los dos mapas. Cada uno lo corta `native:splitlinesbylength`; después, la calculadora de campos escribe en el campo `line_source` el nombre del mapa, y la capa de tramos va a la lista `parts`. La escritura `f"'{source}'"` pone el nombre del mapa dentro de comillas simples: sale la fórmula `'BTN'` u `'OSM'`.
2. `native:mergevectorlayers` une en una las capas de la lista `parts`.
3. `native:retainfields` deja en ella un solo campo: `line_source`.
4. La lista `new_fields` describe seis campos nuevos del tramo. Cada campo son cinco valores: el nombre, el tipo, la longitud, el número de decimales y la fórmula. El bucle reparte cada grupo de cinco en cinco nombres y, para cada campo, llama una vez a la calculadora de campos.
5. `sections.setName("line_sections")` le da nombre a la capa.

Los seis campos del tramo:

| Campo | Tipo | Fórmula | Qué contiene |
|---|---|---|---|
| `section` | entero | `$id` | el número del tramo |
| `length_m` | decimal, un decimal | `length($geometry)` | la longitud del tramo, en m |
| `buildings` | entero | `0` | el número de casas junto al tramo; de momento, cero |
| `dwellings` | entero | `0` | el número de viviendas en ellas; de momento, cero |
| `longest_min` | decimal, dos decimales | `NULL` | el tiempo de llegada más largo entre esas casas; de momento, vacío |
| `urgency` | entero | `NULL` | la clase más urgente entre ellas; de momento, vacío |

Las casas y las viviendas empiezan en cero, y el tiempo y la clase, vacíos, y no es lo mismo. Un tramo sin casas tiene, con toda verdad, cero casas y cero viviendas. En cambio, no tiene ni tiempo ni clase: cero minutos o la clase 0 serían falsos.

Con sus datos, aquí cambian los nombres de las capas de líneas y los nombres de los mapas en la primera línea del bucle. Si hay un solo mapa, en la lista queda una sola pareja.

### Parte 4. La clase de cada casa y los contadores de los tramos

```python
# Calculate: the class of every building, and its section if it is near a line
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
index = QgsSpatialIndex(sections.getFeatures(), flags=flags)
section_of_id = {section.id(): section["section"] for section in sections.getFeatures()}
building_values = {}                     # localId -> (urgency class, section or None)
groups = {}                              # section -> [buildings, dwellings, longest minutes, most urgent class]
largest_difference = 0
for building in buildings.getFeatures():
    urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)
    section = None
    if building["band"] < last_band:
        distance, section_id = linereach_qgis.nearest_line(index, building.geometry())
        largest_difference = max(largest_difference, abs(distance - building["distance_m"]))
        section = section_of_id[section_id]
        group = groups.setdefault(section, [0, 0, None, 5])
        group[0] += 1
        group[1] += building["numberOfDwellings"]
        if building["minutes_night"] is not None and (group[2] is None or building["minutes_night"] > group[2]):
            group[2] = building["minutes_night"]
        group[3] = min(group[3], urgency_class)
    building_values[building["localId"]] = (urgency_class, section)
```

Este es el centro del script: una sola pasada por todos los edificios.

Primero, tres preparativos. `index` es el índice espacial de los tramos, que guarda sus geometrías. `section_of_id` es un diccionario «número del objeto de la capa → número del tramo del campo `section`»: el índice responde con el número del objeto, y nosotros necesitamos el número del tramo. `building_values` y `groups` son dos diccionarios vacíos para los resultados: en el primero irán la clase y el tramo de cada casa, y en el segundo, los contadores de los tramos.

Después, el bucle. Para cada edificio:

| Línea | Qué hace |
|---|---|
| `urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)` | la clase del edificio según la regla del núcleo, con el tiempo de noche |
| `section = None` | de momento, el edificio no tiene tramo |
| `if building["band"] < last_band:` | el edificio está a menos de 100 m de una línea: solo estos se unen a los tramos |
| `distance, section_id = linereach_qgis.nearest_line(index, building.geometry())` | la distancia al tramo más cercano y el número de su objeto |
| `largest_difference = max(largest_difference, abs(distance - building["distance_m"]))` | la misma comprobación que hicimos con una casa: cuánto difiere la distancia al tramo de la distancia a la línea anotada; guardamos la mayor diferencia |
| `section = section_of_id[section_id]` | el número del tramo |
| `group = groups.setdefault(section, [0, 0, None, 5])` | el contador de este tramo; si todavía no está en el diccionario, `setdefault` pone allí primero un contador vacío |
| las cuatro líneas con `group[...]` | el mismo contador que con las tres casas inventadas |
| `building["minutes_night"] is not None and (...)` | puede que el edificio no tenga tiempo de noche; un edificio así no cambia el tiempo del tramo |
| `building_values[building["localId"]] = (urgency_class, section)` | la clase y el tramo del edificio, al diccionario, por su número; en los edificios lejanos, el tramo es `None` |

Con sus datos, en esta parte no cambia nada.

### Parte 5. Escribimos los números en las capas

```python
positions = [sections.fields().indexOf(name) for name in ["buildings", "dwellings", "longest_min", "urgency"]]
sections.dataProvider().changeAttributeValues(
    {section.id(): dict(zip(positions, groups[section["section"]])) for section in sections.getFeatures() if section["section"] in groups})

buildings_urgency = buildings
for name in ["urgency", "section"]:
    buildings_urgency = processing.run("native:fieldcalculator", {
        "INPUT": buildings_urgency, "FIELD_NAME": name, "FIELD_TYPE": 1, "FIELD_LENGTH": 6,   # 1: whole number
        "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
buildings_urgency.setName("buildings_urgency")
positions = [buildings_urgency.fields().indexOf(name) for name in ["urgency", "section"]]
buildings_urgency.dataProvider().changeAttributeValues(
    {feature.id(): dict(zip(positions, building_values[feature["localId"]])) for feature in buildings_urgency.getFeatures()})
```

Lo calculado está en dos diccionarios. Ahora lo pasamos a las capas.

**Los tramos.** `positions` son los números de los cuatro campos de la capa de tramos. `changeAttributeValues` recibe un diccionario «número del objeto → {número de campo: valor}» y lo escribe todo en una sola llamada. Ese diccionario se monta para los tramos que tienen contador en `groups`; `dict(zip(positions, ...))` reparte los cuatro números del contador entre los cuatro campos. Los tramos sin casas se quedan con los valores iniciales: cero, cero, vacío, vacío.

**Los edificios.** Empezamos por la capa de tiempos de los edificios. La calculadora de campos le añade dos veces un campo entero vacío: `urgency` y `section`. Cada llamada devuelve una capa nueva en memoria, y la capa original del proyecto no cambia. Después, la capa recibe el nombre `buildings_urgency` y, de la misma manera (`positions`, `dict(zip(...))`, `changeAttributeValues`), en los dos campos de cada edificio se escriben su clase y su tramo, tomados del diccionario `building_values`.

Con sus datos, en esta parte no cambia nada.

### Parte 6. Comprobamos el resultado e imprimimos los totales

```python
# Check the result
if any(value[0] is None for value in building_values.values()):
    raise ValueError("a building has no urgency class: check its band and the urgency matrix")
if largest_difference > 0.006:           # distance_m is stored to the centimetre
    raise ValueError(f"the nearest section is {largest_difference:.3f} m off the stored distance to the nearest line")
near = [feature for feature in buildings_urgency.getFeatures() if feature["section"] is not None]
in_sections = sum(section["dwellings"] for section in sections.getFeatures())
if in_sections != sum(feature["numberOfDwellings"] for feature in near):
    raise ValueError("the dwellings of the sections do not add up to the dwellings of the buildings near a line")

by_class = {}                            # class -> [buildings, dwellings]
for feature in buildings_urgency.getFeatures():
    row = by_class.setdefault(feature["urgency"], [0, 0])
    row[0] += 1
    row[1] += feature["numberOfDwellings"]
classes = sorted(by_class)
hidden = core.cells_to_hide({("all", urgency_class): by_class[urgency_class] for urgency_class in classes}, ["all"], classes, min_buildings)
print(f"buildings_urgency: {buildings_urgency.featureCount()} buildings; near a line (band below {last_band}): {len(near)}")
for urgency_class in classes:
    if ("all", urgency_class) in hidden:
        print(f"  class {urgency_class}: not shown (fewer than {min_buildings} buildings, or found by subtraction)")
    else:
        print(f"  class {urgency_class}: {by_class[urgency_class][0]} buildings, {by_class[urgency_class][1]} dwellings")
with_buildings = [section for section in sections.getFeatures() if section["buildings"] > 0]
km = {source: sum(section["length_m"] for section in sections.getFeatures() if section["line_source"] == source) / 1000 for source in ["BTN", "OSM"]}
print(f"line_sections: {sections.featureCount()} sections of at most {section_m} m; BTN {km['BTN']:.1f} km, OSM {km['OSM']:.1f} km; "
      f"with buildings near them: {len(with_buildings)}")
for urgency_class in sorted({section["urgency"] for section in with_buildings}):
    if ("all", urgency_class) in hidden:
        print(f"  class {urgency_class}: not shown, as for the buildings")
        continue
    chosen = [section for section in with_buildings if section["urgency"] == urgency_class]
    print(f"  class {urgency_class}: {len(chosen)} sections, {sum(section['length_m'] for section in chosen) / 1000:.1f} km")
print(f"check: the nearest section is the nearest line for all {len(near)} buildings (largest difference {largest_difference:.3f} m); "
      f"dwellings in the sections: {in_sections}")
```

Primero, tres comprobaciones. Cada una detiene el script con un mensaje comprensible, y no se llega a guardar nada.

| Comprobación | Qué detecta |
|---|---|
| `if any(value[0] is None for value in building_values.values()):` | que algún edificio no tenga clase |
| `if largest_difference > 0.006:` | que el tramo más cercano no sea la línea hasta la que está anotada la distancia; el campo `distance_m` se guarda al centímetro, así que admitimos una diferencia de hasta 0,006 m |
| `if in_sections != sum(...)` | que las viviendas repartidas entre los tramos no cuadren con las viviendas de los edificios a menos de 100 m: una casa perdida o contada dos veces |

Después, los totales por clase. El bucle acumula en el diccionario `by_class` el número de edificios y de viviendas de cada clase, con el mismo recurso `setdefault` que los contadores de los tramos. Antes de imprimirse, los totales pasan por la regla de los números pequeños:

| Línea | Qué hace |
|---|---|
| `{("all", urgency_class): by_class[urgency_class] for urgency_class in classes}` | la tabla para la regla: una fila, `all`, y las clases como columnas; en cada casilla, el número de edificios y de viviendas |
| `hidden = core.cells_to_hide(..., ["all"], classes, min_buildings)` | la función del núcleo responde qué casillas no se pueden imprimir |
| `if ("all", urgency_class) in hidden:` | si la clase está oculta, en lugar de los números se imprime que no se muestra |

Después, los totales por tramos: cuántos tramos hay en total, cuántos kilómetros tiene cada mapa, cuántos tramos tienen casas y, por clase, el número de tramos y su longitud. Una clase oculta en los edificios tampoco se imprime en los tramos: `continue` pasa a la clase siguiente.

| Línea | Qué hace |
|---|---|
| `with_buildings = [section for section in sections.getFeatures() if section["buildings"] > 0]` | los tramos que tienen casas |
| `km = {source: sum(...) / 1000 for source in ["BTN", "OSM"]}` | un diccionario «mapa → kilómetros de sus tramos» |
| `sorted({section["urgency"] for section in with_buildings})` | las clases que han aparecido en los tramos, por orden y sin repetir |
| `{...:.1f}`, `{...:.3f}` | un número con un decimal; con tres |

La última línea impresa da el resultado de dos comprobaciones: la mayor diferencia de distancias y la suma de las viviendas por tramos.

Con sus datos, en esta parte no cambia nada.

### Parte 7. Guardamos

```python
# Save
for layer, file in [(buildings_urgency, buildings_file), (sections, sections_file)]:
    processing.run("native:package", {"LAYERS": [layer], "OUTPUT": str(file), "OVERWRITE": False})
    print(f"saved: {file.name}, layer {layer.name()}")
    if project.mapLayersByName(layer.name()):
        print(f"the project already has the layer {layer.name()}: nothing to add")
    else:
        saved_layer = QgsVectorLayer(f"{file}|layername={layer.name()}", layer.name(), "ogr")
        if not saved_layer.isValid():
            raise ValueError(f"the layer {layer.name()} did not open from {file.name}")
        project.addMapLayer(saved_layer)
        print(f"added to the project: {layer.name()}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

El bucle recorre dos parejas «capa, archivo»: la capa de urgencia de los edificios, al archivo de edificios, y la capa de tramos, al archivo de tramos.

| Línea | Qué hace |
|---|---|
| `processing.run("native:package", {..., "OVERWRITE": False})` | escribe la capa en un archivo GeoPackage; `False` significa «no borrar el archivo»: las demás capas del archivo se quedan, y una capa con el mismo nombre se sustituye |
| `if project.mapLayersByName(layer.name()):` | ya hay en el proyecto una capa con ese nombre: no hay nada que añadir |
| `saved_layer = QgsVectorLayer(f"{file}\|layername={layer.name()}", layer.name(), "ogr")` | si no, abrimos la capa desde el archivo |
| `if not saved_layer.isValid(): raise ...` | si no se abre, se detiene |
| `project.addMapLayer(saved_layer)` | la añadimos al proyecto |

Guardamos el archivo (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux). El archivo debe tener 153 líneas. Lo abrimos en el editor de la consola de Python y lo ejecutamos (**Run Script**):

```
buildings_urgency: 4183 buildings; near a line (band below 5): 1573
  class 1: not shown (fewer than 5 buildings, or found by subtraction)
  class 2: not shown (fewer than 5 buildings, or found by subtraction)
  class 3: 184 buildings, 284 dwellings
  class 4: 504 buildings, 584 dwellings
  class 5: 3456 buildings, 7287 dwellings
line_sections: 1011 sections of at most 500 m; BTN 221.8 km, OSM 231.0 km; with buildings near them: 219
  class 1: not shown, as for the buildings
  class 2: not shown, as for the buildings
  class 3: 59 sections, 24.8 km
  class 4: 68 sections, 31.0 km
  class 5: 69 sections, 32.1 km
check: the nearest section is the nearest line for all 1573 buildings (largest difference 0.005 m); dwellings in the sections: 2310
saved: buildings.gpkg, layer buildings_urgency
added to the project: buildings_urgency, 4183 features, EPSG:25830
saved: sections.gpkg, layer line_sections
added to the project: line_sections, 1011 features, EPSG:25830
```

Lo leemos por orden.

**Los edificios.** Los 4183 tienen clase. A menos de 100 m de una línea hay 1573 edificios. En la clase 3 hay 184 edificios y 284 viviendas; en la 4, 504 y 584. En la 5, 3456 edificios: son todas las casas a más de 100 m y las cercanas a las que se llega pronto.

**Dos filas ocultas.** En una de las dos primeras clases hay menos de cinco edificios, y según la regla del pliego de condiciones ese número no se imprime [1]. Pero si se oculta solo ese, se saca restando: el total es 4183, y las demás clases están impresas. Por eso la regla del núcleo ha ocultado también la clase vecina, la menor de las mostradas. Lo hace la función del núcleo `cells_to_hide`: recibe la tabla «casilla → número de edificios y de viviendas», los nombres de las filas y de las columnas y el umbral, y devuelve el conjunto de casillas que no se pueden imprimir. Aquí la tabla tiene una sola fila, `all`.

**Los tramos.** Las líneas de los dos mapas están cortadas en 1011 tramos. Las longitudes cuadran con las de las líneas de la zona: 221,8 km de la BTN y 231,0 km de OpenStreetMap. Hay casas en 219 tramos. Los tramos de esas dos mismas clases el script tampoco los imprime por separado: la clase de un tramo es la clase de su casa más urgente, y la línea «un tramo de clase 1» contaría algo sobre esos mismos pocos edificios.

**La comprobación del script.** Para las 1573 casas, la distancia al tramo más cercano ha coincidido con la distancia anotada a la línea más cercana; la mayor diferencia es de 0,005 m, el redondeo del campo al centímetro. Las viviendas por tramos son 2310.

Guardamos el proyecto: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux.

**En pocas palabras:** el script de urgencia da a cada edificio su clase, corta las líneas en tramos, une las casas cercanas a los tramos e imprime solo los números que se pueden mostrar.

## Comprobamos el resultado por una segunda vía

**La clase, con una condición directa.** La clase 3, según la tabla, son cuatro casillas: el primer intervalo de distancia y menos de 10 minutos; el segundo y de 10 a 20; el tercero y de 20 a 30; el cuarto y 30 minutos o más. Contamos esos edificios sin la matriz y sin el núcleo, con una sola condición:

```python
result = project.mapLayersByName("buildings_urgency")[0]
```

```python
sum(1 for f in result.getFeatures() if (f["band"] == 1 and f["minutes_night"] < 10) or (f["band"] == 2 and 10 <= f["minutes_night"] < 20) or (f["band"] == 3 and 20 <= f["minutes_night"] < 30) or (f["band"] == 4 and f["minutes_night"] >= 30))
```

```
184
```

184, lo mismo que imprimió el script. La cuarta casilla está vacía en Lena: el tiempo más largo es de 27,6 minutos.

**Las dos clases ocultas, juntas.** Cada una por separado no la imprimimos, pero la suma de las dos ya se deduce de lo impreso:

```python
sum(1 for f in result.getFeatures() if f["urgency"] <= 2), sum(f["numberOfDwellings"] for f in result.getFeatures() if f["urgency"] <= 2)
```

```
(39, 41)
```

39 edificios y 41 viviendas en las dos clases más urgentes. Lo comprobamos restando: 4183 − 184 − 504 − 3456 = 39.

Lo mismo para los tramos:

```python
sections_layer = project.mapLayersByName("line_sections")[0]
```

```python
sum(1 for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 2), round(sum(s["length_m"] for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 2) / 1000, 1)
```

```
(23, 9.8)
```

23 tramos de las dos clases más urgentes, 9,8 km de líneas de 452,8. En los tramos sin casas la clase está vacía, por eso en la condición va primero la comprobación `is not None`. Restando: 219 − 59 − 68 − 69 = 23.

**Los tramos sin casas y con casas.**

```python
sum(1 for s in sections_layer.getFeatures() if s["buildings"] == 0), sum(1 for s in sections_layer.getFeatures() if s["buildings"] > 0)
```

```
(792, 219)
```

792 y 219: en total, 1011. Más de tres cuartas partes de los tramos pasan por donde no hay ninguna casa a menos de 100 m.

**Las longitudes de las líneas, desde las capas originales.**

```python
round(sum(f.geometry().length() for f in lines_btn.getFeatures()) / 1000, 1), round(sum(f.geometry().length() for f in project.mapLayersByName("lines_osm")[0].getFeatures()) / 1000, 1)
```

```
(221.8, 231.0)
```

Los mismos kilómetros que en los tramos: el corte no ha perdido nada.

**Las viviendas de las casas cercanas, desde la capa de edificios.**

```python
sum(f["numberOfDwellings"] for f in result.getFeatures() if f["band"] < 5)
```

```
2310
```

Las mismas viviendas que la suma por tramos.

| Qué | Con qué | Resultado |
|---|---|---|
| el tiempo de cada edificio | el recuento de `None` después del recálculo | 0 de 4183 |
| la clase según la matriz | la condición directa para la clase 3 | 184 y 184 |
| el tramo más cercano es la línea más cercana | la diferencia de distancias en 1573 casas | 0,005 m como mucho |
| el corte no pierde longitud | la suma de las longitudes de las líneas originales | 221,8 y 231,0 km |
| las viviendas por tramos | la suma por los edificios a menos de 100 m | 2310 y 2310 |

## Qué mostramos y qué no

Las dos capas nuevas son resultados para quienes actúan. En la capa de urgencia de los edificios, cada casa tiene anotada su clase. En la capa de tramos, cada trozo de línea tiene su número de casas y su clase. Estas capas se quedan en manos de quien ejecuta la herramienta.

Hacia fuera, al libro, a la web o a un artículo, solo van los totales: cuántos edificios y viviendas hay en cada clase, cuántos tramos y kilómetros hay en cada clase. Y hasta los totales pasan por la regla de los números pequeños.

La lista de los tramos por orden de urgencia y el mapa de los tramos con los colores de las clases no los imprimimos ni los publicamos. Hay dos razones. La primera: detrás de un tramo con una o dos casas hay familias concretas. La segunda: una lista así es una clasificación de lugares de la red, y en el plan de LineReach study está escrito que el estudio no la elabora [2]. La distribuidora la obtendrá por sí misma ejecutando la herramienta con sus propios datos.

**Cambio: el pliego de condiciones, el apartado de los números pequeños.** Hoy la regla de los números pequeños ha actuado por primera vez sobre una tabla de una sola fila, y en ella se ve bien de qué protege: un número oculto se encuentra si al total de la fila se le restan los números mostrados. En el pliego de condiciones, el objetivo de la regla está escrito de forma más amplia de lo que la regla sabe hacer: «para que ningún número oculto se pueda encontrar restando». La regla cierra la resta desde el total de la fila o de la columna, no cualquier resta. Lo escribimos con exactitud.

*Dónde.* El archivo `linereach/docs/SPEC.md`, apartado `## 7. Privacy`, final de la última frase.

Antes:

```
so that no hidden number can be found by subtraction.
```

Después:

```
so that no hidden number can be found by subtraction from the total of its row or column.
```

Hay un solo cambio: antes del punto se han añadido las palabras `from the total of its row or column`. La línea de la versión de este archivo ya la hemos cambiado hoy, así que no la tocamos otra vez. Guardamos el archivo.

## Versión 0.3

El tiempo de llegada, la clase de urgencia y los tramos de línea están listos: los resultados 1 y 2 del pliego de condiciones están completos [1].

| Resultado | Qué | Dónde |
|---|---|---|
| 1 | los edificios residenciales con su distancia, su intervalo, sus viviendas, su tiempo de llegada y su clase | `output/buildings.gpkg`, capa `buildings_urgency` |
| 2 | los tramos de línea con las casas cercanas, el tiempo más largo y la clase | `output/sections.gpkg`, capa `line_sections` |

**Cambio: el registro de cambios.** Abrimos en VS Code `linereach/CHANGELOG.md`.

*Para qué.* Una versión es una entrada en el registro de cambios: el número, la fecha y lo que la herramienta sabe hacer ahora.

*Dónde.* Arriba del archivo, entre la línea del título `# Changelog` y la entrada de la versión 0.2. En el registro, lo nuevo va arriba. Ponemos el cursor al principio de la línea `## 0.2, …` y pegamos delante tres líneas nuevas: el título de la entrada, una línea vacía y un párrafo. Después del párrafo, una línea vacía. La entrada de la versión 0.2 y todo lo que hay debajo no lo tocamos.

Antes, el comienzo del archivo:

```markdown
# Changelog

## 0.2, 25 December 2026
```

Después:

```markdown
# Changelog

## 0.3, 27 December 2026

The third version. It is not a release. Travel time from the nearest fire station of the responsible service for every residential building, by day and by night; the urgency class of every building from the urgency matrix, a settings file whose values are our choice; the lines cut into sections, each with the buildings and dwellings near it, the longest travel time among them and the most urgent class. Outputs 1 and 2 of the specification are complete.

## 0.2, 25 December 2026
```

La fecha del título es el día en que se termina la versión; la escribimos en inglés, en nuestro caso `27 December 2026`. La entrada dice que la versión 0.3 todavía no es una publicación, y lo que contiene: el tiempo de llegada de día y de noche, la clase de urgencia según una matriz de un archivo de ajustes, cuyos valores son elección nuestra, y los tramos de línea con sus casas, sus viviendas, el tiempo más largo y la clase más urgente. Los resultados 1 y 2 del pliego de condiciones están completos. Guardamos el archivo.

**Cambio: la descripción de la herramienta.** Abrimos en VS Code `linereach/README.md`.

*Para qué.* La descripción es lo primero que lee quien abre la carpeta de la herramienta. En su apartado `Status` está escrito qué versión está lista y qué sabe hacer. Junto con la entrada del registro de cambios, actualizamos también esta.

*Dónde.* Al final del archivo, el apartado `## Status`. Tiene un solo párrafo, y lo sustituimos entero. El título del apartado y todo lo que hay encima no lo tocamos.

Antes, en nuestro caso:

```markdown
Version 0.2 is complete (25 December 2026, `CHANGELOG.md`): the distance and band of every residential building as one Processing algorithm with a run report, in QGIS 3.44 and 4.x. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

Después:

```markdown
Version 0.3 is complete (27 December 2026, `CHANGELOG.md`): distance, band, travel time and urgency class for every residential building, and line sections with the buildings near them. The next versions are in `docs/ROADMAP.md`. There is no release yet.
```

La fecha la escribimos nosotros, la misma que en el registro de cambios. Guardamos el archivo.

La constante `TOOL_VERSION` del módulo del algoritmo hoy no la tocamos: va al informe de ejecución del algoritmo «Distance to power lines», y el propio algoritmo del panel de Processing no ha cambiado; el tiempo, la urgencia y los tramos todavía los calculan los scripts de la carpeta de trabajo.

**Lo anotamos en el historial.** En el terminal de VS Code, desde la carpeta `linereach`, miramos primero qué ha cambiado:

```
git status
```

En la respuesta tiene que haber ocho archivos. Siete modificados: `CHANGELOG.md`, `README.md`, `config/road_speeds.csv`, `docs/ASSUMPTIONS.md`, `docs/SPEC.md`, `linereach_core.py` y `tests/test_core.py`. Y uno nuevo: `config/urgency_matrix.csv`. Si en la lista hay otro archivo o falta alguno, primero averiguamos por qué. La orden `git diff` muestra los propios cambios línea a línea: las líneas quitadas, con un menos, y las nuevas, con un más. Las cotejamos con los bloques «Antes» y «Después» de esta lección.

Después, lo anotamos y lo publicamos:

```
git add config/road_speeds.csv config/urgency_matrix.csv linereach_core.py tests/test_core.py docs/ASSUMPTIONS.md docs/SPEC.md CHANGELOG.md README.md
git commit -m "Version 0.3: urgency matrix and urgency class in the core; pedestrian streets; buildings joined to the nearest node a station reaches"
git push
```

El script de urgencia y el script de tiempos de los edificios corregido están en la carpeta de trabajo `linereach_lena`, que no es un repositorio; llegarán a la carpeta de la herramienta cuando se conviertan en algoritmos.

## Dato curioso

Diez minutos, el límite de nuestro primer intervalo de tiempo, no es una cifra casual para los bomberos. El servicio de bomberos del Ayuntamiento de Madrid, en su carta de servicios, se compromete a llegar a los avisos urgentes en menos de 10 minutos en el 75 % de los casos y a mantener un tiempo medio de unos siete minutos y medio; en 2023, la media fue de 6,48 minutos [8]. Es el tiempo desde que se envía el vehículo hasta que llega, en una gran ciudad con un parque en cada distrito. En Lena, solo la carretera, sin el tiempo de salida y sin nieve, lleva 12 minutos para la mediana de las casas.

## Secretos del programador

**Arregla la regla, no el síntoma.** Las nueve casas sin carretera parecían la falta de una clase en el archivo. Añadimos la clase y aparecieron otras siete casas. El síntoma se mudó; la causa se quedó. Cuando un arreglo desplaza el error a un sitio vecino, hay que buscar un paso más adentro.

**Antes de un cambio, una foto del «antes».** El diccionario `before` costó una línea, y sin él no habríamos sabido ni de las siete casas nuevas ni de los 66 tiempos que han cambiado.

**Una decisión sin fórmula, a una tabla, y la tabla, a un archivo.** La matriz de urgencia se podía haber escondido en el código con una cadena de `if`. En un archivo de ajustes se ve entera, la puede cambiar quien use la herramienta, y cada casilla tiene su columna «de dónde».

**La regla de ocultación, antes del `print`.** El script imprime los totales pasando por `cells_to_hide`. Así un número pequeño no llega ni a la consola, ni a una captura de pantalla, ni a un informe, ni siquiera por despiste.

**Una comprobación que no cuesta nada.** Los tramos son la misma línea. Por lo tanto, la distancia al tramo más cercano tiene que coincidir con la distancia ya anotada. Estas coincidencias «por construcción» son las pruebas más baratas: una línea dentro del bucle.

## Términos nuevos

| Término | Qué significa |
|---|---|
| clase de urgencia, `urgency` | un número de 1 (la primera) a 5: con qué urgencia hay que mirar una casa o un tramo |
| matriz de urgencia, archivo de urgencia | la tabla de decisión de `config/urgency_matrix.csv`: intervalo de distancia × intervalo de tiempo → clase |
| tabla de decisión | una regla escrita no con una fórmula, sino con una respuesta ya dada para cada combinación de condiciones |
| intervalo de tiempo | un rango de minutos del archivo de urgencia: el límite inferior pertenece a él, y el superior, no |
| `read_urgency`, `urgency_class` | funciones del núcleo: leer y comprobar el archivo de urgencia; la clase a partir del intervalo y de los minutos |
| `X if condición else Y` | una bifurcación en una línea |
| `continue` | en un bucle: pasar al paso siguiente sin ejecutar el resto del cuerpo |
| `any(...)` | «¿hay al menos uno?» |
| tramo de línea, `line_sections` | un trozo de línea no más largo que una longitud dada (en nuestro caso, 500 m), con las casas cercanas |
| `section_m` | ajuste del script: la longitud del tramo |
| `length($geometry)` | lenguaje de expresiones de QGIS: la longitud en el plano, en unidades del sistema de coordenadas |
| `$id` | lenguaje de expresiones de QGIS: el número del objeto en la capa |
| `highway=pedestrian` | etiqueta de OpenStreetMap: calle peatonal |
| nodo alcanzable | un nodo del grafo de carreteras al que hay camino desde un parque |

## Si algo falla

**`AttributeError: module 'linereach_core' has no attribute 'read_urgency'`**: QGIS recuerda el núcleo cargado antes de los cambios. Reinicie QGIS. O bien el núcleo no está guardado en la carpeta de la herramienta `linereach`.

**`ValueError: urgency_matrix.csv: the columns must be ['band', 'from_min', 'to_min', 'urgency_class', 'source'], found [...]`**: en la primera línea del archivo de urgencia hay una errata o un espacio de más después de una coma.

**`ValueError: urgency_matrix.csv, line 5: the time band starts at 30.0 min, expected 20.0`**: falta una línea o los límites están confundidos: cada intervalo de tiempo tiene que empezar donde terminó el anterior.

**`ValueError: urgency_matrix.csv, band 4: the last time band must have no upper boundary`**: en la última línea de un intervalo de distancia está relleno `to_min`. Déjelo vacío: dos comas seguidas.

**`FAILED (failures=1)` en la prueba `test_speeds_file`, con la línea `AssertionError: 16 != 17`**: la línea `pedestrian` no está añadida al archivo de velocidades, o el archivo no está guardado.

**`ModuleNotFoundError: No module named 'linereach_qgis'`**: en la consola no se ha ejecutado la línea `sys.path.append(str(tool_folder))`, o el módulo de la capa QGIS no está en la carpeta de la herramienta.

**El script de tiempos de los edificios vuelve a imprimir líneas `not reached`**: en el bucle por los nodos faltan las dos líneas nuevas, o están después de la línea `feature = QgsFeature(nodes.fields())`. Tienen que ser las primeras del cuerpo del bucle.

**`ValueError: the nearest section is ... m off the stored distance to the nearest line`**: la capa de tiempos de los edificios se calculó con otras líneas que las que hay ahora en el proyecto. Vuelva a ejecutar el script de distancias y los que lo siguen.

## Sus datos

**Sus calles peatonales.** Después de añadir la clase `pedestrian`, compare los tiempos «antes» y «después» con un diccionario, como nosotros. ¿Cuántos edificios han recibido tiempo, cuántos lo han perdido y en cuántos ha cambiado?

**Sus casas apartadas de las carreteras.** Mire `access_m`: cuántos edificios están a más de 100 m de su nodo y cuál es el más lejano. Abra algunos de ellos en la ortofoto: ¿qué lleva de verdad hasta la casa?

**Su matriz.** Hable de la tabla con quien vaya a usar el resultado: los límites del tiempo y las clases son decisión suya. Escriba su versión en el archivo de urgencia antes de ejecutar y ponga en la columna `source` quién lo decidió y cuándo.

**Su longitud de tramo.** Cambie `section_m` por la longitud que le venga bien a su cuadrilla y mire cómo cambia el número de tramos con casas.

## Tres preguntas para pensar

1. Añadimos la clase `pedestrian`, y nueve casas recibieron su tiempo. ¿Por qué no fue suficiente?

:::{dropdown} Respuesta
Porque la causa no estaba en la clase de carretera, sino en la regla de enganche: el edificio se unía al nodo más cercano del grafo aunque a ese nodo no se pudiera llegar. Con las calles peatonales llegaron al grafo nuevos trozos sueltos, y para otros siete edificios el nodo más cercano pasó a estar en uno de ellos. Hubo que corregir la regla: unir al nodo más cercano al que llega un parque.
:::

2. ¿Por qué la matriz de urgencia está en un archivo de ajustes con la marca `our choice`, y no escrita como una fórmula en el código?

:::{dropdown} Respuesta
Porque es una decisión, no una medida: ni la normativa ni la ciencia dicen qué es más urgente, una casa a 8 metros y a 6 minutos o una casa a 40 metros y a 25 minutos. La decisión tiene que estar a la vista, con la indicación de quién la ha tomado, y quien use la herramienta tiene que poder escribir la suya sin tocar el programa. Y la robustez de la respuesta frente a esa elección se comprueba aparte, recalculando con otros límites.
:::

3. El script ha ocultado el número de edificios no solo en la clase con menos de cinco, sino también en la vecina. ¿Para qué?

:::{dropdown} Respuesta
El número total de edificios se conoce, y las demás clases están impresas. Si se oculta una sola casilla, su valor se saca restando. Por eso, mientras en una fila haya exactamente una casilla oculta, la regla del núcleo oculta otra, la menor de las mostradas. La suma de las dos ocultas se puede saber; cada número por separado, no.
:::

## Tres ejercicios

1. ¿Cuántos tramos de línea pertenecen a las tres clases más urgentes, de la primera a la tercera? Cuéntelos en la capa de tramos, en la consola.

:::{dropdown} Respuesta
En los tramos sin casas la clase está vacía, así que primero comprobamos que la haya.

```python
sum(1 for s in sections_layer.getFeatures() if s["urgency"] is not None and s["urgency"] <= 3)
```

```
82
```

82 tramos: 23 de las dos clases más urgentes juntas y 59 de la tercera.
:::

2. Una casa está a 25,0 metros justos de una línea. ¿En qué intervalo de distancia quedará? Compruébelo con la función del núcleo.

:::{dropdown} Respuesta
El límite inferior pertenece al intervalo, y el superior, no: 25,0 m es el comienzo del tercer intervalo.

```python
core.band_for_distance(25.0, core.read_bands(tool_folder / "config" / "distance_bands.csv"))
```

```
3
```
:::

3. Cuente con un diccionario en cuántos edificios de la capa de urgencia de los edificios la línea más cercana es del mapa de la BTN y en cuántos, del mapa de OpenStreetMap.

:::{dropdown} Respuesta
Un recuento con diccionario: `get` devuelve el número que había, o cero si la clave todavía no existe.

```python
counts = {}
```

```python
for f in result.getFeatures():
    counts[f["line_source"]] = counts.get(f["line_source"], 0) + 1

```

Después de la última línea del bucle pulsamos **Enter** otra vez, en la línea vacía.

```python
counts
```

```
{'OSM': 1939, 'BTN': 2244}
```

En 2244 edificios la línea más cercana es del mapa de la BTN, y en 1939, del mapa de OpenStreetMap; en total, 4183.
:::

## Notas y fuentes

1. LineReach: pliego de condiciones `docs/SPEC.md` (entrada «Urgency matrix», cálculo, resultados 1 y 2, apartado de los números pequeños), plan de versiones `docs/ROADMAP.md`, reglas de comprobación `CHECKS.md` (comprobación «Robustness»), supuestos `docs/ASSUMPTIONS.md`, A6 y A7. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registro en OSF, plan de análisis: apartado 13 (análisis exploratorios: el tiempo de llegada por intervalos de distancia y las clases de urgencia de la herramienta para Lena y Cabrales), apartado 15 (el estudio no elabora una clasificación de los elementos de la red por su vulnerabilidad; los resultados por edificios se quedan en manos de quien usa la herramienta). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. Dirección General del Catastro, INSPIRE Buildings, Lena, edición del 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
4. Instituto Geográfico Nacional, BTN, tema «Energia», edición del 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
5. OpenStreetMap, descarga de Geofabrik para Asturias, datos hasta el 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
6. OpenStreetMap Wiki, Tag:highway=pedestrian: calle peatonal. <https://wiki.openstreetmap.org/wiki/Tag:highway%3Dpedestrian>
7. Las respuestas las obtuvimos el 27.12.2026: la consola y los scripts, en QGIS 4.4.0 (macOS); las pruebas, con el Python de QGIS 4.4.0 en el terminal de VS Code.
8. Ayuntamiento de Madrid, «Carta de Servicios de Bomberos 2024», datos de 2023: tiempo medio de respuesta a los avisos urgentes, 6,48 min; compromiso: menos de 10 minutos en el 75 % de los avisos urgentes, con una media de 7,5 minutos (tiempo desde el envío de los recursos hasta la llegada). <https://madrid.es/UnidadesDescentralizadas/Calidad/CARTAS%20SERVICIOS/SistemaCartasServicio/05%20CS_Bomberos/DEFINITIVA/ficheros/Folleto-CSBomberos2024.pdf> (consultado el 27.12.2026).
