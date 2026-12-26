"""LineReach QGIS layer: functions that work with QGIS layers and geometries.

A module: it only defines functions, and prints nothing.
The rules that need no map live in the core, linereach_core.py, next to this file.
"""

from qgis.core import QgsFeature, QgsFeatureRequest, QgsGeometry, QgsSpatialIndex, QgsVectorLayer


def find_by_code(layer: QgsVectorLayer, code_field: str, code: int) -> QgsFeature:
    """The one feature of the layer whose code field equals the code.

    Stops with a clear message if the layer has no such field,
    or if the code matches no feature or more than one.
    """
    if code_field not in layer.fields().names():
        raise ValueError(f"{layer.name()}: no field {code_field}, the fields are {layer.fields().names()}")
    request = QgsFeatureRequest().setFilterExpression(f'"{code_field}" = {code}')
    found = list(layer.getFeatures(request))
    if len(found) != 1:
        raise ValueError(f"{layer.name()}: {len(found)} features with {code_field} = {code}, expected exactly 1")
    return found[0]


def nearest_line(index: QgsSpatialIndex, geometry: QgsGeometry) -> tuple[float, int]:
    """Distance in metres from geometry to the nearest line of the index, and the id of that line.

    The index must store the geometries of the lines (flag FlagStoreFeatureGeometries),
    and the geometry must be in the same projected CRS as the lines.
    """
    ids = index.nearestNeighbor(geometry, 1)
    return min([(index.geometry(line_id).distance(geometry), line_id) for line_id in ids])
