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
for f in json.load(open(WORK+'/mir.dpSYPl/assam.geojson'))['features']:
    seats[f['properties']['AC_NO']]=transform(U,make_valid(shape(f['geometry'])))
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
P5={int(r['ac_no']):r for r in csv.DictReader(open(WORK+'/paper6/paper5_ac_2001.csv'))}
out=[]
for s in sorted(P5):
    o=P5[s]; pop=int(o['pop_2001']); cov=popin[s]/pop
    row=dict(no=s,name=o['ac_name'],district=o['district'],pop=pop,coverage=round(cov,3),st=int(o['st_2001']),sc=int(o['sc_2001']))
    tot=sum(est[s][x] for x in REL) or 1
    for x in REL: row[x]=est[s][x]/tot
    row['st_geo']=st_true[s]/max(1,popin[s]); row['st_smooth']=st_smooth[s]/max(1,popin[s]); row['sc_geo']=sc_true[s]/max(1,popin[s]); row['sc_smooth']=sc_smooth[s]/max(1,popin[s])
    out.append(row)
json.dump(out,open('seat_religion_raw.json','w'))
import statistics as S
good=[r for r in out if r['coverage']>=0.7]
print('seats with coverage >= 70%%: %d of 126; below: %s'%(len(good),[(r['name'],round(r['coverage'],2)) for r in out if r['coverage']<0.7]))
for lab,k1,k2 in (('ST geometry only','st_geo','st'),('ST with tehsil smoothing','st_smooth','st'),('SC geometry only','sc_geo','sc'),('SC with tehsil smoothing','sc_smooth','sc')):
    e=[abs(r[k1]-r[k2]/r['pop']) for r in good]; print('%s: median abs error %.1f pts, 90th pct %.1f pts, max %.1f'%(lab,100*S.median(e),100*sorted(e)[int(.9*len(e))],100*max(e)))
