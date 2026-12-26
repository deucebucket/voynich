> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 113 addendum D (exploratory, dated 2026-11-22): zodiac headwear census and the f4r bud caps

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

**Status.** Exploratory addendum, written and merged before any figure is classified and before any shape is compared. Shape and counts only. "Crown" is a form class (a band with points or knobs on its rim), not a claim of rank or meaning. Month names are the later-hand month words published for each zodiac diagram (`data24/later_writings.json`, from voynich.nu). They are used only as labels for the diagrams.

**Known before this file (disclosure).** The author has seen:
- the coordinator's f4r crops: a top cluster of 5 capped buds, and single buds with a rounded cap and a small knob, one of them with a letter-like mark inside;
- f4r at display scale;
- data56's worn-item counts: zodiac about 20; book-wide, subtypes "hair band crown" 47 and "crown" 17;
- the month list of data24.

No zodiac figure has been classified for this round.

## f4r boxes (set by eye now, full-size pixels; display scale x 3.831)

- **Top cluster, 5 caps** (left to right, y 146-238): x 1425-1487, 1487-1544, 1544-1601, 1601-1659, 1659-1720. Whole cluster: x 1418-1724, y 146-345.
- **Single capped bud heads:**
  - B1: x 1532-1686, y 536-728;
  - B2: x 1954-2088, y 824-977;
  - B3: x 1283-1425, y 1264-1425;
  - B4: x 1896-2011, y 1226-1364;
  - B5: x 2260-2433, y 1448-1621. B5 is the bud with the letter-like mark; it is also added as a named case of addendum A, run through its detector.

## 1. Headwear census (zodiac images 70v-part, 70v-part-2, f71r, 71v-and-72r, 72v-part, 72v-part-2, f73r, f73v)

- **Figure candidates.**
  - The union of the data56 zodiac entries' `holder_bbox` (figure boxes catalogued by eye in round 56).
  - Round-113 objects typed `figure`, or `other` with a box 1-5 pitches high, on these pages.
  - Deduplicated at box IoU ≥ 0.3.
- **Medallions.** Each image's diagram centres are set by eye before classification, and each is labelled with the data24 month of the diagram it holds, identified by its central drawing as the published table describes it. A figure belongs to the nearest centre.
- **Classification.** Two blind passes per figure. Each pass sees the figure crop (box plus 15 % margin, upright as in the page) and answers one of:
  - `bare` (hair only, no headwear);
  - `cap` (smooth covering);
  - `beaded_cap` (cap or band with a row of beads or dots);
  - `crown_pointed` (band with points);
  - `crown_knobbed` (band with knobs or balls);
  - `other_headwear` (headcloth, band, wreath ...);
  - `no_head_visible`;
  - `not_a_figure`.

  Adjudication: A when A = B, else a third blind pass. Kappa is reported.
- **Completeness.** Per image, one pass sees the whole page with the numbered candidate boxes drawn and counts the figures that have no box. These are reported as "missed", per medallion.
- **Reported.** Counts per medallion and month, and per image:
  - crowns (pointed plus knobbed);
  - the crown share among figures with a head visible;
  - the medallion with the highest crown share, and whether "all or most" (≥ 80 %) of its figures wear crowns.

## 2. Shape comparison with the f4r caps

- **Shapes.** Drawing ink plus paint, closed 5 px (addendum B, B-1), with the skeleton on the 48-px canvas, metric as in addendum B. Transforms: the 8 for figure headwear (zodiac figures lie radially), and rotation 0 / mirrored for plant tops.
- **Headwear crops.** For every figure adjudicated as cap, beaded cap or a crown, the headwear is cropped by a fixed rule: the top 35 % of the figure box after turning the figure upright, the upright direction being away from its medallion centre or, outside the zodiac (the bath-page crowns of data56, `worn_item` with subtype containing "crown"), the data56 box itself.
- **Comparisons.**
  1. Per headwear class, the distribution of the least d to the 10 f4r caps (the 5 cluster caps and B1-B5), against a null of 300 random plant tips: the top 15 % of random plant objects and parts book-wide (seed 113), excluding f4r. Tested by a one-sided Mann-Whitney U (headwear closer than the plant tips?), with the effect probability.
  2. Book-wide plant tops (the top 15 % of every plant object and of every part typed flower): the least d to the crown set. The 20 closest are listed with crops and their percentile within the random-tip null.
- **Groups set `r113-crowns`.** Group "crowned figures" (every adjudicated crown, crops). Group "crown-like plant tops" (the 20 closest tops, and the f4r caps).

Nothing is tuned after any classification or comparison is seen.
