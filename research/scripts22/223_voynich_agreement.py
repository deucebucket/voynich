#!/usr/bin/env python3
"""Agreement of the automatic (image-cluster) transcription with corpus 10b on the mapped lines.

Reads results22/transcription_auto.json and results22/reference.json; writes results22/agreement.json.

1. many-to-many alignment, class -> unit table, held-out decoding error (2 folds by page), and the
   permuted-reference null (30 seeds): tools/glyphs/align.py.
2. confusion matrices for the unit groups named in the task (a/o/y, minims, ch/sh, gallows).
3. splits: a transcription unit carried by two or more image classes.  For each, is the choice of
   class tied to the scribe (hand), the Currier language, or the position in the word?  Cramer's V
   against a null in which the class labels are shuffled among the tokens of that unit.
4. merges: an image class that carries two or more units.
"""
import collections
import json
import multiprocessing as mp
import random
import common22 as C
from glyphs import align

FOCUS = dict(a_o_y=["a", "o", "y"], ch_sh=["ch", "sh", "e"], gallows=["k", "t", "p", "f", "cth", "ckh", "cph", "cfh"],
             minim_like=["i", "n", "r", "l", "m"], d_s=["d", "s", "q"])
V_SEEDS = 200


def cramers_v(pairs):
    """Cramer's V of a list of (a, b) pairs."""
    n = len(pairs)
    ra, rb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    if len(ra) < 2 or len(rb) < 2:
        return 0.0
    obs = collections.Counter(pairs)
    chi = 0.0
    for a, na in ra.items():
        for b, nb in rb.items():
            e = na * nb / n
            chi += (obs.get((a, b), 0) - e) ** 2 / e
    return (chi / (n * (min(len(ra), len(rb)) - 1))) ** 0.5


def v_test(classes, factor, rng):
    pairs = list(zip(classes, factor))
    real = cramers_v(pairs)
    vals = []
    cl = list(classes)
    for _ in range(V_SEEDS):
        rng.shuffle(cl)
        vals.append(cramers_v(list(zip(cl, factor))))
    mu = sum(vals) / len(vals)
    sd = (sum((v - mu) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    return dict(v=real, null_mean=mu, null_sd=sd, z=(real - mu) / sd if sd > 0 else None, n=len(pairs), n_seeds=V_SEEDS)


def main():
    tr = json.loads((C.RESULTS / "transcription_auto.json").read_text())
    refj = json.loads((C.RESULTS / "reference.json").read_text())
    auto = align.auto_lines(tr)
    ref = {tuple(k.split("|", 1)): v for k, v in refj["lines"].items()}
    meta = refj["meta"]
    with mp.Pool(C.N_WORKERS) as pool:
        res = align.evaluate(auto, ref, folds=2, seed=C.SEED, null_seeds=C.NULL_SEEDS, pool=pool)
    keys = sorted(k for k in auto if k in ref and auto[k] and ref[k])
    m = align.M2M().train([(auto[k], ref[k]) for k in keys])
    labels, _ = m.class_labels()
    lab1 = {c: (" ".join(v[0]) if v[0] else "(none)") for c, v in labels.items()}

    # token-level records of the 1:1 operations, with context
    tok = []                      # (unit, class, hand, currier, position)
    minim = collections.Counter() # (run length of i in the reference, how the image carries it)
    for k in keys:
        a, b = align.flatten(auto[k]), align.flatten(ref[k])
        pos, wl = [], []
        for w in ref[k]:
            for i in range(len(w)):
                pos.append("single" if len(w) == 1 else "initial" if i == 0 else "final" if i == len(w) - 1 else "medial")
            pos.append("sp")
        md = meta.get(k[1], {})
        j = 0
        owner = {}                # reference index -> description of the image side
        for ca, ub in m.align(a, b):
            for t in range(len(ub)):
                owner[j + t] = (ca, ub)
            if len(ca) == 1 and len(ub) == 1 and ca[0] != align.SP and ub[0] != align.SP:
                tok.append((ub[0], ca[0], md.get("hd"), md.get("cu"), pos[j] if j < len(pos) else None))
            j += len(ub)
        j = 0
        while j < len(b):         # runs of i
            if b[j] == "i":
                e = j
                while e < len(b) and b[e] == "i":
                    e += 1
                ops = []
                for t in range(j, e):
                    if owner.get(t) not in ops:
                        ops.append(owner.get(t))
                n_img = sum(len(o[0]) for o in ops if o)
                minim[(e - j, n_img)] += 1
                j = e
            else:
                j += 1

    by_unit = collections.defaultdict(list)
    for t in tok:
        by_unit[t[0]].append(t)

    # confusion: reference unit x label of the image class
    conf = collections.defaultdict(collections.Counter)
    for u, c, *_ in tok:
        conf[u][lab1.get(c, "?")] += 1
    focus = {}
    for name, us in FOCUS.items():
        focus[name] = {u: dict(n=sum(conf[u].values()), as_label=dict(conf[u].most_common(8))) for u in us if u in conf}

    rng = random.Random(C.SEED)
    splits = []
    for u, ts in sorted(by_unit.items(), key=lambda t: -len(t[1])):
        n = len(ts)
        if n < 100:
            continue
        cc = collections.Counter(t[1] for t in ts)
        # classes that carry >= 10% of this unit AND are mostly this unit
        parts = [c for c, v in cc.items() if v >= 0.10 * n and labels.get(c, ((None,),))[0] == (u,)]
        if len(parts) < 2:
            continue
        sub = [t for t in ts if t[1] in parts]
        rec = dict(unit=u, n=n, classes={c: dict(n=cc[c], share_of_unit=cc[c] / n, class_purity=labels[c][1]) for c in parts})
        for name, idx in (("hand", 2), ("currier", 3), ("position", 4)):
            s2 = [t for t in sub if t[idx] is not None]
            rec[name] = v_test([t[1] for t in s2], [t[idx] for t in s2], rng)
            tab = collections.defaultdict(collections.Counter)
            for t in s2:
                tab[t[idx]][t[1]] += 1
            rec[name]["table"] = {str(k_): dict(v) for k_, v in tab.items()}
        splits.append(rec)

    merges = []
    for c, d in res["classes"].items():
        tops = [(lab, v) for lab, v in d["top"] if not lab.startswith("(")]
        big = [(lab, v) for lab, v in tops if v >= 0.20 * d["n"]]
        if d["n"] >= 50 and len(big) >= 2:
            merges.append(dict(cls=c, n=d["n"], units=big))
    merges.sort(key=lambda r: -r["n"])

    rare = {u: d for u, d in res["units"].items() if u.startswith("@")}
    sens = {}
    for k2 in (60, 200):                       # the same fit cut at other k: summary only, no null
        f = C.RESULTS / f"transcription_auto_k{k2}.json"
        if f.exists():
            a2 = align.auto_lines(json.loads(f.read_text()))
            sens[k2] = align.evaluate(a2, ref, folds=2, seed=C.SEED)["summary"]
    res["sensitivity_k"] = sens
    # prototypes of the classes of each split unit, side by side
    import cv2
    import numpy as np
    for r in splits:
        ims = [cv2.imread(str(C.RESULTS / "prototypes" / f"{c}.png"), 0) for c in sorted(r["classes"], key=lambda c: -r["classes"][c]["n"])]
        ims = [cv2.resize(i, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC) for i in ims if i is not None]
        if ims:
            (C.RESULTS / "splits").mkdir(exist_ok=True)
            cv2.imwrite(str(C.RESULTS / "splits" / f"split_{r['unit']}.png"), np.hstack(ims))
    res.update(focus_confusion=focus, splits=splits, merges=merges, split_gallows_codes=rare,
               minim_runs={f"{L}i_as_{k}_pieces": v for (L, k), v in sorted(minim.items())},
               n_tokens_1to1=len(tok),
               units_def=refj["units"])
    C.dump(C.RESULTS / "agreement.json", res)
    s = res["summary"]
    print("lines", s["n_lines"], "pages", s["n_pages"], "purity", round(s["purity_1to1"], 4), "share 1:1", round(s["share_ref_units_1to1"], 3), s["heldout"])
    print("null", {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in res["null"].items() if isinstance(v, dict)})
    for name, d in focus.items():
        print(name)
        for u, r in d.items():
            print("  ", u, r["n"], r["as_label"])
    print("splits")
    for r in splits:
        print("  ", r["unit"], r["n"], {c: (v["n"], round(v["class_purity"], 2)) for c, v in r["classes"].items()},
              {nm: (round(r[nm]["v"], 3), round(r[nm]["z"], 1) if r[nm]["z"] is not None else None) for nm in ("hand", "currier", "position")})
    print("merges", [(r["cls"], r["n"], r["units"]) for r in merges[:15]])
    print("minims", res["minim_runs"])
    print("ops", s["ops"])
    print("sensitivity", {k2: (round(v["purity_1to1"], 3), round(v["heldout"]["cer"], 3), round(v["heldout"]["cer_no_space"], 3)) for k2, v in sens.items()})


if __name__ == "__main__":
    main()
