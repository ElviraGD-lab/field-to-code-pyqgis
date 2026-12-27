---
title: "Qué construimos y para quién"
---

## Dónde lo dejamos

De momento solo tenemos una pregunta y un lugar. La pregunta: qué edificios residenciales están cerca de las líneas eléctricas aéreas y cuánto tarda en llegar la ayuda hasta ellos. El lugar: el municipio de Lena, en Asturias. La futura herramienta tiene nombre, LineReach. Código no hay, QGIS todavía no lo hemos abierto y no hay ni una sola decisión por escrito.

## Qué queremos saber

En esta lección no escribimos código. Nos sentamos a acordar qué tendrá que hacer exactamente el código: qué recibe la herramienta como entrada, qué entrega y a quién, y qué no hará. Ese acuerdo puesto por escrito se llama pliego de condiciones. Al terminar la lección, todas las decisiones del pliego de condiciones estarán tomadas. Podremos escribirlas en un archivo en cuanto preparemos el puesto de trabajo.

## Por qué no empezamos por el código

El primer impulso se entiende: abrir QGIS, cargar las líneas y los edificios y ver qué sale. Pero muy pronto habrá que decidir por el camino cosas que nada tienen que ver con programar. ¿Qué edificios contamos como residenciales? ¿Desde dónde medimos la distancia? ¿Desde quién contamos el tiempo de viaje? Si lo decidimos sobre la marcha, las decisiones se quedan dentro del código, desperdigadas por las líneas. Y dentro de un mes alguien preguntará por qué unos edificios están en el resultado y otros no, y la respuesta habrá que buscarla en el programa.

Por eso estas decisiones se escriben aparte y con palabras, antes del código. Ese documento se llama pliego de condiciones; en inglés, specification. En LineReach será el archivo `docs/SPEC.md`. Ya está en el repositorio de la herramienta, y se puede abrir para cotejar [1]. Con el pliego de condiciones va unida una regla que mantendremos durante todo el libro: si el libro, el código y el pliego de condiciones discrepan en algo, primero corregimos el pliego de condiciones y, tras él, todo lo demás. Así, para la pregunta «¿y qué tiene que hacer la herramienta?» siempre hay un único sitio donde está la respuesta.

## Qué se esconde en nuestra pregunta

Si leemos la pregunta despacio, en casi cada palabra hay una decisión. Las recorremos una a una.

Empezamos por «edificios residenciales». ¿Cómo sabrá la herramienta que un edificio es residencial? Por el catastro. El Catastro de España publica los edificios según el estándar europeo INSPIRE, y allí cada edificio tiene el campo `currentUse`, su uso principal. Este campo tiene seis valores [2]:

| Valor en los datos | Qué es |
|---|---|
| `1_residential` | residencial |
| `2_agriculture` | agrario |
| `3_industrial` | industrial |
| `4_1_office` | oficinas |
| `4_2_retail` | comercial |
| `4_3_publicServices` | servicios públicos |

Tomamos solo `1_residential`, y los edificios con este campo sin rellenar no los tomamos en absoluto. No es la única elección razonable, y conviene ver su precio desde el principio. También hay viviendas en edificios con otro uso principal: pensemos en un piso encima de una tienda, en un edificio registrado como comercial. Esas viviendas nuestra regla no las verá. Cuántas hay en Lena lo contaremos nosotros mismos cuando descarguemos el catastro. Entonces sabremos lo que cuesta nuestra regla en cifras. De momento, su ventaja es que es sencilla: es fácil de comprobar y fácil de explicar, y para una primera versión eso pesa más.

Por cierto, no contaremos edificios, sino viviendas, es decir, pisos y casas unifamiliares. Su número lo anota el catastro en cada edificio. A las personas, en cambio, el catastro no las conoce: en un piso pueden vivir cinco y en otro nadie, si es una casa de veraneo. Por eso en los resultados escribimos «viviendas» y no las convertimos en personas.

Después viene la palabra «cerca». Lo más sencillo sería tomar la distancia de la normativa. La norma española de líneas aéreas, la ITC-LAT 07, prohíbe construir bajo los conductores y en un margen hacia fuera desde el conductor extremo. Ese margen se compone de 3,3 metros más la llamada distancia eléctrica, que depende de la tensión de la línea, y nunca es menor de cinco metros [3]. Con las cifras de la tabla de la norma, en todas las líneas de hasta 220 kV el margen sale de cinco metros justos, y en las de 400 kV, de 6,1 metros. Al principio pensábamos calcularlo así, y solo después vimos la pega. Toda la diferencia entre la línea más corriente y la más potente es de 1,1 metros. Y la línea está dibujada en el mapa con un error de varios metros: según la especificación de la base nacional BTN, el error medio cuadrático de posición de los puntos claramente identificables es de 3 metros, y el máximo, de 5 [4]. En una línea, que se dibuja por sus apoyos, a menudo ocultos por el bosque, el error probablemente es mayor. Un límite más fino que el error del propio mapa no reparte nada: solo aparenta una precisión que no tenemos. Por eso repartimos los edificios en cinco intervalos de distancia: hasta 10 metros, de 10 a 25, de 25 a 50, de 50 a 100 y más de cien. Un edificio del primer intervalo no incumple por ello la normativa. Es simplemente un lugar que merece mirarse con más atención.

Las palabras «líneas aéreas» nos obligan a reconocer con honestidad lo que no sabemos. En los datos abiertos, una línea es simplemente un trazo en el mapa, y si va sobre apoyos o está enterrada no siempre consta. No podemos arreglarlo. Por eso en el pliego de condiciones se dice claramente: la herramienta no afirma que cada línea del mapa sea aérea.

La palabra «ayuda» la entendemos como los bomberos. Acuden también otros servicios, pero los parques de bomberos tienen direcciones fijas desde las que se puede calcular el trayecto, y para empezar es suficiente. ¿Por qué no las brigadas de la red eléctrica, que reparan la línea? Sus bases no están publicadas, y las direcciones de los parques de bomberos sí. Y los árboles caídos sobre carreteras y conductores son justo el motivo de llamadas al 112: el 112 Asturias registra esas llamadas con tipos propios [5]. Y el propio 112 y los parques de bomberos de la región, salvo los servicios municipales de Oviedo y Gijón, son desde 2013 un mismo organismo, el SEPA [6].

Y lo último: «cuánto tarda». Es el tiempo por carretera desde el parque de bomberos más cercano hasta el edificio, por separado de día y de noche, porque de noche no funcionan todos los parques. Este tiempo casi siempre es menor que el real: calculamos solo el trayecto, sin la recepción de la llamada ni la salida de la dotación, sin nieve ni árboles caídos. Los pocos casos en que puede salir mayor los anotaremos en los supuestos. Por eso en el pliego de condiciones se llama límite inferior, y no se puede presentar como tiempo de llegada.

## Quién mirará el resultado

El cálculo, en el fondo, es uno solo: para cada edificio residencial, la distancia a la línea y el tiempo en que se puede llegar hasta él. Pero lo mirarán personas distintas, y cada una necesita su propia vista del resultado.

Al ingeniero de la distribuidora no le hace falta el edificio, sino la línea. Decide qué tramos inspeccionar y despejar primero. Necesita la línea cortada en tramos y, para cada tramo, cuántas viviendas hay cerca y cuánto se tarda en llegar a ellas. A los bomberos y al 112, al contrario, les hacen falta los propios edificios: cuáles están junto a las líneas y, además, más lejos del parque. Y al municipio le hace falta la imagen del territorio, en qué partes suyas coinciden las dos cosas, y además un mapa que se pueda enseñar a los vecinos sin revelar quién vive dónde.

De estas tres personas salieron los tres primeros resultados. Otros tres los añadimos por otros motivos. Estos son los seis:

| N.º | Qué | En qué formato | Para quién |
|---|---|---|---|
| 1 | Edificios residenciales: distancia a la línea, intervalo, número de viviendas, tiempo de viaje, clase de urgencia | GeoPackage | bomberos, 112 |
| 2 | Tramos de línea: viviendas cercanas, tiempo de viaje más largo, clase de urgencia | GeoPackage | distribuidora |
| 3 | Tabla por subáreas | GeoPackage y CSV | municipio |
| 4 | Malla de zonas, sin edificios individuales | GeoTIFF | municipio, todos |
| 5 | Mapa de completitud de los datos de líneas | GeoPackage | todos |
| 6 | Informe de ejecución: qué datos, de qué fecha, qué versión de la herramienta, qué configuración | texto | quien repite el cálculo |

En las dos primeras filas aparece la clase de urgencia. Es un número del 1 al 5: la clase 1 son los que hay que mirar primero. La clase sirve para unir nuestras dos medidas: un edificio pegado a la línea y al que se tarda mucho en llegar debe quedar al principio de la lista, y uno lejos de la línea y cerca del parque de bomberos, al final. El tiempo de viaje también lo repartiremos en intervalos, y cada par «intervalo de distancia – intervalo de tiempo» tendrá su clase. Esos pares y sus clases están escritos en la matriz de urgencia. La matriz la prepararemos cuando tengamos el tiempo de viaje.

La malla de zonas es la misma imagen que la tabla por subáreas, solo que en celdas regulares: el mapa se divide en cuadrados iguales, y cada cuadrado, una zona, muestra la urgencia en ese lugar, no los edificios uno a uno. Se puede publicar porque en ella no se distingue un edificio concreto. El mapa de completitud hace falta porque las líneas las tomamos de dos fuentes, y no siempre coinciden. Donde una muestra una línea y la otra no, el resultado merece menos confianza, y eso tiene que verse. El informe de ejecución es para el futuro. Los datos cambian, y cuando dentro de un año alguien obtenga otras cifras, el informe indicará qué ha cambiado: los datos, la configuración o la propia herramienta.

## Qué recibe la herramienta

Aquí hay una regla que pesa más que cualquier lista: todo lo que depende del lugar llega desde fuera. En el código no debe quedar nada que sea cierto solo para Lena.

Por eso la herramienta recibe como entrada capas: el límite del municipio; las líneas eléctricas, una capa o varias; los edificios residenciales con su número de viviendas; las carreteras con su clase; los parques de bomberos con su horario; y, si hace falta, las subáreas: cualquier capa de polígonos en que se divida el municipio. Y además tres archivos de configuración: las velocidades por clase de carretera, los límites de los intervalos de distancia y la matriz de urgencia.

Los edificios y las líneas los tomamos dentro del municipio, y las líneas, además, en un kilómetro alrededor: una línea al otro lado del límite puede quedar más cerca de un edificio que las de dentro. Las carreteras y los parques de bomberos los tomamos con un margen de 20 kilómetros, porque el parque más cercano y la carretera más rápida pueden estar perfectamente en el municipio vecino [1]. Pero tomamos solo los parques del servicio responsable de nuestro municipio: un parque de la región vecina puede estar más cerca por carretera y no tener que acudir aquí.

¿Para qué tanto rigor? Para la comprobación más sencilla que existe: ejecutar la herramienta en otro municipio sin tocar el código. Si hay que corregir algo, es que en algún sitio de dentro se ha quedado Lena.

## Qué no hace la herramienta

Este apartado del pliego de condiciones nos parece casi el más importante. Si no se escribe lo que la herramienta no sabe hacer, tarde o temprano se acabará usando para cualquier cosa.

LineReach no comprueba si se cumple la norma: para eso hacen falta los conductores reales y su flecha, no un trazo en el mapa. No dice quién se quedará sin luz, porque para eso hace falta el esquema de la red, y no es abierto. No evalúa los campos electromagnéticos ni afirma que cada línea del mapa sea aérea. Y no dice lo probable que es una avería. Muestra a quién afectará si se produce [1].

## Dato curioso

Los edificios los tomaremos del catastro que gestiona la Dirección General del Catastro. Esta publica sus conjuntos de datos según el estándar INSPIRE para toda España, salvo País Vasco y Navarra [7]. Allí el catastro lo llevan esos mismos territorios, y los datos de edificios salen de sus propios servicios. Para nuestra herramienta es una buena lección. Si hubiéramos dejado «cosida» en el código la descarga de edificios desde un único servicio nacional, LineReach no se podría ejecutar en Navarra. Por eso los edificios llegan como entrada en forma de capa ya preparada, y de dónde sale esa capa lo decide quien ejecuta la herramienta.

## Secretos del programador

El pliego de condiciones es cómodo escribirlo en formato Markdown. Es texto corriente, solo que con un par de convenciones: la almohadilla `#` al principio de la línea hace un título, y las barras verticales dibujan una tabla. Un archivo con extensión `.md` se abre con cualquier editor, y GitHub lo muestra como una página con formato. El mismo pliego de condiciones resulta cómodo tanto de escribir como de leer.

En la primera línea del pliego de condiciones figuran la versión y la fecha, y cambian con cada modificación. De momento parece una formalidad. Pero dentro de un mes nos podemos encontrar con dos versiones distintas y, sin la fecha, no saber cuál es la más reciente.

Y una costumbre más: el apartado «qué no hace la herramienta» es mejor escribirlo enseguida, junto con las primeras líneas del pliego de condiciones. Cuando el trabajo ya está en marcha, renunciar a ideas cuesta mucho más.

## Términos nuevos

| Término | Qué es |
|---|---|
| specification | pliego de condiciones: qué recibe la herramienta, qué calcula, qué entrega y qué no hace |
| input | entrada: datos y configuración que la herramienta recibe desde fuera |
| output | resultado: lo que la herramienta entrega |
| dwelling | vivienda: un piso o una casa unifamiliar; su número figura en el catastro para cada edificio |
| distance band | intervalo de distancia: uno de los cinco grupos en que cae un edificio según su distancia a la línea |
| travel time | tiempo de viaje: solo el trayecto, sin la recepción de la llamada ni la salida de la dotación |
| lower bound | límite inferior: el valor real no es menor que este |
| urgency class | clase de urgencia: número del 1 (mirar primero) al 5 que recibe un edificio según el par «intervalo de distancia – intervalo de tiempo de viaje» |
| urgency matrix | matriz de urgencia: archivo de configuración donde está escrita la clase de cada uno de esos pares |
| zone grid | malla de zonas: mapa de cuadrados iguales; cada uno muestra la urgencia en ese lugar, sin edificios individuales |
| line section | tramo de línea: cada uno de los trozos en que cortamos la línea para compararlos entre sí |
| sub-area | subárea: cualquier parte del municipio para la que se calculan totales |
| run report | informe de ejecución: qué datos, qué versión y qué configuración dieron este resultado |
| GeoPackage | archivo `.gpkg` que contiene capas con geometría y tablas |
| GeoTIFF | archivo `.tif` con un raster que conoce su lugar en el mapa |
| CSV | archivo de texto en forma de tabla, donde los valores de cada fila van separados por coma o por punto y coma |
| Markdown | formato de texto sencillo para documentos, archivo `.md` |

## Si algo falla

Los errores de un pliego de condiciones no dan mensajes, como los errores del código. Afloran más tarde, cuando corregir ya sale más caro. Los más frecuentes son tres, y dos de ellos los tuvimos también nosotros.

El primero es un resultado que nadie va a mirar. Idear una capa bonita es fácil. Por eso, para cada resultado de la tabla rellenamos la columna «para quién», y si no hay con qué rellenarla, el resultado sobra.

El segundo es un lugar escondido en el propio pliego de condiciones. En la primera redacción teníamos totales «por parroquias». Pero las parroquias como unidad de división solo existen en Asturias y Galicia, y con un pliego de condiciones así la herramienta no se habría podido ejecutar, por ejemplo, en Cantabria. Sustituimos las parroquias por «subáreas»: cualquier capa de polígonos que tenga el usuario [8].

El tercero es una precisión que los datos no tienen. Empezamos por el límite de la franja de seguridad de la norma y solo después caímos en que la diferencia entre esos límites es menor que el error del mapa. El paso a los intervalos de distancia está anotado en las reglas de comprobación, con fecha y motivo [8].

## Sus datos

Para su municipio todavía no hace falta ningún dato, solo un mapa y un buscador de internet. Averigüe cuatro cosas. ¿Qué empresa distribuye allí la electricidad? ¿De dónde salen los bomberos y cuántos parques hay cerca? ¿En qué partes se divide el municipio en la estadística oficial: parroquias, distritos, secciones censales? ¿Y existe una capa abierta de edificios con su uso y su número de viviendas? En España es el catastro, y en País Vasco y Navarra, sus propios servicios de catastro.

Si las cuatro preguntas tienen respuesta, la herramienta funcionará en ese territorio. Si alguna no la tiene, por ella habrá que empezar.

## Tres preguntas para pensar

1. ¿Por qué contamos viviendas y no personas?

:::{dropdown} Respuesta
Porque el catastro anota el número de viviendas de cada edificio, pero no sabe cuántas personas viven en cada vivienda. No hacemos pasar una cosa por la otra: en unas viviendas vive una familia y otras están vacías, así que las personas pueden ser más o menos que las viviendas.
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

1. Escriba el pliego de condiciones de su municipio en tres líneas: la pregunta en una sola frase; tres usuarios y la decisión que toma cada uno; una cosa que la herramienta no hará en ese territorio.

:::{dropdown} Respuesta
No hay un único texto correcto, pero uno bueno tiene tres rasgos. En la pregunta no hay palabras que se puedan entender de dos maneras: en lugar de «cerca» hay una distancia; en lugar de «rápido», un tiempo de viaje. De cada usuario se nombra una decisión, no un interés: no «a la empresa le importa saber», sino «la empresa decide qué tramos despejar primero». Y la renuncia se nombra sin rodeos, por ejemplo «no dice quién se quedará sin luz».
:::

2. Según la norma, el margen hacia fuera desde el conductor extremo es igual a 3,3 metros más la distancia eléctrica, y nunca menor de 5 metros. Para una línea de 400 kV, la distancia eléctrica es de 2,80 m; para una de 20 kV, de 0,22 m. Calcule el margen de las dos líneas.

:::{dropdown} Respuesta
Para 400 kV: 3,3 + 2,80 = 6,1 metros, que es más de cinco, así que el margen es de 6,1 m. Para 20 kV: 3,3 + 0,22 = 3,52 metros, que es menos de cinco, así que se aplica el mínimo y el margen es de 5,0 m [3]. La diferencia entre las dos líneas es de 1,1 metros.
:::

3. Un edificio está a 18 metros de la línea, otro a 25 metros y un tercero a 140. ¿En qué intervalo cae cada uno? ¿Cuál de los tres casos no se puede resolver hasta que hayamos acordado los límites?

:::{dropdown} Respuesta
18 metros: intervalo de 10 a 25; 140 metros: más de cien. Pero 25 metros caen justo en el límite, y con las palabras «de 10 a 25» y «de 25 a 50» no se sabe dónde ponerlos. Hace falta una regla, por ejemplo esta: el límite inferior entra en el intervalo y el superior no. Entonces 25 metros caen en el intervalo de 25 a 50. Son justo estos detalles los que el pliego de condiciones debe resolver antes que el código.
:::

## Notas y fuentes

1. LineReach, pliego de condiciones (`docs/SPEC.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
2. Dirección General del Catastro, Servicios INSPIRE de Cartografía Catastral, conjunto de edificios (Buildings, BU). <https://www.catastro.hacienda.gob.es/webinspire/index.html> ; los valores del campo `currentUse`: P. Gómez Domínguez, «Conjunto de datos de edificios (BU) en la Dirección General del Catastro», JIIDE 2017. <https://www.idee.es/resources/presentaciones/JIIDE17/Apresentacoes_JIIDE2017_Conjunto_datos_edificios_BU_en_la_Direccion_General_del_Catastro_Pablo_Gomez_Dominguez.pdf> (presentación consultada el 27.12.2026).
3. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: apartado 5.2, tabla 15, y apartado 5.12.2. BOE-A-2008-5269, texto consolidado. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (consultado el 02.12.2026). Aclaraciones: «Guía Técnica de Aplicación ITC-LAT 07», Ministerio de Industria, edición 2, abril de 2019.
4. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», apartado 4.1 «Exactitud posicional»: 4.1.1, error medio cuadrático de 3 m; 4.1.2, error máximo de 5 m; ambos valores se miden en puntos claramente identificables, al menos 40 por hoja MTN50, frente a una referencia de 50 cm de precisión. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026).
5. Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias, número de incidencias por día, municipio y tipo, 15.06.2012–19.11.2026; tipos «Caída de árbol», «Árbol o rama sobre vía o vehículo», «Árbol o rama sobre tendido eléctrico», «Caída de tendido eléctrico o poste», «Falta de suministro eléctrico». Extracción de 19/11/2026. <https://github.com/ElviraGD-lab/field-to-code-pyqgis/blob/main/data/sepa_112_trees_powerlines_2012_2026.csv>
6. Ley del Principado de Asturias 1/2013, de 24 de mayo, de medidas de reestructuración del sector público autonómico: preámbulo, apartado 8, y art. 3: el SEPA surge de la fusión de 112 Asturias y Bomberos del Principado de Asturias. BOE-A-2013-8930. <https://www.boe.es/buscar/act.php?id=BOE-A-2013-8930>
7. datos.gob.es, «Servicio de Parcelas Catastrales (Inspire)»: la Dirección General del Catastro ofrece los conjuntos INSPIRE de todo el territorio nacional, salvo País Vasco y Navarra. <https://datos.gob.es/es/catalogo/e05250001-servicio-de-parcelas-catastrales-inspire>
8. LineReach, reglas de comprobación, apartado «Changes to these rules», anotaciones del 29.11.2026 (`CHECKS.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
