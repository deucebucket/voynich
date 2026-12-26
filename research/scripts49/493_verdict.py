#!/usr/bin/env python3
"""Round 49 verdict under the prereg rules.  -> results49/verdict.json, results49/tables.md"""
import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common49 as M  # noqa: E402

FAMS = ["A_line", "B_glyph", "C_every_nth", "D_column", "E_columnar"]
SEC = ["D_nearest", "nwce_ratio", "mi1_excess", "h2", "lfirst_js", "llast_js"]


def phi_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def zstat(x, vals):
    v = np.asarray(vals, float)
    sd = float(v.std(ddof=1))
    return {"mean": float(v.mean()), "sd": sd, "max": float(v.max()), "z": (x - v.mean()) / sd if sd > 0 else None,
            "rank": int(1 + (v >= x).sum()), "n": len(v)}


def holm(ps):
    order = sorted(ps, key=ps.get)
    m, out, run = len(ps), {}, 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k]))
        out[k] = run
    return out


def main():
    rows = [json.loads(l) for l in open(M.RES / "search.jsonl")]
    by = {}
    for r in rows:
        by.setdefault(r["job"][0], []).append(r)
    V = by["voynich"][0]
    pc = json.load(open(M.RES / "pc.json"))
    ci = json.load(open(M.RES / "circles.json"))
    out = {"families": {}}
    ps = {}
    for f in FAMS:
        g = V["families"][f]["gain"]
        sh = [r["families"][f]["gain"] for r in by["shuffled"]]
        tm = [r["families"][f]["gain"] for r in by["timm"]]
        zs, zt = zstat(g, sh), zstat(g, tm)
        zmin = min(z for z in (zs["z"], zt["z"]) if z is not None)
        p = phi_sf(zmin)
        langs = {}
        for l in M.CONTROL_LANGS:
            lg = by[l][0]["families"][f]["gain"]
            z = zstat(lg, sh)["z"]
            langs[l] = {"gain": lg, "z_vs_shuffled": z, "best": by[l][0]["families"][f]["best"],
                        "improvement": bool(lg > 0 and z is not None and z >= 1.645)}
        d = {"gain": g, "best": V["families"][f]["best"], "vs_shuffled": zs, "vs_timm": zt, "p": p,
             "languages": langs, "search_biased": any(x["improvement"] for x in langs.values()),
             "pc_pass": bool(pc["family_pass"][f])}
        if f == "E_columnar":
            d["best_key"] = V["families"][f]["best_key"]
        d["D_gain"] = V["families"][f].get("D_gain")
        d["D_gain_null_shuffled"] = zstat(d["D_gain"], [r["families"][f]["D_gain"] for r in by["shuffled"]])
        d["D_gain_null_timm"] = zstat(d["D_gain"], [r["families"][f]["D_gain"] for r in by["timm"]])
        d["best_score"] = V["families"][f]["best_score"]
        out["families"][f] = d
        ps[f] = p
    # family G
    g = ci["voynich"]["gain"]
    zs = zstat(g, [r["gain"] for r in ci["shuffled"]])
    zt = zstat(g, [r["gain"] for r in ci["timm"]])
    p = phi_sf(min(zs["z"], zt["z"]))
    bz = zstat(ci["bede"]["gain"], [r["gain"] for r in ci["shuffled"]])["z"]
    out["families"]["G_circle"] = {"gain": g, "best": ci["voynich"]["best"], "vs_shuffled": zs, "vs_timm": zt, "p": p,
                                   "languages": {"latin_bede": {"gain": ci["bede"]["gain"], "z_vs_shuffled": bz,
                                                                "best": ci["bede"]["best"],
                                                                "improvement": bool(ci["bede"]["gain"] > 0 and bz >= 1.645)}},
                                   "pc_pass": bool(ci["pc_pass"]), "D_gain": None}
    out["families"]["G_circle"]["search_biased"] = out["families"]["G_circle"]["languages"]["latin_bede"]["improvement"]
    ps["G_circle"] = p
    hp = holm(ps)
    found = []
    for f, d in out["families"].items():
        d["p_holm"] = hp[f]
        sig = hp[f] < 0.05 and d["gain"] > 0
        d["holm_significant"] = bool(sig)
        lang_like = sig and d["pc_pass"] and not d["search_biased"] and (f == "G_circle" or (d["D_gain"] or 0) > 0)
        d["finds_language_like_order"] = bool(lang_like)
        if lang_like:
            found.append(f)
        elif sig:
            d["note"] = "Holm-significant but fails PC / search-biased / not closer to a language"
    out["found"] = found
    out["overall"] = ("candidate (not certified): " + ", ".join(found)) if found else \
        "no tested keyed reading order makes the Voynich text more language-like than the same search finds in text with no hidden order"
    nm = json.load(open(M.RES / "voynich_null_means.json"))
    out["own_shuffle"] = {"nwce_real": nm["nwce_real"], "null_mean": nm["nwce_null_mean"], "null_sd": nm["nwce_null_sd"],
                          "z_orig": (nm["nwce_real"] - nm["nwce_null_mean"]) / nm["nwce_null_sd"],
                          "ratio_orig": V["ratio_orig"],
                          "best_orders": {f: {"ratio": V["families"][f]["best_score"]["nwce_ratio"],
                                              "z": (V["families"][f]["best_score"]["nwce"] - nm["nwce_null_mean"]) / nm["nwce_null_sd"]}
                                          for f in FAMS}}
    out["orig_score"] = V["orig_score"]
    out["pc_rates"] = {"E": pc["E"]["rates"], "fixed": pc["fixed"]["rates"], "B": pc["B"]["rates"], "G": ci["pc"]}
    out["language_orig"] = {l: by[l][0]["orig_score"] for l in M.CONTROL_LANGS}
    # secondary measures: Voynich orig/best vs null-corpus means
    sec = {"voynich_orig": {k: V["orig_score"][k] for k in SEC}}
    for f in FAMS:
        sec[f"voynich_{f}"] = {k: V["families"][f]["best_score"][k] for k in SEC}
        for kind in ("shuffled", "timm"):
            sec[f"{kind}_{f}_mean"] = {k: float(np.mean([r["families"][f]["best_score"][k] for r in by[kind]])) for k in SEC}
    for kind in ("shuffled", "timm"):
        sec[f"{kind}_orig_mean"] = {k: float(np.mean([r["orig_score"][k] for r in by[kind]])) for k in SEC}
    out["secondary"] = sec
    json.dump(out, open(M.RES / "verdict.json", "w"), indent=1)

    # ---- tables
    T = ["| Family | Voynich best order | Gain | Shuffled null mean (sd) max | z_s | Timm null mean (sd) max | z_t | p | Holm p | D_gain | PC | Lang. improvement |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for f, d in out["families"].items():
        b = d["best"] + (" " + "".join(map(str, d["best_key"])) if f == "E_columnar" else "")
        s, t = d["vs_shuffled"], d["vs_timm"]
        T.append(f"| {f} | {b} | {d['gain']:+.4f} | {s['mean']:+.4f} ({s['sd']:.4f}) {s['max']:+.4f} | {s['z']:+.1f} | "
                 f"{t['mean']:+.4f} ({t['sd']:.4f}) {t['max']:+.4f} | {t['z']:+.1f} | {d['p']:.3g} | {d['p_holm']:.3g} | "
                 f"{'' if d['D_gain'] is None else format(d['D_gain'], '+.3f')} | {'pass' if d['pc_pass'] else 'FAIL'} | "
                 f"{'yes' if d['search_biased'] else 'no'} |")
    T += ["", "| Family | " + " | ".join(M.CONTROL_LANGS) + " |", "|---" * (len(M.CONTROL_LANGS) + 1) + "|"]
    for f in FAMS:
        T.append(f"| {f} | " + " | ".join(f"{out['families'][f]['languages'][l]['gain']:+.4f} ({out['families'][f]['languages'][l]['best']})"
                                         for l in M.CONTROL_LANGS) + " |")
    T += ["", "| Corpus/order | " + " | ".join(SEC) + " |", "|---" * (len(SEC) + 1) + "|"]
    for k, v in sec.items():
        T.append(f"| {k} | " + " | ".join(f"{v[x]:.4f}" for x in SEC) + " |")
    open(M.RES / "tables.md", "w").write("\n".join(T) + "\n")
    print("\n".join(T))
    print(out["overall"])


if __name__ == "__main__":
    main()
