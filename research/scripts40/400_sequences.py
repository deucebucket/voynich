#!/usr/bin/env python3
"""Round 40 part A (issue #170): key-like margin sequences.  See PREREG40_SEQUENCES_LABELS.md.
    python3 scripts40/400_sequences.py [N_null] [N_rep]      -> results40/sequences.json
"""
import json
import sys

import numpy as np

import common40 as C

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NREP = int(sys.argv[2]) if len(sys.argv) > 2 else 200
OUT = C.BASE / "results40/sequences.json"
rng = np.random.default_rng(40170)


def col(panel, kind="L", sub="0", lo=None, hi=None):
    L = [l for l in C.zl_lines(panel) if l["kind"] == kind and l["sub"] == sub and (lo is None or lo <= l["n"] <= hi)]
    return [(l["n"], C.units(l["words"][0])[0] if l["words"] else "?") for l in L]


def build():
    ring = [w for l in C.zl_lines("f57v") if l["n"] == 3 for w in l["words"]]
    units_ring = [u for w in ring for u in C.units(w)]
    assert len(units_ring) == 72, len(units_ring)
    reps = [units_ring[i * 18:(i + 1) * 18] for i in range(4)]
    seqs = {"R3": reps[1], "F66": [s for _, s in col("f66r", lo=16, hi=49)], "F49": [s for _, s in col("f49v")],
            "F76": [s for _, s in col("f76r")], "F75": [s for _, s in col("f75v", lo=2, hi=11)]}
    shapes = {s["line"]: s["shape"] for s in json.load(open(C.BASE / "results28/f66r_column_shapes.json"))["symbols"]}
    f66s = []
    for n, z in col("f66r", lo=16, hi=49):
        sh = shapes.get(n, "")
        f66s.append(f"{z}[{sh.split(' ', 1)[1]}]" if sh.startswith("gallows") else z)
    return seqs, reps, f66s


def encode(seqs):
    vocab = {}
    for s in seqs.values():
        for x in s:
            vocab.setdefault(x, len(vocab))
    return {k: np.array([vocab[x] for x in s], dtype=np.int16) for k, s in seqs.items()}, vocab


def shuf(a, n):
    return rng.permuted(np.tile(a, (n, 1)), axis=1)


def pair_tests(S, n, names=None):
    """Joint same-composition shuffles; returns per pair obs/null LCS, tau, family max-z."""
    names = names or list(S)
    SH = {k: shuf(S[k], n) for k in names}
    res, zobs, znull = {}, [], []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            obs = C.lcs_len(S[a].tolist(), S[b].tolist())
            nl = C.lcs_many(SH[a], SH[b])
            shared = sorted(set(S[a].tolist()) & set(S[b].tolist()))
            r = {"len": [len(S[a]), len(S[b])], "lcs_obs": obs, "null_mean": float(nl.mean()), "null_sd": float(nl.std(ddof=1)),
                 "p_lcs": float((1 + (nl >= obs).sum()) / (n + 1)), "n_shared_symbols": len(shared)}
            r["z"] = (obs - r["null_mean"]) / r["null_sd"] if r["null_sd"] > 0 else 0.0
            if len(shared) >= 3:
                pa = np.stack([np.argmax(S[a] == s, 0) for s in shared])[None, :, 0] if False else np.array([[int(np.argmax(S[a] == s)) for s in shared]])
                pb = np.array([[int(np.argmax(S[b] == s)) for s in shared]])
                tobs = float(C.tau_many(pa, pb)[0])
                PAn = np.stack([C.first_occ(SH[a], s) for s in shared], 1)
                PBn = np.stack([C.first_occ(SH[b], s) for s in shared], 1)
                tn = C.tau_many(PAn, PBn)
                r.update({"tau_obs": tobs, "tau_null_mean": float(tn.mean()), "tau_null_sd": float(tn.std(ddof=1)),
                          "p_tau": float((1 + (tn >= tobs).sum()) / (n + 1))})
            else:
                r.update({"tau_obs": None, "p_tau": None})
            res[f"{a}-{b}"] = r
            zobs.append(r["z"])
            znull.append((nl - r["null_mean"]) / r["null_sd"] if r["null_sd"] > 0 else np.zeros(n))
    znull = np.array(znull)
    maxz = float(max(zobs))
    fam = float((1 + (znull.max(0) >= maxz).sum()) / (n + 1))
    return res, maxz, fam


def lcs_str(a, b):
    m, n = len(a), len(b)
    T = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            T[i + 1][j + 1] = T[i][j] + 1 if a[i] == b[j] else max(T[i][j + 1], T[i + 1][j])
    out, i, j = [], m, n
    while i and j:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1]); i -= 1; j -= 1
        elif T[i - 1][j] >= T[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return out[::-1]


def C_lcs(a, b):
    return lcs_str(a.tolist(), b.tolist())


def double_ring(R):
    return np.concatenate([R, R])


def lcs_with(R2, s, n):
    obs = C.lcs_len(s.tolist(), R2.tolist())
    nl = C.lcs_many(shuf(s, n), np.tile(R2, (n, 1)))
    return obs, nl


def is_subseq(a, b):
    it = iter(b)
    return all(x in it for x in a)


def a2(S, vocab):
    inv = {v: k for k, v in vocab.items()}
    R = S["R3"]
    R2 = double_ring(R)
    out = {}
    for k in ["F66", "F49", "F76", "F75"]:
        s = S[k]
        coll = []
        for x in s.tolist():
            if x not in coll:
                coll.append(x)
        outside = sorted({inv[x] for x in coll if x not in set(R.tolist())})
        obs, nl = lcs_with(R2, s, n=N)
        out[k] = {"len": len(s), "collapsed_len": len(coll), "collapsed_is_subseq_of_ring": is_subseq(coll, R2.tolist()),
                  "full_is_subseq_of_ring": is_subseq(s.tolist(), R2.tolist()), "symbols_outside_ring": outside,
                  "lcs_obs": obs, "lcs_frac": obs / len(s), "null_mean": float(nl.mean()), "null_sd": float(nl.std(ddof=1)),
                  "p": float((1 + (nl >= obs).sum()) / (N + 1)), "z": float((obs - nl.mean()) / nl.std(ddof=1))}
    return out


# ---------------------------------------------------------------- A3
def page_lines(panel):
    ls = C.zl_lines(panel)
    text = [l for l in ls if l["kind"] == "P" and l["words"]]
    return ls, text


def a3(panel, marker_lo=None, marker_hi=None):
    ls, text = page_lines(panel)
    marks = [l for l in ls if l["kind"] == "L" and l["sub"] == "0" and l["words"] and (marker_lo is None or marker_lo <= l["n"] <= marker_hi)]
    nums = [t["n"] for t in text]
    res = {"panel": panel, "n_markers": len(marks), "n_text_lines": len(text)}
    for which in ("next", "prev"):
        sel = []
        for m in marks:
            cand = [t for t in text if (t["n"] > m["n"] if which == "next" else t["n"] < m["n"])]
            if cand:
                sel.append((m, cand[0] if which == "next" else cand[-1]))
        glyph = [C.units(m["words"][0])[0] if C.units(m["words"][0]) else "?" for m, _ in sel]
        first = [C.units(t["words"][0])[0] for _, t in sel]
        inw = [g in C.units(t["words"][0]) for g, (_, t) in zip(glyph, sel)]
        stat1 = sum(g == f for g, f in zip(glyph, first))
        stat2 = sum(inw)
        para = sum(t["para_start"] for _, t in sel)
        lines_marked = [t["n"] for _, t in sel]
        d = {"k": len(sel), "marked_lines": lines_marked, "markers": glyph, "first_glyph_of_lines": first,
             "first_glyph_match": stat1, "in_first_word": stat2, "paragraph_initial_marked": para}
        # random-lines null
        allf = [C.units(t["words"][0])[0] for t in text]
        allu = [set(C.units(t["words"][0])) for t in text]
        allp = np.array([t["para_start"] for t in text], float)
        k = len(sel)
        s1 = np.zeros(N); s2 = np.zeros(N); s3 = np.zeros(N)
        allf_a = np.array(allf)
        for it in range(N):
            if k > len(text):
                break
            idx = rng.choice(len(text), size=k, replace=False)
            s1[it] = sum(glyph[i] == allf[j] for i, j in enumerate(idx))
            s2[it] = sum(glyph[i] in allu[j] for i, j in enumerate(idx))
            s3[it] = allp[idx].sum()
        d["random_lines"] = {"first_glyph_match": {"mean": float(s1.mean()), "p": float((1 + (s1 >= stat1).sum()) / (N + 1))},
                             "in_first_word": {"mean": float(s2.mean()), "p": float((1 + (s2 >= stat2).sum()) / (N + 1))},
                             "paragraph_initial": {"mean": float(s3.mean()), "p": float((1 + (s3 >= para).sum()) / (N + 1))}}
        # shuffled markers null
        g = np.array(glyph)
        t1 = np.zeros(N); t2 = np.zeros(N)
        su = [set(C.units(t["words"][0])) for _, t in sel]
        fa = np.array(first)
        for it in range(N):
            pg = rng.permutation(g)
            t1[it] = (pg == fa).sum()
            t2[it] = sum(pg[i] in su[i] for i in range(k))
        d["shuffled_markers"] = {"first_glyph_match": {"mean": float(t1.mean()), "p": float((1 + (t1 >= stat1).sum()) / (N + 1))},
                                 "in_first_word": {"mean": float(t2.mean()), "p": float((1 + (t2 >= stat2).sum()) / (N + 1))}}
        # gap regularity: span first-to-last marked line
        if len(set(lines_marked)) >= 4:
            ml = sorted(set(lines_marked))
            gaps = np.diff(ml)
            obs_sd = float(gaps.std())
            pool = [n for n in nums if ml[0] <= n <= ml[-1]]
            kk = len(ml)
            sds = np.zeros(N)
            for it in range(N):
                pick = sorted(rng.choice(pool, size=kk, replace=False))
                sds[it] = np.diff(pick).std()
            d["gap_sd"] = {"obs": obs_sd, "gaps": gaps.tolist(), "null_mean": float(sds.mean()),
                           "p_regular_le": float((1 + (sds <= obs_sd).sum()) / (N + 1))}
        res[which] = d
    return res


# ---------------------------------------------------------------- controls
def planted(lengths, alpha_n=18, keep=0.6, sub=0.1, fixed_start=False):
    seqs = []
    for L in lengths:
        pos = 0 if fixed_start else int(rng.integers(0, alpha_n))
        s = []
        while len(s) < L:
            if rng.random() < keep:
                s.append(pos % alpha_n)
            pos += 1
        s = [int(rng.integers(0, alpha_n)) if rng.random() < sub else x for x in s]
        seqs.append(np.array(s, dtype=np.int16))
    return dict(zip(["R3", "F66", "F49", "F76", "F75"], seqs))


def controls(S, nn):
    lens = [len(S[k]) for k in ["R3", "F66", "F49", "F76", "F75"]]
    pooled = np.concatenate([S[k] for k in S])
    pos_p, pos_fam, neg_p, neg_fam = [], [], [], []
    strong_p, strong_fam, perpair = [], [], {}
    for r in range(NREP):
        res, mz, fam = pair_tests(planted(lens), nn)
        pos_p += [v["p_lcs"] for v in res.values()]
        for k, v in res.items():
            perpair.setdefault(k, []).append(v["p_lcs"])
        pos_fam.append(fam)
        res, mz, fam = pair_tests(planted(lens, keep=0.9, sub=0.05, fixed_start=True), nn)
        strong_p += [v["p_lcs"] for v in res.values()]
        strong_fam.append(fam)
        res, mz, fam = pair_tests({k: rng.choice(pooled, size=l).astype(np.int16) for k, l in zip(["R3", "F66", "F49", "F76", "F75"], lens)}, nn)
        neg_p += [v["p_lcs"] for v in res.values()]
        neg_fam.append(fam)
    pos_p, neg_p, strong_p = np.array(pos_p), np.array(neg_p), np.array(strong_p)
    return {"planted_pair_reject_0.005_by_pair": {k: float((np.array(v) < 0.005).mean()) for k, v in perpair.items()},
            "strong_planted_pair_reject_0.005": float((strong_p < 0.005).mean()), "strong_planted_family_reject_0.05": float((np.array(strong_fam) < 0.05).mean()),
            "n_rep": NREP, "n_null": nn,
            "planted_pair_reject_0.005": float((pos_p < 0.005).mean()), "planted_pair_reject_0.05": float((pos_p < 0.05).mean()),
            "planted_family_reject_0.05": float((np.array(pos_fam) < 0.05).mean()),
            "negative_pair_reject_0.05": float((neg_p < 0.05).mean()), "negative_pair_reject_0.005": float((neg_p < 0.005).mean()),
            "negative_family_reject_0.05": float((np.array(neg_fam) < 0.05).mean())}


def main():
    seqs, reps, f66s = build()
    S, vocab = encode(seqs)
    inv = {v: k for k, v in vocab.items()}
    out = {"sequences": {k: seqs[k] for k in seqs}, "f66_shape_sequence": f66s, "ring3_repeats": reps,
           "ring3_repeat_consistency": [sum(a == b for a, b in zip(reps[i], reps[j])) for i in range(4) for j in range(i + 1, 4)]}
    res, maxz, fam = pair_tests(S, N)
    names = list(S)
    for a_i, a in enumerate(names):
        for b in names[a_i + 1:]:
            res[f"{a}-{b}"]["lcs_example"] = [inv[x] for x in C_lcs(S[a], S[b])]
    out["A1"] = {"pairs": res, "max_z": maxz, "family_p": fam}
    out["A2"] = a2(S, vocab)
    # sensitivity: p-variant of ring, and shape version of f66
    seqs_p = dict(seqs); seqs_p["R3"] = reps[2]
    Sp, _ = encode(seqs_p)
    resp, mzp, famp = pair_tests(Sp, N)
    out["A1_sens_ring_p_variant"] = {"pairs": {k: {"lcs_obs": v["lcs_obs"], "p_lcs": v["p_lcs"]} for k, v in resp.items()}, "family_p": famp}
    seqs_s = dict(seqs); seqs_s["F66"] = f66s
    Ss, _ = encode(seqs_s)
    ress, mzs, fams = pair_tests(Ss, N)
    out["A1_sens_f66_shapes"] = {"pairs": {k: {"lcs_obs": v["lcs_obs"], "p_lcs": v["p_lcs"]} for k, v in ress.items() if "F66" in k}, "family_p": fams}
    out["A3"] = {"F49": a3("f49v"), "F76": a3("f76r"), "F75": a3("f75v", 2, 11)}
    # negative control B: real margin vs main text first 100 glyphs, same page
    nb = {}
    for k, panel in [("F49", "f49v"), ("F76", "f76r"), ("F75", "f75v")]:
        txt = [u for l in C.zl_lines(panel) if l["kind"] == "P" for w in l["words"] for u in C.units(w)][:100]
        vv = dict(vocab)
        for x in txt:
            vv.setdefault(x, len(vv))
        t = np.array([vv[x] for x in txt], dtype=np.int16)
        o = C.lcs_len(S[k].tolist(), t.tolist())
        nl = C.lcs_many(shuf(S[k], N), np.tile(t, (N, 1)))
        nb[k] = {"lcs_obs": o, "null_mean": float(nl.mean()), "p": float((1 + (nl >= o).sum()) / (N + 1))}
    out["negctl_B_margin_vs_text"] = nb
    out["controls"] = controls(S, 2000)
    out["inv"] = {str(v): k for v, k in inv.items()}
    json.dump(out, open(OUT, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print(json.dumps({"A1": {k: (v["lcs_obs"], round(v["null_mean"], 2), v["p_lcs"], v.get("tau_obs"), v.get("p_tau")) for k, v in res.items()},
                      "maxz": maxz, "fam": fam, "A2": out["A2"], "controls": out["controls"], "negB": nb}, indent=1, default=str))


if __name__ == "__main__":
    main()
