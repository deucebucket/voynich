> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 115 plan: Symbol Atlas, usage explorer, ink-based transcription

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger].

Goal issue: #447 (glyph atlas; [project hypothesis, see Research Questions in the ledger]).

This round builds tools and a machine reading. It is descriptive and geometric only. It makes no decipherment claim and assigns no meaning. Usage patterns are reported as counts against a shuffled null. They are not interpreted.

Written before any atlas, usage or ink-reading output was computed.

## Inputs (frozen at these commits)

| Input | Source | Note |
|---|---|---|
| Corpus 10b | `data10/corpora10b.json`, view `voynich_all` (39,018 tokens), `lib10.load_corpus(..., version="10b")` | Usage tables. Retokenized to the glyph alphabet (below) |
| ZL / RF1b / v101 | `ledger/sources/voynich_nu_transliterations/{ZL3b-n,RF1b-e,GC2a-n}.txt` | v101 (GC2a) is in Claston's alphabet. It is aligned through a v101→EVA unit map learned from ZL↔GC line pairs (EM over edit alignments), stored in `data115/` |
| Glyph instances | `data112/glyph_instances.jsonl.gz` (round 112, main @ 38ce3c73) | Ink windows of the 131,960 ZL units. **The CLEAN flag failed its precision target (0.46).** It is used only as a mess filter and as a sort key. It is never called a clean pool |
| Machine reading | Round 108 OCR v2 `results108/book_reading108.json` (reader v1map_v2, greedy, WIP @ 8da036dd, not yet merged) | Free decoding of every mapped row. Lines on training pages are **not independent**: they are flagged `seen-in-training` and left out of the held-out CER |
| Ink | Stroketrace pages (v2 where round 112 used v2, else v1; the same file round 112 used, so stroke ids match) | Missed-symbol detector |
| Line map | `data96v2/line_zl/line_zl_map.v1.json` via round 112's per-page frames (`var/round112/metrics`) | |
| Font | `results95/font_v3` (130 glyphs, 7 placeholders, `masters.json`, `mapping.json`) | Type masters, template matching |

## Glyph alphabet (the atlas types)

- **Atomic glyph types** follow round 46 / round 112 / font v3: single EVA letters, the benches `ch sh cth ckh cph cfh` as one unit, `q` and `o` separate, every `@NNN` code, and the plume `'`.
- **Corpus-10b compound units** (`qo tch pch dch fch sch`) are corpus tokenizer units, not single glyphs. They get atlas entries of kind `compound`, with their component glyphs. Their instances are the adjacent component pairs.
- **@-codes:** every code in ZL3b (90, including those that occur only inside ZL comments), in corpus 10b (85) and in font v3 (89). Rare (≤ 3 occurrences), unique (1) and placeholder (font box, untraced) entries are flagged. They are never merged into a common type.

## 1. Symbol Atlas (dashboard tab "Atlas")

- **Type grid:** every type, with its font-v3 master rendered in the font (or a "placeholder" badge), corpus count, located-instance count, a per-scribe count strip, and rare/unique/placeholder/comment-only flags.
- **Type page:** all located instances as a virtualised crop wall drawn from the page tiles, in two tabs:
  - "Flagged clean": round 112 `clean`, with the 0.46-precision warning shown;
  - "Mess-labelled": every other instance, with its primary label.
- **Sorts:** page order, scribe, position in word, shape-outlier score.
  - The shape-outlier score is the robust z of an instance's normalised ink image against its type's median image, using only clean-flagged instances.
- **On each instance:** "open on page" (page view centred on the box), and "doesn't belong", which is an `atlas_flag` record plus an event against the type assignment.

## 2. Usage explorer

**Precomputed per type from corpus 10b, in the glyph alphabet:**
- position in word (start / middle / end / whole word);
- position in line (word index bins: first, 2nd, 3rd, middle, 3rd-last, 2nd-last, last), plus line-initial and line-final glyph;
- paragraph position (first line / body / last line of the paragraph);
- a heat strip by page in book order (count and rate per 1,000 glyphs), plus scribe, section and Currier tables;
- left and right neighbour top-20 (with word boundary `#`);
- words containing it (top-50), each with up to 3 located occurrences for crops.

**Pairs and sequences:** the same tables computed in the browser from a compact copy of the corpus. The definitions are shared, and a parity test checks single types against the precomputed tables.

**Compare two:** the tables side by side, with the largest differences highlighted.
- Test: a total-variation distance per table.
- Null: the pooled occurrences of the two symbols get their labels permuted at random, 200 permutations in the browser (≥ 30 required).
- Shown: mean, sd, z and ratio.

## 3. Ink-based transcription (`data115/ink_transcription/`)

**Per mapped line** (round 112's 3,462 lines), a sequence of glyph types located in the ink:

1. **Reader.** Round 108 v1map_v2 units, each with its softmax confidence and its x position.
2. **Locate.** The reader units are aligned to the round 112 ZL instances (ink windows) by a monotone DP.
   - Cost: unit mismatch, plus an x-distance penalty.
   - A matched reader unit takes the instance's ink window and hygiene label.
   - A reader unit with no instance becomes a reader-only glyph, with a box from its frames.
   - A ZL instance with no reader unit stays in the reading only when it has its own ink (`own_len ≥ 0.25` pitch). It is then typed by template matching and gets low confidence.
3. **Type confidence.**
   - Template evidence: the correlation of the normalised crop with every type's prototype (median image of clean-flagged instances; the font master where there are fewer than 5).
   - Final confidence: the reader's confidence, multiplied by 1 when the template's top 3 contains the type, else by 0.6.
   - The calibration is reported against the gold set.
4. **Alignment to ZL, RF1b and v101.** Each glyph records the aligned unit of each transcription, or `-`.
5. **Flags:**
   - (a) **Possibly missed symbol (ink without a unit):**
     - (a1) orphan ink: own-line, non-drawing strokes outside every ZL glyph cell (in word gaps or past the line ends), clustered along x (split at gaps ≥ 0.25 p), cluster ink ≥ 0.35 p and height ≥ 0.25 p;
     - (a2) a reader-only glyph with confidence ≥ 0.5;
     - both together: "strong".
   - (r) **Unit without ink (the reverse):** a ZL unit with `own_len < 0.15` p, which the reader did not read.
   - (b) **Disagrees with every transcription:** an ink type with confidence ≥ 0.5 that differs from the aligned ZL, RF1b and v101 units.
6. **Dashboard.**
   - Text layer `ink115`: "Ink reading (machine, unconfirmed)", font layer, per-glyph boxes and confidences, line flags. It sits in the same layer picker and renders in any scribe's font.
   - Explore task kind `pick`, "Which symbol is this?": the lowest-confidence glyphs, answered by tapping the type grid.
   - Answers become `atlas_label` records (confirmed labels). `scripts115/1157_feedback.py` pulls them into `data115/confirmed_labels.json`, and the next ink build applies them (confirmed > machine).

## Acceptance checks

| # | Check | Pass rule |
|---|---|---|
| A1 | Atlas coverage | 100% of the glyph types in corpus 10b (all 123 tokenizer units, each as an atomic or compound entry) plus every @-code in ZL3b, corpus 10b and font v3. Script-asserted |
| A2 | Instances reachable | Every round-112 instance appears in exactly one type's list. Asserted |
| A3 | Usage parity | Browser single-type tables equal the precomputed ones on a fixture (vitest) |
| A4 | Compare null | ≥ 30 permutations; z reported. Positive control: two halves of one type give \|z\| < 2, and `a` vs `o` gives a large z |
| T1 | Ink CER vs ZL | On held-out lines (pages with no training line): CER with 95% bootstrap CI over pages. Reported next to round 108's reader alone. No pass threshold; reported as is |
| T2 | By-eye gold set | **≥ 300 glyphs** cropped from the ink reading (stratified: hand, confidence tercile, flagged / unflagged), labelled blind (EVA unit, "not a glyph", or "unclear") without seeing any reading. Report: ink-reading type accuracy with Wilson CI, ZL's accuracy on the same glyphs, and confidence calibration. A second blind pass on ≥ 100 of them gives the agreement (kappa) |
| T3 | Missed-symbol precision | **≥ 100 flagged spots** judged by eye: "a glyph that no transcription unit covers" yes / no / unclear. Precision with Wilson CI, per class (a1, a2, strong) |
| T4 | Controls | Shuffle control for (a1): the same detector with every glyph cell shifted by a random offset on the line gives the orphan rate a random cell layout produces. Planted control: delete 200 random ZL units from the cell layout; the detector's recall on them is reported |
| U1 | UI | Atlas, usage and compare work at 390 px width. Health check of root, /fonts, /explore, /lab, /groups, Filters and KB after deploy |

## Limits stated up front

- The reader saw ZL labels on training pages. There, its agreement with ZL is inflated, so only held-out pages count for T1.
- Round 112's ink windows come from forced alignment to ZL. So a glyph ZL omits has no window, which is why detector (a1) looks at ink outside every window.
- The ink reading is a machine reading, labelled "unconfirmed" everywhere. It is not a transcription.
