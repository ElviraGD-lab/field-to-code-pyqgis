---
title: "El núcleo sin QGIS y las primeras pruebas"
---

## Dónde lo dejamos

La versión 0.1 de la herramienta está lista: la distancia de cada edificio residencial a la línea más cercana, el intervalo, la tabla por parroquias, el mapa de completitud de las líneas y la comprobación de distancias. Todo esto lo hacen los scripts de la carpeta `linereach_lena/scripts`. Los scripts se apoyan en el **núcleo**, el módulo `linereach_core.py`: las reglas y los cálculos que no necesitan un mapa. Son los intervalos de distancia, la clase de tensión, la supresión de las celdas pequeñas de la tabla y el tiempo en un tramo de carretera.

De momento, el núcleo está entre los scripts de aprendizaje, y lo comprobábamos con un script de comprobación aparte, a simple vista: imprimíamos las respuestas y las comparábamos con lo que habíamos calculado a mano.

Hoy, el núcleo se muda a la carpeta de la herramienta y le salen **pruebas**: comprobaciones que el ordenador hace solo y que dicen solas si todo está bien.

Los archivos de la lección. Hay tres nombres nuevos:

| Archivo | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach/linereach_core.py` | **núcleo** | su nuevo sitio: la carpeta de la herramienta |
| `linereach_lena/scripts/linereach_core.py` | **puntero al núcleo** | nuevo: dos líneas que leen el núcleo de la carpeta de la herramienta |
| `linereach/tests/test_core.py` | **pruebas del núcleo** | nuevo: nueve comprobaciones de las funciones del núcleo |
| la ventana **Terminal** de VS Code | **terminal** | el terminal de VS Code, el mismo del trabajo con git: la ventana donde escribimos órdenes al ordenador |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. La versión 0.1 funciona: la hacen scripts que ejecutamos uno a uno en QGIS. La versión 0.2 convierte los scripts en una herramienta: un núcleo con pruebas, un solo algoritmo de Processing con los ajustes en archivos y un informe de cada ejecución, y funcionamiento en QGIS 3.44 y 4.x. Hoy damos el primer paso: el núcleo se muda a la carpeta de la herramienta y recibe pruebas.

Por qué empezar por el núcleo. En el pliego de condiciones, el código está dividido en dos capas. El **núcleo**: las reglas y los cálculos sin mapa, Python normal sin QGIS. La **capa de QGIS**: todo lo que lee capas, mide geometrías y escribe resultados. El núcleo es lo más fácil de comprobar: no le hacen falta ni el mapa ni QGIS, así que se puede comprobar cuantas veces se quiera por segundo. Si el núcleo se equivoca, se equivocarán todos los resultados de la herramienta; por eso lo comprobamos primero [3].

## Qué queremos saber

Cómo conseguir que el núcleo viva en un solo sitio, y que sus comprobaciones se lancen con una sola orden y digan solas si todo es correcto.

La idea de la lección:

```
linereach_lena/scripts/linereach_core.py   ->  moves to  linereach/linereach_core.py
        |
        |  the old place keeps a pointer: two lines that read the core from the tool folder
        v
the scripts in linereach_lena/scripts still say "import linereach_core" and still work
        |
linereach/tests/test_core.py: nine tests, each a case worked out by hand
        |
        |  VS Code, Terminal:  <Python of QGIS> -m unittest discover -s tests -v
        v
"Ran 9 tests ... OK"   or   "FAILED" with the test, the answer and what was expected
```

El esquema se lee de arriba abajo. El núcleo se muda de la carpeta de los scripts a la carpeta de la herramienta. En el sitio antiguo queda un puntero: dos líneas que leen el núcleo del sitio nuevo. Por eso, todos los scripts anteriores en los que está escrito `import linereach_core` funcionan como antes. Debajo está el archivo de pruebas, en la carpeta de la herramienta: nueve pruebas, cada una con un caso calculado a mano. Abajo está la ejecución: en el terminal de VS Code, una sola orden lanza todas las pruebas con el Python de QGIS. La respuesta es o bien «Ran 9 tests … OK», o bien «FAILED», con el nombre de la prueba, la respuesta obtenida y la esperada.

Paso a paso:

1. **El núcleo, en la carpeta de la herramienta.** La mudanza y el puntero.
2. **Qué es una prueba.** El módulo `unittest`, la clase de pruebas y las comprobaciones `assert…`.
3. **La ejecución en el terminal.** Una orden, todas las pruebas.
4. **Una prueba que no se supera.** Cómo es un error y cómo se lee.

La habilidad nueva de la lección es escribir y lanzar pruebas. El código pertenece al núcleo.

La comprobación de la lección: las nueve pruebas se superan, y los scripts anteriores siguen encontrando el núcleo.

## Datos de partida

No hay datos nuevos. Las pruebas solo leen el archivo de intervalos `config/distance_bands.csv` de la carpeta de la herramienta.

## Pieza 1. El núcleo, en la carpeta de la herramienta

**Lo mudamos.** El núcleo es código de la herramienta, no un script de aprendizaje. Su sitio es la carpeta de la herramienta `linereach`, junto a la descripción de la herramienta, los ajustes y las reglas de comprobación. Así, quien tome la herramienta recibirá el núcleo con ella.

1. Abrimos en el Finder (en el Explorador de archivos, en Windows) la carpeta `linereach_lena/scripts`.
2. Copiamos el archivo `linereach_core.py` (**Cmd+C** en macOS, **Ctrl+C** en Windows y Linux) y lo pegamos (**Cmd+V** o **Ctrl+V**) en la carpeta de la herramienta `linereach`, junto a `README.md`.
3. Abrimos la carpeta de la herramienta en VS Code: **File → Open Folder…** → `linereach`.

En VS Code, a la izquierda, se abrirá la lista de archivos de la carpeta, y en ella estará `linereach_core.py`. Lo abrimos y corregimos dos líneas de la descripción.

La primera, al principio del archivo, en la descripción del módulo. Después de la línea `Scripts use it with "import linereach_core as core".` añadimos la línea:

```python
It lives in the tool folder; the scripts folder holds only a pointer to it.
```

La segunda, en la descripción de la función `strip_width`, la anchura de la franja en la que según la normativa no se puede construir. En el cálculo de la herramienta esta función no interviene: comparamos intervalos de distancia, no la franja (supuesto A1 en `docs/ASSUMPTIONS.md`) [3]. Que se diga claramente en el propio código. Después de la línea `ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.` añadimos:

```python
For reference only: the calculation compares distance bands, not this strip (assumption A1).
```

Guardamos el archivo: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux.

**El puntero.** Ahora, en la carpeta de los scripts ha quedado la copia antigua del núcleo. Dos copias son un peligro: se corrige una, se olvida la otra, y los scripts calculan con las reglas antiguas. Por eso, la copia antigua la sustituimos por un **puntero**: un archivo con el mismo nombre que no calcula nada por sí mismo, sino que lee el núcleo de la carpeta de la herramienta.

Abrimos en VS Code el archivo `linereach_lena/scripts/linereach_core.py` (**File → Open File…**), seleccionamos todo el texto (**Cmd+A** en macOS, **Ctrl+A** en Windows y Linux) y lo sustituimos por estas cuatro líneas, dos de comentario y dos de código:

```python
# The core of LineReach lives in the tool folder: linereach/linereach_core.py.
# This file only reads that file and runs it here, so the scripts in this folder keep working.
from pathlib import Path
exec((Path(__file__).resolve().parents[2] / "linereach" / "linereach_core.py").read_text(encoding="utf-8"))
```

Repasamos la última línea de dentro hacia fuera:

- `__file__` es la ruta de este mismo archivo; Python la conoce en cada módulo.
- `.resolve()` es la ruta completa, desde la raíz del disco.
- `.parents[2]` es la carpeta dos niveles por encima de la carpeta del archivo. `parents[0]` es `scripts`; `parents[1]`, `linereach_lena`, y `parents[2]`, la carpeta común donde están tanto `linereach_lena` como `linereach`.
- `/ "linereach" / "linereach_core.py"` es la ruta del núcleo en la carpeta de la herramienta.
- `.read_text(encoding="utf-8")` es el texto del núcleo, en una sola cadena.
- `exec(…)` ejecuta ese texto aquí, como si estuviera escrito en este archivo.

Resulta que todas las clases y funciones del núcleo aparecen en el puntero. Un script que escribe `import linereach_core as core` encuentra el puntero y recibe el núcleo, el que está en la carpeta de la herramienta. El núcleo es uno, y se corrige en un solo sitio. Guardamos el archivo.

El script de comprobación del núcleo `check_core.py`, el que imprimía las respuestas del núcleo para compararlas a simple vista, lo dejamos en su sitio: también funciona a través del puntero.

**Lo comprobamos en QGIS.** Abrimos la consola de Python de QGIS. Añadimos la carpeta de los scripts a la lista donde Python busca los módulos, cargamos el núcleo y preguntamos dos cosas: de dónde se ha cargado el módulo y si calcula bien el intervalo. Si QGIS ya estaba abierto y el núcleo se había cargado en él, conviene reiniciarlo: Python recuerda el módulo cargado antes.

```python
sys.path.append(QgsProject.instance().homePath() + "/scripts")
```

```python
import linereach_core as core
```

```python
Path(core.__file__).parent.name == "scripts", core.band_for_distance(10.0, core.read_bands(Path(QgsProject.instance().homePath()).parent / "linereach" / "config" / "distance_bands.csv"))
```

```
(True, 2)
```

`core.__file__` es la ruta del archivo del que Python ha tomado el módulo; `Path(…).parent`, la carpeta de ese archivo, y `.name`, el nombre de la carpeta. Ese nombre es `scripts`: el módulo se ha cargado desde la carpeta de los scripts, es el puntero. Y la función `band_for_distance` ha llegado del núcleo de la carpeta de la herramienta: un edificio a 10 m justos ha caído en el segundo intervalo, como debe, ya que el límite inferior pertenece al intervalo [4].

**En pocas palabras:** el núcleo vive en la carpeta de la herramienta; en la carpeta de los scripts hay un puntero que lo lee.

## Pieza 2. Qué es una prueba

Hasta ahora, el núcleo lo comprobábamos con un script que imprimía las respuestas, y nosotros las comparábamos a simple vista con lo que habíamos calculado a mano. Eso funciona mientras hay pocas funciones y recordamos qué esperar. Una **prueba** hace lo mismo, pero compara sola: en ella está escrita la llamada a la función y la respuesta calculada de antemano a mano. El ordenador lanza todas las pruebas y dice brevemente si se han superado todas o cuál no.

En Python, para eso está el módulo estándar `unittest` [1]. Viene con el propio Python, no hay que instalar nada, y el Python de dentro de QGIS también lo tiene. Las pruebas se escriben así:

- **la clase de pruebas**: `class TestDistanceBands(unittest.TestCase):`. Una clase es un grupo de funciones con un mismo nombre. La palabra entre paréntesis, `unittest.TestCase`, dice que es un grupo de pruebas. El nombre de la clase empieza por `Test`;
- **la prueba**: una función dentro de la clase, cuyo nombre empieza por `test_`. Dentro hay una llamada a una función del núcleo y la comprobación de la respuesta. Su primer parámetro es `self`: así se escriben las funciones dentro de una clase; a través de `self` llamamos a las comprobaciones;
- **las comprobaciones**:

| Comprobación | Qué comprueba |
|---|---|
| `self.assertEqual(a, b)` | `a` es igual a `b` |
| `self.assertIsNone(a)` | `a` es `None` |
| `self.assertAlmostEqual(a, b)` | `a` y `b` son iguales con una precisión de siete decimales; para números decimales |
| `with self.assertRaises(ValueError):` | el código del bloque de debajo de `with` se detiene con el error `ValueError` |

¿Por qué los números decimales tienen su propia comprobación? Preguntamos a la consola de Python de QGIS cuántos minutos son 2,4 km a 80 km/h:

```python
2.4 / 80 * 60
```

```
1.7999999999999998
```

No es exactamente `1.8`. Los números decimales se guardan en binario con un error minúsculo, y `assertEqual` no lo perdona.

Creamos en la carpeta de la herramienta la carpeta `tests`: en VS Code, a la izquierda, clic derecho en el espacio vacío bajo la lista de archivos → **New Folder…** → `tests`. En ella, el archivo `test_core.py`: clic derecho en la carpeta `tests` → **New File…** → `test_core.py`. Escribimos:

```python
# Tests of the LineReach core: each test gives a function a case worked out by hand
# and checks the answer. The core needs no QGIS, so the tests need no QGIS either.
# Run from the tool folder:  <Python of QGIS> -m unittest discover -s tests -v

import sys
import unittest
from pathlib import Path

tool_folder = Path(__file__).resolve().parents[1]      # tests/ -> the tool folder
sys.path.insert(0, str(tool_folder))

import linereach_core as core

bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")


class TestDistanceBands(unittest.TestCase):

    def test_bands_file(self):
        self.assertEqual(len(bands), 5)
        self.assertEqual(bands[0].from_m, 0)
        self.assertIsNone(bands[-1].to_m)

    def test_band_boundaries(self):
        distances = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
        expected = [1, 2, 2, 3, 4, 5, 5]         # a band includes its lower boundary only
        self.assertEqual([core.band_for_distance(d, bands) for d in distances], expected)

    def test_negative_distance_has_no_band(self):
        self.assertIsNone(core.band_for_distance(-1.0, bands))

    def test_count_by_band(self):
        self.assertEqual(core.count_by_band([1, 1, 2, None]), {1: 2, 2: 1, None: 1})


class TestVoltage(unittest.TestCase):

    def test_two_circuits_take_the_highest(self):
        self.assertEqual(core.parse_voltage("30000;12000"), 30.0)

    def test_tag_that_is_not_a_number(self):
        with self.assertRaises(ValueError):
            core.parse_voltage("30 kV")

    def test_voltage_classes(self):
        voltages = [30, 132, 220, 400, 300]
        expected = ["01", "02", "03", "04", None]
        self.assertEqual([core.voltage_class(v) for v in voltages], expected)


class TestTableAndTime(unittest.TestCase):

    def test_one_small_cell_in_a_two_by_two_table(self):
        cells = {("A", "x"): [3, 5], ("A", "y"): [10, 20], ("B", "x"): [8, 16], ("B", "y"): [12, 30]}
        hidden = core.cells_to_hide(cells, ["A", "B"], ["x", "y"])
        self.assertEqual(sorted(hidden), [("A", "x"), ("A", "y"), ("B", "x"), ("B", "y")])

    def test_segment_minutes(self):
        self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.8)
        self.assertIsNone(core.segment_minutes(2.4, None))


if __name__ == "__main__":
    unittest.main()
```

Guardamos el archivo. Vemos de dónde sale cada respuesta esperada. Una prueba es buena solo si la respuesta que contiene está calculada sin la función: a mano, según la regla.

**El comienzo del archivo.** Las pruebas están en la carpeta `tests`, y el núcleo, un nivel más arriba, en la carpeta de la herramienta. `Path(__file__).resolve().parents[1]` es la carpeta de la herramienta. `sys.path.insert(0, …)` la pone la primera en la lista donde Python busca los módulos, así que `import linereach_core` encuentra el núcleo. El archivo de intervalos se lee una sola vez y les hace falta a varias pruebas.

**`test_bands_file`.** En el archivo de intervalos hay cinco filas. El primer intervalo empieza en 0 m. El último no tiene límite superior.

**`test_band_boundaries`.** Las distancias están elegidas justo en los límites o pegadas a ellos: 10,0, justo en el límite entre el primero y el segundo; 24,9, un poco menos de 25; 25,0, justo en él; 99,99, un poco menos de 100; 100,0, justo en él. Según la regla, el límite inferior pertenece al intervalo, y el superior, no: 10,0 → 2, 25,0 → 3, 100,0 → 5. Los errores suelen vivir precisamente en los límites.

**`test_negative_distance_has_no_band`.** No existen distancias negativas; la función responde `None`, en lugar de inventarse un intervalo.

**`test_count_by_band`.** Dos edificios en el primer intervalo, uno en el segundo y uno sin intervalo: `{1: 2, 2: 1, None: 1}`.

**`test_two_circuits_take_the_highest`.** La etiqueta de OpenStreetMap `"30000;12000"` son dos circuitos en una misma línea, de 30 y 12 kV. Según la regla, tomamos el mayor: 30 kV.

**`test_tag_that_is_not_a_number`.** La etiqueta `"30 kV"` no es un número de voltios. La función tiene que detenerse con un error comprensible, en lugar de devolver algo raro.

**`test_voltage_classes`.** Las clases de la BTN: por debajo de 100 kV, `"01"`; de 100 a 150, `"02"`; 220, `"03"`; 400, `"04"`. Y 300 kV no encaja en ninguna clase: `None`.

**`test_one_small_cell_in_a_two_by_two_table`.** Una tabla de 2 × 2: las filas A y B, las columnas x e y, y en cada celda el número de edificios y de viviendas. En la celda A–x hay tres edificios, menos de cinco: la suprimimos. Ahora, en la fila A hay una celda suprimida, y su cifra se puede encontrar restando del total de la fila. Por eso suprimimos otra celda de la fila A, la de menos edificios: A–y. En la columna x hay ahora una celda suprimida, A–x: suprimimos B–x. En la columna y hay una suprimida, A–y: suprimimos B–y. Las cuatro quedan suprimidas. Así pasa: en una tabla pequeña, una celda pequeña arrastra a todas. `sorted` hace falta porque la función puede devolver las celdas en otro orden, y solo importa su conjunto.

**`test_segment_minutes`.** 2,4 km a 80 km/h: 2,4 / 80 × 60 = 1,8 minutos. Sin velocidad, `None`.

**Las dos últimas líneas.** `if __name__ == "__main__":` es «si este archivo se ha lanzado por sí solo, y no se ha cargado desde otro». Entonces, `unittest.main()` lanza las pruebas. Nosotros las lanzaremos de otra forma, con una orden para toda la carpeta, pero estas líneas permiten lanzar también un solo archivo.

**En pocas palabras:** una prueba es una llamada a una función y una respuesta calculada a mano; `unittest.TestCase` reúne las pruebas en una clase, y `self.assert…` compara.

## Pieza 3. La ejecución en el terminal

Las pruebas se lanzan en el terminal, la misma ventana de VS Code para órdenes en forma de texto en la que trabajamos con git. Lo abrimos: **View → Terminal**. Ya está situado en la carpeta abierta en VS Code, la carpeta de la herramienta `linereach`.

Las pruebas las lanzamos con el Python que va dentro de QGIS: así, la versión de Python es la misma que la de la herramienta en QGIS. En macOS está dentro del programa QGIS. En nuestro caso es `/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python`; si su QGIS se llama de otra forma, la ruta será otra. Primero le preguntamos su versión:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" --version
```

```
Python 3.12.11
```

La ruta va entre comillas: así el terminal no se lía si en la ruta hay espacios. Ahora, las pruebas:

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
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.001s

OK
```

```{figure} ../images/ch07-01-tests-ok.png
:alt: El panel de la parte inferior de la ventana de VS Code con la pestaña Terminal abierta (junto a las pestañas Problems, Output, Debug Console, Ports): la orden con la versión de Python y la respuesta `Python 3.12.11`, la orden que lanza las pruebas, nueve líneas con `ok` y el resultado `Ran 9 tests in 0.001s` y `OK`
:width: 80%

El panel de la parte inferior de la ventana de VS Code con la pestaña Terminal abierta (junto a las pestañas Problems, Output, Debug Console, Ports): la orden con la versión de Python y la respuesta `Python 3.12.11`, la orden que lanza las pruebas, nueve líneas con `ok` y el resultado `Ran 9 tests in 0.001s` y `OK`.
```

Las partes de la orden:

| Parte | Qué significa |
|---|---|
| `-m unittest` | lanzar el módulo `unittest` como un programa |
| `discover` | encontrar las pruebas por sí solo: todos los archivos `test*.py`, y en ellos todas las funciones `test_…` |
| `-s tests` | buscar en la carpeta `tests` |
| `-v` | con detalle: una línea por cada prueba |

Nueve pruebas, todas con `ok`, y al final, `OK`. El tiempo puede ser distinto en su caso: milésimas de segundo. En Windows y Linux, las pruebas se lanzan con el Python con el que está instalado QGIS; en nuestro ordenador no lo hemos comprobado.

**En pocas palabras:** una sola orden en el terminal lanza todas las pruebas; `OK`, todas superadas.

## Pieza 4. Una prueba que no se supera

Vemos cómo es un fallo, a propósito. Supongamos que alguien ha decidido que un edificio justo en el límite de 10 m pertenece al primer intervalo. Cambiamos en `test_band_boundaries` la respuesta esperada: la segunda cifra de `expected`, de `2` a `1`:

```python
        expected = [1, 1, 2, 3, 4, 5, 5]         # a band includes its lower boundary only
```

Guardamos y lanzamos la misma orden:

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... FAIL
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

======================================================================
FAIL: test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/<name>/linereach/tests/test_core.py", line 27, in test_band_boundaries
    self.assertEqual([core.band_for_distance(d, bands) for d in distances], expected)
AssertionError: Lists differ: [1, 2, 2, 3, 4, 5, 5] != [1, 1, 2, 3, 4, 5, 5]

First differing element 1:
2
1

- [1, 2, 2, 3, 4, 5, 5]
?        ---

+ [1, 1, 2, 3, 4, 5, 5]
?     +++


----------------------------------------------------------------------
Ran 9 tests in 0.001s

FAILED (failures=1)
```

Lo leemos de arriba abajo:

1. La prueba `test_band_boundaries` da `FAIL`; las otras ocho se han superado.
2. `File "…/tests/test_core.py", line 27`: dónde exactamente, el archivo y la línea.
3. `AssertionError: Lists differ`: las listas son distintas; a la izquierda, lo que ha respondido la función, `[1, 2, 2, …]`, y a la derecha, lo que esperábamos, `[1, 1, 2, …]`.
4. `First differing element 1`: la primera diferencia está en el elemento número 1 (contando desde cero), es decir, en el segundo: la función ha respondido `2`, y esperábamos `1`.
5. Abajo, `FAILED (failures=1)`: una prueba no se ha superado.

Aquí se ha equivocado la prueba, no el núcleo: la regla de los intervalos está escrita en el archivo de intervalos y en el pliego, y el límite inferior pertenece al intervalo. Volvemos a poner el `2`, guardamos y lanzamos otra vez: de nuevo `OK`.

También pasa al revés: alguien corrige el núcleo, y una prueba que antes se superaba empieza a fallar. Entonces, la prueba ha atrapado el error antes de que llegara a los resultados. Para eso se escriben las pruebas.

**En pocas palabras:** `FAIL` muestra la prueba, la línea, la respuesta obtenida y la esperada; se averigua quién tiene razón, y lo decide la regla.

## Comprobamos el resultado por una segunda vía

Las pruebas se han superado: es la primera comprobación. La segunda son los scripts anteriores: en QGIS cargamos el núcleo a través del puntero y obtuvimos `(True, 2)`. El puntero funciona, y el intervalo se sigue calculando según la regla.

Completamos la descripción de la herramienta. En `README.md`, al final de la tabla de archivos, después de la fila `CHANGELOG.md`, añadimos dos filas:

```
| `linereach_core.py` | the core: rules and calculations that need no map |
| `tests/test_core.py` | tests of the core: `python -m unittest discover -s tests -v` |
```

Guardamos y anotamos lo hecho en el historial: el ciclo de trabajo de git, en el mismo terminal. Primero, `git status` y `git diff`; después:

```
git add linereach_core.py tests/test_core.py README.md
git commit -m "Core in the tool folder with its first tests"
git push
```

Al historial van tres archivos de la carpeta de la herramienta. El puntero está en la carpeta de trabajo `linereach_lena`, y esta no forma parte del repositorio.

## Dato curioso

Las pruebas que comprueban por separado trozos pequeños de código se llaman **pruebas unitarias** (unit tests). El módulo `unittest` llegó a Python en la versión 2.1, en abril de 2001, con el nombre de PyUnit; lo escribió Steve Purcell [2]. Está hecho a imagen de JUnit, una biblioteca de pruebas para el lenguaje Java, y JUnit, a su vez, repite la biblioteca de pruebas que Kent Beck escribió para el lenguaje Smalltalk [2]. De ahí el aspecto de nuestras pruebas: las clases de pruebas y las comprobaciones `assert…` siguen el modelo de JUnit [1].

## Secretos del programador

**La respuesta de una prueba, calculada a mano.** Si la respuesta esperada se obtiene con la misma función, la prueba solo comprobará que la función coincide consigo misma. La respuesta tiene que salir de la regla: del archivo de ajustes, del pliego, de un cálculo en papel.

**Los límites, el sitio principal de las pruebas.** 10,0 y 25,0 metros atrapan el error de poner «menor que» en lugar de «menor o igual que». En el centro de un intervalo, ese error no se ve.

**Una sola fuente de verdad.** Dos copias del núcleo algún día divergirán. El puntero deja una sola copia, y los scripts antiguos siguen funcionando.

**Una prueba que no puede fallar no comprueba nada.** Por eso rompimos a propósito lo esperado y vimos que la prueba de verdad falla.

## Términos nuevos

| Término | Qué significa |
|---|---|
| prueba | una llamada a una función y una respuesta calculada de antemano; el ordenador compara solo |
| módulo `unittest` | el módulo estándar de Python para las pruebas |
| clase de pruebas, `unittest.TestCase` | un grupo de pruebas con un mismo nombre; las pruebas son funciones `test_…` |
| `self.assertEqual`, `assertIsNone`, `assertAlmostEqual`, `assertRaises` | las comprobaciones: igual, es `None`, casi igual, se ha detenido con un error |
| `python -m unittest discover -s tests -v` | encontrar y lanzar todas las pruebas de la carpeta `tests`, con detalle |
| puntero al núcleo | un archivo de la carpeta de los scripts que lee el núcleo de la carpeta de la herramienta |
| `exec(texto)` | ejecutar un texto como código de Python |

## Si algo falla

**`ModuleNotFoundError: No module named 'linereach_core'`** en el terminal: las pruebas no han encontrado el núcleo: el archivo `linereach_core.py` no se ha copiado a la carpeta de la herramienta `linereach`, o tiene otro nombre. La carpeta de la herramienta la pone en la lista de búsqueda el propio archivo de pruebas, así que el problema está en el archivo del núcleo: tiene que estar junto a `README.md`.

**`ImportError: Start directory is not importable: 'tests'`** en el terminal: la orden no se ha lanzado desde la carpeta de la herramienta, y al lado no hay ninguna carpeta `tests`. En VS Code tiene que estar abierta la carpeta `linereach`; dónde está el terminal se puede comprobar con la orden `pwd`.

**`FileNotFoundError: … linereach/linereach_core.py`** en QGIS: el puntero no ha encontrado el núcleo: el archivo no se ha copiado a la carpeta de la herramienta, o la carpeta de la herramienta no está junto a `linereach_lena`.

**`zsh: no such file or directory: /Applications/QGIS…`**: QGIS tiene otro nombre de programa en este ordenador. Miramos en el Finder el nombre en la carpeta **Applications** y corregimos la ruta.

**`Ran 0 tests`**: no se han encontrado pruebas: el archivo no se llama `test….py`, las funciones no empiezan por `test_` o el archivo no está en la carpeta `tests`.

## Sus datos

**Sus ajustes, sus pruebas.** Si tiene otros intervalos en `distance_bands.csv`, la prueba `test_band_boundaries` fallará: en ella están los límites de 10, 25 y 100 m. Es lo correcto: la prueba dice que la regla ha cambiado. Corrija en la prueba las distancias junto a sus límites y los intervalos esperados.

**Sus casos.** ¿Ha encontrado en los datos una etiqueta de tensión poco habitual, por ejemplo `"20000;20000"` o `"110000"`? Añada su comprobación a la prueba `test_two_circuits_take_the_highest`, donde se comprueba `parse_voltage`, la función que lee la etiqueta, o escriba una prueba nueva con la respuesta calculada a mano.

## Tres preguntas para pensar

1. ¿Por qué la respuesta esperada de una prueba no se puede obtener con la misma función que se comprueba?

:::{dropdown} Respuesta
Entonces, la prueba compararía la función consigo misma y se superaría siempre, aunque la función se equivoque. La respuesta esperada tiene que salir de la regla: de los ajustes, del pliego, de un cálculo a mano.
:::

2. ¿Para qué hace falta un puntero en la carpeta de los scripts, si el núcleo ya está en la carpeta de la herramienta?

:::{dropdown} Respuesta
Los scripts anteriores escriben `import linereach_core` y buscan el módulo en su carpeta. Un puntero con el mismo nombre lee el núcleo de la carpeta de la herramienta. Así, los scripts funcionan, y el núcleo sigue siendo un solo ejemplar.
:::

3. ¿Por qué para 1,8 minutos usamos `assertAlmostEqual`, y no `assertEqual`?

:::{dropdown} Respuesta
Los números decimales se guardan en el ordenador con un error minúsculo: 2,4 / 80 × 60 en Python da 1,7999999999999998. `assertAlmostEqual` compara con una precisión de siete decimales y perdona ese error.
:::

## Tres ejercicios

1. ¿Qué respuesta dará `band_for_distance` para 50,0 m? Primero según la regla, después con una orden: añada la distancia a la prueba `test_band_boundaries`.

:::{dropdown} Respuesta
Según la regla, el límite inferior pertenece al intervalo: 50,0 m es el comienzo del cuarto intervalo, y la respuesta es 4. Añadimos a las listas `distances` y `expected` la pareja `50.0` y `4`. Las dos líneas de la prueba quedan así:

```python
        distances = [4.2, 10.0, 24.9, 25.0, 50.0, 99.99, 100.0, 250.0]
        expected = [1, 2, 2, 3, 4, 4, 5, 5]      # a band includes its lower boundary only
```

Guardamos el archivo y lanzamos las pruebas con la misma orden. La respuesta termina así:

```
Ran 9 tests in 0.001s

OK
```

Siguen siendo nueve pruebas, y todas se superan: la función ha respondido 4.
:::

2. ¿En qué sitio del núcleo está escrito que el límite inferior pertenece al intervalo, y el superior, no?

:::{dropdown} Respuesta
En el método `contains` de la clase `DistanceBand`: `self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)`. A la izquierda, `<=`; a la derecha, `<`. Lo comprobamos en la consola de QGIS con el segundo intervalo, de 10 a 25 m:

```python
band = core.DistanceBand(2, 10.0, 25.0, "very close")
```

```python
band.contains(10.0), band.contains(25.0)
```

```
(True, False)
```

10 m pertenece al intervalo; 25 m, ya no.
:::

3. ¿Qué clase de tensión tiene la etiqueta `"132000"`? Calcúlelo usted, y después compruébelo en la consola de QGIS o en una prueba.

:::{dropdown} Respuesta
132 kV está entre 100 y 150 kV: la clase `"02"`. En la consola de QGIS, donde el núcleo ya está cargado con el nombre `core`:

```python
core.voltage_class(core.parse_voltage("132000"))
```

```
'02'
```

La función `parse_voltage` ha leído la etiqueta y ha dado 132 kV, y `voltage_class` ha encontrado la clase. En la prueba `test_voltage_classes` es el segundo caso: 132 → `"02"`.
:::

## Notas y fuentes

1. Python 3.12, módulo `unittest`: las clases de pruebas, las comprobaciones `assert…` y la ejecución `python -m unittest discover`; el modelo del módulo fue JUnit. <https://docs.python.org/3.12/library/unittest.html>
2. What's New in Python 2.1 (A. M. Kuchling): PyUnit se añadió a la biblioteca estándar, su autor es Steve Purcell; está hecho a imagen de JUnit, y este, de la biblioteca de pruebas de Kent Beck para Smalltalk; Python 2.1 salió el 17 de abril de 2001. <https://docs.python.org/3/whatsnew/2.1.html>
3. LineReach, pliego de condiciones `docs/SPEC.md`, apartado 8: dos capas de código, el núcleo sin QGIS; supuestos `docs/ASSUMPTIONS.md`, A1. <https://github.com/ElviraGD-lab/linereach>
4. Las respuestas las obtuvimos el 23.12.2026: las pruebas, con Python 3.12.11 de QGIS 4.4.0 (macOS) en el terminal de VS Code; la comprobación del puntero, en la consola de QGIS 4.4.0. Las respuestas de los tres ejercicios y de la celda `2.4 / 80 * 60` las obtuvimos el 27.12.2026 con las mismas funciones del núcleo y las mismas pruebas; no dependen de la versión de Python.
