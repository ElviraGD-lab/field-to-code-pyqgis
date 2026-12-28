---
title: "La herramienta se convierte en complemento"
site:
  hide_footer_links: true
---

## Dónde lo dejamos

LineReach es la carpeta `linereach`: el núcleo con las reglas, el módulo de la capa QGIS y el módulo del algoritmo, con el algoritmo «Distance to power lines» y el grupo LineReach. Para que el algoritmo apareciera en el panel Processing Toolbox, cada vez hacíamos en la consola cuatro pasos: añadíamos la carpeta de la herramienta a `sys.path`, importábamos el módulo del algoritmo, creábamos el grupo y se lo dábamos al registro de Processing. Al cerrar QGIS, el grupo desaparecía, y la vez siguiente había que empezar de nuevo.

Para nosotros es soportable. Para un ingeniero de la distribuidora o del servicio de bomberos, no: no va a abrir la consola. Necesita un solo archivo que se instale desde el menú de QGIS y, a partir de ahí, que la herramienta simplemente esté. En QGIS hay una sola manera de hacerlo: un **complemento**.

Hoy la carpeta de la herramienta se convierte en complemento. El cálculo no cambia ni en una línea, y al final lo comprobaremos: el mismo algoritmo, instalado como complemento, tiene que dar las mismas cifras en QGIS 4.4 y en QGIS 3.44.

Los archivos de la lección. Hay seis nombres nuevos:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/metadata.txt` | **archivo de descripción del complemento** | archivo nuevo: el nombre, la versión y para qué versiones de QGIS es |
| `linereach/__init__.py` | **archivo del paquete** | archivo nuevo: convierte la carpeta en un paquete de Python y le entrega el complemento a QGIS |
| `linereach/linereach_plugin.py` | **módulo del complemento** | archivo nuevo: la clase que añade el grupo LineReach y lo retira |
| `linereach_lena/output/linereach.zip` | **archivo ZIP del complemento** | archivo nuevo: la carpeta de la herramienta en un solo archivo, que es lo que se instala en QGIS |
| `output/run_report_plugin_qgis44.txt`, `output/run_report_plugin_qgis344.txt` | **informes de ejecución desde el complemento** | los informes de dos ejecuciones: en QGIS 4.4 y en QGIS 3.44 |
| `output/distances_plugin_qgis344.gpkg` | **capa de edificios de QGIS 3.44** | el resultado de la ejecución en QGIS 3.44, guardado en un archivo para compararlo |

Hoy modificamos dos archivos:

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| módulo del algoritmo `linereach/linereach_algorithm.py` | tres cambios: una línea de importación nueva, la importación de los módulos vecinos y la versión | pieza 4 |
| `linereach/README.md` | tres filas nuevas de la tabla de archivos y un apartado nuevo sobre la instalación | pieza 5 |

El núcleo `linereach_core.py` y el módulo de la capa QGIS `linereach_qgis.py` hoy no los tocamos.

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. Sobre la plataforma, el pliego de condiciones de la herramienta dice: un algoritmo de Processing empaquetado como complemento, sin dependencias de Python más allá del propio QGIS, para QGIS 3.44 y 4.x [1]. El algoritmo ya lo tenemos, y está comprobado en las dos versiones de QGIS. Lo que falta es el empaquetado.

Hoy entra en el complemento lo que ya hay en la carpeta de la herramienta: un algoritmo, la distancia y el intervalo. El tiempo de llegada, la urgencia, los tramos de línea y la cuadrícula todavía se calculan con scripts en la carpeta de trabajo `linereach_lena`; se convertirán en algoritmos en el paso siguiente, y entonces estará lista la versión 0.4. Por eso la versión del complemento es hoy `0.4.dev0`: el trabajo hacia la 0.4.

## Preparación

**Volvemos a abrir QGIS 4.4.** Si QGIS está abierto y en esta sesión ya registramos el grupo LineReach desde la consola, cerramos QGIS y lo volvemos a abrir, con el proyecto `linereach_lena.qgz`. Hoy el grupo lo tiene que añadir el complemento, y un segundo grupo con el mismo nombre le estorbaría.

**QGIS 3.44** está instalado junto a 4.4 desde que comprobamos el módulo del algoritmo en las dos versiones. Nos hará falta en la pieza 8.

**La carpeta de la herramienta, limpia.** En el terminal de VS Code, desde la carpeta `linereach`:

```
git status
```

En la respuesta tiene que aparecer `nothing to commit, working tree clean`. El archivo ZIP del complemento lo montaremos a partir del historial de Git, así que importa saber que en la carpeta no hay cambios olvidados.

## Qué queremos saber

Qué hay que añadir a la carpeta de la herramienta para que QGIS encuentre LineReach por sí solo, lo active al arrancar y lo desactive con una casilla, y si el complemento calcula lo mismo que calculaba el módulo desde la consola.

La idea de la lección:

```
linereach/                      carpeta de la herramienta, repositorio Git
  metadata.txt                  quién es y para qué versiones de QGIS
  __init__.py                   classFactory(iface) -> objeto del complemento
  linereach_plugin.py           initProcessing, initGui, unload
  linereach_algorithm.py        grupo LineReach y algoritmo
  linereach_qgis.py, linereach_core.py, config/
        |
        |  git archive
        v
linereach_lena/output/linereach.zip
        |
        |  QGIS: Plugins -> Install from ZIP
        v
<carpeta del perfil de QGIS>/python/plugins/linereach/     copia, con ella trabaja QGIS
        |
        v
Processing Toolbox: LineReach -> Distance to power lines
```

El esquema se lee de arriba abajo. En la carpeta de la herramienta aparecen tres archivos nuevos. A partir del estado de la carpeta anotado en Git se monta un solo archivo, el archivo ZIP. QGIS lo descomprime en su carpeta de complementos y a partir de ahí trabaja con esa copia. Cada vez que arranca, QGIS añade por sí solo el grupo LineReach al panel Processing Toolbox.

Ocho piezas:

1. **Qué llama QGIS un complemento.** Una carpeta, dos archivos obligatorios y cinco acciones de QGIS.
2. **El archivo de descripción.** `metadata.txt` y cómo lo lee Python.
3. **El paquete y el complemento.** `__init__.py` y el módulo del complemento.
4. **El módulo del algoritmo dentro del paquete.** La importación de los vecinos y la versión en un solo sitio.
5. **La anotación y el archivo ZIP.** Las pruebas, el README, el commit y `git archive`.
6. **La instalación en QGIS 4.4.** Desde el ZIP; activarlo y desactivarlo.
7. **La ejecución desde el complemento.** El cotejo con el informe anterior.
8. **QGIS 3.44.** El mismo archivo ZIP y la misma comparación.

La comprobación de la lección: en los 4183 edificios, la distancia, el intervalo y la fuente de la línea del complemento coinciden en QGIS 3.44 y 4.4; el recuento por intervalos es el mismo que antes del empaquetado: 53, 175, 395, 950 y 2610.

## Datos de partida

No hay datos nuevos. El algoritmo calcula con las mismas capas del proyecto `linereach_lena.qgz`: los edificios residenciales `residential_buildings` (4183) y las líneas `lines_btn` y `lines_osm` [6, 7, 8].

## Pieza 1. Qué llama QGIS un complemento

Un complemento de Python para QGIS es una carpeta. Está en la carpeta de complementos del usuario: dentro de la carpeta del perfil de QGIS, en la ruta `python/plugins`. Cada carpeta que hay allí es un complemento, y el nombre de la carpeta es el nombre con el que lo conocen QGIS y Python. En la carpeta tiene que haber obligatoriamente dos archivos: `metadata.txt` y `__init__.py` [2].

Lo que hace QGIS con una carpeta así está escrito en su propio código [4]. Son cinco acciones:

| N.º | Cuándo | Qué hace QGIS | Qué hace falta para ello en la carpeta |
|---|---|---|---|
| 1 | al arrancar | lee el `metadata.txt` de cada carpeta: el nombre, la versión y los límites de versión de QGIS | el archivo `metadata.txt` |
| 2 | si el complemento está activado | importa la carpeta como paquete de Python: `import linereach` | el archivo `__init__.py` |
| 3 | justo después de importarlo | llama a la función del paquete `classFactory(iface)` y guarda el objeto que devuelve | la función `classFactory` en `__init__.py` |
| 4 | a continuación | llama al método `initGui()` de ese objeto | una clase con el método `initGui` |
| 5 | cuando se desactiva el complemento o se cierra QGIS | llama al método `unload()` del objeto | el método `unload` |

`iface` es el mismo objeto de la ventana de QGIS con el que habla la consola. QGIS se lo pasa al complemento para que pueda añadir botones y menús. A nosotros no nos hacen falta botones: LineReach vive en el panel Processing Toolbox.

Lo comparamos con lo que hacíamos a mano:

| Nuestros pasos en la consola | Quién lo hace en el complemento |
|---|---|
| `sys.path.append(str(tool_folder))` | QGIS: la carpeta de complementos ya está en `sys.path` |
| `import linereach_algorithm` | QGIS importa el paquete `linereach`, y el paquete, sus módulos |
| `provider = linereach_algorithm.LineReachProvider()` | el método `initProcessing` de la clase del complemento |
| `registry.addProvider(provider)` | el mismo método |

No hay ni un cálculo nuevo. Un complemento es la manera de decirle a QGIS: «esto es lo que haces al arrancar y esto es lo que retiras al apagar».

La carpeta del perfil tiene una particularidad que hoy importa: en QGIS 3 y en QGIS 4 es distinta. Un complemento instalado en QGIS 4.4 no aparecerá en QGIS 3.44, y al revés. Lo instalaremos dos veces.

Nos aseguramos de que ahora no hay ningún grupo LineReach en QGIS. En la consola de QGIS 4.4:

```python
registry = QgsApplication.processingRegistry()
```

```python
registry.providerById("linereach") is None
```

```
True
```

`providerById` busca en el registro de Processing un grupo por su nombre corto; `None` significa que no existe. QGIS se acaba de abrir, y desde la consola no hemos registrado nada.

**En pocas palabras:** un complemento es una carpeta dentro de la carpeta de complementos del perfil, con dos archivos obligatorios; QGIS lee la descripción, importa la carpeta, obtiene el objeto del complemento de `classFactory` y le llama a `initGui` al activarlo y a `unload` al desactivarlo.

## Pieza 2. El archivo de descripción: `metadata.txt`

Empezamos por el archivo que QGIS lee primero.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | VS Code, lista de archivos de la izquierda | clic en la carpeta `linereach` y después en el botón **New File…** | ha aparecido el campo del nombre |
| 2 | campo del nombre | escribir `metadata.txt` y pulsar **Enter** | el archivo se ha abierto vacío a la derecha; en la lista está junto a `linereach_core.py` |
| 3 | archivo `metadata.txt` | escribir el texto de abajo y guardar | el texto está en el archivo |

```ini
[general]
name=LineReach
description=Residential buildings near overhead power lines, and how long help takes to reach them
about=For one municipality: the distance from every residential building to the nearest overhead power line, the distance band and a run report. Everything that depends on the place is an input. The tool measures consequences, not the probability of a line failure.
version=0.4.dev0
qgisMinimumVersion=3.44
qgisMaximumVersion=4.99
author=Elvira Gayanova
email=204414890+ElviraGD-lab@users.noreply.github.com
repository=https://github.com/ElviraGD-lab/linereach
tracker=https://github.com/ElviraGD-lab/linereach/issues
hasProcessingProvider=yes
```

En las líneas `author`, `email`, `repository` y `tracker` escribimos nuestro propio nombre, nuestra dirección y nuestro repositorio. Cada entrada ocupa una sola línea, por larga que sea: `about` es una sola línea.

| Línea | Qué dice | ¿Obligatoria? [2] |
|---|---|---|
| `[general]` | el nombre de la sección; QGIS busca las entradas precisamente en la sección `general` | sí |
| `name` | el nombre del complemento, tal como lo verá una persona en la ventana Plugins | sí |
| `description` | una frase corta sobre el complemento | sí |
| `about` | algo más: qué hace y qué no hace | sí |
| `version` | la versión del complemento; en nuestro caso, `0.4.dev0`, el trabajo hacia la 0.4 | sí |
| `qgisMinimumVersion` | la versión más antigua de QGIS en la que funciona el complemento | sí |
| `qgisMaximumVersion` | la más nueva | no, pero a nosotros nos hace falta; véase abajo |
| `author`, `email` | quién es el autor y adónde escribirle; hemos usado la dirección que da GitHub en lugar del correo personal | sí |
| `repository` | dónde está el código | sí |
| `tracker` | adónde avisar de los errores | no |
| `hasProcessingProvider` | «el complemento tiene algoritmos de Processing» [3]; para estos complementos, el código de QGIS tiene una llamada aparte, `initProcessing`, que carga solo los algoritmos, sin la ventana [4] | no |

Qué entradas son obligatorias lo dice la tabla de entradas de la documentación de QGIS [2]; en ella, `qgisMaximumVersion`, `tracker` y `hasProcessingProvider` son opcionales.

**Los límites de versión.** QGIS compara su versión con los dos límites y solo activa el complemento si está entre ellos: 3.44 ≤ 4.4.0 ≤ 4.99. El límite superior se puede no escribir, pero entonces QGIS lo pone por su cuenta: la primera cifra del límite inferior y `.99`, es decir, `3.99` [4]. QGIS 4.4 llamará a un complemento así incompatible y no lo activará. Con la línea `qgisMaximumVersion=4.99` decimos: está comprobado también en la serie 4. Es verdad: el módulo del algoritmo lo comprobamos en las dos versiones, y hoy lo volveremos a comprobar.

**Cómo lee Python este archivo.** El formato de `metadata.txt` es antiguo y sencillo: una sección entre corchetes y, debajo, líneas «clave=valor». A los archivos así se les llama archivos INI, y Python tiene para ellos un módulo ya hecho, `configparser`. Nos va a hacer falta ahora mismo, así que primero lo probamos en la consola.

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
import configparser
```

```python
metadata = configparser.ConfigParser()
```

`ConfigParser()` crea un objeto vacío que sabe leer estos archivos. El archivo se lo da el método `read`:

```python
found = metadata.read(tool_folder / "metadata.txt", encoding="utf-8")
```

```python
len(found)
```

```
1
```

En `found` hay una lista: los nombres de los archivos que `read` ha podido leer [5]. Le hemos dado un archivo, y hay uno en la lista. Qué hay en el archivo:

```python
metadata.sections()
```

```
['general']
```

```python
metadata["general"]["version"]
```

```
'0.4.dev0'
```

Primero la sección y después la clave, como un diccionario dentro de otro.

```python
metadata["general"]["qgisMinimumVersion"]
```

```
'3.44'
```

La respuesta va entre comillas: el número `3.44` ha llegado como texto. Con `configparser` pasa con cualquier valor, y si hace falta, lo convertimos en número nosotros [5]. Para una versión, el texto es justo lo que necesitamos.

Ahora, lo principal que hay que saber de `read`. Le damos un archivo que no existe:

```python
missing = configparser.ConfigParser()
```

```python
missing.read(tool_folder / "no_such_file.txt", encoding="utf-8")
```

```
[]
```

No hay error y la lista está vacía. Así está pensado `read`: no avisa de que falta el archivo, y solo se puede saber por la lista [5]. Por eso, después de `read`, la entrada la comprobamos nosotros: si la lista está vacía, el archivo no existe.

**En pocas palabras:** `metadata.txt` es un archivo INI con la sección `general`; QGIS toma de él el nombre, la versión y los límites de versión de QGIS; sin `qgisMaximumVersion=4.99`, el complemento no se activará en QGIS 4; Python lee estos archivos con el módulo `configparser`, y que falte el archivo lo tenemos que comprobar nosotros.

## Pieza 3. El paquete y el complemento

**El paquete.** Hasta ahora, los archivos de la carpeta `linereach` eran módulos sueltos: cada uno se importaba por su nombre, `import linereach_core`. Un **paquete** es una carpeta con módulos que Python importa entera, por el nombre de la carpeta; los módulos de dentro reciben nombres compuestos: `linereach.linereach_core`. La señal por la que Python reconoce un paquete es el archivo `__init__.py` dentro de la carpeta; su código se ejecuta al importar el paquete [9].

Dentro de un paquete, un módulo se dirige a su vecino con un punto. `from . import linereach_core` significa «de este mismo paquete, toma el módulo `linereach_core`», y `from .linereach_algorithm import LineReachProvider`, «del módulo `linereach_algorithm` de este mismo paquete, toma la clase». El punto es precisamente «este mismo paquete». Esta importación se llama **relativa** [9].

Creamos en la carpeta `linereach` el archivo `__init__.py` (dos guiones bajos, `init`, dos guiones bajos) de la misma manera que `metadata.txt`:

```python
"""LineReach as a QGIS plugin: QGIS imports this folder as a package and asks it for the plugin."""


def classFactory(iface):
    """Called by QGIS when it loads the plugin; gives back the plugin object."""
    from .linereach_plugin import LineReachPlugin
    return LineReachPlugin(iface)
```

| Línea | Qué hace |
|---|---|
| `def classFactory(iface):` | una función con el nombre que QGIS busca en el paquete; el nombre no se puede cambiar |
| `from .linereach_plugin import LineReachPlugin` | toma la clase del complemento del módulo vecino; la importación está dentro de la función, así que las partes de QGIS solo se cargan cuando el propio QGIS ha pedido el complemento |
| `return LineReachPlugin(iface)` | crea el objeto del complemento y se lo entrega a QGIS |

**El módulo del complemento.** Ahora, el archivo `linereach_plugin.py`, también en la carpeta `linereach`. Tiene dos partes.

La primera parte es la cabecera, la importación y el comienzo de la clase:

```python
"""LineReach plugin: adds the LineReach group to the Processing Toolbox and takes it away.

A module: it defines the plugin class, and prints nothing.
The algorithms and their group live in linereach_algorithm.py next to this file.
"""

from qgis.core import QgsApplication

from .linereach_algorithm import LineReachProvider


class LineReachPlugin:
    """The object QGIS keeps while the plugin is switched on."""

    def __init__(self, iface):
        self.iface = iface
        self.provider = None
```

Una clase es un estadillo, y `__init__`, la función que Python llama cuando rellena una hoja nueva. En la hoja hay dos casillas: `iface`, el objeto de la ventana de QGIS, y `provider`, el grupo LineReach. Mientras el grupo no está añadido, en la casilla pone `None`.

La segunda parte son tres métodos, justo debajo de `__init__`. Debajo de la línea `self.provider = None` dejamos una línea vacía; en la siguiente ponemos el cursor justo al principio, en la primera columna, y pegamos el bloque. La sangría de cuatro espacios ya está en el propio bloque: si el cursor está sangrado, la primera línea, `def initProcessing(self):`, se irá ocho espacios a la derecha, y Python responderá con un `IndentationError`. Después de pegar, los tres `def` tienen que quedar exactamente debajo de `def __init__`:

```python
    def initProcessing(self):
        """Add the LineReach group to the Processing Toolbox."""
        provider = LineReachProvider()
        if QgsApplication.processingRegistry().addProvider(provider):
            self.provider = provider

    def initGui(self):
        """Called by QGIS when the plugin is switched on in the QGIS window."""
        self.initProcessing()

    def unload(self):
        """Called by QGIS when the plugin is switched off: take the group away."""
        if self.provider is not None:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None
```

| Método | Quién lo llama | Qué hace |
|---|---|---|
| `initProcessing` | nuestro `initGui`; el propio QGIS, cuando necesita los algoritmos sin la ventana | crea el grupo y se lo da al registro de Processing; son las mismas dos líneas que escribíamos en la consola |
| `initGui` | QGIS, cuando se activa el complemento en la ventana | en nuestro caso solo llama a `initProcessing`: no hay botones ni menús |
| `unload` | QGIS, cuando se desactiva el complemento | retira el grupo del registro |

Así está hecho también un complemento con algoritmos en la documentación de QGIS: el grupo se guarda en una casilla del objeto, `initGui` llama a `initProcessing`, y `unload` retira el grupo [3]. El grupo está anotado en `self.provider` por una razón que ya conocemos: el registro no conserva el grupo por sí mismo, y sin un nombre Python lo tira.

Hay una línea que es nuestra: `if ... addProvider(provider):`. `addProvider` responde `True` si el grupo se ha añadido, y `False` si en el registro ya hay un grupo con ese nombre corto. Si responde `False`, no guardamos el grupo, y entonces `unload` no retira nada: el complemento no toca un grupo ajeno.

**En pocas palabras:** `__init__.py` convierte la carpeta en un paquete y contiene `classFactory`; el módulo del complemento contiene una clase con tres métodos; los módulos vecinos del paquete se toman con un punto.

## Pieza 4. El módulo del algoritmo dentro del paquete

El módulo del algoritmo, `linereach/linereach_algorithm.py`, se escribió como un módulo suelto, y ahora forma parte de un paquete. Hay tres cambios, todos al principio del archivo.

**El primero: una línea de importación.**

*Para qué.* El módulo leerá la versión de `metadata.txt`, y para eso hace falta `configparser`.

*Dónde.* El bloque de importación de la biblioteca estándar, justo debajo de la cabecera del módulo. La línea nueva va entre `pathlib` y `hashlib`.

Antes:

```python
from datetime import datetime
from pathlib import Path
import hashlib
import platform
```

Después:

```python
from datetime import datetime
from pathlib import Path
import configparser
import hashlib
import platform
```

*Qué ha cambiado.* Se ha añadido una línea: `import configparser`.

**El segundo: la importación de los módulos vecinos.**

*Para qué.* `import linereach_core` funcionaba mientras éramos nosotros quienes añadíamos la carpeta de la herramienta a `sys.path`. QGIS añade a `sys.path` la carpeta de complementos, no la carpeta de cada complemento, y allí Python no encontrará ningún módulo llamado `linereach_core`: ahora su nombre es `linereach.linereach_core`.

*Dónde.* Las dos líneas de debajo del bloque `from qgis.PyQt.QtCore import QMetaType`.

Antes:

```python
import linereach_core as core
import linereach_qgis
```

Después:

```python
from . import linereach_core as core
from . import linereach_qgis
```

*Qué ha cambiado.* En las dos líneas, `import` se ha sustituido por `from . import`. Los nombres `core` y `linereach_qgis` siguen siendo los mismos, así que más abajo en el archivo no hay que cambiar nada.

**El tercero: la versión.**

*Para qué.* En el registro de cambios está escrito que la versión 0.3 está lista, y en el módulo del algoritmo sigue poniendo `"0.2"`, y esa cifra va a cada informe de ejecución. El número de versión vivía en dos sitios, y uno de ellos se olvidó. Con el complemento serían tres: también `metadata.txt`. Dejamos uno, `metadata.txt`, que es el que lee QGIS, y el módulo del algoritmo toma de allí el número.

*Dónde.* Las tres líneas de justo debajo de la importación de los módulos vecinos: el comentario, `TOOL_VERSION` y `BANDS_FILE`.

Antes:

```python
# Version of LineReach as PEP 440 writes it.
TOOL_VERSION = "0.2"
BANDS_FILE = Path(__file__).resolve().parent / "config" / "distance_bands.csv"
```

Después:

```python
TOOL_FOLDER = Path(__file__).resolve().parent
BANDS_FILE = TOOL_FOLDER / "config" / "distance_bands.csv"

# The version of LineReach is written in one place, metadata.txt, as PEP 440 writes it:
# "0.4.dev0" is the work towards version 0.4.
metadata = configparser.ConfigParser()
if not metadata.read(TOOL_FOLDER / "metadata.txt", encoding="utf-8"):
    raise FileNotFoundError(f"no metadata.txt in {TOOL_FOLDER}")
TOOL_VERSION = metadata["general"]["version"]
```

*Qué ha cambiado.* La carpeta del módulo ha recibido el nombre `TOOL_FOLDER`, y `BANDS_FILE` se construye a partir de él: la ruta es la misma de antes. `TOOL_VERSION` ya no está escrita en el código, sino que se lee del archivo de descripción con las mismas líneas que probamos en la consola. `if not metadata.read(...)` es la comprobación de la entrada: una lista vacía significa que el archivo no existe, y el módulo se detiene con un mensaje comprensible. Entre el bloque y la línea `def sha256_of` quedan dos líneas vacías, como antes.

Guardamos el archivo. Este cambio tiene su precio: el módulo del algoritmo ya no se puede importar suelto, con la línea `import linereach_algorithm`. El punto de `from . import` exige un paquete. Al núcleo y al módulo de la capa QGIS esto no les afecta: no toman nada de sus vecinos, y los scripts de la carpeta de trabajo `linereach_lena`, que importan `linereach_core` y `linereach_qgis`, funcionan como antes.

**En pocas palabras:** en un paquete, los módulos vecinos se toman con `from . import`; el número de versión está escrito una sola vez, en `metadata.txt`, y el módulo del algoritmo lo lee de allí.

## Pieza 5. La anotación y el archivo ZIP

**Las pruebas.** El núcleo no lo hemos tocado, pero en la carpeta ha aparecido `__init__.py`, y la costumbre es una: antes de anotar en el historial, lanzamos las pruebas. En el terminal de VS Code, desde la carpeta `linereach`, con la orden de siempre:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

Las últimas líneas de la respuesta:

```
Ran 16 tests in 0.002s

OK
```

Dieciséis pruebas, como antes. El tiempo de la respuesta es distinto en cada ejecución.

**Cambios: el README.** Abrimos `linereach/README.md`. Hay dos cambios.

**El primero: filas nuevas de la tabla de archivos.**

*Para qué.* En la tabla figuran todos los archivos de la herramienta; los tres nuevos tienen que estar en ella.

*Dónde.* La tabla de archivos, la fila `linereach_algorithm.py`. Ponemos el cursor al final de esa fila, pulsamos **Enter** y escribimos tres filas nuevas.

Antes:

```markdown
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

Después:

```markdown
| `linereach_algorithm.py` | the Processing algorithm "Distance to power lines" and the LineReach group of the Processing Toolbox |
| `linereach_plugin.py` | the plugin: adds the LineReach group when QGIS starts and takes it away when the plugin is switched off |
| `__init__.py` | makes the folder a Python package and gives QGIS the plugin |
| `metadata.txt` | what QGIS reads about the plugin: name, version, the versions of QGIS it runs in |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

*Qué ha cambiado.* Entre las filas `linereach_algorithm.py` y `tests/test_core.py` han aparecido tres filas.

**El segundo: el apartado sobre la instalación.**

*Para qué.* Quien abra el repositorio tiene que saber, por el README, cómo instalar la herramienta.

*Dónde.* Antes del apartado `## Status`. Ponemos el cursor al principio de la línea `## Status` y pegamos delante el bloque de abajo. Entre el bloque y la línea `## Status`, una línea vacía.

```markdown
## Install

LineReach is a QGIS plugin for QGIS 3.44 and 4.x. There is no release yet, so it is installed from a ZIP file of this repository:

    git archive --format=zip --prefix=linereach/ --output=linereach.zip HEAD

In QGIS: Plugins, Manage and Install Plugins, Install from ZIP. The algorithms appear in the Processing Toolbox, in the group LineReach.
```

*Qué ha cambiado.* Un apartado nuevo, `## Install`, de tres párrafos; la línea de la orden empieza con cuatro espacios, que es como Markdown la muestra como código. El apartado `## Status` no cambia: la versión 0.3 está lista, y la siguiente, en marcha.

Guardamos el archivo.

**Lo anotamos en el historial.**

```
git status
```

En la respuesta hay dos archivos modificados, `README.md` y `linereach_algorithm.py`, y tres nuevos: `__init__.py`, `linereach_plugin.py` y `metadata.txt`.

```
git add README.md linereach_algorithm.py __init__.py linereach_plugin.py metadata.txt
git commit -m "LineReach as a QGIS plugin: metadata, package and plugin class; the version in one place"
git push
```

**El archivo ZIP.** QGIS instala un complemento desde un archivo ZIP que contiene la carpeta del complemento. Ese archivo no lo montamos a mano, comprimiendo la carpeta en el Finder o en el Explorador: entraría todo lo que hay en la carpeta, incluidas `__pycache__` y la carpeta auxiliar `.git`. Git tiene una orden que monta el archivo a partir del estado anotado [10]:

```
git archive --format=zip --prefix=linereach/ --output=../linereach_lena/output/linereach.zip HEAD
```

| Parte de la orden | Qué significa |
|---|---|
| `git archive` | montar un archivo comprimido a partir de los archivos anotados en el historial |
| `--format=zip` | el formato del archivo |
| `--prefix=linereach/` | cada ruta del archivo empieza por `linereach/`: dentro del archivo, todo está en la carpeta `linereach`; la barra final es obligatoria |
| `--output=../linereach_lena/output/linereach.zip` | dónde escribir el archivo: un nivel por encima de la carpeta de la herramienta, en la carpeta `output` de la carpeta de trabajo |
| `HEAD` | qué estado tomar: el último commit |

La orden no imprime nada. En el archivo entra exactamente lo que está anotado en el último commit: un cambio que no se ha anotado no entra. Por eso el commit fue antes que el archivo.

Comprobamos el archivo desde la consola de QGIS. Los nombres `registry`, `project` y `tool_folder` se los dimos a la consola en las piezas 1 y 2. La consola recuerda los nombres solo mientras está abierta: si desde entonces se ha cerrado QGIS o la consola, esos nombres ya no existen, y la línea con `project` responderá `NameError: name 'project' is not defined`. En ese caso, primero los recuperamos, con las mismas tres líneas:

```python
registry = QgsApplication.processingRegistry()
```

```python
project = QgsProject.instance()
```

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

El módulo `zipfile` de la biblioteca estándar lee el índice de un archivo ZIP sin descomprimirlo:

```python
import zipfile
```

```python
zip_file = Path(project.homePath()) / "output" / "linereach.zip"
```

```python
names = zipfile.ZipFile(zip_file).namelist()
```

```python
len(names)
```

```
23
```

Veintitrés entradas: 19 archivos y 4 carpetas. ¿Están todas dentro de la carpeta `linereach`?

```python
all(name.startswith("linereach/") for name in names)
```

```
True
```

`all` responde `True` si la condición se cumple para cada elemento. Qué hay directamente en la carpeta `linereach`, sin bajar más:

```python
[name for name in names if name.count("/") == 1]
```

```
['linereach/', 'linereach/.gitignore', 'linereach/CHANGELOG.md', 'linereach/CHECKS.md', 'linereach/README.md', 'linereach/__init__.py', 'linereach/linereach_algorithm.py', 'linereach/linereach_core.py', 'linereach/linereach_plugin.py', 'linereach/linereach_qgis.py', 'linereach/metadata.txt']
```

Los dos archivos obligatorios están en su sitio, y no están ni `__pycache__` ni `.git`. En el archivo hay también cosas que el complemento no necesita para funcionar: documentos y pruebas. Para instalarlo en el propio ordenador no estorban; qué poner en el archivo de una publicación se decide al publicar.

**En pocas palabras:** las pruebas se han superado, y el README y el código están anotados en un solo commit; el archivo ZIP del complemento está montado a partir de ese commit con la orden `git archive`, con la carpeta `linereach/` dentro.

## Pieza 6. La instalación en QGIS 4.4

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS 4.4 | **Plugins → Manage and Install Plugins…** | se ha abierto la ventana **Plugins** |
| 2 | lista de la izquierda | **Install from ZIP** | a la derecha, el campo **ZIP file** y el botón **Install Plugin** |
| 3 | botón `…` a la derecha del campo **ZIP file** | elegir `linereach_lena/output/linereach.zip` → **Open** | la ruta del archivo está en el campo |
| 4 | botón **Install Plugin** | pulsarlo | una ventana de advertencia: un complemento de una fuente no fiable puede dañar el ordenador; QGIS pregunta si continuar |
| 5 | ventana de advertencia | **Yes**: este complemento lo hemos escrito nosotros | en la ventana Plugins aparece durante unos segundos el mensaje **Plugin installed successfully** |
| 6 | lista de la izquierda | **Installed** y, después, clic en la fila **LineReach** | en la lista está **LineReach**, con una marca a la izquierda del nombre; a la derecha, la descripción del complemento |
| 7 | ventana Plugins | **Close** | la ventana se ha cerrado |
| 8 | panel **Processing Toolbox** | escribir `LineReach` en el cuadro de búsqueda | el grupo **LineReach** y, dentro, el algoritmo **Distance to power lines** |

La advertencia del paso 4 hay que leerla en serio. Un complemento es código de Python que QGIS ejecuta con los permisos del usuario: puede leer y borrar archivos. Desde un ZIP solo se instala aquello de lo que uno se fía.

```{figure} ../images/ch10-02-install-from-zip.png
:alt: La ventana Plugins de QGIS 4.4, página Install from ZIP: en el campo ZIP file está la ruta de `linereach.zip` y, debajo, el botón Install Plugin
:width: 80%

La ventana Plugins de QGIS 4.4, página Install from ZIP: en el campo ZIP file está la ruta de `linereach.zip` y, debajo, el botón Install Plugin.
```

```{figure} ../images/ch10-02-installed-linereach.png
:alt: La ventana Plugins de QGIS 4.4, lista Installed: la fila LineReach, con su marca, está seleccionada; a la derecha, el nombre, la descripción, los enlaces bug tracker y code repository, el autor y la línea Installed version 0.4.DEV0
:width: 80%

La ventana Plugins de QGIS 4.4, lista Installed: la fila LineReach, con su marca, está seleccionada; a la derecha, el nombre, la descripción, los enlaces bug tracker y code repository, el autor y la línea Installed version 0.4.DEV0.
```

La parte derecha de la ventana en la segunda captura es nuestro `metadata.txt`, línea a línea: el título sale de `name`; debajo, `description`; el párrafo, de `about`; los enlaces **bug tracker** y **code repository**, de `tracker` y `repository`; el autor, de `author`; y la versión, de `version`. La ventana muestra la versión en mayúsculas, `0.4.DEV0`; en el archivo y en el informe de ejecución se queda como está escrita, `0.4.dev0`.

```{figure} ../images/ch10-02-toolbox-linereach.png
:alt: El panel Processing Toolbox de QGIS 4.4: en el cuadro de búsqueda está escrito LineReach y, debajo, el grupo LineReach con el algoritmo Distance to power lines
:width: 80%

El panel Processing Toolbox de QGIS 4.4: en el cuadro de búsqueda está escrito LineReach y, debajo, el grupo LineReach con el algoritmo Distance to power lines.
```

El grupo ha aparecido, y en la consola no hemos escrito nada. Miramos lo mismo desde la consola. La lista de complementos activados QGIS la guarda en el módulo `qgis.utils`:

```python
"linereach" in qgis.utils.active_plugins
```

```
True
```

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.dev0'
```

`pluginMetadata` devuelve una entrada del `metadata.txt` del complemento: QGIS ha leído nuestro archivo. Los objetos de los complementos activados están en el diccionario `qgis.utils.plugins`:

```python
type(qgis.utils.plugins["linereach"]).__name__
```

```
'LineReachPlugin'
```

Es el objeto que devolvió `classFactory`. Y el grupo, en el registro:

```python
provider = registry.providerById("linereach")
```

```python
[algorithm.id() for algorithm in provider.algorithms()]
```

```
['linereach:distances']
```

**Con qué carpeta trabaja QGIS.** Importamos el paquete y le preguntamos dónde está:

```python
import linereach
```

```python
Path(linereach.__file__).parent.parent.name
```

```
'plugins'
```

```python
Path(linereach.__file__).parent == tool_folder
```

```
False
```

El paquete está en la carpeta `plugins` del perfil, y no es nuestra carpeta de la herramienta. QGIS trabaja con una copia descomprimida del archivo ZIP. Un cambio en la carpeta de la herramienta no llegará a QGIS hasta que lo anotemos en el historial, montemos un archivo ZIP nuevo y lo instalemos de la misma manera: al volver a instalarlo, QGIS sustituye entera la carpeta del complemento [4].

Dentro de la copia, los módulos llevan nombres compuestos:

```python
linereach.linereach_algorithm.core.__name__
```

```
'linereach.linereach_core'
```

El núcleo está cargado como módulo del paquete: la importación relativa ha funcionado.

**Desactivar y activar.** Comprobamos el método `unload`.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | QGIS 4.4 | **Plugins → Manage and Install Plugins…** → **Installed** | la lista de complementos instalados |
| 2 | fila **LineReach** | quitar la marca | el grupo LineReach ha desaparecido del panel Processing Toolbox |

Sin cerrar la ventana Plugins, en la consola:

```python
"linereach" in qgis.utils.active_plugins
```

```
False
```

```python
registry.providerById("linereach") is None
```

```
True
```

QGIS ha llamado a `unload`, y el grupo ha salido del registro. Ahora volvemos a poner la marca:

```python
registry.providerById("linereach") is None
```

```
False
```

El grupo vuelve a estar en su sitio: QGIS ha importado de nuevo el paquete y ha llamado a `classFactory` y a `initGui`. Cerramos la ventana Plugins. El nombre `provider` de la consola se ha quedado con el grupo anterior, que ya está retirado; no lo volvemos a usar, y el grupo, cuando haga falta, lo tomamos otra vez del registro.

**En pocas palabras:** el complemento se instala desde el archivo ZIP con la ventana Plugins; QGIS lo descomprime en la carpeta de complementos del perfil y trabaja con esa copia; la marca de la lista llama a `unload` y a `initGui`.

## Pieza 7. La ejecución desde el complemento

Ejecutamos el algoritmo igual que lo ejecutábamos desde el módulo: las mismas capas y la misma nota sobre el territorio y las fechas de los datos. El informe lo escribimos en un archivo nuevo.

```python
output_folder = Path(project.homePath()) / "output"
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": "memory:", "REPORT": str(output_folder / "run_report_plugin_qgis44.txt")})
```

```python
output_44 = result["OUTPUT"]
```

Leemos el informe como una lista de líneas:

```python
report_44 = (output_folder / "run_report_plugin_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_44[1]
```

```
'tool: LineReach 0.4.dev0, algorithm linereach:distances'
```

La versión del informe sale de `metadata.txt`. La última línea del informe es el resultado:

```python
report_44[-1]
```

```
'result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}'
```

Los mismos 53, 175, 395, 950 y 2610. Comparamos el informe entero con el informe `run_report_qgis44.txt`, que el mismo algoritmo escribió en QGIS 4.4 antes del empaquetado, cuando ejecutábamos el módulo desde la consola:

```python
before = (output_folder / "run_report_qgis44.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, before) if line != other]
```

```
['tool', 'run', 'buildings']
```

Tres líneas son distintas, y cada una tiene explicación. `tool` es la versión de la herramienta: entonces `0.2.dev0` (aquel informe se escribió cuando la versión 0.2 aún estaba en marcha), y ahora `0.4.dev0`. `run` es la hora de la ejecución. `buildings` es la línea del archivo de edificios con su suma de comprobación: el archivo `buildings.gpkg` ha cambiado desde entonces, porque se le han añadido la capa de tiempos de los edificios y la de urgencia, y la suma se calcula sobre el archivo entero. La propia capa `residential_buildings` que contiene es la misma de antes, y el resultado lo confirma. Las líneas de las líneas eléctricas, del archivo de intervalos, del sistema de coordenadas y la del resultado han coincidido.

**En pocas palabras:** el algoritmo del complemento ha dado el mismo resultado que el módulo antes del empaquetado; en el informe solo han cambiado la versión, la hora y la suma del archivo de edificios, al que desde entonces se le han añadido capas.

## Pieza 8. QGIS 3.44

Instalamos el mismo archivo ZIP en la segunda versión. QGIS 4.4 no lo cerramos: en él nos espera la capa `output_44`.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | el Finder en macOS, el menú **Start** en Windows, el menú de programas en Linux | arrancar QGIS 3.44 | se ha abierto la ventana de QGIS 3.44 |
| 2 | QGIS 3.44 | **Plugins → Manage and Install Plugins… → Install from ZIP** → el mismo `linereach.zip` → **Install Plugin** → **Yes** | aparece durante unos segundos el mensaje **Plugin installed successfully** |
| 3 | ventana Plugins | a la izquierda, **Installed**; mirar la lista y pulsar **Close** | en la lista está **LineReach**, con su marca |
| 4 | QGIS 3.44 | **Project → Open…** → `linereach_lena.qgz` | se ha abierto el mismo proyecto; QGIS 3.44 avisa de que el proyecto está guardado con una versión más nueva |
| 5 | QGIS 3.44 | **Plugins → Python Console** | se ha abierto la consola de Python de QGIS 3.44 |

El proyecto abierto en 3.44 no lo guardamos. En la consola de QGIS 3.44:

```python
Qgis.version()
```

```
'3.44.16-Solothurn'
```

```python
qgis.utils.pluginMetadata("linereach", "version")
```

```
'0.4.dev0'
```

```python
[algorithm.id() for algorithm in QgsApplication.processingRegistry().providerById("linereach").algorithms()]
```

```
['linereach:distances']
```

El complemento también está activado aquí: QGIS 3.44 ha leído los mismos límites de versión, 3.44 ≤ 3.44.16 ≤ 4.99. Ejecutamos con las mismas capas; la capa de resultado la guardamos en un archivo, porque la memoria de QGIS 3.44 no se ve desde QGIS 4.4.

```python
project = QgsProject.instance()
```

```python
output_folder = Path(project.homePath()) / "output"
```

```python
buildings = project.mapLayersByName("residential_buildings")[0]
```

```python
lines = [project.mapLayersByName(name)[0] for name in ["lines_btn", "lines_osm"]]
```

```python
note = "Lena (INE 33033); cadastre 2026-08-21; BTN 2026-06-26; OpenStreetMap to 2026-12-13"
```

```python
result = processing.run("linereach:distances", {"BUILDINGS": buildings, "LINES": lines, "CRS": "EPSG:25830", "NOTE": note, "OUTPUT": str(output_folder / "distances_plugin_qgis344.gpkg"), "REPORT": str(output_folder / "run_report_plugin_qgis344.txt")})
```

```python
report_344 = (output_folder / "run_report_plugin_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
report_344[-1]
```

```
'result: 4183 buildings of 4183; buildings by band: {1: 53, 2: 175, 3: 395, 4: 950, 5: 2610}'
```

Cerramos QGIS 3.44: **QGIS → Quit QGIS** en macOS, **Project → Exit QGIS** en Windows y Linux; si QGIS pregunta si guardar el proyecto, no lo guardamos.

Volvemos a la consola de QGIS 4.4. Primero, los informes:

```python
report_344 = (output_folder / "run_report_plugin_qgis344.txt").read_text(encoding="utf-8").splitlines()
```

```python
[line.split(":")[0] for line, other in zip(report_44, report_344) if line != other]
```

```
['run', 'QGIS']
```

Solo son distintas la hora de la ejecución y la versión de QGIS. Ahora, cada edificio. La capa de QGIS 3.44 y el diccionario «referencia catastral → objeto»:

```python
layer_344 = QgsVectorLayer(str(output_folder / "distances_plugin_qgis344.gpkg"), "plugin_qgis344", "ogr")
```

```python
by_id = {f["localId"]: f for f in layer_344.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.0
```

```python
sum(1 for f in output_44.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

```python
sum(1 for f in output_44.getFeatures() if f["line_source"] != by_id[f["localId"]]["line_source"])
```

```
0
```

La mayor diferencia de distancias es cero; en ningún edificio difiere el intervalo ni la fuente de la línea.

**En pocas palabras:** un mismo archivo ZIP se ha instalado en QGIS 3.44 y 4.4 sin tocar nada; en los 4183 edificios, las dos versiones han dado lo mismo.

## Comprobamos el resultado por una segunda vía

El complemento lo hemos comparado consigo mismo: con el informe anterior del mismo algoritmo y con otra versión de QGIS. También hay un cálculo independiente. La capa de intervalos `buildings_bands` del proyecto no la calculó el algoritmo, sino el script de distancias, antes de que existiera el módulo del algoritmo. La comparamos con ella, en la consola de QGIS 4.4:

```python
bands_layer = project.mapLayersByName("buildings_bands")[0]
```

```python
by_id = {f["localId"]: f for f in bands_layer.getFeatures()}
```

```python
len(by_id)
```

```
4183
```

```python
max(abs(f["distance_m"] - by_id[f["localId"]]["distance_m"]) for f in output_44.getFeatures())
```

```
0.004999104114972397
```

Medio centímetro, y no más. La causa es conocida: el script escribía la distancia en la capa con dos decimales, y el algoritmo la guarda entera. Redondear al centímetro desplaza un número como mucho medio centímetro. Los intervalos:

```python
sum(1 for f in output_44.getFeatures() if f["band"] != by_id[f["localId"]]["band"])
```

```
0
```

Ni una diferencia. Las tres comparaciones (con el informe anterior, con QGIS 3.44 y con el script) dicen lo mismo: el empaquetado no ha cambiado el cálculo.

## Dato curioso

El límite superior de versiones de `metadata.txt` no es una formalidad. Un complemento escrito para QGIS 3 que no tenga esta línea no se activará en QGIS 4: QGIS le pondrá `3.99` [4]. La razón es algo que ya hemos visto con nuestros propios ojos: QGIS 3.44 está construido sobre Qt 5, y QGIS 4.4, sobre Qt 6, y un código escrito para una serie puede no funcionar en la otra. Por eso QGIS no decide por el autor. El autor comprueba él mismo el complemento en la serie nueva y sube el límite, y la línea `qgisMaximumVersion=4.99` es su firma debajo de la palabra «comprobado». Nuestra comprobación son las piezas 7 y 8 de esta lección.

## Secretos del programador

**Un número, un sitio.** El número de versión estaba en el registro de cambios y en el código, y el código se quedó una versión atrás. Un tercer sitio, `metadata.txt`, lo habría empeorado. La regla es la misma que para las velocidades de las carreteras y los intervalos: el valor se escribe una vez, y los demás lo leen.

**El archivo ZIP, a partir del commit, no de la carpeta.** `git archive` toma solo lo anotado en el historial. En el archivo no entrarán la caché de Python, los borradores ni archivos sueltos, y de cada archivo ZIP se puede decir a qué commit corresponde.

**QGIS trabaja con una copia.** Después de instalar, hay dos carpetas: la de trabajo, donde hacemos los cambios, y la copia del perfil, que es la que ejecuta QGIS. Si un cambio «no funciona», la primera pregunta es si se ha instalado el archivo ZIP nuevo.

**El complemento no toca lo ajeno.** `unload` retira solo lo que ha añadido el propio complemento. Por eso `initProcessing` solo guarda el grupo cuando el registro lo ha aceptado de verdad.

**La entrada se comprueba también con la biblioteca estándar.** `read`, de `configparser`, no avisa de que falta el archivo. Una sola línea, `if not ...: raise`, convierte ese silencio en un mensaje comprensible.

## Términos nuevos

| Término | Qué es |
|---|---|
| complemento | una carpeta con código de Python dentro de la carpeta de complementos del perfil de QGIS, que QGIS activa por sí solo al arrancar |
| carpeta del perfil | la carpeta donde QGIS guarda los ajustes y los complementos del usuario; en QGIS 3 y en QGIS 4 es distinta |
| archivo de descripción del complemento, `metadata.txt` | un archivo INI con el nombre, la versión y los límites de versión de QGIS |
| archivo INI | un archivo de texto de ajustes: secciones entre corchetes y líneas «clave=valor» |
| `configparser` | el módulo de la biblioteca estándar de Python para leer archivos INI |
| paquete | una carpeta con módulos y con el archivo `__init__.py`, que Python importa por el nombre de la carpeta |
| importación relativa | la importación de un módulo vecino del mismo paquete con un punto: `from . import linereach_core` |
| `classFactory` | la función del paquete a la que llama QGIS para obtener el objeto del complemento |
| `initGui`, `unload` | métodos del objeto del complemento: QGIS los llama al activarlo y al desactivarlo |
| `initProcessing` | el método que añade el grupo de algoritmos; QGIS puede llamarlo también sin la ventana |
| archivo ZIP del complemento | un archivo ZIP que contiene la carpeta del complemento |
| `git archive` | orden de Git: montar un archivo comprimido a partir del estado anotado en el historial |

## Si algo falla

**El complemento no se activa, y la última línea del mensaje de QGIS es `ModuleNotFoundError: No module named 'linereach_core'`**: en el módulo del algoritmo se ha quedado la importación antigua, `import linereach_core as core`. Corríjala por `from . import linereach_core as core`, haga el commit, monte otra vez el archivo ZIP e instálelo.

**`NameError: name 'project' is not defined`** (o `registry`, `tool_folder`, `output_44`): se ha cerrado la consola o QGIS, y los nombres que se dieron antes han desaparecido. Vuelva a escribir la línea en la que apareció ese nombre: para `project`, `registry` y `tool_folder` están reunidas en la pieza 5; `output_44` lo da la ejecución del algoritmo de la pieza 7.

**`ImportError: attempted relative import with no known parent package`**: el módulo del algoritmo se importa a la antigua, con la línea `import linereach_algorithm` desde la consola. Ahora forma parte de un paquete: `import linereach` y, después, `linereach.linereach_algorithm`.

**El complemento no se activa, y QGIS lo llama incompatible: `Plugin designed for QGIS 3.44 - 3.99`**: en `metadata.txt` falta la línea `qgisMaximumVersion=4.99`.

**`The Zip file is not a valid QGIS python plugin. No root folder was found inside.`**: el archivo ZIP se montó sin `--prefix=linereach/`: los archivos están en la raíz del ZIP, no en una carpeta.

**El complemento está activado, pero el grupo LineReach no está en el panel**: en esta sesión de QGIS el grupo ya se había registrado desde la consola, y el registro ha rechazado el segundo. Cierre QGIS y vuelva a abrirlo.

**`IndexError: list index out of range` en la consola de QGIS 3.44, en la línea de la capa `residential_buildings`**: en QGIS 3.44 no está abierto el proyecto `linereach_lena.qgz`, y no hay ninguna capa con ese nombre.

**`FileNotFoundError: no metadata.txt in ...`**: es nuestro mensaje del módulo del algoritmo: el archivo de descripción no está anotado en el historial y no ha entrado en el archivo ZIP. Compruébelo con `git status`.

**En el informe de ejecución aparece la versión anterior**: QGIS está ejecutando la copia antigua. Monte el archivo ZIP a partir del commit nuevo e instálelo otra vez.

## Sus datos

- En `metadata.txt` están su nombre, su dirección y su repositorio.
- Después de instalarlo, `qgis.utils.pluginMetadata("linereach", "version")` responde con el mismo número que aparece en el informe de ejecución.
- El resultado de la ejecución desde el complemento coincide con el resultado de su informe anterior, y usted puede explicar cada línea del informe que sea distinta.
- El complemento está instalado en sus dos versiones de QGIS, y en todos los edificios han dado lo mismo.

## Tres preguntas para pensar

1. ¿Por qué la línea `import linereach_core as core` funcionaba desde la consola y habría dejado de funcionar en el complemento?

:::{dropdown} Respuesta
En la consola añadíamos nosotros la carpeta de la herramienta a `sys.path`, y Python encontraba en ella el archivo `linereach_core.py`. QGIS añade a `sys.path` la carpeta de complementos, y la carpeta `linereach` que hay en ella es un paquete; el módulo de dentro del paquete se llama `linereach.linereach_core`, y desde dentro del paquete se toma con un punto.
:::

2. Hemos corregido el módulo del algoritmo en la carpeta de la herramienta y hemos guardado el archivo. ¿Por qué QGIS sigue calculando a la antigua?

:::{dropdown} Respuesta
QGIS ejecuta la copia de la carpeta de complementos del perfil, descomprimida del archivo ZIP. El cambio hay que anotarlo con un commit, montar un archivo ZIP nuevo con la orden `git archive` e instalarlo con **Install from ZIP**.
:::

3. ¿Para qué sirve la condición `if ... addProvider(provider):` en `initProcessing`?

:::{dropdown} Respuesta
`addProvider` responde `False` si en el registro ya hay un grupo con ese nombre. Entonces el complemento no lo guarda, y `unload` no retira nada. Sin la condición, `unload` intentaría retirar un grupo que el complemento no había añadido.
:::

## Tres ejercicios

1. ¿Qué archivos de Python hay en el archivo ZIP del complemento? Búsquelos en el índice del archivo, sin descomprimirlo.

:::{dropdown} Respuesta
Los nombres que terminan en `.py`:

```python
[name for name in names if name.endswith(".py")]
```

```
['linereach/__init__.py', 'linereach/linereach_algorithm.py', 'linereach/linereach_core.py', 'linereach/linereach_plugin.py', 'linereach/linereach_qgis.py', 'linereach/tests/test_core.py']
```

Seis archivos: los cinco módulos del complemento y las pruebas del núcleo.
:::

2. ¿En qué celda de la cuadrícula europea de 1 km está el punto de coordenadas x = 3 040 500, y = 2 363 500 en EPSG:3035? Responda con dos funciones del núcleo.

:::{dropdown} Respuesta
El núcleo se sigue importando desde la carpeta de la herramienta con su propio nombre:

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
x0, y0 = core.grid_cell(3040500, 2363500)
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2363E3040'
```

Es la celda de Lena con más edificios residenciales.
:::

3. ¿Cuántos edificios residenciales de Lena están a menos de 25 m de una línea, es decir, en los dos primeros intervalos de distancia, y cuántas viviendas hay en ellos? Cuéntelos en la capa `output_44`.

:::{dropdown} Respuesta
Una suma con condición:

```python
sum(1 for f in output_44.getFeatures() if f["band"] <= 2)
```

```
228
```

```python
sum(f["numberOfDwellings"] for f in output_44.getFeatures() if f["band"] <= 2)
```

```
397
```

228 edificios: los 53 y 175 del resultado del informe; en ellos hay 397 viviendas.
:::

## Notas y fuentes

1. LineReach: pliego de condiciones `docs/SPEC.md` (apartado 8, la plataforma), plan de versiones `docs/ROADMAP.md`. <https://github.com/ElviraGD-lab/linereach>
2. QGIS Documentation, PyQGIS Developer Cookbook, «Structuring Python Plugins»: los archivos obligatorios del complemento, la función `classFactory`, la tabla de entradas de `metadata.txt`. Página de la versión 3.44, consultada el 28.12.2026. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/plugins/plugins.html>
3. QGIS Documentation, PyQGIS Developer Cookbook, «Writing a Processing plugin»: los métodos `initProcessing`, `initGui` y `unload`, la entrada `hasProcessingProvider=yes`. Consultada el 28.12.2026. <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/processing.html>
4. QGIS 4.4.0, el código del programa en nuestro ordenador, leído el 28.12.2026: `qgis/utils.py` (carga, activación y desactivación del complemento), `pyplugin_installer/installer.py` (instalación desde ZIP, mensajes), `pyplugin_installer/installer_data.py` (límite superior de versión por defecto).
5. Python, documentación de la biblioteca estándar, `configparser`: el método `read` devuelve la lista de los archivos leídos y se salta los que no ha podido abrir; los valores se guardan como texto. <https://docs.python.org/3/library/configparser.html>
6. Dirección General del Catastro, INSPIRE Buildings, Lena, edición del 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
7. Instituto Geográfico Nacional, BTN, tema «Energia», edición del 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
8. OpenStreetMap, descarga de Geofabrik para Asturias, datos hasta el 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
9. Python, The Python Tutorial, apartados 6.4 «Packages» y 6.4.2 «Intra-package References»: el archivo `__init__.py`, la importación con un punto. <https://docs.python.org/3/tutorial/modules.html>
10. Git, documentación de la orden `git archive`: los parámetros `--format`, `--prefix` y `--output`; al archivo van los archivos del estado indicado. <https://git-scm.com/docs/git-archive>
11. Las respuestas las obtuvimos el 28.12.2026: la consola, en QGIS 4.4.0 y QGIS 3.44.16 (macOS); las pruebas, con el Python de QGIS 4.4.0 en el terminal de VS Code.
