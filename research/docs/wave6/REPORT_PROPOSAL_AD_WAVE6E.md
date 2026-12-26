# Report: Wave 6E Proposal AD — Cross-Codex Paleographic Calibration (Inventory Check)

Preregistration source: Proposal AD in PREREG_WAVE6_TEST_PROPOSALS.
Tasking: NEXT_TASK_AE4_AND_PROPOSAL_AD (Track 2), inventory first;
pause and report the exact gap if fewer than 30 dated hands have
36 or more visually audited single-glyph ink crops ready.

## Verdict: NOT READY — 6 of 30 dated hands ready

The calibration run was not started. The reference panel Proposal
AD is defined on does not exist at the required scale, and the
outgroup control panel does not exist at all. This note is the
inventory the tasking asks for.

## Ready now: the Round 153 panel (6 dated hands)

Round 153 (Proposal H) built exactly the kind of asset AD needs,
at one fifth of the required count. Six internally dated
1350–1454 IIIF codices, each with 36 visually audited single-glyph
ink crops (audit sheet: results153/six_dated_hands_glyphs.png;
folios in var/r153/):

| Codex | Date | Crops |
|---|---|---|
| Zürich Rh. 15 | c. 1375 | 36 |
| Frauenfeld Y 12 | 1407 | 36 |
| St. Gallen 794 | 1422 | 36 |
| Basel F IV 44 | c. 1425 | 36 |
| Penn LJS 419 (Erbario) | c. 1430 | 36 |
| St. Gallen 625 | 1454 | 36 |

Also present but not countable toward the 30: the same-codex
f116v set (40 crops; it is Voynich material, not a dated control
hand) and Round 117's 12 pre-1500 control hands. The Round 117
pool entries are type/font-level controls used for the MDL
baseline (the N = 19 pool = 12 Round 117 controls + 6 dated hands
+ f116v); they are not audited ink-crop sets extracted from dated
IIIF codices, so they do not meet AD's readiness definition.

## Candidate witnesses identified but not crop-ready

The Prompt 20 sweep verified seven additional internally dated
manuscripts with IIIF availability, two with manifests verified
live at the time: BAV Pal. lat. 1369 (dated 1444 in the Saturn
medallion, f.144v) and St. Gallen Cod. Sang. 756 (eclipse table
1422–1462). The remainder were not all verified as cursiva or
bastarda hands, and none has a crop set. Crediting all seven as
future panel members, the reachable total is 13 of 30.

## Outgroups: none ready

AD's controls require non-European / non-cursive outgroup scripts
with the same crop treatment (30/30 separation). No audited
ink-crop outgroup panel exists anywhere in the repository. The
Round 165 panel contains non-European material, but as text
corpora for the statistical battery, not as glyph ink crops; it
cannot serve as the AD outgroup control.

## The exact gap

1. Dated panel: 24 more internally dated 1350–1454 cursiva or
   bastarda codices, each needing folio selection, IIIF image
   retrieval, extraction of at least 36 single-glyph ink crops,
   and a visual audit pass of the kind Round 153 documented
   (crisp single-letter ink, no rulings or paint). Seven
   candidates are already identified; at least 17 further codices
   must be sourced and verified as dated and in-scope.
2. Outgroup panel: a non-European / non-cursive crop set built
   to the same standard (at least 36 audited crops per script,
   enough scripts to make a 30/30 separation statement
   meaningful).
3. Only then: lock PREREG_AD_WAVE6E and run fixed-orientation
   D_reg with the K = 6 stroke-onset MDL against the
   WINDOW_CALIBRATED gate.

This is a data-building programme measured in codices, not a
scoring run. Nothing in the measurement machinery is missing:
Round 153's pipeline (1531_proposal_h_gothic_stroke_onset.py)
already performs crop extraction, the K = 6 MDL and the
ink-skeleton shares on a panel of exactly this shape.

## Evidentiary boundaries

Firmly documented: the six-hand panel's composition, dates and
crop counts (REPORT153_PROPOSAL_H_GOTHIC_STROKE_ONSET.md,
results153/eval_153.json, var/r153 folio images); the nature of
the Round 117 pool (PREREG153, section T3a); the Prompt 20
witness list and which of its manifests were verified live; the
absence of any further audited crop collections or ink-crop
outgroups across the worktrees searched.

Not claimed: any statement about whether the WINDOW_CALIBRATED
gate would pass at 30 hands. Round 153's six-hand result (Voynich
real-ink crops nearest Frauenfeld Y 12, 1407, at d = 0.017) is a
six-hand measurement; Proposal AD exists precisely because six
hands cannot carry the calibration claim, and this note does not
extend it.
