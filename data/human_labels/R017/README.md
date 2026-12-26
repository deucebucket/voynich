# R017: split-gallows cases flagged as owner-labelled

**What was labelled.** The owner marked split-gallows spans (a gallows bridge drawn across text, transcription codes `c@132` / `c@133`). Round 17 lists all 14 lines carrying such a code, and flags which ones the owner labelled (5 of 14). The flag is the only human field; the other columns come from the ZL transcription.

**Why.** Round 17 reports the spans as a description (7 cases with both halves). A detector check on them failed. Treat this as a small descriptive set, not a test.

**Procedure.** One annotator (the owner), not blind, no repeat. Authorship is determined from the flag in the source file (a key whose name starts with `labelled_by_`). No agreement statistic.

**Source.** `research/results17/split_gallows.json` (`cases`); report `research/scripts17/REPORT17_GALLOWS_STROKES.md` section 12 (no separate preregistration exists for this part).

**File.** `split_gallows_cases_R017.csv`: `locus` (folio.line), `zl_reading` (transcription string with split codes), `has_left_half`, `has_right_half` (0/1), `labelled_by_owner` (0/1). Dropped: all detector and corpus analysis fields.
