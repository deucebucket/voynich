> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 82: what the lag-1 line coupling is made of (issue #324)

Preregistered in `scripts82/PREREG82_LINE_COUPLING.md` (PR #340, merged before any round-82 statistic was computed; see D0 for one debugging print). Scripts: `scripts82/common82.py`, `820_calibrate.py`, `821_measures.py`, `822_report.py`. Results: `results82/` (`calibration.json`, `measures.json`, `verdict.json`, `tables.md`, run logs). Follows round 80 (`scripts80/REPORT80_LINE_LAG.md`).

No decipherment is claimed and no meanings are assigned. "Entry-like", "copy-like" and "drift-like" name statistical profiles. They are not genres, and they are not mechanisms proven for the manuscript.

## Verdict

**Preregistered verdict: drift inconclusive (instrument, G5); entries vs copying unresolved.** Three of the six gate checks failed:
- G2 (`plant_dir` direction z +2.2, below the +3 the gate required);
- G4 (no real-paragraph control shows a drop at paragraph breaks);
- G5 (the clause that `gsc3_cal` must have DT >= +3 was a wrong prediction).

So the direction and chain criteria, the paragraph criterion and the drift criterion cannot be read as preregistered. The slot criterion (G1) and the span criterion (G3) can be read:
- **A1 slot alignment fails.** Words shared by neighbouring Voynich lines do not sit in matching slots. DPOS_x z -0.1 and EDGE_x z -1.1. The positional offset of the excess shared words is 0.31 (95% CI 0.24-0.41), against 0.32 for pairs from the page null. The planted same-slot copy gives -9.1 / +7.9 and 0.11.
- **B3 span passes only through the fuzzy measure,** SPAN_f +6.3 (bifolium +10.5). This measure turns out not to be specific (D5). The exact two-word span measure SPAN_x is +2.0 (bifolium +3.6) and does not pass Holm.

Under the preregistered rule this gives "unresolved". The nearest controls on the preregistered z vector are descriptive only: `plant_dir` (4.2), `plant_any` (7.0), `drift_s40` (7.6), `drift_s20` (9.8) and `herbal_entries` (10.0).

**Secondary reading (deviations D1-D5, not the verdict of record).** D1 reads G2 on the calibrated copy generator alone. D2 reads G5 on the drift clause alone, and both then pass. The Voynich lag-1 coupling then has this profile:
1. **Position-free.** No slot alignment and no preserved word order (ORDER z -0.4). Line-per-entry lists are slot-aligned: price lists EDGE_x +7.4, inventories DPOS_x -2.3 / EDGE_x -3.8, accounts DPOS_x -3.9. Their excess offsets are 0.09-0.17, against Voynich's 0.31. Voynich's excess offset is the same as that of prose (Pliny 0.31, Bede 0.25), copy generators (0.25-0.38) and drift (0.29-0.37).
2. **No copy direction.** In one-edit pairs between line n and n+1, the later form is the rarer one in 49.3% of the pairs with unequal frequency (n = 5,784; page-flip z -1.2; bifolium flip -1.1). Every copy-with-mutation generator has a direction:
   - `gsc3rp` at all five rates: DIR 0.58-0.65, z +6.4 to +10.8. That includes rate 0.05, whose ED1 coupling (z +6.7) is half of Voynich's.
   - Timm: 0.537, z +5.3.
   - Entries, prose and drift all sit at 0.49-0.53 (|z| <= 1.6).

   If Voynich's excess one-edit pairs (14% of its one-edit pairs) were gsc3-like copies, DIR would be about 0.57 (expected z about +12). This form of copying is contradicted. Copies mutated with Voynich's own affix pools (`plant_dir`, the round-37 edit operator) carry only a weak direction (about 0.57 among the planted pairs). At Voynich's excess that predicts DIR about 0.51 (z about +1.7). The observed -1.2 is 2.9 sd below this, so it is disfavoured but not excluded (D4).
3. **Variant chains across three lines** (CHAIN z +9.4, bifolium +15.9). This is not specific to copying. Entries (accounts +8.0, price lists +6.4, inventories +4.5), prose (Pliny +3.6) and short-scale drift (`drift_s10` +8.3) chain too.
4. **No paragraph-break drop.** The coupling is as strong across a paragraph break as inside a paragraph:
   - ED1 obs/null 1.24 across against 1.19 within (across-break z +4.2);
   - LEX 1.19 against 1.21;
   - PARDROP z +0.2 / -0.8.

   The paragraph test has no validated positive control (G4), so this is descriptive. It matches the copy generators, which copy across breaks by construction (`gsc3_cal` 1.29 / 1.29). It also matches pseudo-paragraph texts (Bede on the Voynich skeleton, 1.21 / 1.18).
5. **One-edit variants are sharper at lag 1 than a smooth drift allows. Exact shared words are not.** The detrended lag 1 (triplet "-1/+2" baseline) and the moving-window baseline (lines at distance 2-3) give:

   | measure | DT | DTW |
   |---|---|---|
   | ED1 | +3.5 (bifolium +4.6) | +4.8 (bifolium +5.6) |
   | LEX | -0.7 | +0.8 |

   The calibrated drift simulation passes the drift check (LEX L1 +7.6, DT_LEX -0.4, DT_ED1 +1.6). A smooth page-level drift therefore accounts for the exact-word sharing, but not for the one-edit variant excess at lag 1. The drift simulations also couple exact words far more than variants (`drift_s40` LEX +8.0 against ED1 +4.1). Voynich is the reverse (LEX +6.3, ED1 +12.2).
6. **No drop at drawings.** Line pairs that are both split by a plant stem (`<->`, 457 pairs) are coupled like the rest (ED1 ratio 1.21, z +5.3, against 1.19 for uninterrupted pairs). The 9 vertical drawing gaps show ED1 ratio 2.2 (z +2.9, descriptive, too few to test).

**Reading.** The coupling is neither of the two named mechanisms in its tested form:
- **Not the entry-list form.** It has no slot alignment, no repeated frames (SPAN_x +2.0 against +12 to +30 in the entry texts) and no paragraph drop.
- **Not the copy-and-mutate form with rarer copies.** It has no direction, against z +6 to +11 for the copy generators at matched or weaker strength.
- **Not a smooth vocabulary drift alone.** The variant excess is sharp at lag 1.

What remains is a short-range, undirected, position-free excess of one-edit variants between neighbouring lines, with exact-word sharing that a smooth local vocabulary trend explains. Two things fit this. One is copying whose mutations land on common forms as often as on rare ones, which the `plant_dir` level of direction cannot exclude. The other is a local spelling or variant-family drift (production in sessions). The test does not separate them. It removes the line-per-entry list reading and gsc3/Timm-type directed copying.

## Gate (read before the Voynich numbers; see D0)

| check | result | numbers |
|---|---|---|
| G1 slot | **PASS** | `plant_slot` DPOS_x -9.1, EDGE_x +7.9; `plant_any` DPOS_x +1.9 |
| G2 direction/chain | **FAIL** | `gsc3_cal` (= `gsc3rp_r20`) DIR 0.601, z +9.9, CHAIN +8.9 (pass); `plant_dir` DIR 0.513, z +2.2 (fail) |
| G3 span | **PASS** | `plant_span` SPAN_x +52.4 |
| G4 paragraph | **FAIL** | `herbal_entries` PARDROP LEX +1.0 / ED1 -0.3; `tang` -0.8 / +1.3; `gsc3_cal` -0.3 / +0.0 |
| G5 drift | **FAIL** | `drift_cal` (= `drift_s40`) LEX L1 +7.6, DT_LEX -0.4, DT_ED1 +1.6 (pass); `gsc3_cal` DT_ED1 +1.4 (the preregistered >= +3 fails) |
| G6 negative | **PASS** | `shuffled` max \|z\| 1.5 on M1-M3, M6 and DIR |

**Calibration** (round-80 `analyze`, LEX/ED1 L1 z; Voynich +6.3 / +12.2):

| text | LEX L1 | ED1 L1 |
|---|---|---|
| `gsc3rp_r05` | -0.0 | +6.5 |
| `gsc3rp_r10` | +3.4 | +8.8 |
| `gsc3rp_r20` | +3.3 | +15.5 |
| `gsc3rp_r35` | +5.4 | +28.8 |
| `gsc3rp_r70` | +18.5 | +46.9 |
| `drift_s10` | +56.6 | +3.4 |
| `drift_s20` | +28.2 | +2.8 |
| `drift_s40` | +8.0 | +4.1 |

No copy rate matches both measures, and neither does any sigma. The copy generator couples variants much more than exact words, drift does the reverse, and Voynich sits between them. Nearest by the preregistered distance: `gsc3rp_r20` (4.4) and `drift_s40` (8.3).

## Results (z against the page position-stratified null, 200 seeds; DIR against the page-flip null, 10,000 draws)

| text | LEX L1 | ED1 L1 | DPOS_x | EDGE_x | ORDER | SPAN_x | SPAN_f | CHAIN | PARDROP LEX/ED1 | DT LEX/ED1 | DTW LEX/ED1 | DIR (z) | excess offset [CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| inventories | +23.8 | +7.0 | -2.3 | -3.8 | +1.0 | +19.8 | +6.8 | +4.5 | n/a | +9.6 / +2.8 | +12.9 / +3.1 | 0.504 (+0.3) | 0.16 [0.13, 0.18] |
| accounts | +31.6 | +9.7 | -3.9 | -0.1 | +0.5 | +30.0 | +17.1 | +8.0 | n/a | +6.2 / +5.4 | +12.6 / +6.9 | 0.512 (+1.6) | 0.17 [0.15, 0.19] |
| price_lists | +14.5 | +3.7 | -3.8 | +7.4 | +1.4 | +12.2 | +4.2 | +6.4 | n/a | +4.2 / +0.8 | +6.7 / +1.6 | 0.508 (+0.7) | 0.09 [0.06, 0.13] |
| litany | +1.3 | +0.5 | +1.3 | +0.1 | +0.7 | -6.4 | +0.2 | -0.6 | n/a | -5.0 / -0.1 | -2.4 / -0.0 | 0.500 (-0.0) | |
| herbal_entries | +6.0 | +0.7 | -1.9 | +1.4 | +0.1 | +4.0 | -1.2 | +1.5 | +1.0 / -0.3 | -1.6 / -1.7 | -0.2 / -1.6 | 0.503 (+0.1) | 0.27 [0.15, 0.36] |
| bede | +6.7 | +3.1 | -2.2 | -1.8 | +1.5 | +3.8 | +0.4 | +0.2 | -0.2 / -0.1 | +0.9 / +0.5 | +1.8 / +0.6 | 0.494 (-0.3) | 0.25 [0.11, 0.35] |
| pliny | +13.6 | +6.8 | -1.0 | +1.5 | +0.0 | +9.7 | +5.7 | +3.6 | n/a | +4.9 / +3.2 | +5.8 / +3.2 | 0.496 (-0.2) | 0.31 [0.26, 0.36] |
| herbarium | +4.1 | +0.4 | -1.8 | +0.1 | -0.7 | +3.9 | +2.9 | +0.9 | +0.3 / -0.6 | -0.4 / -0.7 | -0.8 / -1.6 | 0.532 (+1.1) | |
| tang | +3.8 | -0.4 | -1.7 | +0.4 | +0.6 | +11.6 | -0.8 | +0.2 | -0.8 / +1.3 | +2.8 / -0.5 | +3.6 / -0.4 | 0.503 (+0.2) | |
| gsc3rp_r05 | -0.1 | +6.7 | +0.3 | -2.2 | -0.1 | -0.6 | +1.2 | +3.4 | +0.9 / -1.3 | -1.2 / -0.3 | -0.9 / +1.6 | 0.580 (+6.4) | |
| gsc3rp_r10 | +3.5 | +9.5 | -2.5 | -0.0 | -1.0 | +1.2 | +5.2 | +4.1 | +0.8 / +0.8 | +0.9 / +0.3 | +0.5 / -0.2 | 0.588 (+8.2) | |
| **gsc3rp_r20 (cal)** | +3.1 | +14.9 | -1.3 | +0.1 | +0.6 | +3.1 | +5.6 | +8.9 | -0.3 / +0.0 | +1.2 / +1.4 | +1.5 / +1.8 | 0.601 (+9.9) | 0.25 [0.05, 0.43] |
| gsc3rp_r35 | +4.9 | +28.6 | -0.1 | +0.3 | -1.4 | +0.9 | +9.7 | +20.2 | -1.3 / +0.6 | -0.3 / +3.0 | -0.1 / +6.2 | 0.649 (+10.8) | 0.35 [0.24, 0.45] |
| gsc3rp_r70 | +18.3 | +52.6 | +1.5 | -2.4 | -0.7 | +2.5 | +23.5 | +39.2 | +1.8 / -1.8 | +1.9 / +1.8 | +0.9 / +5.6 | 0.606 (+10.5) | 0.38 [0.35, 0.42] |
| timm | +38.2 | +45.8 | -0.2 | -1.5 | -0.7 | +7.3 | +17.6 | +39.6 | +0.4 / -2.5 | +0.9 / +0.9 | +0.9 / +2.0 | 0.537 (+5.3) | 0.37 [0.35, 0.39] |
| LG_gscL_rp_s0 | +1.7 | +0.8 | +1.9 | -2.8 | +0.7 | +0.8 | -0.0 | -0.5 | +1.2 / +0.9 | +0.8 / +0.8 | +0.1 / -0.1 | 0.498 (-0.2) | |
| drift_s10 | +53.9 | +3.6 | -0.7 | +2.0 | -0.6 | +30.6 | +14.7 | +8.3 | +3.8 / +1.0 | +9.3 / +1.3 | +16.9 / +1.2 | 0.506 (+0.8) | 0.36 [0.35, 0.37] |
| drift_s20 | +27.3 | +3.0 | -0.0 | +1.0 | -1.1 | +9.4 | +9.9 | +5.6 | +3.0 / +0.4 | +2.2 / +0.8 | +4.1 / +1.5 | 0.500 (+0.0) | 0.37 [0.35, 0.39] |
| **drift_s40 (cal)** | +7.6 | +4.3 | -2.2 | +1.0 | +0.7 | +2.3 | +1.1 | +2.5 | +1.1 / -0.8 | -0.4 / +1.6 | +0.7 / +1.7 | 0.496 (-0.6) | 0.29 [0.21, 0.37] |
| shuffled | +0.2 | +0.8 | +0.9 | +0.9 | -0.7 | -1.5 | +0.5 | +1.2 | +0.2 / +0.7 | -0.8 / -0.2 | -1.2 / +0.2 | 0.506 (+1.0) | |
| plant_slot | +16.7 | +11.8 | **-9.1** | **+7.9** | +1.0 | +3.2 | +7.3 | +9.2 | +2.9 / -1.0 | +6.7 / +3.3 | +9.0 / +4.6 | 0.492 (-1.4) | 0.11 [0.08, 0.15] |
| plant_any | +15.2 | +12.2 | +1.9 | -0.8 | -0.9 | +3.4 | +8.0 | +9.1 | +2.6 / -0.6 | +5.4 / +4.0 | +7.5 / +5.0 | 0.492 (-1.4) | 0.36 [0.33, 0.40] |
| plant_span | +27.4 | +12.2 | +0.7 | -1.5 | +4.2 | **+52.4** | +8.1 | +8.6 | +6.1 / -0.5 | +13.5 / +3.3 | +17.9 / +4.7 | 0.491 (-1.4) | 0.33 [0.31, 0.36] |
| plant_dir | +6.5 | +15.3 | -0.3 | -1.4 | -0.6 | +2.2 | +7.5 | +10.9 | +0.2 / -0.0 | -0.6 / +5.3 | +0.8 / +7.0 | 0.513 (+2.2) | 0.31 [0.23, 0.40] |
| **Voynich full** | +6.4 | +12.1 | -0.1 | -1.1 | -0.4 | +2.0 | **+6.3** | **+9.4** | +0.2 / -0.8 | -0.7 / **+3.5** | +0.8 / **+4.8** | 0.493 (-1.2) | 0.31 [0.24, 0.41] |
| Voynich (bifolium null) | +11.6 | +19.6 | -0.2 | -1.3 | -0.4 | +3.6 | +10.5 | +15.9 | +0.2 / -1.5 | -0.6 / +4.6 | +0.9 / +5.6 | 0.493 (-1.1, bif flip) | 0.31 |
| herbal A | +2.9 | +4.3 | -0.4 | -1.1 | +0.4 | +2.2 | +3.7 | +4.0 | +0.2 / -0.6 | +2.4 / +1.1 | +2.0 / +2.3 | 0.512 (+0.7) | |
| stars B | +4.2 | +6.0 | -0.7 | -0.8 | +0.2 | +1.2 | +2.4 | +3.6 | -0.0 / +1.7 | +0.1 / +1.4 | +0.7 / +1.6 | 0.486 (-0.9) | 0.25 [0.12, 0.36] |
| biological B | +3.8 | +7.2 | -0.8 | -0.2 | -0.5 | +0.7 | +4.7 | +5.9 | -1.2 / +1.3 | -0.9 / +2.4 | +0.7 / +3.0 | 0.483 (-1.3) | 0.26 [0.13, 0.43] |

"Excess offset" is the mean |relative position difference| of the shared words in excess of the null, with a page-bootstrap CI. It is given only where the excess is large enough for a finite CI. Uniform random positions give about 0.33, and the page-null pairs give 0.30-0.38. PARDROP is "n/a" for generic-layout texts, whose paragraphs are not real. More columns (DPOS_e, FREQ, SPAN_3) and the paragraph, drawing and calibration tables are in `results82/tables.md`.

**Voynich Holm family** (14 tests, alpha 0.01 two-sided; a test is kept if it passes Holm and its bifolium z has the same sign with |z| >= 2). Kept: CHAIN (+9.4), SPAN_f (+6.3), DTW_ED1 (+4.8), DT_ED1 (+3.5). Not kept: DPOS_x, EDGE_x, DPOS_e, ORDER, DIR, SPAN_x (+2.0), PARDROP_LEX/ED1, DT_LEX, DTW_LEX.

**Cells.** None of the three powered cells shows slot alignment, and none shows a direction (DIR 0.48-0.51). Chains are present in all three (z +3.6 to +5.9). The DT/DTW ED1 sharpness is clear only in biological B (DTW_ED1 +3.0) and in the full corpus. In herbal A, DT_LEX is +2.4.

**Other descriptives.**
- Shared exact types at lag 1 are slightly rarer than shared types in null pairs (FREQ z -2.0). They are not frequent "content" words, and the entry texts are far more extreme here (-12 to -13).
- Exact shared spans of 3+ words: 1 in all of Voynich, against 476-1,832 in the entry texts.
- HAPAX (later-hapax share minus earlier-hapax share): Voynich -0.08, `gsc3_cal` +0.42.

## Deviations (dated 2026-11-21)

- **D0 (disclosure):** while debugging `common82.measure`, a smoke test on the first 800 Voynich lines (50 null seeds) was printed before the gate was read. Its numbers were not used, and every statistic above comes from the full run. The gate rules and thresholds were fixed in the merged prereg and were not changed.
- **D1:** G2 read with `gsc3_cal` alone in the secondary reading. `plant_dir` failed because the round-37 edit operator draws Voynich's own prefixes, suffixes and twins. The mutated copy is therefore often a common form, so its planted pairs carry only a weak rarity direction (about 0.57). At 15% of pairs that does not reach z +3. This is a property of that mutation model, and it is reported as such in Verdict item 2. It is not treated as a broken instrument.
- **D2:** G5's second clause was a wrong prediction. `gsc3` copies uniformly from the previous 3 lines, so lag 1 is no closer than lags 2-3, and DT/DTW are about 0 by construction (calibration: ED1 L1/L2/L3 +15.5 / +10.5 / +7.2). The secondary reading uses the drift clause, which passed.
- **D3:** G4 failed because neither real-paragraph control (`herbal_entries`, `tang`) loses coupling at its breaks. Their within-paragraph coupling is weak (ED1 L1 +0.7 and -0.4), so the test has no power on them. The Voynich paragraph numbers are descriptive.
- **D4 (post hoc):** the expected DIR under copying at Voynich's excess, from the planted-pair direction of `gsc3_cal` and `plant_dir` (`verdict.json` `secondary.direction_power`). Excess share = 1 - 1/ratio of one-edit pairs per line pair.
- **D5 (post hoc):** SPAN_f is not specific to span copying. Single-word planted copies raise it as much as two-word spans do (`plant_any` +8.0, `plant_dir` +7.5, `plant_span` +8.1), because any extra one-edit link next to an existing near-match makes a fuzzy bigram. B3 therefore rests on SPAN_x, which is not kept (+2.0; bifolium +3.6).

## Limits

- The preregistered verdict is inconclusive on drift and unresolved on entries vs copying. Everything under "secondary reading" depends on D1-D5, chosen after the gate was read.
- **The direction test only rejects copy models whose mutations make rarer forms.** A copier who mutates onto existing common forms (as `plant_dir` does) leaves little rarity direction. At Voynich's excess that is about z +1.7, which the observed -1.2 does not exclude decisively.
- **Rarity is whole-text frequency.** A local-first-occurrence direction measure was not run, because it is asymmetric under page reversal and the flip null does not apply to it.
- Only one copy generator family (round-53 `gsc3`, copying from 3 lines with 1-2 affix edits) and one Timm implementation were run. A copier that takes only from the line immediately above was not built. It would make DT positive, and then G5's second clause would hold.
- The drift simulation draws from the page's own tokens with a Gaussian trend in a random latent order. Real topic drift could be shaped differently, for example with clustered rather than smooth vocabulary.
- The entry controls are English, Latin and German lists with one entry per line. Entries laid out as running text, as in `herbal_entries`, are not slot-aligned either (DPOS_x -1.9, excess offset 0.27). So "no slot alignment" excludes line-per-entry layouts, not entries written as prose.
- Paragraph-break and drawing-gap tests lack validated positive controls (G4) or enough pairs (9 vertical gaps).
- One transcription (ZL, corpus 10b). Unit edit distance is over EVA glyph units.

## Board

- `local-copy-near-repeats`: the lag-1 excess is a position-free, undirected excess of one-edit variants that chain across 3 lines (CHAIN z +9.4, DIR 0.493 z -1.2), sharper at lag 1 than a smooth drift. Copying is compatible only if mutations land on common forms as often as on rare ones (round 82, secondary reading).
- `timm-schinner-generator`: copy-and-mutate gives a rarity direction at every strength tested (Timm z +5.3; gsc3 z +6 to +11, even at half Voynich's coupling), and Voynich has none (z -1.2). This adds to K47 at the line level (round 82).
- `rugg-table-grille`: a neighbour-coupling rule added to a grille must be undirected and position-free. Copying from the lines above with affix mutation gives the wrong direction profile (round 82).
- `page-level-vocabulary-clustering`: a smooth within-page vocabulary drift accounts for the lag-1 sharing of exact words (DT_LEX -0.7), but not for the lag-1 excess of one-edit variants (DT_ED1 +3.5, DTW_ED1 +4.8) (round 82, secondary reading).
- `glossary-label-list`: line-per-entry lists put shared words in matching slots and repeat frames (price lists EDGE_x +7.4, SPAN_x +12 to +30 in the entry texts). Voynich neighbouring lines do neither (EDGE_x -1.1, SPAN_x +2.0) (round 82).
