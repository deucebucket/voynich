# Round 89 preregistration: one powered omnibus test per section pair, form block vs vocabulary block

Written 2026-11-21, before any round-89 computation on Voynich text. Refs #331 (review 2 proposal 8, "round 77b"), #293 (bifolium-block null), round 77 (`scripts77/REPORT77_SECTION_SCALING.md`). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Round 77 asked whether the sections differ by more than drift along the writing order, and whether a difference looks like vocabulary (as between the chapters of a real compendium) or like a shift of generator settings. It could not decide: the bifolium-block null had too few units (stars B 6 bifolia, biological B 5, pharmaceutical A 3) and the per-metric tests were Holm-corrected over 33-155 tests, so a planted 4-fold line-edge shift reached only z -2.6 / -2.3. Descriptively, sections differed more in form (h2, word length, line-edge rates) than in frequency profile, unlike Culpeper's simples vs compounds.

This round replaces the 155 single-metric tests by **one omnibus test per section pair** that pools all features, with **Holm over the 10 pairs only**, and splits the evidence into two pre-defined blocks (form, vocabulary) for attribution. The power of the test is measured on planted shifts in a simulated manuscript with the Voynich skeleton before any Voynich section is compared.

Already looked at before this file (not comparisons): the round-77 code and report; bifolium unit sizes per cell (herbal A 24 units of 146-576 tokens, herbal B 7, stars B 6 of 1,538-2,266, biological B 5 of 1,048-1,559, pharmaceutical A 3 of 594-913); Culpeper page counts (simples 32, compounds 103, smallest page 242 tokens); run time of the round-77 metric code on a 300-token window (about 2 ms, f1 about 1.4 ms).

## Data and units

- Voynich: `lib10.load_corpus("voynich_running", version="10b")`; bifolium units and cell labels exactly as round 77 (`scripts77/common77.py::voynich_units`, majority section x Currier per ZL bifolium, 51 units in manuscript order).
- **Cells:** herbal_A, herbal_B, stars_B, biological_B, pharmaceutical_A (the five cells with at least 3 units). **10 pairs.** text_only_B (2 units) and singleton cells are not tested.
- **Window size n0 = 250 tokens; units with fewer than 250 tokens are dropped** (this drops herbal-A bifolium B4, 146 tokens; herbal A has 23 units).
- **Windows:** K = 20 contiguous windows of 250 tokens per unit, start drawn uniformly from 0 .. len - 250 (seeded per unit; same windows in every analysis of the same text).

## Features (per window)

The nine round-77 metrics from `common77.metrics` computed on the window: hapax, heaps, zipf, top50 (frequency shape), h2, wlen, f1 (glyph form), prefix, mg (line edge).

- **FORM block** = h2, wlen, f1, prefix, mg. Each feature is z-scored by its sd over all windows of the analysed units of that text; window distance = Euclidean on the z-scores. (Culpeper has no line breaks: FORM = h2, wlen, f1.)
- **VOC block (frequency/vocabulary profile)** = word-type identity: window distance = Hellinger distance between the two windows' relative type frequencies, sqrt(1 - sum_w sqrt(p_w q_w)).
- **SHAPE block** (descriptive only, no role in detection or attribution) = hapax, heaps, zipf, top50, z-scored Euclidean.
- **Unit distance** in a block = mean window distance over all 20 x 20 window pairs of the two units. Every unit is represented by windows of the same size, so the expected distance does not depend on unit size.
- **Omnibus distance** D = D_FORM / m_FORM + D_VOC / m_VOC, where m is the mean off-diagonal unit distance of that block over all analysed units of the text (the two blocks weigh equally).

## Statistic and nulls

For a pair (A, B) of cells and a distance matrix D: energy statistic E = 2 mean_{a in A, b in B} D(a,b) - mean_{a != a' in A} D - mean_{b != b' in B} D. Computed for the omnibus D (detection), and for D_FORM, D_VOC and D_SHAPE separately (attribution, description), always on the same permutations.

- **Primary null, b = 1 (bifolium):** the cell labels of the pooled units of A and B are permuted. Exact enumeration when C(n_A + n_B, n_A) <= 20,000, else 19,999 random permutations plus the identity. p = share of permutations with E >= E_obs (identity included). z = (E_obs - null mean) / null sd.
- **Drift check, b = 2:** the pooled units of A and B in manuscript order are cut into consecutive blocks of 2 (random offset 0 or 1 per replicate); blocks of equal length exchange their label patterns. 19,999 replicates. Reported for every pair; it is the #331 drift test (section effect: passes at b = 1 and b = 2; drift along the writing order: passes at b = 1, fails at b = 2).
- **Detection:** omnibus b = 1 p, **Holm at 0.05 over the 10 pairs**. The smallest attainable p per pair (1 / number of distinct permutations) is reported; a pair whose smallest attainable p is above 0.005 cannot pass the first Holm step and is labelled "untestable at this size" before any Voynich number (expected: biological_B|pharmaceutical_A 1/56, herbal_B|pharmaceutical_A 1/120, pharmaceutical_A|stars_B 1/84).
- **Attribution (detected pairs):** a = z_FORM - z_VOC. 95% CI from the leave-one-unit-out jackknife (each leave-out recomputes E and its null with 1,999 permutations or exact enumeration), a +/- 1.96 SE_jk. Class: **form** if the CI is above 0 and the FORM block alone has b = 1 p < 0.05; **frequency/vocabulary** if the CI is below 0 and the VOC block alone has p < 0.05; **both** if the CI covers 0 and both blocks have p < 0.05; otherwise **unresolved**. The same rule is applied to every control.
- **Secondary statistic, #331 as written (reported, no role in the verdict):** Mahalanobis D^2 of the difference of cell means of the unit-mean nine-metric vector, covariance = covariance of that difference vector over the b = 1 permutations (pseudo-inverse); p from the permutations; Holm over 10 pairs; same at b = 2.

## Power analysis (run and reported before any Voynich pair is computed)

Simulated manuscript: the round-53 generator (`scripts53/sim53.py`, base gscL, FIT tables `results53/fit.json`, calibrated parameters `params_for("gscL")`), copied into `scripts89/common89.py` with one change: grille tables are drawn from their own RNG seeded by (table seed, key), so changing a rule does not change the word tables. **Homogeneous base:** one grille table for all sections (no section effect), rules `J TW LS ALT LE`. 40 seeds (8901..8940). Per seed three runs on the Voynich skeleton: A (base), F (rules `J TW ALT`: no line-start prefix+stem rule, no line-end marker; same tables), V (base rules, a different grille table: same generator, other word inventory).

- **Form plant (parameter shift):** each line on the pages of the target cell is replaced by the same line of run F with probability q. **Vocabulary plant:** the same with run V. q in {0.125, 0.25, 0.5, 1}.
- Each of the five cells is a target in turn; the four pairs that include the target are tested (b = 1, 1,999 permutations or exact). Power(pair, plant, q) = share of the 80 runs (40 seeds x plant in either cell of the pair) with omnibus p <= 0.005 (the first Holm step for 10 pairs; conservative). Power at p <= 0.05 reported next to it.
- **Minimum detectable effect (MDE)** per pair and plant = smallest q with power >= 0.80, with the mean feature shift it produces (form: change of prefix and mg share in the target cell; vocabulary: change of the mean between-unit Hellinger distance). "Not detectable" if q = 1 has power < 0.80.
- **Attribution accuracy:** share of detected planted runs classified form (form plant) and frequency/vocabulary (vocabulary plant).
- **False-positive rate:** the unplanted base, 10 pairs x 40 seeds: per-pair rejection rate at 0.05 and the family-wise rate of any Holm rejection.

## Controls

1. **Positive control (i), parameter shift (round-77 plant, both strengths):** homogeneous base, stars_B lines from run F with q = 1 (the round-77 "4-fold" line-edge plant) and q = 0.5 ("2-fold"), pair stars_B | herbal_A. Pass: median omnibus z >= 3 at both strengths (#331); detection after Holm over the 10 pairs of the simulated corpus in >= 80% of seeds at q = 1; class **form** in >= 80% of the detected runs at q = 1. Information: the same plant on the per-section-table generator (one grille table per section x Currier, round 53/77 setting).
2. **Positive control (ii), real compendium vocabulary:** Culpeper *Pharmacopoeia Londinensis* (`data62/culpeper_tokens.json`), units = pages with >= 250 tokens, simples vs compounds, letters as glyph units, FORM = h2, wlen, f1. Pass: omnibus p <= 0.005 and class **frequency/vocabulary**. Size-matched information: 50 draws of 6 consecutive simples pages vs 24 consecutive compounds pages (stars B vs herbal A unit counts): detection rate and class shares; pass if frequency/vocabulary in >= 80% of detected draws.
3. **Negative, within-section halves (no drift):** alternating units (1st, 3rd, ... vs 2nd, 4th, ... in manuscript order) of herbal A (Voynich), Culpeper compounds, Culpeper simples, and herbal A of the homogeneous generator (40 seeds). Pass: no Voynich or Culpeper alternating split has p <= 0.005; generator rejection rate at 0.05 <= 0.10. Contiguous first-vs-second halves of the same cells are reported as information (they contain drift).
4. **Negative, shuffled section labels:** 200 random reassignments of the five cell labels over the 44 Voynich units (cell sizes kept), Holm over 10 pairs each. Pass: family-wise rate of any detection <= 0.10.
5. **Timm on the true skeleton (#331):** Timm-style self-citation text (`sim37.f3_timm`, seeds 36..45) on the Voynich skeleton, same cells and pairs. Timm copies from recent text, i.e. it is a drift generator. Pass: no Holm detection at b = 2 in more than 1 of 10 seeds. Its b = 1 result is reported as the drift sensitivity of the b = 1 test.
6. Unplanted generator base (power section) must have per-pair rejection rate <= 0.10 at 0.05 (checks that unequal unit sizes do not create false positives).

**Validity:** if control (i) or a negative (3, 4, 6) fails, the round is uninformative and the Voynich pairs are reported as exploratory. If control (i)'s or (ii)'s attribution criterion fails, the corresponding attribution label (form, frequency/vocabulary) is exploratory for Voynich. A non-detected Voynich pair is "no difference beyond the null at this power" only where the power analysis gives an MDE; otherwise "uninformative".

## Predictions

- #331: if content or register differs by section, herbal_A | stars_B and biological_B | herbal_A exceed the null at b = 1 and at b = 2. Drift only: pass at b = 1, fail at b = 2.
- Round 77's descriptive profile predicts **form** attribution for herbal-A pairs and **both** for biological-B pairs. Round 84 (A/B difference sits in word cores) predicts a vocabulary component for every A-vs-B pair.

## Outputs

`scripts89/common89.py`, `891_power.py` (power and control i, generator only), `892_controls.py` (controls ii-v), `893_voynich.py` (Voynich pairs, b = 1 and b = 2, attribution, secondary Mahalanobis), `894_report.py` (tables); `results89/*.json`, `results89/tables.md`; report `scripts89/REPORT89_SECTION_OMNIBUS.md` (verdict first; controls incl. power; tables; limits). CPU only, at most 3 processes, all seeds fixed in code.

## Limits stated now

Section, Currier language, hand and quire are confounded (stars B is nearly all hand 3 in one quire); the b = 2 check removes drift only at the scale of two bifolia; with 3-7 units per cell some pairs cannot reach the Holm threshold at all; the vocabulary block is not independent of form (different word forms are different types), so "form" attribution means the form block carries more standardized signal, not that vocabulary is unchanged; windows of 250 tokens make h2 and line-edge rates noisy per window, which the 20 x 20 averaging only partly offsets.
