> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 116 preregistration: glyph segmentation from the ink

Goal issue: #447 (the glyph atlas: every glyph located, typed and verified).

**Problem.** Rounds 112 and 115 placed glyph boxes by aligning ZL units to the ink. By eye, about 33% of round 115's boxes hold one whole glyph, and about 21% are the right glyph in the right box (`scripts115/REPORT115_ATLAS.md`, T2). The boxes inherit ZL's layout.

**This round** segments glyphs directly from the ink, without any transcription, and reconciles the segments with ZL, RF1b and v101 only afterwards.

This file is committed and merged before any segmentation output is measured. The round is geometry only. It makes no reading or meaning claim, and it assigns no meanings.

## 1. Inputs (fixed)

| Input | Use |
|---|---|
| Lines | The 3,462 mapped lines of `data112/lines108.json` (line map `data96v2/line_zl/line_zl_map.v1.json`), with frame `theta`/`ty`, `cy` and pitch `p` |
| Strokes | stroketrace v2 page files from the v2.3.1 book re-run (`var/stroketrace_v2/stage/results96/stroketrace/pages/`) where present at build time. Otherwise v1 (`results96/stroketrace/pages/`). Each segment records its `trace`. |
| CTC peaks | Round 108 OCR v2 greedy reading (`results108/book_reading108.json`, reader `v1map_v2`, unit frame boxes). Round 46's CRNN (v1) greedy decode of round 108's r46 line inputs. **Only the x positions of non-blank peaks are used. The unit labels are discarded.** |
| Templates | Font v3 per-hand masters (`results95/font_v3/glyphs/VoynichWorkshop-Hand{1..5}/*.svg`; frame: baseline y = 2550, x-height 400 units). The all-hands master is the fallback where a hand has none. |
| Labels (extra) | The project owner's taps from the Explore tasks "Is this one glyph?" (`r112-one-glyph-*`) and "Which symbol is this?" (round 115 `pick`), where any exist. They are used for dev tuning only and never enter the gold set. |

**No transcription enters segmentation.** ZL, RF1b and v101 are used in only two places:
- in the reconciliation step after segmentation (section 6);
- in choosing *where* gold windows are sampled (section 3). There, round 112's instance positions are used to find, for example, a gallows to centre a window on. Labellers never see any transcription.

## 2. Method (ensemble)

All work is per line, in the line-map frame (deskewed by the page's `theta`/`ty`). Each line has a strip from `cy - 1.6p` to `cy + 0.9p`.

**Own ink.** A stroke belongs to the line whose core band (`cy - 0.75p` to `cy + 0.45p`) holds the largest share of its resampled points. Strokes longer than 3p are treated as drawings and excluded. The own-ink strokes are rasterised with their traced widths into an ink strip.

**(a) Stroke-graph cut evidence, per column x:**
- **pen-lift:** no own ink in the column, or a gap between two stroke connected components (the tracer's `comp`);
- **minimal ink:** the own-ink pixel count in the column's core band;
- **crossings:** the number of distinct strokes crossing the column;
- **direction:** the slope of the crossing stroke segments. A thin, near-horizontal connector at or below mid-x-height scores as a likely join (ligature). A vertical stroke scores as a non-cut.
- **stroke ends:** the free ends of strokes, and stroke junctions within the column's neighbourhood.

**(b) CTC peaks.** The cut evidence is the distance from x to the nearest non-blank peak (v2 and v1 separately), in pitches. Cuts midway between peaks score well. Cuts on a peak score badly.

**(c) Template sweep.**
- Font v3 masters of the line's hand are scaled so that their x-height matches the line's measured x-height band.
- Candidate segments between candidate cuts (widths 0.08 to 1.8 p) are scored by normalised correlation of their own-ink image with every template, after horizontal fit.
- A dynamic programme over the candidate cuts chooses the best sequence of whole glyphs. It minimises the sum of cut costs ((a) + (b)), template misfit, and a width prior from the matched template.
- This yields, for each segment, a type (top template), the top 3, and a confidence (softmax over template scores, times the cut confidence).

**(d) Composite templates.** These glyphs are explicit single templates, so the programme does not cut them apart:
- benches `ch sh cth ckh cph cfh`;
- the gallows `k t p f` and their flat-bar and hook variants;
- the paragraph gallows;
- the plume.

In addition, a cut is penalised inside the x span of a gallows' tall stroke (ink rising above `cy - 1.0p`), unless pen-lift evidence is strong there.

**Weights.** The ensemble weights (a few scalars: pen-lift, minimal ink, crossings, direction, CTC, template misfit, width prior) are learned on the dev pages only, by coordinate search on dev boundary F1 (section 4). Dev pages are round 112's: f54r, f10r, f13r, f20v, f26r, f33r, f39v and f103r. Dev labels come from:
- a single-pass by-eye dev set on the dev pages (same protocol as the gold set, section 3);
- The project owner's taps, where present.

The weights and code are then frozen (hash in `results116/frozen.json`) before any gold-window output is scored.

**Ablations reported** (not gated): (a) alone; (a)+(c)+(d); the full ensemble; and the full ensemble without (b), to show what the reader-trained CTC adds. The OCR v2 reader trained on ZL lines of most pages.

## 3. Gold set (fresh, by eye)

**Windows.**
- A gold window is a 4.0-pitch span of one mapped line, on a non-dev page.
- 72 windows are drawn with seed 116116, stratified:
  - by hand: 1: 18, 2: 18, 3: 18, 5: 12, 4: 3, no hand: 3;
  - within hand, round-robin over sections;
  - by glyph class: each window is centred on one instance of its focus class (round 112's position is used for sampling only). The classes are gallows, bench, loop (`o a d g q`), stem (`i l r n m`), round (`e c s y`) and rare (@-codes and other units with fewer than 200 corpus occurrences), 12 windows each, round-robin across the hand quota.
- Windows whose centre line is unmapped or has no own ink are redrawn with the next seed draw.

**Sheets.** Each window is rendered from the page scan, deskewed into the frame, at about 4× magnification. It shows:
- a clean copy;
- a copy with a numbered vertical grid every 0.1 p (about 41 lines), numbered at top and bottom.

A reference panel shows every font v3 glyph with its EVA name. Sheets carry no transcription and no machine output.

**Task.** For every glyph lying entirely inside the window, left to right, the labeller gives:
- the grid line at or just left of its leftmost ink (L) and at or just right of its rightmost ink (R);
- its type (an EVA name from the panel, or `?`);
- a confidence (sure / unsure).

Definitions:
- A bench (`ch`, `sh`, `cth`, `ckh`, `cph`, `cfh`) is one glyph, including its plume or gallows.
- `i`, `n`, `e` are single glyphs each (`iin` is three glyphs).
- Touching glyphs share a boundary at the join.
- Overlapping glyphs may overlap in (L, R).
- Ink from another line, drawings and folio numbers are not glyphs.

The guide is `scripts116/GOLD_GUIDE.md`, written with the sheets, before any labelling.

**Two blind passes.** Passes A and B are made by independent labelling agents, each seeing only the sheets and the guide. Labellers in pass A never see pass B's labels, and the reverse.

**Agreement (the reliability gate).** Boundaries are the set of distinct L and R values per window. A and B boundaries are matched one-to-one within ±1 grid line (greedy, nearest first). The 2×2 table is:
- both: matched pairs;
- A only;
- B only;
- neither: grid lines minus the other three.

The statistic is Cohen's kappa on this table, pooled over windows.
- **Gate:** boundary kappa ≥ 0.6. If it fails, the result is reported as "gold not reliable", no gold metric is quoted as a pass or fail, and the labelling protocol is revised (a new guide and a new pass, on new windows) before any claim.
- **Type kappa:** Cohen's kappa over EVA types on glyphs whose L and R both match within ±1. It gates the type-accuracy metric. If it is below 0.6, type accuracy is reported as "type gold not reliable".

**Adjudication.** Glyphs on which A and B disagree are settled by an adjudicator agent. The adjudicator sees both labellings drawn on the sheet, but no machine output. The gold glyph set per window is:
- agreed glyphs: L and R are the mean of A and B;
- plus adjudicated glyphs.

Gold types: agreed types, or the adjudicator's type. `?` stays unknown and is excluded from type accuracy.

**Size.** ≥ 400 gold glyphs. If adjudication leaves fewer, more windows are drawn by the same rule before scoring.

## 4. Metrics (fixed)

All metrics are measured in x along the line, in the frame. Only segments whose centre lies within the labelled span of a gold window count. Gold glyphs are those fully inside the window.

**One-glyph.** A segment s holds exactly one glyph iff there is a gold glyph g such that:
- `|s ∩ g| ≥ 0.7 |g|` (g is mostly whole);
- `|s ∩ g| ≥ 0.5 |s|` (s is not mostly something else);
- every other gold glyph h has `|s ∩ h| < 0.3 |h|`.

The one-glyph share is the fraction of counted segments that hold exactly one glyph.

**Boundary F1.**
- Segment boundaries are segment edges. Edges within 0.05 p of each other merge.
- Gold boundaries are the gold L and R values, merged the same way.
- Matching is one-to-one within τ = 0.15 p.
- F1 is micro-pooled over windows.

**Type accuracy.** Among segments holding exactly one gold glyph of known type, the share whose predicted type equals the gold type. Font variants fold to their base letter (`f_flatbar` → `f`, `para_k` → `k`). Benches are named by EVA.

**CIs.** 95% percentile CIs from 2,000 window-cluster bootstrap resamples. Paired differences use the same resamples.

**Baselines on the same gold windows.**
- Round 112: `data112/glyph_instances.jsonl.gz` `box_frame` x ranges.
- Round 115: `data115/ink_transcription/ink115.jsonl.gz` glyph boxes, mapped into the frame.

## 5. Targets and decision rules

Only if the gold gate passes (boundary kappa ≥ 0.6):

| # | Claim | Pass rule |
|---|---|---|
| T1 | Segments hold one glyph | Round 116 one-glyph share ≥ 0.70 (point estimate). The CI is reported. |
| T2 | Boundaries beat round 112 | Round 116 boundary F1 95% CI lies wholly above round 112's 95% CI (non-overlapping) |
| T3 | Boundaries beat round 115 | The same against round 115 |
| T4 | Type accuracy | Reported, with round 115's type accuracy on the same glyphs. Not gated, and only quoted if type kappa ≥ 0.6. |

The paired difference CIs are also reported. If T2 or T3 has a paired CI excluding 0 but overlapping marginal CIs, the claim is "better, not CI-separated", which is a fail of the target as written.

## 6. Reconciliation and outputs

**Reconciliation, per line (after segmentation, never fed back into it):**
- A monotone DP aligns the segment sequence to the ZL unit sequence. Substitution cost:
  - 0 if the types are equal;
  - 0.5 if the ZL unit is in the segment's template top 3;
  - 1 otherwise.
- Insertion and deletion cost 1. A ZL word space against an ink gap of at least 0.2 p costs 0.
- RF1b and v101 units are carried through round 115's ZL-pivot crosswalk (`map_onto`, `data115/v101_eva_map.json`).

**Outputs (versioned beside round 115's; nothing of round 115 is overwritten):**
- `data116/ink_glyphs/` holds one record per segment: id, page, line, frame x0/x1, page polygon, type, top 3, confidence, cut confidences, trace, and the aligned ZL / RF1b / v101 units.
- `data116/ink_reading/` holds the ink reading layer v2 (`ink116`), in round 115's page schema.
- `data116/atlas/` holds the atlas instances from the round 116 segments, in round 115's `inst/<key>.json` schema, with version `116.1`.
- `data116/missed_symbols.json` holds the updated "possibly missed symbols" list. Segments with own ink, glyph confidence ≥ 0.5 and a non-drawing shape that align to no ZL unit, and to no RF1b or v101 unit, are candidates.
- `results116/` holds the gold labels, agreement, metrics, nulls, controls, ablations and the before/after table.

**Missed-symbol precision.** A seeded sample of 80 candidates is judged by eye, blind to the class, on sheets showing the candidate box and the line. The question is: "Is there a glyph in the red box that is not part of a neighbouring glyph?" The result is precision with a Wilson CI, set beside round 115's strong-spot precision of 0.79 (n 14).

## 7. Nulls and controls

**N1, random cuts (30 seeds).** In each gold window, the same number of boundaries as round 116 places there, put uniformly at random in the window's ink span. The result is boundary F1 and one-glyph share as a mean, sd, z and ratio.

**N2, even pitch (30 seeds).** Segments laid end to end with widths drawn from round 116's width distribution, with a random phase. Measured the same way.

**Round 116 must exceed both nulls.** z ≥ 3 is required for both metrics. Otherwise the result is "not distinguishable from a blind cutter".

**P1, synthetic positive control.**
- 200 synthetic lines are rendered from font v3 masters: random EVA words drawn from corpus 10b, glyph gaps from −0.03 p (touching or overlapping) to 0.25 p, Gaussian blur and noise.
- The image-based parts (a), (c) and (d) run on the raster. (b) is off, since there is no reader input.
- Expected: boundary F1 ≥ 0.85 and type accuracy ≥ 0.85.
- If P1 fails, the segmenter is "not interpretable (instrument)" and no gold result is claimed as a pass.

**P2, real word gaps.** On non-dev pages, every ink gap in a line's core band at least 0.25 p wide with no own ink inside it must contain a segment boundary. Expected recall ≥ 0.95.

**Controls of the "linguistic" kind** (Bede's Latin, Dante, encrypted Latin, a generated fake, shuffled Voynich) do not apply. This round measures image geometry, not text statistics. No text statistic is quoted.

## 8. Long jobs, compute, data policy

- CPU only, at most 2 threads, `nice -n 10`. No GPU.
- The book segmentation is checkpointed per page, with an advancing log in `scripts116/logs/`.
- Large intermediates go to `var/round116/`. Outputs are compact (gzipped JSONL).

## 9. Deviations

Any change after this file is merged is listed in the report as a dated deviation, with the reason, and with whether it was made before or after the measured output it affects.
