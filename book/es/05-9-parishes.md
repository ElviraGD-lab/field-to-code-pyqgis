---
title: "Las parroquias y la comprobación de las sumas"
---

## Dónde lo dejamos

En el proyecto tenemos la capa de edificios residenciales de Lena: 4183 edificios y 8196 viviendas, un objeto por edificio, con los campos `localId`, `currentUse` y `numberOfDwellings`. Esta capa se queda en manos de quien ejecuta la herramienta: no vamos a publicar datos de edificios concretos. En los resultados abiertos solo habrá totales por partes del municipio, y donde haya menos de cinco edificios residenciales no habrá ninguna cifra.

Las partes de un municipio en Asturias son las parroquias. Hoy las tomamos y contamos los edificios residenciales y las viviendas de cada parroquia. De aquí sale también una de nuestras reglas de comprobación, la de las «Sumas»: las viviendas sumadas por parroquias tienen que dar exactamente lo mismo que las viviendas sumadas por edificios. Si las sumas no cuadran, es que algún edificio se ha perdido o se ha contado dos veces.

Los archivos y las capas de la lección. Tres nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `residential_buildings` | **capa de edificios residenciales** | los edificios residenciales de Lena con su número de viviendas, del archivo de edificios `output/buildings.gpkg` |
| `scripts/05_09_parishes.py` | **script de parroquias** | script nuevo: toma las parroquias del servicio, cuenta en cada una los edificios residenciales y las viviendas y las guarda |
| `output/parishes.gpkg` | **archivo de parroquias** | archivo de resultados nuevo |
| capa `parishes` | **capa de parroquias** | capa nueva: las parroquias de Lena con su número de edificios residenciales y de viviendas |

En la carpeta de la herramienta `linereach` cambia hoy el registro de datos `docs/DATA.md`.

## Preparación: la capa de edificios residenciales

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'residential_buildings', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Hoy nos hace falta `residential_buildings`.

**Si `residential_buildings` no está en la lista**, abrimos en el editor el script de edificios `scripts/05_08_buildings.py`, pulsamos **Run Script** y guardamos el proyecto.

## Qué queremos saber

Cuántos edificios residenciales y cuántas viviendas hay en cada parroquia de Lena, y si las sumas por parroquias cuadran con la suma por edificios.

La idea de la lección:

```
map service (REST)            each building gets its parish          each parish gets its totals

query -> answer in JSON  ->   building + code of the parish   ->     parish + count + sum
24 parishes of Lena           (join by location)                     (join by the field code)

                                            check: sum over parishes + outside = sum over buildings
```

Cuatro pasos:

1. **Tomar las parroquias del servicio.** El servicio de mapas de IDEAS responde a una consulta con un texto JSON. Primero leeremos esa respuesta con nuestros propios ojos, y después haremos con ella una capa.
2. **Dar a cada edificio su parroquia.** Por localización: el edificio recibe el código de la parroquia en la que está.
3. **Sumar las viviendas por parroquias y asignar los totales a las parroquias.** Los totales quedan en una tabla aparte, y los unimos a la capa de parroquias por un campo común, el código de la parroquia.
4. **Comprobar las sumas.** La suma por parroquias más lo que no ha caído en ninguna parroquia tiene que dar la suma por edificios.

El código nuevo pertenece a la capa de QGIS: el servicio, las capas, la localización, los campos. El núcleo hoy no cambia.

La comprobación de la lección: en el archivo de parroquias hay 24 parroquias, y la suma de viviendas por parroquias, junto con las viviendas fuera de toda parroquia, es igual a 8196.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Parroquias de Lena | IDEAS, Principado de Asturias: servicio de mapas «UnidadesAdministrativas», capa «Parroquias» | el estado del servicio el día de la consulta | EPSG:25830 (así se lo pedimos al servicio) | la consulta, más abajo |
| Edificios residenciales | capa de edificios residenciales del archivo de edificios | edición del catastro del 21.08.2026 | EPSG:25830 | ya está en el proyecto de QGIS |

La capa de parroquias, según su descripción, está hecha para la estadística y no es un límite oficial; se revisa una vez al año [1]. Para nuestro trabajo es justo lo que hace falta: sumamos viviendas por partes del municipio, no decidimos de quién es el terreno. La licencia del servicio es CC BY 4.0, y la atribución es la misma que la del límite, pero sin la mención al IGN: el titular de la capa Parroquias es el propio Principado [1]:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026)
```

Bajo los totales por parroquias, en los que las viviendas vienen del catastro, ponemos también una segunda atribución:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
```

## Pieza 1. Una consulta al servicio es una dirección

El servicio de mapas de IDEAS es un servidor que responde a preguntas hechas con una dirección en el navegador. A estos servicios se les llama REST: la pregunta es una dirección con parámetros, y la respuesta, un texto. No hace falta instalar nada: sirve un navegador normal.

Primero miramos la propia capa de parroquias. Abrimos en el navegador:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3>

Es la página de la capa número 3 del servicio «UnidadesAdministrativas». En ella:

| Qué hay en la página | Qué tienen las parroquias |
|---|---|
| Name | Parroquias |
| Fields | entre los campos: `concejo` (municipio), `code` (código de la parroquia), `topo_ofi` (nombre), `shape` (contorno) |
| MaxRecordCount | 2000: el servicio no entrega más de dos mil objetos en una respuesta |
| Supported Query Formats | JSON, geoJSON, PBF |

Las preguntas a una capa se hacen en la dirección de la capa con el añadido `/query`. La propia pregunta se escribe con parámetros después del signo `?` de la dirección [5]:

| Parámetro | Qué significa | En nuestro caso |
|---|---|---|
| `where` | la condición de selección, como en una expresión de QGIS | `concejo = 'LENA'` |
| `outFields` | qué campos devolver | `code,topo_ofi` |
| `outSR` | en qué sistema de referencia de coordenadas devolver los contornos | `25830` |
| `f` | en qué formato va la respuesta | `geojson` |

En una dirección no se pueden escribir tal cual los espacios, las comillas y las comas: ahí tienen su propio significado. Se sustituyen por códigos: el espacio por `+`, `'` por `%27`, `=` por `%3D`, `,` por `%2C`. Hacerlo a mano es incómodo y es fácil equivocarse. Lo hace la función `urlencode` del módulo `urllib.parse`, que viene con Python [2]. La importamos:

```python
from urllib.parse import urlencode
```

La dirección a la que se hacen las preguntas:

```python
service = "https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query"
```

Los parámetros los escribimos como un diccionario: la clave es el nombre del parámetro, y el valor, lo que pedimos. Para empezar, escribimos el nombre del municipio como lo escribimos nosotros:

```python
query = {"where": "concejo = 'Lena'", "outFields": "code,topo_ofi", "outSR": "25830", "f": "geojson"}
```

Montamos la dirección. `urlencode(query)` convierte el diccionario en una cadena de parámetros, y la f-string la pone detrás de la dirección del servicio y del signo `?`:

```python
url = f"{service}?{urlencode(query)}"
```

```python
url
```

```
'https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=concejo+%3D+%27Lena%27&outFields=code%2Ctopo_ofi&outSR=25830&f=geojson'
```

Se ve cómo `urlencode` ha sustituido los espacios, las comillas, el signo igual y la coma.

**En pocas palabras:** una pregunta a un servicio REST es una dirección con parámetros; los parámetros los escribimos como un diccionario, y `urlencode` lo convierte en una cadena de dirección correcta.

## Pieza 2. La respuesta: JSON y capa

Hacemos una capa con esta dirección. El proveedor `ogr` sabe leer la respuesta del servicio directamente desde la dirección, como si fuera un archivo:

```python
attempt = QgsVectorLayer(url, "parishes_service", "ogr")
```

```python
attempt.isValid(), attempt.featureCount()
```

```
(True, 0)
```

La capa se ha abierto, pero tiene cero parroquias. No hay error: el servicio ha respondido con toda honradez que no tiene parroquias con `concejo = 'Lena'`. ¿Cómo escribe entonces los municipios? Le pedimos todos los valores distintos del campo `concejo`, sin contornos. Abrimos en el navegador:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=1%3D1&outFields=concejo&returnDistinctValues=true&returnGeometry=false&f=json>

Aquí, `where=1%3D1` es la condición `1=1`, cierta para todas las parroquias; `returnDistinctValues=true`, cada valor una sola vez, y `returnGeometry=false`, sin contornos. En la respuesta hay 78 nombres de municipios, y todos están escritos en mayúsculas: `ALLANDE`, `ALLER`, …, `LENA`.

La condición `where` compara el texto letra por letra, y para el servicio `Lena` no es `LENA`. Corregimos la condición en el diccionario y volvemos a montar la dirección:

```python
query["where"] = "concejo = 'LENA'"
```

```python
url = f"{service}?{urlencode(query)}"
```

Antes de hacer la capa, miramos la propia respuesta con nuestros ojos. Imprimimos la dirección (`url` en la consola), la copiamos sin las comillas y la abrimos en el navegador. El navegador mostrará un texto. Es GeoJSON, una variante de JSON para datos geográficos. Resumida, tiene esta forma:

```
{"type": "FeatureCollection",
 "crs": {...},
 "features": [
   {"type": "Feature",
    "geometry": {"type": "Polygon", "coordinates": [[[x, y], [x, y], ...]]},
    "properties": {"code": "331500", "topo_ofi": "PIÑERA"}},
   ...
 ]}
```

JSON está construido como los diccionarios y las listas de Python: las llaves son un diccionario «clave: valor», y los corchetes, una lista. La respuesta es un diccionario. En él, bajo la clave `features`, hay una lista de objetos. Cada objeto tiene `geometry`, el contorno con sus coordenadas, y `properties`, los campos que hemos pedido. El proveedor `ogr` construye la capa de QGIS justo a partir de eso: un objeto por cada elemento de `features`, los campos a partir de `properties` y el contorno a partir de `geometry`.

Ahora, la capa:

```python
parishes = QgsVectorLayer(url, "parishes_service", "ogr")
```

```python
parishes.isValid(), parishes.featureCount(), parishes.crs().authid()
```

```
(True, 24, 'EPSG:25830')
```

24 parroquias, y en el sistema de referencia de coordenadas que hemos pedido con el parámetro `outSR`.

```python
parishes.fields().names()
```

```
['code', 'topo_ofi']
```

Exactamente los dos campos que pedimos en `outFields`. La primera parroquia:

```python
first_parish = next(parishes.getFeatures())
```

```python
first_parish["code"], first_parish["topo_ofi"]
```

```
('331500', 'PIÑERA')
```

**¿Está completa la respuesta?** La capa tiene un tope: 2000 objetos por respuesta. Las parroquias son 24, muy lejos del tope. Pero conviene cotejar lo que ha llegado con lo que el propio servicio cuenta. Para eso está el parámetro `returnCountOnly`: el servicio no responde con los objetos, sino con su número. Abrimos en el navegador:

<https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query?where=concejo%3D%27LENA%27&returnCountOnly=true&f=json>

La respuesta:

```
{"count":24}
```

El servicio conoce 24 parroquias de Lena, y 24 han llegado a la capa.

**En pocas palabras:** el servicio responde con un texto JSON; `ogr` hace con la respuesta una capa; la condición `where` compara el texto letra por letra; el número de objetos que han llegado lo cotejamos con el número que da el servicio.

## Pieza 3. A cada edificio, su parroquia

Ahora hay que saber en qué parroquia está cada edificio residencial. Para eso está la herramienta de Processing `native:joinattributesbylocation`; en el panel **Processing Toolbox** se llama **Join attributes by location** [3]. Toma la capa a la que unimos (`INPUT`, en nuestro caso los edificios) y la capa de la que tomamos los campos (`JOIN`, en nuestro caso las parroquias). Cada edificio recibe los campos de la parroquia con la que tiene la relación de localización indicada.

La capa de edificios residenciales:

```python
buildings = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
buildings.featureCount(), buildings.crs().authid()
```

```
(4183, 'EPSG:25830')
```

Las dos capas están en EPSG:25830: se puede comparar su localización.

Hacemos la unión. La línea es larga; es una sola celda:

```python
with_parish = processing.run("native:joinattributesbylocation", {"INPUT": buildings, "JOIN": parishes, "PREDICATE": [0], "JOIN_FIELDS": ["code", "topo_ofi"], "METHOD": 2, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parámetro | Qué significa |
|---|---|
| `"INPUT": buildings` | a qué capa unimos: los edificios |
| `"JOIN": parishes` | de dónde tomamos los campos: las parroquias |
| `"PREDICATE": [0]` | qué relación de localización: `0`, se cortan (intersects) |
| `"JOIN_FIELDS": ["code", "topo_ofi"]` | qué campos de la parroquia se anotan en el edificio |
| `"METHOD": 2` | si el edificio corta dos parroquias, tomar aquella con la que comparte más superficie |
| `"DISCARD_NONMATCHING": False` | los edificios sin parroquia no se descartan: se quedan con los campos vacíos |
| `"PREFIX": ""` | no añadir nada a los nombres de los campos unidos |

¿Por qué `METHOD: 2`? La herramienta tiene tres formas de actuar cuando un edificio corta varias parroquias. `0`: crear un objeto aparte para cada parroquia; el edificio se desdobla, y sus viviendas caen en las dos parroquias. `1`: tomar la primera parroquia que encuentre. `2`: tomar la parroquia con la mayor superficie común. Necesitamos que cada edificio caiga exactamente en una parroquia, y en aquella donde está en su mayor parte. Es `2`.

¿Y por qué `DISCARD_NONMATCHING: False`? Si un edificio no ha caído en ninguna parroquia, queremos saberlo, no perderlo en silencio.

```python
with_parish.featureCount(), with_parish.fields().names()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings', 'code', 'topo_ofi'])
```

4183 edificios, tantos como había, y a cada uno se le han añadido los campos `code` y `topo_ofi`. ¿Hay edificios que se han quedado sin parroquia?

```python
outside = [f for f in with_parish.getFeatures() if f["code"] is None]
```

```python
len(outside), sum(f["numberOfDwellings"] for f in outside)
```

```
(2, 2)
```

Dos edificios. A los resultados abiertos, es decir, a la tabla por territorios, las viviendas de estos dos edificios no pasan: según la regla del pliego de condiciones, un total no se muestra donde hay menos de cinco edificios residenciales. Aquí, en la comprobación de las sumas, ese resto se ve: sin él las sumas no cuadran.

¿Qué edificios son? Miramos a qué distancia está cada uno del límite del municipio. Primero tomamos la geometría del límite, de la capa `boundary`:

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

Después, la distancia de cada uno de los dos edificios al límite, en metros y con un decimal:

```python
[round(f.geometry().distance(boundary_geometry), 1) for f in outside]
```

```
[148.1, 8.4]
```

8,4 y 148,1 metros: son los dos edificios residenciales del catastro de Lena que están enteros fuera del límite del municipio. El mapa de parroquias está ajustado al mismo límite, y fuera de él no hay parroquias de Lena. En el supuesto A8 están anotados cuatro edificios residenciales que no están dentro del límite: dos están fuera y dos lo cruzan. Sin parroquia se han quedado solo los dos primeros. Los edificios que cruzan la línea límite sí han recibido parroquia: se cortan con una parroquia de Lena por la parte que queda dentro del límite.

**En pocas palabras:** `native:joinattributesbylocation` da a cada edificio los campos de la parroquia en la que está; `METHOD: 2`, exactamente una parroquia por edificio; los 2 edificios de fuera del límite se han quedado sin parroquia.

## Pieza 4. La suma de viviendas por parroquias

Ahora cada edificio tiene el código de su parroquia. Sumar las viviendas por códigos se puede hacer con un diccionario, como hemos hecho más de una vez. Pero Processing tiene una herramienta que lo hace de una vez y entrega una tabla: `native:statisticsbycategories` [4]. Divide los objetos en grupos según el valor de un campo (las categorías) y para cada grupo calcula valores resumen de otro campo.

```python
by_parish = processing.run("native:statisticsbycategories", {"INPUT": with_parish, "VALUES_FIELD_NAME": "numberOfDwellings", "CATEGORIES_FIELD_NAME": ["code"], "OUTPUT": "memory:"})["OUTPUT"]
```

| Parámetro | Qué significa |
|---|---|
| `"VALUES_FIELD_NAME": "numberOfDwellings"` | qué contamos: el número de viviendas |
| `"CATEGORIES_FIELD_NAME": ["code"]` | por qué campo dividimos en grupos: el código de la parroquia |

```python
by_parish.featureCount(), by_parish.fields().names()
```

```
(25, ['code', 'count', 'unique', 'min', 'max', 'range', 'sum', 'mean', 'median', 'stddev', 'minority', 'majority', 'q1', 'q3', 'iqr'])
```

Es una tabla sin contornos: una fila por grupo. Hay 25 filas: 24 parroquias y un grupo más, del que hablamos abajo. De todas las columnas nos hacen falta dos: `count`, cuántos objetos hay en el grupo, es decir, edificios residenciales, y `sum`, la suma de viviendas.

Miramos dos filas de la tabla: el grupo sin código y una parroquia, La Pola. La fila de la parroquia la buscaremos por su código. El código se ve en la respuesta del servicio que abrimos en el navegador. Buscamos allí `POLA, LA` (**Cmd+F** en macOS, **Ctrl+F** en Windows y Linux): así escribe el servicio este nombre. Al lado, en las mismas `properties`, está el código `331600`. Ahora, las dos filas. Es un bucle de tres líneas, una sola celda. Después de la última línea pulsamos **Enter** otra vez, en una línea vacía.

```python
for f in by_parish.getFeatures():
    if f["code"] in [None, "331600"]:
        print(f["code"], f["count"], f["sum"])
```

```
None 2 2.0
331600 966 4550.0
```

El grupo vigésimo quinto es `None`: los dos edificios sin parroquia. La herramienta no los ha descartado, sino que los ha reunido en un grupo propio. La suma ha llegado como número decimal, `4550.0`: la herramienta siempre responde así, sea cual sea el campo.

**En pocas palabras:** `native:statisticsbycategories` divide los edificios por código de parroquia y calcula para cada grupo el número de edificios (`count`) y la suma de viviendas (`sum`).

## Pieza 5. La unión por valor de campo

Los totales están en una tabla, y las parroquias, en una capa con contornos. Para obtener las parroquias con sus totales, hay que poner a cada fila de la tabla su parroquia. Lo que tienen en común es el código de la parroquia: en la tabla está en el campo `code`, y en la capa de parroquias, también en el campo `code`.

A un campo así se le llama campo clave. Unir por un campo clave es lo mismo que hace sobre el terreno un ingeniero con dos estadillos: en uno, las estacas con sus coordenadas; en el otro, las estacas con sus cotas, y las filas se casan por el número de la estaca. La herramienta de Processing para esto es `native:joinattributestable`, en el panel **Processing Toolbox**, **Join attributes by field value** [3]:

```python
parishes_counted = processing.run("native:joinattributestable", {"INPUT": parishes, "FIELD": "code", "INPUT_2": by_parish, "FIELD_2": "code", "FIELDS_TO_COPY": ["count", "sum"], "METHOD": 1, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:"})["OUTPUT"]
```

| Parámetro | Qué significa |
|---|---|
| `"INPUT": parishes`, `"FIELD": "code"` | a qué capa unimos y su campo clave |
| `"INPUT_2": by_parish`, `"FIELD_2": "code"` | de dónde tomamos los campos y el campo clave allí |
| `"FIELDS_TO_COPY": ["count", "sum"]` | qué campos pasamos |
| `"METHOD": 1` | tomar solo la primera fila que coincida: cada código tiene una sola fila de totales |
| `"DISCARD_NONMATCHING": False` | una parroquia para la que no se encuentre fila de totales no se descarta |

La fila de la tabla con el código `None` no coincide con ninguna parroquia, así que no entra en la capa de parroquias. La tendremos en cuenta nosotros, en la comprobación de las sumas.

```python
parishes_counted.featureCount(), parishes_counted.fields().names()
```

```
(24, ['code', 'topo_ofi', 'count', 'sum'])
```

24 parroquias con los campos `count` (edificios residenciales) y `sum` (viviendas). Las imprimimos todas, de más viviendas a menos. `sorted` ordena los objetos, `key` indica por qué valor, y `reverse=True`, de mayor a menor:

```python
for f in sorted(parishes_counted.getFeatures(), key=lambda f: f["sum"], reverse=True):
    print(f["topo_ofi"], f["count"], int(f["sum"]))
```

```
POLA, LA 966 4550
CAMPUMANES 374 569
VIL.LAYANA 342 467
CASTIEL.LO 240 274
TEYEO 185 185
PAYARES 166 180
CARABANZO 149 167
XOMEZANA 159 161
ZUREA 152 152
FELGUERAS 145 152
MUÑÓN CIMIRU 150 149
CASORVÍA 138 143
PUENTES, LAS 119 131
ERÍAS 121 123
PIÑERA 113 116
MUÑÓN FONDIRU 110 112
COLUMBIEL.LO 108 107
SOTIEL.LO 89 91
CHANOS DE SOMERÓN 63 69
TUÍZA 70 68
PARANA 63 64
CONGOSTINAS 62 63
CABEZÓN 55 57
SAMIGUEL DEL RÍO 42 44
```

`lambda f: f["sum"]` es una pequeña función sin nombre, escrita en el mismo sitio: recibe la parroquia `f` y responde con su suma de viviendas. Con esas respuestas ordena `sorted` las parroquias.

Más de la mitad de las viviendas de Lena están en una sola parroquia, La Pola, donde está la capital del municipio: 4550 de 8196. En las demás parroquias hay entre 44 y 569. En todas, salvo La Pola, Campumanes, Vil.layana y Castiel.lo, hay casi tantas viviendas como edificios residenciales: son casas sueltas. En Lena no hay parroquias con menos de cinco edificios residenciales, así que aquí no hay que suprimir ninguna cifra.

**En pocas palabras:** `native:joinattributestable` casa la tabla de totales con la capa de parroquias por el campo clave, el código de la parroquia; en La Pola está más de la mitad de las viviendas de Lena.

## Pieza 6. La comprobación de las «Sumas»

Ahora, la comprobación propiamente dicha. Las viviendas por parroquias:

```python
in_parishes = sum(f["sum"] for f in parishes_counted.getFeatures())
```

Las viviendas por edificios:

```python
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
```

Las tres cifras juntas: por parroquias, fuera de toda parroquia y por edificios:

```python
in_parishes, sum(f["numberOfDwellings"] for f in outside), all_dwellings
```

```
(8194.0, 2, 8196)
```

```python
in_parishes + sum(f["numberOfDwellings"] for f in outside) == all_dwellings
```

```
True
```

Por parroquias, 8194, y junto con las viviendas de los dos edificios de fuera de toda parroquia, exactamente 8196. No se ha perdido ninguna vivienda ni se ha contado ninguna dos veces.

¿Por qué no comparamos sin más «por parroquias» y «por edificios»? Porque 8194 no es igual a 8196, y la comprobación, así planteada, fallaría. Pero la diferencia no es un error de cálculo: son los dos edificios conocidos de fuera del límite, que están anotados en los supuestos. Por eso, en el informe, los totales por parroquias llevarán una fila más, «fuera de toda parroquia», y la comprobación exige la igualdad exacta de la suma completa. Si algún día la igualdad deja de cumplirse, es que algún edificio se ha desdoblado en la unión o se ha perdido, y eso ya es un error.

**En pocas palabras:** las viviendas por parroquias, 8194, junto con las de los dos edificios de fuera de toda parroquia, dan exactamente 8196 por edificios; la fila «fuera de toda parroquia» es parte del informe, no un error.

## Al archivo del script

Lo reunimos todo en el script de parroquias. Qué tiene de nuevo respecto a la consola:

- **El nombre del municipio, en una sola línea**, `municipality_name = "LENA"`, en mayúsculas, como lo escribe el servicio. Con ella se monta la condición `where`.
- **La comprobación de la respuesta del servicio:** han llegado parroquias, y son menos que el tope del servicio, 2000. Si son cero, el script se detiene y sugiere revisar el nombre.
- **La comprobación de las sumas, en el propio script:** si la suma por parroquias, junto con las viviendas fuera de toda parroquia, no es igual a la suma por edificios, el script se detiene.
- **El script imprime** cuántas parroquias tienen menos de cinco edificios residenciales: sus cifras no se muestran en las publicaciones.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `05_09_parishes.py`. Es el **script de parroquias**, y así lo llamaremos hasta el final del libro.

```python
# Parishes of the municipality from the IDEAS map service, with the residential buildings
# and dwellings of each parish, saved to output/parishes.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer residential_buildings in the project.
# Data: Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026);
# Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path
from urllib.parse import urlencode

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_name = "LENA"               # as the field concejo writes it: capital letters
service = "https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3/query"
max_records = 2000                       # MaxRecordCount of the layer Parroquias
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
output_file = Path(project.homePath()) / "output" / "parishes.gpkg"
query = {
    "where": f"concejo = '{municipality_name}'",
    "outFields": "code,topo_ofi",
    "outSR": "25830",
    "f": "geojson",
}
parishes = QgsVectorLayer(f"{service}?{urlencode(query)}", "parishes_service", "ogr")
found = project.mapLayersByName("residential_buildings")

# Check the input
if not found:
    raise ValueError("the project has no layer residential_buildings: run the buildings script first")
buildings = found[0]
if not parishes.isValid() or parishes.featureCount() == 0:
    raise ValueError(f"no parishes for concejo = '{municipality_name}': check the name, in capital letters")
if parishes.featureCount() >= max_records:
    raise ValueError(f"{parishes.featureCount()} parishes: the answer of the service may be cut")
for layer in [parishes, buildings]:
    if layer.crs().authid() != target_crs:
        raise ValueError(f"{layer.name()} is in {layer.crs().authid()}, expected {target_crs}")
print(f"parishes: {parishes.featureCount()}, {parishes.crs().authid()}")

# Calculate
with_parish = processing.run("native:joinattributesbylocation", {
    "INPUT": buildings,
    "JOIN": parishes,
    "PREDICATE": [0],                    # intersects
    "JOIN_FIELDS": ["code", "topo_ofi"],
    "METHOD": 2,                         # the parish with the largest overlap: one parish per building
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
by_parish = processing.run("native:statisticsbycategories", {
    "INPUT": with_parish,
    "VALUES_FIELD_NAME": "numberOfDwellings",
    "CATEGORIES_FIELD_NAME": ["code"],
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted = processing.run("native:joinattributestable", {
    "INPUT": parishes,
    "FIELD": "code",
    "INPUT_2": by_parish,
    "FIELD_2": "code",
    "FIELDS_TO_COPY": ["count", "sum"],  # count: residential buildings; sum: dwellings
    "METHOD": 1,
    "DISCARD_NONMATCHING": False,
    "PREFIX": "",
    "OUTPUT": "memory:",
})["OUTPUT"]
parishes_counted.setName("parishes")

# Check the result
all_dwellings = sum(f["numberOfDwellings"] for f in buildings.getFeatures())
in_parishes = int(sum(f["sum"] or 0 for f in parishes_counted.getFeatures()))
outside = [f for f in with_parish.getFeatures() if f["code"] is None]
outside_dwellings = sum(f["numberOfDwellings"] for f in outside)
if in_parishes + outside_dwellings != all_dwellings:
    raise ValueError(f"dwellings by parish {in_parishes} + outside {outside_dwellings} != all {all_dwellings}")
print(f"dwellings: all {all_dwellings}, in parishes {in_parishes}, outside every parish {outside_dwellings} ({len(outside)} buildings)")
small = [f["topo_ofi"] for f in parishes_counted.getFeatures() if (f["count"] or 0) < 5]
print(f"parishes with fewer than 5 residential buildings (numbers not published): {len(small)}")

# Save
processing.run("native:package", {
    "LAYERS": [parishes_counted],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {parishes_counted.name()}")

if project.mapLayersByName("parishes"):
    print("the project already has the layer parishes: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=parishes", "parishes", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer parishes did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: parishes, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Lo nuevo del script, línea a línea:

| Línea | Qué hace |
|---|---|
| `from urllib.parse import urlencode` | importa la función que monta la cadena de parámetros de la dirección |
| `municipality_name = "LENA"` | el nombre del municipio tal como lo escribe el servicio |
| `query = {...}` con `f"concejo = '{municipality_name}'"` | la condición de selección se monta a partir del nombre |
| `QgsVectorLayer(f"{service}?{urlencode(query)}", ...)` | la capa, directamente desde la respuesta del servicio |
| `if not parishes.isValid() or parishes.featureCount() == 0:` | `or` significa «o»: detenerse si la capa no se ha abierto o tiene cero parroquias |
| `if parishes.featureCount() >= max_records:` | la respuesta puede haber quedado cortada por el tope del servicio |
| `for layer in [parishes, buildings]:` | una sola comprobación del sistema de referencia de coordenadas para las dos capas |
| `f["sum"] or 0` | si la parroquia no tiene totales (vacío), tomar 0 |
| `int(...)` | la suma de la herramienta es decimal; para imprimirla y compararla la hacemos entera |
| `small = [...]` | las parroquias con menos de cinco edificios residenciales |

## Lo ejecutamos

Guardamos el script de parroquias (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
parishes: 24, EPSG:25830
dwellings: all 8196, in parishes 8194, outside every parish 2 (2 buildings)
parishes with fewer than 5 residential buildings (numbers not published): 0
saved: parishes.gpkg, layer parishes
added to the project: parishes, 24 features, EPSG:25830
```

Las mismas cifras que en la consola. Guardamos el proyecto (**Project → Save**). En la segunda ejecución, la última línea será `the project already has the layer parishes: nothing to add`.

Para ejecutarlo hace falta internet: el script toma las parroquias del servicio cada vez.

## Comprobamos el resultado por una segunda vía

**Qué ha quedado en el archivo:**

```python
saved = QgsProject.instance().mapLayersByName("parishes")[0]
```

```python
saved.featureCount(), saved.fields().names(), saved.crs().authid()
```

```
(24, ['fid', 'code', 'topo_ofi', 'count', 'sum'], 'EPSG:25830')
```

**La suma de viviendas, con las herramientas de QGIS.** El método de la capa `aggregate` calcula el valor resumen de un campo por su cuenta, sin nuestro bucle:

```python
saved.aggregate(Qgis.Aggregate.Sum, "sum")
```

```
(8194.0, True)
```

8194, como en el script.

**Una parroquia, sin unión.** Tomamos La Pola y contamos sus edificios y sus viviendas por un camino completamente distinto: directamente por la geometría, preguntando a cada edificio si se corta con el contorno de la parroquia. El contorno de La Pola lo sacamos con una petición con expresión:

```python
pola = next(saved.getFeatures(QgsFeatureRequest().setFilterExpression("\"topo_ofi\" = 'POLA, LA'"))).geometry()
```

`QgsFeatureRequest` es Qgs (QGIS) + Feature + Request, una petición de objetos; `setFilterExpression` deja los objetos para los que la expresión es cierta. Ahora, el número de edificios y la suma de viviendas:

```python
len([f for f in buildings.getFeatures() if pola.intersects(f.geometry())]), sum(f["numberOfDwellings"] for f in buildings.getFeatures() if pola.intersects(f.geometry()))
```

```
(966, 4550)
```

966 edificios y 4550 viviendas, como en la capa de parroquias. La regla aquí no es del todo la misma que en el script: `intersects` cuenta también un edificio que entra en La Pola solo por un borde, y `METHOD: 2` daría ese edificio a la parroquia vecina, si está allí en su mayor parte. En Lena los dos recuentos coinciden exactamente. Con otros datos pueden diferir en los edificios que cruzan el contorno de una parroquia, y entonces son esos los que hay que mirar.

**Con el ratón.** Clic derecho en la capa `parishes` y **Open Attribute Table**: en el título de la ventana, 24 objetos; un clic en el encabezado de la columna `sum` ordena las parroquias por número de viviendas.

Los totales se ven también en el mapa. Coloreamos la capa de parroquias por el campo `sum` y ponemos a cada parroquia una etiqueta con su número de viviendas. Paso a paso:

1. Doble clic en la capa `parishes` del panel **Layers**. Se abre la ventana **Layer Properties**.
2. A la izquierda elegimos la pestaña **Symbology**. En la lista de arriba, en lugar de **Single Symbol**, elegimos **Graduated**: el color de cada parroquia dependerá del número del campo.
3. En **Value** elegimos `sum` y pulsamos **Classify**. QGIS reparte los números en clases y da a cada clase su color.
4. Pulsamos **Apply**. El mapa cambia de color, y la ventana sigue abierta.
5. A la izquierda elegimos la pestaña **Labels**. En la lista de arriba, en lugar de **No Labels**, elegimos **Single Labels**, y en **Value**, `sum`.
6. Pulsamos **OK**. La ventana se cierra, y cada parroquia lleva su número de viviendas.

```{figure} ../images/ch05-09-parishes.png
:alt: La capa de parroquias de Lena en el proyecto de QGIS; el color y la etiqueta de cada parroquia son su número de viviendas (campo `sum`); alrededor, la zona de 1 km y las líneas de los tres mapas. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); límites municipales: Instituto Geográfico Nacional (IGN); Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors
:width: 80%

La capa de parroquias de Lena en el proyecto de QGIS; el color y la etiqueta de cada parroquia son su número de viviendas (campo `sum`); alrededor, la zona de 1 km y las líneas de los tres mapas. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003); límites municipales: Instituto Geográfico Nacional (IGN); Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors.
```

## Anotamos la consulta en el registro de datos

Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/DATA.md`. En la tabla «Downloads», después de la fila D1, añadimos una segunda fila de la misma fuente, D1: las parroquias. Una fuente puede tener varias descargas, una fila por cada una. En lugar de `<date>`, el día de la consulta:

```markdown
| D1 | IDEAS map service (REST) `UnidadesAdministrativas`, layer 3 `Parroquias`, the parishes of the municipality; saved as `output/parishes.gpkg` in the workspace | the state of the service on the day of download | <date> | 24 parishes, EPSG:25830; a statistical map, not an official boundary (description of the layer); the file is not kept in this folder |
```

Arriba del archivo actualizamos la línea de la versión: `Version 0.7` y la fecha. Anotamos el cambio en el historial. En el terminal de VS Code:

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
git commit -m "Data register: parishes of the municipality"
```

```bash
git push
```

## Dato curioso

Las parroquias en Asturias no son solo circunscripciones eclesiásticas. En la descripción de la capa se dice que muestra las «entidades colectivas de población», y en Asturias esas son precisamente las parroquias. El mapa lo lleva el servicio de estadística regional, SADEI, y lo revisa una vez al año, junto con su estadística [1]. Por eso también nosotros tomamos las parroquias del servicio en cada ejecución, en lugar de guardar una copia antigua.

## Secretos del programador

**El texto de una condición, letra por letra.** Para el servicio, `'Lena'` y `'LENA'` son palabras distintas. Una respuesta de «cero objetos» sin error significa casi siempre que la condición no está escrita como están escritos los datos. Primero miramos cómo están escritos los valores, y después escribimos la condición.

**La respuesta del servicio, leída con los ojos al menos una vez.** Abrir la dirección de la consulta en el navegador es medio minuto. Se ve enseguida qué campos han llegado, de qué forma y si ha llegado algo.

**El número del servicio, frente al número de la capa.** `returnCountOnly` devuelve cuántos objetos conoce el servicio. Si la capa tiene menos, la respuesta está cortada.

**El resto, en una fila aparte.** Cuando las partes no suman el todo, no forzamos las cifras: le damos nombre al resto y lo explicamos. La suma «partes + resto = todo» es la comprobación.

## Términos nuevos

| Término | Qué significa |
|---|---|
| REST | un tipo de servicio web: la pregunta es una dirección con parámetros, y la respuesta, un texto |
| JSON | un formato de datos en texto, hecho de diccionarios `{}` y listas `[]` |
| GeoJSON | JSON para datos geográficos: objetos con `geometry` y `properties` |
| parámetro de la consulta | la parte de la dirección después de `?`: `nombre=valor`, separados por `&` |
| `urlencode` | función de Python: convierte un diccionario en una cadena de parámetros de dirección |
| `returnCountOnly` | parámetro del servicio: devolver solo el número de objetos |
| campo clave | el campo por el que se casan las filas de dos tablas |
| `native:joinattributesbylocation` | herramienta de Processing: unir campos por localización |
| `native:statisticsbycategories` | herramienta de Processing: valores resumen por grupos |
| `native:joinattributestable` | herramienta de Processing: unir campos por un campo clave |
| `lambda` | una pequeña función sin nombre, escrita en el mismo sitio |
| `sorted(..., key=..., reverse=True)` | ordenar según el valor de `key`, de mayor a menor |

## Si algo falla

**La capa se ha abierto, pero `featureCount()` responde `0`.** La condición `where` no ha coincidido con ninguna parroquia. Lo más frecuente es que el nombre no esté en mayúsculas: `'Lena'` en lugar de `'LENA'`. Miramos cómo escribe el servicio los nombres (pieza 2) y corregimos la condición.

**`ValueError: no parishes for concejo = 'Lena': check the name, in capital letters`**: lo mismo en el script de parroquias; en `municipality_name`, el nombre no está como lo escribe el servicio.

**`isValid()` responde `False`.** No hay internet, el servicio no está disponible o hay una errata en la dirección. Abrimos la dirección en el navegador: si el navegador tampoco recibe respuesta, el problema no está en el código.

**`ValueError: the project has no layer residential_buildings: run the buildings script first`**: primero el script de edificios, y después guardar el proyecto.

## Sus datos

En Asturias, el script de parroquias funciona para cualquier municipio: cambia una línea, `municipality_name`, en mayúsculas, tal como figura el nombre en el campo `concejo`. Merece la pena mirar tres cosas.

**Cuántos edificios quedan fuera de toda parroquia.** Son los edificios que no se cortan con ninguna parroquia; lo normal es que estén enteros fuera del límite del municipio. Un edificio que solo cruza el límite sí recibe parroquia. Por eso puede haber menos edificios fuera de toda parroquia que edificios que no están dentro del límite: en Lena son 2 de 4. Si son muchos, conviene abrirlos en la ortofoto.

**Las parroquias con menos de cinco edificios residenciales.** El script da su número. En los resultados abiertos, las cifras de esas parroquias no se muestran.

**Qué son las partes de su municipio.** Las parroquias como unidades estadísticas no existen en toda España. El INE llama a estas partes del municipio «entidades colectivas de población» y dice que solo existen en algunas regiones: son parroquias, hermandades, concejos, diputaciones y otras [7]. En otras regiones, las partes serán distritos o secciones censales, con su propia fuente, sus propios campos y su propio campo clave. Entonces cambian la dirección del servicio, los parámetros de la consulta y el nombre del campo clave, pero los tres pasos siguen siendo los mismos: dar a cada edificio su parte, sumar por partes y unir los totales por el campo clave.

## Tres preguntas para pensar

1. ¿Por qué en la unión por localización elegimos `METHOD: 2` y no `0`?

:::{dropdown} Respuesta
Con `0`, un edificio que corta dos parroquias se convierte en dos objetos, uno por parroquia, y sus viviendas caen en las dos. La suma por parroquias saldría mayor que la suma por edificios. `2` da a cada edificio exactamente una parroquia, aquella donde el edificio está en su mayor parte.
:::

2. La suma de viviendas por parroquias es 8194, y por edificios, 8196. ¿Por qué damos por superada la comprobación de las «Sumas»?

:::{dropdown} Respuesta
Porque la diferencia son las viviendas de dos edificios conocidos, que están fuera del límite del municipio, donde no hay parroquias. No forzamos las sumas: mostramos el resto en una fila aparte, «fuera de toda parroquia». La comprobación exige que por parroquias más fuera de toda parroquia dé exactamente lo mismo que por edificios, y se cumple: en total salen exactamente 8196.
:::

3. ¿Para qué cotejar el número de parroquias que han llegado con la respuesta de `returnCountOnly`, si las parroquias son solo 24 y el tope del servicio es 2000?

:::{dropdown} Respuesta
Hoy la respuesta está completa sin duda. Pero el mismo código trabajará con otros municipios y, quizá, con otras capas y otros servicios en los que los objetos superen el tope. El servicio corta la respuesta en silencio, sin error, así que siempre que los datos llegan de un servicio conviene cotejar lo que ha llegado con lo que el servicio conoce.
:::

## Tres ejercicios

1. ¿En qué parroquia de Lena hay, de media, más viviendas por edificio residencial?

:::{dropdown} Respuesta
```python
max(saved.getFeatures(), key=lambda f: f["sum"] / f["count"])["topo_ofi"]
```

```
'POLA, LA'
```

`max` con `key` busca el objeto con el mayor valor de `key`: aquí, las viviendas divididas entre los edificios residenciales. La Pola es la capital del municipio, y allí hay edificios de pisos.
:::

2. ¿Cuántos edificios residenciales de Lena tienen 10 viviendas o más?

:::{dropdown} Respuesta
```python
sum(1 for f in buildings.getFeatures() if f["numberOfDwellings"] >= 10)
```

```
172
```

Cada edificio que cumple la condición aporta un uno, y `sum` suma los unos.
:::

3. Compare la superficie de Lena calculada como suma de las superficies de las parroquias y a partir de la capa del límite, en kilómetros cuadrados y con un decimal.

:::{dropdown} Respuesta
```python
round(sum(f.geometry().area() for f in saved.getFeatures()) / 1_000_000, 1)
```

```
318.4
```

```python
round(next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry().area() / 1_000_000, 1)
```

```
318.4
```

Es la misma: el mapa de parroquias está ajustado al mismo límite del municipio.
:::

## Notas y fuentes

1. Gobierno del Principado de Asturias, SITPA-IDEAS, servicio «UnidadesAdministrativas»: capa «Parroquias», descripción de la capa (mapa estadístico, no un límite oficial; se revisa cada año; elaborado por SADEI; Copyright Text: CC-BY 4.0, Administración del Principado de Asturias). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/3> ; <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/layers> (consultado el 19.12.2026).
2. Python 3, módulo `urllib.parse`, función `urlencode`. <https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlencode> (consultado el 19.12.2026).
3. QGIS User Guide 4.4, Processing algorithms, Vector general: Join attributes by location; Join attributes by field value. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeneral.html> (consultado el 19.12.2026).
4. QGIS User Guide 4.4, Processing algorithms, Vector analysis: Statistics by categories. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectoranalysis.html> (consultado el 19.12.2026).
5. Esri, ArcGIS REST API, «Query (Map Service/Layer)»: parámetros `where`, `outFields`, `outSR`, `f`, `returnCountOnly`. <https://developers.arcgis.com/rest/services-reference/enterprise/query-map-service-layer/> (consultado el 19.12.2026).
6. Las respuestas del código las obtuvimos el 19.12.2026 en QGIS 4.4.0 (macOS) con la capa de edificios residenciales (catastro, edición del 21.08.2026) y la respuesta del servicio de IDEAS de ese mismo día. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
7. Instituto Nacional de Estadística (INE), «Nomenclátor. Población por unidad poblacional. Metodología»: la entidad colectiva de población, unidad intermedia entre la entidad singular y el municipio, existe en algunas regiones. <https://ine.es/nomenclator/metodologia.htm> (consultado el 27.12.2026).
