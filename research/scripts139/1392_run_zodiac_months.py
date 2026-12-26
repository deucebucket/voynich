#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 139 Step 2: Real Voynich #124 Zodiac Month Names Analysis.

Requires results139/controls_pilot139.json with all_controls_pass == True.
Computes:
  - Arm 1: Complete 12-medallion visual reading table + exact c.1420 Julian solar occupancy & offset analysis
  - Arm 2: Quantitative dialect distance (bootstrap 95% CIs + pairwise win-rates + sensitivity variants)
           and 5 diagnostic phonological isoglosses across 11 documented c.1350-1500 paradigms
Writes results139/zodiac_months139.json.
"""
import collections
import datetime
import json
import math
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import importlib.util
sp = importlib.util.spec_from_file_location("p139", HERE / "1391_controls_pilot.py")
P139 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(P139)

RES = P139.RES
T0 = time.time()

# Visually verified readings directly from full-res 920x920 medallion crops (results139/crops/*.png)
ZODIAC_MEDALLIONS = [
    {"folio": "f70v2", "sign": "Pisces",      "sign_idx": 12, "diplomatic": "mars",       "expanded": "mars",       "voynich_nu": "mars",       "written_month": 3,  "notes": "Between the two fish; clear gothic cursive m-a-r-s"},
    {"folio": "f70v1", "sign": "Aries",       "sign_idx": 1,  "diplomatic": "ab'ril",     "expanded": "aberil",     "voynich_nu": "aberil",     "written_month": 4,  "notes": "Under dark/green ram belly; clear -b- with tiny er-hook/e-stroke before r-i-l (also read abril)"},
    {"folio": "f71r",  "sign": "Aries",       "sign_idx": 1,  "diplomatic": "ab'ril",     "expanded": "aberil",     "voynich_nu": "aberil",     "written_month": 4,  "notes": "Under light ram belly; same hand & spelling as f70v1 (answers Owner's f71r ram question)"},
    {"folio": "f71v",  "sign": "Taurus",      "sign_idx": 2,  "diplomatic": "may",        "expanded": "may",        "voynich_nu": "may",        "written_month": 5,  "notes": "Under light reddish bull; clear m-a-y with dot above y"},
    {"folio": "f72r1", "sign": "Taurus",      "sign_idx": 2,  "diplomatic": "may",        "expanded": "may",        "voynich_nu": "may",        "written_month": 5,  "notes": "Under dark red bull; same hand & spelling as f71v"},
    {"folio": "f72r2", "sign": "Gemini",      "sign_idx": 3,  "diplomatic": "jong",       "expanded": "jong",       "voynich_nu": "jong",       "written_month": 6,  "notes": "Between man & woman's legs; j/i-o-n-g (looped descender g/y; also read jony/juing)"},
    {"folio": "f72r3", "sign": "Cancer",      "sign_idx": 4,  "diplomatic": "iollet",     "expanded": "iollet",     "voynich_nu": "iollet",     "written_month": 7,  "notes": "Under red crayfish's left legs; clear double looped ll + -et diminutive"},
    {"folio": "f72v3", "sign": "Leo",         "sign_idx": 5,  "diplomatic": "augst",      "expanded": "augst",      "voynich_nu": "augst",      "written_month": 8,  "notes": "Under spotted lion belly; clear a-u-g-long_s-t retaining velar g and st"},
    {"folio": "f72v2", "sign": "Virgo",       "sign_idx": 6,  "diplomatic": "septēb'",    "expanded": "septembre",  "voynich_nu": "septe(m)b(r)", "written_month": 9, "notes": "Left of seated maiden's knees; clear horizontal nasal macron above e + final abbreviation hook"},
    {"folio": "f72v1", "sign": "Libra",       "sign_idx": 7,  "diplomatic": "octēbre",    "expanded": "octembre",   "voynich_nu": "octe(m)bre", "written_month": 10, "notes": "Directly under balance pans; explicit -e- with nasal macron above -> octembre (not octobre)"},
    {"folio": "f73r",  "sign": "Scorpius",    "sign_idx": 8,  "diplomatic": "nouēbre",    "expanded": "novembre",   "voynich_nu": "nove(m)bre", "written_month": 11, "notes": "Under green lizard-like scorpion; clear horizontal nasal macron above e"},
    {"folio": "f73v",  "sign": "Sagittarius", "sign_idx": 9,  "diplomatic": "decēbre",    "expanded": "decembre",   "voynich_nu": "decebre",    "written_month": 12, "notes": "Cramped between crossbowman's legs; faint suspension stroke above e"},
]

# Traditional medieval pairing: Aries=3, Taurus=4, ..., Sagittarius=11, Pisces=2
MEDIEVAL_EXPECTED = {1: 3, 2: 4, 3: 5, 4: 6, 5: 7, 6: 8, 7: 9, 8: 10, 9: 11, 10: 12, 11: 1, 12: 2}
MONTH_NAMES_EN = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
SIGN_ORDER = {1:"Aries",2:"Taurus",3:"Gemini",4:"Cancer",5:"Leo",6:"Virgo",7:"Libra",8:"Scorpius",9:"Sagittarius",10:"Capricorn",11:"Aquarius",12:"Pisces"}


def compute_julian_1420_solar_table():
    """Day-by-day Julian year 1420 (leap year, 366 days) solar zodiac sign occupancy."""
    days_in_m = [0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    sign_days_by_month = collections.defaultdict(lambda: collections.Counter())
    sign_dates = collections.defaultdict(list)
    for m in range(1, 13):
        for d in range(1, days_in_m[m] + 1):
            lon = P139.solar_apparent_longitude_deg(P139.julian_jd(1420, m, d + 0.5))
            s_idx = int(lon // 30.0) + 1  # 1=Aries (0-30), ..., 12=Pisces (330-360)
            sign_days_by_month[s_idx][m] += 1
            sign_dates[s_idx].append(f"{MONTH_NAMES_EN[m]} {d:02d}")
    out = {}
    for s_idx in range(1, 13):
        cnt = sign_days_by_month[s_idx]
        maj_m = cnt.most_common(1)[0][0]
        # Entry & exit month
        ms = sorted(cnt.keys())
        if ms == [1, 12]:
            entry_m, exit_m = 12, 1
        else:
            entry_m, exit_m = ms[0], ms[-1]
        out[s_idx] = {
            "sign": SIGN_ORDER[s_idx],
            "entry_date_julian_1420": sign_dates[s_idx][0],
            "exit_date_julian_1420": sign_dates[s_idx][-1],
            "days_by_month": {MONTH_NAMES_EN[m]: int(c) for m, c in sorted(cnt.items())},
            "majority_month": maj_m,
            "entry_month": entry_m,
            "exit_month": exit_m,
        }
    return out


def extract_isoglosses(words):
    """5 diagnostic Romance/Germanic phonological isoglosses across March..December (indices 0..9):
      0: mars, 1: april, 2: may, 3: june, 4: july, 5: august, 6: sept, 7: oct, 8: nov, 9: dec
    """
    w_mar, w_apr, w_may, w_jun, w_jul, w_aug, w_sep, w_oct, w_nov, w_dec = words
    return {
        "ISO1_JULY_ET_DIM": bool(w_jul.endswith("et")),
        "ISO2_MARS_FINAL_S": bool(w_mar == "mars"),
        "ISO3_APRIL_B": bool("b" in w_apr),
        "ISO4_OCTEMBRE_EM": bool("emb" in w_oct),
        "ISO5_AUGST_G": bool("g" in w_aug),
    }


def main():
    pilot = json.loads((RES / "controls_pilot139.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"
    rng = np.random.default_rng(139900)

    # ---- ARM 1: c.1420 Julian Solar Ephemeris & Sign->Month Offset Table
    print("=== ARM 1: Visual Readings & c.1420 Julian Sign->Month Offsets ===", flush=True)
    eph = compute_julian_1420_solar_table()
    tab = []
    offsets_med = []
    offsets_exit = []
    for row in ZODIAC_MEDALLIONS:
        si = row["sign_idx"]
        e = eph[si]
        exp_med = MEDIEVAL_EXPECTED[si]
        exp_maj = e["majority_month"]
        exp_exit = e["exit_month"]
        d_med = (row["written_month"] - exp_med) % 12
        d_exit = (row["written_month"] - exp_exit) % 12
        offsets_med.append(d_med)
        offsets_exit.append(d_exit)
        rec = dict(row)
        rec.update({
            "expected_medieval_pair": MONTH_NAMES_EN[exp_med],
            "julian_1420_span": f"{e['entry_date_julian_1420']} - {e['exit_date_julian_1420']}",
            "julian_1420_days": e["days_by_month"],
            "julian_1420_majority_month": MONTH_NAMES_EN[exp_maj],
            "julian_1420_exit_month": MONTH_NAMES_EN[exp_exit],
            "offset_vs_medieval_months": int(d_med),
            "offset_vs_exit_month": int(d_exit),
        })
        tab.append(rec)
        print(f"  {row['folio']:6s} {row['sign']:12s}: written={row['diplomatic']:10s} ({MONTH_NAMES_EN[row['written_month']]}) | 1420 span={rec['julian_1420_span']:16s} | med={rec['expected_medieval_pair']} (off=+{d_med}) | exit={rec['julian_1420_exit_month']} (off={d_exit})")

    # Exact probability of 12/12 uniform offset under random month labels: 12 * (1/12)^12 = 12^-11
    p_uniform_12 = 12.0 * ((1.0 / 12.0) ** 12)
    print(f"  Uniform +1 offset vs medieval/majority: {sum(x == 1 for x in offsets_med)}/12 | Exact match to c.1420 exit month: {sum(x == 0 for x in offsets_exit)}/12 (p={p_uniform_12:.2e})")

    # ---- ARM 2: Quantitative Dialect Distance & 5-Isogloss Profile
    print("\n=== ARM 2: Quantitative Dialect Distance & 5-Isogloss Profile ===", flush=True)
    # Primary visually verified expanded list + sensitivity variants (abril vs aberil, jony vs jong, diplomatic)
    variants = {
        "primary_expanded_aberil": ["mars", "aberil", "may", "jong", "iollet", "augst", "septembre", "octembre", "novembre", "decembre"],
        "variant_abril":           ["mars", "abril",  "may", "jong", "iollet", "augst", "septembre", "octembre", "novembre", "decembre"],
        "variant_abril_jony":      ["mars", "abril",  "may", "jony", "iollet", "augst", "septembre", "octembre", "novembre", "decembre"],
        "diplomatic_unexpanded":   ["mars", "abril",  "may", "jong", "iollet", "augst", "septeb",    "octebre",  "nouebre",  "decebre"],
    }

    voy_iso = extract_isoglosses(variants["primary_expanded_aberil"])
    print("  Voynich 5 diagnostic isoglosses:", voy_iso)

    dial_names = sorted(P139.DIALECTS.keys())
    dialect_results = {}
    for vname, vlist in variants.items():
        per_d = {}
        # Compute per-month distances for bootstrap
        dmat = {}
        for dn in dial_names:
            ds = np.array([P139.norm_lev(a, b) for a, b in zip(vlist, P139.DIALECTS[dn])], dtype=np.float64)
            dmat[dn] = ds
            iso_d = extract_isoglosses(P139.DIALECTS[dn])
            iso_match = sum(1 for k in voy_iso if iso_d[k] == voy_iso[k])
            per_d[dn] = {
                "mean_norm_lev": round(float(ds.mean()), 4),
                "per_month_lev": [round(float(x), 3) for x in ds],
                "isogloss_matches": iso_match,
                "isoglosses": iso_d,
            }
        # Bootstrap 5,000 resamples over the 10 months to get 95% CI and P(#1 winner)
        B = 5000
        win_cnt = collections.Counter()
        boot_means = {dn: np.empty(B) for dn in dial_names}
        for b in range(B):
            idx = rng.integers(0, 10, size=10)
            best_dn = None
            best_v = 9.0
            for dn in dial_names:
                val = float(dmat[dn][idx].mean())
                boot_means[dn][b] = val
                if val < best_v:
                    best_v = val
                    best_dn = dn
            win_cnt[best_dn] += 1
        for dn in dial_names:
            lo, hi = np.percentile(boot_means[dn], [2.5, 97.5])
            per_d[dn]["ci95"] = [round(float(lo), 4), round(float(hi), 4)]
            per_d[dn]["boot_win_prob"] = round(win_cnt[dn] / B, 4)
        ranked = sorted(per_d.items(), key=lambda kv: kv[1]["mean_norm_lev"])
        dialect_results[vname] = {"ranking": [k for k, _ in ranked], "details": per_d}
        print(f"\n  Variant: {vname}")
        for dn, info in ranked[:6]:
            print(f"    {dn:20s}: dist={info['mean_norm_lev']:.4f} CI={info['ci95']} winP={info['boot_win_prob']:.3f} iso={info['isogloss_matches']}/5")

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "arm1_medallions_and_ephemeris": {
            "medallions": tab,
            "n_uniform_plus1_vs_medieval": sum(x == 1 for x in offsets_med),
            "n_exact_exit_month_1420": sum(x == 0 for x in offsets_exit),
            "exact_p_uniform_12": p_uniform_12,
        },
        "arm2_dialect_analysis": {
            "voynich_isoglosses": voy_iso,
            "variants": dialect_results,
        },
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "zodiac_months139.json").write_text(json.dumps(out, indent=2))
    print("\nDONE Round 139 in", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
