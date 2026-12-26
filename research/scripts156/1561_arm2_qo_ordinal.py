#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 156 Arm 2: qo- ('4o') ordinal / enumeration signature and interaction battery.
Prereg: scripts156/PREREG156_PROPOSAL_O_Q4_LINEAGES_QO_ORDINAL.md + PREREG156_ADDENDUM_A.md (both locked before any Voynich number).

Controls run first and are written to results156/controls_156.json; Voynich only after that
-> results156/eval_156.json.  Arm 1 (ductus) is DEFERRED_NO_REFERENCE_SET (data gate, see prereg).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections
import json
import math
import pathlib
import re
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN_REPO = main_root()
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

if not (BASE / "data10" / "corpora10b.json").exists():  # git-ignored corpora live in the main checkout
    L.CORPORA_FILES["10b"] = MAIN_REPO / "data10" / "corpora10b.json"
    L.CORPORA_FILE = MAIN_REPO / "data10" / "corpora10.json"
    L.CORPORA_FILES[None] = L.CORPORA_FILES["10"] = L.CORPORA_FILE
U63 = next(p for p in (BASE / "data63/units63.json", MAIN_REPO / "data63/units63.json") if p.exists())
OUT = BASE / "results156"
OUT.mkdir(exist_ok=True)

N = 1000          # shuffles per test (prereg)
SEED = 156000
N_NC = 30
ALPHA = 0.05
CLASSES = ["qo", "ol", "ot", "ok", "o", "y", "d", "s", "ch", "sh", "other"]


# ------------------------------------------------------------------ corpus structure
class C:
    """Array view of a corpus: line/page ids, line-initial, brk, per-token class, marker."""

    def __init__(self, line, page, brk, cls, mark, stem=None, pre=None, cu=None):
        self.line = np.asarray(line)
        self.page = np.asarray(page)
        self.brk = np.asarray(brk, bool)
        self.cls = np.asarray(cls)
        self.m = np.asarray(mark, bool)
        self.stem = None if stem is None else np.asarray(stem)
        self.pre = None if pre is None else np.asarray(pre)
        self.cu = cu
        n = len(self.line)
        self.li = np.ones(n, bool)
        self.li[1:] = self.line[1:] != self.line[:-1]
        same_line = np.zeros(n - 1, bool) if n < 2 else (self.line[1:] == self.line[:-1]) & ~self.brk[1:]
        self.pairs = same_line                      # (i, i+1) usable within-line pair
        # within-page stream position (for S3/S4)
        self.pstart = np.ones(n, bool)
        self.pstart[1:] = self.page[1:] != self.page[:-1]
        self.pid = np.cumsum(self.pstart) - 1
        starts = np.flatnonzero(self.pstart)
        self.pos = np.arange(n) - starts[self.pid]

    def subset(self, mask):
        g = lambda a: None if a is None else a[mask]
        return C(self.line[mask], self.page[mask], self.brk[mask], self.cls[mask], self.m[mask],
                 g(self.stem), g(self.pre))


def block_perm(block_ids, rng):
    """Permutation index that shuffles tokens within contiguous blocks."""
    key = rng.random(len(block_ids))
    return np.lexsort((key, block_ids))


# ------------------------------------------------------------------ statistics
def s1_anchor(m, li):
    """Addendum A: Haldane-corrected ratio (defined when the marker never occurs off line-start)."""
    a = (np.sum(m[li]) + 0.5) / (np.sum(li) + 1)
    b = (np.sum(m[~li]) + 0.5) / (np.sum(~li) + 1)
    return a / b


def s2_adj(m, pairs):
    return float(np.sum(m[:-1] & m[1:] & pairs))


def s3_cv(m, pid, pos):
    idx = np.flatnonzero(m)
    if len(idx) < 3:
        return np.nan
    same = pid[idx[1:]] == pid[idx[:-1]]
    gaps = (pos[idx[1:]] - pos[idx[:-1]])[same]
    return gaps.std() / gaps.mean() if len(gaps) > 1 and gaps.mean() > 0 else np.nan


def s4_counts(m, pid, ks=range(2, 13)):
    out = []
    for k in ks:
        ok = pid[k:] == pid[:-k]
        out.append(float(np.sum(m[k:] & m[:-k] & ok)))
    return np.array(out)


def emp_p(real, null, direction):
    null = np.asarray(null, float)
    null = null[~np.isnan(null)]
    if direction == "greater":
        k = np.sum(null >= real)
    else:
        k = np.sum(null <= real)
    return float((1 + k) / (1 + len(null)))


def summ(real, null, direction):
    null = np.asarray(null, float)
    null = null[~np.isnan(null)]
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return {"real": float(real), "null_mean": mu, "null_sd": sd,
            "z": (float(real) - mu) / sd if sd > 1e-12 else None,
            "ratio": float(real) / mu if abs(mu) > 1e-12 else None,
            "p": emp_p(real, null, direction), "direction": direction, "n_null": int(len(null))}


def holm(ps):
    ps = list(ps)
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [None] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        out[i] = run
    return out


def ordinal_battery(c, rng, n=N, with_s4=True):
    """S1 (within-page null), S2 (within-line null), S3 & S4 (within-page null) on indicator c.m."""
    m = c.m
    r1, r2, r3 = s1_anchor(m, c.li), s2_adj(m, c.pairs), s3_cv(m, c.pid, c.pos)
    r4 = s4_counts(m, c.pid) if with_s4 else None
    n1, n2, n3, n4 = [], [], [], []
    lineblk = np.cumsum(c.li) - 1
    for _ in range(n):
        mp = m[block_perm(c.pid, rng)]
        n1.append(s1_anchor(mp, c.li))
        n3.append(s3_cv(mp, c.pid, c.pos))
        if with_s4:
            n4.append(s4_counts(mp, c.pid))
        n2.append(s2_adj(m[block_perm(lineblk, rng)], c.pairs))
    res = {"S1_anchor": summ(r1, n1, "greater"),
           "S3_gap_cv": summ(r3, n3, "less")}
    s2 = summ(r2, n2, "less")
    s2["R"] = s2["ratio"]
    res["S2_adjacent_pairs"] = s2
    ph = holm([res["S1_anchor"]["p"], res["S2_adjacent_pairs"]["p"], res["S3_gap_cv"]["p"]])
    for k, p in zip(["S1_anchor", "S2_adjacent_pairs", "S3_gap_cv"], ph):
        res[k]["p_holm"] = p
    # opposite-direction p (descriptive)
    res["S1_anchor"]["p_opposite"] = emp_p(r1, n1, "less")
    res["S2_adjacent_pairs"]["p_opposite"] = emp_p(r2, n2, "greater")
    res["S3_gap_cv"]["p_opposite"] = emp_p(r3, n3, "greater")
    nsig = sum(res[k]["p_holm"] < ALPHA for k in ("S1_anchor", "S2_adjacent_pairs", "S3_gap_cv"))
    res["n_ordinal_sig"] = int(nsig)
    res["ordinal_gate"] = bool(nsig == 3)
    if with_s4:
        n4 = np.array(n4)
        mu, sd = n4.mean(0), n4.std(0, ddof=1)
        sd[sd < 1e-12] = np.nan
        zr = (r4 - mu) / sd
        zn = (n4 - mu) / sd
        mx_r, mx_n = np.nanmax(zr), np.nanmax(zn, axis=1)
        res["S4_periodicity"] = {"lags": list(range(2, 13)), "z_by_lag": [None if np.isnan(z) else float(z) for z in zr],
                                 "z_lag4": None if np.isnan(zr[2]) else float(zr[2]),
                                 "max_z": float(mx_r), "p": emp_p(mx_r, mx_n, "greater"),
                                 "null_max_mean": float(np.mean(mx_n)), "null_max_sd": float(np.std(mx_n, ddof=1))}
        res["S4_periodicity"]["periodic"] = bool(res["S4_periodicity"]["p"] < ALPHA)
    return res


def gstat(table):
    t = np.asarray(table, float)
    tot = t.sum()
    if tot == 0:
        return 0.0
    e = np.outer(t.sum(1), t.sum(0)) / tot
    nz = t > 0
    return float(2 * np.sum(t[nz] * np.log(t[nz] / e[nz])))


def g_pair(cls, pairs, target, k):
    a, b = cls[:-1][pairs], cls[1:][pairs]
    tn = np.zeros((2, k)); tp = np.zeros((2, k))
    np.add.at(tn, ((a == target).astype(int), b), 1)
    np.add.at(tp, ((b == target).astype(int), a), 1)
    return gstat(tn), gstat(tp)


def mi_bits(x, y):
    n = len(x)
    if n == 0:
        return 0.0
    cxy = collections.Counter(zip(x.tolist(), y.tolist()))
    cx, cy = collections.Counter(x.tolist()), collections.Counter(y.tolist())
    return float(sum(v / n * math.log2(v * n / (cx[a] * cy[b])) for (a, b), v in cxy.items()))


def i2_eligible(c):
    by = collections.defaultdict(set)
    for s, p in zip(c.stem, c.pre):
        by[s].add(p)
    return np.array([len(by[s]) >= 2 for s in c.stem])


def interaction_battery(c, rng, target, k, n=N, all_classes=False):
    lineblk = np.cumsum(c.li) - 1
    gn, gp = g_pair(c.cls, c.pairs, target, k)
    nn, npv = [], []
    perms = [block_perm(lineblk, rng) for _ in range(n)]
    for pm in perms:
        a, b = g_pair(c.cls[pm], c.pairs, target, k)
        nn.append(a); npv.append(b)
    res = {"G_next": summ(gn, nn, "greater"), "G_prev": summ(gp, npv, "greater")}
    if all_classes:
        per = {}
        for t in range(k):
            gn_t, gp_t = g_pair(c.cls, c.pairs, t, k)
            nn_t = [g_pair(c.cls[pm], c.pairs, t, k) for pm in perms[:200]]
            per[CLASSES[t]] = {"G_next_z": summ(gn_t, [x[0] for x in nn_t], "greater")["z"],
                               "G_prev_z": summ(gp_t, [x[1] for x in nn_t], "greater")["z"]}
        res["all_classes_z_200"] = per
    if c.stem is not None:
        el = i2_eligible(c)
        st, pr, pg = c.stem[el], c.pre[el], c.pid[el]
        real = mi_bits(pr, st)
        nl = [mi_bits(pr[block_perm(pg, rng)], st) for _ in range(n)]
        res["I2_prefix_stem_MI"] = summ(real, nl, "greater")
        res["I2_prefix_stem_MI"]["n_tokens"] = int(el.sum())
        res["I2_prefix_stem_MI"]["n_stems"] = int(len(set(st.tolist())))
    keys = ["G_next", "G_prev"]  # Addendum A: I2 is descriptive only (saturated)
    for kk, p in zip(keys, holm([res[x]["p"] for x in keys])):
        res[kk]["p_holm"] = p
    res["any_sig_holm"] = bool(any(res[x]["p_holm"] < ALPHA for x in keys))
    return res


# ------------------------------------------------------------------ corpora
def prefix_of(u):
    if u[0] == "qo":
        return "qo"
    if u[0] == "o" and len(u) > 1 and u[1] in ("l", "t", "k"):
        return "o" + u[1]
    if u[0] in ("o", "y", "d", "s", "ch", "sh"):
        return u[0]
    return "other"


def voynich_corpus():
    t = L.load_corpus("voynich_running", version="10b")
    cid = {c: i for i, c in enumerate(CLASSES)}
    cls = [cid[prefix_of(x["u"])] for x in t]
    pre, stem = [], []
    for x in t:
        u = x["u"]
        if u[0] in ("qo", "o") and len(u) > 1:
            pre.append(u[0]); stem.append("".join(u[1:]))
        else:
            pre.append(""); stem.append("".join(u))
    lines = {v: i for i, v in enumerate(dict.fromkeys(x["ln"] for x in t))}
    pages = {v: i for i, v in enumerate(dict.fromkeys(x["pg"] for x in t))}
    c = C([lines[x["ln"]] for x in t], [pages[x["pg"]] for x in t], [x["brk"] for x in t],
          cls, [k == 0 for k in cls], stem, pre)
    c.cu = np.array([x["cu"] or "" for x in t])
    c.se = np.array([x["se"] or "" for x in t])
    c.tok = t
    return c


def ledger_corpus(doc_id, marker):
    d = {x["id"]: x for x in json.loads(U63.read_text())["docs"]}[doc_id]
    ents = [u["t"] for u in d["units"] if u["k"] in ("entry", "item", "row") and u.get("t") and len(u["t"]) >= 2]
    line, page, words = [], [], []
    for i, e in enumerate(ents):
        for w in e:
            line.append(i); page.append(i // 20); words.append(w)
    words = np.array(words)
    m = np.array([marker(w) for w in words])
    c = C(line, page, np.zeros(len(words), bool), np.zeros(len(words), int), m)
    c.words = words
    c.n_entries = len(ents)
    return c


def bede_corpus():
    t = L.load_corpus("latin_bede", seg="natural")
    first2 = [x["w"][:2] for x in t]
    top = [p for p, _ in collections.Counter(f for f in first2 if f != "qu").most_common(10)]
    cid = {"qu": 0, **{p: i + 1 for i, p in enumerate(top)}}
    cls = [cid.get(f, 11) for f in first2]
    lines = {v: i for i, v in enumerate(dict.fromkeys(x["ln"] for x in t))}
    pages = {v: i for i, v in enumerate(dict.fromkeys(x["pg"] for x in t))}
    return C([lines[x["ln"]] for x in t], [pages[x["pg"]] for x in t], [False] * len(t), cls, [k == 0 for k in cls]), top


def with_mark(c, m):
    d = C(c.line, c.page, c.brk, c.cls, m, c.stem, c.pre)
    return d


def shuffled_voynich(v, rng, kind):
    """Word-level shuffle (all per-token word attributes move together)."""
    blk = v.pid if kind == "page" else np.cumsum(v.li) - 1
    pm = block_perm(blk, rng)
    return C(v.line, v.page, v.brk, v.cls[pm], v.m[pm], v.stem[pm], v.pre[pm])


def stratum(v, cu):
    return v.subset(v.cu == cu)


# ------------------------------------------------------------------ run
def controls(v, rng):
    out = {"PC_ORDINAL_LEDGER": {}, "NC_RANDOM_CLASS": {}}
    specs = {"richmond_inventories": ("item", lambda w: w == "item"),
             "durham_accounts": ("et", lambda w: w == "et"),
             "music_catalogue_1691": ("digits", lambda w: w.isdigit())}
    fired, nc_fired, nc_total = 0, 0, 0
    for doc, (label, fn) in specs.items():
        c = ledger_corpus(doc, fn)
        r = ordinal_battery(c, rng, with_s4=False)
        r.update({"marker": label, "n_tokens": int(len(c.m)), "n_marker": int(c.m.sum()), "n_entries": c.n_entries})
        out["PC_ORDINAL_LEDGER"][doc] = r
        fired += r["ordinal_gate"]
        # NC-RANDOM-CLASS
        types = collections.Counter(c.words.tolist())
        target = int(c.m.sum())
        pool = [w for w in types if not fn(w)]
        runs = []
        for _ in range(N_NC):
            order = rng.permutation(len(pool))
            chosen, tot = set(), 0
            for j in order:
                if tot >= target:
                    break
                chosen.add(pool[j]); tot += types[pool[j]]
            m = np.isin(c.words, list(chosen))
            rr = ordinal_battery(with_mark(c, m), rng, n=200, with_s4=False)
            runs.append({"n_types": len(chosen), "n_tokens": int(m.sum()), "gate": rr["ordinal_gate"],
                         "n_sig": rr["n_ordinal_sig"]})
            nc_fired += rr["ordinal_gate"]; nc_total += 1
        out["NC_RANDOM_CLASS"][doc] = {"fired": sum(r_["gate"] for r_ in runs), "runs": runs}
    out["PC_ORDINAL_LEDGER"]["pass"] = bool(fired >= 2)
    out["PC_ORDINAL_LEDGER"]["fired"] = int(fired)
    out["NC_RANDOM_CLASS"]["fpr"] = nc_fired / nc_total
    out["NC_RANDOM_CLASS"]["pass"] = bool(nc_fired / nc_total <= 0.10)

    # PC-PERIODIC (planted on within-page-shuffled Voynich backgrounds)
    q = v.m.mean()
    hits = []
    for _ in range(N_NC):
        b = shuffled_voynich(v, rng, "page")
        m = (b.pos % 4 == 0) & (rng.random(len(b.m)) < min(1.0, 4 * q))
        hits.append(ordinal_battery(with_mark(b, m), rng, n=200)["S4_periodicity"]["p"] < ALPHA)
    out["PC_PERIODIC"] = {"power": float(np.mean(hits)), "pass": bool(np.mean(hits) >= 0.80), "n": N_NC}

    # PC-INTERACTION real (Bede qu-) + planted I2
    b, top = bede_corpus()
    rb = interaction_battery(b, rng, 0, 12, n=N)
    out["PC_INTERACTION_BEDE_qu"] = {"G_next": rb["G_next"], "G_prev": rb["G_prev"], "classes": ["qu"] + top + ["other"],
                                     "pass": bool(min(rb["G_next"]["p"], rb["G_prev"]["p"]) < ALPHA)}
    hits = []
    for _ in range(N_NC):
        s = shuffled_voynich(v, rng, "page")
        el = i2_eligible(s)
        stems = sorted(set(s.stem[el].tolist()))
        tied = set(np.array(stems)[rng.random(len(stems)) < 0.20].tolist())
        pre = s.pre.copy()
        pre[np.isin(s.stem, list(tied)) & el] = "qo"
        s2 = C(s.line, s.page, s.brk, s.cls, s.m, s.stem, pre)
        st, pr, pg = s2.stem[el], s2.pre[el], s2.pid[el]
        real = mi_bits(pr, st)
        nl = [mi_bits(pr[block_perm(pg, rng)], st) for _ in range(200)]
        hits.append(emp_p(real, nl, "greater") < ALPHA)
    out["PC_INTERACTION_I2_PLANT"] = {"power": float(np.mean(hits)), "pass": bool(np.mean(hits) >= 0.80), "n": N_NC}

    # NC-PERM on Voynich (whole decision on shuffled corpora)
    ord_f, per_f, int_f = 0, 0, 0
    for _ in range(N_NC):
        sp = shuffled_voynich(v, rng, "page")
        r = ordinal_battery(sp, rng, n=200)
        ord_f += r["ordinal_gate"]; per_f += r["S4_periodicity"]["periodic"]
        sl = shuffled_voynich(v, rng, "line")
        sl.cu = v.cu
        sig = [interaction_battery(sl.subset(v.cu == cu), rng, 0, len(CLASSES), n=200)["any_sig_holm"] for cu in ("A", "B")]
        int_f += all(sig)
    out["NC_PERM_VOYNICH"] = {"ordinal_fired": ord_f, "periodic_fired": per_f, "interaction_fired": int_f, "n": N_NC,
                              "pass_ordinal": ord_f <= 3, "pass_periodic": per_f <= 3, "pass_interaction": int_f <= 3}
    return out


def descriptives(v):
    t = v.tok
    q = v.m
    n = len(t)
    out = {"n_tokens": n, "n_qo": int(q.sum()), "share_qo": float(q.mean())}
    out["share_by_section"] = {s: float(q[v.se == s].mean()) for s in sorted(set(v.se.tolist())) if s}
    out["share_by_currier"] = {c: float(q[v.cu == c].mean()) for c in ("A", "B")}
    out["share_line_initial"] = float(q[v.li].mean())
    out["share_not_line_initial"] = float(q[~v.li].mean())
    lf = np.array([x["lf"] for x in t])
    out["share_line_final"] = float(q[lf].mean())
    out["share_mid_line"] = float(q[~v.li & ~lf].mean())
    out["n_unique_stems_after_qo"] = len({v.stem[i] for i in np.flatnonzero(q) if v.pre[i] == "qo"})
    runs = collections.Counter()
    i = 0
    while i < n:
        if q[i]:
            j = i
            while j + 1 < n and q[j + 1] and v.pairs[j]:
                j += 1
            runs[j - i + 1] += 1
            i = j + 1
        else:
            i += 1
    out["runs_within_line"] = {str(k): v_ for k, v_ in sorted(runs.items())}
    out["gemini_claims"] = {"n_qo": 5067, "share": 0.1491, "biological": 0.2446, "stems": 718,
                            "runs_2_3_4_5_6": [548, 131, 26, 6, 1], "line_start": 0.1286, "mid_line": 0.1619}
    return out


def main():
    rng = np.random.default_rng(SEED)
    v = voynich_corpus()
    ctrl = controls(v, rng)
    ctrl["arm1"] = "DEFERRED_NO_REFERENCE_SET"
    (OUT / "controls_156.json").write_text(json.dumps(ctrl, indent=1))
    print("controls:", {k: ctrl[k].get("pass", ctrl[k]) if isinstance(ctrl[k], dict) else ctrl[k] for k in ctrl}, flush=True)
    print("NC_PERM:", ctrl["NC_PERM_VOYNICH"], flush=True)

    # ---- Voynich (only after controls are written)
    ev = {"descriptives": descriptives(v)}
    ok_ord = ctrl["PC_ORDINAL_LEDGER"]["pass"] and ctrl["NC_RANDOM_CLASS"]["pass"] and ctrl["NC_PERM_VOYNICH"]["pass_ordinal"]
    ok_per = ctrl["PC_PERIODIC"]["pass"] and ctrl["NC_PERM_VOYNICH"]["pass_periodic"]
    ok_int = ctrl["PC_INTERACTION_BEDE_qu"]["pass"] and ctrl["NC_PERM_VOYNICH"]["pass_interaction"]  # Addendum A
    ev["ordinal"] = {"all": ordinal_battery(v, rng)}
    for cu in ("A", "B"):
        ev["ordinal"][cu] = ordinal_battery(stratum(v, cu), rng)
    ev["interaction"] = {cu: interaction_battery(stratum(v, cu), rng, 0, len(CLASSES), all_classes=True) for cu in ("A", "B")}
    ev["interaction"]["all"] = interaction_battery(v, rng, 0, len(CLASSES), all_classes=True)
    # other prefixes through the ordinal gate (descriptive)
    ev["ordinal_other_prefixes"] = {}
    for k, name in enumerate(CLASSES[1:10], start=1):
        r = ordinal_battery(with_mark(v, v.cls == k), rng, n=200, with_s4=False)
        ev["ordinal_other_prefixes"][name] = {x: {"ratio": r[x]["ratio"], "z": r[x]["z"], "p_holm": r[x]["p_holm"]}
                                               for x in ("S1_anchor", "S2_adjacent_pairs", "S3_gap_cv")}
    a = ev["ordinal"]
    if not ok_ord:
        vo = "INSTRUMENT_BLIND"
    elif a["all"]["ordinal_gate"] and a["A"]["ordinal_gate"] and a["B"]["ordinal_gate"]:
        vo = "ORDINAL_SIGNATURE"
    elif a["all"]["n_ordinal_sig"] == 0:
        vo = "ORDINAL_FALSIFIED"
    else:
        vo = "ORDINAL_PARTIAL"
    vp = "INSTRUMENT_BLIND" if not ok_per else ("PERIODIC" if a["all"]["S4_periodicity"]["periodic"] else "NOT_PERIODIC")
    vi = "INSTRUMENT_BLIND" if not ok_int else (
        "INTERACTION_SIGNAL" if ev["interaction"]["A"]["any_sig_holm"] and ev["interaction"]["B"]["any_sig_holm"]
        else "NO_INTERACTION_SIGNAL")
    ev["verdict"] = {"arm1": "DEFERRED_NO_REFERENCE_SET", "ordinal": vo, "periodicity": vp, "interaction": vi}
    (OUT / "eval_156.json").write_text(json.dumps(ev, indent=1))
    print("VERDICT:", ev["verdict"])


if __name__ == "__main__":
    main()
