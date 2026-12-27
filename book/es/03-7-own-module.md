---
title: "Un módulo propio: el núcleo por un lado, la comprobación por otro"
---

## Dónde lo dejamos

En la carpeta `scripts` de la carpeta de trabajo `linereach_lena` está `linereach_core.py`. Tiene tres partes, de arriba abajo:
- los datos: la configuración (límites de los intervalos, etiquetas, velocidades) y las cifras de prueba (siete distancias, la etiqueta de tensión, el tramo de carretera);
- cinco funciones: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band`, `segment_minutes`;
- el cálculo y la impresión: 21 líneas, entre ellas `bands as worked out by hand: True`.

## Qué queremos saber

Las cinco funciones son las reglas de LineReach. Pronto las usarán otros archivos: el script que lee las capas de Lena, después el algoritmo de Processing, después el complemento, después las pruebas. Pero ahora mismo las reglas están pegadas a las cifras de prueba y a la impresión en un solo archivo. No se pueden tomar de él solo las reglas.

Hoy cortamos el archivo en dos:
- **`linereach_core.py`, el núcleo.** El nombre sigue siendo el mismo, pero el núcleo deja de ser un script y se convierte en un **módulo**: un archivo que otros archivos importan. Solo contiene la configuración y las funciones. No calcula nada ni imprime nada.
- **`check_core.py`, el script de comprobación.** Contiene las cifras de prueba, las llamadas a las funciones y la impresión. Las reglas las toma del núcleo. Es un archivo nuevo, y lo llamamos **script de comprobación** hasta el final del libro.

La comprobación de la lección es la de siempre cuando se reorganiza código sin cambiar las reglas: el script de comprobación imprime exactamente las mismas 21 líneas que imprimía el archivo antes de separarlo.

## La idea de la lección: la carpeta de normas y la hoja de trabajo

En cualquier oficina de topografía hay una carpeta común: tablas de normas y estadillos de cálculo en blanco. Está en el armario. Para cada encargo se abre su propia hoja de trabajo, con sus propios datos de partida. La hoja de trabajo no copia los estadillos ni las normas, sino que los toma de la carpeta. Si una norma cambia, se actualiza en un solo sitio, en la carpeta, y todas las hojas de trabajo nuevas calculan ya con la norma nueva.

| En la oficina | En Python |
|---|---|
| la carpeta común de normas y estadillos | el núcleo `linereach_core.py` |
| la hoja de trabajo de un encargo concreto | el script de comprobación `check_core.py` |
| sacar la carpeta del armario y ponerla en la mesa | `import linereach_core` |
| la lista de armarios donde buscamos la carpeta | `sys.path` |
| la carpeta ya está en la mesa | el módulo en `sys.modules` |
| ir a por una carpeta nueva cuando en el armario han cambiado una hoja | `importlib.reload` |

## Primero corregimos una idea

Es fácil imaginar que `import` mete el texto del módulo en el script, como si lo hubiéramos copiado. O que, con cada `import`, Python vuelve a leer el archivo. Las dos cosas son falsas.

**En pocas palabras:** en el primer `import`, Python ejecuta el archivo del módulo una sola vez, de arriba abajo, construye con él un objeto ya preparado y lo guarda en memoria hasta el final de la sesión. Todos los `import` siguientes de esa sesión toman el objeto preparado y no leen el archivo.

| Momento | Qué hace Python | Qué se deduce de ello |
|---|---|---|
| el primer `import` | busca el archivo en `sys.path`, lo ejecuta entero y pone el módulo preparado en `sys.modules` | todo lo que en el módulo está en el nivel superior se ejecutará una vez |
| el segundo `import` | encuentra el módulo en `sys.modules` y lo entrega enseguida | el archivo no se lee; la impresión del módulo no se repite |
| hemos modificado y guardado el módulo | nada: en memoria está la versión antigua | mientras no vayamos a por la nueva (`importlib.reload`), el script calcula con la antigua |

Y otra cosa que se pasa por alto con facilidad: **tanto la lista de armarios `sys.path` como las carpetas de la mesa `sys.modules` solo viven una sesión.** Cerramos QGIS: la mesa se recoge, y la lista de armarios vuelve al principio.

De aquí salen tres reglas:
1. El módulo no hace nada en el nivel superior: solo escribe la configuración y define funciones.
2. Después de cada cambio en el núcleo, hay que tomar la versión nueva.
3. En cada sesión nueva de QGIS, hay que volver a mostrarle a la consola dónde está el núcleo.

## Pieza 1. Un módulo es un archivo, y hay que encontrarlo

Un módulo es un archivo `.py` corriente. El nombre del módulo es el nombre del archivo sin `.py`: el archivo `linereach_core.py` se importa como `linereach_core`.

Abrimos el proyecto `linereach_lena.qgz`, después la consola **Plugins → Python Console**, y pedimos el núcleo:

```python
import linereach_core
```

```
ModuleNotFoundError: No module named 'linereach_core'
```

El archivo está en su sitio, pero la consola no lo ha encontrado. Python no busca los módulos en cualquier parte, sino en la lista de carpetas `sys.path`, la «lista de armarios» [2]. La carpeta `scripts` de la carpeta de trabajo no está en esa lista.

La añadimos. La dirección de la carpeta de trabajo la sabe el proyecto de QGIS, así que el proyecto tiene que estar abierto:

```python
QgsProject.instance().homePath()
```

```
'/Users/<name>/linereach_lena'
```

Cada uno tendrá su propia ruta. En Windows empezará por la letra de la unidad; en Linux, por `/home/…` (según la documentación; no comprobado en nuestro ordenador).

Ahora, dos líneas que nos harán falta más de una vez. Las tecleamos de una en una: la consola acepta una orden cada vez, así que cada línea va en su propia celda.

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

La primera compone la dirección de la carpeta `scripts` a partir de la dirección del proyecto. La segunda la añade al final de la lista `sys.path`. El módulo `sys` ya está importado en la consola de QGIS, así que no hace falta escribir `import sys`. Comprobamos que la carpeta está en la lista:

```python
sys.path[-1]
```

```
'/Users/<name>/linereach_lena/scripts'
```

Ahora `import linereach_core` funcionará. Pero miramos qué pasa mientras el archivo todavía no está cortado:

```python
import linereach_core
```

```
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
...
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

Solo pedíamos las reglas y hemos recibido todo el cálculo con la impresión: en el primer `import`, Python ha ejecutado el archivo entero. Tecleamos lo mismo otra vez:

```python
import linereach_core
```

Silencio: el módulo ya está en memoria, y el archivo no se ha vuelto a ejecutar. Por eso un módulo no debe calcular ni imprimir nada. Si no, «dispara» una sola vez, en el primer import, y nadie sabe exactamente cuándo.

Ahora cortamos el archivo para que el núcleo deje de disparar.

## Pieza 2. Cortamos el archivo en dos

Lo cortaremos de forma que no haya que teclear nada de nuevo. De momento solo modificamos y guardamos; ejecutaremos al final de la lección.

**Paso 1. Una copia con otro nombre.** En el editor de la consola abrimos `scripts/linereach_core.py` y lo guardamos como `scripts/check_core.py` (**Save As**). Ahora tenemos dos archivos iguales.

**Paso 2. El núcleo.** Volvemos a abrir `linereach_core.py`:
- al principio de todo ponemos la descripción del módulo entre comillas triples, en lugar de la primera línea de comentario (`# LineReach core: …`); el resto de líneas de comentario con las fuentes las dejamos;
- la línea `# Take the data` la cambiamos por `# Settings`;
- de los datos quitamos todo lo que es de la comprobación: `d_el_…`, `voltage_tag`, `distances_m`, `expected_bands`, `road_class`, `segment_km`. Quedan los límites de los intervalos, sus etiquetas y las velocidades;
- quitamos todo desde `# Check the input` hasta el final del archivo.

Guardamos. El núcleo completo:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings and functions and prints nothing.
Scripts use it with "import linereach_core as core".
"""

# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

# Settings
band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

band_labels = {
    1: "under or beside the conductors",
    2: "very close",
    3: "close",
    4: "near",
    5: "beyond 100 m",
}

road_speeds_kmh = {
    "motorway": 90,
    "motorway_link": 90,
    "trunk": 90,
    "trunk_link": 90,
    "primary": 80,
    "primary_link": 80,
    "secondary": 80,
    "secondary_link": 80,
    "tertiary": 80,
    "tertiary_link": 80,
    "unclassified": 80,
    "road": 80,
    "residential": 50,
    "track": 30,
    "living_street": 20,
    "service": 20,
}


def strip_width(d_el: float, d_add: float = 3.3, strip_min: float = 5.0) -> float:
    """Width of the strip beside the outer conductor where buildings are not allowed, in metres.

    ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.
    """
    return max(d_add + d_el, strip_min)


def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';', the highest first.
    """
    first_part = voltage_tag.split(";")[0]
    return int(first_part) / 1000


def band_for_distance(distance_m: float) -> int | None:
    """Distance band (1 to 5) of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    if band1_from_m <= distance_m < band1_to_m:
        return 1
    if band2_from_m <= distance_m < band2_to_m:
        return 2
    if band3_from_m <= distance_m < band3_to_m:
        return 3
    if band4_from_m <= distance_m < band4_to_m:
        return 4
    if band5_from_m <= distance_m:        # the last band has no upper boundary
        return 5
    return None                           # no band: check the band boundaries


def count_by_band(bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60
```

En el núcleo no hay ni un `print` ni un cálculo en el nivel superior. Eso es «el módulo calla».

**Paso 3. El script.** Abrimos `check_core.py`:
- todo el comentario del principio del archivo lo sustituimos por tres líneas propias: qué hace el script de comprobación y que hay que guardarlo antes de ejecutarlo (las fuentes de las reglas se han quedado en el núcleo);
- debajo ponemos las líneas con `import` y `reload`. Qué hacen lo vemos en las piezas 3 y 5;
- de los datos quitamos la configuración: los límites de los intervalos, las etiquetas y las velocidades. Ahora viven en el núcleo;
- quitamos las cinco funciones enteras;
- delante de cada llamada a una función, y también delante de `road_speeds_kmh` y `band_labels`, añadimos `core.`.

Guardamos. El script completo:

```python
# Check the LineReach core on test data.
# Run it from the Python Console editor (Run Script) after saving it,
# so that QGIS can find linereach_core.py in the same folder.

import importlib

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = core.strip_width(d_el_20kv)
strip_220kv = core.strip_width(d_el_220kv)
strip_400kv = core.strip_width(d_el_400kv)

voltage_kv = core.parse_voltage(voltage_tag)

bands = []                        # one band per building, in the same order
for distance_m in distances_m:
    band = core.band_for_distance(distance_m)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)

near_count = sum([band is not None and band <= 2 for band in bands])
band_counts = core.count_by_band(bands)

speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = core.segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"bands as worked out by hand: {bands == expected_bands}")
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")

print(band_counts)
for band_number in range(1, 6):
    print(f"band {band_number} ({core.band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in range(1, 6)])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

¿Por qué las cifras de prueba han pasado al script de comprobación y los límites de los intervalos se han quedado en el núcleo? Los límites son una regla de la herramienta, igual para cualquier municipio. Las siete distancias y la respuesta a mano son nuestra comprobación concreta, su hoja de trabajo. Cuando aparezcan las distancias del mapa de Lena, irán a otro script, y la regla seguirá siendo una sola.

## Pieza 3. Tres formas de decir `import`

Ya hemos cortado y guardado el núcleo. Pero en la memoria de QGIS sigue estando el núcleo antiguo, sin cortar: lo importamos en la primera pieza. Para empezar de cero, **cerramos QGIS y volvemos a abrir el proyecto `linereach_lena.qgz`.**

Una sesión nueva significa que la lista de armarios vuelve a estar limpia. Lo primero en la consola es repetir las dos líneas de la primera pieza:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

Sin ellas, cualquier `import linereach_core` en la consola volverá a dar `ModuleNotFoundError`. Es una regla para todo el tiempo que trabajemos con el núcleo desde la consola: **sesión nueva de QGIS, primero estas dos líneas.**

Ahora importamos el núcleo cortado:

```python
import linereach_core
```

Silencio: el núcleo calla, como debe.

A un módulo se le puede llamar de tres formas:

| Cómo lo importamos | Cómo llamamos | Ventaja | Inconveniente |
|---|---|---|---|
| `import linereach_core` | `linereach_core.band_for_distance(24.9)` | se ve de dónde sale la función | es largo |
| `import linereach_core as core` | `core.band_for_distance(24.9)` | se ve de dónde sale la función, y es corto | hay que recordar que `core` es `linereach_core` |
| `from linereach_core import band_for_distance` | `band_for_distance(24.9)` | lo más corto | en un archivo largo no se ve de dónde ha salido el nombre |

El punto entre el nombre del módulo y el nombre de la función se lee como «de»: `core.band_for_distance` es la función `band_for_distance` del módulo `core`.

En el script de comprobación hemos elegido la segunda forma: `import linereach_core as core`. La escritura es corta, y aun así en cada línea se ve que la regla ha llegado del núcleo y no está escrita ahí mismo. La palabra `as` significa «con el nombre».

La tercera forma es cómoda en la consola, cuando hacen falta una o dos funciones:

```python
from linereach_core import band_for_distance, strip_width
```

```python
band_for_distance(24.9)
```

```
2
```

```python
strip_width(1.70)
```

```
5.0
```

Python detecta una errata en el nombre de la función e incluso sugiere el nombre correcto:

```python
from linereach_core import band_for_distanse
```

```
ImportError: cannot import name 'band_for_distanse' from 'linereach_core' (…/scripts/linereach_core.py). Did you mean: 'band_for_distance'?
```

## Pieza 4. El módulo calla, pero sabe hablar de sí mismo

La cadena entre comillas triples del principio del núcleo es la descripción del módulo, como la descripción de una función [8]. Con ella, `help` muestra el módulo entero de una vez: el nombre, la descripción, todas las funciones con sus anotaciones de tipo y sus descripciones, y toda la configuración. En la misma sesión (las dos líneas de `scripts_folder` ya ejecutadas):

```python
import linereach_core as core
```

```python
help(core)
```

```
Help on module linereach_core:

NAME
    linereach_core - LineReach core: rules and calculations that need no map.

DESCRIPTION
    A module: it only defines settings and functions and prints nothing.
    Scripts use it with "import linereach_core as core".

FUNCTIONS
    band_for_distance(distance_m: float) -> int | None
        Distance band (1 to 5) of a building; None if the distance is negative.
...
DATA
    band1_from_m = 0.0
...
```

Es el índice de nuestra carpeta de normas. Dentro de un mes responderá qué hay en el núcleo antes que hojear el archivo.

## Pieza 5. Cómo ejecuta QGIS un script, y por qué hay que guardarlo

El script lo ejecutamos con el botón **Run Script** del editor de la consola. Qué ocurre entonces está escrito en el código fuente de la consola de QGIS [6]:
1. la carpeta donde está el archivo del script se añade a `sys.path` mientras dura la ejecución;
2. el archivo se ejecuta;
3. la carpeta se quita de `sys.path`.

**Primera consecuencia.** El script de comprobación y el núcleo están en la misma carpeta `scripts`, así que, al ejecutar el script de comprobación, el núcleo se encuentra solo. Las dos líneas de `scripts_folder` no hacen falta en el script de comprobación: solo hacen falta en la consola.

**Segunda consecuencia, menos evidente.** Si el script tiene cambios sin guardar, QGIS no ejecuta nuestro archivo, sino una copia temporal en la carpeta temporal del sistema [7]. Desde esa carpeta no se ve el núcleo. Si en esta sesión de QGIS el núcleo todavía no se ha importado ni se han ejecutado las dos líneas de `scripts_folder`, por ejemplo justo después de abrir QGIS, sale:

```
ModuleNotFoundError: No module named 'linereach_core'
```

En una sesión en la que ya se han ejecutado las dos líneas de `scripts_folder`, la carpeta `scripts` está en `sys.path`, y un script sin guardar sí encuentra el núcleo. No conviene contar con ello: en la sesión siguiente esas líneas no estarán. Por eso el orden es siempre el mismo: **guardar** (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux) y después **Run Script**.

**La tercera, la más traicionera: un cambio en el núcleo.** Imaginemos que el script de comprobación ya se ha ejecutado y el núcleo está en memoria. Hemos cambiado en el núcleo el límite `band2_to_m = 25.0` por `25.1` y hemos guardado el núcleo. Si el script no tuviera la línea `reload`, imprimiría:

```
bands as worked out by hand: True
```

Aunque, con el límite nuevo, el edificio a 25,0 m debería irse al segundo intervalo, y la comprobación tendría que fallar. `import` ha tomado el núcleo antiguo de la memoria, y QGIS no ha visto el cambio.

Por eso, en el script de comprobación, debajo de `import`, va esta línea:

```python
importlib.reload(core)   # while we are still editing the core: always use the saved version
```

`importlib.reload` vuelve a ejecutar el archivo del módulo y lo actualiza en memoria [1][3]. Con esta línea, el mismo experimento da la respuesta verdadera:

```
bands as worked out by hand: False
```

La línea `reload` hace falta mientras estamos modificando el núcleo y comprobándolo enseguida. En el complemento no estará: allí el núcleo no cambia mientras se trabaja.

## Lo ejecutamos

Llevamos un edificio, el de 24,9 m, por los dos archivos:

| Dónde | Qué ocurre | Respuesta |
|---|---|---|
| `check_core.py`: `import linereach_core as core` | Python encuentra el núcleo en la carpeta `scripts` y lo ejecuta: escribe la configuración y define cinco funciones | el módulo en memoria con el nombre `core` |
| `check_core.py`: `importlib.reload(core)` | el núcleo se ejecuta otra vez, desde el archivo guardado | la versión nueva |
| `check_core.py`: `core.band_for_distance(24.9)` | llamada a una función del núcleo | — |
| `linereach_core.py`, dentro de la función: `band2_from_m <= 24.9 < band2_to_m` | los límites se toman del núcleo: 10.0 y 25.0 | `return 2` |
| `check_core.py`: `bands.append(band)` | la respuesta ha vuelto al script de comprobación | en la lista, `[1, 2, 2]` |

Abrimos `check_core.py` en el editor de la consola, comprobamos que los dos archivos están guardados y pulsamos **Run Script**:

```
7 distances, from 4.2 m to 250.0 m
distance 4.2 m -> band 1
distance 10.0 m -> band 2
distance 24.9 m -> band 2
distance 25.0 m -> band 3
distance 99.99 m -> band 4
distance 100.0 m -> band 5
distance 250.0 m -> band 5
strip: 20 kV 5.0 m, 220 kV 5.0 m, 400 kV 6.1 m
voltage tag 30000;12000 -> 30.0 kV
[1, 2, 2, 3, 4, 5, 5]
bands as worked out by hand: True
3 of 7 buildings are closer than 25 m
{1: 1, 2: 2, 3: 1, 4: 1, 5: 2}
band 1 (under or beside the conductors): 1
band 2 (very close): 2
band 3 (close): 1
band 4 (near): 1
band 5 (beyond 100 m): 2
7 buildings in all bands, 0 without a band, 7 distances
tertiary road, 2.4 km at 80 km/h -> 1.8 min
```

## Comprobamos el resultado por una segunda vía

**Antes y después.** Las 21 líneas coinciden palabra por palabra con la salida del archivo único, incluida `bands as worked out by hand: True`. Hemos repartido el código en dos archivos sin cambiar ni una respuesta.

**El núcleo calla de verdad.** Justo después de **Run Script**, tecleamos en la consola:

```python
import linereach_core as core
```

```python
core.band_for_distance(24.9)
```

```
2
```

`import` no ha impreso nada, y la función ha respondido. Aquí no hacen falta las líneas de `scripts_folder`: el script de comprobación acaba de importar el núcleo, y está en memoria. En cambio, si QGIS se ha reiniciado entretanto, primero ejecutamos las dos líneas de `scripts_folder`.

**La comprobación detecta un cambio en el núcleo.** Abrimos el núcleo, cambiamos `band2_to_m = 25.0` por `25.1`, guardamos el núcleo y ejecutamos el script de comprobación: `bands as worked out by hand: False`. El script de comprobación ve el núcleo nuevo gracias a `reload`, y la comprobación puede fallar. Volvemos a poner `25.0`, guardamos y ejecutamos: otra vez `True`.

## Dato curioso

En casi todos los manuales de Python hay una línea así al final del archivo:

```python
if __name__ == "__main__":
    ...
```

Cada módulo tiene un nombre, `__name__`. Cuando un archivo se ejecuta con el comando `python file.py`, Python lo llama `"__main__"`, y cuando se importa con `import`, el nombre coincide con el del módulo. Por eso, el código bajo esa comprobación solo se ejecuta cuando el archivo se lanza directamente [1]. Así, un mismo archivo puede ser a la vez módulo y script.

En la consola de QGIS este recurso no funciona. La consola está construida sobre el intérprete interactivo estándar de Python, y su espacio de trabajo se llama `'__console__'` [5]:

```python
__name__
```

```
'__console__'
```

```python
core.__name__
```

```
'linereach_core'
```

Por tanto, el código bajo `if __name__ == "__main__":`, con **Run Script**, simplemente no se ejecutará, sin un solo error. Por eso no mezclamos los papeles: el núcleo siempre es un módulo, y la comprobación, siempre un script aparte.

## Secretos del programador

**El módulo calla.** En el nivel superior de un módulo solo hay nombres y funciones. Ni `print` ni cálculos: se ejecutarían una sola vez, en el primer `import`, y nadie estaría esperando esa salida.

**Sesión nueva, dos líneas.** Si trabajamos con el núcleo desde la consola, primero `scripts_folder` y `sys.path.append`. Para **Run Script** no hace falta.

**El nombre del módulo, un nombre válido de Python.** El nombre que se escribe después de `import` sigue la regla de los nombres del lenguaje: letras, cifras y guion bajo, sin una cifra como primer carácter y sin espacios ni guiones [9]. Además, por convención, los nombres de los módulos son cortos y van en minúsculas, con guion bajo donde ayuda a leerlos [4]. Por eso `check_core.py` y no `03-07 check core.py`: un archivo así no se puede importar con `import`.

**Guardar y después ejecutar.** Un script sin guardar QGIS lo ejecuta desde una carpeta temporal, y el núcleo no se encuentra.

**`reload`, solo mientras modificamos el núcleo.** Mientras el núcleo cambia en plena faena, la línea hace falta. En la herramienta terminada no estará.

**El núcleo, sin QGIS.** En `linereach_core.py` no hay ni un `import qgis`. Por eso el núcleo se puede comprobar con Python normal, sin la ventana de QGIS, y más adelante lo comprobarán las pruebas.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| module (módulo) | archivo `.py` con configuración y funciones que importan otros archivos |
| script (script) | archivo que se ejecuta para que calcule y muestre algo |
| `import` | importar un módulo: encontrarlo, ejecutarlo una vez y tenerlo en memoria hasta el final de la sesión |
| `import … as …` | importar con un nombre corto: `import linereach_core as core` |
| `from … import …` | tomar de un módulo nombres sueltos: `from linereach_core import band_for_distance` |
| `sys.path` | lista de carpetas donde Python busca los módulos; vive una sesión |
| `sys.modules` | los módulos ya importados en esta sesión |
| `importlib.reload` | volver a ejecutar un módulo y actualizarlo en memoria |
| session (sesión) | el tiempo desde que se abre QGIS hasta que se cierra |
| module docstring (descripción del módulo) | cadena entre comillas triples al principio del archivo; la muestra `help(módulo)` |
| `__name__` | nombre del módulo; en un archivo ejecutado directamente, `"__main__"`; en la consola de QGIS, `"__console__"` |
| temporary file (archivo temporal) | copia de un script sin guardar que QGIS ejecuta desde una carpeta temporal |

## Si algo falla

Todos los mensajes son de Python 3.12 dentro de QGIS 4.4.

**No se encuentra el módulo:**

```
ModuleNotFoundError: No module named 'linereach_core'
```

Comprobamos por orden:
- en la consola: si en esta sesión se han ejecutado las dos líneas de `scripts_folder` y si el proyecto está abierto;
- con **Run Script**: si el script de comprobación está guardado y si está en la misma carpeta que el núcleo;
- si hay una errata en el nombre (`import linereach_cor` da el mismo mensaje).

**El script se ha ejecutado sin guardar y el núcleo ya está en memoria:**

```
ModuleNotFoundError: spec not found for the module 'linereach_core'
```

Se detiene en la línea `importlib.reload(core)`. El núcleo se importó antes en esta sesión, por eso `import` ha pasado, pero `reload` busca de nuevo el archivo del núcleo y desde la carpeta temporal no lo encuentra. La causa es la misma que la del mensaje de arriba: el script no está guardado. Guardamos y ejecutamos otra vez.

**Errata en el nombre de la función con `from … import`:**

```
ImportError: cannot import name 'band_for_distanse' from 'linereach_core' (…). Did you mean: 'band_for_distance'?
```

**La función no está en el módulo:**

```
AttributeError: module 'linereach_core' has no attribute 'is_near'
```

O la función realmente no existe, o se acaba de añadir, pero no se ha guardado el núcleo o no se ha hecho `reload`.

**Olvidamos `core.` delante de la función:**

```
NameError: name 'band_for_distance' is not defined
```

En el script de comprobación ya no está la función: está en el núcleo. Escribimos `core.band_for_distance`.

**El núcleo imprime al importarlo.** Es que en él ha quedado parte del cálculo o un `print` en el nivel superior. Buscamos líneas sin sangría por debajo de las funciones.

**No se ve el cambio del núcleo; la respuesta es la antigua.** Falta la línea `importlib.reload(core)` en el script de comprobación, o el núcleo no está guardado.

## Sus datos

Añada a `check_core.py` sus propias distancias y los intervalos deducidos a mano, igual que antes. El núcleo no lo toque: cambia su hoja de trabajo, y la regla sigue siendo una sola para todos. Si quiere ver cómo depende la respuesta de los límites de los intervalos, cambie un límite en el núcleo, guárdelo y ejecute el script. Una sola ejecución mostrará para qué edificios importa ese límite.

## Tres preguntas para pensar

1. ¿Por qué en el núcleo no debe haber `print` en el nivel superior?

:::{dropdown} Respuesta
El código del nivel superior de un módulo se ejecuta en el primer `import` de la sesión, y solo entonces. La impresión del núcleo aparecería en un momento cualquiera: en el primer import desde cualquier script, complemento o prueba. En el segundo import no aparecería. Un módulo solo debe dar reglas, y qué mostrarle a una persona, y cuándo, lo decide el script.
:::

2. Hemos cambiado un límite en el núcleo y lo hemos guardado, y el script de comprobación sin `importlib.reload` mostraría la respuesta antigua. ¿Por qué?

:::{dropdown} Respuesta
El núcleo se importó ya en la primera ejecución y se quedó en memoria. En la ejecución siguiente, `import` toma el módulo preparado de `sys.modules` y no lee el archivo. `importlib.reload` obliga a Python a ejecutar el archivo de nuevo y a tomar la versión guardada.
:::

3. Después de reiniciar QGIS, `import linereach_core` en la consola da `ModuleNotFoundError`, mientras que **Run Script** con `check_core.py` guardado funciona. ¿Por qué?

:::{dropdown} Respuesta
Python busca los módulos en la lista de carpetas `sys.path`, y esa lista vive una sesión. Después de reiniciar, la carpeta `scripts` no está en ella hasta que volvemos a ejecutar las dos líneas de `scripts_folder`. Con **Run Script**, QGIS añade por sí mismo, mientras dura la ejecución, la carpeta donde está el script, y el núcleo está al lado. En cambio, si el script no está guardado, QGIS ejecuta una copia temporal desde otra carpeta, y el núcleo vuelve a no encontrarse.
:::

## Tres ejercicios

1. Añada al núcleo la función `is_near`: responde si el edificio está a menos de 25 m, es decir, en el intervalo 1 o 2. Escríbala en el núcleo después de la función `count_by_band`, separada por dos líneas en blanco:

```python
def is_near(band: int | None) -> bool:
    """True if the building is closer than 25 m (bands 1 and 2)."""
    return band is not None and band <= 2
```

Guarde el núcleo. En la consola, impórtelo, compruebe `is_near` con los intervalos 2, 3 y `None` y cuente cuántas de las siete distancias de prueba están a menos de 25 m. ¿Qué pasará si el núcleo ya estaba importado antes de añadir la función?

:::{dropdown} Respuesta
Si QGIS se ha reiniciado, primero le mostramos la carpeta a la consola e importamos el núcleo:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

```python
import linereach_core as core
```

Si el núcleo estaba importado ya antes de añadir la función, en memoria está la versión antigua, sin ella:

```python
core.is_near(2)
```

```
AttributeError: module 'linereach_core' has no attribute 'is_near'
```

Tomamos la versión nueva y comprobamos:

```python
import importlib
```

```python
importlib.reload(core)
```

```
<module 'linereach_core' from '.../scripts/linereach_core.py'>
```

```python
core.is_near(2), core.is_near(3), core.is_near(None)
```

```
(True, False, False)
```

```python
sum([core.is_near(core.band_for_distance(d)) for d in [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]])
```

```
3
```

Tres edificios: a 4,2, 10,0 y 24,9 m, como antes.
:::

2. ¿Cuántas clases de carretera de la tabla de velocidades del núcleo tienen 80 km/h, y cuáles son? Responda con una sola lista por comprensión sobre el diccionario `core.road_speeds_kmh`.

:::{dropdown} Respuesta
```python
[road for road, speed in core.road_speeds_kmh.items() if speed == 80]
```

```
['primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link', 'unclassified', 'road']
```

Ocho clases. `items()` entrega los pares «clave — valor», y nos quedamos con aquellos cuyo valor es 80. Son todas las carreteras convencionales fuera de poblado: según el Reglamento General de Circulación, para un camión el límite allí es de 80 km/h.
:::

3. ¿Qué responderá `core.parse_voltage('400000;220000')` y por qué precisamente ese número?

:::{dropdown} Respuesta
```python
core.parse_voltage('400000;220000')
```

```
400.0
```

`split(";")` corta el texto por el punto y coma en `['400000', '220000']`, `[0]` toma el primer trozo, `int` lo convierte en el número 400 000 voltios, y la división entre 1000 da los kilovoltios. En la etiqueta de OpenStreetMap se escribe primero la tensión mayor, así que, para estimar el margen, tomamos precisamente esa.
:::

## Notas y fuentes

1. Python Software Foundation, «The Python Tutorial», 6. Modules: More on Modules (un módulo se importa una vez por sesión, `importlib.reload`); Executing modules as scripts (`__name__ == "__main__"`). <https://docs.python.org/3/tutorial/modules.html>
2. Ibídem, 6.1.2 The Module Search Path: dónde busca Python los módulos, `sys.path`. <https://docs.python.org/3/tutorial/modules.html#the-module-search-path>
3. Python Software Foundation, «importlib», `importlib.reload`. <https://docs.python.org/3/library/importlib.html#importlib.reload>
4. G. van Rossum, B. Warsaw, A. Coghlan, «PEP 8 — Style Guide for Python Code»: Package and Module Names. <https://peps.python.org/pep-0008/#package-and-module-names>
5. Python Software Foundation, «code — Interpreter base classes», `InteractiveInterpreter`: el nombre del espacio de trabajo es `'__console__'`. <https://docs.python.org/3/library/code.html>
6. QGIS, código fuente de la consola de Python, rama `release-4_4`, `python/console/console_sci.py`, método `runFile`: la carpeta del script se añade a `sys.path` mientras dura la ejecución. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_sci.py>
7. QGIS, `python/console/console_editor.py`, rama `release-4_4`, métodos `runScriptCode` y `createTempFile`: un script sin guardar se ejecuta desde un archivo temporal. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_editor.py>
8. G. van Rossum, D. Goodger, «PEP 257 — Docstring Conventions»: la descripción del módulo. <https://peps.python.org/pep-0257/>
9. Python Software Foundation, «The Python Language Reference», Names (identifiers and keywords): de qué caracteres se compone un nombre; The import statement: después de `import` va un nombre. <https://docs.python.org/3/reference/lexical_analysis.html#identifiers> ; <https://docs.python.org/3/reference/simple_stmts.html#the-import-statement>
