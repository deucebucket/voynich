#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Stage 0: pass/fail criteria, written before any endpoint is scored.  Never overwritten."""
import sys, json, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gallows17 import config as C

CRITERIA = {
    "issue": 96,
    "prediction_verbatim": "[project hypothesis, see Research Questions in the ledger]",
    "population": "paragraph-initial lines on mapped pages whose first words pass the prefix check "
                  "(seg_ok, n_valid >= 2), whose first word contains a gallows, and whose top stroke was traced",
    "extended": f"length (leg to rightmost ink of the top structure) >= {C.EXTENDED_MIN} line heights",
    "hit": f"right endpoint x within the ink extent of the NEXT word's first written symbol, +- {C.TOL_PX} px "
           "(full Yale resolution; about 0.08 line heights, two pen widths)",
    "null_a": "endpoint uniform between (leg + the shortest length observed in the population) and the right end of the line",
    "null_b": "lengths, in line heights, swapped between paragraphs and re-applied from each paragraph's own leg",
    "n_perm": C.N_PERM,
    "verdict": {
        "deciding_set": f"the extended strokes if there are at least {C.MIN_N_SUBSET} of them, otherwise all traced strokes; both are reported",
        "PASS": f"hit rate above BOTH nulls, one-sided p < {C.ALPHA} each",
        "FAIL": "hit rate not above both nulls at one-sided p < 0.05",
        "INCONCLUSIVE": "anything between",
    },
    "positive_control": {
        "endpoint": f"synthetic strokes found in >= 80% of trials, and >= 80% of the found endpoints within {C.TOL_PX} px of the truth",
        "span_test": f"a synthetic set aligned to the next word's first glyph passes the verdict rule (p < {C.ALPHA}, both nulls); "
                     "a synthetic set with random endpoints does not (p > 0.05 on null b)",
        "core": "synthetic overlines ending exactly at the core/ending boundary: the glyph-resolution span ends at that boundary in >= 70% of found strokes",
        "crossing": "synthetic strokes through a chosen glyph class are classified 'crossed' in >= 70% of trials, and strokes clear above are called crossed in <= 10%",
    },
    "length_model": "content is credited only if its grouped (by page) cross-validated MAE is at least 10% below the style model's, "
                    "with a paired bootstrap 95% interval for the difference excluding zero",
    "scope_marker": {
        "boundary": f"span ends at a word gap or just before one of {list(C.ENDINGS)} more often than endpoints redrawn "
                    "uniformly at glyph resolution within the same span range; p < 0.01",
        "recurrence": "share of spanned glyph sequences that recur in another paragraph's span, against equal-length segments from the same lines; p < 0.01",
        "composition": "ending-glyph share of spanned vs unspanned parts of the same words, against the same redraw null; p < 0.01",
        "hooks": "hooked ends at such boundaries, same null; glyph classes just outside the hook against the glyphs available in the span range; p < 0.01",
    },
    "crossing": "glyph-type concentration of crossings against a null that keeps every stroke and shuffles the glyphs under it within the line; p < 0.01. "
                "Built-in construction bars (standard for the glyph type on its page) are not counted as crossings.",
    "elongation": "ascender height relative to the page median of its glyph type; paragraph-start and first-line effects are reported with free space above as a covariate",
    "small_counts": "any test with fewer than 20 cases is reported descriptively, without a verdict",
    "constants": {k: getattr(C, k) for k in ("TOL_PX", "EXTENDED_MIN", "MIN_N_SUBSET", "N_PERM", "ALPHA", "WORD_GAP", "WORD_GAPS_ALT",
                                             "PREFIX_K", "PREFIX_FIT", "HOOK_DROP", "HOOK_RISE", "CROSS_TOUCH_PX", "CROSS_ABOVE_PX")},
}


def main():
    C.RESULTS.mkdir(parents=True, exist_ok=True)
    f = C.RESULTS / "criteria.json"
    if f.exists():
        print("criteria.json exists; not overwritten")
        return
    CRITERIA["written"] = datetime.datetime.now().isoformat(timespec="seconds")
    f.write_text(json.dumps(CRITERIA, indent=1))
    print("wrote", f)


if __name__ == "__main__":
    main()
