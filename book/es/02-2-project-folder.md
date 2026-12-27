---
title: "La carpeta de trabajo y el primer archivo con código"
---

## Dónde lo dejamos

QGIS 4.4 está instalado. Abrimos en él la Python Console y le hicimos a QGIS las primeras preguntas: qué versión tiene, qué Python lleva dentro y dónde está el perfil con nuestra configuración. Cada línea la tecleamos en la consola, y la respuesta aparecía al momento. Pero todo lo que tecleamos desaparecerá en cuanto cerremos QGIS, y todavía no hemos decidido dónde estarán los datos y los resultados del proyecto.

## Qué queremos saber

En esta lección preparamos el sitio donde vivirá todo el proyecto: una carpeta con un orden claro por dentro, un proyecto de QGIS con el sistema de referencia de coordenadas adecuado y un primer archivo con código que se puede guardar y volver a ejecutar. Y, de paso, acordamos cómo trabajaremos con cada lección siguiente, para no tener que buscar dentro de un mes dónde está cada cosa.

Al terminar la lección tendremos la carpeta de trabajo `linereach_lena`, dentro de ella el proyecto de QGIS `linereach_lena.qgz` y el archivo `02_02_project.py`, que le pregunta al proyecto dónde está y en qué sistema de referencia de coordenadas trabaja.

## Por qué hace falta orden desde el primer día

Mientras el proyecto tiene un solo archivo, el orden parece innecesario. Pero muy pronto tendremos límites descargados, líneas de dos fuentes, edificios del catastro, decenas de capas intermedias y archivos con el código de cada lección. Si todo eso está amontonado, al cabo de una semana ya no se sabe qué archivo se descargó y cuál se calculó, ni si se puede borrar.

Por eso desde el principio dividimos todo en tres tipos de cosas, y cada uno tiene su carpeta. Los datos de origen son lo que hemos descargado: nunca los modificamos, porque son el punto de partida al que siempre se puede volver. Los resultados son todo lo que hemos calculado: se pueden borrar en cualquier momento y volver a calcular, si tenemos el código. Y el propio código: los archivos con los que el resultado se obtiene a partir de los datos. El código es precisamente lo más valioso de la carpeta: los datos se pueden volver a descargar, los resultados se pueden recalcular, pero el método con el que los obtuvimos solo se guarda en el código.

## Estructura de la carpeta

```
linereach_lena/
├── linereach_lena.qgz
├── data/
├── output/
└── scripts/
```

- `data/`: los datos descargados, tal como llegaron. Solo los leemos.
- `output/`: todo lo que hemos calculado.
- `scripts/`: los archivos con código, uno por lección.
- `linereach_lena.qgz`: el proyecto de QGIS: qué capas están abiertas, cómo están representadas, en qué sistema de referencia de coordenadas está el mapa.

Desde esta lección, la carpeta y el proyecto tienen nombres fijos. A la carpeta `linereach_lena` la llamamos **carpeta de trabajo**: en ella trabajamos sobre Lena. Al archivo `linereach_lena.qgz` lo llamamos **proyecto de QGIS**. Así los llamaremos hasta el final del libro.

Los nombres los escribimos en inglés, en minúsculas, sin espacios y sin letras acentuadas, y unimos las palabras con guion bajo. No es cuestión de estética. En el código, la ruta a un archivo es texto, y un espacio o una `ñ` en ese texto tarde o temprano rompen el cálculo en algún sitio, sobre todo cuando el mismo código se ejecuta en otro sistema.

## Creamos la carpeta

Lo más cómodo es crear la carpeta dentro de la carpeta personal del usuario. La creamos de la forma habitual, con el ratón, y dentro de ella tres carpetas vacías: `data`, `output`, `scripts`. El código que crea carpetas por sí mismo lo escribiremos más adelante, cuando lleguemos al trabajo con archivos.

**macOS:** en Finder, la carpeta personal es la que lleva el nombre del usuario; la ruta será `/Users/<name>/linereach_lena`, donde en lugar de `<name>` va ese nombre.

**Windows:** en el Explorador de archivos, la carpeta personal es `C:\Users\<name>`; la ruta será `C:\Users\<name>\linereach_lena`. En Windows, las partes de la ruta se separan con la barra invertida `\`, no con `/`. (no comprobado en nuestro ordenador)

**Linux:** la carpeta personal es `/home/<name>`; la ruta será `/home/<name>/linereach_lena`. (no comprobado en nuestro ordenador)

## El proyecto de QGIS

Abrimos QGIS 4.4 y empezamos un proyecto nuevo: **Project → New**.

Enseguida fijamos el sistema de referencia de coordenadas del proyecto. Abrimos **Project → Properties…**, la pestaña **CRS**, buscamos `25830` y elegimos **ETRS89 / UTM zone 30N**. Es el mismo sistema en el que calcularemos las distancias. El sistema de referencia de coordenadas del proyecto determina cómo se dibuja el mapa en pantalla; los datos de las capas no cambian por ello, cada capa conserva el suyo. Pero cuando el mapa en pantalla está en metros y no en grados, la herramienta de medición y todo lo que vemos a simple vista coincide con lo que calculamos.

Ahora guardamos: **Project → Save As…**, elegimos la carpeta `linereach_lena` y el nombre de archivo `linereach_lena`. QGIS añade por sí mismo la extensión `.qgz`.

```{figure} ../images/ch02-02-project-crs.png
:alt: Ventana Project Properties, pestaña CRS, con ETRS89 / UTM zone 30N seleccionado (EPSG:25830)
:width: 80%

Ventana **Project Properties**, pestaña **CRS**, con **ETRS89 / UTM zone 30N** seleccionado (EPSG:25830).
```

El proyecto tiene un ajuste que conviene conocer desde el principio: cómo recuerda dónde están los archivos de las capas. Puede guardar la ruta completa, desde la raíz del disco, o la ruta relativa a la carpeta de trabajo, por ejemplo `data/boundary.gpkg`. Con rutas completas, el proyecto se rompe en cuanto la carpeta se lleva a otro ordenador o a otro sitio. Con rutas relativas, se abre en cualquier parte, siempre que la carpeta se haya movido entera. En QGIS 4.4 vienen por defecto las rutas relativas; este ajuste está en **Project → Properties… → General**, en la línea **Save paths**.

## Preguntamos al proyecto por sí mismo

Abrimos la Python Console (**Plugins → Python Console**) y le preguntamos al proyecto dónde está (las respuestas de esta lección son las nuestras [1]):

```python
QgsProject.instance().fileName()
```

La respuesta es la ruta completa a `linereach_lena.qgz`. En macOS tiene este aspecto, solo que en lugar de `<name>` estará el nombre de usuario; en Windows y Linux la ruta será como en el apartado «Creamos la carpeta»:

```
'/Users/<name>/linereach_lena/linereach_lena.qgz'
```

Cada uno tendrá su propia ruta: con otro nombre de usuario y allí donde esté su carpeta. Si lo hubiéramos preguntado antes de guardar, la respuesta habría sido una cadena vacía `''`: un proyecto sin guardar todavía no tiene archivo.

Veamos las palabras una a una. `QgsProject` es el proyecto de QGIS, el que está abierto ahora en la ventana. El prefijo `Qgs`, como siempre, indica que es una parte de QGIS. `instance()` significa en inglés «instancia»: en QGIS siempre hay un solo proyecto abierto, e `instance()` devuelve justamente ese [2]. Los paréntesis, como antes, significan «ejecuta». Después vienen el punto y `fileName()`, «nombre de archivo»: del proyecto abierto, ejecuta «dame el nombre de archivo».

Dos preguntas más, del mismo modo. La primera: en qué carpeta está el proyecto.

```python
QgsProject.instance().homePath()
```

La respuesta en macOS:

```
'/Users/<name>/linereach_lena'
```

`homePath()` es la «ruta de inicio» del proyecto, es decir, la carpeta en la que está su archivo. Desde ella se cuentan todas las rutas relativas. La segunda pregunta: en qué sistema de referencia de coordenadas está el proyecto.

```python
QgsProject.instance().crs().authid()
```

```
'EPSG:25830'
```

`crs()` es el sistema de referencia de coordenadas del proyecto, y `authid()`, su código en el registro EPSG [3]. Aquí la cadena es más larga, tiene tres puntos, y se lee en orden, de izquierda a derecha: toma el proyecto abierto; de él, el sistema de referencia de coordenadas; y de este, el código.

## De la consola a un archivo

La consola va bien para preguntar y ver la respuesta al momento, pero no recuerda nada después de cerrar QGIS. El código que tiene que quedarse lo escribimos en un archivo.

Para eso QGIS tiene un editor. Se abre con el botón **Show Editor** de la barra de herramientas de la Python Console y aparece a la derecha de la consola. Creamos en él un archivo nuevo y tecleamos:

```python
# Lesson 2.2: ask the open QGIS project about itself.
# Run it from the Python Console editor with the project linereach_lena.qgz open.

print(QgsProject.instance().fileName())
print(QgsProject.instance().homePath())
print(QgsProject.instance().crs().authid())
```

Las líneas que empiezan por la almohadilla `#` son comentarios. Python se las salta; están escritas para las personas: qué hace el archivo y cómo se ejecuta. Las escribimos en inglés, como todo el código del libro.

Y una palabra nueva: `print`. En la consola la respuesta aparecía sola, pero al ejecutar un archivo Python no muestra nada mientras no se le pida. `print(...)` significa «imprime lo que hay entre paréntesis». Dentro de los paréntesis está la misma pregunta al proyecto que en la consola, por eso aquí hay dos pares de paréntesis: el exterior es de `print` y el interior, de la propia pregunta.

Un archivo con código que se ejecuta entero se llama **script**. A este archivo lo llamaremos **script del proyecto** `02_02_project.py`: le pregunta al proyecto de QGIS por sí mismo.

Guardamos el archivo con el botón **Save As…** de la barra del editor: en la ventana elegimos la carpeta `scripts` y le damos el nombre `02_02_project.py`. Después lo ejecutamos con el botón **Run Script** de la misma barra. En la consola aparecen tres líneas. En macOS son estas:

```
/Users/<name>/linereach_lena/linereach_lena.qgz
/Users/<name>/linereach_lena
EPSG:25830
```

Las respuestas son las mismas que en la consola, pero sin comillas. La consola muestra el valor tal como se escribe en el código, y en el código el texto se escribe entre comillas. `print` imprime el texto en sí, y las comillas no le hacen falta.

Antes de la respuesta, en la consola aparece además una línea larga que empieza por `exec(compile(Path(`. No la ha tecleado nadie: es la forma en que QGIS ejecuta nuestro archivo. Si el archivo todavía no está guardado (junto a su nombre, en la pestaña del editor, hay un asterisco `*`), QGIS ejecuta una copia temporal, y en esa línea aparecerá la ruta a una carpeta temporal, no a `scripts`. En la respuesta no influye, pero es mejor guardar el archivo antes de ejecutarlo: así en `scripts` queda exactamente el código que hemos ejecutado.

## Cómo trabajamos con cada lección

Ahora podemos acordar el orden que mantendremos durante todo el libro.

Para cada lección con código creamos un archivo en `scripts/`. El nombre empieza por el número del capítulo y el de la lección, como en `02_02_project.py`: el primer número es el del capítulo y el segundo, el de la lección. Así los archivos se ordenan solos, y por el nombre se sabe de dónde viene el código.

El código lo tecleamos a mano, lo ejecutamos y comparamos la respuesta con la que aparece en la lección. Si no coincide, primero buscamos la diferencia por nuestra cuenta: es la forma más rápida de aprender a leer código. Y si no la encontramos, en el repositorio del libro, en la carpeta `code/`, está el archivo de referencia de la lección con el mismo nombre, y se puede comparar línea por línea.

Lo descargado va a `data/` y no se vuelve a tocar. Lo calculado se escribe en `output/`. El proyecto se guarda antes de cerrar QGIS.

## Dato curioso

El archivo `.qgz` es en realidad un archivo comprimido, como un `.zip`. Si abrimos nuestro `linereach_lena.qgz` con un descompresor, dentro aparecen dos archivos: `linereach_lena.qgs`, el propio proyecto como texto en formato XML, y `linereach_lena.qgd`, una pequeña base de datos SQLite para los datos auxiliares del proyecto; si no hay tales datos, está vacía [4]. Antes, QGIS guardaba los proyectos directamente en `.qgs`, y todavía se puede hacer eligiendo otro tipo de archivo al guardar. El `.qgs` de texto ocupa más, pero se puede abrir con cualquier editor de texto y ver qué ha anotado QGIS sobre cada capa.

## Secretos del programador

Es cómodo añadir la carpeta de trabajo a los favoritos del panel **Browser** de QGIS: botón derecho sobre la carpeta → **Add as a Favorite**. Así los datos y los resultados están siempre a mano, y no hay que buscarlos cada vez en la ventana de abrir archivo.

La regla «en `data/` no se modifica nada» conviene cumplirla a rajatabla, aunque den muchas ganas de corregir un valor a mano. Si se corrige el archivo de origen, al cabo de un mes nadie recordará que es distinto del descargado, y el resultado no se podrá repetir. Una corrección es siempre código que lee el archivo de origen y escribe el corregido en `output/`.

## Términos nuevos

| Término | Qué es |
|---|---|
| project file `.qgz` | archivo de proyecto de QGIS: un archivo comprimido que contiene la descripción del proyecto en XML y una pequeña base de datos auxiliares |
| `.qgs` | el mismo proyecto sin comprimir, un archivo de texto corriente |
| project CRS | sistema de referencia de coordenadas del proyecto: en él se dibuja el mapa en pantalla |
| relative path | ruta relativa: desde la carpeta de trabajo, por ejemplo `data/boundary.gpkg` |
| absolute path | ruta completa: desde la raíz del disco |
| `QgsProject` | el proyecto de QGIS abierto en este momento |
| `instance()` | «instancia»: devuelve el único proyecto que está abierto |
| `fileName()` | ruta al archivo del proyecto; cadena vacía si el proyecto no está guardado |
| `homePath()` | carpeta en la que está el archivo del proyecto |
| `crs()` | sistema de referencia de coordenadas |
| `authid()` | código del sistema de referencia de coordenadas, por ejemplo `EPSG:25830` |
| `print()` | imprimir un valor en la consola |
| comment | comentario: línea con `#` que Python se salta |
| script | archivo con código que se ejecuta entero |
| editor | editor de código de QGIS; se abre desde la Python Console |

## Si algo falla

**Respuesta vacía `''`.** `fileName()` y `homePath()` han devuelto una cadena vacía: el proyecto todavía no está guardado, o está abierto otro proyecto nuevo. Guardamos el proyecto o abrimos `linereach_lena.qgz` y volvemos a ejecutar.

**`AttributeError: 'builtin_function_or_method' object has no attribute 'fileName'`.** Hemos olvidado los paréntesis después de `instance`: escribimos `QgsProject.instance.fileName()`. Sin paréntesis, `instance` no se ejecuta, y Python intenta buscar `fileName` en la propia acción, no en el proyecto. Lo correcto es `QgsProject.instance().fileName()`.

**`AttributeError: 'QgsProject' object has no attribute 'filename'`.** La `n` minúscula de `filename`. El proyecto solo tiene `fileName`, con `N` mayúscula. Al final del mensaje, Python mismo sugiere un nombre parecido: `Did you mean: 'fileName'?`.

**Respuesta `'EPSG:4326'` en lugar de `'EPSG:25830'`.** El sistema de referencia de coordenadas del proyecto no es el bueno. Significa que no lo cambiamos en **Project → Properties… → CRS** o que está abierto otro proyecto.

**El archivo no se ejecuta.** Suele haber dos causas. Si pulsamos **Run Script** en una pestaña nueva en la que todavía no hay nada escrito, el editor responde `Empty scripts cannot be run!`: no hay nada que ejecutar. Y si el código tiene una errata que impide a Python siquiera leerlo, por ejemplo un paréntesis sin cerrar, el editor marca la línea del error, pone en ella el cursor y no ejecuta el archivo; corregimos esa línea y volvemos a ejecutar [5]. Que el archivo no esté guardado no impide ejecutarlo: se ejecuta una copia temporal, como decíamos más arriba. (según el código fuente de QGIS; no comprobado en nuestro ordenador)

## Sus datos

Cree una carpeta igual para su municipio: `linereach_` y su nombre en alfabeto latino, en minúsculas, sin espacios ni acentos. Como sistema de referencia, tome el que usa su región para sus datos oficiales, no el que corresponde a la longitud. En Asturias es EPSG:25830 para toda la región, también para los municipios occidentales, al oeste de 6° O. En otras regiones puede ser EPSG:25829 (ETRS89 / UTM zone 29N), como en Galicia, o EPSG:25831 (zone 31N), como en Catalunya. Ejecute el mismo archivo `02_02_project.py`. En la tercera línea debe aparecer el código de su sistema de referencia de coordenadas.

## Tres preguntas para pensar

1. ¿Por qué nunca modificamos a mano los datos de origen de `data/`?

:::{dropdown} Respuesta
Porque son el punto de partida. Si se modifican, el resultado ya no se puede repetir: nadie sabrá que el archivo es distinto del descargado. Cualquier corrección se hace con código que lee el archivo de origen y escribe el corregido en `output/`; así la propia corrección queda escrita y se puede repetir.
:::

2. ¿Para qué quiere el proyecto rutas relativas, si en nuestro ordenador todo funciona también con rutas completas?

:::{dropdown} Respuesta
Para que el proyecto se abra en otro ordenador o después de mover la carpeta. Una ruta completa está atada a un lugar de un disco concreto. Una relativa se cuenta desde la carpeta de trabajo y sigue siendo correcta adondequiera que se mueva la carpeta entera.
:::

3. ¿Por qué en un archivo hace falta `print` y en la consola no?

:::{dropdown} Respuesta
La consola muestra por sí misma el resultado de la última línea que hemos tecleado. Al ejecutar un archivo, Python ejecuta las líneas una tras otra y no muestra nada mientras no se le pida. `print` es precisamente esa petición.
:::

## Tres ejercicios

1. Añada al archivo `02_02_project.py` una línea que imprima no el código, sino el nombre completo del sistema de referencia de coordenadas del proyecto. La pista está en el nombre: «descripción» en inglés es `description`.

:::{dropdown} Respuesta
```python
print(QgsProject.instance().crs().description())
```

A nosotros esta línea nos imprimió:

```
ETRS89 / UTM zone 30N
```

Es el mismo nombre que elegimos en **Project Properties**.
:::

2. Añada al mismo archivo una línea que imprima la versión de QGIS, para que la salida muestre en qué versión se ejecutó el código.

:::{dropdown} Respuesta
```python
print(Qgis.version())
```

A nosotros nos imprimió:

```
4.4.0-Auckland
```

Anotar la versión junto al resultado es la misma idea que la del informe de ejecución de LineReach: gracias a ella se puede entender después por qué el resultado es distinto en otra versión.
:::

3. ¿Por qué para las distancias de los edificios a las líneas elegimos el sistema de referencia de coordenadas EPSG:25830 y no EPSG:4326, en el que llegan los datos de OpenStreetMap?

:::{dropdown} Respuesta
En EPSG:4326 las coordenadas son grados de latitud y longitud, y la distancia saldría en fracciones de grado; además, un grado de longitud y uno de latitud no equivalen al mismo número de metros. EPSG:25830 es una proyección en metros para el huso 30, en el que está Lena, y en ella una distancia son metros sobre el terreno. Por eso, antes de calcular distancias, todas las capas se pasan a EPSG:25830.
:::

## Notas y fuentes

1. Las respuestas del código y los mensajes de error los obtuvimos el 02.12.2026 en QGIS 4.4.0 (Python de QGIS, macOS, procesador Intel): respuestas vacías del proyecto sin guardar; tras guardarlo, la ruta al archivo, la carpeta de trabajo, `EPSG:25830`, `ETRS89 / UTM zone 30N`; rutas relativas por defecto; contenido del archivo comprimido `.qgz`; textos de los dos errores `AttributeError`. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
2. QGIS Python API, clase `QgsProject`. <https://qgis.org/pyqgis/4.4/core/QgsProject.html> (consultado el 27.12.2026).
3. Registro EPSG: EPSG:25830, ETRS89 / UTM zone 30N. <https://epsg.org/crs_25830/ETRS89-UTM-zone-30N.html> (consultado el 27.12.2026).
4. QGIS User Guide, «QGIS File Formats»: el archivo QGZ es un archivo zip con los archivos QGS y QGD; QGD es una base de datos SQLite con los datos auxiliares del proyecto. <https://docs.qgis.org/4.4/en/docs/user_manual/appendices/qgis_file_formats.html> (consultado el 27.12.2026).
5. QGIS, código fuente del editor de la consola de Python, rama `release-4_4`, `python/console/console_editor.py`, funciones `runScriptCode` y `syntaxCheck`: un archivo vacío no se ejecuta (mensaje `Empty scripts cannot be run!`), un archivo con un error de sintaxis no se ejecuta, y uno sin guardar se ejecuta como copia temporal. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_editor.py> (consultado el 27.12.2026).
