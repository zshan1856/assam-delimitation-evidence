# Reference copy of a build step. Input and output folders live under WORK (set the ADE_WORK
# environment variable; default ./work). Expected sub-folders are named in the paths below;
# the raw inputs are downloads described in SOURCES.md and scripts/README.md.
import os
WORK=os.environ.get('ADE_WORK','work')
import json, math, re
from shapely.geometry import shape
from shapely import make_valid
from shapely.ops import unary_union
D=json.load(open(WORK+'/site/seats.json'))
pcs=json.load(open(WORK+'/paper6/paper7_pcs.json'))
mir=json.load(open(WORK+'/mir.dpSYPl/assam.geojson'))
geo={f['properties']['AC_NO']:make_valid(shape(f['geometry'])) for f in mir['features']}
minx=min(g.bounds[0] for g in geo.values()); maxx=max(g.bounds[2] for g in geo.values()); miny=min(g.bounds[1] for g in geo.values()); maxy=max(g.bounds[3] for g in geo.values())
k=1000/((maxx-minx)*math.cos(math.radians(26.2)))
assert round((maxy-miny)*k)==D['H']
def path(g):
    g=g.simplify(0.003,preserve_topology=True)
    polys=[g] if g.geom_type=='Polygon' else [p for p in g.geoms if p.geom_type=='Polygon']
    d=[]
    for p in polys:
        for ring in [p.exterior]+list(p.interiors):
            pts=[(round((x-minx)*math.cos(math.radians(26.2))*k,1),round((maxy-y)*k,1)) for x,y in ring.coords]
            d.append('M'+'L'.join('%g %g'%q for q in pts[:-1])+'Z')
    return ''.join(d)
avg=26655528/14
seatpc={}
out=[]
for p in pcs:
    res='ST' if '(ST)' in p['name'] else 'SC' if '(SC)' in p['name'] else ''
    name=re.sub(r'\s*\((ST|SC)\)','',p['name']).title()
    for a in p['acs']: seatpc[a['no']]=p['no']
    out.append(dict(no=p['no'],name=name,res=res,pop=p['pop'],sc=p['sc'],st=p['st'],dev=round(p['pop']/avg-1,4),
      acs=[a['no'] for a in p['acs']],d=path(unary_union([geo[a['no']] for a in p['acs']]))))
for s in D['seats']: s['pc']=seatpc[s['no']]
D['pcs']=out; D['pc_avg']=round(avg)
json.dump(D,open(WORK+'/site/seats.json','w'),separators=(',',':'))
import os; print(os.path.getsize(WORK+'/site/seats.json')//1024,'KB', [(p['name'],p['dev']) for p in out][:3])
