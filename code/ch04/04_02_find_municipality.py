# Find one municipality in the municipalities layer by its INE code
# and select it on the map.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open
# and the municipalities layer in the project.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).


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


# Take the data
layer_name = "municipalities"
code_field = "CODIGO_INE"        # INE municipality code, used by most Spanish open data
municipality_code = 33033        # Lena

layers = QgsProject.instance().mapLayersByName(layer_name)

# Check the input
if not layers:
    raise ValueError(f"the project has no layer {layer_name}: run the municipalities script first")
municipalities = layers[0]
if not municipalities.isValid():
    raise ValueError(f"the layer {layer_name} did not load: check the internet connection")
print(f"{municipalities.name()}: {municipalities.featureCount()} features")

# Select
municipality = find_by_code(municipalities, code_field, municipality_code)
municipalities.selectByIds([municipality.id()])

# Check the result
print(f"{code_field} {municipality_code}: {municipality['CONCEJO']} ({municipality['CONCEYU']}), feature id {municipality.id()}")
print(f"selected in the layer: {municipalities.selectedFeatureCount()}")
