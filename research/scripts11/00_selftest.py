#!/usr/bin/env python3
"""Positive controls for the machinery itself (run before trusting any table).
  1. exactness   on a 9-token toy text the kernel's posterior marginals must match brute-
                 force enumeration of every slot assignment
  2. invariance  a letter-substitution cipher on the spellings leaves the model input unchanged
  3. synthetic   a text GENERATED from the model (roles drawn from a known flow, every word
                 type owning exactly one role, words re-used inside paragraphs): the puzzle
                 must recover roles better with more context, and the gain must vanish when
                 the words are shuffled inside paragraphs
-> results11/selftest.json"""
import json, sys, pathlib, itertools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, kernel, metrics, pipeline, structure, templates, runner
from rolecons.paths import RESULTS
from rolecons.slots import K

out = {}
# 1 ---------------------------------------------------------------- exactness
th = templates.own_theta("it_isdt", 0.3)
w = np.array([0, 1, 2, 0, 3, 1, 0, 4, 2], dtype=np.int32)
sent = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1], dtype=np.int32)
us, b = blind.unit_arrays(sent)
lam = structure.lam_for(0.3)
post = np.zeros((5, K))
tot = 0.0
for assign in itertools.product(range(K), repeat=5):
    z = np.array(assign)[w]
    p = structure.token_prob(z, structure.history(z, us, len(lam)), b, th, lam).prod()
    tot += p
    for t in range(5):
        post[t, assign[t]] += p
post /= tot
g = w.copy()
f = kernel.fit(w, 5, us, b, g, 5, rho=0.3, seed=3, theta=th, emit=False, sweeps=60000, burn=2000, init="group")
est = np.array([f["marg"][np.flatnonzero(w == t)[0]] for t in range(5)])
out["exactness_max_abs_error"] = float(np.abs(est - post).max())
print("1. kernel vs enumeration, max |error| =", round(out["exactness_max_abs_error"], 4))
assert out["exactness_max_abs_error"] < 0.02

# 2 ---------------------------------------------------------------- invariance
out["cipher_invariant"] = all(blind.cipher_invariant(blind.read_sents(n, "dev")) for n in ("la_proiel", "it_isdt", "hi_hdtb"))
print("2. cipher invariance:", out["cipher_invariant"])
assert out["cipher_invariant"]

# 3 ---------------------------------------------------------------- synthetic
real = blind.load("it_isdt", "dev")
th0 = templates.own_theta("it_isdt", 0.0)
gold = structure.gold_slots_for_structure(real["slot"])
cnt = np.zeros((real["V"], K))
np.add.at(cnt, (real["w"], gold), 1)
type_slot = cnt.argmax(1)


def synth(seed):
    rng = np.random.default_rng(seed)
    us, b = blind.units(real, "sent")
    n = len(real["w"])
    z = np.zeros(n, dtype=np.int64)
    for i in range(n):
        prev = z[i - 1] if i > us[i] else K
        p = th0["mu"] * th0["Pos"][b[i]] + (1 - th0["mu"]) * th0["A"][prev]
        z[i] = rng.choice(K, p=p / p.sum())
    glob = [np.flatnonzero(type_slot == k) for k in range(K)]
    gw = [np.bincount(real["w"], minlength=real["V"])[g].astype(float) for g in glob]
    wnew = np.zeros(n, dtype=np.int32)
    for p_id in np.unique(real["par"]):
        idx = np.flatnonzero(real["par"] == p_id)
        local = real["w"][idx]
        for k in range(K):
            pos = idx[z[idx] == k]
            if not len(pos):
                continue
            cand = local[type_slot[local] == k]
            if len(cand) and rng.random() < 0.9:
                wnew[pos] = rng.choice(cand, size=len(pos))
            else:
                wnew[pos] = rng.choice(glob[k], size=len(pos), p=gw[k] / gw[k].sum())
    c = dict(real)
    c["w"], c["slot"] = wnew, z.astype(np.int32)
    return c


def job(j):
    seed, cond = j
    c = synth(seed)
    if cond == "shuffled":
        c = blind.shuffle_within(c, 900 + seed)
        us, b = blind.units(c, "sent")
        th = structure.fit_gold(c["slot"].astype(np.int64), us, b, 0.0, blind.NBINS)
    else:
        us, b = blind.units(c, "sent")
        th = th0
    r = {}
    for ctx in blind.CONTEXTS:
        f = pipeline.puzzle(c, us, b, ctx, th, seed)
        r[ctx] = float((f["marg"].argmax(1) == c["slot"]).mean())
    return cond, r


res = runner.pmap(job, list(itertools.product(range(10), ["real", "shuffled"])), workers=4)
out["synthetic"] = {cond: {ctx: metrics.summarize([r[ctx] for c2, r in res if c2 == cond]) for ctx in blind.CONTEXTS} for cond in ("real", "shuffled")}
for cond, v in out["synthetic"].items():
    print("3. synthetic", cond, {k: f"{x['mean']:.3f}±{x['sd']:.3f}" for k, x in v.items()})
s = out["synthetic"]
g = lambda c: (s[c]["par"]["mean"] - s[c]["sent"]["mean"]) / np.sqrt((s[c]["par"]["sd"] ** 2 + s[c]["sent"]["sd"] ** 2) / 2)
out["synthetic_gain_over_sd"] = {"real": float(g("real")), "shuffled": float(g("shuffled"))}
print("   paragraph - sentence gain / sd:", out["synthetic_gain_over_sd"])
json.dump(out, open(RESULTS / "selftest.json", "w"), indent=1)
