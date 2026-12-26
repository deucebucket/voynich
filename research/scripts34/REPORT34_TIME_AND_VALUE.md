> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

Refs #170 #181 #188. Prereg: `scripts34/PREREG34_TIME_AND_VALUE.md` (PR #200).

The report file write was refused in the agent session, so the full report is below, in this PR body.

# Round 34: 4/o as time pieces, gallows and bench as values

## Verdict
**H-log: not supported.** Only one informative prediction (P2) passes on Voynich. The rule is ≥ 3 passes for supported and ≤ 1 for not supported. No value is assigned to any glyph.

| | Positive sim log | Bede / Italian / Timm | Informative | Voynich |
|---|---|---|---|---|
| P1 value signs combine like digits | pass | fail / fail / fail | yes | **fail**: corrected NMI 0.184 (below the language 5th percentile, 0.511), but well above the shuffle (p 0.0002) |
| P2 values change between entries | pass | fail / fail / fail | yes | **pass**: A p 0.001, B p 0.001; D about 0.01 against 0.09 in the sim |
| P3 qo-words one per line | pass | fail / fail / fail | yes | **fail**: VMR above the shuffle, A p 0.64, B p 0.995 |
| P4 qo-follower cycles | pass | **pass / pass / pass** | **no** | not counted |

Exploratory, outside the verdict:
- **P5, moon phase:** no periodicity at periods 6-40 under a 3-line block null; the planted moon piece is found at period 29.
  - Stars pages (B) have longer e-runs: 1.43 against 1.28, p 0.001. This is confounded with section and scribe.
  - Zodiac labels do not differ from other labels.
- **P6, Jupiter/weekday:** no period-7 peak (z −1.9); the planted week is found at z +62. The exclusivity and transition parts are uninformative (Timm passes them).
  - The qo share of 14.8% being close to 1/7 is context only.

## The owner's words (verbatim)
> [project hypothesis, see Research Questions in the ledger]

## Method
**Corpora:**
- corpus 10b `voynich_running` (Currier A 11,336 tokens, B 23,184)
- the positive-control log on the same skeleton
- the Timm fake (seed 34)
- Bede and Italian prose, pseudo segmentation; their A/B cells are 32.8% / 67.2% of pages

**Sim log, one entry per line:**
- time marker: qo + 7-day piece + moon e-run (1-3 glyphs, 29.53-entry cosine) + y
- 1-3 Cistercian-style value tokens: a quadrant gallows (k/t/p/f) + the digit's stroke marks (o/a/i/l/r); all tokens in an entry share its magnitude
- items drawn from a 400-word Zipf vocabulary
- fast hand: qo→o 10%, time marker missing 5%, bench form 15%, stroke drop 3%

**Roles:**
- value signs: k t p f tch pch fch ch sh cth ckh cph cfh dch sch
- time marker: qo-initial words (o-initial reported alongside)
- language controls: rank-matched letters; for Bede k→n, ch→o, sh→l, ..., and time markers i (Bede) and a (Italian)

**Statistics (1,000 permutations each):**
- P1: NMI(sign; rest of word)/H(sign) on 2,000-word subsamples, against a sign shuffle and 200 random letter sets per language
- P2: P(same class, same line, different words) − P(same class, adjacent lines), against a within-page word shuffle
- P3: VMR of qo-words per line, against a within-page shuffle
- P4: MI of consecutive qo-followers within section, against a within-section shuffle

## P1
| corpus | cell | NMI | shuffle | corrected | p | result |
|---|---|---|---|---|---|---|
| sim | A / B / all | .025/.016/.016 | .020/.014/.014 | .004/.001/.002 | .089/.286/.271 | pass |
| bede | A / B / all | .994/.993/.994 | .609/.571/.594 | .384/.423/.400 | .0002 | fail |
| italian | A / B / all | .923/.915/.915 | .366/.348/.359 | .557/.566/.556 | .0002 | fail |
| timm | A / B / all | .819/.790/.791 | .706/.729/.745 | .113/.061/.046 | .0002 | fail |
| **voynich** | A / B / all | .443/.529/.513 | .309/.299/.328 | .134/.230/.184 | .0002 | **fail** |

The reference arm alone is not specific: Bede (0.400) is also below the Italian 5th percentile. The shuffle arm carries P1.

## P2
| corpus | A: D, z, p | B: D, z, p | result |
|---|---|---|---|
| sim | +.088, +16.1, .001 | +.087, +19.7, .001 | pass |
| bede | −.004, −2.1, .985 | −.001, −0.8, .795 | fail |
| italian | −.004, −1.5, .935 | −.002, −1.3, .910 | fail |
| timm | −.000, −0.7, .745 | −.000, +0.5, .324 | fail |
| **voynich** | +.012, +4.9, .001 | +.009, +5.6, .001 | **pass** |

Robustness check, exploratory:
- Without paragraph-initial lines: A p 0.016, B p 0.003.
- Without line-edge words: A p 0.001, B p 0.001.
- The controls stay null in both.

## P3 (qo; o-initial in brackets)
| corpus | A: VMR / shuffle, p | B: VMR / shuffle, p | result |
|---|---|---|---|
| sim | .141/.896, .001 | .159/.940, .001 | pass |
| bede | .981/.997, .352 | .974/1.039, .006 | fail |
| italian | .967/1.033, .029 | 1.005/1.031, .135 | fail |
| timm | 2.855/2.698, .992 | 1.846/1.346, 1.000 | fail |
| **voynich** | 1.183/1.171, .637 (o: .992) | 1.159/1.095, .995 (o: 1.000) | **fail** |

## P4 (all)
| corpus | MI / shuffle, p |
|---|---|
| sim | 2.067/.007, .001 |
| bede | .052/.041, .004 |
| italian | .069/.056, .004 |
| timm | .752/.099, .001 |
| voynich | .109/.066, .001 (A .002, B .001) |

The negative controls pass, so P4 is uninformative.

## P5 (exploratory): crescent runs as moon phase
The series are crescent fraction and mean e-run length, per line and per paragraph, along the text within sections. The statistics are ACF at lags 1-40 and periodogram power at periods 2-40, with a max-statistic correction and Bonferroni × 8.

The plain within-section shuffle let the Timm fake "detect" through drift, so a 3-line block null was added (Deviation 4). The table gives the minimum corrected spectrum p under the block null, in the "all" cell:

| corpus | line frac | line e-run | par frac | par e-run |
|---|---|---|---|---|
| sim with moon | .001 @29 | .001 @29 | .002 @9 | .030 @9 |
| sim without moon | .056 | .370 | .977 | .239 |
| bede | .808 | .625 | .505 | .758 |
| italian | .077 | .476 | .940 | .411 |
| timm | .940 | .124 | .017 | .037 |
| **voynich** | .966 | .671 | .086 | .354 |

Voynich by cell: A .458/.247/.015/.757, B .544/.539/.641/.213. None survives × 8.

Lag-1 order is strong in Voynich (+0.35) but stronger in Timm (+0.56), so it is uninformative.

**b1, sky sections against the rest (page-label permutation):**
- The sim with the moon piece only on sky pages detects it (B: e-run 1.28 against 1.00, p 0.001).
- Bede, Italian and Timm do not.
- Voynich B: e-run **1.43 against 1.28, p 0.001**, while the crescent fraction does not differ (0.244 against 0.231, p 0.31).
- Voynich A has only 2 sky pages (p 0.55).

**b2, zodiac labels against other labels:** e-run 1.41 against 1.38 (p 0.59), crescent fraction 0.219 against 0.188 (p 0.30).

**b3, zodiac label order:** adjacent labels are alike (lags 2 and 5 under a plain shuffle), but under the block null there is nothing at lags 6-15 (p 0.42). There is no control text for b3.

## P6 (exploratory): weekday or Jupiter markers
Candidate openers are qo o ch sh d y s e; the language controls use the rank-matched letters. Line level is shown.

| corpus | E real/shuffle, p | T MI/shuffle, p | peak7 z, p | first-marker shares |
|---|---|---|---|---|
| sim with 7 planted weekday initials | 0.000, .001 | 2.49/.007, .001 | +62.0, .001 | each 0.14 |
| sim without weekday markers | 1.159, 1.0 | .003/.004, .80 | −0.1, .51 | qo .85 |
| bede | 1.031, 1.0 | .005/.006, .88 | +0.4, .36 | e .20 a .17 i .15 s .14 p .14 u .12 m .08 |
| italian | 1.035, 1.0 | .005/.008, .95 | +0.2, .43 | c .22 d .17 a .16 e .14 s .13 l .10 n .08 |
| timm | 0.832, .001 | .162/.010, .001 | −1.5, .94 | .11-.14 each |
| **voynich** | 0.956, .001 | .041/.011, .001 | **−1.9, .97** | o .21 qo .18 y .16 d .14 sh .12 s .10 ch .09 e .00 |

Voynich A/B peak7: −1.6 / −1.3.

- **peak7 is informative**, and Voynich has no period-7 structure.
- **E and T are uninformative**, because Timm passes them.
- qo is 14.8% of tokens, close to 1/7 = 14.3%; this is context, not evidence.

## Deviations (all 2026-11-21)
1. **P1, "below shuffle expectation":** taken as "not significantly above the shuffle (p ≥ 0.05)". The language distribution uses random letter sets of the matched size, and each language is compared only with the other. P1 is judged on "all".
2. **"Same slot" for languages:** frequency-rank matching. Languages have no sections, so for them the whole text counts as one section.
3. **P5 added** on the project owner's request (quoted above). It is exploratory.
4. **P5 block-shuffle null** added after Timm passed the plain shuffle through drift.
5. **P6 added** on the project owner's question (quoted above). It is exploratory. peak7 was added after Timm passed lag-7 agreement through drift.
6. **Language A/B cells** are matched page shares.

## Limits
- The simulator embodies H-log, so its pass shows power, not what a real log must look like. A log whose entries wrap lines, or that writes several entries per line, would weaken P2 and P3.
- P2 is small and partly due to the paragraph-first-line gallows effect. It shows line coherence, which any line-level habit predicts.
- P4 has no drift-robust null in the prereg, so it stays uninformative.
- P5 and P6 are exploratory and run many tests. The b1 result is confounded with section and scribe.
- The results depend on the 10b tokenisation.
- No glyph is given a value, time or meaning.

## Files
- `scripts34/common34.py`
- `scripts34/341_p1p4.py` → `results34/p1p4.json`
- `scripts34/342_p5_moon.py` → `results34/p5_moon.json`
- `scripts34/343_verdict.py` → `results34/verdict.json`
- `scripts34/345_p6_weekday.py` → `results34/p6_weekday.json`
- `scripts34/344_figure.py` → `results34/round34.png`
- README status row and CHANGELOG entry

🤖 Generated with [Claude Code](https://claude.com/claude-code)

[removed]

