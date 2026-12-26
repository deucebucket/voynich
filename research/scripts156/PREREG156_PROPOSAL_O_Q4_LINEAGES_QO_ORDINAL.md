> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration — Round 156: Proposal O (Wave 5a)

**`q` ("4") four-lineage pen-stroke audit (Arm 1) and the `qo-` ("4o") ordinal / interaction battery (Arm 2)**

Locked 2026-11-26, before any Voynich number for this round was computed. The source is Gemini's Proposal O in `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Drive, 2026-11-26). The background research is `05_DEEP_RESEARCH_2026-11-26/findings/DR-01_*` (Drive): the project owner's *"Medieval Jupiter and 4o Symbols"* report, plus the 4-shaped-glyph paleography report.

No meanings are assigned. Nothing here reads `q`/`qo` as a numeral, a sign or a word. The test measures (Arm 1) pen-stroke proximity and (Arm 2) distributional behaviour, and judges both against controls.

## Arm 1: pen-stroke audit against four dated lineages (DEFERRED)

**Design, as proposed.** Score Voynich `q` ink skeletons from Hands 1–5 against dated 1350–1450 exemplars of four lineages:
- (a) the Hindu-Arabic 4, looped and early angular;
- (b) manuscript Jupiter ♃;
- (c) the merchants' "sign of four";
- (d) 4-shaped Latin abbreviation signs (`-rum` rotunda ꝝ).

The descriptors are the round 130/146/153 ones (D_reg, D_head, stroke-onset curves).

**Data gate (fixed now).** Arm 1 runs only when each lineage has **≥ 20 dated exemplars from ≥ 5 different manuscripts**, each with shelfmark, folio, date range and a crop or IIIF image, so that a held-out split exists for PC-SAME-LINEAGE. The other controls are PC-SAME-LINEAGE (AUC ≥ 0.90) and NC-UNRELATED-GLYPHS (FPR ≤ 0.10).

**Status at lock.** DR-01 reports that the lineage types are documented in Cappelli and Driscoll, Hill 1915 and the Ptolemaeus catalogue. For most lineages, though, it says **"Unverified / no shelfmark confirmed"** for specific glyph folios, so the data gate is **not met**. Arm 1 therefore returns **`DEFERRED_NO_REFERENCE_SET`** this round and is rerun as an addendum (156a) once DR-01 supplies the sets. Hill 1915's dated tables (public domain) are the route for lineage (a).

## Arm 2: `qo-` ordinal / enumeration and interaction battery

### Data
- **Voynich.** `lib10.load_corpus("voynich_running", version="10b")` (paragraph text; labels, circles and radii removed). Lines are `ln`, pages are `pg`, and `brk` flags are respected in every adjacency.
  - **Marker M:** tokens whose first 10b unit is `qo`.
  - **Strata:** all, Currier A, Currier B (`cu`).
- **Real enumerator controls (PC-ORDINAL-LEDGER)**, from `data63/units63.json`. Units of kind `entry`/`item`/`row` with ≥ 2 tokens are kept; each unit becomes one line and consecutive blocks of 20 lines become a page.
  1. `richmond_inventories` (Raine 1853, Surtees 26; inventories mostly 1550s–1570s). Marker `item`.
  2. `durham_accounts` (Durham bursar's accounts 1530–1534, Latin). Marker `et` (entries open with *et in …*).
  3. `music_catalogue_1691` (a numbered sale catalogue). Marker: pure-digit tokens (item numbers).

  These are real enumerated lists, but later than 1450. The tested property is the distributional behaviour of an entry enumerator, which does not depend on the century.

### Statistics (indicator m_i = 1 if token i is in M)
- **S1 anchoring.** A = P(M | line-initial) / P(M | not line-initial). Ordinal direction: **A > 1**. Null: within-page shuffle.
- **S2 adjacency.** R = observed within-line adjacent M–M pairs (respecting `brk`) divided by the null mean. Ordinal direction: **R < 1** (enumerators repel). Null: within-line shuffle, which keeps each line's M count.
- **S3 spacing regularity.** The coefficient of variation of gaps between successive M tokens in each page's token stream, pooled. Ordinal direction: **CV below the null**. Null: within-page shuffle.
- **S4 periodicity (Gemini's lag-k test).** Indicator autocorrelation at lags k = 2..12 inside page streams. Statistic: the maximum over k of the null-standardised excess. The lag-4 z is reported separately. Null: within-page shuffle, using the null distribution of the max.
- **I1 prefix transition.** Prefix classes are `qo, ol, ot, ok, o, y, d, s, ch, sh, other`, assigned in this order:
  - first unit `qo` → qo;
  - first units `o`+`l`, `o`+`t`, `o`+`k` → ol, ot, ok;
  - first unit `o` → o;
  - first unit y / d / s / ch / sh → that class;
  - anything else → other.

  Over within-line adjacent pairs, G-statistics of the 2×11 tables "previous is qo vs not" × next class (**G_next**) and "next is qo vs not" × previous class (**G_prev**). Null: within-line shuffle. The same G statistics for every other class are reported (where qo ranks).
- **I2 prefix–stem MI.** Each word gets prefix `qo` (stem = units after it), `o` (stem = units after it), or none (stem = whole word). Keep tokens whose stem is attested with ≥ 2 of the three prefix values. Compute MI(prefix; stem) in bits. Null: permute prefix labels among those tokens within each page.

All p-values are empirical one-sided ((1 + #null at least as extreme) / (1 + N)) in the stated direction, with **N = 1000** shuffles per test, seeds `156000 + s`. The null mean, sd, z and ratio are reported for every statistic.

### Controls (all must pass before any Voynich verdict is read)
- **PC-ORDINAL-LEDGER.** The ordinal gate (S1 and S2 and S3, Holm over the three, each p_holm < 0.05 in the ordinal direction) fires on **≥ 2 of the 3** real enumerator controls.
- **NC-RANDOM-CLASS.** On each control, 30 random word-type classes with token frequency matched to the marker (types drawn without the marker until ≥ its count) make the ordinal gate fire in **≤ 10%** of the 90 runs.
- **NC-PERM (Voynich).** 30 within-page-shuffled Voynich corpora (seeds 156500+) are put through the whole Arm 2 decision. The ordinal gate, the S4 PERIODIC call and the INTERACTION call must each fire in **≤ 3/30**. I1 and I2 use a within-line-shuffled corpus for this check, matching their null.
- **PC-PERIODIC (planted).** On 30 within-page-shuffled Voynich backgrounds, the marker indicator is replaced with a period-4 plant: positions ≡ 0 mod 4 inside page streams set to 1 with probability matched to the qo rate × 4 (capped at 1), all others 0. S4 must reach p < 0.05 in **≥ 80%** of plants.
- **PC-INTERACTION.**
  - Real: Bede (`latin_bede`, natural segmentation), marker = words starting with `qu`, with prefix classes taken as first-two-letter classes on the same 11-slot scheme (the 10 most frequent first-two-letter pairs other than `qu`, plus other). G_next or G_prev must give p < 0.05.
  - Planted (I2): on the within-page-shuffled Voynich, 30 plants that tie 20% of the eligible stems to `qo` must reach p < 0.05 in **≥ 80%**.

If any control fails, the affected verdict is **`INSTRUMENT_BLIND`** and the Voynich number is reported without interpretation.

### Verdicts (fixed now)
- **Ordinal part (S1–S3):**
  - `ORDINAL_SIGNATURE`: 3/3 in the ordinal direction (Holm) in all-Voynich **and** in both Currier A and B.
  - `ORDINAL_FALSIFIED`: 0/3 significant in the ordinal direction in all-Voynich. Opposite-direction significance is reported as a description.
  - `ORDINAL_PARTIAL`: anything else.
- **Periodicity (S4):** `PERIODIC` if p < 0.05 in all-Voynich, otherwise `NOT_PERIODIC`.
- **Interaction (I1, I2):** `INTERACTION_SIGNAL` if, in **both** Currier A and B, at least one of {G_next, G_prev, I2} has p_holm < 0.05 (Holm over the 3 within each stratum). Otherwise `NO_INTERACTION_SIGNAL`.

### What a result would and would not mean
- `ORDINAL_FALSIFIED` rules out `qo-` behaving like a line- or entry-level enumerator (item / et / numbered-list markers) in its position, spacing and adjacency. It does **not** rule out `qo-` as a different kind of sign, or numbering at another level (paragraph, page).
- `INTERACTION_SIGNAL` says `qo-` takes part in word-to-word or prefix–stem structure beyond its own shuffle. It says nothing about what `qo-` stands for.
- Gemini's descriptive counts are recomputed and reported, and any differences are flagged: 5,067 prose tokens = 14.91%; 24.46% in Biological; 718 stems; 548/131/26/6/1 runs; 12.86% line-start vs 16.19% mid-line.

### Files
- `scripts156/1561_arm2_qo_ordinal.py` runs the controls first and writes `results156/controls_156.json`; it then runs Voynich and writes `results156/eval_156.json`.
- `scripts156/REPORT156_PROPOSAL_O_Q4_QO_ORDINAL.md` is the report.
