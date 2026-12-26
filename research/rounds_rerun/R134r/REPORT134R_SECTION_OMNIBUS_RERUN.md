# Rerun 134r: section/register omnibus (rounds 77b/134), rule 10 (C8)

- Preregistration: `PREREG134R_SECTION_OMNIBUS_RERUN.md` (PR #696, merged before any Voynich number).
- Scripts: `rounds_rerun/R134r/`. Results: `results134r/eval_134r.json` (validated: every cached job record complete, full draw counts).
- Built on `lib_r10`: transcriptions ZL (primary), IT, RF; bifolium-block permutation nulls at b=1 and b=2 bifolia per block; controls on 30 independent streams each; within-hand contrasts to separate section from scribe.
- No meanings. Numbers against controls only.

## Verdict: BLIND

The pooled section contrasts reproduce round 134, but the bifolium-block null is not certified: controls whose text drifts with page position produce false positives far above the prereg limit.

## Voynich

Pooled cells (ZL; all 8 pass Holm; IT and RF agree):

| Contrast | z (b=1) | z (b=2) |
|---|---|---|
| herbal A vs stars B | +6.35 | +6.05 |
| biological B vs herbal A | +4.78 | +4.22 |
| biological B vs stars B | +3.35 | +2.57 |
| herbal A vs herbal B | +3.45 | +3.47 |

Hand held fixed:
- Hand 2, herbal B vs biological B: z +2.93, p 0.006, Holm 0.018 (IT +4.52, RF +3.56). All of Hand 2's herbal blocks precede its biological blocks in the manuscript, so this contrast cannot be separated from writing order.
- Hand 1 (herbal A vs pharmaceutical A): z +2.2, labelled underpowered in advance.
- Hand 3: not computable at bifolium scale (one-unit cells). At b=2, Hand 2's permutation floor is 2/41 (descriptive: z +2.19, p 0.032). Page-unit sensitivity (liberal, exploratory): Hand 2 z +5.50, Hand 1 +1.99, Hand 3 stars B vs herbal B +2.22, Hand 3 stars A vs B -0.34.

## Controls and gates (why BLIND)

- The original's own unplanted single-table generator flags false positives in 53% (b=1) and 67% (b=2) of 30 streams pooled (the original round used a single stream); 17% within Hand 2.
- Within Hand 2: lib_r10 Timm generator 17%, Dante 13%.
- The two halves of stars B differ (p 0.016-0.036), so the within-cell halves negative control fails as a gate.
- Power: a 25% vocabulary-shift plant is detected 30/30.
- Control z distributions: single-table streams average z ~2 (max 4.6). Herbal A vs stars B (6.35/6.05) exceeds every negative seed; biological B vs herbal A sits at the edge of that range; biological B vs stars B and herbal A vs herbal B fall inside it; the Hand 2 contrast (2.93) falls inside the range of the Timm and single-table streams.

## Grade and constraint impact

Partial Support (the joint curated R125/R134 "Holds" should drop to Partial Support). C8: section and register contrasts reproduce, but at bifolium scale they are not certified against controls that drift with page position. With hand fixed, a contrast survives only in Hand 2 and is confounded with writing order; round 170 independently found C8 holding inside Hand 2 and blind in Hand 1.
