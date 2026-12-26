"""R121 leaf-turn coupling detector with an order-independent permutation null (issue #738).

`scripts150/1501_proposal_l_markov_barcode.eval_r121_leaf_turn` (used by rounds 150, 154, 157, 161, Wave 6 Z and
AA; copied verbatim into `scripts170/1702_leafturn.py` and `rounds_rerun/RAAr/r121draws.py`) builds its page list
with

    if pg not in pg_words:          # pg_words is a defaultdict filled only by words of >= 2 glyphs
        order.append(pg)

so a page whose first running tokens are one-glyph words is appended once per such token.  Those duplicates go
into the per-stratum page lists that the permutation null shuffles, so the null (not the observed rate) depends on
the word order inside a page, and the within-page-shuffled Voynich control does not give the same result as the
Voynich (rerun AAr, INV-R121 0/15/14 of 30 identical).  With duplicates the "permutation" is not a bijection: a
duplicated page is mapped twice (the last mapping wins) and some pages become the image of two pages.

`eval_r121_leaf_turn` below is the scripts150 function with exactly one change: a page enters the page list once,
at its first token (first-appearance order).  Everything else is unchanged: the pair statistic is imported from
scripts150 (`_page_pair_c11_rate`, not reimplemented), the (quire, hand, Currier) strata, the >= 15-word page
filter, the >= 3-page stratum rule, the RNG stream (`numpy.default_rng(seed)`, one `shuffle` per stratum in the
same order), the ratio / z / p definitions and the rounding.  On a text in which no page is duplicated the two
functions return identical summaries (tested).  The returned dict also carries the null draws.

    from lib_r10 import leafturn
    r = leafturn.eval_r121_leaf_turn(tokens, n_perm=5000, seed=150)    # summary + _null_turn / _null_facing
    leafturn.page_list_duplicates(tokens)                               # pages the old function duplicated
"""
import collections
import importlib
import json
import re
import sys

import numpy as np

from . import paths as _paths

BASE = _paths.BASE

SUMMARY = ("n_turns", "n_facings", "turn_whole", "turn_z", "turn_p", "facing_whole", "facing_z", "facing_p")
_FOLIO = re.compile(r"^f(\d+)([rv])(\d*)$")
_MOD = {}


def original_module():
    """scripts150/1501_proposal_l_markov_barcode, imported once (its codicology path pointed at this repo)."""
    if "m" not in _MOD:
        for s in ("scripts150", "scripts107", "scripts10"):
            p = str(BASE / s)
            if p not in sys.path:
                sys.path.insert(0, p)
        m = importlib.import_module("1501_proposal_l_markov_barcode")
        m.WT = BASE
        _MOD["m"] = m
    return _MOD["m"]


_MEMO = {}
_MEMO_MAX = 400000


def page_pair_rate(wa, wb):
    """The R121 / R150 whole-page C11 rate, imported from scripts150 (EXACT + ED1 pairs / (|a| |b|)).
    Memoised on the two word lists (a pure function of them), which only saves time in controls / plants that
    reuse page contents."""
    key = (tuple(wa), tuple(wb))
    v = _MEMO.get(key)
    if v is None:
        if len(_MEMO) >= _MEMO_MAX:
            _MEMO.clear()
        v = _MEMO[key] = original_module()._page_pair_c11_rate(wa, wb)
    return v


def _quire_of_page():
    with open(BASE / "results42" / "codicology.json") as fh:
        cod = json.load(fh)
    pg_quire = {}
    quires = cod.get("quires", {})
    if isinstance(quires, dict):
        for q_name, q_obj in quires.items():
            for _bid, leaves in (q_obj.get("bifolia") or {}).items():
                for leaf in leaves:
                    for pg in leaf.get("pages", []):
                        pg_quire[pg] = q_name
    return pg_quire


def page_list_duplicates(run):
    """Pages that the scripts150 page loop appends more than once, with their extra count."""
    seen = collections.defaultdict(list)
    order = []
    for t in run:
        pg = t["pg"]
        if pg not in seen:
            order.append(pg)
        if len("".join(t["u"])) >= 2:
            seen[pg].append(1)
    c = collections.Counter(order)
    return {p: n - 1 for p, n in c.items() if n > 1}


def page_table(run):
    """(order, pg_words, pg_strat): pages once each in first-appearance order, their words of >= 2 glyphs, and
    their (quire, hand, Currier) stratum by majority vote of the page's tokens (as in scripts150)."""
    pg_quire = _quire_of_page()
    order = []
    seen = set()
    pg_words = collections.defaultdict(list)
    pg_meta_votes = collections.defaultdict(collections.Counter)
    for t in run:
        pg = t["pg"]
        if pg not in seen:                      # the fix: once per page, independent of word order
            seen.add(pg)
            order.append(pg)
        w = "".join(t["u"])
        if len(w) >= 2:
            pg_words[pg].append(w)
        pg_meta_votes[pg][(pg_quire.get(pg, -1), t.get("hd"), t.get("cu"))] += 1
    pg_strat = {pg: pg_meta_votes[pg].most_common(1)[0][0] for pg in order}
    return order, pg_words, pg_strat


def folio_key(pg):
    m = _FOLIO.match(pg)
    if not m:
        return None
    return (int(m.group(1)), m.group(2), m.group(3))


def eval_r121_leaf_turn(run, n_perm=300, seed=150, keep_draws=True):
    """scripts150 eval_r121_leaf_turn with the page list deduplicated (see the module docstring)."""
    order, pg_words, pg_strat = page_table(run)

    turns, facings = [], []
    for a, b in zip(order[:-1], order[1:]):
        if pg_strat[a] != pg_strat[b] or len(pg_words[a]) < 15 or len(pg_words[b]) < 15:
            continue
        fa, fb = folio_key(a), folio_key(b)
        if not fa or not fb:
            continue
        if fa[0] == fb[0] and fa[1] == "r" and fb[1] == "v":
            turns.append((a, b))
        elif fb[0] == fa[0] + 1 and fa[1] == "v" and fb[1] == "r":
            facings.append((a, b))

    by_strat = collections.defaultdict(list)
    for pg in order:
        if len(pg_words[pg]) >= 15:
            by_strat[pg_strat[pg]].append(pg)
    pair_cache = {}
    for st, pgs in by_strat.items():
        if len(pgs) < 3:
            continue
        for i in range(len(pgs)):
            for j in range(i + 1, len(pgs)):
                a, b = pgs[i], pgs[j]
                val = page_pair_rate(pg_words[a], pg_words[b])
                pair_cache[(a, b)] = val
                pair_cache[(b, a)] = val

    def mean_pairs(plist):
        vals = [pair_cache[(a, b)] for a, b in plist if (a, b) in pair_cache]
        return float(np.mean(vals)) if vals else float("nan")

    obs_t = mean_pairs(turns)
    obs_f = mean_pairs(facings)

    rng = np.random.default_rng(seed)
    null_t, null_f = [], []
    for _ in range(n_perm):
        perm_map = {}
        for st, pgs in by_strat.items():
            sh = list(pgs)
            rng.shuffle(sh)
            for orig, new in zip(pgs, sh):
                perm_map[orig] = new
        vt = [pair_cache[(perm_map[a], perm_map[b])] for a, b in turns if (perm_map[a], perm_map[b]) in pair_cache]
        vf = [pair_cache[(perm_map[a], perm_map[b])] for a, b in facings if (perm_map[a], perm_map[b]) in pair_cache]
        if vt:
            null_t.append(float(np.mean(vt)))
        if vf:
            null_f.append(float(np.mean(vf)))

    nt = np.array(null_t, float)
    nf = np.array(null_f, float)
    t_ratio = obs_t / float(nt.mean()) if len(nt) and nt.mean() > 0 else float("nan")
    f_ratio = obs_f / float(nf.mean()) if len(nf) and nf.mean() > 0 else float("nan")
    t_z = (obs_t - float(nt.mean())) / max(float(nt.std()), 1e-9) if len(nt) else 0.0
    f_z = (obs_f - float(nf.mean())) / max(float(nf.std()), 1e-9) if len(nf) else 0.0
    t_p = float((np.sum(nt >= obs_t) + 1) / (len(nt) + 1)) if len(nt) else 1.0
    f_p = float((np.sum(nf >= obs_f) + 1) / (len(nf) + 1)) if len(nf) else 1.0

    out = {
        "n_turns": len(turns),
        "n_facings": len(facings),
        "turn_whole": round(t_ratio, 4),
        "turn_z": round(t_z, 2),
        "turn_p": round(t_p, 4),
        "facing_whole": round(f_ratio, 4),
        "facing_z": round(f_z, 2),
        "facing_p": round(f_p, 4),
    }
    if keep_draws:
        out.update({"_null_turn": [float(x) for x in nt], "_null_facing": [float(x) for x in nf],
                    "_obs_turn": float(obs_t), "_obs_facing": float(obs_f)})
    return out


def original(run, n_perm=300, seed=150):
    """The unchanged scripts150 function (for old-vs-new comparisons)."""
    return original_module().eval_r121_leaf_turn(run, n_perm=n_perm, seed=seed)
