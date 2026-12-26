#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Stage 0: pass/fail criteria, written BEFORE any real-pair statistic is computed."""
import sys, json, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ghost16 import config as C

CRITERIA = {
    "issue": 79,
    "written": datetime.datetime.now().isoformat(timespec="seconds"),
    "owner_words": "[project hypothesis, see Research Questions in the ledger]",
    "definitions": {
        "alpha": "share of the partner page's darkness that appears on the host (regression slope); "
                 "fine = pen strokes, coarse = paint/stain scale",
        "page_detected": "z of r_fine or r_coarse against the same host paired with 12 wrong-leaf decoys "
                         "(registered by the same search) > 3",
        "line_density": "coverage * excess: mean ghost darkness per pixel of the line band, own strong ink excluded",
    },
    "positive_control": {
        "pass": "at alpha = 0.08 (8% of donor darkness) page-level detection >= 90% of trials with false-positive "
                "rate at alpha = 0 <= 10%, AND line-level AUC (ghosted vs clean lines) >= 0.80 at alpha = 0.16",
        "detection_limit": "smallest tested alpha with page detection >= 90% (reported separately for fine and coarse)",
        "fail_consequence": "if the control fails, no negative result below is interpretable",
    },
    "line_mapping": {
        "use_page_if": "page is a simple (non-foldout) image, all its transcription lines are type 'paragraph', "
                       "and the number of image-detected lines equals the number of transcription lines",
        "sanity": "on used pages, detected line ink length must rank-correlate with transcription char_count "
                  "(median within-page Spearman >= 0.5); otherwise the mapping is not trusted",
    },
    "H1_uncertain_readings_follow_ghosts": {
        "flags": ["uncertain ('?')", "illegible", "alternates ([a:b])", "uncertain_space (comma)"],
        "test": "within-page shuffle of flags over lines (1000 seeds), statistic = covariance of flag and line ghost "
                "density; plus page-level Spearman of flag rate per 100 glyphs vs page alpha (1000 permutations)",
        "supported": "z >= 3 in the line-level test for '?' or alternates on fine-scale density (Bonferroni-safe for "
                     "the ~16 line tests run) AND the page-level test in the same direction with p < 0.05",
        "not_supported": "all line-level |z| < 2 while the positive control passes",
        "inconclusive": "anything in between",
    },
    "H2_retouched_folios": {
        "testable": "retouched folios that are simple images with a registered leaf partner",
        "test": "mean rank of the retouched folios on (a) page alpha/z, (b) ink-overlap excess (host strong ink "
                "lying on mirrored partner ink vs partner slid along the rows) against 10000 random page subsets",
        "supported": "permutation p < 0.01 on ink-overlap excess (tracing) -- low power stated, n <= 5",
        "not_supported": "p > 0.10 on both",
    },
    "offset_search": {
        "test": "each page's host signal against every other page's mirrored image over rotation -45..45 deg and "
                "scale 0.95..1.05; score = peak NCC; null = the distribution over all wrong pages (shuffled-page null)",
        "report": "pairs whose best partner is not the current neighbour with robust z >= 6 over the page's own "
                  "all-partner distribution; fewer than that is 'no evidence', not 'no offsets'",
    },
    "constants": {k: getattr(C, k) for k in ("SCALE", "T_INK", "INK_DILATE", "CLOSE_K", "COARSE_SIGMA",
                                             "PARTNER_BLUR", "N_DECOYS", "SEED")},
}

if __name__ == "__main__":
    C.RESULTS.mkdir(exist_ok=True)
    out = C.RESULTS / "criteria.json"
    if out.exists():
        print("criteria.json already exists; not overwriting (criteria are fixed before the run)")
    else:
        out.write_text(json.dumps(CRITERIA, indent=1))
        print("wrote", out)
