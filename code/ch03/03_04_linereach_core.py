# LineReach core: rules and calculations that need no map.
# All distances are in metres; voltages in OpenStreetMap are in volts.
# Source: RD 223/2008, ITC-LAT 07 (BOE-A-2008-5269),
# section 5.12.2 (d_add, strip_min) and section 5.2, table 15 (d_el).
# Voltage tag: OpenStreetMap, key 'voltage' (© OpenStreetMap contributors, ODbL).
# Distance bands: LineReach settings, config/distance_bands.csv;
# a band includes its lower boundary and excludes its upper one.

# Take the data
d_add = 3.3        # addition for buildings, section 5.12.2
strip_min = 5.0    # the strip is never narrower than this, section 5.12.2

d_el_20kv = 0.22   # 20 kV line: highest voltage of the network Us = 24 kV
d_el_220kv = 1.70  # 220 kV line: Us = 245 kV
d_el_400kv = 2.80  # 400 kV line: Us = 420 kV

voltage_tag = "30000;12000"  # OSM way 1071447457, Lena: two circuits on one line

band1_from_m = 0.0
band1_to_m = 10.0
band2_from_m = 10.0
band2_to_m = 25.0
band3_from_m = 25.0
band3_to_m = 50.0
band4_from_m = 50.0
band4_to_m = 100.0
band5_from_m = 100.0

distances_m = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]  # test distances at the band boundaries

# Check the input
print(f"{len(distances_m)} distances, from {min(distances_m)} m to {max(distances_m)} m")

# Calculate
strip_20kv = max(d_add + d_el_20kv, strip_min)
strip_220kv = max(d_add + d_el_220kv, strip_min)
strip_400kv = max(d_add + d_el_400kv, strip_min)

voltage_parts = voltage_tag.split(";")              # text -> list of texts
voltage_kv = int(voltage_parts[0]) / 1000           # first = highest, volts -> kV

bands = []                        # one band per building, in the same order
near_count = 0                    # buildings in bands 1 and 2
for distance_m in distances_m:
    band = None                   # None: no band found yet
    if distance_m < 0:
        print(f"distance {distance_m} m is negative: check the measurement")
    elif band1_from_m <= distance_m < band1_to_m:
        band = 1
    elif band2_from_m <= distance_m < band2_to_m:
        band = 2
    elif band3_from_m <= distance_m < band3_to_m:
        band = 3
    elif band4_from_m <= distance_m < band4_to_m:
        band = 4
    elif band5_from_m <= distance_m:      # the last band has no upper boundary
        band = 5
    else:
        print(f"distance {distance_m} m fits no band: check the band boundaries")
    print(f"distance {distance_m} m -> band {band}")
    bands.append(band)
    if band is not None and band <= 2:
        near_count = near_count + 1

near_count_short = sum([band is not None and band <= 2 for band in bands])

# Check the result
print(strip_20kv)
print(strip_220kv)
print(strip_400kv)
print(strip_400kv - strip_220kv)
print(round(strip_400kv - strip_220kv, 2))

print(voltage_parts)
print(f"voltage tag {voltage_tag} -> {voltage_kv} kV")

print(bands)
print(f"{near_count} of {len(bands)} buildings are closer than 25 m")
print(f"the same count in one line: {near_count_short}")
