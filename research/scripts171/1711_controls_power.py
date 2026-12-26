#!/usr/bin/env python3
"""Round 171, pre-Voynich-numbers stage: reproduction gate, standard controls, planted-step power analysis.
Prereg: scripts171/PREREG171_CURRIER_A_STEP.md.  Output: results171/controls_power171.json
Only the Voynich reproduction gate (Arm 1 Currier B/A pooled vs the published round-126 rows) touches Voynich numbers
before the controls pass; the planted-step source strata are Voynich text with the right-hand words shuffled.
"""
import json
import multiprocessing as mp
import random
import sys
import time
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common171 as C  # noqa: E402
L = C.L

N_SEEDS = 40
LEVELS_P = {"a_A_observed": 0.029, "b_half_B": 0.061, "c_B_size": 0.122, "d_B_step": 0.171}   # bits; from round-126 / reproduction gate
LEVELS_W = {"a_A_observed": 0.0166, "b_half_B": 0.0085, "c_B_size": 0.017, "d_2xB": 0.034}      # W excess (rate)
A_SIZE_INLINE = 8359    # Arm 2 Currier A / Hand 1 certain in-line junctions (token counts only)
G = {}                  # shared strata (fork-inherited)


def strata_arm1():
    inl, brk = C.arm1_junctions()
    S = {}
    for nm, f in (("A", lambda r: r["cu"] == "A"), ("B", lambda r: r["cu"] == "B"),
                  ("B_h2", lambda r: r["hd"] == "2"), ("B_h3", lambda r: r["hd"] == "3"), ("B_h5", lambda r: r["hd"] == "5")):
        S[nm] = ([r for r in inl if f(r)], [r for r in brk if f(r)])
    return S, inl


def strata_arm2():
    voy = L.load_corpus("voynich_running", version="10b")
    inl, brk = C.text_junctions(voy)
    S = {}
    for nm, f in (("A_all", lambda r: r["cu"] == "A"), ("A_h1", lambda r: r["cu"] == "A" and r["hd"] == "1"),
                  ("A_h3", lambda r: r["cu"] == "A" and r["hd"] == "3"), ("B_all", lambda r: r["cu"] == "B"),
                  ("B_h2", lambda r: r["cu"] == "B" and r["hd"] == "2"), ("B_h3", lambda r: r["cu"] == "B" and r["hd"] == "3")):
        S[nm] = ([r for r in inl if f(r)], [r for r in brk if f(r)])
    return S, inl


# ------------------------------------------------------------------ planted-step trials
def _lite_excess(inl, kind, seed, ref):
    """Planted in-line excess (P: MI excess, 30 perms; W: exact) without bootstrap."""
    pen_codes, sec_codes = {}, {}
    for r in inl:
        pen_codes.setdefault(r["pen"], len(pen_codes)); sec_codes.setdefault(r["sec"], len(sec_codes))
    att = C.Att(inl + ref) if kind == "W" else None
    ps = C.PageSet(inl, att, pen_codes, sec_codes)
    if kind == "W":
        return C.w_excess(ps)
    return C.p_obs_test(ps, max(1, len(pen_codes)), max(1, len(sec_codes)), seed, 30)["excess"]


def calibrate(stratum, kind, targets, ref_key):
    inl, brk = G["S"][stratum]
    ref = G["REF"][ref_key]
    pl = C.Planter(ref)
    grid = [0.0, 0.03, 0.06, 0.1, 0.15, 0.2, 0.3, 0.45, 0.65, 0.9, 1.0] if kind == "P" else [0.0, 0.01, 0.02, 0.04, 0.08, 0.15, 0.3]
    means = []
    for q in grid:
        v = []
        for s in range(4):
            rng = random.Random(7000 + s)
            base = C.shuffle_right(inl, rng)
            pr = pl.plant_p(base, q, rng) if kind == "P" else pl.plant_w(base, q, rng)
            v.append(_lite_excess(pr, kind, 7000 + s, ref))
        means.append(float(np.mean(v)))
    mono = np.maximum.accumulate(means)
    out = {}
    for nm, t in targets.items():
        sat = bool(t > mono[-1])
        out[nm] = {"target": t, "q": float(np.interp(t, mono, grid)) if not sat else grid[-1], "saturated": sat}
    return {"grid": grid, "mean_excess_by_q": means, "levels": out}


def trial(args):
    stratum, kind, q, seed, ref_key, level = args
    inl, brk = G["S"][stratum]
    ref = G["REF"][ref_key]
    rng = random.Random(seed)
    bi = C.shuffle_right(inl, rng)
    bb = C.shuffle_right(brk, rng)
    if q > 0:
        pl = C.Planter(ref)
        bi = pl.plant_p(bi, q, rng) if kind == "P" else pl.plant_w(bi, q, rng)
    att = C.Att(bi + ref)
    o = C.analyse(bi, bb, att, seed=seed, n_boot=100, R_obs=99, R_boot=10)
    return {"stratum": stratum, "kind": kind, "q": q, "seed": seed, "level": level, "step_P": o["step_P"], "step_W": o["step_W"],
            "P_in_excess": o["P_inline"]["excess"], "P_brk_p": o["P_break"]["p"], "P_in_p": o["P_inline"]["p"],
            "rule_P": o["rule_step_P"], "rule_W": o["rule_step_W"], "stepP_lo": o["step_P_ci"][0], "stepW_lo": o["step_W_ci"][0]}


# ------------------------------------------------------------------ standard controls (Arm 2 skeleton, poured text)
def control_tokens(name):
    if name == "latin_bede":
        return L.load_corpus("latin_bede")
    if name == "italian_dante":
        return L.load_corpus("italian_dante")
    if name == "encrypted_bede":
        return L.substitution_encrypt(L.load_corpus("latin_bede"), seed=1)[0]
    voy = L.load_corpus("voynich_running", version="10b")
    if name == "timm":
        from sf23.nulls import timm_tokens
        return timm_tokens(voy, 8)
    if name == "shuffled_voynich":
        return L.shuffle_tokens(voy, "within_page", 20261117)
    if name == "latin_line_composed":     # Bede lines kept in order inside a line, lines shuffled within page
        t = L.load_corpus("latin_bede")
        return linecomp(t, 171)
    if name == "dante_line_composed":
        return linecomp(L.load_corpus("italian_dante"), 171)
    raise ValueError(name)


def linecomp(tokens, seed):
    """Keep each pseudo-line's words together, permute the lines within each page (continuity broken at breaks only)."""
    rng = random.Random(seed)
    by_pg = {}
    for i, t in enumerate(tokens):
        by_pg.setdefault(t["pg"], {}).setdefault(t["ln"], []).append(i)
    out = [dict(t) for t in tokens]
    for pg, lines in by_pg.items():
        keys = list(lines)
        order = keys[:]
        rng.shuffle(order)
        pos = [i for k in keys for i in lines[k]]
        src = [i for k in order for i in lines[k]]
        for a, b in zip(pos, src):
            out[a]["w"], out[a]["u"] = tokens[b]["w"], tokens[b]["u"]
    return out


def ctl_job(args):
    name, draw = args
    toks = G["CTL"][name]
    inl, brk = C.text_junctions(toks)
    if draw is None:
        att = C.Att(inl)
        o = C.analyse(inl, brk, att, seed=11, n_boot=100, R_obs=199, R_boot=10)
        return {"name": name, "draw": "full", "o": slim(o)}
    rng = random.Random(1000 + draw)
    pages = sorted({r["page"] for r in inl})
    rng.shuffle(pages)
    cnt = {}
    for r in inl:
        cnt[r["page"]] = cnt.get(r["page"], 0) + 1
    keep, tot = set(), 0
    for p in pages:
        if tot >= A_SIZE_INLINE:
            break
        keep.add(p); tot += cnt[p]
    i2 = [r for r in inl if r["page"] in keep]
    b2 = [r for r in brk if r["page"] in keep]
    att = C.Att(inl)
    o = C.analyse(i2, b2, att, seed=11 + draw, n_boot=100, R_obs=99, R_boot=10)
    return {"name": name, "draw": draw, "o": slim(o)}


def slim(o):
    if o.get("na"):
        return o
    keep = {k: o[k] for k in ("n_inline", "n_break", "step_P", "step_W", "step_P_ci", "step_W_ci", "rule_step_P", "rule_step_W",
                              "half_mean_step_P", "W_inline_excess", "W_break_excess") if k in o}
    for k in ("P_inline", "P_break", "W_inline", "W_break"):
        keep[k] = {kk: o[k][kk] for kk in ("n", "excess", "z", "p") if kk in o[k]}
    return keep


def main():
    t0 = time.time()
    out = {"started": time.strftime("%Y-%m-%d %H:%M:%S")}
    S1, allinl1 = strata_arm1()
    S2, allinl2 = strata_arm2()
    # ---- 1. reproduction gate (published round-126 rows: B Q1..Q5 mean 0.1232, B break -0.048; A in-line mean 0.0246, A break +0.039)
    att1 = C.Att(allinl1)
    rep = {}
    for nm in ("A", "B"):
        rep[nm] = slim(C.analyse(*S1[nm], att1, seed=3, n_boot=0, R_obs=499))
    gate_rep = abs(rep["B"]["P_inline"]["excess"] - 0.1232) < 0.03 and rep["B"]["step_P"] > 0 and abs(rep["A"]["P_inline"]["excess"] - 0.0246) < 0.03 and abs(rep["A"]["P_break"]["excess"] - 0.039) < 0.03
    out["reproduction"] = {"rows": rep, "pass": bool(gate_rep)}
    print("reproduction gate:", gate_rep, flush=True)
    if not gate_rep:
        json.dump(out, open(C.RES / "controls_power171.json", "w"), indent=2)
        raise SystemExit("reproduction gate failed")

    G["S"] = {("arm1", k): v for k, v in S1.items()}
    G["S"].update({("arm2", k): v for k, v in S2.items()})
    G["REF"] = {"arm1": S1["B"][0], "arm2": S2["B_all"][0]}
    ctl_names = ["latin_bede", "italian_dante", "encrypted_bede", "timm", "shuffled_voynich", "latin_line_composed", "dante_line_composed"]
    G["CTL"] = {n: control_tokens(n) for n in ctl_names}
    G["CTL_len"] = {n: len(G["CTL"][n]) for n in ctl_names}

    pool = mp.get_context("fork").Pool(6)

    # ---- 2. controls
    jobs = [(n, None) for n in ctl_names] + [(n, d) for n in ctl_names for d in range(30)]
    ctl = pool.map(ctl_job, jobs, chunksize=1)
    ctl_sum = {}
    for n in ctl_names:
        rows = [r for r in ctl if r["name"] == n]
        full = [r for r in rows if r["draw"] == "full"][0]["o"]
        dr = [r["o"] for r in rows if r["draw"] != "full" and not r["o"].get("na")]
        ctl_sum[n] = {"n_tokens": G["CTL_len"][n], "full": full, "n_draws": len(dr),
                      "frac_rule_step_P": float(np.mean([d["rule_step_P"] for d in dr])) if dr else None,
                      "frac_rule_step_W": float(np.mean([d["rule_step_W"] for d in dr])) if dr else None,
                      "mean_step_P": float(np.mean([d["step_P"] for d in dr])) if dr else None,
                      "sd_step_P": float(np.std([d["step_P"] for d in dr], ddof=1)) if dr else None,
                      "mean_inline_P": float(np.mean([d["P_inline"]["excess"] for d in dr])) if dr else None,
                      "mean_break_P": float(np.mean([d["P_break"]["excess"] for d in dr])) if dr else None,
                      "frac_inline_p_lt_05": float(np.mean([d["P_inline"]["p"] < 0.05 for d in dr])) if dr else None}
        print(n, {k: v for k, v in ctl_sum[n].items() if k != "full"}, flush=True)
    out["controls"] = ctl_sum
    json.dump(out, open(C.RES / "controls_power171.json", "w"), indent=2)

    # ---- 3. planted-step power
    power = {}
    plan = [("arm1", "A"), ("arm2", "A_h1"), ("arm2", "A_h3"), ("arm2", "A_all")]
    for arm, st in plan:
        key = (arm, st)
        cP = calibrate(key, "P", LEVELS_P, arm)
        cW = calibrate(key, "W", LEVELS_W, arm)
        jobs = [(key, "P", 0.0, 500 + s, arm, "null") for s in range(N_SEEDS)]
        for nm, lv in cP["levels"].items():
            jobs += [(key, "P", lv["q"], 600 + s, arm, nm) for s in range(N_SEEDS)]
        for nm, lv in cW["levels"].items():
            jobs += [(key, "W", lv["q"], 700 + s, arm, nm) for s in range(N_SEEDS)]
        res = pool.map(trial, jobs, chunksize=1)
        rec = {"n_inline": len(G["S"][key][0]), "n_break": len(G["S"][key][1]), "calibration_P": cP, "calibration_W": cW, "null": None, "P": {}, "W": {}}
        nul = [r for r in res if r["level"] == "null"]
        rec["null"] = {"n": len(nul), "fp_rate_P": float(np.mean([r["rule_P"] for r in nul])), "fp_rate_W": float(np.mean([r["rule_W"] for r in nul])),
                       "mean_step_P": float(np.mean([r["step_P"] for r in nul])), "sd_step_P": float(np.std([r["step_P"] for r in nul], ddof=1)),
                       "mean_step_W": float(np.mean([r["step_W"] for r in nul]))}
        for kind, cal in (("P", cP), ("W", cW)):
            for nm, lv in cal["levels"].items():
                rr = [r for r in res if r["kind"] == kind and r["level"] == nm]
                rec[kind][nm] = {"target": lv["target"], "q": lv["q"], "saturated": lv["saturated"], "n": len(rr),
                                 "detect_P": float(np.mean([r["rule_P"] for r in rr])), "detect_W": float(np.mean([r["rule_W"] for r in rr])),
                                 "mean_step_P": float(np.mean([r["step_P"] for r in rr])), "mean_step_W": float(np.mean([r["step_W"] for r in rr])),
                                 "mean_inline_P_excess": float(np.mean([r["P_in_excess"] for r in rr]))}
        power[f"{arm}:{st}"] = rec
        print(arm, st, "null", rec["null"], flush=True)
        for nm, v in rec["P"].items():
            print("  P", nm, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in v.items()}, flush=True)
        for nm, v in rec["W"].items():
            print("  W", nm, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in v.items()}, flush=True)
        out["power"] = power
        json.dump(out, open(C.RES / "controls_power171.json", "w"), indent=2)
    out["elapsed_sec"] = round(time.time() - t0, 1)
    json.dump(out, open(C.RES / "controls_power171.json", "w"), indent=2)
    print("done", out["elapsed_sec"], flush=True)


if __name__ == "__main__":
    main()
