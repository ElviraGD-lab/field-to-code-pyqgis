---
title: "Prólogo. Cuando se va la luz"
---

Antes de escribir código hay que entender el problema: qué pasa, a quién afecta y qué queremos calcular exactamente. Si no, es fácil hacer un cálculo correcto que responde a otra pregunta.

Por eso no empezamos por QGIS, sino por lo que pasa cuando se va la luz.

## Una avería que ocurre pocas veces


**28 de abril de 2025, 12:33.** Toda la España peninsular y Portugal se quedan sin electricidad [1].

Casi un año después, ENTSO-E, la asociación de los gestores europeos de redes de transporte, publicó su informe final. La avería no tuvo una sola causa: se juntaron varios factores, y todo empezó con una subida descontrolada de la tensión en la red, a la que siguió una cadena de desconexiones [1]. Ni un temporal, ni un incendio, ni un árbol caído: nada de eso tuvo que ver.

Una avería así es rara. Llegó con el cielo despejado y nos afectó a todos a la vez.

**Una avería corriente funciona de otra manera.** Llega con el mal tiempo, empieza en un sitio concreto y dura más. Nuestro trabajo trata de la avería corriente.

## Una avería corriente: Asturias, 2018


Ponemos uno al lado del otro dos partes de Asturias, una región del norte de España.

**Febrero de 2018.** Temporal de nieve. Por la mañana hay 10 000 personas sin electricidad en diez municipios [2]. El servicio de emergencias de la región asume la coordinación general para restablecer la luz y las comunicaciones allí donde han caído árboles y se han deslizado laderas [3].

En su comunicado hay una frase que para nosotros es la más importante. Las dos compañías eléctricas dicen lo mismo: lo más difícil no es reparar, sino llegar hasta la avería, porque lo impiden los árboles caídos, los argayos y los puertos y carreteras cerrados por la nieve [3].

**Octubre de 2018.** Nieve húmeda. Unos 15 000 hogares sin luz, sobre todo en el suroeste de la región; la nieve y los árboles caídos cortan una veintena de carreteras [4]. Y las compañías vuelven a dar la misma razón: la principal dificultad es llegar hasta la avería [5].

En los dos partes pasan dos cosas:

1. **El temporal rompe las líneas** y se va la luz.
2. **Los árboles y la nieve cortan las carreteras** y la ayuda no puede llegar.

**Así que en la montaña el peligro no es solo la avería, sino también cuánto se tarda en llegar hasta ella.**

## No es solo cosa de Asturias


¿Será algo local? Vamos a ver dos grandes borrascas en otros países.

1. **Reino Unido, noviembre de 2021, borrasca Arwen.** Más de un millón de clientes se quedaron sin electricidad. El regulador, Ofgem, estuvo seis meses analizando qué había fallado. Su conclusión sobre la causa: la mayoría de los daños en la red se debieron al viento fuerte y a los árboles y ramas que cayeron sobre las líneas. Casi 4000 hogares estuvieron más de una semana sin luz [6].
2. **Portugal, enero de 2026, borrasca Kristin.** En el peor momento, más de un millón de clientes sin electricidad y más de 6000 km de red dañados. Dos semanas después se había devuelto la luz a unos 970 000 clientes, pero unos 30 000 seguían esperando [7].

**Así que el cuadro es el mismo en todas partes: la borrasca, los árboles, las líneas y miles de hogares que esperan la ayuda más que nadie.**

## Qué peligro supone una línea para quien vive cerca


Aquí es fácil mezclar dos cosas distintas. Vamos a separarlas.

1. **El peligro de la propia línea.** Un conductor caído puede seguir en tensión. Después de la borrasca Kristin, la distribuidora E-REDES pidió expresamente a los vecinos que no se acercaran a las líneas caídas o dañadas y que avisaran de ellas [8]. Un conductor caído también puede prender fuego a lo que tiene debajo: una distribuidora estadounidense, al analizar el riesgo de incendio de su red, señala que la causa más frecuente de chispas son los conductores caídos, casi siempre después de tocar un árbol. La misma compañía añade que cuanto más tardan en llegar los bomberos, más tiempo tiene el fuego para extenderse [9]. Cuanto más cerca está una casa de la línea, mayor es este peligro.
2. **Quién se queda sin luz.** Esto no depende de la distancia a la línea. Lo decide el esquema de la red: quién está conectado después del punto de la avería. Una casa justo debajo de la línea puede seguir con luz y un pueblo a tres kilómetros quedarse a oscuras.

**Nosotros nos ocupamos de lo primero:** quién vive cerca de la línea y cuánto tarda en llegar la ayuda. Para lo segundo hace falta el esquema de la red, y no es público.

Y una aclaración más. Cuando se habla de casas junto a líneas de alta tensión, muchas veces se piensa en los campos electromagnéticos y la salud. Eso no lo tratamos aquí.

## Qué dice la norma y qué le falta


La norma española para líneas aéreas de alta tensión se llama ITC-LAT 07. Prohíbe construir edificios en la franja que queda bajo los conductores y junto a ella, y fija la anchura de esa franja [10].

La norma no dice nada sobre:

- dónde vive gente junto a las líneas que ya están construidas;
- cuántos minutos tarda en llegar la ayuda;
- qué tramo de línea hay que revisar primero.

**Ahí está la diferencia entre «cumplir la norma» y «saber dónde está el riesgo».** Una distribuidora que sabe dónde pasan sus líneas más cerca de las viviendas y adónde tarda más en llegar la ayuda puede empezar a trabajar por esos tramos.

## Qué vamos a construir


Buscamos una herramienta abierta que, para cualquier municipio, respondiera a la vez a dos preguntas: qué edificios residenciales están cerca de líneas eléctricas aéreas y cuánto tarda en llegar la ayuda hasta ellos. **No la encontramos.**

Así que la construimos nosotros: en QGIS y con Python. La herramienta se llama **LineReach**.

Recibe el límite del municipio y los datos abiertos de líneas, edificios y carreteras. Como resultado, devuelve:

- los edificios residenciales y la distancia de cada uno a la línea más cercana;
- cuántas viviendas hay en esos edificios;
- en cuántos minutos llegan los bomberos a cada edificio;
- los tramos de línea por los que conviene empezar la revisión;
- un mapa de dónde podemos fiarnos de los datos abiertos sobre las líneas y dónde tienen huecos.

Todavía no sabemos qué cifras vamos a obtener. Solo las conoceremos cuando escribamos el código y haga los cálculos.

**Lo que la herramienta no afirma:**

- que una casa esté cerca de una línea no es un incumplimiento de la norma, sino un sitio que conviene revisar;
- el tiempo de viaje lo calculamos con las carreteras despejadas; en un temporal de verdad será mayor;
- la herramienta no sabe quién se queda sin luz.

Trabajaremos con Lena como ejemplo: un municipio de montaña del sur de Asturias. El mismo camino se puede recorrer con cualquier municipio donde haya líneas, casas y carreteras. Donde haya que poner datos propios, lo indicaremos.

## Cómo vamos a aprender


Conocemos QGIS, pero nunca hemos escrito código. Por eso empezamos Python desde cero, dentro de QGIS, y aprendemos solo lo que necesita nuestra tarea.

Cada paso del proyecto es una lección:

1. primero decidimos qué queremos saber;
2. luego escribimos el código y repasamos cada línea;
3. después vemos qué ha salido y comprobamos si podemos fiarnos de ello.

También habrá errores. Sin ellos no hay aprendizaje ni trabajo de ingeniería.

**Este es el diario de un proyecto: cómo construir una herramienta desde cero y aprender por el camino justo lo que hace falta para ella.**

## Notas y fuentes


Todas las fuentes son abiertas y se consultaron el 29.11.2026.

1. ENTSO-E, «28 April 2025 Blackout» e informe final del grupo de expertos, 20.03.2026. <https://www.entsoe.eu/publications/blackout/28-april-2025-iberian-blackout/>
2. RTPA, «Unos 8.000 asturianos afectaos por cortes eléctricos y de telefonía», febrero de 2018. <https://www.rtpa.es/noticias-asturias-ast:Unos--8.000-asturianos-afectaos-por-cortes-electricos-y-de-telefonia_111517900706.html>
3. 112 Asturias, «El 112 Asturias coordinará las actuaciones para el restablecimiento del suministro eléctrico y telefónico», febrero de 2018. <https://www.112asturias.es/112-asturias-coordinara-actuaciones-para-restablecimiento-suministro-electrico-telefonico>
4. El Independiente, «El temporal deja en España apagones, cortes de vías y trenes interrumpidos», octubre de 2018. <https://www.elindependiente.com/?p=386542>
5. COPE, «El temporal y un tornado dejan a más de 50.000 personas sin luz», 29.10.2018. <https://www.cope.es/actualidad/espana/noticias/temporal-tornado-dejan-mas-50000-personas-sin-luz-20181029_283981>
6. Ofgem, «Ofgem publishes full report following six-month review into networks' response to Storm Arwen», 09.06.2022. <https://ofgem.gov.uk/publications/ofgem-publishes-full-report-following-six-month-review-networks-response-storm-arwen>
7. E-REDES, «Depression Kristin» y «Two weeks after Kristin Depression: 970,000 customers with power restored», 11.02.2026. <https://www.e-redes.pt/en/depression-kristin>
8. RTP, «Perto de 6.500 clientes da E-Redes ainda aguardam regresso da eletricidade», 19.02.2026. <https://www.rtp.pt/noticias/pais/perto-de-6500-clientes-da-e-redes-ainda-aguardam-regresso-da-eletricidade_n1720086>
9. Clatskanie People's Utility District, «Spatial analysis reduces wildfire risk for electric customers», publicado por Esri. <https://esri.com/en-us/lg/industry/electric-and-gas/stories/cpud-case-study>
10. Ministerio de Industria, Comercio y Turismo, «Guía Técnica de Aplicación: ITC-LAT 07», abril de 2019, revisión 2, apartado 5.12.2.
