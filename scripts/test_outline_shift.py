"""How much do the old (1976-order) Lok Sabha estimates move if the DataMeet outlines are mis-registered?
Usage: python3 scripts/test_outline_shift.py        Writes data/TEST_old_outline_shift.csv

Every old assembly outline is moved as a block by 2 km and by 5 km in eight compass directions, the village join is
re-run, and the old Lok Sabha seats' Muslim, Assamese and Bengali shares are compared with the unshifted run.
This tests sensitivity to a shifted map. It cannot find a wrong boundary shape; only the Commission's own old maps can."""
import sys,csv,collections,math
from pathlib import Path
from shapely.affinity import translate
REPO=Path(__file__).resolve().parents[1]
src=open(REPO/'scripts/build_language_estimates.py').read().split('new,_=load(')[0]
sys.argv=[sys.argv[0],__import__('os').path.join(__import__('tempfile').gettempdir(),'_shift_unused')]
g={'__file__':str(REPO/'scripts/build_language_estimates.py'),'__name__':'shift'}
exec(compile(src,'build_language_estimates.py','exec'),g)
V,share,teh,town,K,load,STRtree=g['V'],g['share'],g['teh'],g['town'],g['K'],g['load'],g['STRtree']
# religion shares (Muslim) from the census religion table, same village-join rule as the language run
RC=collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(REPO/'data/source_data/census_C01_religion_assam_2001_2011_tidy.csv')):
    if r['year']!='2001' or r['level']!='tehsil' or r['res'] not in('Rural','Urban'): continue
    c=RC[(r['dist'],r['tehsil'],r['res'])]; c['t']+=int(r['total']); c['m']+=int(r['muslim'])
def mus(a):
    k=(str(a['DID']).zfill(2),str(a['TID']).zfill(4)); c=RC.get((k[0],k[1],'Rural' if a['LEVEL']=='VILLAGE' else 'Urban'))
    return c['m']/c['t'] if c and c['t']>0 else None
base,meta=load(REPO/'data/geo/assam_assembly_pre2023_datameet_simplified.geojson','ac_no')
def run(seats):
    keys=list(seats); sg=[seats[k] for k in keys]; tree=STRtree(sg)
    acc=collections.defaultdict(collections.Counter)
    for a,gm,p in V:
        sh=share(teh.get((str(a['DID']).zfill(2),str(a['TID']).zfill(4)),collections.Counter())) if a['LEVEL']=='VILLAGE' else share(town.get(str(a['TOWN_VILL']).zfill(8),collections.Counter()))
        m=mus(a)
        if sh is None or m is None: continue
        for i in tree.query(gm,predicate='intersects'):
            w=gm.intersection(sg[i]).area/gm.area
            if w<=0: continue
            q=p*w; c=acc[keys[i]]; c['p']+=q; c['m']+=q*m; c['as']+=q*sh['assamese']; c['bn']+=q*sh['bengali']
    out=collections.defaultdict(collections.Counter)
    for n,c in acc.items():
        pc=meta[n]['lok_sabha'].title(); o=out[pc]
        for k in('p','m','as','bn'): o[k]+=c[k]
    return {pc:{'muslim':100*o['m']/o['p'],'assamese':100*o['as']/o['p'],'bengali':100*o['bn']/o['p'],'people':o['p']} for pc,o in out.items() if o['p']>200000}
B=run(base)
rows=[]; worst=collections.defaultdict(lambda:collections.defaultdict(float))
for km in (2,5):
    for ang in range(0,360,45):
        dx,dy=1000*km*math.cos(math.radians(ang)),1000*km*math.sin(math.radians(ang))
        R=run({n:translate(gm,dx,dy) for n,gm in base.items()})
        for pc in B:
            if pc not in R: continue
            for k in('muslim','assamese','bengali'):
                d=abs(R[pc][k]-B[pc][k]); worst[(pc,km)][k]=max(worst[(pc,km)][k],d)
    print('done',km,'km',flush=True)
for (pc,km),v in sorted(worst.items()):
    rows.append([pc,km,round(B[pc]['muslim'],1),round(v['muslim'],1),round(B[pc]['assamese'],1),round(v['assamese'],1),round(B[pc]['bengali'],1),round(v['bengali'],1)])
w=csv.writer(open(REPO/'data/TEST_old_outline_shift.csv','w',newline=''))
w.writerow(['old_lok_sabha_seat','shift_km','muslim_pct_unshifted','muslim_max_change_pts','assamese_pct_unshifted','assamese_max_change_pts','bengali_pct_unshifted','bengali_max_change_pts'])
w.writerows(rows)
for km in(2,5):
    r=[x for x in rows if x[1]==km]
    print(km,'km: largest change over all old seats  Muslim %.1f  Assamese %.1f  Bengali %.1f points; median Muslim %.1f'%(max(x[3] for x in r),max(x[5] for x in r),max(x[7] for x in r),sorted(x[3] for x in r)[len(r)//2]))
