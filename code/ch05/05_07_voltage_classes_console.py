# The cells of lesson 5.7 in the order of the text. The core of the project is edited between two cells.
import shutil
OLD_CORE = "/Users/admin/projects/field-to-code-pyqgis/code/ch03/03_10_linereach_core.py"
NEW_CORE = "/Users/admin/projects/field-to-code-pyqgis-ru/code/ch05/05_07_linereach_core.py"
CORE_PATH = os.path.join(S, "linereach_core.py")
shutil.copy(OLD_CORE, CORE_PATH)
cells1 = [
 '[layer.name() for layer in QgsProject.instance().mapLayers().values()]',
 'lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]',
 'lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]',
 '[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm]]',
 # Brick 1: busbar and bay
 'lines_osm.getFeature(2)["other_tags"]',
 'len([feature for feature in lines_osm.getFeatures() if \'"line"=>\' in (feature["other_tags"] or "")])',
 # Brick 2: parse_voltage
 'sys.path.append(QgsProject.instance().homePath() + "/scripts")',
 'import linereach_core as core',
 'core.parse_voltage("30000;12000")',
 'core.parse_voltage("12000;30000")',
 '"12000;30000".split(";")',
 '[int(part) for part in "12000;30000".split(";")]',
 'max([int(part) for part in "12000;30000".split(";")])',
]
for c in cells1: console(c)
shutil.copy(NEW_CORE, CORE_PATH)
cells2 = [
 'core.parse_voltage("12000;30000")',
 'import importlib',
 'importlib.reload(core)',
 'core.parse_voltage("12000;30000"), core.parse_voltage("30000;12000"), core.parse_voltage("220000")',
 'core.parse_voltage("medium")',
 # Brick 3: unreadable report
 'unreadable = []',
 'for feature in lines_osm.getFeatures():\n    voltage_tag = feature["voltage"]\n    if voltage_tag:\n        try:\n            core.parse_voltage(voltage_tag)\n        except ValueError:\n            unreadable.append(voltage_tag)',
 'unreadable',
 # Brick 4: voltage_class
 '[core.voltage_class(kv) for kv in [3, 12, 45, 132, 220, 400, 300]]',
 'def class_of_tag(voltage_tag):\n    if not voltage_tag:\n        return "no tag"\n    try:\n        code = core.voltage_class(core.parse_voltage(voltage_tag))\n    except ValueError:\n        return "unreadable"\n    if code is None:\n        return "other"\n    return code',
 'class_of_tag("132000"), class_of_tag(None), class_of_tag("medium"), class_of_tag("300000")',
 'osm_line_classes = {}',
 'for feature in lines_osm.getFeatures():\n    code = class_of_tag(feature["voltage"])\n    osm_line_classes[code] = osm_line_classes.get(code, 0) + 1',
 'osm_line_classes',
 'btn_line_classes = {}',
 'for feature in lines_btn.getFeatures():\n    code = feature["tensi_0710"]\n    btn_line_classes[code] = btn_line_classes.get(code, 0) + 1',
 'btn_line_classes',
 # Brick 5: distances and classes of points
 'points_btn = processing.run("native:pointsalonglines", {"INPUT": lines_btn, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]',
 'points_osm = processing.run("native:pointsalonglines", {"INPUT": lines_osm, "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]',
 'points_btn.fields().names()',
 'def nearest_distances(points_layer, lines_layer):\n    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)\n    distances = []\n    for point in points_layer.getFeatures():\n        ids = index.nearestNeighbor(point.geometry(), 1)\n        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))\n    return distances',
 'def share_within(distances, limit):\n    near = [d for d in distances if d <= limit]\n    return len(near) / len(distances)',
 'btn_to_osm = nearest_distances(points_btn, lines_osm)',
 'osm_to_btn = nearest_distances(points_osm, lines_btn)',
 'btn_codes = [point["tensi_0710"] for point in points_btn.getFeatures()]',
 'osm_codes = [class_of_tag(point["voltage"]) for point in points_osm.getFeatures()]',
 'len(btn_to_osm), len(btn_codes), len(osm_to_btn), len(osm_codes)',
 'btn_codes[0], btn_to_osm[0]',
 'list(zip(btn_codes, btn_to_osm))[:2]',
 'def split_by_class(distances, codes):\n    groups = {}\n    for distance, code in zip(distances, codes):\n        if code not in groups:\n            groups[code] = []\n        groups[code].append(distance)\n    return groups',
 'btn_groups = split_by_class(btn_to_osm, btn_codes)',
 'sorted(btn_groups)',
 'for code in sorted(btn_groups):\n    km = len(btn_groups[code]) * 5 / 1000\n    print(f"BTN -> OSM  class {code:10} {km:6.1f} km   within 5 m {share_within(btn_groups[code], 5):.1%}   within 10 m {share_within(btn_groups[code], 10):.1%}")',
 'osm_groups = split_by_class(osm_to_btn, osm_codes)',
 'for code in sorted(osm_groups):\n    km = len(osm_groups[code]) * 5 / 1000\n    print(f"OSM -> BTN  class {code:10} {km:6.1f} km   within 5 m {share_within(osm_groups[code], 5):.1%}   within 10 m {share_within(osm_groups[code], 10):.1%}")',
 # Check: km by class from the lines themselves
 'btn_km = {}',
 'for feature in lines_btn.getFeatures():\n    code = feature["tensi_0710"]\n    btn_km[code] = btn_km.get(code, 0) + feature.geometry().length() / 1000',
 '{code: round(btn_km[code], 1) for code in sorted(btn_km)}',
 'sum(len(btn_groups[code]) for code in btn_groups) == len(btn_to_osm)',
 # Errors
 'len(list(zip([1, 2, 3], ["a", "b"])))',
 # Exercises
 'for code in sorted(btn_groups):\n    print(f"class {code}: within 25 m {share_within(btn_groups[code], 25):.1%}")',
 'index_osm = QgsSpatialIndex(lines_osm.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)',
 'first_point = next(points_btn.getFeatures())',
 'index_osm.nearestNeighbor(first_point.geometry(), 1)',
 'class_of_tag(lines_osm.getFeature(index_osm.nearestNeighbor(first_point.geometry(), 1)[0])["voltage"]), first_point["tensi_0710"]',
 'power_counts = {}',
 'for feature in lines_osm.getFeatures():\n    power_counts[feature["power"]] = power_counts.get(feature["power"], 0) + 1',
 'power_counts',
]
for c in cells2: console(c)
print("=== SCRIPT ===")
run_file(os.path.join(S, "05_06_compare_lines.py"))
