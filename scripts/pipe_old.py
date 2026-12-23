# Reference copy of a build step. Input and output folders live under WORK (set the ADE_WORK
# environment variable; default ./work). Expected sub-folders are named in the paths below;
# the raw inputs are downloads described in SOURCES.md and scripts/README.md.
import os
WORK=os.environ.get('ADE_WORK','work')
import sys, json, csv, collections, re
import shapefile
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely import make_valid
from shapely.ops import transform
from pyproj import Transformer
U=Transformer.from_crs(4326,32644,always_xy=True).transform
# seats (mirror, documented source)
seats={}
rd0=shapefile.Reader(WORK+'/dm/m/assembly-constituencies/India_AC')
F0=[f[0] for f in rd0.fields[1:]]
from shapely.ops import unary_union
tmp={}
for sr in rd0.iterShapeRecords():
    a=dict(zip(F0,sr.record))
    if a['ST_NAME']!='ASSAM': continue
    tmp.setdefault(a['AC_NO'],[]).append((make_valid(shape(sr.shape.__geo_interface__)),a['AC_NAME'],a['DIST_NAME']))
NAMES={}
for k,v in tmp.items():
    seats[k]=transform(U,unary_union([g for g,_,_ in v])); NAMES[k]=(v[0][1],v[0][2])
keys=list(seats); sg=[seats[k] for k in keys]; tree=STRtree(sg)
# religion 2001
T=[r for r in csv.DictReader(open('religion_all.csv')) if r['year']=='2001']
REL=('hindu','muslim','christian','sikh','buddhist','jain','other','notstated')
def vec(r): return {k:int(r[k]) for k in REL+('total',)}
teh_rural={}; town={}; dist_tot={}; teh_tot={}
for r in T:
    if r['level']=='tehsil' and r['res']=='Rural': teh_rural[(r['dist'],r['tehsil'])]=vec(r)
    if r['level']=='tehsil' and r['res']=='Total': teh_tot[(r['dist'],r['tehsil'])]=vec(r)
    if r['level']=='town': town[r['town']]=vec(r)
    if r['level']=='district' and r['res']=='Total': dist_tot[r['dist']]=vec(r)
print('tehsil rural rows',len(teh_rural),'town rows',len(town))
# SEDAC polygons
rd=shapefile.Reader(WORK+'/sedac01/india-village-census-2001-AS'); F=[f[0] for f in rd.fields[1:]]
V=[]
for sr in rd.iterShapeRecords():
    a=dict(zip(F,sr.record)); 
    try: p=float(a['TOT_P'] or 0)
    except: p=0
    if p<=0 or a['LEVEL'] not in ('VILLAGE','TOWN'): continue
    g=make_valid(shape(sr.shape.__geo_interface__))
    if g.area==0: continue
    V.append((a,g,p))
print('polygons with people',len(V),'people',int(sum(p for _,_,p in V)))
# tehsil ST/SC shares from SEDAC itself (for validation of smoothing)
tst=collections.defaultdict(lambda:[0,0,0])
for a,g,p in V:
    if a['LEVEL']=='VILLAGE':
        k=(str(a['DID']).zfill(2),str(a['TID']).zfill(4)); tst[k][0]+=p; tst[k][1]+=float(a['P_ST'] or 0); tst[k][2]+=float(a['P_SC'] or 0)
est=collections.defaultdict(lambda:collections.Counter()); cover=collections.Counter(); st_true=collections.Counter(); st_smooth=collections.Counter(); sc_true=collections.Counter(); sc_smooth=collections.Counter(); popin=collections.Counter()
miss_v=miss_t=0; ok_v=ok_t=0
for a,g,p in V:
    if a['LEVEL']=='VILLAGE':
        k=(str(a['DID']).zfill(2),str(a['TID']).zfill(4)); r=teh_rural.get(k)
        if not r: miss_v+=p; continue
        ok_v+=p; sh={x:r[x]/r['total'] for x in REL}
        tp=tst[k]; stsh=tp[1]/tp[0] if tp[0] else 0; scsh=tp[2]/tp[0] if tp[0] else 0
    else:
        r=town.get(str(a['TOWN_VILL']).zfill(8))
        if not r: miss_t+=p; continue
        ok_t+=p; sh={x:r[x]/r['total'] for x in REL}; stsh=float(a['P_ST'] or 0)/p; scsh=float(a['P_SC'] or 0)/p
    for i in tree.query(g,predicate='intersects'):
        w=g.intersection(sg[i]).area/g.area
        if w<=0: continue
        s=keys[i]; q=p*w
        popin[s]+=q
        for x in REL: est[s][x]+=q*sh[x]
        st_true[s]+=q*float(a['P_ST'] or 0)/p; st_smooth[s]+=q*stsh
        sc_true[s]+=q*float(a['P_SC'] or 0)/p; sc_smooth[s]+=q*scsh
print('religion join: villages matched %.1f%% of village people; towns matched %.1f%%'%(100*ok_v/(ok_v+miss_v),100*ok_t/max(1,ok_t+miss_t)))
out=[]
for s_ in sorted(seats):
    pop=popin[s_]; row=dict(no=s_,name=NAMES[s_][0],district=NAMES[s_][1],pop_est=round(pop),area_km2=round(seats[s_].area/1e6))
    tot=sum(est[s_][x] for x in REL) or 1
    for x in REL: row[x]=est[s_][x]/tot
    row['st']=st_true[s_]/max(1,pop); row['sc']=sc_true[s_]/max(1,pop)
    out.append(row)
json.dump(out,open('old_seat_estimates.json','w'))
print(len(out),'old seats; est people',sum(r['pop_est'] for r in out))
