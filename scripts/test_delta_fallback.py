"""Backtest of the 2011 method's fallback: predict a sub-district's 2011 rural mix as its 2001 mix plus its district
cluster's change, and compare with the 2011 mix the census actually published for the name-matched sub-district.
Usage: python3 scripts/test_delta_fallback.py        Writes data/TEST_delta_fallback_backtest.csv

Read this honestly: only sub-districts whose name match passed the checks in build_2011_estimates.py ("clean" ones) have a
trustworthy actual 2011 mix. The checks themselves throw out units whose swing is more than 7 points from the cluster, so
the errors measured here are cut off at about 7 points by design. The test shows how well the fallback does for ordinary
units. It cannot measure units that were redrawn, which is exactly where the fallback is used."""
import sys,csv,os
from pathlib import Path
REPO=Path(__file__).resolve().parents[1]
src=open(REPO/'scripts/build_2011_estimates.py').read().split('# ---- villages')[0]
sys.argv=[sys.argv[0]]
g={'__file__':str(REPO/'scripts/build_2011_estimates.py'),'__name__':'bt'}
exec(compile(src,'build_2011_estimates.py','exec'),g)
rows=[]
for (d,t),ms in g['match'].items():
    if not ms: continue                      # weak or unmatched: no trustworthy actual
    m01=g['mixes']((2001,'tehsil',d,t,'Rural')); m11=g['mixfrom'](ms,'Rural'); sh=g['shifted'](m01,d,'Rural')
    p=g['rel'][(2001,'tehsil',d,t,'Rural')]['_all']
    for topic,keys in (('rel',('muslim','hindu','christian')),('lang',('assamese','bengali','bodo','hindi'))):
        if not(m01[topic] and m11[topic] and sh[topic]): continue
        for k in keys:
            rows.append((topic,k,d,t,p,100*(sh[topic][k]-m11[topic][k]),100*(m11[topic][k]-m01[topic][k])))
def wq(vals,q):   # population-weighted quantile of |error|
    v=sorted(vals,key=lambda x:x[0]); tot=sum(w for _,w in v); c=0
    for x,w in v:
        c+=w
        if c>=q*tot: return x
out=[]
for topic,k in sorted({(r[0],r[1]) for r in rows}):
    rr=[r for r in rows if r[0]==topic and r[1]==k]
    err=[(abs(r[5]),r[4]) for r in rr]; naive=[(abs(r[6]),r[4]) for r in rr]
    out.append([topic,k,len(rr),round(wq(err,.5),2),round(wq(err,.9),2),round(wq(naive,.5),2),round(wq(naive,.9),2)])
w=csv.writer(open(REPO/'data/TEST_delta_fallback_backtest.csv','w',newline=''))
w.writerow(['topic','group','clean_tehsils','fallback_abs_error_p50_pts','fallback_abs_error_p90_pts','no_change_abs_error_p50_pts','no_change_abs_error_p90_pts'])
w.writerows(out)
print('clean tehsils with an actual 2011 mix:',len({(r[2],r[3]) for r in rows}))
print('topic group n  fallback p50 p90 | keep-2001-mix p50 p90   (points, population weighted)')
for r in out: print(*r)
