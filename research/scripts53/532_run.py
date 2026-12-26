#!/usr/bin/env python3
"""Round 53: fingerprints (round-37 M1-M23, round-47 X1-X4, round-53 Y1-Y7) for Voynich halves,
the 9 line-grammar settings, the 2 comparison settings and the EVAL negative controls.

Jobs (kind, name, seed, half, split):
  voy  voynich      0     fit|eval  None|0..19   (Voynich half value; 20 halvings for sd_V)
  sim  <setting>    0..9  fit|eval  None
  sim  <setting>    10    eval      None|0..9    (planted target and its 10 halvings)
  sim  <base>       0..9  full      None         (four bases, full corpus, with 15b distance)
  ctl  <control>    s     eval      None         (Bede, Dante, Timm seed 36, shuffled seeds 0..9)
  python3 scripts53/532_run.py      # resumes
Outputs: results53/fingerprints.jsonl, results53/splits.jsonl
"""
import sys, json, time, pathlib, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common53 as K  # noqa: E402
import sim53 as M  # noqa: E402

C = K.C
L = K.L
R37 = C._load("run37", C.BASE / "scripts37" / "371_run.py")
WORKERS = 10
N_SEEDS, TARGET, N_VSPLIT, N_TSPLIT = 10, 10, 20, 10
FP = K.RES / "fingerprints.jsonl"
SP = K.RES / "splits.jsonl"
CONTROLS = ["latin_bede", "italian_dante", "timm"] + [f"shuffled_{s}" for s in range(N_SEEDS)]


def corpus(kind, name, seed):
    if kind == "voy":
        return K.K.voynich()
    if kind == "sim":
        return M.make(name, seed)
    if kind == "ctl":
        if name.startswith("shuffled_"):
            return K.K.with_par(L.shuffle_tokens(K.K.voynich(), "within_page", 5300 + int(name.split("_")[1])))
        if name in K.SKELETON_CONTROLS:
            return K.on_skeleton(K.K.control(name))
        return K.K.control(name)
    raise ValueError(kind)


def measure(tok, seed, battery):
    return {"fp": R37.clean(C.fingerprint(tok, seed=seed, battery=battery)), "x": K.C47.xmetrics(tok),
            "y": K.ymetrics(tok)}


def work(job):
    t0 = time.time()
    kind, name, seed, half, split = job
    try:
        tok = corpus(kind, name, seed)
        sub = K.subset(tok, half)
        if split is None:
            r = {"job": list(job), **measure(sub, seed, battery=(half == "full"))}
        else:
            a, b = R37.halves(sub, split)
            ma, mb = measure(a, split, False), measure(b, split, False)
            r = {"job": list(job), "A": ma, "B": mb}
        r["sec"] = round(time.time() - t0, 1)
        return json.loads(json.dumps(r, default=float))
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"job": list(job), "error": f"{type(e).__name__}: {e}", "tb": traceback.format_exc()[-1500:]}


def jobs():
    names = [s[0] for s in M.SETTINGS] + M.COMPARE
    full = [("voy", "voynich", 0, h, None) for h in ("fit", "eval")]
    full += [("sim", n, s, h, None) for n in names for s in range(N_SEEDS) for h in ("eval", "fit")]
    full += [("sim", n, TARGET, "eval", None) for n in [s[0] for s in M.SETTINGS]]
    full += [("ctl", c, 0, "eval", None) for c in CONTROLS]
    full += [("sim", n, s, "full", None) for n in ("LG_grille", "LG_gscL", "LG_gsc3", "LG_abbr") for s in range(N_SEEDS)]
    splits = [("voy", "voynich", 0, h, k) for h in ("eval", "fit") for k in range(N_VSPLIT)]
    splits += [("sim", n, TARGET, "eval", k) for n in [s[0] for s in M.SETTINGS] for k in range(N_TSPLIT)]
    return full, splits


def done(path):
    if not path.exists():
        return set()
    return {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}


def main():
    full, splits = jobs()
    M.S.pools(); M.S.skeleton(); M.H._lines(); M.H.opener_dist(); M.load_fit(); K.quire_of_page()
    for path, js in ((FP, full), (SP, splits)):
        d = done(path)
        todo = [j for j in js if tuple(j) not in d]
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
