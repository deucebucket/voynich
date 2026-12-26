# Round 35: same shape, different name (odd-glyph audit)

**Project question:** does the transcription give the same symbol different names in different places, and are the odd glyphs numerals? [project hypothesis, see Research Questions in the ledger]

This is a descriptive audit. It has no statistics, no tests and no meanings. The question is whether the ZL transcription's rare odd-glyph codes (@130 to @254) name shapes that are really the same as each other, or the same as ordinary EVA letters, and how often those shapes occur. Issues #181 and #169.

## What was done

1. **Every occurrence.** `scripts35/350_occurrences.py` lists every @-code in ZL3b-n: 182 occurrences of 89 codes. Of these, 174 are in the text, 4 are ZL's second reading inside `[a:b]`, and 4 are named only in a comment (the f1r red marks). Each occurrence has its line, its position in the line, a paragraph-first-line flag, and the RF1b and GC2a (v101) lines for the same locus. Output: `occurrences.json`.
2. **Located on the page images by eye.** `scripts35/351_locate.py` uses the round-30 method: find the ZL line on the page image, read along it against the ZL words, and box the glyph. Four agents did the reading, one per page range, and `check` sheets were reviewed. The boxes are in `locations.json`, each with a confidence and a note: high 43, medium 85, low 47, none 7.
   - The low ones are mostly ring and foldout text placed by geometry or counting.
   - The "none" ones are f69v.1, the f72r2/f72r3 rings and the fRos labels.
   - For bench codes `{c@NNN;h}` the box covers the bench only. Stems that rise several line heights above it are not inside the box. See the tall-context sheet `split_gallows_context.png`, made by `scripts35/357_tall_context.py`.
3. **Crops and reference sample.** `scripts35/352_crops.py` cuts each box from the page image. It keeps the ink components that belong to the box and normalises the size to a 96 x 96 canvas with the aspect kept, giving 173 crops (2 boxes gave empty crops). The reference sample is 86 ordinary gallows cut from round-28 crops:
   - cth 10, ckh 10, cph 16 and cfh 16;
   - paragraph-first-line p 12, f 12, k 5 and t 5.
   - 5 reference crops that are visibly not gallows were left out of the groups.
4. **Clustering, then the eye.** `scripts35/353_cluster.py` computes a skeleton-chamfer distance and a HOG distance, averages them as ranks, and runs average-linkage clustering (`auto_clusters.json`). The automatic clusters were too coarse to use on their own: one cluster held 38 odd crops and 70 reference crops. The final groups therefore come from the eye check on the review sheets and the tall-context views, recorded with reasons in `eye_groups.json`.
   - Only high- and medium-confidence boxes are placed in groups.
   - Low-confidence boxes and single shapes with no match stay unplaced (80 crops, listed in `same_shape_groups.json`).
   - The output is `same_shape_groups.json`, plus one contact sheet per group with at least 2 members in `groups/*.png` (800 px wide).
5. **Transcriber cross-check.** `scripts35/354_transcribers.py` aligns RF1b to ZL unit by unit within each line (difflib). RF1b uses the same @NNN numbering as ZL. GC2a (v101) uses its own alphabet and its own @NNN numbering, so only the GC word at the same word index is shown. Output: `transcribers.json`.
6. **Symbol Lab duplicates.** `scripts35/355_lab_duplicates.py` rasterises every traced glyph in `results30/glyphs` (55 glyphs; the 75 untraced are numbered placeholder boxes) and compares them with the same distance. It puts the 30 closest pairs on `lab_pairs.png` and records the eye verdicts in `eye_lab.json` and `lab_duplicates.json`. It also checks whether each round-30 traced odd glyph was cut from the same spot that this round located.

## Results

### Codes that are the same shape as each other

| group | codes | what it looks like | ZL occurrences (whole codes) | on paragraph first lines |
|---|---|---|---|---|
| G1a | **@132 = @216** | left half of a split, stretched bench gallows. A bench whose stem rises several line heights to a loop turning left, with a long bar running right to the second piece | 11 | 11 (100%) |
| G1b | **@133 = @196** | right half of the same construction. A bench whose stem rises to a loop turning right, reached by the bar from the G1a piece | 16 | 13 (81%) |
| G4 | **@243 = @192 (f49v margin) = @206 (f104v.39), close to @244** | a "2" or "?" curve standing on a flat foot | 12 | 1 |
| G5 | **@138 = @187** | word-initial S-swash | 4 | 0 |
| G6 | **@252 = @253** | the thick red two-armed paragraph mark of f1r (named only in ZL comments) | 2 marks (comments) | 2 |
| G7 | **@166 = @201** | dark looped d-like glyph | 3 | 0 |
| G8 | **@175 = @174 = @210 (= @208 f83r.30)** | word- or line-final minim group or loop ending in a tail, m-like | 10 | 0 |

- **@196.** In every clear case (f8r.14, f8v.1, f35r.1, f42r.1) @196 is the right-hand piece of a pair whose left piece is @132 (or @216 on f8v.1). @196 is drawn like @133 and has the same role as @133. This answers "the same one named differently": ZL names this one shape @133 on some pages and @196 on others.
- **Same code, different shapes.** Some codes are used for different shapes:
  - @192 is a "2" with a foot in the f49v margin, but a gallows-like glyph on f1r.19.
  - @206 is the "2"-shape on f104v.39, but a tall p-like gallows on f78r.40.
  - @246 is a bench double gallows on f45r.8, a ckh-like bench on f102v1.12, a dark blob on f6v.1, and a knob-headed stem on f18r.3.
  - @176 is a bench gallows on f26v.3, but a paragraph-initial flourished gallows on f78r.28.

### Codes that look like ordinary EVA letters or ligatures

| group | codes | looks like | evidence |
|---|---|---|---|
| G1a + G1b | @132 @216 @133 @196 | ordinary **cth/ckh-type bench gallows** whose stems are pulled apart and stretched upward. These are paragraph-opener penmanship, not a new letter. | GC (v101) reads the G1a spots as its bench-gallows letter `K` and most G1b spots as a plain bench `1`. On f80r.34, RF1b reads the pair as `cth` + `ch`. |
| G2 | @134 @139 @148 @155 @162 (benches) @176 (f26v.3) @181 @191 @194 (f55v.8) @200 @245 @246 (benches) | **cph / cfh / ckh** with an extra loop, stem, flag or squiggle | RF1b reads @134 as cfh; @148, @179, @181 and @200 as cph; @162 and @246 as ckh or cth; @176 (f26v.3) as ckh. |
| G3 | @137 @146 @149 @151 @156 @159 @161 @165 @167 (f56r.1) @168 @176 (f78r.28) @177 @180 @183 @184 @186 @188 @199 @206 (f78r.40) | free-standing **p / f / t / k** drawn tall, with a long stem, a flourish bar over the word, or a doubled stem; 18 of the 21 cropped are on paragraph first lines | RF1b reads @159, @177, @180, @199 and @214 as p; @184 as f; @156 as t; @137, @161, @186 and @212 as k. |
| G7 | @166 @201 | **d** | RF1b reads @201 as d and @166 as its own d-variant @152. |
| G8 | @174 @175 @210 (@208) | **m** with a tail | RF1b reads @174, @175 (all 6) and @210 as m. |
| G4 | @243 @206 (2-shape) | RF1b also writes these for ZL's **r** | RF1b writes @206 at 23 places and @243 at 10 places where ZL has r. |
| @196 in particular | @196 | not a cph/cfh variant: it is the right half of a split cth/ckh-type bench gallows (G1b) | see G1b |

For comparison, the ordinary letters in ZL paragraph text (results from this round's `units_with_codes`):
- 18% of paragraph lines are paragraph first lines.
- On first lines: cph 126 of 198 (64%), cfh 45 of 66 (68%), p 1096 of 1303 (84%), f 283 of 355 (80%).
- Also on first lines: cth 103 of 887 (12%), ckh 93 of 864 (11%), t 24%, k 17%.

The odd gallows codes of G1 and G3 are first-line forms in the same way that p, f, cph and cfh are.

### "Appears more than that?"

Yes, for several of these shapes:
- **Split gallows.** The G1a/G1b construction has 27 ZL occurrences under four codes. RF1b writes @133 15 times, absorbing all of ZL's @196, and @132 10 times.
- **Ordinary-letter families.** The G2 and G3 shapes belong to the ordinary bench and free gallows (cph 198, cfh 66, p 1303 and f 355 in paragraph text). ZL gave a separate number only to the most decorated copies.
- **RF1b's letter variants.** RF1b names some shapes as @-codes where ZL writes an ordinary letter:
  - @152 for d: 2,656 spots.
  - @221 for o, a and y: 766 spots.
  - @222 for y: 394 spots.
  - @176 for k: 82 spots.
  - @206 for r: 23 spots.
  - @243 for r: 10 spots.
  - @197 for m and g: 6 spots.

  So ZL's rare @176, @206 and @243 are, under RF1b's reading, shapes that occur tens of times.

### Transcriber disagreements (RF1b at ZL's spots; `transcribers.json`)

- **One code in RF1b where ZL has several:**
  - ZL @196 becomes RF @133, at all 5 spots.
  - ZL @216 becomes RF @132.
  - ZL @163 becomes RF @140.
  - ZL @151 becomes RF @146.
  - ZL @188 becomes RF @167.
  - ZL @166 becomes RF @152 (its d-variant).
- **ZL code where RF1b has an ordinary letter** (about 35 occurrences):
  - @134 is cfh; @137 is k; @148 is cph (1 of 2); @150 is cl or ch.
  - @153 and @154 are r; @156 is t; @159 is p; @161 is k; @162 is ckh or k.
  - @164 is s; @165 is m; @174 is m; @175 is m (6 of 6).
  - @177 is p; @179 is cph; @180 is p; @181 is cph; @184 is f; @185 is x; @186 is k.
  - @193 is ai; @199 is p; @200 is cph; @201 is d; @207 is o; @210 is m; @212 is k; @214 is p.
  - @241 is s; @246 is ckh or cth.
- **GC (v101).** GC uses one code, @164, for both @192 shapes, @166 for @140, and X for @243.

### Symbol Lab duplicates (`lab_duplicates.json`, `lab_pairs.png`)

- **lig_cth and lig_ckh are drawn the same.** Both are median prototypes, and the median blurred away the inner-loop difference.
- **The Lab's @196 is an ordinary t, traced from the wrong line.** Its round-30 source box (0069-f35r.jpg, y 740-815) is the t of "taiin" on f35r.3. This round's @196 on f35r.1 is two lines higher. The automatic check finds 0% overlap there; every other round-30 odd-glyph source box overlaps this round's box for the same occurrence. The Lab @196 is therefore effectively a duplicate of t / t_hook.
- **Near-duplicates.** @150 is close to lig_ch: a ch bench with a tick. @148 is close to lig_cph.
- **The rest are variants, not duplicates.** The other close pairs are the deliberate round-28 gallows variants (p / p_hook / p_flatbar / p_mixed, t / t_hook, f / f_hook / f_flatbar) or are visibly different.

## Limits

- **Boxes.** The boxes are eye readings: 47 are low confidence, and 7 occurrences were not found. Groups use only high- and medium-confidence boxes. The tall stems of the G1 benches lie outside the boxes; the G1 decision rests on the tall-context views, not on the crops.
- **Group strength.** G2 and G3 are families ("an ordinary bench or free gallows with an extra stroke"), not single shapes. Their members differ in which extra stroke they carry. G1a, G1b, G4, G5, G6, G7 and G8 are close same-shape groups.
- **Ring text.** Ring glyphs (f57v, f66r) were not rotated upright; @171 and @172 are each consistent within their own code.
- **Counts.** Group occurrence counts are whole-code ZL counts. Codes used for more than one shape (@176, @206, @192, @246, @162, @167) are listed under `codes_also_elsewhere` in each group.
- **No meanings** are assigned. EVA letters and @-codes are only names for shapes.

## Files

- **Scripts:** `scripts35/350`-`357` (351 is the locating tool; 356 and 357 make review views only).
- **Results:** `results35/occurrences.json`, `locations.json`, `crops.npz`, `crops_meta.json`, `auto_clusters.json`, `eye_groups.json`, `same_shape_groups.json`, `transcribers.json`, `eye_lab.json`, `lab_duplicates.json`.
- **Images:** `groups/*.png`, `split_gallows_context.png`, `lab_pairs.png`.
- **Rebuild:** `crops.npz` needs `results28/gallows_crops.npz`, which is not in git; rebuild it with `scripts28/281_extract_gallows.py`.
- **Not committed:** `results35/work/` (overview, zoom and check images, about 640 MB).
