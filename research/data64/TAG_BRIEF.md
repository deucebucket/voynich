# Drawing inventory brief (figure tiles)

You will see sheets of image tiles. Each tile shows one small drawn human figure cut from an old manuscript drawing, rotated so that the figure's head is at the top; grey corners are padding. Each tile has a 4-letter code above it. Neighbouring figures may be partly visible at the tile edges: describe only the figure in the centre of the tile.

For every tile write one line, in exactly this form (all six keys, values only from the lists):

CODE: clothing=<v> container=<v> headwear=<v> starlink=<v> hand=<v>

- clothing: `nude` (no garment over the torso), `clothed` (a garment covers the torso), `unclear`
- container: `none`, `tub` (the figure stands in or rises out of a barrel, tub, bucket or jar), `other` (some other enclosure)
- headwear: `none`, `cap` (cap, hat, hood or head-cloth), `crown`, `band` (a band, e.g. a row of small beads or arcs across the hair), `unclear`
- starlink: the eight-pointed star belonging to the figure: `hand` (the hand holds the star directly), `line` (a line or string runs from the hand to the star), `free` (a star is near but not connected), `none` (no star visible)
- hand: which side of the figure, as YOU see the tile (left or right side of the image), holds or connects to the star: `viewer-left`, `viewer-right`, `both`, `none`, `unclear`

Judge each tile on its own. Do not try to work out where the tiles come from. Write `unclear` rather than guess.
Write the lines to the output file named in your task (plain text, one line per tile, no other content except optional comments after `#`). Every code on every sheet must appear exactly once.
