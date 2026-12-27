---
title: "Las clases de tensión en dos mapas"
---

## Dónde lo dejamos

Los tres mapas de líneas de Lena están comparados cada uno con los otros dos, en seis direcciones. Los que mejor coinciden son la BTN y OpenStreetMap: en el 86,9 % de la longitud de las líneas de la BTN hay una línea de OpenStreetMap a no más de 10 metros, y en sentido contrario, en el 84,4 %. Esta comparación la hace el script de comparación de mapas, `scripts/05_06_compare_lines.py`.

Pero es una sola cifra para todas las líneas a la vez, desde la línea de pueblo sobre postes hasta la línea de transporte de 400 kV. Y son redes distintas: apoyos distintos, anchuras distintas, gente distinta que las dibuja. La coincidencia puede depender mucho de la clase de tensión. Hoy dividimos la comparación por clases.

Para eso, los dos mapas tienen que hablar de la tensión en el mismo idioma. En la BTN, la tensión está anotada con un código de clase en el campo `tensi_0710`:

| Código | Clase de tensión |
|---|---|
| `01` | menos de 100 kV |
| `02` | 100–150 kV |
| `03` | 220 kV |
| `04` | 400 kV |

En OpenStreetMap, como texto en el campo `voltage`, en voltios: `"220000"`, y si en los apoyos hay varios circuitos, separados por punto y coma: `"30000;12000"`. Este texto lo convierte en kilovoltios la función `parse_voltage` del núcleo del proyecto, `scripts/linereach_core.py`.

Los archivos y las capas de la lección:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo `linereach_lena` |
| `output/lines.gpkg` | **archivo de líneas** | las líneas de la zona, una capa por fuente |
| capas `lines_btn`, `lines_osm` | **capa de líneas BTN**, **capa de líneas OSM** | las líneas de los dos mapas en la zona de 1 km |
| `scripts/linereach_core.py` | **núcleo** | nuestras reglas en Python puro; hoy cambia en él `parse_voltage` y aparece `voltage_class` |
| `scripts/05_06_compare_lines.py` | **script de comparación de mapas** | hoy aparece en él la comparación por clases |

## Preparación: dos capas

Abrimos el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**) (las respuestas de esta lección son las nuestras [6]):

```python
[layer.name() for layer in QgsProject.instance().mapLayers().values()]
```

```
['boundary', 'lines_btn', 'lines_ideas', 'lines_osm', 'municipalities', 'zone_1km', 'zone_20km']
```

Nos hacen falta `lines_btn` y `lines_osm`. Si falta alguna, ejecutamos el script que la hace y guardamos el proyecto.

```python
lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]
```

```python
lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]
```

```python
[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]
```

```
[('lines_btn', 57, 'EPSG:25830'), ('lines_osm', 132, 'EPSG:25830')]
```

## Qué queremos saber

Hasta qué punto coinciden la BTN y OpenStreetMap dentro de cada clase de tensión.

Para calcularlo, hay que saber en cada punto la clase de su línea. Los puntos de la BTN ya tienen la clase: es el código del campo `tensi_0710`. Los puntos de OpenStreetMap solo tienen el texto de la tensión en voltios. Así que hace falta una traducción: texto → kilovoltios → código de clase de la BTN.

En este camino hay tres sitios donde uno se puede equivocar, y una pieza para cada uno:

1. **Qué cuenta como línea.** En OpenStreetMap se dibujan dentro de las subestaciones conductores que no son líneas eléctricas. Hay que dejarlos fuera de la comparación.
2. **Varios circuitos.** Si en los apoyos hay dos circuitos, la línea pertenece a la clase de la tensión más alta. La función tiene que tomar el valor mayor, no el primero.
3. **Un texto ilegible.** Quien mapea puede escribir en `voltage` cualquier cosa. Esos valores hay que encontrarlos y mostrarlos, no perderlos en silencio.

La habilidad nueva de la lección: llevar dos mapas a un mismo idioma de clases y dividir la comparación por clases. El código nuevo está en dos capas: la traducción de la tensión a clase pertenece al núcleo, en Python puro; el reparto de las distancias por clases, a la capa de QGIS, en el script de comparación de mapas.

La comprobación de la lección: la suma de los puntos por clases es igual al número de todos los puntos, y la longitud de cada clase de la BTN calculada con los puntos coincide con la calculada con las propias líneas.

## Datos de partida

No hay datos nuevos: trabajamos con la capa de líneas BTN (edición del 26.06.2026) y la capa de líneas OSM (datos hasta el 13.12.2026) del archivo de líneas, las dos en EPSG:25830. Las atribuciones de las fuentes: «Obra derivada de BTN 2026 CC-BY 4.0 ign.es»; «© OpenStreetMap contributors», <https://www.openstreetmap.org/copyright>.

## La idea de la lección

```text
OSM point                      BTN point
voltage "30000;12000"          tensi_0710 "01"
   | parse_voltage
   v
30.0 kV
   | voltage_class
   v
"01"  ------------------- same language -------------------  "01"
```

A la izquierda, un punto de OpenStreetMap: el texto de su tensión pasa por dos funciones del núcleo y se convierte en un código de clase. A la derecha, un punto de la BTN: ya tiene el código. Cuando los dos puntos hablan el mismo idioma, las distancias se pueden repartir por clases.

## Pieza 1. Los conductores de las subestaciones: comprobamos la entrada

En OpenStreetMap, las líneas con la etiqueta `power=line` pueden llevar además la clave `line`: el valor `busbar` es una barra colectora, y `bay`, una posición, que une el circuito que entra con las barras colectoras [3]. Lo uno y lo otro son conductores dentro de una subestación, no líneas entre apoyos. Para el LineReach study anotamos que esos conductores no los tomamos, y que su número lo damos en el informe [5]. La anotación está en el diario de registro del estudio: es el archivo `docs/OSF-LOG.md` del repositorio de LineReach, y lo llevamos nosotros para nuestro estudio registrado. Quien repite el trabajo con sus propios datos, sin un estudio registrado, no necesita llevarlo.

¿Dónde buscar esa clave? Las etiquetas que no tienen un campo propio en la capa están en el campo `other_tags` como un solo texto. El script de líneas OSM copió `power` y `voltage` a campos propios, pero en `other_tags` también se quedaron. Miramos una línea:

```python
lines_osm.getFeature(2)["other_tags"]
```

```
'"cables"=>"3","circuits"=>"1","frequency"=>"50","power"=>"line","voltage"=>"132000"'
```

`getFeature(2)` toma un objeto de la capa por su número. Cada etiqueta está escrita como `"clave"=>"valor"`. Así que en una línea con la clave `line` este texto tendrá el trozo `"line"=>`. Contamos esas líneas:

```python
len([feature for feature in lines_osm.getFeatures() if '"line"=>' in (feature["other_tags"] or "")])
```

```
0
```

Ni una. Dos detalles de la línea:

| Parte | Qué hace |
|---|---|
| `'"line"=>' in texto` | si ese trozo está dentro del texto: `True` o `False` |
| `(feature["other_tags"] or "")` | si el campo está vacío (`None`), tomamos un texto vacío: a `None` no se le puede preguntar con `in` |

En la capa de líneas OSM de Lena no hay ni barras colectoras ni posiciones: no hay nada que quitar, y la capa no cambia. Conviene recordar que esto es una comprobación de la entrada, no una exclusión ya hecha. No tenemos código que quite esas líneas por su cuenta: el script de líneas OSM no las descarta, y la herramienta calcula con las capas de líneas que se le dan. Por eso, para otro municipio, esta cuenta se repite antes de la comparación. Si no es cero, esas líneas se quitan de la capa, y su número se da en el informe; cómo hacerlo se muestra más abajo, en el apartado sobre los datos propios.

**En pocas palabras:** los conductores de las subestaciones en OpenStreetMap llevan la clave `line`; en Lena hay 0, y en otro municipio esta cuenta se repite antes de la comparación.

## Pieza 2. Dos circuitos: tomamos el mayor

Importamos el núcleo: le mostramos a la consola la carpeta `scripts` y cargamos el módulo:

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

Cómo trabaja ahora `parse_voltage` con dos circuitos:

```python
core.parse_voltage("30000;12000")
```

```
30.0
```

```python
core.parse_voltage("12000;30000")
```

```
12.0
```

La misma línea, los mismos dos circuitos, pero en el segundo caso hemos obtenido 12 kV. La función toma el primer valor, porque según la regla de OpenStreetMap el mayor se escribe primero [4]. Pero la regla la cumple una persona, y si quien mapea se equivoca en el orden, una línea de 30 kV irá a una clase menor. Es más seguro no depender del orden y tomar el mayor.

Vemos paso a paso cómo hacerlo:

```python
"12000;30000".split(";")
```

```
['12000', '30000']
```

`split(";")` corta el texto por el punto y coma: obtenemos una lista de trozos.

```python
[int(part) for part in "12000;30000".split(";")]
```

```
[12000, 30000]
```

Cada trozo lo convertimos en un número entero: una lista de números.

```python
max([int(part) for part in "12000;30000".split(";")])
```

```
30000
```

`max` toma el mayor. El orden ya no importa.

```text
"12000;30000" --split(";")--> ["12000", "30000"] --int()--> [12000, 30000] --max--> 30000 --/1000--> 30.0
```

Ahora corregimos el propio núcleo. Abrimos `scripts/linereach_core.py` en el editor de la consola (**Open Script…**), buscamos la función `parse_voltage` y la sustituimos entera por la nueva. Justo después escribimos una segunda función, `voltage_class`, de la que hablamos en la pieza 4. En el comentario sobre las fuentes, arriba del archivo, después de la línea sobre la etiqueta `voltage`, añadimos una línea sobre la fuente de las clases. Guardamos el archivo (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux).

```python
# Voltage classes: BTN specification, class 0710 L, field TENSI_0710 (IGN).
```

```python
def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';'.
    The highest voltage is taken, in whatever order the parts are written.
    Stops with ValueError if a part is not a whole number of volts.
    """
    parts = voltage_tag.split(";")
    return max([int(part) for part in parts]) / 1000


def voltage_class(voltage_kv: float) -> str | None:
    """BTN voltage class (field TENSI_0710) of a voltage in kV.

    BTN specification, class 0710 L: 01 below 100 kV, 02 from 100 to 150 kV,
    03 220 kV, 04 400 kV. None for a voltage that fits no class.
    """
    if voltage_kv < 100:
        return "01"
    elif voltage_kv <= 150:
        return "02"
    elif voltage_kv == 220:
        return "03"
    elif voltage_kv == 400:
        return "04"
    else:
        return None
```

El archivo está guardado, pero la consola no lo sabe:

```python
core.parse_voltage("12000;30000")
```

```
12.0
```

Todavía 12. Python leyó el módulo una sola vez, al hacer `import`, y guarda en memoria la versión antigua. Para que lea el archivo de nuevo hace falta el ya conocido `importlib.reload`:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../linereach_lena/scripts/linereach_core.py'>
```

La ruta de la respuesta será la suya. Ahora probamos tres etiquetas:

```python
core.parse_voltage("12000;30000"), core.parse_voltage("30000;12000"), core.parse_voltage("220000")
```

```
(30.0, 30.0, 220.0)
```

En cualquier orden, 30 kV, y una línea con un solo circuito funciona como antes.

**En pocas palabras:** `parse_voltage` toma ahora el mayor de todos los valores de la etiqueta; después de corregir el archivo del núcleo, el módulo se vuelve a leer con `importlib.reload(core)`.

## Pieza 3. Un texto ilegible: encontrarlo y mostrarlo

¿Qué pasa si en la etiqueta no hay un número?

```python
core.parse_voltage("medium")
```

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../linereach_lena/scripts/linereach_core.py", line 76, in parse_voltage
    return max([int(part) for part in parts]) / 1000
                ^^^^^^^^^
ValueError: invalid literal for int() with base 10: 'medium'
```

La función se detiene: `int` no puede hacer un número con la palabra `medium`. Y está bien. El núcleo no debe inventarse una tensión en silencio. Pero quien llama al núcleo para todas las líneas no debe detenerse en la primera línea así, sino reunir todos los valores ilegibles y mostrarlos.

Para eso tenemos el par ya conocido `try` y `except`: «inténtalo; si ocurre tal error, haz esto otro»:

```python
unreadable = []
```

```python
for feature in lines_osm.getFeatures():
    voltage_tag = feature["voltage"]
    if voltage_tag:
        try:
            core.parse_voltage(voltage_tag)
        except ValueError:
            unreadable.append(voltage_tag)
```

El bucle se pega entero en la consola; después de la última línea pulsamos **Enter** otra vez, en una línea vacía.

| Línea | Qué hace |
|---|---|
| `if voltage_tag:` | la etiqueta no está vacía; las líneas sin etiqueta no entran aquí |
| `try:` | intentamos ejecutar lo que hay debajo |
| `core.parse_voltage(voltage_tag)` | la conversión de la etiqueta a kilovoltios |
| `except ValueError:` | si la conversión se ha detenido con `ValueError` |
| `unreadable.append(voltage_tag)` | guardamos esa etiqueta y seguimos |

```python
unreadable
```

```
[]
```

Una lista vacía: todas las etiquetas de la capa de líneas OSM de Lena se leen. En otro municipio la lista puede no estar vacía, y entonces veremos cada uno de esos valores.

**En pocas palabras:** `try` / `except ValueError` atrapa la parada de la función en un valor y deja seguir adelante; las etiquetas ilegibles se reúnen en una lista.

## Pieza 4. Un mismo idioma: el código de clase

La función nueva del núcleo, `voltage_class`, convierte los kilovoltios en el código de clase de la BTN. Es la misma regla de la tabla de clases de la BTN [1], escrita con `if` y `elif`:

```text
voltage_kv < 100          -> "01"
voltage_kv <= 150         -> "02"     (from 100 to 150 kV)
voltage_kv == 220         -> "03"
voltage_kv == 400         -> "04"
anything else (e.g. 300)  -> None     (fits no class of BTN)
```

La probamos con las tensiones que hay en la capa de líneas OSM y con una que no está en la tabla de la BTN:

```python
[core.voltage_class(kv) for kv in [3, 12, 45, 132, 220, 400, 300]]
```

```
['01', '01', '01', '02', '03', '04', None]
```

Todo según la tabla, y 300 kV recibe `None`: la BTN no tiene esa clase, y no fingimos que la tiene.

Ahora reunimos todo el camino, de la etiqueta a la clase, en una función de la consola, `class_of_tag`. No está en el núcleo, porque decide qué hacer con las etiquetas vacías e ilegibles, y eso ya es trabajar con los datos de la capa:

```python
def class_of_tag(voltage_tag):
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code
```

| Respuesta | Cuándo |
|---|---|
| `"01"`…`"04"` | la tensión se ha leído y ha caído en una clase de la BTN |
| `"no tag"` | no hay etiqueta |
| `"unreadable"` | hay etiqueta, pero no se lee |
| `"other"` | la tensión se ha leído, pero no cae en las clases de la BTN |

```python
class_of_tag("132000"), class_of_tag(None), class_of_tag("medium"), class_of_tag("300000")
```

```
('02', 'no tag', 'unreadable', 'other')
```

Los cuatro casos. Contamos las líneas de OpenStreetMap por clases:

```python
osm_line_classes = {}
```

```python
for feature in lines_osm.getFeatures():
    code = class_of_tag(feature["voltage"])
    osm_line_classes[code] = osm_line_classes.get(code, 0) + 1
```

```python
osm_line_classes
```

```
{'no tag': 39, '02': 8, '03': 5, '01': 75, '04': 5}
```

Y las líneas de la BTN, que ya tienen la clase hecha:

```python
btn_line_classes = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    btn_line_classes[code] = btn_line_classes.get(code, 0) + 1
```

```python
btn_line_classes
```

```
{'01': 43, '03': 3, '02': 6, '04': 5}
```

Los dos mapas hablan ahora el mismo idioma, salvo 39 líneas de OpenStreetMap sin etiqueta: su clase es desconocida, y las mantenemos como un grupo aparte.

**En pocas palabras:** `voltage_class`, en el núcleo, convierte los kilovoltios en el código de clase de la BTN; `class_of_tag`, en la consola, recorre todo el camino del texto de la etiqueta al código y nombra los casos en los que no hay clase.

## Pieza 5. Las distancias por clases

Los puntos cada 5 metros los pone `native:pointsalonglines` [2]. Cada punto recibe todos los campos de su línea, así que el punto de la BTN tiene `tensi_0710`, y el de OpenStreetMap, `voltage`:

```python
points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]
```

```python
points_btn.fields().names()
```

```
['fid', 'id', 'nombre', 'tensi_0710', 'id_bic', 'id_bicca', 'id_ng', 'prioridad', 'f_alta', 'etiqueta', 'distance', 'angle']
```

El campo `tensi_0710` está en su sitio. A los campos de la línea, la herramienta ha añadido los suyos: `distance`, a cuántos metros del comienzo de la línea, y `angle`, la dirección de la línea en ese punto.

Las mismas dos funciones que en el script de comparación de mapas: las distancias más cortas con el índice espacial y la proporción dentro de un límite:

```python
def nearest_distances(points_layer, lines_layer):
    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
    distances = []
    for point in points_layer.getFeatures():
        ids = index.nearestNeighbor(point.geometry(), 1)
        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))
    return distances
```

```python
def share_within(distances, limit):
    near = [d for d in distances if d <= limit]
    return len(near) / len(distances)
```

`nearest_distances` construye un catálogo de cajas alrededor de las líneas y responde, para cada punto, con la distancia a la línea más cercana; `share_within`, con la proporción de distancias que no superan un límite.

Las distancias en los dos sentidos:

```python
btn_to_osm = nearest_distances(points_btn, lines_osm)
```

```python
osm_to_btn = nearest_distances(points_osm, lines_btn)
```

Y las clases de los puntos, en el mismo orden en que la función ha recorrido los puntos:

```python
btn_codes = [point["tensi_0710"] for point in points_btn.getFeatures()]
```

```python
osm_codes = [class_of_tag(point["voltage"]) for point in points_osm.getFeatures()]
```

Ahora tenemos, para cada mapa, dos listas de la misma longitud: las distancias y las clases. La primera distancia pertenece al primer punto, y la primera clase, también. Comprobamos que las longitudes coinciden:

```python
len(btn_to_osm), len(btn_codes), len(osm_to_btn), len(osm_codes)
```

```
(44396, 44396, 46258, 46258)
```

```python
btn_codes[0], btn_to_osm[0]
```

```
('01', 33.10699808435468)
```

El primer punto de la BTN: clase `01`, a 33,1 metros de la línea de OpenStreetMap más cercana.

Dos listas se recorren cómodamente por parejas. Lo hace `zip`: toma un elemento de cada lista y los junta en una pareja, como los dientes de una cremallera:

```python
list(zip(btn_codes, btn_to_osm))[:2]
```

```
[('01', 33.10699808435468), ('01', 28.533175172674913)]
```

Ahora repartimos las distancias por clases. La función:

```python
def split_by_class(distances, codes):
    groups = {}
    for distance, code in zip(distances, codes):
        if code not in groups:
            groups[code] = []
        groups[code].append(distance)
    return groups
```

| Línea | Qué hace |
|---|---|
| `groups = {}` | un diccionario: clase → lista de las distancias de sus puntos |
| `for distance, code in zip(distances, codes):` | vamos por parejas: la distancia del punto y su clase |
| `if code not in groups:` | esa clase todavía no está en el diccionario |
| `groups[code] = []` | creamos para ella una lista vacía |
| `groups[code].append(distance)` | ponemos la distancia en la lista de su clase |

```python
btn_groups = split_by_class(btn_to_osm, btn_codes)
```

```python
sorted(btn_groups)
```

```
['01', '02', '03', '04']
```

Cuatro clases. Imprimimos las proporciones:

```python
for code in sorted(btn_groups):
    km = len(btn_groups[code]) * 5 / 1000
    print(f"BTN -> OSM  class {code:10} {km:6.1f} km   within 5 m {share_within(btn_groups[code], 5):.1%}   within 10 m {share_within(btn_groups[code], 10):.1%}")
```

```
BTN -> OSM  class 01          127.0 km   within 5 m 74.4%   within 10 m 78.0%
BTN -> OSM  class 02            4.8 km   within 5 m 80.4%   within 10 m 89.7%
BTN -> OSM  class 03           32.0 km   within 5 m 93.9%   within 10 m 98.6%
BTN -> OSM  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
```

`{km:6.1f}` es un número de 6 caracteres de ancho con una cifra decimal, para que los kilómetros queden en una columna alineada.

Y en sentido contrario:

```python
osm_groups = split_by_class(osm_to_btn, osm_codes)
```

```python
for code in sorted(osm_groups):
    km = len(osm_groups[code]) * 5 / 1000
    print(f"OSM -> BTN  class {code:10} {km:6.1f} km   within 5 m {share_within(osm_groups[code], 5):.1%}   within 10 m {share_within(osm_groups[code], 10):.1%}")
```

```
OSM -> BTN  class 01          116.6 km   within 5 m 76.2%   within 10 m 80.4%
OSM -> BTN  class 02            2.7 km   within 5 m 69.0%   within 10 m 86.4%
OSM -> BTN  class 03           31.6 km   within 5 m 94.3%   within 10 m 98.8%
OSM -> BTN  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
OSM -> BTN  class no tag       22.2 km   within 5 m 40.3%   within 10 m 44.7%
```

Lo resumimos:

| Clase | BTN → OSM, ≤ 10 m | OSM → BTN, ≤ 10 m | Longitud BTN | Longitud OSM |
|---|---|---|---|---|
| 01, menos de 100 kV | 78,0 % | 80,4 % | 127,0 km | 116,6 km |
| 02, 100–150 kV | 89,7 % | 86,4 % | 4,8 km | 2,7 km |
| 03, 220 kV | 98,6 % | 98,8 % | 32,0 km | 31,6 km |
| 04, 400 kV | 99,6 % | 99,6 % | 58,1 km | 58,1 km |
| sin etiqueta | — | 44,7 % | — | 22,2 km |

Qué se ve:

- **Las líneas de transporte de 220 y 400 kV son casi iguales en los dos mapas**: del 98,6 al 99,6 % a 10 metros o menos en los dos sentidos, y las longitudes casi coinciden.
- **Las que no coinciden son las líneas de menos de 100 kV**: el 78–80 %. Y son más de la mitad de toda la longitud, y son las líneas que pasan junto a los pueblos.
- **Las líneas de OpenStreetMap sin etiqueta de tensión son las que peor coinciden con la BTN**: el 44,7 %. Más de la mitad de su longitud no está en la BTN. Qué líneas son no se puede decir con las cifras; es una pregunta para comprobar en la ortofoto.
- **La clase 02 es pequeña**: 4,8 y 2,7 km. Con longitudes así, la proporción cambia con una sola línea, y no conviene leerla como una tendencia.

Y una salvedad sobre esta tabla. Hemos contado una pareja si cerca hay cualquier línea del otro mapa, sea de la clase que sea. Donde una línea de 30 kV va por el mismo pasillo que una de 400 kV, un punto de la línea de 30 kV de un mapa puede encontrar pareja en la línea de 400 kV del otro, aunque allí no esté su propia línea de 30 kV. Por eso la coincidencia de la clase 01 puede estar sobrestimada. Cuánto, no lo hemos calculado para Lena; cómo comprobarlo se explica más abajo, en el apartado sobre los datos propios.

La cifra general del 86,9 % se formaba con partes muy distintas. Para las líneas de transporte, los mapas son intercambiables; para las de distribución, no. Son cifras exploratorias de Lena: según el plan del LineReach study, no cuentan como prueba [5].

**En pocas palabras:** `zip` recorre dos listas por parejas; `split_by_class` reparte las distancias según la clase de los puntos; la coincidencia de los mapas depende mucho de la clase.

## Comprobamos el resultado por una segunda vía

**No se ha perdido ningún punto.** La suma de los puntos de todas las clases tiene que ser igual al número de todos los puntos:

```python
sum(len(btn_groups[code]) for code in btn_groups) == len(btn_to_osm)
```

```
True
```

**La longitud de una clase, con las propias líneas.** Con los puntos, la clase 01 de la BTN mide 127,0 km. Calculamos lo mismo con las líneas, sin puntos:

```python
btn_km = {}
```

```python
for feature in lines_btn.getFeatures():
    code = feature["tensi_0710"]
    btn_km[code] = btn_km.get(code, 0) + feature.geometry().length() / 1000
```

```python
{code: round(btn_km[code], 1) for code in sorted(btn_km)}
```

```
{'01': 126.9, '02': 4.8, '03': 32.0, '04': 58.1}
```

126,9 frente a 127,0 km; las demás clases coinciden hasta las décimas. La diferencia se acumula en los extremos de las líneas: con los puntos, cada una de las 43 líneas de la clase 01 recibe su longitud con una precisión de un paso de 5 metros.

## Al script de comparación de mapas

Añadimos al script de comparación de mapas, `scripts/05_06_compare_lines.py`, un apartado por clases. Qué cambia:

- **El núcleo está importado:** `import linereach_core as core`. El script está en la misma carpeta `scripts` que el núcleo, así que la línea con `sys.path` no hace falta en el script.
- **Dos funciones:** `class_of_tag` y `split_by_class`, iguales que en la consola, con anotaciones de tipo y descripción.
- **Las clases de los puntos:** el diccionario `codes`, la lista de clases de los puntos de la BTN y de los puntos de OpenStreetMap.
- **Un apartado nuevo en lo que se imprime:** para BTN → OSM y OSM → BTN, una línea por clase.

Abrimos el script de comparación de mapas en el editor y lo dejamos así (las partes nuevas son las funciones después de `share_within`, el diccionario `codes` y el último bucle):

```python
# Do the three maps of power lines agree? For each map, the share of its length
# that has a line of another map within 5 m and within 10 m, inside the 1 km zone;
# for BTN and OpenStreetMap also by voltage class.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layers lines_btn, lines_osm and lines_ideas in the project.
# Data: Obra derivada de BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright;
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)

import processing
from qgis.core import QgsProject, QgsSpatialIndex, QgsVectorLayer

import linereach_core as core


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


def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none."""
    if not voltage_tag:
        return "no tag"
    try:
        code = core.voltage_class(core.parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code


def split_by_class(distances: list[float], codes: list[str]) -> dict[str, list[float]]:
    """The distances grouped by the class of their point; both lists in the same order."""
    groups = {}
    for distance, code in zip(distances, codes):
        if code not in groups:
            groups[code] = []
        groups[code].append(distance)
    return groups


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

codes = {
    "BTN": [point["tensi_0710"] for point in points["BTN"].getFeatures()],
    "OSM": [class_of_tag(point["voltage"]) for point in points["OSM"].getFeatures()],
}

print("share of the length of the first map that has a line of the second map nearby:")
for key in results:
    shares = [share_within(results[key], limit) for limit in tolerances_m]
    far_km = len([d for d in results[key] if d > max(tolerances_m)]) * step_m / 1000
    print(f"  {key:14} within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}   beyond {max(tolerances_m)} m {far_km:.1f} km")

print("by voltage class (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):")
for name, other in [("BTN", "OSM"), ("OSM", "BTN")]:
    groups = split_by_class(results[f"{name} -> {other}"], codes[name])
    for code in sorted(groups):
        shares = [share_within(groups[code], limit) for limit in tolerances_m]
        km = len(groups[code]) * step_m / 1000
        print(f"  {name} -> {other}  class {code:10} {km:6.1f} km   within {tolerances_m[0]} m {shares[0]:.1%}   within {tolerances_m[1]} m {shares[1]:.1%}")
```

Lo nuevo del script, línea a línea:

| Línea | Qué hace |
|---|---|
| `import linereach_core as core` | importamos el núcleo, que ahora tiene `voltage_class` |
| `def class_of_tag(...) -> str:` | la función recibe el texto de la etiqueta o `None` y siempre responde con un texto |
| `codes = {"BTN": [...], "OSM": [...]}` | las clases de los puntos de cada mapa, en el orden en que van los puntos |
| `for name, other in [("BTN", "OSM"), ("OSM", "BTN")]:` | por clases solo calculamos los dos mapas que tienen clases; IDEAS no tiene tensión |
| `groups = split_by_class(results[...], codes[name])` | las distancias de la dirección que toca, repartidas según la clase de los puntos |

Guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y pulsamos **Run Script**. Al cabo de un rato:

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
by voltage class (BTN codes: 01 below 100 kV, 02 100-150 kV, 03 220 kV, 04 400 kV):
  BTN -> OSM  class 01          127.0 km   within 5 m 74.4%   within 10 m 78.0%
  BTN -> OSM  class 02            4.8 km   within 5 m 80.4%   within 10 m 89.7%
  BTN -> OSM  class 03           32.0 km   within 5 m 93.9%   within 10 m 98.6%
  BTN -> OSM  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
  OSM -> BTN  class 01          116.6 km   within 5 m 76.2%   within 10 m 80.4%
  OSM -> BTN  class 02            2.7 km   within 5 m 69.0%   within 10 m 86.4%
  OSM -> BTN  class 03           31.6 km   within 5 m 94.3%   within 10 m 98.8%
  OSM -> BTN  class 04           58.1 km   within 5 m 96.3%   within 10 m 99.6%
  OSM -> BTN  class no tag       22.2 km   within 5 m 40.3%   within 10 m 44.7%
```

La primera parte es la misma que antes; la segunda es lo que hemos calculado hoy en la consola.

## Dato curioso

En los mismos apoyos pueden ir varios circuitos de distinta tensión. OpenStreetMap escribe sus tensiones en una sola etiqueta separadas por punto y coma [4], y en nuestra capa se ve que quienes mapean escriben además el número de circuitos en una clave aparte: la línea número 2 tiene en `other_tags` `"circuits"=>"1"`. En la BTN, en cambio, una línea es un código de clase. Por eso «una línea» no siempre es lo mismo en los dos mapas: donde OpenStreetMap tiene la etiqueta `"30000;12000"`, en los apoyos hay dos circuitos, y la línea tiene una sola clase, la de la tensión más alta.

## Secretos del programador

**No dependemos del orden si podemos prescindir de él.** La regla «el mayor primero» la cumplen personas, y `max` lo cumple Python. Un código que toma el mayor por su cuenta no se equivoca, ni siquiera cuando se ha equivocado quien mapea.

**El núcleo se detiene, quien llama decide.** `parse_voltage` se detiene con toda honradez ante la palabra `medium`. La decisión «no detenerse, sino reunir en una lista» la toma el código que recorre toda la capa, con `try` / `except`. Así la regla sigue siendo estricta, y el informe, completo.

**Antes de `zip`, la longitud de las dos listas.** `zip` se detiene en silencio al final de la lista más corta. Si las listas tienen longitudes distintas, una parte de los datos desaparece sin ningún error. Por eso, antes de `zip`, `len` de las dos.

**Después de corregir un módulo, `reload`.** La consola guarda en memoria la versión del módulo que leyó al hacer `import`. Mientras no se ejecute `importlib.reload`, la corrección del archivo no tiene efecto en la consola.

## Términos nuevos

| Término | Qué significa |
|---|---|
| clase de tensión | un grupo de líneas según su tensión; en la BTN, los códigos 01–04 |
| circuito (de una línea) | una línea trifásica sobre los apoyos; en los mismos apoyos puede haber varios |
| barra colectora, posición (`line=busbar`, `line=bay`) | conductores dentro de una subestación, no líneas entre apoyos |
| `zip(lista1, lista2)` | recorrer dos listas por parejas: el primero con el primero, el segundo con el segundo |
| `getFeature(número)` | un objeto de la capa por su número |
| `texto in otro_texto` | si el primer texto está dentro del segundo: `True` o `False` |

## Si algo falla

**Después de corregir el núcleo, `parse_voltage("12000;30000")` sigue respondiendo `12.0`.** La consola trabaja con la versión antigua del módulo. Ejecutamos `import importlib` e `importlib.reload(core)`. Si aun así sale `12.0`, el archivo del núcleo no está guardado: lo guardamos en el editor (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y repetimos `importlib.reload(core)`.

**`ValueError: invalid literal for int() with base 10: 'medium'`** al llamar a `core.parse_voltage`. En la etiqueta no hay un número. No es un error del núcleo, sino una señal: esa etiqueta hay que mostrarla en el informe. Llamamos al núcleo dentro de `try` / `except ValueError`, como en la pieza 3.

**Hay menos clases de las esperadas, y no hay error.** Si las listas de distancias y de clases tienen longitudes distintas, `zip` toma tantas parejas como elementos tiene la más corta:

```python
len(list(zip([1, 2, 3], ["a", "b"])))
```

```
2
```

El tercer elemento ha desaparecido en silencio. Antes de `zip` comprobamos las longitudes: `len(btn_to_osm), len(btn_codes)`.

## Sus datos

El script de comparación de mapas por clases funciona para cualquier municipio, si en el proyecto están las tres capas de líneas. Con sus datos, mire tres cosas.

**Las etiquetas ilegibles.** Ejecute el bucle de la pieza 3 con su capa de líneas OSM. Si la lista `unreadable` no está vacía, son valores que quienes mapean no han escrito según la regla. Conviene abrir cada uno en el mapa de OpenStreetMap y entender qué se quiso decir.

**Las parejas falsas en los pasillos compartidos.** Hemos contado una pareja si cerca hay cualquier línea del otro mapa, sea de la clase que sea. Pero donde una línea de 30 kV va por el mismo pasillo que una de 400 kV, un punto de la línea de 30 kV de un mapa puede encontrar pareja en la línea de 400 kV del otro, aunque allí no esté su propia línea de 30 kV. Así, la coincidencia de la clase 01 sale inflada. Para comprobarlo, cuente una pareja solo si la clase de la línea más cercana coincide con la clase del punto: para eso, el índice se construye por separado con las líneas de cada clase. Si las proporciones casi no cambian, en su territorio hay pocos pasillos compartidos.

**Los conductores de las subestaciones.** Ejecute con su capa de líneas OSM la cuenta de la pieza 1. Si la respuesta no es cero, quite esas líneas antes de la comparación. Lo hace la herramienta `native:extractbyexpression`, la misma con la que el script de líneas OSM selecciona las líneas por sus etiquetas. La condición se lee así: el valor de la clave `line` no es `busbar` ni `bay`; `NOT IN` significa «no está en esta lista», y `coalesce` pone un texto vacío a las líneas que no tienen la clave `line`, para que se queden en la selección:

```python
without_substations = processing.run("native:extractbyexpression", {"INPUT": lines_osm, "EXPRESSION": """coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ('busbar', 'bay')""", "OUTPUT": "memory:"})["OUTPUT"]
```

```python
without_substations.featureCount(), lines_osm.featureCount()
```

```
(132, 132)
```

En Lena los dos números son iguales: no hay nada que quitar. Con sus datos, la diferencia entre ellos es el número de conductores de subestaciones; ese es el número que se da en el informe. La comparación se calcula ya sin ellos: en las celdas de la pieza 5, en lugar de la capa `lines_osm` se toma `without_substations`. Para que el script de comparación de mapas calcule igual, la misma condición se añade a la expresión de selección del script de líneas OSM, junto a la condición sobre `location=underground`.

## Tres preguntas para pensar

1. ¿Para qué cambiar `parse_voltage`, si en Lena la única etiqueta con dos circuitos, `"30000;12000"`, está escrita según la regla y la función ya daba 30 kV?

:::{dropdown} Respuesta
La herramienta calculará 78 municipios, y la regla «el mayor primero» la cumplen personas. Si en algún sitio alguien escribe `"12000;30000"`, la función antigua asignará en silencio una línea de 30 kV a 12 kV. La nueva toma el mayor, y el orden no importa.
:::

2. ¿Por qué `voltage_class(300)` responde `None` y no `"04"`?

:::{dropdown} Respuesta
La BTN no tiene clase para 300 kV: las clases 01–04 son menos de 100, 100–150, 220 y 400 kV. Asignar 300 kV a 400 sería inventarse una regla que no está en la fuente. `None` dice con honradez «no hay clase», y una línea así va al grupo `other`, que se ve en el informe.
:::

3. La coincidencia general BTN → OSM es del 86,9 % a 10 metros o menos. ¿Se puede decir que las líneas junto a los pueblos coinciden en los dos mapas en un 87 %?

:::{dropdown} Respuesta
No. Las líneas junto a los pueblos son sobre todo de la clase 01, de menos de 100 kV, y su coincidencia es del 78,0 %. La cifra general la suben las líneas de transporte de 220 y 400 kV, con casi un 100 %. Una cifra para todas las líneas a la vez esconde que en las líneas de distribución los mapas difieren bastante más.
:::

## Tres ejercicios

1. Imprima, para cada clase de la BTN, la proporción de distancias a OpenStreetMap a 25 metros o menos.

:::{dropdown} Respuesta
```python
for code in sorted(btn_groups):
    print(f"class {code}: within 25 m {share_within(btn_groups[code], 25):.1%}")
```

```
class 01: within 25 m 81.2%
class 02: within 25 m 94.4%
class 03: within 25 m 100.0%
class 04: within 25 m 100.0%
```

En 220 y 400 kV, a 25 metros o menos, todos los puntos encuentran pareja. En la clase 01, incluso a 25 metros, casi una quinta parte de la longitud se queda sin pareja.
:::

2. Construya un índice espacial de la capa de líneas OSM guardando las geometrías, busque la línea de OpenStreetMap más cercana al primer punto de la BTN y compare su clase con la del propio punto.

:::{dropdown} Respuesta
```python
index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)
```

```python
first_point = next(points_btn.getFeatures())
```

```python
index_osm.nearestNeighbor(first_point.geometry(), 1)
```

```
[5]
```

```python
class_of_tag(lines_osm.getFeature(index_osm.nearestNeighbor(first_point.geometry(), 1)[0])["voltage"]), first_point["tensi_0710"]
```

```
('01', '01')
```

La línea de OpenStreetMap más cercana es la número 5, de la clase 01, igual que la línea de la BTN de ese punto.
:::

3. Cuente con un diccionario cuántas líneas de OpenStreetMap hay de cada valor del campo `power`.

:::{dropdown} Respuesta
```python
power_counts = {}
```

```python
for feature in lines_osm.getFeatures():
    power_counts[feature["power"]] = power_counts.get(feature["power"], 0) + 1
```

```python
power_counts
```

```
{'line': 65, 'minor_line': 67}
```
:::

## Notas y fuentes

1. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN)… Especificaciones»: clase 0710 L «Línea eléctrica», códigos del campo `TENSI_0710`, págs. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 13.12.2026).
2. QGIS User Guide 4.4, Processing algorithms, Vector geometry: Points along geometry. <https://docs.qgis.org/4.4/en/docs/user_manual/processing_algs/qgis/vectorgeometry.html> (consultado el 17.12.2026).
3. OpenStreetMap Wiki, «Key:line»: `line=busbar`, `line=bay`. <https://wiki.openstreetmap.org/wiki/Key:line> (consultado el 17.12.2026).
4. OpenStreetMap Wiki, «Key:voltage»: voltios, varios valores separados por punto y coma, el mayor primero. <https://wiki.openstreetmap.org/wiki/Key:voltage> (consultado el 14.12.2026).
5. LineReach study, registro en OSF (lleva fecha de 7 de diciembre de 2026): plan de análisis, apartados 8.3, 10 y 11; diario de registro `docs/OSF-LOG.md` del repositorio de LineReach, anotación del 16 de diciembre de 2026 sobre la exclusión de `line=busbar` y `line=bay`. <https://doi.org/10.17605/OSF.IO/2CF6X> ; <https://github.com/ElviraGD-lab/linereach/blob/main/docs/OSF-LOG.md>
6. Las respuestas del código las obtuvimos el 17.12.2026 en QGIS 4.4.0 (macOS) con las capas del archivo de líneas: la BTN de la edición del 26.06.2026 y el extracto de OpenStreetMap con datos hasta el 13.12.2026. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
