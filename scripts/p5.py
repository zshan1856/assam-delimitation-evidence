# Reference copy of a build step. Input and output folders live under WORK (set the ADE_WORK
# environment variable; default ./work). Expected sub-folders are named in the paths below;
# the raw inputs are downloads described in SOURCES.md and scripts/README.md.
import os
WORK=os.environ.get('ADE_WORK','work')
import re, csv, statistics, json
t=open('p.txt').read().split('\f')
rows=[]; dist=None
pat=re.compile(r'^\s*(\d+)\s*-\s*(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s*$')
for i in (12,13,14):
    blank=True
    for line in t[i].split('\n'):
        if not line.strip(): blank=True; continue
        m=pat.match(line)
        if m:
            n,name,p,sc,st,a,b=m.groups()
            if blank: dist=(int(n),name.strip())
            else: rows.append((int(n),re.sub(r'\s+',' ',name).strip(),dist[1],int(p),int(sc),int(st)))
        blank=False
print(len(rows),'seats; nums contiguous:',[r[0] for r in rows]==list(range(1,127)))
tot=sum(r[3] for r in rows); print('sum pop',tot,'sc',sum(r[4] for r in rows),'st',sum(r[5] for r in rows),'(Paper-1: 26655528, SC 1825949)')
w=csv.writer(open('paper5_ac_2001.csv','w',newline='')); w.writerow(['ac_no','ac_name','district','pop_2001','sc_2001','st_2001']); w.writerows(rows)
avg=tot/126; dev=[(r[3]/avg-1)*100 for r in rows]
print('avg %.0f; deviation min %.1f%% max %.1f%%; within +-10%%: %d of 126'%(avg,min(dev),max(dev),sum(abs(d)<=10 for d in dev)))
# compare to area-based 2011 estimate
est={int(r['ac_no']):float(r['pop_area_estimate']) for r in csv.DictReader(open(WORK+'/join/seat_pop_new.csv'))}
T=sum(est.values()); import math
sh=[(r[0],r[1],r[3]/tot,est[r[0]]/T) for r in rows]
d=[(a-b)/a*100 for _,_,a,b in sh]
print('2011 area-estimate share vs official 2001 share: median abs diff %.1f%%, worst:'%statistics.median(abs(x) for x in d),sorted(((round(x,1),r[0],r[1]) for x,r in zip(d,sh)),key=lambda z:-abs(z[0]))[:6])
xs=[a for *_,a,b in sh]; ys=[b for *_,a,b in sh]
mx,my=statistics.mean(xs),statistics.mean(ys); r=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys)); print('correlation %.3f'%r)
for k in (21,50,36,24,22,23): print(k,[x for x in rows if x[0]==k][0], 'est share',round(est[k]/T*tot))
