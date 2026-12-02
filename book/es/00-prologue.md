---
title: "Prólogo. Los edificios junto a las líneas y el camino hasta ellos"
---

## Cómo empezó todo

A finales de octubre de 2018 nevó en las montañas de Asturias, y el 28 de octubre se quedaron sin electricidad unos 15 000 hogares; la nieve y los árboles caídos cortaron unas veinte carreteras [1]. Dos días después la luz había vuelto a casi todas partes, pero 820 clientes seguían esperando: 500 en Somiedo y 320 en Lena, en el tramo entre Bueyes y Pajares [2, 3].

Para nosotros, lo importante de esta historia no es la cifra grande, sino la pequeña. Quince mil hogares recuperaron la luz pronto, mientras que unos cientos esperaron más que nadie, y 320 de ellos, en un mismo tramo junto al puerto. Por qué ocurre esto se ve bien en el parte del 112 Asturias sobre otra nevada, la de febrero de ese mismo año. Entonces pudieron quedarse sin luz unos 10 000 clientes, de ellos unos 2500 en Mieres, Aller y Lena, y el servicio señaló como dificultad principal no la reparación en sí, sino el camino hasta el lugar de la avería: árboles caídos, desprendimientos, puertos cerrados [4]. Una línea se repara pronto allí donde se llega pronto, y quienes más esperan son los que viven junto a la línea y lejos de la ayuda.

Las dos condiciones se pueden ver en el mapa mucho antes de cualquier nevada. Sabemos dónde están los edificios, por dónde pasan las líneas, dónde están los parques de bomberos y por qué carreteras se sale de ellos. Por tanto, la lista de esos edificios se puede preparar un día tranquilo y no la noche de la avería, y de esa idea nació la pregunta del libro: **¿qué edificios residenciales están cerca de las líneas eléctricas aéreas y cuánto tarda en llegar la ayuda hasta ellos?**

## Con qué frecuencia ocurre

Podríamos pensar que 2018 fue una excepción, pero los datos del 112 Asturias dicen otra cosa. Entre el 15 de junio de 2012 y el 19 de noviembre de 2026 el servicio registró 35 461 incidencias relacionadas con árboles y líneas, y las hay en los 78 municipios de la región; solo en Lena son 617 [5].

Estas cifras hay que leerlas con cuidado, y el propio servicio lo advierte. Son llamadas, no daños comprobados, y una misma incidencia puede figurar en la tabla bajo varios tipos: por ejemplo, como árbol en la carretera y como árbol sobre los conductores [5]. Y el árbol que cayó donde no había nadie para llamar no entró en la tabla. Por eso no podemos decir «en Lena cayeron 617 árboles». Podemos decir otra cosa, y basta: en estas montañas los árboles, las líneas y las carreteras chocan de forma constante, año tras año, y no solo en los grandes temporales.

## Por qué hace falta código

Somos ingenieros de campo; los mapas y QGIS los conocemos. Y, para ser sinceros, la respuesta para Lena sola se puede obtener sin nada de código: cargar las líneas y los edificios, construir una franja alrededor de las líneas y seleccionar los edificios que caen dentro. Es trabajo de una tarde.

El código hace falta cuando esa tarde hay que repetirla. En Asturias hay 78 municipios, y hacer lo mismo con el ratón setenta y ocho veces es la forma segura de equivocarse en algún sitio sin notarlo. Además, los datos cambian: el mapa de líneas de OpenStreetMap se edita continuamente, el catastro se actualiza, y al cabo de medio año habría que hacerlo todo de nuevo.

Pero para nosotros pesa más la tercera razón. Del trabajo con el ratón queda el resultado, pero no queda el método con el que se obtuvo: nadie, tampoco nosotros, podrá comprobar después qué se hizo exactamente. El código es precisamente el método puesto por escrito. Se puede leer, ejecutar otra vez, ejecutar en otro municipio y encontrarle un error. Para un trabajo en el que la gente tiene que confiar, esto es, a nuestro juicio, lo principal.

Por eso construimos una herramienta para QGIS. Se llama **LineReach**, y al final del libro será un complemento que cualquiera podrá instalar. Y por el camino aprenderemos lo que todavía no sabemos hacer: escribir código.

## Qué entendemos por «cerca»

Lo primero que se nos ocurre es tomar la distancia de la norma. La norma española de líneas aéreas prohíbe construir en la franja situada bajo los conductores más un margen a cada lado, y ese margen se calcula así [6]:

```
strip_m = max(3.3 + d_el, 5.0)
```

Aquí `strip_m` es el margen hacia fuera desde el conductor extremo, en metros; `d_el` es la distancia eléctrica de la tabla de la norma, que depende de la tensión: 1,70 m para una línea de 220 kV y 2,80 m para una de 400 kV; y `max(…, 5.0)` significa que el margen nunca es menor de cinco metros. Con los números puestos, para todas las líneas de hasta 220 kV salen 5,0 m, y para 400 kV, 6,1 m.

Resulta que la línea más débil y la más potente se diferencian, según la norma, en solo 1,1 metros. Y la propia línea está dibujada en el mapa con un error de varios metros: según las especificaciones de la base BTN, el error medio cuadrático de posición es de 3 metros, y el máximo, de 5 metros [7]. Si repartimos los edificios con un límite así, aparentamos una precisión que los datos no tienen. Por eso lo hacemos de forma más sencilla y más honesta: repartimos los edificios por distancia en cinco grupos: hasta 10 metros, de 10 a 25, de 25 a 50, de 50 a 100 y más de cien. Un edificio del primer grupo no incumple la norma; es simplemente un lugar que merece mirarse con más atención.

## Una red en dos mapas

Las líneas eléctricas de España están en dos fuentes abiertas: el mapa de OpenStreetMap y la base BTN del Instituto Geográfico Nacional (IGN). Pensábamos elegir la mejor de las dos, y el cálculo de prueba del 29 de noviembre de 2026 mostró que no se puede elegir.

En longitud total las fuentes casi coinciden: en Lena, 205,1 km de líneas en una y 202,5 km en la otra. Pero cuando miramos qué edificios residenciales están a menos de 25 metros de una línea, salieron 153 edificios según la primera fuente, 156 según la segunda y solo 81 según las dos a la vez; en total, 228 [8]. Es decir, cada fuente conoce líneas que la otra no conoce y, de tomar solo una, habríamos perdido aproximadamente un tercio de esos edificios sin llegar a saberlo. Nos parece la lección más útil del cálculo de prueba: «casi la misma longitud» no significa en absoluto «las mismas líneas».

Por eso la herramienta toma las dos fuentes a la vez y busca para cada edificio la línea más cercana de cualquiera de ellas. Y los lugares donde las fuentes discrepan los muestra en un mapa aparte: ahí conviene que alguien salga a comprobarlo sobre el terreno. El propio cálculo de prueba lo recorreremos de nuevo en el libro, paso a paso, y si las cifras salen distintas, así lo escribiremos.

## Cuánto se tarda en llegar

Para cada edificio calculamos cuántos minutos se tarda en llegar hasta él desde el parque de bomberos más cercano: de día, desde cualquiera; de noche, solo desde los que tienen guardia las 24 horas. Sobre esta cifra hay que decir la verdad desde el principio: siempre es menor que la real. Calculamos solo el trayecto por carretera, sin el tiempo de recepción de la llamada ni de salida de la dotación, sin nieve y sin un árbol atravesado, y con temporal se tarda más. Por eso la llamamos estimación por defecto y no la presentamos como tiempo de llegada.

## Cómo lo comprobaremos

Lo más fácil en un trabajo así es obtener un mapa bonito y creérselo. Para que no ocurra, escribimos las reglas de comprobación antes de calcular la primera distancia; están en un repositorio abierto, y la fecha de la anotación se ve allí [9].

Las reglas son sencillas. Las distancias las contrastaremos con fotografías aéreas en edificios elegidos al azar, y el número de viviendas, con un recuento oficial independiente. Las sumas por partes del municipio deben coincidir exactamente con la suma total. Algunas rutas las calcularemos a mano para comprobar el tiempo de viaje. Ejecutaremos la herramienta en otro municipio, Cabrales, sin cambiar el código. Y, por último, lo recalcularemos todo con otros límites de grupo y otras velocidades en las carreteras, para ver si la respuesta se sostiene o se desmorona con cambios pequeños. Si alguna comprobación no se supera, eso también es un resultado, y estará en el libro.

## Qué no dirá la herramienta

No dirá si un árbol caerá sobre la línea: muestra a quién afectará una avería si se produce, no lo probable que es. Tampoco dirá quién exactamente se quedará sin luz, porque para eso hace falta el esquema de conexión de las líneas, y no es abierto. Tampoco comprueba si se cumple la norma: para eso hacen falta los conductores reales y su flecha, no una línea en el mapa.

Y no cuenta personas, sino viviendas: tantas como figuran en el catastro. Parte de los edificios está vacía, así que las personas suelen ser menos. Por último, el mapa con cada edificio se queda en manos de quien ejecuta la herramienta: en el libro y en los resultados abiertos solo habrá totales por subáreas, y donde haya menos de cinco edificios no habrá cifra alguna.

## A quién le sirve

La empresa propietaria de las líneas tiene que decidir qué tramos inspeccionar y despejar primero, y lo razonable es empezar por aquellos con más viviendas cerca y a los que más se tarda en llegar. A los bomberos y al 112 les resulta útil saber, antes del temporal, qué edificios junto a las líneas están más lejos de la ayuda. El municipio necesita la imagen de conjunto: en qué partes de su territorio coinciden las dos condiciones.

Y a nosotros nos hace la misma falta. Al final tendremos una herramienta que funciona y la destreza por la que está escrito el libro: tomar una tarea, dividirla en pasos, escribir esos pasos en código y comprobar lo que ha salido.

## Cómo está organizado el libro

Empezamos desde cero y no nos saltamos nada. Primero acordamos qué construimos exactamente; después preparamos el puesto de trabajo. Luego aprendemos la base del lenguaje Python, y además con las cifras del propio proyecto: la primera fórmula que escribiremos en código es esa misma franja de la norma. A continuación vemos cómo está hecho QGIS por dentro y cómo manejarlo desde el código. Y después viene el proyecto en sí: líneas, edificios, distancias, la primera versión que funciona, carreteras y tiempo de viaje, comprobaciones y, por fin, el complemento.

Cada lección trata un solo tema, desarrollado hasta el final, con código que hemos ejecutado nosotros mismos. Los errores con los que tropezamos se quedan en el texto, porque con ellos es como más rápido se aprende. Y en cada lección se dice qué hay que sustituir para hacer lo mismo en el municipio propio. Qué hace falta para trabajar y cómo está organizada una lección lo cuenta la página siguiente, «Cómo trabajar con este libro».

## Notas y fuentes

1. El Independiente, «El temporal deja en España apagones, cortes de vías y trenes interrumpidos», 28.10.2018. <https://www.elindependiente.com/?p=386542> (consultado el 01.12.2026).
2. La Voz del Trubia, «Quirós, Teverga y gran parte de Somiedo recuperan la luz», 30.10.2018. <https://lavozdeltrubia.es/2018/10/30/quiros-teverga-y-gran-parte-de-somiedo-recuperan-la-luz/> (consultado el 01.12.2026).
3. Público, «Menorca recupera la electricidad pero más de 800 asturianos siguen sin luz por el temporal», octubre de 2018. <https://www.publico.es/sociedad/menorca-recupera-electricidad-pero-800-asturianos-siguen-luz-temporal.html> (consultado el 01.12.2026).
4. 112 Asturias, «El 112 Asturias coordinará las actuaciones para el restablecimiento del suministro eléctrico y telefónico», febrero de 2018. <https://www.112asturias.es/112-asturias-coordinara-actuaciones-para-restablecimiento-suministro-electrico-telefonico> (consultado el 01.12.2026).
5. Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026. Número de incidencias por día, municipio y tipo, 15.06.2012–19.11.2026; datos obtenidos mediante solicitud. Las sumas son cálculo nuestro a partir de estos datos.
6. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: apartado 5.2, tabla 15, y apartado 5.12.2. BOE-A-2008-5269, texto consolidado. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (consultado el 02.12.2026). Explicaciones: «Guía Técnica de Aplicación ITC-LAT 07», Ministerio de Industria, edición 2, abril de 2019.
7. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», sección 4.1 «Exactitud posicional»: 4.1.1, error medio cuadrático de 3 m; 4.1.2, error máximo de 5 m. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026).
8. LineReach, supuestos (`docs/ASSUMPTIONS.md`, A3) y registro de datos (`docs/DATA.md`). <https://github.com/ElviraGD-lab/linereach> Datos: © OpenStreetMap contributors (ODbL 1.0); BTN CC-BY 4.0 ign.es; Dirección General del Catastro, INSPIRE Buildings.
9. LineReach, reglas de comprobación (`CHECKS.md`); primera anotación: 19.11.2026. <https://github.com/ElviraGD-lab/linereach>
