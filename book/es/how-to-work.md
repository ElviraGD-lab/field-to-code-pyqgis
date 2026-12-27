---
title: "Cómo trabajar con este libro"
---

## Qué es este libro

No es un manual de Python ni una guía de referencia de QGIS, sino el diario de trabajo de un proyecto. En él construimos una herramienta para QGIS y, por el camino, aprendemos justo lo que hace falta para ello. De ahí el orden poco habitual: primero la tarea, es decir, qué necesitamos hacer ahora; después la herramienta con la que se hace; y solo al final el código.

Puede limitarse a leer el libro, pero le dará mucho más si avanza a nuestro lado y hace lo mismo en su propio municipio. Así, al final no le quedará un cuaderno de apuntes, sino su propia herramienta funcionando y su propio resultado.

## Qué se puede aprender aquí

Ante todo, la base del lenguaje Python: números y texto, listas y diccionarios, condiciones y bucles, funciones, errores, archivos, módulos y clases. No necesita experiencia en programación: todo empieza en la primera línea. En esta base se apoya todo lo demás del libro, así que aquí la recorremos sin prisa y con detalle.

Después, cómo está hecho QGIS por dentro. Todo lo que suele hacer con el ratón —abrir una capa, ver la tabla, construir un buffer, componer un mapa— se puede hacer con un comando. Lo más importante aquí no es memorizar comandos, sino entender de qué partes consta el programa, cómo encontrar el comando que hace falta y cómo leer su descripción. Así, lo que olvide siempre podrá volver a encontrarlo.

Y, por último, cómo llevar un cálculo hasta una herramienta que pueda usar otra persona. Primero es un script, luego un algoritmo en el panel Processing y, al final, un complemento en el catálogo de QGIS, con pruebas, configuración y descripción. Por el camino aparecen git, la revisión del código y otros hábitos sin los que no se trabaja en una empresa.

Hay una cuarta cosa, aunque cuesta nombrarla con una sola palabra. Hacemos todo el tiempo lo mismo: dividimos la tarea en pasos, damos nombre a los datos, comprobamos el resultado por una segunda vía y anotamos de qué nos podemos fiar y de qué no. Al terminar el libro esto se ha vuelto costumbre y, probablemente, es lo más útil que puede sacar de él.

## Qué no habrá aquí

QGIS desde el principio: damos por hecho que ya conoce la capa, la tabla de atributos y el sistema de referencia de coordenadas.

Todo Python y todo QGIS. Del lenguaje tomamos una base sólida; de QGIS, lo que necesita nuestra herramienta. Lo que la herramienta no necesita no está en el libro, aunque sea interesante.

Y tampoco será fácil. A nadie le sale el código a la primera. A cambio, cada error que aparezca por el camino está analizado en el libro: qué ha escrito el programa, qué significa y qué hacer con ello.

## Qué hay que saber de antemano

Trabajar en QGIS con el ratón: cargar una capa, abrir la tabla de atributos, seleccionar entidades, lanzar una herramienta desde el panel Processing. Entender qué es un sistema de referencia de coordenadas y por qué una superficie no se puede calcular en grados.

Leer en inglés los nombres de los menús y los mensajes breves del programa. El código, los comandos y los nombres de los botones están en inglés en el libro, porque así aparecen en el propio programa y en la documentación, y así es más fácil buscar ayuda.

No necesita saber escribir código: por ahí empezamos.

## Qué hará falta

Un ordenador con macOS, Windows o Linux y conexión a internet: los datos los tomamos de servicios web abiertos.

Un solo programa: QGIS, versión 4.4 o posterior. Es gratuito y ya lleva Python dentro, así que no tiene que instalarlo aparte. Cómo instalar QGIS en cada uno de los tres sistemas se explica al principio del libro, antes de la primera línea de código.

Más adelante harán falta otros dos programas gratuitos: un editor de código, cuando empecemos a escribir los documentos del proyecto, y git, cuando el script empiece a convertirse en herramienta. También los instalamos en el momento en que hacen falta, no antes.

Nosotros trabajamos en macOS. Donde en Windows o en Linux algo se hace de otra manera, se dice en ese mismo lugar. Si en otro sistema no hemos ejecutado la acción nosotros mismos, sino que la hemos tomado de la documentación, también queda indicado.

Los datos del libro son españoles: límites, líneas, catastro, carreteras. Con ellos puede recorrer todo el camino en cualquier municipio de España. En otro país necesitará fuentes propias para esas mismas capas; la herramienta, en cambio, no depende del país, porque recibe las capas como entrada.

## Cómo está organizada una lección

Cada lección trata un solo tema, desarrollado hasta el final, y todo lo que hace falta para él se dice en la propia lección, aunque ya se haya hablado de ello antes. El nombre de cada comando y su significado se repiten cada vez que el comando aparece. Está hecho a propósito: el código no se aprende a la primera, sino a la décima.

El orden de los apartados es el mismo en todas las lecciones, para que sea fácil orientarse en ellas. La lección empieza por dónde lo dejamos —qué hay ya en el disco y qué pregunta sigue abierta— y por lo que queremos saber y para qué le sirve a la herramienta. Después viene la explicación en sí: qué datos tomamos, qué escribimos, qué significa cada línea y qué debe salir al ejecutarla.

Tras la explicación vienen varios apartados breves. En «Dato curioso», algo llamativo sobre el tema de la lección. En «Secretos del programador», recursos que ahorran tiempo. En «Términos nuevos», todas las palabras nuevas de la lección en una sola tabla. En «Si algo falla», lo que más a menudo se rompe justo aquí y qué hacer con ello. Y en «Sus datos» se dice qué tiene que sustituir para hacer lo mismo en su municipio y qué le debe salir.

Al final, tres preguntas para pensar y tres ejercicios con código: uno sobre el tema de la lección y dos sobre temas anteriores, para que no se olviden. Las respuestas están ocultas tras un botón. Lo último es la lista de fuentes, donde se indica de dónde sale cada cifra y cada dato.

## Cómo aprender para que se quede

Es mejor escribir el código a mano que copiarlo. Es más lento, pero precisamente por eso funciona: las manos recuerdan lo que los ojos pasan por alto. Una errata no es un fracaso, sino parte de la lección: con ella se aprende a leer los mensajes de error.

Vale la pena ejecutar cada línea y mirar qué ha salido, y después cambiar algo en ella y ejecutarla otra vez: otro número, otro nombre. Es la forma más rápida de entender de qué se encarga cada palabra.

Responda primero usted a las preguntas y a los ejercicios, aunque la respuesta le quede incompleta, y solo después abra el botón. No se salte los ejercicios sobre temas anteriores: son justamente el repaso sin el cual todo se olvida en una semana.

Haga lo mismo con sus propios datos. Un ejemplo ajeno se entiende mientras se mira; el propio obliga a pensar, y es entonces cuando suelen surgir las preguntas de verdad.

Y no conviene seguir adelante hasta que haya salido lo que tenía que salir: el paso siguiente casi siempre se apoya en el anterior.

## Qué archivos se pueden usar

Todo está abierto y todo se puede usar.

En el repositorio del libro, en la carpeta `code/`, está el archivo de referencia de cada lección con código: `code/chNN/NN_MM_name.py`, donde `NN` es el número del capítulo y `MM` el número de la lección. Cada uno de estos archivos lo hemos ejecutado en QGIS antes de publicarlo, y la salida que se muestra en la lección es la de esa misma ejecución. Los archivos aparecen junto con las lecciones. Sirven para cotejar cuando su resultado no coincide con el nuestro, pero teclear el código uno mismo sigue siendo más provechoso.

En el mismo repositorio, en la carpeta `data/`, están los datos en los que se apoyan las lecciones, con la descripción de cada archivo: de dónde viene, en qué condiciones se puede usar y cómo leerlo. Aquí están los datos que no se publican en abierto, como la tabla del 112: aunque su fuente se cierre, las lecciones que se apoyan en ellos se pueden repetir. Las capas abiertas (OpenStreetMap, BTN, catastro) las descargamos en las propias lecciones, de quienes las mantienen.

La herramienta tiene su propio repositorio, `linereach`. En él están los mismos documentos y archivos de configuración que, a lo largo del libro, escribimos en nuestra carpeta de la herramienta: el pliego de condiciones, los supuestos, el registro de datos con sus licencias, las reglas de comprobación y los archivos de configuración, y, a medida que avanza el trabajo, el propio código. Igual que los archivos de referencia de las lecciones, sirven para comparar; nuestros propios documentos y configuración los escribimos nosotros.

El código de las lecciones se publica con licencia Apache 2.0: se puede usar, modificar e incluir en un trabajo propio, también comercial. El código de la herramienta, con licencia GPL, versión 2 o posterior, como el propio QGIS: también se puede usar y modificar, incluso en trabajo comercial, y una versión modificada que se distribuya debe mantener la misma licencia. El texto y las figuras, con CC BY 4.0: también se pueden usar y transformar, siempre que se cite la autoría. Los datos tienen sus propias licencias, anotadas en el registro de datos de la herramienta, y son las que hay que vigilar con más cuidado, sobre todo si el resultado se publica.

## Si aparece un error

El libro se escribe a medida que avanza el trabajo, así que tendrá errores, y tenemos mucho interés en conocerlos.

Puede comunicar un error en el repositorio del libro abriendo un issue. Nos ayuda que escriba cuatro cosas: en qué página y en qué idioma; qué está mal exactamente —una frase, una cifra o una línea de código—; cómo debería ser, si lo sabe; y, si el código no se ejecuta, el propio código, el texto completo del error de la Python Console, su sistema operativo y su versión de QGIS. La versión la muestra la ventana **About**: en Windows y Linux es **Help → About**; en macOS, **QGIS → About QGIS**. Y lo más exacto es la respuesta de `Qgis.version()` en la Python Console.

Las correcciones las aceptamos mediante issue, no mediante pull request. El motivo es sencillo: las páginas en los tres idiomas tienen que seguir siendo iguales. El texto ruso es el original, y cada corrección la hacemos a la vez en los tres idiomas; si se corrige solo una página, dejan de coincidir.

Las preguntas y las ideas también se pueden escribir ahí.

## Enlaces

1. Repositorio del libro y archivos de referencia de las lecciones: <https://github.com/ElviraGD-lab/field-to-code-pyqgis>
2. Comunicar un error: <https://github.com/ElviraGD-lab/field-to-code-pyqgis/issues/new>
3. Repositorio de la herramienta LineReach: <https://github.com/ElviraGD-lab/linereach>
4. QGIS, página de descarga: <https://qgis.org/download/> (consultado el 27.12.2026).
5. Licencia Apache 2.0: <https://www.apache.org/licenses/LICENSE-2.0> (consultado el 27.12.2026).
6. Licencia CC BY 4.0: <https://creativecommons.org/licenses/by/4.0/> (consultado el 27.12.2026).
7. Licencia GPL, versión 2 o posterior (GPL-2.0-or-later), texto en la página de SPDX: <https://spdx.org/licenses/GPL-2.0-or-later.html> (consultado el 15.12.2026).
8. QGIS User Guide, «QGIS GUI», apartados sobre el menú **Help** y sobre el menú **QGIS** de macOS: la opción **About**. <https://docs.qgis.org/4.4/en/docs/user_manual/introduction/qgis_gui.html> (consultado el 27.12.2026).
