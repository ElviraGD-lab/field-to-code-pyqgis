"""LineReach core: rules and calculations that need no map.

A module: it only defines settings, a class and functions, and prints nothing.
Scripts use it with "import linereach_core as core".
It lives in the tool folder; the scripts folder holds only a pointer to it.
"""

from dataclasses import dataclass
from pathlib import Path
import csv

# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Voltage classes: BTN specification, class 0710 L, field TENSI_0710 (IGN).
# Distance bands: read from the LineReach settings file config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.
# Small numbers: published tables hide cells with fewer than 5 residential
# buildings, and any cell whose value could be found by subtraction (specification, section 7).
# Road speeds: read from the LineReach settings file config/road_speeds.csv:
# legal limits for lorries, Reglamento General de Circulacion, articles 48 and 50
# (assumption A7). Road classes are OpenStreetMap 'highway' values.
# Urgency: read from the LineReach settings file config/urgency_matrix.csv:
# distance band x travel-time band -> class 1 (first) to 5; the values are our choice.
# Grid: the European 1 km grid, Grid_ETRS89-LAEA (INSPIRE D2.8.I.2, section 5.2.1): its cells are counted
# from the origin of EPSG:3035, and a cell is named by its lower-left corner, northing first.


@dataclass
class DistanceBand:
    """One distance band of the bands file.

    A band includes its lower boundary and excludes its upper one;
    to_m is None for the last band, which has no upper boundary.
    """
    band: int
    from_m: float
    to_m: float | None
    label: str

    def contains(self, distance_m: float) -> bool:
        """True if the distance falls into this band."""
        return self.from_m <= distance_m and (self.to_m is None or distance_m < self.to_m)


def strip_width(d_el: float, d_add: float = 3.3, strip_min: float = 5.0) -> float:
    """Width of the strip beside the outer conductor where buildings are not allowed, in metres.

    ITC-LAT 07, section 5.12.2: d_add + d_el, never less than strip_min.
    For reference only: the calculation compares distance bands, not this strip (assumption A1).
    """
    return max(d_add + d_el, strip_min)


def parse_voltage(voltage_tag: str) -> float:
    """Voltage of an OpenStreetMap 'voltage' tag, in kV.

    The tag is in volts; several circuits are separated by ';'.
    The highest voltage is taken, in whatever order the parts are written.
    Stops with ValueError if a part is not a whole number of volts.
    """
    parts = voltage_tag.split(";")
    return max([int(part) for part in parts]) / 1000


def voltage_class(voltage_kv: float) -> str | None:
    """BTN voltage class (field TENSI_0710) of a voltage in kV.

    BTN specification, class 0710 L: 01 below 100 kV, 02 from 100 to 150 kV,
    03 220 kV, 04 400 kV. None for a voltage that fits no class.
    """
    if voltage_kv < 100:
        return "01"
    elif voltage_kv <= 150:
        return "02"
    elif voltage_kv == 220:
        return "03"
    elif voltage_kv == 400:
        return "04"
    else:
        return None


def class_of_tag(voltage_tag: str | None) -> str:
    """BTN voltage class of an OpenStreetMap 'voltage' tag, or why there is none.

    "no tag" when the tag is empty, "unreadable" when a part is not a whole number of volts,
    "other" when the voltage fits no BTN class.
    """
    if not voltage_tag:
        return "no tag"
    try:
        code = voltage_class(parse_voltage(voltage_tag))
    except ValueError:
        return "unreadable"
    if code is None:
        return "other"
    return code


def to_number(text: str, where: str) -> float | None:
    """A number read from a settings file; None if the cell is empty.

    Stops with a clear message if the cell holds something that is not a number.
    """
    text = text.strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"{where}: '{text}' is not a number") from None


def read_bands(path: Path) -> list[DistanceBand]:
    """Distance bands from config/distance_bands.csv, checked before use.

    One DistanceBand per line of the file.
    Stops with a clear message if the file breaks the band rule.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_m", "to_m", "label"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        bands = []
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band_number = to_number(row["band"], where)
            if band_number is None:
                raise ValueError(f"{where}: band is empty")
            bands.append(DistanceBand(
                band=int(band_number),
                from_m=to_number(row["from_m"], where),
                to_m=to_number(row["to_m"], where),
                label=row["label"].strip(),
            ))

    if not bands:
        raise ValueError(f"{path.name}: no bands")
    for number, band in enumerate(bands, start=1):
        where = f"{path.name}, band {band.band}"
        if band.band != number:
            raise ValueError(f"{where}: bands must be numbered 1, 2, 3... in order")
        if band.from_m is None:
            raise ValueError(f"{where}: from_m is empty")
        if number == 1 and band.from_m != 0:
            raise ValueError(f"{where}: the first band must start at 0 m")
        if number > 1 and band.from_m != bands[number - 2].to_m:
            raise ValueError(f"{where}: starts at {band.from_m} m, but the band before ends at {bands[number - 2].to_m} m")
        if number < len(bands) and band.to_m is None:
            raise ValueError(f"{where}: only the last band may have no upper boundary")
        if band.to_m is not None and band.to_m <= band.from_m:
            raise ValueError(f"{where}: to_m must be greater than from_m")
    return bands


def read_speeds(path: Path) -> dict[str, float]:
    """Road speeds from config/road_speeds.csv, checked before use: road class -> km/h.

    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["road_class", "speed_kmh", "legal_type", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        speeds = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            road_class = row["road_class"].strip()
            speed = to_number(row["speed_kmh"], where)
            if road_class == "":
                raise ValueError(f"{where}: road_class is empty")
            if road_class in speeds:
                raise ValueError(f"{where}: the class {road_class} is already in the file")
            if speed is None or speed <= 0:
                raise ValueError(f"{where}: speed_kmh must be a number above 0")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            speeds[road_class] = speed
    if not speeds:
        raise ValueError(f"{path.name}: no speeds")
    return speeds


def road_speed(road_class: str, maxspeed_tag: str | None, speeds: dict[str, float]) -> float | None:
    """Speed of one road segment, km/h: the speed of its class, or its maxspeed tag if that is lower.

    None if the class has no speed in the settings. A maxspeed tag that is not
    a whole number of km/h (for example "ES:urban" or "none") is not used.
    """
    speed = speeds.get(road_class)
    if speed is None:
        return None
    if maxspeed_tag and maxspeed_tag.strip().isdigit():
        speed = min(speed, float(maxspeed_tag.strip()))
    return speed


def read_urgency(path: Path) -> dict[int, list[tuple[float, float | None, int]]]:
    """Urgency matrix from config/urgency_matrix.csv, checked before use.

    Distance band -> its travel-time bands in order, each as (from_min, to_min, urgency_class).
    A time band includes its lower boundary and excludes its upper one;
    to_min is None for the last time band of a distance band.
    Stops with a clear message if a line of the file breaks the rules.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = ["band", "from_min", "to_min", "urgency_class", "source"]
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: the columns must be {columns}, found {reader.fieldnames}")
        urgency = {}
        for line_number, row in enumerate(reader, start=2):
            where = f"{path.name}, line {line_number}"
            band = to_number(row["band"], where)
            from_min = to_number(row["from_min"], where)
            to_min = to_number(row["to_min"], where)
            value = to_number(row["urgency_class"], where)
            if band is None or from_min is None or value is None:
                raise ValueError(f"{where}: band, from_min and urgency_class must be filled")
            if value not in (1, 2, 3, 4, 5):
                raise ValueError(f"{where}: urgency_class must be a whole number from 1 to 5")
            if row["source"].strip() == "":
                raise ValueError(f"{where}: source is empty")
            times = urgency.setdefault(int(band), [])
            expected = times[-1][1] if times else 0
            if from_min != expected:
                raise ValueError(f"{where}: the time band starts at {from_min} min, expected {expected}")
            if to_min is not None and to_min <= from_min:
                raise ValueError(f"{where}: to_min must be greater than from_min")
            times.append((from_min, to_min, int(value)))
    if not urgency:
        raise ValueError(f"{path.name}: no rows")
    for band, times in urgency.items():
        if times[-1][1] is not None:
            raise ValueError(f"{path.name}, band {band}: the last time band must have no upper boundary")
    return urgency


def urgency_class(band: int | None, minutes: float | None,
                  urgency: dict[int, list[tuple[float, float | None, int]]]) -> int | None:
    """Urgency class of a building, 1 (first) to 5, from its distance band and its travel time in minutes.

    None if the matrix has no such distance band. A building that no road reaches
    (minutes is None) is placed in the last, slowest time band of its distance band.
    """
    times = urgency.get(band)
    if times is None:
        return None
    if minutes is None:
        return times[-1][2]
    for from_min, to_min, value in times:
        if from_min <= minutes and (to_min is None or minutes < to_min):
            return value
    return None                           # negative minutes: check the travel time


def grid_cell(x: float, y: float, cell_m: int = 1000) -> tuple[int, int]:
    """Lower-left corner, in metres, of the grid cell that holds the point (x, y).

    The cells are counted from the origin of the CRS of the grid.
    A cell includes its left and lower edges and excludes its right and upper ones.
    """
    return (int(x // cell_m) * cell_m, int(y // cell_m) * cell_m)


def cell_code(x0: int, y0: int) -> str:
    """Code of a 1 km cell of the European grid from its lower-left corner in EPSG:3035.

    Written as INSPIRE writes it: the size, then the northing and the easting in kilometres.
    """
    return f"1kmN{y0 // 1000}E{x0 // 1000}"


def band_for_distance(distance_m: float, bands: list[DistanceBand]) -> int | None:
    """Distance band of a building; None if the distance is negative.

    A band includes its lower boundary and excludes its upper one.
    """
    if distance_m < 0:
        return None
    for band in bands:
        if band.contains(distance_m):
            return band.band
    return None                           # no band: check the band boundaries


def count_by_band(building_bands: list[int | None]) -> dict[int | None, int]:
    """Number of buildings in each band."""
    counts = {}
    for band in building_bands:
        counts[band] = counts.get(band, 0) + 1
    return counts

def cells_to_hide(cells: dict[tuple, list[int]], rows: list, columns: list, min_buildings: int = 5) -> list[tuple]:
    """Cells of a table whose numbers are not published.

    cells: (row, column) -> [buildings, dwellings]; a cell that is not there has no buildings.
    First, every cell with fewer than min_buildings buildings is hidden.
    Then, while a row or a column has exactly one hidden cell, its value could be found
    by subtracting the shown cells from the published total, so the shown cell with
    the fewest buildings in that row or column is hidden too.
    """
    hidden = []
    for row in rows:
        for column in columns:
            if cells.get((row, column), [0, 0])[0] < min_buildings:
                hidden.append((row, column))

    lines = [[(row, column) for column in columns] for row in rows]       # one list per row
    lines += [[(row, column) for row in rows] for column in columns]      # one list per column
    changed = True
    while changed:
        changed = False
        for line in lines:
            hidden_here = [key for key in line if key in hidden]
            shown_here = [key for key in line if key not in hidden]
            if len(hidden_here) == 1 and shown_here:
                hidden.append(min(shown_here, key=lambda key: cells[key][0]))
                changed = True
    return hidden

def segment_minutes(segment_km: float, speed_kmh: float | None) -> float | None:
    """Travel time on one road segment, in minutes; None if there is no speed."""
    if speed_kmh is None:
        return None
    return segment_km / speed_kmh * 60
