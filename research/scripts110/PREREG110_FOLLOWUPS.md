# Round 110 preregistration: three review follow-ups (issues #437, #438, #376)

Written 2026-11-22 and merged before any round-110 statistic is computed on the Voynich text. Deviations go in a dated "Deviations" section of the report, never silently. No decipherment is claimed and no meanings are assigned. Results are numbers against controls. Corpus 10b, `scripts10/lib10.py` and the `data10/` controls throughout; nulls have at least 30 seeds; every test has a positive control that must pass before its Voynich verdict is read. CPU only, at most 2 processes, `nice -n 10`. No network calls in the scripts. No image line is matched to a ZL line in this round. If one has to be, it goes through `data96v2/line_zl/line_zl_map.v1.json`.

**Known before this file (disclosure).** All published numbers of rounds 93, 98 and the `results30/canon` @165 work (rank tables, composite search). The author has computed only metadata: the Currier B bifolium list and the eligible-line counts per (section, hand) and half of the T1 split (below; `results110/t1_split.json`), the opener-word length distribution of the 741 round-93 paragraph rows, and the font v3 crop counts per glyph (rebuilt with `scripts95/951_masters.py crops`, unchanged code, 2 workers). No T1 measure, T2 signature or T3 distance has been computed on Voynich or on a control.

---

## T1 (issue #437, Gemini pass 3): round 98 on a section-balanced split strictly within Currier B

**Why.** Round 98 (`scripts98/REPORT98_LINE_START_88B.md`) gave "neither as modelled" (PFX4) on EVAL. Its EVAL half is a quire half whose section mix differs from FIT, diluted by a small Currier A part. Currier B on EVAL pages, FIT and the full corpus read "selected set". Gemini's point: the EVAL ambiguity may come from the section-confounded split.

**Data.** Round 98 throughout (`scripts98/980_lib.py`, imported): corpus 10b `voynich_running`, re-carved (word-initial dch/tch/sch split), round-51 eligible lines, LS = first token, MID = positions 2..n-1, length matching, R_prereg, stems, families, M1-M5, part A C/B/S/P/phi. Restricted to **Currier B tokens** (`cu == "B"`).

**Split (`scripts110/1100_t1_lib.py`).** Each Currier B page goes to its bifolium (ZL `$Q` + `$B`; `fRos` -> quire N), and all pages of a bifolium go to the same half. Currier B has 21 bifolia. Strict alternation inside (section x hand) strata leaves the mixes far apart: the biological section has 5 bifolia and seven strata have only one. The first pilot of the metadata gave a TVD of 0.24 with strict alternation and 0.31 with greedy alternation. The split is therefore fixed as the bifolium assignment that **minimises the total variation distance between the halves' (section x hand) mixes** of eligible lines, each half holding at least 40% of the lines, found by exhaustive search over 2^20 assignments (first bifolium fixed in H1). Result (metadata): H1 49 pages, 1,181 eligible lines; H2 34 pages, 789 lines; TVD 0.118. Stars hand 3 is 0.38 / 0.39 of the lines, biological hand 2 0.33 / 0.32, herbal hand 2 0.105 / 0.108. The remaining difference sits in the one-bifolium strata. For reference, round 98's quire split is reported with the same TVD.

**Directions.** **d1 (primary): FIT = H1, EVAL = H2.** d2 (mirror): FIT = H2, EVAL = H1. Both are run in full.

**Models, seeds, gates (round 98's, unchanged in definition).** For each direction and each prefix set (PFX4 primary, PFX6):
- Calibration on the FIT half: `calibrate(c_FIT, None, pfx)`. SPELL (any-word), SET, WRAP, SPELL+WRAP and SET+WRAP get 30 calibration seeds and 30 validation seeds each on the EVAL half.
- Controls: SPELL10 (planted 10-stem rule, 30 seeds), shuffled Voynich (30) and ADD (30).
- Each simulated corpus has its own 30-replicate null.
- Seeds: calibration 110200 + 100k + j, validation 110700 + 100k + j (k = model index), SPELL10 111200 + j, shuffled 110600 + j, ADD 110630 + j. d2 adds 50,000. The PFX4 and PFX6 seeds are the same (paired). Null seeds are 1,000,000 + 100 x seed, as in round 98.
- Gates G-own, G-ss, G-lay and G-pos (SPELL10 -> "spelling rule" in >= 80%), and the shuffled gate (S and Cs not Holm-significant in >= 90%), all computed by round 98's `984_verdict.val_gates` on the validation seeds before the Voynich script runs, written to `results110/t1_gates_pre.json`. A failed gate turns the statements that need it into "inconclusive (instrument)", as in round 98. Timm (pages of the EVAL half, own 30-replicate null) is reported.
- **Classification.** Holm over 20 cells. The spelling-vs-set statement uses round 98's `classify`.

**Natural-text separation.** Voynich EVAL-half phi_ex after length matching (200-replicate null, seed 98000 as round 98) is compared with:
1. round 98's g_nat (`results98/rule_natural.json`; 0.012 PFX4, 0.011 PFX6);
2. a **size-matched g_nat**: for each of the Herbarium 1485, Della Pittura and Pliny, the first pages that reach the EVAL half's eligible-line count, scored with letter prefix sets, length matching, own 30-replicate null (seeds 3,110,000 + 1000k). g_nat_size = max over the three of (phi_ex_LM + 2 null sd).

"Beyond natural layout" means Voynich phi_ex_LM exceeds g_nat_size (primary for T1) and round 98's g_nat.

**Part A (reported).** C, B, S, P, Cs and phi_ex on the EVAL half (LM and unmatched), the FIT half (LM) and all of Currier B (LM), for both prefix sets, with 200-replicate nulls (seeds 98000..98199). Per-stem tables (top 18) for the EVAL half.

**T1 verdict.** On d1, each prefix set gets round 98's spelling-vs-set statement. If PFX4 and PFX6 agree, that is the d1 verdict. If they differ, the verdict is "prefix-set dependent" with both statements. d2 gets the same treatment. If d2's verdict differs from d1's, the headline adds "split-direction dependent" and gives both. The layout statement and the natural-text separation are reported per direction and prefix set. Rule for comparing with round 98: if the balanced B halves give "selected set", the round-98 EVAL ambiguity is attributed to the quire split. If they give "neither" or "spelling rule", it is not attributed to the split.

Scripts: `1100_t1_lib.py` (split), `1101_t1_models.py` (simulations, controls, natural size-matched gate, Timm), `1102_t1_gates.py` (gates from the simulations only, before Voynich), `1103_t1_voynich.py`, `1104_t1_verdict.py`. Checkpoints: one JSON line per finished job in `results110/work/` (resumable), and a progress log line every 20 jobs.

---

## T2 (issue #438): round 93e Version B with a real planted amount control

**Why.** Version B of round 93 (`scripts93/PREREG93e_SHAPE_VS_WORD.md`) read "no amount-like signature in opener words": openers repeat less than words of their own page. No positive control showed that the signatures would detect real amount tokens placed at the opener position.

**Instrument (unchanged code).** The four text signatures of `scripts93/938_numbers.py::t93e`, imported:
- **B-S5a**: hapax share of opener words against words drawn from the same page (1,999 draws, two-sided);
- **B-S5b**: top-5 share (same null);
- **B-S4**: ending concentration, the share of the 3 commonest last units, against body words with the same first unit and length (1,999);
- **B-S3**: minus the mean adjacent-position MI, positions 1-4 (same pool, 1,999).

Units are `common93.split_units` of the 10b units. The opener rows are the 741 round-93 paragraph rows (`results93/catalogue.json`, corpus 10b). The **T2 family is these 4 signatures, Holm over 4.** The amount-like rule is `verdict_93e`: a Holm-significant hit in the amount direction (lower hapax, higher top-5, or higher ending concentration), with the shuffled-Voynich text control quiet. B-S3 and B-K cannot carry the label (as in round 93). Round 93's 28-comparison result is quoted beside the new one, unchanged. For Voynich, B-S4 and B-S3 use round 93's rows and pools (gallows openers, pool = body words with the same initial gallows and length). For planted corpora the planted rows are used, with pool = body words of the same first unit and length if there are >= 20 of them, else the same length. The R93 text controls (Bede, Dante, substitution Latin, Timm, shuffled Voynich) are re-run.

**Planted amounts (real forms; `scripts110/1110_t2_amounts.py`).** Each opener word is replaced by one **amount token**: the amount of one entry written as one word, with units = characters. The pools are built from attested period texts already in `data63/units63.json` (sources and licences in `data63/SOURCES.md`):
- **ROM (Roman numerals with denominations).** From J. Raine (ed.), *Wills and Inventories ... Archdeaconry of Richmond* (Surtees Society 26, 1853; documents from the 1440s on): every run of (Roman numeral, denomination) pairs, with denomination in {li, s, d, ob}, is joined into one token, for example `iijsiiijd`. The numerals keep the final-j form as printed (`iij`, `xiij`). Form references: C. T. Martin, *The Record Interpreter* (2nd ed., 1910), for li./s./d./ob.; L. C. Hector, *The Handwriting of English Documents* (1958), for minuscule Roman numerals with final j.
- **ARA (Arabic numerals with denominations).** From J. Raine (ed.), *The Durham Household Book ... 1530-1534* (Surtees Society 18, 1844): digit tokens with an attached or following denomination (li, s, d, ob) are joined, for example `3d` or `13s4d`. Bare digit tokens of 1-4 digits followed by a measure or a denomination are also counted. Form reference: G. F. Hill, *The Development of Arabic Numerals in Europe* (Oxford, 1915), for Arabic amounts in 15th- and 16th-century accounts. This is the edition's printed form, and the manuscript's own form may differ (disclosed limit).
- **ABBR (abbreviated spelled-out quantities, recipes).** From the recipe texts *The Forme of Cury* (c. 1390), *The good huswifes jewell* (1587) and *The widowes treasure* (1588): every "count + measure" phrase is extracted (count = a/an/one ... twelve, half/halfe, or digits; measure = pound, ounce, dram, scruple, handful, pint, quart, spoonful, grain, gallon, with spelling variants). It is then written in the Latin apothecary abbreviation with a Roman count, for example "two ounces" -> `uncij`, "halfe a pound" -> `libss`, "a handful" -> `manj`. The abbreviations (lib., unc., dr., scr., man., pug., gr.) and ss = semis follow A. Cappelli, *Lexicon abbreviaturarum* (1899). The values are attested. The abbreviated spelling is a documented convention applied by us, not a transcription (disclosed limit).
- **MIX.** Each planted row draws its family uniformly from ROM, ARA and ABBR.

**Length matching.** A row whose opener has n units gets a token of exactly n characters, drawn from the family pool with probability proportional to its attested frequency. If no token of length n exists, the nearest length is used (shorter on ties), and the achieved exact-match share is reported. The planted token replaces the opener in the row and in the running corpus, so the page pool contains it once.

**Positive control (gate, before any Voynich T2 number).** Base = the real corpus 10b. Plant rate 1.0 (every opener), 30 planting seeds per family (110300 + 100f + j), each with its own null draws. **G2-pos: amount-like label in >= 80% of seeds**, per family, and for MIX. Sensitivity rates 0.5 and 0.25 are reported, not gated. The same plants on the Bede-on-skeleton control (round 93's `sim37.lay` corpus) are reported, not gated.
**Negative control.** Voynich body words with the same length (from other paragraphs) are planted at rate 1.0 (30 seeds, 110700 + j). **G2-neg: amount-like in <= 20%.** The shuffled-Voynich text control must be quiet (round 93's rule).

**T2 verdict.** If G2-pos passes for MIX and G2-neg passes, Voynich gets `verdict_93e` on the 4-signature family, and the families whose gate passed are named. A family whose gate fails is reported as "not detectable by this instrument". If MIX fails, T2 is "inconclusive (instrument)". Scripts: `1110_t2_amounts.py` (pools), `1111_t2_run.py`. Results: `results110/t2_*.json`.

---

## T3 (issue #376, the @165 plain alternative): is @165 an ordinary glyph variant?

**Why.** v101 writes @165 (f54r line 11, `cho` + @165) with the same code `Q` as the final glyph of `dam` on the same line (`8aQ`), that is, EVA m (`results30/canon/README.md`, foreign-strokes section). The composite reading (Hudd 93 + turned d) was tested in `results30/canon/composite_165/`. The plain alternative, that @165 is an embellished ordinary final glyph, was not tested.

**Queries.** The four @165 traces of `tools/glyphs/pair_hudd.py::at165_masks()`:
- **corrected head + stem** (the PR #358 corrected trace, primary);
- corrected head + stem + foot;
- without diagonal;
- with diagonal (contains foreign ink; reference only).

The v2 svg `results30/v2/glyphs/at165.svg` is a fifth row. Every result is shown for every trace.

**Classes (font v3 crops).** The crops come from `scripts95/951_masters.py crops`: round-22 aligned spots, own-ink crops, hand-balanced. Clean is defined as in font v3 (`_master_job`): not clipped, interline or box-cut, and skeleton coverage >= 0.6 against the v2 shape. Candidate classes, as named in the issue and by v101:
- **m** (v101 `Q`; the 'am' final: in corpus 10b m follows a in 707 of 939 cases, so the m class is mostly the 'am' final; the crops carry no context, so no separate am-only class);
- d, l, r, y, g, n, s (the other word-final or v101-neighbouring glyphs; g has few crops and is flagged low-n).

Null classes are all other font v3 crop classes. Per class, the clean crops are split by seed 110500: held-out = floor(n/3), at most 30; members = the rest, at most 60. A class enters with >= 10 members.

**Metric.** Round 45's combined shape + structure distance D, with the constants calibrated exactly as `pair_hudd.py` (v1 queries x letter pool). It is run **clean** and **fast-hand** (`pair_hudd.fasthand` applied to every shape). The orientation is fixed (no rotation or mirror), because a variant of a glyph of the same script keeps its orientation.

**Statistics per class X and query q.**
- Member scores s_i = median D(c_i, other members of X), leave-one-out.
- Query score s_q = median D(q, members of X).
- Twin index TI_X = s_q / median(s_i).
- Percentile of s_q among the s_i.
- **Inside X** if s_q <= the 95th percentile of the s_i; **outlier** otherwise.
- Null of random glyph classes: crops of every other class (up to 10 per class) scored against X give the non-member distribution. Reported: the member vs non-member AUC (how well the metric separates X) and the percentile of s_q among the non-members.
- Nearest class = argmin TI over all classes.

**Controls (gates before the @165 numbers).**
- **G3-pos (planted descender):** every held-out m crop gets a planted descender: a vertical stroke of the crop's median pen width, from the lowest ink of its rightmost third down 1.0 x-height. It must be **inside m in >= 80%** (each mode). If it fails, an "outlier from m" result for @165 reads "inconclusive (instrument)" for that mode.
- **G3-acc:** held-out crops of all classes are assigned to their nearest class by TI. Accuracy must be >= 3 x chance (1 / number of classes), or nearest-class statements are "inconclusive (instrument)". The inside-own-class rate of held-out crops is reported (about 0.95 expected).
- **Negative:** the 22 other single-example glyphs (`composite_165.SINGLE_EX`, v2 svgs) are scored the same way, reporting the share inside each candidate class and their nearest classes. If more than half of them are inside some candidate class, an "inside" result for @165 is labelled non-specific.

**T3 verdict, per trace and mode.**
- "ordinary-glyph variant of X": inside a candidate class X and X is the nearest class;
- "inside X but nearer Y": inside X, but another class is nearer;
- "outlier (not an ordinary variant of any candidate)": outside every candidate class.

The headline is the primary trace when clean and fast-hand agree; otherwise "mode dependent", with both. Scripts: `1120_t3_shapes.py`. Results: `results110/t3_*.json`, plus a figure.

---

## Outputs and order

1. This prereg is merged.
2. T1 simulations and gates (`1101`, `1102`) are written before `1103`.
3. T2 positive and negative controls are computed and written (`results110/t2_controls.json`) before the Voynich signatures in the same script run.
4. T3 controls are written (`results110/t3_controls.json`) before the @165 rows.

Report: `scripts110/REPORT110_FOLLOWUPS.md`, verdict per test first, then controls and limits. Results only in `results110/` (new files). No published report and no earlier results file is edited.
