---
title: "La configuración desde un archivo: primero la aceptación, después el cálculo"
---

## Dónde lo dejamos

Tenemos dos carpetas, una al lado de la otra, dentro de una misma carpeta del ordenador:

```text
<home>/
├── linereach/                      <- tool folder
│   ├── CHECKS.md
│   ├── config/
│   │   ├── distance_bands.csv
│   │   └── road_speeds.csv
│   └── docs/
└── linereach_lena/                 <- workspace
    ├── linereach_lena.qgz
    ├── data/
    ├── output/
    └── scripts/
        ├── 02_02_project.py
        ├── linereach_core.py
        └── check_core.py
```

Hoy nos hacen falta siete de estos archivos y carpetas. Para no confundirnos, cada uno tiene un solo nombre, y así lo llamaremos hasta el final del libro:

| Archivo o carpeta | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach` | **carpeta de la herramienta** | el futuro complemento: documentos, configuración, código comprobado |
| `linereach_lena` | **carpeta de trabajo** | el proyecto de QGIS, los datos y las pruebas para Lena |
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo |
| `scripts/linereach_core.py` | **núcleo** | módulo: la configuración y las funciones de LineReach; por sí mismo no imprime nada |
| `scripts/check_core.py` | **script de comprobación** | archivo que importa el núcleo, calcula con las cifras de prueba e imprime 21 líneas, entre ellas `bands as worked out by hand: True` |
| `config/distance_bands.csv` | **archivo de intervalos** | archivo de configuración: los límites y las etiquetas de los cinco intervalos de distancia |
| `config/road_speeds.csv` | **archivo de velocidades** | archivo de configuración: la velocidad de cada clase de carretera |

Ahora el núcleo tiene cinco funciones: `strip_width`, `parse_voltage`, `band_for_distance`, `count_by_band`, `segment_minutes`. Si en un ejercicio anterior añadimos al núcleo una sexta, `is_near`, la dejamos donde está: hoy no estorba.

## Preparación: ¿está en su sitio el archivo de intervalos?

Toda la lección se apoya en el archivo de intervalos, así que primero comprobamos que existe. Abrimos VS Code, en él **File → Open Folder…**, y elegimos la carpeta de la herramienta `linereach`. En el panel **Explorer**, a la izquierda, tiene que estar la carpeta `config`, y dentro, `distance_bands.csv`. Hacemos clic en el archivo. Tiene seis líneas:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

**Si no está la carpeta `config` o el archivo**, los creamos ahora. Pasamos el ratón por el nombre de la carpeta `LINEREACH`, arriba del panel **Explorer**, pulsamos **New Folder…** y llamamos a la carpeta `config`. La seleccionamos, pulsamos **New File…**, llamamos al archivo `distance_bands.csv`, pegamos en él estas seis líneas y guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux). Las líneas se escriben sin espacios después de las comas. En la quinta línea, entre `100` y `beyond`, hay dos comas seguidas: el quinto intervalo no tiene límite superior.

## Qué queremos saber

Ahora mismo los límites de los intervalos están escritos en dos sitios: en el archivo de intervalos y en el núcleo, en nueve líneas `band1_from_m = 0.0` y siguientes, más el diccionario de etiquetas `band_labels`. Dos sitios para una misma regla es justo de lo que huíamos cuando hicimos las funciones. Alguien corrige el archivo de intervalos, se olvida del núcleo, y la herramienta calcula con unos límites y en el informe muestra otros.

Hoy los límites se quedarán solo en el archivo de intervalos, y el núcleo los leerá de allí. Pero el archivo lo escribe una persona, y las personas se equivocan: en lugar de un cero teclean la letra O, se saltan una celda, dejan un hueco entre intervalos. Por eso el núcleo no se limitará a leer el archivo de intervalos, sino que lo **aceptará**: comprobará cada línea según la regla de los intervalos y, si hay un error, se detendrá indicando el lugar exacto (archivo y línea).

La comprobación de la lección es doble:
- el script de comprobación imprime las mismas respuestas que antes;
- un archivo de intervalos estropeado detiene el cálculo con un mensaje que deja ver enseguida qué línea es y qué tiene de malo.

## La idea de la lección: la aceptación de la libreta de campo

Cuando una libreta de campo llega al gabinete, no se calcula enseguida. Primero viene la aceptación: si están rellenas todas las columnas, si se leen las cifras, si no falta nada entre dos PK, si cuadra la numeración. Si algo no está bien, la libreta se devuelve con una nota: «pág. 3, columna "lectura": ilegible». El técnico de gabinete no se inventa la cifra: un número inventado estropearía todo lo que se calcule después.

Con el archivo de intervalos pasa lo mismo:

```text
 distance_bands.csv          read_bands()                  band_for_distance()
 (the field book)      -->   (acceptance)            -->   (the calculation)
                             - is every cell readable?
                             - is the numbering 1, 2, 3...?
                             - no gap between bands?
                             - only the last band open?
                                   |
                                   | something is wrong
                                   v
                             STOP: "distance_bands.csv, line 3: '1O' is not a number"
```

| En el gabinete | En Python |
|---|---|
| la libreta | el archivo de intervalos `distance_bands.csv` |
| encontrar la libreta en la estantería | la ruta del archivo: `Path` |
| abrir la libreta y cerrarla al terminar | `with open(...)` |
| leer la libreta por columnas | el módulo `csv`: cada línea es un diccionario «columna → valor» |
| un valor escrito a lápiz todavía no es un número | una celda siempre es texto; el número lo saca de ella `float` |
| la aceptación según las reglas | las comprobaciones dentro de la nueva función del núcleo `read_bands` |
| devolver la libreta con una nota | `raise ValueError("...")` |
| «ilegible» → una nota propia y clara | `try` / `except` |

## Primero corregimos una idea

Parece natural que un buen programa no deba pararse con un error: ve una celda mala, se la salta y sigue adelante. Para la configuración, eso es falso.

**En pocas palabras:** un error en la configuración tiene que detener el cálculo en voz alta e indicando el lugar. Un error que se salta en silencio da números falsos que parecen buenos.

Un ejemplo. En el archivo de intervalos, en la segunda línea de intervalos, pone `1O` en lugar de `10`: la letra O en lugar del cero.

| | El programa «no se para» | El programa se detiene |
|---|---|---|
| qué hace con `1O` | se salta la línea o pone 0 | se detiene |
| qué ve la persona | una tabla con números, como siempre | `distance_bands.csv, line 3: '1O' is not a number` |
| qué pasa con un edificio a 12 m | si se saltó la línea, no cae en ningún intervalo; si puso 0, cae en el suyo solo por casualidad. Y nadie lo sabe | no hay cálculo mientras no se corrija el archivo |
| cuánto cuesta encontrar el error | no se sabe: quizá nunca se encuentre | un minuto: abrir el archivo, línea 3 |

Para una herramienta que debe ayudar a decidir adónde ir primero, la variante silenciosa es inadmisible. Por eso hoy no aprendemos a evitar los errores, sino a hacerlos **ruidosos y con el lugar exacto**.

Dónde irá el código nuevo: leer y aceptar el archivo de intervalos es una regla de la herramienta, no necesita el mapa, así que va al núcleo. Y la ruta del archivo de intervalos el script de comprobación la tomará del proyecto de QGIS.

Las piezas las tecleamos en la consola. Abrimos el proyecto de QGIS `linereach_lena.qgz` y después **Plugins → Python Console**.

## Pieza 1. Dónde está el archivo: `Path`

La ruta de un archivo no es un simple texto, sino una dirección hecha de partes: una carpeta, dentro otra carpeta, dentro un archivo. En Python, para eso está `Path`, del módulo `pathlib` [1]. En la consola de QGIS, `Path` ya está importado. En nuestros archivos lo importaremos con la línea `from pathlib import Path`.

El punto de partida es la carpeta de trabajo. Su dirección la conoce el proyecto de QGIS, así que el proyecto tiene que estar abierto:

```python
project_folder = Path(QgsProject.instance().homePath())
```

```python
project_folder
```

```
PosixPath('/Users/<name>/linereach_lena')
```

En cada ordenador saldrá una ruta propia. Lo único que importa es que la carpeta de la herramienta y la carpeta de trabajo estén una al lado de la otra. `PosixPath` es el aspecto que tiene `Path` en macOS y Linux. En Windows saldrá `WindowsPath('C:/...')` (según la documentación; no lo hemos comprobado en nuestro ordenador). A partir de aquí, el código es el mismo en todos los sistemas.

La ruta tiene partes:

```python
project_folder.name
```

```
'linereach_lena'
```

```python
project_folder.parent
```

```
PosixPath('/Users/<name>')
```

`name` es la última parte de la dirección, y `parent`, la carpeta en la que está. Normalmente, `parent` es la carpeta personal. La carpeta de la herramienta está al lado de la carpeta de trabajo, es decir, dentro del mismo `parent`. Montamos la dirección del archivo de intervalos:

```python
bands_file = project_folder.parent / 'linereach' / 'config' / 'distance_bands.csv'
```

```python
bands_file
```

```
PosixPath('/Users/<name>/linereach/config/distance_bands.csv')
```

La barra `/` entre las partes no es aquí una división, sino «entrar en»: desde la carpeta, entrar en `linereach`, después en `config`, y después tomar el archivo. En Windows, Python pondrá por su cuenta barras invertidas en la dirección, y nosotros siempre escribimos `/` [1].

Antes de abrirlo, preguntamos si el archivo está en su sitio:

```python
bands_file.exists()
```

```
True
```

**Si sale `False`**, en esa dirección no hay ningún archivo, y abrirlo no sirve de nada: `open` se detendrá con `FileNotFoundError` y dará la misma dirección. Comparamos la dirección con lo que se ve en el Finder en macOS, en el Explorador de archivos en Windows o en el gestor de archivos en Linux: si `linereach` y `linereach_lena` están una al lado de la otra, si dentro de `linereach` hay una carpeta `config`, si el archivo se llama así. Si el archivo no existe, lo creamos como en el apartado «Preparación» y volvemos a preguntar `exists()`.

El nombre del archivo y su extensión:

```python
bands_file.name, bands_file.suffix
```

```
('distance_bands.csv', '.csv')
```

```text
<parent>                                                 <- project_folder.parent
├── linereach_lena                                       <- project_folder
│   └── linereach_lena.qgz
└── linereach
    └── config
        └── distance_bands.csv                           <- bands_file
```

¿Por qué montamos la dirección a partir del proyecto de QGIS en lugar de escribirla entera a mano? La dirección completa empieza por `/Users/<name>/...`, donde `<name>` es el nombre de usuario, distinto en cada ordenador, y en Windows ahí va el disco `C:`. A partir del proyecto, la dirección se monta bien para cualquiera que tenga las dos carpetas una al lado de la otra.

## Pieza 2. Abrir y leer: `with open` y `csv`

Un archivo se abre, se lee y, sin falta, se cierra. Un archivo abierto ocupa recursos del sistema, y olvidarse de cerrarlo es un error frecuente. Por eso se abre con `with`: cierra el archivo por sí solo cuando termina el bloque, aunque dentro ocurra un error [3].

No hace falta separar el CSV por las comas a mano: Python tiene el módulo `csv` [2]. Su `DictReader` toma la primera línea del archivo como los nombres de las columnas y entrega cada línea siguiente como un diccionario «columna → valor». Primero importamos el módulo, con una orden aparte:

```python
import csv
```

El bloque `with` ocupa dos líneas. En la consola, después de la primera línea, la de los dos puntos, aparecerá `...`: la consola espera la continuación. Tecleamos la segunda línea con una sangría de cuatro espacios y después pulsamos **Enter** otra vez, en una línea vacía: así la consola entiende que el bloque ha terminado.

```python
with open(bands_file, encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))

```

Repasamos la línea del `with`:
- `open(bands_file, ...)` abre el archivo;
- `encoding='utf-8'` dice en qué codificación están escritas las letras. La indicamos siempre: si no, en Windows Python puede elegir otra codificación (según la documentación; no lo hemos comprobado en nuestro ordenador);
- `newline=''` es lo que pide la documentación del módulo `csv`: los saltos de línea los interpreta él mismo [2];
- `as f`: el archivo abierto recibe el nombre `f`;
- los dos puntos y la sangría, como en `for` y `def`: todo lo que va con sangría trabaja con el archivo abierto.

En la segunda línea, `csv.DictReader(f)` lee el archivo por columnas, y `list(...)` reúne en una sola lista todas las líneas que entrega.

Las líneas son cinco: el encabezado no cuenta.

```python
len(rows)
```

```
5
```

```python
rows[0]
```

```
{'band': '1', 'from_m': '0', 'to_m': '10', 'label': 'under or beside the conductors'}
```

```python
rows[4]
```

```
{'band': '5', 'from_m': '100', 'to_m': '', 'label': 'beyond 100 m'}
```

Fijémonos en las comillas: `'1'`, `'0'`, `'10'`. **Todos los valores son texto**, también las cifras. El archivo no sabe qué es un número: solo contiene caracteres. El número del intervalo también ha llegado como texto, `'1'`, y en el diccionario de etiquetas la clave era el número `1`: un número y un texto de una cifra son claves distintas. Así que también habrá que convertir el número del intervalo en número. Y en el quinto intervalo, `to_m` es un texto vacío, `''`.

El archivo ya está cerrado: el bloque `with` ha terminado.

```python
f.closed
```

```
True
```

## Pieza 3. Del texto al número, y la celda vacía

Un número a partir de un texto lo saca `float`:

```python
float(rows[0]['to_m'])
```

```
10.0
```

Pero de una celda vacía o de la letra O, no:

```python
float(rows[4]['to_m'])
```

```
ValueError: could not convert string to float: ''
```

```python
float('1O')
```

```
ValueError: could not convert string to float: '1O'
```

Estos dos errores son a propósito: en la consola se puede seguir tecleando después de ellos. Son dos casos distintos, y hay que tratarlos de forma distinta:

| Celda | Qué significa | Qué hacemos |
|---|---|---|
| `'10'`, `' 25 '` | un número, quizá con espacios | quitamos los espacios de los extremos y lo convertimos en número |
| `''` | la columna está vacía a propósito: el último intervalo no tiene límite superior | respondemos `None`, una raya |
| `'1O'` | un error en la libreta | nos detenemos y decimos dónde |

Los espacios de los extremos los quita el método de texto `strip`:

```python
' very close '.strip()
```

```
'very close'
```

Con la tercera fila de la tabla hay una pega. `float` ya se detiene, pero su mensaje, `could not convert string to float: '1O'`, no dice lo principal: en qué archivo y en qué línea. Para atrapar el error y cambiar la nota por la nuestra está la pareja `try` / `except` [4]. Es un bloque de cuatro líneas: lo tecleamos con las sangrías tal como está escrito y, después de la última línea, pulsamos **Enter** otra vez, en una línea vacía.

```python
try:
    float('1O')
except ValueError:
    print('not a number')

```

```
not a number
```

Se lee así: «**intenta** ejecutar lo que está bajo `try`; si ahí ocurre un `ValueError`, **en lugar** de detenerte, ejecuta lo que está bajo `except`». El error queda atrapado, y el programa sigue adelante.

Pero atrapar el error para seguir adelante es justo lo que no podemos hacer: la idea de la lección dice que una celda mala tiene que detener el cálculo. La atraparemos solo para **detenernos de nuevo, pero con nuestra propia nota**. Para eso está `raise`, «lanzar un error». Así sale la nueva función del núcleo `to_number`. La escribiremos en el núcleo en el apartado «Al archivo»; de momento, la leemos:

```python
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
```

Paso a paso, para tres celdas:

| Línea de la función | `' 25 '` | `''` | `'1O'` |
|---|---|---|---|
| `text = text.strip()` | `'25'` | `''` | `'1O'` |
| `if text == "": return None` | no | **sí** → `None`, fin | no |
| `try: return float(text)` | **`25.0`**, fin | — | error `ValueError` |
| `except ValueError: raise ...` | — | — | **se detiene** con nuestra nota |

`where` es el segundo parámetro, «dónde estamos»: el nombre del archivo y el número de línea. La función no sabe por sí misma de dónde viene la celda: se lo dice quien la llama.

`from None`, al final, significa «no mostrar el error original de `float`». Nuestra nota ya lo explica, y dos errores seguidos solo confunden.

`to_number` podremos comprobarla en la consola al final de la lección, cuando ya esté en el núcleo.

## Pieza 4. Una aceptación propia: `raise` según la regla de los intervalos

Que las celdas se lean no quiere decir todavía que la libreta esté bien. En el archivo de intervalos puede haber números de verdad que incumplan la regla de los intervalos. Por ejemplo, `3,30,50,close`: todo se lee, pero entre 25 y 30 metros queda un hueco. Un edificio a 27 m no caerá en ninguna parte.

Por eso, después de leer, comprobamos la libreta entera. La regla de los intervalos del pliego de condiciones de la herramienta [6] la convertimos en una lista de comprobaciones:

| Qué comprobamos | Por qué | Nota si hay error |
|---|---|---|
| las columnas del encabezado son exactamente `band, from_m, to_m, label` | si no, el código buscará columnas que no son | `the columns must be [...], found [...]` |
| los números van 1, 2, 3… seguidos | el número del intervalo es su nombre en los informes | `bands must be numbered 1, 2, 3... in order` |
| cada uno tiene `from_m` | el límite inferior existe siempre | `from_m is empty` |
| el primero empieza en 0 m | si no, los edificios pegados a la línea no caerán en ninguna parte | `the first band must start at 0 m` |
| cada uno empieza donde terminó el anterior | ni hueco ni solape | `starts at 30.0 m, but the band before ends at 25.0 m` |
| sin límite superior, solo el último | si no, más allá de él no empezaría nada | `only the last band may have no upper boundary` |
| el límite superior es mayor que el inferior | un intervalo no puede estar vacío ni del revés | `to_m must be greater than from_m` |

Cada comprobación es un `if` y un `raise`, por ejemplo:

```python
if number > 1 and band["from_m"] != bands[number - 2]["to_m"]:
    raise ValueError(f"{where}: starts at {band['from_m']} m, but the band before ends at {bands[number - 2]['to_m']} m")
```

`raise` detiene la función al momento, como `return`, solo que en lugar de dar una respuesta lanza un error. Las líneas de debajo no se ejecutan, y el cálculo entero tampoco. En el ejemplo, `number` es el número de orden del intervalo, desde uno, y las posiciones de la lista se cuentan desde cero; por eso el intervalo anterior es `bands[number - 2]`.

Para que la nota nombre la línea del archivo, hace falta el número de línea. Lo da la función integrada `enumerate`, «numerar» [5]:

```python
list(enumerate(['a', 'b', 'c'], start=2))
```

```
[(2, 'a'), (3, 'b'), (4, 'c')]
```

Entrega pares «número, elemento». Empezamos por 2 porque la primera línea del archivo es el encabezado, y el intervalo 1 está escrito en la segunda línea. Las dos partes de cada par, como los pares de un diccionario en el bucle sobre `items()`, se reparten entre dos nombres: `for line_number, row in enumerate(...)`.

## Pieza 5. Cómo leer un mensaje de error

Cuando `raise` detiene el cálculo, Python imprime un **traceback**, un «rastro»: por qué líneas de qué archivos pasó el código hasta llegar al error. Esto es lo que sale si en el archivo de intervalos, en la segunda línea de intervalos, escribimos `1O` en lugar de `10` y ejecutamos el script de comprobación:

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../scripts/check_core.py", line 15, in <module>
    bands = core.read_bands(bands_file)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 91, in read_bands
    "from_m": to_number(row["from_m"], where),
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 69, in to_number
    raise ValueError(f"{where}: '{text}' is not a number") from None
ValueError: distance_bands.csv, line 3: '1O' is not a number
```

Los signos `^^^` debajo de una línea de código señalan qué parte de ella se estaba ejecutando cuando se produjo el error.

**Se lee de abajo arriba** [4]:

```text
ValueError: distance_bands.csv, line 3: '1O' is not a number   <- 1. WHAT went wrong (read this first)
  File ".../linereach_core.py", line 69, in to_number           <- 2. WHERE it stopped
  File ".../linereach_core.py", line 91, in read_bands          <- 3. who called it
  File ".../check_core.py", line 15, in <module>                <- 4. ...and who called that: our script
"most recent call last"                                         <- the newest step is at the bottom
```

1. **La última línea dice qué ha pasado.** En ella ya está todo lo necesario: el archivo, la línea, el valor malo. Casi siempre no hace falta leer más.
2. **La línea de encima dice dónde se detuvo**: la función `to_number`, línea 69 del núcleo.
3. **Más arriba, quién llamó a quién**: a `to_number` la llamó `read_bands`, y a esta, el script de comprobación en la línea 15.

La primera línea del rastro, `File "<input>", line 1`, es la línea auxiliar `exec(...)` con la que QGIS ejecuta el script. Los números de línea pueden salir distintos en cada caso, por ejemplo si en el núcleo hay comentarios propios o líneas en blanco por encima de estas funciones. En el esquema de arriba las líneas con las marcas `^^^` se han omitido para abreviar.

Si no hubiéramos atrapado el error de `float`, en la última línea estaría `could not convert string to float: '1O'`: qué está mal se entiende, pero dónde, no. Todo el trabajo de la pieza 3 sirve para que la primera línea que leemos del rastro responda a la vez al «qué» y al «dónde».

## Al archivo

### El núcleo

Abrimos el núcleo `scripts/linereach_core.py` en el editor de la consola (botón **Show Editor** del panel Python Console, y después abrimos el archivo) y cambiamos cuatro cosas.

1. **Debajo de la descripción del módulo**, dos líneas de importación: `from pathlib import Path` (para la anotación de tipo) e `import csv` (para la lectura).
2. **De la configuración quitamos** las nueve líneas de límites `band1_from_m … band5_from_m` y el diccionario de etiquetas `band_labels`: a partir de ahora viven solo en el archivo de intervalos. Las velocidades `road_speeds_kmh` se quedan de momento en el núcleo. En el comentario que hay sobre la configuración cambiamos las líneas de los intervalos, como en el texto de abajo.
3. **Añadimos dos funciones** después de `parse_voltage`: `to_number`, de la pieza 3, y `read_bands`, que lee el archivo de intervalos y lo acepta según la tabla de la pieza 4.
4. **Cambiamos `band_for_distance`**: en lugar de cinco `if` con los límites escritos en el núcleo, recibe los intervalos como segundo parámetro y los recorre con un bucle. La regla es la misma: el límite inferior entra, el superior no. Solo que ahora hay tantos intervalos como haya en el archivo de intervalos.

Y un detalle: en `count_by_band` el parámetro se llamaba `bands`. Ahora `bands` son los intervalos del archivo de intervalos, así que la lista de respuestas por edificio la renombramos `building_bands`, para no confundir dos listas distintas.

Si en el núcleo está `is_near`, la dejamos en su sitio. El núcleo completo:

```python
"""LineReach core: rules and calculations that need no map.

A module: it only defines settings and functions and prints nothing.
Scripts use it with "import linereach_core as core".
"""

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


def read_bands(path: Path) -> list[dict]:
    """Distance bands from config/distance_bands.csv, checked before use.

    One dict per band: band, from_m, to_m (None for the last band), label.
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
            bands.append({
                "band": int(band_number),
                "from_m": to_number(row["from_m"], where),
                "to_m": to_number(row["to_m"], where),
                "label": row["label"].strip(),
            })

    if not bands:
        raise ValueError(f"{path.name}: no bands")
    for number, band in enumerate(bands, start=1):
        where = f"{path.name}, band {band['band']}"
        if band["band"] != number:
            raise ValueError(f"{where}: bands must be numbered 1, 2, 3... in order")
        if band["from_m"] is None:
            raise ValueError(f"{where}: from_m is empty")
        if number == 1 and band["from_m"] != 0:
            raise ValueError(f"{where}: the first band must start at 0 m")
        if number > 1 and band["from_m"] != bands[number - 2]["to_m"]:
            raise ValueError(f"{where}: starts at {band['from_m']} m, but the band before ends at {bands[number - 2]['to_m']} m")
        if number < len(bands) and band["to_m"] is None:
            raise ValueError(f"{where}: only the last band may have no upper boundary")
        if band["to_m"] is not None and band["to_m"] <= band["from_m"]:
            raise ValueError(f"{where}: to_m must be greater than from_m")
    return bands


def band_for_distance(distance_m: float, bands: list[dict]) -> int | None:
    """Distance band of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    for band in bands:
        if band["from_m"] <= distance_m and (band["to_m"] is None or distance_m < band["to_m"]):
            return band["band"]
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

`read_bands` paso a paso, de arriba abajo:

| Parte | Qué hace |
|---|---|
| `with open(...) as f:` | abre la libreta; la cerrará por sí sola cuando termine el bloque |
| `reader = csv.DictReader(f)` | lee el archivo por columnas; la primera línea son los nombres de las columnas |
| `if reader.fieldnames != columns: raise` | primero cotejamos el encabezado: si las columnas no son las que tocan, no tiene sentido seguir leyendo |
| `for line_number, row in enumerate(reader, start=2):` | recorre las líneas del archivo, con su número de línea |
| `where = f"{path.name}, line {line_number}"` | el lugar para las notas: «archivo, línea» |
| `to_number(...)` para las tres columnas numéricas | texto → número, vacía → `None`, error → se detiene indicando el lugar |
| `"band": int(band_number)` | el número llegó como texto `'1'`, `to_number` dio `1.0`, e `int` lo convierte en el entero `1`, como las claves de las etiquetas |
| `bands.append({...})` | el intervalo, en forma de diccionario, va a la lista |
| `if not bands: raise` | una lista vacía cuenta para Python como «no»: en el archivo no hay ningún intervalo y no hay con qué calcular |
| el segundo bucle `for number, band in enumerate(bands, start=1):` | con la libreta ya leída entera, comprobamos la regla de los intervalos según la tabla de la pieza 4 |
| `return bands` | aquí solo se llega si se han pasado todas las comprobaciones |

¿Por qué las comprobaciones están en dos sitios y no en uno? Una celda se puede comprobar mientras se lee su línea. Pero un hueco entre intervalos solo se ve cuando están a la vez este intervalo y el anterior. Por eso primero leemos todo y después comprobamos las relaciones.

`band_for_distance` paso a paso, para un edificio a 24,9 m:

| Pasada del bucle | Intervalo | ¿`from_m <= 24.9`? | ¿`to_m is None or 24.9 < to_m`? | Resultado |
|---|---|---|---|---|
| 1 | 1: 0–10 | sí | 24.9 < 10: no | sigue |
| 2 | 2: 10–25 | sí | 24.9 < 25: sí | `return 2` |

Guardamos el núcleo: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux.

### El script de comprobación

Abrimos el script de comprobación `scripts/check_core.py` y cambiamos cuatro sitios.

1. **La cabecera.** Sustituimos la tercera línea del comentario de arriba: ahora el script de comprobación necesita el proyecto de QGIS abierto, porque de él toma la dirección del archivo de intervalos.
2. **Debajo de `import importlib`** añadimos `from pathlib import Path`.
3. **En «Take the data»**, como primeras líneas, la dirección del archivo de intervalos y la lectura de los intervalos. Si el archivo de intervalos está mal, el script de comprobación se detendrá aquí, antes de cualquier cálculo. Eso es justamente «primero la aceptación, después el cálculo».
4. **En «Check the input»** imprimimos los intervalos leídos: la persona ve con qué límites se va a calcular. En el cálculo, `band_for_distance` recibe los intervalos como segundo parámetro, la lista de respuestas se llama `building_bands`, y las etiquetas para la tabla las reunimos a partir del archivo de intervalos. La tabla del final la imprime el bucle `for band_number in band_labels:` en lugar del antiguo `range(1, 6)`: un bucle sobre un diccionario entrega sus claves en el orden en que se escribieron [7], y `range(1, 6)` ya no sirve, porque ahora hay tantos intervalos como haya en el archivo de intervalos.

El script de comprobación completo:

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
    if band["to_m"] is None:
        print(f"band {band['band']}: from {band['from_m']} m and more, {band['label']}")
    else:
        print(f"band {band['band']}: from {band['from_m']} m to {band['to_m']} m, {band['label']}")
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
    band_labels[band["band"]] = band["label"]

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

El proyecto de QGIS `linereach_lena.qgz` tiene que estar abierto: el script de comprobación toma de él la dirección. Guardamos los dos archivos, el núcleo y el script de comprobación. Abrimos en el editor el script de comprobación y pulsamos **Run Script**:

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

Ahora que el núcleo está en memoria, comprobamos en la consola `to_number` con las tres celdas de la pieza 3. El script de comprobación acaba de importar el núcleo, así que las líneas de `scripts_folder` ahora no hacen falta. En cambio, si QGIS se ha reiniciado entretanto, primero le mostramos a la consola dónde está el núcleo con dos líneas, de una en una:

```python
scripts_folder = QgsProject.instance().homePath() + '/scripts'
```

```python
sys.path.append(scripts_folder)
```

Importamos el núcleo con el nombre `core`:

```python
import linereach_core as core
```

Y comprobamos las tres celdas:

```python
core.to_number(' 25 ', 'test')
```

```
25.0
```

```python
print(core.to_number('', 'test'))
```

```
None
```

```python
core.to_number('1O', 'test')
```

```
ValueError: test: '1O' is not a number
```

## Comprobamos el resultado por una segunda vía

**Antes y después.** Las últimas 21 líneas coinciden palabra por palabra con la salida anterior del script de comprobación, incluida `bands as worked out by hand: True`. Se han añadido seis líneas de «Check the input»: el archivo de intervalos y los cinco intervalos con los que se calcula. El límite de 25,0 m sigue mandando el edificio al tercer intervalo: la regla se ha mudado al archivo de intervalos y no ha cambiado.

**La aceptación atrapa los errores.** Abrimos el archivo de intervalos en VS Code y lo estropeamos de cuatro maneras, de una en una. Cada vez guardamos el archivo de intervalos y ejecutamos el script de comprobación. El núcleo no cambia, así que no hace falta guardarlo. La última línea del rastro:

| Qué hemos estropeado en el archivo de intervalos | Última línea del rastro |
|---|---|
| `2,1O,25,very close` (la letra O) | `ValueError: distance_bands.csv, line 3: '1O' is not a number` |
| `3,30,50,close` (un hueco de 25 a 30 m) | `ValueError: distance_bands.csv, band 3: starts at 30.0 m, but the band before ends at 25.0 m` |
| `2,10,,very close` (límite superior vacío que no es el del último) | `ValueError: distance_bands.csv, band 2: only the last band may have no upper boundary` |
| en el encabezado, `from` en lugar de `from_m` | `ValueError: distance_bands.csv: the columns must be ['band', 'from_m', 'to_m', 'label'], found ['band', 'from', 'to_m', 'label']` |

Después de cada estropicio, dejamos la línea como estaba. Ninguna de las veces empezó el cálculo, y la última línea del rastro decía enseguida dónde buscar. Y si cambiamos el nombre del archivo de intervalos, lo que nos detiene es el propio `open`:

```
FileNotFoundError: [Errno 2] No such file or directory: '/Users/<name>/linereach/config/distance_bands.csv'
```

Este error no lo atrapamos: su nota estándar ya da la dirección completa, mejor no se puede decir.

Devolvemos al archivo de intervalos su nombre y sus seis líneas originales, guardamos, ejecutamos el script de comprobación: otra vez `True`.

## Dato curioso

`with` garantiza que el archivo se cierre aunque dentro del bloque ocurra un error [3]. Miremos `read_bands`: el `raise` de la comprobación del encabezado está dentro del bloque `with`. La función se detiene a mitad de la lectura, pero el archivo se cierra de todos modos: `with` lo hace con cualquier salida del bloque, normal o por un error. Sin `with`, ese código dejaría el archivo abierto cada vez que encontrara un error, es decir, justo cuando la persona lo va a ejecutar una y otra vez mientras corrige la libreta.

## Secretos del programador

**Un error que indica el lugar es mejor que una respuesta callada.** Si una función no puede leer honradamente un valor de configuración, se detiene y nombra el archivo, la línea y el valor.

**Atrapamos solo para añadir el lugar.** Un `try` / `except` tras el cual el cálculo sigue en silencio esconde el error. Nuestro `except` atrapa un solo error, `ValueError`, y lo vuelve a lanzar enseguida, pero más claro.

**Primero la aceptación, después el cálculo.** Leer la configuración son las primeras líneas del script de comprobación. Una libreta mala no llega al cálculo.

**La última línea del rastro, la primera.** El traceback se lee de abajo arriba, y casi nunca hace falta pasar de la primera línea que leemos.

**La dirección se monta, no se escribe.** `project_folder.parent / "linereach" / ...` funciona en cualquier ordenador donde las dos carpetas estén una al lado de la otra. Una dirección escrita entera solo funciona en un ordenador.

**Una regla, un sitio.** Los límites de los intervalos viven ahora solo en el archivo de intervalos. Se pueden cambiar sin abrir el código, y la comprobación de robustez de las reglas de comprobación se reduce a una copia del archivo de intervalos con otros números.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| path (ruta) | dirección de un archivo o una carpeta hecha de partes: `Path`; las partes se unen con `/` |
| `parent`, `name`, `suffix` | la carpeta en la que está la ruta; su última parte; la extensión del archivo |
| `exists()` | si existe ese archivo o esa carpeta |
| `with open(...) as f:` | abrir un archivo mientras dura el bloque; se cierra solo, aunque haya un error |
| encoding (codificación) | cómo están escritas las letras del archivo en bytes; nosotros, siempre `utf-8` |
| `csv.DictReader` | lee un CSV por columnas: la primera línea son los nombres de las columnas, las demás, diccionarios |
| `strip` | quitar los espacios de los extremos de un texto |
| `enumerate` | numerar los elementos: pares «número, elemento» |
| exception (excepción, error) | parada del programa con un tipo y una nota: `ValueError`, `FileNotFoundError` |
| `try` / `except` | intentar; si ocurre tal error, hacer otra cosa |
| `raise` | detener el trabajo con un error propio y una nota |
| `from None` | en un `raise`, no mostrar el error original que se ha atrapado |
| traceback (rastro) | lo que imprime Python al detenerse: el camino por las líneas de los archivos hasta el error; se lee de abajo arriba |
| settings file (archivo de configuración) | archivo con los números que la herramienta toma de fuera en lugar de guardarlos en el código; para nosotros, el archivo de intervalos y el archivo de velocidades |

## Si algo falla

Todos los mensajes son de Python 3.12 dentro de QGIS 4.4.

**No se encuentra el archivo de intervalos:**

```
Traceback (most recent call last):
  File "<input>", line 1, in <module>
  File ".../scripts/check_core.py", line 15, in <module>
    bands = core.read_bands(bands_file)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../scripts/linereach_core.py", line 78, in read_bands
    with open(path, encoding="utf-8", newline="") as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/Users/<name>/linereach/config/distance_bands.csv'
```

Comprobamos: si en la carpeta de la herramienta está la carpeta `config` y dentro `distance_bands.csv` (apartado «Preparación»); si la carpeta de la herramienta y la carpeta de trabajo están una al lado de la otra; si las carpetas y el archivo se llaman así; si está abierto el proyecto de QGIS `linereach_lena.qgz`, porque la dirección se monta a partir de él.

**En una celda no hay un número:**

```
ValueError: distance_bands.csv, line 3: '1O' is not a number
```

Abrimos el archivo de intervalos y miramos la línea 3. Causas frecuentes: la letra O en lugar del cero o un carácter de más.

**Una celda vacía donde no debe:**

```
ValueError: distance_bands.csv, band 2: only the last band may have no upper boundary
```

Solo puede estar vacío el límite superior del último intervalo: dos comas seguidas, `5,100,,beyond 100 m`.

**Un hueco o un solape:**

```
ValueError: distance_bands.csv, band 3: starts at 30.0 m, but the band before ends at 25.0 m
```

El límite inferior de cada intervalo es igual al límite superior del anterior. El mismo mensaje, pero sobre otro intervalo, lo da una coma decimal. En la línea `2,12,5,25,very close`, la coma del número `12,5` lo parte en dos celdas, y las celdas de la derecha se corren: el límite inferior pasa a ser 12, y el superior, 5. El script de comprobación se detiene con `band 2: starts at 12.0 m, but the band before ends at 10.0 m`. Una coma en el límite superior es más traicionera: la línea `2,10,25,5,very close` pasa la aceptación. La quinta celda, la que sobra, el módulo `csv` la deja aparte [2]; los límites se leen como 10 y 25, y la etiqueta pasa a ser `5`. Solo se nota a la vista, en la línea de «Check the input»: `band 2: from 10.0 m to 25.0 m, 5`. En un archivo de configuración, los decimales se escriben con punto: `12.5`.

**En una línea hay menos de cuatro celdas:**

```
AttributeError: 'NoneType' object has no attribute 'strip'
```

Este mensaje es del propio Python, no una nota nuestra, y por eso no dice ni el archivo ni la línea. Sale cuando a una línea del archivo de intervalos le falta una celda, por ejemplo `2,10,25` sin etiqueta. En el lugar de la celda que falta, el módulo `csv` pone `None` [2], y `None` no tiene el método `strip`. Abrimos el archivo de intervalos y contamos las comas: en cada línea hay tres.

**Un error de `float` sin nuestra nota:** si la última línea del rastro es `could not convert string to float`, es que un número del archivo se está leyendo sin pasar por `to_number`. Todos los números de los archivos de configuración se leen solo a través de ella.

**`TypeError: band_for_distance() missing 1 required positional argument: 'bands'`:** se ha llamado a la función a la antigua, con una sola distancia. Ahora necesita también los intervalos: `core.band_for_distance(distance_m, bands)`.

**`AttributeError: module 'linereach_core' has no attribute 'read_bands'`:** el núcleo no está guardado, o en el script de comprobación falta la línea `importlib.reload(core)`.

## Sus datos

Haga en la carpeta `config` una copia del archivo de intervalos con otro nombre, por ejemplo `distance_bands_test.csv`, con otros límites: 0–15, 15–30, 30–60, 60–120 y más de 120 m. En el script de comprobación, cambie el nombre del archivo en la línea `bands_file`. Ejecútelo. Si la línea `bands as worked out by hand` muestra `False`, es lo correcto: la respuesta a mano se dedujo para los límites antiguos. Dedúzcala de nuevo para los nuevos y compare. Así es la comprobación de robustez de las reglas de comprobación de la herramienta: los mismos edificios, otros límites, y se ve a qué edificios afecta cada límite. El archivo de intervalos en sí no lo toque, y deje después el nombre en el script de comprobación como estaba.

## Tres preguntas para pensar

1. ¿Por qué el núcleo se detiene en la celda `1O` en lugar de saltársela o poner 0?

:::{dropdown} Respuesta
Un límite saltado o sustituido por cero da intervalos falsos, y el cálculo parece normal. Nadie sabrá que algunos edificios no han caído en ningún intervalo o han caído en el suyo solo por casualidad. Detenerse indicando el lugar cuesta un minuto de trabajo: abrir el archivo, corregir la línea. Para una herramienta que debe ayudar a decidir adónde ir primero, un error silencioso es inadmisible.
:::

2. ¿Para qué atrapa `to_number` el `ValueError` si enseguida vuelve a lanzar un error?

:::{dropdown} Respuesta
Para cambiar la nota. `float` solo dice que el texto no es un número. Nuestra nota dice además en qué archivo y en qué línea. El error sigue siendo un error, el cálculo se detiene igualmente, pero la última línea del rastro responde a la vez al «qué» y al «dónde».
:::

3. ¿Por qué la comprobación «no hay hueco entre intervalos» no está en el bucle que lee las líneas, sino después de él?

:::{dropdown} Respuesta
Un hueco es una relación entre dos intervalos: el límite inferior de este y el límite superior del anterior. Mientras se lee una línea, solo se ve esa línea. Por eso primero leemos la libreta entera y después comprobamos las relaciones entre sus valores.
:::

## Tres ejercicios

1. Escriba en la consola una función `read_speeds(path)` que lea el archivo de velocidades `linereach/config/road_speeds.csv` en un diccionario «clase de carretera → velocidad». Lea la velocidad con `core.to_number` y no deje pasar una velocidad vacía. ¿Coincide lo leído con el diccionario `core.road_speeds_kmh` del núcleo?

:::{dropdown} Respuesta
Primero ejecutamos el script de comprobación: después, en la consola están `core` y `project_folder`. Las órdenes las tecleamos de una en una. La definición de la función es un bloque de varias líneas: después de la última, pulsamos **Enter** otra vez, en una línea vacía.

```python
import csv
```

```python
speeds_file = project_folder.parent / 'linereach' / 'config' / 'road_speeds.csv'
```

```python
def read_speeds(path):
    speeds = {}
    with open(path, encoding='utf-8', newline='') as f:
        for line_number, row in enumerate(csv.DictReader(f), start=2):
            where = f'{path.name}, line {line_number}'
            speed = core.to_number(row['speed_kmh'], where)
            if speed is None:
                raise ValueError(f'{where}: speed_kmh is empty')
            speeds[row['road_class'].strip()] = speed
    return speeds

```

```python
speeds = read_speeds(speeds_file)
```

```python
len(speeds), speeds['tertiary'], speeds['track']
```

```
(16, 80.0, 30.0)
```

```python
speeds == core.road_speeds_kmh
```

```
True
```

Dieciséis clases, y todo coincide. Para Python, `80.0 == 80` es cierto: un número decimal y un entero con el mismo valor son iguales. Por tanto, el diccionario de velocidades también se puede pasar del núcleo al archivo de velocidades, como los intervalos.
:::

2. ¿Por qué a la nueva `band_for_distance` le basta un bucle en lugar de cinco `if`, y qué responderá para `1000000` m y para `−1` m?

:::{dropdown} Respuesta
Los cinco `if` eran cinco intervalos escritos en el código. Ahora los intervalos llegan en una lista, y el bucle le hace a cada uno la misma pregunta: «el límite inferior entra, el superior no». Puede haber tantos intervalos como se quiera, y el código no cambia.

```python
core.band_for_distance(1000000, bands)
```

```
5
```

```python
print(core.band_for_distance(-1.0, bands))
```

```
None
```

El quinto intervalo no tiene límite superior, así que cualquier distancia grande cae en él. Una negativa la detiene la primera comprobación de la función, antes incluso del bucle.
:::

3. Reúna con una sola lista por comprensión los límites superiores de todos los intervalos de `bands`. ¿Qué hay en el último lugar y por qué?

:::{dropdown} Respuesta
```python
[band['to_m'] for band in bands]
```

```
[10.0, 25.0, 50.0, 100.0, None]
```

En el último lugar está `None`: en el quinto intervalo, la columna `to_m` del archivo de intervalos está vacía, y `to_number` ha respondido honradamente con una raya, no con un número inventado.
:::

## Notas y fuentes

1. Python Software Foundation, «pathlib — Object-oriented filesystem paths». <https://docs.python.org/3/library/pathlib.html>
2. Python Software Foundation, «csv — CSV File Reading and Writing»: `DictReader`, abrir el archivo con `newline=''`. <https://docs.python.org/3/library/csv.html>
3. Python Software Foundation, «The Python Tutorial», 7.2 Reading and Writing Files: `with` cierra el archivo aunque dentro ocurra un error. <https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files>
4. Python Software Foundation, «The Python Tutorial», 8. Errors and Exceptions: `try` / `except`, `raise`, una excepción dentro de otra y `from None`. <https://docs.python.org/3/tutorial/errors.html>
5. Python Software Foundation, «Built-in Functions»: `enumerate`, `float`. <https://docs.python.org/3/library/functions.html>
6. LineReach, archivo de configuración `config/distance_bands.csv` y pliego de condiciones de la herramienta `docs/SPEC.md` (apartado 4, regla de los intervalos). <https://github.com/ElviraGD-lab/linereach>
7. Python Software Foundation, «Built-in Types», Mapping Types — dict: un bucle sobre un diccionario recorre sus claves (`iter(d)`); el diccionario conserva el orden de escritura. <https://docs.python.org/3/library/stdtypes.html#mapping-types-dict>
