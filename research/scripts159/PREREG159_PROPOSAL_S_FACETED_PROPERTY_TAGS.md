> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 159, Proposal S (Wave 5e)

**Faceted medical property-tag structure: do Voynich's 3-slot token statistics, section-conditioned slot specialization and label-to-folio-prose slot coupling behave like a multi-attribute tag system?**

Locked 2026-11-26, before any Voynich number for this round was computed. The source is Gemini's Proposal S (Wave 5e) in `PREREG_OWNER_IDEAS_WAVE5_TEST_PROPOSALS` (Drive; local snapshot `<local path>`). The motivation is the project owner's question whether symbols or slots could be compact medical/apothecary property tags, and Round 155's `NULL_NO_VISUAL_SIMILARITY` for repeated pharma labels.

No meanings are assigned. No slot value is read as a preparation, route, quality or body part. Slots are counted and compared with controls only.

## 0. Real-table arm: DEFERRED (data gate)

Proposal S wants real medieval faceted attribute tables (Tacuinum sanitatis, Antidotarium Nicolai, Circa instans, Alphita) as the reference profile.

**Sources checked at lock (2026-11-26):**
- `05_DEEP_RESEARCH_2026-11-26/findings/Prompt18_circa_instans_liber_graduum.md`: no complete TEI, HTML or downloadable Latin transcription of *Circa instans* exists. The 1497 Venice edition is page images only (BSB MDZ; an OCR layer is unverified, behind a bot wall). Dorveaux 1913 is a French translation on Google Books, behind Google's terms, not a table. *Liber graduum* (Huntington HM 47753) has no transcription, and its catalogue page now returns 404.
- `Prompt09R_tabula_medicine.md`: the *Tabula medicine* (CUDL King's MS 16, Jesus Q.G.12) exists as images and metadata only. No transcription and no structured data.
- `Prompt11R_apothecary_shorthand.md`: no 1350–1450 fixed-slot pharmaceutical tag sequence is documented. Armengaud Blaise's *Tabula antidotarii* is a grid of prose cells, and the *Tacuinum* is prose per item in the Latin copies. Neither has a machine-readable transcription.
- Wave-5 Proposal T notes that DR-02 excludes Alphita and the *Sinonoma* from faceted controls, because they are synonym glossaries with no degree, part or preparation fields.
- Repo data: `data63/units63.json` holds herbals and recipe books (Gerard 1633, Pechey 1694, Herball 1552, Forme of Cury) as running prose, not attribute tables. The "Culpeper attribute tuples" used in R119/R154 (`parse_culpeper_barcodes`) are keyword-extracted, with hash fallbacks for missing fields. They are derived data, not a real table, and are **not** used as a real control.

**Data gate (fixed now).** The real-table arm runs only when **≥ 150 entries** of a pre-1500 faceted materia-medica table are available. Each entry must have **≥ 3 separately transcribed attribute fields** (e.g. simple, quality, degree, part or preparation), come from a public-domain or openly licensed transcription, be fetchable by script, and have its source and licence documented. **Status: not met.** The arm returns **`DEFERRED_NO_REAL_TABLE`**. The real-table half of Axis 3 (do serialized real tables reproduce Voynich's lag-2 and neighbour coupling) is deferred with it. No table is invented or reconstructed.

This round therefore runs the **synthetic faceted-tag positive control and the prose and shuffle negative controls only**, as Proposal S allows ("real/synthetic faceted-tag profile").

## 1. Data

- **Voynich prose:** `lib10.load_corpus("voynich_running", version="10b")` (35,070 tokens, 207 pages; section `se`, Currier `cu`, line `ln`, page `pg`, `brk`).
- **Voynich labels:** `lib10.load_corpus("voynich_all", version="10b")`, tokens with `lt == "label"` (1,199 tokens). Circles and radii are excluded.
- **3-slot split:** `split_natural_3slot` imported from `scripts154/1541_m4_lexicalized_barcode.py` (not reimplemented), applied to `tuple(u)` for every token of every corpus. Each token gives (pre, core, suf). An empty slot is the value `()`.
- **Slot classes (per corpus, identical processing):** for each slot, the 10 most frequent slot values in that corpus's running tokens, plus OTHER (11 classes). The same classes are used for that corpus's labels. `H_s` is the entropy (bits) of the 11-class distribution.

## 2. Axes and statistics

All p-values are empirical one-sided, (1 + #null at least as extreme) / (1 + N), with **N = 1,000** null draws for every test, real or control. Null mean, sd, z and ratio are reported for every statistic. MI is plug-in, in bits.

### Axis 1: slot-entropy tiering and section specialization (A1)

- **Tiering descriptor:** full-value (not classed) entropies `Hfull(pre)`, `Hfull(core)`, `Hfull(suf)`. TIER holds if `Hfull(core) > max(Hfull(pre), Hfull(suf))`. Shuffles do not change it, so it is a deterministic structural condition, not a null test.
- **MI1_s = MI(class_s ; section)** for s ∈ {pre, core, suf}, over all running tokens.
- **Null:** the page → section mapping is permuted across pages (each page keeps its tokens). This absorbs page-to-page heterogeneity.
- **X1_s = (MI1_s − null mean) / H_s** (normalized excess), with z1_s and p1_s (greater). Holm over the 3 slots.
- **o\*** = the outer slot (pre or suf) with the larger X1 in the evaluated corpus. **D1 = X1_o\* − X1_core.**
- **Page-block bootstrap of D1:** B = 200. Pages are resampled with replacement within section. In each replicate the null mean is re-estimated from 20 page permutations. The 2.5% percentile of D1 is `D1_lo`.
- **A1 PASS** iff TIER **and** p1_holm(o\*) < 0.01 **and** z1_o\* ≥ 3 **and** D1 > 0 **and** D1_lo > 0. That is, outer slots carry significant section specialization exceeding the inner core's, with core entropy highest: the facet prediction.

### Axis 2: label-to-folio-prose slot coupling (A2)

- **Eligible pages:** ≥ 3 label tokens and ≥ 30 running tokens, in a section with ≥ 2 eligible pages. On Voynich that is 35 pages before the section rule (pharma 15, bio 10, astro 3, cosmo 3, herbal 2, text_only 2); this skeleton count was taken before any statistic.
- For page p: 11-class distributions (add-0.5 smoothing) of pre and suf for its labels (`Lpre_p`, `Lsuf_p`) and for its prose (`Ppre_p`, `Psuf_p`). `J(p, q) = ½[JSD(Lpre_p, Ppre_q) + JSD(Lsuf_p, Psuf_q)]` (base 2).
- **C2 = mean_p J(p, p)** (same-folio distance).
- **Null (primary):** the prose page paired with each label page is permuted **within section** among eligible pages (cross-folio, same section), N = 1,000. The direction is *less* (coupled = closer). The z2 and the ratio C2 / null mean are reported.
- Secondary (descriptive): an any-section permutation, and per-slot (pre only, suf only) versions.
- **A2 PASS** iff p2 < 0.01 (a single primary test, so p_holm = p).

### Axis 3: within-line sequential coupling carried by facet slots (A3)

- Within-line token pairs at lag d ∈ {1, 2}: same `ln` and no `brk` in (i, i+d]. **MI3_{s,d} = MI(class_s[i] ; class_s[i+d])**.
- **Null:** within-line token shuffle (whole tokens move, with all three slots together; `brk` positions fixed), N = 1,000.
- **X3_{s,d} = (MI3 − null mean) / H_s**, with z and p (greater). Holm over the 6 (slot, lag) tests.
- For each d: o\*_d = the outer slot with the larger X3, **D3_d = X3_{o\*,d} − X3_{core,d}**. Page-block bootstrap (B = 200, within section, 20 within-line shuffles per replicate for the null mean) gives `D3_lo,d`.
- **A3 PASS** iff for at least one d: p3_holm(o\*_d, d) < 0.01 **and** D3_d > 0 **and** D3_lo,d > 0. That is, local coupling lives in the facet (outer) slots more than in the core. This is the facet-model's internal prediction, because adjacent tag records share facets, not item stems.
- Descriptive (R156 bridge, not gating): X3_pre at lag 2 vs lag 1, and the `qo`-prefix indicator autocorrelation z at lags 1 and 2 under the same null. Note that R144 found equal 3-slot context weight on Voynich. If that holds here, A3 fails by construction of its criterion, which is the point of the test.

## 3. Controls (all locked; computed and written to `results159/controls_159.json` before any Voynich statistic)

Every control run uses the full axis procedure above (N = 1,000, B = 200).

### PC-FACET-TAG (synthetic faceted tag corpus; 30 seeds, 159100 + s)
Generated on the real Voynich skeleton: the same pages, lines, sections and `brk`, and the same per-page label counts. Each token is pre + core + suf, built so that the 3-slot splitter recovers the slots (the recovery rate is reported):
- **Prefix facet:** 4 values {`qo`, `ch`, `sh`, `d`}. **Suffix facet:** 8 values {`dy`, `aiin`, `edy`, `ar`, `ol`, `al`, `ey`, `or`}.
- **Core:** an open bank of 300 stems (1–3 units from {k, t, p, f, cth, ckh, e, o}, never ending in `e`), drawn Zipf(1.0), independent of section and page.
- **Section facet weights:** π_σ ~ Dir(0.7·1₄), ψ_σ ~ Dir(0.7·1₈). **Page tilt:** π_p = 0.5·π_σ + 0.5·Dir(0.7), the same for ψ_p. Prose and label tokens on page p draw prefix ~ π_p and suffix ~ ψ_p.
- **Serial grouping:** within a prose line, token i+1 copies token i's prefix facet with probability 0.25.
- **Gate:** the full decision gives `FACET_TAG_COMPATIBLE` in **≥ 85%** of the 30 seeds, **and** each axis individually passes in **≥ 80%**. An axis below 80% is `INSTRUMENT_BLIND` for Voynich.

### NC-PROSE (real prose, non-tabular; 4 corpora × 30 seeds)
`latin_bede` and `italian_prose` (lib10, natural token order), `gerard_1633` (Gerard's *Herball* 1633, English herbal with medical virtues) and `compleat_herbal_1694` (Pechey's *Compleat herbal of physical plants*, 1694) from `data63/units63.json` (all units in order, pure-alphabetic tokens, letters as units). For each seed (159200 + 100·k + s), the natural token stream starts at a random offset (circular) and is laid token-for-token into the Voynich running skeleton: the same pages, lines and section per page, so sections are contiguous text blocks. **Gate:** A1 fires in **≤ 3/30 (FPR ≤ 0.10)** for **each** corpus. A3 is computed on prose too and reported descriptively; Latin case agreement may legitimately couple suffixes. Prose has no labels, so A2 does not apply.

### NC-SHUF (within-section token-shuffled Voynich; 30 seeds, 159500 + s)
Running tokens are permuted within section across that section's pages and lines (the skeleton is kept). Label tokens are permuted separately within section across label pages. **Gate:** A2 fires in **≤ 1/30** and A3 fires in **≤ 1/30** (FPR ≤ 0.05). A1 is invariant under this shuffle (section composition is preserved) and is reported only.

If PC-FACET-TAG overall fails, or fewer than 2 axes are certified (their PC axis power ≥ 80% **and** their negative-control gate passes; A1 needs NC-PROSE, A2 and A3 need NC-SHUF), the script writes the controls and **refuses to evaluate Voynich**. The round is then `INSTRUMENT_BLIND`. Only certified axes are evaluated on Voynich.

## 4. Verdicts (fixed now; on certified axes)

- **FACET_TAG_COMPATIBLE:** Voynich passes ≥ 2 of the 3 axes.
- **PARTIAL_FACET_ONLY:** A1 passes, and A2 and A3 both fail.
- **FACET_TAG_FALSIFIED:** A1 fails and at least one of A2/A3 fails (Voynich fails ≥ 2 of 3, including the section-tiering axis). Voynich's key statistic on each failed axis is also placed against the PC-FACET-TAG 30-seed distribution (min, 5th percentile, z) and reported.
- **INSTRUMENT_BLIND:** fewer than 2 certified axes. With exactly 2 certified axes: both pass → COMPATIBLE; both fail → FALSIFIED; A1 passes and the other fails → PARTIAL_FACET_ONLY; A1 fails and the other passes → INSTRUMENT_BLIND (insufficient).

**Descriptive strata (not gating):** A1 and A3 on Currier A and Currier B separately.

## 5. What a result would and would not mean

- `FACET_TAG_FALSIFIED` rules out, narrowly, that Voynich's 3-slot tokens (under this splitter) behave like this kind of faceted tag system: broad outer facets that specialize by section more than the core does, labels tracking same-folio prose facets, and neighbour coupling living in the facet slots. It does **not** rule out non-medical slot codes, lexicalized barcode generators (Proposal P / M5), facets under a different slot carving, or real medieval tables. The real-table arm is deferred.
- `FACET_TAG_COMPATIBLE` would mean the slot statistics are consistent with a faceted tag profile. It is not evidence that any slot means any attribute.
- Zero semantic meanings are assigned regardless of outcome.

## Files

- `scripts159/1591_faceted_tags.py`: controls first (`results159/controls_159.json`), then Voynich (`results159/eval_159.json`). `--smoke` runs controls only with fewer seeds and writes `results159/smoke_159.json`.
- `scripts159/REPORT159_PROPOSAL_S_FACETED_PROPERTY_TAGS.md`.
