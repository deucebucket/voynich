> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 50: verse, chant or refrain signatures (the project owner, #100, #87)

## Verdict

**No verse, chant or refrain signature was found in Voynich.** Six preregistered measures (amendment A1) were tested. All six passed their control gates, and Voynich passes none of them (Holm, alpha 0.01). The first-written rules gave the same answer, but under those rules five of the six measures were uninformative.

Results per measure on Voynich's own lines:
- **Rhyme:** no line-end rhyme at gaps 1-3. The final-word rhyme rate is 1.00, 1.02 and 1.09 of a within-page line shuffle.
- **Meter:** line lengths in syllables are only slightly more regular than chance (r_s 0.94). Verse is 0.34 (Dante), and prose wrapped to Voynich line widths is 0.85-0.89.
- **Refrain:** there is no refrain at line starts or ends (2.8 per 10,000 line pairs; a litany gives 3,497) and no stream refrain (3-gram coverage 0.26%, below Italian prose at 2.5%).
- **Melisma-like runs:** runs of three identical glyphs do not gather at line ends. They are slightly depleted there (0.75 of chance).
- **Responsorial alternation:** none (J2/J1 0.96).

The project owner's crescendo picture ([project hypothesis, see Research Questions in the ledger]) predicts doubled words at line ends. Instead, same-line doubled words avoid line ends: 8.1% of doubles end a line, against 12.8% under a within-line shuffle (z -2.4).

**Scope: what this can and cannot exclude.**
- **Survive prose layout:** both refrain measures. The litany refrain is still detected when the litany is laid out as prose, both on the Voynich word skeleton and re-wrapped to Voynich line widths. Voynich's null on these two measures therefore holds even if the text were verse written as prose.
- **Lost under prose layout:** rhyme and meter. Dante's terza rima and hendecasyllables are detected on Dante's own verse lines and on neither prose layout. A null on those two measures says only that Voynich's own lines are not rhymed or metered verse lines. It cannot rule out a poem copied as running prose.
- **Planted controls only:** melisma placement and alternation. They have no natural verse control in a prose layout.

No meanings are assigned and nothing is deciphered.

## The question (the project owner, verbatim)

Issue #100:

> [project hypothesis, see Research Questions in the ledger]

Issue #87:

> [project hypothesis, see Research Questions in the ledger]

## Setup

- **Preregistration:** `scripts50/PREREG50_VERSE_REFRAIN.md`, merged in PR #235 before any measurement. **Amendment A1** was merged in PR #238 after the control runs and before Voynich was measured. The reasons are in the next section.
- **Voynich corpus:** `voynich_running`, corpus 10b: 35,070 tokens, 4,130 lines, 207 pages.
- **Nulls:** 200 seeds per statistic per corpus:
  - line order permuted within page, for rhyme, autocorrelation and alternation;
  - words shuffled within page, for meter and refrain;
  - words shuffled within line, for line-end placement.
- **p-values:** normal approximation from z, with the empirical rank also stored. M3a uses a Poisson tail.
- **Syllable proxy:** Sukhotin's vowel algorithm, run on each corpus (see the deviations section).
- **Scripts:** `scripts50/common50.py`, `501_measures.py`, `502_verdict.py`, `503_exploratory.py`.
- **Results:** `results50/measures50.json`, `verdict50.json`, `tables50.md`, `exploratory50.json`.

### Controls

| role | corpus | what it is |
|---|---|---|
| positive (rhyme, meter) | dante_nat | Commedia, one verse per line, canto = page (34,873 tokens) |
| positive (reported) | hymns_nat | data20 hymns_core: Ambrose, Notker, Hildegard, Stabat Mater (natural lines) |
| chant text (reported) | psalms_nat | Clementine Vulgate Psalter, one verse per line |
| positive (refrain) | litany_nat | data20 litanies (Litaniae Sanctorum plus 4 early medieval litanies, Lauretanae) |
| positive (alternation) | sim_resp | Bede on the Voynich skeleton; every second line replaced by one of 4 fixed responses |
| positive (melisma) | sim_melisma | Bede on the Voynich skeleton; 30% of line-final words get a 3-letter vowel run |
| verse as prose | dante/hymns/psalms/litany `_pseudo` | the word stream on the Voynich page/line skeleton (words per line) |
| verse as prose | dante/hymns/psalms/litany `_width` | the word stream re-wrapped to Voynich line widths (units, scaled by mean word length) |
| negative | bede_pseudo, bede_width, bede_nat, italian_prose, enc_bede, timm, voy_shuf | Latin prose (skeleton, width, sentence lines), Italian prose, substitution-encrypted Bede, Timm-style self-citation fake, Voynich shuffled within page |

## Why amendment A1 (all from control runs, before Voynich)

| measure | rule as written | failed because | A1 rule |
|---|---|---|---|
| M1 rhyme | final-word rhyme vs line shuffle | Timm (gap 2, 1.58, z +7.9) and sentence-line Bede (gap 1, 1.27) "rhyme" through locality: near-copies and verb endings shared by neighbouring sentences | contrast Q: excess rhyme of final words minus excess rhyme of the second-to-last words of the same lines |
| M2 meter | D = r_g - r_s (syllables more regular than letters) | Dante fails: Italian letters are as regular as syllables (r_g 0.30, r_s 0.34) | r_s <= 0.70 and z <= -4. Width-wrapped prose and verse reach only 0.85-0.89 |
| M3a anchored refrain | ratio vs word shuffle | every prose text passes, because common bigrams also start lines | density >= 10x the largest prose density on Voynich-type layouts, and Poisson p < 0.01 |
| M3b stream refrain | ratio vs word shuffle | prose repeats phrases (Bede 66x its shuffle) | coverage >= 3x the largest prose coverage, and z >= 4 |
| M4 melisma | E ratio | sentence-line Bede reaches z +4 on 2 run words | also needs >= 30 run words |

M5 is unchanged. Under the rules as written, M5 was the only informative measure, and Voynich failed it there as well.

## Table 1: control gates and Voynich (A1)

| measure | positive detected | negatives detected | gate | Voynich | Holm p (6) | pass |
|---|---|---|---|---|---|---|
| M1 rhyme | dante_nat (gap 2: rate 67.5% vs 4.4%, Q z +193); also hymns_nat, litany_nat | none | informative | no rhyme: final ratio 1.00/1.02/1.09, Q z -0.8/+0.0/-1.0 | 1 | no |
| M2 meter | dante_nat r_s 0.34 (z -71) | none | informative | r_s 0.94 (z -19.5), r_g 0.92 | 6e-84 (below 1, but far above the 0.70 floor) | no |
| M3a anchored refrain | litany_nat 3,497 per 10^4 pairs; also psalms_nat 208, sim_resp 384 | none (prose max 10.1) | informative | 2.8 per 10^4 (7 pairs; Poisson p 0.042) | 0.17 | no |
| M3b stream refrain | litany_nat 0.511 coverage; also psalms_nat 0.084 | none (prose max 0.025) | informative | 0.0026 (6.1x shuffle, z +7.9; below every prose text but Timm) | 7e-15 (below the coverage floor) | no |
| M4 melisma placement | sim_melisma E 8.43 (z +102) | none | informative | E 0.75 (z -1.8), 530 run words | 1 | no |
| M5 alternation | sim_resp (z +26.6), litany_nat 1.36 (z +13.8) | none | informative | J2/J1 0.96 (z -1.5) | 1 | no |

The Voynich detection for M3b under the first-written rule is the same "beats the shuffle" result that every prose control also gives. Under A1, Voynich has a lower 3-gram coverage than Bede (0.0052), Italian prose (0.0249) or Dante (0.0222).

## Table 2: does the verse signal survive prose layout?

Each positive text is laid out three ways: its own lines, the Voynich word skeleton, and re-wrapped to Voynich line widths.

| measure | own lines | Voynich word skeleton | Voynich widths |
|---|---|---|---|
| M1 rhyme (Dante) | detected (gap 2 ratio 15.2) | lost (best 1.57, Q Holm p 0.023) | lost (0.82) |
| M2 meter (Dante) | detected (r_s 0.34) | lost (0.99) | lost (0.89) |
| M3a anchored refrain (litany) | detected (3,497) | **detected** (1,475) | **detected** (820) |
| M3b stream refrain (litany) | detected (0.511) | **detected** (0.471) | **detected** (0.483) |

Under the first-written rule (final-word ratio only), Dante's rhyme still showed weakly on the word skeleton (gap 3 ratio 1.58, z +3.9), because rhyme words land at a line end by chance now and then. The A1 contrast is stricter and loses this. A weak rhyme signal in a prose layout would therefore be missed by M1 under A1. For Voynich this does not matter: its final-word ratio is itself about 1.0 at every gap.

## Table 3: all corpora (A1 statistics)

| corpus | M1 best gap: final ratio, Q z (Holm p) | M2 r_s (z) / r_g | M3a density x1e4 (Poisson p) | M3b coverage (z) | M4 E line-final run3 (n) | M5 J2/J1 (z) |
|---|---|---|---|---|---|---|
| **voynich** | g1: 1.00, z -0.8 (1) | 0.94 (-19.5) / 0.92 | 2.8 (0.042) | 0.0026 (+7.9) | 0.75 (z -1.8, n 530) | 0.96 (-1.5) |
| dante_nat | g2: 15.21, z +193.4 (0) | 0.34 (-71.2) / 0.30 | 9.1 (0) | 0.0222 (+40.9) | NA (0) | 1.13 (+4.6) |
| hymns_nat | g1: 2.16, z +8.2 (3e-16) | 0.96 (-6.5) / 0.96 | 12.0 (2e-16) | 0.0207 (+20.9) | 0.00 (n 1) | 1.07 (+0.9) |
| psalms_nat | g1: 1.14, z +0.5 (0.87) | 0.91 (-11.8) / 0.90 | 208.0 (1e-16) | 0.0835 (+91.9) | NA (0) | 0.91 (-4.2) |
| litany_nat | g1: 1.64, z +3.2 (0.0022) | 1.08 (+3.2) / 1.19 | 3496.8 (0) | 0.5110 (+45.5) | NA (0) | 1.36 (+13.8) |
| sim_resp | g3: 1.53, z +2.3 (0.035) | 0.90 (-27.7) / 0.90 | 384.2 (0) | 0.0641 (+342.0) | 0.00 (n 1) | very large (+26.6) |
| sim_melisma | g2: 1.18, z +1.2 (0.32) | 0.99 (-2.8) / 0.99 | 1.2 (0.026) | 0.0041 (+38.8) | 8.43 (z +101.8, n 1226) | 1.04 (+0.9) |
| dante_pseudo | g3: 1.57, z +2.4 (0.023) | 0.99 (-3.3) / 0.97 | 5.2 (6e-05) | 0.0098 (+31.9) | NA (0) | 1.03 (+0.8) |
| dante_width | g1: 0.82, z -1.0 (1) | 0.89 (-28.0) / 0.85 | 3.1 (0.037) | 0.0098 (+32.2) | NA (0) | 0.98 (-0.6) |
| hymns_pseudo | g1: 1.30, z +1.2 (0.36) | 0.99 (-1.6) / 0.99 | 6.8 (0.00045) | 0.0115 (+24.2) | 0.00 (n 1) | 1.12 (+1.6) |
| hymns_width | g1: 1.18, z +1.5 (0.21) | 0.89 (-11.6) / 0.88 | 3.2 (0.075) | 0.0086 (+20.0) | 0.00 (n 1) | 1.05 (+0.6) |
| psalms_pseudo | g2: 1.05, z +1.3 (0.32) | 0.98 (-5.1) / 0.98 | 20.0 (0) | 0.0583 (+89.3) | NA (0) | 0.85 (-7.3) |
| psalms_width | g2: 1.24, z +1.1 (0.4) | 0.88 (-25.9) / 0.86 | 29.3 (3e-16) | 0.0615 (+92.0) | NA (0) | 0.85 (-7.7) |
| litany_pseudo | g1: 1.12, z +1.4 (0.24) | 1.04 (+3.7) / 1.04 | 1475.3 (1e-15) | 0.4707 (+39.3) | NA (0) | 0.90 (-2.7) |
| litany_width | g2: 1.21, z +1.3 (0.27) | 0.85 (-11.0) / 0.79 | 820.2 (0) | 0.4832 (+34.3) | NA (0) | 0.88 (-3.3) |
| bede_pseudo | g2: 1.13, z +0.8 (0.66) | 0.99 (-2.8) / 0.99 | 1.2 (0.035) | 0.0052 (+44.7) | 0.00 (n 2) | 1.04 (+1.1) |
| bede_width | g3: 1.09, z +0.9 (0.52) | 0.89 (-25.9) / 0.88 | 3.3 (3e-07) | 0.0069 (+63.8) | 4.18 (z +1.7, n 2) | 1.14 (+3.1) |
| bede_nat | g2: 1.14, z +2.0 (0.067) | 1.00 (+0.5) / 1.01 | 34.6 (0) | 0.0109 (+77.8) | 14.51 (z +4.0, n 2) | 0.90 (-3.9) |
| italian_prose | g1: 0.84, z -0.8 (1) | 0.98 (-4.8) / 0.97 | 10.1 (1e-13) | 0.0249 (+90.1) | NA (0) | 1.00 (+0.2) |
| enc_bede | g2: 1.13, z +0.8 (0.66) | 0.99 (-2.8) / 0.99 | 1.2 (0.035) | 0.0052 (+44.7) | 0.00 (n 2) | 1.04 (+1.1) |
| timm | g2: 1.58, z +2.0 (0.072) | 1.02 (+9.6) / 1.03 | 2.8 (0.025) | 0.0012 (+3.8) | 1.15 (z +1.0, n 466) | 0.98 (-1.1) |
| voy_shuf | g3: 1.01, z +1.9 (0.096) | 1.00 (+0.8) / 1.00 | 0.8 (0.85) | 0.0000 (-1.7) | 0.80 (z -1.3, n 530) | 0.97 (-0.8) |

The full gate tables, under both the written rules and A1, are in `results50/tables50.md`.

## Secondary measures (preregistered as secondary)

- **Rhyme on the last glyph only:** no excess (gap 1-3 ratios 1.00, 1.00, 1.02).
- **Limerick shape AABBA:** 0.07% of 5-line windows, against 0.11% under the null. No limerick shape.
- **Rhyme between consecutive paragraph-final words:**
  - The implemented null (random line-final words of the same page) gives 13.7% vs 9.5% (z +3.3). This null was not the preregistered one.
  - Under the preregistered null (paragraph order within page, 1,000 shuffles; `503_exploratory.py` E1) the excess disappears: 13.7% vs 12.7%, z +0.9, p 0.17.
  - Reading: paragraph endings cluster by page (most are -in or -dy), not by adjacency. Not rhyme.
- **Line-length autocorrelation:** Voynich lag 1 is 0.64 vs 0.52 (z +14.5). Width-wrapped Bede gives 0.63 (z +12.4) and Timm on the Voynich skeleton 0.68. This is layout (neighbouring lines have similar room), not stanza meter. Dante's own lines give 0.04.
- **Melisma-like runs:**
  - Runs of three or more identical glyphs (eee, iii) are 3.2x more common than in a glyph-within-word shuffle. That is word structure, and it says nothing about where they sit.
  - Doubled-glyph words avoid line ends (0.71, z -12.4).
  - Run words show no line-start enrichment either (1.01).
- **[project hypothesis, see Research Questions in the ledger] doubling at line end:** 8.1% of same-line doubles are line-final, against 12.8% expected (z -2.4). Doubling avoids line ends.

## Exploratory (not preregistered tests)

- **E2: adjacent lines avoid starting with the same glyph.**
  - This came from the preregistered secondary M5 statistic (first-unit agreement at gap 2 minus gap 1: +0.073, z +10.0; every negative control falls between -0.04 and +0.02).
  - A closer look shows this is not alternation. Gap 1 is depleted, and gaps 2, 3 and 4 are all at the null level:

    | gap | 1 | 2 | 3 | 4 |
    |---|---|---|---|---|
    | same first glyph | 0.061 | 0.133 | 0.133 | 0.125 |

    The line-shuffle null is 0.118 (gap 1: ratio 0.52, z -12.5).
  - It holds with paragraph-start lines excluded (gap 1 0.077, gap 2 0.178), in Currier A (0.040 vs 0.124) and B (0.073 vs 0.139), and in every section except astronomical.
  - It is strongest for qo- (0.039 vs 0.229) and o-.
  - This is a line-start effect, not a verse signature. It is listed for follow-up next to round 51's line-start work (#155/#188) and has not been certified.
- **E3: meter with fixed vowel sets.** Using {a, e, o, y} or {a, e, o, y, i} instead of Sukhotin's set gives r_s 0.95 both times, against Sukhotin's 0.94. The meter result does not depend on the vowel choice.

## Limits

1. **Prose layout removes line-end verse signals.** Rhyme and meter cannot exclude a verse text copied as prose. Only the refrain measures were shown to survive prose layout.
2. **Syllable proxy:**
   - Sukhotin on Voynich picks e, a, o, y, then n, qo, c, h and many single-occurrence @-codes. The rare codes have no adjacencies to cancel them, so they stay "vowels".
   - Fixed vowel sets give the same r_s (E3).
   - There is no validated Voynich syllable, so meter is tested only in the sense "regular counts of vowel-like groups".
3. **Hymns are a weak meter control.** The hymns_core natural lines are not one verse per line in every source (r_s 0.96). Dante is the only natural meter positive.
4. **Melisma and alternation have only planted positives.** No natural chant text with written melismas or a versicle/response layout was available. Litany_nat does pass M5 (1.36, z +13.8).
5. **Amendment A1 was made after the control runs.** It was fixed before Voynich was measured, and both rule sets are reported. Voynich fails every measure under both.
6. **Not tested:**
   - the chant corpus and pitch-contour transposition test from #87 (no CANTUS/Volpiano data locally);
   - Nahuatl song texts (no verified public-domain source; see round 20).
7. **Page layout:** Voynich lines also wrap around drawings, so even true verse lines would be broken irregularly. Paragraph-level rhyme was tested and found nothing.
8. **Word carving:** the transcription's word breaks are used as given. A line-end rhyme carried by sub-word units would still show in the final-2-glyph test, because only line-final glyphs are compared.

## Deviations

- **D1 (2026-11-21), syllable proxy:** the brief named vowel-like glyph classes "from round-1 clustering". No round-1 to round-10 script or report defines such a class, so Sukhotin was preregistered in its place (stated in the prereg).
- **D2 (2026-11-21), amendment A1:** see the section above (PR #238).
- **D3 (2026-11-21), paragraph-final rhyme null:** `501_measures.py` implemented a different null from the preregistered one. The preregistered null was run in `503_exploratory.py` (E1) and is the one quoted.
