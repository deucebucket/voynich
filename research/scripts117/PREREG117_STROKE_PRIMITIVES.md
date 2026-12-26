> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

<!-- Imported from a private dossier document (mtime 2026-11-22 13:03:17) -->

# Preregistration: Internal Stroke Primitives, Recurring Modifiers, and Cursive Ductus (PREREG_STROKE_PRIMITIVES)

Date: 2026-11-22 | Status: Preregistration draft — to be merged before any formal statistic, R96 stroke-graph compression score, or CATMuS cursive comparison is computed. | Compliance note: No decipherment is attempted, no sounds or meanings are assigned to any glyph, stroke, or modifier, and no text is translated

| . |
| --- |

## 1. The Owner's Hypothesis (the project owner, verbatim)

- [project hypothesis, see Research Questions in the ledger]

- [project hypothesis, see Research Questions in the ledger]

- [project hypothesis, see Research Questions in the ledger]

- [project hypothesis, see Research Questions in the ledger]

- [project hypothesis, see Research Questions in the ledger]

- [project hypothesis, see Research Questions in the ledger]

- [project hypothesis, see Research Questions in the ledger]

- [project hypothesis, see Research Questions in the ledger]

## 2. Why This Is Distinct From Earlier Rounds

- Round 100 (REPORT100_DERIVED_SCRIPT.md) tested whether external source alphabets map onto Voynich via an edit grammar; its edit-grammar positive control (PC1) failed (recall 0.07 vs gate 0.50), so R100 cannot speak for or against internal stroke modification.

- Round 28 left p = decorated t undetermined.

- Round 93 showed that one-legged/curved-leg gallows (p, f) carry roofs (182/356) while straight-legged gallows (t, k) never do (0/246).

- This round tests internal composition inside the Voynich glyph inventory itself, separating deliberate base+modifier / featural structure from ordinary 14th/15th-century quill-pen cursive ductus (where Latin c, a, d, e, g, o, q and minim chains i, n, m, u also share c-curves and -minims).

## 3. Disclosed Exploratory Pilot (Full Transparency)

Before writing this preregistration, an exploratory check was run on transcription_EVA_corpus10b.txt (35,070 paragraph words, 156,461 units) to screen feasibility:

- The project owner's 16 mapped glyphs cover 94.2% of running glyph tokens (75.7% of all words); adding q = c + | (5,359 tokens) raises coverage from 94.2% to 97.7% of all running glyph tokens (~91% of words).

- Strong signal: ch -> sh (ctxJSD 0.028, 0.4th pctl; swap 0.366), k -> t (0.029, 0.7th pctl), f -> p (0.030, 1.1th pctl), k -> f (0.200, 4.7th pctl; swap 0.257), t -> p (0.152, 3.6th pctl; swap 0.251), parallel shift k->f vs t->p (cos +0.887). Closing-hook pairs (i->n, e->r, e->y, i->l) all jump from word-medial to word-final (cos +0.995 for e->r / i->n). Re-tokenized boundary F1 = 0.767 vs 0.484 +/- 0.239 for 50 random stroke-length reassignments.

- Negative / narrowed out: e -> a, e -> s, e -> r, i -> n, i -> l are not context-sharing interchangeable accents (ctxJSD 52nd–82nd pctl, swap 1%–6%); s shifts word-initial (+0.45) while r shifts word-final (+0.78), so they are kept separate below.

- Because corpus 10b ZL was seen in this pilot, all text tests below require confirmation on held-out EVAL pages (stratified 50/50 bifolium split) AND replication across at least two independent transcriptions (GC2a v101 and FG2a), while T3 (R96 vs CATMuS shape economy) is 100% blind.

## 4. Locked Base x Modifier Table (Fixed Before Running)

| Family | Base | Modifier | Resulting EVA glyph | Predicted role (from pilot / sketches) |
| --- | --- | --- | --- | --- |
| A. Gallows 2x2 | 1-loop straight (k) | Curved Leg | f | Context-sharing positional modifier (H1) |
| A. Gallows 2x2 | 2-loop straight (t) | Curved Leg | p | Context-sharing positional modifier (H1) |
| B. Bench | double-c bench (ch) | plume ) | sh | Context-sharing modifier pair (H1, benchmark) |
| C. Closing hooks | -minim (i) | right-closing curve ) | n | Word-final terminator on -runs (H2) |
| C. Closing hooks | -minim (i) | hooked 7 | l | Word-final terminator on -runs (H2) |
| C. Closing hooks | c-curve (e) | top arch | r | Word-final terminator on c-runs (H2) |
| C. Closing hooks | c-curve (e) | right curve ) + tail | y | Word-final terminator on c-runs (H2) |
| D. Non-final c-compounds | c-curve (e) | , ), top arch, P, \| | a, o, s, d, q | Tested for shape economy vs ductus (H3); not predicted to be interchangeable with e; q is 99.4% word-initial and 97.7% before o |

Note: Secondary exploratory extension (not in primary Holm family): benched gallows ckh/cth vs cfh/cph under the same Curved Leg factor.

## 5. Four Preregistered Tests

### T1 — 2x2 Gallows Curved Leg Factorial Test (H1)

- Data: Corpus 10b voynich_running (stratified 50/50 FIT/EVAL by section x Currier x hand; primary verdict on EVAL; replicated on GC2a and FG2a).

- Questions: (1) T1a parallel positional shift — cosine similarity between dPos(k->f) and dPos(t->p) over [word-initial, word-medial, word-final, line-initial, line-final, paragraph-initial], controlling for section x Currier x hand; (2) T1b parallel following-slot shift — correlation of log-odds ratios across following units (slot 2, top 12 + other) between f vs k and p vs t, within bifolium; (3) T1c symmetric stem-swap excess — mean stem-swap rate of (k, f) and (t, p) vs other core glyph pairs of matched frequency ratio.

- Nulls: 1,999 permutations of glyph labels across core glyphs (n >= 100) for T1a/T1c; within-bifolium label permutation for T1b.

- Positive control: Synthetic 2x2 featural modifier planted on Bede Latin and Dante Italian (2 base letters x 1 positional modifier shifting 20% of medial occurrences to word/line/paragraph-initial) — must pass T1a–T1c in >= 80% of 30 seeds.

- Negative control: Medieval Latin/Italian 2x2 visual quartets (b/d/p/q in Bede/Dante) and Timm fake — must not falsely fire T1a+T1b together.

- Falsified if: T1a and T1b fail Holm (alpha = 0.05) on EVAL, or k->f and t->p shift in opposite directions on following-slot distributions.

### T2 — Word-Final Closing-Hook Consistency Across c-Runs and -Runs (H2)

- Data: Corpus 10b EVAL + GC2a / FG2a replications.

- Questions: (1) T2a run-termination symmetry — share of i-runs (i, ii, iii) followed immediately by {n, l} and e-runs (e, ee, eee) followed immediately by {r, y} vs within-word glyph permutation and random 4-glyph core subsets (1,999 draws); (2) T2b re-tokenized boundary-F1 preservation — 1-unit boundary F1 and h2 under the project owner's locked stroke map (s != r) vs 500 random reassignments of the exact same stroke-length tuples to the same 16 glyphs.

- Positive control: Real positional-final-form scripts (Hebrew/Arabic/Greek final-form pairs) mapped as base + final-hook — must beat random reassignments on T2b (p < 0.01).

- Negative control: Latin (Bede) and Italian (Dante) decomposed with an analogous medieval minim/curve map (a->c, d->cP, o->c), n->\, m->\, u->\, s->c+arch) — measures how much T2a/T2b occurs in ordinary Latin/Italian minim orthography.

- Falsified if: Voynich's T2b F1 gain over random stroke assignments sits within the Latin/Italian minim-decomposition range, or T2a fails Holm.

### T3 — Shape-Side Stroke Economy vs. Ordinary Medieval Cursive Ductus (H3 — 100% Blind)

- Data: Round-96 stroketrace skeletons (results96/stroketrace/) for Voynich Hands 1, 2, and 3 separately (27 core glyphs, median/canonical stroke graphs from >= 20 clean crops per glyph).

- Negative control (ordinary medieval cursive ductus): The 5 CATMuS 14th/15th-century handwritten Latin/Italian manuscripts in data105/raw/catmus/ (Cambridge UL Ff.1.28, Paris BnF lat. 14650, Berlin SBB Germ. Oct. 511, Oxford Bodl. Canon. Ital. 160, Strasbourg BNU Ms.1.808), 26 lowercase letters each.

- Positive control (real featural/diacritic scripts): 3 scripts with genuine compositional base+modifier structure (Hangul jamo pairs, dotted Arabic isolated/final letter families, Czech/Vietnamese accented Latin), rendered through the same uniform-pen skeleton pipeline.

- Metric (MDL stroke-kit compression): Fit a shared dictionary of K elementary stroke subgraphs (K = 4, 6, 8) to each script's ~26-glyph skeleton set using an identical MDL solver. Statistic = compression ratio (bits saved per glyph) AND top-2 primitive ink coverage (testing the project owner's c + \ dominance).

- Gate: Positive controls must beat all 5 CATMuS cursive negative controls in compression ratio (AUC >= 0.90 or separation >= 2 sd); else inconclusive (instrument).

- Falsified if: Voynich Hands 1, 2, and 3 sit inside or below the 5-manuscript CATMuS medieval cursive range on both compression ratio and top-2 primitive coverage.

### T4 — Modifier-Stripped Entropy & TTR Shift (Secondary / Diagnostic)

- Action: Strip ONLY the validated H1 modifiers (f->k, p->t, sh->ch) and, separately, the H2 closing hooks (n->i, r->e, y->e, l->i), measuring delta-h2, delta-TTR, and delta-F1 on EVAL.

- Controls: Compare against stripping real diacritics from Vietnamese and Czech (positive control) and merging random frequency-matched Voynich glyph pairs (200 seeds, negative control).

## 6. Multiple Testing & Verdict Rules

- Primary Holm family (5 tests, alpha = 0.05): T1a, T1b, T1c, T2a, T2b (scored on EVAL, with GC2a/FG2a sign agreement required). T3 is a separate shape family (2 metrics, Holm over 2, gated on CATMuS vs featural PC).

- H1 (Gallows Curved Leg modifier): SUPPORTED (structural modifier) iff T1a and T1b pass Holm on EVAL, replicate on GC2a/FG2a, and controls pass; else NOT SUPPORTED.

- H2 (Closing-hook terminators): SUPPORTED (positional word-end modifier) iff T2a and T2b pass Holm on EVAL and exceed the Latin/Italian minim-decomposition negative control; else EXPLAINED BY ORTHOGRAPHIC/MINIM DUCTUS.

- H3 (Stroke economy beyond ductus): EXCEEDS MEDIEVAL CURSIVE DUCTUS iff T3 gate passes and at least 2 of 3 Voynich hands beat all 5 CATMuS medieval hands at Holm p < 0.05; else CONSISTENT WITH ORDINARY MEDIEVAL CURSIVE DUCTUS.

## 7. Pre-Declared Limits

- Visual similarity of strokes does not prove phonetic or semantic derivation; a passing H1/H2/H3 verdict establishes only graphical/distributional compositionality.

- T3 depends on R96 skeletonization, which can distort tight loops (o, d, p) or faint plumes (sh); per-hand reporting (Hands 1, 2, 3) guards against single-scribe artefacts.

- Because the corpus 10b pilot informed which pairs sit in H1 vs H2, T1 and T2 are partially non-blind on ZL; the stratified EVAL split, GC2a/FG2a replication, and 100%-blind T3 carry the main confirmatory weight.

## 8. Disclosed Sandbox Math Pilot Results (2026-11-22, Corpus 10b Stratified EVAL)

Intro note: Computed in sandbox on transcription_EVA_corpus10b.txt, stratified 50/50 FIT/EVAL by alternating pages within section x Currier x hand (FIT = 108 pages / 18,075 words; EVAL = 99 pages / 16,995 words; 1,999 permutations; English prose negative control = 16,995 words). Disclosed here for full transparency; confirmatory replication on GC2a/FG2a and 100%-blind T3 vs CATMuS remain to be run in the main repo.

### 8.1 T1, T2, and T4 on Stratified EVAL

| Test | Voynich EVAL | Null / Negative Control | z / p (raw -> Holm over 5) | Pilot reading |
| --- | --- | --- | --- | --- |
| T1b Gallows Curved Leg (f/k vs p/t) slot-2 log-odds corr | r = +0.9333 | null -0.001 +/- 0.414 | z +2.26, p = 0.0020 (Holm 0.010) | Passes |
| T1c Gallows Curved Leg (k/f & t/p) stem-swap rate | 0.2493 | null 0.077 +/- 0.058; Latin b/d/p/q 0.005 | z +3.00, p = 0.0060 (Holm 0.024) | Passes |
| T1a Gallows Curved Leg (k->f vs t->p) pos-shift cos | +0.8866 | null -0.009 +/- 0.610; Latin b/d/p/q -0.966 | z +1.47, p = 0.094 (Holm 0.19) | Directional, low power on 2 pairs |
| T2a Run termination (i-runs -> {n,l}, e-runs -> {r,y}) | 86.9% (i), 29.8% (e); mean 0.583 | null 0.084 +/- 0.136 | z +3.68, p = 0.0090 (Holm 0.027) | Passes (n ends 86.4% of i-runs; r adds 9.2%) |
| T2b Stroke-map F1 & h2 vs 500 random maps | F1 0.758, h2 1.796 | rand F1 0.520 +/- 0.212, h2 1.957 +/- 0.080; Eng F1 0.111 | F1 p = 0.112; h2 p = 0.032 (Holm 0.10) | Not Holm-significant |
| T4 Strip H1 (f->k, p->t, sh->ch) | h2 2.143 (-0.087), TTR 0.219 (-0.030), F1 0.859 (+0.000) | Baseline EVAL: h2 2.230, TTR 0.249, F1 0.859 | — | Orthogonal to word boundaries |
| T4 Strip H2 (n/l->i, r/y->e) | h2 2.303 (+0.073), TTR 0.237, F1 0.061 (-0.798) | Same baseline | — | Confirms H2 hooks are word-end markers |

### 8.2 qo (4o) vs. Gallows + o (ko, to, po, fo) and q -> o -> k Bracketing

- qo (5,205 tokens) is followed by a gallows 86.2% of the time (k 59%, t 21%), tracking bare o (60.5%, JSD = 0.119, stem overlap 53.9%) and not ko/to/po/fo (0.0%–9.2% followed by gallows; JSD = 0.567–0.748).

- q (5,359 tokens) is 99.4% word-initial, 0.0% word-final, followed by o 97.7% of the time; k (9,221) and t (5,164) are 80%–86% medial and preceded by o 60%–62% of the time; 87.2% of q-words contain a gallows across that o.

### 8.3 Whole-Manuscript Base-Stroke Share (c / i / G) — Currier A vs. Currier B Invariance

- Currier A (n = 57,813 base strokes): c = 69.2%, i = 20.9%, G = 9.3%, other 0.6%.

- Currier B (n = 127,173 base strokes): c = 68.3%, i = 21.7%, G = 9.8%, other 0.2%.

- Note for T3: Add token-weighted running-ink c-stroke coverage (Currier A vs. Currier B vs. 5 CATMuS medieval Latin/Italian manuscripts) alongside inventory-level MDL compression.
