---
title: "Lección 1.1. Para quién es la herramienta y qué devuelve"
---

## Dónde lo dejamos


En el prólogo vimos el mismo cuadro en dos partes de 2018: el temporal rompe las líneas, los árboles y la nieve cortan las carreteras y la ayuda no puede llegar. No encontramos ninguna herramienta abierta que, para cualquier municipio, muestre qué casas están cerca de las líneas y cuánto se tarda en llegar hasta ellas.

Así que la construimos nosotros. Pero ¿por dónde empezamos?

## Qué queremos saber


Lo primero que apetece es abrir QGIS y ponerse a cargar datos. Pero así es fácil hacer bien todas las cuentas y responder a otra pregunta. Por eso esta lección es sin código.

La pregunta de la lección: **¿qué tiene que devolver la herramienta para que, con su resultado, una persona pueda tomar una decisión?**

La idea principal es sencilla: **primero decidimos quién va a usar el resultado y para qué, y solo después qué calculamos.**

Lo hacemos en este orden:

1. quién va a usar la herramienta;
2. qué recibe la herramienta;
3. qué devuelve;
4. qué hacemos con los datos privados.

¿Cómo sabremos si nos hemos equivocado?

- Si de algún resultado no podemos decir qué hará con él una persona, ese resultado sobra.
- Si a una persona le falta algo para decidir, es que se nos ha pasado.

Los ingenieros llaman a este documento **pliego de condiciones**. Es un acuerdo con nosotros mismos: qué construimos y cómo sabremos que lo hemos construido.

## Paso 1. Quién va a usar la herramienta


Pensamos a quién le hace falta la respuesta a nuestra pregunta. En un temporal de invierno en la montaña aparecen enseguida tres protagonistas.

1. **La distribuidora.** Es la responsable de las líneas: hace la poda y tala a lo largo de los trazados, planifica las inspecciones y decide adónde manda una brigada antes de un temporal. Piensa en líneas, no en casas. Necesita saber **qué tramos de línea revisar primero**.
2. **Los bomberos y el 112.** Si cae un conductor y empieza un incendio, casi siempre los primeros en llegar son los bomberos. Necesitan saber de antemano **qué casas están junto a las líneas y cuántos minutos se tarda en llegar a ellas**.
3. **El ayuntamiento.** Redacta el plan de emergencias. Necesita **ver todo el territorio**: en qué partes de él hay viviendas junto a las líneas y lejos de la ayuda.

La pregunta es la misma para todos, pero cada uno la mira de una manera.

**Así que el cálculo es uno, pero el resultado hace falta en tres niveles: los edificios uno a uno, los tramos de línea y el territorio.**

## Paso 2. Qué recibe la herramienta


Ahora pensamos qué necesita la herramienta para calcular la respuesta. Vamos a recorrer nuestra pregunta palabra a palabra.

- «Qué casas…»: hacen falta los **edificios residenciales** y el número de viviendas de cada uno.
- «…están cerca de las líneas…»: hacen falta las **líneas eléctricas**. Por defecto, datos abiertos. Pero la distribuidora puede tener su propia capa, más precisa, y la herramienta tiene que aceptarla.
- «…en este municipio…»: hace falta el **límite del municipio**.
- «…cuánto tarda la ayuda…»: hacen falta los **parques de bomberos** y las **carreteras**. Y además una **velocidad** para cada tipo de carretera: un camión de bomberos no va igual por una autovía que por una carretera de montaña.
- «…qué revisar primero…»: hace falta una **regla** para pasar de la distancia y el tiempo a la urgencia.

Aquí hay una regla importante. **Todo lo que depende del lugar, la herramienta lo recibe de nosotros; no lo guarda dentro del código.** ¿Por qué?

Imaginemos que escribimos en el código una velocidad que vale para las carreteras de montaña de Lena. Luego alguien ejecuta la herramienta en un municipio llano. El código calcula en silencio con la misma velocidad, y el tiempo sale mal. El programa no muestra ningún error. Si, en cambio, la velocidad está en un archivo de configuración aparte, se ve y se cambia fácilmente.

**Así que en el código no puede quedar nada que solo valga para Lena.**

## Paso 3. Qué devuelve la herramienta


Volvemos a los tres usuarios y decidimos qué recibe cada uno. Y comprobamos ya cada resultado: ¿qué hará con él una persona?

1. **Capa de edificios residenciales.** Para cada edificio: la distancia a la línea más cercana, el número de viviendas, el tiempo de viaje de los bomberos y la clase de urgencia.

   *Quién la usa:* los bomberos y el 112, que ven qué casas junto a las líneas están más lejos de la ayuda.
2. **Capa de tramos de línea.** Dividimos las líneas en tramos de la misma longitud. Para cada tramo: cuántas viviendas hay cerca, cuánto se tarda en llegar a la casa más lejana y la clase de urgencia.

   *Quién la usa:* la distribuidora, que decide por qué tramo empezar la revisión y la poda y tala.
3. **Tabla por subáreas.** El municipio se divide en partes: parroquias, distritos, secciones censales. La herramienta acepta cualquier capa de este tipo y calcula el total de cada parte.

   *Quién la usa:* el ayuntamiento, que ve en qué partes del territorio hay viviendas junto a las líneas.
4. **Mapa de zonas.** Es una malla de celdas iguales, sin casas individuales.

   *Quién lo usa:* el ayuntamiento y todo el que necesite ver el cuadro completo sin que se puedan mostrar casas concretas.
5. **Mapa de completitud de los datos de líneas.** Dónde podemos fiarnos de los datos abiertos sobre las líneas y dónde tienen huecos.

   *Quién lo usa:* todos. Que en algún sitio no haya una línea en los datos no quiere decir que no la haya en la realidad.
6. **Informe de ejecución.** Qué datos recibió la herramienta, de qué fecha eran y qué versión de la herramienta hizo el cálculo.

   *Quién lo usa:* todo el que quiera comprobar o repetir el cálculo.

Cada resultado le hace falta a alguien; no sobra ninguno.

## Paso 4. Qué hacemos con los datos privados


La capa de edificios muestra casas concretas. Es información privada, y no se puede subir a internet sin más.

Por eso acordamos lo siguiente:

- la capa con cada casa se queda en manos de quien ejecuta la herramienta;
- en lo que se publique, solo habrá totales por subáreas;
- si detrás de una cifra hay solo unas pocas casas, la ocultamos: con ella se podría identificar una casa concreta.

## Qué ha salido


Lo comparamos con lo que queríamos saber. Tenemos la primera mitad del pliego de condiciones:

- **tres usuarios** y lo que necesita cada uno;
- **lo que recibe la herramienta:** el límite, las líneas, los edificios, las carreteras, los parques de bomberos, las velocidades y la regla de urgencia;
- **seis resultados**, y cada uno tiene a alguien que lo usa;
- **una regla para los datos privados.**

La comprobación de «sobra o falta» se cumple: cada resultado tiene un usuario.

Pero en el pliego hay muchas palabras que todavía no hemos definido. ¿Qué significa «cerca de la línea»? ¿Cómo sabemos cuántas personas viven en una casa? ¿Cómo calculamos el tiempo de viaje? ¿Cómo pasamos de la distancia y el tiempo a la urgencia? De momento son solo palabras, y un ordenador no puede calcularlas.

## Tus datos


Para otro municipio harán falta:

- el límite del municipio;
- la capa de líneas: datos abiertos o una propia;
- la capa de edificios residenciales con el número de viviendas. En España la da el Catastro, que es común a todo el país salvo Navarra y País Vasco, que tienen sus propios catastros [1];
- la tabla de parques de bomberos: dónde están y en qué horario trabajan;
- la capa de las partes del municipio para las que queremos totales, cualquiera que sea.

De momento no hace falta descargar nada. Basta con averiguar si existen estos datos para nuestro territorio y dónde están.

## Resumen


**Conceptos nuevos**

- **Pliego de condiciones:** el acuerdo sobre para quién construimos la herramienta, qué recibe, qué devuelve y cómo comprobaremos el resultado. *Ejemplo:* los tres usuarios y los seis resultados de esta lección.
- **Vivienda:** un piso o una casa independiente donde puede vivir una familia. *Ejemplo:* en un edificio de seis pisos hay seis viviendas.
- **Tramo de línea:** un trozo de línea de longitud fija para el que calculamos un total. *Ejemplo:* un tramo con viviendas cerca al que se tarda mucho en llegar.
- **Subárea:** cualquier parte del municipio para la que queremos un total. *Ejemplo:* una parroquia de Asturias.
- **Informe de ejecución:** el registro de con qué datos y con qué versión de la herramienta se ha hecho el cálculo.

**Lo esencial**

- Primero el pliego, después el código.
- Un cálculo, tres niveles de resultado: edificios, tramos de línea y territorio.
- Todo lo que depende del lugar, la herramienta lo recibe de nosotros; no lo guarda en el código.
- Cada resultado tiene que tener a alguien que lo use.
- En lo que se publique, solo totales por subáreas.

## Preguntas para un ingeniero

1. **¿Por qué no escribimos la velocidad del camión de bomberos directamente en el código, aunque para Lena ya la conozcamos?**

:::{dropdown} Respuesta
En otro municipio la velocidad puede ser otra. Si está escrita en el código, la herramienta calculará en silencio un tiempo equivocado y no mostrará ningún error. Si la velocidad está en un archivo de configuración, se ve y se cambia fácilmente.
:::

2. **La distribuidora pide una sola lista de casas ordenada por distancia a la línea. ¿Qué le faltará?**

:::{dropdown} Respuesta
La distribuidora planifica su trabajo por tramos de línea, no por casas. Y necesita el tiempo de viaje: una casa junto a una línea cerca de un parque de bomberos es menos urgente que la misma casa a una hora de camino. Por eso, para la distribuidora hacemos una capa de tramos con su clase de urgencia.
:::

3. **¿Para qué sirve el informe de ejecución, si el resultado ya está en nuestro disco?**

:::{dropdown} Respuesta
Los datos cambian: el Catastro se actualiza y los mapas se completan. Dentro de seis meses, la misma ejecución puede dar otras cifras. El informe muestra con qué datos y con qué versión de la herramienta calculamos. Sin él, el resultado no se puede ni repetir ni comprobar.
:::

## Ejercicios

1. **Recordar.** ¿Quiénes son los tres usuarios de la herramienta y qué necesita cada uno? [Solución](#es-sol-1-1-1)

2. **Completar.** Faltan unas palabras: «Todo lo que depende del lugar, la herramienta lo recibe ______; no lo guarda ______». [Solución](#es-sol-1-1-2)

3. **Recordar: los dos partes de 2018.** ¿Qué dos cosas pasaban en los dos? [Solución](#es-sol-1-1-3)

## La pregunta que queda abierta


Hemos escrito muchas veces «cerca de la línea». Pero cerca, ¿cuántos metros son? ¿Desde dónde medimos la distancia: desde la fachada de la casa o desde su centro? ¿Y podemos fiarnos del sitio donde la línea está dibujada en el mapa?

## Notas y fuentes


1. Dirección General del Catastro, servicio INSPIRE Buildings: edificios con su uso, su número de viviendas y su año de construcción. Navarra y País Vasco llevan sus propios catastros. <https://www.catastro.hacienda.gob.es/webinspire/index.html>
