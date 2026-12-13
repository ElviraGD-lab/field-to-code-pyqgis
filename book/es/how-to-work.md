---
title: "Cómo trabajar con este libro"
---

## Qué es este libro

No es un manual de Python ni una guía de referencia de QGIS, sino el diario de trabajo de un proyecto. En él construimos una herramienta para QGIS y, por el camino, aprendemos justo lo que hace falta para ello. De ahí el orden poco habitual: primero la tarea, es decir, qué necesitamos hacer ahora; después la herramienta con la que se hace; y solo al final el código.

Puedes limitarte a leer el libro, pero te dará mucho más si avanzas a nuestro lado y haces lo mismo en tu propio municipio. Así, al final no te quedará un cuaderno de apuntes, sino tu propia herramienta funcionando y tu propio resultado.

## Qué se puede aprender aquí

Ante todo, la base del lenguaje Python: números y texto, listas y diccionarios, condiciones y bucles, funciones, errores, archivos, módulos y clases. No necesitas experiencia en programación: todo empieza en la primera línea. En esta base se apoyan también los demás libros de la serie que llevan código, así que aquí la recorremos sin prisa y con detalle.

Después, cómo está hecho QGIS por dentro. Todo lo que sueles hacer con el ratón —abrir una capa, ver la tabla, construir un buffer, componer un mapa— se puede hacer con un comando. Lo más importante aquí no es memorizar comandos, sino entender de qué partes consta el programa, cómo encontrar el comando que hace falta y cómo leer su descripción. Así, lo que olvides siempre podrás volver a encontrarlo.

Y, por último, cómo llevar un cálculo hasta una herramienta que pueda usar otra persona. Primero es un script, luego un algoritmo en el panel Processing y, al final, un complemento en el catálogo de QGIS, con pruebas, configuración y descripción. Por el camino aparecen git, la revisión del código y otros hábitos sin los que no se trabaja en una empresa.

Hay una cuarta cosa, aunque cuesta nombrarla con una sola palabra. Hacemos todo el tiempo lo mismo: dividimos la tarea en pasos, damos nombre a los datos, comprobamos el resultado por una segunda vía y anotamos de qué nos podemos fiar y de qué no. Al terminar el libro esto se ha vuelto costumbre y, probablemente, es lo más útil que puedes sacar de él.

## Qué no habrá aquí

QGIS desde el principio: damos por hecho que ya conoces la capa, la tabla de atributos y el sistema de referencia de coordenadas.

Todo Python y todo QGIS. Del lenguaje tomamos una base sólida; de QGIS, lo que necesita nuestra herramienta. Lo que la herramienta no necesita no está en el libro, aunque sea interesante.

Lo que tratan otros libros de la serie. Cuando necesitemos una muestra aleatoria para una comprobación, la aplicaremos y remitiremos a *Spatial Statistics from Scratch*; las consultas a una base de datos son cosa de *Spatial SQL from Scratch*; cómo están hechas las propias líneas, de *Power Lines from Scratch*.

Y tampoco habrá facilidad. A nadie le sale el código a la primera. A cambio, cada error que te encuentres por el camino está analizado en el libro: qué ha escrito el programa, qué significa y qué hacer con ello.

## Qué hay que saber de antemano

Trabajar en QGIS con el ratón: cargar una capa, abrir la tabla de atributos, seleccionar objetos, lanzar una herramienta desde el panel Processing. Entender qué es un sistema de referencia de coordenadas y por qué una superficie no se puede calcular en grados.

Leer en inglés los nombres de los menús y los mensajes breves del programa. El código, los comandos y los nombres de los botones están en inglés en el libro, porque así aparecen en el propio programa y en la documentación, y así es más fácil buscar ayuda.

No necesitas saber escribir código: por ahí empezamos.

## Qué hará falta

Un ordenador con macOS, Windows o Linux y conexión a internet: los datos los tomamos de servicios web abiertos.

Un solo programa: QGIS, versión 4.4 o posterior. Es gratuito y ya lleva Python dentro, así que no tienes que instalarlo aparte. Cómo instalar QGIS en cada uno de los tres sistemas se explica al principio del libro, antes de la primera línea de código.

Más adelante harán falta otros dos programas gratuitos: un editor de código, cuando empecemos a escribir los documentos del proyecto, y git, cuando el script empiece a convertirse en herramienta. También los instalamos en el momento en que hacen falta, no antes.

Nosotros trabajamos en macOS. Donde en Windows o en Linux algo se hace de otra manera, se dice en ese mismo lugar. Si en otro sistema no hemos ejecutado la acción nosotros mismos, sino que la hemos tomado de la documentación, también queda indicado.

Los datos del libro son españoles: límites, líneas, catastro, carreteras. Con ellos puedes recorrer todo el camino en cualquier municipio de España. En otro país necesitarás fuentes propias para esas mismas capas; la herramienta, en cambio, no depende del país, porque recibe las capas como entrada.

## Cómo está organizada una lección

Cada lección trata un solo tema, desarrollado hasta el final, y todo lo que hace falta para él se dice en la propia lección, aunque ya se haya hablado de ello antes. El nombre de cada comando y su significado se repiten cada vez que el comando aparece. Está hecho a propósito: el código no se aprende a la primera, sino a la décima.

El orden de los apartados es el mismo en todas las lecciones, para que te orientes en ellas con facilidad. La lección empieza por dónde lo dejamos —qué hay ya en el disco y qué pregunta sigue abierta— y por lo que queremos saber y para qué le sirve a la herramienta. Después viene la explicación en sí: qué datos tomamos, qué escribimos, qué significa cada línea y qué debe salir al ejecutarla.

Tras la explicación vienen varios apartados breves. En «Dato curioso», algo llamativo sobre el tema de la lección. En «Secretos del programador», recursos que ahorran tiempo. En «Términos nuevos», todas las palabras nuevas de la lección en una sola tabla. En «Si algo falla», lo que más a menudo se rompe justo aquí y qué hacer con ello. Y en «Tus datos» se dice qué tienes que sustituir para hacer lo mismo en tu municipio y qué te debe salir.

Al final, tres preguntas para pensar y tres ejercicios con código: uno sobre el tema de la lección y dos sobre temas anteriores, para que no se olviden. Las respuestas están ocultas tras un botón. Lo último es la lista de fuentes, donde se indica de dónde sale cada cifra y cada dato.

## Cómo aprender para que se quede

Escribe el código a mano en vez de copiarlo. Es más lento, pero precisamente por eso funciona: las manos recuerdan lo que los ojos pasan por alto. Una errata no es un fracaso, sino parte de la lección: con ella aprendes a leer los mensajes de error.

Vale la pena que ejecutes cada línea y mires qué ha salido, y que después cambies algo en ella y la ejecutes otra vez: otro número, otro nombre. Es la forma más rápida de entender de qué se encarga cada palabra.

Responde primero tú a las preguntas y a los ejercicios, aunque la respuesta te quede incompleta, y solo después abre el botón. No te saltes los ejercicios sobre temas anteriores: son justamente el repaso sin el cual todo se olvida en una semana.

Haz lo mismo con tus propios datos. Un ejemplo ajeno se entiende mientras lo miras; el tuyo te obliga a pensar, y es entonces cuando suelen surgir las preguntas de verdad.

Y no conviene que sigas adelante hasta que te haya salido lo que tenía que salir: el paso siguiente casi siempre se apoya en el anterior.

## Qué archivos se pueden usar

Todo está abierto y puedes usarlo todo.

En el repositorio del libro, en la carpeta `code/`, está el archivo de referencia de cada lección con código: `code/chNN/NN_MM_name.py`, donde `NN` es el número del capítulo y `MM` el número de la lección. Cada uno de estos archivos lo hemos ejecutado en QGIS antes de publicarlo, y la salida que se muestra en la lección es la de esa misma ejecución. Los archivos aparecen junto con las lecciones. Sirven para cotejar cuando tu resultado no coincide con el nuestro, pero teclear el código tú mismo sigue siendo más provechoso.

En el mismo repositorio, en la carpeta `data/`, están los datos en los que se apoyan las lecciones, con la descripción de cada archivo: de dónde viene, en qué condiciones se puede usar y cómo leerlo. Aquí están los datos que no se publican en abierto, como la tabla del 112: aunque su fuente se cierre, las lecciones que se apoyan en ellos se pueden repetir. Las capas abiertas (OpenStreetMap, BTN, catastro) las descargamos en las propias lecciones, de quienes las mantienen.

La herramienta tiene su propio repositorio, `linereach`. En él están los mismos documentos y archivos de configuración que, a lo largo del libro, escribimos en nuestra carpeta de la herramienta: el pliego de condiciones, los supuestos, el registro de datos con sus licencias, las reglas de comprobación y los archivos de configuración, y, a medida que avanza el trabajo, el propio código. Igual que los archivos de referencia de las lecciones, sirven para comparar; nuestros propios documentos y configuración los escribimos nosotros.

El código de las lecciones se publica con licencia Apache 2.0: puedes usarlo, modificarlo e incluirlo en tu propio trabajo, también comercial. El código de la herramienta, con licencia GPL, versión 2 o posterior, como el propio QGIS: también puedes usarlo y modificarlo, incluso en trabajo comercial, y una versión modificada que distribuyas debe mantener la misma licencia. El texto y las figuras, con CC BY 4.0: también puedes usarlos y transformarlos, siempre que cites la autoría. Los datos tienen sus propias licencias, anotadas en el registro de datos de la herramienta, y son las que hay que vigilar con más cuidado, sobre todo si el resultado se publica.

## Si aparece un error

El libro se escribe a medida que avanza el trabajo, así que tendrá errores, y tenemos mucho interés en conocerlos.

Puedes comunicar un error en el repositorio del libro abriendo un issue. Nos ayuda que escribas cuatro cosas: en qué página y en qué idioma; qué está mal exactamente —una frase, una cifra o una línea de código—; cómo debería ser, si lo sabes; y, si el código no se ejecuta, el propio código, el texto completo del error de la Python Console, tu sistema operativo y tu versión de QGIS (**Help → About**).

Las correcciones las aceptamos mediante issue, no mediante pull request. El motivo es sencillo: las páginas en español y en inglés salen de un mismo texto de origen. Si se corrige el texto de origen, las dos páginas siguen siendo iguales; si se corrige solo una, se separan.

Tus preguntas e ideas también puedes escribirlas ahí.

## Enlaces

1. Repositorio del libro y archivos de referencia de las lecciones: <https://github.com/ElviraGD-lab/field-to-code-pyqgis>
2. Comunicar un error: <https://github.com/ElviraGD-lab/field-to-code-pyqgis/issues/new>
3. Repositorio de la herramienta LineReach: <https://github.com/ElviraGD-lab/linereach>
4. QGIS, página de descarga: <https://qgis.org/download/>
5. Licencia Apache 2.0: <https://www.apache.org/licenses/LICENSE-2.0>
6. Licencia CC BY 4.0: <https://creativecommons.org/licenses/by/4.0/>
7. Licencia GPL, versión 2: <https://www.gnu.org/licenses/old-licenses/gpl-2.0.html>
