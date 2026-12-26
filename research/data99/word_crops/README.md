# word_crops: word-shape crop data (round 99 addendum)

Data only: ink-only crops of Voynich words for a later shape study. No comparison with any reference signs is made here and no meaning is assigned.
Built by `scripts99/996_label_crops.py` (rough hand boxes in `scripts99/996_hand_boxes.json`); `index.json` lists every crop.

## Files
- `png/<id>.png`: ink black on white, tight box, never rotated (axis-aligned crop of the page image).
- `index.json`: `items` (id, group, page, image, locus = ZL locus id, zl_text, n_chars, box [x0,y0,x1,y1] in full-resolution px of the image, angle_deg, confidence, named, note, n_components) and `missing`.
- `sheet_<group>_<k>.png`: contact sheets of the ink crops (caption: locus, ZL text, confidence initial).

## Counts
| group | crops | high | medium | low |
|---|---|---|---|---|
| zodiac_label | 163 | 21 | 83 | 59 |
| other_label | 150 | 62 | 79 | 9 |
| para_word | 280 | 130 | 135 | 15 |

## Method
- zodiac_label: all 299 ZL loci of type Lz on the 12 panels (f70v1, f70v2, f71r, f71v, f72r1-3, f72v1-3, f73r, f73v; images 0127-0134, panel to image map as in `scripts64/lib64.py`). Boxes: automatic ink-cluster candidates around the star of the figure linked in `results64/labels.json` (ring order and clock position), chosen or drawn by eye on gridded contact sheets with the clock-direction ray (by agents reading the images, not by a human expert), then re-snapped to ink.
- other_label: ZL label loci of non-zodiac pages (L0/La/Lc/Lf/Ln/Ls/Lt; rosette foldout excluded), seed 9901 shuffle, the first 260 tried in order, located by eye with the ZL line order of the page, max 14 per page, first 150 located are kept.
- para_word: paragraph lines (@P*) of the round 22 pages, line bands from round 17/22 (deskewed frame), words split at the largest ink-column gaps (k-1 gaps for k ZL words; lines with uncertain-space commas count the comma as a gap, words next to a comma are excluded; lines with `?`, `!`, `<->` skipped), lines accepted only if every word width per letter is within 0.55-1.7 of the line mean and 14-55 px; seed 9902; at most 20 per page; sampled so the EVA letter-count bins 1-3, 4-5, 6-7, 8+ have the proportions of the zodiac labels found (quota shown in index.json `para_quota` against `zodiac_bins`). The bin 8+ is the scarcest, which caps the sample size.
- Ink: background flattening, Otsu plus fixed darkness floor 0.13, saturated paint (HSV S >= 115) dropped, 3x3 close, components >= max(12, 3 % of the largest in the hand box) kept; components touching the box edge and mostly outside the word dropped; for labels strokes longer than 200 px dropped (figure outlines); for para words strokes of neighbouring lines (centroid more than 36 px from the word's ink centre of mass) dropped.
- Labels whose ink is speckle, a blob or very thin (more than 1.6 components per letter, largest component > 0.6 of the ink, or ink density < 0.045) are moved to `missing`: the box was found but no usable word shape can be extracted (faded ink, wash, figure texture).
- angle_deg: principal axis of the ink (image coordinates, y down, clockwise positive, folded to (-90, 90]); null for words of fewer than 3 letters or near-isotropic ink. The baseline direction is not known more precisely than this (text on the wheels is written at odd angles, often upside down; the sign of the direction is not recorded).
- Confidence: zodiac/other = reading by eye (high: glyph shapes and length match the EVA text and position; medium: position and length match; low: plausible only). para_word: high = a clear gap structure (largest k-1 gaps at least 1.5x the next gap and >= 8 px), medium/low weaker; all para boxes were checked on contact sheets.

## Named item
- `zod_f72r1_4`: `named: "oncia_71v72r_17"`; label beside the held star object 71v-and-72r_17 (data56; star bbox px [3156,489,3351,730], image 0130, holder woman) = ZL locus f72r1.4 `oaiin,ar,ary` (box [3255, 627, 3428, 684], confidence high).

## Missing and why
- other_label: 1 x ambiguous faint bottom labels
- other_label: 45 x box found by eye but ink extraction unusable
- other_label: 1 x cannot match loralody
- other_label: 1 x cannot match opchyt among many labels
- other_label: 1 x central rosette words not reliably told apart
- other_label: 3 x image mapping of f102v1 unverified
- other_label: 2 x jar3 text too faded to separate into three words
- other_label: 2 x lone sector word not identified
- other_label: 1 x no 2-letter label found near last plant
- other_label: 5 x no ink found in hand box
- other_label: 4 x no matching visible label found
- other_label: 5 x single marginal letter not found
- other_label: 2 x star label among rotated; not identified
- other_label: 19 x star label on dense star panel; could not match to ZL order
- other_label: 7 x sun-ring page: cannot tell which ring/radial text carries these L0 labels
- other_label: 2 x visible plant labels read okaor/okor not okeody; mapping unclear
- zodiac_label: 4 x 
- zodiac_label: 1 x 16 letters, only vertical fragments below star, no clear match
- zodiac_label: 5 x ambiguous
- zodiac_label: 58 x box found by eye but ink extraction unusable
- zodiac_label: 1 x clutter
- zodiac_label: 1 x clutter, ring text and merged boxes
- zodiac_label: 1 x faint and ambiguous
- zodiac_label: 1 x near margin, no clear label
- zodiac_label: 47 x no clear label
- zodiac_label: 1 x nothing clear
- zodiac_label: 1 x nothing visible
- zodiac_label: 1 x only margin-side vertical text, unclear
- zodiac_label: 1 x only ring fragments near star
- zodiac_label: 2 x only ring text nearby
- zodiac_label: 5 x ring text only
- zodiac_label: 1 x ring text vs label ambiguous
- zodiac_label: 1 x several faint fragments around star, none matches 13 letters
- zodiac_label: 1 x star and text link unclear, only fragments near ring
- zodiac_label: 1 x star not clear, only slanted ring-like fragments
- zodiac_label: 1 x star unclear, no match for 10 letters
- zodiac_label: 1 x three equally distant fragments around star, ring-like prefix

Per-locus reasons are in `index.json` `missing`. Zodiac loci not found are mostly faded panels (f72v3), multi-word inner-ring labels written among ring text and figure strokes, and labels that could not be told from ring text. Other-label misses: loci whose page region could not be matched to the ZL order (e.g. f67v1, f68r1/r2 star panels, single-letter margin labels).
