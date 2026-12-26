#!/usr/bin/env python3
"""Round 37: generate every simulator corpus and compute its fingerprint; also Voynich, the
controls, the within-page-shuffled Voynich, and the split-half corpora for sd_V.

  python3 scripts37/371_run.py            # all jobs, resumes (skips jobs already in the jsonl files)
Outputs: results37/fingerprints.jsonl (full corpora), results37/splits.jsonl (page halves).
"""
import sys, json, time, random, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common37 as C  # noqa: E402
import sim37 as S  # noqa: E402

L = C.L
N_SEEDS = 10
TARGET_SEED = 10
N_SPLITS = 20
SPLIT_SEED0 = 377000
WORKERS = 12
FP = C.RES / "fingerprints.jsonl"
SP = C.RES / "splits.jsonl"


def corpus(kind, name, seed):
    if kind == "sim":
        return S.make(name, seed)
    if kind == "voynich":
        return S.skeleton()
    if kind == "shuffle":
        return L.shuffle_tokens(S.skeleton(), "within_page", 3710 + seed)
    if kind == "control":
        if name == "encrypted_bede":
            return L.substitution_encrypt(L.load_corpus("latin_bede", version=C.VERSION), seed=1)[0]
        return L.load_corpus(name, version=C.VERSION)
    raise ValueError(kind)


def halves(tokens, split):
    rng = random.Random(SPLIT_SEED0 + split)
    pages = sorted({t["pg"] for t in tokens})
    rng.shuffle(pages)
    A = set(pages[: len(pages) // 2])
    return [t for t in tokens if t["pg"] in A], [t for t in tokens if t["pg"] not in A]


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if hasattr(o, "item"):
        return o.item()
    return o


def work(job):
    t0 = time.time()
    kind, name, seed, split = job
    try:
        tok = corpus(kind, name, seed)
        if split is None:
            fp = C.fingerprint(tok, seed=seed, battery=True)
            return {"job": list(job), "fp": clean(fp), "sec": round(time.time() - t0, 1)}
        a, b = halves(tok, split)
        return {"job": list(job), "A": clean(C.fingerprint(a, seed=split, battery=False)),
                "B": clean(C.fingerprint(b, seed=split, battery=False)), "sec": round(time.time() - t0, 1)}
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"job": list(job), "error": f"{type(e).__name__}: {e}", "tb": traceback.format_exc()[-1500:]}


def jobs():
    full = [("voynich", "voynich", 0, None)]
    full += [("control", n, 0, None) for n in ("latin_bede", "italian_dante", "italian_prose", "encrypted_bede")]
    full += [("shuffle", "voynich_shuffled", s, None) for s in range(N_SEEDS)]
    full += [("sim", name, s, None) for _, name, _ in S.SETTINGS for s in range(N_SEEDS + 1)]
    splits = [("voynich", "voynich", 0, k) for k in range(N_SPLITS)]
    splits += [("sim", name, TARGET_SEED, k) for _, name, _ in S.SETTINGS for k in range(N_SPLITS)]
    return full, splits


def done(path):
    if not path.exists():
        return set()
    return {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}


def main():
    full, splits = jobs()
    S.pools()
    S.skeleton()
    for path, js in ((FP, full), (SP, splits)):
        d = done(path)
        todo = [j for j in js if tuple(j) not in d]
        print(path.name, len(todo), "to do,", len(d), "done", flush=True)
        if not todo:
            continue
        ctx = mp.get_context("fork")
        with ctx.Pool(WORKERS) as pool, open(path, "a") as f:
            for i, r in enumerate(pool.imap_unordered(work, todo, chunksize=1)):
                f.write(json.dumps(r) + "\n")
                f.flush()
                if "error" in r:
                    print("ERROR", r["job"], r["error"], r.get("tb", "")[-600:], flush=True)
                elif i % 20 == 0:
                    print(i, r["job"], r["sec"], flush=True)


if __name__ == "__main__":
    main()
