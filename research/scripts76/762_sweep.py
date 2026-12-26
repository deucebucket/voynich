#!/usr/bin/env python3
"""Round 76 sweep (prereg scripts76/PREREG76_T9_SQUEEZE.md): for every target x source language x
variant x K, (a) 30 random partitions, (b) 30 frequency-balanced partitions, (c) simulated
annealing on the FIT half from the best-FIT (b) and (a) partitions. FIT and held-out metrics,
per-metric z against the target half (Voynich yardstick), joint distance J.
Reads results76/calibration.json. Appends results76/sweep.jsonl (one line per job; resumable).

  nice -n 10 python3 scripts76/762_sweep.py [--procs 3]
"""
import sys, json, math, time, pathlib, argparse, multiprocessing as mp
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common76 as C  # noqa: E402

N_PART = 30
SA_STEPS = 1500
T0, T1 = 0.5, 0.005
LANG = {"latin": "latin_bede", "italian": "italian_dante"}
TARGETS = ["voynich", "pc_caesar9", "n1_shuffled", "n2_timm"]
OUT = C.RES / "sweep.jsonl"
_G = {}


def jobs():
    js = []
    for li, lang in enumerate(LANG):
        for vi, var in enumerate(C.VARIANTS):
            for K in C.KS:
                js.append(("voynich", lang, var, K))
    for t in TARGETS[1:]:
        for K in C.KS:
            js.append((t, "latin", "plain", K))
    return js


def init():
    cal = json.load(open(C.RES / "calibration.json"))
    voy = C.voynich_tokens()
    H = C.halves(voy, cal["split"]["pages"])
    _G["SK"] = {h: C.Skel(H[h]) for h in H}
    _G["cal"] = cal
    _G["src"] = {}


def sources(lang):
    if lang not in _G["src"]:
        th = C.text_halves(LANG[lang])
        alpha = sorted({c for w in th["fit"] + th["eval"] for c in w})
        SK = _G["SK"]
        _G["src"][lang] = ({h: C.Source(th[h], SK[h].n, alpha) for h in SK}, alpha)
    return _G["src"][lang]


def run_job(job):
    tname, lang, var, K = job
    t0 = time.time()
    cal, SK = _G["cal"], _G["SK"]
    tgt = cal["targets"][tname]["metrics"]
    own = cal["targets"][tname]["own_z"]
    sd = cal["sd"]
    src, alpha = sources(lang)
    letters = np.arange(len(alpha))
    freq = src["fit"].letter_tokens.astype(float)
    seed = 7600000 + 10000 * TARGETS.index(tname) + 1000 * list(LANG).index(lang) + 100 * C.VARIANTS.index(var) + K

    def ev(key, h):
        m = C.metrics(src[h].squeeze(key, K, var), SK[h])
        z = C.zvec(m, tgt[h], sd[h])
        return m, z, C.jdist(z)

    def full(key):
        mf, zf, jf = ev(key, "fit")
        me, ze, je = ev(key, "eval")
        return {"key": key.tolist(), "groups": ["".join(c for c, k in zip(alpha, key) if k == g) for g in range(K)],
                "fit": mf, "eval": me, "z_fit": zf, "z_eval": ze, "J_fit": jf, "J_eval": je,
                "matched_eval": {m: bool(C.matched(ze, own, m)) for m in C.METRICS}}

    rec = {"job": list(job), "seed": seed}
    fam = {}
    rng = np.random.default_rng(seed)
    parts_a = [C.random_partition(rng, letters, K, len(alpha)) for _ in range(N_PART)]
    rngb = np.random.default_rng(seed + 50)
    parts_b = [C.balance(C.random_partition(rngb, letters, K, len(alpha)), letters, K, freq) for _ in range(N_PART)]
    for nm, parts in (("a", parts_a), ("b", parts_b)):
        res = [full(k) for k in parts]
        jf = np.array([r["J_fit"] for r in res])
        je = np.array([r["J_eval"] for r in res])
        sel = int(np.argmin(jf))
        fam[nm] = {"J_fit_all": jf.tolist(), "J_eval_all": je.tolist(), "selected": res[sel],
                   "J_eval_median": float(np.median(je)), "J_eval_min": float(je.min()),
                   "z_eval_all": [r["z_eval"] for r in res]}
        fam[nm]["_best_key"] = parts[sel]
    # (c) simulated annealing on FIT
    rngc = np.random.default_rng(seed + 99)
    best_key, best_j, traces = None, math.inf, []
    for start in ("b", "a"):
        key = fam[start]["_best_key"].copy()
        cur = ev(key, "fit")[2]
        bk, bj = key.copy(), cur
        for step in range(SA_STEPS):
            T = T0 * (T1 / T0) ** (step / (SA_STEPS - 1))
            k2 = key.copy()
            if rngc.random() < 0.7:
                i = int(rngc.choice(letters))
                if (k2[letters] == k2[i]).sum() <= 1:
                    continue
                k2[i] = (k2[i] + 1 + rngc.integers(0, K - 1)) % K
            else:
                i, j = rngc.choice(letters, 2, replace=False)
                if k2[i] == k2[j]:
                    continue
                k2[i], k2[j] = k2[j], k2[i]
            jn = ev(k2, "fit")[2]
            if jn < cur or rngc.random() < math.exp(-(jn - cur) / T):
                key, cur = k2, jn
                if cur < bj:
                    bk, bj = key.copy(), cur
        traces.append({"start": start, "J_fit_start": fam[start]["selected"]["J_fit"], "J_fit_best": bj})
        if bj < best_j:
            best_key, best_j = bk, bj
    fam["c"] = {"selected": full(best_key), "restarts": traces}
    for nm in ("a", "b"):
        del fam[nm]["_best_key"]
    rec["families"] = fam
    rec["seconds"] = time.time() - t0
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    done = set()
    if OUT.exists():
        for l in open(OUT):
            done.add(tuple(json.loads(l)["job"]))
    todo = [j for j in jobs() if tuple(j) not in done]
    print(f"{len(todo)} jobs to run", flush=True)
    with mp.Pool(a.procs, initializer=init) as pool:
        for rec in pool.imap_unordered(run_job, todo):
            with open(OUT, "a") as f:
                f.write(json.dumps(rec, default=float) + "\n")
            c = rec["families"]["c"]["selected"]
            print(rec["job"], f"c J_fit {c['J_fit']:.2f} J_eval {c['J_eval']:.2f} ({rec['seconds']:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
