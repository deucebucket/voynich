> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 156 Report: Proposal O, the `q` ("4") lineages and the `qo-` ("4o") ordinal / interaction battery

**Preregistration:** `scripts156/PREREG156_PROPOSAL_O_Q4_LINEAGES_QO_ORDINAL.md` (PR #561) and `PREREG156_ADDENDUM_A.md` (PR #562). Both were locked before any Voynich number for this round was computed.
**Source:** Gemini's Proposal O (Wave 5a), with background in the deep-research findings report DR-01 ([removed]).
**Script:** `scripts156/1561_arm2_qo_ordinal.py`. Seed 156000, N = 1000 shuffles per test, 30 seeds for every control family.

No meanings are assigned. Nothing here reads `q`/`qo` as a numeral, an ordinal, a planet sign or a word.

## Verdict

| Part | Verdict |
|---|---|
| Arm 1: pen-stroke match to four dated 1350–1450 lineages | **DEFERRED_NO_REFERENCE_SET**. The data gate (≥ 20 dated exemplars from ≥ 5 manuscripts per lineage) is not met. DR-01 marks most lineage folios "unverified / no shelfmark confirmed" |
| Arm 2: ordinal / enumerator signature (S1–S3) | **ORDINAL_FALSIFIED**. 0/3 in the ordinal direction on all Voynich text, and two of the three go significantly the *other* way. One stratum exception is noted below |
| Arm 2: periodicity (S4) | **PERIODIC**. The signal is at **lag 2**, not lag 4 |
| Arm 2: interaction (I1) | **INTERACTION_SIGNAL** in both Currier A and B. `qo-` is middle-ranked among prefixes, not special |

All controls passed before the Voynich numbers were read (`results156/controls_156.json`).

## 1. Controls (all PASS)

| Control | Gate | Result |
|---|---|---|
| PC-ORDINAL-LEDGER (real enumerators) | gate fires on ≥ 2/3 | **2/3 PASS**. Durham accounts `et`: S1 ratio 27.8, S2 0 adjacent pairs (z −19.7), S3 CV 0.66 against 0.69. The 1691 numbered catalogue: S1 11.8, S2 ratio 0.79, S3 CV 0.65 against 0.70. Richmond `item` did not fire: S1 passes, but S2 cannot be tested at one marker per line (Addendum A) and S3 CV is 1.61 |
| NC-RANDOM-CLASS (frequency-matched random word classes, 3 × 30) | FPR ≤ 0.10 | **0.00 PASS** |
| NC-PERM (30 within-page / within-line shuffled Voynich, whole decision) | each ≤ 3/30 | **ordinal 0/30, periodic 2/30, interaction 0/30 PASS** |
| PC-PERIODIC (planted period-4 marker on shuffled Voynich, 30) | power ≥ 0.80 | **1.00 PASS** |
| PC-INTERACTION, real (Bede `qu-`) | p < 0.05 | **G_next z = 20.6, G_prev z = 24.9, p = 0.001 PASS** |
| PC-INTERACTION, I2 plant (30) | power ≥ 0.80 | 1.00. I2 is descriptive only under Addendum A |

## 2. Ordinal signature (`qo-` vs its own shuffle)

| Stratum | S1 line-start ratio (null) | S2 adjacent qo–qo pairs (null) | S3 gap CV (null) | Ordinal direction |
|---|---|---|---|---|
| All | **0.828** (0.968), z −3.8, opposite p = 0.001 | **944** (874), z +3.4, opposite p = 0.003 | 1.101 (1.074), z +1.4 | 0/3 |
| Currier A | **1.476** (0.993), z +5.9, p_holm = 0.003 | 132 (112), z +2.6 | 1.046 (1.051) | 1/3 |
| Currier B | **0.678** (1.017), z −7.5 | 810 (760), z +2.6 | 1.061 (1.018), z +2.2 | 0/3 |

A real enumerator, as in the controls, sits at entry starts, avoids its neighbours and comes at regular intervals. `qo-` does the reverse on all three counts. It is **depleted** at line start, **clusters** with itself (runs of 2–6 within a line, more than chance) and is spaced no more regularly than chance.

**Exception (reported, not hidden):** in Currier A alone, `qo-` *is* enriched at line start (1.48×). In Currier B it is strongly depleted (0.68×), and B dominates the pooled number. Adjacency and spacing still go against an enumerator in A. So the A anchoring is one ordinal-direction property out of three, below the 3/3 gate. It is a Currier A/B difference in where `qo-` sits, not evidence of numbering.

**Descriptive, uncertified (other prefixes through the same gate):** `s-` passes 3/3 in the ordinal direction (S1 3.76×, S2 0.66×, S3 0.92×). `d-` and `y-` pass S1 and partly S2. These are known line-start effects (rounds 127 and 135). This is **not** a claim that they are numbers. A finding about `s-` would need its own preregistered round.

## 3. Periodicity (S4)

The maximum standardised autocorrelation excess is z = 6.24 (p = 0.001), and it is at **lag 2**. Other excesses: lag 7 z = 4.4, lag 10 z = 4.2, lag 9 z = 3.1. **Lag 4: z = 1.10**, not elevated. Currier B shows the same lag-2 peak (6.4). Currier A peaks weakly at lags 6 and 12 (about 3.0). The pattern is `qo-` *x* `qo-` alternation at a two-word distance, not a 4-cycle. The planted-period control shows a real lag-4 cycle would have been found (power 1.00).

## 4. Interaction (I1)

`qo-` is coupled to its neighbours' prefixes beyond its own within-line shuffle:
- **All text:** G_next z = 6.8, G_prev z = 38.6.
- **Currier A:** 5.5 / 15.1.
- **Currier B:** 7.7 / 43.1.
- All p_holm = 0.002.

The same statistic on every prefix class ranks `qo-` **7th of 11** (all text, G_next z): `sh` 38.5, `s` 24.4, other 11.1, `ch` 7.9, `d` 7.4, `o` 6.7, **`qo` 6.6**, `ot` 4.2, `ok` 1.5, `ol` 0.7, `y` 0.3. Within-line prefix coupling is general in Voynich, and `qo-` is not its focus.

I2 (prefix–stem MI) was z = 279 on all text. It is saturated and descriptive only (Addendum A), because word-level shuffles cannot break the binding of prefix and stem inside one word.

## 5. Gemini's descriptive counts, recomputed (corpus 10b, paragraph text)

| Quantity | Gemini | This round |
|---|---|---|
| `qo-` tokens / share | 5,067 / 14.91% | 5,199 / 14.82% |
| Biological share | 24.46% | 24.27% |
| Unique stems after `qo` | 718 | 726 |
| Within-line runs of length 2 / 3 / 4 / 5 / 6 | 548 / 131 / 26 / 6 / 1 | 564 / 133 / 27 / 7 / 1 |
| Line-start / mid-line share | 12.86% / 16.19% | 12.52% / 16.20% |

The small differences are consistent with a slightly different token view (we use `voynich_running`, which excludes labels, circles and radii). Currier A 9.6% and B 17.6%.

## 6. What this rules out, narrowly

- `qo-` does not behave like a line- or entry-level enumerator. Item, *et in* and numbered-list markers in real ledgers anchor at entry starts, repel each other and come at regular intervals; `qo-` does the opposite. This holds on all text and in Currier B. Currier A shows line-start enrichment only.
- No lag-4 period exists for `qo-` at the token level.
- **Not ruled out:** `qo-` as some other kind of sign, numbering at another level (paragraph, page), or numbering below the word. Arm 1's pen-stroke question is untouched and waits for dated reference sets (DR-01).
- The DR-01 paleography report notes that a bare "4o" ordinal was "rare to unverified" in Latin between 1350 and 1450. That is consistent with, but not evidence for, this null.

## 7. Limits

- The enumerator controls are real but later than 1450: Richmond (mostly 1550s–1570s), Durham (1530–1534) and a 1691 catalogue.
- Richmond `item` cannot test S2 by construction.
- Voynich lines are treated as the "entry" unit. Paragraph-level numbering was not tested.
- Arm 1 is deferred, not failed.

## 8. Execution note

Addendum A was written after a controls-only smoke test, before the Voynich evaluation. It fixed three things: an undefined S1 (Haldane correction), a documented S2 power limit, and removal of the saturated I2 from the verdict.
