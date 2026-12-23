"""Shape and concentration indicators for the 2023 seats, from files in this repository only.
Usage: python3 scripts/build_indicators.py [OUT_DIR]   (default: data/)
Districts where any seat's estimate comes from a district or block row (hills, Guwahati) are skipped for estimated groups, because those seats would all show the same mix.
Outputs: indicators_seats_2023.csv, indicators_districts_2023.csv
Shape (from data/geo simplified outlines, projected to metres):
  hull_fill       = seat area / area of its convex hull (1 = no indentation). Robust to outline detail.
  polsby_popper   = 4*pi*area / perimeter^2 (1 = circle). Sensitive to outline detail: compare seats, not absolute values.
Concentration, per district with 2+ seats, on the 2023 map:
  dissimilarity   = half the sum over seats of |group share of district group total - seat share of district population|.
                    0 = group spread exactly like everyone else, 1 = group and others never share a seat.
  seats_over_half = seats where the group is above 50% (estimated seats for religion/language, counted for ST/SC)
  even_spread     = seats where the group would be above 50% if it were spread evenly: all of the district's seats if its district share is above 50%, otherwise none.
                    More seats over half than that suggests the group is packed into a few seats; fewer suggests it is split (cracked) across them. Reading aid only: real settlement is never even."""
import csv,json,math,sys,statistics as st
from pathlib import Path
from shapely.geometry import shape
from shapely import make_valid
from shapely.ops import transform
from pyproj import Transformer
REPO=Path(__file__).resolve().parents[1]; OUT=Path(sys.argv[1]) if len(sys.argv)>1 else REPO/'data'
U=Transformer.from_crs(4326,32644,always_xy=True).transform
geo={f['properties']['ac_no']:transform(U,make_valid(shape(f['geometry']))) for f in json.load(open(REPO/'data/geo/assam_assembly_2023_simplified.geojson'))['features']}
S=list(csv.DictReader(open(REPO/'data/assam_seats_2023.csv'))); LG={int(r['seat_no']):r for r in csv.DictReader(open(REPO/'data/EST_language_seats_2023.csv'))}
rows=[]
for r in S:
    n=int(r['seat_no']); g=geo[n]; hf=g.area/g.convex_hull.area; pp=4*math.pi*g.area/g.length**2
    rows.append(dict(seat_no=n,seat_name=r['seat_name'],district=r['district'],area_km2=round(g.area/1e6,1),hull_fill=round(hf,3),polsby_popper=round(pp,3)))
hf_sorted=sorted(x['hull_fill'] for x in rows)
for x in rows: x['hull_fill_rank_of_126']=1+sum(1 for v in hf_sorted if v>x['hull_fill'])  # 1 = most compact
w=csv.DictWriter(open(OUT/'indicators_seats_2023.csv','w',newline=''),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('hull_fill median %.3f, 10th pct %.3f'%(st.median(hf_sorted),hf_sorted[12]))
# concentration
groups={'muslim':('estimate',lambda r:float(r['EST_muslim_pct'])/100),'scheduled_tribe':('counted',lambda r:int(r['st_2001'])/int(r['pop_2001'])),'scheduled_caste':('counted',lambda r:int(r['sc_2001'])/int(r['pop_2001'])),
 'bengali_speakers':('estimate',lambda r:float(LG[int(r['seat_no'])]['EST_bengali_pct'])/100),'assamese_speakers':('estimate',lambda r:float(LG[int(r['seat_no'])]['EST_assamese_pct'])/100)}
dist={}
for r in S: dist.setdefault(r['district'],[]).append(r)
out=[]
for d,rs in sorted(dist.items()):
    if len(rs)<2: continue
    P=sum(int(r['pop_2001']) for r in rs)
    thin=any('row' in LG[int(r['seat_no'])]['EST_method'] for r in rs)   # seats filled from a district/block row all share one mix
    for gname,(kind,f) in groups.items():
        if kind=='estimate' and thin: continue
        g=[f(r)*int(r['pop_2001']) for r in rs]; Gt=sum(g)
        if Gt<=0: continue
        D=0.5*sum(abs(g[i]/Gt-int(rs[i]['pop_2001'])/P) for i in range(len(rs)))
        share=Gt/P
        if share<0.02 or share>0.98: continue   # too small or too large to say anything
        over=sum(1 for r in rs if f(r)>0.5)
        out.append(dict(district=d,seats=len(rs),group=gname,basis=kind,district_share_pct=round(100*share,1),dissimilarity=round(D,3),seats_over_half=over,seats_over_half_if_even=(len(rs) if share>0.5 else 0)))
w=csv.DictWriter(open(OUT/'indicators_districts_2023.csv','w',newline=''),fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for g in ('muslim',):
    print(g); [print(' ',o['district'],o['seats'],o['district_share_pct'],o['dissimilarity'],o['seats_over_half'],o['proportional_seats']) for o in out if o['group']==g]
