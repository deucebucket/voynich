#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 127 (Round 88b) shared code (prereg scripts127/PREREG127_LINE_START_88B.md, #371).

Corrects Round 72/88 unit carving (splits dch/tch/sch -> d|t|s + ch), selects PFX on FIT
by preregistered LS/MID > 1.5 rule, and adds SPELL-ANY (spelling rule allowed to act on
any non-prefixed line-start word, not only top-10 bare stems).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import importlib.util
import pathlib
import random
import sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts10", "scripts37", "scripts51", "scripts53", "scripts72", "scripts88"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L10  # noqa: E402
if not (BASE / "data10/corpora10b.json").exists():
    L10.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L10.DATA = str(MAIN_REPO / "data10")

_spec88 = importlib.util.spec_from_file_location("l88", str(BASE / "scripts88/880_lib.py"))
L88 = importlib.util.module_from_spec(_spec88)
sys.modules["l88"] = L88
_spec88.loader.exec_module(L88)

RES = BASE / "results88b"
RES.mkdir(exist_ok=True)

SPLIT_DTS = {"dch": ("d", "ch"), "tch": ("t", "ch"), "sch": ("s", "ch")}


def recarve(c, all_positions=False):
    """Split dch/tch/sch into (d|t|s, ch) on first unit (or all positions)."""
    out = []
    for w in c.words:
        if not w:
            out.append(tuple(w))
        elif all_positions:
            nw = []
            for u in w:
                nw.extend(SPLIT_DTS.get(u, (u,)))
            out.append(tuple(nw))
        else:
            if w[0] in SPLIT_DTS:
                out.append(SPLIT_DTS[w[0]] + tuple(w[1:]))
            else:
                out.append(tuple(w))
    return c.copy_with(out)


def select_pfx_on_fit(c_recarved, fit_pages, ratio_thr=1.5, min_ls=15):
    """Preregistered FIT-only prefix selection rule (issue #371):
    first units whose line-start / mid-line rate ratio exceeds 1.5 (with count_LS >= min_ls)."""
    lf = L88.line_filter(c_recarved, fit_pages)
    lines = L88.lines_of(c_recarved, lf)
    LS = [c_recarved.words[ix[0]] for ix in lines if c_recarved.words[ix[0]]]
    MID = [c_recarved.words[i] for ix in lines for i in ix[1:-1] if c_recarved.words[i]]
    n_ls, n_mid = len(LS), len(MID)
    c_ls = collections.Counter(w[0] for w in LS if not L88.has_at(w))
    c_mid = collections.Counter(w[0] for w in MID if not L88.has_at(w))
    table = []
    selected = []
    for u in sorted(set(c_ls) | set(c_mid)):
        r_ls = c_ls[u] / n_ls if n_ls else 0.0
        r_mid = c_mid[u] / n_mid if n_mid else 0.0
        rat = (r_ls / r_mid) if r_mid > 0 else float("inf")
        keep = (c_ls[u] >= min_ls) and (rat > ratio_thr)
        if keep:
            selected.append(u)
        if c_ls[u] >= 5 or c_mid[u] >= 100:
            table.append({
                "unit": u, "n_ls": c_ls[u], "rate_ls": round(r_ls, 4),
                "n_mid": c_mid[u], "rate_mid": round(r_mid, 4),
                "ratio": round(rat, 3) if np.isfinite(rat) else "inf", "selected": keep,
            })
    table.sort(key=lambda r: -(r["ratio"] if isinstance(r["ratio"], float) else 999.0))
    return tuple(sorted(selected)), table


def calibrate_88b(v_rec, fit_pages, pfx):
    """Calibrate SPELL-ANY (acts on ANY non-prefixed word!), SPELL-TOP10, and SET on FIT."""
    base_cal = L88.calibrate(v_rec, fit_pages, pfx=pfx, n_map=10)
    lf = L88.line_filter(v_rec, fit_pages)
    lines = L88.lines_of(v_rec, lf)
    LS = [v_rec.words[ix[0]] for ix in lines]
    MID = [v_rec.words[i] for ix in lines for i in ix[1:-1]]
    N = len(LS)
    mc = L88.ref_counts(LS, MID, pfx, True)
    Mn = sum(mc.values())
    r_u, R_pre, R_code = L88.fit_r(LS, mc, Mn, pfx)
    lc = collections.Counter(LS)
    m = lambda w: mc.get(w, 0.0) / Mn  # noqa: E731

    # Stem-specific prefix map for ALL FIT stems S40 (with excess > 0)
    S40 = L88.stems_lm(mc, Mn, N, pfx)
    smap_all = {}
    used_excess = {u: 0.0 for u in pfx}
    used_nonp_mass = 0.0
    for x in S40:
        exc_u = {u: max(0.0, lc[(u,) + x] - N * m((u,) + x)) for u in pfx}
        tot = sum(exc_u.values())
        if tot <= 0 or m(x) <= 0:
            continue
        pi = min(1.0, tot / (N * m(x)))
        dist = {u: exc_u[u] / tot for u in pfx if exc_u[u] > 0}
        smap_all[x] = {"pi": pi, "dist": dist}
        used_nonp_mass += m(x)
        for u, v in dist.items():
            used_excess[u] += pi * m(x) * v

    # Residual background prefix rate for ALL OTHER non-prefixed words (outside smap_all)
    # Total non-prefixed MID mass:
    m_nonp = sum(c for w, c in mc.items() if not L88.is_p(w, pfx)) / Mn
    rem_nonp = max(1e-6, m_nonp - used_nonp_mass)
    rem_ru = {u: max(0.0, r_u[u] - used_excess[u]) for u in pfx}
    # Conditional probability of prefixing a non-smap non-prefixed word with u
    bg_total = min(0.95, sum(rem_ru.values()) / rem_nonp)
    bg_sum = sum(rem_ru.values())
    bg_dist = ({u: rem_ru[u] / bg_sum for u in pfx if rem_ru[u] > 0} if bg_sum > 0
               else {u: r_u[u] / max(1e-9, sum(r_u.values())) for u in pfx if r_u[u] > 0})

    base_cal["spell_any_map"] = smap_all
    base_cal["spell_any_bg_pi"] = bg_total
    base_cal["spell_any_bg_dist"] = bg_dist
    return base_cal


def spell_any(c, cal, pfx, seed):
    """Spelling rule allowed to act on ANY non-prefixed eligible line-start word."""
    rng = random.Random(seed)
    w = list(c.words)
    smap = cal["spell_any_map"]
    bg_pi = cal["spell_any_bg_pi"]
    bg_us = list(cal["spell_any_bg_dist"])
    bg_ws = [cal["spell_any_bg_dist"][u] for u in bg_us]
    for ix in L88.eligible(c):
        x = w[ix[0]]
        if not x or L88.is_p(x, pfx) or L88.has_at(x):
            continue
        if x in smap:
            if rng.random() < smap[x]["pi"]:
                us = list(smap[x]["dist"])
                u = rng.choices(us, weights=[smap[x]["dist"][k] for k in us])[0]
                w[ix[0]] = (u,) + x
        elif bg_pi > 0 and bg_us and rng.random() < bg_pi:
            u = rng.choices(bg_us, weights=bg_ws)[0]
            w[ix[0]] = (u,) + x
    return c.copy_with(w)


def build_model_88b(kind, v_rec, cal, pfx, seed):
    s = L88.shuffle(v_rec, seed)
    if kind == "SPELL-ANY":
        return spell_any(s, cal, pfx, seed + 1)
    if kind == "SPELL-TOP10":
        return L88.spell(s, cal["spell"], seed + 1)
    if kind == "SET":
        return L88.set_scribe(s, cal["set_V"], cal["set_w"], cal["set_q"], seed + 2)
    raise ValueError(kind)


def brief_score(r):
    s = r["summary"]
    o = r["obs"]
    return {
        "N": o["N"],
        "R_prereg": o["R_prereg"],
        "R_code": o["R_code"],
        "E_z": s["E"]["z"],
        "M2_zS": s["S"]["z"],
        "M3_zCs": s["Cs"]["z"],
        "M4_D": o["D"],
        "M5_B18": o["B18"],
        "C_z": s["C"]["z"],
        "B_z": s["B"]["z"],
        "P_z": s["P"]["z"],
        "phi_ex": s["phi_ex"],
    }


def classify_88b(obs_b, spell_any_dist, set_dist):
    """Preregistered verdict classifier calibrated on blind controls pilot (PREREG127 §4)."""
    if obs_b["E_z"] < 3.0 or obs_b["R_prereg"] < 0.05:
        return "NULL_NO_EXCESS"
    sp_mu, sp_sd = spell_any_dist["M3_zCs"]
    set_mu, set_sd = set_dist["M3_zCs"]
    zcs = obs_b["M3_zCs"]
    D = obs_b["M4_D"]
    b18 = obs_b["M5_B18"]

    in_spell_z = abs(zcs - sp_mu) <= 3.0 * max(sp_sd, 1.0)
    far_above_spell = zcs > sp_mu + 4.0 * max(sp_sd, 1.0)
    near_set = zcs >= set_mu - 2.5 * max(set_sd, 1.0)

    if b18 >= 12 and D <= 0.42 and in_spell_z and zcs < set_mu - 2.0 * max(set_sd, 1.0):
        return "SPELLING_RULE"
    if D >= 0.52 and b18 <= 10 and far_above_spell and near_set:
        return "SELECTED_SET"
    return "HYBRID_INTERMEDIATE"
