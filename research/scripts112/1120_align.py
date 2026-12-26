#!/usr/bin/env python3
"""Round 112 step 0: forced CTC alignment of every ZL unit on every mapped line (prereg section 1).

Round 46's CRNN reads round 108's round-46-rule inputs (var/round108/in/r46/<line>.npy, float16, height 64;
output frame t covers input columns 4t..4t+3).  The ZL label (round-46 unit alphabet, word spaces = the space
token) is force-aligned by CTC Viterbi; a unit outside the alphabet is a wildcard (log-sum of the non-blank,
non-space classes).  Frames are mapped back to map-frame columns c0 + col * (c1 - c0) / W.

Output: DATA_ROOT/var/round112/align/<page>.json (one file per page, resumable) and an advancing log.
Run (keeps round 108's thread budget):  <r108 worktree>/scripts108/pause_b.sh python3 scripts112/1120_align.py
"""
import collections
import json
import sys
import time

import numpy as np
import torch

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402
import common46 as C46  # noqa: E402
import crnn46 as N  # noqa: E402

torch.set_num_threads(2)
OUT = L.VAR / "align"


def forced_align(lp, tg):
    """CTC Viterbi, vectorised over states. lp (T, K+?) log-probs with column per target in tg already
    gathered: lpt (T, S) for the extended label sequence; returns per-target (start, end) frames."""
    T, S = lp.shape
    D = np.full(S, -np.inf)
    D[0] = lp[0, 0]
    if S > 1:
        D[1] = lp[0, 1]
    B = np.zeros((T, S), np.int16)
    skip_ok = np.zeros(S, bool)
    for s in range(2, S):
        skip_ok[s] = tg[s] != -1 and tg[s] != tg[s - 2]
    idx = np.arange(S)
    for t in range(1, T):
        c0 = D
        c1 = np.concatenate([[-np.inf], D[:-1]])
        c2 = np.concatenate([[-np.inf, -np.inf], D[:-2]])
        c2 = np.where(skip_ok, c2, -np.inf)
        st = np.stack([c0, c1, c2])
        arg = st.argmax(0)
        D = st[arg, idx] + lp[t]
        B[t] = idx - arg
    s = S - 1 if S < 2 or D[S - 1] >= D[S - 2] else S - 2
    path = [s]
    for t in range(T - 1, 0, -1):
        s = B[t, s]
        path.append(s)
    path = path[::-1]
    spans = {}
    for t, s in enumerate(path):
        if s % 2 == 1:
            k = s // 2
            a, b = spans.get(k, (t, t))
            spans[k] = (min(a, t), max(b, t))
    return [spans.get(k) for k in range((S - 1) // 2)], float(D[path[-1]])


def main():
    model, alpha = N.load(L.MODEL46)
    c2i = {ch: i + 1 for i, ch in enumerate(alpha)}
    sp = c2i[" "]
    wild_cols = [i + 1 for i, ch in enumerate(alpha) if ch != " "]
    lines = L.load_lines()
    by_page = collections.defaultdict(list)
    for r in lines:
        if r.get("zl"):
            by_page[r["page"]].append(r)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    done = 0
    for pi, page in enumerate(sorted(by_page)):
        f = OUT / f"{page}.json"
        if f.exists():
            continue
        res = []
        for r in by_page[page]:
            npy = L.IN_R46 / f"{r['name']}.npy"
            if not npy.exists():
                res.append(dict(line=r["id"], error="no input"))
                continue
            a = np.load(npy).astype(np.float32)
            with torch.no_grad():
                lp = model(torch.from_numpy(a)[None, None]).log_softmax(2)[0].numpy().astype(np.float64)
            z = r["zl"]
            units = list(z)
            ext_cols, tg = [], []
            wild = np.logaddexp.reduce(lp[:, wild_cols], axis=1)
            cols = [lp[:, 0]]
            tg = [-1]
            for ch in units:
                if ch in c2i:
                    cols.append(lp[:, c2i[ch]]); tg.append(c2i[ch])
                else:
                    cols.append(wild); tg.append(-2 - len(tg))   # unique id: never a valid skip partner
                cols.append(lp[:, 0]); tg.append(-1)
            LPT = np.stack(cols, 1)
            T = LPT.shape[0]
            if T < len(units):
                res.append(dict(line=r["id"], error=f"too short T={T} n={len(units)}"))
                continue
            spans, score = forced_align(LPT, tg)
            probs = np.exp(lp)
            pw = np.exp(wild)
            # greedy decode CER vs ZL (alignment reliability)
            best = probs.argmax(1)
            dec, prev = [], 0
            for b in best:
                if b != prev and b != 0:
                    dec.append(alpha[b - 1])
                prev = b
            dec = "".join(dec).strip()
            cer = C46.lev(dec, z) / max(1, len(z))
            W = a.shape[1]
            c0, c1 = r["r46"]["c0"], r["r46"]["c1"]
            sx = (c1 - c0) / W
            U = []
            word, pos = 0, 0
            for k, ch in enumerate(units):
                if ch == " ":
                    word += 1; pos = 0
                    sp_ = spans[k]
                    U.append(dict(k=k, u=" ", x=None if sp_ is None else c0 + (2 * (sp_[0] + sp_[1]) + 2) * sx))
                    continue
                s = spans[k]
                if s is None:
                    U.append(dict(k=k, u=ch, w=word, pos=pos, x=None, post=0.0))
                else:
                    seg = probs[s[0]:s[1] + 1, c2i[ch]] if ch in c2i else pw[s[0]:s[1] + 1]
                    U.append(dict(k=k, u=ch, w=word, pos=pos, xa=c0 + 4 * s[0] * sx, xb=c0 + (4 * s[1] + 4) * sx,
                                  x=c0 + (2 * (s[0] + s[1]) + 2) * sx, post=round(float(seg.max()), 4),
                                  inalpha=ch in c2i))
                pos += 1
            res.append(dict(line=r["id"], page=page, status=r["status"], src=r.get("src"), cy=r["cy"], p=r["p"],
                            theta=r["theta"], ty=r["ty"], hand=r.get("hand"), zl=z, zl_kinds=r.get("zl_kinds"),
                            cer=round(cer, 4), score=round(score, 2), T=T, units=U, tx0=r.get("tx0"), tx1=r.get("tx1")))
        L.dump(f, res, indent=None)
        done += 1
        L.log("1120_align", f"{page} {len(res)} lines ({pi + 1}/{len(by_page)}, {time.time() - t0:.0f}s)")
    L.log("1120_align", f"DONE {done} new pages")


if __name__ == "__main__":
    main()
