#!/usr/bin/env python3
"""Review fix/reference, round 78 test B: is the image 'lock' stable across the four published settings?
Reads results78/ring_starts{,_e01,_e04,_mu}.json (read-only) and reports, per setting, the locked rings,
their gap-rule start word, whether it is ot/ok-initial, and E (ring's own ot/ok share); then the rings locked
in every setting and rings whose start word changes between settings.  Proposed rule for a rerun into a NEW
results dir (results78b/): a ring counts as locked only if it locks with the same start word in all four
settings (or in >= 3 of 4), and the lock rate must be shown on a positive-control ring set before use."""
import json, sys
from pathlib import Path
B = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(B / "scripts78"))
import lib78 as L
units = {u["ln"]: u for u in L.load_units()}
files = {"e0.02": "ring_starts.json", "e0.01": "ring_starts_e01.json", "e0.04": "ring_starts_e04.json", "mu": "ring_starts_mu.json"}
lock = {}
for tag, f in files.items():
    d = json.load(open(B / "results78" / f))
    rs = d["rings"] if isinstance(d["rings"], list) else list(d["rings"].values())
    lk = {r["ln"]: r["gap_start_word"] for r in rs if r.get("locked")}
    lock[tag] = lk
    O = sum(w.startswith(("ot", "ok")) for w in lk.values())
    E = 0.0
    for ln in lk:
        ws = units[ln]["w"]; E += sum(w.startswith(("ot", "ok")) for w in ws) / len(ws)
    print(f"{tag}: locked {len(lk)}  O {O}  E {E:.1f}  {lk}")
allk = set.intersection(*[set(v) for v in lock.values()])
print("locked in all four settings:", sorted(allk))
anyk = set.union(*[set(v) for v in lock.values()])
chg = {ln: {t: lock[t][ln] for t in lock if ln in lock[t]} for ln in anyk}
print("rings locked anywhere:", len(anyk))
print("start word differs between settings:", {ln: v for ln, v in chg.items() if len(set(v.values())) > 1})
