#!/usr/bin/env python3
"""Round 106 T1 (Gemini #6, prereg addendum A): could R82's paragraph-break instrument detect a reset?

Runs R82's own `common82.measure` (unchanged, page position-stratified null, 200 seeds) on entry lists
and prose paragraphs laid on the 10b skeleton (positives) and on continuous / drift texts (negatives).
Voynich is not rerun: its R82 numbers are read from results82/measures.json.
  -> results106/t1_reset.json
"""
import common106 as U
import re, random, collections, json
from multiprocessing import Pool
import numpy as np
import common80 as C80
import common82 as C82
import common51 as K
import lib10 as L

log = U.Log("run1061_log.txt")
SEED = 1060


def voy_lines():
    return C80.lines_from_tokens(L.load_corpus("voynich_running", version="10b"))


def voy_paragraphs(voy):
    pars = collections.OrderedDict()
    for l in voy:
        pars.setdefault((l["pg"], l["par"]), []).append(l)
    return list(pars.values())


def fill_skeleton(voy, units, tag):
    """Each Voynich paragraph gets the first N words of the next source unit with >= N words."""
    out, k, n_skip, n_recycle = [], 0, 0, 0
    for par in voy_paragraphs(voy):
        need = sum(len(l["words"]) for l in par)
        tries = 0
        while len(units[k % len(units)]) < need:
            k += 1
            n_skip += 1
            tries += 1
            if tries > len(units):
                raise ValueError("no unit long enough", tag, need)
        if k >= len(units):
            n_recycle += 1
        ws = units[k % len(units)]
        k += 1
        p = 0
        for l in par:
            n = len(l["words"])
            out.append(dict(l, words=[list(w) for w in ws[p:p + n]]))
            p += n
    return out, {"units_used": k, "units_available": len(units), "skipped_short": n_skip,
                 "recycled_paragraphs": n_recycle}


def pour_stream(voy, stream):
    out, p = [], 0
    for l in voy:
        n = len(l["words"])
        out.append(dict(l, words=[list(w) for w in stream[p:p + n]]))
        p += n
    assert p <= len(stream)
    return out


def culpeper_entries():
    d = json.load(open(U.BASE / "data62/culpeper_tokens.json"))
    ents = collections.OrderedDict()
    for pg in d["pages"]:
        for w, k in pg["words"]:
            ents.setdefault((pg["pg"], k), []).append(w)
    return [ws for ws in ents.values() if ws]


def herbal63_entries():
    u63 = {x["id"]: x for x in json.load(open(U.BASE / "data63/units63.json"))["docs"]}
    out = []
    for i in ("herball_1552", "compleat_herbal_1694"):
        for u in u63[i]["units"]:
            if u["k"] == "p" and u["t"]:
                out.append(list(u["t"]))
    return out


def pliny_paragraphs():
    raw = open(K.GB / K.REAL_TEXTS["pliny_la"], encoding="utf-8").read()
    out = []
    for block in re.split(r"\n\s*\n", raw):
        s = re.sub(r"(?<=[^\W\d_])-\s*\n\s*", "", block)   # join hyphenated breaks inside the paragraph
        ws = [w.lower() for w in K.WORD_RE.findall(s)]
        if ws:
            out.append(ws)
    return out


def drift(voy, seed=SEED, p_copy=0.2, p_mut=0.5):
    """N3: page-level random walk ignoring paragraph breaks (prereg T1)."""
    rng = random.Random(seed)
    words = [tuple(w) for l in voy for w in l["words"]]
    uni = collections.Counter(words)
    ini = collections.Counter(tuple(l["words"][0]) for l in voy if l["words"])
    fin = collections.Counter(tuple(l["words"][-1]) for l in voy if len(l["words"]) > 1)
    unit_c = collections.Counter(u for w in words for u in w)

    def sampler(c):
        vals = list(c)
        cw = list(np.cumsum([c[v] for v in vals]))
        return lambda: rng.choices(vals, cum_weights=cw, k=1)[0]
    d_uni, d_ini, d_fin, d_unit = sampler(uni), sampler(ini), sampler(fin), sampler(unit_c)

    def mutate(w):
        w = list(w)
        op = rng.randrange(3)
        j = rng.randrange(len(w) + (1 if op == 0 else 0))
        if op == 0:
            w.insert(j, d_unit())
        elif op == 1 and len(w) > 1:
            del w[j]
        else:
            w[min(j, len(w) - 1)] = d_unit()
        return tuple(w)
    out, prev_pg, prev_int = [], None, []
    for l in voy:
        n = len(l["words"])
        if l["pg"] != prev_pg:
            prev_int, prev_pg = [], l["pg"]
        ws = []
        for j in range(n):
            if j == 0:
                ws.append(d_ini())
            elif j == n - 1:
                ws.append(d_fin())
            elif prev_int and rng.random() < p_copy:
                w = rng.choice(prev_int)
                ws.append(mutate(w) if rng.random() < p_mut else w)
            else:
                ws.append(d_uni())
        prev_int = ws[1:-1]
        out.append(dict(l, words=[list(w) for w in ws]))
    return out


def build():
    voy = voy_lines()
    T, info = collections.OrderedDict(), {}
    cul = culpeper_entries()
    her = herbal63_entries()
    pli = pliny_paragraphs()
    info["source_units"] = {"culpeper": len(cul), "herbal63": len(her), "pliny": len(pli)}
    T["P4_culpeper_skel"], info["P4"] = fill_skeleton(voy, cul, "cul")
    T["P5_herbal63_skel"], info["P5"] = fill_skeleton(voy, her, "her")
    T["P6_pliny_skel"], info["P6"] = fill_skeleton(voy, pli, "pli")
    T["P1_culpeper_own"] = C80.cap_lines(C80.pack_pages(
        [(f"e{i}", [[list(w) for w in ws[j:j + 8]] for j in range(0, len(ws), 8)]) for i, ws in enumerate(cul)], "cul"))
    T["N1_culpeper_concat_skel"] = pour_stream(voy, [w for ws in cul for w in ws])
    T["N2_bede_continuous_skel"] = C80.lines_from_tokens(K.control("latin_bede"))
    T["N3_drift"] = drift(voy)
    for n, ls in T.items():
        for l in ls:
            l.setdefault("bif", l["pg"])
    return T, info


def classify(st):
    e = st["PARDROP_ED1"]
    ew, ea = e["within_ratio"] - 1, e["across_ratio"] - 1
    xr = ea / ew if ew > 0 else float("nan")
    dz = e["within_z"] - e["across_z"]
    if e["within_z"] < 3:
        lab = "NO COUPLING"
    elif dz >= 4 and xr <= 0.5 and e["z"] >= 2:
        lab = "RESET"
    elif xr >= 0.90:
        lab = "NO RESET"
    else:
        lab = "PARTIAL"
    return {"excess_within": ew, "excess_across": ea, "excess_ratio": xr, "dz": dz,
            "pardrop_z": e["z"], "within_z": e["within_z"], "across_z": e["across_z"], "label": lab}


def summary(r):
    st = r["stats"]
    out = {"n_within": r["n_lag1"], "n_across": r["n_across"], "ED1": classify(st)}
    L_ = st.get("PARDROP_LEX")
    if L_:
        ew, ea = L_["within_ratio"] - 1, L_["across_ratio"] - 1
        out["LEX"] = {"excess_ratio": ea / ew if ew > 0 else None, "within_z": L_["within_z"],
                      "across_z": L_["across_z"], "pardrop_z": L_["z"]}
    return out


def job(arg):
    name, lines = arg
    r = C82.measure(lines, boot=False)
    log(name, "within", r["n_lag1"], "across", r["n_across"])
    return name, r


def main():
    T, info = build()
    log("built", {k: len(v) for k, v in T.items()}, info)
    with Pool(2) as pool:
        res = dict(pool.map(job, list(T.items()), chunksize=1))
    out = {"prereg": "scripts106/PREREG106_COUPLING_STRUCTURE.md (addendum A)", "info": info, "texts": {}}
    for n, r in res.items():
        out["texts"][n] = {"summary": summary(r), "pardrop": {k: v for k, v in r["stats"].items() if k.startswith("PARDROP")},
                           "ED1_L1": r["stats"]["ED1_L1"], "LEX_L1": r["stats"]["LEX_L1"]}
        log(n, out["texts"][n]["summary"])
    r82 = json.load(open(U.BASE / "results82/measures.json"))["results"]
    out["r82_quoted"] = {}
    for n in ("voynich:full", "herbal_entries", "herbarium", "tang", "bede", "gsc3rp_r70", "drift_s10", "timm", "shuffled"):
        if n in r82 and "PARDROP_ED1" in r82[n]["stats"]:
            out["r82_quoted"][n] = summary(r82[n])
    lab = {n: out["texts"][n]["summary"]["ED1"]["label"] for n in out["texts"]}
    pos = sum(lab[n] == "RESET" for n in ("P4_culpeper_skel", "P5_herbal63_skel", "P6_pliny_skel"))
    neg = all(lab[n] == "NO RESET" for n in ("N1_culpeper_concat_skel", "N2_bede_continuous_skel", "N3_drift"))
    v = out["r82_quoted"]["voynich:full"]["ED1"]
    out["gate"] = {"skeleton_positives_reset": pos, "negatives_no_reset": neg, "pass": pos >= 2 and neg}
    out["voynich_r82_label"] = v["label"]
    out["verdict"] = ("R82 no-drop is powered: Voynich NO RESET with a certified instrument" if out["gate"]["pass"]
                      and v["label"] == "NO RESET" else
                      "instrument not certified: R82 no-drop stays descriptive" if not out["gate"]["pass"] else
                      f"gate passed; Voynich {v['label']}")
    log("gate", out["gate"], "voynich", v, "->", out["verdict"])
    U.jdump(out, "t1_reset.json")


if __name__ == "__main__":
    main()
