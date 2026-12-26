> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 99 addendum B (exploratory, dated 2026-11-22): zodiac star labels vs handwritten apothecary weight signs

Written and merged **before any label-to-sign distance is computed** (the label crops were being cut when this was written; nothing has been measured). Added after PREREG99 was merged, at the coordinator's relay of a the project owner idea, so the whole addendum is **exploratory**: it is not in the round-99 Holm families and cannot change any round-99 primary verdict. Shapes only; no meaning is assigned to any label or glyph.

## The project owner's idea (as relayed)

A Symbol Lab equation of the project owner (equation B, weight sign over a star label): the held star object `voynich_drawn_objects:71v_and_72r_17` + Cappelli's handwritten oncia sign `apothecary_handwritten:cap424_oncia_xv`, rotated 75 degrees, flipped vertically and scaled 0.2, laid over the short label word beside the star.

## Question

Do the zodiac star labels, taken as whole word shapes, resemble the handwritten apothecary weight signs more than (a) ordinary paragraph words of matched length and (b) labels from non-zodiac pages do, given the same rotation, mirror/flip and scale freedom?

## Data

- **Queries:** `data99/word_crops/` built by `scripts99/996_label_crops.py` (boxes by eye on the page images, ink extraction as `995_split_openers.py`):
  - `zodiac_label`: ZL `Lz` labels on the 12 zodiac panels f70v-f73v (about 299), crop not rotated (axis-aligned box; writing angle recorded);
  - `other_label`: about 150 labels from non-zodiac pages (seed 9901);
  - `para_word`: about 400 paragraph words, sampled (seed 9902) to match the zodiac labels' EVA length bins (1-3, 4-5, 6-7, 8+).
  Primary analyses use confidence high + medium boxes; low-confidence boxes are a secondary run.
- **References:** `data61/apothecary_hand` (16 handwritten forms: Wellcome MS.683 mid-15th c., MS.542 early 15th c., Cappelli 1901 drawings of 8th-15th c. forms). Sets: **W_all** (16, primary); **W_pre** (pre1450 = yes: the 3 MS.542 z-forms and Cappelli's uncia "VIII"; 4); **W_xv** (dated "mid 15th c." or "XV", straddling 1450; 9); **W_later** (Cappelli "XV f.", second half 15th c.; 3). The weight-sign forms are all medieval; "later" here means after 1450, not early-modern.

## Metric and freedom

Round-45 combined distance D (as PREREG99). Transforms on the query: mirror x rotation in 5-degree steps (144); a vertical flip is mirror + 180 degrees, so it is included. Scale freedom: the metric normalises every shape to the same 40 px box, so scale is free by construction. Per query: S(q) = min over the set's forms and the 144 transforms of D. Clean rendering primary, fast-hand secondary.

## Tests

- **T1 (main):** mean S over zodiac labels vs mean S over paragraph words; one-sided (zodiac lower); null: permutation of group labels within EVA length bins (10,000). Reported with mean, sd, z, ratio, and the 30-seed summary of the permutation means.
- **T2:** zodiac labels vs other labels, same test.
- Each for W_all (primary of this addendum), and W_pre, W_xv, W_later (secondary). Also the share of queries whose nearest reference (among W_all forms and 1,140 null-script letters with the same freedom) is a weight sign rather than a null letter, per group.
- **Named case:** the label beside star `71v-and-72r_17`: its S for W_all and for `cap424_oncia_xv` alone; its percentile among the paragraph words and among the zodiac labels; the best transform; and D for `cap424_oncia_xv` at the transform nearest to the project owner's (vertical flip, rotation 75 degrees; both rotation directions reported).
- **Image sheet:** `results99/labels_top.png`: the 24 zodiac labels with the lowest S, each with its best weight sign turned as matched, plus the named case.

## Positive control (gate for T1/T2)

the project owner's construction applied to ordinary words: 60 paragraph words (seed 9903) each overlaid with a weight sign from W_all, scaled to 0.2-0.5 of the word height-normalised box, rotated by a random 5-degree step and mirrored with probability 0.5, placed at a random position overlapping the word. This "planted" group against the untouched paragraph words must give p < 0.01 in T1 form. If it fails, the whole-word metric cannot see a small sign laid into a word, and T1/T2 are reported as not able to detect the project owner's construction (a negative T1 would then say nothing about it). Second control: 60 warped + rotated whole weight signs as queries (as PC1 of PREREG99) must also be separated from paragraph words at p < 0.01.

## Limits

Whole-word comparison measures overall shape, not containment of a small sign inside a word; the planted control says whether that matters. Label crops are axis-aligned at their written angle; rotation freedom covers the angle. Box quality varies (confidence recorded). Small reference sets (W_pre 4, W_later 3).

## Dated addition (2026-11-22, before any label-to-sign distance): orientation rule

Coordinator relay. The project owner (verbatim): [project hypothesis, see Research Questions in the ledger] On the zodiac pages, labels run round the rings, so a label's orientation on the page depends on its ring angle. (The Oncia star `71v-and-72r_17` sits at the top of the outer ring of 0130, so its label runs level and upright.)

1. **Angles stored per crop.**
   - **Ring angle:** clockwise from 12 o'clock, from the box centre about the panel's wheel centre (`data64/inventory_<panel>.json` `centre`).
   - **Baseline angle (clockwise on the page):** from the by-eye `angle_deg` in `data99/word_crops/index.json` when recorded; otherwise the principal axis of the ink (PCA).
   - **Up/down:** a PCA axis does not know which side is up. Of the two directions, the one nearer the tangential reading (tops pointing out of the wheel, baseline angle = ring angle) is used. The source of each angle is stored (`eye`, `pca+ring`, `horizontal` for paragraph words).
   - Non-zodiac labels without an eye angle use the PCA axis, choosing the direction nearer to level.
2. **Every crop is turned to reading orientation** (baseline horizontal, tops up) before matching. Every reported transform is relative to that reading orientation. For the Oncia pair, the project owner's page transform (the oncia sign flipped vertically and turned 75 degrees on the page) is restated relative to the label's reading baseline. Since that label is level, the two agree up to its measured baseline angle, which is reported.
3. **Two freedom policies on the same nulls:**
   - **full:** the 144 transforms;
   - **reading:** only rotations within 10 degrees of 0 or 180 relative to the reading baseline, with and without mirror. That covers vertical and horizontal flips and a half turn.

   T1, T2, both positive controls and the named case are reported under both policies. The planted control's signs are turned freely when planted, so under the reading policy it is expected to weaken; that is reported, not gated. The primary of this addendum stays T1 / W_all / clean, now under the **full** policy, and the **reading** policy is reported beside it with equal weight.
