"""Run any statistic per hand, per Currier language, per section and per transcription x carving x spaces,
with the standard controls in every cell and Holm over everything.

    from lib_r10 import strata as S
    cells = S.run_grid({"once_pi": once_pi}, transcriptions=("zl", "rf", "gc"),
                       carvings=("glyph", "raw"), axes=("all", "hand", "currier", "section"),
                       kind="within_page", n_seeds=200)
    print(S.table(cells))

A stratum is a set of pages (hand, Currier language and section are page-level in every transcription),
so a stratum keeps whole pages and lines and no adjacency is invented.  Controls are cut to the same
stratum through the skeleton metadata (controls.py: sk_cu / sk_hd / sk_se), so a control in a stratum has
the same pages-shape and token count as the Voynich stratum.  The Timm fake and the shuffled Voynich carry
the Voynich metadata directly.

Strata smaller than min_tokens are reported (n_items, "skipped": "below min_tokens") but not tested.

Holm runs over every tested Voynich cell of the grid (all transcriptions, carvings, strata and statistics
together), as method rule 10 asks.  Plan the draws for it: an empirical p cannot go below 1 / (n + 1), so a
family of m cells needs n >= m / alpha draws (nulls.draws_for_holm) before any cell can pass; with fewer,
every cell is flagged holm_floor_blocked and only the parametric p_holm_z (from z) is informative.  Keep the
family honest rather than large: a statistic that is invariant under the glyph carving (anything computed
on word identities) should not be crossed with carvings at all.  Control cells are checks, not hypotheses, and are not in the family;
each carries its own p_emp.
"""
import collections
import time

from . import carvings as C
from . import controls as K
from . import nulls as N
from . import transcriptions as T
from .frame import Frame

AXES = {"all": None, "hand": "hd", "currier": "cu", "section": "se"}
MIN_TOKENS = 500


def _meta(t, key):
    v = t.get(key)
    return v if v is not None else t.get("sk_" + key)


def strata_of(tokens, axes=("all", "hand", "currier", "section")):
    """[(axis, value, label)] present in a Voynich token list (None values skipped), in a stable order."""
    out = []
    for axis in axes:
        if axis not in AXES:
            raise KeyError(f"axis must be one of {tuple(AXES)}")
        key = AXES[axis]
        if key is None:
            out.append(("all", None, "all"))
            continue
        vals = sorted({_meta(t, key) for t in tokens if _meta(t, key) is not None}, key=str)
        out.extend((axis, v, f"{axis}={v}") for v in vals)
    return out


def select(tokens, axis, value):
    """Tokens of one stratum (all tokens for axis "all")."""
    key = AXES[axis]
    if key is None:
        return list(tokens)
    return [t for t in tokens if _meta(t, key) == value]


def select_frame(F, axis, value):
    key = AXES[axis]
    if key is None:
        return F
    return F.subset(F.meta[key] == value)


def _names(stat_fns, data):
    """Statistic names: a function returning a dict contributes one name per key (one permutation
    then serves all of them)."""
    names = []
    for name, fn in stat_fns.items():
        v = fn(data)
        names.extend(v.keys() if isinstance(v, dict) else [name])
    return names


def run_strata(stat_fns, tokens, axes=("all", "hand", "currier", "section"), kind="within_page",
               n_seeds=N.N_SEEDS, seed0=1000, direction="greater", use_frame=True, min_tokens=MIN_TOKENS,
               pool=None, strata=None, min_draws=N.N_SEEDS):
    """{label: {statistic: record}} for one token list.  stat_fns: {name: fn}; fn takes a Frame when
    use_frame else a token list, and returns a float or a dict {statistic: float}.  `strata` overrides
    the stratum list (to use the Voynich strata on a control)."""
    strata = strata or strata_of(tokens, axes)
    F = Frame.from_tokens(tokens) if use_frame else None
    names = _names(stat_fns, F if use_frame else tokens)
    out = collections.OrderedDict()
    for axis, value, label in strata:
        data = select_frame(F, axis, value) if use_frame else select(tokens, axis, value)
        n = data.n if use_frame else len(data)
        if n < min_tokens:
            out[label] = {name: {"n_items": n, "skipped": "below min_tokens"} for name in names}
            continue
        row = {}
        for name, fn in stat_fns.items():
            d = direction[name] if isinstance(direction, dict) and name in direction else direction
            rec = N.run_null(fn, data, kind, n_seeds, seed0, pool, d, min_draws)
            recs = rec if "observed" not in rec else {name: rec}
            for k, r in recs.items():
                r["n_items"] = n
                row[k] = r
        out[label] = row
    return out


def run_grid(stat_fns, transcriptions=("lib10",), carvings=("glyph",), spaces=("split",), view="running",
             illegible="drop", axes=("all", "hand", "currier", "section"), kind="within_page",
             n_seeds=N.N_SEEDS, control_seeds=None, seed0=1000, direction="greater", use_frame=True,
             controls=K.ALL_CONTROLS, min_tokens=MIN_TOKENS, pool=None, log=None, min_draws=N.N_SEEDS,
             control_kwargs=None):
    """Every transcription x carving x spaces x stratum x statistic, with the controls of each
    (transcription, carving, spaces) built in one load_set call.  Returns a list of cells (results schema
    rows) with p_holm filled in.  Inapplicable carvings (an EVA carving on a non-EVA alphabet) produce one
    cell per statistic marked "not_applicable" and are not in the Holm family."""
    say = log or (lambda *_: None)
    control_seeds = control_seeds or n_seeds
    cells, stat_names = [], None
    for tid in transcriptions:
        alphabet = T.alphabet_of(tid)
        for carving in carvings:
            try:
                C.check_applicable(carving, alphabet)
            except C.NotApplicable as e:
                for sp in spaces:
                    for name in stat_names or stat_fns:
                        cells.append({"transcription": tid, "carving": carving, "spaces": sp, "view": view,
                                      "stratum": "all", "statistic": name, "not_applicable": str(e)})
                continue
            for sp in spaces:
                t0 = time.time()
                sets = K.load_set(tid, carving, sp, view, illegible, include=("voynich",) + tuple(controls),
                                  **(control_kwargs or {}))
                voy = sets["voynich"]
                strata = strata_of(voy, axes)
                vres = run_strata(stat_fns, voy, kind=kind, n_seeds=n_seeds, seed0=seed0, direction=direction,
                                  use_frame=use_frame, min_tokens=min_tokens, pool=pool, strata=strata,
                                  min_draws=min_draws)
                cres = {c: run_strata(stat_fns, sets[c], kind=kind, n_seeds=control_seeds, seed0=seed0,
                                      direction=direction, use_frame=use_frame, min_tokens=min_tokens,
                                      pool=pool, strata=strata, min_draws=min_draws) for c in controls}
                stat_names = stat_names or list(vres[strata[0][2]])
                for axis, value, label in strata:
                    for name in vres[label]:
                        cell = {"transcription": tid, "carving": carving, "spaces": sp, "view": view,
                                "stratum": label, "statistic": name}
                        cell.update(vres[label][name])
                        cell["controls"] = {c: cres[c][label][name] for c in controls}
                        cells.append(cell)
                say(f"{tid}/{carving}/{sp}: {len(strata)} strata x {len(stat_fns)} stats, "
                    f"{len(controls)} controls, {time.time() - t0:.1f}s")
    apply_holm(cells)
    return cells


def apply_holm(cells, alpha=0.05):
    """Holm over every tested cell (cells with p_emp).  Writes into each cell: p_holm (Holm on the empirical
    p-values), p_holm_z (Holm on the parametric p_z, reported beside it), holm_family_size, and
    holm_floor_blocked (True when the cell's p_floor * m > alpha: with this many draws no cell of the
    family can pass Holm, whatever the data).  Returns a summary with draws_needed = ceil(m / alpha)."""
    fam = [i for i, c in enumerate(cells) if c.get("p_emp") is not None]
    m = len(fam)
    adj = N.holm([cells[i]["p_emp"] for i in fam])
    adj_z = N.holm([cells[i].get("p_z") for i in fam])
    blocked = 0
    for i, a, az in zip(fam, adj, adj_z):
        c = cells[i]
        c["p_holm"], c["p_holm_z"], c["holm_family_size"] = a, az, m
        c["holm_floor_blocked"] = bool(c.get("p_floor") and c["p_floor"] * m > alpha)
        blocked += c["holm_floor_blocked"]
    return {"family_size": m, "alpha": alpha, "draws_needed_for_empirical_holm": N.draws_for_holm(m, alpha) if m else 0,
            "cells_floor_blocked": blocked}


def _f(v, nd=3):
    if v is None:
        return "-"
    if isinstance(v, float):
        if abs(v) >= 100:
            return f"{v:.0f}"
        return f"{v:.{nd}f}"
    return str(v)


def table(cells, controls=None):
    """Markdown table: one row per cell; observed, null mean, z, p_emp, p_holm, n, and each control's z."""
    controls = controls or sorted({c for cell in cells for c in cell.get("controls", {})},
                                  key=lambda c: K.SET_ORDER.index(c) if c in K.SET_ORDER else 99)
    head = ["transcription", "carving", "spaces", "stratum", "statistic", "n", "observed", "null mean", "z",
            "p_emp", "p_holm"] + [f"z {c}" for c in controls]
    rows = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c in cells:
        if c.get("not_applicable"):
            rows.append("| " + " | ".join([c["transcription"], c["carving"], c["spaces"], c["stratum"],
                                           c["statistic"]] + ["n/a"] * (len(head) - 5)) + " |")
            continue
        if c.get("skipped"):
            rows.append("| " + " | ".join([c["transcription"], c["carving"], c["spaces"], c["stratum"],
                                           c["statistic"], str(c.get("n_items"))] + ["skip"] * (len(head) - 6)) + " |")
            continue
        vals = [c["transcription"], c["carving"], c["spaces"], c["stratum"], c["statistic"], str(c.get("n_items")),
                _f(c.get("observed")), _f(c.get("null_mean")), _f(c.get("z"), 1), _f(c.get("p_emp"), 4),
                _f(c.get("p_holm"), 4)]
        for k in controls:
            vals.append(_f(c.get("controls", {}).get(k, {}).get("z"), 1))
        rows.append("| " + " | ".join(vals) + " |")
    return "\n".join(rows)
