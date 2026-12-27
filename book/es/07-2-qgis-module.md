---
title: "El módulo de la capa QGIS: cada función en su sitio"
---

## Dónde lo dejamos

El núcleo de la herramienta está en la carpeta de la herramienta `linereach`, junto a la descripción de la herramienta y los ajustes. En el núcleo están las reglas y los cálculos que no necesitan un mapa: los intervalos de distancia, la tensión a partir de la etiqueta de OpenStreetMap, la clase de tensión, la supresión de las celdas pequeñas de la tabla y el tiempo en un tramo de carretera. El núcleo tiene pruebas: nueve comprobaciones que, con una sola orden en el terminal de VS Code, responden `OK`.

Pero la herramienta también tiene funciones que sí necesitan el mapa. De momento viven dentro de los scripts de aprendizaje, cada una en el suyo: la función que busca el municipio por su código, en un script; la función de la línea más cercana, en otro; una función casi igual, en un tercero. Hoy las reunimos en un solo sitio y las repartimos entre los dos módulos de la herramienta.

Los archivos de la lección. Hay un nombre nuevo:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/linereach_core.py` | **núcleo** | módulo: reglas y cálculos sin mapa |
| `linereach/tests/test_core.py` | **pruebas del núcleo** | comprobaciones de las funciones del núcleo para el terminal |
| `linereach/linereach_qgis.py` | **módulo de la capa QGIS** | nuevo: funciones que trabajan con capas y geometrías de QGIS; así lo llamaremos hasta el final del libro |
| `linereach_lena/scripts/04_02_find_municipality.py` | **script de búsqueda del municipio** | script con la función `find_by_code` |
| `linereach_lena/scripts/06_01_distance.py` | **script de distancias** | script con las funciones `class_of_tag` y `nearest_line` |
| `linereach_lena/scripts/06_08_line_completeness.py` | **script de completitud** | script con la función `nearest_distance` |
| `linereach_lena.qgz` | **proyecto de QGIS** | archivo del proyecto en la carpeta de trabajo `linereach_lena` |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La versión 0.1 está lista: sus resultados los dan los scripts de aprendizaje, que ejecutamos uno a uno. Ahora estamos con la versión 0.2: el mismo cálculo tiene que convertirse en una herramienta que se ejecute con un solo botón en el panel de Processing, con los ajustes en archivos y un informe de ejecución, y que funcione en QGIS 3.44 y 4.x [1].

La herramienta tiene dos capas de código [1]. El **núcleo**: Python normal sin QGIS; ya lo hemos llevado a la carpeta de la herramienta y lo hemos comprobado con pruebas. La **capa de QGIS**: todo lo que lee capas, busca objetos y mide geometrías. El núcleo tiene su propio archivo; la capa de QGIS todavía no: sus funciones están repartidas por los scripts. Hoy la capa de QGIS recibe su módulo. Sin este paso, la herramienta no tendría en qué apoyarse: el algoritmo de Processing tomará las funciones de los dos módulos, no de los scripts.

## Preparación

Para que Python no tome la copia antigua de los módulos que recuerda del trabajo anterior, empezamos con un QGIS limpio:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS | cerrar QGIS del todo: **QGIS → Quit QGIS** en macOS, **Project → Exit QGIS** en Windows y Linux | la ventana de QGIS se ha cerrado |
| 2 | Finder (el Explorador de archivos en Windows) | abrir la carpeta de trabajo `linereach_lena` y abrir `linereach_lena.qgz` con doble clic | se ha abierto el proyecto de QGIS con las capas del proyecto |
| 3 | QGIS | **Plugins → Python Console** | abajo se ha abierto la consola de Python |
| 4 | VS Code | **File → Open Folder…** → carpeta de la herramienta `linereach` → **Open** | a la izquierda, la lista de archivos de la carpeta de la herramienta |

La capa de municipios llega por internet desde el servicio IDEAS, así que hace falta conexión.

Lo primero, preguntamos a la consola dónde está la carpeta de la herramienta. Las respuestas de esta lección son nuestras [6].

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
tool_folder.exists(), (tool_folder / "linereach_core.py").exists()
```

```
(True, True)
```

`project.homePath()` es la carpeta del proyecto de QGIS, es decir, la carpeta de trabajo `linereach_lena`. `.parent` es la carpeta un nivel más arriba, la común a la carpeta de trabajo y a la carpeta de la herramienta. `/ "linereach"` es la carpeta de la herramienta. Las dos respuestas son `True`: la carpeta existe y el núcleo está en ella. Si alguna respuesta es `False`, la carpeta de la herramienta no está junto a la carpeta de trabajo; hay que moverla para que las dos carpetas estén dentro de la misma carpeta común.

## Qué queremos saber

Cómo repartir las funciones que ahora viven en los scripts de aprendizaje entre los dos módulos de la herramienta, de modo que cada función exista en un solo ejemplar y que cualquier código pueda tomarla sin ejecutar el script de otro.

La idea de la lección:

```
functions written inside the scripts
   find_by_code        (municipality search script)
   class_of_tag        (distance script)
   nearest_line        (distance script)
   nearest_distance    (completeness script)
        |
        |  one question for each: does it need QGIS?
        v
   no  -> linereach/linereach_core.py   (core)            + a test in tests/test_core.py
   yes -> linereach/linereach_qgis.py   (QGIS layer)      new module
        |
        v
console: sys.path.append(tool folder), import linereach_core, import linereach_qgis
check:   the module gives the same distance and the same voltage class as the distance script
```

El esquema se lee de arriba abajo. Arriba, cuatro funciones que ahora están escritas dentro de tres scripts de aprendizaje. A cada una le hacemos una sola pregunta: ¿necesita QGIS? Si no, la función va al núcleo y recibe una prueba. En caso afirmativo, va al nuevo módulo de la capa QGIS. Debajo, cómo la consola toma los dos módulos: añadimos la carpeta de la herramienta a la lista donde Python busca los módulos y escribimos `import`. Abajo, la comprobación: las funciones del módulo dan las mismas distancias y las mismas clases de tensión que anotó el script de distancias.

Paso a paso:

1. **Qué funciones viven en los scripts.** Encontramos las funciones de tres scripts y decidimos adónde va cada una.
2. **Una función sin QGIS va al núcleo.** `class_of_tag` se muda al núcleo y recibe una prueba.
3. **El módulo de la capa QGIS.** Un archivo nuevo con las funciones `find_by_code` y `nearest_line`.
4. **El módulo en marcha.** Lo tomamos en la consola y lo comprobamos con los 4183 edificios.

La habilidad nueva de la lección es decidir a qué capa de la herramienta pertenece una función y mantener cada función en un solo módulo. El código de la lección pertenece a las dos capas.

La comprobación de la lección: las pruebas del núcleo se superan, y las funciones del módulo dan, en todos los edificios, las mismas cifras que están anotadas en la capa de distancias.

## Datos de partida

No hay datos nuevos. Trabajamos con las capas del proyecto de QGIS en EPSG:25830: la capa de municipios (servicio WFS de IDEAS, Unidades Administrativas; «Origen de los datos: Administración del Principado de Asturias, CC BY 4.0»; límites municipales: Instituto Geográfico Nacional), la capa de distancias `buildings_distance` en el archivo de edificios (catastro, edición del 21.08.2026; «Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21»), y las capas de líneas `lines_btn` (BTN, edición del 26.06.2026; «Obra derivada de BTN 2026 CC-BY 4.0 ign.es») y `lines_osm` (datos hasta el 13.12.2026; © OpenStreetMap contributors).

## Pieza 1. Qué funciones viven en los scripts

En Python, una función empieza por la palabra `def`, y esa palabra va al principio de la línea. Así que todas las funciones de un archivo se pueden encontrar así: leemos el archivo línea a línea y nos quedamos con las líneas que empiezan por `def `. Hay funciones en varios scripts de aprendizaje. Tomamos tres de ellos, los que tienen las funciones que la herramienta necesita en adelante: la búsqueda de un objeto por su código, la clase de tensión de una línea y la distancia a la línea más cercana. Las funciones del script de la superficie, del script de comparación de mapas y del script del resultado de la comprobación calculan lo que solo necesita su propio script (la superficie del municipio, la coincidencia de los mapas, el resultado de la comprobación) y se quedan en él.

```python
scripts = Path(project.homePath()) / "scripts"
```

```python
for name in ["04_02_find_municipality.py", "06_01_distance.py", "06_08_line_completeness.py"]:
    for line in (scripts / name).read_text(encoding="utf-8").splitlines():
        if line.startswith("def "):
            print(name + ":", line.split("(")[0])
```

El bucle es una sola celda de cuatro líneas. Después de la última pulsamos **Enter** otra vez, en la línea vacía: esa línea le dice a la consola que el bucle ha terminado.

```
04_02_find_municipality.py: def find_by_code
06_01_distance.py: def class_of_tag
06_01_distance.py: def nearest_line
06_08_line_completeness.py: def nearest_distance
```

Repasamos el bucle:

- `scripts / name` es la ruta del script en la carpeta `scripts`;
- `.read_text(encoding="utf-8")` es todo el texto del archivo, en una sola cadena;
- `.splitlines()` es ese mismo texto, cortado en las líneas del archivo;
- `line.startswith("def ")` da `True` si la línea empieza por `def` y un espacio;
- `line.split("(")[0]` es la línea cortada por los paréntesis, y su primera parte, todo lo que hay antes del primer paréntesis: `def` y el nombre de la función sin parámetros.

Cuatro funciones en tres archivos. Por qué esto está mal se ve ya en la primera. La función de búsqueda del municipio, `find_by_code`, está escrita dentro del script de búsqueda del municipio. El script de la superficie la usa, pero no tiene su propia copia. Por eso el script de la superficie solo funciona si antes, en la misma sesión de QGIS, se ha ejecutado el script de búsqueda; si no, se detiene con `NameError: name 'find_by_code' is not defined`. Es una trampa: un código correcto falla solo porque no se ha ejecutado otro archivo.

El segundo problema son las copias. `nearest_distance`, en el script de completitud, hace lo mismo que `nearest_line` en el script de distancias, solo que devuelve una distancia sin el número de la línea. Dos funciones para una misma regla acabarán divergiendo: se corrige una y se olvida la otra.

Ahora decidimos adónde va cada función. La pregunta es una: **¿necesita QGIS la función?** Miramos con qué trabaja:

| Función | Con qué trabaja | ¿Necesita QGIS? | Adónde |
|---|---|---|---|
| `find_by_code` | la capa `QgsVectorLayer`, la consulta `QgsFeatureRequest`, el objeto `QgsFeature` | sí | módulo de la capa QGIS |
| `class_of_tag` | el texto de la etiqueta y las funciones del núcleo `parse_voltage` y `voltage_class` | no | núcleo |
| `nearest_line` | el índice espacial `QgsSpatialIndex` y la geometría | sí | módulo de la capa QGIS |
| `nearest_distance` | lo mismo que `nearest_line` | sí | no hace falta: su respuesta es el primer número de la respuesta de `nearest_line` |

Los nombres que empiezan por `Qgs` son clases de QGIS: Qgs (QGIS) + Vector + Layer, capa vectorial; Qgs + Feature + Request, consulta de objetos; Qgs + Feature, objeto de la capa; Qgs + Spatial + Index, índice espacial. Donde aparecen, la función no funciona sin QGIS.

**En pocas palabras:** en los tres scripts hay cuatro funciones: una va al núcleo, dos al nuevo módulo de la capa QGIS, y una sobra.

## Pieza 2. Una función sin QGIS va al núcleo

`class_of_tag` recibe la etiqueta `voltage` de OpenStreetMap, un texto como `"132000"` o `"30000;12000"`, y devuelve la clase de tensión de la BTN o el motivo por el que no hay clase:

- `"no tag"`: no hay etiqueta o está vacía;
- `"unreadable"`: la etiqueta no es un número de voltios, por ejemplo `"30 kV"`;
- `"other"`: la tensión no encaja en ninguna clase de la BTN, por ejemplo 300 kV;
- en otro caso, la clase de la BTN: `"01"`, `"02"`, `"03"` o `"04"`.

No necesita mapa: trabaja con texto y con dos funciones del núcleo. Así que su sitio es el núcleo, y allí tendrá una prueba.

Abrimos el núcleo `linereach_core.py` en VS Code (está en la lista de la izquierda) y buscamos la línea `def to_number(text: str, where: str) -> float | None:`. Justo antes de ella, después de la función `voltage_class`, insertamos:

```python
def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none.

    "no tag" when the tag is empty, "unreadable" when a part is not a whole number of volts,
    "other" when the voltage fits no BTN class.
    """
    if not voltage_tag:
        return "no tag"
    try:
        code = voltage_class(parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code
```

Entre `class_of_tag` y `def to_number`, igual que antes de `def class_of_tag`, dejamos dos líneas vacías: así están separadas todas las funciones del núcleo. Guardamos: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux.

La repasamos línea a línea:

- `voltage_tag: str | None`: la etiqueta puede ser un texto o `None`; en una línea sin etiqueta, el campo está vacío;
- `if not voltage_tag:`: `not` da `True` tanto para `None` como para el texto vacío `""`; en los dos casos, en la práctica, no hay etiqueta;
- `try:` y `except ValueError:`: intentamos leer la tensión; si `parse_voltage` se detiene con el error `ValueError` (en la etiqueta no hay un número), se ejecuta el bloque de debajo de `except` y la función responde `"unreadable"`;
- `voltage_class(parse_voltage(voltage_tag))`: primero la tensión en kV, después su clase; dentro del núcleo, las funciones del núcleo se llaman sin el prefijo `core.`, porque están en el mismo archivo;
- `if code is None:`: `voltage_class` responde `None` si no hay clase.

En el script de distancias, la función llamaba a `core.voltage_class` y `core.parse_voltage`. En el núcleo, el prefijo `core.` no hace falta e incluso estorba: dentro del núcleo no existe el nombre `core`.

**La prueba.** La función se ha mudado al núcleo, así que tiene que tener una prueba. Abrimos las pruebas del núcleo `tests/test_core.py` y buscamos en la clase `TestVoltage` la función `test_voltage_classes`. Después de su última línea, con la misma sangría que `def test_voltage_classes`, añadimos:

```python
    def test_class_of_tag(self):
        tags = [None, "", "30 kV", "300000", "132000", "30000;12000"]
        expected = ["no tag", "no tag", "unreadable", "other", "02", "01"]
        self.assertEqual([core.class_of_tag(t) for t in tags], expected)
```

Las respuestas esperadas las calculamos según la regla, sin la función:

| Etiqueta | Qué pasa con ella | Respuesta |
|---|---|---|
| `None` | no hay etiqueta | `"no tag"` |
| `""` | la etiqueta está vacía | `"no tag"` |
| `"30 kV"` | no es un número de voltios | `"unreadable"` |
| `"300000"` | 300 kV, no hay esa clase en la BTN | `"other"` |
| `"132000"` | 132 kV, entre 100 y 150 kV | `"02"` |
| `"30000;12000"` | dos circuitos, tomamos el mayor: 30 kV, por debajo de 100 kV | `"01"` |

Guardamos las pruebas y las lanzamos en el terminal de VS Code (**View → Terminal**; el terminal se abre en la carpeta de la herramienta). Usamos el Python que va dentro de QGIS; en nuestro caso es `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`, aunque el programa de su QGIS puede llamarse de otra forma:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.001s

OK
```

```{figure} ../images/ch07-02-tests-ok.png
:alt: El terminal de VS Code en la carpeta de la herramienta `linereach`: la orden que lanza las pruebas con el Python de QGIS 4.4, diez líneas con `ok` y el resultado `Ran 10 tests in 0.001s` y `OK`
:width: 80%

El terminal de VS Code en la carpeta de la herramienta `linereach`: la orden que lanza las pruebas con el Python de QGIS 4.4, diez líneas con `ok` y el resultado `Ran 10 tests in 0.001s` y `OK`.
```

Ahora hay diez pruebas, y la nueva, `test_class_of_tag`, se ha superado [5]. El tiempo puede ser distinto en su caso. En Windows y Linux, las pruebas se lanzan con el Python con el que está instalado QGIS; en nuestro ordenador no lo hemos comprobado.

Ahora comprobamos el núcleo en la consola de QGIS. Añadimos la carpeta de la herramienta a la lista donde Python busca los módulos, `sys.path`, y tomamos el núcleo directamente de allí:

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
Path(core.__file__).parent == tool_folder
```

```
True
```

`core.__file__` es la ruta del archivo del que Python ha tomado el módulo; su carpeta es la carpeta de la herramienta. `str(tool_folder)` hace falta porque `sys.path` es una lista de cadenas, y `tool_folder` es una ruta `Path` [4].

```python
[core.class_of_tag(tag) for tag in [None, "30 kV", "300000", "132000"]]
```

```
['no tag', 'unreadable', 'other', '02']
```

Las mismas respuestas que en la tabla de arriba.

**En pocas palabras:** una función sin QGIS vive en el núcleo y se comprueba con una prueba en el terminal.

## Pieza 3. El módulo de la capa QGIS

Las dos funciones que necesitan QGIS, `find_by_code` y `nearest_line`, tendrán su propio archivo junto al núcleo. Lo creamos en VS Code:

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | VS Code, lista de archivos de la izquierda | clic derecho en el espacio vacío bajo los archivos → **New File…** | ha aparecido un campo para el nombre del archivo |
| 2 | campo del nombre | escribir `linereach_qgis.py` y pulsar **Enter** | el archivo se ha abierto vacío a la derecha; en la lista está junto a `linereach_core.py` |
| 3 | archivo `linereach_qgis.py` | escribir el texto de abajo | el texto está en el archivo |
| 4 | VS Code | **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux | el punto junto al nombre del archivo en la pestaña ha desaparecido: el archivo está guardado |

Es el **módulo de la capa QGIS**; así lo llamaremos hasta el final del libro. Como el núcleo, solo define funciones y no imprime nada.

```python
"""LineReach QGIS layer: functions that work with QGIS layers and geometries.

A module: it only defines functions, and prints nothing.
The rules that need no map live in the core, linereach_core.py, next to this file.
"""

from qgis.core import QgsFeature, QgsFeatureRequest, QgsGeometry, QgsSpatialIndex, QgsVectorLayer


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


def nearest_line(index: QgsSpatialIndex, geometry: QgsGeometry) -> tuple[float, int]:
    """Distance in metres from geometry to the nearest line of the index, and the id of that line.

    The index must store the geometries of the lines (flag FlagStoreFeatureGeometries),
    and the geometry must be in the same projected CRS as the lines.
    """
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])
```

Repasamos el archivo de arriba abajo.

**La descripción del módulo.** El texto entre comillas triples al principio del archivo es la descripción del módulo: qué contiene y dónde está lo demás.

**La línea `from qgis.core import …`.** En la consola de QGIS, las clases `QgsVectorLayer`, `QgsFeatureRequest` y las demás se conocen desde el primer momento: la propia consola las carga al arrancar. El archivo del módulo no pertenece a la consola. Cuando Python toma un módulo con `import`, ejecuta su archivo desde cero, y allí solo se conoce lo que el propio archivo ha cargado. Sin esta línea, Python se detendría ya en `import linereach_qgis`, con `NameError: name 'QgsVectorLayer' is not defined`: las indicaciones de tipo de la primera línea de una función las lee en el momento en que ejecuta la línea `def`. `qgis.core` es la parte de QGIS con las capas, los objetos y la geometría; de ella tomamos las cinco clases que necesitan las dos funciones.

**`find_by_code`.** Busca en una capa un objeto por su código. Parámetros:

| Parámetro | Qué es | Ejemplo |
|---|---|---|
| `layer` | la capa donde buscamos | la capa de municipios |
| `code_field` | el nombre del campo con el código | `"CODIGO_INE"` |
| `code` | el código | `33033`, Lena |

Dentro hay tres reglas:

1. `if code_field not in layer.fields().names():`: si la capa no tiene ese campo, detenerse y enumerar los campos que sí tiene. `layer.fields().names()` es la lista de los nombres de los campos de la capa.
2. `QgsFeatureRequest().setFilterExpression(…)`: una consulta de los objetos de la capa con una condición en el lenguaje de expresiones de QGIS, como en la ventana **Select by Expression**. La condición sale de una f-string: para el campo `CODIGO_INE` y el código `33033` es `"CODIGO_INE" = 33033` [3]. El nombre del campo va entre comillas dobles: así las expresiones de QGIS distinguen un campo de un texto. `layer.getFeatures(request)` devuelve los objetos que cumplen la condición; `list(…)` los reúne en una lista.
3. `if len(found) != 1:`: si no ha encajado ningún objeto o han encajado varios, detenerse: la función promete exactamente un objeto. Si no, devolverlo, `found[0]`.

**`nearest_line`.** La distancia de una geometría a la línea más cercana y el número de esa línea. Parámetros:

| Parámetro | Qué es |
|---|---|
| `index` | el índice espacial `QgsSpatialIndex` de la capa de líneas, que guarda también las geometrías de las líneas |
| `geometry` | la geometría del edificio, `QgsGeometry`, en el mismo sistema de coordenadas que las líneas |

Dentro hay dos líneas:

1. `index.nearestNeighbor(geometry, 1)`: el índice devuelve el número de la línea más cercana. El índice compara los rectángulos que envuelven las geometrías, no las geometrías mismas, así que en caso de empate puede devolver varios números; el `1` es cuántas líneas más cercanas pedimos.
2. `min([(distancia, número) for line_id in ids])`: para cada número, la distancia real `index.geometry(line_id).distance(geometry)` y el propio número; `min` elige, entre las parejas, la de la distancia más pequeña. La función devuelve esa pareja: `tuple[float, int]`, dos valores, un número decimal y un entero.

La distancia entre geometrías, `distance`, se mide en las unidades del sistema de coordenadas. En EPSG:25830 son metros, por eso importa que los edificios y las líneas estén en un mismo sistema métrico: así lo dice la descripción de la función.

El cálculo de las funciones está copiado palabra por palabra de los scripts. Han cambiado dos cosas, las dos en `nearest_line`. El parámetro `geometry` tiene ahora la indicación de tipo `QgsGeometry`: en el script no la tenía, y en un módulo de la herramienta cada parámetro tiene que tener la suya, para que en la primera línea de la función se vea qué recibe. Y la descripción de la función tiene dos líneas más: sobre la opción del índice y sobre el sistema de coordenadas.

**En pocas palabras:** el módulo de la capa QGIS es un archivo junto al núcleo; carga él mismo las clases de QGIS que necesita y guarda las funciones que necesitan el mapa.

## Pieza 4. El módulo en marcha

La carpeta de la herramienta ya está en la lista `sys.path`, así que el módulo de la capa QGIS se toma igual que el núcleo:

```python
import linereach_qgis
```

```python
Path(linereach_qgis.__file__).parent == tool_folder
```

```
True
```

El módulo se ha tomado de la carpeta de la herramienta. Escribimos su nombre completo, sin abreviar: así en el código se ve enseguida de qué módulo viene cada función.

**La búsqueda del municipio.** Tomamos la capa de municipios y buscamos Lena por su código INE:

```python
municipalities = project.mapLayersByName("municipalities")[0]
```

```python
municipalities.isValid(), municipalities.featureCount()
```

```
(True, 78)
```

```python
lena = linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 33033)
```

```python
lena["CONCEJO"], lena["CODIGO_INE"]
```

```
('LENA', 33033)
```

La capa está cargada, en ella están los 78 municipios de Asturias, y la función ha encontrado Lena. El nombre, en el campo `CONCEJO`, está escrito en mayúsculas: así lo guarda el servicio.

Lo importante aquí no es la respuesta, sino lo que no hemos hecho: no hemos ejecutado el script de búsqueda del municipio. La función ha llegado del módulo. La trampa del `NameError: name 'find_by_code' is not defined` ya no amenaza a ningún código nuevo: quien necesite la función la toma él mismo del módulo.

Vemos cómo se comporta la función con un código que no existe:

```python
linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 99999)
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File "/Users/<name>/linereach/linereach_qgis.py", line 21, in find_by_code
    raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
ValueError: municipalities: 0 features with CODIGO_INE = 99999, expected exactly 1
```

El mensaje de error muestra ahora el archivo del módulo y la línea dentro de él: el error viene de `linereach_qgis.py`, línea 21. Si la función devolviera en silencio una respuesta vacía, el paso siguiente fallaría más adelante con un error incomprensible.

**La línea más cercana.** Tomamos la capa de distancias `buildings_distance` (en ella cada edificio residencial tiene el campo `distance_m`, la distancia a la línea más cercana de la BTN o de OpenStreetMap) y las dos capas de líneas. Antes del paso espacial preguntamos por los sistemas de coordenadas:

```python
buildings = project.mapLayersByName("buildings_distance")[0]
```

```python
lines = {name: project.mapLayersByName("lines_" + name)[0] for name in ["btn", "osm"]}
```

```python
[(layer.name(), layer.crs().authid()) for layer in [buildings, *lines.values()]]
```

```
[('buildings_distance', 'EPSG:25830'), ('lines_btn', 'EPSG:25830'), ('lines_osm', 'EPSG:25830')]
```

Las tres capas están en EPSG:25830, en metros. `*lines.values()` mete las dos capas de líneas del diccionario en la lista, justo detrás de la capa de edificios. Construimos un índice espacial por cada capa de líneas; la opción `FlagStoreFeatureGeometries` le dice al índice que guarde las geometrías de las líneas, y sin él `index.geometry(line_id)` no devolverá nada:

```python
flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
```

```python
index = {name: QgsSpatialIndex(layer.getFeatures(), flags=flags) for name, layer in lines.items()}
```

Primero, un solo edificio a mano, el primero de la capa:

```python
building = next(buildings.getFeatures())
```

```python
[round(linereach_qgis.nearest_line(index[name], building.geometry())[0], 2) for name in index], round(building["distance_m"], 2)
```

```
([62.85, 15.7], 15.7)
```

Hasta la línea más cercana de la BTN hay 62,85 m; hasta la línea más cercana de OpenStreetMap, 15,7 m. La menor de las dos es 15,7 m, y es justo lo que está anotado en el campo `distance_m`. El `[0]` después de la llamada toma el primer valor de la pareja, la distancia; el número de la línea aquí no hace falta.

## Comprobamos el resultado por una segunda vía

Un edificio ha coincidido. Ahora, todos: para cada edificio calculamos la distancia con la función del módulo y la comparamos con el campo `distance_m`, que anotó el script de distancias. Es una comprobación hecha de otra forma: el campo lo calculó el script con su propia copia de la función, y ahora calcula el módulo.

```python
differences = []
```

```python
for f in buildings.getFeatures():
    distance = min(linereach_qgis.nearest_line(index[name], f.geometry())[0] for name in index)
    differences.append(abs(distance - f["distance_m"]))
```

El bucle es una sola celda de tres líneas. Después de la última pulsamos **Enter** otra vez, en la línea vacía.

```python
len(differences), max(differences)
```

```
(4183, 0.004999104114972397)
```

Los 4183 edificios residenciales, y la mayor diferencia es de 0,004999 m, menos de cinco milímetros. ¿De dónde sale? El campo `distance_m` guarda la distancia con dos decimales, es decir, al centímetro. Al redondear al centímetro, un número se desplaza como mucho medio centímetro, 0,005 m. Así que todas las diferencias son el redondeo del campo, no una diferencia en el cálculo:

```python
max(differences) <= 0.005
```

```
True
```

Del mismo modo comprobamos `class_of_tag`, la que se ha mudado al núcleo. En los edificios cuya línea más cercana es de OpenStreetMap, el script de distancias anotó la clase de tensión de esa línea en el campo `voltage_class`. Buscamos la línea de OpenStreetMap más cercana con la función del módulo, tomamos su etiqueta `voltage`, calculamos la clase con la función del núcleo y comparamos:

```python
mismatches = 0
```

```python
osm_buildings = 0
```

```python
for f in buildings.getFeatures():
    if f["line_source"] == "OSM":
        osm_buildings += 1
        line_id = linereach_qgis.nearest_line(index["osm"], f.geometry())[1]
        if core.class_of_tag(lines["osm"].getFeature(line_id)["voltage"]) != f["voltage_class"]:
            mismatches += 1
```

El bucle es una sola celda de seis líneas. Después de la última pulsamos **Enter** otra vez, en la línea vacía.

```python
osm_buildings, mismatches
```

```
(1939, 0)
```

En 1939 edificios la línea más cercana es de OpenStreetMap, y en ninguno la clase ha divergido. El `[1]` después de la llamada toma el segundo valor de la pareja, el número de la línea; `lines["osm"].getFeature(line_id)` saca la propia línea por su número, y `["voltage"]`, su etiqueta.

Las funciones se han mudado y calculan igual que en los scripts.

Falta añadir el archivo nuevo a la descripción de la herramienta. En `README.md`, en la tabla de archivos, después de la fila `linereach_core.py`, añadimos:

```
| `linereach_qgis.py` | the QGIS layer: functions that work with layers and geometry |
```

Guardamos y anotamos lo hecho en el historial: el ciclo de trabajo de git en el terminal de VS Code. Primero, `git status` y `git diff`; después:

```
git add linereach_qgis.py linereach_core.py tests/test_core.py README.md
git commit -m "QGIS layer module; class_of_tag in the core with its test"
git push
```

Los scripts de aprendizaje no los tocamos: son el registro de los pasos dados, y siguen funcionando como antes con sus propias copias de las funciones. Todo el código nuevo de la herramienta toma las funciones solo de los dos módulos.

## Dato curioso

El propio QGIS está organizado igual. Su biblioteca para Python está dividida en módulos: `core`, `gui`, `analysis`, `server`, `processing` y `_3d` [2]. En `core` están las capas, los objetos, la geometría y el dibujo del mapa; en `gui`, lo que vive en la ventana del programa: las herramientas de mapa, la tabla de atributos. Por eso escribimos `from qgis.core import …`: nuestras funciones necesitan capas y geometría, pero no la ventana del programa.

## Secretos del programador

**Una sola pregunta ordena el código.** «¿Necesita QGIS este código?»: según la respuesta, la función va al núcleo o al módulo de la capa QGIS. El núcleo se comprueba con pruebas en fracciones de segundo y sin QGIS; por eso, todo lo que se puede hacer sin QGIS lo hacemos sin él.

**Una función vive en un solo sitio.** En cuanto un segundo archivo necesita una función, su sitio es un módulo, no una copia. Las copias divergen, y el error encontrado en una copia se corrige solo en ella.

**Un módulo carga él mismo todo lo que necesita.** La consola de QGIS carga de antemano las clases de QGIS, pero un módulo tomado con `import` solo ve lo que ha cargado él. Un código que funciona en la consola pero falla desde un módulo con `NameError` casi siempre ha olvidado una línea `import`.

**Indicaciones de tipo en cada parámetro.** `geometry: QgsGeometry` no cambia nada en el cálculo, pero en la primera línea de la función se ve qué hay que pasarle.

## Términos nuevos

| Término | Qué significa |
|---|---|
| módulo de la capa QGIS, `linereach_qgis.py` | archivo de la carpeta de la herramienta con las funciones que necesitan capas y geometría de QGIS |

Los demás nombres de la lección ya habían aparecido y se explican de nuevo en el texto: `sys.path`, `__file__`, `try` y `except`, `from qgis.core import …`, `QgsFeatureRequest`, `QgsSpatialIndex`.

## Si algo falla

**`ModuleNotFoundError: No module named 'linereach_qgis'`**: la carpeta de la herramienta no se ha añadido a `sys.path` o el archivo tiene otro nombre. Comprobamos `tool_folder.exists()` y el nombre del archivo en la lista de VS Code.

**`NameError: name 'QgsVectorLayer' is not defined` en la línea `import linereach_qgis`**: en el módulo falta la línea `from qgis.core import …`, o en ella falta una clase. El mensaje muestra el archivo `linereach_qgis.py` y la línea con `def` donde hizo falta la clase.

**`AttributeError: module 'linereach_core' has no attribute 'class_of_tag'`**: Python recuerda el núcleo cargado antes del cambio. Cerramos QGIS, volvemos a abrir el proyecto y repetimos `sys.path.append` e `import`.

**`NameError: name 'core' is not defined` al llamar a `core.class_of_tag`**: dentro del núcleo, en `class_of_tag`, está escrito `core.voltage_class`; dentro del núcleo, las funciones del núcleo se llaman sin el prefijo `core.`.

**`IndexError: list index out of range` después de `mapLayersByName(...)[0]`**: en el proyecto no hay ninguna capa con ese nombre. Comprobamos que está abierto el proyecto `linereach_lena.qgz` y que en el panel **Layers** están `municipalities`, `buildings_distance`, `lines_btn` y `lines_osm`.

## Sus datos

**Su municipio.** `find_by_code` funciona con cualquier capa en la que el código de cada objeto sea un número entero: basta con pasarle la capa, el nombre del campo con el código y el código. Con un código de letras y cifras, como una referencia catastral, la función, tal como está, no funcionará: en una expresión de QGIS el texto va entre comillas simples, y la función no las pone.

**Sus funciones.** Si ha añadido una función a su script, hágale la misma pregunta: ¿necesita QGIS? Si no, su sitio es el núcleo, junto a una prueba; en caso afirmativo, el módulo de la capa QGIS.

**Sus capas de líneas.** `nearest_line` funciona con cualquier capa de líneas en un sistema de coordenadas métrico: por ejemplo, con los datos de la distribuidora. Basta con construir sobre ella un índice con la opción `FlagStoreFeatureGeometries`.

## Tres preguntas para pensar

1. ¿Por qué `class_of_tag` se ha ido al núcleo y `find_by_code` al módulo de la capa QGIS?

:::{dropdown} Respuesta
`class_of_tag` solo trabaja con el texto de la etiqueta y con funciones del núcleo; no necesita QGIS, y en el núcleo se puede comprobar con pruebas sin QGIS. `find_by_code` trabaja con una capa, una consulta y un objeto de QGIS: sin QGIS no puede funcionar.
:::

2. ¿Por qué el módulo de la capa QGIS necesita la línea `from qgis.core import …`, si en la consola esas mismas clases se conocen sin ella?

:::{dropdown} Respuesta
La consola carga ella misma las clases de QGIS al arrancar, pero el módulo no le pertenece. Con `import`, Python ejecuta el archivo del módulo desde cero, y en él solo se conoce lo que el propio archivo ha cargado.
:::

3. La diferencia entre la función del módulo y el campo `distance_m` es de 0,004999 m. ¿Por qué no es un error?

:::{dropdown} Respuesta
El campo guarda la distancia al centímetro. Redondear al centímetro desplaza un número como mucho medio centímetro, 0,005 m. La diferencia es menor que eso: es el redondeo del campo, y el cálculo es el mismo.
:::

## Tres ejercicios

1. Busque con la función del módulo de la capa QGIS el municipio con el código INE 33044 y muestre su nombre del campo `CONCEJO`.

:::{dropdown} Respuesta
```python
linereach_qgis.find_by_code(municipalities, "CODIGO_INE", 33044)["CONCEJO"]
```

```
'OVIEDO'
```
:::

2. ¿Qué clase de la BTN tienen las etiquetas `"20000;20000"` y `"110000"`? Primero según la regla, después con la función del núcleo.

:::{dropdown} Respuesta
`"20000;20000"` son dos circuitos de 20 kV; el mayor es 20 kV, por debajo de 100 kV: `"01"`. `"110000"` son 110 kV, entre 100 y 150 kV: `"02"`.

```python
core.class_of_tag("20000;20000"), core.class_of_tag("110000")
```

```
('01', '02')
```
:::

3. ¿Cuántos edificios residenciales de la capa de distancias están a menos de 10 m de una línea? Cuéntelos con una lista con condición.

:::{dropdown} Respuesta
```python
len([f for f in buildings.getFeatures() if f["distance_m"] < 10])
```

```
53
```

53 edificios residenciales. Es una cifra exploratoria de Lena.
:::

## Notas y fuentes

1. LineReach, pliego de condiciones `docs/SPEC.md`, apartado 8 (dos capas de código: el núcleo sin QGIS y la capa de QGIS), y plan de versiones `docs/ROADMAP.md`, versión 0.2. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Python API 4.4, índice: módulos `core`, `gui`, `analysis`, `server`, `processing`, `_3d`. <https://qgis.github.io/pyqgis-api-docs-builder/4.4/> (consultado el 24.12.2026).
3. QGIS Python API 4.4: `QgsFeatureRequest` <https://qgis.org/pyqgis/4.4/core/QgsFeatureRequest.html> ; `QgsSpatialIndex` <https://qgis.org/pyqgis/4.4/core/QgsSpatialIndex.html> ; `QgsGeometry` <https://qgis.org/pyqgis/4.4/core/QgsGeometry.html>
4. Python 3.12: `sys.path` <https://docs.python.org/3.12/library/sys.html#sys.path> ; la instrucción `try` <https://docs.python.org/3.12/reference/compound_stmts.html#the-try-statement>
5. Python 3.12, módulo `unittest`. <https://docs.python.org/3.12/library/unittest.html>
6. Las respuestas las obtuvimos el 24.12.2026: la consola, en QGIS 4.4.0 (macOS) con las capas del proyecto (catastro, edición del 21.08.2026; líneas BTN, edición del 26.06.2026; líneas de OpenStreetMap, datos hasta el 13.12.2026; capa de municipios del servicio IDEAS); las pruebas, con Python 3.12.11 de QGIS 4.4.0 en el terminal de VS Code.
