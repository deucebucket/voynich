# Round 169: is the h2 gap a memorised word list or a within-word rule?

Issue #632, lead T1-1. The prereg is `PREREG169_H2_GAP_LIST_VS_RULE.md`, committed before any Voynich or
control number was computed. `PREREG169_ADDENDUM_A.md` was committed after the main run and before the
enlarged run, following README method rule 10. Code is in `scripts169/` and results are in `results169/`.
All runs used the CPU only. No meanings are assigned anywhere.

## Verdict

- **Arm B, list vs rule: RULE, certified.** On the 200-seed null, Voynich F_3 = 0.927 (z -6.2). The call
  is RULE in every hand with a call (H1 0.945, H2 0.906, H3 0.949) and in Currier A (0.932) and B (0.929).
  H5 is descriptive (0.981). The words Voynich EVAL uses that never occur in FIT follow the within-word
  rule learned from FIT. They do so to the same degree as a text produced by a planted order-2 Markov rule
  (PC-RULE: F_3 0.926-0.981, z -9 to -1.8 over 100 replicates). Voynich F_3 is higher than Bede Latin
  (0.869) and Dante Italian (0.802). The Timm generator is called LIST (F_3 -0.528).
- **A1, Proposal Z's floor claim: FLOOR_NOT_LEXICAL (descriptive).** A first-order within-word chain
  trained on FIT tokens, with no word bank, gives h2 2.6655 against target_iid 2.6703 (30/30 seeds within
  0.02). About 28% of the tokens it generates are not FIT words, against 17% for real EVAL. The 2.78 floor
  is a property of the v2 generator's design. No generator needs a memorised list to reach it.
- **The 0.18 bits.** v2 on EVAL gives 2.775 and the target is 2.599, a gap of 0.176 bits. The word-order
  part is 0.071 bits (40%): target_iid - target, own-shuffle z 59.3 over 1,000 permutations, p 0.001. The
  inside-word part is 0.105 bits (60%), and an order-1 token chain closes all of it. The whole-word residual
  is -0.002. Neither side is a memorised list.
- **Where Voynich differs from the controls (A3, descriptive):** usage frequency.
  - A chain trained on types (frequency-free) leaves Voynich at 3.117, 0.449 bits above the token-trained
    chain. In Bede the same frequency part is -0.044, and in Dante -0.038.
  - So Voynich's low h2 needs the token weighting of its glyph transitions, meaning which transitions are
    used often. It does not need whole memorised words. Bede and Dante do not need the token weighting.
- **C, does "h2 lives inside word forms" separate Voynich? NO.** The share of h2 structure inside words is
  f_in 0.939 for Voynich, 0.968 for Bede and encrypted Bede, and 0.910 for Dante. It sits between the
  language controls. Proposal Z's decomposition holds for ordinary text too.
- **Lead's literal test: "mixed".** The novel-only type-trained order-3 output gives 3.233 against a target
  of 2.599. That test cannot pass for any i.i.d.-word generator (Addendum A R169-1).

## Gates and power (Addendum A, 100 replicates each; every gate needed every replicate)

| Gate | Result | Power (one-sided 95% CP lower bound) |
|---|---|---|
| G-PC-RULE: F_3 >= 0.8 | 100/100 (F_3 0.926-0.981) **PASS** | 0.970 |
| G-PC-LIST: F_3 <= 0.2 | 100/100 (F_3 -0.384 to -0.305) **PASS** | 0.970 |
| G-ORDER: the word shuffle raises h2 at z > 3 on PC-ORDER | 100/100 (z >= 57.6) **PASS** | 0.970 |
| PC-RULE word-order false alarms, abs(z) > 3, 1,000 permutations | 0/100 (z sd 1.12) | - |
| G-NEG: shuffled Voynich gets the same call as Voynich | RULE / RULE, F identical **PASS** | - |
| G-SAT: h2(Gtok(0)) - target_iid > 0.10 | Voynich 1.304, PC-RULE 1.305 **PASS** | - |

Defect disclosed (Addendum A, correction 1): in the main run the verdict code tested G-ORDER as z > 3,
with z = real - shuffle. A shuffle that raises h2 gives a negative z, so the code scored 0/30. In every one
of those 30 replicates the shuffle did raise h2, with z between -50 and -77. The enlarged run tests the
direction the prereg states.

Main-run gates (30 replicates): PC-RULE 30/30, PC-LIST 30/30, PC-RULE word-order null 29/30 inside
abs(z) < 3 on 30 shuffles (one at 3.38). These were superseded by the 100-replicate run, and both are
reported.

PC-LIST shows abs(z) > 3 on the word shuffle in 7/100 replicates. These are not false alarms. PC-LIST
keeps Voynich's exact word order and relabels each type, so part of Voynich's word-order structure
survives in the relabelled text.

## Controls first (pooled `all`, EVAL layout; arm B on the 200-seed null)

| Corpus | target | target_iid | word-order part (z) | Gtok(0) | Gtok(1) (OOV) | Gtyp(3) | Glist | F_3 type | F_3 token | B call | f_in |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Bede Latin | 3.472 | 3.487 | 0.015 (9.7) | 3.939 | 3.487 (0.91) | 3.441 | 3.485 | 0.869 | 0.788 | RULE | 0.968 |
| Dante Italian | 3.381 | 3.429 | 0.048 (27.3) | 4.006 | 3.433 (0.60) | 3.393 | 3.432 | 0.802 | 0.690 | RULE | 0.910 |
| encrypted Bede | 3.472 | 3.487 | 0.015 (9.7) | 3.939 | 3.487 (0.91) | 3.441 | 3.485 | 0.869 | 0.788 | RULE | 0.968 |
| Timm | 3.877 | 3.878 | 0.001 (2.8) | 3.905 | 3.886 (0.64) | 3.888 | 3.885 | -0.528 | -0.822 | LIST | 0.952 |
| shuffled Voynich | 2.670 | 2.671 | 0.001 (0.7) | 3.974 | 2.665 (0.28) | 3.117 | 2.667 | 0.927 | 0.913 | RULE | 0.999 |
| **Voynich** | **2.599** | **2.670** | **0.071 (59.3)** | **3.974** | **2.666 (0.28)** | **3.117** | **2.665** | **0.927** | **0.913** | **RULE** | **0.939** |

The controls behave as expected.
- Encrypted Bede equals Bede exactly. Every statistic here is invariant to renaming the units.
- Shuffled Voynich loses only word order (word-order part 0.001, z 0.7). Its arm-B values are identical to
  Voynich's, because the within-page shuffle keeps each half's word multiset.
- The A1 prediction P1 holds on every corpus. Gtok(1) - target_iid is between -0.005 and +0.007 pooled,
  and on PC-LIST it is -0.012 on average. h2 cannot tell a list from a rule, which is why arm B is the
  discriminating arm.
- Timm gets LIST. Its unseen EVAL words are less predictable from the FIT rule than a unigram predicts them
  (gain -0.435 bits/event at m = 3). That fits a generator that builds words by modifying earlier ones. It
  is a property of the control, not a claim about Voynich.

Reproduction of Proposal Z (FIT layout):
- Voynich FIT h2 2.602.
- FIT within-page word shuffle 2.669 and global word shuffle 2.671 (Z: 2.669).
- FIT glyph-within-word shuffle 3.769 (Z: 3.772).
- v2 laid on FIT 2.780 (Z: 2.78).

## Voynich by hand and Currier (main run for arm A, 30 seeds; arm B on 200 seeds)

| Subset | n FIT / EVAL | target | target_iid | word-order part (z, 1,000 perm) | v2 | Gtok(1) (OOV / real) | Gtok(1) - Glist | Gtyp(3) | A1 | F_3 type (z) | F_3 token | B call |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 20,289 / 14,781 | 2.599 | 2.670 | 0.071 (59.3) | 2.775 | 2.666 (0.28 / 0.17) | +0.000 | 3.117 | NOT_LEXICAL | 0.927 (-6.2) | 0.913 | RULE |
| H1 | 5,895 / 4,688 | 2.666 | 2.732 | 0.066 (27.3) | 2.786 | 2.786 (0.33 / 0.24) | +0.007 | 3.128 | STANDS* | 0.945 (-2.5) | 0.939 | RULE |
| H2 | 6,599 / 4,247 | 2.402 | 2.475 | 0.073 (34.8) | 2.514 | 2.379 (0.27 / 0.21) | +0.005 | 2.902 | STANDS* | 0.906 (-3.8) | 0.883 | RULE |
| H3 | 6,254 / 5,508 | 2.380 | 2.471 | 0.091 (47.1) | 2.700 | 2.527 (0.33 / 0.25) | +0.007 | 2.915 | STANDS* | 0.949 (-3.5) | 0.945 | RULE |
| H5 (descr.) | 673 / 201 | 2.378 | 2.443 | 0.065 (5.3) | 2.475 | 2.364 (0.48 / 0.56) | +0.008 | 2.544 | STANDS* | 0.981 (-0.3) | 0.997 | RULE |
| Currier A | 6,648 / 4,688 | 2.666 | 2.732 | 0.066 (27.3) | 2.819 | 2.793 (0.33 / 0.24) | +0.008 | 3.123 | STANDS* | 0.932 (-3.6) | 0.924 | RULE |
| Currier B | 13,228 / 9,956 | 2.431 | 2.513 | 0.083 (58.0) | 2.616 | 2.477 (0.27 / 0.19) | +0.001 | 2.970 | STANDS* | 0.929 (-4.9) | 0.919 | RULE |

H4 was skipped (407 / 137 tokens; the prereg sets 200 per half as the minimum). The EVAL half of Hand 1 is
the same pages as the EVAL half of Currier A, so those rows share target and target_iid.

*A1 per subset: the prereg call is FLOOR_STANDS in every subset. The reason, per Addendum A correction 2,
is that inside a subset even `Glist` misses EVAL's target_iid by more than 0.02. The FIT and EVAL
vocabularies differ: H1 by 0.047, H2 by 0.101, H3 by 0.049, A by 0.053, B by 0.036. The chain itself sits
within 0.008 of `Glist` in every subset, so the miss is not the chain's.

Per hand, the word-order part is largest in Hand 3 (0.091) and Currier B (0.083). It is significant in every
subset (p 0.001 on 1,000 permutations, including H5).

## Arm A details (pooled Voynich, 30 seeds per arm, descriptive)

| Generator | h2 | sd | OOV share |
|---|---|---|---|
| Gtok(0) / Gtyp(0) | 3.975 / 4.101 | 0.005 | 0.76 / 0.80 |
| Gtok(1) / Gtyp(1) | 2.666 / 3.117 | 0.006 | 0.28 / 0.49 |
| Gtok(2) / Gtyp(2) | 2.666 / 3.114 | 0.011 / 0.008 | 0.18 / 0.48 |
| Gtok(3) / Gtyp(3) | 2.668 / 3.117 | 0.008 / 0.006 | 0.14 / 0.46 |
| Gtok(4) / Gtyp(4) | 2.669 / 3.117 | 0.008 / 0.005 | 0.11 / 0.42 |
| Glist | 2.665 | 0.007 | 0 |
| v2 (Proposal Z frozen) | 2.775 | 0.009 | 0.18 |
| Gtyp(3) + top-50 / 200 / 1,000 bank (token share 0.34 / 0.56 / 0.78) | 2.880 / 2.748 / 2.649 | <= 0.008 | 0.30 / 0.20 / 0.10 |
| v2 + top-50 / 200 / 1,000 bank | 2.521 / 2.469 / 2.510 | <= 0.009 | 0.12 / 0.08 / 0.04 |
| lead literal: Gtyp(3), novel words only | 3.233 | 0.005 | 1.00 |

Exact decomposition of Voynich EVAL. Within-word pairs are p_w = 0.766 of all pairs, with
h_within = 2.274. Join pairs have h_join = 3.385, against 3.561 after the word shuffle. The word shuffle
leaves the within-word terms untouched, as it must, and all of its 0.071 bits come from the join pairs and
the H(B|X1,X2) term.

The two ladders.
- **The Gtyp(3) ladder** closes the frequency gap in step with the bank's token share: 52% at share 0.34,
  82% at 0.56, and 104% at 0.78.
- **The v2 ladder overshoots** to below the real target (2.47 at N = 200). This is a design artefact of the
  ladder the lead specified, not a finding. v2 already generates the frequent words at their own rates, so
  adding a bank of the same words double-counts them and the stream becomes more repetitive than the
  manuscript. This ladder is reported but not interpreted.

## What this rules out, and what it does not

- Ruled out on this evidence: "a generator forbidden from memorising word sequences has a floor near h2
  2.78" (Proposal Z Stage 2). An open-vocabulary first-order chain reaches the manuscript's word-shuffled
  h2 on every corpus. About 28% of its Voynich output is words absent from FIT.
- Ruled out: that Voynich's unseen words are unpredictable from its common words, which is what a fixed
  list without internal regularity would show. They are as rule-conforming as a planted Markov source,
  and more rule-conforming than Bede or Dante.
- Not ruled out:
  - a list built by a rule. A table, a grille or a generator gives a word inventory with the same internal
    regularity.
  - RULE does not show the text is generated, and nothing here bears on meaning.
- Open:
  - why Voynich needs its token weighting (frequency part 0.449 bits) when Bede and Dante do not.
  - why its words are more regular than the languages' at m = 3. A first guess is Voynich's narrow
    transition repertoire, the known low h2.
  - the v2 generator's 0.105-bit inside-word shortfall points at its 3-slot phase chain with forced
    core-class transitions. Repairing it is a simulator task, not tested here.

## Deviations and disclosures

- D1: lm44.KN discount when an order has no singletons (n1 = 0). The main run first crashed because
  D = 0 gave an unseen unit probability 0 in a self-simulated sample. D is set to lm44's own fallback 0.5
  in that case only. The run was restarted from scratch, and no result from the crashed run was kept.
- Controls are laid in text order on the full Voynich layout and split by the FIT/EVAL pages. The reason
  is that `lib107.control` would give identical FIT and EVAL for Bede and Dante. Bede, Dante and
  encrypted Bede leave the last 197 layout slots empty.
- Arm A is descriptive (30 seeds, tolerance bands, not a null). Arm B and the word-order null are
  certified on 200 seeds and 1,000 permutations, with gates on 100 replicates.
- No arm-B call changed between the 30-seed and 200-seed nulls. The largest F_3 change was 0.018, in H5.
- Units outside lm44's top 62 are folded to OTHER in WordKN. They are rare, 0.03% of Voynich units.
- One PC replicate was piloted before the prereg (disclosed there). It is included as replicate 0's design
  check only. The 100 gate replicates were all generated after the prereg.

## Files

- `scripts169/lib169.py`, `1691_run.py` (main run), `1692_verdict.py`, `1693_large.py` (Addendum A),
  `1694_verdict_large.py`.
- `results169/run_169.json` (all main-run jobs, every seed's h2 values), `verdict_169.json`,
  `large_169.json` (200-seed nulls, 1,000-permutation nulls, 100 PC replicates), `verdict_large_169.json`.
