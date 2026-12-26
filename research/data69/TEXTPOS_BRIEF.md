# Text position brief (round 69, by eye)

Task: for each assigned manuscript page, draw boxes around its text: every paragraph and every label listed in the transcription list. Record geometry only; do not translate or interpret anything.

Inputs (read-only):
- Transcription list: `data69/textlist_<page>.json`. `paragraphs`: in transcription order (normally top to bottom), each with its lines; for every line the number of words, the first three words and the last two words in EVA transliteration. `labels`: short separate text items (often one word) written beside drawings, each with an id (`f77r:3`), a transcription locus code (ignore it) and its EVA words.
- Images: `library/manuscripts/voynich/source/*-<page>.jpg`. Gridded views in `var/round66/grid/`: `<page>_full.jpg` (grid every 0.05; labels are NORMALISED coordinates, x = fraction of image width, y = fraction of image height) and `<page>_q<r><c>.jpg` (six overlapping zoomed tiles, grid every 0.02, same normalised labels). You may make extra crops with Python/PIL, written ONLY under the scratch directory given in your task. Check your work by drawing your boxes back on the image and viewing it.
- The image often shows a strip of the FACING page at the left or right edge. Record only the assigned page's own leaf.

EVA reading help: EVA writes each Voynich glyph with Latin letters (o, a, y, d, l, r, s, n, i, e, ch, sh, k, t, p, f, q...). `q` + `o` is the common word start that looks like a "4o"; `ch` is the paired-c glyph, `k`/`t`/`p`/`f` are the tall looped "gallows" glyphs; `daiin` is a d followed by short minims and a final hooked n. Use the number of lines, line lengths, the first/last words and the order to find things; you do not have to read every word.

Paragraphs: a paragraph is a block of consecutive lines. Give one box around it if it is a rectangle-ish block. If it wraps around a drawing (some lines short on one side) or is split into separate pieces, give one box per piece with the first and last line id of that piece. Boxes should hug the ink of those lines.

Labels: one box per listed label, hugging its ink. If you cannot find it, give `"found": false` and no box. Confidence `high` (you can match the glyphs), `medium` (position and length fit, glyphs partly matched) or `low` (best guess).

All coordinates: normalised floats with 3 decimals, [x0, y0, x1, y1] in the full image.

Output: write `data69/textpos_<page>.json`:
`{"page": "f77r", "by": "<your label>", "paragraphs": [{"paragraph": "f77r.p1", "pieces": [{"box": [x0,y0,x1,y1], "first_line": "f77r:9", "last_line": "f77r:24"}]}], "labels": [{"label": "f77r:1", "found": true, "box": [x0,y0,x1,y1], "confidence": "high", "note": optional}], "notes": "..."}`.
Every listed paragraph and label must appear. Do not edit any other file in the repository. No network access. CPU only. Do not call any local model server.
