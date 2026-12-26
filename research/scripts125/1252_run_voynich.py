#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 125: Real Voynich Currier A vs B with entropy-calibrated ratio across L=1,2,3 (issue #374).

Preregistration: scripts125/PREREG125_AB_ENTROPY_CAL.md
MUST only be run AFTER scripts125/1251_controls_pilot.py passes ALL control gates.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import importlib.util
import json
import math
import pathlib
import sys
import time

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

_spec = importlib.util.spec_from_file_location("pilot125", str(HERE / "1251_controls_pilot.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

RES = BASE / "results125"
RES.mkdir(exist_ok=True)


def run_stratum(name, raw_toks, decs, n_perm=499):
    out = {"stratum": name, "n_tokens": len(raw_toks), "by_length": {}}
    labels_L = {}
    labels_L_mm = {}
    for tag, dec in [("D74", C84.dec74), (1, decs[1]), (2, decs[2]), (3, decs[3])]:
        toks_d = C84.decorate(raw_toks, dec)
        r = P.calibrated_component_analysis(toks_d, n_perm=n_perm, seed=125900 + hash((name, tag)) % 10000)
        out["by_length"][str(tag)] = r
        if tag in (1, 2, 3):
            labels_L[tag] = r["label_cal"]
            labels_L_mm[tag] = r["label_cal_mm"]
        print(f"  [{name} | L={tag}] label_cal={r['label_cal']:4s} (MM={r['label_cal_mm']:4s}, raw={r['label_raw']:4s}) | "
              f"R_cal={r['R_cal']:.4f} (MM={r['R_cal_mm']:.4f}, R_raw={r['R_raw']:.4f}) | "
              f"H_IF={r['entropies']['IF']['H_plug']:.3f} H_C={r['entropies']['C']['H_plug']:.3f} | "
              f"E_IF={r['E_raw']['IF']:.5f} (z={r['js_IF']['z']:+.1f}) E_C={r['E_raw']['C']:.5f} (z={r['js_C']['z']:+.1f}) | "
              f"E_cal_IF={r['E_cal']['IF']:.5f} E_cal_C={r['E_cal']['C']:.5f}", flush=True)
    out["majority_L123_cal"] = P.majority_label(labels_L)
    out["majority_L123_cal_mm"] = P.majority_label(labels_L_mm)
    print(f"==> {name} MAJORITY (L=1,2,3): cal={out['majority_L123_cal']} (MM={out['majority_L123_cal_mm']})", flush=True)
    return out


def main():
    t0 = time.time()
    pilot_path = RES / "controls_pilot125.json"
    if not pilot_path.exists():
        raise SystemExit("ERROR: Run scripts125/1251_controls_pilot.py BEFORE Voynich!")
    pilot = json.loads(pilot_path.read_text())
    if not pilot.get("all_controls_pass"):
        raise SystemExit("ERROR: Controls pilot did NOT pass all gates! Inspect controls_pilot125.json first.")

    voy = C75.voynich()
    fit, _ = C75.split_blocks(voy)
    voy = C75.set_fit(voy, fit)
    all_words = [t["u"] for t in voy]

    decs = {}
    inv_info = {}
    for maxl in (1, 2, 3):
        dec, I_list, F_list = P.make_r74_dec_for_L(all_words, maxl)
        decs[maxl] = dec
        inv_info[str(maxl)] = {"n_I": len(I_list), "n_F": len(F_list), "I": I_list, "F": F_list}

    print("=== Round 125: Real Voynich Currier A vs B (Entropy-Calibrated, R=499) ===", flush=True)
    pooled = run_stratum("voynich_pooled", voy, decs, n_perm=499)
    herbal = run_stratum("voynich_herbal", [t for t in voy if t["se"] == "herbal"], decs, n_perm=499)

    # Also check herbal-specific inventories derived on herbal alone (sensitivity check)
    herbal_toks = [t for t in voy if t["se"] == "herbal"]
    decs_h = {}
    for maxl in (1, 2, 3):
        dec, _, _ = P.make_r74_dec_for_L([t["u"] for t in herbal_toks], maxl)
        decs_h[maxl] = dec
    herbal_own = run_stratum("voynich_herbal_own_inv", herbal_toks, decs_h, n_perm=499)

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "inventories": inv_info,
        "pooled": pooled,
        "herbal": herbal,
        "herbal_own_inv": herbal_own,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = RES / "ab_entropy_cal125.json"
    out_path.write_text(json.dumps(out, indent=2, default=lambda o: list(o) if isinstance(o, (set, tuple)) else str(o)))
    print(f"Saved {out_path} in {out['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
