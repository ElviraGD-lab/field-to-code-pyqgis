"""LineReach algorithm for QGIS Processing: all the results of the tool for one municipality, in one run.

A module: it defines the algorithm, and prints nothing.
The calculations are the functions of the results module (linereach_results.py); the distance and the band
come from the algorithm "Distance to power lines" (linereach_algorithm.py). The run writes its results
to a folder as new files, and a run report with them.
"""

from datetime import datetime
from pathlib import Path
import csv
import platform

import processing
from qgis.core import (
    Qgis,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterCrs,
    QgsProcessingParameterField,
    QgsProcessingParameterFolderDestination,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterNumber,
    QgsProcessingParameterString,
    QgsProcessingParameterVectorLayer,
)

from . import linereach_core as core
from . import linereach_results as results
from .linereach_algorithm import BANDS_FILE, TOOL_FOLDER, TOOL_VERSION, describe_layer, sha256_of

SPEEDS_FILE = TOOL_FOLDER / "config" / "road_speeds.csv"
URGENCY_FILE = TOOL_FOLDER / "config" / "urgency_matrix.csv"

MIN_BUILDINGS = 5                        # fewer residential buildings than this: the number is not shown
CELL_M = 1000                            # the European 1 km grid
GRID_CRS = "EPSG:3035"                   # ETRS89-LAEA Europe, the CRS of the European grid
NO_DATA = -1                             # value of a raster pixel with no number
PIECE_M = 10                             # completeness map: length of a piece of line, metres
TOLERANCE_M = 10                         # completeness map: a line of another layer this near is the same line
RESULT_FILES = ["buildings.gpkg", "sections.gpkg", "grid.gpkg", "grid_urgency.tif", "grid_dwellings.tif",
                "table_by_subarea.csv", "completeness.gpkg", "run_report.txt"]


def save_layer(layer, path: Path) -> None:
    """Save a memory layer to a new GeoPackage file, under the name of the layer."""
    processing.run("native:package", {"LAYERS": [layer], "OUTPUT": str(path), "OVERWRITE": False})


class Municipality(QgsProcessingAlgorithm):
    """All the results of the tool for one municipality, in one run."""

    def name(self):
        return "municipality"

    def displayName(self):
        return "All results for one municipality"

    def shortHelpString(self):
        return ("For one municipality, in one run: the residential buildings with the distance to the nearest "
                "power line, the distance band, the travel time of a fire engine by day and by night and the "
                "urgency class; the lines cut into sections with the buildings near them; the grid of zones "
                "with no individual buildings, as a layer and as two rasters; the table by sub-area, if a layer "
                "of sub-areas is given; the completeness map of the line data, if two or more line layers are "
                "given; and the run report. Roads: the layer lines of an OpenStreetMap extract. Fire stations: "
                "points with the fields name, service and hours. The results are written to a folder as new "
                "files; the run stops if the folder already holds a file with one of their names.")

    def createInstance(self):
        return Municipality()

    def flags(self):
        return super().flags() | Qgis.ProcessingAlgorithmFlag.NoThreading

    def initAlgorithm(self, config=None):
        polygons = [Qgis.ProcessingSourceType.VectorPolygon]
        self.addParameter(QgsProcessingParameterVectorLayer("BOUNDARY", "Municipality boundary", polygons))
        self.addParameter(QgsProcessingParameterVectorLayer("BUILDINGS", "Residential buildings", polygons))
        self.addParameter(QgsProcessingParameterField(
            "DWELLINGS", "Field with the number of dwellings", "numberOfDwellings", "BUILDINGS",
            Qgis.ProcessingFieldParameterDataType.Numeric))
        self.addParameter(QgsProcessingParameterMultipleLayers(
            "LINES", "Power line layers", Qgis.ProcessingSourceType.VectorLine))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "ROADS", "Roads: the layer lines of an OpenStreetMap extract", [Qgis.ProcessingSourceType.VectorLine]))
        self.addParameter(QgsProcessingParameterVectorLayer(
            "STATIONS", "Fire stations", [Qgis.ProcessingSourceType.VectorPoint]))
        self.addParameter(QgsProcessingParameterString("SERVICE", "Fire service responsible for the municipality"))
        self.addParameter(QgsProcessingParameterVectorLayer("SUBAREAS", "Sub-areas", polygons, optional=True))
        self.addParameter(QgsProcessingParameterField(
            "SUBAREA_NAME", "Field with the name of the sub-area", None, "SUBAREAS", optional=True))
        self.addParameter(QgsProcessingParameterCrs("CRS", "Projected CRS of the run", "EPSG:25830"))
        self.addParameter(QgsProcessingParameterNumber(
            "MARGIN", "Margin for roads and fire stations, metres", Qgis.ProcessingNumberParameterType.Double, 20000))
        self.addParameter(QgsProcessingParameterNumber(
            "SECTION", "Length of a line section, metres", Qgis.ProcessingNumberParameterType.Double, 500))
        self.addParameter(QgsProcessingParameterString(
            "NOTE", "Area and data dates, for the run report", optional=True))
        self.addParameter(QgsProcessingParameterFolderDestination("FOLDER", "Folder for the results"))

    def processAlgorithm(self, parameters, context, feedback):
        # Take the data
        given = {name: self.parameterAsVectorLayer(parameters, name, context)
                 for name in ["BOUNDARY", "BUILDINGS", "ROADS", "STATIONS", "SUBAREAS"]}
        line_layers = self.parameterAsLayerList(parameters, "LINES", context)
        dwellings_field = self.parameterAsString(parameters, "DWELLINGS", context)
        subarea_field = self.parameterAsString(parameters, "SUBAREA_NAME", context)
        service = self.parameterAsString(parameters, "SERVICE", context)
        crs = self.parameterAsCrs(parameters, "CRS", context)
        margin_m = self.parameterAsDouble(parameters, "MARGIN", context)
        section_m = self.parameterAsDouble(parameters, "SECTION", context)
        note = self.parameterAsString(parameters, "NOTE", context)
        folder = Path(self.parameterAsString(parameters, "FOLDER", context))
        bands = core.read_bands(BANDS_FILE)
        speeds = core.read_speeds(SPEEDS_FILE)
        urgency = core.read_urgency(URGENCY_FILE)

        # Check the input
        if crs.isGeographic():
            raise QgsProcessingException(f"{crs.authid()} is in degrees: give a projected CRS in metres")
        if not line_layers:
            raise QgsProcessingException("no power line layer given")
        if given["BOUNDARY"].featureCount() != 1:
            raise QgsProcessingException(f"the boundary has {given['BOUNDARY'].featureCount()} features, expected exactly 1")
        if given["SUBAREAS"] is not None and not subarea_field:
            raise QgsProcessingException("sub-areas are given without the field with their names")
        if sorted(urgency) != [band.band for band in bands]:
            raise QgsProcessingException("the urgency matrix and the bands file have different distance bands")
        folder.mkdir(parents=True, exist_ok=True)
        present = [name for name in RESULT_FILES if (folder / name).exists()]
        if present:
            raise QgsProcessingException(f"{folder} already holds {present}: give an empty folder")

        # Select: every layer in the CRS of the run; the conductors inside substations left out
        def in_run_crs(layer):
            copy = processing.run("native:reprojectlayer", {"INPUT": layer, "TARGET_CRS": crs, "OUTPUT": "memory:"})["OUTPUT"]
            copy.setName(layer.name())
            return copy

        boundary = in_run_crs(given["BOUNDARY"])
        buildings = in_run_crs(given["BUILDINGS"])
        lines = []
        left_out = {}                            # layer name -> conductors inside substations that are left out
        for layer in line_layers:
            kept, left_out[layer.name()] = results.overhead_lines(in_run_crs(layer))
            lines.append(kept)

        # Calculate
        try:
            feedback.pushInfo("distance and band")
            layer = processing.run("linereach:distances", {
                "BUILDINGS": buildings, "LINES": lines, "CRS": crs, "NOTE": note,
                "OUTPUT": "memory:", "REPORT": "TEMPORARY_OUTPUT"})["OUTPUT"]
            feedback.setProgress(15)
            feedback.pushInfo("travel time")
            layer, time_numbers = results.travel_times(
                layer, boundary, given["ROADS"], given["STATIONS"], service, margin_m, speeds)
            feedback.setProgress(60)
            feedback.pushInfo("urgency class and line sections")
            layer, sections, urgency_numbers = results.urgency_and_sections(
                layer, lines, section_m, bands, urgency, dwellings_field)
            feedback.setProgress(75)
            feedback.pushInfo("grid")
            grid, grid_numbers = results.grid(layer, dwellings_field, CELL_M, GRID_CRS, MIN_BUILDINGS)
            table = None
            if given["SUBAREAS"] is not None:
                feedback.pushInfo("table by sub-area")
                table, table_numbers = results.table_by_subarea(
                    layer, in_run_crs(given["SUBAREAS"]), subarea_field, bands, dwellings_field, MIN_BUILDINGS)
            completeness = None
            if len(lines) > 1:
                feedback.pushInfo("completeness map")
                completeness, kilometres = results.completeness(lines, boundary, PIECE_M, TOLERANCE_M)
            feedback.setProgress(90)
        except ValueError as error:
            raise QgsProcessingException(str(error)) from None

        # Check the result
        if layer.featureCount() != given["BUILDINGS"].featureCount():
            raise QgsProcessingException(f"{layer.featureCount()} buildings in the result, {given['BUILDINGS'].featureCount()} given")
        by_class = urgency_numbers["by class"]
        classes = sorted(by_class)
        hidden = core.cells_to_hide({("all", number): by_class[number] for number in classes}, ["all"], classes, MIN_BUILDINGS)
        class_text = ", ".join(
            f"class {number}: not shown" if ("all", number) in hidden
            else f"class {number}: {by_class[number][0]} buildings, {by_class[number][1]} dwellings" for number in classes)
        band_counts = core.count_by_band([building["band"] for building in layer.getFeatures()])
        summary = [
            f"buildings: {layer.featureCount()}; by band: {dict(sorted(band_counts.items()))}",
            (f"travel time: stations by day {time_numbers['stations by day']}, by night {time_numbers['stations by night']}; "
             f"{time_numbers['road segments']} road segments, {time_numbers['graph nodes']} nodes, {time_numbers['graph edges']} edges; "
             f"buildings with a travel time: {time_numbers['buildings with a travel time']}"),
            f"urgency: {class_text}",
            (f"line sections: {urgency_numbers['sections']} of at most {section_m:g} m, "
             f"{urgency_numbers['sections with buildings']} with buildings near them; "
             f"buildings near a line: {urgency_numbers['buildings near a line']}"),
            f"grid: {grid_numbers['cells']} cells with residential buildings, {grid_numbers['cells shown']} shown",
        ]
        if table is not None:
            summary.append(f"table by sub-area: {table_numbers['rows']} rows, {table_numbers['hidden rows']} hidden")
        if completeness is not None:
            for source in [line.name() for line in lines]:
                row = {count: km for (name, count), km in kilometres.items() if name == source}
                summary.append(f"completeness, {source}: " + ", ".join(
                    f"on {count} of {len(lines)} layers {row[count]:.1f} km" for count in sorted(row, reverse=True)))
        for line in summary:
            feedback.pushInfo(line)

        # Save
        save_layer(layer, folder / "buildings.gpkg")
        save_layer(sections, folder / "sections.gpkg")
        save_layer(grid, folder / "grid.gpkg")
        for field in ["urgency", "dwellings"]:
            results.grid_raster(grid, field, CELL_M, NO_DATA, str(folder / f"grid_{field}.tif"))
        if table is not None:
            with open(folder / "table_by_subarea.csv", "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(table[0].keys()))
                writer.writeheader()
                writer.writerows(table)
        if completeness is not None:
            save_layer(completeness, folder / "completeness.gpkg")
        report = [
            "LineReach run report",
            f"tool: LineReach {TOOL_VERSION}, algorithm {self.id()}",
            f"run: {datetime.now().astimezone().isoformat(timespec='seconds')}",
            f"QGIS: {Qgis.version()}",
            f"Python: {platform.python_version()}",
            f"area and data dates: {note or 'not given'}",
            f"CRS of the run: {crs.authid()}",
            f"boundary: {describe_layer(given['BOUNDARY'], 1)}",
            f"buildings: {describe_layer(given['BUILDINGS'], given['BUILDINGS'].featureCount())}; dwellings field {dwellings_field}",
        ]
        report += [f"lines: {describe_layer(line, line.featureCount())}; "
                   f"conductors inside substations left out: {left_out[line.name()]}" for line in line_layers]
        report.append(f"roads: {describe_layer(given['ROADS'], given['ROADS'].featureCount())}")
        report.append(f"fire stations: {describe_layer(given['STATIONS'], given['STATIONS'].featureCount())}; service {service}")
        if given["SUBAREAS"] is not None:
            report.append(f"sub-areas: {describe_layer(given['SUBAREAS'], given['SUBAREAS'].featureCount())}; name field {subarea_field}")
        report.append(f"settings: margin {margin_m:g} m, line section {section_m:g} m, grid cell {CELL_M} m in {GRID_CRS}, "
                      f"numbers below {MIN_BUILDINGS} buildings not shown")
        report += [f"settings: config/{path.name}, SHA-256 {sha256_of(path)}" for path in [BANDS_FILE, SPEEDS_FILE, URGENCY_FILE]]
        report += [f"result: {line}" for line in summary]
        report.append(f"files: {[name for name in RESULT_FILES if (folder / name).exists()] + ['run_report.txt']}")
        report_path = folder / "run_report.txt"
        report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
        feedback.setProgress(100)
        return {"FOLDER": str(folder), "REPORT": str(report_path)}
