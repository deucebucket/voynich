#!/usr/bin/env python3
"""Round 134 (77b) Step 1: Blind Controls Pilot BEFORE running real Voynich section contrasts (#331).

Pilots:
  1) PC-PLANT-4X (100% LS+LE drop on stars_B, matching Round 77) at N=1000 & N=5000, b=1 & b=2
  2) PC-PLANT-2X (50% LS+LE drop on stars_B) at N=1000 & N=5000, b=1 & b=2
  3) NC-TIMM-SKELETON (single-generator Timm self-citation on exact 51-bifolium Voynich skeleton) at N=1000 & N=5000, b=1 & b=2
  4) NC-VHALF (within-cell first-half vs second-half splits of herbal_A, biological_B, stars_B) at N=1000, b=1 & b=2

Writes results77b/controls_pilot77b.json. Does NOT evaluate real Voynich cross-section contrasts.
"""
import itertools
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common134 as K  # noqa: E402

T0 = time.time()


def log(*a):
    print("[%5.1fs]" % (time.time() - T0), *a, flush=True)


def halves_units(units, cell):
    us = [u for u in units if u["cell"] == cell]
    tot = sum(len(u["toks"]) for u in us)
    acc, first, second = 0, [], []
    for u in us:
        (first if acc < tot / 2 else second).append(u)
        acc += len(u["toks"])
    return [dict(u, cell="h1") for u in first] + [dict(u, cell="h2") for u in second]


def main():
    pairs_10 = list(itertools.combinations(K.MAIN5_CELLS, 2))
    pairs_3 = list(itertools.combinations(K.BIG3_CELLS, 2))
    R = 400

    # 1. PC-PLANT-4X
    log("Generating PC-PLANT-4X...")
    u_4x = K.make_single_table_stream(seed=134001, plant_cell="stars_B", drop_prob=1.0, timm_mode=False)
    pc4 = {}
    for N, pairs in ((1000, pairs_10), (5000, pairs_3)):
        for b in (1, 2):
            res = K.analyze_omnibus(u_4x, N, pairs, b=b, R=R, d_win=6, seed=134100)
            pc4[f"N{N}_b{b}"] = res
            p_hs = res["pairs"]["herbal_A|stars_B"]
            p_bs = res["pairs"]["biological_B|stars_B"]
            p_bh = res["pairs"]["biological_B|herbal_A"]
            log("PC-PLANT-4X N%d b=%d | herbal_A|stars_B z=%.2f p_h=%.4f | bio_B|stars_B z=%.2f p_h=%.4f | bio_B|herbal_A z=%.2f p_h=%.4f" % (
                N, b, p_hs["z_M"], p_hs["p_holm"], p_bs["z_M"], p_bs["p_holm"], p_bh["z_M"], p_bh["p_holm"]
            ))

    # 2. PC-PLANT-2X
    log("Generating PC-PLANT-2X...")
    u_2x = K.make_single_table_stream(seed=134002, plant_cell="stars_B", drop_prob=0.50, timm_mode=False)
    pc2 = {}
    for N, pairs in ((1000, pairs_10), (5000, pairs_3)):
        for b in (1, 2):
            res = K.analyze_omnibus(u_2x, N, pairs, b=b, R=R, d_win=6, seed=134200)
            pc2[f"N{N}_b{b}"] = res
            p_hs = res["pairs"]["herbal_A|stars_B"]
            p_bs = res["pairs"]["biological_B|stars_B"]
            log("PC-PLANT-2X N%d b=%d | herbal_A|stars_B z=%.2f p_h=%.4f | bio_B|stars_B z=%.2f p_h=%.4f" % (
                N, b, p_hs["z_M"], p_hs["p_holm"], p_bs["z_M"], p_bs["p_holm"]
            ))

    # 3. NC-TIMM-SKELETON (single-table self-citation on exact Voynich skeleton -> NO section contrast!)
    log("Generating NC-TIMM-SKELETON...")
    u_timm = K.make_single_table_stream(seed=134003, plant_cell=None, drop_prob=0.0, timm_mode=True)
    nc_timm = {}
    for N, pairs in ((1000, pairs_10), (5000, pairs_3)):
        for b in (1, 2):
            res = K.analyze_omnibus(u_timm, N, pairs, b=b, R=R, d_win=6, seed=134300)
            nc_timm[f"N{N}_b{b}"] = res
            n_sig = sum(1 for v in res["pairs"].values() if v["sig_holm"])
            max_z = max(v["z_M"] for v in res["pairs"].values())
            log("NC-TIMM N%d b=%d | n_sig=%d/%d max_z=%.2f" % (N, b, n_sig, len(pairs), max_z))

    # 4. NC-VHALF (within-cell halves of herbal_A, biological_B, stars_B at N=1000)
    log("Running NC-VHALF...")
    vu = K.C77.voynich_units()
    nc_vhalf = {}
    for cell in ("herbal_A", "biological_B", "stars_B"):
        hu = halves_units(vu, cell)
        for b in (1, 2):
            res = K.analyze_omnibus(hu, 1000, [("h1", "h2")], b=b, R=R, d_win=6, seed=134400)
            nc_vhalf[f"{cell}_b{b}"] = res
            v = res["pairs"]["h1|h2"]
            log("NC-VHALF %-14s b=%d | z=%.2f p=%.4f sig=%s" % (cell, b, v["z_M"], v["p_holm"], v["sig_holm"]))

    # Gates (per #331: 4x and 2x plants must reach z >= 3; Timm on true skeleton must not pass)
    g_pc4 = all(pc4[k]["pairs"]["herbal_A|stars_B"]["z_M"] >= 3.0 and pc4[k]["pairs"]["herbal_A|stars_B"]["sig_holm"]
                for k in ("N1000_b1", "N1000_b2", "N5000_b1", "N5000_b2"))
    g_pc2 = all(pc2[k]["pairs"]["herbal_A|stars_B"]["z_M"] >= 3.0 and pc2[k]["pairs"]["herbal_A|stars_B"]["sig_holm"]
                for k in ("N1000_b1", "N5000_b1"))
    g_timm = all(sum(1 for v in nc_timm[k]["pairs"].values() if v["sig_holm"]) == 0
                 for k in ("N1000_b1", "N1000_b2", "N5000_b1", "N5000_b2"))
    gates = {"PC_PLANT_4X": g_pc4, "PC_PLANT_2X": g_pc2, "NC_TIMM_SKELETON": g_timm}
    all_pass = all(gates.values())
    log("GATES:", gates, "ALL_PASS:", all_pass)

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "gates": gates,
        "all_controls_pass": all_pass,
        "PC_PLANT_4X": pc4,
        "PC_PLANT_2X": pc2,
        "NC_TIMM_SKELETON": nc_timm,
        "NC_VHALF": nc_vhalf,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "controls_pilot77b.json").write_text(json.dumps(out, indent=2))
    log("Saved results77b/controls_pilot77b.json")


if __name__ == "__main__":
    main()
