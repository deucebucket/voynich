# Round 162: Proposal U (Wave 5g): real run-on verse and real line, paragraph and gap layout controls

Preregistered in `scripts162/PREREG162_PROPOSAL_U_RUNON_VERSE_REAL_LAYOUT.md` (PR #590). Addendum A (PR #591) was merged after the controls-only run and before any Voynich number. Code is in `scripts162/`: `1620_fetch_menota.py`, `1621_fetch_aberdeen.py`, `1622_build.py`, `common162.py` and `1623_run.py` (modes `controls`, `controls_addA`, `eval`). Results are in `results162/`: `build_log162.json`, `controls_162.json`, `controls_162_addA.json`, `eval_162.json` and `run1623_log.txt`. CPU only, `nice -n 10`. Runtimes: controls 5 min, addendum controls 2.5 min, eval 4 min.

Source: Gemini Proposal U (`wave5.txt` lines 105-124), which builds on deep research DR-05, DR-06_07, Prompt22 and Prompt23. No decipherment is attempted and no meaning is assigned. Each result is a number compared against controls.

## Verdicts

| arm | verdict | basis |
|---|---|---|
| **Arm 1**: run-on verse (R80 / R106 T3 repair) | **RUNON_VERSE_FALSIFIED** | All Arm 1 control gates pass. In both Currier A and Currier B, all 3 primary metrics separate Voynich from real run-on verse (p_holm 0.0006 each, 6 tests). |
| **Arm 2** under the preregistered rule | **INSTRUMENT_BLIND** | Both positive controls reach power 1.00. Both negative controls miss the <= 0.05 gate: NC-PAR 3/30 and NC-BRK 2/30. Under this rule Voynich is not interpreted. |
| **Arm 2** under Addendum A (recalibrated, reported alongside) | **REAL_LAYOUT_CERTIFIED**: PAR_NO_RESET_CERTIFIED and C1_CLOSURE_CERTIFIED_VS_REAL | PC power 1.00 and 1.00. On 200 fresh draws each, NC rates are 0.010 and 0.000. |
| Arm 2 GAP leg (R86 C1b) | **DEFERRED** | The data have 5 real line-internal blank-space junctions; the gate needs 30. |
| Old English / breviary hymn / *per cola et commata* / inter-word spacing arms | **DEFERRED** | No obtainable machine-readable source (see Data). |

## Data used

| set | source and licence | size |
|---|---|---|
| RV run-on verse | Menota main corpus, downloaded as a zip via the catalogue's own API (`clarino.uib.no/korpuskel-api/download-zip?corpus=menota`, 2026-11-26). Licence CC BY-SA 4.0, checked in each file header. Diplomatic level, with manuscript `<lb ed="ms"/>`, `<pb/>`, `<cb/>`, `<lg>`, `<l>`, `<p>` and `<space/>`. | 19 medieval texts (header year <= 1450), among them Codex Regius GKS 2365 4to and AM 544 4to *Völuspá*, Codex Wormianus AM 242 fol, the AM 132 fol sagas and Wolfenbüttel Aug. 9 10 4to. 25,053 tokens and 1,977 manuscript line breaks inside stanzas. 33.9% of those breaks fall inside a word, and only 17-25% fall at a verse-line boundary, so the verse really is run-on. |
| LV lineated verse | The same stanzas laid out one `<l>` verse line per line | 24,365 tokens |
| PR prose | Verse-free manuscript lines from the same 17 manuscripts | 365,186 tokens. 29.4% of line breaks fall inside a word. |
| PRA prose pool (Arm 2) | 9 medieval Menota texts with >= 30 paragraph starts at a line start | 41,930 lines, 1,131 cross-paragraph pairs, 43,477 line breaks |
| ABD Latin prose | Aberdeen Bestiary, Aberdeen UL MS 24, c. 1200 (`abdn.ac.uk/bestiary/ms24`, 206 folio pages, backslash marks each manuscript line end). © University of Aberdeen. The raw HTML is git-ignored and not redistributed; only aggregate numbers are published. | 45,499 tokens. 22.8% of line breaks fall inside a word. |

Sources checked but not obtainable:

- **Old English run-on verse.** Prompt23 checked these sources: the Digital Vercelli Book TEI cannot be downloaded; OEPF and Electronic Beowulf have no export; ASPR on OTA has verse lines only.
- **Reading MS 5650/20.** This is a single leaf on a JavaScript-only page, which is less than one block.
- **Codex Amiatinus.** Only images exist.
- **Piers Plowman Electronic Archive.** The verse is lineated and there is no open licence.
- **CATMuS.** It has no run-on flag, and line order is not preserved for some manuscripts.
- **Burns-style spacing.** No spacing measurements exist for any obtainable run-on transcription.

The data gate for each is in the prereg, section 2.

## Arm 1: is Voynich run-on verse?

**Instrument.** A block holds 60 same-stanza or same-paragraph line breaks. All statistics are leave-block-out.

- **CONT** (as redefined in Addendum A) is the coupling across a line break, in bits. It is measured under a space-blind unit bigram, minus 30 partner permutations.
- **JOIN** measures split words. It is the rate at which the last token of a line joined to the first token of the next line forms a word attested inside lines, minus 30 permutations.
- **EDGE** measures how distinct line edges are. It is the log-ratio of the first unit of line-initial words and the last unit of line-final words against line-internal words.
- **CAD** (positive control only) is the repetition of first units at lags 1-4 against within-block shuffles.

### Controls (all gates pass)

| control | gate | result |
|---|---|---|
| PC-RUNON-VERSE (a) | RV > LV on JOIN, RV > PR on CAD, p_holm < 0.01 | JOIN RV 0.113 vs LV 0.000 (p_holm 0.0002). CAD RV 1.69 vs PR 0.95 (p_holm 0.0002). |
| PC-RUNON-VERSE (b) | Classifier (JOIN_z >= 2.326 and CAD >= tau = 1.331, tau set on FIT blocks): power >= 0.80 on EVAL blocks; LV and PR called <= 0.20 | Power **0.8125** (13/16). LV called 0/30, PR called 0/30. |
| NC-SHUF | RV shuffled within page, 30 seeds: called as run-on verse <= 0.05 | Token-shuffled 0.000. Line-shuffled 0.033. |
| PC-CLOSED | RV with lines shuffled within page vs real RV: "diverges on >= 2 metrics" in >= 0.80 of 30 seeds | **1.00** |
| NC-SPLIT | Random halves of RV, 30 seeds: "diverges on >= 2 metrics" <= 0.05 | **0.00** |
| RV own-shuffle null (30 seeds) | — | CONT 0.507 vs 0.006 ± 0.024 (z +21.0). JOIN 0.113 vs -0.000 ± 0.002 (z +59.5). EDGE 0.277 vs -0.016 ± 0.005 (z +56.1). CAD 1.69 vs 1.06 ± 0.01 (z +53.6). |

### Reference rows (block mean ± sd; descriptive)

| corpus | CONT | JOIN | EDGE | CAD |
|---|---|---|---|---|
| **RV run-on verse (Old Norse, real)** | **0.507 ± 0.229** | **0.113 ± 0.056** | **0.277 ± 0.192** | **1.69 ± 0.14** |
| LV the same verse, lineated | 0.020 ± 0.134 | 0.000 ± 0.002 | 0.612 ± 0.318 | 1.66 ± 0.18 |
| PR Old Norse prose, same manuscripts | 0.457 ± 0.163 | 0.187 ± 0.081 | 0.331 ± 0.215 | 0.95 ± 0.10 |
| ABD Latin prose, Aberdeen Bestiary | 0.340 ± 0.127 | 0.155 ± 0.042 | 0.236 ± 0.154 | 1.00 ± 0.10 |
| Bede, poured onto the Voynich skeleton | 0.140 ± 0.179 | -0.000 ± 0.006 | -0.007 ± 0.020 | 0.92 ± 0.07 |
| Substitution-encrypted Bede (same skeleton) | 0.140 ± 0.179 | -0.000 ± 0.006 | -0.007 ± 0.020 | 0.92 ± 0.07 |
| Dante, own verse lines | 0.025 ± 0.059 | -0.000 ± 0.001 | 0.652 ± 0.143 | 0.89 ± 0.09 |
| Timm-style `gsc3` generator | 0.013 ± 0.115 | -0.001 ± 0.004 | 1.282 ± 0.282 | 1.12 ± 0.08 |
| Voynich, token-shuffled within page | 0.009 ± 0.077 | 0.002 ± 0.022 | -0.008 ± 0.056 | 1.08 ± 0.09 |
| **Voynich Currier A** (21 blocks) | **0.038** | **-0.004** | **0.940** | 1.20 |
| **Voynich Currier B** (32 blocks) | **-0.043** | **-0.001** | **2.042** | 1.12 |

Encrypted Bede is identical to Bede because all four metrics are invariant under a one-to-one relabelling of units.

### Voynich vs run-on verse

The z column is (Voynich mean - RV mean) / RV block sd. p comes from 10,000 block-label permutations, with Holm correction over 6 tests.

| stratum | metric | Voynich | RV | z | p_holm | own-shuffle null (mean ± sd, z, ratio) |
|---|---|---|---|---|---|---|
| A | CONT | 0.038 | 0.507 | -2.05 | 0.0006 | 0.009 ± 0.029, z +1.0 |
| A | JOIN | -0.004 | 0.113 | -2.10 | 0.0006 | 0.001 ± 0.005, z -1.0 |
| A | EDGE | 0.940 | 0.277 | +3.45 | 0.0006 | -0.023 ± 0.008, z +129, ratio -41 |
| B | CONT | -0.043 | 0.507 | -2.41 | 0.0006 | -0.001 ± 0.016, z -2.6 |
| B | JOIN | -0.001 | 0.113 | -2.06 | 0.0006 | 0.000 ± 0.003, z -0.5 |
| B | EDGE | 2.042 | 0.277 | +9.19 | 0.0006 | -0.015 ± 0.005, z +432, ratio -133 |

**Reading.** Real medieval run-on verse carries text across the line break:

- Coupling across the break is about 0.5 bits.
- About 11% of breaks rejoin into attested words, out of 34% that fall inside a word.
- Line edges are only mildly distinct.

Voynich shows none of the continuity:

- CONT and JOIN sit at its own shuffle null in both A and B. The null mean is 0, with no split-word signal.
- Its line edges are 3x (A) and 7x (B) more distinct than in run-on verse.

On these three metrics Voynich sits with the closed-line layouts (lineated verse, Dante, the Timm-style generator), not with run-on verse or run-on prose.

**The ±3 SD reading.** On CONT and JOIN, Voynich is only about 2 RV-block SD away from run-on verse. Every closed-line control is also about 2 SD away (LV -2.1, Dante -2.1, gsc3 -2.2). The verdict therefore rests on the preregistered permutation test of means, whose power on a planted closure (PC-CLOSED) is 1.00 and whose false-positive rate is 0.00 (NC-SPLIT). It does not rest on a 3 SD distance on those two metrics. EDGE alone exceeds 3 SD in both strata.

**CAD** is descriptive here. Voynich is at 1.20 (A) and 1.12 (B), above its own shuffle null (z +6.5, +10.2), but below the verse/prose threshold tau = 1.33 and far below run-on verse (1.69).

## Arm 2: real paragraph reset and real line-break coupling

### Controls

| leg | instrument | positive control | negative control | preregistered rule | Addendum A rule |
|---|---|---|---|---|---|
| PAR (R82) | `common82` PARDROP, LEX and ED1, 200 position-stratified permutations. Each block is a page bootstrap with 535 cross-paragraph pairs (Voynich's R82 count). | Real `<p>` boundaries: power **1.00** (30 blocks; max z ranges 2.61-5.53, mean 4.6) | Paragraph labels moved at random among contiguous line pairs | NC 3/30 = 0.10: **fail** | Threshold z >= 2.576 on either measure. NC **2/200 = 0.010**, PC 30/30: **pass** |
| BRK (R86 C1) | `common86.Engine` G / P / W, 200 within-page permutations. Each block has >= 500 real line breaks (Menota pool + ABD). | Real breaks: power **1.00**. W z mean +14.7 (min +10.8); G z mean +1.9. | Next-line word taken from a break on another page | NC 2/30 = 0.067: **fail** | Empirical p <= 0.005 on G or W. NC **0/200**, PC 30/30: **pass** |
| GAP (R86 C1b) | — | 5 real line-internal gaps (needs >= 30) | — | DEFERRED | DEFERRED |

In real Old Norse and Latin manuscripts, continuity across a line break shows up in word-pair attestation (W ratio 2.10 ± 0.14 over blocks), not in boundary glyphs. G's ratio is 1.09 ± 0.06, because in these languages the last letter of a word barely predicts the first letter of the next.

### Voynich (interpreted only under Addendum A)

| leg | Voynich | real-manuscript blocks | label |
|---|---|---|---|
| PAR | 535 cross-paragraph pairs. PARDROP z: LEX +0.22, ED1 -1.14. Within/across excess ratio: LEX 1.02, ED1 0.95. Voynich couples across paragraph breaks (ED1 across z +5.0) as strongly as within paragraphs (+12.0, more pairs). | Ratio LEX 1.64 ± 0.16 (min 1.30), ED1 1.66 ± 0.26 (min 1.20). Voynich LEX z -3.8, ED1 z -2.7. | **PAR_NO_RESET_CERTIFIED** |
| BRK | 3,283 breaks. G 0.0641 vs null 0.0646 ± 0.0051 (z -0.08, ratio 0.99, p 0.52). W 0.068 vs 0.070 ± 0.004 (z -0.64, ratio 0.97, p 0.74). Within-line junctions: G ratio 12.8 (z +213), W ratio 1.38 (z +39). | W z min +10.8, W ratio 2.10 ± 0.14 | **C1_CLOSURE_CERTIFIED_VS_REAL** |

**Reading.** At Voynich's own sample sizes, the R82 detector registers the paragraph reset of real medieval manuscripts. Within-paragraph line coupling is 1.20-2.39x the cross-paragraph coupling in every one of the 30 real blocks (LEX 1.30-2.09, ED1 1.20-2.39). Voynich has no reset (1.02 and 0.95), so R82's "no reset" is now a powered statement against authentic manuscripts. R106 T1 had left it descriptive.

The same holds for line breaks. Real manuscripts carry their word-pair coupling across the line (W z >= +10.8 in every block). Voynich's line breaks carry no coupling (z -0.08 and -0.64), while its within-line junctions are strongly coupled. C1 therefore holds against real line-preserving manuscripts, not only against texts poured onto the Voynich skeleton.

## Addenda

- **Addendum A (PR #591, before Voynich).**
  - (A1) The preregistered CONT ratio was ill-conditioned. Its denominator was 0.016 bits in Old Norse, giving CONT = -14.6 on the first block. CONT was redefined as the coupling excess in bits under a space-blind unit bigram, and the old ratio is kept as `CONT_ratio_prereg`. No gate, threshold or seed changed. All Arm 1 gates then passed.
  - (A2) The Arm 2 NC gates had been set at the detectors' own nominal false-positive level: about 0.05 by construction, judged at <= 0.05 from 30 draws. That gate is passed about half the time by a correctly calibrated detector. The preregistered Arm 2 verdict therefore stays INSTRUMENT_BLIND. The recalibrated rule (alpha 0.005 per measure, 200 fresh NC draws) is reported next to it, never in its place.

## What this rules out (narrowly)

- **Arm 1.** Voynich lines are not run-on verse copied across manuscript lines the way medieval scribes copied Old Norse verse: text continuing across the line break, words split at line ends, mildly distinct line edges. They are not run-on prose of that kind either (PR, ABD). This closes R106 T3's blind spot for this real layout. R80 had missed verse poured across lines, and the run-on layout itself leaves a signal (CONT, JOIN) that Voynich lacks.
- **Not ruled out:** verse whose verse lines are the written lines (R80's domain, with lineated layouts behaving like Voynich on CONT/JOIN); verse composed line by line with closed lines; verse poured onto lines without splitting words and with a line-start rule. None of these is run-on in DR-05's sense.
- **Arm 2 (Addendum A).** Voynich's lack of a paragraph reset (R82) and its line-break closure (C1) are certified against real paragraph and line structure in authentic medieval manuscripts, at Voynich's sample sizes. Drawing-gap closure (C1b) is not tested here.

## Limits

- **Language coverage.** All verse controls are Old Norse (eddic and skaldic), and the second prose control is a single Latin manuscript. Old English, Latin hymns and Romance run-on verse remain untested, along with Burns's spacing cue. CAD (alliteration-sensitive) suits Germanic alliterative verse and may not detect non-alliterative run-on verse.
- **Power.** PC-RUNON-VERSE power is 0.8125, just over the 0.80 gate (13/16 EVAL blocks).
- **The ±3 SD criterion.** It is not met on CONT/JOIN (z ≈ -2) for Voynich or for any closed-line control. The verdict uses the permutation test.
- **What the data mean.** Menota's diplomatic level expands abbreviations (`<ex>`). Lines are as encoded by the editors. Paragraphs are the edition's `<p>`, which mostly follow manuscript initials. The Aberdeen transcription is normalised.
- **Arm 2 status.** Arm 2's certified labels depend on Addendum A's recalibration made after the controls-only run. The preregistered rule gives INSTRUMENT_BLIND.
- **Gap leg.** It is deferred. Its data gate is >= 100 line-internal blank-space or picture-interruption junctions in a line-preserving real transcription.
- **Shared transliteration.** Voynich numbers use one transliteration (ZL, corpus 10b).

## Not done

- The Old English, breviary-hymn, *per cola et commata* and inter-word-spacing arms (no data).
- The gap leg (5 real gaps).
- An Aberdeen illustration-gap analysis (the transcription does not mark pictures).
