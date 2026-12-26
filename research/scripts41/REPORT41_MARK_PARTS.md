> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 41: census of parts in dated merchants' marks (issues #181, #183)

Preregistration: `scripts41/PREREG41_MARK_PARTS.md` (merged first, PR #217). Scripts `scripts41/410_sheets.py`, `411_pass2_sheets.py`, `412_parts_census.py`, `413_voynich_compare.py`. Labels `results41/labels.json` (from `labels_pass1.txt`, `labels_pass2.txt`), numbers `results41/census.json`, `results41/voynich_compare.json`. No meaning is assigned to any mark or any Voynich glyph.

## Verdict

1. **Flag + orb on one staff is not a coupling in this sample.** Among the 241 Hudd marks dated before 1450, 10 carry a sign-of-four and 115 carry an orb; 5 carry both (2.1% of marks, 3.1% of the 162 single-staff marks). The permutation null expects 5.8 ± 1.5 on single-staff marks (z -0.54, odds ratio 0.71, 95% interval 0.18 to 2.84, Fisher p 0.74). In the 150-mark later sample it is lower than chance, not higher (1 joint, null 3.6, odds ratio 0.27, Fisher p 0.105). Pooled single-staff marks: 6 joint against 10.6 expected, Fisher p 0.050, permutation p 0.069, which is one of nine looks and is not claimed. **Limit:** the preregistered positive control (orb copied from the flag in 30% of marks) was not detected (z 0.99, p 0.44), because only 23 marks carry a flag. A power sweep says the test finds a planted coupling only when about 75% of flag marks are given an orb (89% power; at 50% the power is 20%). So this excludes a strong coupling, not a moderate one.
2. **Rulership: untestable as written, and the crude proxy finds nothing.** I labelled zero marks with a standard zodiac sign, so the preregistered test has no marks that carry both a zodiac and a planet label ("too sparse to test": 0 of 241, 0 of 150). An exploratory post-hoc proxy (rules below) gives 0 ruling-pair marks against an expectation of 0.08 pre-1450 (null sd 0.28) and 0 later. The project owner's own case, Hudd 211, is a single labelled mark: I see one curved crossbar (the arc on top), a sign-of-four, a straight bar and an orb on the staff; his reading needs two curved crossbars (Pisces) and I cannot confirm them by eye. One mark is not a test.
3. **Position grammar.** Most part positions are loose; a few are strong. Orbs and loops sit at the foot of the staff more than chance pre-1450 (plain orb 26 of 44 at the foot, z 5.3; loops 18 of 32, z 4.0). The sign-of-four sits at the top (8 of 10 pre-1450, 11 of 13 later; z 4.0 and 5.1), mostly with its flag on the left (7 of 10 pre-1450), and in all 6 marks that have both a flag and an orb the flag is above the orb. Crossbars are spread over the staff pre-1450 (z -0.2) and gather in the upper third only in later marks (z 4.6). Streamers sit upper-right (73 of 79 on the right). Cross-on-top, two-legged base and foot hook are placed by definition, so their concentration is not a result.
4. **Voynich counterparts, descriptive only.** Same stroke type at a similar relative height: the two-legged foot of marks against the k/t two-leg stem (k and t are 89% of gallows letters), the hooked crossbar of marks (mid to upper, 5 of 12 on the left) against the p/f left hook (relative height 0.44, left side), and the top placement of the sign-of-four against the q "4" head only in vertical order (in the Voynich the 4 and the o are adjacent letters, `qo` is 97.5% of q). Not similar: loops on top of gallows stems (Voynich at about 0.75 of the glyph height) against mark loops, which are at the foot (1 of 32 at the top pre-1450); marks have orbs at the foot and gallows have none; marks' crossbars cross the staff centred, the gallows' left bar is one-sided. Most mark parts (streamers, shields, initials, crosses, hearts, stars, pictorial figures) have no Voynich counterpart. This neither supports nor rules out the idea that gallows are cursive staff marks.
5. **Own consistency:** mean Cohen's kappa 0.95 over 23 features (those with at least 3 positives in either pass), 59 marks (15%) relabelled. This is an **upper bound**: pass 2 was done in the same session with the pass-1 file unopened but not forgotten, and nearly every feature was reproduced. The weak items are the ones that matter: sign-of-four kappa 0.49 (3 positives in pass 1, 1 in pass 2: Hudd 313 was read as a four in pass 1 and as a P with a straight stroke in pass 2), planet flags 0.79. Exact token agreement (part plus position) 94%.

## What was done

- Sample: Group A = all 241 Hudd marks flagged pre-1450 (`pre1450 == True`, deed or seal date, Bristol); Group B = 150 random of the 193 flagged later (seed 41); the 54 undated marks were excluded. Sheets of 20 marks were viewed and every mark was labelled by eye with the preregistered vocabulary (staff, crossbars straight/curved/hooked, four, streamers, orbs of four kinds, cross on top, shield, initials, loops, two-legged base, zodiac and planet flags) and, for parts on a staff, a height (T top, U upper, M middle, F foot) and side (L, C, R).
- Rziha masons' marks were not labelled (169 flagged pre-1450 `yes`, 917 unverified, one labeller). They contribute nothing here.
- Deviations from the preregistered vocabulary, made while labelling sheet 0, before any statistic: added `pict` (pictorial or seal-field figure: lamb, stag, ship, building, bird), `cres` (crescent) and `xf` (free cross not ending a staff). Initials carry the letters in the label file but no position. The planet flag `P_moon` was applied to the crescents of seals, `P_jupiter` to every sign-of-four, `P_venus` once (Hudd 30), `P_sun` to Hudd 97 and 403. No zodiac flag was assigned at all. The `four` definition was strict: a staff, an angled stroke and a bar that make a 4; flags with chevrons are `streamer`.
- Test (a) counts marks. The permutation null shuffles the orb column over the marks in the stratum (10,000 shuffles), bootstrap 2,000 for the interval. Test (c) concentration compares each part's modal-height share with 2,000 draws from the pooled height distribution; parts with fewer than 8 positioned tokens are not tested.
- The proxy for (b) was written after the labels existed, so it is exploratory: Pisces = two or more curved bars; Taurus = an orb and a crescent in one mark; Aries = a curved bar at the top; Jupiter = a sign-of-four; Venus = Hudd 30; Moon = a crescent; Sun = Hudd 97, 403. Proxy zodiac marks pre-1450: 53, 63, 104, 211, 461; later: 283, 429.

## Part frequencies (share of marks)

| Part | pre-1450 (n=241) | later sample (n=150) |
|---|---|---|
| a main staff (S1 or S2) | 164 (68%) | 108 (72%) |
| any crossbar | 86 (36%) | 75 (50%) |
| straight crossbar | 69 (29%) | 63 (42%) |
| curved crossbar | 22 (9%) | 10 (7%) |
| crossbar with hooked ends | 12 (5%) | 9 (6%) |
| two or more crossbars | 25 (10%) | 16 (11%) |
| diagonal stroke | 36 (15%) | 17 (11%) |
| sign of four | 10 (4%) | 13 (9%) |
| streamers/chevrons | 78 (32%) | 20 (13%) |
| any orb | 115 (48%) | 38 (25%) |
| plain orb | 53 (22%) | 22 (15%) |
| orb with staff through | 24 (10%) | 3 (2%) |
| orb with cross | 36 (15%) | 11 (7%) |
| orb with dot | 4 (2%) | 2 (1%) |
| cross on top | 79 (33%) | 21 (14%) |
| free cross | 47 (20%) | 22 (15%) |
| shield | 70 (29%) | 19 (13%) |
| initial letter(s) | 72 (30%) | 73 (49%) |
| loop (not an orb) | 38 (16%) | 50 (33%) |
| two-legged base | 23 (10%) | 50 (33%) |
| foot hook | 6 (2%) | 9 (6%) |
| star | 25 (10%) | 7 (5%) |
| heart | 11 (5%) | 16 (11%) |
| triangle | 23 (10%) | 16 (11%) |
| crescent | 12 (5%) | 4 (3%) |
| pictorial figure | 45 (19%) | 22 (15%) |
| planet-like flag (Jupiter/Venus/Sun/Moon) | 20 (8%) | 17 (11%) |
| zodiac-like flag | 0 (0%) | 0 (0%) |

Staff-less marks are mostly seals with a figure, shields or monograms. Pre-1450 marks carry streamers, a top cross and orbs more often than the later sample (streamers 32% vs 13%, orbs 48% vs 25%, shield 29% vs 13%), and the later sample more often carries initials (49% vs 30%), loops (33% vs 16%) and a two-legged base (33% vs 10%). The sign-of-four is 4% and 9%. No zodiac sign was recognised in any mark by the conservative rule. Crescents (12 marks pre-1450) are the commonest planet-like shape and sit in seals, not on staffs.

## Test (a): flag + orb

| Stratum | marks | four | orb | both | null mean ± sd | z | odds ratio (95%) | Fisher p |
|---|---|---|---|---|---|---|---|---|
| pre-1450, single staff | 162 | 10 | 94 | 5 | 5.8 ± 1.5 | -0.54 | 0.71 (0.18 to 2.84) | 0.74 |
| pre-1450, all marks | 241 | 10 | 115 | 5 | 4.8 ± 1.6 | 0.14 | 1.10 (0.27 to 3.91) | 1.00 |
| later, single staff | 107 | 13 | 30 | 1 | 3.6 ± 1.5 | -1.73 | 0.27 (0.05 to 0.92) | 0.105 |
| later, all marks | 150 | 13 | 38 | 1 | 3.3 ± 1.5 | -1.53 | 0.32 (0.07 to 1.05) | 0.19 |
| pooled, single staff | 269 | 23 | 124 | 6 | 10.6 ± 2.3 | -2.01 | 0.40 (0.14 to 0.93) | 0.050 |

The marks with both: Hudd 19, 98, 118, 184, 211 (pre-1450) and 381 (later). In each the four is above the orb. Pre-1450 marks with a flag and no orb: 142, 410, 415, 421, 423. Controls: the shuffle is the negative control. Positive control: planted orb for 30% of marks not detected (z 0.99); planted for 50% of marks z 3.67, p 0.001; for 100% z 16.5. Power sweep (100 replicates, fraction of flag marks given an orb): 25% 0.00, 50% 0.20, 75% 0.89, 100% 1.00. The only pre-1450 mark that matches the project owner's `h4o` assembly in my labels is 211 (four, orb on the staff, a curved bar on top).

## Test (b): rulership

Strict (labelled zodiac and planet flags): pre-1450 20 marks with a planet flag, 0 with a zodiac flag, 0 with both; later 17, 0, 0. **Too sparse to test.** Exploratory proxy, 10,000 shuffles of planet labels among marks that have one: pre-1450 5 zodiac-proxy marks, 24 marks with a planet-proxy, 3 with both, 0 ruling pairs, null mean 0.08 (sd 0.28), p(upper) 1.0; later 2 zodiac-proxy marks, 0 with both. The proxy zodiac rules are crude (a curved bar at the top is also a crossbar, a crescent beside an orb is also a seal field), so a hit would have been weak evidence and a miss is weak evidence against. What would settle it is a second labeller marking zodiac shapes without knowing the hypothesis.

## Test (c): part positions

Pre-1450, marks with a staff (parts with at least 8 positioned tokens; `z` is the modal-height share against the pooled-height null):

| Part | n | T | U | M | F | side L / C / R | modal height z |
|---|---|---|---|---|---|---|---|
| bs | 84 | 27 | 20 | 22 | 15 | 1 / 78 / 5 | -0.2 |
| ct | 79 | 76 | 3 | 0 | 0 | 0 / 79 / 0 | 18.6 |
| str | 79 | 7 | 71 | 1 | 0 | 6 / 0 / 73 | 16.7 |
| op | 44 | 6 | 6 | 6 | 26 | 4 / 36 / 4 | 5.3 |
| ox | 34 | 6 | 8 | 11 | 9 | 0 / 34 / 0 | -0.6 |
| lp | 32 | 1 | 5 | 8 | 18 | 7 / 17 / 8 | 4.0 |
| xf | 27 | 6 | 6 | 4 | 11 | 7 / 9 / 11 | 0.7 |
| bd | 27 | 0 | 6 | 10 | 11 | 4 / 21 / 2 | 0.8 |
| os | 23 | 0 | 3 | 8 | 12 | 0 / 23 / 0 | 2.4 |
| bc | 23 | 3 | 5 | 6 | 9 | 1 / 21 / 1 | 0.3 |
| b2 | 23 | 0 | 0 | 0 | 23 | 0 / 23 / 0 | 10.4 |
| tri | 18 | 1 | 2 | 6 | 9 | 0 / 18 / 0 | 1.6 |
| bh | 12 | 0 | 5 | 7 | 0 | 5 / 7 / 0 | 2.1 |
| four | 10 | 8 | 2 | 0 | 0 | 7 / 1 / 2 | 4.0 |
| pict | 10 | 2 | 0 | 1 | 7 | 0 / 8 / 2 | 2.9 |
| star | 9 | 5 | 0 | 4 | 0 | 3 / 5 / 1 | 1.2 |

Later sample:

| Part | n | T | U | M | F | side L / C / R | modal height z |
|---|---|---|---|---|---|---|---|
| bs | 70 | 9 | 37 | 13 | 11 | 4 / 62 / 4 | 4.6 |
| lp | 52 | 14 | 8 | 18 | 12 | 4 / 46 / 2 | -0.0 |
| b2 | 50 | 0 | 0 | 0 | 50 | 0 / 50 / 0 | 13.9 |
| ct | 21 | 21 | 0 | 0 | 0 | 0 / 21 / 0 | 9.4 |
| str | 19 | 9 | 10 | 0 | 0 | 0 / 0 / 19 | 2.0 |
| xf | 18 | 3 | 8 | 0 | 7 | 8 / 3 / 7 | 0.8 |
| op | 16 | 4 | 5 | 3 | 4 | 1 / 13 / 2 | -1.2 |
| tri | 15 | 1 | 1 | 3 | 10 | 0 / 14 / 1 | 3.5 |
| bd | 14 | 7 | 2 | 5 | 0 | 4 / 8 / 2 | 1.2 |
| four | 13 | 11 | 2 | 0 | 0 | 6 / 0 / 7 | 5.1 |
| ox | 11 | 2 | 3 | 5 | 1 | 0 / 11 / 0 | 0.3 |
| bc | 11 | 2 | 3 | 2 | 4 | 0 / 11 / 0 | -0.7 |
| bh | 10 | 1 | 2 | 7 | 0 | 1 / 7 / 2 | 2.8 |
| fh | 9 | 3 | 2 | 1 | 3 | 0 / 4 / 5 | -1.1 |
| heart | 9 | 0 | 0 | 3 | 6 | 0 / 9 / 0 | 2.3 |

Reading the tables: `ct`, `b2` and `str` are placed by their definition (cross-on-top is at the top, two-legged base at the foot, streamers are upper-right), so their z is not a finding. The findings are `op` (and `os`, `lp`) at the foot pre-1450 and not later (orbs in the later sample are spread: z -1.2), `four` at the top-left, `bh` mid to upper with a left bias (5 of 12), and `bs` which is flat pre-1450 and upper in later marks. Side is mostly "C" (centred or crossing the staff: 93% of straight bars) by the way it was labelled, so side carries little information except for streamers (right), the flag (left in 7 of 10 pre-1450, 6 of 13 later), hooked bars, free crosses and diagonals. Codes: bs straight bar, bc curved bar, bh hooked bar, bd diagonal, ct cross on top, str streamer, op/os/ox/od plain/staff-through/cross/dot orb, lp loop, xf free cross, b2 two-legged base, tri triangle, pict figure, star, heart.

## Voynich comparison (descriptive)

Relative heights of the Voynich parts (0 = baseline, 1 = top of the glyph; the attach point and bounding-box centre of `results30/parts`, glyph tops from the same file; `results41/voynich_compare.json`):

| Voynich part | attach / centre height | side | mark part at the same relative place? |
|---|---|---|---|
| top loop of k, f (one loop) | 0.54 / 0.77, 0.49 / 0.74 | centre | marks put a loop at the top 1 of 32 times (pre-1450): not similar. A cross on top is at the top but is a straight cross, not a closed loop: partly similar |
| two top loops of t, p | 0.55 / 0.77, 0.45 / 0.73 | left and right | no mark part; crossbars of marks sit centred across the staff, not as paired loops: not similar |
| left hook of p, f | 0.44 / 0.44 | left | hooked crossbar of marks: mid to upper, 5 of 12 left: similar in height, weakly in side (12 marks only) |
| left flat bar of p, f | 0.72 / 0.69 | left | straight bars: spread over all heights pre-1450, 1 of 84 on the left: not similar |
| two-leg stem pair of k, t | 0.54 / 0.29 | foot | two-legged base of marks: foot by definition, 23 of 164 staff marks pre-1450 (14%), 50 of 108 later (46%); k and t are 89% of gallows letters: similar |
| bench under the gallows | foot, crossing the stem | both sides | straight bar at the foot: 15 of 84 bars pre-1450 (18%); not testable as a unit (the bench is a ch ligature, not a bar) |
| q "4" head | x-height, above an o | centre | sign-of-four at the top, above the orb in all 6 joint marks: similar vertical order only; in the Voynich the 4 and o are adjacent letters along a line (q followed by o 5,302 of 5,436 times) |
| d "8" (two stacked loops) | x-height | centre | marks with two orbs at different heights on a staff: 3 pre-1450, 0 later; not testable |
| f57v composite (loop-with-tail over the 8) | n/a | n/a | no mark part |

Marks have no Voynich counterpart for streamers, shields, initials, hearts, stars, crescents, pictures. No counterpart is claimed beyond "similar", "not similar" or "not testable".

## Own consistency (kappa)

| Feature | kappa | positives pass 1 / pass 2 |
|---|---|---|
| staff | 1.00 | 39 / 39 |
| two_stems | n/a | 0 / 0 |
| bar | 1.00 | 25 / 25 |
| bar_curved | 1.00 | 3 / 3 |
| bar_hooked | 1.00 | 1 / 1 |
| bar_straight | 1.00 | 23 / 23 |
| diag | 1.00 | 7 / 7 |
| multi_bar | 1.00 | 4 / 4 |
| four | 0.49 | 3 / 1 |
| streamer | 0.95 | 11 / 12 |
| orb | 0.96 | 17 / 16 |
| orb_plain | 0.91 | 7 / 6 |
| orb_staff | 1.00 | 4 / 4 |
| orb_cross | 1.00 | 5 / 5 |
| orb_dot | 1.00 | 1 / 1 |
| cross_top | 1.00 | 15 / 15 |
| cross_free | 0.96 | 15 / 16 |
| shield | 0.96 | 16 / 17 |
| initial | 0.97 | 28 / 29 |
| loop | 0.96 | 17 / 18 |
| base2 | 1.00 | 9 / 9 |
| foot_hook | 1.00 | 2 / 2 |
| star | 1.00 | 3 / 3 |
| heart | 1.00 | 5 / 5 |
| tri | 1.00 | 5 / 5 |
| crescent | 1.00 | 2 / 2 |
| pict | 1.00 | 10 / 10 |
| Z_any | n/a | 0 / 0 |
| P_any | 0.79 | 3 / 2 |
| four_and_orb | n/a | 0 / 0 |

Pass 2 relabelled 59 marks (15%, seed 4141, different order). Exact positioned-token overlap 0.94. The kappa is high because pass 2 was not memory-blind. Features with very few positives (curved bar 3, hooked bar 1, orb with dot 1, foot hook 2, crescent 2) get kappa 1.00 from tiny counts and should not be read as reliable.

## Limits

- One labeller, not blind to the hypotheses, pass 2 not memory-blind.
- The sign-of-four is rare (23 marks) and its label is the weakest; a different definition (any flag with an angled stroke) would change the counts and could change the test.
- Bristol only; the date is the deed or seal date, not the date the mark was designed; the 54 undated marks were dropped; Hudd's drawings are redrawn from seals and lead, not photographs.
- Rziha not labelled; the dated Rziha masons' marks are a different tradition and could give the same census.
- Zodiac and planet shapes in marks are strokes any staff mark contains (an arc, a circle, a bar); the proxy cannot separate intent from chance.
- The positive control for (a) at the preregistered strength failed, so a null on (a) excludes only strong coupling.
- Concentration z values are against a pooled-height null and not corrected for the number of parts tested (16 pre-1450); above 4 this does not matter, around 2 it does.
- README status table and CHANGELOG entry are not in this change (those files have uncommitted edits from other sessions); to be added after merge.

## The project owner's words used here

> [project hypothesis, see Research Questions in the ledger]
