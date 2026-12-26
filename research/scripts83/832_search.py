#!/usr/bin/env python3
"""Round 83 search (prereg scripts83/PREREG83_SQUEEZE_FINAL_SIGN.md).

Jobs (target, arm, variant, mode, K). Families: (a) 30 random partitions, (b) 30 frequency-balanced,
each at its FIT-best p on the grid; (c) annealing over partition and p (2 restarts x 1200 steps,
from best (b) and best (a)). FIT objective J_fit = J over the seven word-level metrics on the target
FIT half with the widened yardstick of the arm. Held-out (EVAL) word-level metrics for the selected
(a), (b), (c) and the 30 (a) / 30 (b) partitions. Appends to results83/search.jsonl.
Line metrics are computed in 833_lines.py.
"""
import sys, json, pathlib, time, math
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common83 as K  # noqa: E402

C, W7 = K.C, K.W7
TARGET_ARMS = {"voynich": K.ARMS, "pc_IT": ["IT"], "pc_LA": ["LA"], "n1_shuffled": K.ARMS, "n2_timm": K.ARMS}
NRAND, NBAL, STEPS, T0, T1 = 30, 30, 1200, 0.5, 0.005
_W = {}


def setup():
    if "cal" in _W:
        return
    cal = K.jload(K.RES / "calibration.json")
    voy = C.voynich_tokens()
    H = C.halves(voy)
    _W.update(cal=cal, H=H, SK={h: C.Skel(H[h]) for h in H}, src={})


def get_src(arm):
    if arm not in _W["src"]:
        H, cal = _W["H"], _W["cal"]
        words, _ = K.arm_words(arm, cal["voynich"]["fit"]["wl"])
        alpha = cal["arms"][arm]["alpha"]
        assert alpha == K.arm_alpha(words)
        ai = K.ARMS.index(arm)
        _W["src"][arm] = ({h: K.Source(K.lay_words(H[h], words[h]), alpha, tok_seed=8301 + 10 * ai + j)
                           for j, h in enumerate(("fit", "eval"))}, alpha)
    return _W["src"][arm]


def run_job(job):
    target, arm, variant, mode, Kk = job
    setup()
    t0 = time.time()
    cal = _W["cal"]
    src, alpha = get_src(arm)
    na = len(alpha)
    letters = np.arange(na)
    T = cal["targets"][target]["metrics"]
    sd = cal["sd_w"][arm]
    SK = _W["SK"]
    jobseed = 8310 + 1000 * K.ARMS.index(arm) + 100 * VARIANTS_I[variant] + 10 * MODES_I[mode] + Kk
    nev = [0]

    def mets(key, p, h):
        return C.metrics(src[h].squeeze(key, Kk, p, variant, mode), SK[h])

    def jfit(key, pi):
        nev[0] += 1
        m = mets(key, K.PGRID[pi], "fit")
        return K.jdist(K.zvec(m, T["fit"], sd["fit"], W7), W7), m

    def best_p(key):
        best = None
        for pi in range(len(K.PGRID)):
            j, m = jfit(key, pi)
            if best is None or j < best[0]:
                best = (j, pi, m)
        return best

    def heldout(key, pi):
        m = mets(key, K.PGRID[pi], "eval")
        z = K.zvec(m, T["eval"], sd["eval"], W7)
        return {"metrics": m, "z": z, "J7": K.jdist(z, W7)}

    rng = np.random.default_rng(jobseed)
    fams = {}
    freq = src["fit"].letter_tokens.astype(float)
    for fam, n in (("a", NRAND), ("b", NBAL)):
        rows = []
        for i in range(n):
            key = K.random_partition(rng, letters, Kk, na)
            if fam == "b":
                key = C.balance(key, letters, Kk, freq)
            j, pi, m = best_p(key)
            rows.append({"key": key, "pi": pi, "Jfit": j, "fit": m})
        for r in rows:
            r["eval"] = heldout(r["key"], r["pi"])
        fams[fam] = rows

    def anneal(key, pi, seed):
        r = np.random.default_rng(seed)
        cur_j, _ = jfit(key, pi)
        best = (cur_j, key.copy(), pi)
        for s in range(STEPS):
            temp = T0 * (T1 / T0) ** (s / (STEPS - 1))
            k2, p2 = key.copy(), pi
            u = r.random()
            if u < 0.6:
                i = int(r.integers(na))
                if np.sum(k2 == k2[i]) > 1:
                    k2[i] = (k2[i] + 1 + int(r.integers(Kk - 1))) % Kk
                else:
                    continue
            elif u < 0.85:
                i, j = r.choice(na, 2, replace=False)
                if k2[i] == k2[j]:
                    continue
                k2[i], k2[j] = k2[j], k2[i]
            else:
                p2 = pi + (1 if r.random() < 0.5 else -1)
                if p2 < 0 or p2 >= len(K.PGRID):
                    continue
            j2, _ = jfit(k2, p2)
            if j2 <= cur_j or r.random() < math.exp(-(j2 - cur_j) / temp):
                key, pi, cur_j = k2, p2, j2
                if cur_j < best[0]:
                    best = (cur_j, key.copy(), pi)
        return best

    ba = min(fams["a"], key=lambda r: r["Jfit"])
    bb = min(fams["b"], key=lambda r: r["Jfit"])
    c1 = anneal(bb["key"].copy(), bb["pi"], jobseed + 1)
    c2 = anneal(ba["key"].copy(), ba["pi"], jobseed + 2)
    cj, ck, cpi = min((c1, c2), key=lambda x: x[0])
    _, cfit = jfit(ck, cpi)
    out = {"target": target, "arm": arm, "variant": variant, "mode": mode, "K": Kk}
    for nm, r in (("a", ba), ("b", bb)):
        out[nm] = {"key": r["key"].tolist(), "p": K.PGRID[r["pi"]], "Jfit": r["Jfit"], "fit": r["fit"], "eval": r["eval"]}
    out["c"] = {"key": ck.tolist(), "p": K.PGRID[cpi], "Jfit": cj, "fit": cfit, "eval": heldout(ck, cpi),
                "restarts_Jfit": [c1[0], c2[0]]}
    out["null_a_J7"] = [r["eval"]["J7"] for r in fams["a"]]
    out["null_b_J7"] = [r["eval"]["J7"] for r in fams["b"]]
    out["null_a_p"] = [K.PGRID[r["pi"]] for r in fams["a"]]
    out["n_evals"] = nev[0]
    out["seconds"] = time.time() - t0
    return out


VARIANTS_I = {v: i for i, v in enumerate(K.VARIANTS)}
MODES_I = {m: i for i, m in enumerate(K.MODES)}


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def main():
    path = K.RES / "search.jsonl"
    done = set()
    if path.exists():
        for line in open(path):
            r = json.loads(line)
            done.add((r["target"], r["arm"], r["variant"], r["mode"], r["K"]))
    only = sys.argv[1:]  # optional target filter
    jobs = [(t, a, v, m, k) for t, arms in TARGET_ARMS.items() if not only or t in only
            for a in arms for v in K.VARIANTS for m in K.MODES for k in K.KS]
    jobs = [j for j in jobs if j not in done]
    print(f"{len(jobs)} jobs", flush=True)
    t0 = time.time()
    with Pool(3) as pool, open(path, "a") as f:
        for i, r in enumerate(pool.imap_unordered(run_job, jobs)):
            f.write(json.dumps(r, default=conv) + "\n")
            f.flush()
            print(f"[{i + 1}/{len(jobs)} {time.time() - t0:.0f}s] {r['target']} {r['arm']} {r['variant']} {r['mode']} "
                  f"K{r['K']} c: p {r['c']['p']} Jfit {r['c']['Jfit']:.2f} J7eval {r['c']['eval']['J7']:.2f} "
                  f"({r['seconds']:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
