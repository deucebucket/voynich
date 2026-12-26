#!/usr/bin/env python3
"""Round 59 Test B: a page's part count used as a reading key.
Modes per page with key k >= 2: line_fwd (lines 0, k, 2k, ... then 1, 1+k, ...), line_inv (its
inverse), word_fwd (round 49 order_decimate with the page's k), word_inv.  Score: round 49's
Corpus.nwce (= lib10 next_word_cond_entropy, within-page pairs).  G = nwce(original) - nwce(keyed).
Null: shuffled page assignment of the keys.  Controls: planted key scrambles (Bede, Dante,
encrypted Bede x 3 offsets) and five unscrambled corpora.  Output: results59/testB.json
"""
import json
import multiprocessing as mp
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common59 as K  # noqa: E402
sys.path.insert(0, str(K.BASE / "scripts49"))
import common49 as C49  # noqa: E402

MODES = ["line_fwd", "line_inv", "word_fwd", "word_inv"]
N_NULL = 10000
N_NULL_CTRL = 2000
CONST_K = list(range(2, 13))
SEED = 59400
CONTROLS = ["latin_bede", "italian_dante", "encrypted_bede", "timm", "shuffled"]
PLANT = ["latin_bede", "italian_dante", "encrypted_bede"]
OFFSETS = [0, 5000, 10000]


class Keyed:
    def __init__(self, tokens):
        self.co = C49.Corpus(tokens)
        self.names = [tokens[int(p[0])]["pg"] for p in self.co.pages]
        self._cache = {}
        self.base = self.co.nwce()

    def src(self, pi, k, mode):
        key = (pi, k, mode)
        if key in self._cache:
            return self._cache[key]
        p = self.co.pages[pi]
        if k is None or k < 2:
            s = p
        else:
            if mode.startswith("line"):
                ls = self.co.lines[pi]
                s = np.concatenate([np.concatenate(ls[r::k]) for r in range(min(k, len(ls)))])
            else:
                s = np.concatenate([p[r::k] for r in range(min(k, len(p)))])
            if mode.endswith("inv"):
                loc = s - p[0]
                inv = np.empty_like(loc)
                inv[loc] = np.arange(len(loc))
                s = p[0] + inv
        self._cache[key] = s
        return s

    def perm(self, keys, mode):
        return np.concatenate([self.src(i, keys[i], mode) for i in range(len(self.co.pages))])

    def G(self, keys, mode):
        return self.base - self.co.nwce(self.perm(keys, mode))


def keys_for(kd, names, part):
    return [None if not np.isfinite(kd[part][names.index(n)]) else int(kd[part][names.index(n)]) for n in names]


def run_tests(tokens, keyvecs, n_null, seed, parts=None, modes=MODES, const=True):
    kc = Keyed(tokens)
    rng = np.random.default_rng(seed)
    res = {"nwce_original": kc.base, "tests": []}
    parts = parts or list(keyvecs)
    for part in parts:
        keys = keyvecs[part]
        for mode in modes:
            g = kc.G(keys, mode)
            null = np.empty(n_null)
            for r in range(n_null):
                ks = [keys[j] for j in rng.permutation(len(keys))]
                null[r] = kc.G(ks, mode)
            row = {"key": part, "mode": mode, "G": g, "null_mean": float(null.mean()), "null_sd": float(null.std(ddof=1)),
                   "z": float((g - null.mean()) / null.std(ddof=1)) if null.std() > 0 else float("nan"),
                   "p": float((np.sum(null >= g - 1e-12) + 1) / (n_null + 1)),
                   "pages_keyed": int(sum(1 for k in keys if k is not None and k >= 2))}
            if const:
                cg = {k: kc.G([k] * len(keys), mode) for k in CONST_K}
                row["const_G"] = cg
                row["best_const_G"] = max(cg.values())
                row["rank_vs_const"] = int(1 + sum(v > g for v in cg.values()))
            res["tests"].append(row)
    return res, kc


def holm_into(tests):
    p = np.array([t["p"] for t in tests])
    order = np.argsort(p)
    m, run = len(p), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * p[i]))
        tests[i]["p_holm"] = run


def _ctrl_job(args):
    name, keyvecs = args
    toks = K.control_corpus(name)
    res, _ = run_tests(toks, keyvecs, N_NULL_CTRL, SEED + 7, const=False)
    holm_into(res["tests"])
    return name, res


def _plant_job(args):
    name, off, mode, keyvecs = args
    toks = K.control_corpus(name, offset=off)
    kc = Keyed(toks)
    P = kc.perm(keyvecs["leaves"], mode)
    inv = np.empty_like(P)
    inv[P] = np.arange(len(P))
    scr = []
    for j, t in enumerate(toks):
        d = dict(t)
        s = toks[inv[j]]
        d["w"], d["u"] = s["w"], list(s["u"])
        scr.append(d)
    res, _ = run_tests(scr, {"leaves": keyvecs["leaves"]}, N_NULL_CTRL, SEED + 11, modes=[mode], const=False)
    t = res["tests"][0]
    return {"corpus": name, "offset": off, "mode": mode, "G": t["G"], "p": t["p"], "z": t["z"],
            "recovered": bool(t["G"] > 0 and t["p"] < 0.05)}


def _voy_job(args):
    part, keyvecs = args
    toks = K.control_corpus("voynich")
    res, _ = run_tests(toks, keyvecs, N_NULL, SEED + K.PARTS.index(part), parts=[part])
    return res["tests"]


def main():
    tab, _ = K.count_table("primary")
    toks = K.control_corpus("voynich")
    kc = Keyed(toks)
    names = kc.names
    P = K.pages()
    kd = {k: np.array([tab[k][P.index(n)] for n in names]) for k in K.PARTS}
    keyvecs = {k: keys_for(kd, names, k) for k in K.PARTS}
    out = {"modes": MODES, "n_null": N_NULL, "n_pages": len(names), "nwce_original": kc.base}
    # own-shuffle reference
    import lib10 as L
    nd = L.null_dist(L.next_word_cond_entropy, toks, "within_page", n_seeds=30)
    out["own_shuffle_reference"] = nd
    out["nwce_equals_lib10"] = abs(L.next_word_cond_entropy(toks) - kc.base) < 1e-9

    with mp.Pool(8) as pool:
        voy = pool.map(_voy_job, [(p, keyvecs) for p in K.PARTS])
        tests = [t for part in voy for t in part]
        holm_into(tests)
        out["voynich"] = tests
        plant = pool.map(_plant_job, [(n, o, m, keyvecs) for n in PLANT for o in OFFSETS for m in MODES])
        out["positive_planted"] = plant
        out["positive_gate"] = {m: sum(r["recovered"] for r in plant if r["mode"] == m) for m in MODES}
        ctrl = pool.map(_ctrl_job, [(n, keyvecs) for n in CONTROLS])
        out["negative_corpora"] = {n: {"nwce_original": r["nwce_original"],
                                       "min_p_holm": min(t["p_holm"] for t in r["tests"]),
                                       "min_p": min(t["p"] for t in r["tests"]),
                                       "tests": r["tests"]} for n, r in ctrl}
    K.jdump(out, K.RES / "testB.json")
    print("nwce", round(kc.base, 4), "own-shuffle", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in nd.items() if k in ("real", "mean", "sd", "z", "ratio")})
    for t in sorted(tests, key=lambda t: t["p"])[:8]:
        print("  ", t["key"], t["mode"], "G", round(t["G"], 4), "z", round(t["z"], 2), "p", round(t["p"], 4),
              "holm", round(t["p_holm"], 3), "bestconst", round(t["best_const_G"], 4), "rank", t["rank_vs_const"])
    print("PC gate (of 9):", out["positive_gate"])
    for n, r in out["negative_corpora"].items():
        print("neg", n, round(r["min_p"], 4), round(r["min_p_holm"], 3))


if __name__ == "__main__":
    main()
