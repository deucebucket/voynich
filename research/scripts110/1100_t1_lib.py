#!/usr/bin/env python3
"""Round 110 T1 library (prereg scripts110/PREREG110_FOLLOWUPS.md, T1; issue #437).

Round 98's line-start battery (scripts98/980_lib.py, imported, not reimplemented) on a section-balanced split
strictly within Currier B: every Currier B page is assigned to its bifolium (ZL $Q + $B); each bifolium gets the
(section, hand) stratum that holds most of its eligible Currier B lines (reported).  All pages of one bifolium go to
the same half.  Currier B has 21 bifolia, so strict alternation inside strata leaves the mixes far apart (biological:
5 bifolia; seven strata with one bifolium); the prereg therefore fixes the bifolium assignment that minimises the
(section x hand) mix difference (TVD), each half >= 40% of the lines, by exhaustive search (balanced_assignment).
Direction 1 (primary): FIT = H1, EVAL = H2.  Direction 2 (mirror): FIT = H2, EVAL = H1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, pathlib, collections, importlib.util

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
_spec = importlib.util.spec_from_file_location("l98", BASE / "scripts98" / "980_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l98"] = L
_spec.loader.exec_module(L)
sys.path.insert(0, str(BASE / "scripts42"))
import common42 as C42  # noqa: E402

RES = BASE / "results110"
RES.mkdir(exist_ok=True)
QUIRE_ORDER = "ABCDEFGHIJKLMNOPQRST"
DIRS = {"d1": ("H1", "H2"), "d2": ("H2", "H1")}   # (FIT half, EVAL half)


def b_tokens():
    """Re-carved corpus-10b running Voynich (round 98), Currier B tokens only."""
    return [t for t in L.voynich_tokens() if t.get("cu") == "B"]


def split(tokens=None):
    tk = tokens if tokens is not None else b_tokens()
    zh = C42.zl_headers()
    c = L.M.Corp(tk)
    elig = collections.Counter(c.pg[ix[0]] for ix in L.eligible(c))
    meta = {}
    for t in tk:
        meta.setdefault(t["pg"], (t.get("se"), t.get("hd")))
    bif, border = {}, {}
    for p in meta:
        h = zh.get(p, {})
        q = h.get("Q") or L.M.K53.QUIRE_FIX.get(p, "?")
        b = h.get("B") or p
        bif[p] = f"{q}{b}"
        border[bif[p]] = (QUIRE_ORDER.find(q) if q in QUIRE_ORDER else 99, int(b) if str(b).isdigit() else 99, bif[p])
    strat_lines = collections.defaultdict(collections.Counter)
    for p, b in bif.items():
        strat_lines[b][meta[p]] += elig[p]
    bstrat = {b: sorted(cnt.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0] for b, cnt in strat_lines.items()}
    by_s = collections.defaultdict(list)
    for b, s in bstrat.items():
        by_s[s].append(b)
    half_of_bif = balanced_assignment(bif, meta, elig, border)
    pages = {"H1": set(), "H2": set()}
    for p, b in bif.items():
        pages[half_of_bif[b]].add(p)
    return {"pages": pages, "bifolium_of_page": bif, "stratum_of_bifolium": {b: list(s) for b, s in bstrat.items()},
            "half_of_bifolium": half_of_bif, "eligible_lines_per_page": dict(elig), "page_meta": meta}


def balanced_assignment(bif, meta, elig, border, min_share=0.4):
    """Exhaustive search over bifolium -> half assignments (first bifolium in book order fixed in H1): the one that
    minimises the total variation distance between the two halves' (section, hand) mixes of eligible Currier B lines
    (page-level labels), subject to each half holding >= min_share of the lines.  Ties: the first in code order."""
    import numpy as np
    bifs = sorted(set(bif.values()), key=lambda b: border[b])
    strata = sorted({"%s|%s" % meta[p] for p in meta})
    A = np.zeros((len(bifs), len(strata)))
    for p, b in bif.items():
        A[bifs.index(b), strata.index("%s|%s" % meta[p])] += elig.get(p, 0)
    n = len(bifs)
    codes = np.arange(2 ** (n - 1), dtype=np.int64)
    bits = ((codes[:, None] >> np.arange(n - 1)) & 1).astype(np.float64)
    bits = np.hstack([np.zeros((len(codes), 1)), bits])          # 1 = H2
    H2 = bits @ A
    H1 = A.sum(0) - H2
    n1, n2, tot = H1.sum(1), H2.sum(1), A.sum()
    tvd = 0.5 * np.abs(H1 / np.maximum(n1, 1)[:, None] - H2 / np.maximum(n2, 1)[:, None]).sum(1)
    tvd[(n1 < min_share * tot) | (n2 < min_share * tot)] = np.inf
    i = int(np.argmin(tvd))
    return {b: ("H2" if bits[i, k] else "H1") for k, b in enumerate(bifs)}


def mix_table(sp):
    """Eligible-line counts per (section, hand) and half, and the total variation distance of the two mixes."""
    elig, meta = sp["eligible_lines_per_page"], sp["page_meta"]
    tab = collections.defaultdict(lambda: {"H1": 0, "H2": 0})
    for h in ("H1", "H2"):
        for p in sp["pages"][h]:
            tab["%s|%s" % meta[p]][h] += elig.get(p, 0)
    n = {h: sum(v[h] for v in tab.values()) for h in ("H1", "H2")}
    tvd = 0.5 * sum(abs(v["H1"] / n["H1"] - v["H2"] / n["H2"]) for v in tab.values())
    return {"by_stratum": dict(tab), "n": n, "tvd_section_hand": tvd}


if __name__ == "__main__":
    sp = split()
    mt = mix_table(sp)
    out = {"n_pages": {h: len(v) for h, v in sp["pages"].items()}, "pages": {h: sorted(v) for h, v in sp["pages"].items()},
           "half_of_bifolium": sp["half_of_bifolium"], "stratum_of_bifolium": sp["stratum_of_bifolium"], "mix": mt}
    L.jdump(out, RES / "t1_split.json")
    print(json.dumps({"n_pages": out["n_pages"], "n_lines": mt["n"], "tvd": round(mt["tvd_section_hand"], 4)}))
    for k, v in sorted(mt["by_stratum"].items(), key=lambda kv: -(kv[1]["H1"] + kv[1]["H2"])):
        print(k, v)
