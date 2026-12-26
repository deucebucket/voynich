# Preregistration: Round 160c, R28 repair (flat-bar vs hooked p/f gallows, from blinded eye labels)

Locked 2026-11-26, **before any eye label exists**. This is arm 2 of Gemini's corrected Proposal Q. Round 28's automatic image feature failed validation (kappa 0.35, 0.60 needed). The report's stated repair is to eye-label the p/f crops and test those labels.

## Data (data gate)
- Labels come from the workshop view "Gallows labelling (R28)" (workshop PR #579). There are 400 p/f instances from the Round 112 glyph instances (seed 28028). The crops are blinded: page, hand, Currier and section stay server-side.
- Labels: `bar`, `hook`, `loop`, `none`, `unclear`, `not-pf`. Two passes in different seeded orders.
- The test runs only when **both** of these hold:
  - **(a)** at least 90% of the crops are labelled in **both** passes by the same rater;
  - **(b)** repeat Cohen's kappa ≥ 0.60 over all six classes (Round 28's bar).
- If a second person labels pass 1, inter-rater kappa is reported too. It is required ≥ 0.60 only if available.
- Until the data gate is met, the verdict is `DEFERRED_AWAITING_LABELS`.
- The export is the agent-token `/r28/export`.

## Certified labels
- A crop's label is the pass-1 label where pass 1 and pass 2 agree. Disagreements, `unclear` and `not-pf` are excluded.
- The analysis classes are **BAR** (`bar`) vs **HOOK** (`hook` and `loop` together; loop is the closed form of the hook in R28's scheme). `loop` alone is reported descriptively.

## Tests (BAR vs HOOK share)
- **H1 position:** paragraph-first line vs other lines.
- **H2 word position:** word-initial vs not.
- **H3 hand:** chi-square over hands with at least 10 certified crops.
- **H4 section:** chi-square over sections with at least 10.
- **H5 context:** the next unit class after the gallows (`ch`/`sh`, `e`, `o`, `a`, `y`, other).
- **H6 letter:** p vs f.

Statistic: G (log-likelihood ratio) per test.
- Null for H1, H2, H5 and H6: labels permuted **within hand × section** cells. 10,000 permutations, seed 160300.
- Null for H3 and H4: labels permuted within section (H3) or within hand (H4).
- Report the null mean, sd, z, the ratio and the empirical p. Holm correction across H1–H6.

## Controls (run on the real metadata with simulated labels before the real labels are read; 30 seeds each)
- **PC-ASSOC:** labels drawn with P(HOOK) = 0.30 baseline, raised to 0.55 on paragraph-first lines. H1 must reach p_holm < 0.05 in ≥ 80% of seeds, at the real certified-label count.
- **NC-NULL:** labels drawn with P(HOOK) = 0.30 everywhere. Any H1–H6 call at p_holm < 0.05 must occur in ≤ 10% of seeds.
- If the real certified count is below the size at which PC-ASSOC reaches 80%, the verdict is `UNTESTABLE_INSTRUMENT` (power).

## Verdicts
- `CERTIFIED_SIGNAL`: controls pass, the data gate is met, and at least one of H1–H6 has p_holm < 0.05. The tests that pass are named. A position or context effect fits "two signs or a scribal habit". Hand or section effects alone fit "penmanship".
- `CERTIFIED_NULL`: controls pass and the data gate is met, but no test reaches p_holm < 0.05.
- `UNTESTABLE_INSTRUMENT` or `DEFERRED_AWAITING_LABELS` as defined above.

No meaning is assigned to either form.
