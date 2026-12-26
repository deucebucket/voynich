> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 23 method: how the preregistration is made concrete

Written 2026-11-21, after `PREREG23_SENTENCE_FRAMES.md` and before any control or Voynich run. The preregistration fixes the axes, scores, controls and pass rules. This file fixes every choice it left open. Changes after the first control run go in the report's Deviations section.

## Source

VADUGWI V8.6 from an external reference implementation (not published in this kit), copied to `vendor/vadugwi-v86/` (formula doc, `proximity.py`, `word_classifier.py`, `structures.py`, `pendulum.py`, `shared.py`). The charge lexicon (`forces_curated.py`, `vocabulary.py`) was not fetched and is not used.

## Model (the structural layers only)

Every unit type gets one role. For a unit at position `i` of a sentence:

```
p(role_i = k | context) = mu * Pos[bin_i, k] + (1 - mu) * sum_j lam_ij * A[role_j, k]
```

- `Pos` is the role-position preference over five position bins (first, second, middle, second-last, last), as in round 11.
- `A[a, k]` is the proximity influence of a neighbour with role `a` on a unit having role `k`.
- **P1 (V8.5 symmetric field):** neighbours `j` on both sides inside the sentence, weight `0.90^|i-j|`, dropped below 0.1 (so up to 21 units away). The score is then a pseudo-likelihood (each unit predicted from both sides).
- **P2 (V8.6 forward operator):** only the 3 units before `i`, weight `0.5^(gap-1)` (1, 0.5, 0.25).
- `lam_ij` are the weights normalised to sum to 1 over the neighbours that exist. A unit with no neighbour is predicted from `Pos` alone.
- Types seen fewer than 2 times in the fit half share one fixed extra class RARE. It is predicted and used as context like a role but is never fitted.

**Fitting.** The assignment maximises, on the fit half, the gain `sum_i log p(role_i | context) - sum_i log pi(role_i)` where `pi` is the role frequency. This is the class-language-model likelihood of the units, so putting every type in one role gains nothing. Search: annealed type-by-type resampling (a Rust kernel, `scripts23/kernel23_rs`), `A`, `Pos`, `mu` re-estimated by one EM step per sweep.

**Roles get their names from a reference structure.** `Pos` and `A` start from, and keep a Dirichlet prior at, a reference structure measured on gold-labelled text (prior mass = 5% of the fit-half units). This is the owner's hypothesis [project hypothesis, see Research Questions in the ledger]: class `k` starts out behaving like role `k`.
- R1 reference: UD gold labels mapped to the 7 roles (`results23/role_collapse_R1.json`), from the `struct` splits of Latin PROIEL, Italian ISDT and English EWT. For a control language the reference leaves that language out. For Voynich and its nulls all three are pooled.
- R2 reference: the V8.6 word classifier itself (`word_classifier.py` with an empty charge vocabulary, so EMOTIONAL never fires) run on the English EWT `struct` split. R2 is the 27 roles minus EMOTIONAL = 26. R2 is English-derived for every target, including the English control, where it is an own-language reference.
- The reference uses the same sentence definition as the variant (sentence, paragraph or window). For glyph and word-part units the word-level reference is used unchanged ("each symbol being a word").

**Baseline (frequency + position).** The same fit with `mu = 1`: roles are chosen to maximise position information only, same role count, same reference prior on `Pos`, no proximity.

## Axes

- **U1** EVA word. **U2** glyph (lib10 10b tokenisation; letters for the controls). **U3** word parts: first `p` units = prefix, last `s` units = suffix, rest = root, part types carry their slot; words of `p + s` units or fewer stay whole. `(p, s)` is picked from {(1,1), (1,2), (2,1), (2,2)} on the control `dev` splits (largest mean held-out gain per word, U3/S1/R1/P2, 5 seeds). **U4** `lib10.merge_uncertain_spaces`. Controls have no uncertain spaces, so for U4 they join adjacent words inside a sentence at random at Voynich's rate (uncertain / all in-line spaces).
- **S1** line (controls: the sentence). **S2** paragraph (controls: round-11 paragraph proxies). **S3** windows of `k` consecutive units inside a page, `k` picked from {4, 6, 8, 12} on the control `dev` splits (U1/R1/P2, 5 seeds, largest mean held-out gain) and used for every U. **S4** one word, only with U2 and U3. No sentence bridges a lib10 `brk`.
- **H1** random half of pages (controls: documents), a new split per seed. **H2** herbal vs all other sections. **H3** Currier A vs B. **H4** hand 2 vs hand 3 (the two large hands that both write language B, so H4 is not H3 again; other hands are left out of H4). Controls have no section, dialect or hand: their analogue for H2, H3 and H4 is one **block split** (first half of the documents in corpus order vs the second half). A Voynich variant on H2/H3/H4 needs the method to pass on the block split.
- Every run fits both halves and scores each on the other. Held-out scores are the mean of the two directions.

## Scores

1. **Predictive fit:** held-out gain in bits per unit, `mean_i log2 [p(role_i | context) / pi(role_i)]`, all parameters from the fit half. Drop = fit-half gain minus held-out gain.
2. **Frame completeness:** share of held-out sentences of 2+ units that contain the core items (at least one ENTITY-like and one ACTION-like unit) and match at least one role-sequence structure. Structures are the V8.6 ones documented as pure role sequences, collapsed to R1 (`role_collapse_R1.json`); a template matches in order, adjacent once FUNCTION units are removed. The core share and the structure share are also reported. R2 roles are collapsed to R1 for this score.
3. **Stability:** adjusted Rand index between the two halves' role assignments over types fitted in both. Per-type agreement is reported too.
4. **Gold agreement (treebank controls, U1 and U4 only):** adjusted Rand index between the fitted role and the gold 7-role label over held-out tokens of fitted types.

## Controls, nulls, statistics

- Positive controls: Latin PROIEL, Italian ISDT, English EWT `eval` splits, cut by whole documents to the Voynich running-text size (35,070 words), every word replaced by an id.
- Nulls shuffle the units (whatever plays a word), keeping every boundary: within line (controls: within sentence) and within page (controls: within document). Each null seed is re-fitted from scratch.
- Timm-style fake: the round-1 self-citation generator re-run with 30 seeds on the 10b Voynich skeleton, then carved like the variant.
- Substitution Latin: a substitution cipher on Bede's letters; the masked ids must be identical to plain Bede's and so must every score.
- 30 seeds for every real run and every null. `z = (mean_real - mean_null) / sqrt(sd_real^2 + sd_null^2)`.
- "Beats the baseline" = the 95% t-interval of the mean paired difference (same seed, same split) lies above 0.
- A score is **saturated** when real and null means are both above 0.98 or both below 0.02; it then counts as uninformative, not as a pass.
- Method pass for a variant (U, S, R, P) on a split type: in at least 2 of the 3 languages, fit and completeness each have z >= 3 against the within-line null and beat the baseline, stability has z >= 3, and (U1, U4 only) gold agreement beats the baseline.
- Voynich pass: fit, completeness and stability each have z >= 3 against within-line, within-page and Timm, and the drop is no larger than the largest mean drop among the three controls for that variant and split type.

## Compatibility

`232_compat.py` writes the pairwise matrix. Exclusive: two options of one axis; S4 with U1 or U4. Shareable: P1 and P2 share the baseline fit (it has no proximity); the three scores share one fit. Everything else is compatible and is run.
