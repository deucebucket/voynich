#!/usr/bin/env python3
"""Round 61 step 4 (PREREG61 section 3): does the text treat f/p as related to d?  One-glyph variants d<->X
(X in k t p f) against a within-page (x paragraph-first-line) gallows-relabel null; planted positive control;
text controls (Bede, Dante, encrypted Bede, Timm fake, token-shuffled Voynich); context profiles (descriptive).
Writes results61/variants.json.  CPU only."""
import collections, json, math, random, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10")); sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L10
from sf23.nulls import timm_tokens

OUT = BASE / "results61"; OUT.mkdir(exist_ok=True)
B = 1000; SEED = 6104; SEED_PLANT = 6105
SPLIT = {"qo": ["q", "o"], "pch": ["p", "ch"], "tch": ["t", "ch"], "fch": ["f", "ch"], "dch": ["d", "ch"], "sch": ["s", "ch"]}
T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)


def voynich():
    toks = L10.load_corpus("voynich_running", version="10b")
    out = []
    for t in toks:
        u = []
        for x in t["u"]: u += SPLIT.get(x, [x])
        t = dict(t); t["u"] = u; t["w"] = "".join(u); out.append(t)
    return out


def pfl_flags(toks):
    lines = collections.defaultdict(bool)
    for t in toks:
        if t.get("pi"): lines[t["ln"]] = True
    return [lines[t["ln"]] for t in toks]


def counts_O(words, D, G):
    """words: list of tuples.  -> type-level O_X and token-weighted O_X"""
    cnt = collections.Counter(words)
    O = {x: 0 for x in G}; Ot = {x: 0 for x in G}
    for w, c in cnt.items():
        for i, u in enumerate(w):
            if u != D: continue
            for x in G:
                w2 = w[:i] + (x,) + w[i + 1:]
                c2 = cnt.get(w2)
                if c2: O[x] += 1; Ot[x] += c + c2
    return O, Ot


class Setup:
    def __init__(self, toks, D, G, pos_strata=False):
        self.D, self.G = D, tuple(G)
        self.words = [tuple(t["u"]) for t in toks]
        pf = pfl_flags(toks)
        slots, keys = [], []
        for ti, (t, w) in enumerate(zip(toks, self.words)):
            for ui, u in enumerate(w):
                if u in self.G:
                    slots.append((ti, ui))
                    k = (t["pg"], pf[ti])
                    if pos_strata: k = k + (0 if ui == 0 else (2 if ui == len(w) - 1 else 1),)
                    keys.append(k)
        self.slots = slots
        self.letters = [self.words[ti][ui] for ti, ui in slots]
        grp = collections.defaultdict(list)
        for s, k in enumerate(keys): grp[k].append(s)
        self.groups = [np.array(v) for v in grp.values() if len(v) > 1]

    def relabel(self, rng):
        lett = list(self.letters)
        for g in self.groups:
            p = rng.permutation(g)
            vals = [self.letters[i] for i in p]
            for i, v in zip(g, vals): lett[i] = v
        words = [list(w) for w in self.words]
        for (ti, ui), v in zip(self.slots, lett): words[ti][ui] = v
        return [tuple(w) for w in words]


def delta(O, E, G):
    f, p, k, t = G
    a = (O[f] + O[p]) / max(1e-9, E[f] + E[p]); b = (O[k] + O[t]) / max(1e-9, E[k] + E[t])
    return math.log(max(a, 1e-9)) - math.log(max(b, 1e-9))


def _null_worker(args):
    setup, seeds = args
    out = []
    for s in seeds:
        w = setup.relabel(np.random.default_rng(s))
        out.append(counts_O(w, setup.D, setup.G))
    return out


def run(toks, D, G, label, B=B, pos_strata=False):
    """G ordered as (f-analogue, p-analogue, k-analogue, t-analogue)."""
    st = Setup(toks, D, G, pos_strata)
    O, Ot = counts_O(st.words, D, G)
    seeds = [SEED * 1000 + i for i in range(B)]
    chunks = [seeds[i::14] for i in range(14)]
    with Pool(14) as p: res = [r for part in p.map(_null_worker, [(st, c) for c in chunks]) for r in part]
    N = {x: np.array([r[0][x] for r in res], float) for x in G}
    Nt = {x: np.array([r[1][x] for r in res], float) for x in G}
    E = {x: N[x].mean() for x in G}; Et = {x: Nt[x].mean() for x in G}
    d_obs = delta(O, E, G); dt_obs = delta(Ot, Et, G)
    d_null = np.array([delta({x: N[x][b] for x in G}, E, G) for b in range(len(res))])
    dt_null = np.array([delta({x: Nt[x][b] for x in G}, Et, G) for b in range(len(res))])
    per = {x: dict(O=int(O[x]), null_mean=float(N[x].mean()), null_sd=float(N[x].std()),
                   z=float((O[x] - N[x].mean()) / (N[x].std() + 1e-12)), ratio=float(O[x] / N[x].mean()) if N[x].mean() else None) for x in G}
    r = dict(label=label, d_unit=D, G_f_p_k_t=list(G), B=len(res), per_letter=per,
             delta=d_obs, delta_null_mean=float(d_null.mean()), delta_null_sd=float(d_null.std()),
             delta_z=float((d_obs - d_null.mean()) / (d_null.std() + 1e-12)),
             p=float((1 + (d_null >= d_obs).sum()) / (len(res) + 1)),
             token_weighted=dict(delta=dt_obs, p=float((1 + (dt_null >= dt_obs).sum()) / (len(res) + 1)),
                                 per_letter={x: dict(O=int(Ot[x]), null_mean=float(Nt[x].mean())) for x in G}))
    log(label, "delta %.3f p %.4f" % (d_obs, r["p"]), {x: per[x]["O"] for x in G})
    return r


def plant(toks):
    rng = random.Random(SEED_PLANT)
    types = sorted({tuple(t["u"]) for t in toks if "d" in t["u"]})
    chosen = set(w for w in types if rng.random() < 0.30)
    out = []
    for t in toks:
        w = tuple(t["u"])
        if w in chosen and rng.random() < 0.30:
            u = list(w); u[u.index("d")] = "p"; t = dict(t, u=u, w="".join(u))
        out.append(t)
    return out


def analogues(toks, vtoks):
    """unit at the same frequency rank as d / f / p / k / t in Voynich"""
    rk = [u for u, _ in collections.Counter(u for t in vtoks for u in t["u"]).most_common()]
    rc = [u for u, _ in collections.Counter(u for t in toks for u in t["u"]).most_common()]
    m = {x: rc[min(rk.index(x), len(rc) - 1)] for x in ("d", "f", "p", "k", "t")}
    return m["d"], (m["f"], m["p"], m["k"], m["t"]), {x: rk.index(x) + 1 for x in m}


def js(p, q):
    keys = set(p) | set(q); P = np.array([p.get(k, 0) for k in keys], float); Q = np.array([q.get(k, 0) for k in keys], float)
    P /= P.sum(); Q /= Q.sum(); Mx = 0.5 * (P + Q)
    kl = lambda a, b: float(np.sum(np.where(a > 0, a * np.log2(np.where(a > 0, a, 1) / np.where(b > 0, b, 1)), 0)))
    return 0.5 * kl(P, Mx) + 0.5 * kl(Q, Mx)


def profiles(toks):
    pf = pfl_flags(toks)
    prof = {x: collections.defaultdict(collections.Counter) for x in "dfpkt"}
    for t, f in zip(toks, pf):
        w = t["u"]
        for i, u in enumerate(w):
            if u not in prof: continue
            prof[u]["pos"][0 if i == 0 else (2 if i == len(w) - 1 else 1) if len(w) > 1 else 3] += 1
            prof[u]["prev"][w[i - 1] if i else "#"] += 1
            prof[u]["next"][w[i + 1] if i + 1 < len(w) else "#"] += 1
            prof[u]["line_initial_word"][bool(t["li"])] += 1
            prof[u]["para_first_line"][bool(f)] += 1
    out = {}
    for x in "fpkt":
        out[x] = {k: round(js(prof[x][k], prof["d"][k]), 4) for k in prof["d"]}
    out["f_vs_k"] = {k: round(js(prof["f"][k], prof["k"][k]), 4) for k in prof["d"]}
    out["p_vs_t"] = {k: round(js(prof["p"][k], prof["t"][k]), 4) for k in prof["d"]}
    out["counts"] = {x: sum(prof[x]["pos"].values()) for x in "dfpkt"}
    out["share_word_initial"] = {x: round(prof[x]["pos"][0] / max(1, sum(prof[x]["pos"].values())), 3) for x in "dfpkt"}
    out["share_para_first_line"] = {x: round(prof[x]["para_first_line"][True] / max(1, sum(prof[x]["para_first_line"].values())), 3) for x in "dfpkt"}
    return out


def main():
    V = voynich()
    G = ("f", "p", "k", "t")
    res = dict(note="PREREG61 section 3. delta = log[(O_f+O_p)/(E_f+E_p)] - log[(O_k+O_t)/(E_k+E_t)], E = null means; one-sided p (f/p excess).")
    res["voynich"] = run(V, "d", G, "voynich")
    res["voynich_position_strata"] = run(V, "d", G, "voynich (strata + unit position)", pos_strata=True)
    res["planted_d_to_p"] = run(plant(V), "d", G, "planted d->p")
    res["planted_pass"] = res["planted_d_to_p"]["p"] < 0.01
    ctrls = {}
    for name in ("latin_bede", "italian_dante"):
        ctrls[name] = L10.load_corpus(name, version="10b")
    ctrls["encrypted_bede"] = L10.substitution_encrypt(ctrls["latin_bede"], seed=1)[0]
    ctrls["timm"] = timm_tokens(V, 8)
    ctrls["shuffled_voynich"] = L10.shuffle_tokens(V, "within_page", 20261117)
    res["controls"] = {}
    for name, toks in ctrls.items():
        if name in ("timm", "shuffled_voynich"): D, GG, rk = "d", G, None
        else: D, GG, rk = analogues(toks, V)
        r = run(toks, D, GG, name); r["voynich_ranks"] = rk
        res["controls"][name] = r
    res["context_js_vs_d"] = profiles(V)
    res["verdict"] = ("related in substitution frames" if res["voynich"]["p"] < 0.05 and res["planted_pass"]
                      else ("uninformative (planted control failed)" if not res["planted_pass"] else "not shown"))
    json.dump(res, open(OUT / "variants.json", "w"), indent=1)
    log("verdict", res["verdict"])


if __name__ == "__main__":
    main()
