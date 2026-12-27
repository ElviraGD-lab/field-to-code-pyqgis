---
title: "Tres mapas, seis direcciones"
---

## Dónde lo dejamos

En el archivo de líneas hay tres mapas del mismo terreno, Lena y la zona de 1 km a su alrededor: la BTN (57 líneas, 221,8 km), OpenStreetMap (132 líneas, 231,0 km) y el mapa regional de IDEAS 1:5000 (381 líneas, 252,5 km). Dos de ellos, la BTN y OpenStreetMap, ya los hemos comparado. Cada línea de un mapa la marcamos con puntos cada 5 metros, para cada punto buscamos con el índice espacial la distancia a la línea más cercana del otro mapa, y contamos la proporción de puntos a menos de 5 y de 10 metros. Salió así: en el 83,0 % de la longitud de las líneas de la BTN hay una línea de OpenStreetMap a no más de 5 metros, y en el 86,9 %, a no más de 10; en sentido contrario, el 80,2 % y el 84,4 %.

El mapa de IDEAS todavía no lo hemos comparado con nada. Hoy comparamos los tres mapas entre sí, cada uno con los otros dos, y escribimos esa comparación en un script, para que la herramienta pueda repetirla para cualquier municipio.

Los archivos y las capas de la lección:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| `output/lines.gpkg` | **archivo de líneas** | archivo de resultados: las líneas de la zona, una capa por fuente |
| capas `lines_btn`, `lines_osm`, `lines_ideas` | **capa de líneas BTN**, **capa de líneas OSM**, **capa de líneas IDEAS** | las líneas de los tres mapas en la zona de 1 km |
| `scripts/05_06_compare_lines.py` | **script de comparación de mapas** | script nuevo: compara los tres mapas, cada uno con los otros dos |

## Preparación: tres capas

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [4]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hacen falta las tres capas de líneas: `lines_btn`, `lines_osm`, `lines_ideas`.

**Si falta alguna capa**, ejecutamos el script que la hace, el script de líneas BTN, el script de líneas OSM o el script de líneas IDEAS (este necesita internet), y guardamos el proyecto.

Tomamos las capas por su nombre. `mapLayersByName` responde con una lista de las capas que tienen ese nombre, y `[0]` toma la primera:

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
lines_ideas = QgsProject.instance().mapLayersByName("lines_ideas")[0]
```

Comprobamos el número de líneas y el sistema de referencia de coordenadas:

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm, lines_ideas]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830'), ('lines_ideas', 381, 'EPSG:25830')]
```

Y la longitud de cada mapa en kilómetros, redondeada a décimas (`round(número, 1)`):

```python
[round(sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000, 1) for layer in [lines_btn, lines_osm, lines_ideas]]
```

```
[221.8, 231.0, 252.5]
```

Las tres están en EPSG:25830, en metros. IDEAS tiene el triple de líneas que OpenStreetMap, pero su longitud es solo 21 km mayor: sus líneas son, de media, más cortas.

## Qué queremos saber

Hasta qué punto coinciden los tres mapas entre sí, cada uno con los otros dos.

¿Por qué no basta una sola cifra por pareja de mapas? Porque la pregunta «hay cerca una línea del otro mapa» no es simétrica. Tomemos dos mapas, A y B. Si A tiene una línea que B no tiene, en la dirección «de A a B» sus puntos se quedarán sin pareja, y en la dirección «de B a A» sencillamente no aparecerá: B no tiene puntos donde no tiene líneas. Por eso cada pareja la calculamos en los dos sentidos.

```text
                      to BTN       to OSM       to IDEAS
      from BTN          -          BTN->OSM     BTN->IDEAS
      from OSM       OSM->BTN         -         OSM->IDEAS
      from IDEAS    IDEAS->BTN   IDEAS->OSM         -

3 maps x 2 others = 6 directions; a map is not compared with itself
```

Tres mapas, cada uno con otros dos: seis direcciones. Para cada una, la proporción de puntos a menos de 5 y a menos de 10 metros, y cuántos kilómetros de línea se han quedado sin pareja a más de 10 metros. Las tolerancias de 5 y 10 metros están escritas en el plan del LineReach study [1].

Las preguntas de la lección son tres:

1. Cómo escribir una sola función que compare cualquier pareja de mapas.
2. Cómo recorrer las seis direcciones sin reescribir el código seis veces.
3. Cómo comprobar que la función general calcula lo mismo que calculábamos antes y que sus cifras son correctas.

El código nuevo pertenece a la capa de QGIS: trabaja con capas y con geometría. Al final de la lección irá al script de comparación de mapas.

La comprobación de la lección: la dirección BTN → OpenStreetMap da los mismos 83,0 % y 86,9 %, y una cifra nueva, BTN → IDEAS a 10 m o menos, coincide con una segunda vía, con un buffer y un recorte.

## Datos de partida

No hay datos nuevos: trabajamos con las capas de líneas BTN (edición del 26.06.2026), OSM (datos hasta el 13.12.2026) e IDEAS (vuelo de 2003) del archivo de líneas, todas en EPSG:25830. Las atribuciones de las fuentes: «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»; «© OpenStreetMap contributors», <https://www.openstreetmap.org/copyright>; «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)».

## La idea de la lección

```text
three layers  ->  points every 5 m  ->  one function for any pair  ->  6 directions  ->  table
  BTN              BTN points            nearest_distances(          BTN->OSM ...      within 5 m
  OSM              OSM points               points, lines)           ...               within 10 m
  IDEAS            IDEAS points                                       IDEAS->OSM        beyond 10 m, km
```

El método de comparación es el mismo que con dos mapas. Lo nuevo de la lección es una sola cosa: un código que no sabe de antemano qué mapas compara. Se le dan los mapas, y los compara.

## Pieza 1. Los mapas en un diccionario

Las tres capas tienen tres nombres: `lines_btn`, `lines_osm`, `lines_ideas`. Para recorrerlas con un bucle, las reunimos en un diccionario. La clave es el nombre corto del mapa, y el valor, la propia capa:

```python
layers = {"BTN": lines_btn, "OSM": lines_osm, "IDEAS": lines_ideas}
```

El valor de un diccionario puede ser cualquier cosa, no solo un número o un texto. Aquí los valores son capas de QGIS. Con la clave obtenemos la capa y le preguntamos lo que queramos:

```python
layers["IDEAS"].featureCount()
```

```
381
```

`list(diccionario)` da la lista de las claves, en el orden en que las escribimos:

```python
list(layers)
```

```
['BTN', 'OSM', 'IDEAS']
```

El bucle `for name in layers:` recorrerá esos tres nombres uno tras otro.

**En pocas palabras:** el diccionario `layers` une el nombre corto de cada mapa con su capa; a partir de aquí, todo el código trabaja con los nombres `"BTN"`, `"OSM"`, `"IDEAS"`.

## Pieza 2. Los puntos de cada mapa

Los puntos cada 5 metros los pone la herramienta de Processing `native:pointsalonglines` [2]:

| Campo de la herramienta | Qué ponemos en él |
|---|---|
| `INPUT` | la capa de líneas |
| `DISTANCE` | 5: el paso entre puntos en metros |
| `OUTPUT` | `"memory:"`: el resultado se queda en memoria, sin archivo |

Cada punto representa 5 metros de su línea, así que la proporción de puntos es la proporción de longitud. Los puntos les hacen falta a los tres mapas. Creamos un diccionario vacío y lo llenamos con un bucle:

```python
points = {}
```

```python
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {"INPUT": layers[name], "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

Después de la última línea pulsamos **Enter** otra vez, en una línea vacía. El bucle llama tres veces a la herramienta, para `"BTN"`, `"OSM"` e `"IDEAS"`, y cada vez guarda la capa de puntos en el diccionario `points` con el mismo nombre.

Cuántos puntos tiene cada mapa:

```python
{name: points[name].featureCount() for name in points}
```

```
{'BTN': 44396, 'OSM': 46258, 'IDEAS': 50693}
```

Esta línea es un diccionario montado igual que una lista entre corchetes: «para cada nombre de `points`, el par nombre: número de puntos». La diferencia con la lista son las llaves y los dos puntos entre la clave y el valor.

Comprobamos una cifra a mano: 221 848 metros de líneas de la BTN, con un punto cada 5 metros, dan unos 221 848 / 5 ≈ 44 370 puntos. Han salido 44 396: la diferencia de unas decenas se acumula en los extremos de las líneas, porque cada una de las 57 líneas tiene un punto justo al comienzo y un último tramo incompleto.

## Pieza 3. Una función para cualquier pareja de mapas

Con dos mapas escribimos una función de distancia más corta que usaba un índice construido de antemano con el nombre `index`. Una función así solo sabe comparar con el mapa con el que se construyó ese índice. Con tres mapas hace falta una función a la que se le pueda dar cualquier pareja: los puntos de un mapa y las líneas de otro.

```python
def nearest_distances(points_layer, lines_layer):
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances
```

| Línea | Qué hace |
|---|---|
| `def nearest_distances(points_layer, lines_layer):` | la función «distancias más cortas»; se le dan dos capas: desde qué puntos medir y hasta qué líneas |
| `index = QgsSpatialIndex(..., flags=...FlagStoreFeatureGeometries)` | un índice espacial de las líneas de la segunda capa: un catálogo de cajas alrededor de las líneas, junto con las propias geometrías |
| `distances = []` | una lista vacía para las respuestas |
| `for point in points_layer.getFeatures():` | para cada punto de la primera capa |
| `ids = index.nearestNeighbor(point.geometry(), 1)` | los números de las líneas más cercanas; normalmente uno, con distancias iguales, varios |
| `distances.append(min([...]))` | la distancia a cada una de esas líneas; la menor, al final de la lista |
| `return distances` | la función responde con una lista: una distancia por punto, en metros |

Lo principal de esta función: todo lo que necesita lo recibe entre paréntesis. El índice lo construye ella misma, una vez en cada llamada, con las líneas que se le han dado. Por eso la misma función compara la BTN con OpenStreetMap, OpenStreetMap con IDEAS y cualquier otra pareja.

```text
nearest_distances(points["BTN"], layers["OSM"])
                  ^ from where    ^ to which lines

inside:  index of OSM lines  ->  for every BTN point: nearest OSM line  ->  list of 44396 distances
```

Probamos la función con una pareja conocida. Los puntos de la BTN, las líneas de OpenStreetMap:

```python
btn_to_osm = nearest_distances(points["BTN"], layers["OSM"])
```

```python
len(btn_to_osm)
```

```
44396
```

Una distancia por cada punto de la BTN. Ahora, las proporciones. La función de la proporción, «qué parte de las distancias no supera el límite»:

```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

| Línea | Qué hace |
|---|---|
| `def share_within(distances, limit):` | la función «proporción dentro del límite»: una lista de distancias y un límite en metros |
| `near = [d for d in distances if d <= limit]` | solo las distancias que no superan el límite |
| `return len(near) / len(distances)` | su proporción sobre el total |

```python
share_within(btn_to_osm, 5), share_within(btn_to_osm, 10)
```

```
(0.8304802234435534, 0.8688395350932516)
```

83,0 % y 86,9 %: las mismas cifras de antes, cuando la función solo conocía una pareja de mapas. La función general calcula bien.

**En pocas palabras:** `nearest_distances(puntos, líneas)` construye un índice de las líneas y responde con una lista de las distancias de cada punto a la línea más cercana. Funciona con cualquier pareja de capas.

## Pieza 4. Seis direcciones

### La lista de direcciones

Una dirección es una pareja de nombres: desde dónde y hasta dónde. Obtenemos todas las parejas con dos bucles, uno dentro del otro, y saltamos las parejas de un mapa consigo mismo:

```python
directions = []
```

```python
for name in layers:
    for other in layers:
        if name != other:
            directions.append((name, other))
```

Cómo funciona:

```text
name = "BTN"    other = "BTN"   -> same map, skipped
                other = "OSM"   -> ("BTN", "OSM")
                other = "IDEAS" -> ("BTN", "IDEAS")
name = "OSM"    other = "BTN"   -> ("OSM", "BTN")
                other = "OSM"   -> same map, skipped
                other = "IDEAS" -> ("OSM", "IDEAS")
name = "IDEAS"  ...             -> ("IDEAS", "BTN"), ("IDEAS", "OSM")
```

El signo `!=` significa «distinto de». `(name, other)` entre paréntesis es una **tupla** (tuple): varios valores reunidos en uno, como un par de coordenadas. Ya hemos visto tuplas en las respuestas de la consola, por ejemplo `(36870, 38573)`.

```python
len(directions)
```

```
6
```

```python
directions
```

```
[('BTN', 'OSM'), ('BTN', 'IDEAS'), ('OSM', 'BTN'), ('OSM', 'IDEAS'), ('IDEAS', 'BTN'), ('IDEAS', 'OSM')]
```

Seis parejas, como en el esquema.

### Las distancias de cada dirección

Creamos un diccionario para los resultados:

```python
results = {}
```

Y recorremos todas las direcciones:

```python
for name, other in directions:
    distances = nearest_distances(points[name], layers[other])
    results[f"{name} -> {other}"] = distances
```

`for name, other in directions:` reparte cada pareja en dos nombres a la vez: en la primera vuelta, `name` recibe `"BTN"`, y `other`, `"OSM"`. La clave del diccionario es un texto como `"BTN -> OSM"`, que monta la f-string.

Seis llamadas a la función, cada una con su índice y decenas de miles de puntos. Esperamos a que vuelva a aparecer el indicador `>>>`.

### La tabla

Imprimimos las proporciones de cada dirección:

```python
for key in results:
    distances = results[key]
    print(f"{key:14} within 5 m {share_within(distances, 5):.1%}   within 10 m {share_within(distances, 10):.1%}")
```

```
BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%
BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%
OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%
OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%
IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%
IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%
```

Dos notaciones nuevas dentro de la f-string:

| Notación | Qué hace |
|---|---|
| `{key:14}` | el texto ocupa 14 caracteres, y lo que falta se rellena con espacios; así las columnas quedan alineadas |
| `{...:.1%}` | el número se imprime como porcentaje con una cifra decimal: 0,8688 → `86.9%` |

Y los kilómetros que se han quedado sin pareja a más de 10 metros. Cada uno de esos puntos son 5 metros de línea:

```python
for key in results:
    distances = results[key]
    far_km = len([d for d in distances if d > 10]) * 5 / 1000
    print(f"{key:14} beyond 10 m {far_km:.1f} km")
```

```
BTN -> OSM     beyond 10 m 29.1 km
BTN -> IDEAS   beyond 10 m 40.0 km
OSM -> BTN     beyond 10 m 36.1 km
OSM -> IDEAS   beyond 10 m 51.8 km
IDEAS -> BTN   beyond 10 m 69.5 km
IDEAS -> OSM   beyond 10 m 73.8 km
```

Lo reunimos todo en una tabla:

| Dirección | ≤ 5 m | ≤ 10 m | sin pareja a más de 10 m |
|---|---|---|---|
| BTN → OSM | 83,0 % | 86,9 % | 29,1 km |
| BTN → IDEAS | 77,1 % | 82,0 % | 40,0 km |
| OSM → BTN | 80,2 % | 84,4 % | 36,1 km |
| OSM → IDEAS | 70,8 % | 77,6 % | 51,8 km |
| IDEAS → BTN | 68,1 % | 72,6 % | 69,5 km |
| IDEAS → OSM | 64,8 % | 70,9 % | 73,8 km |

Qué se ve:

- **Los que mejor coinciden son la BTN y OpenStreetMap**: el 84–87 % a 10 metros o menos, en los dos sentidos.
- **IDEAS coincide peor con los demás, y de forma asimétrica.** De la BTN a IDEAS, el 82,0 %, y de IDEAS a la BTN, solo el 72,6 %. Así que IDEAS tiene muchas líneas que no están en la BTN: 69,5 km. Y líneas de la BTN que no están en IDEAS hay menos: 40,0 km.
- **Por qué es así no se puede decir con estas cifras.** La tabla solo dice dónde no coinciden los mapas, no quién tiene razón. El mapa de IDEAS está dibujado con el vuelo de 2003, y los otros dos son ediciones de 2026: una línea construida después de 2003 solo está en los mapas nuevos, y una desmontada desde entonces puede seguir solo en IDEAS. Además, los mapas recogen partes distintas de la red: IDEAS no conoce la tensión y puede incluir líneas de pueblo sobre postes; así está anotado en los supuestos de la herramienta, en el repositorio de LineReach [3]. Cuál de las causas actúa se comprueba en la ortofoto, con una muestra de los sitios donde los mapas no coinciden.

Y una salvedad sobre la propia tabla: el borde de la zona. Los tres mapas están recortados por la misma zona de 1 km. Una línea que va justo por el borde puede quedar dentro de la zona en un mapa y unos metros fuera en otro. Entonces sus puntos se quedan sin pareja aunque la línea esté en los dos mapas, y por eso las proporciones de la tabla pueden estar subestimadas. Cuánto, no lo hemos estimado para Lena; cómo estimarlo se explica más abajo, en el apartado sobre los datos propios.

Son cifras exploratorias de Lena: según el plan del LineReach study, no cuentan como prueba [1].

**En pocas palabras:** dos bucles anidados dan seis direcciones; la misma función calcula las distancias de cada una; la coincidencia no es simétrica, así que cada pareja se calcula en los dos sentidos.

## Comprobamos el resultado por una segunda vía

**Una cifra conocida.** La función general, dentro del bucle, tiene que dar para BTN → OpenStreetMap la misma lista que la llamada suelta de la pieza 3:

```python
results["BTN -> OSM"] == btn_to_osm
```

```
True
```

Las 44 396 distancias coinciden.

**Una cifra nueva, por otro camino.** Tomamos BTN → IDEAS a 10 metros o menos, el 82,0 %, y lo calculamos sin puntos. Construimos alrededor de las líneas de IDEAS una franja de 10 metros (un buffer), recortamos con ella las líneas de la BTN y comparamos la longitud de lo recortado con la longitud de todas las líneas de la BTN.

| Herramienta | Qué hace | Campos |
|---|---|---|
| `native:buffer` | una franja de la anchura indicada alrededor de las líneas | `DISTANCE`: 10 m; `SEGMENTS`: 30, cuántos segmentos por cuarto de circunferencia en los redondeos; `DISSOLVE`: `True`, fundirlo todo en una sola franja |
| `native:clip` | deja de las líneas solo las partes dentro de la franja | `INPUT`: qué cortamos; `OVERLAY`: con qué cortamos |

```python
near_ideas = processing.run("native:buffer", {"INPUT": lines_ideas, "DISTANCE": 10, "SEGMENTS": 30, "DISSOLVE": True, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
btn_near_ideas = processing.run("native:clip", {"INPUT": lines_btn, "OVERLAY": near_ideas, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
near_km = sum(feature.geometry().length() for feature in btn_near_ideas.getFeatures()) / 1000
```

```python
total_km = sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000
```

```python
near_km, total_km, near_km / total_km
```

```
(181.84530525200176, 221.84793353212825, 0.8196844674492617)
```

181,8 km de 221,8: el 82,0 %. Con los puntos también salió el 82,0 %. Los métodos son distintos: uno cuenta puntos, y el otro corta las líneas con una franja. La respuesta es la misma.

## Al archivo del script

Reunimos la comparación en un script. Qué tiene respecto a la consola:

- **Los nombres de las capas, en un diccionario al principio del script**, junto al paso de 5 metros, las tolerancias de 5 y 10 metros y el sistema de referencia de coordenadas. Todo lo que se puede cambiar está arriba.
- **La comprobación de la entrada:** el proyecto tiene que conocer cada capa, y cada una tiene que estar en EPSG:25830. Si no, el script se detiene y dice qué falla.
- **La comprobación del resultado:** cada dirección tiene tantas distancias como puntos tiene el mapa desde el que se ha medido.
- **Una línea por dirección:** la proporción a 5 y a 10 metros y los kilómetros sin pareja.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` con el nombre `05_06_compare_lines.py`. Es el **script de comparación de mapas**, y así lo llamaremos hasta el final del libro.

```python
# Do the three maps of power lines agree? For each map, the share of its length
# that has a line of another map within 5 m and within 10 m, inside the 1 km zone.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers lines_btn, lines_osm and lines_ideas in the project.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer


def nearest_distances(points_layer: QgsVectorLayer, lines_layer: QgsVectorLayer) -> list[float]:
    """Distance in metres from every point of points_layer to the nearest line of lines_layer."""
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances


def share_within(distances: list[float], limit: float) -> float:
    """Share of the distances that are not larger than limit."""
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)


# Take the data
layer_names = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
step_m = 5                  # one point every 5 m of line: each point stands for 5 m
tolerances_m = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
target_crs = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()

# Check the input
layers = {}
for name in layer_names:
    found = project.mapLayersByName(layer_names[name])
    if not found:
        raise ValueError(f"the project has no layer {layer_names[name]}: run the script that makes it first")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{layer_names[name]} is in {found[0].crs().authid()}, expected {target_crs}")
    layers[name] = found[0]

# Calculate
points = {}
for name in layers:
    points[name] = processing.run("native:pointsalonglines", {
        "INPUT": layers[name],
        "DISTANCE": step_m,
        "OUTPUT": "memory:",
    })["OUTPUT"]
    km = sum(feature.geometry().length() for feature in layers[name].getFeatures()) / 1000
    print(f"{name}: {layers[name].featureCount()} lines, {km:.1f} km, {points[name].featureCount()} points")

results = {}
for name in layers:
    for other in layers:
        if name != other:
            results[f"{name} -> {other}"] = nearest_distances(points[name], layers[other])

# Check the result
for key in results:
    name = key.split(" -> ")[0]
    if len(results[key]) != points[name].featureCount():
        raise ValueError(f"{key}: {len(results[key])} distances for {points[name].featureCount()} points")

print("share of the length of the first map that has a line of the second map nearby:")
for key in results:
    shares = [share_within(results[key], limit) for limit in tolerances_m]
    far_km = len([d for d in results[key] if d > max(tolerances_m)]) * step_m / 1000
    print(f"  {key:14} within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}   beyond {max(tolerances_m)} m {far_km:.1f} km")
```

Lo nuevo respecto a la consola, línea a línea:

| Línea | Qué hace |
|---|---|
| `-> list[float]` y `: QgsVectorLayer` en la función | anotaciones de tipo: qué recibe la función y con qué responde; no influyen en el funcionamiento, pero ayudan a quien lo lee |
| `"""Distance in metres ..."""` | la descripción de la función: la primera línea debajo de `def` |
| `layer_names = {"BTN": "lines_btn", ...}` | un diccionario «nombre corto → nombre de la capa en el proyecto» |
| `found = project.mapLayersByName(...)` | la lista de las capas con ese nombre; vacía si la capa no existe |
| `if not found:` | la lista está vacía: no hay capa, nos detenemos con un mensaje claro |
| `results[f"{name} -> {other}"] = ...` | los dos bucles llenan directamente los resultados, sin una lista de direcciones aparte |
| `name = key.split(" -> ")[0]` | de la clave `"BTN -> OSM"` tomamos el primer mapa: `split` corta el texto por `" -> "`, y `[0]` toma el primer trozo |
| `if len(results[key]) != points[name].featureCount():` | no hay tantas distancias como puntos: algo ha ido mal, nos detenemos |
| `shares = [share_within(results[key], limit) for limit in tolerances_m]` | las proporciones para cada tolerancia de la lista: `[proporción a 5 m, proporción a 10 m]` |
| `max(tolerances_m)` | la mayor tolerancia, 10 m: más allá de ella, «sin pareja» |
| `within {tolerances_m[0]} m`, `beyond {max(tolerances_m)} m` en la línea de impresión | los rótulos salen de la misma lista de tolerancias que las proporciones: si cambiamos la tolerancia arriba, cambia también el rótulo |

## Lo ejecutamos

En el editor, con el script de comparación de mapas abierto, pulsamos **Run Script**. Durante un rato la consola se queda callada, y después imprime:

```
BTN: 57 lines, 221.8 km, 44396 points
OSM: 132 lines, 231.0 km, 46258 points
IDEAS: 381 lines, 252.5 km, 50693 points
share of the length of the first map that has a line of the second map nearby:
  BTN -> OSM     within 5 m 83.0%   within 10 m 86.9%   beyond 10 m 29.1 km
  BTN -> IDEAS   within 5 m 77.1%   within 10 m 82.0%   beyond 10 m 40.0 km
  OSM -> BTN     within 5 m 80.2%   within 10 m 84.4%   beyond 10 m 36.1 km
  OSM -> IDEAS   within 5 m 70.8%   within 10 m 77.6%   beyond 10 m 51.8 km
  IDEAS -> BTN   within 5 m 68.1%   within 10 m 72.6%   beyond 10 m 69.5 km
  IDEAS -> OSM   within 5 m 64.8%   within 10 m 70.9%   beyond 10 m 73.8 km
```

Las mismas cifras que en la consola. El script no guarda nada en un archivo: responde a una pregunta, no hace una capa.

## Dato curioso

Los tres mapas de Lena están dibujados en momentos distintos. IDEAS 1:5000, con el vuelo de 2003 [5]; la BTN, con la edición de junio de 2026; OpenStreetMap, con datos hasta el 13 de diciembre de 2026. Entre el vuelo de IDEAS y las ediciones de los otros dos mapas hay 23 años: en ese tiempo una línea se puede construir, trasladar, soterrar o desmontar del todo. Por eso, que los mapas no coincidan no siempre es un error de uno de ellos. A veces son simplemente fechas distintas, y los dos mapas tienen razón, cada uno en su fecha.

## Secretos del programador

**Todo lo que necesita, la función lo recibe entre paréntesis.** La primera función de distancia más corta tomaba el índice de fuera, y no podía comparar con otro mapa. La nueva recibe las dos capas como argumentos y funciona con cualquier pareja. Si una función necesita algo, es mejor dárselo de forma explícita que confiar en que fuera haya un nombre con lo que hace falta.

**Las cosas parecidas, en un diccionario, no en nombres sueltos.** Mientras las capas se llamaban `lines_btn`, `lines_osm`, `lines_ideas`, cada pareja habría que escribirla a mano. En un diccionario las recorre un bucle, y un cuarto mapa se añade con una línea.

**Después de generalizar, primero la respuesta antigua.** La función general tiene que repetir primero lo que ya se calculó con otro código: 83,0 % y 86,9 %. Solo después se puede confiar en sus cifras nuevas.

**Los ajustes, arriba del script.** El paso, las tolerancias, el sistema de referencia de coordenadas y los nombres de las capas están al principio. Para probar una tolerancia de 25 metros no hay que buscarla en el código: cambiamos el número en la lista `tolerances_m`, y los rótulos de las líneas de impresión cambian con él.

## Términos nuevos

| Término | Qué significa |
|---|---|
| dirección de la comparación | desde qué mapa medimos y hasta cuál: «BTN → OSM» no es lo mismo que «OSM → BTN» |
| diccionario de capas | un diccionario en el que la clave es el nombre corto del mapa, y el valor, la propia capa de QGIS |
| tupla (tuple) | varios valores reunidos en uno, entre paréntesis: `("BTN", "OSM")` |
| `for a, b in lista_de_parejas:` | un bucle que reparte cada pareja en dos nombres a la vez |
| `{clave: valor for ... in ...}` | un diccionario montado igual que una lista entre corchetes |
| `{texto:14}` en una f-string | imprimir el texto con una anchura de 14 caracteres |
| `{número:.1%}` en una f-string | imprimir una proporción como porcentaje con una cifra decimal |

## Si algo falla

**Las capas se han dado a la función en el orden contrario, y no hay error.** La función `nearest_distances` espera primero los puntos y después las líneas. Si se confunden, Python no se detiene: medirá desde cada línea de OpenStreetMap hasta el punto de la BTN más cercano.

```python
wrong = nearest_distances(layers["OSM"], points["BTN"])
```

```python
len(wrong)
```

```
132
```

132 distancias: una por línea, no por punto. Habrá cifras, pero responden a otra pregunta. De aquí la regla: comprobar que hay tantas distancias como puntos. En el script, esa comprobación está en el apartado `# Check the result`.

**El script se detiene: `ValueError: the project has no layer lines_ideas: run the script that makes it first`.** En el proyecto falta una de las tres capas. Ejecutamos el script que la hace (para IDEAS hace falta internet), guardamos el proyecto y volvemos a ejecutar el script de comparación de mapas.

**Después de `def` o de `for`, la consola muestra `...` y no pasa nada.** La consola espera el final del bloque. Pulsamos **Enter** en una línea vacía.

## Sus datos

El script de comparación de mapas no sabe que se trata de Lena: toma las tres capas de líneas del proyecto. Si sus tres capas se han hecho para su municipio con los mismos scripts, el script de comparación funciona sin cambios.

Con sus datos, compruebe **el borde de la zona**. Los tres mapas están recortados por la misma zona de 1 km. Una línea que va justo por el borde de la zona puede quedar dentro en un mapa y unos metros fuera en otro, y sus puntos se quedarán sin pareja aunque la línea esté en los dos mapas. Para ver cuánto se pierde así, recorte el segundo mapa con una zona 10 metros más ancha (un buffer de 10 m alrededor de la zona) y compare las proporciones. Si casi no han cambiado, el borde de la zona no influye en su resultado.

## Tres preguntas para pensar

1. ¿Por qué BTN → IDEAS da el 82,0 %, y IDEAS → BTN, solo el 72,6 %, si se trata de la misma pareja de mapas?

:::{dropdown} Respuesta
Las direcciones responden a preguntas distintas. «BTN → IDEAS» pregunta si junto a cada línea de la BTN hay una línea de IDEAS; «IDEAS → BTN», si junto a cada línea de IDEAS hay una línea de la BTN. IDEAS tiene más líneas que no están en la BTN (69,5 km) que al revés (40,0 km), y por eso la segunda cifra es más baja.
:::

2. ¿Para qué necesita la función `nearest_distances` las capas entre paréntesis, si la primera función de distancia más corta funcionaba sin ellas?

:::{dropdown} Respuesta
La primera función tomaba de fuera un índice ya hecho, construido con un solo mapa, OpenStreetMap. Con otro mapa no podía comparar. La nueva recibe las dos capas y construye ella misma el índice con las líneas que se le dan, así que funciona con cualquiera de las seis parejas.
:::

3. La coincidencia del 86,9 % entre la BTN y OpenStreetMap, ¿es la precisión de los mapas?

:::{dropdown} Respuesta
No. Es la proporción de longitud en la que dos mapas dibujan la línea en el mismo sitio con una tolerancia de 10 metros. La coincidencia no dice dónde está de verdad la línea: dos mapas pueden equivocarse juntos, y también pueden no coincidir porque están dibujados en momentos distintos. Dónde está la verdad lo muestra la ortofoto.
:::

## Tres ejercicios

1. Imprima, para las seis direcciones, la proporción a 25 metros o menos.

:::{dropdown} Respuesta
```python
for key in results:
    print(f"{key:14} within 25 m {share_within(results[key], 25):.1%}")
```

```
BTN -> OSM     within 25 m 89.1%
BTN -> IDEAS   within 25 m 87.7%
OSM -> BTN     within 25 m 88.1%
OSM -> IDEAS   within 25 m 84.2%
IDEAS -> BTN   within 25 m 78.7%
IDEAS -> OSM   within 25 m 76.6%
```

Entre 10 y 25 metros, la proporción sube otros 2,2–6,6 puntos porcentuales: parte de las líneas está dibujada en los dos mapas con un desplazamiento de más de 10 metros.
:::

2. Calcule la mediana de las distancias (el valor del medio cuando se ordenan de menor a mayor) para las direcciones BTN → IDEAS, OSM → IDEAS y BTN → OSM. Pista: `sorted` y el número del medio, `len(lista) // 2`; el signo `//` hace la división entera.

:::{dropdown} Respuesta
```python
sorted(results["BTN -> IDEAS"])[len(results["BTN -> IDEAS"]) // 2], sorted(results["OSM -> IDEAS"])[len(results["OSM -> IDEAS"]) // 2], sorted(results["BTN -> OSM"])[len(results["BTN -> OSM"]) // 2]
```

```
(1.372448236808397, 1.9510469066682419, 1.163193763858169)
```

1,4, 2,0 y 1,2 metros. En la mitad de los puntos, la línea del otro mapa está a menos de dos metros: donde los mapas coinciden, coinciden muy bien.
:::

3. Cuente con un diccionario cuántas líneas de IDEAS hay de cada valor del campo `TIPO`.

:::{dropdown} Respuesta
```python
tipo_counts = {}
```

```python
for feature in lines_ideas.getFeatures():
    tipo = feature["TIPO"]
    tipo_counts[tipo] = tipo_counts.get(tipo, 0) + 1
```

```python
tipo_counts
```

```
{'Línea eléctrica': 381}
```

Un solo valor para las 381 líneas: IDEAS no tiene clase de tensión, así que no se puede comparar por clases.
:::

## Notas y fuentes

1. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026), plan de análisis, apartado 8.3 (puntos cada 5 m, tolerancias de 5 y 10 m, en los dos sentidos); apartado 10: Lena, municipio exploratorio; Cabrales, municipio de comprobación. <https://doi.org/10.17605/OSF.IO/2CF6X>
2. QGIS User Guide 4.4, Processing algorithms: Points along geometry (Vector geometry), Buffer (Vector geometry), Clip (Vector overlay). <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoroverlay.html> (consultado el 17.12.2026).
3. LineReach, supuestos de la herramienta en el repositorio de LineReach, A4 «Not every mapped line is overhead». <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. Las respuestas del código las obtuvimos el 17.12.2026 en QGIS 4.4.0 (macOS) con las capas del archivo de líneas: la BTN de la edición del 26.06.2026, el extracto de OpenStreetMap con datos hasta el 13.12.2026 y las líneas de IDEAS 1:5000 (vuelo de 2003), leídas del servicio el 14.12.2026.
5. IDEAS, servicio «Servicios e Instalaciones», capa 6 «Líneas eléctricas»: descripción, año del vuelo 2003. <https://sig.asturias.es/servicios/rest/services/ServiciosInstalaciones/MapServer/6> (consultado el 14.12.2026).
