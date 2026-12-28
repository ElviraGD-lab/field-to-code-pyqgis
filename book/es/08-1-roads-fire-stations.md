---
title: "Las carreteras y los parques de bomberos"
---

## Dónde lo dejamos

La versión 0.2 de la herramienta está lista: un solo algoritmo de Processing calcula la distancia de cada edificio residencial a la línea aérea más cercana, le asigna un intervalo, escribe un informe de ejecución y funciona en QGIS 3.44 y 4.x. Las reglas que no necesitan mapa viven en el **núcleo**, el módulo `linereach_core.py` de la carpeta de la herramienta `linereach`, y el núcleo tiene pruebas.

La primera mitad de la pregunta de LineReach, a qué distancia están las casas de las líneas, está resuelta. La segunda mitad es cuánto tarda en llegarles la ayuda. Para calcular el tiempo hacen falta tres cosas: de dónde salen los bomberos, por qué carreteras van y a qué velocidad. Hoy reunimos las tres.

Los archivos de la lección. Hay cinco nombres nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena/data/fire_stations.csv` | **tabla de parques** | archivo nuevo: los parques de bomberos de Asturias, su servicio, su horario de guardia, sus coordenadas y la fuente de cada fila |
| capa `fire_stations` | **capa de parques** | los puntos de los parques en el proyecto QGIS, leídos directamente de la tabla de parques |
| `linereach/config/road_speeds.csv` | **archivo de velocidades** | archivo de ajustes: la velocidad de cada clase de carretera y su fuente; existe desde el principio, y hoy el núcleo empieza a leerlo |
| `linereach_lena/scripts/08_01_roads.py` | **script de carreteras** | script nuevo: las carreteras alrededor de Lena con la velocidad y los minutos de cada tramo |
| capa `roads` en `output/roads.gpkg` | **capa de carreteras** | capa nueva: los tramos de carretera de la zona de 20 km, cada uno con su clase, su velocidad y sus minutos |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La distancia a las líneas ya está calculada para los 4183 edificios residenciales de Lena. Ahora empieza el tiempo de llegada: primero los parques y las carreteras; después, el camino más corto por carretera desde el parque más cercano; y luego, el trayecto de la carretera a la propia casa y la comprobación del tiempo con un servicio de rutas independiente. Cuando cada edificio tenga su tiempo, el primer resultado de la herramienta (los edificios con su distancia, su intervalo, sus viviendas y su tiempo) estará completo.

Hoy reunimos la materia prima para el cálculo del tiempo. El código es de dos tipos: la regla de la velocidad va al núcleo (Python normal, con pruebas), y la tabla de parques y la capa de carreteras pertenecen a la capa QGIS.

## Preparación

Hoy modificamos el núcleo. El Python de QGIS recuerda el módulo que ha cargado una vez y no lo vuelve a leer por sí solo. Si el núcleo ya se cargó en el QGIS abierto, después de modificarlo habrá que reiniciar QGIS; diremos dónde exactamente en su momento.

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python. Para la lección hacen falta dos capas, el límite de Lena `boundary` y la zona de 20 km a su alrededor `zone_20km`, y el archivo del extracto de OpenStreetMap. Comprobamos que todo está en su sitio:

```python
project = QgsProject.instance()
```

```python
[name for name in ["boundary", "zone_20km"] if not project.mapLayersByName(name)]
```

```
[]
```

Lista vacía: las dos capas están en el proyecto. Si en la respuesta aparece un nombre, esa capa se quitó en algún momento del proyecto. La capa en sí está en el archivo `output/boundary.gpkg`, donde la guardó el script de zonas, y se puede volver a añadir, como añadíamos las capas guardadas al final de los scripts:

```python
for name in ["boundary", "zone_20km"]:
    if not project.mapLayersByName(name):
        project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/boundary.gpkg|layername={name}", name, "ogr"))

```

Después de la última línea del bucle, en la consola, pulsamos **Enter** otra vez, en la línea vacía. Si no existe el archivo `boundary.gpkg`, ejecutamos antes el script de zonas `04_04_zones.py`.

Las carreteras el script las tomará directamente del archivo del extracto; para eso no hace falta la capa de OpenStreetMap en el proyecto. Solo hace falta el propio archivo:

```python
(Path(project.homePath()) / "data" / "asturias-latest.osm.pbf").exists()
```

```
True
```

Si sale `False`, descargamos el extracto de Asturias de la web de Geofabrik en la carpeta `linereach_lena/data`, como para el script de líneas de OpenStreetMap [3].

## Qué queremos saber

De dónde pueden salir los bomberos hacia las casas de Lena y cuántos minutos se tarda en cada tramo de carretera alrededor de Lena.

La idea de la lección:

```
fire_stations.csv  (our table: 21 stations, each row with its source)
        |
        |  QgsVectorLayer(..., "delimitedtext"): a point layer straight from the table
        v
fire_stations layer  ->  which stations may serve Lena: the responsible service, within 20 km
                                                               |
road_speeds.csv  ->  core.read_speeds()  ->  core.road_speed(class, maxspeed tag)
                                                               |
asturias-latest.osm.pbf, layer lines  ->  roads with a speed class, clipped to zone_20km
                                                               |
                                                               v
                     roads layer: every segment with speed_kmh and minutes
```

El esquema se lee de arriba abajo. Arriba, nuestra tabla de parques: 21 filas, cada una con su fuente. QGIS la lee como una capa de puntos sin ninguna transformación. Con la capa de parques decidimos qué parques pueden ir a Lena: solo los del servicio responsable del municipio, y solo a 20 km como mucho. En medio, la regla de la velocidad. El núcleo lee el archivo de velocidades y, para cada tramo de carretera, elige la velocidad según su clase, o según la señal de limitación si es más estricta. Abajo, las carreteras del extracto de OpenStreetMap: tomamos solo las clases que tienen velocidad y las recortamos por la zona de 20 km. El resultado es la capa de carreteras, con la velocidad y los minutos anotados en cada tramo.

Paso a paso:

1. **La tabla de parques.** Un archivo CSV y una capa hecha a partir de él.
2. **Qué parques cuentan para Lena.** El servicio responsable y el margen de 20 km.
3. **La velocidad, desde un archivo.** En el núcleo, `read_speeds` y `road_speed`; quitamos el diccionario de velocidades; pruebas.
4. **La capa de carreteras.** Un script: las carreteras, la velocidad y los minutos de cada tramo.

La habilidad nueva de la lección es hacer una capa a partir de una tabla con coordenadas y llevar una regla del código a un archivo de ajustes, de modo que la regla tenga una sola fuente.

La comprobación de la lección: 21 parques en la capa, y para Lena, tres parques del SEPA a 20 km como mucho; las 12 pruebas del núcleo se superan; los minutos de un tramo largo, recalculados a mano, coinciden con los anotados en la capa.

## Datos de partida

| Datos | De dónde | Qué tomamos |
|---|---|---|
| Parques de bomberos del SEPA: ubicación y horario | las páginas de 19 parques en la web de 112 Asturias, consultadas el 13.12.2026 [1] | el nombre, el «dónde» y el horario de guardia |
| Direcciones de los parques del occidente de Asturias | el anuncio de licitación de la limpieza de los parques, TED, 2021 [2] | la calle o el pueblo donde está el parque |
| Puntos de los parques, puntos de los pueblos, carreteras | el extracto de OpenStreetMap para Asturias, Geofabrik, datos hasta el 13.12.2026 [3] | los edificios de los parques, los pueblos, las líneas con la etiqueta `highway` |
| Velocidades por clase de carretera | el archivo de velocidades `config/road_speeds.csv`, límites para camiones según el Reglamento General de Circulación [4, 16] | 16 clases de carretera |

Los datos al empezar el cálculo:

| Capa o archivo | Dónde | Qué contiene |
|---|---|---|
| `boundary` | `output/boundary.gpkg` | el límite de Lena, EPSG:25830 |
| `zone_20km` | `output/boundary.gpkg` | el límite de Lena con un margen de 20 km, EPSG:25830 |
| `asturias-latest.osm.pbf` | `linereach_lena/data` | el extracto de OpenStreetMap de toda Asturias, EPSG:4326 |
| `road_speeds.csv` | `linereach/config` | 16 clases de carretera con su velocidad y su fuente |
| `fire_stations.csv` | `linereach_lena/data` | la creamos ahora |

## Pieza 1. La tabla de parques

**Qué hay que saber de un parque.** Para el tiempo de llegada, de cada parque necesitamos cuatro cosas. Dónde está: un punto. Qué servicio lo gestiona: de eso depende que vaya o no a nuestro municipio. Cuándo hay guardia: las 24 horas o de día; de noche solo sale el de 24 horas. Y de dónde hemos sacado todo esto: sin fuente, una fila no vale nada.

**De dónde salen los datos.** En Asturias hay diecinueve parques de bomberos de un mismo servicio, el SEPA, Servicio de Emergencias del Principado de Asturias. Cada uno tiene su página en la web de 112 Asturias, con unas palabras sobre dónde está y su horario de guardia [1]. Quince tienen guardia las 24 horas, y cuatro, de día y de tarde: Caso, Grandas de Salime, Ibias y Somiedo. En esas páginas no hay coordenadas. Por eso el punto de cada parque lo tomamos de OpenStreetMap: el edificio con la etiqueta de parque de bomberos, con el nombre del parque o situado donde lo describe su página [3]. Quince parques del SEPA aparecen en OpenStreetMap. Cómo encontrar uno mismo un parque en openstreetmap.org lo mostramos más abajo.

Cuatro parques no están en OpenStreetMap: Cangas del Narcea, Somiedo, Tineo y Valdés. Sus direcciones figuran en el anuncio de licitación de la limpieza de los parques del occidente de Asturias [2]: el parque de Cangas del Narcea está en el pueblo de Tebongo; el de Somiedo, en la Plaza del Mercado de Pola de Somiedo; el de Tineo, en la calle El Pascón de Tineo; el de Valdés, en la Avenida Argentina de Luarca. Para ellos tomamos el punto del propio pueblo en OpenStreetMap y anotamos en la tabla que es el punto del pueblo, no del edificio. No hemos medido a qué distancia está el punto del pueblo del propio parque: pueden ser cientos de metros. Para el cálculo del tiempo por carretera es poco, pero lo tenemos presente.

Oviedo y Gijón tienen sus propios servicios municipales de bomberos, que no forman parte del SEPA. Los dos parques están en OpenStreetMap [3]. La web municipal de Gijón dice: «Abierto 24 horas», con la dirección Ctra. Carbonera (As-246), 96, y da las coordenadas 43.515687, -5.679437 [13]. La web municipal de Oviedo da la dirección, Edificio de Seguridad Ciudadana, C/ Camino de Rubín, 39, pero no el horario de guardia [14]. Por eso en Gijón ponemos `24 h`, y en Oviedo, `unknown`: que el servicio de una gran ciudad tenga guardia las 24 horas es muy probable, pero no tenemos fuente. Para Lena estos dos parques no hacen falta, pero para el cálculo de todos los municipios de Asturias habrá que cerrar el hueco de Oviedo.

**La tabla.** Cada fila es un parque. Las columnas:

| Columna | Qué contiene |
|---|---|
| `name` | el nombre del parque, como en la web del servicio |
| `service` | el servicio: `SEPA`, `Oviedo` o `Gijón` |
| `hours` | el horario de guardia: `24 h`, una franja horaria como `11:20-22:00` o `unknown` |
| `lon`, `lat` | la longitud y la latitud del punto, en grados, EPSG:4326 |
| `location` | `station`, el punto del edificio del parque; `village`, el punto del pueblo donde está el parque |
| `location_source` | de dónde sale el punto: un objeto de OpenStreetMap, por ejemplo `OSM way/266118324` |
| `hours_source` | de dónde sale el horario |

Un número como `way/266118324` es la dirección de un objeto en OpenStreetMap: `way` es un contorno (un edificio), y `node`, un punto. Con él, el objeto se puede abrir en la web openstreetmap.org: `https://www.openstreetmap.org/way/266118324` es el edificio del parque de Mieres.

**Cómo encontrar uno mismo un parque y su punto.** Así se compone cada fila de la tabla. Lo mostramos con el parque de Mieres:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | navegador, web openstreetmap.org | escribir en el cuadro de búsqueda de arriba a la izquierda el nombre del parque, `Parque de Bomberos de Mieres`, y pulsar **Enter** | a la izquierda aparece la lista **Search Results**; la primera fila empieza con las palabras `Fire Station`, seguidas del nombre y la dirección; el mapa muestra el edificio del parque con una marca roja |
| 2 | barra de direcciones del navegador | leer el final de la dirección | `#map=19/43.237773/-5.778956`: la escala del mapa y la latitud y longitud del centro del objeto encontrado |
| 3 | lista de resultados | hacer clic en la fila `Fire Station …` | a la izquierda, el título `Way: Parque de Bomberos de Mieres (266118324)`: el tipo de objeto y su número |

La latitud y la longitud de la barra de direcciones son el centro del objeto encontrado: en Mieres, 43.237773 y -5.778956. Esas son las que se pueden anotar en una tabla propia. En nuestra tabla, Mieres tiene 43.237776 y -5.778977: es el centro del contorno del mismo edificio según los datos del extracto [3]. La diferencia es de 0,000003° en latitud y de 0,000021° en longitud. Un grado de latitud son unos 111 km, y un grado de longitud, a la latitud de Asturias, unos 81 km, así que los puntos se separan unos 0,3 m y 1,7 m: menos de dos metros. Para el tiempo por carretera, esa diferencia no significa nada. En la tabla la longitud va primero (columna `lon`) y la latitud después (`lat`), mientras que en la dirección del navegador es al revés: primero la latitud. Es un error frecuente, así que al anotar una fila comprobamos que la longitud en Asturias es negativa, de unos -5…-7, y la latitud, de unos 43.

```{figure} ../images/ch08-01-osm-search.png
:alt: La web openstreetmap.org después de hacer clic en el resultado de búsqueda `Parque de Bomberos de Mieres`: a la izquierda, el título `Way: Parque de Bomberos de Mieres (266118324)` y las etiquetas del objeto (`amenity`, `fire_station`); a la derecha, el edificio del parque resaltado en el mapa. © OpenStreetMap contributors
:width: 80%

La web openstreetmap.org después de hacer clic en el resultado de búsqueda `Parque de Bomberos de Mieres`: a la izquierda, el título `Way: Parque de Bomberos de Mieres (266118324)` y las etiquetas del objeto (`amenity`, `fire_station`); a la derecha, el edificio del parque resaltado en el mapa. © OpenStreetMap contributors.
```

El horario de guardia sale de la página del parque en la web del servicio y, para los servicios municipales, de la página del ayuntamiento. La fuente del horario se escribe en la columna `hours_source`.

**Cómo escribir la tabla.** Un CSV es texto normal: la primera línea son los nombres de las columnas separados por comas; después, una línea por parque, con los valores en el mismo orden y también separados por comas. Después de la coma no hay espacio. La parte decimal de un número se separa con un punto. Si un valor necesita una coma, se pone entre comillas; nosotros simplemente evitamos las comas en los nombres. Un valor vacío son dos comas seguidas; nosotros no tenemos vacíos, y lo desconocido lo escribimos con la palabra `unknown`.

Abajo está nuestra tabla para Asturias. Son nuestros datos, reunidos con nuestras fuentes. Para otro territorio no se copian: cada fila se escribe igual, con sus propias fuentes, y en cada fila queda su fuente.

Creamos el archivo en VS Code:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | VS Code, menú **File** | **Open Folder…** → carpeta de trabajo `linereach_lena` → **Open** | a la izquierda, en el Explorer, la carpeta `linereach_lena` con las carpetas `data`, `output` y `scripts` |
| 2 | Explorer | clic derecho en la carpeta `data` → **New File…**, escribir el nombre `fire_stations.csv`, **Enter** | en la carpeta `data` ha aparecido el archivo `fire_stations.csv`, y a la derecha se ha abierto su pestaña vacía |
| 3 | pestaña `fire_stations.csv` | pegar el texto de la tabla de abajo (**Cmd+V** en macOS, **Ctrl+V** en Windows y Linux) o escribir sus propias filas | 22 líneas: la cabecera y 21 parques |
| 4 | VS Code | guardar: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux | en la pestaña no queda el punto blanco de los cambios sin guardar |

```{figure} ../images/ch08-01-stations-csv.png
:alt: VS Code: a la izquierda, el Explorer con la carpeta de trabajo `linereach_lena`; a la derecha, la pestaña `fire_stations.csv` con la ruta `data > fire_stations.csv` y las primeras líneas de la tabla
:width: 80%

VS Code: a la izquierda, el Explorer con la carpeta de trabajo `linereach_lena`; a la derecha, la pestaña `fire_stations.csv` con la ruta `data > fire_stations.csv` y las primeras líneas de la tabla.
```

El texto de la tabla:

```
name,service,hours,lon,lat,location,location_source,hours_source
Avilés,SEPA,24 h,-5.914101,43.549159,station,OSM way/1106127661,112asturias.es parques-bomberos 2026-12-13
Barres (Castropol),SEPA,24 h,-6.987757,43.531285,station,OSM way/1069439870,112asturias.es parques-bomberos 2026-12-13
Cangas del Narcea,SEPA,24 h,-6.502405,43.238754,village,OSM node/989067324 (Tebongo),112asturias.es parques-bomberos 2026-12-13
Cangas de Onís,SEPA,24 h,-5.113189,43.350068,station,OSM node/2435847295,112asturias.es parques-bomberos 2026-12-13
Caso,SEPA,11:20-22:00,-5.384440,43.192385,station,OSM way/1243857204,112asturias.es parques-bomberos 2026-12-13
Grado,SEPA,24 h,-6.068092,43.385309,station,OSM way/296109476,112asturias.es parques-bomberos 2026-12-13
Grandas de Salime,SEPA,11:00-22:00,-6.877297,43.225744,station,OSM way/1529767926,112asturias.es parques-bomberos 2026-12-13
Ibias,SEPA,11:00-22:00,-6.884484,43.027109,station,OSM way/82000394,112asturias.es parques-bomberos 2026-12-13
La Morgal (Llanera),SEPA,24 h,-5.833368,43.435903,station,OSM node/472396838,112asturias.es parques-bomberos 2026-12-13
Llanes,SEPA,24 h,-4.759629,43.406897,station,OSM node/491464718,112asturias.es parques-bomberos 2026-12-13
Mieres,SEPA,24 h,-5.778977,43.237776,station,OSM way/266118324,112asturias.es parques-bomberos 2026-12-13
Piloña,SEPA,24 h,-5.325870,43.350415,station,OSM way/217316360,112asturias.es parques-bomberos 2026-12-13
Pravia,SEPA,24 h,-6.105482,43.488346,station,OSM way/441941319,112asturias.es parques-bomberos 2026-12-13
Proaza,SEPA,24 h,-6.013332,43.251969,station,OSM way/449768717,112asturias.es parques-bomberos 2026-12-13
San Martín del Rey Aurelio,SEPA,24 h,-5.628603,43.286530,station,OSM way/425692128,112asturias.es parques-bomberos 2026-12-13
Somiedo,SEPA,11:20-22:00,-6.257251,43.093150,village,OSM node/128529689 (Pola de Somiedo),112asturias.es parques-bomberos 2026-12-13
Tineo,SEPA,24 h,-6.416546,43.333974,village,OSM node/123743719 (Tineo),112asturias.es parques-bomberos 2026-12-13
Valdés,SEPA,24 h,-6.535741,43.543900,village,OSM node/101422863 (Luarca),112asturias.es parques-bomberos 2026-12-13
Villaviciosa,SEPA,24 h,-5.436773,43.485138,station,OSM way/425016689,112asturias.es parques-bomberos 2026-12-13
Oviedo,Oviedo,unknown,-5.823691,43.371481,station,OSM node/493427699,oviedo.es bomberos 2026-12-26 no hours
Gijón,Gijón,24 h,-5.679545,43.515340,station,OSM way/416149144,gijon.es directorio parque-de-bomberos 2026-12-26
```

El punto de cada fila es el objeto de OpenStreetMap cuyo número está anotado en la fila. En un edificio (`way`), el punto es el centro de su contorno.

**Una capa a partir de la tabla.** QGIS sabe leer una tabla con coordenadas como una capa de puntos. Lo hace el **proveedor** `delimitedtext`, la parte de QGIS que entiende las tablas de texto con separador [5]. El proveedor necesita la dirección del archivo y unos cuantos ajustes. Abrimos la consola de Python de QGIS.

```python
project = QgsProject.instance()
```

```python
stations_file = Path(project.homePath()) / "data" / "fire_stations.csv"
```

```python
stations_file.exists(), len(stations_file.read_text(encoding="utf-8").splitlines())
```

```
(True, 22)
```

El archivo está en su sitio y tiene 22 líneas: la cabecera y 21 parques.

El proveedor `delimitedtext` pide la dirección del archivo no como una ruta, sino como una **URL**, tal como se escriben las direcciones en el navegador. El método `as_uri()` convierte una ruta en una URL [6]:

```python
stations_file.as_uri()[:8]
```

```
'file:///'
```

La URL de un archivo del propio ordenador empieza por `file://`, y después viene la ruta completa, también con su barra inicial. Si en la ruta hay espacios o letras con tilde, `as_uri()` las escribirá como exige una URL.

Después de la dirección, tras el signo `?`, van los ajustes, separados por `&`:

```python
uri = f"{stations_file.as_uri()}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326"
```

| Ajuste | Qué significa |
|---|---|
| `delimiter=,` | las columnas están separadas por comas |
| `xField=lon` | la coordenada X sale de la columna `lon` |
| `yField=lat` | la coordenada Y sale de la columna `lat` |
| `crs=EPSG:4326` | las coordenadas son longitud y latitud en grados |

```python
stations = QgsVectorLayer(uri, "fire_stations", "delimitedtext")
```

```python
stations.isValid(), stations.featureCount(), stations.crs().authid()
```

```
(True, 21, 'EPSG:4326')
```

La capa se ha abierto, tiene 21 puntos, y el sistema de coordenadas es el que indicamos. Qué campos han salido:

```python
[field.name() for field in stations.fields()]
```

```
['name', 'service', 'hours', 'lon', 'lat', 'location', 'location_source', 'hours_source']
```

Las columnas de la tabla se han convertido en campos de la capa con los mismos nombres. Contamos los parques por servicio:

```python
{service: sum(1 for station in stations.getFeatures() if station["service"] == service) for service in ["SEPA", "Oviedo", "Gijón"]}
```

```
{'SEPA': 19, 'Oviedo': 1, 'Gijón': 1}
```

`sum(1 for … if …)` es cuántas veces se ha cumplido la condición: por cada parque que la cumple, sumamos uno. Diecinueve parques del SEPA y uno de Oviedo y otro de Gijón: tantos como anotamos.

Qué parques no tienen guardia las 24 horas:

```python
{station["name"]: station["hours"] for station in stations.getFeatures() if station["hours"] != "24 h"}
```

```
{'Caso': '11:20-22:00', 'Grandas de Salime': '11:00-22:00', 'Ibias': '11:00-22:00', 'Somiedo': '11:20-22:00', 'Oviedo': 'unknown'}
```

Cuatro parques del SEPA trabajan de día y de tarde, como dicen sus páginas [1]. Oviedo también aparece en la respuesta: tiene `unknown`, y eso no es `24 h`. Así debe ser: de este parque no sabemos que tenga guardia las 24 horas, y el código no debe darlo por hecho.

```python
[station["name"] for station in stations.getFeatures() if station["location"] == "village"]
```

```
['Cangas del Narcea', 'Somiedo', 'Tineo', 'Valdés']
```

Cuatro parques están en puntos de pueblos: los que no aparecen en OpenStreetMap.

Cotejamos un punto con una fuente independiente. La web de Gijón da las coordenadas del parque: 43.515687, -5.679437 [13]. ¿A qué distancia están de nuestro punto de OpenStreetMap? Para medir en metros, pasamos los dos puntos a EPSG:25830:

```python
to_utm = QgsCoordinateTransform(stations.crs(), QgsCoordinateReferenceSystem("EPSG:25830"), project)
```

```python
gijon = next(station for station in stations.getFeatures() if station["name"] == "Gijón")
```

```python
gijon_page = QgsPointXY(-5.679437, 43.515687)
```

```python
round(QgsGeometry.fromPointXY(to_utm.transform(gijon.geometry().asPoint())).distance(QgsGeometry.fromPointXY(to_utm.transform(gijon_page))))
```

```
40
```

40 metros: el punto de la web municipal está dentro del recinto del mismo parque, solo que no en el centro del edificio. Repasamos lo nuevo:

- `QgsCoordinateTransform(…, QgsCoordinateReferenceSystem("EPSG:25830"), project)`: la transformación de los grados de la capa de parques a los metros de EPSG:25830;
- `next(station for station in … if …)`: el primer parque que cumple la condición; aquí, el único parque con el nombre `Gijón`;
- `QgsPointXY(-5.679437, 43.515687)`: un punto a partir de dos números, primero X, la longitud, y después Y, la latitud;
- `to_utm.transform(…)` es el punto en metros; `QgsGeometry.fromPointXY(…)`, una geometría hecha a partir del punto, que tiene `distance`; `round(…)`, el redondeo al metro.

Añadimos la capa al proyecto:

```python
project.addMapLayer(stations).name()
```

```
'fire_stations'
```

```{figure} ../images/ch08-01-stations-map.png
:alt: Mapa de QGIS con la capa `fire_stations` sobre el límite `boundary` y la zona `zone_20km`, a la escala de toda Asturias; se ven los 21 puntos de los parques. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa de QGIS con la capa `fire_stations` sobre el límite `boundary` y la zona `zone_20km`, a la escala de toda Asturias; se ven los 21 puntos de los parques. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

**En pocas palabras:** una tabla con las coordenadas y la fuente en cada fila; el proveedor `delimitedtext` la lee como una capa de puntos con la dirección `file:///…?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326`.

## Pieza 2. Qué parques cuentan para Lena

**La regla del servicio.** Un incendio en Lena lo apaga el servicio responsable de Lena. El SEPA atiende 76 de los 78 municipios de Asturias, todos salvo Oviedo y Gijón, que tienen sus propios servicios [7, 8]. Así que para Lena solo cuentan los parques del SEPA, aunque un parque de otro servicio esté más cerca. La misma regla figura en los supuestos de LineReach, en el A6: los parques se toman solo del servicio responsable del municipio [4]. En nuestro archivo de supuestos esas palabras todavía no están: las añadimos al final de la lección. En el código de la herramienta no aparecen las palabras «Lena» ni «SEPA»: el servicio es un valor de la tabla, y qué servicio es responsable de un municipio lo decide el usuario; en el cálculo, esa decisión será una sola línea de ajuste.

**La regla del margen.** El parque más cercano puede estar fuera del límite del municipio, y la carretera más rápida también puede ir por fuera. Por eso los parques y las carreteras se toman con un margen alrededor del municipio, de 20 km por defecto [4]. La zona `zone_20km` es el límite de Lena ampliado 20 km. Un parque que está a 20 km como mucho del límite de Lena cae dentro de esta zona.

Calculamos la distancia de cada parque al límite de Lena. El límite está en metros (EPSG:25830), y los parques, en grados (EPSG:4326). No se puede medir entre sistemas distintos: primero pasamos el punto del parque al sistema del límite.

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
lena = next(boundary.getFeatures()).geometry()
```

```python
to_utm = QgsCoordinateTransform(stations.crs(), boundary.crs(), project)
```

`QgsCoordinateTransform` es la transformación de coordenadas de un sistema a otro: del sistema de la capa de parques al del límite. El límite ya está en EPSG:25830, así que la transformación es la misma que para Gijón, pero así el código no depende del sistema en que esté el límite.

```python
km = {station["name"]: round(lena.distance(QgsGeometry.fromPointXY(to_utm.transform(station.geometry().asPoint()))) / 1000, 1) for station in stations.getFeatures()}
```

La línea es larga; la vemos por partes, de dentro hacia fuera:

- `station.geometry().asPoint()` es el punto del parque, en longitud y latitud;
- `to_utm.transform(…)`, ese mismo punto en los metros de EPSG:25830;
- `QgsGeometry.fromPointXY(…)` hace una geometría a partir del punto, como para Gijón;
- `lena.distance(…)` es la distancia más corta de ese punto al límite de Lena, en metros; para un punto dentro de Lena sería 0;
- `/ 1000` y `round(…, 1)`, los kilómetros con un decimal;
- `{station["name"]: … for station in …}`, un diccionario: nombre del parque → kilómetros.

Qué parques están a 20 km de Lena como mucho, de cualquier servicio:

```python
{name: distance for name, distance in km.items() if distance <= 20}
```

```
{'Mieres': 5.0, 'Proaza': 13.3, 'San Martín del Rey Aurelio': 16.2, 'Oviedo': 18.7}
```

Cuatro parques. El parque de Oviedo también está a menos de 20 km, pero no es del SEPA. Ahora, con la regla del servicio. El servicio responsable lo guardamos en una variable: es la línea que el usuario cambia para otro municipio.

```python
service = "SEPA"
```

```python
[station["name"] for station in stations.getFeatures() if station["service"] == service and km[station["name"]] <= 20]
```

```
['Mieres', 'Proaza', 'San Martín del Rey Aurelio']
```

Para Lena cuentan tres parques del SEPA: Mieres, Proaza y San Martín del Rey Aurelio. Los tres tienen guardia las 24 horas, así que de noche la elección para Lena es la misma que de día.

Esta distancia es en línea recta. Por carretera siempre es más, así que un parque que está a 22 km en línea recta puede resultar más cercano por carretera que uno a 18 km en línea recta, si lleva a él una carretera rápida. El margen sirve justo para ese caso. Qué parques del SEPA están entre 20 y 30 km:

```python
[station["name"] for station in stations.getFeatures() if station["service"] == service and 20 < km[station["name"]] <= 30]
```

```
['Caso', 'Grado', 'La Morgal (Llanera)', 'Somiedo']
```

Cuatro parques. Cuando el tiempo por carretera esté calculado, lo volveremos a calcular con un margen de 30 km. Si cambia aunque sea un tiempo, el margen de 20 km no bastaba [4].

**En pocas palabras:** para un municipio cuentan los parques del servicio responsable dentro del margen; la distancia la medimos en un mismo sistema de coordenadas, tras pasar el punto del parque al sistema del límite.

## Pieza 3. La velocidad, desde un archivo

**Dos sitios para una misma regla.** La velocidad del camión de bomberos en cada clase de carretera está escrita en dos sitios. En el archivo de velocidades `config/road_speeds.csv`, con la fuente de cada fila. Y en el núcleo, en el diccionario `road_speeds_kmh`: las mismas cifras otra vez. Mientras coincidan, todo va bien. Pero basta con que alguien cambie una velocidad en el archivo y se olvide del diccionario para que la herramienta calcule con la antigua mientras el informe y el archivo dicen la nueva. Con los intervalos de distancia ya lo hicimos así: los límites viven solo en el archivo de intervalos, y el núcleo los lee con la función `read_bands`. Ahora, lo mismo para las velocidades.

Abrimos el archivo de velocidades en VS Code (carpeta `linereach`, archivo `config/road_speeds.csv`):

```
road_class,speed_kmh,legal_type,source
motorway,90,autopista or autovía,RGC art. 48.1.a
motorway_link,90,autopista or autovía,RGC art. 48.1.a
trunk,90,autovía or conventional road: higher limit,RGC art. 48.1.a
trunk_link,90,autovía or conventional road: higher limit,RGC art. 48.1.a
primary,80,conventional road,RGC art. 48.1.a
primary_link,80,conventional road,RGC art. 48.1.a
secondary,80,conventional road,RGC art. 48.1.a
secondary_link,80,conventional road,RGC art. 48.1.a
tertiary,80,conventional road,RGC art. 48.1.a
tertiary_link,80,conventional road,RGC art. 48.1.a
unclassified,80,conventional road,RGC art. 48.1.a
road,80,unknown: conventional road assumed,RGC art. 48.1.a
residential,50,urban street: higher limit,RGC art. 50.1.c
track,30,unpaved road,RGC art. 48.1.f
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

Dieciséis clases. `road_class` es el valor de la etiqueta `highway` en OpenStreetMap; `speed_kmh`, la velocidad; `legal_type`, a qué tipo de vía de las normas de circulación corresponde; `source`, el artículo del reglamento o «nuestra elección». Las velocidades son los límites para camiones del Reglamento General de Circulación, artículos 48 y 50 [16]: el vehículo principal de bomberos, la autobomba, es un camión según las normas [4].

**La función `read_speeds`.** Está hecha igual que `read_bands`: lee el archivo línea a línea, comprueba cada línea y se detiene con un mensaje comprensible si una línea incumple las reglas. Devuelve un diccionario: clase de carretera → velocidad.

Abrimos el núcleo `linereach/linereach_core.py`. Primero, en el comentario que hay encima del código, sustituimos las tres líneas sobre las velocidades:

```python
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

por estas:

```python
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
```

Más abajo, debajo del comentario, están la línea `# Settings` y el diccionario `road_speeds_kmh = { … }`, de dieciséis líneas. Los borramos enteros, desde `# Settings` hasta la llave de cierre `}` incluida. Entre el comentario y `@dataclass` tienen que quedar dos líneas vacías.

Ahora buscamos la función `read_bands` y, justo después, antes de `def band_for_distance`, escribimos dos funciones nuevas:

```python
def read_speeds(path: Path) -> dict[str, float]:
    """Road speeds from config/road_speeds.csv, checked before use: road class -> km/h.

    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["road_class", "speed_kmh", "legal_type", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        speeds = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            road_class = row["road_class"].strip()
            speed = to_number(row["speed_kmh"], where)
            if road_class == "":
                raise ValueError(f"{where}: road_class is empty")
            if road_class in speeds:
                raise ValueError(f"{where}: the class {road_class} is already in the file")
            if speed is None or speed <= 0:
                raise ValueError(f"{where}: speed_kmh must be a number above 0")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            speeds[road_class] = speed
    if not speeds:
        raise ValueError(f"{path.name}: no speeds")
    return speeds


def road_speed(road_class: str, maxspeed_tag: str | None, speeds: dict[str, float]) -> float | None:
    """Speed of one road segment, km/h: the speed of its class, or its maxspeed tag if that is lower.

    None if the class has no speed in the settings. A maxspeed tag that is not
    a whole number of km/h (for example "ES:urban" or "none") is not used.
    """
    speed = speeds.get(road_class)
    if speed is None:
        return None
    if maxspeed_tag and maxspeed_tag.strip().isdigit():
        speed = min(speed, float(maxspeed_tag.strip()))
    return speed
```

Guardamos el archivo.

**Cómo lee `read_speeds`.** Casi todo aquí nos resulta conocido de `read_bands`:

| Línea | Qué hace |
|---|---|
| `csv.DictReader(f)` | lee el CSV de modo que cada línea es un diccionario: nombre de columna → texto |
| `reader.fieldnames != columns` | la primera línea del archivo tiene que ser exactamente así; si no, el archivo es otro o está dañado |
| `enumerate(reader, start=2)` | el número de línea en el archivo: la primera línea es la cabecera, y los datos empiezan en la segunda |
| `to_number(row["speed_kmh"], where)` | función del núcleo: texto → número, `None` si está vacío, un error comprensible si «no es un número» |
| `road_class in speeds` | la clase ya ha aparecido: dos líneas con la misma clase son un error, porque si no, no se sabría qué velocidad es la buena |
| `speed is None or speed <= 0` | la velocidad es obligatoria y mayor que cero: una longitud no se puede dividir entre una velocidad cero |
| `row["source"].strip() == ""` | cada velocidad tiene que tener su fuente |

La última comprobación es nuestra regla del trabajo científico escrita en el código: una línea sin fuente no entra en el cálculo; el archivo, directamente, no se lee.

**La regla `road_speed`.** En OpenStreetMap, una carretera puede tener la etiqueta `maxspeed`: la señal de limitación de velocidad, en km/h [9]. Si la señal es más estricta que el límite de la clase, el camión de bomberos, por norma, no debe ir más rápido que la señal. Si la señal es más permisiva (por ejemplo, en una calle pone `70` y el límite de la clase `residential` es 50), el camión sigue limitado por su propio límite. Así que tomamos el menor de los dos: `min(speed, …)`.

La etiqueta tampoco es siempre un número: `ES:urban` es «el límite urbano de España», y `none`, «sin limitación» [9]. Una etiqueta así no la usamos y nos quedamos con la velocidad de la clase. Lo comprueba `isdigit()`, un método del texto que responde `True` solo si todos los caracteres son cifras [10]. `strip()`, antes, quita los espacios de los extremos, por si se han colado en la etiqueta.

**Las pruebas.** Abrimos `linereach/tests/test_core.py` y, en la clase `TestTableAndTime`, antes de la prueba `test_segment_minutes`, añadimos dos pruebas:

```python
    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 16)
        self.assertEqual(speeds["residential"], 50)

    def test_road_speed(self):
        speeds = {"primary": 80, "residential": 50}
        tags = [("residential", None), ("primary", "60"), ("residential", "70"), ("primary", "ES:urban"), ("footway", "30")]
        expected = [50, 60, 50, 80, None]
        self.assertEqual([core.road_speed(c, m, speeds) for c, m in tags], expected)
```

Las respuestas esperadas, según la regla, calculadas a mano. En el archivo de velocidades hay 16 líneas de datos, y `residential` tiene 50. Una calle sin señal: la velocidad de la clase, 50. Una carretera `primary` con señal de 60: el menor de 80 y 60, es decir, 60. Una calle con señal de 70: el menor de 50 y 70, es decir, 50. La señal `ES:urban` no es un número: se queda en 80. La senda peatonal `footway` no está en los ajustes: no hay velocidad, `None`, aunque tenga señal de 30.

En la segunda prueba, el diccionario de velocidades es pequeño y está escrito en la propia prueba. Así la prueba comprueba solo la regla `road_speed` y no el contenido del archivo: si mañana cambia una velocidad en el archivo, esta prueba no debe fallar.

Guardamos y lanzamos las pruebas en el terminal de VS Code, desde la carpeta `linereach`, con la misma orden de siempre. El Python es el que viene dentro de QGIS; en nuestro macOS es `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`, y con su QGIS la ruta será otra:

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
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.002s

OK
```

```{figure} ../images/ch08-01-tests-ok.png
:alt: El panel Terminal de VS Code: la orden que lanza las pruebas, doce líneas con `ok`, entre ellas `test_road_speed` y `test_speeds_file`, y el resultado `Ran 12 tests` y `OK`
:width: 80%

El panel Terminal de VS Code: la orden que lanza las pruebas, doce líneas con `ok`, entre ellas `test_road_speed` y `test_speeds_file`, y el resultado `Ran 12 tests` y `OK`.
```

Doce pruebas, todas con `ok`. El tiempo puede ser distinto en su caso.

**El núcleo en QGIS.** Si en esta sesión de QGIS el núcleo ya se cargó antes de los cambios, reiniciamos QGIS: Python recuerda la versión antigua del módulo. Si hoy todavía no se ha cargado el núcleo, no hace falta reiniciar.

Después de reiniciar, la consola está vacía: no recuerda ni `project`, ni `stations`, ni los demás nombres que definimos antes. Por eso empezamos por el proyecto:

```python
project = QgsProject.instance()
```

Si la capa `fire_stations` ha desaparecido del panel Layers (el proyecto no se guardó antes de reiniciar), la volvemos a añadir con las mismas celdas que en la primera pieza: `stations_file = …`, `uri = …`, `stations = …` y `project.addMapLayer(stations).name()`.

Ahora cargamos el núcleo desde la carpeta de la herramienta:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
```

```python
len(speeds), speeds["motorway"], speeds["residential"], speeds["track"]
```

```
(16, 90.0, 50.0, 30.0)
```

Dieciséis clases. Las velocidades se han vuelto decimales, `90.0`: las ha leído del texto la función `to_number`, que siempre devuelve un número decimal. Para el cálculo del tiempo no cambia nada.

```python
core.road_speed("primary", None, speeds), core.road_speed("primary", "60", speeds), core.road_speed("residential", "70", speeds)
```

```
(80.0, 60.0, 50.0)
```

```python
core.road_speed("primary", "ES:urban", speeds), core.road_speed("footway", "30", speeds)
```

```
(80.0, None)
```

Las mismas respuestas que en la prueba. Y el tiempo en un tramo: 1,2 km con señal de 60 en una carretera `primary`.

```python
core.segment_minutes(1.2, core.road_speed("primary", "60", speeds))
```

```
1.2
```

1,2 km / 60 km/h × 60 = 1,2 minutos: a 60 km/h, un kilómetro se recorre en un minuto exacto. El diccionario ya no está en el núcleo:

```python
hasattr(core, "road_speeds_kmh")
```

```
False
```

`hasattr(objeto, "nombre")` dice si el objeto tiene ese nombre. El núcleo ya no tiene `road_speeds_kmh`.

**Quién más usaba el diccionario.** El script de comprobación del núcleo `linereach_lena/scripts/check_core.py` tomaba la velocidad del diccionario. Lo abrimos en VS Code y buscamos la línea:

```python
speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
```

La sustituimos por dos líneas:

```python
speeds = core.read_speeds(project_folder.parent / "linereach" / "config" / "road_speeds.csv")
speed_kmh = speeds.get(road_class)                   # None if the class is not in the file
```

Guardamos y ejecutamos el script en el editor de la consola de QGIS (**Run Script**). La última línea de la salida:

```
tertiary road, 2.4 km at 80.0 km/h -> 1.8 min
```

Como antes, 1,8 minutos, solo que ahora la velocidad sale del archivo.

**En pocas palabras:** la regla vive en un solo sitio; `read_speeds` lee y comprueba el archivo de velocidades, y `road_speed` toma la menor entre la velocidad de la clase y la señal numérica `maxspeed`.

## Pieza 4. La capa de carreteras

**Qué necesitamos de las carreteras.** Para cada tramo de carretera alrededor de Lena: la clase, la velocidad y el tiempo de recorrido en minutos. Las carreteras las tomamos del mismo extracto de OpenStreetMap del que tomamos las líneas eléctricas: la capa `lines` del archivo `asturias-latest.osm.pbf`. En ella están todos los objetos lineales de Asturias: carreteras, sendas, ríos, líneas. Lo que distingue una carretera es la etiqueta `highway`, que tiene su propio campo.

Los pasos del script son los mismos que los del script de líneas de OpenStreetMap: seleccionamos por expresión, pasamos a EPSG:25830, recortamos por la zona, sacamos las etiquetas del campo `other_tags` y guardamos. Lo nuevo son tres cosas. No seleccionamos por un solo valor, sino por todas las clases del archivo de velocidades. Sacamos dos etiquetas: `maxspeed` para la velocidad y `oneway` para el sentido único. El sentido de circulación hará falta cuando se construya el camino por las carreteras; hoy solo lo anotamos. Y calculamos la velocidad y los minutos de cada tramo con las reglas del núcleo.

## Al archivo del script

Creamos en la carpeta `linereach_lena/scripts` el archivo `08_01_roads.py` y escribimos:

```python
# Roads of OpenStreetMap inside the 20 km zone, with the speed and the minutes of every segment,
# saved to output/roads.gpkg as the layer roads.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer zone_20km in the project.
# Data: © OpenStreetMap contributors, openstreetmap.org/copyright (Geofabrik extract of Asturias).

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

import linereach_core as core

# Take the data
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
osm_file = Path(project.homePath()) / "data" / "asturias-latest.osm.pbf"
speeds_file = Path(project.homePath()).parent / "linereach" / "config" / "road_speeds.csv"
output_file = Path(project.homePath()) / "output" / "roads.gpkg"
zones = project.mapLayersByName("zone_20km")
speeds = core.read_speeds(speeds_file)   # road class -> km/h, from the settings file

# Check the input
if not osm_file.exists():
    raise ValueError(f"no file {osm_file}: download the extract of Asturias from Geofabrik into the folder data")
if not zones:
    raise ValueError("the project has no layer zone_20km: run the zones script first")
zone = zones[0]
if zone.crs().authid() != target_crs:
    raise ValueError(f"zone_20km is in {zone.crs().authid()}, expected {target_crs}")
osm = QgsVectorLayer(f"{osm_file}|layername=lines", "osm_asturias", "ogr")
if not osm.isValid():
    raise ValueError(f"the layer lines did not open from {osm_file.name}")
print(f"speeds: {len(speeds)} road classes from {speeds_file.name}")

# Select
classes = ", ".join(f"'{road_class}'" for road_class in speeds)   # 'motorway', 'motorway_link', ...
roads_asturias = processing.run("native:extractbyexpression", {
    "INPUT": osm,
    "EXPRESSION": f'"highway" IN ({classes})',   # only the classes that have a speed
    "OUTPUT": "memory:",
})["OUTPUT"]
print(f"roads of Asturias with a speed: {roads_asturias.featureCount()} features")
roads_utm = processing.run("native:reprojectlayer", {
    "INPUT": roads_asturias,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
clipped = processing.run("native:clip", {
    "INPUT": roads_utm,
    "OVERLAY": zone,
    "OUTPUT": "memory:",
})["OUTPUT"]

# Calculate
with_maxspeed = processing.run("native:fieldcalculator", {
    "INPUT": clipped,
    "FIELD_NAME": "maxspeed",
    "FIELD_TYPE": 2,                     # 2: text
    "FIELD_LENGTH": 20,
    "FORMULA": """hstore_to_map("other_tags")['maxspeed']""",
    "OUTPUT": "memory:",
})["OUTPUT"]
with_oneway = processing.run("native:fieldcalculator", {
    "INPUT": with_maxspeed,
    "FIELD_NAME": "oneway",
    "FIELD_TYPE": 2,
    "FIELD_LENGTH": 10,
    "FORMULA": """hstore_to_map("other_tags")['oneway']""",   # direction, used when routes are built
    "OUTPUT": "memory:",
})["OUTPUT"]
new_fields = [("speed_kmh", 0, 6, 1), ("minutes", 0, 10, 4)]   # name, type, length, precision
layer = with_oneway
for name, field_type, length, precision in new_fields:
    layer = processing.run("native:fieldcalculator", {
        "INPUT": layer,
        "FIELD_NAME": name,
        "FIELD_TYPE": field_type,         # 0: decimal number
        "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision,
        "FORMULA": "NULL",                # empty for now, filled below
        "OUTPUT": "memory:",
    })["OUTPUT"]
roads = layer
roads.setName("roads")
positions = [roads.fields().indexOf(name) for name, _, _, _ in new_fields]
changes = {}
for feature in roads.getFeatures():
    speed = core.road_speed(feature["highway"], feature["maxspeed"], speeds)   # the class or a stricter sign
    length_km = feature.geometry().length() / 1000
    changes[feature.id()] = {positions[0]: speed, positions[1]: core.segment_minutes(length_km, speed)}
roads.dataProvider().changeAttributeValues(changes)

# Check the result
if roads.featureCount() == 0:
    raise ValueError("no road inside zone_20km")
no_speed = [f["osm_id"] for f in roads.getFeatures() if f["speed_kmh"] is None]
if no_speed:
    raise ValueError(f"roads without a speed: {no_speed[:5]}")
lowered = [f for f in roads.getFeatures() if f["speed_kmh"] < speeds[f["highway"]]]
total_km = sum(f.geometry().length() for f in roads.getFeatures()) / 1000
total_hours = sum(f["minutes"] for f in roads.getFeatures()) / 60
print(f"roads: {roads.featureCount()} segments, {roads.crs().authid()}, {total_km:.1f} km")
one_way = [f for f in roads.getFeatures() if f["oneway"] in ("yes", "-1")]   # -1: against the line direction
print(f"segments slower than their class because of maxspeed: {len(lowered)}")
print(f"one-way segments: {len(one_way)}, {sum(f.geometry().length() for f in one_way) / 1000:.1f} km")
print(f"time to drive every segment once: {total_hours:.1f} h")

# Save
processing.run("native:package", {
    "LAYERS": [roads],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {roads.name()}")

if project.mapLayersByName("roads"):
    print("the project already has the layer roads: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=roads", "roads", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer roads did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: roads, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Guardamos. Repasamos lo que no había en el script de líneas:

| Línea | Qué hace |
|---|---|
| `", ".join(f"'{road_class}'" for road_class in speeds)` | une varios textos en uno: `", ".join(…)` pone entre ellos una coma y un espacio; `for road_class in speeds` recorre las claves del diccionario de velocidades, y `f"'{road_class}'"` pone cada una entre comillas simples; el resultado es `'motorway', 'motorway_link', …` |
| `f'"highway" IN ({classes})'` | expresión de QGIS: el valor del campo `highway` es uno de los enumerados; así se seleccionan solo las carreteras que tienen velocidad |
| `hstore_to_map("other_tags")['oneway']` | la etiqueta de sentido único del campo `other_tags`, del mismo modo que la etiqueta `voltage` de las líneas |
| `for name, field_type, length, precision in new_fields:` con `"FORMULA": "NULL"` | dos campos vacíos, `speed_kmh` y `minutes`, con un solo bucle, como en el script de distancias: `NULL` es «nada», y los valores los escribimos más abajo con una sola llamada a `changeAttributeValues`; `"FIELD_PRECISION"` es el número de decimales |
| `for name, _, _, _ in new_fields` | de cada cuarteto solo hace falta el nombre del campo; `_` es el nombre para un valor que no necesitamos |
| `core.road_speed(feature["highway"], feature["maxspeed"], speeds)` | la velocidad del tramo según la regla del núcleo: la clase o la señal, la más estricta |
| `core.segment_minutes(length_km, speed)` | los minutos del tramo: longitud / velocidad × 60 |
| `f["speed_kmh"] < speeds[f["highway"]]` | los tramos en los que la señal ha bajado la velocidad respecto al límite de la clase |
| `f["oneway"] in ("yes", "-1")` | los tramos con la etiqueta explícita de sentido único: `yes`, en el sentido de la línea; `-1`, en contra [11] |
| `sum(f["minutes"] …) / 60` | el tiempo que costaría recorrer cada tramo una vez, en horas: una medida tosca del tamaño de la red |

Las clases de la selección salen del archivo de velocidades. Si se añade una clase al archivo, el script la tomará por sí solo; si se quita, sus carreteras quedarán fuera. En el código no hay una lista aparte de clases: la regla, otra vez, está en un solo sitio.

La comprobación «cada tramo tiene velocidad» no puede fallar si todo está bien hecho: hemos seleccionado solo las clases del archivo. Pero si alguien cambia la selección y se olvida de las velocidades, la comprobación detendrá el script en lugar de anotar tramos sin tiempo.

## Lo ejecutamos

Abrimos el script en el editor de la consola de Python y pulsamos **Run Script**. El extracto de toda Asturias es grande, así que el cálculo tarda bastante más que en los scripts anteriores.

```
speeds: 16 road classes from road_speeds.csv
roads of Asturias with a speed: 99040 features
roads: 22197 segments, EPSG:25830, 5574.3 km
segments slower than their class because of maxspeed: 1592
one-way segments: 4615, 535.7 km
time to drive every segment once: 138.9 h
saved: roads.gpkg, layer roads
added to the project: roads, 22197 features, EPSG:25830
```

En toda Asturias hay 99 040 líneas de carretera de esas 16 clases. En la zona de 20 km alrededor de Lena, 22 197 tramos, con una longitud total de 5574,3 km. En 1592 tramos la señal `maxspeed` es más estricta que el límite de la clase, y la velocidad se ha tomado de la señal. Con la etiqueta explícita de sentido único hay 4615 tramos, 535,7 km. Recorrer cada tramo una vez llevaría 138,9 horas.

La palabra «explícita» importa. Según la wiki de OpenStreetMap, una autopista o autovía (`highway=motorway`) y una glorieta (`junction=roundabout`) son de sentido único por definición, y en ellas la etiqueta `oneway` es opcional [11]. Si un tramo así no lleva la etiqueta, no entra en la cuenta de 4615 y, cuando se construya el camino por las carreteras, contará como de doble sentido. No cambiamos el código por ello; lo anotamos tal cual: un sentido permitido de más solo puede acortar el camino, así que el tiempo solo puede salir menor que el real, y el límite inferior del tiempo se mantiene.

```{figure} ../images/ch08-01-roads-map.png
:alt: Mapa de QGIS: la capa `roads` sobre `boundary` y `zone_20km`, a la escala de toda la zona; a la izquierda, en Layers, se ven `roads`, `fire_stations`, `zone_20km` y `boundary`. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa de QGIS: la capa `roads` sobre `boundary` y `zone_20km`, a la escala de toda la zona; a la izquierda, en Layers, se ven `roads`, `fire_stations`, `zone_20km` y `boundary`. © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

## Comprobamos el resultado por una segunda vía

**La longitud por clases.** Sumamos la longitud de los tramos por clase de carretera y comparamos el total con la longitud que imprimió el script. Si, después de reiniciar QGIS, la capa `roads` no está en el proyecto, la añadimos desde el archivo, como añadimos las capas del límite en la preparación: `project.addMapLayer(QgsVectorLayer(f"{Path(project.homePath())}/output/roads.gpkg|layername=roads", "roads", "ogr"))`.

```python
roads = project.mapLayersByName("roads")[0]
```

```python
roads.featureCount(), roads.crs().authid()
```

```
(22197, 'EPSG:25830')
```

```python
by_class = {}
```

```python
for road in roads.getFeatures():
    by_class[road["highway"]] = by_class.get(road["highway"], 0) + road.geometry().length() / 1000

```

Después de la última línea del bucle, en la consola, pulsamos **Enter** otra vez, en la línea vacía: así la consola entiende que el bucle ha terminado.

```python
sorted(((round(length, 1), road_class) for road_class, length in by_class.items()), reverse=True)[:5]
```

```
[(2189.0, 'track'), (1009.7, 'unclassified'), (697.4, 'residential'), (651.9, 'tertiary'), (393.5, 'service')]
```

```python
round(sum(by_class.values()), 1)
```

```
5574.3
```

La suma por clases da 5574,3 km, como en el script. Alrededor de Lena lo que más hay son pistas de tierra, `track`: 2189 km, casi el 40 % de toda la longitud. En ellas calculamos con 30 km/h, el límite para vías sin pavimentar, aunque una parte está asfaltada [4].

**Qué valores tienen las etiquetas.**

```python
sorted({road["maxspeed"] for road in roads.getFeatures() if road["maxspeed"]})
```

```
['10', '100', '120', '15', '20', '25', '30', '40', '5', '50', '60', '70', '80', '90']
```

Unas llaves sin dos puntos son un conjunto, que ya conocemos: como una lista, pero con cada valor una sola vez. Así vemos qué valores de la etiqueta aparecen, en lugar de repetir cada uno miles de veces. `sorted` convierte el conjunto en una lista ordenada. En la zona alrededor de Lena, todas las señales son números. Aquí no hay señales de texto como `ES:urban`, pero en otro sitio puede haberlas, y la regla `road_speed` está preparada para ello. Aquí se ordena como texto, por eso `'100'` va antes que `'15'`: el texto se compara carácter a carácter, de izquierda a derecha. El primer carácter es el mismo en los dos, `1`; decide el segundo, y `0` va antes que `5`.

```python
sorted({road["oneway"] for road in roads.getFeatures() if road["oneway"]})
```

```
['-1', 'no', 'reversible', 'yes']
```

```python
sum(1 for road in roads.getFeatures() if road["oneway"] == "reversible")
```

```
1
```

`reversible` es una carretera en la que el sentido se cambia según un horario [11]. Hay un solo tramo así; qué hacer con él lo decidiremos cuando construyamos el camino por las carreteras.

**Los minutos, a mano.** Tomamos el tramo más largo y recalculamos sus minutos.

```python
segment = max(roads.getFeatures(), key=lambda road: road.geometry().length())
```

`max(…, key=…)` elige el elemento con el mayor valor de lo que calcula `key`. `lambda road: road.geometry().length()` es una pequeña función sin nombre: para un tramo, devuelve su longitud.

```python
segment["highway"], segment["maxspeed"], segment["speed_kmh"], round(segment.geometry().length()), round(segment["minutes"], 2)
```

```
('secondary', None, 80.0, 15377, 11.53)
```

Una carretera `secondary`, sin señal, a 80 km/h, de 15 377 m, con 11,53 minutos en la capa. A mano: 15,377 km / 80 km/h × 60 = 11,53 minutos.

```python
round(segment.geometry().length() / 1000 / segment["speed_kmh"] * 60, 2)
```

```
11.53
```

Coincide. Guardamos el proyecto: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux. La capa de parques se guardará en el proyecto como un enlace a la tabla de parques.

## Anotamos la tabla de parques en el registro de datos

La tabla de parques son datos nuestros y, como los descargados, necesita su anotación en el registro: qué es, de dónde sale y con qué condiciones. La licencia prometimos elegirla cuando la tabla existiera. La ha decidido la fuente de los puntos: los puntos salen de OpenStreetMap, y la condición ya está escrita en el registro, en D2: una base de datos hecha con esos datos y entregada a otros se ofrece con la licencia ODbL.

Abrimos en VS Code la carpeta de la herramienta `linereach`, archivo `docs/DATA.md`. En la primera tabla, «Sources», sustituimos entera la fila D6.

Antes:

```markdown
| D6 | Fire stations | stations and their operating hours | our own table | ours |
```

Después:

```markdown
| D6 | Fire stations | stations, operating hours and responsible service | our own table, compiled from the list of stations published by SEPA (Servicio de Emergencias del Principado de Asturias) and from the municipal fire services of Oviedo and Gijón; the source and the date it was read are written in each row; the points are taken from OpenStreetMap | ours; as the points come from OpenStreetMap, the table is offered under ODbL 1.0 |
```

En el apartado «Conditions», después de la línea D2, añadimos:

```markdown
- **D6.** Our table; its points come from OpenStreetMap, so the table is given under the ODbL 1.0 with the attribution of D2. A row whose hours are `unknown` is not counted as a station staffed 24 h.
```

Y en la tabla «Downloads» sustituimos la línea `| D6 | not yet | | | |`:

```markdown
| D6 | `data/fire_stations.csv` in the workspace, 21 rows: the 19 stations of SEPA and the stations of the municipal services of Oviedo and Gijón | operating hours of SEPA read on 2026-12-13 from 112asturias.es (one page per station); Gijón read on 2026-12-26 from gijon.es ("Abierto 24 horas"); Oviedo: oviedo.es gives the address and no hours, written `unknown` | <date> | points from the Geofabrik extract of D2 (data up to 2026-12-13): the building of the station where OpenStreetMap has it (centre of its outline), otherwise the place node of the village whose address is given in TED notice 585083-2021 (Cangas del Narcea, Somiedo, Tineo, Valdés; column `location` = `village`); every point checked against the OpenStreetMap object named in its row; the point of Gijón lies 40 m from the coordinates on gijon.es |
```

En lugar de `<date>` escribimos el día en que se reunió la tabla. En una tabla propia se escriben sus servicios, sus fechas y sus fuentes. La línea de versión, bajo el título del archivo: el número sube en uno y la fecha es la de hoy; la nuestra pasa de `Version 0.7` a `Version 0.8`.

## Actualizamos el supuesto A6

Las dos reglas de la segunda pieza son supuestos del cálculo, y su sitio es el archivo de supuestos. Abrimos `docs/ASSUMPTIONS.md`, apartado A6. Las dos primeras frases del primer párrafo no se tocan. Al final, después de la frase `In a storm the real time is longer and some roads are closed.` y de un espacio, añadimos dos frases:

```markdown
Only fire stations of the service responsible for the municipality are used; in Asturias these are the stations of SEPA and the municipal services of Oviedo and Gijón. Roads and stations are taken within 20 km; the result is recalculated with 30 km, and if any time changes the margin is widened.
```

La primera frase es la regla del servicio: solo se usan los parques del servicio responsable del municipio; en Asturias, los del SEPA y los de los servicios municipales de Oviedo y Gijón. La segunda es la regla del margen: las carreteras y los parques se toman a 20 km como mucho, el resultado se vuelve a calcular con 30 km y, si cambia algún tiempo, el margen se amplía. Para otra región, en lugar de los servicios de Asturias se escriben los propios. Las palabras `no one-way rules yet` de ese párrafo se quedan por ahora: la etiqueta `oneway` solo la hemos anotado, y el camino por las carreteras todavía no se ha construido. La línea de versión, bajo el título del archivo: el número sube en uno y la fecha es la de hoy; la nuestra pasa de `Version 0.4` a `Version 0.5`.

Guardamos los dos documentos y anotamos el trabajo de la lección en el historial. En el terminal de VS Code, en la carpeta de la herramienta `linereach`, primero `git status` y `git diff`, y después:

```
git add linereach_core.py tests/test_core.py docs/ASSUMPTIONS.md docs/DATA.md
git commit -m "Road speeds read from the settings file; road_speed rule and two tests"
git push
```

La tabla de parques y el script de carreteras están en la carpeta de trabajo `linereach_lena`, no en la carpeta de la herramienta, así que no entran en esta anotación.

## Dato curioso

En Asturias no siempre hubo quince parques con guardia las 24 horas. El 1 de marzo de 2013 pasaron a la guardia de 24 horas siete parques: Pravia, Barres (Castropol), Tineo, Grado, Proaza, Villaviciosa y Piloña; desde entonces, de los 19 parques, 15 trabajan las 24 horas [12]. Entre esos siete está Proaza, uno de los tres parques que hoy cuentan para Lena. Nuestra tabla, reunida con las páginas de los parques en diciembre de 2026, da los mismos 15 y 4 [1]. Para el tiempo de llegada esto significa que, de noche, alrededor de los cuatro parques con guardia de día el parque más cercano es otro, y el tiempo hasta las casas de esa zona es mayor.

## Secretos del programador

**Una sola fuente de verdad.** Una cifra escrita en dos sitios acabará divergiendo. Las velocidades están ahora solo en el archivo de velocidades; el núcleo las lee, y el script toma de ellas también la lista de clases.

**La fuente, en cada fila de datos.** La tabla de parques son nuestros propios datos. Las columnas `location_source` y `hours_source` permiten a cualquiera comprobar cada fila y encontrar la que se ha quedado anticuada.

**Un «no lo sabemos» honesto.** `unknown` en el horario de Oviedo es mejor que la suposición `24 h`. La suposición se escondería en el cálculo, mientras que `unknown` el código lo ve y no puede calcularlo en silencio.

**El lugar de la decisión son los datos y los ajustes, no el código del cálculo.** El servicio de cada parque lo guarda la tabla, y qué servicio es responsable del municipio es una sola línea de ajuste, `service = "SEPA"`. Para otra región cambian la tabla y esa línea, y el cálculo es el mismo.

**La prueba de una regla, con su propio diccionario pequeño.** En `test_road_speed`, las velocidades están escritas en la propia prueba. Así la prueba comprueba la regla, no el archivo de ajustes, y no fallará si alguien cambia una velocidad en el archivo.

## Términos nuevos

| Término | Qué significa |
|---|---|
| proveedor `delimitedtext` | la parte de QGIS que lee una tabla de texto con separador como una capa; con `xField` e `yField`, como una capa de puntos |
| URL de un archivo, `Path.as_uri()` | la dirección de un archivo en la forma `file:///…`, como una dirección en el navegador |
| `QgsGeometry.fromPointXY(punto)` | una geometría hecha a partir de un punto: la geometría tiene `distance` y otras medidas |
| `QgsPointXY(x, y)` | un punto a partir de dos números: X y después Y; en grados, la longitud y después la latitud |
| servicio responsable | el servicio responsable de un municipio; en el cálculo entran solo sus parques |
| margen de 20 km | los parques y las carreteras se toman con este margen alrededor del municipio |
| `read_speeds` | función del núcleo: lee y comprueba el archivo de velocidades, clase → km/h |
| `road_speed` | función del núcleo: la velocidad de un tramo, la menor entre la de la clase y la señal numérica `maxspeed` |
| etiqueta `maxspeed` | la señal de limitación de velocidad de una carretera en OpenStreetMap, en km/h o con un valor de texto |
| etiqueta `oneway` | el sentido único en OpenStreetMap: `yes`, `-1`, `no`, `reversible`; en autopistas, autovías y glorietas se sobreentiende aunque falte la etiqueta |
| `texto.isdigit()` | `True` si todos los caracteres del texto son cifras |
| `hasattr(objeto, "nombre")` | si el objeto tiene ese nombre |
| `max(…, key=…)` | el elemento mayor según el valor que calcula la función de `key` |

## Si algo falla

**`(False, 0, '')`** en lugar de `(True, 21, 'EPSG:4326')`: la capa de parques no se ha abierto. Casi siempre la dirección está mal: al principio tiene que ir `file:///`, por eso escribimos `stations_file.as_uri()` y no solo la ruta. Si el archivo no está guardado en `linereach_lena/data`, `stations_file.exists()` responderá `False`.

**Los nombres de parques con tilde aparecen como `AvilÃ©s`**: el archivo no está guardado en UTF-8. En VS Code, la codificación se ve en la barra de estado de la parte inferior de la ventana; clic en ella → **Save with Encoding** → **UTF-8**.

**`AttributeError: module 'linereach_core' has no attribute 'read_speeds'`**: QGIS recuerda el núcleo cargado antes de los cambios. Reiniciamos QGIS. O bien el núcleo no está guardado en la carpeta de la herramienta `linereach`.

**`AttributeError: module 'linereach_core' has no attribute 'road_speeds_kmh'`**: algún script sigue tomando la velocidad del diccionario. Buscamos la línea con la palabra `road_speeds_kmh` y la sustituimos por la lectura del archivo de velocidades, como en `check_core.py`.

**`ValueError: road_speeds.csv, line 5: source is empty`**: en una línea del archivo de velocidades falta la fuente. No es un error del código: el archivo no ha superado la comprobación. Añadimos la fuente.

**Se ha ejecutado el script de carreteras por segunda vez, y la capa del proyecto es la antigua.** La capa `roads` del archivo `roads.gpkg` se sustituye por la nueva, pero la capa ya añadida al proyecto el script no la toca y escribe `the project already has the layer roads: nothing to add`. Para ver el resultado nuevo, quitamos la capa `roads` del proyecto (clic derecho → **Remove Layer…**) y volvemos a ejecutar el script.

## Sus datos

**Su región.** Reúna la tabla de parques de su territorio con las mismas columnas, en VS Code, igual que nosotros: la lista de parques y el horario, de la web del servicio; el punto, buscando en openstreetmap.org; la fuente, en cada fila. Si un parque no está en OpenStreetMap, tome el punto del pueblo y escriba `village`. Coteje al menos un punto con una fuente independiente, como cotejamos el de Gijón.

**Su servicio.** Si su municipio lo atiende otro servicio, escriba su nombre en la variable `service`: los parques se seleccionarán por ese valor de la columna `service`. Calcule qué parques están a 20 km como mucho y cuáles entre 20 y 30 km.

**Sus velocidades.** Si tiene otras normas de circulación, cambie las velocidades y las fuentes en el archivo de velocidades y lance las pruebas: `test_speeds_file` comprueba el número de líneas y la velocidad de `residential`; ajústela a su archivo.

## Tres preguntas para pensar

1. ¿Por qué el parque de Oviedo no cuenta para Lena, aunque está a 18,7 km de su límite?

:::{dropdown} Respuesta
Lena la atiende el SEPA, y el parque de Oviedo pertenece al servicio municipal de Oviedo. En el cálculo entran solo los parques del servicio responsable del municipio.
:::

2. En una calle de clase `residential` hay una señal de `70`. ¿Qué velocidad tomará `road_speed`, y por qué?

:::{dropdown} Respuesta
50 km/h. El límite de la clase es 50, la señal es más permisiva, y el camión de bomberos está limitado por su propio límite. La regla toma el menor de los dos.
:::

3. ¿Para qué quitar el diccionario de velocidades del núcleo, si sus cifras coincidían con el archivo?

:::{dropdown} Respuesta
Dos sitios para una misma regla acabarán divergiendo: se corrige el archivo, se olvida el diccionario, y la herramienta calcula con las velocidades antiguas. Ahora las velocidades están en un solo sitio, y cada una tiene su fuente.
:::

## Tres ejercicios

1. ¿Cuántos tramos de carretera de clase `track` hay en la capa de carreteras, y cuántos minutos suman entre todos?

:::{dropdown} Respuesta
```python
len([road for road in roads.getFeatures() if road["highway"] == "track"])
```

```
4170
```

```python
round(sum(road["minutes"] for road in roads.getFeatures() if road["highway"] == "track"), 1)
```

```
4384.8
```

4170 tramos y 4384,8 minutos. Lo comprobamos a mano: la longitud de la clase es de 2189,0 km, y a 30 km/h eso son 2189,0 / 30 × 60 = 4378 minutos. En la capa hay 6,8 minutos más: en algunas pistas de tierra la señal `maxspeed` es más estricta que 30, y allí la velocidad es menor. La suma no puede ser menor que 4378: la regla `road_speed` solo baja la velocidad.
:::

2. En una pista de tierra, `track`, de 3 km hay una señal de `20`. ¿Qué velocidad tomará `road_speed` y cuántos minutos se tarda en el tramo? Responda según la regla y compruébelo con las funciones del núcleo.

:::{dropdown} Respuesta
El límite de la clase `track` es de 30 km/h, y la señal de 20 es más estricta: tomamos 20 km/h. El tiempo: 3 km / 20 km/h × 60 = 9 minutos. Sin señal serían 3 / 30 × 60 = 6 minutos.

```python
core.road_speed("track", "20", speeds)
```

```
20.0
```

```python
core.segment_minutes(3.0, core.road_speed("track", "20", speeds))
```

```
9.0
```

Si la consola responde `NameError`, es que no recuerda `core` o `speeds`: repita las celdas de la tercera pieza, desde `tool_folder = …` hasta `speeds = …`.
:::

3. De noche solo sale un parque con guardia las 24 horas. ¿Cuántos parques del SEPA pueden salir de noche? Calcúlelo primero con las respuestas de la lección y compruébelo después con código sobre la capa de parques.

:::{dropdown} Respuesta
El SEPA tiene 19 parques, y cuatro de ellos solo tienen guardia de día y de tarde: Caso, Grandas de Salime, Ibias y Somiedo. Quedan 19 − 4 = 15.

```python
stations = project.mapLayersByName("fire_stations")[0]
```

```python
sum(1 for station in stations.getFeatures() if station["service"] == "SEPA" and station["hours"] == "24 h")
```

```
15
```

Los mismos 15. El parque de Oviedo, con su `unknown`, tampoco entraría en esta cuenta sin la condición del servicio: `unknown` no es `24 h`.
:::

## Notas y fuentes

1. 112 Asturias, parques de bomberos del SEPA: la lista y las páginas de 19 parques, horario de guardia («Su horario de atención es…»); consultadas el 13.12.2026. <https://www.112asturias.es/parques-bomberos>
2. TED, anuncio 585083-2021: Servicio de limpieza de las instalaciones de la Zona Occidente; direcciones de los parques de Valdés, Castropol, Grandas de Salime, Cangas del Narcea, Tineo, Somiedo, Ibias y otros. <https://ted.europa.eu/en/notice/585083-2021/pdf>
3. OpenStreetMap, extracto de Geofabrik para Asturias `asturias-latest.osm.pbf`, datos hasta el 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
4. LineReach, pliego de condiciones `docs/SPEC.md`, versión 0.8, apartado 3 (datos de entrada, margen de 20 km), y supuestos `docs/ASSUMPTIONS.md`, versión 0.8, A6 (servicio responsable, recálculo con 30 km) y A7 (velocidades: límites para camiones, RGC, artículos 48 y 50). <https://github.com/ElviraGD-lab/linereach>
5. PyQGIS Developer Cookbook, Loading Layers: capa a partir de una tabla de texto, proveedor `delimitedtext`, dirección `file://…` con los ajustes `delimiter`, `xField`, `yField`; el ajuste `crs` lo comprobamos ejecutándolo. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/loadlayer.html>
6. Python 3.12, módulo `pathlib`: `Path.as_uri()`. <https://docs.python.org/3.12/library/pathlib.html>
7. Área de Bomberos del SEPA, «La organización en la lucha contra los incendios forestales en Asturias», Revista Foresta, 2018, n.º 71, p. 32: consorcio del Principado y 76 municipios, salvo Oviedo y Gijón, que tienen sus propios servicios. <https://www.forestales.net/revistas/articulos/287/completo/la_organizacion_en_la_lucha_contra_los_incendios_f.pdf>
8. elDiario.es, 13.04.2023, «Los Bomberos de Asturias retoman sus protestas…»: Bomberos de Asturias atiende 76 municipios; Oviedo y Gijón tienen sus propios servicios. <https://www.eldiario.es/1_9a5cf4>
9. OpenStreetMap Wiki, Key:maxspeed: valor en km/h por defecto, valores de texto como `ES:urban` y `none`. <https://wiki.openstreetmap.org/wiki/Key:maxspeed>
10. Python 3.12, tipo `str`: `str.isdigit()`, `str.strip()`. <https://docs.python.org/3.12/library/stdtypes.html#str.isdigit>
11. OpenStreetMap Wiki, Key:oneway: valores `yes`, `no`, `-1` (en contra del sentido de la línea), `reversible`; en `highway=motorway` y `junction=roundabout` el sentido único se sobreentiende por definición, y la etiqueta es opcional. <https://wiki.openstreetmap.org/wiki/Key:oneway>
12. Asturias Mundial, 28.02.2013, «Quince parques de bomberos de Asturias amplían la guardia a 24 horas»: desde el viernes 1 de marzo, siete parques pasan a la guardia de 24 horas; en total, 15 de 19 con guardia de 24 horas. <https://www.asturiasmundial.com/noticia/39387/quince-parques-bomberos-asturias-amplian-guardia-24-horas/>
13. Ayuntamiento de Gijón, Directorio, «Bomberos»: «Abierto 24 horas», Ctra. Carbonera (As-246), 96, coordenadas 43.515687, -5.679437; consultado el 26.12.2026. <https://www.gijon.es/es/directorio/parque-de-bomberos>
14. Ayuntamiento de Oviedo, «Bomberos»: Edificio de Seguridad Ciudadana, C/ Camino de Rubín, 39; la página no da el horario de guardia; consultado el 26.12.2026. <https://www.oviedo.es/vive/seguridad-ciudadana/bomberos>
15. Las respuestas las obtuvimos el 26.12.2026: la consola y los scripts, en QGIS 4.4.0 (macOS); las pruebas, con Python 3.12.11 de QGIS 4.4.0 en el terminal de VS Code; la búsqueda en openstreetmap.org, el 26.12.2026. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
16. Real Decreto 1428/2003, Reglamento General de Circulación, texto consolidado: artículos 48 (velocidades máximas fuera de poblado, 48.1.a y 48.1.f) y 50 (vías urbanas y travesías). BOE-A-2003-23514. <https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514> (consultado el 06.12.2026).
