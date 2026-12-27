---
title: "La primera capa de un servicio web: los municipios de Asturias"
---

## Dónde lo dejamos

El núcleo de LineReach sabe calcular con cifras: intervalos, márgenes, el tiempo en un tramo de carretera. Pero en él no hay mapa: ni una capa, ni un edificio. Hoy llega al proyecto la primera capa de verdad: los 78 municipios de Asturias.

Los archivos y las capas de la lección. Dos de ellos son nuevos, y así los llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena` | **carpeta de trabajo** | el proyecto de QGIS, los datos y las pruebas para Lena |
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo |
| `scripts/04_01_municipalities.py` | **script de municipios** | script nuevo: toma los municipios del servicio y los pone en el proyecto |
| capa `municipalities` | **capa de municipios** | capa nueva del proyecto de QGIS, cuyos datos llegan del servicio de IDEAS |

## Preparación: el proyecto abierto, internet disponible

Abrimos en QGIS el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). Comprobamos que la consola conoce el proyecto (las respuestas del código de esta lección son las nuestras [1]):

```python
QgsProject.instance().homePath()
```

```
'/Users/<name>/linereach_lena'
```

Cada uno tiene su propia ruta, pero tiene que terminar en `linereach_lena`. **Si la respuesta es una cadena vacía `''`**, el proyecto no está abierto o no está guardado: lo abrimos (**Project → Open…**) y volvemos a preguntar.

La capa llegará por internet, así que hace falta conexión. Si el propio servicio funciona lo comprobaremos un poco más abajo, cuando busquemos su dirección.

## Qué queremos saber

Con el ratón, una capa de un servicio se añade en un minuto. Nosotros necesitamos que lo haga el código: igual cada vez, en cualquier ordenador, y que avise por sí mismo si algo no ha llegado. Para eso hay que entender tres cosas:
- dónde está en PyQGIS lo que nos hace falta;
- cómo leer la documentación de una clase para saber qué sabe hacer;
- de dónde sacar la dirección de una capa en un servicio web y cómo está construida.

La comprobación de la lección:
- en el proyecto está la capa de municipios: 78 objetos en el sistema de referencia de coordenadas EPSG:25830;
- después de guardar el proyecto y volver a abrirlo, la capa sigue en su sitio.

## La idea de la lección: el almacén, el catálogo y el albarán

PyQGIS es un gran almacén. El almacén está dividido en secciones: en una está todo lo necesario para calcular; en otra, todo lo de la ventana del programa. La documentación de la API es el catálogo del almacén: para cada clase dice cómo obtenerla y qué sabe hacer. Y un servicio web es otro almacén, en la otra punta de internet. Para que nos envíe una capa, hace falta un albarán: la dirección del almacén, el nombre exacto del artículo y en qué forma entregarlo. En QGIS, ese albarán es la cadena con la dirección de la capa.

Seguimos por piezas: las secciones del almacén, el catálogo, la dirección del servicio, el albarán y la propia capa.

## Pieza 1. Las secciones del almacén: los módulos de PyQGIS

Las clases de PyQGIS están en varios módulos [4]. La consola de QGIS, al arrancar, ya los ha importado todos, así que conoce sus nombres. Les preguntamos a las clases de qué módulo son. La respuesta la imprimimos con `print`: así se ve siempre, tanto en la consola como en el editor después de **Run Script**. Cada línea la tecleamos por separado en la línea inferior de la consola, `>>>`, y pulsamos **Enter**. Delante de dos de las clases hay además una línea `from … import …`. En la consola no cambia nada, porque la clase ya está importada, y la consola no responde nada a esa línea. La escribimos para que se vea de qué módulo se importa esa clase en un archivo que funciona sin la consola.

```python
print(QgsVectorLayer.__module__)
```

```
qgis._core
```

```python
print(QgsDistanceArea.__module__)
```

```
qgis._core
```

```python
from qgis.gui import QgsMapCanvas
```

```python
print(QgsMapCanvas.__module__)
```

```
qgis._gui
```

```python
from qgis.analysis import QgsNativeAlgorithms
```

```python
print(QgsNativeAlgorithms.__module__)
```

```
qgis._analysis
```

El guion bajo de `qgis._core` significa que es una parte interna: la clase en sí está escrita en C++, y nosotros la importamos como `qgis.core`. Este es el mapa completo:

| Módulo | Qué contiene | Ejemplo |
|---|---|---|
| `qgis.core` | todo lo que funciona sin ventana: el proyecto, las capas, la geometría, los sistemas de referencia de coordenadas, los cálculos | `QgsProject`, `QgsVectorLayer`, `QgsDistanceArea` |
| `qgis.gui` | las partes de la ventana de QGIS: el mapa en pantalla, los paneles, las herramientas del ratón | `QgsMapCanvas` |
| `qgis.analysis` | algoritmos de análisis, entre ellos el análisis de redes de carreteras | `QgsNativeAlgorithms` |
| `processing` | ejecutar desde el código las herramientas del panel **Processing Toolbox** | `processing.run` |
| `iface` | no es un módulo, sino un objeto: la propia ventana abierta de QGIS; solo existe dentro del programa en marcha | según la documentación, la clase `QgisInterface` de `qgis.gui` [4] |

Para nosotros importa la frontera entre la primera fila y las demás. Los cálculos de LineReach los escribiremos con `qgis.core`: ese código funciona también sin ventana, por ejemplo al comprobarlo en otro ordenador. La ventana (`qgis.gui`, `iface`) solo nos hará falta donde haya que mostrar algo.

## Pieza 2. El catálogo: cómo leer la documentación de una clase

Abrimos en el navegador la página de la clase `QgsVectorLayer`: <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html> [2]. La página es grande, pero se lee en tres pasos.

1. **Bases**: de qué clases procede esta clase. En primer lugar figura `QgsMapLayer`, el estadillo común de todas las capas, tanto vectoriales como ráster. Los métodos `name()`, `crs()`, `extent()` e `isValid()` están descritos en ella, y la capa vectorial los ha heredado [2]. Si un método no aparece en la página de la clase, lo buscamos en la página de la clase base.
2. **El constructor** `__init__`: cómo se rellena la hoja. En la capa vectorial es así:

   ```
   __init__(path: str | None = '', baseName: str | None = '', providerLib: str | None = '', options: QgsVectorLayer.LayerOptions = QgsVectorLayer.LayerOptions())
   ```

   Tres parámetros principales: `path`, dónde están los datos; `baseName`, el nombre de la capa en la lista de capas; `providerLib`, el **proveedor**, es decir, quién lee esos datos [2]. Son las mismas tres casillas que en la capa en memoria: `QgsVectorLayer("Point?crs=EPSG:25830", "test points", "memory")`.
3. **Methods**: las reglas del estadillo, cada una con su respuesta. `featureCount()` devuelve el número de objetos; `fields()`, los campos; `providerType()`, el nombre del proveedor.

## Pieza 3. De dónde sacar la dirección del servicio

**WFS** (Web Feature Service) es el estándar común con el que un servicio web entrega objetos vectoriales junto con sus campos [7]. Los municipios de Asturias los entrega el servicio del geoportal del Principado de Asturias, IDEAS. Su dirección la encontraremos nosotros mismos, en el propio geoportal.

1. Abrimos en el navegador <https://ideas.asturias.es>.
2. En el menú elegimos **Servicios web**: ahí está la lista de todos los servicios de IDEAS [5].
3. En el filtro **Tipo de servicio** elegimos **WFS**. Nos hacen falta los propios objetos con sus campos, y esos los entregan los servicios WFS.
4. En el buscador tecleamos **Unidades Administrativas**. Aparece el servicio **«Unidades Administrativas - WFS»**, y en él, el enlace al catálogo del servicio:

   ```
   https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer?request=GetCapabilities&service=WFS
   ```

5. Abrimos ese enlace. Es el **catálogo del servicio**: una página larga de texto en formato XML con la lista de capas que entrega el servicio. En ella están las líneas `UnidadesAdministrativas:Asturias`, `UnidadesAdministrativas:Concejos` y `UnidadesAdministrativas:Localidades`. Nos hacen falta los municipios, es decir, `UnidadesAdministrativas:Concejos`. **Si la página no se abre**, no hay internet o el servicio no funciona temporalmente. En ese caso, dejamos la lección para más tarde: sin respuesta del servicio no habrá capa.
6. La dirección del servicio para el código es la parte del enlace que llega solo hasta el signo `?`:

   ```
   https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer
   ```

   Antes de `?` está la dirección del propio servicio. Después de `?`, una pregunta para él: «envíame el catálogo» (`request=GetCapabilities`). Las preguntas necesarias se las hace QGIS al servicio por su cuenta, así que en el código solo nos hace falta la dirección.

## Pieza 4. El albarán: la dirección de una capa en un servicio WFS

La dirección de una capa para el proveedor `WFS` se monta con pares `clave='valor'` [3]. La montamos por partes:

```python
url = "https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer"
```

```python
uri = f"url='{url}' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'"
```

```python
print(uri)
```

```
url='https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'
```

| Clave | Qué significa |
|---|---|
| `url` | la dirección del servicio, la parte del enlace anterior a `?` |
| `typename` | qué capa tomar, exactamente como en el catálogo del servicio: `UnidadesAdministrativas:Concejos` |
| `srsname` | en qué sistema de referencia de coordenadas enviar los objetos; EPSG:25830 es el nuestro, en metros |
| `version` | la versión del estándar WFS con la que hablamos con el servicio |

La cadena `uri` va entre comillas dobles, y los valores de dentro, entre comillas simples. Así unas comillas no se confunden con otras.

## Pieza 5. La capa: crearla y comprobarla

```python
municipalities = QgsVectorLayer(uri, "municipalities", "WFS")
```

Lo primero es preguntar si la capa ha salido bien:

```python
municipalities.isValid()
```

```
True
```

```python
municipalities.providerType()
```

```
'WFS'
```

```python
municipalities.featureCount()
```

```
78
```

```python
municipalities.crs().authid()
```

```
'EPSG:25830'
```

```python
municipalities.fields().names()
```

```
['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
```

```python
QgsWkbTypes.displayString(municipalities.wkbType())
```

```
'MultiPolygon'
```

78 objetos, nuestro sistema de referencia de coordenadas, seis campos. Entre los campos están el código del INE (`CODIGO_INE`) y el nombre en dos lenguas: `CONCEJO` en castellano y `CONCEYU` en asturiano. El tipo de geometría es multipolígono: un municipio puede tener varias partes separadas. `wkbType()` devuelve el tipo de geometría de la capa como un código, y `QgsWkbTypes.displayString` convierte ese código en una palabra.

¿Por qué `isValid()` lo primero? Veamos qué pasa con un error en una sola letra: `Concejo` en lugar de `Concejos`. El método de texto `replace` devuelve una copia del texto en la que la primera palabra está cambiada por la segunda: así tenemos la dirección con la errata sin escribirla de nuevo.

```python
wrong = QgsVectorLayer(uri.replace("Concejos", "Concejo"), "wrong", "WFS")
```

```python
wrong.isValid()
```

```
False
```

```python
wrong.featureCount()
```

```
0
```

Ni mensaje ni parada. La capa estropeada simplemente responde «cero objetos», y es fácil tomarlo por unos datos vacíos. Por eso la regla es esta: cada capa creada por código la comprobamos enseguida con `isValid()` y, si la respuesta es `False`, nos detenemos nosotros.

## Al archivo

Ahora, lo mismo con un script que pone la capa en el proyecto. Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto de abajo y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `04_01_municipalities.py`. Es el **script de municipios**, y así lo llamaremos hasta el final del libro.

El script comprueba primero si en el proyecto ya hay una capa con ese nombre: si lo ejecutamos por segunda vez, no aparecerán dos capas iguales.

```python
# Load the municipalities of Asturias from the IDEAS web service (WFS)
# and add them to the open QGIS project.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).

# Take the data
url = "https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer"
uri = f"url='{url}' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'"
layer_name = "municipalities"
project = QgsProject.instance()

if project.mapLayersByName(layer_name):
    print(f"the project already has the layer {layer_name}: nothing to add")
else:
    municipalities = QgsVectorLayer(uri, layer_name, "WFS")

    # Check the input
    if not municipalities.isValid():
        raise ValueError(f"the layer {layer_name} did not load: check the internet connection and the address {url}")

    # Check the result
    print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}, provider {municipalities.providerType()}")
    print(f"fields: {municipalities.fields().names()}")

    # Save
    project.addMapLayer(municipalities)
    print("added to the project: save the project to keep it")
```

| Línea | Qué hace |
|---|---|
| `project.mapLayersByName(layer_name)` | la lista de capas del proyecto con ese nombre; para `if`, una lista vacía es lo mismo que «no» |
| `raise ValueError(...)` | si la capa no ha salido bien, nos detenemos con una causa clara, en lugar de seguir con una capa vacía |
| `project.addMapLayer(municipalities)` | ponemos la capa en el proyecto; aparece en la lista de capas y en el mapa |

## Lo ejecutamos

Guardamos el script (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**. La respuesta no llega enseguida: QGIS espera al servicio.

```
municipalities: 78 features, EPSG:25830, provider WFS
fields: ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
added to the project: save the project to keep it
```

En el mapa han aparecido los límites de los municipios. Si no se ven enteros, hacemos clic con el botón derecho en la capa `municipalities` de la lista de capas y elegimos **Zoom to Layer(s)**.

Ejecutamos el script otra vez:

```
the project already has the layer municipalities: nothing to add
```

No hay una segunda capa, tal como queríamos. Ahora guardamos el proyecto: **Project → Save** (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux, cuando está activa la ventana del mapa).

## Comprobamos el resultado por una segunda vía

**La capa vive en el proyecto.** Cerramos el proyecto (**Project → Close**) y volvemos a abrir `linereach_lena.qgz`. En la consola:

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

El proyecto no ha guardado los objetos en sí, sino el albarán, la dirección de la capa. Cada vez que se abre, QGIS vuelve a preguntar al servicio. Por eso, sin internet, esta capa no se abrirá. Más adelante guardaremos una copia suya en un archivo.

**78, la misma cifra, pero de otra fuente.** En la tabla del 112 contamos nosotros mismos 78 municipios. El servicio de IDEAS ha dado 78 objetos. Dos organismos distintos, una misma cuenta.

**Metros, no grados.** El método `extent()` da la extensión de la capa: el rectángulo en el que la capa está inscrita. El rectángulo tiene anchura, `width()`, y altura, `height()`, en las unidades de las coordenadas de la capa. La extensión de la capa en kilómetros:

```python
layer.extent().width() / 1000, layer.extent().height() / 1000
```

```
(222.12859949272726, 98.84804893091228)
```

Unos 222 por 99 kilómetros. Es el marco en el que el servicio inscribe la capa, con algo de margen alrededor de Asturias. Lo importante es que la cifra está en kilómetros y no en fracciones de grado: las coordenadas han llegado de verdad en metros, en EPSG:25830.

**A la vista.** Hacemos clic con el botón derecho en la capa → **Open Attribute Table**. En el título de la ventana figura el número total de objetos: 78.

## Datos de partida

Unidades Administrativas, servicio WFS de IDEAS, Principado de Asturias. Licencia CC BY 4.0: se pueden usar para cualquier fin, con atribución de la fuente [6]. Atribución al pie del mapa o de la tabla: «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)».

El titular de los datos es la Administración del Principado de Asturias, <https://www.asturias.es/>.

## Dato curioso

El servicio del que hemos tomado hoy la capa forma parte de la infraestructura de datos espaciales de Asturias, IDEAS. Servicios así, con estándares comunes, los mantienen organismos públicos de toda Europa, así que el mismo código, con otros `url` y `typename`, tomará una capa de otro servicio. En «Sus datos» está cómo encontrar el de nuestra región.

## Secretos del programador

**Primero, `isValid()`.** Una capa que no se ha cargado no detiene el código, sino que responde con un vacío. La comprobación `isValid()` justo después de crearla es un seguro barato contra una hora de búsquedas.

**Un script que se puede ejecutar muchas veces.** Si volver a ejecutarlo no estropea nada (no crea una segunda capa, no borra el trabajo hecho), el script se usa con tranquilidad. Conviene prepararlo así desde la primera línea.

**El catálogo del servicio, antes que el código.** La dirección del servicio y el nombre `typename` los tomamos del geoportal y del catálogo del servicio (`GetCapabilities`), no de memoria. Una letra de menos, y la capa no se carga.

**En la duda, `print`.** Si la consola no ha respondido nada a una expresión, la imprimimos con `print(...)`: la respuesta se verá tanto en la consola como en el editor.

## Términos nuevos

| Término | Qué significa |
|---|---|
| WFS (Web Feature Service) | el estándar con el que un servicio web entrega objetos vectoriales con sus campos |
| GetCapabilities | la petición al servicio «¿qué capas tienes?»; la respuesta es el catálogo del servicio |
| catálogo del servicio | la respuesta a GetCapabilities: la lista de capas del servicio, sus nombres y sus sistemas de referencia de coordenadas |
| `typename` | el nombre de una capa en un servicio WFS, tal como figura en su catálogo |
| URI (dirección de la capa) | la cadena con la que el proveedor encuentra los datos de una capa |
| provider (proveedor de datos) | la parte de QGIS que lee los datos de una capa: `WFS`, `memory`, `ogr` |
| `isValid()` | la respuesta de la capa: si se ha cargado |
| base class (clase base) | la clase de la que procede otra y cuyos métodos ha heredado: `QgsMapLayer` para `QgsVectorLayer` |
| `iface` | el objeto de la ventana abierta de QGIS |

## Si algo falla

**La consola no ha respondido nada a una expresión**, por ejemplo a `QgsMapCanvas.__module__`. La línea se ha tecleado en el editor y no en la línea inferior de la consola, `>>>`, o se han pegado dos líneas en una sola celda. Tecleamos las líneas de una en una en la línea `>>>` o imprimimos la respuesta con `print(...)`.

**`ValueError: the layer municipalities did not load…`**: `isValid()` ha respondido `False`. Las causas, por orden: no hay internet; hay una errata en `typename` (la cotejamos con el catálogo del servicio); el servicio no funciona temporalmente (el catálogo no se abre en el navegador).

**En `url` se ha colado la cola `?request=GetCapabilities&service=WFS`**: se ha copiado la dirección entera. En `url` dejamos solo la parte anterior a `?`.

**`SyntaxError` en la línea de `uri`**: las comillas están cambiadas. Fuera, dobles; dentro, en cada valor, simples.

**`NameError: name 'municipalities' is not defined`** en la consola después de **Run Script**: el script ha encontrado la capa en el proyecto y no ha creado otra. Tomamos la capa del proyecto: `QgsProject.instance().mapLayersByName("municipalities")[0]`.

**Dos capas `municipalities` en el proyecto**: la capa se añadió a mano en la consola, con `addMapLayer` dos veces. La que sobra la quitamos con el botón derecho → **Remove Layer…**; el script, por sí solo, no hace eso.

**Al abrir el proyecto, la capa tiene un triángulo amarillo o está vacía**: no hay conexión con el servicio. Comprobamos internet y volvemos a abrir el proyecto.

## Sus datos

Para otra región de España hace falta su propio servicio. El catálogo nacional de servicios es el geoportal de la IDEE (https://www.idee.es): ahí hay servicios WFS de cada región. Busque el servicio de unidades administrativas de su región, abra su catálogo (`GetCapabilities`), localice la capa de municipios y cambie en el script `url` y `typename`. Si el servicio no entrega EPSG:25830, escriba `srsname` tal como figura en el catálogo; la transformación a nuestro sistema la haremos más adelante, con código. Y mire siempre la licencia del servicio antes de la primera ejecución.

## Tres preguntas para pensar

1. ¿Por qué es mejor escribir los cálculos de LineReach con `qgis.core` y no con `iface`?

:::{dropdown} Respuesta
`qgis.core` funciona sin la ventana del programa. Ese código se puede ejecutar en otro ordenador, en una comprobación, dentro de un módulo. `iface` solo existe en la ventana abierta de QGIS.
:::

2. En la página de `QgsVectorLayer` no aparece el método `name()`. ¿De dónde lo saca la capa?

:::{dropdown} Respuesta
Está descrito en la clase base `QgsMapLayer`, que figura en **Bases**. La capa vectorial lo ha heredado junto con `crs()`, `extent()` e `isValid()`.
:::

3. ¿Qué se guarda en el proyecto cuando añadimos una capa de un servicio: los objetos u otra cosa? ¿Qué se deduce de ello?

:::{dropdown} Respuesta
Se guarda la dirección de la capa, y los objetos QGIS los vuelve a tomar del servicio cada vez que se abre el proyecto. Por tanto, sin internet no habrá capa, y para calcular hará falta una copia propia en un archivo.
:::

## Tres ejercicios

1. El servicio entrega además la capa `UnidadesAdministrativas:Asturias`. Créela en la consola con el nombre `region` y averigüe si se ha cargado, cuántos objetos tiene, qué campos y qué tipo de geometría.

:::{dropdown} Respuesta
```python
region = QgsVectorLayer(f"url='{url}' typename='UnidadesAdministrativas:Asturias' srsname='EPSG:25830' version='2.0.0'", "region", "WFS")
```

```python
region.isValid(), region.featureCount()
```

```
(True, 1)
```

```python
region.fields().names()
```

```
['objectid', 'st_area_shape_', 'st_length_shape_']
```

```python
QgsWkbTypes.displayString(region.wkbType())
```

```
'MultiPolygon'
```

Un solo objeto: toda Asturias. Aquí los campos están en minúsculas, y en los municipios, en mayúsculas: cada capa del servicio tiene sus costumbres, así que los nombres de los campos siempre los miramos, no los adivinamos. Si la consola no conoce `url`, escribimos primero la línea `url = ...` de la pieza 4.
:::

2. La dirección de una capa se monta siempre con el mismo esquema. Haga para ella un estadillo de clase, `ServiceLayer`, con `@dataclass`: las casillas `url`, `typename` y `crs`, esta con el valor por defecto `"EPSG:25830"`, y un método `uri()` que devuelva la cadena de dirección ya montada. Compruebe que la capa creada con ella da 78 objetos.

:::{dropdown} Respuesta
```python
from dataclasses import dataclass
```

```python
@dataclass
class ServiceLayer:
    url: str
    typename: str
    crs: str = "EPSG:25830"
    def uri(self) -> str:
        return f"url='{self.url}' typename='{self.typename}' srsname='{self.crs}' version='2.0.0'"
```

```python
concejos = ServiceLayer(url, "UnidadesAdministrativas:Concejos")
```

```python
concejos
```

```
ServiceLayer(url='https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer', typename='UnidadesAdministrativas:Concejos', crs='EPSG:25830')
```

```python
QgsVectorLayer(concejos.uri(), "municipalities", "WFS").featureCount()
```

```
78
```

El bloque que va de `@dataclass` a la línea de `return` lo pegamos entero en la consola y después pulsamos **Enter** una vez más, en una línea vacía. La casilla con valor por defecto va la última. Igual que en las funciones: los parámetros con valor por defecto van después de los obligatorios.
:::

3. Con un diccionario y un bucle: para tres capas del servicio (`region`, `Asturias`; `municipalities`, `Concejos`; `localities`, `Localidades`), imprima una línea por capa: si se ha cargado, cuántos objetos tiene y el tipo de geometría. La clase `ServiceLayer` del ejercicio anterior tiene que estar ya en la consola.

:::{dropdown} Respuesta
```python
typenames = {"region": "UnidadesAdministrativas:Asturias", "municipalities": "UnidadesAdministrativas:Concejos", "localities": "UnidadesAdministrativas:Localidades"}
```

```python
for name, typename in typenames.items():
    layer = QgsVectorLayer(ServiceLayer(url, typename).uri(), name, "WFS")
    print(name, layer.isValid(), layer.featureCount(), QgsWkbTypes.displayString(layer.wkbType()))
```

```
region True 1 MultiPolygon
municipalities True 78 MultiPolygon
localities True 6663 Point
```

Después de la última línea del bucle pulsamos **Enter** una vez más, en una línea vacía. Las localidades el servicio las entrega como puntos, y son 6663. El bucle no ha añadido nada al proyecto: las capas solo se han creado en la consola.
:::

## Notas y fuentes

1. Las respuestas del código las obtuvimos el 10.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS), y las del servicio WFS de IDEAS, el mismo día.
2. QGIS Python API 4.4, clase `QgsVectorLayer`: Bases, el constructor `__init__`, los métodos. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>; la clase base `QgsMapLayer`: <https://qgis.org/pyqgis/4.4/core/QgsMapLayer.html>
3. PyQGIS Developer Cookbook, Loading Layers: capas vectoriales, proveedores `WFS` y `memory`. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/loadlayer.html>
4. QGIS Python API 4.4, página principal: los módulos `core`, `gui`, `analysis`; la clase `QgisInterface`. <https://qgis.org/pyqgis/4.4/> ; <https://qgis.org/pyqgis/4.4/gui/QgisInterface.html>
5. IDEAS, Infraestructura de Datos Espaciales de Asturias, «Servicios web»: el servicio «Unidades Administrativas - WFS» y el enlace a su catálogo. <https://ideas.asturias.es/recursos-y-productos/servicios-web> ; catálogo del servicio: <https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer?request=GetCapabilities&service=WFS>
6. IDEAS, «Licencias y términos de uso»: CC BY 4.0 y las palabras de la atribución, «Origen de los datos: Administración del Principado de Asturias». <https://ideas.asturias.es/licencias-terminos-uso> (consultado el 14.12.2026).
7. Open Geospatial Consortium, Web Feature Service (WFS) Standard. <https://www.ogc.org/standards/wfs/>
