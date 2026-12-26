#!/usr/bin/env python3
"""Round 52 shared code (prereg scripts52/PREREG52_PUNCTUATION.md, amendment A1).

Corpora: punctuated Bede / Dante / psalms rebuilt from the raw downloads, laid out on the
Voynich line widths; Voynich 10b running text; Timm fake; within-page shuffled Voynich.
Items: word family (types >= 100 tokens) and glyph family (units >= 100, plus G-final).
Signatures S1 boundary, S2 interruption, S3 restoration, S4 rhythm; relocation null.

A corpus here is a list of dicts {w, u, pg, ln, par, brk}; lines and paragraphs are
contiguous runs of equal ln / par values.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, re, json, math, random, pathlib, collections, importlib.util
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402

RES = BASE / "results52"
RES.mkdir(exist_ok=True)
VERSION = "10b"
N_WORDS = 35070
MARKS = ".,;:?!"
MIN_N = 100
TOPK_VOCAB = 20   # amendment A2 (was 100)
N_SEEDS = 30
N_NULL = 30
WORKERS = 4

_spec = importlib.util.spec_from_file_location("b10", BASE / "scripts10" / "01_build_corpora10.py")
B10 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B10)

TOK_RE = re.compile(r"[a-z]+|[.,;:?!]")


# ------------------------------------------------------------------ punctuated texts
def _toks(s):
    return TOK_RE.findall(s.lower())


def bede_pages():
    """[(page, [paragraph token lists])] with marks kept (round-10 cleaning)."""
    import collections as _c
    c = _c.Counter()
    pages = collections.OrderedDict()
    for book in range(1, 6):
        raw = (B10.DATA / f"bede{book}.html").read_text(encoding="utf-8", errors="replace")
        chapter, stop, kept = 0, False, []
        for cls, inner in B10.paragraphs_ll(raw):
            if cls:
                continue
            m = B10.CHAPTER.search(inner)
            if m:
                chapter = int(m.group(1))
                inner = B10.CHAPTER.sub(" ", inner)
            if book == 5 and chapter >= 24:
                stop = True
            if stop:
                continue
            txt = B10.latin_plain(inner, c)
            if txt:
                kept.append((f"bede{book}.{chapter}", txt))
        short = [len(B10.words_az(t)) <= 10 for _, t in kept]
        drop = [False] * len(kept)
        i = 0
        while i < len(kept):
            j = i
            while j < len(kept) and short[j]:
                j += 1
            if j - i >= 3:
                for k in range(i, j):
                    drop[k] = True
            i = max(j, i + 1)
        for (page, txt), d in zip(kept, drop):
            if d:
                continue
            txt = B10.BEDE_LABEL.sub(" ", txt)
            t = _toks(txt)
            if any(x[0].isalpha() for x in t):
                pages.setdefault(page, []).append(t)
    return list(pages.items())


def dante_pages():
    raw = (B10.DATA / "dante.txt").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\*\*\* START OF.*?\*\*\*", raw, re.S)
    raw = raw[m.end():]
    raw = raw[:re.search(r"\*\*\* END OF", raw).start()]
    raw = raw[:raw.find("TAVOLA DEI CARATTERI SPECIALI")]
    pages = collections.OrderedDict()
    page, cur = None, []

    def flush():
        if page is not None and cur:
            pages.setdefault(page, []).append(list(cur))
        cur.clear()
    for line in raw.splitlines():
        mm = B10.CANTO.match(line)
        if mm:
            flush()
            page = f"{mm.group(1).lower()[:3]}.{mm.group(2)}"
            continue
        if not line.strip():
            flush()
            continue
        if page is None:
            continue
        if line.strip() == line.strip().upper() or not re.search(r"[a-zàèéìòù]", line):
            continue
        s = B10.fold(line).lower()
        s = re.sub(r"[’'‘`]", " ", s)
        cur.extend(_toks(s))
    flush()
    return list(pages.items())


def psalm_pages():
    raw = (BASE / "data20" / "raw" / "psalms_index.txt").read_text(encoding="utf-8")
    parts = re.split(r"==\s*Caput\s+(\d+)\s*==", raw)
    out = []
    for k in range(1, len(parts), 2):
        body = parts[k + 1]
        body = re.sub(r"<sup>.*?</sup>", " ", body)
        body = re.sub(r"\{\{.*?\}\}", " ", body, flags=re.S)
        body = re.sub(r"<[^>]+>", " ", body)
        body = re.sub(r"\[\[|\]\]|'''|''", " ", body)
        body = re.sub(r"\d+", " ", body)
        t = _toks(B10.fold(body))
        if t:
            out.append((f"ps{parts[k]}", [t]))
    return out


_TEXTS = {}


def text_pages(name):
    if name not in _TEXTS:
        _TEXTS[name] = {"bede": bede_pages, "dante": dante_pages, "psalms": psalm_pages}[name]()
    return _TEXTS[name]


def excerpt(name, seed, n_words=N_WORDS):
    """Page-block bootstrap: list of paragraphs (token-string lists) with n_words words."""
    pages = text_pages(name)
    rng = random.Random(52000 + seed)
    paras, nw = [], 0
    while nw < n_words:
        _, ps = pages[rng.randrange(len(pages))]
        for p in ps:
            keep = []
            for x in p:
                if x[0].isalpha():
                    if nw >= n_words:
                        break
                    nw += 1
                keep.append(x)
            if keep:
                paras.append(keep)
            if nw >= n_words:
                break
    return paras


def encode(paras, mode):
    """mode standalone / attached / none -> list of (w, units, para_index)."""
    out = []
    for pi, p in enumerate(paras):
        start = len(out)
        for x in p:
            if x[0].isalpha():
                out.append([x, list(x), pi])
            elif mode == "standalone":
                out.append(["P" + x, ["P" + x], pi])
            elif mode == "attached":
                if len(out) > start:
                    out[-1][0] += "P" + x
                    out[-1][1].append("P" + x)
    return [tuple(r) for r in out]


_VSKEL = {}


def voynich():
    if "v" not in _VSKEL:
        _VSKEL["v"] = L.load_corpus("voynich_running", version=VERSION)
    return _VSKEL["v"]


def voy_skeleton():
    if "sk" not in _VSKEL:
        voy = voynich()
        pages = []
        for pidx in L.groups(voy, "pg"):
            pt = [voy[i] for i in pidx]
            pages.append([sum(len(pt[i]["u"]) for i in lidx) + len(lidx) - 1 for lidx in L.groups(pt, "ln")])
        _VSKEL["sk"] = (pages, float(np.mean([len(t["u"]) for t in voy])))
    return _VSKEL["sk"]


def layout(recs, seed, tag="c"):
    """Wrap (w, units, para) records into Voynich line widths; a paragraph starts a line."""
    pages, voy_mu = voy_skeleton()
    order = list(range(len(pages)))
    random.Random(52100 + seed).shuffle(order)
    mu = np.mean([len(r[1]) for r in recs if not r[1][0].startswith("P")] or [len(r[1]) for r in recs])
    scale = mu / voy_mu
    out, k, n, pas = [], 0, len(recs), 0
    while k < n:
        for pno in order:
            for lno, w in enumerate(pages[pno]):
                if k >= n:
                    break
                target = w * scale
                start, width = k, -1
                while k < n:
                    add = len(recs[k][1]) + 1
                    if k > start and (width + add > target or recs[k][2] != recs[k - 1][2]):
                        break
                    width += add
                    k += 1
                for j in range(start, k):
                    out.append({"w": recs[j][0], "u": recs[j][1], "pg": f"{tag}{pas}.{pno}",
                                "ln": f"{tag}{pas}.{pno}:{lno}", "par": f"p{recs[j][2]}", "brk": False})
            if k >= n:
                break
        pas += 1
    return out


def control(name, mode, seed):
    return layout(encode(excerpt(name, seed), mode), seed)


def voy_corpus(kind="voynich"):
    voy = voynich()
    if kind == "voynich":
        src = voy
    elif kind == "timm":
        src = timm_tokens(voy, 52)
    elif kind == "shuffled":
        src = L.shuffle_tokens(voy, "within_page", 20261117)
    else:
        raise ValueError(kind)
    return [{"w": t["w"], "u": list(t["u"]), "pg": t["pg"], "ln": t["ln"], "par": t["par"], "brk": bool(t["brk"])}
            for t in src]


# ------------------------------------------------------------------ prepared corpus
class Prep:
    """Integer arrays for a corpus."""

    def __init__(self, toks):
        self.toks = toks
        self.n = len(toks)
        types = {}
        self.wid = np.array([types.setdefault(t["w"], len(types)) for t in toks])
        self.types = [None] * len(types)
        for t in toks:
            self.types[types[t["w"]]] = tuple(t["u"])
        self.type_ix = types

        def ids(key):
            d, out, prev = {}, [], None
            for t in toks:
                out.append(d.setdefault(t[key], len(d)))
            return np.array(out)
        self.ln, self.par, self.pg = ids("ln"), ids("par"), ids("pg")
        self.brk_cs = np.concatenate([[0], np.cumsum([1 if t["brk"] else 0 for t in toks])])
        self.wcount = np.bincount(self.wid, minlength=len(self.types))
        uc = collections.Counter()
        for ti, u in enumerate(self.types):
            for g in u:
                uc[g] += self.wcount[ti]
        self.unit_count = uc
        allu = sorted(uc)
        self.uix = {g: i + 1 for i, g in enumerate(allu)}

    def word_items(self, extra=()):
        its = [self.types[i] for i in np.nonzero(self.wcount >= MIN_N)[0]]
        names = ["".join(u) for u in its]
        for e in extra:
            if e in self.type_ix and e not in names:
                names.append(e)
        return names

    def glyph_items(self, gfinal=False):
        its = [g for g, c in self.unit_count.items() if c >= MIN_N]
        if gfinal:
            its.append("G-final")
        return its


def strip_type(u, item):
    """-> (stripped tuple, changed, side) side: +1 junction after, -1 before."""
    if item == "G-final":
        if u and u[-1] in ("m", "g"):
            return u[:-1], True, 1
        return u, False, 0
    idx = [i for i, g in enumerate(u) if g == item]
    if not idx:
        return u, False, 0
    s = tuple(g for g in u if g != item)
    side = 1 if idx[0] >= len(u) / 2 else -1
    return s, True, side


def removal(P, item, family):
    """-> dict with S (orig idx of kept tokens), swid (stripped word ids), J (bool per junction
    k between S[k], S[k+1]), usable (bool per junction), plus carrier info for S3."""
    n = P.n
    if family == "word":
        x = P.type_ix[item]
        keep = P.wid != x
        S = np.nonzero(keep)[0]
        swid = P.wid[S]
        J = np.diff(S) > 1
        info = None
    else:
        newids, smap, chg, side = {}, np.zeros(len(P.types), int), np.zeros(len(P.types), bool), np.zeros(len(P.types), int)
        empty = np.zeros(len(P.types), bool)
        stypes = []
        for ti, u in enumerate(P.types):
            s, c, sd = strip_type(u, item)
            if s not in newids:
                newids[s] = len(newids)
                stypes.append(s)
            smap[ti], chg[ti], side[ti], empty[ti] = newids[s], c, sd, len(s) == 0
        tok_empty = empty[P.wid]
        keep = ~tok_empty
        S = np.nonzero(keep)[0]
        swid = smap[P.wid[S]]
        m = len(S)
        J = np.zeros(max(m - 1, 0), bool)
        # carriers kept
        car = chg[P.wid[S]]
        sd = side[P.wid[S]]
        ks = np.nonzero(car & (sd > 0))[0]
        J[ks[ks < m - 1]] = True
        ks = np.nonzero(car & (sd < 0))[0] - 1
        J[ks[ks >= 0]] = True
        # emptied tokens: junction where they stood
        e_idx = np.nonzero(tok_empty)[0]
        if len(e_idx):
            pos = np.searchsorted(S, e_idx) - 1
            pos = pos[(pos >= 0) & (pos < m - 1)]
            J[pos] = True
        info = {"smap": smap, "chg": chg, "side": side, "stypes": stypes, "item": item}
    a, b = S[:-1], S[1:]
    usable = (P.pg[a] == P.pg[b]) & ((P.brk_cs[b + 1] - P.brk_cs[a + 1]) == 0)
    lend = P.ln[a] != P.ln[b]
    pend = P.par[a] != P.par[b]
    return {"S": S, "swid": swid, "J": J, "usable": usable, "lend": lend, "pend": pend, "info": info}


# ------------------------------------------------------------------ signatures
def s1_boundary(R, J=None):
    J = R["J"] if J is None else J
    n, N = J.sum(), len(J)
    if n == 0:
        return float("nan")
    vals = []
    for f in (R["lend"], R["pend"]):
        a, A = (J & f).sum(), f.sum()
        vals.append(math.log2(((a + 0.5) / (n + 1)) / ((A + 0.5) / (N + 1))))
    return float(np.mean(vals))


def _mi(l, r, V):
    c = np.bincount(l * V + r, minlength=V * V).astype(float)
    n = c.sum()
    pl = np.bincount(l, minlength=V) / n
    pr = np.bincount(r, minlength=V) / n
    nz = c > 0
    p = c[nz] / n
    li, ri = np.nonzero(nz.reshape(V, V))
    return float((p * np.log2(p / (pl[li] * pr[ri]))).sum())


def _mi_corr(l, r, V, rng, nperm=5):
    base = _mi(l, r, V)
    pm = np.mean([_mi(l, rng.permutation(r), V) for _ in range(nperm)])
    return base - pm


def collapsed(R):
    sw = R["swid"]
    cnt = np.bincount(sw)
    top = np.argsort(-cnt)[:TOPK_VOCAB]
    cmap = np.full(len(cnt), TOPK_VOCAB)
    cmap[top] = np.arange(len(top))
    return cmap[sw]


def s2_interrupt(R, J=None, seed=0, cw=None):
    J = R["J"] if J is None else J
    cw = collapsed(R) if cw is None else cw
    V = TOPK_VOCAB + 1
    U = R["usable"]
    jk = np.nonzero(J & U)[0]
    ok = np.nonzero(~J & U)[0]
    m = min(len(jk), len(ok), 3000)
    if m < 50:
        return float("nan")
    rng = np.random.default_rng(seed)
    mj, mb = [], []
    for _ in range(10):
        s = rng.choice(jk, m, replace=False)
        mj.append(_mi_corr(cw[s], cw[s + 1], V, rng))
        s = rng.choice(ok, m, replace=False)
        mb.append(_mi_corr(cw[s], cw[s + 1], V, rng))
    return float(np.mean(mb) - np.mean(mj))   # amendment A2: difference in bits


def s4_rhythm(R, J=None):
    J = R["J"] if J is None else J
    idx = np.nonzero(J)[0]
    if len(idx) < 21:
        return float("nan")
    g = np.diff(idx).astype(float)
    p = len(idx) / len(J)
    if p >= 1:
        return float("nan")
    cv = g.std() / g.mean()
    return float(1 - cv / math.sqrt(1 - p))


def s3_glyph(P, R, seed=0):
    info = R["info"]
    chg = info["chg"][P.wid]
    smap = info["smap"]
    stypes = info["stypes"]
    noncar_types = set(P.types[t] for t in np.unique(P.wid[~chg]))
    car_tok = np.nonzero(chg)[0]
    if len(car_tok) == 0:
        return float("nan")
    ctypes, ccnt = np.unique(P.wid[car_tok], return_counts=True)
    tot, att = 0, 0
    for t, c in zip(ctypes, ccnt):
        s = stypes[smap[t]]
        if len(s) == 0:
            continue
        tot += c
        att += c * (s in noncar_types)
    if tot == 0:
        return float("nan")
    A_X = att / tot
    # A_0: random non-carrier token of same length, delete unit at same position class
    rng = random.Random(seed)
    nc_by_len = collections.defaultdict(list)
    for t in np.unique(P.wid[~chg]):
        nc_by_len[len(P.types[t])].append((t, P.wcount[t]))
    pools = {}
    for ln, lst in nc_by_len.items():
        ids = [t for t, _ in lst]
        w = np.cumsum([c for _, c in lst])
        pools[ln] = (ids, w)
    item = info["item"]
    vals = []
    for d in range(5):
        tot0, att0 = 0, 0
        for t, c in zip(ctypes, ccnt):
            u = P.types[t]
            if item == "G-final":
                pos = "last"
            else:
                i0 = u.index(item)
                pos = "first" if i0 == 0 else ("last" if i0 == len(u) - 1 else "mid")
            if len(u) not in pools or len(u) < 2:
                continue
            ids, w = pools[len(u)]
            for _ in range(int(min(c, 20))):
                r = ids[int(np.searchsorted(w, rng.random() * w[-1], side="right"))]
                v = P.types[r]
                if pos == "first":
                    s = v[1:]
                elif pos == "last":
                    s = v[:-1]
                else:
                    if len(v) < 3:
                        s = v[:-1]
                    else:
                        j = rng.randrange(1, len(v) - 1)
                        s = v[:j] + v[j + 1:]
                wgt = c / min(c, 20)
                tot0 += wgt
                att0 += wgt * (s in noncar_types)
        if tot0:
            vals.append(att0 / tot0)
    if not vals:
        return float("nan")
    return float(A_X - np.mean(vals))


def _h2(word_list, uix):
    seq = [0]
    for u in word_list:
        seq.extend(uix.get(g, 0) for g in u)
        seq.append(0)
    a = np.array(seq)
    V = max(uix.values()) + 1
    c = np.bincount(a[:-1] * V + a[1:], minlength=V * V).astype(float).reshape(V, V)
    n = c.sum()
    row = c.sum(1)
    nz = c > 0
    ri = np.nonzero(nz)[0]
    p = c[nz] / n
    return float(-(p * np.log2(c[nz] / row[ri])).sum())


def _group_stats(lines, rng, m):
    words = [u for ln in lines for u in ln]
    L_ = np.array([len(u) for u in words])
    dist = np.bincount(np.minimum(L_, 10), minlength=11)[1:].astype(float)
    dist /= dist.sum()
    ttr = []
    for _ in range(10):
        idx = rng.choice(len(words), m, replace=False)
        ttr.append(len(set(words[i] for i in idx)) / m)
    rep, tot = 0, 0
    for ln in lines:
        seen = set()
        for u in ln:
            rep += u in seen
            seen.add(u)
            tot += 1
    return {"len": L_.mean(), "dist": dist, "ttr": float(np.mean(ttr)), "rep": rep / tot}


def _js(p, q):
    mm = (p + q) / 2

    def kl(a, b):
        nz = a > 0
        return float((a[nz] * np.log2(a[nz] / b[nz])).sum())
    return 0.5 * kl(p, mm) + 0.5 * kl(q, mm)


def _delta(a, b, ha, hb):
    return np.array([abs(a["len"] - b["len"]), _js(a["dist"], b["dist"]), abs(a["ttr"] - b["ttr"]),
                     abs(a["rep"] - b["rep"]), abs(ha - hb)])


def s3_word(P, item, seed=0):
    x = item
    lines = collections.OrderedDict()
    for t, l in zip(P.toks, P.ln):
        lines.setdefault(l, []).append(tuple(t["u"]))
    xu = P.types[P.type_ix[x]]
    L_all = list(lines.values())
    has = np.array([xu in ln for ln in L_all])
    nx, nf = has.sum(), (~has).sum()
    if nx < 30 or nf < 30:
        return float("nan")
    Xl = [L_all[i] for i in np.nonzero(has)[0]]
    Fl = [L_all[i] for i in np.nonzero(~has)[0]]
    Xa = [[u for u in ln if u != xu] for ln in Xl]
    Xa = [ln for ln in Xa if ln]
    rng = np.random.default_rng(seed)
    ntok = lambda ls: sum(len(l) for l in ls)
    m = min(2000, ntok(Xa), ntok(Fl), ntok(Xl))
    if m < 50:
        return float("nan")
    sF = _group_stats(Fl, rng, m)
    hF = _h2([u for l in Fl for u in l], P.uix)
    db = _delta(_group_stats(Xl, rng, m), sF, _h2([u for l in Xl for u in l], P.uix), hF)
    da = _delta(_group_stats(Xa, rng, m), sF, _h2([u for l in Xa for u in l], P.uix), hF)
    # sigma: random splits of all lines into groups of the same sizes
    ds = []
    for _ in range(10):
        perm = rng.permutation(len(L_all))
        g1 = [L_all[i] for i in perm[:nx]]
        g2 = [L_all[i] for i in perm[nx:]]
        mm = min(2000, ntok(g1), ntok(g2))
        ds.append(_delta(_group_stats(g1, rng, mm), _group_stats(g2, rng, mm),
                         _h2([u for l in g1 for u in l], P.uix), _h2([u for l in g2 for u in l], P.uix)))
    sig = np.array(ds).std(0) + 1e-12
    b, a = (db / sig).sum(), (da / sig).sum()
    if b <= 0:
        return float("nan")
    return float(1 - a / b)


def score_item(P, item, family, seed=0):
    R = removal(P, item, family)
    s1 = s1_boundary(R)
    s2 = s2_interrupt(R, seed=seed)
    s4 = s4_rhythm(R)
    s3 = s3_word(P, item, seed) if family == "word" else s3_glyph(P, R, seed)
    return {"item": item, "family": family, "n_junc": int(R["J"].sum()),
            "S1": s1, "S2": s2, "S3": s3, "S4": s4}


def combine(rows):
    """rows of one family -> adds pct per signature and combined; returns sorted list."""
    for s in ("S1", "S2", "S3", "S4"):
        vals = [(r[s], i) for i, r in enumerate(rows) if r[s] == r[s]]
        vals.sort()
        n = len(vals)
        for rank, (_, i) in enumerate(vals):
            rows[i]["pct_" + s] = (rank + 1) / n if n else float("nan")
        for r in rows:
            r.setdefault("pct_" + s, float("nan"))
    for r in rows:
        p = [r["pct_" + s] for s in ("S1", "S2", "S3", "S4") if r["pct_" + s] == r["pct_" + s]]
        r["combined"] = float(np.mean(p)) if p else float("nan")
    rows.sort(key=lambda r: -(r["combined"] if r["combined"] == r["combined"] else -1))
    for k, r in enumerate(rows):
        r["rank"] = k + 1
    return rows


def relocation_null(P, item, family, n_null=N_NULL, seed0=52500):
    """z for S1, S2, S4 against J relocated at random within page (same count per page)."""
    R = removal(P, item, family)
    cw = collapsed(R)
    J = R["J"]
    a = R["S"][:-1]
    jpg = P.pg[a]
    obs = {"S1": s1_boundary(R), "S2": s2_interrupt(R, seed=0, cw=cw), "S4": s4_rhythm(R)}
    pages = collections.defaultdict(list)
    for k, g in enumerate(jpg):
        pages[g].append(k)
    pages = {g: np.array(v) for g, v in pages.items()}
    cnt = {g: int(J[v].sum()) for g, v in pages.items()}
    nulls = {"S1": [], "S2": [], "S4": []}
    for s in range(n_null):
        rng = np.random.default_rng(seed0 + s)
        Jn = np.zeros_like(J)
        for g, v in pages.items():
            if cnt[g]:
                Jn[rng.choice(v, cnt[g], replace=False)] = True
        nulls["S1"].append(s1_boundary(R, Jn))
        nulls["S2"].append(s2_interrupt(R, Jn, seed=s + 1, cw=cw))
        nulls["S4"].append(s4_rhythm(R, Jn))
    out = {}
    for k in nulls:
        v = np.array([x for x in nulls[k] if x == x])
        o = obs[k]
        if len(v) < 10 or o != o:
            out[k] = {"obs": o, "mean": float("nan"), "sd": float("nan"), "z": float("nan"), "p": float("nan")}
            continue
        sd = v.std(ddof=1)
        z = (o - v.mean()) / sd if sd > 0 else (0.0 if o == v.mean() else math.copysign(50, o - v.mean()))
        p = 0.5 * math.erfc(z / math.sqrt(2))
        out[k] = {"obs": o, "mean": float(v.mean()), "sd": float(sd), "z": float(z), "p": float(p),
                  "ratio": float(o / v.mean()) if v.mean() else float("nan")}
    return out


def holm(pvals, alpha=0.05):
    """pvals: dict key->p ; returns dict key->(adjusted p, reject)."""
    items = sorted((p, k) for k, p in pvals.items() if p == p)
    m = len(items)
    out, running = {}, 0.0
    for i, (p, k) in enumerate(items):
        adj = min(1.0, max(running, (m - i) * p))
        running = adj
        out[k] = (adj, adj < alpha)
    for k, p in pvals.items():
        out.setdefault(k, (float("nan"), False))
    return out


def jdump(obj, path):
    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=conv)
