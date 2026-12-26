> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 15d (issue #66): hybrid and mixed languages through the certified 15b/15c battery

No decipherment claim and no meaning assigned. "Nearest" means a neighbour in a space of eight feature families. A mixture under tau means its feature vector is close to Voynich, not that the manuscript is a mixture of those languages. Criteria are in `results15d/criteria.json`, written before any mixture number. The Voynich vector, the parents, the scale and tau are the certified 15c numbers, which were already known.

## Design (certified pipeline unchanged)
- Features F1-F7 and F9 with F8 off. The text is 10b Voynich truncated to 34,873 tokens. Mixed word lists are laid on a seeded shuffled copy of the Voynich page/line skeleton. Nulls use 30 seeds, CPU only, 4 workers. The bootstrap keeps 80% of pages without replacement, 60 replicates.
- Scale and tau are the 15c values (95-corpus pool): tau = 1.209 (Greek NT/Herodotus). The 15b-scale line 1.090 is shown as a second line. Mixtures are not added to the pool, so they do not move the scale.
- The battery ran 466 mixture jobs and 2 missing parent jobs. The 466 are 14 forward pairs, 4 role-reversed pairs and a Caesar+Bede same-language control, over 9 grain/share cells and three transforms (none, alphagram, edge markers).
- Of the 462 non-control jobs, 9 (3 `seg` mixtures) failed the pre-registered composition check, with achieved share 0.021-0.028 off target. They were dropped as the criteria say. Their D were 1.46-1.96, none near tau, so the drop changes nothing. 453 cells remain.

### Sources (non-Bible preferred)
| Role | Corpus | Genre |
|---|---|---|
| Latin | Caesar (Bede for the same-language control) | non-Bible |
| Greek | Herodotus | non-Bible |
| Italian (stand-in for Spanish) | Boccaccio, Decameron | non-Bible |
| Chinese | Classical Chinese, pinyin + tone | mostly non-Bible |
| Nahuatl | Axolotl, and Huasteca Central OT (15c rank 2) | non-Bible / Bible |
| Quechua | Wikipedia, and Huallaga OT (15c rank 4) | non-Bible / Bible |

- No Spanish corpus exists in `data15/`, `data20/` or the manifests. "Spanish + Nahuatl" and "Italian + Nahuatl" are therefore the same row.
- The two top Americas corpora I pre-registered are Bible texts, so pairs with them carry the 15c Bible-genre confound. Axolotl and Quechua Wikipedia pairs do not.

### Real mixed-text reference: not obtained
Bangor Miami (CABank, CC BY-NC-SA) and LinCE Spanish-English were looked for. The TalkBank URLs return 404 or need an account. The Hugging Face `lince` dataset is a loader script that fetches from an external site. Everything below is synthetic, and the mixers are my construction of what code-switching looks like.

### Mixers (`mix15d.py`)
| Grain | Construction | Cells |
|---|---|---|
| seg (a) | runs of 6-20 words, language drawn per run, both streams consumed in order | 50/50, 70/30 |
| word (b) | strict alternation of geometric runs; minor language mean run 2.0, major 2.0·p/(1-p) | 50/50, 70/30 |
| matrix (c) | language A is the matrix with its 100 most frequent types kept. Content types are swapped at type level for rank-matched B content types until the replaced tokens reach the share | 30%, 50% embedded |
| fused (d) | each fused word is an A stem plus a prefix/suffix pair drawn from B's pattern; a fraction of tokens is fused | 0.3, 0.5, 1.0 |

- Each cell also ran with alphagram and edge markers.
- Roles were reversed for Axolotl+Latin, Axolotl+Greek, Quechua OT+Latin and Latin+Chinese.
- "70/30" for `fused` is read as a fused fraction of 0.3.

## Controls
| Control | Result |
|---|---|
| Composition (achieved share within 0.02) | 3 seg mixtures failed and were dropped. All matrix cells reach their share. |
| Same-language (Caesar+Bede; D to Caesar ≤ tau, nearest pool item Caesar or Bede) | **PASS**, but fused50 is borderline: D to Caesar 1.204 against tau 1.209. D to Voynich is seg50 1.81, word50 1.80, matrix30 1.84, against parents 1.75 and 1.85. Fused50 is 2.17. |
| Identification (a parent in the 3 nearest pool corpora in ≥80% of seg/word cells, and the mixture closer to each parent than the parents are to each other) | **FAIL.** Parent in top 3 in 39% of seg/word cells (seg 34%, word 44%, matrix 56%, fused 13%). Both-parents-nearer is 63% (seg 84%, word 41%, matrix 72%, fused 20%). |

A mixture of two distant languages lands somewhere new in feature space, not on a line between its parents. By the pre-registered rule, the battery is not a mixture detector. The D values below are distances of synthetic texts to Voynich and say little about composition. The 15b/15c control (identify a language from its other half) is unaffected.

## Post-hoc single-language controls (not pre-registered)
The top mixtures were mostly Chinese-based fused texts, which looked suspicious. I added controls with no second language after seeing the first results. The design was fixed before they ran.
- **shuf:** the parent's words in random global order.
- **self-fused:** the fused mixer with the parent as both A and B (Chinese and Caesar only).
- **self-mix:** word/segment mixing of a parent's first half with its own second half (Chinese and Quechua OT).

| Parent | transform | parent D | shuffled | self-fused 0.3 | self-fused 0.5 | self word70 | self word50 | self seg70 |
|---|---|---|---|---|---|---|---|---|
| Chinese | none | 1.61 | 1.46 | **0.96** | 1.08 | 1.42 | 1.40 | 1.55 |
| Chinese | edge | 1.09 | 1.12 | **0.71** | 0.88 | 1.07 | 1.07 | 1.08 |
| Chinese | alpha | 1.66 | 1.52 | 1.26 | 1.38 | 1.49 | 1.47 | 1.61 |
| Caesar | none | 1.75 | 1.70 | 1.90 | 2.08 | | | |
| Caesar | alpha | 1.05 | 0.94 | 1.03 | 1.16 | | | |
| Quechua Huallaga OT | none | 1.70 | 1.40 | | | 1.45 | 1.40 | 1.65 |
| Nahuatl HC OT | none | 1.68 | 1.33 | | | | | |
| Nahuatl Axolotl | none | 1.74 | 1.66 | | | | | |
| Herodotus | none | 1.70 | 1.66 | | | | | |

- Shuffling word order alone moves a language 0.05-0.35 toward Voynich. The Americas Bible corpora move most.
- Fusing Chinese pinyin with its own affix pattern gives 0.96 untransformed and 0.71 with edge markers. That beats every Chinese-based mixture. The Chinese fused results come from the mixer acting on pinyin (type/token ratio 0.036, which re-randomised affixes raise), not from a second language.

## Results

### Does any mixture fall under tau where its parents did not?
- 29 of the 453 retained cells are under tau (10 at the 15b line 1.090). 7 of the 29 have both parents over tau at the same transform. The other 22 sit beside a parent that was already under tau (Caesar+alphagram 1.05, Chinese+edge 1.09, Nahuatl HC OT+edge 1.18), so they add no new region.
- The 7 are all untransformed, all with Chinese as one parent:

| Mixture | D | D/tau | parents | single-language control | beyond control |
|---|---|---|---|---|---|
| Chinese+Quechua OT fused30 | 0.99 | 0.82 | 1.61 / 1.70 | self-fused Chinese 0.96 | no |
| Chinese+Nahuatl HC OT fused30 | 1.03 | 0.85 | 1.61 / 1.68 | 0.96 | no |
| Chinese+Caesar fused30 | 1.08 | 0.89 | 1.61 / 1.75 | 0.96 | no |
| Chinese+Herodotus fused30 | 1.12 | 0.93 | 1.61 / 1.70 | 0.96 | no |
| Chinese+Quechua OT fused100 | 1.13 | 0.93 | 1.61 / 1.70 | self-fused 0.96-1.08 at lower fractions | no (fused 1.0 has no self control) |
| Chinese+Quechua OT fused50 | 1.16 | 0.96 | 1.61 / 1.70 | 1.08 | no |
| **Chinese+Quechua OT word70** | **1.16** | **0.96** | 1.61 / 1.70 | shuffled 1.46 / 1.40; self word70 1.42 / 1.45 | **yes, by about 0.25** |

- Every bootstrapped cell has P(D ≤ tau) = 1.00, with a 5-95% spread of 0.02-0.04. That spread is about half the true spread (15b caveat). Chinese+Quechua OT word70 is 1.16 [1.13, 1.17].
- The best cells overall:
  - Chinese+Quechua OT fused30 + edge: 0.95
  - Chinese+Nahuatl HC OT fused30 + edge: 0.96
  - Chinese+Quechua OT fused30: 0.99
  - Chinese+Nahuatl HC OT fused30: 1.03
- None beats Bede+alphagram (0.93, the 15c leader), and self-fused Chinese matches or beats all four.
- **One mixture is under tau where its parents and the single-language controls are not:** Chinese pinyin with Quechua Huallaga OT (a Bible text) in word-level alternation, 70/30. It is one cell of 453, its sibling cells are further away, and the round-13 detector would flag it. I treat it as a lead for a follow-up, not a finding.

The project owner's pairs do not move toward Voynich:

| Pair | parents D (none) | best mixture, none | best with alphagram (parent+alpha) | best with edge (parent+edge) |
|---|---|---|---|---|
| Latin + Nahuatl (Axolotl) | 1.75 / 1.74 | 1.92 (word70) | 1.07 fused30 (Caesar 1.05) | 1.94 (1.69) |
| Latin + Nahuatl (HC OT, Bible) | 1.75 / 1.68 | 1.68 (word50) | 1.05 fused30 (1.05) | 1.63 (Nahuatl 1.18) |
| Greek + Nahuatl (Axolotl) | 1.70 / 1.74 | 1.85 (matrix50) | 1.42 fused30 (Herodotus 1.22) | 1.86 (1.57) |
| Greek + Nahuatl (HC OT) | 1.70 / 1.68 | 1.69 | 1.38 (1.22) | 1.67 (1.18) |
| Italian (Spanish stand-in) + Nahuatl (Axolotl) | 1.78 / 1.74 | 1.88 (word70) | 1.27 fused30 (Italian 1.38) | 1.65 (1.35) |
| Latin + Quechua (Wikipedia) | 1.75 / 2.38 | 2.00 (word70) | 1.11 fused30 (1.05) | not better than parents |
| Latin + Quechua (HC OT, Bible) | 1.75 / 1.70 | 1.76 (word50) | 1.17 (1.05) | 1.86 (Quechua 1.58) |
| Latin + Greek | 1.75 / 1.70 | 1.94 | 1.24 (1.05) | 1.97 (1.57) |
| Chinese + Latin | 1.61 / 1.75 | 1.08 fused30 | 1.21 word50 (Caesar 1.05) | 1.03 fused30 (Chinese 1.09) |

For every pair without Chinese, the best mixture is no nearer than its better parent. The one exception is Italian + Axolotl with alphagram (1.27 against Italian 1.38), which is still over tau. 31 of the 39 cells that beat their better parent by more than 0.10 involve Chinese.

### How the mixing grain changes the distance
Mean D to Voynich over the 14 forward pairs at matched share. Parents untransformed: better parent averages 1.68, both parents 1.73.

| Transform | Cell | seg | word | matrix | fused |
|---|---|---|---|---|---|
| none | 50/50 (matrix 50, fused 0.5) | 1.91 | 1.71 | 1.85 | 1.83 |
| none | 70/30 (matrix 30, fused 0.3) | 1.82 | 1.67 | 1.88 | 1.67 |
| alphagram | 50/50 | 1.62 | 1.36 | 1.58 | 1.43 |
| alphagram | 70/30 | 1.51 | 1.32 | 1.53 | 1.28 |
| edge | 50/50 | 1.73 | 1.75 | 1.70 | 1.93 |
| edge | 70/30 | 1.63 | 1.65 | 1.70 | 1.70 |

Parent means with alphagram are 1.25 (better) and 1.49 (both). With edge markers they are 1.35 and 1.49.

- **Word alternation is the lowest grain untransformed.** It is lower than seg in 14 of 14 pairs, with a median paired difference of -0.16 at 50/50 and -0.13 at 70/30. With alphagram the differences are -0.26 and -0.20. With edge markers word and seg are the same.
- **Fused** is lower than seg in 13 and 14 of 14 pairs with alphagram (-0.19, -0.22). Untransformed it equals seg at 50/50 and is slightly lower at 0.3. With edge markers it is the worst (+0.24 at 0.5, 3 of 14 lower).
- **Matrix** is no different from seg (|median| ≤ 0.05).
- **Share:** the 50/50 cell is further from Voynich than the 70/30 cell for seg (+0.09), fused (+0.16) and word (+0.05). The more even the mix, the further away.
- **No grain beats the better parent on average.** Word is about equal to it (1.67-1.71 against 1.68).
- **Part of the word-grain gain is order dilution, not mixing.** Shuffled parents sit 0.05-0.35 lower, and Chinese or Quechua mixed with its own other half sits 0.2-0.3 lower.

### Does mixing explain the round-13 finding?
No. I ran the round-13 detector (k=2 HMM, stickiness against the within-page shuffle, 30 seeds) on Voynich 10b and 13 synthetic mixtures.

| Text | stickiness (null) | z | mean run |
|---|---|---|---|
| Voynich 10b | 0.294 (0.261) | 3.9 | 5.4 |
| Chinese+Latin seg70 | 0.462 (0.038) | 165 | 27.2 |
| Latin+Axolotl seg50 | 0.419 (0.026) | 146 | 12.7 |
| Chinese+Nahuatl HC OT word70 | 0.143 (0.003) | 60 | 3.3 |
| Chinese+Quechua OT word70 | 0.138 (0.003) | 53 | 3.2 |
| Chinese+Latin word70 | 0.129 (0.002) | 45 | 3.1 |
| word50 (Chinese+Quechua, Chinese+Nahuatl, Latin+Axolotl) | -0.004 to 0.015 | -1.5 to 3.4 | about 2.0 |
| matrix50 Greek+Quechua; matrix30 Chinese+Nahuatl | -0.006; 0.007 | -2.6; -0.4 | 2.0; 2.3 |
| Chinese+Herodotus seg70 / word70 | -0.002 / 0.005 | -1.7 / 0.8 | 2.1 |

- Voynich's excess over the page shuffle is 0.033. Synthetic phrase and sentence mixtures give +0.38 to +0.42, and word70 gives +0.13, which is 4 to 13 times more. A Voynich built from Spanglish-style runs would have shown up. The residual 0.033 is the A/B page structure round 13 already found.
- The detector is blind to word50 (mean run 2 looks memoryless), to matrix and to fused mixtures, so round 13 does not exclude those.
- It also missed Chinese+Herodotus at seg70. I do not know why, probably because EM did not separate the two letter models. So it is not reliable for every pair.

### Which features the mixtures move toward and away from
Untransformed. Each cell is the change in the absolute standardised gap to Voynich, mixture minus the mean of its two parents, averaged over the 14 forward pairs. Negative means toward Voynich, in units of the pool's s_k.

| Family | seg | word | matrix | fused |
|---|---|---|---|---|
| F1 glyph entropy | +0.81 | +1.03 | +0.84 | +1.06 |
| F2 glyph order | +0.10 | +0.14 | 0.00 | +0.55 |
| F3 word length | -0.07 | -0.07 | +0.16 | -0.30 |
| F4 positional | +0.38 | +0.38 | +0.25 | +0.32 |
| F5 next-word MI | +0.22 | -1.01 | -0.21 | -1.04 |
| F6 top-50 words | +0.08 | -0.41 | -0.08 | -0.37 |
| F7 repeated n-grams | +0.14 | -0.94 | -0.09 | -1.08 |
| F9 vocabulary | -0.29 | -0.29 | +0.25 | +0.79 |

- **Away, for every grain:** F1. Combining two orthographies raises glyph entropy by 0.8-1.1 s, and Voynich is low on it. F4 also moves away by 0.25-0.38.
- **Toward, for word and fused:** F5, F6 and F7, by about 1 s. This is word-order and repeat structure being diluted. Shuffled single-language controls move the same way, so it is not specific to mixing.
- **F9** goes toward Voynich at seg and word grain, because it averages over languages (Chinese moves toward, the Americas languages away). It goes away at matrix and fused grain. With edge markers, fused F9 is +1.31 s.
- **Net:** the repeat/order profile improves and the glyph-entropy profile worsens. For pairs without Chinese the net is zero to slightly negative.

## Verdict
- **No evidence that a two-language mixture is what Voynich looks like.** 29 of 453 cells are under tau, 22 beside a parent that already was. Six of the other seven are reproduced by fusing Chinese with itself.
- **One lead:** Chinese pinyin + Quechua Huallaga OT in word-level alternation, 70/30 (D 1.16, 0.96 tau). It beats its parents and the single-language controls by about 0.25. It needs a Bible Quechua text and Chinese, and the round-13 detector would see it. A follow-up could use Quechua Wikipedia and other non-Bible agglutinative texts, plus a within-Chinese diversification control at fused 1.0.
- **The project owner's pairs** (Latin, Greek or Italian with Nahuatl or Quechua) are not nearer than their better parent at any grain or share. None is under tau untransformed. With transforms, none beats the parent plus the same transform (Latin+Nahuatl alphagram 1.05 against Caesar+alphagram 1.05).
- **Grain:** seg is worst and word lowest. Matrix behaves like seg. Fused depends on the transform (good with alphagram, bad with edge markers). The more even the mix, the further away.
- **Round 13:** its null stands. The detector sees phrase-level mixtures at 4-13 times Voynich's excess. The grains it cannot see are not excluded by it, and none of them moves toward Voynich on glyph entropy.

## Caveats
- The identification control failed, so the battery is not a mixture detector. A mixture under tau says nothing about its composition.
- There is no real code-switched corpus, and the mixers are my construction. The fused cells are the most sensitive: same-language fused50 shifts Latin by 1.20, about tau.
- Fused cells and Chinese:
  - The fused mixer on pinyin is a vocabulary-diversification artifact.
  - The self controls cover q = 0.3 and 0.5, Chinese and Caesar only.
  - Fused 1.0 and the other parents have none.
- The post-hoc controls are not pre-registered. "Beyond controls" for Chinese+Quechua word70 holds only against controls I chose.
- Nahuatl HC OT and Quechua Huallaga OT are Bible texts. They move about 0.3 on shuffling alone.
- Each cell is one seeded draw. The bootstrap covered 13 mixtures only. Role reversal ran for four pairs, and Spanish is absent.
- The 0.02 composition tolerance was too tight for 6-20 word runs and dropped 3 seg mixtures.
- The 15b/15c caveats still apply: pinyin anachronism, tau set by one Greek pair, and the control showing identification inside the pool only.

## Files
All under ``.
- **Scripts (`scripts15d/`):** `mix15d.py` (mixers), `w15d.py` (glue importing `scripts15c/w15c.py`), `150d_criteria.py`, `152d_battery.py`, `153d_rank.py`, `154d_bootstrap.py`, `155d_r13.py`, `156d_posthoc.py`, `157d_summarize.py`.
- **Results (`results15d/`):**
  - `criteria.json`
  - `battery_mix.jsonl` (468 jobs)
  - `battery_posthoc.jsonl` (48 jobs)
  - `ranking.json` (all rows, controls, grain tables, feature shifts)
  - `boot_jobs.json`, `boot_full.jsonl`
  - `r13_selection.json`, `r13_link.json`
  - `summary.json`, `tables.md`, logs
- **Not touched:** `scripts15/`, `scripts15b/`, `scripts15c/` and `results15*`.
- **Not run:** no git commands. The README, CHANGELOG and wiki have no row for this round yet.
