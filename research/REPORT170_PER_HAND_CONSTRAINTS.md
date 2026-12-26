# Round 170: which certified constraints hold inside each hand? (issue #633)

- Preregistration: `PREREG170_PER_HAND_CONSTRAINTS.md` (locked before any Voynich number).
- Scripts: `scripts170/`. Raw per-seed split batteries (one file per control or null seed): `data170/sets/` (kept outside `results*/` so the ledger's Results sheet stays under its row limit). Results: `results170/` (summary `arm_a_summary.json`; 521 result files, all parsed with expected seed counts, 12 splits per hand, no battery errors). Pre-enlargement pilot runs are kept under `_pilot` names.
- Rule 10: 200 V-RECUT null seeds; >= 30 seeds per control; 1,000 permutations for the leaf-turn controls, C8 and R122; no k-of-n gates. Exception: the R123 controls ran 30 seeds at 499 permutations (pilot level; that arm is blind regardless).
- No meanings. Numbers against controls only.

## Verdict: `PER_HAND_DECOMPOSITION_MOSTLY_BLIND`

No constraint is shown to hold in every hand with demonstrated power. The cross-hand test (Cochran Q against a null built from 200 V-RECUT seeds) detects a planted hand-specific change at 90% power (27/30) only at full strength and only for `h2`, `ttr`, `qo_o`, `R_ls` and `mg_excl`; at half strength (the prereg power plants) no metric reaches 90%. Every other metric is `INVARIANT_UNPROVEN`. The 200-seed null passed its calibration check on all 24 metrics.

What carries weight:
- **C5 word length (`wl`) is a cross-hand mixture.** Hands 1/2/3: 3.95 / 4.23 / 4.52 (Q 152.5, Holm p 0.0009, Hand 1 named). Within-page shuffled Voynich flags it 30/30, so the difference is in word forms, not order. `h2` and `ttr` are powered at full strength and not flagged, so within C5 only `wl` is a mixture.
- **C11 leaf-turn coupling is present in every hand:** ratios 1.066 / 1.038 / 1.121, per-hand p 0.005 / 0.016 / 0.0005. The unstratified pooled ratio (1.607) is the mixture artefact that hand-and-quire stratification removes. Whether its strength differs between hands is BLIND: a Hand-3-only plant was detected 0/30, 2/30, 8/30 at 20%/50%/80% copy rates, and an equal-strength plant in all hands was called homogeneous only 13/30 at 20% and 0/30 at 50%/80% (the strength statistic is not calibrated).

## Per-constraint results

| Constraint | Result |
|---|---|
| C5 (`wl`) | Cross-hand mixture (above). `h2`, `ttr`: no heterogeneity, powered. |
| C10 / C10+ | AA's "Hand 3 fails" reproduces on the literal criterion but is a yardstick artefact: Hand 3's splits are nearly one split plus its mirror (sd 0.00146, as in AA). The cross-hand test shows no heterogeneity. The ORDER-100 plant fails its power gate (`wo_res1` 7/30, `nwce_pp` 25/30 vs 27/30), so C10/C10+ heterogeneity is not powered here. See rerun AAr. |
| C11 / R121 | Present in every hand (above). AA's "R121 only in Hand 3" does not reproduce. |
| C8 within hand | Holds in Hand 2 (`biological_B` vs `herbal_B`: T 11.94, p 0.016; negative control 3/30; plant 30/30). Hand 1 (`herbal_A` vs `pharmaceutical_A`, p 0.028) is BLIND (negative control fires 5/30). Hand 3: one cell, not evaluable. The three R134-certified C8 pairs each cross two hands, so C8 as certified is also a hand contrast. |
| C12 | `daiin` reads "not a terminator" in every hand but is BLIND (the planted terminator was also read as not a terminator 30/30 in every hand). Opener capacity 1.039 / 1.036 / 1.174 bits (permutation p 0.61); only a total collapse was planted. |
| C7 | Not evaluable: `D_lang` needs 11,000 tokens; no hand half reaches it (Hands 1-2 not even in full). |
| C3b | Not run: the R127 scorer has no per-hand call within this round's scope. Open. |
| Others | Mostly `INVARIANT_UNPROVEN` (the test could not have shown a mixture). |

## Controls and gates

- NC-TIMM fails its gate (87.5% of metrics unflagged vs the 90% prereg gate), so `cpl`, `sp_ed1_lex1` and `pd_ed1_across` are not interpretable.
- ORDER-100 plant fails (above).
- The 200-seed V-RECUT null calibrates on all 24 metrics (false-positive rate <= 0.01 per metric).
- NC-LATIN, NC-ITALIAN, NC-ENC pass (>= 91.7% of metrics unflagged); metrics they flag (`bare_ratio`, `mg_excl`, `wo_res1`) are not interpretable. NC-SHUF: word-order metrics at their null in every hand.
- Leaf-turn: NC-LT 0/30 false positives and PC-POOLED-MIX pass (unstratified significant 30/30, stratified 0/30); PC-LT-ALL and PC-LT-ONE fail (above).
- Power thresholds: 27/30 (90%), stricter than the prereg's 24/30.

## Audit finding (Proposal AA)

`scripts_aa/aa1_aa.py::hand_split` iterates a Python set, so its splits depend on `PYTHONHASHSEED`: the same fit half gave `closure` from 0.55 to 0.70 across processes. AA's saved batteries are not reproducible. Round 170 sorts the iteration and recomputes every real-hand number.

## Grade and scope

Suggested ledger grade: Partial Support, null strength WEAK; only the `wl` mixture and the leaf-turn presence carry weight. Refs #633 (not closed: C3b and the C11 strength heterogeneity remain open).
