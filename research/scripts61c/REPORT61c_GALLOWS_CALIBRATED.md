> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61c: gallows f/p as d (8) + staff + bar, with a calibrated held-out decision rule (issues #181, #169)

Preregistration: `scripts61c/PREREG61c_GALLOWS_CALIBRATED.md` (PR #281). It was merged before any real f, p, k or t crop was fitted with the round-61c templates. No meaning is assigned to any glyph.

## Verdict

**Not interpretable by the preregistered rule. The positive control PC1 failed badly.**

- Only **28%** of held-out d composites were d-called (Wilson 95% CI 20-38%). The bar was 80%.
- The two negative controls passed:
  - held-out o composites not d-called: 95%;
  - held-out generic two-lobe composites not d-called: 100%.
- What this means: once the d core has to beat a generic two-lobed shape as well as a loop, by a margin that keeps k/t false calls low, the method recognises a real d inside a gallows-like composite only about a quarter of the time. At 64 px glyph height, a real d is not reliably distinct from "two lobes" or "one loop plus extra ink". Round 61b's 71% was mostly the advantage any two-lobed core has. It was not recognition of d's own shape.
- **Raw P1 (not evidence, because the controls failed):**
  - Held-out f/p were d-called 19.3% of the time (n 187), against 10.4% for held-out k/t of the same hands (n 395).
  - Mantel-Haenszel difference +0.090, z +3.0, ratio 1.9, within-hand permutation p 0.002.
  - The direction is the same in hands 1, 2 and 3.
- **Flat bar vs hook (secondary, raw):**
  - Held-out: flat-bar f/p 36% d-called (n 11), hook 0% (n 6). S1 Holm 0.42, not significant.
  - Flat vs k/t: S2 Holm 0.027.
  - All f/p (descriptive): flat 39% (n 33), hook 0% (n 11).
- **Named cases (descriptive):**
  - f66r m08 and m15 are d-called (m +0.45 and +0.37). m16 is not (m +0.08, below θ).
  - f57v ring repeat 4, position 9 is d-called (m +0.47, the highest of the named cases). Position 9 in repeats 1-3 is not.
  - Position 8 is d-called in repeat 4 only.
  - The ring's own d (position 3) is d-called only in repeat 1. In repeats 2 and 3 the loop core fits it best.
- Q2 asked a weaker question: is any two-lobed core (d or generic) better than a single loop? It is also not interpretable, because o composites were rejected only 77% of the time (the bar was 80%). Its raw f/p vs k/t difference is nil: 97.3% vs 97.2%, p 0.41. Nearly every gallows, f/p or k/t, prefers a two-lobed core to a single loop.

## The project owner's words (verbatim, from `scripts61/REPORT61_GALLOWS_EIGHT.md`)

> [project hypothesis, see Research Questions in the ledger]

Add-ons, relayed by the coordinator: [project hypothesis, see Research Questions in the ledger] / [project hypothesis, see Research Questions in the ledger].

## Method (summary; the prereg has the full detail)

- **Page split.** The 90 pages were split in half within each hand (seed 61201): 46 calibration pages and 44 held-out pages.
- **Templates (calibration pages only).**
  - `d_real` and `o_real` are the registered pixel majority of the best 50 of 200 real 1:1 crops, built with round 30's canon routine in two passes.
  - Mean IoU of the kept crops with their master: d 0.75, o 0.81.
  - Both come from the same pipeline, so stroke width and ink weight are matched.
  - The other two cores are the loop core of round 61b and a **generic two-lobe core**: two equal circles stacked and touching, with the same 5 affine parameters. Every model has 13 parameters.
- **Composites.** Each split has 100 d, 100 o and 100 generic two-lobe composites, every one a core plus a synthetic staff and bar/hook.
  - The two-lobe shapes copy the size and stroke width of a real d crop.
  - The held-out composites use held-out-page crops, and the calibration composites use calibration crops. Neither set includes any crop that went into a template.
- **Fitter.** Round 61b's, unchanged: glyph height 64 px, chamfer truncated at 12 px, 300 shared seeded draws, and 3 Powell refinements.
  - Real items reuse their round-61b seeds. Their loop-core fits were copied from round 61b.
  - Determinism check: 12 refits matched exactly (max |diff| 0.0).
  - No fit errors.
- **Score and threshold.**
  - Score: m = ln(min(C_o_real, C_loop, C_two_lobe) / C_d_real).
  - θ maximises TPR(d composites) − max FPR(o composites, two-lobe composites, k/t) on the calibration split.
  - **θ = 0.205**, with J 0.17. Calibration rates: TPR 0.26; FPR o 0.03, two-lobe 0.03, k/t 0.09.
  - θ was then fixed and applied once to the held-out split.

The calibration already showed the problem. The best achievable J was only 0.17, so no threshold separates the d composites from the negatives.

## Controls (held-out composites)

| Control | Required | Result (Wilson 95%) | Pass |
|---|---|---|---|
| PC1 d composites d-called | ≥ 80% | **28%** (20-38%); bar 26%, hook 30% | **no** |
| PC2 o composites not d-called | ≥ 80% | 95% (89-98%) | yes |
| PC3 generic two-lobe composites not d-called | ≥ 80% | 100% (96-100%) | yes |
| (reported) held-out k/t d-called | none | 10.4% (7.7-13.8%) | |

The best-fitting core per held-out composite:

| Composites | d_real | o_real | loop | two_lobe |
|---|---|---|---|---|
| d | 57 | 12 | 5 | 26 |
| o | 10 | 38 | 48 | 4 |
| two-lobe | 11 | 2 | 14 | 73 |

`d_real` is still the single best core for 57% of the d composites. The trouble is the margin. On d composites the median cost is d_real 0.674 against two_lobe 0.741, so the real-d core beats a generic two-lobe core by only about 10%. That is the same size of advantage d_real has on k/t (median 1.836 against 2.018 for both o_real and two_lobe).

## Primary test (reported raw; not interpretable)

| Test | f/p | k/t | MH diff | Null mean | Null sd | z | Ratio | p |
|---|---|---|---|---|---|---|---|---|
| P1 d-call rate, held-out, hands 1/2/3/5, within-hand permutation (B 10,000) | 0.193 (n 187) | 0.104 (n 395) | +0.090 | -0.001 | 0.030 | +3.0 | 1.85 | 0.002 |

## Secondary (own Holm family; raw)

| Test | Group | Comparison | MH diff | z | p | Holm |
|---|---|---|---|---|---|---|
| S1 flat vs hook (held-out f/p) | 0.364 (n 11) | 0.000 (n 6) | +0.32 | +1.4 | 0.21 | 0.42 |
| S2 flat vs k/t (held-out) | 0.364 (n 11) | 0.114 (n 350) | +0.28 | +2.9 | 0.009 | 0.027 |
| S3 hook vs k/t (held-out) | 0.000 (n 6) | 0.114 (n 350) | -0.10 | -0.8 | 1.0 | 1.0 |
| S4 mean m, f/p vs k/t (held-out) | 0.058 | -0.023 | +0.081 | +4.5 | 0.0001 | 0.0004 |

S2 and S4 count only for the hands that have both groups. Hand 5 has 1 held-out f/p.

## Descriptive

The d-call rate is the share of glyphs with m > θ = 0.205.

| Group | Held-out n | Held-out d-call | Held-out mean m | All n | All d-call | All mean m |
|---|---|---|---|---|---|---|
| f | 46 | 0.196 | +0.045 | 94 | 0.266 | +0.067 |
| p | 141 | 0.191 | +0.062 | 281 | 0.196 | +0.053 |
| k | 205 | 0.073 | -0.049 | 400 | 0.055 | -0.059 |
| t | 190 | 0.137 | +0.006 | 400 | 0.138 | +0.001 |
| f/p flat | 11 | 0.364 | +0.161 | 33 | 0.394 | +0.151 |
| f/p hook | 6 | 0.000 | +0.008 | 11 | 0.000 | -0.018 |
| f/p hand 1 / k/t hand 1 | 78 / 195 | 0.192 / 0.144 | | 168 / 446 | 0.238 / 0.117 | |
| f/p hand 2 / k/t hand 2 | 91 / 155 | 0.187 / 0.077 | | 153 / 253 | 0.209 / 0.083 | |
| f/p hand 3 / k/t hand 3 | 17 / 31 | 0.235 / 0.032 | | 43 / 66 | 0.163 / 0.045 | |
| d composites (cal / held) | 100 / 100 | 0.26 / 0.28 | -0.013 / +0.017 | | | |
| o composites (cal / held) | 100 / 100 | 0.03 / 0.05 | -0.66 / -0.64 | | | |
| two-lobe composites (cal / held) | 100 / 100 | 0.03 / 0.00 | -0.22 / -0.26 | | | |

How to read the table:
- The "All" k/t rates include calibration-page k/t, which the calibration used.
- The "All" f/p rates include calibration-page f/p, which the calibration did not use.
- Real f/p reach about 70% of the d-call rate of true d composites (0.19 against 0.28). Their mean m (+0.06) sits between k/t (-0.02) and the d composites (+0.02 held-out). In other words, f/p score at least as high as glyphs known to contain a d, while k/t score lower. With PC1 at 28%, that cannot be read as "f/p contain a d".
- **Real-crop d vs the 61b master d**, on all f/p/k/t: median cost 1.773 against 1.756, and d_real fits better for 46% of items. The averaged template did not fit the real gallows any better.

## Named cases (descriptive; θ = 0.205)

| Case | d_real | o_real | loop | two_lobe | Best | m | d-called |
|---|---|---|---|---|---|---|---|
| f66r m08 | 0.94 | 1.48 | 1.53 | 1.48 | d_real | +0.45 | yes |
| f66r m15 | 0.84 | 1.57 | 1.64 | 1.22 | d_real | +0.37 | yes |
| f66r m16 | 1.27 | 1.75 | 1.77 | 1.38 | d_real | +0.08 | no |
| f57v ring 3, r1 pos 9 (f) | 1.95 | 2.79 | 2.55 | 2.35 | d_real | +0.19 | no |
| r2 pos 9 (f) | 2.26 | 3.20 | 2.08 | 2.67 | loop | -0.09 | no |
| r3 pos 9 (f) | 2.97 | 1.81 | 2.54 | 2.04 | o_real | -0.50 | no |
| r4 pos 9 (f) | 0.89 | 1.74 | 1.67 | 1.42 | d_real | **+0.47** | yes |
| r1 pos 8 (m) | 1.60 | 2.42 | 2.81 | 1.94 | d_real | +0.19 | no |
| r2 pos 8 (m) | 1.07 | 1.63 | 1.43 | 1.12 | d_real | +0.04 | no |
| r3 pos 8 (m) | 1.98 | 1.46 | 2.22 | 2.01 | o_real | -0.30 | no |
| r4 pos 8 (m) | 1.83 | 2.36 | 2.37 | 2.27 | d_real | +0.21 | yes |
| r1 pos 3 (d, reference) | 1.23 | 1.84 | 2.32 | 1.56 | d_real | +0.24 | yes |
| r2 pos 3 (d) | 1.47 | 1.52 | 1.09 | 1.93 | loop | -0.30 | no |
| r3 pos 3 (d) | 1.59 | 1.98 | 1.21 | 1.50 | loop | -0.27 | no |
| r4 pos 3 (d) | 1.52 | 2.34 | 1.65 | 2.09 | d_real | +0.08 | no |

The ring's own d is d-called in only 1 of 4 repeats. That is in line with the 28% control rate: the method misses most true d's. Repeat-4 position 9 was picked after looking (in round 61).

## Figures

- `results61c/scores.png` shows the distribution of m on held-out pages for each group, with θ marked. The d composites overlap the k/t and the f/p almost entirely. Only their upper tail passes θ.
- `results61c/fits.png` shows held-out examples, chosen by seed 61206. Rows: d composites, two-lobe composites, f/p, k/t. Each example is shown twice, with the d_real fit and with the two-lobe fit. Red is the core, blue the staff, green the bar.
- `results61c/templates.png` shows the d_real and o_real masters and the centre lines of all cores, with example held-out composites.

![scores](../results61c/scores.png)

## Limits

- **The positive control failed.** At 64 px glyph height, a real d core is about 20 px high and often has filled lobes. Its centre line is then not much better explained by a d than by two generic circles, or by a loop plus stray ink. The pilot (disclosed in the prereg) gave the same warning: 50% of pilot d composites had m > 0. Raising the height to 96 px, or running more Powell refinements, did not fix it on the pilot.
- **The raw f/p > k/t excess has held up in all three rounds** (61, 61b, 61c), on a held-out split and within hands. It is a real difference in how these four gallows fit these templates. Because the method cannot recognise d, the excess cannot be credited to a d inside the sign. It could just as well come from a rounder, more closed loop right of a single staff.
- **Small subgroups.** Held-out flat has n 11 and hook n 6. The eye labels come from round 28.
- **Automatic crops** keep neighbours and blots.
- **One template per core.**
- **What might work next:** a measurement at native resolution that models stroke width, not centre lines only, or a learned d-vs-two-lobe classifier trained on many real d crops against generic two-lobe and o renderings, with the same split and controls. This would need a new preregistration.
- **No meanings.** Even a passing result would only say that the sign can be drawn as d + staff + bar.

## Reproduce

1. `python3 scripts61c/61c0_build.py` (split, pools, templates, composites; about 2 minutes)
2. `python3 scripts61c/61c1_fit.py pilot`
3. `python3 scripts61c/61c1_fit.py main` (40 minutes on 4 processes under load)
4. `python3 scripts61c/61c2_tests.py`
5. `python3 scripts61c/61c3_figure.py`

These need `results61/remainders.npz` (from `scripts61/610_crops.py`) and `results61b/fits.json`. CPU only.

Deviations from the prereg:
- `61c3_figure.py` was added after the prereg. It only draws figures.
- The build log of step 1 was not saved, because `results61c/` did not exist yet when it ran. Its numbers are in `templates.json` and `composites_meta.json`.
- There are no method deviations.
