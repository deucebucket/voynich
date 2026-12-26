"""Merge data156/exemplars/_parts/*.csv into manifest.csv, build contact sheets and README counts (data only)."""
import csv, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exemplar_lib as L
OUT = L.OUT
rows = []
for f in sorted((OUT / '_parts').glob('*.csv')):
    rows += list(csv.DictReader(open(f)))
seen = set(); out = []
for r in rows:
    k = (r['lineage'], r['exemplar_id'])
    if k in seen: continue
    seen.add(k); out.append(r)
out.sort(key=lambda r: (r['lineage'], r['shelfmark'], r['exemplar_id']))
with open(OUT / 'manifest.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, L.FIELDS); w.writeheader(); w.writerows(out)
names = {'a_numeral4': '(a) Hindu-Arabic numeral 4', 'b_jupiter': '(b) Jupiter sign', 'c_merchant_sign4': '(c) merchants\' sign of four', 'd_rum_rotunda': '(d) rum rotunda'}
for lin in names:
    if (OUT / lin).exists(): L.contact_sheet(lin)
summ = {}
for lin in names:
    rs = [r for r in out if r['lineage'] == lin]
    ver = [r for r in rs if r['verified'] == 'yes' and r['date_start'] and r['date_end'] and 1350 <= int(float(r['date_start'])) and int(float(r['date_end'])) <= 1450]
    per = collections.Counter(r['shelfmark'] for r in ver)
    summ[lin] = (len(rs), len(ver), per)
    print(lin, 'rows', len(rs), 'verified&in-window', len(ver), 'manuscripts', len(per), 'GATE', len(ver) >= 20 and len(per) >= 5)
    for s, n in per.most_common(): print('   ', n, s)
