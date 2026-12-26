#!/usr/bin/env python3
"""Round 115 step 3: a v101 -> EVA unit map, learned from ZL3b <-> GC2a (v101) line pairs, so the ink reading
can be aligned to v101 as well as to ZL and RF1b.

Method: words of lines with the same word count are paired; each v101 character emits 0-3 EVA units (glyph
alphabet).  Hard-EM (Viterbi) over the segmentation, 8 iterations, start: uniform with a preference for 1 unit.
The map is a transcription crosswalk, not a reading.  Output: data115/v101_eva_map.json
(map: v101 char -> [[eva units, prob], ...], the per-line v101 rendered in EVA, and the fit statistics).
"""
import collections
import math
import re
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402
import lib10  # noqa: E402

LINE_RE = re.compile(r"<(f[0-9]+[rv][0-9]*|fRos)\.([0-9a-z]+),([^>]*)>\s*(.*)")


def raw_lines(path):
    out = {}
    for line in open(path, encoding="latin-1"):
        m = LINE_RE.match(line.rstrip("\r\n"))
        if m:
            out[f"{m.group(1)}.{m.group(2)}"] = m.group(4)
    return out


def clean(t):
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"[!%*?]", "", t)
    return t


def eva_words(t):
    return [L.atomic(lib10.tokenize(w, "10b")) for w in re.split(r"[.,\-=]+", clean(t)) if w]


def v101_words(t):
    out = []
    for w in re.split(r"[.,\-=]+", clean(t)):
        if not w:
            continue
        toks = re.findall(r"@\d+;|.", w)
        out.append([x for x in toks if x.strip()])
    return out


def viterbi(g, e, P, maxm=3):
    """best segmentation of EVA units e by v101 chars g; returns (cost, [(char, tuple units)])."""
    n, m = len(g), len(e)
    INF = 1e18
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    B = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0.0
    for i in range(n):
        Pi = P[g[i]]
        for j in range(m + 1):
            if D[i][j] >= INF:
                continue
            for k in range(0, maxm + 1):
                if j + k > m:
                    break
                seg = tuple(e[j:j + k])
                c = D[i][j] - math.log(Pi.get(seg, 1e-6))
                if c < D[i + 1][j + k]:
                    D[i + 1][j + k], B[i + 1][j + k] = c, (j, seg)
    if D[n][m] >= INF:
        return INF, []
    path, j = [], m
    for i in range(n, 0, -1):
        pj, seg = B[i][j]
        path.append((g[i - 1], seg))
        j = pj
    return D[n][m], path[::-1]


def main():
    zl = raw_lines(L.SRC / "ZL3b-n.txt")
    gc = raw_lines(L.SRC / "GC2a-n.txt")
    pairs = []
    for k in zl:
        if k not in gc:
            continue
        a, b = eva_words(zl[k]), v101_words(gc[k])
        if a and len(a) == len(b):
            pairs.extend((x, y) for x, y in zip(a, b) if 0 < len(y) <= 12 and len(x) <= 14)
    P = collections.defaultdict(lambda: collections.defaultdict(lambda: 1e-3))
    stats = []
    for it in range(8):
        cnt = collections.defaultdict(collections.Counter)
        tot, fail = 0.0, 0
        for e, g in pairs:
            if it == 0:
                Pf = collections.defaultdict(lambda: {(): 0.1})
                # length-prior start: any 1-unit seg 0.5, 2-unit 0.2, 3-unit 0.05, empty 0.1
                c, path = viterbi(g, e, _Prior())
            else:
                c, path = viterbi(g, e, P)
            if not path:
                fail += 1
                continue
            tot += c
            for ch, seg in path:
                cnt[ch][seg] += 1
        P = {ch: {seg: (n + 0.1) / (sum(c.values()) + 0.1 * len(c)) for seg, n in c.items()} for ch, c in cnt.items()}
        P = collections.defaultdict(lambda: {(): 1e-4}, P)
        stats.append(dict(iter=it, cost=round(tot, 1), fail=fail))
        L.log("1153_v101map", f"iter {it} cost {tot:.0f} fail {fail} pairs {len(pairs)}")
    best = {ch: max(d.items(), key=lambda x: x[1])[0] for ch, d in P.items()}
    mp = {ch: sorted(([list(s), round(p, 4)] for s, p in d.items() if p >= 0.01), key=lambda x: -x[1])
          for ch, d in P.items()}
    lines = {}
    for k, t in gc.items():
        ws = v101_words(t)
        lines[k] = [[u for ch in w for u in best.get(ch, ("?",))] for w in ws]
    L.dump(L.DATA / "v101_eva_map.json", dict(
        note="v101 (GC2a) character -> EVA glyph-alphabet units, learned by hard EM on ZL3b/GC2a word pairs; a "
             "transcription crosswalk, not a reading", word_pairs=len(pairs), iterations=stats, map=mp,
        lines_eva=lines), indent=None)


class _Prior(dict):
    def __getitem__(self, ch):
        return _SegPrior()


class _SegPrior:
    def get(self, seg, default=None):
        return {0: 0.05, 1: 0.6, 2: 0.25, 3: 0.1}[len(seg)] * (1.0 if not seg else 1.0)


if __name__ == "__main__":
    main()
