#!/usr/bin/env python3
"""Round 75: Currier A/B rewrite mapping (prereg scripts75/PREREG75_AB_MAPPING.md).
Voynich pooled and herbal strata, positive/negative controls, label-permutation, partner and
within-page shuffle nulls, Holm.  Writes results75/ab_mapping.json.
Run: nice -n 10 python3 scripts75/750_run.py   (3 worker processes)"""
import sys, json, re, time, random, pathlib, collections
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import common75 as C  # noqa: E402
L = C.L

NPROC = 3
N_LABEL = 100
N_SHUF = 30
N_TIMM = 30
OFFSET = 30000
PLANT_V = [("s", ("o", "r"), ("e", "d", "y")), ("s", ("o", "l"), ("e", "e", "y")),
           ("p", ("ch",), ("qo", "k")), ("p", ("d",), ("t",))]
PLANT_L = [("s", ("a", "e"), ("e",)), ("p", ("h",), ())]
PLANT_I = [("s", ("o",), ("u",)), ("s", ("a", "r", "e"), ("a", "r")), ("p", ("c", "h"), ("c",))]

G_ = {}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ texts
def text_words(name, offset, n):
    ws = [w for line in L.load_full_text(name) for w in line["w"]]
    ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    assert offset + n <= len(ws), (name, offset, n, len(ws))
    return ws[offset:offset + n]


def english_words(n):
    ws = json.load(open(C.BASE / "data" / "caesar_words.json"))[1000:]
    ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    assert n <= len(ws)
    return ws[:n]


def latin_medieval(w):
    if w == "mihi":
        w = "michi"
    elif w == "nihil":
        w = "nichil"
    w = w[:1] + re.sub(r"ti(?=[aeiou])", "ci", w[1:])
    if len(w) >= 3 and w.endswith("ae"):
        w = w[:-2] + "e"
    if len(w) >= 3 and w.startswith("h"):
        w = w[1:]
    return w


def italian_respell(w):
    w = w.replace("gli", "li")
    if len(w) >= 4 and w.endswith("are"):
        w = w[:-1]
    elif len(w) >= 2 and w.endswith("o"):
        w = w[:-1] + "u"
    if len(w) >= 3 and w.startswith("ch"):
        w = "c" + w[2:]
    return w


def substitution(words, seed=1):
    alpha = sorted({ch for w in words for ch in w})
    perm = alpha[:]
    random.Random(seed).shuffle(perm)
    key = dict(zip(alpha, perm))
    return ["".join(key[ch] for ch in w) for w in words]


def lang_pair(base, wa, wb):
    return C.relayer(base, [tuple(w) for w in wa], [tuple(w) for w in wb])


def nAB(base):
    return sum(t["side"] == "A" for t in base), sum(t["side"] == "B" for t in base)


# ------------------------------------------------------------------ PC-V
def pcv_tokens(voy, fit_blocks, herbal_only=False, seed=7520):
    toks = [dict(t) for t in voy if t["side"] == "A" and (not herbal_only or t["se"] == "herbal")]
    rng = random.Random(seed)
    a2 = set()
    for fit in (True, False):
        bs = sorted({t["blk"] for t in toks if (t["blk"] in fit_blocks) == fit})
        rng.shuffle(bs)
        a2.update(bs[len(bs) // 2:])
    for t in toks:
        if t["blk"] in a2:
            t["side"] = "B"
            t["u"] = C.apply_rules(PLANT_V, t["u"])
    return C.set_fit(toks, fit_blocks)


# ------------------------------------------------------------------ workers
def w_label(args):
    stratum, seed = args
    toks = G_[stratum]
    blocks = sorted({t["blk"] for t in toks})
    lab = {}
    for t in toks:
        lab[t["blk"]] = t["side"]
    labs = [lab[b] for b in blocks]
    random.Random(seed).shuffle(labs)
    new = dict(zip(blocks, labs))
    pt = [dict(t, side=new[t["blk"]]) for t in toks]
    r = C.run_pair(pt, context=False)
    return stratum, seed, r["G"], r["delta_rho"], r["R_closed"], len(r["rules"])


def w_shuf(args):
    stratum, seed = args
    toks = C.shuffle_within_page(G_[stratum], seed)
    rules = G_["rules_" + stratum]
    ev = C.evaluate(toks, rules, n_partner=200)
    return stratum, seed, ev["C_nb"]["obs"], ev["C_pos"]["obs"], ev["G"]


def w_timm(s):
    import sf23.nulls as NU
    base = G_["voy"]
    A = [dict(t, u=list(t["u"])) for t in base if t["side"] == "A"]
    B = [dict(t, u=list(t["u"])) for t in base if t["side"] == "B"]
    ta = NU.timm_tokens(A, 7600 + s)
    tb = NU.timm_tokens(B, 7700 + s)
    toks = C.relayer(base, [t["u"] for t in ta], [t["u"] for t in tb])
    r = C.run_pair(toks, seed=7500 + s)
    return s, {k: r[k] for k in ("rules", "G", "R_closed", "delta_rho", "C_nb", "C_pos", "n_pairs", "hit_lift",
                                 "O_ho_identity")}


def init(g):
    G_.update(g)


def strip(r, npairs=25):
    r = dict(r)
    if "pairs" in r:
        r["pairs"] = sorted(r["pairs"], key=lambda p: -p["nA_ho"])[:npairs]
    return r


def main():
    t0 = time.time()
    voy = C.voynich()
    fit_blocks, strata = C.split_blocks(voy)
    C.set_fit(voy, fit_blocks)
    herb = [dict(t) for t in voy if t["se"] == "herbal"]
    out = {"prereg": "scripts75/PREREG75_AB_MAPPING.md", "params": {
        "K": C.K, "MAXA": C.MAXA, "MAXB": C.MAXB, "TOPN": C.TOPN, "NCAND": C.NCAND, "MIN_GAIN": C.MIN_GAIN,
        "TOPEVAL": C.TOPEVAL, "MINC": C.MINC, "N_PARTNER": C.N_PARTNER, "N_LABEL": N_LABEL, "N_SHUF": N_SHUF,
        "N_TIMM": N_TIMM}}
    out["split"] = {"fit_blocks": sorted(fit_blocks), "strata": strata,
                    "tokens": {s: {f: sum(1 for t in voy if t["side"] == s and t["fit"] == f) for f in (True, False)}
                               for s in "AB"},
                    "herbal_tokens": {s: {f: sum(1 for t in herb if t["side"] == s and t["fit"] == f)
                                          for f in (True, False)} for s in "AB"}}
    # audit's counts re-measured (voynich_all = every locus; running = paragraph text)
    chk = {}
    for view in ("voynich_all", "voynich_running"):
        c = collections.Counter((t["w"], t["cu"]) for t in L.load_corpus(view, version=C.VERSION))
        chk[view] = {w: {"A": c[(w, "A")], "B": c[(w, "B")]} for w in
                     "chedy shedy qokeedy otedy chor shor cthy cthol".split()}
    out["audit_counts"] = chk
    log("split", out["split"]["tokens"], out["split"]["herbal_tokens"])

    # ---------------- Voynich main
    res = {}
    for name, toks in (("pooled", voy), ("herbal", herb)):
        r = C.run_pair(toks)
        res[name] = r
        log(name, r["rules"], "G", round(r["G"], 4), "drho", round(r["delta_rho"], 3),
            "Cnb", r["C_nb"], "Cpos", r["C_pos"], "pairs", r["n_pairs"])
    # stability: learn on HO
    for name, toks in (("pooled", voy), ("herbal", herb)):
        sw = [dict(t, fit=not t["fit"]) for t in toks]
        rr, _ = C.learn(C.counts(sw, "A", True), C.counts(sw, "B", True))
        a, b = set(res[name]["rules"]), {C.rule_str(x) for x in rr}
        res[name]["rules_learned_on_HO"] = sorted(b)
        res[name]["jaccard_fit_vs_ho"] = len(a & b) / len(a | b) if a | b else float("nan")
    a, b = set(res["pooled"]["rules"]), set(res["herbal"]["rules"])
    out["jaccard_pooled_vs_herbal"] = len(a & b) / len(a | b) if a | b else float("nan")
    # rule table: per rule, top changed A types (all A tokens) with A/B counts
    cA_all, cB_all = C.counts(voy, "A", None), C.counts(voy, "B", None)
    for name in ("pooled", "herbal"):
        rules = [(r[0], tuple(r[1]), tuple(r[2])) for r in res[name]["rules_raw"]]
        tab = []
        for i, r in enumerate(rules):
            ex = []
            for w, k in cA_all.most_common():
                fw = C.apply_rules(rules, w)
                if fw != w and C.apply_rules([x for x in rules if x != r], w) != fw:
                    ex.append({"A": ".".join(w), "B": ".".join(fw), "nA": k, "nB_of_image": cB_all[fw],
                               "nB_of_A": cB_all[w], "nA_of_image": cA_all[fw]})
                if len(ex) >= 6:
                    break
            tab.append({"rule": C.rule_str(r), "examples": ex})
        res[name]["rule_table"] = tab
    # hand-3 stars cell (exploratory): pooled-FIT rules applied to all its pages
    cell = [dict(t, fit=False) for t in voy if t["hd"] == "3" and t["se"] == "stars"]
    rules_p = [(r[0], tuple(r[1]), tuple(r[2])) for r in res["pooled"]["rules_raw"]]
    out["hand3_stars_cell"] = C.evaluate(cell, rules_p, cA_fit=C.counts(cell, "A", None))
    out["hand3_stars_cell"]["pairs"] = out["hand3_stars_cell"].get("pairs", [])[:25]
    log("hand3 cell", out["hand3_stars_cell"]["G"], out["hand3_stars_cell"].get("C_nb"))

    # ---------------- controls
    nA, nB = nAB(voy)
    ctrl = {}
    wa = text_words("latin_bede", 0, nA)
    wb = text_words("latin_bede", OFFSET, nB)
    specs = {
        "PC-L": (lang_pair(voy, wa, [latin_medieval(w) for w in wb]), PLANT_L),
        "PC-I": (lang_pair(voy, text_words("italian_prose", 0, nA),
                           [italian_respell(w) for w in text_words("italian_prose", OFFSET, nB)]), PLANT_I),
        "PC-V": (pcv_tokens(voy, fit_blocks), PLANT_V),
        "PC-Vh": (pcv_tokens(voy, fit_blocks, herbal_only=True), PLANT_V),
        "NC-U": (lang_pair(voy, english_words(nA), text_words("italian_prose", 0, nB)), None),
        "NC-R": (lang_pair(voy, wa, text_words("italian_dante", 0, nB)), None),
        "S-enc": (lang_pair(voy, wa, substitution(wb, 1)), None),
    }
    ctrl_tokens = {}
    for name, (toks, plant) in specs.items():
        r = C.run_pair(toks)
        if plant:
            learned = [(x[0], tuple(x[1]), tuple(x[2])) for x in r["rules_raw"]]
            r["recovery"] = C.recovered(learned, plant)
            r["n_recovered"] = sum(1 for x in r["recovery"] if x["recovered_by"])
        ctrl[name] = r
        ctrl_tokens[name] = toks
        log(name, r["rules"], "G", round(r["G"], 4), "Cnb z", r["C_nb"].get("z"), "Cpos z", r["C_pos"].get("z"),
            "rec", r.get("n_recovered"))

    # ---------------- seeded nulls (3 processes)
    g = {"pooled": voy, "herbal": herb, "voy": voy,
         "rules_pooled": [(r[0], tuple(r[1]), tuple(r[2])) for r in res["pooled"]["rules_raw"]],
         "rules_herbal": [(r[0], tuple(r[1]), tuple(r[2])) for r in res["herbal"]["rules_raw"]]}
    for name in ("PC-L", "PC-I", "PC-V", "PC-Vh", "NC-U"):
        g[name] = ctrl_tokens[name]
        g["rules_" + name] = [(r[0], tuple(r[1]), tuple(r[2])) for r in ctrl[name]["rules_raw"]]
    with Pool(NPROC, initializer=init, initargs=(g,)) as pool:
        lab = pool.map(w_label, [(s, 7800 + i) for s in ("pooled", "herbal") for i in range(N_LABEL)], chunksize=4)
        log("label perms done")
        shf = pool.map(w_shuf, [(s, 7900 + i) for s in ("pooled", "herbal", "PC-L", "PC-I", "PC-V", "PC-Vh", "NC-U")
                                for i in range(N_SHUF)], chunksize=4)
        log("shuffles done")
        tim = pool.map(w_timm, range(N_TIMM), chunksize=2)
        log("timm done")
    nulls = {}
    for s in ("pooled", "herbal"):
        Gs = [x[2] for x in lab if x[0] == s]
        Ds = [x[3] for x in lab if x[0] == s]
        nulls[s] = {"label_G": C.zsumm(res[s]["G"], Gs), "label_delta_rho": C.zsumm(res[s]["delta_rho"], Ds),
                    "label_R_closed": C.zsumm(res[s]["R_closed"], [x[4] for x in lab if x[0] == s]),
                    "label_n_rules_mean": float(np.mean([x[5] for x in lab if x[0] == s]))}
    for s in ("pooled", "herbal", "PC-L", "PC-I", "PC-V", "PC-Vh", "NC-U"):
        r = res[s] if s in res else ctrl[s]
        nulls.setdefault(s, {})
        nulls[s]["shuffle_C_nb"] = C.zsumm(r["C_nb"]["obs"], [x[2] for x in shf if x[0] == s])
        nulls[s]["shuffle_C_pos"] = C.zsumm(r["C_pos"]["obs"], [x[3] for x in shf if x[0] == s])
    out["nulls"] = nulls
    timm = [x[1] for x in sorted(tim)]
    zt = np.array([t["C_nb"]["z"] for t in timm], float)
    zp = np.array([t["C_pos"]["z"] for t in timm], float)
    out["NC-T"] = {"seeds": timm,
                   "C_nb_z": {"mean": float(np.nanmean(zt)), "p95": float(np.nanpercentile(zt, 95)),
                              "share_lt2": float(np.mean(~(zt >= 2)))},
                   "C_pos_z": {"mean": float(np.nanmean(zp)), "p95": float(np.nanpercentile(zp, 95)),
                               "share_lt2": float(np.mean(~(zp >= 2)))},
                   "G_mean": float(np.mean([t["G"] for t in timm])),
                   "R_closed_mean": float(np.mean([t["R_closed"] for t in timm])),
                   "delta_rho_mean": float(np.nanmean([t["delta_rho"] for t in timm]))}

    # ---------------- control verdicts
    def ctx_pass(name, which):
        r = res.get(name) or ctrl[name]
        z = r[which]["z"]
        sh = nulls[name]["shuffle_" + which]
        return bool(z == z and z >= 2 and sh.get("z", float("nan")) >= 2 and sh.get("above_all", False))
    cv = {}
    cv["PC-L"] = ctrl["PC-L"]["n_recovered"] == 2 and ctrl["PC-L"]["G"] > 0 and ctx_pass("PC-L", "C_nb")
    cv["PC-I"] = ctrl["PC-I"]["n_recovered"] >= 2 and ctrl["PC-I"]["G"] > 0 and ctx_pass("PC-I", "C_nb")
    for n in ("PC-V", "PC-Vh"):
        cv[n] = ctrl[n]["n_recovered"] >= 3 and ctrl[n]["G"] > 0 and ctx_pass(n, "C_nb") and ctx_pass(n, "C_pos")
    cv["PC-V_parts"] = {"rec": ctrl["PC-V"]["n_recovered"], "nb": ctx_pass("PC-V", "C_nb"), "pos": ctx_pass("PC-V", "C_pos")}
    cv["PC-Vh_parts"] = {"rec": ctrl["PC-Vh"]["n_recovered"], "nb": ctx_pass("PC-Vh", "C_nb"),
                         "pos": ctx_pass("PC-Vh", "C_pos")}
    cv["NC-U"] = not (ctrl["NC-U"]["C_nb"]["z"] >= 2) and not (ctrl["NC-U"]["C_pos"]["z"] >= 2)
    cv["NC-T"] = out["NC-T"]["C_nb_z"]["share_lt2"] >= 0.8 and out["NC-T"]["C_pos_z"]["share_lt2"] >= 0.8
    cv["NC-T_nb"] = out["NC-T"]["C_nb_z"]["share_lt2"] >= 0.8
    cv["NC-T_pos"] = out["NC-T"]["C_pos_z"]["share_lt2"] >= 0.8
    cv["NC-U_nb"] = not (ctrl["NC-U"]["C_nb"]["z"] >= 2)
    cv["NC-U_pos"] = not (ctrl["NC-U"]["C_pos"]["z"] >= 2)
    out["control_verdicts"] = cv

    # ---------------- Holm
    pv, extra = {}, {}
    for s in ("pooled", "herbal"):
        pv[f"P1_{s}"] = C.norm_p(nulls[s]["label_G"]["z"])
        extra[f"P1_{s}"] = nulls[s]["label_G"]["above_all"]
        pv[f"P2_{s}"] = C.norm_p(nulls[s]["label_delta_rho"]["z"])
        extra[f"P2_{s}"] = nulls[s]["label_delta_rho"]["above_all"]
        for P, which in (("P3", "C_nb"), ("P4", "C_pos")):
            pv[f"{P}_{s}"] = C.norm_p(res[s][which]["z"])
            sh = nulls[s]["shuffle_" + which]
            extra[f"{P}_{s}"] = bool(sh.get("z", float("nan")) >= 2 and sh.get("above_all", False))
    hm = C.holm(pv)
    for k in hm:
        hm[k]["extra_condition"] = extra[k]
        hm[k]["pass"] = bool(hm[k]["reject"] and extra[k])
    out["holm"] = hm

    # ---------------- verdict
    ctx_nb_valid = cv["PC-L"] and cv["PC-I"] and cv["PC-V_parts"]["nb"] and cv["NC-U_nb"] and cv["NC-T_nb"]
    ctx_pos_valid = cv["PC-V_parts"]["pos"] and cv["NC-U_pos"] and cv["NC-T_pos"]
    herb_powered = cv["PC-Vh"]
    P = {k: v["pass"] for k, v in hm.items()}
    beats_timm = res["pooled"]["C_nb"]["z"] > out["NC-T"]["C_nb_z"]["p95"]
    if not ctx_nb_valid:
        verdict = "INCONCLUSIVE (neighbour test not certified by its controls)"
    elif (P["P1_pooled"] and P["P2_pooled"] and P["P3_pooled"] and (P["P4_pooled"] or not ctx_pos_valid)
          and (P["P3_herbal"] or not herb_powered) and beats_timm):
        verdict = "REWRITE SUPPORTED" + ("" if P["P3_herbal"] else " (pooled only; herbal underpowered)")
    elif not P["P3_pooled"] and not P["P4_pooled"] and (not herb_powered or (not P["P3_herbal"] and not P["P4_herbal"])):
        verdict = "SEPARATE VOCABULARIES FAVORED"
    elif P["P1_pooled"] or P["P2_pooled"]:
        verdict = "FREQUENCY-LEVEL MAPPING ONLY"
    else:
        verdict = "INCONCLUSIVE"
    out["verdict"] = {"verdict": verdict, "ctx_nb_certified": ctx_nb_valid, "ctx_pos_certified": ctx_pos_valid,
                      "herbal_powered": herb_powered, "pooled_C_nb_z_beats_NC-T_p95": bool(beats_timm)}
    out["voynich"] = {k: strip(v) for k, v in res.items()}
    out["controls"] = {k: strip(v) for k, v in ctrl.items()}
    out["runtime_s"] = time.time() - t0
    C.jdump(out, C.RES / "ab_mapping.json")
    log("VERDICT", verdict, json.dumps(cv))


if __name__ == "__main__":
    main()
