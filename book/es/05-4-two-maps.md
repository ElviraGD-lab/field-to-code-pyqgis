---
title: "¿Coinciden dos mapas?"
---

## Dónde lo dejamos

En el archivo de líneas hay tres mapas del mismo terreno. Hoy nos hacen falta dos, aquellos con los que calcula la herramienta: las líneas de la BTN (57 objetos, 221,8 km) y las líneas de OpenStreetMap (132 objetos, 231,0 km).

Las longitudes son casi iguales: una diferencia de 9 kilómetros sobre 230. Dan ganas de decir que los mapas coinciden. Pero la suma de las longitudes no lo demuestra. Imaginemos dos mapas, cada uno con 100 kilómetros de líneas, en los que ninguna línea de uno pasa por donde pasan las del otro. Las sumas son iguales, y los mapas no tienen nada en común.

Por tanto, no hay que comparar sumas, sino sitios: aquí, en un mapa, hay una línea; ¿la hay en este mismo sitio en el otro?

Los archivos y las capas de la lección. Hoy no hay archivos nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| `output/lines.gpkg` | **archivo de líneas** | archivo de resultados: las líneas de la zona, una capa por fuente |
| capa `lines_btn` | **capa de líneas BTN** | las líneas de la BTN en la zona de 1 km |
| capa `lines_osm` | **capa de líneas OSM** | las líneas de OpenStreetMap en la zona de 1 km |
| `docs/ASSUMPTIONS.md` | **supuestos** | documento de la carpeta de la herramienta; hoy precisamos en él el A3 |

## Preparación: las dos capas en el proyecto

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [5]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta `lines_btn` y `lines_osm`.

**Si falta alguna de las dos capas**, ejecutamos el script que la crea, el script de líneas BTN o el script de líneas OSM, y guardamos el proyecto.

Tomamos las dos capas por su nombre:

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

`mapLayersByName` responde con una lista de las capas que tienen ese nombre, y `[0]` toma la primera de la lista. Comprobamos que las dos capas están en su sitio y las dos en metros:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

57 y 132 líneas, los dos mapas en EPSG:25830. Esto es importante: todo lo que medimos hoy son distancias, y una distancia solo tiene sentido en metros.

## Qué queremos saber

Hasta qué punto coinciden los dos mapas entre sí, sitio por sitio. Es la primera pregunta del LineReach study.

Primero veamos en qué pueden diferenciarse dos mapas de una misma línea. Hay dos casos.

**Primer caso: la línea está en los dos mapas, pero dibujada de forma un poco distinta.** Los dos mapas los dibujaron personas distintas a partir de imágenes distintas. Una misma línea quedará en ellos casi igual, pero no punto por punto:

```text
BTN   ────────────────────────────────────────────
OSM   ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─     2-3 m apart: the same line
```

No es un error, sino la imprecisión normal de un mapa. Estos mapas los consideramos coincidentes.

**Segundo caso: la línea solo está en uno de los mapas.**

```text
BTN   ────────────────────────────────────────────

OSM   (no line here at all)
```

Aquí los mapas discrepan de verdad. Uno de ellos conoce la línea, y el otro, no.

Nos hace falta un número que distinga el primer caso del segundo. Tomaremos este: **qué parte de la longitud de las líneas de un mapa tiene cerca una línea del otro mapa**. La palabra «cerca» habrá que definirla con exactitud, con un número de metros. De ese número nos ocuparemos en la primera pieza.

El método no nos lo inventamos hoy: está escrito en el plan del LineReach study de antemano [1].

Las preguntas de la lección son cuatro:

1. Qué significa «cerca»: cuántos metros son y por qué.
2. Cómo recorrer una línea y preguntar por cada uno de sus sitios.
3. Cómo hallar la distancia desde un sitio de un mapa hasta la línea más cercana del otro.
4. Cómo asegurarnos de que hemos calculado bien.

El código nuevo pertenece a la capa de QGIS: trabaja con geometría.

La comprobación de la lección:
- la proporción que obtengamos con nuestra cuenta coincide con la proporción calculada de una forma completamente distinta, con herramientas de QGIS;
- el número de sitios por los que hemos preguntado cuadra con la longitud de las líneas.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Líneas de la BTN en la zona de 1 km | capa de líneas BTN | BTN, edición del 26.06.2026 | EPSG:25830 | archivo de líneas, ya en el proyecto de QGIS |
| Líneas de OpenStreetMap en la zona de 1 km | capa de líneas OSM | datos hasta el 13.12.2026 | EPSG:25830 | archivo de líneas, ya en el proyecto de QGIS |

Hoy no hay que descargar nada: las dos capas las hemos hecho nosotros. Las atribuciones de las fuentes: «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»; «© OpenStreetMap contributors», <https://www.openstreetmap.org/copyright>.

## La idea de la lección

```text
1. lines of BTN                       ──────────────────────────
                                              |
2. a point every 5 m                  ●────●────●────●────●────●
                                              |
3. for every point: how far is             ●
   the nearest line of OSM?                |  3.2 m
                                      ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─   OSM
                                              |
4. a list of distances                [3.2, 3.0, 2.8, 41.5, 44.0, ...]
                                              |
5. how many of them are within        within 5 m:  ... points
   5 m? within 10 m?                  within 10 m: ... points
                                              |
6. the share of the length            ... % of BTN has an OSM line nearby
```

Después, lo mismo en sentido contrario: recorremos las líneas de OpenStreetMap y preguntamos por la BTN. Y al final, una comprobación por otra vía.

## Pieza 1. Qué significa «cerca»

En esta pieza no hay código. Hay que ponerse de acuerdo en un número.

Si los dos mapas fueran perfectos, una misma línea quedaría en ellos punto por punto, y «cerca» significaría «a cero metros». Pero los mapas son imprecisos, y la propia BTN dice cuánto. En su especificación está anotada la precisión de posición de los puntos claramente identificables: un error cuadrático medio de 3 metros y un máximo de 5 metros [3]. Para las líneas no hay una cifra propia, así que tomamos esta como referencia: una línea del mapa BTN puede estar varios metros desplazada respecto a la real, y 5 metros es una primera tolerancia razonable.

De aquí sale el primer número: **5 metros**. Si una línea de OpenStreetMap pasa a no más de 5 metros de una línea de la BTN, esa discrepancia se puede explicar entera por la imprecisión de la BTN. Lo más probable es que sea la misma línea.

Pero OpenStreetMap tiene su propia imprecisión, y nadie la ha declarado. Por eso tomamos también un segundo número, el doble: **10 metros**. Perdona el error de los dos mapas a la vez.

Un número así se llama **tolerancia** (tolerance): una discrepancia dentro de ella la consideramos coincidencia.

```text
distance from a place on BTN to the nearest line of OSM:

0 m            5 m            10 m
|--------------|--------------|------------------------------------------>
|  within 5 m  |
|        within 10 m          |
                              |  farther than 10 m: here OSM has no such line
```

Fijémonos: lo que cae en 5 metros cae también en 10. Por eso el número para 10 metros nunca es menor que el número para 5.

Las dos tolerancias están escritas en el plan del LineReach study [1], y las dos salen de la precisión de la BTN; no se han ajustado al resultado. Es importante: si la tolerancia se ajusta mirando el resultado, es fácil elegir la que lo deja más bonito.

Decimos también lo que esto no resuelve. Cuando se registró el plan, ya conocíamos las proporciones de coincidencia con estas dos tolerancias por un cálculo de prueba en Lena. Está anotado en el diario de registro del LineReach study [6]: así llamamos al archivo `docs/OSF-LOG.md` del repositorio de LineReach, donde apuntamos por fechas las desviaciones respecto al plan registrado, las decisiones y las notas sobre él. Ese diario lo llevamos nosotros para nuestro estudio registrado; quien repite el trabajo con sus propios datos no lo necesita. También por esta razón la comparación de mapas en Lena es exploratoria.

**En pocas palabras:** para nosotros, «cerca» significa «a no más de 5 metros» y «a no más de 10 metros». Calculamos para las dos.

## Pieza 2. La línea se convierte en puntos

Una línea es algo continuo: tiene infinitos sitios. No se puede preguntar por cada uno. Por eso hacemos como en el replanteo de un trazado: ponemos estacas a distancias iguales y preguntamos por cada estaca.

Tomamos un paso de 5 metros: también está escrito en el plan [1]. Así, cada estaca responde de sus 5 metros de línea.

Los puntos a lo largo de las líneas los pone la herramienta `native:pointsalonglines` [2]. Tiene tres campos:

| Campo de la herramienta | Qué escribimos |
|---|---|
| `INPUT` | la capa de líneas |
| `DISTANCE` | el paso entre los puntos, en las unidades de la capa; para nosotros, metros |
| `OUTPUT` | dónde escribir el resultado; `"memory:"`, en memoria |

```python
points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

Ha salido una capa nueva, que ya no es de líneas, sino de puntos. ¿Cuántos hay?

```python
points_btn.featureCount(), points_btn.crs().authid()
```

```
(44396, 'EPSG:25830')
```

44 396 puntos, en el mismo sistema de referencia de coordenadas. Antes de fiarnos de este número, miramos en una sola línea que la herramienta ha hecho justo lo que creemos.

Tomamos la primera línea de la capa:

```python
first_line = next(lines_btn.getFeatures())
```

```python
first_line["id"], first_line.geometry().length()
```

```
(87970023, 492.687646094109)
```

El número de la línea en la BTN es 87970023, y su longitud, 492,7 metros.

Ahora buscamos los puntos que están justo en esta línea. ¿Cómo reconocerlos? Miramos qué campos tienen los puntos:

```python
points_btn.fields().names()
```

```
['fid', 'id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta', 'distance', 'angle']
```

Los diez primeros campos ya los hemos visto: son los campos de la línea de la BTN. La herramienta se los ha copiado a cada punto. Por tanto, cada punto recuerda el número de su línea en el campo `id` y su clase de tensión en el campo `tensi_0710`. Los dos últimos campos son nuevos:

| Campo | Qué contiene |
|---|---|
| `distance` | cuántos metros hay desde el principio de la línea hasta este punto |
| `angle` | en qué dirección va la línea en este sitio; hoy no nos hace falta |

Reunimos en una lista los puntos cuyo número de línea es el mismo que el de la primera línea:

```python
on_first_line = [feature for feature in points_btn.getFeatures() if feature["id"] == first_line["id"]]
```

Se lee así: recorre todos los puntos de la capa y mete en la lista aquellos cuyo campo `id` es igual al número de la primera línea.

```python
len(on_first_line)
```

```
99
```

En la primera línea hay 99 puntos. ¿Dónde están? Miramos el campo `distance` de los cuatro primeros. La notación `[:4]` toma de la lista los cuatro primeros elementos:

```python
[feature["distance"] for feature in on_first_line[:4]]
```

```
[0.0, 5.0, 10.0, 15.0]
```

Y el del último. La notación `[-1]` toma el último elemento de la lista:

```python
on_first_line[-1]["distance"]
```

```
490.0
```

El primer punto está justo al principio de la línea, en cero. Después, cada 5 metros: 5, 10, 15. El último, a 490 metros. Lo dibujamos:

```text
start of the line                                                  end of the line
   |                                                                      |
   ●─────●─────●─────●─────●───── ... ─────●─────●─────●──────────────────|
   0     5     10    15    20             480   485   490              492.7 m

   |<--->|                                             |<---------------->|
     5 m                                                the tail, 2.7 m:
                                                        no point of its own
```

De 490 al final de la línea quedan 2,7 metros. Es menos que el paso, y ese tramo final no ha recibido un punto propio.

¿Cuántos puntos tiene que haber en una línea de 492,7 metros? Dividimos la longitud por el paso: 492,7 / 5 = 98,5. Pasos enteros, 98. Y hay un punto más al principio, en cero. En total, 99. Lo comprobamos con código. `int` descarta la parte decimal de un número:

```python
int(first_line.geometry().length() / 5) + 1
```

```
99
```

Cuadra con lo que ha dado la herramienta.

Ahora comprobamos toda la capa. Si cada punto responde de 5 metros, 44 396 puntos son aproximadamente estos kilómetros:

```python
points_btn.featureCount() * 5 / 1000
```

```
221.98
```

Y la longitud real de todas las líneas de la BTN:

```python
sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```
221.84793353212825
```

221,98 frente a 221,85: una diferencia de 130 metros en 222 kilómetros. Se acumula en los extremos de las líneas: cada una de las 57 líneas tiene un punto justo al principio y un tramo final sin punto. Para nuestra cuenta son seis centésimas por ciento.

**En pocas palabras:** la capa `points_btn` son las líneas de la BTN estaquilladas cada 5 metros. Un punto responde de 5 metros de línea. Por eso la proporción de puntos es la proporción de la longitud.

## Pieza 3. Un punto: a qué distancia está la línea más cercana del otro mapa

Tomamos el primer punto de la primera línea y le damos un nombre propio, para no perderlo:

```python
first_point = on_first_line[0]
```

```python
first_point["id"], first_point["distance"]
```

```
(87970023, 0.0)
```

Es un punto de la línea 87970023, a cero metros de su principio.

La pregunta para él: ¿a qué distancia de este sitio está la línea de OpenStreetMap más cercana? No sabemos de antemano cuál de las 132 líneas es la más cercana. Por eso preguntamos la distancia a cada una y elegimos la menor.

La distancia entre dos geometrías la da el método `distance`. La distancia de un punto a una línea es la distancia al sitio más cercano de esa línea, en línea recta:

```text
                 a line of OSM
      ──────────────────────────────────────
                      ^
                      |   distance: the shortest way
                      |   from the point to the line
                      ●
                  the point
```

Reunimos en una lista las distancias a todas las líneas de OpenStreetMap:

```python
distances = [line.geometry().distance(first_point.geometry()) for line in lines_osm.getFeatures()]
```

Se lee así: para cada línea de la capa de OpenStreetMap, toma su geometría y pregunta la distancia a la geometría de nuestro punto.

```python
len(distances)
```

```
132
```

132 distancias: una por cada línea. Miramos las tres más pequeñas. `sorted` ordena los números de menor a mayor, y `[:3]` toma los tres primeros:

```python
sorted(distances)[:3]
```

```
[33.10699808435468, 35.60179272843346, 36.938571251590005]
```

Las tres líneas de OpenStreetMap más cercanas están a 33, 36 y 37 metros del punto. La menor la da `min`:

```python
min(distances)
```

```
33.10699808435468
```

```text
      ────────────────────────────────    a line of OSM, 36.9 m away

      ────────────────────────────────    a line of OSM, 33.1 m away   <- the nearest
                  ^
                  |  33.1 m
                  ●═══════════════════    BTN, line 87970023
             first_point
                  |
                  v  35.6 m
      ────────────────────────────────    a line of OSM, 35.6 m away
```

La respuesta para este punto: la línea de OpenStreetMap más cercana está a 33,1 metros. Es más de 10 metros. En este sitio, la BTN tiene una línea, y en OpenStreetMap esa línea no está: hay otras, en las cercanías, pero no esta.

Para comparar, tomamos otro punto, el último de la capa. Primero metemos todos los puntos de la capa en una lista normal; nos hará falta más adelante:

```python
all_points = list(points_btn.getFeatures())
```

```python
len(all_points)
```

```
44396
```

```python
last_point = all_points[-1]
```

```python
last_point["id"], last_point["distance"]
```

```
(250127638, 25680.0)
```

Este punto está en otra línea, la número 250127638, a 25 680 metros de su principio. La misma pregunta para él. El nombre `distances` lo usamos de nuevo: la lista anterior ya no nos hace falta.

```python
distances = [line.geometry().distance(last_point.geometry()) for line in lines_osm.getFeatures()]
```

```python
sorted(distances)[:3]
```

```
[0.39085866896311283, 586.3726964277272, 943.6870536771212]
```

```python
min(distances)
```

```
0.39085866896311283
```

Aquí la situación es otra: una línea de OpenStreetMap pasa a 39 centímetros del punto, y la siguiente, a 586 metros. Es el primer caso del principio de la lección: una misma línea en los dos mapas, dibujada casi igual.

| Punto | Línea de OpenStreetMap más cercana | A no más de 5 m | A no más de 10 m |
|---|---|---|---|
| `first_point` | 33,1 m | no | no |
| `last_point` | 0,39 m | sí | sí |

**En pocas palabras:** para un punto, medimos la distancia a cada línea del otro mapa y tomamos la menor. Un número por punto.

## Pieza 4. Todos los puntos: la lista de distancias

Ahora hacemos lo mismo con los 44 396 puntos. Para cada uno obtendremos un número, la distancia a la línea de OpenStreetMap más cercana, y meteremos esos números en una lista.

¿Cuántas distancias habrá que medir? Hay 44 396 puntos y 132 líneas:

```python
len(all_points) * lines_osm.featureCount()
```

```
5860272
```

Casi seis millones. El ordenador puede con ello, pero no al instante: tarda entre medio minuto y un minuto, según el ordenador.

Para no leer de nuevo la capa de líneas para cada punto, sacamos una sola vez las geometrías de las líneas de OpenStreetMap y las metemos en una lista:

```python
osm_geometries = [line.geometry() for line in lines_osm.getFeatures()]
```

```python
len(osm_geometries)
```

```
132
```

Creamos una lista vacía para las respuestas. El nombre dice lo que contiene: la distancia a la línea más cercana, en metros.

```python
nearest_m = []
```

Ahora, el bucle. En él está exactamente lo que hicimos para un punto, solo que para todos, uno tras otro. Son tres líneas; después de la última pulsamos **Enter** otra vez, en una línea vacía.

```python
for point in all_points:
    distances = [geometry.distance(point.geometry()) for geometry in osm_geometries]
    nearest_m.append(min(distances))
```

| Línea | Qué hace |
|---|---|
| `for point in all_points:` | tomamos los puntos de uno en uno; el punto actual se llama `point` |
| `distances = [...]` | las distancias de este punto a cada una de las 132 líneas de OpenStreetMap |
| `nearest_m.append(min(distances))` | la menor de ellas la ponemos al final de la lista de respuestas |

La consola se quedará callada y calculará. Esperamos a que vuelva a aparecer el indicador `>>>`.

Comprobamos que la lista ha salido como tiene que ser:

```python
len(nearest_m)
```

```
44396
```

Hay tantas respuestas como puntos. El orden de la lista es el mismo que el de los puntos: el primer número corresponde al primer punto, y el último, al último. La respuesta para esos dos puntos ya la sabemos; la cotejamos:

```python
nearest_m[0], nearest_m[-1]
```

```
(33.10699808435468, 0.39085866896311283)
```

33,1 metros y 0,39 metros: las mismas cifras de la pieza 3. El bucle calcula lo mismo que calculamos a mano.

Y la dispersión:

```python
min(nearest_m), max(nearest_m)
```

```
(2.4707970111333404e-08, 1203.015797053462)
```

El primer número está escrito con `e-08`: es 0,000000025 metros, es decir, cero. En algún sitio, las líneas de los dos mapas coinciden exactamente. El segundo número: hay un sitio de la BTN desde el que la línea de OpenStreetMap más cercana está a 1203 metros.

**En pocas palabras:** `nearest_m` es una lista de 44 396 números. Cada uno dice a qué distancia de una estaca de la BTN está la línea de OpenStreetMap más cercana.

## Pieza 5. Contamos con la lista

La parte más larga ya ha pasado. Ahora tenemos una lista, y le podemos hacer preguntas sin volver a calcular distancias.

¿Cuántos puntos caen dentro de la tolerancia de 5 metros? Reunimos en una lista las distancias que no pasan de 5 y preguntamos su longitud. La letra `d` es una distancia de la lista:

```python
within_5 = len([d for d in nearest_m if d <= 5])
```

Lo mismo para 10 metros:

```python
within_10 = len([d for d in nearest_m if d <= 10])
```

```python
within_5, within_10
```

```
(36870, 38573)
```

En 36 870 puntos de 44 396, la línea de OpenStreetMap está a no más de 5 metros. En 38 573, a no más de 10. El segundo número es mayor que el primero, como tiene que ser.

Lo pasamos a proporciones: dividimos por el número de todos los puntos.

```python
within_5 / len(nearest_m), within_10 / len(nearest_m)
```

```
(0.8304802234435534, 0.8688395350932516)
```

0,830 y 0,869, es decir, el 83,0 % y el 86,9 %.

Lo decimos con palabras, entero, porque en esta frase es fácil liarse:

> El 86,9 % de la longitud de las líneas de la BTN tiene una línea de OpenStreetMap a no más de 10 metros.

Y al revés: el 13,1 % de la longitud de las líneas de la BTN no tiene una línea así cerca. ¿Cuántos kilómetros son? Los puntos fuera de la tolerancia son todos menos los que han entrado; cada uno responde de 5 metros:

```python
(len(nearest_m) - within_10) * 5 / 1000
```

```
29.115
```

29 kilómetros de líneas que están en la BTN y que en esos sitios no están en OpenStreetMap.

Miramos la lista con más amplitud: hacemos la misma pregunta para varias distancias a la vez. El bucle imprime la distancia y el número de puntos a no más de ella:

```python
for limit in [1, 5, 10, 25, 100, 1000]:
    print(limit, len([d for d in nearest_m if d <= limit]))
```

```
1 19910
5 36870
10 38573
25 39568
100 40413
1000 44105
```

Las mismas cifras en una tabla, con las proporciones (el número de puntos dividido por 44 396):

| A no más de | Puntos | Proporción de la longitud de la BTN |
|---|---|---|
| 1 m | 19 910 | 44,8 % |
| 5 m | 36 870 | 83,0 % |
| 10 m | 38 573 | 86,9 % |
| 25 m | 39 568 | 89,1 % |
| 100 m | 40 413 | 91,0 % |
| 1000 m | 44 105 | 99,3 % |

En esta tabla se ve lo principal.

Hasta 5 metros, la proporción crece deprisa: del 44,8 % al 83,0 %. Es el primer caso: una misma línea, dibujada de forma un poco distinta.

De 5 a 10 metros, el aumento es pequeño: 38 573 − 36 870 = 1703 puntos de 44 396, es decir, 3,8 puntos porcentuales. Y a partir de ahí la proporción casi no se mueve: de 10 a 25 metros aumenta 2,2 puntos, y de 25 a 100, otros 1,9.

¿Qué significa? Si los mapas discreparan por un desplazamiento, con una tolerancia algo mayor «coincidirían». No es lo que pasa. Ese 13 % de la longitud que no entra en 10 metros, en su mayoría tampoco entra en 100. Es el segundo caso: ahí las líneas no están desplazadas; en OpenStreetMap, sencillamente, no están.

**En pocas palabras:** el 83,0 % de la longitud de las líneas de la BTN queda confirmado por el mapa de OpenStreetMap a 5 metros, y el 86,9 %, a 10 metros. El resto son, sobre todo, líneas que no están en absoluto en OpenStreetMap.

## Pieza 6. En sentido contrario

Hemos recorrido las líneas de la BTN y hemos preguntado: ¿hay OpenStreetMap cerca? Pero se puede ir al revés: por las líneas de OpenStreetMap, preguntando por la BTN. Es otra pregunta, y su respuesta es otra. Por qué, se ve con un ejemplo pequeño:

```text
BTN    ════════════════════════════         one line

OSM    ────────────────────────────         the same line, 1 m away
OSM                     ───────────────────────────    one more line, only on OSM


walking along BTN:  every point has a line of OSM nearby          -> 100 %
walking along OSM:  the points of the second line have no BTN     -> less than 100 %
```

Yendo por la BTN, averiguamos cuánto de lo que conoce la BTN conoce también OpenStreetMap. De la línea de más de OpenStreetMap no averiguamos nada: no la hemos recorrido. Para verla también, hay que recorrer OpenStreetMap.

Hacemos los mismos pasos desde el otro lado. Los puntos a lo largo de las líneas de OpenStreetMap:

```python
points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_osm.featureCount()
```

```
46258
```

Las geometrías de las líneas de la BTN, una sola vez:

```python
btn_geometries = [line.geometry() for line in lines_btn.getFeatures()]
```

```python
len(btn_geometries)
```

```
57
```

Una lista vacía para las respuestas, con otro nombre, para no mezclarla con la primera:

```python
nearest_back = []
```

El bucle es el mismo, solo que ahora los puntos son de OpenStreetMap, y las líneas, de la BTN. Va más deprisa: las líneas son 57, no 132.

```python
for point in points_osm.getFeatures():
    distances = [geometry.distance(point.geometry()) for geometry in btn_geometries]
    nearest_back.append(min(distances))
```

```python
len(nearest_back)
```

```
46258
```

Contamos con la lista igual que en la pieza 5:

```python
back_5 = len([d for d in nearest_back if d <= 5])
```

```python
back_10 = len([d for d in nearest_back if d <= 10])
```

```python
back_5, back_10
```

```
(37089, 39034)
```

```python
back_5 / len(nearest_back), back_10 / len(nearest_back)
```

```
(0.8017856370789918, 0.8438324181763155)
```

El 80,2 % y el 84,4 %. Y los kilómetros de líneas de OpenStreetMap junto a los que no hay BTN:

```python
(len(nearest_back) - back_10) * 5 / 1000
```

```
36.12
```

Ahora, los dos sentidos uno al lado del otro:

| Recorremos las líneas de | Preguntamos por | Puntos | A no más de 5 m | A no más de 10 m | Sin pareja a 10 m |
|---|---|---|---|---|---|
| BTN | OpenStreetMap | 44 396 | 83,0 % | 86,9 % | 29,1 km |
| OpenStreetMap | BTN | 46 258 | 80,2 % | 84,4 % | 36,1 km |

Qué dice la tabla:

- La mayor parte de los dos mapas coincide: cerca del 85 % de la longitud de cada uno queda confirmado por el otro.
- Cada mapa tiene lo suyo: 29 kilómetros solo los conoce la BTN, y 36 kilómetros, solo OpenStreetMap.
- Ningún mapa contiene entero al otro. Si se toma uno solo, se pierde una parte de las líneas.

Por eso la herramienta toma los dos mapas y calcula la línea más cercana de cualquiera de ellos. Hoy esta decisión tiene detrás un número calculado con nuestro código.

Es un cálculo exploratorio. Antes de registrar el plan ya habíamos hecho en Lena un cálculo de prueba, y por eso, en el plan del LineReach study, sus cifras no cuentan como prueba [1]. La comprobación será Cabrales: hasta entonces no abrimos sus datos.

Una salvedad, y es importante. Hemos comparado los mapas entre sí, no con el terreno. No sabemos cuál de los dos tiene razón donde discrepan: una línea puede ser real y faltar en el otro mapa, o puede haberse desmantelado hace tiempo y seguir en el primero.

## Comprobamos el resultado por una segunda vía

El 86,9 % lo hemos obtenido con nuestro bucle. Lo comprobamos de una forma en la que no hay ni puntos ni bucle: solo con herramientas de QGIS, por la longitud.

La idea es esta. Construimos alrededor de las líneas de OpenStreetMap una franja: 10 metros a cada lado. Todo lo que está dentro de la franja está, por definición, «a no más de 10 metros de una línea de OpenStreetMap». Después recortamos las líneas de la BTN por esa franja y medimos cuánta longitud ha quedado dentro.

```text
          . . . . . . . . . . . . . . . . . . . . . . . . . . .
          .            10 m above the line of OSM              .
   OSM  ─────────────────────────────────────────────────────────
          .            10 m below the line of OSM              .
          . . . . . . . . . . . . . . . . . . . . . . . . . . .

   BTN  ═════════════════════════╗        inside the strip: counted
                                 ║
                                 ╚════════════════   outside the strip: not counted
```

La franja la construye la herramienta `native:buffer`, la misma con la que construimos las zonas alrededor del límite. Uno de sus campos es nuevo:

| Campo de la herramienta | Qué escribimos |
|---|---|
| `INPUT` | la capa de líneas de OpenStreetMap |
| `DISTANCE` | 10: la anchura de la franja a cada lado, en metros |
| `SEGMENTS` | 30: con cuántos segmentos se dibuja un cuarto de circunferencia en los redondeos de los extremos |
| `DISSOLVE` | nuevo: `True` une las franjas de las 132 líneas en un solo objeto común |
| `OUTPUT` | `"memory:"` |

```python
near_osm = processing.run("native:buffer", {"INPUT": lines_osm, "DISTANCE": 10, "SEGMENTS": 30, "DISSOLVE": True, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
near_osm.featureCount()
```

```
1
```

Un objeto: todas las franjas se han unido en una sola figura.

Recortamos las líneas de la BTN por esta franja con la herramienta `native:clip`, con la que recortamos las líneas por la zona: `INPUT`, lo que recortamos; `OVERLAY`, con qué recortamos.

```python
btn_near_osm = processing.run("native:clip", {"INPUT": lines_btn, "OVERLAY": near_osm, "OUTPUT": "memory:"})["OUTPUT"]
```

La longitud de lo que ha quedado dentro de la franja y la longitud de todas las líneas de la BTN, en kilómetros:

```python
near_km = sum(feature.geometry().length() for feature in btn_near_osm.getFeatures()) / 1000
```

```python
total_km = sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```python
near_km, total_km
```

```
(192.76574594130633, 221.84793353212825)
```

De los 221,8 kilómetros de líneas de la BTN, dentro de la franja quedan 192,8. La proporción:

```python
near_km / total_km
```

```
0.8689093599936093
```

Y la longitud de lo que ha quedado fuera:

```python
total_km - near_km
```

```
29.082187590821917
```

Comparamos las dos vías:

| | Nuestro bucle por puntos | Franja y recorte |
|---|---|---|
| proporción de la BTN a no más de 10 m de OpenStreetMap | 86,88 % | 86,89 % |
| longitud de la BTN sin pareja | 29,1 km | 29,1 km |

Dos vías construidas de forma completamente distinta discrepan en una centésima de punto porcentual. Esa centésima es el precio del paso de 5 metros: con los puntos medimos la longitud a trozos, y el recorte la mide exactamente. Por tanto, el paso es lo bastante fino, y nos podemos fiar de nuestra cuenta.

## Lo vemos en el mapa

La capa `btn_near_osm` son las partes de las líneas de la BTN que quedan confirmadas por el mapa de OpenStreetMap. La ponemos en el proyecto encima de la capa de líneas BTN. Así, donde la línea de la BTN asoma por debajo, esa línea no está en OpenStreetMap.

Le damos un nombre a la capa y la añadimos al proyecto:

```python
btn_near_osm.setName("btn_near_osm_10m")
```

```python
QgsProject.instance().addMapLayer(btn_near_osm)
```

```
<QgsVectorLayer: 'btn_near_osm_10m' (memory)>
```

La consola ha respondido con la propia capa: así muestra que se ha añadido.

Ahora configuramos el aspecto. Botón derecho en la capa → **Properties… → Symbology**:

- a la capa `lines_btn` le damos color rojo y anchura 0,8;
- a la capa `btn_near_osm_10m` le damos color verde y anchura 0,8; tiene que estar en la lista de capas por encima de `lines_btn`;
- las capas `lines_osm` y `lines_ideas` las apagamos un momento con la casilla.

Lo verde son las líneas de la BTN confirmadas por el mapa de OpenStreetMap. Lo rojo que queda a la vista son esos 29 kilómetros que solo conoce la BTN.

```{figure} ../images/ch05-04-btn-without-osm.png
:alt: Mapa del proyecto de QGIS: el límite de Lena y las líneas de la BTN en dos colores: las partes verdes quedan confirmadas por el mapa de OpenStreetMap a no más de 10 metros, y las partes rojas se ven donde esa línea no está en OpenStreetMap. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa del proyecto de QGIS: el límite de Lena y las líneas de la BTN en dos colores: las partes verdes quedan confirmadas por el mapa de OpenStreetMap a no más de 10 metros, y las partes rojas se ven donde esa línea no está en OpenStreetMap. Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

La capa `btn_near_osm_10m` vive en memoria: sus objetos desaparecerán con QGIS, y en el proyecto guardado quedaría solo el nombre de la capa, sin objetos. Para evitarlo, la quitamos: botón derecho en la capa → **Remove Layer…**. Volvemos a encender `lines_osm` y `lines_ideas` y guardamos el proyecto: **Project → Save**.

## Lo anotamos en los supuestos

En el supuesto A3 tenemos la frase: la precisión de OpenStreetMap aquí no se conoce mientras no la comparemos con la BTN. Hoy la hemos comparado, y la frase se ha quedado anticuada. La sustituimos por lo que hemos medido.

Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/ASSUMPTIONS.md`, el apartado A3. Su primer párrafo es ahora así:

```markdown
BTN specification, section 4.1: root mean square error 3 m, maximum 5 m, measured on clearly identifiable points; for lines, above all in forest, the error is probably larger. The accuracy of OpenStreetMap here is not known until it is compared with BTN.
```

Lo sustituimos entero. En lugar de `<date>` escribimos el día en que calculamos:

```markdown
BTN specification, section 4.1: root mean square error 3 m, maximum 5 m, measured on clearly identifiable points; for lines, above all in forest, the error is probably larger. OpenStreetMap states no accuracy. Compared in Lena on <date>, inside the 1 km zone, with a point every 5 m of line: 83.0 % of the length of the BTN lines has an OpenStreetMap line within 5 m and 86.9 % within 10 m; 80.2 % and 84.4 % of the OpenStreetMap length has a BTN line that near. Each map has lines that the other lacks: 29 km of BTN and 36 km of OpenStreetMap have no line of the other map within 10 m. Lena is exploratory in the registered plan of the study (section 10); these figures are not a confirmatory result.
```

Arriba del archivo actualizamos la línea de la versión: `Version 0.3` y la fecha de hoy. Guardamos el archivo.

Anotamos el cambio en el historial. En el terminal de VS Code (**View → Terminal**) miramos qué ha cambiado:

```bash
git status
```

En la respuesta tiene que estar la línea `modified:   docs/ASSUMPTIONS.md`. Metemos ese archivo en el commit y hacemos el commit:

```bash
git add docs/ASSUMPTIONS.md
```

```bash
git commit -m "Assumptions: A3 with the comparison of BTN and OpenStreetMap in Lena"
```

Y lo enviamos a GitHub:

```bash
git push
```

## Dato curioso

El método de la franja no lo hemos inventado nosotros. En 1997, Michael Goodchild y Gary Hunter propusieron medir así la precisión de una línea de un mapa: construir una franja alrededor de la línea más precisa y calcular qué parte de la longitud de la línea que se comprueba cae dentro de ella [4]. Con nuestro caso hay una sola diferencia: ellos tenían un mapa «preciso» y otro «que se comprueba». Nosotros no hemos declarado preciso a ninguno de los dos, así que calculamos en los dos sentidos.

## Secretos del programador

**Primero un punto a mano, después el bucle.** Las dos cifras que obtuvimos para el primer y el último punto aparecieron después al principio y al final de la lista. Así supimos que el bucle hace lo que queríamos.

**Un cálculo largo se hace una vez y se guarda en una lista.** Las distancias tardaron un minuto en calcularse. Las preguntas a la lista ya hecha (5 metros, 10, 25, 100) se responden al instante.

**A cosas distintas, nombres distintos.** A `first_point` y `last_point` los llamamos de forma distinta que a `point`, el que recorre el bucle. Después del bucle, el nombre `point` guarda el último punto, y es muy fácil tomarlo por error en lugar del que hace falta.

**La pregunta «en los dos sentidos».** La parte de A que tiene B cerca y la parte de B que tiene A cerca son números distintos.

**La tolerancia se toma de la fuente, no del resultado.** Y se anota de dónde se ha tomado.

**Un número se comprueba con una vía construida de otra forma.** El bucle por puntos y el recorte por la franja no tienen ni una línea en común, y su respuesta es la misma.

## Términos nuevos

| Término | Qué significa |
|---|---|
| tolerance (tolerancia) | la distancia dentro de la cual consideramos coincidencia la discrepancia entre dos mapas |
| `native:pointsalonglines` | herramienta de Processing: puntos a lo largo de las líneas con un paso dado |
| campo `distance` de un punto | cuántos metros hay desde el principio de la línea hasta ese punto |
| `[:4]` | los cuatro primeros elementos de una lista |
| `sorted` | los números de una lista, de menor a mayor |
| `DISSOLVE` | campo de la herramienta `native:buffer`: unir el resultado en un solo objeto |
| franja (buffer) alrededor de la línea | todos los sitios a no más de una distancia dada de la línea |
| diario de registro (`docs/OSF-LOG.md`) | archivo del repositorio de LineReach donde apuntamos por fechas las desviaciones respecto al plan registrado del LineReach study, las decisiones y las notas sobre él |

## Si algo falla

**`IndexError: list index out of range`** en la línea de `mapLayersByName(...)[0]`. En el proyecto no hay ninguna capa con ese nombre: la lista está vacía y no tiene primer elemento. Ejecutamos el script que crea esa capa.

**La consola tarda mucho en responder después del bucle.** Es normal: seis millones de distancias tardan entre medio minuto y un minuto en calcularse. Esperamos al indicador `>>>`.

**Después del bucle, en la consola aparece `...` y no pasa nada.** La consola espera el final del bucle. Pulsamos **Enter** en una línea vacía.

**En `nearest_m` hay el doble de números que de puntos.** El bucle se ha ejecutado por segunda vez, y antes no se ha vuelto a crear la lista. Ejecutamos `nearest_m = []` y repetimos el bucle.

**Las proporciones son otras: cerca de 0,83 y 0,88 en lugar de 0,869 y 0,844.** Se ha dividido el número de puntos de un mapa por el número de puntos del otro. `within_10` se divide por `len(nearest_m)`, y `back_10`, por `len(nearest_back)`.

**Todas las distancias son enormes, miles y millones.** Una de las capas no está en metros. Comprobamos `crs().authid()` en las dos: tiene que ser `'EPSG:25830'`.

**Al abrir el proyecto, `btn_near_osm_10m` está en la lista de capas, pero sus líneas no están en el mapa.** El proyecto se guardó junto con la capa de memoria: quedó el nombre, y los objetos, no. Quitamos la capa y guardamos el proyecto.

## Sus datos

Todo lo que hemos hecho no depende de Lena: hacen falta dos capas de líneas en un mismo sistema de referencia de coordenadas en metros. Para su territorio, mire tres cosas. Cuánto se diferencian las proporciones en los dos sentidos: una diferencia grande significa que un mapa es bastante más completo que el otro. Cómo crece la proporción de 5 a 10 metros, y de ahí a 25: si casi no crece, los mapas discrepan por omisiones, no por desplazamientos. Y cuántos kilómetros conoce cada mapa en solitario: es el precio de renunciar al segundo mapa.

## Tres preguntas para pensar

1. Las sumas de las longitudes de los dos mapas son casi iguales: 221,8 y 231,0 km. ¿Por qué de ahí no se podía concluir que los mapas coinciden?

:::{dropdown} Respuesta
Una suma no dice dónde están las líneas. La BTN tiene 29 kilómetros de líneas que no están en OpenStreetMap, y OpenStreetMap, 36 kilómetros que no están en la BTN. En las sumas, esas dos cifras casi se anulan. Solo se ven comparando sitio por sitio.
:::

2. De la tolerancia de 10 metros a la de 100 metros, la proporción solo ha pasado del 86,9 % al 91,0 %. ¿Qué dice eso de la causa de la discrepancia?

:::{dropdown} Respuesta
Si la línea estuviera en los dos mapas, pero desplazada, con una tolerancia grande aparecería. Si no aparece ni a 100 metros, es que en ese sitio la línea no está en absoluto en el segundo mapa. La causa principal de la discrepancia son las omisiones, no los desplazamientos.
:::

3. Hemos encontrado sitios donde la línea está en la BTN y no en OpenStreetMap. ¿Se puede decir que ahí OpenStreetMap se equivoca?

:::{dropdown} Respuesta
No. Hemos comparado los mapas entre sí, no con el terreno. Puede que la línea sea real y no la hayan dibujado en OpenStreetMap. Puede que la línea se retirara hace tiempo y siga en la BTN. Solo se puede saber con una imagen del terreno o sobre el propio terreno.
:::

## Tres ejercicios

1. ¿Qué parte de la longitud de las líneas de OpenStreetMap tiene una línea de la BTN a no más de 25 metros? ¿Y cuántos kilómetros de líneas de OpenStreetMap no la tienen ni siquiera a 25 metros? La lista `nearest_back` ya está en la consola.

:::{dropdown} Respuesta
```python
back_25 = len([d for d in nearest_back if d <= 25])
```

```python
back_25, back_25 / len(nearest_back)
```

```
(40768, 0.8813178261057547)
```

```python
(len(nearest_back) - back_25) * 5 / 1000
```

```
27.45
```

El 88,1 % a no más de 25 metros; 27,5 km de líneas de OpenStreetMap no tienen una línea de la BTN ni siquiera a esa distancia.
:::

2. ¿Cuántas líneas de cada clase de tensión hay en la capa de líneas BTN? Cuéntelas con un diccionario: la clave, el código de la clase del campo `tensi_0710`; el valor, un contador.

:::{dropdown} Respuesta
```python
counts = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    counts[code] = counts.get(code, 0) + 1
```

```python
counts
```

```
{'01': 43, '03': 3, '02': 6, '04': 5}
```

43 + 3 + 6 + 5 = 57: todas las líneas de la capa.
:::

3. Imprima la proporción de `within_10` sobre todos los puntos en una sola línea, en porcentaje con un decimal, con una f-string.

:::{dropdown} Respuesta
```python
print(f"{within_10 / len(nearest_m) * 100:.1f} %")
```

```
86.9 %
```
:::

## Notas y fuentes

1. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026), plan de análisis, apartado 8.3 «Source agreement (RQ1)»: puntos cada 5 m, tolerancias de 5 y 10 m, en los dos sentidos; apartado 10: Lena es el municipio exploratorio, y Cabrales, el municipio de comprobación. <https://doi.org/10.17605/OSF.IO/2CF6X>
2. QGIS User Guide 4.4, Processing algorithms: Points along geometry, Buffer; Clip. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> (consultado el 15.12.2026).
3. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones»: apartado 4.1, precisión de posición de puntos claramente identificables, págs. 4–5. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf>
4. M. F. Goodchild, G. J. Hunter, «A simple positional accuracy measure for linear features», International Journal of Geographical Information Science, 11(3), 1997, págs. 299–306. <https://doi.org/10.1080/136588197242419>
5. Las respuestas del código las obtuvimos el 15.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS) con las capas del archivo de líneas: la BTN de la edición del 26.06.2026 y el extracto de OpenStreetMap con datos hasta el 13.12.2026.
6. LineReach study, diario de registro `docs/OSF-LOG.md` del repositorio de LineReach, anotación del 16 de diciembre de 2026 «prior knowledge, addition to section 10»: las proporciones de coincidencia de la BTN y OpenStreetMap con las tolerancias de 5 y 10 m se conocían por un cálculo de prueba cuando las tolerancias se escribieron en el registro. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
