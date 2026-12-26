# Report: Wave 6D Proposal AC — Tracer v2.5 Held-Out Validation (Readiness Check)

Preregistration source: Proposal AC in PREREG_WAVE6_TEST_PROPOSALS.
Tasking: NEXT_TASK_AE3_AND_PROPOSAL_AC (Track 2), which instructs a
readiness check first and a pause before scoring if fewer than 15
adjudicated fresh snippets exist.

## Verdict: NOT READY — the fresh held-out set does not exist yet

The validation was not run. The set Proposal AC is defined on has
not been collected, and scoring v2.5 on the existing held-out set
would break the repository's own single-run rule. This note records
the gap precisely so the set can be built in the Workshop.

## What Proposal AC requires

1. About 20 NEW 240x90 px snippets, traced independently by two
   annotators and adjudicated before v2.5 parameters are locked,
   on pages that are neither development, held-out, nor
   synthetic-background pages (per V2_5_STROKE_ASSEMBLY.md section
   7, Option A), stratified over hands and conditions.
2. Frozen human line-trace repairs as line_zl_map.v2.tsv.
3. Synthetic quill positive controls and blank-parchment /
   fold-shadow negative controls.
4. One preregistered run of v2.5 vs shipped v2.3.1 with
   2,000-resample cluster bootstrap against the SHIP_V2_5 gate.

## What actually exists (verified 2026-11-27)

1. The existing held-out set (data96v2/gt_heldout.json, stroke
   worktree) holds 46 adjudicated snippets, 702 strokes, 189
   junctions, selected under V2_PLAN section 1 with the note
   "Never used for tuning." It was, however, already scored once:
   results96v2/heldout/heldout_eval.json is the completed held-out
   evaluation of the shipped rungs. V2_5_STROKE_ASSEMBLY.md section
   7 states the consequence in plain terms: the one-time held-out
   set has been spent, and re-scoring it would break the
   single-run rule in V2_PLAN.md. It also states that v2.5 was
   chosen and measured on development and synthetic data only
   (V2_5_SELECTION.md; results96v2/v25/final_comparison.json covers
   dev and the synthetic test25 tiles, never the held-out set).
   So the 46 snippets are neither fresh nor available for AC.
2. No fresh double-traced snippet set exists anywhere in the
   repository. Searched: all worktrees for line_zl_map.v2.*,
   snippet collections, and ground-truth files beyond
   gt_heldout.json. data96v2/trace_tasks.v2.json and its report are
   recut (box adjustment) tasks, not new tracings.
3. line_zl_map.v2.tsv does not exist. Only v1 exists
   (data96v2/line_zl/, 3,460 rows). The v2 map is produced by
   tools/stroketrace/v2/apply_line_edits.py from the workshop's
   human line edits; the workshop database currently holds 5
   line_edit records. Five line edits are not a frozen repair set
   paired with a fresh snippet collection.
4. The v2.5 rung itself exists and is fully specified
   (prob mix, graph v21, paint, centre, hair, end_extend,
   leg_prune; end_ext_w 0.6, centre_t 0.4, leg_w 1.0, leg_p 0.7),
   and the scoring machinery exists (tools/stroketrace/v2/
   eval_heldout.py with paired cluster bootstrap; eval_synth.py
   and synth2.py for the synthetic controls). Nothing on the
   measurement side is missing. The missing piece is the data.

## Count against the tasking threshold

Fresh adjudicated snippets available for AC: 0. Threshold to
proceed: 15. The gap is the whole set.

## What would close the gap

Either of the two routes the repository itself specifies in
V2_5_STROKE_ASSEMBLY.md section 7:

- Option A: trace about 20 new 240x90 px snippets under
  TRACING_GUIDE.md with two independent tracers and adjudication,
  on pages outside the dev, held-out and synthetic-background
  pools, stratified over hands and over clean / faded / paint /
  drawings conditions. Freeze the set and its sha256 before any
  scoring.
- Option B: use the user's own later corrections (workshop
  line traces and "Mark wrong" edits), restricted to corrections
  made after the v2.5 commit on pages not used in its
  development, frozen the same way. At present only 5 line_edit
  records exist, so this route also needs more input before it
  reaches 15 adjudicated items.

Once a frozen set of at least 15 (target about 20) exists, the
run itself is mechanical: generate line_zl_map.v2.tsv with
apply_line_edits.py, run the synthetic quill and blank-parchment /
fold-shadow controls, then the single preregistered
eval_heldout-style comparison of v2.5 vs v2.3.1 against the
SHIP_V2_5 gate (centreline F and stroke recall 95% CI strictly
above 0; parchment false-positive increase <= 0.01). Note for the
future preregistration: V2_PLAN's own ship rule differs in detail
from the proposal's gate (it allows a centreline F CI lower bound
of -0.01 and adds a no-condition-drop clause); which gate governs
should be fixed in the AC preregistration before the set is
scored, not after.

## Evidentiary boundaries

Firmly documented: the contents and provenance of
gt_heldout.json, the existence of the completed held-out
evaluation, the absence of any fresh snippet set or v2 line map
across all worktrees, the 5 line_edit records in the workshop
database, and the v2.5 configuration and selection record.

Not claimed: any statement about whether v2.5 would pass or fail
on a fresh set. No held-out scoring of v2.5 has been performed by
anyone, and none was performed for this note.
