> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 111 preregistration: the marks over the bench (how many kinds, same-but-sloppy or different)

Written 2026-11-22 and merged before any mark is extracted, clustered or counted on the Voynich images. Deviations go in a dated "Deviations" section of the report, never silently. Structural only: no decipherment is claimed and no meaning is assigned to any mark. Results are numbers against controls. Corpus 10b, `scripts10/lib10.py` and the `data10/` controls where text statistics are needed; nulls have at least 30 seeds; every test has a positive control that must pass before its Voynich verdict is read. CPU only, at most 2 threads (`OMP/MKL/OPENBLAS_NUM_THREADS=2`), `nice -n 10`. No network calls in the scripts.

**The project owner (verbatim):** [project hypothesis, see Research Questions in the ledger]

**His model (as relayed):** the marks may be several DIFFERENT signs, like Latin abbreviation marks (tilde, macron, hooks, each with a different function; cf. the Cappelli "esse" sign), which the transcription lumps together as one `sh`.

**Background.** EVA writes the bench `ch`, and the bench with a mark above it `sh` (the "plume"). Round 100: 40 % of `sh` word types have an attested `ch` twin (1.3 % for random pairs). Font v3: `sh` separates hands 1 and 2 (z +4.4). Round 46's OCR confuses ch and sh (21 / 14 cases). Round 35 catalogued odd @-codes; `@150` is "a ch bench with a tick". RF1b and v101 may separate mark forms that ZL merges.

**Known before this file (disclosure).** No mark has been extracted, measured or clustered. The author has computed only metadata and looked at a few images:
- Round-22 aligned records (`tools/glyphs/eva_canon.aligned_records_with_index`, unchanged code) on its 90 pages: ch 2,600, sh 937, cth 289, ckh 171, cph 47, cfh 12; bench @-codes inside the alignment: 1 (`@150`). Round 35 lists 65 @-code occurrences inside benches and 2 `@150`.
- The line-map check below applied to those bench records: 3,502 pass, 359 are too far from any "ok" mapped row, 195 sit on a row that the map identifies as another ZL line. Passing sh by hand: 1: 485, 2: 279, 3: 49, 5: 14.
- One calibration sheet of 24 aligned ch/sh boxes on f10r (to see the frame). Some boxes cover only part of a bench, and one sh box shows a plume. Nothing was measured on it.
- The top 700 px of the LJS 174 f. 76v text column (to see whether it has abbreviation marks: it has bars, wavy strokes and superscript letters). Nothing was measured on it.
- Which pages the stroketrace v2 book run had finished (62 of the 90 aligned pages at writing).

---

## Inputs (frozen)

| Input | Use |
|---|---|
| Round-22 aligned records (`eva_canon.aligned_records_with_index`) | Where each EVA unit sits on the image (box in the round-17 deskewed frame, line centre `cy`, x-height `xh`), 90 pages |
| `results35/occurrences.json` + `locations.json` | Bench @-codes (`in_bench` true, or `@150`), high and medium boxes only (page pixels, moved into the deskewed frame) |
| `data96v2/line_zl/line_zl_map.v1.json` | Line identity check (below) |
| Stroketrace v2 page traces, shipped config v2.3 (`var/stroketrace_v2/stage/results96/stroketrace/pages/*.json`, `params_hash` d9231624deddf535) | The strokes. Pages not yet finished by the book run are waited for, not re-traced with another config |
| `results17/cache/dark/*.npz` (`theta`, `ty`) | Page pixels <-> deskewed frame: x' = x cos t + y sin t, y' = −x sin t + y cos t + ty |
| `ledger/sources/voynich_nu_transliterations/` ZL3b-n, RF1b-e, GC2a-n (v101) | Transcription codes at each bench |
| Page metadata as `scripts95/common95.page_meta` | Hand, section |
| `results95/font_v3` | Hand labels and glyph names only (no new font work) |
| LJS 174 f. 76v master TIFF (`0331_0163.tif`, Penn OPenn, public domain; data101 `bastarda_ljs174` provenance) | Real positive and negative controls |

**Line identity check.** A bench record is kept only if its page is mapped in `line_zl_map.v1`, the nearest "ok" row to its `cy` is within 0.35 pitch, and that row's ZL line number equals the record's line number. Records that fail are counted and dropped (they may carry the wrong ZL text).

**Units.**
- **Primary (shape analysis):** ZL `ch` and `sh` records that pass the line check, plus `@150`.
- **Census only (detached marks):** `cth ckh cph cfh` and the bench @-codes. Their own gallows rise above the bench, so only marks NOT connected to the glyph are counted.
- **Comparison glyphs:** `e`, `i`, `o` (same rule as the primary units) and the gallows `k t p f` (detached marks only, above the gallows top). Seeded sample of at most 400 records per letter (seed 20261122).

## C1. Census: extraction rule (frozen; one dev adjustment allowed, see below)

Everything is in the deskewed frame, in x-height units (xh from the line). Band top T = cy − xh/2. Box [x0, y0, x1, y1] = the aligned box. Tracer strokes are moved into the frame and resampled at 1 px.

1. **Excluded strokes.**
   - Any stroke whose connected component (`comp`) reaches above T − 2.2 xh: a descender from the line above, or a tall ascender.
   - Any stroke with a point inside the x-height band (y' > T + 0.2 xh) at x outside [x0 − 0.1 xh, x1 + 0.1 xh]: a neighbour's glyph.
2. **Mark pieces.** Points of the remaining strokes with y' < T − 0.15 xh and x in [x0 − 0.2 xh, x1 + 0.2 xh]. Each maximal run of such points along one stroke is a piece. Pieces shorter than 0.15 xh are dropped.
3. **Mark present** if the pieces total at least 0.3 xh of centreline. The mark is the union of its pieces.
4. **Attached** if a piece continues along its stroke into the band, or shares `comp` with a stroke that has at least half its points inside the box.
5. **Detached-only units** (bench gallows, gallows, bench @-codes): pieces of the glyph's own component are removed first. For the gallows, the pieces must lie within 0.8 xh above the gallows top (top = the highest point of the glyph's own strokes inside the box), not in the band above the bench top.

**Recorded per instance.** page, ZL line, unit index, word, ZL unit, the RF1b and v101 codes at that spot (below), hand, section, box, present, and for a present mark:
- n_pieces, n_components, attached, closed (a closed traced stroke, or two piece ends within 0.15 xh enclosing ink-free area), dot (length < 0.4 xh and extent < 0.4 xh);
- the 12 continuous features of C2;
- position class: base x of the mark relative to the box, left c (< 0.4) / centre (0.4-0.6) / right c (> 0.6).

**Transcription codes at each bench.**
- **RF1b:** unit-by-unit difflib alignment within the line (as `scripts35/354_transcribers.py`); the RF1b unit opposite the ZL unit.
- **v101:** lines with the same locus and the same word count (as `scripts28/283_v101.py`). The v101 bench letters B101 are fixed from the files before any image work: the v101 characters whose rate in words that contain ZL ch/sh is at least 5 times their rate in words without any bench. Inside a paired word, ZL benches and B101 characters are paired in order when the counts match; otherwise the code is "unpaired".

**Dev adjustment (once).** Before the validation sample is drawn, the author may change the numeric thresholds in steps 1-3 once, judged only on a dev set: 40 bench records from 8 dev pages (f1v, f2r, f3r, f3v, f4r, f8r, f9r, f11v) checked by eye. The change and its reason go in a dated deviation note. Dev pages are excluded from the validation sample. They stay in the census.

**Validation (gate).**
- **Sample.** At least 120 instances, seeded, outside the dev pages: 40 ZL sh, 40 ZL ch, 20 bench gallows or bench @-codes, 20 comparison glyphs (e/i/o/gallows).
- **Two blind passes.** Two independent labelers (separate agent sessions). Each sees only the image crop, with the glyph's box drawn. Neither sees the EVA code, the extractor output or the other pass. Each pass uses its own shuffled order.
- **Questions:**
  1. Is the boxed glyph a bench? (yes / no / unclear)
  2. Is there a mark above it that belongs to it (not a neighbour's ascender, not the line above)? (yes / no / unclear)
  3. If yes: attached or detached?
  4. If yes: over the left part, the centre, or the right part?
  5. If yes: number of strokes (1 / 2 / 3+).
  6. If yes: form, from straight bar or tick / curved stroke / hook / loop / dot / wavy / other.
- **Reported:** Cohen's kappa between the passes for Q1-Q4, and the extractor against the consensus (the items where both passes agree) for Q2-Q4.
- **Gate:** extractor-vs-consensus kappa ≥ 0.6 for presence (Q2), and attachment accuracy ≥ 0.75 on agreed marks.
  - If the gate fails, the census is labelled "instrument-limited". C2 and C3 still run, but their verdicts carry that label.
  - Q1 = "no" rates are reported as the alignment error rate.

**Census readouts.**
- Counts of marks per unit, per hand and per section.
- P(mark | ZL sh) and P(mark | ZL ch), with Wilson intervals. The cells where ZL and the image disagree are candidate transcription slips, listed for the dashboard, not corrected.
- Mark rates over e, i, o and the gallows.
- The RF1b and v101 code tables at the benches.

## C2. Same-but-sloppy or distinct types (clustering)

**Marks used.** Present marks on primary units (ZL ch or sh or `@150`), pages of hands with at least 40 such marks ("analysed hands"; expected 1 and 2, perhaps 3). All marks are reported; only analysed hands enter the decision.

**Continuous features** (fixed transforms, then z-scored within hand):
1. log(total length / xh)
2. height of the mark top above T, / xh
3. horizontal extent / xh
4. cos 2θ of the principal axis of the mark points
5. sin 2θ of the same axis
6. straightness (chord / length of the longest piece)
7. log1p(total absolute turning / length)
8. net signed turning of the longest piece, run from its lowest point upward
9. base x relative to the box
10. centroid x relative to the box
11. height of the lowest mark point above T, / xh
12. median pen width / xh

Discrete features (n_pieces, attached, closed, dot) are described per cluster but not clustered on.

**Raster descriptor** (for method M2). The mark pieces are drawn with their traced width into a 24 × 16 grid. The grid spans x from −1.5 to +1.5 xh around the box centre, and y from T − 1.8 xh to T + 0.2 xh. The raster is blurred (σ = 1 cell), then reduced by PCA to the components that keep 90 % of the variance (at most 10), within hand.

**Methods (both must agree for a decision).**
- **M1, Gaussian mixture + BIC** on the 12 features. Full covariance, k = 1-6, 5 restarts.
  - Statistic ΔBIC = BIC(1) − min_k BIC(k).
  - Within-hand null: 30 seeded datasets of the same size drawn from one Gaussian with the hand's own mean and covariance, each run through the same fit.
  - k = 1 is rejected when the observed ΔBIC is above the null's 95th percentile and z ≥ 2. Then k̂1 = argmin BIC; otherwise k̂1 = 1.
- **M2, k-means + gap statistic** on the raster PCA (Tibshirani, Walther & Hastie 2001). k = 1-6, B = 30 uniform reference sets in the box of the data's principal axes (the within-hand null). k̂2 = the smallest k with Gap(k) ≥ Gap(k+1) − s(k+1).

**Per hand.** A hand shows discrete types if k̂1 ≥ 2 and k̂2 ≥ 2. Stability: 30 bootstrap resamples of the hand's marks; the share that gives the same k̂ by each method is reported as the confidence.

**Across hands (recurrence).** For each ordered pair of hands (A, B) that both show types:
- Fit A's M1 model (k̂1 of A) and label B's marks with it. Compare those labels with B's own M1 labels by ARI.
- Null: refit A's model on 30 Gaussian-null samples of A (same k), label B, and compute the ARI.
- The types recur if the ARI is at least 0.3 and z ≥ 2 for at least one ordered pair.
- Matched types get one book-wide name each: Hungarian matching of centroids (pooled within-hand z-scores) to the largest analysed hand's types.

**Verdict.**
- **"k distinct mark types"**:
  - at least one analysed hand shows discrete types;
  - when at least 2 hands are analysed, the types recur;
  - the controls below pass.
  - k = the number of book-wide types that recur; non-recurring hand-only types are listed apart.
- **"Types in one hand only (not recurring)"**: a hand shows types, but they do not recur across analysed hands.
- **"One mark with continuous variation (same and sloppy)"**: no analysed hand rejects one mode by either method, and the positive control (a) passes (the methods could have seen types).
- **"Not decided"**: M1 and M2 disagree in the hands, or a control fails as stated below.

**Positive controls (run and read before the Voynich verdict).**
- **(a1) Real abbreviation marks of several types.**
  - Source: LJS 174 f. 76v (Prague 1401-1404, bastarda), traced with stroketrace v2 (same shipped config, whole text column).
  - Line rows: projection peaks. x-height: the median height of the band ink.
  - Marks: the same piece rule (steps 1-3) over host spans. A host span is the run of band ink directly under the mark, ±1 xh.
  - Every candidate is labelled by one blind labeler from a fixed menu: bar or macron / wavy or tilde / hook or curl / loop or superscript letter / not a mark / unclear. The labeler never sees the clusters.
  - **Pass:** on the forms with at least 15 members, k̂1 ≥ 2 and k̂2 ≥ 2, and ARI(M1 clusters, eye forms) ≥ 0.30.
  - **If fewer than 2 forms reach 15 on f. 76v:** one more LJS 174 page in the same hand is fetched (a dated deviation), or (a1) is reported as not runnable.
- **(a2) Synthetic, three types.**
  - Marks: a bar, a plume and a small loop, 100 of each. They are drawn with the stroketrace v2 quill model (`synth2.nib_widths` / `ink_layer`) above real unmarked ZL-ch benches (hand 1 crops, page RGB), then traced by v2. The census rule is applied unchanged.
  - Bar: angle N(0°, 10°), length 1.0 xh × lognormal(0, 0.25), hovering 0.3 ± 0.1 xh above the centre.
  - Plume: start over the right c (U[0.6, 0.9] of the box), rising at N(60°, 12°), length 0.8 xh × lognormal(0, 0.25), bend N(0.5, 0.3) rad, attached with a gap of |N(0, 0.08)| xh.
  - Loop: closed ring of diameter 0.4 xh × lognormal(0, 0.2), centred above the centre at 0.35 ± 0.1 xh.
  - **Pass:** k̂ ∈ {2, 3, 4} by both methods, and ARI ≥ 0.5, at n = 300. The same at n = 60 (20 each) is reported as power at small hands, not gated.
- **(b1) One synthetic type with realistic variation.**
  - 300 plumes with the plume law above, all spreads × 1.5.
  - **Pass:** k̂1 = 1 and k̂2 = 1. The unscaled spread is also reported.
- **(b2) One real type.**
  - The largest eye-labelled LJS form on its own.
  - **Pass:** k̂1 = 1 and k̂2 = 1.

**Reading the controls.**
- A method that fails (b1) or (b2) is uncertified. The verdict then rests on the other method and is labelled "partially certified".
- If both methods fail (b), or (a1) and (a2) both fail, the verdict is "not decided (instrument)".
- If only (a1) fails, it is reported. The verdict needs (a2) and is labelled "synthetic power only".

## C3. Do the types behave differently? (only if C2 finds at least 2 types)

**Labels.** Each analysed mark gets its book-wide type. Marks whose M1 posterior is below 0.6 are left out and counted.

**Contexts, from the ZL line** (word boundaries from the round-22 reference line):
1. position of the bench in its word: initial / medial / final / whole word;
2. the next unit in the word, or word end (the 8 most common values + other);
3. the previous unit, or word start (the 8 most common + other);
4. section;
5. place of the word in the line: first / last / other;
6. paragraph-first line: yes / no.

**Statistic and null.**
- Statistic: I(type; context | hand) = Σ_h (n_h / n) I_h, with plug-in mutual information.
- Null: type labels shuffled within hand, 1,000 permutations; z, p, Holm over the 6 contexts.
- Secondary null: shuffle within page, which guards against page-level drift such as one session's pen.
- Hand itself: the type mix per hand is reported, with a page-block permutation (hands' page labels shuffled), as description.

**Controls.**
- **Positive, real:** the ZL ch-vs-sh label on the same benches, through the same machinery. It must give at least one Holm-significant context.
- **Positive, planted:** a 2-way label that follows "next unit = o" with 70 % fidelity, at the observed type proportions. It must be detected in context 2.
- **Negative:** 30 seeded random labellings at the observed proportions. The per-test false-positive rate must be ≤ 10 %.

**Reading.**
- At least one context that is Holm-significant under both nulls, with the positive controls passing, is **"the types behave differently"**. This supports separate signs.
- No context significant under the within-hand null is **"the types behave alike"**. This supports allographs: the same sign drawn differently.
- Mixed cases are reported as such.
- **Caveat stated in advance:** a link only to the next glyph can be graphic accommodation (room for a following ascender). It is not by itself evidence of a different function.

**External codes.** Contingency of the book-wide types against the v101 bench codes and against the RF1b codes, with ARI and a within-hand label shuffle (30 seeds). This is description: it says whether an existing transcription already separates these shapes.

## C4. Outputs for the project owner

- **Contact sheets** `results111/sheets/`: every mark, grouped by type and by hand. If one type is found, they are grouped by hand, plus the M1 sub-clusters labelled "not certified".
- **Dashboard Groups tab:** collection `glyph_group`, set id `r111-bench-marks`, one group per type × hand. Groups are capped at 120 members, nearest to the centroid first. Extra groups:
  - "ZL ch with a mark found";
  - "ZL sh with no mark found";
  - "uncertain type".
  - The project owner can flag members that do not belong.
- **Explore "Sort the marks" check task:**
  - only if the deployed workshop accepts `kind: "check"` (it is in the workshop development branch);
  - items: crop region, readings (ZL unit, census type);
  - options: the type names + "no mark" + "not a bench" + "not sure";
  - at most 200 items per record.
- **Corrections layer, only if at least 2 types are found:** `data111/bench_mark_types.json`, with a proposed annotation per bench: `sh` + type index, written `sh₁` / `sh₂` …, or the closest RF1b / v101 code if one matches a type with ARI ≥ 0.5. The corpus is not edited.
- **Report** `scripts111/REPORT111_BENCH_MARKS.md`:
  1. verdict first;
  2. The project owner verbatim;
  3. census numbers;
  4. the validation gate;
  5. the cluster test;
  6. behaviour;
  7. controls;
  8. deviations;
  9. limits.

## Limits stated in advance

- **Coverage:** 90 round-22 aligned pages, mostly herbal hands 1 and 2. Hands 4 and 5 are barely covered. A type confined to unaligned pages cannot be seen.
- **Boxes:** the round-22 boxes are noisy. The line check removes wrong-line records, but not boxes that are shifted within a line. The validation's Q1 measures that error.
- **Instrument:** the tracer misses faint hairlines and can merge a plume with its bench into one stroke. The point-level piece rule is meant to handle the merging. Real pen direction is not established for v2, so direction is not used as a feature.
- **Null:** a single Gaussian is a strict one-mode null. Real single-type variation is skewed, so the M1 test can over-split. Controls (b1) and (b2) are there to catch that.
- **Meaning:** a "type" is a shape class. Different behaviour supports a different sign in the writing system. It says nothing about what any mark stands for.
