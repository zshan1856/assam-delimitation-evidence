"""2011 mix of the 2023 seats: Census 2011 religion and mother-tongue shares laid over the 2001 village map.
Usage: python3 scripts/build_2011_estimates.py [OUT_DIR]   (default: data/)

What it does: every 2001 village (SEDAC polygon) keeps its 2001 population but takes the 2011 mix of the sub-district it
sits in; every 2001 town takes the 2011 urban mix of its sub-district. The 2001 and 2011 estimates use the same method, so the
difference is a like-for-like change in the mix of the same ground. It is NOT a 2011 headcount of the seat: people who moved
in or out, or were born since 2001, are not counted. Seats are the 2023 outlines.
Matching 2001 tehsils to 2011 sub-districts is by name, inside the districts the 2001 district became (a few sub-districts were
split or renamed). A match is flagged weak when the 2011 rural population of the matched units is not within 0.85-1.6 times
the 2001 rural population of the tehsil, when no name matches, or when the unit's swing in Muslim/Hindu or Assamese/Bengali share
is more than 7 points away from its district cluster's swing (usually a redrawn unit). A weak tehsil keeps its own 2001 mix and adds the change in
its district cluster (districts that exchanged territory between 2001 and 2011 are treated together: Kokrajhar+Bongaigaon+Chirang,
Barpeta+Nalbari+Kamrup+Kamrup Metropolitan+Baksa, Darrang+Sonitpur+Udalguri; every other district alone), so a split sub-district
cannot fake a swing."""
import csv,json,collections,re,sys,zipfile,tempfile,os
from pathlib import Path
import shapefile
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely import make_valid
from shapely.ops import transform,unary_union
from pyproj import Transformer
REPO=Path(__file__).resolve().parents[1]; OUT=Path(sys.argv[1]) if len(sys.argv)>1 else REPO/'data'
U=Transformer.from_crs(4326,32644,always_xy=True).transform
def norm(s):
    s=s.lower().strip(); s=re.sub(r'sub-district -|tehsil -|district -|town -','',s); s=re.sub(r'\(.*?\)','',s); s=re.sub(r'\d+$','',s); return re.sub(r'[^a-z]','',s)
ALIAS={'majbat':'mazbat','sibsagar':'sivasagar','marigaon':'morigaon'}
SUCC={'kokrajhar':['kokrajhar','chirang'],'bongaigaon':['bongaigaon','chirang'],'barpeta':['barpeta','baksa'],'kamrup':['kamrup','kamrupmetropolitan','baksa'],'nalbari':['nalbari','baksa'],
 'darrang':['darrang','udalguri'],'sonitpur':['sonitpur','udalguri'],'marigaon':['morigaon'],'sibsagar':['sivasagar'],'northcachar hills':['dimahasao']}
SUCC['northcacharhills']=['dimahasao']
# ---- load census tables
RG=['hindu','muslim','christian']
R=list(csv.DictReader(open(REPO/'data/source_data/census_C01_religion_assam_2001_2011_tidy.csv')))
L=[r for r in csv.DictReader(open(REPO/'data/source_data/census_C16_mother_tongue_assam_2001_2011_tidy.csv')) if r['rowtype']=='group']
LNAMES={'assamese':'ASSAMESE','bengali':'BENGALI','bodo':'BODO','hindi':'HINDI','nepali':'NEPALI','mishing':'MISHING','karbi':'KARBI'}
def gname(n):
    n=n.upper()
    for k,v in LNAMES.items():
        if v in n or (k=='mishing' and 'MIRI' in n): return k
    return None
LG=['assamese','bengali','bodo','hindi','nepali','mishing','karbi']
rel=collections.defaultdict(collections.Counter); lang=collections.defaultdict(collections.Counter); names={}; dnames={}
for r in R:
    y=int(r['year']); res=r['res']; k=(y,r['level'],r['dist'],r['tehsil'] if r['level']=='tehsil' else '',res)
    c=rel[k]; c['_all']+=int(r['total'])
    for g in RG: c[g]+=int(r[g])
    if r['level']=='tehsil' and res=='Rural': names[(y,r['dist'],r['tehsil'])]=r['name']
    if r['level']=='district' and res=='Total': dnames[(y,r['dist'])]=r['name']
for r in L:
    y=int(r['year']); g=gname(r['name'])
    for kind,col in (('Rural','rural_p'),('Urban','urban_p'),('Total','total_p')):
        k=(y,r['level'] if r['level'] in('tehsil','district') else r['level'],r['dist'],r['sub'] if r['level']=='tehsil' else '',kind)
        if r['level'] not in('tehsil','district','state'): continue
        c=lang[k]
        # each group row added once per area: total counted when the first group row (001000) is met
        if r['code']=='001000': c['_all']+=0
        if g: c[g]+=int(r[col])
# totals for language come from summing all group rows (every person has a mother tongue group)
for r in L:
    if r['level'] not in('tehsil','district','state'): continue
    y=int(r['year'])
    for kind,col in (('Rural','rural_p'),('Urban','urban_p'),('Total','total_p')):
        lang[(y,r['level'],r['dist'],r['sub'] if r['level']=='tehsil' else '',kind)]['_all']+=int(r[col])
def mixes(k):
    out={}
    c=rel.get(k); out['rel']=None if not c or c['_all']<=0 else {**{g:c[g]/c['_all'] for g in RG},'other':1-sum(c[g] for g in RG)/c['_all']}
    c=lang.get(k[:4]+(k[4],)); out['lang']=None if not c or c['_all']<=0 else {**{g:c[g]/c['_all'] for g in LG},'other':1-sum(c[g] for g in LG)/c['_all']}
    return out
def addc(ks,store):
    t=collections.Counter()
    for k in ks:
        for x,v in store.get(k,{}).items(): t[x]+=v
    return t
def mixfrom(keys,kind):
    """combine rows (list of (dist,tehsil)) of 2011 into rel and lang mixes"""
    rc=addc([(2011,'tehsil',d,t,kind) for d,t in keys],rel); lc=addc([(2011,'tehsil',d,t,kind) for d,t in keys],lang)
    o={}
    o['rel']=None if rc['_all']<=0 else {**{g:rc[g]/rc['_all'] for g in RG},'other':1-sum(rc[g] for g in RG)/rc['_all']}
    o['lang']=None if lc['_all']<=0 else {**{g:lc[g]/lc['_all'] for g in LG},'other':1-sum(lc[g] for g in LG)/lc['_all']}
    return o
CL={'kokrajhar':'A','bongaigaon':'A','chirang':'A','barpeta':'B','nalbari':'B','kamrup':'B','kamrupmetropolitan':'B','baksa':'B','darrang':'C','sonitpur':'C','udalguri':'C'}
def cid(dn): dn=ALIAS.get(dn,dn); dn={'northcacharhills':'dimahasao'}.get(dn,dn); return CL.get(dn,dn)
cl01=collections.defaultdict(lambda:collections.defaultdict(collections.Counter)); cl11=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
for (y,lv,d,t,kind),c in list(rel.items()):
    if lv!='tehsil' or kind not in('Rural','Urban'): continue
    cl=cid(norm(dnames.get((y,d),''))); tgt=(cl01 if y==2001 else cl11)[cl][kind]
    for x,v in c.items(): tgt[('rel',x)]+=v
    for x,v in lang.get((y,lv,d,t,kind),{}).items(): tgt[('lang',x)]+=v
def clmix(store,cl,kind):
    c=store[cl][kind]; o={}
    if c[('rel','_all')]>0: o['rel']={**{g:c[('rel',g)]/c[('rel','_all')] for g in RG},'other':1-sum(c[('rel',g)] for g in RG)/c[('rel','_all')]}
    if c[('lang','_all')]>0: o['lang']={**{g:c[('lang',g)]/c[('lang','_all')] for g in LG},'other':1-sum(c[('lang',g)] for g in LG)/c[('lang','_all')]}
    return o
def shifted(m01,d,kind):
    cl=cid(norm(dnames.get((2001,d),''))); a=clmix(cl01,cl,kind); b=clmix(cl11,cl,kind); out={}
    for topic in ('rel','lang'):
        if not(m01[topic] and topic in a and topic in b): out[topic]=None; continue
        v={k:max(0.0,m01[topic][k]+b[topic][k]-a[topic][k]) for k in m01[topic]}; t=sum(v.values()); out[topic]={k:x/t for k,x in v.items()}
    return out
# ---- match 2001 tehsils to 2011 sub-districts
t01={(d,t):n for (y,d,t),n in names.items() if y==2001}
by11=collections.defaultdict(list)
for (y,d,t),n in names.items():
    if y==2011: by11[norm(n)].append((d,t))
d11={d:norm(n) for (y,d),n in dnames.items() if y==2011}
all11=[(d,t) for (y,d,t) in names if y==2011]
match={}; weak=set()
for (d,t),n in t01.items():
    nn=ALIAS.get(norm(n),norm(n)); ms=by11.get(nn,[]); dn=norm(dnames.get((2001,d),''))
    acc=set(SUCC.get(dn,[ALIAS.get(dn,dn)]))
    f=[m for m in ms if d11.get(m[0]) in acc]
    if f: ms=f
    p01=rel[(2001,'tehsil',d,t,'Rural')]['_all']; p11=sum(rel[(2011,'tehsil',m[0],m[1],'Rural')]['_all'] for m in ms)
    bad=not ms or p01<=0 or not(0.85<=p11/p01<=1.6)
    if not bad:   # a swing far from the district cluster's own swing usually means the unit was redrawn, not that people changed
        m01=mixes((2001,'tehsil',d,t,'Rural')); m11=mixfrom(ms,'Rural'); cl=cid(dn); ca=clmix(cl01,cl,'Rural'); cb=clmix(cl11,cl,'Rural')
        for topic,fields in (('rel',('muslim','hindu')),('lang',('assamese','bengali'))):
            if m01[topic] and m11[topic] and topic in ca and topic in cb:
                for k in fields:
                    if abs((m11[topic][k]-m01[topic][k])-(cb[topic][k]-ca[topic][k]))>0.07: bad=True
    if bad:
        weak.add((d,t)); ms=[]
    match[(d,t)]=ms
print('tehsils',len(t01),'weak',len(weak))
# ---- villages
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
cache={}
def poly_mix(a):
    d=str(a['DID']).zfill(2); t=str(a['TID']).zfill(4); kind='Rural' if a['LEVEL']=='VILLAGE' else 'Urban'; ck=(d,t,kind)
    if ck in cache: return cache[ck]
    m01=mixes((2001,'tehsil',d,t,kind)); ms=match.get((d,t),[])
    w=(d,t) in weak
    m11=mixfrom(ms,kind) if ms else shifted(m01,d,kind)
    if ms and not(m11['rel'] and m11['lang']): m11=shifted(m01,d,kind); w=True
    cache[ck]=(m01,m11,w); return cache[ck]
# 2023 seats
seats={}
SEATS_FILE=os.environ.get('SEATS_FILE','data/geo/assam_assembly_2023_simplified.geojson')   # SEATS_FILE=data/geo/assam_assembly_2023_from_order.geojson uses the seats drawn from the order
for f in json.load(open(REPO/SEATS_FILE))['features']: seats[int(f['properties']['ac_no'])]=transform(U,make_valid(shape(f['geometry'])))
keys=list(seats); sg=[seats[k] for k in keys]; tree=STRtree(sg)
KR=RG+['other']; KL=LG+['other']
acc={y:{'rel':collections.defaultdict(collections.Counter),'lang':collections.defaultdict(collections.Counter)} for y in (2001,2011)}
pop=collections.Counter(); weakp=collections.Counter()
for a,g,p in V:
    m01,m11,w=poly_mix(a)
    if not(m01['rel'] and m01['lang'] and m11['rel'] and m11['lang']): continue
    for i in tree.query(g,predicate='intersects'):
        wt=g.intersection(sg[i]).area/g.area
        if wt<=0: continue
        q=p*wt; s=keys[i]; pop[s]+=q
        if w: weakp[s]+=q
        for y,m in ((2001,m01),(2011,m11)):
            for k in KR: acc[y]['rel'][s][k]+=q*m['rel'][k]
            for k in KL: acc[y]['lang'][s][k]+=q*m['lang'][k]
# fixed rows for hills and Guwahati
def rowmix(y,level,d,t,kind):
    m=mixes((y,level,d,t,kind)); return m
FIX={}
for n in range(108,113): FIX[n]=({y:rowmix(y,'district',dd,'','Total') for y,dd in((2001,'19'),(2011,'314'))},'district row (Karbi Anglong)')
FIX[113]=({y:rowmix(y,'district',dd,'','Total') for y,dd in((2001,'20'),(2011,'315'))},'district row (North Cachar Hills / Dima Hasao)')
for n in (33,35,36): FIX[n]=({2001:rowmix(2001,'tehsil','06','0010','Total'),2011:rowmix(2011,'tehsil','322','02128','Total')},'Guwahati block row, no ward data')
S=list(csv.DictReader(open(REPO/'data/assam_seats_2023.csv')))
def shares(n,y,topic,keyl):
    if n in FIX: m=FIX[n][0][y][topic]; return [m[k] for k in keyl]
    t=sum(acc[y][topic][n][k] for k in keyl) or 1; return [acc[y][topic][n][k]/t for k in keyl]
rows=[]; seatvals={}
for r in S:
    n=int(r['seat_no']); cov=pop[n]/int(r['pop_2001'])
    if n not in FIX and pop[n]==0:       # seat has no shape in the chosen outline file: no estimate
        for topic,keyl in (('rel',KR),('lang',KL)): seatvals[(n,topic)]=([0]*len(keyl),[0]*len(keyl))
        rows.append([n,r['seat_name'],r['district']]+['']*(3*(len(KR)+len(KL)))+['','no shape in this outline file',''])
        continue
    ws=weakp[n]/pop[n] if pop[n] else 0
    if n in FIX: band=15; method=FIX[n][1]
    else:
        band=9 if cov>=0.7 else 12; method='village-join' if cov>=0.7 else 'village-join, partial cover'
        if ws>0.25: band+=3; method+=', weak sub-district match'
    row=[n,r['seat_name'],r['district']]
    for topic,keyl,label in (('rel',KR,'rel'),('lang',KL,'lang')):
        a=shares(n,2001,topic,keyl); b=shares(n,2011,topic,keyl)
        seatvals[(n,topic)]=(a,b)
        for i,k in enumerate(keyl): row+=[round(100*a[i],1),round(100*b[i],1),round(100*(b[i]-a[i]),1)]
    row+=[band,method,round(ws,3)]; rows.append(row)
hdr=['seat_no','seat_name','district']
def cname(topic,k): return k if k!='other' else ('other_religion' if topic=='rel' else 'other_language')
for topic,keyl in (('rel',KR),('lang',KL)):
    for k in keyl: k=cname(topic,k); hdr+=['EST_%s_pct_2001'%k,'EST_%s_pct_2011mix'%k,'EST_%s_change_pts'%k]
hdr+=['EST_error_band_points','EST_method','weak_match_share']
w=csv.writer(open(OUT/'EST_mix_change_2001_to_2011_seats_2023.csv','w',newline='')); w.writerow(hdr); w.writerows(rows)
# Lok Sabha seats (2023)
gn=collections.defaultdict(list)
for r in S: gn[r['lok_sabha_name'].title()].append(int(r['seat_no']))
lrows=[]
for name,ns in gn.items():
    cov=sum(pop[n] for n in ns)
    if cov<200000: continue
    row=[name,len(ns),int(cov)]
    for topic,keyl in (('rel',KR),('lang',KL)):
        for i,k in enumerate(keyl):
            a=sum(seatvals[(n,topic)][0][i]*pop[n] for n in ns)/cov; b=sum(seatvals[(n,topic)][1][i]*pop[n] for n in ns)/cov
            row+=[round(100*a,1),round(100*b,1),round(100*(b-a),1)]
    lrows.append(row)
lh=['lok_sabha_seat','assembly_seats','people_covered_by_village_map']
for topic,keyl in (('rel',KR),('lang',KL)):
    for k in keyl: k=cname(topic,k); lh+=['EST_%s_pct_2001'%k,'EST_%s_pct_2011mix'%k,'EST_%s_change_pts'%k]
w=csv.writer(open(OUT/'EST_mix_change_2001_to_2011_lok_sabha_2023.csv','w',newline='')); w.writerow(lh); w.writerows(lrows)
# state check against counted 2011 and 2001 (covered seats, weighted by 2001 people)
tot=sum(pop.values())
for topic,keyl in (('rel',KR),('lang',KL)):
    for y,idx in ((2001,0),(2011,1)):
        est=[sum(seatvals[(n,topic)][idx][i]*pop[n] for n in pop)/tot for i in range(len(keyl))]
        print(topic,y,'estimated over covered people:',{k:round(100*v,1) for k,v in zip(keyl[:4],est)})
for topic,store in (('rel',rel),('lang',lang)):
    for y in (2001,2011):
        c=store[(y,'state','00','','Total')] if (y,'state','00','','Total') in store else None
        if c: print(topic,y,'counted state:',{k:round(100*c[k]/c['_all'],1) for k in (RG if topic=='rel' else LG)[:4]})
print('weak share of people %.3f'%(sum(weakp.values())/tot))
