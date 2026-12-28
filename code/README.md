# Lesson files

A reference copy of the file written in each lesson of the book.

- One folder per chapter: `ch02/`, `ch03/`, ...
- One file per lesson: `NN_MM_name.py`, where `NN` is the chapter and `MM` is the lesson.

Every file here has been run in QGIS 4 before the lesson was published, and the output shown in the lesson is the output of that run.

We type the code by hand while reading the lesson. These files are for comparing afterwards, when our own result does not match.

These files run inside QGIS, from the editor of the Python Console: names such as `Qgis`, `QgsApplication` and `QgsProject` are already known there, so the files do not import them.

| File | Lesson |
|---|---|
| `ch02/02_01_versions.py` | Installing QGIS 4.4 and finding the Python inside it |
| `ch02/02_02_project.py` | The project folder and the first file of code |
| `ch03/03_01_linereach_core.py` | Calculating the regulation's margin with our own code |
| `ch03/03_02_linereach_core.py` | In OpenStreetMap the voltage is written as text |
| `ch03/03_03_linereach_core.py` | Which band a building falls into |
| `ch03/03_04_linereach_core.py` | Not one building but a hundred |
| `ch03/03_05_linereach_core.py` | How many buildings in each band |
| `ch03/03_06_linereach_core.py` | Our own function: one rule in one place |
| `ch03/03_07_linereach_core.py`, `ch03/03_07_check_core.py` | Our own module: the core separate, the check separate |
| `ch03/03_08_linereach_core.py`, `ch03/03_08_check_core.py` | Settings from a file: acceptance first, then calculation |
| `ch03/03_09_prologue_numbers.py` | The numbers of the prologue with our own code |
| `ch03/03_10_linereach_core.py`, `ch03/03_10_check_core.py` | What QGIS objects are made of |
| `ch04/04_01_municipalities.py` | The first layer from a web service: the municipalities of Asturias |
| `ch04/04_02_find_municipality.py` | Finding Lena among 78 |
| `ch04/04_03_area.py` | The area of Lena: ours and the official one |
| `ch04/04_04_zones.py` | The boundary of Lena and the zones around it: 1 km for lines, 20 km for roads and fire stations |
| `ch05/05_01_lines_btn.py` | BTN lines in the 1 km zone |
| `ch05/05_02_lines_osm.py` | OpenStreetMap lines in the 1 km zone |
| `ch05/05_03_lines_ideas.py` | The third map: IDEAS lines in the 1 km zone |
| `ch05/05_06_compare_lines.py` | Three maps, six directions |
| `ch05/05_07_compare_lines.py`, `ch05/05_07_linereach_core.py` | Voltage classes on two maps |
| `ch05/05_08_buildings.py` | Residential buildings from the cadastre |
| `ch05/05_09_parishes.py` | Parishes and the sums check |
| `ch06/06_01_distance.py` | Distance from the wall of a building to the line |
| `ch06/06_02_bands_table.py`, `ch06/06_02_linereach_core.py` | Distance bands and the table by parish |
| `ch06/06_03_band_colours.py` | Band colours on the map |
| `ch06/06_04_layout_pdf.py` | The layout sheet, the map on it and the PDF |
| `ch06/06_05_print_map.py` | Legend, scale and source attributions |
| `ch06/06_06_check_sample.py` | The orthophoto and the sample for checking the distances |
| `ch06/06_07_check_result.py` | The result of the distance check: completeness of the line maps |
| `ch06/06_08_line_completeness.py` | The line completeness map and version 0.1 |
| `ch07/07_01_pointer_linereach_core.py`, `ch07/07_01_test_core.py` | The core without QGIS, and the first tests |
| `ch07/07_02_linereach_qgis.py`, `ch07/07_02_linereach_core.py`, `ch07/07_02_test_core.py` | The QGIS layer module: every function in its place |
| `ch07/07_03_linereach_algorithm.py` | A Processing algorithm: the calculation with one button |
| `ch07/07_04_linereach_algorithm.py` | The run report: what, on what data and with which settings |
| `ch07/07_05_linereach_algorithm.py` | One code for QGIS 3.44 and 4.4 |
| `ch08/08_01_roads.py`, `ch08/08_01_linereach_core.py`, `ch08/08_01_test_core.py`, `ch08/08_01_check_core.py` | Roads and fire stations |
| `ch08/08_02_travel_time.py` | The road graph and the shortest time |
| `ch08/08_03_building_times.py` | From the road to the house, and a check of the time |
| `ch09/09_01_urgency.py`, `ch09/09_01_building_times.py`, `ch09/09_01_linereach_core.py`, `ch09/09_01_test_core.py`, `ch09/09_01_urgency_matrix.csv` | Urgency: the class of a house and the line sections |
| `ch10/10_01_grid.py`, `ch10/10_01_linereach_core.py`, `ch10/10_01_test_core.py` | A grid of zones: not one individual house |
| `ch10/10_02_metadata.txt`, `ch10/10_02_init.py`, `ch10/10_02_linereach_plugin.py`, `ch10/10_02_linereach_algorithm.py` | The tool becomes a plugin |

`ch07/07_01_test_core.py` is the file `tests/test_core.py` of the tool folder `linereach`; it runs in a terminal, not in the Python Console: `python -m unittest discover -s tests -v`.

The table of fire stations written in the lesson on roads and fire stations is published with the tool: `data/fire_stations_asturias.csv` in the repository `linereach` (points from OpenStreetMap: © OpenStreetMap contributors, ODbL 1.0).

`ch09/09_01_building_times.py` is the building times script as it stands after the lesson on urgency, and `ch09/09_01_urgency_matrix.csv` is the file `config/urgency_matrix.csv` of the tool folder. `ch10/10_02_init.py` is the file `__init__.py` of the tool folder and `ch10/10_02_metadata.txt` is its `metadata.txt`.
