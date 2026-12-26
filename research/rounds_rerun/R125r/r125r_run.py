#!/usr/bin/env python3
"""Round 125r: edges vs cores, entropy-calibrated, per edge length, with hand held fixed
(prereg PREREG125R_AB_ENTROPY_CAL_RERUN.md).

    nice -n 10 python3 rounds_rerun/R125r/r125r_run.py --workers 4 [--scale ci --work DIR --out FILE]

`analysis` = scripts125/1251_controls_pilot.calibrated_component_analysis with every null draw kept, the
two label cut-offs as parameters and a stable seed (the original used Python's salted hash for seeds).
"""
import argparse
import collections
import importlib.util
import json
import math
import os
import pathlib
import random
import re
import sys
import time
from multiprocessing import Pool

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "rounds_rerun" / "c8_shared"))
import c8  # noqa: E402
from lib_r10 import nulls as N, results as W, fixhash  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

_spec = importlib.util.spec_from_file_location("pilot125", str(REPO / "scripts125" / "1251_controls_pilot.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
C84, C75, L10 = P.C84, P.C75, P.L

ROUND = "125r"
PREREG = "rounds_rerun/R125r/PREREG125R_AB_ENTROPY_CAL_RERUN.md"
SCALES = {"full": dict(R_voy=2000, R_ctl=1000, n_cal=30, n_gate=30, n_seeds=30, pilot=False),
          "ci": dict(R_voy=50, R_ctl=50, n_cal=4, n_gate=3, n_seeds=3, pilot=True)}
LENGTHS = (1, 2, 3)
SIZES = (0.05, 0.10, 0.25, 0.50)
COMP5 = ("I", "F", "IF", "C", "EC")


# ------------------------------------------------------------------ statistic
def analysis(tokens, n_perm, seed, c_core=1.0 / 3.0, c_edge=3.0, keep=("IF", "C")):
    bc = C84.BlockCounts(tokens, "blk")
    obs = bc.stats(bc.labels)
    ent = {}
    for comp in C84.COMPONENTS:
        h, hmm, K, n = P.entropy_bits(bc.M[comp].sum(axis=0))
        ent[comp] = {"H_plug": h, "H_mm": hmm, "K_obs": K, "N": n}
    rng = random.Random(seed)
    nulls = collections.defaultdict(list)
    base = list(bc.labels)
    for _ in range(n_perm):
        lab = base[:]
        rng.shuffle(lab)
        for k, v in bc.stats(np.array(lab)).items():
            nulls[k].append(v)
    res = {}
    for k in obs:
        if k == "n_shared_cores":
            continue
        ns = C84.null_summary(obs[k], nulls[k])
        ns["p_perm"] = (1 + ns["n_ge"]) / (ns["n_seeds"] + 1) if "n_ge" in ns else 1.0
        ns["p_norm"] = C84.norm_p(ns["z"])
        res[k] = ns
    E = {c: res["js_" + c]["excess"] for c in ("I", "F", "IF", "C", "W")}
    Ecal = {c: E[c] / ent[c]["H_plug"] if ent[c]["H_plug"] > 0 else float("nan") for c in E}
    R_cal = Ecal["IF"] / Ecal["C"] if Ecal["C"] > 0 else float("inf")
    R_raw = E["IF"] / E["C"] if E["C"] > 0 else float("inf")
    hn = C84.holm({k: res["js_" + k]["p_norm"] for k in COMP5})
    hp = C84.holm({k: res["js_" + k]["p_perm"] for k in COMP5})

    def sig(c):
        s = res["js_" + c]
        return (not math.isnan(s["z"])) and s["z"] >= 3.0 and s["p_perm"] < 0.05 and hn[c]["pass"] and hp[c]["pass"]
    dIF, dC = sig("IF"), sig("C")
    out = {"R_cal": R_cal, "R_raw": R_raw, "E": E, "E_cal": Ecal, "H": {c: ent[c]["H_plug"] for c in ent},
           "sig_IF": dIF, "sig_C": dC, "n_blocks": len(bc.blocks), "n_X_blocks": int(bc.labels.sum()),
           "n_tokens": len(tokens),
           "label_orig_cutoffs": label(dIF, dC, R_cal, 1 / 3, 3.0), "label": label(dIF, dC, R_cal, c_core, c_edge),
           "cutoffs": [c_core, c_edge],
           "js": {c: {k: res["js_" + c][k] for k in ("obs", "null_mean", "null_sd", "z", "p_perm") if k in res["js_" + c]}
                  for c in COMP5 + ("W",)}}
    out["null_values"] = {c: [float(x) for x in nulls["js_" + c]] for c in keep}
    out["observed"] = {c: float(obs["js_" + c]) for c in keep}
    return out


def label(dIF, dC, r, c_core, c_edge):
    if dIF and (not dC or r >= c_edge):
        return "EDGE"
    if dC and (not dIF or r <= c_core):
        return "CORE"
    if dIF and dC:
        return "BOTH"
    return "NONE"


def selftest():
    voy = base_voynich("zl")
    dec, _, _ = P.make_r74_dec_for_L([t["u"] for t in voy], 2)
    td = C84.decorate(voy, dec)
    a = P.calibrated_component_analysis(td, n_perm=50, seed=777)
    b = analysis(td, 50, 777)
    ok = abs(a["R_cal"] - b["R_cal"]) < 1e-12 and a["label_cal"] == b["label_orig_cutoffs"] and \
        all(abs(a["js_" + c]["z"] - b["js"][c]["z"]) < 1e-12 for c in COMP5)
    return bool(ok), a["R_cal"], b["R_cal"]


# ------------------------------------------------------------------ data
_C = {}


def base_voynich(tid):
    """A/B running tokens in the round-75 pair format (u, blk, side, fit, se, hd, pg)."""
    if tid not in _C:
        carving = "glyph" if c8.T.alphabet_of(tid) == "eva" else "raw"
        toks = [t for t in c8.load(tid, carving, "strip" if tid == "zl" else "drop") if t["cu"] in ("A", "B")]
        rank = c8.page_rank()   # lib10 page order (f86v3 before f86v4 etc.), stable within a page
        toks = sorted(toks, key=lambda t: rank.get(t["pg"], 10 ** 6))
        out = [{"u": t["u"], "pg": t["pg"], "ln": t["ln"], "li": bool(t["li"]), "lf": bool(t["lf"]),
                "brk": bool(t.get("brk")), "blk": t["blk"], "side": t["cu"], "se": t["se"], "hd": t["hd"]}
               for t in toks]
        fit, _ = C75.split_blocks(out)
        _C[tid] = C75.set_fit(out, fit)
    return _C[tid]


def decs_for(tid):
    key = ("decs", tid)
    if key not in _C:
        words = [t["u"] for t in base_voynich(tid)]
        _C[key] = {L: P.make_r74_dec_for_L(words, L) for L in LENGTHS}
    return _C[key]


STRATA = {
    "S1_pooled": lambda t: t["side"],
    "S2_herbal": lambda t: t["side"] if t["se"] == "herbal" else None,
    "S3_hand1_herbal_vs_pharma": lambda t: ({"herbal": "A", "pharmaceutical": "B"}.get(t["se"]) if t["hd"] == "1" else None),
    "S4_hand2_herbal_vs_bio": lambda t: ({"herbal": "A", "biological": "B"}.get(t["se"]) if t["hd"] == "2" else None),
    "S5_hand3_stars_A_vs_B": lambda t: (t["side"] if (t["hd"] == "3" and t["se"] == "stars") else None),
    "S6_herbalB_hand2_vs_3_5": lambda t: (("A" if t["hd"] == "2" else "B" if t["hd"] in ("3", "5") else None)
                                          if (t["se"] == "herbal" and t["side"] == "B") else None),
}
ROLE = {"S1_pooled": "primary", "S2_herbal": "primary", "S3_hand1_herbal_vs_pharma": "secondary",
        "S4_hand2_herbal_vs_bio": "secondary", "S5_hand3_stars_A_vs_B": "descriptive",
        "S6_herbalB_hand2_vs_3_5": "descriptive"}


def stratum_tokens(tid, name):
    f = STRATA[name]
    out, sides = [], collections.defaultdict(set)
    for t in base_voynich(tid):
        s = f(t)
        if s is None:
            continue
        out.append(dict(t, side=s))
        sides[t["blk"]].add(s)
    mixed = sorted(b for b, v in sides.items() if len(v) > 1)
    if mixed:   # a block holding both sides is split into one block per side (reported)
        out = [dict(t, blk=t["blk"] + "|" + t["side"]) if t["blk"] in mixed else t for t in out]
    return out, mixed


def text_words(name, offset, n):
    ws = [w for line in L10.load_full_text(name) for w in line["w"] if re.fullmatch(r"[a-z]+", w)]
    if offset + n > len(ws):
        ws = ws + ws
    return ws[offset:offset + n]


# ------------------------------------------------------------------ planted controls (original plants)
def planted(kind, s, size=None):
    voy = base_voynich("zl")
    vd = C84.decorate(voy, C84.dec74)
    if kind == "NC-BB":
        B = [t for t in vd if t["side"] == "B"]
        return P.halves(B, 8520 + s)
    A = [t for t in vd if t["side"] == "A"]
    Ah = P.halves(A, 7520 + s)
    inv_c = sorted({u for t in A for u in t["C"]} - set(C84.I74) - set(C84.F74))
    if kind == "NC-AA":
        return Ah
    phi = 0.5 if size is None else size
    rng = random.Random(fixhash.stable_seed("pcb-size", s, size))
    out = []
    for t in Ah:
        if t["side"] != "B":
            out.append(dict(t))
            continue
        i2, f2 = C84.plant_edges(t["I"], t["F"])
        if size is not None and rng.random() >= size:
            i2, f2 = t["I"], t["F"]
        c2 = C84.plant_core(t["C"], inv_c, phi=phi, salt=f"pc84|{s}")
        if kind == "PC-E":
            u = C84.assemble(i2, t["C"], f2)
        elif kind == "PC-C":
            u = C84.assemble(t["I"], c2, t["F"])
        else:
            u = C84.assemble(i2, c2, f2)
        out.append(dict(t, u=u))
    return out


def language_ctl(kind, s):
    voy = base_voynich("zl")
    nA = sum(t["side"] == "A" for t in voy)
    nB = len(voy) - nA
    off = 300 * s
    blocks = sorted({t["blk"] for t in voy})
    random.Random(84 + s).shuffle(blocks)
    pos = collections.defaultdict(list)
    for k, t in enumerate(voy):
        pos[t["blk"]].append(k)

    def lay(stream):
        words = [None] * len(voy)
        p = 0
        for b in blocks:
            for k in pos[b]:
                words[k] = stream[p]
                p += 1
        return [dict(t, u=tuple(w)) for t, w in zip(voy, words)]
    decLat, decIt = C84.make_decL(C84.LATIN_END), C84.make_decL(C84.ITALIAN_END)
    src = {"NC-L-latin_bede": "latin_bede", "NC-L-latin_caesar": "latin_caesar",
           "NC-L-italian_dante": "italian_dante", "NC-L-italian_prose": "italian_prose"}
    if kind in src:
        name = src[kind]
        return C84.decorate(lay(text_words(name, off, len(voy))), decIt if name.startswith("italian") else decLat)
    if kind == "NC-L-latin_encrypted":
        ws = text_words("latin_bede", off, len(voy))
        key = C84.substitution_key({ch for w in ws for ch in w}, seed=1)
        return C84.decorate(lay(["".join(key[ch] for ch in w) for w in ws]), decLat)
    base = lay(text_words("latin_bede", off, len(voy)))
    bedeA = text_words("latin_bede", off, nA)
    bedeB = text_words("latin_bede", 30000 + off, nB)
    key = C84.substitution_key({ch for w in bedeA + bedeB for ch in w}, seed=1)
    resp = {"a.e": "e", "i.i": "ij", "i.s": "es"}

    def respell(w):
        i, c, f = decLat(tuple(w))
        return "".join(c) + resp.get(f, f.replace(".", "") if f != C84.NONE else "")

    def encore(w):
        i, c, f = decLat(tuple(w))
        core = "".join(c)
        if (C84._h("lc84|" + core) % 10000) / 10000.0 < 0.5:
            core = "".join(key[ch] for ch in core)
        return core + (f.replace(".", "") if f != C84.NONE else "")
    if kind == "PC-LE":
        return C84.decorate([dict(t, u=tuple(respell(t["u"]))) if t["side"] == "B" else t for t in base], decLat)
    if kind == "PC-LC":
        return C84.decorate([dict(t, u=tuple(encore(t["u"]))) if t["side"] == "B" else t for t in base], decLat)
    if kind == "PC-LS":
        fold = P.fold
        caesar = text_words("latin_caesar", off, nB)
        return C84.decorate(C75.relayer(voy, [tuple(fold(w)) for w in bedeA], [tuple(fold(w)) for w in caesar]), decLat)
    raise KeyError(kind)


PLANTS = ("PC-E", "PC-C", "PC-B", "NC-AA", "NC-BB")
LANG = ("NC-L-latin_bede", "NC-L-latin_caesar", "NC-L-italian_dante", "NC-L-italian_prose", "NC-L-latin_encrypted",
        "PC-LE", "PC-LC", "PC-LS")

SC = {}


def init(sc):
    SC.update(sc)


def slim(r):
    return {k: v for k, v in r.items() if k not in ("null_values", "observed")}


def run_job(job):
    t0 = time.time()
    kind = job[0]
    if kind == "plant":      # ("plant", name, L, s, size)
        _, name, L, s, size = job
        raw = planted(name, s, size)
        dec = decs_for("zl")[L][0]
        r = analysis(C84.decorate(raw, dec), SC["R_ctl"], fixhash.stable_seed("125r", *job))
        return {"job": list(job), "res": slim(r), "sec": round(time.time() - t0, 1)}
    if kind == "lang":       # ("lang", name, s)
        _, name, s = job
        r = analysis(language_ctl(name, s), SC["R_ctl"], fixhash.stable_seed("125r", *job))
        return {"job": list(job), "res": slim(r), "sec": round(time.time() - t0, 1)}
    if kind == "timm":       # ("timm", L, s)
        _, L, s = job
        voy = base_voynich("zl")
        tt = c8.timm(voy, 8 + s)
        r = analysis(C84.decorate(tt, decs_for("zl")[L][0]), SC["R_ctl"], fixhash.stable_seed("125r", *job))
        return {"job": list(job), "res": slim(r), "sec": round(time.time() - t0, 1)}
    if kind == "shuf":
        _, L = job
        voy = base_voynich("zl")
        sh = C75.shuffle_within_page(voy, 20261117)
        dec = decs_for("zl")[L][0]
        a = analysis(C84.decorate(voy, dec), SC["R_ctl"], 5)
        b = analysis(C84.decorate(sh, dec), SC["R_ctl"], 5)
        return {"job": list(job), "identical": a["R_cal"] == b["R_cal"] and a["js"] == b["js"], "R_cal": [a["R_cal"], b["R_cal"]],
                "sec": round(time.time() - t0, 1)}
    # ("voy", tid, stratum, L)   L may be "D74"
    _, tid, stratum, L = job
    toks, mixed = stratum_tokens(tid, stratum)
    dec = C84.dec74 if L == "D74" else decs_for(tid)[L][0]
    r = analysis(C84.decorate(toks, dec), SC["R_voy"], fixhash.stable_seed("125r", *job))
    r["mixed_blocks_split"] = mixed
    r["n_sides"] = dict(collections.Counter(t["side"] for t in toks))
    if L != "D74":
        _, I, F = decs_for(tid)[L]
        r["inventory"] = {"n_I": len(I), "n_F": len(F), "I": I[:80], "F": F[:80]}
    return {"job": list(job), "res": r, "sec": round(time.time() - t0, 1)}


def jobs_controls(sc):
    js = []
    for L in LENGTHS:
        for s in range(sc["n_cal"] + sc["n_gate"]):
            for name in PLANTS:
                js.append(("plant", name, L, s, None))
        for s in range(sc["n_cal"], sc["n_cal"] + sc["n_seeds"]):
            for e in SIZES:
                js.append(("plant", "PC-B", L, s, e))
        for s in range(sc["n_seeds"]):
            js.append(("timm", L, s))
        js.append(("shuf", L))
    for s in range(sc["n_seeds"]):
        for name in LANG:
            js.append(("lang", name, s))
    return js


def jobs_voynich():
    js = []
    for tid in ("zl", "it", "rf"):
        for st in STRATA:
            if tid != "zl" and ROLE[st] == "descriptive":
                continue
            for L in LENGTHS:
                js.append(("voy", tid, st, L))
    for st in ("S1_pooled", "S2_herbal"):
        js.append(("voy", "zl", st, "D74"))
        for L in LENGTHS:
            js.append(("voy", "gc", st, L))
    return js


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="full")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--work", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--stage", choices=("all", "controls", "voynich", "assemble"), default="all")
    a = ap.parse_args()
    sc = SCALES[a.scale]
    work = pathlib.Path(a.work or (REPO / "results125r" / "work" / a.scale))
    work.mkdir(parents=True, exist_ok=True)
    f = work / "jobs.jsonl"
    done = {}
    if f.exists():
        for line in f.read_text().splitlines():
            r = json.loads(line)
            done[json.dumps(r["job"])] = r
    t0 = time.time()
    if a.stage != "assemble":
        ok = selftest()
        print("selftest", ok, flush=True)
        if not ok[0]:
            raise SystemExit("analysis() does not reproduce calibrated_component_analysis")
        js = (jobs_controls(sc) if a.stage in ("all", "controls") else []) + \
             (jobs_voynich() if a.stage in ("all", "voynich") else [])
        todo = [j for j in js if json.dumps(list(j)) not in done]
        print(f"{len(js)} jobs, {len(todo)} to run", flush=True)
        with Pool(a.workers, initializer=init, initargs=(sc,)) as pool, open(f, "a") as fh:
            for i, r in enumerate(pool.imap_unordered(run_job, todo, chunksize=1)):
                fh.write(json.dumps(r, default=float) + "\n")
                fh.flush()
                done[json.dumps(r["job"])] = r
                if i % 100 == 0:
                    print(f"[{time.time() - t0:6.0f}s] {i + 1}/{len(todo)} {r['job']} {r['sec']}s", flush=True)
    if a.stage in ("all", "assemble"):
        assemble(sc, done, a, time.time() - t0)


def pct(xs, q):
    xs = [x for x in xs if x is not None and math.isfinite(x)]
    return float(np.percentile(xs, q)) if xs else None


def assemble(sc, done, a, secs):
    R = list(done.values())
    G = GateSet(ROUND)
    cal = {}
    for L in LENGTHS:
        def runs(name, lo, hi, size=None):
            return [r for r in R if r["job"][0] == "plant" and r["job"][1] == name and r["job"][2] == L
                    and lo <= r["job"][3] < hi and r["job"][4] == size]
        nc = sc["n_cal"]
        ce = [r["res"]["R_cal"] for r in runs("PC-E", 0, nc)]
        cc = [r["res"]["R_cal"] for r in runs("PC-C", 0, nc)]
        c_core, c_edge = pct(cc, 95), pct(ce, 5)
        disc = c_core is not None and c_edge is not None and c_core < c_edge
        cal[L] = {"c_core": c_core, "c_edge": c_edge, "discriminating": disc,
                  "PC-C_R_cal_calibration": cc, "PC-E_R_cal_calibration": ce}
        G.record(f"L{L} cut-offs discriminate (c_CORE < c_EDGE)", disc, [c_core, c_edge], "c_core < c_edge", f"L{L}")
        hi = nc + sc["n_gate"]
        for name, want in (("PC-E", "EDGE"), ("PC-C", "CORE"), ("PC-B", "BOTH"), ("NC-AA", "NONE"), ("NC-BB", "NONE")):
            labs = [label(r["res"]["sig_IF"], r["res"]["sig_C"], r["res"]["R_cal"], c_core, c_edge) if disc else "BLIND"
                    for r in runs(name, nc, hi)]
            rate = sum(x == want for x in labs) / max(1, len(labs))
            cal[L][f"{name}_gate_labels"] = labs
            G.record(f"L{L} {name} -> {want} rate >= 0.90", rate >= 0.9, rate, ">= 0.90 on gate seeds", f"L{L}")
        curve = []
        for e in SIZES:
            rs = runs("PC-B", nc, nc + sc["n_seeds"], e)
            labs = [label(r["res"]["sig_IF"], r["res"]["sig_C"], r["res"]["R_cal"], c_core, c_edge) if disc else "BLIND"
                    for r in rs]
            curve.append({"effect": e, "n_seeds": len(labs), "detected": sum(x == "BOTH" for x in labs),
                          "rate": sum(x == "BOTH" for x in labs) / max(1, len(labs)), "labels": labs,
                          "R_cal": [r["res"]["R_cal"] for r in rs]})
        cal[L]["PC-B_size_curve"] = curve
        tl = [label(r["res"]["sig_IF"], r["res"]["sig_C"], r["res"]["R_cal"], 1 / 3, 3.0)
              for r in R if r["job"][0] == "timm" and r["job"][1] == L]
        fpr = sum(x != "NONE" for x in tl) / max(1, len(tl))
        cal[L]["timm_labels"] = tl
        G.record(f"L{L} timm_generated FPR (label != NONE) <= 0.10", fpr <= 0.10, fpr, "<= 0.10", f"L{L}")
        sh = [r for r in R if r["job"][0] == "shuf" and r["job"][1] == L]
        cal[L]["voynich_shuffled_identical"] = sh[0]["identical"] if sh else None
    lang = {}
    for name in LANG:
        rs = [r for r in R if r["job"][0] == "lang" and r["job"][1] == name]
        labs = [r["res"]["label_orig_cutoffs"] for r in rs]
        want = {"PC-LE": "EDGE", "PC-LC": "CORE", "PC-LS": "CORE"}.get(name, "NONE")
        rate = sum(x == want for x in labs) / max(1, len(labs))
        lang[name] = {"expected": want, "labels": labs, "rate": rate, "R_cal": [r["res"]["R_cal"] for r in rs]}
        if want == "NONE":
            G.record(f"{name} FPR (label != NONE) <= 0.10", 1 - rate <= 0.10, 1 - rate, "<= 0.10", "zl skeleton")
        else:
            G.record(f"{name} -> {want} rate >= 0.90", rate >= 0.9, rate, ">= 0.90", "zl skeleton")
    gv = G.verdict()
    # Voynich cells
    cells, table = [], []
    for r in sorted([r for r in R if r["job"][0] == "voy"], key=lambda r: json.dumps(r["job"])):
        _, tid, st, L = r["job"]
        res = r["res"]
        cc = cal.get(L) if L in LENGTHS else None
        lab = (label(res["sig_IF"], res["sig_C"], res["R_cal"], cc["c_core"], cc["c_edge"]) if cc and cc["discriminating"]
               else ("BLIND" if cc else res["label_orig_cutoffs"]))
        table.append({"transcription": tid, "stratum": st, "L": L, "role": ROLE[st], "label_calibrated": lab,
                      "label_original_cutoffs": res["label_orig_cutoffs"], "R_cal": res["R_cal"], "R_raw": res["R_raw"],
                      "E_IF": res["E"]["IF"], "E_C": res["E"]["C"], "z_IF": res["js"]["IF"]["z"], "z_C": res["js"]["C"]["z"],
                      "p_IF": res["js"]["IF"]["p_perm"], "p_C": res["js"]["C"]["p_perm"], "sig_IF": res["sig_IF"],
                      "sig_C": res["sig_C"], "H_IF": res["H"]["IF"], "H_C": res["H"]["C"], "n_blocks": res["n_blocks"],
                      "n_X_blocks": res["n_X_blocks"], "n_sides": res["n_sides"], "mixed_blocks_split": res["mixed_blocks_split"],
                      "inventory": res.get("inventory", {}).get("n_I"), "inventory_F": res.get("inventory", {}).get("n_F")})
        for comp in ("IF", "C"):
            s = N.summarize(res["observed"][comp], res["null_values"][comp], "greater", "label_permutation",
                            fixhash.stable_seed("125r", *r["job"]), min_draws=N.N_PERM)
            nb, nx = res["n_blocks"], res["n_X_blocks"]
            ncomb = math.comb(nb, nx)
            s.update({"transcription": tid, "carving": "glyph" if tid != "gc" else "raw", "spaces": "split",
                      "view": "running", "stratum": st, "statistic": f"js_excess_{comp} L={L}", "n_items": res["n_tokens"],
                      "role": ROLE[st], "L": L, "component": comp,
                      "exact_floor": (2.0 if nx * 2 == nb else 1.0) / ncomb, "label_calibrated": lab})
            cells.append(s)
    def fam(pred):
        f = [c for c in cells if pred(c)]
        adj = N.holm([c["p_emp"] for c in f])
        for c, p in zip(f, adj):
            c["p_holm"], c["holm_family_size"] = p, len(f)
    fam(lambda c: c["transcription"] == "zl" and c["role"] == "primary" and c["L"] in LENGTHS)
    for st in ("S3_hand1_herbal_vs_pharma", "S4_hand2_herbal_vs_bio"):
        fam(lambda c, st=st: c["transcription"] == "zl" and c["stratum"] == st)
    # verdict
    def lab_of(tid, st, L):
        for t in table:
            if t["transcription"] == tid and t["stratum"] == st and t["L"] == L:
                return t["label_calibrated"]
    per_L = {}
    for L in LENGTHS:
        gl = [k for k in gv["gates"] if k.startswith(f"L{L} ")] + [k for k in gv["gates"] if k.startswith(("NC-L", "PC-L"))]
        valid = all(gv["gates"][k]["passed"] for k in gl)
        labs = {(tid, st): lab_of(tid, st, L) for tid in ("zl", "it", "rf") for st in ("S1_pooled", "S2_herbal")}
        if not valid:
            v = "BLIND"
        elif all(x == "BOTH" for x in labs.values()):
            v = "REPLICATES"
        elif any(labs[("zl", st)] in ("EDGE", "CORE") for st in ("S1_pooled", "S2_herbal")):
            v = "DOES_NOT_REPLICATE"
        else:
            v = "NARROWER"
        per_L[L] = {"verdict": v, "valid": valid, "labels": {f"{k[0]}/{k[1]}": x for k, x in labs.items()},
                    "failed_gates": [k for k in gl if not gv["gates"][k]["passed"]]}
    vs = [per_L[L]["verdict"] for L in LENGTHS]
    if all(v == "REPLICATES" for v in vs):
        overall = "REPLICATES"
    elif all(v == "BLIND" for v in vs):
        overall = "BLIND"
    elif any(v == "DOES_NOT_REPLICATE" for v in vs) and not any(v == "REPLICATES" for v in vs):
        overall = "DOES_NOT_REPLICATE"
    else:
        overall = "NARROWER"
    doc = W.document(ROUND, PREREG, cells, config={"scale": a.scale, **sc, "lengths": LENGTHS, "sizes": SIZES},
                     power={f"L{L}_PC-B_size": {"n_seeds": sc["n_seeds"], "curve": cal[L]["PC-B_size_curve"]} for L in LENGTHS},
                     gates=gv, pilot=sc["pilot"], runtime={"seconds": round(secs, 1)},
                     extra={"verdict": {"overall": overall, "per_length": per_L}, "calibration": cal,
                            "language_controls": lang, "table": table})
    out = a.out or (REPO / "results125r" / "eval_125r.json")
    print("wrote", W.write(out, doc, overwrite=a.scale == "ci"))
    print(json.dumps(doc["verdict"], indent=1, default=str)[:4000])


if __name__ == "__main__":
    main()
