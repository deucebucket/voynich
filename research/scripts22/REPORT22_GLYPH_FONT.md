> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 22: glyphs from the page images, a font, and an automatic transcription

**The project owner's words (verbatim):** [project hypothesis, see Research Questions in the ledger]

**Short answer.** It works as a tool and it works only partly as a transcription. The generic tool (`tools/glyphs/`) cuts page images into glyph candidates, groups them by shape, and writes a TrueType font plus a transcription in Private Use Area characters. On 90 Voynich pages it gives 120 shape classes whose prototypes are recognisably the familiar glyphs, and a font file that renders. Against corpus 10b the automatic transcription is far better than chance and far from a replacement: decoded through a class-to-EVA map learned on other pages, it has 56.7% error (permuted-reference null 75.1%); on clean print the same pipeline has 31.6% error (null 82.8%). No class is given a meaning or a sound anywhere.

Code: `tools/glyphs/` (generic, documented in its README) and `scripts22/` (`221`-`225`, `run_all.sh`). Numbers: `results22/*.json`. CPU only, 4 workers.

## 1. What was built

| Stage | Module | Method |
|---|---|---|
| Segment | `segment.py`, `lines.py` | lines (own detector, or supplied), words by gaps of the x-height band, glyph candidates by connected ink; possible cuts inside a candidate at valleys of the column profile, each with a confidence |
| Describe | `describe.py` | 56x56 image scaled by x-height; HOG + half-resolution pixels + size and position |
| Cluster | `cluster.py` | PCA, k-means micro-clusters, Ward tree, cut at k; stability of k by subsample refits; HDBSCAN count as a cross-check |
| Cuts | `resegment.py` | a cut is applied where the pieces are shapes that also occur alone |
| Font | `font.py` | prototype -> contours -> TrueType, one PUA codepoint per class |
| Transcribe | `transcribe.py` | page / line / word / glyph with class ID, PUA character, confidence, box |
| Agreement | `align.py` | many-to-many alignment of class sequences with a reference, held-out decoding error, permuted-reference null |

The image code of rounds 16 and 17 is tied to Voynich paths and pixel sizes, so the generic tool has its own scale-free versions of the same methods (grey-closing darkness, projection-profile lines, hysteresis ink, gap words). For the Voynich run the round-17 results are reused directly: the 90 mapped pages, their deskewed darkness maps and the geometry of 1,241 mapped lines.

Dependencies were all present (numpy, opencv, Pillow, scipy, scikit-learn, fontTools); nothing was installed. `potrace` is absent; outlines use OpenCV contour tracing.

## 2. Positive control: printed pages with a known text

Four pages of Tschudi's Ollanta (1875), Quechua column, as prepared in round 15 (`data15/raw/americas_scans/ollanta_1875/qc/prepNNNN_0.png`), against the round-15 Tesseract OCR of the same column. 159 lines, 4,503 reference symbols including word spaces. Image lines were matched to OCR lines by length only.

| Measure | Control | Null (30 seeds, reference lines permuted) | z | Ratio |
|---|---|---|---|---|
| Classes (k picked from the stability curve) | 100 | | | |
| Stability of k (adjusted Rand index) at k = 50 / 70 / 100 | 0.91 / 0.94 / 0.93 | | | |
| Purity of 1:1 aligned pairs | 0.897 | 0.408 (sd 0.020) | +24.2 | 2.20 |
| Held-out character error (4 folds by page) | **0.316** | 0.828 (sd 0.013) | -40.0 | 0.38 |
| Held-out error, word spaces removed | 0.333 | 0.839 (sd 0.008) | -61.5 | 0.40 |

Error at other k, same fit: k = 60: 0.398; k = 140: 0.280; k = 200: 0.262.

**Control verdict: passes as a detector, weak as a transcriber.** The pipeline recovers the text well above the null, but one symbol in three is wrong on clean print. Reasons, as they show in `results22/control_print.json`:

- The scan is heavily binarised and letters touch. 3,599 gap-separated candidates had to become about 4,000 letters; pairs that always touch (`ta`, `ca`, `ha`) stay one class.
- `e`/`c` and `n`/`u` share classes (class c001 is 76% `e`, 13% `c`; c003 is 52% `n`, 26% `u`). The features do not resolve small interior differences at 16 px x-height.
- The reference is OCR and has its own errors (diacritics, `ċ` read as `d`), so 0.316 is an upper bound on the pipeline's own error. I did not hand-correct it.
- Footnotes are in smaller type. The same letter then falls into two classes: `a` in c000 (340) and c013 (74), `i` in c002 (171) and c012 (80). **This is the control for section 5: the method does split one letter into two classes when its size differs.**

f116v was not used as a control: it has too little Latin-script text to cluster.

## 3. Voynich run

| Item | Value |
|---|---|
| Pages / lines | 90 / 1,241 (round 17's mapped set: 71 strict, 19 grid) |
| Reference | corpus 10b units of the same lines; `qo`, `pch`, `tch`, `fch`, `dch`, `sch` counted as two written symbols; 38,521 symbols in 9,148 words |
| Gap-separated candidates | 34,883 |
| After cuts (rare blobs only, 287 cut) | 35,175 glyphs |
| Classes | **120** (forced; see below) |
| Stability of k (adjusted Rand index) | 0.43 to 0.47 for every k from 10 to 150 |
| HDBSCAN cross-check | 7 clusters, 49% of glyphs left as noise |
| Font | `results22/voynich_glyphs.ttf`, 120 glyphs at U+E000 to U+E077; 68 prototypes are class means and 52 are medoids |

**The number of classes is a choice, not a finding.** On print the stability curve peaks (0.94 at k = 70 to 100). On these pages it is flat and low: refits agree on less than half of the pairings at any k. The shapes do not fall into crisp groups at this feature resolution. k = 120 was set by hand; agreement at k = 60 and k = 200 is given below.

## 4. Agreement with corpus 10b

| Measure | Voynich | Null (30 seeds) | z | Ratio | Control |
|---|---|---|---|---|---|
| Purity of 1:1 aligned pairs | 0.790 | 0.394 (sd 0.015) | +26.9 | 2.01 | 0.897 |
| Held-out error (2 folds by page) | **0.567** | 0.751 (sd 0.005) | -40.4 | 0.76 | 0.316 |
| Held-out error, word spaces removed | 0.566 | 0.782 (sd 0.004) | -54.8 | 0.72 | 0.333 |
| Reference symbols with a 1:1 image partner | 61.6% | | | | 80.5% |

At k = 60: purity 0.669, error 0.597. At k = 200: purity 0.826, error 0.569.

How the alignment used its operations (counts): 1:1 23,711; one image class for two units 2,469; two image pieces for one unit 4,016; unit with no image piece 5,856; image piece with no unit 962. Word boundaries: 7,240 of the 7,907 reference boundaries are matched (92%); the image has about 4,300 extra gaps that the transcription does not count as spaces.

**Reading.** The classes carry real information about EVA units (purity twice the null). The transcription is still wrong more often than right. The control says about 0.3 of that is the method itself on clean print; the rest is handwriting: glyphs that touch (15% of reference symbols have no image piece of their own), faint and stained pages, and lines that wander.

**Selection caveat.** The Voynich settings were chosen while looking at this agreement on these same pages. The null covers chance, not that choice. What was tried (2 folds, 4 EM rounds, k = 120 unless noted):

| Setting | Held-out error |
|---|---|
| ink threshold capped at 0.16 (round 17's value) | not scored: stains binarised as ink on f3v |
| gaps only, glyph placed by line centre | 0.611 (k = 60: 0.622; k = 200: 0.610) |
| rare-blob cuts, placed by line centre | 0.613 |
| stricter compound rule (tau 1.0, share 0.6), k = 60 | 0.646 |
| gaps only, glyph centred on its own ink | 0.573 |
| the above with geometry weight 1.0 and a 1:3 alignment operation | 0.62 (two changes at once; dropped) |
| **final: rare-blob cuts, centred on own ink** | **0.567** |
| tool default (compound rule on) | not scored: it cut 16,420 candidates into strokes and the stability rule picked k = 15 |

## 5. Confusions, splits and merges

Rows are corpus-10b units; columns are the EVA label of the image class each token landed in (1:1 pairs only; a class's label is its most frequent unit). Full tables: `results22/agreement.json` (`focus_confusion`, `table`, `units`).

| Unit | n | Same label | Largest other labels |
|---|---|---|---|
| a | 1,594 | 76% | o 11.5%, y 3.8%, i 3.7% |
| o | 3,521 | 90% | y 1.8%, e 1.8%, a 0.6% |
| y | 2,904 | 79% | o 7.5%, a 3.2%, ch 3.0% |
| ch | 2,071 | 68% | e 12.5%, sh 7.7% |
| sh | 651 | 67% | e 10.6%, q 7.4%, ch 2.2% |
| e | 1,547 | 84% | o 4.1%, ch 3.9% |
| k | 1,435 | 92% | t 3.1% |
| t | 998 | 79% | k 16.0%, cth 2.4% |
| p | 82 | 6% | t 54%, k 11%, cth 10% |
| f | 24 | 0% | k 50%, t 29% |
| cth | 183 | 67% | d 13%, t 13% |
| ckh | 85 | 0% | cth 45%, t 27%, d 22% |
| cph / cfh | 20 / 5 | 0% | cth, t |
| i | 1,587 | 80% | e 5.7%, a 4.0% |
| n | 867 | 80% | o 6.1%, sh 5.8% |
| r | 1,168 | 81% | n 5.2%, l 3.5% |
| l | 1,552 | 77% | d 12.6% |
| d | 2,182 | 93% | y 1.6% |
| s | 360 | 0% | r 61% |
| m | 92 | 0% | d 75% |

**Merges (the image does not separate what EVA separates):**

- `s` has no class of its own. It shares classes with `r` (c030: r 173, s 75; c091: r 49, s 46).
- The rare gallows `p`, `f`, `ckh`, `cph`, `cfh` have no class of their own; they fall into the `t`, `k` and `cth` classes. `t` goes to a `k` class 16% of the time; `k` goes to `t` 3%.
- `m` falls into a `d` class (c072: d 76, m 51).
- `ch` and `sh` share class c039 (sh 164, ch 90). `ch` is labelled `sh` 7.7% of the time, `sh` is labelled `ch` 2.2%.
- With 20 to 360 tokens these units are too rare, or too close in outline, for a 120-class shape clustering. This is a limit of the method, not evidence that the scribe did not distinguish them.

**Splits (one EVA unit, several image classes).** Every frequent unit is carried by two to four classes. For each I tested whether the choice of class goes with the hand, the Currier language or the position in the word (Cramer's V; null: class labels shuffled among the tokens of that unit, 200 seeds).

| Unit | Classes (tokens) | V with hand (z) | V with position (z) |
|---|---|---|---|
| o | c000 1,286 / c001 972 / c004 533 | 0.17 (+15) | 0.04 (+0.6) |
| y | c011 630 / c012 562 / c016 462 | 0.31 (+23) | 0.08 (+3.6) |
| d | c006 662 / c015 526 / c013 457 | 0.40 (+27) | 0.20 (+14) |
| ch | c007 708 / c034 232 | 0.41 (+17) | 0.03 (-0.5) |
| a | c002 857 / c019 349 | 0.31 (+14) | 0.12 (+4.4) |
| i | c005 584 / c003 572 | 0.49 (+24) | 0.03 (+0.9) |
| l | c017 490 / c028 282 / c029 268 | 0.26 (+13) | 0.13 (+5.4) |
| k | c020 423 / c021 337 / c052 160 / c049 159 | 0.17 (+11) | 0.09 (+3.4) |

- **The splits follow the hand, and what differs is size.** Example `i`: Hand 1 uses c005 461 times and c003 179 times; Hand 2 106 and 267; Hand 3 17 and 104. c005 is the wider form (0.71 x-heights against 0.44). `d`: Hand 1 is 65% c006, Hand 2 is 14%. The prototypes side by side are in `results22/splits/`.
- **Not certified.** The shuffle null treats tokens as independent, but tokens come in pages and each page has one hand and one ink. The z values overstate the evidence. The control shows the same behaviour for body type against footnote type. What survives is modest: the image classes separate larger writing from smaller writing, and that goes with the hand.
- `d` is the one unit whose class also goes with position in the word (V 0.20). Not followed up.

**Open against closed `a` (the project owner's earlier question): no image class for it was found.** The two `a` classes differ in size. Both contact sheets (`results22/sheets/c002.png`, `c019.png`) contain closed forms and open, `u`-like forms mixed together. Two related counts: `a` is the unit most often landed in an `o` class (11.5%, against 0.6% the other way), and 38 `a` tokens were written as two detached pieces, an `e`-like curve (c008) plus an `i`-like stroke (c005). So open and detached forms exist, but this clustering does not isolate them. A direct measurement of the gap at the top of each `a` would be the right test; it was not done here.

**`qo` is one written shape.** Class c026 (374 members, 2.6 x-heights wide) is the joined "4o" form; 338 of its members align to `q`, with the following `o` left without a piece of its own. This is the image-side counterpart of the corpus's `qo` unit.

**Minims.** Of 1,129 `ii` runs, 586 (52%) are one connected image piece, 396 are two pieces, the rest three or more or unmatched. Of 440 single `i`, 364 are one piece. The 44 `iii` runs are too few to describe. Where minims touch, the image cannot count them; the classes that align to `i n` (c053, c022, c048, c082, about 15 to 23 tokens each) are whole `in`/`iin` endings.

**Composition (issue #92).** The cutting rule asks whether a frequent shape splits into other frequent shapes. On print it says so for 43 of 138 frequent shapes (touching letter pairs). On the Voynich pages it says so for 392 of 591, and cuts 16,420 of 34,883 candidates down to strokes. The most frequent two-piece units in the final run are `ch` = c014 + c045 (56 times), `a` = c008 + c005 (38), `y` = c008 + c103 (29). The script is built from a few strokes, and the images alone do not say at which level a "glyph" stops. EVA's level is a convention the pictures neither confirm nor contradict.

**Split-gallows codes.** The mapped lines contain 16 tokens of ZL `@` codes, at most 2 per code. Nothing can be said from these pages.

## 6. Rohonc demo (no transcription exists)

Three images from `library/manuscripts/rohonc-codex/source/`, 630 px wide, glyphs about 10 px high, enlarged 3x.

| Item | Value |
|---|---|
| Lines detected | 12, 13, 2 |
| Candidates / pieces after cuts | 541 / 744 |
| Classes (picked) | 12, sizes 252, 175, 65, 53, 51, 45, 43, 28, 15, 8, 6, 3 |
| Stability of k | 0.50 to 0.56 |

**This is a demonstration that the pipeline runs, not a usable result.** Two classes hold 57% of the pieces and are a curve and a vertical stroke; several others are dots. At this resolution strokes merge and break, the default cutting rule reduces glyphs to strokes, and two of the three images are mostly drawings. A font and a transcription file are written (`results22/rohonc/`); they should not be read as a glyph inventory. A real run needs much higher-resolution scans.

## 7. Outputs

| File | Content |
|---|---|
| `results22/voynich_glyphs.ttf` | the font (120 classes, U+E000 to U+E077) |
| `results22/glyphs.json` | class -> codepoint, count, prototype, medoid location, examples |
| `results22/transcription_auto.json` | 90 pages, 1,241 lines: class IDs, PUA text, confidences, boxes |
| `results22/agreement.json` | everything in sections 4 and 5 |
| `results22/classes_overview.png`, `results22/sheets/c000.png` to `c119.png` | contact sheets |
| `results22/prototypes/`, `results22/splits/` | prototype images; split classes side by side |
| `results22/font_demo.png`, `font_check.json` | four lines of f20v: the page above, the same line set in the font below |
| `results22/control_print.json`, `rohonc_demo.json`, `rohonc/` | control and demo |
| `results22/reference.json`, `cluster_report.json`, `transcription_auto_k60.json`, `_k200.json` | reference units, clustering report, sensitivity |
| `results22/work/` | intermediate run directories (60 MB); can be regenerated, probably should not be committed |

In the font, a class whose members are mixed is drawn as one real member (the medoid), not as an average. Some classes are junk of this kind (stained patches, whole touching words); they show in `font_demo.png` as blots.

## 8. Limits and what was not done

- Only the 90 pages round 17 mapped, mostly herbal. Dense text pages (biological, stars) are barely represented and have more touching glyphs.
- The per-class agreement is over 1:1 aligned pairs (62% of reference symbols). Merged and missing symbols are counted in the error rate, not in the confusion table.
- The usual five text controls (Bede, Dante, encrypted Latin, generated, shuffled) do not apply to an image pipeline. The controls here are a printed page with known text and the permuted-reference null.
- The ZL file was not read directly; the reference is corpus 10b, which is built from it.
- Not tested: a feature for open against closed `a`; the hand effect with pages as the unit; the split-gallows codes on pages where they occur.
- Cross-references: #92 (composition: section 5), #123 (shapes against Gothic and neumes: `results22/prototypes/` and `glyphs.json` are the input that test needs; the 68 mean prototypes are the usable ones).
