"""Rebuilds the mother-tongue estimates from files inside this repository only.
Run from anywhere:  python3 scripts/build_language_estimates.py [OUT_DIR]
Inputs (all in the repo): data/source_data/census_C16_..._tidy.csv, SEDAC village zip,
data/geo/*.geojson (simplified outlines), data/assam_seats_2023.csv.
Outputs: EST_language_seats_2023.csv and EST_lok_sabha_1976_vs_2023_language.csv in OUT_DIR (default: ./out).
Because the repo ships simplified outlines, results can differ from the published files by a few tenths of a point."""
import csv,json,collections,sys,zipfile,tempfile,os
from pathlib import Path
import shapefile
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely import make_valid
from shapely.ops import transform
from pyproj import Transformer
REPO=Path(__file__).resolve().parents[1]; OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'out'); OUT.mkdir(parents=True,exist_ok=True)
U=Transformer.from_crs(4326,32644,always_xy=True).transform
G={'001000':'assamese','002000':'bengali','003000':'bodo','006000':'hindi','014000':'nepali','086000':'mishing','052000':'karbi'}
K=list(G.values())+['other']
L=[r for r in csv.DictReader(open(REPO/'data/source_data/census_C16_mother_tongue_assam_2001_2011_tidy.csv')) if r['year']=='2001' and r['rowtype']=='group']
def build(level,keyf,col):
    d=collections.defaultdict(collections.Counter)
    for r in L:
        if r['level']!=level: continue
        k=keyf(r); d[k]['_all']+=int(r[col])
        if r['code'] in G: d[k][G[r['code']]]+=int(r[col])
    return d
def share(c):
    t=c['_all']
    if t<=0: return None
    sh={k:c[k]/t for k in G.values()}; sh['other']=1-sum(sh.values()); return sh
teh=build('tehsil',lambda r:(r['dist'],r['sub']),'rural_p'); town=build('town',lambda r:r['sub'],'total_p')
# rows used where the village map is thin: Karbi Anglong (dist 19), North Cachar Hills (20), Guwahati block (06/0010), all people
KA=share(build('district',lambda r:r['dist'],'total_p')['19']); NC=share(build('district',lambda r:r['dist'],'total_p')['20'])
GW=share(build('tehsil',lambda r:(r['dist'],r['sub']),'total_p')[('06','0010')])
FIX={**{n:(KA,'2001 district row (Karbi Anglong)') for n in range(108,113)},113:(NC,'2001 district row (North Cachar Hills)'),**{n:(GW,'2001 Guwahati block row, no ward data') for n in (33,35,36)}}
tmp=tempfile.mkdtemp(); zipfile.ZipFile(REPO/'data/source_data/SEDAC_india_village_2001_assam_shp.zip').extractall(tmp)
rd=shapefile.Reader(os.path.join(tmp,'india-village-census-2001-AS')); F=[f[0] for f in rd.fields[1:]]
V=[]
for sr in rd.iterShapeRecords():
    a=dict(zip(F,sr.record))
    try: p=float(a['TOT_P'] or 0)
    except: p=0
    if p<=0 or a['LEVEL'] not in('VILLAGE','TOWN'): continue
    g=make_valid(shape(sr.shape.__geo_interface__))
    if g.area>0: V.append((a,g,p))
def load(path,keyprop):
    seats=collections.defaultdict(list); meta={}
    for f in json.load(open(path))['features']:
        n=f['properties']['ac_no']; seats[n].append(make_valid(shape(f['geometry']))); meta[n]=f['properties']
    from shapely.ops import unary_union
    return {n:transform(U,unary_union(v)) for n,v in seats.items()},meta
def run(seats):
    keys=list(seats); sg=[seats[k] for k in keys]; tree=STRtree(sg)
    est=collections.defaultdict(collections.Counter); pop=collections.Counter()
    for a,g,p in V:
        if a['LEVEL']=='VILLAGE': sh=share(teh.get((str(a['DID']).zfill(2),str(a['TID']).zfill(4)),collections.Counter()))
        else: sh=share(town.get(str(a['TOWN_VILL']).zfill(8),collections.Counter()))
        if sh is None: continue
        for i in tree.query(g,predicate='intersects'):
            w=g.intersection(sg[i]).area/g.area
            if w<=0: continue
            q=p*w; pop[keys[i]]+=q
            for k in K: est[keys[i]][k]+=q*sh[k]
    return {s:{**{k:est[s][k]/max(1,sum(est[s][x] for x in K)) for k in K},'people':pop[s]} for s in keys}
new,_=load(REPO/'data/geo/assam_assembly_2023_simplified.geojson','ac_no'); old,oldmeta=load(REPO/'data/geo/assam_assembly_pre2023_datameet_simplified.geojson','ac_no')
EN=run(new); EO=run(old)
S=list(csv.DictReader(open(REPO/'data/assam_seats_2023.csv')))
rows=[]; applied={}
for r in S:
    n=int(r['seat_no']); e=EN[n]; cov=e['people']/int(r['pop_2001'])
    if n in FIX: sh,method=FIX[n]; band=15
    else: sh={k:e[k] for k in K}; method,band=('village-join',9) if cov>=0.7 else ('village-join, partial cover',12)
    applied[n]=sh
    rows.append([n,r['seat_name'],r['district']]+[round(100*sh[k],1) for k in K]+[band,method])
with open(OUT/'EST_language_seats_2023.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['seat_no','seat_name','district']+['EST_%s_pct'%k for k in K]+['EST_error_band_points','EST_method']); w.writerows(rows)
# Lok Sabha comparison: people-weighted over covered people
def pc_rows(label,groups):
    out=[]
    for name,members in groups.items():
        cov=sum(m[1] for m in members)
        if cov<200000: out.append([label,name,len(members),int(cov)]+['']*8+['hill seat: no village data']); continue
        out.append([label,name,len(members),int(cov)]+[round(100*sum(m[0][k]*m[1] for m in members)/cov,1) for k in K]+[''])
    return out
gn=collections.defaultdict(list)
for r in S: n=int(r['seat_no']); gn[r['lok_sabha_name'].title()].append((EN[n],EN[n]['people']))
go=collections.defaultdict(list)
for n,e in EO.items(): go[oldmeta[n]['lok_sabha'].title()].append((e,e['people']))
hdr=['map','lok_sabha_seat','assembly_seats','people_covered_by_village_map']+['EST_%s_pct'%k for k in K]+['note']
with open(OUT/'EST_lok_sabha_1976_vs_2023_language.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(hdr); w.writerows(pc_rows('1976 order (DataMeet outlines)',go)+pc_rows('2023 order',gn))
print('wrote',OUT)
