# PREREG 168r: does round 168 reproduce? (and round 49's tie order; issue #694)

Sub-round id `168r`. Files: `rounds_rerun/R168r/` (this prereg, scripts, report); results `results168r/` (round key
`168r`). Written 2026-11-29 before any 168r run. scripts168, results168, scripts49, results49 are not edited.

## 1. What is examined and why

- Issue #694: the public reproduction kit's smoke run (clean export, PYTHONHASHSEED 0) reported that round 168
  does not reproduce (`std_controls.json`: one control 0.19 against 0.85 published; `work/` split scores e.g.
  20.94 vs 23.15; 4 of 5 compared files differ, 1 not produced) and that round 49's tied best keys come out in the
  other order and 5,311 values in `search.jsonl` differ.
- Code reading before any run (no numbers computed): every work file of round 168 is written by
  `scripts163/1631_proposal_v.run_pool`, which collects `Pool.imap_unordered` results in completion order. The
  published `results168/work/std_controls.json` starts with `italian_dante` although the job list starts with
  `latin_bede`, and `splits_A.json` starts `(168006, fit), (168005, fit), (168001, eval)`. Round 49's
  `491_search.py` and `490_pc.py` also append `imap_unordered` results (published `pc.json` E rows run seeds
  3, 0, 2, 1, ...). A row-by-row comparison of two correct runs therefore pairs different jobs. Hypothesis H0:
  the differences reported in #694 are this row-order effect, and every value is identical when rows are matched
  by their job key. H1: some values differ by key (genuine nondeterminism or an environment difference).
- The repo-wide determinism scan (`tools/check_determinism.py --all`, PR #746) finds no salted `hash()`,
  set-order-into-RNG or unseeded RNG in scripts168, scripts167, scripts163's pool code, scripts49, scripts119,
  lib107 (one set-iteration hit at `lib107.py:711`, a dict comprehension whose order does not reach an RNG) or
  lib10. Other `hash()` uses found (scripts51, scripts53: `hash(unit)` as a category label for mutual information;
  only equality matters) are listed in the report with an argument for why they cannot change a number.

## 2. Runs

- R168: `scripts168/1681_sdhalf_recal.py controls` then `eval`, imported unchanged, with `OUT` / `WORK` redirected to
  `results168r/runs/h<seed>/` (git-ignored), under PYTHONHASHSEED = 0, 1 and 777 (3 complete runs, 4 workers).
- R49: `491_search.py` (66 jobs) and `490_pc.py` imported unchanged with `RES` redirected, PYTHONHASHSEED 0 and 1.
- Proposal AA `scripts_aa/aa1_aa.hand_split` (iterates a set; already replaced by sorted iteration in round 170
  and rerun AAr): the split it returns for Hand 1 under PYTHONHASHSEED 0, 1, 2 (descriptive demonstration only;
  no AA number is restated here beyond what round 170 / AAr already restated).

## 3. Comparison and decision rules

- Every file is compared with the published one twice: by row position (as the kit did) and by job key
  ((name, seed) for std_controls, (seed, half) for splits, job for search, (lang, n, seed) etc. for pc rows), on
  every numeric field. Equal means |a - b| <= 1e-9 * max(1, |a|) (float summation order of a mean over rows in a
  different order is allowed to move the last bits).
- The derived results (`controls_168.json`: core gates, sd_half_v2 per metric, G1-G5, G-NC; `eval_168.json`:
  rankings, constraint counts) are compared field by field.
- Spread: for every numeric field, the max - min over the 3 R168 runs and the published value.
- Outcome wording: **REPRODUCES** if every keyed value and every derived value is equal in all runs (then the
  #694 report is a comparison artefact, and the fix is to write work files in key order); **DOES_NOT_REPRODUCE**
  if any derived value differs, in which case the source is located and fixed in a new copy, the copy is rerun under
  the same 3 hash seeds, and the sd_half_v2 recalibration is restated from the fixed copy. The same rules apply to
  round 49 (its verdict file `verdict.json` and `tables.md` are the derived results).
- Fix in a new copy either way: `rounds_rerun/R168r/ordered_pool.py` (a `run_pool` that returns rows in job order)
  patched into the imported modules for the confirmation run under PYTHONHASHSEED 0, so that work files are
  byte-comparable; its derived results must equal the unordered runs'.

## 4. Downstream

If round 168 reproduces, its `sd_half_v2` and the convergence text that leans on it stand with respect to #694.
Round 168's eval stage reads the stored M4c / M5c (rounds 154 / 157a) values, which are not reproducible
(issue #684): any ranking line that involves those entries is restated from reruns 154r / 157ar, not here.

## 5. Runtime

About 30-60 min per R168 run and 25-40 min per R49 run on 4 workers at nice 10 (load-dependent).
