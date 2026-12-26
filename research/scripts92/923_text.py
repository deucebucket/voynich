#!/usr/bin/env python3
"""Round 92 step 3 (PREREG92 section 6): text behaviour of twin pairs.  Corpus 10b voynich_running, compounds split into
drawn glyphs; position profile JS, left/right context JS, swap rate, line position; percentile among all core pairs with
>= 50 occurrences.  Reference: Latin b/d/p/q, n/u in Bede.  Writes results92/text.json.  Descriptive, no p-values."""
import json, sys
from collections import Counter
from itertools import combinations
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib92 as L
sys.path.insert(0, str(L.BASE / "scripts10"))
import lib10

SPLIT = {"qo": ["q", "o"], "pch": ["p", "ch"], "tch": ["t", "ch"], "fch": ["f", "ch"], "dch": ["d", "ch"], "sch": ["s", "ch"]}
MIN_N = 50


def words_of(toks, split=True):
    out = []
    for t in toks:
        u = []
        for x in t["u"]: u.extend(SPLIT.get(x, [x]) if split else [x])
        out.append((u, t.get("li", False), t.get("lf", False)))
    return out


def js(p, q):
    p = p / p.sum(); q = q / q.sum(); m = 0.5 * (p + q)
    def kl(a, b):
        k = a > 0; return float((a[k] * np.log2(a[k] / b[k])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def profiles(words):
    pos, left, right, line, cnt = {}, {}, {}, {}, Counter()
    for u, li, lf in words:
        n = len(u)
        for i, g in enumerate(u):
            cnt[g] += 1
            k = 3 if n == 1 else 0 if i == 0 else 2 if i == n - 1 else 1
            pos.setdefault(g, np.zeros(4))[k] += 1
            left.setdefault(g, Counter())[u[i - 1] if i else "#"] += 1
            right.setdefault(g, Counter())[u[i + 1] if i < n - 1 else "#"] += 1
            line.setdefault(g, np.zeros(3))[:] += [1, li, lf]
    return pos, left, right, line, cnt


def ctx_js(ca, cb):
    keys = sorted(set(ca) | set(cb))
    return js(np.array([ca[k] for k in keys], float) + 1e-12, np.array([cb[k] for k in keys], float) + 1e-12)


def swap_rate(words, a, b):
    vocab = {tuple(u) for u, _, _ in words}
    def one(x, y):
        has = [w for w in vocab if x in w]
        if not has: return np.nan
        ok = 0
        for w in has:
            if any(tuple(w[:i]) + (y,) + tuple(w[i + 1:]) in vocab for i, g in enumerate(w) if g == x): ok += 1
        return ok / len(has)
    return float(np.nanmean([one(a, b), one(b, a)]))


def pair_stats(words, glyphs):
    pos, left, right, line, cnt = profiles(words)
    elig = [g for g in glyphs if cnt[g] >= MIN_N]
    rows = {}
    for a, b in combinations(elig, 2):
        rows[(a, b)] = dict(pos_js=js(pos[a] + 1e-12, pos[b] + 1e-12), left_js=ctx_js(left[a], left[b]), right_js=ctx_js(right[a], right[b]),
                            swap=swap_rate(words, a, b))
    prof = {g: dict(n=int(cnt[g]), initial=float(pos[g][0] / cnt[g]), medial=float(pos[g][1] / cnt[g]), final=float(pos[g][2] / cnt[g]),
                    single=float(pos[g][3] / cnt[g]), line_initial_word=float(line[g][1] / cnt[g]), line_final_word=float(line[g][2] / cnt[g])) for g in elig}
    return rows, prof, elig


def pct(rows, key, val):
    v = np.array([r[key] for r in rows.values()]); return float((v < val).mean() + 0.5 * (v == val).mean())


def readout(rows, prof, a, b):
    k = (a, b) if (a, b) in rows else (b, a)
    if k not in rows: return None
    r = rows[k]
    out = dict(a=a, b=b, **{kk: round(v, 4) for kk, v in r.items()}, pos_js_pct=pct(rows, "pos_js", r["pos_js"]), left_js_pct=pct(rows, "left_js", r["left_js"]),
               right_js_pct=pct(rows, "right_js", r["right_js"]), swap_pct=pct(rows, "swap", r["swap"]), profile_a=prof[a], profile_b=prof[b])
    out["reading"] = ("behave alike" if out["pos_js_pct"] < 0.2 and out["swap_pct"] > 0.8 else
                      "complementary positions" if out["pos_js_pct"] > 0.8 else "no distinct pattern")
    return out


def main():
    tw = json.loads((L.OUT / "twins.json").read_text())
    cr = json.loads((L.OUT / "crops.json").read_text())
    nm = lambda x: x.replace("lig_", "")
    crop_tw = {frozenset((r["a"], r["b"])) for r in cr["clean"]["twins"]}
    crop_tw_f = {frozenset((r["a"], r["b"])) for r in cr["fast_hand"]["twins"]}
    master = [(nm(r["a"]), nm(r["b"]), r["transform"]) for r in tw["voynich"]["clean"]["core"]["twins"]]
    master_f = {frozenset((nm(r["a"]), nm(r["b"]))) for r in tw["voynich"]["fast_hand"]["core"]["twins"]}
    crop_pairs = {frozenset((r["a"], r["b"])) for r in cr["clean"]["all_pairs"]}
    voy = lib10.load_corpus("voynich_running", version="10b"); words = words_of(voy)
    core = [nm(c) for c in ["a", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "v", "x", "y",
                              "lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"]]
    rows, prof, elig = pair_stats(words, core)
    out = dict(meta=dict(note="PREREG92 sec. 6; corpus 10b voynich_running, compounds split (qo, pch, tch, fch, dch, sch); eligible glyphs >= %d occurrences" % MIN_N,
                         eligible=elig, n_pairs=len(rows)), twins=[], also_crop_level_only=[])
    for a, b, t in master:
        fs = frozenset((a, b))
        status = ("confirmed" if fs in crop_tw else "not confirmed at crop level" if fs in crop_pairs else "candidate, not crop-checked")
        rd = readout(rows, prof, a, b)
        out["twins"].append(dict(a=a, b=b, transform=t, status=status, robust_fast_hand=bool(fs in master_f and fs in crop_tw_f), text=rd))
    for r in cr["clean"]["twins"]:
        if not any(frozenset((x[0], x[1])) == frozenset((r["a"], r["b"])) for x in master):
            out["also_crop_level_only"].append(dict(a=r["a"], b=r["b"], transform=r["transform"], text=readout(rows, prof, r["a"], r["b"])))
    # Latin reference (Bede letters)
    lat = words_of(lib10.load_corpus("latin_bede", version="10b"), split=False)
    letters = sorted({g for u, _, _ in lat for g in u})
    lrows, lprof, lel = pair_stats(lat, letters)
    out["latin_bede_reference"] = {"%s-%s" % p: readout(lrows, lprof, *p) for p in [("b", "d"), ("b", "p"), ("b", "q"), ("d", "p"), ("d", "q"), ("p", "q"), ("n", "u")]}
    out["latin_bede_reference_meta"] = dict(eligible=lel, n_pairs=len(lrows))
    (L.OUT / "text.json").write_text(json.dumps(out, indent=1, default=float))
    for t in out["twins"]:
        print(t["a"], t["b"], t["transform"], t["status"], t["text"] and (t["text"]["reading"], t["text"]["pos_js_pct"], t["text"]["swap_pct"]))
    for k, v in out["latin_bede_reference"].items(): print("latin", k, v and (v["reading"], v["pos_js_pct"], v["swap_pct"]))


if __name__ == "__main__":
    main()
