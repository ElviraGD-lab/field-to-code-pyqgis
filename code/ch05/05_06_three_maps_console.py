# The cells of lesson 5.6 in the order of the text.
cells = [
 # Preparation
 '[layer.name() for layer in QgsProject.instance().mapLayers().values()]',
 'lines_btn = QgsProject.instance().mapLayersByName("lines_btn")[0]',
 'lines_osm = QgsProject.instance().mapLayersByName("lines_osm")[0]',
 'lines_ideas = QgsProject.instance().mapLayersByName("lines_ideas")[0]',
 '[(layer.name(), layer.featureCount(), layer.crs().authid()) for layer in [lines_btn, lines_osm, lines_ideas]]',
 '[round(sum(feature.geometry().length() for feature in layer.getFeatures()) / 1000, 1) for layer in [lines_btn, lines_osm, lines_ideas]]',
 # Brick 1: one dictionary of layers
 'layers = {"BTN": lines_btn, "OSM": lines_osm, "IDEAS": lines_ideas}',
 'layers["IDEAS"].featureCount()',
 'list(layers)',
 # Brick 2: points for every map
 'points = {}',
 'for name in layers:\n    points[name] = processing.run("native:pointsalonglines", {"INPUT": layers[name], "DISTANCE": 5, "OUTPUT": "memory:"})["OUTPUT"]',
 '{name: points[name].featureCount() for name in points}',
 # Brick 3: one function for any pair
 'def nearest_distances(points_layer, lines_layer):\n    index = QgsSpatialIndex(lines_layer.getFeatures(), flags=QgsSpatialIndex.Flag.FlagStoreFeatureGeometries)\n    distances = []\n    for point in points_layer.getFeatures():\n        ids = index.nearestNeighbor(point.geometry(), 1)\n        distances.append(min([index.geometry(line_id).distance(point.geometry()) for line_id in ids]))\n    return distances',
 'btn_to_osm = nearest_distances(points["BTN"], layers["OSM"])',
 'len(btn_to_osm)',
 'def share_within(distances, limit):\n    near = [d for d in distances if d <= limit]\n    return len(near) / len(distances)',
 'share_within(btn_to_osm, 5), share_within(btn_to_osm, 10)',
 # Brick 4: six directions
 'directions = []',
 'for name in layers:\n    for other in layers:\n        if name != other:\n            directions.append((name, other))',
 'len(directions)',
 'directions',
 'results = {}',
 'for name, other in directions:\n    distances = nearest_distances(points[name], layers[other])\n    results[f"{name} -> {other}"] = distances',
 'for key in results:\n    distances = results[key]\n    print(f"{key:14} within 5 m {share_within(distances, 5):.1%}   within 10 m {share_within(distances, 10):.1%}")',
 'for key in results:\n    distances = results[key]\n    far_km = len([d for d in distances if d > 10]) * 5 / 1000\n    print(f"{key:14} beyond 10 m {far_km:.1f} km")',
 'results["BTN -> OSM"] == btn_to_osm',
 # Check: second way, buffer and clip, BTN -> IDEAS within 10 m
 'near_ideas = processing.run("native:buffer", {"INPUT": lines_ideas, "DISTANCE": 10, "SEGMENTS": 30, "DISSOLVE": True, "OUTPUT": "memory:"})["OUTPUT"]',
 'btn_near_ideas = processing.run("native:clip", {"INPUT": lines_btn, "OVERLAY": near_ideas, "OUTPUT": "memory:"})["OUTPUT"]',
 'near_km = sum(feature.geometry().length() for feature in btn_near_ideas.getFeatures()) / 1000',
 'total_km = sum(feature.geometry().length() for feature in lines_btn.getFeatures()) / 1000',
 'near_km, total_km, near_km / total_km',
 # medians
 'sorted(results["BTN -> IDEAS"])[len(results["BTN -> IDEAS"]) // 2], sorted(results["OSM -> IDEAS"])[len(results["OSM -> IDEAS"]) // 2], sorted(results["BTN -> OSM"])[len(results["BTN -> OSM"]) // 2]',
 # Error: wrong order of arguments
 'wrong = nearest_distances(layers["OSM"], points["BTN"])',
 'len(wrong)',
 # Exercise 2: 25 m
 'for key in results:\n    print(f"{key:14} within 25 m {share_within(results[key], 25):.1%}")',
]
for c in cells: console(c)
