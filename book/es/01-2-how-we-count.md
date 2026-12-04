---
title: "Cómo calculamos y cómo sabremos que podemos fiarnos del cálculo"
---

## Dónde lo dejamos

Tenemos el pliego de condiciones de LineReach en una página: la pregunta, tres usuarios, seis resultados, lo que la herramienta recibe como entrada y lo que no hace. Está en el repositorio de la herramienta, en el archivo `docs/SPEC.md`. Código seguimos sin tener. El pliego de condiciones dice *qué* calcula la herramienta, pero casi no dice nada de *cómo*.

## Qué queremos saber

En esta lección hay dos preguntas. La primera, cómo medimos exactamente: desde dónde y hasta dónde calculamos la distancia, por qué repartimos los edificios en intervalos y dónde están sus límites, qué hacemos con dos fuentes de líneas. La segunda, cómo sabremos después que podemos fiarnos de las cifras que salgan.

A primera vista, la segunda pregunta parece prematura: todavía no hay nada que comprobar. Pero en ella está precisamente la idea principal de la lección: las reglas de comprobación se escriben antes de que aparezca el primer resultado. Al terminar la lección tendremos una regla para los intervalos, una lista de simplificaciones con el sentido en que cada una desplaza la respuesta, y seis reglas de comprobación.

## Datos de partida

| Qué | Fuente | Fecha | Dónde |
|---|---|---|---|
| Fórmula y tabla de la norma | Real Decreto 223/2008, ITC-LAT 07 | texto consolidado del BOE | apartados 5.2 y 5.12.2 |
| Coincidencia de las líneas de OSM y BTN en Lena | cálculo de prueba con OpenStreetMap y BTN | 29.11.2026 | `linereach/docs/ASSUMPTIONS.md`, A3 |
| Límites de los intervalos | archivo de configuración de la herramienta | 29.11.2026 | `linereach/config/distance_bands.csv` |
| Reglas de comprobación | reglas escritas antes del cálculo | 19.11.2026 | `linereach/CHECKS.md` |

Las distancias van siempre en metros, en el sistema de referencia de coordenadas EPSG:25830 (ETRS89 / UTM, huso 30 norte). Es una proyección en la que Lena cae entera y en la que una distancia en el mapa son metros sobre el terreno, con un error que para lo que necesitamos se puede despreciar. Si calculáramos en grados, la «distancia» saldría en fracciones de grado, y ahí un metro en longitud no equivale a un metro en latitud.

## La distancia: desde dónde y hasta dónde

Empezamos por el edificio. En el catastro, cada edificio tiene un contorno, y la distancia la medimos desde el contorno, es decir, desde la fachada más cercana, no desde el centro del edificio. La diferencia no es académica. En un edificio alargado, el centro puede quedar quince o veinte metros más lejos de la línea que su fachada lateral, y entonces un edificio que casi toca la línea caería, por el centro, en el segundo o el tercer intervalo.

Ahora la línea. En los datos abiertos, una línea aérea es un solo trazo, dibujado más o menos por el eje, de apoyo a apoyo. Pero los conductores cuelgan de crucetas a los lados del eje, y en las líneas potentes el conductor extremo puede estar bastante apartado. Por tanto, la distancia real del edificio al conductor más cercano es menor que la que obtenemos hasta el trazo del mapa. No podemos corregirlo: los datos abiertos no guardan la geometría de las crucetas. Pero sabemos hacia qué lado nos equivocamos: los edificios están en realidad más cerca de los conductores de lo que dirá el cálculo, y esto afecta sobre todo a las líneas más potentes [3, A2].

## Por qué intervalos y no el límite de la norma

La norma de líneas aéreas prohíbe construir en la franja bajo los conductores, ampliada a cada lado con un margen [1, apdo. 5.12.2]:

```
strip_m = max(3.3 + d_el, 5.0)
```

En la propia norma, esta fórmula se escribe como `Dadd + Del`. Del es la distancia mínima en el aire a la que un conductor en tensión todavía no provoca una descarga sobre un objeto puesto a tierra. Dadd es una distancia adicional para que una persona o un objeto no quede a menos de Del del conductor; vale 3,3 m [1, apdos. 5.2 y 5.12.2]. En nuestro código serán `d_el` y el número 3.3, y `max(…, 5.0)` expresa que el margen nunca es menor de cinco metros.

Del depende de la tensión, y la norma lo da en la tabla 15 según la tensión más elevada de la red, `Us` [1, apdo. 5.2]:

| Línea | `Us`, kV | `d_el`, m | `3.3 + d_el`, m | `strip_m`, m |
|---|---|---|---|---|
| 20 kV | 24 | 0,22 | 3,52 | 5,0 |
| 220 kV | 245 | 1,70 | 5,00 | 5,0 |
| 400 kV | 420 | 2,80 | 6,10 | 6,1 |

Resulta que, de la línea más corriente a la más potente, el margen cambia solo 1,1 metros. Y con qué precisión está dibujada la línea en el mapa nos lo mostró el cálculo de prueba en Lena. Donde las dos fuentes dibujaron la misma línea, la mitad de los puntos de una fuente está a menos de 1,2 m de la línea de la otra, tres cuartas partes a menos de 3 m, y más allá de 5 m queda aproximadamente uno de cada seis [3, A3]. Esto ya son varios metros de dispersión, y solo entre dos mapas, sin compararlos con el terreno.

Repartir los edificios con un límite de 5 o de 6,1 metros con semejante dispersión sería fingir que sabemos más de lo que sabemos. Por eso los edificios se reparten en cinco intervalos, y estos no están escritos en el código, sino en un archivo de configuración [4]:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

De dónde salen estas cifras, más vale decirlo sin rodeos. El primer intervalo, hasta 10 metros, es a propósito más ancho que la dispersión entre los mapas, para que un edificio no salte de un grupo a otro por un error de dibujo. Los demás límites se van duplicando aproximadamente, y eso es una elección nuestra, no un requisito de la norma ni el resultado de un cálculo. Los fijamos después del cálculo de prueba del 29 de noviembre, y también consta, con fecha, en las reglas de comprobación [2]. Precisamente porque los límites los hemos elegido nosotros, la lista de comprobaciones incluye un recálculo con otros límites: si la respuesta depende mucho de ellos, necesitamos saberlo.

Queda un detalle que en el código se convierte en error. Un edificio situado justo a 25 metros, ¿está en el segundo intervalo o en el tercero? Lo decidimos así: el límite inferior entra en el intervalo y el superior no. Escrito como condición:

```
from_m <= distance_m < to_m
```

Así, 25 metros es el tercer intervalo; exactamente 100 metros, el quinto; y cada edificio cae en un único grupo. El quinto intervalo no tiene límite superior, por eso en el archivo ese valor está vacío.

## Dos fuentes de líneas: qué añadimos y qué perdemos

En el cálculo de prueba, cada una de las dos fuentes conocía líneas que la otra no conocía: alrededor del 9 % de los puntos de BTN no tenía ninguna línea de OSM a menos de 100 metros, y alrededor del 5 % de los puntos de OSM, ninguna de BTN [3, A3]. Por eso, para cada edificio tomamos la línea más cercana de cualquiera de las dos fuentes y anotamos de cuál procede.

Esta decisión tiene dos caras, y conviene ver las dos. Perdemos menos edificios, porque una línea que se le escapó a una fuente puede aparecer en la otra. Pero también añadimos de más: si una de las fuentes tiene una línea que ya no existe, o un cable subterráneo dibujado como línea aérea, junto a ella aparecerán edificios «de más» [3, A4]. Donde las fuentes discrepan no lo escondemos, sino que lo mostramos en un mapa de completitud aparte: son lugares que merece la pena comprobar sobre el terreno.

## Hacia qué lado nos equivocamos

Un cálculo así no se puede hacer sin ninguna simplificación. Pero de cada simplificación se puede decir hacia qué lado desplaza la respuesta, y entonces ya se entiende cómo leer el resultado.

| Simplificación | Hacia dónde desplaza la respuesta |
|---|---|
| distancia al trazo del mapa, no al conductor extremo | los edificios están en realidad más cerca: la cercanía está **subestimada** |
| ninguna de las dos fuentes recoge la línea | los edificios junto a ella no entran en el cálculo: el número de edificios está **subestimado** |
| un cable subterráneo dibujado como línea aérea | edificios de más: el número está **sobrestimado** |
| tiempo solo de trayecto, sin recepción de la llamada, salida de la dotación, nieve ni árboles | el tiempo real es mayor: el tiempo está **subestimado** |
| viviendas en lugar de personas | las personas suelen ser menos que las viviendas |

Casi todas las filas apuntan al mismo lado: en realidad, los edificios junto a las líneas no son menos de los que hemos contado, y no se tarda menos en llegar hasta ellos. Por eso nuestras cifras son una estimación por defecto: «por lo menos, tantos». Una fila apunta al lado contrario, la de los cables subterráneos, y no la olvidamos: afecta sobre todo a los centros de los pueblos, donde las líneas se entierran con más frecuencia [3, A4].

## Por qué las reglas de comprobación se escriben de antemano

Imaginemos que primero calculamos, miramos el mapa y después ideamos cómo comprobarlo. Casi seguro que elegiríamos las comprobaciones que el mapa supera, no por falta de honradez, sino porque ya conocemos la respuesta y, sin querer, nos ajustamos a ella. Por eso en ciencia el plan de comprobación se escribe de antemano y después se muestra junto con el resultado.

Nuestras reglas se escribieron el 19 de noviembre de 2026, antes de descargar ningún dato, y están en git: la fecha del commit es la prueba de que las reglas aparecieron antes que los resultados [2]. Son seis, y de cada una se dice de antemano qué cuenta como fallo:

| Qué comprobamos | Cómo | Qué cuenta como fallo |
|---|---|---|
| Distancias | muestra aleatoria de edificios cerca de las líneas y lejos de ellas, a ojo sobre la ortofoto del PNOA | en la ortofoto el edificio está claramente en otro intervalo que en el cálculo |
| Sumas | viviendas por subáreas frente a viviendas por edificios | las sumas no coinciden exactamente |
| Viviendas | viviendas del catastro frente a un recuento oficial independiente del mismo territorio | grandes discrepancias que no sabemos explicar |
| Tiempo de viaje | varias rutas a mano y una comparación con un motor de rutas independiente (openrouteservice) en una muestra aleatoria de pares «parque – edificio» | un tiempo de otro orden de magnitud |
| Portabilidad | la misma herramienta en Cabrales sin cambiar el código | hay que cambiar el código |
| Robustez | recálculo con otros límites de intervalo y otras velocidades | la lista de tramos de línea prioritarios cambia por completo |

Las reglas se pueden cambiar, pero solo a la vista. El 29 de noviembre las cambiamos dos veces —pasamos de la franja de la norma a los intervalos y sustituimos «parroquias» por «subáreas»— y los dos cambios están anotados con fecha y motivo [2]. El 4 de diciembre cambiamos una más: en lugar de una fórmula independiente de tiempos de viaje, para la que no encontramos ninguna validada en carreteras de montaña, comparamos nuestros tiempos con un motor de rutas independiente. También trabaja sobre las carreteras de OpenStreetMap, así que comprueba nuestro grafo, el algoritmo y las velocidades, pero no las propias carreteras; esto también está anotado [2]. Si una regla cambia después de que hayan aparecido resultados, hay que mostrarlos con las dos versiones de la regla.

## Dato curioso

En la misma parte de la norma que habla de los edificios hay dos casos que no suelen recordarse. Primero, la franja es una prohibición de construir de nuevo, pero, por acuerdo mutuo entre las partes, la línea puede pasar incluso por encima de un edificio; entonces la norma exige una distancia vertical hasta el conductor: 5,5 + Del, y no menos de 6 metros, sobre los lugares a los que pueden salir personas, y 3,3 + Del, y no menos de 4 metros, sobre los inaccesibles [1, apdo. 5.12.2]. Así que un edificio de nuestro primer intervalo puede estar ahí con toda legalidad. Segundo, para los cables de comunicación de fibra óptica que se cuelgan de los apoyos de las líneas, Del se toma igual a cero: no conducen corriente. Esto no está en la propia norma; es una aclaración de la guía del ministerio [6, pág. 67].

## Secretos del programador

Las cifras que pueden cambiar no se escriben dentro del código. Los límites de los intervalos están en un archivo CSV aparte, y para recalcularlo todo con otros límites basta con cambiar una línea de ese archivo. El código no se toca, y así no hay manera de romper algo en él por accidente. La comprobación de robustez de nuestra lista se hará precisamente así.

Las reglas de comprobación, los supuestos y la configuración están en git, junto al código. Cada cambio tiene allí fecha y descripción, y dentro de un año el historial permitirá reconstruir qué decidimos y cuándo. El comando `git log` muestra ese historial; lo usaremos cuando lleguemos a git.

## Términos nuevos

| Término | Qué es |
|---|---|
| projected CRS | sistema de referencia de coordenadas proyectado: en el plano, con las distancias en metros (en nuestro caso, EPSG:25830) |
| positional error | error de posición: cuánto está desplazado un objeto del mapa respecto al terreno |
| Del | distancia mínima en el aire entre el conductor y un objeto puesto a tierra a la que todavía no hay descarga; depende de la tensión |
| Dadd | distancia adicional a Del para que una persona o un objeto no se acerque al conductor a menos de Del; 3,3 m |
| Us | tensión más elevada de la red, según la cual se elige Del (24 kV para una línea de 20 kV) |
| servidumbre de vuelo | franja bajo los conductores, sobre la que pasa la línea |
| bias | sesgo: error sistemático, un desplazamiento de la respuesta siempre hacia el mismo lado |
| lower bound | estimación por defecto: el valor real no es menor que este |
| half-open interval | intervalo semiabierto: el límite inferior entra en él y el superior no: `from_m <= d < to_m` |
| pre-registration | registro previo: reglas de comprobación escritas antes del cálculo |

## Si algo falla

**Distancia desde el centro del edificio.** Si en el cálculo entra el centro y no el contorno, los edificios junto a la línea se dispersarán por los intervalos lejanos. La comprobación es sencilla: un edificio que en el mapa casi toca la línea debe tener una distancia cercana a cero, no de diez o quince metros.

**Distancia en grados.** Si una de las capas se ha quedado en un sistema de referencia de coordenadas en grados, por ejemplo EPSG:4326 en los datos de OpenStreetMap, la «distancia» saldrá como un número del tipo 0,0002. No son metros, y un resultado así se nota enseguida por el orden de magnitud.

**Edificio en el límite de un intervalo.** Si la condición se escribe como `from_m <= d <= to_m`, un edificio situado justo a 25 metros caerá en dos intervalos a la vez, y la suma por intervalos superará el número de edificios. Precisamente para esto tenemos la comprobación de sumas.

**Una regla cambiada a escondidas después del cálculo.** El error más difícil de ver: el resultado no gustó y el límite de un intervalo se «retocó un poco». Para que no ocurra, cualquier cambio de las reglas se anota con fecha y motivo, y el resultado se muestra con las dos versiones.

## Tus datos

Todo esto se puede palpar con las manos antes del código. Abrimos en QGIS nuestro municipio, añadimos la ortofoto del PNOA y buscamos un sitio donde una línea pase junto a edificios. Con la herramienta **Measure Line** medimos la distancia desde la fachada más cercana hasta el apoyo, o hasta los conductores si se ven en la imagen, y por separado hasta la línea del mapa de OpenStreetMap, si aparece allí. La diferencia entre las dos cifras es justamente el error de posición del que hablábamos. Conviene comprobar también el sistema de referencia de coordenadas del proyecto, en la esquina inferior derecha de la ventana de QGIS: para la España peninsular debe ser un sistema métrico, por ejemplo EPSG:25830, y para Canarias, el suyo propio.

## Tres preguntas para pensar

1. ¿Por qué la distancia a la línea del mapa hace que nuestra estimación de la cercanía quede por debajo y no por encima?

:::{dropdown} Respuesta
La línea del mapa es, aproximadamente, el eje, de apoyo a apoyo, y los conductores cuelgan a los lados de él, en las crucetas. El conductor extremo está más cerca del edificio que el eje, así que la distancia real al conductor es menor que la calculada. Los edificios están en realidad más cerca de los conductores de lo que muestra el cálculo.
:::

2. ¿Para qué escribir las reglas de comprobación antes del cálculo, si basta con tenerlas en la cabeza?

:::{dropdown} Respuesta
Porque, al ver el resultado, sin querer ajustamos la comprobación a él y elegimos las comprobaciones que supera. Una regla escrita y con fecha en git nos demuestra a nosotros, y a cualquier otro, que la regla apareció antes que el resultado y no se hizo a medida.
:::

3. ¿Cómo puede el uso de dos fuentes de líneas a la vez reducir un error y, al mismo tiempo, añadir otro nuevo?

:::{dropdown} Respuesta
Lo reduce porque una línea que se le escapó a una fuente puede estar en la otra, y los edificios junto a ella no se pierden. Lo añade porque cualquier línea sobrante en cualquiera de las fuentes, por ejemplo una desmantelada o subterránea, también pasará a ser «la más cercana», y junto a ella aparecerán edificios de más. Por eso los lugares donde las fuentes discrepan los mostramos aparte.
:::

## Tres ejercicios

Todavía no tenemos código, así que los ejercicios vuelven a ser en papel.

1. Distancias de siete edificios a la línea más cercana: 4,2 m; 10,0 m; 24,9 m; 25,0 m; 99,99 m; 100 m; 250 m. Con la regla `from_m <= distance_m < to_m` y los límites del archivo de configuración, determinar el intervalo de cada edificio.

:::{dropdown} Respuesta
4,2 m: intervalo 1 (0–10); 10,0 m: intervalo 2 (10–25), porque el límite inferior entra; 24,9 m: intervalo 2; 25,0 m: intervalo 3 (25–50); 99,99 m: intervalo 4 (50–100); 100 m: intervalo 5, que no tiene límite superior; 250 m: también intervalo 5. Cada edificio ha caído en un único intervalo, y la suma por intervalos es siete.
:::

2. De los seis resultados de LineReach, elegir el que necesita la distribuidora y el que se puede publicar sin problema para los vecinos. ¿Por qué esos?

:::{dropdown} Respuesta
La distribuidora necesita los tramos de línea: decide qué tramos inspeccionar y despejar primero, y le importan las viviendas cercanas a cada tramo y el tiempo que se tarda en llegar allí. Para los vecinos sirve la malla de zonas: en ella se ve dónde coinciden la cercanía a las líneas y la lejanía de la ayuda, pero no se distingue ningún edificio concreto. La capa con cada edificio se queda en manos de quien ejecuta la herramienta.
:::

3. En Lena, en todos los edificios del catastro figuran 8219 viviendas, y en los edificios residenciales, 8196 [5]. ¿Qué parte de las viviendas no ve la regla «solo edificios residenciales»? ¿Cuánto es en porcentaje?

:::{dropdown} Respuesta
8219 − 8196 = 23 viviendas. Proporción: 23 / 8219 ≈ 0,0028, es decir, alrededor del 0,28 %. Son unas tres viviendas de cada mil, así que mantenemos la regla, pero anotamos la cifra.
:::

## Notas y fuentes

1. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: apartado 5.2 (Del, Dpp, Dadd; tabla 15) y apartado 5.12.2. BOE-A-2008-5269, texto consolidado. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (consultado el 02.12.2026).
2. LineReach, reglas de comprobación (`CHECKS.md`), primera anotación 19.11.2026, cambios 29.11.2026 y 04.12.2026. <https://github.com/ElviraGD-lab/linereach/blob/main/CHECKS.md>
3. LineReach, supuestos (`docs/ASSUMPTIONS.md`), A2, A3, A4; las cifras de A3 proceden del cálculo de prueba en Lena del 29.11.2026. Datos: © OpenStreetMap contributors (ODbL 1.0); BTN CC-BY 4.0 ign.es. <https://github.com/ElviraGD-lab/linereach/blob/main/docs/ASSUMPTIONS.md>
4. LineReach, archivo de configuración `config/distance_bands.csv`. <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
5. Dirección General del Catastro, INSPIRE Buildings, Lena (33033), datos del 21.08.2026: el número de viviendas del ejercicio 3 es recuento nuestro.
6. Ministerio de Industria, Comercio y Turismo, «Guía Técnica de Aplicación ITC-LAT 07: Líneas aéreas con conductores desnudos», edición 2, abril de 2019, pág. 67: aclaración a la norma. Sección del ministerio sobre líneas de alta tensión: <https://industria.gob.es/Calidad-Industrial/seguridadindustrial/instalacionesindustriales/lineas-alta-tension/Paginas/lineas-alta-tension.aspx>
