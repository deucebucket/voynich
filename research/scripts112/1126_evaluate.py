#!/usr/bin/env python3
"""Round 112 validation scoring (prereg section 3) and control N1.

Inputs: results112/validation/{sample,key,frozen}.json, labels_A.jsonl, labels_B.jsonl, labels_C.jsonl (adjudication
of the items where A and B differ on any flag or on the primary label).
Truth: per class flag, A/B agreement, else C; primary: A == B, else C.
Agreement: Cohen's kappa on the primary label (8 classes) and per-class binary kappa, bootstrap 95% CI (2,000).
Precision per class: on the items sampled from that class's stratum (predicted primary), Wilson 95% CI - this is
the prereg target metric; also a design-weighted precision over all items whose predicted label set contains the
class.  Recall: Horvitz-Thompson weighted over the 8 sampling strata, stratified bootstrap 95% CI.
N1: classifier primaries permuted across items (30 seeds): stratum precision mean, sd, ratio.
-> results112/validation/evaluation.json
"""
import collections
import json
import math
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

V = L.RES / "validation"
CLS = L.ALL_CLASSES
TARGETS = {"CLEAN": (0.85, 0.50), "INTRUSION": (0.60, 0.60), "MERGED": (0.60, 0.50), "DRAWING": (0.60, 0.50),
           "FRAGMENT": (0.50, 0.40), "DAMAGED": (0.50, 0.40), "SPLIT": (0.40, 0.30)}


def read(f):
    out = {}
    for line in open(f):
        line = line.strip()
        if line.startswith("{"):
            d = json.loads(line)
            fl = set(x.upper() for x in d.get("flags", []))
            pr = str(d.get("primary", "")).upper()
            if pr and pr not in fl:
                fl.add(pr)
            if "CLEAN" in fl and len(fl) > 1:
                fl.discard("CLEAN")
            if not pr:
                pr = next((c for c in L.CLASSES if c in fl), "CLEAN")
            out[d["item"]] = dict(flags=fl, primary=pr, note=d.get("note", ""))
    return out


def kappa(a, b, cats):
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[c] * cb[c] for c in cats) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def main():
    sample = json.loads((V / "sample.json").read_text())["items"]
    key = json.loads((V / "key.json").read_text())["items"]
    frozen = json.loads((V / "frozen.json").read_text())
    A, B = read(V / "labels_A.jsonl"), read(V / "labels_B.jsonl")
    C = read(V / "labels_C.jsonl") if (V / "labels_C.jsonl").exists() else {}
    items = [s["vid"] for s in sample if s["vid"] in A and s["vid"] in B]
    # ---- agreement
    pa = [A[i]["primary"] for i in items]
    pb = [B[i]["primary"] for i in items]
    rng = np.random.default_rng(L.SEED)

    def boot(fn, n=2000):
        vals = []
        idx = np.arange(len(items))
        for _ in range(n):
            s = rng.choice(idx, len(idx))
            v = fn(s)
            if v is not None:
                vals.append(v)
        return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)] if vals else None
    k_prim = kappa(pa, pb, CLS)
    k_prim_ci = boot(lambda s: kappa([pa[j] for j in s], [pb[j] for j in s], CLS))
    k_cls = {}
    for c in CLS:
        fa = [c in A[i]["flags"] for i in items]
        fb = [c in B[i]["flags"] for i in items]
        k_cls[c] = dict(kappa=None if kappa(fa, fb, [True, False]) is None else round(kappa(fa, fb, [True, False]), 4),
                        ci=boot(lambda s: kappa([fa[j] for j in s], [fb[j] for j in s], [True, False]), 1000),
                        n_A=sum(fa), n_B=sum(fb))
    interpretable = k_prim is not None and k_prim >= 0.40
    # ---- truth
    truth, n_adj, missing_c = {}, 0, 0
    for i in items:
        fl = set()
        need = A[i]["flags"] != B[i]["flags"] or A[i]["primary"] != B[i]["primary"]
        if need:
            n_adj += 1
            if i in C:
                fl = set(C[i]["flags"]); pr = C[i]["primary"]
            else:
                missing_c += 1
                fl = A[i]["flags"] & B[i]["flags"] or {"AMBIGUOUS"}; pr = A[i]["primary"]
        else:
            fl, pr = A[i]["flags"], A[i]["primary"]
        truth[i] = dict(flags=fl, primary=pr)
    # ---- precision / recall
    avail = frozen["available"]
    strata = collections.Counter(key[i]["stratum"] for i in items)
    w = {i: avail[key[i]["stratum"]] / strata[key[i]["stratum"]] for i in items}

    def pred_flags(i):
        lab = set(key[i]["labels"])
        return lab if lab else {"CLEAN"}

    def is_true(i, c):
        return (truth[i]["flags"] == {"CLEAN"}) if c == "CLEAN" else (c in truth[i]["flags"])
    out_cls = {}
    for c in CLS:
        st = [i for i in items if key[i]["stratum"] == c]
        k = sum(is_true(i, c) for i in st) if c != "AMBIGUOUS" else sum(not is_true(i, "CLEAN") for i in st)
        prec = k / len(st) if st else None
        pw_num = sum(w[i] for i in items if c in pred_flags(i) and is_true(i, c))
        pw_den = sum(w[i] for i in items if c in pred_flags(i))
        rc_num = pw_num
        rc_den = sum(w[i] for i in items if is_true(i, c))

        def rec_boot():
            vals = []
            by_s = collections.defaultdict(list)
            for i in items:
                by_s[key[i]["stratum"]].append(i)
            for _ in range(1000):
                res = []
                for s_, lst in by_s.items():
                    res += [lst[j] for j in rng.integers(0, len(lst), len(lst))]
                num = sum(w[i] for i in res if c in pred_flags(i) and is_true(i, c))
                den = sum(w[i] for i in res if is_true(i, c))
                if den > 0:
                    vals.append(num / den)
            return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)] if vals else None
        rec = rc_num / rc_den if rc_den else None
        d = dict(n_stratum=len(st), precision=None if prec is None else round(prec, 4), precision_wilson=wilson(k, len(st)),
                 precision_weighted=None if not pw_den else round(pw_num / pw_den, 4),
                 recall=None if rec is None else round(rec, 4), recall_ci=rec_boot() if rc_den else None,
                 n_true_in_sample=sum(is_true(i, c) for i in items))
        if c in TARGETS:
            tp, tr = TARGETS[c]
            ok = prec is not None and rec is not None and prec >= tp and rec >= tr
            if c == "CLEAN":
                ok = ok and d["precision_wilson"][0] is not None and d["precision_wilson"][0] >= 0.75
            d.update(target_precision=tp, target_recall=tr, passed=bool(ok) if interpretable else "not interpretable")
        else:
            d.update(target="share of predicted AMBIGUOUS that are not a clean single glyph >= 0.50",
                     passed=(prec is not None and prec >= 0.5) if interpretable else "not interpretable")
        # by trace version
        for tv in ("v1", "v2"):
            st_t = [i for i in st if key[i]["trace"] == tv]
            kk = sum(is_true(i, c) for i in st_t) if c != "AMBIGUOUS" else sum(not is_true(i, "CLEAN") for i in st_t)
            d[f"precision_{tv}"] = dict(n=len(st_t), p=None if not st_t else round(kk / len(st_t), 4))
        out_cls[c] = d
    # ---- N1: permuted primaries
    n1 = {}
    prim = [key[i]["stratum"] for i in items]
    for c in CLS:
        vals = []
        for sd in range(30):
            r_ = random.Random(1000 + sd)
            perm = prim[:]
            r_.shuffle(perm)
            st = [i for i, pp in zip(items, perm) if pp == c]
            if st:
                vals.append(sum(is_true(i, c) if c != "AMBIGUOUS" else not is_true(i, "CLEAN") for i in st) / len(st))
        m, s = float(np.mean(vals)), float(np.std(vals))
        obs = out_cls[c]["precision"]
        n1[c] = dict(shuffled_mean=round(m, 4), shuffled_sd=round(s, 4), observed=obs,
                     z=None if obs is None or s == 0 else round((obs - m) / s, 2),
                     ratio=None if obs is None or m == 0 else round(obs / m, 3))
    # truth confusion of the primary
    conf = collections.defaultdict(collections.Counter)
    for i in items:
        conf[key[i]["stratum"]][truth[i]["primary"]] += 1
    res = dict(frozen=frozen, n_items=len(items), n_adjudicated=n_adj, n_missing_adjudication=missing_c,
               kappa_primary=None if k_prim is None else round(k_prim, 4), kappa_primary_ci=k_prim_ci, kappa_by_class=k_cls,
               interpretable=interpretable, classes=out_cls, N1_label_shuffle=n1,
               confusion_predicted_vs_truth={k: dict(v) for k, v in conf.items()},
               truth_primary=dict(collections.Counter(truth[i]["primary"] for i in items)))
    L.dump(V / "evaluation.json", res)
    print(json.dumps({k: res[k] for k in ("n_items", "kappa_primary", "kappa_primary_ci", "interpretable")}, indent=1))
    for c, d in out_cls.items():
        print(f"{c:10s} n={d['n_stratum']:3d} P={d['precision']} {d['precision_wilson']} R={d['recall']} {d['recall_ci']} pass={d['passed']}")


if __name__ == "__main__":
    main()
