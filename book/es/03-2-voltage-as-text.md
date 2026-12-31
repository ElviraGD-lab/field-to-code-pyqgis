---
title: "En OpenStreetMap la tensión está escrita como texto"
---

## Dónde lo dejamos

En la carpeta `scripts` de la carpeta de trabajo `linereach_lena` está el archivo `linereach_core.py`, el comienzo del núcleo de LineReach, la parte de la herramienta donde viven las reglas que no necesitan mapa. El archivo está dividido en tres pasos: «Tomamos los datos», «Calculamos», «Comprobamos el resultado». Ahora calcula, según la norma ITC-LAT 07, el margen desde el conductor extremo para las líneas de 20, 220 y 400 kV e imprime los tres márgenes, `5.0`, `5.0` y `6.1`, y después la diferencia entre las líneas de 400 y 220 kV: primero tal como la guarda Python y luego redondeada a `1.1`. La afirmación del supuesto A1 está comprobada: según la norma, la línea más potente se diferencia de la de 220 kV en solo 1,1 metros.

Todo lo que sabe el archivo lo hemos escrito en él a mano: las cifras de la tabla de la norma. Pero a la herramienta las líneas le llegarán de datos abiertos, y la primera fuente es el mapa de OpenStreetMap. Allí, en cada línea, la tensión está anotada en la etiqueta `voltage`, y no como número, sino como texto.

## Qué queremos saber

La herramienta necesita la tensión para decir junto a qué línea están los edificios: una línea de 400 kV sobre apoyos de gran porte o una línea de distribución de 12 kV que cruza el pueblo. Son redes distintas y empresas distintas. Por tanto, de la etiqueta de OSM hay que obtener un número en kilovoltios.

La dificultad está en que la etiqueta puede llevar más de una tensión. En una línea de Lena figura `30000;12000`: de los mismos apoyos cuelgan dos circuitos de tensión distinta. Hoy aprendemos a convertir una anotación así en el número 30,0 kV y, por el camino, entendemos cómo trabaja Python con el texto.

Los pasos son los mismos que en todo el libro:

1. **Tomamos los datos**: la etiqueta `voltage` de una línea real de OpenStreetMap.
2. **Calculamos**: convertimos el texto de la etiqueta en una tensión en kilovoltios.
3. **Comprobamos el resultado**: cotejamos la respuesta con la propia etiqueta y con la regla de escritura de las etiquetas de OpenStreetMap.

El código nuevo también pertenece al núcleo: entra texto, sale un número, no hace falta mapa. Al terminar la lección, `linereach_core.py` imprimirá dos líneas más: la lista de trozos de la etiqueta `['30000', '12000']` y el resultado `voltage tag 30000;12000 -> 30.0 kV`.

## Datos de partida

| Qué | Fuente | Versión | Sistema de referencia de coordenadas | Dónde consultarlo |
|---|---|---|---|---|
| Etiqueta `voltage` de cuatro líneas de Lena | OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0) | a 04.12.2026 | no se aplica | páginas de las líneas en openstreetmap.org; direcciones más abajo |
| Regla de escritura de la etiqueta `voltage` | OpenStreetMap Wiki, Key:voltage | a 04.12.2026 | no se aplica | <https://wiki.openstreetmap.org/wiki/Key:voltage> |

Cada línea de OpenStreetMap es una **way** (en inglés, «vía»): una polilínea con un número y un conjunto de etiquetas, es decir, de pares «clave = valor». Cada línea tiene su propia página. Su dirección se forma con la dirección del sitio, la palabra way y el número de la línea, separados por barras. Por ejemplo, la línea 1071447457 se abre con el enlace <https://www.openstreetmap.org/way/1071447457> . A la izquierda de la página aparece la tabla **Tags**. Sirve cualquier navegador; en macOS, Windows y Linux la página es la misma. Hemos abierto cuatro líneas de Lena:

| Número de la línea (way) | Etiqueta `voltage` | Qué es |
|---|---|---|
| 192643724 | `"400000"` | línea de 400 kV de Red Eléctrica de España |
| 190088587 | `"132000"` | línea de 132 kV |
| 1071447457 | `"30000;12000"` | dos circuitos en los mismos apoyos, de 30 y 12 kV |
| 189699061 | sin etiqueta | la tensión no está anotada |

Las comillas de la tabla las hemos puesto nosotros: así las escribe Python para indicar que el valor es texto. En la página de OpenStreetMap el valor de la etiqueta aparece sin comillas, pero también allí es texto, no un número. Los valores se tomaron el 04.12.2026 [1]. El mapa se edita a diario, así que dentro de un mes estas líneas pueden tener otra cosa.

La regla de escritura de la etiqueta la da la wiki de OpenStreetMap [2]. La tensión se escribe en voltios, sin unidades y sin separador de miles: una línea de 15 kV se escribe `"15000"`. Si hay varias tensiones, se separan con punto y coma, **la mayor primero**: `"275000;132000"`.

## La idea de la lección: del texto al número

La idea principal de la lección es sencilla. **El texto también es un valor**, igual que un número: se puede guardar con un nombre, pasar a una función, recibir como respuesta. Pero es un valor de otro tipo, y Python no sabe calcular con él como con un número. Por eso todo el trabajo de la lección es una cadena de transformaciones. Cada eslabón de la cadena es una función o un signo que recibe un valor y devuelve uno nuevo:

```
"30000;12000"  --split(";")-->  ["30000", "12000"]  --[0]-->  "30000"  --int()-->  30000  --/ 1000-->  30.0
    text                          list of texts                 text              whole number        kV
```

En el esquema hay cinco valores y cuatro pasos de uno a otro. Vemos por turno cada concepto nuevo: el texto, la conversión de texto en número, el método `split`, la lista y sus índices. Al final montamos la cadena en una sola línea de código y seguimos cómo la ejecuta Python. La regla que ya conocemos sigue valiendo: Python reduce cada línea a un solo valor y, si a la izquierda hay un nombre, lo guarda con él.

## Pieza 1. El texto también es un valor

Abrimos **Plugins → Python Console** y guardamos la etiqueta de la línea con un nombre:

```python
voltage_tag = "30000;12000"
```

Las comillas le dicen a Python: «esto es texto; tómalo tal cual, carácter a carácter». Sin comillas, Python intentaría entender lo escrito como código. Preguntamos qué hay guardado con el nombre y de qué tipo es:

```python
voltage_tag
```

```
'30000;12000'
```

```python
type(voltage_tag)
```

```
<class 'str'>
```

La consola ha mostrado el valor entre comillas: así distingue el texto de un número. El tipo se llama `str`, de string, «cadena de caracteres» [3]. Lo comparamos con un número:

```python
type(30000)
```

```
<class 'int'>
```

A la vista, `"30000"` y `30000` son lo mismo, pero para Python son valores de tipo distinto y se comportan de forma distinta. Donde mejor se ve es con el signo `+`:

```python
30000 + 12000
```

```
42000
```

```python
"30000" + "12000"
```

```
'3000012000'
```

Con números, el más suma. Con textos, los **concatena**: pega el segundo al final del primero. No es un error, sino otra operación para otro tipo. Y si mezclamos texto y número, Python se niega:

```python
"30000" + 1
```

```
TypeError: can only concatenate str (not "int") to str
```

«A un texto solo se le puede pegar texto, no un número entero». Python no adivina qué queríamos, si sumar o concatenar. Por tanto, antes de calcular hay que convertir el texto en número de forma explícita.

## Pieza 2. Del texto al número: `int`

Para eso está la función integrada `int`. Su nombre coincide con el del tipo de los números enteros, y no por casualidad: la función recibe un valor y lo devuelve convertido en número entero [5].

```python
int("30000")
```

```
30000
```

```python
type(int("30000"))
```

```
<class 'int'>
```

Según nuestra regla, Python ha sustituido la llamada `int("30000")` por su respuesta, el número `30000`, y `type` ha dicho el tipo de esa respuesta. Ahora ya se puede calcular con él:

```python
int("30000") + 1
```

```
30001
```

`int` solo sabe convertir un texto que en su totalidad parezca un número entero: cifras, con espacios admitidos en los extremos. Probamos a darle toda la etiqueta:

```python
int("30000;12000")
```

```
ValueError: invalid literal for int() with base 10: '30000;12000'
```

«Escritura no válida para `int()` en sistema decimal». El punto y coma no es una cifra, y la función no sabe qué hacer con él. Por tanto, primero hay que **cortar** la etiqueta en trozos, cada uno con un solo número.

## Pieza 3. El método: una función que pertenece al valor

Cortar un texto por un separador lo sabe hacer `split` («dividir»). Se escribe de otra manera que las funciones que hemos usado hasta ahora:

```python
voltage_tag.split(";")
```

```
['30000', '12000']
```

Primero va el nombre del valor, luego un punto, luego el nombre de la acción y los paréntesis. Una acción así se llama **método**. Un método es una función como las demás (recibe argumentos, devuelve un solo valor), solo que pertenece a un tipo de valores concreto. En QGIS esto ya nos resulta familiar: al hacer clic con el botón derecho sobre una capa aparecen acciones que solo tienen las capas: **Export**, **Properties…**, **Open Attribute Table**. El texto también tiene su propio juego de acciones, y `split` es una de ellas. El punto se lee como «de este valor, ejecuta esta acción».

Entre paréntesis va el argumento `";"`: el texto del separador por el que cortar. La ayuda confirma qué hace el método:

```python
help(str.split)
```

```
Help on method_descriptor:

split(self, /, sep=None, maxsplit=-1) unbound builtins.str method
    Return a list of the substrings in the string, using sep as the separator string.

      sep
        The separator used to split the string.
    ...
```

La primera línea de la descripción: «devuelve una lista con los trozos del texto, cortado por el separador sep». `sep` (separator) es nuestro `";"`. `str.split` significa «el método split del tipo str».

Hay algo importante que es fácil pasar por alto: **el método no cambia el texto original**, sino que devuelve un valor nuevo. Lo comprobamos:

```python
voltage_parts = voltage_tag.split(";")
```

```python
voltage_tag
```

```
'30000;12000'
```

La etiqueta sigue igual. El resultado de `split` no se guarda solo en ningún sitio: si no lo guardamos con un nombre, se pierde. Por eso lo hemos guardado con un nombre nuevo, `voltage_parts`. Así hemos conservado también la etiqueta original: en un informe siempre se puede mostrar qué había en los datos y qué ha salido después de descomponerlo.

## Pieza 4. La lista y el índice dentro de ella

La respuesta de `split` tiene un aspecto nuevo:

```python
voltage_parts
```

```
['30000', '12000']
```

```python
type(voltage_parts)
```

```
<class 'list'>
```

Es una **lista** (`list`): varios valores en orden, entre corchetes y separados por comas [4]. Cada trozo sigue siendo texto: lo indican las comillas alrededor de `'30000'`. Al cortar el texto hemos obtenido varios textos, no números.

Para tomar un trozo de la lista, después del nombre de la lista se pone un índice entre corchetes:

```python
voltage_parts[0]
```

```
'30000'
```

```python
voltage_parts[1]
```

```
'12000'
```

El primer trozo tiene el índice 0, y el segundo, el 1. Es fácil de recordar si se entiende que el índice no significa «el que hace tal número», sino «a cuántos pasos del principio». El primer elemento está justo al principio: hasta él hay cero pasos. Hasta el segundo, un paso. En topografía pasa lo mismo: el PK 0 es el origen de la traza, no el primer PK después del origen. Si pedimos un índice que no existe, Python lo dice sin rodeos:

```python
voltage_parts[2]
```

```
IndexError: list index out of range
```

«Índice fuera del rango de la lista»: tiene dos elementos, con los índices 0 y 1.

Necesitamos el primer trozo, `voltage_parts[0]`. Según la regla de OpenStreetMap, primero se escribe la mayor de las tensiones [2]. Esa es la que tomamos como tensión de la línea: en la tabla de la norma, Del crece con la tensión [7], así que el circuito de mayor tensión exige también más distancia en el aire.

## Montamos la cadena

Ya tenemos todos los eslabones. Escribimos la cadena en una sola línea y seguimos cómo la ejecuta Python:

```python
voltage_kv = int(voltage_parts[0]) / 1000
```

```python
voltage_kv
```

```
30.0
```

| Movimiento | Qué ve Python | Qué ha hecho |
|---|---|---|
| 1 | `int(voltage_parts[0]) / 1000` | ha sustituido el nombre por la lista: `['30000', '12000']` |
| 2 | `int(['30000', '12000'][0]) / 1000` | ha tomado el elemento con índice 0: el texto `'30000'` |
| 3 | `int('30000') / 1000` | ha ejecutado la función `int`: el número `30000` |
| 4 | `30000 / 1000` | ha dividido; la división siempre da un decimal: `30.0` |
| 5 | `30.0` | lo ha guardado con el nombre `voltage_kv` |

El orden de los movimientos lo marcan los paréntesis: primero se ejecuta lo de dentro y después lo de fuera. Igual que en la fórmula de la norma, donde la suma dentro de `max` se calculaba antes que la propia función.

¿Por qué el resultado es decimal, `30.0`, y no el entero `30`? La tensión no siempre es múltiplo de mil voltios: según la regla de escritura de la etiqueta, una línea de 13,2 kV se escribe `"13200"`. La división `/` en Python siempre da un número decimal, así que la parte decimal no se pierde:

```python
int("13200") / 1000
```

```
13.2
```

## Pieza 5. Mostrar un número junto con texto: la f-string

Queda mostrar el resultado de forma que se pueda leer: con unidades y con la etiqueta original. Pegar texto y número con el signo `+` no se puede, ya lo hemos visto:

```python
"voltage: " + voltage_kv
```

```
TypeError: can only concatenate str (not "float") to str
```

Se podría convertir primero el número en texto con la función `str` (su nombre también coincide con el del tipo) y después concatenar. Pero cuando en una línea hay varios valores, esa escritura se vuelve ilegible enseguida. Para esto Python tiene la **f-string** [6]: delante de las comillas se pone la letra `f`, y dentro del texto, entre llaves, los nombres cuyos valores hay que insertar:

```python
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

```
voltage tag 30000;12000 -> 30.0 kV
```

La letra `f` significa formatted, «con formato». Python recorre el texto y sustituye cada hueco `{…}` por el valor de lo que hay entre las llaves, convertido en texto. Todo lo demás queda tal como está escrito. Según nuestra regla principal, una f-string también se reduce a un solo valor, un texto. `print` recibe ese texto y lo imprime.

## Al archivo

Añadimos lo nuevo a `linereach_core.py`, cada línea en su paso.

**Tomamos los datos.** La etiqueta de la línea es texto entre comillas. Al lado, un comentario: de dónde sale y qué línea es. En la cabecera del archivo añadimos en qué unidades va la tensión en OSM y de quién son los datos: la licencia de OpenStreetMap exige la atribución.

Sustituimos la segunda línea de la cabecera y añadimos la quinta:

```python
# All distances are in metres; voltages in OpenStreetMap are in volts.
```

```python
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
```

```python
voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line
```

**Calculamos.** Dos líneas de la cadena: cortar y, después, tomar el primer trozo, convertirlo en número y pasarlo a kilovoltios.

```python
voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV
```

**Comprobamos el resultado.** Imprimimos la lista de trozos (para ver el paso intermedio) y el resultado con la etiqueta original.

```python
print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

El archivo completo:

```python
# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))

print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

Guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux; en estos sistemas, según la documentación, no lo hemos comprobado) y ejecutamos con el botón **Run Script**:

```
5.0
5.0
6.1
1.0999999999999996
1.1
['30000', '12000']
voltage tag 30000;12000 -> 30.0 kV
```

Las cinco primeras líneas son el cálculo del margen de antes; las dos últimas, el nuevo.

## Comprobamos el resultado por una segunda vía

Abrimos la página de la línea, <https://www.openstreetmap.org/way/1071447457> , y miramos la tabla **Tags**. Allí figura `voltage = 30000;12000`, y al lado otras dos etiquetas: `circuits = 2` (dos circuitos) y `cables = 6` (seis conductores). 30 000 voltios son 30 kilovoltios, y el código ha dado 30,0. Según la regla de OpenStreetMap, primero va la tensión mayor [2], y aquí la regla se cumple: 30 000 es mayor que 12 000.

Pero estamos confiando en esa regla. Si el mapeador anotó las tensiones en otro orden, el código tomará la menor. Mientras descomponemos una sola línea y vemos su etiqueta con nuestros propios ojos, el orden lo hemos comprobado nosotros. Conviene tener presente este supuesto: está anotado en el comentario de la línea de código (`first = highest`).

Y otra limitación, dicha con honestidad. La línea 189699061 no tiene ninguna etiqueta `voltage`. Ahí no hay nada que descomponer: la tensión de una línea así no se puede saber por OpenStreetMap. El cálculo de distancias no se resiente por ello: nuestros intervalos de distancia no dependen de la tensión. Precisamente por eso la decisión de repartir los edificios en intervalos, y no según la franja de la norma, resulta útil también aquí.

## Dato curioso

La etiqueta `30000;12000` parece rara hasta que se miran las etiquetas vecinas de la misma línea: `circuits = 2`, `cables = 6`. Son dos circuitos trifásicos independientes en los mismos apoyos, con tres conductores cada uno, que funcionan a tensiones distintas, 30 y 12 kV. Para nuestra herramienta significa que un edificio bajo una línea así está junto a dos circuitos a la vez. De cuál de ellos se alimenta, y si se alimenta de alguno, el mapa no lo dice: la herramienta solo habla de lo que está cerca.

## Secretos del programador

**Comprobar la cadena eslabón a eslabón.** Si una línea larga como `int(voltage_parts[0]) / 1000` da un error o una respuesta extraña, tecleamos sus partes por separado en la consola, de dentro afuera: `voltage_parts`, luego `voltage_parts[0]`, luego `int(voltage_parts[0])`. El error estará en el eslabón donde la respuesta deja de ser la esperada por primera vez.

**`help` también sirve para los métodos.** La ayuda de un método se pide a través del nombre del tipo: `help(str.split)`. La lista de todos los métodos del texto la muestra `help(str)`; es larga, pero en ella se encuentra fácilmente lo que se busca por el nombre.

**No sobrescribir los datos de origen.** Hemos guardado el resultado de `split` con un nombre nuevo y hemos dejado la etiqueta como estaba. Así, en cualquier momento se ve tanto lo que llegó en los datos como lo que ha salido de ello. Para el informe de comprobación, esto es importante.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| string, `str` (cadena, texto) | valor de texto entre comillas; Python lo guarda carácter a carácter y no calcula con él como con un número |
| concatenation (concatenación) | `+` con textos: el segundo texto se pega al final del primero |
| type conversion (conversión de tipo) | las funciones `int`, `float`, `str` devuelven el mismo valor con otro tipo |
| method (método) | función que pertenece a un tipo de valor; se escribe con un punto: `value.method(arguments)` |
| `split` | método del texto: corta el texto por un separador y devuelve una lista de trozos |
| separator (separador) | texto por el que corta `split`; en la etiqueta de OSM, `;` |
| list, `list` (lista) | varios valores en orden, entre corchetes |
| index (índice) | número entre corchetes después de la lista; se cuenta desde 0: «a cuántos pasos del principio» |
| f-string (f-string) | texto con `f` delante de las comillas; en el lugar de `{name}` se pone el valor |
| way (vía de OSM) | polilínea de OpenStreetMap con número y etiquetas |
| tag (etiqueta) | par «clave = valor» de un elemento de OSM: `voltage = 30000;12000` |

## Si algo falla

Todos los mensajes de abajo son reales, de Python 3.12 dentro de QGIS 4.4. Se leen por la última línea.

**Le hemos dado a `int` el texto entero, con su separador:**

```
ValueError: invalid literal for int() with base 10: '30000;12000'
```

Entre comillas, al final del mensaje, está justo el texto que no se ha podido convertir. Primero `split`, y después `int` para un solo trozo.

**Texto vacío.** Si en los datos la tensión existe, pero está vacía:

```
ValueError: invalid literal for int() with base 10: ''
```

Dos comillas sin nada entre ellas son un texto vacío. No hay nada que convertir en número.

**Texto y número con `+`:**

```
TypeError: can only concatenate str (not "float") to str
```

Para mostrar un número dentro de un texto, la f-string.

**Un índice que no existe en la lista:**

```
IndexError: list index out of range
```

Los índices se cuentan desde 0: en una lista de dos trozos solo existen `[0]` y `[1]`.

**Comilla de cierre olvidada.** `voltage_tag = "30000;12000` sin comilla al final:

```
SyntaxError: unterminated string literal (detected at line 1)
```

«Texto sin cerrar». Python ha leído la línea hasta el final y no ha encontrado dónde acaba el texto. Lo mismo con una f-string:

```
SyntaxError: unterminated f-string literal (detected at line 1)
```

**Comillas olvidadas alrededor de la etiqueta**: un error silencioso y, por eso, peligroso. La línea `voltage_tag = 30000;12000` no da ningún mensaje, porque en Python el punto y coma separa dos órdenes en una misma línea. En un archivo, Python ejecuta `voltage_tag = 30000`, después simplemente calcula `12000` y lo descarta. Con el nombre queda guardado el número 30 000, y la segunda tensión se pierde sin avisar. Si la etiqueta la tomamos de los datos y no la escribimos a mano, no hay peligro, pero al teclearla a mano las comillas son obligatorias.

**Separador equivocado.** `voltage_tag.split(",")` tampoco da error:

```
['30000;12000']
```

En la etiqueta no hay ninguna coma, así que no hay nada que cortar, y la lista tiene un solo trozo: la etiqueta entera. El error saldrá más tarde, en `int`. Si después de `split` la lista tiene un elemento y esperábamos dos, revisamos el separador.

## Sus datos

Busque en <https://www.openstreetmap.org> una línea de su municipio: acerque el mapa a una línea eléctrica, active la capa de datos (el icono de capas a la derecha, **Map Data**) y haga clic en la línea. El número de la way aparece en el título, a la izquierda, y la etiqueta `voltage`, en la tabla **Tags**. Escriba esa etiqueta en `voltage_tag` de su archivo y ejecútelo. Con una sola tensión, la lista tendrá un único trozo, y `[0]` lo tomará. Con dos, la primera será la mayor, si el mapeador respetó la regla. Si la línea no tiene etiqueta `voltage`, no hay nada que descomponer: esas líneas se quedarán sin tensión en la herramienta.

## Tres preguntas para pensar

1. ¿Por qué `int("30000")` funciona e `int("30000;12000")` da un error, si en los dos casos le pasamos texto?

:::{dropdown} Respuesta
`int` solo convierte en número entero un texto que en su totalidad parezca un número entero. En `"30000"` solo hay cifras. En `"30000;12000"` hay un punto y coma, que no es una cifra, e `int` no sabe qué hacer con él: si son dos números o uno con un error. Por eso primero cortamos el texto en trozos con `split` y a `int` le damos un solo trozo.
:::

2. Después de `voltage_tag.split(";")`, con el nombre `voltage_tag` sigue estando `'30000;12000'`. ¿Por qué, y qué significa esto para nuestro código?

:::{dropdown} Respuesta
Un método no cambia el valor desde el que se le ha llamado, sino que devuelve un valor nuevo. Si ese resultado nuevo no se guarda en ningún sitio, se pierde. Por eso lo guardamos con un nombre nuevo, `voltage_parts`, y la etiqueta original queda intacta, de modo que en el informe siempre se ve qué había en los datos.
:::

3. ¿Por qué el primer trozo de la lista tiene el índice 0 y no el 1?

:::{dropdown} Respuesta
El índice de una lista no significa «el que hace tal número», sino «a cuántos pasos del principio». El primer elemento está justo al principio, hasta él hay cero pasos; el segundo está a un paso. Como el PK 0, que es el origen de la traza.
:::

## Tres ejercicios

1. La línea 190088587 de Lena tiene la etiqueta `voltage = 132000`. Obtenga su tensión en kilovoltios con el mismo código e imprima la línea `voltage tag 132000 -> 132.0 kV`.

:::{dropdown} Respuesta
Solo cambian los datos; el cálculo sigue igual. En la consola, línea a línea:

```python
voltage_tag = "132000"  # OSM way 190088587, Lena
```

```python
voltage_parts = voltage_tag.split(";")
```

```python
voltage_kv = int(voltage_parts[0]) / 1000
```

```python
print(voltage_parts)
```

```
['132000']
```

```python
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")
```

```
voltage tag 132000 -> 132.0 kV
```

En la etiqueta no hay punto y coma, así que `split` devuelve una lista de un solo trozo: el texto entero. `[0]` lo toma. La misma cadena funciona con una tensión y con dos, y esa es su principal virtud.
:::

2. Para la línea de 30 kV de esta lección, calcule el margen desde el conductor extremo según la norma. Según la tabla 1 de la norma, en una red de 30 kV la tensión más elevada es Us = 36 kV, y según la tabla 15, para 36 kV, Del = 0,35 m [7].

:::{dropdown} Respuesta
En la consola, línea a línea:

```python
d_add = 3.3
```

```python
strip_min = 5.0
```

```python
d_el_30kv = 0.35  # 30 kV line: Us = 36 kV
```

```python
strip_30kv = max(d_add + d_el_30kv, strip_min)
```

```python
print(strip_30kv)
```

```
5.0
```

3,3 + 0,35 = 3,65, que es menos de cinco, y `max` devuelve el argumento mayor, `5.0`. El mínimo está escrito con punto para que la respuesta sea decimal, como todas las distancias.
:::

3. Sin ejecutar el código, diga qué tipo devuelve cada una de estas tres líneas y después compruébelo en la consola: `type("400000")`, `type(400000)`, `type(400000 / 1000)`.

:::{dropdown} Respuesta
```python
type("400000")
```

```
<class 'str'>
```

```python
type(400000)
```

```
<class 'int'>
```

```python
type(400000 / 1000)
```

```
<class 'float'>
```

Entre comillas, texto: `str`. Cifras sin punto, número entero: `int`. La división `/` en Python siempre da un número decimal, `float`, aunque la división sea exacta.
:::

## Notas y fuentes

1. OpenStreetMap, páginas de las líneas de Lena: <https://www.openstreetmap.org/way/192643724> , <https://www.openstreetmap.org/way/190088587> , <https://www.openstreetmap.org/way/1071447457> , <https://www.openstreetmap.org/way/189699061> (etiquetas comprobadas el 04.12.2026). Datos © OpenStreetMap contributors, licencia ODbL 1.0: <https://www.openstreetmap.org/copyright>
2. OpenStreetMap Wiki, Key:voltage. <https://wiki.openstreetmap.org/wiki/Key:voltage> (consultado el 04.12.2026).
3. Python Software Foundation, «The Python Tutorial», 3.1.2 Text. <https://docs.python.org/3/tutorial/introduction.html#text>
4. Python Software Foundation, «The Python Tutorial», 3.1.3 Lists. <https://docs.python.org/3/tutorial/introduction.html#lists>
5. Python Software Foundation, «Built-in Functions» (`int`, `str`) y «Built-in Types», `str.split`. <https://docs.python.org/3/library/functions.html> ; <https://docs.python.org/3/library/stdtypes.html#str.split>
6. Python Software Foundation, «The Python Tutorial», 7.1.1 Formatted String Literals. <https://docs.python.org/3/tutorial/inputoutput.html#formatted-string-literals>
7. Real Decreto 223/2008, ITC-LAT 07: apdo. 1.2, tabla 1; apdo. 5.2, tabla 15 (Del crece con la tensión; cifras para el ejercicio 2). <https://www.boe.es/eli/es/rd/2008/02/15/223/con> ; cotejado con el texto de la norma en la «Guía Técnica de Aplicación ITC-LAT 07», ed. 2, 2019, págs. 2–3 y 49.
