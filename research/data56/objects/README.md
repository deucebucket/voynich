# data56/objects: drawn objects and odd marks (round 56, issues #181 #109 #165)

Descriptive catalogue only. No meanings are assigned, no statistic is computed. Every description is shape only. The mark-part tags say that a part of the drawing has the stroke shape of a round-41 merchant-mark part; they do not say the drawing is a mark.

**Project request:** a list of the drawn objects (for example the red V marks) pulled out so they can be compared. [project hypothesis, see Research Questions in the ledger]

Context: he matched Hudd merchant mark 93 (a B with a feathered arrow, Bristol 1375; `data31/merchant_marks/marks/93.png`) turned sideways to "a lyre with wheat"; on f76v one woman holds a red lyre-like object and the woman next to her holds a sprig (his workshop notes 20-24). The idea to test later: do held objects and odd marks decompose into merchant-mark parts, with matching pairs drawn near each other? This folder is the input for that test, not the test.

## Files

- `index.json`: every entry with its box, holder, hand, colour, description, mark-part tags, paint shares, crop/trace paths and the project owner links; plus counts and the list of sources harvested.
- `catalogue_eye.json`: the by-eye input (merged by `scripts56/563_merge_eye.py` from `raw/*.json`, one file per cataloguing part). `raw/` keeps the parts exactly as made.
- `crops/<id>.png`: the box cut from the page image (longest side at most 480 px, 128-colour PNG).
- `svg/<id>.svg`: ink/paint outline traces, only where the trace is clean (337 of 1058: small box, confident entry, 2-40% ink, at most 25 parts). `lab/<id>.svg`: the Symbol Lab item (the trace if clean, else the crop embedded as an image).
- `adjacency.json`: pairs of objects held or worn by neighbouring figures (rules below).
- `owner_annotations.json`: snapshot of the workshop's pinned notes (read-only copy).
- `workshop_notes.json`: workshop note id per object (one pinned note per object, author agent:workshop-sync).
- Contact sheets: `results56/objects_<section>.png`.
- Symbol Lab: set `voynich_drawn_objects` in `data32/symbollab_sets.json`.

Build: `python3 scripts56/563_merge_eye.py && python3 scripts56/561_build.py && python3 scripts56/564_readme.py`; `scripts56/562_push_notes.py` pins the notes (idempotent). Viewing aid used for the boxes: `scripts56/560_view.py`.

## Method

- Pages: bath/biological f75r-f84v; zodiac 70v-part to f73v; rosettes foldout (85r/86v parts and 85v-86r); pharmaceutical containers f88r-102v; f1r; f57v; f116v; margin columns of f49v, f66r, f75v, f76r.
- Boxes by eye on gridded page images (normalised coordinates, fractions of the full-resolution image in `library/manuscripts/voynich/source/`, the same images the workshop serves), checked on box-overlay sheets. Nine cataloguing parts; each entry keeps `catalogued_by` and its part's `cataloguer_id`.
- `hand` is the side as seen by the viewer (`viewer-left`/`viewer-right`), not the figure's anatomical hand.
- `colour` is the cataloguer's reading; `paint_shares` is the data24 paint classifier over the whole box (object plus background).
- Mark-part vocabulary: round 41 (`scripts41/PREREG41_MARK_PARTS.md`), long names; `free_cross` = round-41 `xf`, `crescent` = `cres`. Conservative: a part is tagged only where a stroke plausibly has that shape in some rotation; `none` otherwise.

## Counts by section and type

| section | coloured_mark | container | held_object | margin_sign | other_object | red_mark | ring | star | tube_pipe | worn_item | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| astro | 1 | 0 | 0 | 1 | 11 | 0 | 0 | 0 | 0 | 0 | 13 |
| bath | 9 | 75 | 30 | 15 | 35 | 3 | 0 | 3 | 117 | 107 | 394 |
| herbal | 0 | 0 | 0 | 5 | 0 | 5 | 0 | 0 | 0 | 0 | 10 |
| pharma | 0 | 48 | 0 | 0 | 5 | 1 | 0 | 5 | 0 | 0 | 59 |
| rosettes | 7 | 4 | 1 | 1 | 36 | 0 | 8 | 6 | 37 | 0 | 100 |
| text | 1 | 1 | 0 | 84 | 6 | 0 | 2 | 0 | 0 | 0 | 94 |
| zodiac | 14 | 67 | 265 | 0 | 14 | 2 | 0 | 3 | 0 | 23 | 388 |
| **all** | 32 | 195 | 296 | 106 | 107 | 11 | 10 | 17 | 154 | 130 | 1058 |

## Counts by page

| page | section | n | types |
|---|---|---|---|
| f75r | bath | 9 | other_object 4, tube_pipe 2, worn_item 2, container 1 |
| f75v | bath | 44 | tube_pipe 14, container 10, worn_item 10, margin_sign 6, other_object 4 |
| f76v | bath | 15 | tube_pipe 5, worn_item 3, other_object 3, container 2, held_object 2 |
| f77r | bath | 22 | tube_pipe 16, container 4, red_mark 1, held_object 1 |
| f77v | bath | 27 | tube_pipe 11, container 7, worn_item 4, held_object 4, other_object 1 |
| f78r | bath | 14 | tube_pipe 10, container 2, worn_item 1, other_object 1 |
| f78v | bath | 14 | worn_item 8, other_object 3, tube_pipe 2, container 1 |
| f79r | bath | 15 | tube_pipe 7, worn_item 3, container 2, other_object 1, red_mark 1, held_object 1 |
| f79v | bath | 20 | tube_pipe 7, other_object 5, held_object 3, container 3, worn_item 1, coloured_mark 1 |
| f80r | bath | 23 | worn_item 9, held_object 5, tube_pipe 5, container 4 |
| f80v | bath | 31 | worn_item 9, container 7, held_object 4, other_object 4, tube_pipe 4, coloured_mark 2, red_mark 1 |
| f81r | bath | 5 | tube_pipe 3, container 2 |
| f81v | bath | 4 | tube_pipe 2, worn_item 1, container 1 |
| f82r | bath | 33 | worn_item 8, container 7, tube_pipe 7, held_object 6, other_object 3, star 2 |
| f82v | bath | 16 | container 7, tube_pipe 5, other_object 3, coloured_mark 1 |
| f83r | bath | 14 | container 4, tube_pipe 4, coloured_mark 2, held_object 1, star 1, worn_item 1, other_object 1 |
| f83v | bath | 18 | tube_pipe 10, container 6, held_object 2 |
| f84r | bath | 41 | worn_item 33, container 3, coloured_mark 2, other_object 1, tube_pipe 1, held_object 1 |
| f84v | bath | 20 | worn_item 14, container 2, tube_pipe 2, coloured_mark 1, other_object 1 |
| 70v-part | zodiac | 61 | held_object 28, container 24, worn_item 5, star 2, other_object 1, coloured_mark 1 |
| 70v-part-2 | zodiac | 33 | held_object 15, container 15, coloured_mark 2, other_object 1 |
| f71r | zodiac | 37 | container 17, held_object 15, worn_item 2, coloured_mark 2, other_object 1 |
| 71v-and-72r | zodiac | 99 | held_object 76, container 9, worn_item 7, other_object 5, coloured_mark 2 |
| 72v-part | zodiac | 51 | held_object 46, other_object 2, worn_item 2, red_mark 1 |
| 72v-part-2 | zodiac | 36 | held_object 30, other_object 2, container 2, worn_item 1, coloured_mark 1 |
| f73r | zodiac | 35 | held_object 29, worn_item 2, red_mark 1, star 1, other_object 1, coloured_mark 1 |
| f73v | zodiac | 36 | held_object 26, coloured_mark 5, worn_item 4, other_object 1 |
| f88r | pharma | 3 | container 3 |
| 88v-and-89r | pharma | 10 | container 10 |
| 89v-part | pharma | 3 | container 3 |
| 89v-part-and-90r | pharma | 4 | container 2, other_object 2 |
| f99r | pharma | 5 | container 4, other_object 1 |
| f99v | pharma | 4 | container 4 |
| f100r | pharma | 2 | container 2 |
| 100v-and-101r | pharma | 4 | container 4 |
| 101v-part | pharma | 10 | container 5, star 5 |
| 101v-part-and-102r | pharma | 6 | container 6 |
| 102v-part | pharma | 5 | container 3, other_object 2 |
| 102v-part-2 | pharma | 3 | container 2, red_mark 1 |
| 85v-and-86r-foldout | rosettes | 71 | other_object 25, tube_pipe 24, ring 6, star 6, coloured_mark 5, container 4, margin_sign 1 |
| 85r-part-86v-part-part-of-85-86-foldout | rosettes | 16 | other_object 7, tube_pipe 4, coloured_mark 2, ring 2, held_object 1 |
| 86v-part-part-of-85-86-foldout | rosettes | 13 | tube_pipe 9, other_object 4 |
| f1r | herbal | 10 | red_mark 5, margin_sign 5 |
| f57v | astro | 13 | other_object 11, margin_sign 1, coloured_mark 1 |
| f116v | text | 8 | margin_sign 4, other_object 3, coloured_mark 1 |
| f49v | text | 31 | margin_sign 31 |
| f76r | bath | 9 | margin_sign 9 |
| f66r | text | 55 | margin_sign 49, other_object 3, ring 2, container 1 |

## Most frequent subtypes (shape nouns) by section

- **astro**: radial divider 2, ring-3 symbol arc (bottom) 1, ring-3 symbol arc (left) 1, ring-3 symbol arc (top) 1, ring-3 symbol arc (right) 1, scalloped rosette 1, drawn figure (north) 1, drawn figure (west) 1, drawn figure (east) 1, drawn figure (south) 1, corner symbol 1, red smudges on lower edge 1
- **bath**: hair band crown 47, tub 26, crown 15, margin character 15, headcloth 14, open end 13, spout 11, text-bearing vessel 10, hanging tube 10, headband 9, headscarf 7, ring 7
- **herbal**: letters, column (writing) 3, V with curled arms 2, hooked arc with wavy tail 1, wavy stroke 1, small spot 1, brown arc 1, bar with end tick 1
- **pharma**: cylinder jar 26, tall vessel 11, slender vase 4, spiky star 4, covered vessel 2, blue disc on curved stalk 2, ovoid vase 1, vase with window 1, double bulb vase 1, round-bodied vase 1, goblet 1, tube cluster 1
- **rosettes**: open tube ends 12, lobed fan 4, diagonal double-line ray 4, dotted spray 3, faint sun-like burst 2, scale ring 2, oval centre 2, wavy banded pipe 2, round-bellied bottle 2, finial spire 2, bottle on column 2, peanut lobe 2
- **text**: margin character 60, margin short word 15, numeral-like mark 5, small circle 2, flat-topped gallows glyph 2, marginalia line 1 (writing) 1, marginalia line 2 (writing) 1, marginalia line 3 (writing) 1, marginalia line 4 (writing) 1, four-legged outline 1, standing figure 1, faint upper figure 1
- **zodiac**: star 265, tub 62, cap 14, four-legged figure 4, dot 3, eight-pointed 2, paired figures 2, green arc 2, basket 2, crown 2, medallion animal shape 2, medallion figure 2

## Mark-part tags

475 of 1058 entries carry at least one part tag other than `none`. Counts are entries carrying the tag (an entry may carry several). Note: `star` is mostly the zodiac held stars; stars are a round-41 part in their own right.

| tag | round-41 code | entries | sections |
|---|---|---|---|
| none | none | 583 | astro, bath, herbal, pharma, rosettes, text, zodiac |
| star | star | 289 | bath, pharma, rosettes, zodiac |
| staff | staff | 40 | astro, bath, herbal, pharma, rosettes, zodiac |
| orb_o | oo | 36 | bath, pharma, rosettes |
| streamer | str | 32 | bath, herbal, pharma, rosettes, zodiac |
| base2 | b2 | 25 | bath, herbal, pharma, rosettes |
| orb_p | op | 21 | bath, pharma, rosettes, text, zodiac |
| loop | lp | 17 | astro, bath, herbal, rosettes, zodiac |
| bar_c | bc | 12 | bath, herbal, rosettes, zodiac |
| foot_hook | fh | 12 | astro, bath, rosettes |
| bar_d | bd | 10 | astro, bath, rosettes |
| orb_d | od | 9 | astro, bath, pharma, rosettes |
| crescent | cres | 7 | bath, rosettes, zodiac |
| bar_s | bs | 4 | bath, herbal, zodiac |
| cross_top | ct | 3 | bath, zodiac |
| orb_s | os | 2 | bath |
| bar_h | bh | 2 | bath |
| free_cross | xf | 1 | bath |
| heart | heart | 1 | bath |
| tri | tri | 1 | pharma |
| initial | init | 1 | rosettes |

## Adjacency pairs (input for a future preregistered pairing test; no statistics here)

A pair is two objects held or worn by neighbouring figures on one page. `eye` = listed by the cataloguer (methods differ by part, see `catalogue_eye.json` `parts`: by eye on f75r-f77r; proximity rules on f77v-f84v; ring order on the zodiac); `geom` = mutual-nearest holders whose boxes are within 0.02 (normalised), at least one item held. Before any test these rules must be fixed in a preregistration, with a shuffle null over holders; nothing below is evidence of pairing.

Total pairs: 404; both items held: 280; star-star pairs (zodiac neighbours both holding stars): 274 (70v-part-2 17, 70v-part 31, 71v-and-72r 76, 72v-part-2 31, 72v-part 46, f71r 17, f73r 30, f73v 26).

Worn-worn pairs (neighbouring crowns/headcloths, no held item): 101 (f75v 9, f78v 17, f79r 1, f80r 8, f80v 5, f82r 7, f84r 36, f84v 18); listed in `adjacency.json`.

Pairs with at least one held item that are not star-star (29), with each item's part tags and the tags they share:

| page | a | b | source | shared parts |
|---|---|---|---|---|
| 72v-part-2 | 72v-part-2_03 (worn_item/crown; cross_top) | 72v-part-2_07 (held_object/star; star) | geom | - |
| f73r | f73r_04 (worn_item/beaded cap; none) | f73r_06 (held_object/star; star) | geom | - |
| f76v | f76v_05 (held_object/sprig; streamer, staff) | f76v_06 (held_object/two-lobed red object; base2, staff, loop) | eye | staff |
| f76v | f76v_06 (held_object/two-lobed red object; base2, staff, loop) | f76v_09 (worn_item/crown; none) | eye | - |
| f80r | f80r_01 (worn_item/crown; none) | f80r_05 (held_object/small bag; loop) | eye | - |
| f80r | f80r_03 (worn_item/striped cloth; none) | f80r_04 (held_object/double-line rod; staff, bar_d) | eye | - |
| f80r | f80r_04 (held_object/double-line rod; staff, bar_d) | f80r_07 (worn_item/braided headscarf; none) | eye | - |
| f80r | f80r_10 (worn_item/crown; none) | f80r_15 (held_object/loop; loop) | eye+geom | - |
| f80r | f80r_10 (worn_item/crown; none) | f80r_17 (held_object/leaf-shaped patch; none) | eye | - |
| f80r | f80r_10 (worn_item/crown; none) | f80r_19 (held_object/lobed blob; loop, streamer) | eye | - |
| f80r | f80r_15 (held_object/loop; loop) | f80r_17 (held_object/leaf-shaped patch; none) | eye | - |
| f80r | f80r_15 (held_object/loop; loop) | f80r_18 (worn_item/crown; none) | eye | - |
| f80r | f80r_15 (held_object/loop; loop) | f80r_19 (held_object/lobed blob; loop, streamer) | eye | loop |
| f80v | f80v_12 (held_object/red tuft; orb_d) | f80v_16 (worn_item/wreath; none) | eye | - |
| f80v | f80v_13 (held_object/sprig; streamer) | f80v_22 (worn_item/hair roll; none) | eye | - |
| f80v | f80v_13 (held_object/sprig; streamer) | f80v_23 (held_object/tapered cup; none) | eye | - |
| f80v | f80v_14 (worn_item/hair roll; none) | f80v_23 (held_object/tapered cup; none) | eye | - |
| f80v | f80v_23 (held_object/tapered cup; none) | f80v_31 (worn_item/crown; none) | eye | - |
| f82r | f82r_02 (worn_item/crown; none) | f82r_09 (held_object/long thin tube; staff, foot_hook, bar_h, star) | eye+geom | - |
| f82r | f82r_02 (worn_item/crown; none) | f82r_10 (held_object/ring; orb_o, orb_s) | eye+geom | - |
| f82r | f82r_03 (held_object/disc; orb_o, orb_p) | f82r_07 (worn_item/headscarf; none) | eye+geom | - |
| f82r | f82r_03 (held_object/disc; orb_o, orb_p) | f82r_09 (held_object/long thin tube; staff, foot_hook, bar_h, star) | eye+geom | - |
| f82r | f82r_03 (held_object/disc; orb_o, orb_p) | f82r_10 (held_object/ring; orb_o, orb_s) | eye+geom | orb_o |
| f82r | f82r_21 (held_object/club; staff, base2) | f82r_24 (worn_item/tall crown; none) | eye+geom | - |
| f82r | f82r_21 (held_object/club; staff, base2) | f82r_26 (worn_item/headscarf; none) | eye | - |
| f82r | f82r_26 (worn_item/headscarf; none) | f82r_31 (held_object/ring; orb_o) | eye+geom | - |
| f82r | f82r_27 (worn_item/headscarf; none) | f82r_31 (held_object/ring; orb_o) | eye | - |
| f84r | f84r_30 (worn_item/hair band crown; none) | f84r_41 (held_object/small ring; orb_o) | eye+geom | - |
| f84r | f84r_31 (worn_item/hair band crown; none) | f84r_41 (held_object/small ring; orb_o) | eye | - |

## The project owner's pinned notes

33 entries are linked to one of his notes (cataloguer link or a pin inside the box): f76v_01 (28), f76v_02 (26), f76v_03 (27), f76v_04 (25), f76v_05 (24), f76v_06 (20), f76v_07 (21), f76v_08 (21), f76v_09 (29), f76v_10 (31), f76v_11 (32), f76v_12 (31/32/33), f76v_13 (33), f77r_01 (7/8/9/10/11/12/17/18), f77r_02 (18), f77r_03 (8), f77r_04 (11), f77r_05 (17), f77r_06 (10), f77r_07 (12), f77r_09 (9), f77r_10 (19), f77r_14 (13/14/15), f77r_15 (13), f77r_16 (15), f77r_18 (14), f77r_22 (16), f77v_01 (5), f77v_05 (6), f77v_11 (4), f77v_14 (34), f66r_05 (35), f66r_06 (36).

## Sources harvested

- **workshop_annotations**: var/workshop.db table annotations, opened read-only: 34 pinned notes by owner (f76v 14, f77r 13, f77v 4, f66r 2, 71v-and-72r 1). Every drawn object he pinned on the catalogued pages is an entry; the link is owner_annotation (cataloguer) and owner_pins_inside (any pin inside the box). Snapshot: owner_annotations.json.
- **workshop_palette**: records collection 'preset', key 'palette' (tag groups Common/Figures/Items/Hair/Water/Plants and the Woman/Spout/Pool/Plant templates). Its object tags (crown, headscarf, ring, cross, cup, star, pipe, spout, instrument, 'items: wheat', 'items: lyre') set the object types catalogued; subtypes are kept shape-neutral.
- **results26_f1r_red**: results26/f1r_red_marks.json: the four f1r red components (full-res px boxes) became the f1r red_mark entries. Its book-wide search found no other mark above IoU 0.40 with the f1r V templates, so no other page was given a 'V' entry from it.
- **results26_f57v_symbols**: results26/f57v_symbols/positions.json: the 4 x 18 ring-3 glyph boxes give the four ring-repeat entries on f57v (hulls of the page_bbox values); the glyphs themselves stay in results26.
- **results26_f76v_object**: results26/f76v_object: the red held object and its comparison sheet; catalogued here as the f76v held red object with the same shape-only description, plus the f80v and f82r tubes it was compared with.
- **results35**: results35/locations.json boxes are text glyphs (odd @-codes) and are not drawn objects. Cross-references only: G6 (@252 = @253) is the f1r thick red two-armed mark (the f1r red_mark entries); G4 includes @192, the f49v margin mark (an f49v margin_sign entry).
- **data24_paint_map**: scripts24/paintlib24.classify (the data24 paint classifier) gives paint_shares inside each box. data24/later_writings.json gave the f116v, f1r margin, f49v, f66r, f76r and f57v-corner targets.
- **round29_openers**: Round 29 'opener marks' are paragraph-initial gallows, i.e. text glyphs; not catalogued as objects.
- **round40_margins**: Round 40 margin sequences (results40/sequences.json; f49v, f66r, f76r, f75v): one margin_sign per mark, boxed by eye. f75v: the marks sit at the right end of its text lines, not the left margin.
- **issue109**: No earlier data for the zodiac figures' held items; every held star on the zodiac pages is an entry here (colour by eye plus paint_shares).

Dropped as text, not drawn objects: f76r f76r_01 (text-initial flourish on line 1 (a gallows of the text), text); f77r f77r_02 (folio numeral '77' (later foliation), text); 86v-part-part-of-85-86-foldout p86v_14 (scratched numeral in lower margin (foliation), text).

## Limits

- One pass by eye per page, nine cataloguers, no second blind pass; boxes on long thin pipes include text; zodiac holder boxes are mostly estimated from the star position (low confidence), so `geom` pairs there rest on ring order more than on drawn bodies.
- Coverage is uneven: dense crowns/headbands are complete on f84r/f84v and f80r-f82r, partial on the zodiac wheels; plain pipe segments and large pools are left out by rule.
- Part tags were assigned by cataloguers who knew the merchant-mark idea; they are a candidate list, not measurements, and must be re-labelled blind before any test.
