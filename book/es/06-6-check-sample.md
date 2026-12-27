---
title: "La ortofoto y la muestra para comprobar las distancias"
---

## Dónde lo dejamos

Cada edificio residencial de Lena tiene su distancia a la línea más cercana y su intervalo. La capa de intervalos `buildings_bands` son 4183 edificios con los campos `distance_m` (la distancia en metros de la pared al eje de la línea más cercana) y `band` (el número de intervalo, del 1 al 5). El mapa de intervalos está listo y guardado en PDF, con leyenda, barra de escala y atribuciones de las fuentes.

Todo esto está calculado con mapas: las líneas salen de los mapas BTN y OpenStreetMap, y los edificios, del catastro. Pero el mapa no es el terreno. La línea pudo dibujarse a unos metros de la real, y el edificio pudo derribarse o construirse después del levantamiento de los datos. ¿Es verdad que una casa que para nosotros está a menos de 10 metros de una línea lo está también en la realidad?

Hoy preparamos la comprobación que responderá a esta pregunta: conectamos una fotografía aérea y elegimos, con honradez y al azar, las casas que comprobaremos en ella a simple vista.

Los archivos y las capas de la lección. Cuatro nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `buildings_bands` | **capa de intervalos** | los edificios residenciales de Lena con su distancia y su intervalo |
| capa `pnoa` | **capa de la ortofoto** | nueva: la ortofoto del PNOA, del servicio de mapas del IGN; no se descarga al disco |
| `config/checks.csv` en la carpeta de la herramienta `linereach` | **archivo de comprobaciones** | nuevo: los tamaños de las muestras, los umbrales y la semilla aleatoria de las comprobaciones |
| `scripts/06_06_check_sample.py` | **script de la muestra** | nuevo: elige las casas que se comprueban y las guarda |
| capa `check_sample` en el archivo `output/checks.gpkg` | **capa de la muestra** | nueva: 100 casas para comprobar, con dos campos vacíos para lo que veamos en la ortofoto |

## Dónde estamos en el proyecto

LineReach responde a la pregunta: qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La primera versión de la herramienta, la 0.1, responde a la primera mitad: quién vive cerca de las líneas. Las distancias están calculadas, y la tabla y el mapa, listos. Queda lo último, sin lo cual no se puede confiar en estas cifras: comprobarlas con una fuente independiente.

Cómo comprobarlas lo decidimos de antemano, antes del primer cálculo, y lo escribimos en el archivo de reglas de comprobación de la herramienta, `CHECKS.md`, y después en el registro del LineReach study en OSF. La regla es esta: una muestra al azar de casas junto a las líneas y lejos de ellas se comprueba a simple vista en la ortofoto del PNOA; la comprobación falla si en la imagen una casa está claramente en otro intervalo que el que calculó la herramienta. El 16 de diciembre, la regla se hizo medible: 20 casas de cada intervalo, 100 en total, elegidas al azar con una semilla anotada; la comprobación falla si menos de 90 de las 100 resultan estar en su intervalo.

La comprobación va en tres pasos. Hoy, la ortofoto, la regla de selección y la propia muestra: 100 casas. Después, el trabajo a mano: encontrar cada una de las 100 casas en la ortofoto y medir la distancia a la línea. Y a continuación, el recuento: cuántas casas se han confirmado, con qué precisión lo sabemos y el resultado de la comprobación. Después, para la versión 0.1 quedará el último paso: un mapa de dónde no coinciden los tres mapas de líneas.

¿Por qué todo esto es tan estricto, con una semilla anotada de antemano y una comprobación «a ciegas»? Porque una comprobación que se ajusta al resultado no demuestra nada. Si elegimos las casas nosotros, sin querer tomaremos aquellas en las que todo se ve bien. Si sabemos qué intervalo calculó la herramienta, sin querer mediremos de forma que coincida. La selección al azar con una semilla publicada antes de elegir y la medición sin pistas cierran los dos agujeros. Para el LineReach study es la primera de las comprobaciones registradas, y su resultado es un resultado del estudio, sea el que sea. Lena es el municipio exploratorio, así que el resultado de la comprobación en Lena también es exploratorio [6].

## Preparación: el proyecto y la capa de intervalos

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [7]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'buildings_bands', 'buildings_distance', 'buildings_points', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'parishes', 'residential_buildings', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Nos hace falta la capa de intervalos `buildings_bands`. El ordenador tiene que estar conectado a internet: la ortofoto la veremos directamente desde el servicio de mapas del IGN.

```python
project = QgsProject.instance()
```

## Qué queremos saber

Cómo elegir 100 casas para la comprobación de forma que la selección sea al azar, repetible e independiente de nosotros, y cómo prepararlas para comprobarlas a simple vista en la ortofoto sin ver las distancias calculadas.

La idea de la lección:

```
config/checks.csv: buildings_per_band 20, seed 20261222   <- written and published BEFORE the draw
        |
buildings_bands: 4183 buildings, field band
        |  the localId of every band, sorted
        |  random.Random(seed).sample(ids, 20)   for band 1, 2, 3, 4, 5
        v
check_sample in output/checks.gpkg: 100 outlines, only localId
        + seen_distance_m (empty) + seen_note (empty)
        |
        |  by eye on the PNOA orthophoto, blind: no band, no distance in view
        v
100 distances measured on the orthophoto  ->  then: compared with the computed bands
```

El esquema se lee de arriba abajo. Arriba está el archivo de comprobaciones: en él, cuántas casas se toman de cada intervalo y la semilla aleatoria. La flecha hacia la izquierda dice lo principal: la semilla está anotada y publicada antes de elegir las casas. Debajo está la capa de intervalos: 4183 edificios, cada uno con su número de intervalo. De cada intervalo tomamos las referencias catastrales de los edificios, las ordenamos y elegimos 20 al azar, para los intervalos del 1 al 5, uno tras otro. Sale la capa de la muestra: 100 contornos de edificios en los que solo se deja la referencia catastral y se añaden dos campos vacíos, para la distancia y para una nota. En la capa de la muestra no están ni la distancia ni el intervalo: la comprobación se hace a ciegas. Después viene el trabajo a mano en la ortofoto, y abajo, 100 distancias medidas, que después compararemos con las calculadas.

Paso a paso:

1. **La ortofoto.** Una capa del servicio de mapas y la fecha del vuelo.
2. **La semilla aleatoria.** Por qué un azar que se puede repetir no es una contradicción.
3. **La regla, antes de la muestra.** Anotamos la semilla y la regla de la comprobación y las publicamos.
4. **La muestra.** 20 casas de cada intervalo y una capa para la comprobación a ciegas.

La habilidad nueva de la lección es conectar una capa ráster de un servicio de mapas y hacer una muestra al azar que se pueda repetir. El código pertenece a la capa de QGIS, y la muestra en sí, a las reglas del estudio.

La comprobación de la lección: en la muestra hay exactamente 20 casas de cada intervalo, todas distintas, y la misma muestra sale de nuevo con la misma semilla.

## Datos de partida

La única fuente nueva es la ortofoto del PNOA (Plan Nacional de Ortofotografía Aérea): fotografías aéreas de toda España ajustadas al mapa, de modo que con ellas se pueden medir distancias. La publica el IGN con el servicio de mapas WMS `https://www.ign.es/wms-inspire/pnoa-ma`, capa `OI.OrthoimageCoverage` [1]. No descargamos nada: QGIS le pide al servicio la imagen del sitio que está en la pantalla en ese momento. La licencia es CC BY 4.0, y la atribución, tal como la escribe el propio servicio:

```
CC BY 4.0 scne.es
```

Los demás datos son la capa de intervalos (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026) en EPSG:25830.

## Pieza 1. La ortofoto

Una capa ráster, una capa hecha de una imagen y no de puntos, líneas y superficies, es en PyQGIS `QgsRasterLayer` [3]. Igual que una capa vectorial, recibe tres cosas: de dónde tomar los datos, el nombre de la capa y el proveedor, el que sabe leer esos datos. Para un servicio de mapas WMS, el proveedor se llama `"wms"`, y el «de dónde» es una cadena con los ajustes de la petición:

```python
uri = "crs=EPSG:25830&format=image/jpeg&layers=OI.OrthoimageCoverage&styles=&url=https://www.ign.es/wms-inspire/pnoa-ma"
```

| Parte de la cadena | Qué significa |
|---|---|
| `crs=EPSG:25830` | en qué sistema de referencia de coordenadas pedir la imagen: el nuestro, en metros |
| `format=image/jpeg` | en qué formato: las fotografías en JPEG pesan menos |
| `layers=OI.OrthoimageCoverage` | qué capa del servicio: la ortofoto |
| `styles=` | el estilo de la capa; vacío, el estilo por defecto |
| `url=https://www.ign.es/wms-inspire/pnoa-ma` | la dirección del servicio |
| `&` | el separador entre los ajustes |

```python
ortho = QgsRasterLayer(uri, "pnoa", "wms")
```

```python
ortho.isValid(), ortho.crs().authid(), ortho.providerType()
```

```
(True, 'EPSG:25830', 'wms')
```

La capa se ha abierto, el sistema de referencia de coordenadas es el nuestro, y el proveedor, WMS. La añadimos al proyecto:

```python
project.addMapLayer(ortho)
```

```
<QgsRasterLayer: 'pnoa' (wms)>
```

La capa nueva se colocará arriba en el panel **Layers** y tapará todo lo demás. Arrastramos `pnoa` con el ratón hasta abajo del todo de la lista de capas: la imagen tiene que ser el fondo.

La imagen del PNOA no es un solo vuelo, sino un mosaico de imágenes de distintos años y distinta resolución [1]. ¿Qué imagen hay bajo Lena? El mismo servicio tiene una segunda capa, `OI.MosaicElement`: los límites de las piezas del mosaico, con la fecha del vuelo y la resolución de cada una. La abrimos como capa, pero no la añadimos al proyecto:

```python
dates = QgsRasterLayer("crs=EPSG:25830&format=image/png&layers=OI.MosaicElement&styles=&url=https://www.ign.es/wms-inspire/pnoa-ma", "pnoa_dates", "wms")
```

```python
dates.isValid()
```

```
True
```

Le preguntamos a esta capa qué hay en el centro del municipio. El centro es la mitad de la extensión de la capa del límite, `extent().center()`:

```python
centre = project.mapLayersByName("boundary")[0].extent().center()
```

El método `identify` del proveedor responde con lo que el servicio sabe de ese punto; `Qgis.RasterIdentifyFormat.Text` pide la respuesta como texto simple:

```python
answer = dates.dataProvider().identify(centre, Qgis.RasterIdentifyFormat.Text)
```

`answer.results()` es el diccionario de la respuesta: tiene una entrada por cada capa del servicio por la que hemos preguntado [3]. Hemos preguntado por una, y su clave es `0`. `print` muestra el texto de esa clave tal cual, con sus saltos de línea:

```python
print(answer.results()[0])
```

```
GetFeatureInfo results:

Layer 'OI.MosaicElement'
  Feature 29: 
    FECHA = '2023-09'
    RESOLUCION = '0.25'
```

En el centro de Lena hay una imagen de septiembre de 2023 (`FECHA`, la fecha), con una resolución de 0,25 metros (`RESOLUCION`): un píxel de la imagen es un cuadrado de 25 por 25 centímetros sobre el terreno. Basta para ver los apoyos de las líneas y sus sombras. Tomamos nota también de otra cosa: la imagen es de 2023, y el catastro, de 2026. Una casa construida después del vuelo no aparecerá en la imagen, y eso también habrá que anotarlo.

**En pocas palabras:** una capa ráster de un servicio de mapas es `QgsRasterLayer(cadena de la petición, nombre, "wms")`; la fecha y la resolución de la imagen en un punto las da la capa `OI.MosaicElement` del mismo servicio con `identify`.

## Pieza 2. La semilla aleatoria

Las casas las elegiremos al azar. Los números aleatorios en Python los da el módulo `random` [4]. Lo importamos:

```python
import random
```

Un generador de números aleatorios en un ordenador es una fórmula: cada número se obtiene a partir del anterior. El número con el que empieza la fórmula se llama **semilla** (seed). Creamos un generador con la semilla `20261222` y le pedimos dos números aleatorios entre 0 y 1:

```python
rng = random.Random(20261222)
```

```python
rng.random(), rng.random()
```

```
(0.49389909891675343, 0.18969927050933622)
```

Creamos de nuevo el generador con la misma semilla:

```python
rng = random.Random(20261222)
```

```python
rng.random(), rng.random()
```

```
(0.49389909891675343, 0.18969927050933622)
```

Los mismos dos números. Y con otra semilla, otros:

```python
rng = random.Random(20261223)
```

```python
rng.random(), rng.random()
```

```
(0.6676783304610716, 0.5077166010769291)
```

Por eso «al azar» y «repetible» no se contradicen. Los números que da el generador se comportan como aleatorios: no podemos predecirlos, y no dependen de qué casas nos gustan. Pero quien conozca la semilla obtendrá la misma secuencia y podrá comprobar que la muestra no se ha elegido a mano.

Hay una salvedad. Python solo garantiza lo mismo para los propios números de `random()`; las demás funciones del módulo, entre ellas la selección de una lista, pueden cambiar en una versión nueva de Python [4]. Por eso, junto con la semilla anotamos también la versión de Python:

```python
import sys
```

```python
sys.version.split()[0]
```

```
'3.12.11'
```

Python 3.12 es el que va dentro de QGIS 4.4. `sys.version` es la cadena completa de la versión; `split()` la corta por los espacios, y `[0]` toma la primera palabra, el número.

Como semilla tomaremos `20261222`, la fecha en la que se hace la muestra. No es ningún truco: cualquier número sirve, si está anotado y publicado antes de elegir. La fecha simplemente es cómoda: con ella se ve cuándo se hizo la muestra.

**En pocas palabras:** `random.Random(semilla)` es un generador de números aleatorios; con la misma semilla da la misma secuencia, así que la muestra se puede repetir y comprobar.

## Pieza 3. La regla, antes de la muestra

La semilla y la forma en que juzgaremos cada casa tienen que estar anotadas y publicadas **antes** de elegir las casas. Si no, nadie podrá asegurarse de que no hemos probado varias semillas y nos hemos quedado con la que daba casas cómodas.

Los tamaños de las muestras y los umbrales de fallo están anotados en las reglas de comprobación de la herramienta, `CHECKS.md`, desde el 16 de diciembre de 2026, antes de procesar un solo edificio para el estudio [2]. Las cifras mismas, las reglas las guardan en un archivo de ajustes. Lo creamos en nuestra carpeta de la herramienta y le añadimos la semilla. Abrimos en VS Code la carpeta de la herramienta `linereach`, creamos en la carpeta `config` el archivo `checks.csv` (**File → New File** y después **File → Save As…**, con el nombre `checks.csv`) y escribimos en él nueve líneas, la de cabecera y ocho ajustes, exactamente así; después de las comas que separan los campos no hay espacios:

```
check,parameter,value,unit,reason
distances,buildings_per_band,20,buildings,our choice: 100 buildings in all give the share in the right band to about 6 percentage points either way (95 %) when the share is near 90 %
distances,min_correct,90,buildings out of 100,our choice: at most one building in ten in another band
dwellings,max_difference,10,percent,our choice: the cadastre and the census count dwellings differently; a larger difference must be explained
travel_time,pairs,30,station-building pairs,our choice
travel_time,max_ratio,10,times,the rule names a time of a different order of magnitude
robustness,top_sections,20,line sections,our choice
robustness,min_kept,10,line sections,our choice: at least half of the top sections stay
distances,seed,20261222,number,our choice: the date on which the sample is drawn; recorded and published before the draw
```

Es el **archivo de comprobaciones**. Cada línea es un ajuste de una comprobación: qué comprobación (`check`), qué ajuste (`parameter`), el valor (`value`), las unidades (`unit`) y el porqué (`reason`). La última línea es nueva: la semilla.

Comprobamos que la consola lee el archivo como esperamos. La ruta del archivo la montamos desde la carpeta del proyecto, como en el script de la tabla:

```python
checks_file = Path(project.homePath()).parent / "linereach" / "config" / "checks.csv"
```

```python
import csv
```

El archivo lo abrimos con `with`, que lo cierra solo cuando termina el bloque. De las líneas del archivo nos quedamos con las de la comprobación de distancias. Es una sola celda de la consola, de dos líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
with open(checks_file, newline="", encoding="utf-8") as f:
    rows = [row for row in csv.DictReader(f) if row["check"] == "distances"]
```

```python
[(row["parameter"], row["value"]) for row in rows]
```

```
[('buildings_per_band', '20'), ('min_correct', '90'), ('seed', '20261222')]
```

Tres ajustes de la comprobación de distancias: 20 casas por intervalo, el umbral de 90 y la semilla.

Ahora, las reglas. Primero, la anotación de los tamaños de las muestras y los umbrales, la del 16 de diciembre. Abrimos el archivo de reglas de comprobación `CHECKS.md` de la carpeta de la herramienta y, en el apartado `## Changes to these rules`, en lugar de la línea `None yet.`, escribimos:

```
- **16 December 2026.** Sample sizes and failure thresholds are fixed, as section 9 of the registered analysis plan requires ("sample sizes are fixed in the tool's settings before the confirmatory runs"). The values are in `config/checks.csv`, each with its reason; they are our choice. Distances: 20 residential buildings per distance band, drawn at random with a recorded seed, 100 in all; failure if fewer than 90 of them lie in the computed band on the orthophoto. Dwellings: failure if the cadastre total of the municipality differs from the INE 2021 census count by more than 10 % and the difference is not explained. Travel time: 30 station-building pairs drawn at random; failure if any pair differs from openrouteservice by a factor of more than 10 (an order of magnitude). Robustness: failure if fewer than 10 of the 20 top-priority line sections stay among the top 20. The wording of the rules above does not change; these numbers make them measurable.
```

En la anotación están las cuatro comprobaciones con sus cifras. Distancias: 20 edificios residenciales de cada intervalo, 100 en total; la comprobación falla si menos de 90 de ellos están en el intervalo calculado. Viviendas: falla si el catastro difiere del censo del INE de 2021 en más de un 10 % y la diferencia no se explica. Tiempo de viaje: 30 pares «parque de bomberos-edificio»; falla si algún par difiere de openrouteservice en un factor de más de 10. Robustez: falla si de los 20 tramos de línea de máxima prioridad quedan menos de 10 entre los 20 primeros. Son las mismas cifras que en el archivo de comprobaciones. Las fechas de las anotaciones son las nuestras; quien repita el trabajo con sus datos pone el día en que escribe.

Ahora, la regla de cómo juzgar cada casa. Al final del mismo apartado añadimos:

```
- **22 December 2026.** Distances: how the sample is drawn and how each building is judged, fixed and published before the draw. The seed is recorded in `config/checks.csv` (20261222). For each distance band, the identifiers (`localId`) of its residential buildings are sorted, and 20 are drawn with `random.Random(seed).sample` in Python 3.12 (the Python of QGIS 4.4), band 1 first and band 5 last, from one generator. Each building is judged on the PNOA orthophoto without its computed distance or band in view. The distance from the building to the nearest overhead line seen on the orthophoto (pylons, poles or conductors) is measured and recorded in metres; where it is clear that no line runs within 100 m, 100 m is recorded; where a line cannot be seen clearly enough to measure, nothing is recorded and the reason is noted. A building is confirmed when its measured distance falls in its computed band; a building with no measurement is not confirmed. The failure threshold does not change: fewer than 90 of 100 confirmed. The first draw is made on Lena, the exploratory municipality, and its result is reported as exploratory.
```

Vemos qué hemos escrito. En cada intervalo ordenamos las referencias catastrales de los edificios y elegimos 20 con un solo generador con nuestra semilla, empezando por el intervalo 1. Cada casa la miramos en la ortofoto sin ver la distancia ni el intervalo calculados. Medimos la distancia de la casa a la línea más cercana que se ve en la imagen, por los apoyos o los conductores, y la anotamos en metros. Si está claro que a menos de 100 metros no hay ninguna línea, escribimos 100. Si la línea no se distingue lo bastante para medir, no escribimos nada y anotamos el motivo. Una casa queda confirmada si la distancia medida cae en el intervalo calculado; una casa sin medición no queda confirmada. El umbral es el mismo: menos de 90 confirmadas de 100, la comprobación falla.

La última regla es estricta, y a propósito no nos favorece. Una casa en la que no se ve la línea podríamos simplemente quitarla del recuento, y la proporción de confirmadas subiría. Pero entonces seríamos nosotros quienes decidiríamos qué casas contar, que es justo aquello de lo que protege la muestra al azar.

Y anotamos en el registro de datos `docs/DATA.md`, en la tabla `## Downloads`, en lugar de la línea `| D5 | not yet | | | |`:

```
| D5 | IGN map service (WMS) `https://www.ign.es/wms-inspire/pnoa-ma`, layer `OI.OrthoimageCoverage`; the flight date and resolution of each part are given by the layer `OI.MosaicElement` of the same service | PNOA máxima actualidad: at the centre of Lena, flight of 2023-09, 0.25 m | 2026-12-22 | viewed through the service, not downloaded; EPSG:25830; attribution `CC BY 4.0 scne.es`, as the service states (`AccessConstraints`) |
```

Guardamos los tres archivos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux). Ahora, lo principal: publicarlos antes de la muestra. Hacemos un commit y lo enviamos a GitHub, con las órdenes que ya conocemos:

```
git add config/checks.csv CHECKS.md docs/DATA.md
git commit -m "Checks: sample sizes and thresholds; distance check: the seed and how each building is judged, before the draw; data register: the PNOA orthophoto"
git push
```

La fecha del commit en GitHub es la prueba de que la semilla y la regla aparecieron antes que la muestra. Solo después pasamos a la pieza siguiente.

**En pocas palabras:** la semilla y la regla de valoración se anotan en el archivo de comprobaciones y en `CHECKS.md` y se publican con un commit antes de elegir las casas.

## Pieza 4. La muestra

Tomamos la capa de intervalos y repartimos las referencias catastrales de los edificios por intervalos. El diccionario `ids`: la clave es el número de intervalo, y el valor, la lista de referencias de los edificios. `setdefault(band, [])` responde con la lista de ese intervalo, y si todavía no existe, primero pone en el diccionario una lista vacía. El bucle es la tercera celda, de dos líneas; después de la última, pulsamos **Enter** otra vez, en la línea vacía:

```python
buildings = project.mapLayersByName("buildings_bands")[0]
```

```python
ids = {}
```

```python
for building in buildings.getFeatures():
    ids.setdefault(building["band"], []).append(building["localId"])
```

```python
sorted(ids), [len(ids[band]) for band in sorted(ids)]
```

```
([1, 2, 3, 4, 5], [53, 175, 395, 950, 2610])
```

Cinco intervalos, con 53, 175, 395, 950 y 2610 edificios: las mismas cifras que en la tabla de intervalos.

Ordenamos cada lista. Para qué: el orden en que QGIS entrega los edificios no está garantizado y puede depender del archivo. El generador elige «el quinto, el duodécimo…» por su posición en la lista, así que la lista tiene que estar en el mismo orden para todos los que repitan la muestra. Ordenar por la referencia da ese orden.

```python
for band in ids:
    ids[band].sort()
```

Ahora, la selección. `rng.sample(lista, 20)` elige de la lista 20 elementos distintos al azar. Un solo generador con nuestra semilla, y los intervalos uno tras otro, del 1 al 5, como está escrito en la regla:

```python
rng = random.Random(20261222)
```

```python
chosen = []
```

```python
for band in sorted(ids):
    chosen += rng.sample(ids[band], 20)
```

`chosen += …` añade las 20 referencias elegidas al final de la lista `chosen`. Cuántas referencias han salido y si son todas distintas: el conjunto `set` deja cada elemento una sola vez:

```python
len(chosen), len(set(chosen))
```

```
(100, 100)
```

100 referencias, todas distintas. Las referencias mismas no las imprimimos: son las referencias catastrales de casas concretas.

Ahora tomamos de la capa de intervalos estos 100 edificios. Extraer objetos por una condición ya sabemos hacerlo: `native:extractbyexpression`. La condición, en el lenguaje de expresiones de QGIS: `"localId" IN ('…', '…', …)`, la referencia del edificio está en la lista. Montamos esa condición como cadena: las referencias entre comillas simples, separadas por comas.

```python
expression = '"localId" IN (' + ", ".join("'" + local_id + "'" for local_id in chosen) + ")"
```

```python
len(expression)
```

```
1813
```

Una cadena de 1813 caracteres: cien referencias entre comillas. Extraemos:

```python
sample = processing.run("native:extractbyexpression", {"INPUT": buildings, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.featureCount(), sample.fields().names()
```

```
(100, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'distance_m', 'line_source', 'voltage_class', 'band'])
```

100 edificios, y tienen todos los campos de la capa de intervalos, entre ellos `distance_m` y `band`. Hay que quitarlos: la comprobación es a ciegas. El algoritmo `native:retainfields` deja solo los campos indicados [2]:

```python
sample = processing.run("native:retainfields", {"INPUT": sample, "FIELDS": ["localId"], "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.fields().names()
```

```
['localId']
```

Solo ha quedado la referencia catastral: con ella uniremos después lo medido con lo calculado. Añadimos dos campos vacíos: `seen_distance_m`, la distancia medida en la ortofoto, un número con una cifra decimal, y `seen_note`, el resultado de la comprobación, como texto. Los campos vacíos los hace la calculadora de campos que ya conocemos, con la expresión `NULL`, «nada»; `FIELD_TYPE` 0 es un número decimal, y 2, texto:

```python
sample = processing.run("native:fieldcalculator", {"INPUT": sample, "FIELD_NAME": "seen_distance_m", "FIELD_TYPE": 0, "FIELD_LENGTH": 10, "FIELD_PRECISION": 1, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample = processing.run("native:fieldcalculator", {"INPUT": sample, "FIELD_NAME": "seen_note", "FIELD_TYPE": 2, "FIELD_LENGTH": 200, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
sample.featureCount(), sample.fields().names()
```

```
(100, ['localId', 'seen_distance_m', 'seen_note'])
```

100 edificios, cada uno con su referencia y dos campos vacíos. Esta capa todavía es temporal, en memoria. La guardará el script, una sola vez.

**En pocas palabras:** las referencias de los edificios de cada intervalo se ordenan y se eligen con `rng.sample(lista, 20)` con un solo generador con la semilla anotada; `native:extractbyexpression` toma esos edificios, `native:retainfields` quita la distancia y el intervalo, y la calculadora de campos añade los campos vacíos para la comprobación.

## Al archivo del script

Lo reunimos todo en el script de la muestra. Qué tiene de nuevo respecto a la consola:

- **La semilla y el número de casas se toman del archivo de comprobaciones**, en lugar de escribirse en el script: lo publicado y lo que se ha usado para elegir son lo mismo.
- **La muestra se hace una sola vez.** Si el archivo `output/checks.gpkg` ya existe, el script se detiene: una segunda ejecución no debe ni elegir otras casas ni borrar lo que ya hemos medido.
- **La comprobación de la entrada:** en cada intervalo hay al menos tantas casas como hay que elegir.
- **La comprobación del resultado:** hay exactamente 20 × 5 casas, y los campos son solo la referencia y los dos vacíos.
- **La capa de la muestra** se guarda en el archivo `output/checks.gpkg`, se añade al proyecto y se dibuja con un contorno rojo sin relleno: a través de él se ve la imagen. **La capa de la ortofoto** se añade si todavía no está en el proyecto.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `06_06_check_sample.py`. Es el **script de la muestra**, y así lo llamaremos hasta el final del libro.

```python
# The sample for the distance check: residential buildings drawn at random, the same number
# from every distance band, with the seed recorded in the checks file before the draw.
# Saved to output/checks.gpkg as the layer check_sample, with two empty fields to fill in by eye
# on the PNOA orthophoto. The sample is drawn once: if output/checks.gpkg exists, the script stops.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layer
# buildings_bands in the project.
# Orthophoto: PNOA máxima actualidad, IGN, WMS service pnoa-ma, CC BY 4.0 scne.es

import csv
import random
from pathlib import Path

import processing
from qgis.core import QgsFillSymbol, QgsProject, QgsRasterLayer, QgsVectorLayer

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres
ortho_uri = ("crs=EPSG:25830&format=image/jpeg&layers=OI.OrthoimageCoverage&styles="
             "&url=https://www.ign.es/wms-inspire/pnoa-ma")

project = QgsProject.instance()
project_folder = Path(project.homePath())
checks_file = project_folder.parent / "linereach" / "config" / "checks.csv"
sample_file = project_folder / "output" / "checks.gpkg"

settings = {}
with open(checks_file, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["check"] == "distances":
            settings[row["parameter"]] = int(row["value"])
per_band = settings["buildings_per_band"]
seed = settings["seed"]

# Check the input
if sample_file.exists():
    raise ValueError(f"{sample_file.name} exists: the sample is drawn once and is not drawn again")
found = project.mapLayersByName("buildings_bands")
if not found:
    raise ValueError("the project has no layer buildings_bands")
buildings = found[0]
if buildings.crs().authid() != target_crs:
    raise ValueError(f"buildings_bands is in {buildings.crs().authid()}, expected {target_crs}")
ids = {}
for building in buildings.getFeatures():
    ids.setdefault(building["band"], []).append(building["localId"])
for band in ids:
    ids[band].sort()                     # a fixed order, so that the seed always gives the same draw
    if len(ids[band]) < per_band:
        raise ValueError(f"band {band} has {len(ids[band])} buildings, fewer than {per_band}")
print(f"seed {seed}, {per_band} buildings from each of the bands {sorted(ids)}")

# Calculate
rng = random.Random(seed)
chosen = []
for band in sorted(ids):
    chosen += rng.sample(ids[band], per_band)
expression = '"localId" IN (' + ", ".join("'" + local_id + "'" for local_id in chosen) + ")"
sample = processing.run("native:extractbyexpression", {
    "INPUT": buildings, "EXPRESSION": expression, "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:retainfields", {
    "INPUT": sample, "FIELDS": ["localId"],  # no distance and no band: the check is done blind
    "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_distance_m", "FIELD_TYPE": 0,   # decimal
    "FIELD_LENGTH": 10, "FIELD_PRECISION": 1, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample = processing.run("native:fieldcalculator", {
    "INPUT": sample, "FIELD_NAME": "seen_note", "FIELD_TYPE": 2,         # text
    "FIELD_LENGTH": 200, "FIELD_PRECISION": 0, "FORMULA": "NULL", "OUTPUT": "memory:",
})["OUTPUT"]
sample.setName("check_sample")

# Check the result
if sample.featureCount() != per_band * len(ids):
    raise ValueError(f"{sample.featureCount()} buildings in the sample, expected {per_band * len(ids)}")
if sample.fields().names() != ["localId", "seen_distance_m", "seen_note"]:
    raise ValueError(f"unexpected fields: {sample.fields().names()}")
print(f"check_sample: {sample.featureCount()} buildings, fields {sample.fields().names()}")

# Save
processing.run("native:package", {"LAYERS": [sample], "OUTPUT": str(sample_file), "OVERWRITE": False})
print(f"saved: {sample_file.name}, layer check_sample")

saved = QgsVectorLayer(f"{sample_file}|layername=check_sample", "check_sample", "ogr")
if not saved.isValid():
    raise ValueError(f"the layer check_sample did not open from {sample_file.name}")
saved.renderer().setSymbol(QgsFillSymbol.createSimple({
    "style": "no", "outline_color": "#e31a1c", "outline_width": "0.6",
}))
project.addMapLayer(saved)
print(f"added to the project: check_sample, {saved.featureCount()} buildings")
if project.mapLayersByName("pnoa"):
    print("the layer pnoa is already in the project")
else:
    ortho = QgsRasterLayer(ortho_uri, "pnoa", "wms")
    if not ortho.isValid():
        raise ValueError("the PNOA orthophoto did not open: check the internet connection")
    project.addMapLayer(ortho)
    print("added to the project: pnoa")
```

Líneas que en la consola no estaban:

| Línea | Qué hace |
|---|---|
| `settings[row["parameter"]] = int(row["value"])` | reúne los ajustes de la comprobación de distancias en un diccionario; `int` hace del texto un número entero |
| `if sample_file.exists():` | el archivo de la muestra ya existe: la muestra está hecha, y no se hace una segunda vez |
| `ids[band].sort()` dentro del bucle de comprobación | ordenamos y comprobamos enseguida que el intervalo tiene casas suficientes |
| `"OVERWRITE": False` | añadir la capa al archivo sin borrar nada; el archivo es nuevo, así que tendrá una sola capa |
| `QgsFillSymbol.createSimple({"style": "no", ...})` | un contorno rojo sin relleno: a través del edificio se ve la imagen |

## Lo ejecutamos

Antes de ejecutarlo, guardamos con otro nombre la selección hecha en la consola. Un script ejecutado con **Run Script** deja sus nombres en la consola, y después de la ejecución `chosen` será ya la lista del script. `list(chosen)` hace una copia de la lista:

```python
chosen_console = list(chosen)
```

Guardamos el script de la muestra y pulsamos **Run Script**:

```
seed 20261222, 20 buildings from each of the bands [1, 2, 3, 4, 5]
check_sample: 100 buildings, fields ['localId', 'seen_distance_m', 'seen_note']
saved: checks.gpkg, layer check_sample
added to the project: check_sample, 100 buildings
the layer pnoa is already in the project
```

La capa de la ortofoto la añadimos en la consola, así que el script no la ha repetido. Ejecutamos el script una segunda vez, a propósito:

```
Traceback (most recent call last):
  ...
ValueError: checks.gpkg exists: the sample is drawn once and is not drawn again
```

Es lo previsto: la muestra ya está hecha, y el script no la toca. Guardamos el proyecto (**Project → Save**).

## Comprobamos el resultado por una segunda vía

**20 de cada intervalo.** En la capa de la muestra no está el intervalo: lo hemos quitado. Averiguamos los intervalos sin mirar casas concretas: ponemos los intervalos de todos los edificios en un diccionario por referencia y contamos cuántos edificios de la muestra hay en cada intervalo. `Counter`, del módulo `collections`, cuenta cuántas veces aparece cada valor:

```python
saved = QgsProject.instance().mapLayersByName("check_sample")[0]
```

```python
saved.featureCount(), saved.fields().names()
```

```
(100, ['fid', 'localId', 'seen_distance_m', 'seen_note'])
```

En el archivo, la capa tiene un campo auxiliar más, `fid`, el número del registro, que añade GeoPackage.

```python
band_of = {b["localId"]: b["band"] for b in buildings.getFeatures()}
```

```python
from collections import Counter
```

```python
sorted(Counter(band_of[f["localId"]] for f in saved.getFeatures()).items())
```

```
[(1, 20), (2, 20), (3, 20), (4, 20), (5, 20)]
```

20 edificios de cada intervalo. Solo hemos visto el total por intervalos, no el intervalo de cada casa: la comprobación sigue siendo ciega.

**La misma muestra, de nuevo.** En la consola elegimos con los mismos pasos y con la misma semilla, y esa selección está en `chosen_console`. ¿Coinciden las casas de la capa guardada con las elegidas en la consola?

```python
set(f["localId"] for f in saved.getFeatures()) == set(chosen_console)
```

```
True
```

Coinciden: la semilla da la misma muestra.

**Los campos, vacíos.** El valor de un campo vacío en Python es `None`:

```python
[f["seen_distance_m"] for f in saved.getFeatures()][:3]
```

```
[None, None, None]
```

```python
len([f for f in saved.getFeatures() if f["seen_distance_m"] is None])
```

```
100
```

Las 100 esperan su medición.

## Preparamos la tabla para la comprobación

A mano, en la tabla solo escribiremos una cosa: un número, la distancia medida. Todo lo demás se elige de una lista ya hecha. Con texto libre, cada casa tendría el suyo: «trees», «line hidden by trees», «hidden, trees?»; después no se puede contar, y es fácil equivocarse. Cinco resultados ya hechos son cinco criterios, iguales para las 100 casas, y más adelante podremos contar cuántas casas han caído en cada uno.

| Qué elegimos en la lista | Qué se escribe en el campo `seen_note` | Qué escribimos en `seen_distance_m` |
|---|---|---|
| measured: a line is seen and the distance is measured | `measured` | la distancia medida, en metros |
| no line: clearly no line within 100 m (write 100) | `no_line_100m` | `100` |
| not measured: the line is hidden by trees | `hidden_trees` | nada |
| not measured: shadow, blur or image quality | `image_quality` | nada |
| not measured: the building is not on the orthophoto | `no_building` | nada |

Los dos primeros resultados dan una distancia, y con ella la casa quedará confirmada o no. Los tres últimos son una casa sin medición, que según la regla no queda confirmada; el resultado dice por qué.

**Una lista en el campo.** Cada campo de una capa tiene un **widget**: la forma en que el campo se muestra y se edita en la tabla de atributos y en el formulario del objeto. En la ventana de QGIS es la pestaña **Layer Properties → Attributes Form**. Ahora, `seen_note` tiene el widget «campo de texto». Nos hace falta el widget **Value Map**, una lista desplegable: en ella se ve una cadena comprensible, y en el campo se escribe un valor corto. Tomamos la capa de la muestra y el número del campo `seen_note`:

```python
layer = QgsProject.instance().mapLayersByName("check_sample")[0]
```

```python
note = layer.fields().indexOf("seen_note")
```

```python
note
```

```
3
```

El campo `seen_note` es el cuarto: `fid`, `localId`, `seen_distance_m`, `seen_note`, contando desde cero. La lista de resultados es una lista de diccionarios, uno por cada línea de la lista: la clave es lo que vemos, y el valor, lo que se escribe. El orden de los diccionarios es el orden de las líneas de la lista:

```python
choices = [
    {"measured: a line is seen and the distance is measured": "measured"},
    {"no line: clearly no line within 100 m (write 100)": "no_line_100m"},
    {"not measured: the line is hidden by trees": "hidden_trees"},
    {"not measured: shadow, blur or image quality": "image_quality"},
    {"not measured: the building is not on the orthophoto": "no_building"},
]
```

El ajuste del widget lo describe `QgsEditorWidgetSetup(tipo, ajustes)`; Value Map tiene un solo ajuste, `"map"`, nuestra lista. `setEditorWidgetSetup(número de campo, ajuste)` se lo pone al campo:

```python
layer.setEditorWidgetSetup(note, QgsEditorWidgetSetup("ValueMap", {"map": choices}))
```

Comprobamos qué widget tiene ahora el campo y qué valores escribe:

```python
layer.editorWidgetSetup(note).type()
```

```
'ValueMap'
```

```python
[list(choice.values())[0] for choice in layer.editorWidgetSetup(note).config()["map"]]
```

```
['measured', 'no_line_100m', 'hidden_trees', 'image_quality', 'no_building']
```

`config()["map"]` es nuestra lista de diccionarios; `choice.values()`, los valores del diccionario, y `list(...)[0]`, el primero y único de ellos.

**La casa seleccionada, en un color que se vea.** Cuando hacemos clic en una fila de la tabla, la casa se selecciona en el mapa. Por defecto, QGIS rellena el objeto seleccionado con el amarillo de selección, y el relleno tapa el tejado y todo lo que hay alrededor. Hacemos la selección con un símbolo propio: un contorno cian grueso, sin relleno. La casa se ve a través de él, y no se puede confundir con la vecina. Cómo dibuja una capa los objetos seleccionados lo guardan sus **propiedades de selección**, `selectionProperties()`:

```python
selection = layer.selectionProperties()
```

El modo `CustomSymbol`: dibujar la selección con un símbolo propio:

```python
selection.setSelectionRenderingMode(Qgis.SelectionRenderingMode.CustomSymbol)
```

```python
selection.setSelectionSymbol(QgsFillSymbol.createSimple({"style": "no", "outline_color": "#00ffff", "outline_width": "1.2"}))
```

Comprobamos el color. Un símbolo está hecho de capas de símbolo; el nuestro tiene una sola, `symbolLayer(0)`, y el color de su contorno lo da `strokeColor()`:

```python
selection.selectionSymbol().symbolLayer(0).strokeColor().name()
```

```
'#00ffff'
```

`#00ffff` es cian: sobre la imagen verde y gris se ve bien, y no se parece al contorno rojo de las demás casas de la muestra. El widget y el símbolo de selección son ajustes de la capa en el proyecto, no en el archivo de la muestra, así que guardamos el proyecto (**Project → Save**).

**Cuántas filas faltan.** La regla «el resultado y la distancia concuerdan» se puede escribir con una expresión de QGIS. Una fila está lista si tiene `measured` y una distancia mayor que cero, o `no_line_100m` y una distancia de 100, o uno de los tres resultados sin medición y la distancia vacía:

```python
not_ready = "NOT coalesce((\"seen_note\" = 'measured' AND \"seen_distance_m\" > 0) OR (\"seen_note\" = 'no_line_100m' AND \"seen_distance_m\" = 100) OR (\"seen_note\" IN ('hidden_trees', 'image_quality', 'no_building') AND \"seen_distance_m\" IS NULL), false)"
```

`NOT` da la vuelta a la condición: seleccionamos las filas que **no** están listas. `coalesce(…, false)` hace falta por los campos vacíos: en QGIS, una comparación con un valor vacío no da «no», sino «vacío», y sin `coalesce` las filas vacías no entrarían ni en las listas ni en las no listas. `coalesce` cambia «vacío» por `false`. Seleccionamos las filas no listas y las contamos:

```python
layer.selectByExpression(not_ready)
```

```python
layer.selectedFeatureCount()
```

```
100
```

De momento, ninguna de las 100 está lista. Estas dos celdas las repetiremos al final de la comprobación: allí tiene que salir 0. Si no sale 0, en la tabla de atributos, abajo a la izquierda, elegimos **Show Selected Features**: quedarán solo las filas que hay que corregir. Quitamos la selección antes de trabajar: **Edit → Select → Deselect Features from All Layers**.

## Cómo comprobar una casa

Es un trabajo a mano, en la ortofoto, casa por casa. Las primeras casas van despacio: el ojo todavía no sabe qué buscar. Después se acostumbra, y cada casa lleva uno o dos minutos.

**Qué líneas buscamos.** En una imagen con un píxel de 25 cm, los conductores casi no se ven. La línea se reconoce por los apoyos.

- **Los apoyos metálicos** son torres de celosía. Desde arriba, son un cuadrado o un rectángulo claro de unos metros, con una sombra calada al lado. La sombra es larga, y el apoyo se ve mejor por ella que por sí mismo. Los apoyos están en línea recta a intervalos iguales, y en el bosque, bajo la línea, va una calle despejada y recta.
- **La sombra de un apoyo o de un poste** empieza en la base y cae hacia un lado, el mismo que las sombras de las casas. Al final de la sombra se suele ver un travesaño, una letra «T»: de él cuelgan los conductores. El apoyo mismo está donde la sombra **empieza**.
- **Los postes de madera y de hormigón dentro de los pueblos** no se distinguen en la imagen de una farola. Por eso, esas líneas no las marcamos: lo que no podemos reconocer con seguridad no lo anotamos.

```{figure} ../images/ch06-06-pylon.png
:alt: Un apoyo metálico de una línea en la ortofoto del PNOA, con mucho zoom: entre el bosque, una estructura de celosía clara con una cruceta transversal ancha; en la imagen no hay casas. Ortofoto PNOA CC BY 4.0 scne.es
:width: 80%

Un apoyo metálico de una línea en la ortofoto del PNOA, con mucho zoom: entre el bosque, una estructura de celosía clara con una cruceta transversal ancha; en la imagen no hay casas. Ortofoto PNOA CC BY 4.0 scne.es.
```

Así pues, marcamos solo las líneas de varios conductores sobre apoyos metálicos. La línea va en línea recta entre las **bases** de dos apoyos vecinos. Un apoyo solo no demuestra una línea: hacen falta al menos dos seguidos.

**Preparamos el mapa.**

1. En el panel **Layers** quitamos la marca de **todas** las capas, salvo la capa de la muestra `check_sample` y la capa de la ortofoto. Desactivamos también las capas con intervalos y distancias, y las tres capas de líneas. La línea primero la encontramos y la marcamos en la imagen, y solo después, si queremos, miramos si está en los mapas. Si no, el mapa nos diría dónde buscar, y la comprobación dejaría de ser independiente.
2. Clic derecho en `check_sample` → **Open Attribute Table**. Se abrirá una tabla de 100 filas.
3. En la tabla pulsamos el botón del lápiz, **Toggle Editing Mode**: ahora se pueden rellenar los campos.
4. Activamos la regla de medir: **View → Measure → Measure Line** (**Cmd+Shift+M** en macOS, **Ctrl+Shift+M** en Windows y Linux). En su ventana, abajo, ponemos las unidades **meters** y elegimos **Cartesian**: así la regla mide en el plano del mapa, igual que calcula nuestro script. La ventana no la cerramos: la apartamos a una esquina.

**Para cada fila de la tabla.**

1. Hacemos clic en el número de fila, a la izquierda: la casa se rodea de cian.
2. Pulsamos **Cmd+J** en macOS (**Ctrl+J** en Windows y Linux): el mapa va a la casa.
3. En la barra de estado, abajo en la ventana de QGIS, en el campo **Scale**, escribimos `2000` y pulsamos **Enter**. Ahora se ven unos 150 m en todas las direcciones alrededor de la casa. Para distinguir un apoyo, ponemos `1000` o `500`.
4. Buscamos la línea sobre apoyos metálicos más cercana a la casa. Si a menos de 100 m seguro que no hay ninguna, pasamos al paso 6.
5. Medimos. En la ventana de la regla pulsamos **New**. Un clic izquierdo, en la pared de la casa en cian más cercana a la línea. El segundo clic izquierdo, en la recta entre las bases de dos apoyos, en el punto más cercano a la casa; si lo más cercano es el propio apoyo, en su base. Un clic derecho, sin mover el ratón, termina la medición. En la columna **Segments** tiene que haber una sola fila; leemos **Total**.
6. Anotamos: en el campo `seen_note` elegimos el resultado de la lista, con doble clic en la celda. Si es `measured`, en `seen_distance_m` escribimos la distancia con una cifra decimal, con punto: `23.5`. Si es `no_line_100m`, escribimos `100`. Con los otros tres resultados, la distancia se deja vacía.
7. Cada diez casas guardamos: el botón **Save Edits** de la tabla.

Si dudamos, no adivinamos. Algo que parece un apoyo, pero no está claro si es una línea: resultado `image_quality`, sin distancia. Una cifra adivinada es peor que una vacía: la vacía dice con honradez «no se ve», y esas casas las contaremos después.

Cuando las 100 filas estén rellenas, otra vez **Save Edits** y desactivamos la edición con el botón **Toggle Editing Mode**. Repetimos en la consola las dos celdas del apartado «Preparamos la tabla para la comprobación»: `layer.selectByExpression(not_ready)` y `layer.selectedFeatureCount()`. La respuesta tiene que ser 0. Si no es 0, dejamos en la tabla solo las filas seleccionadas (**Show Selected Features**) y las corregimos. Guardamos el proyecto.

Dos cosas que no se pueden hacer. No se pueden activar las capas con intervalos y distancias mientras la comprobación no ha terminado: entonces la comprobación dejaría de ser ciega. Y no se puede cambiar una medición ya anotada después de ver la distancia calculada: si nos hemos equivocado, solo corregimos antes del recuento.

**Qué cambiamos por el camino y dejamos escrito.** La regla de `CHECKS.md` habla de la línea más cercana de cualquier tipo. En la práctica, solo marcamos las líneas sobre apoyos metálicos: los postes de los pueblos no se reconocen en la imagen. Así que no hemos medido exactamente lo que prometimos. En el trabajo pasa, y la salida es una sola: dejar escrito lo que hicimos de verdad, con la fecha y el motivo. Abrimos `CHECKS.md` de la carpeta de la herramienta y, al final del apartado `## Changes to these rules`, añadimos:

```
- **23 December 2026.** Distances: how the check was carried out (22 and 23 December 2026, after the draw). The outcome for each building was recorded as one of five values chosen from a list in the sample layer, fixed before the first building was measured: `measured` (a line is seen on the orthophoto and the distance is measured), `no_line_100m` (no line within 100 m; 100 m is recorded), `hidden_trees`, `image_quality` and `no_building` (no distance is recorded). The check was made blind: every other layer, the line maps included, was switched off, and each line was first recorded on the orthophoto and only afterwards compared with the maps. Only lines with several conductors on metal pylons were recorded. Lines on wooden poles inside villages and towns were not, because on the orthophoto such a pole cannot be told from a street lamp. This narrows the rule of the entry of 22 December 2026, which names the nearest overhead line of any kind. How the measured distances are compared with the computed bands is fixed in a separate dated entry before the two are joined.
```

La anotación dice tres cosas. Los cinco resultados de la lista, fijados antes de la primera medición. La comprobación a ciegas: todas las demás capas, también los mapas de líneas, estaban desactivadas, y cada línea la marcamos primero en la imagen y solo después la comparamos con los mapas. Y la desviación misma: solo se marcaron las líneas de varios conductores sobre apoyos metálicos, y eso es más restringido que lo que dice la regla del 22 de diciembre. La última frase es una promesa: con qué distancia calculada comparar nuestras mediciones lo anotaremos en una anotación aparte, con su fecha, antes de unir lo medido con lo calculado. Guardamos el archivo y anotamos el cambio en el historial:

```
git add CHECKS.md
git commit -m "Distance check carried out: five fixed outcomes, blind, lines on metal pylons only"
git push
```

Esta misma desviación la anotamos en el diario de registro del estudio, `docs/OSF-LOG.md`: lo llevamos nosotros para el LineReach study registrado, y está en el repositorio de LineReach [8]. Quien repita el trabajo con sus datos sin un estudio registrado no necesita llevarlo.

## Dato curioso

El generador del módulo `random` se llama Mersenne Twister. Lo describieron en 1998 Makoto Matsumoto y Takuji Nishimura [5]. La secuencia que da solo se repite al cabo de 2^19937 − 1 números [4], un número de seis mil cifras. Es tan grande que, en toda la vida del universo, ningún ordenador llegará a la repetición. El nombre viene de los números de Mersenne: así se llaman los números de la forma 2^n − 1, y 2^19937 − 1 es uno de ellos, además primo [5].

Para nosotros importa otra cosa. Este generador es bueno para simulaciones y muestras, pero la documentación de Python prohíbe usarlo para contraseñas y cifrado [4]: allí hace falta que sea impredecible. En nuestro caso es al revés: cualquiera que conozca la semilla tiene que poder repetir la muestra, y la repetibilidad es justo lo que hace falta.

## Secretos del programador

**Primero el orden, después el azar.** Una selección al azar de una lista toma los elementos por su posición en la lista. Si el orden de la lista no está fijado, la misma semilla en otro ordenador dará otras casas. Por eso, `sort()` antes de `sample()`.

**Lo que se hace una vez, se protege.** Un script que se puede volver a ejecutar, algún día se volverá a ejecutar. Para la muestra es peligroso: una muestra nueva o mediciones borradas. Por eso, el script de la muestra comprueba que el archivo todavía no existe, y si existe, se detiene.

**La comprobación a ciegas son los campos que no están.** La forma más segura de no ver el intervalo calculado es no tenerlo en la capa. Unir lo medido con lo calculado lo podremos hacer después, por la referencia catastral.

**Una lista en lugar de texto.** Cuando la respuesta es una de unas pocas opciones, su sitio es una lista, no un texto libre. La lista no admite erratas, mantiene los mismos criterios para cada objeto y después se cuenta con una sola línea de código.

**Se publica la regla, no las casas.** La semilla y la regla están en el repositorio abierto. Las referencias catastrales de las casas elegidas no se publican: con ellas se pueden encontrar casas concretas. Quien quiera comprobar la muestra la repetirá con la semilla sobre los mismos datos.

## Términos nuevos

| Término | Qué significa |
|---|---|
| ortofoto | una fotografía aérea ajustada al mapa: con ella se pueden medir distancias |
| capa ráster, `QgsRasterLayer(cadena, nombre, proveedor)` | una capa hecha de una imagen; para un servicio de mapas, el proveedor es `"wms"` |
| servicio de mapas (WMS) | un servicio que, a petición, entrega una imagen del sitio indicado |
| `identify(punto, formato)` | preguntar al proveedor qué sabe de ese punto |
| semilla (seed) | el número con el que el generador de números aleatorios empieza la secuencia |
| `random.Random(semilla)` | un generador de números aleatorios con la semilla indicada |
| `rng.sample(lista, n)` | elegir al azar n elementos distintos de una lista |
| `setdefault(clave, [])` | el valor de la clave; si la clave no existe, antes se pone una lista vacía |
| `native:retainfields` | algoritmo de Processing: dejar en la capa solo los campos indicados |
| archivo de comprobaciones, `config/checks.csv` | los tamaños de las muestras, los umbrales y la semilla de las comprobaciones de la herramienta |
| comprobación a ciegas | una comprobación en la que no se ve la respuesta que se comprueba |
| widget del campo | cómo se muestra y se edita un campo en la tabla de atributos y en el formulario del objeto (**Layer Properties → Attributes Form**) |
| Value Map, `QgsEditorWidgetSetup("ValueMap", {"map": lista})` | un widget de lista: se ve una cadena comprensible, y se escribe un valor corto |
| `setEditorWidgetSetup(número de campo, ajuste)` | ponerle un widget a un campo |
| `selectionProperties()` | cómo dibuja la capa los objetos seleccionados; `CustomSymbol`, con un símbolo propio |
| `coalesce(valor, sustituto)` | expresión de QGIS: si el valor está vacío, tomar el sustituto |
| `Counter` | cuenta cuántas veces aparece cada valor |
| capa de símbolo, `symbolLayer(0)` | un símbolo está hecho de capas de símbolo; `strokeColor()`, el color del contorno de una capa |

## Si algo falla

**`ValueError: checks.gpkg exists: the sample is drawn once and is not drawn again`**: la muestra ya está hecha. No es un error, sino una protección. Si el archivo de la muestra se ha estropeado y hay que empezar de nuevo, no basta con borrarlo y ejecutar el script: una muestra nueva con la misma semilla dará las mismas casas, pero lo ya medido se perderá. Entonces escribimos en `CHECKS.md` qué ha pasado, y solo después volvemos a hacer la muestra.

**`ValueError: the PNOA orthophoto did not open: check the internet connection`**: no hay conexión con el servicio del IGN. La ortofoto no está descargada en el disco: llega del servicio. Comprobamos internet y ejecutamos otra vez; si el archivo de la muestra ya está escrito, el script se detendrá en la primera comprobación, y entonces añadimos la capa de la ortofoto en la consola, como en la primera pieza.

**La imagen carga despacio: después de cada desplazamiento del mapa hay que esperar.** El servicio manda la imagen de nuevo con cada desplazamiento y cada zoom. No es un error: así funciona un servicio WMS. No estropea la comprobación, solo la alarga. Nosotros, para nuestras 100 casas, guardamos en el disco cuadrados de la imagen de 400 × 400 m alrededor de cada casa, de la misma capa del servicio y con la misma resolución de 0,25 m (está anotado en el registro de datos de la herramienta, D5 [9]), y los miramos en lugar del servicio. Para la comprobación no es obligatorio: la imagen del servicio y la de los cuadrados guardados es la misma.

**`KeyError: 'seed'`**: en el archivo de comprobaciones no está la línea de la semilla, o tiene una errata. La línea tiene que empezar por `distances,seed,`.

**La casa no está en la imagen.** La imagen es de 2023, y el catastro, de 2026. Una casa nueva puede no aparecer en la imagen. Elegimos el resultado `no_building` y dejamos vacío el campo de la distancia.

## Sus datos

El script de la muestra funciona para cualquier municipio de España: el servicio del PNOA cubre todo el país. Con sus datos, merece la pena mirar tres cosas.

**Si hay casas suficientes en el primer intervalo.** En Lena hay 53 edificios a menos de 10 metros de las líneas, y 20 de ellos son más de un tercio. Si en su primer intervalo hay menos de 20 edificios, el script se detendrá. Entonces hay que anotarlo en `CHECKS.md` antes de la muestra: por ejemplo, tomar todos los edificios del intervalo.

**De qué año es la imagen.** Pregunte a la capa `OI.MosaicElement` la fecha de la imagen en varios sitios de su municipio, no solo en el centro: el mosaico puede estar hecho de vuelos distintos. Cuanto más antigua sea la imagen, más casas no aparecerán.

**Si se ven las líneas.** Las líneas de alta tensión sobre apoyos metálicos se ven en cualquier imagen. Las de baja tensión, sobre postes de madera, a menudo junto a las carreteras y bajo los árboles, se ven peor. Si tiene muchas líneas así, habrá más casas sin medición, y según nuestra regla cuentan en contra de la herramienta.

## Tres preguntas para pensar

1. ¿Para qué anotar y publicar la semilla antes de la muestra, si la muestra es al azar de todos modos?

:::{dropdown} Respuesta
Sin anotarla, nadie puede comprobar que la semilla no se ha elegido a dedo: se podrían haber probado varias semillas y haberse quedado con la que daba casas cómodas. Una semilla publicada antes de la muestra demuestra que la selección se hizo de una sola forma y de antemano.
:::

2. ¿Por qué se han quitado de la capa de la muestra la distancia y el intervalo?

:::{dropdown} Respuesta
Para que la comprobación sea ciega. Sabiendo el intervalo calculado, sin querer se mide de forma que coincida: se pone el punto en la pared o en la línea un poco distinto. Si el campo no está, no hay nada que mirar.
:::

3. ¿Por qué una casa en la que no se ve la línea cuenta como no confirmada, en lugar de quitarla del recuento?

:::{dropdown} Respuesta
Si se quitan esas casas, somos nosotros quienes decidimos qué casas contar, y la proporción de confirmadas sube sola. Es aquello de lo que protege la muestra al azar. La regla estricta va en contra de la herramienta, pero a cambio se puede confiar en el resultado.
:::

## Tres ejercicios

1. ¿Cuántos edificios del primer intervalo no han entrado en la muestra? El diccionario `ids` de la lección.

:::{dropdown} Respuesta
```python
len(ids[1]) - 20
```

```
33
```

33 de 53.
:::

2. ¿Qué proporción de los edificios del primer intervalo ha entrado en la muestra, y qué proporción de los del quinto, en porcentaje?

:::{dropdown} Respuesta
```python
round(20 / len(ids[1]) * 100, 1), round(20 / len(ids[5]) * 100, 1)
```

```
(37.7, 0.8)
```

Del primer intervalo comprobaremos más de un tercio de los edificios; del quinto, menos del uno por ciento. Por eso se ha elegido la muestra «20 de cada intervalo». Si tomáramos 100 casas al azar de las 4183, en el primer intervalo caería de media una casa (53 de 4183, poco más del uno por ciento), y en el quinto, más de sesenta. Las casas más importantes, las más cercanas a las líneas, casi no se comprobarían.
:::

3. ¿Cuántas viviendas hay en los edificios del quinto intervalo, a 100 metros o más de una línea? La capa de intervalos es `buildings`.

:::{dropdown} Respuesta
```python
sum(f["numberOfDwellings"] for f in buildings.getFeatures() if f["band"] == 5)
```

```
5886
```

5886 viviendas.
:::

## Notas y fuentes

1. IGN, servicio WMS «Ortofotos PNOA máxima actualidad» (`pnoa-ma`): descripción del servicio (`GetCapabilities`): mosaico de distintas fechas y resoluciones, capa `OI.MosaicElement` con la fecha del vuelo, licencia «CC BY 4.0 scne.es». <https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.3.0> (consultado el 22.12.2026).
2. LineReach, reglas de comprobación `CHECKS.md` (tamaños de las muestras y umbrales: anotación del 16 de diciembre de 2026) y QGIS User Guide 4.4, Processing algorithms, Vector table: Retain fields. <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html#retain-fields>
3. QGIS Python API 4.4: `QgsRasterLayer` <https://qgis.org/pyqgis/4.4/core/QgsRasterLayer.html> ; `QgsRasterDataProvider.identify` <https://qgis.org/pyqgis/4.4/core/QgsRasterDataProvider.html> (consultado el 22.12.2026); `QgsRasterIdentifyResult.results` <https://qgis.org/pyqgis/4.4/core/QgsRasterIdentifyResult.html> (consultado el 27.12.2026).
4. Python 3.12, módulo `random`: Mersenne Twister, periodo 2^19937 − 1, no sirve para criptografía; qué se garantiza para la repetibilidad entre versiones. <https://docs.python.org/3.12/library/random.html>
5. M. Matsumoto, T. Nishimura, «Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator», ACM Transactions on Modeling and Computer Simulation, 8 (1), 1998, págs. 3–30. <https://doi.org/10.1145/272991.272995>
6. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): plan de análisis, apartado 9 (comprobaciones), apartado 10 (Lena, municipio exploratorio). <https://doi.org/10.17605/OSF.IO/2CF6X>
7. Las respuestas del código las obtuvimos el 22.12.2026 en QGIS 4.4.0 (macOS) con la capa de intervalos (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026) y en el servicio del PNOA del IGN. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
8. LineReach, diario de registro del estudio `docs/OSF-LOG.md`: la desviación del 23 de diciembre de 2026 (apartado 9, comprobación de distancias). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
9. LineReach, registro de datos `docs/DATA.md`, D5: la ortofoto del PNOA, guardada en el disco el 22 de diciembre de 2026 en cuadrados de 400 × 400 m alrededor de los edificios de la muestra. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/DATA.md>
