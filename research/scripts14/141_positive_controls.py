#!/usr/bin/env python3
"""Round 14, step 1: positive controls (criteria P1, P2, P3 and the planted cases for
N2, N3, N4).  Writes results14/positive_controls.json."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import controls, decoration, echo, labels, names, nulls  # noqa: E402
from positional.common import CONTROLS, load, make_pool, save  # noqa: E402
from positional.runner import PC_POS, Clock, run_profile, slim  # noqa: E402

TITLE_RATES = (1.0, 0.5, 0.25, 0.1)
DECOR_RATES = (1.0, 0.5, 0.25)
DECOR_GLYPH = "g"
LABEL_Q = (0.0, 0.1, 0.3)


def dec_slim(d):
    keep = ("n_target", "del", "sub", "front", "edit", "enriched_glyphs", "once_pi_raw",
            "once_line_first_nonpi", "once_pi_dedecorated_strict", "excess_removed_strict",
            "once_pi_dedecorated_generous", "excess_removed_generous", "pi_with_enriched_glyph")
    return {k: d[k] for k in keep}


def main():
    log = Clock()
    out = {"titles": {}, "decoration": {}, "rhyme": {}, "labels": {}, "title_echo": {}}
    with make_pool() as pool:
        for name in CONTROLS:
            nat, pse = load(name, "natural"), load(name, "pseudo")
            # P1 titles
            res = {}
            for rate in TITLE_RATES:
                tk = controls.inject_titles(nat, rate=rate, seed=14, mode="insert")
                res[f"natural_insert_{rate}"] = {"profile": run_profile(tk, pool, positions=PC_POS)}
                if rate == 1.0:
                    res[f"natural_insert_{rate}"]["decoration_test"] = dec_slim(decoration.decoration_test(tk))
                tk = controls.inject_titles(pse, rate=rate, seed=14, mode="replace")
                res[f"pseudo_replace_{rate}"] = {"profile": run_profile(tk, pool, positions=PC_POS)}
                if rate == 1.0:
                    res[f"pseudo_replace_{rate}"]["decoration_test"] = dec_slim(decoration.decoration_test(tk))
                log(f"{name} titles rate {rate}")
            out["titles"][name] = res
            # N2 planted: titles echoed once in the body with probability 0.5
            ek = ["within_page", "same_line_position", "pi_swap_section"]
            tk = controls.inject_titles(nat, rate=1.0, seed=14, mode="insert", echo=0.5)
            out["title_echo"][name] = {
                "echo_0.5": slim(nulls.against(names.echo_stat_pi, tk, ek, pool)),
                "echo_0.5_profile": run_profile(tk, pool, positions=PC_POS),
                "no_titles": slim(nulls.against(names.echo_stat_pi, nat, ek, pool))}
            log(f"{name} title echo")
            # P3 decoration
            res = {}
            for rate in DECOR_RATES:
                tk = controls.decorate_starts(nat, DECOR_GLYPH, rate=rate, seed=14)
                res[f"natural_{rate}"] = {"profile": run_profile(tk, pool, positions=PC_POS),
                                          "decoration_test": dec_slim(decoration.decoration_test(tk))}
                tk = controls.decorate_starts(pse, DECOR_GLYPH, rate=rate, seed=14)
                res[f"pseudo_{rate}"] = {"profile": run_profile(tk, pool, positions=PC_POS),
                                         "decoration_test": dec_slim(decoration.decoration_test(tk))}
                log(f"{name} decoration rate {rate}")
            out["decoration"][name] = res
            # P2 rhyme detector on every control, natural and pseudo lines
            rk = ["same_line_position", "within_line"]
            out["rhyme"][name] = {
                "natural": slim(nulls.against(echo.echo_stat, nat, rk, pool)),
                "pseudo": slim(nulls.against(echo.echo_stat, pse, rk, pool))}
            log(f"{name} rhyme")
            # N3 planted labels (pseudo pages are consecutive chunks of text)
            out["labels"][name] = {
                f"q_{q}": labels.label_match(controls.plant_labels(pse, q=q, k=5, seed=14),
                                             within_section=False) for q in LABEL_Q}
            log(f"{name} labels")
            save("positive_controls.json", out)
    log("done")


if __name__ == "__main__":
    main()
