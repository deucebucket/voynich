"""Round 100 (exploratory, after the Cappelli named case '= esse': base letters + a stroke above): does sh behave like a
marked form of ch?  Three statistics for an ordered glyph pair (X, Y), X = the 'marked' glyph:
  1. initial: P(word-initial | X) - P(word-initial | Y)
  2. remainder: mean glyph count after X in its word minus the same after Y (negative = X before shorter remainders)
  3. twin: share of X-word types whose twin (that X replaced by Y) is attested as a type
Null: the same statistics for every ordered pair of other glyphs whose token frequencies are both within 4x of sh's and ch's
(random glyph pairs).  Corpus 10b voynich_running, the round-10 glyph units.  Counts only; no meanings."""
import json, sys, collections
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L10                                       # noqa: E402

OUT = BASE / "results100/derived/sh_ch.json"


def stats(words, X, Y, types):
    ini = {X: [0, 0], Y: [0, 0]}; rem = {X: [], Y: []}
    for u in words:
        for i, g in enumerate(u):
            if g in ini:
                ini[g][0] += (i == 0); ini[g][1] += 1; rem[g].append(len(u) - i - 1)
    tw, n = 0, 0
    for t in types:
        if X in t:
            n += 1
            for i, g in enumerate(t):
                if g == X and tuple(t[:i]) + (Y,) + tuple(t[i + 1:]) in types: tw += 1; break
    return dict(initial=ini[X][0] / max(1, ini[X][1]) - ini[Y][0] / max(1, ini[Y][1]),
                remainder=float(np.mean(rem[X]) - np.mean(rem[Y])) if rem[X] and rem[Y] else None,
                twin=tw / n if n else None, nX=ini[X][1], nY=ini[Y][1])


def main():
    toks = L10.load_corpus("voynich_running", version="10b")
    words = [tuple(t["u"]) for t in toks if t.get("u")]
    types = set(words); freq = collections.Counter(g for u in words for g in u)
    obs = stats(words, "sh", "ch", types); rev = stats(words, "ch", "sh", types)
    lo, hi = min(freq["sh"], freq["ch"]) / 4, max(freq["sh"], freq["ch"]) * 4
    pool = [g for g, c in freq.items() if lo <= c <= hi and g not in ("sh", "ch")]
    null = [dict(pair=(a, b), **stats(words, a, b, types)) for a in pool for b in pool if a != b]
    def pct(key, val, lower=True):
        v = np.array([r[key] for r in null if r[key] is not None])
        return float(((v <= val) if lower else (v >= val)).mean())
    res = dict(corpus="10b voynich_running", n_tokens=len(words), freq_sh=freq["sh"], freq_ch=freq["ch"],
               sh_vs_ch=obs, ch_vs_sh=rev, null_pool=pool, n_null_pairs=len(null),
               null_mean={k: float(np.mean([r[k] for r in null if r[k] is not None])) for k in ("initial", "remainder", "twin")},
               share_of_null_pairs_as_extreme=dict(initial_higher=pct("initial", obs["initial"], lower=False),
                                                   remainder_shorter=pct("remainder", obs["remainder"], lower=True),
                                                   twin_higher=pct("twin", obs["twin"], lower=False)),
               note="exploratory; share = fraction of random glyph pairs at least as extreme in the 'marked form' direction")
    json.dump(res, open(OUT, "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "null_pool"}, indent=1))


if __name__ == "__main__":
    main()
