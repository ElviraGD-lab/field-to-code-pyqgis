---
title: "De qué están hechos los objetos de QGIS"
---

## Dónde lo dejamos

El núcleo lee el archivo de intervalos y lo comprueba según la regla de los intervalos: línea a línea, indicando el lugar exacto del error. Cada intervalo se guarda ahora como un diccionario:

```python
{"band": 1, "from_m": 0.0, "to_m": 10.0, "label": "under or beside the conductors"}
```

Hoy nos hacen falta cinco archivos y carpetas. No habrá archivos nuevos:

| Archivo o carpeta | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena` | **carpeta de trabajo** | el proyecto de QGIS, los datos y las pruebas para Lena |
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo |
| `scripts/linereach_core.py` | **núcleo** | módulo: la configuración y las funciones de LineReach; por sí mismo no imprime nada |
| `scripts/check_core.py` | **script de comprobación** | importa el núcleo, calcula con las cifras de prueba e imprime 27 líneas, entre ellas `bands as worked out by hand: True` |
| `config/distance_bands.csv` en la carpeta de la herramienta `linereach` | **archivo de intervalos** | archivo de configuración: los límites y las etiquetas de los cinco intervalos de distancia |

## Preparación: ¿funciona el script de comprobación?

Toda la lección es una reforma del núcleo, y la comprobaremos viendo que las respuestas no cambian. Por eso primero nos aseguramos de que ahora todo funciona.

Abrimos en QGIS el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**). Pulsamos **Show Editor**, abrimos el script de comprobación `scripts/check_core.py` y pulsamos **Run Script**. Abajo tienen que aparecer 27 líneas. La primera, `bands file: distance_bands.csv, 5 bands`; la última, `tertiary road, 2.4 km at 80 km/h -> 1.8 min`; y en algún punto del medio, `bands as worked out by hand: True`. Estas líneas las recordamos o las copiamos en un archivo de texto: al final de la lección las compararemos.

**Si el script se ha detenido con un error o salen menos líneas**, no arreglamos nada por partes. En el repositorio del libro, en la carpeta `code/ch03`, están los dos archivos tal como hacen falta al empezar este trabajo: el núcleo, `03_08_linereach_core.py`, y el script de comprobación, `03_08_check_core.py` [8]. Copiamos su texto en nuestros `linereach_core.py` y `check_core.py`, guardamos y volvemos a este paso. Los textos del apartado «Al archivo», más abajo, no sirven para esto: en ellos el trabajo de esta lección ya está hecho. Si el error dice que no existe el archivo `distance_bands.csv`, lo creamos en la carpeta de la herramienta `linereach/config/`. Tiene seis líneas, sin espacios después de las comas:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

## Qué queremos saber

El diccionario nos sirve bien, pero tiene dos puntos débiles.

El primero: los nombres de las columnas están escritos como cadenas. Si en un sitio escribimos `band["to_m"]` y en otro `band["to-m"]`, Python no se enterará hasta el momento en que se ejecute esa línea. Entonces se detendrá con un `KeyError`, quizá con otro municipio y tras media hora de cálculo.

El segundo: la regla del intervalo vive separada del propio intervalo. Qué es un intervalo lo sabemos por el diccionario. Pero cómo decidir si una distancia cae en él lo sabe la función `band_for_distance`, en otro sitio del núcleo. Los datos y la regla sobre ellos están separados.

Hoy haremos nuestra propia **clase**, `DistanceBand`. Es el modelo con el que Python fabricará los intervalos: con las casillas declaradas de antemano y con la regla «¿cae la distancia en este intervalo?» dentro. Y de paso entenderemos por qué en QGIS todo se escribe con puntos y paréntesis, como `QgsProject.instance().homePath()`: tanto el proyecto como cada capa de QGIS también están hechos según una clase.

La comprobación de la lección:
- el script de comprobación imprime las mismas 27 líneas que antes de la reforma;
- un intervalo del archivo de intervalos se muestra entero en la consola: `DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')`.

## La idea de la lección: el estadillo de la libreta de campo

Recordemos la libreta de campo de nivelación. La imprenta imprime el estadillo: las casillas «estación», «lectura de espalda», «lectura de frente», y abajo la regla de cómo se calcula el desnivel. El estadillo es uno solo. Hojas rellenadas con él hay cientos, y cada una tiene sus propias cifras.

Una clase es el estadillo. Un objeto, o **instancia**, es una hoja rellenada. Las casillas del estadillo, en Python, se llaman **atributos**, y las reglas impresas en el estadillo, **métodos**. Un método trabaja con las cifras de su propia hoja: el desnivel de la hoja 12 se calcula con las lecturas de la hoja 12, no de la 13.

Un diccionario es una hoja en blanco en la que cada vez escribimos a mano los nombres de las casillas. Si nos equivocamos en el nombre de una casilla, lo notaremos solo al ponernos a calcular. En el estadillo, las casillas vienen impresas de antemano, y es difícil escribir algo en la casilla que no es.

Aquí hay una palabra fácil de confundir. En QGIS también se llaman «atributos» los valores de la tabla de atributos de una capa: los campos de las entidades del mapa (features). Eso es otra cosa. Hoy, un atributo es una casilla de nuestro estadillo: `first.from_m`.

Seguimos por piezas: primero el estadillo a mano (`class` y `__init__`), después la regla en el estadillo (un método), después lo mismo más corto (`@dataclass`) y, al final, los mismos estadillos dentro de QGIS.

## Pieza 1. El estadillo: `class` y `__init__`

Todo lo de esta pieza y de las dos siguientes lo tecleamos en la consola. Un bloque de varias líneas lo pegamos entero y pulsamos **Enter** otra vez en una línea vacía: así la consola entiende que el bloque ha terminado.

```python
class DistanceBand:
    def __init__(self, band, from_m, to_m, label):
        self.band = band
        self.from_m = from_m
        self.to_m = to_m
        self.label = label
```

La consola no responde nada: solo hemos impreso el estadillo. Lo repasamos línea a línea.

| Línea | Qué significa |
|---|---|
| `class DistanceBand:` | declaramos una clase llamada `DistanceBand`; los nombres de las clases se suelen escribir con mayúscula al principio de cada palabra, sin guiones bajos |
| `def __init__(self, band, from_m, to_m, label):` | una función dentro de la clase que Python llama por sí mismo cuando rellena una hoja nueva; los dos guiones bajos a cada lado indican que el nombre es especial y que lo llama el propio Python |
| `self` | la propia hoja que se está rellenando; Python la pone él mismo como primer parámetro |
| `self.band = band` | en la casilla `band` de esta hoja escribimos lo que nos han pasado |

Ahora rellenamos una hoja. Llamamos a la clase como a una función, y Python crea un objeto vacío, llama a `__init__` y pone ese objeto en `self`:

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

Las casillas de la hoja se leen con un punto:

```python
first.from_m
```

```
0.0
```

```python
first.label
```

```
'under or beside the conductors'
```

¿En qué se ha convertido `first`?

```python
type(first)
```

```
<class '__console__.DistanceBand'>
```

Es un objeto de la clase `DistanceBand`. `__console__` es el nombre del espacio en el que viven los nombres de la consola [4]. Una clase de un módulo llevaría el nombre del módulo.

Una segunda hoja con el mismo estadillo, para el último intervalo, el que no tiene límite superior:

```python
last = DistanceBand(5, 100.0, None, "beyond 100 m")
```

```python
print(last.to_m)
```

```
None
```

```python
first.from_m, last.from_m
```

```
(0.0, 100.0)
```

El estadillo es uno, las hojas son distintas, y cada una tiene sus propias cifras.

Y ahora, aquello por lo que empezamos todo esto. Pedimos una casilla que no está en el estadillo:

```python
first.colour
```

```
AttributeError: 'DistanceBand' object has no attribute 'colour'
```

O intentamos rellenar la hoja a medias:

```python
DistanceBand(1, 0.0, 10.0)
```

```
TypeError: DistanceBand.__init__() missing 1 required positional argument: 'label'
```

Python se ha detenido en el mismo momento de rellenar y ha dicho qué casilla falta. Un diccionario sin etiqueta se habría creado en silencio.

## Pieza 2. La regla en el estadillo: un método

Un método es una función escrita dentro de una clase. Como primer parámetro recibe `self`, es decir, su propia hoja, y por eso ve sus casillas. Añadimos al estadillo la regla del intervalo: el límite inferior entra, el superior no, y el último intervalo no tiene límite superior en absoluto.

En la consola una clase no se puede completar a trozos, así que la imprimimos entera de nuevo, con el método, y volvemos a rellenar las dos hojas. En la consola no ponemos ninguna línea en blanco entre `__init__` y `contains`: en una línea en blanco la consola entiende que el bloque ha terminado, y el método quedaría fuera de la clase. En el archivo de un script una línea en blanco entre los métodos es habitual y no estorba.

```python
class DistanceBand:
    def __init__(self, band, from_m, to_m, label):
        self.band = band
        self.from_m = from_m
        self.to_m = to_m
        self.label = label
    def contains(self, distance_m):
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)
```

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```python
last = DistanceBand(5, 100.0, None, "beyond 100 m")
```

Le preguntamos a la hoja si una distancia cae en ella:

```python
first.contains(4.2)
```

```
True
```

```python
first.contains(10.0)
```

```
False
```

10 metros es el límite superior del primer intervalo, y no entra en él. La regla se cumple.

```python
last.contains(250.0)
```

```
True
```

En la llamada `first.contains(4.2)` hemos pasado un solo número, y el método tiene dos parámetros. El segundo, `self`, lo ha puesto Python por su cuenta: es `first`. Esta es la misma llamada escrita entera:

```python
DistanceBand.contains(first, 4.2)
```

```
True
```

Normalmente no se escribe así, pero así se ve lo que pasa de verdad: la regla del estadillo aplicada a la hoja `first`.

Nuestro estadillo tiene todavía dos incomodidades. Mostramos la hoja entera:

```python
print(first)
```

```
<__console__.DistanceBand object at 0x133937ad0>
```

Python no sabe cómo nos viene bien ver un intervalo, así que muestra la clase y la dirección del objeto en memoria. El número que va después de `at` es distinto en cada caso y cambia en cada ejecución.

Y la comparación:

```python
first == DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```
False
```

Las cifras son iguales, y la respuesta es `False`. Python no ha comparado las cifras, sino si es el mismo objeto. Son dos hojas distintas, aunque estén rellenadas igual.

Enseñar al estadillo a mostrarse y a compararse por las cifras se puede, añadiendo otros dos métodos especiales. Pero hay un camino más corto.

## Pieza 3. El estadillo, más corto: `@dataclass`

Las clases que sobre todo guardan cifras son muchísimas. Por eso Python tiene el módulo `dataclasses`. Escribe por sí solo `__init__`, sabe mostrar el objeto y comparar objetos por sus casillas [3]. Lo importamos:

```python
from dataclasses import dataclass
```

E imprimimos el estadillo de nuevo. El bloque, como antes, lo pegamos entero y sin líneas en blanco dentro.

```python
@dataclass
class DistanceBand:
    band: int
    from_m: float
    to_m: float | None
    label: str
    def contains(self, distance_m: float) -> bool:
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)
```

Qué ha cambiado:

| Línea | Qué significa |
|---|---|
| `@dataclass` | un **decorador**: una línea encima de la clase que entrega la clase a la función `dataclass`, y esta le añade `__init__` y otros dos métodos especiales |
| `band: int` | una casilla del estadillo y su tipo; con estas líneas construye `dataclass` el `__init__`, con los parámetros en el mismo orden |
| `to_m: float \| None` | una casilla con el tipo «número o `None`», como las anotaciones de tipo de las funciones |
| `def contains(...)` | el método se escribe igual que antes |

Aquí los tipos son una indicación para la persona y para el editor: Python no los comprueba al rellenar [3]. Las cifras las seguimos comprobando nosotros en la aceptación del archivo de intervalos.

Los mismos experimentos:

```python
first = DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```python
print(first)
```

```
DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')
```

```python
first == DistanceBand(1, 0.0, 10.0, "under or beside the conductors")
```

```
True
```

```python
first.contains(10.0)
```

```
False
```

Ahora la hoja muestra todas sus casillas con sus nombres, se compara por las cifras, y la regla del intervalo está en su sitio. Las casillas también se pueden pasar por su nombre, como los argumentos con nombre de una función. Así, una llamada larga se lee sin ayuda:

```python
DistanceBand(band=5, from_m=100.0, to_m=None, label="beyond 100 m")
```

```
DistanceBand(band=5, from_m=100.0, to_m=None, label='beyond 100 m')
```

## Pieza 4. Los mismos estadillos dentro de QGIS

Todos los días trabajamos ya con objetos hechos con estadillos ajenos. Los miramos con los mismos ojos.

```python
project = QgsProject.instance()
```

```python
type(project)
```

```
<class 'qgis._core.QgsProject'>
```

`QgsProject` es una clase, y nuestro proyecto, un objeto suyo. La clase está escrita en C++, y Python accede a ella a través del módulo `qgis._core` [5]. En QGIS hay un solo proyecto abierto, así que la hoja no la rellenamos nosotros, sino que tomamos la única que ya existe: el método `instance()` devuelve precisamente esa [5].

Un método del proyecto ya lo conocemos:

```python
project.homePath()
```

```
'/Users/<name>/linereach_lena'
```

Aquí cada uno tiene su propia ruta a la carpeta de trabajo. En Windows empieza por la letra de la unidad, por ejemplo `C:/Users/...`.

Y una capa la creamos nosotros mismos, llamando a la clase como llamábamos a `DistanceBand(...)`. Tomamos una capa que vive solo en memoria, sin ningún archivo: puntos en nuestro sistema de referencia de coordenadas, EPSG:25830 [7].

```python
layer = QgsVectorLayer("Point?crs=EPSG:25830", "test points", "memory")
```

Tres parámetros, como tres casillas de un estadillo: qué capa es y dónde están sus datos, el nombre de la capa en QGIS y el **proveedor**, es decir, quién lee esos datos (`memory`, la memoria).

```python
type(layer)
```

```
<class 'qgis._core.QgsVectorLayer'>
```

```python
layer.isValid()
```

```
True
```

```python
layer.name()
```

```
'test points'
```

```python
layer.crs().authid()
```

```
'EPSG:25830'
```

```python
layer.featureCount()
```

```
0
```

La capa ha salido bien, tiene nuestro nombre y nuestro sistema de referencia de coordenadas, y de momento no tiene ninguna entidad (feature). Fijémonos en los paréntesis. En nuestro intervalo, `first.label` es una casilla, sin paréntesis. En la capa, `layer.name()` es un método, con paréntesis [6]. En PyQGIS, casi todo lo que le preguntamos a un objeto son métodos. Si olvidamos los paréntesis, no obtenemos el nombre, sino el propio método:

```python
layer.name
```

```
<built-in method name of QgsVectorLayer object at 0x13384b110>
```

`layer.crs().authid()` son dos escalones: el método `crs()` devuelve un objeto de sistema de referencia de coordenadas, y este tiene su propio método `authid()`.

Con qué estadillo está hecho un objeto se puede comprobar con la función `isinstance`:

```python
isinstance(layer, QgsVectorLayer)
```

```
True
```

```python
isinstance(first, QgsVectorLayer)
```

```
False
```

```python
isinstance(first, DistanceBand)
```

```
True
```

Y esta es la respuesta a la pregunta de la lección. La capa, el proyecto y el sistema de referencia de coordenadas de QGIS son objetos de clases. `QgsVectorLayer(...)` rellena una hoja nueva, el punto abre las casillas y los métodos de la hoja, y la documentación de la API describe el estadillo: qué casillas y qué reglas lleva impresas.

## Al archivo

### El núcleo

Pasamos la clase al núcleo. Abrimos el núcleo `scripts/linereach_core.py` en el editor de la consola y cambiamos cinco cosas.

1. **La descripción del módulo:** «settings and functions» → «settings, a class and functions».
2. **Las importaciones:** como primera línea añadimos `from dataclasses import dataclass`.
3. **La clase `DistanceBand`** la ponemos después del diccionario de velocidades, antes de la primera función. En el núcleo, la clase y el método tienen descripciones (docstring), igual que las funciones.
4. **`read_bands`** ya no reúne diccionarios, sino objetos `DistanceBand`, por los nombres de las casillas. La aceptación es la misma, solo que las casillas se leen con un punto: `band.from_m` en lugar de `band["from_m"]`. La anotación de tipo de la respuesta: `list[DistanceBand]`.
5. **`band_for_distance`** ya no repite la regla del intervalo, sino que se la pregunta al intervalo: `band.contains(distance_m)`. La regla está ahora escrita en un solo sitio: en la clase.

Si en el núcleo está la función `is_near` de un ejercicio, la dejamos. El núcleo completo:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings, a class and functions, and prints nothing.
Scripts use it with "import linereach_core as core".
"""

from dataclasses import dataclass
from pathlib import Path
import csv

# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: read from the LineReach settings file config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Road speeds: LineReach settings, config/road_speeds.csv: legal limits for
# lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.

# Settings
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


@dataclass
class DistanceBand:
    """One distance band of the bands file.

    A band includes its lower boundary and excludes its upper one;
    to_m is None for the last band, which has no upper boundary.
    """
    band: int
    from_m: float
    to_m: float | None
    label: str

    def contains(self, distance_m: float) -> bool:
        """True if the distance falls into this band."""
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)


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


def to_number(text: str, where: str) -> float | None:
    """A number read from a settings file; None if the cell is empty.

    Stops with a clear message if the cell holds something that is not a number.
    """
    text = text.strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"{where}: '{text}' is not a number") from None


def read_bands(path: Path) -> list[DistanceBand]:
    """Distance bands from config/distance_bands.csv, checked before use.

    One DistanceBand per line of the file.
    Stops with a clear message if the file breaks the band rule.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_m", "to_m", "label"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        bands = []
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band_number = to_number(row["band"], where)
            if band_number is None:
                raise ValueError(f"{where}: band is empty")
            bands.append(DistanceBand(
                band=int(band_number),
                from_m=to_number(row["from_m"], where),
                to_m=to_number(row["to_m"], where),
                label=row["label"].strip(),
            ))

    if not bands:
        raise ValueError(f"{path.name}: no bands")
    for number, band in enumerate(bands, start=1):
        where = f"{path.name}, band {band.band}"
        if band.band != number:
            raise ValueError(f"{where}: bands must be numbered 1, 2, 3... in order")
        if band.from_m is None:
            raise ValueError(f"{where}: from_m is empty")
        if number == 1 and band.from_m != 0:
            raise ValueError(f"{where}: the first band must start at 0 m")
        if number > 1 and band.from_m != bands[number - 2].to_m:
            raise ValueError(f"{where}: starts at {band.from_m} m, but the band before ends at {bands[number - 2].to_m} m")
        if number < len(bands) and band.to_m is None:
            raise ValueError(f"{where}: only the last band may have no upper boundary")
        if band.to_m is not None and band.to_m <= band.from_m:
            raise ValueError(f"{where}: to_m must be greater than from_m")
    return bands


def band_for_distance(distance_m: float, bands: list[DistanceBand]) -> int | None:
    """Distance band of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    for band in bands:
        if band.contains(distance_m):
            return band.band
    return None                           # no band: check the band boundaries


def count_by_band(building_bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in building_bands:
        counts[band] = counts.get(band, 0) + 1
    return counts


def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60
```

En `read_bands`, las columnas de la línea del archivo se siguen leyendo con corchetes (`row["from_m"]`). Así tiene que ser: `row` es un diccionario que entrega el módulo `csv`, no nuestro intervalo.

### El script de comprobación

En el script de comprobación cambian cuatro líneas: aquellas en las que leía las casillas del intervalo a la manera de un diccionario. Ahora, `band.to_m`, `band.band`, `band.from_m`, `band.label`. El script de comprobación completo:

```python
# Check the LineReach core on test data.
# Run it from the Python Console editor (Run Script) after saving it,
# with the project linereach_lena.qgz open.

import importlib
from pathlib import Path

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
project_folder = Path(QgsProject.instance().homePath())          # .../linereach_lena
bands_file = project_folder.parent / "linereach" / "config" / "distance_bands.csv"
bands = core.read_bands(bands_file)

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries
expected_bands = [1, 2, 2, 3, 4, 5, 5]   # worked out by hand from the band rule

road_class = "tertiary"   # OSM 'highway' value of one road segment
segment_km = 2.4          # length of the segment


# Check the input
print(f"bands file: {bands_file.name}, {len(bands)} bands")
for band in bands:
    if band.to_m is None:
        print(f"band {band.band}: from {band.from_m} m and more, {band.label}")
    else:
        print(f"band {band.band}: from {band.from_m} m to {band.to_m} m, {band.label}")
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = core.strip_width(d_el_20kv)
strip_220kv = core.strip_width(d_el_220kv)
strip_400kv = core.strip_width(d_el_400kv)

voltage_kv = core.parse_voltage(voltage_tag)

building_bands = []               # one band per building, in the same order
for distance_m in distances_m:
    band = core.band_for_distance(distance_m, bands)
    if band is None:
        print(f"distance {distance_m} m fits no band: check the measurement and the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    building_bands.append(band)

near_count = sum([band is not None and band <= 2 for band in building_bands])
band_counts = core.count_by_band(building_bands)
band_labels = {}                  # band number -> label, from the settings file
for band in bands:
    band_labels[band.band] = band.label

speed_kmh = core.road_speeds_kmh.get(road_class)     # None if the class is not in the table
segment_min = core.segment_minutes(segment_km, speed_kmh)

# Check the result
print(f"strip: 20 kV {strip_20kv} m, 220 kV {strip_220kv} m, 400 kV {strip_400kv} m")
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(building_bands)
print(f"bands as worked out by hand: {building_bands == expected_bands}")
print(f"{near_count} of {len(building_bands)} buildings are closer than 25 m")

print(band_counts)
for band_number in band_labels:
    print(f"band {band_number} ({band_labels[band_number]}): {band_counts.get(band_number, 0)}")
in_bands_count = sum([band_counts.get(band_number, 0) for band_number in band_labels])
no_band_count = band_counts.get(None, 0)
print(f"{in_bands_count} buildings in all bands, {no_band_count} without a band, {len(distances_m)} distances")

if segment_min is None:
    print(f"road class {road_class} has no speed in the settings")
else:
    print(f"{road_class} road, {segment_km} km at {speed_kmh} km/h -> {round(segment_min, 1)} min")
```

## Lo ejecutamos

El proyecto de QGIS `linereach_lena.qgz` tiene que estar abierto. Guardamos los dos archivos, el núcleo y el script de comprobación (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux). Abrimos en el editor el script de comprobación y pulsamos **Run Script**:

```
bands file: distance_bands.csv, 5 bands
band 1: from 0.0 m to 10.0 m, under or beside the conductors
band 2: from 10.0 m to 25.0 m, very close
band 3: from 25.0 m to 50.0 m, close
band 4: from 50.0 m to 100.0 m, near
band 5: from 100.0 m and more, beyond 100 m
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

Ahora que el núcleo está en memoria, miramos en la consola los intervalos del archivo de intervalos. Si QGIS se ha reiniciado entretanto y la consola no conoce `core`, primero ejecutamos el script de comprobación (**Run Script**): importará el núcleo. La línea de `bands` es larga, pero cabe entera en una sola celda:

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
bands[0]
```

```
DistanceBand(band=1, from_m=0.0, to_m=10.0, label='under or beside the conductors')
```

```python
bands[4]
```

```
DistanceBand(band=5, from_m=100.0, to_m=None, label='beyond 100 m')
```

```python
type(bands[0])
```

```
<class 'linereach_core.DistanceBand'>
```

La clase de un módulo lleva el nombre del módulo, como esperábamos. La regla del intervalo se la preguntamos al propio intervalo, en su límite superior:

```python
bands[1].contains(24.9), bands[1].contains(25.0)
```

```
(True, False)
```

## Comprobamos el resultado por una segunda vía

**Las mismas respuestas.** La reforma no debía cambiar ni una cifra, solo la estructura del núcleo. Comparamos las 27 líneas de la salida con las que anotamos en la «Preparación». Coinciden línea a línea. Por tanto, `contains` calcula con la misma regla que las condiciones anteriores de `band_for_distance`, y la aceptación lee el mismo archivo de intervalos.

**La aceptación sigue en su sitio.** Estropeamos el archivo de intervalos como hicimos con la aceptación: en el segundo intervalo (la tercera línea del archivo) ponemos el límite inferior `12` en lugar de `10` y guardamos. **Run Script** se detendrá:

```
ValueError: distance_bands.csv, band 2: starts at 12.0 m, but the band before ends at 10.0 m
```

El mismo mensaje que antes de la reforma, solo que ahora las cifras se leen con un punto. Volvemos a poner `10` y guardamos el archivo.

## Dato curioso

En Python todo es un objeto, no solo nuestras hojas. El número `4.2` es un objeto de la clase `float`; un texto, de la clase `str`; una lista, de la clase `list`. Por eso los textos tienen métodos: `"30000;12000".split(";")` es el método `split` del estadillo `str`, y `text.strip()` en `to_number` es el método `strip` del mismo estadillo. En todas las lecciones anteriores usábamos clases ajenas. Hoy, por primera vez, hemos impreso una propia.

## Secretos del programador

**Una clase para datos que tienen reglas.** Si en el código las mismas casillas van siempre juntas (un intervalo: número, desde, hasta, etiqueta) y hay una regla sobre ellas, son candidatas a una clase. Si es solo un conjunto de cifras para una vez, basta con un diccionario.

**Primero, `@dataclass`.** Para una clase que sobre todo guarda casillas, `@dataclass` es más corto y más honrado que un `__init__` a mano: las casillas se ven en un solo sitio, la hoja se muestra a sí misma y la comparación es por las cifras [3].

**Una reforma se comprueba con la respuesta de antes.** Hemos cambiado la estructura del núcleo, no sus respuestas. La mejor comprobación de una reforma así son las mismas cifras de prueba y la misma salida, línea por línea. Por eso conviene guardar la salida del script de comprobación antes de modificar nada.

**Los paréntesis en PyQGIS.** Si en la respuesta se ve `<built-in method ...>`, hemos olvidado los paréntesis después del método.

## Términos nuevos

| Término | Qué significa |
|---|---|
| class (clase) | el estadillo: qué casillas tendrá un objeto y qué reglas hay sobre ellas |
| object, instance (objeto, instancia) | una hoja rellenada, hecha según una clase |
| attribute (atributo de un objeto) | una casilla del objeto: `first.from_m`; no confundir con los atributos de la tabla de atributos de una capa de QGIS |
| method (método) | una función dentro de una clase; recibe su objeto como primer parámetro |
| `self` | el nombre del primer parámetro de un método: el propio objeto; es una costumbre, no una palabra clave [2] |
| `__init__` | método especial que Python llama por sí mismo al crear un objeto |
| `@dataclass` | decorador del módulo `dataclasses`: escribe por sí solo `__init__`, la representación y la comparación del objeto por sus casillas |
| decorator (decorador) | una línea `@nombre` encima de una clase o una función que la entrega a esa función para que la complete |
| `isinstance` | comprobación de con qué clase está hecho un objeto |
| provider (proveedor) | la parte de QGIS que lee los datos de una capa: un archivo, un servicio web, la memoria (`memory`) |

## Si algo falla

Todos los mensajes son de Python 3.12 dentro de QGIS 4.4 [1].

**`TypeError: DistanceBand.__init__() takes 4 positional arguments but 5 were given`**: en `def __init__` se ha olvidado `self`. Python pone de todos modos el objeto en primer lugar, y resulta un parámetro más de los que hay escritos.

**`TypeError: DistanceBand.contains() takes 1 positional argument but 2 were given`**: en `def contains` se ha olvidado el parámetro `self`. La causa es la misma: Python pone el objeto en primer lugar, y llega un valor más que los parámetros escritos.

**`TypeError: 'DistanceBand' object is not subscriptable`**: leemos el intervalo a la manera de un diccionario, `band["to_m"]`. Ahora es `band.to_m`. Suele pasar en código propio escrito antes de la reforma: en un ejercicio o en un script nuestro.

**`AttributeError: 'DistanceBand' object has no attribute 'to_n'. Did you mean: 'to_m'?`**: una errata en el nombre de la casilla, `band.to_n`. Python mismo sugiere un nombre parecido. Lo comparamos con las casillas de la clase: `band`, `from_m`, `to_m`, `label`.

**`SyntaxError: multiple statements found while compiling a single statement`**: en una sola celda de la consola se han pegado dos órdenes separadas, por ejemplo la línea `x = {}` y un bucle `for` debajo. La consola acepta una orden cada vez: las pegamos de una en una.

**`<built-in method name of QgsVectorLayer object at 0x...>`** en lugar del nombre: se han olvidado los paréntesis, `layer.name()`.

**`NameError: name 'dataclass' is not defined`**: en la consola o en el núcleo falta la línea `from dataclasses import dataclass`.

## Sus datos

La clase `DistanceBand` no depende del municipio: guarda lo que está escrito en el archivo de intervalos. Si en su territorio los límites son otros (en una ciudad, digamos, `0, 5, 15, 30, 60`), cámbielos en el archivo de intervalos, no en el código. Ejecute el script de comprobación: las líneas `band ...: from ... m to ... m` mostrarán los nuevos límites. La línea `bands as worked out by hand` pasará a `False`, porque las respuestas esperadas `expected_bands` se calcularon a mano para nuestros límites. Para los nuevos límites hay que volver a calcularlas a mano con la misma regla.

## Tres preguntas para pensar

1. ¿En qué se diferencia una clase de un objeto? Responda con el ejemplo de la libreta de campo.

:::{dropdown} Respuesta
La clase es el estadillo: qué casillas y qué reglas tendrá cada hoja. El objeto es una hoja rellenada con sus propias cifras. `DistanceBand` es una sola, y los intervalos hechos con ella son cinco, cada uno con sus propios límites.
:::

2. ¿Por qué en la llamada `first.contains(4.2)` hay un solo número, y el método tiene dos parámetros?

:::{dropdown} Respuesta
El primer parámetro, `self`, lo pone Python por su cuenta: es el objeto que va delante del punto, `first`. La llamada significa lo mismo que `DistanceBand.contains(first, 4.2)`.
:::

3. ¿Para qué hemos pasado la regla del intervalo de `band_for_distance` al método `contains`?

:::{dropdown} Respuesta
Para que la regla viva junto a los datos a los que se refiere y esté escrita en un solo sitio. `band_for_distance` ahora solo recorre los intervalos y se lo pregunta a cada uno, y cómo decidirlo lo sabe el propio intervalo. Si cambia la regla, corregimos una línea de la clase.
:::

## Tres ejercicios

1. Añada a la clase `DistanceBand` un método `width` que devuelva la anchura del intervalo en metros y, para el último intervalo, que no tiene límite superior, `None`. Guarde el núcleo, ejecute el script de comprobación (importará el núcleo nuevo) y obtenga en la consola las anchuras de todos los intervalos con una sola línea.

:::{dropdown} Respuesta
En la clase, después de `contains`:

```python
    def width(self) -> float | None:
        """Width of the band in metres; None for the last band."""
        if self.to_m is None:
            return None
        return self.to_m - self.from_m
```

En la consola, después de **Run Script**:

```python
bands = core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv")
```

```python
[band.width() for band in bands]
```

```
[10.0, 15.0, 25.0, 50.0, None]
```

Las anchuras crecen de un intervalo a otro: 10, 15, 25 y 50 metros.
:::

2. Con la tabla del 112: ¿cuántos registros de incidencias hay en Lena cada año? Ejecute el script del prólogo `scripts/03_09_prologue_numbers.py` (**Run Script**): después, en la consola está la lista de filas de la tabla, `rows`. Cuente los registros por años con un diccionario y compruebe la suma por una segunda vía.

:::{dropdown} Respuesta
De una en una. Los dos bucles son bloques: después de la última línea de cada uno pulsamos **Enter** otra vez, en una línea vacía.

```python
by_year = {}
```

```python
for row in rows:
    if row["Concejo"] == "Lena":
        year = row["Fecha"].split("/")[2]
        by_year[year] = by_year.get(year, 0) + int(row["Número de incidencias"])
```

```python
for year in sorted(by_year):
    print(year, by_year[year])
```

```
2012 1
2013 23
2014 28
2015 37
2016 31
2017 31
2018 98
2019 54
2020 27
2021 45
2022 46
2023 43
2024 43
2025 58
2026 52
```

```python
sum(by_year.values())
```

```
617
```

La suma por años es igual al total de Lena del script del prólogo, 617 registros. Las filas de Lena son menos, 584: una fila puede contener varios registros. Cada registro cuenta exactamente en un año. Destaca 2018, con 98 registros. Veinte de ellos son de un solo día, el 28 de octubre de 2018, el día de la nevada temprana del prólogo. 2012 y 2013 no se pueden comparar con los demás: parece que en los primeros años se registraba de otra manera, y 2012 y 2026 además están incompletos: la tabla empieza el 15 de junio de 2012 y termina el 19 de noviembre de 2026. Y son registros de llamadas, no daños comprobados. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
:::

3. ¿Cuántos minutos se tarda en recorrer 1,5 km por una calle de clase `residential`? Calcúlelo con la función del núcleo `segment_minutes` y la velocidad del diccionario de velocidades, redondeando a las décimas. ¿Qué responderá la función para la clase `footway`, y por qué?

:::{dropdown} Respuesta
```python
round(core.segment_minutes(1.5, core.road_speeds_kmh.get("residential")), 1)
```

```
1.8
```

1,5 / 50 × 60 = 1,8 minutos. Sin `round`, Python mostrará `1.7999999999999998`: la fracción 1,5 / 50 no se puede escribir exactamente en binario.

```python
print(core.segment_minutes(1.5, core.road_speeds_kmh.get("footway")))
```

```
None
```

La clase `footway` (senda peatonal) no está en el diccionario de velocidades, `get` devuelve `None`, y `segment_minutes`, ante `None`, responde honradamente `None`. Un camión de bomberos no circula por una senda peatonal, y no debemos calcularle un tiempo.
:::

## Notas y fuentes

1. Las respuestas del código y los mensajes de error los obtuvimos el 10.12.2026 en QGIS 4.4.0 (Python 3.12.11, macOS). Las direcciones de los objetos (`0x...`) y las rutas son distintas en cada caso. Las celdas añadidas después se ejecutaron el 27.12.2026 en Python 3.13: son Python puro y sus respuestas no dependen de la versión.
2. Python Software Foundation, «The Python Tutorial», 9. Classes, 9.3 A First Look at Classes: la sintaxis de una clase, `__init__`, los atributos, los métodos, `self` como convención. <https://docs.python.org/3/tutorial/classes.html>
3. Python Software Foundation, «dataclasses — Data Classes»: el decorador `@dataclass`, los métodos que crea, `__init__`, la representación y la comparación; las anotaciones de tipo no se comprueban. <https://docs.python.org/3/library/dataclasses.html>
4. Python Software Foundation, «code — Interpreter base classes»: `InteractiveInterpreter`, el espacio de nombres con `__name__ = '__console__'`. <https://docs.python.org/3/library/code.html>
5. QGIS Python API 4.4, clase `QgsProject`, método `instance()`. <https://qgis.org/pyqgis/4.4/core/QgsProject.html>
6. QGIS Python API 4.4, clase `QgsVectorLayer`: `isValid()`, `name()`, `crs()`, `featureCount()`. <https://qgis.org/pyqgis/4.4/core/QgsVectorLayer.html>
7. PyQGIS Developer Cookbook, Using Vector Layers, Memory provider. <https://docs.qgis.org/4.4/en/docs/pyqgis_developer_cookbook/vector.html>
8. Repositorio del libro, archivos de referencia de las lecciones: `code/ch03/03_08_linereach_core.py` y `code/ch03/03_08_check_core.py`. <https://github.com/ElviraGD-lab/field-to-code-pyqgis/tree/main/code/ch03>
