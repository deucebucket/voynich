"""Round 160b shared code: ground-truth glyph-group benchmarks for the six R102 instruments.

Everything that measures reuses round-102 code (`scripts102/lib102.py`, `1025_distinctions.py`,
`1023_pt_modifier.py`, `1024_slips.py`, `1029_behaviour.py`) through imports.  New code here is only
(a) the planting of known distinctions / 1-type allographs into control texts, (b) the preregistered
repairs (B-r Witten-Bell variant model, I2-r permutation call, A2-r permutation call, C-r margin rule),
(c) the per-trial decision rules.  See PREREG160B_R102_INSTRUMENT_CALIBRATION.md.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ["%s" % _v] = "1"
import collections
import importlib
import math
import pathlib
import random
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts102"))
import lib102 as K  # noqa: E402

RES = BASE / "results160b"
SEED = 160200
SUFFIX = "\u00a7"            # planted variant marker (never occurs in any text)

BENCH_REAL = ["latin_bede", "latin_caesar", "italian_dante", "encrypted_bede"]
BENCH_SYN = ["timm"]          # Voynich-like synthetic (Timm-style generator on the Voynich skeleton)
BENCH = BENCH_REAL + BENCH_SYN

_T = {}


def text(name):
    """Control text as R102 unit records (rare units < 20 -> RARE) and its 5 page folds (seed 102)."""
    if name not in _T:
        recs = K.control(name)
        K.rare_map(recs)
        _T[name] = (recs, K.folds(recs))
    return _T[name]


def counts(recs):
    return K.unit_counts(recs)


def letters_in_band(recs, lo, hi, exclude=()):
    c = counts(recs)
    return sorted(u for u, v in c.items() if lo <= v <= hi and u != K.RARE and u not in exclude)


# ------------------------------------------------------------------ plants
def plant_free(recs, x, seed, share=0.5):
    """1-type allograph, free: every occurrence of x becomes x§ with probability `share`."""
    rng = random.Random(seed)
    y = x + SUFFIX
    return [dict(r, u=[(y if rng.random() < share else s) if s == x else s for s in r["u"]]) for r in recs], y


def plant_positional(recs, x):
    """1-type allograph, conditioned on position: word-final x becomes x§ (long/round-s type)."""
    y = x + SUFFIX
    out = []
    for r in recs:
        u = list(r["u"])
        if len(u) > 1 and u[-1] == x:
            u[-1] = y
        out.append(dict(r, u=u))
    return out, y


def plant_pf(recs, x, seed, p_pf=0.5, p_else=0.02):
    """1-type modifier conditioned on the paragraph's first line: x on a paragraph-first line becomes x§ with
    probability p_pf, elsewhere with p_else (the Voynich p/f-on-line-1 situation)."""
    rng = random.Random(seed)
    y = x + SUFFIX
    out = []
    for r in recs:
        pp = p_pf if r["pf"] else p_else
        out.append(dict(r, u=[(y if rng.random() < pp else s) if s == x else s for s in r["u"]]))
    return out, y


def plant_final_modifier(recs, x, seed, p=0.5):
    """1-type modifier conditioned on word-final position (abbreviation-bar type), probability p."""
    rng = random.Random(seed)
    y = x + SUFFIX
    out = []
    for r in recs:
        u = list(r["u"])
        if len(u) > 1 and u[-1] == x and rng.random() < p:
            u[-1] = y
        out.append(dict(r, u=u))
    return out, y


def plant_rare_subset(recs, x, n_var, seed):
    """1-type allograph at rare frequency: n_var random occurrences of common x become x§."""
    rng = random.Random(seed)
    pos = [(i, j) for i, r in enumerate(recs) for j, s in enumerate(r["u"]) if s == x]
    pick = set(rng.sample(pos, min(n_var, len(pos))))
    y = x + SUFFIX
    out = []
    for i, r in enumerate(recs):
        u = r["u"]
        if any((i, j) in pick for j in range(len(u))):
            u = [y if (i, j) in pick else s for j, s in enumerate(u)]
        out.append(dict(r, u=list(u)))
    return out, y


def freq_matched_pair(recs, rng, lo=200, hi=None, factor=2.0, exclude=()):
    """A random pair of distinct real units, the second within `factor` of the first's frequency."""
    c = counts(recs)
    pool = [u for u, v in c.items() if u != K.RARE and v >= lo and (hi is None or v <= hi) and u not in exclude]
    pool.sort()
    for _ in range(5000):
        a = rng.choice(pool)
        cand = [b for b in pool if b != a and c[a] / factor <= c[b] <= c[a] * factor]
        if cand:
            return tuple(sorted((a, rng.choice(cand))))
    raise RuntimeError("no frequency-matched pair")


# ------------------------------------------------------------------ B: I1 held-out code length (orig + repair)
class VariantModelWB(K.VariantModel):
    """B-r repair (preregistered): the same four back-off contexts as R102's VariantModel, but the levels are
    interpolated Witten-Bell style down to a uniform distribution over the class members, instead of
    'first level with >= 5 observations, then add-0.5'.  Removes the fixed add-0.5 overhead on
    (near-)deterministic contexts that R102 named as the reason gate B failed."""

    def logp(self, r):
        lp = 0.0
        for keys, u in self._keys(r):
            c = keys[3][0]
            p = 1.0 / len(self.members[c])
            for lev in (3, 2, 1, 0):
                cnt = self.tab[lev].get(keys[lev])
                if not cnt:
                    continue
                n, t = sum(cnt.values()), len(cnt)
                p = (cnt.get(u, 0) + t * p) / (n + t)
            lp += math.log2(p)
        return lp


def code_length_both(recs, fold_ids, groups):
    """R102 held-out bits/word (identical word model) with the R102 variant model (orig) and with the
    repaired Witten-Bell variant model.  groups=None -> identity (both equal)."""
    cmap, members = K.partition(groups or [])
    tot_o = tot_r = 0.0
    n = 0
    for f in range(K.NFOLD):
        tr = [r for r, k in zip(recs, fold_ids) if k != f]
        te = [r for r, k in zip(recs, fold_ids) if k == f]
        wm = K.WordModel([[cmap.get(u, u) for u in r["u"]] for r in tr])
        vo = K.VariantModel(tr, cmap, members) if groups else None
        vr = VariantModelWB(tr, cmap, members) if groups else None
        for r in te:
            lw = wm.logp([cmap.get(u, u) for u in r["u"]])
            tot_o -= lw + (vo.logp(r) if vo else 0.0)
            tot_r -= lw + (vr.logp(r) if vr else 0.0)
            n += 1
    return tot_o / max(n, 1), tot_r / max(n, 1)


def code_length_hand(recs, hand, groups):
    """Train on the other hands' pages, test on this hand (R102 hand rule); orig and repaired."""
    cmap, members = K.partition(groups or [])
    tr = [r for r in recs if r["hd"] != hand]
    te = [r for r in recs if r["hd"] == hand]
    wm = K.WordModel([[cmap.get(u, u) for u in r["u"]] for r in tr])
    vo = K.VariantModel(tr, cmap, members) if groups else None
    vr = VariantModelWB(tr, cmap, members) if groups else None
    to = tr_ = 0.0
    for r in te:
        lw = wm.logp([cmap.get(u, u) for u in r["u"]])
        to -= lw + (vo.logp(r) if vo else 0.0)
        tr_ -= lw + (vr.logp(r) if vr else 0.0)
    return to / max(len(te), 1), tr_ / max(len(te), 1)


# ------------------------------------------------------------------ A2: behaviour profile distance
B102 = importlib.import_module("1029_behaviour")


def pair_profile_arrays(recs, a, b, use_meta):
    """Per-occurrence context codes for units a and b (left, right, pos, wlen, [hand, section]) + rates."""
    rows, lab = [], []
    for r in recs:
        u = r["u"]
        n = len(u)
        for i, s in enumerate(u):
            if s == a or s == b:
                row = [u[i - 1] if i else "#", u[i + 1] if i < n - 1 else "#", K._pos(i, n), K._wlen(n)]
                if use_meta:
                    row += [str(r.get("hd")), str(r.get("se"))]
                row += [int(r["li"]), int(r["lf"]), int(r["pf"]), int(r["pi"])]
                rows.append(row)
                lab.append(int(s == b))
    nb = 6 if use_meta else 4
    cols = []
    for j in range(nb):
        m = {}
        cols.append(np.array([m.setdefault(x[j], len(m)) for x in rows], np.int64))
    rates = np.array([x[nb:] for x in rows], float)
    return cols, rates, np.array(lab, np.int64)


def _js_counts(c1, c2):
    n1, n2 = c1.sum(), c2.sum()
    if n1 == 0 or n2 == 0:
        return 1.0
    p, q = c1 / n1, c2 / n2
    m = (p + q) / 2
    s1, s2 = p > 0, q > 0
    return float(0.5 * (p[s1] * np.log2(p[s1] / m[s1])).sum() + 0.5 * (q[s2] * np.log2(q[s2] / m[s2])).sum())


def _bern(p, q):
    return _js_counts(np.array([p, 1 - p]), np.array([q, 1 - q]))


def a2_distance(cols, rates, lab):
    """R102 A2 distance between the two label groups: mean over blocks of JS, the four Bernoulli rates
    averaged into one block (identical to 1029_behaviour.dist_matrix for two units)."""
    ds = []
    for c in cols:
        k = c.max() + 1
        ds.append(_js_counts(np.bincount(c[lab == 0], minlength=k).astype(float),
                             np.bincount(c[lab == 1], minlength=k).astype(float)))
    ra, rb = rates[lab == 0].mean(0), rates[lab == 1].mean(0)
    ds.append(float(np.mean([_bern(x, y) for x, y in zip(ra, rb)])))
    return float(np.mean(ds))


def a2r_test(recs, a, b, use_meta, n_null=30, seed=SEED):
    cols, rates, lab = pair_profile_arrays(recs, a, b, use_meta)
    real = a2_distance(cols, rates, lab)
    rng = np.random.default_rng(seed)
    null = [a2_distance(cols, rates, rng.permutation(lab)) for _ in range(n_null)]
    z = K.zsumm(real, null, lower_better=False)
    z["n"] = [int((lab == 0).sum()), int((lab == 1).sum())]
    return z


A2R_RATIO = 2.0


def a2r_call(z):
    return "DISTINCT" if (z["p_norm"] < 0.05 and z["p_emp"] <= 1 / 31 + 1e-9 and z["ratio"] >= A2R_RATIO) else "SAME"


# ------------------------------------------------------------------ I2 (orig + repair)
D102 = importlib.import_module("1025_distinctions")


def i2_trial(inst, recs, freq_of, feats, orig=True, n_null=30, seed=SEED):
    d = K.I2Data(inst, feats)
    real = d.ig_frame()
    rng = np.random.default_rng(seed)
    null = [d.ig_frame(d.shuffle(rng, True)) for _ in range(n_null)]
    z = K.zsumm(real, null, lower_better=False)
    out = dict(ig=real, null=z)
    out["call_r"] = "DISTINCT" if (z["p_norm"] < 0.05 and z["p_emp"] <= 1 / 31 + 1e-9 and real > 0) else "SAME"
    if orig:
        refs = D102.references(recs, freq_of, feats)
        out["distinct_p05"], out["free_p95"] = refs["distinct_p05"], refs["free_p95"]
        out["class_orig"] = ("letter-like" if real > refs["distinct_p05"] else
                             ("allograph-like" if real < refs["free_p95"] else "undecided"))
        out["call_orig"] = "DISTINCT" if out["class_orig"] == "letter-like" else "SAME"
    return out


# ------------------------------------------------------------------ PC-6 (6b feature MI, 6c same-word frames)
P102 = importlib.import_module("1023_pt_modifier")


def modifier_instances(recs, x, y):
    return K.instances(recs, lambda s: x if s in (x, y) else None, lambda s: "mod" if s == y else "plain")


def b6_trial(recs, x, y, feats, n_null=200, seed=SEED):
    """R102 6b on a base x with modifier label y: feature MI given the base vs within-base(+hand) label shuffles.
    orig: Holm over features on the normal p of z (R102); r (repair): Holm over features on the empirical p
    (MI nulls are chi-square-like and right-skewed, so the normal p is anti-conservative)."""
    rep = K.i2_report(modifier_instances(recs, x, y), n_null=n_null, seed=seed, features=feats)
    f = rep["features"]
    largest = max(f, key=lambda k: f[k]["real"])
    h_emp = K.holm({k: v["p_emp"] for k, v in f.items()})
    return dict(largest=largest, mi={k: v["real"] for k, v in f.items()}, z={k: v["z"] for k, v in f.items()},
                null_mean={k: v["null_mean"] for k, v in f.items()}, null_sd={k: v["null_sd"] for k, v in f.items()},
                p_emp={k: v["p_emp"] for k, v in f.items()},
                holm_orig={k: v["holm"] for k, v in f.items()}, holm_r=h_emp,
                sig_orig=sorted(k for k, v in f.items() if v["holm"] < 0.05),
                sig_r=sorted(k for k, v in h_emp.items() if v < 0.05))


BANDS = {"orig": (100, 1000, 2000), "r": (100, 2500, 2500)}   # rare lo, rare hi, common min


def rare_common_pairs(recs, n, seed, band, exclude=()):
    """R102 1023.rare_common_pairs with the band as a parameter (orig band = R102)."""
    lo, hi, cm = BANDS[band]
    c = K.unit_counts(recs)
    rare = sorted(u for u, v in c.items() if lo <= v <= hi and u not in exclude and u != K.RARE)
    com = sorted(u for u, v in c.items() if v >= cm and u not in exclude and u != K.RARE)
    rng = random.Random(seed)
    allp = [(a, b) for a in rare for b in com]
    rng.shuffle(allp)
    return allp[:n], allp[n:]


def c6_null(recs, seed, band, exclude=()):
    pairs, rest = rare_common_pairs(recs, 30, seed, band, exclude)
    vals = [P102.same_word(recs, a, b)["js"] for a, b in pairs]
    return pairs, vals, rest


def c6_trial(recs, bent, straight, null_vals):
    s = P102.same_word(recs, bent, straight)
    if s is None:
        return None
    z = K.zsumm(s["js"], null_vals, lower_better=True)
    return dict(js=s["js"], attested=s["attested_types"], n_bent=s["n_bent"], null=z,
                call="SAME" if z["z"] <= -3 else "DISTINCT")


# ------------------------------------------------------------------ C: slip calls (orig + repair)
S102 = importlib.import_module("1024_slips")
TAU = 0.0                     # R102's calibrated tau (bits), fixed; not re-tuned here


def call_orig(sc):
    return S102.call(sc, TAU)


def call_r(sc):
    """C-r repair: the margin >= 1 bit requirement is dropped (it fails where the one-edit neighbourhood is
    dense, which R102 named as the reason for the low Voynich recall); LR >= tau and attestation kept."""
    if sc["LR"] >= TAU and sc["attested"] > 0:
        return "likely slip"
    if sc["LR"] < 0 or sc["attested"] == 0:
        return "genuine rare sign"
    return "undecided"


def holm(ps):
    return K.holm(ps)
