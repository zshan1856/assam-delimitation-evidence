# Run inside a folder holding p.txt (text of the Commission paper) and paper5_ac_2001.csv.
import re, csv, json
L=open('p.txt').read().split('\n')[8566:]
P5={int(r['ac_no']):r for r in csv.DictReader(open('paper5_ac_2001.csv'))}
pcs=[];cur=None
rowre=re.compile(r'^\s*(?:(\d+)\s*-\s*([A-Z][A-Z\-\. \(\)]*?)\s{2,})?(\d+)\s*-\s*([A-Z][A-Z\-\. \(\)]*?)\s+(\d{5,7})\s+(\d+)\s+(\d+)\s+([A-Z][A-Z \(\)\.]+?)\s*$')
for l in L:
    m=rowre.match(l)
    if m:
        pn,pname,an,aname,t,sc,st,dist=m.groups()
        if pn: cur=dict(no=int(pn),name=pname.strip(),acs=[],dev=None); pcs.append(cur)
        cur['acs'].append(dict(no=int(an),name=aname.strip(),pop=int(t),sc=int(sc),st=int(st),dist=dist.strip()))
    elif cur and 'Grand Total' in l:
        n=re.findall(r'-?\d+\.?\d*',l); cur['gt']=[float(x) for x in n]
print(len(pcs),'PCs',sum(len(p['acs']) for p in pcs),'ACs')
bad=0
for p in pcs:
    tp=sum(a['pop'] for a in p['acs']); g=p.get('gt')
    ok=(g is not None and int(g[0])==tp)
    p['pop']=tp;p['sc']=sum(a['sc'] for a in p['acs']);p['st']=sum(a['st'] for a in p['acs'])
    p['dev_paper']=g[-1] if g else None
    for a in p['acs']:
        o=P5[a['no']]
        if (int(o['pop_2001']),int(o['sc_2001']),int(o['st_2001']))!=(a['pop'],a['sc'],a['st']): bad+=1; print('AC mismatch',a, o)
    print(p['no'],p['name'],len(p['acs']),tp,'sumcheck',ok,'paper dev',p['dev_paper'],'mine %.2f'%(100*(tp/1903966-1)))
print('AC mismatches',bad,'| all ACs distinct',len({a['no'] for p in pcs for a in p['acs']}),'| total',sum(p['pop'] for p in pcs))
json.dump(pcs,open('paper7_pcs.json','w'))
