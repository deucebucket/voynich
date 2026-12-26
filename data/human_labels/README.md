# Human labels (owner's labelling work)

Clean CSV exports of the labels and judgements that the project owner made by hand. Regenerate every file with `python3 data/human_labels/export_human_labels.py` (stdlib only; reads `research/`). All labels are human visual judgements; none is a reading, translation or meaning.

| Round | What | Items | Passes / raters | Agreement | CSV |
|---|---|---|---|---|---|
| R160c | Blinded BAR / HOOK gallows crop labels (p/f crops) | 400 crops | 2 passes, 1 rater, blind | repeat kappa reported 0.773, recomputed 0.7731 | `R160c/gallows_crop_labels_R160c.csv` |
| R056 | Workshop pins (kind + tags) on figure pages | 34 pins | 1 pass, 1 rater | none | `R056/workshop_pins_R056.csv` |
| R059 | Per-page plant-part counts | 37 values, 11 pages | 1 pass, 1 rater | vs agent rater A: ICC 0.996 leaves (n=10), 0.889 flowers (n=11) | `R059/plant_part_counts_R059.csv` |
| R021 | f3v count used as counter calibration | 4 values, 1 page | 1 rater | none | `R021/f3v_calibration_count_R021.csv` |
| R017 | Split-gallows cases flagged as owner-labelled | 14 cases (5 flagged) | 1 rater | none | `R017/split_gallows_cases_R017.csv` |
| R095 | Votes on font glyph variants | 28 votes | 1 rater | none | `R095/font_glyph_votes_R095.csv` |

## Not included

Sets labelled by an agent rather than the owner are excluded even when they are called "eye labels" in the repo: for example Rounds 28, 33, 41, 56 (the 1,058-entry object catalogue), 60, 61d, 100, 103, 112 and 115. Free-text notes, issue-style remarks and per-figure note links are also excluded.

## Conversion policy

- Free text (notes, bodies, comments, quotations) is dropped. Short impersonal tags are kept.
- Person names and handles never appear; the rater is the role "owner". The export script discovers rater fields from the data and does not contain any name.
- Timestamps are reduced to dates. Technical fields (scores, versions, boxes) are kept.
- Each set directory has a `README.md` with the source files, procedure, counts and the exact transformation.
