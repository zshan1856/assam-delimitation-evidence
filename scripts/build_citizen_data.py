"""Builds site/citizen_data.json: simplified paths for the 126 current seats (already in seats.json),
the 126 pre-2023 outlines (DataMeet) in the same map frame, and the per-seat numbers.
Usage: python3 build_citizen_data.py REPO_ROOT PATH_TO_UNSIMPLIFIED_2023_GEOJSON"""
import json,math,sys
from shapely.geometry import shape
from shapely import make_valid
R,MIR=sys.argv[1:3]
S=json.load(open(R+'/site/seats.json'))
geo={f['properties']['AC_NO']:make_valid(shape(f['geometry'])) for f in json.load(open(MIR))['features']}
minx=min(g.bounds[0] for g in geo.values()); maxx=max(g.bounds[2] for g in geo.values())
miny=min(g.bounds[1] for g in geo.values()); maxy=max(g.bounds[3] for g in geo.values())
c=math.cos(math.radians(26.2)); k=1000/((maxx-minx)*c)
def path(g,tol=0.003):
    g=g.simplify(tol,preserve_topology=True)
    polys=[g] if g.geom_type=='Polygon' else [p for p in g.geoms if p.geom_type=='Polygon']
    d=[]
    for p in polys:
        for ring in [p.exterior]+list(p.interiors):
            pts=[(round((x-minx)*c*k,1),round((maxy-y)*k,1)) for x,y in ring.coords]
            d.append('M'+'L'.join('%g %g'%q for q in pts[:-1])+'Z')
    return ''.join(d)
# check frame against existing paths
g1=geo[S['seats'][0]['no']]; print('frame check:',path(g1)[:40],'|',S['seats'][0]['d'][:40])
old=[]
for f in json.load(open(R+'/data/geo/assam_assembly_pre2023_datameet_simplified.geojson'))['features']:
    p=f['properties']; g=make_valid(shape(f['geometry']))
    old.append({'no':p['ac_no'],'name':p['ac_name'].title(),'lok':p['lok_sabha'].title(),'d':path(g,0.004)})
seats=[{k2:s[k2] for k2 in ('no','name','res','district','pop','sc','st','dev_state','dev_dist','dist_avg','d','pc','rel','rband','lang','lband')} for s in S['seats']]
json.dump({'W':S['W'],'H':S['H'],'state_avg':S['state_avg'],'seats':seats,'old':old,'pcs':[{'no':p['no'],'name':p['name'],'d':p['d']} for p in S['pcs']]},open(R+'/site/citizen_data.json','w'),separators=(',',':'))
