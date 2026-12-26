#!/usr/bin/env python3
"""Round 84 runner (prereg scripts84/PREREG84_AB_EDGES_CORES.md).

Builds every pair (Voynich pooled / herbal / D74x / hand-3 stars, Voynich plants, language
controls, Timm, shuffled), runs the component analysis (JS per component vs bifolium label
permutation) and the swap test (edge-swap vs core-swap hybrids), applies Holm and the
preregistered classification and verdict rules.  Writes results84/ab_edges_cores.json.
At most 2 worker processes; run under `nice -n 10`.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, json, time, random, pathlib, collections, multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts23"))
import common84 as C  # noqa: E402
import common75 as C75  # noqa: E402
import lib10 as L  # noqa: E402

PLANT_V = [("s", ("o", "r"), ("e", "d", "y")), ("s", ("o", "l"), ("e", "e", "y")),
           ("p", ("ch",), ("qo", "k")), ("p", ("d",), ("t",))]
PAIRS = {}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def text_words(name, offset, n):
    ws = [w for line in L.load_full_text(name) for w in line["w"]]
    ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    assert offset + n <= len(ws), (name, offset, n, len(ws))
    return ws[offset:offset + n]


def fold(w):
    return w.replace("v", "u").replace("j", "i")


def halves(toks, seed):
    """Blocks halved within FIT and within HO (round 75 PC-V split logic); second half -> side B."""
    rng = random.Random(seed)
    h2 = set()
    for fit in (True, False):
        bs = sorted({t["blk"] for t in toks if t["fit"] == fit})
        rng.shuffle(bs)
        h2.update(bs[len(bs) // 2:])
    return [dict(t, side="B" if t["blk"] in h2 else "A") for t in toks]


def redecorate(toks, dec):
    """Decompose again from u (planted texts go through the full pipeline)."""
    return C.decorate(toks, dec)


def build():
    voy = C75.voynich()
    fit, strata = C75.split_blocks(voy)
    voy = C75.set_fit(voy, fit)
    dec74 = C.dec74
    vd = C.decorate(voy, dec74)
    PAIRS["voynich_pooled"] = vd
    PAIRS["voynich_herbal"] = [t for t in vd if t["se"] == "herbal"]
    Ix, Fx = C.inventory_x([t["u"] for t in voy])
    PAIRS["voynich_pooled_D74x"] = C.decorate(voy, C.make_decx(Ix, Fx))
    stars = [t for t in vd if t["se"] == "stars" and t["hd"] == "3"]
    PAIRS["stars_hand3"] = stars
    info = {"D74x_I": sorted(".".join(s) for s in Ix), "D74x_F": sorted(".".join(s) for s in Fx),
            "strata": {k: len(v) for k, v in strata.items()}}

    # Voynich A halves and plants
    A = [t for t in vd if t["side"] == "A"]
    Ah = halves(A, 7520)
    PAIRS["NC-AA"] = Ah
    pe = []
    for t in Ah:
        if t["side"] == "B":
            i, f = C.plant_edges(t["I"], t["F"])
            t = dict(t, u=C.assemble(i, t["C"], f))
        pe.append(t)
    PAIRS["PC-E"] = redecorate(pe, dec74)
    I74, F74 = set(C.I74), set(C.F74)
    inv = sorted({u for t in A for u in t["C"]} - I74 - F74)
    pc, pb = [], []
    for t in Ah:
        tc = tb = t
        if t["side"] == "B":
            c2 = C.plant_core(t["C"], inv)
            tc = dict(t, u=C.assemble(t["I"], c2, t["F"]))
            i, f = C.plant_edges(t["I"], t["F"])
            tb = dict(t, u=C.assemble(i, c2, f))
        pc.append(tc)
        pb.append(tb)
    PAIRS["PC-C"] = redecorate(pc, dec74)
    PAIRS["PC-B"] = redecorate(pb, dec74)
    pv = [dict(t, u=C75.apply_rules(PLANT_V, t["u"])) if t["side"] == "B" else t for t in Ah]
    PAIRS["PC-V"] = redecorate(pv, dec74)
    chg = {}
    for name, orig in (("PC-E", Ah), ("PC-C", Ah)):
        n = sum(1 for a, b in zip(orig, PAIRS[name]) if a["side"] == "B")
        moved = 0
        for a, b in zip(orig, PAIRS[name]):
            if a["side"] != "B":
                continue
            if name == "PC-E" and b["C"] != a["C"]:
                moved += 1
            if name == "PC-C" and b["IF"] != a["IF"]:
                moved += 1
        chg[name] = {"tokens_Y": n, "other_component_changed": moved}
    info["plant_leakage"] = chg
    B = [t for t in vd if t["side"] == "B"]
    PAIRS["NC-BB"] = halves(B, 7521)

    # language controls on the Voynich skeleton
    nA = sum(t["side"] == "A" for t in voy)
    nB = len(voy) - nA
    decLat = C.make_decL(C.LATIN_END)
    decIt = C.make_decL(C.ITALIAN_END)
    bedeA = text_words("latin_bede", 0, nA)
    bedeB = text_words("latin_bede", 30000, nB)

    def lay(wa, wb, dec):
        return C.decorate(C75.relayer(voy, [tuple(w) for w in wa], [tuple(w) for w in wb]), dec)

    resp = {"a.e": "e", "i.i": "ij", "i.s": "es"}
    key = C.substitution_key({ch for w in bedeA + bedeB for ch in w}, seed=1)

    def respell(w):
        i, c, f = decLat(tuple(w))
        return "".join(c) + resp.get(f, f.replace(".", "") if f != C.NONE else "")

    def encore(w):
        i, c, f = decLat(tuple(w))
        core = "".join(c)
        if (C._h("lc84|" + core) % 10000) / 10000.0 < 0.5:
            core = "".join(key[ch] for ch in core)
        return core + (f.replace(".", "") if f != C.NONE else "")

    # as preregistered: X = Bede from 0, Y = Bede from 30,000 (different passages)
    le = [respell(w) for w in bedeB]
    lc = [encore(w) for w in bedeB]
    PAIRS["PC-LE_prereg"] = lay(bedeA, le, decLat)
    PAIRS["PC-LC_prereg"] = lay(bedeA, lc, decLat)
    # Deviation D1: one Bede stream laid over the skeleton in block chunks in a seeded random
    # block order, so X and Y sample the same text; only the planted change separates them.
    stream = text_words("latin_bede", 0, len(voy))
    blocks = sorted({t["blk"] for t in voy})
    random.Random(84).shuffle(blocks)
    pos = collections.defaultdict(list)
    for k, t in enumerate(voy):
        pos[t["blk"]].append(k)
    words = [None] * len(voy)
    p = 0
    for b in blocks:
        for k in pos[b]:
            words[k] = stream[p]
            p += 1
    base = [dict(t, u=tuple(w)) for t, w in zip(voy, words)]
    PAIRS["PC-LE"] = C.decorate([dict(t, u=tuple(respell(t["u"]))) if t["side"] == "B" else t for t in base], decLat)
    PAIRS["PC-LC"] = C.decorate([dict(t, u=tuple(encore(t["u"]))) if t["side"] == "B" else t for t in base], decLat)
    PAIRS["NC-L"] = C.decorate(base, decLat)
    caesar = text_words("latin_caesar", 0, nB)
    PAIRS["PC-LS"] = lay([fold(w) for w in bedeA], [fold(w) for w in caesar], decLat)
    senc = ["".join(key[ch] for ch in w) for w in bedeB]
    PAIRS["S-enc"] = lay(bedeA, senc, decLat)
    PAIRS["Italian"] = lay(text_words("italian_dante", 0, nA), text_words("italian_prose", 0, nB), decIt)
    info["PC-LE_respelled_share"] = sum(1 for a, b in zip(bedeB, le) if a != b) / len(le)
    info["PC-LC_changed_share"] = sum(1 for a, b in zip(bedeB, lc) if a != b) / len(lc)

    # Timm twice
    import sf23.nulls as NU
    idxA = [k for k, t in enumerate(voy) if t["side"] == "A"]
    idxB = [k for k, t in enumerate(voy) if t["side"] == "B"]
    for s in range(10):
        ta = NU.timm_tokens([voy[k] for k in idxA], 8440 + s)
        tb = NU.timm_tokens([voy[k] for k in idxB], 8460 + s)
        out = [None] * len(voy)
        for k, t in zip(idxA, ta):
            out[k] = t
        for k, t in zip(idxB, tb):
            out[k] = t
        PAIRS[f"NC-T_{s}"] = C.decorate([dict(t, u=tuple(t["u"])) for t in out], dec74)
    for s in range(10):
        sh = C75.shuffle_within_page(voy, 8480 + s)
        PAIRS[f"shuffled_{s}"] = C.decorate(sh, dec74)
    return info


def job(name):
    t0 = time.time()
    toks = PAIRS[name]
    if name == "stars_hand3":
        r = {"component": C.component_analysis(toks, unit="pg")}
    else:
        r = {"component": C.component_analysis(toks)}
        r["swap"] = C.swap_analysis(toks)
    r["secs"] = time.time() - t0
    return name, r


def main():
    C.RES.mkdir(exist_ok=True)
    info = build()
    log("built", len(PAIRS), "pairs")
    names = list(PAIRS)
    out = {"info": info}
    ctx = mp.get_context("fork")
    with ctx.Pool(2) as pool:
        for name, r in pool.imap_unordered(job, names):
            out[name] = r
            c = r["component"]
            log(name, "secs %.0f" % r["secs"], "E_IF %.4f E_C %.4f R %.2f zIF %.1f zC %.1f" % (
                c["js_IF"]["excess"], c["js_C"]["excess"], c["R"], c["js_IF"]["z"], c["js_C"]["z"]),
                "swap", r.get("swap", {}).get("label"), "%.3f" % r.get("swap", {}).get("delta", float("nan")))

    # Holm (Voynich family, 10 tests) and classification
    pv = {}
    for st in ("pooled", "herbal"):
        for k in ("I", "F", "IF", "C", "EC"):
            pv[f"{st}:{k}"] = C.norm_p(out["voynich_" + st]["component"]["js_" + k]["z"])
    hv = C.holm(pv)
    out["holm_voynich"] = hv
    cls = {}
    for name in names:
        comp = out[name]["component"]
        if name in ("voynich_pooled", "voynich_herbal"):
            st = name.split("_")[1]
            h = {k: hv[f"{st}:{k}"] for k in ("I", "F", "IF", "C", "EC")}
        else:
            h = C.own_holm(comp)
        comp["holm"] = h
        cls[name] = {"component": C.classify_component(comp, h),
                     "swap": out[name].get("swap", {}).get("label")}
    out["classification"] = cls

    for name in names:
        sw = out[name].get("swap")
        cls[name]["swap_prereg_formula"] = sw.get("label_prereg_formula") if sw else None

    def check(exp, key):
        return {k: {"expected": v, "got": cls[k][key], "pass": cls[k][key] in (v if isinstance(v, tuple) else (v,))}
                for k, v in exp.items()}

    # as preregistered
    pre_c = check({"PC-E": "EDGE", "PC-C": "CORE", "PC-LE_prereg": "EDGE", "PC-LC_prereg": "CORE",
                   "PC-LS": "CORE", "NC-AA": "NONE", "NC-BB": "NONE"}, "component")
    pre_s = check({"PC-E": "EDGE", "PC-C": "CORE", "PC-LE_prereg": "EDGE", "PC-LC_prereg": "CORE"},
                  "swap_prereg_formula")
    # corrected (deviations D1 language layout, D2 closure formula; plus negative swap controls)
    cor_c = check({"PC-E": "EDGE", "PC-C": "CORE", "PC-LE": "EDGE", "PC-LC": "CORE", "PC-LS": "CORE",
                   "NC-AA": "NONE", "NC-BB": "NONE", "NC-L": "NONE"}, "component")
    cor_s = check({"PC-E": "EDGE", "PC-C": "CORE", "PC-LE": "EDGE", "PC-LC": "CORE",
                   "NC-AA": ("MIXED", "NO GAP"), "NC-BB": ("MIXED", "NO GAP"), "NC-L": ("MIXED", "NO GAP")}, "swap")
    ctl = {"prereg": {"component": pre_c, "swap": pre_s,
                      "component_certified": all(v["pass"] for v in pre_c.values()),
                      "swap_certified": all(v["pass"] for v in pre_s.values())},
           "corrected": {"component": cor_c, "swap": cor_s,
                         "component_certified": all(v["pass"] for v in cor_c.values()),
                         "swap_certified": all(v["pass"] for v in cor_s.values())}}
    out["controls"] = ctl
    # shuffled invariance check
    vjs = out["voynich_pooled"]["component"]
    out["shuffle_invariance"] = all(
        abs(out[f"shuffled_{s}"]["component"]["js_" + k]["obs"] - vjs["js_" + k]["obs"]) < 1e-12
        for s in range(10) for k in C.COMPONENTS)

    def verdict(st, mode):
        c = cls["voynich_" + st]["component"]
        s = cls["voynich_" + st]["swap_prereg_formula" if mode == "prereg" else "swap"]
        cc, cs = ctl[mode]["component_certified"], ctl[mode]["swap_certified"]
        if cc and cs:
            if c == "EDGE" and s == "EDGE":
                return "EDGES CARRY THE A/B DIFFERENCE", c, s
            if c == "CORE" and s == "CORE":
                return "CORES CARRY THE A/B DIFFERENCE", c, s
            if c == "BOTH" and s == "MIXED":
                return "BOTH", c, s
            if c == "NONE":
                return "NO DIFFERENCE", c, s
            return "INCONCLUSIVE (component and swap disagree)", c, s
        why = [n for n, ok in (("component", cc), ("swap", cs)) if not ok]
        return "INCONCLUSIVE (instrument not certified: %s)" % ", ".join(why), c, s

    ver = {}
    for mode in ("prereg", "corrected"):
        vp, vh = verdict("pooled", mode), verdict("herbal", mode)
        ver[mode] = {"pooled": vp, "herbal": vh,
                     "section_held": "holds with section fixed (hand not fixed)" if vp == vh else "section-dependent"}
    comp_p, comp_h = cls["voynich_pooled"]["component"], cls["voynich_herbal"]["component"]
    ver["component_reading"] = {"pooled": comp_p, "herbal": comp_h,
                                "certified_corrected": ctl["corrected"]["component_certified"],
                                "section_held": "same label with section fixed" if comp_p == comp_h else "section-dependent"}
    ver["D74x_component"] = cls["voynich_pooled_D74x"]["component"]
    ver["decomposition_dependent"] = ver["D74x_component"] != comp_p
    out["verdict"] = ver
    timm = [cls[f"NC-T_{s}"]["component"] for s in range(10)]
    out["timm_labels"] = dict(collections.Counter(timm))
    with open(C.RES / "ab_edges_cores.json", "w") as f:
        json.dump(out, f, indent=1, default=lambda o: list(o) if isinstance(o, (set, tuple)) else str(o))
    log("verdict", out["verdict"])
    log("controls", json.dumps({m: {k: ctl[m][k] for k in ("component_certified", "swap_certified")} for m in ctl}))


if __name__ == "__main__":
    main()
