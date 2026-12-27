---
title: "Encontrar Lena entre 78"
---

## Dónde lo dejamos

En el proyecto está la capa de municipios: 78 objetos del servicio de IDEAS, en el sistema de referencia de coordenadas EPSG:25830. Sabemos cuántos son y qué campos tienen. Pero todavía no nos hemos asomado a ningún objeto, y no sabemos elegir entre ellos el que nos hace falta.

Los archivos y las capas de la lección. Uno de ellos es nuevo, y así lo llamaremos hasta el final del libro:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| capa `municipalities` | **capa de municipios** | capa del proyecto de QGIS; sus datos llegan del servicio de IDEAS |
| `scripts/04_01_municipalities.py` | **script de municipios** | toma los municipios del servicio y los pone en el proyecto |
| `scripts/04_02_find_municipality.py` | **script de búsqueda del municipio** | script nuevo: encuentra un municipio por su código INE y lo selecciona en el mapa |

## Preparación: ¿está la capa de municipios en el proyecto?

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). En la línea inferior de la consola, `>>>` (las respuestas del código de esta lección son las nuestras [1]):

```python
layer = QgsProject.instance().mapLayersByName("municipalities")[0]
```

```python
layer.isValid(), layer.featureCount()
```

```
(True, 78)
```

**Si la primera línea se ha detenido con `IndexError: list index out of range`**, la capa de municipios no está en el proyecto. Abrimos en el editor el script de municipios `scripts/04_01_municipalities.py`, pulsamos **Run Script**, guardamos el proyecto (**Project → Save**) y repetimos las dos líneas.

**Si la respuesta es `(False, 0)`**, la capa está en el proyecto, pero el servicio no ha respondido. Comprobamos internet y volvemos a abrir el proyecto.

## Qué queremos saber

Todo lo que viene después en LineReach se calcula para un solo municipio: los edificios, las líneas y las carreteras se toman dentro de su límite. Así que lo primero que tiene que saber hacer la herramienta es encontrar ese municipio. Y encontrarlo de forma que sea imposible equivocarse.

Enseguida surge la pregunta: ¿por qué dato buscar? Por el nombre parece lo más sencillo. Pero un mismo lugar se llama de forma distinta en tablas distintas: «Lena», «LENA», en asturiano «Llena». Y en un trabajo científico tendremos que juntar varias fuentes: los límites de IDEAS, la tabla del 112, el censo del INE. Hace falta un dato que sea el mismo en todas las fuentes.

El pliego de condiciones de la herramienta dice lo mismo: todo lo que depende del lugar son datos de entrada, y en el código no hay nada que sea cierto solo para un municipio. El municipio será un parámetro, no una línea escrita en el código para siempre.

La comprobación de la lección:
- el script de búsqueda del municipio encuentra con el código INE `33033` exactamente un objeto, Lena, y lo selecciona en el mapa;
- en la relación oficial de municipios del INE, ese mismo código pertenece a Lena.

## La idea de la lección: el fichero

Una capa es un fichero de fichas. Un objeto de la capa es una ficha. En la ficha hay campos: el código, el nombre en castellano, el nombre en asturiano, la superficie. Y además lleva grapado un plano: la geometría.

Una ficha se puede encontrar de dos maneras. La primera, repasarlas todas seguidas y mirar el nombre en cada una. La segunda, pedirle al propio fichero que nos dé las fichas que tienen en la casilla «código» el número que buscamos. La segunda manera es más rápida y más segura. Pero en las dos importa por qué casilla buscamos: el nombre de las fichas lo escriben personas distintas de formas distintas, y el código lo pone un solo organismo, con una sola regla.

Aquí hay una palabra fácil de confundir. Los campos de un objeto de la capa son sus atributos en la tabla de atributos de QGIS. Los atributos de un objeto de Python, las casillas de nuestro estadillo como `band.to_m`, son otra cosa. Hoy hablamos de los campos de la capa.

Seguimos por piezas: una ficha (un objeto de la capa), el recorrido de todas, la consulta con una expresión y la selección en el mapa.

## Pieza 1. Una ficha: el objeto de la capa

La capa entrega sus objetos con el método `getFeatures()`. No es una lista ya hecha, sino un reparto de uno en uno: cada vez que pedimos, llega el objeto siguiente. Un objeto se puede tomar con la función `next`:

```python
features = layer.getFeatures()
```

```python
feature = next(features)
```

```python
type(feature)
```

```
<class 'qgis._core.QgsFeature'>
```

Un objeto de la capa, en PyQGIS, es un objeto de la clase `QgsFeature` [2]. Miramos todos sus campos a la vez:

```python
feature.attributes()
```

```
[79, 33001, 'ALLANDE', 'ALLANDE', 339859611.5717509, 122852.58170491]
```

Los valores van en el mismo orden que los campos de la capa: `OBJECTID`, `CODIGO_INE`, `CONCEJO`, `CONCEYU`, `st_area_shape_`, `st_length_shape_`. Un campo se lee por su nombre, entre corchetes:

```python
feature["CONCEJO"]
```

```
'ALLANDE'
```

```python
feature["CODIGO_INE"]
```

```
33001
```

```python
type(feature["CODIGO_INE"])
```

```
<class 'int'>
```

El código INE es un número entero, y el nombre está escrito en mayúsculas. Las dos cosas nos harán falta enseguida.

El objeto tiene además un número dentro de la capa:

```python
feature.id()
```

```
1
```

Pedimos el objeto siguiente:

```python
feature = next(features)
```

```python
feature["CONCEJO"]
```

```
'ALLER'
```

El reparto sigue desde donde se quedó.

## Pieza 2. El recorrido: buscamos por el nombre

Recorremos con un bucle todos los objetos e imprimimos aquel cuyo nombre es «Lena». Un bucle en la consola es un bloque: después de su última línea pulsamos **Enter** una vez más, en una línea vacía.

```python
for feature in layer.getFeatures():
    if feature["CONCEJO"] == "Lena":
        print(feature["CODIGO_INE"], feature["CONCEJO"])
```

La consola no ha impreso nada. Lena está ahí, pero en esta capa su nombre está escrito en mayúsculas, `LENA`, y Python compara los textos letra por letra: `"Lena"` y `"LENA"` son para él cadenas distintas. No hay error, pero tampoco respuesta: el caso más peligroso.

Preguntamos en mayúsculas, y por dos municipios a la vez, el nuestro y el de comprobación. La palabra `in` la conocemos de los diccionarios: allí preguntaba si existía una clave. Aquí lleva a su derecha, entre paréntesis, una enumeración de valores, y la pregunta es: «¿está el valor de la izquierda entre los enumerados?». Reunimos la respuesta en una lista con una sola línea, con una lista por comprensión:

```python
[(feature["CODIGO_INE"], feature["CONCEJO"], feature["CONCEYU"]) for feature in layer.getFeatures() if feature["CONCEJO"] in ("LENA", "CABRALES")]
```

```
[(33008, 'CABRALES', 'CABRALES'), (33033, 'LENA', 'LLENA')]
```

Una lista por comprensión se lee en tres partes: qué va a la lista (what goes into the list), el nombre y de dónde se toman los valores (for name in where from) y la condición (if condition):

```
[ what goes into the list     for name in where from              if condition ]
[ (feature["CODIGO_INE"], …)  for feature in layer.getFeatures()  if feature["CONCEJO"] in (…) ]
```

El nombre `feature` aparece en ella varias veces, porque en el medio, en `for feature`, nace, y al principio y al final se usa. El nombre lo elegimos nosotros. Lo mismo con un bucle normal:

```python
result = []
```

```python
for feature in layer.getFeatures():
    if feature["CONCEJO"] in ("LENA", "CABRALES"):
        result.append((feature["CODIGO_INE"], feature["CONCEJO"], feature["CONCEYU"]))
```

```python
result
```

```
[(33008, 'CABRALES', 'CABRALES'), (33033, 'LENA', 'LLENA')]
```

Han aparecido los dos. Lena tiene tres nombres: «Lena» en la tabla del 112, «LENA» y «LLENA» aquí. Pero el código es uno: `33033`. El código INE de un municipio tiene cinco cifras: las dos primeras son la provincia, que en Asturias es `33`, y las otras tres, el número del municipio dentro de ella [4]. Ese mismo código figura junto a Lena en la relación oficial de municipios del INE: provincia 33, número 033 [5]. Por tanto, con el código se pueden enlazar entre sí los límites, el censo y cualquier otra tabla en la que esté. Con el nombre, solo si hay suerte con la grafía.

De aquí sale una solución sencilla: buscamos por el código, e imprimimos el nombre para comprobarlo a la vista.

## Pieza 3. La consulta: el fichero busca solo

No hace falta recorrer los 78 objetos para encontrar uno. A la capa se le puede pasar una condición, y ella misma entregará solo los objetos que la cumplen. La condición se escribe en el lenguaje de expresiones de QGIS, el mismo de las ventanas **Select by Expression** y **Field Calculator** [3]:

```python
expression = '"CODIGO_INE" = 33033'
```

En las expresiones de QGIS, el nombre del campo va entre comillas dobles, y un texto, entre comillas simples. A la derecha tenemos un número, así que va sin comillas. Toda la cadena de la expresión va en Python entre comillas simples, para que las comillas dobles del campo queden dentro.

`QgsFeatureRequest` es el estadillo de una consulta a la capa, y el método `setFilterExpression` escribe en él nuestra condición [2]:

```python
request = QgsFeatureRequest().setFilterExpression(expression)
```

```python
found = list(layer.getFeatures(request))
```

```python
len(found)
```

```
1
```

`getFeatures(request)` reparte de uno en uno los objetos que cumplen la condición, y `list(...)` los reúne en una lista. Una lista sigue siendo una lista aunque tenga un solo objeto, como una carpeta con una sola ficha:

```python
found
```

```
[<qgis._core.QgsFeature object at 0x10c7325d0>]
```

Entre corchetes hay un objeto de la clase `QgsFeature`. Lo que pone en él, Python no lo muestra por sí solo: solo la dirección en memoria (el número que va después de `at` es distinto en cada caso). Para sacar la ficha de la carpeta, escribimos su número en la lista: `found[0]`, el primer elemento, ya que en las listas los números empiezan por cero. Y para ver la ficha entera con los nombres de los campos, el objeto tiene el método `attributeMap()`: entrega un diccionario «campo → valor».

```python
found[0].attributeMap()
```

```
{'CODIGO_INE': 33033, 'CONCEJO': 'LENA', 'CONCEYU': 'LLENA', 'OBJECTID': 112, 'st_area_shape_': 318355087.93067706, 'st_length_shape_': 95260.91763361}
```

Un campo, por su nombre, como antes:

```python
found[0]["CONCEJO"], found[0]["CONCEYU"], found[0].id()
```

```
('LENA', 'LLENA', 34)
```

Exactamente un objeto, y es Lena. Si escribimos `found["CONCEJO"]`, sin `[0]`, Python se detendrá: una lista no tiene campos, solo números de elementos.

Aquí el número del objeto de Lena es 34, y el del primer objeto de antes era 1. El número de un objeto en una capa de un servicio es el orden en que QGIS recibió los objetos del servicio, no un DNI permanente: en otra sesión, después de volver a abrir el proyecto, esa misma Lena puede tener otro. Por eso el número sirve para seleccionar un objeto dentro de una sesión, pero lo que recordaremos y anotaremos en el informe será el código INE.

**Qué errores atrapa QGIS por sí solo y cuáles no.** Estropeamos la expresión a propósito, de dos maneras distintas, y vemos qué responde QGIS.

La primera manera es un error de escritura: ponemos dos signos de igual seguidos. Según las reglas del lenguaje de expresiones, eso no se puede escribir. La clase `QgsExpression` es una expresión de QGIS: entre paréntesis se le da el texto de la expresión, y ella lo analiza. Su método `hasParserError()` responde a la pregunta «¿hay un error de escritura?»:

```python
QgsExpression('"CODIGO_INE" = = 33033').hasParserError()
```

```
True
```

`True`: sí, lo hay. Cuál es lo explica `parserErrorString()`:

```python
QgsExpression('"CODIGO_INE" = = 33033').parserErrorString()
```

```
'\nsyntax error, unexpected EQ'
```

`syntax error` es un error de escritura, y `unexpected EQ`, «no esperaba un signo de igual» (EQ viene de equal, «igual»). Después del primer `=`, QGIS esperaba un número, y se ha encontrado un segundo `=`. Este error QGIS lo atrapa por sí solo.

La segunda manera es un error de sentido: la escritura es correcta, pero el nombre del campo tiene una errata, `"CODIGO"` en lugar de `"CODIGO_INE"`. Según las reglas del lenguaje, esa expresión es válida, así que QGIS la ejecuta:

```python
len(list(layer.getFeatures(QgsFeatureRequest().setFilterExpression('"CODIGO" = 33033'))))
```

```
0
```

En la capa no hay ningún campo `CODIGO`, ningún objeto cumple la condición, y la respuesta es cero, sin ningún mensaje. Desde fuera no se distingue de «ese municipio no existe». Este error QGIS no lo atrapa, así que antes de la consulta comprobaremos nosotros que el campo está en la capa.

## Pieza 4. Seleccionar en el mapa

El objeto encontrado lo seleccionamos para verlo en el mapa. Se puede seleccionar directamente con la expresión:

```python
layer.selectByExpression(expression)
```

```python
layer.selectedFeatureCount()
```

```
1
```

Lena se ha vuelto amarilla en el mapa: así muestra QGIS los objetos seleccionados.

```{figure} ../images/ch04-02-lena-selected.png
:alt: Capa de municipios, con Lena seleccionada en amarillo. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Capa de municipios, con Lena seleccionada en amarillo. Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Quitamos la selección:

```python
layer.removeSelection()
```

```python
layer.selectedFeatureCount()
```

```
0
```

O seleccionamos por el número del objeto que acabamos de obtener:

```python
layer.selectByIds([found[0].id()])
```

```python
layer.selectedFeatureCount()
```

```
1
```

`selectByIds` acepta una lista de números, por eso el número va entre corchetes. Para acercar el mapa a lo seleccionado, pulsamos en la barra de navegación el botón **Zoom to Selection** (o **View → Zoom to Selection**).

## Al archivo

Ahora lo reunimos todo en el script de búsqueda del municipio. La búsqueda en sí la escribimos como una función, `find_by_code`. El código y el campo los recibe como parámetros, así que servirá para cualquier municipio y para cualquier capa con códigos. La función tiene tres reglas:
- puede que el campo por el que buscamos no esté en la capa: entonces nos detenemos y nombramos los campos que sí hay;
- puede que el código no aparezca o que aparezca dos veces: entonces también nos detenemos, porque la herramienta necesita exactamente un municipio;
- si ha aparecido uno, lo entregamos: `found[0]`.

La herramienta tendrá una segunda capa de código, la capa de QGIS: todo lo que trabaja con capas y geometría. Las funciones como esta se mudarán allí con el tiempo. De momento vive en el script.

Abrimos en el editor de la consola un archivo nuevo (**New Editor**), escribimos el texto y lo guardamos en `scripts` de la carpeta de trabajo con el nombre `04_02_find_municipality.py`. Es el **script de búsqueda del municipio**, y así lo llamaremos hasta el final del libro.

```python
# Find one municipality in the municipalities layer by its INE code
# and select it on the map.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).


def find_by_code(layer: QgsVectorLayer, code_field: str, code: int) -> QgsFeature:
    """The one feature of the layer whose code field equals the code.

    Stops with a clear message if the layer has no such field,
    or if the code matches no feature or more than one.
    """
    if code_field not in layer.fields().names():
        raise ValueError(f"{layer.name()}: no field {code_field}, the fields are {layer.fields().names()}")
    request = QgsFeatureRequest().setFilterExpression(f'"{code_field}" = {code}')
    found = list(layer.getFeatures(request))
    if len(found) != 1:
        raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
    return found[0]


# Take the data
layer_name = "municipalities"
code_field = "CODIGO_INE"        # INE municipality code, used by most Spanish open data
municipality_code = 33033        # Lena

layers = QgsProject.instance().mapLayersByName(layer_name)

# Check the input
if not layers:
    raise ValueError(f"the project has no layer {layer_name}: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError(f"the layer {layer_name} did not load: check the internet connection")
print(f"{municipalities.name()}: {municipalities.featureCount()} features")

# Select
municipality = find_by_code(municipalities, code_field, municipality_code)
municipalities.selectByIds([municipality.id()])

# Check the result
print(f"{code_field} {municipality_code}: {municipality['CONCEJO']} ({municipality['CONCEYU']}), feature id {municipality.id()}")
print(f"selected in the layer: {municipalities.selectedFeatureCount()}")
```

| Línea | Qué hace |
|---|---|
| `-> QgsFeature` | anotación de tipo: la función entrega un objeto de la capa |
| `code_field not in layer.fields().names()` | `not in` es la pregunta contraria a `in`: «¿falta el nombre del campo entre los nombres de los campos de la capa?» |
| `f'"{code_field}" = {code}'` | la expresión se monta con los parámetros: una f-string entre comillas simples, con el nombre del campo dentro entre comillas dobles |
| `if len(found) != 1:` | cero y dos son igual de malos: en los dos casos no sabemos qué municipio calcular |
| `return found[0]` | de una lista con un solo objeto, entregamos el propio objeto |
| `municipality_code = 33033` | la única línea que cambiamos para otro municipio |

## Lo ejecutamos

Guardamos el script (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**:

```
municipalities: 78 features
CODIGO_INE 33033: LENA (LLENA), feature id 34
selected in the layer: 1
```

Lena está seleccionada en el mapa. El número del objeto puede salir distinto en cada caso, por la razón de la pieza 3. El código y los nombres serán los mismos.

La función está ahora en la memoria de la consola, y se puede probar con entradas malas. Un código que no existe:

```python
find_by_code(municipalities, "CODIGO_INE", 99999)
```

```
ValueError: municipalities: 0 features with CODIGO_INE = 99999, expected exactly 1
```

Un campo con una errata:

```python
find_by_code(municipalities, "CODIGO", 33033)
```

```
ValueError: municipalities: no field CODIGO, the fields are ['OBJECTID', 'CODIGO_INE', 'CONCEJO', 'CONCEYU', 'st_area_shape_', 'st_length_shape_']
```

Las dos veces el cálculo se ha detenido, y por el mensaje se entiende enseguida qué está mal. El cero silencioso de la pieza 3 ya no puede pasar.

## Comprobamos el resultado por una segunda vía

**El código frente a la relación del INE.** En la relación oficial de municipios del INE a 1 de enero de 2026, en la provincia 33, con el número 033 figura Lena, y con el 008, Cabrales [5]. Nuestra búsqueda por el código 33033 ha dado Lena. El código y el nombre cuadran en dos fuentes independientes.

**A la vista.** Abrimos la tabla de atributos de la capa (botón derecho sobre la capa → **Open Attribute Table**) y, abajo en la ventana, elegimos **Show Selected Features**. En la tabla hay una sola fila: `33033`, `LENA`, `LLENA`.

**Todos los códigos son distintos.** Si dos municipios compartieran un código, la búsqueda por código no sería fiable. Lo comprobamos:

```python
codes = [feature["CODIGO_INE"] for feature in municipalities.getFeatures()]
```

La función `set` convierte una lista en un **conjunto** (set): una colección en la que cada valor está una sola vez y las repeticiones desaparecen. Si en la lista de códigos hubiera valores iguales, el conjunto sería más corto que la lista.

```python
len(codes), len(set(codes)), min(codes), max(codes)
```

```
(78, 78, 33001, 33078)
```

78 objetos, 78 códigos distintos, de 33001 a 33078. El código señala un municipio sin ambigüedad.

## Datos de partida

Unidades Administrativas, servicio WFS de IDEAS, Principado de Asturias, CC BY 4.0 [6]. Atribución al pie del mapa o de la tabla: «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)». Para cotejar los códigos, la relación oficial de municipios del INE [5].

Las atribuciones de los mapas y las tablas de esta lección remiten al titular de los datos: Administración del Principado de Asturias, <https://www.asturias.es/>.

## Dato curioso

El código INE es la clave común de los datos oficiales sobre municipios: el propio INE lleva con él la relación de municipios, dentro de su apartado de población [4, 5], y ese mismo código figura en la capa de límites de IDEAS. Pero no está en todos los datos abiertos. En la tabla del 112 no hay código, solo el nombre. Por eso, cuando juntemos las llamadas al 112 con los límites, hará falta una tabla de correspondencia aparte, «nombre en el 112 → código INE». En el tercer ejercicio se ve cuántos nombres habrá que comprobar en ella a mano.

## Secretos del programador

**La clave, no el nombre.** Para enlazar tablas usamos el código oficial, y el nombre, solo para los ojos de una persona. Los nombres cambian, se escriben de formas distintas y en lenguas distintas; el código, no.

**Exactamente uno.** Si buscamos un objeto, comprobamos que ha aparecido exactamente uno. Cero y dos son igualmente un error, y es mejor detenerse enseguida que calcular el municipio equivocado.

**El número del objeto no es un DNI.** `id()` sirve dentro de una sesión, pero al informe y a la configuración va el código permanente.

**Comprobar el campo antes de la consulta.** Una expresión con un campo que no existe QGIS la ejecuta sin quejarse y devuelve cero. Que el campo existe lo comprobamos nosotros.

**Para ver un objeto entero, `attributeMap()`.** El propio objeto de la capa, en la consola, solo muestra su dirección en memoria; el diccionario de campos lo muestra todo.

## Términos nuevos

| Término | Qué significa |
|---|---|
| feature (objeto de la capa) | una ficha de la capa: los valores de los campos y la geometría; en PyQGIS, `QgsFeature` |
| field (campo), atributo del objeto de la capa | una casilla de la tabla de atributos de la capa; no confundir con un atributo de un objeto de Python |
| `getFeatures()` | el reparto de uno en uno de los objetos de una capa; con una consulta, solo de los que cumplen la condición |
| `next()` | tomar del reparto el objeto siguiente |
| `attributeMap()` | todos los campos de un objeto de la capa como diccionario «campo → valor» |
| expression (expresión de QGIS) | una condición en el lenguaje de QGIS: `"CODIGO_INE" = 33033`; los campos entre comillas dobles, los textos entre comillas simples |
| syntax error (error de escritura) | la expresión no está escrita según las reglas del lenguaje; QGIS lo atrapa por sí solo |
| `QgsFeatureRequest` | el estadillo de una consulta a la capa: qué objetos entregar |
| selection (selección) | los objetos marcados en una capa; en el mapa salen en amarillo |
| set (conjunto) | una colección de valores sin repeticiones; `set(...)` la crea a partir de una lista |
| código INE del municipio | código oficial de cinco cifras: dos de la provincia y tres del número del municipio |

## Si algo falla

**El bucle no ha impreso nada, y el municipio seguro que existe**: el nombre está escrito de otra forma en la capa (en mayúsculas, con artículo, en otra lengua). Buscamos por el código.

**`IndexError: list index out of range` en la consola, en la línea con `[0]`**: en el proyecto no está la capa de municipios. El script de búsqueda del municipio, en ese mismo caso, se detiene por sí solo y da la causa en el mensaje: `ValueError: the project has no layer municipalities…`. En los dos casos ejecutamos el script de municipios y guardamos el proyecto.

**`TypeError: list indices must be integers or slices, not str`**: se ha escrito `found["CONCEJO"]` sin `[0]`: primero tomamos el objeto de la lista, y después su campo.

**`ValueError: … 0 features with CODIGO_INE = …`**: ese código no está en la capa. Cotejamos el código con las tablas del INE: cinco cifras, las dos primeras son la provincia.

**`ValueError: … no field …`**: una errata en el nombre del campo. El propio mensaje enumera los campos que hay.

**`SyntaxError` en la línea de la expresión**: las comillas están cambiadas. Fuera, simples; el nombre del campo, dentro, entre dobles.

## Sus datos

Busque su municipio: en el script de búsqueda del municipio cambie una línea, `municipality_code`, por su código INE. Si la capa de municipios se ha tomado de otro servicio, el campo del código puede llamarse de otra forma: mire el nombre del campo en `fields().names()` y cambie `code_field`.

Y mire sin falta de qué tipo es ahí el código. En las nueve primeras provincias, el código empieza por cero: por ejemplo, `01001`. Si el campo es numérico, ese cero desaparece, y el código pasa a ser `1001`. Entonces, en la expresión, escriba el código sin el cero y sin comillas. Si el campo es de texto, escriba el código entero, con el cero, entre comillas simples: `'"CODIGO_INE" = \'01001\''`. La barra invertida delante de la comilla, `\'`, le dice a Python que es una comilla de dentro de la cadena, no su final.

## Tres preguntas para pensar

1. ¿Por qué buscamos Lena por el código y no por el nombre?

:::{dropdown} Respuesta
El nombre se escribe de forma distinta en fuentes distintas: «Lena», «LENA», «LLENA». El código INE es el mismo en los límites de IDEAS, en el censo del INE y en otros datos oficiales. Con él, las fuentes se enlazan sin errores, y el nombre lo imprimimos para comprobarlo a la vista.
:::

2. ¿Por qué la función se detiene si han aparecido dos objetos, en lugar de tomar el primero?

:::{dropdown} Respuesta
Dos objetos con un mismo código significan que los datos no son como creemos. Tomar el primero al azar es, quizá, calcular el municipio equivocado y no enterarse. Detenerse con un mensaje es más honrado.
:::

3. ¿Por qué al informe va el código INE y no el número del objeto `id()`?

:::{dropdown} Respuesta
El número, en una capa de un servicio, es el orden en que QGIS recibió los objetos. En otra sesión, después de volver a abrir el proyecto, esa misma Lena puede tener otro. El código INE es permanente e igual en todas las fuentes.
:::

## Tres ejercicios

1. Busque el municipio de comprobación, Cabrales, con la función `find_by_code`. El código INE de Cabrales es 33008. El script de búsqueda del municipio tiene que estar ya ejecutado: así la consola conoce la función y la capa.

:::{dropdown} Respuesta
```python
cabrales = find_by_code(municipalities, "CODIGO_INE", 33008)
```

```python
cabrales["CONCEJO"], cabrales["CONCEYU"]
```

```
('CABRALES', 'CABRALES')
```

La misma función, otro código, y ningún cambio en el código de la función. Así tiene que funcionar la herramienta: el municipio es un dato de entrada.
:::

2. Haga un estadillo de clase, `Municipality`, con `@dataclass`, con las casillas `code` (entero), `name` y `name_ast` (texto), y rellénelo para Lena a partir del objeto encontrado, `municipality`. ¿Cómo se obtiene el nombre de Lena no en mayúsculas, sino como en un texto normal?

:::{dropdown} Respuesta
```python
from dataclasses import dataclass
```

```python
@dataclass
class Municipality:
    code: int
    name: str
    name_ast: str
```

```python
lena = Municipality(municipality["CODIGO_INE"], municipality["CONCEJO"], municipality["CONCEYU"])
```

```python
lena
```

```
Municipality(code=33033, name='LENA', name_ast='LLENA')
```

```python
lena.name.title()
```

```
'Lena'
```

El bloque que va de `@dataclass` a la última casilla lo pegamos entero en la consola y después pulsamos **Enter** una vez más, en una línea vacía. El método de cadena `title()` pone en mayúscula la primera letra de cada palabra, y las demás en minúscula. Para imprimir es cómodo, pero para buscar no sirve: con «Cangas de Onís» dará «Cangas De Onís».
:::

3. ¿Cuántos nombres de municipios de la tabla del 112 no coinciden con los nombres de IDEAS, aunque lo comparemos todo en mayúsculas? Reúna en un diccionario los nombres de IDEAS por código y en un conjunto los nombres de la tabla del 112, y compárelos.

:::{dropdown} Respuesta
Los nombres de IDEAS (después de la línea del bucle pulsamos **Enter** una vez más, en una línea vacía):

```python
names_ideas = {}
```

```python
for feature in municipalities.getFeatures():
    names_ideas[feature["CODIGO_INE"]] = feature["CONCEJO"]
```

Los nombres de la tabla del 112 (la tabla está en `data` de la carpeta de trabajo). La escritura entre llaves `{… for … in …}` funciona como una lista por comprensión, solo que no reúne una lista, sino un conjunto: cada nombre entra en él una sola vez, por muchas filas de la tabla que lo repitan. El bloque `with` lo pegamos entero en la consola y después pulsamos también **Enter** en una línea vacía:

```python
import csv
```

```python
calls_file = Path(QgsProject.instance().homePath()) / "data" / "sepa_112_trees_powerlines_2012_2026.csv"
```

```python
with open(calls_file, encoding="utf-8-sig", newline="") as f:
    names_112 = {row["Concejo"] for row in csv.DictReader(f, delimiter=";")}
```

```python
len(names_112)
```

```
78
```

Comparamos en mayúsculas. El método de texto `upper()` devuelve una copia del texto con todas las letras en mayúscula:

```python
upper_ideas = {name.upper() for name in names_ideas.values()}
```

```python
sorted(name for name in names_112 if name.upper() not in upper_ideas)
```

```
['Franco (El)', 'Regueras (Las)']
```

Dos de 78. En la tabla del 112, el artículo va entre paréntesis detrás del nombre, y en IDEAS, delante: «EL FRANCO», «LAS REGUERAS». Incluso igualando las letras, dos nombres no cuadran. Por tanto, la tabla del 112 solo se puede enlazar con los límites a través de una tabla de correspondencia comprobada a mano. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
:::

## Notas y fuentes

1. Las respuestas del código las obtuvimos el 11.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS), y las del servicio WFS de IDEAS, el mismo día.
2. QGIS Python API 4.4: `QgsFeature` (`attributes`, `attributeMap`, `id`, acceso a un campo por su nombre), `QgsFeatureRequest` (`setFilterExpression`), `QgsVectorLayer` (`getFeatures`, `selectByExpression`, `selectByIds`, `selectedFeatureCount`, `removeSelection`). <https://qgis.org/pyqgis/4.4/core/QgsFeature.html> ; <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> ; <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>
3. PyQGIS Developer Cookbook, Expressions, Filtering and Calculating Values. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/expressions.html>
4. INE, Relación de municipios y sus códigos por provincias: el código del municipio tiene cinco cifras; las dos primeras son la provincia, y las tres restantes, el municipio. <https://ine.es/daco/daco42/codmun/codmun00i.htm>
5. INE, Relación de municipios y sus códigos por provincias a 01-01-2026, archivo diccionario26.xlsx: CPRO 33, CMUN 008, Cabrales; CMUN 033, Lena. <https://www.ine.es/daco/daco42/codmun/diccionario26.xlsx>
6. IDEAS, «Licencias y términos de uso»: CC BY 4.0. <https://ideas.asturias.es/licencias-terminos-uso>
