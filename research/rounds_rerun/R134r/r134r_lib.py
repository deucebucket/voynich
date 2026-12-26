"""Round 134r library: the round-134 omnibus statistic with every null draw kept, and the control builders.

`omnibus` repeats scripts134/common134.analyze_omnibus line for line (same rng sequence, same
cell_metrics_vec / studentized_hotelling / block_perm_labels calls) and additionally returns the null
draws.  `selftest()` checks equality with analyze_omnibus.  Nothing else in the statistic is changed.
"""
import collections
import importlib.util
import math
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "rounds_rerun" / "c8_shared"))
sys.path.insert(0, str(REPO / "scripts134"))
import c8  # noqa: E402
import common134 as K134  # noqa: E402

C77 = K134.C77
_spec = importlib.util.spec_from_file_location("pilot134", str(REPO / "scripts134" / "1341_controls_pilot.py"))
P134 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P134)
halves_units = P134.halves_units


def _freq_metrics(toks):
    """The four length-dependent metrics of common77.metrics (hapax, heaps, zipf, top50), lines copied
    verbatim; cell_metrics_vec only reads these four from its windows, so skipping h2 / wlen there
    changes nothing (selftest checks equality with analyze_omnibus)."""
    n = len(toks)
    ws = [t["w"] for t in toks]
    c = collections.Counter(ws)
    out = {}
    out["hapax"] = sum(1 for v in c.values() if v == 1) / len(c)
    seen, v, curve = set(), 0, []
    pts = {int(round(n * k / 10)) for k in range(1, 11)}
    for i, w in enumerate(ws, 1):
        if w not in seen:
            seen.add(w)
            v += 1
        if i in pts:
            curve.append((i, v))
    xs = np.log([a for a, _ in curve])
    ys = np.log([b for _, b in curve])
    out["heaps"] = float(np.polyfit(xs, ys, 1)[0])
    f = np.array(sorted(c.values(), reverse=True), dtype=float)
    r = min(100, len(f))
    out["zipf"] = float(np.polyfit(np.log(np.arange(1, r + 1)), np.log(f[:r]), 1)[0])
    out["top50"] = float(f[:50].sum() / n)
    return out


def cell_metrics_vec(toks, N_eff, d_win, rng, mets, lines=True):
    """common134.cell_metrics_vec with the window metrics restricted to the four it uses."""
    full_m = C77.metrics(toks, lines=lines, f1=True)
    starts = K134.page_starts(toks)
    f_acc = {k: 0.0 for k in K134.FREQ_M}
    f_cnt = {k: 0 for k in K134.FREQ_M}
    for _ in range(d_win):
        win = K134.fast_cell_window(toks, starts, N_eff, rng)
        wm = _freq_metrics(win)
        for k in K134.FREQ_M:
            v = wm.get(k, float("nan"))
            if not (isinstance(v, float) and math.isnan(v)):
                f_acc[k] += v
                f_cnt[k] += 1
    out = np.empty(len(mets), dtype=np.float64)
    for j, name in enumerate(mets):
        if name in K134.FREQ_M:
            out[j] = (f_acc[name] / f_cnt[name]) if f_cnt[name] > 0 else float("nan")
        else:
            out[j] = full_m.get(name, float("nan"))
    return out


def omnibus(units, N, pairs, b=1, R=2000, d_win=6, lines=True, seed=13401, min_neff=250):
    labels = [u["cell"] for u in units]
    ctoks = C77.cells_from_units(units, labels)
    mets = [m for m in C77.ALL_M if lines or m not in C77.LINE_M]
    rng = random.Random(seed + 17 * N + 31 * b)
    u_mat = K134.unit_metrics_table(units, mets, lines=lines)
    global_sd = np.nanstd(u_mat, axis=0, ddof=1)
    global_sd = np.where(np.isfinite(global_sd) & (global_sd > 1e-12), global_sd, 1.0)
    obs_by_pair = {}
    idx_by_lab = collections.defaultdict(list)
    for i, lab in enumerate(labels):
        idx_by_lab[lab].append(i)
    for a, c in pairs:
        neff = min(N, len(ctoks[a]), len(ctoks[c]))
        va = cell_metrics_vec(ctoks[a], neff, d_win, rng, mets, lines=lines)
        vc = cell_metrics_vec(ctoks[c], neff, d_win, rng, mets, lines=lines)
        delta = va - vc
        t_obs = K134.studentized_hotelling(delta, u_mat, idx_by_lab[a], idx_by_lab[c], global_sd)
        obs_by_pair[(a, c)] = (t_obs, delta, neff)
    null_T = {p: [] for p in pairs}
    null_d = {p: [] for p in pairs}
    n_degen = 0
    for _ in range(R):
        labs = C77.block_perm_labels(labels, b, rng)
        pt = C77.cells_from_units(units, labs)
        p_idx = collections.defaultdict(list)
        for i, lab in enumerate(labs):
            p_idx[lab].append(i)
        cache = {}
        for a, c in pairs:
            ta, tc = pt.get(a, []), pt.get(c, [])
            neff = min(N, len(ta), len(tc))
            if neff < min_neff or len(p_idx[a]) < 2 or len(p_idx[c]) < 2:
                n_degen += 1
                continue
            ka, kc = (a, neff), (c, neff)
            if ka not in cache:
                cache[ka] = cell_metrics_vec(ta, neff, d_win, rng, mets, lines=lines)
            if kc not in cache:
                cache[kc] = cell_metrics_vec(tc, neff, d_win, rng, mets, lines=lines)
            delta = cache[ka] - cache[kc]
            t_val = K134.studentized_hotelling(delta, u_mat, p_idx[a], p_idx[c], global_sd)
            if np.isfinite(t_val):
                null_T[(a, c)].append(float(t_val))
                null_d[(a, c)].append(delta)
    out = {}
    for a, c in pairs:
        t_obs, delta_obs, neff = obs_by_pair[(a, c)]
        nt = np.array(null_T[(a, c)], dtype=np.float64)
        if len(nt) >= 30 and np.isfinite(t_obs):
            mu, sd = float(nt.mean()), float(nt.std(ddof=1))
            z = (t_obs - mu) / (sd + 1e-12)
            p = float((1 + np.sum(nt >= t_obs - 1e-12)) / (len(nt) + 1))
        else:
            mu = sd = z = float("nan")
            p = 1.0
        uni = {}
        nd = np.array(null_d[(a, c)]) if null_d[(a, c)] else np.empty((0, len(mets)))
        if len(nd) >= 30:
            dmu, dsd = np.nanmean(nd, axis=0), np.nanstd(nd, axis=0, ddof=1)
            for j, m in enumerate(mets):
                if dsd[j] > 1e-12 and np.isfinite(delta_obs[j]):
                    uni[m] = {"delta": float(delta_obs[j]), "z_perm": float((delta_obs[j] - dmu[j]) / dsd[j])}
        out[f"{a}|{c}"] = {"T": float(t_obs) if np.isfinite(t_obs) else None, "null_mean": mu, "null_sd": sd,
                           "z_M": z, "p_emp": p, "n_null": int(len(nt)), "obs_neff": int(neff),
                           "null_values": [float(x) for x in nt], "univariate": uni,
                           "n_units": {a: len(idx_by_lab[a]), c: len(idx_by_lab[c])},
                           "n_tokens": {a: len(ctoks[a]), c: len(ctoks[c])}}
    return {"N": N, "b": b, "R": R, "seed": seed, "n_degenerate": n_degen, "pairs": out}


def selftest(R=30):
    vu = C77.voynich_units()
    pairs = [("herbal_A", "stars_B"), ("biological_B", "herbal_A")]
    a = K134.analyze_omnibus(vu, 1000, pairs, b=2, R=R, d_win=6, seed=134900)
    m = omnibus(c8.units(c8.load("zl", "glyph", "strip")), 1000, pairs, b=2, R=R, seed=134900)
    ok = True
    for k, v in a["pairs"].items():
        w = m["pairs"][k]
        ok &= abs(v["T_omnibus"] - round(w["T"], 4)) < 1e-9 and abs(v["z_M"] - round(w["z_M"], 4)) < 1e-9 \
            and abs(v["p_emp"] - round(w["p_emp"], 5)) < 1e-12
    return bool(ok), a["pairs"], {k: {kk: m["pairs"][k][kk] for kk in ("T", "z_M", "p_emp")} for k in m["pairs"]}


# ------------------------------------------------------------------ data
_CACHE = {}


def voynich(tid):
    if tid not in _CACHE:
        _CACHE[tid] = c8.load(tid, "glyph", "strip" if tid == "zl" else "drop")
    return _CACHE[tid]


def page_hand():
    if "ph" not in _CACHE:
        _CACHE["ph"] = {t["pg"]: t["hd"] for t in voynich("zl")}
    return _CACHE["ph"]


def config_units(tokens, cfg):
    """Units of a configuration: H2 = hand-2 herbal_B + biological_B units; POOL = all bifolia."""
    if cfg.startswith("H2"):
        us = c8.units(tokens, by_hand=True)
        return [u for u in us if u["hd"] == "2" and u["cell"] in ("herbal_B", "biological_B")]
    return c8.units(tokens)


CONFIGS = {
    "H2": {"N": 1000, "b": 1, "pair": ("herbal_B", "biological_B"), "target_cell": "herbal_B", "target_hd": "2"},
    "POOL-b1": {"N": 5000, "b": 1, "pair": ("herbal_A", "stars_B"), "target_cell": "stars_B", "target_hd": None},
    "POOL-b2": {"N": 5000, "b": 2, "pair": ("herbal_A", "stars_B"), "target_cell": "stars_B", "target_hd": None},
}


def stream_tokens(seed, plant_cell=None, drop_prob=0.0, timm_mode=False):
    us = K134.make_single_table_stream(seed=seed, plant_cell=plant_cell, drop_prob=drop_prob, timm_mode=timm_mode)
    ph = page_hand()
    flat = []
    for u in us:
        for t in u["toks"]:
            t = dict(t)
            t["u"] = tuple(t["u"])
            t["hd"] = ph.get(t["pg"])
            flat.append(t)
    return flat


def target_pages(cfg):
    c = CONFIGS[cfg]
    us = config_units(voynich("zl"), cfg)
    return {t["pg"] for u in us if u["cell"] == c["target_cell"] for t in u["toks"]}


def voc_plant(seed, cfg, share):
    """Vocabulary/form shift: a share of target-cell tokens takes the same-position token of an
    independent single-table stream (its own grille table)."""
    base = stream_tokens(seed)
    other = stream_tokens(seed + 500000)
    assert len(base) == len(other)
    tp = target_pages(cfg)
    rng = random.Random(seed * 7 + 13)
    out = []
    for t, o in zip(base, other):
        if t["pg"] in tp and rng.random() < share:
            t = dict(t, u=o["u"], w=o["w"])
        out.append(t)
    return out


def control_tokens(kind, effect, seed, cfg):
    c = CONFIGS[cfg]
    if kind == "PC-LE":
        return stream_tokens(seed, plant_cell=c["target_cell"], drop_prob=effect)
    if kind == "PC-VOC":
        return voc_plant(seed, cfg, effect)
    if kind == "NC-SINGLE-TABLE":
        return stream_tokens(seed)
    if kind == "NC-TIMM-SKELETON":
        return stream_tokens(seed, timm_mode=True)
    voy = voynich("zl")
    if kind in ("latin_bede", "latin_caesar", "italian_dante", "italian_prose"):
        return c8.language(kind, voy, 13410000 + seed)
    if kind == "latin_encrypted":
        return c8.encrypted(voy, 13410000 + seed)
    if kind == "timm_generated":
        return c8.timm(voy, 8 + seed)
    if kind == "voynich_shuffled":
        return c8.shuffled(voy, 20261117 + seed)
    raise KeyError(kind)


def finite(x):
    return x is not None and isinstance(x, (int, float)) and math.isfinite(x)
