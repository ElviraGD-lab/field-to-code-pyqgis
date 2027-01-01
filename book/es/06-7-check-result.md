---
title: "El resultado de la comprobación de distancias: la completitud de los mapas de líneas"
---

## Dónde lo dejamos

De los 4183 edificios residenciales de Lena elegimos 100 al azar, con una semilla anotada de antemano: 20 de cada intervalo de distancia. Cada uno de los 100 edificios lo encontramos en la ortofoto del PNOA y, a ciegas, sin ver la distancia calculada, marcamos la línea más cercana sobre apoyos metálicos. El resultado está en la capa de la muestra `check_sample` del archivo `output/checks.gpkg`. Allí, cada edificio tiene dos campos: `seen_note`, el resultado de la comprobación, uno de cinco, y `seen_distance_m`, la distancia medida en metros.

Durante la comprobación nos desviamos de la regla: solo marcamos las líneas sobre apoyos metálicos, porque un poste de madera en un pueblo no se distingue en la imagen de una farola. La desviación está anotada, con la fecha y el motivo, en las reglas de comprobación de la herramienta, `CHECKS.md`; nosotros la anotamos también en el diario de registro del LineReach study, `docs/OSF-LOG.md` [2].

Hoy comparamos lo medido con lo calculado y respondemos a tres preguntas: si la herramienta calcula bien, si los mapas de líneas coinciden con lo que se ve en la foto y, si no, qué les falta a los mapas.

Los archivos y las capas de la lección. Hay dos nombres nuevos, el script del resultado y la tabla del resultado:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `check_sample` | **capa de la muestra** | los 100 edificios de la muestra con las distancias medidas |
| capa `buildings_bands` | **capa de intervalos** | los edificios residenciales de Lena con la distancia y el intervalo calculados |
| capas `lines_btn`, `lines_osm`, `lines_ideas` | **las tres capas de líneas** | las líneas BTN, OpenStreetMap e IDEAS |
| `config/distance_bands.csv` en la carpeta de la herramienta | **archivo de intervalos** | los límites de los intervalos: 10, 25, 50 y 100 m |
| `config/checks.csv` en la carpeta de la herramienta | **archivo de comprobaciones** | los tamaños de las muestras, los umbrales y la semilla |
| `scripts/06_07_check_result.py` | **script del resultado de la comprobación** | nuevo: compara lo medido con lo calculado y guarda el resultado |
| `output/check_distances.csv` | **tabla del resultado de la comprobación** | nueva: solo las cifras totales, sin edificios concretos |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La versión 0.1 de la herramienta responde a la primera mitad: la distancia de cada edificio residencial a la línea más cercana y el intervalo de esa distancia. Antes de dar la versión por terminada, sus cifras se comprueban con una fuente independiente, como se prometió en `CHECKS.md` y en el registro del estudio LineReach study en OSF, apartado 9 [1, 2].

La comprobación de distancias va en tres pasos. La muestra está hecha. La comprobación a mano de los 100 edificios en la ortofoto está hecha. Hoy toca el tercer paso: el recuento. Su resultado es la primera cifra del estudio para el artículo, salga como salga. Lena es el municipio exploratorio, así que el resultado es exploratorio. El resultado de hoy no solo afecta a la comprobación, sino también a cómo está hecha la herramienta: mostrará qué datos le faltan y qué tiene que saber aceptar. Después vendrá el mapa de completitud de las líneas; con él, la versión 0.1 estará lista.

## Preparación: el proyecto y el núcleo

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**):

```python
project = QgsProject.instance()
```

```python
sorted(layer.name() for layer in project.mapLayers().values())
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'check_sample', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'pnoa', 'pnoa_sample', 'residential_buildings', 'zone_1km', 'zone_20km']
```

`sorted` da los nombres por orden alfabético. Nos hacen falta cinco capas: `check_sample`, `buildings_bands` y las tres capas de líneas. La capa `pnoa_sample` solo está en nuestro proyecto: son los cuadrados de la ortofoto alrededor de los edificios de la muestra, que guardamos en el disco para no esperar al servicio con cada desplazamiento del mapa. Quien haya mirado la imagen directamente desde el servicio no tiene esta capa; hoy no hace falta.

Importamos el núcleo de la herramienta: añadimos la carpeta `scripts` a la lista de carpetas donde Python busca los módulos y cargamos el módulo `linereach_core`:

```python
sys.path.append(project.homePath() + "/scripts")
```

```python
import linereach_core as core
```

Leemos los límites de los intervalos del archivo de intervalos. La función del núcleo `read_bands` comprueba ella misma el archivo: los intervalos van seguidos, sin huecos:

```python
bands = core.read_bands(Path(project.homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
[(band.band, band.from_m, band.to_m) for band in bands]
```

```
[(1, 0.0, 10.0), (2, 10.0, 25.0), (3, 25.0, 50.0), (4, 50.0, 100.0), (5, 100.0, None)]
```

Cinco intervalos: hasta 10 m, de 10 a 25, de 25 a 50, de 50 a 100 y de 100 m en adelante. El límite inferior pertenece al intervalo, y el superior, no: un edificio a 10 m justos está en el segundo intervalo. Por eso, `no_line_100m` con los 100 m anotados cae en el quinto.

## Qué queremos saber

Si la herramienta calcula bien la distancia; cuántos de los 100 edificios han resultado estar en la ortofoto en el mismo intervalo que según los mapas, con qué precisión conocemos esa proporción y si se cumple el umbral de 90 de 100; y en cuántos edificios la línea que se ve en la foto no está en los mapas.

La idea de la lección:

```
check_sample: 100 buildings, measured distance  ->  measured band
                                                         |
buildings_bands: band computed by the tool  ------------>| compare, building by building
lines_btn: distance to the nearest BTN line -> band ---->|
lines_osm, lines_ideas: the same, each map on its own -->|
                                                         v
confirmed: the measured band equals the reference band
        |
        |  count, 95 % interval (Wilson), threshold 90 of 100
        v
output/check_distances.csv: totals only, and how complete each map is
```

El esquema se lee así. Arriba a la izquierda está la capa de la muestra: cada edificio tiene una distancia medida, y de ella sale el intervalo medido. Debajo está aquello con lo que lo comparamos: el intervalo que calculó la herramienta; el intervalo según la distancia a la línea BTN más cercana; y lo mismo, por separado, para OpenStreetMap y para IDEAS. Las flechas se juntan a la derecha: edificio por edificio, ponemos el intervalo medido junto a cada uno de esos. Un edificio queda **confirmado** si los intervalos coinciden. Debajo está el recuento: cuántos confirmados, el intervalo de confianza de esa proporción y la comparación con el umbral de 90 de 100. Abajo está la tabla del resultado: solo las cifras totales y en cuántos mapas falta la línea que se ve en la foto.

Paso a paso:

1. **La regla de la comparación.** Con qué comparamos y por qué; está anotada antes de unir los datos.
2. **Lo medido y lo calculado, juntos.** El intervalo según la ortofoto, el intervalo de la herramienta y las distancias a cada mapa para cada edificio.
3. **El recuento y la precisión.** Cuántos se confirman y qué significa «70 de 100» con una muestra de 100.
4. **Qué les falta a los mapas.** El resultado por intervalos, la completitud de cada mapa y las líneas que la foto y los mapas cuentan de forma distinta.

La habilidad nueva de la lección es calcular la proporción de coincidencias y su intervalo de confianza. El código del resultado pertenece a la capa de QGIS; la fórmula del intervalo es Python puro, pero de momento está en el script del resultado de la comprobación, no en el núcleo.

La comprobación de la lección: la distancia a la BTN calculada hoy coincide con la distancia que la herramienta anotó para los edificios cuya línea más cercana es de la BTN. Así separamos el cálculo de la herramienta de los datos que recibe.

## Datos de partida

No hay datos nuevos. La capa de la muestra es nuestra medición en la ortofoto del PNOA (IGN, CC BY 4.0 scne.es). La capa de intervalos: catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026; líneas de IDEAS 1:5000, vuelo de 2003. Todo en EPSG:25830.

La lección no muestra edificios concretos: ni referencias ni sitios. Solo cifras totales.

## Pieza 1. La regla de la comparación, antes de unir

En la ortofoto solo marcamos las líneas sobre apoyos metálicos. La herramienta, en cambio, calculó la distancia a cualquier línea de los dos mapas, la BTN y OpenStreetMap, también a las líneas sobre postes de madera de los pueblos. Si se comparan directamente, un edificio junto a un poste de pueblo saldrá «no confirmado», aunque no se haya equivocado ni el mapa ni nosotros: simplemente hemos medido hasta cosas distintas.

En la evaluación de la exactitud de los mapas es una regla general: un mapa se compara con una referencia hecha según la misma definición. Los criterios con los que la referencia asigna una respuesta se llaman **diseño de respuesta** (response design), y tienen que coincidir con lo que representa el mapa [3, 4]. Además, la propia referencia puede equivocarse, y hay que decirlo junto con el resultado [5].

Por eso, antes de unir lo medido con lo calculado, anotamos en `CHECKS.md` y publicamos la regla de la comparación. Tiene cinco puntos:

- **la comparación principal**, con el intervalo de la distancia a la línea BTN más cercana. De los tres mapas, la BTN es el más cercano a lo que marcamos: tiene las líneas sobre apoyos y no tiene las redes de las calles de los pueblos;
- **la segunda comparación**, también para el informe, con el intervalo que calculó la herramienta, como estaba escrito desde el principio;
- **cada mapa por separado**, la BTN, OpenStreetMap e IDEAS, como descripción, sin umbral;
- **las posibles omisiones de los mapas**: los edificios en los que la línea de la ortofoto ha resultado estar en un intervalo más cercano que la línea más cercana de los tres mapas;
- el umbral es el mismo: menos de 90 confirmados de 100, la comprobación falla; un edificio sin medición no queda confirmado.

Abrimos `CHECKS.md` de la carpeta de la herramienta y, al final del apartado `## Changes to these rules`, añadimos tres anotaciones:

```
- **23 December 2026.** Distances: how the measured distances are compared with the computed ones, fixed and published before the two are joined. Main comparison: the measured distance of each building is set against the distance from the building to the nearest BTN line of any voltage class, computed by the tool in the same way as the other distances; a building is confirmed when both fall in the same band of `config/distance_bands.csv`. Reason: the check recorded only lines on metal pylons (entry above), and of the three line maps BTN is the closest to that scope: it maps lines on towers or poles and holds no low-voltage street networks. Accuracy assessment compares a map with a reference made under the same definition (Olofsson et al. 2014, Remote Sensing of Environment 148:42-57; Stehman and Foody 2019, Remote Sensing of Environment 231:111199). Second comparison, also reported: against the distance computed from all three maps, as the rule of 22 December 2026 states. Unchanged: `no_line_100m` counts as 100 m, a building with no measurement is not confirmed, and fewer than 90 of 100 confirmed is a failure. A building whose measured line falls in a nearer band than the nearest line of all three maps is reported as a possible gap in the maps. The reference is itself imperfect (lines identified by eye on 0.25 m imagery, by one person; Foody 2024, Geomatics 4:81-90); this is stated wherever the result is reported.
- **23 December 2026.** Correction of the entry above, before any measured distance was joined with a computed one. The second comparison is against the band the tool computed, from the distance to the nearest line of BTN or OpenStreetMap: the tool reads these two maps, and the IDEAS lines are a source of the study only (data register). "All three maps" was wrong there. The rule on possible gaps keeps all three maps: a building is reported as a possible gap when its measured line falls in a nearer band than the nearest line of BTN, OpenStreetMap and IDEAS.
- **23 December 2026.** Distances: the measured distances are also compared with each line map on its own (BTN, OpenStreetMap, IDEAS), in the same way as the main comparison, and reported as a description with no threshold. Fixed before the join.
```

La segunda anotación es una corrección de la primera. En la primera, la segunda comparación está nombrada de forma inexacta, «all three maps», aunque la herramienta lee dos mapas, la BTN y OpenStreetMap. La regla ya escrita no la reescribimos: la corrección va en una anotación aparte, con su fecha, también antes de unir los datos. La tercera anotación añade la comparación con cada mapa por separado. Guardamos el archivo y publicamos la regla, antes de la primera comparación:

```
git add CHECKS.md
git commit -m "Distance check: how measured and computed distances are compared, fixed before they are joined"
git push
```

La fecha del commit en GitHub es la prueba de que la regla de la comparación apareció antes de que uniéramos los datos.

¿Por qué tan estricto el «antes»? Si primero se mira el resultado y después se elige con qué comparar, sin querer se elegirá la comparación con más coincidencias. Una regla anotada de antemano cierra esa posibilidad. Las desviaciones del plan pasan en cualquier trabajo; son admisibles si se describen abiertamente y con su motivo [8].

**En pocas palabras:** comparamos lo que medimos con un mapa que representa lo mismo; la regla se anota antes de unir los datos.

## Pieza 2. Lo medido y lo calculado, juntos

**Qué medimos.** Tomamos la capa de la muestra y contamos los resultados. `Counter` cuenta cuántas veces aparece cada valor:

```python
sample = project.mapLayersByName("check_sample")[0]
```

```python
from collections import Counter
```

```python
Counter(f["seen_note"] for f in sample.getFeatures())
```

```
Counter({'measured': 81, 'no_line_100m': 19})
```

En 81 edificios se encontró una línea sobre apoyos metálicos a menos de 100 m, y se midió. En 19 no hay una línea así a menos de 100 m. Los tres resultados sin medición no aparecen ni una vez: cada edificio ha recibido una cifra. Ponemos las mediciones en un diccionario: la clave es la referencia catastral del edificio, y el valor, la distancia medida:

```python
measured = {f["localId"]: f["seen_distance_m"] for f in sample.getFeatures()}
```

```python
len(measured), min(measured.values()), max(measured.values())
```

```
(100, 0.5, 100.0)
```

100 edificios. El más cercano está a medio metro de la línea: los conductores pasan justo por encima o pegados. El más lejano, a 100 m: es el resultado `no_line_100m`.

Convertimos cada distancia en un intervalo con la función del núcleo `band_for_distance`:

```python
seen_band = {local_id: core.band_for_distance(distance, bands) for local_id, distance in measured.items()}
```

```python
sorted(Counter(seen_band.values()).items())
```

```
[(1, 14), (2, 9), (3, 25), (4, 33), (5, 19)]
```

Son los **intervalos medidos**: 14 edificios a menos de 10 m de una línea sobre apoyos metálicos, 9 de 10 a 25 m, y así sucesivamente.

**Qué calculó la herramienta.** De la capa de intervalos tomamos el intervalo solo de los 100 edificios de la muestra: la condición `if b["localId"] in measured` deja fuera los otros 4083:

```python
tool_band = {b["localId"]: b["band"] for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
len(tool_band), sorted(Counter(tool_band.values()).items())
```

```
(100, [(1, 20), (2, 20), (3, 20), (4, 20), (5, 20)])
```

20 de cada intervalo: así se hizo la muestra. Ya aquí se ve una diferencia: la herramienta puso 20 edificios en el primer intervalo, y en la ortofoto hay 14.

**La distancia a cada mapa.** La comparación principal es con la BTN, así que calculamos la distancia de cada edificio de la muestra a la línea BTN más cercana, y de paso a OpenStreetMap y a IDEAS. Lo hacemos igual que la herramienta calcula la distancia: un índice espacial con geometrías y `nearestNeighbor`. El diccionario `maps` son las tres capas de líneas con nombres cortos, y el diccionario `index`, un índice para cada una:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
maps = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm", "ideas"]}
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in maps.items()}
```

La función `nearest_distance` devuelve la distancia de un edificio a la línea más cercana de un mapa. El índice guarda las propias líneas, así que encuentra la más cercana por la línea real, no por su caja; la distancia de esa línea a la pared la calcula `distance`. Si el índice devuelve varias líneas a la misma distancia, `min` toma la menor. Es una sola celda de la consola, de tres líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
def nearest_distance(name, geometry):
    ids = index[name].nearestNeighbor(geometry, 1)
    return min(index[name].geometry(line_id).distance(geometry) for line_id in ids)
```

Ahora, para cada edificio y cada mapa. `map_distance` es un diccionario de diccionarios: `map_distance["btn"][referencia del edificio]` es la distancia a la BTN:

```python
map_distance = {name: {} for name in maps}
```

```python
for building in sample.getFeatures():
    for name in maps:
        map_distance[name][building["localId"]] = nearest_distance(name, building.geometry())
```

```python
[len(map_distance[name]) for name in maps]
```

```
[100, 100, 100]
```

**El cálculo de la herramienta es correcto.** En los edificios cuya línea más cercana es de la BTN, la herramienta ya anotó la distancia a la BTN en la capa de intervalos. La nuestra de hoy tiene que coincidir con ella. En el diccionario `tool`, el valor es una pareja, la distancia y la fuente; en la segunda celda, en `for local_id, (distance, source) in tool.items()`, los paréntesis reparten esa pareja directamente en dos nombres:

```python
tool = {b["localId"]: (b["distance_m"], b["line_source"]) for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
from_btn = [local_id for local_id, (distance, source) in tool.items() if source == "BTN"]
```

```python
len(from_btn), max(abs(tool[local_id][0] - map_distance["btn"][local_id]) for local_id in from_btn)
```

```
(51, 0.004956713956403291)
```

En 51 edificios de la muestra, la línea más cercana es de la BTN, y la mayor diferencia es de medio centímetro. No es un error: el campo `distance_m` guarda la distancia con dos decimales, es decir, al centímetro, y el redondeo da una diferencia menor de 0,005 m. Así que calculamos la distancia a la BTN igual que la herramienta.

**En pocas palabras:** el intervalo medido, el intervalo de la herramienta y la distancia a cada mapa están ahora juntos, en diccionarios por referencia del edificio.

## Pieza 3. El recuento y la precisión

**La comparación principal.** Convertimos las distancias a la BTN en intervalos y contamos los edificios en los que el intervalo medido coincide con el intervalo de la BTN:

```python
btn_band = {local_id: core.band_for_distance(distance, bands) for local_id, distance in map_distance["btn"].items()}
```

```python
confirmed = sum(1 for local_id in measured if seen_band[local_id] == btn_band[local_id])
```

```python
confirmed
```

```
70
```

`sum(1 for … if …)` suma un uno por cada edificio en el que la condición se cumple, es decir, cuenta esos edificios. **70 de 100.**

**La segunda comparación**, con el intervalo de la herramienta:

```python
confirmed_tool = sum(1 for local_id in measured if seen_band[local_id] == tool_band[local_id])
```

```python
confirmed_tool
```

```
74
```

**74 de 100.** El umbral es 90. Las dos comparaciones quedan por debajo del umbral.

**Con qué precisión conocemos esta proporción.** 70 de 100 es lo que ha dado una muestra. Otra muestra al azar habría dado, por ejemplo, 66 o 75. El **intervalo de confianza** dice entre qué límites está, lo más probable, la proporción verdadera. La fórmula habitual del colegio, la proporción más o menos 1,96 errores típicos (el error típico mide cuánto cambia la proporción de una muestra al azar a otra), se comporta mal con proporciones y muestras pequeñas: su intervalo cubre la proporción verdadera bastante menos veces que el 95 % prometido [7]. Para estos casos se recomienda el **intervalo de Wilson** (Wilson) [6, 7]. La fórmula es más larga, pero cada una de sus partes es sencilla:

- `share`, la proporción en la muestra, `successes / n`;
- `z`, 1,96, el número para el 95 %;
- `centre`, el centro del intervalo: la proporción, desplazada ligeramente hacia 0,5 (cerca de los extremos, 0 y 1, la dispersión es menor, y la fórmula lo tiene en cuenta);
- `half`, la mitad de la anchura del intervalo.

`math.sqrt` es la raíz cuadrada; el módulo `math` ya está importado en la consola. La función devuelve el límite inferior y el superior, redondeados a tres decimales. Es una sola celda de la consola, de cinco líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
def wilson(successes, n, z=1.96):
    share = successes / n
    centre = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    return round(centre - half, 3), round(centre + half, 3)
```

```python
wilson(confirmed, 100)
```

```
(0.604, 0.781)
```

```python
wilson(confirmed_tool, 100)
```

```
(0.646, 0.816)
```

La comparación principal: la proporción verdadera de confirmados está, lo más probable, entre el 60 % y el 78 %. La segunda, entre el 65 % y el 82 %. «Verdadera» significa aquí la proporción con la misma selección, 20 edificios de cada intervalo, y no la proporción entre todos los edificios del municipio; volveremos a ello en el apartado «Sus datos». Para comparar, cómo sería el intervalo si se hubieran confirmado justo 90:

```python
wilson(90, 100)
```

```
(0.826, 0.945)
```

Del 83 % al 95 %: unos 12 puntos porcentuales de anchura, de media 6 hacia cada lado; el intervalo no es simétrico: por debajo del 90 % es más ancho que por encima. Es justo lo que está escrito en el archivo de comprobaciones como motivo para tomar 100 edificios. Nuestros límites superiores, el 78 % y el 82 %, están por debajo del 90 %: incluso teniendo en cuenta el azar de la muestra, la proporción verdadera de confirmados está, lo más probable, por debajo del umbral.

**El resultado según la regla: la comprobación de distancias no se ha superado.** «No superada» no significa que la herramienta calcule mal: el cálculo lo hemos comprobado. Qué es exactamente lo que no ha coincidido, en la pieza siguiente.

**En pocas palabras:** los confirmados se cuentan con `sum(1 for … if …)`; la precisión de la proporción la da el intervalo de Wilson; 70 de 100 (95 %: 60–78 %) está por debajo del umbral de 90.

## Pieza 4. Qué les falta a los mapas

El cálculo de la herramienta es correcto: lo comprobamos en la segunda pieza. Así que la diferencia no está en el cálculo, sino en los datos que recibe la herramienta: en los mapas de líneas. Vemos qué es exactamente lo que falla en ellos.

**Por intervalos.** La muestra se hizo con 20 edificios de cada intervalo de la herramienta. ¿Cuántos se han confirmado en cada uno? El bucle imprime el número de intervalo, cuántos edificios tiene, cuántos se han confirmado y el intervalo de Wilson:

```python
for band in range(1, 6):
    in_band = [local_id for local_id in measured if tool_band[local_id] == band]
    ok = sum(1 for local_id in in_band if seen_band[local_id] == tool_band[local_id])
    print(band, len(in_band), ok, wilson(ok, len(in_band)))
```

```
1 20 11 (0.342, 0.742)
2 20 9 (0.258, 0.658)
3 20 18 (0.699, 0.972)
4 20 20 (0.839, 1.0)
5 20 16 (0.584, 0.919)
```

Donde la línea más cercana está lejos, a más de 25 m, la foto y los mapas casi siempre están de acuerdo: 18, 20 y 16 de 20. Donde la línea está cerca, a menos de 25 m, solo está de acuerdo la mitad: 11 y 9 de 20. Cerca de una casa significa junto a ella, y junto a las casas es donde más líneas hay, y son distintas: varias líneas van en paralelo o se cruzan, y junto a una línea sobre apoyos metálicos hay postes de otra línea. De cuál de ellas ha dibujado el mapa y cuál ve la foto depende el intervalo.

**La completitud de los mapas.** La pregunta principal: ¿está en los mapas la línea que vimos en la foto? Para cada edificio contamos en cuántos de los tres mapas **no** hay una línea tan cerca como en la foto. La condición «el intervalo del mapa es mayor que el intervalo de la foto» significa que la línea más cercana del mapa está más lejos que la que vimos, es decir, que la línea visible no está en ese mapa:

```python
missing = Counter(sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id]) for local_id in measured)
```

```python
sorted(missing.items())
```

```
[(0, 53), (1, 20), (2, 24), (3, 3)]
```

Lo leemos: en 53 edificios, la línea que vimos en la foto está en los tres mapas. En 20 falta en uno de los tres mapas. En 24, en dos. En 3 falta en los tres: a esos tres edificios volvemos un poco más abajo. En total, en 47 edificios de 100, al menos en un mapa falta una línea sobre apoyos metálicos que existe sobre el terreno. Cada mapa, por separado, está incompleto, y cada uno a su manera. Por separado para la BTN, nuestra comparación principal:

```python
sum(1 for local_id in measured if core.band_for_distance(map_distance["btn"][local_id], bands) > seen_band[local_id])
```

```
22
```

En 22 edificios de 100, la línea que se ve en la foto no está en la BTN.

**Los tres edificios sin línea en los tres mapas.** Nuestra condición es estricta: compara intervalos. Una línea dibujada en el mapa un par de metros más lejos de lo que medimos en la foto también puede caer en el intervalo siguiente, y al mapa le toca un «no hay línea» aunque la línea esté en él. Por eso miramos esos tres edificios aparte. Los reunimos en una lista:

```python
gaps = [local_id for local_id in measured if sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id]) == 3]
```

```python
len(gaps)
```

```
3
```

Lo que medimos en la foto, en metros:

```python
sorted(round(measured[local_id], 1) for local_id in gaps)
```

```
[8.7, 9.4, 9.7]
```

Y cuánto más lejos queda la línea más cercana de los mapas:

```python
sorted(round(min(map_distance[name][local_id] for name in maps) - measured[local_id], 1) for local_id in gaps)
```

```
[1.4, 5.2, 7.7]
```

Las tres casas están, según la foto, a menos de 10 m de la línea, en el primer intervalo, y la línea más cercana de los mapas queda 1,4, 5,2 y 7,7 m más lejos y cae en el segundo. Diferencias así están dentro de la precisión de los propios mapas: la BTN, según su propia especificación, tiene un error medio cuadrático de posición de 3 m y un error máximo de 5 m [11], y una medida sobre la foto también tiene su error. Lo más probable es que sea la misma línea, dibujada en el mapa unos metros a un lado. Así que de estos tres edificios no se puede decir «la línea no está en ningún mapa»: según la regla son tres posibles omisiones, pero la comprobación no encontró ningún edificio cuya línea visible falte con seguridad en los mapas.

Para lo demás, esto casi no cambia nada. Contamos otra vez, pero consideramos que a un mapa le falta la línea solo si su línea más cercana está en un intervalo más lejano y, además, más de 10 m más lejos que lo medido:

```python
sorted(Counter(sum(1 for name in maps if core.band_for_distance(map_distance[name][local_id], bands) > seen_band[local_id] and map_distance[name][local_id] - measured[local_id] > 10) for local_id in measured).items())
```

```
[(0, 56), (1, 19), (2, 25)]
```

Al menos en un mapa falta la línea en 19 + 25 = 44 edificios en lugar de 47, y en los tres, en ninguno. Este segundo recuento es una descripción y no forma parte de la regla de comprobación: la regla se anotó antes de unir los datos y se queda como está anotada.

**La dirección contraria.** También pasa al revés: en el mapa hay una línea más cercana que la que marcamos. ¿Qué líneas son? Tomamos de la capa de intervalos la fuente y la clase de tensión de la línea más cercana y miramos los edificios en los que el intervalo de la herramienta es más cercano que el intervalo de la foto:

```python
info = {b["localId"]: (b["line_source"], b["voltage_class"]) for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["localId"] in measured}
```

```python
sorted(Counter(info[local_id] for local_id in measured if seen_band[local_id] > tool_band[local_id]).items())
```

```
[(('BTN', '01'), 5), (('OSM', '01'), 7), (('OSM', 'no tag'), 7)]
```

En total, 19 edificios. En todos, la línea más cercana del mapa es de la clase 01 (menos de 100 kV) o no tiene la tensión indicada; ninguna es de las clases superiores. Probablemente son líneas sobre postes de hormigón o de madera: esas no las marcamos en la foto, solo marcamos los apoyos metálicos. Si es así, aquí el mapa no se equivoca: la foto y el mapa simplemente cuentan líneas distintas. El tipo de apoyo no está anotado en la capa de intervalos, por eso decimos «probablemente».

**Cada mapa por separado:**

```python
for name in maps:
    bands_of_map = {local_id: core.band_for_distance(distance, bands) for local_id, distance in map_distance[name].items()}
    print(name, sum(1 for local_id in measured if seen_band[local_id] == bands_of_map[local_id]))
```

```
btn 70
osm 56
ideas 63
```

Ningún mapa coincide con la foto ni siquiera en tres cuartas partes. Las cifras son distintas porque cada mapa tiene su propio conjunto de líneas: en uno faltan líneas sobre apoyos metálicos, en otro hay líneas que no marcamos en la foto.

**En pocas palabras:** el cálculo es correcto; lo que difiere son los datos. En 47 edificios de 100, la línea sobre apoyos metálicos que se ve en la foto falta al menos en un mapa; en 3, según la regla, cae en un intervalo más lejano en los tres mapas, pero solo entre 1,4 y 7,7 m más lejos de lo medido, así que lo más probable es que sea la misma línea; en 19, el mapa tiene una línea más cercana de la clase 01 o sin tensión indicada que la foto no marcó, probablemente sobre postes.

## Al archivo del script

Lo reunimos todo en el script del resultado de la comprobación. Qué tiene de nuevo respecto a la consola:

- **El umbral se toma del archivo de comprobaciones** (`min_correct`), en lugar de escribirse en el script.
- **La comprobación de la entrada:** cada resultado es uno de los cinco; en la capa de la muestra hay exactamente 100 edificios, y todos están en la capa de intervalos.
- **Un edificio sin medición** recibe el intervalo `None` y no queda confirmado: así está escrito en la regla. En nuestra muestra no los hay, pero el script tiene que funcionar también donde los haya.
- **La comprobación del resultado:** los intervalos de la muestra suman 100.
- **Primero se comprueba el cálculo:** la distancia a la BTN calculada de nuevo se compara con la anotada por la herramienta; una diferencia de un centímetro o más detiene el script.
- **La completitud de los mapas:** para cada edificio, en cuántos de los tres mapas no hay una línea tan cerca como en la foto.
- **Solo se guarda el resultado:** la tabla `output/check_distances.csv` con el número de confirmados, el número de edificios y los límites del intervalo de Wilson de cada comparación, y con el recuento de la completitud de los mapas. Ni referencias ni sitios.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` con el nombre `06_07_check_result.py`. Es el **script del resultado de la comprobación**.

```python
# The result of the distance check: the distances measured on the PNOA orthophoto (layer check_sample)
# against the computed ones, by the comparisons fixed in CHECKS.md before the join.
# First, the calculation itself: the distance to BTN computed here must equal the distance the tool
# recorded. Main comparison: the band of the measured distance against the band of the distance to the
# nearest BTN line. Second: against the band the tool computed (BTN and OpenStreetMap). Also: each line
# map on its own, the result by sampled band, and how complete the maps are: for how many buildings the
# line seen on the orthophoto is missing from one, two or all three maps.
# Only totals are saved, to output/check_distances.csv; nothing about single buildings.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.

import csv
import math
from pathlib import Path

from qgis.core import QgsProject, QgsSpatialIndex

import linereach_core as core


def wilson(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a share, 95 % by default (Wilson 1927)."""
    share = successes / n
    centre = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    return round(centre - half, 3), round(centre + half, 3)


def nearest_distance(index: QgsSpatialIndex, geometry) -> float:
    """Distance in metres from geometry to the nearest line of the index, as the tool measures it."""
    ids = index.nearestNeighbor(geometry, 1)
    return min(index.geometry(line_id).distance(geometry) for line_id in ids)


# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
with open(tool_folder / "config" / "checks.csv", newline="", encoding="utf-8") as f:
    settings = {row["parameter"]: int(row["value"]) for row in csv.DictReader(f) if row["check"] == "distances"}
min_correct = settings["min_correct"]
result_file = project_folder / "output" / "check_distances.csv"

# Check the input
names = ["check_sample", "buildings_bands", "lines_btn", "lines_osm", "lines_ideas"]
layers = {}
for name in names:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    layers[name] = found[0]
sample = layers["check_sample"]
outcomes = {"measured", "no_line_100m", "hidden_trees", "image_quality", "no_building"}
measured = {}
for building in sample.getFeatures():
    if building["seen_note"] not in outcomes:
        raise ValueError(f"an outcome outside the list: {building['seen_note']}")
    measured[building["localId"]] = building["seen_distance_m"]   # None: no measurement
if len(measured) != 100:
    raise ValueError(f"{len(measured)} buildings in check_sample, expected 100")
tool_band = {b["localId"]: b["band"] for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
tool_record = {b["localId"]: (b["distance_m"], b["line_source"]) for b in layers["buildings_bands"].getFeatures() if b["localId"] in measured}
if len(tool_band) != len(measured):
    raise ValueError("some sampled buildings are not in buildings_bands")

# Calculate
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
map_band = {}
map_distance = {}
nearest_of_three = {}
for name in ["lines_btn", "lines_osm", "lines_ideas"]:
    index = QgsSpatialIndex(layers[name].getFeatures(), flags=flags)
    distances = {b["localId"]: nearest_distance(index, b.geometry()) for b in sample.getFeatures()}
    map_distance[name] = distances
    map_band[name] = {local_id: core.band_for_distance(d, bands) for local_id, d in distances.items()}
    for local_id, d in distances.items():
        nearest_of_three[local_id] = min(d, nearest_of_three.get(local_id, d))
seen_band = {local_id: None if d is None else core.band_for_distance(d, bands) for local_id, d in measured.items()}


def confirmed(reference: dict) -> int:
    """Buildings whose measured band equals the reference band; no measurement is not confirmed."""
    return sum(1 for local_id in measured if seen_band[local_id] is not None and seen_band[local_id] == reference[local_id])


rows = [("main: BTN", confirmed(map_band["lines_btn"]), len(measured)),
        ("second: tool (BTN and OpenStreetMap)", confirmed(tool_band), len(measured))]
for name, label in [("lines_btn", "BTN"), ("lines_osm", "OpenStreetMap"), ("lines_ideas", "IDEAS")]:
    rows.append((f"each map: {label}", confirmed(map_band[name]), len(measured)))
for band in range(1, len(bands) + 1):
    in_band = {local_id: b for local_id, b in tool_band.items() if b == band}
    ok = sum(1 for local_id in in_band if seen_band[local_id] == band)
    rows.append((f"sampled band {band}: tool", ok, len(in_band)))
# the calculation: the tool stores distances to the centimetre, so equal means within 0.01 m
largest_difference = max(abs(d - map_distance["lines_btn"][local_id])
                         for local_id, (d, source) in tool_record.items() if source == "BTN")
# completeness: how many maps hold no line as near as the line seen on the orthophoto
missing = {count: 0 for count in range(4)}
for local_id in measured:
    if seen_band[local_id] is not None:
        count = sum(1 for name in map_band if map_band[name][local_id] > seen_band[local_id])
        missing[count] += 1
gaps = sum(1 for local_id in measured if seen_band[local_id] is not None
           and seen_band[local_id] < core.band_for_distance(nearest_of_three[local_id], bands))
no_measurement = sum(1 for d in measured.values() if d is None)

# Check the result
if sum(n for label, ok, n in rows if label.startswith("sampled band")) != len(measured):
    raise ValueError("the sampled bands do not add up to the sample")
if largest_difference >= 0.01:
    raise ValueError(f"the distance to BTN differs from the tool's by {largest_difference:.3f} m")
print(f"the tool's calculation reproduced: largest difference {largest_difference:.3f} m")
main_ok = rows[0][1]
verdict = "passed" if main_ok >= min_correct else "failed"
print(f"no measurement: {no_measurement}; possible gaps in the maps: {gaps}")
print("line seen on the orthophoto missing from 0, 1, 2, 3 maps:", [missing[count] for count in range(4)])
for label, ok, n in rows:
    low, high = wilson(ok, n)
    print(f"{label:40} {ok:3} of {n:3}  95 % interval {low:.3f}-{high:.3f}")
print(f"threshold: at least {min_correct} of 100 confirmed in the main comparison; the check {verdict}")

# Save: totals only
with open(result_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["comparison", "confirmed", "buildings", "wilson_low", "wilson_high"])
    for label, ok, n in rows:
        writer.writerow([label, ok, n, *wilson(ok, n)])
    writer.writerow(["possible gaps in the maps", gaps, len(measured), "", ""])
    for count in range(4):
        writer.writerow([f"line seen missing from {count} of 3 maps", missing[count], len(measured), "", ""])
print(f"saved: {result_file.name}, {len(rows) + 5} rows")
```

Líneas que en la consola no estaban:

| Línea | Qué hace |
|---|---|
| `settings = {row["parameter"]: int(row["value"]) … if row["check"] == "distances"}` | los ajustes de la comprobación de distancias del archivo de comprobaciones, en un solo diccionario |
| `None if d is None else core.band_for_distance(d, bands)` | un edificio sin medición no tiene intervalo |
| `largest_difference = max(abs(…) for … if source == "BTN")` | la mayor diferencia entre nuestra distancia a la BTN y la anotada por la herramienta |
| `missing = {count: 0 for count in range(4)}` | los contadores de «la línea de la foto falta en 0, 1, 2 y 3 mapas» |
| `def confirmed(reference)` | una sola función para todas las comparaciones: solo cambia aquello con lo que se compara |
| `nearest_of_three.get(local_id, d)` | el valor de la clave, y si la clave todavía no existe, `d`; así el primer mapa da el valor inicial |
| `f"{label:40} {ok:3} …"` | `:40` y `:3` son la anchura del campo en caracteres, para que las columnas queden alineadas |
| `writer.writerow([label, ok, n, *wilson(ok, n)])` | `*` reparte la pareja de límites en dos valores sueltos de la fila |
| `open(result_file, "w", …)` | `"w"`, escribir el archivo de nuevo: el resultado se calcula con los mismos datos y sale igual |
| `outcomes = {"measured", …}`, `not in outcomes` | el conjunto de los cinco resultados admitidos; `not in`, «el valor no está en él» |
| `label.startswith("sampled band")` | `True` si la cadena empieza por esas palabras: así, de todas las filas del resultado se toman las cinco de los intervalos |
| `csv.writer(f)`, `writer.writerow(lista)` | escribe la tabla con listas de valores: un `writerow`, una fila del archivo; no tenemos diccionarios, así que `DictWriter` no hace falta |

## Lo ejecutamos

Guardamos el script y pulsamos **Run Script**:

```
the tool's calculation reproduced: largest difference 0.005 m
no measurement: 0; possible gaps in the maps: 3
line seen on the orthophoto missing from 0, 1, 2, 3 maps: [53, 20, 24, 3]
main: BTN                                 70 of 100  95 % interval 0.604-0.781
second: tool (BTN and OpenStreetMap)      74 of 100  95 % interval 0.646-0.816
each map: BTN                             70 of 100  95 % interval 0.604-0.781
each map: OpenStreetMap                   56 of 100  95 % interval 0.462-0.653
each map: IDEAS                           63 of 100  95 % interval 0.532-0.718
sampled band 1: tool                      11 of  20  95 % interval 0.342-0.742
sampled band 2: tool                       9 of  20  95 % interval 0.258-0.658
sampled band 3: tool                      18 of  20  95 % interval 0.699-0.972
sampled band 4: tool                      20 of  20  95 % interval 0.839-1.000
sampled band 5: tool                      16 of  20  95 % interval 0.584-0.919
threshold: at least 90 of 100 confirmed in the main comparison; the check failed
saved: check_distances.csv, 15 rows
```

## Comprobamos el resultado por una segunda vía

Cada cifra del script ya la obtuvimos en la consola con otro código: la diferencia de medio centímetro, el 70 y el 74, los intervalos de Wilson, el 70, el 56 y el 63 por mapas, el 11, el 9, el 18, el 20 y el 16 por intervalos, y el 53, el 20, el 24 y el 3 de la completitud de los mapas. Las cifras coinciden. Las tres «posibles omisiones» según la regla son los mismos 3 edificios en los que la línea de los tres mapas cayó en un intervalo más lejano que en la foto.

Abrimos la tabla del resultado en cualquier editor de texto: 16 filas, la primera es la cabecera. No hay referencias de edificios.

## Qué significa este resultado

**La herramienta calcula bien.** La distancia a la BTN calculada de nuevo coincide al centímetro con el cálculo de la herramienta. Con los mapas que tiene, la herramienta hace exactamente lo que debe.

**La comprobación, según la regla, no se ha superado: 70 de 100 con un umbral de 90.** Esta cifra está escrita de antemano en la regla, y no la cambiamos: ese es el sentido del registro. Pero la causa del fallo no es el cálculo, sino los datos:

1. **Los mapas de líneas están incompletos.** En 47 edificios de 100, la línea sobre apoyos metálicos que se ve en la foto falta al menos en uno de los tres mapas (con un margen de 10 m, en 44). La comprobación no encontró ningún edificio cuya línea visible falte con seguridad en todos los mapas: las tres posibles omisiones según la regla son líneas dibujadas entre 1,4 y 7,7 m más lejos. Las líneas dibujadas están, en conjunto, donde tienen que estar (en el 86,9 % de la longitud de las líneas BTN hay una línea de OpenStreetMap a 10 m o menos [10]), pero no están dibujadas todas las líneas.
2. **Las líneas no van de una en una.** Junto a las casas pasan a menudo varias líneas en paralelo, que se cruzan, y el mapa y la foto pueden mostrar líneas distintas de un mismo pasillo.
3. **La foto y los mapas cuentan líneas distintas.** En 19 edificios, el mapa tiene una línea más cercana de la clase 01 o sin tensión indicada, probablemente sobre postes, que en la foto no marcamos a propósito.

Lena es el municipio exploratorio, así que este es un resultado exploratorio.

**Qué se sigue de esto para la herramienta.** La calidad del resultado de LineReach depende de la completitud de los mapas de líneas, no del cálculo. Los mapas abiertos, la BTN, OpenStreetMap e IDEAS, están incompletos. Los datos completos de las líneas los tienen sus titulares: las empresas que gestionan las redes eléctricas. Por eso, la herramienta tiene que saber aceptar una capa de líneas que dé el usuario, por ejemplo recibida de la distribuidora, en lugar de los mapas abiertos o junto con ellos. Entonces, el mismo cálculo correcto se apoyará en datos completos. Este requisito lo anotaremos en el pliego de condiciones, `docs/SPEC.md`, junto con la versión 0.1, y lo prepararemos en el algoritmo de Processing y en el complemento: la capa de líneas pasa a ser un parámetro de ejecución.

El resultado no lo escondemos ni lo ajustamos. Va al pliego de condiciones, al artículo y al diario de registro del estudio, `docs/OSF-LOG.md`, junto con la regla con la que se ha obtenido y con la desviación que hicimos por el camino. El diario lo llevamos nosotros para el LineReach study registrado, y está en el repositorio de LineReach [2]; quien repita el trabajo con sus datos sin un estudio registrado no necesita llevarlo.

## Dato curioso

Edwin Bidwell Wilson propuso su intervalo en 1927, en un artículo de cuatro páginas [6]. Y los manuales siguieron dando mucho tiempo la fórmula sencilla «la proporción más o menos 1,96 errores típicos». En 2001, Brown, Cai y DasGupta mostraron que esa fórmula se comporta de forma caótica: con algunas proporciones y tamaños de muestra, su intervalo «del 95 %» cubre la proporción verdadera muchas menos veces, y los consejos de los manuales sobre cuándo fiarse de ella no son fiables [7]. Para muestras pequeñas recomendaron el intervalo de Wilson.

En qué es mejor se ve en un caso extremo. Si se han confirmado los 20 de 20, la fórmula sencilla da un intervalo de anchura cero: «exactamente el 100 %, ninguna incertidumbre». Con Wilson, para 20 de 20 el límite inferior es 0,839: veinte edificios no pueden demostrar que no haya errores nunca. Es justo nuestro cuarto intervalo de distancia: 20 de 20.

## Secretos del programador

**La regla, antes que los datos.** La protección más segura contra el ajuste es anotar y publicar con qué se compara antes de ver el resultado. La fecha de la publicación lo confirma.

**Una función, muchas comparaciones.** `confirmed(reference)` calcula lo mismo en cinco comparaciones. Si cada comparación tuviera su propio bucle, tarde o temprano en uno de ellos aparecería una errata, y las cifras dejarían de ser comparables.

**El redondeo no es un error, pero hay que reconocerlo.** La diferencia de medio centímetro entre dos cálculos de una misma distancia son los dos decimales del campo `distance_m`. Antes de buscar un error, miramos con qué precisión se guarda el número.

**Se publican los totales, no las casas.** La tabla del resultado solo contiene recuentos. Con ella no se puede encontrar ni un solo edificio.

## Términos nuevos

| Término | Qué significa |
|---|---|
| edificio confirmado | un edificio cuyo intervalo en la ortofoto coincide con el intervalo de la referencia |
| diseño de respuesta (response design) | la regla con la que la referencia asigna una respuesta; tiene que coincidir con lo que representa el mapa |
| intervalo de confianza, intervalo de Wilson | los límites entre los que está, lo más probable, la proporción verdadera; para proporciones y muestras pequeñas, la fórmula de Wilson |
| error típico | la medida de cuánto cambia la proporción de una muestra al azar a otra |
| `math.sqrt(x)` | la raíz cuadrada |
| `sum(1 for … if …)` | cuántos elementos cumplen la condición |
| completitud del mapa de líneas | si el mapa tiene todas las líneas que existen sobre el terreno |
| posible omisión de los mapas | un edificio en el que la línea de la imagen está más cerca que cualquier línea de los tres mapas |
| script del resultado de la comprobación | `scripts/06_07_check_result.py` |
| tabla del resultado de la comprobación | `output/check_distances.csv`, solo cifras totales |

## Si algo falla

**`TypeError: '<' not supported between instances of 'NoneType' and 'int'`** en la consola: en la capa de la muestra hay edificios sin medición (los resultados `hidden_trees`, `image_quality`, `no_building`), y `band_for_distance` ha recibido `None`. En las celdas de la consola de la lección no hay edificios así; el script del resultado los tiene en cuenta: intervalo `None`, edificio no confirmado.

**`ValueError: an outcome outside the list: None`**: en algún edificio no se ha elegido resultado. Volvemos a la tabla de atributos de la capa de la muestra y, en el campo `seen_note`, elegimos un resultado de la lista.

**`ValueError: some sampled buildings are not in buildings_bands`**: la capa de intervalos se ha vuelto a calcular después de la muestra, y las referencias de los edificios han cambiado. La muestra y la capa de intervalos tienen que ser del mismo cálculo.

**`KeyError: 'min_correct'`**: en el archivo de comprobaciones no está la línea `distances,min_correct,…`.

## Sus datos

**Cuántos edificios sin medición.** Si tiene muchos resultados `hidden_trees` o `image_quality`, según la regla cuentan en contra de la herramienta. Cuéntelos aparte y escríbalo junto al resultado: «no confirmado porque no se ve» no es lo mismo que «no confirmado porque está lejos».

**Qué representa su referencia.** Si marcó también las líneas sobre postes, la comparación principal puede ser el intervalo de la herramienta. Decídalo antes de unir los datos y anótelo.

**El resultado por intervalos importa más que la cifra general.** En la muestra hay 20 edificios de cada intervalo, y en el municipio los intervalos tienen tamaños muy distintos: en el quinto tenemos 2610 edificios, y en el primero, 53. Por eso, «74 de 100» no es la proporción de intervalos correctos entre todos los edificios del municipio, sino un recuento sobre una muestra con partes iguales de cada intervalo, como está escrito en la regla. Qué dice la muestra de cada intervalo lo muestra el resultado por intervalos.

## Tres preguntas para pensar

1. ¿Por qué había que anotar la regla de la comparación antes de unir lo medido con lo calculado?

:::{dropdown} Respuesta
Si no, se podría haber mirado el resultado y haber elegido la comparación con más coincidencias. Una regla anotada y publicada de antemano demuestra que la elección no se hizo según el resultado.
:::

2. La comprobación, según la regla, no se ha superado. ¿Significa esto que la herramienta calcula mal?

:::{dropdown} Respuesta
No. La distancia a la BTN calculada de nuevo coincide al centímetro con el cálculo de la herramienta. Lo que difiere son los datos: en 47 edificios de 100, la línea que se ve en la foto falta al menos en uno de los tres mapas; y en 19, el mapa tiene una línea más cercana que la foto no marcó, probablemente sobre postes. Por eso, la herramienta tiene que saber aceptar datos de líneas más completos, por ejemplo de la distribuidora.
:::

3. ¿Por qué para la proporción de confirmados usamos el intervalo de Wilson, y no «la proporción más o menos 1,96 errores típicos»?

:::{dropdown} Respuesta
La fórmula sencilla, con proporciones y muestras pequeñas, cubre la proporción verdadera menos veces que el 95 % prometido, y con 20 de 20 da un intervalo de anchura cero. El intervalo de Wilson se comporta de forma más fiable; es el que se recomienda para estos casos.
:::

## Tres ejercicios

1. ¿Cuál es el intervalo de Wilson del primer intervalo de la herramienta, en el que se confirmaron 11 de 20 edificios? La función `wilson` de la lección.

:::{dropdown} Respuesta
```python
wilson(11, 20)
```

```
(0.342, 0.742)
```

Del 34 % al 74 %: con 20 edificios, el intervalo es muy ancho.
:::

2. ¿Por cuántos puntos porcentuales se ha quedado la comparación principal por debajo del umbral? Después de ejecutar el script, el nombre `confirmed` es en la consola su función; el número de confirmados de la comparación principal lo guarda el script en `main_ok`.

:::{dropdown} Respuesta
```python
100 * main_ok / len(measured) - 90
```

```
-20.0
```

Por 20 puntos: el 70 % frente al 90 %.
:::

3. ¿Cuántas viviendas hay en todos los edificios del primer intervalo de la herramienta, a menos de 10 m de una línea, en todo el municipio? La capa de intervalos.

:::{dropdown} Respuesta
```python
sum(b["numberOfDwellings"] for b in project.mapLayersByName("buildings_bands")[0].getFeatures() if b["band"] == 1)
```

```
151
```

151 viviendas. En este intervalo la foto y los mapas coinciden solo en 11 edificios de 20; menos, solo en el segundo intervalo, 9 de 20. Son las casas más cercanas a las líneas, y para ellas la completitud de los mapas importa más que para ninguna otra.
:::

## Notas y fuentes

1. LineReach, reglas de comprobación `CHECKS.md`: anotaciones del 22 y el 23 de diciembre de 2026 (la muestra, cómo fue la comprobación, la regla de la comparación y su corrección). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
2. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): apartado 9 (comprobaciones), apartado 10 (Lena, municipio exploratorio). <https://doi.org/10.17605/OSF.IO/2CF6X> ; diario de registro `docs/OSF-LOG.md`, en el repositorio de LineReach: <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
3. P. Olofsson, G. M. Foody, M. Herold, S. V. Stehman, C. E. Woodcock, M. A. Wulder, «Good practices for estimating area and assessing accuracy of land change», Remote Sensing of Environment, 148, 2014, págs. 42–57. <https://doi.org/10.1016/j.rse.2014.02.015>
4. S. V. Stehman, G. M. Foody, «Key issues in rigorous accuracy assessment of land cover products», Remote Sensing of Environment, 231, 2019, 111199. <https://doi.org/10.1016/j.rse.2019.05.018>
5. G. M. Foody, «Ground Truth in Classification Accuracy Assessment: Myth and Reality», Geomatics, 4, 2024, págs. 81–90. <https://doi.org/10.3390/geomatics4010005>
6. E. B. Wilson, «Probable Inference, the Law of Succession, and Statistical Inference», Journal of the American Statistical Association, 22 (158), 1927, págs. 209–212. <https://doi.org/10.1080/01621459.1927.10502953>
7. L. D. Brown, T. T. Cai, A. DasGupta, «Interval Estimation for a Binomial Proportion», Statistical Science, 16 (2), 2001, págs. 101–133. <https://doi.org/10.1214/ss/1009213286>
8. E. C. Willroth, O. E. Atherton, «Best Laid Plans: A Guide to Reporting Preregistration Deviations», Advances in Methods and Practices in Psychological Science, 7 (1), 2024. <https://doi.org/10.1177/25152459231213802>
9. Las respuestas del código las obtuvimos el 23.12.2026 en QGIS 4.4.0 (macOS) con la capa de la muestra (mediciones en la ortofoto del PNOA del 22 y el 23.12.2026), la capa de intervalos (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026) y las líneas de IDEAS 1:5000 (vuelo de 2003). Las celdas sobre las tres posibles omisiones se añadieron y se ejecutaron el 28.12.2026 en QGIS 4.4.0 con las mismas capas.
10. LineReach, supuestos `docs/ASSUMPTIONS.md`, A3: la coincidencia de las líneas BTN y OpenStreetMap en Lena (el 83,0 % y el 86,9 % de la longitud de la BTN a 5 y 10 m o menos de OpenStreetMap). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
11. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», apartado 4.1 «Exactitud posicional»: 4.1.1, error medio cuadrático de 3 m; 4.1.2, error máximo de 5 m; ambos valores se miden en puntos claramente identificables. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026).
