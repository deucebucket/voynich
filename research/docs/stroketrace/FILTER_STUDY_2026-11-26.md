> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Filter study (2026-11-26): does preprocessing explain the tracer's missed letters?

Requested through an agent's dashboard note ([removed]). The project owner's diagnosis: the tracer misses obvious letters and lines because it preprocesses the page with a single global threshold or a plain grey pass.

**Data:** development ground truth only: `data96/gt_A.json`, `data96/gt_B.json` and `data96v2/regression.json` (13 snippets, including the project owner's two f54r regression cases). The frozen held-out set was not touched.

**Tool:** `python3 -m tools.stroketrace.v2.filter_study`. Output: `results96v2/filter_study_2026-11-26.json`.

## Findings

1. **The tracer already sees the ink.** Its ink mask (learned fusion of 24 views and 26 threshold votes, then hysteresis) covers 99.2% of the hand-traced centreline points within 2 px (minimum 94.4% per snippet). It reaches 100% on both of the project owner's regression cases (the missing leg and missing loop on f54r). A single global Otsu threshold also scores 99.4%, Sauvola 97.1% and the red-free Otsu 99.5%. The tracer is not a single global threshold: `enhance.py` already fuses background-normalised channels, CLAHE, Sauvola and Niblack, and v2 adds a U-Net.
2. **The losses happen after detection.** The v2 held-out run scores 0.74 centreline recall and 0.52 stroke recall from masks that hold about 99% of the ink. Strokes are lost when the mask is thinned and joined into strokes, and when lines are rebuilt. A better input filter cannot recover them.
3. **The ink-only mask with fold and shadow rejection** (`tools/stroketrace/inksharp.ink_only`) reduces false ink on blank parchment. The cost in recall is too high, though: best development setting recall 0.894 (minimum 0.66), precision 0.87, 5.9% false ink on blank windows, against Sauvola's 0.971 / 0.82 / 3.0%. It is **not** used as tracer input. Fold rejection is also unvalidated: there is no fold or crease ground truth. Precision counts untraced faint marks against every mask alike.
4. **The project owner's reference view** is added as a viewing layer, `redfree` (green and blue channels, flattened, CLAHE 2.5, unsharp 1.5): filters-v4, pre-rendered. It is for reading and checking. It is not the tracer's input.

## Next, if the tracer is to stop missing parts

- Score the skeleton and stroke-assembly stages on the development snippets where the mask has the ink but the strokes do not.
- Build a fresh held-out set (for example from the project owner's line-trace edits) for any change.
