> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 23 preregistration: do Voynich units form sentence frames that hold across the book?

Written 2026-11-21, before any round-23 Voynich number. Rules below are fixed; changes after the first Voynich run go in a dated "Deviations" section with the reason.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Question

Give each unit a VADUGWI structural role (stand-in for "the", "a", a subject, an action...). Is there an assignment under which (a) the units' sentences contain the parts a sentence has, and (b) the same assignment keeps holding on parts of the book it was not fitted on? No meanings, no English word weights, no translation.

## The VADUGWI part used

Only the language-agnostic layers of VADUGWI V8.6 (from an external reference implementation, not published in this kit): the role inventory, role-position preferences, proximity (both the old symmetric 0.90^d field and the V8.6 forward operator, 3 words, halving), and the role-sequence structures. The English lexicon (word charges) is NOT used. Roles may be collapsed to a smaller set (e.g. FUNCTION, ENTITY, ACTION, MODIFIER, SELF, OTHER, OPERATOR) where the 27 are English-specific; the collapse map is written before the controls run.

## Variant axes (the "multiple ways")

| Axis | Options |
|---|---|
| **U: unit (what plays a word)** | U1 EVA word (transcribed spaces); U2 glyph (each symbol a word); U3 word parts (fixed prefix/root/suffix splitter, decided on controls); U4 alternative carving (uncertain spaces joined) |
| **S: sentence (what plays a sentence)** | S1 line; S2 paragraph; S3 fixed windows of k units (k from controls); S4 one EVA word (each group of symbols a sentence; only with U2/U3) |
| **R: role set** | R1 collapsed 7 roles; R2 the full V8.6 roles that are not lexicon-bound |
| **P: proximity rule** | P1 symmetric 0.90^d (V8.5); P2 forward operator (V8.6) |
| **H: held-out split** | H1 random half of pages; H2 by section (fit herbal, test others and reverse); H3 by Currier language A vs B; H4 by hand |

A variant is one choice per axis. Every variant runs on the controls first.

## Compatibility (the Venn diagram)

A generated matrix (`results23/compat_matrix.json` and a figure) records for every pair of variant choices whether they are:
- **compatible**: can run together in one variant (e.g. U2 + S4, U1 + S1);
- **exclusive**: the same axis, or meaningless together (S4 needs U2 or U3; U4 changes U1's units so U1 and U4 never share a fit);
- **shareable**: different variants that can reuse one fitted assignment (e.g. H1 fit reused for P1 and P2 scoring).

Every compatible combination is run; none is skipped silently. The report lists any combination left out and why.

## Scores (no labels needed)

For a fitted assignment, on HELD-OUT text only:
1. **Frame completeness:** share of held-out sentences whose role sequence contains the core items of a sentence under the structures (at least one ENTITY-like and one ACTION-like, plus whatever the structure set requires), and share matching any of the role-sequence structures.
2. **Predictive fit:** log-likelihood per unit of the held-out role sequences (position preference + proximity), i.e. how well the rules predict where units sit.
3. **Stability:** agreement of each unit's role between independent fits on disjoint halves (adjusted Rand / per-type agreement), restricted to types seen in both.

## Controls and nulls (all through the same pipeline, same sizes as Voynich running text)

- **Positive controls:** masked (every word replaced by an id) Latin, Italian and English from `data11/raw` UD treebanks and `data10/` controls, run with every U and S option they admit (U2 = letters as units, S4 = one word as a sentence). For treebanks, recovered roles are also scored against gold POS.
- **Baseline:** a frequency + position-only model with the same role count and no VADUGWI layers. VADUGWI must beat it to count.
- **Nulls (≥30 seeds each):** Voynich shuffled within line; shuffled within page; Timm-style generated text; substitution-encrypted Latin (must behave like Latin).

## Pass rules

- **Method passes for a variant** if, on at least two of the three positive-control languages, held-out predictive fit and frame completeness beat both the within-line shuffle null (z ≥ 3 over ≥30 seeds) and the frequency+position baseline (paired, 95% interval above 0), and stability beats its shuffle null at z ≥ 3. For treebanks, gold-POS agreement must beat the baseline.
- **A variant whose method fails is NOT run on Voynich** (its Voynich number is never computed).
- **Voynich holds up for a variant** if all three held-out scores beat the within-line and within-page shuffle nulls (z ≥ 3) and the Timm-style fake, and the drop from fit to held-out text is no larger than the largest drop seen across the positive controls for the same variant. Section (H2) and Currier (H3) splits are reported separately; holding on H1 but not H2/H3 is reported as "holds within a dialect/section only".
- Saturated metrics (all variants at ceiling or floor) are reported as uninformative, not as passes.

## What is NOT claimed

No unit is given a meaning. A role is a position class ("behaves like a glue word"), not a translation. A pass says the text has a stable sentence-frame structure under these rules; a fail rules out this frame family for that unit/sentence choice.

## Compute

Batched search may run on a GPU only through the project's job scheduler at the lowest priority, or on CPU. Resumable, with progress logging. No direct calls to model ports.
