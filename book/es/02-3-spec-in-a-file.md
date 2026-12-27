---
title: "El pliego de condiciones en un archivo"
---

## Dónde lo dejamos

Tenemos la carpeta de trabajo `linereach_lena`. En ella hay un proyecto de QGIS, `linereach_lena.qgz`, en el sistema de referencia de coordenadas ETRS89 / UTM zone 30N y tres carpetas: `data`, para lo descargado; `output`, para lo calculado; y `scripts`, para el código. En `scripts` ya está el primer archivo, el script del proyecto `02_02_project.py`. La carpeta de trabajo es nuestro sitio para Lena: en ella calcularemos, probaremos y nos equivocaremos.

También tenemos decisiones sobre la propia herramienta: qué calcula, para quién, qué recibe como entrada y qué no hace, cómo medimos la distancia, por qué los edificios se reparten en intervalos y cómo vamos a comprobar nuestro trabajo. Pero todas esas decisiones solo existen, de momento, en nuestra cabeza y en el texto del libro. No están en ninguna carpeta.

## Qué queremos saber

Hoy pasamos las decisiones a archivos. Empezamos por el documento principal, el pliego de condiciones: solo en él está escrito qué hace la herramienta. A su lado pondremos un breve plan de versiones, en qué orden irá creciendo la herramienta. En la lección no hay código. A cambio, aparecerá la segunda herramienta de trabajo después de QGIS, un editor de código, y aprenderemos a escribir texto en formato Markdown, que es el de todos los documentos de la herramienta.

Pero primero hay que decidir dónde poner esos documentos. Al terminar la lección, junto a la carpeta `linereach_lena` aparecerá una segunda carpeta, `linereach`, y dentro de ella la carpeta `docs` con dos archivos, `SPEC.md` y `ROADMAP.md`.

## Dos carpetas: la de la herramienta y la de trabajo

Hasta ahora teníamos una sola carpeta, `linereach_lena`, y parece natural meter los documentos ahí. Pero la herramienta no es lo mismo que el cálculo para Lena. En el pliego de condiciones que vamos a escribir dirá: en la herramienta no hay nada que sea cierto solo para un municipio. Por tanto, también tiene que vivir aparte de Lena. Por eso tendremos dos carpetas. Se relacionan entre sí como la copia en limpio y el borrador, pero en el libro las llamaremos con más precisión: **carpeta de la herramienta** y **carpeta de trabajo**. Así las llamaremos hasta el final del libro. En inglés, a la primera se le llama repositorio del proyecto (project repository) cuando pasa a git, y a la segunda, carpeta de trabajo (workspace).

`linereach_lena` es la carpeta de trabajo. Es la carpeta de aprendizaje y de trabajo para Lena: el proyecto de QGIS, los datos descargados, los resultados, los archivos de las lecciones, las pruebas y los errores. Aquí se puede probar lo que sea. Si queremos calcular otro municipio, tendrá su propia carpeta de este tipo, por ejemplo `linereach_cabrales`.

`linereach` es la carpeta de la herramienta. Es la propia herramienta, el futuro complemento, y todo lo que tiene que ver con ella: el pliego de condiciones, los supuestos, las reglas de comprobación, el registro de datos, los archivos de configuración y, más adelante, el código ya comprobado. Aquí solo entra lo que está decidido y comprobado. La carpeta es una sola para todos los municipios: para Lena, para cualquier otro y para toda Asturias.

| Carpeta | Qué es | Qué contiene |
|---|---|---|
| `linereach` | carpeta de la herramienta: el futuro complemento | documentos, configuración, código comprobado |
| `linereach_lena` | carpeta de trabajo: cálculos para Lena, pruebas y errores | proyecto de QGIS, datos, resultados, pruebas |

Más adelante, cuando lleguemos a git, la carpeta `linereach` pasará a ser un repositorio, y es el único repositorio que hará falta para publicar el complemento propio. La carpeta de trabajo no va al repositorio: contiene datos que no hace falta o no se pueden publicar y resultados intermedios.

## Con qué escribir: el editor de código

Los documentos de la herramienta son archivos de texto sencillos, sin fuentes, colores ni imágenes. Escribirlos en Word es incómodo: Word no guarda texto, sino su propio formato, dentro del cual el texto va escondido. Los editores sencillos que trae el sistema también fallan. TextEdit, en macOS, no escribe por defecto texto plano, sino texto con formato, y sustituye por su cuenta las comillas rectas por comillas tipográficas. En un documento es una minucia, pero en el código y en los archivos de configuración es un error: el programa espera una comilla recta y no reconoce la otra.

Por eso instalamos un editor de código. Es un programa que escribe exactamente los caracteres que hemos tecleado, muestra la estructura de la carpeta y sabe resaltar el código y el Markdown. Elegimos Visual Studio Code, abreviado VS Code. Es gratuito y existe para macOS, Windows y Linux. Según la encuesta a desarrolladores de Stack Overflow de 2026, VS Code sigue siendo el editor más usado: lo marcó el 70,9 % de quienes respondieron a la pregunta sobre el entorno de desarrollo [1]. Por tanto, se encuentra en cualquier empresa, y es para el que más fácil resulta encontrar ayuda.

Lo instalamos desde la página <https://code.visualstudio.com/download>.

**macOS:** descargamos la imagen `.dmg`, la abrimos y arrastramos `Visual Studio Code.app` a la carpeta **Applications**; después abrimos VS Code con doble clic. Hay versiones para Mac con procesador Intel y con Apple silicon, y la versión universal incluye las dos [2]. Nosotros tenemos la versión 1.139.

**Windows:** a la mayoría le sirve el instalador User setup, `VSCodeUserSetup-{version}.exe`: no necesita permisos de administrador [3]. (según la documentación; no comprobado en nuestro ordenador)

**Linux:** en Debian y Ubuntu descargamos el paquete `.deb` y lo instalamos desde el centro de aplicaciones o con el comando `sudo apt install ./<file>.deb`. Hay otro camino: el comando `sudo snap install --classic code` [4]. (según la documentación; no comprobado en nuestro ordenador)

Ahora creamos la carpeta de la herramienta. Va junto a `linereach_lena`, en la misma carpeta personal, y se crea de la forma habitual, con el ratón.

**macOS:** `/Users/<name>/linereach`

**Windows:** `C:\Users\<name>\linereach` (según la documentación; no comprobado en nuestro ordenador)

**Linux:** `/home/<name>/linereach` (según la documentación; no comprobado en nuestro ordenador)

Abrimos VS Code y, en él, la carpeta de la herramienta: **File → Open Folder…** y elegimos `linereach`. VS Code abre con cautela una carpeta nueva, en **Restricted Mode**: en la parte superior de la ventana aparece una franja con ese nombre, porque el editor todavía no sabe si puede fiarse de los archivos de la carpeta. No impide escribir texto, pero algunas funciones, como el terminal, quedan desactivadas en ese modo. La carpeta es nuestra, así que pulsamos **Manage** en la franja y, en la pestaña que se abre, **Trust** [5]. Si en lugar de la franja VS Code pregunta directamente si confiamos en los autores de los archivos de la carpeta, respondemos que sí. (según la documentación; no comprobado en nuestro ordenador)

A la izquierda aparecerá el panel **Explorer** con el árbol de esa carpeta, vacío por ahora. VS Code trabaja ahora dentro de `linereach`, y todo lo que creemos irá allí.

Creamos una carpeta para los documentos. En el panel **Explorer**, pasamos el ratón por encima del nombre de la carpeta: a su lado aparecen unos botones pequeños. Pulsamos **New Folder…** y llamamos a la carpeta `docs`. Después seleccionamos `docs`, pulsamos **New File…** y llamamos al archivo `SPEC.md`. Se abrirá a la derecha, vacío.

## Markdown: texto que se lee también sin formato

La extensión `.md` indica que el archivo está escrito en Markdown. Es texto corriente, solo que con unas cuantas convenciones para marcar títulos, listas y tablas. La idea principal de Markdown es que el archivo se lee fácilmente también sin ningún formato, a simple vista, en cualquier editor. Y GitHub y VS Code saben mostrarlo, además, como una página con un formato cuidado.

Nos harán falta pocas convenciones:

```markdown
# Title of the document

## A section

A paragraph is plain text. An empty line starts a new paragraph.

- an item of a list
- another item

**bold text**, and `code or a file name`

| Column | Another column |
|---|---|
| a cell | another cell |
```

- La almohadilla `#` al principio de una línea hace un título: una almohadilla, el título del documento; dos, un apartado.
- Una línea vacía separa un párrafo de otro.
- Una línea que empieza por un guion y un espacio es un punto de una lista.
- Dos asteriscos a cada lado ponen el texto en negrita.
- Las comillas invertidas marcan el código y los nombres de archivos y campos. En el teclado es el signo `` ` ``, normalmente a la izquierda del 1 o junto a Enter. En el teclado español no tiene tecla propia: es la tecla del acento grave, a la derecha de la P. Es una tecla muerta, es decir, espera la letra siguiente para ponerle el acento; por eso, después de pulsarla, pulsamos la barra espaciadora y aparece el signo solo.
- Una tabla se dibuja con barras verticales `|`. La primera línea son los títulos de las columnas; la segunda, un separador de guiones; y después, las filas de la tabla. Cada fila tiene tantas celdas como columnas.

Cómo quedará la página con formato lo muestra el propio VS Code. La vista previa se activa con la combinación **Cmd+Shift+V** en macOS y **Ctrl+Shift+V** en Windows y Linux. Y la vista previa junto al texto se abre con **Cmd+K** y luego **V** en macOS, y con **Ctrl+K** y luego **V** en Windows y Linux [6]. Lo más cómodo es la segunda forma: escribimos a la izquierda y a la derecha vemos el resultado al momento.

## Escribimos el pliego de condiciones

El pliego de condiciones lo escribimos en inglés, igual que el código. La herramienta está abierta a ingenieros de cualquier país, y el documento que explica qué hace la herramienta tiene que poder leerlo cada uno de ellos.

Lo recorremos por apartados. Cada apartado es una decisión o un grupo de decisiones que ya hemos tomado.

**Título y línea de versión.** La primera línea es el nombre del documento. Debajo, tras una línea en blanco, van la versión y la fecha, que cambian con cada modificación del pliego de condiciones. Ahí mismo va la regla: si el libro, el código y el pliego de condiciones discrepan, primero se corrige el pliego. En lugar de `<date>` escribimos la fecha de hoy, por ejemplo `2026-12-06`.

**1. The question.** La pregunta de la herramienta en una sola frase. Y enseguida una precisión importante: la herramienta muestra las consecuencias de una avería, no su probabilidad.

**2. Users and what each one needs.** Tres usuarios, y para cada uno está escrita la decisión que toma y el nivel de resultado que necesita para ello: tramos de línea, edificios o subáreas.

**3. Inputs.** Todo lo que depende del lugar llega desde fuera. Una tabla: qué recibe la herramienta, en qué forma y de dónde suele salir en España. En la fila de los parques de bomberos está escrita una decisión que ya hemos tomado: solo se usan los parques del servicio responsable del municipio, aunque un parque de la región vecina esté más cerca por carretera. Aquí también están los tres archivos de configuración. Todavía no existe ninguno: dos los escribiremos pronto, y la matriz de urgencia, cuando tengamos el tiempo de viaje. Debajo de la tabla, el margen alrededor del municipio: las líneas, un kilómetro; las carreteras y los parques de bomberos, 20 kilómetros.

**4. Calculation.** Seis pasos de cálculo, en orden: la distancia desde la fachada hasta la línea más cercana en metros, el intervalo según la regla «el límite inferior entra», las viviendas, el tiempo de viaje de día y de noche como límite inferior, la clase de urgencia y los tramos de línea.

**5. Outputs.** Seis resultados: qué, en qué formato y para quién.

**6. What the tool does not do.** Cinco renuncias, cada una en un punto aparte.

**7. Privacy.** La capa con cada edificio se queda en manos de quien ejecuta la herramienta. Hacia fuera solo salen totales, y donde hay menos de cinco edificios no hay cifra.

**8. Platform.** En qué versiones de QGIS funciona la herramienta y de qué dos partes se compone el código: el núcleo en Python puro, las reglas sin mapa, y la parte que trabaja con QGIS.

**9. Acceptance.** Cuándo daremos la herramienta por terminada. Así aparece una meta honesta: todas las comprobaciones superadas en Lena, y la herramienta ejecutada en un segundo municipio, Cabrales, sin cambiar el código.

El archivo `docs/SPEC.md` completo, en la carpeta `linereach`:

```markdown
# LineReach: specification

Version 0.1, <date>. This is the single statement of what the tool does. If the book, the code and this file disagree, this file is corrected first and the others follow.

## 1. The question

For one municipality: **which residential buildings stand close to overhead power lines, and how long does help take to reach them?**

The tool measures consequences, not probability. It says where a line failure would touch homes and how far those homes are from a fire station. It does not say how likely a failure is.

## 2. Users and what each one needs

| User | Decision | Level of the result |
|---|---|---|
| Distribution company | Which line sections to patrol and clear first | Line sections |
| Fire service and 112 | Which homes near lines are far from help | Buildings |
| Municipality | Where in the territory homes are both near lines and far from help | Sub-areas and a grid |

## 3. Inputs

Everything that depends on the place is an input. Nothing in the code is true only for one municipality.

| Input | Form | Default source in Spain |
|---|---|---|
| Municipality boundary | polygon layer | regional or national boundary service |
| Power lines | one or more line layers, with an optional voltage field | OpenStreetMap and BTN (IGN) |
| Residential buildings | polygon layer with a dwellings field | Cadastre INSPIRE Buildings |
| Roads | line layer with a road class field | OpenStreetMap regional extract |
| Fire stations | point layer or CSV with operating hours and the responsible service | the user's table; only stations of the service responsible for the municipality are used, even if a station of a neighbouring region is nearer by road |
| Sub-areas (optional) | any polygon layer: parishes, census sections, districts | the user's layer |
| Road speeds | `config/road_speeds.csv` | settings file, each value with its source |
| Distance bands | `config/distance_bands.csv` | settings file |
| Urgency matrix | `config/urgency_matrix.csv` | defined when travel times exist |

Buildings and lines are taken inside the municipality (lines also 1 km around it). Roads and fire stations are taken with a margin around it, 20 km by default, because the nearest station and the fastest road may lie outside.

## 4. Calculation

1. **Distance.** For each residential building, the distance from its wall to the nearest line, in metres, in a projected CRS: the one in which the region publishes its official data, a setting of the run (EPSG:25830 for Asturias). When two line sources are given, the distance to the nearest line in either source is used, and the source is recorded.
2. **Distance band.** The distance is placed in a band from `distance_bands.csv`. A band includes its lower boundary and excludes its upper one (`from_m <= distance < to_m`), so a building exactly on a boundary falls into the farther band and every building falls into exactly one band; the last band has no upper boundary. Bands, not a regulatory strip, are the basis of comparison.
3. **Dwellings.** The number of dwellings of each building, from the buildings layer.
4. **Travel time.** The time for a fire engine to drive from the nearest station to the building along free roads, by day (all stations) and by night (stations staffed 24 h). It is a lower bound: no call handling, no turnout, no snow, no fallen trees.
5. **Urgency class.** From the urgency matrix: distance band × travel-time band → class 1 (first) to 5.
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.

## 5. Outputs

| # | Output | Format | For whom |
|---|---|---|---|
| 1 | Residential buildings with distance, band, dwellings, travel time, class | GeoPackage | fire service, 112 |
| 2 | Line sections with dwellings nearby, longest travel time, class | GeoPackage | distribution company |
| 3 | Table by sub-area | GeoPackage and CSV | municipality |
| 4 | Grid of urgency zones, no individual buildings | GeoTIFF | municipality, public |
| 5 | Completeness map of the line data | GeoPackage | everyone |
| 6 | Run report: inputs, their dates and versions, tool version, parameters | text | anyone who repeats the run |

## 6. What the tool does not do

- It does not check compliance with ITC-LAT 07: that needs the real conductor geometry and sag.
- It does not say who loses power: that needs the network topology, which is not open.
- It does not assess electromagnetic fields.
- It does not claim that every mapped line is overhead.
- It does not estimate the probability of a line failure.

## 7. Privacy

The building layer stays with whoever runs the tool. Publications carry only totals by territory, and the number is not shown for cells or sub-areas with fewer than 5 buildings.

## 8. Platform

QGIS 3.44 and 4.x. Developed and verified on 4.4, the first long-term release of the 4 series, and checked on 3.44, the long-term release that most organisations run until the 4 series enters the long-term channel. A Processing algorithm packaged as a plugin, with no Python dependencies beyond QGIS. Code under GPL-2.0-or-later.

The code has two layers. The **core** holds the rules and calculations that need no map (the regulatory strip, distance bands, voltage parsing, settings, the urgency matrix); it is plain Python with no QGIS imports, so it is tested on its own. The **QGIS layer** reads layers, measures geometry, builds the road graph, writes the outputs and provides the algorithm and the plugin.

## 9. Acceptance

Version 1.0 is accepted when every check in `CHECKS.md` has been run on Lena and reported, and the tool has run on Cabrales without any change to the code.
```

Guardamos: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux. Mientras el archivo no está guardado, junto a su nombre, en la pestaña, aparece un punto blanco.

## El plan de versiones

La herramienta no aparecerá entera de golpe. Irá creciendo por versiones, y después de cada una tiene que quedar algo que se pueda mostrar y comprobar. Sin un plan así, el trabajo se convierte fácilmente en un interminable «terminar un poco más».

Creamos en `docs` un segundo archivo, `ROADMAP.md`. En él hay una tabla: el número de versión, qué sabe hacer la herramienta en ella y qué resultados del pliego de condiciones ya están listos. Los números de los resultados son los mismos que en el apartado 5 del pliego. En el plan no hay fechas, y es a propósito: una versión sale cuando se han superado sus comprobaciones, no cuando llega un día. En la última fila de la tabla, la de la versión 1.0, figura el DOI: un identificador permanente con el que se puede citar la publicación del complemento en un artículo. Y debajo de la tabla, lo que se hará junto con la versión 1.0: el cálculo para los 78 municipios de Asturias, para contrastar con las llamadas al 112 por árboles sobre las líneas la hipótesis escrita en el plan de LineReach study. Para eso está pensada la herramienta como una sola para todos los municipios.

```markdown
# Roadmap

The tool grows in versions. Each version leaves a result that can be shown and checked. There are no promised dates: a version is released when its checks are done.

| Version | What the tool can do | Outputs of the specification |
|---|---|---|
| 0.1 | Distance from every residential building to the nearest line of two sources, distance bands, table by sub-area, completeness map of the line data | 1 (without travel time), 3, 5 |
| 0.2 | Core in plain Python with tests; the same calculation as one Processing algorithm, with settings in files and a run report; runs in QGIS 3.44 and 4.x | + 6 |
| 0.3 | Travel time from fire stations, urgency class, line sections | 1 and 2 complete |
| 0.4 | Grid of zones with no individual buildings | + 4 |
| 0.9 | Every check in `CHECKS.md` run and reported, the run on Cabrales without any change to the code among them; tests run automatically on every commit | |
| 1.0 | Plugin in the QGIS plugin repository, DOI | all six |

With 1.0: a run on all 78 municipalities of Asturias, for the test of the preregistered hypothesis against the 112 calls about trees on lines.
```

## Comprobamos el resultado

Abrimos la vista previa del pliego de condiciones junto al texto. En la página con formato debe verse:
- el título del documento y nueve apartados numerados;
- tres tablas con columnas alineadas: usuarios, entradas y resultados;
- la pregunta en negrita del primer apartado.

Si una tabla no aparece como tabla, sino como líneas con rayas, tiene un error de marcado (cómo encontrarlo se explica en el apartado «Si algo falla»).

Miramos también las dos carpetas dentro de la carpeta personal. En la carpeta de la herramienta, de momento, solo está la carpeta `docs` con dos archivos; la carpeta de trabajo sigue igual:

```
<home>/
├── linereach/
│   └── docs/
│       ├── ROADMAP.md
│       └── SPEC.md
└── linereach_lena/
    ├── linereach_lena.qgz
    ├── data/
    ├── output/
    └── scripts/
```

Y una última comprobación, ya de contenido. Tomamos del pliego de condiciones cada uno de los seis resultados y miramos la columna «For whom»: en cada uno tiene que figurar quién lo necesita. En los tres primeros son los usuarios del apartado 2; la malla, el mapa de completitud y el informe tienen un destinatario más amplio: todos los que miran el resultado y quien repite el cálculo. Después tomamos cada entrada del apartado 3 y buscamos dónde se usa. Las líneas y los edificios se usan en el paso 1 del apartado 4; las carreteras y los parques de bomberos, en el paso 4; el archivo de intervalos, en el paso 2; la matriz de urgencia, en el paso 5. Las velocidades de las carreteras las necesita el paso 4: sin ellas no se puede calcular el tiempo, aunque el archivo no se nombre allí. El límite del municipio se usa en el párrafo de debajo de la tabla de entradas, donde se dice qué se toma dentro de él y qué con margen, y las subáreas, en el resultado 3 del apartado 5. Si algo se queda sin pareja, es que sobra o se ha olvidado, y corregimos el pliego ahora, que todavía sale barato.

Nuestro pliego de condiciones y nuestro plan de versiones están también en el repositorio de LineReach, y se pueden cotejar con los archivos propios [7]. Allí son más recientes que en esta lección: al pliego se le van añadiendo decisiones a lo largo del libro, y en el repositorio está ya en su última versión; en el plan de versiones figura además qué versiones están terminadas. Por eso conviene cotejar apartado por apartado, sin esperar que coincidan palabra por palabra.

## Dato curioso

Markdown lo inventó John Gruber, autor del sitio Daring Fireball. Se puso un solo objetivo: que el marcado fuera lo más legible posible, para que un documento se pudiera publicar como texto corriente sin que pareciera marcado con etiquetas [8]. En el primer Markdown no había tablas en absoluto. Las añadió GitHub en su propia variante del lenguaje, GitHub Flavored Markdown: en su especificación, las tablas aparecen tal cual en el apartado «Tables (extension)», y una tabla consta de una fila de títulos, una fila separadora y filas de datos [9]. Es esta variante la que entienden GitHub y VS Code, y por eso nuestras tablas se ven igual en los dos.

## Secretos del programador

**La vista previa al lado.** Escribimos a la izquierda y miramos a la derecha: **Cmd+K** y luego **V** en macOS; **Ctrl+K** y luego **V** en Windows y Linux. Así un error en una tabla se ve al momento, y no después de publicar.

**Sin palabras vagas.** En un pliego de condiciones no hay sitio para palabras como «en la medida de lo posible», «aproximadamente» o «sería deseable». Si una decisión todavía no está tomada, lo escribimos tal cual: «defined when travel times exist». Es más honesto que una frase vaga que cada uno entenderá a su manera.

**Los nombres de los documentos, en mayúsculas.** `SPEC.md`, `ROADMAP.md`, `CHECKS.md`, `README.md`: así se suelen llamar los documentos principales de un proyecto, y en la lista de archivos se distinguen enseguida entre el código.

**La versión cambia junto con el texto.** Si corregimos el pliego de condiciones, cambiamos la fecha y, si ha cambiado una decisión, el número de versión. Un pequeño retoque de redacción se puede dejar sin anotar; un cambio de decisión, obligatoriamente.

**La carpeta de la herramienta, más limpia que la de trabajo.** En `linereach` no ponemos nada «para probar». Las pruebas van en `linereach_lena`, y a la carpeta de la herramienta pasamos lo que ha salido bien y está comprobado.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| code editor (editor de código) | programa para archivos de texto sencillos: escribe exactamente los caracteres tecleados y muestra la carpeta abierta |
| Visual Studio Code, VS Code | editor de código gratuito de Microsoft para macOS, Windows y Linux |
| Explorer (panel de la carpeta) | panel de la izquierda de VS Code con el árbol de la carpeta abierta |
| plain text (texto plano) | texto sin formato: solo caracteres |
| Markdown | formato de texto sencillo con convenciones para títulos, listas y tablas; archivo `.md` |
| preview (vista previa) | cómo se ve un archivo Markdown como página con formato |
| GitHub Flavored Markdown | variante de Markdown que entienden GitHub y VS Code; tiene tablas |
| roadmap (plan de versiones) | en qué orden crece la herramienta y qué está listo en cada versión |
| acceptance (aceptación) | condiciones con las que la herramienta se da por terminada |
| DOI | identificador permanente de una publicación, con el que se la cita |

## Si algo falla

**La tabla se ve como líneas con rayas y no como tabla.** Lo más frecuente es que falte la segunda línea, el separador `|---|---|`, o que antes de la tabla no haya una línea vacía. En Markdown, una tabla solo empieza después de una línea vacía.

**Las columnas de la tabla se han descolocado.** En alguna fila hay más o menos celdas que en la de títulos. Contamos las barras verticales de cada fila: tiene que haber las mismas en todas.

**Un título no se ha convertido en título.** Después de la almohadilla no hay espacio: `##Inputs` en lugar de `## Inputs`. Hace falta el espacio.

**El archivo se ha llamado `SPEC.md.txt`.** Pasa si el archivo no se ha creado en VS Code, sino en un editor sencillo de Windows que ha añadido `.txt` por su cuenta. Y el Explorador de archivos de Windows oculta por defecto las extensiones, así que el error no se ve. Creamos los archivos en VS Code, con **New File…**, y comprobamos el nombre en **Explorer**. (según la documentación; no comprobado en nuestro ordenador)

**Los documentos han acabado en la carpeta de trabajo.** Si en VS Code está abierta la carpeta `linereach_lena` y no `linereach`, la carpeta `docs` aparecerá en la carpeta de trabajo. Miramos el título del panel **Explorer**: ahí está el nombre de la carpeta abierta. Si no es la buena, abrimos `linereach` con **File → Open Folder…** y llevamos `docs` allí con el ratón, en Finder, en el Explorador de archivos o en el gestor de archivos.

**El archivo ha acabado en otra carpeta dentro de la carpeta de la herramienta.** Si antes de **New File…** no seleccionamos la carpeta `docs`, el archivo aparecerá en la raíz de `linereach`. Se puede arrastrar con el ratón a `docs` directamente en el panel **Explorer**.

**Las comillas se han vuelto «tipográficas».** Si el texto se ha copiado de Word o de TextEdit con formato, las comillas rectas pueden haberse convertido en tipográficas. En un documento no se nota enseguida, pero en el código y en los archivos de configuración es un error. Por eso escribimos en un editor de código.

## Sus datos

El pliego de condiciones se escribe igual para cualquier municipio, pero relea pensando en el suyo las líneas que dependen del lugar. En el apartado 3, en las entradas, compruebe las fuentes. Si el municipio está en el País Vasco o en Navarra, los edificios no vendrán del Catastro, sino del servicio de catastro de su territorio, y conviene anotarlo. Si en la región no hay parroquias, en la fila de las subáreas irán distritos o secciones censales. Y en el apartado 9, en la aceptación, en lugar de Cabrales, escriba su segundo municipio para la comprobación de portabilidad. A la carpeta de trabajo de su municipio póngale su nombre: `linereach_<municipality>`.

## Tres preguntas para pensar

1. ¿Por qué los documentos de la herramienta los escribimos en un editor de código y no en Word o en TextEdit?

:::{dropdown} Respuesta
El editor de código guarda texto plano, exactamente los caracteres que hemos tecleado. Word guarda su propio formato, y TextEdit escribe por defecto texto con formato y sustituye por su cuenta las comillas rectas por comillas tipográficas. En el código y en los archivos de configuración, esa sustitución se convierte en un error, mientras que el texto plano lo lee cualquier programa.
:::

2. ¿Para qué el apartado «Acceptance» del pliego de condiciones, si las comprobaciones ya están escritas aparte?

:::{dropdown} Respuesta
Las comprobaciones dicen cómo comprobamos el resultado. La aceptación dice cuándo está terminado el trabajo: todas las comprobaciones superadas en Lena y la herramienta ejecutada en un segundo municipio, Cabrales, sin cambiar el código. Sin aceptación no hay una meta honesta, y se puede seguir rematando sin fin.
:::

3. ¿Por qué los documentos de la herramienta están en `linereach` y no en `linereach_lena`?

:::{dropdown} Respuesta
Porque la herramienta es una sola para todos los municipios, y `linereach_lena` es la carpeta de trabajo de uno de ellos: el proyecto de QGIS, los datos y resultados de Lena, las pruebas y los errores. Si metiéramos ahí los documentos, para Cabrales habría que copiarlos a una carpeta nueva, y las copias dejarían de coincidir. En la carpeta de la herramienta, `linereach`, solo está lo que pertenece a la propia herramienta y ya está decidido.
:::

## Tres ejercicios

1. Componga en Markdown una tabla de tres columnas —intervalo, desde, hasta— para nuestros cinco intervalos de distancia y mírela en la vista previa.

:::{dropdown} Respuesta
```markdown
| Band | From, m | To, m |
|---|---|---|
| 1 | 0 | 10 |
| 2 | 10 | 25 |
| 3 | 25 | 50 |
| 4 | 50 | 100 |
| 5 | 100 | |
```

El quinto intervalo no tiene límite superior, así que la última celda está vacía, pero la barra vertical del final de la fila está: cada fila tiene tantas celdas como columnas.
:::

2. Abra el proyecto `linereach_lena.qgz` y pregunte en la Python Console en qué sistema de referencia de coordenadas está el proyecto. ¿Qué debe salir y por qué precisamente ese sistema?

:::{dropdown} Respuesta
```python
QgsProject.instance().crs().authid()
```

```
'EPSG:25830'
```

Es ETRS89 / UTM zone 30N. Lena cae entera en esta proyección, y en ella una distancia en el mapa son metros sobre el terreno. En un sistema en grados, la «distancia» saldría en fracciones de grado, y ahí un grado de longitud no son tantos metros como un grado de latitud.
:::

3. De las simplificaciones que hemos acordado, ¿cuáles subestiman el número de edificios junto a las líneas o su cercanía, y cuáles lo sobrestiman?

:::{dropdown} Respuesta
Lo subestiman dos. La distancia la medimos hasta el trazo del mapa y no hasta el conductor extremo, así que en realidad los edificios están más cerca. Y una línea que no recoge ninguno de los dos mapas no dará ni un edificio. Lo sobrestiman también dos: un cable subterráneo dibujado como línea aérea y una línea que sigue en uno de los mapas aunque sobre el terreno ya no exista. Las dos añaden edificios a los que la línea no amenaza. Y el error de posición de la línea acerca o aleja el edificio. Por eso «por lo menos, tantos» es una lectura honesta para la mayoría de nuestras cifras, pero no para todas.
:::

## Notas y fuentes

1. Visual Studio Magazine, «Stack Overflow 2026 Survey: VS Code Leads, Visual Studio Takes Third», 06.10.2026. <https://visualstudiomagazine.com/articles/2026/10/06/stack-overflow-2026-survey-vs-code-leads-visual-studio-takes-third.aspx> (consultado el 27.12.2026).
2. Visual Studio Code, «Visual Studio Code on macOS». <https://code.visualstudio.com/docs/setup/mac> (consultado el 27.12.2026).
3. Visual Studio Code, «Visual Studio Code on Windows». <https://code.visualstudio.com/docs/setup/windows> (consultado el 27.12.2026).
4. Visual Studio Code, «Visual Studio Code on Linux». <https://code.visualstudio.com/docs/setup/linux> (consultado el 27.12.2026).
5. Visual Studio Code, «Workspace Trust»: una carpeta nueva se abre en Restricted Mode; la franja con el enlace Manage y el botón Trust. <https://code.visualstudio.com/docs/editing/workspaces/workspace-trust> (consultado el 27.12.2026).
6. Visual Studio Code, «Markdown and Visual Studio Code». <https://code.visualstudio.com/docs/languages/markdown> (consultado el 27.12.2026).
7. LineReach, pliego de condiciones (`docs/SPEC.md`) y plan de versiones (`docs/ROADMAP.md`), para cotejar. <https://github.com/ElviraGD-lab/linereach/tree/main/docs>
8. J. Gruber, «Markdown», Daring Fireball. <https://daringfireball.net/projects/markdown/> (consultado el 27.12.2026).
9. GitHub, «GitHub Flavored Markdown Spec», 4.10 Tables (extension). <https://github.github.com/gfm/> (consultado el 27.12.2026).
