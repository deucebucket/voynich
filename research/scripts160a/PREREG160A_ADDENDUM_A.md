# Round 160a, Addendum A (locked before the Voynich evaluation)

Written 2026-11-26. At this point the preregistered segmentation (`1601_segment.py`) had run, V1-V3 had been scored and the masks inspected. **No gradient statistic, positive or negative control, or per-unit colour summary had been computed or viewed.** The only colour numbers in existence were the V2 median absolute hue and darkness differences between the pass-1 and blind masks (0.01 degrees, 0.01 L), which compare two segmentations of the same pools.

The preregistration itself is unchanged. This addendum records a gate failure and fixes the instrument once.

## What failed

- **V1 passed:** 65 of 76 nodes (85.5%) were measured. 15 pages were eligible for hops, 17 for height.
- **V2 passed:** 85% of the 20 units on the four blind pages reached IoU >= 0.5; median IoU 0.97.
- **V3 failed: 47 of 65 measured units OK (72.3%, the gate is 80%).** Scores are in `results160a/eyecheck_160a_v0.json`. The 18 FAILs break down as:
  - **misses, 11:** pale blue washes. The round-24 classifier keeps only pixels with relative chroma >= 9, so the light wash of pools such as f75v N4, f84r N4, f84v N3, f79r N9 and f80r N5 is labelled vellum and only the darker strokes count as water.
  - **pipe_or_other, 4:** f77r N11 (yellow-green pipe edge), f77v N19 (a canopy-like vessel), f83r N6 (a blue-painted tub body), f83v N13 (a sliver of the neighbouring pool plus a pipe).
  - **merged, 2:** f80r N9 (a barrel standing inside the long pool takes the pool's water through its box) and f75r N5 (a tub box overlapping the big basin).
  - **misses, 1 more:** f83r N1 (an outline round three shell tubs).

Under the preregistration alone this would give UNTESTABLE_INSTRUMENT (segmentation). The owner rules allow a merged addendum to fix the instrument before the Voynich evaluation, and this addendum does that.

## Fixes (applied to every unit, every page, every control)

1. **A1, pale-wash water rule.** Inside unit regions, a pixel is water if all of these hold:
   - it is inside the page mask;
   - its relative chroma is C >= 5, instead of the classifier's 9;
   - its relative hue is in [100, 300) degrees, the same green-plus-blue range;
   - it fails the classifier's ink rule (`ink_dL`, `ink_chroma_max`, `ink_dL_hard` unchanged);
   - it belongs to a connected component of at least `min_blob_px` = 12 pixels, the classifier's speck rule.

   The threshold 5 was picked by viewing masks on 4-5 failing pools at C >= 5 and C >= 4, with no colour statistic computed. C >= 4 picked up vellum speckle along ink lines in empty vessels; C >= 5 did not. `paintlib24.classify` is otherwise unchanged. It still supplies the relative hue, dL and C, the page mask and the vellum field.
2. **A2, vessels do not take pool water.** A vessel's region is its box minus every pixel that lies inside any pool outline on the page. Pools keep the smallest-node rule among themselves.
3. **A3, the shortcut re-threshold uses the same rule.** In the positive controls the per-pixel re-threshold after a plant uses chroma >= 5. The ink rule and the hue range [100, 300) are as before. This is a parameterised copy of R66 `sim_colour`, which hard-codes chroma >= 9. MIN_WATER stays at 150. The full-render fidelity gate applies A1 to the re-classified arrays.
4. **A4, gates re-run.** V1 and V2 are recomputed on the new masks with the same thresholds. V3 is re-scored on new overlays with the same reason codes and the same >= 80% rule. The new file `results160a/eyecheck_160a.json` is the one the evaluation reads, and FAIL units are dropped as preregistered. **If V3 fails again, the round verdict is UNTESTABLE_INSTRUMENT. No second fix is allowed.**

Everything else stays as preregistered: tests, null, Holm, effect floor, positive-control plants and gate sizes, negative controls, render gate, seeds and verdict rules. The report will give both the v0 V3 failure and the addendum result.
