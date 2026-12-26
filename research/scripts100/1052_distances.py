"""Round 100: round-45 distance from every edited source glyph (112 variant rules) to every target glyph, and from the
unedited source (and the fixed X / Y parts) to the left / right halves of every target (merge rules).
-> results100/derived/cache/dist_<chunk>.npz.  Usage: 1052_distances.py <chunk> <nchunks>.  PREREG100 sections 1-3."""
import json, sys, time
import numpy as np
import lib100d as D


def load():
    z = np.load(D.CACHE / "glyphs.npz")
    keys = list(z["keys"]); sk = np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool)
    return {k: s for k, s in zip(keys, sk)}, json.load(open(D.OUT / "sets.json"))


def targets(skel, man):
    tg = [g for grp in man["targets"].values() for g in grp]
    full = [D.pen(skel[g]) for g in tg]
    halves = [h for m in full for h in D.cut_halves(m)]          # L0, R0, L1, R1, ...
    return tg, full, halves


def sources(man):
    src = [g for ids in man["sets"].values() for g in ids] + [g for ids in man["null"].values() for g in ids]
    return src


def main(chunk, nch):
    skel, man = load()
    tg, full, halves = targets(skel, man)
    dbF, dbH = D.TargetDB(full), D.TargetDB(halves)
    src = sources(man)[chunk::nch]
    out = dict(targets=np.array(tg), sources=np.array(src))
    Dv = np.empty((len(src), 112, len(tg)), np.float16); Dh = np.empty((len(src), len(halves)), np.float16)
    t0 = time.time()
    for i, g in enumerate(src):
        vs = D.variants(skel[g])
        for r, m in enumerate(vs): Dv[i, r] = dbF.dist(m)
        Dh[i] = dbH.dist(vs[0])
        if i % 50 == 0: print(chunk, i, len(src), "%.0fs" % (time.time() - t0), flush=True)
    out["Dv"], out["Dh"] = Dv, Dh
    if chunk == 0:
        out["DpY"] = dbH.dist(D.part_mask("Y")).astype(np.float16); out["DpX"] = dbH.dist(D.part_mask("X")).astype(np.float16)
    np.savez(D.CACHE / ("dist_%d.npz" % chunk), **out)
    print("done", chunk, time.time() - t0)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
