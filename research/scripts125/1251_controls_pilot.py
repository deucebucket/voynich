#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 125: Controls pilot for entropy-calibrated Currier A vs B edges vs cores (issue #374).

Preregistration: scripts125/PREREG125_AB_ENTROPY_CAL.md
Tests PC-E (-> EDGE), PC-C (-> CORE), PC-B (-> BOTH), PC-LE/LC/LS, and NC-AA/BB/L
across edge lengths L=1,2,3 BEFORE running any real Voynich A-vs-B comparison.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import json
import math
import pathlib
import random
import re
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts10", "scripts74", "scripts75", "scripts84"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L  # noqa: E402
if not (BASE / "data10/corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L.DATA = str(MAIN_REPO / "data10")

import common75 as C75  # noqa: E402
import common84 as C84  # noqa: E402

RES = BASE / "results125"
RES.mkdir(exist_ok=True)


def entropy_bits(counts):
    """Return (H_plug, H_mm, K_obs, N) in bits."""
    arr = np.asarray([v for v in counts if v > 0], dtype=np.float64)
    N = float(arr.sum())
    if N <= 0:
        return 0.0, 0.0, 0, 0
    p = arr / N
    h_plug = float(-(p * np.log2(p)).sum())
    K = int(len(arr))
    h_mm = h_plug + (K - 1) / (2.0 * N * math.log(2.0))
    return h_plug, h_mm, K, int(N)


def calibrated_component_analysis(tokens, unit="blk", n_perm=499, seed=12500):
    """Bifolium-block label permutation analysis with entropy-calibrated excess JS per bit."""
    bc = C84.BlockCounts(tokens, unit)
    obs = bc.stats(bc.labels)

    # Pooled component entropies (bits)
    ent = {}
    for comp in C84.COMPONENTS:
        tot = bc.M[comp].sum(axis=0)
        h_plug, h_mm, K, N = entropy_bits(tot)
        ent[comp] = {"H_plug": h_plug, "H_mm": h_mm, "K_obs": K, "N": N}

    rng = random.Random(seed)
    nulls = collections.defaultdict(list)
    base_lab = list(bc.labels)
    for _ in range(n_perm):
        lab = base_lab[:]
        rng.shuffle(lab)
        st = bc.stats(np.array(lab))
        for k, v in st.items():
            nulls[k].append(v)

    res = {}
    for k in obs:
        if k == "n_shared_cores":
            continue
        ns = C84.null_summary(obs[k], nulls[k])
        ns["p_perm"] = (1 + ns["n_ge"]) / (ns["n_seeds"] + 1) if "n_ge" in ns else 1.0
        ns["p_norm"] = C84.norm_p(ns["z"])
        res[k] = ns

    res["n_shared_cores"] = obs["n_shared_cores"]
    res["n_blocks"] = len(bc.blocks)
    res["n_X_blocks"] = int(bc.labels.sum())
    res["n_tokens"] = {"X": sum(t["side"] == "A" for t in tokens), "Y": sum(t["side"] == "B" for t in tokens)}
    res["entropies"] = ent

    # Calibrated excess JS per bit of component entropy
    E = {c: res["js_" + c]["excess"] for c in ("I", "F", "IF", "C", "W")}
    E_cal = {c: (E[c] / ent[c]["H_plug"] if ent[c]["H_plug"] > 0 else float("nan")) for c in E}
    E_cal_mm = {c: (E[c] / ent[c]["H_mm"] if ent[c]["H_mm"] > 0 else float("nan")) for c in E}

    R_raw = (E["IF"] / E["C"]) if E["C"] > 0 else float("inf")
    R_cal = (E_cal["IF"] / E_cal["C"]) if E_cal["C"] > 0 else float("inf")
    R_cal_mm = (E_cal_mm["IF"] / E_cal_mm["C"]) if E_cal_mm["C"] > 0 else float("inf")

    res["E_raw"] = E
    res["E_cal"] = E_cal
    res["E_cal_mm"] = E_cal_mm
    res["R_raw"] = R_raw
    res["R_cal"] = R_cal
    res["R_cal_mm"] = R_cal_mm

    # Holm across 5 components (I, F, IF, C, EC) using normal-tail p AND checked against p_perm
    holm_norm = C84.holm({k: res["js_" + k]["p_norm"] for k in ("I", "F", "IF", "C", "EC")})
    holm_perm = C84.holm({k: res["js_" + k]["p_perm"] for k in ("I", "F", "IF", "C", "EC")})
    res["holm_norm"] = holm_norm
    res["holm_perm"] = holm_perm

    def sig(comp):
        s = res["js_" + comp]
        return (not math.isnan(s["z"])) and (s["z"] >= 3.0) and (s["p_perm"] < 0.05) and holm_norm[comp]["pass"] and holm_perm[comp]["pass"]

    dIF, dC = sig("IF"), sig("C")

    def label_from_ratio(r_val):
        if dIF and (not dC or r_val >= 3.0):
            return "EDGE"
        if dC and (not dIF or r_val <= 1.0 / 3.0):
            return "CORE"
        if dIF and dC:
            return "BOTH"
        return "NONE"

    res["sig_IF"] = dIF
    res["sig_C"] = dC
    res["label_cal"] = label_from_ratio(R_cal)
    res["label_cal_mm"] = label_from_ratio(R_cal_mm)
    res["label_raw"] = label_from_ratio(R_raw)
    return res


def majority_label(labels_by_L):
    """Agreement in at least 2 of 3 edge lengths L=1,2,3 (per issue #374)."""
    vals = [labels_by_L[L] for L in (1, 2, 3)]
    cnt = collections.Counter(vals)
    top_lbl, top_n = cnt.most_common(1)[0]
    return top_lbl if top_n >= 2 else "INCONCLUSIVE"


def make_r74_dec_for_L(words, maxl):
    I, F = C84.inventory_x(words, maxl=maxl, thr=0.70, nmin=100)
    return C84.make_decx(I, F, maxl=maxl), sorted(".".join(s) for s in I), sorted(".".join(s) for s in F)


def text_words(name, offset, n):
    ws = [w for line in L.load_full_text(name) for w in line["w"]]
    ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    return ws[offset:offset + n]


def fold(w):
    return w.replace("v", "u").replace("j", "i")


def halves(toks, seed):
    rng = random.Random(seed)
    h2 = set()
    for fit in (True, False):
        bs = sorted({t["blk"] for t in toks if t["fit"] == fit})
        rng.shuffle(bs)
        h2.update(bs[len(bs) // 2:])
    return [dict(t, side="B" if t["blk"] in h2 else "A") for t in toks]


def main():
    t0 = time.time()
    print("=== Round 125 Controls Pilot (BEFORE Voynich A vs B) ===", flush=True)
    voy = C75.voynich()
    fit, _ = C75.split_blocks(voy)
    voy = C75.set_fit(voy, fit)

    # Derive Round-74 rule inventories on pooled Voynich for L=1, 2, 3 (vocabulary only, no A/B split used!)
    all_words = [t["u"] for t in voy]
    decs = {}
    inv_info = {}
    for maxl in (1, 2, 3):
        dec, I_list, F_list = make_r74_dec_for_L(all_words, maxl)
        decs[maxl] = dec
        inv_info[str(maxl)] = {"n_I": len(I_list), "n_F": len(F_list), "I_sample": I_list[:12], "F_sample": F_list[:12]}
    print("Round-74 rule inventories:", {k: (v["n_I"], v["n_F"]) for k, v in inv_info.items()}, flush=True)

    # Build Voynich A halves & planted controls (PC-E, PC-C, PC-B, NC-AA, NC-BB)
    vd_d74 = C84.decorate(voy, C84.dec74)
    A = [t for t in vd_d74 if t["side"] == "A"]
    B = [t for t in vd_d74 if t["side"] == "B"]
    Ah = halves(A, 7520)
    Bh = halves(B, 7521)

    I74, F74 = set(C84.I74), set(C84.F74)
    inv_c = sorted({u for t in A for u in t["C"]} - I74 - F74)

    # Raw unit streams for PC-E, PC-C, PC-B (same plants as Round 84!)
    pe_raw, pc_raw, pb_raw = [], [], []
    for t in Ah:
        if t["side"] == "B":
            i2, f2 = C84.plant_edges(t["I"], t["F"])
            c2 = C84.plant_core(t["C"], inv_c)
            pe_raw.append(dict(t, u=C84.assemble(i2, t["C"], f2)))
            pc_raw.append(dict(t, u=C84.assemble(t["I"], c2, t["F"])))
            pb_raw.append(dict(t, u=C84.assemble(i2, c2, f2)))
        else:
            pe_raw.append(dict(t))
            pc_raw.append(dict(t))
            pb_raw.append(dict(t))

    # Language controls (Deviation D1 block-order layout from Round 84)
    nA = sum(t["side"] == "A" for t in voy)
    nB = len(voy) - nA
    decLat = C84.make_decL(C84.LATIN_END)
    bedeA = text_words("latin_bede", 0, nA)
    bedeB = text_words("latin_bede", 30000, nB)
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

    stream = text_words("latin_bede", 0, len(voy))
    blocks = sorted({t["blk"] for t in voy})
    random.Random(84).shuffle(blocks)
    pos = collections.defaultdict(list)
    for k, t in enumerate(voy):
        pos[t["blk"]].append(k)
    words_blk = [None] * len(voy)
    p = 0
    for b in blocks:
        for k in pos[b]:
            words_blk[k] = stream[p]
            p += 1
    base_lat = [dict(t, u=tuple(w)) for t, w in zip(voy, words_blk)]
    pc_le = C84.decorate([dict(t, u=tuple(respell(t["u"]))) if t["side"] == "B" else t for t in base_lat], decLat)
    pc_lc = C84.decorate([dict(t, u=tuple(encore(t["u"]))) if t["side"] == "B" else t for t in base_lat], decLat)
    nc_l = C84.decorate(base_lat, decLat)
    caesar = text_words("latin_caesar", 0, nB)
    pc_ls = C84.decorate(C75.relayer(voy, [tuple(fold(w)) for w in bedeA], [tuple(fold(w)) for w in caesar]), decLat)

    summary = {"pilot_started": time.strftime("%Y-%m-%d %H:%M:%S"), "inventories": inv_info, "voynich_controls": {}, "lang_controls": {}}

    # Evaluate Voynich-skeleton controls across D74 and L=1, 2, 3
    voy_ctls = [
        ("PC-E", pe_raw, "EDGE"),
        ("PC-C", pc_raw, "CORE"),
        ("PC-B", pb_raw, "BOTH"),
        ("NC-AA", Ah, "NONE"),
        ("NC-BB", Bh, "NONE"),
    ]
    all_pass = True
    for cname, raw_toks, exp in voy_ctls:
        res_by_L = {}
        # Fixed D74 + R74 rule L=1,2,3
        for tag, dec in [("D74", C84.dec74), (1, decs[1]), (2, decs[2]), (3, decs[3])]:
            toks_d = C84.decorate(raw_toks, dec)
            r = calibrated_component_analysis(toks_d, n_perm=299, seed=12510 + hash((cname, tag)) % 10000)
            res_by_L[tag] = {
                "label_cal": r["label_cal"],
                "label_cal_mm": r["label_cal_mm"],
                "label_raw": r["label_raw"],
                "R_cal": round(r["R_cal"], 4) if math.isfinite(r["R_cal"]) else str(r["R_cal"]),
                "R_raw": round(r["R_raw"], 4) if math.isfinite(r["R_raw"]) else str(r["R_raw"]),
                "H_IF": round(r["entropies"]["IF"]["H_plug"], 3),
                "H_C": round(r["entropies"]["C"]["H_plug"], 3),
                "E_IF": round(r["E_raw"]["IF"], 5),
                "E_C": round(r["E_raw"]["C"], 5),
                "z_IF": round(r["js_IF"]["z"], 2),
                "z_C": round(r["js_C"]["z"], 2),
            }
        maj = majority_label({L_: res_by_L[L_]["label_cal"] for L_ in (1, 2, 3)})
        ok = (maj == exp)
        all_pass = all_pass and ok
        summary["voynich_controls"][cname] = {
            "expected": exp, "majority_L123": maj, "D74_label": res_by_L["D74"]["label_cal"],
            "pass": ok, "by_length": {str(k): v for k, v in res_by_L.items()},
        }
        print(f"{cname:6s} (exp={exp:4s}): D74={res_by_L['D74']['label_cal']:4s} (Rcal={res_by_L['D74']['R_cal']} vs Rraw={res_by_L['D74']['R_raw']}) | "
              f"L1={res_by_L[1]['label_cal']:4s}({res_by_L[1]['R_cal']}) "
              f"L2={res_by_L[2]['label_cal']:4s}({res_by_L[2]['R_cal']}) "
              f"L3={res_by_L[3]['label_cal']:4s}({res_by_L[3]['R_cal']}) -> maj={maj} pass={ok}", flush=True)

    # Evaluate language controls
    for cname, toks_d, exp in (("PC-LE", pc_le, "EDGE"), ("PC-LC", pc_lc, "CORE"), ("PC-LS", pc_ls, "CORE"), ("NC-L", nc_l, "NONE")):
        r = calibrated_component_analysis(toks_d, n_perm=299, seed=12550 + hash(cname) % 10000)
        ok = (r["label_cal"] == exp)
        all_pass = all_pass and ok
        summary["lang_controls"][cname] = {
            "expected": exp, "got": r["label_cal"], "got_raw": r["label_raw"], "pass": ok,
            "R_cal": round(r["R_cal"], 4) if math.isfinite(r["R_cal"]) else str(r["R_cal"]),
            "R_raw": round(r["R_raw"], 4) if math.isfinite(r["R_raw"]) else str(r["R_raw"]),
            "H_IF": round(r["entropies"]["IF"]["H_plug"], 3), "H_C": round(r["entropies"]["C"]["H_plug"], 3),
            "z_IF": round(r["js_IF"]["z"], 2), "z_C": round(r["js_C"]["z"], 2),
        }
        print(f"{cname:6s} (exp={exp:4s}): got={r['label_cal']:4s} (Rcal={summary['lang_controls'][cname]['R_cal']} vs Rraw={summary['lang_controls'][cname]['R_raw']}) pass={ok}", flush=True)

    summary["all_controls_pass"] = all_pass
    summary["elapsed_sec"] = round(time.time() - t0, 2)
    out_path = RES / "controls_pilot125.json"
    out_path.write_text(json.dumps(summary, indent=2))
    print(f"ALL CONTROLS PASS: {all_pass} (saved {out_path} in {summary['elapsed_sec']}s)", flush=True)


if __name__ == "__main__":
    main()
