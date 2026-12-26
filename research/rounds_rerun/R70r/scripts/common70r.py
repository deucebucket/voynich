"""Round 70r shared code (prereg rounds_rerun/R70r/PREREG70R_EDGE_STRIPPED_RERUN.md).

Everything statistical is round 70's own code, loaded from scripts70/701_edge_stripped.py (M): break and
junction records, transforms, PairTest (G, P, W), calibrate, apply_edge_rules (model A), closed_lines,
closed_prose, prose (Pliny truncation), holm.  This module adds: data loading through lib_r10, edge sets for
non-EVA alphabets (prereg rule), a draw-keeping wrapper around PairTest's permutation, the scribal manuscript
corpora, the second edge-rule model (B), and the planted-continuation positive control.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import gzip
import importlib.util
import json
import math
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from lib_r10 import controls as KC, nulls as N, strata as S, transcriptions as T, results as W  # noqa: E402

_spec = importlib.util.spec_from_file_location("es70", REPO / "scripts70" / "701_edge_stripped.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
K = M.K          # scripts51/common51
L = M.L          # lib10

ROUND = "70r"
PREREG = "rounds_rerun/R70r/PREREG70R_EDGE_STRIPPED_RERUN.md"
RES = REPO / "results70r"
OPS, STRIP_OPS, MEASURES = M.OPS, M.STRIP_OPS, M.MEASURES
N_PERM_VOY = 2000
N_PERM_CTRL = 1000
N_PERM_SEEDED = 1000
SEED_MAIN = 7001
MIN_CELL = 150
N_REF = 30
N_PERM_REF = 500
N_BREAKS_ZL = 3282
PRIMARY_STRATA = [("all", None, "all"), ("hand", "1", "hand=1"), ("hand", "2", "hand=2"), ("hand", "3", "hand=3"),
                  ("currier", "A", "currier=A"), ("currier", "B", "currier=B")]
SCRIBAL = REPO / "rounds_rerun" / "R70r" / "data" / "scribal_lines.json.gz"
ROUND_DIGITS = 7


# ------------------------------------------------------------------ data
def carving_for(tid):
    return "glyph" if T.alphabet_of(tid) == "eva" else "raw"


def voynich(tid, spaces="split"):
    return K.with_par(T.load(tid, "running", carving_for(tid), spaces))


def control_set(tid, spaces="split", voy=None):
    """lib_r10 standard controls on this transcription's skeleton (one call), paragraph ids added."""
    sets = KC.load_set(tid, carving_for(tid), spaces, voynich=voy)
    return {k: K.with_par(v) for k, v in sets.items()}


def edge_sets(tid, tokens):
    """Prereg: EVA files use round 70's sets; other alphabets the 5 / 2 most line-edge-enriched units."""
    if T.alphabet_of(tid) == "eva":
        return set(M.PFX_V), set(M.MRK_V), {"rule": "round 70 EVA sets"}
    return derived_edge_sets(tokens)


def derived_edge_sets(tokens):
    el = K.eligible_lines(tokens)
    first = collections.Counter(tokens[idx[0]]["u"][0] for idx in el if len(tokens[idx[0]]["u"]) >= 2)
    midf = collections.Counter(tokens[i]["u"][0] for idx in el for i in idx[1:-1])
    last = collections.Counter(tokens[idx[-1]]["u"][-1] for idx in el)
    midl = collections.Counter(tokens[i]["u"][-1] for idx in el for i in idx[1:-1])
    nf, nmf, nl, nml = sum(first.values()), sum(midf.values()), sum(last.values()), sum(midl.values())

    def rank(c, n, m, nm):
        r = {u: (c[u] / n) / (m[u] / nm) if m[u] else math.inf for u in c if c[u] >= 20}
        return sorted(r.items(), key=lambda kv: (-kv[1], kv[0]))
    pr, mr = rank(first, nf, midf, nmf), rank(last, nl, midl, nml)
    return ({u for u, _ in pr[:5]}, {u for u, _ in mr[:2]},
            {"rule": "derived", "pfx_ranked": pr[:8], "mrk_ranked": mr[:6]})


def scribal_sets():
    with gzip.open(SCRIBAL, "rt", encoding="utf-8") as f:
        return json.load(f)


def scribal_tokens(name, min_breaks=None):
    """A scribal set as a lib10-format token list (page = ALTO file, paragraph = TextBlock).  With min_breaks,
    pages are taken round-robin over manuscripts until at least that many breaks (prereg)."""
    recs = scribal_sets()["sets"][name]
    pages = collections.OrderedDict()
    for r in recs:
        pages.setdefault(r["page"], []).append(r)
    if min_breaks:
        by_ms = collections.OrderedDict()
        for pg, rs in pages.items():
            by_ms.setdefault(rs[0]["ms"], []).append(pg)
        order, k = [], 0
        while any(by_ms.values()):
            for ms in list(by_ms):
                if by_ms[ms]:
                    order.append(by_ms[ms].pop(0))
        keep, run = [], 0
        for pg in order:
            if run >= min_breaks:
                break
            keep.append(pg)
            run += len(K.breaks(_tok_pages({pg: pages[pg]})))
        pages = collections.OrderedDict((pg, pages[pg]) for pg in keep)
    return _tok_pages(pages)


def _tok_pages(pages):
    toks = []
    for pg, rs in pages.items():
        for r in rs:
            par = f"{pg}#{r['block']}"
            for k, ws in enumerate(r["lines"]):
                for j, w in enumerate(ws):
                    u = _units(w)
                    toks.append({"w": w, "u": u, "pg": pg, "ln": f"{par}:{k}", "pi": k == 0 and j == 0,
                                 "par": par, "lt": "paragraph", "cu": None, "hd": None, "se": None, "brk": False})
    return K._finish(toks)


def _units(w):
    import unicodedata
    out = []
    for ch in w:
        if unicodedata.category(ch)[0] == "M" and out:
            out[-1] += ch
        else:
            out.append(ch)
    return out


def prose_texts():
    """Natural running prose for C1 / C2 (name -> tokens).  Language controls on the zl skeleton come from
    lib_r10 (with the encrypted Latin); prints from round 51; scribal manuscripts from rounds_rerun/R70r/data."""
    sets = control_set("zl")
    out = collections.OrderedDict()
    for k in ("latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted"):
        out[k] = sets[k]
    out["scribal_latin_prose"] = scribal_tokens("latin_prose", min_breaks=N_BREAKS_ZL)
    out["scribal_italian_prose"] = scribal_tokens("italian_prose")
    for k in ("herbarium_de", "pittura_it", "pliny_la", "coloquios_pt"):
        out[k] = M.prose(k)
    return out


GATED_C1 = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted",
            "scribal_latin_prose", "scribal_italian_prose", "herbarium_de", "pittura_it", "pliny_la"]
C2_TEXTS = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose", "scribal_latin_prose",
            "scribal_italian_prose", "herbarium_de", "pittura_it", "pliny_la", "coloquios_pt"]
C2_GATED = [t for t in C2_TEXTS if t != "coloquios_pt"]


# ------------------------------------------------------------------ permutation with every draw kept
def pt_draws(pt, n_perm, seed):
    """PairTest's own permutation (round 70: B permuted within page), returning obs (3,) and null (n_perm, 3)."""
    obs = np.array(pt.stats(pt.ident))
    rng = np.random.default_rng(seed)
    null = np.empty((n_perm, 3))
    for t in range(n_perm):
        order = np.lexsort((rng.random(pt.n), pt.pgc))
        null[t] = pt.stats(order)
    return obs, null


def record(obs, values, seed, n_items, digits=ROUND_DIGITS):
    vals = [round(float(v), digits) for v in values]
    r = N.summarize(float(obs), vals, "greater", kind="within_page_B_permutation", seed0=seed)
    r["n_items"] = n_items
    return r


class Corpus:
    """One corpus with its breaks and, per operation, the transformed break pairs and attested table."""

    def __init__(self, tokens, pfx, mrk):
        self.pfx, self.mrk = pfx, mrk
        self.brk = M.break_records(tokens)
        self.jun = M.junction_records(tokens)
        self._op = {}

    def op(self, op):
        if op not in self._op:
            bp = M.apply_op(self.brk, op, self.pfx, self.mrk)
            jp = M.apply_op(self.jun, op, self.pfx, self.mrk)
            self._op[op] = (bp, jp, M.attested_table(jp))
        return self._op[op]

    def n_breaks(self, pages=None):
        return sum(1 for r in self.brk if pages is None or r[2] in pages)

    def test(self, op, pages, n_perm, seed):
        bp, _, att = self.op(op)
        sub = [r for r in bp if pages is None or r[2] in pages]
        pt = M.PairTest(sub, att)
        if pt.n < 30:
            return None, pt.n
        return pt_draws(pt, n_perm, seed), pt.n

    def within_ref(self, op, pages, n_draws=N_REF, n_perm=N_PERM_REF):
        """Round 70's matched within-line reference (equal-n per-page junction draws), n_draws draws."""
        bp, jp_all, att = self.op(op)
        bp = [r for r in bp if pages is None or r[2] in pages]
        jp = [r for r in jp_all if pages is None or r[2] in pages]
        need = collections.Counter(r[2] for r in bp)
        bypg = collections.defaultdict(list)
        for r in jp:
            bypg[r[2]].append(r)
        zs = {m: [] for m in MEASURES}
        for d in range(n_draws):
            rng = np.random.default_rng(7010 + d)
            samp = []
            for pg, k in need.items():
                c = bypg.get(pg, [])
                if c:
                    sel = rng.choice(len(c), min(k, len(c)), replace=False)
                    samp += [c[i] for i in sel]
            rr = M.PairTest(samp, att).run(n_perm, 7020 + d)
            for m in MEASURES:
                zs[m].append(rr[m].get("z", float("nan")))
        return {m: {"z_mean": float(np.nanmean(zs[m])), "z_sd": float(np.nanstd(zs[m])), "n_draws": n_draws,
                    "z_all": [float(x) for x in zs[m]]} for m in MEASURES}


def pages_of(tokens, axis, value):
    return {t["pg"] for t in S.select(tokens, axis, value)}


def seeded_summary(tokens, pfx, mrk, n_perm, seed, strata=None):
    """All ops x measures with empirical p (n_perm), Holm over the 15 stripped tests, per stratum
    (strata: list of (label, page set or None)).  For seeded controls: per-seed z, p, Holm, any-significant."""
    C = Corpus(tokens, pfx, mrk)
    strata = strata or [("all", None)]
    out = {}
    for label, pages in strata:
        row, ps = {"n_breaks": C.n_breaks(pages)}, {}
        for op in OPS:
            res, n = C.test(op, pages, n_perm, seed)
            for k, m in enumerate(MEASURES):
                if res is None:
                    row[f"{op}.{m}"] = {"n": n}
                    continue
                obs, null = res
                r = N.summarize(obs[k], null[:, k], "greater", seed0=seed, min_draws=0)
                row[f"{op}.{m}"] = {"n": n, "obs": r["observed"], "z": r["z"], "p": r["p_emp"]}
                if op in STRIP_OPS and r["p_emp"] is not None:
                    ps[f"{op}.{m}"] = r["p_emp"]
        keys = list(ps)
        adj = dict(zip(keys, N.holm([ps[k] for k in keys])))
        row["holm"] = adj
        row["any_sig"] = any(adj[k] <= 0.05 and (row[k]["z"] or 0) > 0 for k in keys)
        out[label] = row
    return out


# ------------------------------------------------------------------ edge-rule model B and the plant
def apply_edge_rules_b(tokens, cal, seed):
    """Model B (prereg): overwrite only, at twice model A's rates; alternation by overwrite."""
    rng = random.Random(seed)
    out = [dict(t, u=list(t["u"])) for t in tokens]
    pl = list(cal["pfx_w"].keys())
    pw = [cal["pfx_w"][k] for k in pl]
    ml = list(cal["marker_w"].keys())
    mw = [cal["marker_w"][k] for k in ml]
    r_ls, r_le = min(1.0, 2 * cal["r_ls"]), min(1.0, 2 * cal["r_le"])
    prev_first, prev_par = None, None
    for idx in L.groups(out, "ln"):
        t0, tl = out[idx[0]], out[idx[-1]]
        if not t0.get("pi") and rng.random() < r_ls:
            t0["u"] = [rng.choices(pl, weights=pw)[0]] + t0["u"][1:]
        if (not t0.get("pi") and prev_par == t0.get("par") and prev_first is not None
                and t0["u"][0] == prev_first and rng.random() < cal["a_alt"]):
            c = rng.choices([x for x in pl if x != prev_first],
                            weights=[w for x, w in zip(pl, pw) if x != prev_first])[0]
            t0["u"] = [c] + t0["u"][1:]
        if rng.random() < r_le:
            tl["u"] = tl["u"][:-1] + [rng.choices(ml, weights=mw)[0]]
        for i in (idx[0], idx[-1]):
            out[i]["w"] = "".join(out[i]["u"])
        prev_first, prev_par = t0["u"][0], t0.get("par")
    return out


def successor_map(tokens):
    m = collections.defaultdict(list)
    for idx in L.groups(tokens, "ln"):
        if tokens[idx[0]].get("lt", "paragraph") != "paragraph":
            continue
        for a, b in zip(idx[:-1], idx[1:]):
            ub = tokens[b]["u"]
            if not any(x.startswith("@") for x in ub):
                m[tuple(tokens[a]["u"])].append(tuple(ub))
    return m


def plant_continuation(tokens, e, seed, cal, succ=None):
    """P1: a fraction e of breaks gets a within-line successor of the previous last word as next-line first word,
    then with probability r_ls a Voynich prefix (FIT weights; 'h' is sh) is prepended."""
    out = [dict(t, u=list(t["u"])) for t in tokens]
    if e <= 0:
        return out
    succ = succ or successor_map(tokens)
    rng = random.Random(seed)
    back = {"h": "sh"}
    pl = [back.get(k, k) for k in cal["pfx_w"]]
    pw = list(cal["pfx_w"].values())
    for a, b in K.breaks(out):
        if rng.random() >= e:
            continue
        cand = succ.get(tuple(tokens[a]["u"]))
        if not cand:
            continue
        new = list(rng.choice(cand))
        if rng.random() < cal["r_ls"]:
            new = [rng.choices(pl, weights=pw)[0]] + new
        out[b]["u"] = new
        out[b]["w"] = "".join(new)
    return out


# ------------------------------------------------------------------ output
def write_compact(path, doc):
    """lib_r10.results validation, compact JSON (the files would otherwise be tens of MB); never overwrites."""
    path = pathlib.Path(path)
    doc = W._clean(doc)
    W.validate(doc)
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    tmp.replace(path)
    return path


def jdump(obj, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(W._clean(obj), f, ensure_ascii=False, separators=(",", ":"))
