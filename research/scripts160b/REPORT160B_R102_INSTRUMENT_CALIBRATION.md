# Round 160b: ground-truth calibration of the six R102 instruments (Proposal Q arm 3)

The preregistration is `scripts160b/PREREG160B_R102_INSTRUMENT_CALIBRATION.md`. It was merged as PR #584 before any round-160b Voynich number existed. The script is `scripts160b/1601_r102_calibration.py`, with shared code in `scripts160b/lib160b.py`, which imports `lib102` and the R102 scripts. Results:
- `results160b/controls_160b.json`: every calibration trial, rate, gate and decision. It was written first.
- `results160b/eval_160b.json`: Voynich, computed only with the instruments that passed.

Everything here is structural. No glyph is given a sound or a meaning.

## Verdict

Before any Voynich number was computed, four of the R102 instruments passed calibration. All four are preregistered repairs. The others are UNTESTABLE_INSTRUMENT. Every R102 original instrument either failed or could not be built.

| R102 instrument | Deciding variant | Calibration | Voynich verdict |
|---|---|---|---|
| A: shape grouping | none | **UNTESTABLE_INSTRUMENT**: the font-v3 crops and part-A caches are absent from the checkout, the main tree and the backup | none |
| A2: behaviour grouping | **A2-r** (permutation repair) | PASS | **CERTIFIED_SIGNAL** for 11 of 12 named pairs. CERTIFIED_NULL for cph\|cfh, which is below the calibrated n |
| B: inventory code length (I1) | none | **UNTESTABLE_INSTRUMENT**: power 0/120 on positional allographs (orig and repair), and 0-10% on the Voynich-like synthetic | none (R102's gallows merges stay uncertified) |
| I2: distinction information | **I2-r** (permutation repair) | PASS | **CERTIFIED_SIGNAL** for 9 of 12 pairs. **CERTIFIED_NULL** for p\|f, cth\|ckh, cph\|cfh and the four testable v101 splits |
| PC-6 6a: shape | none | **UNTESTABLE_INSTRUMENT** (crop features absent) | none |
| PC-6 6b: modifier feature | **6b-r** (empirical-p repair) | PASS | **CERTIFIED_SIGNAL** for all 8 bent/straight pairings. The paragraph-first line is the largest significant feature in each |
| PC-6 6c: same-word frames | **6c-r** (widened null band) | PASS | Preregistered rule: **CERTIFIED_NULL** for all 8 pairings. **But z <= -3 cannot be reached on Voynich**: the null floor is z = -2.92, so this is *not* a valid certified null (see 6c below) |
| C: slip calls | none | **UNTESTABLE_INSTRUMENT**: injected-slip recall 0.635 (orig) and 0.664 (repair), below 0.80; 0.06-0.07 on the synthetic | none |

## Calibration table

Benchmarks are pooled over the 4 real texts (`latin_bede`, `latin_caesar`, `italian_dante`, `encrypted_bede`), 30 seeds each, so n = 120 per condition (C: n = 1,800 injected slips and 398 genuine rare-letter instances). "Synthetic" is the Timm generator on the Voynich skeleton; only its ground-truth-valid conditions are gated. The gates are power >= 0.80 and FPR <= 0.05, with Wilson 95% CIs in brackets.

| Instrument | Variant | Power (PC kind: rate [CI]) | FPR (NC) | Synthetic (Timm) | Result |
|---|---|---|---|---|---|
| A | orig | n/a (no inputs) | n/a | n/a | UNTESTABLE |
| A2 | orig (R102 rule) | distinct-pair token recovery 0.042 [0.018, 0.094] | 0.000 [0, 0.031] | free FPR 0.133 | FAIL |
| A2 | **A2-r** | distinct pair 1.000 [0.969, 1] | 0.008 [0.001, 0.046] | free FPR 0.000 | **PASS** |
| B | orig | free 0.967, **positional 0.000**, pf 0.950 | 0.000 [0, 0.031] | free 0.00, positional 0.00, pf 0.10 | FAIL |
| B | B-r (Witten-Bell) | free 0.967, **positional 0.000**, pf 0.900 | 0.000 | free 0.00, positional 0.00, pf 0.00 | FAIL |
| I2 | orig (R102 percentile rule) | distinct pair with 20% noise 0.000 (119/120 "undecided") | 0.000 | 0.000 | FAIL |
| I2 | **I2-r** | 0.983 [0.941, 0.995] | 0.000 [0, 0.031] | 0.000 | **PASS** |
| 6a | orig | n/a (no inputs) | n/a | n/a | UNTESTABLE |
| 6b | orig (normal-p Holm) | pf-modifier 1.000, final-modifier 1.000 | **0.183** [0.124, 0.262] | 1.00 / 1.00 / FPR 0.067 | FAIL |
| 6b | **6b-r** (empirical-p Holm) | pf-modifier 1.000, final-modifier 1.000 | 0.033 [0.013, 0.083] | 1.00 / 1.00 / FPR 0.033 | **PASS** |
| 6c | orig (R102 band) | not buildable: R102's band gives 0, 17, 34 and 34 pairs (60 needed) | | n/a | FAIL (0 of 4 texts applicable) |
| 6c | **6c-r** (band 100-2,500 / >= 2,500) | rare-subset 0.983, pf-modifier 1.000 | 0.000 [0, 0.031] | n/a (no band) | **PASS** |
| C | orig (tau 0, margin >= 1) | injected slip 0.635 [0.612, 0.657] | 0.005 [0.001, 0.018] | 0.060 | FAIL |
| C | C-r (no margin) | 0.664 [0.642, 0.685] | 0.005 | 0.073 | FAIL |

Calibration notes:
- **A2-r:** the planted free allograph halves sit at JS 0.00085, ratio 1.01 to their permutation null. Distinct pairs are at JS 0.158 (ratio ~381). Positional allographs are also called DISTINCT (120/120, JS 0.52). This limit was preregistered: behaviour distance cannot tell a conditioned variant from a distinct letter.
- **B:**
  - Free and pf-conditioned allograph merges code better than the unmerged text (mean Delta -0.219 and -0.156 bits/word).
  - Distinct-letter merges always cost (+0.222).
  - A deterministic positional allograph costs a little whichever variant model is used: +0.0095 for orig, +0.0039 for B-r. The repair shrinks the overhead R102 named but does not remove it. The rule Delta <= 0 therefore never fires.
  - On the Voynich-like synthetic, random merges of distinct letters *gain* about 0.10 bits/word, so a planted allograph merge cannot beat them: 0-10% power.

  So B is UNTESTABLE. Its "better than random merges" logic fails in a text whose letters are near-exchangeable. R102 found Voynich's random merges cheap, too (null mean about +0.018 bits/word over C1).
- **I2:**
  - R102's percentile rule cannot call a noisy distinct pair letter-like, so 119 of 120 come out "undecided". This reproduces R102's failure with 30 seeds.
  - The permutation repair separates distinct pairs (0.983) from free allographs (0/150).
  - It calls positional allographs DISTINCT (119/120). The within-base shuffle breaks the position conditioning, so a DISTINCT call means "lexical **or** positional information".
- **6b:** R102's normal-p Holm gives false MODIFIER calls on 18% of free allographs, because MI nulls are right-skewed. The empirical-p repair gives 3.3%; Dante alone is at 0.10.
- **6c:** on controls the null floor (z at JS = 0) is -5.7 to -11, and planted allographs reach a median z of -4 to -8.
- **C:**
  - Genuine rare Latin letters are almost never called slips (2/398).
  - The true letter is named in only about 64-66% of injected slips, against the 0.80 needed.
  - On Timm, about 6% are named: its generated words are rarely attested after a one-glyph edit.

## Voynich results (passing instruments only)

### A2-r: behaviour-profile distance (C1, hand and section blocks included)

The null is 30 label permutations of the pair's pooled occurrences. Holm is over the 12 pairs.

| pair | n | JS | null mean (sd) | z | ratio | p_holm | verdict |
|---|---|---|---|---|---|---|---|
| p\|t | 1303 / 5164 | 0.0705 | 0.00133 (0.00028) | +247 | 53 | <1e-300 | SIGNAL |
| p\|k | 1303 / 9221 | 0.1027 | 0.00119 (0.00021) | +473 | 86 | <1e-300 | SIGNAL |
| f\|k | 355 / 9221 | 0.0860 | 0.00379 (0.00093) | +88 | 23 | <1e-300 | SIGNAL |
| f\|t | 355 / 5164 | 0.0615 | 0.00369 (0.00081) | +72 | 17 | <1e-300 | SIGNAL |
| **p\|f** | 1303 / 355 | **0.0182** | 0.00436 (0.00093) | +14.8 | **4.2** | 1.5e-49 | SIGNAL (smallest single-gallows ratio) |
| k\|t | 9221 / 5164 | 0.0152 | 0.00045 (0.00009) | +170 | 34 | <1e-300 | SIGNAL |
| ch\|sh | 10183 / 4265 | 0.0172 | 0.00057 (0.00009) | +177 | 30 | <1e-300 | SIGNAL |
| cth\|ckh | 887 / 864 | 0.0480 | 0.00266 (0.00041) | +112 | 18 | <1e-300 | SIGNAL |
| **cph\|cfh** | 198 / 66 | 0.0200 | 0.02060 (0.00383) | -0.2 | **1.0** | 0.56 | **NULL** (n below the calibrated range) |
| a\|o | 12935 / 17230 | 0.1296 | 0.00028 (0.00004) | +2944 | 463 | <1e-300 | SIGNAL |
| r\|s | 6569 / 2277 | 0.1097 | 0.00110 (0.00017) | +649 | 100 | <1e-300 | SIGNAL |
| e\|c | 18165 / 155 | 0.2993 | 0.0107 (0.0020) | +147 | 28 | <1e-300 | SIGNAL |

Reading:
- Every named pair except cph|cfh behaves differently in context, far beyond label noise.
- This certifies a behavioural difference, not a letter difference. The calibration shows the instrument also calls conditioned allographs DISTINCT.
- cph and cfh cannot be told apart by behaviour at n = 198 / 66. That is below the smallest pair in calibration (>= 200 per member), so this null is weak.

### I2-r: word-frame information carried by a distinction

The null is 30 within-base (and within-hand) label shuffles. Holm is over the 16 tests run.

| distinction | n | IG_frame | null mean (sd) | z | p_holm | R102 class | verdict |
|---|---|---|---|---|---|---|---|
| a\|o | 30165 | 0.279 | -0.028 (0.002) | +130 | ~0 | letter-like | SIGNAL |
| r\|s | 8846 | 0.064 | -0.032 (0.005) | +20.9 | 4e-96 | letter-like | SIGNAL |
| p\|t | 6467 | 0.040 | -0.039 (0.006) | +13.6 | 4e-41 | letter-like | SIGNAL |
| p\|k | 10524 | 0.037 | -0.035 (0.004) | +18.9 | 8e-79 | letter-like | SIGNAL |
| k\|t | 14385 | 0.014 | -0.031 (0.003) | +14.2 | 4e-45 | letter-like | SIGNAL |
| f\|t | 5519 | 0.013 | -0.035 (0.004) | +11.3 | 5e-29 | letter-like | SIGNAL |
| f\|k | 9576 | 0.007 | -0.028 (0.004) | +9.5 | 6e-21 | letter-like | SIGNAL |
| e\|c | 18320 | 0.002 | -0.012 (0.002) | +5.7 | 4e-8 | letter-like | SIGNAL |
| ch\|sh | 14448 | 0.0006 | -0.033 (0.003) | +10.6 | 2e-25 | undecided | SIGNAL |
| **p\|f** | 1658 | -0.026 | -0.043 (0.011) | +1.5 | 0.46 | letter-like | **NULL** |
| **cth\|ckh** | 1751 | -0.024 | -0.032 (0.011) | +0.7 | 1 | allograph-like | **NULL** |
| **cph\|cfh** | 264 | -0.034 | -0.037 (0.024) | +0.1 | 1 | allograph-like | **NULL** (n below calibrated range) |
| v101 p (g 436 / j 275) | 733 | -0.053 | -0.039 (0.015) | -1.0 | 1 | allograph-like | **NULL** |
| v101 f (f 89 / u 73) | 178 | -0.008 | -0.022 (0.018) | +0.8 | 1 | allograph-like | **NULL** (small n) |
| v101 cph (G 46 / J 54) | 109 | -0.088 | -0.050 (0.033) | -1.2 | 1 | allograph-like | **NULL** (small n) |
| v101 cfh (F 18 / U 18) | 42 | -0.020 | -0.069 (0.077) | +0.6 | 1 | allograph-like | **NULL** (small n) |

The v101 distinctions for k, t, ckh and cth were not tested. Under R102's rule they have only one code with >= 5% share: k is h 4,595 of 4,740 and t is k 2,837 of 2,887.

Reading:
- The distinctions **p vs f**, **cth vs ckh** and Glen Claston's v101 split of p (g/j) carry no word-frame information beyond position. Each is inside the calibrated n range, and the instrument has 0.983 power there. In that sense they behave like the planted free allographs.
- Every other named pair carries frame information (lexical or positional; the instrument cannot say which).
- This matches the R102 behaviour grouping {p, f} / {t, k}, but now with a calibrated instrument.
- ch|sh is certified (IG 0.0006 vs null -0.033) but tiny in absolute terms.

### 6b-r: what the bent (p, f, cph, cfh) vs straight form carries

The null is 200 within-base and within-hand label shuffles. Holm is within features on the empirical p, then across the 8 pairings on pf (floor 8/201 = 0.0398).

| pairing | MI(pf) bits | null mean (sd) | z | next-largest feature | p_holm (pf, across) | verdict |
|---|---|---|---|---|---|---|
| t-p | 0.185 | 0.0001 (0.0002) | +760 | next 0.142 | 0.040 | SIGNAL |
| k-p | 0.164 | 0.0000 (0.0001) | +1357 | next 0.155 | 0.040 | SIGNAL |
| t-f | 0.061 | 0.0000 (0.0002) | +393 | next 0.045 | 0.040 | SIGNAL |
| k-f | 0.049 | 0.0000 (0.0001) | +532 | next 0.045 | 0.040 | SIGNAL |
| cth-cph | 0.148 | 0.0000 (0.0009) | +173 | next 0.027 | 0.040 | SIGNAL |
| ckh-cph | 0.159 | 0.0002 (0.0012) | +133 | prev 0.091 | 0.040 | SIGNAL |
| ckh-cfh | 0.085 | 0.0001 (0.0012) | +69 | prev 0.036 | 0.040 | SIGNAL |
| cth-cfh | 0.078 | 0.0001 (0.0012) | +66 | prev 0.011 | 0.040 | SIGNAL |

p_holm is at its floor here: p_emp = 1/201 for every test.

Reading: in every pairing the bent form's largest, significant feature is the paragraph's first line. The instrument was verified on planted pf-modifiers (120/120) and gave 3.3% false modifier calls on free allographs. This certifies R102's secondary reading 3 ("behaves as a modifier, not a free variant") as a structural fact. Hand and section carry 0.001-0.022 bits.

### 6c-r: same-word frames (preregistered verdict, plus a caveat)

The null is 30 rare/common pairs (band 100-2,500 / >= 2,500, p/t/k/f excluded, seed 7): JS mean 0.649, sd 0.222. Holm is over the 8 pairings.

| pairing | JS | z | ratio | p_holm | prereg verdict |
|---|---|---|---|---|---|
| t-p | 0.272 | -1.70 | 0.42 | 0.18 | CERTIFIED_NULL |
| k-p | 0.349 | -1.35 | 0.54 | 0.18 | CERTIFIED_NULL |
| t-f | 0.290 | -1.62 | 0.45 | 0.18 | CERTIFIED_NULL |
| k-f | 0.338 | -1.40 | 0.52 | 0.18 | CERTIFIED_NULL |
| cth-cph | 0.138 | -2.30 | 0.21 | 0.086 | CERTIFIED_NULL |
| ckh-cph | 0.213 | -1.96 | 0.33 | 0.15 | CERTIFIED_NULL |
| ckh-cfh | 0.231 | -1.88 | 0.36 | 0.15 | CERTIFIED_NULL |
| cth-cfh | 0.160 | -2.20 | 0.25 | 0.097 | CERTIFIED_NULL |

**Caveat (post hoc, not a repair):**
- The Voynich null is so wide that the SAME threshold z <= -3 is unreachable. Even JS = 0 would give z = -0.649 / 0.222 = -2.92. On the controls the floor was -5.7 to -11.
- So the preregistered CERTIFIED_NULL does **not** show that the frames differ. The instrument is blind on Voynich, a saturated-threshold failure that calibration on the controls could not reveal.
- The descriptive numbers point the other way from "distinct": bent-word frames sit at 0.21-0.54 of the random-pair JS.
- **We do not count 6c as a certified null.** Treat it as not interpretable on Voynich.

## Repairs and addenda

All repairs were fixed in the preregistration (PR #584) before any Voynich number. There is no addendum, and none was needed.

- **A2-r:** a label-permutation test on R102's behaviour distance. It replaces the planted-merge token recovery, which has 4% power.
- **B-r:** a Witten-Bell variant model, the "smoothing overhead" fix the R102 report names. It halves the overhead but still fails positional allographs.
- **I2-r:** a permutation call on IG_frame. It replaces the percentile rule that produced "undecided".
- **6b-r:** Holm on the empirical p instead of the normal p.
- **6c-r:** a widened null band. R102's band is not buildable in most control alphabets.
- **C-r:** the margin requirement is dropped. Not enough: recall is 0.664.

## Deviations

1. **Pilot runs before the lock.** As disclosed in the prereg, the pipeline was smoke-run on Caesar and Timm with 2 seeds (seeds 0-1 overlap with the main run) before the lock. No Voynich number was computed.
2. **B's null is computed on the unplanted text.** For B's planted-allograph trials, the 30 frequency-matched random merges come from the text's cached all-pairs Delta table on the *unplanted* text, excluding the planted letter, with the frequency match widened 2 -> 4 -> 8 when needed (recorded per trial).
3. **6b uses 200 shuffles.** R102 used 100. The rule is otherwise the same.
4. **Nothing crashed.** `results160b/controls_160b.json` records 0 job errors.

## Limits

- **A and 6a (ink shape) remain untested.** The shape question needs the font-v3 crops to be regenerated (round 95 pipeline) before any recertification.
- **The certified A2-r and I2-r calls cannot tell a conditioned variant from a distinct letter.** The calibration shows that positional allographs are called DISTINCT at 1.00 and 0.99. A SIGNAL there means "differs in context / frames", never "different letter".
- **Several CERTIFIED_NULLs have small n.** cph|cfh (A2-r, I2-r) and the v101 f, cph and cfh splits fall below the smallest calibrated sample (>= 200 per member). They are reported but weak.
- **B stays uncertified.** R102's gallows-merge code-length gains (M10 Delta -0.065, etc.) remain secondary readings. On a Voynich-like synthetic the same logic has no power.
- **C stays uncertified.** The 388 R102 correction candidates stay flagged.
- **The calibration covers a limited set of structures.** The benchmarks are 4 alphabetic texts and one generator. An instrument that passes here can still fail on a structure none of them has, as 6c's unreachable threshold on Voynich shows.
- **Interpretation.** Nothing here assigns a meaning. "SAME" or "no frame information" says the units are interchangeable for this statistic, not that a scribe thought of them as one letter.
