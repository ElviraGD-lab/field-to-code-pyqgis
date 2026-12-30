"""LineReach algorithm for QGIS Processing: distance from every residential building to the nearest power line.

A module: it defines the algorithm and its provider, and prints nothing.
The calculation uses the core (linereach_core.py) and the QGIS layer module (linereach_qgis.py) next to this file.
Every run writes a run report: what was run, on which files, with which settings.
"""

from datetime import datetime
from pathlib import Path
import configparser
import hashlib
import platform

from qgis.core import (
    Qgis,
    QgsFeature,
    QgsFeatureRequest,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterFileDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterString,
    QgsProcessingProvider,
    QgsProviderRegistry,
    QgsSpatialIndex,
)
from qgis.PyQt.QtCore import QMetaType

from . import linereach_core as core
from . import linereach_qgis
from . import linereach_results as results

TOOL_FOLDER = Path(__file__).resolve().parent
BANDS_FILE = TOOL_FOLDER / "config" / "distance_bands.csv"

# The version of LineReach is written in one place, metadata.txt, as PEP 440 writes it:
# "0.4.dev0" is the work towards version 0.4.
metadata = configparser.ConfigParser()
if not metadata.read(TOOL_FOLDER / "metadata.txt", encoding="utf-8"):
    raise FileNotFoundError(f"no metadata.txt in {TOOL_FOLDER}")
TOOL_VERSION = metadata["general"]["version"]


def sha256_of(path: Path) -> str:
    """The SHA-256 checksum of a file, in letters and digits."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe_layer(layer, count: int) -> str:
    """One line of the run report about an input layer: its name, features, file and the checksum of the file."""
    parts = QgsProviderRegistry.instance().decodeUri(layer.providerType(), layer.source())
    path = Path(parts.get("path") or "no file")
    features = f"{count} features" if count >= 0 else "features not counted"
    if not path.is_file():
        return f"{layer.name()}, {features}, not saved in a file"
    return f"{layer.name()}, {features}, file {path.name}, SHA-256 {sha256_of(path)}"


class DistanceToLines(QgsProcessingAlgorithm):
    """For every residential building: the distance to the nearest line of any given layer, its layer and the band."""

    def name(self):
        return "distances"

    def displayName(self):
        return "Distance to power lines"

    def shortHelpString(self):
        return ("For every residential building, the distance in metres from its wall to the nearest line "
                "of any of the given line layers, the name of that layer and the distance band "
                "from config/distance_bands.csv. The distance is measured in the projected CRS of the run. "
                "The run report records the versions, the note on the area and data dates, the input files "
                "with their checksums, the settings and the result.")

    def createInstance(self):
        return DistanceToLines()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            "BUILDINGS", "Residential buildings", [Qgis.ProcessingSourceType.VectorPolygon]))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterCrs(
            "CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Buildings with distance and band"))
        self.addParameter(QgsProcessingParameterFileDestination(
            "REPORT", "Run report", "Text files (*.txt)"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        buildings = self.parameterAsSource(parameters, "BUILDINGS", context)
        buildings_layer = self.parameterAsVectorLayer(parameters, "BUILDINGS", context)
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        report_path = self.parameterAsFileOutput(parameters, "REPORT", context)
        bands = core.read_bands(BANDS_FILE)

        # Check the input
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")

        # Calculate
        request = QgsFeatureRequest().setDestinationCrs(crs, context.transformContext())
        flags = QgsSpatialIndex.Flag.FlagStoreFeatureGeometries
        indexes = {}
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            line_request = QgsFeatureRequest(request)
            expression = results.overhead_filter(layer)
            if expression:
                line_request.setFilterExpression(expression)
            indexes[layer.name()] = QgsSpatialIndex(layer.getFeatures(line_request), flags=flags)
            left_out[layer.name()] = layer.featureCount() - sum(1 for line in layer.getFeatures(line_request))

        fields = QgsFields(buildings.fields())
        fields.append(QgsField("distance_m", QMetaType.Type.Double))
        fields.append(QgsField("line_source", QMetaType.Type.QString))
        fields.append(QgsField("band", QMetaType.Type.Int))
        sink, dest_id = self.parameterAsSink(parameters, "OUTPUT", context, fields, buildings.wkbType(), crs)

        total = buildings.featureCount()
        building_bands = []
        for i, building in enumerate(buildings.getFeatures(request)):
            if feedback.isCanceled():
                break
            geometry = building.geometry()
            distance, source = min((linereach_qgis.nearest_line(index, geometry)[0], name) for name, index in indexes.items())
            band = core.band_for_distance(distance, bands)
            building_bands.append(band)
            feature = QgsFeature(fields)
            feature.setGeometry(geometry)
            feature.setAttributes(building.attributes() + [distance, source, band])
            sink.addFeature(feature, QgsFeatureSink.Flag.FastInsert)
            feedback.setProgress(100 * (i + 1) / total)

        # Check the result
        counts = core.count_by_band(building_bands)
        summary = f"{len(building_bands)} buildings of {total}; buildings by band: {dict(sorted(counts.items()))}"
        feedback.pushInfo(summary)

        # Save
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"buildings: {describe_layer(buildings_layer, total)}",
        ]
        report += [f"lines: {describe_layer(layer, layer.featureCount())}; "
                   f"conductors inside substations left out: {left_out[layer.name()]}" for layer in line_layers]
        report.append(f"settings: config/distance_bands.csv, SHA-256 {sha256_of(BANDS_FILE)}")
        report.append(f"result: {summary}")
        Path(report_path).write_text("\n".join(report) + "\n", encoding="utf-8")
        return {"OUTPUT": dest_id, "REPORT": report_path}


class LineReachProvider(QgsProcessingProvider):
    """The LineReach group in the Processing Toolbox."""

    def id(self):
        return "linereach"

    def name(self):
        return "LineReach"

    def loadAlgorithms(self):
        from .linereach_municipality import Municipality
        self.addAlgorithm(DistanceToLines())
        self.addAlgorithm(Municipality())
