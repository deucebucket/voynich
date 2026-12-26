> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 50 preregistration: verse, chant or refrain signatures

Written 2026-11-21, before any round-50 measurement on Voynich. Refs #100 (verse, chant, refrain) and #87 (music). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Verse signature" below means only a measurable line or stream property that real verse, chant or litany texts show and prose does not.

## The question (the project owner, verbatim)

Issue #100:

> [project hypothesis, see Research Questions in the ledger]

Issue #87:

> [project hypothesis, see Research Questions in the ledger]

## Already known (not new measurements)

- Issue #100 probe: Dante with real verse lines rhymes at gap 2 (64.8% vs 3.0% null); Voynich gap 1 and gap 2 at 1.01 of a within-page line shuffle; 0 of 4,044 lines repeat exactly.
- Round 19/20: Voynich has no refrain (R 1.15, z +1.0), doubles words within lines (1.29, z +4.4), depletes cross-line repeats (z -3.9) and has a line-final -m/-y class. Litany refrain is detected on natural lines (R z +27) and partly on the Voynich skeleton (R z +5).
- Voynich lines are page-width lines that wrap at the margin and around drawings. A real poem written as prose would lose its line-end signals. This round therefore also asks which verse signals survive prose layout.

## Corpora

All in the lib10 token format. Voynich = `lib10.load_corpus("voynich_running", version="10b")` (paragraph text, own lines and pages).

**Positive (verse, chant, refrain), natural lines:**
- `dante_nat`: `italian_dante` with `seg="natural"` (verse line = line, canto = page; terza rima, hendecasyllables). Primary positive for rhyme and meter.
- `hymns_nat`: `data20/genres20.json` `hymns_core` natural lines (Ambrose, Notker sequences, Hildegard, Stabat Mater). Secondary positive for meter.
- `psalms_nat`: data20 `psalms` natural (one verse per line). Chant text (psalmody), unrhymed, unmetrical; reported.
- `litany_nat`: data20 `litany_all` natural. Primary positive for refrain.
- Simulated: `sim_resp` (responsorial): Bede on the Voynich skeleton with every second line of each page replaced by one of 4 fixed short responses (words drawn from Bede, 2-4 words, fixed at seed 50), the other lines left as Bede. Primary positive for alternation. `sim_melisma`: Bede on the Voynich skeleton with a vowel run planted in 30% of line-final words (the last vowel of the word repeated to a run of 3; words without a vowel untouched; seed 50). Primary positive for melisma placement.

**Verse laid out as prose (the layout question):** each of dante, hymns, psalms and litany in two prose layouts:
- `*_pseudo`: the word stream on the Voynich page/line skeleton (words per line from Voynich; `lib10` pseudo segmentation for Dante, data20 `tokens_pseudo` for the others).
- `*_width`: the word stream re-wrapped to Voynich line WIDTHS: Voynich line widths in units (sum of word units + one per space), pages shuffled with seed 50, each target width scaled by (mean units per word of the text) / (mean units per word of Voynich); words are added greedily while the scaled width is not exceeded (at least one word per line).

**Negative (prose and fakes):** `bede_pseudo` (`latin_bede` pseudo), `bede_width`, `bede_nat` (`latin_bede` natural: sentence = line), `italian_prose` (pseudo), `enc_bede` (`lib10.substitution_encrypt` of Bede pseudo, seed 1), `timm` (`sf23.nulls.timm_tokens` on the Voynich skeleton, seed 50), `voy_shuf` (Voynich words shuffled within page, seed 20261117).

## Syllable proxy

The brief asked for vowel-like glyph classes "from round-1 clustering"; no such class exists in rounds 1-10 (checked: no script or report defines one). Fixed instead: **Sukhotin's algorithm** run on each corpus's own words (symmetric adjacency counts of distinct units inside words, iteratively take the unit with the largest positive row sum as a vowel and subtract twice its adjacencies). Syllables of a word = number of maximal runs of vowel units, minimum 1. The vowel sets are reported. Sanity check (must hold before meter is read): on Latin and Italian, Sukhotin's vowel set contains a, e, i, o.

## Measures

Same-page rule: pairs never cross a page. Lines with fewer than 2 words are dropped from line-length statistics.

**M1 rhyme (line-final).** For gap g in {1, 2, 3}: rate_g = share of same-page line pairs (l, l+g) whose last words differ and end in the same 2 units (pairs where either last word has < 2 units are excluded). Null: line order permuted within page. Secondary: final-1-unit version; AABBA (limerick: lines 1, 2, 5 share the ending and 3, 4 share another) count over 5-line windows; for Voynich, rhyme between the last words of consecutive paragraphs (null: paragraph order within page).

**M2 meter.** CV_s = sd / mean of per-line syllable counts, CV_g = same for unit (glyph/letter) counts. Null: words shuffled within page (each line keeps its word count). r_s = CV_s / null mean of CV_s, r_g likewise. Primary statistic **D = r_g - r_s** (verse regulates syllables more than letters; width-fitted prose regulates letters more than syllables), null distribution of D from the shuffled texts (each seed's CVs divided by the null means). Secondary: r_s alone; lag-1 and lag-2 autocorrelation of line syllable counts within page (null: line order within page), which shows alternating long/short line patterns.

**M3 refrain.** (a) Anchored: number of same-page line pairs with gap 1-8 that share the same first two words or the same last two words (lines of >= 3 words). Null: words shuffled within page. Secondary: modal-gap share among those pairs (periodicity), reported descriptively. (b) Stream (layout-free): share of tokens covered by a word 3-gram that occurs at least twice on the same page (3-grams inside one page, no `brk`, lines ignored). Null: words shuffled within page.

**M4 chant syllable repetition (melisma-like runs).** Run word = a word containing a run of >= 3 identical units (eee, iii, ...). Primary: line-final enrichment E = P(line-final | run word) / P(line-final); null: words shuffled within line (tests position inside the line). Secondary: the same for line-initial; doubled-unit (run >= 2) words line-final; and the rate of run words vs a glyph-within-word shuffle (descriptive: says whether runs exceed word composition, not where they sit). Also secondary: share of same-line adjacent identical word pairs ([project hypothesis, see Research Questions in the ledger]) that end a line, null within-line shuffle.

**M5 responsorial alternation.** A = mean over same-page line triples of J(l, l+2) - J(l, l+1), J = Jaccard of the word-type sets of two lines. Null: line order permuted within page. Secondary: the same with "first unit of the line equal" instead of J.

## Nulls, seeds, tests

- 200 null seeds per statistic per corpus (seeds 50000+). Reported: real, null mean, sd, z, ratio.
- One-sided p from the normal approximation of z (direction: rhyme, refrain, enrichment, alternation upward; for D upward). Empirical rank among 200 also reported.
- **Detection rule per measure (any corpus):** M1: some gap with ratio >= 1.25 and Holm(3 gaps) p < 0.01. M2: D >= 0.05 and p < 0.01 and r_s < 1 with z <= -3. M3a and M3b: ratio >= 1.5 and p < 0.01. M4: E ratio >= 1.25 and p < 0.01. M5: A > 0, ratio J2/J1 >= 1.2 and p < 0.01.
- **Voynich primary family (Holm at alpha 0.01, 6 tests):** M1 (best gap, p already Holm-adjusted over 3 gaps), M2 D, M3a, M3b, M4 E line-final, M5 A.

## Control requirements (checked before any Voynich number is read)

| Measure | must detect | must NOT detect |
|---|---|---|
| M1 | dante_nat | bede_pseudo, bede_width, bede_nat, italian_prose, enc_bede, timm, voy_shuf |
| M2 | dante_nat, hymns_nat | bede_pseudo, bede_width, italian_prose, enc_bede, timm, voy_shuf |
| M3a | litany_nat | the negatives |
| M3b | litany_nat | the negatives |
| M4 | sim_melisma | the negatives |
| M5 | sim_resp | the negatives |

A measure whose positive fails, or where any negative detects, is **uninformative** for Voynich. If Timm detects, the measure cannot separate Voynich from a self-citation fake and this is stated (it still counts as a negative failure).

**Layout question (reported for each measure, not a gate):** is the positive verse text still detected in its `_pseudo` and `_width` layouts? A measure that loses the signal under prose layout can only test whether Voynich's own lines are verse lines; it cannot exclude verse written as prose.

## Verdict rules

1. For each informative measure: Voynich passes (Holm p < 0.01 plus the effect floor) -> "verse/chant signature on this measure"; else "not found".
2. A Voynich pass also requires Voynich to exceed `voy_shuf` (the shuffle control must fail, which the gate already requires).
3. Overall: "verse/chant signature found" if any informative primary passes; "no verse, chant or refrain signature" if every informative primary fails, with the scope split into (a) line-based measures (M1, M2, M3a, M4, M5: speak to Voynich's own lines) and (b) layout-free measures (M3b, M4 rate) for verse written as prose.
4. Measures that are uninformative are listed as such; they do not count either way.

## Outputs

`scripts50/common50.py`, `500_controls.py` (corpora build and control gate), `501_measures.py` (all corpora), `502_verdict.py`; results in `results50/*.json`; report `scripts50/REPORT50_VERSE_REFRAIN.md`. CPU only, at most 4 workers.

## Amendment A1 (2026-11-21, after the control runs, before any Voynich measurement)

The controls were run first (all corpora except `voynich`; `voy_shuf` included). Four of the written rules failed their own gate for reasons that are properties of the test, not of Voynich. The changes below were fixed before Voynich was measured. The report gives the results under the rules as first written AND under A1.

- **A1.1 M1 rhyme.** As written, the Timm fake detects (gap 2 ratio 1.58, z +7.9: near-copies of nearby words share endings) and so does `bede_nat` (gap 1 ratio 1.27, z +3.2: neighbouring sentences share verb endings). Both are locality, not line-end rhyme. New primary: contrast Q_g = (final-word rhyme rate - its line-shuffle null mean) - (second-to-last-word rhyme rate - its null mean), same lines (>= 2 words), same pairs, same null (line order within page; Q's null distribution from the same 200 shuffles). Detection: final-word ratio >= 1.25 AND Q Holm(3 gaps) p < 0.01. Control check under A1: Dante gap 2 Q z +193; Timm and `bede_nat` no longer detect (Holm p 0.07, 0.07).
- **A1.2 M2 meter.** D failed the positive: in Italian verse letters are as regular as syllables (Dante r_g 0.30, r_s 0.34, D -0.04). New primary: r_s alone (syllable CV / its within-page word-shuffle null). Detection: r_s <= 0.70 and z <= -4. Calibration: verse and prose re-wrapped to Voynich line widths all give r_s 0.85-0.89, so width layout alone does not reach 0.70. `hymns_nat` gives r_s 0.96 (its natural lines are not one verse each in every source), so the M2 positive requirement is `dante_nat` only; hymns are reported.
- **A1.3 M3a anchored refrain.** Every prose text beats the within-page word shuffle (common bigrams such as "et in" also start lines). New detection: density (anchored repeats per eligible same-page line pair, gaps 1-8) >= 10 x the largest density among the prose negatives on Voynich-type layouts (`bede_pseudo`, `bede_width`, `italian_prose`, `enc_bede`, `timm`) AND Poisson tail p < 0.01 against the shuffle mean.
- **A1.4 M3b stream refrain.** Same problem (prose repeats phrases: Bede coverage 66x its shuffle). New detection: coverage >= 3 x the largest coverage among the same prose negatives AND z >= 4.
- **A1.5 M4.** `bede_nat` reached z +4 on 2 run words. Detection now also needs >= 30 run words in the corpus.
- M5 and the Holm family (6 primaries, alpha 0.01) are unchanged.
