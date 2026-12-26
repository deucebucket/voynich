#!/usr/bin/env python3
"""Character n-gram LM decoding (prereg component LM).

    python3 scripts108/1086_lm.py <reader>

LM: order-6 Witten-Bell interpolated character model over the reader's output units + space + end,
trained on ZL3b lines of pages in the FIT quires (D E G N O S T, round 53) with the test and validation
pages removed.  Decoder: CTC prefix beam search (width 16) with shallow fusion,
score = log P_ctc + lam * log P_lm + beta * |units|.  lam in {0.1, 0.2, 0.3, 0.5}, beta in {0, 0.5, 1, 2}
picked on the validation lines; then the test lines are decoded once with that pair.
An LM trained on ZL pulls readings toward ZL's conventions; LM numbers are always reported beside the
greedy ones.  Writes VAR/read/<reader>/{val,test}_lm.json and results108/lm_<reader>.json.
"""
import collections
import json
import math
import re
import sys

import numpy as np

import common108 as C

ORDER, BEAM = 6, 16
LAMS, BETAS = (0.1, 0.2, 0.3, 0.5), (0.0, 0.5, 1.0, 2.0)
EOS = "\x03"


class WB:
    def __init__(self, lines, vocab):
        self.V = sorted(set(vocab) | {" ", EOS})
        self.c = collections.Counter()           # (h, ch) counts
        self.h = collections.Counter()           # h counts
        self.t = collections.defaultdict(set)    # h -> distinct followers
        for s in lines:
            s = s + EOS
            for i, ch in enumerate(s):
                for n in range(ORDER):
                    if i - n < 0:
                        break
                    hst = s[i - n:i]
                    self.c[(hst, ch)] += 1
                    self.h[hst] += 1
                    self.t[hst].add(ch)
        self.cache = {}

    def p(self, hist, ch):
        hist = hist[-(ORDER - 1):]
        k = (hist, ch)
        if k in self.cache:
            return self.cache[k]
        pr = 1.0 / len(self.V)
        for n in range(0, len(hist) + 1):
            h = hist[len(hist) - n:] if n else ""
            ch_ = self.h.get(h, 0)
            if ch_ == 0:
                continue
            t = len(self.t[h])
            pr = (self.c.get((h, ch), 0) + t * pr) / (ch_ + t)
        self.cache[k] = math.log(pr)
        return self.cache[k]


def lm_text(alphabet):
    hdr = C.page_headers()
    zl = C.C46.raw_lines(C.C46.ZL)
    excl = set(C.TEST_PAGES) | set(C.VAL_PAGES)
    out, pages = [], set()
    for lid, (_, raw) in zl.items():
        pg = lid.split(".")[0]
        if pg in excl or hdr.get(pg, {}).get("Q") not in C.FIT_Q:
            continue
        lab, _, q = C.encode(raw)
        if q or not lab:
            continue
        lab = C.map_label(lab, alphabet)
        out.append(re.sub(" +", " ", lab).strip())
        pages.add(pg)
    return out, sorted(pages)


def lse(a, b):
    if a == -math.inf:
        return b
    if b == -math.inf:
        return a
    m = max(a, b)
    return m + math.log1p(math.exp(-abs(a - b)))


def beam_decode(lp, l2c, lm, lam, beta, prune=-8.0):
    """lp (T, K) log-probs, blank 0 -> best unit string."""
    beams = {"": (0.0, -math.inf, 0.0)}          # prefix -> (log p_blank, log p_nonblank, lm+bonus score)
    for t in range(lp.shape[0]):
        row = lp[t]
        cand = [k for k in np.flatnonzero(row > prune) if k != 0]
        nb = collections.defaultdict(lambda: [-math.inf, -math.inf, 0.0])
        for pre, (pb, pnb, sc) in beams.items():
            tot = lse(pb, pnb)
            e = nb[pre]
            e[0] = lse(e[0], tot + row[0]); e[2] = sc
            last = pre[-1] if pre else None
            for k in cand:
                ch = l2c[int(k)]
                pc = float(row[k])
                if ch == last:
                    e[1] = lse(e[1], pnb + pc)            # repeat without blank: same prefix
                    new = pre + ch
                    en = nb[new]
                    en[1] = lse(en[1], pb + pc); en[2] = sc + lam * lm.p(pre, ch) + beta
                else:
                    new = pre + ch
                    en = nb[new]
                    en[1] = lse(en[1], tot + pc); en[2] = sc + lam * lm.p(pre, ch) + beta
        beams = dict(sorted(((p, tuple(v)) for p, v in nb.items()),
                            key=lambda kv: -(lse(kv[1][0], kv[1][1]) + kv[1][2]))[:BEAM])
    best = max(beams.items(), key=lambda kv: lse(kv[1][0], kv[1][1]) + kv[1][2] + lam * lm.p(kv[0], EOS))
    return re.sub(" +", " ", best[0]).strip()


def main():
    reader = sys.argv[1]
    rd = C.VAR / "read" / reader
    meta = json.loads((rd / "test.json").read_text())
    alphabet = meta["alphabet"]
    l2c = {i + 1: c for i, c in enumerate(alphabet)}
    text, pages = lm_text(alphabet)
    lm = WB(text, alphabet)
    val = json.loads((rd / "val.json").read_text())["lines"]
    vlp = np.load(rd / "val_lp.npz")
    grid = []
    for lam in LAMS:
        for beta in BETAS:
            hyp = [beam_decode(vlp[l["name"]].astype(np.float32), l2c, lm, lam, beta) for l in val]
            c = C.cer(list(zip(hyp, [C.map_label(l["zl"], alphabet) for l in val])))[2]
            c_true = C.cer(list(zip(hyp, [l["zl"] for l in val])))[2]
            grid.append(dict(lam=lam, beta=beta, val_cer_mapped=c, val_cer=c_true))
            print(lam, beta, round(c_true, 4), flush=True)
    greedy_val = C.cer([(l["hyp"], l["zl"]) for l in val])[2]
    best = min(grid, key=lambda g: g["val_cer"])
    for sp in ("val", "test"):
        d = json.loads((rd / f"{sp}.json").read_text())
        lp = np.load(rd / f"{sp}_lp.npz")
        for l in d["lines"]:
            l["hyp_greedy"] = l["hyp"]
            l["hyp"] = beam_decode(lp[l["name"]].astype(np.float32), l2c, lm, best["lam"], best["beta"])
            l.pop("units", None)
        C.dump(rd / f"{sp}_lm.json", d)
    C.dump(C.RESULTS / f"lm_{reader.replace('+', '_')}.json",
           dict(reader=reader, order=ORDER, beam=BEAM, lm_lines=len(text), lm_pages=pages,
                lm_units=sum(len(t) for t in text), grid=grid, picked=best, val_greedy_cer=greedy_val,
                note="LM trained on ZL3b (FIT quires, test and validation pages removed): it pulls readings "
                     "toward ZL's conventions; compare with the greedy numbers."))
    print("picked", best, "greedy val", greedy_val)


if __name__ == "__main__":
    main()
