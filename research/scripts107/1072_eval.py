#!/usr/bin/env python3
"""Round 107 step 2 (prereg 'EVAL scoring', 'Positive control', 'Controls'; addendum A arms and page bootstrap).
usage: 1072_eval.py <worker> <n_workers>
Jobs (name, seed) on EVAL pages; appends results107/eval_runs.jsonl (resumable: jobs already present are
skipped).  Tuned setting = lowest objective in results107/tune_<fam>.jsonl; '<fam>_alt' = best of the
other E1 arm."""
import sys, json, time, random, pathlib, functools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib107 as X

EVAL_SEEDS = list(range(107100, 107130))
HELD = list(range(107200, 107210))
FAMS = ["R1", "R2", "R2cf", "R3"]
N_BOOT = 100


@functools.lru_cache(None)
def tune_rows(fam):
    rows = [json.loads(l) for l in open(X.RES / f"tune_{fam}.jsonl")]
    assert len(rows) == 64, (fam, len(rows))
    return rows


def tuned(fam, alt=False):
    rows = tune_rows(fam)
    best = min(rows, key=lambda r: r["obj"])
    if alt:
        best = min((r for r in rows if r["par"]["e1"] != best["par"]["e1"]), key=lambda r: r["obj"])
    return dict(best["par"])


def jobs():
    J = []
    for fam in FAMS:
        J += [(fam, s) for s in EVAL_SEEDS + HELD]
    for n in ("N1", "N2", "N1_SET", "N2_SET"):
        J += [(n, s) for s in EVAL_SEEDS]
    J += [("N1", s) for s in HELD]
    J += [("shuffled", s) for s in range(30)]
    J += [(c, 0) for c in ("latin_bede", "italian_dante", "encrypted_bede", "timm")]
    for fam in FAMS:
        J += [(f"{fam}_alt", s) for s in EVAL_SEEDS]
    J += [("R1d", s) for s in EVAL_SEEDS] + [("R2w", s) for s in EVAL_SEEDS]
    for fam in ("R2", "R2cf", "R3"):
        J += [(f"{fam}_pliny", s) for s in EVAL_SEEDS[:10]]
    for fam in FAMS:
        J += [(f"boot_{fam}", b) for b in range(N_BOOT)]
    return J


@functools.lru_cache(None)
def base_text(fam):
    return X.GEN[fam](tuned(fam), EVAL_SEEDS[0], "eval")


def resample(run, lab, seed):
    """Page bootstrap: EVAL pages drawn with replacement; duplicated pages get new page / line ids."""
    rng = random.Random(seed)
    pages = sorted({t["pg"] for t in run})
    byp = {p: [t for t in run if t["pg"] == p] for p in pages}
    lbp = {p: [t for t in lab if t["pg"] == p] for p in pages}
    R, Lb = [], []
    for k in range(len(pages)):
        p = rng.choice(pages)
        tag = f"#{k}"
        for t in byp[p]:
            R.append(dict(t, pg=t["pg"] + tag, ln=t["ln"] + tag, par=(t.get("par") or t["pg"]) + tag))
        for t in lbp[p]:
            Lb.append(dict(t, pg=t["pg"] + tag, ln=t["ln"] + tag))
    return R, Lb


def run(name, seed):
    if name in FAMS:
        return X.GEN[name](tuned(name), seed, "eval")
    if name.endswith("_alt"):
        fam = name[:-4]
        return X.GEN[fam](tuned(fam, alt=True), seed, "eval")
    if name == "R1d":
        return X.gen_R1(dict(tuned("R1"), directed=True), seed, "eval")
    if name == "R2w":
        return X.gen_R2(tuned("R2"), seed, "eval", mode="word")
    if name.endswith("_pliny"):
        fam = name[:-6]
        return X.GEN[fam](tuned(fam), seed, "eval", src="pliny")
    if name.startswith("boot_"):
        r, l = base_text(name[5:])
        return resample(r, l, 107700 + seed)
    if name in ("N1", "N2"):
        return X.gen_N(name, seed, "eval", "SPELL")
    if name in ("N1_SET", "N2_SET"):
        return X.gen_N(name[:2], seed, "eval", "SET")
    return X.control(name, seed, "eval")


def main():
    w, nw = int(sys.argv[1]), int(sys.argv[2])
    path = X.RES / "eval_runs.jsonl"
    done = set()
    if path.exists():
        for l in open(path):
            d = json.loads(l)
            done.add((d["name"], d["seed"]))
    log = open(X.RES / f"run1072_w{w}_log.txt", "a")
    t0 = time.time()
    for i, (name, seed) in enumerate(jobs()):
        if i % nw != w or (name, seed) in done:
            continue
        r, l = run(name, seed)
        m = X.battery(r, l)
        with open(path, "a") as f:
            f.write(json.dumps({"name": name, "seed": seed, "m": m}) + "\n")
        print(f"{i} {name} {seed} {time.time() - t0:.0f}s", file=log, flush=True)


if __name__ == "__main__":
    main()
