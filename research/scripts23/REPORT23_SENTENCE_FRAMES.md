> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 23: sentence frames with VADUGWI roles

**Verdict in one paragraph.** By the rules written down before the runs, **the method did not pass on the known languages for any variant, so no Voynich number was computed.** All 56 unit/sentence/role/proximity variants were run on masked Latin, Italian and English, on two kinds of held-out split, with 30 seeds each (27,360 runs, no errors). The part of the idea that is about *where units sit* does work on real language: held-out predictive fit beat the within-line shuffle in 225 of 336 language cells, and with the V8.6 forward operator on whole words it did so in all three languages (z 6 to 12). But the pass rule also needs frame completeness (whether a sentence has the items a sentence needs) to beat the shuffle, and it never did: 0 of 336 cells, largest z 2.9, median 0.1. Stability of the roles between two halves of a text reached z >= 3 in only 23 of 336 cells. The preregistration says a variant whose method fails is not run on Voynich, so the round ends there. Nothing is claimed about the Voynich text, in either direction.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## What was tested

Each unit type (a word, a glyph, a word part) is given one VADUGWI structural role. The assignment is the one under which the structural rules predict the fit half of the text best. It is then scored on the other half, which it never saw. The preregistration is `scripts23/PREREG23_SENTENCE_FRAMES.md`; every choice it left open was fixed in `scripts23/METHOD23.md` and committed, with the role collapse map `results23/role_collapse_R1.json`, before any control was run.

**VADUGWI layers used.** V8.6 from an external reference implementation (not published in this kit), fetched into `vendor/vadugwi-v86/`. Used: the role inventory, a role-position preference, the proximity rule in both forms (P1 symmetric `0.90^d` cut at 0.1; P2 the V8.6 forward operator, 3 units, halving), and the role-sequence structures. The charge lexicon was not fetched and is not used anywhere.

**Model.** `p(role | context) = mu * Pos[position, role] + (1 - mu) * sum of proximity-weighted A[neighbour role, role]`. The fit maximises the gain over role frequency alone, so putting everything in one role gains nothing. Roles get their names from a reference structure measured on gold-labelled text of other languages (R1) or on English tagged by the V8.6 word classifier with an empty charge vocabulary (R2); the fit starts from it and keeps a weak prior on it. A Rust kernel does the search (`scripts23/kernel23_rs`).

**Scores, all on held-out text.** Predictive fit (bits per unit gained over role frequency). Frame completeness (share of sentences with at least one ENTITY-like and one ACTION-like unit that also match a V8.6 role-sequence structure). Stability (adjusted Rand index between the role assignments of the two halves). On treebanks with word units, agreement with gold part of speech.

**Controls.** Latin PROIEL, Italian ISDT, English EWT, every word replaced by an id, cut to the Voynich running-text size (35,070 words). Null: units shuffled inside each sentence, re-fitted, 30 seeds. Baseline: the same fit with position only and no proximity.

## Variants and the compatibility figure

| Axis | Options |
|---|---|
| U unit | U1 EVA word; U2 glyph; U3 word parts (1-unit prefix, 2-unit suffix, chosen on dev splits); U4 uncertain spaces joined |
| S sentence | S1 line; S2 paragraph; S3 windows of 12 units (chosen on dev splits); S4 one word |
| R roles | R1 seven collapsed roles; R2 the 26 V8.6 roles that are not defined by word charges (the 27 minus EMOTIONAL) |
| P proximity | P1 symmetric 0.90^d; P2 forward operator |
| H split | H1 random half of pages; H2 herbal vs other sections; H3 Currier A vs B; H4 hand 2 vs hand 3 |

![Compatibility of variant choices](../results23/compat_matrix.png)

256 combinations exist. 224 are compatible and were scheduled. 32 are left out: S4 (one word as the sentence) with U1 or U4, because a one-word sentence needs units smaller than a word. P1 and P2 are separate variants that share one fit, the frequency+position baseline. `results23/compat_matrix.json` lists every variant and every exclusion.

The controls have no sections, dialects or hands. H1 was judged on random halves of documents, and H2, H3 and H4 on one block split (first half of the documents against the second). That gives 56 variants x 2 splits = 112 method cells, each on 3 languages.

## Machinery checks (`results23/selftest.json`), all passed before the controls

- The kernel's score equals an independent numpy formula (error 0.0); its frame matcher equals an independent Python matcher.
- Substitution-encrypted Latin (Bede) gives identical masked ids and identical scores for U1, U2 and U3. It behaves like Latin because it is the same input.
- On text generated from a sharp planted structure, the fit recovers the planted roles (ARI 0.93 against 0.25 shuffled, z 9.4), held-out gain 0.70 bits against -0.01 (z 14.6), stability z 7.7. With the wrong reference structure it still recovers them (ARI 0.74). Frame completeness does not separate real from shuffled even here (z -0.1).

## Controls: the method pass rule

Rule: in at least 2 of 3 languages, fit and frame completeness each beat the within-line shuffle (z >= 3) and the baseline, stability beats its shuffle (z >= 3), and on word units gold agreement beats the baseline.

**0 of 112 method cells pass.**

| Check | Language cells meeting it (of 336) |
|---|---|
| Fit: z >= 3 against shuffle | 225 |
| Fit: above the frequency+position baseline | 314 |
| Fit: both | 211 |
| Frame completeness: z >= 3 against shuffle | 0 |
| Frame completeness: above baseline | 102 |
| Frame completeness: saturated (real and null both above 0.98 or below 0.02) | 67 |
| Stability: z >= 3 against shuffle | 23 |
| Gold agreement above baseline (word units, of 144) | 103 |

The main variant, whole words in lines with the seven roles and the forward operator (U1+S1+R1+P2, H1):

| Language | Held-out gain, bits/unit (real / shuffled / baseline) | z | Frame completeness (real / shuffled / baseline) | z | Stability ARI (real / shuffled) | z | Gold ARI (real / baseline) |
|---|---|---|---|---|---|---|---|
| Latin | 0.100 / -0.040 / 0.032 | 12.5 | 0.281 / 0.288 / 0.275 | -0.2 | 0.054 / 0.017 | 3.1 | 0.118 / 0.128 |
| Italian | 0.085 / -0.065 / 0.018 | 6.0 | 0.481 / 0.554 / 0.522 | -1.6 | 0.050 / 0.002 | 2.3 | 0.153 / 0.125 |
| English | 0.137 / -0.045 / 0.035 | 8.3 | 0.460 / 0.461 / 0.427 | 0.0 | 0.069 / 0.005 | 2.9 | 0.187 / 0.162 |

What the control results say:

1. **Placement is predictable on held-out text, with the forward operator.** For whole words, P2 passes the fit check in 25 of 36 language cells (U1) and 26 of 36 (U4). The gain is small (about 0.1 bit per word) and the fit half overstates it (0.34 bits there; the drop is 0.22 to 0.27).
2. **The symmetric 0.90^d field does not beat the shuffle on whole words** (3 of 36 cells for U1, 2 of 36 for U4). Inside a line its weights are nearly flat, so it sees the bag of words in the line, and the shuffle keeps that bag. Italian, lines: real 0.050 against shuffled 0.044 bits. This agrees with round 11 (role influence is short-range) and with V8.6's own diagnosis.
3. **Frame completeness never separates a real sentence from a shuffled one.** Whether a sentence contains an entity and an action does not depend on order, and the shuffled text gets re-fitted roles that fill the same templates about as often. It failed the same way on the planted-structure self-test. As defined, this score cannot carry the frame-completeness question. That, more than anything about the languages, is why the gate is closed.
4. **Roles are not stable between two halves of a text.** Median ARI for whole words is 0.04 real against 0.03 shuffled. Two fits of the same half with different seeds also disagree (dev split, P2: ARI 0.06 to 0.28). At 35,000 words the assignment is mostly not determined.
5. **Sub-word units "fit" for a reason that has nothing to do with sentences.** Glyphs and word parts beat the unit shuffle by wide margins (U3 up to z 627), but against a shuffle of whole words inside the line, which keeps every word intact, the fit z is about zero: median 0.2 for U2 and -0.1 to 0.6 for U3, with 1 of 72 cells at 3 or more. The gain is word-internal spelling order. This diagnostic was added before the controls and is not part of the pass rule.
6. **R2 (26 roles) overfits more:** fit-half gain 0.5 bits, held-out 0.05 to 0.09, drop about 0.45 to 0.5.

### Pass table, every variant

z = real against the within-line shuffle in pooled sd (fit / frame completeness / stability). Checks: F fit, C frame completeness, S stability, G gold agreement (counted as met for sub-word units, where it does not apply). A dash is a failed check. "(sat.)" marks a saturated score. Split H1 = random half of documents; HB = block split (stands in for H2, H3, H4).

| Variant | Split | Latin z | Latin | Italian z | Italian | English z | English | Languages passing | Method |
|---|---|---|---|---|---|---|---|---|---|
| U1+S1+R1+P1 | H1 | +1.7 / +0.9 / +0.8 | ---- | +0.2 / -0.7 / +0.4 | ---- | +2.2 / +0.2 / +0.7 | ---- | 0 | fail |
| U1+S1+R1+P1 | HB | +0.7 / +0.4 / +2.3 | ---- | -0.5 / -0.9 / +1.3 | ---- | +0.8 / -0.3 / +0.7 | ---- | 0 | fail |
| U1+S1+R1+P2 | H1 | +12.5 / -0.2 / +3.1 | F-S- | +6.0 / -1.6 / +2.3 | F--G | +8.3 / -0.0 / +2.9 | F--G | 0 | fail |
| U1+S1+R1+P2 | HB | +5.6 / -0.6 / +2.7 | F--- | +5.5 / -2.1 / +1.6 | F--G | +7.9 / +0.0 / +2.8 | F--- | 0 | fail |
| U1+S1+R2+P1 | H1 | +5.3 / +0.5 / +0.4 | F--G | +3.5 / +0.1 / -0.1 | F--G | +2.6 / +0.8 / -0.9 | ---G | 0 | fail |
| U1+S1+R2+P1 | HB | +4.1 / +0.5 / +0.3 | F--- | +2.8 / +0.1 / -0.2 | ---G | +2.5 / +0.4 / -0.4 | ---G | 0 | fail |
| U1+S1+R2+P2 | H1 | +12.7 / +2.0 / -0.4 | F--G | +12.4 / +0.2 / +2.5 | F--G | +9.6 / +1.7 / -1.1 | F--G | 0 | fail |
| U1+S1+R2+P2 | HB | +7.1 / +1.9 / -1.2 | F--G | +12.8 / +0.4 / +2.5 | F--G | +9.1 / +1.6 / -1.4 | F--G | 0 | fail |
| U1+S2+R1+P1 | H1 | +0.4 / -0.5 / -0.0 | ---- | -0.0 / -0.3 (sat.) / -0.1 | ---G | +0.2 / -0.0 / -0.1 | ---G | 0 | fail |
| U1+S2+R1+P1 | HB | -0.1 / -0.0 / -0.1 | ---- | -0.3 / -0.2 (sat.) / -0.1 (sat.) | ---G | +0.2 / -0.2 / +0.2 (sat.) | ---G | 0 | fail |
| U1+S2+R1+P2 | H1 | +2.4 / +0.2 (sat.) / -0.1 (sat.) | ---- | +6.2 / -0.2 (sat.) / +1.9 | F--G | +3.6 / +0.2 / +1.0 | F--G | 0 | fail |
| U1+S2+R1+P2 | HB | +0.0 / +0.3 (sat.) / +0.4 (sat.) | ---- | +4.5 / -0.3 (sat.) / +1.9 | F--G | +2.8 / +0.1 / +1.2 | ---G | 0 | fail |
| U1+S2+R2+P1 | H1 | +0.8 / +0.5 / -0.3 | ---G | +0.3 / -0.2 / -0.1 | ---G | +0.6 / -0.0 / +0.1 | ---G | 0 | fail |
| U1+S2+R2+P1 | HB | -0.1 / +0.2 / -0.2 | ---G | -0.3 / -0.3 / +0.3 | ---G | +0.3 / -0.4 / +0.0 | ---G | 0 | fail |
| U1+S2+R2+P2 | H1 | +3.7 / -0.1 / -0.4 | ---G | +11.0 / -0.0 / +2.5 | F--G | +2.9 / -0.3 / -0.7 | ---G | 0 | fail |
| U1+S2+R2+P2 | HB | +0.6 / -0.1 / -0.1 | ---G | +8.9 / -0.6 / +2.6 | F--G | +2.4 / -0.1 / -0.5 | ---G | 0 | fail |
| U1+S3+R1+P1 | H1 | -0.0 / +0.2 / -0.8 | ---G | +0.3 / -0.9 / -0.6 | ---- | +0.4 / +0.1 / +0.2 | ---G | 0 | fail |
| U1+S3+R1+P1 | HB | -0.8 / +0.3 / -0.3 (sat.) | ---- | +0.2 / -0.5 / +0.4 (sat.) | ---- | +0.7 / -0.3 / +0.6 (sat.) | ---- | 0 | fail |
| U1+S3+R1+P2 | H1 | +3.3 / +0.6 / -0.1 (sat.) | F--G | +5.1 / -0.9 / +2.2 | F--G | +3.5 / +0.4 / +0.9 (sat.) | F--G | 0 | fail |
| U1+S3+R1+P2 | HB | +0.5 / -0.2 / +0.1 (sat.) | ---G | +4.4 / -0.9 / +1.7 | F--G | +2.9 / -0.3 / +1.0 (sat.) | ---G | 0 | fail |
| U1+S3+R2+P1 | H1 | +1.0 / -0.4 / +0.1 | ---G | +1.6 / -0.4 / +0.6 | ---G | +0.6 / +0.4 / -0.8 | ---G | 0 | fail |
| U1+S3+R2+P1 | HB | -0.2 / -0.4 / -0.1 | ---G | +1.0 / -0.2 / +1.0 | ---G | +0.7 / +0.2 / -0.8 | ---G | 0 | fail |
| U1+S3+R2+P2 | H1 | +3.1 / +0.3 / -0.1 | F--G | +9.3 / -0.7 / +2.4 | F--G | +2.9 / +0.1 / -1.0 | ---G | 0 | fail |
| U1+S3+R2+P2 | HB | +1.2 / +0.1 / +0.0 | ---G | +8.8 / -0.8 / +2.7 | F--G | +3.2 / +0.0 / -0.9 | F--G | 0 | fail |
| U2+S1+R1+P1 | H1 | +5.9 / +0.2 / +0.4 | F--G | +2.5 / +0.1 / +0.5 | ---G | +1.3 / +0.3 / +0.1 | ---G | 0 | fail |
| U2+S1+R1+P1 | HB | +4.6 / +0.1 / +0.1 (sat.) | F--G | +2.6 / -0.0 / +0.9 | ---G | +1.1 / +0.4 / -0.0 | ---G | 0 | fail |
| U2+S1+R1+P2 | H1 | +3.4 / +0.1 / +0.4 | F--G | +3.7 / -0.5 / +1.9 | F--G | +3.9 / +0.1 / +0.4 | F--G | 0 | fail |
| U2+S1+R1+P2 | HB | +2.6 / +0.1 / +0.4 | ---G | +3.1 / -1.1 / +2.2 | F--G | +3.0 / +0.0 / +0.6 | ---G | 0 | fail |
| U2+S1+R2+P1 | H1 | +4.9 / -0.2 (sat.) / -0.3 | F--G | +15.2 / +0.2 / +0.1 | F--G | +3.5 / +0.1 / +0.1 | F--G | 0 | fail |
| U2+S1+R2+P1 | HB | +6.8 / +0.1 (sat.) / -0.1 | F--G | +15.3 / +0.1 / +0.3 | F--G | +10.5 / +0.0 / +0.2 | F--G | 0 | fail |
| U2+S1+R2+P2 | H1 | +3.7 / +0.2 (sat.) / -0.3 | F--G | +10.5 / +0.3 / +0.1 | F--G | +4.7 / +0.3 / +0.2 | F--G | 0 | fail |
| U2+S1+R2+P2 | HB | +4.7 / +0.1 (sat.) / +0.0 | F--G | +12.9 / -0.0 / +0.1 | F--G | +7.8 / -0.1 / +0.2 | F--G | 0 | fail |
| U2+S2+R1+P1 | H1 | +4.0 / +0.0 (sat.) / +0.5 | F--G | +2.2 / +0.0 (sat.) / +1.1 | ---G | +1.5 / +0.1 / +0.3 | ---G | 0 | fail |
| U2+S2+R1+P1 | HB | +3.6 / +0.0 (sat.) / -0.1 (sat.) | F--G | +2.3 / +0.0 (sat.) / +1.0 | ---G | +1.0 / +0.2 / +0.2 | ---G | 0 | fail |
| U2+S2+R1+P2 | H1 | +2.6 / +0.0 (sat.) / +0.6 | ---G | +2.9 / +0.0 (sat.) / +2.0 | ---G | +3.1 / -0.1 / +0.6 | F--G | 0 | fail |
| U2+S2+R1+P2 | HB | +2.4 / +0.0 (sat.) / +0.4 | ---G | +3.1 / +0.0 (sat.) / +1.9 | F--G | +3.3 / +0.1 / +0.7 | F--G | 0 | fail |
| U2+S2+R2+P1 | H1 | +3.6 / +0.1 / -0.3 | F--G | +13.8 / +0.2 / +0.2 | F--G | +3.0 / +0.0 / +0.1 | ---G | 0 | fail |
| U2+S2+R2+P1 | HB | +4.5 / +0.3 / -0.0 | F--G | +12.5 / -0.1 / +0.3 | F--G | +8.8 / +0.1 / +0.0 | F--G | 0 | fail |
| U2+S2+R2+P2 | H1 | +3.5 / +0.0 / -0.3 | F--G | +9.1 / +0.3 / +0.2 | F--G | +4.5 / -0.0 / +0.0 | F--G | 0 | fail |
| U2+S2+R2+P2 | HB | +4.6 / +0.2 / -0.1 | F--G | +11.2 / +0.1 / +0.3 | F--G | +11.8 / +0.2 / +0.3 | F--G | 0 | fail |
| U2+S3+R1+P1 | H1 | +4.3 / +0.5 / +0.2 | F--G | +2.9 / +0.3 / +1.2 | ---G | +2.8 / +0.5 / +0.6 | ---G | 0 | fail |
| U2+S3+R1+P1 | HB | +3.4 / +0.6 / +0.0 (sat.) | F--G | +4.4 / +0.6 / +1.5 | F--G | +1.8 / +0.9 / +0.7 | ---G | 0 | fail |
| U2+S3+R1+P2 | H1 | +2.6 / +0.6 / +0.8 | ---G | +3.0 / +0.2 / +1.6 | ---G | +3.3 / +0.7 / +0.6 | F--G | 0 | fail |
| U2+S3+R1+P2 | HB | +2.9 / +0.3 / +0.3 | ---G | +2.8 / +0.2 / +1.6 | ---G | +3.1 / +0.8 / +0.8 | F--G | 0 | fail |
| U2+S3+R2+P1 | H1 | +3.1 / +0.1 (sat.) / -0.5 | F--G | +11.7 / +0.9 (sat.) / +0.2 | F--G | +4.0 / +0.9 (sat.) / +0.3 | F--G | 0 | fail |
| U2+S3+R2+P1 | HB | +3.5 / -0.3 (sat.) / +0.0 | F--G | +14.1 / +0.5 (sat.) / +0.1 | F--G | +13.1 / +0.6 (sat.) / +0.2 | F--G | 0 | fail |
| U2+S3+R2+P2 | H1 | +3.4 / +0.5 (sat.) / +0.1 | F--G | +9.4 / +0.7 (sat.) / +0.4 | F--G | +4.3 / +0.5 (sat.) / -0.0 | F--G | 0 | fail |
| U2+S3+R2+P2 | HB | +3.6 / +0.3 (sat.) / -0.0 | F--G | +10.3 / +0.8 (sat.) / +0.1 | F--G | +8.9 / +0.7 (sat.) / +0.1 | F--G | 0 | fail |
| U2+S4+R1+P1 | H1 | +8.3 / +1.1 / -0.7 | F--G | +6.6 / -0.0 / +1.9 | F--G | +6.6 / +0.8 / +0.5 | F--G | 0 | fail |
| U2+S4+R1+P1 | HB | +7.0 / +0.8 / +1.3 | F--G | +7.2 / +0.1 / +2.2 | F--G | +5.6 / +0.6 / +0.4 | F--G | 0 | fail |
| U2+S4+R1+P2 | H1 | +9.6 / +1.0 / +0.7 | F--G | +5.0 / +0.2 / +2.3 | F--G | +6.8 / +0.9 / +0.6 | F--G | 0 | fail |
| U2+S4+R1+P2 | HB | +5.9 / +1.0 / +0.9 | F--G | +5.0 / +0.0 / +1.7 | F--G | +6.2 / +0.6 / +0.5 | F--G | 0 | fail |
| U2+S4+R2+P1 | H1 | +7.1 / +0.5 (sat.) / -0.4 | F--G | +12.1 / +1.1 (sat.) / +0.1 | F--G | +8.8 / +0.9 (sat.) / +0.7 | F--G | 0 | fail |
| U2+S4+R2+P1 | HB | +6.4 / +0.1 (sat.) / +0.5 | F--G | +11.9 / +0.9 (sat.) / +0.4 | F--G | +7.9 / +1.1 (sat.) / +0.1 | F--G | 0 | fail |
| U2+S4+R2+P2 | H1 | +8.0 / +1.7 (sat.) / -0.2 | F--G | +8.5 / +1.2 (sat.) / +0.2 | F--G | +7.8 / +0.7 (sat.) / +0.7 | F--G | 0 | fail |
| U2+S4+R2+P2 | HB | +7.4 / +0.5 (sat.) / +0.2 | F--G | +6.8 / +1.1 (sat.) / -0.1 | F--G | +6.8 / +0.5 (sat.) / +0.2 | F--G | 0 | fail |
| U3+S1+R1+P1 | H1 | +11.4 / +1.9 / +2.9 | ---G | +9.2 / -0.2 / +2.8 | ---G | +5.5 / -0.5 / +2.3 | F--G | 0 | fail |
| U3+S1+R1+P1 | HB | +10.4 / +0.9 / +5.2 | --SG | +8.1 / -0.3 / +3.6 | --SG | +7.4 / +0.2 / +2.7 | F--G | 0 | fail |
| U3+S1+R1+P2 | H1 | +5.0 / -0.8 / +1.9 | F--G | +7.9 / -0.4 / +3.2 | F-SG | +5.1 / -0.9 / +1.9 | F--G | 0 | fail |
| U3+S1+R1+P2 | HB | +4.9 / -0.9 / +1.9 | F--G | +9.2 / -0.4 / +3.0 | F-SG | +6.1 / -0.8 / +2.7 | F--G | 0 | fail |
| U3+S1+R2+P1 | H1 | +5.9 / +0.1 / +1.2 | F--G | +8.4 / -0.1 / +0.0 | F--G | +7.8 / +0.2 / +0.1 | F--G | 0 | fail |
| U3+S1+R2+P1 | HB | +9.2 / +0.3 / +1.2 | F--G | +6.7 / -0.3 / +0.5 | F--G | +6.9 / -0.2 / -0.5 | F--G | 0 | fail |
| U3+S1+R2+P2 | H1 | +10.2 / +1.7 / +1.3 | F--G | +5.1 / +2.0 / +1.1 | F--G | +5.0 / +1.7 / +0.9 | F--G | 0 | fail |
| U3+S1+R2+P2 | HB | +6.8 / +1.6 / +0.4 | F--G | +4.1 / +1.4 / +0.8 | F--G | +4.7 / +1.9 / +0.4 | F--G | 0 | fail |
| U3+S2+R1+P1 | H1 | +2.9 / +0.0 (sat.) / -1.4 | ---G | +4.4 / +0.0 (sat.) / -0.3 | F--G | +4.5 / -0.2 / -0.0 | F--G | 0 | fail |
| U3+S2+R1+P1 | HB | +2.7 / +0.0 (sat.) / -0.0 (sat.) | ---G | +3.5 / +0.0 (sat.) / +0.6 (sat.) | F--G | +3.3 / -0.1 / +0.3 | F--G | 0 | fail |
| U3+S2+R1+P2 | H1 | +6.7 / +0.0 (sat.) / +2.4 | F--G | +6.1 / +0.0 (sat.) / +2.4 | F--G | +5.6 / -0.2 / +2.1 | F--G | 0 | fail |
| U3+S2+R1+P2 | HB | +6.0 / +0.0 (sat.) / +2.1 | F--G | +8.7 / +0.0 (sat.) / +3.3 | F-SG | +5.5 / -0.4 / +2.0 | F--G | 0 | fail |
| U3+S2+R2+P1 | H1 | +4.0 / -0.1 / -0.7 | F--G | +4.3 / -0.7 / -1.3 | F--G | +4.4 / -0.3 / -0.8 | F--G | 0 | fail |
| U3+S2+R2+P1 | HB | +3.8 / -0.3 / -0.5 | F--G | +3.6 / -0.5 / -1.5 | F--G | +3.0 / -0.1 / -0.7 | ---G | 0 | fail |
| U3+S2+R2+P2 | H1 | +4.8 / +0.3 / +1.3 | F--G | +4.2 / +0.2 / +1.3 | F--G | +4.7 / +1.4 / +0.9 | F--G | 0 | fail |
| U3+S2+R2+P2 | HB | +5.9 / +0.6 / +0.6 | F--G | +4.0 / +0.5 / +0.9 | F--G | +5.5 / +0.9 / +0.4 | F--G | 0 | fail |
| U3+S3+R1+P1 | H1 | +8.2 / -0.5 / +0.7 (sat.) | F--G | +6.8 / -0.9 / +1.6 (sat.) | F--G | +7.7 / -0.3 / +0.9 | F--G | 0 | fail |
| U3+S3+R1+P1 | HB | +6.5 / -0.4 / +1.9 (sat.) | F--G | +6.3 / -1.2 / +1.7 (sat.) | F--G | +6.2 / -0.4 / +1.0 (sat.) | F--G | 0 | fail |
| U3+S3+R1+P2 | H1 | +6.6 / -0.7 / +2.5 | F--G | +9.0 / -0.8 / +3.2 | F-SG | +5.4 / -0.3 / +2.3 | F--G | 0 | fail |
| U3+S3+R1+P2 | HB | +9.2 / -0.4 / +3.1 | F-SG | +6.9 / -0.7 / +2.7 | F--G | +4.5 / -0.3 / +2.2 | F--G | 0 | fail |
| U3+S3+R2+P1 | H1 | +8.0 / +0.5 / -1.9 | F--G | +8.9 / +1.2 / -2.3 | F--G | +7.5 / +0.8 / -1.9 | F--G | 0 | fail |
| U3+S3+R2+P1 | HB | +7.2 / +1.0 / -2.5 | F--G | +7.2 / +1.1 / -2.6 | F--G | +7.5 / +0.8 / -2.8 | F--G | 0 | fail |
| U3+S3+R2+P2 | H1 | +5.3 / +1.6 / +0.9 | F--G | +4.8 / +1.9 / +0.9 | F--G | +5.4 / +1.3 / +0.7 | F--G | 0 | fail |
| U3+S3+R2+P2 | HB | +4.7 / +1.9 / +0.3 | F--G | +4.1 / +1.3 / +0.6 | F--G | +4.5 / +1.4 / -0.0 | F--G | 0 | fail |
| U3+S4+R1+P1 | H1 | +627.1 / +2.0 / +3.1 | --SG | +157.7 / +0.7 / +2.6 | ---G | +175.6 / -0.2 / +6.8 | --SG | 0 | fail |
| U3+S4+R1+P1 | HB | +440.4 / +2.0 / +3.6 | --SG | +88.6 / +0.6 / +3.1 | --SG | +199.3 / -0.3 / +7.5 | --SG | 0 | fail |
| U3+S4+R1+P2 | H1 | +300.7 / +1.6 / +3.5 | --SG | +168.3 / +2.3 / +7.0 | F-SG | +229.3 / +1.4 / +8.2 | F-SG | 0 | fail |
| U3+S4+R1+P2 | HB | +452.8 / +1.4 / +6.4 | --SG | +153.7 / +2.9 / +3.1 | F-SG | +197.5 / +1.3 / +7.5 | F-SG | 0 | fail |
| U3+S4+R2+P1 | H1 | +87.9 / +0.8 (sat.) / +2.2 | F--G | +75.9 / +0.6 (sat.) / +1.8 | F--G | +79.9 / +0.8 (sat.) / +2.6 | F--G | 0 | fail |
| U3+S4+R2+P1 | HB | +96.1 / +1.1 (sat.) / +2.1 | ---G | +63.9 / +0.7 (sat.) / +1.8 | F--G | +73.4 / +0.6 (sat.) / +3.0 | F--G | 0 | fail |
| U3+S4+R2+P2 | H1 | +94.5 / +0.5 (sat.) / +1.8 | F--G | +81.3 / +0.3 (sat.) / +1.7 | F--G | +89.1 / +0.8 (sat.) / +2.3 | F--G | 0 | fail |
| U3+S4+R2+P2 | HB | +93.7 / +0.4 (sat.) / +1.1 | F--G | +84.2 / +0.5 (sat.) / +0.8 | F--G | +100.5 / +0.9 (sat.) / +1.3 | F--G | 0 | fail |
| U4+S1+R1+P1 | H1 | +2.4 / +0.5 / +1.1 | ---- | +0.8 / -1.3 / +0.9 | ---- | +2.9 / +0.1 / +1.1 | ---- | 0 | fail |
| U4+S1+R1+P1 | HB | +1.3 / +0.1 / +2.4 | ---- | -0.4 / -1.1 / +1.6 | ---- | +0.9 / -0.4 / +1.2 | ---- | 0 | fail |
| U4+S1+R1+P2 | H1 | +12.8 / -0.7 / +2.9 | F--- | +7.0 / -1.7 / +2.4 | F--- | +9.5 / -0.1 / +4.0 | F-S- | 0 | fail |
| U4+S1+R1+P2 | HB | +5.7 / -1.1 / +2.6 | F--G | +5.7 / -2.2 / +2.1 | F--G | +8.0 / -0.2 / +4.1 | F-S- | 0 | fail |
| U4+S1+R2+P1 | H1 | +4.4 / +0.7 / +0.6 | F--G | +2.1 / +0.2 / -0.1 | ---G | +2.5 / +0.3 / -0.4 | ---G | 0 | fail |
| U4+S1+R2+P1 | HB | +4.4 / +0.3 / +0.5 | F--- | +2.5 / +0.1 / -0.8 | ---G | +2.6 / +0.4 / +0.1 | ---G | 0 | fail |
| U4+S1+R2+P2 | H1 | +9.7 / +2.0 / -0.3 | F--G | +10.1 / +0.3 / +2.6 | F--G | +6.7 / +1.4 / -0.7 | F--G | 0 | fail |
| U4+S1+R2+P2 | HB | +6.7 / +1.6 / -0.9 | F--- | +10.0 / -0.1 / +2.0 | F--G | +7.2 / +1.2 / -1.0 | F--G | 0 | fail |
| U4+S2+R1+P1 | H1 | -0.1 / +0.0 / -0.3 | ---- | +0.1 / -0.7 (sat.) / -0.1 | ---G | +0.4 / +0.0 / +0.1 | ---G | 0 | fail |
| U4+S2+R1+P1 | HB | -0.3 / +0.3 / -0.2 | ---- | +0.0 / -0.7 (sat.) / +0.7 (sat.) | ---G | +0.1 / +0.0 / +0.2 (sat.) | ---G | 0 | fail |
| U4+S2+R1+P2 | H1 | +2.9 / +0.2 (sat.) / -0.1 (sat.) | ---- | +4.5 / -0.3 (sat.) / +1.8 (sat.) | F--G | +3.1 / +0.2 / +1.1 (sat.) | F--G | 0 | fail |
| U4+S2+R1+P2 | HB | +0.7 / +0.2 / +0.3 (sat.) | ---- | +3.5 / -0.5 (sat.) / +1.9 (sat.) | F--G | +3.9 / +0.3 / +1.4 (sat.) | F--G | 0 | fail |
| U4+S2+R2+P1 | H1 | +0.6 / +0.2 / -0.1 | ---G | +0.4 / +0.1 / +0.3 | ---G | +0.8 / +0.0 / +0.1 | ---G | 0 | fail |
| U4+S2+R2+P1 | HB | -0.2 / +0.1 / +0.0 | ---G | +0.3 / +0.1 / +0.0 | ---G | +0.3 / -0.3 / -0.2 | ---G | 0 | fail |
| U4+S2+R2+P2 | H1 | +2.4 / -0.1 / -0.0 | ---G | +9.2 / -0.2 / +2.2 | F--G | +3.0 / -0.3 / -0.3 | ---G | 0 | fail |
| U4+S2+R2+P2 | HB | +1.3 / -0.2 / +0.2 | ---G | +6.5 / -0.5 / +2.2 | F--G | +3.4 / -0.3 / -0.6 | F--G | 0 | fail |
| U4+S3+R1+P1 | H1 | +0.3 / -0.2 / -0.3 | ---G | +1.1 / -0.7 / -0.1 (sat.) | ---- | +0.7 / -0.1 / +0.2 (sat.) | ---- | 0 | fail |
| U4+S3+R1+P1 | HB | -0.3 / +0.0 / -0.4 (sat.) | ---- | +0.2 / -0.8 / +0.5 (sat.) | ---- | +0.7 / -0.1 / +0.3 (sat.) | ---- | 0 | fail |
| U4+S3+R1+P2 | H1 | +3.0 / +0.4 / +0.2 (sat.) | F--G | +5.0 / -0.4 / +1.9 (sat.) | F--G | +3.1 / -0.1 / +1.1 (sat.) | F--G | 0 | fail |
| U4+S3+R1+P2 | HB | +1.1 / -0.0 / +0.6 (sat.) | ---- | +3.6 / -1.2 / +1.4 (sat.) | F--G | +3.0 / -0.1 / +1.1 (sat.) | F--G | 0 | fail |
| U4+S3+R2+P1 | H1 | +0.9 / +0.1 / +0.2 | ---G | +1.5 / -0.5 / +0.9 | ---G | +0.8 / +0.6 / -0.5 | ---G | 0 | fail |
| U4+S3+R2+P1 | HB | -0.0 / -0.1 / -0.3 | ---G | +0.8 / -0.3 / +1.0 | ---G | +0.4 / +0.4 / -0.3 | ---G | 0 | fail |
| U4+S3+R2+P2 | H1 | +2.4 / +0.0 / -0.3 | ---G | +7.3 / -0.6 / +3.1 | F-SG | +2.3 / +0.2 / -0.7 | ---G | 0 | fail |
| U4+S3+R2+P2 | HB | +1.4 / -0.2 / +0.2 | ---- | +7.2 / -0.9 / +3.2 | F-SG | +2.5 / -0.1 / -0.9 | ---G | 0 | fail |

All means, sds, baselines and the word-shuffle diagnostic are in `results23/tables.md` and `results23/controls.json`.

## Voynich

**Not run.** `scripts23/237_voynich.py` reads the gate (`results23/method_pass.json`, 0 cells passed) and scheduled 0 jobs. `results23/voynich.json` lists the 224 variants as not run. No Voynich score, null, Timm-style fake comparison, or H2/H3 split result exists for this round, so there is nothing to report separately for sections (H2) or Currier languages (H3).

| Variants | Method passed | Voynich run | Voynich holds |
|---|---|---|---|
| 224 (56 x H1..H4) | 0 | 0 | not computed |

## What is and is not claimed

- Claimed: on masked Latin, Italian and English at Voynich size, the V8.6 forward proximity rule plus a position preference predicts held-out word placement better than a within-sentence shuffle and better than frequency plus position. The symmetric field does not, on words.
- Claimed: the frame-completeness score as preregistered does not distinguish real sentences from shuffled ones in any known language tested, and the fitted roles are not stable at this text size.
- Not claimed: anything about Voynich. A closed gate is not evidence that Voynich lacks sentence frames. It says this instrument cannot tell.
- No unit is given a meaning, a role or a translation.

## Deviations and disclosures (2026-11-21)

1. **Eval text touched before the 30-seed run.** Six single-seed smoke jobs and eight timing jobs ran on the Italian eval text while the pipeline was being built, and one timing job ran a Timm-style fake built on the Voynich skeleton (time and unit counts were read, no score). No real-Voynich job was ever run. No setting was changed because of these.
2. **Whole-word shuffle diagnostic added** (`ww`) for U2 and U3 after `METHOD23.md` was committed and before the controls. It is reported only; it is not in any pass rule.
3. **Self-test planted structure replaced.** The first version planted the pooled real-language reference structure, which is too weak to recover (held-out gain 0.001 bits). It was replaced by a sharp cyclic structure before the controls.
4. **`data10/` controls are not positive controls here.** The preregistration names both the UD treebanks and the `data10/` texts. Only the treebanks went through the pass rule; Bede was used for the substitution check.
5. **Within-page shuffle and Timm-style nulls were built but never run**, because they belong to the Voynich phase.
6. **Restarts were tried on dev splits and not adopted** (best of 5 restarts raised Italian held-out gain from 0.09 to 0.12 on dev; one annealed run per fit was kept as written).
7. **GPU not used.** All compute was CPU (14 processes, 143 minutes for the controls). No model port was touched.

Choices the preregistration left open and `METHOD23.md` fixed before the controls (not deviations, but they shape the result): the model form, reference-anchored role names, the block split standing in for H2-H4 on controls, H4 as hand 2 vs hand 3, random joins as the controls' U4, the pooled-sd z, and the frame-completeness definition.

## Limitations

- **The gate closed on one score, but dropping it would not open it for words.** Without the frame-completeness check, 2 of 112 cells would pass (U3+S4+R1+P2@H1, U3+S4+R1+P2@HB), both word parts inside a single word (U3+S4). There the "sentence" is one word, and the order found is the prefix-root-suffix order that the splitter itself creates. No whole-word variant has fit, stability and gold agreement together in two languages; stability fails almost everywhere.
- **Frame completeness needs a different null.** A test that keeps the fitted roles and asks whether entities and actions are spread across sentences more evenly than chance would be order-free but not refit-dependent. That is a new preregistration, not a rescue of this one.
- **English-derived parts.** The structure templates and the R2 reference come from English. Latin's looser order matches them less (frame completeness 0.28 against 0.46 to 0.48).
- **Role names are fragile.** On the self-test the classes were recovered (ARI 0.93) but with permuted names (named accuracy 0.20) because the planted structure was symmetric. Frame completeness depends on the names.
- **One annealed run per fit.** The search does not find the same optimum twice.
- **Controls use true sentences as "lines".** Voynich lines may not be sentences; this was not reached.

## Next steps

1. Preregister a frame score that survives its own positive control (see above), and require the planted-structure self-test to pass on it first.
2. Keep P2, drop P1 for word units.
3. For sub-word units use the whole-word shuffle as the null.
4. More text per fit, or fewer free parameters (fit only the top few hundred types), to get stable roles.

## Files

| Path | Content |
|---|---|
| `scripts23/PREREG23_SENTENCE_FRAMES.md`, `METHOD23.md` | Preregistration and the concrete method |
| `scripts23/sf23/`, `scripts23/kernel23_rs/` | Package (streams, sentences, splits, nulls, reference, cell, jobs, aggregate) and Rust kernel |
| `scripts23/231_role_maps.py` to `239_tables.py` | Run order: role maps, compatibility, self-test, dev choices, controls, method verdict, Voynich (gated), Voynich verdict, tables |
| `results23/role_collapse_R1.json` | 27 -> 7 collapse, R2 list, UPOS map, structures |
| `results23/compat_matrix.json`, `.png`, `.svg` | Compatibility matrix and figure |
| `results23/selftest.json`, `dev_choices.json` | Machinery checks; S3 window and U3 splitter choice |
| `results23/controls.json`, `method_pass.json`, `tables.md` | Every control number, the gate, full tables |
| `results23/voynich.json` | The 224 variants, all not run |
| `results23/raw/` | Per-job logs (27,360 lines, not in git) |
| `vendor/vadugwi-v86/` | The V8.6 files read, without the charge lexicon |
