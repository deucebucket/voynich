#!/usr/bin/env python3
"""Round 14, post hoc: vocabulary bound to paragraph starts, Voynich and controls
(natural segmentation), plus the de-decorated Voynich text.  Writes
results14/start_bound.json.  Added after the first results; not pre-registered."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import controls, decoration, names, nulls  # noqa: E402
from positional.common import CONTROLS, load, make_pool, save  # noqa: E402
from positional.runner import slim  # noqa: E402

KINDS = ["within_page", "same_line_position", "within_line"]


def main():
    out = {}
    with make_pool() as pool:
        voy = load("voynich_running")
        out["voynich"] = slim(nulls.against(names.start_bound_stat, voy, KINDS, pool))
        dd = decoration.dedecorate(voy, decoration.enriched_glyphs(voy))
        out["voynich_dedecorated_strict"] = slim(nulls.against(names.start_bound_stat, dd, KINDS, pool))
        for name in CONTROLS:
            nat = load(name, "natural")
            out[name + "_natural"] = slim(nulls.against(names.start_bound_stat, nat, KINDS, pool))
            tk = controls.decorate_starts(nat, "g", rate=1.0, seed=14)
            out[name + "_natural_decorated"] = slim(nulls.against(names.start_bound_stat, tk, KINDS, pool))
            tk = controls.inject_titles(nat, rate=1.0, seed=14)
            out[name + "_natural_titles"] = slim(nulls.against(names.start_bound_stat, tk, KINDS, pool))
    save("start_bound.json", out)


if __name__ == "__main__":
    main()
