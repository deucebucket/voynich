# Text row ↔ ZL line map, version 1 (`line_zl_map.v1`)

Built for stroketrace v2 (`docs/stroketrace/V2_PLAN.md`, step 6), on 2026-11-22. It is a geometry and identification aid. It makes no reading or meaning claim.

## Files

| File | Content |
|---|---|
| `line_zl_map.v1.json` | Per page: the frame, every ZL paragraph line with its row, and the unmapped rows and lines |
| `line_zl_map.v1.tsv` | One row per mapped ZL line (3,460 rows) |
| `../../tools/stroketrace/v2/zlmap.py` | The code (docstring = method) |

**Rebuild:**

```
VOYNICH_ROOT=<main checkout> python3 -m tools.stroketrace.v2.zlmap --images library/manuscripts/voynich/source \
    --traces results96/stroketrace --out data96v2/line_zl/line_zl_map.v1.json
```

The rebuild needs the git-ignored `results17/cache/dark/`, `var/round46/models_crnn/voy/best.pt`, `ledger/sources/voynich_nu_transliterations/ZL3b-n.txt` and the round-96 page traces.

## Method (short)

1. **Rows from the traced ink.**
   - Centreline points of the traced strokes are placed in the deskewed frame of the page's round-17 darkness map.
   - That frame is x' = x cos t + y sin t, y' = −x sin t + y cos t + ty. `theta` and `ty` are stored per page, so page pixels map exactly.
   - Rows are the peaks of the y' profile of text-sized strokes. Long strokes (drawings) are excluded, and ascenders and descenders are down-weighted.
2. **OCR signature.**
   - Each row is cut from the darkness map exactly as round 46 cut its line images, and read by round 46's CRNN.
   - CER is computed against the page's ZL3b paragraph lines (locus `?P?`) in round 46's unit alphabet.
3. **Alignment.** A monotone DP aligns the rows (top to bottom) with the ZL lines (in transcription order).
   - Matching a row to a ZL line costs its CER.
   - Skipping a row costs 0.75 (a drawing row or stray ink).
   - Skipping a ZL line costs 0.9.
4. **±1 check.** Every mapped line carries its CER against ZL n−1, n and n+1 (`cer_prev`, `cer`, `cer_next`) and `margin` = min(CER n±1) − CER n.

## How to use it

- Trust a line when `status == "ok"`: CER n < 0.6 and margin ≥ 0.1.
  - 3,142 of 3,605 ZL paragraph lines on the 171 mapped pages (87 %) are ok.
  - "weak" lines are mapped by the alignment but are not distinct from their neighbours. Typical causes are short label-like lines, lines beside drawings, and faint lines.
- `cy`, `x0`, `x1` and `pitch` are in the frame above, in full-resolution pixels of the darkness map.
  - To get page pixels: x = x' cos t − (y' − ty) sin t, y = x' sin t + (y' − ty) cos t.
- `r17_id` and `r17_shift` compare each line with round 17's mapping (`results22/work/voynich_manifest.json`, same frame, nearest manifest row within 0.4 pitch).
  - They are filled only where the round-17 darkness map exists: 147 pages. On the other 24 pages the frame was rebuilt with round 17's own `build_darkness`, at the deskew angle of the page's automatic line geometry, and no round-17 rows exist.
  - `r17_shift = ZL n − round-17 id`.

## Findings against round 17

Counted over "ok" lines only.

**Whole-page shift of +1 or −1** (the mapping is off by one line on most of the page):

| Page | Shift | Shifted ok lines / ok lines |
|---|---|---|
| f31r | +1 | 8 / 10 |
| f35r | +1 | 8 / 10 |
| f49r | −1 | 18 / 21 |
| f57r | +1 | 10 / 11 |
| f29r | +1 | 5 / 9 |

f29r is new. Round 46's page-level test (summed CER, threshold 0.15) did not flag it.

**Local shifts inside a page** (a few lines off, the rest right):

| Page | Shifted ok lines / ok lines |
|---|---|
| f6v | 6 / 17 |
| f22v | 5 / 16 |
| f9v | 5 / 12 |
| f34r | 2 / 5 |
| f87v | 2 / 9 |
| f16v | 1 / 11 |
| f115v | 1 / 42 |

**Missing row:** f54r line 11, the @165 row, at frame y' 2794.5, CER 0.02. Round 17 has no row there. Its rows 9, 10 and 12 are correct (CER 0.00, 0.00, 0.10).

**Agreement with round 46** (`results46/line_shift46.json`, its 90 pages): the page-level verdict is the same on 89 of 90 pages. The exception is f29r (above).

## Not mapped

36 ZL page ids have no image under that id in `library/` (`not_mapped_pages` in the JSON). They are foldout panels scanned as whole sheets, plus f88v, f94v, f100v, f101r and fRos. Their 525 ZL paragraph lines are not mapped.

## Limits

- **Recogniser:** round 46's CRNN has a high CER on hard lines (see `REPORT46`). The map rests on relative CER (n against n±1), not on the reading. It is a line identifier, and a weak one where neighbouring lines are short or similar.
- **Two-column rows:** text that runs on both sides of a drawing at the same height forms one row, which matches ZL's single line.
- **Versioning:** the traces used are round 96 v1's. A later version (v2 traces) will be `line_zl_map.v2.*`. This file will not be edited in place.
