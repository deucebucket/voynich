#!/usr/bin/env python3
"""Round 19, test 2: line-end words, refrain, template/slot (#100).  Criteria: results19/criteria.json (test2) + amendment 3.

  python3 scripts19/20_lineend.py controls ; python3 scripts19/20_lineend.py voynich
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common19 import *  # noqa
from common19 import _G

NSEEDS = 100
SEED0 = 192000
NAMED = ["am", "dy", "daiin", "dain", "chedy", "chol", "aiin", "ar", "or", "y", "al", "ol", "s", "r"]


# ----------------------------------------------------------------- line structure
def line_struct(T):
    chg = np.nonzero(np.concatenate([[True], T.ln[1:] != T.ln[:-1]]))[0]
    lens = np.diff(np.concatenate([chg, [T.n]]))
    return chg, lens, T.pg[chg]


def slot_expect(T, slot):
    """page-local hypergeometric expectation and variance per word for slot-set `slot` (bool per token)."""
    N = np.bincount(T.pg, minlength=T.npages).astype(float)
    S = np.bincount(T.pg[slot], minlength=T.npages).astype(float)
    u, c = np.unique(T.pg * T.V + T.wid, return_counts=True)
    p, w = u // T.V, u % T.V
    Np, Sp = N[p], S[p]
    fr = c / Np
    E = np.bincount(w, weights=c * Sp / Np, minlength=T.V)
    var = np.bincount(w, weights=Sp * fr * (1 - fr) * np.where(Np > 1, (Np - Sp) / np.maximum(Np - 1, 1), 0), minlength=T.V)
    return E, var


def slot_enrich(T, slot, nseeds=NSEEDS, tag=""):
    E, var = slot_expect(T, slot)
    O = np.bincount(T.wid[slot], minlength=T.V).astype(float)
    n = np.bincount(T.wid, minlength=T.V)
    sd = np.sqrt(np.maximum(var, 1e-9))
    z = (O - E) / sd
    big = n >= 20
    enr = big & (O >= 1.5 * np.maximum(E, 1e-9)) & (z >= 4.5)
    dep = big & (O <= 0.5 * E) & (z <= -4.5)
    # empirical shuffles
    Os = np.empty((nseeds, T.V))
    flags = []
    for s in range(nseeds):
        w = shuffled_wid(T, SEED0 + 7 + s)
        Os[s] = np.bincount(w[slot], minlength=T.V)
        zs = (Os[s] - E) / sd
        flags.append(int((big & (Os[s] >= 1.5 * np.maximum(E, 1e-9)) & (zs >= 4.5)).sum() + (big & (Os[s] <= 0.5 * E) & (zs <= -4.5)).sum()))
    em, es = Os.mean(0), Os.std(0, ddof=1)

    def row(k):
        return {"word": T.strs[k], "n": int(n[k]), "O": int(O[k]), "E_pagelocal": float(E[k]), "O_over_E": float(O[k] / E[k]) if E[k] > 0 else None,
                "rate": float(O[k] / n[k]), "z": float(z[k]), "shuffle_mean": float(em[k]), "shuffle_sd": float(es[k]), "analytic_sd": float(sd[k])}
    return {"slot_tokens": int(slot.sum()), "n_tested_n_ge_20": int(big.sum()),
            "enriched": sorted([row(k) for k in np.nonzero(enr)[0]], key=lambda r: -r["z"])[:40], "n_enriched": int(enr.sum()),
            "depleted": sorted([row(k) for k in np.nonzero(dep)[0]], key=lambda r: r["z"])[:25], "n_depleted": int(dep.sum()),
            "false_flags_per_shuffled_corpus": {"mean": float(np.mean(flags)), "max": int(np.max(flags)), "n_seeds": nseeds},
            "named": [row(T.widx[w]) for w in NAMED if w in T.widx]}


# ----------------------------------------------------------------- refrain
def refrain_stats(fw, lpage, extra_words=()):
    eq = (lpage[:-1] == lpage[1:]) & (fw[:-1] == fw[1:])
    R = int(eq.sum())
    R3 = int((eq[:-1] & eq[1:]).sum())
    per = {w: int((eq & (fw[:-1] == w)).sum()) for w in extra_words}
    return R, R3, per


# ----------------------------------------------------------------- template
def _aligned(sa, la, sb, lb, mode):
    if mode == "all":
        cnt = la * lb
        off = np.cumsum(cnt) - cnt
        t = np.arange(cnt.sum()) - np.repeat(off, cnt)
        lbr = np.repeat(lb, cnt)
        ia, ib = t // lbr, t % lbr
        return np.repeat(sa, cnt) + ia, np.repeat(sb, cnt) + ib, ia == ib, None
    m = np.minimum(la, lb)
    off = np.cumsum(m) - m
    ar = np.arange(m.sum()) - np.repeat(off, m)
    pid = np.repeat(np.arange(len(m)), m)
    if mode == "start":
        return np.repeat(sa, m) + ar, np.repeat(sb, m) + ar, None, pid
    return np.repeat(sa + la - 1, m) - ar, np.repeat(sb + lb - 1, m) - ar, None, pid


def template_stats(T, wid, starts, lens, lpage):
    nl = len(starts)
    out = {}

    def pairs(g):
        ka = np.arange(nl - g)
        ka = ka[lpage[:-g] == lpage[g:]]
        return ka, ka + g
    ka, kb = pairs(1)
    sa, la, sb, lb = starts[ka], lens[ka], starts[kb], lens[kb]
    A, B, same, _ = _aligned(sa, la, sb, lb, "all")
    nr = T.near(wid[A], wid[B], True)
    rs, ro = nr[same].mean(), nr[~same].mean()
    out["rate_same_gap1"], out["rate_other_gap1"] = float(rs), float(ro)
    out["S1"] = float(rs / ro) if ro > 0 else float("nan")
    A, B, _, pid = _aligned(sa, la, sb, lb, "start")
    hit = T.near(wid[A], wid[B], True)
    cnt = np.bincount(pid[hit], minlength=len(ka))
    ok2 = np.minimum(la, lb) >= 2
    out["frac_pairs_ge2_aligned"] = float((cnt[ok2] >= 2).mean()) if ok2.any() else float("nan")
    A, B, _, pid = _aligned(sa, la, sb, lb, "end")
    out["rate_endsame_gap1"] = float(T.near(wid[A], wid[B], True).mean())
    out["S1_end"] = out["rate_endsame_gap1"] / ro if ro > 0 else float("nan")
    # distant: gaps 3,4,5
    Ad, Bd = [], []
    for g in (3, 4, 5):
        if nl > g:
            k1, k2 = pairs(g)
            a, b, _, _ = _aligned(starts[k1], lens[k1], starts[k2], lens[k2], "start")
            Ad.append(a), Bd.append(b)
    if Ad:
        Ad, Bd = np.concatenate(Ad), np.concatenate(Bd)
        rd = float(T.near(wid[Ad], wid[Bd], True).mean())
    else:
        rd = float("nan")
    out["rate_same_gap3plus"] = rd
    out["S2"] = float(rs / rd) if rd and rd > 0 else float("nan")
    out["rate_all_gap1"] = float(nr.mean())
    return out


def line_order(T, starts, lens, lpage, rng):
    nl = len(starts)
    o = np.lexsort((rng.random(nl), lpage))
    lo = lens[o]
    off = np.cumsum(lo) - lo
    tok = np.repeat(starts[o], lo) + (np.arange(T.n) - np.repeat(off, lo))
    return o, tok, off, lo


def _seed(s):
    T, starts, lens, lpage = _G["T"], _G["ls"][0], _G["ls"][1], _G["ls"][2]
    rng = np.random.default_rng(SEED0 + 100 + s)
    o, tok, off, lo = line_order(T, starts, lens, lpage, rng)
    r = {}
    fw = T.wid[starts + lens - 1]
    fi = T.wid[starts]
    R, R3, per = refrain_stats(fw[o], lpage, _G["named_ids"])
    r["R"], r["R3"], r["R_per"] = R, R3, per
    Ri, Ri3, _ = refrain_stats(fi[o], lpage)
    r["Rinit"], r["Rinit3"] = Ri, Ri3
    wl = shuffled_wid(T, SEED0 + 300 + s, "within_line")
    tw = template_stats(T, wl, starts, lens, lpage)
    tl = template_stats(T, T.wid[tok], off, lo, lpage)
    r["tpl_wl"], r["tpl_lo"] = tw, tl
    return r


def analyze(T, name, planted_words=None):
    starts, lens, lpage = line_struct(T)
    lastmask = np.zeros(T.n, dtype=bool)
    lastmask[starts + lens - 1] = True
    out = {"name": name, "n_tokens": int(T.n), "n_lines": int(len(starts)), "lf_flag_mismatch": int((lastmask != T.lf).sum())}
    out["T2a_line_final"] = slot_enrich(T, lastmask)
    out["T2a_para_final"] = slot_enrich(T, T.para_final())
    named_ids = [T.widx[w] for w in NAMED if w in T.widx]
    set_globals(T=T, ls=(starts, lens, lpage), named_ids=named_ids)
    rows = pmap(_seed, range(NSEEDS))
    fw = T.wid[starts + lens - 1]
    fi = T.wid[starts]
    R, R3, per = refrain_stats(fw, lpage, named_ids)
    Ri, Ri3, _ = refrain_stats(fi, lpage)
    out["T2b_refrain"] = {"R": summ(R, [r["R"] for r in rows]), "R3": summ(R3, [r["R3"] for r in rows]),
                          "R_line_initial": summ(Ri, [r["Rinit"] for r in rows]), "R3_line_initial": summ(Ri3, [r["Rinit3"] for r in rows]),
                          "per_word": {T.strs[w]: summ(per[w], [r["R_per"][w] for r in rows]) for w in named_ids}}
    b = out["T2b_refrain"]["R"]
    out["T2b_verdict"] = "refrain_supported" if (b["ratio"] and b["z"] is not None and b["ratio"] >= 1.3 and b["z"] >= 4) else "no_refrain"
    real_w = template_stats(T, T.wid, starts, lens, lpage)
    tp = {}
    for k in real_w:
        tp[k] = {"within_line_null": summ(real_w[k], [r["tpl_wl"][k] for r in rows]), "line_order_null": summ(real_w[k], [r["tpl_lo"][k] for r in rows])}
    out["T2c_template"] = tp
    s1, s2 = tp["S1"]["within_line_null"], tp["S2"]["line_order_null"]
    p1 = bool(s1["ratio"] and s1["z"] is not None and s1["ratio"] >= 1.3 and s1["z"] >= 4)
    p2 = bool(s2["ratio"] and s2["z"] is not None and s2["ratio"] >= 1.3 and s2["z"] >= 4)
    out["T2c_verdict"] = "template_supported" if (p1 and p2) else ("alignment_without_locality" if p1 else "weak_or_none")
    out["T2c_parts"] = {"S1_pass": p1, "S2_pass": p2}
    if planted_words:
        ids = [T.widx[w] for w in planted_words if w in T.widx]
        en = {r["word"] for r in out["T2a_line_final"]["enriched"]}
        out["planted_flagged_line_final"] = {w: (w in en) for w in planted_words}
    return out


# ----------------------------------------------------------------- generators
def _words_pool(toks, minc=3):
    c = collections.Counter(t["w"] for t in toks)
    ws = sorted(w for w, n in c.items() if n >= minc)
    return ws


def lines_by_page(toks):
    """list of (page, [token indices]) in order"""
    out, cur, key = [], [], None
    for i, t in enumerate(toks):
        if t["ln"] != key:
            if cur:
                out.append(cur)
            cur, key = [], t["ln"]
        cur.append(i)
    out.append(cur)
    return out


def plant_refrain(seed):
    toks = bede_tokens()
    rng = random.Random(seed)
    c = collections.Counter(t["w"] for t in toks)
    ref = rng.sample(sorted(w for w, n in c.items() if 20 <= n <= 60), 3)
    w = [t["w"] for t in toks]
    lines = lines_by_page(toks)
    k = 0
    while k < len(lines):
        if rng.random() < 0.10:
            L_ = rng.randint(3, 8)
            word = rng.choice(ref)
            pg = toks[lines[k][0]]["pg"]
            j = k
            while j < len(lines) and j < k + L_ and toks[lines[j][0]]["pg"] == pg:
                w[lines[j][-1]] = word
                j += 1
            k = j
        else:
            k += 1
    return Text(tokens_like(toks, w), "planted_refrain"), ref


def plant_enrich(seed, p=0.06):
    toks = bede_tokens()
    rng = random.Random(seed)
    X = "sed"
    w = [t["w"] for t in toks]
    for ln in lines_by_page(toks):
        if rng.random() < p:
            w[ln[-1]] = X
    return Text(tokens_like(toks, w), "planted_enrichment_only"), [X]


def plant_template(seed, f, drift=0.15, static=False):
    toks = bede_tokens()
    rng = random.Random(seed)
    pool = _words_pool(toks, 3)
    w = [t["w"] for t in toks]
    lines = lines_by_page(toks)
    maxl = 14
    cur_pg, frame = None, None
    for ln in lines:
        pg = toks[ln[0]]["pg"]
        if pg != cur_pg:
            cur_pg, frame = pg, [rng.choice(pool) for _ in range(maxl)]
        elif not static:
            frame = [rng.choice(pool) if rng.random() < drift else x for x in frame]
        for k, i in enumerate(ln):
            w[i] = frame[min(k, maxl - 1)] if rng.random() < f else rng.choice(pool)
    return Text(tokens_like(toks, w), f"planted_template_f{f}{'_static' if static else ''}")


def controls():
    res = {"texts": {}}
    for n in LANG:
        for seg in ("pseudo", "natural"):
            T = load_text(n, seg)
            res["texts"][f"{n}:{seg}"] = analyze(T, f"{n}:{seg}")
            print(n, seg, res["texts"][f"{n}:{seg}"]["T2b_verdict"], res["texts"][f"{n}:{seg}"]["T2c_verdict"], flush=True)
    T, ref = plant_refrain(19101)
    res["texts"]["PC2a_refrain"] = analyze(T, "PC2a", planted_words=ref)
    res["texts"]["PC2a_refrain"]["planted"] = ref
    T, X = plant_enrich(19102)
    res["texts"]["PC2b_enrich_only"] = analyze(T, "PC2b", planted_words=X)
    for f, tag in [(0.6, "strong"), (0.15, "weak")]:
        res["texts"][f"PC2c_{tag}"] = analyze(plant_template(19103, f), f"PC2c_{tag}")
    res["texts"]["PC2c_static"] = analyze(plant_template(19104, 0.6, static=True), "PC2c_static")
    st = {}
    a = res["texts"]["PC2a_refrain"]
    st["PC2a"] = {"pass": bool(a["T2b_refrain"]["R"]["z"] >= 8 and a["T2b_refrain"]["R"]["ratio"] >= 2 and all(a["planted_flagged_line_final"].values())),
                  "R": a["T2b_refrain"]["R"], "planted_flagged": a["planted_flagged_line_final"]}
    b = res["texts"]["PC2b_enrich_only"]
    st["PC2b"] = {"pass": bool(all(b["planted_flagged_line_final"].values()) and b["T2b_verdict"] == "no_refrain"), "R": b["T2b_refrain"]["R"], "planted_flagged": b["planted_flagged_line_final"]}
    c = res["texts"]["PC2c_strong"]
    s1, s2 = c["T2c_template"]["S1"]["within_line_null"], c["T2c_template"]["S2"]["line_order_null"]
    st["PC2c_strong"] = {"pass": bool(s1["ratio"] >= 1.3 and s1["z"] >= 8 and s2["ratio"] >= 1.3 and s2["z"] >= 8), "S1": s1, "S2": s2}
    for t in ("PC2c_weak", "PC2c_static"):
        d = res["texts"][t]
        st[t] = {"info_only": True, "S1": d["T2c_template"]["S1"]["within_line_null"], "S2": d["T2c_template"]["S2"]["line_order_null"], "verdict": d["T2c_verdict"]}
    neg = {}
    for n in LANG:
        d = res["texts"][f"{n}:pseudo"]
        neg[n] = {"template": d["T2c_verdict"], "refrain": d["T2b_verdict"], "R_ratio": d["T2b_refrain"]["R"]["ratio"], "R_z": d["T2b_refrain"]["R"]["z"],
                  "false_flags_line_final": d["T2a_line_final"]["false_flags_per_shuffled_corpus"]["mean"], "n_enriched": d["T2a_line_final"]["n_enriched"]}
    st["language_controls_pseudo"] = {"pass": bool(all(v["template"] != "template_supported" for v in neg.values())), "detail": neg}
    res["control_status"] = st
    res["all_pass"] = bool(st["PC2a"]["pass"] and st["PC2b"]["pass"] and st["PC2c_strong"]["pass"] and st["language_controls_pseudo"]["pass"])
    dump(res, "lineend_controls.json")
    print(json.dumps({k: v.get("pass", v) if isinstance(v, dict) and "pass" in v else "info" for k, v in st.items()}), res["all_pass"])


def voynich():
    T = load_text("voynich_running")
    a = analyze(T, "voynich_running")
    dump(a, "lineend_voynich.json")
    print(a["T2b_verdict"], a["T2c_verdict"])


if __name__ == "__main__":
    {"controls": controls, "voynich": voynich}[sys.argv[1]]()
