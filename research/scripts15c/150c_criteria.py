#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 15c pre-registration (written before any Americas battery number; Voynich 10b numbers at
full/even/mid are reused from results15b and were already known)."""
import json, pathlib, sys
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results15c" / "criteria.json"
C = {
 "round": "15c", "issue": "#76 and #110 (Owner's Americas question)",
 "reuse": "Everything of round 15b unchanged: features F1-F7 and F9 (F8 weight 0), equal family weights, 10b Voynich "
          "truncated to 34,873 tokens, language corpora laid on that skeleton, interleaved control split, tau rule "
          "(largest distance between two texts of one language among Bede/Caesar, Dante/Decameron, Greek NT/Herodotus), "
          "rank rule (resolved if rank 1 in >= 70% of bootstrap replicates), 30-seed nulls, 80%-without-replacement "
          "bootstrap with 60 replicates, CPU only, 4 workers.  The 15b feature vectors of the 41 old corpora, the 9 "
          "transforms and the Voynich vectors/bootstrap replicates are read from results15b (read only); they are "
          "deterministic, so recomputation would give the same numbers.",
 "pool": {"full": "35 round-15b full-size languages + every Americas corpus with usable=true in data15/manifest15_americas.json "
                  "(60; all have >= 34,873 tokens after the 80,000 cap).  95 corpora.",
          "tier_20k": "all 41 round-15b base corpora (the 6 under 34,873 tokens go here as in 15b) + the 60 usable Americas corpora "
                      "(first 20,000 tokens) + the OCR corpus kiche_popol_vuh_1861_ocr (33,094 tokens, CER 5.6%, label BORDERLINE).",
          "no_corpus_between": "No usable Americas corpus lies between 20,000 and 34,873 tokens, so the 20k tier adds only the 60 + Popol Vuh.",
          "scale": "s_k = sample sd of each feature over the untransformed ENLARGED pool at the same size (the 15b rule applied to the "
                   "enlarged pool).  tau is recomputed with that scale.  For reference the 15b-pool scale is also reported (should reproduce 15b)."},
 "ocr_tier": {"rule": "OCR corpora are exploratory: 3 corpora (kiche_popol_vuh_1861_ocr, quechua_ollanta_tschudi_1875_ocr, "
                      "nahuatl_cantares_brinton_1887_ocr).  Popol Vuh enters the 20k tier (borderline).  Ollanta (5,489) and Cantares "
                      "(5,291) are too short for 20k: a 5,000-token tier ('k5'), in which every pool corpus is cut to its first 5,000 words "
                      "and Voynich is three seeded page sets of about 5,000 tokens.  No bootstrap and no positive control for the k5 tier; "
                      "reported with the clean modern relatives alongside (same tier) to show the OCR-vs-clean gap.",
             "never_in_the_certified_pool": True},
 "control": {"rule": "Interleaved-split positive control re-run on the enlarged pool: every base corpus with >= 20,000 words "
                     "(41 old + 60 Americas = 101 corpora); sample B queried against all A samples + Voynich A.",
             "bars": "top-1 >= 0.90 AND top-3 >= 0.97 AND Voynich B nearest its own A (unchanged).",
             "also_reported": ["family-level top-1 (nearest A sample belongs to the same family as the query)",
                               "lenient top-1 (same language: nt/ot of one language, Latin/Latin, Italian/Italian, Greek/Greek, Coptic/Coptic)",
                               "misses with their nearest corpus"],
             "if_fail": "Rankings still computed but labelled NOT CERTIFIED; family-level and lenient figures reported beside the failure."},
 "families": "Family label per corpus from the manifests (Quechuan, Aymaran, Tupi-Guarani, Uto-Aztecan, Mayan, Mapudungun (Araucanian), "
             "Panoan, Arawakan, Jivaroan, Tucanoan, ... and the Old World families).  Reported: nearest variety, nearest family "
             "(family of the nearest item and best-variety-per-family table), family mean D.  The Nahuatl varieties and the 15b "
             "nahuatl_nt are Uto-Aztecan.  Araucanian = the Mapudungun isolate row.",
 "bible_effect": {"bible_derived": "Old World: every 15b corpus built from a Bible translation (german_luther, czech_kralice, hungarian_bible, "
                                    "basque_1571, romani_nt, hindi_bible, syriac_peshitta, turkish_bible, coptic_bohairic, korean_bible, kannada_bible, "
                                    "vietnamese_bible, malay_indonesian, nahuatl_nt, kabyle_nt) ; Americas: all *_nt and *_ot ebible corpora "
                                    "(nahuatl_axolotl is mixed and counted as non-Bible but flagged).  Americas non-Bible: the four Wikipedia corpora "
                                    "+ axolotl.",
                   "checks": ["mean pairwise D within Americas-Bible, within Old-World-Bible, between the two, and each against Old-World non-Bible",
                              "each Americas variety's D to the nearest Old-World Bible corpus vs its D to the nearest non-Bible Old-World corpus",
                              "Voynich D: mean over Bible-derived vs non-Bible corpora in the pool, and the F7 (repeated n-gram) family share of D",
                              "ranking of Voynich with every Bible-derived corpus removed from the pool (sensitivity)",
                              "same-language Bible vs Wikipedia pairs (Quechua, Aymara, Guarani, Nahuatl) vs the median between-family distance"]},
 "transforms": "The same 9 (none + 8) on (a) the 12 Americas corpora with the smallest full-size D and (b) the nearest variety of every other "
               "Americas family, full size.  Pairs are ranked together with the 15b 35 x 9 pairs.",
 "bootstrap": "Voynich replicates and the 35 old-language replicates from results15b/boot_full.jsonl; new replicates for the Americas varieties "
              "with the 30 smallest full-size D and for the language+transform pairs among the 25 smallest pair distances that are new.",
 "no_claims": "A nearest item is a neighbour in a space of eight feature families.  It is not a reading and not a language identification.",
}
if OUT.exists():
    sys.exit("criteria.json exists; not overwriting")
json.dump(C, open(OUT, "w"), indent=1)
print("wrote", OUT)
