# Round 163 preregistration, Addendum A (instrument fixes, written before any Voynich evaluation)

Written 2026-11-26, after the controls-only run of `1631_proposal_v.py controls` and **before** any Voynich value of this round was computed. `eval` has not been run. The main prereg (`PREREG163_PROPOSAL_V_CHANT_VOLPIANO_PERIOD_LANGUAGES.md`) is unchanged. Both changes below are disclosed here and in the report.

## A1. NC-SHUF-MELODY: corrected null (the preregistered variant failed for an instrument reason)

**What happened.** The prereg defined NC-SHUF-MELODY as follows: pool the notes of a Volpiano block and re-deal them into tokens of the same lengths, **in place**. In the controls run this null fired on `VOLP_SYL` in 5/30 blocks (FPR 0.167, against a gate of ≤ 0.05). On `VOLP_WORD` it fired in 1/30 (0.033).

**Diagnosis (controls only, `scripts163/1632_addendum_a_nc_melody_diag.py` → `results163/addendum_a_nc_melody_diag.json`, same 30 blocks).**

| Variant | `VOLP_SYL` FPR / mean z | `VOLP_WORD` FPR / mean z |
|---|---|---|
| A, as preregistered: notes re-dealt, token lengths kept in place | 0.10 / +6.63 | 0.03 / −0.08 |
| B: notes re-dealt **and** token lengths permuted within page | 0.00 / −0.07 | 0.00 / −0.22 |
| C, probe: constant symbol, own length (no pitch at all) | 0.00 / −3.32 | 0.00 / +3.55 |

Variant A is not exchangeable with the R50 M3b null, which shuffles words within the page. A keeps the in-place sequence of token lengths, and syllabic chant has runs of one-note syllables. Inside such a run, re-dealt single notes from a pitch alphabet of about 10 repeat as 3-grams more often than they do once the null scatters the one-note tokens across the page. Variant B removes only that length clustering, and the false detections vanish. So the failure is in the control's design, not evidence that the detector responds to melodic formula repetition.

**Fix.** NC-SHUF-MELODY is scored with **variant B**, with the same gate (FPR ≤ 0.05 for each of `VOLP_SYL` and `VOLP_WORD`). The failed variant A stays on record in `controls_163.json` and is reported. Disclosed caveat: on `VOLP_SYL`, part of an M3b excess can come from token-length clustering. The Volpiano positive control far exceeds variant A's level (mean ratio 3.30 against 1.36), but the `VOLP_SYL` repetition-axis value is read with that caveat.

## A2. K16 Voynich blocks when the K16 leg is blind (runtime)

The K16 detector (31 HMM fits per block) runs at about 10 minutes per 3,000-token block on the shared machine. **If** PC-CODESWITCH or NC-K16-SHUF fails, the K16 leg is `INSTRUMENT_BLIND` by the prereg, and its Voynich numbers are descriptive only. In that case the eval runs **10** Voynich blocks per tier instead of 30, to stay within the runtime budget. If the K16 gate passes, 30 blocks per tier are run as preregistered. Nothing else changes.
