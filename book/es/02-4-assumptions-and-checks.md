---
title: "Supuestos y reglas de comprobación"
---

## Dónde lo dejamos

Tenemos dos carpetas. `linereach_lena` es la carpeta de trabajo para Lena: el proyecto de QGIS, `data`, `output`, `scripts`. `linereach` es la carpeta de la herramienta, del futuro complemento. De momento solo contiene la carpeta `docs` con dos archivos: el pliego de condiciones `SPEC.md` y el plan de versiones `ROADMAP.md`. En el pliego de condiciones está escrito qué hace la herramienta. Pero ya sabemos que no lo hace a la perfección: la distancia la medimos hasta el trazo del mapa y no hasta el conductor, y el tiempo de viaje lo calculamos sin nieve ni árboles caídos. Estas simplificaciones, y la forma en que vamos a detectar los errores, todavía no están escritas en ningún sitio.

## Qué queremos saber

Hoy aparecerán en la carpeta de la herramienta otros dos documentos. El primero, los supuestos: cada simplificación que hacemos, por qué, hacia qué lado desplaza la respuesta y qué comprobación puede detectarla. El segundo, las reglas de comprobación: cómo vamos a comprobar el resultado y qué consideramos de antemano un fallo. El segundo documento lo escribimos ahora, antes de descargar los datos para el cálculo, y le ponemos fecha. Por qué es tan importante lo vemos con detalle.

Al terminar la lección, en `linereach` estarán `docs/ASSUMPTIONS.md` y `CHECKS.md`.

## La idea de la lección: notas al margen y un examen escrito de antemano

Imaginemos la libreta de campo de un topógrafo. Una buena libreta no se distingue de una mala porque no tenga errores. Errores hay siempre. En una buena libreta está anotado al margen dónde fue difícil la medida, qué hubo que simplificar y hacia qué lado puede ir el error. A esa nota al margen la llamamos **supuesto**.

Y las **reglas de comprobación** se parecen a un examen cuyas preguntas se escribieron antes de ver las respuestas. Si primero miramos el resultado y después inventamos cómo comprobarlo, las preguntas acaban ajustándose a la respuesta sin querer. Por eso las preguntas se escriben de antemano y se les pone fecha.

Los dos documentos están relacionados: cada supuesto tiene que tener una comprobación que pueda detectarlo. Al final de la lección lo comprobaremos.

## Qué es un supuesto

**En pocas palabras:** un supuesto es una anotación honesta de dónde el cálculo es más simple que la realidad.

Cada supuesto de nuestro archivo tendrá cuatro partes:

1. **Qué simplificamos**, en una sola frase.
2. **Por qué**: de dónde sale la simplificación, con la fuente, si la hay.
3. **Hacia dónde desplaza la respuesta**: si sobrestima o subestima, y qué exactamente.
4. **Qué comprobación lo detectará**: una de las reglas de comprobación, o «no hace falta comprobación» si es una decisión y no una simplificación.

La tercera parte es la más importante. Un error del que solo sabemos que «está en algún sitio» no aporta nada. En cambio, un error del que se conoce el sentido dice cómo leer el resultado. Si casi todas las simplificaciones subestiman el número de edificios junto a las líneas, nuestra cifra significa «por lo menos, tantos», y eso ya es un conocimiento útil.

Un ejemplo para ver la diferencia.

**Mal:** «La distancia se calcula de forma aproximada».

**Bien:** «La distancia la medimos hasta el trazo del mapa y no hasta el conductor extremo: los datos abiertos no guardan cómo son las crucetas. La distancia real al conductor es menor, así que la cercanía está subestimada, sobre todo en las líneas de 220 y 400 kV. La detectará la comprobación por muestreo sobre la ortofoto».

En la primera anotación no hay nada que comprobar. En la segunda se ve qué se ha simplificado, por qué, hacia dónde va la respuesta y cómo detectarlo.

## Nuestros siete supuestos

Los recorremos uno a uno. Todos han salido de decisiones que ya hemos tomado.

**A1. La distancia de la norma es solo un contexto, no la base de la comparación.** La norma ITC-LAT 07 da un margen de 5 metros para todas las líneas de hasta 220 kV y de 6,1 metros para las de 400 kV [4]. La diferencia es menor que el error de posición de la línea en el mapa, así que comparamos los edificios por intervalos de distancia y no por el borde de la franja de la norma. No es una simplificación, sino una decisión, y no desplaza nada. Pero conviene escribirla, para que nadie lea el primer intervalo como un incumplimiento de la normativa.

**A2. Distancia hasta el trazo del mapa, no hasta el conductor extremo.** Es el ejemplo del apartado anterior. La cercanía está subestimada.

**A3. La línea está dibujada en el mapa con un error de varios metros.** Según la especificación de la base BTN, el error medio cuadrático de posición de los puntos claramente identificables es de 3 metros, y el máximo, de 5 metros [7]. En las líneas, sobre todo en el bosque, el error probablemente es mayor: los apoyos bajo el arbolado se ven peor, y si el trazado se pierde, la BTN corta la línea en el último apoyo visible [1]. Qué precisión tiene OpenStreetMap aquí lo sabremos cuando lo comparemos con la BTN. Las decisiones que han salido de esto: tomamos los dos mapas, el primer intervalo tiene 10 metros de ancho, el doble del error máximo de la BTN, y mostramos el mapa de completitud. Hacia dónde desplaza la respuesta: un edificio junto al límite de un intervalo puede estar en realidad en el vecino. En qué sentido, no se puede decir de antemano.

**A4. No toda línea del mapa es aérea.** Aquí nos apoyamos en cómo describen las líneas los propios mapas. En la especificación de la BTN, una línea eléctrica es un conjunto de conductores sobre torres o postes para transportar energía eléctrica, y si la línea pasa a ser subterránea, el tramo subterráneo no se representa [1]. En OpenStreetMap, cada elemento del mapa lleva etiquetas, que son pares «clave = valor». Las líneas aéreas se marcan con las etiquetas `power=line` y `power=minor_line`, y los cables aislados, con la etiqueta `power=cable`, que por defecto supone `location=underground` [2]. Los cables con `power=cable` o con `location=underground` no los tomamos. Pero el mapa puede ir por detrás de la realidad: la línea se ha enterrado, y en el mapa sigue dibujada como aérea. Entonces aparecerán junto a ella edificios de más. La cercanía está sobrestimada, sobre todo en los centros de los pueblos.

**A5. Las viviendas no son personas.** El catastro conoce el número de viviendas, no el de habitantes. En una vivienda corriente vive una familia, así que las personas suelen ser más que las viviendas: según el censo de 2021, en España hay de media 1,8 habitantes por vivienda, y eso contando las vacías y las de veraneo [6]. Las casas vacías y las de veraneo restan personas, y las residencias de mayores y los hoteles suman. En parte de los edificios puede no estar anotado el número de viviendas. Cuántos son lo contaremos cuando descarguemos el catastro. Lo detectará la comprobación de viviendas: la comparación con un recuento oficial independiente.

**A6. El tiempo de viaje es un límite inferior.** Carreteras libres, una sola velocidad por clase de carretera, sin tiempo de recepción de la llamada ni de salida de la dotación. Todavía no hay reglas de sentido único. El edificio se une a la carretera más cercana en línea recta. Con temporal, el tiempo real es mayor y parte de las carreteras está cortada. El tiempo está subestimado.

**A7. Las velocidades en las carreteras son un ajuste.** La velocidad de cada clase de carretera está en un archivo de configuración, y cada valor llevará indicada su fuente. Donde no hay fuente, el archivo lo dice tal cual. Lo detectará la comprobación de robustez: el recálculo con otras velocidades.

## Escribimos `ASSUMPTIONS.md`

Abrimos en VS Code la carpeta de la herramienta `linereach`, seleccionamos `docs` y creamos el archivo `ASSUMPTIONS.md`. Lo escribimos en inglés, igual que el pliego de condiciones. Cada supuesto es un apartado con número, para poder citarlo después de forma breve desde el código y los informes: «A3».

```markdown
# Assumptions

Version 0.1, <date>. Every simplification is recorded here with its reason, the direction in which it biases the result, and the check that can reveal it.

## A1. The regulatory distance is context, not the basis of comparison

RD 223/2008, ITC-LAT 07, section 5.12.2 and table 15 in section 5.2: buildings shall not be built in the overflight strip increased on both sides by `3.3 + Del` metres, with a minimum of 5 m. This gives 5 m for every line up to 220 kV and 6.1 m at 400 kV.

**Decision.** Buildings are compared by distance bands, not by the distance to the edge of this strip: the difference between voltages (1.1 m) is smaller than the positional error of the line data (A3).

**Effect.** None on the numbers. A building in the nearest band is a place to inspect, not a breach of the regulation.

**Check.** None needed: this is a decision.

## A2. Distances are measured from the mapped line, not from the outer conductors

Open data gives one line per route, close to its axis. The conductors hang on crossarms on both sides of it, and no open dataset records the tower geometry.

**Effect.** The real distance to the nearest conductor is shorter: proximity is **understated**, most of all for 220 and 400 kV lines.

**Check.** Distances, on the PNOA orthophoto.

## A3. A mapped line is a few metres off its real position

BTN specification, section 4.1: root mean square error 3 m, maximum 5 m, measured on clearly identifiable points; for lines, above all in forest, the error is probably larger. The accuracy of OpenStreetMap here is not known until it is compared with BTN.

**Decision.** Both sources are used and the nearest line of either counts; the first band is 0–10 m, twice the maximum BTN error; the completeness map (output 5) shows where the sources disagree.

**Effect.** A building near a band boundary may belong to the neighbouring band; the direction is not known in advance.

**Check.** Distances, on the PNOA orthophoto; the comparison of the two sources when they are downloaded.

## A4. Not every mapped line is overhead

BTN maps lines on towers or poles and does not capture underground stretches (specification, entity 0710L). In OpenStreetMap, overhead lines are `power=line` and `power=minor_line`; `power=cable` is an insulated cable, by default underground. Ways tagged `power=cable` or `location=underground` are excluded. A map may still show as overhead a line that has been put underground.

**Effect.** Some buried lines may be counted as overhead: proximity is **overstated**, mostly in town centres.

**Check.** Distances, on the PNOA orthophoto: no poles where a line is mapped.

## A5. Dwellings are not people

The cadastre gives dwellings per building. A dwelling usually houses more than one person (Spain, 2021 census: 1.78 inhabitants per dwelling, all dwellings counted, INE); empty and second homes pull the number of people down, care homes and hotels push it up. Some buildings may have no dwellings recorded; how many is counted when the cadastre is downloaded.

**Effect.** Results are in dwellings and are not converted into people.

**Check.** Dwellings, against an independent official count.

## A6. Travel time is a lower bound

Free roads, one speed per road class, no call handling or turnout time, no one-way rules yet, the building joined to the nearest road in a straight line. In a storm the real time is longer and some roads are closed.

**Effect.** Travel time is **understated**.

**Check.** Travel time: routes by hand and an independent routing engine.

## A7. Road speeds are a setting

The speed for each road class is in `config/road_speeds.csv`. Every value carries its source; where there is none, the file says so.

**Effect.** Travel times depend on these values.

**Check.** Robustness: recalculation with other speeds.
```

## Por qué las reglas de comprobación se escriben de antemano

**En pocas palabras:** si las preguntas de un examen se inventan cuando ya se conoce la respuesta, eso ya no es un examen.

Imaginemos que hemos calculado, hemos abierto el mapa y hemos visto que junto a las líneas hay 412 edificios. La cifra nos gusta. Ahora inventamos cómo comprobarla. Sin ninguna mala intención, elegiremos las comprobaciones que esa cifra supera, y las incómodas las dejaremos «para luego». Así funciona la cabeza de cualquier persona: cuando la respuesta ya se conoce, parece evidente, y la comprobación se ajusta a ella.

En ciencia, esta trampa se conoce desde hace tiempo. Brian Nosek y sus colegas escriben en el artículo «The preregistration revolution» que mezclar la comprobación de predicciones con la explicación de lo ya visto es peligroso, y que este error es difícil de evitar por los sesgos corrientes del pensamiento, como el de «a toro pasado todo es evidente». Y proponen una salida: definir las preguntas de la investigación y el plan de análisis antes de ver los resultados. Eso se llama prerregistro, o registro previo [3].

Para nosotros significa tres cosas:
- las reglas de comprobación las escribimos ahora, antes del primer cálculo;
- en cada regla está escrito de antemano qué cuenta como fallo;
- el archivo lleva fecha, y las reglas solo se pueden cambiar a la vista: con una anotación del cambio, su fecha y su motivo, y el resultado con las dos versiones.

De momento, la fecha solo está en el propio archivo, y se puede corregir sin que se note. Cuando lleguemos a git, la primera versión del archivo guardada en el historial será una prueba que no se retoca tan fácilmente.

## Escribimos `CHECKS.md`

Este archivo no va en `docs`, sino directamente en la raíz de `linereach`, junto a la carpeta `docs`. Así es lo primero que se ve, la abra quien la abra. Contiene una tabla con las seis reglas que comentamos cuando decidimos cómo íbamos a calcular. En el último apartado van los cambios. Como todavía no hay ninguno, lo escribimos tal cual: «None yet».

```markdown
# Checks written before the first calculation

These rules were written on <date>, before any data was downloaded or processed. If a rule changes, the change and its reason are recorded below, and results are reported under both versions.

| What we check | How | What counts as a failure |
|---|---|---|
| Distances | A random sample of buildings near the lines and far from them, checked by eye on the PNOA orthophoto | On the orthophoto a building is clearly in a different distance band from the calculated one |
| Totals | Dwellings summed by sub-area against dwellings summed by building | The totals do not match exactly |
| Dwellings | Cadastre dwellings against an independent official count for the same territory | Large discrepancies that we cannot explain |
| Travel time | Several routes worked out by hand, and a comparison with an independent routing engine (openrouteservice) on a random sample of station–building pairs | A time of a different order of magnitude |
| Portability | The same tool run on Cabrales without changing any code | The code has to be changed |
| Robustness | Recalculation with different distance-band boundaries and road speeds | The list of top-priority line sections changes completely |

The routing engine also uses OpenStreetMap roads, so it tests our graph, algorithm and speeds, not the road data itself; this is stated wherever the result is reported.

Whatever a check shows is a result of the project, including a failure.

## Changes to these rules

None yet.
```

En lugar de `<date>`, en los dos archivos escribimos la fecha de hoy, por ejemplo `2026-12-06`.

## Comprobamos el resultado

Primero, a simple vista: abrimos los dos archivos en la vista previa y comprobamos que la tabla de reglas de `CHECKS.md` aparece como tabla y que cada supuesto de `ASSUMPTIONS.md` tiene un título con número.

Después, la comprobación principal, de contenido. Recorremos los supuestos y, para cada uno, buscamos en `CHECKS.md` la regla que puede detectarlo:

| Supuesto | Qué regla de comprobación lo detectará |
|---|---|
| A1, la norma como contexto | no hace falta: es una decisión |
| A2, trazo en lugar de conductor | distancias sobre la ortofoto |
| A3, error de posición | distancias sobre la ortofoto; además, los mapas se comparan entre sí: es la primera pregunta de LineReach study, no una regla de comprobación |
| A4, no toda línea es aérea | distancias sobre la ortofoto: donde está la línea no hay apoyos |
| A5, las viviendas no son personas | viviendas frente al recuento oficial: detecta los huecos del catastro, pero no la diferencia entre personas y viviendas |
| A6, el tiempo como límite inferior | tiempo de viaje |
| A7, las velocidades como ajuste | robustez |

Casi cada simplificación tiene una comprobación que puede detectarla. Donde no la hay, se dice claramente: A1 es una decisión nuestra, y la diferencia entre personas y viviendas no la detectará nada, porque no contamos personas. Por tanto, ningún sitio donde un error pueda esconderse se ha quedado sin señalar. Lo comprobamos también en sentido contrario: cada regla de comprobación detecta al menos un supuesto o un error directo de cálculo. Por ejemplo, las sumas detectan un error del código cuando un edificio se cuenta dos veces o se pierde.

Ahora, cómo fue en nuestro caso. Las reglas de comprobación de LineReach las escribimos por primera vez el 19 de noviembre de 2026, cuando todavía no se había hecho ningún cálculo para la herramienta. El 29 de noviembre llegaron los primeros cambios, uno de ellos el paso de la franja de la norma a los intervalos de distancia; en nuestro archivo están anotados en el apartado «Changes to these rules», con fecha y motivo [5]. Quien empieza hoy tiene los intervalos desde el primer día, así que en su archivo ese apartado sigue vacío. Y el 7 de diciembre de 2026 registramos de antemano nuestro estudio, LineReach study, en el registro abierto OSF: doi:10.17605/OSF.IO/2CF6X. Ese día no había ningún cálculo del que se sacaran conclusiones, y los datos del segundo municipio, Cabrales, no los habíamos abierto en absoluto. En el registro están las preguntas de LineReach study, el plan de cálculo y estas reglas de comprobación, y el enlace a él está en el `CHECKS.md` del repositorio de LineReach [5].

El registro dice también lo que hubo antes. El 29 de noviembre de 2026 probamos una vez en Lena un borrador temprano de la herramienta: sumamos las longitudes de las líneas en dos mapas, miramos hasta qué punto las líneas de un mapa coinciden con las del otro y contamos los edificios junto a las líneas. Los límites de los intervalos de distancia se eligieron ya después de esa prueba. Es decir, en Lena habíamos visto algo antes de fijar el plan. Por eso, en LineReach study, los resultados de Lena se llaman exploratorios (exploratory): con ellos la herramienta se escribe y se ajusta, pero no cuentan como prueba. La herramienta la comprobaremos en un segundo municipio, Cabrales: sus líneas, edificios y distancias no los abrimos hasta que esté lista una versión numerada de la herramienta. En el libro, todo el cálculo se hace de nuevo, paso a paso.

Y el árbol de la carpeta de la herramienta:

```
linereach/
├── CHECKS.md
└── docs/
    ├── ASSUMPTIONS.md
    ├── ROADMAP.md
    └── SPEC.md
```

Nuestros supuestos y nuestras reglas de comprobación están también en el repositorio de LineReach, y se pueden cotejar con los archivos propios [5].

## Dato curioso

El prerregistro llegó a la ciencia desde la medicina y la psicología, donde una comprobación hecha a medida sale especialmente cara. Pero la idea sirve para cualquier trabajo de ingeniería. Nosek y sus coautores la muestran mediante una distinción sencilla: una cosa es inventar explicaciones para lo que ya se ha visto, y otra muy distinta, comprobar una predicción con observaciones nuevas [3]. Nuestro cálculo para Lena es precisamente una predicción así. Decimos de antemano qué consideraremos exactamente un fallo, y después miramos con honestidad si el cálculo lo ha superado.

## Secretos del programador

**Un número para cada supuesto.** A1, A2, A3… Dentro de un mes, en el código habrá una línea que toma los dos mapas de líneas, y a su lado un breve comentario `# A3`. Cualquiera que lea el código encontrará la explicación en un segundo.

**Siempre el sentido del error.** Si no conseguimos decir hacia dónde desplaza la respuesta una simplificación, es que todavía no la hemos entendido. Lo escribimos tal cual, como en A3: «el sentido no se conoce de antemano». Eso también es conocimiento.

**Un fallo se puede medir.** «El resultado parece raro» no es una regla. «Las sumas no coinciden exactamente» sí lo es: se puede comprobar y obtener un «sí» o un «no».

**El apartado de cambios se ve, aunque esté vacío.** La línea «None yet» le dice a cualquiera que abra el archivo que las reglas todavía no se han cambiado y que solo se pueden cambiar anotándolo aquí.

## Términos nuevos

| Término | Qué es, en palabras sencillas |
|---|---|
| assumption (supuesto) | anotación de una simplificación: qué simplificamos, por qué, hacia dónde desplaza la respuesta, qué comprobación lo detectará |
| bias (sesgo) | desplazamiento de la respuesta siempre hacia el mismo lado |
| overstated / understated (sobrestimado / subestimado) | el sentido del desplazamiento |
| failure criterion (criterio de fallo) | condición escrita de antemano con la que la comprobación se considera no superada |
| pre-registration (prerregistro) | preguntas y plan de comprobación escritos antes de ver el resultado |
| hindsight bias (sesgo retrospectivo) | cuando la respuesta ya se conoce, parece evidente, y la comprobación se ajusta a ella sin querer |
| exploratory (exploratorio) | resultado con el que la herramienta se escribe y se ajusta; no cuenta como prueba |
| tag (etiqueta) | par «clave = valor» de un elemento del mapa de OpenStreetMap |
| `power=line`, `power=minor_line`, `power=cable` | etiquetas de OpenStreetMap: línea aérea, línea aérea menor, cable aislado |

## Si algo falla

**Un supuesto que no dice hacia dónde va el error.** «La distancia se calcula de forma aproximada» no se puede comprobar ni tener en cuenta al leer el resultado. Lo completamos: hacia dónde desplaza la respuesta y qué exactamente.

**Una regla sin criterio de fallo.** «Lo comprobaremos a ojo» no es una regla mientras no se diga qué de lo visto cuenta como fallo. Completamos la última columna de la tabla.

**Un retoque silencioso de las reglas.** El resultado no gustó, y en `CHECKS.md` la regla se «retocó un poco». Un retoque sin anotación en el apartado de cambios convierte el examen en un ajuste a medida. Todo cambio se anota como una línea en «Changes to these rules», con fecha y motivo.

**Archivos en la carpeta de trabajo.** Si en VS Code está abierta `linereach_lena`, los archivos nuevos acabarán en la carpeta de trabajo. Miramos el título del panel **Explorer**: tiene que poner `LINEREACH`.

**`CHECKS.md` en la carpeta `docs`.** No se rompe nada, pero acordamos tenerlo en la raíz de la carpeta de la herramienta. Arrastramos el archivo con el ratón en **Explorer**.

## Sus datos

Relea los supuestos pensando en su territorio. Si el municipio es urbano, A4 pesa más: en las ciudades las líneas se entierran con más frecuencia. Si tiene muchas casas de veraneo, A5 separa más las viviendas de las personas. Si las carreteras se cierran a menudo en invierno, A6 subestima el tiempo más que en Lena. Ningún supuesto cambia por eso, pero en el informe sobre su municipio escriba cuáles son, en su caso, los más fuertes.

## Tres preguntas para pensar

1. ¿Para qué anotar en cada supuesto hacia qué lado desplaza la respuesta?

:::{dropdown} Respuesta
Para saber cómo leer el resultado. Si casi todas las simplificaciones subestiman el número de edificios junto a las líneas, nuestra cifra significa «por lo menos, tantos». Sin el sentido, el error no sirve de nada: solo se sabe que está en algún sitio.
:::

2. ¿Por qué el criterio de fallo se escribe antes del cálculo y no después?

:::{dropdown} Respuesta
Porque después del cálculo la respuesta ya se conoce, y el criterio se ajusta a ella sin querer: se eligen las comprobaciones que el resultado supera. Un criterio escrito de antemano y con fecha nos demuestra a nosotros y a los demás que la comprobación no se hizo a medida.
:::

3. ¿Qué hacer si una comprobación no se supera?

:::{dropdown} Respuesta
Anotarlo como un resultado del proyecto, no esconderlo. Después, buscar la causa: un error en el código, un supuesto más fuerte de lo que pensábamos o unos datos peores. Si después la regla cambia, el cambio se anota con fecha y motivo, y el resultado se muestra con las dos versiones de la regla.
:::

## Tres ejercicios

1. Hemos decidido tomar para cada edificio la línea más cercana de cualquier tensión, desde la de pueblo hasta la de 400 kV. Escríbalo como un supuesto más, con sus cuatro partes: qué simplificamos, por qué, hacia dónde desplaza la respuesta, qué comprobación lo detectará. No hace falta añadirlo al archivo `ASSUMPTIONS.md`: es un ejercicio.

:::{dropdown} Respuesta
Por ejemplo, así. **Qué:** la cercanía se calcula hasta la línea más cercana de cualquier tensión; la tensión no influye en el intervalo. **Por qué:** la tensión no está anotada en todas las líneas, y la diferencia entre los márgenes de la norma es menor que el error del mapa (A1, A3). **Hacia dónde desplaza:** un edificio junto a una línea de pueblo y otro junto a una de 400 kV, a la misma distancia, caen en el mismo intervalo, aunque las consecuencias de una avería son distintas para ellos; al número de edificios no le afecta, pero el significado del intervalo mezcla líneas distintas. **Comprobación:** ninguna regla de comprobación lo detecta. Por eso conviene guardar en los resultados la tensión de la línea más cercana, donde se conozca, para que quien lea el resultado pueda separar él mismo los edificios. Una buena respuesta no tiene por qué coincidir palabra por palabra, pero tiene las cuatro partes. En inglés, tal como escribimos en el archivo, este supuesto quedaría así:

```markdown
## The nearest line of any voltage counts

For each building the nearest line is taken, whatever its voltage. The voltage is not recorded for every line, and the difference between the regulatory distances is smaller than the positional error of the line data (A1, A3).

**Effect.** None on the number of buildings in each band. But a band mixes buildings near a village line with buildings near a 400 kV line, although the consequences of a failure are not the same.

**Check.** None of the rules can reveal this. The voltage of the nearest line is kept in the results where it is known, so that the buildings can be separated later.
```
:::

2. La tabla de abajo tiene un error de marcado: en la vista previa aparece como líneas con rayas. Encuéntrelo y corríjalo.

```markdown
| What we check | How |
| Distances | PNOA orthophoto |
| Totals | sums by sub-area |
```

:::{dropdown} Respuesta
Falta la segunda línea, el separador entre los títulos y los datos. La tabla en Markdown tiene que quedar así:

```markdown
| What we check | How |
|---|---|
| Distances | PNOA orthophoto |
| Totals | sums by sub-area |
```
:::

3. En el mapa, un edificio está a 22 metros de la línea, y la línea puede apartarse 5 metros de su posición real. ¿En qué intervalos puede estar el edificio en realidad?

:::{dropdown} Respuesta
La distancia real está entre 22 − 5 = 17 y 22 + 5 = 27 metros. Por tanto, el edificio puede estar en el segundo intervalo (de 10 a 25 metros) o en el tercero (de 25 a 50). Son justamente estos edificios, junto a los límites de los intervalos, los que describe el supuesto A3.
:::

## Notas y fuentes

1. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», entidad 0710L «Línea eléctrica», págs. 145–146. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf>
2. OpenStreetMap Wiki, Tag:power=cable (y los enlaces desde ahí a power=line y power=minor_line). <https://wiki.openstreetmap.org/wiki/Tag:power%3Dcable>
3. B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor, «The preregistration revolution», Proceedings of the National Academy of Sciences 115 (11), 2600–2606, 2018. <https://doi.org/10.1073/pnas.1708274114>
4. Real Decreto 223/2008, ITC-LAT 07: apartado 5.2, tabla 15, y apartado 5.12.2. BOE-A-2008-5269, texto consolidado. <https://www.boe.es/eli/es/rd/2008/02/15/223/con>
5. LineReach, supuestos (`docs/ASSUMPTIONS.md`) y reglas de comprobación (`CHECKS.md`), para cotejar. <https://github.com/ElviraGD-lab/linereach>
6. INE, Censos de Población y Viviendas 2021, nota de prensa del 30.06.2023 (versión inglesa): 47 400 798 habitantes y 26 623 708 viviendas a 1 de enero de 2021, es decir, 1,78 habitantes por vivienda. <https://www.ine.es/en/prensa/censo_2021_jun_en.pdf>
7. Instituto Geográfico Nacional, «Base Topográfica Nacional (BTN). Puntos de interés de la Base Topográfica Nacional (BTN-POI). Especificaciones», apartado 4.1 «Exactitud posicional»: 4.1.1, error medio cuadrático de 3 m; 4.1.2, error máximo de 5 m; ambos valores se miden en puntos claramente identificables. <https://www.ign.es/resources/docs/IGNCnig/BTN/ESPBTN.pdf> (consultado el 02.12.2026).
