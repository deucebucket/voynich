#!/usr/bin/env python3
"""Round 70r step 2: seeded controls and the planted-continuation power curve (prereg section 2).

C2   model A edge rules on 10 prose texts, 100 seeds (7100+)        masking / recovery
C2b  model B edge rules (overwrite only, 2x rates), 100 seeds (7600+)
C3   closed-line Voynich, 200 seeds (7200+): zl (strata all, hand 1-3, Currier A/B), it, rf, gc pooled
C4   closed-line prose generator + model A rules, 200 seeds (7300+): Bede (zl skeleton), scribal Latin prose
C5   shuffled Voynich within page, 200 seeds (7400+): zl strata as C3
P1   planted continuation on zl, effects 0, .02, .05, .10, .25, .50, 30 seeds (seed0 7500)
Every seed: 18 tests at 1,000 permutations (empirical p), Holm over the 15 stripped tests.
Resumable: finished jobs are appended to results70r/work/seeded.jsonl; --assemble writes results70r/seeded.json.

    nice -n 10 python3 rounds_rerun/R70r/scripts/70r2_seeded_controls.py [--scale ci --out DIR]
"""
import argparse
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common70r as C  # noqa: E402

SCALES = {"full": dict(n_perm=C.N_PERM_SEEDED, c2=100, neg=200, p1=30),
          "ci": dict(n_perm=40, c2=2, neg=2, p1=2)}
EFFECTS = (0.02, 0.05, 0.10, 0.25, 0.50)
VOY_TIDS = ("zl", "it", "rf", "gc")
_ST = {}


def _init():
    _ST["voy"] = {t: C.voynich(t) for t in VOY_TIDS}
    _ST["edges"] = {t: C.edge_sets(t, _ST["voy"][t])[:2] for t in VOY_TIDS}
    zl = _ST["voy"]["zl"]
    _ST["cal"] = C.M.calibrate(zl)
    _ST["prose"] = C.prose_texts()
    _ST["succ"] = C.successor_map(zl)
    _ST["zl_strata"] = [(lab, None if ax == "all" else C.pages_of(zl, ax, v)) for ax, v, lab in C.PRIMARY_STRATA]


def slim(summary):
    out = {}
    for lab, row in summary.items():
        r = {"n_breaks": row["n_breaks"], "any_sig": row["any_sig"]}
        for k, v in row.items():
            if isinstance(v, dict) and "z" in v:
                r[k] = [None if v["z"] is None else round(v["z"], 4), None if v["p"] is None else round(v["p"], 5)]
        r["holm"] = {k: round(p, 5) for k, p in row["holm"].items()}
        out[lab] = r
    return out


def job(a):
    cond, name, seed, n_perm, effect = a
    cal = _ST["cal"]
    pfx_p, mrk_p = C.M.PFX_P, C.M.MRK_P
    strata = None
    if cond == "C2A":
        tok, pfx, mrk = C.M.apply_edge_rules(_ST["prose"][name], cal, seed), pfx_p, mrk_p
    elif cond == "C2B":
        tok, pfx, mrk = C.apply_edge_rules_b(_ST["prose"][name], cal, seed), pfx_p, mrk_p
    elif cond == "C3":
        tok = C.K.with_par(C.M.closed_lines(_ST["voy"][name], seed))
        (pfx, mrk), strata = _ST["edges"][name], (_ST["zl_strata"] if name == "zl" else None)
    elif cond == "C4":
        tok, pfx, mrk = C.M.apply_edge_rules(C.M.closed_prose(_ST["prose"][name], seed), cal, seed), pfx_p, mrk_p
    elif cond == "C5":
        tok = C.K.with_par(C.L.shuffle_tokens(_ST["voy"]["zl"], "within_page", seed))
        (pfx, mrk), strata = _ST["edges"]["zl"], _ST["zl_strata"]
    elif cond == "P1":
        tok = C.plant_continuation(_ST["voy"]["zl"], effect, seed, cal, _ST["succ"])
        pfx, mrk = _ST["edges"]["zl"]
    else:
        raise ValueError(cond)
    s = C.seeded_summary(tok, pfx, mrk, n_perm, seed, strata)
    return {"cond": cond, "name": name, "seed": seed, "effect": effect, "res": slim(s)}


def jobs_for(cfg):
    n = cfg["n_perm"]
    J = []
    for t in C.C2_TEXTS:
        J += [("C2A", t, 7100 + s, n, None) for s in range(cfg["c2"])]
        J += [("C2B", t, 7600 + s, n, None) for s in range(cfg["c2"])]
    for t in VOY_TIDS:
        J += [("C3", t, 7200 + s, n, None) for s in range(cfg["neg"])]
    for t in ("latin_bede", "scribal_latin_prose"):
        J += [("C4", t, 7300 + s, n, None) for s in range(cfg["neg"])]
    J += [("C5", "zl", 7400 + s, n, None) for s in range(cfg["neg"])]
    for e in (0.0,) + EFFECTS:
        J += [("P1", "zl", 7500 + s, n, e) for s in range(cfg["p1"])]
    return J


def key(j):
    return f"{j[0]}|{j[1]}|{j[2]}|{j[4]}"


def assemble(work, out, cfg_name):
    rows = [json.loads(l) for l in open(work)]
    doc = {"round_id": C.ROUND, "prereg": C.PREREG, "scale": cfg_name, "n_perm": SCALES[cfg_name]["n_perm"],
           "pilot": cfg_name != "full"}
    for r in rows:
        if r["cond"] == "P1":
            doc.setdefault("P1", {}).setdefault(str(r["effect"]), {})[str(r["seed"])] = r["res"]
        else:
            doc.setdefault(r["cond"], {}).setdefault(r["name"], {})[str(r["seed"])] = r["res"]
    _init()
    doc["calibration"] = _ST["cal"]
    doc["edge_sets"] = {t: [sorted(p), sorted(m)] for t, (p, m) in _ST["edges"].items()}
    C.jdump(doc, out)
    print("assembled", len(rows), "->", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="full")
    ap.add_argument("--out", default=None)
    ap.add_argument("--assemble", action="store_true")
    a = ap.parse_args()
    if a.scale == "ci" and not a.out:
        raise SystemExit("--out is required for a CI run")
    outdir = pathlib.Path(a.out) if a.out else C.RES
    work = outdir / "work" / "seeded.jsonl"
    work.parent.mkdir(parents=True, exist_ok=True)
    if a.assemble:
        assemble(work, outdir / "seeded.json", a.scale)
        return
    done = set()
    if work.exists():
        done = {f"{r['cond']}|{r['name']}|{r['seed']}|{r['effect']}" for r in map(json.loads, open(work))}
    J = [j for j in jobs_for(SCALES[a.scale]) if key(j) not in done]
    print(len(J), "jobs to run,", len(done), "done", flush=True)
    t0 = time.time()
    with mp.Pool(4, initializer=_init) as pool, open(work, "a") as f:
        for k, r in enumerate(pool.imap_unordered(job, J, chunksize=2)):
            f.write(json.dumps(r) + "\n")
            f.flush()
            if k % 50 == 0:
                print(k, len(J), r["cond"], r["name"], r["seed"], f"[{time.time() - t0:.0f}s]", flush=True)
    assemble(work, outdir / "seeded.json", a.scale)


if __name__ == "__main__":
    main()
