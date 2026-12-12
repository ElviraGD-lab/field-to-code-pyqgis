# Data passport

This folder holds the data the lessons use that are not openly published, so the lessons built on them do not depend on any other repository or service. Open layers are downloaded in the lessons from those who maintain them. This file says, for every dataset, where it comes from, under which conditions it may be used and how it should be read.

The data of this folder are not part of the LineReach tool. The tool reads its layers as inputs and keeps no place-specific data of its own.

## Files in this folder

| File | Size | What it is | Source | Conditions and attribution |
|---|---|---|---|---|
| `sepa_112_trees_powerlines_2012_2026.csv` | 32,847 rows, 5 columns | Incidents handled by the 112 emergency service of Asturias, by day, municipality (`Concejo`), locality (`Localidad`) and type: fallen tree; tree or branch on a road or vehicle; tree or branch on a power line; fallen power line or pole; loss of electricity supply. 78 municipalities, 2012-06-15 to 2026-11-19, 35,461 incident records. Separator `;`, UTF-8 with BOM, dates as DD/MM/YYYY. Unchanged copy of the file received | Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias, answer of 2026-11-24 to a request for access to public information | Reuse allowed with the attribution «Fuente: Servicio de Emergencias del Principado de Asturias (SEPA) – 112 Asturias. Extracción de 19/11/2026.», without changing the meaning of the data |

SHA-256 of `sepa_112_trees_powerlines_2012_2026.csv`: `4d9284d22c24471165e1af2bd80f72f6340c844b9fc2b10b5ff205e77c4f893f`.

## How to read the 112 file

- These are calls and incidents handled by 112, not verified damage.
- One row is one day, place and type; the column `Número de incidencias` says how many incidents it holds (from 1 to 19). The total is the sum of this column, not the number of rows.
- One incident can appear under several types, so the number of distinct incidents is between 25,908 and 35,461.
- "Falta de suministro eléctrico" counts only calls to 112; it is not a register of power outages.
- 2012 starts on 15 June; 2026 ends on 19 November.
- The locality field is filled in 71 % of the rows and is not normalised.
- Three municipality names are written differently from other open data: «Franco (El)» / «El Franco», «Regueras (Las)» / «Las Regueras», «San Martín del Rey Aurelio» / «Samartín del Rei Aurelio».
