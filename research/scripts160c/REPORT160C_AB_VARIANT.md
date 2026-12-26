# Round 160c under Wave 6 Proposal AB: do BAR and HOOK p/f gallows diverge distributionally?

The operational preregistration is `scripts160c/PREREG160C_AB_VARIANT.md`, locked before this battery ran. It implements the 160c arm of `PREREG_WAVE6_TEST_PROPOSALS` Proposal AB, whose design and gate differ from the spent `PREREG160C_R28_EYE_LABELS.md` (whose UNTESTABLE_INSTRUMENT (power) verdict stands as run). The script is `scripts160c/1602_ab_variant.py`. Results: `results160c_ab/controls_160c_ab.json` (written first) and `results160c_ab/eval_160c_ab.json`.

Data: the certified labels banked by the PREREG160C run, 306 crops (BAR 107, HOOK 199), repeat kappa 0.773. Proposal AB's consumption gate (kappa ≥ 0.60) is met. Everything here is structural. No glyph is given a sound or a meaning.

## Verdict

**CERTIFIED_VARIANT_SPLIT.** Two of the eight tests reach Proposal AB's gate (p_holm < 0.01), and the own-shuffle control is clean.

| Test | Axis | G | null mean ± sd | z | p | p_holm | Call |
|---|---|---|---|---|---|---|---|
| T1 | page (3 pages with ≥ 10 certified) | 0.42 | 1.12 ± 1.58 | −0.44 | 0.659 | 1.000 | no |
| T2 | **hand** | 27.16 | 5.60 ± 1.70 | 12.65 | 0.0001 | **0.0008** | **SPLIT** |
| T3 | section | 4.05 | 8.71 ± 3.25 | −1.43 | 0.985 | 1.000 | no |
| T4 | Currier | 2.56 | 7.47 ± 2.10 | −2.34 | 0.999 | 1.000 | no |
| T5 | paragraph-first line | 1.02 | 1.10 ± 1.53 | −0.05 | 0.418 | 1.000 | no |
| T6 | **word position** | 87.33 | 1.62 ± 2.05 | 41.86 | 0.0001 | **0.0008** | **SPLIT** |
| T7 | next-unit class | 5.71 | 5.33 ± 2.71 | 0.14 | 0.363 | 1.000 | no |
| T8 | letter (p vs f) | 0.02 | 0.86 ± 1.22 | −0.69 | 0.882 | 1.000 | no |

Control: 30 own-shuffle seeds (the certified labels randomly reassigned across the set, full battery each time) produced **zero** calls at p_holm < 0.01, against a validity limit of 3 seeds in 30. The instrument is valid under Proposal AB's control rule.

## The split

**Word position is the large effect.** A gallows at the start of a word is HOOK in 117 of 125 certified cases (0.936). A gallows inside a word is HOOK in only 82 of 181 (0.453), so the flat bar is the majority form word-internally. The variant choice is governed first by where in the word the gallows stands.

**Hand is the second effect, and it is not the first one in disguise.** Overall HOOK share by hand: Hand 1 0.763 (58 of 76), Hand 3 0.712 (99 of 139), Hand 2 0.522 (36 of 69), Hand 5 0.211 (4 of 19). Descriptively (not a separate test): the word-position effect holds inside every hand with enough crops (word-initial HOOK 0.92, 0.91, 0.96 for Hands 1, 2, 3), and the hands still separate word-internally (non-initial HOOK: Hand 5 0.067, Hand 2 0.326, Hand 3 0.537, Hand 1 0.595). So each scribe runs the same positional rule with his own baseline: Hand 5 reaches for the flat bar inside words far more than the others. In the framing PREREG160C used, the position effect fits "two signs or a scribal habit"; the hand effect fits penmanship layered on top of it.

**What does not split:** the letter itself (p 0.653 HOOK vs f 0.643, as flat a null as the battery contains), paragraph-first lines (0.662 vs 0.581, p = 0.42 under this battery, consistent with the earlier run's descriptive gap being within noise at this n), section, Currier, next-unit class, and page (only 3 pages carried ≥ 10 certified crops, so the page test is thin and its null is weak evidence).

## Relation to the earlier 160c run

The two runs do not contradict each other. PREREG160C asked whether a six-test battery, gated by a positive control that plants a paragraph-position effect, could certify associations; its instrument failed its own power gate and it certified nothing. Proposal AB asked a different question with a different gate (own-shuffle control, p_holm < 0.01) over a battery that includes word position, and on that spec the split certifies. The paragraph-first contrast is null in both. Anyone citing this round should cite both: the AB verdict is a verdict under AB's gates.

## Limits

1. The certified set is 306 of the 1,395-instance pool, and it is paragraph-first-heavy (263 of 306), so position-within-line and page-level questions remain thin.
2. T2's null permutes within section only (per the locked preregistration); the hand × word-position breakdown above is descriptive support, not a ninth test.
3. One rater. The labels carry repeat kappa 0.773 but no inter-rater kappa exists; a second rater's pass 1 remains the open repair if the split is ever challenged on label quality.
