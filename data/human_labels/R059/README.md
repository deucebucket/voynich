# R059: owner per-page plant-part counts

**What was labelled.** Counts of drawn plant parts (`flowers`, `leaves`, `knots`, `roots`, `petals`) on 11 herbal pages (f1v, f2r, f2v, f4v, f5r, f6r, f6v, f7r, f8r, f8v, f9r), made by the owner in the workshop dashboard. 37 page/part values.

**Why.** Round 59 tests whether plant-part counts track text layout measures. The owner counts are the primary source where present; a second rater (agent A) counted the remaining pages.

**Procedure as documented.** `research/scripts59/PREREG59_PLANT_COUNTS.md` (section "Sources and priority") and `research/scripts59/REPORT59_PLANT_COUNTS.md`. One annotator (the owner), workshop `page_measurements` table, latest non-null value per page and field. Not blind. The preregistration fixes how some values were taken from the accompanying notes: the `roots` values come from root counts written in the notes, a note saying "no knots" counts as 0, and f4v `leaves` is the final value 29 (sensitivity: 67, read as per-vine counts). The notes themselves are free text and are not exported.

**Agreement (as reported).** Rater A versus the owner counts, in `research/results59/agreement.json` (`A_vs_<owner>`): leaves n=10 ICC(2,1, log1p) 0.996; flowers n=11 ICC 0.889; petals n=1 (not computed). The kit does not recompute these (the second rater's per-page data is a different file).

**Used by.** Round 59 (Tests A and B), and as a reference in Round 21's counter calibration (see `../R021/`).

**Source.** `research/results59/counts.json`, the per-page dictionary that follows the key `missing_in_raterA` (named after the owner in the repo).

**File.** `plant_part_counts_R059.csv`: `page`, `part`, `count`. Dropped: nothing except the rater name (role: owner); no timestamps are stored in the source.
