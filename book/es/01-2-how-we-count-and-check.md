---
title: "Lección 1.2. Cómo calculamos y cómo lo comprobamos"
---

## Dónde lo dejamos


Ya hemos decidido para quién construimos la herramienta, qué recibe y qué devuelve. Pero en el pliego quedaron palabras que no hemos definido: «cerca de la línea», «cuánta gente», «cuánto se tarda», «qué revisar primero». Un ordenador no puede calcular palabras.

## Qué queremos saber


La pregunta de la lección: **¿cómo convertimos cada una de esas palabras en algo que se pueda medir, y cómo comprobamos después que podemos fiarnos del resultado?**

La idea principal: **toda medición tiene un error, y decimos de antemano hacia qué lado empuja el resultado.** Así, quien usa la herramienta sabe de qué puede fiarse.

Lo hacemos en este orden:

1. qué significa «cerca de la línea»;
2. cuánta gente vive cerca;
3. cuánto tarda la ayuda y por dónde empezar la revisión;
4. cómo vamos a comprobar el resultado.

¿Cómo sabremos si nos hemos equivocado? Si de alguna palabra no podemos decir con qué datos y de qué manera la obtendremos, el pliego no está listo.

Esta lección es sin código, pero con un cálculo: en el primer paso calcularemos la distancia que fija la norma.

## Datos de partida


Todas las cifras salen de un solo documento: la guía de aplicación de la norma ITC-LAT 07 [1].

| Magnitud | Símbolo | Valor | Dónde está en el documento |
|---|---|---|---|
| Distancia adicional a los edificios | D_add | 3,3 m | apartado 5.12.2 |
| Distancia mínima admisible | D_min | 5 m | apartado 5.12.2 |
| Distancia eléctrica para una línea de 20 kV | D_el | 0,22 m | tabla 15 |
| Distancia eléctrica para una línea de 220 kV | D_el | 1,70 m | tabla 15 |
| Distancia eléctrica para una línea de 400 kV | D_el | 2,80 m | tabla 15 |

## Paso 1. Qué significa «cerca de la línea»


Empezamos por lo que dice la norma. Prohíbe construir edificios en la franja que queda bajo los conductores y, además, a cierta distancia a cada lado de ella. Esa distancia se calcula así:

**D = D_add + D_el, pero no menos de D_min**

- **D** es la distancia al conductor exterior por debajo de la cual no debe haber edificios, en metros;
- **D_add** es la distancia adicional, igual para todas las líneas: 3,3 m;
- **D_el** es la distancia eléctrica: cuanto mayor es la tensión de la línea, mayor es;
- **D_min** es el valor mínimo: 5 m.

¿Qué pasa físicamente? Cuanto mayor es la tensión, desde más lejos puede saltar una descarga desde el conductor. Por eso una línea de más tensión necesita más distancia.

Esperamos que en una línea de 400 kV la distancia salga mucho mayor que en una de 20 kV. Vamos a comprobarlo.

| Línea | D_add + D_el | Comparamos con 5 m | D |
|---|---|---|---|
| 20 kV | 3,3 + 0,22 = 3,52 m | menor que 5 | **5 m** |
| 220 kV | 3,3 + 1,70 = 5,00 m | igual a 5 | **5 m** |
| 400 kV | 3,3 + 2,80 = 6,10 m | mayor que 5 | **6,1 m** |

Lo comprobamos de una segunda manera. La fórmula solo da más de 5 m cuando D_el es mayor que 5 − 3,3 = 1,7 m. En nuestra tabla solo hay un valor así: los 2,80 m de la línea de 400 kV. Cuadra.

**Lo que esperábamos no se ha confirmado.** Para todas las líneas de hasta 220 kV, la distancia es la misma: 5 m. En la línea de 400 kV es de 6,1 m. La diferencia entre la línea más débil y la más potente es de solo 1,1 metros.

Ahora miramos qué sabemos de la propia línea. Aquí hay tres dificultades.

1. **La norma mide desde el conductor exterior**, y además desviado por el viento. En el mapa, en cambio, la línea es un solo trazo, más o menos por el eje. Los conductores cuelgan a los lados, y los datos abiertos no dicen a qué distancia.
2. **Todo mapa tiene un error de posición.** La línea se dibujó en el mapa a partir de imágenes, y puede estar desplazada unos metros. Qué error tienen nuestros datos lo sabremos cuando abramos su descripción.
3. **Puede que la línea ni siquiera esté en los datos.**

La diferencia de 1,1 metros es menor que cualquiera de estas imprecisiones. Comparar las casas «por el borde de la franja de la norma» sería aparentar una precisión que no tenemos.

**Por eso lo hacemos de forma más sencilla y más honesta: medimos la distancia desde la fachada de la casa hasta la línea del mapa y la dividimos en intervalos.**

| Intervalo | Qué significa |
|---|---|
| 0–10 m | la casa está bajo los conductores o pegada a ellos |
| 10–25 m | muy cerca |
| 25–50 m | cerca |
| 50–100 m | próxima |
| más de 100 m | lejos |

¿Por qué el primer límite está en 10 m? Es claramente más ancho que la franja de la norma y deja margen para que los conductores cuelguen a un lado del eje y la línea esté mal dibujada. Los límites son una decisión nuestra, no una ley: están en el archivo de configuración, y más adelante comprobaremos cuánto cambia el resultado si los movemos.

Otras tres decisiones:

- **Medimos desde la fachada, no desde el centro del edificio.** El peligro empieza en la fachada.
- **Infravaloramos la cercanía.** El conductor real está más cerca de la casa que el trazo del mapa. Lo decimos claramente.
- **Tomamos dos fuentes de líneas a la vez.** Todavía no sabemos cuál de ellas es más completa. Para cada casa se toma la línea más cercana de cualquiera de las dos, y donde las fuentes no coinciden, lo mostrará el mapa de completitud.

**Así que una casa en el intervalo más cercano no es un incumplimiento de la norma, sino un sitio que conviene revisar.**

## Paso 2. Cuánta gente vive cerca


Los datos abiertos no dicen cuántas personas viven en cada casa. Lo más parecido es el **número de viviendas**: está registrado para cada edificio en el Catastro.

Pero una vivienda no es una persona. Pensemos hacia qué lado nos equivocaremos:

- en los pueblos con muchas casas vacías o de veraneo, vive **menos** gente que viviendas hay;
- en las residencias de mayores y en los hoteles vive **más**.

Por eso no nos fiamos del Catastro a ciegas. Lo cotejaremos con otro recuento oficial de viviendas del mismo territorio. Si las cifras coinciden más o menos, podemos fiarnos del Catastro. Si no, averiguamos por qué.

## Paso 3. Cuánto tarda la ayuda y por dónde empezar


Para calcular el tiempo de viaje hacen falta dos cosas: desde dónde se sale y por qué carreteras se va.

1. **Desde dónde.** Hace falta una tabla de parques de bomberos: dónde están y en qué horario trabajan. De noche solo salen los que tienen guardia de 24 horas. Por eso calculamos el tiempo dos veces: de día y de noche.
2. **Por qué carreteras.** La velocidad la fijamos para un camión de bomberos y para cada tipo de carretera por separado.

**Aquí hay una trampa con el límite.** El parque de bomberos más cercano puede estar en un municipio vecino, y la carretera más rápida también puede pasar por los vecinos. Si recortamos las carreteras justo por el límite, el tiempo saldrá mal y el programa no dará ni un solo error.

**Por eso las casas y las líneas las tomamos dentro del municipio, y las carreteras y los parques de bomberos, con un margen alrededor.**

Y una limitación. Solo calculamos el tiempo en carretera, con las carreteras despejadas: sin la recepción del aviso, sin el tiempo de salida, sin nieve y sin árboles caídos. El tiempo real siempre es mayor. **Nuestro tiempo de viaje es un límite inferior:** más rápido que eso, seguro que la ayuda no llega.

Ahora cada casa tiene dos números: la distancia a la línea y el tiempo de viaje. ¿Cómo sacamos de dos números una sola decisión: qué revisar primero?

Podríamos inventar una fórmula con pesos. Pero en una fórmula no se ve por qué un tramo ha quedado el primero. Usamos una tabla, la **matriz de urgencia**:

- en un eje, el intervalo de distancia;
- en el otro, el intervalo de tiempo de viaje;
- en el cruce, una clase del 1 (revisar primero) al 5.

En una tabla así se ve enseguida por qué un tramo tiene la clase 1: hay casas pegadas a la línea y se tarda mucho en llegar. La tabla está en un archivo aparte, y la distribuidora puede adaptarla sin tocar el código.

La matriz no es una probabilidad de avería. Muestra lo grave que será **si** la avería se produce.

## Paso 4. Cómo vamos a comprobar el resultado


Un resultado que no se puede comprobar no le sirve a nadie. Así que tenemos que saber de antemano cómo lo vamos a comprobar.

Aquí la palabra clave es «de antemano». La tentación es calcular primero y luego elegir una comprobación que el resultado supere. Para que eso no pase, las reglas de comprobación las hemos guardado en el repositorio de la herramienta **antes del primer cálculo**. La fecha en que se guardaron muestra que las reglas existían antes que el resultado [2].

| Qué comprobamos | Cómo | Qué consideramos un fallo |
|---|---|---|
| Distancias | muestra aleatoria de edificios cerca de las líneas y lejos de ellas, a ojo sobre una fotografía aérea | en la fotografía, la casa está claramente en otro intervalo que en el cálculo |
| Sumas | viviendas por subáreas frente a viviendas por edificios | las sumas no coinciden exactamente |
| Viviendas | Catastro frente a otro recuento oficial | grandes diferencias que no sabemos explicar |
| Tiempo de viaje | varias rutas a mano y una fórmula independiente | un tiempo de otro orden de magnitud |
| Portabilidad | la misma herramienta en otro municipio, Cabrales, sin tocar ni una línea de código | hay que cambiar el código |
| Robustez | nuevo cálculo con otros límites de intervalos y otras velocidades | la lista de los primeros tramos cambia por completo |

**Cualquier resultado de una comprobación es un resultado del proyecto, aunque no nos guste.**

## Lo que la herramienta no hace


También lo dejamos escrito, para no prometer después de más:

- no comprueba si se cumple la norma: para eso habría que saber dónde cuelgan de verdad los conductores;
- no calcula quién se queda sin luz: para eso hace falta el esquema de la red;
- no evalúa los campos electromagnéticos;
- no afirma que todas las líneas de los datos sean aéreas: una parte puede estar soterrada;
- no dice lo probable que es una avería.

## Qué ha salido


Ahora cada palabra del pliego se puede medir, y de cada una sabemos hacia dónde empuja el error:

| Palabra | Cómo la calculamos | Hacia dónde empuja el error |
|---|---|---|
| «cerca de la línea» | distancia desde la fachada hasta la línea del mapa, por intervalos | el conductor real está más cerca |
| «cuánta gente» | número de viviendas del Catastro, con cotejo | en los pueblos vive menos gente que viviendas hay |
| «cuánto se tarda» | tiempo del camión de bomberos con las carreteras despejadas | el tiempo real es mayor |
| «qué revisar primero» | clase de la matriz de urgencia | — |

Lo inesperado fue el primer paso. Pensábamos apoyarnos en la distancia de la norma, y el cálculo ha mostrado que es casi la misma para todas las líneas. Por eso la base son los intervalos.

El pliego de condiciones está listo. De él sale el orden de trabajo:

1. el límite del municipio;
2. las líneas de dos fuentes y el mapa de completitud;
3. los edificios residenciales y las viviendas;
4. la distancia de cada casa a la línea: la primera versión de la herramienta;
5. el tiempo de viaje;
6. la urgencia y los tramos de línea;
7. las comprobaciones;
8. el plugin.

## Tus datos


En otro territorio se suele cambiar:

- los límites de los intervalos de distancia y de tiempo;
- las velocidades por tipo de carretera, según el relieve;
- la matriz de urgencia, si la distribuidora tiene sus propias reglas.

Todo esto está en los archivos de configuración; no hace falta tocar el código. En otro país, la norma y sus distancias serán otras, pero el razonamiento es el mismo: primero calcular lo que da la norma y compararlo con la precisión de nuestros datos.

## Resumen


**Conceptos nuevos**

- **Intervalo de distancia:** un escalón de distancia entre la casa y la línea. *Ejemplo:* 10–25 m.
- **Límite inferior:** el valor por debajo del cual no puede estar la magnitud real. *Ejemplo:* nuestro tiempo de viaje.
- **Matriz de urgencia:** la tabla «intervalo de distancia × intervalo de tiempo → clase». *Ejemplo:* casa pegada a la línea y mucho tiempo de viaje, clase 1.
- **Mapa de completitud:** un mapa que muestra dónde coinciden las fuentes de datos de líneas y dónde no.

**Lo esencial**

- Cada palabra del pliego hay que convertirla en algo que se pueda medir.
- La norma da 5 m para las líneas de hasta 220 kV y 6,1 m para las de 400 kV. Esa diferencia es menor que la imprecisión de los datos, así que comparamos las casas por intervalos de distancia.
- De cada medición decimos hacia qué lado se equivoca.
- Las carreteras y los parques de bomberos se toman con un margen más allá del límite del municipio.
- Las reglas de comprobación están escritas antes del cálculo.

## Preguntas para un ingeniero

1. **¿Por qué no comparamos las casas por la distancia de la norma, si la norma es la ley?**

:::{dropdown} Respuesta
La norma da 5 m para todas las líneas de hasta 220 kV y 6,1 m para las de 400 kV. La diferencia es de 1,1 m. Y nosotros no sabemos dónde cuelgan los conductores exteriores, y la línea del mapa está dibujada con error. Nuestras imprecisiones son mayores que lo que querríamos distinguir.
:::

2. **¿Por qué no se pueden recortar las carreteras justo por el límite del municipio?**

:::{dropdown} Respuesta
El parque de bomberos más cercano y la carretera más rápida pueden quedar al otro lado del límite. Una red de carreteras recortada dará un tiempo equivocado, y el programa no mostrará ni un solo error.
:::

3. **¿Por qué las reglas de comprobación se escriben antes del cálculo?**

:::{dropdown} Respuesta
La fecha en que se guardan demuestra que las reglas existían antes que el resultado. Así nos protegemos de la tentación de ajustar la comprobación a lo que ha salido.
:::

## Ejercicios

1. **Recordar.** ¿Desde dónde y hasta dónde medimos la distancia, y por qué la distancia real al conductor es menor? [Solución](#es-sol-1-2-1)

2. **Completar.** Faltan unas palabras: «Las casas y las líneas las tomamos dentro del municipio, y las carreteras y los parques de bomberos, ______». [Solución](#es-sol-1-2-2)

3. **Recordar: lo que depende del lugar.** Lo que solo vale para un municipio, ¿dónde se guarda: en el código o fuera de él? ¿Por qué? [Solución](#es-sol-1-2-3)

## La pregunta que queda abierta


El pliego está listo, y antes que nada cualquier cálculo necesita un territorio: el límite del municipio. ¿Cómo lo obtenemos en QGIS con código y no con el ratón? ¿Y por dónde empieza el código: dónde se escribe y cómo se ejecuta?

## Notas y fuentes


1. Ministerio de Industria, Comercio y Turismo, «Guía Técnica de Aplicación: ITC-LAT 07. Líneas aéreas con conductores desnudos», abril de 2019, revisión 2: apartado 5.12.2 (distancia a los edificios) y tabla 15 (distancias eléctricas).
2. Repositorio de LineReach, archivo `CHECKS.md`. <https://github.com/ElviraGD-lab/linereach>
