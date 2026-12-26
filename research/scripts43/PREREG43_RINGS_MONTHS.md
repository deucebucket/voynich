> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 43 preregistration: ring-text matching between wheels (#182) and zodiac month-name offsets (#124)

Written 2026-11-21 before any round-43 measurement. Looked at before writing: the list of circle/radius lines per page in `data/eva_words.jsonl` (counts and first/last words only for orientation), the month table and dialect notes in `docs/history/sources/voynich_nu/writing.txt`, `docs/history/physical-evidence.md` 9.1, `data24/later_writings.json`. Deviations go in a dated "Deviations" section of the report.

## The project owner's words (verbatim, issue #182)

> [project hypothesis, see Research Questions in the ledger]

Round 39 found only f57v has empty ruled bands (geometry). This round does the text comparison it did not run. No meaning is assigned to any word.

## Part A. Ring text

Data: `data/eva_words.jsonl`, `line_type == circle` (one ZL line = one ring), words as transcribed (@-codes kept as tokens). Rings with fewer than 5 words are dropped. A wheel = page_id. Primary set excludes the two single-letter rings of f57v (`f57v:3`, `f57v:5`); a sensitivity run includes them. Radius lines (`@Ri/@Ro`, one word or a few per spoke) are a secondary set: per wheel, spokes in line order form one run.
"Rare" words = not among the 30 most frequent ring words. Units = EVA glyph units (cth ckh cph cfh ch sh qo as one unit).

Null for S1-S4: pool all ring tokens of the set, permute, re-deal into rings with the original ring lengths; 2,000 shuffles, seed 43. One-sided p = (1 + #null >= obs) / (1 + N); z from null mean/sd. Alpha 0.005 per preregistered statistic (about 9 statistics).

Statistics:
- S1 shared rare types: sum over unordered wheel pairs of the number of rare word types in both wheels.
- S2 one-glyph variants: number of distinct rare type pairs (a, b), unit edit distance exactly 1, both at least 4 units, occurring in at least two different wheels (a in one wheel, b in another).
- S3 shared ordered runs: number of distinct word bigram types (R2) and trigram types (R3) occurring in two or more wheels; longest exact run shared by two rings of different wheels (Lmax), ring read cyclically.
- S4 complementary wheels: for each pair of rings from different wheels, longest cyclic common run forward (F) and against the reversed ring (Rv); statistics: max Rv, number of ring pairs with Rv >= 3, and for ring pairs whose lengths differ by at most 2, the maximum positional exact-match count over cyclic shifts and both directions. Also folio pairs (same folio recto/verso, e.g. f68r*/f68v*): S1 summed over same-folio wheel pairs versus the null.
- S5 openers: for each ring, first word. (a) share of openers whose first two units are o+t or o+k ("ot/ok"), for zodiac rings (f70v-f73v) and for non-zodiac rings separately; (b) the modal first-two-unit prefix share among non-zodiac openers. Null: for each ring one word drawn uniformly from that ring (10,000 draws). Same for closers (last word) as a symmetry check. Zodiac ring openers are also compared with the star-label openers (`&Lz`) for context only.
- S6 puzzle pieces for f57v letter rings: longest run of consecutive single-unit words in the f57v letter rings; search the whole running text and all labels for any run of at least 5 consecutive single-letter words in the same order (with a one-position slack not allowed).

Controls (must pass before quoting S1-S5):
- Positive: plant a 6-word run copied from one real ring into a ring of a different wheel (20 plants, different seeds): S3 Lmax must reach >= 6 and p < 0.005 in at least 18 of 20. Plant the same run reversed: S4 Rv must reach >= 6. Plant ot/ok openers in all non-zodiac rings: S5a p < 0.005.
- Negative: 100 shuffled replicates scored against 500 fresh shuffles: share of replicates with p < 0.01 must be at most 0.03 for S1, S3 R2, S4 max Rv.
If a positive control fails, the test is reported as not informative.

## Part B. Month names

Data: the 12 readings (`data24/later_writings.json`, Zandbergen's table): Pisces mars, Aries aberil (x2), Taurus may (x2), Gemini jong, Cancer iollet, Leo augst, Virgo septe(m)b(r), Libra octe(m)bre, Scorpio nove(m)bre, Sagittarius decebre. Sign numbered Aries 1 ... Pisces 12.
Compute: sun ecliptic longitude (Meeus ch. 25 low-precision formula, accurate to about 0.01 degree) for each year 1404-1438, find the sign ingress instants, express in the Julian calendar (and, for comparison, Gregorian proleptic). For each sign and each convention give the predicted month and the offset (written month minus convention month):
 (a) Julian solar ingress, month in which the sign starts; month in which it ends; month holding most of its days;
 (b) the same under Gregorian/modern dates (ingress about 20 March);
 (c) the scribal "sign starts / ends" by the nominal 30-degree-per-month schema (Aries = March, as in Books of Hours calendar pages).
Report the sign-to-month ordinal offset for each of the 10 pairs and which convention gives constant offset 0 for all 10. Sources are cited as found; unverified claims are labelled. Dialect notes (jong, iollet, aberil, augst) are summarised from Zandbergen and Sauvaget with source dates and labelled as the sources' claims.
