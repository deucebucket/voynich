#!/usr/bin/env python3
"""Round 14, step 2: the positional profile (test 1) for Voynich and the controls.
Writes results14/profile.json."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import echo, features, nulls, profile  # noqa: E402
from positional.common import CONTROLS, L, load, load_merged, make_pool, save  # noqa: E402
from positional.runner import Clock, run_profile, slim  # noqa: E402


def main():
    log = Clock()
    out = {"voynich": {}, "controls": {}}
    with make_pool() as pool:
        voy = load("voynich_running")
        F = features.annotate(voy)
        out["voynich"]["affix_sets"] = {"prefix": F["top_pre"], "suffix": F["top_suf"]}
        out["voynich"]["profile"] = run_profile(voy, pool, subsets=profile.VOYNICH_SUBSETS, table=True)
        log("voynich profile")
        out["voynich"]["profile_merged_spaces"] = run_profile(
            load_merged(), pool, subsets=profile.VOYNICH_SUBSETS[:2])
        log("voynich merged")
        out["voynich"]["locus_types"] = slim(nulls.against(profile.locus_stat, voy, ["within_page"], pool))
        out["voynich"]["line_types_all"] = slim(nulls.against(
            profile.linetype_stat, L.load_corpus("voynich_all"), ["within_page"], pool))
        out["voynich"]["edge_echo"] = slim(nulls.against(
            echo.echo_stat, voy, ["same_line_position", "within_line"], pool))
        log("voynich locus, line types, echo")
        save("profile.json", out)
        for name in CONTROLS:
            out["controls"][name] = {}
            for seg in ("natural", "pseudo"):
                tk = load(name, seg)
                out["controls"][name][seg] = run_profile(tk, pool, table=True)
                log(f"{name} {seg}")
            save("profile.json", out)
    log("done")


if __name__ == "__main__":
    main()
