# Round 116 gold labelling guide: where is each glyph?

You are labelling glyph positions on short strips of handwriting from a 15th-century manuscript. You judge only from the pixels. There is no transcription, and none is needed.

## What you get

- **`reference.png`:** the glyph shapes of this script, each with its name (EVA letters: `a`, `o`, `ch`, `k`, and so on). Use these names for the type.
- **One sheet per window,** named after the window, for example `g017.png`. Each sheet has:
  - **top:** a clean copy of a strip of text, enlarged about 4×. Parts of the lines above and below may show. **Label only the line marked by the two green arrows** at the left and right edges.
  - **bottom:** the same strip with **numbered vertical grid lines 0 to 40**. Every fifth line (0, 5, 10, ...) is blue and thicker; the others are red and thin. The numbers are printed above and below the strip.

## Your task, per window

List every glyph that lies **entirely inside** the strip (between grid lines 0 and 40), from left to right. For each glyph give:

| Field | What to write |
|---|---|
| `L` | the grid line number at, or just left of, the glyph's leftmost ink |
| `R` | the grid line number at, or just right of, the glyph's rightmost ink |
| `type` | the name from `reference.png`; `other` for a sign that is not in the reference; `?` if you cannot tell |
| `sure` | `sure` or `unsure` (about where the glyph starts and ends) |

Glyphs cut by the left or right edge of the strip are skipped.

## What counts as one glyph

- **A bench is one glyph:** two c-like strokes joined by a bar across the top (`ch`), with or without the plume above it (`sh`). Also one glyph: a tall gallows standing on a bench (`cth`, `ckh`, `cph`, `cfh`).
- **A gallows is one glyph:** `k`, `t`, `p` or `f`, with its loops and legs, even where its loop overhangs a neighbour.
- **`i`, `e`, `n`, `r`, `l`, `y`, `o`, `a`, `d` and the like are one glyph each.** `iin` is three glyphs: `i`, `i`, `n`. `ee` is two glyphs. `ch` followed by `e` is two glyphs.
- **Touching glyphs:** give them the same boundary number at the point where they join. Example: `o` from 3 to 7 and `l` from 7 to 11.
- **Overlapping glyphs** (for example, a gallows loop reaching over its neighbour) may overlap. Example: `k` from 10 to 17 and `e` from 15 to 18.
- **Not glyphs:**
  - the line above or below the marked line, and any of its ink that dips into the marked line (tails, loops of tall letters);
  - drawings, paint or stains;
  - folio numbers and later marks.

  Skip these.
- **Word spaces are gaps.** Just leave them out: the next glyph starts at a larger number.

## Output format

Return JSON only, one object per window. Write the `glyphs` list left to right, as `[L, R, type, sure]`:

```json
{"window": "g017", "glyphs": [[2, 6, "o", "sure"], [6, 10, "k", "sure"], [12, 15, "e", "unsure"]], "note": ""}
```

**Use `note`** for anything odd, such as "faded", "drawing crosses the strip" or "hard to split". Do not guess hidden meanings: label shapes only.

**Be careful and consistent.** Look at the clean copy to see the shapes. Use the gridded copy only to read off the numbers.
