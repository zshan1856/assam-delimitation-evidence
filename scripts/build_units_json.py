"""Builds site/units.json from data/commission_paper6_units_2001.csv: for each seat, the Commission's list of units.
Usage: python3 scripts/build_units_json.py   (run from anywhere)
Format: {seat_no: [[parent_or_empty, [[unit, people, sc, st], ...]], ...]}  (parent set when the unit list sits under a "(Part)" parent)"""
import csv,json,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
seats=collections.OrderedDict()
for r in csv.DictReader(open(R/'data/commission_paper6_units_2001.csv')):
    g=seats.setdefault(int(r['ac_no']),collections.OrderedDict())
    if r['part_flag']=='part' and r['pop_2001']=='': g.setdefault(r['parent_line'],[]); continue   # header line of a split unit, no figures of its own
    if r['part_flag']=='part': r=dict(r,parent_line='')   # a part-unit that carries its own figures
    par=r['parent_line'] if r['parent_line']!=r['unit_line'] else ''
    g.setdefault(par,[]).append([r['unit_line'],int(r['pop_2001'] or 0),int(r['sc_2001'] or 0),int(r['st_2001'] or 0)])
out={str(n):[[p,rows] for p,rows in g.items() if rows] for n,g in seats.items()}
json.dump(out,open(R/'site/units.json','w'),separators=(',',':'),ensure_ascii=False)
tot=sum(sum(x[1] for p,rows in v for x in rows) for v in out.values()); print(len(out),'seats; people in listed lines',tot)
import csv as _c
pop={int(r['seat_no']):int(r['pop_2001']) for r in _c.DictReader(open(R/'data/assam_seats_2023.csv'))}
bad=[n for n,v in out.items() if sum(x[1] for p,rows in v for x in rows)!=pop[int(n)]]
print('seats whose listed lines do not add to the seat total:',bad)
