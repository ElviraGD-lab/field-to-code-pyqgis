# Load the municipalities of Asturias from the IDEAS web service (WFS)
# and add them to the open QGIS project.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open.
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).

# Take the data
url = "https://sig.asturias.es/servicios/services/UnidadesAdministrativas/MapServer/WFSServer"
uri = f"url='{url}' typename='UnidadesAdministrativas:Concejos' srsname='EPSG:25830' version='2.0.0'"
layer_name = "municipalities"
project = QgsProject.instance()

if project.mapLayersByName(layer_name):
    print(f"the project already has the layer {layer_name}: nothing to add")
else:
    municipalities = QgsVectorLayer(uri, layer_name, "WFS")

    # Check the input
    if not municipalities.isValid():
        raise ValueError(f"the layer {layer_name} did not load: check the internet connection and the address {url}")

    # Check the result
    print(f"{municipalities.name()}: {municipalities.featureCount()} features, {municipalities.crs().authid()}, provider {municipalities.providerType()}")
    print(f"fields: {municipalities.fields().names()}")

    # Save
    project.addMapLayer(municipalities)
    print("added to the project: save the project to keep it")
