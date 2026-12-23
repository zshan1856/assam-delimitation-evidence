import json,csv,collections,shapefile,sys
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely import make_valid
from shapely.ops import transform,unary_union
from pyproj import Transformer
U=Transformer.from_crs(4326,32644,always_xy=True).transform
G={'001000':'assamese','002000':'bengali','003000':'bodo','006000':'hindi','014000':'nepali','086000':'mishing','052000':'karbi'}
K=list(G.values())+['other']
L=[r for r in csv.DictReader(open('language_all.csv')) if r['year']=='2001' and r['rowtype']=='group']
def build(level,keyf,col):
    d=collections.defaultdict(lambda:collections.Counter())
    for r in L:
        if r['level']!=level: continue
        k=keyf(r); v=int(r[col])
        d[k]['_all']+=v
        if r['code'] in G: d[k][G[r['code']]]+=v
    return d
teh=build('tehsil',lambda r:(r['dist'],r['sub']),'rural_p'); town=build('town',lambda r:r['sub'],'total_p')
def share(c):
    t=c['_all']; 
    if t<=0: return None
    sh={k:c[k]/t for k in G.values()}; sh['other']=1-sum(sh.values()); return sh
print('tehsil rural areas',len(teh),'towns',len(town))
rd=shapefile.Reader('/home/claude/sedac01/india-village-census-2001-AS'); F=[f[0] for f in rd.fields[1:]]
V=[]
for sr in rd.iterShapeRecords():
    a=dict(zip(F,sr.record))
    try: p=float(a['TOT_P'] or 0)
    except: p=0
    if p<=0 or a['LEVEL'] not in('VILLAGE','TOWN'): continue
    g=make_valid(shape(sr.shape.__geo_interface__))
    if g.area>0: V.append((a,g,p))
def run(seats):
    keys=list(seats); sg=[seats[k] for k in keys]; tree=STRtree(sg)
    est=collections.defaultdict(collections.Counter); pop=collections.Counter(); miss=0
    for a,g,p in V:
        sh=share(teh[(str(a['DID']).zfill(2),str(a['TID']).zfill(4))]) if a['LEVEL']=='VILLAGE' and (str(a['DID']).zfill(2),str(a['TID']).zfill(4)) in teh else (share(town[str(a['TOWN_VILL']).zfill(8)]) if a['LEVEL']=='TOWN' and str(a['TOWN_VILL']).zfill(8) in town else None)
        if sh is None: miss+=p; continue
        for i in tree.query(g,predicate='intersects'):
            w=g.intersection(sg[i]).area/g.area
            if w<=0: continue
            q=p*w; s=keys[i]; pop[s]+=q
            for k in K: est[s][k]+=q*sh[k]
    print('unmatched people',int(miss))
    return {s:{**{k:est[s][k]/max(1,sum(est[s][x] for x in K)) for k in K},'people':pop[s]} for s in keys}
# 2023 seats
new={}
for f in json.load(open('/home/claude/mir.dpSYPl/assam.geojson'))['features']: new[f['properties']['AC_NO']]=transform(U,make_valid(shape(f['geometry'])))
json.dump(run(new),open('lang_new.json','w'))
# old seats
tmp={}
r0=shapefile.Reader('/home/claude/dm/m/assembly-constituencies/India_AC'); F0=[f[0] for f in r0.fields[1:]]
for sr in r0.iterShapeRecords():
    a=dict(zip(F0,sr.record))
    if a['ST_NAME']=='ASSAM': tmp.setdefault(a['AC_NO'],[]).append(make_valid(shape(sr.shape.__geo_interface__)))
old={k:transform(U,unary_union(v)) for k,v in tmp.items()}
json.dump(run(old),open('lang_old.json','w'))
