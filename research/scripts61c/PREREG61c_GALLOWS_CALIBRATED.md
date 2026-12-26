> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61c preregistration: gallows f/p as d (8) + staff + bar, with a calibrated decision rule (issues #181, #169)

Written and merged before any real f, p, k or t crop or named case is fitted with the round-61c templates. No meaning is assigned to any glyph. EVA letters are names for shapes.

## What was run before this was written

- `scripts61c/61c0_build.py`: the page split, the real d / o crop pools, the two real-crop templates, and all composites (calibration, held-out and pilot). Outputs are in `results61c/` (`split.json`, `templates.npz`, `templates.json`, `templates.png`, `composites.npz`, `composites_meta.json`). No gallows crop was used.
- `scripts61c/61c1_fit.py pilot`: the four models fitted to the **60 pilot composites only** (seed 61290; 20 d, 20 o, 20 two-lobe, built from calibration-page crops not used for the templates or for the calibration composites). The pilot composites are not part of any control.
- Pilot result, with the share of composites with m > 0 (m is defined below): d composites 0.50, o composites 0.15, two-lobe composites 0.15.
- Two fitter changes were tried on the pilot and then dropped. They are not used.
  - More local refinements (6 Powell runs, 3,000 evaluations): d 0.50, o 0.15, two-lobe 0.15.
  - A 96 px glyph height: d 0.60, o 0.25, two-lobe 0.20.
- **The pilot therefore suggests PC1 below may fail.** This preregistration does not change the bar to fit the pilot. The fitter stays exactly as in round 61b.

## Why a third try

Round 61b (`scripts61b/REPORT61b_GALLOWS_SYNTH.md`) was not interpretable:
- Its d composites went to M_d only 71% of the time (the bar was 80%).
- Real k/t also leaned towards d (59%), because the two lobes of the d master soak up extra ink.

Its report recommended two fixes, and both are made here:
1. a decision threshold, preregistered, calibrated on composites and k/t, and tested on held-out data;
2. a d template averaged from real d crops.

Two further changes are made:
3. o is rebuilt the same way, so the d and o cores are matched in ink weight and stroke width;
4. a generic two-lobe core is added, so that a d call has to beat a plain two-lobed blob, not just a single loop.

## Owner's words (verbatim, from `scripts61/REPORT61_GALLOWS_EIGHT.md`)

> [project hypothesis, see Research Questions in the ledger]

Add-ons, relayed by the coordinator: [project hypothesis, see Research Questions in the ledger] / [project hypothesis, see Research Questions in the ledger].

## Material

- **Page split (seed 61201).** The 90 pages that carry round-28 gallows records or round-30 aligned crops are split in half within each hand. A page's hand is the most common hand of its gallows records. This gives 46 calibration pages and 44 held-out pages (`results61c/split.json`). Every crop takes the split of its page.
- **Real d / o crops.** These are round-30 aligned 1:1 records (`results30/work/aligned.json`), cut with `crop_aligned` and `clean_patch`, using the round-61 filter: one connected component, height 0.5-1.6 x-height, width 0.4-1.6 x-height. They are taken in a seeded order (seed 61202) per unit and split:
  - calibration pages: 320 crops each of d and o;
  - held-out pages: 100 each.
- **Templates (calibration crops 1-200 only).** `d_real` and `o_real` are built with round 30's canon routine (`tools/glyphs/eva_canon.build_master`), run twice:
  - Pass 1 ranks the crops with no reference shape.
  - Pass 2 ranks them by agreement with the pass-1 master.
  - Each pass keeps the top 50 and registers them (translation, then ECC euclidean motion over a scale grid, twice).
  - The template is the pixel majority, i.e. a registered median.

  Mean IoU of the kept crops with their master: d 0.75, o 0.81. The centre line is the Zhang-Suen skeleton of the master, with one point per 1/70 of the height. That gives 130 points for d and 72 for o (`results61c/templates.png`). Both cores come out of the same pipeline, so stroke width and ink weight are matched.
- **Loop core.** The circle of round 61b. The affine map turns it into an ellipse.
- **Generic two-lobe core.** Two equal circles (diameter 0.5) stacked vertically and touching, total height 1. It uses the same 5 affine core parameters as d. All single-core models therefore have 13 parameters (core 5, staff 4, bar/hook 4), as in round 61b.
- **Composites.** Built with round 61's `composite` (real core + synthetic staff + bar or hook; bar and hook alternate), 100 per kind per split:
  - *d composites*: a real d crop.
  - *o composites*: a real o crop.
  - *two-lobe composites*: a generic two-lobed shape with the height, width and stroke width of a real d crop. It is drawn as two ellipses: upper:lower height U(0.6, 1.0), widths U(0.7, 1.0), horizontal offset ±0.15 of the width, overlap -0.05 to 0.10 of the height.
  - Calibration composites (seed 61203) use calibration crops 201-300, which are not in any template. Held-out composites (seed 61204) use the held-out crops, which are not in any template.
- **Real items.** These are the round-61b items: all f (94) and p (281) with ink, the seeded 400 k + 400 t, and the 15 named cases (f66r m08, m15 and m16; f57v ring 3 positions 3, 8 and 9 in each repeat). Their split follows their page. The named cases have no split and are only described.

## Fitting

- The fitter, cost and parameter bounds are those of `scripts61b/lib61b.py`, unchanged: glyph height 64 px, symmetric centre-line chamfer truncated at 12 px, 300 seeded draws shared by every core, and the 3 best draws refined by bounded Powell (1,500 evaluations).
- Real items use their round-61b seed (610000 + index), so their draws are identical to round 61b. Their loop-core fit (and the 61b master d / o fits, kept for description) is therefore copied from `results61b/fits.json`.
- A determinism check refits the loop core for 12 seeded real items and reports the largest difference.
- Composites use seed 6120000 + their index.

## Decision score and calibration

- **Score.** m = ln( min(C_o_real, C_loop, C_two_lobe) / C_d_real ). A glyph is **d-called** if m > θ, i.e. the real-d core beats both the loop family and the generic two-lobe core by the calibrated margin.
- **Calibration (calibration split only).**
  - Positives: the calibration d composites.
  - Negatives: the calibration o composites, the calibration two-lobe composites, and the real k and t on calibration pages.
  - θ maximises J(θ) = TPR(d composites) − max(FPR(o composites), FPR(two-lobe composites), FPR(k/t)) over the grid −1.000 to 1.000 in steps of 0.005. If several θ tie, the middle one of the maximising set is used.
  - θ is then **fixed** and applied once to the held-out split and to the named cases.

## Controls (held-out composites; all three must pass before any Voynich number counts)

| Control | Required |
|---|---|
| PC1: held-out d composites d-called | ≥ 80% |
| PC2: held-out o composites not d-called | ≥ 80% |
| PC3: held-out two-lobe composites not d-called | ≥ 80% |

- Each rate is reported with a Wilson 95% interval.
- Also reported: PC1 for bar and hook separately, the best-fitting model per composite kind, and the d-call rate of held-out k/t. The k/t rate is not a pass condition, because k/t are the comparison group.
- Text controls (Bede, Dante, encrypted Latin, Timm, shuffled Voynich) do not apply to an image measurement. The composites, the k/t comparison group and the permutation nulls stand in for them.

## Primary test

**P1.** Among held-out items of hands 1, 2, 3 and 5, is the d-call rate of f/p higher than that of k/t?
- Statistic: the Mantel-Haenszel-weighted difference in d-call rate (f/p minus k/t) across hands, with weight n_fp n_kt / (n_fp + n_kt).
- Null: f/p vs k/t labels permuted **within hand**, B = 10,000, seed 61205, one-sided.
- Reported: both rates, difference, null mean, null sd, z, ratio and p.

## Secondary (own Holm family; cannot rescue a failed control or P1)

- **S1.** Flat-bar vs hook among held-out f/p: d-call rate, flat > hook, within-hand permutation. Style is the round-28 eye label `bar` / `hook`, or v101 `u` / `w` for f, as in round 61. Items labelled both are left out.
- **S2.** Held-out flat-bar f/p vs held-out k/t.
- **S3.** Held-out hook f/p vs held-out k/t.
- **S4.** Mean m (continuous) of held-out f/p vs k/t.

## Secondary question Q2 (own controls; reported, cannot rescue P1)

- Q2 asks whether there is a two-lobed core of any kind, rather than a d specifically. Score: m2 = ln( min(C_o_real, C_loop) / min(C_d_real, C_two_lobe) ).
- Calibration: θ2 maximises TPR(calibration d + two-lobe composites) − FPR(calibration o composites). k/t are not used here, because k and t have two loops themselves.
- Controls: held-out d and two-lobe composites called two-lobe ≥ 80% each, and held-out o composites not called ≥ 80%.
- Test: held-out f/p vs k/t called-two-lobe rate, with the same within-hand permutation.

## Descriptive

- d-call rate, mean m and best model for f, p, k and t, flat, hook, and per hand. This is given for the held-out split and for all items.
  - For f/p, the calibration-page items were not used by the calibration, but they are labelled descriptive.
  - For k/t, the calibration-page items were used, so only the held-out k/t rate is clean.
- Median costs.
- The real-crop d template vs the round-61b master on the same items: median cost, and the share where d_real fits better.
- Named cases one by one: costs, best model, m and d-call. Some of these were picked after looking, so they are descriptive only.

## Verdict rule

- If PC1, PC2 or PC3 fails: **not interpretable**. P1 is still reported, as raw numbers only.
- If the controls pass and P1 has p < 0.05 with a positive difference: **supported at the shape level**. This means f/p are d-called more often than k/t of the same hands. It says the sign can be drawn as d + staff + bar more often than a k/t can. It does not say what the sign means.
- If the controls pass and P1 has p ≥ 0.05: **not supported**.

## Limits stated in advance

- At a glyph height of 64 px, real d cores are about 20 px high, and many d crops have filled lobes. The pilot suggests that the d-specific shape may be hard to tell from a generic two-lobed shape at this scale.
- Automatic crops keep neighbours and blots.
- Flat and hook subgroups are small (held-out flat 11, hook 6).
- One template per core.

## Reproduce

1. `python3 scripts61c/61c0_build.py` (about 2 minutes)
2. `python3 scripts61c/61c1_fit.py pilot`
3. `python3 scripts61c/61c1_fit.py main` (about 1 hour on 4 processes)
4. `python3 scripts61c/61c2_tests.py`

CPU only, nice -n 10, 4 processes.
