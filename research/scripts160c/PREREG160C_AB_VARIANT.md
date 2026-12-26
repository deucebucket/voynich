> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 160c under Wave 6 Proposal AB (R28 gallows variant divergence)

Locked 2026-11-27 by Carl, at the project owner's direction, before the battery below was run on the real labels. This is the operational form of the 160c arm of `PREREG_WAVE6_TEST_PROPOSALS` Proposal AB. It does not reopen `PREREG160C_R28_EYE_LABELS.md`, which is spent: its verdict (UNTESTABLE_INSTRUMENT, power) stands as run. Proposal AB specifies a different test of the same labels, with its own gate, and this document fixes that test's operational details in advance.

## Data (already public inside the project)

- The certified labels from the PREREG160C run: 306 crops where the project owner's two blinded passes agree, excluding `unclear` and `not-pf` (BAR 107, HOOK 199; `loop` was never used). Source: `results160c/labels_export_160c.jsonl`.
- Repeat Cohen's kappa 0.773 over the six classes. Proposal AB's consumption gate (kappa ≥ 0.60) is met.
- Variables per crop, from the Round 112 glyph instances and the ZL corpus: page, hand, section, Currier, paragraph-first line (corpus `pi`), word position (`word_pos`), next unit class in line order (`ch`/`sh`, `e`, `o`, `a`, `y`, other), letter (`p`/`f`).

## Question

Do eye-labelled flat-bar (BAR) and hooked (HOOK) p/f gallows show distinct distributional behaviour, within pages and across pages?

## Battery (G statistic throughout, as in PREREG160C)

Cross-page:
- **T1 page:** variant × page, pages with at least 10 certified crops. Null: labels permuted within hand × section.
- **T2 hand:** variant × hand, hands with at least 10. Null: labels permuted within section.
- **T3 section:** variant × section, sections with at least 10. Null: labels permuted within hand.
- **T4 Currier:** variant × Currier (A/B). Null: labels permuted within hand × section.

Within-page:
- **T5 paragraph-first line** vs other lines. Null: within hand × section.
- **T6 word-initial** vs not. Null: within hand × section.
- **T7 next-unit class** (six classes; line-final crops with no next unit excluded). Null: within hand × section.
- **T8 letter:** p vs f. Null: within hand × section.

10,000 permutations per test, seed 160400. Report G, null mean and sd, z, HOOK shares per category, empirical p, and Holm-adjusted p across T1–T8.

## Control (Proposal AB's own-shuffle control)

30 seeds: the certified labels are reshuffled across the whole certified set (the set's own labels, randomly reassigned) and the full battery is run each time (2,000 permutations per test inside the control). The instrument is valid only if the any-test call rate at p_holm < 0.01 is at most 10% of seeds (3 of 30). If the control fails, the verdict is UNTESTABLE_INSTRUMENT.

## Verdicts (Proposal AB's gate)

- `CERTIFIED_VARIANT_SPLIT`: kappa gate met, control valid, and at least one of T1–T8 reaches p_holm < 0.01. The passing tests are named.
- `CERTIFIED_VARIANT_NULL`: kappa gate met, control valid, and no test reaches p_holm < 0.01.
- `UNTESTABLE_INSTRUMENT`: the own-shuffle control fails.

No meaning is assigned to either form.
