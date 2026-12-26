# R021: owner count of plant f3v (calibration reference)

**What was labelled.** One page (f3v): the owner's count of leaves 6, flowers 2, knots 7 (total 15). The same file holds the automatic counter's result for comparison (6, 1, 5; total 12), which is not a human label and is not exported.

**Why.** Round 21 used this count as the single development reference for its plant-part counter (`research/results21/criteria_amendment_1.json`, `research/results21/hand_counts.json`, `research/scripts21/REPORT21_PLANT_KEY_READ_ORDER.md`). The other validation pages in `hand_counts.json` were counted by the round's agent and are not exported.

**Procedure.** One annotator (the owner), one pass, not blind. No agreement statistic. Human authorship: the repo's `dev_reference` entry names the source as the owner's count.

**Source.** `research/results21/counter_validation.json`, `f3v_calibration` (the entry that is not `auto`).

**File.** `f3v_calibration_count_R021.csv`: `page`, `part`, `count` (4 rows).
