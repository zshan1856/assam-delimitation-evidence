"""Test the 2023 seat outline against the village lists in the delimitation order (Paper-6).
Run from the repository root:  python3 scripts/test_order_units.py
Needs shapely, pyproj, pyshp. Writes data/TEST_order_unit_check.csv.
Method: a village listed in Paper-6 is matched to a 2001 census village polygon (SEDAC) when its name (lower case,
punctuation, 'VCDC', 'gaon', part numbers removed) and its 2001 population are identical and exactly one polygon
carries that pair, in the district the unit's other villages vote for. Then we measure how much of the polygon lies
inside the outline of the seat the order lists it in. Only seats with 3,000 or more matched people are scored."""
import csv, json, re, collections, zipfile, tempfile, os, shapefile
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely import make_valid
from pyproj import Transformer
from shapely.ops import transform
U = Transformer.from_crs(4326, 32644, always_xy=True).transform   # UTM 44N, the same CRS as the SEDAC file
seats = {}
for f in json.load(open("data/geo/assam_assembly_2023_simplified.geojson"))["features"]:
    seats[int(f["properties"]["ac_no"])] = transform(U, make_valid(shape(f["geometry"])))
keys = list(seats); sg = [seats[k] for k in keys]; tree = STRtree(sg)
def norm(s):
    s = s.lower(); s = re.sub(r"\b(vcdc|village|gaon|gp|g\.p\.)\b", "", s)
    return re.sub(r"\(.*?\)|pt\.?\s*[ivx0-9]+|[^a-z0-9]", "", s)
tmp = tempfile.mkdtemp(); zipfile.ZipFile("data/source_data/SEDAC_india_village_2001_assam_shp.zip").extractall(tmp)
shp = [os.path.join(tmp, n[:-4]) for n in os.listdir(tmp) if n.endswith(".shp")][0]
rd = shapefile.Reader(shp); F = [x[0] for x in rd.fields[1:]]
idx = collections.defaultdict(list)
for sr in rd.iterShapeRecords():
    a = dict(zip(F, sr.record))
    try: p = int(float(a["TOT_P"] or 0))
    except Exception: continue
    if p > 0 and a["LEVEL"] == "VILLAGE": idx[(norm(a["NAME"]), p)].append((sr.shape, str(a["DID"])))
units = [u for u in csv.DictReader(open("data/commission_paper6_units_2001.csv")) if u["pop_2001"] and u["pop_2001"] != "0"]
vote = collections.defaultdict(collections.Counter)
for u in units:
    c = idx.get((norm(u["unit_line"]), int(u["pop_2001"])))
    if c and len(c) == 1: vote[u["district"]][c[0][1]] += 1
dmap = {d: v.most_common(1)[0][0] for d, v in vote.items()}
sd = {int(u["ac_no"]): u["district"] for u in csv.DictReader(open("data/commission_paper6_units_2001.csv"))}
tot = collections.Counter(); ins = collections.Counter(); w5 = collections.Counter(); w10 = collections.Counter(); n = collections.Counter(); dt = collections.Counter(); matched = 0
for u in units:
    c = idx.get((norm(u["unit_line"]), int(u["pop_2001"])))
    if not c or len(c) != 1 or c[0][1] != dmap.get(u["district"]): continue
    g = make_valid(shape(c[0][0].__geo_interface__))
    if g.is_empty or g.area == 0: continue
    seat = int(u["ac_no"]); p = int(u["pop_2001"]); matched += 1; n[seat] += 1; tot[seat] += p
    act = collections.Counter()
    for i in tree.query(g, predicate="intersects"): act[keys[i]] += g.intersection(sg[i]).area / g.area
    ins[seat] += p * act.get(seat, 0)
    d = g.distance(seats[seat]) if seat in seats else 1e9    # metres from the village polygon to the seat the order lists it in
    if d <= 5000: w5[seat] += p
    if d <= 10000: w10[seat] += p
    dt["all"] += p; dt["same"] += p * sum(w for k, w in act.items() if sd.get(k) == sd[seat]) / max(1e-9, sum(act.values()))
rows = [(s, n[s], tot[s], round(100 * ins[s] / tot[s], 1), round(100 * w5[s] / tot[s], 1), round(100 * w10[s] / tot[s], 1)) for s in range(1, 127) if tot[s] >= 3000]
with open("data/TEST_order_unit_check.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["seat", "villages_matched", "people_in_matched_villages", "pct_inside_the_seat_the_order_lists_them_in","pct_within_5km_of_that_seat","pct_within_10km_of_that_seat"]); w.writerows(rows)
vals = sorted(r[3] for r in rows)
print("units with a population:", len(units), " matched:", matched)
print("seats scored:", len(rows), " people-weighted share inside the listed seat: %.1f%%" % (100 * sum(ins.values()) / sum(tot[s] for s in ins)),
      " median seat: %.1f%%" % vals[len(vals) // 2], " seats at 85%% or more: %d" % sum(v >= 85 for v in vals))
print("people-weighted share within 5 km of the listed seat: %.1f%%, within 10 km: %.1f%%" % (100 * sum(w5.values()) / sum(tot[s] for s in ins), 100 * sum(w10.values()) / sum(tot[s] for s in ins)))
print("share inside the listed seat's district: %.1f%%" % (100 * dt["same"] / dt["all"]))
