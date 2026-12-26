# Locate paragraph starts on Voynich page images (round 93, step 1)

Repo: .. Stay inside it. CPU only; run python with `nice -n 10`. Never call network ports 7800/7804. Do not edit any file except your own output file. Do not use git.

## Your input
`results93/work/locate_in/agentN.json` (N given in your prompt): a list of tasks. Each task has
- `images`: one or more page images. `image` is the file in `library/manuscripts/voynich/source/`; `sheet` is a downscaled overview PNG of the WHOLE image with a coordinate grid. The grid labels are in FULL-RESOLUTION page pixels (red labels along the top = x, blue labels down the left = y).
- `paragraphs`: the paragraphs of that page in reading order, with `first_line_text` (EVA transcription of the paragraph's first line), `n_lines`, `par_on_page` (0-based order on the page), `n_par_page`, and `zl` (raw ZL line).

## What to find
For every paragraph: the START of its FIRST line, i.e. the first glyph of the first word (very often a tall gallows letter with a long top stroke). Paragraphs run top to bottom (on multi-column or foldout images, follow the transcription: use the first words and the line count to find the right block). Star-section pages (f103-f116) have many short paragraphs, each usually starting at the left margin, often next to a small star.

Report in FULL-RESOLUTION pixels:
- `x`: left edge of the first glyph's ink (the gallows stem, or the first letter);
- `y`: the BASELINE of the first line at that point (bottom of small letters like o, a, e — not the bottom of descenders, not the top of the tall stroke);
- `pitch`: distance between baselines of this line and the next line (use a neighbouring line if the paragraph has one line);
- `image`: which image file (for multi-image tasks);
- `conf`: high / medium / low; `note`: short (e.g. "rotated text", "first word faint", "could not find").

## How
1. Read the overview `sheet` PNG with the Read tool. Usually that is enough to place x and y within about 30-50 px.
2. If unsure (dense pages, foldouts, small text), zoom: `cd scripts93 && nice -n 10 python3 zoom.py IMAGE.jpg X0 Y0 X1 Y1 results93/work/zoom_agentN.png` (full-res box; output has a 50/100-px full-res grid) and Read the PNG. Reuse the same output filename to avoid clutter. Do not zoom every paragraph; zoom when the overview leaves you unsure or for foldouts.
3. Check order: the k-th paragraph on the page must be the k-th paragraph block from the top (in its column/region).

If you see an opener that looks like TWO gallows joined by a bar (a small one-legged "half t" on the left tied by a low bar to a big gallows that ends in a large bowl on the right), add `"composite_seen": true` to that paragraph.

## Output
Write `results93/work/locate_out/agentN.json`: a JSON list, one object per paragraph in your input, with keys `par, image, x, y, pitch, conf, note` (and `composite_seen` if applicable). Use `null` for x/y if not found. Every paragraph in your input must appear. Your final message: number located by confidence, and any problems.
