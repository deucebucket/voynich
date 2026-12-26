#!/usr/bin/env python3
"""Rerun AAr runner (prereg rounds_rerun/RAAr/PREREG_AAR_C10_PER_HAND.md).

Stages (each a list of independent jobs, 4 worker processes, results appended to results_aar/work/*.jsonl and
skipped on a restart):
  plan      deterministic split / yardstick / permutation plans -> results_aar/work/plan_<tid>.json
  main      arms 1-5 on zl, it, rf (splits, global yardsticks, full texts, presence draws, interaction
            permutations, R121 per hand)
  controls  the seven controls for PRESENT / HAND / INT / R121 (zl)
  power     planted C10 and R121 curves (zl)
`python3 aar_run.py all` runs plan, main, controls, power in that order; `assemble.py` builds the results file.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import json
import multiprocessing as mp
import pathlib
import re
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BASE))
import c10stat as S  # noqa: E402
import r121draws as R  # noqa: E402
from lib_r10 import controls as K, transcriptions as T, paths, fixhash  # noqa: E402

L = paths.ensure_lib10()
WORK = BASE / "results_aar" / "work"
TIDS = ("zl", "it", "rf")
HANDS = ("1", "2", "3")
N_SPLITS = 200
N_GLOBAL = 200
N_PRESENT = {"zl": 1000, "it": 200, "rf": 200}
N_PERM = 1000
N_PERM_TID = {"zl": 1000, "it": 200, "rf": 200}   # prereg: 1,000 on ZL, 200 on IT / RF
N_CTRL = 30
N_CTRL_NULL = 200
CONTROLS = ("latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted",
            "timm_generated", "voynich_shuffled")
PLANT_F = (0.02, 0.05, 0.10, 0.20, 0.40, 1.0)
PLANT_Q = (0.0, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16)
METRICS = S.NAMES
_C = {}


# ------------------------------------------------------------------ texts
def meta(t, key):
    v = t.get(key)
    return v if v is not None else t.get("sk_" + key)


class Text:
    """A token list with its pages in order, page token lists and page metadata (field or sk_ field)."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.pages = []
        self.ptok = collections.defaultdict(list)
        for t in tokens:
            if t["pg"] not in self.ptok:
                self.pages.append(t["pg"])
            self.ptok[t["pg"]].append(t)
        self.pmeta = {p: (meta(v[0], "hd"), meta(v[0], "cu"), meta(v[0], "se")) for p, v in self.ptok.items()}
        self.ntok = {p: len(v) for p, v in self.ptok.items()}

    def subset(self, pages):
        ps = set(pages)
        return [t for p in self.pages if p in ps for t in self.ptok[p]]

    def hand_pages(self, h, currier=None):
        return [p for p in self.pages if self.pmeta[p][0] == h and (currier is None or self.pmeta[p][1] == currier)]


def voynich(tid):
    k = ("voy", tid)
    if k not in _C:
        _C[k] = Text([t for t in T.load(tid, "running", "glyph", "split") if t.get("u")])
    return _C[k]


def off(s):
    return 7919 * s + 1


def lay_rot(name, skeleton_tokens, offset):
    """lib_r10.controls.lay_on_skeleton with the control text rotated by `offset` words first."""
    skel = L.skeleton_of(skeleton_tokens)
    n = sum(nw for p in skel for nw, _ in p["lines"])
    recs = list(K._full_records(name))
    o = offset % len(recs)
    recs = recs[o:] + recs[:o]
    order = L.shuffled_skeleton(skel, K.SKELETON_SEEDS[name])
    toks = L.apply_skeleton([dict(r) for r in recs[:n]], order)
    toks[-1]["nlf"] = True
    mt = {}
    for t in skeleton_tokens:
        mt.setdefault(t["pg"], (t.get("cu"), t.get("hd"), t.get("se")))
    k = 0
    for page in order:
        cnt = sum(nw for nw, _ in page["lines"])
        cu, hd, se = mt.get(page["pg"], (None, None, None))
        for t in toks[k:k + cnt]:
            t["sk_pg"], t["sk_cu"], t["sk_hd"], t["sk_se"] = page["pg"], cu, hd, se
        k += cnt
    return [K._finalize(t, name) for t in toks]


def control_tokens(name, skeleton_tokens, s):
    if name in K.LANGUAGE:
        return lay_rot(name, skeleton_tokens, off(s))
    if name == "latin_encrypted":
        return [K._finalize(t, name) for t in K.encrypt(lay_rot("latin_bede", skeleton_tokens, off(s)))[0]]
    if name == "timm_generated":
        return [K._finalize(t, name) for t in K.timm(skeleton_tokens, K.TIMM_SEED + s)]
    if name == "voynich_shuffled":
        return [K._finalize(t, name) for t in K.shuffled(skeleton_tokens, K.SHUFFLE_SEED + s)]
    raise KeyError(name)


# ------------------------------------------------------------------ c10 pieces
def c10_pages(text, pages):
    return S.C10Fast(text.subset(pages)).stats()


def wo_only(F, g):
    sh = [g[F._perm(F.groups_wo, S.SEED_WO + s)] for s in range(S.N_INNER)]
    return {f"wo_res{d}": float(F._mi(g, d) - np.mean([F._mi(x, d) for x in sh])) for d in (1, 2)}


def nwce_only(F, g):
    real = F._nwce(g)
    return float(real / np.mean([F._nwce(g[F._perm(F.groups_nw, S.SEED_NWCE + s)]) for s in range(S.N_INNER)]))


def present_draw(F, k):
    """One null draw of each metric: wo_res on a (page, class, first, last) shuffle (seed 50000+k), nwce_pp on
    a (page, class) shuffle (seed 60000+k).  Both shuffles leave their own group structure unchanged, so
    the statistic of the shuffled text is computed with the same groups (exact)."""
    out = wo_only(F, F.g[F._perm(F.groups_wo, 50000 + k)])
    out["nwce_pp"] = nwce_only(F, F.g[F._perm(F.groups_nw, 60000 + k)])
    return out


# ------------------------------------------------------------------ plans
def deal_split(text, pages, rng, tol):
    strata = collections.defaultdict(list)
    for p in pages:
        strata[(text.pmeta[p][2], text.pmeta[p][1])].append(p)
    a, b = [], []
    for k in sorted(strata, key=str):
        ps = strata[k][:]
        rng.shuffle(ps)
        side = rng.random() < 0.5
        for p in ps:
            (a if side else b).append(p)
            side = not side
    na, nb = sum(text.ntok[p] for p in a), sum(text.ntok[p] for p in b)
    return (a, b) if abs(na - nb) <= tol else None


def make_splits(text, pages, seed_parts, n=N_SPLITS, max_draws=200000):
    total = sum(text.ntok[p] for p in pages)
    tol = max(60, round(0.01 * total))
    rng = fixhash.stable_rng(*seed_parts)
    first_page = pages[0]
    seen, out, draws, doublings = set(), [], 0, 0
    while len(out) < n:
        draws += 1
        r = deal_split(text, pages, rng, tol)
        if r is not None:
            a, b = r
            canon = frozenset(a) if first_page in a else frozenset(b)
            if canon not in seen:
                seen.add(canon)
                out.append([sorted(a, key=text.pages.index), sorted(b, key=text.pages.index)])
        if draws >= max_draws and len(out) < n:
            tol *= 2
            doublings += 1
            draws = 0
    return {"splits": out, "tol": tol, "doublings": doublings, "total_tokens": total}


def make_global_pairs(text, target, seed_parts, n=N_GLOBAL, max_draws=100000):
    """Pairs of disjoint page sets, filled stratum by stratum ((Currier, section) quotas proportional to the
    whole text) up to `target` tokens each; kept if both are within 2% of target."""
    strata = collections.defaultdict(list)
    for p in text.pages:
        strata[(text.pmeta[p][1], text.pmeta[p][2])].append(p)
    total = sum(text.ntok.values())
    quota = {k: target * sum(text.ntok[p] for p in ps) / total for k, ps in strata.items()}
    tol = 0.02 * target
    rng = fixhash.stable_rng(*seed_parts)
    out, draws, doublings = [], 0, 0
    keys = sorted(strata, key=str)
    while len(out) < n:
        draws += 1
        A, B = [], []
        na = nb = 0
        for k in keys:
            ps = strata[k][:]
            rng.shuffle(ps)
            qa = qb = 0
            for p in ps:
                if qa < quota[k] - text.ntok[p] / 2:
                    A.append(p)
                    qa += text.ntok[p]
                elif qb < quota[k] - text.ntok[p] / 2:
                    B.append(p)
                    qb += text.ntok[p]
            na += qa
            nb += qb
        if abs(na - target) <= tol and abs(nb - target) <= tol:
            out.append([sorted(A, key=text.pages.index), sorted(B, key=text.pages.index)])
        if draws >= max_draws and len(out) < n:
            tol *= 2
            doublings += 1
            draws = 0
    return {"pairs": out, "target": target, "tol_final": tol, "doublings": doublings}


def make_perms(text, groups, seed_parts, n=N_PERM, rel_tol=0.02, max_tries=20000):
    """Random reassignment of the pages of `groups` (list of page lists) to len(groups) pseudo-groups whose
    token counts match the real groups within rel_tol."""
    pages = [p for g in groups for p in g]
    quota = [sum(text.ntok[p] for p in g) for g in groups]
    rng = fixhash.stable_rng(*seed_parts)
    out, tries_total, relax = [], 0, 0
    tol = rel_tol
    while len(out) < n:
        ok = False
        for _ in range(max_tries):
            tries_total += 1
            ps = pages[:]
            rng.shuffle(ps)
            cur = [0] * len(groups)
            asg = [[] for _ in groups]
            for p in ps:
                j = max(range(len(groups)), key=lambda i: (quota[i] - cur[i]) / quota[i])
                asg[j].append(p)
                cur[j] += text.ntok[p]
            if all(abs(cur[i] - quota[i]) <= tol * quota[i] for i in range(len(groups))):
                out.append([sorted(a, key=text.pages.index) for a in asg])
                ok = True
                break
        if not ok:
            tol *= 2
            relax += 1
    return {"perms": out, "quota": quota, "tol_final": tol, "relaxations": relax, "tries": tries_total}


def plan(tid):
    path = WORK / f"plan_{tid}.json"
    if path.exists():
        return json.loads(path.read_text())
    V = voynich(tid)
    P = {"tid": tid, "hands": {}, "global": {}}
    for h in HANDS:
        pages = V.hand_pages(h)
        P["hands"][h] = make_splits(V, pages, ("AAr", "split", tid, h))
        P["hands"][h]["pages"] = pages
        target = round(sum(V.ntok[p] for p in pages) / 2)
        P["global"][h] = make_global_pairs(V, target, ("AAr", "global", tid, h))
    groups_all = [V.hand_pages(h) for h in HANDS]
    groups_b = [V.hand_pages("2", "B"), V.hand_pages("3", "B")]
    P["int_all"] = make_perms(V, groups_all, ("AAr", "perm", tid, "all"))
    P["int_all"]["real"] = groups_all
    P["int_b"] = make_perms(V, groups_b, ("AAr", "perm", tid, "B"))
    P["int_b"]["real"] = groups_b
    WORK.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(P))
    return P


def get_plan(tid):
    k = ("plan", tid)
    if k not in _C:
        _C[k] = json.loads((WORK / f"plan_{tid}.json").read_text())
    return _C[k]


# ------------------------------------------------------------------ main jobs
def job_main(job):
    kind, tid = job[0], job[1]
    V = voynich(tid)
    P = get_plan(tid)
    if kind == "split":
        h, i = job[2], job[3]
        a, b = P["hands"][h]["splits"][i]
        return {"a": c10_pages(V, a), "b": c10_pages(V, b)}
    if kind == "global":
        h, i = job[2], job[3]
        a, b = P["global"][h]["pairs"][i]
        return {"a": c10_pages(V, a), "b": c10_pages(V, b)}
    if kind == "full":
        h = job[2]
        toks = V.subset(V.hand_pages(h))
        ref = S.check(toks)          # reference path == fast path on every full hand text
        r = R.check(toks, n_perm=1000, seed=150)
        return {"c10": ref, "r121": r}
    if kind == "present":
        h, k0, k1 = job[2], job[3], job[4]
        key = ("F", tid, h)
        if key not in _C:
            _C[key] = S.C10Fast(V.subset(V.hand_pages(h)))
        return {"draws": [present_draw(_C[key], k) for k in range(k0, k1)]}
    if kind in ("int_all", "int_b"):
        i = job[2]
        groups = P[kind]["perms"][i] if i >= 0 else P[kind]["real"]
        return {"m": [c10_pages(V, g) for g in groups]}
    raise KeyError(kind)


def main_jobs():
    jobs = []
    for tid in TIDS:
        for h in HANDS:
            jobs.append(("full", tid, h))
        for h in HANDS:
            n = N_PRESENT[tid]
            for k0 in range(0, n, 50):
                jobs.append(("present", tid, h, k0, min(n, k0 + 50)))
        for d in ("int_all", "int_b"):
            jobs.append((d, tid, -1))
            jobs.extend((d, tid, i) for i in range(N_PERM_TID[tid]))
        for h in HANDS:
            jobs.extend(("split", tid, h, i) for i in range(N_SPLITS))
            jobs.extend(("global", tid, h, i) for i in range(N_GLOBAL))
    return jobs


# ------------------------------------------------------------------ control jobs
def ctrl_text(name, skel_key, s):
    """Control `name`, seed s, on a Voynich skeleton: 'all' (all running), 'H1'..'H3', 'H123', 'B23'."""
    V = voynich("zl")
    if skel_key == "all":
        sk = V.tokens
    elif skel_key == "H123":
        sk = V.subset([p for h in HANDS for p in V.hand_pages(h)])
    elif skel_key == "B23":
        sk = V.subset(V.hand_pages("2", "B") + V.hand_pages("3", "B"))
    else:
        sk = V.subset(V.hand_pages(skel_key[1]))
    k = ("ctl", name, skel_key, s)
    if k not in _C:
        if len(_C) > 64:
            for kk in [x for x in _C if x[0] == "ctl"]:
                del _C[kk]
        _C[k] = Text(control_tokens(name, sk, s))
    return _C[k]


def ctrl_plan(name, skel_key):
    """Splits / yardstick pairs / permutations of a control text (seed 0 layout; page ids and sizes are the
    same for every seed of one control, since only the words differ)."""
    k = ("cplan", name, skel_key)
    if k not in _C:
        path = WORK / "ctrl_plans" / f"{name}_{skel_key}.json"
        _C[k] = json.loads(path.read_text())
    return _C[k]


def build_ctrl_plans():
    (WORK / "ctrl_plans").mkdir(parents=True, exist_ok=True)
    for name in CONTROLS:
        path = WORK / "ctrl_plans" / f"{name}_all.json"
        if not path.exists():
            X = ctrl_text(name, "all", 0)
            P = {}
            for h in HANDS:
                pages = X.hand_pages(h)
                target = round(sum(X.ntok[p] for p in pages) / 2)
                P[h] = {"global": make_global_pairs(X, target, ("AAr", "cglobal", name, h), n=N_CTRL_NULL),
                        "splits": make_splits(X, pages, ("AAr", "csplit", name, h), n=10 * N_CTRL)}
            path.write_text(json.dumps(P))
        for skel_key, groups_of in (("H123", lambda X: [X.hand_pages(h) for h in HANDS]),
                                    ("B23", lambda X: [X.hand_pages("2", "B"), X.hand_pages("3", "B")])):
            path = WORK / "ctrl_plans" / f"{name}_{skel_key}.json"
            if not path.exists():
                X = ctrl_text(name, skel_key, 0)
                g = groups_of(X)
                P = make_perms(X, g, ("AAr", "cperm", name, skel_key), n=N_CTRL_NULL)
                P["real"] = g
                path.write_text(json.dumps(P))


def folio_order(tokens):
    """Control tokens moved to their skeleton pages, pages in the Voynich (folio) order; hand / Currier from
    the skeleton page (R121 strata need them)."""
    V = voynich("zl")
    rank = {p: i for i, p in enumerate(V.pages)}
    out = []
    for t in tokens:
        t = dict(t)
        if t.get("sk_pg"):
            t["pg"], t["hd"], t["cu"] = t["sk_pg"], t["sk_hd"], t["sk_cu"]
        out.append(t)
    out.sort(key=lambda t: rank[t["pg"]])     # stable: word order inside a page kept
    return out


def job_ctrl(job):
    kind = job[0]
    if kind == "c_present_null":           # control on hand h, seed 0, 200 null draws (chunk)
        name, h, k0, k1 = job[1:]
        X = ctrl_text(name, f"H{h}", 0)
        key = ("cF", name, h)
        if key not in _C:
            _C[key] = S.C10Fast(X.tokens)
        return {"draws": [present_draw(_C[key], k) for k in range(k0, k1)]}
    if kind == "c_present":
        name, h, s = job[1:]
        X = ctrl_text(name, f"H{h}", s)
        return {"c10": S.check(X.tokens) if s == 0 else S.c10(X.tokens)}
    if kind == "c_hand_global":
        name, h, i = job[1:]
        X = ctrl_text(name, "all", 0)
        a, b = ctrl_plan(name, "all")[h]["global"]["pairs"][i]
        return {"a": c10_pages(X, a), "b": c10_pages(X, b)}
    if kind == "c_hand_seed":              # 10 splits of pseudo-hand h for seed s -> 20 halves
        name, h, s = job[1:]
        X = ctrl_text(name, "all", s)
        sp = ctrl_plan(name, "all")[h]["splits"]["splits"][10 * s:10 * s + 10]
        vals = []
        for a, b in sp:
            vals.append(c10_pages(X, a))
            vals.append(c10_pages(X, b))
        return {"halves": vals}
    if kind == "c_int":                    # i = -1: real labels for seed s; i >= 0: permutation i on seed 0
        name, skel_key, s, i = job[1:]
        X = ctrl_text(name, skel_key, s)
        P = ctrl_plan(name, skel_key)
        groups = P["real"] if i < 0 else P["perms"][i]
        return {"m": [c10_pages(X, g) for g in groups]}
    if kind == "c_r121":
        name, h, s = job[1:]
        X = ctrl_text(name, f"H{h}", s)
        r = R.eval_r121_leaf_turn_draws(folio_order(X.tokens), n_perm=200 if name != "voynich_shuffled" else 1000,
                                        seed=150)
        return {k: r[k] for k in R.SUMMARY}
    raise KeyError(kind)


def ctrl_jobs():
    jobs = []
    for name in CONTROLS:
        for h in HANDS:
            for k0 in range(0, N_CTRL_NULL, 50):
                jobs.append(("c_present_null", name, h, k0, k0 + 50))
            jobs.extend(("c_present", name, h, s) for s in range(N_CTRL))
            jobs.extend(("c_hand_global", name, h, i) for i in range(N_CTRL_NULL))
            jobs.extend(("c_hand_seed", name, h, s) for s in range(N_CTRL))
            if name != "voynich_shuffled" or True:
                jobs.extend(("c_r121", name, h, s) for s in range(N_CTRL))
        for skel_key in ("H123", "B23"):
            jobs.extend(("c_int", name, skel_key, s, -1) for s in range(N_CTRL))
            jobs.extend(("c_int", name, skel_key, 0, i) for i in range(N_CTRL_NULL))
    return jobs


# ------------------------------------------------------------------ power jobs
def plant_lines(tokens, f, rng):
    """Shuffle the words inside a fraction f of the lines (each chosen line's words permuted)."""
    lines = collections.OrderedDict()
    for i, t in enumerate(tokens):
        lines.setdefault(t["ln"], []).append(i)
    keys = list(lines)
    k = max(1, int(round(f * len(keys))))
    chosen = rng.sample(keys, k)
    out = [dict(t) for t in tokens]
    for ln in chosen:
        idx = lines[ln]
        perm = idx[:]
        rng.shuffle(perm)
        for i, j in zip(idx, perm):
            out[i]["u"], out[i]["w"] = list(tokens[j]["u"]), tokens[j]["w"]
    return out


def job_power(job):
    kind = job[0]
    V = voynich("zl")
    P = get_plan("zl")
    if kind == "p_c10":
        h, f, s = job[1:]
        rng = fixhash.stable_rng("AAr", "plant", h, f, s)
        hand_pages = V.hand_pages(h)
        planted = plant_lines(V.subset(hand_pages), f, rng)
        X = Text(planted)
        full = S.c10(planted)
        idx = rng.sample(range(N_SPLITS), 10)
        halves = []
        for i in idx:
            a, b = P["hands"][h]["splits"][i]
            halves.append(c10_pages(X, a))
            halves.append(c10_pages(X, b))
        return {"full": full, "halves": halves, "split_idx": idx}
    if kind == "p_r121":
        h, q, s = job[1:]
        rng = fixhash.stable_rng("AAr", "r121plant", h, q, s)
        toks = r121_plant(V.subset(V.hand_pages(h)), q, rng)
        r = R.eval_r121_leaf_turn_draws(toks, n_perm=200, seed=150)
        return {k: r[k] for k in R.SUMMARY}
    raise KeyError(kind)


_FOLIO = re.compile(r"^f(\d+)([rv])(\d*)$")


def r121_plant(tokens, q, rng):
    """Base: page contents permuted within the detector's (quire, hand, Currier) strata, so the leaf-turn
    coupling of the real text is removed; then, for every turn pair (a, b) the detector will use, a fraction
    q of b's words (length >= 2) is replaced by words drawn from a (length >= 2)."""
    cod = json.load(open(BASE / "results42" / "codicology.json"))
    pg_quire = {}
    for q_name, q_obj in (cod.get("quires") or {}).items():
        for _b, leaves in (q_obj.get("bifolia") or {}).items():
            for leaf in leaves:
                for pg in leaf.get("pages", []):
                    pg_quire[pg] = q_name
    order, ptok = [], collections.defaultdict(list)
    for t in tokens:
        if t["pg"] not in ptok:
            order.append(t["pg"])
        ptok[t["pg"]].append(t)
    strat = {p: (pg_quire.get(p, -1), ptok[p][0].get("hd"), ptok[p][0].get("cu")) for p in order}
    by = collections.defaultdict(list)
    for p in order:
        by[strat[p]].append(p)
    content = {}
    for st, ps in by.items():
        sh = ps[:]
        rng.shuffle(sh)
        for dst, src in zip(ps, sh):
            content[dst] = [dict(t, pg=dst) for t in ptok[src]]
    nwords = {p: sum(1 for t in content[p] if len("".join(t["u"])) >= 2) for p in order}
    if q > 0:
        for a, b in zip(order[:-1], order[1:]):
            if strat[a] != strat[b] or nwords[a] < 15 or nwords[b] < 15:
                continue
            fa, fb = _FOLIO.match(a), _FOLIO.match(b)
            if not fa or not fb or not (int(fa.group(1)) == int(fb.group(1)) and fa.group(2) == "r" and fb.group(2) == "v"):
                continue
            pool = [t for t in content[a] if len("".join(t["u"])) >= 2]
            tgt = [i for i, t in enumerate(content[b]) if len("".join(t["u"])) >= 2]
            k = int(round(q * len(tgt)))
            for i in rng.sample(tgt, k):
                src = rng.choice(pool)
                content[b][i] = dict(content[b][i], u=list(src["u"]), w=src["w"])
    return [t for p in order for t in content[p]]


def power_jobs():
    jobs = []
    for h in HANDS:
        jobs.extend(("p_c10", h, f, s) for f in PLANT_F for s in range(N_CTRL))
        jobs.extend(("p_r121", h, q, s) for q in PLANT_Q for s in range(N_CTRL))
    return jobs


# ------------------------------------------------------------------ runner
def _run_one(args):
    fn, job = args
    t0 = time.time()
    res = {"main": job_main, "ctrl": job_ctrl, "power": job_power}[fn](job)
    return {"job": list(job), "res": res, "sec": round(time.time() - t0, 2)}


def run_stage(name, jobs, workers=4):
    path = WORK / f"{name}.jsonl"
    done = set()
    if path.exists():
        done = {json.dumps(json.loads(l)["job"]) for l in open(path) if l.strip()}
    todo = [j for j in jobs if json.dumps(list(j)) not in done]
    print(name, len(todo), "of", len(jobs), "jobs to run", flush=True)
    t0 = time.time()
    with mp.Pool(workers) as pool, open(path, "a") as fh:
        for k, r in enumerate(pool.imap_unordered(_run_one, [(name, j) for j in todo], chunksize=4), 1):
            fh.write(json.dumps(r) + "\n")
            if k % 200 == 0 or k == len(todo):
                fh.flush()
                print(name, k, "/", len(todo), f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    os.nice(10)
    WORK.mkdir(parents=True, exist_ok=True)
    stage = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    if stage in ("plan", "all"):
        for tid in TIDS:
            t0 = time.time()
            p = plan(tid)
            print("plan", tid, {h: (len(p["hands"][h]["splits"]), p["hands"][h]["tol"], p["hands"][h]["doublings"],
                                    p["global"][h]["doublings"]) for h in HANDS},
                  p["int_all"]["relaxations"], p["int_b"]["relaxations"], f"{time.time() - t0:.0f}s", flush=True)
        build_ctrl_plans()
        print("control plans built", flush=True)
    if stage in ("main", "all"):
        run_stage("main", main_jobs(), workers)
    if stage in ("controls", "all"):
        run_stage("ctrl", ctrl_jobs(), workers)
    if stage in ("power", "all"):
        run_stage("power", power_jobs(), workers)
