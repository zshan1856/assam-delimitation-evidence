"""Re-check the published tables against the Commission's printed totals. Run from the repository root:  python3 scripts/validate.py
Needs only the Python standard library."""
import csv, json, sys, collections
ok = True
def check(name, cond, detail=""):
    global ok
    print(("PASS  " if cond else "FAIL  ") + name + (("  " + detail) if detail else ""))
    ok &= bool(cond)
seats = list(csv.DictReader(open("data/assam_seats_2023.csv")))
p5 = {int(r["ac_no"]): r for r in csv.DictReader(open("data/commission_paper5_seats_2001.csv"))}
units = list(csv.DictReader(open("data/commission_paper6_units_2001.csv")))
dist = list(csv.DictReader(open("data/assam_districts_2023.csv")))
lok = list(csv.DictReader(open("data/assam_lok_sabha_2023.csv")))
pop = sum(int(s["pop_2001"]) for s in seats); sc = sum(int(s["sc_2001"]) for s in seats); st = sum(int(s["st_2001"]) for s in seats)
check("126 assembly seats", len(seats) == 126)
check("state population 26,655,528 (Paper-1)", pop == 26655528, str(pop))
check("SC total 1,825,949 (Paper-1)", sc == 1825949, str(sc))
check("ST total 3,308,570 (Paper-1)", st == 3308570, str(st))
check("9 SC seats and 19 ST seats", sum(s["reserved"] == "SC" for s in seats) == 9 and sum(s["reserved"] == "ST" for s in seats) == 19)
check("seat table equals Paper-5 for every seat", all(int(s["pop_2001"]) == int(p5[int(s["seat_no"])]["pop_2001"]) for s in seats))
sums = collections.defaultdict(lambda: [0, 0, 0])
for u in units:
    if u["pop_2001"]:
        a = sums[int(u["ac_no"])]; a[0] += int(u["pop_2001"]); a[1] += int(u["sc_2001"] or 0); a[2] += int(u["st_2001"] or 0)
bad = [n for n in range(1, 127) if sums[n][0] != int(p5[n]["pop_2001"])]
check("Paper-6 unit figures add up to the seat total in all 126 seats", not bad, str(bad))
check("district seats after = 126", sum(int(d["seats_after"]) for d in dist) == 126)
check("district seats before = 126", sum(int(d["seats_before"]) for d in dist) == 126)
check("14 Lok Sabha seats; assembly seats add to 126", len(lok) == 14 and sum(int(l["assembly_seats"]) for l in lok) == 126)
check("Lok Sabha populations add to the state total", sum(int(l["pop_2001"]) for l in lok) == 26655528)
within = sum(abs(float(s["gap_from_district_avg"])) <= 0.10 for s in seats)
check("98 seats within 10% of district average, 28 beyond", within == 98, f"{within} within, {126-within} beyond")
import os
for fn,keys in (("EST_mix_change_2001_to_2011_seats_2023.csv",(("hindu","muslim","christian","other_religion"),("assamese","bengali","bodo","hindi","nepali","mishing","karbi","other_language"))),):
    rows=list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data",fn))))
    okall=all(abs(sum(float(r["EST_%s_pct_%s"%(k,y)]) for k in grp)-100)<0.6 for r in rows for grp in keys for y in ("2001","2011mix"))
    check("2001 and 2011 mix shares add to 100 in all 126 seats",len(rows)==126 and okall)
print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED"); sys.exit(0 if ok else 1)
