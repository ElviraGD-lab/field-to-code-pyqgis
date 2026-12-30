---
title: "Las pruebas, solas en GitHub"
---

## Dónde lo dejamos

La herramienta LineReach está en la versión 0.4: una sola ejecución del complemento da los seis resultados del pliego de condiciones. El núcleo tiene dieciséis pruebas, y hasta ahora las lanzábamos nosotros, con una orden en el terminal, cuando nos acordábamos. Hoy las pruebas empiezan a lanzarse sin nosotros: después de cada envío del historial a GitHub, las ejecuta el propio GitHub, en una máquina limpia y con un Python normal, sin QGIS. Junto a las pruebas se coloca una segunda comprobación: un programa que lee el código y busca en él los sitios sospechosos.

Hoy no hay cálculos, y QGIS no nos hará falta: todo el trabajo se hace en VS Code y en la web de GitHub.

Los archivos de la lección. Hay dos nombres nuevos:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/.github/workflows/tests.yml` | **archivo del flujo de trabajo** | archivo nuevo: lo que hace GitHub después de cada envío del historial |
| `linereach/pyproject.toml` | **archivo de configuración de la comprobación** | archivo nuevo: la configuración del programa que comprueba el código |

Los archivos que modificamos hoy:

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| módulo del algoritmo general `linereach/linereach_municipality.py` | dos pares de paréntesis | pieza 4 |
| módulo de resultados `linereach/linereach_results.py` | un nombre | pieza 4 |
| `linereach/README.md` | dos filas de la tabla de archivos | pieza 5 |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. Según el plan de versiones, la versión siguiente, la 0.9, son las comprobaciones: cada comprobación de las reglas de comprobación de la herramienta está hecha y descrita, y las pruebas se lanzan solas con cada anotación en el historial [1]. La segunda mitad de esa frase la hacemos hoy. La versión no cambia por ello.

## Preparación

**VS Code** está abierto con la carpeta de la herramienta `linereach`, y el terminal, en esa carpeta.

**La carpeta, limpia:**

```
git status
```

En la respuesta aparece `nothing to commit, working tree clean`.

**El repositorio de la herramienta está en GitHub**, y `git push` envía allí el historial.

## Qué queremos saber

Cómo conseguir que las pruebas se lancen después de cada anotación en el historial sin que intervengamos nosotros, y qué dirá de nuestro código un programa que lo comprueba sin ejecutarlo.

La idea de la lección:

```
   our computer                              GitHub
   git commit, git push   --------------->   the repository gets the new commit
                                                    |
                                                    v
                                 a clean Linux machine, started for this push
                                   1. takes the files of the repository
                                   2. installs Python 3.12 (no QGIS)
                                   3. runs the tests of the core
                                   4. runs the linter over the code
                                                    |
                                                    v
                                 a green tick or a red cross next to the commit
```

El esquema se lee de arriba abajo. Anotamos un cambio y lo enviamos a GitHub. GitHub ve en el repositorio el archivo del flujo de trabajo y hace lo que pone en él: arranca para ese envío una máquina limpia con Linux, copia en ella los archivos del repositorio, instala Python, ejecuta las pruebas del núcleo y comprueba el código. El resultado se ve en la página del repositorio: una marca verde si todo ha pasado, una cruz roja si ha fallado aunque sea un paso.

Este tipo de comprobación tiene nombre: **integración continua**, en inglés continuous integration, abreviado CI. De ella queremos tres cosas.

1. **Las pruebas no dependen de nuestra memoria.** Es fácil olvidarse de lanzarlas antes de enviar. GitHub no se olvida.
2. **Una máquina limpia.** En nuestro ordenador está instalado QGIS, y están nuestras carpetas y nuestra configuración. En la máquina de GitHub no hay nada más que los archivos del repositorio y Python. Si las pruebas pasan allí, el núcleo de verdad no depende ni de QGIS ni de nuestro ordenador. Así lo concebimos desde el principio, y ahora eso se comprueba cada vez.
3. **El resultado lo ve todo el mundo.** Quien abre el repositorio ve la marca junto a la última anotación.

Cinco piezas:

1. **Las pruebas con un Python normal.** Primero, en casa.
2. **El archivo del flujo de trabajo.** Qué hace GitHub y en qué orden.
3. **El linter.** Un programa que lee el código, y lo que ha dicho del nuestro.
4. **Tres cambios y el archivo de configuración.**
5. **Lo anotamos, lo enviamos y lo miramos en GitHub.**

La comprobación de la lección: las pruebas pasan con un Python sin QGIS; después del envío, junto a la anotación en GitHub aparece una marca verde; una prueba estropeada a propósito da un fallo.

## Datos de partida

No hay datos: las pruebas del núcleo calculan sobre los casos escritos en las propias pruebas y solo leen los archivos de ajustes de la carpeta `config`.

## Pieza 1. Las pruebas con un Python normal

Hasta ahora lanzábamos las pruebas con el Python de QGIS: está dentro del programa QGIS y conoce sus bibliotecas. En la máquina de GitHub no hay QGIS. Por eso primero comprobamos en casa que a las pruebas les basta con un Python normal, el que está instalado en el sistema aparte de QGIS.

En el terminal de VS Code, desde la carpeta `linereach`:

```bash
python3 --version
```

```
Python 3.14.6
```

En nuestro caso es Python 3.14, no el de QGIS 4.4 (que es el 3.12). El número puede ser otro; lo que importa es que se trata de un Python aparte. En Windows, el Python aparte se llama `python` o `py`; según la documentación de Python, sin comprobarlo en nuestro ordenador [2].

Las pruebas, con este Python:

```bash
python3 -m unittest discover -s tests -v
```

Las últimas líneas de la respuesta:

```
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

Las dieciséis pruebas han pasado sin QGIS. Así tiene que ser: el archivo de pruebas solo usa el núcleo, y en el núcleo no hay ni una línea `import` de QGIS.

**En pocas palabras:** a las pruebas del núcleo les basta con un Python normal; por tanto, se pueden lanzar en una máquina donde no hay QGIS.

## Pieza 2. El archivo del flujo de trabajo

GitHub busca en el repositorio la carpeta `.github/workflows`. Cada archivo de esa carpeta que termina en `.yml` describe un flujo de trabajo: cuándo lanzarlo y qué hacer en él [3]. Un archivo así se llama workflow.

Creamos las carpetas y el archivo. En VS Code, en el panel **Explorer**: clic en la carpeta `linereach` → el botón **New Folder…** → el nombre `.github` (con un punto al principio) → **Enter**. Clic en la carpeta nueva `.github` → **New Folder…** → `workflows` → **Enter**. Clic en la carpeta `workflows` → **New File…** → `tests.yml` → **Enter**.

Escribimos en el archivo:

```yaml
# Runs on GitHub after every push: the tests of the core on plain Python, then the linter.
name: Tests

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - name: Tests of the core
        run: python -m unittest discover -s tests -v
      - name: Linter
        run: |
          python -m pip install ruff==0.17.8
          ruff check .
```

Este archivo está escrito en el lenguaje YAML. En él, como en Python, el anidamiento se marca con la sangría, solo que aquí la sangría es de dos espacios, y el tabulador está prohibido. Por eso pegamos el archivo entero en el archivo vacío, desde la primera columna (`Col 1` en la barra de estado de VS Code), y no tocamos las sangrías.

Lo leemos de arriba abajo.

| Línea | Qué significa |
|---|---|
| `name: Tests` | el nombre del flujo de trabajo; con él aparece en GitHub |
| `on:` | cuándo lanzarlo |
| `push:` y `branches: [main]` | después de cada envío a la rama `main` |
| `pull_request:` | y también cuando alguien propone un cambio a nuestro repositorio |
| `permissions:` y `contents: read` | el flujo de trabajo solo tiene permiso para leer los archivos del repositorio; no puede cambiar nada en él |
| `jobs:` y `tests:` | en el flujo de trabajo hay un solo trabajo, al que hemos llamado `tests` |
| `runs-on: ubuntu-latest` | el trabajo se hace en una máquina de GitHub con Linux Ubuntu |
| `steps:` | los pasos del trabajo, por orden; cada uno empieza con un guion |
| `uses: actions/checkout@v7` | un paso ya hecho de GitHub: copiar en la máquina los archivos del repositorio |
| `uses: actions/setup-python@v7` y `python-version: "3.12"` | un paso ya hecho de GitHub: instalar Python 3.12, la misma versión que en QGIS 4.4 [4] |
| `name: Tests of the core` y `run: …` | nuestro paso: la orden de las pruebas, la misma que acabamos de lanzar, solo que aquí Python se llama `python` |
| `name: Linter` y `run: \|` | nuestro paso, de dos órdenes; la barra `\|` significa que a continuación vienen varias líneas |

El número de versión de Python va entre comillas: una versión es un texto y no un número, y en la descripción de la propia acción también está escrita entre comillas [4].

Las palabras `actions/checkout@v7` y `actions/setup-python@v7` son los nombres de pasos ya hechos y los números de sus versiones. Los escribe y los mantiene el propio GitHub; las últimas ediciones a día de hoy son la 7.0.1 y la 7.1.0 [5].

Los dos pasos a los que hemos puesto nombre nosotros están unidos por una regla: **si un paso termina con un error, el flujo de trabajo sale rojo.** La orden de las pruebas termina con un error cuando no ha pasado aunque sea una prueba. La segunda orden, `ruff check .`, cuando ha encontrado en el código aunque sea un aviso. De ella trata la pieza siguiente.

Guardamos el archivo.

**En pocas palabras:** el archivo del flujo de trabajo está en `.github/workflows`; en él se dice cuándo lanzar el flujo de trabajo y qué pasos tiene; un paso con error pone el flujo de trabajo en rojo.

## Pieza 3. El linter

Las pruebas comprueban el código ejecutándolo. Hay también otra manera: leer el texto del código, sin ejecutarlo, y encontrar los sitios que parecen un error. El programa que hace esto se llama **linter**. No sabe qué tiene que calcular el código; sabe qué aspecto tienen los descuidos típicos: un nombre creado y nunca usado, un módulo importado y olvidado, una coma que ha desaparecido entre dos textos de una lista.

Usamos el linter **ruff**: sus autores lo describen como un linter para Python muy rápido, escrito en Rust [6]. En el archivo del flujo de trabajo de él se encargan dos líneas: la primera instala ruff en la versión 0.17.8, y la segunda lanza la comprobación de todos los archivos de Python de la carpeta (el punto del final quiere decir «esta carpeta»).

La versión la hemos indicado con exactitud, `==0.17.8`. En un linter, el conjunto de reglas cambia con cada versión, y sin una versión exacta un flujo de trabajo que hoy sale verde podría salir rojo mañana sin que hubiéramos tocado nada.

Miremos qué dice ahora ruff de nuestro código. Hemos lanzado esa misma versión sobre los archivos de la herramienta; esta es su respuesta en forma breve, una línea por aviso:

```
linereach_algorithm.py:8:1: I001 [*] Import block is un-sorted or un-formatted
linereach_core.py:8:1: I001 [*] Import block is un-sorted or un-formatted
linereach_municipality.py:9:1: I001 [*] Import block is un-sorted or un-formatted
linereach_municipality.py:190:13: ISC004 Unparenthesized implicit string concatenation in collection
linereach_municipality.py:194:13: ISC004 Unparenthesized implicit string concatenation in collection
linereach_qgis.py:7:1: I001 [*] Import block is un-sorted or un-formatted
linereach_results.py:9:1: I001 [*] Import block is un-sorted or un-formatted
linereach_results.py:105:9: RUF059 Unpacked variable `tree` is never used
Found 8 errors.
```

Todas las líneas tienen la misma estructura: el archivo, el número de línea, el número de columna, el código de la regla y su texto. Hay ocho avisos y tres reglas. Analizamos cada una y decidimos qué hacer con ella: el linter aconseja, y decidimos nosotros.

**`ISC004`, dos avisos en el módulo del algoritmo general.** En la lista de líneas del resumen hay líneas largas escritas en varios trozos seguidos:

```python
            f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
            f"{urgency_numbers['sections with buildings']} with buildings near them; "
            f"buildings near a line: {urgency_numbers['buildings near a line']}",
```

Python une en uno solo los textos que están uno al lado del otro sin coma. Lo aprovechamos a propósito: tres trozos forman una línea del informe. Pero a simple vista esta forma de escribir no se distingue de una lista en la que se ha olvidado una coma. La regla habla justo de eso: dentro de una lista, una unión sin paréntesis se parece demasiado a una coma olvidada; si es intencionada, hay que ponerla entre paréntesis [7]. El aviso tiene razón. Ponemos los paréntesis.

**`RUF059`, un aviso en el módulo de resultados.** En la línea

```python
        tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
```

`dijkstra` devuelve dos valores, y recibimos los dos, pero `tree` no lo usamos después en ningún sitio: solo nos hacen falta los segundos, `cost`. La regla pide que dejemos claro que el nombre no hace falta a propósito, empezándolo con un guion bajo [8]. También tiene razón. El nombre pasará a ser `_tree`.

**`I001`, cinco avisos, uno por archivo.** Este trata del orden de las líneas `import` al comienzo del archivo. A juzgar por el cambio que propone ruff, su orden es este: en cada grupo, primero las líneas `import …` y después las `from … import …`, y una lista larga de nombres, con un nombre por línea. Nuestro orden es otro, y es el mismo en todos los archivos de la herramienta: primero las líneas `from … import …` y después las `import …`. Aquí no hay error; hay dos costumbres distintas. La nuestra no la cambiamos: desactivamos la regla `I001` en la configuración y anotamos allí mismo por qué.

El resultado del análisis: tres cambios en el código y una regla desactivada con su explicación.

**En pocas palabras:** el linter lee el código sin ejecutarlo; ruff ha encontrado ocho avisos de tres reglas; dos reglas las aceptamos y corregimos el código, y una la desactivamos, porque tenemos nuestro propio orden de importaciones.

## Pieza 4. Tres cambios y el archivo de configuración

**El primer cambio: los paréntesis de la línea sobre el tiempo de llegada.**

*Para qué.* El aviso `ISC004`: dejar claro que los tres trozos son una sola línea.

*Dónde.* El módulo del algoritmo general `linereach_municipality.py`, el método `processAlgorithm`, la lista `summary = [`. Tres líneas seguidas; la primera empieza por `f"travel time:`. Las seleccionamos enteras, desde el principio de la primera línea hasta el final de la tercera, y pegamos en su lugar las nuevas.

Antes:

```python
            f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
            f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
            f"buildings with a travel time: {time_numbers['buildings with a travel time']}",
```

Después:

```python
            (f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
             f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
             f"buildings with a travel time: {time_numbers['buildings with a travel time']}"),
```

*Qué ha cambiado.* Delante del primer trozo ha aparecido un paréntesis de apertura, y después del tercero, delante de la coma, uno de cierre. La segunda y la tercera línea se han desplazado un espacio a la derecha, para que los trozos queden justo uno debajo de otro. La sangría de la primera línea es la de antes, doce espacios.

**El segundo cambio: los paréntesis de la línea sobre los tramos.**

*Para qué.* El mismo aviso.

*Dónde.* La misma lista, tres líneas más abajo: la primera empieza por `f"line sections:`.

Antes:

```python
            f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
            f"{urgency_numbers['sections with buildings']} with buildings near them; "
            f"buildings near a line: {urgency_numbers['buildings near a line']}",
```

Después:

```python
            (f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
             f"{urgency_numbers['sections with buildings']} with buildings near them; "
             f"buildings near a line: {urgency_numbers['buildings near a line']}"),
```

*Qué ha cambiado.* Los mismos dos paréntesis y el mismo desplazamiento de dos líneas en un espacio.

**El tercer cambio: un nombre que no se usa.**

*Para qué.* El aviso `RUF059`.

*Dónde.* El módulo de resultados `linereach_results.py`, la función `travel_times`, el bucle `for name, tied in zip(names, tied_points):`. La línea justo debajo.

Antes:

```python
        tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
```

Después:

```python
        _tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
```

*Qué ha cambiado.* Delante de `tree` ha aparecido un guion bajo. Aquí es más sencillo no pegar la línea, sino poner el cursor delante de la letra `t` y teclear un carácter.

Guardamos los dos archivos.

**El archivo de configuración de la comprobación.** En VS Code: clic en la carpeta `linereach` → **New File…** → `pyproject.toml` → **Enter**. Escribimos:

```toml
# Settings of the tools that check the code of LineReach.

[tool.ruff]
target-version = "py312"                 # the Python of QGIS 4.4

[tool.ruff.lint]
ignore = ["I001"]                        # the order of imports: we keep our own, the same in every file
```

El archivo `pyproject.toml` es el sitio acordado para la configuración de las herramientas que trabajan con código en Python; ruff busca su configuración en él, en el apartado `[tool.ruff]` [9]. El formato se llama TOML: entre corchetes, el nombre del apartado; debajo, líneas «nombre = valor»; después de `#`, un comentario.

| Línea | Qué significa |
|---|---|
| `target-version = "py312"` | el código tiene que funcionar en Python 3.12: ruff no aconsejará lo que apareció en versiones más nuevas |
| `ignore = ["I001"]` | la regla `I001` está desactivada; el motivo está escrito al lado |

Guardamos el archivo.

**Comprobamos que los cambios no han roto nada.** La comprobación de lectura de los dos archivos modificados, y las pruebas:

```bash
python3 -m py_compile linereach_results.py linereach_municipality.py
```

La orden no dice nada: los dos archivos se pueden leer.

```bash
python3 -m unittest discover -s tests
```

```
................
----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

Después de estos tres cambios, y con este archivo de configuración, ruff, en la misma versión, responde sobre nuestros archivos con una sola línea:

```
All checks passed!
```

El complemento con los tres cambios también lo hemos comprobado ejecutándolo en Lena: el informe de ejecución es el mismo, línea por línea, salvo la hora de la ejecución y el número de versión [10]. Los paréntesis y el guion bajo solo cambian la forma de escribir, y el cálculo sigue siendo el de antes; por eso hoy no volvemos a montar el archivo ZIP del complemento.

**En pocas palabras:** dos pares de paréntesis y un guion bajo resuelven tres avisos; la regla sobre el orden de las importaciones está desactivada en `pyproject.toml` con su explicación; las pruebas pasan.

## Pieza 5. Lo anotamos, lo enviamos y lo miramos en GitHub

**Cambio: el README.** Abrimos `linereach/README.md`.

*Para qué.* En la carpeta hay dos archivos nuevos, y la tabla de archivos tiene que nombrarlos.

*Dónde.* La tabla de archivos, la última fila, `tests/test_core.py`. Las dos filas nuevas van justo debajo.

Antes:

```markdown
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

Después:

```markdown
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
| `.github/workflows/tests.yml` | on GitHub, after every push: the tests of the core on plain Python and the linter |
| `pyproject.toml` | settings of the linter |
```

*Qué ha cambiado.* Se han añadido dos filas.

Guardamos el archivo.

**Lo anotamos en el historial.**

```
git status
```

En la respuesta hay tres archivos modificados, `README.md`, `linereach_municipality.py` y `linereach_results.py`, y dos nuevos: `.github/` y `pyproject.toml`.

```
git add .github pyproject.toml README.md linereach_municipality.py linereach_results.py
git commit -m "Tests and linter run on GitHub after every push; three remarks of the linter fixed"
git push
```

**Lo miramos en GitHub.** El flujo de trabajo empieza solo en cuanto GitHub ha recibido la anotación.

| N.º | Dónde | Qué hacer | Qué debe pasar |
|---|---|---|---|
| 1 | el navegador | abrir en GitHub la página de su repositorio `linereach` | la página del repositorio; bajo su nombre, una fila de pestañas |
| 2 | la página del repositorio | la pestaña **Actions** | la lista de ejecuciones; la de arriba se llama como nuestra anotación, `Tests and linter run on GitHub…` |
| 3 | la lista de ejecuciones | esperar a que el círculo amarillo a la izquierda de la anotación se convierta en un símbolo | una marca verde: todos los pasos han pasado |
| 4 | la lista de ejecuciones | clic en el nombre de la ejecución y luego en el trabajo `tests` | los pasos por orden, cada uno con su marca; el paso **Tests of the core** se despliega en un registro con dieciséis líneas `ok`, y el paso **Linter** termina con la línea `All checks passed!` |

El orden «pestaña Actions, ejecución, trabajo, registro de pasos» sigue la documentación de GitHub [3]. Junto a nuestros pasos, en el trabajo aparecen pasos auxiliares del propio GitHub: `Set up job` al principio, y `Post …` y `Complete job` al final; los dos pasos ya hechos se llaman `Run actions/checkout@v7` y `Run actions/setup-python@v7`.

```{figure} ../images/ch11-01-actions-green.png
:alt: La página de una ejecución del flujo de trabajo Tests en GitHub: el trabajo `tests` con una marca verde y la lista de pasos, con el paso Tests of the core desplegado y sus últimas líneas, `Ran 16 tests` y `OK`
:width: 80%

La página de una ejecución del flujo de trabajo Tests en GitHub: el trabajo `tests` con una marca verde y la lista de pasos, con el paso Tests of the core desplegado y sus últimas líneas, `Ran 16 tests` y `OK`.
```

Si en lugar de la marca aparece una cruz roja, no es una avería, sino el flujo de trabajo haciendo su trabajo: el paso con la cruz se despliega en un registro, y en él están las mismas palabras que veríamos en el terminal. En una prueba es la línea `FAIL` con el nombre de la prueba; en el linter, la línea con el archivo, el número de línea y el código de la regla.

**En pocas palabras:** en el historial hay una anotación con dos archivos nuevos y tres cambios; después de `git push`, GitHub lanza él solo el flujo de trabajo, y su resultado se ve en la pestaña Actions.

## Comprobamos el resultado por una segunda vía

Un flujo de trabajo que siempre sale verde no demuestra nada mientras no hayamos visto que sabe ponerse rojo. Lo comprobamos en casa, con la misma orden que ejecuta GitHub: estropeamos a propósito una prueba.

Abrimos `tests/test_core.py` y buscamos la prueba `test_segment_minutes`. En ella está la línea

```python
        self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.8)
```

Un segmento de 2,4 km a 80 km/h son 1,8 minutos. Cambiamos en esa línea `1.8` por `1.9` y guardamos el archivo. Lanzamos las pruebas:

```bash
python3 -m unittest discover -s tests
```

```
........F.......
======================================================================
FAIL: test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<tool folder>/tests/test_core.py", line 77, in test_segment_minutes
    self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.9)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1.7999999999999998 != 1.9 within 7 places (0.10000000000000009 difference)

----------------------------------------------------------------------
Ran 16 tests in 0.008s

FAILED (failures=1)
```

En lugar de `<tool folder>`, en la respuesta aparece la ruta de la carpeta de la herramienta en nuestro ordenador. Quince puntos y una letra `F`: una prueba de dieciséis no ha pasado. La respuesta nombra la prueba, la línea y los dos números: la función ha dado 1,8, y la prueba esperaba 1,9. La orden ha terminado con un error, y en GitHub un paso así habría puesto el flujo de trabajo en rojo.

Devolvemos el `1.8` (**Cmd+Z** en macOS, **Ctrl+Z** en Windows y Linux), guardamos el archivo y comprobamos que todo está en su sitio:

```bash
python3 -m unittest discover -s tests
```

```
................
----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

```
git status
```

En la respuesta aparece `nothing to commit, working tree clean`: la prueba estropeada no ha entrado en el historial.

## Qué mostramos y qué no

En el repositorio y en el registro del flujo de trabajo no hay ni un edificio ni un archivo de datos: las pruebas calculan sobre casos inventados. El registro del flujo de trabajo de un repositorio abierto lo ve todo el mundo, y esa es una razón más para tener los datos fuera del repositorio.

## Dato curioso

La palabra «linter» es más antigua que Python. Un programa llamado `lint` nació en los Bell Laboratories: el documento de Stephen C. Johnson «Lint, a C Program Checker» está fechado el 26 de julio de 1978. Leía programas en el lenguaje C, encontraba en ellos errores y sitios poco claros, y comprobaba los tipos con más rigor que el compilador [11]. En inglés, lint es la pelusa que se acumula en la ropa: una menudencia que uno se quita antes de salir de casa. El nombre se quedó para todos los programas de este tipo.

## Secretos del programador

**La comprobación que se puede olvidar se le encarga a una máquina.** La regla «antes de enviar, lanza las pruebas» se sostiene con la memoria. El archivo del flujo de trabajo se sostiene solo.

**Una máquina limpia es más honrada que la propia.** En el ordenador de uno siempre hay algo instalado y algo configurado. Unas pruebas que pasan donde solo están el repositorio y Python demuestran más.

**Las versiones se indican con exactitud.** `ruff==0.17.8`, `python-version: "3.12"`, `@v7`: el flujo de trabajo tiene que dar la misma respuesta sobre el mismo código, hoy y dentro de un año.

**El linter aconseja; decide una persona.** Dos reglas las hemos aceptado y una la hemos desactivado. La regla desactivada está anotada en el archivo de configuración junto con el motivo: dentro de un año se verá que fue una decisión y no un descuido.

**En un flujo de trabajo verde se confía después de uno rojo.** Una comprobación que no ha fallado nunca conviene hacerla fallar a propósito al menos una vez.

## Términos nuevos

| Término | Qué es |
|---|---|
| integración continua, CI | las comprobaciones que el servidor hace por sí solo después de cada envío del historial |
| flujo de trabajo, workflow | uno de esos conjuntos de comprobaciones; lo describe un archivo de `.github/workflows` |
| archivo del flujo de trabajo, `tests.yml` | cuándo lanzar el flujo de trabajo y qué pasos tiene |
| trabajo, paso | un trabajo se hace en una sola máquina y consta de pasos; un paso es una acción ya hecha (`uses`) o una orden nuestra (`run`) |
| YAML | el lenguaje del archivo del flujo de trabajo: el anidamiento, con sangrías de dos espacios |
| linter | un programa que lee el código sin ejecutarlo y encuentra los sitios sospechosos |
| ruff | el linter para Python que usamos |
| regla del linter | una propiedad del código que se comprueba; cada una tiene su código, por ejemplo `ISC004` |
| `pyproject.toml`, archivo de configuración de la comprobación | el archivo de configuración de las herramientas que trabajan con el código; en nuestro caso, con la configuración de ruff |
| TOML | el formato de ese archivo: apartados entre corchetes y líneas «nombre = valor» |

## Si algo falla

**`python3: command not found`** (o, en Windows, `'python3' is not recognized`): en el sistema no hay un Python aparte, o se llama de otra manera. En Windows pruebe `py`; si tampoco existe, instale Python desde python.org [2]. Las pruebas siguen funcionando con el Python de QGIS, y en GitHub Python lo instala el propio flujo de trabajo.

**En la pestaña Actions no hay ninguna ejecución**: el archivo del flujo de trabajo no está donde debe o no tiene el nombre correcto. La ruta tiene que ser exactamente `.github/workflows/tests.yml`: la carpeta `.github`, con el punto; dentro, `workflows`; y dentro, el archivo. Compruebe `git status` y que la anotación se ha enviado: `git push`.

**Hay una ejecución, pero con una cruz roja enseguida, sin pasos, y con las palabras `Invalid workflow file`**: en el archivo del flujo de trabajo hay una sangría desplazada o un tabulador. Compare el archivo con el de la lección: dos espacios por nivel.

**Una cruz roja en el paso Tests of the core**: no ha pasado una prueba. Despliegue el paso: en el registro hay una línea `FAIL` o `ERROR` con el nombre de la prueba. Lance las pruebas en su ordenador con la misma orden.

**Una cruz roja en el paso Linter**: ruff ha encontrado un aviso. En el registro están el archivo, el número de línea y el código de la regla. Casi siempre es uno de los tres cambios de la pieza 4 hecho a medias, o el archivo `pyproject.toml` no ha entrado en la anotación.

**`SyntaxError` de `py_compile` después de los cambios**: hay un paréntesis sin cerrar. En cada una de las dos líneas del informe, el paréntesis se abre delante del primer trozo y se cierra después del tercero, delante de la coma.

## Sus datos

- Las pruebas pasan con el Python normal de su sistema, sin QGIS.
- Junto a su anotación en GitHub hay una marca verde, y también en cada paso del trabajo `tests`.
- Una prueba estropeada a propósito da `FAILED (failures=1)`, y después de deshacer el cambio `git status` está limpio.

## Tres preguntas para pensar

1. ¿Para qué lanzar las pruebas en la máquina de GitHub, si pasan en nuestro ordenador?

:::{dropdown} Respuesta
En nuestro ordenador está instalado QGIS y están nuestros archivos; allí las pruebas pueden pasar gracias a algo que otros no tienen. En la máquina de GitHub solo están los archivos del repositorio y Python. Si las pruebas pasan allí, el núcleo no depende ni de QGIS ni de nuestro ordenador, y eso se comprueba después de cada envío, no cuando nos acordamos.
:::

2. ¿Por qué en el archivo del flujo de trabajo la versión de ruff se indica con exactitud, `ruff==0.17.8`?

:::{dropdown} Respuesta
El conjunto de reglas del linter cambia de una versión a otra. Sin una versión exacta, el flujo de trabajo tomaría cada vez la más nueva, y un día saldría rojo sin que hubiéramos cambiado nada: la regla ha aparecido y el código es el mismo.
:::

3. ¿En qué se diferencia la regla `I001` de las otras dos, y por qué la hemos desactivado en lugar de corregir el código?

:::{dropdown} Respuesta
`ISC004` y `RUF059` señalan sitios que parecen un error: una coma olvidada y un nombre que no hace falta. `I001` solo habla del orden de las líneas `import`; nosotros tenemos el nuestro, el mismo en todos los archivos. Son dos costumbres y no un error; por eso la regla está desactivada en la configuración, con el motivo anotado.
:::

## Tres ejercicios

1. Fíjese en el apartado `on:` del archivo del flujo de trabajo. ¿Se lanzará el flujo de trabajo si se envía a GitHub una anotación en una rama llamada `trial`?

:::{dropdown} Respuesta
No. El apartado dice `push:` y `branches: [main]`: después de un envío, el flujo de trabajo solo se lanza para la rama `main`. Se lanzará cuando desde la rama `trial` se proponga un cambio a `main`: de eso se encarga la línea `pull_request:`. Según la documentación de GitHub; sin comprobarlo en nuestro repositorio [3].
:::

2. ¿Cuántas pruebas hay en la clase `TestUrgency`? Lance solo esas: la orden de las pruebas tiene la opción `-k`, y detrás se escribe una parte del nombre.

:::{dropdown} Respuesta
```bash
python3 -m unittest discover -s tests -v -k TestUrgency
```

```
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

Dos pruebas: la clase de urgencia según el intervalo y los minutos, y la lectura del archivo de urgencia.
:::

3. En la prueba estropeada, la respuesta fue `1.7999999999999998 != 1.9`. ¿Por qué la función no dio exactamente 1,8, y por qué la prueba correcta pasa de todos modos?

:::{dropdown} Respuesta
El ordenador guarda los números con decimales en forma binaria, y 2,4 / 80 × 60 no sale exactamente 1,8, sino 1,7999999999999998. La prueba está escrita con `assertAlmostEqual`: compara los números con una precisión de siete decimales, y para ella eso es 1,8. Con `assertEqual`, la prueba correcta no pasaría.
:::

## Notas y fuentes

1. LineReach: plan de versiones `docs/ROADMAP.md` (versión 0.9), reglas de comprobación `CHECKS.md`. <https://github.com/ElviraGD-lab/linereach>
2. Python Software Foundation, «Using Python on Windows»: las órdenes `python` y `py`. <https://docs.python.org/3/using/windows.html> (consultado el 29.12.2026).
3. GitHub Docs, «Quickstart for GitHub Actions»: el archivo del flujo de trabajo está en la carpeta `.github/workflows`; las ejecuciones se ven en la pestaña Actions, y el registro de los pasos, en el trabajo de la ejecución. <https://docs.github.com/en/actions/writing-workflows/quickstart> «Workflow syntax for GitHub Actions»: `on.push.branches`, `on.pull_request`, `permissions`. <https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions> (consultado el 29.12.2026).
4. GitHub, la acción `actions/setup-python`, descripción: el parámetro `python-version` entre comillas; se recomienda indicar la versión de forma explícita. <https://github.com/actions/setup-python> (consultado el 29.12.2026). El Python de QGIS 4.4.0 en nuestro ordenador es el 3.12.11, según el informe de ejecución de la herramienta.
5. GitHub, ediciones de las acciones: `actions/checkout` 7.0.1, del 20.07.2026; `actions/setup-python` 7.1.0, del 22.10.2026; ruff 0.17.8, del 17.12.2026. <https://github.com/actions/checkout/releases>, <https://github.com/actions/setup-python/releases>, <https://github.com/astral-sh/ruff/releases> (consultado el 29.12.2026).
6. Astral, documentación de ruff: «An extremely fast Python linter and code formatter, written in Rust». <https://docs.astral.sh/ruff/> (consultado el 29.12.2026).
7. Astral, documentación de ruff, la regla `ISC004` (implicit-string-concatenation-in-collection-literal): la unión de textos dentro de una lista se parece a una coma olvidada; una unión intencionada se pone entre paréntesis. <https://docs.astral.sh/ruff/rules/implicit-string-concatenation-in-collection-literal/> (consultado el 29.12.2026).
8. Astral, documentación de ruff, la regla `RUF059` (unused-unpacked-variable): un nombre recibido al desempaquetar y no usado; un nombre que no hace falta se empieza con un guion bajo. <https://docs.astral.sh/ruff/rules/unused-unpacked-variable/> (consultado el 29.12.2026).
9. Astral, documentación de ruff, «Configuring Ruff» y «Default Rules»: la configuración en `pyproject.toml`, apartado `[tool.ruff]`; las reglas activadas sin configuración, entre ellas `I001`, `ISC004` y `RUF059`. <https://docs.astral.sh/ruff/configuration/>, <https://docs.astral.sh/ruff/default-rules/> (consultado el 29.12.2026).
10. Las respuestas las obtuvimos el 29.12.2026: el terminal de VS Code, Python 3.14.6 (macOS); ruff 0.17.8, sobre los archivos de la herramienta antes y después de los cambios (Linux, Python 3.13); el complemento con los tres cambios, ejecutado en Lena en QGIS 4.4.0; el flujo de trabajo en GitHub, ejecutado el 29.12.2026 en el repositorio de la herramienta: todos los pasos con su marca, dieciséis pruebas y `All checks passed!` en el registro.
11. S. C. Johnson, «Lint, a C Program Checker», Bell Laboratories, 26 July 1978. <https://wolfram.schneider.org/bsd/7thEdManVol2/lint/lint.pdf> (consultado el 30.12.2026).
