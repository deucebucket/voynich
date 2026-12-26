# Round 80: line-lag overlap, verse or parallel entries vs a line-composed generator (issue #324)

Preregistered in `scripts80/PREREG80_LINE_LAG.md` (PR #337, merged before any round-80 statistic was computed). Scripts: `scripts80/common80.py`, `800_build.py`, `801_lag.py`, `802_report.py`. Results: `results80/` (`texts_manifest.json`, `controls.json`, `voynich.json`, `blocks.json`, `tables.md`, `verdict.json`, `lag.png`, `run_log.txt`). Source: review 2 proposal 1 (`review/REVIEW_69_79.md`, test 1).

No decipherment is claimed and no meanings are assigned. "Verse-like" and "entry-like" name statistical profiles. They are not genre claims about the manuscript.

## Verdict

**Preregistered verdict: inconclusive (instrument).** Two of the four gate checks failed:
- **G2 failed because the generator prediction was wrong.** The prereg said the round-53 line-grammar generators were line-independent and predicted a flat profile. They are not line-independent. In `sim53.generate` the grille pointer moves one row per word through a 40-row table per section x Currier cell, and it keeps moving across line breaks. A line of about 8.5 words therefore uses rows that the next two lines do not use, and the same rows come round again about 4.7 lines later. The instrument picks this up correctly: interior-word overlap is *depleted* at lags 1-2 (LEX z -14 and -28 for `LG_grille` seed 0) and in excess at lag 4 (+20), so PER_4 is significant. All six grille/gscL seeds, `grille_cell_EO` and `LG_gsc3` come out LAG-STRUCTURED.
- **G3 failed because LEN is inherited from the skeleton.** Token-shuffled Voynich keeps Voynich's line lengths, and those lengths are coupled between neighbouring lines (page layout: lines beside a drawing are short together). LEN L1 is z +25 for every text laid on the Voynich skeleton: shuffled, Bede, every generator and Voynich itself. Under that rule the shuffled control is ADJACENT, not FLAT.

G1 passed: 3 of 4 verse texts are LAG-STRUCTURED. Tang, Truyện Kiều and Dante pass; the hymns are ADJACENT under the primary null. G4 passed: the planted lag-2 copy is found.

**Secondary reading, with deviations D1 and D2 below (not the verdict of record).** D1 adds truly line-independent generators. D2 drops LEN for texts on the Voynich skeleton. With both, the repaired gate passes. The line-independent generators are FLAT and the shuffled control is clean except for a GLY L1 of +3.4 that comes from line length (see Limits). The secondary reading:
1. **Voynich lines are not independent.** Neighbouring lines in a paragraph share interior words and one-edit variants beyond the page baseline, and the excess falls off with lag:
   - full corpus, z at lags 1/2/3: LEX +6.3 / +7.3 / +2.8, ED1 +12.2 / +5.1 / +3.1, GLY +16.0 / +9.3 / +6.2;
   - in raw terms, 21% more shared interior word types and 19% more one-edit pairs at lag 1 than in the page null;
   - the line-independent generators sit at LEX +0.8 / +1.6, ED1 +0.3 / +0.9, GLY +2.5 / +0.9.
   The coupling is in every section x Currier cell: an ED1 or GLY adjacency test passes Holm in all six. It also holds under the bifolium null. **This falsifies "lines are independent units given the page pool".**
2. **Voynich has no verse-like periodicity.** In all three verse texts that pass, the period is carried by the line edges (rhyme or length slot), with z between 20 and 106:
   - Tang: rhyme echo at lag 2 (RHY PER_2 +22);
   - Dante: lag-2 rhyme (RHY NM +93);
   - Kiều: 6/8 length alternation (LEN NM +68).
   Voynich's end-slot echo is flat at every lag (RHY z between -2.5 and +1.6; NM -0.4, PER_2 -2.2). Its LEN profile is the skeleton's own. A deterministic word-for-word encoding such as verbose substitution or a squeeze with a final sign maps equal word endings to equal glyph endings, so rhyme of this strength would survive it.
3. **The one periodic test that passes is the known first-glyph alternation.** FST NM z +5.8: the first two units of a line's first word repeat less than expected at lag 1 (z -6.3) and slightly more at lag 2 (+2.7). This is the alternation found in rounds 51 and 53. The round-53 generators with the alternation rule reproduce it (`LG_gscL_rp` +3.0, `LG_gsc3` +3.4). It is a line-start rule, not stanza structure.
4. **Voynich does not look like the round-53/47 table walk either.** That walk depletes overlap at lags 1-2. Voynich is in excess there.

**Rank 1 vs rank 2.** The test separates verse from generators, but not entries from a drifting-pool generator:
- **Rank 1 as built in rounds 47/53 is contradicted on this measure.** The table walk gives the wrong sign at lags 1-2, and line-independent drawing gives none of the coupling. A rank-1 generator now needs a neighbour-coupling rule, such as copying from the lines above (`LG_gsc3` has the right shape but about 3.5 times the ED1 strength: lag-1 z +43 against +12).
- **The verse form of rank 2 loses support.** It has no rhyme or length period, although an encoding that keeps word endings would preserve one.
- **The entry or prose form of rank 2 is compatible.** Inventories, accounts, price lists, Bede and Pliny all show the same monotone adjacency: LEX L1 +7 to +34, ED1 L1 +3 to +10.

So the test does not pick between rank 1 and rank 2. It removes "independent lines" from rank 1 and "verse" from rank 2. What is left on both sides is text whose neighbouring lines share vocabulary, and the coupling decays within about 3 lines.

## Texts and controls (lines capped at 4,130 = Voynich's paragraph lines)

| text | group | lines | paragraphs (median lines) | source |
|---|---|---|---|---|
| Voynich | | 4,130 | 742 (4) | corpus 10b `voynich_running` |
| tang | verse | 4,137 | 402 poems (8) | `data79/lines/tang_pinyin.json` |
| kieu | verse | 3,254 | 543 (6, generic) | `data79/lines/kieu_viet_tone.json` |
| dante | verse | 4,130 | 704 (6, generic per canto) | `italian_dante` natural verses |
| hymns | verse | 2,092 | 242 stanzas (4) | `data20` hymns |
| litany | entries | 1,394 | 233 (6) | `data20` litany_all |
| inventories / accounts / price_lists | entries | 1,645 / 4,130 / 1,116 | generic | round 63 (Richmond, Durham, TCP tariffs) |
| herbal_entries, psalms | reported | 4,136 / 2,527 | entry / psalm | round 63 herbals cut to 8-word lines; `data20` psalms |
| bede / pliny / herbarium | prose | 4,129 / 4,130 / 1,810 | skeleton / generic / own | corpus 10b; round 51 real-line texts |
| LG_grille, LG_gscL (seeds 0-2), LG_gsc3, grille_cell_EO, timm | generators | 4,130 | Voynich skeleton | rounds 53, 47, 51 |
| LG_grille_rp, LG_gscL_rp (D1) | line-independent generators | 4,130 | Voynich skeleton | round 53 with pointer re-drawn per line |
| shuffled | negative | 4,130 | Voynich skeleton | tokens shuffled within page |
| plant2_voynich / plant2_grille | planted | 4,130 | | 15% of lines get one interior word from line n-2 |

## Results (page null, position-stratified, 200 seeds; z)

| text | class (prereg) | class without LEN | LEX L1 | LEX L2 | LEX PER_4 | ED1 L1 | GLY L1 | RHY NM | RHY PER_2 | FST L1 | FST NM | LEN L1 | LEN NM |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tang | LAG | LAG | +4.4 | -1.1 | -1.3 | -0.4 | +2.7 | +19.3 | +22.1 | +1.6 | -0.3 | +37.8 | -5.5 |
| kieu | LAG | ADJ | +5.1 | +2.4 | | -0.9 | -0.9 | -22.6 | -2.2 | +3.3 | -2.3 | -46.0 | +67.8 |
| dante | LAG | LAG | +4.2 | +4.5 | | +2.2 | +2.0 | +93.5 | +80.6 | -4.3 | +1.6 | +1.6 | +0.5 |
| hymns | ADJ | ADJ | +10.1 | +10.6 | -0.7 | +1.3 | +2.2 | -7.3 | -3.0 | +3.6 | +1.7 | +5.8 | +1.6 |
| litany | LAG | LAG | +1.5 | +9.1 | | +0.5 | -8.6 | +13.1 | +13.3 | -2.1 | +17.0 | +2.8 | +2.8 |
| inventories | ADJ | ADJ | +24.0 | +9.1 | | +5.9 | +8.8 | -1.7 | -0.9 | +13.0 | -3.9 | +6.8 | -1.6 |
| accounts | ADJ | ADJ | +34.0 | +19.1 | | +10.0 | +22.2 | -3.1 | -1.6 | +12.8 | -3.8 | +10.5 | -3.9 |
| price_lists | ADJ | ADJ | +14.0 | +7.9 | | +3.5 | +5.0 | -1.4 | -1.3 | +13.8 | -4.2 | +4.6 | +0.6 |
| bede | ADJ | ADJ | +7.3 | +3.8 | +0.1 | +2.9 | +3.8 | +0.7 | -1.3 | +1.0 | -0.8 | (+23.6 skel.) | |
| pliny | ADJ | ADJ | +13.0 | +4.7 | | +6.5 | +15.5 | -1.8 | +0.9 | +4.9 | -0.5 | +20.2 | -3.6 |
| LG_grille s0 | LAG | LAG | -14.2 | -28.5 | +11.4 | -1.9 | -0.6 | -1.6 | +1.0 | -5.3 | +0.8 | (skel.) | |
| LG_gscL s0 | LAG | LAG | -9.3 | -19.1 | +7.8 | +1.1 | +1.3 | -1.5 | +0.4 | -5.2 | +2.0 | (skel.) | |
| grille_cell_EO | LAG | LAG | -30.3 | -22.0 | +11.3 | +4.5 | -20.2 | -0.1 | +1.3 | -3.5 | +0.1 | (skel.) | |
| LG_gsc3 | LAG (FST NM) | LAG (FST NM) | +14.7 | +3.0 | -0.9 | +43.2 | +29.4 | -1.0 | -1.9 | -0.1 | +3.4 | (skel.) | |
| timm | ADJ | ADJ | +38.2 | +29.9 | -5.2 | +47.1 | +31.1 | +0.8 | +0.9 | +5.7 | -0.3 | (skel.) | |
| **LG_grille_rp** (D1) | ADJ (LEN) | **FLAT** | +0.8 | -0.2 | -2.2 | +0.3 | +2.5 | -1.8 | +0.1 | -3.0 | +1.4 | (skel.) | |
| **LG_gscL_rp** (D1) | ADJ (LEN) | **FLAT** | +1.6 | +0.1 | +0.2 | +0.9 | +0.9 | -0.2 | -0.1 | -4.3 | +3.0 | (skel.) | |
| shuffled | ADJ (GLY, LEN) | ADJ (GLY +3.4) | +0.3 | +2.0 | -0.3 | +0.9 | +3.4 | -0.5 | +1.7 | -0.1 | -0.2 | (skel.) | |
| plant2_voynich | LAG | LAG | +4.3 | **+24.3** | -1.1 | +12.2 | +15.1 | -0.4 | -2.2 | -6.3 | +5.8 | (skel.) | |
| **Voynich full** | LAG (FST NM) | LAG (FST NM) | **+6.3** | **+7.3** | -0.0 | **+12.2** | **+16.0** | -0.4 | -2.2 | -6.3 | **+5.8** | +26.4 (skel.) | -3.8 |

"(skel.)": LEN is identical by construction for every text on the Voynich skeleton (LEN L1 +25.2 to +26.4). Full tables, all lags and measures: `results80/tables.md`.

**Voynich by section x Currier (page null; bifolium null in brackets).** Holm over all 7 units: 150 periodic tests, 42 adjacency tests, alpha 0.01.

| cell | lines | class | LEX L1 | LEX L2 | ED1 L1 | GLY L1 | RHY NM | FST L1 | FST NM | passing (Voynich-wide Holm) |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 4,130 | LAG (FST NM only) | +6.3 [+12.4] | +7.3 | +12.2 [+19.6] | +16.0 [+23.7] | -0.4 | -6.3 | +5.8 [+5.7] | FST NM; LEX, ED1, GLY, LEN L1 |
| herbal A | 1,225 | LAG (FST NM, own family) | +2.9 | -0.1 | +4.6 [+7.5] | +6.2 [+11.0] | +0.3 | -4.5 | +3.7 | ED1, GLY, LEN L1 |
| stars B | 1,084 | ADJ | +4.2 [+7.0] | +3.4 | +5.5 [+8.6] | +10.8 [+14.7] | -1.0 | -1.1 | +0.5 | LEX, ED1, GLY L1 |
| biological B | 745 | ADJ | +3.8 [+6.1] | +4.9 | +7.3 [+9.7] | +9.8 [+14.2] | -0.4 | -3.2 | +3.3 | LEX, ED1, GLY, LEN L1 |
| herbal B | 377 | ADJ | +0.0 | +1.9 | +2.0 | +3.9 [+6.4] | +0.4 | -2.2 | +2.1 | GLY, LEN L1 |
| pharmaceutical A | 224 | ADJ | -0.4 | +1.0 | +3.7 [+7.3] | +4.2 [+7.8] | -0.4 | -2.3 | +2.4 | ED1, GLY L1 |
| text-only B | 198 | ADJ | +0.9 | +0.4 | +2.7 | +5.3 [+6.7] | -0.3 | -1.0 | +0.7 | GLY L1 |

No cell shows an end-slot (RHY) period, an excess at a fixed lag > 1 on LEX/ED1, or a LEN alternation. Herbal A's FST NM (+3.7) passes its own family but not the Voynich-wide one.

**Power at Voynich's sizes** (blocks of >= 400 lines of whole pages, primary null; share LAG-STRUCTURED): Tang 8/8, Kiều 7/7, Dante 8/8, hymns 1/2, planted Voynich 6/8, Bede 0/8, line-independent grille 0/8, accounts 0/8, Timm 0/8, `LG_gsc3` 1/8. Three of the four verse texts are detected in >= 75% of blocks, so cells of >= 400 lines (full, herbal A, stars B, biological B) are powered. The three smaller cells are underpowered, but they are ADJACENT, not FLAT, so this does not change the reading.

Figure: `results80/lag.png`, z by lag for the six measures. Green: verse. Purple: Bede. Yellow: accounts. Orange: the round-53 grille, the line-independent grille and `gsc3`. Black: Voynich.

## Deviations (dated 2026-11-21, after the gate was read)

- **D1:** added `LG_grille_rp` and `LG_gscL_rp`, the round-53 generators with the grille pointer re-drawn at the start of every line (`801_lag.make_rp`, the only code change is in the pointer). They were added after G2 failed, to give the "independent lines" prediction a generator that actually has independent lines.
- **D2:** in the secondary reading, LEN is excluded for texts on the Voynich skeleton. Voynich and all its skeleton controls share the same LEN values, so LEN cannot separate them. Texts with their own lines keep LEN.
- **D3 (clarification):** power blocks are whole pages totalling >= 400 lines, for every text and not only the skeleton texts, so that page-level nulls stay intact. Pliny's own blank-line paragraphs have a median of 1 line, so the prereg's generic layout rule (6-line paragraphs, 24-line pages) was applied to it.
- The bifolium null is reported as preregistered, but it is a weak check. It also scores the page effect as lag (`LG_grille_rp` and shuffled reach LEX/ED1/GLY L1 adjacency under it). It was used only as "the Voynich effect does not vanish", which holds.

## Limits

- The preregistered verdict is inconclusive. Everything under "secondary reading" depends on deviations chosen after the gate was read.
- **GLY is partly line length.** The cosine of two glyph profiles rises with line length, and lengths are coupled on the skeleton. The shuffled control (GLY L1 +3.4) and the line-independent grille (+2.5) measure that floor. Voynich's +16.0 is well above it, but the GLY number is not a pure content measure. LEX and ED1 do not have this problem (shuffled +0.3 and +0.9).
- Adjacency in Voynich could be a scribal or production effect: consecutive lines written in one session, with drift in spelling or vocabulary, rather than composed. The test cannot tell composition from production.
- The entry and prose controls are English, Latin and German. Their adjacency (topic runs, alphabetical order) is the type of profile Voynich has, not a fitted match. Voynich is weaker than accounts or inventories on LEX (+6.3 against +14 to +34) and close to Bede (+7.3) and Pliny (+13.0).
- Only one copy-from-above generator (`LG_gsc3`, 3 lines, rate 0.7) was run. Its strength is far above Voynich's. A weaker copy rate was not calibrated, so "a drifting-pool generator fits" is a shape statement, not a fit.
- Verse whose rhyme falls on a word-internal position, or verse broken across manuscript lines (layout-forced lines), would not show end-slot periodicity here. Round 50 showed that rhyme is lost when verse is laid out as prose.
- The hymns are weak as a positive control (stanzas of 4 lines leave only NM testable; ADJACENT under the primary null).

## Board

- `rugg-table-grille`: the round-53/47 table walk gives depletion at lags 1-2 and a period of about 4 lines, while Voynich has an excess at lags 1-2. Line-independent drawing gives no coupling. A grille needs a neighbour-coupling rule to meet this (round 80, secondary reading, gate inconclusive).
- `verbose-cipher-naibbe`, `many-to-one-t9-squeeze` (line-bounded source): verse sources lose support, because Voynich has no rhyme or length period, which a word-ending-preserving encoding would keep. Entry or prose-like line sources remain compatible.
- `verse-chant-refrain`: no rhyme-slot or length periodicity at powered sizes (RHY NM -0.4, PER_2 -2.2, against +19 to +93 in the verse controls). This adds to round 50's narrow rejection.
- `local-copy-near-repeats`: neighbouring lines share interior words and one-edit variants beyond the page baseline (ED1 L1 z +12.2), decaying within about 3 lines. Locality is confirmed at the line level.
- `timm-schinner-generator`: copy-and-vary has the right shape (monotone adjacency) but about 4 times the strength (ED1 L1 +47 against +12).
