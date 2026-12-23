"""Leave-one-out spread test: how far does a tehsil's own rural share sit from the
rest of its district? Compares each mother tongue with religion shares.
Usage: python3 test_language_bands.py LANGUAGE_TIDY_CSV RELIGION_TIDY_CSV OUT_CSV"""
import csv,collections,sys
import numpy as np
LANG,REL,OUT=sys.argv[1:4]
G={'001000':'assamese','002000':'bengali','003000':'bodo','006000':'hindi','014000':'nepali','086000':'mishing','052000':'karbi'}
tot=collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(LANG)):
    if r['year']!='2001' or r['rowtype']!='group' or r['level']!='tehsil': continue
    k=(r['dist'],r['sub']); tot[k]['_all']+=int(r['rural_p'])
    if r['code'] in G: tot[k][G[r['code']]]+=int(r['rural_p'])
rel={}
for r in csv.DictReader(open(REL)):
    if r['year']=='2001' and r['level']=='tehsil' and r['res']=='Rural': rel[(r['dist'],r['tehsil'])]=(int(r['total']),int(r['muslim']),int(r['hindu']),int(r['christian']))
def loo(vals):
    byd=collections.defaultdict(list)
    for k in vals: byd[k[0]].append(k)
    out=[]
    for ks in byd.values():
        if len(ks)<2: continue
        N=sum(vals[k][0] for k in ks); C=sum(vals[k][1] for k in ks)
        for k in ks:
            n,c=vals[k]
            if n>0 and N-n>0: out.append((n,abs(100*c/n-100*(C-c)/(N-n))))
    return out
def stats(o):
    w=np.array([x[0] for x in o],float); e=np.array([x[1] for x in o]); i=np.argsort(e); cw=np.cumsum(w[i])/w.sum()
    q=lambda p:e[i][np.searchsorted(cw,p)]
    return len(o),round(float(q(.5)),1),round(float(q(.9)),1),round(float((w*e).sum()/w.sum()),1)
rows=[]
for k in G.values(): rows.append(('mother tongue',k)+stats(loo({t:(c['_all'],c[k]) for t,c in tot.items()})))
for j,nm in ((1,'muslim'),(2,'hindu'),(3,'christian')): rows.append(('religion',nm)+stats(loo({t:(v[0],v[j]) for t,v in rel.items()})))
w=csv.writer(open(OUT,'w',newline='')); w.writerow(['kind','measure','tehsils','median_gap_pp','p90_gap_pp','mean_gap_pp']); w.writerows(rows)
for r in rows: print(*r)
