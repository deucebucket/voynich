#!/usr/bin/env python3
"""Round 61d step 1 (PREREG61d): score the three blind judges.

Reads <packet>/J{1,2,3}/answers.tsv, copies them to results61d/answers_J*.tsv, maps codes to items with
results61d/key.json, and computes: controls (PC1, NC1, NC2), P1 f/p vs k/t majority-yes (within-hand permutation,
10,000, seed 61420), S1 flat vs hook and S2 f vs p (Fisher exact, Holm over S1-S2), S3 soft score, S4 Fleiss and
Cohen kappa and per-judge rates, S5 composites by bar/hook, named cases.  Writes results61d/tests.json and the
contact sheet results61d/judged.png.

Code cleaning (reported in tests.json; not in the prereg): an answer code that is not in the key is matched to a
code missing from that judge's answers if exactly one such code differs from it in one character; otherwise dropped.
CPU only.  Usage: python3 scripts61d/61d1_score.py <packet_dir>"""
import json, sys, shutil, math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61d as L

SEED_PERM, N_PERM = 61420, 10000
JUDGES = ("J1", "J2", "J3")


def read_answers(packet, j, key, order):
    codes = set(it["code"] for it in key)
    raw = []
    for line in (packet / j / "answers.tsv").read_text().splitlines():
        q = line.rstrip("\n").split("\t")
        if len(q) < 2 or not q[0].strip(): continue
        c = q[0].strip().upper(); a = q[1].strip().lower(); w = q[2].strip() if len(q) > 2 else ""
        if a not in ("yes", "no", "unsure"): a = "unsure"
        raw.append((c, a, w))
    out, bad, fixed, dup = {}, [], [], 0
    for c, a, w in raw:
        if c in codes:
            if c in out: dup += 1
            out[c] = (a, w)
        else: bad.append((c, a, w))
    for c, a, w in bad:
        cand = [k for k in codes if k not in out and len(k) == len(c) and sum(x != y for x, y in zip(k, c)) <= 1]
        if len(cand) == 1:
            out[cand[0]] = (a, w); fixed.append([c, cand[0]])
    return out, dict(lines=len(raw), unknown=len(bad), fixed=fixed, dropped=len(bad) - len(fixed), duplicates=dup)


def fisher(a, b, c, d):
    """two-sided Fisher exact p for [[a, b], [c, d]]."""
    n1, n2, k = a + b, c + d, a + c
    N = n1 + n2
    def pr(x): return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(N, k)
    p0 = pr(a)
    return float(min(1.0, sum(pr(x) for x in range(max(0, k - n2), min(k, n1) + 1) if pr(x) <= p0 * (1 + 1e-9))))


def fleiss(M):
    """M: items x categories counts (each row sums to the same n)."""
    M = np.asarray(M, float); n = M[0].sum()
    p = M.sum(0) / M.sum()
    P = ((M * M).sum(1) - n) / (n * (n - 1))
    Pe = (p * p).sum()
    return float((P.mean() - Pe) / (1 - Pe)) if Pe < 1 else float("nan")


def cohen(x, y):
    x, y = np.asarray(x), np.asarray(y)
    po = (x == y).mean()
    pe = sum((x == v).mean() * (y == v).mean() for v in set(x) | set(y))
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def perm_within(y, grp, strata, rng, n):
    """D = mean(y | grp) - mean(y | ~grp); labels permuted within strata.  -> D, one-sided p (D_perm >= D), two-sided."""
    y = np.asarray(y, float); grp = np.asarray(grp, bool)
    D = y[grp].mean() - y[~grp].mean()
    idx = [np.nonzero(strata == s)[0] for s in np.unique(strata)]
    ge = ab = 0; Ds = np.empty(n)
    for t in range(n):
        g = grp.copy()
        for ix in idx: g[ix] = g[ix][rng.permutation(len(ix))]
        Ds[t] = y[g].mean() - y[~g].mean()
    ge = int((Ds >= D - 1e-12).sum()); ab = int((np.abs(Ds) >= abs(D) - 1e-12).sum())
    return float(D), (1 + ge) / (1 + n), (1 + ab) / (1 + n), float(Ds.mean()), float(Ds.std())


def main():
    packet = Path(sys.argv[1])
    K = json.load(open(L.OUT / "key.json"))
    items = K["items"]
    ans, clean = {}, {}
    for j in JUDGES:
        shutil.copy(packet / j / "answers.tsv", L.OUT / ("answers_%s.tsv" % j))
        ans[j], clean[j] = read_answers(packet, j, items, K["orders"][j])
    for it in items:
        c = it["code"]
        it["votes"] = {j: ans[j][c][0] for j in JUDGES if c in ans[j]}
        it["where"] = {j: ans[j][c][1] for j in JUDGES if c in ans[j] and ans[j][c][0] == "yes"}
        v = list(it["votes"].values())
        nyes = sum(a == "yes" for a in v)
        it["n_ans"] = len(v); it["n_yes"] = nyes
        it["Y"] = None if len(v) < 2 else int(nyes >= 2)
        it["soft"] = None if not v else float(np.mean([{"yes": 1, "unsure": 0.5, "no": 0}[a] for a in v]))
    use = [it for it in items if it["Y"] is not None]
    def rate(pred, key="Y"):
        xs = [it[key] for it in use if pred(it)]
        return dict(n=len(xs), rate=float(np.mean(xs)) if xs else None, k=int(np.sum(xs)) if key == "Y" else None)
    G = lambda g: (lambda it: it["group"] == g)
    groups = ("comp_d", "comp_o", "null", "fp", "kt", "named")
    res = dict(cleaning=clean, n_items=len(items), n_scored=len(use))
    res["majority_yes"] = {g: rate(G(g)) for g in groups}
    res["soft"] = {g: rate(G(g), "soft") for g in groups}
    pc = dict(PC1_d_composites=dict(rate=res["majority_yes"]["comp_d"]["rate"], need=">= 0.80"),
              NC1_o_composites=dict(rate=res["majority_yes"]["comp_o"]["rate"], need="<= 0.20"),
              NC2_null_letters=dict(rate=res["majority_yes"]["null"]["rate"], need="<= 0.20"))
    pc["PC1_d_composites"]["pass"] = pc["PC1_d_composites"]["rate"] >= 0.80
    pc["NC1_o_composites"]["pass"] = pc["NC1_o_composites"]["rate"] <= 0.20
    pc["NC2_null_letters"]["pass"] = pc["NC2_null_letters"]["rate"] <= 0.20
    pc["all_pass"] = all(v["pass"] for v in pc.values() if isinstance(v, dict))
    res["controls"] = pc
    # P1
    real = [it for it in use if it["group"] in ("fp", "kt")]
    y = [it["Y"] for it in real]; grp = np.array([it["group"] == "fp" for it in real]); st = np.array([it["hand"] for it in real])
    D, p1, p2, mu, sd = perm_within(y, grp, st, np.random.default_rng(SEED_PERM), N_PERM)
    fpr, ktr = res["majority_yes"]["fp"]["rate"], res["majority_yes"]["kt"]["rate"]
    res["P1"] = dict(fp=fpr, kt=ktr, D=D, p_one_sided=p1, p_two_sided=p2, null_mean=mu, null_sd=sd,
                     z=(D - mu) / sd if sd > 0 else None, n_perm=N_PERM, seed=SEED_PERM)
    by_hand = {}
    for h in sorted(set(st)):
        a = [it["Y"] for it in real if it["hand"] == h and it["group"] == "fp"]; b = [it["Y"] for it in real if it["hand"] == h and it["group"] == "kt"]
        by_hand[h] = dict(fp_n=len(a), fp=float(np.mean(a)) if a else None, kt_n=len(b), kt=float(np.mean(b)) if b else None)
    res["P1"]["by_hand"] = by_hand
    if not pc["all_pass"]: verdict = "not interpretable (controls failed)"
    elif p1 < 0.01 and fpr >= 0.5: verdict = "supported"
    elif p1 < 0.01: verdict = "partial"
    else: verdict = "not supported"
    res["verdict_rule"] = verdict
    # S1, S2
    def fis(pa, pb):
        a = [it["Y"] for it in use if pa(it)]; b = [it["Y"] for it in use if pb(it)]
        return dict(n_a=len(a), yes_a=int(sum(a)), rate_a=float(np.mean(a)) if a else None, n_b=len(b), yes_b=int(sum(b)),
                    rate_b=float(np.mean(b)) if b else None, p=fisher(sum(a), len(a) - sum(a), sum(b), len(b) - sum(b)))
    s1 = fis(lambda it: it["group"] == "fp" and it["style"] == "flat", lambda it: it["group"] == "fp" and it["style"] == "hook")
    s2 = fis(lambda it: it["group"] == "fp" and it["unit"] == "f", lambda it: it["group"] == "fp" and it["unit"] == "p")
    ps = sorted([("S1", s1["p"]), ("S2", s2["p"])], key=lambda t: t[1])
    hol, prev = {}, 0
    for r, (k, p) in enumerate(ps):
        prev = max(prev, min(1.0, p * (len(ps) - r))); hol[k] = prev
    s1["p_holm"], s2["p_holm"] = hol["S1"], hol["S2"]
    res["S1_flat_vs_hook"] = s1; res["S2_f_vs_p"] = s2
    res["S1_extra"] = dict(fp_unlabelled=rate(lambda it: it["group"] == "fp" and not it["style"]),
                          kt_flat=rate(lambda it: it["group"] == "kt" and it["style"] == "flat"))
    # S3 soft
    ys = [it["soft"] for it in real]
    D3, q1, q2, m3, s3 = perm_within(ys, grp, st, np.random.default_rng(SEED_PERM + 1), N_PERM)
    res["S3_soft"] = dict(fp=res["soft"]["fp"]["rate"], kt=res["soft"]["kt"]["rate"], D=D3, p_one_sided=q1, p_two_sided=q2, z=(D3 - m3) / s3 if s3 > 0 else None)
    # S4 agreement
    full = [it for it in items if it["n_ans"] == 3]
    cats = ("yes", "no", "unsure")
    M3 = [[sum(it["votes"][j] == c for j in JUDGES) for c in cats] for it in full]
    M2 = [[it["n_yes"], 3 - it["n_yes"]] for it in full]
    coh = {}
    for a in range(3):
        for b in range(a + 1, 3):
            ja, jb = JUDGES[a], JUDGES[b]
            coh[ja + "-" + jb] = cohen([it["votes"][ja] == "yes" for it in full], [it["votes"][jb] == "yes" for it in full])
    per_j = {j: {g: dict(yes=float(np.mean([it["votes"].get(j) == "yes" for it in items if it["group"] == g and j in it["votes"]])),
                         unsure=float(np.mean([it["votes"].get(j) == "unsure" for it in items if it["group"] == g and j in it["votes"]])))
                 for g in groups} for j in JUDGES}
    res["S4_agreement"] = dict(n_items_all3=len(full), fleiss_3way=fleiss(M3), fleiss_binary=fleiss(M2), cohen_binary=coh,
                               fleiss_binary_real_only=fleiss([[it["n_yes"], 3 - it["n_yes"]] for it in full if it["group"] in ("fp", "kt")]),
                               per_judge=per_j)
    # S5
    res["S5_composites_by_kind"] = {"%s_%s" % (g, k): rate(lambda it, g=g, k=k: it["group"] == g and it["kind"] == k)
                                    for g in ("comp_d", "comp_o") for k in ("bar", "hook")}
    # named
    res["named"] = [dict(name=it["name"], code=it["code"], zl=it.get("code_zl"), votes=it["votes"], where=it["where"], Y=it["Y"]) for it in items if it["group"] == "named"]
    json.dump(res, open(L.OUT / "tests.json", "w"), indent=1, default=str)
    json.dump([{k: v for k, v in it.items()} for it in items], open(L.OUT / "judged_items.json", "w"), indent=0, default=str)

    # contact sheet
    cells = np.load(L.OUT / "cells.npz")["cells"]
    ix = {it["code"]: i for i, it in enumerate(items)}
    rng = np.random.default_rng(61430)
    def pick(pred, n):
        c = [it for it in items if pred(it)]
        return [c[i] for i in sorted(rng.choice(len(c), size=min(n, len(c)), replace=False))]
    rows = [("d + staff + bar/hook composites", pick(G("comp_d"), 10)), ("o + staff + bar/hook composites", pick(G("comp_o"), 10)),
            ("stemmed null letters", pick(G("null"), 10)),
            ("f/p, flat-bar label", pick(lambda it: it["group"] == "fp" and it["style"] == "flat", 10)),
            ("f/p, hook label", pick(lambda it: it["group"] == "fp" and it["style"] == "hook", 10)),
            ("f/p, unlabelled", pick(lambda it: it["group"] == "fp" and not it["style"], 10)),
            ("k/t, hand-matched", pick(G("kt"), 10)),
            ("named: f66r m08 m15 m16; f57v ring 3 pos 3 r1-3, pos 8/9 r1-2", [it for it in items if it["group"] == "named"][:10]),
            ("named: f57v ring 3 pos 8/9 r3, pos 3/8/9 r4", [it for it in items if it["group"] == "named"][10:])]
    cw, chh, s = 132, 168, 120
    out = []
    for title, its in rows:
        band = np.full((22 + chh, 10 * cw), 255, np.uint8)
        cv2.putText(band, title, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, 0, 1, cv2.LINE_AA)
        for k, it in enumerate(its):
            c = cv2.resize(cells[ix[it["code"]]], (s, s), interpolation=cv2.INTER_AREA)
            x = k * cw + 6; band[24:24 + s, x:x + s] = c
            cv2.rectangle(band, (x - 1, 23), (x + s, 24 + s), 170, 1)
            v = "".join({"yes": "Y", "no": "n", "unsure": "?"}[it["votes"].get(j, "unsure")] if j in it["votes"] else "-" for j in JUDGES)
            lab = v + (" " + (it.get("unit") or it.get("name", "")[:0] or "") if it["group"] in ("fp", "kt") else "")
            if it["group"] == "named":
                nm = it["name"].replace("f57v_ring3_", "").replace("f66r_", "")
                lab = v + " " + nm
            cv2.putText(band, lab, (x, 24 + s + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, 0 if it["Y"] else 110, 1, cv2.LINE_AA)
        out.append(band)
    leg = np.full((26, 10 * cw), 255, np.uint8)
    cv2.putText(leg, "votes J1 J2 J3: Y yes, n no, ? unsure; dark label = majority yes. Round 61d blinded judges; no meanings.",
                (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, 0, 1, cv2.LINE_AA)
    cv2.imwrite(str(L.OUT / "judged.png"), np.vstack([leg] + out))
    print(json.dumps({k: res[k] for k in ("cleaning", "majority_yes", "controls", "P1", "verdict_rule", "S1_flat_vs_hook", "S2_f_vs_p", "S3_soft", "S5_composites_by_kind")}, indent=1, default=str))
    print(json.dumps({k: v for k, v in res["S4_agreement"].items() if k != "per_judge"}, indent=1))
    for n in res["named"]: print(n)


if __name__ == "__main__":
    main()
