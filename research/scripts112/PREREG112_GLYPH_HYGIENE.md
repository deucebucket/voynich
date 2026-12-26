> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 112 preregistration: glyph-instance hygiene

the project owner (verbatim), after spotting a font v3 "source" crop on f43v that was really ink from line 9 written low into line 10: [project hypothesis, see Research Questions in the ledger]

Written 2026-11-22 and merged before any instance is classified, any validation sample is drawn and any crop is labelled by eye. Deviations go in a dated "Deviations" section of the report, never silently. This round measures geometry only. It makes no reading claim and assigns no meanings. CPU only, at most 2 threads (`OMP/MKL/OPENBLAS=2`), `nice -n 10`, no network calls in the analysis scripts. The workshop push scripts talk only to the local workshop server.

**Known before this file (disclosure).** The author has looked at:
- the font v3 source boxes on f43v (`results95/font_v3/masters.json`). The `f_flatbar` source `f43v:10` box [2445, 935, 2504, 1016] (round-17 frame) holds line-9 ink written low into line 10, which is the project owner's case;
- one stroketrace v2 page file (f54r) and its field layout;
- round 108's line inputs and line table (`results108/lines108.json`, commit 8da036dd).

No instance has been located, classified or counted.

## Purpose

Every glyph-level analysis should work only on instances that are one glyph with its own ink. Those analyses are the font masters, OCR training, the round 102/111 clustering and the shape tests. The messes are to be found and labelled rather than averaged in.

The product is:
- a book-wide instance table with labels and a `clean` flag;
- a clean pool per EVA unit and hand;
- counts of the messes;
- a list of carving disagreements between the ink and the transcription.

## 1. Instances

- **Unit.** One unit is one ZL glyph unit as round 46 encodes it (`scripts46/common46.encode`).
  - The benches `ch sh cth ckh cph cfh` are single units.
  - `@nnn;` is one unit.
  - `?` is a unit, and its EVA is "?".
- **Lines.** These are the lines of `results108/lines108.json` (5,745 lines: round 108's build of `data96v2/line_zl/line_zl_map.v1.json`) with a non-empty ZL label. Both `ok` and `weak` map lines are included. Every instance carries its line status.
- **Location by forced CTC alignment.**
  - Each line's round-46 input (`var/round108/in/r46/<line>.npy`, the round-46 crop rule at the corrected row) is read by round 46's CRNN (`var/round46/models_crnn/voy/best.pt`). Round 108 confirmed this as the right model for now: on round 46's 257 test lines it gives CER 0.136 at the corrected rows.
  - The ZL label, with word spaces as the model's space token, is force-aligned to the log-probabilities by CTC Viterbi. A unit outside the model's alphabet is aligned as a wildcard: the log-sum of the non-blank, non-space classes.
  - Output frame t covers input columns 4t..4t+3. These are mapped back to columns of the darkness-map frame.
- **The cell of a unit.**
  - Horizontally, the cell runs from the midpoint between the unit's aligned centre and its left neighbour's centre to the same midpoint on the right.
  - At a word edge, the cell ends at the space token's centre, or 0.6 p beyond the unit's centre, whichever is nearer.
  - Vertically, the window runs from cy − 1.3 p to cy + 0.6 p (p = line pitch). This is the band a font or OCR crop takes.
- **Ink.**
  - The ink is the stroketrace v2 strokes of the page (`var/stroketrace_v2/stage/results96/stroketrace/pages/`), moved into the map frame with the page's theta and ty.
  - If v2 has not traced a page when the final run starts, that page uses v1's strokes (`results96/stroketrace/pages/`), and the instance records `trace = "v1"`.
- **Stroke owner (own line).**
  - The core band of line n is cy − 0.45 p .. cy + 0.25 p.
  - A stroke's owner is the line whose core band holds the largest share of its centreline points.
  - When v2 marks a stroke as crossing two cores (`cross`) and gives a pen-start `origin` with `origin_conf` ≥ 0.5, the owner is that origin. This is "v2 pen-start line attribution".
  - A stroke whose points touch no core band is **floating**. Its owner is the line whose core band is nearest to its centroid.
  - Strokes longer than 3 p, or marked `cls == "other"` by the tracer, are **drawing strokes**.
- **An instance's own ink.** These are the strokes owned by line n whose centreline lies mostly (≥ 50 % of points) in the unit's cell and window.
- **Stored per instance:**
  - page, line, unit index, EVA;
  - word and position in the word;
  - hand, section, Currier language;
  - the cell box in the map frame and in page pixels, and the own-ink polygon (convex hull, page pixels);
  - own stroke ids;
  - the alignment posterior;
  - every metric below, labels with confidences, and the `clean` flag.

## 2. Classes and rules (fixed here; see the tuning clause)

All lengths are centreline lengths in map-frame pixels, divided by the line pitch p.

**Medians.**
- `med(u, h)` is the median own-ink length of unit u in hand h, over instances that pass every rule except FRAGMENT.
- If (u, h) has fewer than 20 such instances, all hands are pooled.
- If the pooled count is still below 20, the median over all units of the same height class (tall: `k t p f cth ckh cph cfh`; others) is used.

**Confidence.**
- Every rule has a metric m, a threshold τ and a scale s. The confidence is c = 1 / (1 + exp(−(m − τ)/s)).
- A label is set when c ≥ 0.5, that is, when m ≥ τ.
- An instance may carry several labels.

| Class | Metric (m) | Threshold τ | Scale s |
|---|---|---|---|
| **INTRUSION** | Length of ink in the window owned by another line (including floating strokes whose owner is another line), not drawing strokes. Requires also ≥ 0.15 of all ink in the window. | 0.35 p | 0.1 p |
| **MERGED** | The largest length, on either side, of a tracer ink component (`comp`) that holds own ink of this unit and own ink of a neighbouring unit of the same line. Both sides must have ≥ 0.15 p. | 0.25 p | 0.1 p |
| **FRAGMENT** | 1 − own length / med(u, h). Set when own length is below 0.45 × median, and not when own length is below 0.15 × median (that is AMBIGUOUS). For a tall unit, also set when the unit has no own ink above cy − 0.7 p (metric 1.0). | 0.55 | 0.1 |
| **DRAWING** | max(length of drawing strokes in the window / p, paint share of the window / 0.15 × 0.5 p) | 0.5 p | 0.15 p |
| **SPLIT** | (a) The unit's own ink forms two clusters, each ≥ 0.3 × med(u, h), with an ink-free column gap ≥ 0.25 p between them (m = gap / p). (b) Two adjacent units of one word whose own ink is one component no wider than 0.6 × the sum of their median widths. The width ratio is mapped onto the same scale by m = 0.25 + (0.6 − ratio). | 0.25 | 0.08 |
| **DAMAGED** | 1 − (mean darkness at the own centreline / page median darkness at text centrelines) | 0.45 | 0.08 |
| **AMBIGUOUS** | Set when any of these holds: aligned posterior < 0.2 (m = 0.2 − posterior, τ = 0, s = 0.05); own length < 0.15 × median (no ink found); line CER of the greedy decode against ZL > 0.5 (alignment unreliable); line status `weak` with margin < 0.05 | | |
| **CLEAN** | None of the above is set. Confidence = product over the other classes of (1 − c). | | |

**Paint share.** The paint share is the share of non-ink window pixels whose CIELAB chroma (from the Yale RGB scan) exceeds the page's vellum chroma by 12 or more. The vellum chroma is the median chroma of non-ink pixels in all text windows of the page.

**DRAWING also counts.** A text stroke (≤ 3 p) whose owner is no line is also counted under DRAWING. Such a stroke has no core contact and no mapped line within 1.2 p.

**Primary label** (for counts, Groups and kappa), in this priority order:

AMBIGUOUS > INTRUSION > DRAWING > SPLIT > DAMAGED > FRAGMENT > MERGED > CLEAN

`clean = true` only when no label is set.

**HOLE.** HOLE is not detected separately. A hole reads as missing ink, so it falls under FRAGMENT or AMBIGUOUS. This is a stated limit.

**Tuning clause.**
- Thresholds and scales may be changed **only before the validation sample is drawn**, and only on the dev pages: f54r, f10r, f13r, f20v, f26r, f33r, f39v.
- Dev pages are excluded from the validation sample.
- Every change is listed with its date and reason in the report. The rule forms above do not change.
- After the sample is drawn, the classifier is frozen. Its code hash is written into `results112/validation/frozen.json`.

## 3. Validation

**Sample.**
- Drawn once, with seed 112112, from all classified instances off the dev pages and off the named regression items.
- Stratified by predicted primary label:
  - 80 CLEAN;
  - 40 each of INTRUSION, MERGED, FRAGMENT, DRAWING, SPLIT, DAMAGED and AMBIGUOUS;
  - 360 in all. A class with fewer instances gives all of them, and the shortfall is reported.
- Inside each class, instances are drawn round-robin over (hand × section) strata, so hands and sections are spread.
- The sample is shuffled. The labellers see no predicted label.

**Two blind passes.**
- Two independent labelling passes, A and B, are made by agents that have not seen the classifier, its metrics or each other's labels. They work from the original pixels only.
- Each item is shown as two panels:
  - the line context, with the unit's cell marked by a thin box;
  - an enlarged window, the same crop a font or OCR pass would take.
- For each item, the labeller ticks every class that applies (the class definitions above, in plain words, in `results112/validation/GUIDE.md`) and names one primary label.
- Disagreements on any class flag go to an adjudication pass C, which sees both labels but not the classifier.
- The truth is the A/B agreement, and C where they differ.

**Agreement.**
- Cohen's kappa between A and B on the primary label (8 classes).
- Per-class binary kappa.
- Both with a bootstrap 95 % CI (2,000 resamples of items).
- The validation is **interpretable** only if primary-label kappa ≥ 0.40. If it is below 0.40, every precision and recall below is reported as "not interpretable (truth unreliable)".

**Metrics.**
- Per class, on binary flags (classifier label set versus truth flag):
  - precision, from the instances predicted in the class;
  - recall, weighted by inverse sampling probability (Horvitz-Thompson over the eight sampling strata);
- each with a Wilson 95 % CI (precision) and a stratified bootstrap 95 % CI (recall).

**Targets (pass = both point estimates meet the target):**

| Class | Precision | Recall |
|---|---|---|
| CLEAN (the consumers' filter) | ≥ 0.85, **and** Wilson lower bound ≥ 0.75 | ≥ 0.50 |
| INTRUSION | ≥ 0.60 | ≥ 0.60 |
| MERGED | ≥ 0.60 | ≥ 0.50 |
| DRAWING | ≥ 0.60 | ≥ 0.50 |
| FRAGMENT | ≥ 0.50 | ≥ 0.40 |
| DAMAGED | ≥ 0.50 | ≥ 0.40 |
| SPLIT | ≥ 0.40 | ≥ 0.30 |
| AMBIGUOUS | ≥ 0.50 of predicted AMBIGUOUS are not a CLEAN single glyph by truth | (abstention class, recall not targeted) |

**Consumer rule (fixed here).**
- If CLEAN passes, consumers use only `clean == true` instances.
- If CLEAN fails, the report says so, and consumers get the table with a warning and the per-class numbers. It must not be called a clean pool.

## 4. Named regression items (outside the validation sample)

1. **f43v line 10, the project owner's case.** The instance whose cell covers the font v3 `f_flatbar` source box (round-17 frame [2445, 935, 2504, 1016], mapped to the map frame through both frames' theta/ty).
   - **Pass** if that instance, or the instance nearest to the box centre on line 10, carries INTRUSION (from line 9), or is not CLEAN with its foreign ink attributed to line 9.
2. **f54r @165 (line 11, the row round 17 missed).**
   - **Pass** if the @165 unit is located on line 11. Its window centre must be within 0.5 p of the map row at frame y' 2794.5.
   - It must not be labelled INTRUSION from line 10 or 12 merely because of the row error: no ink owned by lines 10 or 12 may be counted as its own.
   - Its by-eye label is recorded in the report.

3. **f43v line 10, the font agent's cases** (round-17 frame boxes, sent by the font agent before this file was merged).
   - `p` [1769, 935, 1806, 985] and paragraph-initial `t` [835, 935, 845, 994] are line-9 ink written low. **Pass** as in item 1.
   - `y` [1425, 975, 1450, 1013] is clean line-10 ink. This is a **negative item**: it passes if the y instance is not labelled INTRUSION.

All results are reported. A failure is a finding, and it is not tuned away after the sample is drawn.

## 5. Controls

- **Positive control P1, planted intrusions.**
  - On 300 seeded CLEAN instances off the dev pages (seed 112201), the own strokes of a random unit from line n − 1 (or n + 1) of the same page are copied, translated, into the instance's window. They are placed so that ≥ 0.4 p of their length falls inside it.
  - They keep their true owner line, and are attributed as for real strokes: owner by core share, origin unchanged.
  - **Target:** INTRUSION recall ≥ 0.80.
- **Positive control P2, planted fragments.**
  - On 300 seeded CLEAN instances (seed 112202), own strokes are deleted, longest first, until the own length is below 0.4 × median.
  - **Target:** FRAGMENT or AMBIGUOUS recall ≥ 0.80.
- **Negative control N1, label shuffle.** The classifier's labels are permuted across the validation sample (30 seeds). The precision of every class must fall to its base rate. This is reported as mean ± sd and as the ratio observed / shuffled.
- **Negative control N2, top lines.**
  - On the first mapped line of a page with no mapped line, drawing or title above (judged from the map alone), INTRUSION from above should be rare.
  - **Target:** its rate is ≤ 0.5 × the book-wide INTRUSION-from-above rate.
  - If it fails, the report lists what the "intrusions" there are.
- **Gate.** P1 and P2 are run on the frozen classifier before the validation numbers are read. A failed positive control makes that class "not interpretable (instrument)".

## 6. Outputs

**Tables:**
- `data112/glyph_instances.jsonl.gz`: one record per instance (fields in section 1, plus labels, confidences, `clean`). A short schema is in `data112/README.md`.
- `data112/clean_pool.json`: per EVA unit and hand, the clean instance ids, sorted by CLEAN confidence, with page and box.
- `results112/summary.json`:
  - counts and the clean share, overall and by hand, section, Currier language, line position (first / middle / last word; first / last line of a paragraph) and trace version;
  - INTRUSION rates by hand, section and line position;
  - where SPLIT clusters (by unit, unit pair and hand).
- `results112/carving_spots.json` (and `.tsv`): every place where the ink suggests a different carving.
  - Unit-level SPLIT, rules (a) and (b).
  - Word-level disagreements:
    - **"ZL space, ink joined":** ZL `.` between units but no ink-free column between their own inks (gap < 0.05 p), and the two sides are one tracer component.
    - **"Ink gap, no ZL space":** no ZL space but an ink-free gap ≥ 0.5 p, and ≥ the line's median word gap × 0.8.
  - These are candidate spots, not corrections.

**Workshop:**
- An Explore task "Is this one glyph?" (generic `check` kind, phone-first, 30 items per task record). It is fed from the instances labelled AMBIGUOUS or MERGED, and from the lowest-confidence CLEAN ones.
  - The options are: **Yes, one glyph**, **No**, **It's two**, **Part of the line above**, **Part of the line below**, plus the runner's "None / unclear".
  - Answers are notes with fields (task, item, answer).
  - `scripts112/1127_learn_taps.py` reads them back, keeps them out of the validation, and refits the per-class thresholds as a new, versioned classifier (v2). The frozen v1 numbers are never overwritten.
  - No validation-sample instance and no regression item is put in the task.
- Glyph highlight layer: one record per page, `PUT /api/manuscripts/voynich/glyph-instances/<page>`, in the schema agreed with the workshop UI agent. Boxes are fractions of the page image. A static copy goes in `data112/pages/<page>.json`.
- Crosswalk for the font: `data112/r22_crosswalk.json` maps every round-22 aligned record to the best-overlapping instance on the same line (IoU, label, clean).
- Groups set `r112-hygiene`: one group per primary class (up to 120 members each, stratified by hand), with crops. This lets the project owner browse each mess type.

**Consumers:**
- font v3 (use only CLEAN sources);
- round 108 (training-data hygiene; its pool is fixed by its own prereg, so it is used by a later OCR round);
- round 111 (bench marks).

## 7. Report

`scripts112/REPORT112_GLYPH_HYGIENE.md`:
- validation per class against the targets, with kappa;
- the controls;
- book-wide counts, with the clean share overall and by hand;
- the top mess types;
- the carving list summary;
- the regression items;
- the Explore task status;
- deviations and limits.

Scripts are numbered `112x_`. Long jobs write a checkpoint per page and an advancing log in `scripts112/logs/` (a watchdog checks `scripts112/`).
