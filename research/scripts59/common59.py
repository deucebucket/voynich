#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 59 shared code (prereg scripts59/PREREG59_PLANT_COUNTS.md, issues #143 #119).

Pages, part counts (Owner's dashboard counts first, rater A otherwise), per-page text measures
M1-M13 (corpus 10b, voynich_running), covariates, the herbal skeleton for control corpora, and
the count-keyed reading orders (round 49's Corpus / nwce / order machinery).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import json
import math
import pathlib
import sqlite3
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RES = BASE / "results59"
RES.mkdir(exist_ok=True)
VERSION = "10b"
PARTS = ["leaves", "flowers", "petals", "roots", "stems", "knots"]
MEASURES = ["M1_paragraphs", "M2_lines", "M3_words", "M4_words_per_line", "M5_words_per_par",
            "M6_lines_first_par", "M7_words_first_line", "M8_gallows", "M9_pf_gallows",
            "M10_prefix_share", "M11_firstglyph_repeat", "M12_types", "M13_glyphs"]
MATCH_TARGETS = ["M1_paragraphs", "M2_lines", "M6_lines_first_par", "M7_words_first_line",
                 "M8_gallows", "M9_pf_gallows"]
PREFIX_UNITS = {"s", "d", "t", "o", "sh"}
SHUF_SEED = 5901
_C = {}


def jdump(obj, path):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=conv))


# ------------------------------------------------------------------ pages
def page_sets():
    return json.loads((BASE / "results21/page_sets.json").read_text())


def voynich():
    if "voy" not in _C:
        _C["voy"] = L.load_corpus("voynich_running", version=VERSION)
    return _C["voy"]


def pages():
    """The round-21 herbal pages that have paragraph text in voynich_running 10b (manuscript order)."""
    have = {t["pg"] for t in voynich()}
    return [p for p in page_sets()["pages"] if p in have]


def herbal_tokens():
    ps = set(pages())
    return [dict(t) for t in voynich() if t["pg"] in ps]


# ------------------------------------------------------------------ counts
OWNER_ROOTS = {"f2r": 6, "f4v": 6, "f5r": 4, "f6r": 8, "f6v": 14, "f7r": 2, "f8r": 5, "f8v": 3, "f9r": 4}
OWNER_KNOTS_ZERO = {"f1v", "f2r", "f2v", "f6v"}       # null value + note "no knots"/"none"


def owner_rows():
    con = sqlite3.connect(f"file:{BASE / 'var/workshop.db'}?mode=ro", uri=True)
    rows = con.execute("select page, field, value, note, ts_ms from page_measurements "
                       "where author='owner' order by page, field, ts_ms").fetchall()
    con.close()
    return rows


def owner_counts(f4v_leaves=29):
    """Prereg rules: latest non-null value per (page, field); notes as fixed in the prereg."""
    out = collections.defaultdict(dict)
    for page, field, value, note, ts in owner_rows():
        if value is not None and field in ("leaves", "flowers", "knots"):
            out[page][field] = int(value)             # rows are in ts order: last wins
    for p, v in OWNER_ROOTS.items():
        out[p]["roots"] = v
    for p in OWNER_KNOTS_ZERO:
        out[p].setdefault("knots", 0)
    out["f8r"]["flowers"] = 0
    out["f7r"]["petals"] = 8
    out["f4v"]["leaves"] = f4v_leaves
    out["f6v"]["leaves"] = 5
    return {p: dict(d) for p, d in out.items()}


def rater(name):
    return json.loads((RES / f"counts_{name}.json").read_text())


def count_table(source="primary", f4v_leaves=29):
    """Rows in pages() order; dict part -> np.array (float, nan = missing); plus source tags."""
    A = rater("raterA")
    J = owner_counts(f4v_leaves) if source == "primary" else {}
    P = pages()
    tab = {k: np.full(len(P), np.nan) for k in PARTS}
    src = {k: [] for k in PARTS}
    for i, p in enumerate(P):
        for k in PARTS:
            if k in J.get(p, {}):
                tab[k][i] = J[p][k]
                src[k].append("owner")
            elif p in A and A[p].get(k) is not None:
                tab[k][i] = float(A[p][k])
                src[k].append("A")
            else:
                src[k].append("missing")
    return tab, src


# ------------------------------------------------------------------ text measures
def is_gallows(u):
    return any(c in u for c in "ktpf") and not u.startswith("@")


def is_pf(u):
    return any(c in u for c in "pf") and not u.startswith("@")


def page_structure(toks):
    """toks: one page's tokens in order -> list of paragraphs, each a list of lines (token lists)."""
    pars, cur_par, cur_line, last_ln = [], [], [], None
    for t in toks:
        if t["ln"] != last_ln and cur_line:
            cur_par.append(cur_line)
            cur_line = []
        if t.get("pi") and t["ln"] != last_ln and cur_par:
            pars.append(cur_par)
            cur_par = []
        cur_line.append(t)
        last_ln = t["ln"]
    if cur_line:
        cur_par.append(cur_line)
    if cur_par:
        pars.append(cur_par)
    return pars


def measures_page(toks, prefix_units=PREFIX_UNITS, voynich_glyphs=True):
    pars = page_structure(toks)
    lines = [l for p in pars for l in p]
    nw = len(toks)
    m = {"M1_paragraphs": len(pars), "M2_lines": len(lines), "M3_words": nw,
         "M4_words_per_line": nw / len(lines), "M5_words_per_par": nw / len(pars),
         "M6_lines_first_par": len(pars[0]), "M7_words_first_line": len(lines[0])}
    units = [u for t in toks for u in t["u"]]
    m["M8_gallows"] = sum(is_gallows(u) for u in units) if voynich_glyphs else float("nan")
    m["M9_pf_gallows"] = sum(is_pf(u) for u in units) if voynich_glyphs else float("nan")
    elig = [l for p in pars for l in p[1:] if len(l) >= 3]
    m["M10_prefix_share"] = (sum(l[0]["u"][0] in prefix_units for l in elig) / len(elig)) if elig else float("nan")
    pairs = [(a, b) for p in pars for a, b in zip(p[:-1], p[1:])]
    m["M11_firstglyph_repeat"] = (sum(a[0]["u"][0] == b[0]["u"][0] for a, b in pairs) / len(pairs)) if pairs else float("nan")
    m["M12_types"] = len({t["w"] for t in toks})
    m["M13_glyphs"] = len(units)
    return m


def by_page(tokens):
    g = collections.OrderedDict()
    for t in tokens:
        g.setdefault(t["pg"], []).append(t)
    return g


def top_line_initial_units(tokens, k=5):
    c = collections.Counter()
    for pg, toks in by_page(tokens).items():
        for p in page_structure(toks):
            for l in p[1:]:
                c[l[0]["u"][0]] += 1
    return {u for u, _ in c.most_common(k)}


def measure_matrix(tokens, prefix_units=PREFIX_UNITS, voynich_glyphs=True):
    """Rows in pages() order. NaN rates are imputed with the column median (deviation D1)."""
    g = by_page(tokens)
    P = pages()
    M = np.array([[measures_page(g[p], prefix_units, voynich_glyphs)[k] for k in MEASURES] for p in P], float)
    n_imp = {}
    for j, k in enumerate(MEASURES):
        bad = ~np.isfinite(M[:, j])
        if bad.any() and (~bad).any():
            M[bad, j] = np.median(M[~bad, j])
            n_imp[k] = int(bad.sum())
    return M, n_imp


# ------------------------------------------------------------------ covariates
def covariates():
    from PIL import Image
    ps = page_sets()
    P = pages()
    area = []
    for p in P:
        with Image.open(BASE / "library/manuscripts/voynich/source" / ps["files"][p]) as im:
            area.append(math.log(im.size[0] * im.size[1]))
    A = rater("raterA")
    share = [float(A[p]["draw_share"]) for p in P]
    hc = {}
    for pg, toks in by_page(herbal_tokens()).items():
        hd = collections.Counter(t["hd"] for t in toks).most_common(1)[0][0]
        cu = collections.Counter(t["cu"] for t in toks if t["cu"]).most_common(1)
        hc[pg] = (hd, cu[0][0] if cu else None)
    # pages with a missing Currier label take their hand's level
    hand_cu = collections.defaultdict(collections.Counter)
    for hd, cu in hc.values():
        if cu:
            hand_cu[hd][cu] += 1
    strata = []
    for p in P:
        hd, cu = hc[p]
        if cu is None:
            cu = hand_cu[hd].most_common(1)[0][0]
        strata.append(f"{hd}{cu}")
    return np.array(area), np.array(share), strata


def design(area, share, strata):
    from scipy.stats import rankdata
    lev = sorted(set(strata))
    cols = [np.ones(len(area)), rankdata(area), rankdata(share)]
    for lv in lev[1:]:
        cols.append(np.array([s == lv for s in strata], float))
    return np.column_stack(cols), lev


def residual_ranks(Y, X):
    """Rank each column of Y, residualise on X, centre and scale to unit norm."""
    from scipy.stats import rankdata
    R = np.column_stack([rankdata(Y[:, j]) for j in range(Y.shape[1])])
    beta, *_ = np.linalg.lstsq(X, R, rcond=None)
    E = R - X @ beta
    E = E - E.mean(0)
    nrm = np.linalg.norm(E, axis=0)
    nrm[nrm == 0] = np.nan
    return E / nrm


# ------------------------------------------------------------------ skeleton for controls
def lay_on_skeleton(skel, words_tokens, offset=0):
    """Replace each skeleton token's word with the control's running words from `offset`."""
    n = len(words_tokens)
    out = []
    for i, t in enumerate(skel):
        s = words_tokens[(offset + i) % n]
        d = dict(t)
        d["w"], d["u"] = s["w"], list(s["u"])
        out.append(d)
    return out


def control_words(name):
    sys.path.insert(0, str(BASE / "scripts49"))
    if name in ("latin_bede", "italian_dante"):
        return L.load_corpus(name, version=VERSION)
    if name == "encrypted_bede":
        return L.substitution_encrypt(L.load_corpus("latin_bede", version=VERSION), seed=1)[0]
    if name == "timm":
        import common49
        return common49.timm(0)
    raise ValueError(name)


def shuffled_within_page(tokens, seed=SHUF_SEED):
    rng = np.random.default_rng(seed)
    out = [dict(t) for t in tokens]
    for pg, idx in collections.OrderedDict((p, [i for i, t in enumerate(tokens) if t["pg"] == p])
                                           for p in dict.fromkeys(t["pg"] for t in tokens)).items():
        perm = rng.permutation(idx)
        for i, j in zip(idx, perm):
            out[i]["w"], out[i]["u"] = tokens[j]["w"], list(tokens[j]["u"])
    return out


def control_corpus(name, offset=0):
    skel = herbal_tokens()
    if name == "voynich":
        return skel
    if name == "shuffled":
        return shuffled_within_page(skel)
    return lay_on_skeleton(skel, control_words(name), offset)
