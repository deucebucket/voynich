#!/usr/bin/env python3
"""Round 43 part B: zodiac month-name offsets. Meeus ch.25 low-precision solar longitude."""
import math, json, pathlib, collections
BASE = pathlib.Path(__file__).resolve().parent.parent
SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
WRIT = {"Pisces":("mars",3),"Aries":("aberil",4),"Taurus":("may",5),"Gemini":("jong",6),"Cancer":("iollet",7),
        "Leo":("augst",8),"Virgo":("septe(m)b(r)",9),"Libra":("octe(m)bre",10),"Scorpio":("nove(m)bre",11),"Sagittarius":("decebre",12)}
def jd_from_cal(y, m, d, julian):
    if m <= 2: y -= 1; m += 12
    B = 0 if julian else 2 - y // 100 + y // 400
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + B - 1524.5
def cal_from_jd(jd, julian):
    jd += 0.5; Z = int(jd); F = jd - Z
    if julian: A = Z
    else:
        al = int((Z - 1867216.25) / 36524.25); A = Z + 1 + al - al // 4
    B = A + 1524; C = int((B - 122.1) / 365.25); D = int(365.25 * C); E = int((B - D) / 30.6001)
    day = B - D - int(30.6001 * E) + F; month = E - 1 if E < 14 else E - 13
    year = C - 4716 if month > 2 else C - 4715
    return year, month, day
def sunlon(jd):
    T = (jd - 2451545.0) / 36525
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    M = math.radians(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M) + (0.019993 - 0.000101 * T) * math.sin(2 * M) + 0.000289 * math.sin(3 * M)
    om = math.radians(125.04 - 1934.136 * T)
    return (L0 + C - 0.00569 - 0.00478 * math.sin(om)) % 360   # apparent
def ingress(year, k):
    """JD when apparent sun longitude crosses 30k degrees (k=0 Aries) in the tropical year near `year`."""
    jd = jd_from_cal(year, 3, 1, True) + 30.44 * k
    for _ in range(60):
        d = (30 * k - sunlon(jd) + 180) % 360 - 180; jd += d / 0.9856
        if abs(d) < 1e-6: break
    return jd
out = {"method": "Meeus ch.25 apparent solar longitude, Newton iteration; accuracy ~0.01 deg (~15 min)", "years": {}}
def day_table(year, julian):
    ing = [ingress(year, k) for k in range(12)]; res = {}
    for k in range(12):
        start = ing[k]; end = ing[k + 1] if k < 11 else ingress(year + 1, 0)
        days = collections.Counter(); jd = math.floor(start + .5) - .5
        t = start
        while t < end:
            y, m, d = cal_from_jd(math.floor(t + .5) - .5 + 0.0, julian)
            nxt = min(end, math.floor(t + .5) + .5)
            days[m] += nxt - t; t = nxt
        sy, sm, sd = cal_from_jd(start, julian); ey, em, ed = cal_from_jd(end - 1e-9, julian)
        res[SIGNS[k]] = dict(start=f"{sy}-{sm:02d}-{sd:05.2f}", start_m=sm, end_m=em, major_m=max(days, key=days.get), days_in=dict(days))
    return res
for y in (1404, 1420, 1438):
    out["years"][y] = {"julian": day_table(y, True), "gregorian": day_table(y, False)}
# convention table for 1420 (middle of the vellum range); also check stability across years
def conv(y, cal, rule):
    t = out["years"][y][cal]; return {s: t[s][rule] for s in SIGNS}
rows = []
for cal in ("julian", "gregorian"):
    for rule in ("start_m", "end_m", "major_m"):
        offs = {}
        for y in out["years"]:
            offs[y] = {s: (WRIT[s][1] - out["years"][y][cal][s][rule]) % 12 for s in WRIT}
        allv = sorted(set(v for y in offs.values() for v in y.values()))
        rows.append(dict(calendar=cal, rule=rule, offsets_1420=offs[1420], constant_offset=allv[0] if len(allv) == 1 else None,
                         stable_across_1404_1438=offs[1404] == offs[1420] == offs[1438], n_zero=sum(1 for v in offs[1420].values() if v == 0)))
# nominal 30-degree schema: Aries=March (calendar page), i.e. month = sign start with Aries->Mar; and "sign ends" -> Aries->Apr
nom = {}
for name, shift in (("nominal_sign_in_month_of_entry (Aries=Mar)", 3), ("nominal_sign_ends_in (Aries=Apr)", 4)):
    nom[name] = {s: (WRIT[s][1] - ((SIGNS.index(s) + shift - 1) % 12 + 1)) % 12 for s in WRIT}
out["convention_rows"] = rows; out["nominal"] = nom
out["tables_1420"] = {cal: {s: {k: v for k, v in out["years"][1420][cal][s].items()} for s in SIGNS} for cal in ("julian", "gregorian")}
out["written"] = {s: WRIT[s] for s in WRIT}
json.dump(out, open(BASE / "results43/months.json", "w"), indent=1)
for cal in ("julian", "gregorian"):
    print(cal)
    for s in SIGNS:
        t = out["years"][1420][cal][s]; print(f"  {s:12s} {t['start']} start {MON[t['start_m']-1]} end {MON[t['end_m']-1]} major {MON[t['major_m']-1]} {({MON[k-1]:round(v,1) for k,v in t['days_in'].items()})}")
for r in rows: print(r["calendar"], r["rule"], "const", r["constant_offset"], "zeros", r["n_zero"], "stable", r["stable_across_1404_1438"], list(r["offsets_1420"].values()))
print(nom)
