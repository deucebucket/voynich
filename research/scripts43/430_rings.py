#!/usr/bin/env python3
"""Round 43 part A (prereg scripts43/PREREG43_RINGS_MONTHS.md): ring-text matching between wheels."""
import json, re, random, pathlib, collections, itertools, sys, math
import numpy as np
BASE = pathlib.Path(__file__).resolve().parent.parent
RES = BASE / "results43"; RES.mkdir(exist_ok=True)
SEED = 43
NSH = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
GL = re.compile(r"cth|ckh|cph|cfh|ch|sh|qo|@\d+;|.")
def units(w): return GL.findall(w)

rows = [json.loads(l) for l in open(BASE / "data/eva_words.jsonl")]
ringd = collections.OrderedDict(); radd = collections.OrderedDict(); labz = collections.OrderedDict()
for d in rows:
    k = (d["page_id"], d["line_id"])
    if d["line_type"] == "circle": ringd.setdefault(k, []).append(d["word"])
    elif d["line_type"] == "radius": radd.setdefault(k, []).append(d["word"])
    elif d["locus_type"].endswith("Lz"): labz.setdefault(d["page_id"], []).append(d["word"])
LETTER = {("f57v", "f57v:3"), ("f57v", "f57v:5")}
ZOD = {"f70v1","f70v2","f71r","f71v","f72r1","f72r2","f72r3","f72v1","f72v2","f72v3","f73r","f73v"}

def mk(include_letter):
    return [(k[0], k[1], w) for k, w in ringd.items() if len(w) >= 5 and (include_letter or k not in LETTER)]
def mk_radius():
    per = collections.OrderedDict()
    for (p, l), w in radd.items(): per.setdefault(p, []).extend(w)
    return [(p, p + ":spokes", w) for p, w in per.items() if len(w) >= 5]

def top30(rings):
    c = collections.Counter(w for _, _, ws in rings for w in ws)
    return set(w for w, _ in c.most_common(30))

def variant_keys(u):
    ks = [("s", i, u[:i] + ("*",) + u[i+1:]) for i in range(len(u))]
    ds = [u[:i] + u[i+1:] for i in range(len(u))]
    return ks, ds

def stats(rings, wheels, lens, tokens, rare, full=True):
    """rings: list of word lists (already dealt); wheels: wheel id per ring."""
    wt = collections.defaultdict(set)      # type -> wheels
    for w, ws in zip(wheels, rings):
        for t in ws: wt[t].add(w)
    out = {}
    # S1
    s1 = 0
    for t, W in wt.items():
        if t in rare and len(W) > 1: s1 += len(W) * (len(W) - 1) // 2
    out["S1"] = s1
    # S2
    types = [t for t in wt if t in rare and len(units(t)) >= 4]
    U = {t: tuple(units(t)) for t in types}
    wordkey = {U[t]: t for t in types}
    subk = collections.defaultdict(list); pairs = set()
    for t in types:
        ks, ds = variant_keys(U[t])
        for k in ks: subk[k].append(t)
        for dk in ds:
            if dk in wordkey: pairs.add((t, wordkey[dk]))
    for v in subk.values():
        for a, b in itertools.combinations(v, 2): pairs.add((a, b))
    s2 = 0
    for a, b in pairs:
        if a == b: continue
        Wa, Wb = wt[a], wt[b]
        if len(Wa | Wb) > 1 and not (len(Wa) == 1 and Wa == Wb): s2 += 1
    out["S2"] = s2
    # S3 bigram/trigram types in >=2 wheels
    for n, name in ((2, "R2"), (3, "R3")):
        g = collections.defaultdict(set)
        for w, ws in zip(wheels, rings):
            for i in range(len(ws) - n + 1): g[tuple(ws[i:i+n])].add(w)
        out[name] = sum(1 for W in g.values() if len(W) > 1)
    if not full: return out
    # runs between rings of different wheels
    idx = collections.defaultdict(list)
    for r, ws in enumerate(rings):
        for i, t in enumerate(ws): idx[t].append((r, i))
    def cyc_run(a, b):
        # longest common contiguous run, a read cyclically, b cyclically
        best = 0; na, nb = len(a), len(b); a2 = a + a; b2 = b + b
        posb = collections.defaultdict(list)
        for j, t in enumerate(b): posb[t].append(j)
        for i, t in enumerate(a):
            for j in posb.get(t, ()):
                if i > 0 and a2[i-1] == b2[(j-1) % nb] and True and False: pass
                L = 0
                while L < min(na, nb) and a2[i+L] == b2[j+L]: L += 1
                if L > best: best = L
        return best
    R = len(rings); Lmax = 0; revmax = 0; rev3 = 0; posmax = 0
    for x in range(R):
        for y in range(x + 1, R):
            if wheels[x] == wheels[y]: continue
            a, b = rings[x], rings[y]
            if not (set(a) & set(b)): 
                f = r = 0
            else:
                f = cyc_run(a, b); r = cyc_run(a, b[::-1])
            Lmax = max(Lmax, f); revmax = max(revmax, r); rev3 += r >= 3
            if abs(len(a) - len(b)) <= 2:
                n = min(len(a), len(b)); aa = a[len(a)-n:]; bb = b[len(b)-n:]
                for bx in (bb, bb[::-1]):
                    for s in range(n):
                        m = sum(1 for i in range(n) if aa[i] == bx[(i + s) % n]); posmax = max(posmax, m)
    out["Lmax"] = Lmax; out["RvMax"] = revmax; out["Rv3"] = rev3; out["PosMax"] = posmax
    return out

def folio(w):
    m = re.match(r"(f\d+)([rv])", w); return (m.group(1), m.group(2)) if m else None
def folio_s1(wheels, rings, rare):
    wt = collections.defaultdict(set)
    for w, ws in zip(wheels, rings):
        for t in ws:
            if t in rare: wt[w].add(t)
    ws_ = sorted(wt); tot = 0; n = 0
    for a, b in itertools.combinations(ws_, 2):
        fa, fb = folio(a), folio(b)
        if fa and fb and fa[0] == fb[0] and fa[1] != fb[1]:
            tot += len(wt[a] & wt[b]); n += 1
    return tot, n

def pair_counts(wheels, rings, rare):
    wt = collections.defaultdict(set)
    for w, ws in zip(wheels, rings):
        for t in ws:
            if t in rare: wt[w].add(t)
    return {(a, b): len(wt[a] & wt[b]) for a, b in itertools.combinations(sorted(set(wheels)), 2)}

def shared_ngrams(wheels, rings, n):
    g = collections.defaultdict(set)
    for w, ws in zip(wheels, rings):
        for i in range(len(ws) - n + 1): g[tuple(ws[i:i+n])].add(w)
    return {" ".join(k): sorted(v) for k, v in g.items() if len(v) > 1}

def deal(pool, lens, rng):
    p = pool[:]; rng.shuffle(p); out = []; i = 0
    for L in lens: out.append(p[i:i+L]); i += L
    return out

def run_set(name, rings_meta, nsh, rng, extra=True):
    wheels = [m[0] for m in rings_meta]; rings = [m[2] for m in rings_meta]; lens = [len(r) for r in rings]
    pool = [t for r in rings for t in r]; rare = top30(rings_meta); rare = set(pool) - rare
    obs = stats(rings, wheels, lens, pool, rare)
    obs["Fol"], nfol = folio_s1(wheels, rings, rare)
    nulls = collections.defaultdict(list); pcn = []
    for _ in range(nsh):
        d = deal(pool, lens, rng); s = stats(d, wheels, lens, pool, rare)
        s["Fol"] = folio_s1(wheels, d, rare)[0]
        pcn.append(pair_counts(wheels, d, rare))
        for k, v in s.items(): nulls[k].append(v)
    keys = list(pcn[0]); M = np.array([[pc[k] for k in keys] for pc in pcn], float)
    mu, sd_ = M.mean(0), M.std(0) + 1e-9; po = pair_counts(wheels, rings, rare)
    zo = np.array([(po[k] - mu[i]) / sd_[i] for i, k in enumerate(keys)])
    obs["S1maxz"] = round(float(zo.max()), 3); nulls["S1maxz"] = list(((M - mu) / sd_).max(1))
    top = sorted(zip(zo, keys, [po[k] for k in keys], mu), key=lambda x: -x[0])[:8]
    pairs_top = [dict(pair=k, shared=v, null_mean=round(float(m), 2), z=round(float(z), 2)) for z, k, v, m in top]
    res = {}
    for k, v in obs.items():
        a = np.array(nulls[k], float); sd = a.std() or 1e-9
        res[k] = dict(obs=v, null_mean=round(a.mean(), 3), null_sd=round(sd, 3), z=round((v - a.mean()) / sd, 2),
                      p=round((1 + (a >= v).sum()) / (1 + len(a)), 4))
    return dict(top_pairs=pairs_top, bigrams=shared_ngrams(wheels, rings, 2), trigrams=shared_ngrams(wheels, rings, 3), set=name, n_rings=len(rings), n_wheels=len(set(wheels)), n_tokens=len(pool), n_folio_pairs=nfol, stats=res), nulls

def openers(rings_meta, ndraw, rng, which):
    sel = lambda ws: ws[0] if which == "open" else ws[-1]
    def isotok(w):
        u = units(w); return len(u) >= 2 and u[0] == "o" and u[1] in ("t", "k")
    out = {}
    for grp, flt in (("zodiac", lambda p: p in ZOD), ("nonzodiac", lambda p: p not in ZOD)):
        rs = [m[2] for m in rings_meta if flt(m[0])]
        if not rs: continue
        ob = sum(isotok(sel(r)) for r in rs)
        pref = collections.Counter(tuple(units(sel(r))[:2]) for r in rs); modal = pref.most_common(1)[0]
        null = []; nulm = []
        for _ in range(ndraw):
            ws = [rng.choice(r) for r in rs]; null.append(sum(isotok(w) for w in ws))
            nulm.append(collections.Counter(tuple(units(w)[:2]) for w in ws).most_common(1)[0][1])
        a = np.array(null, float); b = np.array(nulm, float)
        out[grp] = dict(n=len(rs), otok=ob, null_mean=round(a.mean(), 2), null_sd=round(a.std(), 2),
                        z=round((ob - a.mean()) / (a.std() or 1e-9), 2), p=round((1 + (a >= ob).sum()) / (1 + len(a)), 4),
                        modal_prefix="".join(modal[0]), modal_count=modal[1], modal_null_mean=round(b.mean(), 2),
                        modal_p=round((1 + (b >= modal[1]).sum()) / (1 + len(b)), 4),
                        words=[sel(r) for r in rs])
    return out

if __name__ == "__main__":
    rng = random.Random(SEED)
    out = {"nsh": NSH, "seed": SEED}
    prim = mk(False); sens = mk(True); rad = mk_radius()
    out["rings_list"] = [(p, l, len(w)) for p, l, w in prim]
    for nm, meta in (("rings_primary", prim), ("rings_with_letter_rings", sens), ("radius_spokes", rad)):
        r, _ = run_set(nm, meta, NSH if nm != "rings_with_letter_rings" else max(200, NSH // 4), rng); out[nm] = r
        print(nm, {k: (v["obs"], v["null_mean"], v["z"], v["p"]) for k, v in r["stats"].items()}, flush=True)
    for which in ("open", "close"):
        out["S5_" + which] = openers(prim, 10000, rng, which)
        print(which, {g: (v["n"], v["otok"], v["null_mean"], v["p"], v["modal_prefix"], v["modal_count"], v["modal_p"]) for g, v in out["S5_" + which].items()})
    # star-label openers (context)
    out["zodiac_label_first_words"] = {p: w[0] for p, w in labz.items() if p in ZOD}
    out["zodiac_label_last_words"] = {p: w[-1] for p, w in labz.items() if p in ZOD}
    # S6 letter rings
    runtxt = [(d["page_id"], d["line_id"], d["word"]) for d in rows]
    f57 = {l: w for (p, l), w in ringd.items() if (p, l) in LETTER}
    out["S6_f57v_letter_rings"] = {l: " ".join(w) for l, w in f57.items()}
    seqs = [w for w in f57.values()]
    singles = lambda w: len(units(w)) == 1 and not w.startswith("@") or w.startswith("@")
    hits = []
    cur = []; 
    def flush(cur):
        if len(cur) >= 5: hits.append((cur[0][0], cur[0][1], len(cur), " ".join(x[2] for x in cur)))
    for t in runtxt:
        if len(units(t[2])) == 1 and not t[2].startswith("@") and t[0] != "f57v" and t[1] == (cur[-1][1] if cur else t[1]): cur.append(t)
        else:
            flush(cur); cur = [t] if (len(units(t[2])) == 1 and not t[2].startswith("@") and t[0] != "f57v") else []
    flush(cur)
    out["S6_other_single_letter_runs_ge5"] = hits
    json.dump(out, open(RES / "rings_main.json", "w"), indent=1)
