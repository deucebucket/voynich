#!/usr/bin/env python3
"""Round 134 (77b) Step 2: Real Voynich Omnibus Section Contrast at b=1 and b=2 (#331).

Requires results77b/controls_pilot77b.json with all_controls_pass == True.
Runs:
  - N=1000 (10 pairs across 5 main cells), b=1 (primary) and b=2 (drift check), R=500
  - N=5000 (3 pairs across 3 large cells), b=1 (primary) and b=2 (drift check), R=500
  - Sensitivity: N=2000 (10 pairs), b=1 and b=2
Writes results77b/voynich_omnibus77b.json.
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


def main():
    pilot = json.loads((K.RES / "controls_pilot77b.json").read_text())
    assert pilot["all_controls_pass"], f"Controls pilot failed! Gates: {pilot['gates']}"

    vu = K.C77.voynich_units()
    pairs_10 = list(itertools.combinations(K.MAIN5_CELLS, 2))
    pairs_3 = list(itertools.combinations(K.BIG3_CELLS, 2))
    R = 500

    runs = {}
    for N, pairs in ((1000, pairs_10), (2000, pairs_10), (5000, pairs_3)):
        for b in (1, 2):
            key = f"N{N}_b{b}"
            res = K.analyze_omnibus(vu, N, pairs, b=b, R=R, d_win=6, seed=134900)
            runs[key] = res
            n_sig = sum(1 for v in res["pairs"].values() if v["sig_holm"])
            log("=== VOYNICH %s (sig=%d/%d, degen=%d) ===" % (key, n_sig, len(pairs), res["n_degenerate_pair_draws"]))
            for pk, pv in sorted(res["pairs"].items(), key=lambda kv: -kv[1]["z_M"]):
                top3 = sorted(pv["univariate"].items(), key=lambda kv: -abs(kv[1]["z_perm"]))[:3]
                t3_str = ", ".join(f"{m}:{v['z_perm']:+.1f}" for m, v in top3)
                log("  %-34s T=%5.2f (null %4.2f+/-%4.2f) z=%+6.2f p=%6.4f p_h=%6.4f sig=%-5s | %s" % (
                    pk, pv["T_omnibus"], pv["null_mean"], pv["null_sd"], pv["z_M"], pv["p_emp"], pv["p_holm"],
                    pv["sig_holm"], t3_str
                ))

    # Preregistered verdict on key pairs: herbal_A|stars_B and biological_B|herbal_A
    key_pairs = ("herbal_A|stars_B", "biological_B|herbal_A")
    pass_b1 = all(runs["N1000_b1"]["pairs"][p]["sig_holm"] and runs["N5000_b1"]["pairs"][p]["sig_holm"] for p in key_pairs)
    pass_b2 = all(runs["N1000_b2"]["pairs"][p]["sig_holm"] and runs["N5000_b2"]["pairs"][p]["sig_holm"] for p in key_pairs)
    if pass_b1 and pass_b2:
        verdict = "SECTION_CONTENT_OR_REGISTER_DIFFERS"
    elif pass_b1 and not pass_b2:
        verdict = "DRIFT_ALONG_WRITING_ORDER"
    else:
        verdict = "MIXED_OR_NULL"

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "verdict": verdict,
        "pilot_gates": pilot["gates"],
        "runs": runs,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "voynich_omnibus77b.json").write_text(json.dumps(out, indent=2))
    log("VERDICT:", verdict)


if __name__ == "__main__":
    main()
