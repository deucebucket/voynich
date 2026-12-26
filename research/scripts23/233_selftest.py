"""Machinery checks, run before the controls.  Writes results23/selftest.json.
 1 kernel score == independent numpy formula (P1 and P2)
 2 kernel frame completeness == independent Python matcher
 3 substitution-encrypted Latin gives the identical masked stream and identical scores
 4 planted structure: on text generated from the model, the fit recovers the planted
   roles and the held-out gain beats the within-line shuffle
"""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23 import kernel, reference, sentences, jobs, stats, cell, splits, nulls, roles
from sf23.paths import RESULTS

rng = np.random.default_rng(23)
out = {}
jobs.load_choices(RESULTS / "dev_choices.json")

# 1 score
K, n = 7, 4000
sid = np.sort(rng.integers(0, 500, n)).astype(np.int32)
ss, se, b = sentences.bounds(sid)
r = rng.integers(0, K + 1, n).astype(np.int32)
A = rng.dirichlet(np.ones(K + 1), K + 1); Pos = rng.dirichlet(np.ones(K + 1), 5); pi = rng.dirichlet(np.ones(K + 1))
err = {}
for mode, offs in ((1, reference.SYM), (2, reference.FWD)):
    f = {"K": K, "mode": mode, "A": A, "Pos": Pos, "pi": pi, "mu": 0.37}
    tot = 0.0
    for i in range(n):
        nb = [(i + d, w) for d, w in offs if ss[i] <= i + d < se[i]]
        if nb:
            z = sum(w for _, w in nb)
            p = 0.37 * Pos[b[i], r[i]] + 0.63 * sum(w / z * A[r[j], r[i]] for j, w in nb)
        else:
            p = Pos[b[i], r[i]]
        tot += np.log2(p / pi[r[i]])
    err[f"P{mode}"] = abs(tot / n - kernel.score(f, r, ss, se, b))
out["score_max_abs_error"] = max(err.values())

# 2 frames
T = [[2, 1], [4, 2, 1], [4, 6, 2, 3], [6, 1], [4, 3], [3, 6, 4]]
def py_frames(r, ss, se):
    c = [0, 0, 0, 0]; i = 0
    while i < len(r):
        s = list(r[ss[i]:se[i]]); i = se[i]
        if len(s) < 2:
            continue
        core = 1 in s and 2 in s
        red = [x for x in s if x != 0]
        st = any(red[j:j + len(t)] == t for t in T for j in range(len(red) - len(t) + 1))
        st = st or any(s[p] == 6 and any(1 <= x <= 5 for x in s[:p]) and any(1 <= x <= 5 for x in s[p + 1:])
                       for p in range(1, len(s) - 1))
        c[0] += 1; c[1] += core; c[2] += st; c[3] += core and st
    return c
k = kernel.frames(r, ss, se); c = py_frames(r, ss, se)
out["frames_match"] = bool(k["n_sent"] == c[0] and abs(k["frame"] - c[3] / c[0]) < 1e-12 and abs(k["struct"] - c[2] / c[0]) < 1e-12
                           and abs(k["core"] - c[1] / c[0]) < 1e-12)

# 3 substitution Latin
sub = {}
for U in ("U1", "U2", "U3"):
    a, s = jobs.stream_for("bede", U), jobs.stream_for("bede_sub", U)
    same = bool(np.array_equal(a["u"], s["u"]))
    ra = jobs.run_job(("bede", U, "S1", "R1", 2, "H1", "real", 0)); rs = jobs.run_job(("bede_sub", U, "S1", "R1", 2, "H1", "real", 0))
    sub[U] = {"ids_identical": same, "held_plain": ra["held"], "held_encrypted": rs["held"],
              "frame_plain": ra["frame"], "frame_encrypted": rs["frame"], "stab_plain": ra["stab"], "stab_encrypted": rs["stab"]}
out["substitution_latin"] = sub
out["substitution_behaves_like_latin"] = all(v["ids_identical"] and v["held_plain"] == v["held_encrypted"] for v in sub.values())

# 4 planted structure: a sharp cyclic structure (role k is mostly followed by role k+1),
#   fitted (a) with the planted structure as the reference, (b) with the real pooled R1
#   reference, which is the wrong structure for this text
ref = reference.build("R1", "S1", 8, 2, None)
V = 600
zt = rng.integers(0, 7, V)
by = [np.flatnonzero(zt == k) for k in range(7)]
u, line, page = [], [], []
An = np.full((7, 7), 0.2 / 6)
for k in range(7):
    An[k, (k + 1) % 7] = 0.8
Pn = np.full((5, 7), 1 / 7)
Pn[0] = [0.4, 0.4, 0.04, 0.04, 0.04, 0.04, 0.04]
planted = {"A": np.full((8, 8), 0.1), "Pos": np.full((5, 8), 0.1), "K": 7}
planted["A"][:7, :7] = 0.9 * An; planted["A"][7, :7] = 0.9 / 7; planted["Pos"][:, :7] = 0.9 * Pn
for s in range(4000):
    L, rs = int(rng.integers(4, 12)), []
    for i in range(L):
        bb = 0 if i == 0 else 4 if i == L - 1 else 1 if i == 1 else 3 if i == L - 2 else 2
        if i == 0:
            p = Pn[bb]
        else:
            w = np.array([0.5 ** (d - 1) for d in range(1, min(i, 3) + 1)]); w /= w.sum()
            p = 0.1 * Pn[bb] + 0.9 * sum(w[d - 1] * An[rs[i - d]] for d in range(1, len(w) + 1))
        k = int(rng.choice(7, p=p / p.sum())); rs.append(k)
        m = by[k]; u.append(int(m[min(len(m) - 1, int(rng.zipf(1.6)) - 1)])); line.append(s); page.append(s // 40)
a32 = lambda x: np.asarray(x, np.int32)
st = {"u": a32(u), "line": a32(line), "page": a32(page), "seg": a32([0] * len(u)), "word": a32(range(len(u))),
      "par": a32(line), "gold": a32(zt[u]), "V": V, "n_pages": 100, "meta": {}}
sid = sentences.sent_ids(st, "S1")
out["planted"] = {}
for name, rf in (("planted_reference", planted), ("pooled_R1_reference", ref)):
    real, null = [], []
    for seed in range(10):
        mA, mB = splits.masks(st, "H1", seed)
        real.append(cell.run_pair(st, sid, mA, mB, "R1", 2, rf, seed))
        null.append(cell.run_pair(nulls.shuffle_units(st, "line", seed), sid, mA, mB, "R1", 2, rf, seed))
    g = lambda rows, k: stats.msd([x[k] for x in rows])
    out["planted"][name] = {k: {"real": g(real, k)["mean"], "shuffled": g(null, k)["mean"],
                                "z": stats.z_pooled([x[k] for x in real], [x[k] for x in null])}
                            for k in ("held", "stab", "gold_ari", "gold_acc", "frame")}
pp = out["planted"]["planted_reference"]
out["planted_recovered"] = bool(pp["held"]["z"] >= 3 and pp["gold_ari"]["z"] >= 3 and pp["stab"]["z"] >= 3)
out["all_pass"] = bool(out["score_max_abs_error"] < 1e-9 and out["frames_match"] and out["substitution_behaves_like_latin"]
                       and out["planted_recovered"])
(RESULTS / "selftest.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
