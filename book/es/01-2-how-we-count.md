---
title: "Cómo calculamos y cómo sabremos que podemos fiarnos del cálculo"
---

## Dónde lo dejamos

Hemos acordado qué construimos. La pregunta de la herramienta, tres usuarios, seis resultados, lo que recibe como entrada y lo que no hace: todo eso está decidido, aunque de momento solo de palabra. Código no hay. Y, si nos fijamos, nuestras decisiones dicen *qué* calcula la herramienta, pero casi nada de *cómo*.

## Qué queremos saber

En esta lección hay dos preguntas. La primera: cómo medimos exactamente. Desde dónde y hasta dónde calculamos la distancia, por qué repartimos los edificios en intervalos y dónde están sus límites, qué hacemos con que las líneas estén en dos mapas. La segunda pregunta: cómo sabremos después que podemos fiarnos de las cifras que salgan.

La segunda pregunta parece prematura, porque todavía no hay nada que comprobar. Pero en ella está precisamente la idea principal de la lección: las reglas de comprobación se escriben antes de que aparezca el primer resultado. Al terminar la lección tendremos una regla para los intervalos, una lista de simplificaciones con el sentido en que cada una desplaza la respuesta, y seis reglas de comprobación.

## Datos de partida

| Qué | Fuente | Fecha | Dónde |
|---|---|---|---|
| Margen desde el conductor y tabla de distancias eléctricas | Real Decreto 223/2008, ITC-LAT 07 | texto consolidado del BOE | apartados 5.2 y 5.12.2 |
| Precisión de las líneas en el mapa BTN | especificación de la base BTN, IGN | consultado el 02.12.2026 | apartado 4.1 |

Las distancias van siempre en metros, en el sistema de referencia de coordenadas EPSG:25830 (ETRS89 / UTM, huso 30 norte). Lena cae entera en esta proyección, y en ella una distancia en el mapa son metros sobre el terreno, con un error que para lo que necesitamos se puede despreciar. Si calculáramos en grados, la «distancia» saldría en fracciones de grado, y ahí un grado de longitud no son tantos metros como un grado de latitud.

## La distancia: desde dónde y hasta dónde

Empezamos por el edificio. En el catastro, cada edificio tiene un contorno, y la distancia la medimos desde el contorno, es decir, desde la fachada más cercana, no desde el centro del edificio. La diferencia no tiene nada de académica. Imaginemos un edificio alargado cuya fachada lateral casi toca la línea. Su centro puede quedar unos quince o veinte metros más lejos de la línea que esa fachada. Si medimos desde el centro, un edificio que está pegado a los conductores se irá al segundo o al tercer intervalo.

Ahora la línea. En los datos abiertos, una línea aérea es un solo trazo, dibujado más o menos por el eje, de apoyo a apoyo. Pero los conductores cuelgan de crucetas a los lados del eje, y en las líneas potentes el conductor extremo está bastante apartado. Por tanto, la distancia real del edificio al conductor más cercano es menor que la que obtenemos hasta el trazo del mapa. No podemos corregirlo: cómo son las crucetas, los datos abiertos no lo guardan. Pero sabemos hacia qué lado nos equivocamos: en realidad, los edificios están más cerca de los conductores de lo que dirá el cálculo, y esto afecta sobre todo a las líneas más potentes (supuesto A2 [1]).

## Por qué intervalos y no el límite de la norma

La norma de líneas aéreas prohíbe construir en la franja bajo los conductores, ampliada a cada lado con un margen (apdo. 5.12.2 [2]). En el código escribiremos ese margen así:

```
strip_m = max(3.3 + d_el, 5.0)
```

En la propia norma se escribe como `Dadd + Del`. Del es la distancia mínima en el aire a la que un conductor en tensión todavía no provoca una descarga sobre un objeto puesto a tierra. Dadd es una distancia adicional para que una persona o un objeto no quede a menos de Del del conductor; vale 3,3 metros (apdos. 5.2 y 5.12.2 [2]). En nuestra escritura, Del pasa a ser `d_el`; Dadd, el número 3.3; y `max(…, 5.0)` significa que el margen nunca es menor de cinco metros.

Del depende de la tensión. La norma lo da en la tabla 15 según la tensión más elevada de la red, `Us` (apdo. 5.2 [2]):

| Línea | `Us`, kV | `d_el`, m | `3.3 + d_el`, m | `strip_m`, m |
|---|---|---|---|---|
| 20 kV | 24 | 0,22 | 3,52 | 5,0 |
| 220 kV | 245 | 1,70 | 5,00 | 5,0 |
| 400 kV | 420 | 2,80 | 6,10 | 6,1 |

De la línea más corriente a la más potente, el margen cambia solo 1,1 metros. Ahora lo comparamos con la precisión del mapa. Según la especificación de la base BTN, el error medio cuadrático de posición de los puntos claramente identificables es de 3 metros, y el máximo, de 5 metros [3]; en las líneas que cruzan el bosque probablemente es mayor. Qué precisión tiene el mapa de OpenStreetMap aquí, en Lena, nadie lo puede decir de antemano: lo sabremos nosotros mismos cuando lo comparemos con la BTN. Pero ya está claro que una dispersión de varios metros es mayor que la diferencia entre los márgenes de la norma. Repartir los edificios con un límite de 5 o de 6,1 metros con semejante dispersión sería fingir que sabemos más de lo que sabemos.

Por eso repartimos los edificios en cinco intervalos:

| Intervalo | Desde, m | Hasta, m | Cómo lo llamamos |
|---|---|---|---|
| 1 | 0 | 10 | bajo los conductores o junto a ellos |
| 2 | 10 | 25 | muy cerca |
| 3 | 25 | 50 | cerca |
| 4 | 50 | 100 | a poca distancia |
| 5 | 100 | — | más de 100 m |

De dónde salen estas cifras, mejor decirlo sin rodeos. El primer intervalo, hasta 10 metros, lo hemos hecho a propósito el doble de ancho que el error máximo de la BTN. Así, un edificio pegado a la línea no saldrá del primer intervalo solo porque la línea se haya dibujado cinco metros más allá. Los demás límites se van duplicando aproximadamente. Es una elección nuestra, no un requisito de la norma ni el resultado de un cálculo. Precisamente porque los límites los hemos elegido nosotros, entre las reglas de comprobación habrá un recálculo con otros límites: si la respuesta depende mucho de ellos, necesitamos saberlo. Los límites no los escribiremos en el código, sino en un archivo de configuración aparte, de modo que, para recalcular, baste con corregir una línea.

Queda un detalle que en el código se convierte en error. Un edificio situado justo a 25 metros, ¿está en el segundo intervalo o en el tercero? Lo decidimos así: el límite inferior entra en el intervalo y el superior no. Escrito como condición:

```
from_m <= distance_m < to_m
```

Así, 25 metros es el tercer intervalo; exactamente 100 metros, el quinto; y cada edificio cae en un único grupo. El quinto intervalo no tiene límite superior.

## Dos mapas de líneas: qué ganamos y qué perdemos

Las líneas eléctricas de toda España están en dos mapas abiertos, OpenStreetMap y BTN (para Asturias hay además un tercero, regional, que compararemos aparte), y no sabemos de antemano si muestran la misma red. Puede que alguna línea solo la conozca uno de los mapas. Por eso, para cada edificio buscaremos la línea más cercana en cualquiera de los dos mapas y anotaremos en cuál ha aparecido.

Esta decisión tiene dos caras, y conviene ver las dos. Perdemos menos edificios: una línea que se le ha escapado a un mapa puede aparecer en el otro. Pero también podemos añadir de más. Si en uno de los mapas ha quedado una línea que ya no existe, o un cable subterráneo está dibujado como línea aérea, junto a ella aparecerán edificios «de más» (supuesto A4 [1]). Donde los mapas discrepan no lo escondemos, sino que lo mostramos en un mapa de completitud aparte. Son lugares que merece la pena comprobar sobre el terreno. Cuánto discrepan los mapas aquí, en Lena, lo sabremos cuando los descarguemos y los comparemos.

## Hacia qué lado nos equivocamos

Un cálculo así no se puede hacer sin ninguna simplificación. Pero de cada simplificación se puede decir hacia qué lado desplaza la respuesta, y entonces se entiende cómo leer el resultado:

| Simplificación | Hacia dónde desplaza la respuesta |
|---|---|
| distancia al trazo del mapa, no al conductor extremo | los edificios están en realidad más cerca: la cercanía está **subestimada** |
| ninguno de los dos mapas recoge la línea | los edificios junto a ella no entran en el cálculo: el número de edificios está **subestimado** |
| un cable subterráneo dibujado como línea aérea | edificios de más: el número está **sobrestimado** |
| tiempo solo de trayecto, sin recepción de la llamada, salida de la dotación, nieve ni árboles | el tiempo real es mayor: el tiempo está **subestimado** |
| viviendas en lugar de personas | en ambos sentidos: en una vivienda vive una familia, y una casa vacía no suma a nadie; no es un error del recuento, sino otra magnitud |

La mayoría de las filas rebajan la respuesta: en realidad, los edificios junto a las líneas no son menos de los que contemos, y no se tarda menos en llegar hasta ellos. Dos cosas la inflan. La primera, los cables subterráneos dibujados como líneas aéreas; sobre todo en los centros de los pueblos, donde las líneas se entierran con más frecuencia (supuesto A4 [1]). La segunda, una línea que sigue en uno de los mapas aunque sobre el terreno ya no exista. Y el error de posición de la línea acerca o aleja el edificio, en los dos sentidos. Por eso «por lo menos, tantos» es una lectura honesta para la mayoría de nuestras cifras, pero no para todas, y donde no sirva lo diremos aparte.

## Por qué las reglas de comprobación se escriben de antemano

Imaginemos que primero calculamos, miramos el mapa y solo después ideamos cómo comprobarlo. Casi seguro que elegiríamos las comprobaciones que el mapa supera. No por falta de honradez, sino porque ya conocemos la respuesta y, sin querer, nos ajustamos a ella. Por eso en ciencia el plan de comprobación se escribe de antemano y después se muestra junto con el resultado.

Nosotros haremos lo mismo. Las reglas de comprobación las escribimos ahora, antes del primer cálculo, y las guardaremos de forma que se vea la fecha en que se escribieron. Las nuestras se escribieron el 19 de noviembre de 2026: ese día no habíamos procesado ninguna capa para la herramienta, y qué datos había ya en el disco lo dice el propio archivo de reglas [4]. Abajo están tal como rigen ahora: desde entonces algunas se han precisado, y cada cambio está anotado allí mismo, con fecha y motivo. Son seis, y de cada una se dice de antemano qué cuenta como fallo:

| Qué comprobamos | Cómo | Qué cuenta como fallo |
|---|---|---|
| Distancias | muestra aleatoria de edificios cerca de las líneas y lejos de ellas, a ojo sobre la ortofoto del PNOA | en la ortofoto el edificio está claramente en otro intervalo que en el cálculo |
| Sumas | viviendas por subáreas frente a viviendas por edificios | las sumas no coinciden exactamente |
| Viviendas | viviendas del catastro frente a un recuento oficial independiente del mismo territorio | grandes discrepancias que no sabemos explicar |
| Tiempo de viaje | varias rutas a mano y comparación con un calculador de rutas independiente (openrouteservice) en una muestra aleatoria de pares «parque–edificio» | un tiempo de otro orden de magnitud |
| Portabilidad | la misma herramienta en Cabrales sin cambiar el código | hay que cambiar el código |
| Robustez | recálculo con otros límites de intervalo y otras velocidades | la lista de tramos de línea prioritarios cambia por completo |

La ortofoto del PNOA de la primera fila son fotografías aéreas de toda España ajustadas al mapa, de modo que con ellas se pueden medir distancias; las publica el IGN [5]. El calculador de rutas independiente de la cuarta fila también traza las rutas sobre las carreteras de OpenStreetMap. Por eso comprueba nuestra red de carreteras, el método de cálculo y las velocidades, pero no las propias carreteras, y así lo diremos en todos los sitios donde mostremos el resultado [4].

Las reglas se pueden cambiar, pero solo a la vista: cada cambio se anota con fecha y motivo. Si una regla cambia después de que hayan aparecido resultados, hay que mostrarlos con las dos versiones de la regla.

## Dato curioso

En la misma parte de la norma que habla de los edificios hay dos casos que no suelen recordarse. Primero, la franja es una prohibición de nueva construcción, pero, por acuerdo mutuo entre las partes, la línea puede pasar incluso por encima de un edificio. Entonces la norma exige una distancia vertical hasta el conductor: 5,5 metros más Del, y no menos de 6 metros, sobre puntos accesibles a las personas, y 3,3 metros más Del, y no menos de 4 metros, sobre puntos no accesibles (apdo. 5.12.2 [2]). Así que un edificio de nuestro primer intervalo puede estar ahí con toda legalidad. Segundo, para los cables de comunicación de fibra óptica que se cuelgan de los apoyos de las líneas, Del se toma igual a cero: no conducen corriente. Esto no está en la propia norma; es una aclaración de la guía del ministerio (pág. 67 [6]).

## Secretos del programador

Las cifras que pueden cambiar no se escriben dentro del código. Los límites de los intervalos estarán en un archivo CSV aparte, y para recalcularlo todo con otros límites bastará con cambiar una línea de ese archivo. El código no se toca, y así tampoco se rompe por accidente. La comprobación de robustez de nuestra lista se hará precisamente así.

Las reglas de comprobación, los supuestos y la configuración se guardan junto al código y bajo control de versiones, en git. Cada cambio tiene allí fecha y descripción, y dentro de un año el historial permitirá reconstruir qué se decidió y cuándo. El comando `git log` muestra ese historial. Lo usaremos cuando lleguemos a git.

## Términos nuevos

| Término | Qué es |
|---|---|
| projected CRS | sistema de referencia de coordenadas proyectado: en el plano, con las distancias en metros (en nuestro caso, EPSG:25830) |
| positional error | error de posición: cuánto está desplazado un objeto del mapa respecto al terreno |
| Del | distancia mínima en el aire entre el conductor y un objeto puesto a tierra a la que todavía no hay descarga; depende de la tensión |
| Dadd | distancia adicional a Del para que una persona o un objeto no se acerque al conductor a menos de Del; 3,3 m |
| Us | tensión más elevada de la red, según la cual se elige Del (24 kV para una línea de 20 kV) |
| bias | sesgo: error sistemático, un desplazamiento de la respuesta siempre hacia el mismo lado |
| lower bound | límite inferior: el valor real no es menor que este |
| half-open interval | intervalo semiabierto: el límite inferior entra en él y el superior no: `from_m <= d < to_m` |
| pre-registration | registro previo: reglas de comprobación escritas antes del cálculo |

## Si algo falla

**Distancia desde el centro del edificio.** Si en el cálculo entra el centro y no el contorno, los edificios junto a la línea se dispersarán por los intervalos lejanos. Comprobarlo es sencillo: un edificio que en el mapa casi toca la línea debe tener una distancia cercana a cero, no de diez o quince metros.

**Distancia en grados.** Si una de las capas se ha quedado en un sistema de referencia de coordenadas en grados, por ejemplo EPSG:4326, en el que llegan los datos de OpenStreetMap, la «distancia» saldrá como un número del tipo 0,0002. No son metros, y un resultado así se nota enseguida por el orden de magnitud.

**Edificio en el límite de un intervalo.** Si la condición se escribe como `from_m <= d <= to_m`, un edificio situado justo a 25 metros encajará en dos intervalos a la vez, y la suma por intervalos superará el número de edificios. Detectarlo es sencillo: se suman los edificios de todos los intervalos y se compara con su número total; las dos cifras tienen que coincidir exactamente.

**Una regla cambiada a escondidas después del cálculo.** El error más difícil de ver: el resultado no gustó y el límite de un intervalo se «retocó un poco». Para que no ocurra, cualquier cambio de las reglas se anota con fecha y motivo, y el resultado se muestra con las dos versiones.

## Sus datos

Todo esto se puede comprobar con las propias manos antes del código. Solo hace falta QGIS: si ya está instalado en el ordenador, sirve cualquier versión; si no, vuelva a este ejercicio cuando lo instale.

Añada al mapa dos fondos. El mapa de OpenStreetMap: en el panel **Browser**, despliegue **XYZ Tiles** y haga doble clic en **OpenStreetMap**. La ortofoto del PNOA: abra **Layer → Add Layer → Add WMS/WMTS Layer…**, pulse **New**, dé un nombre a la conexión, por ejemplo `PNOA`, escriba en el campo **URL** la dirección `https://www.ign.es/wms-inspire/pnoa-ma`, pulse **Connect**, elija la capa `OI.OrthoimageCoverage` y añádala al mapa [5].

Busque su municipio y un sitio donde una línea pase junto a edificios. Con la herramienta **Measure Line**, mida sobre la ortofoto la distancia desde la fachada más cercana hasta el apoyo, o hasta los conductores si se ven en la imagen. Después desmarque la capa de la ortofoto en el panel **Layers**, para que debajo se vea el mapa de OpenStreetMap, y mida la distancia desde esa misma fachada hasta la línea dibujada en él, si aparece. La diferencia entre las dos cifras es justamente el error de posición del que hablábamos. De paso, mire el código del sistema de referencia de coordenadas del proyecto, en la esquina inferior derecha de la ventana de QGIS. Si es EPSG:3857, como el del mapa de OpenStreetMap, o un sistema en grados, haga clic en el código y elija el sistema métrico de su región: para la España peninsular, por ejemplo, EPSG:25830, y para Canarias, el suyo propio.

## Tres preguntas para pensar

1. ¿Por qué la distancia a la línea del mapa hace que nuestra estimación de la cercanía quede por debajo y no por encima?

:::{dropdown} Respuesta
La línea del mapa es, aproximadamente, el eje, de apoyo a apoyo, y los conductores cuelgan a los lados de él, en las crucetas. El conductor extremo está más cerca del edificio que el eje, así que la distancia real al conductor es menor que la calculada. En realidad, los edificios están más cerca de los conductores de lo que muestra el cálculo.
:::

2. ¿Para qué escribir las reglas de comprobación antes del cálculo, si basta con tenerlas en la cabeza?

:::{dropdown} Respuesta
Porque, al ver el resultado, sin querer ajustamos la comprobación a él y elegimos las comprobaciones que supera. Una regla escrita y con una fecha visible nos demuestra a nosotros, y a cualquier otro, que la regla apareció antes que el resultado y no se hizo a medida.
:::

3. ¿Cómo puede el uso de dos mapas de líneas a la vez reducir un error y, al mismo tiempo, añadir otro nuevo?

:::{dropdown} Respuesta
Lo reduce porque una línea que se le ha escapado a un mapa puede estar en el otro, y los edificios junto a ella no se pierden. Lo añade porque cualquier línea sobrante en cualquiera de los mapas, por ejemplo una desmantelada o subterránea, también pasará a ser «la más cercana», y junto a ella aparecerán edificios de más. Por eso los lugares donde los mapas discrepan los mostramos aparte.
:::

## Tres ejercicios

Todavía no tenemos código, así que los ejercicios vuelven a ser en papel.

1. Distancias de siete edificios a la línea más cercana: 4,2 m; 10,0 m; 24,9 m; 25,0 m; 99,99 m; 100 m; 250 m. Con la regla `from_m <= distance_m < to_m` y nuestros límites, determine el intervalo de cada edificio.

:::{dropdown} Respuesta
4,2 m: intervalo 1 (0–10); 10,0 m: intervalo 2 (10–25), porque el límite inferior entra; 24,9 m: intervalo 2; 25,0 m: intervalo 3 (25–50); 99,99 m: intervalo 4 (50–100); 100 m: intervalo 5, que no tiene límite superior; 250 m: también intervalo 5. Cada edificio ha caído en un único intervalo, y la suma por intervalos es siete.
:::

2. De los seis resultados de LineReach, elija el que necesita la distribuidora y el que se puede publicar sin problema para los vecinos. ¿Por qué esos?

:::{dropdown} Respuesta
La distribuidora necesita los tramos de línea: decide qué tramos inspeccionar y despejar primero, y le importan las viviendas cercanas a cada tramo y el tiempo que se tarda en llegar allí. Para los vecinos sirve la malla de zonas: en ella se ve dónde coinciden la cercanía a las líneas y la lejanía de la ayuda, pero no se distingue ningún edificio concreto. La capa con cada edificio se queda en manos de quien ejecuta la herramienta.
:::

3. Supongamos que en el mapa BTN una línea se aparta 5 metros de su posición real, como el error máximo según la especificación de la base. En el mapa, un edificio está a 8 metros de la línea. ¿Entre qué valores puede estar la distancia real, y en qué intervalos puede caer el edificio? ¿Y si en el mapa estuviera a 3 metros?

:::{dropdown} Respuesta
Si la línea está desplazada 5 metros hacia el edificio o en sentido contrario, la distancia real está entre 8 − 5 = 3 y 8 + 5 = 13 metros. Por tanto, en realidad el edificio puede estar tanto en el primer intervalo (hasta 10 m) como en el segundo (de 10 a 25 m). Para 3 metros en el mapa sale de 0 a 8 metros (una distancia no puede ser menor que cero), es decir, el edificio está con seguridad en el primer intervalo. De aquí se ve por qué el primer intervalo es el doble de ancho que el error máximo: un edificio que en el mapa está casi junto a la línea no sale de él por un error de dibujo.
:::

## Notas y fuentes

1. LineReach, supuestos (`docs/ASSUMPTIONS.md`), A2 y A4. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
2. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: apartado 5.2 (Del, Dpp, Dadd; tabla 15) y apartado 5.12.2. BOE-A-2008-5269, texto consolidado. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (consultado el 02.12.2026).
3. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», apartado 4.1 «Exactitud posicional»: 4.1.1, error medio cuadrático de 3 m; 4.1.2, error máximo de 5 m; ambos valores se miden en puntos claramente identificables, al menos 40 por hoja MTN50, frente a una referencia de 50 cm de precisión. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026).
4. LineReach, reglas de comprobación (`CHECKS.md`). <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
5. IGN, servicio de mapas WMS de ortofotos PNOA (`pnoa-ma`), descripción del servicio (GetCapabilities): capa `OI.OrthoimageCoverage`, «Ortofotos PNOA máxima actualidad». <https://www.ign.es/wms-inspire/pnoa-ma?request=GetCapabilities&service=WMS> (consultado el 27.12.2026).
6. Ministerio de Industria, Comercio y Turismo, «Guía Técnica de Aplicación ITC-LAT 07: Líneas aéreas con conductores desnudos», edición 2, abril de 2019, pág. 67: aclaración a la norma. Sección del ministerio sobre líneas de alta tensión: <https://industria.gob.es/Calidad-Industrial/seguridadindustrial/instalacionesindustriales/lineas-alta-tension/Paginas/lineas-alta-tension.aspx> (consultado el 27.12.2026).
