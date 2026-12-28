---
title: "La cuadrícula de zonas: ni una sola casa a la vista"
---

## Dónde lo dejamos

Cada edificio residencial de Lena tiene su distancia a la línea más cercana, su intervalo de distancia, su número de viviendas, su tiempo de llegada y su clase de urgencia, de 1 a 5. Todo esto está en la capa de urgencia de los edificios, `buildings_urgency`, del archivo `output/buildings.gpkg`: 4183 edificios. Las líneas están cortadas en tramos, y en cada tramo están anotadas las casas que tiene cerca.

Los dos resultados son para quienes actúan: los edificios los necesita el servicio de bomberos, y los tramos, la distribuidora. Los dos se quedan en manos de quien ejecuta la herramienta, porque detrás de cada fila de la capa hay una casa concreta. El municipio y los vecinos necesitan una tercera forma de la misma respuesta: dónde, en el territorio, hay casas cerca de las líneas y lejos de la ayuda, pero de manera que no se vea en ella ni una sola casa.

Los archivos de la lección. Hay cinco nombres nuevos:

| Archivo o capa | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach_lena/scripts/10_01_grid.py` | **script de la cuadrícula** | script nuevo: los edificios se cuentan por celdas de la cuadrícula |
| `output/grid.gpkg` | **archivo de la cuadrícula** | archivo de resultado nuevo |
| capa `grid_1km` del archivo de la cuadrícula | **capa de la cuadrícula** | cuadrados de 1 × 1 km, cada uno con su número de edificios, de viviendas y su clase más urgente |
| `output/grid_urgency.tif` | **ráster de urgencia** | el mismo resultado como imagen de píxeles: un píxel es una celda, y su valor, la clase |
| `output/grid_dwellings.tif` | **ráster de viviendas** | lo mismo, con el número de viviendas como valor |

Hoy modificamos cuatro archivos:

| Archivo | Qué cambia en él | Dónde, en la lección |
|---|---|---|
| núcleo `linereach/linereach_core.py` | dos líneas nuevas de comentario y dos funciones nuevas | pieza 2 |
| pruebas `linereach/tests/test_core.py` | una clase de pruebas nueva | pieza 2 |
| pliego de condiciones `linereach/docs/SPEC.md` | un paso nuevo del cálculo y la línea de la versión | apartado «Lo anotamos» |
| supuestos `linereach/docs/ASSUMPTIONS.md` | un supuesto nuevo, el A9, y la línea de la versión | apartado «Lo anotamos» |

## Dónde estamos en el proyecto

LineReach responde a la pregunta de qué casas están cerca de las líneas eléctricas aéreas y cuánto tarda en llegarles la ayuda. El pliego de condiciones de la herramienta tiene seis resultados [1]. Cuatro están listos: los edificios con su distancia, su tiempo y su clase; los tramos de línea; la tabla por partes del municipio; y el mapa de completitud de los datos de las líneas. También existe el sexto, el informe de ejecución, aunque de momento solo lo tiene el algoritmo de distancias. Hoy hacemos el cuarto por número: la cuadrícula de zonas de urgencia sin edificios sueltos. Según el plan de versiones, ese es el contenido de la versión 0.4 [1].

De los resultados sobre los edificios, este es el único pensado para publicarse entero; el mapa de completitud también está abierto a todos, pero solo contiene líneas. La tabla por parroquias ya la imprimimos, pero cada municipio tiene sus propias parroquias, y con ellas no se pueden comparar dos municipios. La cuadrícula es igual en todas partes.

Para LineReach study, la cuadrícula es un resultado exploratorio: en el plan registrado, entre los análisis exploratorios figuran las viviendas por parroquias y en la cuadrícula de 1 km, con las celdas de menos de cinco edificios ocultas [2]. Allí mismo está escrita la regla de publicación: hacia fuera van los totales por territorio, y no se muestra ningún valor de una celda detrás de la cual haya menos de cinco edificios [2].

## Qué queremos saber

Cuántos edificios residenciales y cuántas viviendas de Lena caen en cada kilómetro cuadrado, cuál es la clase más urgente de ese cuadrado y qué cuadrados no se pueden mostrar.

La idea de la lección:

```
buildings_urgency (EPSG:25830)                European 1 km grid (EPSG:3035)
4183 buildings: dwellings, urgency            cells counted from the origin of the CRS
        |                                              |
        |  a point on every building,                  |  core: grid_cell(x, y) -> the corner of the cell
        |  transformed to EPSG:3035                    |        cell_code(x0, y0) -> its name
        +----------------------+-----------------------+
                               v
        cells: corner -> [buildings, dwellings, most urgent class]
                               |
                               |  core: cells_to_hide -> cells with fewer than 5 buildings
                               v
        grid_1km: one square for every cell; a hidden cell has no numbers
                               |
                               |  gdal:rasterize, one pixel = one cell
                               v
        grid_urgency.tif, grid_dwellings.tif
```

El esquema se lee de arriba abajo. Arriba a la izquierda, lo que tenemos: los edificios con sus viviendas y su clase, en el sistema de coordenadas EPSG:25830. Arriba a la derecha, lo que todavía no tenemos: la cuadrícula. No está dada por un archivo, sino por una regla, y esa regla son dos pequeñas funciones del núcleo. En el centro se encuentran: de cada edificio tomamos un punto, lo pasamos al sistema de coordenadas de la cuadrícula y le preguntamos al núcleo en qué celda está. Sale un diccionario: la celda y sus tres números. Después, la regla de los números pequeños quita los números de las celdas con menos de cinco edificios. Con lo que queda construimos una capa de cuadrados, y a partir de ella, dos ráster.

Paso a paso:

1. **Qué cuadrícula.** La europea, de 1 km, y por qué precisamente esa.
2. **La celda de un punto.** La aritmética, dos funciones del núcleo y dos pruebas.
3. **Un edificio en su celda.** El punto en el edificio, el cambio de coordenadas y el código de la celda.
4. **El cuadrado y el ráster.** La geometría de una celda y un ráster de prueba con dos cuadrados.
5. **El script de la cuadrícula.** Todo junto, en seis partes.

## Datos de partida

No hay datos nuevos: trabajamos con lo que ya está calculado.

| Capa o archivo | Dónde | Qué contiene |
|---|---|---|
| `buildings_urgency` | `output/buildings.gpkg` | 4183 edificios residenciales: `numberOfDwellings`, `urgency` y otros campos; EPSG:25830; del catastro [5]; las clases se calcularon con las líneas de la BTN y de OpenStreetMap [6, 7] |
| `boundary` | `output/boundary.gpkg` | el límite de Lena, EPSG:25830 |

## Pieza 1. Qué cuadrícula

**Para qué una cuadrícula.** Un punto en el mapa es una casa. Mil puntos también son casas, y cada una se puede encontrar. Para mostrar dónde hay muchas casas cerca de las líneas sin mostrar ni una, hay que agrupar las casas en unidades más grandes. Las parroquias sirven mal para esto: una parroquia de Lena ocupa un valle con la villa, otra, una ladera con tres aldeas, y sus números son difíciles de comparar. Los cuadrados del mismo tamaño se comparan con honestidad: cada uno mide exactamente un kilómetro cuadrado.

**Qué cuadrícula tomar.** Dibujar una cuadrícula propia es fácil: empezar en una esquina del municipio e ir avanzando de kilómetro en kilómetro. Pero entonces el municipio vecino tendrá otra cuadrícula, y en el límite los cuadrados no encajarán. Por eso en Europa se acordó una sola cuadrícula para todos. Está descrita en la especificación INSPIRE y se llama `Grid_ETRS89-LAEA` [3]. Tiene tres reglas.

La primera es el sistema de coordenadas: ETRS89-LAEA, EPSG:3035. Es una proyección equivalente para toda Europa: un cuadrado de 1000 m de lado ocupa en ella un kilómetro cuadrado tanto en Asturias como en Finlandia. Nuestro sistema de trabajo, EPSG:25830, está definido para un huso, no para un continente.

La segunda es el origen: las celdas se cuentan desde el origen de coordenadas de este sistema, desde el punto x = 0, y = 0. Los bordes de las celdas de la cuadrícula kilométrica pasan por coordenadas múltiplos de 1000 m. No hay que elegir nada: la cuadrícula ya está tendida sobre el terreno, una para todos.

La tercera es el código de la celda. A una celda se le da el nombre de su esquina inferior izquierda: primero el tamaño, después la coordenada y de la esquina (northing) y luego la x (easting), las dos en kilómetros. La especificación da un ejemplo: `1kmN2599E4695` es una celda de 1 km cuya esquina inferior izquierda está en el punto y = 2 599 000 m, x = 4 695 000 m [3].

**Qué recibe cada celda.** Tres números: cuántos edificios residenciales tiene, cuántas viviendas hay en ellos y cuál es la clase más urgente entre esos edificios. La más urgente es la de número más bajo.

**Qué no recibe una celda.** Si una celda tiene menos de cinco edificios residenciales, no tiene ningún número. Es la misma regla de los números pequeños que en la tabla por parroquias: un número detrás del cual hay menos de cinco edificios está demasiado cerca de una casa concreta.

**En pocas palabras:** tomamos la cuadrícula europea de 1 km en EPSG:3035; una celda se nombra por su esquina inferior izquierda; cada celda tiene tres números, y con menos de cinco edificios, ninguno.

## Pieza 2. La celda de un punto

**La aritmética.** Supongamos que un punto tiene en EPSG:3035 las coordenadas x = 3 041 276,4 m e y = 2 356 918,7 m. Es un punto inventado, no una casa. ¿En qué celda está? El borde izquierdo de la celda es la coordenada múltiplo de 1000 más próxima por la izquierda. La da la división entera, que en Python se escribe con dos barras. Abrimos QGIS, el proyecto `linereach_lena.qgz` y la consola de Python (**Plugins → Python Console**).

```python
3041276.4 // 1000
```

```
3041.0
```

`//` divide y descarta la parte decimal: en 3 041 276,4 metros caben 3041 millares enteros. Volvemos a multiplicar por 1000 y quitamos el `.0` con la función `int`:

```python
int(3041276.4 // 1000) * 1000
```

```
3041000
```

El borde izquierdo de la celda es x = 3 041 000 m. Igual para y: 2 356 000 m. La esquina inferior izquierda de la celda es el punto (3041000, 2356000).

Esta regla no necesita mapa: entran dos números y salen dos números. Así que su sitio es el núcleo, Python normal con pruebas. Hacen falta dos funciones: una que, a partir de las coordenadas de un punto, devuelva la esquina de su celda, y otra que, a partir de la esquina, escriba el código de la celda.

**Cambios: el núcleo.** Abrimos en VS Code `linereach/linereach_core.py`. Hay dos cambios.

**El primero: el comentario de encima del código.**

*Para qué.* Arriba del núcleo está escrito de dónde sale cada regla. La fuente de la cuadrícula es la especificación INSPIRE.

*Dónde.* El comentario son las líneas que empiezan por almohadilla `#` al principio del archivo, debajo de las líneas `import`. Termina con dos líneas sobre la urgencia. Ponemos el cursor al final de la última de ellas, pulsamos **Enter** y escribimos dos líneas nuevas.

Antes, el final del comentario:

```python
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
```

Después:

```python
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
# Grid: the European 1 km grid, Grid_ETRS89-LAEA (INSPIRE D2.8.I.2, section 5.2.1): its cells are counted
# from the origin of EPSG:3035, and a cell is named by its lower-left corner, northing first.
```

Debajo del comentario, como antes, quedan dos líneas vacías y la línea `@dataclass`.

**El segundo: dos funciones nuevas.**

*Dónde.* Entre las funciones `urgency_class` y `band_for_distance`. Buscamos la línea que empieza por `def band_for_distance` (búsqueda: **Cmd+F** en macOS, **Ctrl+F** en Windows y Linux). Ponemos el cursor al principio de esa línea y pegamos delante el bloque de abajo. No cambiamos ninguna de las líneas antiguas.

```python
def grid_cell(x: float, y: float, cell_m: int = 1000) -> tuple[int, int]:
    """Lower-left corner, in metres, of the grid cell that holds the point (x, y).

    The cells are counted from the origin of the CRS of the grid.
    A cell includes its left and lower edges and excludes its right and upper ones.
    """
    return (int(x // cell_m) * cell_m, int(y // cell_m) * cell_m)


def cell_code(x0: int, y0: int) -> str:
    """Code of a 1 km cell of the European grid from its lower-left corner in EPSG:3035.

    Written as INSPIRE writes it: the size, then the northing and the easting in kilometres.
    """
    return f"1kmN{y0 // 1000}E{x0 // 1000}"
```

Entre el bloque pegado y la línea `def band_for_distance` quedan dos líneas vacías. El orden de las funciones en esta parte del archivo es ahora: `urgency_class`, `grid_cell`, `cell_code`, `band_for_distance`. Entre dos funciones vecinas hay exactamente dos líneas vacías. Guardamos (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux).

| Línea | Qué hace |
|---|---|
| `def grid_cell(x: float, y: float, cell_m: int = 1000) -> tuple[int, int]:` | entran las coordenadas del punto y el tamaño de la celda en metros; si no se da el tamaño, es 1000; sale una pareja de números enteros |
| `int(x // cell_m) * cell_m` | lo que acabamos de hacer en la consola: cuántas celdas enteras caben hasta el punto, multiplicado por el tamaño de la celda |
| `def cell_code(x0: int, y0: int) -> str:` | entra la esquina de la celda y sale un texto |
| `f"1kmN{y0 // 1000}E{x0 // 1000}"` | el código según la regla de INSPIRE: `1km`, la letra `N` y los kilómetros en y, la letra `E` y los kilómetros en x |

En la descripción de `grid_cell` se dice qué bordes pertenecen a la celda: el izquierdo y el inferior sí, el derecho y el superior no. Es la misma regla que en los intervalos de distancia: un punto justo en el borde cae en una celda, no en dos ni en ninguna. La función `cell_code` está escrita solo para la cuadrícula kilométrica, y su código empieza por `1km`; para celdas de otro tamaño el código se escribe de otra forma, y no nos hace falta.

**Cambio: las pruebas.** Abrimos `linereach/tests/test_core.py`.

*Para qué.* Cada regla del núcleo tiene su prueba: un caso calculado a mano y la respuesta de la función.

*Dónde.* Al final del archivo, antes de la línea `if __name__ == "__main__":`. Ponemos el cursor al principio de esa línea y pegamos delante el bloque de abajo. Entre el bloque y la línea `if __name__` quedan dos líneas vacías. El resto del archivo no lo tocamos.

```python
class TestGrid(unittest.TestCase):

    def test_grid_cell(self):
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9), (2913000, 2385000))
        self.assertEqual(core.grid_cell(2913000.0, 2386000.0), (2913000, 2386000))   # on the corner: this cell, not the one before
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9, 100), (2913200, 2385900))

    def test_cell_code(self):
        self.assertEqual(core.cell_code(4695000, 2599000), "1kmN2599E4695")           # the example of the INSPIRE specification
```

Las respuestas esperadas están calculadas a mano. El punto con x = 2 913 250,0 e y = 2 385 999,9 está en la celda de esquina (2913000, 2385000): en y le faltaron diez centímetros para la siguiente. Un punto justo en la esquina (2913000, 2386000) pertenece a la celda que empieza en esa esquina. El mismo primer punto, en una cuadrícula de 100 m, está en la celda (2913200, 2385900). Y el código de la celda con esquina x = 4 695 000, y = 2 599 000 es el ejemplo de la especificación INSPIRE, `1kmN2599E4695` [3]: la prueba coteja nuestra función con el documento.

Guardamos y lanzamos las pruebas en el terminal de VS Code, desde la carpeta `linereach`:

```bash
"/Applications/QGIS-final-4_4_0.app/Contents/MacOS/python" -m unittest discover -s tests -v
```

```
test_band_boundaries (test_core.TestDistanceBands.test_band_boundaries) ... ok
test_bands_file (test_core.TestDistanceBands.test_bands_file) ... ok
test_count_by_band (test_core.TestDistanceBands.test_count_by_band) ... ok
test_negative_distance_has_no_band (test_core.TestDistanceBands.test_negative_distance_has_no_band) ... ok
test_cell_code (test_core.TestGrid.test_cell_code) ... ok
test_grid_cell (test_core.TestGrid.test_grid_cell) ... ok
test_one_small_cell_in_a_two_by_two_table (test_core.TestTableAndTime.test_one_small_cell_in_a_two_by_two_table) ... ok
test_road_speed (test_core.TestTableAndTime.test_road_speed) ... ok
test_segment_minutes (test_core.TestTableAndTime.test_segment_minutes) ... ok
test_speeds_file (test_core.TestTableAndTime.test_speeds_file) ... ok
test_urgency_class (test_core.TestUrgency.test_urgency_class) ... ok
test_urgency_file (test_core.TestUrgency.test_urgency_file) ... ok
test_class_of_tag (test_core.TestVoltage.test_class_of_tag) ... ok
test_tag_that_is_not_a_number (test_core.TestVoltage.test_tag_that_is_not_a_number) ... ok
test_two_circuits_take_the_highest (test_core.TestVoltage.test_two_circuits_take_the_highest) ... ok
test_voltage_classes (test_core.TestVoltage.test_voltage_classes) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.001s

OK
```

Dieciséis pruebas, todas superadas. La ruta de la orden es la del Python de QGIS en macOS. En Windows y Linux, las pruebas se lanzan con el Python con el que está instalado QGIS; en nuestro ordenador no lo hemos comprobado.

El núcleo ha cambiado, y QGIS ya lo habíamos abierto y habíamos calculado en la consola. En esta sesión de QGIS el núcleo todavía no se ha cargado, así que no hace falta reiniciar: la primera línea `import` leerá el archivo nuevo. Si el núcleo ya se cargó en esta sesión, hay que cerrar QGIS y volver a abrirlo.

**En pocas palabras:** `grid_cell` devuelve, a partir de las coordenadas de un punto, la esquina inferior izquierda de su celda, y `cell_code` escribe el código de la celda a partir de la esquina; dos pruebas nuevas, 16 en total.

## Pieza 3. Un edificio en su celda

Volvemos a la consola de QGIS. Comprobamos que las capas necesarias están en el proyecto:

```python
project = QgsProject.instance()
```

```python
[name for name in ["buildings_urgency", "boundary"] if not project.mapLayersByName(name)]
```

```
[]
```

Lista vacía: las dos capas están en su sitio. Si en la lista aparece un nombre, esa capa no está en el proyecto: la capa de urgencia de los edificios la añade el script de urgencia, y el límite, el script de zonas.

Conectamos el núcleo. Añadimos la carpeta de la herramienta a la lista donde Python busca los módulos:

```python
tool_folder = Path(project.homePath()).parent / "linereach"
```

```python
sys.path.append(str(tool_folder))
```

```python
import linereach_core as core
```

```python
core.grid_cell(3041276.4, 2356918.7)
```

```
(3041000, 2356000)
```

```python
core.cell_code(3041000, 2356000)
```

```
'1kmN2356E3041'
```

El punto inventado está en la celda `1kmN2356E3041`: los mismos números que obtuvimos con la división.

**De un sistema de coordenadas a otro.** Los edificios están en EPSG:25830, y la cuadrícula, en EPSG:3035. Las coordenadas de un mismo punto en uno y otro son distintas, y el objeto que sabe pasar unas a otras es `QgsCoordinateTransform`. Necesita tres cosas: desde dónde, hacia dónde y el proyecto. Lo probamos con un punto que sí se puede mostrar: el centro del municipio.

```python
boundary = project.mapLayersByName("boundary")[0]
```

```python
round(next(boundary.getFeatures()).geometry().area() / 1000000)
```

```
318
```

La superficie de Lena es de 318 kilómetros cuadrados; esta cifra nos servirá cuando leamos el resultado.

```python
to_grid = QgsCoordinateTransform(boundary.crs(), QgsCoordinateReferenceSystem("EPSG:3035"), project)
```

```python
centre = next(boundary.getFeatures()).geometry().centroid()
```

```python
centre.asPoint().toString(0)
```

```
'270274,4772817'
```

El centro de Lena en EPSG:25830: x de unos 270 km, y de unos 4773 km. Ahora lo transformamos:

```python
centre.transform(to_grid)
```

```
<GeometryOperationResult.Success: 0>
```

```python
centre.asPoint().toString(0)
```

```
'3039548,2354096'
```

`transform` cambia la propia geometría y responde si lo ha conseguido: `Success`. El mismo punto en EPSG:3035 tiene x de unos 3040 km e y de unos 2354 km. Los números son otros porque el origen es otro: en EPSG:3035 está desplazado muy al suroeste de Europa, para que en todo el continente las coordenadas sean positivas [4].

```python
x0, y0 = core.grid_cell(centre.asPoint().x(), centre.asPoint().y())
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2354E3039'
```

El centro del municipio está en la celda `1kmN2354E3039`. La escritura `x0, y0 = ...` reparte la pareja que devuelve la función en dos nombres a la vez.

| Línea | Qué hace |
|---|---|
| `QgsCoordinateTransform(desde, hacia, project)` | Qgs (QGIS) + Coordinate + Transform: el paso de coordenadas de un sistema a otro |
| `QgsCoordinateReferenceSystem("EPSG:3035")` | el objeto del sistema de coordenadas a partir de su código |
| `.geometry().centroid()` | el centroide de la geometría, un punto |
| `centre.transform(to_grid)` | transformar la geometría; cambia la propia `centre` |
| `centre.asPoint().x()` | la coordenada x del punto |

**Ahora, un edificio.** La geometría de un edificio es un polígono, y la celda tiene que ser una sola. Por eso del edificio tomamos un solo punto. El centroide no sirve: en una casa en forma de L puede caer en el patio, al otro lado de una pared. Tomamos el **punto en la superficie**, un punto que con seguridad está dentro del polígono. Lo da el método `pointOnSurface()`.

```python
buildings = project.mapLayersByName("buildings_urgency")[0]
```

```python
buildings.crs().authid() == boundary.crs().authid()
```

```
True
```

Los edificios y el límite están en el mismo sistema de coordenadas, así que la transformación `to_grid` sirve también para los edificios.

```python
building = next(buildings.getFeatures())
```

```python
point = building.geometry().pointOnSurface()
```

```python
point.transform(to_grid)
```

```
<GeometryOperationResult.Success: 0>
```

```python
x0, y0 = core.grid_cell(point.asPoint().x(), point.asPoint().y())
```

```python
core.cell_code(x0, y0)
```

```
'1kmN2351E3043'
```

El primer edificio de la capa está en la celda `1kmN2351E3043`. Las coordenadas del propio punto no las imprimimos: con ellas el edificio se encuentra con una precisión de un metro, mientras que el código de la celda solo dice en qué kilómetro cuadrado está.

**En pocas palabras:** del edificio tomamos el punto en la superficie, lo pasamos a EPSG:3035 y le preguntamos la celda al núcleo.

## Pieza 4. El cuadrado y el ráster

**El cuadrado de una celda.** Una celda tiene una esquina y un tamaño, pero la capa necesita una geometría. El rectángulo a partir de dos esquinas opuestas lo construye `QgsRectangle`, y la geometría a partir de él la hace `QgsGeometry.fromRect`. Construimos el cuadrado de la celda de nuestro edificio:

```python
square = QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + 1000, y0 + 1000))
```

```python
square.area() / 1000000, square.contains(point)
```

```
(1.0, True)
```

La superficie del cuadrado es exactamente un kilómetro cuadrado, y el punto del edificio está dentro. `contains` es la pregunta «¿contiene?»: la geometría de la izquierda contiene la geometría entre paréntesis.

**Vectorial y ráster.** La capa de cuadrados es vectorial: cada objeto tiene geometría y campos. El mismo resultado se puede escribir como **ráster**, una tabla de píxeles, como una fotografía. Un ráster no tiene objetos ni campos: tiene un ancho y un alto en píxeles, un tamaño de píxel sobre el terreno y un número en cada píxel. Si el píxel se hace del tamaño de la celda, un píxel será una celda. El ráster de la cuadrícula es cómodo de publicar: es un archivo pequeño en formato GeoTIFF, lo abre cualquier programa de mapas y, por construcción, no contiene nada más que números por cuadrados.

El ráster a partir de una capa vectorial lo hace el algoritmo `gdal:rasterize`: «quema» en los píxeles el valor del campo de los objetos que los cubren. Lo probamos con dos cuadrados inventados, con los números 3 y 5, separados por una celda vacía.

```python
trial = QgsVectorLayer("Polygon?crs=EPSG:3035&field=value:integer", "trial", "memory")
```

```python
features = []
```

```python
for x, value in [(3030000, 3), (3032000, 5)]:
    feature = QgsFeature(trial.fields())
    feature.setGeometry(QgsGeometry.fromRect(QgsRectangle(x, 2346000, x + 1000, 2347000)))
    feature.setAttributes([value])
    features.append(feature)

```

Después de la última línea del bucle pulsamos **Enter** otra vez, en la línea vacía.

```python
added = trial.dataProvider().addFeatures(features)
```

```python
trial.updateExtents()
```

```python
trial.featureCount(), trial.extent().toString(0)
```

```
(2, '3030000,2346000 : 3033000,2347000')
```

Una capa en memoria con dos cuadrados. Su extensión es de tres kilómetros de ancho y uno de alto.

| Línea | Qué hace |
|---|---|
| `"Polygon?crs=EPSG:3035&field=value:integer"` | una capa en memoria: polígonos, el sistema de coordenadas y un campo entero, `value` |
| `QgsFeature(trial.fields())` | un objeto nuevo vacío con los campos de la capa |
| `feature.setGeometry(...)` | su geometría es un cuadrado |
| `feature.setAttributes([value])` | los valores de sus campos, en una lista, en el orden de los campos |
| `added = trial.dataProvider().addFeatures(features)` | escribir los objetos en la capa; la respuesta del método la guardamos en el nombre `added` para que la consola no la imprima |
| `trial.updateExtents()` | recalcular la extensión de la capa después de añadir objetos |

Ahora, el ráster:

```python
trial_file = Path(project.homePath()) / "output" / "trial.tif"
```

```python
result = processing.run("gdal:rasterize", {"INPUT": trial, "FIELD": "value", "UNITS": 1, "WIDTH": 1000, "HEIGHT": 1000, "EXTENT": "3030000,3033000,2346000,2347000 [EPSG:3035]", "NODATA": -1, "INIT": -1, "OUTPUT": str(trial_file)})
```

```python
raster = QgsRasterLayer(str(trial_file), "trial")
```

```python
raster.width(), raster.height(), raster.rasterUnitsPerPixelX()
```

```
(3, 1, 1000.0)
```

Tres píxeles de ancho, uno de alto, y un píxel de 1000 m. ¿Qué hay en los píxeles? Preguntamos el valor en el centro de cada uno:

```python
[raster.dataProvider().sample(QgsPointXY(x, 2346500), 1) for x in [3030500, 3031500, 3032500]]
```

```
[(3.0, True), (nan, False), (5.0, True)]
```

En el primer píxel hay un 3, y en el tercero, un 5: los números de los cuadrados. En el del medio no hay número: `nan` y `False`. Encima de él no había ningún cuadrado, y el ráster dice honestamente «sin datos».

| Parámetro | Qué significa |
|---|---|
| `"INPUT"`, `"FIELD"` | la capa y el campo cuyo valor se escribe en los píxeles |
| `"UNITS": 1`, `"WIDTH": 1000`, `"HEIGHT": 1000` | el tamaño del píxel se da en unidades del sistema de coordenadas: 1000 por 1000 m |
| `"EXTENT"` | la extensión del ráster: `xmin,xmax,ymin,ymax` y, entre corchetes, el sistema de coordenadas; fija por dónde pasan los bordes de los píxeles |
| `"INIT": -1` | el número con el que se rellena el ráster antes de quemar |
| `"NODATA": -1` | ese número se declara valor «sin datos» |
| `"OUTPUT"` | el archivo GeoTIFF |

`INIT` y `NODATA` trabajan en pareja [9]. Primero, todo el ráster se rellena con −1. Después, los cuadrados queman sus valores. Donde no había cuadrados queda −1, y como −1 está declarado valor «sin datos», el programa muestra ese píxel vacío. Se ha elegido −1 porque ni la clase ni el número de viviendas son nunca negativos.

`sample` responde con una pareja: el valor y la indicación de si existe. El `1` entre paréntesis es el número de banda del ráster; nuestro ráster tiene una sola banda.

Un resumen de todo el ráster lo da `bandStatistics`:

```python
stats = raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.sum
```

```
(2, 8.0)
```

Hay dos píxeles con datos, y la suma de sus valores es 8: 3 + 5. El píxel vacío no cuenta. Con estos dos números comprobaremos después los ráster de verdad.

El archivo `trial.tif` es de prueba, no es un resultado; se puede borrar de la carpeta `output`.

**En pocas palabras:** el cuadrado de una celda es `QgsGeometry.fromRect(QgsRectangle(...))`; `gdal:rasterize` hace con los cuadrados un ráster en el que un píxel es una celda, y un píxel sin cuadrado es «sin datos».

## Pieza 5. El script de la cuadrícula

Todo lo que forma el script ya lo hemos hecho a mano: la celda de un punto, el cambio de coordenadas, el punto en el edificio, el cuadrado y el ráster. El contador «celda → números» funciona igual que el contador de los tramos de línea del script de urgencia, y la regla de los números pequeños es la misma función del núcleo, `cells_to_hide`, por la que pasan la tabla por parroquias y los totales por clase. Escribimos el script en seis partes y lo ejecutamos una sola vez, al final.

Creamos en VS Code, en la carpeta `linereach_lena/scripts`, el archivo `10_01_grid.py`. Escribimos las partes una debajo de otra; entre parte y parte, una línea vacía.

### Parte 1. Cabecera, ajustes y datos

```python
# Grid of zones with no individual buildings: output 4 of the tool.
# Every residential building is counted in the cell of the European 1 km grid (Grid_ETRS89-LAEA, EPSG:3035)
# that holds its point on surface. A cell gets its buildings, its dwellings and its most urgent class.
# A cell with fewer than 5 residential buildings carries no numbers.
# Saved to output/grid.gpkg (layer grid_1km) and to two rasters with one pixel for every cell:
# output/grid_urgency.tif and output/grid_dwellings.tif.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the layer buildings_urgency in the project.
# Data: Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21;
# BTN 2026 CC-BY 4.0 ign.es; © OpenStreetMap contributors, openstreetmap.org/copyright

from pathlib import Path

import processing
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsGeometry,
                       QgsProject, QgsRasterLayer, QgsRectangle, QgsVectorLayer)

import linereach_core as core

# Take the data
cell_m = 1000                            # size of a grid cell, metres: the European 1 km grid
grid_crs = "EPSG:3035"                   # ETRS89-LAEA Europe, the CRS of the European grid
min_buildings = 5                        # fewer residential buildings than this: the cell carries no numbers
no_data = -1                             # value of a pixel with no number

project = QgsProject.instance()
home = Path(project.homePath())
grid_file = home / "output" / "grid.gpkg"
```

| Línea | Qué hace |
|---|---|
| `from qgis.core import (...)` | una lista larga de nombres entre paréntesis se puede continuar en la línea siguiente |
| `import linereach_core as core` | el núcleo; en la carpeta `scripts` está el archivo puntero al núcleo de la carpeta de la herramienta |
| `cell_m = 1000`, `grid_crs = "EPSG:3035"` | el tamaño de la celda y el sistema de coordenadas de la cuadrícula europea |
| `min_buildings = 5` | el umbral de los números pequeños del pliego de condiciones |
| `no_data = -1` | el número «sin datos» de los ráster |
| `grid_file` | el archivo de resultado |

Con sus datos, en esta parte no cambia nada mientras el municipio esté en Europa: la cuadrícula es una para todos.

### Parte 2. Comprobamos la entrada

```python
# Check the input
found = project.mapLayersByName("buildings_urgency")
if not found:
    raise ValueError("the project has no layer buildings_urgency: run the urgency script first")
buildings = found[0]
to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), project)
```

La capa de urgencia de los edificios tiene que estar en el proyecto; si no está, el script se detiene y dice qué hay que ejecutar. La última línea prepara el paso de coordenadas del sistema de la capa de edificios al sistema de la cuadrícula. El sistema de los edificios puede ser cualquiera: la transformación lo toma de la propia capa.

### Parte 3. Contamos los edificios por celdas

```python
# Calculate: every building counted in its cell
cells = {}                               # lower-left corner of the cell -> [buildings, dwellings, most urgent class]
for building in buildings.getFeatures():
    point = building.geometry().pointOnSurface()
    point.transform(to_grid)
    cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)
    row = cells.setdefault(cell, [0, 0, 5])
    row[0] += 1
    row[1] += building["numberOfDwellings"]
    row[2] = min(row[2], building["urgency"])

# Calculate: the cells that carry no numbers
hidden = core.cells_to_hide({("all", cell): cells[cell][:2] for cell in cells}, ["all"], sorted(cells), min_buildings)
```

Una sola pasada por todos los edificios.

| Línea | Qué hace |
|---|---|
| `point = building.geometry().pointOnSurface()` | el punto en el edificio |
| `point.transform(to_grid)` | el mismo punto en EPSG:3035 |
| `cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)` | la esquina de la celda en la que está el punto |
| `row = cells.setdefault(cell, [0, 0, 5])` | el contador de esa celda: edificios, viviendas y clase más urgente; si la celda todavía no está en el diccionario, primero se pone un contador vacío con la clase 5, la menos urgente |
| `row[0] += 1`, `row[1] += ...` | un edificio más y sus viviendas |
| `row[2] = min(row[2], building["urgency"])` | la clase más urgente es el número más bajo |

En la consola probamos `point.transform(to_grid)` y vimos la respuesta `Success`. En el script, la misma línea no imprime nada: la consola muestra la respuesta de cada línea que se escribe en ella, y el script solo imprime lo que se le manda con `print`.

Después, la regla de los números pequeños:

| Línea | Qué hace |
|---|---|
| `{("all", cell): cells[cell][:2] for cell in cells}` | la tabla para la regla: una fila, `all`, y las celdas como columnas; en cada casilla, los dos primeros números del contador, los edificios y las viviendas. `[:2]` es un corte: los dos primeros elementos de la lista |
| `core.cells_to_hide(..., ["all"], sorted(cells), min_buildings)` | la función del núcleo responde qué casillas no se pueden mostrar |

La función oculta las celdas con menos de cinco edificios. Si hay una sola celda así, la función oculta también una segunda, la celda mostrada con menos edificios: si no, el número de la única celda oculta se sacaría restando del total.

Con sus datos, en esta parte no cambia nada.

### Parte 4. Construimos la capa de la cuadrícula

```python
# Calculate: the grid layer, one square for every cell with buildings
grid = QgsVectorLayer(f"Polygon?crs={grid_crs}&field=cell:string(20)&field=buildings:integer"
                      "&field=dwellings:integer&field=urgency:integer", "grid_1km", "memory")
squares = []
for (x0, y0), row in sorted(cells.items()):
    square = QgsFeature(grid.fields())
    square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))
    if ("all", (x0, y0)) in hidden:
        square.setAttributes([core.cell_code(x0, y0), None, None, None])
    else:
        square.setAttributes([core.cell_code(x0, y0)] + row)
    squares.append(square)
grid.dataProvider().addFeatures(squares)
grid.updateExtents()
```

Una capa en memoria con cuatro campos: el código de la celda y tres números. Para cada celda del diccionario, un cuadrado.

| Línea | Qué hace |
|---|---|
| `"...&field=cell:string(20)&field=buildings:integer" "&field=dwellings:integer..."` | la descripción de la capa está partida en dos trozos entre comillas; Python une dos cadenas vecinas en una |
| `for (x0, y0), row in sorted(cells.items()):` | el recorrido por las parejas «esquina, contador» en el orden de las esquinas; la esquina se reparte enseguida en `x0` e `y0` |
| `square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))` | el cuadrado de la celda |
| `if ("all", (x0, y0)) in hidden:` | la celda está oculta: en los campos va solo el código, y los tres números quedan vacíos (`None`) |
| `square.setAttributes([core.cell_code(x0, y0)] + row)` | si no, el código y los tres números del contador; `+` une dos listas |
| `grid.dataProvider().addFeatures(squares)`, `grid.updateExtents()` | escribir los cuadrados en la capa y recalcular su extensión |

Una celda oculta se queda en la capa como un cuadrado sin números. Así se ve que en ese cuadrado hay casas, pero la capa no dice cuántas ni de qué clase.

### Parte 5. Comprobamos el resultado e imprimimos los totales

```python
# Check the result
shown = [square for square in grid.getFeatures() if square["buildings"] is not None]
if sum(row[0] for row in cells.values()) != buildings.featureCount():
    raise ValueError("the buildings of the cells do not add up to the buildings of the layer")
if any(square["buildings"] < min_buildings for square in shown):
    raise ValueError(f"a shown cell has fewer than {min_buildings} buildings")
print(f"grid_1km: {grid.featureCount()} cells with residential buildings; shown: {len(shown)}, "
      f"with no numbers: {grid.featureCount() - len(shown)}")
print(f"  buildings in the shown cells: {sum(square['buildings'] for square in shown)} of {buildings.featureCount()}; "
      f"dwellings: {sum(square['dwellings'] for square in shown)} of {sum(row[1] for row in cells.values())}")
for urgency_class in sorted({square["urgency"] for square in shown}):
    print(f"  most urgent class {urgency_class}: {sum(1 for square in shown if square['urgency'] == urgency_class)} cells")
```

| Línea | Qué hace |
|---|---|
| `shown = [square for square in grid.getFeatures() if square["buildings"] is not None]` | las celdas que tienen números |
| la primera parada | los edificios de todas las celdas tienen que sumar todos los edificios de la capa: ninguno perdido ni contado dos veces |
| la segunda parada | entre las celdas mostradas no puede haber ninguna con un número de edificios menor que el umbral |
| tres `print` | cuántas celdas tienen edificios residenciales, cuántas se muestran y cuántas no tienen números; cuántos edificios y viviendas hay en las mostradas; cuántas celdas mostradas hay de cada clase |

### Parte 6. Guardamos

```python
# Save
processing.run("native:package", {"LAYERS": [grid], "OUTPUT": str(grid_file), "OVERWRITE": False})
print(f"saved: {grid_file.name}, layer {grid.name()}")
extent = grid.extent()
frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_crs}]"
with_numbers = processing.run("native:extractbyexpression", {
    "INPUT": grid, "EXPRESSION": '"buildings" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
for field in ["urgency", "dwellings"]:
    raster_file = home / "output" / f"grid_{field}.tif"
    processing.run("gdal:rasterize", {
        "INPUT": with_numbers, "FIELD": field, "UNITS": 1, "WIDTH": cell_m, "HEIGHT": cell_m,   # 1: the size of a pixel in metres
        "EXTENT": frame, "NODATA": no_data, "INIT": no_data, "OUTPUT": str(raster_file)})
    raster = QgsRasterLayer(str(raster_file), f"grid_{field}")
    if not raster.isValid():
        raise ValueError(f"the raster did not open from {raster_file.name}")
    print(f"saved: {raster_file.name}, {raster.width()} x {raster.height()} pixels of {raster.rasterUnitsPerPixelX():.0f} m, {raster.crs().authid()}")
if project.mapLayersByName(grid.name()):
    print(f"the project already has the layer {grid.name()}: nothing to add")
else:
    saved_layer = QgsVectorLayer(f"{grid_file}|layername={grid.name()}", grid.name(), "ogr")
    if not saved_layer.isValid():
        raise ValueError(f"the layer {grid.name()} did not open from {grid_file.name}")
    project.addMapLayer(saved_layer)
    print(f"added to the project: {grid.name()}, {saved_layer.featureCount()} features, {saved_layer.crs().authid()}")
```

Primero, la capa de la cuadrícula se escribe en el archivo de la cuadrícula. Después, los ráster.

| Línea | Qué hace |
|---|---|
| `frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_crs}]"` | la extensión de todas las celdas en la forma que espera el algoritmo: cuatro números y el sistema de coordenadas |
| `native:extractbyexpression` con la expresión `"buildings" IS NOT NULL` | una capa solo con las celdas que tienen números: las celdas ocultas no van al ráster y se quedan en él como píxeles vacíos |
| `for field in ["urgency", "dwellings"]:` | dos ráster: la clase y las viviendas |
| `gdal:rasterize` | la misma llamada que en la prueba: el campo, el píxel de 1000 m, la extensión, `INIT` y `NODATA` |
| `raster = QgsRasterLayer(...)`, `raster.isValid()` | abrimos el ráster terminado y comprobamos que se abre |
| `raster.width()`, `raster.height()`, `raster.rasterUnitsPerPixelX()` | su tamaño en píxeles y el tamaño del píxel |

A los dos ráster les damos la misma extensión, la de todas las celdas con casas, no solo la de las mostradas. Así los píxeles de los dos ráster coinciden entre sí y con las celdas de la cuadrícula europea.

Al final, la capa de la cuadrícula se añade al proyecto, si todavía no está en él.

Guardamos el archivo (**Cmd+S** en macOS, **Ctrl+S** en Windows y Linux). El archivo debe tener 102 líneas. Lo abrimos en el editor de la consola de Python y lo ejecutamos (**Run Script**):

```
grid_1km: 97 cells with residential buildings; shown: 79, with no numbers: 18
  buildings in the shown cells: 4142 of 4183; dwellings: 8152 of 8196
  most urgent class 1: 1 cells
  most urgent class 2: 15 cells
  most urgent class 3: 24 cells
  most urgent class 4: 15 cells
  most urgent class 5: 24 cells
saved: grid.gpkg, layer grid_1km
saved: grid_urgency.tif, 17 x 23 pixels of 1000 m, EPSG:3035
saved: grid_dwellings.tif, 17 x 23 pixels of 1000 m, EPSG:3035
added to the project: grid_1km, 97 features, EPSG:3035
```

Lo leemos por orden.

**Las celdas.** Los edificios residenciales de Lena están en 97 celdas. La superficie del municipio es de 318 kilómetros cuadrados, así que hay casas en menos de un tercio de sus cuadrados: Lena es montaña, y las viviendas se concentran en los valles. 79 celdas tienen números; en 18 hay menos de cinco edificios, y no tienen números.

**Lo que queda detrás de las celdas ocultas.** En las celdas mostradas hay 4142 edificios de 4183 y 8152 viviendas de 8196. Lo oculto es poco, y se ve enseguida: la regla quita las casas dispersas de las laderas, no los lugares habitados.

**Las clases.** Una celda mostrada tiene como clase más urgente la 1; quince, la 2; veinticuatro, la 3; quince, la 4; y veinticuatro, la 5.

**Los ráster.** Los dos tienen 17 píxeles de ancho y 23 de alto, con píxeles de 1000 m, en EPSG:3035.

**El mapa.** El script ha añadido la capa de la cuadrícula al proyecto, y en el panel **Layers** está la primera. En el mapa, los cuadrados forman una cadena de norte a sur, a lo largo de las carreteras, y la mayor parte del municipio está vacía. Los 97 cuadrados están dibujados con un solo color: por el color no se distingue una celda con números de una sin números.

```{figure} ../images/ch10-01-grid-cells.png
:alt: Mapa de QGIS: la capa `grid_1km`, con cuadrados amarillos de 1 × 1 km, sobre el límite del municipio `boundary` (línea roja) y las carreteras `roads` (azul oscuro); a la escala de toda Lena; en el panel Layers, la capa `grid_1km` es la primera. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)
:width: 80%

Mapa de QGIS: la capa `grid_1km`, con cuadrados amarillos de 1 × 1 km, sobre el límite del municipio `boundary` (línea roja) y las carreteras `roads` (azul oscuro); a la escala de toda Lena; en el panel Layers, la capa `grid_1km` es la primera. Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21; © OpenStreetMap contributors; Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
```

Guardamos el proyecto: **Cmd+S** en macOS, **Ctrl+S** en Windows y Linux.

**En pocas palabras:** el script de la cuadrícula cuenta los edificios, las viviendas y la clase más urgente por celdas de la cuadrícula europea, quita los números de las celdas con menos de cinco edificios y guarda la capa de cuadrados y dos ráster.

## Comprobamos el resultado por una segunda vía

**La capa de la cuadrícula.** Contamos las celdas sin números y con números directamente en la capa guardada:

```python
grid_layer = project.mapLayersByName("grid_1km")[0]
```

```python
sum(1 for f in grid_layer.getFeatures() if f["buildings"] is None), sum(1 for f in grid_layer.getFeatures() if f["buildings"] is not None)
```

```
(18, 79)
```

18 y 79, como imprimió el script.

**Los ráster.** En el ráster de urgencia tiene que haber tantos píxeles con datos como celdas mostradas, con valores de 1 a 5:

```python
urgency_raster = QgsRasterLayer(str(Path(project.homePath()) / "output" / "grid_urgency.tif"), "grid_urgency")
```

```python
stats = urgency_raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.minimumValue, stats.maximumValue
```

```
(79, 1.0, 5.0)
```

79 píxeles, con clases de 1 a 5. Todos los demás píxeles están vacíos, tanto donde no hay casas como donde la celda está oculta. En el ráster no se distingue un caso del otro, y así debe ser.

En el ráster de viviendas, la suma de los píxeles tiene que ser igual a las viviendas de las celdas mostradas:

```python
dwellings_raster = QgsRasterLayer(str(Path(project.homePath()) / "output" / "grid_dwellings.tif"), "grid_dwellings")
```

```python
stats = dwellings_raster.dataProvider().bandStatistics(1)
```

```python
stats.elementCount, stats.sum
```

```
(79, 8152.0)
```

8152, lo mismo que en la línea del script.

**Todas las viviendas, desde la capa de edificios.**

```python
sum(f["numberOfDwellings"] for f in buildings.getFeatures())
```

```
8196
```

8196, como en la línea del script. La diferencia, 8196 − 8152 = 44 viviendas, corresponde a las 18 celdas ocultas juntas.

**Una celda, por otro camino.** El script encuentra la celda de un edificio con aritmética, dividiendo las coordenadas. La comprobamos con geometría: tomamos el cuadrado de la celda más poblada y contamos los edificios cuyo punto está dentro.

```python
largest = sorted((f["buildings"], f["cell"]) for f in grid_layer.getFeatures() if f["buildings"] is not None)[-1]
```

```python
largest
```

```
(504, '1kmN2363E3040')
```

En la celda más poblada hay 504 edificios residenciales. La lista de parejas «edificios, código» está ordenada, y `[-1]` toma la última, la del número más alto de edificios.

```python
square = next(f.geometry() for f in grid_layer.getFeatures() if f["cell"] == largest[1])
```

```python
inside = 0
```

```python
for f in buildings.getFeatures():
    point = f.geometry().pointOnSurface()
    done = point.transform(to_grid)
    if square.contains(point):
        inside += 1

```

Después de la última línea del bucle, **Enter** en la línea vacía. La respuesta de `transform` la guardamos en el nombre `done`: si no, la consola imprimiría `Success` 4183 veces, una por edificio.

```python
inside
```

```
504
```

504 edificios dentro del cuadrado: lo mismo que contó la aritmética.

| Qué | Con qué | Resultado |
|---|---|---|
| no se ha perdido ningún edificio | la parada del script: la suma por celdas es igual al número de edificios de la capa | 4183 |
| las celdas con números y sin ellos | el recuento en la capa guardada | 79 y 18 |
| el ráster de urgencia | el número de píxeles con datos y los valores menor y mayor | 79; de 1 a 5 |
| el ráster de viviendas | la suma de los píxeles | 8152 y 8152 |
| la celda de un edificio | la geometría en lugar de la aritmética, en la celda más poblada | 504 y 504 |

## Qué mostramos y qué no

La capa de la cuadrícula y los dos ráster son el primer resultado sobre los edificios que se puede publicar entero, y no solo en totales. No contiene ni un edificio, y solo tiene número una celda con cinco edificios o más. Así está escrito en el pliego de condiciones de la herramienta y en el plan de LineReach study [1, 2].

Aquí conviene detenerse en un punto. Cuando calculamos las clases de urgencia de los edificios, las dos clases más urgentes no se imprimieron: en una de ellas hay menos de cinco edificios. Y hoy el script ha impreso que una celda tiene como clase más urgente la 1. No hay contradicción, pero hay que entender la diferencia. El número de edificios de clase 1 seguimos sin darlo. Una celda de clase 1 dice otra cosa: entre sus edificios, que son cinco o más, hay al menos uno de esa clase. Cuál y cuántos, la cuadrícula no lo dice. Ese es precisamente el nivel de detalle para el que está pensado el cuarto resultado.

La cuadrícula tiene su precio. Una casa en una ladera, lejos de la aldea, casi siempre cae en una celda con menos de cinco edificios y desaparece del resultado. Y esas casas son a menudo justo las más alejadas de la ayuda. La cuadrícula responde al municipio a la pregunta «dónde, en el territorio», pero no sustituye a la capa de edificios para el servicio de bomberos.

## Lo anotamos

La cuadrícula es un paso nuevo del cálculo y un supuesto nuevo. Anotamos los dos.

**Cambios: el pliego de condiciones.** Abrimos en VS Code `linereach/docs/SPEC.md`. Hay dos cambios.

**El primero: un paso nuevo del cálculo.**

*Para qué.* En el apartado del cálculo hay seis pasos, de la distancia a los tramos de línea. La cuadrícula figura entre los resultados, pero el pliego de condiciones no dice cómo se calcula.

*Dónde.* El apartado `## 4. Calculation`, la lista numerada. El último punto empieza con las palabras `6. **Line sections.**`. Ponemos el cursor al final de ese punto, pulsamos **Enter** y escribimos el punto nuevo. Entre los puntos no hay línea vacía.

Antes, el final de la lista:

```markdown
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.
```

Después:

```markdown
6. **Line sections.** Lines are cut into sections of equal length; each section gets the dwellings near it and the longest travel time among them.
7. **Grid.** Residential buildings are counted by the cells of the European 1 km grid (Grid_ETRS89-LAEA, EPSG:3035); a building belongs to the cell that holds its point on surface. Each cell gets its buildings, its dwellings and its most urgent class.
```

**El segundo: la línea de la versión.** Es la línea que hay debajo del título del archivo y que empieza por la palabra `Version`: el número sube una unidad y la fecha es la de hoy.

Antes, el comienzo de la línea, en nuestro caso:

```
Version 0.4, 2026-12-27.
```

Después:

```
Version 0.5, 2026-12-28.
```

Guardamos el archivo.

**Cambios: los supuestos.** Abrimos `linereach/docs/ASSUMPTIONS.md`. Hay dos cambios.

**El primero: un supuesto nuevo, el A9.**

*Para qué.* La cuadrícula es una simplificación: los mismos edificios se pueden repartir en cuadrados de otra manera, y los números de las celdas serán otros. Hay que dejarlo escrito, junto con hacia dónde desplaza la respuesta.

*Dónde.* Al final del todo del archivo, después de la última línea del supuesto A8. Dejamos una línea vacía y escribimos el bloque.

```markdown
## A9. The grid is one of many possible grids

The cells are those of the European 1 km grid; a building belongs to the cell that holds its point on surface. Another cell size or another origin would group the same buildings differently, and a hamlet cut by a cell edge may fall below 5 buildings in both cells.

**Effect.** The total of the municipality does not depend on the grid; the value of a single cell does. Cells with fewer than 5 residential buildings carry no numbers, so the dwellings shown on the grid are **fewer** than the dwellings of the municipality; isolated houses, often the farthest from help, are the ones that disappear.

**Check.** Totals: the buildings of all cells add up to the buildings of the layer; the grid script prints how many buildings and dwellings are in the shown cells.
```

El supuesto tiene tres partes, como todos los demás: qué simplificamos, hacia dónde desplaza eso la respuesta y qué comprobación lo muestra.

**El segundo: la línea de la versión.**

Antes, el comienzo de la línea, en nuestro caso:

```
Version 0.8, 2026-12-27.
```

Después:

```
Version 0.9, 2026-12-28.
```

Guardamos el archivo.

**Lo anotamos en el historial.** En el terminal de VS Code, desde la carpeta `linereach`:

```
git status
```

En la respuesta tiene que haber cuatro archivos modificados: `docs/ASSUMPTIONS.md`, `docs/SPEC.md`, `linereach_core.py` y `tests/test_core.py`. La orden `git diff` muestra los propios cambios; los cotejamos con los bloques de esta lección. Después:

```
git add linereach_core.py tests/test_core.py docs/SPEC.md docs/ASSUMPTIONS.md
git commit -m "Grid cell and cell code in the core, with tests; the grid in the specification and in the assumptions"
git push
```

El número de versión de la herramienta hoy no cambia, y no hay entrada en el registro de cambios: la versión 0.4 estará lista cuando la cuadrícula y los demás resultados se conviertan en algoritmos. El script de la cuadrícula está en la carpeta de trabajo `linereach_lena`, que no es un repositorio.

## Dato curioso

La cuadrícula europea tiene dos maneras de escribir el código de una celda, y se diferencian en el orden de las coordenadas. La especificación INSPIRE pone primero la coordenada y: `1kmN2599E4695` [3]. En cambio, en la descripción de la cuadrícula de referencia de la Agencia Europea de Medio Ambiente, de la que los códigos pasaron a INSPIRE, el ejemplo está escrito al revés, primero la x: `1kmE5432N4321` [4]. En los dos casos, la letra delante del número dice qué coordenada es, así que el código siempre se puede leer. Pero dos conjuntos de datos solo se pueden comparar por el código de la celda después de comprobar el orden de las letras en cada uno.

## Secretos del programador

**Una regla sin mapa, al núcleo.** «En qué celda está un punto» parece un problema de geometría, pero se resuelve con una división. Todo lo que se puede calcular sin capas vive en el núcleo y se comprueba con una prueba en una milésima de segundo.

**Una prueba con el ejemplo del documento.** El código de la celda de la prueba está sacado de la especificación. Si confundimos el orden de las coordenadas, la prueba fallará, y no habrá que discutir con la propia memoria, sino con el documento.

**La respuesta de un método, a un nombre.** La consola imprime la respuesta de cada línea que se escribe en ella, y en un bucle eso son miles de líneas. Una línea como `done = point.transform(to_grid)` hace lo mismo y se calla.

**Una sola extensión para todos los ráster.** Los ráster de una misma cuadrícula se comparan píxel a píxel solo si tienen la misma extensión y el mismo tamaño de píxel. Por eso la extensión se calcula una vez y se pasa a los dos.

**Una prueba con dos cuadrados.** Qué hacen `INIT` y `NODATA` es más fácil verlo en un ráster de tres píxeles que leerlo. La prueba lleva un minuto y se queda en la cabeza.

## Términos nuevos

| Término | Qué significa |
|---|---|
| cuadrícula, `Grid_ETRS89-LAEA` | la cuadrícula europea de celdas cuadradas en el sistema de coordenadas EPSG:3035; las celdas se cuentan desde el origen de coordenadas |
| celda de la cuadrícula | un cuadrado de la cuadrícula; en nuestro caso, de 1 × 1 km |
| código de la celda | el tamaño y la esquina inferior izquierda en kilómetros: `1kmN2354E3039` |
| `//` | la división entera: se descarta la parte decimal |
| `grid_cell`, `cell_code` | funciones del núcleo: la esquina de la celda a partir de las coordenadas de un punto; el código de la celda a partir de la esquina |
| punto en la superficie, `pointOnSurface()` | un punto que con seguridad está dentro del polígono |
| `QgsCoordinateTransform` | el paso de coordenadas de un sistema a otro |
| `QgsGeometry.fromRect(QgsRectangle(...))` | la geometría de un rectángulo a partir de dos esquinas |
| ráster | una tabla de píxeles con un número en cada uno; en nuestro caso, un píxel es una celda |
| GeoTIFF | formato de archivo ráster georreferenciado |
| `gdal:rasterize` | algoritmo: escribir el valor de un campo de los objetos en los píxeles de un ráster |
| «sin datos», `NODATA` | el número con el que se marca en un ráster un píxel sin valor |
| `bandStatistics`, `sample` | el resumen de una banda del ráster; el valor del ráster en un punto |
| capa de la cuadrícula, `grid_1km` | los cuadrados de las celdas, con el número de edificios, de viviendas y la clase más urgente |

## Si algo falla

**`AttributeError: module 'linereach_core' has no attribute 'grid_cell'`**: QGIS recuerda el núcleo cargado antes de los cambios. Cierre QGIS y vuelva a abrirlo. O bien el núcleo no está guardado en la carpeta de la herramienta `linereach`.

**`ValueError: the project has no layer buildings_urgency: run the urgency script first`**: en el proyecto no está la capa de urgencia de los edificios. Ejecute el script de urgencia `scripts/09_01_urgency.py` y guarde el proyecto.

**La consola imprime cientos de líneas `<GeometryOperationResult.Success: 0>`**: en un bucle escrito en la consola, la línea `point.transform(to_grid)` está sin un nombre a la izquierda. No es un error, y el resultado es correcto; para que la consola se calle, escribimos `done = point.transform(to_grid)`.

**El código de la celda no empieza por `1kmN23…E30…`, sino por otros números**: a `grid_cell` le han llegado coordenadas en EPSG:25830: el punto no se ha transformado, falta la línea `point.transform(to_grid)`. Python no dará ningún error; simplemente, las celdas no estarán en la cuadrícula europea.

**Un ráster de un solo color, con `stats.elementCount` igual al número de todos los píxeles**: en la llamada a `gdal:rasterize` falta `"INIT"` o `"NODATA"`: el ráster está relleno de ceros, y el cero cuenta como dato.

**`FAILED (failures=1)` en la prueba `test_cell_code`**: en la función `cell_code` el orden está confundido: primero va `N` con la coordenada `y0`, y después `E` con la coordenada `x0`.

## Sus datos

Para otro municipio de Europa, en el script de la cuadrícula no cambia nada: la cuadrícula es la misma, y el sistema de coordenadas de los edificios se toma de la capa. Qué debe salir:

- la primera parada del script no salta: los edificios por celdas suman todos los edificios de la capa;
- los dos ráster tienen píxeles de 1000 m y EPSG:3035, y su tamaño en píxeles es igual al ancho y al alto, en kilómetros, de la extensión de las celdas;
- el número de píxeles con datos de cada ráster es igual al número de celdas mostradas, y la suma del ráster de viviendas, a las viviendas de las celdas mostradas.

Si el municipio está fuera de Europa, tendrá otra cuadrícula y otra proyección equivalente: cambian `grid_crs` en el script y la regla del código de la celda en el núcleo.

Cuántas celdas se quedarán sin números depende de cómo esté repartida la población. En Lena son 18 celdas de 97 y 44 viviendas de 8196. En un municipio de caseríos aislados, las celdas ocultas pueden ser mayoría, y entonces hay que decirlo junto al mapa.

## Tres preguntas para pensar

1. ¿Por qué las celdas se cuentan desde el origen de coordenadas de EPSG:3035 y no desde una esquina del municipio?

:::{dropdown} Respuesta
Para que la cuadrícula sea una para todos. Si se empieza en una esquina del municipio, el vecino tendrá su propia cuadrícula, y en el límite los cuadrados no encajarán; dos municipios no se podrán ni comparar ni sumar. La cuadrícula que parte del origen de coordenadas ya está tendida sobre el terreno, y cualquiera que calcule con ella obtendrá las mismas celdas.
:::

2. En una celda hay seis edificios residenciales, y su clase más urgente es la 1. ¿Qué se puede saber de eso sobre una casa concreta?

:::{dropdown} Respuesta
Que entre los seis edificios de ese kilómetro cuadrado hay al menos uno de clase 1. Cuál y cuántos, la celda no lo dice. La regla de los números pequeños está aquí en su límite: seis es poco más que cinco, y cuantos menos edificios tiene una celda, más se acerca su valor a una casa concreta. Por eso el umbral está escrito en el pliego de condiciones y en un ajuste del script, y no escondido en el código.
:::

3. ¿Por qué las celdas ocultas no van al ráster, si en la capa de la cuadrícula sí están?

:::{dropdown} Respuesta
En la capa, una celda oculta tiene su cuadrado y su código, pero no tiene números, y eso se ve en la tabla. En el ráster, un píxel solo tiene un número, y «no hay número» solo se puede escribir de una manera: con el valor «sin datos». Por eso, antes de quemar, el script selecciona las celdas con números, y las ocultas se quedan como píxeles vacíos, igual que los cuadrados sin casas.
:::

## Tres ejercicios

1. El umbral de los números pequeños es un ajuste. ¿Cuántas celdas de Lena se quedarían sin números con un umbral de 10 edificios? Calcúlelo en la consola después de ejecutar el script de la cuadrícula: el script ha dejado en la consola el diccionario `cells`.

:::{dropdown} Respuesta
Contamos las celdas con menos de diez edificios:

```python
sum(1 for row in cells.values() if row[0] < 10)
```

```
27
```

27 celdas de 97, en lugar de 18. Cuanto más alto es el umbral, mejor protegidas quedan las casas sueltas y más territorio se queda sin números.
:::

2. Volvamos a la urgencia. ¿Qué clase tiene un edificio del segundo intervalo de distancia al que de noche se tarda 25 minutos en llegar? Responda con la matriz y compruébelo con la función del núcleo.

:::{dropdown} Respuesta
Segundo intervalo de distancia y un tiempo de 20 a 30 minutos: clase 2.

```python
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")
```

```python
core.urgency_class(2, 25.0, urgency)
```

```
2
```
:::

3. Volvamos al tiempo en un tramo de carretera. ¿Cuántos minutos tarda el camión en recorrer 2,4 km a 50 km/h? Calcúlelo a mano y compruébelo con la función del núcleo.

:::{dropdown} Respuesta
2,4 / 50 × 60 = 2,88 minutos.

```python
core.segment_minutes(2.4, 50)
```

```
2.88
```
:::

## Notas y fuentes

1. LineReach: pliego de condiciones `docs/SPEC.md` (apartado 5, resultado 4; apartado 7, sobre los números pequeños), plan de versiones `docs/ROADMAP.md` (versión 0.4), supuestos `docs/ASSUMPTIONS.md`. <https://github.com/ElviraGD-lab/linereach>
2. LineReach study, registro en OSF, plan de análisis: apartado 13 (análisis exploratorios: viviendas por parroquias y en la cuadrícula de 1 km, con las celdas de menos de cinco edificios ocultas), apartado 15 (se publican los totales por territorio; no se muestra ningún valor de una celda o parte del municipio con menos de cinco edificios). <https://doi.org/10.17605/OSF.IO/2CF6X>
3. INSPIRE, D2.8.I.2 Data Specification on Geographical Grid Systems – Technical Guidelines, versión 3.2.0 del 31.01.2023, apartado 5.2.1: la cuadrícula `Grid_ETRS89-LAEA`, el origen de la cuadrícula en el origen de coordenadas de ETRS89-LAEA, el código de la celda por su esquina inferior izquierda, el ejemplo `1kmN2599E4695`. <https://inspire-mif.github.io/technical-guidelines/data/gg/dataspecification_gg.pdf> (consultado el 27.12.2026).
4. European Environment Agency, H. Peifer, «About the EEA reference grid», septiembre de 2011: el sistema de coordenadas EPSG:3035, la regla del código de la celda, el ejemplo `1kmE5432N4321`. <https://www.eea.europa.eu/data-and-maps/data/eea-reference-grids-1/about-the-eea-reference-grid/eea_reference_grid_v1.pdf/at_download/file> (consultado el 27.12.2026).
5. Dirección General del Catastro, INSPIRE Buildings, Lena, edición del 21.08.2026 (Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21).
6. Instituto Geográfico Nacional, BTN, tema «Energia», edición del 26.06.2026 (Obra derivada de BTN 2026 CC-BY 4.0 ign.es).
7. OpenStreetMap, descarga de Geofabrik para Asturias, datos hasta el 13.12.2026 (© OpenStreetMap contributors, ODbL). <https://download.geofabrik.de/europe/spain/asturias.html>
8. Las respuestas las obtuvimos el 27.12.2026: la consola y el script, en QGIS 4.4.0 (macOS); las pruebas, con el Python de QGIS 4.4.0 en el terminal de VS Code.
9. GDAL, documentación del programa `gdal_rasterize`: los parámetros `-a` (el campo con el valor), `-init` (el relleno del ráster antes de quemar), `-a_nodata` (el valor «sin datos»), `-tr` (el tamaño del píxel), `-te` (la extensión). <https://gdal.org/en/stable/programs/gdal_rasterize.html> (consultado el 27.12.2026).
