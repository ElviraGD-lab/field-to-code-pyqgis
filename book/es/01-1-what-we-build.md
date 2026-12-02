---
title: "Qué construimos y para quién"
---

## Dónde lo dejamos

De momento tenemos una pregunta —qué edificios residenciales están cerca de las líneas eléctricas aéreas y cuánto tarda en llegar la ayuda hasta ellos— y un lugar donde responderla: el municipio de Lena, en Asturias. La futura herramienta tiene nombre, LineReach, y un repositorio en el que solo hay documentos. Código no hay, y QGIS todavía no lo hemos abierto.

## Qué queremos saber

En esta lección no escribimos código. Acordamos qué tendrá que hacer exactamente el código: qué recibe la herramienta como entrada, qué entrega, para quién y qué no hará. Ese acuerdo puesto por escrito se llama pliego de condiciones, y al terminar la lección lo tendremos, en una página más o menos.

## Por qué no empezamos por el código

El primer impulso se entiende: abrir QGIS, cargar las líneas y los edificios y ver qué sale. Así lo hicimos cuando tanteábamos si el proyecto era siquiera viable, y el cálculo de prueba fue útil: quedó claro que los datos existen y que el cálculo, en principio, sale. Pero por el camino hubo que decidir varias cosas que nada tienen que ver con programar: qué edificios contar como residenciales, desde dónde medir la distancia, desde qué punto calcular el tiempo de viaje. Las decidimos sobre la marcha, y las decisiones se quedaron dentro del código. Si un mes después alguien hubiera preguntado por qué tenemos 4183 edificios y no 5155, la respuesta habría habido que buscarla entre las líneas del programa.

Por eso es más cómodo anotar esas decisiones aparte y con palabras. LineReach tiene para ello el archivo `docs/SPEC.md` [1]; en inglés ese documento se llama specification; en español, pliego de condiciones. Y hay una regla que mantendremos todo el libro: si el libro, el código y el pliego de condiciones discrepan en algo, primero se corrige el pliego de condiciones y, tras él, todo lo demás. Así, para la pregunta «¿y qué tiene que hacer la herramienta?» siempre hay un único sitio donde está la respuesta.

## Qué hay detrás de cada palabra de la pregunta

Si leemos la pregunta despacio, esconde cinco decisiones, y merece la pena recorrerlas una a una.

**Edificios residenciales.** En el catastro cada edificio tiene anotado su uso principal. En el archivo de Lena del 21 de agosto de 2026 hay 5155 edificios, y por uso se reparten así [2]:

| Uso (tal como figura en los datos) | Edificios |
|---|---|
| `1_residential` | 4183 |
| `3_industrial` | 485 |
| `4_3_publicServices` | 110 |
| `4_2_retail` | 61 |
| `2_agriculture` | 56 |
| `4_1_office` | 4 |
| sin indicar | 256 |
| total | 5155 |

Tomamos solo `1_residential`, es decir, 4183 edificios. No es la única elección razonable: también hay viviendas en edificios con otro uso principal, y más abajo contaremos cuántas. Pero la regla «solo residenciales» es sencilla, fácil de comprobar y fácil de explicar, y para una primera versión eso pesa más.

No contaremos edificios, sino viviendas, es decir, pisos y casas unifamiliares: el catastro anota su número en cada edificio. A las personas, en cambio, el catastro no las conoce. En un piso pueden vivir cinco y en otro nadie, si es una casa de veraneo. Por eso en los resultados escribimos «viviendas» y no las convertimos en personas.

**Cerca.** Lo más sencillo sería tomar la distancia de la norma de líneas aéreas, la ITC-LAT 07. La norma prohíbe construir en la franja situada bajo los conductores más un margen a cada lado, y el margen se calcula así [3]:

```
strip_m = max(3.3 + d_el, 5.0)
```

Aquí `strip_m` es el margen hacia fuera desde el conductor extremo, en metros. `d_el` es la distancia eléctrica de la tabla de la norma; depende de la tensión de la línea. Y `max(…, 5.0)` significa que el margen nunca es menor de cinco metros. Con los números de la tabla, para todas las líneas de hasta 220 kV salen 5,0 m, y para 400 kV, 6,1 m.

Al principio pensábamos hacerlo así, y solo después vimos el problema. La diferencia entre la línea más débil y la más potente es de 1,1 metros, y la propia línea está dibujada en el mapa con un error de varios metros: según las especificaciones de la base BTN, el error medio cuadrático de posición es de 3 metros, y el máximo, de 5 metros [4]. Repartir los edificios con un límite más fino que el error del propio mapa es aparentar una precisión que no tenemos. Por eso repartimos los edificios en cinco intervalos de distancia: hasta 10 metros, de 10 a 25, de 25 a 50, de 50 a 100 y más de cien. Un edificio del primer intervalo no incumple la norma: es simplemente un lugar que merece mirarse con más atención.

**Líneas aéreas.** Aquí lo honesto es decir desde el principio lo que no sabemos. En los datos abiertos una línea es solo una línea, y si va sobre apoyos o está enterrada no siempre consta. No podemos arreglarlo, así que en el pliego de condiciones figura tal cual: la herramienta no afirma que cada línea del mapa sea aérea.

**Ayuda.** Calculamos el trayecto desde los parques de bomberos. También acuden otros servicios, pero los parques de bomberos tienen direcciones fijas desde las que se puede calcular la ruta, y para empezar nos basta.

**Cuánto se tarda en llegar.** Es el tiempo por carretera desde el parque más cercano hasta el edificio, por separado de día y de noche, porque de noche no funcionan todos los parques. Este tiempo siempre es menor que el real: calculamos solo el trayecto, sin la recepción de la llamada ni la salida de la dotación, sin nieve ni árboles caídos. Por eso en el pliego de condiciones se llama estimación por defecto, y no se puede presentar como tiempo de llegada.

## Quién mirará el resultado

El cálculo, en el fondo, es uno solo: para cada edificio residencial, la distancia a la línea y el tiempo en que se puede llegar hasta él. Pero lo mirarán personas distintas, y a cada una le conviene su propio corte.

Al ingeniero de la distribuidora no le hace falta el edificio, sino la línea. Decide qué tramos inspeccionar y despejar primero, así que necesita la línea cortada en tramos y, para cada tramo, cuántas viviendas hay cerca y cuánto se tarda en llegar a ellas.

A los bomberos y al 112 les hacen falta los propios edificios: cuáles están junto a las líneas y, además, más lejos del parque.

Al municipio le hace falta la imagen del territorio —en qué partes suyas coinciden las dos condiciones— y un mapa que se pueda enseñar a los vecinos sin revelar quién vive dónde.

De estas tres personas salieron los tres primeros resultados. Otros tres los añadimos por otros motivos. Estos son los seis:

| N.º | Qué | En qué formato | Para quién |
|---|---|---|---|
| 1 | Edificios residenciales: distancia a la línea, intervalo, número de viviendas, tiempo de viaje, clase de urgencia | GeoPackage | bomberos, 112 |
| 2 | Tramos de línea: viviendas cercanas, tiempo de viaje más largo, clase de urgencia | GeoPackage | distribuidora |
| 3 | Tabla por subáreas | GeoPackage y CSV | municipio |
| 4 | Malla de zonas, sin edificios individuales | GeoTIFF | municipio, todos |
| 5 | Mapa de completitud de los datos de líneas | GeoPackage | todos |
| 6 | Informe de ejecución: qué datos, de qué fecha, qué versión de la herramienta, qué configuración | texto | quien repite el cálculo |

La malla de zonas es la misma imagen que la tabla por subáreas, solo que en celdas regulares; se puede publicar porque en ella no se distingue un edificio concreto. El mapa de completitud hace falta porque las líneas las tomamos de dos fuentes que no siempre coinciden: donde una muestra una línea y la otra no, el resultado merece menos confianza, y eso tiene que verse. El informe de ejecución es para el futuro. Los datos cambian, y cuando dentro de un año alguien obtenga otras cifras, el informe mostrará qué ha cambiado: la fecha de los datos, la configuración o la versión de la herramienta.

## Qué recibe la herramienta

Aquí hay una regla que pesa más que cualquier lista: todo lo que depende del lugar llega desde fuera, y en el código no queda nada que sea cierto solo para Lena.

La entrada son seis capas: el límite del municipio; las líneas eléctricas (una capa o varias); los edificios residenciales con su número de viviendas; las carreteras con su clase; los parques de bomberos con su horario; y, si hace falta, las subáreas: cualquier capa de polígonos en que se divida el municipio. Y tres archivos de configuración: las velocidades por clase de carretera, los límites de los intervalos de distancia y la matriz de urgencia.

Los edificios y las líneas los tomamos dentro del municipio, pero las líneas, además, en un kilómetro alrededor, porque una línea situada al otro lado del límite puede quedar más cerca de un edificio que las de dentro. Las carreteras y los parques de bomberos los tomamos con un margen de 20 kilómetros: el parque más cercano y la carretera más rápida pueden estar perfectamente en el municipio vecino [1].

Este rigor hace falta para la comprobación más sencilla que existe: ejecutar la herramienta en otro municipio sin tocar el código. Si hay que corregir algo, es que en algún sitio de dentro se ha quedado Lena.

## Qué no hace la herramienta

Este apartado del pliego de condiciones nos parece casi el más importante. Si no se escribe lo que la herramienta no sabe hacer, tarde o temprano se acabará usando para cualquier cosa.

LineReach no comprueba si se cumple la norma de líneas: para eso hacen falta los conductores reales y su flecha, no una línea en el mapa. No dice quién se quedará sin luz, porque para eso hace falta el esquema de la red, y no es abierto. No evalúa los campos electromagnéticos ni afirma que cada línea del mapa sea aérea. Y no dice lo probable que es una avería: muestra a quién afectará si se produce [1].

## Dato curioso

Mientras contábamos los edificios por uso, sumamos de paso las viviendas. En los 5155 edificios de Lena hay 8219, y en los 4183 residenciales, 8196 [2]. Así que 23 viviendas figuran en edificios con otro uso principal, y nuestra regla no las ve. Qué edificios son, todavía no lo hemos mirado. Es menos de tres décimas por ciento, así que mantenemos la regla, pero ahora sabemos lo que cuesta, en cifras.

## Secretos del programador

El pliego de condiciones es cómodo escribirlo en formato Markdown: es texto corriente en el que la almohadilla `#` al principio de la línea hace un título y las barras verticales dibujan una tabla. Un archivo con extensión `.md` se abre con cualquier editor, y GitHub lo muestra como una página con formato, de modo que el mismo pliego de condiciones resulta cómodo tanto de escribir como de leer.

En la primera línea del pliego de condiciones figuran la versión y la fecha, y cambian con cada modificación. Parece una formalidad, hasta que un mes después nos encontramos con dos versiones distintas sin saber cuál es la más reciente.

Y una costumbre más: el apartado «qué no hace la herramienta» es mejor escribirlo enseguida, junto con las primeras líneas. Cuando el trabajo ya está en marcha, renunciar a ideas cuesta mucho más.

## Términos nuevos

| Término | Qué es |
|---|---|
| specification | pliego de condiciones: qué recibe la herramienta, qué calcula, qué entrega y qué no hace |
| input | entrada: datos y configuración que la herramienta recibe desde fuera |
| output | resultado: lo que la herramienta entrega |
| dwelling | vivienda: un piso o una casa unifamiliar; su número figura en el catastro para cada edificio |
| distance band | intervalo de distancia: uno de los cinco grupos en que cae un edificio según su distancia a la línea |
| travel time | tiempo de viaje: solo el trayecto, sin la recepción de la llamada ni la salida de la dotación |
| lower bound | estimación por defecto: el valor real no es menor que este |
| line section | tramo de línea: cada uno de los trozos en que cortamos la línea para compararlos entre sí |
| sub-area | subárea: cualquier parte del municipio para la que se calculan totales |
| run report | informe de ejecución: qué datos, qué versión y qué configuración dieron este resultado |
| GeoPackage | archivo `.gpkg` que contiene capas con geometría y tablas |
| GeoTIFF | archivo `.tif` con un raster que conoce su lugar en el mapa |
| CSV | archivo de texto en forma de tabla, donde los valores de cada fila van separados por coma o por punto y coma |
| Markdown | formato de texto sencillo para documentos, archivo `.md` |

## Si algo falla

Los errores de un pliego de condiciones no dan mensajes de error: afloran más tarde, cuando corregir ya sale más caro. Estos son los tres más frecuentes; dos de ellos los tuvimos también nosotros.

El primero es un resultado que nadie va a mirar. Idear una capa bonita es fácil, así que para cada resultado de la tabla rellenamos la columna «para quién». Si no hay con qué rellenarla, el resultado sobra.

El segundo es un lugar escondido en el propio pliego de condiciones. En la primera redacción teníamos totales «por parroquias», y las parroquias como unidad de división solo existen en Asturias y Galicia. Con un pliego de condiciones así, la herramienta no se habría podido ejecutar, por ejemplo, en Cantabria. Sustituimos las parroquias por «subáreas»: cualquier capa de polígonos que tenga el usuario [5].

El tercero es una precisión que los datos no tienen. Empezamos por el límite de la franja de seguridad de la norma y solo después caímos en que la diferencia entre esos límites es menor que el error del mapa. El paso a los intervalos de distancia está anotado en las reglas de comprobación, con fecha y motivo [5].

## Tus datos

Para el municipio propio todavía no hace falta ningún dato, solo un mapa y un buscador. Conviene averiguar cuatro cosas: qué empresa distribuye allí la electricidad; de dónde salen los bomberos y cuántos parques hay cerca; en qué partes se divide el municipio en la estadística oficial (parroquias, distritos, secciones censales); y si existe una capa abierta de edificios con su uso y su número de viviendas: en España es el catastro.

Si las cuatro preguntas tienen respuesta, la herramienta funcionará en ese territorio. Si alguna no la tiene, por ella habrá que empezar.

## Tres preguntas para pensar

1. ¿Por qué contamos viviendas y no personas?

:::{dropdown} Respuesta
Porque el catastro anota el número de viviendas de cada edificio, pero no sabe cuántas personas viven en cada vivienda. No hacemos pasar una cosa por la otra: por las casas vacías y las de veraneo, las personas pueden ser bastantes menos que las viviendas.
:::

2. ¿Para qué necesita la herramienta un informe de ejecución, si no añade nada al mapa?

:::{dropdown} Respuesta
Para que el cálculo se pueda repetir y comparar con otro. Los datos cambian: el mapa de líneas se edita continuamente, el catastro se actualiza. Sin una anotación de qué datos, de qué fecha y con qué configuración dieron el resultado, dos respuestas distintas no se pueden explicar.
:::

3. ¿Qué significa que, para ejecutar la herramienta en otro municipio, haya habido que cambiar el código?

:::{dropdown} Respuesta
Que en el código ha quedado algo que solo es cierto para Lena, es decir, que se ha incumplido la regla principal del pliego de condiciones: todo lo que depende del lugar llega como entrada. No es una avería, sino un hallazgo: ese punto se corrige y se ejecuta de nuevo.
:::

## Tres ejercicios

En esta lección todavía no hay código, así que los ejercicios son, de momento, con papel y calculadora.

1. Escribir el pliego de condiciones del municipio propio en tres líneas: la pregunta en una sola frase; tres usuarios y la decisión que toma cada uno; una cosa que la herramienta no hará en ese territorio.

:::{dropdown} Respuesta
No hay un único texto correcto, pero uno bueno tiene tres rasgos. En la pregunta no hay palabras que se puedan entender de dos maneras: en lugar de «cerca» hay una distancia; en lugar de «rápido», un tiempo de viaje. De cada usuario se nombra una decisión, no un interés: no «a la empresa le importa saber», sino «la empresa decide qué tramos despejar primero». Y la renuncia se nombra sin rodeos, por ejemplo «no dice quién se quedará sin luz».
:::

2. La norma fija el margen con la fórmula `strip_m = max(3.3 + d_el, 5.0)`, donde para una línea de 400 kV `d_el` vale 2,80 m. Calcular `strip_m` para esa línea y, después, para una línea en la que `d_el` vale 0,22 m.

:::{dropdown} Respuesta
Para 400 kV: 3,3 + 2,80 = 6,1; es mayor que 5,0, así que `strip_m` = 6,1 m. Para la segunda línea: 3,3 + 0,22 = 3,52; es menor que 5,0, así que `max` elige 5,0, y `strip_m` = 5,0 m. La segunda línea es de 20 kV [3].
:::

3. Un edificio está a 18 metros de la línea, otro a 25 metros y un tercero a 140. ¿En qué intervalo cae cada uno? ¿Cuál de los tres casos no se puede resolver hasta que hayamos acordado los límites?

:::{dropdown} Respuesta
18 metros: intervalo de 10 a 25; 140 metros: más de cien. Pero 25 metros caen justo en el límite, y con las palabras «de 10 a 25» y «de 25 a 50» no se sabe dónde ponerlos. Hace falta una regla, por ejemplo esta: el límite inferior entra en el intervalo y el superior no. Entonces 25 metros caen en el intervalo de 25 a 50. Son justo estos detalles los que el pliego de condiciones debe resolver antes que el código.
:::

## Notas y fuentes

1. LineReach, pliego de condiciones, versión 0.1 (`docs/SPEC.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. Dirección General del Catastro, INSPIRE Buildings, municipio 33033 (Lena), archivo `A.ES.SDGC.BU.33033.building.gml`, versión de los datos 21.08.2026. Los números de edificios y de viviendas son recuento nuestro sobre este archivo.
3. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: apartado 5.2, tabla 15, y apartado 5.12.2. BOE-A-2008-5269, texto consolidado. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (consultado el 02.12.2026). Explicaciones: «Guía Técnica de Aplicación ITC-LAT 07», Ministerio de Industria, edición 2, abril de 2019.
4. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», sección 4.1 «Exactitud posicional»: 4.1.1, error medio cuadrático de 3 m; 4.1.2, error máximo de 5 m. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026). Cómo usa LineReach esta cifra: supuestos (`docs/ASSUMPTIONS.md`, A3).
5. LineReach, reglas de comprobación, apartado «Changes to these rules», anotaciones del 29.11.2026 (`CHECKS.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
