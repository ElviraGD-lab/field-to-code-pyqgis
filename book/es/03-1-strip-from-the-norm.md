---
title: "Calculamos el margen de la norma con nuestro propio código"
---

## Dónde lo dejamos

Tenemos la carpeta de trabajo `linereach_lena` con el proyecto de QGIS `linereach_lena.qgz` en el sistema de referencia de coordenadas ETRS89 / UTM zone 30N (EPSG:25830). Las carpetas `data` y `output` siguen vacías. En la carpeta `scripts` hay un solo archivo, el script del proyecto `02_02_project.py`: le pregunta al proyecto abierto dónde está y en qué sistema de referencia de coordenadas trabaja. Nuestro QGIS es la versión 4.4, y el Python que lleva dentro, la 3.12. Todavía no tenemos ni un solo cálculo propio.

Lo que sí hay ya en el pliego de condiciones de LineReach es una decisión sobre la que se apoya toda la herramienta. Repartimos los edificios en intervalos de distancia a la línea, y no según la franja que fija la norma española de líneas aéreas. Esta decisión se sostiene en una sola afirmación, anotada en el supuesto A1. La norma exige un margen de 5 metros desde el conductor extremo para todas las líneas de hasta 220 kV y de 6,1 metros para las de 400 kV. Por tanto, la línea más débil y la más potente se diferencian en solo 1,1 metros, y eso es menos que el error con el que las líneas están dibujadas en el mapa. Hasta ahora, estas cifras solo se habían calculado en papel.

## Qué queremos saber

Queremos comprobar esta afirmación con nuestro propio código y, de paso, entender cómo calcula Python. La tarea es sencilla a propósito: no hay mapa ni capas, solo una fórmula. A cambio, en ella se ve el mecanismo sobre el que funciona cualquier programa, y todo lo que venga después se apoyará en él.

La solución tendrá tres pasos, y estos mismos nombres de pasos aparecerán en todas las lecciones del libro:

1. **Tomamos los datos**: las cifras de la norma.
2. **Calculamos**: escribimos en código la fórmula de la norma para tres líneas: 20, 220 y 400 kV.
3. **Comprobamos el resultado**: cotejamos la respuesta con un cálculo a mano y con la tabla de la norma, y comparamos la diferencia de 1,1 metros con la precisión del mapa de líneas.

Al terminar la lección tendremos el archivo `linereach_core.py`, que imprime los tres márgenes, `5.0`, `5.0` y `6.1`, y la diferencia entre las líneas de 400 y 220 kV. Es el primer trozo de la propia herramienta. LineReach tendrá dos partes. Una trabaja con el mapa: capas, geometría, distancias. La otra, con reglas que no necesitan mapa: entran números y sale un número. La fórmula de la norma es justo de este tipo. A esta segunda parte la llamamos **núcleo** (en inglés, core), y de ahí el nombre del archivo.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde obtenerlo |
|---|---|---|---|---|
| Del, la distancia eléctrica para cada tensión más elevada de la red Us | RD 223/2008, ITC-LAT 07, apdo. 5.2, tabla 15 | texto consolidado del BOE | no se aplica | <https://www.boe.es/eli/es/rd/2008/02/15/223/con> |
| Distancia adicional de 3,3 m y mínimo de 5 m | ibídem, apdo. 5.12.2 | ibídem | no se aplica | ibídem |
| Tensión más elevada de la red para cada tensión nominal | ibídem, apdo. 1.2, tabla 1 | ibídem | no se aplica | ibídem |

Hoy no hace falta descargar nada. La norma está abierta en la web del BOE, el boletín oficial de España [1], y sus cinco cifras las copiaremos a mano.

Qué dice la norma. Los edificios no se construyen en la franja bajo los conductores, ampliada a cada lado en Dadd + Del = 3,3 + Del metros, y nunca en menos de 5 metros [1, apdo. 5.12.2]. En nuestro código será una sola línea:

```python
strip_m = max(3.3 + d_el, 5.0)
```

- `strip_m`: el margen hacia un lado desde el conductor extremo, en metros;
- `d_el`: Del, la distancia eléctrica, es decir, la distancia mínima en el aire a la que un conductor en tensión todavía no provoca una descarga sobre un objeto puesto a tierra;
- `3.3`: Dadd, la distancia adicional para edificios; hace falta para que una persona o un objeto junto al edificio no quede a menos de Del;
- `max(…, 5.0)`: la forma de escribir «no menos de 5 metros»; qué significa y por qué aquí va `max` lo vemos con detalle más abajo.

Del depende de la tensión de la línea, pero no de la tensión con la que se la nombra (20, 220, 400 kV). La norma toma la **tensión más elevada de la red**, Us: un valor algo mayor, para el que está diseñado el equipo. Los pares «nominal → más elevada» los da la tabla 1 de la norma [1, apdo. 1.2], y Del para cada Us, la tabla 15 [1, apdo. 5.2]. Necesitamos tres filas:

| Línea | Us, kV | Del, m |
|---|---|---|
| 20 kV | 24 | 0,22 |
| 220 kV | 245 | 1,70 |
| 400 kV | 420 | 2,80 |

Las cifras están cotejadas con el texto de la norma que reproduce la guía del ministerio: tabla 1, págs. 2–3; tabla 15, pág. 49; apdo. 5.12.2, págs. 66–67 [2].

## La idea de la lección: cómo lee Python una línea

Antes de teclear código, acordamos qué hace Python con cada línea. Es la idea principal de la lección, y todo lo demás se deduce de ella.

Python hace siempre lo mismo:

1. Toma lo que hay que calcular y lo reduce a **un solo valor**.
2. Si a la izquierda hay un nombre y el signo `=`, guarda ese valor con ese nombre.
3. Si a la izquierda no hay nombre y estamos en la consola, muestra el valor.

Se pueden calcular tres tipos de cosas, y se combinan como piezas:

- **números**: `3.3`, `5.0`;
- **nombres**: en lugar del nombre, Python pone el valor guardado con él;
- **funciones**: pequeños cálculos ya hechos: se les dan valores y devuelven un solo valor.

En un esquema:

```
line:    name  =  right side
                  |  numbers stay numbers
                  |  names are replaced by their values
                  |  functions are replaced by their answers
                  v
               ONE value  ->  stored under the name
```

A continuación vemos cada pieza por turno y volvemos a este esquema cada vez. Al final, con estas mismas piezas montaremos la fórmula de la norma, y con la fórmula, el archivo.

## Pieza 1. El valor: Python como calculadora

Abrimos **Plugins → Python Console**. Este menú es igual en macOS, Windows y Linux. En la parte inferior de la ventana aparece un panel con el indicador `>>>`: la consola espera una línea. Tecleamos la suma para la línea de 220 kV tal como la escribiríamos en papel y pulsamos Enter:

```python
3.3 + 1.70
```

```
5.0
```

Según el esquema: Python ha reducido la parte derecha a un solo valor, `5.0`. A la izquierda no había nombre, así que simplemente ha mostrado el resultado. Los signos de las operaciones son los de siempre: `+`, `-`, `*` (multiplicación), `/` (división).

Una diferencia con el papel: la parte decimal se separa con un **punto**. En España y en buena parte de Europa, en papel se escribe una coma, y Windows con la configuración regional española también muestra una coma. A Python eso no le afecta: en el código siempre va un punto, en cualquier sistema. La coma también significa algo en Python, pero algo muy distinto; a qué lleva se ve en el apartado «Si algo falla».

En Python hay dos tipos de números. Miramos tres respuestas:

```python
7 - 2
```

```
5
```

```python
10 / 4
```

```
2.5
```

```python
10 / 5
```

```
2.0
```

En la primera respuesta no hay punto; en la segunda y en la tercera, sí. Python distingue los números **enteros** (en inglés, integer; en Python, `int`) y los **decimales** (floating point, «coma flotante»; en Python, `float`) [3]. Restar dos enteros da un entero. La división `/` siempre da un decimal, aunque sea exacta: `10 / 5` es `2.0`, no `2`. Cuando en una misma operación se juntan un entero y un decimal, el resultado también es decimal [3]:

```python
5 + 0.5
```

```
5.5
```

Para un ingeniero, 5 y 5,0 metros son la misma distancia. Para Python son valores de tipo distinto, y un poco más abajo veremos dónde se nota esto en nuestra fórmula.

## Pieza 2. El nombre: guardamos un valor

El número `1.70` por sí solo no dice nada: dentro de un mes, al verlo en el código, no recordaremos qué es. En campo lo resolvemos de forma sencilla: le damos al punto un nombre en la libreta, por ejemplo PR1, y a partir de ahí escribimos PR1, no sus coordenadas. En Python es lo mismo:

```python
d_add = 3.3
```

```python
d_el = 1.70
```

Según el esquema: la parte derecha es un número, ya es un solo valor. A la izquierda hay un nombre, así que Python guarda el valor con ese nombre y no muestra nada: no hemos preguntado nada. Una línea así se llama **asignación**, y el nombre con el que se guarda el valor, **variable**. El signo `=` no es aquí la igualdad de las matemáticas, sino una orden: «guarda el valor de la derecha con el nombre de la izquierda».

Ahora los nombres se pueden usar en un cálculo:

```python
d_add + d_el
```

```
5.0
```

Según el esquema: Python ha sustituido cada nombre por su valor, ha obtenido `3.3 + 1.70`, lo ha reducido a un solo valor y ha mostrado `5.0`.

La propiedad más útil de los nombres se ve al cambiar el valor de uno de ellos. Escribimos el Del de la línea de 400 kV con el mismo nombre y repetimos la misma línea:

```python
d_el = 2.80
```

```python
d_add + d_el
```

```
6.1
```

La línea del cálculo es la misma, pero la respuesta es otra, porque con el nombre `d_el` hay ahora otro valor. El valor anterior, 1,70, Python lo ha olvidado: con un nombre se guarda en cada momento un solo valor. De aquí sale la razón principal de tener nombres: el cálculo se escribe una vez, y los datos que hay debajo se pueden cambiar.

Las reglas para los nombres son pocas:

- un nombre está formado por letras, cifras y el guion bajo `_`;
- no empieza por una cifra ni contiene espacios;
- las mayúsculas y las minúsculas se distinguen: `d_el` y `D_el` son dos nombres distintos.

Por convención general de Python, los nombres se escriben en minúsculas y las palabras se unen con guion bajo [6]. Los nombres los hemos elegido para que el código se lea como la norma: `d_el` es Del, y `d_add`, Dadd.

## Pieza 3. La función: un cálculo ya hecho con nombre

La fórmula de la norma exige una operación que no tiene signo: «de dos números, toma el mayor». En el teclado no hay un signo para «el mayor de dos», pero Python tiene para ello un cálculo ya hecho: una **función**.

Una función se parece a una herramienta del panel Processing, que conocemos del trabajo con el ratón. La herramienta Buffer tiene un nombre, parámetros que rellenamos y un resultado que devuelve. Con una función pasa lo mismo:

| Herramienta de Processing | Función de Python |
|---|---|
| nombre de la herramienta: Buffer | nombre de la función: `max` |
| parámetros: capa de entrada, distancia | **argumentos** entre paréntesis: los valores con los que trabajar |
| botón Run | paréntesis `( )`: «ejecuta ahora» |
| resultado: una capa nueva | **valor devuelto**: un solo valor |

Vemos cómo funciona:

```python
max(3.52, 5.0)
```

```
5.0
```

La línea se lee así: «función `max`, aquí tienes dos valores, 3,52 y 5,0; devuelve el mayor». Los argumentos se separan con comas. La función ha devuelto `5.0`.

**Qué hace `max` por dentro.** Recorre los argumentos de izquierda a derecha y recuerda el mayor de los que ya ha visto. Cuando se acaban los argumentos, lo devuelve. Con tres argumentos queda así:

```python
max(2, 9, 4)
```

```
9
```

Primero recuerda 2. Luego llega 9: es mayor, así que ahora recuerda 9. Luego 4: es menor, y sigue recordando 9. Se acaban los argumentos y la función devuelve 9. `max` tiene una pareja, la función `min`: funciona igual, pero recuerda el menor.

```python
min(3.52, 5.0)
```

```
3.52
```

**De dónde salen estas funciones.** `max`, `min` y `print`, con la que imprimimos texto, son funciones **integradas**: llegan con Python y están siempre disponibles; no hay que escribirlas ni cargarlas [5]. Son pocas, unas cuantas decenas, y con ellas se hace todo lo sencillo.

**Cómo saber qué necesita una función.** Si una función no tiene con qué trabajar porque le faltan argumentos, Python lo dice él mismo:

```python
max()
```

```
TypeError: max expected at least 1 argument, got 0
```

«`max` esperaba al menos un argumento y ha recibido cero». Además, cada función integrada tiene su ayuda en la propia consola:

```python
help(max)
```

```
Help on built-in function max in module builtins:

max(...)
    max(iterable, *[, default=obj, key=func]) -> value
    max(arg1, arg2, *args, *[, key=func]) -> value

    With a single iterable argument, return its biggest item. The
    default keyword-only argument specifies an object to return if
    the provided iterable is empty.
    With two or more arguments, return the largest argument.
```

Nos interesa la última línea: «With two or more arguments, return the largest argument»: con dos o más argumentos, `max` devuelve el mayor. Es nuestro caso. Las dos líneas que siguen a `max(...)` son una forma abreviada de esas mismas maneras de llamarla. La ayuda corresponde siempre a la versión de Python que lleva dentro nuestro QGIS.

**La respuesta de una función también es un valor.** Esta es la clave de cómo encajan las funciones en nuestro esquema. Python sustituye la llamada a la función por su respuesta, y con esa respuesta se puede hacer todo lo que se hace con un valor: mostrarla, guardarla con un nombre, usarla en otro cálculo.

Tomamos otra función integrada, `type`. Devuelve la clase de un valor, su **tipo**:

```python
type(5)
```

```
<class 'int'>
```

```python
type(5.0)
```

```
<class 'float'>
```

Con ella se ve una particularidad de `max` que nos importa. La función no recalcula los números, sino que devuelve **el mismo argumento** que resultó mayor, con su tipo:

```python
max(3.52, 5)
```

```
5
```

```python
type(max(3.52, 5))
```

```
<class 'int'>
```

En la segunda línea, una llamada está dentro de otra. Según el esquema, Python primero sustituye la llamada interior por su respuesta, `max(3.52, 5)` → `5`, y después ejecuta la exterior: `type(5)` → `int`. Como el cinco está escrito sin punto, `max` ha devuelto un número entero. Para un margen en metros eso no es correcto: en la línea de 400 kV el margen será 6,1, y todos los márgenes deben ser del mismo tipo. Por eso el mínimo lo escribimos siempre con punto: `5.0`.

**Sin paréntesis, la función no se ejecuta.** Si escribimos solo el nombre, Python muestra la función en sí, no su respuesta:

```python
max
```

```
<built-in function max>
```

Es como seleccionar una herramienta en el panel Processing y no pulsar Run: la herramienta está, el resultado no.

## Montamos la fórmula de la norma

Ya tenemos las tres piezas. Pasamos las palabras de la norma al lenguaje del código.

La norma dice: «3,3 + Del, con un mínimo de 5 metros». La palabra «mínimo» invita a escribir `min`, pero miramos qué da eso para la línea de 20 kV:

```python
min(3.3 + 0.22, 5.0)
```

```
3.52
```

El margen sale menor de cinco metros, y la norma prohíbe expresamente un margen menor de cinco. El error no es de Python, sino de la traducción de las palabras: «un mínimo de 5 metros» significa «no menos de 5 metros». Si la fórmula da más de cinco, nos quedamos con la fórmula; si da menos, tomamos cinco. Es decir, de los dos números —la fórmula y el cinco—, siempre el **mayor**. Eso es `max`.

Escribimos la fórmula con nombres y seguimos cómo la calcula Python. Supongamos que con `d_add` está 3,3 y con `d_el`, 2,80 (línea de 400 kV):

```python
strip_m = max(d_add + d_el, 5.0)
```

```python
strip_m
```

```
6.1
```

Python ha ejecutado la primera línea en cuatro movimientos, según nuestro esquema:

| Movimiento | Qué ve Python | Qué ha hecho |
|---|---|---|
| 1 | `max(d_add + d_el, 5.0)` | ha sustituido los nombres por sus valores |
| 2 | `max(3.3 + 2.80, 5.0)` | ha calculado la suma |
| 3 | `max(6.1, 5.0)` | ha ejecutado la función, que ha devuelto el mayor |
| 4 | `6.1` | lo ha guardado con el nombre `strip_m` |

En ningún movimiento ha aparecido nada en pantalla: a la izquierda había un nombre. Por eso en la segunda línea hemos preguntado por el nombre, y la consola ha mostrado `6.1`.

La misma línea para la línea de 20 kV:

```python
d_el = 0.22
```

```python
max(d_add + d_el, 5.0)
```

```
5.0
```

La suma, 3,52, es menor que cinco, y `max` ha devuelto `5.0`. La fórmula funciona en los dos casos: cuando la norma se queda en el mínimo y cuando la fórmula lo supera.

## De la consola a un archivo

En la consola hemos comprobado cada pieza, pero tiene dos inconvenientes. No recuerda nada después de cerrar QGIS. Y con un nombre nos cabe un solo valor: para calcular tres líneas, reescribíamos `d_el` y perdíamos el número anterior. La herramienta necesita que los tres márgenes existan a la vez y que el cálculo se pueda repetir cualquier día. Por eso escribimos un archivo.

Un archivo con código (se le llama **script**) son las mismas líneas que tecleábamos en la consola, solo que escritas de antemano. Python las ejecuta **de arriba abajo**, cada una según el mismo esquema: reducir la parte derecha a un solo valor y guardarlo con un nombre. Respecto a la consola hay dos diferencias, y las dos se deben a que el archivo se ejecuta solo, sin nosotros:

1. Si una línea usa un nombre, ese nombre tiene que aparecer **más arriba**: Python lee el archivo de arriba abajo y no conoce los nombres que todavía no ha encontrado.
2. El archivo no muestra nada por sí mismo. La consola mostraba el valor porque esperaba nuestra pregunta; al archivo no le pregunta nadie. Para ver el resultado hace falta la función `print`: Python imprime su argumento en la consola.

**Dónde está el archivo.** En el panel de la Python Console pulsamos el botón **Show Editor**: a la derecha de la consola se abre el editor. Creamos un archivo nuevo y lo guardamos enseguida en la carpeta `scripts` de la carpeta de trabajo con el nombre `linereach_core.py`:

```
macOS:    /Users/<user>/linereach_lena/scripts/linereach_core.py
Windows:  C:\Users\<user>\linereach_lena\scripts\linereach_core.py
Linux:    /home/<user>/linereach_lena/scripts/linereach_core.py
```

En Windows y Linux no hemos comprobado esta ruta nosotros mismos; es la que indica la documentación de esos sistemas.

Acordemos ya el nombre. El archivo `linereach_core.py` es un script, como el script del proyecto, pero su papel es otro. El script del proyecto era una pregunta puntual al proyecto de QGIS, y para esos scripts puntuales seguimos creando en `scripts` un archivo aparte con el número de la lección al principio del nombre. En cambio, `linereach_core.py` es el comienzo de la propia herramienta: a partir de ahora no crearemos archivos nuevos, sino que completaremos y reorganizaremos este. Por eso su nombre no lleva número de lección. A este archivo lo llamamos **núcleo** hasta el final del libro.

Montamos el archivo siguiendo nuestros tres pasos.

**Paso «Tomamos los datos».** Necesitamos las tres líneas a la vez, así que cada una tiene su Del con su propio nombre. Junto a cada número escribimos de dónde sale: un número sin fuente no se puede comprobar al cabo de un año. Todo lo que va después del signo `#` es un **comentario**: Python se lo salta; está escrito para las personas. Los comentarios, como todo el código, los escribimos en inglés.

```python
# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV
```

Al mínimo también le hemos dado nombre, `strip_min`: así en la fórmula no quedan números «sueltos» cuyo significado haya que recordar.

**Paso «Calculamos».** La misma fórmula que en la consola, tres veces: para cada línea con su Del. El resultado de cada una, con su propio nombre: en lugar de un solo `strip_m`, ahora `strip_20kv`, `strip_220kv` y `strip_400kv`. Los metros ya no los repetimos en estos nombres: las unidades las escribiremos una sola vez, en la cabecera del archivo.

```python
# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)
```

Cada línea se calcula con los mismos cuatro movimientos: nombres → valores, suma, `max`, guardar. Todos los nombres de la derecha ya han aparecido más arriba, en el paso «Tomamos los datos», así que Python los conoce.

**Paso «Comprobamos el resultado».** Imprimimos los tres márgenes y la diferencia entre la línea más potente y la de 220 kV, que es para lo que hemos montado todo esto.

```python
# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
```

Arriba del archivo añadimos una cabecera: qué archivo es, en qué unidades van las distancias y de dónde salen las cifras. El archivo completo:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
```

Guardamos el archivo: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux (en estos sistemas, según la documentación; no lo hemos comprobado). Lo ejecutamos con el botón **Run Script** del editor. En la consola:

```
5.0
5.0
6.1
1.0999999999999996
```

Antes de la respuesta, la consola muestra además otra línea larga de servicio que empieza por `exec(`: es la forma en que QGIS ejecuta nuestro archivo. En la respuesta no influye.

## Por qué la diferencia da 1.0999999999999996

Los márgenes 5,0 y 6,1 son correctos, pero la diferencia, en lugar de 1,1, ha salido `1.0999999999999996`. La causa está en cómo guarda el ordenador los números decimales: en sistema binario, y la mayoría de las fracciones decimales no se pueden escribir en él de forma exacta (igual que 1/3 en notación decimal es 0,333… sin fin). En lugar de 6,1, en memoria hay la fracción binaria más cercana, y al restar esa diminuta discrepancia se ve en la decimosexta cifra [4]. Es una propiedad de los propios números `float`, no un error de la norma ni del código.

De aquí sale una regla para toda la herramienta: **redondeamos lo que mostramos, no lo que calculamos**. La función integrada `round`, con dos argumentos —el número y la cantidad de cifras tras el punto—, devuelve el valor redondeado [5]. Dentro del cálculo, el número se mantiene completo: si redondeáramos en cada paso, los errores de redondeo empezarían a acumularse. Por eso la línea de la diferencia no la tocamos, y al final del archivo, en el paso «Comprobamos el resultado», añadimos una línea más de impresión:

```python
print(round(strip_400kv - strip_220kv, 2))
```

Ahora el archivo completo queda así:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))
```

Guardamos el archivo y lo ejecutamos otra vez con el botón **Run Script**:

```
5.0
5.0
6.1
1.0999999999999996
1.1
```

La cuarta línea es la diferencia tal como la guarda Python. La quinta es la misma diferencia redondeada a dos cifras tras el punto: `round(…, 2)` ha dado `1.1`.

## Comprobamos el resultado por una segunda vía

Calculamos lo mismo a mano:

- 20 kV: 3,3 + 0,22 = 3,52; menor que 5, así que el margen es de 5 metros;
- 220 kV: 3,3 + 1,70 = 5,00; exactamente 5 metros;
- 400 kV: 3,3 + 2,80 = 6,10; mayor que 5, así que 6,1 metros.

El cálculo a mano coincide con el código. Pero el supuesto A1 dice: 5 metros para **todas** las líneas de hasta 220 kV, y nosotros hemos calculado tres. No hace falta comprobar cada fila; basta con ver cómo está construida la tabla 15: Del crece con la tensión, desde 0,08 m con Us = 3,6 kV hasta 1,70 m con Us = 245 kV [2, pág. 49]. Por tanto, en cualquier línea de hasta 220 kV, Del no supera 1,70, la suma 3,3 + Del no supera 5,0, y `max` siempre elegirá cinco. La línea de 220 kV es el caso más exigente, y si ella da exactamente 5,0, todas las líneas por debajo también dan 5,0.

Queda comparar la diferencia con la precisión del mapa. Según la especificación de la base BTN del IGN, el error medio cuadrático de la posición de los puntos claramente identificables es de 3 metros, y el máximo, de 5 metros [7]; en las líneas probablemente es mayor. La diferencia que marca la norma entre las líneas de 220 y 400 kV, 1,1 metros, es casi tres veces menor que el error medio incluso de los puntos claramente identificables, y en las líneas el error probablemente es todavía mayor. La afirmación del supuesto A1 queda comprobada con nuestro código, y la decisión de repartir los edificios en intervalos se apoya en cifras.

## Dato curioso

`round` sin segundo argumento redondea a un entero, pero no como nos enseñaron en el colegio. Cuando el número está justo en la mitad, Python elige el **par** [5]:

```python
print(round(0.5), round(1.5), round(2.5), round(3.5))
```

```
0 2 2 4
```

`print` admite varios valores separados por comas y los imprime en una sola línea, separados por un espacio. La idea del redondeo al par es que así, en una suma grande, los errores de redondeo se compensan entre sí. 0,5 + 1,5 + 2,5 + 3,5 = 8; redondeando al par sale 0 + 2 + 2 + 4 = 8, mientras que «la mitad siempre hacia arriba» daría 1 + 2 + 3 + 4 = 10.

## Secretos del programador

**`help` en lugar de buscar en internet.** `help(max)`, `help(round)`: la ayuda de la versión de Python que lleva dentro nuestro QGIS. Lo más fácil es leerla desde el final: ahí suele decirse en una frase qué devuelve la función.

**La fuente junto al número.** El comentario `# section 5.12.2` se escribe en un segundo y después ahorra una hora, cuando alguien (por ejemplo, nosotros mismos dentro de medio año) pregunte de dónde ha salido 2,80.

**Las unidades, una vez al principio del archivo.** La línea `# All distances are in metres.` parece sobrar mientras en el proyecto solo hay metros. Pero en los cálculos de ingeniería un error frecuente son metros sumados con kilómetros, o grados tomados por metros.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| value (valor) | aquello con lo que trabaja el programa; Python reduce cualquier línea a un solo valor |
| `int` | número entero, sin punto |
| `float` | número decimal; se guarda en forma binaria, por eso la mayoría de las fracciones decimales son aproximadas |
| type (tipo) | la clase de un valor: `int`, `float` y otros; la devuelve la función `type` |
| variable (variable) | nombre con el que se guarda un valor; en cada momento, un solo valor |
| assignment (asignación) | línea `name = value`: «guarda el valor de la derecha con el nombre de la izquierda» |
| function (función) | cálculo ya hecho con nombre: recibe argumentos entre paréntesis y devuelve un solo valor |
| argument (argumento) | valor que pasamos a una función entre paréntesis; los argumentos se separan con comas |
| return value (valor devuelto) | la respuesta de la función; Python la pone en el lugar de la llamada |
| built-in function (función integrada) | función que siempre está en Python: `print`, `max`, `min`, `type`, `round`, `help` |
| comment (comentario) | texto después de `#`; Python se lo salta |
| script (script) | archivo con código; Python ejecuta sus líneas de arriba abajo |
| highest voltage of the network, Us (tensión más elevada de la red) | tensión según la cual la norma elige Del; algo mayor que la nominal |
| core (núcleo) | la parte de LineReach con las reglas y los cálculos sin mapa, en Python puro |

## Si algo falla

Un mensaje de error se lee por la **última línea**: en ella están el tipo de error y la explicación. Si el error lo ha dado un archivo, más arriba aparecen el número de línea (`line 4`) y la propia línea con las marcas `^^^` bajo el punto donde Python ha tropezado. Los números de línea se ven a la izquierda en el editor. Todos los mensajes de abajo son reales, de Python 3.12 dentro de QGIS 4.4.

**Errata en un nombre.** Las mayúsculas y las minúsculas se distinguen, así que `d_el_20Kv` es para Python un nombre desconocido:

```
NameError: name 'd_el_20Kv' is not defined. Did you mean: 'd_el_20kv'?
```

Python mismo sugiere un nombre parecido. El mismo error aparece si la línea de la asignación se ha puesto por debajo de la línea que usa ese nombre: el archivo se lee de arriba abajo.

**Coma en lugar de punto.** `d_add = 3,3` no da error, y eso es lo traicionero: la coma separa valores, y con el nombre queda guardado un par de números, `(3, 3)`. El error aparecerá más tarde, en la fórmula:

```
TypeError: can only concatenate tuple (not "float") to tuple
```

`tuple` es un par así (en general, un conjunto de valores separados por comas). Si el error señala la línea de la fórmula y la fórmula parece correcta, revisamos las líneas donde los números recibieron su valor.

**Espacio al principio de la línea.** Un espacio de más delante de `strip_min = 5.0`:

```
IndentationError: unexpected indent
```

La sangría al principio de una línea significa algo en Python, así que no se puede desplazar una línea sin más. Quitamos el espacio.

**La fórmula a la izquierda del signo `=`.** `3.3 + 0.22 = strip_20kv`:

```
SyntaxError: cannot assign to expression here. Maybe you meant '==' instead of '='?
```

El nombre siempre a la izquierda y el valor a la derecha: «con este nombre, guarda esto».

**Un nombre que empieza por una cifra.** `400kv = 2.80`:

```
SyntaxError: invalid decimal literal
```

Python ha visto cifras y ha supuesto que empieza un número. Un nombre puede llevar cifras, pero no al principio: `d_el_400kv`.

**Coma olvidada entre argumentos.** `max(3.3 + 0.22 5.0)`:

```
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

**Función sin argumentos.** `max()`:

```
TypeError: max expected at least 1 argument, got 0
```

**Paréntesis olvidados.** Si en lugar de un número se ha impreso `<built-in function max>`, en algún sitio hay un nombre de función sin paréntesis: la función se ha mostrado, no se ha ejecutado.

## Sus datos

Tome las líneas de su municipio. La tensión de cada línea suele estar anotada en el mapa de OpenStreetMap, en la etiqueta `voltage`, en voltios: una línea de 132 kV figura como `132000`. Con la tabla 1 de la norma busque la tensión más elevada de la red [1, apdo. 1.2], y con la tabla 15, Del [1, apdo. 5.2]. Las tensiones principales de las redes en España la norma las señala como preferentes: 20, 66, 132, 220 y 400 kV, a las que corresponden Us de 24; 72,5; 145; 245 y 420 kV [2, págs. 2–3].

Añada al archivo una línea en cada paso: Del con su propio nombre, en «Tomamos los datos»; la fórmula, en «Calculamos»; `print`, en «Comprobamos el resultado». Para todas las líneas con Us de hasta 245 kV debe salir `5.0`, y para 400 kV, `6.1`. Si sale otra cosa, compruebe que Del se ha tomado de la columna Del y no de la contigua, Dpp (la distancia entre los conductores de la propia línea), y que el número lleva punto y no coma.

## Tres preguntas para pensar

1. ¿En qué movimientos ejecuta Python la línea `strip_220kv = max(d_add + d_el_220kv, strip_min)` y por qué después de ella no aparece nada en pantalla?

:::{dropdown} Respuesta
Primero sustituye los nombres por sus valores: `max(3.3 + 1.70, 5.0)`. Después calcula la suma: `max(5.0, 5.0)`. Después ejecuta la función, que devuelve el mayor: `5.0`. En el último movimiento guarda el valor con el nombre `strip_220kv`. En pantalla no hay nada porque a la izquierda hay un nombre: Python ha guardado el valor, no lo ha mostrado. Para verlo hace falta `print` (en un archivo) o preguntar por el nombre (en la consola).
:::

2. En la norma dice «con un mínimo de 5 metros», y en el código va `max`. ¿Por qué no `min`?

:::{dropdown} Respuesta
«Un mínimo de 5 metros» significa «no menos de 5 metros»: de la fórmula y el cinco, siempre queda el mayor. `max` recorre los argumentos y devuelve el mayor; `min`, el menor. Con `min`, para la línea de 20 kV salían 3,52 m, un margen menor que el que permite la norma.
:::

3. En la consola nos bastaba un solo nombre, `d_el`, y le cambiábamos el valor. ¿Por qué en el archivo cada línea tiene su propio nombre: `d_el_20kv`, `d_el_220kv`, `d_el_400kv`?

:::{dropdown} Respuesta
Con un nombre se guarda en cada momento un solo valor; una asignación nueva borra la anterior. En la consola calculábamos las líneas una tras otra y mirábamos la respuesta al momento. En el archivo, los tres márgenes tienen que existir a la vez para imprimirlos y compararlos, así que cada Del y cada margen tienen su propio nombre.
:::

## Tres ejercicios

1. En Asturias hay muchas líneas de 132 kV. Añada a `linereach_core.py` una línea así (Us = 145 kV, Del según la tabla 15: 1,20 m), calcule su margen e imprímalo.

:::{dropdown} Respuesta
Una línea en cada paso del archivo:

```python
d_el_132kv = 1.20  # 132 kV line: Us = 145 kV
```

```python
strip_132kv = max(d_add + d_el_132kv, strip_min)
```

```python
print(strip_132kv)
```

```
5.0
```

3,3 + 1,20 = 4,5, menos de cinco, así que el margen es de 5 metros, como en todas las líneas de hasta 220 kV. Si ponemos `print(strip_132kv)` por encima de la línea que calcula `strip_132kv`, saldrá un `NameError`: el archivo se lee de arriba abajo.
:::

2. Obtenga en la consola la versión de QGIS, pero no se limite a mostrarla: guárdela con el nombre `qgis_version` e imprímala.

:::{dropdown} Respuesta
```python
qgis_version = Qgis.version()
```

```python
print(qgis_version)
```

```
4.4.0-Auckland
```

`Qgis` es el objeto del propio QGIS con los datos generales del programa. `version()` es su función que devuelve el número de versión; los paréntesis significan «ejecuta». Según el esquema de la lección, Python sustituye la llamada por su respuesta y la guarda con el nombre `qgis_version`. Por eso la primera línea no muestra nada y la segunda imprime.
:::

3. Abra el proyecto `linereach_lena.qgz`, guarde con el nombre `project_crs` el código del sistema de referencia de coordenadas del proyecto e imprímalo.

:::{dropdown} Respuesta
```python
project_crs = QgsProject.instance().crs().authid()
```

```python
print(project_crs)
```

```
EPSG:25830
```

La cadena se lee de izquierda a derecha, punto a punto, y cada movimiento es una función cuya respuesta pasa a la siguiente. `QgsProject` es el proyecto de QGIS (Qgs: «parte de QGIS»). `instance()` devuelve el proyecto abierto en este momento. De él, `crs()` devuelve el sistema de referencia de coordenadas (Coordinate Reference System). De este, `authid()` devuelve el código en el registro EPSG. La última respuesta, Python la guarda con el nombre `project_crs`.
:::

## Notas y fuentes

1. Real Decreto 223/2008, de 15 de febrero, ITC-LAT 07 «Líneas aéreas con conductores desnudos»: apdo. 1.2, tabla 1; apdo. 5.2, tabla 15; apdo. 5.12.2. BOE-A-2008-5269, texto consolidado. <https://www.boe.es/eli/es/rd/2008/02/15/223/con> (consultado el 03.12.2026).
2. Ministerio de Industria, «Guía Técnica de Aplicación ITC-LAT 07», edición 2, abril de 2019: texto de la norma con aclaraciones. Tabla 1, págs. 2–3; tabla 15, pág. 49; apdo. 5.12.2, págs. 66–67. <https://industria.gob.es/Calidad-Industrial/seguridadindustrial/instalacionesindustriales/lineas-alta-tension/Paginas/lineas-alta-tension.aspx> (cifras cotejadas el 04.12.2026).
3. Python Software Foundation, «The Python Tutorial», 3.1.1 Numbers. <https://docs.python.org/3/tutorial/introduction.html#numbers>
4. Python Software Foundation, «The Python Tutorial», 15. Floating-Point Arithmetic: Issues and Limitations. <https://docs.python.org/3/tutorial/floatingpoint.html>
5. Python Software Foundation, «Built-in Functions»: `max`, `min`, `round`, `type`, `print`, `help`. <https://docs.python.org/3/library/functions.html>
6. PEP 8 — Style Guide for Python Code, «Naming Conventions». <https://peps.python.org/pep-0008/#naming-conventions>
7. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», apdo. 4.1. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026).
