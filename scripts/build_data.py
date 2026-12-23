# Reference copy of a build step. Input and output folders live under WORK (set the ADE_WORK
# environment variable; default ./work). Expected sub-folders are named in the paths below;
# the raw inputs are downloads described in SOURCES.md and scripts/README.md.
import os
WORK=os.environ.get('ADE_WORK','work')
import csv, json, re, collections, math
from shapely.geometry import shape
from shapely import make_valid
norm=lambda s: re.sub(r'[^a-z]','',s.lower().replace('metropolitan','metro'))
# Paper-1 district table
rows=[];sect='A'
for l in open(WORK+'/paper6/p.txt').read().split('\n')[110:200]:
    if 'AUTONOMOUS DISTRICTS' in l: pass
    m=re.match(r'\s*(\d+)\s*(?:\$\s*)?([A-Za-z][A-Za-z ()]+?)\s{2,}(\d{6})\s+(\d+)\s+(\d+)\s+(\d+)\s+[\d.]+\s+[\d.]+\s+(\d+)\s+(\d+)\s+([ABC])\s+([\d.]+)\s+(\d+)\s+(\d+)(?:\s*\(([+-]\d+)\))?',l)
    if m:
        g=m.groups(); rows.append(dict(name=g[1].strip(),band_avg=int(g[2]),pop=int(g[3]),sc=int(g[4]),st=int(g[5]),area=int(g[6]),density=int(g[7]),band=g[8],entitle=float(g[9]),proposed=int(g[10]),existing=int(g[11]),change=int(g[12] or 0)))
print(len(rows),'district rows; proposed total',sum(r['proposed'] for r in rows))
# fix: 'existing' column pairs: col11 existing? verify with known Kokrajhar existing 3 proposed 5
P5=list(csv.DictReader(open('paper5_ac_2001.csv')))
byd=collections.defaultdict(list)
for r in P5: byd[norm(r['district'])].append(r)
dist={norm(r['name']):r for r in rows}
miss=[d for d in byd if d not in dist]; print('unmatched districts',miss)
print('existing total',sum(r['existing'] for r in rows))
U=list(csv.DictReader(open('paper6_units.csv')))
groups=collections.defaultdict(lambda: collections.OrderedDict())
for u in U:
    if u['pop_2001']=='': continue
    g=groups[int(u['ac_no'])]; k=u['parent_line']
    part = 1 if re.search(r'part',k,re.I) else 0
    e=g.setdefault(k,[k,0,part]); e[1]+=int(u['pop_2001'])
mir=json.load(open(WORK+'/mir.dpSYPl/assam.geojson'))
geo={}
for f in mir['features']:
    g=make_valid(shape(f['geometry'])); geo[f['properties']['AC_NO']]=g
minx=min(g.bounds[0] for g in geo.values()); maxx=max(g.bounds[2] for g in geo.values())
miny=min(g.bounds[1] for g in geo.values()); maxy=max(g.bounds[3] for g in geo.values())
k=1000/((maxx-minx)*math.cos(math.radians(26.2))); W=1000; H=round((maxy-miny)*k)
def path(g):
    g=g.simplify(0.003,preserve_topology=True)
    polys=[g] if g.geom_type=='Polygon' else [p for p in g.geoms if p.geom_type=='Polygon']
    d=[]
    for p in polys:
        for ring in [p.exterior]+list(p.interiors):
            pts=[(round((x-minx)*math.cos(math.radians(26.2))*k,1),round((maxy-y)*k,1)) for x,y in ring.coords]
            d.append('M'+'L'.join('%g %g'%q for q in pts[:-1])+'Z')
    return ''.join(d)
state=sum(int(r['pop_2001']) for r in P5)/126
seats=[]
for r in P5:
    no=int(r['ac_no']); d=dist[norm(r['district'])]; pop=int(r['pop_2001'])
    res='ST' if '(ST)' in r['ac_name'] else 'SC' if '(SC)' in r['ac_name'] else ''
    davg=d['pop']/d['proposed']
    seats.append(dict(no=no,name=re.sub(r'\s*\((ST|SC)\)','',r['ac_name']).title(),res=res,district=d['name'],pop=pop,sc=int(r['sc_2001']),st=int(r['st_2001']),
        dev_state=round(pop/state-1,4),dev_dist=round(pop/davg-1,4),dist_avg=round(davg),
        units=[[a,b,c] for a,b,c in groups[no].values()],d=path(geo[no])))
out=dict(state_avg=round(state),W=W,H=H,seats=seats,districts=[{**r,'avg':round(r['pop']/r['proposed'])} for r in rows])
json.dump(out,open(WORK+'/site/seats.json','w'),separators=(',',':'))
import os;print('seats.json KB',os.path.getsize(WORK+'/site/seats.json')//1024,'H',H)
dd=[abs(s['dev_dist']) for s in seats]; print('within10',sum(x<=.10 for x in dd),'beyond10',sum(x>.10 for x in dd),'beyond15',sum(x>.15 for x in dd))
print([ (s['name'],s['district'],round(s['dev_dist']*100,1)) for s in seats if s['no'] in (1,8,11,51)])
