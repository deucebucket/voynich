# Round 159 Report: Proposal S (Wave 5e), faceted medical property-tag structure

**Verdict: `FACET_TAG_COMPATIBLE`.** All three certified axes pass on Voynich. Each effect is small: well below the preregistered synthetic tag system, and only about level with the weak sensitivity control. The real-table arm is `DEFERRED_NO_REAL_TABLE`.

- Prereg: `scripts159/PREREG159_PROPOSAL_S_FACETED_PROPERTY_TAGS.md` (PR #575), locked before any Voynich number.
- Addendum A: `scripts159/PREREG159_ADDENDUM_A.md` (PR #576), locked after a controls-only smoke test and before the Voynich evaluation.
- Script: `scripts159/1591_faceted_tags.py`.
- Results: `results159/controls_159.json` (written first), `results159/eval_159.json`, `results159/smoke_159.json` (the controls-only smoke run).
- Runtime: about 10 minutes on 14 processes.

No meanings are assigned. No slot value is read as a preparation, route, quality or body part. "Compatible" means only that the numbers do not contradict the tag-system profile *as operationalized here*. It is not evidence that any slot encodes an attribute.

## Method in one paragraph

Every token of every corpus is split by `split_natural_3slot` (imported from `scripts154/1541_m4_lexicalized_barcode.py`) into pre / core / suf. Each slot is reduced to its corpus-own top-10 values plus OTHER. N = 1,000 null draws per test and B = 200 page-block bootstraps (within section).

| Axis | Statistic | Null |
|---|---|---|
| **A1** | Section specialization per slot, normalized excess MI X1 = (MI − null) / H. **PASS** needs core full-value entropy highest (TIER), a significant outer slot (p_holm < 0.01, z ≥ 3), and outer − core D1 > 0 with bootstrap lower bound > 0. | Page → section permutation |
| **A2** | Same-folio label-vs-prose slot distance C2 (mean JSD of pre and suf class distributions). **PASS** needs p < 0.01. | Within-section cross-folio pairing |
| **A3** | Within-line lag-1/2 slot-to-slot MI excess X3. **PASS** needs an outer slot significant (Holm over 6) and outer − core D3 > 0 with bootstrap lower bound > 0 at some lag. | Within-line token shuffle |

## Controls (written before Voynich; all pass, so all three axes are certified)

| Control | Seeds | Gate | Result | Pass |
|---|---|---|---|---|
| PC-FACET-TAG (synthetic 4 × open-core × 8 facet tags on the Voynich skeleton; slot recovery by the splitter 1.000) | 30 | COMPATIBLE ≥ 85%, each axis ≥ 80% | COMPATIBLE 30/30; axis power A1 1.00, A2 1.00, A3 1.00 | PASS |
| NC-PROSE `latin_bede` | 30 | A1 ≤ 3/30 | 0/30 (mean D1 −0.00043) | PASS |
| NC-PROSE `italian_prose` | 30 | A1 ≤ 3/30 | 0/30 (mean D1 +0.00033, max lower bound −0.00014) | PASS |
| NC-PROSE `gerard_1633` | 30 | A1 ≤ 3/30 | 0/30 | PASS |
| NC-PROSE `compleat_herbal_1694` | 30 | A1 ≤ 3/30 | 0/30 | PASS |
| NC-SHUF (within-section shuffled Voynich) | 30 | A2 ≤ 1/30, A3 ≤ 1/30 | A2 0/30 (z mean +0.08, min −1.90); A3 0/30 | PASS |
| PC-WEAK (Addendum A, descriptive; page tilt 0.15, serial grouping 0.08) | 10 | none | axis power A1 1.0, A2 0.8, A3 1.0; COMPATIBLE 10/10 | n/a |

The prose controls also fail A3 in 120/120 runs (reported only). Their within-line coupling is dominated by the core slot (e.g. Gerard: core lag-1 z ≈ 165 vs pre ≈ 70). The shuffle controls show A2 and A3 are calibrated, and no metric is saturated on any null.

## Voynich results (`results159/eval_159.json`; 35,070 running tokens, 1,199 label tokens)

### Axis 1: section specialization (PASS)

| Slot | MI (bits) | null mean ± sd | z | ratio | p_holm | X1 |
|---|---|---|---|---|---|---|
| pre | 0.0614 | 0.0076 ± 0.0017 | +31.8 | 8.12 | 0.003 | 0.0171 |
| core | 0.0479 | 0.0059 ± 0.0014 | +31.1 | 8.08 | 0.003 | 0.0170 |
| suf | 0.0939 | 0.0101 ± 0.0026 | +32.3 | 9.32 | 0.003 | **0.0270** |

- **TIER holds.** Full-value entropy is pre 4.09 < suf 4.53 < core 4.81 bits.
- The outer slot is **suf**: D1 = suf − core = +0.0100, bootstrap 95% CI [+0.0064, +0.0148].
- **The prefix slot does not out-specialize the core** (0.0171 vs 0.0170). The A1 pass rests on the suffix slot alone.
- Against PC-FACET-TAG, D1 is below the PC minimum (PC 0.029–0.073, mean 0.049; z vs PC −3.0) and far below PC-WEAK (0.106–0.165).
- **Strata (descriptive):**
  - Currier A **fails** A1. The core specializes most: X1 core 0.0178 > suf 0.0141 > pre 0.0069, D1 −0.0037, CI lower bound −0.0067.
  - Currier B passes only marginally: the outer slot is pre, D1 +0.0038, lower bound +0.0003.

  So the pooled pass is partly a Currier A/B mixture effect.

### Axis 2: label-to-same-folio-prose slot coupling (PASS)

- **Data:** 35 eligible pages (pharma 15, bio 10, astro 3, cosmo 3, herbal 2, text_only 2), with 799 label tokens.
- **Primary statistic:** C2 = 0.1361 vs within-section cross-folio null 0.1468 ± 0.0029, z = −3.68, ratio 0.927, p = 0.001.
- **By slot:** prefix only z −3.19 (p 0.001); suffix only z −2.38 (p 0.018).
- **Any-section null (descriptive):** z −5.97, ratio 0.841.
- **Magnitude:** about the PC-WEAK level (ratio 0.929, z −1.6 to −5.0). Far weaker than PC-FACET-TAG (ratio 0.64, z −6.6 to −8.4; Voynich z vs PC +7.5).

### Axis 3: within-line coupling carried by outer slots (PASS)

| (slot, lag) | MI | null mean ± sd | z | ratio | p_holm | X3 |
|---|---|---|---|---|---|---|
| pre, 1 | 0.0643 | 0.0142 ± 0.0010 | +50.5 | 4.52 | 0.006 | 0.0159 |
| core, 1 | 0.0241 | 0.0112 ± 0.0008 | +16.4 | 2.16 | 0.006 | 0.0052 |
| suf, 1 | 0.0586 | 0.0295 ± 0.0014 | +21.1 | 1.98 | 0.006 | 0.0093 |
| pre, 2 | 0.0195 | 0.0142 ± 0.0011 | +4.9 | 1.37 | 0.006 | 0.0017 |
| core, 2 | 0.0124 | 0.0114 ± 0.0009 | +1.0 | 1.08 | 0.148 | 0.0004 |
| suf, 2 | 0.0370 | 0.0290 ± 0.0014 | +5.6 | 1.27 | 0.006 | 0.0026 |

- **Lag 1:** D3 (pre − core) = +0.0107, CI [+0.0083, +0.0126].
- **Lag 2:** D3 (suf − core) = +0.0022, CI [+0.0005, +0.0035]. Both lags pass.
- **R156 bridge (descriptive):** `qo`-initial adjacent pairs at lag 1 are 944 vs 874.5 ± 21.0 (z +3.3, ratio 1.08). At lag 2 they are 926 vs 761.8 ± 21.4 (z **+7.7**, ratio 1.22). This replicates R156's lag-2 > lag-1 pattern under a within-line null. Note that the slot-level prefix coupling itself is lag-1 dominated: X3 at lag 2 / lag 1 = 0.10.
- **Against the PCs:** lag-1 D3 is far below PC-FACET-TAG (PC 0.070–0.081; z vs PC −22.8) and at the bottom of PC-WEAK (0.0105–0.0208).
- **Strata:** A3 passes in both Currier A (pre lag-1 z +22.6, D3 +0.0097, lower bound +0.0062) and Currier B (pre lag-1 z +54.1, D3 +0.0128, lower bound +0.0103).

## Real-table arm: DEFERRED_NO_REAL_TABLE

The data gate needed ≥ 150 entries of a pre-1500 faceted materia-medica table, with ≥ 3 separately transcribed fields, under an open licence and fetchable by script. It is not met.

Sources checked:
- DR findings `Prompt18_circa_instans_liber_graduum.md`: no Latin transcription of *Circa instans*; the 1497 edition is images only; Dorveaux 1913 is a French translation under Google Books terms; *Liber graduum* has no transcription.
- `Prompt09R_tabula_medicine.md`: CUDL images and metadata only.
- `Prompt11R_apothecary_shorthand.md`: no fixed-slot tag sequence is documented for 1350–1450. The *Tabula antidotarii* and the *Tacuinum* are prose cells.
- DR-02 (via Proposal T): Alphita and the *Sinonoma* are excluded as synonym glossaries.
- Repo `data63`: herbals and recipe books are running prose. The R119/R154 "Culpeper tuples" are keyword-derived with hash fallbacks, so they are not a real table.

Nothing was invented. The real-table half of Axis 3 (do serialized real tables reproduce Voynich's lag-2 and neighbour coupling) is deferred with this arm.

## What this rules out (narrowly) and what it does not

- **Rules out nothing new.** A `FALSIFIED` result would have excluded this tag profile. The actual result leaves the faceted-tag reading **open**: Voynich does not contradict the three preregistered facet signatures under this splitter.
- **What the passes mean.**
  - Under this splitter, the suffix slot specializes by section more than the core does (pooled). This does not hold in Currier A, and the prefix slot does not specialize more than the core.
  - Labels are measurably closer to their own folio's prose slot profile than to other same-section folios.
  - Within-line neighbour coupling is stronger in the outer slots than in the core. That is the opposite of the four prose controls, where the core dominates.
- **Effect sizes.** All three Voynich effects are much smaller than the preregistered synthetic tag system. They sit near or below a deliberately weak one. A strongly faceted tag system of the PC-FACET-TAG kind is *not* what the numbers look like. If Voynich is facet-like at all, the facet signal is weak and mixed with other structure.

## Limits

1. **No real-table reference.** The "faceted profile" is defined by our own synthetic generator plus the facet model's internal predictions. Proposal S's main comparison, Voynich vs real medieval tables, remains undone.
2. **Low specificity of A2 and A3.**
   - A2 would also pass for any system where labels share page-local vocabulary or spelling with the page's prose. The prose controls have no labels, so A2 has no "non-facet but page-coherent" negative control. Topic-coherent prose with captions would probably pass too.
   - A3's outer > core result could come from any slot-composed word system with prefix-to-prefix sequential agreement. It is not unique to property tags. It agrees with R144's composite-slot regime and with the qo- lag-2 result of R156.
3. **The splitter fits Voynich, not the controls.** `split_natural_3slot` carves EVA morphs. On Latin, Italian and English letters it gives first letter(s) / middle / last letter(s). The prose controls go through identical processing but not equivalent linguistic segmentation.
4. **Currier confound in A1.** Sections are partly confounded with Currier A/B and hand. Currier A alone fails A1.
5. **Slot classes.** These are top-10 + OTHER. The core slot's most common value is empty (2-unit words), which compresses the core distribution.
6. **Weak PC power on A2.** PC-WEAK gives 0.8 on A2, so A2 is borderline powered for effects of Voynich's size.

## Files changed

`scripts159/{PREREG159_PROPOSAL_S_FACETED_PROPERTY_TAGS.md, PREREG159_ADDENDUM_A.md, 1591_faceted_tags.py, REPORT159_PROPOSAL_S_FACETED_PROPERTY_TAGS.md}`, `results159/{controls_159.json, eval_159.json, smoke_159.json}`, `CHANGELOG.md`.
