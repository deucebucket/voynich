#!/usr/bin/env python3
"""Round 76 line grammar (prereg scripts76/PREREG76_T9_SQUEEZE.md, section "Line grammar").

Each variant x language best setting (Voynich target) is passed through the round-53 line grammar,
rule set LG_abbr (TW LS ALT LE), by calling scripts53/sim53.py::generate unchanged with its
skeleton, line list and word stream redirected (module shims) to the Voynich EVAL half and the
squeezed held-out text. Line tables: common53.fit_tables on this round's Voynich FIT half.
Scalars: results53/fit.json calibrated.abbr. Keys named by Voynich FIT units by frequency rank.
Metrics on EVAL: Y1-Y7 (common53.ymetrics), M10 M11 M20-M23 (common37.fingerprint), and the seven
round-76 metrics; Voynich EVAL reference and sd from the same 20 page halvings, on 10b units.
Reads results76/calibration.json, results76/sweep.jsonl. Writes results76/linegrammar.json.
"""
import sys, json, types, pathlib, collections, multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common76 as C  # noqa: E402
BASE = C.BASE
sys.path.insert(0, str(BASE / "scripts53"))
import common53 as K53  # noqa: E402
import sim53  # noqa: E402

C37 = K53.C
LINE_M = ["lf_enriched", "li_enriched", "pfirst_once", "lfirst_js", "llast_js", "lf_unit_max"]
YM = K53.YMETRICS
SEEDS = range(7660, 7670)
_G = {}


def best_settings(sweep, cal):
    out = {}
    for r in sweep:
        t, lang, var, K = r["job"]
        if t != "voynich":
            continue
        out.setdefault((lang, var), []).append(r)
    sel = {}
    for key, rs in out.items():
        r = min(rs, key=lambda r: r["families"]["c"]["selected"]["J_fit"])
        c, b = r["families"]["c"]["selected"], r["families"]["b"]["selected"]
        fam = "c" if c["J_eval"] < b["J_eval"] else "b"
        sel[key] = {"K": r["job"][3], "family": fam, "key": r["families"][fam]["selected"]["key"]}
    return sel


def unit_ranks(tokens, pos=None):
    c = collections.Counter()
    for t in tokens:
        u = t["u"]
        if pos == "first":
            u = u[:1]
        elif pos == "last":
            u = u[-1:]
        for x in u:
            if not x.startswith("@") and x != "'":
                c[x] += 1
    return [u for u, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))]


def name_keys(fit_words, K, var, vfit, extra_words=()):
    """Map symbol ids of the squeezed text to Voynich FIT units by frequency rank (FIT text
    counts; symbols seen only in the held-out text rank last)."""
    cnt = collections.Counter(x for w in fit_words for x in w)
    for w in extra_words:
        for x in w:
            cnt.setdefault(x, 0)
    keys = sorted([s for s in cnt if s < K], key=lambda s: (-cnt[s], s))
    edge = sorted([s for s in cnt if s >= K], key=lambda s: (-cnt[s], s))
    allr = unit_ranks(vfit)
    names = {s: allr[i] for i, s in enumerate(keys)}
    used = set(names.values())
    if edge:
        er = [u for u in unit_ranks(vfit, "first" if var == "d_first" else "last") if u not in used]
        er += [u for u in allr if u not in used and u not in er]
        for i, s in enumerate(edge):
            names[s] = er[i] if i < len(er) else f"X{i}"   # more symbols than Voynich units
    return names


def line_metrics(tokens, skel):
    t = K53.K.with_par(tokens)
    fp = C37.fingerprint(t, battery=False, n_perm_twin=5, n_perm_t1=20)
    y = K53.ymetrics(t)
    m = C.metrics(C.text_from_tokens(t), skel)
    r = {k: float(fp[k]) for k in LINE_M}
    r.update({k: float(y[k]) for k in YM})
    r.update(m)
    return r


def init():
    cal = json.load(open(C.RES / "calibration.json"))
    v10 = C.L.load_corpus("voynich_running", version="10b")
    v10 = [t for t in v10 if t["u"]]
    split = cal["split"]["pages"]
    _G["H"] = {h: [t for t in v10 if split[t["pg"]] == h] for h in ("fit", "eval")}
    _G["SK"] = {h: C.Skel(_G["H"][h]) for h in _G["H"]}
    _G["cal"] = cal


def halving_job(s):
    ev = _G["H"]["eval"]
    pages = list(dict.fromkeys(t["pg"] for t in ev))
    rng = np.random.default_rng(s)
    perm = rng.permutation(len(pages))
    A = {pages[i] for i in perm[:len(pages) // 2]}
    a = [t for t in ev if t["pg"] in A]
    b = [t for t in ev if t["pg"] not in A]
    return line_metrics(a, C.Skel(a)), line_metrics(b, C.Skel(b))


def setting_job(arg):
    (lang, var), st, seed = arg
    H, SK = _G["H"], _G["SK"]
    th = C.text_halves({"latin": "latin_bede", "italian": "italian_dante"}[lang])
    alpha = sorted({c for w in th["fit"] + th["eval"] for c in w})
    K, key = st["K"], np.array(st["key"])
    fitw = C.Source(th["fit"], SK["fit"].n, alpha).words_units(key, K, var)
    evw = C.Source(th["eval"], SK["eval"].n, alpha).words_units(key, K, var)
    names = name_keys(fitw, K, var, H["fit"], evw)
    stream = [{"u": [names[x] for x in w]} for w in evw]
    skel = H["eval"]
    lines = [(idx, sum(len(skel[i]["u"]) for i in idx) + len(idx) - 1) for idx in C.L.groups(skel, "ln")]

    def lay(out):
        res = []
        for t, u in zip(skel, out):
            t = dict(t)
            t["u"] = list(u)
            t["w"] = "".join(u)
            res.append(t)
        return res

    sim53.S = types.SimpleNamespace(skeleton=lambda: skel, make=lambda name, s: stream, lay=lay)
    sim53.H = types.SimpleNamespace(_lines=lambda: lines)
    tab = K53.fit_tables(H["fit"])
    par = json.load(open(BASE / "results53" / "fit.json"))["calibrated"]["abbr"]
    if seed is None:   # squeezed text on the EVAL skeleton, no line grammar
        toks = lay([w["u"] for w in stream])
    else:
        toks = sim53.generate(seed, "abbr", "TW LS ALT LE", tab, par)
    return {"setting": [lang, var], "seed": seed, "K": K, "family": st["family"],
            "names": {str(k): v for k, v in names.items()}, "m": line_metrics(toks, SK["eval"])}


def main():
    cal = json.load(open(C.RES / "calibration.json"))
    sweep = [json.loads(l) for l in open(C.RES / "sweep.jsonl")]
    sel = best_settings(sweep, cal)
    out = {"settings": {f"{k[0]}|{k[1]}": v for k, v in sel.items()}}
    init()
    out["voynich"] = {h: line_metrics(_G["H"][h], _G["SK"][h]) for h in ("fit", "eval")}
    args = [(k, v, s) for k, v in sel.items() for s in [None] + list(SEEDS)]
    with mp.Pool(3, initializer=init) as pool:
        hv = pool.map(halving_job, range(7620, 7640))
        runs = pool.map(setting_job, args)
    keys = list(out["voynich"]["eval"])
    sd = {k: float(np.std([a[k] - b[k] for a, b in hv], ddof=1) / 2) for k in keys}
    out["sd_eval"] = sd
    ve, vf = out["voynich"]["eval"], out["voynich"]["fit"]
    zown = {k: (vf[k] - ve[k]) / sd[k] if sd[k] > 0 else float("nan") for k in keys}
    out["own_z"] = zown
    res = {}
    for r in runs:
        nm = "|".join(r["setting"])
        res.setdefault(nm, {"K": r["K"], "family": r["family"], "names": r["names"], "seeds": [], "plain": None})
        if r["seed"] is None:
            res[nm]["plain"] = r["m"]
        else:
            res[nm]["seeds"].append(r["m"])
    for nm, d in res.items():
        mean = {k: float(np.nanmean([s[k] for s in d["seeds"]])) for k in keys}
        sdev = {k: float(np.nanstd([s[k] for s in d["seeds"]], ddof=1)) for k in keys}
        z = {k: (mean[k] - ve[k]) / sd[k] if sd[k] > 0 else float("nan") for k in keys}
        zp = {k: (d["plain"][k] - ve[k]) / sd[k] if sd[k] > 0 else float("nan") for k in keys}
        d.update({"mean": mean, "seed_sd": sdev, "z": z, "z_no_grammar": zp,
                  "matched": {k: bool(abs(z[k]) <= max(2.0, abs(zown[k]))) for k in keys}})
    out["results"] = res
    C.jdump(out, C.RES / "linegrammar.json")
    for nm, d in res.items():
        print(nm, d["K"], d["family"], {k: round(v, 1) for k, v in d["z"].items()})


if __name__ == "__main__":
    main()
