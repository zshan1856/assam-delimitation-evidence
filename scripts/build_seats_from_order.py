"""Build Assam 2023 assembly seats from the Delimitation Commission's own village lists (Paper-6), without any outline file.
Run from the repository root:  python3 scripts/build_seats_from_order.py        Needs shapely, pyshp, scipy, numpy.
Method (all inputs public: Commission Papers 5 and 6, SEDAC 2001 village polygons):
 1. Anchors. A Paper-6 unit with a 2001 population is matched to a SEDAC polygon: (a) same name and same population, (b) same population and a similar name,
    (c) same name inside the unit's district with a population not above the unit's (gaon panchayats and blocks are named after a head village or town).
    Matching is limited to the 2001 districts that the unit's 2023 district draws on (found from (a)).
 2. Fill. Every other polygon takes the seat of the nearest anchors in its own 2001 district (distance-weighted vote, anchors in the same sub-district count three times).
 3. Balance. The order gives each seat's 2001 population (Paper-5). Border polygons that are not anchors move from seats above their total to adjacent seats below it until
    each seat is within TOL of the total (totals scaled so that the built seats add up to the people on the map).
 4. Shape. Each seat is the union of its polygons, closed to remove slivers.
Not built: seats whose territory is not on the 2001 village map (Karbi Anglong, West Karbi Anglong and Dima Hasao are missing from SEDAC) and the ward-built Guwahati city seats.
Outputs: data/geo/assam_assembly_2023_from_order.geojson, data/TEST_seats_from_order.csv (per seat) and data/TEST_seats_from_order_holdout.csv (accuracy test)."""
import csv,re,collections,zipfile,tempfile,os,sys,json,difflib,random
import numpy as np, shapefile
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import make_valid
from scipy.spatial import cKDTree
TOL=0.05; USE4=True
def norm(s):
    s=s.lower()
    s=re.sub(r"\b(vcdc|village|gaon|gp|g\.p\.|g\.p|g p|excluding|exluding|town committee|municipal board|municipality board|municipality|board|m\.b\.|mb|t\.c\.|tc|og|dev\.?\s*block|development block|block)\b","",s)
    return re.sub(r"\(.*?\)|pt\.?\s*[ivx0-9]+|part\s*[ivx0-9]*|[^a-z0-9]","",s)
def load():
    tmp=tempfile.mkdtemp(); zipfile.ZipFile("data/source_data/SEDAC_india_village_2001_assam_shp.zip").extractall(tmp)
    rd=shapefile.Reader([os.path.join(tmp,n[:-4]) for n in os.listdir(tmp) if n.endswith(".shp")][0]); F=[x[0] for x in rd.fields[1:]]
    A=[];G=[]
    for sr in rd.iterShapeRecords():
        a=dict(zip(F,sr.record))
        if a["LEVEL"] in("VILLAGE","TOWN",""):
            g=make_valid(shape(sr.shape.__geo_interface__))
            if g.is_empty: continue
            A.append(dict(name=a["NAME"],did=a["DID"],tid=a["DID"]+a["TID"],level=a["LEVEL"],pop=int(a["TOT_P"] or 0))); G.append(g)
    return A,G
SEATNAME={}; STAGE4={}; T0S={}
def anchors(A,G,U,UP=()):
    idx=collections.defaultdict(list); bypop=collections.defaultdict(list); bynm=collections.defaultdict(list)
    N=[norm(a["name"]) for a in A]
    for i,a in enumerate(A):
        if a["pop"]>0: idx[(N[i],a["pop"])].append(i); bypop[a["pop"]].append(i)
        bynm[N[i]].append(i)
    vote=collections.defaultdict(collections.Counter)
    for u in U:
        c=idx.get((norm(u["unit_line"]),int(u["pop_2001"])))
        if c and len(c)==1: vote[u["district"]][A[c[0]]["did"]]+=1
    allowed={d:{k for k,n in c.items() if n>=max(1,0.03*sum(c.values()))} for d,c in vote.items()}
    for d,v in {"KAMRUP ( METROPOLITAN )":{"06"},"MAJULI":{"17"},"SOUTH SALMARA":{"02"}}.items():   # districts made after 2001: the 2001 district they were carved from
        allowed[d]=allowed.get(d,set())|v
    anch={};how={}
    for k,u in enumerate(U):
        p=int(u["pop_2001"]);al=allowed.get(u["district"],set());nm=norm(u["unit_line"])
        c=[i for i in idx.get((nm,p),[]) if A[i]["did"] in al]
        if len(c)==1: anch[k]=c[0];how[k]="exact";continue
        c=[i for i in bypop.get(p,[]) if A[i]["did"] in al and difflib.SequenceMatcher(None,nm,N[i]).ratio()>=0.8]
        if len(c)==1: anch[k]=c[0];how[k]="fuzzy"
    names=list(bynm); Cn=np.array([[g.representative_point().x,g.representative_point().y] for g in G])
    def cent():
        d=collections.defaultdict(list)
        for k,i in anch.items(): d[int(U[k]["ac_no"])].append(Cn[i])
        return {s:np.median(np.array(v),axis=0) for s,v in d.items()}
    for rnd in range(2):
        ce=cent()
        for k,u in enumerate(U):
            if k in anch: continue
            p=int(u["pop_2001"]);al=allowed.get(u["district"],set());nm=norm(u["unit_line"]);s=int(u["ac_no"])
            if len(nm)<3: continue
            c=[i for i in bynm.get(nm,[]) if A[i]["did"] in al and A[i]["pop"]<=p]
            if not c:
                for n2 in difflib.get_close_matches(nm,names,n=6,cutoff=0.86): c+=[i for i in bynm[n2] if A[i]["did"] in al and A[i]["pop"]<=p]
            if c:
                anch[k]=min(c,key=lambda i:np.hypot(*(Cn[i]-ce[s]))) if s in ce else max(c,key=lambda i:(A[i]["level"]=="TOWN",A[i]["pop"]));how[k]="name" 
    # stage 4 (only for seats that still have no anchor): (a) villages and gaon panchayats listed by name without a population: one polygon of that name inside the seat's
    # districts, kept if within 25 km of the median of such matches; (b) a whole 2001 sub-district whose people are 90-105% of the seat's Paper-5 total (Majuli island).
    # Using these name-only anchors for every seat was tested and lowered hold-out accuracy (77% against 81%), so they are not used elsewhere.
    have={int(U[k]["ac_no"]) for k in anch}
    for s_no in sorted({int(u["ac_no"]) for u in U}-have):
        al=set().union(*[allowed.get(u["district"],set()) for u in list(U)+list(UP) if int(u["ac_no"])==s_no])
        hits=[];multi=[]
        for u in UP:
            if int(u["ac_no"])!=s_no: continue
            c=[i for i in bynm.get(norm(u["unit_line"]),[]) if A[i]["did"] in al and len(norm(u["unit_line"]))>=4]
            if len(c)==1: hits.append(c[0])
            elif c: multi.append(c)
        if len(hits)>=2:
            med0=np.median(Cn[hits],axis=0)
            for c in multi:
                j=min(c,key=lambda i:np.hypot(*(Cn[i]-med0)))
                if np.hypot(*(Cn[j]-med0))<=15000: hits.append(j)
            med=np.median(Cn[hits],axis=0); claimed=set(anch.values()); hits=[i for i in hits if np.hypot(*(Cn[i]-med))<=25000 and i not in claimed]
            for i in hits: STAGE4[i]=s_no
            if hits: print("seat",s_no,"name-only anchors",len(hits)); continue
        stems={re.sub(r"(?i)\s*(i\.t\.)?\s*dev\.?\s*block.*$","",u["parent_line"]).strip().lower() for u in list(U)+list(UP) if int(u["ac_no"])==s_no and re.search(r"(?i)dev\.?\s*block",u["parent_line"])}
        sub=[i for i,a in enumerate(A) if a["did"] in al and any(len(t)>=5 and t.split()[0] in a["name"].lower() for t in stems) and i not in anch.values()]
        if len(sub)>=3:
            med=np.median(Cn[sub],axis=0); sub=[i for i in sub if np.hypot(*(Cn[i]-med))<=25000]
            for i in sub: STAGE4[i]=s_no
            print("seat",s_no,"polygons named like its development block",len(sub)); continue
        ts=collections.Counter()
        for i,a in enumerate(A):
            if a["did"] in al: ts[a["tid"]]+=a["pop"]
        whole=all(re.search(r'(?i)dev|block',u['unit_line']) for u in U if int(u['ac_no'])==s_no) and not any('(Part)' in u['parent_line'] for u in list(U)+list(UP) if int(u['ac_no'])==s_no)
        fit=[] if not whole else [t for t,v in ts.items() if 0.90*T0S[s_no]<=v<=1.05*T0S[s_no]]
        if len(fit)==1:
            for i,a in enumerate(A):
                if a["tid"]==fit[0]: STAGE4[i]=s_no
            print("seat",s_no,"whole sub-district",fit[0])
    # seats still without an anchor: use the polygon named like the seat or like one of its units, anywhere in the seat's districts
    for s_no in sorted({int(u["ac_no"]) for u in U}-{int(U[k]["ac_no"]) for k in anch}):
        al=set().union(*[allowed.get(u["district"],set()) for u in U if int(u["ac_no"])==s_no])
        sn=norm(SEATNAME[s_no]) if s_no in SEATNAME else ""
        for cand in [sn]+[norm(u["unit_line"]) for u in U if int(u["ac_no"])==s_no]:
            c=[i for i in bynm.get(cand,[]) if A[i]["did"] in al and len(cand)>=4]
            if c:
                k=next(k for k,u in enumerate(U) if int(u["ac_no"])==s_no); anch[k]=max(c,key=lambda i:(A[i]["level"]=="TOWN",A[i]["pop"])); how[k]="seat name"; break
    return anch,how,allowed,Cn
def fill(A,Cn,lab):
    ai=np.array(list(lab)); asx=np.array([lab[i] for i in ai]); tree=cKDTree(Cn[ai]); did=np.array([a["did"] for a in A]); tid=np.array([a["tid"] for a in A])
    tseats=collections.defaultdict(collections.Counter)
    for i,s in lab.items(): tseats[tid[i]][s]+=1
    out=np.zeros(len(A),int)
    for i in range(len(A)):
        if i in lab: out[i]=lab[i];continue
        t=tseats.get(tid[i])
        if t and len(t)==1 and sum(t.values())>=3: out[i]=next(iter(t));continue
        d,j=tree.query(Cn[i],k=min(60,len(ai))); w=collections.Counter(); n=0
        for dd,jj in zip(d,j):
            if did[ai[jj]]!=did[i]: continue
            w[asx[jj]]+=(3.0 if tid[ai[jj]]==tid[i] else 1.0)/(dd+300.0); n+=1
            if n>=6: break
        if not w: w[asx[j[0]]]=1
        out[i]=w.most_common(1)[0][0]
    return out
def wvor(A,Cn,lab,target,iters=150):
    """Balanced (weighted) nearest-anchor assignment: polygon -> seat with the smallest distance/weight; weights tuned so seat people approach the targets."""
    did=np.array([a["did"] for a in A]); P=np.array([a["pop"] for a in A]); seats=sorted(set(lab.values()))
    by=collections.defaultdict(list)
    for i,s in lab.items(): by[s].append(i)
    D=np.full((len(A),len(seats)),np.inf)
    for c,s in enumerate(seats):
        ids=np.array(by[s]); tr=cKDTree(Cn[ids]); d,_=tr.query(Cn); D[:,c]=d+200.0
        okd={did[i] for i in ids}                      # only 2001 districts where the seat has anchors
        D[~np.isin(did,list(okd)),c]=np.inf
    allinf=np.isinf(D).all(axis=1)
    for i in np.where(allinf)[0]: D[i,:]=cKDTree(Cn[list(lab)]).query(Cn[i])[0]+200.0  # fallback
    w=np.ones(len(seats)); tv=np.array([target[s] for s in seats]); fixed=np.zeros(len(A),bool); fx=np.zeros(len(A),int)
    for i,s in lab.items(): fixed[i]=True; fx[i]=seats.index(s)
    for it in range(iters):
        a=np.argmin(D/w,axis=1); a[fixed]=fx[fixed]
        S=np.bincount(a,weights=P,minlength=len(seats))
        w*=np.clip((tv/np.maximum(S,1))**0.35,0.8,1.25)
    a=np.argmin(D/w,axis=1); a[fixed]=fx[fixed]
    return np.array([seats[k] for k in a])
def balance(A,G,out,fixed,target,tol=TOL,rounds=60):
    tree=STRtree([g.buffer(100) for g in G]); nb=[[] for _ in G]
    for i,g in enumerate(G):
        for j in tree.query(g.buffer(100)):
            if j!=i: nb[i].append(int(j))
    P=np.array([a["pop"] for a in A]); did=[a["did"] for a in A]
    S=collections.Counter()
    for i,s in enumerate(out): S[s]+=P[i]
    elig=collections.defaultdict(set)
    for i,s in enumerate(out):
        if i in fixed: elig[s].add(did[i])
    moved=0
    for r in range(rounds):
        mv=0
        for i in sorted(range(len(A)),key=lambda i:-P[i]):
            if i in fixed or P[i]==0: continue
            s=out[i]
            if S[s]<=target.get(s,S[s])*(1+tol): continue
            best=None
            for j in nb[i]:
                t=out[j]
                if t==s or t not in target or did[i] not in elig[t]: continue
                if S[t]+P[i]>target[t]*(1+tol): continue
                gap=S[t]/target[t]
                if best is None or gap<best[0]: best=(gap,t)
            if best and S[s]-P[i]>=target[s]*(1-2*tol):
                t=best[1]; out[i]=t; S[s]-=P[i]; S[t]+=P[i]; mv+=1
        moved+=mv
        if mv==0: break
    return out,moved
def smooth(A,G,out,fixed,nb,rounds=4,frac=0.6,minn=3):
    out=out.copy(); P=np.array([a["pop"] for a in A])
    for r in range(rounds):
        ch=0
        for i in range(len(A)):
            if i in fixed or not nb[i]: continue
            c=collections.Counter(out[j] for j in nb[i]); t,n=c.most_common(1)[0]
            if t!=out[i] and t!=0 and n>=minn and n/len(nb[i])>=frac and out[i]!=0 and any(A[j]["did"]==A[i]["did"] for j in nb[i] if out[j]==t): out[i]=t; ch+=1
        if ch==0: break
    return out
def neighbours(G):
    tree=STRtree([g.buffer(100) for g in G]); nb=[[] for _ in G]
    for i,g in enumerate(G):
        for j in tree.query(g.buffer(100)):
            if j!=i: nb[i].append(int(j))
    return nb
def pipeline(A,G,Cn,lab,T0,nb,far=30000,hill=("19","20")):
    P=np.array([a["pop"] for a in A]); seats=sorted(set(lab.values()))
    out=fill(A,Cn,lab)
    ai=np.array(list(lab)); dmin=cKDTree(Cn[ai]).query(Cn)[0]
    dead=np.array([(a["did"] in hill) or d>far for a,d in zip(A,dmin)])
    for i in range(len(A)):
        if dead[i] and i not in lab: out[i]=0
    f=sum(P[i] for i in range(len(A)) if out[i]!=0 and out[i] in seats)/sum(T0[s] for s in seats); target={s:T0[s]*f for s in seats}
    o1=wvor(A,Cn,lab,target); o1[dead & ~np.isin(np.arange(len(A)),list(lab))]=0
    o2,_=balance(A,G,o1.copy(),set(lab),target); o3=smooth(A,G,o2,set(lab),nb); o4,_=balance(A,G,o3.copy(),set(lab),target)
    return o4,o1,f,target
def main():
    U=[u for u in csv.DictReader(open("data/commission_paper6_units_2001.csv")) if u["pop_2001"] and u["pop_2001"]!="0"]
    T0={int(r["seat_no"]):int(r["pop_2001"]) for r in csv.DictReader(open("data/assam_seats_2023.csv"))}
    names={int(r["seat_no"]):(r["seat_name"],r["district"],r["reserved"]) for r in csv.DictReader(open("data/assam_seats_2023.csv"))}
    T0S.update(T0); SEATNAME.update({k:v[0] for k,v in names.items()})
    UP=[u for u in csv.DictReader(open("data/commission_paper6_units_2001.csv")) if not(u["pop_2001"] and u["pop_2001"]!="0") and u["part_flag"]=="" and not u["unit_line"].startswith(("Assembly","2001","No.","%","Constituency")) and u["parent_line"]!=u["unit_line"]]
    A,G=load(); anch,how,allowed,Cn=anchors(A,G,U,UP if USE4 else ())
    lab={i:int(U[k]["ac_no"]) for k,i in anch.items()}
    for i,s_ in STAGE4.items():
        if i in lab and lab[i]!=s_: print('stage-4 anchor of seat',s_,'is already an anchor of seat',lab[i],A[i]['name'])
        lab.setdefault(i,s_)
    print("polygons",len(A),"anchors",len(anch),collections.Counter(how.values()),"people in anchored units",sum(int(U[k]["pop_2001"]) for k in anch),"of",sum(int(u["pop_2001"]) for u in U))
    # hold-out: hide a quarter of the anchors, rebuild, see how many hidden polygons land in their seat
    P=np.array([a["pop"] for a in A]); nb=neighbours(G); built=sorted(set(lab.values()))
    exact={i for k,i in anch.items() if how[k]=="exact"}
    random.seed(7); ks=sorted(exact); random.shuffle(ks); hold=ks[:len(ks)//4]; tr={i:s for i,s in lab.items() if i not in set(hold)}
    ot,_,_,_=pipeline(A,G,Cn,tr,T0,nb)
    acc=sum(ot[i]==lab[i] for i in hold)/len(hold); accp=sum(P[i] for i in hold if ot[i]==lab[i])/sum(P[i] for i in hold)
    print("full-pipeline hold-out (a quarter of the exact name-and-population matches hidden, %d polygons): %.1f%% of polygons and %.1f%% of their people land in the seat the order lists"%(len(hold),100*acc,100*accp))
    out2,out1,f,target=pipeline(A,G,Cn,lab,T0,nb)
    S=collections.Counter(); S0=collections.Counter()
    for i,s in enumerate(out2): S[s]+=P[i]
    for i,s in enumerate(out1): S0[s]+=P[i]
    e0=[abs(S0[s]/target[s]-1) for s in built]; e1=[abs(S[s]/target[s]-1) for s in built]
    print("scale %.3f; built seats %d; seat population error vs order: weighted-Voronoi median %.1f%% p90 %.1f%%, final median %.1f%% p90 %.1f%%"%(f,len(built),100*np.median(e0),100*np.percentile(e0,90),100*np.median(e1),100*np.percentile(e1,90)))
    print('seats not built (no anchor):',[s for s in sorted(T0) if s not in built])
    # shapes
    feats=[];rows=[];anc=collections.Counter(lab.values())
    for sno in built:
        ids=[i for i,x in enumerate(out2) if x==sno]
        g=unary_union([G[i] for i in ids]).buffer(400).buffer(-400)
        from pyproj import Transformer; from shapely.ops import transform
        g4=transform(Transformer.from_crs(32644,4326,always_xy=True).transform,g.simplify(60))
        nm,dist,res=names[sno]
        feats.append({"type":"Feature","properties":{"ac_no":sno,"ac_name":nm,"district":dist,"reserved":res,"polygons":len(ids),"anchor_polygons":anc[sno]},"geometry":mapping(g4)})
        rows.append([sno,nm,dist,len(ids),anc[sno],T0[sno],round(S[sno]/f),round(100*(S[sno]/target[sno]-1),1)])
    json.dump({"type":"FeatureCollection","features":feats},open("data/geo/assam_assembly_2023_from_order.geojson","w"))
    with open("data/TEST_seats_from_order.csv","w",newline="") as fh:
        w=csv.writer(fh); w.writerow(["seat","name","district","polygons","anchor_polygons","people_2001_order","people_2001_on_built_shape","pct_off_scaled_target"]); w.writerows(rows)
    return A,G,out2,lab,built,names,T0,f,S
if __name__=="__main__": main()
