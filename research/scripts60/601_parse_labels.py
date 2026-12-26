#!/usr/bin/env python3
"""Round 60: parse the blind label files (results60/labels_pass{1,2}.txt), decode with blind_key.json,
compute pass1 vs pass2 kappa (PREREG60 section 2) and agreement with the round-56 (non-blind) tags.
Writes results60/labels.json and results60/kappa.json."""
import json, re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results60"
VOC = ["staff", "bar_s", "bar_c", "bar_h", "bar_d", "four", "streamer", "orb_p", "orb_s", "orb_x", "orb_d", "orb_o", "cross_top",
       "free_cross", "shield", "initial", "loop", "base2", "foot_hook", "star", "heart", "tri", "crescent", "none"]

# code misread by the labeller (Q read as O); the only unmatched code, and the only missing one, on sheet p1_16
FIX = {"OGMB": "QGMB"}

def parse(path, key):
    out = {}; notes = {}
    for line in open(path):
        line = line.strip()
        if not line: continue
        body, _, note = line.partition("#")
        code, _, toks = body.partition(":")
        code = code.strip(); toks = toks.split()
        code = FIX.get(code, code)
        bad = [t for t in toks if t not in VOC]
        assert not bad, (code, bad)
        assert code in key and key[code] not in out, code
        s = sorted(set(toks) - {"none"})
        out[key[code]] = s; notes[key[code]] = note.strip()
    assert len(out) == len(key), (len(out), len(key))
    return out, notes

def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)

def main():
    key = json.load(open(OUT / "blind_key.json"))
    L1, N1 = parse(OUT / "labels_pass1.txt", key["pass1"])
    L2, N2 = parse(OUT / "labels_pass2.txt", key["pass2"])
    ids2 = sorted(L2)
    rows = {}
    for p in VOC[:-1]:
        a = [p in L1[i] for i in ids2]; b = [p in L2[i] for i in ids2]
        if sum(a) >= 3 or sum(b) >= 3:
            rows[p] = dict(pos1=sum(a), pos2=sum(b), kappa=kappa(a, b))
    a = [len(L1[i]) == 0 for i in ids2]; b = [len(L2[i]) == 0 for i in ids2]
    rows["(none)"] = dict(pos1=sum(a), pos2=sum(b), kappa=kappa(a, b))
    ks = [r["kappa"] for k, r in rows.items() if k != "(none)" and r["kappa"] is not None]
    exact = sum(L1[i] == L2[i] for i in ids2) / len(ids2)
    # round-56 tags (labellers knew the hypothesis)
    e = {x["id"]: x for x in json.load(open(BASE / "data56/objects/index.json"))["entries"]}
    r56 = {i: sorted(set(e[i]["mark_parts"]) - {"none"}) for i in L1}
    c56 = Counter(t for s in r56.values() for t in s); c60 = Counter(t for s in L1.values() for t in s)
    cmp = {}
    for p in sorted(set(c56) | set(c60)):
        a = [p in r56[i] for i in L1]; b = [p in L1[i] for i in L1]
        cmp[p] = dict(round56=sum(a), blind=sum(b), both=sum(x and y for x, y in zip(a, b)), kappa=kappa(a, b) if (sum(a) + sum(b)) else None)
    res = dict(n_pass1=len(L1), n_pass2=len(L2), per_part=rows, mean_kappa=sum(ks) / len(ks) if ks else None, n_parts_in_mean=len(ks),
               exact_set_agreement=exact, unreliable=[k for k, r in rows.items() if r["kappa"] is not None and r["kappa"] < 0.4],
               any_part_share_blind=sum(1 for s in L1.values() if s) / len(L1), any_part_share_round56=sum(1 for s in r56.values() if s) / len(L1),
               exact_set_agreement_with_round56=sum(L1[i] == r56[i] for i in L1) / len(L1), vs_round56=cmp)
    json.dump(dict(pass1=L1, pass2=L2, notes1=N1, notes2=N2, round56=r56), open(OUT / "labels.json", "w"), indent=1)
    json.dump(res, open(OUT / "kappa.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "vs_round56"}, indent=1)); print(json.dumps(cmp))

if __name__ == "__main__":
    main()
