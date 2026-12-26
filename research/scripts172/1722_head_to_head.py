#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 172 (#637): which slot carries within-line word order?  Preregistered head-to-head.

Prereg: PREREG172_SLOT_ORDER_HEAD_TO_HEAD.md (locked before any new Voynich number).

One splitter (split_natural_3slot, imported from scripts154), K = 11 classes per slot (top-10 + OTHER,
as R159), 9 slot-to-slot cells MI(a_i ; b_i+d) for d = 1, 2, within-line shuffle null, per-bit excess
X = (MI - null mean) / sqrt(H_a H_b).  Slot ablation contribution A_s = sum of X over the 5 cells that
involve s.  D_pre = A_pre - A_core, D_suf = A_suf - A_core with a page-block bootstrap (R159 scheme).

    python3 scripts172/1722_head_to_head.py controls   # -> results172/controls_172.json
    python3 scripts172/1722_head_to_head.py eval       # -> results172/eval_172.json (needs passing controls)
    python3 scripts172/1722_head_to_head.py controls --addendum   # Addendum A rule -> controls_172a.json
    python3 scripts172/1722_head_to_head.py eval --addendum       # -> eval_172a.json

No meanings are assigned to any slot value.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections
import importlib
import json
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
for sub in ("scripts10", "scripts154", "scripts159", "scripts23/sf23"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L  # noqa: E402

if not (BASE / "data10" / "corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = MAIN_REPO / "data10" / "corpora10b.json"
m159 = importlib.import_module("1591_faceted_tags")       # imports split_natural_3slot from scripts154
split_nat = m159.split3                                   # = scripts154 split_natural_3slot (not reimplemented)
nulls23 = importlib.import_module("nulls")                # Timm-style generator (scripts23/sf23/nulls.py)
mi_table, ent_counts, summ, _pair_masks = m159.mi_table, m159.ent_counts, m159.summ, m159._pair_masks


def _line_perm(line, rng):
    """Within-line permutation, same distribution as R159's _line_perm (lines are contiguous and
    ordered, so one float argsort of line + U[0, 0.5) permutes inside each line); faster."""
    return np.argsort(line + 0.5 * rng.random(len(line)), kind="stable")

OUT = BASE / "results172"
OUT.mkdir(exist_ok=True)
SLOTS = ("pre", "core", "suf")
LAGS = (1, 2)
B_BOOT = 200
ADDENDUM = "--addendum" in sys.argv      # PREREG172_ADDENDUM_A.md verdict rule (same data, same seeds)
SUFFIX = "a" if ADDENDUM else ""
N_BOOT_NULL = 20


def split_edge1(u):
    """Sensitivity splitter (R144-like boundaries on units): first unit / interior / last unit."""
    u = tuple(u)
    if len(u) == 0:
        return (), (), ()
    if len(u) == 1:
        return (), (), u
    return u[:1], u[1:-1], u[-1:]


SPLITTERS = {"natural": split_nat, "edge1": split_edge1}


# ------------------------------------------------------------------ corpus arrays
class Arr:
    def __init__(self, units, line, page, sec, brk, splitter="natural", K=11):
        self.K = K
        sp = SPLITTERS[splitter]
        trip = [sp(tuple(u)) for u in units]
        classes = []
        self.cls = np.zeros((3, len(units)), np.int64)
        for i in range(3):
            cnt = collections.Counter(t[i] for t in trip)
            cl = [v for v, _ in cnt.most_common(K - 1)]
            idx = {v: j for j, v in enumerate(cl)}
            self.cls[i] = [idx.get(t[i], K - 1) for t in trip]
            classes.append(cl)
        self.classes = classes
        lm = {v: j for j, v in enumerate(dict.fromkeys(line))}
        self.line = np.array([lm[x] for x in line])
        assert np.all(np.diff(self.line) >= 0)
        pm = {v: j for j, v in enumerate(dict.fromkeys(page))}
        self.page = np.array([pm[x] for x in page])
        sm = {v: j for j, v in enumerate(sorted(set(sec), key=str))}
        self.sec = np.array([sm[x] for x in sec])
        self.brk = np.asarray(brk, bool)
        self.npg = len(pm)
        self.page_sec = np.zeros(self.npg, int)
        self.page_sec[self.page] = self.sec
        self.page_tok = [np.flatnonzero(self.page == p) for p in range(self.npg)]
        self.H = np.array([ent_counts(np.bincount(self.cls[i], minlength=K)) for i in range(3)])


def cells(cls, masks, K):
    """MI[a, b, j] for slot a at i, slot b at i + d (j indexes LAGS)."""
    r = np.zeros((3, 3, len(LAGS)))
    for j, d in enumerate(LAGS):
        m = masks[d]
        for a in range(3):
            x = cls[a][:-d][m]
            for b in range(3):
                y = cls[b][d:][m]
                r[a, b, j] = mi_table(np.bincount(x * K + y, minlength=K * K).reshape(K, K))
    return r


def norm_of(H):
    return np.sqrt(np.outer(H, H))[:, :, None]


def ablation(X):
    """A_s[j] = sum of X over cells involving slot s (row s + column s, diagonal once)."""
    return np.array([X[s].sum(0) + X[:, s].sum(0) - X[s, s] for s in range(3)])


def verdict_from(Dlo, Dhi, A, Tz):
    """Prereg sec. 3 verdict for one lag.  Dlo/Dhi: (pre, suf) interval bounds of D vs core."""
    if Tz is None or Tz < 3:
        return "NO_ORDER"
    pos = [Dlo[k] > 0 for k in (0, 1)]
    neg = [Dhi[k] < 0 for k in (0, 1)]
    if all(neg):
        return "CORE"
    if any(pos) and not any(neg):
        return "OUTER(pre)" if A[0] >= A[2] else "OUTER(suf)"
    if not any(pos) and not any(neg):
        return "BALANCED"
    return "MIXED"


PAIRS = ((0, 1), (2, 1), (0, 2))          # pre-core, suf-core, pre-suf


def verdict_addendum(lo, hi, A, Tz):
    """Addendum A rule for one lag.  lo/hi: bootstrap bounds of the three pairwise differences
    (pre-core, suf-core, pre-suf); A: (pre, core, suf) ablation contributions."""
    if Tz is None or Tz < 3:
        return "NO_ORDER"
    beats = {s: set() for s in range(3)}
    for k, (a, b) in enumerate(PAIRS):
        if lo[k] > 0:
            beats[a].add(b)
        elif hi[k] < 0:
            beats[b].add(a)
    if not any(beats.values()):
        return "BALANCED"
    for s in range(3):
        if len(beats[s]) == 2:
            return {0: "OUTER(pre)", 1: "CORE", 2: "OUTER(suf)"}[s]
    third = [t for t in range(3) if all(t in beats[u] for u in range(3) if u != t)]
    if third:
        a, b = [u for u in range(3) if u != third[0]]
        return f"TIE({SLOTS[a]},{SLOTS[b]})"
    return "MIXED"


def analyse(c, rng, n_null, boot=B_BOOT, keep_cells=True):
    masks = _pair_masks(c.line, c.brk)
    real = cells(c.cls, masks, c.K)
    nl = np.array([cells(c.cls[:, _line_perm(c.line, rng)], masks, c.K) for _ in range(n_null)])
    mu, sd = nl.mean(0), nl.std(0, ddof=1)
    nrm = norm_of(c.H)
    X = (real - mu) / nrm
    Xn = (nl - mu) / nrm                      # null replicates of X
    A = ablation(X)
    T = X.sum((0, 1))
    Tn = Xn.sum((1, 2))
    Tz = [(T[j] - Tn[:, j].mean()) / Tn[:, j].std(ddof=1) for j in range(len(LAGS))]
    D = np.array([A[0] - A[1], A[2] - A[1]])  # (pre, suf) x lag
    res = {"H": c.H.tolist(), "n_pairs": {d: int(masks[d].sum()) for d in LAGS},
           "T": T.tolist(), "T_z": Tz, "A": A.tolist(), "D": D.tolist()}
    # raw-bit version (E) and R159-style diagonal raw z
    E = real - mu
    AE = ablation(E)
    res["A_rawbits"] = AE.tolist()
    res["diag_z"] = {SLOTS[a]: [float((real[a, a, j] - mu[a, a, j]) / sd[a, a, j]) for j in range(len(LAGS))]
                     for a in range(3)}
    if keep_cells:
        res["cells"] = {f"{SLOTS[a]}>{SLOTS[b]}": {f"lag{d}": {"MI": float(real[a, b, j]), "null_mean": float(mu[a, b, j]),
                                                                "null_sd": float(sd[a, b, j]),
                                                                "z": float((real[a, b, j] - mu[a, b, j]) / sd[a, b, j]),
                                                                "ratio": float(real[a, b, j] / mu[a, b, j]),
                                                                "X": float(X[a, b, j])}
                                                    for j, d in enumerate(LAGS)}
                        for a in range(3) for b in range(3)}
    if boot:
        bd = []
        for _ in range(boot):
            pl = []
            for s in range(c.sec.max() + 1):
                pp = np.flatnonzero(c.page_sec == s)
                if len(pp):
                    pl.append(rng.choice(pp, len(pp), replace=True))
            pl = np.concatenate(pl)
            idx = np.concatenate([c.page_tok[p] for p in pl])
            cid = np.repeat(np.arange(len(pl)), [len(c.page_tok[p]) for p in pl])
            ln = c.line[idx]
            st = np.ones(len(idx), bool)
            st[1:] = (ln[1:] != ln[:-1]) | (cid[1:] != cid[:-1])
            nline = np.cumsum(st)
            cl, bk = c.cls[:, idx], c.brk[idx]
            ms = _pair_masks(nline, bk)
            H = np.array([ent_counts(np.bincount(cl[i], minlength=c.K)) for i in range(3)])
            rr = cells(cl, ms, c.K)
            nn = np.mean([cells(cl[:, _line_perm(nline, rng)], ms, c.K) for _ in range(N_BOOT_NULL)], axis=0)
            Ab = ablation((rr - nn) / norm_of(H))
            bd.append([Ab[a] - Ab[b] for a, b in PAIRS])
        bd = np.array(bd)                      # boot x 3 pairs x lag
        lo, hi = np.percentile(bd, 2.5, axis=0), np.percentile(bd, 97.5, axis=0)
        res["D_lo"], res["D_hi"] = lo[:2].tolist(), hi[:2].tolist()
        res["pair_lo"], res["pair_hi"] = lo.tolist(), hi.tolist()
        res["verdict_prereg"] = {f"lag{d}": verdict_from(lo[:2, j], hi[:2, j], A[:, j], Tz[j]) for j, d in enumerate(LAGS)}
        res["verdict_addA"] = {f"lag{d}": verdict_addendum(lo[:, j], hi[:, j], A[:, j], Tz[j]) for j, d in enumerate(LAGS)}
        res["verdict"] = res["verdict_addA"] if ADDENDUM else res["verdict_prereg"]
    return res


# ------------------------------------------------------------------ corpora
_V = {}


def vtoks():
    if not _V:
        _V["run"] = L.load_corpus("voynich_running", version="10b")
    return _V["run"]


def arr_from_tokens(t, splitter="natural", K=11, units=None):
    units = units if units is not None else [tuple(x["u"]) for x in t]
    return Arr(units, [x["ln"] for x in t], [x["pg"] for x in t], [x.get("se") for x in t],
               [bool(x.get("brk")) for x in t], splitter, K)


def subset_tokens(t, hand=None, cu=None):
    return [x for x in t if (hand is None or x["hd"] == hand) and (cu is None or x["cu"] == cu)]


def plant(t, slots, p, seed, splitter="natural"):
    """PC: within-line shuffle of t, then carry slot values (prereg sec. 4).  Returns (units, recovery)."""
    sh = L.shuffle_tokens(t, "within_line", seed)
    rng = np.random.default_rng(seed + 17)
    sp = SPLITTERS[splitter]
    trip = [list(sp(tuple(x["u"]))) for x in sh]
    planted = []
    for i in range(1, len(sh)):
        if sh[i]["ln"] == sh[i - 1]["ln"] and not sh[i]["brk"]:
            for s in slots:
                if rng.random() < p:
                    trip[i][s] = trip[i - 1][s]
                    planted.append((i, s))
    units = [tuple(a) + tuple(b) + tuple(c) for a, b, c in trip]
    ok = sum(sp(units[i])[s] == tuple(trip[i][s]) for i, s in planted)
    return sh, units, (ok / len(planted) if planted else None)


def facet_units(seed, weak):
    """R159 PC-FACET-TAG / PC-WEAK generator, imported; capture the units it builds."""
    cap = {}

    class Cap:
        def __init__(self, units, page, line, sec, brk, *a, **k):
            cap.update(units=units)
    orig = m159.Corpus
    m159.Corpus = Cap
    try:
        sk = m159.voynich_skeleton()
        if weak:
            m159.synthetic_corpus(sk, seed, tilt=0.15, carry=0.08)
        else:
            m159.synthetic_corpus(sk, seed)
    finally:
        m159.Corpus = orig
    return sk["run"], cap["units"]


def control_corpus(name, seed):
    t = vtoks()
    if name == "nc_page":
        return L.shuffle_tokens(t, "within_page", seed), None
    if name == "nc_line":
        return L.shuffle_tokens(t, "within_line", seed), None
    if name in ("latin_bede", "latin_caesar", "italian_dante", "italian_prose"):
        return L.load_corpus(name, version="10b"), None
    if name == "encrypted_bede":
        return L.substitution_encrypt(L.load_corpus("latin_bede", version="10b"), seed=1)[0], None
    if name == "timm":
        return nulls23.timm_tokens(t, 8), None
    if name == "gerard_1633":
        s = m159.prose_stream(name)
        off = int(np.random.default_rng(seed).integers(len(s)))
        return [dict(x, brk=False) for x in t], [s[(off + i) % len(s)] for i in range(len(t))]
    raise ValueError(name)


SI = {"pre": 0, "core": 1, "suf": 2}
EXPECT = {"pre": "OUTER(pre)", "core": "CORE", "suf": "OUTER(suf)"}


def job(args):
    kind = args["kind"]
    seed = args["seed"]
    rng = np.random.default_rng(seed + 99)
    t0 = time.time()
    splitter = args.get("splitter", "natural")
    out = dict(args)
    if kind == "PC":
        base = vtoks() if args.get("hand") is None else subset_tokens(vtoks(), hand=args["hand"])
        slots = [SI[s] for s in args["slots"]]
        sh, units, rec = plant(base, slots, args["p"], seed, splitter)
        c = arr_from_tokens(sh, splitter, units=units)
        out["recovery"] = rec
    elif kind == "FACET":
        t, units = facet_units(seed, args["weak"])
        c = arr_from_tokens(t, units=units)
    else:
        t, units = control_corpus(args["name"], seed)
        c = arr_from_tokens(t, units=units)
    r = analyse(c, rng, n_null=args.get("n_null", 30), keep_cells=args.get("keep_cells", False))
    out.update(res=r, secs=round(time.time() - t0, 1))
    return out


def run_pool(jobs, procs):
    with mp.Pool(procs) as pool:
        res = []
        for i, r in enumerate(pool.imap_unordered(job, jobs)):
            res.append(r)
            if (i + 1) % 20 == 0 or i + 1 == len(jobs):
                print(f"  {i + 1}/{len(jobs)} done", flush=True)
    return res


def tally(rs, lag="lag1"):
    return dict(collections.Counter(r["res"]["verdict"][lag] for r in rs))


# ------------------------------------------------------------------ stages
def run_controls(procs):
    jobs = []
    for s in SLOTS:
        for p, tag in ((0.10, "strong"), (0.05, "weak")):
            jobs += [dict(kind="PC", slots=[s], p=p, level=tag, seed=1720000 + 1000 * SI[s] + k + (500 if tag == "weak" else 0))
                     for k in range(30)]
        for h in ("1", "2", "3"):
            jobs += [dict(kind="PC", slots=[s], p=0.10, level="strong", hand=h, seed=1760000 + 1000 * SI[s] + 100 * int(h) + k)
                     for k in range(10)]
        jobs += [dict(kind="PC", slots=[s], p=0.10, level="strong", splitter="edge1", seed=1770000 + 1000 * SI[s] + k)
                 for k in range(10)]
    jobs += [dict(kind="PC", slots=list(SLOTS), p=0.10, level="all", seed=1750000 + k) for k in range(10)]
    jobs += [dict(kind="FACET", weak=w, seed=1590000 + k + (100 if w else 0)) for w in (False, True) for k in range(10)]
    jobs += [dict(kind="CTL", name=n, seed=1730000 + k + (100 if n == "nc_page" else 0)) for n in ("nc_line", "nc_page") for k in range(30)]
    jobs += [dict(kind="CTL", name=n, seed=1740000, keep_cells=True)
             for n in ("latin_bede", "latin_caesar", "italian_dante", "italian_prose", "encrypted_bede", "timm", "gerard_1633")]
    t0 = time.time()
    rs = run_pool(jobs, procs)

    def sel(**kw):
        return [r for r in rs if all(r.get(k) == v for k, v in kw.items())]
    ctl = {"pc": {}, "pc_hand": {}, "pc_edge1": {}}
    gate_pc = True
    weak_notes = []
    for s in SLOTS:
        for tag in ("strong", "weak"):
            g = [r for r in sel(kind="PC", level=tag) if r["slots"] == [s] and r.get("hand") is None and r.get("splitter", "natural") == "natural"]
            hits = sum(r["res"]["verdict"]["lag1"] == EXPECT[s] for r in g)
            ctl["pc"][f"{s}_{tag}"] = {"n": len(g), "hits_lag1": hits, "tally_lag1": tally(g), "tally_lag2": tally(g, "lag2"),
                                       "hits_lag2": sum(r["res"]["verdict"]["lag2"] == EXPECT[s] for r in g),
                                       "recovery_mean": float(np.mean([r["recovery"] for r in g])),
                                       "A_mean_lag1": np.mean([[a[0] for a in r["res"]["A"]] for r in g], axis=0).tolist(),
                                       "D_mean_lag1": np.mean([[d[0] for d in r["res"]["D"]] for r in g], axis=0).tolist()}
            if tag == "strong" and hits < 27:
                gate_pc = False
            if tag == "weak" and hits < 24:
                weak_notes.append(s)
        for h in ("1", "2", "3"):
            g = [r for r in sel(kind="PC", hand=h) if r["slots"] == [s]]
            ctl["pc_hand"][f"{h}_{s}"] = {"n": len(g), "hits_lag1": sum(r["res"]["verdict"]["lag1"] == EXPECT[s] for r in g),
                                          "tally_lag1": tally(g)}
        g = [r for r in sel(kind="PC", splitter="edge1") if r["slots"] == [s]]
        ctl["pc_edge1"][s] = {"n": len(g), "hits_lag1": sum(r["res"]["verdict"]["lag1"] == EXPECT[s] for r in g),
                              "tally_lag1": tally(g), "recovery_mean": float(np.mean([r["recovery"] for r in g]))}
    ctl["hand_powered"] = {h: all(ctl["pc_hand"][f"{h}_{s}"]["hits_lag1"] >= 8 for s in SLOTS) for h in ("1", "2", "3")}
    g = sel(kind="PC", level="all")
    ctl["pc_all"] = {"tally_lag1": tally(g), "tally_lag2": tally(g, "lag2"),
                     "A_mean_lag1": np.mean([[a[0] for a in r["res"]["A"]] for r in g], axis=0).tolist()}
    for w in (False, True):
        g = sel(kind="FACET", weak=w)
        ctl["PC_FACET_TAG" if not w else "PC_WEAK"] = {"tally_lag1": tally(g), "tally_lag2": tally(g, "lag2"),
                                                       "A_mean_lag1": np.mean([[a[0] for a in r["res"]["A"]] for r in g], axis=0).tolist()}
    gate_nc = True
    for n in ("nc_line", "nc_page"):
        g = sel(kind="CTL", name=n)
        ok = sum(r["res"]["verdict"]["lag1"] in ("NO_ORDER", "BALANCED") for r in g)
        ok2 = sum(r["res"]["verdict"]["lag2"] in ("NO_ORDER", "BALANCED") for r in g)
        ctl[n] = {"n": len(g), "ok_lag1": ok, "ok_lag2": ok2, "tally_lag1": tally(g), "tally_lag2": tally(g, "lag2"),
                  "T_z_mean_lag1": float(np.mean([r["res"]["T_z"][0] for r in g])),
                  "T_z_sd_lag1": float(np.std([r["res"]["T_z"][0] for r in g], ddof=1))}
        gate_nc &= ok >= 28
    ctl["standard"] = {}
    for r in sel(kind="CTL"):
        if r["name"] in ("nc_line", "nc_page"):
            continue
        ctl["standard"][r["name"]] = r["res"]
    ctl["gates"] = {"PC_strong_all_slots": gate_pc, "NC_line_page": gate_nc}
    ctl["weak_not_powered_slots"] = weak_notes
    ctl["evaluate_voynich"] = bool(gate_pc and gate_nc)
    ctl["runtime_s"] = round(time.time() - t0)
    ctl["per_job"] = [{k: v for k, v in r.items() if k != "res"} | {"verdict": r["res"]["verdict"], "T_z": r["res"]["T_z"],
                                                                     "A": r["res"]["A"], "D": r["res"]["D"],
                                                                     "D_lo": r["res"]["D_lo"], "D_hi": r["res"]["D_hi"],
                                                                     "pair_lo": r["res"].get("pair_lo"), "pair_hi": r["res"].get("pair_hi"),
                                                                     "verdict_prereg": r["res"].get("verdict_prereg"),
                                                                     "verdict_addA": r["res"].get("verdict_addA")}
                      for r in rs]
    (OUT / f"controls_172{SUFFIX}.json").write_text(json.dumps(ctl, indent=1, default=str))
    print("GATES", ctl["gates"], "weak-not-powered", weak_notes, f"{ctl['runtime_s']}s")
    for k, v in ctl["pc"].items():
        print("  PC", k, v["hits_lag1"], v["tally_lag1"], "rec", round(v["recovery_mean"], 3))
    for k in ("nc_line", "nc_page"):
        print("  ", k, ctl[k]["tally_lag1"], ctl[k]["tally_lag2"])
    for k, v in ctl["standard"].items():
        print("  STD", k, v["verdict"], "A", [round(a[0], 4) for a in v["A"]], "Tz", [round(z, 1) for z in v["T_z"]],
              "diag_z", {s: round(z[0], 1) for s, z in v["diag_z"].items()})
    print("  hand powered", ctl["hand_powered"], "edge1", {s: v["tally_lag1"] for s, v in ctl["pc_edge1"].items()})
    print("  PC_ALL", ctl["pc_all"]["tally_lag1"], "FACET", ctl["PC_FACET_TAG"]["tally_lag1"], "WEAK", ctl["PC_WEAK"]["tally_lag1"])


def vjob(args):
    rng = np.random.default_rng(args["seed"])
    t = vtoks()
    if args.get("hand") or args.get("cu"):
        t = subset_tokens(t, hand=args.get("hand"), cu=args.get("cu"))
    c = arr_from_tokens(t, args.get("splitter", "natural"), K=args.get("K", 11))
    r = analyse(c, rng, n_null=args["n_null"], keep_cells=True)
    r["classes"] = {SLOTS[i]: ["".join(v) or "(empty)" for v in c.classes[i]] for i in range(3)}
    r["n_tokens"] = len(t)
    if args.get("literal"):
        masks = _pair_masks(c.line, c.brk)
        base_cells = cells(c.cls, masks, c.K)
        nl = np.array([cells(c.cls[:, _line_perm(c.line, rng)], masks, c.K) for _ in range(args["n_null"])])
        mu = nl.mean(0)
        nrm = norm_of(c.H)
        Tfull = ((base_cells - mu) / nrm).sum((0, 1))
        lit = {}
        for s in range(3):
            drops = []
            for _ in range(30):
                cl = c.cls.copy()
                cl[s] = cl[s][_line_perm(c.line, rng)]
                drops.append((Tfull - ((cells(cl, masks, c.K) - mu) / nrm).sum((0, 1))).tolist())
            lit[SLOTS[s]] = {"drop_mean": np.mean(drops, 0).tolist(), "drop_sd": np.std(drops, 0, ddof=1).tolist(),
                             "A_expected": r["A"][s]}
        r["literal_ablation"] = lit
    return {"args": args, "res": r}


def run_eval(procs):
    ctl = json.loads((OUT / f"controls_172{SUFFIX}.json").read_text())
    if not ctl.get("evaluate_voynich"):
        (OUT / f"eval_172{SUFFIX}.json").write_text(json.dumps({"verdict": "INSTRUMENT_FAIL", "gates": ctl["gates"]}, indent=1))
        print("INSTRUMENT_FAIL: Voynich not evaluated")
        return
    jobs = [dict(name="pooled", seed=172000, n_null=200, literal=True)]
    jobs += [dict(name=f"hand{h}", hand=h, seed=172010 + int(h), n_null=200) for h in ("1", "2", "3", "4", "5")]
    jobs += [dict(name=f"currier{c}", cu=c, seed=172020 + i, n_null=200) for i, c in enumerate("AB")]
    jobs += [dict(name="edge1", splitter="edge1", seed=172030, n_null=200), dict(name="K21", K=21, seed=172031, n_null=200)]
    with mp.Pool(min(procs, len(jobs))) as pool:
        rs = pool.map(vjob, jobs)
    ev = {"gates": ctl["gates"], "weak_not_powered_slots": ctl["weak_not_powered_slots"],
          "hand_powered": ctl["hand_powered"], "runs": {r["args"]["name"]: r["res"] for r in rs}}
    pv = ev["runs"]["pooled"]["verdict"]
    ev["primary_verdict"] = pv["lag1"]
    ev["verdict_prereg_rule"] = {nm: r["res"]["verdict_prereg"] for nm, r in zip([j["name"] for j in jobs], rs)}
    ev["secondary_verdict_lag2"] = pv["lag2"]
    (OUT / f"eval_172{SUFFIX}.json").write_text(json.dumps(ev, indent=1, default=str))
    for nm, r in ev["runs"].items():
        print(nm, r["verdict"], "A1", [round(a[0], 4) for a in r["A"]], "D1", [round(d[0], 4) for d in r["D"]],
              "lo", [round(x[0], 4) for x in r["D_lo"]], "hi", [round(x[0], 4) for x in r["D_hi"]],
              "Tz", [round(z, 1) for z in r["T_z"]], "diag_z1", {s: round(z[0], 1) for s, z in r["diag_z"].items()})
    print("PRIMARY", ev["primary_verdict"], "lag2", ev["secondary_verdict_lag2"])


if __name__ == "__main__":
    procs = min(14, os.cpu_count() or 4)
    stage = sys.argv[1]
    if stage == "controls":
        run_controls(procs)
    elif stage == "eval":
        run_eval(procs)
    elif stage == "smoke":
        for a in (dict(kind="PC", slots=["pre"], p=0.10, seed=1), dict(kind="PC", slots=["core"], p=0.10, seed=2),
                  dict(kind="CTL", name="nc_line", seed=3), dict(kind="CTL", name="latin_bede", seed=4)):
            r = job(a)
            print(a, r["res"]["verdict"], [round(x[0], 4) for x in r["res"]["A"]], [round(z, 1) for z in r["res"]["T_z"]],
                  r.get("recovery"), r["secs"])
