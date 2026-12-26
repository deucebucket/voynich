#!/usr/bin/env python3
"""Review check, round 79: recompute D(c, V) from results79/profile.json independently of 793,
and group medians under the preregistered D, the capped D (cap 10), D without TTR/HAP, and
D on the word-internal measures only (F1, H2IN, EDGE, SLOT). Reads only; writes nothing."""
import json, pathlib, numpy as np
WT = pathlib.Path(__file__).resolve().parents[3]
P = json.load(open(WT / "results79/profile.json"))
prof = {k: v["profile"] for k, v in P["corpora"].items()}
MEAS = ["F1", "LEN", "TTR", "HAP", "H2IN", "EDGE", "SLOT"]
G = {"ISO": ["pinyin_bible_num", "pinyin_bible_marks", "pinyin_bible_plain", "pinyin_classical_num", "jyutping_bible",
             "viet_tone", "viet_marks", "viet_plain", "thai_rtgs", "burmese_rom"],
     "TON": ["yoruba_tone", "yoruba_plain", "ewe"], "AGG": ["turkish", "finnish"], "INF": ["latin_bede"], "SYL": ["japanese_mora"]}
def js(p, q):
    p, q = np.asarray(p), np.asarray(q); m = (p + q) / 2
    f = lambda a, b: float((a[a > 0] * np.log2(a[a > 0] / b[a > 0])).sum())
    return 0.5 * f(p, m) + 0.5 * f(q, m)
raw = lambda a, b, m: js(a["LEN"], b["LEN"]) if m == "LEN" else abs(a[m] - b[m])
seeds = sorted({n[3:7] for n in prof if n.startswith("V_s79")})
own = [(prof[f"V_s{s}a"], prof[f"V_s{s}b"]) for s in seeds]
halves = [prof[f"V_s{s}{h}"] for s in seeds for h in "ab"]
scale = {m: float(np.median([raw(a, b, m) for a, b in own])) for m in MEAS}
def D(a, b, meas, cap=None):
    return float(np.mean([min(raw(a, b, m) / scale[m], cap) if cap else raw(a, b, m) / scale[m] for m in meas]))
variants = {"prereg D": (MEAS, None), "cap10": (MEAS, 10), "no TTR/HAP": ([m for m in MEAS if m not in ("TTR", "HAP")], None),
            "word-internal only (F1,H2IN,EDGE,SLOT)": (["F1", "H2IN", "EDGE", "SLOT"], None),
            "word-internal only, cap10": (["F1", "H2IN", "EDGE", "SLOT"], 10)}
for name, (meas, cap) in variants.items():
    T95 = float(np.percentile([D(a, b, meas, cap) for a, b in own], 95))
    dv = {c: float(np.mean([D(prof[c], h, meas, cap) for h in halves])) for g in G for c in G[g]}
    near = min(dv, key=dv.get)
    med = {g: round(float(np.median([dv[c] for c in G[g]])), 2) for g in G}
    print(f"{name}: T95 {T95:.2f}; nearest {near} D {dv[near]:.2f}; group medians {med}")
print("viet_tone prereg D check:", round(np.mean([D(prof['viet_tone'], h, MEAS) for h in halves]), 2))
