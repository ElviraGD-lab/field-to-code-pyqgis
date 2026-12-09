# Recount the numbers of the prologue from the 112 table of Asturias.
# Run it from the Python Console editor (Run Script) after saving it,
# with the project linereach_lena.qgz open.
# Source: Servicio de Emergencias del Principado de Asturias (SEPA) - 112 Asturias,
# extraction of 19/11/2026. Calls handled by 112, not verified damage.

import csv
import importlib
from pathlib import Path

import linereach_core as core

importlib.reload(core)   # while we are still editing the core: always use the saved version

# Take the data
project_folder = Path(QgsProject.instance().homePath())          # .../linereach_lena
calls_file = project_folder / "data" / "sepa_112_trees_powerlines_2012_2026.csv"
columns = ["Fecha", "Concejo", "Localidad", "Tipo de incidencia", "Número de incidencias"]
municipality = "Lena"

with open(calls_file, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f, delimiter=";")
    if reader.fieldnames != columns:
        raise ValueError(f"{calls_file.name}: the columns must be {columns}, found {reader.fieldnames}")
    rows = list(reader)

# Check the input
print(f"{calls_file.name}: {len(rows)} rows")
print(f"first row: {rows[0]}")

# Calculate
total = 0                       # all incidents
by_municipality = {}            # municipality -> incidents
by_type = {}                    # type -> incidents in Asturias
local_by_type = {}              # type -> incidents in our municipality
local_rows = 0                  # rows of our municipality
dates = []                      # dates as year-month-day
for line_number, row in enumerate(rows, start=2):
    where = f"{calls_file.name}, line {line_number}"
    count = core.to_number(row["Número de incidencias"], where)
    if count is None or count < 1:
        raise ValueError(f"{where}: the number of incidents must be 1 or more")
    count = int(count)

    total = total + count
    name = row["Concejo"]
    by_municipality[name] = by_municipality.get(name, 0) + count
    incident_type = row["Tipo de incidencia"]
    by_type[incident_type] = by_type.get(incident_type, 0) + count
    if name == municipality:
        local_rows = local_rows + 1
        local_by_type[incident_type] = local_by_type.get(incident_type, 0) + count

    day, month, year = row["Fecha"].split("/")
    dates.append(f"{year}-{month}-{day}")

# Check the result
print(f"{total} incidents in {len(by_municipality)} municipalities, from {min(dates)} to {max(dates)}")
print(f"{municipality}: {by_municipality.get(municipality, 0)} incidents in {local_rows} rows")
for incident_type in by_type:
    print(f"  {incident_type}: {by_type[incident_type]} in Asturias, {local_by_type.get(incident_type, 0)} in {municipality}")
print(f"sum of the types: {sum(by_type.values())} in Asturias, {sum(local_by_type.values())} in {municipality}")
print(f"sum of the municipalities: {sum(by_municipality.values())}")
print("Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.")
