# Figure inventory brief (round 64, positions only)

Task: for each assigned panel (one circular diagram on a manuscript page image), record the position of EVERY small human figure drawn in the rings around the centre, plus the centre of the diagram. Positions only: do not describe the figures.

Images (full resolution, read-only): library/manuscripts/voynich/source/<file>.
Some image files hold several diagrams side by side; only record figures of your assigned diagram.
Make your own zoomed crops with Python/PIL (write them ONLY under your scratch dir given in the task), draw a coordinate grid labelled in FULL-RESOLUTION pixel coordinates, and read positions off the grid. Check your work by drawing your points back on the image and viewing it.

Per panel, record:
- `centre`: [x, y] centre of the concentric ring circles (fit by eye on the innermost clear circle; check that the circles are concentric around it).
- `figures`: one entry per human figure in the rings (EXCLUDE the large central picture: animal, central person(s), scales, etc.). For each:
  - `head`: [x, y] centre of the head,
  - `body`: [x, y] centre of the whole figure (including any tub/barrel it stands in),
  - `box`: [x0, y0, x1, y1] box around the whole figure (and its tub if any), not the star,
  - `star`: [x, y] centre of the eight-pointed star that belongs to this figure (held, on a line from the hand, or the nearest star clearly paired with it), or null if none,
  - `star_box`: [x0, y0, x1, y1] tight box around that star, or null,
  - `ring`: "outer", "middle" or "inner" (which band of figures it sits in),
  - `note`: optional, only for problems (e.g. "faded, position approximate", "star ambiguous between two figures").
- Expected numbers of figures per ring (from the transcription's label counts; use as a check, not a target — report what you actually see):
  f70v2 outer 19 inner 10; f70v1 outer 10 inner 5; f71r outer 10 inner 5; f71v outer 10 inner 5; f72r1 outer 10 inner 5; f72r2 ~20 + ~9; f72r3 three groups 12/11/7 (may be 2 or 3 rings); f72v3 ~18 + 12; f72v2 ~18 + 12; f72v1 20 + 10; f73r ~20 + 10; f73v ~20 + 10.

Output: write data64/inventory_<panel>.json as
{"panel": ..., "image": ..., "centre": [x,y], "figures": [...], "by": "<your agent label>", "notes": "..."}
List figures clockwise starting from 12 o'clock within each ring. All coordinates are integers in full-resolution pixels of the image file.
Do not edit any other file in the repository. Do not use the network. CPU only.
