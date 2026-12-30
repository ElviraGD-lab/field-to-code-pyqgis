"""LineReach results: the calculations of the tool that work with layers, one function for each result.

A module: it only defines functions, and prints nothing.
A function takes layers and settings and gives back layers and numbers. It knows nothing about the project,
about the files of a run or about the place: everything that depends on the place comes in as an argument.
All layers must be in the projected CRS of the run.
"""

import processing
from qgis.analysis import QgsGraphAnalyzer, QgsGraphBuilder, QgsNetworkSpeedStrategy, QgsVectorLayerDirector
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsGeometry,
                       QgsProject, QgsRectangle, QgsSpatialIndex, QgsVectorLayer)

from . import linereach_core as core
from . import linereach_qgis

SUBSTATION_LINES = ["busbar", "bay"]     # OpenStreetMap values of the tag line: conductors inside substations


def add_field(layer, name: str, field_type: int, length: int, precision: int, formula: str = "NULL"):
    """A copy of the layer in memory with one more field. field_type: 0 decimal number, 1 whole number, 2 text."""
    return processing.run("native:fieldcalculator", {
        "INPUT": layer, "FIELD_NAME": name, "FIELD_TYPE": field_type, "FIELD_LENGTH": length,
        "FIELD_PRECISION": precision, "FORMULA": formula, "OUTPUT": "memory:"})["OUTPUT"]


def fill_fields(layer, names: list[str], values: dict) -> None:
    """Write values into the named fields of a memory layer. values: feature id -> list of values, in the order of names."""
    positions = [layer.fields().indexOf(name) for name in names]
    layer.dataProvider().changeAttributeValues(
        {feature_id: dict(zip(positions, row)) for feature_id, row in values.items()})


def overhead_filter(layer) -> str:
    """Expression that leaves out the conductors inside substations of an OpenStreetMap layer.

    A layer read from an OpenStreetMap extract keeps the tag line inside the field other_tags;
    a layer prepared by hand may have a field line. A layer with neither field gets an empty expression.
    """
    names = layer.fields().names()
    if "line" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce("line", '') NOT IN ({values})"""
    if "other_tags" in names:
        values = ", ".join(f"'{value}'" for value in SUBSTATION_LINES)
        return f"""coalesce(hstore_to_map("other_tags")['line'], '') NOT IN ({values})"""
    return ""


def overhead_lines(layer):
    """The layer without the conductors inside substations, and the number of lines left out."""
    expression = overhead_filter(layer)
    if not expression:
        return layer, 0
    kept = processing.run("native:extractbyexpression", {
        "INPUT": layer, "EXPRESSION": expression, "OUTPUT": "memory:"})["OUTPUT"]
    kept.setName(layer.name())
    return kept, layer.featureCount() - kept.featureCount()


def travel_times(buildings, boundary, roads_osm, stations, service: str, margin_m: float, speeds: dict):
    """Travel time from the nearest fire station of the service to every building, by day and by night.

    roads_osm: the layer lines of an OpenStreetMap extract (fields highway and other_tags).
    stations: points with the fields name, service and hours ("24 h" for a station staffed at night).
    Gives back the buildings with seven new fields, and the numbers for the run report.
    """
    crs = buildings.crs()

    # Select: the zone, its roads with speeds, its stations
    zone = processing.run("native:buffer", {
        "INPUT": boundary, "DISTANCE": margin_m, "SEGMENTS": 5, "OUTPUT": "memory:"})["OUTPUT"]
    classes = ", ".join(f"'{road_class}'" for road_class in speeds)
    roads = processing.run("native:extractbyexpression", {
        "INPUT": roads_osm, "EXPRESSION": f'"highway" IN ({classes})', "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:reprojectlayer", {"INPUT": roads, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    roads = processing.run("native:clip", {"INPUT": roads, "OVERLAY": zone, "OUTPUT": "memory:"})["OUTPUT"]
    for tag in ["maxspeed", "oneway"]:
        roads = add_field(roads, tag, 2, 20, 0, f"""hstore_to_map("other_tags")['{tag}']""")
    roads = add_field(roads, "speed_kmh", 0, 6, 1)
    fill_fields(roads, ["speed_kmh"], {
        road.id(): [core.road_speed(road["highway"], road["maxspeed"], speeds)] for road in roads.getFeatures()})

    municipality = next(boundary.getFeatures()).geometry()
    to_crs = QgsCoordinateTransform(stations.crs(), crs, QgsProject.instance())
    chosen = {}                              # station name -> (point in metres, staffed 24 h?)
    for station in stations.getFeatures():
        point = to_crs.transform(station.geometry().asPoint())
        if station["service"] == service and municipality.distance(QgsGeometry.fromPointXY(point)) <= margin_m:
            chosen[station["name"]] = (point, station["hours"] == "24 h")
    if not chosen:
        raise ValueError(f"no station of {service} within {margin_m / 1000} km of the boundary")
    names = list(chosen)
    night_names = [name for name in names if chosen[name][1]]

    # Calculate: the graph, the time from each station to every node
    director = QgsVectorLayerDirector(roads, roads.fields().indexOf("oneway"), "yes", "-1", "no",
                                      QgsVectorLayerDirector.DirectionBoth)   # no tag: both directions
    director.addStrategy(QgsNetworkSpeedStrategy(roads.fields().indexOf("speed_kmh"), 0, 1000 / 3600))   # cost: seconds
    builder = QgsGraphBuilder(crs)
    tied_points = director.makeGraph(builder, [chosen[name][0] for name in names])
    graph = builder.graph()
    seconds = {}                             # station name -> seconds to every node
    for name, tied in zip(names, tied_points):
        _tree, cost = QgsGraphAnalyzer.dijkstra(graph, graph.findVertex(tied), 0)
        seconds[name] = cost

    def nearest_station(node: int, station_names: list[str]) -> tuple[float | None, str | None]:
        """Minutes from the nearest of these stations to the node, and its name; (None, None) if no road leads there."""
        if not station_names:
            return None, None
        best = min((seconds[name][node], name) for name in station_names)
        if best[0] == float("inf"):
            return None, None
        return best[0] / 60, best[1]

    # Calculate: every building joined in a straight line to the nearest node that a station reaches
    nodes = QgsVectorLayer(f"Point?crs={crs.authid()}&field=node:integer", "nodes", "memory")
    node_features = []
    for node in range(graph.vertexCount()):
        if nearest_station(node, names)[0] is None:
            continue                         # no road from a station leads to this node
        feature = QgsFeature(nodes.fields())
        feature.setGeometry(QgsGeometry.fromPointXY(graph.vertex(node).point()))
        feature.setAttributes([node])
        node_features.append(feature)
    nodes.dataProvider().addFeatures(node_features)
    node_index = QgsSpatialIndex(nodes.getFeatures())

    new_fields = [("minutes_day", 0, 8, 2), ("station_day", 2, 40, 0), ("minutes_night", 0, 8, 2), ("station_night", 2, 40, 0),
                  ("access_m", 0, 8, 1), ("road_x", 0, 12, 2), ("road_y", 0, 12, 2)]   # name, type, length, precision
    result = buildings
    for name, field_type, length, precision in new_fields:
        result = add_field(result, name, field_type, length, precision)
    values = {}                              # feature id -> the seven values
    for building in result.getFeatures():
        point = building.geometry().pointOnSurface().asPoint()
        nearest_node = nodes.getFeature(node_index.nearestNeighbor(point, 1)[0])
        node = nearest_node["node"]
        road_point = nearest_node.geometry().asPoint()
        minutes_day, station_day = nearest_station(node, names)
        minutes_night, station_night = nearest_station(node, night_names)
        values[building.id()] = [minutes_day, station_day, minutes_night, station_night,
                                 point.distance(road_point), road_point.x(), road_point.y()]
    fill_fields(result, [name for name, _, _, _ in new_fields], values)

    numbers = {"road segments": roads.featureCount(), "stations by day": names, "stations by night": night_names,
               "graph nodes": graph.vertexCount(), "graph edges": graph.edgeCount(),
               "buildings with a travel time": sum(1 for row in values.values() if row[0] is not None)}
    return result, numbers


def urgency_and_sections(buildings, line_layers: list, section_m: float, bands: list, urgency: dict, dwellings_field: str):
    """Urgency class of every building, and the lines cut into sections with the buildings near them.

    buildings must have the fields distance_m, band and minutes_night.
    Gives back the buildings with the fields urgency and section, the layer of sections, and the numbers for the run report.
    """
    crs = buildings.crs()
    last_band = bands[-1].band               # beyond its lower boundary a building is not near a line

    # Calculate: the lines cut into sections
    parts = []
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": section_m, "OUTPUT": "memory:"})["OUTPUT"]
        parts.append(add_field(pieces, "line_source", 2, 40, 0, f"'{layer.name()}'"))
    sections = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    sections = processing.run("native:retainfields", {"INPUT": sections, "FIELDS": ["line_source"], "OUTPUT": "memory:"})["OUTPUT"]
    new_fields = [("section", 1, 6, 0, "$id"), ("length_m", 0, 8, 1, "length($geometry)"), ("buildings", 1, 6, 0, "0"),
                  ("dwellings", 1, 6, 0, "0"), ("longest_min", 0, 8, 2, "NULL"), ("urgency", 1, 1, 0, "NULL")]
    for name, field_type, length, precision, formula in new_fields:
        sections = add_field(sections, name, field_type, length, precision, formula)
    sections.setName("line_sections")

    # Calculate: the class of every building, and its section if it is near a line
    result = add_field(add_field(buildings, "urgency", 1, 6, 0), "section", 1, 6, 0)
    result.setName("buildings")
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = QgsSpatialIndex(sections.getFeatures(), flags=flags)
    section_of_id = {section.id(): section["section"] for section in sections.getFeatures()}
    values = {}                              # feature id -> [urgency class, section or None]
    groups = {}                              # section -> [buildings, dwellings, longest minutes, most urgent class]
    largest_difference = 0
    for building in result.getFeatures():
        urgency_class = core.urgency_class(building["band"], building["minutes_night"], urgency)
        if urgency_class is None:
            raise ValueError("a building has no urgency class: check its band and the urgency matrix")
        section = None
        if building["band"] < last_band:
            distance, section_id = linereach_qgis.nearest_line(index, building.geometry())
            largest_difference = max(largest_difference, abs(distance - building["distance_m"]))
            section = section_of_id[section_id]
            group = groups.setdefault(section, [0, 0, None, 5])
            group[0] += 1
            group[1] += building[dwellings_field]
            if building["minutes_night"] is not None and (group[2] is None or building["minutes_night"] > group[2]):
                group[2] = building["minutes_night"]
            group[3] = min(group[3], urgency_class)
        values[building.id()] = [urgency_class, section]
    fill_fields(result, ["urgency", "section"], values)
    fill_fields(sections, ["buildings", "dwellings", "longest_min", "urgency"], {
        section.id(): groups[section["section"]] for section in sections.getFeatures() if section["section"] in groups})

    # Check the result
    if largest_difference > 0.006:
        raise ValueError(f"the nearest section is {largest_difference:.3f} m off the distance to the nearest line")
    near = sum(1 for row in values.values() if row[1] is not None)
    by_class = {}                            # class -> [buildings, dwellings]
    for building in result.getFeatures():
        row = by_class.setdefault(building["urgency"], [0, 0])
        row[0] += 1
        row[1] += building[dwellings_field]
    numbers = {"buildings near a line": near, "sections": sections.featureCount(),
               "sections with buildings": len(groups), "by class": by_class}
    return result, sections, numbers


def table_by_subarea(buildings, subareas, name_field: str, bands: list, dwellings_field: str, min_buildings: int):
    """Buildings and dwellings by sub-area and distance band, with the small numbers hidden.

    A building belongs to the sub-area with which it overlaps most. Gives back the rows of the table
    (one for every sub-area and band) and the numbers for the run report.
    """
    joined = processing.run("native:joinattributesbylocation", {
        "INPUT": buildings, "JOIN": subareas, "PREDICATE": [0],      # 0: intersects
        "JOIN_FIELDS": [name_field], "METHOD": 2,                    # 2: the sub-area with the largest overlap
        "DISCARD_NONMATCHING": False, "PREFIX": "subarea_", "OUTPUT": "memory:"})["OUTPUT"]
    cells = {}                               # (sub-area, band) -> [buildings, dwellings]
    for feature in joined.getFeatures():
        row = cells.setdefault((feature["subarea_" + name_field], feature["band"]), [0, 0])
        row[0] += 1
        row[1] += feature[dwellings_field]
    names = sorted(feature[name_field] for feature in subareas.getFeatures()) + [None]   # None: outside every sub-area
    band_numbers = [band.band for band in bands]
    hidden = core.cells_to_hide(cells, names, band_numbers, min_buildings)
    table = []
    for name in names:
        for band in bands:
            n_buildings, n_dwellings = cells.get((name, band.band), [0, 0])
            is_hidden = (name, band.band) in hidden
            table.append({
                "sub_area": name if name is not None else "outside every sub-area",
                "band": band.band,
                "band_label": band.label,
                "buildings": "" if is_hidden else n_buildings,
                "dwellings": "" if is_hidden else n_dwellings,
                "hidden": "yes" if is_hidden else "no",
            })
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the table do not add up to the buildings of the layer")
    return table, {"rows": len(table), "hidden rows": len(hidden)}


def completeness(line_layers: list, boundary, piece_m: float, tolerance_m: float):
    """Completeness map of the line data: every line cut into pieces, each piece with the number of layers
    that hold a line within the tolerance of its middle. Only the pieces inside the boundary are kept.
    Gives back the layer and the kilometres by layer and number of layers.
    """
    crs = boundary.crs()
    municipality = next(boundary.getFeatures()).geometry()
    flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
    index = {layer.name(): QgsSpatialIndex(layer.getFeatures(), flags=flags) for layer in line_layers}
    parts = []
    kilometres = {}                          # (layer name, number of layers) -> km
    for layer in line_layers:
        pieces = processing.run("native:splitlinesbylength", {
            "INPUT": layer, "LENGTH": piece_m, "OUTPUT": "memory:"})["OUTPUT"]
        pieces = add_field(add_field(pieces, "source", 2, 40, 0), "on_maps", 1, 1, 0)
        values = {}
        for piece in pieces.getFeatures():
            geometry = piece.geometry()
            middle = geometry.interpolate(geometry.length() / 2)
            if not municipality.contains(middle):
                continue                     # outside the municipality: the other layers may be cut off there
            count = 1 + sum(1 for other in index
                            if other != layer.name() and linereach_qgis.nearest_line(index[other], middle)[0] <= tolerance_m)
            values[piece.id()] = [layer.name(), count]
            key = (layer.name(), count)
            kilometres[key] = kilometres.get(key, 0) + geometry.length() / 1000
        fill_fields(pieces, ["source", "on_maps"], values)
        parts.append(pieces)
    merged = processing.run("native:mergevectorlayers", {"LAYERS": parts, "CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:extractbyexpression", {
        "INPUT": merged, "EXPRESSION": '"on_maps" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    result = processing.run("native:retainfields", {
        "INPUT": result, "FIELDS": ["source", "on_maps"], "OUTPUT": "memory:"})["OUTPUT"]
    result.setName("line_completeness")
    return result, kilometres


def grid(buildings, dwellings_field: str, cell_m: int, grid_crs: str, min_buildings: int):
    """Grid of zones with no individual buildings: the buildings counted by the cells of the grid.

    buildings must have the field urgency. A cell with fewer buildings than min_buildings carries no numbers.
    Gives back the layer of cells and the numbers for the run report.
    """
    to_grid = QgsCoordinateTransform(buildings.crs(), QgsCoordinateReferenceSystem(grid_crs), QgsProject.instance())
    cells = {}                               # lower-left corner of the cell -> [buildings, dwellings, most urgent class]
    for building in buildings.getFeatures():
        point = building.geometry().pointOnSurface()
        point.transform(to_grid)
        cell = core.grid_cell(point.asPoint().x(), point.asPoint().y(), cell_m)
        row = cells.setdefault(cell, [0, 0, 5])
        row[0] += 1
        row[1] += building[dwellings_field]
        row[2] = min(row[2], building["urgency"])
    hidden = core.cells_to_hide({("all", cell): cells[cell][:2] for cell in cells}, ["all"], sorted(cells), min_buildings)
    result = QgsVectorLayer(f"Polygon?crs={grid_crs}&field=cell:string(20)&field=buildings:integer"
                            "&field=dwellings:integer&field=urgency:integer", "grid_1km", "memory")
    squares = []
    for (x0, y0), row in sorted(cells.items()):
        square = QgsFeature(result.fields())
        square.setGeometry(QgsGeometry.fromRect(QgsRectangle(x0, y0, x0 + cell_m, y0 + cell_m)))
        if ("all", (x0, y0)) in hidden:
            square.setAttributes([core.cell_code(x0, y0), None, None, None])
        else:
            square.setAttributes([core.cell_code(x0, y0)] + row)
        squares.append(square)
    result.dataProvider().addFeatures(squares)
    result.updateExtents()
    if sum(row[0] for row in cells.values()) != buildings.featureCount():
        raise ValueError("the buildings of the cells do not add up to the buildings of the layer")
    return result, {"cells": len(cells), "cells shown": len(cells) - len(hidden)}


def grid_raster(grid_layer, field: str, cell_m: int, no_data: int, raster_file: str) -> None:
    """One raster of the grid: a pixel for every cell, the value of the field in it, no_data where a cell has no number."""
    extent = grid_layer.extent()
    frame = f"{extent.xMinimum()},{extent.xMaximum()},{extent.yMinimum()},{extent.yMaximum()} [{grid_layer.crs().authid()}]"
    with_numbers = processing.run("native:extractbyexpression", {
        "INPUT": grid_layer, "EXPRESSION": '"buildings" IS NOT NULL', "OUTPUT": "memory:"})["OUTPUT"]
    processing.run("gdal:rasterize", {
        "INPUT": with_numbers, "FIELD": field, "UNITS": 1, "WIDTH": cell_m, "HEIGHT": cell_m,   # 1: the size of a pixel in metres
        "EXTENT": frame, "NODATA": no_data, "INIT": no_data, "OUTPUT": raster_file})
