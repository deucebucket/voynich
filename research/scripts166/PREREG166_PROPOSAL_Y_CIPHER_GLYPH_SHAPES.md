> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 166, Proposal Y (Wave 5k)

**Rotation- and reflection-invariant visual glyph-shape test: Voynich core glyphs vs the Lavinde (1379) and Petrus of Naples (1363/64) cipher alphabets. Visual borrowing or geometric coincidence? Includes Addendum Y.1 (gallows sub-arm, Cistercian numerals, cursive-ductus Tier 2).**

Locked 2026-11-26, before any Voynich-vs-cipher number for this round was computed. The source is Gemini's Proposal Y and Addendum Y.1 ([removed], lines 176-205). The question is the project owner's. Proposal Y relays it as: [project hypothesis, see Research Questions in the ledger], and Y.1 relays his gallows observation. His own wording is not in the source file, so nothing is quoted as verbatim from him.

Strictly visual. Shape similarity is never a reading. No sound, letter value, numeral value or meaning is given to any Voynich glyph. A cipher sign's printed plaintext letter is never used.

## Data (what exists; nothing is drawn by hand for this round)

| Role | Set | Source | n |
|---|---|---|---|
| Target L | Lavinde 1379 key book, keys 1-5, 8, 12-14, 22-27 (alphabets and nulls) | `data101/cipher_alphabets_1379_1450` (round 101): OpenCV contours of Meister 1906 pp. 171-175 printed sorts, CC0 tracings, IoU 1.000 to crop | 294 signs, deduplicated (below) |
| Target P | Petrus (de Gratia) of Naples 1363/64, vowel systems pp. 25, 36, 99 (upper and lower rows) | same set, Meister p. 16 | 32 signs, deduplicated |
| (not a target) | 14th-c. H-sign slip, Vat. Arm. C fasc. 78 nr. 6 | same set | 6 signs: too few; reported only descriptively |
| Gallows target C (Y.1 only) | Cistercian numerals | `data32/cistercian` | 36 |
| Voynich queries V | 27 core glyphs: base `a c d e f g h i k l m n o p q r s t v x y` and ligatures `ch sh cth ckh cph cfh`, the traced SVGs in `results30/glyphs/` (status not `untraced`) | round 30 | 27 |
| Gallows queries G (Y.1) | `k t p f cth ckh cph cfh` (subset of V) | round 30 | 8 |

**Caveat, fixed in advance:** the cipher signs are Meister's *typeset sorts*, not facsimiles of the 1379 hand. A null therefore rules out borrowing of the sign repertoire as Meister printed it, not of a scribe's ductus.

Deduplication (targets only, no Voynich involved): two target signs are the same sort when the IoU of their 48x48 normalised masks is >= 0.90. One representative per sort is kept (first by id).

## Negative-control alphabet families (no Voynich, no cipher)

- **F1, unrelated historical scripts:** the round-27/45 `script_pool` (37 Unicode scripts rendered from system fonts, at most 36 letters each; includes Ethiopic, Armenian, Georgian, Glagolitic, Gothic, runic, Ogham, Syriac, Hebrew, Arabic, Brahmi, etc.). Scripts with fewer than 20 signs are dropped.
- **F2, pre-1450 sign systems:** runes (`data32/runes`, pre1450 yes/partly), planetary and zodiac signs (`data32/planetary_zodiac`), Cistercian numerals (`data32/cistercian`; it is removed from F2 in the gallows arm, where it is a target), masons' marks pre-1450 (`data32/masons_marks`), merchants' marks pre-1450 (`data31/merchant_marks`), Homeyer Hausmarken pre-1450 (`data101/hausmarken_homeyer`), adiastematic neumes (`data45/neumes_adiastematic`) and Greek alchemical signs (`data101/greek_alchemical_signs`). Each system is one alphabet, capped at 80 signs (random, seed 166). Systems with fewer than 20 usable signs are dropped.
- **F3, synthetic stroke alphabets:** 60 generated alphabets of 40 glyphs each (seed 1660). Each glyph has 2-4 strokes: line, arc, small closed loop or ball. Every alphabet draws its own style parameters: stroke width, angle quantisation, connection probability, and loop and ball rates.
- **F4, Latin-script repertoire (specificity comparison, not a negative control):** the 3 textura and 3 Fraktur fonts (`data45`), the Bastarda letters of LJS 174 (`data101/bastarda_ljs174`), Cappelli's signs (`data45/cappelli_abbrev_signs`), and Latin letters in the round-27 `LETTER_FONTS`. One alphabet per font or source.

## Shape distance (reused)

The distance is the round-27/45 shape (`scripts27/271_shape_sheet.py` `Shape`: 48x48 normalised mask, Zhang-Suen skeleton, Hu moments, symmetric skeleton chamfer). It is combined 50/50 with the round-45 stroke-structure descriptor (`scripts45/451_shape_test.py` `descriptor`, `DB`, `Metric`: components, holes, end points, junction clusters, skeleton length, aspect). The code is imported, not reimplemented. Calibration constants (median Hu, chamfer and structure terms) are computed on random F1-by-F1 sign pairs only, so neither Voynich nor cipher signs set the scale.

- **Upright mode:** the reference sign is upright. The query is rotated by -15, 0 and +15 degrees, and the minimum is taken.
- **Dihedral mode (Tier 1):** the reference sign takes all 8 elements of the square's symmetry group (r0, r90, r180, r270, mirrored m0-m270), the query takes the same 3 tilts, and the minimum is taken (24 combinations).
- **Tier 2, cursive-ductus elastic (gallows arm only):** the query gets 5 shears (-25, -12.5, 0, +12.5, +25 degrees) times 4 stroke variants: identity; closing with a 9 px disk at 300 px (corner rounding and stroke bridging); hole fill (loop to ball); and skeleton re-drawn at uniform width (ball to stroke). The reference takes the 8 dihedral orientations, and the minimum is taken. The same budget is applied to every target and every control alphabet. Deformation is on the query side only.

## Statistics

Complexity cell of a sign: holes {0, 1, >=2} x junction clusters {0, 1-2, >=3} x skeleton-length tercile. The tercile edges come from the F1 pool. Null alphabets are **complexity-matched to the target**: subsets are drawn without replacement with probability proportional to (p_target(cell) + 0.01) / (p_alphabet(cell) + 0.01).

- **Set statistic H (primary):** draw a subset S of k = 20 signs from alphabet A (uniform for the target; complexity-weighted for nulls). The Hungarian assignment (scipy `linear_sum_assignment`) matches the 20 signs one-to-one to distinct query glyphs, and H(S) is the mean matched distance. H(Q, A) is the mean over B = 200 subsets (target) or B = 100 (each null alphabet). Seed 166 plus an offset per alphabet.
- **Secondary:** the nearest-neighbour statistic NN(Q, A), the mean over queries of the minimum distance to S, averaged over subsets.
- **Test of target t in mode m against family f:** with null values {H(Q, Z) : Z in f}, compute mean_f and sd_f. Then z = (H_t - mean_f) / sd_f, effect size d = -z, p_norm = Phi(z) (one-sided, closer), and p_emp = (1 + #{Z : H_Z <= H_t}) / (1 + N_f). Holm runs on p_norm over 2 targets x 2 modes x 3 families (F1-F3) = 12.

## Verdicts for the main arm (per target; Lavinde decides the round, Petrus is reported alongside)

- **INSTRUMENT_BLIND:** PC-ROTATED-COPY or PC-CROSSFONT fails its gate.
- **INSTRUMENT_NONSPECIFIC:** NC-PAIRS fails its gate.
- **VISUAL_BORROWING_SUPPORTED:** controls pass, and in upright and/or dihedral mode H_t is closer than **each** of F1, F2 and F3 with p_holm < 0.01 and d >= 0.8.
  - Qualifier: if H_t is not closer than F4 (p_norm >= 0.05 vs F4), the label becomes "SUPPORTED, NOT CIPHER-SPECIFIC (within the shared Latin-script repertoire)".
  - Qualifier: if the target's own NC rate (below) is > 0.05, the label becomes "TARGET_GENERICALLY_CLOSE (not certified)".
- **GEOMETRIC_COINCIDENCE:** controls pass, and in dihedral mode H_t has p_holm >= 0.05 against at least one of F1, F2 and F3.
- **EXCESS_NOT_SUPPORTED:** anything else, i.e. an intermediate result. It is reported as such.

Rotation-inflation diagnostic (descriptive): Delta = H_up - H_e8 for the target, against the same quantity in each family (z).

## Per-glyph table (descriptive plus Holm)

For each of the 27 glyphs q, each target and each mode: g(q, A) = the mean over subsets (k = 20) of the minimum distance from q to S. The null is all F1-F3 alphabets, complexity-weighted to the target. The table reports mean, sd, z, p_norm and p_emp, with Holm on p_norm over 27 x 2 x 2 = 108. A glyph is flagged "candidate (not certified)" only if p_holm < 0.05 **and** p_emp <= 0.05. The table also gives the single best sign of the full deduplicated target set (id, orientation, D). That is descriptive and carries no test.

## Gallows sub-arm (Addendum Y.1)

- Queries G (8 gallows). Targets: L, P and C (Cistercian; removed from F2 here).
- Statistic: NN(G, A) over k = 20 subsets (primary) and Hungarian (secondary). Tiers T1 (dihedral) and T2 (elastic).
- Families F1-F3. Holm over 3 targets x 2 tiers x 3 families = 18. The same SUPPORTED, COINCIDENCE and NOT_SUPPORTED rule is applied per target and tier.
- Tier 2 is graded **NOT_INTERPRETABLE** if PC-CURSIVE or NC-PAIRS-T2 fails.

## Controls (all with no Voynich glyph; written to `results166/controls_166.json` first; the script refuses to evaluate if a gate fails)

In every control, the source, query and target alphabets are removed from the null families for that seed. Control decisions use the same statistic, families and thresholds. To stay at least as strict as Holm, a control "detection" needs p_norm < 0.01 / 12 and d >= 0.8 against each of F1-F3 (Bonferroni over the main family).

| Control | Construction | Mode | Gate |
|---|---|---|---|
| **PC-ROTATED-COPY** | 30 seeds. Source X is a random F1 or F2 alphabet with >= 27 signs. The query is 27 of its signs, each given a random dihedral element, a tilt drawn from U(-10, 10) degrees, an elastic warp (smooth random displacement, amplitude 2% of size) and a stroke-width change (dilate or erode 0-4 px at 300 px). The target is X. | dihedral | detection in >= 90% of seeds |
| **PC-CROSSFONT** | 30 seeds. A known re-drawn alphabet pair: the 26 Latin lowercase letters in font A, given a random dihedral element, tilt and jitter as above, as the query, against the same letters in font B (A != B) as the target. F4 is not used. | dihedral | detection in >= 80% of seeds |
| **NC-PAIRS** | 60 seeds. The query is 27 signs of an alphabet Y (F1, F2 or F3), untransformed. The target is a different alphabet Z (F1 or F2). | upright and dihedral | a detection in either mode in <= 5% of seeds |
| PC-PARTIAL (sensitivity) | as PC-ROTATED-COPY with 50% and 25% of the 27 queries copied; the rest come from another random F1 or F2 alphabet | dihedral | not gated; gives the power curve that states what a null rules out |
| NC-TARGET (qualifier) | every F1 and F2 alphabet (27 signs, untransformed) as the query against L and against P | upright and dihedral | detection rate is reported; > 0.05 triggers the TARGET_GENERICALLY_CLOSE qualifier |
| **PC-8-COPY** (gallows T1) | as PC-ROTATED-COPY with 8 query signs and the NN statistic | dihedral | >= 80% |
| **PC-CURSIVE** (gallows T2) | 30 seeds. The query is the 20 LJS 174 Bastarda letters (a random instance per letter; real 1401-04 hand). The target is the same 20 letters in one textura font (`data45`, chosen by seed). F4 is not used. | Tier 2 | >= 80% |
| **NC-PAIRS-T2** | 60 seeds. As NC-PAIRS with 8 query signs and the NN statistic | Tier 2 | <= 5% |

## What a result would and would not mean

- **GEOMETRIC_COINCIDENCE:** under identical rotation and reflection freedom, the Lavinde (or Petrus) printed signs are no closer to the Voynich core glyphs than complexity-matched unrelated alphabets are. Read it with the PC-PARTIAL power curve: a null rules out wholesale borrowing, and partial borrowing only down to the fraction where power is >= 0.8.
- **VISUAL_BORROWING_SUPPORTED:** the shapes are closer than coincidence. That is repertoire kinship. It is not evidence that Voynich uses Lavinde's encoding, and it gives no glyph a letter value. The F4 qualifier separates "close to the cipher" from "close to any Latin-script hand".
- Neither outcome reads anything.

## Fixed parameters

k = 20, B_target = 200, B_null = 100, control seeds 16600+i (PC), 16700+i (NC), master seed 166, synthetic seed 1660, dedup IoU 0.90, cell smoothing 0.01, tilt set {-15, 0, 15}.
