#!/usr/bin/env python3
"""Round 54: fingerprints (round-37 M1-M23, round-47 X1-X4, round-53 Y1-Y7) for the 9 round-54
settings, the Voynich halves (reproducibility of round 53) and the EVAL negative controls.

Jobs (kind, name, seed, half, split):
  voy  voynich      0     fit|eval  None|0..19
  sim  <setting>    0..9  fit|eval  None
  sim  <setting>    10    eval      None|0..9    (planted target and its 10 halvings)
  sim  <G54 source> 0..9  full      None         (seven word sources, full corpus, 15b distance)
  ctl  <control>    0     eval      None         (Bede, Dante, Timm, shuffled 0..9; round-53 code)
Comparison rows LG_grille and grille_cell_EO are read from results53/fingerprints.jsonl.
  python3 scripts54/542_run.py      # resumes
Outputs: results54/fingerprints.jsonl, results54/splits.jsonl
"""
import sys, json, time, pathlib, collections, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common54 as K  # noqa: E402
import sim54 as M  # noqa: E402

K53 = K.K53
C = K.C
L = K.L
R37 = C._load("run37", C.BASE / "scripts37" / "371_run.py")
R53 = C._load("run53", C.BASE / "scripts53" / "532_run.py")
WORKERS = 14
N_SEEDS, TARGET, N_VSPLIT, N_TSPLIT = 10, 10, 20, 10
FP = K.RES / "fingerprints.jsonl"
SP = K.RES / "splits.jsonl"
CONTROLS = R53.CONTROLS


def corpus(kind, name, seed):
    if kind == "sim":
        return M.make(name, seed)
    return R53.corpus(kind, name, seed)


def les_diag(tok):
    """Diagnostic: m/g line-end share on eligible lines of cells with their own FIT LES map
    (cell or section level) vs fallback cells (Currier or global)."""
    lev = M.load_fit()[0]["les"]["level"]
    n, g = collections.Counter(), collections.Counter()
    for r in C47rows(tok):
        tl = tok[r["idx"][-1]]
        l = lev.get(f"{tl.get('se')}|{tl.get('cu')}", ["global"])[0]
        grp = "own" if l in ("cell", "se") else "fallback"
        n[grp] += 1
        g[grp] += r["cls"] == "G"
    return {f"x2_{k}": (g[k] / n[k] if n[k] else float("nan")) for k in ("own", "fallback")} | \
           {f"n_{k}": n[k] for k in ("own", "fallback")}


def C47rows(tok):
    return [r for r in K.C47.line_table(tok) if r["eligible"]]


def measure(tok, seed, battery):
    return {"fp": R37.clean(C.fingerprint(tok, seed=seed, battery=battery)), "x": K.C47.xmetrics(tok),
            "y": K53.ymetrics(tok), "d": les_diag(tok)}


def work(job):
    t0 = time.time()
    kind, name, seed, half, split = job
    try:
        tok = corpus(kind, name, seed)
        sub = K53.subset(tok, half)
        if split is None:
            r = {"job": list(job), **measure(sub, seed, battery=(half == "full"))}
        else:
            a, b = R37.halves(sub, split)
            r = {"job": list(job), "A": measure(a, split, False), "B": measure(b, split, False)}
        r["sec"] = round(time.time() - t0, 1)
        return json.loads(json.dumps(r, default=float))
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"job": list(job), "error": f"{type(e).__name__}: {e}", "tb": traceback.format_exc()[-1500:]}


def jobs():
    names = [s[0] for s in M.SETTINGS]
    full = [("voy", "voynich", 0, h, None) for h in ("fit", "eval")]
    full += [("sim", n, s, h, None) for n in names for s in range(N_SEEDS) for h in ("eval", "fit")]
    full += [("sim", n, TARGET, "eval", None) for n in names]
    full += [("ctl", c, 0, "eval", None) for c in CONTROLS]
    full += [("sim", n, s, "full", None) for n in M.G54 for s in range(N_SEEDS)]
    splits = [("voy", "voynich", 0, h, k) for h in ("eval", "fit") for k in range(N_VSPLIT)]
    splits += [("sim", n, TARGET, "eval", k) for n in names for k in range(N_TSPLIT)]
    return full, splits


def done(path):
    if not path.exists():
        return set()
    return {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}


def main():
    full, splits = jobs()
    M.S.skeleton(); M.H._lines(); M.H.opener_dist(); M.load_fit(); K53.quire_of_page()
    for path, js in ((FP, full), (SP, splits)):
        d = done(path)
        todo = [j for j in js if tuple(j) not in d]
        # slow full-corpus jobs first
        todo.sort(key=lambda j: j[3] != "full")
        print(path.name, len(todo), "to do,", len(d), "done", flush=True)
        if not todo:
            continue
        with mp.get_context("fork").Pool(WORKERS) as pool, open(path, "a") as f:
            for i, r in enumerate(pool.imap_unordered(work, todo, chunksize=1)):
                f.write(json.dumps(r) + "\n")
                f.flush()
                if "error" in r:
                    print("ERROR", r["job"], r["error"], r.get("tb", "")[-600:], flush=True)
                elif i % 10 == 0:
                    print(i, r["job"], r["sec"], flush=True)


if __name__ == "__main__":
    main()
