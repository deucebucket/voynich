#!/usr/bin/env python3
"""Round 106 T3 (Gemini #7): layout-broken verse positive control for R80.

Verse (Tang, Kieu, Dante, Latin hymns) and prose (Bede, Pliny) under three layouts:
U (own lines, R80), W1 (words poured onto the 10b Voynich line skeleton), W2 (each poem / stanza /
paragraph greedily wrapped at a width giving Voynich's mean words per line).  R80's analyze()
unchanged (200 seeds, Holm 0.01).  -> results106/t3_wrapped_verse.json
"""
import common106 as U
import collections
from multiprocessing import Pool
import numpy as np
import common80 as C80

log = U.Log("run1063_log.txt")
VERSE = ["tang", "kieu", "dante", "hymns"]
PROSE = ["bede", "pliny"]


def paragraphs(lines):
    pars = collections.OrderedDict()
    for l in lines:
        pars.setdefault((l["pg"], l["par"]), []).append(l)
    return list(pars.values())


def w1(voy, lines):
    stream = [w for l in lines for w in l["words"]]
    out, p = [], 0
    for l in voy:
        n = len(l["words"])
        if p + n > len(stream):
            break
        out.append(dict(l, words=[list(w) for w in stream[p:p + n]]))
        p += n
    # drop a trailing partial paragraph so every paragraph is complete as laid
    return out


def w2(lines, width, prefix):
    groups = []
    for k, par in enumerate(paragraphs(lines)):
        ws = [w for l in par for w in l["words"]]
        out, cur, used = [], [], 0
        for w in ws:
            need = len(w) + (1 if cur else 0)
            if cur and used + need > width:
                out.append(cur)
                cur, used = [], 0
                need = len(w)
            cur.append(list(w))
            used += need
        if cur:
            out.append(cur)
        groups.append((f"g{k}", out))
    return C80.add_bifolia(C80.cap_lines(C80.pack_pages(groups, prefix)))


def max_per(res, use_len):
    zs = []
    for m, d in res["measures"].items():
        if m == "LEN" and not use_len:
            continue
        for s, v in d["stats"].items():
            if s == "NM" or s.startswith("PER_"):
                zs.append((v["z"], f"{m}:{s}"))
    return max(zs) if zs else (float("nan"), None)


def classify_without_len(res):
    r = dict(res)
    r["measures"] = {m: d for m, d in res["measures"].items() if m != "LEN"}
    return C80.classify(r)


def job(arg):
    name, layout, lines, use_len = arg
    r = C80.analyze(lines, n_null=200, seed=1063)
    cls = C80.classify(r) if use_len else classify_without_len(r)
    mz, which = max_per(r, use_len)
    lab = ("DETECTED" if cls["class"] == "LAG-STRUCTURED" and mz > 10 else "BLIND" if mz < 2 else "WEAK")
    log(name, layout, len(lines), cls["class"], round(mz, 2), which, lab)
    return (name, layout), {"n_lines": len(lines), "class": cls, "max_per_z": mz, "max_per_stat": which,
                            "label": lab, "LEN_used": use_len,
                            "stats": {m: {s: round(v["z"], 2) for s, v in d["stats"].items()} for m, d in r["measures"].items()}}


def main():
    T = C80.build_all()
    voy = T["voynich"][1]
    vlen = np.mean([sum(len(w) for w in l["words"]) + len(l["words"]) - 1 for l in voy])
    vwl = np.mean([len(w) for l in voy for w in l["words"]])
    jobs, info = [], {"voynich_mean_line_len": vlen, "voynich_mean_word_len": vwl, "widths": {}}
    for name in VERSE + PROSE:
        lines = T[name][1]
        twl = np.mean([len(w) for l in lines for w in l["words"]])
        width = vlen * twl / vwl
        info["widths"][name] = {"text_mean_word_len": twl, "W": width}
        jobs.append((name, "U", lines, name not in ("bede",)))       # bede is on the skeleton already (R80 D2)
        jobs.append((name, "W1", w1(voy, lines), False))
        jobs.append((name, "W2", w2(lines, width, name + "w"), True))
    for name, lay, ls, _ in jobs:
        info.setdefault("words_per_line", {})[f"{name}:{lay}"] = float(np.mean([len(l["words"]) for l in ls]))
    log("info", info)
    with Pool(2) as pool:
        res = dict(pool.map(job, jobs, chunksize=1))
    out = {"prereg": "scripts106/PREREG106_COUPLING_STRUCTURE.md T3", "info": info,
           "results": {f"{n}:{l}": v for (n, l), v in res.items()}}
    gate_u = sum(res[(n, "U")]["class"]["class"] == "LAG-STRUCTURED" for n in VERSE)
    prose_ok = all(res[(n, l)]["class"]["class"] != "LAG-STRUCTURED" for n in PROSE for l in ("W1", "W2"))
    det_u = [n for n in ("tang", "kieu", "dante") if res[(n, "U")]["label"] == "DETECTED"]
    blind = [n for n in det_u if res[(n, "W1")]["label"] == "BLIND" and res[(n, "W2")]["label"] == "BLIND"]
    still = [n for n in det_u if res[(n, "W1")]["label"] == "DETECTED" and res[(n, "W2")]["label"] == "DETECTED"]
    out["gate"] = {"U_verse_lag_structured": gate_u, "prose_wrapped_not_lag": prose_ok,
                   "pass": gate_u >= 3 and prose_ok}
    out["detected_under_U"] = det_u
    out["blind_under_both"] = blind
    out["detected_under_both"] = still
    out["verdict"] = ("R80 verse elimination is blind to layout-broken verse" if len(blind) >= 2 else
                      "not blind (Gemini falsifier met)" if len(still) >= 2 else "partially blind")
    log("gate", out["gate"], "verdict", out["verdict"], blind, still)
    U.jdump(out, "t3_wrapped_verse.json")


if __name__ == "__main__":
    main()
