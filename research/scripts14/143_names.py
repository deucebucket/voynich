#!/usr/bin/env python3
"""Round 14, step 3: name-likeness (test 2) for Voynich and the controls.
Writes results14/names.json and results14/candidates.json (word strings only)."""
import pathlib
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import decoration, labels, names, nulls  # noqa: E402
from positional.common import CONTROLS, L, load, load_merged, make_pool, par_ids, save  # noqa: E402
from positional.runner import Clock, run_profile, slim  # noqa: E402

POS = ("P_first", "L_first_nonpi", "ALL")


def candidates(voy, voy_all):
    """Statistically title/name-like items, as strings.  No meaning is implied."""
    cnt = Counter(t["w"] for t in voy)
    pid = par_ids(voy)
    body = defaultdict(Counter)
    for t, p in zip(voy, pid):
        body[p][t["w"]] += 1
    echo = [{"word": t["w"], "paragraph": p, "count_in_paragraph": body[p][t["w"]],
             "corpus_count": cnt[t["w"]]}
            for t, p in zip(voy, pid) if t["pi"] and body[p][t["w"]] > 1]
    pic = Counter(t["w"] for t in voy if t["pi"])
    repeat_starts = [{"word": w, "paragraph_starts": c, "corpus_count": cnt[w]}
                     for w, c in pic.most_common() if c >= 2]
    only_starts = [{"word": w, "paragraph_starts": c} for w, c in pic.most_common()
                   if c >= 2 and cnt[w] == c]
    return {"paragraph_first_recurring_in_own_paragraph": echo,
            "words_starting_two_or_more_paragraphs": repeat_starts,
            "words_found_only_at_paragraph_starts_twice_or_more": only_starts,
            "rare_label_words_in_same_page_text": labels.matches(voy_all)}


def main():
    log = Clock()
    out = {"voynich": {}, "controls": {}}
    with make_pool() as pool:
        voy, voy_all = load("voynich_running"), L.load_corpus("voynich_all")
        v = out["voynich"]
        v["dispersion"] = slim(nulls.against(
            names.dispersion_stat, voy, ["global", "within_section", "within_page"], pool))
        v["echo_pi"] = slim(nulls.against(
            names.echo_stat_pi, voy,
            ["within_page", "same_line_position", "pi_swap_section", "global"], pool))
        log("voynich dispersion, echo")
        v["labels"] = {
            "paragraph_text_within_section": labels.label_match(voy_all),
            "paragraph_text_any_page": labels.label_match(voy_all, within_section=False),
            "all_text_within_section": labels.label_match(
                voy_all, text_types=("paragraph", "circle", "radius")),
        }
        log("voynich labels")
        v["decoration_test"] = decoration.decoration_test(voy)
        v["decoration_test_merged_spaces"] = decoration.decoration_test(load_merged())
        for cu in "AB":
            v[f"decoration_test_currier_{cu}"] = decoration.decoration_test(
                [t for t in voy if t["cu"] == cu])
        glyphs = decoration.enriched_glyphs(voy)
        for mode, gen in (("strict", False), ("generous", True)):
            dd = decoration.dedecorate(voy, glyphs, generous=gen)
            v[f"profile_dedecorated_{mode}"] = run_profile(dd, pool, positions=POS)
        log("voynich decoration")
        save("candidates.json", candidates(voy, voy_all))
        save("names.json", out)
        for name in CONTROLS:
            c = out["controls"][name] = {}
            nat, pse = load(name, "natural"), load(name, "pseudo")
            c["dispersion_natural"] = slim(nulls.against(
                names.dispersion_stat, nat, ["global", "within_page"], pool))
            c["dispersion_pseudo"] = slim(nulls.against(
                names.dispersion_stat, pse, ["global", "within_page"], pool))
            c["echo_pi_natural"] = slim(nulls.against(
                names.echo_stat_pi, nat,
                ["within_page", "same_line_position", "pi_swap_section", "global"], pool))
            c["decoration_test_natural"] = decoration.decoration_test(nat)
            c["decoration_test_pseudo"] = decoration.decoration_test(pse)
            log(name)
            save("names.json", out)
    log("done")


if __name__ == "__main__":
    main()
