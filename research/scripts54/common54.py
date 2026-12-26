#!/usr/bin/env python3
"""Round 54 shared code (prereg scripts54/PREREG54_WORD_SOURCE.md).

Keeps round 53 fixed (quire split, Y metrics, scoring, line-grammar tables in results53/fit.json)
and adds: FIT-only word material (sim37 pools rebuilt on the FIT pages), the section-specific
line-end maps (LES), the paragraph-opener first-unit distribution (PO) and the 12-slot grammar
learned by hard EM on FIT word types.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts53"))
import common53 as K53  # noqa: E402

K = K53.K          # common51
C47 = K53.C47
C = K53.C          # common37
L = K53.L
RES = BASE / "results54"
RES.mkdir(exist_ok=True)
FIT53 = BASE / "results53" / "fit.json"
MIN_LINES = 100
N_SLOTS = 12
_CACHE = {}


def fit_tokens():
    if "fit" not in _CACHE:
        _CACHE["fit"] = K53.subset(K.voynich(), "fit")
    return _CACHE["fit"]


def rare(u):
    return any(x.startswith("@") or x == "'" for x in u)


# ------------------------------------------------------------------ FIT-only word material
def pools_fit():
    """sim37.pools() computed on the FIT pages only (same code path, other tokens)."""
    ini, med, fin = collections.Counter(), collections.Counter(), collections.Counter()
    pre, core, suf = collections.Counter(), collections.Counter(), collections.Counter()
    unit = collections.Counter()
    for t in fit_tokens():
        u = tuple(t["u"])
        if rare(u):
            continue
        unit.update(u)
        n = len(u)
        for k in (1, 2, 3):
            if n >= k:
                ini[u[:k]] += 1
                fin[u[-k:]] += 1
        if n >= 3:
            inner = u[1:-1]
            for k in (1, 2, 3):
                for i in range(len(inner) - k + 1):
                    med[inner[i:i + k]] += 1
            pre[u[:1]] += 1
            core[inner] += 1
            suf[u[-1:]] += 1
        elif n == 2:
            pre[u[:1]] += 1
            core[()] += 1
            suf[u[-1:]] += 1
        else:
            pre[()] += 1
            core[()] += 1
            suf[u] += 1
    return {"ini": ini, "med": med, "fin": fin, "pre": pre, "core": core, "suf": suf, "unit": unit,
            "all": ini + med + fin}


def install_fit_pools(S37):
    """Replace sim37's pools cache by the FIT-only pools (call before any sim37 generator)."""
    S37._CACHE["pools"] = pools_fit()
    S37._BYLEN.clear()
    S37._SORTED.clear()


# ------------------------------------------------------------------ LES and PO tables
def cell_of(t):
    return (str(t.get("se")), str(t.get("cu")))


def les_tables(fit_tok=None):
    """Line-end excess maps per section x Currier cell (>= MIN_LINES eligible FIT lines), per section,
    per Currier language; plus the level used for every cell seen in the whole corpus."""
    t = fit_tok or fit_tokens()
    rows = [r for r in C47.line_table(t) if r["eligible"]]
    by = {"cell": collections.defaultdict(list), "se": collections.defaultdict(list), "cu": collections.defaultdict(list)}
    for r in rows:
        tl = t[r["idx"][-1]]
        se, cu = cell_of(tl)
        for lev, key in (("cell", f"{se}|{cu}"), ("se", se), ("cu", cu)):
            by[lev][key].append(r)

    def emap(rs):
        return K53._excess_map([t[r["idx"][-1]]["u"][-1] for r in rs],
                               [t[i]["u"][-1] for r in rs for i in r["idx"][1:-1]])

    maps = {lev: {k: emap(rs) for k, rs in d.items() if len(rs) >= MIN_LINES} for lev, d in by.items()}
    nlines = {lev: {k: len(rs) for k, rs in d.items()} for lev, d in by.items()}
    level = {}
    for tok in K.voynich():
        se, cu = cell_of(tok)
        key = f"{se}|{cu}"
        if key in level:
            continue
        if key in maps["cell"]:
            level[key] = ["cell", key]
        elif se in maps["se"]:
            level[key] = ["se", se]
        elif cu in maps["cu"]:
            level[key] = ["cu", cu]
        else:
            level[key] = ["global", None]
    return {"maps": maps, "n_lines": nlines, "level": level}


def po_table(fit_tok=None):
    t = fit_tok or fit_tokens()
    c = collections.Counter(x["u"][0] for x in t if x["pi"] and not rare(x["u"]))
    us = sorted(c, key=lambda u: -c[u])
    return {"units": us, "w": [float(c[u]) for u in us], "n": int(sum(c.values()))}


# ------------------------------------------------------------------ slot grammar (hard EM)
def runs(u):
    out = []
    for x in u:
        if out and out[-1][0] == x and out[-1][1] < 3:
            out[-1][1] += 1
        else:
            out.append([x, 1])
    return [tuple(r) for r in out]


def fit_slots(fit_tok=None, n_slots=N_SLOTS, n_iter=15, alpha=0.1, log=None):
    t = fit_tok or fit_tokens()
    cnt = collections.Counter(tuple(x["u"]) for x in t if not rare(x["u"]))
    words = [(runs(list(w)), n) for w, n in cnt.items()]
    words = [(r, n) for r, n in words if 1 <= len(r) <= n_slots]
    units = sorted({u for r, _ in words for u, _ in r})
    ui = {u: i for i, u in enumerate(units)}
    U, Sn = len(units), n_slots
    # run length per unit (global)
    rl = np.full((U, 3), alpha)
    for r, n in words:
        for u, k in r:
            rl[ui[u], k - 1] += n
    rl /= rl.sum(1, keepdims=True)
    # init emissions from mean relative position
    pos, cntu = np.zeros(U), np.zeros(U)
    for r, n in words:
        m = len(r)
        for i, (u, _) in enumerate(r):
            pos[ui[u]] += n * (i / (m - 1) if m > 1 else 0.5)
            cntu[ui[u]] += n
    pos /= np.maximum(cntu, 1)
    centers = (np.arange(Sn) + 0.5) / Sn
    E = cntu[None, :] * np.exp(-((pos[None, :] - centers[:, None]) ** 2) / (2 * 0.08 ** 2)) + alpha
    E /= E.sum(1, keepdims=True)
    # transitions: rows 0..Sn (0 = start, s+1 = after slot s), cols 0..Sn (Sn = END)
    Tr = np.zeros((Sn + 1, Sn + 1))
    for a in range(Sn + 1):
        for b in range(Sn + 1):
            if b == Sn or b >= a:
                Tr[a, b] = 1.0
    Tr[0, Sn] = 0.0
    Tr /= Tr.sum(1, keepdims=True)
    hist = []
    for it in range(n_iter):
        lE, lT = np.log(E), np.log(np.maximum(Tr, 1e-300))
        nE = np.full((Sn, U), alpha)
        nT = np.zeros((Sn + 1, Sn + 1))
        tot_ll, conf = 0.0, 0.0
        for r, n in words:
            path, ll = viterbi(r, ui, lE, lT, Sn)
            if path is None:
                continue
            tot_ll += n * ll
            prev = 0
            ok = True
            for (u, _), s in zip(r, path):
                nE[s, ui[u]] += n
                nT[prev, s] += n
                prev = s + 1
                if E[s, ui[u]] < 0.01:
                    ok = False
            nT[prev, Sn] += n
            conf += n * ok
        E = nE / nE.sum(1, keepdims=True)
        mask = np.zeros_like(Tr, bool)
        for a in range(Sn + 1):
            for b in range(Sn + 1):
                mask[a, b] = (b == Sn and a > 0) or (b < Sn and b >= a)
        nT = np.where(mask, nT + alpha, 0.0)
        Tr = nT / np.maximum(nT.sum(1, keepdims=True), 1e-300)
        ntok = sum(n for _, n in words)
        hist.append([it, tot_ll / ntok, conf / ntok])
        if log:
            log(f"slot EM it {it} mean ll {tot_ll / ntok:.3f} conformance {conf / ntok:.3f}")
    # conformance over all FIT tokens (words with > n_slots runs or rare glyphs count as non-conformant)
    nall = sum(1 for x in t)
    return {"units": units, "E": E.tolist(), "Tr": Tr.tolist(), "rl": rl.tolist(), "n_slots": Sn,
            "history": hist, "conformance_fit_types": hist[-1][2] if hist else None,
            "conformance_fit_tokens": (hist[-1][2] * sum(n for _, n in words) / nall) if hist else None}


def viterbi(r, ui, lE, lT, Sn):
    m = len(r)
    if m > Sn:
        return None, -np.inf
    NEG = -1e18
    dp = np.full((m, Sn), NEG)
    bp = np.zeros((m, Sn), int)
    u0 = ui[r[0][0]]
    dp[0] = lT[0, :Sn] + lE[:, u0]
    for i in range(1, m):
        ue = lE[:, ui[r[i][0]]]
        for s in range(Sn):
            # previous slot p <= s ... strictly increasing: p < s; transition row p+1, col s
            if s == 0:
                continue
            cand = dp[i - 1, :s] + lT[1:s + 1, s]
            k = int(np.argmax(cand))
            dp[i, s] = cand[k] + ue[s]
            bp[i, s] = k
    fin = dp[m - 1] + lT[1:Sn + 1, Sn]
    s = int(np.argmax(fin))
    if fin[s] <= NEG / 2:
        return None, -np.inf
    path = [s]
    for i in range(m - 1, 0, -1):
        s = bp[i, s]
        path.append(s)
    return path[::-1], float(fin.max())


class SlotGen:
    def __init__(self, sm):
        self.units = sm["units"]
        self.E = [np.cumsum(row).tolist() for row in sm["E"]]
        self.Tr = [np.cumsum(row).tolist() for row in sm["Tr"]]
        self.rl = [np.cumsum(row).tolist() for row in sm["rl"]]
        self.Sn = sm["n_slots"]
        self.ui = {u: i for i, u in enumerate(self.units)}
        self.idx = list(range(len(self.units)))

    def word(self, rng):
        for _ in range(50):
            st, out = 0, []
            while True:
                s = rng.choices(range(self.Sn + 1), cum_weights=self.Tr[st])[0]
                if s == self.Sn:
                    break
                ui = rng.choices(self.idx, cum_weights=self.E[s])[0]
                k = rng.choices((1, 2, 3), cum_weights=self.rl[ui])[0]
                out += [self.units[ui]] * k
                st = s + 1
            if out:
                return out
        return ["y"]


def jdump(obj, path):
    K.jdump(obj, path)
