#!/usr/bin/env python3
"""Round 14, test 5: the paragraph-first word as a per-paragraph key indicator.
Positive controls first, then Voynich.  Single process (numpy only).
Writes results14/key_indicator.json."""
import datetime
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import controls, keying, keytest  # noqa: E402
from positional import criteria5 as C5  # noqa: E402
from positional.common import CONTROLS, RESULTS, load, load_merged, save  # noqa: E402
from positional.runner import Clock  # noqa: E402


def windows(table, nulls=("stratified", "same_page")):
    out = {}
    for lo, hi in C5.WINDOWS:
        out[f"words_{lo}_{hi if hi < 10 ** 5 else 'end'}"] = keytest.key_test(
            table, keytest.window_select(lo, hi), nulls=nulls)
    out["first_line_rest"] = keytest.key_test(table, keytest.line1_select(True), nulls=nulls)
    out["later_lines"] = keytest.key_test(table, keytest.line1_select(False), nulls=nulls)
    return out


def main():
    log = Clock()
    if not (RESULTS / "criteria5.json").exists():
        save("criteria5.json", {"written": datetime.datetime.now().isoformat(timespec="seconds"),
                                "note": "test-5 criteria, fixed before any test-5 run; tests 1-4 were already known",
                                "z": C5.Z5, "n_perm": C5.N_PERM5, "min_body": C5.MIN_BODY,
                                "windows": C5.WINDOWS, "criteria": C5.CRITERIA5})
    voy = load("voynich_running")
    out = {"controls": {}, "confound": {}, "voynich": {}}
    for name in CONTROLS:
        pse = load(name, "pseudo")
        keys = keying.key_sequence(pse, voy, seed=14)
        c = out["controls"][name] = {}
        variants = {
            "plain": pse,
            "titles_keywords_no_key": keying.apply_keys(pse, keys, "none"),
            "titles_unique_no_key": controls.inject_titles(pse, 1.0, seed=14, mode="replace"),
            "mono": keying.apply_keys(pse, keys, "mono"),
            "vigenere": keying.apply_keys(pse, keys, "vigenere"),
            "vigenere_span10": keying.apply_keys(pse, keys, "vigenere", span=10),
        }
        for lab, tk in variants.items():
            table = keytest.paragraph_table(tk)
            c[lab] = {"whole_body": keytest.key_test(table), "reuse_share": keytest.reuse_share(table)}
            if lab == "vigenere_span10" or (name == "latin_bede" and lab in ("vigenere", "titles_keywords_no_key")):
                c[lab]["windows"] = windows(table)
            log(f"{name} {lab}")
        save("key_indicator.json", out)
    mix = keying.confound_mix(load("latin_bede"), load("latin_caesar"), voy, seed=14)
    out["confound"]["bede_caesar"] = {"whole_body": keytest.key_test(keytest.paragraph_table(mix))}
    mix = keying.confound_mix(load("latin_bede"), load("italian_prose"), voy, seed=14)
    out["confound"]["bede_decameron"] = {"whole_body": keytest.key_test(keytest.paragraph_table(mix))}
    log("confound")
    for lab, tk in (("running", voy), ("merged_spaces", load_merged()),
                    ("currier_A", [t for t in voy if t["cu"] == "A"]),
                    ("currier_B", [t for t in voy if t["cu"] == "B"])):
        table = keytest.paragraph_table(tk)
        out["voynich"][lab] = {"whole_body": keytest.key_test(table), "reuse_share": keytest.reuse_share(table)}
        if lab == "running":
            out["voynich"][lab]["windows"] = windows(table)
        log(f"voynich {lab}")
        save("key_indicator.json", out)
    log("done")


if __name__ == "__main__":
    main()
