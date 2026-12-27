---
title: "Los edificios residenciales del catastro"
---

## Dónde lo dejamos

Tenemos el límite de Lena, dos zonas a su alrededor y tres mapas de líneas en la zona de 1 km: BTN, OpenStreetMap e IDEAS. Los mapas están comparados entre sí, también por clases de tensión. Pero la pregunta de la herramienta es esta: qué edificios residenciales están cerca de las líneas. Las líneas ya las tenemos, y edificios, todavía ni uno.

La regla con la que la herramienta reconoce un edificio residencial está escrita en el pliego de condiciones desde hace tiempo. Los edificios los tomamos del catastro, y consideramos residencial el edificio que tiene `1_residential` en el campo `currentUse` (uso principal). Los edificios con el campo vacío no los tomamos. No contamos edificios, sino viviendas, es decir, pisos y casas: su número lo anota el catastro en cada edificio. Entonces también acordamos que la regla tiene un coste. También hay viviendas en edificios con otro uso principal, por ejemplo un piso encima de una tienda. Nuestra regla no verá esas viviendas, y cuántas son solo lo sabremos con los propios datos. Hoy nos llegan los datos del catastro, y lo vamos a contar.

Los archivos y las capas de la lección. Cuatro nombres son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `boundary` | **capa del límite** | el límite de Lena, del archivo de límites `output/boundary.gpkg` |
| `data/A.ES.SDGC.BU.33033.zip` | **archivo del catastro** | nuevo: el archivo ZIP descargado con los edificios de Lena, tal como lo distribuye el catastro |
| `scripts/05_08_buildings.py` | **script de edificios** | script nuevo: toma los edificios del archivo del catastro, deja los residenciales y los guarda |
| `output/buildings.gpkg` | **archivo de edificios** | archivo de resultados nuevo |
| capa `residential_buildings` | **capa de edificios residenciales** | capa nueva: los edificios residenciales de Lena con su número de viviendas |

En la carpeta de la herramienta `linereach` cambian hoy dos documentos: el registro de datos `docs/DATA.md` y los supuestos `docs/ASSUMPTIONS.md`.

## Preparación: la capa del límite y un sitio para el archivo del catastro

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

El orden de los nombres puede ser otro. Hoy nos hace falta `boundary`.

**Si `boundary` no está en la lista**, abrimos en el editor el script de zonas `scripts/04_04_zones.py`, pulsamos **Run Script** y guardamos el proyecto.

El archivo del catastro irá a la carpeta `data` de la carpeta de trabajo, al mismo sitio donde están el archivo BTN y el archivo de OpenStreetMap.

## Qué queremos saber

Cuántos edificios residenciales y cuántas viviendas hay en Lena según nuestra regla, cuántas viviendas pierde la regla y si todos los edificios del catastro de Lena están dentro de nuestro límite.

La idea de la lección, en tres pasos:

```
cadastre archive (ZIP)          layer of buildings              residential buildings

3 GML files, as published  ->   5155 buildings, every use  ->   currentUse = '1_residential'
                                currentUse, dwellings            dwellings kept
           open inside the ZIP            count by use, check the rule
```

1. **Abrir.** El archivo del catastro es un ZIP con varios archivos. Nos hace falta uno de ellos, y se puede abrir directamente dentro del ZIP.
2. **Contar.** Cuántos edificios hay de cada uso y cuántas viviendas tienen. Con eso se ve enseguida qué toma nuestra regla y qué pierde.
3. **Cotejar con el límite.** Los edificios llegan del catastro, y el límite, de otra fuente. Veremos dónde no coinciden.

El código nuevo pertenece a la capa de QGIS: trabaja con una capa, sus campos y su geometría. El núcleo hoy no cambia.

La comprobación de la lección: el número de edificios residenciales de la capa guardada y su número de viviendas coinciden con lo contado sobre todos los edificios, y los edificios, sumados por todos los usos, dan el número de edificios de todo el archivo.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Edificios de Lena: contorno, uso, número de viviendas | Dirección General del Catastro, conjunto INSPIRE Buildings | edición del 21.08.2026 | EPSG:25830 | servicio de descarga del catastro; lo descargamos más abajo |
| Límite de Lena | capa del límite del archivo de límites | nuestro archivo | EPSG:25830 | ya está en el proyecto de QGIS |

Las condiciones del catastro están en el registro de datos. Para nosotros importan tres: los resultados se pueden mostrar, los archivos originales no se pueden distribuir de ninguna forma, y nuestro resultado no se puede llamar «información catastral» [2]. La licencia por sí misma no exige atribución, pero en el canal ATOM cada conjunto lleva una condición: mencionar a la Dirección General del Catastro como autora y titular de la información [10]. Por eso citamos la fuente de forma que se vea que es un resultado nuestro hecho con datos del catastro:

```
Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21
```

### Descargamos el archivo del catastro

El catastro distribuye los edificios según el estándar INSPIRE a través de un servicio de descarga. Cada archivo es un municipio, y las listas de archivos están reunidas por gerencias territoriales del catastro [1]. Una lista es un canal ATOM, un archivo XML corriente: en él, cada municipio tiene un nombre, una fecha y la dirección de su archivo ZIP.

El canal de la gerencia 33 (Oviedo), a la que pertenece Lena, está en la dirección:

<https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml>

El número `33` de la dirección es el de la gerencia; en la de Oviedo coincide con el de la provincia. Abrimos esta dirección en el navegador. El navegador mostrará un texto con etiquetas entre los signos `<` y `>`: así es el XML. Buscamos en él Lena (**Cmd+F** en macOS, **Ctrl+F** en Windows y Linux) por el código `33033`. En Lena, el código del canal del catastro coincide con el código del INE con el que buscamos su límite. No siempre es así: Oviedo (código del INE 33044) figura en el canal como `33900-OVIEDO` [10].

Lena tiene en el canal tres líneas que nos hacen falta:

| Etiqueta | Qué contiene | En Lena |
|---|---|---|
| `<title>` | el código y el nombre del municipio | `33033-LENA buildings` |
| `<link ... href="...">` | la dirección del archivo ZIP | `https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/33/33033-LENA/A.ES.SDGC.BU.33033.zip` |
| `<updated>` | la fecha de edición de los datos | `2026-08-21T00:00:00Z` |

La fecha de `<updated>` es la versión de los datos que anotaremos en el registro: el 21 de agosto de 2026. Copiamos la dirección del archivo ZIP de `href`, sin las comillas, la pegamos en la barra de direcciones del navegador y pulsamos **Enter**. Se descargará el archivo `A.ES.SDGC.BU.33033.zip`.

**El ZIP no se descomprime.** Lo ponemos tal cual en la carpeta `data` de la carpeta de trabajo. A este archivo lo llamamos **archivo del catastro** hasta el final del libro.

**macOS, Safari:** Safari puede descomprimir el ZIP por su cuenta nada más descargarlo, si en **Safari → Settings → General** está activado **Open "safe" files after downloading**. Entonces en la carpeta de descargas habrá una carpeta en lugar del ZIP. Desmarcamos esa casilla y volvemos a descargar el archivo. En Chrome y en Firefox, el ZIP sigue siendo un ZIP.

Comprobamos desde la consola que el archivo del catastro está en su sitio:

```python
cadastre_file = Path(QgsProject.instance().homePath()) / "data" / "A.ES.SDGC.BU.33033.zip"
```

```python
cadastre_file.exists()
```

```
True
```

Y su tamaño en bytes:

```python
cadastre_file.stat().st_size
```

```
1746160
```

`stat()` pide al sistema los datos del archivo, y `st_size`, el tamaño que figura en ellos. Unos 1,7 MB.

## Pieza 1. Qué hay en el archivo del catastro

Normalmente, un ZIP primero se descomprime y después se abren los archivos. Pero QGIS lee los archivos con la biblioteca GDAL, y esta sabe mirar dentro de un ZIP sin descomprimirlo. Para eso, delante de la ruta del ZIP se pone el prefijo `/vsizip/` [3]:

```
/vsizip/ + path to the ZIP + / + file inside the ZIP
```

`vsi` es virtual system interface, el «sistema de archivos virtual» de GDAL, y `zip`, el tipo de archivo comprimido. Para GDAL, el ZIP se convierte en una carpeta, y los archivos que contiene, en archivos normales.

¿Para qué nos sirve? El archivo del catastro se queda exactamente como lo distribuyó el catastro. No tenemos una segunda copia descomprimida de la que, al cabo de un mes, ya no se sabe de dónde salió ni si se ha tocado. Y con el registro, cualquiera puede descargar el mismo ZIP del catastro y abrirlo con la misma ruta.

Preguntamos al proveedor `ogr` qué capas hay en el archivo del catastro. Es la misma pregunta que para cualquier archivo con varias capas, solo que la ruta empieza por `/vsizip/`:

```python
sublayers = QgsProviderRegistry.instance().providerMetadata("ogr").querySublayers(f"/vsizip/{cadastre_file}")
```

| Parte | Qué es |
|---|---|
| `QgsProviderRegistry.instance()` | la lista de todos los proveedores de QGIS |
| `.providerMetadata("ogr")` | de ella, los datos del proveedor `ogr`, que lee los archivos con datos vectoriales |
| `.querySublayers(...)` | la pregunta al proveedor: ¿qué capas hay en esta ruta? |
| `f"/vsizip/{cadastre_file}"` | una f-string: el prefijo `/vsizip/` y, detrás, la ruta del archivo del catastro |

Imprimimos los nombres:

```python
for sublayer in sublayers:
    print(sublayer.name())
```

```
A.ES.SDGC.BU.33033.building.gml
A.ES.SDGC.BU.33033.buildingpart.gml
A.ES.SDGC.BU.33033.otherconstruction.gml
```

Tres archivos GML. GML es XML para datos geográficos: cada objeto está escrito como texto, con su contorno y sus campos. Los nombres están construidos igual:

| Parte | Qué significa |
|---|---|
| `A` | el tipo de archivo del servicio de descarga |
| `ES.SDGC` | España (ES) y el catastro: SDGC es Spanish Directorate General for Cadastre, el nombre en inglés de la Dirección General del Catastro en la descripción de sus conjuntos INSPIRE [11] |
| `BU` | Buildings, el tema INSPIRE «edificios» |
| `33033` | el código del municipio |
| `building` / `buildingpart` / `otherconstruction` | qué contiene el archivo |

`building` son los propios edificios, un registro por edificio, con el uso y el número de viviendas. `buildingpart` son las partes de los edificios: un edificio puede tener partes con distinto número de plantas, y cada una está anotada aparte. `otherconstruction` son construcciones que no son edificios, por ejemplo piscinas descubiertas. Nos hace falta el primer archivo, `building`.

En el ZIP hay además un cuarto archivo, `A.ES.SDGC.BU.MD.33033.xml`, con la descripción del conjunto (MD, metadata). No contiene capas, por eso no aparece en la lista.

**En pocas palabras:** `/vsizip/` abre un archivo dentro de un ZIP sin descomprimirlo; los edificios están en el archivo `building`.

## Pieza 2. La capa de edificios

Abrimos como capa el archivo `building`, el que está dentro del archivo del catastro. La ruta es la misma, con `/vsizip/`, solo que detrás del ZIP añadimos el nombre del archivo que hay dentro:

```python
buildings = QgsVectorLayer(f"/vsizip/{cadastre_file}/A.ES.SDGC.BU.33033.building.gml", "buildings", "ogr")
```

`QgsVectorLayer` es Qgs (QGIS) + Vector + Layer, una capa vectorial. Tres argumentos: dónde están los datos, cómo llamamos a la capa y con qué proveedor se lee.

Las tres primeras preguntas a una capa nueva son si se ha abierto, cuántos objetos tiene y en qué sistema de referencia de coordenadas está:

```python
buildings.isValid(), buildings.featureCount(), buildings.crs().authid()
```

```
(True, 5155, 'EPSG:25830')
```

5155 edificios de todo tipo, y el sistema de referencia de coordenadas es el mismo que el de nuestro límite: EPSG:25830, ETRS89 / UTM huso 30, en metros.

Los campos de la capa:

```python
buildings.fields().names()
```

```
['gml_id', 'lowerCorner', 'upperCorner', 'beginLifespanVersion', 'conditionOfConstruction', 'beginning', 'end', 'endLifespanVersion', 'informationSystem', 'reference', 'localId', 'namespace', 'horizontalGeometryEstimatedAccuracy', 'horizontalGeometryEstimatedAccuracy_uom', 'horizontalGeometryReference', 'referenceGeometry', 'currentUse', 'numberOfBuildingUnits', 'numberOfDwellings', 'numberOfFloorsAboveGround', 'documentLink', 'format', 'sourceStatus', 'officialAreaReference', 'value', 'value_uom']
```

Hay 26 campos, y casi ninguno nos hace falta. La herramienta necesita tres:

| Campo | Qué contiene |
|---|---|
| `localId` | la referencia catastral del edificio; con ella se puede encontrar el edificio |
| `currentUse` | el uso principal del edificio |
| `numberOfDwellings` | el número de viviendas del edificio |

Otro campo nos servirá para entender lo que vemos: `conditionOfConstruction`, el estado de la construcción.

Miramos tres de estos campos en el primer edificio de la capa. La referencia catastral no la imprimimos: con ella se encuentra un edificio concreto, y los datos de edificios concretos no los mostramos en el libro. `getFeatures()` entrega los edificios de uno en uno, y `next` toma el primero:

```python
first = next(buildings.getFeatures())
```

```python
first["currentUse"], first["numberOfDwellings"], first["conditionOfConstruction"]
```

```
('1_residential', 2, 'functional')
```

Un edificio residencial con dos viviendas, en condiciones de uso (`functional`). El número de viviendas ha llegado como número, no como texto: se puede contar con él enseguida.

**En pocas palabras:** 5155 edificios en EPSG:25830; nos hacen falta los campos `localId`, `currentUse` y `numberOfDwellings`.

## Pieza 3. Cuántos edificios hay de cada uso

Antes de seleccionar los edificios residenciales, miramos el campo `currentUse` entero. Seleccionar a ciegas es peligroso: si el valor estuviera escrito, por ejemplo, como `residential` sin la cifra, la regla no encontraría ni un solo edificio, y no habría ningún error.

Contamos con un diccionario: la clave es el valor del campo, y el valor del diccionario, el número de edificios. Primero, un diccionario vacío:

```python
buildings_by_use = {}
```

Después recorremos todos los edificios. Es una sola celda de tres líneas; después de la última línea pulsamos **Enter** otra vez, en una línea vacía:

```python
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    buildings_by_use[use] = buildings_by_use.get(use, 0) + 1
```

| Línea | Qué hace |
|---|---|
| `for feature in buildings.getFeatures():` | tomamos los edificios de uno en uno |
| `use = feature["currentUse"]` | el valor del campo en este edificio |
| `buildings_by_use.get(use, 0)` | cuántos de estos llevamos contados; si ninguno, el diccionario responde `0` |
| `... + 1` | sumamos este edificio y lo guardamos de nuevo con la misma clave |

```python
buildings_by_use
```

```
{'1_residential': 4183, '3_industrial': 485, '4_3_publicServices': 110, None: 256, '4_2_retail': 61, '2_agriculture': 56, '4_1_office': 4}
```

Seis valores del campo, justo los seis que describe el catastro [4]:

| Valor | Qué significa | Edificios en Lena |
|---|---|---|
| `1_residential` | residencial | 4183 |
| `2_agriculture` | agrario | 56 |
| `3_industrial` | industrial | 485 |
| `4_1_office` | oficinas | 4 |
| `4_2_retail` | comercial | 61 |
| `4_3_publicServices` | servicios públicos | 110 |
| `None` | campo sin rellenar | 256 |

`None` no es un séptimo valor, sino el campo vacío: 256 edificios no tienen el uso anotado. El valor `1_residential` está escrito exactamente como figura en nuestra regla.

¿Han entrado todos los edificios en alguna fila?

```python
sum(buildings_by_use.values())
```

```
5155
```

Sí: 5155, los mismos que hay en la capa.

**En pocas palabras:** hay 4183 edificios residenciales de 5155; 256 edificios no tienen el uso anotado.

## Pieza 4. Las viviendas y el coste de la regla

Ahora lo mismo, pero en lugar de un uno sumamos el número de viviendas del edificio. Un diccionario vacío:

```python
dwellings_by_use = {}
```

El recorrido por los edificios, una sola celda:

```python
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    dwellings_by_use[use] = dwellings_by_use.get(use, 0) + feature["numberOfDwellings"]
```

La diferencia con el bucle anterior está solo al final de la tercera línea: `+ feature["numberOfDwellings"]` en lugar de `+ 1`.

```python
dwellings_by_use
```

```
{'1_residential': 8196, '3_industrial': 0, '4_3_publicServices': 0, None: 4, '4_2_retail': 15, '2_agriculture': 4, '4_1_office': 0}
```

En los edificios residenciales hay 8196 viviendas. Pero también hay viviendas en otras filas: 15 en edificios comerciales, 4 en agrarios y 4 en edificios sin el uso anotado. Son justo las que nuestra regla no ve.

Cuántas viviendas hay en total en el archivo:

```python
all_dwellings = sum(dwellings_by_use.values())
```

```python
all_dwellings
```

```
8219
```

Cuántas pierde la regla:

```python
all_dwellings - dwellings_by_use["1_residential"]
```

```
23
```

Y qué parte es, en porcentaje:

```python
round((all_dwellings - dwellings_by_use["1_residential"]) / all_dwellings * 100, 2)
```

```
0.28
```

¿En cuántos edificios están esas 23 viviendas? Una condición de dos partes: el uso no es residencial y hay más de cero viviendas. `!=` significa «distinto de», y `and`, «las dos cosas»:

```python
len([f for f in buildings.getFeatures() if f["currentUse"] != "1_residential" and f["numberOfDwellings"] > 0])
```

```
12
```

Este es el coste de nuestra regla en Lena: 23 viviendas en 12 edificios, el 0,28 % de todas las viviendas. Es menos de tres viviendas por cada mil. La regla es sencilla, fácil de comprobar y de explicar, y cuesta poco. Nos la quedamos. Pero si en otro territorio la proporción resulta grande, habrá que revisar la regla, así que el script la imprimirá en cada ejecución.

Quedan otras dos preguntas sobre el número de viviendas.

**Edificios residenciales sin viviendas.** ¿Puede un edificio residencial tener cero viviendas?

```python
len([f for f in buildings.getFeatures() if f["currentUse"] == "1_residential" and f["numberOfDwellings"] == 0])
```

```
137
```

137 edificios. Por qué los anotó así el catastro no se ve en los datos, y no vamos a adivinarlo. Qué hacer con ellos lo decidimos de antemano, antes de la descarga, en el plan del LineReach study: un edificio así se queda en la capa de edificios residenciales, aporta cero viviendas, y el número de esos edificios se da en el informe [5]. Un edificio sin viviendas no influye en el número de viviendas junto a las líneas, pero quitarlo en silencio sería esconder información sobre los datos.

**El campo de viviendas vacío.** ¿Hay edificios en los que el número de viviendas no esté anotado en absoluto, es decir, `None`?

```python
len([f for f in buildings.getFeatures() if f["numberOfDwellings"] is None])
```

```
0
```

Ni uno. Había que comprobarlo: si entre los números hubiera aparecido un `None`, el bucle de arriba se habría detenido con un error en la suma. Las palabras `is None` preguntan si el campo está vacío.

**En pocas palabras:** según la regla, 4183 edificios residenciales y 8196 viviendas; la regla pierde 23 viviendas de 8219 (0,28 %); los 137 edificios residenciales sin viviendas se quedan en la capa.

## Pieza 5. Los edificios y el límite

Los edificios y el límite vienen de fuentes distintas. Los edificios, del catastro, y el archivo del catastro ya está reunido por municipio. El límite es la capa Concejos del servicio de IDEAS, y su geometría la mantiene el Instituto Geográfico Nacional. ¿Coincidirán?

Primero, sobre la precisión del límite. En la descripción de la capa Concejos se dice que la geometría de las líneas límite tiene, en el mejor de los casos, la precisión de la escala 1:25 000, salvo en las líneas que se han replanteado sobre el terreno. Se dice también que algunas líneas o algunos de sus tramos pueden ser «provisionales», es decir, sin valor jurídico, porque las partes no se han puesto de acuerdo [7]. En un mapa a escala 1:25 000, un milímetro son 25 metros sobre el terreno.

Tomamos la geometría del límite. En la capa del límite hay un solo objeto:

```python
boundary_geometry = next(QgsProject.instance().mapLayersByName("boundary")[0].getFeatures()).geometry()
```

La lista de edificios residenciales:

```python
residential = [f for f in buildings.getFeatures() if f["currentUse"] == "1_residential"]
```

```python
len(residential)
```

```
4183
```

¿Cuáles no están enteros dentro del límite? `contains` pregunta a la geometría del límite si contiene el edificio por completo; `not` invierte la respuesta:

```python
not_inside = [f for f in residential if not boundary_geometry.contains(f.geometry())]
```

```python
len(not_inside)
```

```
4
```

Cuatro edificios de 4183. Los miramos uno a uno: cuántas viviendas tiene, si toca el límite (`intersects`) y a qué distancia de él está (`distance`, en metros; un edificio que toca el límite está a distancia cero):

```python
for f in not_inside:
    print(f["numberOfDwellings"], boundary_geometry.intersects(f.geometry()), round(f.geometry().distance(boundary_geometry), 1))
```

```
1 False 148.1
1 False 8.4
2 True 0.0
1 True 0.0
```

| Edificio | Viviendas | Toca el límite | Distancia al límite, m |
|---|---|---|---|
| el primero | 1 | no | 148,1 |
| el segundo | 1 | no | 8,4 |
| el tercero | 2 | sí, lo cruza | 0 |
| el cuarto | 1 | sí, lo cruza | 0 |

Tres de los cuatro edificios cruzan la línea límite o están a unos metros por fuera. 8,4 metros son un tercio de milímetro en un mapa 1:25 000. Una discrepancia así la puede dar sin problema un límite con esa precisión. El primer edificio está a 148 metros por fuera del límite, unos seis milímetros en un mapa 1:25 000. Eso ya no se explica solo con la precisión del dibujo del límite. Por qué el catastro asigna este edificio a Lena no se ve en nuestros datos, y la causa no la sabemos.

Ahora, la decisión. Se podrían dejar solo los edificios que están estrictamente dentro de nuestro límite. Pero entonces estos cuatro edificios, con cinco viviendas, desaparecerían. Y no solo de Lena: el catastro distribuye cada municipio en un archivo aparte, y en el archivo del vecino no están. Al calcular toda Asturias, no entrarían en ninguna parte. Por eso los edificios los tomamos tal como los ha repartido el catastro entre los municipios: en el archivo de Lena, los edificios de Lena. Cada edificio entra exactamente en un municipio, ninguno se pierde y ninguno se cuenta dos veces. El límite sirve para tomar las líneas y para comprobar los edificios: cuántos edificios residenciales no están dentro de él lo imprimirá el script.

Es un supuesto. Lo anotaremos en el documento de supuestos con el siguiente número libre, A8: los números del A1 al A7 ya están ocupados.

**En pocas palabras:** 4 edificios residenciales con 5 viviendas no están dentro del límite de IDEAS; tres de ellos, justo al lado de la línea límite, y uno, a 148 m por fuera; los edificios los tomamos según el archivo del catastro y mostramos cuántos quedan fuera del límite.

## Pieza 6. Un objeto, de varias partes

Antes de guardar, un detalle más. Contamos los edificios por tipo de geometría, con el mismo diccionario. `QgsWkbTypes.displayString` convierte el tipo de geometría en una palabra:

```python
geometry_types = {}
```

```python
for feature in buildings.getFeatures():
    name = QgsWkbTypes.displayString(feature.geometry().wkbType())
    geometry_types[name] = geometry_types.get(name, 0) + 1
```

```python
geometry_types
```

```
{'Polygon': 4777, 'MultiPolygon': 378}
```

En 4777 edificios, el contorno es un solo polígono (Polygon). En 378, varios polígonos en un solo objeto (MultiPolygon): el edificio es uno, pero en el plano tiene varios contornos. Un edificio así no se puede dividir en partes, porque sus viviendas se contarían varias veces.

En un archivo GeoPackage, una capa tiene un solo tipo de geometría para todos sus objetos, y nosotros tenemos dos. Si en una capa de polígonos simples se escriben contornos multiparte, GDAL avisa de que el estándar GeoPackage no lo admite. Por eso, antes de guardar, hacemos multiparte todos los contornos: la herramienta `native:promotetomulti` convierte un Polygon en un MultiPolygon de una sola parte y no cambia nada en los que ya son multiparte [8]. El número de objetos y su forma siguen siendo los mismos.

**En pocas palabras:** 378 edificios son multiparte (MultiPolygon); antes de guardar, hacemos multiparte todos los contornos, sin dividir ningún edificio.

## Al archivo del script

Lo reunimos todo en el script de edificios. Qué tiene de nuevo respecto a la consola:

- **La selección según la regla, con una herramienta de Processing**, `native:extractbyexpression`. La expresión es la misma de nuestra regla: `"currentUse" = '1_residential'`.
- **La reproyección a EPSG:25830, siempre.** Los edificios de Lena ya están en EPSG:25830, y este paso no cambiará nada. Pero el catastro distribuye cada municipio en la proyección UTM de su huso [12], y entre los sistemas de referencia del conjunto no está solo EPSG:25830, sino también EPSG:25829: es el huso 29, el vecino del nuestro por el oeste [11]. El script tiene que funcionar para cualquier municipio, así que lleva por su cuenta los edificios al sistema de referencia de coordenadas del cálculo.
- **Solo los campos necesarios.** La herramienta `native:retainfields` deja los campos indicados y quita los demás [8]. De los 26 campos del catastro, en la capa de edificios residenciales quedarán tres. La capa pasa a ser nuestro resultado, y no una copia del archivo del catastro.
- **Las cifras de la lección se imprimen en cada ejecución:** los edificios residenciales y las viviendas, los edificios sin viviendas, las viviendas que pierde la regla y los edificios fuera del límite.
- **Las comprobaciones del resultado, en el propio script:** todos los edificios están contados, la selección y el recuento dan el mismo número de edificios y de viviendas, y el sistema de referencia de coordenadas es el que toca.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `05_08_buildings.py`. Es el **script de edificios**, y así lo llamaremos hasta el final del libro.

```python
# Residential buildings of the municipality from the cadastre, saved to output/buildings.gpkg.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer boundary in the project.
# Data: Dirección General del Catastro, INSPIRE Buildings, municipality 33033 (Lena), release of 21 August 2026.
# Result: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorLayer

# Take the data
municipality_code = "33033"              # Lena, the code in the name of the cadastre file
residential_rule = "\"currentUse\" = '1_residential'"   # our rule: the main use of the building is residential
kept_fields = ["localId", "currentUse", "numberOfDwellings"]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
cadastre_file = Path(project.homePath()) / "data" / f"A.ES.SDGC.BU.{municipality_code}.zip"
gml_name = f"A.ES.SDGC.BU.{municipality_code}.building.gml"
output_file = Path(project.homePath()) / "output" / "buildings.gpkg"
boundaries = project.mapLayersByName("boundary")

# Check the input
if not cadastre_file.exists():
    raise ValueError(f"no file {cadastre_file}: download the cadastre buildings and put the ZIP into the folder data")
if not boundaries:
    raise ValueError("the project has no layer boundary: run the zones script first")
boundary_layer = boundaries[0]
if boundary_layer.crs().authid() != target_crs:
    raise ValueError(f"boundary is in {boundary_layer.crs().authid()}, expected {target_crs}")
buildings = QgsVectorLayer(f"/vsizip/{cadastre_file}/{gml_name}", "buildings", "ogr")
if not buildings.isValid():
    raise ValueError(f"the layer {gml_name} did not open from {cadastre_file.name}")
for field in kept_fields:
    if field not in buildings.fields().names():
        raise ValueError(f"{gml_name}: no field {field}")
print(f"{gml_name}: {buildings.featureCount()} buildings, {buildings.crs().authid()}")

# Select
selected = processing.run("native:extractbyexpression", {
    "INPUT": buildings,
    "EXPRESSION": residential_rule,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_utm = processing.run("native:reprojectlayer", {
    "INPUT": selected,
    "TARGET_CRS": target_crs,
    "OUTPUT": "memory:",
})["OUTPUT"]
selected_multi = processing.run("native:promotetomulti", {
    "INPUT": selected_utm,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings = processing.run("native:retainfields", {
    "INPUT": selected_multi,
    "FIELDS": kept_fields,
    "OUTPUT": "memory:",
})["OUTPUT"]
residential_buildings.setName("residential_buildings")

# Calculate
buildings_by_use = {}                    # current use -> number of buildings
dwellings_by_use = {}                    # current use -> number of dwellings
for feature in buildings.getFeatures():
    use = feature["currentUse"]
    buildings_by_use[use] = buildings_by_use.get(use, 0) + 1
    dwellings_by_use[use] = dwellings_by_use.get(use, 0) + feature["numberOfDwellings"]
all_dwellings = sum(dwellings_by_use.values())
our_dwellings = dwellings_by_use["1_residential"]
without_dwellings = len([f for f in residential_buildings.getFeatures() if f["numberOfDwellings"] == 0])
boundary_geometry = next(boundary_layer.getFeatures()).geometry()
not_inside = [f for f in residential_buildings.getFeatures() if not boundary_geometry.contains(f.geometry())]

# Check the result
if sum(buildings_by_use.values()) != buildings.featureCount():
    raise ValueError("the buildings counted by use do not add up to all buildings")
if residential_buildings.featureCount() != buildings_by_use["1_residential"]:
    raise ValueError("the selection and the count by use disagree on residential buildings")
if sum(f["numberOfDwellings"] for f in residential_buildings.getFeatures()) != our_dwellings:
    raise ValueError("the dwellings of the selection and of the count by use disagree")
if residential_buildings.crs().authid() != target_crs:
    raise ValueError(f"residential_buildings is in {residential_buildings.crs().authid()}, expected {target_crs}")
print(f"residential_buildings: {residential_buildings.featureCount()} buildings, {our_dwellings} dwellings, {residential_buildings.crs().authid()}")
print(f"  residential buildings with 0 dwellings: {without_dwellings}")
print(f"  dwellings in buildings of other use, not counted: {all_dwellings - our_dwellings} of {all_dwellings} ({(all_dwellings - our_dwellings) / all_dwellings:.2%})")
print(f"  residential buildings not inside the boundary: {len(not_inside)}, with {sum(f['numberOfDwellings'] for f in not_inside)} dwellings")

# Save
processing.run("native:package", {
    "LAYERS": [residential_buildings],
    "OUTPUT": str(output_file),
    "OVERWRITE": False,
})
print(f"saved: {output_file.name}, layer {residential_buildings.name()}")

if project.mapLayersByName("residential_buildings"):
    print("the project already has the layer residential_buildings: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{output_file}|layername=residential_buildings", "residential_buildings", "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer residential_buildings did not open from {output_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: residential_buildings, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Lo nuevo del script, línea a línea:

| Línea | Qué hace |
|---|---|
| `municipality_code = "33033"` | el código del municipio se escribe una sola vez; con él se montan el nombre del ZIP y el nombre del archivo que contiene |
| `residential_rule = "\"currentUse\" = '1_residential'"` | nuestra regla como expresión de QGIS. El nombre del campo va entre comillas dobles, y el valor, entre simples. Las comillas exteriores de la cadena de Python también son dobles, así que las dobles de dentro se escriben como `\"`: la barra invertida le dice a Python que la cadena no termina ahí |
| `kept_fields = [...]` | los tres campos que quedarán en la capa; la misma lista se comprueba a la entrada |
| `f"/vsizip/{cadastre_file}/{gml_name}"` | el archivo `building` dentro del archivo del catastro, sin descomprimir |
| `for field in kept_fields: ... if field not in ...` | si al archivo le falta un campo necesario, el script se detiene y nombra el campo |
| `"native:extractbyexpression"` | selecciona los objetos para los que la expresión es cierta: los edificios residenciales |
| `"native:reprojectlayer"` | lleva la capa a EPSG:25830; para Lena no cambia nada, y los edificios de un municipio del huso 29 los pasa desde EPSG:25829 |
| `"native:promotetomulti"` | hace multiparte, MultiPolygon, cada contorno, sin dividir nada |
| `"native:retainfields"`, `"FIELDS": kept_fields` | deja en la capa solo tres campos |
| `dwellings_by_use[use] = ... + feature["numberOfDwellings"]` | en un solo bucle se cuentan los edificios y las viviendas de cada uso |
| `not_inside = [...]` | los edificios residenciales que el límite no contiene enteros |
| los cuatro `if ... != ...: raise ValueError` | los tres primeros: la selección y el recuento tienen que coincidir en el número de todos los edificios, de los edificios residenciales y de las viviendas; el cuarto comprueba el sistema de referencia de coordenadas del resultado |
| `"OVERWRITE": False` | si el archivo de edificios ya existe, la capa se sustituye dentro de él, y el archivo no se borra |

## Lo ejecutamos

Guardamos el script de edificios (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
A.ES.SDGC.BU.33033.building.gml: 5155 buildings, EPSG:25830
residential_buildings: 4183 buildings, 8196 dwellings, EPSG:25830
  residential buildings with 0 dwellings: 137
  dwellings in buildings of other use, not counted: 23 of 8219 (0.28%)
  residential buildings not inside the boundary: 4, with 5 dwellings
saved: buildings.gpkg, layer residential_buildings
added to the project: residential_buildings, 4183 features, EPSG:25830
```

Todas las cifras son las mismas que obtuvimos en la consola, pieza a pieza. En el proyecto ha aparecido la capa de edificios residenciales. Guardamos el proyecto (**Project → Save**).

Si ejecutamos el script por segunda vez, la última línea será distinta:

```
the project already has the layer residential_buildings: nothing to add
```

La capa del archivo de edificios se ha sobrescrito, y no se ha añadido por segunda vez al proyecto.

## Comprobamos el resultado por una segunda vía

**Qué ha quedado en el archivo.** Tomamos del proyecto la capa guardada y le preguntamos a ella misma:

```python
saved = QgsProject.instance().mapLayersByName("residential_buildings")[0]
```

```python
saved.featureCount(), saved.fields().names(), saved.crs().authid()
```

```
(4183, ['fid', 'localId', 'currentUse', 'numberOfDwellings'], 'EPSG:25830')
```

4183 edificios, nuestros tres campos y `fid`. `fid` es el número del objeto, y GeoPackage lo añade por su cuenta a cada capa.

El tipo de geometría de la capa:

```python
QgsWkbTypes.displayString(saved.wkbType())
```

```
'MultiPolygon'
```

**La suma de viviendas por otra vía.** En el script sumamos las viviendas con un bucle de Python. La capa tiene su propia forma de calcular un valor resumen de un campo, `aggregate`: lo calcula QGIS, sobre el propio archivo, sin nuestro bucle [9]:

```python
saved.aggregate(Qgis.Aggregate.Sum, "numberOfDwellings")
```

```
(8196.0, True)
```

| Parte | Qué es |
|---|---|
| `saved.aggregate(...)` | método de la capa: un valor resumen de un campo o de una expresión |
| `Qgis.Aggregate.Sum` | qué valor: la suma; también hay `Count`, `Min`, `Max`, `Mean` |
| `"numberOfDwellings"` | de qué campo |
| la respuesta `(8196.0, True)` | la propia suma y `True`: se ha podido calcular |

8196, como en el bucle. La suma ha llegado con punto, `8196.0`: `aggregate` responde con un número decimal, sea cual sea el campo.

**Con el ratón.** Clic derecho en la capa `residential_buildings` y **Open Attribute Table**: en el título de la ventana tiene que figurar 4183 objetos, y en la columna `currentUse`, solo `1_residential`.

## Anotamos la descarga en el registro de datos y el supuesto A8

Para el registro hace falta la suma de comprobación del archivo del catastro: con ella, quien descargue el archivo más adelante podrá comprobar que tiene exactamente el mismo. La calcula el módulo `hashlib`, que viene con Python:

```python
import hashlib
```

```python
hashlib.sha256(cadastre_file.read_bytes()).hexdigest()
```

```
'dbe62c85a8263a498dbbb9633997303392096f203767df4f2f5676b3fd4239ae'
```

`read_bytes()` lee todos los bytes del archivo, `hashlib.sha256(...)` calcula con ellos la suma por el método SHA-256, y `hexdigest()` la escribe con letras y cifras.

Abrimos en VS Code la carpeta de la herramienta `linereach`, el archivo `docs/DATA.md`. En la tabla «Downloads» sustituimos la fila D4; en lugar de `<date>` escribimos el día de la descarga:

```markdown
| D4 | Catastro INSPIRE download service, ATOM feed of territorial office 33 (Oviedo): file `A.ES.SDGC.BU.33033.zip`, layer `building` | release of 21 August 2026 | <date> | 5,155 buildings, of which 4,183 residential, EPSG:25830; SHA-256 `dbe62c85a8263a498dbbb9633997303392096f203767df4f2f5676b3fd4239ae`; opened inside the ZIP, never unpacked; kept in `data/` of the workspace, not in this folder |
```

En el apartado «Attribution», en la fila D4, sustituimos `<date>` por `2026-08-21`. Arriba del archivo actualizamos la línea de la versión: `Version 0.6` y la fecha.

Ahora, el archivo `docs/ASSUMPTIONS.md`. Al final añadimos el supuesto nuevo:

```markdown
## A8. Buildings belong to the municipality the cadastre assigns them to; the boundary is not exact

The description of the boundary layer (IDEAS, Unidades Administrativas, layer Concejos; geometry of the Instituto Geográfico Nacional) says that the geometry of the boundary lines has, at best, the precision of scale 1:25,000, except where a line has been set out on the ground, and that some lines or stretches may be provisional.

**Decision.** Buildings are taken from the cadastre file of the municipality: the cadastre publishes one file per municipality, so every building belongs to exactly one municipality. The boundary is used to take the lines (with 1 km around it) and to check the buildings.

**Effect.** No building is lost or counted twice between municipalities. Lengths of line reported "inside the boundary" carry the imprecision of the boundary. In Lena, 4 of 4,183 residential buildings (5 dwellings) are not inside the boundary: two cross it, one lies 8.4 m and one 148.1 m beyond it. The last distance is more than the stated precision explains; we do not know why.

**Check.** The number of residential buildings not inside the boundary, printed by the buildings script and stated in the run report.
```

Arriba del archivo actualizamos la línea de la versión: `Version 0.4` y la fecha.

Anotamos los cambios en el historial. En el terminal de VS Code:

```bash
git status
```

```bash
git diff
```

```bash
git add docs/DATA.md docs/ASSUMPTIONS.md
```

```bash
git commit -m "Data register: cadastre buildings downloaded; assumption A8"
```

```bash
git push
```

El propio archivo del catastro no entra en la carpeta de la herramienta: no se puede distribuir, y en el registro está anotado dónde obtenerlo y cómo comprobar que es el mismo archivo.

## Dato curioso

El catastro actualiza sus conjuntos INSPIRE dos veces al año [1]. Por eso, en cada ejecución de LineReach, el registro lleva la fecha de edición del catastro, y no solo el día de la descarga. Si se descarga el archivo de Lena dentro de medio año, puede que haya algunas viviendas más o algunas menos. Sin la fecha de edición, dos respuestas así no tienen explicación; con ella, se ve que la diferencia está en los datos, no en el código.

## Secretos del programador

**Primero todos los valores del campo, después la selección.** Un diccionario «valor → número» enseña en una sola celda cómo están escritos de verdad los valores. Una regla con una errata en el valor no falla con un error, sino que encuentra en silencio cero objetos.

**El archivo original es intocable.** Leemos el archivo del catastro con `/vsizip/` y no cambiamos nada en él. Todo lo que hacemos con los datos está en un archivo de resultados aparte.

**La consola y el script comparten los nombres.** Un script ejecutado con el botón **Run Script** trabaja en la misma memoria que la consola. Si en el script y en la consola hay una variable con el mismo nombre, después de ejecutar el script, en la consola quedará el valor del script. Por eso, en el script, la regla se llama `residential_rule` y no `residential`: así se llama la variable de la consola con la lista de edificios residenciales.

**Las cifras con las que se decide, en lo que imprime el script.** El coste de la regla y los edificios fuera del límite se imprimen en cada ejecución. En otro territorio los verá todo el mundo, y no solo quien los calculó un día en la consola.

## Términos nuevos

| Término | Qué significa |
|---|---|
| `/vsizip/` | prefijo de una ruta: GDAL lee un archivo dentro de un ZIP sin descomprimirlo |
| GML | XML para datos geográficos: objetos, sus contornos y sus campos, escritos como texto |
| canal ATOM | una lista de archivos para descargar en forma de XML: cada archivo con su nombre, su fecha y su dirección |
| `currentUse` | campo del catastro INSPIRE: el uso principal del edificio |
| `numberOfDwellings` | campo del catastro INSPIRE: el número de viviendas del edificio |
| `is None` | la comprobación de que un valor está vacío |
| MultiPolygon | un contorno de varios polígonos en un solo objeto |
| `native:promotetomulti` | herramienta de Processing: hace multiparte una geometría, sin dividir nada |
| `native:retainfields` | herramienta de Processing: deja en la capa solo los campos indicados |
| `aggregate` | método de la capa: un valor resumen de un campo (suma, número, mínimo, máximo, media) |
| `stat().st_size` | el tamaño de un archivo en bytes |

## Si algo falla

**`cadastre_file.exists()` responde `False`.** El archivo del catastro no está en `data` de la carpeta de trabajo, se llama de otra forma o se ha descomprimido. El nombre lo cotejamos letra por letra: `A.ES.SDGC.BU.33033.zip`. Si en las descargas ha aparecido una carpeta en lugar del ZIP, el navegador lo ha descomprimido por su cuenta (Safari, el ajuste **Open "safe" files after downloading**).

**La capa no se ha abierto (`isValid()` responde `False`).** Lo más frecuente es un error en la ruta. La ruta empieza por `/vsizip/`, detrás va la ruta completa del ZIP, una barra y el nombre del archivo que hay dentro: `.../A.ES.SDGC.BU.33033.zip/A.ES.SDGC.BU.33033.building.gml`. Los nombres de los archivos de dentro del ZIP los tomamos de la lista de subcapas.

**`TypeError: string indices must be integers, not 'str'`** en la consola después de ejecutar el script, en una celda que recorre la lista `residential`. Significa que el script ha guardado un texto con el nombre `residential`, y la lista de edificios residenciales de la consola ha desaparecido. Pasa si en el script la regla se llama `residential`. En el script de la lección, la regla se llama `residential_rule`. Si el error ya ha ocurrido, volvemos a ejecutar la celda `residential = [...]`.

**`ValueError: no file ...: download the cadastre buildings and put the ZIP into the folder data`**: el script no ha encontrado el archivo del catastro. Miramos el primer punto.

**`ValueError: the project has no layer boundary: run the zones script first`**: primero el script de zonas, y después guardar el proyecto.

## Sus datos

Para otro municipio de España, en el script de edificios cambia una línea, `municipality_code`. El número de la dirección del canal es el número de la gerencia territorial del catastro, que no siempre es el de la provincia. En Asturias hay dos: 33 (Oviedo) y 52 (Gijón: Carreño, Colunga, Gijón, Gozón y Villaviciosa). Todas aparecen en el canal general <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml>. En el canal de su gerencia, busque el municipio por su nombre y tome el código del canal: en el catastro no siempre coincide con el del INE. Mire la fecha de edición y descargue el ZIP en `data`.

Merece la pena mirar tres líneas de las que imprime el script.

**El coste de la regla.** La proporción de viviendas que pierde la regla. En Lena es el 0,28 %. Si en su municipio es bastante mayor, conviene mirar en edificios de qué uso están esas viviendas: el bucle con `dwellings_by_use` lo muestra enseguida. En una ciudad con bajos comerciales, la proporción puede ser muy distinta.

**Los edificios fuera del límite.** Cuántos edificios residenciales no están dentro de su límite y a qué distancia de él están. Unas distancias de pocos metros las explica la precisión de las líneas límite; unos cientos de metros, ya no. Conviene abrir esos edificios en la ortofoto y ver dónde están.

**El sistema de referencia de coordenadas.** Figura en la primera línea que imprime el script. Si su municipio está en el huso UTM 29, como el occidente de Asturias y Galicia, ahí puede aparecer EPSG:25829 [11, 12]. El script llevará los edificios a EPSG:25830 por su cuenta. Si su región publica los datos oficiales en otro sistema de referencia de coordenadas, hay que cambiar `target_crs` en todos los scripts a la vez.

En el País Vasco y en Navarra, el catastro lo llevan esos propios territorios [11, 12], y los edificios llegarán de sus servicios, con sus propios nombres de campos. Entonces cambian también la expresión de la regla y la lista `kept_fields`.

## Tres preguntas para pensar

1. ¿Por qué un edificio residencial que en el catastro tiene cero viviendas lo dejamos en la capa de edificios residenciales, en lugar de quitarlo?

:::{dropdown} Respuesta
Está decidido de antemano, en el plan del LineReach study, antes de descargar los datos: un edificio así aporta cero viviendas, y el número de esos edificios se da en el informe. No influye en el número de viviendas junto a las líneas, pero quitarlo en silencio sería esconder información sobre los datos. En Lena hay 137 edificios así.
:::

2. ¿Por qué no dejamos solo los edificios que están estrictamente dentro del límite de IDEAS?

:::{dropdown} Respuesta
El catastro distribuye cada municipio en un archivo aparte, y cada edificio está exactamente en un archivo. Si se recortan los edificios por un límite cuya precisión es, en el mejor de los casos, de 1:25 000, un edificio junto a la línea límite desaparece del todo: en el archivo del vecino no está. En Lena desaparecerían 4 edificios residenciales con 5 viviendas. Por eso los edificios los tomamos según el archivo del catastro, y mostramos cuántos quedan fuera del límite (supuesto A8).
:::

3. Nuestra regla pierde 23 viviendas de 8219. ¿Se puede concluir de ahí que la regla sirve para cualquier municipio?

:::{dropdown} Respuesta
No. El 0,28 % es la cifra de Lena, un municipio de montaña donde las viviendas están sobre todo en edificios residenciales. En una ciudad con bajos comerciales bajo las viviendas, la proporción puede ser otra. Por eso el script imprime el coste de la regla en cada ejecución: en cada territorio se ve.
:::

## Tres ejercicios

1. ¿Cuántos edificios residenciales de Lena figuran en el catastro en estado `ruin` (ruina), y cuántas viviendas tienen? El estado está en el campo `conditionOfConstruction`.

:::{dropdown} Respuesta
```python
len([f for f in residential if f["conditionOfConstruction"] == "ruin"]), sum(f["numberOfDwellings"] for f in residential if f["conditionOfConstruction"] == "ruin")
```

```
(11, 12)
```

11 edificios residenciales figuran como ruinas, y tienen 12 viviendas. Nuestra regla los toma: solo mira el uso, no el estado.
:::

2. Importe el núcleo y averigüe a qué clase de tensión de la BTN se asigna una línea de OpenStreetMap con la etiqueta `voltage` = `"400000;220000"`.

:::{dropdown} Respuesta
Primero le mostramos a la consola la carpeta `scripts` e importamos el núcleo:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
core.voltage_class(core.parse_voltage("400000;220000"))
```

```
'04'
```

`parse_voltage` toma la mayor de las dos tensiones, 400 kV, y `voltage_class` asigna 400 kV a la clase `04`.
:::

3. Calcule la superficie de Lena en kilómetros cuadrados a partir de la geometría del límite, con un decimal.

:::{dropdown} Respuesta
```python
round(boundary_geometry.area() / 1_000_000, 1)
```

```
318.4
```

`area()` da la superficie en metros cuadrados, porque el límite está en EPSG:25830. En un kilómetro cuadrado hay 1 000 000 m².
:::

## Notas y fuentes

1. Dirección General del Catastro, «Servicios INSPIRE de Cartografía Catastral»: ATOM de Edificios (BU), descarga por conjuntos completos de cada municipio, actualización dos veces al año. <https://www.catastro.hacienda.gob.es/webinspire/index.html> ; canal de la gerencia 33 (Oviedo): <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> (consultado el 18.12.2026; entrada «33033-LENA buildings», updated 2026-08-21).
2. Dirección General del Catastro, «Licencia de acceso y uso de los servicios y conjuntos de datos INSPIRE de la Dirección General del Catastro», versión 1.0, julio de 2016. <https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf>
3. GDAL documentation, «GDAL Virtual File Systems»: `/vsizip/`. <https://gdal.org/en/stable/user/virtual_file_systems.html> (consultado el 18.12.2026).
4. P. Gómez, A. Velasco, J. M. Olivares, F. Serrano (Dirección General del Catastro), «Conjunto de datos de edificios (BU) en la Dirección General del Catastro», JIIDE 2017: los valores del campo `currentUse`. <https://www.idee.es/resources/presentaciones/JIIDE17/Apresentacoes_JIIDE2017_Conjunto_datos_edificios_BU_en_la_Direccion_General_del_Catastro_Pablo_Gomez_Dominguez.pdf>
5. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): plan de análisis, apartado 11 (edificios: uso residencial; un edificio residencial sin viviendas se queda y aporta cero). <https://doi.org/10.17605/OSF.IO/2CF6X>
6. Las respuestas del código las obtuvimos el 18.12.2026 en QGIS 4.4.0 (macOS) con el archivo del catastro de Lena de la edición del 21.08.2026 y con el archivo de límites.
7. Gobierno del Principado de Asturias, SITPA-IDEAS, servicio «UnidadesAdministrativas», capa «Concejos», descripción de la capa (Copyright Text: Instituto Geográfico Nacional). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/layers> (consultado el 18.12.2026).
8. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Promote to multipart; Vector table: Retain fields. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> ; <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectortable.html> (consultado el 18.12.2026).
9. QGIS Python API 4.4, `QgsVectorLayer.aggregate`. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html> (consultado el 18.12.2026).
10. Dirección General del Catastro, canales ATOM de edificios (BU): gerencia territorial 33 (Oviedo), campo `rights` («…as long as that the D. G. of the Cadastre (Ministry of Finance) is mentioned as author and owner of the information»), entradas `33033-LENA` y `33900-OVIEDO`; canal general con todas las gerencias. <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/33/ES.SDGC.bu.atom_33.xml> ; <https://www.catastro.hacienda.gob.es/INSPIRE/buildings/ES.SDGC.BU.atom.xml> (consultado el 20.12.2026).
11. Catálogo Oficial de Datos y Servicios INSPIRE (CODSI), registro ES_SDGC_BU «Buildings of DG Cadastre. Spain», descripción elaborada por la Dirección General del Catastro: el nombre «Spanish Directorate General for Cadastre (SDGC)»; los sistemas de referencia del conjunto, entre ellos EPSG:25829, EPSG:25830 y EPSG:25831; el conjunto cubre el territorio del que se ocupa la Dirección General del Catastro, es decir, toda España salvo el País Vasco y Navarra. <https://www.idee.es/csw-codsi-idee/srv/api/records/ES_SDGC_BU> (consultado el 27.12.2026).
12. F. Goerlich (Ivie, Instituto Valenciano de Investigaciones Económicas), «Catastro INSPIRE», 12.02.2026: los archivos del catastro se distribuyen en la proyección UTM del huso que corresponde a cada municipio; Navarra y las provincias del País Vasco tienen su propio catastro. <https://www.uv.es/goerlich/Ivie/CatastroINSPIRE.html> (consultado el 27.12.2026).
