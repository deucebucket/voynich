# lib_r10: the rule-10 rerun harness

A shared package so that past rounds can be rerun at full scope, cheaply and the same way every time. It was
built after the scope review of all round entries (`var/reviews/rounds/ALL_ROUNDS_SCOPE_REVIEW.tsv`, B01-B06):
the same failures recurred (one transcription, one carving, few seeds, single-draw planted controls, no
hand / Currier / section split, no saved null draws, two to four of the five standard controls). Each module
removes one of them. Reruns use lib_r10; new rounds may too.

Pure Python 3 + numpy, no network. Import it from the repo root:

```python
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # repo root
from lib_r10 import transcriptions as T, carvings as C, controls as K, strata as S
from lib_r10 import nulls as N, power as P, gates, results as W, fixhash
from lib_r10.frame import Frame
```

## Modules

| Module | Provides | Rule it enforces |
|---|---|---|
| `transcriptions` | `load(tid, view, carving, spaces, illegible)` for zl, it, rf, gc, cd, fg (IVTFF) and lib10, in the lib10 token format with page / line / paragraph / hand / Currier / section; `coverage_report()` | more than one transcription |
| `carvings` | `carve(word, carving, alphabet)`: glyph (corpus 10b, standard), glyph10, s1 / s2 / s3 (round 8), stolfi (round 114), raw | more than one carving |
| `controls` | `load_set(...)`: Voynich + Bede, Caesar, Dante, Decameron, encrypted Latin, Timm fake, within-page shuffled Voynich, identical processing, equal token counts; `build_controls` writes data10-compatible corpora to `data_r10/` | all five standard controls (rules 1, 5) |
| `frame` | `Frame`: numpy view of a token list; permutations in well under 1 ms per draw | makes 1,000-draw nulls affordable |
| `nulls` | `run_null` (>= 200 seeds default), `permutation_test` (>= 1,000), `summarize`, `empirical_p`, `holm`; every draw kept as `null_values` | rule 3, rule 10 nulls |
| `strata` | `run_grid(stats, transcriptions, carvings, spaces, axes)`: every cell with its controls cut to the same pages-shape; Holm over the whole grid; `table()` | strata, Holm over everything |
| `power` | `power_curve` (planted effect, >= 30 seeds per effect, false-positive rate from effect 0 and from negatives), `n_for_power_from_pilot / _mean / _proportions / _from_curve` | rule 2, rule 10 power |
| `gates` | `GateSet`: every named control on its own, every run recorded; `k=`, `min_pass=`, `any_of`, `best_run` raise | no k-of-n, no best run |
| `results` | `document`, `validate`, `write` (schema `lib_r10/results/v1`), tools/ledger compatible; refuses fewer than 200 / 1,000 draws unless `pilot=True`; refuses to overwrite | saved draws, ledger-testable |
| `fixhash` | `stable_hash`, `stable_bit`, `stable_mod`, `stable_seed`, `stable_rng` (BLAKE2b; identical across processes) | determinism (issue #684) |

## Data it needs

- `data10/corpora10.json`, `corpora10b.json`, `full_texts10.json` (lib10; the two corpora files are gitignored, a
  worktree symlinks them to the main checkout as the other worktrees do).
- `ledger/sources/voynich_nu_transliterations/` (not in git). Fetch the IVTFF files ZL3b-n.txt, IT2a-n.txt,
  RF1b-e.txt, GC2a-n.txt, CD2a-n.txt, FG2a-n.txt from https://www.voynich.nu/transcr.html into that folder, or
  restore it from `[private backup location]`. In a worktree: `ln -s <main checkout>/ledger/sources ledger/sources`.
  `LIB_R10_SOURCES=/path` overrides the location. FSG.txt and voyn_101.txt are the pre-IVTFF originals of fg and gc
  and are not loaded.
- `data_r10/controls_r10.json` (gitignored, 29 MB): `python3 -m lib_r10.build_controls`. `data_r10/manifest_r10.json`
  (tracked) holds each stored corpus's sha256, the substitution key, the seeds and the digest of every
  transcription's matched control set.

## Transcription coverage (against lib10 corpus 10b; `T.coverage_report()`)

| id | alphabet | pages | lines | running tokens | paragraph starts | ref pages | ref lines | same word count on shared lines | same words | A/B, hand, section agree |
|---|---|---|---|---|---|---|---|---|---|---|
| lib10 (ref) | EVA | 227 | 5,385 | 35,070 | 740 | | | | | |
| zl | EVA | 227 | 5,385 | 34,977 | 739 | 1.000 | 1.000 | 0.999 | 0.996 | 1.000 |
| it | EVA (Takahashi) | 225 | 5,215 | 34,411 | 769 | 0.991 | 0.968 | 0.754 | 0.907 | 1.000 |
| rf | EVA (RF1b) | 227 | 5,385 | 34,625 | 739 | 1.000 | 1.000 | 0.774 | 0.842 | 1.000 |
| gc | v101 | 226 | 5,367 | 36,658 | 774 | 0.996 | 0.997 | 0.668 | (other alphabet) | 1.000 |
| cd | Currier | 131 | 2,196 | 16,088 | 230 | 0.577 | 0.408 | 0.652 | (other alphabet) | 1.000 |
| fg | FSG | 202 | 4,060 | 33,002 | 728 | 0.890 | 0.754 | 0.618 | (other alphabet) | 1.000 |

Notes. ZL with `illegible="strip"` (delete `?` first, as lib10's HF source did) reproduces lib10 corpus 10b on
every field of every token (35,070 running tokens) except the paragraph id of 14 tokens that lib10 leaves outside
any paragraph; the default `illegible="drop"` leaves the 93 running words that contain `?` out instead. Page
metadata comes from each file's IVTFF page header ($L, $H, $I) and agrees with lib10 on every shared page. RF has
no `<%>` paragraph markers, so its paragraph starts are taken from ZL by locus. Currier (cd) covers 41% of lines
and FSG (fg) 75%: their strata are smaller and some fall under the minimum size.

## Carvings

`glyph` is corpus 10b's tokenizer (`lib10.tokenize(w, "10b")`). `s1`, `s2`, `s3` are copied from
`scripts8/81_segmentation.py` (importing it would run round 8) and tested against that file's own `tokenize`.
`stolfi` calls `scripts114/lib114.stolfi_carve`. `raw` makes every character a unit. Rare-glyph codes `@NNN;` are
one unit `@NNN` in every carving. EVA carvings on gc / cd / fg raise `carvings.NotApplicable`, and grids mark those
cells n/a. The space policy is a separate axis: `spaces="split"` (lib10) or `"merge"` (uncertain spaces joined).

## Controls

| Corpus | Built by | Seed | Notes |
|---|---|---|---|
| latin_bede, latin_caesar, italian_dante, italian_prose | `lay_on_skeleton`: data10 full texts, first N words, Voynich skeleton with pages in seeded order | 10101-10104 | On the round-10 skeleton it reproduces data10 byte for byte (tested). Carries `sk_pg / sk_cu / sk_hd / sk_se` of the skeleton page |
| latin_encrypted | `lib10.substitution_encrypt(latin_bede, seed=1)` | 1 | key in `manifest_r10.json` |
| timm_generated | `scripts23/sf23/nulls.timm_tokens` (the round-1 generator), on the Voynich tokens of the call | 8 | same skeleton and metadata as the Voynich |
| voynich_shuffled | `lib10.shuffle_tokens(voynich, "within_page", seed)` | 20261117 | page word bags kept |

The stored corpora in `data_r10/controls_r10.json` follow `scripts102/lib102.py` exactly (encrypted Bede on the
data10 skeleton, N 34,873; Timm and shuffle from corpus-10b `voynich_running`, N 35,070). `load_set` builds the
same controls for any transcription, carving, space policy or stratum on the fly (deterministic; digests in the
manifest). The carving is applied to the Voynich-derived corpora; language controls keep letters unless
`carve_controls=True`.

## A rerun in four calls

```python
cells = S.run_grid({"r14": stat}, transcriptions=("zl", "it", "rf", "gc", "cd", "fg"),
                   carvings=("glyph", "s3", "stolfi", "raw"), spaces=("split", "merge"),
                   axes=("all", "hand", "currier", "section"), n_seeds=1000, control_seeds=200)
curve = P.power_curve(plant, detect, base, effects=(0.1, 0.25, 0.5, 1.0), n_seeds=30, negatives=neg)
G = gates.GateSet("14r"); G.record("NC latin_bede |z|<4", passed=..., value=z, threshold="|z| < 4", run="zl/glyph")
W.write("results14r/eval_14r.json", W.document("14r", "scripts14r/PREREG14R_X.md", cells, power={"pc": curve},
                                                gates=G.verdict()))
```

A statistic takes a `Frame` (fast) or a token list and returns a float or `{name: float}` (one permutation then
serves every name). `rounds_rerun/TEMPLATE/` has the prereg template (rule-10 checklist) and a script skeleton;
`rounds_rerun/r14_opener_demo/` is a worked example.

## Results schema and tools/ledger

Each cell holds `transcription, carving, spaces, view, stratum, statistic, n_items, observed, null_mean, null_sd,
z, ratio, p_emp, p_floor, p_holm, holm_family_size, direction, n_seeds, null_kind, seed0, null_values` and
`controls {name: same record}`; the document adds `round_id, prereg, pilot, created, git_commit, config, power,
gates, runtime, notes`. tools/ledger reads `observed + null_mean + null_sd + n_seeds` as a Numbers record and
`null_values` as a Null Draws set (`test_results_strata.TestSchema.test_ledger_reads_it` runs the ledger's own
readers). The ledger reads only tracked `results*/` files: a real rerun writes `results<N>r/` (round key `<N>r`)
and needs its README row and `docs/ledger/grades.tsv` grade like any round. Pilot and demo output stays outside
`results*/`. Keep each draw list at 5,000 or fewer and each file at 3,000 cells or fewer (ledger reader limits);
shard by transcription if a grid is larger.

## Determinism (issue #684)

`fixhash` replaces Python's salted `hash()`. `rounds_rerun/r154_r157a/facet_keys_fixed.py` is a corrected copy of
`scripts154/1541_m4_lexicalized_barcode._balanced_facet_keys` (stable_bit in place of `hash() % 2`) with
`patch(module)` for the R154 / R157a reruns. scripts154 and scripts157 are unchanged. The test starts three Python
processes with different `PYTHONHASHSEED` and checks that they agree.

## Tests

```
python3 -m unittest discover -s lib_r10/tests -t .
```

stdlib unittest, about 30 s on one core. Tests that need data not in git skip themselves when it is missing.

## Runtime (from the demo, for scheduling reruns)

`rounds_rerun/r14_opener_demo/run_demo.py --scale ci --calibrate` (summary in `out/demo_ci_summary.json`,
table in `out/demo_ci.md`). Grid: 6 transcriptions x 4 carvings x 2 space policies (30 applicable blocks, 6 x 3
EVA-only cells n/a), 15 strata per full transcription, 2 statistics, 7 controls: 912 cells, 792 tested. Measured on
the shared 16-core machine under heavy load (load average 20-35), one core, nice 10:

| Stage | CI scale (20 / 20 draws, 20-draw detection nulls) | Full counts (1,000 Voynich / 200 per control; 200-draw detection nulls) |
|---|---|---|
| Grid, per transcription x carving x spaces block | 4-35 s (varies with machine load) | 181 s measured on zl/glyph/split (calibration) |
| Grid, all 30 blocks | 625 s | about 86 min projected |
| Power curve, 7 effects + effect 0 + 6 negatives, 30 seeds each (420 detection runs) | 613 s | about 33 min projected |
| Total | about 21 min | **about 2 h on one core** |

Blocks are independent, so a rerun can split them across processes (`run_grid(..., transcriptions=(tid,))` per
worker, then `strata.apply_holm` over the merged cells); on 8 free cores a full-scope round of this kind takes
roughly 15-20 minutes. A statistic slower than a bincount scales with its own cost per draw:
time per block = load (about 7-10 s) + draws x seconds per draw, summed over strata and the 8 corpora.

What the demo showed about planning:
- **Holm needs far more draws than rule 10's floor.** An empirical p cannot go below 1 / (n + 1). The demo's
  family of 792 cells needs n >= 15,840 draws before any cell can pass Holm at 0.05
  (`nulls.draws_for_holm`); every CI cell is flagged `holm_floor_blocked`. Either plan the draws for the family,
  keep the family small (do not cross a carving-invariant statistic such as once_pi with carvings; the demo does,
  as a check that the axis is invariant), or quote the parametric `p_holm_z` next to it and say so.
- **Planted controls must reach the edge of detection.** Round 14's 10 / 25 / 50 / 100% title plants are all
  detected in 30 of 30 seeds; the curve only bends at 5% (6 of 30) and 2% (0 of 30). Include effect sizes
  below the expected minimum detectable effect.
- **Some strata cannot reach 90% power** for this effect at any draw count, because the data stop: hand 4 has 29
  paragraph starts (32 needed from its pilot z) and the cosmological section 23 (181 needed). Those cells are pilots.
- **Transcription axes are not all informative for every statistic.** IT and CD have no uncertain spaces, so
  their `merge` cells equal `split`.
