---
title: "Los archivos de configuración"
---

## Dónde lo dejamos

En la carpeta de la herramienta `linereach` hay cinco documentos: el pliego de condiciones, el plan de versiones, los supuestos, las reglas de comprobación y el registro de datos. En el pliego de condiciones, en el apartado de entradas, además de las capas de datos se nombran tres archivos de configuración. Dos de ellos toca crearlos ya: `config/distance_bands.csv`, con los límites de los intervalos de distancia, y `config/road_speeds.csv`, con las velocidades en las carreteras. El tercero, la matriz de urgencia `config/urgency_matrix.csv`, lo crearemos cuando tengamos el tiempo de viaje. Y en el supuesto A7 prometimos que cada velocidad tendría su fuente. Ninguno de los dos primeros archivos existe todavía.

## Qué queremos saber

Hoy aparecerá en la carpeta de la herramienta la carpeta `config` con los dos primeros archivos. Para ello veremos el formato CSV: cómo escribir en texto sencillo una tabla que entiendan igual una persona, un editor y un programa. Y para las velocidades buscaremos una respuesta que se pueda citar: qué velocidad tomar en cada carretera y por qué. Al final actualizaremos el supuesto A7: ahora sabemos de dónde salen las velocidades y hacia dónde desplazan el tiempo.

## Primero corregimos una idea

Parece más sencillo escribir los números directamente en el código: una línea `speed = 80`, y listo.

**En pocas palabras:** un número en el código está escondido; un número en un archivo de configuración se ve y se cambia sin tocar el código.

Un ejemplo. En las reglas de comprobación está anotada la comprobación de robustez: recalcular el resultado con otras velocidades y ver si cambia mucho.

| | Velocidades en el código | Velocidades en un archivo de configuración |
|---|---|---|
| Hay que recalcular con otras velocidades | buscamos los números en el código y corregimos el código | ponemos otro archivo |
| Alguien pregunta de dónde salen los 80 km/h | leemos el código y esperamos encontrar un comentario | junto al número hay una columna con la fuente |
| La herramienta se ejecuta en otro país | reescribimos el código | escribimos nuestro propio archivo |

A un topógrafo esto le resulta familiar por la estación total. La constante del prisma, la temperatura y la presión las introducimos en el aparato como configuración. El aparato es el mismo, pero la configuración es propia de cada prisma y de cada día, y en la libreta se anota cuál se introdujo. Un archivo de configuración son esas mismas constantes introducidas en la herramienta, solo que con su origen anotado.

## El formato CSV

**En pocas palabras:** un CSV es una tabla en texto sencillo: una fila, un registro; las comas separan las celdas; la primera fila son los nombres de las columnas.

CSV significa comma-separated values, «valores separados por comas». Esta es una pequeña tabla en este formato:

```
band,from_m,to_m
1,0,10
2,10,25
```

Se lee igual que se leería en papel. La primera fila son los títulos de las columnas: el número del intervalo, desde cuántos metros y hasta cuántos. Cada fila siguiente es un intervalo. El formato está descrito en el documento RFC 4180 [4]. De él nos hacen falta tres reglas, y la cuarta, la del punto decimal, la añadimos nosotros: sobre cómo escribir los números, el RFC no dice nada.

1. **Cada fila tiene tantas celdas como la fila de encabezado.** Aunque una celda esté vacía.
2. **Una celda vacía es nada entre comas.** La fila `5,100,` significa: intervalo 5, desde 100 metros, sin límite superior.
3. **Si el texto de una celda lleva una coma, la celda va entre comillas dobles.** Si no, la coma la partiría en dos. Lo más sencillo es no usar comas en el texto, y en nuestros archivos lo haremos así.
4. **La parte decimal de un número se separa con un punto, no con una coma.** `2.5`, no `2,5`: la coma ya está ocupada separando celdas.

Recorremos las reglas con un ejemplo. Añadimos a la tabla una cuarta columna, `label`, con una etiqueta breve del intervalo: el encabezado pasa a ser `band,from_m,to_m,label`. Estas son dos filas de esa tabla que tienen algo mal:

| Fila | Qué está mal | Cómo queda bien |
|---|---|---|
| `3,25,50,close, near` | una coma dentro del texto: salen cinco celdas en lugar de cuatro | `3,25,50,close or near` |
| `4,50,100` | hay tres celdas, y en el encabezado, cuatro | `4,50,100,near` |

¿Por qué escribimos el CSV en VS Code y no en Excel? Al guardar en CSV, Excel toma el separador de la configuración regional del sistema. En los países europeos, la coma suele ser el separador decimal, así que allí el separador es el punto y coma [5]. España es justo uno de esos países. Un archivo del Excel español puede salir fácilmente así:

```
band;from_m;to_m
1;0;10
```

Una persona lo lee sin problema, pero un programa que espera comas verá en cada fila una sola celda larga. En el editor de código vemos exactamente los caracteres que hemos tecleado, y no habrá sorpresas así.

## Primer archivo: los intervalos de distancia

Abrimos en VS Code la carpeta de la herramienta `linereach`. En el panel **Explorer**, pasamos el ratón por encima del nombre de la carpeta, pulsamos **New Folder…** y llamamos a la carpeta `config`. La seleccionamos, pulsamos **New File…** y llamamos al archivo `distance_bands.csv`.

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

Cuatro columnas: el número del intervalo, el límite inferior en metros, el límite superior en metros y una etiqueta breve para tablas y mapas. La unidad está escrita en el propio nombre de la columna, `_m`: así nadie preguntará si son metros o pies.

Este archivo es un archivo de configuración: en él están los números de los que depende el cálculo. A partir de aquí lo llamamos **archivo de intervalos** hasta el final del libro.

Fijémonos en la última fila. El quinto intervalo no tiene límite superior, y la celda `to_m` está vacía: entre `100` y `beyond` hay dos comas seguidas.

De dónde salen estos límites no está escrito en el archivo, y no es un olvido. Los límites son una decisión nuestra, y su motivo ya está anotado en el supuesto A3: el primer intervalo es el doble de ancho que el error máximo de posición de la línea en la BTN. El archivo de configuración guarda los números, y los supuestos guardan los motivos.

La regla con la que un edificio cae en un intervalo está escrita en el pliego de condiciones: el límite inferior entra y el superior no, `from_m <= distance < to_m`. Para que esta regla funcione, el archivo tiene que cumplir tres condiciones. Las comprobamos a simple vista:

| Condición | Cómo comprobarla | En nuestro caso |
|---|---|---|
| el primer intervalo empieza en cero | `from_m` de la primera fila | 0 |
| entre los intervalos no hay huecos ni solapes | el `to_m` de cada fila es igual al `from_m` de la siguiente | 10 = 10, 25 = 25, 50 = 50, 100 = 100 |
| el último intervalo está abierto por arriba | el `to_m` de la última fila está vacío | vacío |

Si en la segunda fila pusiera `12,25`, un edificio a 11 metros no caería en ningún intervalo. Si pusiera `8,25`, un edificio a 9 metros caería en dos a la vez. Por eso, son precisamente estas tres condiciones las que el código comprobará después al leer el archivo; por ahora las comprobamos nosotros.

## Segundo archivo: las velocidades en las carreteras

Aquí hay tres preguntas, y las respondemos una a una.

### Primera pregunta: ¿la velocidad de qué vehículo?

**En pocas palabras:** calculamos el tiempo para el vehículo principal de bomberos, un camión con agua y bomba, y tomamos para él los límites de velocidad de los camiones.

La ley española divide los límites de velocidad por tipo de vehículo: los turismos tienen su columna, los autobuses la suya, y los camiones y las furgonetas la suya, que es la más baja [1]. Los vehículos de bomberos son variados: según la norma europea EN 1846-1 se dividen en clases por masa, la clase ligera empieza en 3 toneladas, la media llega hasta 16 toneladas, y la pesada pasa de 16 toneladas [6]. Calculamos el tiempo para el principal, la autobomba. Es un camión, y para ella se aplica la columna de «camiones». Es una elección nuestra: si el parque sale con un vehículo que la ley trata como turismo, sus límites son más altos. Anotaremos la elección en un supuesto.

### Segunda pregunta: ¿de dónde tomar la velocidad?

**En pocas palabras:** de los límites de velocidad del Reglamento General de Circulación (RGC); la velocidad real no es mayor que la permitida, así que el tiempo calculado con esas velocidades máximas es un límite inferior.

Primero corregimos otra idea. Un límite de velocidad no es la velocidad a la que va el vehículo. Es un límite superior: más rápido no se puede; más despacio, sí, y a menudo hace falta. En una carretera de montaña de Lena, un camión irá bastante más despacio que el límite.

Pero precisamente eso hace que el límite nos resulte cómodo. El tiempo de viaje ya habíamos prometido calcularlo como límite inferior (supuesto A6). Si en cada carretera ponemos una velocidad no menor que la real, el tiempo no saldrá mayor que el real. Es decir, será un límite inferior, como prometimos.

Comparamos dos edificios. Al edificio A se llega por la autovía que va hacia Mieres, el municipio vecino de Lena. Las autovías y las autopistas son las vías rápidas con una calzada separada para cada sentido y sin cruces a nivel; las nombramos como lo hace la ley. Al edificio B se llega por una carretera estrecha de montaña.

| Carretera | Velocidad real | Velocidad en el archivo | Tiempo según el archivo |
|---|---|---|---|
| edificio A: autovía hasta Mieres | cerca del límite | el límite | cercano al real |
| edificio B: carretera estrecha de montaña | bastante por debajo del límite | el límite | menor que el real |

Para el edificio A, el tiempo es casi correcto. Para el edificio B está subestimado, y sabemos hacia qué lado va el error. Un error de sentido conocido, como acordamos, también es conocimiento.

Los propios límites están escritos en el RGC. Lo leemos en el texto consolidado, es decir, con todas las modificaciones incorporadas, en la web del BOE, el boletín oficial de España [1]. Para los camiones fuera de poblado, artículo 48.1.a:

| Tipo de vía | Límite para camiones |
|---|---|
| autopista y autovía | 90 km/h |
| carretera convencional | 80 km/h |
| vía sin pavimentar (artículo 48.1.f) | 30 km/h |

En poblado, artículo 50.1, los límites son iguales para todos los vehículos:

| Calle | Límite |
|---|---|
| plataforma única de calzada y acera | 20 km/h |
| un único carril por sentido | 30 km/h |
| dos o más carriles por sentido | 50 km/h |

Estos límites urbanos aparecieron en 2020: los introdujo el Real Decreto 970/2020, y están en vigor desde el 11 de mayo de 2021 [1][2].

Y una salvedad honesta. Un vehículo de bomberos en servicio de urgencia es un vehículo prioritario. El artículo 68 del RGC permite a estos vehículos, bajo su responsabilidad y siempre que no pongan en peligro a nadie, apartarse de las normas del título II [1]. La velocidad entra en ese título. Por tanto, según la ley, un vehículo de bomberos puede ir más rápido que el límite. Donde realmente lo hace, nuestro tiempo es mayor que el real, y ya no es un límite inferior. Es poco probable que un camión pesado vaya a menudo más rápido que el límite por las carreteras de montaña de Lena, pero eso es un juicio nuestro, no una medida. Por eso irá al supuesto, y la comprobación de robustez recalculará el tiempo también con velocidades más altas.

### Tercera pregunta: ¿qué tipo de vía corresponde a cada clase de OpenStreetMap?

**En pocas palabras:** la clase de OSM habla del papel de la carretera en la red, no de su tipo jurídico, así que la correspondencia entre ambos es una decisión nuestra, y la tomamos con una sola regla.

Las carreteras las tomamos de OpenStreetMap, y cada una tiene la etiqueta `highway` con su clase: `motorway`, `primary`, `tertiary`, `residential`… La descripción de esta etiqueta dice claramente que el valor indica el papel y la importancia de la carretera en la red, y que las clasificaciones oficiales sirven de orientación, pero no suelen coincidir exactamente con las clases de OSM [3]. Por tanto, pasar una clase de OSM a un tipo de vía de la ley solo se puede hacer con una decisión nuestra.

Para que la decisión no sea arbitraria, adoptamos una sola regla: **si una clase de OSM puede corresponder a dos tipos jurídicos, tomamos el de límite más alto.** Así, el tiempo sigue siendo en todas partes un límite inferior.

Recorremos las clases:

| Clase de OSM | Qué tipo de vía puede ser | Límite |
|---|---|---|
| `motorway` | autopista o autovía | 90 |
| `trunk` | autovía o carretera convencional: tomamos el mayor | 90 |
| `primary`, `secondary`, `tertiary`, `unclassified` | carretera convencional | 80 |
| `road` | clase desconocida: carretera convencional | 80 |
| `residential` | calle de uno o dos carriles: tomamos el mayor | 50 |
| `track` | vía sin pavimentar | 30 |
| `living_street` | calle con prioridad peatonal | no hemos encontrado límite propio |
| `service` | acceso, patio, aparcamiento | no tiene límite propio |

Los ramales de enlace, las clases terminadas en `_link`, reciben el límite de su carretera: el ramal de una autovía es parte de la autovía.

Dos filas exigen honestidad. Para `living_street`, fuentes distintas dan límites distintos, y no hemos podido comprobarlo en el texto de la ley. Y `service` no tiene límite propio en absoluto. Para las dos clases ponemos 20 km/h y escribimos claramente en el archivo que es una elección nuestra, no la ley. Así lo prometimos en A7: donde no hay fuente, el archivo lo dice.

Y otro sitio donde no aplicamos la regla al pie de la letra. Parte de los caminos forestales y agrícolas, `track`, está asfaltada. Según la regla de «tomamos el mayor», les correspondería 80 km/h, como a una carretera convencional. Pero 80 km/h en un camino forestal ya no es un límite, sino una fantasía. Por eso `track` recibe 30 km/h, el límite de las vías sin pavimentar. En los `track` asfaltados, nuestro tiempo puede resultar mayor que el real. Esto también lo anotaremos en el supuesto.

### Escribimos `road_speeds.csv`

En la carpeta `config` creamos el segundo archivo de configuración, `road_speeds.csv`. Lo llamamos **archivo de velocidades** hasta el final del libro. Cuatro columnas: la clase de OSM, la velocidad, el tipo jurídico de vía y la fuente. En el texto no hay ni una coma; en su lugar van dos puntos, y no harán falta comillas.

```
road_class,speed_kmh,legal_type,source
motorway,90,autopista or autovía,RGC art. 48.1.a
motorway_link,90,autopista or autovía,RGC art. 48.1.a
trunk,90,autovía or conventional road: higher limit,RGC art. 48.1.a
trunk_link,90,autovía or conventional road: higher limit,RGC art. 48.1.a
primary,80,conventional road,RGC art. 48.1.a
primary_link,80,conventional road,RGC art. 48.1.a
secondary,80,conventional road,RGC art. 48.1.a
secondary_link,80,conventional road,RGC art. 48.1.a
tertiary,80,conventional road,RGC art. 48.1.a
tertiary_link,80,conventional road,RGC art. 48.1.a
unclassified,80,conventional road,RGC art. 48.1.a
road,80,unknown: conventional road assumed,RGC art. 48.1.a
residential,50,urban street: higher limit,RGC art. 50.1.c
track,30,unpaved road,RGC art. 48.1.f
living_street,20,urban street with pedestrian priority,none: our choice
service,20,access road,none: our choice
```

## Actualizamos el supuesto A7

En `docs/ASSUMPTIONS.md` sustituimos el apartado A7 y cambiamos la línea de versión de arriba: `Version 0.2` y la fecha de hoy. El supuesto se ha vuelto más preciso, y eso tiene que verse en la versión.

```markdown
## A7. Road speeds are a setting

The speed for each road class is in `config/road_speeds.csv`, with its source. Speeds are the legal limits for lorries (Reglamento General de Circulación, RGC, articles 48 and 50): the main fire engine, a tanker with a pump, is a lorry. Where an OSM class can be more than one legal road type, the higher limit is taken. Two classes have no legal limit of their own (`living_street`, `service`); their values are our choice and the file says so.

**Effect.** Travel time is **understated** wherever the engine drives below the limit. Two exceptions: priority vehicles in an emergency may exceed the limits (RGC article 68), and a paved `track` is counted at the unpaved limit of 30 km/h. There the time may be overstated.

**Check.** Robustness: recalculation with other speeds, lower and higher.
```

## Comprobamos el resultado

Primero, el formato. Abrimos cada archivo y repasamos las filas con la vista: en cada una hay tantas comas como en el encabezado. En `distance_bands.csv` hay tres comas en cada fila, y en `road_speeds.csv`, también tres. La celda vacía del quinto intervalo se ve como dos comas seguidas.

Después, las tres condiciones de los intervalos de la tabla de arriba: empezar en cero, sin huecos, el último abierto por arriba.

Después, el contenido del archivo de velocidades. Recorremos las filas de `road_speeds.csv` y en cada una comprobamos que en la columna `source` hay o un artículo de la ley o las palabras «none: our choice». No debe haber fuentes vacías.

Y la última comprobación, con una carretera, a mano. Un tramo `tertiary` de 2,4 km a 80 km/h:

```
2.4 / 80 * 60 = 1.8 minutes
```

Los kilómetros divididos entre kilómetros por hora dan horas; multiplicadas por 60, minutos. Si el camión fuera allí a 40 km/h, saldrían 3,6 minutos. Nuestro tiempo es menor, como corresponde a un límite inferior.

El árbol de la carpeta de la herramienta queda ahora así:

```
linereach/
├── CHECKS.md
├── config/
│   ├── distance_bands.csv
│   └── road_speeds.csv
└── docs/
    ├── ASSUMPTIONS.md
    ├── DATA.md
    ├── ROADMAP.md
    └── SPEC.md
```

Nuestros archivos de configuración están también en el repositorio de LineReach, y se pueden cotejar con los archivos propios [7].

## Dato curioso

Los límites urbanos de España han cambiado hace muy poco. Hasta 2021, en la mayoría de las calles se podía ir a 50 km/h. El Real Decreto 970/2020 bajó el límite a 30 km/h en las calles con un único carril por sentido y a 20 km/h en las calles de plataforma única de calzada y acera [2]. Para la herramienta es un buen ejemplo de por qué la velocidad no se escribe en el código. Cambia la ley: corregimos una línea del archivo, indicamos el artículo nuevo, y todos los cálculos a partir de entonces siguen la ley nueva.

## Secretos del programador

**Las unidades en el nombre de la columna.** `from_m`, `speed_kmh`. Una columna `speed` sin unidades, dentro de un año, se leerá como millas por hora.

**En el archivo de configuración, los números; en los documentos, los motivos.** Los límites de los intervalos, en el CSV; por qué son así, en el supuesto A3. No hace falta meter un párrafo de razonamiento en una celda de la tabla.

**«Nuestra elección» también es una fuente.** Un valor sin una ley detrás no es ninguna vergüenza si está indicado con honestidad. La vergüenza es que un número inventado parezca igual que uno tomado de la ley.

**Una regla en lugar de dieciséis decisiones.** «Si una clase puede ser de dos tipos, tomamos el límite mayor»: una sola frase, y con ella cualquiera comprueba cualquier fila del archivo.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| CSV (comma-separated values) | tabla en texto sencillo: las filas son registros, las comas son los límites de las celdas, la primera fila son los nombres de las columnas |
| header (fila de encabezado) | primera fila de un CSV, con los nombres de las columnas |
| delimiter (separador) | carácter entre celdas; en nuestro caso, la coma |
| settings file (archivo de configuración) | archivo con los números de los que depende el cálculo, aparte del código |
| speed limit (límite de velocidad) | velocidad máxima permitida; la velocidad real puede ser menor |
| priority vehicle (vehículo prioritario) | vehículo de un servicio de urgencia en servicio, con las señales encendidas |
| RGC | Reglamento General de Circulación, las normas de tráfico españolas |
| `highway` | etiqueta de OpenStreetMap con la clase de la carretera según su papel en la red |

## Si algo falla

**Punto y coma en lugar de coma.** El archivo se abrió y se guardó en Excel con la configuración española. Abrimos el archivo en VS Code y miramos el separador. Lo corregimos en VS Code, no en Excel.

**Coma decimal.** `2,5` en un CSV se convierte en dos celdas, `2` y `5`. Escribimos `2.5`.

**Una coma de más en el texto.** La etiqueta `close, near` se parte en dos celdas. Sustituimos la coma por una palabra o por dos puntos.

**Falta la celda vacía.** En la última fila de los intervalos se escribió `5,100,beyond 100 m`: la etiqueta se ha corrido a la columna `to_m`, y para la etiqueta no ha quedado celda. Hacen falta dos comas seguidas: `5,100,,beyond 100 m`.

**Un espacio después de la coma.** `1, 0, 10` parece más ordenado, pero en las celdas habrá textos con un espacio delante. Escribimos sin espacios.

**El archivo se ha llamado `road_speeds.csv.txt`.** Pasa si el archivo se ha creado en un editor de texto sencillo de Windows. Creamos los archivos en VS Code.

## Sus datos

Las velocidades dependen de la ley del país, y la nuestra es una sola para toda España, así que el archivo de velocidades sirve para cualquier municipio español. Pero mire dos sitios pensando en el suyo. Si en su municipio hay muchos caminos forestales y agrícolas asfaltados, la excepción de `track` pesa más que en Lena. Y si el parque de bomberos sale con un vehículo que la ley trata como turismo o como pick-up, para él se aplica otra columna de la ley: 120 km/h en autopista y autovía y 90 km/h en carretera convencional [1]. Anote esa decisión en el supuesto A7; no la corrija en silencio en el archivo.

## Tres preguntas para pensar

1. ¿Por qué el tiempo de viaje calculado con los límites de velocidad es un límite inferior?

:::{dropdown} Respuesta
Porque la velocidad real en una carretera no es mayor que el límite, y en las carreteras estrechas y de montaña es bastante menor. El tiempo es la longitud dividida entre la velocidad: cuanto mayor es la velocidad, menor es el tiempo. Por tanto, el tiempo calculado con los límites no es mayor que el real. Hay dos excepciones, y están anotadas en A7: un vehículo prioritario puede ir más rápido que el límite, y un `track` asfaltado lo calculamos a 30 km/h.
:::

2. ¿Por qué en un CSV los números decimales se escriben con punto?

:::{dropdown} Respuesta
Porque en un CSV la coma ya está ocupada: separa las celdas. Un programa leerá el número `2,5` como dos celdas, `2` y `5`.
:::

3. ¿Para qué la columna `source` de `road_speeds.csv`, si los motivos los escribimos en los documentos?

:::{dropdown} Respuesta
Porque cada velocidad se toma de un sitio, y la relación «número – de dónde sale» tiene que verse en la misma fila. Los motivos generales, como la regla de tomar el límite mayor, están anotados en A7. En cambio, el artículo concreto de la ley o las palabras «nuestra elección» van junto al número concreto.
:::

## Tres ejercicios

1. El trayecto del parque de bomberos al edificio va por 6 km de `primary` y 1,5 km de `residential`. Calcule el tiempo de viaje con nuestro archivo de velocidades.

:::{dropdown} Respuesta
Calculamos igual que el tramo `tertiary` de la comprobación: la longitud dividida entre la velocidad y multiplicada por 60. La velocidad de `primary` es 80 km/h, y la de `residential`, 50 km/h.

```
6 / 80 * 60 = 4.5 minutes
1.5 / 50 * 60 = 1.8 minutes
4.5 + 1.8 = 6.3 minutes
```

En total, 6,3 minutos. Es un límite inferior: en la realidad, lo más probable es que se tarde más.
:::

2. Con el archivo `distance_bands.csv` y la regla «el límite inferior entra, el superior no»: ¿en qué intervalo caerá un edificio justo a 25 metros? ¿Y justo a 100?

:::{dropdown} Respuesta
El edificio a 25 metros: en el segundo intervalo, 25 no entra, porque es su límite superior; en el tercero sí entra, porque es el inferior. Por tanto, tercer intervalo. El edificio a 100 metros caerá en el quinto: para el cuarto, 100 es el límite superior, y para el quinto, el inferior.
:::

3. En este trozo del archivo de intervalos hay tres errores de formato. Encuéntrelos y corríjalos.

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close, almost under
3,25,50
4,50,100,near
5,100,beyond 100 m
```

:::{dropdown} Respuesta
Los errores están en las filas de los intervalos 2, 3 y 5. En el intervalo 2, la coma dentro de la etiqueta la ha partido en dos celdas: han salido cinco celdas en lugar de cuatro. En el intervalo 3 hay tres celdas: falta la etiqueta. La hemos añadido; y si no hubiera etiqueta, la fila acabaría igualmente en coma, `3,25,50,`, porque también una celda vacía hay que marcarla. En el intervalo 5 falta la celda vacía `to_m`, y la etiqueta se ha corrido a su sitio. El archivo corregido:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close: almost under
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

La comprobación es la misma de antes: en cada fila hay tres comas, como en el encabezado.
:::

## Notas y fuentes

1. Real Decreto 1428/2003, Reglamento General de Circulación, texto consolidado: artículos 48 (velocidades máximas fuera de poblado, 48.1.a y 48.1.f), 50 (vías urbanas y travesías), 68 (vehículos prioritarios). BOE-A-2003-23514. <https://www.boe.es/buscar/act.php?id=BOE-A-2003-23514> (consultado el 06.12.2026).
2. Real Decreto 970/2020, de 10 de noviembre, por el que se modifican el Reglamento General de Circulación y el Reglamento General de Vehículos. BOE-A-2020-13969. <https://www.boe.es/eli/es/rd/2020/11/10/970>
3. OpenStreetMap Wiki, Key:highway: el valor indica el papel y la importancia de la carretera en la red; las clasificaciones oficiales no suelen coincidir con las clases de OSM. <https://wiki.openstreetmap.org/wiki/Key:highway> (consultado el 06.12.2026).
4. Y. Shafranovich, «Common Format and MIME Type for Comma-Separated Values (CSV) Files», RFC 4180, 2005. <https://www.rfc-editor.org/rfc/rfc4180>
5. Microsoft Q&A: al guardar en CSV, Excel toma el separador de la configuración regional de Windows; en los países europeos suele ser el punto y coma. <https://learn.microsoft.com/en-us/answers/a/11242502> (consultado el 06.12.2026).
6. DIN EN 1846-1:2011, Firefighting and rescue service vehicles — Part 1: Nomenclature and designation, descripción de la norma: clases por masa L (desde 3 t), M (hasta 16 t), S (más de 16 t). <https://www.din.de/en/wdc-beuth:din21:135920475> (consultado el 06.12.2026).
7. LineReach, archivos de configuración `config/distance_bands.csv` y `config/road_speeds.csv`, para cotejar. <https://github.com/ElviraGD-lab/linereach>
