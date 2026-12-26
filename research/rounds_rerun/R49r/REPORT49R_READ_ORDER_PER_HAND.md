# Rerun 49r: does any keyed reading order make the text more structured, per hand? Rule 10 (C10)

- Preregistration: `PREREG49R_READ_ORDER_PER_HAND.md`; addendum `ADDENDUM49R_A.md` (PR #697), both merged before any Voynich number.
- Scripts: `rounds_rerun/R49r/` (`r49r_run.py`, `assemble49r.py`). Results: `results49r/eval_49r.json` (passes the `lib_r10` schema check), `results49r/tables_49r.md`.
- Run: all 6,136 registered jobs; job log checked complete after a reboot and two disk-full events (the job log is a git-ignored work file, rebuilt by `python3 rounds_rerun/R49r/r49r_run.py run 4`). 200 shuffled + 200 Timm search-null draws per stratum, all saved.
- Strata: pooled, Hands 1-3, Currier A and B (ZL); pooled and Hands 1-3 (IT).
- No meanings. Reading direction is not tested.

## Verdict: REPLICATES

No tested keyed reading order makes the text more structured in any hand, in either Currier language, or in either transcription. Every informative order family makes every stratum worse.

Gain = nwce ratio of the original order minus the ratio of the best order found (negative = the reordering makes the text worse). z values are against the shuffled null and the Timm null.

### ZL (primary; Holm over 24 cells)

| Stratum | every-nth gain (z shuf, z Timm) | column gain | columnar gain |
|---|---|---|---|
| Pooled | -0.0237 (-24.8, -16.0) | -0.0225 (-21.3, -12.5) | -0.0239 (-30.1, -16.5) |
| Hand 1 | -0.0101 (-6.1, -4.6) | -0.0125 (-5.7, -4.3) | -0.0089 (-8.4, -6.4) |
| Hand 2 | -0.0286 (-18.1, -12.4) | -0.0254 (-12.4, -8.9) | -0.0259 (-19.3, -13.6) |
| Hand 3 | -0.0220 (-15.0, -9.3) | -0.0232 (-15.1, -8.5) | -0.0200 (-16.6, -10.9) |
| Currier A | -0.0104 (-6.9, -4.3) | -0.0126 (-6.3, -4.5) | -0.0092 (-9.0, -6.3) |
| Currier B | -0.0293 (-26.7, -17.2) | -0.0269 (-21.1, -12.9) | -0.0287 (-29.5, -18.3) |

For every-nth, column and columnar orders the Voynich gain is below all 200 draws of both nulls in every ZL stratum (in IT, in every cell but Hand 1 column-wise, where one of the 200 Timm draws is lower: Voynich -0.0070 vs Timm minimum -0.0078): "adds structure" has Holm p = 1.0 everywhere; "makes worse" has Holm p < 0.001 everywhere (largest 0.00006). The best columnar keys are paragraph-level, length 7 or 8 (IT Hand 1: page-level, length 8). The line family (reversals) is uninformative, as in round 49: gain about zero (-0.0001 to +0.0017, |z| <= 1.25 in both transcriptions).

### IT (alternative transcription): same sign and significance in every cell

| Stratum | every-nth | column | columnar |
|---|---|---|---|
| Pooled | -0.0201 (-21.0, -12.8) | -0.0191 (-17.9, -10.8) | -0.0194 (-24.3, -14.2) |
| Hand 1 | -0.0061 (-3.9, -3.2) | -0.0070 (-3.3, -2.6) | -0.0050 (-6.0, -5.3) |
| Hand 2 | -0.0254 (-13.3, -10.2) | -0.0218 (-10.4, -6.8) | -0.0229 (-16.2, -10.9) |
| Hand 3 | -0.0201 (-16.0, -9.8) | -0.0202 (-13.9, -8.7) | -0.0170 (-16.0, -10.2) |

### Next-word structure of the order as transcribed (C10, 200 within-page shuffles)

| Stratum | ZL ratio (z) | IT ratio (z) |
|---|---|---|
| Pooled | 0.9715 (-34.7) | 0.9749 (-27.7) |
| Hand 1 | 0.9838 (-7.6) | 0.9877 (-5.6) |
| Hand 2 | 0.9670 (-17.8) | 0.9704 (-17.5) |
| Hand 3 | 0.9730 (-18.0) | 0.9759 (-17.8) |
| Currier A | 0.9840 (-7.9) | not run |
| Currier B | 0.9661 (-29.8) | not run |

Every stratum carries next-word structure; Hand 1 / Currier A has the weakest, matching rerun AAr.

## Controls (ZL, 30 seeds each)

- Positive controls recover at 1.00 in all six strata: columnar key length 5 (Bede, Dante); every-5-inverse and every-3; column-wise per page; boustrophedon; on the pooled corpus, key lengths 3 and 7. The every-nth, column and columnar families are informative everywhere.
- Reversed-lines and right-to-left recovery is 0.40-0.60, a gate failure as expected (pair statistics cannot tell a line from its reverse). These 24 failed gates are the only failed gates; they make the line family uninformative, as in round 49.
- Language search null: 0 of 30 seeds improve for Bede, Caesar, Dante and Decameron in every stratum and family, so no family is search-biased. (The first assembly pooled languages in this check; the counts here are from the corrected per-language version.)
- Encrypted Latin identity check: gains equal Bede's to 1e-12 in all 24 cells, so the Bede gate stands for it (addendum A).
- Multiplicity nulls are not saturated (maximum chance gains +0.002 to +0.017).

## Power (Bede on each stratum's skeleton, length-5 columnar key applied to a fraction f of pages)

- f = 1.0: detection 1.00 in all six strata (power gate passes).
- f = 0.5: detection 0.00-0.17, although the key is recovered 0.97-1.00 of the time.
- f = 0.25 and 0.05: detection 0.00.

The test catches a keyed order applied to the whole stratum; it cannot see one applied to half the pages or fewer.

## Deviations and limits

- Addendum A: encrypted Latin run once as an identity check; IT has no Currier strata; per-stratum positive control at key length 5 only, with Bede's cell taken from the power arm at f = 1.0; power fractions 0.05 / 0.25 / 0.5 / 1.0.
- Search nulls have 200 draws, so the empirical p floor is 0.005; p_family uses the round-49 parametric rule.
- Not rerun: the glyph-reversal family, the circle-page family, and the distance to the nearest language (D_gain), which only enters for a positive finding.

## Grade and constraint impact

Round 49 stays Partial Support (null strength MIXED). The C10 clause "no tested transposition improves it" now holds per hand, per Currier language and in IT, at 200 + 200 draws, limited to orders applied across a whole stratum and not testing reading direction. With rerun AAr, C10 needs no per-hand qualifier: every hand carries next-word structure, and no keyed order improves any hand.
