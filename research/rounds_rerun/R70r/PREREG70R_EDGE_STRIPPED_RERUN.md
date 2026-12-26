# PREREG70R: closed lines after stripping the line edges (rule-10 rerun of round 70)

Written 2026-11-28 and committed before any round-70r Voynich number is computed. Never edited after results
exist; changes go in `PREREG70R_ADDENDUM_A.md`. Scripts `rounds_rerun/R70r/scripts/`, results `results70r/`
(round key `70r`; the ledger reads only `results*/`), report `rounds_rerun/R70r/REPORT70R_EDGE_STRIPPED_RERUN.md`.
No decipherment is claimed and no meanings are assigned.

## 1. What is rerun and why

- Original: `scripts70/PREREG70_EDGE_STRIPPED.md`, `scripts70/REPORT70_EDGE_STRIPPED.md`, `results70/`
  (verdict "closure holds"; supports constraint C1 / K42 and the convergence statement that running prose with
  edge rules is excluded).
- Scope review (`var/reviews/rounds/ALL_ROUNDS_SCOPE_REVIEW.tsv`, round 70), rerun_what: "closed-line negative
  control on >=200 seeds (3 of 30 has a wide interval); stripped tests per hand and under the four transcriptions;
  a scribal line-broken manuscript control (CATMuS lines used in R152) instead of prints; a second edge-rule
  model". Reason: "W z -0.07 at the break vs prose recovery 100%; weak points are the at-limit negative control
  and print-only prose line breaks". Also flagged: the instrument gate was "4 of 5 texts" (k-of-n), one
  transcription, no hands.
- Statistic, reused by import (`importlib` of `scripts70/701_edge_stripped.py`, not reimplemented): break
  records and within-line junctions (`break_records`, `junction_records`, round-51 `common51.breaks`), the
  transforms S0 Sa Sb Sb2 Sc Sd (`transform`, `apply_op`), the measures G (last unit -> first unit MI), P
  (penultimate -> second unit MI), W (leave-page-out attested pair share) in `PairTest`, its permutation (B
  permuted among the pairs of the same page, A fixed), `calibrate`, `apply_edge_rules` (model A),
  `closed_lines` (C3), `closed_prose` (C4), `prose` (Pliny truncation), `holm`. The rerun only wraps
  `PairTest.stats` so that every permutation draw is kept (`null_values`); the permutation is the same
  (`np.lexsort((rng.random(n), page_code))`).
- The CATMuS copy of round 152 (`var/r152/catmus_diplomatic_14_15c.jsonl`) is not in reading order (checked
  before this file: joined line-end fragments attested 41 of 423 times against 36 under shuffling) and cannot
  give adjacency. The scribal control uses HTR ground truth exported from eScriptorium in reading order instead
  (`rounds_rerun/R70r/data/`, `NOTICE.md`; built by `70r0_build_scribal.py`): CREMMA Medii Aevi and HTRomance
  Latin prose (33 manuscripts, 10,487 lines) and HTRomance Italian prose (5 manuscripts, 1,213 lines), CC-BY 4.0.
  Reading-order check (no Voynich number): line-end + next-line-start joins attested 841 times in 10,206 Latin
  line pairs against 65 shuffled.

## 2. Rule-10 checklist

Data and scope
- [x] Transcriptions (coverage from `lib_r10/README.md`): **zl** (primary; 3,282 breaks), **it** (3,277),
      **rf** (2,712), **gc** (3,202) = the four main transcriptions; **cd** (1,894; 41% of lines) and **fg**
      (3,169; 75% of lines) as descriptive robustness (partial coverage).
- [x] Carvings: `glyph` on the EVA files (zl, it, rf); `raw` on gc, cd, fg (their native symbols; EVA carvings do
      not apply). Deviation from the template: no further EVA carvings. Round 74 already ran the raw-break G
      test under six EVA carvings (break z -0.55 to +1.57 against within-line +17.9 to +43.7) and the scope
      review did not ask for carvings here. Spaces: `split` everywhere; `merge` for zl pooled only (robustness).
- [x] Strata (`lib_r10.strata`, page level): all; hand 1-5; Currier A, B; sections. Cells with fewer than 150
      breaks are reported, not tested (original rule).
- [x] View `running` (labels, circles, radii excluded; method rule 6), breaks and junctions exactly as round 70.
- [x] Power (`lib_r10.power.n_for_power_from_pilot`, one-sided, alpha 0.05 / 90 = the primary Holm family,
      z_alpha 3.26), from round 70's matched within-line z at n 3,283, assuming z grows with sqrt(n):
      * Falsification threshold (break z >= 0.25 x within-line z): G under Sa/Sc (within +18.2, so 4.55 at
        n 3,283) needs n 3,272: the pooled zl cell (3,282 breaks) has 90%; G under Sb/Sb2 (within +36) needs
        818 (hands 1-3 and Currier A/B: 93-100%). P and W at 0.25 need 8,000-16,000 breaks: not powered anywhere.
      * Prose-like carry-over (break z = 0.6 x within-line z; round 70 prose gave 0.6 to 1.2): G under Sa/Sc
        needs 569 breaks (all primary strata >= 99%); W under Sa needs 2,732 and P 2,085 (pooled only, 96-99%).
      * Hands 4 (60 breaks) and 5 (78), and sections astronomical, cosmological under 150, are pilots
        (descriptive). P and W in single strata are descriptive at the 0.25 threshold.
      * The planted-continuation curve below measures the same thing empirically on the Voynich itself.

Controls (method rules 1 and 5), `lib_r10.controls.load_set(transcription, carving)` in the same call, cut to the
stratum through the skeleton metadata. Expected behaviour, written before running:

| control | expected | gate |
|---|---|---|
| latin_bede, latin_caesar, italian_dante, italian_prose (zl skeleton, running text across lines) | carry-over across the break (instrument) | C1 per text |
| latin_encrypted | as Bede (substitution keeps word-level structure) | C1 |
| timm_generated | no glyph-level carry-over (round 51: break MI z +0.3, within-line +0.5) | T1: S0 G z < 3 on zl pooled |
| voynich_shuffled | no carry-over (words moved within the page) | C5, 200 seeds |
| scribal Latin prose, scribal Italian prose (new, real scribal line breaks) | carry-over | C1 per text |
| Herbarium 1485, Della Pittura, Pliny (truncated to >= 3,282 breaks; prints / editions, as round 70) | carry-over | C1 per text |
| Coloquios 1563 (419 breaks) | carry-over | reported only (as in round 70) |
| scribal Latin and Italian verse (line-bounded) | descriptive reference, no gate | none |

The scribal Latin prose is cut to equal size: pages taken round-robin over manuscripts (manuscript order of the
build file) until at least 3,282 breaks. Edge sets: Voynich EVA (zl, it, rf) as round 70, PFX {s, d, t, o, sh},
MRK {m, g}; prose PFX_P {s, d, t, o, h}, MRK_P {M, G} (round 70). For gc, cd, fg (other alphabets) the edge sets
come from a fixed rule on that transcription's own eligible lines: PFX = the 5 first units (words >= 2 units)
with the highest ratio of line-first share to line-middle share among units seen >= 20 times line-first; MRK =
the 2 last units with the highest ratio of line-final share to line-middle share among units seen >= 20 times
line-final. The rule's output on zl is reported for comparison.

Nulls (rules 3 and 10)
- [x] Null: B* permuted among the break pairs of the same page, A* fixed (round 70). It removes any pairing of
      a line end with the next line's start beyond the page's edge-word marginals.
- [x] Voynich cells: 2,000 permutations (seed 7001, as round 70), every draw saved. Empirical one-sided p.
      The primary family (90 tests) has floor 1/2,001 < 0.05/90.
- [x] Language/derived controls inside each Voynich cell: 1,000 permutations, draws saved.
- [x] Seeded controls (C2, C2b, C3, C4, C5, power curve): 1,000 permutations per seed, empirical p (round 70 used
      300 and a Gaussian p).
- [x] Matched within-line reference: 30 draws (round 70: 10) of equal-n per-page within-line junctions, 500
      permutations each, for the primary cells and the pooled cell of each transcription.
- [x] Saturation: MI and shares are far from their bounds (round 70 null means 0.06 / 0.005 / share 0.01-0.4);
      the `saturated` flag is checked on every cell.

Positive and negative controls (rule 2), seeds and pass rules, each evaluated on its own (no "4 of 5 texts")
- [x] **C1 instrument** (natural prose, 2,000 permutations): each gated text must have a Holm-significant positive
      raw test (S0 x {G, P, W}, Holm over 3).
- [x] **C2 model A** (round 70's edge rules: half prepend / half overwrite at rates calibrated on Voynich FIT by
      `calibrate`; zl tokens, FIT/EVAL split as round 70), 100 seeds per text (7100+): masking = median S0 G z
      with rules <= 0.5 x natural S0 G z; recovery = >= 80% of seeds with at least one Holm-significant
      positive stripped test (Holm over 15). Per text, on its own.
- [x] **C2b model B** (second edge-rule model, new): overwrite only, never prepend or append. Line start (non
      paragraph-initial lines) with probability min(1, 2 r_ls): first unit overwritten by a prefix letter (FIT
      weights); alternation: if the first unit equals the previous line's first unit in the paragraph, with
      probability a it is overwritten by a different prefix letter; line end with probability min(1, 2 r_le):
      last unit overwritten by M or G (FIT ratio). Model A keeps half of the original edge glyphs under a
      decoration; model B destroys them at twice the rate. Same masking and recovery rules, 100 seeds (7600+).
- [x] Texts for C2 / C2b: Bede, Caesar, Dante, Decameron (zl skeleton), scribal Latin prose, scribal Italian
      prose, Herbarium, Pittura, Pliny (all gated); Coloquios reported only.
- [x] **C3 closed-line Voynich** (non-first lines of each paragraph reordered, `closed_lines`), **200 seeds**
      (7200+): runs zl pooled, zl hand 1, 2, 3, zl Currier A, B (strata evaluated on the same reordered corpus),
      it, rf, gc pooled. Pass per run: at most 10% of seeds with any Holm-significant positive stripped test
      (Holm over 15), and the median z of each of the 15 stripped tests within +-1. The Wilson 95% interval of the
      share is reported.
- [x] **C4 closed-line prose generator + model A edge rules** (`closed_prose`), 200 seeds (7300+): Bede (zl
      skeleton) and scribal Latin prose; same pass rule.
- [x] **C5 shuffled Voynich** (within page), 200 seeds (7400+): zl pooled, hand 1-3, Currier A, B; same rule.
- [x] **P1 planted continuation on the Voynich** (power curve, `lib_r10.power.power_curve`, 30 seeds each,
      seed0 7500): in zl, a fraction e of the breaks gets as next-line first word a within-line successor of the
      previous line's last word (drawn from all within-line junctions with that same first word; breaks whose
      word has none are left as they are), then with probability r_ls a Voynich prefix (FIT weights) is
      prepended to it (the edge rule decorating running text). Effects e = 0.02, 0.05, 0.10, 0.25, 0.50
      (two below 10%) and 0 (false-positive rate). Detection: any of the 15 stripped tests Holm-significant
      positive (Holm over 15), 1,000 permutations. Gate: rate >= 0.90 at e = 0.50 and false-positive rate <= 0.10.
      The smallest certified effect is reported.

If any C1, C2, C2b or P1 gate fails, the rerun is BLIND (no Voynich verdict beyond "the instrument failed").
If a C3, C4 or C5 run fails, the failing operation x measure (median outside +-1) is dropped from the Voynich
verdict and named; if the share rule fails with no single median outside +-1, every measure that was
Holm-significant in the failing seeds more often than 5% is dropped and named. If all 15 are dropped: BLIND.

Decision rules (Voynich; original round-70 rules, replication now across transcriptions instead of the EVAL half)
- **Primary family**: zl / glyph / split, strata all, hand 1, hand 2, hand 3, Currier A, Currier B, x the 15
  stripped tests = 90 tests, Holm on the empirical p (2,000 permutations).
- **Robustness family**: every other tested Voynich cell (it, rf, gc, cd, fg x strata; zl sections; zl merge) x
  15, Holm on the parametric p_z (the family exceeds 1,000 tests and 2,000 draws cannot reach its Holm floor;
  stated here, not chosen after).
- A test **replicates** if it has the same sign and p_emp < 0.05 in the same stratum in each of it, rf and gc
  (every one of the three, not k of n).
- **Closed lines falsified** (pooled): a primary pooled test Holm-significant positive, replicates, and its break
  z >= 0.25 x its matched within-line z. **Weak carry-over**: Holm-significant and replicates, ratio < 0.25.
  **Closure holds** otherwise. A Holm-significant positive primary stratum cell that replicates is a cell
  exception.
- Verdict: **REPLICATES** = gates pass, closure holds pooled, no cell exception in the primary family and no
  Holm-significant positive cell in the robustness family. **NARROWER** = gates pass, closure holds pooled, but a
  cell exception or a robustness-family hit exists (named). **DOES_NOT_REPLICATE** = falsified or weak carry-over
  pooled. **BLIND** = as above.
- The ratio break z / within-line z is reported for every primary cell and for the natural prose.

## 3. Runtime and scheduling

Round 70: Voynich + references 60 s; 270 seeded runs at 300 permutations 125 s on 4 cores. Here: about
80 Voynich cells x 6 operations x (1 + 7 controls) at 1,000-2,000 permutations (about 10 min), C2 + C2b
2,000 runs, C3-C5 3,400 runs, P1 180 runs, each at 1,000 permutations (about 1.5-2.5 h on 4 cores, nice 10).

## 4. Deviations

None at registration.
