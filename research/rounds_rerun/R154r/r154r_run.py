#!/usr/bin/env python3
"""Reruns 154r / 157ar runner (prereg rounds_rerun/R154r/PREREG154R_157AR_DETERMINISTIC_FACETS.md, issue #684).

scripts154 / scripts157 are imported unchanged; `_balanced_facet_keys` is replaced on the imported module object by
the deterministic copy (rounds_rerun/r154_r157a/facet_keys_fixed.py).  Jobs return raw batteries and slot_balance
records; distances and verdicts are computed by assemble154r.py with the original evaluation functions.

Stages (4 workers, nice 10, results appended to results154r/work/<stage>.jsonl, skipped on restart):
  det     the same job in two processes with PYTHONHASHSEED 0 and 1 (must be identical before anything else)
  a       per split: gates, FIT grids (154: 6, 157: 8), flat bag (30 draws)
  lock    FIT-only locked configurations per split -> results154r/work/locks.json
  b       per split: arms x 30 seeds, full-book R121 (5 seeds), facet-salt robustness (S0)
Usage: python3 r154r_run.py det|a|lock|b|all [workers]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import collections
import hashlib
import importlib
import json
import multiprocessing as mp
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
for p in (BASE, BASE / "scripts154", BASE / "scripts157", BASE / "scripts168", BASE / "rounds_rerun" / "r154_r157a"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import facet_keys_fixed as FK  # noqa: E402
from lib_r10 import leafturn as LT  # noqa: E402
from lib_r10.fixhash import stable_bit  # noqa: E402

M4 = importlib.import_module("1541_m4_lexicalized_barcode")
FK.patch(M4)
M5 = importlib.import_module("1571_m5_open_stem_barcode")
import common168 as C168  # noqa: E402

L107, R119, R150 = M4.L107, M4.R119, M4.R150
WORK = BASE / "results154r" / "work"
SEED = 11901
SPLITS = {0: ("r119", 11901), 1: ("r168", 154001), 2: ("r168", 154002)}
N_SEEDS = 30
N_BAG = 30
N_FULL = 5
SALTS = (1, 2, 3, 4)
N_SALT_SEEDS = 10
ARMS154 = ("M4a_morph_3slot", "M4b_plus_lexicalization", "M4c_plus_phrase_order")
ARMS157 = ("M5a_medial_order", "M5b_plus_open_stem", "M5c_plus_register")
GRID154 = (
    (0.60, 0.16, 1.0, 0.07, 0.075, 0.65, 0.14),
    (0.65, 0.14, 1.1, 0.09, 0.075, 0.72, 0.14),
    (0.55, 0.12, 0.9, 0.11, 0.070, 0.70, 0.12),
    (0.62, 0.12, 1.2, 0.08, 0.075, 0.76, 0.12),
    (0.58, 0.15, 1.0, 0.06, 0.080, 0.68, 0.16),
    (0.68, 0.13, 1.1, 0.10, 0.070, 0.74, 0.14),
)
_ST = {"split": None, "salt": 0}


# ------------------------------------------------------------------ state
def split_side(k):
    kind, seed = SPLITS[k]
    if kind == "r119":
        side, nf, ne = R119.build_equal_token_bifolium_split(seed=seed)
    else:
        side, nf, ne, _ = C168.build_random_stratified_split(L107, seed)
    return side, nf, ne


def use_split(k):
    if _ST["split"] != k:
        side, nf, ne = split_side(k)
        R119.install_split(side)
        _ST["T4"] = M4.build_fit_m4_tables()
        _ST["T5"] = M5.build_fit_m5_tables()
        _ST["split"] = k
        _ST["n"] = (nf, ne)


def use_salt(j):
    if j == 0:
        M4._balanced_facet_keys = FK._balanced_facet_keys
    else:
        def keys(tup, _j=j):
            hum, org, sym, prep, _ = tup
            s = f"salt{_j}"
            return f"{hum}_{stable_bit(s, sym)}", f"{org}_{stable_bit(s, hum)}", f"{prep}_{stable_bit(s, org)}"
        M4._balanced_facet_keys = keys
    _ST["salt"] = j


def bat26(bat):
    return {m: (float(v) if isinstance(v, (int, float)) else None) for m, v in bat.items()}


def text_digest(run):
    return hashlib.sha1(json.dumps([t["u"] for t in run]).encode()).hexdigest()


# ------------------------------------------------------------------ arm configurations (as in the originals)
def kw154(arm, lock):
    b, tw, lp, col, cp, sf, ls = lock
    if arm == "M4a_morph_3slot":
        return dict(use_lexicalization=False, use_phrase_order=False, use_r121_leaf_turn=True, beta_inner=b, p_twin=tw,
                    lam_phrase=0.0, p_colloc=0.0, copy_p=cp, set_frac=0.45, p_lab_share=0.35)
    if arm == "M4b_plus_lexicalization":
        return dict(use_lexicalization=True, use_phrase_order=False, use_r121_leaf_turn=True, beta_inner=b, p_twin=tw,
                    lam_phrase=0.0, p_colloc=0.0, copy_p=cp, set_frac=0.45, p_lab_share=0.35)
    return dict(use_lexicalization=True, use_phrase_order=True, use_r121_leaf_turn=True, beta_inner=b, p_twin=tw,
                lam_phrase=lp, p_colloc=col, copy_p=cp, set_frac=sf, p_lab_share=ls)


def kw157(arm, best):
    base = dict(M5.R154_LOCK)
    lock = dict(base, **best)
    if arm == "M5a_medial_order":
        kw = dict(medial_order=True, open_stem=False, register=False, **base)
        kw["lam_phrase"] = best["lam_phrase"]
    elif arm == "M5b_plus_open_stem":
        kw = dict(medial_order=True, open_stem=True, register=False, **base, theta=best["theta"], d=best["d"],
                  p_open=best["p_open"])
        kw["lam_phrase"] = best["lam_phrase"]
    else:
        kw = dict(medial_order=True, open_stem=True, register=True, **{k: v for k, v in lock.items() if k != "set_frac"})
    return kw


def gen154(seed, half, kw):
    d, l, p, _ = _ST["T4"]
    return M4.gen_m4_barcode(seed, half, d, l, p, **kw)


def gen157(seed, half, kw):
    return M5.gen_m5(seed, half, _ST["T5"], **kw)


def page_order():
    order = []
    for t in L107.voynich():
        if t["pg"] not in order:
            order.append(t["pg"])
    return order


def full_book(fit_run, eval_run, n_perm, seed):
    byp = collections.defaultdict(list)
    for t in fit_run + eval_run:
        byp[t["pg"]].append(t)
    whole = [t for p in page_order() for t in byp[p]]
    return {"original": LT.original(whole, n_perm=n_perm, seed=seed),
            "fixed": {k: v for k, v in LT.eval_r121_leaf_turn(whole, n_perm=n_perm, seed=seed).items()
                      if not k.startswith("_null")}}


# ------------------------------------------------------------------ jobs
def job(j):
    kind = j[0]
    k = j[1] if kind != "salt" else 0
    use_split(k)
    use_salt(j[2] if kind == "salt" else 0)
    if kind == "gates":
        fr, fl = L107.half("fit")
        er, el = L107.half("eval")
        out = {"n_fit_eval": _ST["n"], "n_params_m4": _ST["T4"][3], "n_params_m5": _ST["T5"][-1],
               "fit_bat": bat26(L107.battery(fr, fl)), "eval_bat": bat26(L107.battery(er, el))}
        sc, _ = gen154(15401, "fit", dict(use_r121_leaf_turn=True))
        su, _ = gen154(15402, "fit", dict(use_r121_leaf_turn=False))
        out["m4_r121"] = {"pc": {"original": LT.original(sc, 300, 1541), "fixed": slim(LT.eval_r121_leaf_turn(sc, 300, 1541))},
                          "nc": {"original": LT.original(su, 300, 1542), "fixed": slim(LT.eval_r121_leaf_turn(su, 300, 1542))}}
        out["m4_jaccard"] = {"j_fit": M4.type_jaccard(sc, fr), "j_eval": M4.type_jaccard(sc, er)}
        kg = dict(M5.R154_LOCK, **M5.GATE_CFG)
        kg.pop("set_frac")
        c5, _ = gen157(15701, "fit", dict(open_stem=True, register=True, use_r121_leaf_turn=True, **kg))
        u5, _ = gen157(15702, "fit", dict(open_stem=True, register=True, use_r121_leaf_turn=False, **kg))
        out["m5_r121"] = {"pc": {"original": LT.original(c5, 300, 1571), "fixed": slim(LT.eval_r121_leaf_turn(c5, 300, 1571))},
                          "nc": {"original": LT.original(u5, 300, 1572), "fixed": slim(LT.eval_r121_leaf_turn(u5, 300, 1572))}}
        out["m5_jaccard"] = {"j_fit": M4.type_jaccard(c5, fr), "j_eval": M4.type_jaccard(c5, er)}
        return out
    if kind == "grid154":
        b, tw, lp, col, cp, sf, ls = GRID154[j[2]]
        rr, ll = gen154(15499, "fit", dict(use_lexicalization=True, use_phrase_order=True, use_r121_leaf_turn=True,
                                           beta_inner=b, p_twin=tw, lam_phrase=lp, p_colloc=col, copy_p=cp,
                                           set_frac=sf, p_lab_share=ls))
        return {"bat": bat26(L107.battery(rr, ll))}
    if kind == "grid157":
        g = M5.GRID[j[2]]
        kw = dict(M5.R154_LOCK, **g)
        kw.pop("set_frac")
        rr, ll = gen157(15799, "fit", dict(open_stem=True, register=True, **kw))
        return {"bat": bat26(L107.battery(rr, ll))}
    if kind == "bag":
        r, l = M4.gen_flat_fit_unigram_bag(15703 + j[2], "fit")
        return {"bat": bat26(L107.battery(r, l)), "cb": R150.eval_r144_r145_r148(r, seed=1573)}
    locks = json.loads((WORK / "locks.json").read_text())[str(k)]
    if kind in ("arm154", "arm157", "salt"):
        arm, s = j[2], j[3]
        if kind == "salt":
            arm, s = j[3], j[4]
        if arm in ARMS154:
            rr, ll = gen154(SEED + 6000 + s * 13, "eval", kw154(arm, locks["154"]))
            ms = 1545
        else:
            rr, ll = gen157(SEED + 7000 + s * 13, "eval", kw157(arm, locks["157"]))
            ms = 1575
        out = {"bat": bat26(L107.battery(rr, ll)), "cb": R150.eval_r144_r145_r148(rr, seed=ms),
               "herbal_ab": R119.herbal_currier_ab_separability(rr), "digest": text_digest(rr)}
        return out
    if kind == "full":
        model, s = j[2], j[3]
        if model == "M4c":
            kw = kw154("M4c_plus_phrase_order", locks["154"])
            f, _ = gen154(SEED + 6900 + 2 * s, "fit", kw)
            e, _ = gen154(SEED + 6901 + 2 * s, "eval", kw)
            return full_book(f, e, 500, 1547)
        kw = kw157("M5c_plus_register", locks["157"])
        f, _ = gen157(SEED + 7900 + 2 * s, "fit", kw)
        e, _ = gen157(SEED + 7901 + 2 * s, "eval", kw)
        return full_book(f, e, 500, 1577)
    raise KeyError(kind)


def slim(r):
    return {k: v for k, v in r.items() if not k.startswith("_null")}


def jobs_a():
    out = []
    for k in SPLITS:
        out.append(("gates", k))
        out += [("grid154", k, i) for i in range(len(GRID154))]
        out += [("grid157", k, i) for i in range(len(M5.GRID))]
        out += [("bag", k, i) for i in range(N_BAG)]
    return out


def jobs_b():
    out = []
    for k in SPLITS:
        out += [("arm154", k, a, s) for s in range(N_SEEDS) for a in ARMS154]
        out += [("arm157", k, a, s) for s in range(N_SEEDS) for a in ARMS157]
        out += [("full", k, m, s) for m in ("M4c", "M5c") for s in range(N_FULL)]
    out += [("salt", 0, j, a, s) for j in SALTS for a in ("M4b_plus_lexicalization", "M4c_plus_phrase_order",
                                                            "M5c_plus_register") for s in range(N_SALT_SEEDS)]
    return out


def lock():
    rows = load("a")
    locks = {}
    for k in SPLITS:
        fit_bat = rows[("gates", k)]["fit_bat"]
        sd = R119_SD()
        d154 = [R119.eval_against_target(rows[("grid154", k, i)]["bat"], fit_bat, sd)["D"] for i in range(len(GRID154))]
        d157 = [R119.eval_against_target(rows[("grid157", k, i)]["bat"], fit_bat, sd)["D"] for i in range(len(M5.GRID))]
        i4 = min(range(len(d154)), key=lambda i: d154[i])       # first minimum, as the originals' strict '<'
        i5 = min(range(len(d157)), key=lambda i: d157[i])
        locks[str(k)] = {"154": list(GRID154[i4]), "157": dict(M5.GRID[i5]), "D_fit_154": d154, "D_fit_157": d157}
    (WORK / "locks.json").write_text(json.dumps(locks, indent=1))
    print(json.dumps({k: (v["154"], v["157"]) for k, v in locks.items()}))


def R119_SD():
    return json.loads((BASE / "results119" / "r107v2_wave3_ac.json").read_text())["split_design"]["sd_half"]


def load(stage):
    out = {}
    path = WORK / f"{stage}.jsonl"
    if path.exists():
        for line in open(path):
            if line.strip():
                r = json.loads(line)
                out[tuple(r["job"])] = r["res"]
    return out


def _run_one(j):
    t0 = time.time()
    return {"job": list(j), "res": job(j), "sec": round(time.time() - t0, 1)}


def run_stage(name, jobs, workers):
    path = WORK / f"{name}.jsonl"
    done = set(load(name))
    todo = [j for j in jobs if tuple(j) not in done]
    print(name, len(todo), "of", len(jobs), "jobs", flush=True)
    t0 = time.time()
    with mp.Pool(workers) as pool, open(path, "a") as fh:
        for i, r in enumerate(pool.imap(_run_one, todo, chunksize=1), 1):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            if i % 10 == 0 or i == len(todo):
                print(name, i, "/", len(todo), f"{time.time() - t0:.0f}s", flush=True)


def det_check():
    """Run one M4c and one M5c generation + battery + slot_balance in two processes with different hash seeds."""
    code = ("import sys,json; sys.argv=['x']; sys.path.insert(0, %r); import r154r_run as R; R.use_split(0);"
            "kw=R.kw154('M4c_plus_phrase_order', R.GRID154[3]); rr,ll=R.gen154(R.SEED+6000,'eval',kw);"
            "best=dict(R.M5.GRID[3]); r5,l5=R.gen157(R.SEED+7000,'eval',R.kw157('M5c_plus_register',best));"
            "print('DET', json.dumps([R.text_digest(rr), R.text_digest(r5),"
            " R.L107.battery(rr,ll)['h2'], R.R150.eval_r144_r145_r148(rr, seed=1545)['slot_balance']]))") % str(HERE)
    outs = {}
    for hs in ("0", "1"):
        env = dict(os.environ, PYTHONHASHSEED=hs)
        p = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, cwd=str(HERE))
        line = [x for x in p.stdout.splitlines() if x.startswith("DET ")]
        outs[hs] = json.loads(line[-1][4:]) if line else {"error": p.stderr[-2000:]}
    res = {"pythonhashseed_0": outs["0"], "pythonhashseed_1": outs["1"], "identical": outs["0"] == outs["1"]}
    (WORK / "determinism.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
    if not res["identical"]:
        raise SystemExit("determinism check failed")


if __name__ == "__main__":
    os.nice(10)
    WORK.mkdir(parents=True, exist_ok=True)
    stage = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    if stage in ("det", "all"):
        det_check()
    if stage in ("a", "all"):
        run_stage("a", jobs_a(), workers)
    if stage in ("lock", "all"):
        lock()
    if stage in ("b", "all"):
        run_stage("b", jobs_b(), workers)
