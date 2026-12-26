#!/usr/bin/env python3
"""Round 37 shared code: the Voynich fingerprint (prereg scripts37/PREREG37_SIMULATORS.md).

Every metric is an imported function from an earlier round; this module only glues them:
  M1-M6  lib10 (H1, H2, type/token, hapax, word length)
  M7     scripts25/m25.py::zipf_slope
  M8-M9  scripts19/10_doubling.py::dstats with common19.shuffled_wid (10 within-page shuffles)
  M10-11 scripts19/20_lineend.py::slot_enrich
  M12-17 scripts36/367_substitution.py::find_pairs / analyse (qo/o and ch/sh only)
  M18-19 scripts36/common36.py::t1
  M20-23 scripts14/positional/profile.py::profile_stat
  M24    scripts15/world/features.compute + world.rank.dist (round-15b weights, scale, Voynich vector)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, pathlib, importlib.util, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
for sub in ("scripts10", "scripts19", "scripts23", "scripts36", "scripts34", "scripts14", "scripts15b", "scripts25"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L  # noqa: E402
import common19 as C19  # noqa: E402
import common36 as C36  # noqa: E402
import common34 as C34  # noqa: E402
from positional.profile import profile_stat  # noqa: E402
import w15b as W  # noqa: E402
from world import rank as K  # noqa: E402
import m25  # noqa: E402

RES = BASE / "results37"
RES.mkdir(exist_ok=True)
VERSION = "10b"
N_SHUF = 10
SHUF_SEED0 = 371000


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


D19 = _load("doubling19", BASE / "scripts19" / "10_doubling.py")
E19 = _load("lineend19", BASE / "scripts19" / "20_lineend.py")
S36 = _load("subst36", BASE / "scripts36" / "367_substitution.py")
SWAPS2 = {k: S36.SWAPS[k] for k in ("qo/o", "ch/sh")}

R15 = json.load(open(BASE / "results15b" / "ranking.json"))["full"]
S15 = np.array([R15["scale"][f] for f in W.FEATURES])
V15 = K.vec(R15["voynich"])
TAU15 = float(R15["tau"])

METRICS = ["h1", "h2", "ttr", "hapax", "wl_mean", "wl_sd", "zipf",
           "dbl_ratio", "near_ratio", "lf_enriched", "li_enriched",
           "qo_o_share", "ch_sh_share", "qo_o_page", "ch_sh_page", "qo_o_slot_tv", "ch_sh_slot_tv",
           "t1_P1", "t1_L1", "pfirst_once", "lfirst_js", "llast_js", "lf_unit_max"]
LABELS = {"h1": "M1 h1 unit entropy", "h2": "M2 h2 conditional entropy", "ttr": "M3 type/token",
          "hapax": "M4 hapax share", "wl_mean": "M5 word length mean", "wl_sd": "M6 word length sd",
          "zipf": "M7 Zipf slope", "dbl_ratio": "M8 doubling ratio vs page shuffle",
          "near_ratio": "M9 one-glyph twin adjacency ratio", "lf_enriched": "M10 line-final enriched words",
          "li_enriched": "M11 line-initial enriched words", "qo_o_share": "M12 qo/o twin pair share",
          "ch_sh_share": "M13 ch/sh twin pair share", "qo_o_page": "M14 qo/o twins on page (obs/null)",
          "ch_sh_page": "M15 ch/sh twins on page (obs/null)", "qo_o_slot_tv": "M16 qo/o positional asymmetry",
          "ch_sh_slot_tv": "M17 ch/sh positional asymmetry", "t1_P1": "M18 slot constraint P1 (obs/null)",
          "t1_L1": "M19 slot constraint L1 (obs/null)", "pfirst_once": "M20 paragraph-opener once-only share",
          "lfirst_js": "M21 line-first distinctiveness (JS)", "llast_js": "M22 line-last distinctiveness (JS)",
          "lf_unit_max": "M23 line-final word-end class ratio (-m analogue)"}


def voynich():
    return L.load_corpus("voynich_running", version=VERSION)


def nan(x):
    return float("nan") if x is None else float(x)


def fingerprint(tokens, seed=0, battery=True, n_perm_twin=20, n_perm_t1=100):
    """All metrics for one corpus (lib10 token format, units in `u`)."""
    out = {}
    out["h1"], out["h2"] = L.H1(tokens), L.H2(tokens)
    out["ttr"], out["hapax"] = L.type_token_ratio(tokens), L.hapax_share(tokens)
    ln = np.array([len(t["u"]) for t in tokens], float)
    out["wl_mean"], out["wl_sd"] = float(ln.mean()), float(ln.std())
    out["zipf"] = m25.zipf_slope([t["w"] for t in tokens])
    # r19 doubling + near-copy adjacency vs within-page shuffle
    T = C19.Text(tokens)
    T.po = {o: T.pair_ok(o) for o in (1, 2, 3)}
    r, _, _ = D19.dstats(T, T.wid)
    sd, sn = [], []
    for s in range(N_SHUF):
        rs, _, _ = D19.dstats(T, C19.shuffled_wid(T, SHUF_SEED0 + seed * 100 + s))
        sd.append(rs["n_doubles"])
        sn.append(rs["near_adj_rate"])
    out["dbl_obs"], out["near_obs"] = r["n_doubles"], r["near_adj_rate"]
    out["dbl_ratio"] = r["n_doubles"] / np.mean(sd) if np.mean(sd) > 0 else float("nan")
    out["near_ratio"] = r["near_adj_rate"] / np.mean(sn) if np.mean(sn) > 0 else float("nan")
    # r19 line-edge enrichment
    starts, lens, _ = E19.line_struct(T)
    lastm = np.zeros(T.n, bool)
    lastm[starts + lens - 1] = True
    firstm = np.zeros(T.n, bool)
    firstm[starts] = True
    out["lf_enriched"] = E19.slot_enrich(T, lastm, nseeds=2)["n_enriched"]
    out["li_enriched"] = E19.slot_enrich(T, firstm, nseeds=2)["n_enriched"]
    # r36 twins
    pairs = S36.find_pairs(tokens, SWAPS2)
    out["qo_o_share"] = len(pairs["qo/o"][0]) / max(1, pairs["qo/o"][1])
    out["ch_sh_share"] = len(pairs["ch/sh"][0]) / max(1, pairs["ch/sh"][1])
    a = S36.analyse(tokens, SWAPS2, 3700 + seed, n_perm=n_perm_twin)
    for nm, key in (("qo/o", "qo_o"), ("ch/sh", "ch_sh")):
        tp = a.get(nm, {}).get("twins_page")
        out[f"{key}_page"] = nan(tp["ratio"]) if tp and tp.get("ratio") is not None else float("nan")
        pos = a.get(nm, {}).get("position", {})
        out[f"{key}_slot_tv"] = nan(pos["slot_tv"]["obs"]) if "slot_tv" in pos else float("nan")
    # r36 T1 slot constraint (whole corpus)
    t = C36.t1(C36.to_lines(tokens), kind="fl", n_perm=n_perm_t1, seed=3700 + seed)
    for s_ in ("P1", "L1"):
        x = t["slots"][s_]
        out[f"t1_{s_}"] = x["obs"] / x["null_mean"] if x.get("null_mean") else float("nan")
    # r14 positional profile
    p = profile_stat(tokens, table=True)
    out["pfirst_once"] = p.get("all|P_first|once", float("nan"))
    out["lfirst_js"] = p.get("all|L_first_nonpi|js_first", float("nan"))
    out["llast_js"] = p.get("all|L_last|js_last", float("nan"))
    nl, nm_ = p.get("all|L_last|n", 0.0), p.get("all|L_middle|n", 0.0)
    best, best_u = float("nan"), None
    for k, v in p.items():
        if k.startswith("all|L_last|gL:"):
            u = k.split("gL:")[1]
            vm = p.get(f"all|L_middle|gL:{u}", 0.0)
            ratio = ((v * nl + 0.5) / (nl + 1)) / ((vm * nm_ + 0.5) / (nm_ + 1))
            if not (ratio <= best):
                best, best_u = ratio, u
    out["lf_unit_max"], out["lf_unit_max_unit"] = best, best_u
    if battery:
        f = W.F.compute(tokens[:W.FULL_N])["features"]
        out["d15b"] = K.dist(V15, K.vec(f), S15, W.W8)
        out["f15b"] = f
    return out
