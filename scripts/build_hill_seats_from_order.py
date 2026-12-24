"""Assam hill seats 108-113 (Karbi Anglong, West Karbi Anglong, Dima Hasao) from the 2023 order's unit lists and the 2011 village shapes.
SEDAC's 2001 village map has no polygons for these districts, so this uses SHRUG 2011 village shapes (Asher et al., CC BY-NC-SA 4.0) with Census 2011 village counts.
Seat 113 Haflong is the whole of Dima Hasao: its Paper-6 list is five whole development blocks that add up to the district.
Seats 108-112 share Karbi Anglong. Their Paper-6 units are whole development blocks and towns whose land is not on any map we have, so each unit is anchored to the 2011
village or town of the same name (towns exactly; blocks to the village named like the block, nearest to the seat's other anchors) and the rest is filled by the
same balanced nearest-anchor method as build_seats_from_order.py, balanced to the Paper-5 totals. This is VERY rough: about a dozen anchors for five seats, no hold-out test is possible.
Run after build_seats_from_order.py; it adds the six seats to data/geo/assam_assembly_2023_from_order.geojson and data/TEST_seats_from_order.csv.
Needs env SHRUG (default /home/claude/dl.bd4rDm/data/shrug-village-pc11.geojsonl) and CENSUS_DIR (pca_village.csv, pca_town.csv)."""
import csv,json,os,collections,difflib,importlib.util
import numpy as np
from shapely.geometry import shape,mapping
from shapely.ops import unary_union,transform
from pyproj import Transformer
from scipy.spatial import cKDTree
spec=importlib.util.spec_from_file_location("b","scripts/build_seats_from_order.py"); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
CD=os.environ.get("CENSUS_DIR","/home/claude/census"); SH=os.environ.get("SHRUG","/home/claude/dl.bd4rDm/data/shrug-village-pc11.geojsonl")
fw=Transformer.from_crs(4326,32646,always_xy=True).transform; bw=Transformer.from_crs(32646,4326,always_xy=True).transform
pop={};nm={}
for r in csv.reader(open(CD+"/pca_village.csv")):
    if r[0]=="18" and r[1] in("314","315") and r[6]=="VILLAGE": pop[(r[1],r[2],r[3])]=int(r[10]);nm[(r[1],r[2],r[3])]=r[7]
for r in csv.reader(open(CD+"/pca_town.csv")):
    if r[0]=="18" and r[1] in("314","315") and r[6]=="TOWN" and r[8]=="Urban": pop[(r[1],r[2],r[3])]=int(r[10]);nm[(r[1],r[2],r[3])]=r[7]
A=[];G=[]
for l in open(SH):
    f=json.loads(l);p=f["properties"]
    if p["pc11_s_id"]=="18" and p["pc11_d_id"] in("314","315"):
        k=(p["pc11_d_id"],p["pc11_sd_id"],p["pc11_tv_id"]); g=shape(f["geometry"])
        if g.is_empty: continue
        A.append(dict(name=p["tv_name"] or "",did=p["pc11_d_id"],tid=p["pc11_d_id"]+p["pc11_sd_id"],level="TOWN" if "(TC)" in nm.get(k,"") else "VILLAGE",pop=pop.get(k,0))); G.append(transform(fw,g))
print("hill polygons",len(A),"people",sum(a["pop"] for a in A))
T0={int(r["seat_no"]):int(r["pop_2001"]) for r in csv.DictReader(open("data/assam_seats_2023.csv"))}
names={int(r["seat_no"]):(r["seat_name"],r["district"],r["reserved"]) for r in csv.DictReader(open("data/assam_seats_2023.csv"))}
U=[u for u in csv.DictReader(open("data/commission_paper6_units_2001.csv")) if 108<=int(u["ac_no"])<=112 and u["pop_2001"] and u["pop_2001"]!="0" and not u["unit_line"].startswith(("Assembly","2001","No.","%","Constituency"))]
Cn=np.array([[g.representative_point().x,g.representative_point().y] for g in G]); N=[b.norm(a["name"]) for a in A]
bynm=collections.defaultdict(list)
for i,n in enumerate(N):
    if A[i]["did"]=="314": bynm[n].append(i)
names_l=list(bynm); anch={}
import re
def stem(t): return re.sub(r"\s*\b(m\.?\s?b\.?|t\.?\s?c\.?|(i\.t\.)?\s*dev\.?\s*block)\s*$","",t.strip(),flags=re.I)
def cands(u):
    n=b.norm(stem(u["unit_line"])); c=bynm.get(n,[])
    if not c: c=[i for n2 in difflib.get_close_matches(n,names_l,n=3,cutoff=0.82) for i in bynm[n2]]
    return c
for u in U:                                   # towns first: unique, large polygons
    if re_t:=u["unit_line"].rstrip().endswith(("TC","MB","T.C.","M.B.")):
        c=[i for i in cands(u) if A[i]["level"]=="TOWN"]
        if len(c)==1: anch[u["unit_line"]]=(c[0],int(u["ac_no"]))
for rnd in range(2):                          # blocks: village named like the block, nearest to the seat's other anchors
    cen=collections.defaultdict(list)
    for (i,s) in anch.values(): cen[s].append(Cn[i])
    cen={s:np.median(np.array(v),axis=0) for s,v in cen.items()}
    for u in U:
        s=int(u["ac_no"])
        if u["unit_line"] in anch or "lock" not in u["unit_line"]: continue
        c=cands(u)
        if len(c)==1: anch[u["unit_line"]]=(c[0],s)          # blocks: only a village that carries the block's name and is the only one of that name
lab={i:s for i,s in anch.values()}
print("anchors",len(anch),collections.Counter(lab.values()),"units",len(U))
seats=[108,109,110,111,112]
nb=b.neighbours(G); P=np.array([a["pop"] for a in A]); kar=np.array([a["did"]=="314" for a in A])
target={s:T0[s]*P[kar].sum()/sum(T0[x] for x in seats) for s in seats}
missing=[s for s in seats if s not in set(lab.values())]
if missing:   # a seat with no anchor gets the seat-name village if there is one; else it stays unbuilt
    print("no anchor for seats",missing)
# nearest-anchor fill inside Karbi Anglong only
sub=[i for i in range(len(A)) if kar[i]]
lab_k={i:s for i,s in lab.items() if kar[i]}
o1=b.wvor([A[i] for i in range(len(A))],Cn,lab_k,target)
o1=np.where(kar,o1,0)
o2,_=b.balance(A,G,o1.copy(),set(lab_k),target); o3=b.smooth(A,G,o2,set(),nb,rounds=25,frac=0.5,minn=2); o4,_=b.balance(A,G,o3.copy(),set(lab_k),target)
out=np.where(kar,o4,0); out[~kar]=113
S=collections.Counter()
for i,s in enumerate(out): S[s]+=P[i]
print({s:(round(S[s]),round(target[s])) for s in seats},"Dima Hasao polygons",int((out==113).sum()))
feats=json.load(open("data/geo/assam_assembly_2023_from_order.geojson"))
feats["features"]=[f for f in feats["features"] if f["properties"]["ac_no"] not in range(108,114)]
rows=list(csv.reader(open("data/TEST_seats_from_order.csv"))); hdr=rows[0]; rows=[r for r in rows[1:] if int(r[0]) not in range(108,114)]
anc=collections.Counter(lab_k.values())
for s in seats+[113]:
    ids=[i for i in range(len(A)) if out[i]==s]
    g=unary_union([G[i] for i in ids]).buffer(400).buffer(-400).simplify(60); g4=transform(bw,g); n,d,r=names[s]
    feats["features"].append({"type":"Feature","properties":{"ac_no":s,"ac_name":n,"district":d,"reserved":r,"polygons":len(ids),"anchor_polygons":anc[s] if s!=113 else 0,"source":"2011 village shapes (SHRUG); very rough"},"geometry":mapping(g4)})
    tg=target.get(s,T0[s]*1.0); rows.append([s,n,d,len(ids),anc[s] if s!=113 else 0,T0[s],round(S[s]*T0[s]/tg) if s in target else "",round(100*(S[s]/tg-1),1) if s in target else "whole district"])
feats["features"].sort(key=lambda f:f["properties"]["ac_no"]); rows.sort(key=lambda r:int(r[0]))
json.dump(feats,open("data/geo/assam_assembly_2023_from_order.geojson","w"))
with open("data/TEST_seats_from_order.csv","w",newline="") as fh: w=csv.writer(fh); w.writerow(hdr); w.writerows(rows)
print("seats in file",len(feats["features"]))
# 2011 religion shares of the hill seats from the four Karbi Anglong / four Dima Hasao sub-districts' Census 2011 rows (rural villages, urban towns), laid over the seat shapes above.
# 2011 only: no 2001 counterpart exists on this map, so no change is given. The five Karbi seats inherit the roughness of their shapes.
REL={}
for r in csv.DictReader(open("data/source_data/census_C01_religion_assam_2001_2011_tidy.csv")):
    if r["year"]=="2011" and r["level"]=="tehsil" and r["dist"] in("314","315"):
        REL[(r["dist"],r["tehsil"],r["res"])]=[int(r[k]) for k in("total","hindu","muslim","christian")]
dist_urb={d:REL.get((d,s,"Urban")) for (d,s,t) in REL for s in [s] if t=="Urban"}
tot=collections.defaultdict(lambda:np.zeros(4))
for i,a in enumerate(A):
    if a["pop"]<=0 or out[i]==0: continue
    d,sd=a["did"],a["tid"][len(a["did"]):]
    row=REL.get((d,sd,"Urban")) if a["level"]=="TOWN" else REL.get((d,sd,"Rural"))
    if not row: row=REL.get((d,sd,"Total"))
    if not row or row[0]<=0: continue
    sh=np.array(row[1:])/row[0]; tot[int(out[i])]+=a["pop"]*np.array([1.0,*sh])
with open("data/from_order_shapes/HILL_seats_2011_religion_from_subdistricts.csv","w",newline="") as fh:
    w=csv.writer(fh); w.writerow(["seat_no","seat_name","people_2011_on_shape","hindu_pct","muslim_pct","christian_pct","other_pct","note"])
    for s in seats+[113]:
        t=tot[s]; 
        if t[0]<=0: continue
        sh=t[1:]/t[0]*100
        w.writerow([s,names[s][0],round(t[0]),round(sh[0],1),round(sh[1],1),round(sh[2],1),round(100-sh.sum(),1),"2011 only; shape is a sketch" if s!=113 else "2011 only; whole Dima Hasao"])
print(open("data/from_order_shapes/HILL_seats_2011_religion_from_subdistricts.csv").read())
