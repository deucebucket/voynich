#!/usr/bin/env python3
"""Round 19, test 1: doubling (#45).  Criteria: results19/criteria.json (test1_doubling).

  python3 scripts19/10_doubling.py controls   # language controls + positive controls -> results19/doubling_controls.json
  python3 scripts19/10_doubling.py voynich    # -> results19/doubling_voynich.json   (run after controls)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common19 import *  # noqa
from common19 import _G

NSEEDS = 100
SEED0 = 191000
NAMED = ["chol", "qokeedy", "qokedy", "qokeey", "chor", "shol", "dy", "daiin", "chedy", "ol", "shedy", "aiin", "or", "ar", "okeey", "qokain", "qokal", "okaiin", "ain"]


def expected_by_word(T, pagemask=None):
    P = np.bincount(T.pg[:-1][T.M], minlength=T.npages).astype(float)
    N = np.bincount(T.pg, minlength=T.npages).astype(float)
    key = T.pg * T.V + T.wid
    u, c = np.unique(key, return_counts=True)
    pgu, wu = u // T.V, u % T.V
    Nu = N[pgu]
    coef = np.where(Nu > 1, P[pgu] * c * (c - 1) / np.maximum(Nu * (Nu - 1), 1), 0.0)
    if pagemask is not None:
        coef = coef * pagemask[pgu]
    return np.bincount(wu, weights=coef, minlength=T.V)


def dstats(T, wid, submasks=None):
    eq = T.M & (wid[:-1] == wid[1:])
    idx = np.nonzero(eq)[0]
    r = {"n_doubles": int(len(idx))}
    O = np.bincount(wid[idx], minlength=T.V)
    # runs of identical words (in pairs)
    e = np.concatenate([[0], eq.astype(np.int8), [0]])
    d = np.diff(e)
    st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
    rl = en - st + 1  # tokens in run
    r["runs2"], r["runs3"], r["runs4p"] = int((rl == 2).sum()), int((rl == 3).sum()), int((rl >= 4).sum())
    n2 = r["runs2"] + r["runs3"] + r["runs4p"]
    n3 = r["runs3"] + r["runs4p"]
    r["p3_given_2"] = n3 / n2 if n2 else float("nan")
    r["p4_given_3"] = r["runs4p"] / n3 if n3 else float("nan")
    # position of the pair in the line
    if len(idx):
        li, lf = T.li[idx], T.lf[idx + 1]
        r["pos_init_only"] = int((li & ~lf).sum())
        r["pos_final_only"] = int((lf & ~li).sum())
        r["pos_mid"] = int((~li & ~lf).sum())
        r["pos_both"] = int((li & lf).sum())
    else:
        r.update(pos_init_only=0, pos_final_only=0, pos_mid=0, pos_both=0)
    # near copies
    nr1 = T.M & T.near(wid[:-1], wid[1:])
    r["near_adj_rate"] = float(nr1.sum() / max(1, T.M.sum()))
    r["exact_adj_rate"] = float(len(idx) / max(1, T.M.sum()))
    flag = np.zeros(T.n, dtype=bool)
    for o in (1, 2, 3):
        nr = T.po[o] & T.near(wid[:-o], wid[o:])
        flag[:-o] |= nr
        flag[o:] |= nr
    D = np.zeros(T.n, dtype=bool)
    D[:-1] |= eq
    D[1:] |= eq
    r["near_around_doubles"] = float(flag[D].mean()) if D.sum() else float("nan")
    r["near_flag_base"] = float(flag.mean())
    # doubles that have a near neighbour (count)
    Osub = {}
    if submasks:
        for k, m in submasks.items():
            sel = idx[m[T.pg[idx]]]
            Osub[k] = np.bincount(wid[sel], minlength=T.V)
    return r, O, Osub


def _seed_worker(s):
    T, subs, Esub, pairs = _G["T"], _G["subs"], _G["Esub"], _G["pairs"]
    wid = shuffled_wid(T, SEED0 + s)
    r, O, Osub = dstats(T, wid, subs)
    r["rho"] = rho_pairs(Osub, Esub, pairs)
    r["repl"] = repl_stats(Osub, Esub, pairs)
    return r, O


def rho_pairs(Osub, Esub, pairs):
    out = {}
    for a, b in pairs:
        m = (Esub[a] >= 1) & (Esub[b] >= 1)
        sa = np.log2((Osub[a] + .5) / (Esub[a] + .5))[m]
        sb = np.log2((Osub[b] + .5) / (Esub[b] + .5))[m]
        out[f"{a}|{b}"] = spearman(sa, sb)
        out[f"nwords:{a}|{b}"] = int(m.sum())
    return out


def repl_stats(Osub, Esub, pairs):
    """Supplementary (amendment 2): discover in subset a, replicate in subset b.
    selection: E_a >= 0.5, O_a >= 2, O_a/E_a >= 1.5 ; statistic: sum O_b / sum E_b over the selected words."""
    out = {}
    for a, b in pairs:
        for x, y in ((a, b), (b, a)):
            sel = (Esub[x] >= 0.5) & (Osub[x] >= 2) & (Osub[x] >= 1.5 * Esub[x])
            ey = Esub[y][sel].sum()
            out[f"{x}->{y}"] = float(Osub[y][sel].sum() / ey) if ey > 0 else float("nan")
            out[f"nsel:{x}->{y}"] = int(sel.sum())
    return out


def analyze(T, name, subsets=True, named=NAMED, planted=None):
    T.po = {o: T.pair_ok(o) for o in (1, 2, 3)}
    subs, pairs = {}, []
    if subsets == "halves":
        h = (np.arange(T.npages) % 2 == 0)
        subs = {"h1": h, "h2": ~h}
        pairs = [("h1", "h2")]
    if subsets is True:
        first = np.zeros(T.npages, dtype=np.int64)
        first[T.pg[::-1]] = np.arange(T.n)[::-1]
        pcu, pse = T.cu[first], T.se[first]
        subs = {"A": pcu == "A", "B": pcu == "B", "herbal": pse == "herbal", "stars": pse == "stars", "biological": pse == "biological"}
        pairs = [("A", "B"), ("herbal", "stars"), ("herbal", "biological"), ("stars", "biological")]
    Esub = {k: expected_by_word(T, m) for k, m in subs.items()}
    set_globals(T=T, subs=subs, Esub=Esub, pairs=pairs)
    real, O, Osub = dstats(T, T.wid, subs)
    real["rho"] = rho_pairs(Osub, Esub, pairs)
    real["repl"] = repl_stats(Osub, Esub, pairs)
    rows = [_seed_worker(s) for s in range(NSEEDS)]
    out = {"name": name, "n_tokens": int(T.n), "usable_pairs": int(T.M.sum()), "n_seeds": NSEEDS, "seed0": SEED0}
    sc = {}
    for k in ["n_doubles", "runs2", "runs3", "runs4p", "p3_given_2", "p4_given_3", "pos_init_only", "pos_final_only", "pos_mid", "pos_both",
              "near_adj_rate", "exact_adj_rate", "near_around_doubles", "near_flag_base"]:
        sc[k] = summ(real[k], [r[0][k] for r in rows])
    out["stats"] = sc
    out["T1a_verdict"] = verdict_rate(sc["n_doubles"])
    if subs:
        out["replication_supplementary"] = {k: summ(real["repl"][k], [r[0]["repl"][k] for r in rows]) for k in real["repl"] if not k.startswith("nsel")}
        out["replication_nsel"] = {k: v for k, v in real["repl"].items() if k.startswith("nsel")}
    if subsets is True:
        out["named_by_subset"] = {w: {k: {"O": int(Osub[k][T.widx[w]]), "E": float(Esub[k][T.widx[w]])} for k in subs} for w in ["chol", "qokeedy", "qokedy", "qokeey", "chor", "shol", "dy", "daiin", "chedy", "ol", "okeey", "okaiin"] if w in T.widx}
        out["rho_subsets"] = {}
        for pk in real["rho"]:
            out["rho_subsets"][pk] = summ(real["rho"][pk], [r[0]["rho"][pk] for r in rows]) if not pk.startswith("nwords") else real["rho"][pk]
        secs = [k for k in real["rho"] if not k.startswith("nwords") and k.split("|")[0] in ("herbal", "stars") and k.split("|")[1] in ("stars", "biological")]
        out["rho_section_mean"] = summ(float(np.nanmean([real["rho"][k] for k in secs])),
                                       [float(np.nanmean([r[0]["rho"][k] for k in secs])) for r in rows])
        out["random_halves_rho"] = random_halves(T)
    # per-word selectivity
    Ev = expected_by_word(T)
    Om = np.array([r[1] for r in rows], dtype=float)
    mean, sd = Om.mean(0), Om.std(0, ddof=1)
    sdf = np.maximum(sd, np.sqrt(np.maximum(Ev, 1e-9)))
    z = (O - mean) / np.maximum(sdf, 1e-9)
    tested = Ev >= 2
    over = tested & (O / np.maximum(Ev, 1e-9) >= 1.5) & (z >= 4)
    under = (Ev >= 6) & (O / np.maximum(Ev, 1e-9) <= 0.5) & (z <= -3)
    zs = (Om - mean) / np.maximum(sdf, 1e-9)
    over_s = tested & (Om / np.maximum(Ev, 1e-9) >= 1.5) & (zs >= 4)
    under_s = (Ev >= 6) & (Om / np.maximum(Ev, 1e-9) <= 0.5) & (zs <= -3)

    def row(k):
        return {"word": T.strs[k], "O": int(O[k]), "E_pagelocal": float(Ev[k]), "O_over_E": float(O[k] / Ev[k]) if Ev[k] > 0 else None,
                "shuffle_mean": float(mean[k]), "shuffle_sd": float(sd[k]), "z": float(z[k])}
    out["selectivity"] = {
        "n_tested_E_ge_2": int(tested.sum()),
        "over": sorted([row(k) for k in np.nonzero(over)[0]], key=lambda r: -r["z"]),
        "under": sorted([row(k) for k in np.nonzero(under)[0]], key=lambda r: r["z"]),
        "false_flags_per_shuffle_over": {"mean": float(over_s.sum(1).mean()), "max": int(over_s.sum(1).max())},
        "false_flags_per_shuffle_under": {"mean": float(under_s.sum(1).mean()), "max": int(under_s.sum(1).max())},
        "named": [row(T.widx[w]) for w in named if w in T.widx],
        "top_by_O": sorted([row(k) for k in np.argsort(-O)[:25]], key=lambda r: -r["O"]),
    }
    if planted is not None:
        pk = {T.widx[w] for w in planted if w in T.widx}
        fl = set(np.nonzero(over)[0].tolist())
        out["planted_recovery"] = {"planted_n": len(pk), "flagged_planted": len(pk & fl), "recall": len(pk & fl) / max(1, len(pk)),
                                   "false_over": sorted(T.strs[k] for k in fl - pk), "n_false_over": len(fl - pk)}
    return out


def random_halves(T, n=50):
    rng = np.random.default_rng(7)
    rhos = []
    for _ in range(n):
        h = rng.random(T.npages) < 0.5
        Ea, Eb = expected_by_word(T, h), expected_by_word(T, ~h)
        r = np.nonzero(T.M & (T.wid[:-1] == T.wid[1:]))[0]
        Oa = np.bincount(T.wid[r][h[T.pg[r]]], minlength=T.V)
        Ob = np.bincount(T.wid[r][~h[T.pg[r]]], minlength=T.V)
        m = (Ea >= 1) & (Eb >= 1)
        rhos.append(spearman(np.log2((Oa + .5) / (Ea + .5))[m], np.log2((Ob + .5) / (Eb + .5))[m]))
    return {"mean": float(np.nanmean(rhos)), "sd": float(np.nanstd(rhos)), "n_splits": n}


def verdict_rate(s):
    if s["ratio"] is None or s["z"] is None:
        return "no_events_or_no_variance"
    if s["ratio"] >= 1.10 and s["z"] >= 4:
        return "excess_supported"
    if s["ratio"] <= 0.5 and s["z"] <= -4:
        return "avoidance"
    return "no_effect"


# ------------------------------------------------------------------ generators
def plant_reduplication(p, seed):
    toks = bede_tokens()
    w = [t["w"] for t in toks]
    cnt = collections.Counter(w)
    rng = random.Random(seed)
    cls = {"ad", "est", "qui", "cum", "ut"}  # Bede words with count 318-417: page-local E >= 2 (testable)
    same = [toks[i]["ln"] == toks[i + 1]["ln"] for i in range(len(toks) - 1)]
    for i in range(len(w) - 1):
        if w[i] in cls and same[i] and rng.random() < p:
            w[i + 1] = w[i]
    return Text(tokens_like(toks, w), f"planted_redup_p{p}"), sorted(cls)


def copy_modify(seed, p_new=0.45, p_exact=0.2, win=10, decay=0.7):
    toks = bede_tokens()
    rng = random.Random(seed)
    words, pr = unigram_sampler(toks, rng)
    nrng = np.random.default_rng(seed)
    fresh = nrng.choice(len(words), size=len(toks), p=pr)
    alpha = "abcdefghilmnopqrstuvxy"
    out, page_start, cur_pg = [], 0, None
    for i, t in enumerate(toks):
        if t["pg"] != cur_pg:
            cur_pg, page_start = t["pg"], i
        pos = i - page_start
        if pos == 0 or rng.random() < p_new:
            out.append(words[fresh[i]])
            continue
        ks = list(range(1, min(win, pos) + 1))
        k = rng.choices(ks, weights=[decay ** (j - 1) for j in ks])[0]
        src = out[i - k]
        if rng.random() < p_exact:
            out.append(src)
            continue
        op = rng.choice("sid")
        j = rng.randrange(len(src))
        if op == "s":
            c = rng.choice(alpha)
            new = src[:j] + c + src[j + 1:]
        elif op == "i":
            new = src[:j] + rng.choice(alpha) + src[j:]
        else:
            new = src[:j] + src[j + 1:] if len(src) > 1 else src
        out.append(new)
    return Text(tokens_like(toks, out), "copy_modify_generator")


def controls():
    res = {"criteria": "results19/criteria.json", "texts": {}}
    for n in LANG:
        T = load_text(n)
        res["texts"][n] = analyze(T, n, subsets="halves")
        print(n, res["texts"][n]["stats"]["n_doubles"], res["texts"][n]["T1a_verdict"], flush=True)
    T = load_text("latin_bede")
    res["texts"]["bede_unplanted_negative"] = res["texts"]["latin_bede"]
    for p, tag in [(0.35, "strong"), (0.06, "weak")]:
        Tp, cls = plant_reduplication(p, 19001)
        a = analyze(Tp, f"planted_reduplication_{tag}", subsets="halves", planted=cls)
        a["planted_class"] = cls
        res["texts"][f"PC1a_{tag}"] = a
        print(tag, a["stats"]["n_doubles"], a["planted_recovery"], flush=True)
    Tg = copy_modify(19002)
    res["texts"]["PC1b_copy_modify"] = analyze(Tg, "copy_modify", subsets="halves")
    # status
    st = {}
    lang_ok = all(res["texts"][n]["T1a_verdict"] == "avoidance" for n in LANG)
    st["language_controls_avoid_doubling"] = {"pass": lang_ok, "verdicts": {n: res["texts"][n]["T1a_verdict"] for n in LANG}}
    s = res["texts"]["PC1a_strong"]
    c = s["stats"]["n_doubles"]
    st["PC1a_strong"] = {"pass": bool(c["z"] >= 10 and c["ratio"] >= 2 and s["planted_recovery"]["recall"] >= 0.8 and s["planted_recovery"]["n_false_over"] <= 1),
                         "z": c["z"], "ratio": c["ratio"], "recall": s["planted_recovery"]["recall"], "false_over": s["planted_recovery"]["n_false_over"]}
    w = res["texts"]["PC1a_weak"]
    st["PC1a_weak_sensitivity"] = {"z": w["stats"]["n_doubles"]["z"], "ratio": w["stats"]["n_doubles"]["ratio"], "recall": w["planted_recovery"]["recall"],
                                   "false_over": w["planted_recovery"]["n_false_over"]}
    b = res["texts"]["latin_bede"]
    st["PC1a_negative_unplanted_bede"] = {"pass": b["selectivity"]["over"].__len__() <= 1 and b["T1a_verdict"] == "avoidance", "n_over": len(b["selectivity"]["over"])}
    g = res["texts"]["PC1b_copy_modify"]["stats"]
    st["PC1b_copy_modify"] = {"pass": bool(g["n_doubles"]["ratio"] >= 1.10 and g["n_doubles"]["z"] >= 4 and g["near_around_doubles"]["ratio"] >= 1.25 and g["near_around_doubles"]["z"] >= 3
                                           and g["near_adj_rate"]["ratio"] >= 1.5 and g["near_adj_rate"]["z"] >= 4),
                              "doubles": g["n_doubles"], "near_around_doubles": g["near_around_doubles"], "near_adj_rate": g["near_adj_rate"]}
    res["control_status"] = st
    res["all_pass"] = bool(lang_ok and st["PC1a_strong"]["pass"] and st["PC1a_negative_unplanted_bede"]["pass"] and st["PC1b_copy_modify"]["pass"])
    dump(res, "doubling_controls.json")
    print(json.dumps(st, indent=1, default=str))


def voynich():
    T = load_text("voynich_running")
    a = analyze(T, "voynich_running")
    dump(a, "doubling_voynich.json")
    s = a["stats"]
    print({k: (s[k]["real"], s[k]["null_mean"], s[k]["z"]) for k in ["n_doubles", "near_around_doubles", "near_adj_rate"]})


if __name__ == "__main__":
    {"controls": controls, "voynich": voynich}[sys.argv[1]]()
