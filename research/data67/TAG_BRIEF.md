# Figure tile tagging brief (round 67)

You will see sheets of image tiles. Each tile shows one small drawn human figure cut from an old manuscript drawing, rotated so that the figure's head is at the top; grey corners are padding. Each tile has a 4-letter code above it. Neighbouring figures may be partly visible: describe ONLY the figure whose head and body are nearest the centre of the tile.

For every tile write one line, in exactly this form (all six keys, values only from the lists):

CODE: pelvis=<v> chest=<v> breasts=<v> male_genitalia=<v> rubbed=<v>

- pelvis: is the figure's lower belly / groin / crotch area drawn and in view? `visible`, `hidden` (covered by water, a tub or barrel, a garment, another figure, or outside the tile), `unclear`
- chest: is the figure's chest drawn and in view? `visible`, `hidden`, `unclear`
- breasts: `drawn` (breasts are drawn), `not_drawn` (chest in view, no breasts drawn), `unclear` (includes chest hidden)
- male_genitalia: `drawn` (a drawn form between the legs that reads as male genitals), `not_drawn` (groin in view, none drawn), `unclear` (includes groin hidden)
- rubbed: where on THIS figure the drawing or paint looks smudged, rubbed, scraped, faded in a patch or worn away (not just pale everywhere): `none`, or a comma-separated list from `head,chest,abdomen,pelvis,legs,arms,other` (no spaces)

Judge each tile on its own; write `unclear` rather than guess. Do not try to work out where the tiles come from. Use the full-resolution sheet files (open them with your image-reading tool; you may crop/zoom with Python PIL into your scratch dir only).
Write the lines to the output file named in your task (plain text, one line per tile, nothing else except optional comments after `#`). Every code on your sheets must appear exactly once.
