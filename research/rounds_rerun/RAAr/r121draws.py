"""R121 leaf-turn detector with its null draws kept (rerun AAr).

`eval_r121_leaf_turn_draws` is the body of scripts150/1501_proposal_l_markov_barcode.eval_r121_leaf_turn,
copied verbatim by a script (lines 117-223 of that file) with two changes only: the codicology file is read
from this repository's root instead of the hard-coded checkout worktree, and the returned dict also carries
the null draws (`_null_turn`, `_null_facing`) and the observed pair means.  The pair-rate helper is imported
from the original module.  `check(run)` asserts that the summary keys equal the original function's output.
"""
import collections
import importlib
import json
import pathlib
import re
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parents[2]
for _s in ("scripts150", "scripts107", "scripts10"):
    if str(BASE / _s) not in sys.path:
        sys.path.insert(0, str(BASE / _s))
_M = importlib.import_module("1501_proposal_l_markov_barcode")
_M.WT = BASE
_page_pair_c11_rate = _M._page_pair_c11_rate
SUMMARY = ("n_turns", "n_facings", "turn_whole", "turn_z", "turn_p", "facing_whole", "facing_z", "facing_p")


def eval_r121_leaf_turn_draws(run: list[dict], n_perm: int = 300, seed: int = 150) -> dict:
    """Measure within-(quire, hand, currier) whole-page C11 coupling on same-leaf turns (fNr <-> fNv)
    vs open-spread facing pages (fNv <-> f(N+1)r), matching R121's exact stratified design.
    """
    cod = json.load(open(BASE / "results42" / "codicology.json"))
    pg_quire = {}
    quires = cod.get("quires", {})
    if isinstance(quires, dict):
        for q_name, q_obj in quires.items():
            for _bid, leaves in (q_obj.get("bifolia") or {}).items():
                for leaf in leaves:
                    for pg in leaf.get("pages", []):
                        pg_quire[pg] = q_name

    # Group tokens by page in manuscript order
    order = []
    pg_words: dict[str, list[str]] = collections.defaultdict(list)
    pg_meta_votes: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for t in run:
        pg = t["pg"]
        if pg not in pg_words:
            order.append(pg)
        # Non-single-char clean words (matching R121 nst)
        w = "".join(t["u"])
        if len(w) >= 2:
            pg_words[pg].append(w)
        pg_meta_votes[pg][(pg_quire.get(pg, -1), t.get("hd"), t.get("cu"))] += 1
    pg_strat = {pg: pg_meta_votes[pg].most_common(1)[0][0] for pg in order}

    # Parse folio number & r/v side
    def folio_key(pg: str):
        m = re.match(r"^f(\d+)([rv])(\d*)$", pg)
        if not m:
            return None
        return (int(m.group(1)), m.group(2), m.group(3))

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

    # Precompute pairwise matrix within each stratum
    by_strat: dict[tuple, list[str]] = collections.defaultdict(list)
    for pg in order:
        if len(pg_words[pg]) >= 15:
            by_strat[pg_strat[pg]].append(pg)
    pair_cache: dict[tuple[str, str], float] = {}
    for st, pgs in by_strat.items():
        if len(pgs) < 3:
            continue
        for i in range(len(pgs)):
            for j in range(i + 1, len(pgs)):
                a, b = pgs[i], pgs[j]
                val = _page_pair_c11_rate(pg_words[a], pg_words[b])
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
        # Permute page identities strictly within each stratum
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

    return {
        "n_turns": len(turns),
        "n_facings": len(facings),
        "turn_whole": round(t_ratio, 4),
        "turn_z": round(t_z, 2),
        "turn_p": round(t_p, 4),
        "facing_whole": round(f_ratio, 4),
        "facing_z": round(f_z, 2),
        "facing_p": round(f_p, 4),
        "_null_turn": [float(x) for x in nt],
        "_null_facing": [float(x) for x in nf],
        "_obs_turn": float(obs_t),
        "_obs_facing": float(obs_f),
    }


def check(run, n_perm=1000, seed=150):
    a = _M.eval_r121_leaf_turn(run, n_perm=n_perm, seed=seed)
    b = eval_r121_leaf_turn_draws(run, n_perm=n_perm, seed=seed)
    for k in SUMMARY:
        if a[k] != b[k]:
            raise AssertionError(f"r121 copy differs on {k}: {a[k]} vs {b[k]}")
    return b
