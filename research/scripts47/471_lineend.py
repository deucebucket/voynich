#!/usr/bin/env python3
"""Round 47 Part A: line-end mechanics in the real manuscript (prereg scripts47/PREREG47_LINE_HYBRIDS.md).

A1 image gap after the last word (round-22 line boxes, 90 pages) by line-final class, with a
   planted-effect power control; A2 text fullness before the last word, with margin-rule (P+),
   positional-marker (PM) and plain (P0) controls on the shuffled Voynich; A3 last-word length;
   A4 X-m vs X-(i)(i)n/-r/-l partners and full-form depletion; A5 line-initial length / gallows,
   plus the image x0 check; line-end controls: German Herbarium (1485 print) and a simulated
   abbreviating scribe on Bede (S+) and a plain-wrap scribe (S0).

  python3 scripts47/471_lineend.py     -> results47/lineend.json
"""
import sys, json, re, random, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common47 as C47  # noqa: E402

C = C47.C
L = C.L
BASE = C47.BASE
OUT = C47.RES / "lineend.json"
N_PERM = 2000
N_BOOT = 2000
N_PLANT = 200
PLANT_PERM = 500
FULL_FORMS = (["n"], ["i", "n"], ["i", "i", "n"], ["r"], ["l"], ["i", "r"])
HERB = (BASE / "ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/"
        "gaskell_bowern_2022/data/meaningful/texts/Historical - German - Technical - German Herbarium.txt")
HERB_ABBR = {"d", "dz", "od", "vn", "vñ", "wz"}
HERB_MARKS = set("ăãõũŭǔūűû")


def diff_mean(vals, labels, a="G", b="O"):
    vals, labels = np.asarray(vals, float), np.asarray(labels)
    ma, mb = labels == a, labels == b
    if ma.sum() < 3 or mb.sum() < 3:
        return float("nan")
    return float(vals[ma].mean() - vals[mb].mean())


# ------------------------------------------------------------------ A1 image
def image_lines(tokens, rows):
    man = json.load(open(BASE / "results22/work/voynich_manifest.json"))
    byln = {r["ln"]: r for r in rows}
    out = []
    for pg in man["pages"]:
        recs = []
        for ln in pg["lines"]:
            r = byln.get(ln["id"])
            if r is None or not r["eligible"]:
                continue
            idx = r["idx"]
            units = sum(len(tokens[i]["u"]) for i in idx)
            w = (ln["x1"] - ln["x0"]) / (units + len(idx) - 1)
            recs.append(dict(ln=ln["id"], pg=pg["id"], x0=ln["x0"], x1=ln["x1"], w=w, cls=r["cls"],
                             par=tokens[idx[0]].get("par"), lastlen=len(tokens[idx[-1]]["u"]),
                             first_gal=tokens[idx[0]]["u"][0] in C47.GALLOWS, pi_first=r["pi_first"]))
        if len(recs) < 3:
            continue
        E = float(np.percentile([x["x1"] for x in recs], 90))
        L0 = float(np.percentile([x["x0"] for x in recs], 10))
        # local edge: max x1 over neighbours in the same paragraph (manifest order)
        for i, x in enumerate(recs):
            nb = [recs[j]["x1"] for j in (i - 1, i, i + 1) if 0 <= j < len(recs) and recs[j]["par"] == x["par"]]
            x["E"], x["L0"], x["Eloc"] = E, L0, max(nb)
            x["gap"] = max(0.0, E - x["x1"]) / x["w"]
            x["gap_loc"] = max(0.0, x["Eloc"] - x["x1"]) / x["w"]
            x["room_before"] = x["gap"] + x["lastlen"]
            x["indent"] = (x["x0"] - L0) / x["w"]
        out += recs
    return out


def a1(tokens, rows):
    allrecs = image_lines(tokens, rows)
    recs = [x for x in allrecs if x["indent"] <= 3.0]
    pages = [x["pg"] for x in recs]
    labels = np.array([x["cls"] for x in recs])
    res = {"n_lines_boxed_eligible": len(allrecs), "n_lines_used": len(recs), "n_pages": len(set(pages)),
           "class_counts": dict(collections.Counter(labels.tolist()))}
    for key in ("gap", "gap_loc", "room_before"):
        v = np.array([x[key] for x in recs])
        res[key] = C47.perm_within_page(lambda lab: diff_mean(v, lab), labels, pages, N_PERM, 4711)
        res[key]["mean_by_class"] = {c: float(v[labels == c].mean()) for c in ("G", "Y", "O")}
        res[key]["G_minus_Y"] = diff_mean(v, labels, "G", "Y")
    # gap terciles: G share in fullest / middle / emptiest third
    g = np.array([x["gap"] for x in recs])
    q = np.quantile(g, [1 / 3, 2 / 3])
    terc = np.digitize(g, q)
    res["G_share_by_gap_tercile (0=fullest)"] = [float((labels[terc == t] == "G").mean()) for t in range(3)]
    # m and g separately
    res["gap_mean_by_last_unit"] = {}
    for u in ("m", "g", "y", "n", "l", "r", "s", "d", "o"):
        sel = [x["gap"] for x, r in zip(recs, recs) if tokens_last_unit(tokens, rows, x["ln"]) == u]
        if sel:
            res["gap_mean_by_last_unit"][u] = {"n": len(sel), "mean_gap": float(np.mean(sel))}
    # power control
    res["power_control"] = power(g, labels, pages)
    # A5 image: indentation of lines whose first word starts with a gallows (non-paragraph-initial)
    rec5 = [x for x in allrecs if not x["pi_first"]]
    v5 = np.array([x["indent"] for x in rec5])
    lab5 = np.array(["G" if x["first_gal"] else "O" for x in rec5])
    res["A5_image_indent_gallows_first"] = C47.perm_within_page(lambda lab: diff_mean(v5, lab), lab5,
                                                                [x["pg"] for x in rec5], N_PERM, 4715)
    res["A5_image_indent_gallows_first"]["n_gallows_first"] = int((lab5 == "G").sum())
    return res, recs


_LASTU = {}


def tokens_last_unit(tokens, rows, ln):
    if not _LASTU:
        for r in rows:
            _LASTU[r["ln"]] = tokens[r["idx"][-1]]["u"][-1]
    return _LASTU.get(ln)


def power(gap, labels, pages):
    share = float((labels == "G").mean())
    x = -(gap - gap.mean()) / gap.std()
    q = np.quantile(gap, [1 / 3, 2 / 3])
    terc = np.digitize(gap, q)

    def fit(b):
        lo, hi = -20.0, 20.0
        for _ in range(60):
            a = (lo + hi) / 2
            p = 1 / (1 + np.exp(-(a + b * x)))
            lo, hi = (a, hi) if p.mean() < share else (lo, a)
        p = 1 / (1 + np.exp(-(a + b * x)))
        pf, pe = p[terc == 0].mean(), p[terc == 2].mean()
        return p, (pf / (1 - pf)) / (pe / (1 - pe))

    lo, hi = 0.0, 5.0
    for _ in range(50):
        b = (lo + hi) / 2
        _, orr = fit(b)
        lo, hi = (b, hi) if orr < 2.0 else (lo, b)
    p, orr = fit(b)
    rng = np.random.default_rng(4712)
    zs = []
    for k in range(N_PLANT):
        lab = np.where(rng.random(len(p)) < p, "G", "O")
        r = C47.perm_within_page(lambda l_: diff_mean(gap, l_), lab, pages, PLANT_PERM, 47120 + k)
        zs.append(r["z"])
    zs = np.array(zs)
    return {"planted_odds_ratio_full_vs_empty_third": float(orr), "slope": float(b), "G_share": share,
            "n_plants": N_PLANT, "perms_per_plant": PLANT_PERM, "detect_rate_z_le_-2": float(np.mean(zs <= -2)),
            "z_mean": float(np.nanmean(zs)), "pass": bool(np.mean(zs <= -2) >= 0.8)}


# ------------------------------------------------------------------ A2-A5 text
def a2(rows, tag_seed=4721):
    E = [r for r in rows if r["eligible"]]
    v = np.array([r["pre"] for r in E])
    lab = np.array([r["cls"] for r in E])
    res = C47.perm_within_page(lambda l_: diff_mean(v, l_), lab, [r["pg"] for r in E], N_PERM, tag_seed)
    res["mean_pre_by_class"] = {c: float(v[lab == c].mean()) for c in ("G", "Y", "O") if (lab == c).any()}
    res["G_share"] = float((lab == "G").mean())
    res["n_lines"] = len(E)
    # G share by fullness tercile within page-normalised pre
    q = np.quantile(v, [1 / 3, 2 / 3])
    t = np.digitize(v, q)
    res["G_share_by_pre_tercile (2=fullest)"] = [float((lab[t == k] == "G").mean()) for k in range(3)]
    return res


def page_boot(pages, fn, seed):
    rng = np.random.default_rng(seed)
    up = sorted(set(pages))
    bypg = collections.defaultdict(list)
    for i, p in enumerate(pages):
        bypg[p].append(i)
    vals = []
    for _ in range(N_BOOT):
        pick = rng.choice(len(up), len(up), replace=True)
        idx = np.concatenate([bypg[up[j]] for j in pick])
        vals.append(fn(idx))
    vals = np.array([x for x in vals if not np.isnan(x)])
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def positions(tokens, rows):
    """token-level records for eligible lines: (page, position in {F, M, L}, units)."""
    rec = []
    for r in rows:
        if not r["eligible"]:
            continue
        idx = r["idx"]
        for j, i in enumerate(idx):
            pos = "F" if j == 0 else ("L" if j == len(idx) - 1 else "M")
            rec.append((r["pg"], pos, tokens[i]["u"], r["pi_first"]))
    return rec


def a3(rec):
    pg = np.array([x[0] for x in rec])
    pos = np.array([x[1] for x in rec])
    ln = np.array([len(x[2]) for x in rec], float)
    cls = np.array([C47.lclass(x[2]) for x in rec])

    def stat(idx):
        p, l_, c = pos[idx], ln[idx], cls[idx]
        out = {}
        for k in ("G", "O"):
            a, b = l_[(p == "L") & (c == k)], l_[(p == "M") & (c == k)]
            out[k] = a.mean() / b.mean() if len(a) and len(b) else float("nan")
        return out

    allidx = np.arange(len(rec))
    s = stat(allidx)
    res = {"ratio_G_final_over_mid": float(s["G"]), "ratio_O_final_over_mid": float(s["O"]),
           "diff_G_minus_O": float(s["G"] - s["O"]),
           "n_G_final": int(((pos == "L") & (cls == "G")).sum()), "n_G_mid": int(((pos == "M") & (cls == "G")).sum()),
           "mean_len": {f"{k}_{p}": float(ln[(pos == p) & (cls == k)].mean()) for k in ("G", "O") for p in ("L", "M")
                        if ((pos == p) & (cls == k)).any()}}
    res["ci95_diff"] = page_boot(pg.tolist(), lambda idx: (lambda q: q["G"] - q["O"])(stat(idx)), 4731)
    return res


def a4(rec):
    pg = np.array([x[0] for x in rec])
    pos = np.array([x[1] for x in rec])
    words = ["".join(x[2]) for x in rec]
    mid_types = {w for w, p in zip(words, pos) if p == "M"}
    is_m = np.array([x[2][-1] == "m" for x in rec])
    partner = np.zeros(len(rec), bool)
    for i, x in enumerate(rec):
        if is_m[i]:
            stem = x[2][:-1]
            partner[i] = any("".join(stem + f) in mid_types for f in FULL_FORMS)

    def pr(idx):
        sel = idx[is_m[idx]]
        a = partner[sel][pos[sel] == "L"]
        b = partner[sel][pos[sel] == "M"]
        return (a.mean() if len(a) else np.nan), (b.mean() if len(b) else np.nan)

    allidx = np.arange(len(rec))
    a, b = pr(allidx)
    res = {"PR_LF": float(a), "PR_MID": float(b), "diff": float(a - b),
           "n_m_final": int((is_m & (pos == "L")).sum()), "n_m_mid": int((is_m & (pos == "M")).sum())}
    res["ci95_diff"] = page_boot(pg.tolist(), lambda idx: (lambda q: q[0] - q[1])(pr(idx)), 4741)
    # top line-final m words and their partners
    c = collections.Counter(w for w, p, m in zip(words, pos, is_m) if p == "L" and m)
    mc = collections.Counter(w for w, p in zip(words, pos) if p == "M")
    top = []
    for w, n in c.most_common(12):
        stem = w[:-1]
        top.append({"word": w, "n_final": n, "n_mid": mc.get(w, 0),
                    "partners_mid": {stem + "".join(f): mc[stem + "".join(f)] for f in FULL_FORMS if mc.get(stem + "".join(f))}})
    res["top_final_m"] = top
    # full-form depletion
    last = [x[2][-1] for x in rec]
    cls_ff = np.array(["n" if u == "n" else ("r" if u == "r" else ("l" if u == "l" else "-")) for u in last])
    dep = {}
    for k in ("n", "r", "l"):
        def ratio(idx, k=k):
            p, c = pos[idx], cls_ff[idx]
            nl, nm = (p == "L").sum(), (p == "M").sum()
            sl, sm = ((p == "L") & (c == k)).sum() / nl, ((p == "M") & (c == k)).sum() / nm
            return sl / sm if sm > 0 else np.nan
        dep[k] = {"ratio": float(ratio(allidx)), "ci95": page_boot(pg.tolist(), ratio, 4742 + ord(k))}
    res["full_form_depletion"] = dep
    return res


def a5(tokens, rows, n_perm=1000, seed=4751):
    E = [r for r in rows if r["eligible"] and not r["pi_first"]]
    lines = [[tokens[i]["u"] for i in r["idx"]] for r in E]

    def stat(ls):
        f = [len(l_[0]) for l_ in ls]
        m = [len(u) for l_ in ls for u in l_[1:-1]]
        fg = np.mean([l_[0][0] in C47.GALLOWS for l_ in ls])
        mg = np.mean([u[0] in C47.GALLOWS for l_ in ls for u in l_[1:-1]])
        return np.mean(f) / np.mean(m), fg - mg, fg, mg

    obs = stat(lines)
    rng = random.Random(seed)
    nl, ng = [], []
    for _ in range(n_perm):
        ls = []
        for l_ in lines:
            l2 = l_[:]
            rng.shuffle(l2)
            ls.append(l2)
        s = stat(ls)
        nl.append(s[0])
        ng.append(s[1])
    z = lambda o, n: float((o - np.mean(n)) / np.std(n, ddof=1))
    return {"n_lines": len(E), "len_ratio_first_over_mid": float(obs[0]), "len_null_mean": float(np.mean(nl)),
            "len_z": z(obs[0], nl), "gallows_share_first": float(obs[2]), "gallows_share_mid": float(obs[3]),
            "gallows_diff": float(obs[1]), "gallows_null_mean": float(np.mean(ng)), "gallows_z": z(obs[1], ng),
            "n_perm": n_perm}


# ------------------------------------------------------------------ controls on the shuffled Voynich
def stem_m(u):
    """-aiin/-ain/-an/-ar/-al/-air... -> stem + m (trailing n/r/l and the i's before it dropped)."""
    k = len(u) - 1
    while k > 0 and u[k - 1] == "i":
        k -= 1
    out = u[:k] + ["m"]
    return out if len(out) >= 1 else ["m"]


def margin_controls():
    voy = L.load_corpus("voynich_running", version=C.VERSION)
    base = L.shuffle_tokens(voy, "within_page", 4701)
    rows = C47.line_table(base)
    cand = [r for r in rows if r["eligible"] and base[r["idx"][-1]]["u"][-1] in ("n", "r", "l")]
    rng = random.Random(4702)
    plus = [dict(t, u=list(t["u"])) for t in base]
    n_rew = 0
    for r in cand:
        if r["pre"] >= 1.0 * np.median([x["pre"] for x in rows if x["eligible"] and x["pg"] == r["pg"]]) and rng.random() < 0.6:
            t = plus[r["idx"][-1]]
            t["u"] = stem_m(t["u"])
            t["w"] = "".join(t["u"])
            n_rew += 1
    pm_rate = n_rew / len(cand)
    rng = random.Random(4703)
    mark = [dict(t, u=list(t["u"])) for t in base]
    for r in cand:
        if rng.random() < pm_rate:
            t = mark[r["idx"][-1]]
            t["u"] = stem_m(t["u"])
            t["w"] = "".join(t["u"])
    out = {"n_candidates": len(cand), "n_rewritten_Pplus": n_rew, "PM_rate": pm_rate}
    for nm, toks in (("P+", plus), ("PM", mark), ("P0", base)):
        rws = C47.line_table(toks)
        rec = positions(toks, rws)
        out[nm] = {"A2": a2(rws, 4722), "A3": a3(rec), "A4": a4(rec), "X": C47.xmetrics(toks, rws)}
    return out


# ------------------------------------------------------------------ Herbarium and simulated scribes
def herb_lines():
    raw = open(HERB, encoding="utf-8").read().split("\n")
    lines, para_end = [], []
    for i, l_ in enumerate(raw):
        toks = [w.strip(".,():;!?\"'") for w in l_.split()]
        toks = [w for w in toks if w]
        if not toks:
            continue
        nxt = raw[i + 1].strip() if i + 1 < len(raw) else ""
        lines.append(toks)
        para_end.append(nxt == "")
    return lines, para_end


def herb_abbr(w):
    return w in HERB_ABBR or any(ch in HERB_MARKS for ch in w)


def line_end_stats(lines, para_end, is_abbr, seed):
    """Abbreviated-token line-final enrichment, fullness before the last word for lines ending
    in an abbreviation vs not (permutation over lines), last-word length ratio (characters)."""
    E = [(l_, ) for l_, pe in zip(lines, para_end) if len(l_) >= 3 and not pe]
    E = [e[0] for e in E]
    tot = [sum(len(w) for w in l_) + len(l_) - 1 for l_ in E]
    med = float(np.median(tot))
    pre = np.array([(sum(len(w) for w in l_[:-1]) + len(l_) - 1) / med for l_ in E])
    lab = np.array(["G" if is_abbr(l_[-1]) else "O" for l_ in E])
    lf = [is_abbr(l_[-1]) for l_ in E]
    mid = [is_abbr(w) for l_ in E for w in l_[1:-1]]
    res = {"n_lines": len(E), "abbr_share_final": float(np.mean(lf)), "abbr_share_mid": float(np.mean(mid)),
           "enrichment_final_over_mid": float(np.mean(lf) / np.mean(mid)) if np.mean(mid) > 0 else None,
           "n_final_abbr": int(np.sum(lf))}
    if lab.tolist().count("G") >= 3:
        res["fullness"] = C47.perm_within_page(lambda l_: diff_mean(pre, l_), lab, [0] * len(lab), N_PERM, seed)
    ll = np.mean([len(l_[-1]) for l_ in E])
    lm = np.mean([len(w) for l_ in E for w in l_[1:-1]])
    res["last_word_len_ratio"] = float(ll / lm)
    lmf = [len(l_[0]) for l_ in E]
    res["first_word_len_ratio"] = float(np.mean(lmf) / lm)
    return res


def scribe(abbreviate, width=40, seed=4761):
    words = [w for ln in L.load_full_text("latin_bede") for w in ln["w"]]
    rng = random.Random(seed)
    off = rng.randrange(len(words))
    words = words[off:] + words[:off]
    lines, cur, n = [], [], 0
    for w in words[:60000]:
        need = len(w) + (1 if cur else 0)
        if n + need <= width:
            cur.append(w)
            n += need
            continue
        room = width - n - (1 if cur else 0)
        if abbreviate and room >= 3 and len(w) > room:
            cur.append(w[:room - 1] + "~")
            lines.append(cur)
            cur, n = [], 0
            continue
        lines.append(cur)
        cur, n = [w], len(w)
    pe = [False] * len(lines)
    return lines, pe


def main():
    voy = L.load_corpus("voynich_running", version=C.VERSION)
    rows = C47.line_table(voy)
    rec = positions(voy, rows)
    out = {"prereg": "scripts47/PREREG47_LINE_HYBRIDS.md", "n_lines": len(rows),
           "n_eligible": sum(r["eligible"] for r in rows)}
    out["A1"], recs = a1(voy, rows)
    print("A1 done", flush=True)
    out["A2"] = a2(rows)
    out["A3"] = a3(rec)
    out["A4"] = a4(rec)
    out["A5"] = a5(voy, rows)
    print("A2-A5 done", flush=True)
    out["controls_shuffled_voynich"] = margin_controls()
    print("controls done", flush=True)
    hl, hp = herb_lines()
    out["herbarium"] = line_end_stats(hl, hp, herb_abbr, 4762)
    sl, sp = scribe(True)
    out["scribe_S+"] = line_end_stats(sl, sp, lambda w: w.endswith("~"), 4763)
    sl0, sp0 = scribe(False)
    out["scribe_S0"] = line_end_stats(sl0, sp0, lambda w: w.endswith("~"), 4764)
    json.dump(out, open(OUT, "w"), indent=1)
    json.dump(recs, open(C47.RES / "image_lines.json", "w"))
    print(json.dumps({k: out[k] for k in ("A2", "A3", "A5")}, indent=1)[:3000])


if __name__ == "__main__":
    main()
