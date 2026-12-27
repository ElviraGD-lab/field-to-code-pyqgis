---
title: "El registro de datos y las licencias"
---

## Dónde lo dejamos

En la carpeta de la herramienta `linereach` ya hay cuatro documentos. El pliego de condiciones `docs/SPEC.md` describe qué hace la herramienta. El plan de versiones `docs/ROADMAP.md` dice en qué orden irá creciendo. Los supuestos `docs/ASSUMPTIONS.md` enumeran dónde el cálculo es más simple que la realidad. Y las reglas de comprobación `CHECKS.md`, escritas de antemano y con fecha, dicen qué consideraremos un fallo.

En el pliego de condiciones, en el apartado de entradas, se nombran las fuentes: OpenStreetMap, BTN, el catastro. Pero ahí no se dice nada de quién es el dueño de esos datos, en qué condiciones se pueden tomar y qué tenemos que dar a cambio. Y eso hay que saberlo antes de la primera descarga, no después de la primera publicación.

## Qué queremos saber

Hoy aparecerá en la carpeta de la herramienta el quinto documento, el registro de datos `docs/DATA.md`. Para cada fuente se anota en él qué tomamos y de dónde. También se anotan la licencia, la atribución exacta y las condiciones que se derivan de la licencia para nosotros. La última parte del registro se quedará vacía de momento: la rellenaremos el día en que descarguemos cada fuente.

Al terminar la lección, en `linereach/docs` estará el archivo `DATA.md`, y conoceremos los tres tipos de condiciones que vamos a encontrar en los datos abiertos de España.

## Primero corregimos una idea

Las palabras «datos abiertos» se entienden fácilmente como «coge y haz lo que quieras». No es así.

**En pocas palabras:** los datos abiertos se pueden tomar gratis y sin pedir permiso, pero con condiciones.

Un ejemplo. Preparamos para el 112 una figura: las líneas eléctricas de Lena sobre la ortofoto, con las partes del municipio coloreadas según el número de viviendas junto a las líneas. Las cuatro capas de la figura son abiertas. Y aun así cada capa tiene un dueño, y cada dueño ha puesto su condición. Uno pide que la figura lleve exactamente una frase concreta. Otro pide la atribución y una cosa más: si distribuimos la base de datos construida a partir de sus datos, solo en las mismas condiciones. Un tercero permite mostrar los resultados, pero prohíbe distribuir sus archivos originales.

Se puede incumplir una condición así sin ninguna mala intención: simplemente por no conocerla. Por eso las condiciones se anotan de antemano, en un solo sitio, y se cotejan con esa anotación antes de cada publicación.

## La idea de la lección: el certificado del material

En una obra, cada partida de material llega con su certificado. En él se indica qué material es, quién lo ha fabricado, cuándo, de qué clase y con qué limitaciones se puede usar. Sin certificado, el hormigón no se pone en obra, aunque tenga un aspecto excelente. Un año después, cuando aparece una grieta en un muro, el certificado permite reconstruir de dónde llegó el material.

El registro de datos es precisamente ese certificado para cada capa que lee la herramienta. Gracias a él, un año después se puede responder a dos preguntas: de dónde ha salido una cifra del resultado y si teníamos derecho a mostrarla así.

| | Sin registro | Con registro |
|---|---|---|
| Preparamos una figura para un informe | intentamos recordar de dónde son las capas y escribimos la atribución con nuestras palabras | copiamos las atribuciones exactas del registro |
| La empresa pide el archivo con cada edificio | no está claro si se puede entregar | se ven las condiciones de cada fuente de ese archivo |
| Un año después recalculamos | no se sabe con datos de qué fecha salió la respuesta anterior | en el registro están anotados el archivo, la fecha de los datos y la fecha de descarga |
| Otra persona quiere repetir el cálculo | nos pide los archivos | los descarga ella misma con las anotaciones del registro |

## Qué es una licencia de datos

**En pocas palabras:** una licencia responde a dos preguntas: qué podemos hacer con los datos y qué estamos obligados a hacer a cambio.

La licencia la escribe el dueño de los datos, y la aceptamos en el momento en que descargamos los datos o usamos el servicio. Nadie firma un contrato, pero las condiciones no son por ello más débiles. Por ejemplo, en el catastro se dice claramente: la licencia se obtiene de forma automática, y el uso del servicio supone la aceptación de las condiciones [7].

De la licencia necesitamos tres cosas, y las pasaremos al registro:

1. **Si se pueden usar los datos en un trabajo, también comercial.** En todas nuestras fuentes, sí.
2. **La atribución.** Con qué frase y dónde nombrar al dueño.
3. **Las condiciones especiales.** Todo lo demás que nos limita: qué no se puede distribuir, cómo no se puede llamar al resultado, en qué condiciones se distribuye una base de datos derivada.

En los datos abiertos de España vamos a encontrar tres tipos de condiciones. Los vemos uno a uno, de lo sencillo a lo complejo.

## Primer tipo: solo atribución (CC BY 4.0)

**En pocas palabras:** podemos hacer cualquier cosa, pero con una atribución que siga exactamente la fórmula del dueño.

CC BY 4.0 es la licencia Creative Commons «de reconocimiento». Así distribuyen sus datos el IGN y el CNIG (el Centro Nacional de Información Geográfica, que difunde los datos del IGN): la base BTN, la ortofoto del PNOA, los límites. La base jurídica es la Orden FOM/2807/2015. Su artículo 4 dice que los productos geográficos digitales del IGN se pueden usar de forma libre y gratuita, siempre que se mencionen el origen y la propiedad de los datos como exige la licencia [4][5].

La atribución del IGN no se escribe con palabras propias. La licencia da una fórmula: el identificador del producto, la fecha, `CC-BY 4.0` y el productor. Un ejemplo de la propia licencia:

```
BTN25 2014-2015 CC-BY 4.0 ign.es
```

La atribución tiene que verse junto a los datos: bajo un mapa, una figura o en la ventana de visualización [4]. Para la BTN que vamos a tomar, la fórmula es esta. La fecha la sabremos cuando descarguemos el archivo:

```
BTN <date> CC-BY 4.0 ign.es
```

Y si hemos hecho algo a partir de los datos, en lugar de mostrarlos tal cual, delante se añade «Obra derivada de» [4]. Es nuestro caso: los intervalos de distancia a las líneas de la BTN ya son una obra derivada.

```
Obra derivada de BTN <date> CC-BY 4.0 ign.es
```

Los servicios tienen una particularidad. La ortofoto del PNOA no la vamos a descargar, sino a ver a través de un servicio de mapas del IGN. Un servicio así envía, a petición, la imagen ya hecha del mapa de la zona pedida; el estándar con el que trabaja se llama WMS (Web Map Service). Para un servicio, la licencia indica tomar la fórmula de su propia descripción [4]. En la del servicio de la ortofoto del PNOA figura `CC BY 4.0 scne.es` [8].

La misma licencia, CC BY 4.0, la usa también IDEAS, la infraestructura de datos del Principado de Asturias. De ahí tomaremos el límite del municipio y las parroquias. Las condiciones de IDEAS piden citar como fuente de los datos a la Administración del Principado de Asturias con estas palabras: «Origen de los datos: Administración del Principado de Asturias», con un enlace a su página web oficial, y mencionar la fecha de la última actualización de los datos [6]. No hay allí una fórmula hecha con el nombre del producto, como la del IGN. Por eso las palabras de IDEAS las escribimos exactas, y la licencia, el nombre del servicio y el año los añadimos nosotros:

```
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, <year>)
```

Una capa de este servicio, la de los límites municipales, nombra en su descripción a otro titular: el Instituto Geográfico Nacional [11]. Cuando en el mapa o en el cálculo están esos límites, añadimos a la atribución: `límites municipales: Instituto Geográfico Nacional (IGN)`. Este servicio no da una fecha de última actualización, así que en su lugar escribimos el año en que tomamos los datos.

## Segundo tipo: atribución y «en las mismas condiciones» (ODbL)

**En pocas palabras:** la atribución hace falta siempre, y si distribuimos una base de datos construida con estos datos, solo bajo la misma licencia.

Es la licencia de OpenStreetMap, la Open Database License, ODbL 1.0 [1]. Su atribución es sencilla. Hay que nombrar OpenStreetMap y dejar claro que los datos están bajo la ODbL. Basta con un enlace a la página `openstreetmap.org/copyright`. También se acepta la forma habitual `© OpenStreetMap contributors` [2].

La segunda condición se llama share-alike, «compartir igual». Para entender cuándo se aplica, OpenStreetMap divide en dos tipos todo lo que hacemos con sus datos [3]:

| Qué hemos hecho | Cómo se llama | Qué se nos exige |
|---|---|---|
| Una capa con cada edificio y su distancia a una línea de OSM | base de datos derivada (Derivative Database) | si se la damos a otros, solo bajo la ODbL |
| Un mapa, una figura, una tabla de totales por parroquias | obra producida (Produced Work) | la atribución; la licencia de la propia obra la elegimos nosotros |

Y otra salvedad. Si distribuimos una obra producida, a petición de quien la recibe tenemos que ofrecerle los datos con los que está hecha [3]. Y todo lo que se queda con nosotros y no se entrega a nadie no se considera uso público. Entonces no hay que compartir nada [3].

Lo vemos con un ejemplo. Supongamos que hemos calculado para Lena las distancias de los edificios a las líneas de OSM.

- **Caso A, informe público.** Publicamos una tabla: cuántas viviendas hay en cada intervalo en cada parroquia. Es una obra producida. Debajo de la tabla ponemos `© OpenStreetMap contributors`.
- **Caso B, petición de la empresa.** La empresa pide la capa con todos los edificios y sus distancias. Es una base de datos derivada. Si se la entregamos, es bajo la ODbL, y la empresa también podrá distribuirla después solo bajo la ODbL.

Por cierto, la capa con cada edificio no se la entregamos a nadie de todos modos: así está escrito en el pliego de condiciones, en el apartado de privacidad. Aquí el registro y el pliego coinciden, y eso es bueno.

## Tercer tipo: condiciones especiales (el catastro)

**En pocas palabras:** los resultados se pueden mostrar, los archivos originales no se pueden distribuir, y el resultado no se puede hacer pasar por catastro.

Los datos INSPIRE del catastro tienen su propia licencia: «Licencia de acceso y uso de los servicios y conjuntos de datos INSPIRE de la Dirección General del Catastro», versión 1.0, julio de 2016 [7]. En ella, para nosotros son importantes tres condiciones.

1. **Se puede usar la información transformada, también comercialmente.** La licencia permite el uso público y comercial de la información que ha pasado por una transformación. Hay transformación cuando el resultado es una obra distinta [7]. Una tabla de viviendas por intervalos de distancia es una obra distinta.
2. **Los archivos originales no se pueden distribuir.** Ni en internet ni de ninguna otra forma, mientras no estén transformados [7]. Por tanto, el archivo ZIP de los edificios de Lena nunca entrará en la carpeta de la herramienta ni en el repositorio.
3. **El resultado no se puede llamar catastro.** Los productos nuevos no deben presentarse como productos del catastro. La licencia dice claramente qué significa esto: no se pueden llamar «cartografía catastral», «información catastral» ni con palabras parecidas que puedan inducir a error [7].

Esta licencia no exige atribución: en su texto no hay una condición así [7]. Pero nombraremos la fuente de todos modos: sin eso, el cálculo no se puede comprobar. Solo que la nombraremos de forma que se vea que es un resultado nuestro hecho con datos del catastro, y no el propio catastro.

Aquí surge enseguida una pregunta: ¿cómo repetirá otra persona el cálculo si los archivos del catastro no están en nuestro repositorio? La respuesta es precisamente el registro. En él está anotado dónde distribuye el catastro los edificios, de qué fecha eran los datos y cuándo los descargamos. Esa persona descarga ella misma los mismos edificios. Resulta incluso más honesto que una copia en el repositorio: los datos llegan del dueño, no de nosotros.

## Datos propios y datos recibidos

Quedan los datos que no están en acceso abierto. La tabla de parques de bomberos con su horario la prepararemos nosotros. Son datos nuestros, y su licencia la elegiremos cuando los publiquemos. También hay datos que un organismo envía a petición. Entonces las condiciones están escritas en su respuesta, y se pasan al registro palabra por palabra. Esos archivos no se meten nunca en la carpeta de la herramienta.

## Las dos mitades del registro

**En pocas palabras:** la primera mitad la escribimos ahora; la segunda, el día de la descarga.

Ahora sabemos qué fuentes hacen falta, sus licencias, sus atribuciones y sus condiciones. Eso no depende de cuándo descarguemos los datos. En cambio, qué archivo concreto hemos tomado, de qué fecha son los datos y cuándo se descargaron solo se sabrá al descargarlos.

Las dos fechas se confunden con facilidad, así que las separamos desde ya. Imaginemos que en diciembre descargamos un archivo de la BTN que el IGN preparó en junio.

- **La fecha de los datos** es junio. Dice qué estado del mundo muestra el archivo, y es la que entra en la atribución del IGN.
- **La fecha de descarga** es diciembre. Dice cuándo llegó ese archivo a nuestras manos. Si mañana el IGN publica uno nuevo, por ella se ve que el nuestro es el anterior.

Las dos fechas pasarán después al informe de ejecución, el sexto resultado del pliego de condiciones.

## Escribimos `DATA.md`

Abrimos en VS Code la carpeta de la herramienta `linereach`, seleccionamos `docs` y creamos el archivo `DATA.md`. Lo escribimos en inglés, como todos los documentos de la herramienta. Cada fuente tiene un número, D1, D2…, igual que los supuestos A1, A2. Así es fácil citar una fuente desde el código y desde un informe.

Nos hará falta una convención nueva de Markdown, el enlace. El texto del enlace se escribe entre corchetes, y la dirección, justo después, entre paréntesis, sin espacio entre unos y otros:

```markdown
[OpenStreetMap](https://www.openstreetmap.org/copyright)
```

En la vista previa quedará la palabra OpenStreetMap, y con ella se podrá ir a la página de condiciones [9].

En la tabla de fuentes aparecen dos nombres que todavía no habían salido. Geofabrik es una empresa alemana que cada día empaqueta los datos de OpenStreetMap en archivos por regiones; un archivo así se llama extracto (extract). CNIG Download Centre es el Centro de Descargas, el sitio web del CNIG desde el que se descargan los archivos del IGN.

Ahora, el propio registro:

```markdown
# Data register

Version 0.1, <date>. Every source the tool reads: what it is, where it is offered, its licence, the exact attribution and the conditions of use. The last table is filled in when each source is downloaded.

## Sources

| # | Source | What we take | Where it is offered | Licence |
|---|---|---|---|---|
| D1 | IDEAS, Principado de Asturias: Unidades Administrativas | municipality boundary; parishes as sub-areas | IDEAS map services | CC BY 4.0 |
| D2 | OpenStreetMap | overhead power lines (`power=line`, `power=minor_line`); roads (`highway=*`) | regional extract, Geofabrik | ODbL 1.0 |
| D3 | BTN, IGN | power lines, entity 0710L | CNIG Download Centre | CC BY 4.0 |
| D4 | Dirección General del Catastro, INSPIRE Buildings | buildings: current use, number of dwellings | INSPIRE download service, by territorial office of the cadastre | Cadastre INSPIRE licence 1.0, July 2016 |
| D5 | PNOA orthophoto, IGN | background for the distance check | IGN map service (WMS) | CC BY 4.0 |
| D6 | Fire stations | stations and their operating hours | our own table | ours |

## Attribution

Copied exactly; `<date>` and `<year>` are filled in from the downloaded data.

- D1: `Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, <year>)`, linked to [asturias.es](https://www.asturias.es/); the service states no date of last update, so `<year>` is the year in which the data were taken; for the municipal boundaries we add `límites municipales: Instituto Geográfico Nacional (IGN)`, the holder named in the description of that layer
- D2: `© OpenStreetMap contributors`, linked to [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright)
- D3: the data as it is: `BTN <date> CC-BY 4.0 ign.es`; our results: `Obra derivada de BTN <date> CC-BY 4.0 ign.es`
- D4: not required by the licence; we write `Derived from Dirección General del Catastro, INSPIRE Buildings, <date>`
- D5: the formula from the service description: `CC BY 4.0 scne.es`

## Conditions

- **D1, D3, D5.** Any use, commercial included. The attribution is visible next to the data: under a map, an image or a table.
- **D2.** Attribution on every map and table. A database built from these data and given to others is licensed under the ODbL. Maps and tables can carry any licence; on request, the data behind them are offered.
- **D4.** Public and commercial use only of information we have transformed. The original files are never redistributed: not in this repository, not on the web, not by any other means. Results are never called "cartografía catastral", "información catastral" or anything that could be confused with them.
- **Data received on request.** None yet. Their conditions are copied here word for word; the files never enter this folder.

## Downloads

| # | File or service | Date of the data | Downloaded | Notes |
|---|---|---|---|---|
| D1 | not yet | | | |
| D2 | not yet | | | |
| D3 | not yet | | | |
| D4 | not yet | | | |
| D5 | not yet | | | |
| D6 | not yet | | | |
```

En lugar de `<date>`, en la línea de versión escribimos la fecha de hoy, por ejemplo `2026-12-06`. Los demás `<date>` y `<year>` los dejamos tal cual. `<date>` lo sustituirá la fecha de los datos cuando la sepamos, y el `<year>` de la fuente D1, el año en que tomemos los datos: ese servicio no da fecha de actualización.

## Comprobamos el resultado

Primero, a simple vista. Abrimos la vista previa junto al texto y comprobamos tres cosas. Las dos tablas aparecen como tablas. El enlace a `openstreetmap.org/copyright` está en azul y se puede seguir. Cada fuente tiene un número.

Después, la comprobación principal, de contenido. Tomamos el pliego de condiciones, apartado 3 «Inputs», y para cada entrada buscamos su fuente en el registro:

| Entrada del pliego de condiciones | Fuente en el registro |
|---|---|
| Municipality boundary | D1 |
| Power lines | D2 y D3 |
| Residential buildings | D4 |
| Roads | D2 |
| Fire stations | D6 |
| Sub-areas | D1 |
| Road speeds, distance bands, urgency matrix | nuestros archivos de configuración, no datos |

Después tomamos `CHECKS.md`. Para la comprobación de distancias hace falta la ortofoto del PNOA, que es D5. En la comprobación del tiempo de viaje hay además un servicio de rutas independiente. No es una fuente de datos, sino un servicio, y sus condiciones las anotaremos cuando lleguemos al tiempo de viaje. Ahora simplemente lo señalamos, en lugar de esconderlo.

La última comprobación es en sentido contrario. En el registro no debe haber ninguna fuente que no use ni el pliego de condiciones ni las reglas de comprobación. Una fuente de más son condiciones de más que habrá que cumplir.

El árbol de la carpeta de la herramienta queda ahora así:

```
linereach/
├── CHECKS.md
└── docs/
    ├── ASSUMPTIONS.md
    ├── DATA.md
    ├── ROADMAP.md
    └── SPEC.md
```

Nuestro registro de datos está también en el repositorio de LineReach, y se puede cotejar con el archivo propio [10].

## Dato curioso

Los datos del IGN no siempre fueron abiertos. El régimen actual lo fijó la Orden FOM/2807/2015, de 18 de diciembre de 2015. Derogó y sustituyó la anterior, la FOM/956/2008, e hizo libres y gratuitos los productos digitales del IGN con una sola condición estricta: mencionar su origen y su propiedad [4][5]. Por eso la atribución del IGN no es una cortesía, sino todo el precio de estos datos. Y lo pagamos escribiendo la fórmula con exactitud.

## Secretos del programador

**La atribución se copia, no se cuenta con otras palabras.** La fórmula la tomamos de la página de la licencia o de la descripción del servicio y la copiamos al registro, y después, del registro al informe. «Datos del IGN» en lugar de `BTN <date> CC-BY 4.0 ign.es` ya no es la atribución que se pidió.

**El registro, antes que los datos.** Anotamos la fuente antes de descargar el primer archivo. Si las condiciones resultan inaceptables, lo sabremos antes de haber construido el cálculo sobre ellas.

**En la carpeta de la herramienta, la descripción de los datos, no los datos.** Los datos están en la carpeta de trabajo. En la carpeta de la herramienta solo está la información sobre dónde obtenerlos. Eso protege de un error de licencia, como con los archivos del catastro, y mantiene ligero el repositorio.

**Una celda vacía es mejor que una inventada.** «not yet» en la tabla de descargas es más honesto que una fecha «aproximada». Una celda vacía se ve; una fecha errónea, no.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| licence (licencia) | las condiciones del dueño de los datos: qué se puede hacer y qué estamos obligados a dar a cambio |
| attribution (atribución) | la frase exacta con la que el dueño pide que se le nombre junto a los datos |
| CC BY 4.0 | licencia Creative Commons: cualquier uso, con la condición de la atribución |
| ODbL | licencia de bases de datos de OpenStreetMap: atribución, y una base de datos derivada solo se distribuye bajo la ODbL |
| share-alike (compartir igual) | lo que se hace con los datos y se entrega a otros sigue bajo la misma licencia |
| Derivative Database (base de datos derivada) | base de datos construida, modificada o completada a partir de datos de OSM |
| Produced Work (obra producida) | un mapa, una figura o una tabla hechos a partir de los datos |
| obra derivada | en la fórmula de atribución del IGN: una obra hecha a partir de datos del IGN |
| data register (registro de datos) | documento donde, para cada fuente, se anotan su origen, licencia, atribución, condiciones y fechas |
| link (enlace en Markdown) | `[texto](dirección)`: en la vista previa se ve el texto, y con él se va a la dirección |

## Si algo falla

**La atribución con palabras propias.** «Fuente: IGN» en lugar de la fórmula. La sustituimos por la fórmula del registro, con la fecha de los datos.

**Archivos del catastro en la carpeta de la herramienta.** Un archivo comprimido de edificios copiado «para que otros puedan repetirlo» incumple la licencia. Lo llevamos a la carpeta de trabajo, y a los demás les damos la línea del registro.

**La fecha de descarga en lugar de la fecha de los datos.** En la atribución del IGN hace falta la fecha de los datos. La tomamos del propio archivo o de la página de descarga, no del calendario.

**Un enlace que no se ha convertido en enlace.** Entre `]` y `(` hay un espacio, o los paréntesis son de otro tipo. Se escriben pegados: `[text](address)`.

**La atribución de OpenStreetMap olvidada en una captura de pantalla.** Si en una figura se ve un fondo o una capa de OSM, también ahí hace falta la atribución. También es una obra producida.

## Sus datos

Recorra el registro pensando en su territorio. El límite y las partes del municipio, en otra región, llegarán de su propia infraestructura de datos. Cada uno de esos servicios tiene su página de condiciones, y su fórmula de atribución es propia. Búsquela y cópiela en D1. Si el municipio está en el País Vasco o en Navarra, los edificios no llegarán del catastro general, sino del servicio de catastro de ese territorio. Entonces escriba D4 de nuevo, según su licencia. Y una observación honesta: somos ingenieros, no juristas. Para el libro y para un informe abierto, el registro basta. Si la herramienta va a trabajar para una empresa, conviene enseñar las condiciones una vez a un jurista.

## Tres preguntas para pensar

1. ¿En qué se diferencian los «datos abiertos» de «haz lo que quieras»?

:::{dropdown} Respuesta
Los datos abiertos se pueden tomar gratis y sin pedir permiso, pero tienen un dueño y unas condiciones. Normalmente, una atribución exacta; a veces, además, «compartir igual» o la prohibición de distribuir los archivos originales. Las condiciones se aceptan en el momento de descargar o de usar el servicio, aunque no se haya firmado nada.
:::

2. ¿Por qué no se pueden meter los archivos del catastro en el repositorio, y cómo repetirá entonces otra persona el cálculo?

:::{dropdown} Respuesta
La licencia del catastro prohíbe distribuir la información original de cualquier forma sin transformarla. Otra persona repetirá el cálculo con el registro: en él está anotado dónde distribuye el catastro los edificios, de qué fecha eran los datos y cuándo los descargamos. Descargará ella misma los mismos edificios, directamente del dueño.
:::

3. ¿Para qué el registro tiene dos fechas: la de los datos y la de descarga?

:::{dropdown} Respuesta
La fecha de los datos dice qué estado del mundo muestra el archivo. Entra en la atribución del IGN. La fecha de descarga dice cuándo llegó el archivo a nuestras manos, y por ella se ve si desde entonces ha salido una versión nueva. Sin las dos fechas, dos cálculos con respuestas distintas no se pueden explicar.
:::

## Tres ejercicios

1. Preparamos una figura para un informe del 112. En ella están las líneas de OpenStreetMap y de la BTN sobre la ortofoto del PNOA del servicio del IGN, y las parroquias de Lena coloreadas según el número de viviendas en el primer intervalo. ¿Qué atribuciones tienen que ir bajo la figura? Escríbalas según el registro.

:::{dropdown} Respuesta
Todas las fuentes que se ven en la figura o que han entrado en el cálculo:

```
© OpenStreetMap contributors (openstreetmap.org/copyright)
Obra derivada de BTN <date> CC-BY 4.0 ign.es
CC BY 4.0 scne.es
Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, <year>)
Derived from Dirección General del Catastro, INSPIRE Buildings, <date>
```

El catastro no se ve en la figura, pero el número de viviendas sale de él, así que nombramos la fuente. Y la figura no la llamamos en ningún sitio «información catastral».
:::

2. Supongamos que el archivo de la BTN lo descargamos el 10 de enero de 2027 y que la página de descarga dice que es la versión del 26 de junio de 2026. Rellene para este caso la fila D3 de la tabla «Downloads» y escriba la atribución que iría bajo un mapa con nuestros resultados. Su archivo `DATA.md` no lo cambie todavía: la fila de verdad la rellenaremos el día de la descarga.

:::{dropdown} Respuesta
La fecha de los datos es el 26 de junio de 2026; la fecha de descarga, el 10 de enero de 2027:

```markdown
| D3 | BTN file from the CNIG Download Centre | release of 26 June 2026 | 2027-01-10 | |
```

En la atribución del IGN entra la fecha de los datos, no la de descarga. En el ejemplo de la licencia la fecha está escrita como año, así que también nosotros escribimos el año de los datos. Los resultados son una obra derivada, de modo que delante va «Obra derivada de»:

```
Obra derivada de BTN 2026 CC-BY 4.0 ign.es
```

El archivo se descargó ya en 2027, pero en la atribución figura 2026: la atribución habla de los datos, no del día en que los tomamos.
:::

3. En este trozo del registro hay dos errores de marcado. Encuéntrelos y corríjalos.

```markdown
##Conditions

-D4: original files are never redistributed.
```

:::{dropdown} Respuesta
Después de las almohadillas y después del guion hace falta un espacio; si no, la primera línea no se convierte en título ni la segunda en punto de una lista:

```markdown
## Conditions

- D4: original files are never redistributed.
```
:::

## Notas y fuentes

1. OpenStreetMap, «Copyright and License»: datos bajo la Open Database License (ODbL). <https://www.openstreetmap.org/copyright> (consultado el 06.12.2026).
2. OpenStreetMap Foundation, «Licence/Attribution Guidelines»: forma y lugar de la atribución. <https://osmfoundation.org/wiki/Licence/Attribution_Guidelines> (consultado el 06.12.2026).
3. OpenStreetMap Foundation, «Licence and Legal FAQ»: Derivative Database, Produced Work, uso público. <https://osmfoundation.org/wiki/Licence/Licence_and_Legal_FAQ> (consultado el 06.12.2026).
4. Instituto Geográfico Nacional, «Licencia de los productos y servicios de datos geográficos producidos por el IGN…»: CC BY 4.0, fórmula de atribución, «Obra derivada de», atribución de los servicios a partir de `<AccessConstraints>`. <https://www.ign.es/resources/licencia/Condiciones_licenciaUso_IGN.pdf> (consultado el 06.12.2026).
5. Orden FOM/2807/2015, de 18 de diciembre, por la que se aprueba la política de difusión pública de la información geográfica generada por la Dirección General del Instituto Geográfico Nacional. BOE núm. 309, 26.12.2015. <https://www.boe.es/boe/dias/2015/12/26/pdfs/BOE-A-2015-14129.pdf>
6. IDEAS, Principado de Asturias, «Licencias y términos de uso»: CC BY 4.0, las palabras «Origen de los datos: Administración del Principado de Asturias» y la fecha de la última actualización. <https://ideas.asturias.es/licencias-terminos-uso> (consultado el 14.12.2026).
7. Dirección General del Catastro, «Licencia de acceso y uso de los servicios y conjuntos de datos INSPIRE de la Dirección General del Catastro», versión 1.0, julio 2016. <https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf> (consultado el 06.12.2026).
8. IGN, servicio de mapas WMS de ortofotos PNOA (`pnoa-ma`), descripción del servicio (GetCapabilities): `<AccessConstraints>CC BY 4.0 scne.es</AccessConstraints>`. <https://www.ign.es/wms-inspire/pnoa-ma?request=GetCapabilities&service=WMS> (consultado el 06.12.2026).
9. GitHub Flavored Markdown Spec, apartado «Links». <https://github.github.com/gfm/#links>
10. LineReach, registro de datos (`docs/DATA.md`), para cotejar. <https://github.com/ElviraGD-lab/linereach>
11. IDEAS, servicio «Unidades Administrativas», descripción de la capa «Concejos»: titular, Instituto Geográfico Nacional (IGN). <https://sig.asturias.es/servicios/rest/services/UnidadesAdministrativas/MapServer/2> (consultado el 14.12.2026).
