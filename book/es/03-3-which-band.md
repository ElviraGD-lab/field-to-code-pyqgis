---
title: "En qué intervalo cae un edificio"
---

## Dónde lo dejamos

En la carpeta `scripts` de la carpeta de trabajo `linereach_lena` está `linereach_core.py`, el núcleo de LineReach, las reglas sin mapa. Ahora mismo sabe hacer dos cosas:
- calcula, según la norma ITC-LAT 07, el margen desde el conductor extremo para las líneas de 20, 220 y 400 kV (`5.0`, `5.0`, `6.1`);
- convierte la etiqueta `voltage` de OpenStreetMap, el texto `"30000;12000"`, en la tensión de 30,0 kV.

El archivo está dividido en los pasos «Tomamos los datos», «Calculamos» y «Comprobamos el resultado».

La pregunta principal de la herramienta todavía no la hemos tocado: a qué distancia está el edificio de la línea. Los edificios no los repartimos según la franja de la norma, sino en intervalos de distancia. Los límites de los intervalos están en el archivo de intervalos, `config/distance_bands.csv`, en la carpeta de la herramienta `linereach`. La regla es esta: el límite inferior entra en el intervalo y el superior no.

## Qué queremos saber

La pregunta de la lección: ¿en qué intervalo cae un edificio si está, por ejemplo, a 25 metros de la línea? Para una persona que mira la tabla, la respuesta es evidente. El ordenador tiene que llegar a ella por sí mismo, haciendo preguntas una tras otra —«¿menos de 10?», «¿menos de 25?»— y eligiendo la respuesta según el resultado. Hoy enseñamos a Python a hacer esas preguntas y a elegir el camino según la respuesta.

El código vuelve a pertenecer al núcleo: entra un número, la distancia en metros, y sale el número del intervalo. No hace falta mapa. Ahora los pasos son cuatro:

1. **Tomamos los datos**: los límites de los intervalos del archivo de intervalos y la distancia del edificio a la línea.
2. **Comprobamos la entrada**: una distancia no puede ser negativa.
3. **Calculamos**: elegimos el intervalo.
4. **Comprobamos el resultado**: probamos distancias en los puntos más traicioneros, los límites, y las cotejamos con la respuesta obtenida a mano.

Al terminar la lección, `linereach_core.py` imprimirá una línea más: `distance 25.0 m -> band 3`.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde consultarlo |
|---|---|---|---|---|
| Límites de los intervalos de distancia | archivo de intervalos de LineReach `config/distance_bands.csv` | nuestro archivo | no se aplica | carpeta de la herramienta `linereach` |
| Regla «el límite inferior entra, el superior no» | pliego de condiciones de LineReach, `docs/SPEC.md`, apartado del cálculo | nuestro archivo | no se aplica | carpeta de la herramienta `linereach` |

No hace falta descargar nada: el archivo está en nuestra carpeta de la herramienta y lo abrimos en VS Code. El código que lee estos archivos por sí mismo llegará cuando el cálculo lo necesite. Ahora copiamos a mano sus cinco líneas en el código, igual que antes copiábamos las cifras de la tabla de la norma. Esto es lo que contiene [1]:

```
band,from_m,to_m,label
1,0,10,under or beside the conductors
2,10,25,very close
3,25,50,close
4,50,100,near
5,100,,beyond 100 m
```

Cada línea es un intervalo: el número (`band`), el límite inferior (`from_m`), el límite superior (`to_m`) y una etiqueta. En el quinto intervalo, entre las dos comas no hay nada: **no tiene límite superior**, el intervalo se extiende todo lo lejos que haga falta. Ese hueco vacío nos hará falta más adelante.

## La idea de la lección: los PK desde la línea

Imaginemos la distancia a la línea como una traza con sus PK. El cero está junto al conductor, y después vienen las marcas de 10, 25, 50 y 100 metros. El edificio es un punto de esa traza:

```
distance from the line, m
0          10             25                  50                        100
[--band 1--)[---band 2---)[------band 3------)[--------band 4---------)[------ band 5 ------>

[ = the boundary belongs to the band      ) = the boundary does not belong to it
```

El corchete significa «el límite entra», y el paréntesis, «no entra» [2]. Por eso exactamente 25 metros ya es el tercer intervalo, y cada edificio cae en un único intervalo.

¿Cómo encontramos el intervalo de un edificio? Recorremos la traza desde el cero y en cada intervalo preguntamos: «¿está aquí el edificio?». La respuesta siempre es una de dos: sí o no. Al primer «sí» nos paramos: esa es la respuesta. Todo el trabajo de la lección cabe en tres ideas:

1. **Una comparación es una pregunta a la que Python responde con un solo valor: `True` o `False`.** La regla que ya conocemos no cambia: Python reduce la expresión a un solo valor. Solo que ahora ese valor no es un número ni un texto, sino una respuesta de «sí» o «no».
2. **`if` es una bifurcación.** Según esa respuesta, Python elige qué líneas ejecutar.
3. **La cadena `if` / `elif` hace las preguntas por intervalos, en orden, y se para en el primer «sí».**

Abajo van cinco piezas: la comparación, la comparación encadenada, las palabras `and`/`or`/`not`, la «nada» (`None`) y la propia bifurcación. Después montamos el código con ellas.

## Pieza 1. Una comparación responde «sí» o «no»

Abrimos **Plugins → Python Console** y preguntamos si 25 es menor que 50:

```python
25.0 < 50.0
```

```
True
```

```python
25.0 < 10.0
```

```
False
```

`True` («verdadero», sí) y `False` («falso», no) son valores, igual que los números y los textos. Tienen su propio tipo:

```python
type(25.0 < 50.0)
```

```
<class 'bool'>
```

El tipo se llama `bool`. Este tipo tiene exactamente dos valores, y se escriben con mayúscula y sin comillas. `True` entre comillas ya es un texto de cuatro letras, no una respuesta.

Hay seis signos de comparación:

| Signo | Pregunta | Ejemplo | Resultado |
|---|---|---|---|
| `<` | ¿menor? | `24.9 < 25.0` | `True` |
| `<=` | ¿menor o igual? | `25.0 <= 25.0` | `True` |
| `>` | ¿mayor? | `25.0 > 25.0` | `False` |
| `>=` | ¿mayor o igual? | `25.0 >= 25.0` | `True` |
| `==` | ¿igual? | `10 == 10.0` | `True` |
| `!=` | ¿distinto? | `25.0 != 25.0` | `False` |

Lo más importante de esta tabla es la diferencia entre `=` y `==`. El signo simple `=` significa «guarda con este nombre»: es una orden. El doble `==` significa «¿son iguales?»: es una pregunta. Si los confundimos dentro de una bifurcación, Python se niega a ejecutar la línea y él mismo indica qué pasa (el mensaje está en el apartado «Si algo falla»).

Vemos cómo se comporta la comparación con tipos distintos:

```python
10 == 10.0
```

```
True
```

```python
"30000" == 30000
```

```
False
```

El entero `10` y el decimal `10.0` son iguales: son el mismo número. En cambio, el texto `"30000"` y el número `30000` no son iguales: son valores de tipos distintos. Python no convierte uno en otro sin avisar.

Y una trampa que ya nos encontramos al calcular el margen. La diferencia entre 6,1 y 5,0 Python la calcula como `1.0999999999999996`: los números decimales se guardan en forma binaria, con un error diminuto. Por eso:

```python
6.1 - 5.0 == 1.1
```

```
False
```

Para las distancias no es un problema: casi nunca preguntamos «¿es igual?», sino «¿es menor?». Si hace falta comprobar una igualdad, primero redondeamos: `round(6.1 - 5.0, 2) == 1.1` da `True`.

## Pieza 2. La comparación encadenada: la regla del intervalo en una línea

La regla del intervalo del archivo de intervalos dice: la distancia no es menor que el límite inferior y es menor que el superior. En Python se puede escribir casi como en un libro de matemáticas:

```python
distance_m = 25.0
```

```python
10.0 <= distance_m < 25.0
```

```
False
```

```python
25.0 <= distance_m < 50.0
```

```
True
```

Un edificio a 25 metros no está en el segundo intervalo (10–25), sino en el tercero (25–50): el límite inferior entra y el superior no. Exactamente como en el esquema de los PK.

¿Cómo lee Python una comparación encadenada? Como dos preguntas que tienen que recibir las dos un «sí» [5]. La expresión `10.0 <= distance_m < 25.0` significa lo mismo que:

```python
10.0 <= distance_m and distance_m < 25.0
```

```
False
```

Aquí ha aparecido la palabra `and`, y esa es la pieza siguiente.

## Pieza 3. `and`, `or`, `not`: cómo combinar respuestas

Una sola pregunta muchas veces no basta. Las palabras `and` («y»), `or` («o») y `not` («no») forman una respuesta a partir de varias [4]:

- **`and`** da `True` solo si **las dos** respuestas son `True`;
- **`or`** da `True` si **al menos una** respuesta es `True`;
- **`not`** invierte la respuesta: `True` pasa a ser `False`, y al revés.

```python
True and False
```

```
False
```

```python
False or True
```

```
True
```

```python
not True
```

```
False
```

En nuestra tarea queda así. Una distancia vale si no es negativa: `distance_m >= 0`. Por tanto, «la distancia no vale» es `not distance_m >= 0`:

```python
not distance_m >= 0
```

```
False
```

Para 25 metros la respuesta es `False`: la distancia está bien.

`and` y `or` tienen una propiedad que enseguida nos será muy útil: **Python comprueba primero la parte izquierda y no toca la derecha si la respuesta ya está clara** [4]. Si a la izquierda de `or` hay `True`, toda la expresión ya es `True`, y la parte derecha Python ni siquiera la calcula. Si a la izquierda de `and` hay `False`, todo es ya `False`. Esto se llama **evaluación en cortocircuito**. Conviene recordarla: nos salvará en la pieza siguiente.

## Pieza 4. `None`: «aquí no hay nada»

Volvemos al quinto intervalo. En el archivo no tiene límite superior. ¿Cómo se escribe en código «no hay límite»? Con un número no se puede: cualquier número, por grande que sea, sigue siendo un límite. Para la «nada», Python tiene un valor especial, **`None`** [6]:

```python
band5_to_m = None
```

```python
print(band5_to_m)
```

```
None
```

```python
type(band5_to_m)
```

```
<class 'NoneType'>
```

`None` no es cero ni un texto vacío. Es un valor aparte, con su propio tipo, `NoneType`, y significa exactamente una cosa: «no hay valor». Una particularidad de la consola: si tecleamos solo `band5_to_m`, la consola no muestra nada. Python se comporta así con todo lo que vale `None`: no hay nada que mostrar. Para ver `None` hace falta `print`.

Ahora lo principal. Con la «nada» no se pueden comparar números:

```python
250.0 < band5_to_m
```

```
TypeError: '<' not supported between instances of 'float' and 'NoneType'
```

«El signo `<` no funciona entre un número decimal y NoneType». Y es lo correcto: la pregunta «¿son 250 metros menos que un límite que no existe?» no tiene respuesta.

Por tanto, con un nombre que puede contener `None` se trabaja en dos pasos: primero se pregunta si hay valor y, solo si lo hay, se compara. Para preguntar «¿es `None`?» se usa la palabra `is` [7]:

```python
band5_to_m is None
```

```
True
```

Y ahora unimos las preguntas con `or`, y aquí actúa la evaluación en cortocircuito:

```python
band5_to_m is None or 250.0 < band5_to_m
```

```
True
```

Python lee desde la izquierda. `band5_to_m is None` da `True`, así que toda la expresión ya es `True`, y la comparación peligrosa de la derecha ni siquiera la empieza. Si el límite superior fuera un número, la parte izquierda daría `False`, y Python compararía honradamente la distancia con el límite.

**El orden de las partes aquí no es casual.** Las cambiamos de sitio:

```python
250.0 < band5_to_m or band5_to_m is None
```

```
TypeError: '<' not supported between instances of 'float' and 'NoneType'
```

Python ha empezado por la parte izquierda y ha fallado en ella; la comprobación de `None` no ha llegado a hacerse. De aquí sale una regla: **primero preguntamos si hay valor, y después trabajamos con él.**

En nuestro archivo, hoy `None` nos hará falta en otro papel. Mientras no se ha encontrado el intervalo del edificio, todavía no hay respuesta, y lo honesto es escribirlo como `band = None`. Si el intervalo no llega a encontrarse, por ejemplo porque la distancia es negativa, en la respuesta quedará `None`, y lo veremos. Y la regla «primero si hay, después cuál» nos servirá en el primer ejercicio de la lección y más adelante, cuando los intervalos se lean de un archivo y haya que preguntar a cada uno si tiene límite superior.

## Pieza 5. La bifurcación `if` / `elif` / `else`

Todo está listo para que Python empiece a elegir camino. Una bifurcación se escribe así [3]:

```python
if distance_m < 10.0:
    band = 1
elif distance_m < 25.0:
    band = 2
else:
    band = 3
```

Se lee casi como en inglés: «si… si no, si… si no». Vemos de qué partes consta:

- **`if`, luego la pregunta, luego dos puntos.** La pregunta es cualquier expresión que se reduzca a `True` o `False`. Los dos puntos dicen: «a continuación, qué hacer si la respuesta es sí».
- **Las líneas desplazadas a la derecha** son el bloque: lo que se ejecutará si la respuesta es «sí». La sangría no es un adorno, sino parte del lenguaje: así sabe Python dónde empieza el bloque y dónde termina. Lo habitual es una sangría de cuatro espacios [7]. Si el editor de QGIS ha desplazado él solo la línea después de los dos puntos, bien; si no, ponemos cuatro espacios.
- **`elif`** (abreviatura de else if, «si no, si») es la pregunta siguiente. Solo se hace si todas las preguntas anteriores han recibido un «no».
- **`else`** («si no») va sin pregunta. Su bloque se ejecuta si todas las preguntas han recibido un «no».

La regla principal de la bifurcación: **Python va de arriba abajo, ejecuta el bloque de la primera pregunta con respuesta `True` y se salta todo lo demás.** Aunque más abajo haya otras preguntas con respuesta «sí», no les llegará el turno.

Por cierto, esta bifurcación corta también funciona. Se apoya en el orden de las preguntas: a `elif distance_m < 25.0` solo llegan los edificios que ya no están por debajo de 10. Pero en la herramienta escribiremos para cada intervalo su regla completa, con el límite inferior y el superior, como en el archivo de intervalos. Así cada línea del código se puede cotejar con una línea del archivo, y la regla no depende del orden en que estén las preguntas.

Sobre la consola: teclear una bifurcación en la consola es incómodo. Después de una línea con dos puntos, la consola espera la continuación (al principio de la línea aparece `...`), y para terminar hay que pulsar **Enter** en una línea vacía. Por eso las bifurcaciones las escribimos en un archivo, en el editor.

## Al archivo

Añadimos lo nuevo a `linereach_core.py`, cada parte en su paso. En la cabecera del archivo anotamos de dónde salen los intervalos y cuál es su regla.

Al final de la cabecera añadimos dos líneas:

```python
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
```

**Tomamos los datos.** Cinco intervalos, nueve nombres: los cuatro primeros tienen límite inferior y superior; el quinto, solo inferior, porque no tiene superior. Los límites los escribimos como números decimales, igual que todas las distancias de nuestro archivo. La última línea es la distancia del edificio a la línea. De momento la escribimos a mano; más adelante llegará de la geometría.

```python
band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

distance_m = 25.0     # distance from a building to the nearest line
```

Nueve nombres para cinco líneas del archivo parecen aparatosos, y es verdad. Más adelante aprenderemos a guardar estos datos de forma compacta y a leerlos nosotros mismos del archivo; por ahora, cada nombre guarda exactamente un valor, y cada uno se ve a simple vista.

**Comprobamos la entrada.** Es un paso nuevo. La respuesta a la pregunta «¿vale la distancia?» la guardamos con un nombre, porque nos servirá en la bifurcación.

```python
# Check the input
distance_ok = distance_m >= 0     # a distance cannot be negative
```

En `distance_ok` queda guardado `True` o `False`. A una respuesta se le puede asignar un nombre igual que a un número.

**Calculamos.** Primero anotamos con honestidad que todavía no hay respuesta. Después va la bifurcación: la comprobación de la entrada y los cinco intervalos por orden, cada uno con su regla del archivo de intervalos. El último `else` atrapa un caso que no debería darse.

```python
band = None                       # None: no band found yet
if not distance_ok:
    print(f"distance {distance_m} m is negative: check the measurement")
elif band1_from_m <= distance_m < band1_to_m:
    band = 1
elif band2_from_m <= distance_m < band2_to_m:
    band = 2
elif band3_from_m <= distance_m < band3_to_m:
    band = 3
elif band4_from_m <= distance_m < band4_to_m:
    band = 4
elif band5_from_m <= distance_m:      # the last band has no upper boundary
    band = 5
else:
    print(f"distance {distance_m} m fits no band: check the band boundaries")
```

Vemos las líneas que no se entienden a la primera.

- `band = None` antes de la bifurcación. La respuesta solo aparece en la rama de un intervalo: `band = 1`, `band = 2`, etc. Pero en dos ramas no hay respuesta: con una distancia negativa y en `else`. Sin la primera línea, el nombre `band` no recibiría ningún valor en esos casos, y la última línea del archivo, la que imprime `band`, fallaría con el error `NameError: name 'band' is not defined`. Con ella, en la respuesta queda un «no hay intervalo» honesto.
- `if not distance_ok:`: «si la distancia no vale». Es la primera pregunta. Con una distancia negativa imprimimos un aviso, y `band` se queda en `None`. A los intervalos no les llega el turno.
- En los intervalos 1–4, los dos límites son números, así que la regla está escrita como comparación encadenada, letra por letra como en el archivo de intervalos.
- El quinto intervalo no tiene límite superior, así que la pregunta es una sola: «¿100 o más?».
- Con nuestros límites, `else` no se activará nunca: cualquier distancia no negativa cae en algún intervalo. Hace falta por si alguien deja un hueco entre los límites en el archivo de intervalos. Entonces el código no se callará, sino que lo dirá.

Aquí puede surgir una pregunta legítima: ¿para qué preguntar en el quinto intervalo «¿100 o más?», si a esa línea solo llegan los edificios a 100 metros o más? ¿Por qué no escribirlo más corto, `else: band = 5`?

**En pocas palabras:** con una configuración correcta las respuestas serían las mismas, pero la pregunta hace falta por si hay una errata en la configuración.

Supongamos que alguien, por error, ha escrito 90 en lugar de 100 como límite superior del cuarto intervalo. En la traza ha aparecido un hueco:

```
metres:   0 ──── 10 ──── 25 ──── 50 ──── 90 ░░░░ 100 ────────►
band:        1       2       3       4     hole       5
```

De 90 a 100 metros no pasa ningún intervalo. Llevamos por las preguntas un edificio a 95 metros, que cae justo en el hueco:

| Pregunta | Para 95 m |
|---|---|
| ¿de 0 a 10? | no |
| ¿de 10 a 25? | no |
| ¿de 25 a 50? | no |
| ¿de 50 a 90? | no: 95 es mayor que 90 |
| ¿100 o más? | no: 95 es menor que 100 |
| `else` | imprime «check the band boundaries» |

Nos hemos enterado de la errata. Con la forma corta `else: band = 5`, el edificio a 95 metros habría recibido sin avisar el quinto intervalo, «más de 100 m». Eso no es verdad, y nadie lo habría notado. Por eso cada intervalo, también el último, tiene su propia pregunta, y `else` se queda como trampa para errores.

Seguimos la bifurcación para `distance_m = 25.0`, pregunta a pregunta:

| Pregunta | Cómo la ve Python | Resultado | Qué pasa después |
|---|---|---|---|
| `not distance_ok` | `not True` | `False` | a la siguiente |
| intervalo 1 | `0.0 <= 25.0 < 10.0` | `False` | a la siguiente |
| intervalo 2 | `10.0 <= 25.0 < 25.0` | `False` | a la siguiente |
| intervalo 3 | `25.0 <= 25.0 < 50.0` | `True` | `band = 3`; el resto se salta |

El cuarto y el quinto intervalo Python ni siquiera los ha comprobado: el primer «sí» ya se había encontrado.

**Comprobamos el resultado.** Una línea nueva al final del archivo:

```python
print(f"distance {distance_m} m -> band {band}")
```

El archivo completo:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

distance_m = 25.0     # distance from a building to the nearest line

# Check the input
distance_ok = distance_m >= 0     # a distance cannot be negative

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV

band = None                       # None: no band found yet
if not distance_ok:
    print(f"distance {distance_m} m is negative: check the measurement")
elif band1_from_m <= distance_m < band1_to_m:
    band = 1
elif band2_from_m <= distance_m < band2_to_m:
    band = 2
elif band3_from_m <= distance_m < band3_to_m:
    band = 3
elif band4_from_m <= distance_m < band4_to_m:
    band = 4
elif band5_from_m <= distance_m:      # the last band has no upper boundary
    band = 5
else:
    print(f"distance {distance_m} m fits no band: check the band boundaries")

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))

print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(f"distance {distance_m} m -> band {band}")
```

Guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux; para estos dos sistemas, según la documentación: no lo hemos comprobado) y ejecutamos con el botón **Run Script**:

```
5.0
5.0
6.1
1.0999999999999996
1.1
['30000', '12000']
voltage tag 30000;12000 -> 30.0 kV
distance 25.0 m -> band 3
```

## Comprobamos el resultado por una segunda vía

Una respuesta correcta no demuestra todavía nada. Los errores de un código así viven en los límites: un `<` confundido con `<=` solo se notará en un edificio justo en la marca. Por eso comprobamos las distancias más traicioneras: las propias marcas de 10, 25 y 100 metros, valores justo por debajo de las marcas de 25 y 100 y, además, un edificio dentro del primer intervalo, un edificio lejano y un número negativo. Primero buscamos la respuesta a mano con la regla «el límite inferior entra, el superior no»; después cambiamos en el archivo el valor de `distance_m`, ejecutamos y comparamos la última línea:

| `distance_m` | A mano | El código imprime |
|---|---|---|
| `4.2` | 1 | `distance 4.2 m -> band 1` |
| `10.0` | 2: el límite 10 entra en el segundo | `distance 10.0 m -> band 2` |
| `24.9` | 2 | `distance 24.9 m -> band 2` |
| `25.0` | 3: el límite 25 entra en el tercero | `distance 25.0 m -> band 3` |
| `99.99` | 4 | `distance 99.99 m -> band 4` |
| `100.0` | 5 | `distance 100.0 m -> band 5` |
| `250.0` | 5: no hay límite superior | `distance 250.0 m -> band 5` |
| `-3.0` | no hay intervalo | `distance -3.0 m is negative: check the measurement` y `distance -3.0 m -> band None` |

El aviso para `-3.0` aparece en la primera línea de la respuesta, encima de los márgenes: la bifurcación se ejecuta antes que el paso «Comprobamos el resultado».

Las ocho coinciden. Ocho ejecuciones a mano cansan, y eso también es una lección: pronto enseñaremos a Python a recorrer él mismo una lista de distancias.

Comprobamos también el seguro de `else`. Estropeamos la configuración a propósito: escribimos `band4_to_m = 90.0`, como si alguien se hubiera equivocado en el archivo, y ejecutamos con `distance_m = 95.0`. El código responde:

```
distance 95.0 m fits no band: check the band boundaries
```

y en la última línea aparece `band None`. El hueco en la configuración no ha pasado desapercibido. Volvemos a poner `band4_to_m = 100.0`.

## Dato curioso

El tipo `bool` lleva el nombre del matemático inglés George Boole. Boole fue casi autodidacta; en 1849, sin título universitario, lo nombraron profesor de matemáticas en el Queen's College de Cork, en Irlanda, y en 1854 publicó «An Investigation of the Laws of Thought» [9]. En ese libro, Boole escribió la lógica como un álgebra: para él, un enunciado es verdadero o falso, y con esos valores se puede calcular como con números. Antes de Boole, la lógica se basaba en un catálogo de formas correctas de razonar; él le aplicó los métodos del álgebra simbólica [9], y cien años después sobre eso creció toda la técnica digital.

Con el cálculo, la relación de `True` y `False` en Python es literal. `bool` está construido como una variante del número entero [6]: `True` se comporta como 1, y `False`, como 0.

```python
True + True
```

```
2
```

Suena a curiosidad, pero pronto será un recurso: si cada edificio tiene una respuesta a «¿está a menos de 25 metros?», la suma de esas respuestas es el número de esos edificios.

## Secretos del programador

**Comprobar primero los límites.** En cualquier regla con intervalos, los valores más peligrosos son el propio límite y sus vecinos. Si el código ha repartido bien 9,99, 10 y 10,01, casi seguro que también reparte bien el centro del intervalo. Así se comprueban los programas de ingeniería en todas partes, y así comprobaremos LineReach antes de publicarlo.

**Por `None` se pregunta con `is`.** La guía de estilo de Python (PEP 8) lo dice claramente: con `None` hay que comparar mediante `is` o `is not`, no mediante `==` [7]. La costumbre es sencilla, y quien lee el código ve enseguida que aquí se comprueba «si hay valor», no se comparan números.

**Primero «si hay», después «cuál».** Antes de comparar un valor que puede resultar `None`, lo comprobamos frente a `None` a la izquierda de `or` o de `and`. La evaluación en cortocircuito no dejará que Python llegue a la comparación peligrosa.

**Cuatro espacios, no tabulador.** La sangría de un bloque es parte del lenguaje, y una sangría distinta en líneas vecinas Python la considera un error. Mantenemos siempre cuatro espacios [7]. Si un código copiado de algún sitio da un error de sangría, lo primero es mirar si mezcla espacios y tabuladores.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| comparison operator (signo de comparación) | `<`, `<=`, `>`, `>=`, `==`, `!=`: hace una pregunta cuya respuesta es `True` o `False` |
| `bool` (valor booleano) | tipo con dos valores, `True` y `False` |
| chained comparison (comparación encadenada) | `a <= x < b`: dos preguntas a la vez; las dos tienen que recibir un «sí» |
| `and`, `or`, `not` (operadores lógicos) | combinan respuestas: «las dos», «al menos una», «al revés» |
| short-circuit evaluation (evaluación en cortocircuito) | Python no calcula la parte derecha de `and`/`or` si la respuesta ya está clara por la izquierda |
| `None` | valor especial «aquí no hay nada»; tipo `NoneType` |
| `is` | pregunta «¿es este mismo valor?»; con `None` solo se compara así |
| conditional statement (bifurcación) | `if` / `elif` / `else`: ejecuta el bloque de la primera pregunta con respuesta `True` |
| block (bloque) | líneas con sangría bajo una línea con dos puntos; se ejecutan juntas |
| indentation (sangría) | espacios al principio de la línea; en Python son parte del lenguaje, lo habitual son cuatro |
| half-open interval (intervalo semiabierto) | el límite inferior entra y el superior no: `from_m <= d < to_m` |

## Si algo falla

Todos los mensajes son reales, de Python 3.12 dentro de QGIS 4.4.

**`=` en lugar de `==` en una pregunta.** La línea `if distance_m = 25.0:`:

```
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```

Python mismo lo sugiere: «¿quizá querías decir `==`?». En una pregunta hace falta el signo doble.

**Dos puntos olvidados.** `if distance_m < 10.0` sin dos puntos al final:

```
SyntaxError: expected ':'
```

**Sin sangría bajo `if`.** El bloque está escrito desde el principio de la línea:

```
IndentationError: expected an indented block after 'if' statement on line 2
```

«Se esperaba un bloque con sangría después de `if` en la línea 2».

**Sangría donde no se espera.** Una línea tiene sangría aunque encima no hay dos puntos:

```
IndentationError: unexpected indent
```

**`elif` con una sangría distinta de la de `if`.** Por ejemplo, `if` desde el principio de la línea y `elif` dos espacios más a la derecha:

```
IndentationError: unindent does not match any outer indentation level
```

`if`, `elif` y `else` de una misma bifurcación tienen que llevar la misma sangría.

**`Else` con mayúscula.** Las palabras de Python se escriben en minúsculas; `Else` es para él un nombre desconocido:

```
SyntaxError: invalid syntax
```

Con `True`, `False` y `None` es al revés: solo con mayúscula.

**Comparación con `None`.** Si un nombre guarda `None` y se compara con un número sin comprobarlo antes, por ejemplo `band <= 2` con `band = None`:

```
TypeError: '<=' not supported between instances of 'NoneType' and 'int'
```

Primero `band is not None`, y después la comparación.

**Falta la línea `band = None`.** Si la distancia es negativa, ninguna rama asigna un valor a `band`, y la línea que imprime `band` falla:

```
NameError: name 'band' is not defined
```

«El nombre `band` no está definido». Por eso la respuesta «todavía no hay» se escribe antes de la bifurcación.

**`<=` en lugar de `<` en el límite superior**: un error silencioso. Si en el segundo intervalo escribimos `band2_from_m <= distance_m <= band2_to_m`, un edificio justo a 25 metros recibirá `band 2`, aunque según la regla está en el tercero. No habrá mensaje: la bifurcación se ha parado en el primer «sí», y el segundo «sí», el del tercer intervalo, Python ni siquiera lo ha visto. Un error así solo se encuentra comprobando en los límites, como hemos hecho más arriba.

## Sus datos

Tome un edificio de su municipio junto al que pase una línea eléctrica y estime la distancia desde su fachada hasta la línea. En nuestro proyecto de QGIS todavía no hay capas, así que por ahora basta con un mapa en el navegador: abra <https://www.openstreetmap.org>, busque el edificio y la línea y calcule la distancia a ojo con la barra de escala de la esquina inferior izquierda del mapa. La medición exacta en QGIS llegará más adelante, cuando el proyecto tenga capas. Ponga la distancia en `distance_m` y ejecute el archivo. Los intervalos son los mismos para cualquier lugar: están escritos en la configuración de la herramienta, no ligados a Lena. Intente encontrar un edificio que esté cerca de la marca de 10 o de 25 metros y piense hasta qué punto está seguro de su intervalo si la distancia solo se conoce con una precisión de varios metros.

## Tres preguntas para pensar

1. ¿Por qué un edificio situado justo a 25 metros de la línea cae en el tercer intervalo y no en el segundo?

:::{dropdown} Respuesta
Según la regla del intervalo semiabierto, el límite inferior entra en el intervalo y el superior no. 25 metros es el límite superior del segundo intervalo (10–25), así que no entra en el segundo. Y es el límite inferior del tercero (25–50), así que entra en el tercero. En el código: `10.0 <= 25.0 < 25.0` da `False`, y `25.0 <= 25.0 < 50.0` da `True`. Así cada edificio cae en un único intervalo.
:::

2. A la pregunta del quinto intervalo solo llegan los edificios a 100 metros o más. ¿Para qué entonces el código lleva `elif band5_from_m <= distance_m:` y no simplemente `else: band = 5`?

:::{dropdown} Respuesta
Por si hay una errata en la configuración. Si entre los límites queda un hueco, por ejemplo porque el cuarto intervalo termina por error en 90 metros, un edificio a 95 metros no encajará en ninguna pregunta y caerá en `else`, que imprimirá «check the band boundaries». Con `else: band = 5`, ese edificio habría recibido sin avisar el quinto intervalo, «más de 100 m», y nadie habría notado el error.
:::

3. ¿En qué se diferencia `=` de `==`?

:::{dropdown} Respuesta
`=` es una orden: «guarda el valor de la derecha con el nombre de la izquierda». `==` es una pregunta: «¿son iguales los valores de la izquierda y de la derecha?», y su respuesta es `True` o `False`. En la condición de una bifurcación solo puede ir una pregunta, por eso `if distance_m = 25.0:` es un error de sintaxis.
:::

## Tres ejercicios

1. Para el informe hace falta un indicador «edificio en los dos intervalos más cercanos», es decir, en el primero o en el segundo. Escríbalo con el nombre `near_line` como una sola expresión de `band`, de forma que funcione también cuando `band` vale `None`. Compruébelo para `band = 2`, `band = 3` y `band = None`.

:::{dropdown} Respuesta
```python
band = 2
```

```python
band is not None and band <= 2
```

```
True
```

```python
band = 3
```

```python
band is not None and band <= 2
```

```
False
```

```python
band = None
```

```python
band is not None and band <= 2
```

```
False
```

En el archivo es una sola línea, `near_line = band is not None and band <= 2`. La comprobación de `None` va primero: con `band = None`, la parte izquierda da `False`, y `and` ya no calcula `band <= 2`. Sin esta comprobación saldría `TypeError: '<=' not supported between instances of 'NoneType' and 'int'`.
:::

2. Una línea con la etiqueta `voltage = 220000`. Obtenga la tensión en kilovoltios e imprima `voltage tag 220000 -> 220.0 kV`.

:::{dropdown} Respuesta
```python
voltage_tag = "220000"
```

```python
voltage_parts = voltage_tag.split(";")
```

```python
voltage_kv = int(voltage_parts[0]) / 1000
```

```python
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

```
voltage tag 220000 -> 220.0 kV
```

No hay punto y coma, así que la lista tiene un solo trozo, y `[0]` lo toma. La etiqueta es texto, por eso va entre comillas. `int` la convierte en número, y la división entre 1000 pasa los voltios a kilovoltios.
:::

3. Calcule según la norma el margen desde el conductor extremo para una línea de 132 kV. Según la tabla 1 de la norma, en una red de 132 kV la tensión más elevada es Us = 145 kV, y según la tabla 15, para 145 kV, Del = 1,20 m [8].

:::{dropdown} Respuesta
```python
d_add = 3.3
```

```python
strip_min = 5.0
```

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

3,3 + 1,2 = 4,5 metros, que es menos de cinco, y `max` devuelve el mínimo de la norma, 5,0 metros. Ni siquiera en una línea de 132 kV el margen de la norma pasa de cinco metros.
:::

## Notas y fuentes

1. LineReach, archivo de intervalos `config/distance_bands.csv`; para comprobar: <https://github.com/ElviraGD-lab/linereach/blob/main/config/distance_bands.csv>
2. LineReach, pliego de condiciones de la herramienta `docs/SPEC.md`, apartado del cálculo (regla del intervalo); para comprobar: <https://github.com/ElviraGD-lab/linereach/blob/main/docs/SPEC.md>
3. Python Software Foundation, «The Python Tutorial», 4.1 if Statements. <https://docs.python.org/3/tutorial/controlflow.html#if-statements>
4. Python Software Foundation, «The Python Tutorial», 5.7 More on Conditions (comparaciones encadenadas, `and`, `or`, `not`, evaluación en cortocircuito). <https://docs.python.org/3/tutorial/datastructures.html#more-on-conditions>
5. Python Software Foundation, «The Python Language Reference», 6.10 Comparisons y 6.11 Boolean operations. <https://docs.python.org/3/reference/expressions.html#comparisons> ; <https://docs.python.org/3/reference/expressions.html#boolean-operations>
6. Python Software Foundation, «Built-in Constants» (`None`) y «Built-in Types», Boolean Type — `bool` («bool is a subclass of int»). <https://docs.python.org/3/library/constants.html> ; <https://docs.python.org/3/library/stdtypes.html#boolean-type-bool>
7. PEP 8 — Style Guide for Python Code: Indentation; Programming Recommendations (comparación con `None` mediante `is`). <https://peps.python.org/pep-0008/#indentation> ; <https://peps.python.org/pep-0008/#programming-recommendations>
8. Real Decreto 223/2008, ITC-LAT 07: apdo. 1.2, tabla 1; apdo. 5.2, tabla 15 (para el ejercicio 3). <https://www.boe.es/eli/es/rd/2008/02/15/223/con> ; cotejado con el texto de la norma en la «Guía Técnica de Aplicación ITC-LAT 07», ed. 2, 2019, págs. 2–3 y 49.
9. Encyclopaedia Britannica, «George Boole». <https://www.britannica.com/biography/George-Boole> ; Stanford Encyclopedia of Philosophy, «George Boole». <https://plato.stanford.edu/entries/boole/>
