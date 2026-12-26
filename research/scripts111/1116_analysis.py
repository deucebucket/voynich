#!/usr/bin/env python3
"""Round 111 C2 + C3 (PREREG111): controls first, then the Voynich decision, then behaviour and external codes.

python3 scripts111/1116_analysis.py controls  -> results111/controls.json
python3 scripts111/1116_analysis.py voynich   -> results111/clusters.json, results111/behaviour.json, work/types.pkl
Log: scripts111/logs/analysis.log
"""
import collections
import json
import pickle
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402
import lib111_cluster as K  # noqa: E402

MIN_HAND = 40
NPERM = 1000


def strip(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


# ------------------------------------------------------------------ controls
def controls():
    out = {}
    syn = pickle.load(open(L.WORK / "synth.pkl", "rb"))        # own intermediates
    a2 = [r for r in syn["a2"] if r["present"]]
    d = K.decide(a2, seed=1)
    ari = adjusted_rand_score([r["kind"] for r in a2], d["_m1"]["labels"])
    ari2 = adjusted_rand_score([r["kind"] for r in a2], d["_m2"]["labels"])
    out["a2"] = dict(strip(d), ari_m1=ari, ari_m2=ari2, detected=dict(collections.Counter(r["kind"] for r in a2)),
                     pass_=bool(2 <= d["m1"]["k"] <= 4 and 2 <= d["m2"]["k"] <= 4 and max(ari, ari2) >= 0.5 and ari >= 0.5))
    L.log("analysis", f"a2 k1={d['m1']['k']} k2={d['m2']['k']} ari={ari:.3f}/{ari2:.3f}")
    rng = np.random.default_rng(3)
    small = []
    for kind in ("bar", "plume", "loop"):
        c = [r for r in a2 if r["kind"] == kind]
        small += [c[i] for i in rng.choice(len(c), 20, replace=False)]
    ds = K.decide(small, seed=2)
    out["a2_n60"] = dict(strip(ds), ari_m1=adjusted_rand_score([r["kind"] for r in small], ds["_m1"]["labels"]))
    for s in ("b1", "b1u"):
        rr = [r for r in syn[s] if r["present"]]
        d = K.decide(rr, seed=4)
        out[s] = dict(strip(d), pass_=bool(d["m1"]["k"] == 1 and d["m2"]["k"] == 1))
        L.log("analysis", f"{s} k1={d['m1']['k']} k2={d['m2']['k']}")
    # LJS
    lj = pickle.load(open(L.WORK / "ljs" / "ljs_marks.pkl", "rb"))["cands"]
    lab = json.loads((L.RES / "controls" / "ljs_eye_labels.json").read_text())
    for c in lj:
        c["eye"] = lab.get(c["id"], "missing")
    cnt = collections.Counter(c["eye"] for c in lj)
    forms = [f for f, n in cnt.items() if n >= 15 and f not in ("notmark", "unclear", "missing")]
    out["ljs_counts"] = dict(cnt)
    if len(forms) >= 2:
        rr = [c for c in lj if c["eye"] in forms]
        d = K.decide(rr, seed=5)
        ari = adjusted_rand_score([c["eye"] for c in rr], d["_m1"]["labels"])
        out["a1"] = dict(strip(d), forms=forms, ari_m1=ari,
                         ari_m2=adjusted_rand_score([c["eye"] for c in rr], d["_m2"]["labels"]),
                         pass_=bool(d["m1"]["k"] >= 2 and d["m2"]["k"] >= 2 and ari >= 0.30))
        L.log("analysis", f"a1 forms={forms} k1={d['m1']['k']} k2={d['m2']['k']} ari={ari:.3f}")
    else:
        out["a1"] = dict(runnable=False, forms=forms, pass_=None)
    big = max((f for f in cnt if f not in ("notmark", "unclear", "missing")), key=lambda f: cnt[f])
    rr = [c for c in lj if c["eye"] == big]
    d = K.decide(rr, seed=6)
    out["b2"] = dict(strip(d), form=big, pass_=bool(d["m1"]["k"] == 1 and d["m2"]["k"] == 1))
    L.log("analysis", f"b2 {big} k1={d['m1']['k']} k2={d['m2']['k']}")
    cert = {"M1": bool(out["b1"]["pass_"] and out["b2"]["pass_"]) if True else None}
    m1ok = out["b1"]["m1"]["k"] == 1 and out["b2"]["m1"]["k"] == 1
    m2ok = out["b1"]["m2"]["k"] == 1 and out["b2"]["m2"]["k"] == 1
    cert = dict(M1_certified=bool(m1ok), M2_certified=bool(m2ok), a1_pass=out["a1"]["pass_"], a2_pass=out["a2"]["pass_"])
    out["certification"] = cert
    L.dump(L.RES / "controls.json", out)
    print(json.dumps(cert), json.dumps({k: (v.get("m1", {}).get("k"), v.get("m2", {}).get("k")) for k, v in out.items() if isinstance(v, dict) and "m1" in v}))


def e1_controls():
    """Exploratory E1 (post-hoc) on the control sets, appended to results111/controls.json."""
    syn = pickle.load(open(L.WORK / "synth.pkl", "rb"))
    lj = pickle.load(open(L.WORK / "ljs" / "ljs_marks.pkl", "rb"))["cands"]
    lab = json.loads((L.RES / "controls" / "ljs_eye_labels.json").read_text())
    sets = {"a2": [r for r in syn["a2"] if r["present"]], "b1": [r for r in syn["b1"] if r["present"]],
            "b1u": [r for r in syn["b1u"] if r["present"]], "a1": [c for c in lj if lab.get(c["id"]) in ("bar", "hook")],
            "a1_all_forms": [c for c in lj if lab.get(c["id"]) in ("bar", "hook", "loop", "hair", "wavy")],
            "b2": [c for c in lj if lab.get(c["id"]) == "bar"]}
    c = json.loads((L.RES / "controls.json").read_text())
    c["E1"] = dict(label="exploratory, post-hoc (not preregistered)", sets={k: dict(n=len(v), **K.separation(K.feat_matrix(v))) for k, v in sets.items()})
    L.dump(L.RES / "controls.json", c)
    print(json.dumps(c["E1"], indent=1))


def h112_summary(rows):
    out = dict(rule="drop a census record when its round-22 box matches a round-112 instance with IoU >= 0.3 and that instance "
                    "carries any of " + ", ".join(L.H112_DROP) + " (coordinator request; deviation D5)")
    for u in ("ch", "sh"):
        rr = [r for r in rows if r["unit"] == u]
        mk = [r for r in rr if r["present"]]
        lab = collections.Counter(k for r in mk if r["h112"]["matched"] for k in r["h112"]["labels"] if k in L.H112_DROP)
        kept_all = [r for r in rr if keep(r)]
        out[u] = dict(records=len(rr), matched=sum(r["h112"]["matched"] for r in rr), marks=len(mk),
                      marks_removed=sum(r["h112"]["drop"] for r in mk), marks_removed_by_label=dict(lab),
                      marks_removed_intrusion=sum(1 for r in mk if r["h112"]["drop"] and "INTRUSION" in r["h112"]["labels"]),
                      mark_rate_before=round(len(mk) / max(len(rr), 1), 4),
                      mark_rate_after=round(sum(r["present"] for r in kept_all) / max(len(kept_all), 1), 4),
                      records_after=len(kept_all))
    L.dump(L.RES / "h112_filter.json", out)
    L.log("analysis", "h112 " + json.dumps({u: (out[u]["marks"], out[u]["marks_removed"], out[u]["marks_removed_intrusion"]) for u in ("ch", "sh")}))
    return out


# ------------------------------------------------------------------ voynich C2
def load_rows():
    rows = pickle.load(open(L.WORK / "census_all.pkl", "rb"))   # own census output
    codes = json.loads((L.WORK / "codes.json").read_text())
    for r in rows:
        c = codes.get(f"{r['page']}|{r['line']}|{r['uidx']}", {})
        r["rf"], r["v101"] = c.get("rf"), c.get("v101")
    return L.hygiene112(rows)


def keep(r, strict=False):
    """D5: round-112 mess filter (coordinator request); strict also drops records without an IoU >= 0.3 match."""
    h = r["h112"]
    return not h["drop"] and (h["matched"] or not strict)


def voynich():
    rows = load_rows()
    h112_summary(rows)
    allprim = [r for r in rows if r["unit"] in ("ch", "sh", "@150") and r["present"]]
    prim = [r for r in allprim if keep(r)]
    strict = [r for r in allprim if keep(r, strict=True)]
    byh = collections.defaultdict(list)
    for r in prim:
        byh[r["hand"]].append(r)
    hands = sorted(h for h, v in byh.items() if len(v) >= MIN_HAND)
    res = dict(n_marks_before_filter=len(allprim), n_marks=len(prim), n_marks_strict=len(strict), by_hand_n={h: len(v) for h, v in sorted(byh.items())}, analysed_hands=hands, hands={})
    dec = {}
    for h in hands:
        d = K.decide(byh[h], seed=10 + int(h) if h.isdigit() else 10, boot=30)
        dec[h] = d
        res["hands"][h] = strip(d)
        res["hands"][h]["unit_mix"] = dict(collections.Counter(r["unit"] for r in byh[h]))
        L.log("analysis", f"hand {h}: n={len(byh[h])} k1={d['m1']['k']} (dBIC {d['m1']['dbic']:.1f} null {d['m1']['null_mean']:.1f}+-{d['m1']['null_sd']:.1f}) k2={d['m2']['k']} boot={d.get('boot')}")
    # sensitivity: ZL sh only
    res["sensitivity_sh_only"] = {}
    for h in hands:
        rr = [r for r in byh[h] if r["unit"] == "sh"]
        if len(rr) >= MIN_HAND:
            d = K.decide(rr, seed=20)
            res["sensitivity_sh_only"][h] = dict(n=len(rr), k1=d["m1"]["k"], k2=d["m2"]["k"], dbic=d["m1"]["dbic"], z=d["m1"]["z"])
    res["E1_separation"] = {h: K.separation(K.feat_matrix(byh[h])) for h in hands}
    res["E1_note"] = ("exploratory, post-hoc: Ashman's D of the 2-means split; single-type controls 2.2-2.5, multi-type "
                      "controls 3.0-8.3 (results111/controls.json E1)")
    sb = collections.defaultdict(list)
    for r in strict:
        sb[r["hand"]].append(r)
    res["sensitivity_strict_h112"] = {h: dict(n=len(sb[h]), **{k: v for k, v in strip(K.decide(sb[h], seed=30)).items() if k in ("m1", "m2", "types")})
                                      for h in hands if len(sb[h]) >= MIN_HAND}
    typed = [h for h in hands if dec[h]["types"]]
    res["hands_with_types"] = typed
    res["recurrence"] = {}
    recur = False
    for a in typed:
        for b in typed:
            if a == b:
                continue
            t = K.transfer_ari(K.feat_matrix(byh[a]), dec[a]["m1"]["k"], K.feat_matrix(byh[b]), dec[b]["_m1"]["labels"], seed=7)
            res["recurrence"][f"{a}->{b}"] = t
            recur |= t["recur"]
    agree_all = all(dec[h]["agree"] for h in hands)
    if typed and (len(hands) < 2 or recur):
        verdict = "distinct mark types"
    elif typed:
        verdict = "types in one hand only (not recurring)"
    elif agree_all:
        verdict = "one mark with continuous variation (same and sloppy)"
    else:
        verdict = "not decided (methods disagree)"
    res["verdict_raw"] = verdict
    # descriptive sub-clusters per hand (M1 BIC-best k and M2 labels), for the dashboard even when not certified
    types = {}
    ref_h = max(hands, key=lambda h: len(byh[h])) if hands else None
    if typed:
        ref_h = max(typed, key=lambda h: len(byh[h]))
        cen_ref = _centroids(dec[ref_h])
        for h in hands:
            lab = dec[h]["_m1"]["labels"]
            if h in typed and h != ref_h:
                c = _centroids(dec[h])
                cost = np.array([[np.linalg.norm(x - y) for y in cen_ref] for x in c])
                ri, ci = linear_sum_assignment(cost)
                m = {int(a): f"T{int(b) + 1}" for a, b in zip(ri, ci)}
                for a in range(len(c)):
                    m.setdefault(a, f"{h}-only-{a + 1}")
            elif h == ref_h:
                m = {a: f"T{a + 1}" for a in range(dec[h]["m1"]["k"])}
            else:
                m = {0: "T?"}
            post = dec[h]["_m1"]["post"]
            for r, l, p in zip(byh[h], lab, post):
                types[(r["page"], r["line"], r["uidx"])] = dict(type=m[int(l)], post=float(p))
    else:
        for h in hands:
            for r, l in zip(byh[h], dec[h]["_m2"]["labels"]):
                types[(r["page"], r["line"], r["uidx"])] = dict(type="one", sub=f"h{h}-s{int(l) + 1}", post=None)
    pickle.dump(dict(types=types, typed=typed, ref_hand=ref_h), open(L.WORK / "types.pkl", "wb"))
    # discrete features per hand
    res["discrete_by_hand"] = {h: dict(attached=float(np.mean([r["disc"]["attached"] for r in byh[h]])),
                                       closed=float(np.mean([r["disc"]["closed"] for r in byh[h]])),
                                       dot=float(np.mean([r["disc"]["dot"] for r in byh[h]])),
                                       pieces=dict(collections.Counter(min(r["disc"]["n_pieces"], 3) for r in byh[h])),
                                       position=dict(collections.Counter(r["pos"] for r in byh[h])))
                               for h in byh}
    res["feature_quartiles_by_hand"] = {h: {f: [round(float(np.percentile([r["feat"][f] for r in byh[h]], q)), 3) for q in (25, 50, 75)]
                                            for f in L.FEATS} for h in byh}
    L.dump(L.RES / "clusters.json", res)
    L.log("analysis", f"verdict_raw: {verdict}")
    print(verdict, {h: (res["hands"][h]["m1"]["k"], res["hands"][h]["m2"]["k"]) for h in hands})
    behaviour(rows, types, typed)
    v101_shape(rows)


def _centroids(d):
    X, lab = d["_m1"]["X"], d["_m1"]["labels"]
    return np.array([X[lab == k].mean(0) if (lab == k).any() else np.zeros(X.shape[1]) for k in range(d["m1"]["k"])])


# ------------------------------------------------------------------ C3
def mi(a, b):
    n = len(a)
    if n == 0:
        return 0.0
    ca, cb, cab = collections.Counter(a), collections.Counter(b), collections.Counter(zip(a, b))
    return sum(c / n * np.log(c * n / (ca[x] * cb[y])) for (x, y), c in cab.items())


def cmi(lab, ctx, grp):
    tot, n = 0.0, len(lab)
    for g in set(grp):
        idx = [i for i in range(n) if grp[i] == g]
        tot += len(idx) / n * mi([lab[i] for i in idx], [ctx[i] for i in idx])
    return tot


def perm_test(lab, ctx, blocks, nperm, rng):
    obs = cmi(lab, ctx, blocks[0])
    bidx = collections.defaultdict(list)
    for i, g in enumerate(blocks[1]):
        bidx[g].append(i)
    null = []
    lab = np.array(lab, dtype=object)
    for _ in range(nperm):
        sh = lab.copy()
        for g, idx in bidx.items():
            sh[idx] = lab[rng.permutation(idx)]
        null.append(cmi(list(sh), ctx, blocks[0]))
    null = np.array(null)
    return dict(obs=float(obs), null_mean=float(null.mean()), null_sd=float(null.std(ddof=1)),
                z=float((obs - null.mean()) / (null.std(ddof=1) or 1e-12)), p=float((1 + (null >= obs).sum()) / (nperm + 1)))


def contexts(rows):
    pf = L.para_first_lines()
    top_n = collections.Counter(r["winfo"]["next"] for r in rows if r.get("winfo")).most_common(8)
    top_p = collections.Counter(r["winfo"]["prev"] for r in rows if r.get("winfo")).most_common(8)
    tn, tp = {k for k, _ in top_n}, {k for k, _ in top_p}
    C = {k: [] for k in ("word_pos", "next", "prev", "section", "line_pos", "para_first")}
    for r in rows:
        w = r["winfo"]
        C["word_pos"].append("whole" if w["wlen"] == 1 else ("initial" if w["j"] == 0 else ("final" if w["j"] == w["wlen"] - 1 else "medial")))
        C["next"].append(w["next"] if w["next"] in tn else "other")
        C["prev"].append(w["prev"] if w["prev"] in tp else "other")
        C["section"].append(r["section"])
        C["line_pos"].append("first" if w["wi"] == 0 else ("last" if w["wi"] == w["nw"] - 1 else "other"))
        C["para_first"].append(f"{r['page']}.{r['line'].split(':')[-1]}" in pf)
    return C


def holm(ps):
    order = np.argsort(ps)
    m = len(ps)
    adj = np.zeros(m)
    run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def run_c3(rows, lab, rng, nperm=NPERM, page_null=True):
    C = contexts(rows)
    hand = [r["hand"] for r in rows]
    page = [r["page"] for r in rows]
    out = {}
    for k, ctx in C.items():
        out[k] = dict(within_hand=perm_test(lab, ctx, (hand, hand), nperm, rng))
        if page_null:
            out[k]["within_page"] = perm_test(lab, ctx, (hand, page), nperm, rng)
    ph = holm([out[k]["within_hand"]["p"] for k in C])
    for k, p in zip(C, ph):
        out[k]["holm_within_hand"] = float(p)
    if page_null:
        pp = holm([out[k]["within_page"]["p"] for k in C])
        for k, p in zip(C, pp):
            out[k]["holm_within_page"] = float(p)
    return out


def behaviour(rows, types, typed):
    rng = np.random.default_rng(L.SEED + 3)
    res = dict(ran=False)
    bench = [r for r in rows if r["unit"] in ("ch", "sh") and r.get("winfo")]
    # positive control, real: ZL ch vs sh label on the bench records
    pc = run_c3(bench, [r["unit"] for r in bench], rng, nperm=300, page_null=False)
    res["pc_real_ch_vs_sh"] = dict(tests=pc, pass_=bool(min(v["holm_within_hand"] for v in pc.values()) < 0.05))
    if not typed:
        res["note"] = "C2 found no recurring discrete types: C3 not run (prereg: only if >= 2 types)."
        L.dump(L.RES / "behaviour.json", res)
        return
    mk = [r for r in rows if (r["page"], r["line"], r["uidx"]) in types and r.get("winfo")]
    mk = [r for r in mk if types[(r["page"], r["line"], r["uidx"])]["post"] >= 0.6]
    lab = [types[(r["page"], r["line"], r["uidx"])]["type"] for r in mk]
    res.update(ran=True, n=len(mk), type_counts=dict(collections.Counter(lab)),
               type_by_hand={h: dict(collections.Counter(l for r, l in zip(mk, lab) if r["hand"] == h)) for h in sorted({r["hand"] for r in mk})})
    res["tests"] = run_c3(mk, lab, rng)
    # planted positive control: next == 'o' with 70 % fidelity at the observed proportion of the commonest type
    p_major = collections.Counter(lab).most_common(1)[0][1] / len(lab)
    base = np.array([r["winfo"]["next"] == "o" for r in mk])
    q = max(0.0, min(1.0, (1 - p_major - 0.7 * base.mean()) / max(1 - base.mean(), 1e-9)))
    u = rng.random(len(mk))
    planted = ["A" if ((b and x < 0.7) or (not b and x < q)) else "B" for b, x in zip(base, u)]
    pt = run_c3(mk, planted, rng, nperm=300, page_null=False)
    res["pc_planted"] = dict(detected_next=bool(pt["next"]["holm_within_hand"] < 0.05), p=pt["next"]["holm_within_hand"])
    # negative control
    fp, tot = 0, 0
    for s in range(30):
        rl = list(np.random.default_rng(s).permutation(lab))
        nt = run_c3(mk, rl, np.random.default_rng(100 + s), nperm=100, page_null=False)
        fp += sum(v["within_hand"]["p"] < 0.05 for v in nt.values())
        tot += len(nt)
    res["negative_fp_rate"] = fp / tot
    sig = [k for k, v in res["tests"].items() if v["holm_within_hand"] < 0.05 and v["holm_within_page"] < 0.05]
    sig_h = [k for k, v in res["tests"].items() if v["holm_within_hand"] < 0.05]
    res["significant_both_nulls"] = sig
    res["verdict"] = ("types behave differently" if sig else ("types behave alike" if not sig_h else "mixed (within-hand only)"))
    # external codes vs types
    res["v101_vs_type"] = _codes(mk, lab, "v101", rng)
    res["rf_vs_type"] = _codes(mk, lab, "rf", rng)
    L.dump(L.RES / "behaviour.json", res)


def _codes(mk, lab, key, rng):
    pairs = [(r[key], l, r["hand"]) for r, l in zip(mk, lab) if r.get(key) not in (None, "unpaired")]
    if len(pairs) < 20:
        return dict(n=len(pairs))
    a, b, h = zip(*pairs)
    obs = adjusted_rand_score(a, b)
    null = []
    for s in range(30):
        bb = np.array(b, dtype=object)
        for g in set(h):
            idx = [i for i in range(len(h)) if h[i] == g]
            bb[idx] = bb[rng.permutation(idx)]
        null.append(adjusted_rand_score(a, list(bb)))
    tab = collections.defaultdict(collections.Counter)
    for x, y in zip(a, b):
        tab[y][x] += 1
    return dict(n=len(pairs), ari=float(obs), null_mean=float(np.mean(null)), null_sd=float(np.std(null, ddof=1)),
                table={k: dict(v.most_common()) for k, v in tab.items()})


def v101_shape(rows):
    """Exploratory (description in the prereg's 'external codes'): do sh marks that v101 writes as '2' differ in shape
    from sh marks it writes otherwise? Statistic: sum of squared standardized mean differences (within-hand z-scores),
    null: v101 labels shuffled within hand, 1000 permutations."""
    rr = [r for r in rows if r["unit"] == "sh" and r["present"] and r.get("v101") not in (None, "unpaired")]
    if len(rr) < 30:
        return
    X = np.zeros((len(rr), len(L.FEATS)))
    hands = np.array([r["hand"] for r in rr])
    for h in set(hands):
        idx = np.where(hands == h)[0]
        X[idx] = (lambda M: (M - M.mean(0)) / (M.std(0) + 1e-9))(K.feat_matrix([rr[i] for i in idx]))
    g = np.array([r["v101"] != "2" for r in rr])

    def stat(g):
        if g.sum() < 3 or (~g).sum() < 3:
            return 0.0
        return float(((X[g].mean(0) - X[~g].mean(0)) ** 2).sum())
    obs = stat(g)
    rng = np.random.default_rng(L.SEED + 9)
    null = []
    for _ in range(1000):
        gg = g.copy()
        for h in set(hands):
            idx = np.where(hands == h)[0]
            gg[idx] = g[rng.permutation(idx)]
        null.append(stat(gg))
    null = np.array(null)
    per = {f: round(float(X[g, i].mean() - X[~g, i].mean()), 3) for i, f in enumerate(L.FEATS)}
    out = dict(n=len(rr), n_not2=int(g.sum()), codes=dict(collections.Counter(r["v101"] for r in rr)), obs=obs,
               null_mean=float(null.mean()), null_sd=float(null.std(ddof=1)), z=float((obs - null.mean()) / null.std(ddof=1)),
               p=float((1 + (null >= obs).sum()) / 1001), mean_diff_not2_minus_2=per,
               label="exploratory description (prereg C3 'external codes')")
    L.dump(L.RES / "v101_shape.json", out)
    L.log("analysis", f"v101 shape: z={out['z']:.2f} p={out['p']:.4f} n={len(rr)}")


if __name__ == "__main__":
    {"controls": controls, "voynich": voynich, "e1": e1_controls}[sys.argv[1]]()
