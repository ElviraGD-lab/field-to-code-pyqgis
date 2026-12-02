# Lesson 2.2: ask the open QGIS project about itself.
# Run it from the Python Console editor with the project linereach_lena.qgz open.

print(QgsProject.instance().fileName())
print(QgsProject.instance().homePath())
print(QgsProject.instance().crs().authid())
