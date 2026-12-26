#!/usr/bin/env python3
"""Round 36 shared code: corpora, cells, the simulated register, and the four tests
(prereg scripts36/PREREG36_STRUCTURE_FINDER.md, amendment A1).

Corpora (lib10 token format):
  voynich   voynich_running 10b (paragraph text); labels from voynich_all lt == label
  sim       simulated register on the voynich_running skeleton (one entry per line)
  timm      Timm-style self-citation fake on voynich_running (sf23.nulls.timm_tokens, seed 36)
  bede, italian   latin_bede / italian_prose on the Voynich pseudo skeleton
  bede_nat  latin_bede natural segmentation (sentence = line), comparator only
  litany    data20 litany_all, natural lines (real list-like text)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, math, random, pathlib, collections, itertools
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402

RES = BASE / "results36"
RES.mkdir(exist_ok=True)
VERSION = "10b"
SEED = 36
N_PERM = 1000
# T1: 11 slots under Holm need p_min * 11 < 0.01, impossible with 1,000 permutations
# (11/1001 = 0.011); deviation D1 in the report: T1 uses 5,000.
N_PERM_T1 = 5000
ALPHA = 0.01
SECTIONS = ["biological", "herbal", "stars", "pharmaceutical", "text_only", "cosmological"]
MIN_LINES = 150
MIN_CU_TOKENS = 1500
ABS = ["P1", "P2", "P3", "MID", "L2", "L1"]
REL = ["R1", "R2", "R3", "R4", "R5"]
SLOTS = ABS + REL


# ------------------------------------------------------------------ corpora
_CACHE = {}


def voynich():
    if "voy" not in _CACHE:
        _CACHE["voy"] = L.load_corpus("voynich_running", version=VERSION)
    return _CACHE["voy"]


def voynich_all():
    if "all" not in _CACHE:
        _CACHE["all"] = L.load_corpus("voynich_all", version=VERSION)
    return _CACHE["all"]


def litany():
    d = json.load(open(BASE / "data20" / "genres20.json"))
    return d["litany_all"]["tokens_natural"]


# ------------------------------------------------------------------ simulated register
_PRE = ["qo", "o", "ch", "sh", "d", "y", "s", "", "", "l", "k", "t"]
_MID = ["ke", "te", "e", "ee", "a", "ai", "o", "ol", "ckh", "cth", "che", "she", "ka", "ta"]
_SUF = ["dy", "y", "in", "iin", "l", "r", "s", "m", "ol", "ar", "al", "or", "edy", "ey"]


def _make_words(rng, k, used):
    out = []
    while len(out) < k:
        w = rng.choice(_PRE) + "".join(rng.choice(_MID) for _ in range(rng.choice([1, 1, 2]))) \
            + rng.choice(_SUF)
        if w not in used:
            used.add(w)
            out.append(w)
    return out


def _zipf(rng, items, s=1.0):
    wts = [1.0 / (r + 1) ** s for r in range(len(items))]
    return lambda: rng.choices(items, weights=wts)[0]


def build_sim(seed=SEED):
    """Simulated register on the voynich_running skeleton. Returns (tokens, names, page_names)."""
    rng = random.Random(seed)
    used = set()
    names = _make_words(rng, 60, used)
    days = _make_words(rng, 30, used)
    months = _make_words(rng, 12, used)
    nums = _make_words(rng, 20, used)
    items = _make_words(rng, 8, used)
    notes = _make_words(rng, 2000, used)
    pick_name, pick_note = _zipf(rng, names), _zipf(rng, notes)
    habit = {n: ([rng.choice(nums)] + ([rng.choice(nums)] if rng.random() < 0.4 else []),
                 rng.choice(items)) for n in names}
    voy = voynich()
    lines = collections.OrderedDict()
    for i, t in enumerate(voy):
        lines.setdefault(t["ln"], []).append(i)
    out = [None] * len(voy)
    page_names = collections.defaultdict(list)
    day_i, month_i, run_left = 0, 0, rng.randint(2, 6)
    day_changes = 0
    for ln, idx in lines.items():
        n = len(idx)
        name = pick_name()
        if rng.random() < 0.7:
            amount, item = habit[name]
        else:
            amount = [rng.choice(nums)] + ([rng.choice(nums)] if rng.random() < 0.4 else [])
            item = rng.choice(items)
        last = amount[0] if rng.random() < 0.5 else pick_note()
        fields = [("name", name), ("day", days[day_i]), ("month", months[month_i]),
                  ("amt1", amount[0])] + ([("amt2", amount[1])] if len(amount) > 1 else []) \
            + [("NOTES", None), ("item", item), ("last", last)]
        for drop in ("last", "amt2", "month", "day", "item", "amt1"):
            if len(fields) - 1 <= n:
                break
            fields = [f for f in fields if f[0] != drop]
        k_notes = n - (len(fields) - 1)
        words = []
        for f, w in fields:
            if f == "NOTES":
                words += [pick_note() for _ in range(max(0, k_notes))]
            else:
                words.append(w)
        words = words[:n]
        pg = voy[idx[0]]["pg"]
        page_names[pg].append(name)
        for j, w in zip(idx, words):
            t = dict(voy[j])
            t["w"], t["u"] = w, L.tokenize(w, version=VERSION)
            out[j] = t
        run_left -= 1
        if run_left == 0:
            day_i = (day_i + 1) % len(days)
            day_changes += 1
            if day_changes % 30 == 0:
                month_i = (month_i + 1) % len(months)
            run_left = rng.randint(2, 6)
    return out, names, dict(page_names)


def corpora():
    if "corp" in _CACHE:
        return _CACHE["corp"]
    voy = voynich()
    sim, names, page_names = build_sim()
    c = {
        "voynich": voy,
        "sim": sim,
        "timm": timm_tokens(voy, SEED),
        "bede": L.load_corpus("latin_bede", version=VERSION),
        "italian": L.load_corpus("italian_prose", version=VERSION),
        "bede_nat": L.load_corpus("latin_bede", seg="natural", version=VERSION),
        "litany": litany(),
    }
    _CACHE["corp"] = c
    _CACHE["sim_meta"] = (names, page_names)
    return c


# ------------------------------------------------------------------ cells
def to_lines(tokens):
    """list of (page, [tokens]) in text order"""
    d = collections.OrderedDict()
    for t in tokens:
        d.setdefault(t["ln"], []).append(t)
    return [(v[0]["pg"], v) for v in d.values()]


def bio_line_count():
    return len(to_lines([t for t in voynich() if t["se"] == "biological"]))


def cells_for(name, tokens):
    """{cell_name: lines}.  Voynich-skeleton corpora: per section and Currier cell.
    Language controls: bio-size slice and whole text."""
    out = collections.OrderedDict()
    if name in ("voynich", "sim", "timm"):
        for se in SECTIONS:
            st = [t for t in tokens if t["se"] == se]
            lines = to_lines(st)
            if sum(1 for _, l in lines if len(l) >= 3) < MIN_LINES:
                continue
            out[f"{se}"] = lines
            cu = collections.Counter(t["cu"] for t in st)
            if cu.get("A", 0) >= MIN_CU_TOKENS and cu.get("B", 0) >= MIN_CU_TOKENS:
                for c in ("A", "B"):
                    out[f"{se}:{c}"] = to_lines([t for t in st if t["cu"] == c])
    else:
        lines = to_lines(tokens)
        if name in ("bede", "italian"):
            out["bio_slice"] = lines[:bio_line_count()]
        out["all"] = lines
    return out


def decision_cells(name, cells):
    """cells that decide a section: A and B if split, else the section itself."""
    secs = collections.OrderedDict()
    for c in cells:
        se = c.split(":")[0]
        secs.setdefault(se, [])
        if ":" in c:
            secs[se].append(c)
    return {se: (v if v else [se]) for se, v in secs.items()}


# ------------------------------------------------------------------ helpers
def enc(vals):
    m = {}
    return np.array([m.setdefault(v, len(m)) for v in vals], dtype=np.int64), m


def ent_counts(c):
    c = c[c > 0].astype(float)
    p = c / c.sum()
    return float(-(p * np.log2(p)).sum())


def ent_rows(M):
    """entropy of each row of a count matrix"""
    M = M.astype(float)
    s = M.sum(1, keepdims=True)
    P = np.divide(M, s, out=np.zeros_like(M), where=s > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        lg = np.where(P > 0, np.log2(P), 0.0)
    return -(P * lg).sum(1)


def holm(ps):
    ps = np.asarray(ps, float)
    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i]))
        adj[i] = run
    return adj.tolist()


def null_summary(obs, null, lower=True):
    null = np.asarray(null, float)
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    if lower:
        p = (1 + int((null <= obs).sum())) / (len(null) + 1)
    else:
        p = (1 + int((null >= obs).sum())) / (len(null) + 1)
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd,
            "z": (obs - mu) / sd if sd > 0 else 0.0,
            "ratio": obs / mu if mu else None, "p": p}


def within_group_perm(group, rng):
    return np.lexsort((rng.random(len(group)), group))


def word_class(t, kind):
    u = t["u"] if t.get("u") else list(t["w"])
    if kind == "fl":
        return (u[0], u[-1])
    if kind == "first":
        return u[0]
    if kind == "last":
        return u[-1]
    return t["w"]


def slot_abs(i, n):
    if i == 0:
        return 0
    if i == n - 1:
        return 5
    if i == 1:
        return 1
    if i == n - 2:
        return 4
    if i == 2:
        return 2
    return 3


def slot_rel(i, n):
    return 6 + (5 * i) // n


# ------------------------------------------------------------------ T1
def flat(lines, nmin):
    toks, line, pos, nn, page = [], [], [], [], []
    for li, (pg, l) in enumerate(lines):
        if len(l) < nmin:
            continue
        for i, t in enumerate(l):
            toks.append(t)
            line.append(li)
            pos.append(i)
            nn.append(len(l))
            page.append(pg)
    return toks, np.array(line), np.array(pos), np.array(nn), page


def t1(lines, kind="fl", n_perm=N_PERM_T1, seed=SEED, nmin=3):
    toks, line, pos, nn, _ = flat(lines, nmin)
    if not toks:
        return None
    feat, _ = enc([word_class(t, kind) for t in toks])
    K = int(feat.max()) + 1
    sa = np.array([slot_abs(i, n) for i, n in zip(pos, nn)])
    sr = np.array([slot_rel(i, n) for i, n in zip(pos, nn)])

    def stat(f):
        Ma = np.bincount(sa * K + f, minlength=6 * K).reshape(6, K)
        Mr = np.bincount((sr - 6) * K + f, minlength=5 * K).reshape(5, K)
        M = np.vstack([Ma, Mr])
        if kind == "word":  # collision probability, higher = more constrained -> use -CP
            s = M.sum(1, keepdims=True).astype(float)
            P = np.divide(M, s, out=np.zeros(M.shape), where=s > 0)
            return -(P ** 2).sum(1)
        return ent_rows(M)

    obs = stat(feat)
    rng = np.random.default_rng(seed)
    nulls = np.empty((n_perm, 11))
    for k in range(n_perm):
        nulls[k] = stat(feat[within_group_perm(line, rng)])
    counts = np.concatenate([np.bincount(sa, minlength=6), np.bincount(sr - 6, minlength=5)])
    res = {}
    ps = []
    for j, s in enumerate(SLOTS):
        if counts[j] < 20:
            res[s] = {"n": int(counts[j]), "skipped": True}
            ps.append(1.0)
            continue
        r = null_summary(obs[j], nulls[:, j], lower=True)
        r["n"] = int(counts[j])
        res[s] = r
        ps.append(r["p"])
    adj = holm(ps)
    for j, s in enumerate(SLOTS):
        res[s]["p_holm"] = adj[j]
        res[s]["real"] = (not res[s].get("skipped")) and adj[j] < ALPHA
    return {"slots": res, "n_tokens": len(toks), "n_lines": int(len(set(line.tolist()))),
            "n_real": sum(1 for s in SLOTS if res[s]["real"])}


# ------------------------------------------------------------------ T2
SIG_PRIMARY = (("P1", 0), ("P2", 1), ("L2", -2), ("L1", -1))
SIG_A1 = (("P1", 0), ("P3", 2), ("L1", -1))


def class_map(lines, kind):
    c = collections.Counter(word_class(t, kind) for _, l in lines for t in l)
    top = [x for x, _ in c.most_common(7)]
    return {x: i for i, x in enumerate(top)}


def t2(lines, kind="last", sig=SIG_PRIMARY, nmin=4, n_perm=N_PERM, seed=SEED, examples=True):
    cmap = class_map(lines, kind)
    K = 8
    sel = [(pg, l) for pg, l in lines if len(l) >= nmin]
    if len(sel) < 30:
        return None
    pidx = [i for _, i in sig]
    C = [[cmap.get(word_class(t, kind), 7) for t in l] for _, l in sel]
    page, _ = enc([pg for pg, _ in sel])
    S = np.array([[c[i] for i in pidx] for c in C])
    mult = K ** np.arange(len(pidx) - 1, -1, -1)
    nsig = K ** len(pidx)

    def sigcounts(M):
        return np.bincount(M @ mult, minlength=nsig)

    def stats(cnt):
        srt = np.sort(cnt)[::-1]
        return ent_counts(cnt), srt[:20].sum() / cnt.sum()

    obs_cnt = sigcounts(S)
    oH, oC = stats(obs_cnt)
    rng = np.random.default_rng(seed)
    # within-line shuffle null
    lens = np.array([len(c) for c in C])
    flatc = np.concatenate([np.array(c) for c in C])
    lid = np.repeat(np.arange(len(C)), lens)
    starts = np.concatenate([[0], np.cumsum(lens)[:-1]])
    absidx = np.array([[s + (i if i >= 0 else n + i) for i in pidx] for s, n in zip(starts, lens)])
    wl_H, wl_C = [], []
    sm_H, sm_C = [], []
    sm_cnt = np.zeros((n_perm, nsig), dtype=np.int32)
    for k in range(n_perm):
        f = flatc[within_group_perm(lid, rng)]
        h, c = stats(sigcounts(f[absidx]))
        wl_H.append(h)
        wl_C.append(c)
        M = np.empty_like(S)
        for j in range(S.shape[1]):
            M[:, j] = S[within_group_perm(page, rng), j]
        cnt = sigcounts(M)
        sm_cnt[k] = cnt
        h, c = stats(cnt)
        sm_H.append(h)
        sm_C.append(c)
    out = {"n_lines": len(sel), "classes": {str(k): v for k, v in cmap.items()},
           "H_within_line": null_summary(oH, wl_H, lower=True),
           "H_slot_marginal": null_summary(oH, sm_H, lower=True),
           "cov20_within_line": null_summary(oC, wl_C, lower=False),
           "cov20_slot_marginal": null_summary(oC, sm_C, lower=False)}
    # recurring templates
    inv = {v: k for k, v in cmap.items()}
    cand = np.where(obs_cnt >= 5)[0]
    ps = [(1 + int((sm_cnt[:, s] >= obs_cnt[s]).sum())) / (n_perm + 1) for s in cand]
    adj = holm(ps) if ps else []
    temps = []
    for s, p, pa in zip(cand, ps, adj):
        if pa < ALPHA:
            digits = []
            x = int(s)
            for _ in pidx:
                digits.append(x % K)
                x //= K
            digits = digits[::-1]
            lab = [inv.get(d, "other") for d in digits]
            lab = ["-".join(x) if isinstance(x, tuple) else str(x) for x in lab]
            ex = []
            if examples:
                for (pg, l), row in zip(sel, S):
                    if (row @ mult) == s:
                        ex.append(f"{l[0]['ln']}: " + " ".join(t["w"] for t in l))
                        if len(ex) >= 3:
                            break
            temps.append({"template": dict(zip([n for n, _ in sig], lab)),
                          "count": int(obs_cnt[s]), "null_mean": float(sm_cnt[:, s].mean()),
                          "coverage": float(obs_cnt[s] / len(sel)), "p": p, "p_holm": pa,
                          "examples": ex})
    temps.sort(key=lambda d: -d["count"])
    out["templates"] = temps
    out["template_coverage"] = float(sum(t["count"] for t in temps) / len(sel))
    out["pass"] = out["H_slot_marginal"]["p"] < ALPHA
    return out


# ------------------------------------------------------------------ T4
S5 = (0, 1, 2, -2, -1)


def t4(lines, n_perm=N_PERM, seed=SEED, nmin=5):
    sel = [(pg, l) for pg, l in lines if len(l) >= nmin]
    if len(sel) < 30:
        return None
    W, _ = enc([t["w"] for _, l in sel for t in l])
    lens = np.array([len(l) for _, l in sel])
    starts = np.concatenate([[0], np.cumsum(lens)[:-1]])
    absidx = np.array([[s + (i if i >= 0 else n + i) for i in S5] for s, n in zip(starts, lens)])
    lid = np.repeat(np.arange(len(sel)), lens)
    page, _ = enc([pg for pg, _ in sel])
    V = int(W.max()) + 1
    subsets3 = list(itertools.combinations(range(5), 3))
    subsets2 = list(itertools.combinations(range(5), 2))

    def score(M, subsets):
        tot = 0
        for sub in subsets:
            key = page.astype(np.int64)
            for j in sub:
                key = key * V + M[:, j]
            _, c = np.unique(key, return_counts=True)
            tot += int((c * (c - 1) // 2).sum())
        return tot

    S = W[absidx]
    o3, o2 = score(S, subsets3), score(S, subsets2)
    rng = np.random.default_rng(seed)
    sm3, sm2, wl3, wl2 = [], [], [], []
    for k in range(n_perm):
        M = np.empty_like(S)
        for j in range(5):
            M[:, j] = S[within_group_perm(page, rng), j]
        sm3.append(score(M, subsets3))
        sm2.append(score(M, subsets2))
        f = W[within_group_perm(lid, rng)]
        M2 = f[absidx]
        wl3.append(score(M2, subsets3))
        wl2.append(score(M2, subsets2))
    # exact-k table on observed data (same-page pairs)
    kc = collections.Counter()
    exk = collections.defaultdict(list)
    bypage = collections.defaultdict(list)
    for r, pg in enumerate(page):
        bypage[pg].append(r)
    for rows in bypage.values():
        for a, b in itertools.combinations(rows, 2):
            k = int((S[a] != S[b]).sum())
            kc[k] += 1
            if k <= 2 and len(exk[k]) < 4:
                la, lb = sel[a][1], sel[b][1]
                exk[k].append([f"{la[0]['ln']}: " + " ".join(t["w"] for t in la),
                               f"{lb[0]['ln']}: " + " ".join(t["w"] for t in lb)])
    out = {"n_lines": len(sel),
           "S3_slot_marginal": null_summary(o3, sm3, lower=False),
           "S2_slot_marginal": null_summary(o2, sm2, lower=False),
           "S3_within_line": null_summary(o3, wl3, lower=False),
           "S2_within_line": null_summary(o2, wl2, lower=False),
           "exact_k": {str(k): kc.get(k, 0) for k in range(6)},
           "exact_k_examples": {str(k): v for k, v in exk.items()}}
    out["pass"] = out["S3_slot_marginal"]["p"] < ALPHA
    return out


# ------------------------------------------------------------------ T3
def lev1(a, b):
    return L.one_edit(a, b) if a != b else True


def t3(labels, page_text, page_order, n_perm=N_PERM, seed=SEED, slot_lines=None):
    """labels: list of (page, word); page_text: {page: [words]}; page_order: list of
    pages of the section in order (for p+-1)."""
    if len(labels) < 30:
        return None
    pages = [p for p, _ in labels]
    words = [w for _, w in labels]
    ptext = {p: set(v) for p, v in page_text.items()}
    pos = {p: i for i, p in enumerate(page_order)}

    def near(p):
        i = pos.get(p)
        s = set(ptext.get(p, ()))
        if i is not None:
            for j in (i - 1, i + 1):
                if 0 <= j < len(page_order):
                    s |= ptext.get(page_order[j], set())
        return s

    nearset = {p: near(p) for p in set(pages)}
    vocab = sorted(set(w for v in ptext.values() for w in v))
    by_len = collections.defaultdict(list)
    for w in vocab:
        by_len[len(w)].append(w)
    lev_cache = {}

    def lev_hit(w, p):
        if len(w) < 4:
            return w in ptext.get(p, ())
        key = (w, p)
        if key not in lev_cache:
            s = ptext.get(p, set())
            lev_cache[key] = w in s or any(L.one_edit(w, x) for x in s
                                           if abs(len(x) - len(w)) <= 1)
        return lev_cache[key]

    def rates(ws):
        exact = sum(1 for w, p in zip(ws, pages) if w in ptext.get(p, ()))
        nb = sum(1 for w, p in zip(ws, pages) if w in nearset[p])
        return exact / len(ws), nb / len(ws)

    def lev_rate(ws):
        return sum(1 for w, p in zip(ws, pages) if lev_hit(w, p)) / len(ws)

    oE, oN = rates(words)
    oL = lev_rate(words)
    rng = random.Random(seed)
    nE, nN, nL = [], [], []
    for k in range(n_perm):
        ws = words[:]
        rng.shuffle(ws)
        e, nb = rates(ws)
        nE.append(e)
        nN.append(nb)
        if k < 200:
            nL.append(lev_rate(ws))
    out = {"n_labels": len(labels), "n_pages": len(set(pages)),
           "exact_same_page": null_summary(oE, nE, lower=False),
           "exact_page_pm1": null_summary(oN, nN, lower=False),
           "one_edit_same_page_200perm": null_summary(oL, nL, lower=False)}
    out["pass"] = out["exact_same_page"]["p"] < ALPHA
    out["hits"] = sorted({f"{p}:{w}" for w, p in zip(words, pages) if w in ptext.get(p, ())})[:40]
    if slot_lines is not None:
        out["slot_of_hits"] = slot_of_hits(labels, slot_lines, seed)
    return out


def slot_of_hits(labels, lines, seed, n_perm=N_PERM):
    """absolute slot of paragraph occurrences of label words on their own page vs the
    same words' occurrences on other pages of the section."""
    lab_pages = collections.defaultdict(set)
    for p, w in labels:
        lab_pages[w].add(p)
    own, other = [], []
    for pg, l in lines:
        n = len(l)
        if n < 3:
            continue
        for i, t in enumerate(l):
            if t["w"] in lab_pages:
                (own if pg in lab_pages[t["w"]] else other).append(slot_abs(i, n))
    if len(own) < 5 or len(other) < 5:
        return {"n_own": len(own), "n_other": len(other), "skipped": True}
    allv = np.array(own + other)
    no = len(own)

    def tv(a, b):
        pa = np.bincount(a, minlength=6) / len(a)
        pb = np.bincount(b, minlength=6) / len(b)
        return 0.5 * np.abs(pa - pb).sum()

    obs = tv(allv[:no], allv[no:])
    rng = np.random.default_rng(seed)
    nl = []
    for _ in range(n_perm):
        pm = rng.permutation(allv)
        nl.append(tv(pm[:no], pm[no:]))
    r = null_summary(obs, nl, lower=False)
    r.update({"n_own": no, "n_other": len(other),
              "own_dist": dict(zip(ABS, (np.bincount(allv[:no], minlength=6) / no).round(3).tolist())),
              "other_dist": dict(zip(ABS, (np.bincount(allv[no:], minlength=6) /
                                           len(other)).round(3).tolist()))})
    return r


def dump(obj, name):
    with open(RES / name, "w") as f:
        json.dump(obj, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
