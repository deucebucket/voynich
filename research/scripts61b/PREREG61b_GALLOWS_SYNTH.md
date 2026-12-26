> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61b preregistration: gallows f/p as d (8) + staff + bar, by analysis by synthesis (issues #181, #169)

Written and merged before any real Voynich crop (f, p, k, t), null-script letter or named case was fitted. What was run before this was written: the fitter in `scripts61b/lib61b.py` was developed and timed on 24 **pilot** composites built with seed 61990 from the round-61 core crops (12 d + stem + bar/hook, 12 o + stem + bar/hook). Pilot result: 12/12 d composites went to M_d; 11/12 o composites went to M_o or M_loop. The pilot composites are not part of any control below. No meaning is assigned to any glyph. EVA letters are names for shapes.

## Why a redo

Round 61 (`scripts61/REPORT61_GALLOWS_EIGHT.md`) erased the staff band and everything left of it, and compared what was left with the masters. Its positive control failed: real d crops glued to a stem and bar came back as d only 16.6% of the time, because erasing the stem band also erases the part of the loop that crosses the stem. Its raw numbers (f/p remainders S_d 0.50 vs k/t 0.68 vs null letters 0.74; hook forms 0.34, n 9) could not be interpreted. Round 61b erases nothing. It re-draws the **whole** glyph from parts and asks which core part re-draws it best.

## Owner's words (verbatim, as quoted in REPORT61)

> [project hypothesis, see Research Questions in the ledger]

Add-ons, relayed by the coordinator: [project hypothesis, see Research Questions in the ledger] / [project hypothesis, see Research Questions in the ledger].

## Hypothesis

H1: a one-legged gallows f or p is drawn as an 8-shaped d (one loop over another) + a straight staff + a bar or hook on the left. If so, a generative model whose core is the d shape should re-draw f/p better than the same model with an o or a plain loop as its core, and more so than it does for k/t and for stemmed letters of other scripts.

H2 (the "two 8s" add-on): p is drawn as two d's that share a base + staff + flourish.

## Material

- **Crops**: the round-61 whole crops (`results61/remainders.npz`, arrays `ms`/`mb`, in the order of `results61/crops_meta.json`; rebuilt by `scripts61/610_crops.py`). These are the round-28 records re-cut whole with round 30's `crop_gallows` + `clean_patch`. Nothing is erased.
  - f: all with ink (94). p: all with ink (281). No-stem crops are included, because nothing is erased.
  - k and t: a seeded random 400 of each (seed 61101) from the round-61 random samples of 600 that have ink.
  - Null-script letters: the round-61 pool (35 scripts) restricted to the letters where the round-61 stem finder found a stem (status `ok` or `empty`; 789).
- **Templates** (centre lines, from the Zhang-Suen skeleton of the round-45 rasterisation of `results30/v2/glyphs/d.svg` and `o.svg`; a sampled circle for the generic loop). One master per template.
- **Named cases**: f66r margin column m08, m15, m16 (round-61 crops cut from `data56/objects`); f57v ring 3, positions 8 (`m`) and 9 (`f`) in each of the 4 repeats, plus position 3 (`d`) as the reference d of the same ring (round-61 crops, the ones with ink).

## Generative models

Every glyph is scaled to a bounding-box height of 64 px and padded by 12 px. Every model re-draws centre lines only (stroke width is not modelled).

| Model | Core | Core parameters | Stem | Bar/hook | k |
|---|---|---|---|---|---|
| M_d | d master | scale, rotation (±60°), shear (±0.6), x, y | straight segment: bottom x, y, top x, y | circular arc from the stem: start fraction up the stem, start heading (leftwards half-plane, 99°-261°), length, total turn (±180°) | 13 |
| M_o | o master | same 5 | same 4 | same 4 | 13 |
| M_loop | circle (affine => any ellipse) | same 5 | same 4 | same 4 | 13 |
| M_two_d | two d masters side by side, offset dx (0.2-1.0 core heights) along the template x axis, sharing one affine (so the lower circles overlap when dx is small) | 5 + dx | same 4 | same 4 (the flourish) | 14 |
| M_two_o | two o masters, same | 5 + dx | 4 | 4 | 14 |
| M_two_loop | two circles, same | 5 + dx | 4 | 4 | 14 |

Within a family (single or two-core) the parameter counts are equal, so no penalty is needed. M_o and M_loop are close to equivalent by construction (an affine circle is an ellipse; the o master is an imperfect circle). They are therefore treated together as the **loop family** and not separated by any test.

Cost: symmetric truncated chamfer between the model's centre-line points and the target's skeleton, C = 0.5 (mean over model points of the distance to the target skeleton + mean over target skeleton points of the distance to the nearest model point), each distance truncated at 12 px. Lower is better.

Fit (identical for every model and every glyph): 300 seeded random parameter draws within the bounds (half of the stem draws start at the round-61 stem finder's stem when it found one; core draws centred on random ink pixels in the upper 60% of the glyph, scale 0.3-0.7 of the height). The **same draws** are used for the three templates of a family; only the template differs. The 3 best draws are refined by bounded Powell (max 1,500 evaluations each); the best result is kept. Seed per glyph = 610000 + its index in `crops_meta.json`.

Cross-family comparison (single vs two-core, descriptive only): BIC-like score N ln(C^2) + k ln N, N = number of target skeleton points.

## Per-glyph quantities

- **Assignment**: argmin cost among {M_d, M_o, M_loop}; and among {M_two_d, M_two_o, M_two_loop}.
- **d preference** r_d = ln(min(C_o, C_loop) / C_d). Positive = the d core re-draws the glyph better than the best loop core.
- **two-d preference** r_dd = ln(min(C_two_o, C_two_loop) / C_two_d).

## Controls (must pass before any Voynich number is read)

- **PC1 (positive, d)**: the 200 round-61 synthetic d composites (real d crops + synthetic staff + bar/hook, built by `scripts61/610_crops.py`, seed 6106, never fitted before). Pass if at least **80%** are assigned to M_d.
- **PC2 (positive, o)**: the 200 round-61 synthetic o composites. Pass if at least **80%** are assigned to the loop family (M_o or M_loop). M_o alone is reported.
- **PC3 (positive, two d)**: 100 new synthetic p = two real d crops (from the round-61 `core_d` crops) merged with an offset of 0.35-0.80 widths + staff + leftward flourish, built with round 61's `synthetic_p` (`scripts61/616_two_eights.py`), seed 61102. Pass if at least **80%** are assigned to M_two_d among the two-core models.
- **PC4 (positive, two o)**: 100 built the same way from two `core_o` crops (seed 61102 stream). Pass if at least **80%** go to M_two_o or M_two_loop.
- **Discrimination** (reported): synthetic d r_d vs real k/t r_d, label permutation, should give p < 0.001.
- **Negative**: real k/t are the comparison group (they have a staff but are not claimed to contain a d). Their r_d is also compared with the null letters (reported, no direction expected).
- Text controls (Bede, Dante, encrypted Latin, Timm, shuffled Voynich) do not apply to an image measurement. The comparison groups, the synthetic composites and the permutation nulls stand in for them.

If PC1 or PC2 fails, P1 and P2 are **not interpretable**. If PC3 or PC4 fails, P3 is **not interpretable**.

## Tests

- **P1**: mean r_d of f/p > mean r_d of k/t.
- **P2**: mean r_d of f/p > mean r_d of null-script letters.
- **P3**: mean r_dd of p > mean r_dd of k/t.
- One-sided label permutation, B = 10,000, seed 61103. Reported: both means, difference, null mean, null sd, z, ratio, p. Primary family {P1, P2, P3}, Holm at 0.05.
- **Secondary** (own Holm family; cannot rescue a failed primary): f only vs k/t; p only vs k/t; flat-bar f/p vs k/t; hook f/p vs k/t (flat/hook = round-28 eye label `bar`/`hook`, or v101 `u`/`w` for f, the round-61 definition); by hand: f/p of hand h vs k/t of hand h, for hands 1, 2, 3 (hand 5 if it has at least 10 f/p).
- **Descriptive**: assignment shares (M_d / M_o / M_loop and the two-core equivalents) for every group; median costs; p by v101 `g` vs `j`; BIC-like single vs two-core for p and t; the named cases one by one (costs, assignment, r_d, r_dd).

## Verdict rule

- **Supported at the shape level (H1)**: controls PC1 and PC2 pass, P1 and P2 pass Holm, and M_d is the most frequent assignment for f/p, with a higher M_d share than in k/t.
- **Supported (H2)**: PC3 and PC4 pass, P3 passes Holm, and M_two_d is the most frequent two-core assignment for p.
- **Not supported**: controls pass and neither P1 nor P2 passes (H1); P3 does not pass (H2).
- **Partial**: anything in between, with the part stated.
- **Not interpretable**: the relevant controls fail.

## Figure

`results61b/fits.png`: rows of crop | best M_d fit | best M_o fit (fit centre lines drawn over the crop), with examples chosen by seed (not by eye) for f, p, flat-bar, hook, k, t, null letters, synthetic d and o, and every named case.

## Limits stated in advance

- Resolution: x-height about 26-35 px in the darkness maps; crops are rescaled to 64 px high, so fine stroke detail is not available.
- Crops are automatic and not filtered by eye; neighbouring letters joined to a gallows stay in the crop and cost every model the same way, but add noise.
- One master per template. A d master that differs from the scribe's d lowers M_d's fit for everything, including the positive control.
- The fitter can stop in a local minimum. The draws are seeded and shared between templates, so this noise is not biased towards one template.
- k/t have two staffs and the models have one, so k/t fit worse overall. The test compares the d-vs-loop preference, not the absolute cost.
- No meaning is assigned to any glyph; a better M_d fit would say that f/p can be drawn as d + staff + bar, not what they mean.
