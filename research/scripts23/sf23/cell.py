"""One run: fit both halves, score each on the other."""
import numpy as np
from . import kernel, roles, stats
from .sentences import bounds, NBINS

PRIOR_FRAC = 0.05
RESTARTS = 1
_R2MAP = np.asarray(roles.r2_to_r1() + [7], dtype=np.int32)
_R1MAP = np.arange(8, dtype=np.int32)


def sweeps_for(u, V):
    return 30 if int((np.bincount(u, minlength=V) >= 2).sum()) > 200 else 16


def run_pair(st, sid, mA, mB, R, mode, ref, seed, restarts=RESTARTS):
    K, V = ref["K"], st["V"]
    to_r1 = _R1MAP if R == "R1" else _R2MAP
    half = []
    for m in (mA, mB):
        ss, se, b = bounds(sid[m])
        half.append({"u": np.ascontiguousarray(st["u"][m]), "ss": ss, "se": se, "b": b, "gold": st["gold"][m]})
    fits = []
    for h, d in enumerate(half):
        n = len(d["u"])
        fits.append(kernel.fit(d["u"], d["ss"], d["se"], d["b"], V, K, mode, ref["A"], ref["Pos"],
                               PRIOR_FRAC * n / (K + 1), PRIOR_FRAC * n / NBINS, sweeps_for(d["u"], V), 2 * seed + h + 1, restarts=restarts))
    acc = {k: [] for k in ("held", "fit", "core", "struct", "frame", "gold_ari", "gold_acc", "rare", "mu", "used")}
    for h in (0, 1):
        f, t = fits[h], half[1 - h]
        r = f["z"][t["u"]]
        acc["held"].append(kernel.score(f, r, t["ss"], t["se"], t["b"]))
        acc["fit"].append(f["fit_gain"])
        fr = kernel.frames(to_r1[r], t["ss"], t["se"])
        for k in ("core", "struct", "frame"):
            acc[k].append(fr[k])
        ok = (r < K) & (t["gold"] >= 0)
        if ok.sum() > 10:
            acc["gold_ari"].append(stats.ari(to_r1[r[ok]], t["gold"][ok]))
            acc["gold_acc"].append(float((to_r1[r[ok]] == t["gold"][ok]).mean()))
        acc["rare"].append(float((r == K).mean()))
        acc["mu"].append(f["mu"])
        acc["used"].append(int(len(set(f["z"][f["z"] < K].tolist()))))
    out = {k: (float(np.mean(v)) if v else None) for k, v in acc.items()}
    out["drop"] = out["fit"] - out["held"]
    both = (fits[0]["z"] < K) & (fits[1]["z"] < K)
    out["n_shared"] = int(both.sum())
    out["stab"] = stats.ari(fits[0]["z"][both], fits[1]["z"][both]) if both.sum() > 1 else None
    out["agree"] = float((fits[0]["z"][both] == fits[1]["z"][both]).mean()) if both.sum() else None
    out["n_units"] = int(len(half[0]["u"]) + len(half[1]["u"]))
    return out
