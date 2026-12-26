#!/usr/bin/env python3
"""Reference fix for round 72 (review parts69 A). Writes nothing unless --out is given (never under results*/).

Two changes to the published C/B/S/P battery (scripts72/721_conservation.py), everything else unchanged:
 (1) R = sum of the clipped r_u, as the prereg says (PREREG72 line 30); the published fit_model keeps
     R = 1 - one_r (721_conservation.py:138-145), so obs uses R 0.114 (EVAL) while the null injects 0.179.
 (2) Word-wrap / length control: the mid-line reference distribution m is reweighted by unit length so that
     the length distribution of non-P words matches the line-start non-P words (one margin fitted, as the
     first-unit margin already is). Natural line-broken texts fail conservation largely through this kind
     of positional selection (REPORT72 verdict 6); line-start words are ~9% longer than mid-line words.
The same reweighting is refitted inside every null replicate. Prints obs, null mean/sd, z for EVAL.
Run: nice -n 10 python3 review/fixes69/r72_length_matched_conservation.py [n_null]
"""
import os, sys, importlib.util, pathlib, collections, math
os.environ["OMP_NUM_THREADS"] = "1"
WT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("c721", WT / "scripts72" / "721_conservation.py")
M = importlib.util.module_from_spec(spec); sys.modules["c721"] = M; spec.loader.exec_module(M)
import numpy as np


class WCounter(dict):
    def __missing__(self, k):
        return 0.0


def stats_lw(c, pfx, lfilter=None, length_match=True):
    lines = [ix for ix in M.eligible(c) if M._keep(c, ix, lfilter)]
    LS = [c.words[ix[0]] for ix in lines]
    MID = [c.words[i] for ix in lines for i in ix[1:-1]]
    N = len(LS)
    raw = collections.Counter(MID)
    if length_match:
        ls_len = collections.Counter(len(w) for w in LS if not M.is_p(w, pfx))
        md_len = collections.Counter(len(w) for w in MID if not M.is_p(w, pfx))
        nl, nm = sum(ls_len.values()), sum(md_len.values())
        f = {L: (ls_len[L] / nl) / (md_len[L] / nm) if md_len[L] else 1.0 for L in md_len}
        mc = WCounter({w: n * f.get(len(w), 1.0) for w, n in raw.items()})
    else:
        mc = WCounter({w: float(n) for w, n in raw.items()})
    Mn = sum(mc.values())
    R0, r_u = M.fit_model(LS, mc, Mn, pfx)
    Ru = max(sum(r_u.values()), 0.0)            # prereg: R = sum of clipped r_u
    S = M.stems_of(collections.Counter({w: v for w, v in mc.items()}), Mn, N, pfx)
    Sset = set(S)
    m = lambda w: mc[w] / Mn  # noqa: E731
    mPX = {x: sum(m((u,) + x) for u in pfx) for x in S}
    bare, pf, cell = collections.Counter(), collections.Counter(), collections.Counter()
    other_nonp = other_p = 0
    for w in LS:
        if M.is_p(w, pfx):
            x = w[1:]
            if x in Sset:
                pf[x] += 1; cell[(w[0], x)] += 1
            else:
                other_p += 1
        else:
            if w in Sset:
                bare[w] += 1
            else:
                other_nonp += 1
    Of = [bare[x] + pf[x] for x in S]
    Ef = [N * (m(x) + mPX[x] - Ru * mPX[x]) for x in S]
    Oc, Ec = Of + [N - sum(Of)], Ef + [N - sum(Ef)]
    C = M.gstat(Oc, Ec)
    phi = 0.5 * sum(abs(o - e) for o, e in zip(Oc, Ec)) / N
    Op = [pf[x] for x in S] + [other_p]
    Ep = [N * ((1 - Ru) * mPX[x] + Ru * m(x)) for x in S]
    nP = sum(Op)
    Ep = M.rescale(Ep + [nP - sum(Ep)], nP)
    Sg = M.gstat(Op, Ep)
    return {"N": N, "R": Ru, "r_u": r_u, "C": C, "S": Sg, "phi": phi}


def run(n_null, length_match):
    v = M.voynich_corp()
    lf = M.line_filter(v, M.quire_pages(v, "eval"))
    obs = stats_lw(v, M.PFX_V, lf, length_match)
    nulls = []
    for j in range(n_null):
        s = M.shuffle(v, 72000 + j)
        a = M.add_prefix(s, obs["r_u"], 72000 + j + 500000)
        nulls.append(stats_lw(a, M.PFX_V, lf, length_match))
    out = {}
    for k in ("C", "S", "phi"):
        arr = np.array([n[k] for n in nulls])
        out[k] = "obs %.3g null %.3g sd %.3g z %+.1f" % (obs[k], arr.mean(), arr.std(ddof=1), (obs[k] - arr.mean()) / arr.std(ddof=1))
    phi_ex = obs["phi"] - np.mean([n["phi"] for n in nulls])
    print(("length-matched" if length_match else "unmatched"), "EVAL N", obs["N"], "R(sum)", round(obs["R"], 3), out,
          "phi_ex %.3f" % phi_ex)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    run(n, False)
    run(n, True)
