# R14 opener demo: a lib_r10 worked example (not a preregistration of a round)

This file shows how `rounds_rerun/TEMPLATE/PREREG_TEMPLATE.md` is filled for one cheap high-priority rerun from
the scope review (round 14, "Rare words, names, titles, key indicator", `rerun_cost` cheap, priority high).
It exists to demonstrate the harness. **No verdict is claimed, no REPORT is written, and the CI-scale output is
marked `"pilot": true`.** A real rerun copies the template to `scripts14r/`, merges the prereg first and runs the
full counts.

## 1. What is rerun

- Original: `scripts14/REPORT14_RARE_WORDS.md`, headline C1: paragraph-first once-only share 0.490 against a
  within-page null of 0.146 (z +29.4), one transcription (ZL via lib10), one carving, 30 seeds, single-draw
  planted controls, a 3-of-4 reversal gate.
- Scope-review `rerun_what` (round 14): "Opener once-only rate on RF, IT and v101 transcriptions and 2 carvings;
  200+ shuffle seeds with saved draws; 30 seeds per planted control at 100/50/25/10%; replace the 3-of-4
  reversal gate with all four; add encrypted-Latin and Timm controls".
- Statistic: round 14's `once` at position `P_first` (`scripts14/positional/profile.py`): share of
  paragraph-first words whose type occurs once. Companion: `len` (mean units per paragraph-first word).
  Type counts are taken inside each stratum.

## 2. Rule-10 checklist as the demo fills it

- Transcriptions: zl, it, rf, gc, cd, fg (all six IVTFF files; coverage table in `out/demo_ci.md`).
- Carvings: glyph, s3, stolfi, raw (EVA files); raw only for gc / cd / fg (the others are marked n/a).
  Spaces: split and merge.
- Strata: all, per hand, per Currier language, per section; strata under 500 tokens are reported, not tested.
- Controls: Bede, Caesar, Dante, Decameron (matched skeleton), encrypted Latin (seed 1), Timm fake (seed 8),
  within-page shuffled Voynich (seed 20261117), all from one `controls.load_set` call per block.
  Expected: none of them shows a paragraph-opener once-only excess (the language texts' paragraph starts on
  the pseudo skeleton are arbitrary words; the Timm fake has no paragraph vocabulary; the shuffle is the null).
- Null: within-page word shuffle. Full: 1,000 draws per Voynich cell (p-values), 200 per control. CI: 20 / 20.
- Positive control: round 14's `inject_titles` (mode replace) at 10, 25, 50, 100% of paragraph starts in a
  within-page-shuffled ZL text, 30 seeds each; detected when z > 4 against a within-page null (200 draws full,
  20 CI). False-positive rate from effect 0 and from each language / encrypted / Timm control on the same seeds.
- Sample size: for every ZL stratum, paragraph starts needed for 90% power from this run's z
  (`power.n_for_power_from_pilot`).
- Gates (each on its own, every run recorded): every control |z| < 4 for once_pi in stratum "all" of every
  transcription x carving x spaces block; planted titles at 25% detected in >= 90% of seeds; false-positive
  rate <= 0.10.
- Holm over every Voynich cell of the grid.
