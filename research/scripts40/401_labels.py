#!/usr/bin/env python3
"""Round 40 part B (issues #165, #106): label reuse across sections.  See PREREG40_SEQUENCES_LABELS.md.
    python3 scripts40/401_labels.py [N_perm] [N_rep]    -> results40/labels.json
"""
import collections
import json
import sys

import numpy as np

import common40 as C

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NREP = int(sys.argv[2]) if len(sys.argv) > 2 else 200
NCTL = 1000
OUT = C.BASE / "results40/labels.json"
rng = np.random.default_rng(40165)
SECS = ["zodiac", "biological", "pharmaceutical", "other"]
SI = {s: i for i, s in enumerate(SECS)}

recs = C.l180.parse(C.ZL)
lab = [r for r in recs if r["kind"] == "L" and not r["unc"]]
par = [r for r in recs if r["kind"] == "P" and not r["unc"]]
panels = sorted({r["panel"] for r in lab})
pidx = {p: i for i, p in enumerate(panels)}
psec = np.array([SI[next(r["sec"] for r in lab if r["panel"] == p)] for p in panels])
types = sorted({r["w"] for r in lab})
tidx = {t: i for i, t in enumerate(types)}
tokens_by_panel = [[tidx[r["w"]] for r in lab if r["panel"] == p] for p in panels]
units = {r["w"]: tuple(r["u"]) for r in lab}


def dist1_matrix():
    """A1[i,j] = 1 iff glyph-unit edit distance of types i,j is exactly 1."""
    n = len(types)
    U = [units[t] for t in types]
    A = np.zeros((n, n), np.float32)
    dele = collections.defaultdict(list)
    for i, u in enumerate(U):
        for k in range(len(u)):
            dele[u[:k] + u[k + 1:]].append(i)       # u with one unit deleted
        dele[u].append(("same", i))
    # insertion/deletion neighbours: i with unit deleted equals j, or both delete to same string
    idx = {u: i for i, u in enumerate(U)}
    for i, u in enumerate(U):
        for k in range(len(u)):
            d = u[:k] + u[k + 1:]
            if d in idx and idx[d] != i:
                A[i, idx[d]] = A[idx[d], i] = 1
    # substitution: same length, differ in exactly one position -> bucket by masked unit
    buck = collections.defaultdict(list)
    for i, u in enumerate(U):
        for k in range(len(u)):
            buck[(len(u), k, u[:k] + u[k + 1:])].append(i)
    for v in buck.values():
        for a in v:
            for b in v:
                if a != b and U[a] != U[b]:
                    A[a, b] = 1
    return A


A1 = dist1_matrix()


def build_M(tok):
    M = np.zeros((len(panels), len(types)), bool)
    for i, ts in enumerate(tok):
        M[i, ts] = True
    return M


def sets(M, secv):
    return [M[secv == s].any(0) for s in range(4)]


def jac(a, b):
    u = (a | b).sum()
    return (a & b).sum() / u if u else 0.0


def vdice(a, b):
    ca = (a.astype(np.float32) @ A1) > 0
    cb = (b.astype(np.float32) @ A1) > 0
    ma = (a & (b | cb)).sum()           # types of a matched (exact or variant) in b
    mb = (b & (a | ca)).sum()
    return (ma + mb) / (a.sum() + b.sum()) if (a.sum() + b.sum()) else 0.0


def stats(M, secv):
    Z, B, P, O = (sets(M, secv)[0], sets(M, secv)[1], sets(M, secv)[2], sets(M, secv)[3]) if False else sets(M, secv)
    ZB = Z | B
    st = {"J_P_ZB": jac(P, ZB), "V_P_ZB": vdice(P, ZB), "J_P_Z": jac(P, Z), "J_P_B": jac(P, B), "J_P_O": jac(P, O),
          "J_Z_B": jac(Z, B), "J_Z_O": jac(Z, O), "J_B_O": jac(B, O), "V_P_O": vdice(P, O)}
    st["D_P_ZB_minus_O"] = st["J_P_ZB"] - st["J_P_O"]
    st["VD_P_ZB_minus_O"] = st["V_P_ZB"] - st["V_P_O"]
    st["n_P"], st["n_Z"], st["n_B"], st["n_O"] = int(P.sum()), int(Z.sum()), int(B.sum()), int(O.sum())
    st["shared_P_ZB"] = int((P & ZB).sum()); st["shared_P_Z"] = int((P & Z).sum()); st["shared_P_B"] = int((P & B).sum()); st["shared_P_O"] = int((P & O).sum())
    cov = lambda a, b: int((a & ~b & ((b.astype(np.float32) @ A1) > 0)).sum())
    st["variant_only_P_in_ZB"] = cov(P, ZB); st["variant_only_P_in_O"] = cov(P, O)
    return st


PRIMARY = ["J_P_ZB", "V_P_ZB", "D_P_ZB_minus_O"]


def perm_null(M, secv, n):
    obs = stats(M, secv)
    keys = list(obs)
    null = {k: np.zeros(n) for k in keys}
    for i in range(n):
        s = stats(M, rng.permutation(secv))
        for k in keys:
            null[k][i] = s[k]
    return obs, null


def pval(obs, nl, k):
    return float((1 + (nl[k] >= obs[k]).sum()) / (len(nl[k]) + 1))


def main():
    M = build_M(tokens_by_panel)
    obs, null = perm_null(M, psec, N)
    out = {"n_panels": len(panels), "n_label_tokens": len(lab), "n_types": len(types),
           "panels_by_section": {s: int((psec == SI[s]).sum()) for s in SECS}, "observed": obs, "primary": {}, "all": {}}
    for k in obs:
        out["all"][k] = {"obs": obs[k], "null_mean": float(null[k].mean()), "null_sd": float(null[k].std(ddof=1)), "p_ge": pval(obs, null, k),
                         "z": float((obs[k] - null[k].mean()) / null[k].std(ddof=1)) if null[k].std() > 0 else None}
    out["primary"] = {k: out["all"][k] for k in PRIMARY}
    # secondary: token-level re-split of P vs Z+B pooled tokens
    P_tok = [t for p, ts in zip(psec, tokens_by_panel) if p == 2 for t in ts]
    ZB_tok = [t for p, ts in zip(psec, tokens_by_panel) if p in (0, 1) for t in ts]
    pool = np.array(P_tok + ZB_tok)
    nP = len(P_tok)
    jt = lambda x, y: len(set(x) & set(y)) / len(set(x) | set(y))
    ob = jt(P_tok, ZB_tok)
    nl = np.zeros(5000)
    for i in range(5000):
        q = rng.permutation(pool)
        nl[i] = jt(q[:nP], q[nP:])
    out["token_resplit_J_P_ZB"] = {"obs": ob, "null_mean": float(nl.mean()), "null_sd": float(nl.std(ddof=1)), "p_ge": float((1 + (nl >= ob).sum()) / 5001)}
    # word lists
    P_set = {types[i] for i in np.where(sets(M, psec)[2])[0]}
    cnt = lambda sec: collections.Counter(r["w"] for r in lab if r["sec"] == sec)
    cs = {s: cnt(s) for s in SECS}
    out["shared_P_Z"] = {w: {"P": cs["pharmaceutical"][w], "Z": cs["zodiac"][w]} for w in sorted(P_set & set(cs["zodiac"]))}
    out["shared_P_B"] = {w: {"P": cs["pharmaceutical"][w], "B": cs["biological"][w]} for w in sorted(P_set & set(cs["biological"]))}
    out["shared_P_O"] = {w: {"P": cs["pharmaceutical"][w], "O": cs["other"][w]} for w in sorted(P_set & set(cs["other"]))}
    out["shared_P_Z_and_B"] = sorted(P_set & set(cs["zodiac"]) & set(cs["biological"]))
    runtxt = collections.Counter(r["w"] for r in par)
    spec = {}
    for w in ["okeos", "otory", "okody", "otaly", "okor", "darary", "sachy"]:
        spec[w] = {"label_by_section": {s: cs[s][w] for s in SECS if cs[s][w]},
                   "label_panels": sorted({r["panel"] for r in lab if r["w"] == w}),
                   "running_text_tokens": runtxt[w], "running_text_folios": sorted({r["folio"] for r in par if r["w"] == w})[:20]}
    out["specific_words"] = spec
    # variant-only examples P->ZB
    ZB = sets(M, psec)[0] | sets(M, psec)[1]
    P = sets(M, psec)[2]
    cvr = (ZB.astype(np.float32) @ A1) > 0
    out["variant_only_examples_P_in_ZB"] = [(types[i], [types[j] for j in np.where(A1[i] * ZB)[0]][:4]) for i in np.where(P & ~ZB & cvr)[0]][:60]
    # controls
    def test_rows(tok, secv, n):
        Mc = build_M(tok)
        o, nl_ = perm_null(Mc, secv, n)
        return {k: pval(o, nl_, k) for k in PRIMARY}
    ctl = {"n_rep": NREP, "n_perm": NCTL}
    zl_tok = [t for p, ts in zip(psec, tokens_by_panel) if p == 0 for t in ts]
    for frac in (0.15, 0.05):
        hits = {k: 0 for k in PRIMARY}
        for _ in range(NREP):
            tok = [list(ts) for ts in tokens_by_panel]
            for pi in np.where(psec == 2)[0]:
                for j in range(len(tok[pi])):
                    if rng.random() < frac:
                        tok[pi][j] = int(rng.choice(zl_tok))
            pv = test_rows(tok, psec, NCTL)
            for k in PRIMARY:
                hits[k] += pv[k] < 0.01
        ctl[f"planted_{int(frac*100)}pct_reject_0.01"] = {k: hits[k] / NREP for k in PRIMARY}
    hits = {k: 0 for k in PRIMARY}
    for _ in range(NREP):
        sv = rng.permutation(psec)
        pv = test_rows(tokens_by_panel, sv, NCTL)
        for k in PRIMARY:
            hits[k] += pv[k] < 0.01
    ctl["negative_shuffled_assignment_reject_0.01"] = {k: hits[k] / NREP for k in PRIMARY}
    out["controls"] = ctl
    json.dump(out, open(OUT, "w"), indent=1, default=str)
    print(json.dumps({"obs": {k: obs[k] for k in obs}, "primary": out["primary"], "token_resplit": out["token_resplit_J_P_ZB"], "controls": ctl,
                      "all_p": {k: round(v["p_ge"], 4) for k, v in out["all"].items()}}, indent=1, default=str))
    print("P&Z", len(out["shared_P_Z"]), "P&B", len(out["shared_P_B"]), "P&O", len(out["shared_P_O"]))


if __name__ == "__main__":
    main()
