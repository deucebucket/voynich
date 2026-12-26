#!/usr/bin/env python3
"""Round 15b pre-registration.  Written to results15b/criteria.json BEFORE any Voynich number
of this round is computed (the 10b Voynich corpus is not touched by this script).
Refuses to overwrite an existing criteria.json."""
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results15b" / "criteria.json"

C = {
    "round": "15b",
    "issue": "#76 (rerun with the design fixes of round 15); Americas question: #110",
    "status": "pre-registered before any 10b Voynich battery number; scripts15/ and results15/ untouched",
    "feature_set": {
        "used": "F1-F7 and F9 (eight families, equal family weight 1/8, equal split inside a family)",
        "dropped": "F8 hapax by line position (pure noise for languages laid on pseudo-lines; round-15 diagnosis)",
        "features_zero_weight": ["hap_li", "hap_lf"],
        "implementation": "scripts15/world.rank.family_weights(F8) -- weights renormalised by sum(w) inside world.rank.dist",
        "scaling": "s_k = sample sd (ddof=1) of feature k over the untransformed primary-scheme base pool at the same "
                   "corpus size (world.rank.scale).  Voynich, transformed and alternate-scheme corpora do not enter s_k.",
    },
    "corpus": {
        "voynich": "lib10.load_corpus('voynich_running', version='10b'), 35,070 tokens, 207 pages (REPORT10b_CORPUS_FIX.md)",
        "matched_size_decision": "KEEP 34,873 BY TRUNCATION: the 10b running text is cut to its first 34,873 tokens in "
                                 "manuscript order (the tail 197 tokens are dropped).  Reason: the four round-10 "
                                 "controls (Bede, Caesar, Dante, Decameron) were deliberately not rebuilt in 10b and "
                                 "are exactly 34,873 tokens, so 35,070 would exclude them from the full-size pool.  "
                                 "Every language corpus is laid on the skeleton (pages, line lengths, paragraph starts) "
                                 "of this truncated 10b text, so Voynich and languages share one layout.",
        "language_pool": "the 41 base corpora and 10 alternate schemes of data15/manifest15.json, unchanged; data15/corpora "
                         "is read as is.  Full size 34,873 (35 base corpora), mid size 20,000 (all 41), control size "
                         "10,000 per half (41 base corpora with >= 20,000 words).",
        "new_languages": {
            "kaqchikel_annals": "Annals of the Cakchiquels (colonial Kaqchikel Maya, 16th c.), Gaskell and Bowern 2022 "
                                "text file.  About 15.6k words: too short for the full or mid tier and for a "
                                "two-halves control (needs 20,000).  Used ONLY in a 10,000-token ranking tier (its first "
                                "10,000 words) against the interleaved 10,000-token samples of the pool, with no "
                                "positive control of its own; reported as exploratory.",
            "nican_mopohua": "Nican Mopohua (colonial Nahuatl), about 3.3k words: below any usable size, NOT run.  "
                             "Modern Nahuatl (nahuatl_nt, 63k+ words) stays in the pool as before.",
        },
    },
    "control_split": {
        "rule": "Interleaved by blocks.  Language corpus of N words (N capped at 80,000 at build): 20 blocks of 1,000 "
                "consecutive words, block i starting at word i*floor(N/20); even-indexed blocks form sample A, "
                "odd-indexed blocks sample B (10,000 words each; both cover the same texts).  Voynich (34,873 tokens "
                "in manuscript order, 207-page layout kept): the same 20 blocks, block i starting at the first PAGE "
                "boundary at or after token i*floor(N/20) and taking whole pages until it holds >= 1,000 tokens; even "
                "blocks A, odd blocks B, each then cut to its first 10,000 tokens.",
        "query": "B (held out) is ranked against the A samples of all base corpora plus Voynich's A.",
        "pool": "every base corpus with >= 20,000 words (41), scale from their A samples",
    },
    "pass_bar": {
        "primary": "top-1 >= 0.90 AND top-3 >= 0.97 AND Voynich's B sample nearest its own A sample (rank 1 among "
                   "the 41 language A samples plus Voynich A)",
        "also_reported": "the round-15 bars top-1 >= 0.80, top-3 >= 0.95; and the same-language-lenient top-1",
        "if_fail": "all rankings are reported NOT CERTIFIED",
    },
    "thresholds": {
        "tau": "the largest full-size distance between two different texts of one language in the pool (Bede/Caesar, "
               "Dante/Decameron, Greek NT/Herodotus), computed with the weights above; an item is a statistical "
               "neighbour only if D <= tau",
        "rank_resolution": "the top item is resolved if it is rank 1 in >= 70% of bootstrap replicates",
        "script_dominated": "d(primary, alternate scheme) > median nearest-neighbour distance between different languages",
    },
    "bootstrap": {
        "method": "page SUBSAMPLING WITHOUT REPLACEMENT: each replicate keeps a random 80% of the pages (no page twice) "
                  "of Voynich and, independently, of each compared item; within-page-shuffled and glyph-shuffled "
                  "versions of the full corpus are cut to the same pages, so every replicate has one shuffle per null",
        "replicates": 60,
        "caveat_fixed": "round 15 resampled pages with replacement, which duplicated pages and lowered TTR and hapax share",
        "ranks": "within each replicate b the items are ranked by distance to Voynich replicate b; full-size point scale s_k is kept",
    },
    "run": {
        "nulls": "30 seeds per null (within-page word shuffle, glyph-within-word shuffle), lib10.null_dist",
        "transforms": "all 9 round-15 transforms on every base corpus with >= 34,873 tokens, full size",
        "romanization_sensitivity": "the 10 alternate-scheme pairs of round 15, full size (mid not repeated)",
        "compute": "CPU only, at most 4 worker processes, one thread each",
    },
    "no_claims": "A nearest item is a neighbour in a space of eight feature families.  It is not a reading and not a language identification.",
}

if OUT.exists():
    sys.exit("criteria.json exists; not overwriting")
OUT.parent.mkdir(exist_ok=True)
json.dump(C, open(OUT, "w"), indent=1)
print("wrote", OUT)
