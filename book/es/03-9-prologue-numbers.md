---
title: "Las cifras del prólogo, con nuestro propio código"
---

## Dónde lo dejamos

Tenemos dos carpetas, una al lado de la otra:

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
    ├── data/                       <- empty for now
    ├── output/
    └── scripts/
        ├── 02_02_project.py
        ├── linereach_core.py
        └── check_core.py
```

Hoy nos hacen falta estos archivos. Los dos últimos todavía no existen: los crearemos en esta lección.

| Archivo o carpeta | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena` | **carpeta de trabajo** | el proyecto de QGIS, los datos y las pruebas para Lena |
| `linereach_lena.qgz` | **proyecto de QGIS** | el archivo del proyecto en la carpeta de trabajo |
| `scripts/linereach_core.py` | **núcleo** | módulo con la configuración y las funciones de LineReach; entre las funciones está `to_number`, que lee un número de una celda o se detiene indicando el lugar |
| `data/sepa_112_trees_powerlines_2012_2026.csv` | **tabla del 112** | archivo nuevo: las llamadas atendidas por el servicio 112 Asturias |
| `scripts/03_09_prologue_numbers.py` | **script del prólogo** | archivo nuevo: el script de un solo uso de esta lección |

## Qué queremos saber

El prólogo del libro empieza con una cifra: la tabla del servicio 112 Asturias, entre el 15 de junio de 2012 y el 19 de noviembre de 2026, tiene 35 461 registros de incidencias en las que había árboles y líneas de por medio, en los 78 municipios de la región. Esa cifra la tomamos de la respuesta del servicio. Hoy la volvemos a contar nosotros, a partir de su propia tabla, y de paso averiguamos cuántos registros de ese tipo hay en nuestro municipio, Lena.

¿Para qué contar lo que el servicio ya ha contado? Es la comprobación de siempre: una cifra sobre la que se apoya el libro tiene que cuadrar por una segunda vía. Además, la tabla del 112 es el primer archivo grande de verdad del libro: 32 847 filas, no seis como en el archivo de intervalos. Con él se ve lo que pasa con unos datos que no ha preparado uno mismo.

El código de la lección no forma parte de la herramienta: LineReach no lee la tabla del 112. Por eso es un script de un solo uso y, según la regla de la carpeta de trabajo, su nombre empieza por el número de la lección: `03_09_prologue_numbers.py`. Importa el núcleo igual que el script de comprobación, para tomar de él `to_number`.

La comprobación de la lección: el script del prólogo imprime 35 461 registros de incidencias en 78 municipios, del 2012-06-15 al 2026-11-19. Las sumas por tipos y por municipios cuadran con el total.

## Preparación: tomamos la tabla del 112

La tabla la envió el servicio 112 Asturias (SEPA) en respuesta a una solicitud de acceso a la información. El servicio autorizó su reutilización con dos condiciones: que cualquier trabajo hecho con estos datos lleve la atribución «Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.» y que no se desvirtúe el sentido de los datos [1]. Una copia sin modificar del archivo la hemos puesto en el repositorio de este libro, en la carpeta `data`, junto con una descripción de cómo leerla [1]. Así el libro no depende de ningún otro sitio web: todo lo que necesitan sus lecciones está en su propio repositorio.

1. Abrimos en el navegador la página del archivo: <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/sepa_112_trees_powerlines_2012_2026.csv>
2. A la derecha, encima de la tabla, pulsamos el botón **Download raw file** (el icono con la flecha hacia abajo). Si no se ve el botón, abrimos la dirección directa <https://raw.githubusercontent.com/ElviraGD-lab/field-to-code-pyqgis/main/data/sepa_112_trees_powerlines_2012_2026.csv> y guardamos la página: **File → Save As…**, formato «Page Source» o «Raw». La extensión del nombre tiene que seguir siendo `.csv`.
3. Pasamos el archivo descargado de la carpeta de descargas a la carpeta `data` de la carpeta de trabajo. El nombre no se cambia: `sepa_112_trees_powerlines_2012_2026.csv`.

A este archivo lo llamamos **tabla del 112** hasta el final del libro. Está en `data` porque son datos descargados: solo los leemos y nunca los modificamos. A la carpeta de la herramienta no va: los datos recibidos no se ponen ahí nunca.

Abrimos la tabla del 112 en VS Code y miramos las primeras líneas:

```
Fecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias
15/06/2012;Villayón;ONETA;Caída de árbol;1
15/06/2012;Villayón;ONETA;Árbol o rama sobre vía o vehículo;1
02/07/2012;Lena;;Caída de árbol;1
```

Cinco columnas: la fecha, el municipio (`Concejo`), la localidad (`Localidad`, a veces vacía), el tipo de incidencia y el número de incidencias. Ya aquí se ven tres diferencias con el archivo de intervalos: las columnas están separadas por **punto y coma**, las fechas están escritas como **día/mes/año**, y en una fila puede haber **más de una** incidencia.

Antes de contar, digamos con franqueza qué son estas cifras. Son llamadas que atendió el servicio, no daños comprobados. Una misma incidencia puede figurar en la tabla con varios tipos, por ejemplo como árbol sobre la carretera y como árbol sobre los cables. Por eso las incidencias distintas son entre 25 908 y 35 461, y con la tabla no se puede afinar más [1]. El tipo «Falta de suministro eléctrico» recoge solo las llamadas al 112, no todos los cortes de luz.

## La idea de la lección: la aceptación de una libreta ajena

El archivo de intervalos lo escribimos nosotros y conocíamos cada una de sus comas. La tabla del 112 la llevaba otro servicio, con sus propias costumbres. Es como una libreta de campo de otra brigada: primero averiguamos cómo está anotada, y solo después calculamos.

```text
 sepa_112_...csv               how is it written?            count
 (someone else's book)   -->   - which separator?      -->   - total
                               - anything before the         - by municipality
                                 first column name?          - only Lena
                               - how are dates written?      - first and last date
```

| Pregunta a la libreta ajena | Qué encontramos en la tabla del 112 | Qué hacemos en Python |
|---|---|---|
| ¿qué separa las columnas? | `;`, no `,` | `csv.DictReader(f, delimiter=";")` |
| ¿hay algo invisible al principio? | la marca BOM delante de la primera palabra | `encoding="utf-8-sig"` |
| ¿los valores son números? | texto, como siempre en un CSV | `core.to_number`, y después `int` |
| ¿cómo están escritas las fechas? | día/mes/año | las reordenamos en año-mes-día |

Las piezas las tecleamos en la consola. Abrimos el proyecto de QGIS `linereach_lena.qgz` y después **Plugins → Python Console**.

## Pieza 1. La dirección de la tabla y el separador

La dirección de la tabla del 112 la montamos a partir del proyecto de QGIS: está en la carpeta de trabajo, en `data`.

```python
project_folder = Path(QgsProject.instance().homePath())
```

```python
calls_file = project_folder / 'data' / 'sepa_112_trees_powerlines_2012_2026.csv'
```

```python
calls_file.exists()
```

```
True
```

Si sale `False`, es que en esa dirección no hay ningún archivo. Comprobamos en el Finder en macOS, en el Explorador de archivos en Windows o en el gestor de archivos en Linux que está en `linereach_lena/data` y que se llama exactamente así, sin `.txt` al final.

Leemos el encabezado igual que leíamos el archivo de intervalos. Primero importamos el módulo `csv`, con una orden aparte:

```python
import csv
```

El bloque `with` son dos líneas: después de la primera, la de los dos puntos, la consola mostrará `...`; la segunda la tecleamos con una sangría de cuatro espacios y después pulsamos **Enter** otra vez, en una línea vacía.

```python
with open(calls_file, encoding='utf-8', newline='') as f:
    names = csv.DictReader(f).fieldnames

```

`fieldnames` son los nombres de las columnas que `DictReader` ha tomado de la primera línea.

```python
names
```

```
['\ufeffFecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias']
```

```python
len(names)
```

```
1
```

Una columna en lugar de cinco. `DictReader` corta la línea por la coma de forma predeterminada, y aquí no hay comas, así que toda la línea se ha convertido en un único nombre larguísimo. Así guarda los CSV Excel configurado en español: en España la coma es el separador decimal, y el separador de columnas pasa a ser el punto y coma. El separador se indica con el argumento con nombre `delimiter` [2]:

```python
with open(calls_file, encoding='utf-8', newline='') as f:
    names = csv.DictReader(f, delimiter=';').fieldnames

```

```python
names
```

```
['\ufeffFecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias']
```

Cinco columnas. Pero la primera lleva delante algo que sobra: `\ufeff`.

## Pieza 2. Un carácter invisible al principio del archivo

Miramos con atención el primer nombre:

```python
names[0]
```

```
'\ufeffFecha'
```

```python
len(names[0])
```

```
6
```

```python
names[0] == 'Fecha'
```

```
False
```

La palabra `Fecha` tiene cinco letras, y Python ha contado seis. La sexta es un carácter invisible al principio del archivo, el BOM (byte order mark, «marca de orden de bytes»). Lo ponen algunos programas, por ejemplo Excel y el Bloc de notas de Windows, cuando guardan un archivo en UTF-8: así señalan que el archivo está en esa codificación. VS Code no lo muestra, y Python, al leer en `utf-8`, lo entrega honradamente como un carácter más. Como es invisible, en la salida Python escribe en su lugar su código: `\ufeff`.

El peligro es este: la columna no se llama `'Fecha'`, sino `'\ufeffFecha'`. La línea `row['Fecha']` se detendrá con un `KeyError`, aunque a la vista leamos exactamente «Fecha». Para estos archivos Python tiene la codificación `utf-8-sig`: es el mismo UTF-8, solo que quita la marca del principio [3]. Leemos la tabla entera, ahora como es debido:

```python
with open(calls_file, encoding='utf-8-sig', newline='') as f:
    reader = csv.DictReader(f, delimiter=';')
    rows = list(reader)

```

```python
reader.fieldnames
```

```
['Fecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias']
```

```python
len(rows)
```

```
32847
```

32 847 filas, como dice la descripción del archivo [1]. Miramos la primera fila y la tercera, la de Lena:

```python
rows[0]
```

```
{'Fecha': '15/06/2012', 'Concejo': 'Villayón', 'Localidad': 'ONETA', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
```

```python
rows[2]
```

```
{'Fecha': '02/07/2012', 'Concejo': 'Lena', 'Localidad': '', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
```

Los nombres de las columnas están en español, con tildes. Hay que teclearlos con exactitud, letra por letra:

```python
rows[0]['Numero de incidencias']
```

```
KeyError: 'Numero de incidencias'
```

Aquí falta la tilde de `Número`. Una clave con tilde y otra sin ella son claves distintas. Este error es a propósito: en la consola se puede seguir tecleando después de él.

## Pieza 3. La suma de una columna y la selección de filas

Los números de la tabla son texto, como en cualquier CSV. Primero miramos cuántas incidencias puede haber en una fila:

```python
max([int(row['Número de incidencias']) for row in rows])
```

```
19
```

En una fila hay hasta 19 registros de incidencias: una fila es un día, un lugar y un tipo, no un registro. Por eso el número de filas y el número de registros son cosas distintas. El total es la suma de la columna:

```python
sum([int(row['Número de incidencias']) for row in rows])
```

```
35461
```

Es la cifra del prólogo.

Ahora seleccionamos las filas de Lena. Es una lista por comprensión con condición: a la lista nueva solo van las filas cuyo municipio es igual a `'Lena'`.

```python
lena_rows = [row for row in rows if row['Concejo'] == 'Lena']
```

```python
len(lena_rows)
```

```
584
```

```python
sum([int(row['Número de incidencias']) for row in lena_rows])
```

```
617
```

En Lena hay 617 registros de incidencias en 584 filas. La comparación de textos es estricta:

```python
'Lena' == 'lena'
```

```
False
```

Una selección por `'lena'` en minúscula dará en silencio una lista vacía, sin ningún error. Por eso escribimos el nombre tal como está en la tabla, y el resultado de una selección siempre lo comprobamos con el número de filas.

¿Cuántos municipios hay en total? Es un diccionario contador: frente a cada municipio vamos acumulando sus incidencias, y el número de claves es el número de municipios. Primero creamos un diccionario vacío y después, con una orden aparte, tecleamos el bucle. Un bucle en la consola es un bloque: la segunda línea con sangría y, después de ella, pulsamos **Enter** otra vez, en una línea vacía.

```python
counts = {}
```

```python
for row in rows:
    counts[row['Concejo']] = counts.get(row['Concejo'], 0) + int(row['Número de incidencias'])

```

```python
len(counts)
```

```
78
```

```python
counts['Lena'], counts['Gijón']
```

```
(617, 2593)
```

78 municipios, como en el prólogo.

## Pieza 4. Las fechas como texto

Queda comprobar el periodo: desde qué fecha y hasta cuál. Las fechas de la tabla son texto con la forma día/mes/año. Intentamos encontrar la más temprana y la más tardía de tres fechas con `min` y `max`:

```python
min(['15/06/2012', '01/01/2026', '31/12/2012'])
```

```
'01/01/2026'
```

```python
max(['15/06/2012', '01/01/2026', '31/12/2012'])
```

```
'31/12/2012'
```

Las dos respuestas están mal: la fecha más temprana es 15/06/2012, y la más tardía, 01/01/2026. Python compara los textos carácter por carácter de izquierda a derecha, como las palabras en un diccionario [4]. El primer carácter de `'01/01/2026'` es un cero, el de `'15/06/2012'` es un uno, el cero es menor, y ahí se acaba la comparación:

```python
'01/01/2026' < '15/06/2012'
```

```
True
```

Resulta que, con la forma día/mes/año, el texto se compara por el día, y el año, que va al final del todo, casi no decide nada. En cambio, si reordenamos las partes como año-mes-día, primero se compara el año, después el mes y después el día. Ese es justamente el orden correcto de las fechas, así que en esa forma las fechas se pueden comparar como textos [5]. Eso sí, el mes y el día tienen que ir escritos con dos cifras, `06` y no `6`. En la tabla del 112 es así.

Cortamos la fecha por `/` y repartimos los tres trozos entre tres nombres a la vez. Es el mismo desempaquetado que en el bucle `for band, count in ...`, solo que en una asignación simple [6]:

```python
day, month, year = '15/06/2012'.split('/')
```

```python
day, month, year
```

```
('15', '06', '2012')
```

```python
f'{year}-{month}-{day}'
```

```
'2012-06-15'
```

```python
min(['2012-06-15', '2026-01-01', '2012-12-31'])
```

```
'2012-06-15'
```

Ahora sí. Si no hay tantos trozos como nombres, Python no adivina, sino que se detiene:

```python
day, month = '15/06/2012'.split('/')
```

```
ValueError: too many values to unpack (expected 2)
```

Esto nos conviene: una fecha con otra forma no pasará en silencio.

## Al archivo: el script del prólogo

Creamos un archivo nuevo: en el editor de la consola (botón **Show Editor** del panel Python Console) pulsamos **New Editor**, y enseguida **Save As…**, y lo guardamos en la carpeta `scripts` de la carpeta de trabajo con el nombre `03_09_prologue_numbers.py`. Es el script de un solo uso de la lección, por eso su nombre empieza por el número de la lección. A partir de aquí, a este archivo lo llamamos **script del prólogo**.

El núcleo no cambia: la función `to_number` ya está en él.

El script del prólogo, paso a paso:

1. **La cabecera**: qué hace el script, cómo se ejecuta y de dónde salen los datos, con la atribución de la fuente.
2. **Las importaciones**: `csv`, `importlib`, `Path` y el núcleo, como en el script de comprobación. El script del prólogo está en la misma carpeta `scripts` que el núcleo, así que con **Run Script** el núcleo se encuentra solo.
3. **Take the data**: la dirección de la tabla del 112, la lista de las columnas que esperamos y el municipio. La lectura, con `delimiter=";"` y `utf-8-sig`, y, antes de leer las filas, la aceptación del encabezado, como en `read_bands`: si las columnas no son las que tocan, nos detenemos indicando el lugar.
4. **Check the input**: el número de filas y la primera fila: a la vista se comprueba que la tabla se ha leído.
5. **Calculate**: una sola pasada por las filas. En ella, cada número se lee con `core.to_number`, y una celda vacía o un número menor que uno detienen el cálculo indicando el lugar. Después, en la misma pasada: el total, el contador por municipios, el contador por tipos para toda Asturias y, aparte, para nuestro municipio, y la fecha en forma año-mes-día.
6. **Check the result**: el total, el número de municipios, el periodo, Lena, la tabla por tipos, las dos sumas para cotejar y la atribución de la fuente.

El script del prólogo completo:

```python
# Recount the numbers of the prologue from the 112 table of Asturias.
# Run it from the Python Console editor (Run Script) after saving it,
# with the project linereach_lena.qgz open.
# Source: Servicio de Emergencias del Principado de Asturias (SEPA) - 112 Asturias,
# extraction of 19/11/2026. Calls handled by 112, not verified damage.

import csv
import importlib
from pathlib import Path

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
project_folder = Path(QgsProject.instance().homePath())          # .../linereach_lena
calls_file = project_folder / "data" / "sepa_112_trees_powerlines_2012_2026.csv"
columns = ["Fecha", "Concejo", "Localidad", "Tipo de incidencia", "Número de incidencias"]
municipality = "Lena"

with open(calls_file, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f, delimiter=";")
    if reader.fieldnames != columns:
        raise ValueError(f"{calls_file.name}: the columns must be {columns}, found {reader.fieldnames}")
    rows = list(reader)

# Check the input
print(f"{calls_file.name}: {len(rows)} rows")
print(f"first row: {rows[0]}")

# Calculate
total = 0                       # all incidents
by_municipality = {}            # municipality -> incidents
by_type = {}                    # type -> incidents in Asturias
local_by_type = {}              # type -> incidents in our municipality
local_rows = 0                  # rows of our municipality
dates = []                      # dates as year-month-day
for line_number, row in enumerate(rows, start=2):
    where = f"{calls_file.name}, line {line_number}"
    count = core.to_number(row["Número de incidencias"], where)
    if count is None or count < 1:
        raise ValueError(f"{where}: the number of incidents must be 1 or more")
    count = int(count)

    total = total + count
    name = row["Concejo"]
    by_municipality[name] = by_municipality.get(name, 0) + count
    incident_type = row["Tipo de incidencia"]
    by_type[incident_type] = by_type.get(incident_type, 0) + count
    if name == municipality:
        local_rows = local_rows + 1
        local_by_type[incident_type] = local_by_type.get(incident_type, 0) + count

    day, month, year = row["Fecha"].split("/")
    dates.append(f"{year}-{month}-{day}")

# Check the result
print(f"{total} incidents in {len(by_municipality)} municipalities, from {min(dates)} to {max(dates)}")
print(f"{municipality}: {by_municipality.get(municipality, 0)} incidents in {local_rows} rows")
for incident_type in by_type:
    print(f"  {incident_type}: {by_type[incident_type]} in Asturias, {local_by_type.get(incident_type, 0)} in {municipality}")
print(f"sum of the types: {sum(by_type.values())} in Asturias, {sum(local_by_type.values())} in {municipality}")
print(f"sum of the municipalities: {sum(by_municipality.values())}")
print("Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.")
```

Las líneas que no se leen a la primera:

| Línea | Qué hace |
|---|---|
| `enumerate(rows, start=2)` | el número de línea del archivo para la nota: la primera línea del archivo es el encabezado |
| `count = core.to_number(...)` | la función del núcleo: quita los espacios de los extremos, celda vacía → `None`, algo que no es un número → se detiene indicando el lugar |
| `if count is None or count < 1:` | el número de incidencias de una fila no puede estar vacío ni ser menor que uno; `is None` va primero, porque si no, la comparación `None < 1` daría un error |
| `count = int(count)` | `to_number` entrega el decimal `1.0`, y las incidencias son enteras: `1` |
| `municipality = "Lena"` | el municipio es un solo nombre en «Take the data»; para contar otro, cambiamos solo esta línea |
| `dates.append(f"{year}-{month}-{day}")` | cada fecha la ponemos en la lista ya con la forma año-mes-día, para que `min` y `max` calculen bien |
| `for incident_type in by_type:` | un bucle sobre un diccionario recorre sus claves en el orden en que se escribieron: los tipos se imprimen en el orden en que aparecen por primera vez en la tabla del 112 |

Guardamos el script del prólogo, comprobamos que el proyecto de QGIS está abierto y pulsamos **Run Script**:

```
sepa_112_trees_powerlines_2012_2026.csv: 32847 rows
first row: {'Fecha': '15/06/2012', 'Concejo': 'Villayón', 'Localidad': 'ONETA', 'Tipo de incidencia': 'Caída de árbol', 'Número de incidencias': '1'}
35461 incidents in 78 municipalities, from 2012-06-15 to 2026-11-19
Lena: 617 incidents in 584 rows
  Caída de árbol: 12001 in Asturias, 195 in Lena
  Árbol o rama sobre vía o vehículo: 16910 in Asturias, 330 in Lena
  Falta de suministro eléctrico: 1513 in Asturias, 27 in Lena
  Caída de tendido eléctrico o poste: 4539 in Asturias, 55 in Lena
  Árbol o rama sobre tendido eléctrico: 498 in Asturias, 10 in Lena
sum of the types: 35461 in Asturias, 617 in Lena
sum of the municipalities: 35461
Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.
```

## Comprobamos el resultado por una segunda vía

**Frente a la cifra oficial.** El servicio 112, en su respuesta a nuestra solicitud, dio 35 461 registros de incidencias en 78 municipios en el periodo 15.06.2012–19.11.2026 [1]. El script del prólogo ha dado los mismos 35 461, los mismos 78 y el mismo periodo. La cifra del prólogo cuadra con los datos.

**Una advertencia.** La serie no es homogénea por años. Contamos los registros por años en la consola: después de **Run Script**, en ella sigue estando la lista `rows`. El año es el tercer trozo de la fecha, `row['Fecha'].split('/')[2]`. Primero un diccionario vacío y después el bucle; tras la última línea del bucle pulsamos **Enter** otra vez, en una línea vacía.

```python
by_year = {}
```

```python
for row in rows:
    year = row['Fecha'].split('/')[2]
    by_year[year] = by_year.get(year, 0) + int(row['Número de incidencias'])

```

```python
by_year
```

```
{'2012': 39, '2013': 940, '2014': 1688, '2015': 1586, '2016': 1490, '2017': 2170, '2018': 2705, '2019': 3373, '2020': 2463, '2021': 2327, '2022': 2081, '2023': 3956, '2024': 3385, '2025': 3210, '2026': 4048}
```

En 2012 (desde el 15 de junio) la tabla tiene 39 registros; en 2013, 940; y después, entre 1 490 y 4 048 al año. Parece que en los primeros años cambió la forma de registrar. Por eso el aumento por años no se puede leer como un aumento de las caídas de árboles, y los años conviene compararlos a partir de 2014.

**Las sumas cuadran.** Cada registro de la tabla, una incidencia anotada con un tipo, está exactamente en una fila y en un municipio. Por eso tanto la suma por tipos como la suma por municipios tienen que dar el mismo total. Las dos han dado 35 461 registros. Las incidencias distintas son las mismas o menos: una incidencia pudo entrar con dos tipos, así que son entre 25 908 y 35 461. En Lena, la suma por tipos es 195 + 330 + 27 + 55 + 10 = 617. Es la misma cifra que la selección de filas de Lena de la pieza 3, obtenida por otro camino.

**Las filas no son registros de incidencias.** En Lena hay 584 filas y 617 registros. La diferencia son las filas en las que, en un mismo día, en un mismo lugar y del mismo tipo, hay más de un registro. Si contáramos filas, a Lena se le «perderían» 33 registros.

## Dato curioso

En Lena, las llamadas más numerosas son del tipo «árbol o rama sobre vía o vehículo»: 330 de 617. Árboles sobre los cables, solo 10. Eso no quiere decir que los árboles caigan rara vez sobre las líneas. Quien tiene un árbol atravesado en la carretera llama al 112. En cambio, de un árbol sobre un cable en medio del monte probablemente se entera antes que nadie la propia distribuidora, por la pérdida de tensión, y es de suponer que también las llamadas por los cortes de luz van sobre todo a ella. Es nuestra explicación, no un dato. La tabla del 112 muestra adónde se llamó en un temporal por árboles en las carreteras. Cuántas líneas dañó el temporal, no lo muestra. Precisamente por eso no se puede contar como «cayeron 617 árboles».

## Secretos del programador

**Archivo ajeno: primero el encabezado.** Antes de contar, miramos `fieldnames`: el separador, el BOM y las erratas en los nombres de las columnas se ven ya en la primera línea.

**La aceptación, también aquí.** La lista de columnas que esperamos está escrita en el script, y el cotejo se hace antes del cálculo. Si el servicio envía una tabla nueva con una columna renombrada, el script se detendrá y dirá dónde, en vez de calcular un disparate.

**La selección se comprueba con un número.** Después de cada selección de filas miramos `len`. Una lista vacía por culpa de una minúscula no da ningún error.

**Las fechas, año-mes-día.** En esa forma, las fechas se comparan y se ordenan como textos. Cualquier fecha que vayamos a comparar la pasamos enseguida a esa forma.

**La atribución de la fuente, en la salida.** La última línea del script del prólogo imprime la atribución del SEPA. Estará en cualquier salida que copiemos a un informe.

**Los datos, junto al libro.** La tabla en la que se apoya la lección está en el repositorio del propio libro, con su descripción y su suma de control. Aunque desaparezca cualquier otro sitio web, la lección se puede repetir.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| delimiter (separador) | el carácter que hay entre las celdas de un CSV; se indica con `csv.DictReader(f, delimiter=";")` |
| `fieldnames` | los nombres de las columnas que `DictReader` ha tomado de la primera línea |
| BOM (marca de orden de bytes) | el carácter invisible al principio de algunos archivos UTF-8; en la salida de Python, `\ufeff` |
| `utf-8-sig` | codificación: UTF-8 en el que se quita la marca BOM del principio |
| unpacking (desempaquetado) | `day, month, year = ...`: los trozos se reparten entre varios nombres a la vez |
| lexicographic order (orden de diccionario) | los textos se comparan carácter por carácter de izquierda a derecha |
| ISO date (fecha año-mes-día) | `2012-06-15`: en esta forma, las fechas se comparan como textos |
| received data (datos recibidos) | datos que el servicio envió en respuesta a una solicitud; las condiciones de uso están escritas en su respuesta |

## Si algo falla

Todos los mensajes son de Python 3.12 dentro de QGIS 4.4.

**Todas las columnas se han pegado en una:** no hay mensaje, pero `len(reader.fieldnames)` es 1, y en el script del prólogo salta la aceptación:

```
ValueError: sepa_112_trees_powerlines_2012_2026.csv: the columns must be ['Fecha', 'Concejo', 'Localidad', 'Tipo de incidencia', 'Número de incidencias'], found ['Fecha;Concejo;Localidad;Tipo de incidencia;Número de incidencias']
```

Falta `delimiter=";"`.

**`KeyError: 'Fecha'`**, aunque la columna está ahí: el archivo se ha leído en `utf-8`, y la columna se llama `'\ufeffFecha'`. Hace falta la codificación `utf-8-sig`.

**`KeyError: 'Numero de incidencias'`**: al nombre de la columna le falta la tilde. Copiamos el nombre de `reader.fieldnames` en lugar de teclearlo de memoria.

**Lena: 0 incidents in 0 rows**: no hay mensaje. El nombre del municipio no está escrito como en la tabla: `"lena"` o `"LENA"` en lugar de `"Lena"`. La lista de todos los nombres la da `list(by_municipality)`.

**`FileNotFoundError`**: la tabla del 112 no está en `data` de la carpeta de trabajo, o al descargarla el nombre ha recibido `.txt` al final. Miramos en el Finder (en Windows, en el Explorador de archivos; en Linux, en el gestor de archivos) y comprobamos `calls_file.exists()`.

**`ValueError: too many values to unpack`** o **`not enough values to unpack`** en la línea con `split("/")`: la fecha no está escrita como día/mes/año. En la tabla del 112 no hay filas así. Si aparece el error, es que el archivo es otro.

**`ModuleNotFoundError: No module named 'linereach_core'`**: el script del prólogo no se ha guardado en `scripts`, junto al núcleo, o se ha ejecutado sin guardar. Si el núcleo ya está en memoria, el script sin guardar se detiene con otro mensaje: `spec not found for the module 'linereach_core'`.

## Sus datos

La tabla del 112 abarca los 78 municipios de Asturias. Cambie en el script del prólogo la línea `municipality = "Lena"` por su municipio, escrito tal como figura en la tabla, y ejecútelo. Atención: tres nombres de la tabla están escritos de otra forma que en otros datos abiertos, por ejemplo «Franco (El)» en lugar de «El Franco» [1]. Si el municipio no está en Asturias, su servicio 112 tiene sus propios datos y sus propias condiciones: hay que pedirlos y leerlas antes del primer cálculo.

## Tres preguntas para pensar

1. ¿Por qué en Lena hay 584 filas, pero 617 registros de incidencias?

:::{dropdown} Respuesta
Una fila de la tabla es un día, un lugar y un tipo, y en la columna «Número de incidencias» está el número de registros de incidencias de ese tipo. Donde hay más de uno, la fila es una sola, pero los registros son varios. Por eso el total es la suma de la columna, no el número de filas.
:::

2. ¿Para qué reordenar la fecha en la forma año-mes-día, si ya se lee bien?

:::{dropdown} Respuesta
Python compara los textos carácter por carácter de izquierda a derecha. En la forma día/mes/año se compara primero el día, y `'01/01/2026'` resulta «menor» que `'15/06/2012'`. En la forma año-mes-día se compara primero el año, después el mes y después el día, que es justamente el orden de las fechas. Así, `min` y `max` dan bien la primera y la última fecha.
:::

3. ¿Por qué en el script del prólogo el número se lee con `core.to_number` y no simplemente con `int`?

:::{dropdown} Respuesta
`int`, ante una celda vacía o una celda con una letra, se detendrá con un mensaje que no dice ni el archivo ni la línea. `to_number`, del núcleo, quita los espacios, devuelve honradamente una celda vacía como `None` y detiene lo que no es un número indicando el lugar, «archivo, línea». En una tabla de 32 847 filas, ese lugar es la única forma de encontrar enseguida la fila mala.
:::

## Tres ejercicios

1. En el prólogo se habla del 28 de octubre de 2018: en las montañas de Asturias cayó una nevada temprana. ¿Cuántas llamadas por árboles y líneas atendió ese día el servicio 112 en toda Asturias, y cuántas en Lena? Ejecute el script del prólogo y cuéntelo en la consola: después de **Run Script**, en la consola queda su lista `rows`.

:::{dropdown} Respuesta
```python
sum([int(row['Número de incidencias']) for row in rows if row['Fecha'] == '28/10/2018'])
```

```
259
```

```python
day_rows = [row for row in rows if row['Concejo'] == 'Lena' and row['Fecha'] == '28/10/2018']
```

```python
len(day_rows)
```

```
15
```

```python
sum([int(row['Número de incidencias']) for row in day_rows])
```

```
20
```

De ese día hay 259 registros de incidencias en toda Asturias, y en Lena, 20 en 15 filas. La fecha la comparamos como texto en la forma en que está en la tabla, `'28/10/2018'`: aquí buscamos una coincidencia exacta, no un orden, y no hace falta reordenarla. Las condiciones de la selección van unidas con la palabra `and`: una fila entra en la lista solo si se cumplen las dos.
:::

2. Lea el archivo de intervalos con la función del núcleo `read_bands` y averigüe en qué intervalo cae un edificio a 50 m exactos y uno a 49,99 m.

:::{dropdown} Respuesta
Después de **Run Script**, en la consola están `core` y `project_folder`. Las órdenes las tecleamos de una en una.

```python
bands_file = project_folder.parent / 'linereach' / 'config' / 'distance_bands.csv'
```

```python
bands = core.read_bands(bands_file)
```

```python
core.band_for_distance(50.0, bands)
```

```
4
```

```python
core.band_for_distance(49.99, bands)
```

```
3
```

50 m es el límite inferior del cuarto intervalo y entra en él. 49,99 m es menos que el límite superior del tercer intervalo, 50, así que es el tercero.
:::

3. ¿Cuántos minutos se tarda en un tramo de carretera `primary` de 6 km? Tome la velocidad del diccionario de velocidades del núcleo y calcule el tiempo con la función del núcleo.

:::{dropdown} Respuesta
```python
core.segment_minutes(6, core.road_speeds_kmh['primary'])
```

```
4.5
```

Para `primary`, la velocidad es de 80 km/h: 6 / 80 × 60 = 4,5 minutos. Casi siempre es un límite inferior: por una carretera real, el camión suele ir más despacio que el límite; las excepciones están en el supuesto A7.
:::

## Notas y fuentes

1. Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias, respuesta a la solicitud de acceso a la información, 24.11.2026: número de incidencias por día, municipio, localidad y tipo, 15.06.2012–19.11.2026. Atribución: «Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.» Copia sin modificar en el repositorio del libro y descripción del archivo (número de filas, separador, BOM, cómo leer los números, discrepancias en los nombres, suma de control): <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/README.md>
2. Python Software Foundation, «csv — CSV File Reading and Writing»: `DictReader`, `fieldnames`, el parámetro `delimiter`. <https://docs.python.org/3/library/csv.html>
3. Python Software Foundation, «codecs — Codec registry and base classes», apartado Encodings and Unicode: la codificación `utf-8-sig` y la marca BOM. <https://docs.python.org/3/library/codecs.html#encodings-and-unicode>
4. Python Software Foundation, «The Python Language Reference», 6.10.1 Value comparisons: los textos se comparan carácter por carácter, en orden lexicográfico. <https://docs.python.org/3/reference/expressions.html#value-comparisons>
5. Python Software Foundation, «datetime», `date.isoformat`: la fecha con la forma `YYYY-MM-DD` (ISO 8601). <https://docs.python.org/3/library/datetime.html#datetime.date.isoformat>
6. Python Software Foundation, «The Python Tutorial», 5.3 Tuples and Sequences: el desempaquetado (sequence unpacking). <https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences>
