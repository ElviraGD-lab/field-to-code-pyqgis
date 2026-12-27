---
title: "Instalamos QGIS 4.4 y encontramos Python dentro de él"
---

## Dónde lo dejamos

Acordamos qué construimos: la pregunta, tres usuarios, seis resultados. También acordamos cómo calculamos: la distancia desde la fachada del edificio hasta la línea del mapa, en metros, en el sistema de referencia de coordenadas EPSG:25830, cinco intervalos, cada uno con el límite inferior dentro del intervalo y el superior fuera. Y decidimos con qué seis reglas comprobaremos el resultado antes de calcular nada. Todo esto, de momento, son solo decisiones nuestras: todavía no hemos instalado programas ni escrito código, y aún no tenemos ningún archivo del proyecto.

## Qué queremos saber

Con esta lección empieza el trabajo delante del ordenador. Para no tropezar después, primero ponemos en orden el propio puesto de trabajo: instalamos la versión de QGIS que necesitamos, vemos por qué precisamente esa y encontramos dentro de QGIS el lenguaje Python, en el que escribiremos todo el código del libro.

Al terminar la lección tendremos abierto QGIS 4.4 y le habremos hecho, con código, las tres primeras preguntas: qué versión de QGIS está instalada, qué Python lleva dentro y dónde guarda QGIS nuestra configuración.

## Qué versión de QGIS instalar

La página de descarga de QGIS ofrece ahora dos versiones. Una, la 3.44.16, se llama versión de largo plazo (Long Term Release, LTR). La otra, la 4.4.0, es la más reciente [1]. Para elegir, hay que entender en qué se diferencian.

Las versiones nuevas de QGIS salen cada cuatro meses, y una de cada tres se declara de largo plazo: se mantiene y se corrige hasta que sale la siguiente de largo plazo [2]. Las empresas y las administraciones suelen instalar justamente la versión de largo plazo. No tiene que cambiar cada pocos meses, y sus errores se corrigen con versiones de corrección, sin funciones nuevas.

QGIS 4.4.0 salió el 20 de noviembre de 2026, y es la primera versión de largo plazo de la serie 4 [2]. De momento figura como versión nueva; al canal de largo plazo pasará el 26 de marzo de 2027, ya como 4.4.4, y hasta entonces en él sigue la 3.44 [2]. Mientras tanto, según el plan, salen las correcciones 4.4.1, 4.4.2 y 4.4.3, aproximadamente una al mes [2].

Nosotros instalamos la 4.4, y he aquí por qué. La serie 4 está construida sobre una versión nueva de la biblioteca Qt, con la que están dibujadas todas las ventanas de QGIS, y en ella ha cambiado parte de lo que ve el programador. El complemento que haremos al final del libro vivirá en QGIS 4. Y la 4.4 es la versión de la serie 4 que pasará a ser de largo plazo y que más tiempo seguirá instalada. Si ahora aprendiéramos con la 3.44, dentro de unos meses habría que volver a aprender.

También hay que hacer una salvedad honesta. La propia página de descarga recomienda todavía la 3.44 a quienes priorizan la estabilidad [1]. Para nosotros eso significa una cosa: en los primeros meses, en la 4.4 pueden aparecer errores que se corregirán en la 4.4.1 y siguientes. Si nos topamos con alguno, lo mostraremos.

## Cómo instalar QGIS 4.4

Todos los instaladores están en la página de descarga de QGIS [1]. Son distintos para cada sistema, pero el QGIS que queda instalado es el mismo.

**macOS:** descargamos el archivo `qgis_pr_final-4_4_0.dmg`, lo abrimos y arrastramos QGIS a la carpeta **Applications**. Los instaladores para macOS están firmados y verificados por Apple, así que el sistema los abre sin preguntas de más [1]. En nuestro ordenador (macOS, procesador Intel) fue así: en la carpeta **Applications** apareció `QGIS-final-4_4_0`.

**Windows:** hay dos maneras [1]. La más sencilla es el instalador `QGIS-OSGeo4W-4.4.0-1.msi`: descargarlo, ejecutarlo e ir pulsando **Next**. La segunda es el instalador en red `osgeo4w-setup.exe`: descarga las partes de QGIS una a una y es más adecuado para quien quiere tener varias versiones en el mismo ordenador y actualizarlas. El archivo MSI ya preparado no incluye las mallas adicionales para transformar coordenadas. Desde QGIS 3.20 solo sale la versión de 64 bits [1]. (según la documentación; no comprobado en nuestro ordenador)

**Linux:** QGIS se instala desde los paquetes de la propia distribución o desde los repositorios del proyecto QGIS; en la página de descarga hay instrucciones para Debian y Ubuntu, Fedora, openSUSE, Arch Linux y otras, además de un paquete Flatpak [1]. La versión de los paquetes estándar de la distribución suele ir con retraso, así que conviene comprobar que se instala precisamente la 4.4. (según la documentación; no comprobado en nuestro ordenador)

## Dos versiones en el mismo ordenador

Si en el ordenador ya hay otro QGIS, no hace falta desinstalarlo. En macOS cada versión se instala como una aplicación aparte en la carpeta **Applications**, así que dos versiones conviven sin problema; el nombre de la aplicación puede llevar el número de versión o no: en nuestro ordenador la 4.4 se llama `QGIS-final-4_4_0`, y la 3.44, simplemente `QGIS`. En Windows, el instalador en red de OSGeo4W permite tener varias versiones una junto a otra [1].

Eso sí, hay una cosa que conviene saber: dónde se guarda la configuración. De eso trata el apartado siguiente.

## El perfil: dónde guarda QGIS nuestra configuración

Todo lo que configuramos en QGIS —el idioma de la interfaz, los paneles, las conexiones a servicios web, los complementos instalados— QGIS no lo guarda dentro del programa, sino en una carpeta aparte que se llama perfil de usuario [3]. Puede haber varios perfiles: por ejemplo, uno para estudiar y otro para trabajar, cada uno con sus complementos. Si no hacemos nada, QGIS crea un perfil llamado `default`.

En nuestro macOS, los perfiles están en la carpeta `~/Library/Application Support/QGIS/`, y dentro de ella hay dos carpetas: `QGIS3` para las versiones de la serie 3 y `QGIS4` para la serie 4. De aquí sale una conclusión práctica: la 3.44 y la 4.4 no comparten configuración, mientras que todas las versiones de la serie 4 trabajan con los mismos perfiles. Es cómodo, pero si algún complemento solo funciona en una de las versiones, se verá igualmente en las dos.

No hace falta buscar esta carpeta a mano en cada sistema: QGIS mismo nos dice dónde está el perfil activo. Lo hacemos con código: será la tercera de nuestras primeras preguntas.

## Python dentro de QGIS

QGIS está escrito sobre todo en el lenguaje C++, pero lleva Python dentro. A través de Python funcionan la consola, el editor de scripts y casi todos los complementos: en C++ solo están escritos unos pocos de los que vienen incluidos, como Geometry Checker y Topology Checker [4]. Lo importante es que Python llega junto con QGIS: no hace falta instalarlo aparte, y mejor no instalarlo por ahora; si no, en el ordenador habrá dos Python distintos, y es fácil liarse con cuál de los dos se está ejecutando.

Hay dos sitios donde escribiremos código. La Python Console es una ventana en la que cada línea se ejecuta en cuanto pulsamos **Enter**. Es como una calculadora: sirve para preguntarle algo a QGIS y ver la respuesta enseguida. Y el editor de scripts, en el que el código se escribe en un archivo y se ejecuta entero. Hoy nos basta con la consola.

Abrimos QGIS 4.4 y en el menú elegimos **Plugins → Python Console**. En la parte inferior de la ventana aparece un panel con el indicador `>>>`. Es la señal de que la consola espera una orden.

## Las tres primeras preguntas

La primera pregunta es por la versión. Tecleamos la línea y pulsamos **Enter** (las respuestas de la consola en esta lección son las nuestras [5]):

```python
Qgis.version()
```

QGIS responde:

```
'4.4.0-Auckland'
```

Veamos qué hemos escrito. `Qgis` es el nombre con el que, dentro de QGIS, está guardado un conjunto de datos generales sobre el propio programa. La consola ya conoce este nombre: al abrirse, carga ella misma las partes principales de QGIS, así que no hay que añadir nada. El punto después del nombre significa «toma de él». `version` es lo que tomamos: la versión. Y los paréntesis `()` significan «ejecuta». Todo junto queda: «de Qgis, ejecuta version». La respuesta va entre comillas porque es texto: el número de versión y su nombre, Auckland.

La segunda pregunta: qué Python lleva QGIS dentro. Python guarda los datos sobre sí mismo en el módulo `sys`. Primero lo cargamos:

```python
import sys
```

No hay respuesta: la carga se hace en silencio, y la consola simplemente muestra un nuevo indicador `>>>`. Ahora, la pregunta:

```python
sys.version
```

A nosotros la respuesta nos empezó así:

```
'3.12.11 (main, Nov 18 2026, 16:24:39) ...
```

`import sys` significa «carga el módulo sys»; un módulo es un conjunto de herramientas ya hechas que está en Python y espera a que lo llamen. La consola de QGIS carga `sys` ella misma al abrirse, junto con las partes principales de QGIS, así que aquí la línea `import sys` no cambia nada [6]. La escribimos igualmente: en Python normal, fuera de QGIS, sin ella la línea siguiente daría un error, porque Python no conocería el nombre `sys`. `sys.version` significa: del módulo sys, toma version. Aquí no hay paréntesis, y no es una errata: `version` en `sys` no es una acción, sino simplemente un valor ya preparado que no hace falta ejecutar. Aprenderemos a distinguir acciones de valores cuando lleguemos a ellos con detalle. Por ahora basta con ver que el Python de nuestro QGIS es de la versión 3.12.

La tercera pregunta: dónde está el perfil.

```python
QgsApplication.qgisSettingsDirPath()
```

La respuesta es la ruta a la carpeta del perfil activo. En macOS tiene este aspecto, solo que en lugar de `<name>` estará el nombre de usuario:

```
'/Users/<name>/Library/Application Support/QGIS/QGIS4/profiles/default/'
```

`QgsApplication` es el propio programa QGIS mientras está en marcha. El prefijo `Qgs` aparece en los nombres de casi todas las partes de QGIS a las que se puede acceder desde el código. `qgisSettingsDirPath` significa en inglés «ruta a la carpeta de configuración de QGIS», y los paréntesis vuelven a decir «ejecuta».

Al final de la ruta está el nombre del perfil. Si no se ha creado ni renombrado ningún perfil, es `default`. Antes de él está la carpeta `profiles` dentro de `QGIS4`, de la que hablábamos más arriba. En cada sistema la ruta será distinta, y precisamente por eso se la preguntamos a QGIS en lugar de buscarla a mano.

## Dato curioso

La versión de QGIS no solo tiene un número y un nombre, sino también un número entero. Se lo pedimos:

```python
Qgis.versionInt()
```

A nosotros nos salió:

```
40400
```

En la versión 4.2.2 este número sería `40202`. El número se forma con el número de versión: dos cifras por cada parte, salvo la primera. ¿Para qué sirve un número así? Comparar los textos «4.10» y «4.4» de manera que la 4.10 resulte más nueva no es tan sencillo como parece, pero comparar 41000 y 40400 lo sabe hacer cualquiera. Por eso los complementos a los que les importa en qué versión de QGIS se ejecutan comprueban precisamente este número. El nombre de la versión también se puede obtener aparte: `Qgis.releaseName()` nos devolvió `'Auckland'`.

## Secretos del programador

La consola recuerda lo que hemos tecleado. La flecha hacia arriba del teclado recupera la línea anterior, y se puede corregir y ejecutar otra vez sin teclearla de nuevo.

En la consola no hace falta escribir `print` para ver la respuesta: ella misma muestra el resultado de la última expresión. En un archivo de script no será así; allí la respuesta hay que imprimirla de forma explícita. Conviene tenerlo presente cuando el código pase de la consola a un archivo.

Cuando en el libro o en un aviso de error haya que indicar la versión de QGIS, es mejor copiar la respuesta de `Qgis.version()` que escribirla de memoria. Así indicaremos también la versión en el informe de ejecución de LineReach.

## Términos nuevos

| Término | Qué es |
|---|---|
| LTR (Long Term Release) | versión de largo plazo: se mantiene y se corrige durante más tiempo; es la que se instala en las empresas |
| Latest Release | la versión más reciente |
| user profile | perfil de usuario: carpeta donde QGIS guarda la configuración y los complementos |
| Python Console | ventana de QGIS donde una línea de código se ejecuta al momento |
| `>>>` | indicador de la consola: espera una orden |
| `import` | cargar un módulo |
| module | módulo: conjunto de herramientas ya hechas que se carga por su nombre |
| `Qgis` | datos generales del programa QGIS: versión, nombre |
| `QgsApplication` | el propio programa QGIS en marcha |
| `Qgs` | prefijo de los nombres de las partes de QGIS accesibles desde el código |
| Qt | biblioteca sobre la que están construidas las ventanas de QGIS; la serie 4 ha pasado a su versión nueva |
| OSGeo4W | instalador de QGIS y de programas afines para Windows |

## Si algo falla

**`AttributeError: module 'qgis' has no attribute 'version'`.** Sale si tecleamos `qgis.version()` con minúscula. Python distingue mayúsculas y minúsculas, y para él `qgis` y `Qgis` son nombres distintos. La consola también conoce el nombre `qgis`, pero ese no tiene versión. Lo correcto es `Qgis.version()`.

**`NameError: name 'sys' is not defined`.** Así responde Python normal, fuera de QGIS, si tecleamos `sys.version` sin cargar el módulo. Python 3.12 y las versiones posteriores añaden a este mensaje una pista: `Did you forget to import 'sys'?` [7]. En la consola de QGIS este error no aparece: la consola carga `sys` ella misma. La regla es una: primero `import sys`, después `sys.version`.

**`AttributeError: type object 'Qgis' has no attribute 'Version'`.** Una errata en el nombre después del punto; aquí, la mayúscula de `Version`. Python dice que `Qgis` no tiene nada con ese nombre. La salida es la misma: revisar letra por letra. Al final del mensaje, Python mismo sugiere un nombre parecido: `Did you mean: 'version'?`.

**La versión no es la buena.** Si `Qgis.version()` responde `'3.44...'`, está abierto otro QGIS. Pasa cuando en el ordenador hay dos versiones y, por costumbre, hemos abierto la antigua.

## Sus datos

Aquí, los «datos propios» son su propio ordenador. Ejecute en la consola todas las órdenes de la lección, una por una —`Qgis.version()`, `import sys`, `sys.version`, `QgsApplication.qgisSettingsDirPath()` y `Qgis.versionInt()`— y anote las respuestas. Si el sistema es otro, las respuestas de `sys.version` y la ruta al perfil serán distintas, y es normal. Lo importante es que la versión de QGIS empiece por `4.4`. Y después abra la carpeta del perfil y mire qué contiene: nos servirá cuando instalemos complementos.

## Tres preguntas para pensar

1. ¿Por qué elegimos QGIS 4.4 si la página de descarga recomienda la 3.44 a quienes les importa la estabilidad?

:::{dropdown} Respuesta
Porque el libro enseña QGIS 4, y el complemento del final del libro funcionará en QGIS 4. Y la 4.4 es la versión de la serie 4 que el 26 de marzo de 2027 pasará al canal de versiones de largo plazo y que más tiempo seguirá instalada. Aprender con la 3.44 supondría tener que volver a aprender después. El precio de la elección son los posibles errores de los primeros meses, que se corregirán en la 4.4.1 y siguientes.
:::

2. ¿Para qué preguntarle a QGIS por código la ruta al perfil, si se puede encontrar en Finder o en el Explorador de archivos?

:::{dropdown} Respuesta
Porque en cada sistema y para cada usuario la ruta es distinta, y QGIS siempre sabe qué perfil está activo en ese momento. El código da la respuesta correcta en cualquier ordenador, y este mismo recurso nos servirá después en una herramienta que tiene que funcionar no solo en nuestro ordenador.
:::

3. ¿Por qué `Qgis.version()` lleva paréntesis y `sys.version` no?

:::{dropdown} Respuesta
`Qgis.version()` es una acción: QGIS la ejecuta y devuelve una respuesta, y los paréntesis significan precisamente «ejecuta». `sys.version` es un valor ya preparado que Python simplemente guarda; ahí no hay nada que ejecutar. Si ponemos paréntesis detrás de un valor, Python responde con un error.
:::

## Tres ejercicios

1. Ejecute `Qgis.versionInt()` en la consola de QGIS. ¿Qué número sale? ¿Cuál sería en la versión 4.2.2 y en la futura 4.6.0, y cuál de las tres versiones es la más nueva?

:::{dropdown} Respuesta
En la 4.4.0, `40400`. En la 4.2.2 sería `40202`: 40202 es menor que 40400, así que la 4.2.2 es más antigua. El número se forma con las partes de la versión: la primera parte se escribe tal cual, y cada una de las siguientes, con dos cifras. La 4.4.0 da 4, 04 y 00, juntos `40400`; la 4.2.2 da 4, 02 y 02, juntos `40202`. En la 4.6.0 debería salir `40600`, y es la más nueva de las tres.

```python
Qgis.versionInt()
```

```
40400
```
:::

2. Un edificio está a 37 metros de la línea. ¿En qué intervalo cae? ¿Y un edificio justo a 50 metros?

:::{dropdown} Respuesta
37 metros: intervalo 3 (de 25 a 50), porque 25 ≤ 37 < 50. Justo 50 metros: intervalo 4 (de 50 a 100); el límite inferior entra en el intervalo, así que 50 ya no es el tercero, sino el cuarto.
:::

3. ¿Cuál de los seis resultados de LineReach necesitan los bomberos y el 112, y por qué no se puede publicar tal cual?

:::{dropdown} Respuesta
Necesitan la capa de edificios residenciales: la distancia de cada uno a la línea, el intervalo, el número de viviendas, el tiempo de viaje y la clase de urgencia. No se puede publicar tal cual porque en ella se ve cada edificio. Esta capa se queda en manos de quien ejecuta la herramienta, y hacia fuera solo salen los totales por subáreas y la malla de zonas.
:::

## Notas y fuentes

1. QGIS, página de descarga (Download QGIS for your platform). <https://qgis.org/download/> (consultado el 02.12.2026).
2. QGIS, Road Map: plan de versiones. <https://qgis.org/resources/roadmap/> (consultado el 01.12.2026).
3. QGIS Python API, clase `QgsUserProfileManager`. <https://qgis.org/pyqgis/4.4/core/QgsUserProfileManager.html> (consultado el 05.12.2026).
4. QGIS, código fuente, rama `release-4_4`: los complementos en Python están en la carpeta `python/plugins`, y los complementos en C++, en la carpeta `src/plugins` (entre ellos `geometry_checker` y `topology`). <https://github.com/qgis/QGIS/tree/release-4_4> (consultado el 27.12.2026).
5. Las respuestas de la consola (`'4.4.0-Auckland'`, `'3.12.11 …'`, la ruta al perfil, `40400`) las obtuvimos el 02.12.2026 en la ventana de QGIS 4.4.0 (Python Console); macOS, procesador Intel. Las celdas añadidas después se ejecutaron allí mismo el 27.12.2026.
6. QGIS, código fuente de la consola de Python, rama `release-4_4`, `python/console/console_sci.py`, lista `_init_statements`: al abrirse, la consola carga `sys`, `os`, `Path`, `re`, `math` y las partes principales de QGIS. <https://github.com/qgis/QGIS/blob/release-4_4/python/console/console_sci.py> (consultado el 09.12.2026).
7. Python, «What's New In Python 3.12», apartado «Improved Error Messages»: el mensaje `NameError: name 'sys' is not defined. Did you forget to import 'sys'?`. <https://docs.python.org/3.12/whatsnew/3.12.html> (consultado el 27.12.2026).
