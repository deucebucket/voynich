> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Independent audit of rounds 7-9 (2026-11-18)

Verbatim final report of an independent Fable auditor. The scripts it used are in `audit/audit79/`. Paths it mentions under a session scratchpad were moved into this folder.

---

# Audit of rounds 7–9

Nothing in the repo was edited. Scratch code is in `<tmp>` (`a7.py`, `b8.py`, `b8b.py`, `c9.py`, `c9b.py`).

## Round 7 — partly flawed
The descriptive sections (1, 2, 4) are solid. The strip-test verdict overreaches.

**Confirmed**
1. **The shuffle comparison is vacuous for most of what it is credited with.** A within-page shuffle keeps every word form, so core length and type count are identical by construction (`71_strip.py:100-106`). Core H2 matches for any text: Latin cores 3.586 vs shuffled-Latin cores 3.587. By REPORT7's own rule ("control kills it"), Latin would also "certify nothing".
2. **Only neighbor diversity carries information, and it supports a narrower claim.** Voynich cores 0.853 vs shuffled 0.842–0.846 (3 seeds); Latin 0.900 vs 1.000; Italian 0.727 vs 0.85. So stripping exposes no hidden word-order structure. That does not show "constitutive, not an encoding layer".
3. **"Cores are stubs, no room inside" follows from the knife.** The 30-affix inventory mixes nested 1–3-glyph strings (`71_strip.py:25-32`) and removes 2.62 of 4.29 glyphs. Italian, a real language, also becomes stubs (2.36 letters, one-edit 22.6%, diversity 0.811→0.727). Point 3 of the report cites only Latin as "the method control".
4. **No positive control was run.** I built one: Latin plus a synthetic 6-prefix/8-suffix layer. The procedure recovered the exact word for 68% of tokens and restored H2 to 3.52, so it has power when cores are long. Power on 4-glyph words is undemonstrated.
5. **Faithfulness.** the project owner asked whether common affixes exist (answered: yes). The strip test was Carl's addition, and REPORT8 concedes it "answered a question the project owner had not asked".

**Re-tests**
- Short-word language plus a synthetic affix layer as positive control.
- Strip-aggressiveness sweep (top 3/5/10 affixes).
- Compare cores to their own shuffle on order metrics only.

## Round 8 — Part A solid, Part B unreliable as a robustness claim

**Part A (grid).** The idea was operationalized faithfully and the failed Jaccard test is honestly flagged.
- The headline survives my re-cut with frame = word minus suffix, which puts `chedy` back in: median endings Voynich 6.0, Latin 2, Italian 3.
- `chein` is unattested: confirmed.
- Minor: "p = 0.0" from 100 draws should read p < 0.01.

**Part B, confirmed**
1. **No controls were re-carved.** `81_segmentation.py:184` loads Voynich only, and re-carved Voynich is compared to un-carved Latin. This breaks the project's own ground rule.
2. **The three carvings are mild and hand-picked, and H2 is not carving-robust.** Under greedy merging of the most frequent pair (BPE), with the same treatment for Latin:

   | Merges | Voynich H2 | Latin H2 |
   |---|---|---|
   | 0 | 2.36 (raw letters) | 3.485 |
   | 10 | 3.21 | 3.96 |
   | 20 | 3.87 | 4.31 |
   | 60 | 4.88 | 4.92 |

   Voynich passes plain Latin's 3.485 between 10 and 20 merges, and the like-for-like gap shrinks from 1.1 to 0.04 bits. The anomaly migrates into word length (2.84 glyphs at 20 merges). "Lives in the ink, not EVA's knife" holds only for the three carvings tried.
3. **Neighbor diversity is carving-invariant by construction, so it contributes zero evidence here.** Scoring it "CONFIRMED EXACTLY" and counting it among anomalies that "survived every carving" is padding.
4. **The "untested" word carving was testable from repo data.** `eva_words.jsonl` carries `space_after`: 2,748 uncertain spaces. Joining them moves neighbor diversity 0.9722 → 1.000 (the shuffle's value) and one-edit 4.54 → 3.94%; H2 is unchanged. The headline diversity number is fragile to 7% of spaces.
5. **The project owner's transcription-first point was narrowed to regrouping EVA letters.** Glyph identity (other transliterations, alternate readings such as `[cth:oto]`, 253 silently dropped tokens) was not touched.

**Re-tests**
- Carving sweep (BPE or published alternatives) on Voynich and controls together, reporting H2 against word length.
- Uncertain spaces joined, and split.
- A second transliteration.

## Round 9 — unreliable as a test of the project owner's hypothesis

**Confirmed**
1. **The idea was swapped.** The overwrite idea is superposition at the same position. It was replaced by word-level interleaving within one stream.
2. **The physical version was dismissed incorrectly.** REPORT9.md:5 says imaging excludes it. The README says only that the vellum is not a palimpsest, and also records Stolfi's darker ink over fainter script on 9 folios, which is two ink layers. REPORT9 omits this. All 9 folios are in the data and were not compared.
3. **No positive control, and the test fails mine.** I put Bede and Dante on the Voynich skeleton as a running A,B,A,B alternation. The script's PARITY (per-line `pos % 2`, `90_two_stream.py:205`) returns 50/50 mixtures on both sides (H2 3.530 / 3.533, mean length 5.02 / 5.00). The same happens for a random and a keyed interleave. Only an alternation that restarts on every line is detected (mean length 6.17 vs 3.88). "Not two interleaved streams" is supported for that one rule.
4. **The detection criterion is incoherent.** A two-language mix has baseline H2 3.55, above either source. Interleaving cannot produce Voynich's 2.62, so "a substream rises toward 3.4" could not fire.
5. **Neighbor diversity saturates at 1.000 in thinned halves of every corpus.** The report admits this, which leaves H2 as the only working metric.
6. **"Uniform at every granularity" is false.**
   - The PARITY gap of 0.085 H2 was waved off; 40 random halves give median 0.007, max 0.025.
   - It comes from line-initial words: mean length 4.74 vs 4.14 at position 1. It vanishes when they are dropped (2.646 / 2.630).
   - Currier A vs B, the literature's actual "two languages" and present in the data as `cu`, was never split: H2 2.715 vs 2.430. That is three times the "largest excursion" the report cites.
7. **Minor.** "Split sides sum… (asserted)" is untrue: there is no such assert (`90_two_stream.py:242-250`), though the sums are correct.

**Suspected:** the retouched folios show one-edit 10.5% vs 4.57% overall, but with n = 1,160 on label-heavy pages, so it is a lead only.

**Re-tests**
- Running, keyed and random interleaves as positive controls.
- Unsupervised two-cluster mixture over word types.
- Sub-glyph layering (e.g. `cth` as gallows over bench, `sh` as `ch` plus plume) as the transliteration-level analogue of an overwrite.
- Retouched vs matched folios.
- A/B and hand splits.

## Gaps beyond these rounds
- **Diversity statistic.** Median neighbor diversity over types with count ≥ 5 saturates and is brittle. It hits 1.000 under thinning and under joining uncertain spaces. Every round leaning on "0.972" needs a non-saturating replacement and seed or bootstrap error bars; everything is single-run.
- **Stream composition.** The "running text" includes 3,948 label, circle and radius tokens, and adjacency bridges the 253 dropped tokens.
- **Latin control structure.** Latin has no `page_breaks` and uses different block definitions, so block-level comparisons are not like-for-like.
- **README net position.** "Not two interleaved streams" and "affixes… rather than a peelable code" should be downgraded to what was actually tested.
