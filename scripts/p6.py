# Run inside a folder holding p.txt (text of the Commission paper) and paper5_ac_2001.csv.
import re, csv, collections
pages=open('p.txt').read().split('\f')
numx=re.compile(r'^(.*?\S)\s{2,}((?:-?\d+(?:\.\d+)?\s+)*-?\d+(?:\.\d+)?)\s*$')
class _M:
    def __init__(s,g): s.g=g
    def group(s,i): return s.g[i]
class _N:
    def match(self,line):
        m=numx.match(line)
        if not m: return None
        tk=m.group(2).split()
        if len(tk) not in (3,5,6) or not re.fullmatch(r'\d+',tk[0]) or not re.fullmatch(r'\d+',tk[1]): return None
        return _M((None,m.group(1),tk[0],tk[1],tk[2]))
num=_N()
dist_re=re.compile(r'^\s*(\d+)\s*-\s*DISTRICT:\s*(.+?)\s*$')
ac_re=re.compile(r'^(\d+)\s*-\s*([A-Z][A-Z\- \(\)\.]*?)(?:\s{2,}(.*))?$')
rows=[]; totals={}; dist=None; ac=None; parent=''; start=None
for pi in range(15,len(pages)):
    p=pages[pi]
    if 'PAPER - 7' in p or 'PAPER-7' in p.replace(' ',''):
        if pi>20: print('Paper-7 at page',pi+1); break
    for line in p.split('\n'):
        if not line.strip() or re.match(r'^\s*Page \d+\s*$',line): continue
        if re.match(r'^\s*(Total|SC|ST)\s*:',line) or 'District Average' in line: continue
        m=dist_re.match(line)
        if m: dist=m.group(2); continue
        am=ac_re.match(line) if line[:1].isdigit() else None
        body=line
        if am:
            prev_ac=ac
            ac=(int(am.group(1)),am.group(2).strip()); body=' '*15+(am.group(3) or ''); parent=''
            if not (am.group(3) or '').strip(): continue
            ro=re.fullmatch(r'(\d+)\s+(\d+)\s+(\d+)\s+[\d.]+\s+[\d.]+',(am.group(3) or '').strip())
            if ro and rows and rows[-1][5]=='' and prev_ac is not None and rows[-1][0]==prev_ac[0]:
                rows[-1][0],rows[-1][1]=ac; rows[-1][5:8]=[int(ro.group(1)),int(ro.group(2)),int(ro.group(3))]; continue
        s=body.strip()
        if not s or ac is None: continue
        if s.startswith('Grand Total'):
            n=re.findall(r'-?[\d.]+',s); totals[ac]=(int(float(n[0])),int(float(n[1])),int(float(n[2])),float(n[5]) if len(n)>5 else None); continue
        on=re.fullmatch(r'(\d+)\s+(\d+)\s+(\d+)\s+[\d.]+\s+[\d.]+',s)
        if on and rows and rows[-1][5]=='' and rows[-1][0]==ac[0]:
            rows[-1][5:8]=[int(on.group(1)),int(on.group(2)),int(on.group(3))]; continue
        two=None if num.match(body) else re.fullmatch(r'(.*?\S)\s{2,}(\d+)\s+\d+\.\d+\s+\d+\.\d+',s)
        if two:
            rows.append([ac[0],ac[1],dist,parent,two.group(1),int(two.group(2)),0,0,'']); continue
        nm=num.match(body)
        if nm:
            name=nm.group(1).strip(); rows.append([ac[0],ac[1],dist,parent,name,int(nm.group(2)),int(nm.group(3)),int(float(nm.group(4))),'part' if '(Part)' in name else ''])
        else:
            if re.search(r'(Dev\.? ?Blk?\.?|Dev\.? Block|Circle|Town|Municipal|Board|Committee|Corporation).*',s) or s.endswith('(Part)'):
                parent=s
            rows.append([ac[0],ac[1],dist,parent,s,'','','','part' if '(Part)' in s else ''])
print('rows',len(rows),'seats with totals',len(totals))
w=csv.writer(open('paper6_units.csv','w',newline='')); w.writerow(['ac_no','ac_name','district','parent_line','unit_line','pop_2001','sc_2001','st_2001','part_flag']); w.writerows(rows)
P5={int(r['ac_no']):(int(r['pop_2001']),int(r['sc_2001']),int(r['st_2001'])) for r in csv.DictReader(open('paper5_ac_2001.csv'))}
bad=[]; 
sums=collections.defaultdict(lambda:[0,0,0])
for r in rows:
    if r[5]!='':
        for k in range(3): sums[r[0]][k]+=r[5+k]
for n in range(1,127):
    t=[v for (a,_),v in totals.items() if a==n]
    if not t: bad.append((n,'no total')); continue
    if t[0][:3]!=P5[n]: bad.append((n,'total!=paper5',t[0][:3],P5[n]))
    elif tuple(sums[n])!=P5[n]: bad.append((n,'unit sum',tuple(sums[n]),P5[n]))
print('seats checked ok: %d of 126; issues: %d'%(126-len(bad),len(bad))); print(bad[:12])
