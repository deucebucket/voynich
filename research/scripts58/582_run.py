#!/usr/bin/env python3
"""Round 58: fingerprints (M1-M23, X1-X4, Y1-Y7; round-54 measure()) for the 25 round-58 settings,
the Voynich halves (reproducibility of round 54) and the EVAL negative controls.

Jobs (kind, name, seed, half, split):
  voy  voynich      0      fit|eval  None|0..19
  sim  <setting>    0..29  fit|eval  None
  sim  <setting>    30     eval      None|0..9    (planted target and its 10 halvings)
  ctl  <control>    0      eval      None         (Bede, Dante, Timm, shuffled 0..29; round-53 code)
SEL_seq jobs are added only once results58/fit.json holds the FIT selection.
  python3 scripts58/582_run.py      # resumes
Outputs: results58/fingerprints.jsonl, results58/splits.jsonl
"""
import sys, json, time, pathlib, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common58 as K  # noqa: E402
import sim58 as M  # noqa: E402

C = K.C
K53 = K.K53
R54 = C._load("run54", K.BASE / "scripts54" / "542_run.py")
R53 = R54.R53
R37 = R54.R37
WORKERS = 12
N_SEEDS, TARGET, N_VSPLIT, N_TSPLIT = 30, 30, 20, 10
FP = K.RES / "fingerprints.jsonl"
SP = K.RES / "splits.jsonl"
CONTROLS = ["latin_bede", "italian_dante", "timm"] + [f"shuffled_{s}" for s in range(N_SEEDS)]


def corpus(kind, name, seed):
    if kind == "sim":
        return M.make(name, seed)
    return R53.corpus(kind, name, seed)


def work(job):
    t0 = time.time()
    kind, name, seed, half, split = job
    try:
        tok = corpus(kind, name, seed)
        sub = K53.subset(tok, half)
        if split is None:
            r = {"job": list(job), **R54.measure(sub, seed, battery=False)}
        else:
            a, b = R37.halves(sub, split)
            r = {"job": list(job), "A": R54.measure(a, split, False), "B": R54.measure(b, split, False)}
        r["sec"] = round(time.time() - t0, 1)
        return json.loads(json.dumps(r, default=float))
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"job": list(job), "error": f"{type(e).__name__}: {e}", "tb": traceback.format_exc()[-1500:]}


def jobs():
    fit = M.load_fit()
    names = [n for n in M.NAMES if n != "SEL_seq" or fit.get("sel")]
    full = [("voy", "voynich", 0, h, None) for h in ("fit", "eval")]
    # FIT halves of the candidates first (selection), then the rest
    full += [("sim", n, s, "fit", None) for n in names for s in range(N_SEEDS)]
    full += [("sim", n, s, "eval", None) for n in names for s in range(N_SEEDS)]
    full += [("sim", n, TARGET, "eval", None) for n in names]
    full += [("ctl", c, 0, "eval", None) for c in CONTROLS]
    splits = [("voy", "voynich", 0, h, k) for h in ("eval", "fit") for k in range(N_VSPLIT)]
    splits += [("sim", n, TARGET, "eval", k) for n in names for k in range(N_TSPLIT)]
    return full, splits


def done(path):
    if not path.exists():
        return set()
    return {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}


def main():
    full, splits = jobs()
    M.S.skeleton(); M.H._lines(); M.H.opener_dist(); M.load_fit(); M.M54.load_fit(); K53.quire_of_page()
    for path, js in ((FP, full), (SP, splits)):
        d = done(path)
        todo = [j for j in js if tuple(j) not in d]
        print(path.name, len(todo), "to do,", len(d), "done", flush=True)
        if not todo:
            continue
        with mp.get_context("fork").Pool(WORKERS) as pool, open(path, "a") as f:
            for i, r in enumerate(pool.imap(work, todo, chunksize=1)):
                f.write(json.dumps(r) + "\n")
                f.flush()
                if "error" in r:
                    print("ERROR", r["job"], r["error"], r.get("tb", "")[-600:], flush=True)
                elif i % 25 == 0:
                    print(i, r["job"], r["sec"], flush=True)


if __name__ == "__main__":
    main()
