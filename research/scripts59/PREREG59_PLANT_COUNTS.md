> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 59 preregistration: do the plants' part counts predict the page's text structure or reading order?

Written 2026-11-21, before any round-59 count or text measure. Refs #143 (Test A and Test B) and #119 (part counts as quantities). Follows round 21 (`scripts21/REPORT21_PLANT_KEY_READ_ORDER.md`) and reuses round 49's reading-order machinery (`scripts49/common49.py`). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. A count-text link that passes every rule here is reported as a **candidate, not certified**.

## The project owner's words (verbatim, from #143)

> [project hypothesis, see Research Questions in the ledger]

From his dashboard notes (workshop `page_measurements`, 2026-11-21), quoted in the report in full; for example f4v: [project hypothesis, see Research Questions in the ledger]

## Already known before this file (not new measurements)

- Round 21: the automatic part counter failed validation; on 37 pages hand-counted by one agent no count-text link survived correction (best rho +0.49, family-wise p 0.19); no keyed reading order beat the transcription order. Round 21 counts are in `results21/hand_counts.json`.
- The project owner's dashboard counts exist for 11 pages (f1v, f2r, f2v, f4v, f5r, f6r, f6v, f7r, f8r, f8v, f9r); their values were seen while planning (listed in the issue comment of 2026-11-21). No per-page text measure has been computed or looked at for round 59.
- Round 51: no dependence across the line break (MI z 0.0) while within-line dependence is strong. So reordering whole lines can only change cross-line word pairs. This is why both a line-level and a word-level key are tested.

## Pages

The 119 herbal pages of round 21 (`results21/page_sets.json`, key `pages`: herbal pages with their own image file; the foldout panels f90r1-f90v2, f94v, f95r1-f95v2 are excluded), restricted to pages that have paragraph text in `voynich_running` 10b. Images: `library/manuscripts/voynich/source/` (file map in the same JSON).

## Step 1: part counts

### Sources and priority

1. **The project owner** (workshop `var/workshop.db`, table `page_measurements`, opened read-only with `?mode=ro`, author `owner`): per (page, field) the latest row by `ts_ms` with a non-null value. Fields `leaves`, `flowers`, `knots`. Rules fixed now for his notes:
   - root count (`roots`) from his notes: f2r 6 ([project hypothesis, see Research Questions in the ledger]), f4v 6 ([project hypothesis, see Research Questions in the ledger]), f5r 4 ([project hypothesis, see Research Questions in the ledger]), f6r 8, f6v 14, f7r 2, f8r 5, f8v 3, f9r 4 ([project hypothesis, see Research Questions in the ledger]);
   - knots: a null value with a note saying "no knots" or "none" is 0 (f1v, f2r, f2v, f6v); a null value with only a root note is missing;
   - f8r flowers: "no flower" = 0; f7r petals: 8 (his [project hypothesis, see Research Questions in the ledger]; inner rings are listed in the report, not used);
   - f4v leaves: the final value 29 (the entries 6, 12, 20, 29 read as a running total); sensitivity: 67 (read as per-vine counts);
   - f6v leaves: 5 (latest entry).
2. **Rater A** (this round, every page, protocol below). Used for every (page, part) that the project owner did not count.
3. **Primary count table** = the project owner where present, otherwise rater A. **Sensitivity table** = rater A only on all pages (one consistent rater and unit definition).

The `page_measurements` rows by `agent:research-agent` are round 21's counts; they are used only as an extra rater in the agreement table, never as data.

### Counting protocol (given verbatim to every rater)

The rater sees one page image at a time (longest side 1600 px) and counts the drawing only. The rater is never shown any text statistic and is told not to count anything in the writing. Per page:

- `leaves`: separately drawn leaves, each counted once where it attaches to a stem or the root crown. A compound or lobed leaf (frond, fingered leaf) on one stalk is ONE leaf. Leaves hidden behind others are counted only if a separate outline is visible. If there are more than 60, write the best estimate and flag `approx`.
- `flowers`: flower heads, buds, bulbs, berry clusters or seed heads at the end of a stem, coloured or not. A cluster of many tiny florets on one head is one flower.
- `petals`: on the largest clearly drawn flower, the number of outer petals (or rays). 0 if the page has no flower with countable petals.
- `roots`: separate root branches leaving the root crown or tuber (the project owner's "root stems"). A single taproot without branches is 1. 0 if no root is drawn.
- `stems`: separate stems rising above the root crown (main aerial stems; side branches of a stem do not count).
- `knots`: knots, rings, bands or node constrictions on stems or roots (the project owner's knots).
- `draw_share`: the share of the page's written-on area taken by the drawing, in tenths (0.1 to 0.9).
- `approx`: list of the fields that are rough estimates; `note`: one line if the unit is ambiguous on this page.

Rater A counts all pages. **Rater B** counts a random 20% (24 pages: `random.Random(5900).sample(pages, 24)`, pages in manuscript order before sampling) with the same protocol, blind to rater A. Raters A and B are separate Claude agent instances (same model family; the correlation of their errors is a stated limit). The count files are written, and their sha256 logged, before the text-measure script is first run.

### Agreement

Per part, on the 24 double-counted pages: ICC(2,1) (two-way random, absolute agreement) on log(1 + count), quadratic-weighted kappa on counts capped at 10, Spearman, exact and +-1 agreement. The same table against round 21's counts (37 overlapping pages) and the project owner's counts (11 pages) for rater A. Labels: ICC >= 0.75 good, 0.50-0.75 moderate, < 0.50 poor. A part with rater A-B ICC < 0.50 is reported, its test results are labelled "weak count", and it is not dropped.

## Step 2: text measures per page (corpus 10b, `voynich_running`, paragraph text only)

M1 paragraphs; M2 lines; M3 words; M4 mean words per line; M5 mean words per paragraph; M6 lines in the first paragraph; M7 words in the first line; M8 gallows units (every glyph unit containing k, t, p or f: k t p f cth ckh cph cfh tch pch fch); M9 p/f gallows units (every unit containing p or f); M10 line-initial prefix share: share of lines that are not paragraph-first and have >= 3 words whose first word starts with a round-51 prefix unit (s, d, t, o, sh); M11 first-glyph repeat rate: share of consecutive line pairs inside a paragraph whose first words start with the same unit (round 51/53 "first-glyph alternation", lag 1); M12 distinct word types; M13 glyph units.

Count list (C): leaves, flowers, petals, roots, stems, knots (6). Family A = 6 x 13 = 78 pairs.

Covariates: log image pixel area (page size), `draw_share` (rater A; text-area proxy), and hand x Currier as dummy variables (levels in the herbal pages: 1A, 2B, 3B, 5B; pages with a missing Currier label take their hand's level).

## Step 3: tests

### Test A1: partial Spearman

Rank-transform every count, measure and continuous covariate; regress each count rank and each measure rank on the covariates (ranks + dummies) by least squares; correlate the residuals. Null: 10,000 permutations of the count residual rows within hand x Currier strata (all counts of a page move together, which keeps the count-count correlations). Raw two-sided p per pair; Holm over the 78; family-wise p by the max-|rho| statistic over the 78. Pages with a missing count are dropped for that count only (rho, p per count use its own pages; the max statistic is taken over the pairs available in each permutation).

### Test A2: exact matches

Targets: M1, M2, M6, M7, M8, M9 (counts of things). Per count x target (36 pairs): share of pages with count == target, and with |count - target| <= 1. Null: 10,000 shuffles of the page assignment of the counts (whole rows move); p = share of shuffles with a rate >= observed; family-wise p by the max over the 36 (separately for exact and +-1).

### Test B: count as a reading key

On the herbal corpus (the round-59 pages only), for every page with key k >= 2 (pages with k < 2 or missing keep their order):

- `line_fwd`: read the page's lines in decimation order k (lines 0, k, 2k, ..., then 1, 1+k, ...); `line_inv`: its inverse (the order a scribe would write if the reader used `line_fwd`);
- `word_fwd`: round 49's `order_decimate` per page with that page's k (every k-th word); `word_inv`: its inverse.

Score: next-word conditional entropy, within-page pairs (round 49's `Corpus.nwce`, which equals `lib10.next_word_cond_entropy`). Statistic G = nwce(original) - nwce(keyed); G > 0 means the keyed order is more predictable. Null: 10,000 shuffles of the page assignment of the keys (one-sided p, share with G_null >= G). Also reported: G for a constant k = 2..12 on every page, and the rank of the own key among them. Keys: the 6 counts; 6 x 4 = 24 tests, Holm. Own-shuffle reference: the original order's nwce against 30 within-page shuffles (mean, sd, z, ratio).

## Controls

### Positive controls

- **A1/A2 planted link:** the real primary count table and real text measures, with M2 (lines) replaced by leaves + round(N(0, sd)) (minimum 1), sd in {0, 1, 2, 3}; 200 replicates each. Detection for A1 = the leaves-M2 pair's |rho| above the 95th percentile of the real data's max-|rho| null (family-wise 0.05). Detection for A2 = the leaves-M2 exact (sd 0, 1) or +-1 (sd 2, 3) rate above the 95th percentile of the real data's max-rate null. Gate: A1 detection >= 80% at sd 2 on the observed pages; A2 detection >= 80% at sd 0. Also run on a planted count with rater A-B disagreement added (count perturbed by the observed A-B log-ratio spread).
- **B planted key:** Bede, Dante and substitution-encrypted Bede (lib10, 10b) laid word by word on the herbal skeleton (`lib10.apply_skeleton` order: the control's running words replace the herbal tokens in order, three offsets 0, 5000, 10000 words), then scrambled per page with the inverse of the leaves-keyed order, so that reading with the leaves key restores the original. Each of the 4 key modes is planted in turn. Gate: the planted mode recovered (G > 0, shuffle p < 0.05) in >= 8 of 9 runs per mode.

### Negative controls

- **Shuffled page assignment:** 200 random reassignments of the count rows to pages, run through A1 and A2; the family-wise false-positive rate must be <= 0.075.
- **Five corpus controls** (round 10 rule), each laid on the herbal skeleton as above, offset 0: Bede, Dante, substitution-encrypted Bede, the Timm-style generator (`common49.timm(0)`), and Voynich shuffled within each page (seed 5901). A1 is run on the measures that can differ between corpora (M10-M13 with M10/M11 defined on each corpus's own five most common line-initial units; M8/M9 are Voynich-glyph specific and omitted); M1-M7 are identical to Voynich by construction and are not informative there. Test B is run unscrambled on all five: no key should win (Holm p >= 0.05 expected).

## Decision rules

- **A1 link:** a pair with family-wise p < 0.05 and Holm p < 0.05, the same sign with raw p < 0.05 in the rater-A-only table, and the A1 positive-control gate passed. Otherwise "no link detected"; if the gate fails, "inconclusive (power)".
- **A2 match:** an exact or +-1 rate with family-wise p < 0.05 (and the A2 gate passed).
- **B key:** a key mode with Holm p < 0.05 and G greater than the best constant-k G, with its positive-control gate passed. Otherwise "no keyed order raises structure".
- Any surviving result is a candidate, not certified, and must also survive the shuffled-Voynich and Timm controls (no comparable hit there).
- The project owner-only subset (11 pages): descriptive table only, no inference (too few pages). His per-vine and colour sequences (f1v, f4v) are listed against the page's paragraph and line counts, descriptively.

## Outputs

`scripts59/` (591 counts and agreement, 592 text measures, 593 Test A, 594 Test B, 595 controls), `results59/*.json`, `scripts59/REPORT59_PLANT_COUNTS.md` (verdict first; the project owner verbatim; protocol and agreement; controls; tables; limits).
