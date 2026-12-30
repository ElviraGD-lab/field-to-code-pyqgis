---
title: "Del campo al código: PyQGIS desde cero"
site:
  hide_footer_links: true
---

**Construimos una herramienta de verdad para QGIS y, por el camino, aprendemos a programar desde cero.**

Este es el diario de un proyecto. Somos ingenieros de campo: conocemos los mapas y QGIS, pero nunca hemos escrito código. Tenemos un problema: saber qué edificios residenciales están cerca de líneas eléctricas aéreas y cuánto tarda en llegar la ayuda hasta ellos. No encontramos ninguna herramienta abierta que lo hiciera, así que construimos la nuestra. Se llama **LineReach**.

Paso a paso recorremos todo el camino: desde la pregunta «qué queremos calcular exactamente» hasta un plugin de QGIS que funciona para cualquier municipio. De Python y PyQGIS aprendemos justo lo que necesita esta tarea.

Quien hace el camino con nosotros consigue dos cosas al final:

- una herramienta que funciona, calculada para su propio territorio;
- la capacidad de dividir un problema en pasos, encontrar la herramienta adecuada y comprobar el resultado.

El libro se está escribiendo ahora: las lecciones nuevas van saliendo a medida que avanza el proyecto. El código de la herramienta es abierto: <https://github.com/ElviraGD-lab/linereach>

## Contenido

- [Prólogo. Los edificios junto a las líneas y el camino hasta ellos](00-prologue.md)
- [Nuestro estudio](linereach-study.md)
- [Cómo trabajar con este libro](how-to-work.md)
- [Qué construimos y para quién](01-1-what-we-build.md)
- [Cómo calculamos y cómo sabremos que podemos fiarnos del cálculo](01-2-how-we-count.md)
- [Instalamos QGIS 4.4 y encontramos Python dentro de él](02-1-install-qgis.md)
- [La carpeta de trabajo y el primer archivo con código](02-2-project-folder.md)
- [El pliego de condiciones en un archivo](02-3-spec-in-a-file.md)
- [Supuestos y reglas de comprobación](02-4-assumptions-and-checks.md)
- [El registro de datos y las licencias](02-5-data-register.md)
- [Los archivos de configuración](02-6-settings-files.md)
- [Calculamos el margen de la norma con nuestro propio código](03-1-strip-from-the-norm.md)
- [En OpenStreetMap la tensión está escrita como texto](03-2-voltage-as-text.md)
- [En qué intervalo cae un edificio](03-3-which-band.md)
- [No un edificio, sino cien](03-4-many-buildings.md)
- [Cuántos edificios hay en cada intervalo](03-5-band-counts.md)
- [Una función propia: una regla en un solo sitio](03-6-own-function.md)
- [Un módulo propio: el núcleo por un lado, la comprobación por otro](03-7-own-module.md)
- [La configuración desde un archivo: primero la aceptación, después el cálculo](03-8-settings-from-file.md)
- [Las cifras del prólogo, con nuestro propio código](03-9-prologue-numbers.md)
- [De qué están hechos los objetos de QGIS](03-10-qgis-objects.md)
- [La primera capa de un servicio web: los municipios de Asturias](04-1-first-web-layer.md)
- [Encontrar Lena entre 78](04-2-find-lena.md)
- [La superficie de Lena: la nuestra y la oficial](04-3-lena-area.md)
- [La zona con margen y el primer archivo de resultados](04-4-zones.md)
- [El código, con historial: git](04-5-git.md)
- [El historial en GitHub](04-6-github.md)
- [Las líneas de la BTN](05-1-lines-btn.md)
- [Las líneas de OpenStreetMap](05-2-lines-osm.md)
- [El tercer mapa: las líneas de IDEAS](05-3-lines-ideas.md)
- [¿Coinciden dos mapas?](05-4-two-maps.md)
- [Cálculo rápido: el índice espacial](05-5-spatial-index.md)
- [Tres mapas, seis direcciones](05-6-three-maps.md)
- [Las clases de tensión en dos mapas](05-7-voltage-classes.md)
- [Los edificios residenciales del catastro](05-8-residential-buildings.md)
- [Las parroquias y la comprobación de las sumas](05-9-parishes.md)
- [La distancia de la pared del edificio a la línea](06-1-distance.md)
- [Los intervalos de distancia y la tabla por parroquias](06-2-bands-table.md)
- [Los colores de los intervalos en el mapa](06-3-band-colours.md)
- [La hoja del diseño de impresión, el mapa en ella y el PDF](06-4-layout-pdf.md)
- [La leyenda, la escala y las atribuciones de las fuentes](06-5-legend-scale-credits.md)
- [La ortofoto y la muestra para comprobar las distancias](06-6-check-sample.md)
- [El resultado de la comprobación de distancias: la completitud de los mapas de líneas](06-7-check-result.md)
- [El mapa de completitud de las líneas y la versión 0.1](06-8-line-completeness.md)
- [El núcleo sin QGIS y las primeras pruebas](07-1-core-tests.md)
- [El módulo de la capa QGIS: cada función en su sitio](07-2-qgis-module.md)
- [El algoritmo de Processing: el cálculo con un solo botón](07-3-processing-algorithm.md)
- [El informe de ejecución: qué, con qué datos y con qué ajustes](07-4-run-report.md)
- [Un mismo código para QGIS 3.44 y 4.4](07-5-two-qgis-versions.md)
- [Las carreteras y los parques de bomberos](08-1-roads-fire-stations.md)
- [El grafo de carreteras y el tiempo más corto](08-2-road-graph.md)
- [De la carretera a la casa, y la comprobación del tiempo](08-3-building-times.md)
- [La urgencia: la clase de cada casa y los tramos de línea](09-1-urgency-sections.md)
- [La cuadrícula de zonas: ni una sola casa a la vista](10-1-grid-zones.md)
- [La herramienta se convierte en complemento](10-2-plugin.md)
- [Todos los resultados en una sola ejecución](10-3-all-results.md)
- [Las pruebas, solas en GitHub](11-1-tests-on-github.md)
- [¿Se le puede creer a la herramienta?](11-2-can-we-trust-the-tool.md)
- [Cabrales: la misma herramienta en un lugar nuevo](11-3-cabrales.md)
- [Cuánto depende la cifra del error del mapa](11-4-position-error.md)
