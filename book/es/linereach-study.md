---
title: "Nuestro estudio"
---

Este libro no solo enseña a escribir código para QGIS. Junto con la herramienta hacemos un estudio científico de verdad: averiguamos si con mapas abiertos se puede contar con honradez cuántas viviendas hay junto a las líneas eléctricas aéreas. Todo lo que aprendemos en el libro hace falta para este estudio.

## De dónde ha salido

La idea es mía, de la autora del libro. Vivo en un pueblo de las montañas de Asturias. Cuando llega un temporal, veo cómo se va la luz, y sé lo que es esperar: sin calefacción, sin comunicaciones, a veces más de un día.

Veo también otra cosa. Asturias hace mucho por sus montañas: el asfalto llega casi a cada pueblo, en la región funcionan parques de bomberos, y el 112 lo coordina todo. Pero la montaña sigue siendo montaña. Una línea atraviesa el bosque, un árbol cae sobre los conductores, y el camino hasta la avería lo corta ese mismo árbol.

Soy topógrafa. Decidí aprender desde cero la geoingeniería actual para unir los mapas y la energía en beneficio de la gente, y dedicar a ello mi trabajo de ahora en adelante. Este libro es el diario de ese aprendizaje. Mi gran proyecto, Pajares, trata de dónde caen los árboles sobre las líneas durante los temporales, y está pensado para un año. Decidí empezar por una pregunta pequeña y clara: qué edificios están junto a las líneas y cuánto tarda en llegarles la ayuda.

## Por qué esta pregunta todavía no tiene respuesta

El esquema exacto de las líneas lo conocen las empresas a las que pertenecen. Hasta donde sabemos, esos datos son cerrados en la mayoría de los países, también en España: la red se considera importante para la seguridad. Ni un investigador, ni un municipio, ni un servicio de bomberos pueden verlos [1].

Quedan los mapas abiertos. Para Asturias hay tres: OpenStreetMap, la base nacional BTN y el mapa regional de 2003. En los trabajos que hemos encontrado, estos mapas casi siempre se han comprobado para las grandes líneas de transporte. Pero junto a las casas de los pueblos pasan otras líneas, las de distribución, y, hasta donde sabemos, casi nadie ha medido lo bien dibujadas que están [1].

De ahí que haya tan pocos trabajos así. Los datos cerrados no se pueden estudiar, y de los abiertos no se sabe cuánto fiarse.

## Qué significa «un estudio de verdad»

Lo que lo distingue de un ejercicio de aprendizaje no es la dificultad, sino las reglas. Nosotros tenemos cinco:

- **Una pregunta que todavía no tiene respuesta.** No hemos encontrado ningún trabajo que compare entre sí los mapas abiertos de estas líneas con una precisión de metros y muestre cómo cambia el número de viviendas junto a las líneas según el mapa que se elija [1]. De momento la búsqueda no ha sido sistemática (diciembre de 2026); la búsqueda sistemática la haremos antes del artículo.
- **El plan, escrito antes que los datos.** Qué comparamos, cómo calculamos y qué consideraremos una respuesta está decidido de antemano.
- **Primero nos comprobamos a nosotros mismos.** En Lena construimos la herramienta y aprendemos. La prueba será Cabrales: sus líneas, edificios y distancias no los hemos abierto, y la herramienta terminada tiene que pasar por allí sin un solo cambio; si hace falta alguno, lo anotaremos como un fallo de la comprobación.
- **Se publica cualquier resultado.** Tanto el que esperábamos como el que no.
- **El trabajo se puede repetir.** Los datos son abiertos, y cada paso está escrito en este libro.

## Cómo hemos dejado fijado el plan

Cuando los datos ya están delante, es fácil ajustar sin darse cuenta la conclusión a lo que uno quiere ver. Por eso el plan se inscribe en un registro abierto antes de empezar a calcular.

Registramos el plan el 7 de diciembre de 2026 en OSF, un sitio web abierto para planes científicos. El registro recibió una dirección permanente, y su fecha y su texto no se pueden cambiar a escondidas [1]. Si tenemos que apartarnos del plan, lo diremos con la fecha y el motivo.

Hay una cosa que conviene decir sin rodeos. Antes del registro, el 29 de noviembre de 2026, probamos una vez en Lena un borrador temprano del cálculo, para entender si respondía siquiera a la pregunta. En el registro está anotado [1]. Por eso Lena es para nosotros un sitio de aprendizaje, no una prueba.

## Qué preguntamos

Las preguntas son tres:

- Hasta qué punto coinciden entre sí los tres mapas abiertos: dónde están en ellos las líneas y qué longitud tienen.
- Hasta qué punto el número de viviendas a menos de 25 metros de una línea depende del mapa que se tome.
- Cuánto cambia ese número si las líneas se desplazan dentro de la precisión declarada de la BTN.

Y una hipótesis, que comprobaremos una sola vez, en los 78 municipios de Asturias. Donde es mayor la proporción de viviendas junto a las líneas, el 112 recibe más llamadas por cada mil viviendas por árboles sobre los conductores, conductores y apoyos caídos y cortes de luz.

## Qué no dirá el estudio

Habla de territorios, no de casas concretas. Las llamadas al 112 son llamadas, no daños comprobados. No reconstruimos el esquema de la red, no decimos quién se quedará sin luz y no hacemos una lista de sus puntos débiles. Los resultados de cada edificio se quedan en manos de quien ejecuta la herramienta.

El trabajo es independiente y voluntario. No tiene financiación y no se hace por encargo de nadie [1].

## Qué saldrá al final

- La herramienta abierta LineReach, que cualquiera puede instalar.
- Una respuesta medida: hasta qué punto se puede confiar en los mapas abiertos de líneas en zonas rurales de montaña.
- Resultados útiles para planificar los servicios de emergencia: los enviaremos al 112 Asturias [1].
- Este libro, con el que se puede repetir todo el camino.
- Un artículo científico con los resultados, sean cuales sean.

## Qué aprenderemos

Al final del libro no solo habremos hecho un complemento y aprendido PyQGIS. Habremos recorrido todo el camino de un estudio de verdad: plantear la pregunta, escribir el plan de antemano, comprobar nuestro método, decir con honradez dónde termina la respuesta y escribir sobre el resultado de forma que otro pueda comprobarlo.

## Cómo se llama en el libro

En adelante, en el libro, el estudio tiene un solo nombre: **LineReach study**. Donde aparezca este nombre, se habla de él: de las preguntas, del plan en OSF y de todo lo que hacemos para él.

## Notas y fuentes

1. LineReach study, registro en OSF: «Open power-line data and dwellings near overhead lines in Asturias: study protocol and analysis plan», el archivo registrado es la versión 0.2 (fecha en el archivo: 8 de diciembre de 2026; el registro en OSF lleva fecha de 7 de diciembre de 2026, hora UTC). <https://doi.org/10.17605/OSF.IO/2CF6X>
