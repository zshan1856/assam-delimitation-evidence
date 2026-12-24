"""Guwahati seats 33 Dispur, 35 New Guwahati, 36 Guwahati Central drawn from ward polygons; seats 34 and 37 get their own wards.
Usage: build_guwahati_seats.py ORDER_PDF WARD_KML CENSUS_ROWS_CSV
  ORDER_PDF       the Commission's papers 1-7 PDF (Paper 6 lists each Guwahati seat as ward numbers of the Guwahati Municipal Corporation
                  "as existed during 2001 Census", with the 2001 population of each ward)
  WARD_KML        ward polygons (schema ghty_wards, 74 features, fields 'ward no', 'Pop 2011', 'Pop 2001'; OpenCity, Guwahati wards information)
  CENSUS_ROWS_CSV Census 2011 Population Finder rows for Guwahati (M Corp.) town 801627, wards 1-60
Check built in: the polygons' 'Pop 2001' equals the order's ward population for all 60 wards; the Census 2011 wards sum to the polygons' 'Pop 2011'.
Writes data/geo/assam_assembly_2023_from_order.geojson (seats 33, 35, 36 added; 34, 37 and neighbours re-cut) and data/guwahati_ward_seats_2011.csv."""
import sys, re, csv, json, subprocess, collections
from shapely.geometry import Polygon, shape, mapping
from shapely.ops import unary_union
from shapely import make_valid
pdf, kml, crows = sys.argv[1:4]
txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout
g0 = txt.index('*Guwahati (M Corp.) (Part)'); i = txt.rfind('33- DISPUR', 0, g0); j = txt.index('38-BARKHETRI', g0); blk = txt[i:j]   # skip the summary table that also lists the seat names
seat_of = {}; pop01 = {}; cur = None
for l in blk.split('\n'):
    m = re.match(r'\s*(3[3-7])\s*-\s*[A-Z]', l)
    if m: cur = int(m.group(1))
    m = re.match(r'\s+Ward No\.(\d+)\s+(\d+)\s', l)
    if m and cur: seat_of[int(m.group(1))] = cur; pop01[int(m.group(1))] = int(m.group(2))
assert sorted(seat_of) == list(range(1, 61)), sorted(set(range(1, 61)) - set(seat_of))
t = open(kml, encoding='utf8').read(); P = {}; K = {}
for pm in re.findall(r'<Placemark.*?</Placemark>', t, re.S):
    d = dict(re.findall(r'<SimpleData name="([^"]+)">([^<]*)', pm)); w = int(d['ward no'])
    polys = [Polygon([tuple(map(float, c.split(',')[:2])) for c in cs.split()]) for cs in re.findall(r'<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>', pm, re.S)]
    g = unary_union([make_valid(p) for p in polys]); P[w] = P[w].union(g) if w in P else g; K[w] = (int(float(d['Pop 2001'])), int(float(d['Pop 2011'])))
bad = [w for w in range(1, 61) if K[w][0] != pop01[w]]; print('wards whose polygon Pop 2001 differs from the order:', bad)
C = {}
for r in csv.reader(open(crows)):
    if r[6] == 'WARD': C[int(r[4])] = (int(r[10]), int(r[16]), int(r[19]))
print('Census 2011 ward rows', len(C), ' differ from polygon Pop 2011:', [w for w in range(1, 61) if C[w][0] != K[w][1]])
W = collections.defaultdict(list)
for w, s in seat_of.items(): W[s].append(w)
def closed(g): return make_valid(g.buffer(0.0004).buffer(-0.0004))
allw = unary_union([P[w] for w in range(1, 61)])
d = json.load(open('data/geo/assam_assembly_2023_from_order.geojson')); F = {f['properties']['ac_no']: f for f in d['features']}
new = {}
for s in (33, 35, 36): new[s] = closed(unary_union([P[w] for w in W[s]]))
for s in (34, 37):    # keep the block part of the old shape, replace its ward part by the listed wards
    old = shape(F[s]['geometry']).difference(allw); new[s] = make_valid(unary_union([old, closed(unary_union([P[w] for w in W[s]]))]))
taken = unary_union(list(new.values()))
for k, f in F.items():
    if k in new: continue
    g = shape(f['geometry'])
    if g.intersects(taken) and g.intersection(taken).area > 1e-7: f['geometry'] = mapping(make_valid(g.difference(taken))); print('trimmed seat', k)
for s, g in new.items():
    if s in F: F[s]['geometry'] = mapping(g)
    else:
        nm = {33: 'Dispur', 35: 'New Guwahati', 36: 'Guwahati Central'}[s]
        F[s] = {'type': 'Feature', 'properties': {'ac_no': s, 'ac_name': nm, 'district': 'Kamrup (Metropolitan)', 'reserved': '', 'polygons': len(W[s]), 'anchor_polygons': len(W[s])}, 'geometry': mapping(g)}
d['features'] = [F[k] for k in sorted(F)]; json.dump(d, open('data/geo/assam_assembly_2023_from_order.geojson', 'w'))
w_ = csv.writer(open('data/guwahati_ward_seats_2011.csv', 'w', newline=''))
w_.writerow(['seat', 'wards_in_order', 'people_2001_order', 'people_2011', 'sc_2011', 'st_2011', 'sc_pct', 'st_pct', 'note'])
for s in (33, 34, 35, 36, 37):
    ws = sorted(W[s]); p = sum(C[w][0] for w in ws); sc = sum(C[w][1] for w in ws); st = sum(C[w][2] for w in ws)
    w_.writerow([s, ' '.join(map(str, ws)), sum(pop01[w] for w in ws), p, sc, st, round(100 * sc / p, 1), round(100 * st / p, 1), 'exact for the whole seat' if s in (33, 35, 36) else 'wards only; the seat also has blocks'])
    print(s, len(ws), 'wards', p, 'people in 2011 (wards only)')
