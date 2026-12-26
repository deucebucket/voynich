# Hand tracing guide (stroketrace v2 ground truth)

This guide is for the people and agents who hand-trace real snippets for the stroketrace held-out set. Two tracers trace
every snippet independently, and an adjudicator settles where they disagree (see `V2_PLAN.md`).

## Independence

- Trace only from the original page pixels: the grid crop (`gt.py grid`), with or without `--stretch`.
- Do not open, run or look at any stroke tracer output. That covers `results96/`, `results96v2/`, the workshop ink-trace overlay,
  the Filters view and `tools/stroketrace/{enhance,trace,skeleton}.py`. Do not look at the other tracer's file either.
- Allowed: your own perpendicular darkness profiles of the original grey image, to centre a point across a stroke. Thresholding,
  skeletonising or any automatic line finding is not allowed.

## What to trace

- Every pen stroke whose centreline lies inside the box. A stroke may run past the box edge by up to 5 px.
- One polyline per pen stroke, as the scribe made it. A loop is one closed polyline whose first point equals its last point.
  A glyph made of a loop plus a tail is two strokes if you can see where the pen started the tail, and one stroke otherwise.
- Points go along the middle of the ink, at least every 5 px, and closer on curves (every 2-3 px on tight bends).
- Small loops count: a closed eye of 3-6 px still gets its own closed polyline.
- A leg that leaves a loop or junction still gets traced, even when it is faint.
- `cls`: `text` for script, `drawing` for drawing ink, `other` for marks that are ink but not script.
- Paint, stains, show-through, offset ghosts and vellum texture are not traced as strokes. List them under `ghost` as rough
  polylines when they look like ink.

## Junctions

A junction is a point where two strokes cross, touch or branch: a T, X or Y meeting, or a tail leaving a loop. Give the point
where the two centrelines meet. Do not list the endpoints of a single stroke as junctions.

## Line labels and foreign strokes

- `line` is the text line the stroke belongs to: `L1` for the top line in the box, `L2` for the next one, and so on.
- If a stroke runs from one line into another, add an entry to `foreign`:
  `{"stroke": id, "from_line": "L1", "into_line": "L2", "note": "why, how sure"}`.

## Pen direction (subset)

- Give `"dir": "sure"` only when the image shows which way the pen moved. Then order the points start to end.
- Evidence: ink pooled or blunt at the start; tapering or thinning, or a hairline flick, at the lift; a later stroke lying on top
  of an earlier one at a crossing; a nib-angle width pattern (a broad nib makes strokes in one direction wider).
- Write the evidence in `dir_why`. Otherwise give `"dir": "unknown"` and any point order.

## File

Use this JSON format, with page pixel coordinates:

```
{"tracer": "A1", "snippets": [{"id", "page", "image", "box": [x0, y0, x1, y1], "condition", "hand", "section",
  "strokes": [{"id": "s1", "cls": "text", "line": "L1", "pts": [[x, y], ...], "dir": "unknown", "dir_why": ""}],
  "junctions": [[x, y], ...], "ghost": [[[x, y], ...]], "foreign": [], "notes": "what was hard, what was left out"}]}
```

## Check loop (mandatory)

1. `python3 -m tools.stroketrace.gt grid PAGE.jpg x0 y0 x1 y1 OUT.png --zoom 9`, and once more with `--stretch` for faint ink.
2. Write the strokes.
3. `python3 -m tools.stroketrace.gt check GT.json SNIPPET_ID PAGE.jpg OUT.png`. Look at the result at full size and fix every
   polyline that is not on the middle of the ink, every missed stroke, leg or loop, and every traced non-ink mark.
4. Repeat until it is right. Note anything you are unsure of in `notes`.
