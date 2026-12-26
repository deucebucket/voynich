#!/usr/bin/env python3
"""Round 75r: Currier A/B rewrite mapping at full scope (prereg PREREG75R_AB_MAPPING_RERUN.md).

    nice -n 10 python3 rounds_rerun/R75r/r75r_run.py --workers 4 [--scale ci --work DIR --out FILE]

Statistic: scripts75/common75 (learn, apply_rules, evaluate, run_pair) unchanged for family E8 (k = 8) and
E16 (k = 16).  Family X16 adds internal substitutions: common75.apply_rules is wrapped so that rules
("i", a, b) are applied after the edge rules (edge-only rule lists give exactly the original result), and
learn_x is common75.learn with a generalised rule index (selftest: identical rules when no internal
candidate is offered).
"""
import argparse
import collections
import importlib.util
import json
import math
import os
import pathlib
import random
import sys
import time
from multiprocessing import Pool

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "rounds_rerun" / "c8_shared"))
sys.path.insert(0, str(REPO / "scripts75"))
import c8  # noqa: E402
import common75 as C  # noqa: E402
from lib_r10 import nulls as N, results as W, fixhash  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

_spec = importlib.util.spec_from_file_location("run75", str(REPO / "scripts75" / "750_run.py"))
R75 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R75)

ROUND = "75r"
PREREG = "rounds_rerun/R75r/PREREG75R_AB_MAPPING_RERUN.md"
SCALES = {"full": dict(n_label=1000, n_shuf=200, n_det_shuf=30, n_seeds=30, chunk=50, pilot=False),
          "ci": dict(n_label=8, n_shuf=6, n_det_shuf=4, n_seeds=2, chunk=4, pilot=True)}
FAMILIES = {"E8": (8, False), "E16": (16, False), "X16": (16, True)}
N_INTERNAL = 200
PLANT_VI = [("i", ("o",), ("a",)), ("i", ("k",), ("t",))]
DIFFUSE = (0.05, 0.10, 0.25, 0.50)

# ------------------------------------------------------------------ internal-rule extension
_apply_edge = C.apply_rules


def apply_x(rules, w):
    for r in rules:
        if r[0] == "i":
            break
    else:
        return _apply_edge(rules, w)          # edge-only rule list: the original function, untouched
    edge = [r for r in rules if r[0] != "i"]
    out = _apply_edge(edge, w) if edge else w
    for r in rules:
        if r[0] != "i":
            continue
        _, a, b = r
        la = len(a)
        res, i, n = list(out[:1]), 1, len(out)
        while i < n:
            if i + la <= n - 1 and tuple(out[i:i + la]) == a:
                res.extend(b)
                i += la
            else:
                res.append(out[i])
                i += 1
        out = tuple(res)
    return tuple(out)


C.apply_rules = apply_x   # common75.evaluate / profiles / learn look the name up at call time


def internal_candidates(cA, cB):
    pA, pB = C._shares(cA), C._shares(cB)
    topA = [w for w, _ in cA.most_common(C.TOPN)]
    topB = [w for w, _ in cB.most_common(C.TOPN)]
    sup = collections.defaultdict(float)
    for w in topA:
        for v in topB:
            if w == v:
                continue
            n = min(len(w), len(v))
            p = 0
            while p < n and w[p] == v[p]:
                p += 1
            s = 0
            while s < n - p and w[-1 - s] == v[-1 - s]:
                s += 1
            if p < 1 or s < 1:
                continue
            a, b = w[p:len(w) - s], v[p:len(v) - s]
            if 1 <= len(a) <= 2 and len(b) <= 2 and a != b:
                sup[("i", a, b)] += min(pA[w], pB[v])
    ranked = sorted(sup.items(), key=lambda kv: (-kv[1], "".join(kv[0][1]) + "|" + "".join(kv[0][2])))
    return [r for r, _ in ranked[:N_INTERNAL]], dict(ranked[:N_INTERNAL])


def learn_x(cA, cB, k, internal=True):
    """common75.learn with internal candidates added and a rule index that covers them."""
    pA, pB = C._shares(cA), C._shares(cB)
    cands, sup = C.candidates(cA, cB)
    if internal:
        ic, isup = internal_candidates(cA, cB)
        cands = cands + ic
        sup = {**sup, **isup}
    words = list(pA)
    idx = collections.defaultdict(list)
    for w in words:
        for la in range(1, C.MAXA + 1):
            if len(w) > la:
                idx[("s", w[-la:])].append(w)
                idx[("p", w[:la])].append(w)
        if internal:
            seen = set()
            for la in (1, 2):
                for i in range(1, len(w) - la):
                    key = ("i", w[i:i + la])
                    if key not in seen:
                        seen.add(key)
                        idx[key].append(w)
    rules = []
    img = {w: w for w in words}
    q = collections.defaultdict(float)
    for w in words:
        q[w] += pA[w]
    O = C.coverage(q, pB)
    log = [{"step": 0, "coverage_fit": O}]
    for step in range(1, k + 1):
        best = None
        for c in cands:
            if c in rules or any(r[0] == c[0] and r[1] == c[1] for r in rules):
                continue
            aff = idx.get((c[0], c[1]), ())
            if not aff:
                continue
            trial = rules + [c]
            dq = collections.defaultdict(float)
            for w in aff:
                nw = apply_x(trial, w)
                if nw != img[w]:
                    dq[img[w]] -= pA[w]
                    dq[nw] += pA[w]
            if not dq:
                continue
            g = 0.0
            for v, d in dq.items():
                pb = pB.get(v, 0.0)
                g += min(q[v] + d, pb) - min(q[v], pb)
            if best is None or g > best[0] + 1e-15:
                best = (g, c)
        if best is None or best[0] < C.MIN_GAIN:
            break
        g, c = best
        rules.append(c)
        changed = 0
        for w in idx.get((c[0], c[1]), ()):
            nw = apply_x(rules, w)
            if nw != img[w]:
                q[img[w]] -= pA[w]
                q[nw] += pA[w]
                img[w] = nw
                changed += 1
        O += g
        log.append({"step": step, "rule": rule_str(c), "gain_fit": g, "coverage_fit": O, "types_changed_fit": changed})
    return rules, log


def rule_str(r):
    if r[0] == "i":
        return f"~{'.'.join(r[1])}~ -> ~{'.'.join(r[2]) if r[2] else '0'}~"
    return C.rule_str(r)


def learn_fam(cA, cB, fam):
    k, internal = FAMILIES[fam]
    if internal:
        return learn_x(cA, cB, k, True)
    return C.learn(cA, cB, k)


def run_pair_fam(tokens, fam, context=True, seed=7500):
    cAf, cBf = C.counts(tokens, "A", True), C.counts(tokens, "B", True)
    rules, log = learn_fam(cAf, cBf, fam)
    ev = C.evaluate(tokens, rules, seed=seed, context=context, cA_fit=cAf)
    return {"rules": [rule_str(r) for r in rules], "rules_raw": [[r[0], list(r[1]), list(r[2])] for r in rules],
            "learn_log": log, **ev}


def recovered_x(learned, planted, ctx=1):
    out = []
    for (s, a, b) in planted:
        hit = None
        for (s2, a2, b2) in learned:
            if s2 != s:
                continue
            for c in range(0, ctx + 1):
                if len(a2) != len(a) + c or len(b2) != len(b) + c:
                    continue
                if (a2[c:] == a and b2[c:] == b and a2[:c] == b2[:c]) or \
                        (a2[:len(a)] == a and b2[:len(b)] == b and a2[len(a):] == b2[len(b):]):
                    hit = (s2, a2, b2)
        out.append({"planted": rule_str((s, a, b)), "recovered_by": rule_str(hit) if hit else None})
    return out


def selftest():
    voy = base("zl")
    ok_data = [(t["u"], t["pg"], t["blk"], t["side"], t["fit"]) for t in voy] == \
        [(t["u"], t["pg"], t["blk"], t["side"], t["fit"]) for t in orig_voynich()]
    cA, cB = C.counts(voy, "A", True), C.counts(voy, "B", True)
    r1, _ = C.learn(cA, cB, 8)
    r2, _ = learn_x(cA, cB, 8, internal=False)
    return {"data_identical_to_common75": ok_data, "learn_x_equals_learn": r1 == r2}


# ------------------------------------------------------------------ data
_CA = {}


def orig_voynich():
    v = C.voynich()
    fit, _ = C.split_blocks(v)
    return C.set_fit(v, fit)


def base(tid):
    if tid not in _CA:
        carving = "glyph" if c8.T.alphabet_of(tid) == "eva" else "raw"
        toks = [t for t in c8.load(tid, carving, "strip" if tid == "zl" else "drop") if t["cu"] in ("A", "B")]
        rank = c8.page_rank()   # lib10 page order (f86v3 before f86v4 etc.), stable within a page
        toks = sorted(toks, key=lambda t: rank.get(t["pg"], 10 ** 6))
        out = [{"u": tuple(t["u"]), "pg": t["pg"], "ln": t["ln"], "li": bool(t["li"]), "lf": bool(t["lf"]),
                "brk": bool(t.get("brk")), "blk": "Ros0" if t["pg"] == "fRos" else t["blk"], "side": t["cu"],
                "se": t["se"], "hd": t["hd"]} for t in toks]
        fit, _ = C.split_blocks(out)
        _CA[tid] = C.set_fit(out, fit)
    return _CA[tid]


def stratum(tid, name):
    v = base(tid)
    return v if name == "pooled" else [dict(t) for t in v if t["se"] == "herbal"]


def control_tokens(name, s, fam=None):
    voy = base("zl")
    nA, nB = R75.nAB(voy)
    fit_blocks = {t["blk"] for t in voy if t["fit"]}
    if name in ("PC-V", "PC-Vh"):
        return R75.pcv_tokens(voy, fit_blocks, herbal_only=name == "PC-Vh", seed=7520 + s)
    if name.startswith("PC-Vd"):
        e = float(name.split(":")[1])
        toks = [dict(t) for t in voy if t["side"] == "A"]
        rng = random.Random(7520 + s)
        a2 = set()
        for f in (True, False):
            bs = sorted({t["blk"] for t in toks if (t["blk"] in fit_blocks) == f})
            rng.shuffle(bs)
            a2.update(bs[len(bs) // 2:])
        for t in toks:
            if t["blk"] in a2:
                t["side"] = "B"
                if fixhash.stable_mod(10000, "diffuse", s, ".".join(t["u"])) < e * 10000:
                    t["u"] = _apply_edge(R75.PLANT_V, t["u"])
        return C.set_fit(toks, fit_blocks)
    if name == "PC-Vi":
        toks = R75.pcv_tokens(voy, fit_blocks, seed=7520 + s)
        # undo the edge plant and apply the internal plant instead
        orig = {i: t for i, t in enumerate([t for t in voy if t["side"] == "A"])}
        out = []
        for i, t in enumerate(toks):
            u = orig[i]["u"]
            out.append(dict(t, u=apply_x(PLANT_VI, u) if t["side"] == "B" else u))
        return out
    off = 1000 * s
    if name == "PC-L":
        wa = R75.text_words("latin_bede", off, nA)
        wb = R75.text_words("latin_bede", 30000 + 500 * s, nB)
        return R75.lang_pair(voy, wa, [R75.latin_medieval(w) for w in wb])
    if name == "PC-I":
        return R75.lang_pair(voy, R75.text_words("italian_prose", 300 * s, nA),
                             [R75.italian_respell(w) for w in R75.text_words("italian_prose", 30000 + 300 * s, nB)])
    if name == "NC-U":
        eng = R75.english_words(nA + 500 * s)[500 * s:]
        return R75.lang_pair(voy, eng, R75.text_words("italian_prose", 500 * s, nB))
    if name == "NC-T":
        import sf23.nulls as NU
        A = [dict(t, u=list(t["u"])) for t in voy if t["side"] == "A"]
        B = [dict(t, u=list(t["u"])) for t in voy if t["side"] == "B"]
        return C.relayer(voy, [t["u"] for t in NU.timm_tokens(A, 7600 + s)], [t["u"] for t in NU.timm_tokens(B, 7700 + s)])
    wa = R75.text_words("latin_bede", off, nA)
    if name == "NC-R":
        return R75.lang_pair(voy, wa, R75.text_words("italian_dante", 500 * s, nB))
    if name == "NC-R2":
        return R75.lang_pair(voy, wa, R75.text_words("latin_caesar", 300 * s, nB))
    if name == "S-enc":
        return R75.lang_pair(voy, wa, R75.substitution(R75.text_words("latin_bede", 30000 + 500 * s, nB), 1))
    raise KeyError(name)


PLANTED = {"PC-V": R75.PLANT_V, "PC-Vh": R75.PLANT_V, "PC-L": R75.PLANT_L, "PC-I": R75.PLANT_I, "PC-Vi": PLANT_VI}


def context_detect(toks, fam, n_shuf, seed):
    r = run_pair_fam(toks, fam, seed=seed)
    rules = [(x[0], tuple(x[1]), tuple(x[2])) for x in r["rules_raw"]]
    sh_nb, sh_pos = [], []
    for i in range(n_shuf):
        ev = C.evaluate(C.shuffle_within_page(toks, 7900 + i), rules, n_partner=200)
        sh_nb.append(ev["C_nb"]["obs"])
        sh_pos.append(ev["C_pos"]["obs"])
    out = {"G": r["G"], "delta_rho": r["delta_rho"], "n_pairs": r.get("n_pairs", 0), "rules": r["rules"],
           "rules_raw": r["rules_raw"]}
    for which, sh in (("C_nb", sh_nb), ("C_pos", sh_pos)):
        o = r[which]
        zs = C.zsumm(o["obs"], sh) if o["obs"] == o["obs"] else {}
        p_sh = zs.get("p_emp", 1.0)
        out[which] = {"obs": o["obs"], "partner_z": o.get("z"), "partner_p": o.get("p_emp"), "shuffle_z": zs.get("z"),
                      "shuffle_p": p_sh,
                      "pass": bool(o.get("z") == o.get("z") and o.get("z") is not None and o["z"] >= 2
                                   and (zs.get("z") or -9) >= 2 and p_sh < 0.05)}
    return out


SC = {}


def init(sc):
    SC.update(sc)


def run_job(job):
    t0 = time.time()
    kind = job[0]
    if kind == "main":        # ("main", fam, tid)
        _, fam, tid = job
        out = {}
        for st in ("pooled", "herbal"):
            toks = stratum(tid, st)
            r = run_pair_fam(toks, fam)
            sw = [dict(t, fit=not t["fit"]) for t in toks]
            rr, _ = learn_fam(C.counts(sw, "A", True), C.counts(sw, "B", True), fam)
            a, b = set(r["rules"]), {rule_str(x) for x in rr}
            r["rules_learned_on_HO"] = sorted(b)
            r["jaccard_fit_vs_ho"] = len(a & b) / len(a | b) if a | b else None
            r["pairs"] = sorted(r.get("pairs", []), key=lambda p: -p["nA_ho"])[:25]
            out[st] = r
        if tid == "zl":
            voy = base("zl")
            cell = [dict(t, fit=False) for t in voy if t["hd"] == "3" and t["se"] == "stars"]
            rules = [(x[0], tuple(x[1]), tuple(x[2])) for x in out["pooled"]["rules_raw"]]
            h3 = C.evaluate(cell, rules, cA_fit=C.counts(cell, "A", None))
            h3["pairs"] = h3.get("pairs", [])[:25]
            h3["n_A_blocks"] = len({t["blk"] for t in cell if t["side"] == "A"})
            h3["n_B_blocks"] = len({t["blk"] for t in cell if t["side"] == "B"})
            out["hand3_stars"] = h3
        return {"job": list(job), "res": out, "sec": round(time.time() - t0, 1)}
    if kind == "lab":         # ("lab", fam, tid, stratum, i0)
        _, fam, tid, st, i0 = job
        toks = stratum(tid, st)
        blocks = sorted({t["blk"] for t in toks})
        lab0 = {t["blk"]: t["side"] for t in toks}
        vals = []
        for i in range(i0, min(i0 + SC["chunk"], SC["n_label"])):
            labs = [lab0[b] for b in blocks]
            random.Random(78000 + i).shuffle(labs)
            new = dict(zip(blocks, labs))
            r = run_pair_fam([dict(t, side=new[t["blk"]]) for t in toks], fam, context=False)
            vals.append([i, r["G"], r["delta_rho"], r["R_closed"], len(r["rules"])])
        return {"job": list(job), "vals": vals, "sec": round(time.time() - t0, 1)}
    if kind == "shuf":        # ("shuf", fam, tid, stratum, i0) -- needs the main rules: recomputed (deterministic)
        _, fam, tid, st, i0 = job
        toks = stratum(tid, st)
        cAf, cBf = C.counts(toks, "A", True), C.counts(toks, "B", True)
        rules, _ = learn_fam(cAf, cBf, fam)
        vals = []
        for i in range(i0, min(i0 + SC["chunk"], SC["n_shuf"])):
            ev = C.evaluate(C.shuffle_within_page(toks, 7900 + i), rules, n_partner=200)
            vals.append([i, ev["C_nb"]["obs"], ev["C_pos"]["obs"], ev["G"]])
        return {"job": list(job), "vals": vals, "sec": round(time.time() - t0, 1)}
    # ("ctl", fam, name, s)
    _, fam, name, s = job
    toks = control_tokens(name, s, fam)
    d = context_detect(toks, fam, SC["n_det_shuf"], 7500 + s)
    if name in PLANTED:
        learned = [(x[0], tuple(x[1]), tuple(x[2])) for x in d["rules_raw"]]
        rec = recovered_x(learned, PLANTED[name], ctx=1) if name == "PC-Vi" else C.recovered(learned, PLANTED[name])
        d["recovery"] = rec
        d["n_recovered"] = sum(1 for x in rec if x["recovered_by"])
    elif name.startswith("PC-Vd"):
        learned = [(x[0], tuple(x[1]), tuple(x[2])) for x in d["rules_raw"]]
        d["n_recovered"] = sum(1 for x in C.recovered(learned, R75.PLANT_V) if x["recovered_by"])
    d.pop("rules_raw", None)
    return {"job": list(job), "res": d, "sec": round(time.time() - t0, 1)}


def control_jobs(sc):
    js = []
    for s in range(sc["n_seeds"]):
        for name in ("PC-V", "PC-Vh", "PC-L", "PC-I", "NC-U", "NC-T", "NC-R", "NC-R2", "S-enc") + \
                tuple(f"PC-Vd:{e}" for e in DIFFUSE):
            js.append(("ctl", "E8", name, s))
        for fam in ("E16", "X16"):
            for name in ("NC-U", "NC-T"):
                js.append(("ctl", fam, name, s))
        js.append(("ctl", "X16", "PC-Vi", s))
        js.append(("ctl", "X16", "PC-V", s))
    return js


def voynich_jobs(sc):
    runs = [("E8", t) for t in ("zl", "it", "rf", "gc")] + [("E16", "zl"), ("X16", "zl")]
    js = []
    for fam, tid in runs:
        js.append(("main", fam, tid))
        for st in ("pooled", "herbal"):
            for i0 in range(0, sc["n_label"], sc["chunk"]):
                js.append(("lab", fam, tid, st, i0))
            for i0 in range(0, sc["n_shuf"], sc["chunk"]):
                js.append(("shuf", fam, tid, st, i0))
    return js


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="full")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--work", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--stage", choices=("all", "controls", "voynich", "assemble"), default="all")
    a = ap.parse_args()
    sc = SCALES[a.scale]
    work = pathlib.Path(a.work or (REPO / "results75r" / "work" / a.scale))
    work.mkdir(parents=True, exist_ok=True)
    f = work / "jobs.jsonl"
    done = {}
    if f.exists():
        for line in f.read_text().splitlines():
            r = json.loads(line)
            done[json.dumps(r["job"])] = r
    t0 = time.time()
    if a.stage != "assemble":
        st = selftest()
        print("selftest", st, flush=True)
        if not all(st.values()):
            raise SystemExit("selftest failed")
        js = (control_jobs(sc) if a.stage in ("all", "controls") else []) + \
             (voynich_jobs(sc) if a.stage in ("all", "voynich") else [])
        todo = [j for j in js if json.dumps(list(j)) not in done]
        # longest jobs first
        todo.sort(key=lambda j: {"lab": 0, "main": 1, "ctl": 2, "shuf": 3}[j[0]])
        print(f"{len(js)} jobs, {len(todo)} to run", flush=True)
        with Pool(a.workers, initializer=init, initargs=(sc,)) as pool, open(f, "a") as fh:
            for i, r in enumerate(pool.imap_unordered(run_job, todo, chunksize=1)):
                fh.write(json.dumps(r, default=float) + "\n")
                fh.flush()
                done[json.dumps(r["job"])] = r
                if i % 25 == 0:
                    print(f"[{time.time() - t0:6.0f}s] {i + 1}/{len(todo)} {r['job']} {r['sec']}s", flush=True)
    if a.stage in ("all", "assemble"):
        assemble(sc, done, a, time.time() - t0)


def assemble(sc, done, a, secs):
    R = list(done.values())
    G = GateSet(ROUND)
    ctl = collections.defaultdict(list)
    for r in R:
        if r["job"][0] == "ctl":
            ctl[(r["job"][1], r["job"][2])].append(r)
    ctl_sum = {}
    for (fam, name), rs in sorted(ctl.items()):
        rs.sort(key=lambda r: r["job"][3])
        res = [r["res"] for r in rs]
        if name in ("PC-V", "PC-Vh") and fam == "E8":
            det = [x["n_recovered"] >= 3 and x["G"] > 0 and x["C_nb"]["pass"] and x["C_pos"]["pass"] for x in res]
        elif name == "PC-L":
            det = [x["n_recovered"] == 2 and x["G"] > 0 and x["C_nb"]["pass"] for x in res]
        elif name == "PC-I":
            det = [x["n_recovered"] >= 2 and x["G"] > 0 and x["C_nb"]["pass"] for x in res]
        elif name == "PC-Vi":
            det = [x["n_recovered"] == 2 and x["C_nb"]["pass"] for x in res]
        elif name == "PC-V":   # X16, reported
            det = [x["n_recovered"] >= 3 and x["G"] > 0 and x["C_nb"]["pass"] and x["C_pos"]["pass"] for x in res]
        else:
            det = [x["C_nb"]["pass"] for x in res]
        row = {"n_seeds": len(res), "rate_detected": sum(det) / max(1, len(det)), "detected_by_seed": det,
               "C_nb_pass_rate": sum(x["C_nb"]["pass"] for x in res) / max(1, len(res)),
               "C_pos_pass_rate": sum(x["C_pos"]["pass"] for x in res) / max(1, len(res)),
               "C_nb_partner_z": [x["C_nb"]["partner_z"] for x in res], "C_nb_shuffle_z": [x["C_nb"]["shuffle_z"] for x in res],
               "C_pos_partner_z": [x["C_pos"]["partner_z"] for x in res], "G": [x["G"] for x in res],
               "n_pairs": [x["n_pairs"] for x in res], "n_recovered": [x.get("n_recovered") for x in res],
               "seeds_without_pairs": sum(1 for x in res if not x["n_pairs"])}
        ctl_sum[f"{fam}/{name}"] = row
        if fam == "E8" and name in ("PC-V", "PC-Vh", "PC-L", "PC-I"):
            G.record(f"E8 {name} detection >= 0.90", row["rate_detected"] >= 0.9, row["rate_detected"], ">= 0.90", "E8")
        if fam == "E8" and name in ("NC-U", "NC-T"):
            G.record(f"E8 {name} P3 FPR <= 0.10", row["C_nb_pass_rate"] <= 0.10, row["C_nb_pass_rate"], "<= 0.10", "E8")
            G.record(f"E8 {name} P4 FPR <= 0.10", row["C_pos_pass_rate"] <= 0.10, row["C_pos_pass_rate"], "<= 0.10", "E8")
        if fam == "X16" and name == "PC-Vi":
            G.record("X16 PC-Vi detection >= 0.90", row["rate_detected"] >= 0.9, row["rate_detected"], ">= 0.90", "X16")
    gv = G.verdict()
    power = {"E8_PC-V_diffuse": {"n_seeds": sc["n_seeds"], "target_power": 0.9, "curve": [
        {"effect": e, **{k: ctl_sum.get(f"E8/PC-Vd:{e}", {}).get(k) for k in
                         ("n_seeds", "rate_detected", "detected_by_seed", "n_recovered", "C_nb_partner_z")}}
        for e in DIFFUSE] + [{"effect": 1.0, **{k: ctl_sum.get("E8/PC-V", {}).get(k) for k in
                                                ("n_seeds", "rate_detected", "detected_by_seed", "n_recovered")}}]}}
    # Voynich
    mains = {(r["job"][1], r["job"][2]): r["res"] for r in R if r["job"][0] == "main"}
    labs = collections.defaultdict(list)
    shufs = collections.defaultdict(list)
    for r in R:
        if r["job"][0] == "lab":
            labs[tuple(r["job"][1:4])] += r["vals"]
        elif r["job"][0] == "shuf":
            shufs[tuple(r["job"][1:4])] += r["vals"]
    cells, tests = [], {}
    for (fam, tid), m in sorted(mains.items()):
        pv, rows = {}, {}
        for st in ("pooled", "herbal"):
            r = m[st]
            lv = sorted(labs[(fam, tid, st)])
            sv = sorted(shufs[(fam, tid, st)])
            seed = fixhash.stable_seed("75r", fam, tid, st)
            recs = {
                "G": N.summarize(r["G"], [x[1] for x in lv], "greater", "label_permutation", 78000, N.N_PERM),
                "delta_rho": N.summarize(r["delta_rho"], [x[2] for x in lv], "greater", "label_permutation", 78000, N.N_PERM),
                "C_nb_shuffle": N.summarize(r["C_nb"]["obs"], [x[1] for x in sv], "greater", "within_page", 7900, N.N_SEEDS),
                "C_pos_shuffle": N.summarize(r["C_pos"]["obs"], [x[2] for x in sv], "greater", "within_page", 7900, N.N_SEEDS),
            }
            for name, rec in recs.items():
                rec.update({"transcription": tid, "carving": "glyph" if tid != "gc" else "raw", "spaces": "split",
                            "view": "running", "stratum": st, "statistic": f"{fam} {name}", "n_items": r.get("n_pairs", 0),
                            "family": fam})
                cells.append(rec)
            pv[f"P1_{st}"] = recs["G"]["p_emp"]
            pv[f"P2_{st}"] = recs["delta_rho"]["p_emp"]
            pv[f"P3_{st}"] = r["C_nb"].get("p_emp", 1.0)
            pv[f"P4_{st}"] = r["C_pos"].get("p_emp", 1.0)
            for P_, which, sh in (("P3", "C_nb", recs["C_nb_shuffle"]), ("P4", "C_pos", recs["C_pos_shuffle"])):
                rows[f"{P_}_{st}"] = {"partner_z": r[which].get("z"), "partner_p": r[which].get("p_emp"),
                                      "shuffle_z": sh["z"], "shuffle_p": sh["p_emp"],
                                      "extra": bool((sh["z"] or -9) >= 2 and (sh["p_emp"] or 1) < 0.05)}
            rows[f"P1_{st}"] = {"z": recs["G"]["z"], "p": recs["G"]["p_emp"], "extra": True}
            rows[f"P2_{st}"] = {"z": recs["delta_rho"]["z"], "p": recs["delta_rho"]["p_emp"], "extra": True}
        keys = sorted(pv)
        adj = N.holm([pv[k] if pv[k] == pv[k] else 1.0 for k in keys])
        for k, p in zip(keys, adj):
            rows[k]["p_holm"] = p
            rows[k]["pass"] = bool(p < 0.05 and rows[k]["extra"])
        tests[f"{fam}/{tid}"] = rows
    def ctx_fail(key):
        t = tests.get(key)
        return t is not None and not any(t[f"{P_}_{st}"]["pass"] for P_ in ("P3", "P4") for st in ("pooled", "herbal"))
    valid_e8 = all(gv["gates"][k]["passed"] for k in gv["gates"] if k.startswith("E8 "))
    valid_x16 = valid_e8 and gv["gates"].get("X16 PC-Vi detection >= 0.90", {}).get("passed", False)
    fails = {k: ctx_fail(k) for k in tests}
    if not valid_e8:
        verdict = "BLIND"
    elif not fails.get("E8/zl", False):
        verdict = "DOES_NOT_REPLICATE"
    elif all(fails.get(k, False) for k in ("E8/zl", "E16/zl", "E8/it", "E8/rf")) and (fails.get("X16/zl") and valid_x16):
        verdict = "REPLICATES"
    elif all(fails.get(k, False) for k in ("E8/zl", "E16/zl", "E8/it", "E8/rf")) and not valid_x16:
        verdict = "NARROWER"   # edge families replicate; the internal family is blind (named in the report)
    else:
        verdict = "NARROWER"
    doc = W.document(ROUND, PREREG, cells, config={"scale": a.scale, **sc, "families": FAMILIES, "diffuse": DIFFUSE},
                     power=power, gates=gv, pilot=sc["pilot"], runtime={"seconds": round(secs, 1)},
                     extra={"verdict": {"verdict": verdict, "context_fails": fails, "valid_E8": valid_e8,
                                        "valid_X16": valid_x16},
                            "tests": tests, "controls": ctl_sum,
                            "voynich": {f"{k[0]}/{k[1]}": v for k, v in mains.items()}})
    out = a.out or (REPO / "results75r" / "eval_75r.json")
    print("wrote", W.write(out, doc, overwrite=a.scale == "ci"))
    print(json.dumps(doc["verdict"], indent=1, default=str))


if __name__ == "__main__":
    main()
