# Area of one municipality, measured three ways, against the official figure.
# Run it from the Python Console editor (Run Script), with linereach_lena.qgz open,
# after the municipality search script (it provides find_by_code).
# Origen de los datos: Administración del Principado de Asturias, CC BY 4.0 (Unidades Administrativas, 2026); límites municipales: Instituto Geográfico Nacional (IGN).
# Official area: SADEI, Evolución de la superficie municipal, 2026 (from IGN boundary lines,
# ETRS89 Lambert Azimuthal Equal Area), Lena 318.196 km2.


def area_km2(geometry: QgsGeometry, crs: QgsCoordinateReferenceSystem) -> float:
    """Area of a geometry on the ellipsoid of its coordinate reference system, in km2."""
    distance_area = QgsDistanceArea()
    distance_area.setSourceCrs(crs, QgsProject.instance().transformContext())
    distance_area.setEllipsoid(crs.ellipsoidAcronym())
    return distance_area.measureArea(geometry) / 1_000_000


# Take the data
municipality_code = 33033        # Lena
official_km2 = 318.196           # SADEI 2026
laea = QgsCoordinateReferenceSystem("EPSG:3035")   # ETRS89 / LAEA Europe, equal area

municipalities = QgsProject.instance().mapLayersByName("municipalities")[0]
crs = municipalities.crs()

# Check the input
print(f"{municipalities.name()}: {municipalities.featureCount()} features, {crs.authid()}, ellipsoid {crs.ellipsoidAcronym()}")

# Select
municipality = find_by_code(municipalities, "CODIGO_INE", municipality_code)
geometry = municipality.geometry()

# Calculate
plane_km2 = geometry.area() / 1_000_000
geometry_laea = QgsGeometry(geometry)
geometry_laea.transform(QgsCoordinateTransform(crs, laea, QgsProject.instance()))
laea_km2 = geometry_laea.area() / 1_000_000
ellipsoid_km2 = area_km2(geometry, crs)

# Check the result
print(f"{municipality['CONCEJO']} ({municipality_code})")
for name, value in [("plane, UTM 30N", plane_km2), ("plane, LAEA Europe", laea_km2), ("ellipsoid", ellipsoid_km2)]:
    print(f"  {name}: {value:.3f} km2, {value - official_km2:+.3f} km2 against the official {official_km2}")
