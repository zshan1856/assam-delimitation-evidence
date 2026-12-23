import xlrd, csv, re
def load(p,yr):
    s=xlrd.open_workbook(p).sheet_by_index(0)
    hdr=[s.row_values(2),s.row_values(3)]
    cols=[('total',7),('hindu',10),('muslim',13),('christian',16),('sikh',19),('buddhist',22),('jain',25),('other',28),('notstated',31)]
    out=[]
    for r in range(7,s.nrows):
        v=s.row_values(r)
        if not v[0] or not str(v[5]).strip(): continue
        d=str(v[2]).strip(); t=str(v[3]).strip(); tw=str(v[4]).strip()
        lvl='state' if set(d)<={'0'} else ('district' if set(t)<={'0'} else ('tehsil' if set(tw)<={'0'} else 'town'))
        row=dict(year=yr,level=lvl,dist=d,tehsil=t,town=tw,name=str(v[5]).strip(),res=str(v[6]).strip())
        for k,c in cols:
            try: row[k]=int(float(v[c]))
            except: row[k]=0
        out.append(row)
    return out
A=load('/mnt/user-data/uploads/abb88605-PC01_C01_18.xls',2001)+load('/mnt/user-data/uploads/457d5482-DDW18C-01_MDDS.XLS',2011)
with open('religion_all.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(A[0].keys())); w.writeheader(); w.writerows(A)
import collections
c=collections.Counter((a['year'],a['level'],a['res']) for a in A); print(sorted(c.items()))
for y in (2001,2011):
    tot=[a for a in A if a['year']==y and a['level']=='state' and a['res']=='Total'][0]; print(y,'state',tot['total'],'sum religions',sum(tot[k] for k in ('hindu','muslim','christian','sikh','buddhist','jain','other','notstated')))
    ds=[a for a in A if a['year']==y and a['level']=='district' and a['res']=='Total']; print(' districts',len(ds),sum(d['total'] for d in ds))
    ts=[a for a in A if a['year']==y and a['level'] in('tehsil','town') and a['res']=='Total']
    print(' tehsil+town rows',len(ts),'sum',sum(d['total'] for d in ts))
for a in [a for a in A if a['year']==2001 and a['level']=='district' and a['res']=='Total'][:25]: print(2001,a['dist'],a['name'],a['total'],'Muslim %.1f%%'%(100*a['muslim']/a['total']))
