#!/usr/bin/env python3
"""Round 49r runner (prereg rounds_rerun/R49r/PREREG49R_READ_ORDER_PER_HAND.md).

Every search is scripts49/common49.search_corpus(..., battery=False) (families A, C, D, E) or, for the
positive controls, the round-49 PC logic (scripts49/490_pc.py job_E / job_fixed) on texts laid on the
stratum skeleton.  One job = one corpus; results are appended to results49r/work/jobs.jsonl and finished
jobs are skipped on a restart.  `python3 r49r_run.py run` runs everything (4 workers, nice 10);
`python3 r49r_run.py smoke` runs one tiny job of each kind into a scratch file.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import multiprocessing as mp
import pathlib
import random
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "scripts49"))
import common49 as M  # noqa: E402
from lib_r10 import controls as K, transcriptions as T, paths  # noqa: E402
from lib_r10 import fixhash  # noqa: E402

L = paths.ensure_lib10()
WORK = BASE / "results49r" / "work"
JOBS = WORK / "jobs.jsonl"
TIDS = ("zl", "it")
STRATA = (("all", None, None), ("hand=1", "hd", "1"), ("hand=2", "hd", "2"), ("hand=3", "hd", "3"),
          ("currier=A", "cu", "A"), ("currier=B", "cu", "B"))
N_NULL = 200
N_CTRL = 30
NC_NAMES = ("latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted")
PC_LANGS = ("latin_bede", "italian_dante")
PC_LENGTHS = (3, 5, 7)
PW_FRACTIONS = (0.05, 0.25, 0.50, 1.0)          # addendum A
FIXED = [("A_line", "boustro_odd"), ("A_line", "rev_lines"), ("A_line", "rtl"),
         ("C_every_nth", "every5_inv"), ("C_every_nth", "every3"), ("D_column", "col_page")]
WORD_FAMS = ("A_line", "C_every_nth", "D_column", "E_columnar")
_CACHE = {}


def off(s):
    return 7919 * s + 1


def stratum_tokens(tid, sname):
    key = (tid, sname)
    if key not in _CACHE:
        v = [t for t in T.load(tid, "running", "glyph", "split") if t.get("u")]
        _, field, val = next(x for x in STRATA if x[0] == sname)
        _CACHE[key] = v if field is None else [t for t in v if t.get(field) == val]
    return [dict(t) for t in _CACHE[key]]


def lay_rot(name, skeleton_tokens, offset):
    """lib_r10.controls.lay_on_skeleton with the control text rotated by `offset` words first
    (offset 0 gives lay_on_skeleton exactly; round 49 rotated its PC texts by 7919 s + 1)."""
    skel = L.skeleton_of(skeleton_tokens)
    n = sum(nw for p in skel for nw, _ in p["lines"])
    recs = list(K._full_records(name))
    o = offset % len(recs)
    recs = recs[o:] + recs[:o]
    order = L.shuffled_skeleton(skel, K.SKELETON_SEEDS[name])
    toks = L.apply_skeleton([dict(r) for r in recs[:n]], order)
    toks[-1]["nlf"] = True
    return [K._finalize(t, name) for t in toks]


def control_text(name, skeleton_tokens, s):
    if name == "latin_encrypted":
        return K.encrypt(lay_rot("latin_bede", skeleton_tokens, off(s)))[0]
    return lay_rot(name, skeleton_tokens, off(s))


def den_of(tokens):
    return float(L.null_dist(L.next_word_cond_entropy, tokens, "within_page", 30)["null_mean"])


def voy_den(tid, sn, v):
    k = ("den", tid, sn)
    if k not in _CACHE:
        _CACHE[k] = den_of(v)
    return _CACHE[k]


def slim(r):
    out = {"nwce_orig": r["nwce_orig"], "den": r["nwce_null_mean"], "ratio_orig": r["ratio_orig"], "fam": {}}
    for f in WORD_FAMS:
        x = r["families"][f]
        out["fam"][f] = {"gain": x["gain"], "best": x["best"], "best_ratio": x["best_ratio"]}
        if f == "E_columnar":
            out["fam"][f]["best_key"] = x["best_key"]
    return out


def search(tokens, label, seed, den):
    return slim(M.search_corpus(tokens, label, seed, nm={"nwce_null_mean": den}, battery=False))


# ------------------------------------------------------------------ jobs
def strata_of(tid):
    """Addendum A: IT runs the pooled corpus and Hands 1-3 only."""
    return [x[0] for x in STRATA if tid == "zl" or not x[0].startswith("currier")]


def job_list():
    jobs = []
    for tid in TIDS:
        for sn in strata_of(tid):
            jobs.append(("voy", tid, sn))
    for tid in TIDS:
        for sn in strata_of(tid):
            for s in range(N_NULL):
                jobs.append(("shuf", tid, sn, s))
                jobs.append(("timm", tid, sn, s))
            if tid == "zl":
                # addendum A: PC-E length 5 per stratum (Dante here; Bede = power arm f = 1.0),
                # lengths 3 and 7 on the pooled corpus for both languages
                for s in range(N_CTRL):
                    jobs.append(("pcE", tid, sn, "italian_dante", 5, s))
                if sn == "all":
                    for lang in PC_LANGS:
                        for n in (3, 7):
                            for s in range(N_CTRL):
                                jobs.append(("pcE", tid, sn, lang, n, s))
                for lang in PC_LANGS:
                    for s in range(N_CTRL):
                        jobs.append(("pcF", tid, sn, lang, s))
                for f in PW_FRACTIONS:
                    for s in range(N_CTRL):
                        jobs.append(("pw", tid, sn, f, s))
                for name in NC_NAMES:
                    for s in range(N_CTRL if name != "latin_encrypted" else 1):
                        jobs.append(("nc", tid, sn, name, s))
            else:
                for name in NC_NAMES:
                    jobs.append(("nc", tid, sn, name, 0))
    return jobs


def run_job(job):
    t0 = time.time()
    kind, tid, sn = job[0], job[1], job[2]
    v = stratum_tokens(tid, sn)
    rec = {"job": list(job), "n_tokens": len(v)}
    if kind == "voy":
        den = voy_den(tid, sn, v)
        rec["res"] = search(v, "voynich", 4910, den)
        from lib_r10 import nulls as N
        own = N.run_null(L.next_word_cond_entropy, v, "within_page", N_NULL, seed0=1000, direction="less")
        rec["own_nwce"] = own
    elif kind == "shuf":
        s = job[3]
        den = voy_den(tid, sn, v)  # same page contents as the stratum -> same within-page null (round 49)
        tok = L.shuffle_tokens(v, "within_page", 49000 + s)
        rec["res"] = search(tok, "shuffled", 4910 + s, den)
    elif kind == "timm":
        s = job[3]
        tok = K.timm(v, 49100 + s)
        rec["res"] = search(tok, "timm", 4910 + s, den_of(tok))
    elif kind == "nc":
        name, s = job[3], job[4]
        tok = control_text(name, v, s)
        rec["res"] = search(tok, name, 4910 + s, den_of(tok))
    elif kind == "pcE":
        lang, n, s = job[3], job[4], job[5]
        C0 = M.Corpus(lay_rot(lang, v, off(s)))
        key = list(range(n))
        random.Random(f"pc49r|{sn}|{lang}|{n}|{s}").shuffle(key)
        C = M.Corpus(C0.apply(M.inverse(M.columnar_perm(C0, "page", key))))
        r = M.columnar_search(C, 4900 + s)
        rec["res"] = {"key": key, "best": r["best"], "best_key": r["best_key"],
                      "ok": bool(r["best"] == f"page|{n}" and r["best_key"] == key),
                      "nwce_true": C.nwce(M.columnar_perm(C, "page", key)), "nwce_best": r["best_nwce"]}
    elif kind == "pcF":
        lang, s = job[3], job[4]
        C0 = M.Corpus(lay_rot(lang, v, off(s)))
        plain = M.fixed_orders(C0)
        out = []
        for fam, recov in FIXED:
            C = M.Corpus(C0.apply(M.inverse(plain[fam][recov])))
            orders = M.fixed_orders(C)[fam]
            sc = {o: C.nwce(p) for o, p in orders.items()}
            b = min(sc, key=sc.get)
            out.append({"family": fam, "recover": recov, "best": b, "ok": b == recov})
        rec["res"] = out
    elif kind == "pw":
        f, s = job[3], job[4]
        C0 = M.Corpus(lay_rot("latin_bede", v, off(s)))
        rng = fixhash.stable_rng("49r", "pw", sn, f, s)
        key = list(range(5))
        rng.shuffle(key)
        npg = len(C0.pages)
        k = max(1, int(round(f * npg)))
        chosen = rng.sample(range(npg), k)
        inv = M.inverse(M.columnar_perm(C0, "page", key))
        enc = np.arange(C0.n)
        for pi_ in chosen:
            pg = C0.pages[pi_]
            enc[pg] = inv[pg]
        tok = C0.apply(enc)
        rec["res"] = search(tok, "bede_plant", 4910 + s, den_of(tok))
        rec["res"]["n_pages_enc"] = int(k)
        rec["res"]["n_pages"] = int(npg)
        rec["res"]["key"] = key
    rec["seconds"] = round(time.time() - t0, 2)
    return rec


def done_jobs(path):
    if not path.exists():
        return set()
    return {tuple(json.loads(l)["job"]) for l in open(path) if l.strip()}


def run(jobs, path, workers=4):
    path.parent.mkdir(parents=True, exist_ok=True)
    done = done_jobs(path)
    todo = [j for j in jobs if tuple(j) not in done]
    print(len(todo), "jobs to run of", len(jobs), flush=True)
    t0 = time.time()
    with mp.Pool(workers) as pool, open(path, "a") as fh:
        for k, r in enumerate(pool.imap_unordered(run_job, todo, chunksize=1), 1):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            if k % 50 == 0 or k == len(todo):
                print(k, "/", len(todo), r["job"], f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    os.nice(10)
    M.selftest()
    if sys.argv[1] == "smoke":
        js = [("pcE", "zl", "hand=3", "latin_bede", 5, 0), ("pcF", "zl", "hand=3", "italian_dante", 0),
              ("nc", "zl", "hand=3", "latin_encrypted", 1), ("pw", "zl", "hand=3", 0.25, 0)]
        for j in js:
            r = run_job(j)
            print(j, r["seconds"], json.dumps(r["res"])[:300])
    elif sys.argv[1] == "run":
        run(job_list(), JOBS, workers=int(sys.argv[2]) if len(sys.argv) > 2 else 4)
