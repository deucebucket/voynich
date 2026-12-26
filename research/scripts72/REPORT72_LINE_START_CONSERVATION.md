# Round 72: conservation at the line start, prefix operation vs line-start vocabulary (#289)

Preregistration: `scripts72/PREREG72_LINE_START_CONSERVATION.md` (PR #307, merged before any round-72 statistic was computed on the Voynich text). Code: `scripts72/721_conservation.py` (library, Voynich), `722_controls.py`, `723_verdict.py`. Outputs: `results72/` (`voynich.json`, `controls.json`, `verdict.json`, `tables.md`, logs). Refs #289 (review proposal 2, `review/REVIEW_37_68.md` section 5 test 2; `review/parts/PART_B_*.md` T1). Falsification attempt on round 51 headline 1.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

1. **Round 51 headline 1 is falsified as stated: line-initial words are not an added prefix on ordinary mid-line words.** If a unit were added to the word that would have stood there anyway, the bare stems lost at the line start would reappear one-for-one as prefixed forms. They do not. On the EVAL quires (primary, 1,608 lines) the conservation statistic C is G 363.9 against 29.4 ± 9.0 under an own shuffle with the same fitted prefix operation (z +37.0, empirical p 0.005 = the minimum with 200 seeds, Holm-significant). It fails the same way on the full corpus (z +72.8), on FIT (z +44.7), in every stratum (Currier A +23.5, Currier B +65.6, hands 1/2/3 +24.0/+33.5/+42.2, Holm over 20 all < 1e-9), and with a data-defined prefix set (d dch s t tch y: z +20.8).
2. **The prefixed forms are not ordinary words with a unit in front.** The stems under s/d/t/o/sh at the line start do not follow the mid-line word distribution (S z +28.4 EVAL, +74.9 full). The excess mass sits on a few stems: KL from the excess stems to the mid-line stems is 3.4 bits (EVAL), 2.8 (full). Families (full corpus, observed / operation-corrected expectation): aiin 1.90, ain 2.91, air 2.76, ar 1.32; edy-family 0.16 (shedy and kin almost absent at the line start: 7 against 43), l 0.48 (ol), r 0.61, kedy 0.06, chedy 0.11, chol 0.36, chey 0.16. Only qok- words, qol and the ar family come close to 1.
3. **The prefix is chosen by the stem** (P z +22.6 EVAL, +44.5 full). aiin, ain, air take d and s; l, r, kaiin, keey, kain take o; ar takes s, d and t. MI(prefix; stem) at the line start is 0.69 bits after permutation adjustment (n 224, EVAL), against 1.29 for the same words mid-line. Bare-stem depletion is uneven too (B z +25.6): ch- words (chedy, chol, chey, chy, cheey, chckhy) are missing at the line start without any prefixed partner, while qok- words are present at their mid-line rate.
4. **o and sh do not act as added units at all.** Fitted from the first-unit margin, r_o = r_sh = 0 in every scored set: o- and sh-initial words are no more common at the line start than the non-prefixed share implies. The line-start shift is carried by s (0.098), d (0.051 EVAL, 0.085 full) and t (0.029-0.036).
5. **The preregistered three-way class (prefix / mixed / vocabulary) is inconclusive.** The vocabulary control LEX-real passed the significance half of its gate (C Holm-significant in 26 of 30 seeds at EVAL, 30 of 30 full) but failed the effect-size half: median rho 0.08 against the required 0.5. Under the prereg rule the class is then not a verdict. Voynich's rho (1.13 EVAL, 0.80 full, 0.43 FIT) is far beyond both the ADD control (0.00) and LEX-real (0.08) (exploratory placement, deviation D1). The departure from conservation is about six times that of a 24-word line-start lexicon at the same line-start rate (phi_ex 0.130 vs 0.021).
6. **Natural line starts do not conserve either, so "non-conserving" is not evidence for a codebook.** Texts with their own line breaks have no prefix shift (R about 0) but depart from conservation at a size close to Voynich's: phi_ex 0.10 (German Herbarium 1485), 0.13 (Della Pittura), 0.12 (Pliny edition), against Voynich 0.13-0.15. In those texts the departure is in the bare words (B z +12 to +31; S +1.6 and +2.1 for Herbarium and Pittura). Voynich differs in the prefix-specific part (S z +28 to +75). What is shown: the line-start forms are a selected set of prefix + stem combinations, not a free operation on ordinary words. Whether that set is a vocabulary, a line-start spelling of a few common words, or a layout effect is not decided here.

Corrected wording for round 51 headline 1: "Line-initial enriched types are s/d/t + a few common stems (aiin, ain, air, ar) and o + l/r/k-words. They do not conserve stem token mass: the prefixed forms are not ordinary mid-line words with a unit added, and the prefix depends on the stem."

## Controls (run and checked before any Voynich number)

Calibration on Voynich FIT: R = 0.236; r_s 0.097, r_d 0.113, r_t 0.042, r_o 0, r_sh 0. LEX pool: 140 real P-initial FIT types with mid count >= 5; LEX-freq: 946 types.

EVAL scope, 30 seeds, each seed against its own 30-seed null:

| control | median R | median z C / B / S / P | C Holm-sig | any test Holm-sig | median rho | gate |
|---|---|---|---|---|---|---|
| ADD (added prefix, FIT rates) | 0.254 | +0.1 / +0.1 / -0.1 / +0.1 | 1/30 | 5/30 | 0.00 | **pass** |
| SIGN (round 51, p t s d y at 0.5) | 0.502 | +0.1 / +0.1 / -0.0 / +0.3 | 1/30 | 5/30 | 0.00 | reported |
| LEX-real (24 real P-initial types) | 0.233 | +5.2 / -0.0 / +13.5 / +10.2 | 26/30 | 30/30 | 0.08 | **fail** (rho half; C half passes) |
| LEX-freq (all P-initial types at their rates) | 0.223 | +4.6 / -0.4 / +12.8 / +4.5 | 29/30 | 30/30 | 0.09 | power reported |
| shuffled Voynich | 0.004 | -0.0 / -0.3 / -0.5 / -0.8 | 0/30 | 3/30 | 0.00 | **pass** (E z >= 3 in 1/30) |

Full scope: ADD C Holm-sig 3/30, SIGN 1/30, LEX-real 30/30 (median C z +30.0), LEX-freq 30/30 (+12.2), shuffled 1/30. ADD's recovered R (0.254 EVAL, 0.250 full) is within 0.03 of the injected 0.236 (the shuffled base carries real line-start words into line-start positions at their page rate).

Single corpora (own 30-seed null; Bede and Dante carry pseudo pages, so full scope only, D2):

| corpus | N lines | R | E z | z C / B / S / P | min Holm p | phi_ex | class |
|---|---|---|---|---|---|---|---|
| Latin Bede (skeleton) | 3,337 | 0.002 | -0.2 | -1.7 / -1.6 / -1.6 / -2.1 | 1.00 | - | no line-start operation |
| Italian Dante (skeleton) | 3,337 | 0.009 | +1.0 | -0.7 / -0.7 / -0.5 / -1.4 | 1.00 | - | no line-start operation |
| Timm fake, EVAL | 1,613 | 0.014 | +0.5 | +0.2 / +0.5 / +0.6 / +0.2 | 1.00 | - | no line-start operation |
| Timm fake, full | 3,311 | 0.017 | +0.6 | +0.9 / +0.1 / +1.7 / +0.4 | 0.19 | - | no line-start operation |
| Herbarium 1485 (real lines, reference) | 1,615 | -0.014 | -0.7 | +24.0 / +12.0 / +1.6 / -0.7 | <1e-9 | 0.101 | departure without operation |
| Della Pittura (reference) | 1,990 | 0.011 | +1.0 | +36.4 / +30.6 / +2.1 / -0.2 | <1e-9 | 0.134 | departure without operation |
| Pliny edition (reference) | 56,736 | 0.022 | +10.0 | +525 / +542 / +96 / +3.8 | <1e-9 | 0.115 | (rho 5.3) |

Reading: the conservation test is specific (an added prefix is flagged in 1/30 seeds) and sensitive (a real-word lexicon is flagged in 26/30 at EVAL size, 30/30 full). Negatives without line structure are null on every test. The rho scale was miscalibrated in the prereg: a vocabulary that replaces random words spreads its deficit thinly over every family, so phi stays small (0.02) while C is highly significant. Natural line-broken texts show that real line starts are not conserving.

## Voynich

Null: own within-page shuffle with the prefix operation at the scored set's fitted rates (conservation true by construction), 200 seeds (72000-72199). Gaussian p below 1e-9 is written < 1e-9; empirical p with 200 seeds cannot go below 0.005 and is 0.005 for every C, B, S, P test below.

| scored set | lines | stems | R | E z | C z | B z | S z | P z | phi_ex | rho [±2 sd] |
|---|---|---|---|---|---|---|---|---|---|---|
| **EVAL (primary)** | 1,608 | 30 | 0.114 | +4.9 | **+37.0** | +25.6 | +28.4 | +22.6 | 0.130 | 1.13 [1.01, 1.25] |
| full | 3,305 | 40 | 0.182 | +11.6 | +72.8 | +62.6 | +74.9 | +44.5 | 0.145 | 0.80 [0.74, 0.86] |
| FIT | 1,697 | 25 | 0.236 | +11.0 | +44.7 | +50.9 | +64.2 | +34.2 | 0.101 | 0.43 [0.38, 0.48] |
| EVAL, PFX_data (d dch s t tch y) | 1,608 | 23 | 0.373 | +26.0 | +20.8 | +19.4 | +42.2 | +26.8 | 0.053 | 0.14 [0.11, 0.17] |
| Currier A | 1,277 | 14 | 0.180 | +8.3 | +23.5 | +29.8 | +8.4 | +7.6 | 0.077 | 0.43 |
| Currier B | 1,970 | 34 | 0.183 | +8.5 | +65.6 | +55.6 | +78.7 | +42.8 | 0.153 | 0.84 |
| hand 1 | 1,204 | 14 | 0.180 | +7.9 | +24.0 | +27.7 | +7.3 | +6.0 | 0.081 | 0.45 |
| hand 2 | 1,044 | 22 | 0.040 | +1.3 | +33.5 | +26.1 | +35.2 | +25.3 | 0.129 | 3.19 |
| hand 3 | 887 | 14 | 0.328 | +11.3 | +42.2 | +28.7 | +74.3 | +33.0 | 0.105 | 0.32 |

Every C, B, S, P test is Holm-significant in every scored set (strata: Holm over 20, largest adjusted p 1e-9, hand 1 P). EVAL, full and FIT agree that conservation fails; the (inconclusive) rho class is "vocabulary" on EVAL and full and "mixed" on FIT. Currier B and hands 2/3 carry most of the S and P excess; Currier A / hand 1 depart mainly in bare-word depletion (B) with a weaker prefix-specific part (S +7 to +8). Hand 2 has almost no first-unit shift (R 0.04) yet a large departure. With the data-defined prefix set (adds y, dch, tch; drops o, sh) conservation still fails (C z +20.8) and the rho falls to 0.14.

### Per-stem families, Voynich full corpus (R = 0.182, N = 3,305)

E_fam = N [m(F) - R m(PX)] (operation-corrected); naive = N m(F) (the review's exploratory expectation).

| stem | bare O / E | prefixed O / E | family O / E | ratio | naive E | by prefix s/d/t/o/sh |
|---|---|---|---|---|---|---|
| aiin | 0 / 43.5 | 233 / 79.3 | 233 / 122.9 | 1.90 | 138.3 | 54/155/12/10/2 |
| l | 3 / 17.5 | 33 / 57.2 | 36 / 74.7 | 0.48 | 86.5 | 0/1/0/32/0 |
| ar | 2 / 31.6 | 86 / 35.0 | 88 / 66.6 | 1.32 | 72.8 | 30/36/13/4/3 |
| chedy | 6 / 51.5 | 1 / 12.3 | 7 / 63.8 | 0.11 | 64.0 | 0/0/0/1/0 |
| r | 1 / 14.0 | 31 / 38.1 | 32 / 52.2 | 0.61 | 60.0 | 0/0/0/31/0 |
| y | 62 / 17.8 | 8 / 32.3 | 70 / 50.1 | 1.40 | 56.4 | 1/2/0/2/3 |
| edy | 0 / 0.0 | 7 / 43.3 | 7 / 43.3 | 0.16 | 52.9 | 0/0/0/0/7 |
| chol | 16 / 42.8 | 3 / 9.6 | 19 / 52.4 | 0.36 | 52.4 | 0/0/0/3/0 |
| al | 1 / 19.7 | 18 / 27.3 | 19 / 47.0 | 0.40 | 52.1 | 10/5/2/1/0 |
| chey | 5 / 35.4 | 2 / 8.4 | 7 / 43.8 | 0.16 | 43.9 | 0/0/0/2/0 |
| ain | 0 / 11.0 | 95 / 21.7 | 95 / 32.7 | 2.91 | 36.9 | 34/47/2/7/5 |
| qokeedy | 29 / 29.2 | 0 / 6.5 | 29 / 35.7 | 0.81 | 35.7 | - |
| kaiin | 0 / 8.1 | 16 / 22.5 | 16 / 30.6 | 0.52 | 35.2 | 1/0/0/15/0 |
| qokeey | 30 / 28.3 | 0 / 6.3 | 30 / 34.6 | 0.87 | 34.6 | - |
| qokain | 25 / 27.1 | 1 / 6.1 | 26 / 33.2 | 0.78 | 33.2 | 0/0/0/1/0 |
| qokaiin | 29 / 24.4 | 0 / 5.4 | 29 / 29.8 | 0.97 | 29.8 | - |
| air | 0 / 5.9 | 42 / 9.3 | 42 / 15.2 | 2.76 | 17.0 | 12/25/4/1/0 |
| kedy | 1 / 4.7 | 0 / 12.4 | 1 / 17.1 | 0.06 | 19.6 | - |
| remainder | | | 2,382 / 2,037.1 | 1.17 | | |

All 40 stems (full) and 30 (EVAL) are in `results72/tables.md`. The review's exploratory spread (ar 97 vs 97 on its own line definition, aiin 253 vs 166, chedy 21 vs 81) is reproduced in direction. With the operation correction the expected family totals drop by R m(PX), which makes the aiin/ain/air excess larger, not smaller.

## Deviations (2026-11-21)

- **D1. LEX-real failed the rho half of its gate, so the rho class is not a verdict.** By the prereg rule the three-way class is "inconclusive". Placing Voynich's rho and phi_ex against the control distributions (ADD 0.00, LEX-real 0.08 / 0.021, real-line prose phi_ex 0.10-0.13) is post hoc and labelled exploratory. The conservation significance test passed both of its calibration gates (ADD 1/30 false flags; LEX-real 26/30 detected at EVAL, 30/30 full), and verdicts 1-4 rest on it.
- **D2. Bede and Dante were scored on the full corpus only.** `common51.control` lays them on pseudo pages (ps001...) with no quire, so the EVAL filter is empty. Timm uses the Voynich pages and was scored on both.
- **D3. The per-stem null sd of the family ratio was not computed.** The tables give O and E; Poisson sd sqrt(E) gives the scale (for E about 100, about 0.10 on the ratio, close to the review's 0.08).
- **D4.** The controls run stopped twice on bookkeeping errors before producing output (module name not picklable; empty EVAL set for pseudo-page corpora). Neither touched a statistic. The final run is `results72/controls.log`.

## Limits

- One transliteration (ZL, corpus 10b), one line definition (round 51 eligible lines; paragraph-first lines excluded).
- The operation model is the simplest one: one optional unit drawn independently of the word. A scribe who adds a prefix only to some word classes, or who rewrites the first unit instead of adding one, is not in the model. Such a rule is stem-dependent by definition, which is what S and P measure. This round shows the selection, not which rule produced it.
- Natural line breaks (word wrap, hyphen fragments, edition layout) also break conservation (verdict 6). The ch- word avoidance and part of the bare depletion may be layout effects of that kind, or tied to the first-glyph alternation (K44). The prefix-specific evidence (S, P) is the part the natural texts do not show.
- Families are restricted to stems whose first unit is not a prefix unit, so o+ and sh+ forms of stems that themselves begin with o or sh are not tested, and the remainder category holds most line-start tokens (2,382 of 3,305 full).
- The rho scale is not calibrated (D1). Size statements use phi_ex and the per-stem tables.

## No meanings

Nothing here assigns a sound, sense or function to s, d, t, o, sh or to any stem.
