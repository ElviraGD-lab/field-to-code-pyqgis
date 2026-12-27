# The map of distance bands ready to hand over: an A4 sheet with a title, the map, a legend,
# a scale bar and the attributions of every data source. Kept in the project as the layout
# "LineReach bands" and exported to output/lena_bands.pdf (the draft of the layout script is replaced).
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open and the layers
# buildings_points, lines_btn, lines_osm, lines_ideas and boundary in the project.
# Line colours: ColorBrewer, scheme Paired (colorbrewer2.org).

from pathlib import Path

from qgis.core import (Qgis, QgsFillSymbol, QgsLayoutExporter, QgsLayoutItemLabel,
                       QgsLayoutItemLegend, QgsLayoutItemMap, QgsLayoutItemScaleBar,
                       QgsLayoutPoint, QgsLayoutSize, QgsLineSymbol, QgsPrintLayout, QgsProject)

# Take the data
layout_name = "LineReach bands"
page_width_mm = 210                      # A4, portrait
page_height_mm = 297
margin_mm = 10
title_text = "Lena: residential buildings by distance to the nearest power line"
map_top_mm = 20
map_height_mm = 180
legend_below_map_mm = 4                  # from the bottom edge of the map down to the legend,
scale_bar_below_map_mm = 52              # to the scale bar
credits_below_map_mm = 70                # and to the attributions
map_layers = ["buildings_points", "lines_btn", "lines_osm", "lines_ideas", "boundary"]  # the first is drawn on top
line_colours = {"lines_btn": "#1f78b4", "lines_osm": "#33a02c", "lines_ideas": "#6a3d9a"}
legend_names = {
    "buildings_points": "Residential buildings, distance to the nearest line",
    "lines_btn": "Power lines, BTN",
    "lines_osm": "Power lines, OpenStreetMap",
    "lines_ideas": "Power lines, IDEAS 1:5000",
    "boundary": "Municipal boundary",
}
km_per_segment = 2
segments = 3
credit_lines = [
    "Derived from Dirección General del Catastro, INSPIRE Buildings, 2026-08-21",
    "Obra derivada de BTN 2026 CC-BY 4.0 ign.es",
    "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
    "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 "
    "(Líneas eléctricas, Mapa Topográfico de Asturias 1:5.000, vuelo 2003)",
    "Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 "
    "(Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN)",
]
target_crs = "EPSG:25830"                # ETRS89 / UTM zone 30N, metres

project = QgsProject.instance()
pdf_file = Path(project.homePath()) / "output" / "lena_bands.pdf"

# Check the input
layers = []
for name in map_layers:
    found = project.mapLayersByName(name)
    if not found:
        raise ValueError(f"the project has no layer {name}")
    if found[0].crs().authid() != target_crs:
        raise ValueError(f"{name} is in {found[0].crs().authid()}, expected {target_crs}")
    layers.append(found[0])
boundary = layers[-1]
if sorted(legend_names) != sorted(map_layers):
    raise ValueError("every layer on the map needs a name in the legend")
print(f"layers on the map: {', '.join(map_layers)}")

# Calculate
for layer in layers:
    if layer.name() in line_colours:
        layer.renderer().setSymbol(QgsLineSymbol.createSimple({
            "color": line_colours[layer.name()],
            "width": "0.4",                  # millimetres on the map
        }))
        layer.triggerRepaint()
boundary.renderer().setSymbol(QgsFillSymbol.createSimple({
    "style": "no",                           # no fill: only the outline
    "outline_color": "#000000",
    "outline_width": "0.4",
}))
boundary.triggerRepaint()

manager = project.layoutManager()
old_layout = manager.layoutByName(layout_name)
if old_layout:
    manager.removeLayout(old_layout)
    print(f"the old layout {layout_name} removed from the project")
layout = QgsPrintLayout(project)
layout.initializeDefaults()
layout.setName(layout_name)
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(page_width_mm, page_height_mm))

title = QgsLayoutItemLabel(layout)
title.setText(title_text)
title_format = title.textFormat()
title_format.setSize(12)                 # points
title.setTextFormat(title_format)
layout.addLayoutItem(title)
title.attemptMove(QgsLayoutPoint(margin_mm, margin_mm))
title.adjustSizeToText()

map_width_mm = page_width_mm - 2 * margin_mm
map_item = QgsLayoutItemMap(layout)
map_item.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm))
map_item.attemptResize(QgsLayoutSize(map_width_mm, map_height_mm))
map_item.setLayers(layers)
map_item.zoomToExtent(boundary.extent())
layout.addLayoutItem(map_item)

legend = QgsLayoutItemLegend(layout)
legend.setLinkedMap(map_item)
legend.setSyncMode(Qgis.LegendSyncMode.Manual)
legend_root = legend.model().rootGroup()
for layer in project.mapLayers().values():
    if layer not in layers:
        legend_root.removeLayer(layer)
for layer in layers:
    node = legend_root.findLayer(layer)
    node.setUseLayerName(False)          # the legend gets its own name; the layer keeps its name
    node.setName(legend_names[layer.name()])
    legend.model().refreshLayerLegend(node)  # rebuild the lines of this layer in the legend
legend.setTitle("")
legend.setColumnCount(2)
layout.addLayoutItem(legend)
legend.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + legend_below_map_mm))

scale_bar = QgsLayoutItemScaleBar(layout)
scale_bar.setStyle("Single Box")
scale_bar.setLinkedMap(map_item)
scale_bar.applyDefaultSize(Qgis.DistanceUnit.Kilometers)
scale_bar.setUnitsPerSegment(km_per_segment)
scale_bar.setNumberOfSegments(segments)
scale_bar.setNumberOfSegmentsLeft(0)
scale_bar.setUnitLabel("km")
layout.addLayoutItem(scale_bar)
scale_bar.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + scale_bar_below_map_mm))

credits = QgsLayoutItemLabel(layout)
credits.setText("\n".join(credit_lines))
credits_format = credits.textFormat()
credits_format.setSize(7)                # points
credits.setTextFormat(credits_format)
layout.addLayoutItem(credits)
credits.attemptMove(QgsLayoutPoint(margin_mm, map_top_mm + map_height_mm + credits_below_map_mm))
credits.adjustSizeToText()
manager.addLayout(layout)

# Check the result
expected_scale = max(boundary.extent().width() / (map_width_mm / 1000),
                     boundary.extent().height() / (map_height_mm / 1000))
if abs(map_item.scale() - expected_scale) > 1:
    raise ValueError(f"scale 1:{map_item.scale():.0f}, expected 1:{expected_scale:.0f}")
shown = [node.name() for node in legend.model().rootGroup().children()]
if sorted(shown) != sorted(legend_names.values()):
    raise ValueError(f"the legend shows {shown}")
for name in map_layers:
    if not project.mapLayersByName(name):
        raise ValueError(f"the layer {name} has lost its name in the project")
if credits.text().split("\n") != credit_lines:
    raise ValueError("the attributions on the sheet are not the attributions of the data")
bottom_mm = credits.positionWithUnits().y() + credits.sizeWithUnits().height()
if bottom_mm > page_height_mm - margin_mm:
    raise ValueError(f"the attributions end at {bottom_mm:.0f} mm, below the margin")
print(f"layout {layout.name()}: map {map_width_mm} x {map_height_mm} mm, scale 1:{round(map_item.scale())}")
print(f"legend: {len(shown)} entries; scale bar: {segments} x {km_per_segment} km; "
      f"attributions: {len(credit_lines)} lines, end at {bottom_mm:.0f} mm")

# Save
result = QgsLayoutExporter(layout).exportToPdf(str(pdf_file), QgsLayoutExporter.PdfExportSettings())
if result != QgsLayoutExporter.Success:
    raise ValueError(f"the PDF was not written: {result}")
print(f"saved: {pdf_file.name}, {pdf_file.stat().st_size // 1024} KB")
