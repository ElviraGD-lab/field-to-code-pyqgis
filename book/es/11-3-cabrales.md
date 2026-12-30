---
title: "Cabrales: la misma herramienta en un lugar nuevo"
---

## Dónde lo dejamos

La herramienta LineReach está en la versión 0.4.1, y lleva la etiqueta `v0.4.1`. Las cuatro comprobaciones del cálculo en Lena están hechas. De las seis comprobaciones anotadas en `CHECKS.md` queda una: **Portability**, la portabilidad. La misma herramienta tiene que funcionar en un segundo municipio, Cabrales, sin cambiar ni una línea de código [1].

Hasta este momento no habíamos descargado ni abierto ni los edificios ni las líneas de Cabrales. Así estaba pensado: Lena es el lugar donde aprendimos y ajustamos la herramienta, y Cabrales, el lugar donde tiene que funcionar a la primera [2]. Por eso hoy la ejecución es una sola, y muestre lo que muestre, ese es el resultado.

En la segunda mitad de la lección, el complemento deja de ser un fin y se convierte en un instrumento de medida. Con él damos los dos primeros pasos del estudio LineReach study: medimos cuánto coinciden entre sí los tres mapas abiertos de líneas y cuánto depende de la elección del mapa el número de viviendas junto a las líneas. Los mapas de Lena ya los comparamos, así que, antes de calcular, diremos para qué sirve el estudio y en qué se diferencia el cálculo de hoy de los anteriores.

Los archivos de la lección. Los nombres nuevos:

| Archivo o carpeta | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_cabrales/` | **carpeta de Cabrales** | la nueva carpeta de trabajo del segundo municipio, organizada como `linereach_lena` |
| `linereach_cabrales/linereach_cabrales.qgz` | **proyecto de Cabrales** | un proyecto de QGIS nuevo |
| `scripts/11_03_line_maps.py` | **script de coincidencia de los mapas** | script nuevo: qué proporción de las líneas de un mapa está en otro |
| `scripts/11_03_dwellings_by_map.py` | **script de viviendas por mapa** | script nuevo: las viviendas a menos de 25 m de una línea para cuatro conjuntos de mapas |
| `scripts/11_03_time_by_band.py` | **script de tiempos por intervalo** | script nuevo: el tiempo de llegada por intervalos de distancia |

Los tres scripts nuevos están en la carpeta `scripts` de los dos proyectos y se ejecutan en cada uno.

Los archivos que modificamos hoy:

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| tres scripts de preparación de datos en la carpeta de Cabrales | el código y el nombre del municipio | pieza 2 |
| registro de datos `linereach/docs/DATA.md` | tres anotaciones de descargas | pieza 7 |
| registro de cambios `linereach/CHANGELOG.md` | dos entradas | pieza 7 |

El código de la herramienta y los archivos de ajustes hoy ni siquiera los abrimos.

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. Según el plan de versiones, la versión 0.9 son todas las comprobaciones de `CHECKS.md`, y la ejecución en Cabrales está entre ellas [1]. En el estudio LineReach study, Lena es el municipio exploratorio, y Cabrales, el confirmatorio [2]. En Lena ajustamos la herramienta, y por eso sus respuestas a las preguntas RQ1 y RQ2 son preliminares, mientras que las respuestas para Cabrales son las principales.

## Para qué sirve este estudio

Hasta aquí construíamos la herramienta. A partir de la cuarta pieza empieza otro trabajo, el estudio LineReach study, y en él la herramienta es solo un instrumento: con ella se mide. Por eso primero diremos qué queremos medir y a quién le hace falta.

**El problema.** Para prepararse ante una tormenta hay que saber dónde hay casas junto a las líneas aéreas. El trazado exacto de las líneas lo conocen las empresas a las que pertenecen y, por lo que sabemos, en la mayoría de los países, también en España, esos datos son cerrados [2]. Quedan los mapas abiertos. OpenStreetMap existe para cualquier lugar del mundo, y a menudo no hay nada más que él. En España se le suma la base nacional BTN, y en Asturias, además, el mapa regional de IDEAS, levantado en 2003.

**Lo que falta.** En los trabajos que hemos encontrado, los mapas abiertos de líneas se han comprobado casi siempre para las grandes líneas de transporte [2]. Junto a las casas rurales pasan otras líneas, las de distribución, y si están bien dibujadas casi nadie lo ha medido. Por eso la cifra «tantas viviendas junto a las líneas», calculada con un mapa abierto, tiene un error desconocido. Esa cifra la puede calcular cualquiera. Decir si se le puede creer, de momento, no puede nadie.

**Qué medimos.** Ese error. Tiene varias fuentes, y el estudio las toma una por una, en cuatro pasos [2]:

| Paso | Pregunta | De qué trata |
|---|---|---|
| RQ1 | ¿Están dibujadas las mismas líneas en los distintos mapas? | de la completitud del mapa: una línea puede no estar en él |
| RQ2 | ¿Cuánto cambia, según el mapa elegido, el número de viviendas a menos de 25 m de una línea? | de lo que los huecos del mapa le hacen a la respuesta que necesita la gente |
| RQ3 | ¿Cuánto cambia esa cifra porque la línea esté dibujada a unos metros de su sitio real? | de la posición: la línea está en el mapa, pero desplazada |
| H1 | ¿Hay más llamadas al servicio 112 por árboles sobre los cables, cables caídos y cortes de luz allí donde es mayor la proporción de viviendas junto a las líneas? | de si la cifra calculada tiene que ver con lo que pasa en realidad |

Hoy, los dos primeros pasos. El tercero y el cuarto piden otros cálculos y vienen después.

**Lo que ya vimos y en qué se diferencia el cálculo de hoy.** Que los mapas no coinciden no es una novedad para nosotros. Lo vimos cuando comparamos por primera vez los tres mapas de Lena, y otra vez cuando comprobamos las distancias sobre la ortofoto: en 47 edificios de 100, la línea visible en la imagen faltaba al menos en un mapa (registro de cambios de la herramienta, entrada del 23 de diciembre de 2026 [1]). Pero entonces aprendíamos, y hoy medimos, y las diferencias son tres.

- *El lugar.* Lena es el municipio en el que aprendimos y ajustamos la herramienta. Un resultado de un lugar así es un ejemplo. Hoy se le pone al lado Cabrales, cuyos datos no abrimos mientras el código no estuvo congelado con una etiqueta.
- *Las condiciones.* La propia manera de comparar la construimos paso a paso con los mapas de Lena, y entonces calculamos sobre una zona de 1 km alrededor del municipio. Hoy la manera está lista, y la aplicamos tal como está escrita en el plan: los mapas recortados por el límite del municipio, seis pares y dos tolerancias [2].
- *El paso siguiente.* Entonces nos quedamos en las palabras «los mapas no coinciden». Hoy traducimos la diferencia a viviendas. El porcentaje de longitud coincidente le sirve a un cartógrafo. Quien planifica la ayuda necesita otra cifra: cuántas viviendas junto a las líneas no verá si toma un solo mapa.

**Qué saldrá al final.** No un mapa más, sino una medida de la confianza en los que hay: cuánto puede equivocarse el recuento de viviendas hecho con un mapa abierto y de dónde viene ese error. El método se puede llevar a cualquier lugar donde haya OpenStreetMap, un segundo mapa de líneas y edificios. La respuesta también tiene un límite, y hay que decirlo desde el principio: dos municipios de una misma región de montaña son una medición para dos lugares, no una ley para todos.

## Preparación

**QGIS 4.4** está abierto, con el complemento LineReach instalado. En la consola:

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.1'
```

**La carpeta `linereach_lena`** está en su sitio, y en su `data` están `BTN_T_energia.gpkg`, `asturias-latest.osm.pbf` y `fire_stations.csv`.

**VS Code** está abierto con la carpeta de la herramienta `linereach`; `git status` responde `nothing to commit, working tree clean`.

## Qué queremos saber

Tres preguntas, por orden. La primera es sobre la herramienta; la segunda y la tercera son las preguntas del estudio RQ1 y RQ2.

1. ¿Funcionará la herramienta en un lugar nuevo si no se toca el código?
2. ¿Cuánto coinciden entre sí los tres mapas de líneas?
3. ¿Cuánto depende de qué mapa se tome el número de viviendas junto a las líneas?

Para la segunda y la tercera pregunta, las respuestas ingenuas salen solas. Los mapas dibujan la misma red, así que deberían coincidir casi por completo. Y si no coinciden del todo, el número de viviendas diferirá en el mismo porcentaje. Las dos respuestas las comprobaremos contando.

Para que se vea adónde vamos, diremos el resultado desde ya. La herramienta supera el lugar nuevo sin cambios. Los mapas se confirman entre sí entre el 71,5 y el 98,5 % de la longitud de las líneas. Y el número de viviendas junto a las líneas no difiere de un mapa a otro en unos pocos puntos: la cifra más alta es 1,8 veces la más baja en Cabrales y 2,6 veces en Lena. A continuación, cómo lo obtenemos y por qué sale así.

La idea de la lección:

```
   linereach_lena                          linereach_cabrales (new)
   data, scripts, project                  data, scripts, project
        |                                        |
        |   the same scripts,                    |  boundary, zones, three line maps,
        |   two constants changed  ----------->  |  buildings, parishes
        |                                        |
        |                                        v
        |                             plugin 0.4.1, one run, no change to the code
        |                                        |
        v                                        v
   three study scripts  <------ the same ------>  three study scripts
   (line maps, dwellings by map, time by band)
        |                                        |
        +-------------------+--------------------+
                            v
              two columns of numbers: Lena and Cabrales
```

El esquema se lee de arriba abajo, en dos columnas. A la izquierda, lo que ya tenemos. A la derecha, lo que construimos hoy: una segunda carpeta de trabajo con la misma organización. Los scripts de preparación de datos pasan a ella tal cual; solo cambian el código y el nombre del municipio. Después, una ejecución del complemento. Después, tres scripts nuevos, los mismos para los dos proyectos.

Siete piezas. Las tres primeras tratan de la herramienta; de la cuarta a la sexta va el estudio; en la séptima, las anotaciones:

1. **La carpeta y el proyecto de Cabrales.**
2. **Los datos de Cabrales con los mismos scripts.**
3. **Una sola ejecución del complemento.**
4. **La coincidencia de los tres mapas.**
5. **Las viviendas según el mapa.**
6. **El tiempo por intervalos de distancia.**
7. **Los documentos.**

La comprobación de la lección: la ejecución en Cabrales ha escrito los ocho archivos de resultados; el número de edificios a menos de 25 m del script de viviendas coincide con el del informe del complemento; la longitud de las líneas de la BTN dentro del límite, calculada en la consola de otra manera, coincide con la del script de coincidencia de los mapas; las viviendas junto a las líneas de un mapa, contadas a mano en la consola, coinciden con la fila del script de viviendas por mapa.

## Datos de partida

Las fuentes son las mismas que para Lena; no hay ninguna nueva. Solo volvemos a descargar lo que se refiere al propio Cabrales.

| Datos | De dónde | Para Cabrales |
|---|---|---|
| el límite y las parroquias | los servicios de IDEAS, por la red | los scripts los toman solos |
| las líneas de la BTN | `BTN_T_energia.gpkg`, toda España | el mismo archivo |
| las líneas y las carreteras de OpenStreetMap | `asturias-latest.osm.pbf`, toda Asturias | el mismo archivo |
| las líneas de IDEAS 1:5000 | el servicio de IDEAS, por la red | el script lo toma solo |
| los parques de bomberos | `fire_stations.csv`, toda Asturias | el mismo archivo |
| los edificios del Catastro | el servicio de descarga del Catastro | **archivo nuevo** `A.ES.SDGC.BU.33008.zip` |

El código de Cabrales en el INE es 33008, y su nombre en el servicio de IDEAS, `CABRALES`.

Los edificios los descargamos con el navegador, por el mismo camino que para Lena. Abrimos la lista de archivos de la gerencia del Catastro [3]:

<https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml>

Buscamos la entrada `33008-CABRALES buildings`. La fecha de su etiqueta `<updated>` es `2026-08-21`: la misma edición que la de Lena. La dirección del archivo comprimido de esa entrada:

```
https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/33/33008-CABRALES/A.ES.SDGC.BU.33008.zip
```

La pegamos en la barra de direcciones del navegador y guardamos el archivo; dónde ponerlo, lo diremos en la primera pieza. El tamaño del archivo, en nuestro caso, es de 1 043 131 bytes. El archivo comprimido no lo descomprimimos.

Las condiciones del Catastro son las mismas: los resultados se pueden mostrar, pero los propios archivos no se pueden distribuir.

## Pieza 1. La carpeta y el proyecto de Cabrales

Junto a la carpeta `linereach_lena` creamos la carpeta `linereach_cabrales`, y dentro, tres carpetas: `data`, `output` y `scripts`.

En `linereach_cabrales/data` copiamos de `linereach_lena/data` tres archivos comunes: `BTN_T_energia.gpkg`, `asturias-latest.osm.pbf` y `fire_stations.csv`. Ahí mismo ponemos el `A.ES.SDGC.BU.33008.zip` descargado.

En `linereach_cabrales/scripts` copiamos de `linereach_lena/scripts` ocho archivos:

```
04_01_municipalities.py
04_04_zones.py
05_01_lines_btn.py
05_02_lines_osm.py
05_03_lines_ideas.py
05_08_buildings.py
05_09_parishes.py
linereach_core.py
```

Los siete primeros son los scripts con los que preparamos los datos de Lena. El octavo, `linereach_core.py`, es un archivo corto a través del cual los scripts encuentran el núcleo en la carpeta de la herramienta.

Ahora, el proyecto. En QGIS: **Project → New**. Después, **Project → Properties…**, la pestaña **CRS**, en la búsqueda `25830`, y elegimos **ETRS89 / UTM zone 30N**. Después, **Project → Save As…**, la carpeta `linereach_cabrales` y el nombre de archivo `linereach_cabrales`. Comprobamos en la consola que está abierto el proyecto correcto:

```python
project = QgsProject.instance()
```

```python
home = Path(project.homePath())
```

```python
home.name
```

```
'linereach_cabrales'
```

**En pocas palabras:** la segunda carpeta de trabajo está organizada como la primera; en ella están los datos comunes, los edificios de Cabrales, los scripts y un proyecto vacío en EPSG:25830.

## Pieza 2. Los datos de Cabrales con los mismos scripts

Cuando escribimos los scripts de preparación de datos, todo lo que depende del lugar lo sacamos al comienzo del archivo, al paso `# Take the data`. Ahora eso compensa. En los siete scripts hay que cambiar tres líneas.

**Cambio: el script de zonas.** Abrimos `linereach_cabrales/scripts/04_04_zones.py`.

Antes:

```python
municipality_code = 33033        # Lena
```

Después:

```python
municipality_code = 33008        # Cabrales
```

**Cambio: el script de edificios.** Abrimos `linereach_cabrales/scripts/05_08_buildings.py`.

Antes:

```python
municipality_code = "33033"              # Lena, the code in the name of the cadastre file
```

Después:

```python
municipality_code = "33008"              # Cabrales, the code in the name of the cadastre file
```

En el comentario del comienzo de este archivo también cambiamos `municipality 33033 (Lena)` por `municipality 33008 (Cabrales)`.

**Cambio: el script de parroquias.** Abrimos `linereach_cabrales/scripts/05_09_parishes.py`.

Antes:

```python
municipality_name = "LENA"               # as the field concejo writes it: capital letters
```

Después:

```python
municipality_name = "CABRALES"           # as the field concejo writes it: capital letters
```

En los otros cuatro scripts no hay nada que cambiar: toman la zona y el límite del proyecto. En los comentarios de los siete archivos cambiamos el nombre del proyecto `linereach_lena.qgz` por `linereach_cabrales.qgz`, para que cada archivo diga la verdad sobre sí mismo.

Ejecutamos los scripts uno por uno, en este orden. Cada uno lo abrimos en el editor de la consola y pulsamos **Run Script**.

**Los municipios**, `04_01_municipalities.py`:

```
municipalities: 78 features, EPSG:25830, provider WFS
fields: ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
added to the project: save the project to keep it
```

**El límite y las zonas**, `04_04_zones.py`:

```
municipalities: 78 features, EPSG:25830
boundary: CABRALES (33008), 238.8 km2, perimeter 72.4 km
zone_1km: margin 1.0 km, 311.3 km2, between 238.8 and 314.3 km2
zone_20km: margin 20.0 km, 2756.1 km2, between 238.8 and 2943.0 km2
saved: boundary.gpkg, layers ['boundary', 'zone_1km', 'zone_20km']
added to the project: zone_20km, 1 feature, EPSG:25830
added to the project: zone_1km, 1 feature, EPSG:25830
added to the project: boundary, 1 feature, EPSG:25830
```

Cabrales es más pequeño que Lena: 238,8 km² frente a 318,4.

**Las líneas de la BTN**, `05_01_lines_btn.py`:

```
btn_spain: 18505 features, EPSG:4258
lines_btn: 16 features, EPSG:25830, 107.8 km
  01 (< 100 kV): 27.8 km
  02 (100-150 kV): 40.4 km
  03 (220 kV): 26.1 km
  04 (400 kV): 13.4 km
saved: lines.gpkg, layer lines_btn
added to the project: lines_btn, 16 features, EPSG:25830
```

**Las líneas de OpenStreetMap**, `05_02_lines_osm.py`:

```
osm_asturias: EPSG:4326, fields 10
power lines of Asturias: 3169 features
lines_osm: 48 features, EPSG:25830, 122.9 km
  0.4 kV: 0.2 km
  24.0 kV: 12.2 km
  30.0 kV: 10.9 km
  132.0 kV: 30.8 km
  220.0 kV: 26.1 km
  400.0 kV: 13.4 km
  no voltage tag: 29.2 km
saved: lines.gpkg, layer lines_osm
added to the project: lines_osm, 48 features, EPSG:25830
```

**Las líneas de IDEAS**, `05_03_lines_ideas.py`:

```
ideas_asturias: 11138 features in the service, EPSG:25830
in the rectangle of zone_1km: 135 features, the limit of the service is 1000
lines_ideas: 90 features, EPSG:25830, 120.1 km
saved: lines.gpkg, layer lines_ideas
added to the project: lines_ideas, 90 features, EPSG:25830
```

**Los edificios**, `05_08_buildings.py`:

```
A.ES.SDGC.BU.33008.building.gml: 3562 buildings, EPSG:25830
residential_buildings: 3025 buildings, 3260 dwellings, EPSG:25830
  residential buildings with 0 dwellings: 195
  dwellings in buildings of other use, not counted: 3 of 3263 (0.09%)
  residential buildings not inside the boundary: 0, with 0 dwellings
saved: buildings.gpkg, layer residential_buildings
added to the project: residential_buildings, 3025 features, EPSG:25830
```

**Las parroquias**, `05_09_parishes.py`:

```
parishes: 9, EPSG:25830
dwellings: all 3260, in parishes 3260, outside every parish 0 (0 buildings)
parishes with fewer than 5 residential buildings (numbers not published): 0
saved: parishes.gpkg, layer parishes
added to the project: parishes, 9 features, EPSG:25830
```

Guardamos el proyecto: **Project → Save**.

Los siete scripts han pasado a la primera. Ya se ve que Cabrales está hecho de otra manera. En Lena, a 4183 edificios residenciales les corresponden 8196 viviendas: allí hay una villa con edificios de pisos. En Cabrales, a 3025 edificios, 3260 viviendas: casi en todas partes, una casa es una vivienda. Las líneas de la zona miden entre 108 y 123 km en cada uno de los tres mapas, más o menos la mitad que en Lena. Parroquias hay 9, y no 24.

**En pocas palabras:** los datos de Cabrales están listos con los mismos scripts; han cambiado tres líneas, y las tres en el paso `# Take the data`.

## Pieza 3. Una sola ejecución del complemento

Esta es la comprobación de portabilidad. El código de la herramienta no lo hemos abierto. Los ajustes son los mismos. Solo cambian las entradas.

En la consola, con el proyecto de Cabrales abierto:

```python
layer_of = {name: project.mapLayersByName(name)[0] for name in ["boundary", "residential_buildings", "lines_btn", "lines_osm", "parishes"]}
```

```python
osm_lines = QgsVectorLayer(f"{home / 'data' / 'asturias-latest.osm.pbf'}|layername=lines", "osm_lines", "ogr")
```

```python
stations = QgsVectorLayer(f"{(home / 'data' / 'fire_stations.csv').as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326", "fire_stations", "delimitedtext")
```

```python
folder = home / "output" / "cabrales_0_4_1"
```

La ejecución. En la línea van los mismos catorce parámetros que para Lena; solo es distinto el texto `NOTE`. El servicio de los parques de bomberos es el mismo, `SEPA`: se encarga de Cabrales igual que de Lena.

```python
result = processing.run("linereach:municipality", {"BOUNDARY": layer_of["boundary"], "BUILDINGS": layer_of["residential_buildings"], "DWELLINGS": "numberOfDwellings", "LINES": [layer_of["lines_btn"], layer_of["lines_osm"]], "ROADS": osm_lines, "STATIONS": stations, "SERVICE": "SEPA", "SUBAREAS": layer_of["parishes"], "SUBAREA_NAME": "topo_ofi", "CRS": "EPSG:25830", "MARGIN": 20000, "SECTION": 500, "NOTE": "Cabrales (INE 33008); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13", "FOLDER": str(folder)})
```

QGIS se queda congelado un rato y devuelve el indicador de la consola sin errores.

```python
sorted(path.name for path in folder.iterdir())
```

```
['buildings.gpkg', 'completeness.gpkg', 'grid.gpkg', 'grid_dwellings.tif', 'grid_urgency.tif', 'run_report.txt', 'sections.gpkg', 'table_by_subarea.csv']
```

Los ocho archivos están en su sitio. El informe de ejecución entero:

```python
print((folder / "run_report.txt").read_text(encoding="utf-8"))
```

```
LineReach run report
tool: LineReach 0.4.1, algorithm linereach:municipality
run: 2026-12-29T20:01:43+01:00
QGIS: 4.4.0-Auckland
Python: 3.12.11
area and data dates: Cabrales (INE 33008); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13
CRS of the run: EPSG:25830
boundary: boundary, 1 features, file boundary.gpkg, SHA-256 e74759351c433d54b68fd528ce343f1a36d12594088028a1ff4d5a3e18f73864
buildings: residential_buildings, 3025 features, file buildings.gpkg, SHA-256 406df7158d1b1de4cf66b89b03935e3e110e5a468118a1dee96f2bef5976fd52; dwellings field numberOfDwellings
lines: lines_btn, 16 features, file lines.gpkg, SHA-256 7e4588812053eef1d42a6cdbc12e7d0bb38896ff8014944f98ce7926e8d92132; conductors inside substations left out: 0
lines: lines_osm, 48 features, file lines.gpkg, SHA-256 7e4588812053eef1d42a6cdbc12e7d0bb38896ff8014944f98ce7926e8d92132; conductors inside substations left out: 0
roads: osm_lines, features not counted, file asturias-latest.osm.pbf, SHA-256 de3596125e030686ad867f56065e668d8f038eae267aef0a519ce89e519d93f5
fire stations: fire_stations, 21 features, file fire_stations.csv, SHA-256 e3d209c8fb64d1a3ae759d626005b5497e2a1852a0f359063023a105695ccd26; service SEPA
sub-areas: parishes, 9 features, file parishes.gpkg, SHA-256 fb6b73a42d29a1edb77d5d2ef25ab36dab703f736fd72616820ddfcc2165336a; name field topo_ofi
settings: margin 20000 m, line section 500 m, grid cell 1000 m in EPSG:3035, numbers below 5 buildings not shown
settings: config/distance_bands.csv, SHA-256 dea403dbaf6d178f29b95fc71aebc0c6f84ffcc4d91f45f9932f6b8fa8b61c97
settings: config/road_speeds.csv, SHA-256 e30a61f18014cb29e6e6c0fe69715ed11f3357e9e8e73e086114fe35911d4a61
settings: config/urgency_matrix.csv, SHA-256 020aec63c2ebfeeda4a9dfdcbbf2efbcb56af45d8e3f384cd4af590fa3497e80
result: buildings: 3025; by band: {1: 59, 2: 153, 3: 426, 4: 953, 5: 1434}
result: travel time: stations by day ['Cangas de Onís', 'Llanes'], by night ['Cangas de Onís', 'Llanes']; 9746 road segments, 162854 nodes, 326245 edges; buildings with a travel time: 3025
result: urgency: class 1: 110 buildings, 137 dwellings, class 2: 242 buildings, 260 dwellings, class 3: 509 buildings, 537 dwellings, class 4: 643 buildings, 787 dwellings, class 5: 1521 buildings, 1539 dwellings
result: line sections: 494 of at most 500 m, 79 with buildings near them; buildings near a line: 1591
result: grid: 53 cells with residential buildings, 35 shown
result: table by sub-area: 50 rows, 19 hidden
result: completeness, lines_btn: on 2 of 2 layers 94.1 km, on 1 of 2 layers 1.5 km
result: completeness, lines_osm: on 2 of 2 layers 94.5 km, on 1 of 2 layers 14.3 km
files: ['buildings.gpkg', 'sections.gpkg', 'grid.gpkg', 'grid_urgency.tif', 'grid_dwellings.tif', 'table_by_subarea.csv', 'completeness.gpkg', 'run_report.txt']
```

Leemos el informe.

**La versión y los ajustes.** `LineReach 0.4.1`, y las tres sumas de comprobación de los archivos de ajustes son las mismas que en el informe de Lena: `dea403db…`, `e30a61f1…`, `020aec63…`. La herramienta y los ajustes son exactamente los que se congelaron con la etiqueta.

**Las distancias.** 3025 edificios; a menos de 10 m de una línea, 59; de 10 a 25 m, 153.

**El tiempo.** Hay tiempo de llegada para los 3025 edificios. Los parques de bomberos más cercanos son Cangas de Onís y Llanes; los dos están fuera de Cabrales.

**La urgencia.** Aquí está la gran diferencia con Lena. En Lena, las clases 1 y 2 sumaban 39 edificios, y una de ellas tenía menos de cinco. En Cabrales, en la clase 1 hay 110 edificios, y en la clase 2, 242. Casas pegadas a las líneas hay aquí más o menos las mismas que en Lena: 212 y 228 edificios a menos de 25 m. La diferencia está en otra cosa: se tarda más en llegar hasta ellas.

**La comprobación de portabilidad está superada:** la herramienta ha funcionado en un segundo municipio sin cambiar ni una línea de código ni de los ajustes.

Una salvedad sobre las carreteras. Cabrales está en el extremo oriental de Asturias, y nuestra descarga de OpenStreetMap es solo de Asturias. En ella no están las carreteras de las regiones vecinas. Hoy eso no ha influido en el resultado: todos los edificios tienen tiempo, y los dos parques de bomberos están en Asturias.

**En pocas palabras:** una ejecución, ocho archivos, ningún cambio; en Cabrales hay 352 edificios en las dos clases más urgentes.

## Pieza 4. La coincidencia de los tres mapas

A partir de aquí ya no comprobamos la herramienta. La usamos.

**Pregunta (RQ1).** Cuánto coinciden los tres mapas abiertos en por dónde van las líneas [2]. Es una pregunta sobre la completitud: si la línea está siquiera en el mapa.

**La respuesta ingenua.** Los mapas dibujan la misma red, así que deberían coincidir. Pero los hicieron personas distintas en momentos distintos: la BTN la mantiene un instituto nacional, OpenStreetMap lo dibujan voluntarios, y el mapa de IDEAS se levantó en 2003. Una línea puede estar en un mapa y faltar en otro. Una misma línea puede estar dibujada en dos mapas a unos metros de distancia.

**La manera ingenua de medirlo.** Comparar las longitudes: cuántos kilómetros de líneas hay en un mapa y cuántos en otro. No sirve. Longitudes iguales pueden salir de líneas distintas: en el primer mapa hay una línea y falta otra, en el segundo al revés, y la suma es la misma. Hace falta una medida que mire el lugar y no la suma. Lo veremos con las cifras de Lena.

**La regla.** Cómo medir está escrito de antemano en el plan [2]. Cada línea del primer mapa la sustituimos por puntos cada 5 m: un punto representa 5 m de línea. Para cada punto buscamos la distancia a la línea más próxima del segundo mapa. La proporción de puntos para los que esa distancia no pasa de 5 m es la proporción de la longitud del primer mapa que el segundo mapa confirma con una tolerancia de 5 m. La segunda tolerancia es de 10 m. Calculamos en los dos sentidos: «BTN to OSM» y «OSM to BTN» son cifras distintas, porque cada mapa puede saber lo que no sabe el otro.

Las tolerancias salen de la exactitud de la BTN: 5 m es su mayor error declarado, y 10 m, el doble.

Todos los mapas los recortamos por el límite del municipio. Esta decisión la anotamos en el registro del estudio antes de la etiqueta de la versión: en el plan dice «por municipio», y antes, para Lena, probamos a calcular sobre una zona de 1 km a su alrededor.

Junto al cálculo principal, el script hace dos cálculos adicionales, exploratorios. El primero: el segundo mapa lo recortamos 10 m más allá del límite, para que una línea que va justo a lo largo del límite, por fuera, no cuente como desaparecida. El segundo: para la BTN y OpenStreetMap buscamos solo la línea del segundo mapa de la misma clase de tensión.

Creamos el archivo `11_03_line_maps.py` en la carpeta `scripts` del proyecto de Cabrales. Lo analizamos por partes.

**Primera parte: los ajustes.**

```python
# Do the three maps of power lines agree inside the municipality? (question RQ1 of the LineReach study)
# For each pair of maps: the share of the length of the first map that has a line of the second map
# within 5 m and within 10 m, both directions; for BTN and OpenStreetMap also by voltage class.
# As registered: every map clipped to the boundary of the municipality.
# Exploratory: the second map clipped 10 m wider than the boundary; and lines of the same voltage class only.
# The same script runs in the project of any municipality that has the four layers.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003; Unidades Administrativas, 2026)
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core

LAYER_NAMES = {"BTN": "lines_btn", "OSM": "lines_osm", "IDEAS": "lines_ideas"}
STEP_M = 5                  # one point every 5 m of line: each point stands for 5 m
TOLERANCES_M = [5, 10]      # the registered tolerances: the maximum error of BTN and twice that
EDGE_M = 10                 # exploratory: the second map is clipped this much wider than the boundary
TARGET_CRS = "EPSG:25830"   # ETRS89 / UTM zone 30N, metres
```

**Segunda parte: cuatro funciones.**

```python
def clipped(lines: QgsVectorLayer, area: QgsVectorLayer) -> QgsVectorLayer:
    """The lines cut to the area."""
    return processing.run("native:clip", {"INPUT": lines, "OVERLAY": area, "OUTPUT": "memory:"})["OUTPUT"]


def nearest_distances(points: list, lines: list) -> list[float]:
    """Distance in metres from every point to the nearest of the lines; an empty list if there are no lines."""
    if not lines:
        return []
    index = QgsSpatialIndex(flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    for line in lines:
        index.addFeature(line)
    distances = []
    for point in points:
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min(index.geometry(line_id).distance(point.geometry()) for line_id in ids))
    return distances


def shares(distances: list[float]) -> str:
    """The shares of the distances within each tolerance, as text; a dash if there is nothing to compare with."""
    if not distances:
        return "       -          -"
    return "  ".join(f"{len([d for d in distances if d <= limit]) / len(distances):9.1%}" for limit in TOLERANCES_M)


def voltage_code(source: str, feature) -> str:
    """BTN voltage class of a line or of a point on it: the field of BTN, or the class of the OpenStreetMap tag."""
    if source == "BTN":
        return feature["tensi_0710"]
    return core.class_of_tag(feature["voltage"])
```

`clipped` recorta las líneas por un área. `nearest_distances` nos es conocida de la comparación de los mapas de Lena, con una diferencia: no recibe una capa, sino una lista de líneas, y construye ella misma con esa lista un índice espacial, con el método `addFeature`. Así se le puede dar no el mapa entero, sino solo las líneas de una clase. `shares` convierte una lista de distancias en dos proporciones, para 5 y para 10 m. `voltage_code` da la clase de tensión en los códigos de la BTN: en una línea de la BTN está en el campo `tensi_0710`, y en una línea de OpenStreetMap la calcula la función del núcleo `class_of_tag` a partir de la etiqueta `voltage`.

**Tercera parte: los datos, la selección, el cálculo.**

```python
# Take the data
project = QgsProject.instance()

# Check the input
layers = {}
for name in ["boundary"] + list(LAYER_NAMES.values()):
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    if found[0].crs().authid() != TARGET_CRS:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {TARGET_CRS}")
    layers[name] = found[0]
boundary = layers["boundary"]
if boundary.featureCount() != 1:
    raise ValueError(f"boundary has {boundary.featureCount()} features, expected exactly 1")

# Select: every map inside the boundary, and inside the boundary made 10 m wider
wider = processing.run("native:buffer", {"INPUT": boundary, "DISTANCE": EDGE_M, "OUTPUT": "memory:"})["OUTPUT"]
inside = {source: clipped(layers[name], boundary) for source, name in LAYER_NAMES.items()}
inside_wider = {source: clipped(layers[name], wider) for source, name in LAYER_NAMES.items()}

# Calculate
points = {}
print("length of the lines inside the boundary:")
for source in LAYER_NAMES:
    layer = processing.run("native:pointsalonglines", {"INPUT": inside[source], "DISTANCE": STEP_M, "OUTPUT": "memory:"})["OUTPUT"]
    points[source] = list(layer.getFeatures())
    km = sum(line.geometry().length() for line in inside[source].getFeatures()) / 1000
    print(f"  {source:6} {inside[source].featureCount():4} lines  {km:6.1f} km  {len(points[source]):6} points")
pairs = [(first, second) for first in LAYER_NAMES for second in LAYER_NAMES if first != second]
lines_inside = {source: list(inside[source].getFeatures()) for source in LAYER_NAMES}
lines_wider = {source: list(inside_wider[source].getFeatures()) for source in LAYER_NAMES}
strict = {pair: nearest_distances(points[pair[0]], lines_inside[pair[1]]) for pair in pairs}
with_edge = {pair: nearest_distances(points[pair[0]], lines_wider[pair[1]]) for pair in pairs}
```

Tres diccionarios con las mismas claves, `BTN`, `OSM` e `IDEAS`: el mapa dentro del límite, el mapa dentro del límite con un margen de 10 m y los puntos a lo largo del mapa. La lista `pairs` son los seis pares «primer mapa, segundo mapa». Para cada par, las distancias se calculan dos veces: `strict`, tal como está escrito en el plan, y `with_edge`, con el margen.

**Cuarta parte: la comprobación y la impresión.**

```python
# Check the result
for pair in pairs:
    if len(strict[pair]) != len(points[pair[0]]) or len(with_edge[pair]) != len(points[pair[0]]):
        raise ValueError(f"{pair}: the number of distances differs from the number of points")
    if any(wide > narrow + 0.001 for narrow, wide in zip(strict[pair], with_edge[pair])):
        raise ValueError(f"{pair}: a distance grew when the second map was clipped wider")

header = "  ".join(f"within {limit:2} m" for limit in TOLERANCES_M)
print(f"share of the length of the first map with a line of the second map nearby ({header}):")
print("  as registered, both maps inside the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(strict[pair])}")
print(f"  exploratory, the second map {EDGE_M} m wider than the boundary:")
for pair in pairs:
    print(f"    {pair[0]:5} to {pair[1]:5} {shares(with_edge[pair])}")

print("by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
print("  class        km    as registered, any line of the second map    exploratory, lines of the same class only")
for first, second in [("BTN", "OSM"), ("OSM", "BTN")]:
    codes = [voltage_code(first, point) for point in points[first]]
    for code in sorted(set(codes)):
        of_class = [point for point, point_code in zip(points[first], codes) if point_code == code]
        to_any = [d for d, point_code in zip(strict[(first, second)], codes) if point_code == code]
        same_class = [line for line in lines_inside[second] if voltage_code(second, line) == code]
        to_same = nearest_distances(of_class, same_class)
        print(f"  {first:5} to {second:5} {code:10} {len(of_class) * STEP_M / 1000:6.1f}   {shares(to_any)}        {shares(to_same)}")
```

Las comprobaciones son dos. Tiene que haber tantas distancias como puntos. Y una distancia no puede crecer cuando el segundo mapa se ha recortado más amplio: en él hay más líneas, o las mismas.

Guardamos el archivo y pulsamos **Run Script**. La respuesta para Cabrales:

```
length of the lines inside the boundary:
  BTN      15 lines    95.5 km   19115 points
  OSM      43 lines   108.8 km   21781 points
  IDEAS    80 lines   106.9 km   21429 points
share of the length of the first map with a line of the second map nearby (within  5 m  within 10 m):
  as registered, both maps inside the boundary:
    BTN   to OSM       96.4%      98.5%
    BTN   to IDEAS     78.2%      88.3%
    OSM   to BTN       84.8%      86.9%
    OSM   to IDEAS     74.2%      86.0%
    IDEAS to BTN       69.9%      78.8%
    IDEAS to OSM       75.4%      87.0%
  exploratory, the second map 10 m wider than the boundary:
    BTN   to OSM       96.4%      98.5%
    BTN   to IDEAS     78.2%      88.3%
    OSM   to BTN       84.8%      86.9%
    OSM   to IDEAS     74.2%      86.0%
    IDEAS to BTN       69.9%      78.8%
    IDEAS to OSM       75.4%      87.0%
by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  class        km    as registered, any line of the second map    exploratory, lines of the same class only
  BTN   to OSM   01           26.9       94.7%      98.2%            30.5%      34.2%
  BTN   to OSM   02           36.0       94.4%      97.3%            63.1%      66.0%
  BTN   to OSM   03           21.4      100.0%     100.0%           100.0%     100.0%
  BTN   to OSM   04           11.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   01           22.3       86.9%      91.1%            36.8%      41.3%
  OSM   to BTN   02           27.8       93.1%      96.8%            81.6%      85.4%
  OSM   to BTN   03           21.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   04           11.4      100.0%     100.0%           100.0%     100.0%
  OSM   to BTN   no tag       26.1       55.1%      56.2%               -          -
```

Copiamos este mismo archivo en `linereach_lena/scripts`, abrimos el proyecto `linereach_lena.qgz` y lo ejecutamos allí. La respuesta para Lena:

```
length of the lines inside the boundary:
  BTN      40 lines   202.5 km   40512 points
  OSM     100 lines   205.1 km   41074 points
  IDEAS   271 lines   226.4 km   45428 points
share of the length of the first map with a line of the second map nearby (within  5 m  within 10 m):
  as registered, both maps inside the boundary:
    BTN   to OSM       82.7%      86.5%
    BTN   to IDEAS     77.9%      82.8%
    OSM   to BTN       81.7%      85.9%
    OSM   to IDEAS     72.1%      79.1%
    IDEAS to BTN       69.8%      74.3%
    IDEAS to OSM       65.3%      71.5%
  exploratory, the second map 10 m wider than the boundary:
    BTN   to OSM       82.7%      86.5%
    BTN   to IDEAS     77.9%      82.8%
    OSM   to BTN       81.7%      85.9%
    OSM   to IDEAS     72.1%      79.1%
    IDEAS to BTN       69.8%      74.3%
    IDEAS to OSM       65.3%      71.5%
by voltage class of the first map (01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  class        km    as registered, any line of the second map    exploratory, lines of the same class only
  BTN   to OSM   01          119.1       74.0%      77.7%            66.7%      70.1%
  BTN   to OSM   02            2.9       88.9%      89.8%               -          -
  BTN   to OSM   03           29.1       94.5%      99.1%            94.5%      99.1%
  BTN   to OSM   04           51.4       95.8%      99.5%            95.8%      99.5%
  OSM   to BTN   01          104.5       78.7%      82.9%            76.1%      80.1%
  OSM   to BTN   03           29.1       94.5%      99.1%            94.4%      99.0%
  OSM   to BTN   04           51.4       95.8%      99.5%            95.8%      99.5%
  OSM   to BTN   no tag       20.4       43.6%      48.1%               -          -
```

Después volvemos a abrir el proyecto de Cabrales.

Qué dicen las cifras.

**La longitud.** Dentro de Cabrales, los mapas dan 95,5, 108,8 y 106,9 km de líneas; dentro de Lena, 202,5, 205,1 y 226,4 km. Miremos la BTN y OpenStreetMap en Lena. En qué porcentaje es más largo el segundo que el primero:

```python
round(100 * 205.1 / 202.5 - 100, 1)
```

```
1.3
```

Por longitud, estos dos mapas son casi iguales. Pero las filas `BTN to OSM` y `OSM to BTN` de Lena dicen otra cosa: junto a la línea de un mapa hay una línea del otro solo en el 82,7 y el 81,7 % de la longitud. Más de una sexta parte de cada mapa son líneas que no están en el otro. Comparando longitudes, esto no se habría visto.

**La posición.** En Cabrales, casi todo lo que conoce la BTN está también en OpenStreetMap: el 96,4 % a menos de 5 m. Lo contrario no es cierto: solo el 84,8 % de las líneas de OpenStreetMap tienen al lado una línea de la BTN. Aquí OpenStreetMap sabe más. En Lena, los dos mapas coinciden peor, y por igual en los dos sentidos: alrededor del 82 % a menos de 5 m. Los pares con el mapa de IDEAS coinciden menos: a menos de 5 m, entre el 65 y el 78 % en los dos municipios.

**Por clase de tensión.** Las líneas grandes, de 220 y 400 kV, los mapas las ven igual: entre el 94,5 y el 100 %. La diferencia está en las líneas de menos de 100 kV y en las líneas de OpenStreetMap sin la tensión anotada: esas líneas tienen al lado una línea de la BTN más o menos en la mitad de los casos. Y junto a las casas de los pueblos pasan precisamente las líneas de clase baja.

**Los cálculos exploratorios.** El margen de 10 m junto al límite no ha cambiado ni una cifra: las filas del segundo bloque repiten las del primero. El borde del municipio no influye en la respuesta. El cálculo «solo de su propia clase» ha mostrado otra cosa. En Cabrales, el 94,7 % de la longitud de las líneas de la BTN de menos de 100 kV tiene al lado una línea de OpenStreetMap, pero una línea de la misma clase solo el 30,5 %. Es decir, los mapas a menudo coinciden en por dónde va una línea y no coinciden en qué tensión tiene, o en OpenStreetMap la tensión no está anotada.

**Respuesta a la primera pregunta.** Los tres mapas no muestran la misma red. Con una tolerancia de 10 m, un mapa confirma entre el 71,5 y el 86,5 % de la longitud de otro en Lena, y entre el 78,8 y el 98,5 % en Cabrales. Las líneas de transporte coinciden casi por completo; los mapas difieren allí donde las líneas van hacia las casas.

**Qué significa.** Para quien toma un solo mapa abierto, es el primer aviso: un mapa no es toda la red, y en él faltan precisamente las líneas para las que hacemos el cálculo. Pero el porcentaje de longitud todavía no dice cuántas viviendas se pierden por ello. De eso trata la segunda pregunta.

**En pocas palabras:** la coincidencia de los mapas está medida en los dos sentidos para seis pares; las líneas grandes coinciden, y las pequeñas, no.

## Pieza 5. Las viviendas según el mapa

**Pregunta (RQ2).** Cuánto depende de qué mapa se tome el número de viviendas a menos de 25 m de una línea [2]. Esta ya no es una pregunta sobre los mapas, sino sobre la respuesta para la que se hace todo.

**La respuesta ingenua.** La BTN y OpenStreetMap coinciden en un 82–98 %, así que el número de viviendas según uno y otro diferirá en esos mismos pocos puntos, como mucho en una quinta parte.

**Por qué puede fallar.** Sería cierta si las casas estuvieran igual de densas a lo largo de todas las líneas. Pero acabamos de ver dónde exactamente difieren los mapas: las líneas grandes coinciden, y las de menos de 100 kV, no. A los pueblos van precisamente las líneas de clase baja. Un mapa que pierde esas líneas pierde pocos kilómetros y, quizá, muchas casas.

**Lo comprobamos a mano con un par de mapas.** En la consola, en el proyecto de Cabrales. Tomamos la capa de edificios residenciales y las líneas de la BTN como una lista de geometrías:

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
btn_geometries = [line.geometry() for line in project.mapLayersByName("lines_btn")[0].getFeatures()]
```

```python
len(btn_geometries)
```

```
16
```

Ahora, los edificios a los que la línea de la BTN más próxima está a menos de 25 m. Para cada edificio, `min` toma la menor de dieciséis distancias:

```python
near_btn = [building for building in buildings.getFeatures() if min(line.distance(building.geometry()) for line in btn_geometries) < 25]
```

```python
len(near_btn)
```

```
115
```

```python
sum(building["numberOfDwellings"] or 0 for building in near_btn)
```

```
147
```

115 edificios, con 147 viviendas. La forma `or 0` cuenta como cero un campo de viviendas vacío. Lo mismo para OpenStreetMap:

```python
osm_geometries = [line.geometry() for line in project.mapLayersByName("lines_osm")[0].getFeatures()]
```

```python
near_osm = [building for building in buildings.getFeatures() if min(line.distance(building.geometry()) for line in osm_geometries) < 25]
```

```python
len(near_osm)
```

```
207
```

```python
sum(building["numberOfDwellings"] or 0 for building in near_osm)
```

```
257
```

Según la BTN, 147 viviendas; según OpenStreetMap, 257. Qué proporción de la segunda cifra es la primera:

```python
round(100 * 147 / 257, 1)
```

```
57.2
```

Pongamos lado a lado dos cifras del mismo par de mapas en Cabrales. Hay una línea de la BTN a menos de 5 m en el 84,8 % de la longitud de las líneas de OpenStreetMap. Y viviendas, la BTN encuentra el 57,2 % de las que encuentra OpenStreetMap. Falta el 15 % de los kilómetros y el 43 % de las viviendas. La respuesta ingenua no ha pasado.

**La regla.** Para todos los mapas calculamos tal como está escrito de antemano en el plan [2]. Los edificios son los mismos. La distancia a la línea más próxima la calculamos cuatro veces: solo con OpenStreetMap, solo con la BTN, solo con IDEAS y con la BTN y OpenStreetMap juntos, como hace la propia herramienta. Cada vez sumamos las viviendas de los edificios a menos de 25 m. No hace falta volver a programar la distancia: el complemento tiene el algoritmo **Distance to power lines**, `linereach:distances`, y la lista de mapas de líneas es su entrada normal.

El script hace lo mismo que acabamos de hacer a mano, pero con el algoritmo del complemento y para cuatro conjuntos de mapas. Del algoritmo recibe tres cosas que en nuestras celdas no había: los conductores dentro de las subestaciones están quitados, los edificios están repartidos por intervalos de distancia, y de cada ejecución queda escrito un informe.

Creamos `11_03_dwellings_by_map.py`.

**Primera parte: los ajustes, los datos, la entrada.**

```python
# How much does the number of dwellings near lines depend on the map of lines? (question RQ2 of the LineReach study)
# The algorithm "Distance to power lines" of the plugin runs four times on the same residential buildings:
# with OpenStreetMap alone, BTN alone, IDEAS alone, and BTN and OpenStreetMap together (what the tool uses).
# For each run: buildings and dwellings nearer than 25 m, dwellings by distance band, and the difference from
# the run with BTN and OpenStreetMap together. Only totals of the municipality; a count of 1 to 4 buildings is not shown.
# The same script runs in the project of any municipality that has the layers named in RUNS.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003);
# Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

from pathlib import Path

import processing
from qgis.core import QgsProject

import linereach_core as core

NEAR_M = 25                 # the registered threshold: dwellings nearer than 25 m to a mapped line
MIN_BUILDINGS = 5           # a count below this is not shown
DWELLINGS_FIELD = "numberOfDwellings"
RUNS = {"OSM": ["lines_osm"], "BTN": ["lines_btn"], "IDEAS": ["lines_ideas"], "BTN+OSM": ["lines_btn", "lines_osm"]}
REFERENCE = "BTN+OSM"

# Take the data
project = QgsProject.instance()
project_folder = Path(project.homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
near_bands = [band.band for band in bands if band.to_m is not None and band.to_m <= NEAR_M]
report_folder = project_folder / "output" / "dwellings_by_map"

# Check the input
needed = ["residential_buildings"]
for line_names in RUNS.values():
    needed += [name for name in line_names if name not in needed]
layers = {}
for name in needed:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}: run the script that makes it first")
    layers[name] = found[0]
if not near_bands:
    raise ValueError(f"no distance band ends at or below {NEAR_M} m")
report_folder.mkdir(exist_ok=True)
```

`RUNS` son cuatro ejecuciones: el nombre y la lista de capas de líneas. Qué quiere decir «a menos de 25 m» el script lo averigua por el archivo de intervalos: son los intervalos cuyo límite superior no pasa de 25 m, en nuestro caso el primero y el segundo. Qué capas tienen que estar en el proyecto el script lo deduce él solo de `RUNS`: en la lista `needed` entran la capa de edificios y cada nombre de capa de líneas una sola vez. Por eso, para añadir o quitar un mapa basta con cambiar `RUNS`.

**Segunda parte: cuatro ejecuciones.**

```python
# Calculate
table = {}                               # run -> band -> [buildings, dwellings]
for label, line_names in RUNS.items():
    result = processing.run("linereach:distances", {
        "BUILDINGS": layers["residential_buildings"], "LINES": [layers[name] for name in line_names],
        "CRS": "EPSG:25830", "NOTE": f"dwellings by map of lines: {label}",
        "OUTPUT": "memory:", "REPORT": str(report_folder / f"report_{label.replace('+', '_')}.txt")})
    by_band = {band.band: [0, 0] for band in bands}
    for building in result["OUTPUT"].getFeatures():
        by_band[building["band"]][0] += 1
        by_band[building["band"]][1] += building[DWELLINGS_FIELD] or 0
    table[label] = by_band
```

El resultado de cada ejecución es una capa de edificios con el campo `band` en memoria, `"OUTPUT": "memory:"`; al disco solo se escribe el informe de ejecución, en la carpeta `output/dwellings_by_map`. Para cada intervalo acumulamos dos cifras: los edificios y las viviendas.

**Tercera parte: la comprobación y la impresión.**

```python
# Check the result
totals = {label: (sum(row[0] for row in table[label].values()), sum(row[1] for row in table[label].values())) for label in RUNS}
if len(set(totals.values())) != 1:
    raise ValueError(f"the four runs do not hold the same buildings and dwellings: {totals}")
buildings_total, dwellings_total = totals[REFERENCE]
print(f"residential buildings {buildings_total}, dwellings {dwellings_total}; nearer than {NEAR_M} m: bands {near_bands}")
print(f"{'lines':8} {'buildings':>9} {'dwellings':>9} {'share':>6} {'difference':>10}   dwellings by band")
near_reference = sum(table[REFERENCE][band][1] for band in near_bands)
for label in RUNS:
    near_buildings = sum(table[label][band][0] for band in near_bands)
    near_dwellings = sum(table[label][band][1] for band in near_bands)
    by_band = [str(row[1]) if row[0] == 0 or row[0] >= MIN_BUILDINGS else "not shown" for row in table[label].values()]
    if 0 < near_buildings < MIN_BUILDINGS:
        print(f"{label:8} {'not shown':>9}")
    else:
        print(f"{label:8} {near_buildings:9} {near_dwellings:9} {near_dwellings / dwellings_total:6.1%} {near_dwellings - near_reference:+10}   {', '.join(by_band)}")
```

La comprobación es una sola, pero importante: en las cuatro ejecuciones tiene que haber el mismo número de edificios y de viviendas. La comparación solo tiene sentido si cambia una sola cosa: el mapa. Los recuentos de uno a cuatro edificios el script no los imprime.

Guardamos y **Run Script**. La respuesta para Cabrales:

```
residential buildings 3025, dwellings 3260; nearer than 25 m: bands [1, 2]
lines    buildings dwellings  share difference   dwellings by band
OSM            207       257   7.9%         -4   86, 171, 445, 1099, 1459
BTN            115       147   4.5%       -114   59, 88, 239, 669, 2205
IDEAS          152       171   5.2%        -90   46, 125, 306, 881, 1902
BTN+OSM        212       261   8.0%         +0   88, 173, 459, 1087, 1453
```

El mismo archivo lo copiamos en `linereach_lena/scripts` y lo ejecutamos en el proyecto de Lena:

```
residential buildings 4183, dwellings 8196; nearer than 25 m: bands [1, 2]
lines    buildings dwellings  share difference   dwellings by band
OSM            153       204   2.5%       -193   41, 163, 335, 813, 6844
BTN            156       272   3.3%       -125   126, 146, 476, 1150, 6298
IDEAS          309       540   6.6%       +143   124, 416, 476, 1399, 5781
BTN+OSM        228       397   4.8%         +0   151, 246, 569, 1344, 5886
```

Las columnas: los edificios y las viviendas a menos de 25 m, la proporción sobre todas las viviendas del municipio, la diferencia con la ejecución `BTN+OSM` y las viviendas por los cinco intervalos. Las filas `BTN` y `OSM` de Cabrales repiten nuestro recuento a mano: 115 edificios y 147 viviendas, 207 y 257.

**Cabrales.** Con los dos mapas juntos, junto a las líneas hay 261 viviendas. OpenStreetMap solo da casi lo mismo, 257. La BTN sola, 147, algo más de la mitad. IDEAS solo, 171.

**Lena.** Con los dos mapas juntos, 397 viviendas. OpenStreetMap solo, 204; la BTN sola, 272. E IDEAS solo, 540: más que los otros dos mapas juntos.

Por qué en Lena el mapa de 2003 encuentra más viviendas junto a las líneas, con estas cifras no se puede decir. Caben las dos explicaciones: en él hay líneas junto a casas que no están en los mapas nuevos, o parte de sus líneas se han soterrado desde entonces. Distinguir una cosa de otra solo lo puede hacer una comprobación sobre el terreno o con una imagen.

**Respuesta a la segunda pregunta.** El número de viviendas junto a las líneas depende mucho del mapa. Respecto a lo que calcula la herramienta, un solo mapa da entre −114 y −4 viviendas en Cabrales, y entre −193 y +143 en Lena. Incluso el signo de la diferencia, para un mismo mapa, es distinto en los dos municipios: IDEAS se queda corto en Cabrales y se pasa en Lena. Por eso la herramienta toma dos mapas a la vez, y por eso junto al resultado pone el mapa de completitud.

Cuántas veces es mayor la cifra más alta que la más baja, en Cabrales y en Lena:

```python
round(261 / 147, 1)
```

```
1.8
```

```python
round(540 / 204, 1)
```

```
2.6
```

**Las dos respuestas juntas.** Los mapas se confirman entre sí entre el 71,5 y el 98,5 % de la longitud de las líneas, con una tolerancia de 10 m. Y en el número de viviendas junto a las líneas según uno u otro, la cifra más alta es 1,8 veces la más baja en Cabrales y 2,6 veces en Lena. Una diferencia pequeña entre los mapas da una diferencia grande en la respuesta, porque los mapas difieren allí donde vive la gente. Para cualquiera que calcule con un solo mapa abierto, de aquí sale una conclusión práctica: el número de viviendas junto a las líneas se da junto con el nombre del mapa, y una cifra así es una estimación, no un recuento.

**Lo que todavía no sabemos.** Quedan dos pasos del estudio. Una línea que está en el mapa está dibujada con un error de unos metros; cuánto mueve eso el número de viviendas es la pregunta RQ3. Y si el número de viviendas junto a las líneas tiene que ver con lo que pasa de verdad en una tormenta es la comprobación H1, en 78 municipios de Asturias.

**En pocas palabras:** los mismos edificios, cuatro conjuntos de mapas; la respuesta varía casi al doble en Cabrales y más del doble en Lena.

## Pieza 6. El tiempo por intervalos de distancia

Esta pieza no responde a ninguna de las cuatro preguntas del estudio. Es una tabla exploratoria que lo acompaña [2]: describe dos lugares, y de ella no se saca la conclusión principal. El informe del complemento nombra las clases de urgencia, pero no muestra el tiempo en sí. Lo miramos por intervalos de distancia.

Creamos `11_03_time_by_band.py`. Es corto, y lo leemos entero.

```python
# Travel time of a fire engine by distance band, for the run of one municipality (exploratory in the LineReach study).
# For each distance band: residential buildings, dwellings, and the median and the longest travel time, by day and by night.
# Only totals; a band with 1 to 4 buildings is not shown. Travel time is a lower bound: the road at the legal speed limit only.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright; fire stations: our table (data/fire_stations.csv);
# Obra derivada de BTN 2026 CC-BY 4.0 ign.es; Derived from Dirección General del Catastro, INSPIRE Buildings.
# Run it from the Python Console editor (Run Script), with the project of the municipality open.

import statistics
from pathlib import Path

from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

RUN_FOLDER = "lena_checks"               # the folder of the run inside output/
MIN_BUILDINGS = 5                        # a count below this is not shown

# Take the data
project_folder = Path(QgsProject.instance().homePath())
tool_folder = project_folder.parent / "linereach"
bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
buildings = QgsVectorLayer(str(project_folder / "output" / RUN_FOLDER / "buildings.gpkg"), "run_buildings", "ogr")

# Check the input
if not buildings.isValid():
    raise ValueError(f"no buildings.gpkg in output/{RUN_FOLDER}: run the plugin first, or correct RUN_FOLDER")

# Calculate
rows = {band.band: {"buildings": 0, "dwellings": 0, "day": [], "night": []} for band in bands}
no_time = 0
for building in buildings.getFeatures():
    row = rows[building["band"]]
    row["buildings"] += 1
    row["dwellings"] += building["numberOfDwellings"] or 0
    if building["minutes_day"] is None or building["minutes_night"] is None:
        no_time += 1
    else:
        row["day"].append(building["minutes_day"])
        row["night"].append(building["minutes_night"])

# Check the result
if sum(row["buildings"] for row in rows.values()) != buildings.featureCount():
    raise ValueError("the bands do not add up to the buildings of the run")
print(f"run {RUN_FOLDER}: {buildings.featureCount()} buildings, without a travel time {no_time}")
print(f"{'band':24} {'buildings':>9} {'dwellings':>9}   day: median, longest   night: median, longest (minutes)")
for band in bands:
    row = rows[band.band]
    label = f"{band.band}: {band.from_m:g}-{band.to_m:g} m" if band.to_m is not None else f"{band.band}: {band.from_m:g} m and more"
    if 0 < row["buildings"] < MIN_BUILDINGS or not row["day"]:
        print(f"{label:24} {'not shown':>9}")
    else:
        print(f"{label:24} {row['buildings']:9} {row['dwellings']:9}   {statistics.median(row['day']):11.1f} {max(row['day']):8.1f}   {statistics.median(row['night']):13.1f} {max(row['night']):8.1f}")
```

El script abre la capa de edificios de la carpeta de la ejecución y, para cada intervalo, reúne dos listas de minutos, de día y de noche. `statistics.median` da la mediana: el tiempo por debajo del cual se llega a la mitad de los edificios. `max` es el más largo. Lo único que depende del proyecto es el nombre de la carpeta de la ejecución, en la línea `RUN_FOLDER`.

En el proyecto de Cabrales ponemos:

```python
RUN_FOLDER = "cabrales_0_4_1"            # the folder of the run inside output/
```

**Run Script**:

```
run cabrales_0_4_1: 3025 buildings, without a travel time 0
band                     buildings dwellings   day: median, longest   night: median, longest (minutes)
1: 0-10 m                       59        88          26.7     52.9            26.7     52.9
2: 10-25 m                     153       173          26.9     52.8            26.9     52.8
3: 25-50 m                     426       459          26.8     52.7            26.8     52.7
4: 50-100 m                    953      1087          26.4     53.0            26.4     53.0
5: 100 m and more             1434      1453          24.8     59.3            24.8     59.3
```

En el proyecto de Lena, en el archivo se queda `RUN_FOLDER = "lena_checks"`:

```
run lena_checks: 4183 buildings, without a travel time 0
band                     buildings dwellings   day: median, longest   night: median, longest (minutes)
1: 0-10 m                       53       151          11.1     20.9            11.1     20.9
2: 10-25 m                     175       246          12.8     27.5            12.8     27.5
3: 25-50 m                     395       569          14.1     26.9            14.1     26.9
4: 50-100 m                    950      1344          14.4     26.9            14.4     26.9
5: 100 m and more             2610      5886          10.1     27.6            10.1     27.6
```

De día y de noche el tiempo es el mismo en los dos municipios: los parques más cercanos están de guardia las veinticuatro horas, y de día y de noche son los mismos parques.

Lo principal se ve enseguida. En Lena, a la mitad de los edificios junto a las líneas se llega en 11–14 minutos, y lo más largo es alrededor de 27. En Cabrales, la mediana es de 25–27 minutos en cada intervalo, lo más largo junto a las líneas son 53 minutos, y lejos de las líneas, casi una hora. Y eso es un límite inferior: solo la carretera, a la velocidad máxima permitida, sin nieve y sin un árbol atravesado en la calzada.

De ahí salen los 352 edificios de las dos primeras clases de urgencia. Casas junto a las líneas hay en Cabrales más o menos las mismas que en Lena. Pero allí la ayuda está el doble de lejos.

**En pocas palabras:** a los edificios de Cabrales se tarda el doble en llegar que a los de Lena, en cualquier intervalo de distancia.

## Comprobamos el resultado por una segunda vía

**Las viviendas según un solo mapa.** En la consola contamos a mano, sin el complemento: con la BTN, 115 edificios y 147 viviendas; con OpenStreetMap, 207 y 257. El script de viviendas por mapa ha obtenido las mismas cifras con el algoritmo del complemento.

**Los edificios a menos de 25 m.** El informe del complemento para Cabrales da en los dos primeros intervalos 59 y 153 edificios, 212 en total. El script de viviendas por mapa, en la fila `BTN+OSM`, da 212. Dos algoritmos distintos del complemento han coincidido. Para Lena, igual: 53 y 175 en el informe, 228 en el script.

**La longitud de las líneas de la BTN dentro del límite.** El script de coincidencia de los mapas recorta las líneas con el algoritmo `native:clip`. Calculamos esa misma longitud de otra manera: intersecamos cada línea con el límite como geometrías y sumamos las longitudes. En la consola del proyecto de Cabrales:

```python
boundary_geometry = next(project.mapLayersByName("boundary")[0].getFeatures()).geometry()
```

```python
round(sum(line.geometry().intersection(boundary_geometry).length() for line in project.mapLayersByName("lines_btn")[0].getFeatures()) / 1000, 1)
```

```
95.5
```

En el script, 95,5 km.

**Las viviendas.** El script de parroquias ya cuadró las sumas: las 3260 viviendas de Cabrales están en las parroquias, y fuera de las parroquias no hay ninguna. Es la comprobación «Sumas» para el segundo municipio.

## Pieza 7. Los documentos

**Cambio: el registro de datos.** Abrimos `linereach/docs/DATA.md`.

*Para qué.* El registro guarda una anotación de cada descarga, y hoy hay tres.

*Dónde.* La primera línea bajo el título: `Version 0.10, 2026-12-29.` → `Version 0.11, 2026-12-29.` (en lugar de la fecha, el día del cambio). Y la tabla `## Downloads`: cada fila nueva la ponemos después de la última fila de la misma fuente.

Después de la segunda fila `| D1 |`:

```markdown
| D1 | IDEAS WFS, `UnidadesAdministrativas:Concejos`, and IDEAS map service (REST) `UnidadesAdministrativas`, layer 3 `Parroquias`, for Cabrales (INE 33008); saved as `output/boundary.gpkg` and `output/parishes.gpkg` in the working folder of Cabrales | the state of the services on the day of download | 2026-12-29 | boundary 238.8 km2; 9 parishes; EPSG:25830; the files are not kept in this folder |
```

Después de la fila `| D3b |`:

```markdown
| D3b | IDEAS WFS, `ServiciosInstalaciones:Líneas_eléctricas`, read by the rectangle of the 1 km zone of Cabrales | flight of 2003 | 2026-12-29 | 135 features in the rectangle, 90 inside the zone, EPSG:25830; the result is kept in `output/lines.gpkg` of the working folder of Cabrales, not in this folder |
```

Después de la fila `| D4 |`:

```markdown
| D4 | Catastro INSPIRE download service, ATOM feed of territorial office 33 (Oviedo): file `A.ES.SDGC.BU.33008.zip` (Cabrales), layer `building` | release of 21 August 2026 | 2026-12-29 | 1,043,131 bytes; 3,562 buildings, of which 3,025 residential, EPSG:25830; SHA-256 `6ea8e8321c697e99ffadd8c973030a89a2664d60d0e0f72666e9e98dcc585372`; opened inside the ZIP, never unpacked; kept in `data/` of the working folder of Cabrales, not in this folder |
```

Las cifras de las filas son las nuestras; la fecha de descarga y la suma de comprobación, cada uno pone las suyas.

**Cambio: el registro de cambios.** Abrimos `linereach/CHANGELOG.md`.

*Dónde.* El apartado `## Towards 0.9`, después de la última entrada. Dos entradas nuevas:

```markdown
- Check "Portability": version 0.4.1 ran on Cabrales (INE 33008) with no change to the code or to the settings files, and wrote all its outputs: passed. Cabrales: 3,025 residential buildings with 3,260 dwellings; by distance band 59, 153, 426, 953 and 1,434 buildings; a travel time for every building; urgency classes 1 to 5: 110, 242, 509, 643 and 1,521 buildings; 494 line sections, 79 with buildings near them; grid: 53 cells, 35 shown; table by parish: 50 rows, 19 hidden.
- Data register: the downloads for Cabrales (boundary and parishes, IDEAS lines, cadastre buildings).
```

Guardamos los dos archivos, lo anotamos y lo enviamos:

```
git add CHANGELOG.md docs/DATA.md
git commit -m "Cabrales: version 0.4.1 runs without changes; agreement of the line maps and dwellings by map for Lena and Cabrales"
git push
```

Comprobamos que después de la etiqueta el código y los ajustes no han cambiado:

```
git diff v0.4.1 --stat -- "*.py" config metadata.txt
```

La respuesta está vacía: entre la etiqueta y la última anotación, en estos archivos no hay ni una diferencia.

**En pocas palabras:** en el registro de datos hay tres anotaciones sobre los datos de Cabrales, y en el registro de cambios, el resultado de la comprobación de portabilidad; el código es el mismo que el de la etiqueta.

## Qué mostramos y qué no

Hacia fuera salen los resultados por municipio: las proporciones de coincidencia de los mapas, las longitudes de las líneas, el número de viviendas junto a las líneas según el mapa, el tiempo por intervalos y los recuentos por clases. Todo son sumas con al menos cinco edificios; los recuentos menores los scripts no los imprimen. Las capas de edificios y de tramos de los dos municipios se quedan en las carpetas de trabajo. Los archivos del Catastro no se pasan a nadie.

## Dato curioso

Las cifras de longitud de Lena, 202,5 km en la BTN y 205,1 km en OpenStreetMap, figuran en el propio registro del estudio. Las dio una ejecución de prueba de un borrador temprano el 29 de noviembre de 2026, hecha antes del registro, y el registro lo dice claramente [2]. Hoy esas dos mismas cifras han salido de nuevo, con otro código, y para OpenStreetMap, además, de una descarga hecha más tarde. No es una prueba de que sean correctas: las fuentes son las mismas. Pero es una buena señal de que el trabajo se puede repetir.

## Secretos del programador

**Todo lo que depende del lugar, al comienzo del archivo.** Hoy eso ha permitido llevar siete scripts a un municipio nuevo cambiando tres líneas. Si el código `33033` hubiera estado repartido por el cuerpo de los scripts, lo habríamos buscado toda la tarde y se nos habría escapado algo.

**Solo se puede comparar lo que se diferencia en una sola cosa.** En el script de viviendas por mapa, una comprobación vigila que los edificios sean los mismos en las cuatro ejecuciones. Así, la diferencia en la respuesta es la diferencia de los mapas, y nada más.

**Una sola ejecución quiere decir una.** Cuando un resultado tiene que demostrar algo, no se «prueba antes». Primero se congela el código y se publica la etiqueta, después se abren los datos, y después se ejecuta. En ese orden, cualquier desenlace es honrado.

## Términos nuevos

| Término | Qué significa |
|---|---|
| portabilidad, *portability* | la herramienta funciona en otro lugar sin cambiar el código |
| coincidencia de los mapas, *agreement of the maps* | la proporción de la longitud de las líneas de un mapa que tiene al lado una línea del otro |
| tolerancia, *tolerance* | la distancia dentro de la cual dos líneas se consideran una sola |
| mediana, *median* | el valor por debajo del cual queda la mitad de los números de una lista |
| análisis exploratorio, *exploratory analysis* | un cálculo que se da a conocer, pero del que no se saca la conclusión principal |
| línea de transporte, *transmission line* | una línea de alta tensión que lleva la energía a grandes distancias |
| línea de distribución, *distribution line* | una línea que reparte la energía desde una subestación hasta las casas |

## Si algo falla

Hoy no hemos tenido errores. Debajo están los mensajes de las comprobaciones de la entrada de los scripts que aparecerán si se salta uno de los pasos.

| Qué vemos | Por qué | Qué hacer |
|---|---|---|
| `ValueError: no file .../A.ES.SDGC.BU.33033.zip: download the cadastre buildings and put the ZIP into the folder data` | en el script de edificios se ha quedado el código de Lena | cambiar `municipality_code` por el código de su municipio |
| `ValueError: no parishes for concejo = 'Cabrales': check the name, in capital letters` | el nombre no está escrito en mayúsculas | `"CABRALES"`, como lo escribe el servicio |
| `ValueError: the project has no layer zone_1km: run the zones script first` | los scripts no se han ejecutado en orden | ejecutarlos en el orden de la pieza 2 |
| `ValueError: no buildings.gpkg in output/lena_checks: run the plugin first, or correct RUN_FOLDER` | en el script de tiempos se ha quedado el nombre de la carpeta de otro proyecto | poner en `RUN_FOLDER` el nombre de la carpeta de su ejecución |

## Sus datos

- **Qué necesita el proyecto para los dos scripts del estudio.** Una capa `boundary` con un solo polígono del límite. Capas de líneas con los nombres de los diccionarios `LAYER_NAMES` y `RUNS`. Una capa `residential_buildings`: polígonos de edificios residenciales con un campo numérico de viviendas, cuyo nombre figura en `DWELLINGS_FIELD`. Todas las capas en un mismo sistema de coordenadas en metros; su código figura en `TARGET_CRS`. El complemento LineReach instalado, y la carpeta de la herramienta junto a la carpeta del proyecto.
- **Su propio municipio de Asturias.** El código del INE en dos scripts de preparación, el nombre en mayúsculas en el tercero y su propio archivo del Catastro. Nada más.
- **Dos mapas, no tres.** Así será en otra región de España, donde no hay mapa de IDEAS. Quite `"IDEAS": "lines_ideas"` de `LAYER_NAMES` y la ejecución `"IDEAS"` de `RUNS`. La lista de capas necesarias la toman los dos scripts de esos diccionarios. El límite y las parroquias, tómelos de su propia fuente y dé a las capas los mismos nombres.
- **El segundo mapa no es la BTN.** Así será en otro país: OpenStreetMap y un mapa nacional o regional propio. La tabla principal de coincidencia se calcula para dos capas de líneas cualesquiera. El bloque por clases de tensión está escrito para el campo `tensi_0710` de la base BTN y la etiqueta `voltage` de OpenStreetMap: para otro mapa, se quita o se reescribe la función `voltage_code`. Esta variante no la hemos ejecutado.
- **Un solo mapa.** No hay con qué medir la coincidencia. También es un resultado, y se dice claramente: el número de viviendas está calculado con un solo mapa, y no hay con qué comprobarlo.
- **El servicio de los parques de bomberos.** En `SERVICE` se pone el que se encarga de su municipio.
- **Las tolerancias.** 5 y 10 m tienen que ver con la exactitud de la BTN. Para un mapa con otra exactitud, tome su mayor error declarado y el doble de este.

## Tres preguntas para pensar

1. ¿Por qué abrimos los datos de Cabrales solo después de poner la etiqueta de la versión?

:::{dropdown} Respuesta
Para que la ejecución en Cabrales fuera una comprobación y no un ajuste a medida. Si hubiéramos visto los datos de Cabrales mientras escribíamos y ajustábamos la herramienta, podríamos haberla adaptado a ellos, incluso sin darnos cuenta. La etiqueta con fecha muestra que el código estaba terminado antes.
:::

2. La fila `BTN to OSM` en Cabrales es del 96,4 %, y la fila `OSM to BTN`, del 84,8 %. ¿Qué significa?

:::{dropdown} Respuesta
Casi todas las líneas de la BTN tienen al lado una línea de OpenStreetMap, pero las líneas de OpenStreetMap no siempre tienen al lado una línea de la BTN. En Cabrales, OpenStreetMap conoce líneas que no están en la BTN.
:::

3. ¿Por qué en Cabrales hay cientos de edificios en las clases más urgentes, y en Lena, unas cuatro decenas, si casas junto a las líneas hay más o menos las mismas?

:::{dropdown} Respuesta
La clase de urgencia depende de dos cosas: la distancia a la línea y el tiempo de llegada. Las distancias se parecen, pero el tiempo en Cabrales es el doble: una mediana de 25–27 minutos frente a 11–14.
:::

## Tres ejercicios

1. Con la tabla de Cabrales del script de viviendas por mapa, calcule qué proporción de las viviendas encontradas con los dos mapas juntos encuentra la BTN sola.

:::{dropdown} Respuesta
```python
round(100 * 147 / 261, 1)
```

```
56.3
```

Algo más de la mitad.
:::

2. En el diccionario `RUNS` del script de viviendas por mapa hay cuatro ejecuciones. Añada una quinta, con los tres mapas a la vez. ¿Con qué línea?

:::{dropdown} Respuesta
`"ALL": ["lines_btn", "lines_osm", "lines_ideas"]`. No hace falta cambiar nada más: el bucle recorrerá las cinco ejecuciones, y la diferencia se sigue calculando respecto a `BTN+OSM`.
:::

3. Escriba en la consola una expresión que, a partir de la lista de minutos `[26.7, 52.9, 11.1, 20.9]`, dé la mediana. ¿Por qué no es igual a ningún número de la lista?

:::{dropdown} Respuesta
```python
round(statistics.median([26.7, 52.9, 11.1, 20.9]), 1)
```

```
23.8
```

En la lista hay un número par de valores, así que la mediana es la media de los dos centrales: 20,9 y 26,7. Antes hay que ejecutar en la consola `import statistics`.
:::

## Notas y fuentes

1. LineReach: reglas de comprobación `CHECKS.md`, registro de cambios `CHANGELOG.md`, plan de versiones `docs/ROADMAP.md`, registro de datos `docs/DATA.md`, supuestos `docs/ASSUMPTIONS.md` (A3). <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registro en OSF: «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», apartados 1–4 (el problema, lo que ya se sabe y lo que falta), 5 (las preguntas), 8.3 y 8.4 (el método), 10 (lo que se sabía de antemano), 12 (el orden de trabajo), 13 (los análisis exploratorios). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. Dirección General del Catastro, servicio de descarga INSPIRE, lista de archivos de la gerencia 33. <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> (consultado y descargado el 29.12.2026).
4. Las ejecuciones y los cálculos de la lección: QGIS 4.4.0, Python 3.12.11, LineReach 0.4.1, 29.12.2026; datos: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors; Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026; Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003).
