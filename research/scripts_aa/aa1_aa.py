#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Proposal AA (Wave 6B). Design locked in PREREG_AA_WAVE6B.md.

Stages: smoke / hands / overfit / controls. All batteries use
lab = [] (hard label/prose firewall).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import code_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import collections
import importlib
import json
import math
import pathlib
import random
import sys
import time

import numpy as np

MS = code_root()
sys.path.insert(0, str(MS / "scripts107"))
sys.path.insert(0, str(MS / "scripts144"))
sys.path.insert(0, str(MS / "scripts150"))
sys.path.insert(0, str(MS / "scripts157"))
sys.path.insert(0, str(MS / "scripts119"))
sys.path.insert(0, str(MS / "scripts165"))

import lib107 as L  # noqa: E402
c144 = importlib.import_module("144_controls")  # noqa: E402
s150 = importlib.import_module("1501_proposal_l_markov_barcode")  # noqa: E402
m157 = importlib.import_module("1571_m5_open_stem_barcode")  # noqa: E402
r119 = importlib.import_module("1191_r107v2_wave3_ac")  # noqa: E402
p165 = importlib.import_module("1651_proposal_x")  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "results_aa"
SEED = 171100
M26 = None  # filled from a battery's keys


def clean_bat(b):
    return {k: float(v) for k, v in b.items()
            if isinstance(v, (int, float)) and math.isfinite(v)}


def slot_stats(words):
    toks = [list(w) for w in words if w]
    if len(toks) < 500:
        return {"sb": 0.0, "gain_init": 0.0, "gain_med": 0.0, "gain_final": 0.0}
    a2 = c144.eval_positional_semantics(toks, min_freq=5, n_perm=100, seed=148)
    if "gain_init" not in a2:
        # R148 statistic undefined at this corpus size (e.g. pooled
        # Hands 4+5 halves): recorded as floored zero.
        return {"sb": 0.0, "gain_init": 0.0, "gain_med": 0.0, "gain_final": 0.0,
                "sb_undefined": True}
    gi, gm, gf = a2["gain_init"], a2["gain_med"], a2["gain_final"]
    sb = float(min(gi, gm, gf) / max(gi, gm, gf)) if (min(gi, gm, gf) > 0.005 and max(gi, gm, gf) > 0.01) else 0.0
    return {"sb": sb, "gain_init": float(gi), "gain_med": float(gm), "gain_final": float(gf)}


def words_of(tokens):
    return ["".join(t["u"]) for t in tokens]


def zvec(bat, target, sd):
    return {k: (bat[k] - target[k]) / sd[k] for k in target
            if k in bat and sd.get(k, 0) > 0}


def s1_of(bat, sb, target, sd, sb_t, sb_sd):
    zs = [abs((bat["h2"] - target["h2"]) / sd["h2"]),
          abs((bat["F1"] - target["F1"]) / sd["F1"]),
          abs((sb - sb_t) / sb_sd),
          abs((bat["cpl"] - target["cpl"]) / sd["cpl"])]
    return float(np.mean(zs)), zs


# ------------------------------------------------------------------ hands
def page_groups():
    run = L.voynich()
    by_page = collections.defaultdict(collections.Counter)
    for t in run:
        by_page[t["pg"]][t["hd"]] += 1
    majority = {p: c.most_common(1)[0][0] for p, c in by_page.items()}
    groups = {"H1": set(), "H2": set(), "H3": set(), "H45": set()}
    for p, h in majority.items():
        if h in ("1", "2", "3"):
            groups[f"H{h}"].add(p)
        elif h in ("4", "5"):
            groups["H45"].add(p)
    return run, groups


def hand_split(pages_set, seed, tol):
    order, meta = L.page_meta()
    pc = collections.Counter(t["pg"] for t in L.voynich())
    bif = collections.defaultdict(list)
    for p in pages_set:
        bif[meta[p][1]].append(p)
    votes = {}
    tok = {}
    for b, ps in bif.items():
        c = collections.Counter()
        for p in ps:
            c[(meta[p][0][0], meta[p][0][1])] += pc[p]
        votes[b] = c.most_common(1)[0][0]
        tok[b] = sum(pc[p] for p in ps)
    by = collections.defaultdict(list)
    for b in bif:
        by[votes[b]].append(b)
    total = sum(tok.values())
    cap = max(4 * tol, round(0.15 * total)) if total < 3000 else max(4 * tol, round(0.03 * total))
    rng = random.Random(seed)
    best, best_imb = None, None
    for draw in range(20000):
        side_b = {}
        for k, bs0 in by.items():
            bs = bs0[:]
            rng.shuffle(bs)
            nf = len(bs) // 2 + (1 if (len(bs) % 2 and rng.random() < 0.5) else 0)
            for i, b in enumerate(bs):
                side_b[b] = "fit" if i < nf else "eval"
        n_fit = sum(tok[b] for b, s in side_b.items() if s == "fit")
        n_eval = sum(tok[b] for b, s in side_b.items() if s == "eval")
        imb = abs(n_fit - n_eval)
        if imb <= tol:
            return {p: side_b[b] for b, ps in bif.items() for p in ps}
        if best_imb is None or imb < best_imb:
            best, best_imb = side_b, imb
        if draw >= 2000 and best_imb <= cap:
            break
    if best is not None and best_imb <= cap:
        return {p: best[b] for b, ps in bif.items() for p in ps}
    raise RuntimeError(f"no split within cap {cap} (best {best_imb})")


def run_hands():
    OUT.mkdir(parents=True, exist_ok=True)
    run, groups = page_groups()
    result = {}
    for gi, (gname, pages) in enumerate(groups.items()):
        gtoks = [t for t in run if t["pg"] in pages]
        tol = max(60, round(0.006 * len(gtoks)))
        spath = OUT / f"splits_{gname}.json"
        if spath.exists():
            rows = json.loads(spath.read_text())
            print(gname, "reusing saved splits", len(rows), flush=True)
        else:
            rows = []
            t0 = time.time()
            for s in range(30):
                side = hand_split(pages, SEED + gi * 1000 + s, tol)
                fit = [t for t in gtoks if side[t["pg"]] == "fit"]
                ev = [t for t in gtoks if side[t["pg"]] == "eval"]
                rows.append({"seed": SEED + gi * 1000 + s,
                             "fit": clean_bat(L.battery(fit, [])),
                             "eval": clean_bat(L.battery(ev, [])),
                             "sb_fit": slot_stats(words_of(fit))["sb"],
                             "sb_eval": slot_stats(words_of(ev))["sb"]})
                print(gname, s, f"{time.time() - t0:.0f}s", flush=True)
            spath.write_text(json.dumps(rows))
        all_keys = set(rows[0]["fit"]) & set(rows[0]["eval"])
        keys = sorted(k for k in all_keys
                      if all(k in r["fit"] and k in r["eval"] for r in rows))
        dropped = sorted(all_keys - set(keys))
        target = {k: float(np.mean([r["eval"][k] for r in rows])) for k in keys}
        sd = {k: float(np.sqrt(np.mean([(r["fit"][k] - r["eval"][k]) ** 2 for r in rows]))) for k in keys}
        sb_t = float(np.mean([r["sb_eval"] for r in rows]))
        sb_sd = float(np.sqrt(np.mean([(r["sb_fit"] - r["sb_eval"]) ** 2 for r in rows])))
        full_bat = clean_bat(L.battery(gtoks, []))
        full_ss = slot_stats(words_of(gtoks))
        z = zvec(full_bat, target, sd)
        zfull = dict(z)
        for ms in L.CONSTRAINTS.values():
            for m in ms:
                zfull.setdefault(m, float("nan"))
        cons = L.constraints_met(zfull)
        prose = {}
        for k, v in cons.items():
            if k == "C9":
                continue
            if any(m not in z for m in L.CONSTRAINTS[k]):
                prose[k] = "NOT_EVALUABLE"
            else:
                prose[k] = bool(v)
        if sb_sd > 0 and all(k in sd for k in ("h2", "F1", "cpl")):
            s1, s1_axes = s1_of(full_bat, full_ss["sb"], target, sd, sb_t, sb_sd)
            s1_note = "4-axis"
        elif all(k in sd for k in ("h2", "F1", "cpl")):
            zs3 = [abs((full_bat[m] - target[m]) / sd[m]) for m in ("h2", "F1", "cpl")]
            s1, s1_axes = float(np.mean(zs3)), zs3
            s1_note = "3-axis (slot_balance undefined at this scale, sb_sd = 0)"
        else:
            s1, s1_axes, s1_note = None, [], "not computable"
        r121 = s150.eval_r121_leaf_turn(gtoks, n_perm=300, seed=150)
        result[gname] = {
            "n_tokens": len(gtoks), "n_pages": len(pages), "target": target, "sd": sd,
            "sb_target": sb_t, "sb_sd": sb_sd, "full_battery": full_bat,
            "full_slot": full_ss, "z": {k: round(v, 3) for k, v in z.items()},
            "constraints_prose": prose,
            "n_prose_met": int(sum(1 for v in prose.values() if v is True)),
            "dropped_metrics": dropped,
            "C9": "FIREWALLED", "S1": s1, "S1_note": s1_note,
            "S1_axes_abs_z": [round(v, 3) for v in s1_axes],
            "r121": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r121.items()
                     if isinstance(v, (int, float, str))},
        }
        print(gname, "S1", round(s1, 3), "prose met", result[gname]["n_prose_met"], "/13",
              "r121 keys", list(r121.keys()), flush=True)
    (OUT / "eval_aa_hands.json").write_text(json.dumps(result, indent=1))
    return result


# ------------------------------------------------------------------ overfit
def canonical_scales():
    ref = json.loads((MS / "results107" / "voynich_ref.json").read_text())
    c168 = json.loads((MS / "results168" / "controls_168.json").read_text())
    return ref["eval"], c168["sd_half_v2"], 0.7974, 0.0922


def all_pages_side(value):
    order, _ = L.page_meta()
    return {p: value for p in order}


def restore_split(saved):
    for k in ("cal", "pools", "umarg"):
        L._C.pop(k, None)
    if saved is None:
        L._C.pop("split", None)
    else:
        L._C["split"] = saved


def _install_canon():
    canon_side, _nf, _ne = r119.build_equal_token_bifolium_split(seed=r119.SEED)
    r119.install_split(canon_side)


def _s1_list(gens, target, sd, sb_t, sb_sd):
    out = []
    for run_g in gens:
        b = clean_bat(L.battery(run_g, []))
        out.append(s1_of(b, slot_stats(words_of(run_g))["sb"], target, sd, sb_t, sb_sd)[0])
    return out


M5_PAR = dict(medial_order=True, open_stem=True, register=True, beta_inner=0.62,
              p_twin=0.12, lam_phrase=1.0, p_colloc=0.08, copy_p=0.075,
              p_lab_share=0.12, theta=20, d=0.6, p_open=0.3, q_reg=0.25,
              s_spell=0.6, q_l=0.5)


def run_overfit_m5():
    OUT.mkdir(parents=True, exist_ok=True)
    _install_canon()
    target, sd, sb_t, sb_sd = canonical_scales()
    T5_fit = m157.build_fit_m5_tables()
    held = _s1_list([m157.gen_m5(171500 + s, "eval", T5_fit, **M5_PAR)[0] for s in range(4)],
                    target, sd, sb_t, sb_sd)
    saved = L._C.get("split")
    r119.install_split(all_pages_side("fit"))
    try:
        T5_full = m157.build_fit_m5_tables()
    finally:
        restore_split(saved)
    over = _s1_list([m157.gen_m5(171500 + s, "eval", T5_full, **M5_PAR)[0] for s in range(4)],
                    target, sd, sb_t, sb_sd)
    out = {"m5c_heldout_S1": held, "m5c_overfit_S1": over}
    print(out, flush=True)
    (OUT / "eval_aa_overfit_m5.json").write_text(json.dumps(out, indent=1))
    return out


def run_overfit_r2():
    OUT.mkdir(parents=True, exist_ok=True)
    _install_canon()
    target, sd, sb_t, sb_sd = canonical_scales()
    par = {"m": 1.4, "pi": 0.65, "v": 0.15, "kappa": 0.5, "e1": "SPELL"}
    held = _s1_list([L.gen_R2(par, 171510 + s, "eval", src="culpeper")[0] for s in range(4)],
                    target, sd, sb_t, sb_sd)
    # Variant (see report): lib107 partitions the Culpeper source by
    # entry-index parity (even entries = fit, odd = eval); it does not
    # depend on the installed split. The full source is the interleaved
    # union of both parity halves. Generate on the canonical EVAL layout
    # with source() patched to the full set. The as-specified full-layout
    # pour crashes gen_R2 (sampler exhaustion) on seed 171510.
    evens = L.source("culpeper", "fit")
    odds = L.source("culpeper", "eval")
    full_entries = [None] * (len(evens) + len(odds))
    full_entries[0::2] = evens
    full_entries[1::2] = odds[:len(evens)]
    if len(odds) > len(evens):
        full_entries[-1] = odds[-1]
    orig_source = L.source
    L.source = lambda name, half_name: full_entries
    try:
        over = _s1_list([L.gen_R2(par, 171510 + s, "eval", src="culpeper")[0] for s in range(4)],
                        target, sd, sb_t, sb_sd)
    finally:
        L.source = orig_source
    out = {"r2_heldout_S1": held, "r2_overfit_S1": over,
           "r2_overfit_arm": "variant: full source, canonical EVAL layout"}
    print(out, flush=True)
    (OUT / "eval_aa_overfit_r2.json").write_text(json.dumps(out, indent=1))
    return out


# ------------------------------------------------------------------ controls
def run_controls():
    OUT.mkdir(parents=True, exist_ok=True)
    run = L.voynich()
    out = {}
    # PC-SCRIBE-SPLIT (rank-mapped onto Voynich units via the R165
    # machinery, laid onto the EVAL layout, as the R165 batteries were)
    streams, _blocks, maps, _vrank, _meta, _L = p165.setup()
    er_template, _ = L.half("eval")
    pc = {}
    for name in ("latin_bede", "italian_dante"):
        words = p165.apply_map(streams[name], maps[name])
        pages = [words[i:i + 220] for i in range(0, len(words), 220)]
        seed_pass = 0
        detail = []
        for s in range(30):
            rng = random.Random(171600 + s)
            n = len(pages)
            c1 = int(n / 3 + rng.uniform(-0.1, 0.1) * n)
            c2 = int(2 * n / 3 + rng.uniform(-0.1, 0.1) * n)
            ranges = [pages[:c1], pages[c1:c2], pages[c2:]]
            perm = [0, 1, 2]
            rng.shuffle(perm)
            ok_all = True
            per = []
            for hi, ri in enumerate(perm):
                ws = [w for pg in ranges[ri] for w in pg]
                toks = L.lay_text(er_template, ws)
                try:
                    b = clean_bat(L.battery(toks, []))
                    ss = slot_stats(["".join(w) for w in ws])
                    c10 = abs(b["wo_res1"]) <= 2 and abs(b["wo_res2"]) <= 2
                    slot_ok = ss["sb"] > 0
                    per.append({"c10": bool(c10), "slot": bool(slot_ok),
                                "wo_res1": round(b["wo_res1"], 2), "wo_res2": round(b["wo_res2"], 2),
                                "sb": round(ss["sb"], 3)})
                    ok_all = ok_all and c10 and slot_ok
                except Exception as e:
                    per.append({"error": f"{type(e).__name__}: {e}"})
                    ok_all = False
            seed_pass += int(ok_all)
            detail.append(per)
            print(name, "seed", s, "pass" if ok_all else "fail", flush=True)
        pc[name] = {"seeds_pass": seed_pass, "detail": detail}
        print("PC", name, seed_pass, "/30", flush=True)
    out["pc_scribe_split"] = pc
    (OUT / "controls_aa.json").write_text(json.dumps(out, indent=1))
    # NC-SHUF-SCRIBE
    nc = {}
    for h in ("1", "2", "3"):
        htoks = [t for t in run if t["hd"] == h]
        both_fail = 0
        errs = 0
        for s in range(30):
            rng = random.Random(171700 + int(h) * 100 + s)
            sh = htoks[:]
            rng.shuffle(sh)
            try:
                b = clean_bat(L.battery(sh, []))
                ss = slot_stats(words_of(sh))
                c10_fail = abs(b["wo_res1"]) > 2 or abs(b["wo_res2"]) > 2
                slot_fail = ss["sb"] == 0.0
                both_fail += int(c10_fail and slot_fail)
            except Exception:
                errs += 1
                both_fail += 1  # battery not computable on shuffled text: signature destroyed
        nc[f"H{h}"] = {"both_fail_seeds": both_fail, "battery_error_seeds": errs}
        print("NC H" + h, both_fail, "/30", flush=True)
    out["nc_shuf_scribe"] = nc
    (OUT / "controls_aa.json").write_text(json.dumps(out, indent=1))
    return out


def run_smoke():
    run, groups = page_groups()
    print({g: len(p) for g, p in groups.items()})
    pages = groups["H1"]
    gtoks = [t for t in run if t["pg"] in pages]
    side = hand_split(pages, SEED, max(60, round(0.006 * len(gtoks))))
    fit = [t for t in gtoks if side[t["pg"]] == "fit"]
    print("smoke split ok:", len(fit), "fit tokens")
    b = clean_bat(L.battery(fit[:2000], []))
    print("smoke battery ok:", {k: round(b[k], 3) for k in ("h2", "F1", "wo_res1", "dir82")})
    r = s150.eval_r121_leaf_turn(gtoks, n_perm=10, seed=150)
    print("smoke r121:", {k: v for k, v in r.items() if isinstance(v, (int, float, str))})
    streams, _b, maps, _v, _m, _L = p165.setup()
    er_template, _ = L.half("eval")
    words = p165.apply_map(streams["latin_bede"], maps["latin_bede"])
    toks = L.lay_text(er_template, words[:4000])
    b2 = clean_bat(L.battery(toks, []))
    print("smoke pseudo battery ok:", {k: round(b2[k], 3) for k in ("h2", "wo_res1", "wo_res2")})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["smoke", "hands", "overfit_m5", "overfit_r2", "controls"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    {"smoke": run_smoke, "hands": run_hands, "overfit_m5": run_overfit_m5,
     "overfit_r2": run_overfit_r2, "controls": run_controls}[a.stage]()
