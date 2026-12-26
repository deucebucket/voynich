#!/usr/bin/env python3
"""Round 74 Part A (prereg scripts74/PREREG74_BOUNDARY_CORES_CARVING.md): one-glyph boundary F1
across every contender simulator, language controls, Voynich halves; planted terminal-class positive
control; glyph-shuffle null (30 seeds).

Simulator output is generated one round per subprocess (sim54 replaces sim37's pools in the shared
module object, so rounds must not share a process) and cached in results74/cache/.
Out: results74/partA.json
"""
import sys, json, time, subprocess, pathlib
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common74 as K  # noqa: E402

SEEDS = [0, 1, 2]
ROUNDS = ["37", "47", "53", "54", "58"]
PLANT_P = [1.0, 0.85, 0.5]
PLANT_SEEDS = list(range(7501, 7531))


def gen_round(r):
    code = (f"import sys; sys.path.insert(0, {str(HERE)!r}); import common74 as K\n"
            f"bad = []\n"
            f"for n in K.sim_settings({r!r}):\n"
            f"    for s in {SEEDS!r}:\n"
            f"        try: K.sim_words({r!r}, n, s)\n"
            f"        except Exception as e: bad.append((n, s, repr(e)))\n"
            f"print('GENFAIL', bad)\n")
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    return r, p.stdout[-2000:], p.stderr[-2000:]


def job_sim(args):
    r, name = args
    fam = K.sim_family(r, name)
    rows = {}
    for s in SEEDS:
        f = K.CACHE / f"sim_{r}_{name}_{s}.json"
        if not f.exists():
            continue
        w = json.load(open(f))
        rows[s] = K.f1_with_null(w) if s == 0 else K.f1_summary(w)
    return f"{r}:{name}", {"round": r, "name": name, "family": fam,
                           "line_grammar_grille": (r, name) in K.LINE_GRAMMAR_GRILLE, "seeds": rows}


def job_corpus(args):
    name, words = args
    return name, K.f1_with_null(words)


def job_plant(p):
    C = K.c44()
    vals = [K.f1_summary(K.plant_terminal(C["latin_bede"], p, s))["f1"] for s in PLANT_SEEDS]
    import numpy as np
    return p, {"mean": float(np.mean(vals)), "sd": float(np.std(vals, ddof=1)), "min": float(min(vals)),
               "max": float(max(vals)), "n_seeds": len(vals)}


def main():
    t0 = time.time()
    log = []
    with Pool(3) as pool:
        for r, out, err in pool.imap_unordered(gen_round, ROUNDS):
            log.append({"round": r, "stdout": out, "stderr_tail": err[-500:]})
            print("generated", r, out.strip()[-300:], flush=True)
    C = K.c44()
    check = K.check_fast({n: C[n] for n in ["voynich", "latin_bede", "italian_dante"]})
    corpora = {"voynich": C["voynich"]}
    corpora.update(K.voynich_halves())
    lang44 = ["latin_bede", "italian_dante", "hebrew", "arabic", "greek", "german", "turkish", "nahuatl",
              "quechua", "chinese_pinyin", "enc_latin", "timm", "noise", "voynich_shuffled"]
    for n in lang44:
        corpora[n] = C[n]
    pool_c, flags = K.pool_corpora()
    for n, w in pool_c.items():
        corpora["pool:" + n] = w
    sims = [(r, n) for r in ROUNDS for n in K.sim_settings(r)]
    res = {"fast_check": check, "pool_flags": flags, "gen_log": log, "corpora": {}, "sims": {}, "planted": {}}
    with Pool(3) as pool:
        for name, row in pool.imap_unordered(job_corpus, list(corpora.items())):
            res["corpora"][name] = row
            print("corpus", name, round(row["f1"], 3), round(row["null"]["z"], 1), flush=True)
        for key, row in pool.imap_unordered(job_sim, sims):
            res["sims"][key] = row
            print("sim", key, {s: round(v["f1"], 3) for s, v in row["seeds"].items()}, flush=True)
        for p, row in pool.imap_unordered(job_plant, PLANT_P):
            res["planted"][str(p)] = row
            print("planted", p, row, flush=True)
    res["elapsed_s"] = time.time() - t0
    K.jdump(res, K.RES / "partA.json")


if __name__ == "__main__":
    main()
