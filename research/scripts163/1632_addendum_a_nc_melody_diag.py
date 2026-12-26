#!/usr/bin/env python3
"""Round 163 Addendum A diagnostic (controls only, no Voynich values): why NC-SHUF-MELODY fired on VOLP_SYL.

NC-SHUF-MELODY as preregistered pools the notes of a block and re-deals them into tokens of the SAME lengths IN PLACE,
so the in-place sequence of token lengths (runs of one-note syllables in syllabic chant, runs of long melismas) is kept.
The R50 M3b null (within-page word shuffle) destroys that length clustering, so M3b can fire on length clustering
alone.  This script scores, on the same 30 blocks and seeds:
  A  prereg variant: notes re-dealt, token lengths kept in place
  B  corrected variant: notes re-dealt AND the token-length sequence permuted within page (exchangeable with the null)
  C  length-only probe: every token replaced by a constant-symbol string of its own length (no pitch information)
-> results163/addendum_a_nc_melody_diag.json
"""
import importlib, json, random, sys, pathlib, multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
M = importlib.import_module("1631_proposal_v")


def job(args):
    k, s, variant = args
    seed, w = M.G["BLOCKS"][k][s]
    rng = random.Random(seed + 50)
    notes = [c for x in w for c in x]
    rng.shuffle(notes)
    lens = [len(x) for x in w]
    if variant == "B":
        run = M.lay(w)
        pages = {}
        for i, t in enumerate(run):
            pages.setdefault(t["pg"], []).append(i)
        lr = random.Random(seed + 51)
        for idx in pages.values():
            sub = [lens[i] for i in idx]
            lr.shuffle(sub)
            for i, L in zip(idx, sub):
                lens[i] = L
    it = iter(notes)
    if variant == "C":
        words = ["x" * L for L in lens]
    else:
        words = ["".join(next(it) for _ in range(L)) for L in lens]
    return {"rep": k, "s": s, "variant": variant, "m3b": M.m3b(M.lay(words), (seed + 50) * 10)}


def main():
    blocks, meta = M.setup("controls")
    M.G["BLOCKS"] = {k: blocks[k] for k in ("VOLP_SYL", "VOLP_WORD")}
    jobs = [(k, s, v) for k in ("VOLP_SYL", "VOLP_WORD") for v in ("A", "B", "C") for s in range(30)]
    with mp.get_context("fork").Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        rows = pool.map(job, jobs, chunksize=1)
    out = {}
    for k in ("VOLP_SYL", "VOLP_WORD"):
        for v in ("A", "B", "C"):
            rr = [r["m3b"] for r in rows if r["rep"] == k and r["variant"] == v]
            out[f"{k}|{v}"] = {"fpr": float(np.mean([r["detect"] for r in rr])),
                               "ratio_mean": float(np.mean([r["ratio"] for r in rr if r["ratio"] is not None] or [np.nan])),
                               "z_mean": float(np.mean([r["z"] for r in rr if r["z"] is not None] or [np.nan]))}
    print(json.dumps(out, indent=1))
    (HERE.parent / "results163" / "addendum_a_nc_melody_diag.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
