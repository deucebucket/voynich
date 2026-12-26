#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 159 (Wave-5e Proposal S): faceted medical property-tag structure test.

Prereg: scripts159/PREREG159_PROPOSAL_S_FACETED_PROPERTY_TAGS.md (locked before any Voynich number).
Three axes on the 3-slot split (split_natural_3slot, imported from scripts154):
  A1 slot-entropy tiering + section specialization (outer > core), page-permutation null
  A2 label-to-same-folio-prose slot coupling, within-section cross-folio null
  A3 within-line lag-1/2 coupling carried by outer (facet) slots, within-line shuffle null
Controls (PC-FACET-TAG synthetic, NC-PROSE real prose, NC-SHUF within-section shuffled Voynich)
are written to results159/controls_159.json first; Voynich is evaluated only on certified axes
-> results159/eval_159.json.  The real-table arm is DEFERRED_NO_REAL_TABLE (data gate, prereg sec. 0).

No meanings are assigned to any slot value.

    python3 scripts159/1591_faceted_tags.py            # full run
    python3 scripts159/1591_faceted_tags.py --smoke    # controls only, few seeds -> smoke_159.json
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections
import importlib
import json
import math
import multiprocessing as mp
import os
import pathlib
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN_REPO = main_root()
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts154"))
import lib10 as L  # noqa: E402

if not (BASE / "data10" / "corpora10b.json").exists():  # git-ignored corpora live in the main checkout
    L.CORPORA_FILES["10b"] = MAIN_REPO / "data10" / "corpora10b.json"
    L.CORPORA_FILE = MAIN_REPO / "data10" / "corpora10.json"
    L.CORPORA_FILES[None] = L.CORPORA_FILES["10"] = L.CORPORA_FILE
U63 = next(p for p in (BASE / "data63/units63.json", MAIN_REPO / "data63/units63.json") if p.exists())

_M154 = importlib.import_module("1541_m4_lexicalized_barcode")
split3 = _M154.split_natural_3slot          # imported, not reimplemented (prereg sec. 1)

OUT = BASE / "results159"
OUT.mkdir(exist_ok=True)

N_NULL = 1000
B_BOOT = 200
N_BOOT_NULL = 20
K = 11                       # top-10 + OTHER
ALPHA = 0.01
SLOTS = ("pre", "core", "suf")
NC_PROSE = ("latin_bede", "italian_prose", "gerard_1633", "compleat_herbal_1694")


# ------------------------------------------------------------------ helpers
def ent_counts(c):
    c = np.asarray(c, float)
    c = c[c > 0]
    if c.sum() == 0:
        return 0.0
    p = c / c.sum()
    return float(-(p * np.log2(p)).sum())


def mi_table(t):
    t = np.asarray(t, float)
    n = t.sum()
    if n == 0:
        return 0.0
    r, c = t.sum(1, keepdims=True), t.sum(0, keepdims=True)
    nz = t > 0
    return float((t[nz] / n * np.log2(t[nz] * n / (r @ c)[nz])).sum())


def emp_p(real, null, direction):
    null = np.asarray(null, float)
    k = np.sum(null >= real) if direction == "greater" else np.sum(null <= real)
    return float((1 + k) / (1 + len(null)))


def summ(real, null, direction):
    null = np.asarray(null, float)
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return {"real": float(real), "null_mean": mu, "null_sd": sd,
            "z": (float(real) - mu) / sd if sd > 1e-15 else None,
            "ratio": float(real) / mu if abs(mu) > 1e-15 else None,
            "p": emp_p(real, null, direction), "direction": direction, "n_null": int(len(null))}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [None] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        out[i] = run
    return out


def jsd(p, q):
    m = 0.5 * (p + q)
    return 0.5 * float((p * np.log2(p / m)).sum() + (q * np.log2(q / m)).sum())


# ------------------------------------------------------------------ corpus
class Corpus:
    """Arrays for one corpus: 3 slot class rows, page/line/section ids, brk; optional labels."""

    def __init__(self, units, page, line, sec, brk, lab_units=None, lab_page=None, classes=None, cu=None):
        trip = [split3(tuple(u)) for u in units]
        self.full = {s: collections.Counter(t[i] for t in trip) for i, s in enumerate(SLOTS)}
        if classes is None:
            classes = [[v for v, _ in self.full[s].most_common(K - 1)] for s in SLOTS]
        self.classes = classes
        idx = [{v: j for j, v in enumerate(cl)} for cl in classes]
        self.cls = np.array([[idx[i].get(t[i], K - 1) for t in trip] for i in range(3)], dtype=np.int64)
        pg_map = {v: j for j, v in enumerate(dict.fromkeys(page))}
        self.page = np.array([pg_map[p] for p in page])
        ln_map = {v: j for j, v in enumerate(dict.fromkeys(line))}
        self.line = np.array([ln_map[x] for x in line])
        assert np.all(np.diff(self.line) >= 0), "lines must be contiguous and ordered"
        sec_names = sorted(set(sec))
        self.sec_names = sec_names
        sm = {v: j for j, v in enumerate(sec_names)}
        self.sec = np.array([sm[x] for x in sec])
        self.brk = np.asarray(brk, bool)
        self.cu = None if cu is None else np.asarray(cu)
        self.npg = len(pg_map)
        self.page_names = list(pg_map)
        self.page_sec = np.zeros(self.npg, int)
        self.page_sec[self.page] = self.sec
        self.pcnt = [np.zeros((self.npg, K)) for _ in range(3)]
        for i in range(3):
            np.add.at(self.pcnt[i], (self.page, self.cls[i]), 1)
        self.H = [ent_counts(np.bincount(self.cls[i], minlength=K)) for i in range(3)]
        self.Hfull = [ent_counts(list(self.full[s].values())) for s in SLOTS]
        fmap = [{v: j for j, v in enumerate(self.full[s])} for s in SLOTS]
        self.fid = np.array([[fmap[i][t[i]] for t in trip] for i in range(3)], dtype=np.int64)
        self.page_tok = [np.flatnonzero(self.page == p) for p in range(self.npg)]
        self.lab = None
        if lab_units is not None:
            ltrip = [split3(tuple(u)) for u in lab_units]
            lcls = np.array([[idx[i].get(t[i], K - 1) for t in ltrip] for i in range(3)], dtype=np.int64)
            lp = np.array([pg_map.get(p, -1) for p in lab_page])
            keep = lp >= 0
            self.lcnt = [np.zeros((self.npg, K)) for _ in range(3)]
            for i in range(3):
                np.add.at(self.lcnt[i], (lp[keep], lcls[i][keep]), 1)
            self.lab = True

    def subset(self, mask):
        """Token subset (keeps classes); returns a light copy with recomputed page structures."""
        c = object.__new__(Corpus)
        c.classes, c.full = self.classes, None
        c.cls = self.cls[:, mask]
        pg = self.page[mask]
        u, c.page = np.unique(pg, return_inverse=True)
        c.line = self.line[mask]
        c.sec, c.sec_names, c.brk = self.sec[mask], self.sec_names, self.brk[mask]
        c.npg = len(u)
        c.page_sec = np.zeros(c.npg, int)
        c.page_sec[c.page] = c.sec
        c.pcnt = [np.zeros((c.npg, K)) for _ in range(3)]
        for i in range(3):
            np.add.at(c.pcnt[i], (c.page, c.cls[i]), 1)
        c.H = [ent_counts(np.bincount(c.cls[i], minlength=K)) for i in range(3)]
        c.fid = self.fid[:, mask]
        c.Hfull = [ent_counts(np.bincount(c.fid[i])) for i in range(3)]   # Addendum A item 2
        c.page_tok = [np.flatnonzero(c.page == p) for p in range(c.npg)]
        c.lab = None
        return c


# ------------------------------------------------------------------ Axis 1
def _sec_tables(pcnt, page_list, sec_of_pages, nsec):
    oh = np.zeros((len(page_list), nsec))
    oh[np.arange(len(page_list)), sec_of_pages] = 1
    return [oh.T @ pc[page_list] for pc in pcnt]


def _boot_pages(c, rng):
    out = []
    for s in range(len(c.sec_names)):
        pp = np.flatnonzero(c.page_sec == s)
        if len(pp):
            out.append(rng.choice(pp, len(pp), replace=True))
    return np.concatenate(out)


def axis1(c, rng, n_null=N_NULL, boot=True):
    nsec = len(c.sec_names)
    allp = np.arange(c.npg)
    real = [mi_table(t) for t in _sec_tables(c.pcnt, allp, c.page_sec, nsec)]
    nulls = np.array([[mi_table(t) for t in _sec_tables(c.pcnt, allp, rng.permutation(c.page_sec), nsec)]
                      for _ in range(n_null)])
    res = {"H_class": c.H, "H_full": c.Hfull,
           "tier": bool(c.Hfull[1] > max(c.Hfull[0], c.Hfull[2]))}
    X = []
    for i, s in enumerate(SLOTS):
        r = summ(real[i], nulls[:, i], "greater")
        r["X"] = (real[i] - r["null_mean"]) / c.H[i] if c.H[i] > 0 else 0.0
        res[s] = r
        X.append(r["X"])
    for s, p in zip(SLOTS, holm([res[s]["p"] for s in SLOTS])):
        res[s]["p_holm"] = p
    o = 0 if X[0] >= X[2] else 2
    res["outer"] = SLOTS[o]
    res["D1"] = X[o] - X[1]
    if boot:
        bd = []
        for _ in range(B_BOOT):
            pl = _boot_pages(c, rng)
            ps = c.page_sec[pl]
            H = [ent_counts(c.pcnt[i][pl].sum(0)) for i in range(3)]
            rr = [mi_table(t) for t in _sec_tables(c.pcnt, pl, ps, nsec)]
            nn = np.mean([[mi_table(t) for t in _sec_tables(c.pcnt, pl, rng.permutation(ps), nsec)]
                          for _ in range(N_BOOT_NULL)], axis=0)
            xx = [(rr[i] - nn[i]) / H[i] if H[i] > 0 else 0.0 for i in range(3)]
            bd.append(xx[o] - xx[1])
        res["D1_boot_lo"] = float(np.percentile(bd, 2.5))
        res["D1_boot_hi"] = float(np.percentile(bd, 97.5))
    zo = res[SLOTS[o]]["z"]
    res["pass"] = bool(res["tier"] and res[SLOTS[o]]["p_holm"] < ALPHA and zo is not None and zo >= 3
                       and res["D1"] > 0 and res.get("D1_boot_lo", -1) > 0)
    return res


# ------------------------------------------------------------------ Axis 2
def axis2(c, rng, n_null=N_NULL):
    if c.lab is None:
        return None
    nl = c.lcnt[0].sum(1)
    npr = c.pcnt[0].sum(1)
    el = np.flatnonzero((nl >= 3) & (npr >= 30))
    secs = c.page_sec[el]
    keep = np.array([np.sum(secs == s) >= 2 for s in secs], bool)
    el = el[keep]
    secs = c.page_sec[el]
    n = len(el)

    def dist(cnt):
        d = cnt[el] + 0.5
        return d / d.sum(1, keepdims=True)
    Lp, Ls, Pp, Ps = dist(c.lcnt[0]), dist(c.lcnt[2]), dist(c.pcnt[0]), dist(c.pcnt[2])
    Jp = np.array([[jsd(Lp[i], Pp[j]) for j in range(n)] for i in range(n)])
    Js = np.array([[jsd(Ls[i], Ps[j]) for j in range(n)] for i in range(n)])
    J = 0.5 * (Jp + Js)
    groups = [np.flatnonzero(secs == s) for s in sorted(set(secs.tolist()))]

    def perm_within():
        pm = np.arange(n)
        for g in groups:
            pm[g] = g[rng.permutation(len(g))]
        return pm
    ar = np.arange(n)
    real = J[ar, ar].mean()
    pw = [perm_within() for _ in range(n_null)]
    res = {"n_pages": int(n), "pages_by_section": {c.sec_names[s]: int(np.sum(secs == s)) for s in set(secs.tolist())},
           "n_label_tokens": int(nl[el].sum())}
    res["C2"] = summ(real, [J[ar, pm].mean() for pm in pw], "less")
    res["C2_pre_only"] = summ(Jp[ar, ar].mean(), [Jp[ar, pm].mean() for pm in pw], "less")
    res["C2_suf_only"] = summ(Js[ar, ar].mean(), [Js[ar, pm].mean() for pm in pw], "less")
    res["C2_any_section_null"] = summ(real, [J[ar, rng.permutation(n)].mean() for _ in range(n_null)], "less")
    res["pass"] = bool(res["C2"]["p"] < ALPHA)
    return res


# ------------------------------------------------------------------ Axis 3
def _pair_masks(line, brk):
    bc = np.cumsum(brk)
    out = {}
    for d in (1, 2):
        out[d] = (line[d:] == line[:-d]) & (bc[d:] - bc[:-d] == 0)
    return out


def _pair_mis(cls, masks):
    r = np.zeros((3, 2))
    for i in range(3):
        x = cls[i]
        for j, d in enumerate((1, 2)):
            m = masks[d]
            t = np.bincount(x[:-d][m] * K + x[d:][m], minlength=K * K).reshape(K, K)
            r[i, j] = mi_table(t)
    return r


def _line_perm(line, rng):
    return np.lexsort((rng.random(len(line)), line))


def _qo_pairs(isqo, masks):
    return [float(np.sum(isqo[:-d][masks[d]] & isqo[d:][masks[d]])) for d in (1, 2)]


def axis3(c, rng, n_null=N_NULL, boot=True, qo=None):
    masks = _pair_masks(c.line, c.brk)
    real = _pair_mis(c.cls, masks)
    nulls, qn = [], []
    for _ in range(n_null):
        pm = _line_perm(c.line, rng)
        nulls.append(_pair_mis(c.cls[:, pm], masks))
        if qo is not None:
            qn.append(_qo_pairs(qo[pm], masks))
    nulls = np.array(nulls)
    res = {"H_class": c.H}
    tests, X = [], np.zeros((3, 2))
    for i, s in enumerate(SLOTS):
        for j, d in enumerate((1, 2)):
            r = summ(real[i, j], nulls[:, i, j], "greater")
            X[i, j] = (real[i, j] - r["null_mean"]) / c.H[i] if c.H[i] > 0 else 0.0
            r["X"] = X[i, j]
            res[f"{s}_lag{d}"] = r
            tests.append(f"{s}_lag{d}")
    for k, p in zip(tests, holm([res[k]["p"] for k in tests])):
        res[k]["p_holm"] = p
    outer = {d: (0 if X[0, j] >= X[2, j] else 2) for j, d in enumerate((1, 2))}
    res["outer"] = {d: SLOTS[o] for d, o in outer.items()}
    res["D3"] = {d: float(X[outer[d], j] - X[1, j]) for j, d in enumerate((1, 2))}
    if boot:
        bds = {1: [], 2: []}
        for _ in range(B_BOOT):
            pl = _boot_pages(c, rng)
            idx = np.concatenate([c.page_tok[p] for p in pl])
            copy_id = np.repeat(np.arange(len(pl)), [len(c.page_tok[p]) for p in pl])
            ln = c.line[idx]
            st = np.ones(len(idx), bool)
            st[1:] = (ln[1:] != ln[:-1]) | (copy_id[1:] != copy_id[:-1])
            nline = np.cumsum(st)
            cl, bk = c.cls[:, idx], c.brk[idx]
            ms = _pair_masks(nline, bk)
            H = [ent_counts(np.bincount(cl[i], minlength=K)) for i in range(3)]
            rr = _pair_mis(cl, ms)
            nn = np.mean([_pair_mis(cl[:, _line_perm(nline, rng)], ms) for _ in range(N_BOOT_NULL)], axis=0)
            xx = (rr - nn) / np.array(H)[:, None]
            for j, d in enumerate((1, 2)):
                bds[d].append(xx[outer[d], j] - xx[1, j])
        res["D3_boot_lo"] = {d: float(np.percentile(bds[d], 2.5)) for d in (1, 2)}
        res["D3_boot_hi"] = {d: float(np.percentile(bds[d], 97.5)) for d in (1, 2)}
    ok = []
    for d in (1, 2):
        k = f"{SLOTS[outer[d]]}_lag{d}"
        ok.append(res[k]["p_holm"] < ALPHA and res["D3"][d] > 0 and res.get("D3_boot_lo", {}).get(d, -1) > 0)
    res["pass_by_lag"] = {1: bool(ok[0]), 2: bool(ok[1])}
    res["pass"] = bool(any(ok))
    res["pre_lag2_over_lag1_X"] = float(X[0, 1] / X[0, 0]) if abs(X[0, 0]) > 1e-12 else None
    if qo is not None:
        rq = _qo_pairs(qo, masks)
        qn = np.array(qn)
        res["qo_pairs"] = {f"lag{d}": summ(rq[j], qn[:, j], "greater") for j, d in enumerate((1, 2))}
    return res


# ------------------------------------------------------------------ corpora
_SK = {}


def voynich_skeleton():
    if not _SK:
        t = L.load_corpus("voynich_running", version="10b")
        a = L.load_corpus("voynich_all", version="10b")
        lab = [x for x in a if x["lt"] == "label"]
        _SK.update(run=t, lab=lab)
    return _SK


def voynich_corpus(sk, shuffle_rng=None):
    t, lab = sk["run"], sk["lab"]
    units = [tuple(x["u"]) for x in t]
    lunits = [tuple(x["u"]) for x in lab]
    lpage = [x["pg"] for x in lab]
    if shuffle_rng is not None:      # NC-SHUF: within-section permutation (prose and labels separately)
        units = _perm_within([x["se"] for x in t], units, shuffle_rng)
        pse = {x["pg"]: x["se"] for x in t}
        lunits = _perm_within([pse.get(x["pg"], x["se"]) for x in lab], lunits, shuffle_rng)
    return Corpus(units, [x["pg"] for x in t], [x["ln"] for x in t], [x["se"] for x in t],
                  [x["brk"] for x in t], lunits, lpage, cu=[x["cu"] or "" for x in t])


def _perm_within(keys, items, rng):
    out = list(items)
    groups = collections.defaultdict(list)
    for i, k in enumerate(keys):
        groups[k].append(i)
    for g in groups.values():
        pm = rng.permutation(len(g))
        for a, b in zip(g, pm):
            out[a] = items[g[b]]
    return out


PRE_F = ["qo", "ch", "sh", "d"]
SUF_F = [("d", "y"), ("a", "i", "i", "n"), ("e", "d", "y"), ("a", "r"), ("o", "l"), ("a", "l"), ("e", "y"), ("o", "r")]
CORE_UNITS = ["k", "t", "p", "f", "cth", "ckh", "e", "o"]


def synthetic_corpus(sk, seed, tilt=0.5, carry=0.25):
    """PC-FACET-TAG generator (prereg sec. 3)."""
    rng = np.random.default_rng(seed)
    t, lab = sk["run"], sk["lab"]
    bank = set()
    while len(bank) < 300:
        n = rng.integers(1, 4)
        u = [CORE_UNITS[i] for i in rng.integers(0, len(CORE_UNITS), n)]
        if u[-1] == "e":
            continue
        bank.add(tuple(u))
    bank = sorted(bank)
    rng.shuffle(bank)
    zw = 1.0 / np.arange(1, 301)
    zw /= zw.sum()
    secs = sorted(set(x["se"] for x in t))
    pi_s = {s: rng.dirichlet(0.7 * np.ones(4)) for s in secs}
    psi_s = {s: rng.dirichlet(0.7 * np.ones(8)) for s in secs}
    pse = {x["pg"]: x["se"] for x in t}
    pages = list(dict.fromkeys([x["pg"] for x in t] + [x["pg"] for x in lab]))
    pi_p, psi_p = {}, {}
    for p in pages:
        s = pse.get(p)
        if s is None:
            pi_p[p], psi_p[p] = rng.dirichlet(0.7 * np.ones(4)), rng.dirichlet(0.7 * np.ones(8))
        else:
            pi_p[p] = (1 - tilt) * pi_s[s] + tilt * rng.dirichlet(0.7 * np.ones(4))
            psi_p[p] = (1 - tilt) * psi_s[s] + tilt * rng.dirichlet(0.7 * np.ones(8))

    def tok(p, prev_pre=None):
        pre = prev_pre if prev_pre is not None else int(rng.choice(4, p=pi_p[p]))
        suf = int(rng.choice(8, p=psi_p[p]))
        core = bank[int(rng.choice(300, p=zw))]
        return pre, (PRE_F[pre],) + core + SUF_F[suf], ((PRE_F[pre],), core, SUF_F[suf])
    units, ok, prev_ln, prev_pre = [], 0, None, None
    for x in t:
        cp = prev_pre if (x["ln"] == prev_ln and not x["brk"] and rng.random() < carry) else None
        pre, u, intended = tok(x["pg"], cp)
        units.append(u)
        ok += split3(u) == intended
        prev_ln, prev_pre = x["ln"], pre
    lunits = [tok(x["pg"])[1] for x in lab]
    c = Corpus(units, [x["pg"] for x in t], [x["ln"] for x in t], [x["se"] for x in t],
               [x["brk"] for x in t], lunits, [x["pg"] for x in lab])
    c.recovery = ok / len(t)
    return c


_PROSE = {}


def prose_stream(name):
    if name not in _PROSE:
        if name in ("latin_bede", "italian_prose"):
            toks = L.load_corpus(name, seg="natural")
            s = [tuple(x["u"]) for x in toks]
        else:
            d = {x["id"]: x for x in json.loads(U63.read_text())["docs"]}[name]
            s = [tuple(w) for u in d["units"] for w in (u.get("t") or []) if w.isalpha() and w.isascii()]
        _PROSE[name] = s
    return _PROSE[name]


def prose_corpus(sk, name, seed):
    rng = np.random.default_rng(seed)
    s = prose_stream(name)
    t = sk["run"]
    off = int(rng.integers(len(s)))
    units = [s[(off + i) % len(s)] for i in range(len(t))]
    return Corpus(units, [x["pg"] for x in t], [x["ln"] for x in t], [x["se"] for x in t], [False] * len(t))


# ------------------------------------------------------------------ control workers
def _job(args):
    kind, name, seed = args
    sk = voynich_skeleton()
    rng = np.random.default_rng(seed + 7)
    t0 = time.time()
    if kind == "PC":
        c = synthetic_corpus(sk, seed)
        r = {"A1": axis1(c, rng), "A2": axis2(c, rng), "A3": axis3(c, rng), "recovery": c.recovery}
    elif kind == "PCWEAK":   # Addendum A item 1: descriptive sensitivity, not gating
        c = synthetic_corpus(sk, seed, tilt=0.15, carry=0.08)
        r = {"A1": axis1(c, rng), "A2": axis2(c, rng), "A3": axis3(c, rng), "recovery": c.recovery}
    elif kind == "NCSHUF":
        c = voynich_corpus(sk, shuffle_rng=np.random.default_rng(seed))
        r = {"A2": axis2(c, rng), "A3": axis3(c, rng)}
    else:
        c = prose_corpus(sk, name, seed)
        r = {"A1": axis1(c, rng), "A3": axis3(c, rng, boot=True)}
    r.update(kind=kind, name=name, seed=seed, secs=round(time.time() - t0, 1))
    return r


def decide(passes, certified):
    ev = {a: passes[a] for a in ("A1", "A2", "A3") if a in certified}
    if len(ev) < 2:
        return "INSTRUMENT_BLIND"
    npass = sum(ev.values())
    if len(ev) == 3:
        if npass >= 2:
            return "FACET_TAG_COMPATIBLE"
        if ev["A1"] and not ev["A2"] and not ev["A3"]:
            return "PARTIAL_FACET_ONLY"
        return "FACET_TAG_FALSIFIED"
    if npass == 2:
        return "FACET_TAG_COMPATIBLE"
    if npass == 0:
        return "FACET_TAG_FALSIFIED"
    if ev.get("A1"):
        return "PARTIAL_FACET_ONLY"
    return "INSTRUMENT_BLIND"


def brief(r):
    out = {}
    if r.get("A1"):
        a = r["A1"]
        out["A1"] = {"pass": a["pass"], "tier": a["tier"], "outer": a["outer"], "D1": a["D1"],
                     "D1_lo": a.get("D1_boot_lo"), **{f"z_{s}": a[s]["z"] for s in SLOTS},
                     **{f"X_{s}": a[s]["X"] for s in SLOTS}}
    if r.get("A2"):
        a = r["A2"]
        out["A2"] = {"pass": a["pass"], "C2": a["C2"]["real"], "z": a["C2"]["z"], "p": a["C2"]["p"],
                     "ratio": a["C2"]["ratio"], "n_pages": a["n_pages"]}
    if r.get("A3"):
        a = r["A3"]
        out["A3"] = {"pass": a["pass"], "D3": a["D3"], "D3_lo": a.get("D3_boot_lo"),
                     **{k: a[k]["z"] for k in a if k.endswith(("lag1", "lag2"))}}
    return out


def run_controls(n_pc, n_nc, n_prose, procs, n_weak=10):
    jobs = [("PC", "facet", 159100 + s) for s in range(n_pc)]
    jobs += [("PCWEAK", "facet_weak", 159700 + s) for s in range(n_weak)]
    jobs += [("NCSHUF", "voynich", 159500 + s) for s in range(n_nc)]
    for k, nm in enumerate(NC_PROSE):
        jobs += [("PROSE", nm, 159200 + 100 * k + s) for s in range(n_prose)]
    voynich_skeleton()
    for nm in NC_PROSE:
        prose_stream(nm)
    with mp.get_context("fork").Pool(procs) as pool:
        res = []
        for i, r in enumerate(pool.imap_unordered(_job, jobs)):
            res.append(r)
            print(f"  [{i + 1}/{len(jobs)}] {r['kind']} {r['name']} {r['seed']} {r['secs']}s {brief(r)}", flush=True)
    res.sort(key=lambda r: (r["kind"], r["name"], r["seed"]))
    pc = [r for r in res if r["kind"] == "PC"]
    nc = [r for r in res if r["kind"] == "NCSHUF"]
    out = {"N_null": N_NULL, "B_boot": B_BOOT, "real_table_arm": "DEFERRED_NO_REAL_TABLE"}
    allc = ("A1", "A2", "A3")
    pc_ax = {a: float(np.mean([r[a]["pass"] for r in pc])) for a in allc}
    pc_ver = [decide({a: r[a]["pass"] for a in allc}, allc) for r in pc]
    out["PC_FACET_TAG"] = {
        "n": len(pc), "axis_power": pc_ax,
        "compatible_rate": float(np.mean([v == "FACET_TAG_COMPATIBLE" for v in pc_ver])),
        "recovery_mean": float(np.mean([r["recovery"] for r in pc])),
        "key_stats": {"A1_D1": [r["A1"]["D1"] for r in pc], "A2_z": [r["A2"]["C2"]["z"] for r in pc],
                      "A2_C2": [r["A2"]["C2"]["real"] for r in pc],
                      "A3_D3_lag1": [r["A3"]["D3"][1] for r in pc], "A3_D3_lag2": [r["A3"]["D3"][2] for r in pc]},
        "runs": [brief(r) for r in pc]}
    out["PC_FACET_TAG"]["pass"] = bool(out["PC_FACET_TAG"]["compatible_rate"] >= 0.85)
    wk = [r for r in res if r["kind"] == "PCWEAK"]
    out["PC_WEAK_DESCRIPTIVE"] = {
        "n": len(wk), "tilt": 0.15, "carry": 0.08, "gating": False,
        "axis_power": {a: float(np.mean([r[a]["pass"] for r in wk])) for a in allc} if wk else None,
        "compatible_rate": float(np.mean([decide({a: r[a]["pass"] for a in allc}, allc) == "FACET_TAG_COMPATIBLE"
                                          for r in wk])) if wk else None,
        "runs": [brief(r) for r in wk]}
    out["NC_SHUF"] = {"n": len(nc), "A2_fired": int(sum(r["A2"]["pass"] for r in nc)),
                      "A3_fired": int(sum(r["A3"]["pass"] for r in nc)), "runs": [brief(r) for r in nc]}
    out["NC_SHUF"]["pass_A2"] = out["NC_SHUF"]["A2_fired"] <= max(1, int(0.05 * len(nc)))
    out["NC_SHUF"]["pass_A3"] = out["NC_SHUF"]["A3_fired"] <= max(1, int(0.05 * len(nc)))
    out["NC_PROSE"] = {}
    for nm in NC_PROSE:
        rr = [r for r in res if r["kind"] == "PROSE" and r["name"] == nm]
        f = int(sum(r["A1"]["pass"] for r in rr))
        out["NC_PROSE"][nm] = {"n": len(rr), "A1_fired": f, "fpr": f / len(rr), "pass": f / len(rr) <= 0.10,
                               "A3_fired_descriptive": int(sum(r["A3"]["pass"] for r in rr)),
                               "runs": [brief(r) for r in rr]}
    out["NC_PROSE"]["pass"] = all(out["NC_PROSE"][nm]["pass"] for nm in NC_PROSE)
    cert = []
    if pc_ax["A1"] >= 0.80 and out["NC_PROSE"]["pass"]:
        cert.append("A1")
    if pc_ax["A2"] >= 0.80 and out["NC_SHUF"]["pass_A2"]:
        cert.append("A2")
    if pc_ax["A3"] >= 0.80 and out["NC_SHUF"]["pass_A3"]:
        cert.append("A3")
    out["certified_axes"] = cert
    out["evaluate_voynich"] = bool(out["PC_FACET_TAG"]["pass"] and len(cert) >= 2)
    return out


def pc_position(val, dist, direction):
    d = np.asarray(dist, float)
    return {"value": float(val), "pc_min": float(d.min()), "pc_p05": float(np.percentile(d, 5)),
            "pc_p95": float(np.percentile(d, 95)), "pc_mean": float(d.mean()), "pc_sd": float(d.std(ddof=1)),
            "z_vs_pc": float((val - d.mean()) / d.std(ddof=1)) if d.std(ddof=1) > 0 else None,
            "direction_facetlike": direction}


def main():
    smoke = "--smoke" in sys.argv
    procs = min(14, os.cpu_count() or 4)
    t0 = time.time()
    if smoke:
        ctrl = run_controls(6, 6, 4, procs, n_weak=4)
        ctrl["smoke"] = True
        (OUT / "smoke_159.json").write_text(json.dumps(ctrl, indent=1, default=str))
        print("SMOKE done", {k: ctrl[k] for k in ("certified_axes", "evaluate_voynich")},
              ctrl["PC_FACET_TAG"]["axis_power"], ctrl["NC_SHUF"]["A2_fired"], ctrl["NC_SHUF"]["A3_fired"],
              {nm: ctrl["NC_PROSE"][nm]["A1_fired"] for nm in NC_PROSE}, f"{time.time() - t0:.0f}s")
        return
    ctrl = run_controls(30, 30, 30, procs)
    ctrl["runtime_s"] = round(time.time() - t0)
    (OUT / "controls_159.json").write_text(json.dumps(ctrl, indent=1, default=str))
    print("CONTROLS:", ctrl["certified_axes"], ctrl["evaluate_voynich"], ctrl["PC_FACET_TAG"]["axis_power"],
          ctrl["PC_FACET_TAG"]["compatible_rate"], flush=True)
    if not ctrl["evaluate_voynich"]:
        ev = {"verdict": "INSTRUMENT_BLIND", "reason": "controls failed; Voynich not evaluated",
              "certified_axes": ctrl["certified_axes"], "real_table_arm": "DEFERRED_NO_REAL_TABLE"}
        (OUT / "eval_159.json").write_text(json.dumps(ev, indent=1))
        print("REFUSING Voynich evaluation: INSTRUMENT_BLIND")
        return

    # ---- Voynich (only after controls are written and pass)
    sk = voynich_skeleton()
    v = voynich_corpus(sk)
    rng = np.random.default_rng(159000)
    cert = ctrl["certified_axes"]
    isqo = np.array([x["u"][0] == "qo" for x in sk["run"]])
    ev = {"certified_axes": cert, "real_table_arm": "DEFERRED_NO_REAL_TABLE",
          "classes": {s: [list(x) for x in v.classes[i]] for i, s in enumerate(SLOTS)},
          "n_tokens": int(v.cls.shape[1]), "n_label_tokens": len(sk["lab"])}
    ev["A1"] = axis1(v, rng) if "A1" in cert else None
    ev["A2"] = axis2(v, rng) if "A2" in cert else None
    ev["A3"] = axis3(v, rng, qo=isqo) if "A3" in cert else None
    passes = {a: ev[a]["pass"] for a in ("A1", "A2", "A3") if ev[a] is not None}
    ev["axis_pass"] = passes
    ev["verdict"] = decide(passes, cert)
    pk = ctrl["PC_FACET_TAG"]["key_stats"]
    ev["vs_PC"] = {}
    if ev["A1"]:
        ev["vs_PC"]["A1_D1"] = pc_position(ev["A1"]["D1"], pk["A1_D1"], "higher")
    if ev["A2"]:
        ev["vs_PC"]["A2_z"] = pc_position(ev["A2"]["C2"]["z"], pk["A2_z"], "lower")
    if ev["A3"]:
        for d in (1, 2):
            ev["vs_PC"][f"A3_D3_lag{d}"] = pc_position(ev["A3"]["D3"][d], pk[f"A3_D3_lag{d}"], "higher")
    ev["strata"] = {}
    for cu in ("A", "B"):
        sub = v.subset(v.cu == cu)
        ev["strata"][cu] = {"A1": axis1(sub, rng, boot=True), "A3": axis3(sub, rng, boot=True, qo=isqo[v.cu == cu])}
    ev["runtime_s"] = round(time.time() - t0)
    (OUT / "eval_159.json").write_text(json.dumps(ev, indent=1, default=str))
    print("VOYNICH:", brief(ev), "\nVERDICT:", ev["verdict"])


if __name__ == "__main__":
    main()
