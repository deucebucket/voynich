#!/usr/bin/env python3
"""Round 80 shared code (prereg scripts80/PREREG80_LINE_LAG.md, issue #324).

Texts are lists of line dicts: {"pg", "par", "bif", "words": [[unit, ...], ...], "se", "cu"}.
build_all() returns {name: (group, lines)}.  analyze(lines, ...) computes the six pair measures
(LEX, ED1, GLY, RHY, FST, LEN) at lags 1..10 within paragraph, the position-stratified line-order
null within page (or bifolium), the derived statistics (L1, L2, NM, PER_2..4) and the
classification (LAG-STRUCTURED / ADJACENT / FLAT, Holm alpha 0.01 one-sided per family).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts53", "scripts51", "scripts42", "scripts10"):
    sys.path.insert(0, str(BASE / sub))
RES = BASE / "results80"
RES.mkdir(exist_ok=True)

MAX_LINES = 4130
MAXLAG = 10
MIN_PAIRS = 30
N_NULL = 200
ALPHA = 0.01
MEASURES = ["LEX", "ED1", "GLY", "RHY", "FST", "LEN"]
PERIODS = [2, 3, 4]
GEN_PAR, GEN_PAGE = 6, 24

# ------------------------------------------------------------------ text builders


def lines_from_tokens(toks, cap=MAX_LINES):
    out = collections.OrderedDict()
    for t in toks:
        if t.get("lt", "paragraph") != "paragraph" or not t.get("u"):
            continue
        d = out.get(t["ln"])
        if d is None:
            d = out[t["ln"]] = {"pg": t["pg"], "par": t.get("par") or t["pg"], "words": [],
                                "se": t.get("se"), "cu": t.get("cu")}
        d["words"].append(list(t["u"]))
    ls = list(out.values())
    return cap_lines(ls, cap)


def cap_lines(ls, cap=MAX_LINES):
    if len(ls) <= cap:
        return ls
    # cut at a paragraph boundary at or after cap
    end = cap
    while end < len(ls) and ls[end]["par"] == ls[end - 1]["par"]:
        end += 1
    return ls[:end]


def generic_layout(word_lines, prefix, restart_keys=None):
    """word_lines: list of word lists; restart_keys: optional list (same length) whose change restarts
    the 6/24 counting (Dante canto)."""
    out, pi, pgi, k, prev = [], -1, -1, 0, object()
    for i, wl in enumerate(word_lines):
        key = restart_keys[i] if restart_keys else None
        if key != prev:
            k = 0
            prev = key
        if k % GEN_PAGE == 0:
            pgi += 1
        if k % GEN_PAR == 0:
            pi += 1
        out.append({"pg": f"{prefix}p{pgi}", "par": f"{prefix}q{pi}", "words": wl, "se": None, "cu": None})
        k += 1
    return out


def pack_pages(groups, prefix, min_lines=20):
    """groups: list of (par_id, [word lists]); whole paragraphs packed into pages of >= min_lines."""
    out, pgi, n = [], 0, 0
    for pid, wls in groups:
        if n >= min_lines:
            pgi += 1
            n = 0
        for wl in wls:
            out.append({"pg": f"{prefix}p{pgi}", "par": f"{prefix}{pid}", "words": wl, "se": None, "cu": None})
        n += len(wls)
    return out


def units(w):
    return list(w)


def add_bifolia(ls, bif_of_page=None):
    pages = list(dict.fromkeys(l["pg"] for l in ls))
    if bif_of_page is None:
        bif_of_page = {p: f"b{i // 2}" for i, p in enumerate(pages)}
    for l in ls:
        l["bif"] = bif_of_page.get(l["pg"], l["pg"])
    return ls


def voynich_bifolia():
    import common42 as C42
    zh = C42.zl_headers()
    return {p: "%s%s" % (h.get("Q"), h.get("B")) for p, h in zh.items()}


def plant2(lines, seed=8002, p=0.15):
    rng = random.Random(seed)
    out = [dict(l, words=[list(w) for w in l["words"]]) for l in lines]
    byp = collections.OrderedDict()
    for i, l in enumerate(out):
        byp.setdefault((l["pg"], l["par"]), []).append(i)
    for idx in byp.values():
        for j in range(2, len(idx)):
            a, b = out[idx[j - 2]]["words"], out[idx[j]]["words"]
            if len(b) < 3 or len(a) < 3:
                continue
            if rng.random() < p:
                src = a[rng.randrange(1, len(a) - 1)]
                b[rng.randrange(1, len(b) - 1)] = list(src)
    return out


def build_all():
    import lib10 as L
    import common51 as K
    import sim53
    T = {}
    vb = voynich_bifolia()
    voy = lines_from_tokens(L.load_corpus("voynich_running", version="10b"))
    T["voynich"] = ("voynich", add_bifolia(voy, vb))
    # verse
    tang = json.load(open(BASE / "data79/lines/tang_pinyin.json"))
    groups = collections.OrderedDict()
    for ln in tang:
        groups.setdefault(ln["par"], []).append([list(u) for u in ln["words"]])
    tl = cap_lines(pack_pages(list(groups.items()), "tang"))
    T["tang"] = ("verse", add_bifolia(tl))
    kieu = json.load(open(BASE / "data79/lines/kieu_viet_tone.json"))
    T["kieu"] = ("verse", add_bifolia(cap_lines(generic_layout([[list(u) for u in l["words"]] for l in kieu], "kieu"))))
    dt = json.load(open(BASE / "data10/corpora10b.json"))["corpora"]["italian_dante"]["tokens"]
    dl, keys = collections.OrderedDict(), {}
    for t in dt:
        dl.setdefault(t["nln"], []).append(list(t["u"]))
        keys[t["nln"]] = t["npg"]
    T["dante"] = ("verse", add_bifolia(cap_lines(generic_layout(list(dl.values()), "dante", [keys[k] for k in dl]))))
    g20 = json.load(open(BASE / "data20/genres20.json"))

    def g20_lines(name):
        out = collections.OrderedDict()
        for t in g20[name]["tokens_natural"]:
            d = out.get(t["ln"])
            if d is None:
                d = out[t["ln"]] = {"pg": t["pg"], "pi": t["pi"], "words": []}
            d["words"].append(list(t["u"]))
        return list(out.values())
    hy = g20_lines("hymns")
    pl, cur, k = [], [], -1
    for l in hy:
        if l["pi"] or (cur and cur[-1]["pg"] != l["pg"]):
            k += 1
        cur.append(dict(l, par=f"h{k}"))
    lens = collections.Counter(l["par"] for l in cur)
    med = float(np.median(list(lens.values())))
    if med >= 4:
        hl = [{"pg": l["pg"], "par": l["par"], "words": l["words"], "se": None, "cu": None} for l in cur]
    else:
        hl = generic_layout([l["words"] for l in cur], "hy")
    T["hymns"] = ("verse", add_bifolia(cap_lines(hl)))
    # entries
    T["litany"] = ("entries", add_bifolia(cap_lines(generic_layout([l["words"] for l in g20_lines("litany_all")], "lit"))))
    ps = g20_lines("psalms")
    T["psalms"] = ("entries_report", add_bifolia(cap_lines(
        [{"pg": l["pg"], "par": l["pg"], "words": l["words"], "se": None, "cu": None} for l in ps])))
    u63 = {d["id"]: d for d in json.load(open(BASE / "data63/units63.json"))["docs"]}

    def entry_lines(ids, kinds):
        return [[units(w) for w in u["t"]] for i in ids for u in u63[i]["units"] if u["k"] in kinds and u["t"]]
    T["inventories"] = ("entries", add_bifolia(cap_lines(generic_layout(entry_lines(["richmond_inventories"], {"entry"}), "inv"))))
    T["accounts"] = ("entries", add_bifolia(cap_lines(generic_layout(entry_lines(["durham_accounts"], {"entry"})[:MAX_LINES], "acc"))))
    T["price_lists"] = ("entries", add_bifolia(cap_lines(generic_layout(
        entry_lines(["tariff_1550", "rome_rates_1673", "music_catalogue_1691", "tcp_tables"], {"item", "row"}), "pri"))))
    groups, e = [], 0
    for i in ["herball_1552", "compleat_herbal_1694", "gerard_1633"]:
        for u in u63[i]["units"]:
            if u["k"] != "p" or not u["t"]:
                continue
            ws = [units(w) for w in u["t"]]
            groups.append((f"e{e}", [ws[j:j + 8] for j in range(0, len(ws), 8)]))
            e += 1
    T["herbal_entries"] = ("entries_report", add_bifolia(cap_lines(pack_pages(groups, "her"))))
    # prose
    T["bede"] = ("prose", add_bifolia(lines_from_tokens(K.control("latin_bede")), vb))
    for nm, src in (("pliny", "pliny_la"), ("herbarium", "herbarium_de")):
        ls = lines_from_tokens(K.control(src))
        if np.median(list(collections.Counter((l["pg"], l["par"]) for l in ls).values())) < 4:
            ls = generic_layout([l["words"] for l in ls], nm)  # prereg generic layout rule
        T[nm] = ("prose", add_bifolia(ls))
    # generators and negative control
    for name in ["LG_grille", "LG_gscL"]:
        for s in (0, 1, 2):
            T[f"{name}_s{s}"] = ("generator", add_bifolia(lines_from_tokens(sim53.make(name, s)), vb))
    T["LG_gsc3_s0"] = ("generator_drift", add_bifolia(lines_from_tokens(sim53.make("LG_gsc3", 0)), vb))
    T["grille_cell_EO_s0"] = ("generator_other", add_bifolia(lines_from_tokens(sim53.make("grille_cell_EO", 0)), vb))
    T["timm"] = ("generator_other", add_bifolia(lines_from_tokens(K.control("timm")), vb))
    T["shuffled"] = ("negative", add_bifolia(lines_from_tokens(K.control("shuffled")), vb))
    T["plant2_voynich"] = ("planted", plant2(T["voynich"][1]))
    T["plant2_grille"] = ("planted", plant2(T["LG_grille_s0"][1]))
    return T


# ------------------------------------------------------------------ pair measures


def ed1(a, b):
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or a == b:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


class LineFeat:
    __slots__ = ("lex", "edw", "gly", "gn", "end", "start", "n")

    def __init__(self, words, stop):
        inter = [tuple(w) for w in words[1:-1]] if len(words) >= 3 else []
        self.lex = frozenset(w for w in inter if w not in stop)
        self.edw = list(self.lex)
        c = collections.Counter(u for w in inter for u in w)
        self.gly = c
        self.gn = math.sqrt(sum(v * v for v in c.values()))
        lw, fw = words[-1], words[0]
        self.end = tuple(lw[-2:])
        self.start = tuple(fw[:2])
        self.n = len(words)


def pair_scores(A, B):
    lex = len(A.lex & B.lex)
    e = 0
    if A.edw and B.edw:
        for w in A.edw:
            for v in B.edw:
                if ed1(w, v):
                    e += 1
    if A.gn and B.gn:
        if len(A.gly) > len(B.gly):
            A2, B2 = B, A
        else:
            A2, B2 = A, B
        gly = sum(v * B2.gly.get(u, 0) for u, v in A2.gly.items()) / (A.gn * B.gn)
    else:
        gly = 0.0
    return (lex, e, gly, float(A.end == B.end), float(A.start == B.start), -abs(A.n - B.n))


def stoplist(lines, n=10):
    c = collections.Counter(tuple(w) for l in lines for w in l["words"])
    return {w for w, _ in c.most_common(n)}


# ------------------------------------------------------------------ analysis


def pos_class(lines):
    cls = []
    for i, l in enumerate(lines):
        first = i == 0 or lines[i - 1]["par"] != l["par"] or lines[i - 1]["pg"] != l["pg"]
        last = i == len(lines) - 1 or lines[i + 1]["par"] != l["par"] or lines[i + 1]["pg"] != l["pg"]
        cls.append(3 if first and last else (0 if first else (1 if last else 2)))
    return cls


def prepare(lines, block="pg", stop=None):
    """Precompute per block: score matrices (6 x n x n), observed pair positions and lags, classes."""
    stop = stoplist(lines) if stop is None else stop
    feats = [LineFeat(l["words"], stop) for l in lines]
    cls = pos_class(lines)
    blocks = collections.OrderedDict()
    for i, l in enumerate(lines):
        blocks.setdefault(l[block], []).append(i)
    prep = []
    for idx in blocks.values():
        n = len(idx)
        if n < 2:
            continue
        M = np.zeros((6, n, n))
        for a in range(n):
            fa = feats[idx[a]]
            for b in range(a + 1, n):
                s = pair_scores(fa, feats[idx[b]])
                M[:, a, b] = s
                M[:, b, a] = s
        A, B, K = [], [], []
        # observed pairs: same paragraph and same page; lag = index difference within paragraph
        for a in range(n):
            la = lines[idx[a]]
            for b in range(a + 1, min(n, a + 1 + 40)):
                lb = lines[idx[b]]
                if lb["par"] != la["par"] or lb["pg"] != la["pg"]:
                    continue
                k = idx[b] - idx[a]
                if 1 <= k <= MAXLAG:
                    A.append(a)
                    B.append(b)
                    K.append(k)
        if not A:
            continue
        c = np.array([cls[i] for i in idx])
        prep.append((M, np.array(A), np.array(B), np.array(K), c))
    return prep


def lag_sums(prep, n_null, seed, strat=True):
    """Returns obs_sum (6 x 11), null_sum (S x 6 x 11), counts (11)."""
    rng = np.random.default_rng(seed)
    obs = np.zeros((6, MAXLAG + 1))
    nul = np.zeros((n_null, 6, MAXLAG + 1))
    cnt = np.zeros(MAXLAG + 1)
    for M, A, B, K, c in prep:
        n = M.shape[1]
        vals = M[:, A, B]  # 6 x P
        P = np.tile(np.arange(n), (n_null, 1))
        groups = [np.where(c == g)[0] for g in range(4)] if strat else [np.arange(n)]
        for gi in groups:
            if len(gi) > 1:
                P[:, gi] = gi[rng.permuted(np.tile(np.arange(len(gi)), (n_null, 1)), axis=1)]
        nv = M[:, P[:, A], P[:, B]]  # 6 x S x P
        for k in np.unique(K):
            m = K == k
            obs[:, k] += vals[:, m].sum(1)
            nul[:, :, k] += nv[:, :, m].sum(2).T
            cnt[k] += m.sum()
    return obs, nul, cnt


def derived(O, usable):
    """O: (..., 11) per-lag means. Returns dict stat -> array (...)."""
    ks = [k for k in range(1, MAXLAG + 1) if usable[k]]
    K = max(ks) if ks else 0
    out = {}
    if usable[1]:
        out["L1"] = O[..., 1]
    if usable[2]:
        out["L2"] = O[..., 2]
    if usable[1] and usable[2]:
        out["NM"] = O[..., 2] - O[..., 1]
    for p in PERIODS:
        if K >= 2 * p:
            mult = [k for k in ks if k % p == 0]
            oth = [k for k in ks if k % p != 0]
            out[f"PER_{p}"] = O[..., mult].mean(-1) - O[..., oth].mean(-1)
    return out


def norm_p(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def holm(pvals, alpha=ALPHA):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    passed = [False] * len(pvals)
    m = len(pvals)
    for r, i in enumerate(order):
        if pvals[i] <= alpha / (m - r):
            passed[i] = True
        else:
            break
    return passed


def analyze(lines, block="pg", strat=True, n_null=N_NULL, seed=8001, stop=None):
    prep = prepare(lines, block, stop)
    obs, nul, cnt = lag_sums(prep, n_null, seed, strat)
    usable = cnt >= MIN_PAIRS
    with np.errstate(invalid="ignore", divide="ignore"):
        Oo = obs / np.where(cnt > 0, cnt, 1)
        On = nul / np.where(cnt > 0, cnt, 1)
    res = {"n_lines": len(lines), "pairs": cnt[1:].astype(int).tolist(), "measures": {}}
    for mi, m in enumerate(MEASURES):
        do = derived(Oo[mi], usable)
        dn = derived(On[:, mi], usable)
        prof = []
        for k in range(1, MAXLAG + 1):
            if usable[k]:
                mu, sd = On[:, mi, k].mean(), On[:, mi, k].std(ddof=1)
                prof.append({"k": k, "obs": Oo[mi, k], "null": mu, "sd": sd,
                             "z": (Oo[mi, k] - mu) / sd if sd > 0 else 0.0})
        st = {}
        for s, v in do.items():
            mu, sd = dn[s].mean(), dn[s].std(ddof=1)
            z = (v - mu) / sd if sd > 0 else 0.0
            st[s] = {"obs": float(v), "null": float(mu), "sd": float(sd), "z": float(z),
                     "p_emp": float((1 + (dn[s] >= v).sum()) / (n_null + 1))}
        res["measures"][m] = {"profile": prof, "stats": st}
    res.update(classify(res))
    return res


def families(res):
    per, adj = [], []
    for m, d in res["measures"].items():
        for s, v in d["stats"].items():
            if s == "L1":
                adj.append((m, s, v["z"]))
            elif s == "NM" or s.startswith("PER_"):
                per.append((m, s, v["z"]))
    return per, adj


def classify(res):
    per, adj = families(res)
    pp = holm([norm_p(z) for _, _, z in per]) if per else []
    pa = holm([norm_p(z) for _, _, z in adj]) if adj else []
    per_pass = [f"{m}:{s}" for (m, s, _), ok in zip(per, pp) if ok]
    adj_pass = [f"{m}:{s}" for (m, s, _), ok in zip(adj, pa) if ok]
    cls = "LAG-STRUCTURED" if per_pass else ("ADJACENT" if adj_pass else "FLAT")
    return {"class": cls, "periodic_pass": per_pass, "adjacent_pass": adj_pass,
            "n_periodic_tests": len(per), "n_adjacent_tests": len(adj)}


def page_blocks(lines, size=400, max_blocks=8):
    pages = list(dict.fromkeys(l["pg"] for l in lines))
    byp = collections.OrderedDict()
    for l in lines:
        byp.setdefault(l["pg"], []).append(l)
    out, cur = [], []
    for p in pages:
        cur += byp[p]
        if len(cur) >= size:
            out.append(cur)
            cur = []
            if len(out) >= max_blocks:
                break
    return out


def jdump(obj, path):
    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else round(float(o), 6)
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    json.dump(clean(obj), open(path, "w"), indent=1, ensure_ascii=False)
