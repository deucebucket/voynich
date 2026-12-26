#!/usr/bin/env python3
"""Round 102 instrument I2 on its own: what does a distinction carry (lexical frame, position, line,
paragraph, hand, section)?  PC on Latin / cipher texts, then Voynich merges, v101 gallows distinctions and the
part-A shape splits.

python3 scripts102/1025_distinctions.py [pc] [voynich]   -> results102/distinctions.json
"""
import collections
import json
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402

OUT = K.RES / "distinctions.json"
FEATS = ["pf", "pi_word", "li", "lf", "pos", "se", "hd", "cu", "wlen", "next", "prev"]
FEATS_CTL = ["pf", "pi_word", "li", "lf", "pos", "wlen", "next", "prev"]
NREF = 30


def save(key, val):
    o = json.loads(OUT.read_text()) if OUT.exists() else {}
    o[key] = val
    K.dump(OUT, o)


def pair_inst(recs, a, b, label_fn=None):
    name = f"{a}|{b}"
    return K.instances(recs, lambda s: name if s in (a, b) else None, label_fn or (lambda s: s))


def ig(inst, feats):
    d = K.I2Data(inst, feats)
    return d.ig_frame()


def references(recs, freq_of, feats, seed=K.SEED):
    """Distinct-letter IG reference (frequency-matched random pairs of real units) and allograph references
    (random 50/50 split; final-vs-other split) of the same text."""
    c = K.unit_counts(recs)
    pool = [u for u in c if u != K.RARE and c[u] >= K.RARE_MIN]
    rng = random.Random(seed)
    fa, fb = freq_of
    dist = []
    tries = 0
    while len(dist) < NREF and tries < 5000:
        tries += 1
        a = rng.choice([u for u in pool if fa / 2 <= c[u] <= fa * 2] or pool)
        f_ = 2 if tries < 2500 else 8          # widen the match if no partner exists (cipher texts)
        bc = [u for u in pool if u != a and fb / f_ <= c[u] <= fb * f_]
        if not bc:
            continue
        b = rng.choice(bc)
        dist.append(ig(pair_inst(recs, a, b), feats))
    free, posn = [], []
    target = [u for u in pool if fa / 2 <= c[u] <= fa * 2] or pool
    for s in range(NREF):
        u = rng.choice(target)
        r2 = random.Random(1000 + s)
        lab = {}
        inst = K.instances(recs, lambda x, u=u: u if x == u else None, lambda x: "x")
        for x in inst:
            x["label"] = "1" if r2.random() < 0.5 else "2"
        free.append(ig(inst, feats))
        inst = K.instances(recs, lambda x, u=u: u if x == u else None, lambda x: "x")
        for x in inst:
            x["label"] = "F" if x["f"]["pos"] in ("F", "S") else "O"
        posn.append(ig(inst, feats))
    return dict(distinct=dist, free=free, positional=posn,
                distinct_p05=float(np.percentile(dist, 5)), free_p95=float(np.percentile(free, 95)))


def classify(rep, refs):
    igv = rep["ig_frame"]["real"]
    sig = [f for f, v in rep["features"].items() if v["holm"] < 0.05 and f not in ("next", "prev")]
    if igv > refs["distinct_p05"]:
        return "letter-like", sig
    if igv < refs["free_p95"]:
        return ("conditioned variant (" + ", ".join(sig) + ")" if sig else "allograph-like"), sig
    return "undecided", sig


def analyse(inst, recs, freq_of, feats, n_null=100):
    rep = K.i2_report(inst, n_null=n_null, features=feats)
    refs = references(recs, freq_of, feats)
    cl, sig = classify(rep, refs)
    rep["refs"] = {k: (v if not isinstance(v, list) else dict(mean=float(np.mean(v)), sd=float(np.std(v)),
                                                                 n=len(v))) for k, v in refs.items()}
    rep["class"] = cl
    return rep


def stage_pc():
    res = {}
    for name in ("latin_bede", "latin_caesar", "encrypted_bede", "italian_prose"):
        recs = K.control(name)
        K.rare_map(recs)
        c = K.unit_counts(recs)
        # letters used in the PC (named in the plain text; for the cipher these are cipher symbols of that name)
        rng = random.Random(9)
        out = {}
        # (i) merged distinct letters u|n and c|t given back with 20% label noise
        for a, b in (("u", "n"), ("c", "t")):
            if a not in c or b not in c:
                continue
            inst = pair_inst(recs, a, b)
            for x in inst:
                if rng.random() < 0.2:
                    x["label"] = b if x["label"] == a else a
            out[f"merged {a}|{b} (20% noise)"] = analyse(inst, recs, (c[a], c[b]), FEATS_CTL)
        # (ii) free allograph of a
        inst = K.instances(recs, lambda s: "a" if s == "a" else None, lambda s: "x")
        for x in inst:
            x["label"] = "a1" if rng.random() < 0.5 else "a2"
        out["free allograph a1|a2"] = analyse(inst, recs, (c["a"], c["a"]), FEATS_CTL)
        # (iii) capital modifier on paragraph-initial words
        caps = []
        for r in recs:
            if r["pi"] and r["u"]:
                caps.append(r["u"][0])
        capset = {u for u, v in collections.Counter(caps).items() if v >= 5}
        inst = K.instances(recs, lambda s: s if s in capset else None, lambda s: "plain")
        for x in inst:
            if x["f"]["pi_word"] and x["frame"][0] == "_":
                x["label"] = "capital"
        out["capital modifier"] = analyse(inst, recs, (c["e"], c["e"]), FEATS_CTL)
        res[name] = {k: dict(cls=v["class"], ig=v["ig_frame"]["real"], refs=v["refs"],
                             top_features={f: round(z["z"], 1) for f, z in v["features"].items()},
                             features=v["features"]) for k, v in out.items()}
        print(name, {k: (v["class"], round(v["ig_frame"]["real"], 4)) for k, v in out.items()}, flush=True)
    ok = all(
        all(v["cls"] == "letter-like" for k, v in t.items() if k.startswith("merged")) and
        t["free allograph a1|a2"]["cls"] == "allograph-like" and
        t["capital modifier"]["cls"].startswith("conditioned") and "pf" in t["capital modifier"]["cls"]
        for t in res.values())
    res["gate_I2_pass"] = bool(ok)
    save("pc", res)
    print("gate I2", ok, flush=True)


def v101_instances(recs_by_line):
    d = json.loads((K.BASE / "results28/v101_pairs.json").read_text())["rows"]
    seen = collections.Counter()
    out = []
    for r in d:
        ws = recs_by_line.get(r["line"])
        if not ws:
            continue
        rec = next((w for w in ws if w["w"] == r["word"]), None)
        if rec is None:
            continue
        letter = r["letter"]
        u = rec["u"]
        occ = [i for i, s in enumerate(u) if s == letter]
        k = seen[(r["line"], r["word"], letter)]
        seen[(r["line"], r["word"], letter)] += 1
        if k >= len(occ):
            continue
        i = occ[k]
        n = len(u)
        out.append(dict(label=r["code"], base=letter, frame=tuple(u[:i]) + ("_",) + tuple(u[i + 1:]), pg=rec["pg"],
                        f=dict(pf=rec["pf"], pi_word=rec["pi"], li=rec["li"], lf=rec["lf"], pos=K._pos(i, n),
                               se=rec["se"], hd=rec["hd"], cu=rec["cu"], wlen=K._wlen(n),
                               next=u[i + 1] if i < n - 1 else "$", prev=u[i - 1] if i else "^")))
    return out


def stage_voynich():
    recs = K.voynich("C1")
    K.rare_map(recs)
    c = K.unit_counts(recs)
    res = {"merges": {}, "v101": {}, "shape_splits": {}}
    for a, b in (("a", "o"), ("r", "s"), ("ch", "sh"), ("e", "c"), ("k", "t"), ("p", "f"), ("t", "p"), ("k", "f"),
                 ("t", "f"), ("k", "p"), ("cth", "ckh"), ("cph", "cfh")):
        rep = analyse(pair_inst(recs, a, b), recs, (c[a], c[b]), FEATS)
        res["merges"][f"{a}|{b}"] = rep
        print("merge", a, b, rep["class"], round(rep["ig_frame"]["real"], 4), flush=True)
    by_line = collections.defaultdict(list)
    for r in recs:
        by_line[r["ln"]].append(r)
    vi = v101_instances(by_line)
    for letter in sorted({x["base"] for x in vi}):
        inst = [x for x in vi if x["base"] == letter]
        cc = collections.Counter(x["label"] for x in inst)
        keep = {k for k, v in cc.items() if v >= 0.05 * len(inst)}
        if len(keep) < 2:
            continue
        for x in inst:
            if x["label"] not in keep:
                x["label"] = "other"
        rep = analyse(inst, recs, (c[letter], c[letter]), FEATS)
        rep["codes"] = dict(cc)
        res["v101"][letter] = rep
        print("v101", letter, dict(cc), rep["class"], round(rep["ig_frame"]["real"], 4), flush=True)
    # part-A shape splits (only letters whose split passed the part-A rule, plus all for reference)
    pa = json.loads((K.RES / "partA_summary.json").read_text())
    meta = json.loads((K.RES / "work" / "partA_meta.json").read_text())
    for letter, sp in pa["splits"].items():
        p = K.RES / "work" / f"partA_split_{letter}.npy"
        if not p.exists():
            continue
        idx, half = np.load(p)
        inst = []
        for i, h in zip(idx, half):
            m = meta[int(i)]
            ctx = m.get("ctx")
            if not ctx:
                continue
            u, j = ctx["u"], ctx["slot"]
            n = len(u)
            inst.append(dict(label=f"half{int(h) + 1}", base=letter, frame=tuple(u[:j]) + ("_",) + tuple(u[j + 1:]),
                             pg=m["page"], f=dict(pf=ctx["pf"], pi_word=ctx["pi"], li=ctx["li"], lf=ctx["lf"],
                                                  pos=K._pos(j, n), se=ctx["se"], hd=ctx["hd"], cu=ctx["cu"],
                                                  wlen=K._wlen(n), next=u[j + 1] if j < n - 1 else "$",
                                                  prev=u[j - 1] if j else "^")))
        if len(inst) < 40 or len({x["label"] for x in inst}) < 2:
            continue
        rep = K.i2_report(inst, n_null=100, features=FEATS)
        refs = references(recs, (c.get(letter, 100), c.get(letter, 100)), FEATS)
        # crops are a small sample: the IG references are recomputed on matched-size random subsamples
        rng = random.Random(3)
        sub_d, sub_f = [], []
        for s in range(NREF):
            pool = [u_ for u_ in c if u_ != K.RARE and c[u_] >= 200]
            a, b = rng.sample(pool, 2)
            full = pair_inst(recs, a, b)
            sub_d.append(ig(rng.sample(full, min(len(inst), len(full))), FEATS))
            full = K.instances(recs, lambda x, u_=letter: u_ if x == u_ else None, lambda x: "x")
            ss = rng.sample(full, min(len(inst), len(full)))
            for x in ss:
                x["label"] = "1" if rng.random() < 0.5 else "2"
            sub_f.append(ig(ss, FEATS))
        refs_small = dict(distinct_p05=float(np.percentile(sub_d, 5)), free_p95=float(np.percentile(sub_f, 95)))
        cl, sig = classify(rep, refs_small)
        rep["class"] = cl
        rep["refs_matched_size"] = refs_small
        rep["split_called_in_A"] = sp["split"]
        res["shape_splits"][letter] = rep
        print("shape split", letter, sp["split"], len(inst), cl, flush=True)
    save("voynich", res)


if __name__ == "__main__":
    st = sys.argv[1:] or ["pc", "voynich"]
    if "pc" in st:
        stage_pc()
    if "voynich" in st:
        stage_voynich()
