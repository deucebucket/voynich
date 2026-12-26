> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 61b: one-legged gallows f/p as an 8 (EVA d) + staff + bar, by analysis by synthesis (issues #181, #169)

Preregistration: `scripts61b/PREREG61b_GALLOWS_SYNTH.md` (PR #269), merged before any real crop was fitted. The fitter had only been tried on 24 pilot composites (seed 61990), which are not part of any control.

## Verdict

**Not interpretable by the preregistered rule. The raw numbers lean towards d, but they are confounded.**

- **Positive controls.** Two of the four failed the 80% bar:
  - PC1: synthetic d + staff + bar went to M_d in 71% of cases. **Fail.**
  - PC2: synthetic o composites went to the loop family (M_o or M_loop) in 94%. Pass.
  - PC3: synthetic two-d p went to M_two_d in 73%. **Fail.**
  - PC4: synthetic two-o p went to the loop family in 90%. Pass.
  - So H1 (f/p = d + staff + bar) and H2 (p = two d's sharing a base) are both **not interpretable**.
- This is much better than round 61, where d composites came back as d only 16.6% of the time. Fitting the whole glyph keeps the part of the loop that crosses the stem. It still falls short of the bar set in advance.
- **Raw numbers (not evidence):**
  - The d core re-draws f/p better than the best loop core: mean r_d +0.151, with M_d chosen for 74% of f/p.
  - k/t give +0.027 (M_d chosen for 59%). Null-script letters with a stem give -0.178 (32%).
  - P1, P2 and P3 all reach Holm p 0.0003.
- **The main confound** is that M_d also wins for most real k and t (55% and 63%). The d centre line is longer and has two lobes, so it covers extra ink better than a single loop does. That extra ink can be a second leg, a neighbouring letter or a blot. The f/p excess over k/t (+0.12 in r_d, +14 points in M_d share) is real in these data. With the controls failing, though, it cannot be credited to a d inside the sign rather than to "more looped ink right of one staff".
- **Flat bar vs hook.** The round-61 raw pattern reverses:
  - The flat-bar forms the project owner pointed at are the most d-preferring group: r_d +0.256, M_d 82%, n 33.
  - The hook forms cannot be told apart from k/t: r_d +0.072, n 11, Holm 0.27.
- **Named cases:**
  - All three f66r column signs go to M_d, by large margins: m08 r_d +0.50, m15 +0.62, m16 +0.30.
  - f57v ring position 9 (`f`) goes to M_d in repeats 1 and 4. Repeat 4 has r_d +0.65, the strongest of all named cases. Repeats 2 and 3 go to the loop or o core.
  - Position 8 (`m`) goes to M_d in 3 of 4 repeats.
  - The ring's own d (position 3) also goes to M_d in 3 of 4 repeats.

No meaning is assigned to any glyph.

## The project owner's words (verbatim, from REPORT61)

> [project hypothesis, see Research Questions in the ledger]

Add-ons, relayed by the coordinator: [project hypothesis, see Research Questions in the ledger] / [project hypothesis, see Research Questions in the ledger].

## Method (summary; the prereg has the full detail)

- **Crops.** Whole glyphs with no erasure: the round-61 crops, which are the round-28 records re-cut with round 30's `crop_gallows`. Groups:
  - all f (94) and p (281) with ink;
  - a seeded 400 each of k and t;
  - the 789 null-script letters in which the round-61 stem finder found a stem;
  - the 15 named cases.
- **Single-core models (13 parameters each).** Each model has three parts:
  - a core template under an affine map: scale, rotation ±60°, shear, x, y;
  - a straight staff (4 parameters);
  - a circular-arc bar or hook starting from the staff (4 parameters).
  
  The three models differ only in the core: M_d uses the v2 `d` master, M_o the v2 `o` master, and M_loop a circle (which the affine map turns into any ellipse).
- **Two-core models (14 parameters each).** M_two_d, M_two_o and M_two_loop use two copies of the core that share one affine map, plus an offset between them.
- **Cost.** Symmetric centre-line chamfer distance at a glyph height of 64 px, truncated at 12 px.
- **Fitting.** 300 seeded starting draws, shared by all templates in a family, then 3 bounded Powell refinements.
- **Scores.** r_d = ln(min(C_o, C_loop) / C_d), and r_dd is defined the same way for the two-core family. A positive score means the d core fits better.
- **Statistics.** One-sided label permutation with 10,000 permutations (seed 61103), Holm correction.

## Controls

| Control | Required | Result | Pass |
|---|---|---|---|
| PC1 synthetic d + staff + bar/hook (round 61, seed 6106, n 200) -> M_d | ≥ 80% | **71.0%** (bar 72%, hook 70%); o 11.5%, loop 17.5% | **no** |
| PC2 synthetic o composites (n 200) -> M_o or M_loop | ≥ 80% | 94.0% (M_o alone 40%, M_loop 54%) | yes |
| PC3 synthetic two-d p (two real d's + staff + flourish, seed 61102, n 100) -> M_two_d | ≥ 80% | **73%** | **no** |
| PC4 synthetic two-o p (n 100) -> two-core loop family | ≥ 80% | 90% | yes |
| Discrimination: synthetic d r_d vs real k/t | p < 0.001 | 0.251 vs 0.027, z +9.3, p 1e-4 | yes |
| Discrimination: synthetic two-d r_dd vs real k/t | p < 0.001 | 0.156 vs -0.051, z +9.4, p 1e-4 | yes |
| Negative: real k/t vs null letters (no direction expected) | reported | 0.027 vs -0.178, z +12.4 | k/t already lean towards d |

The negative row is the core problem. Real k/t, which nobody claims contain a d, go to M_d 59% of the time. The d core beats the loop core much more often on k/t than on stemmed letters from other scripts. So the d template has a built-in advantage on Voynich gallows-like ink. Against that advantage, a 71% hit rate on true d composites does not separate the models well enough to call an individual glyph.

## Primary tests (reported; not interpretable because PC1 and PC3 failed)

| Test | Group mean | Comparison mean | Diff | Null sd | z | Ratio | p | Holm |
|---|---|---|---|---|---|---|---|---|
| P1 r_d: f/p vs k/t | 0.151 (n 375) | 0.027 (n 800) | +0.124 | 0.016 | +7.8 | 5.5 | 1e-4 | 0.0003 |
| P2 r_d: f/p vs null letters | 0.151 | -0.178 (n 789) | +0.329 | 0.024 | +13.8 | n/a | 1e-4 | 0.0003 |
| P3 r_dd: p vs k/t | 0.029 (n 281) | -0.051 (n 800) | +0.080 | 0.013 | +6.2 | n/a | 1e-4 | 0.0003 |

## Assignment shares (descriptive)

| Group | n | M_d | M_o | M_loop | mean r_d | M_two_d | M_two_o | M_two_loop | mean r_dd |
|---|---|---|---|---|---|---|---|---|---|
| f | 94 | 0.78 | 0.15 | 0.07 | +0.166 | 0.46 | 0.36 | 0.18 | -0.017 |
| p | 281 | 0.72 | 0.20 | 0.08 | +0.146 | 0.59 | 0.29 | 0.12 | +0.029 |
| f/p flat bar | 33 | **0.82** | 0.15 | 0.03 | **+0.256** | 0.30 | 0.52 | 0.18 | -0.043 |
| f/p hook | 11 | 0.55 | 0.36 | 0.09 | +0.072 | 0.55 | 0.36 | 0.09 | +0.056 |
| p, v101 `g` | 88 | 0.69 | 0.20 | 0.10 | +0.116 | 0.55 | 0.30 | 0.16 | +0.009 |
| p, v101 `j` | 75 | 0.79 | 0.15 | 0.07 | +0.217 | 0.64 | 0.24 | 0.12 | +0.061 |
| k | 400 | 0.55 | 0.22 | 0.23 | +0.004 | 0.40 | 0.31 | 0.29 | -0.068 |
| t | 400 | 0.63 | 0.24 | 0.13 | +0.050 | 0.43 | 0.36 | 0.22 | -0.034 |
| null letters (stemmed) | 789 | 0.32 | 0.43 | 0.25 | -0.178 | 0.41 | 0.36 | 0.23 | -0.085 |
| synthetic d | 200 | 0.71 | 0.12 | 0.18 | +0.251 | | | | |
| synthetic o | 200 | 0.06 | 0.40 | 0.54 | -0.654 | | | | |
| synthetic two-d p | 100 | 0.68 | 0.23 | 0.09 | +0.057 | 0.73 | 0.11 | 0.16 | +0.156 |
| synthetic two-o p | 100 | 0.13 | 0.36 | 0.51 | -0.336 | 0.10 | 0.43 | 0.47 | -0.458 |

- **Median chamfer cost (px):** f/p M_d 1.59, M_o 1.89, M_loop 2.01; k/t 1.82, 2.03, 2.14.
- **Single core vs two cores (BIC-like):** two cores fit better for 38% of p, 47% of t and 83% of the synthetic two-d p. Real p do not look more "two-core" than t do.
- **Where f/p sit:** their mean r_d (+0.151) is between k/t (+0.027) and the synthetic d composites (+0.251). The flat-bar subgroup (+0.256) reaches the synthetic-composite level.

## Secondary tests (own Holm family; reported, cannot rescue the primary)

| Split | n | mean r_d | k/t comparison | z | Holm |
|---|---|---|---|---|---|
| f only | 94 | 0.166 | 0.027 | +5.3 | 0.0008 |
| p only | 281 | 0.146 | 0.027 | +7.1 | 0.0008 |
| flat bar (eye `bar` or v101 `u`) | 33 | 0.256 | 0.027 | +5.5 | 0.0008 |
| hook (eye `hook` or v101 `w`) | 11 | 0.072 | 0.027 | +0.6 | 0.27 |
| hand 1 (vs k/t of hand 1) | 168 | 0.142 | 0.031 (n 446) | +5.1 | 0.0008 |
| hand 2 | 153 | 0.167 | 0.029 (n 253) | +5.5 | 0.0008 |
| hand 3 | 43 | 0.130 | 0.019 (n 66) | +2.1 | 0.047 |
| hand 5 | 11 | 0.135 | -0.016 (n 35) | +1.8 | 0.067 |

The raw direction is the same in every hand. Round 61 found the hook forms the most d-like in its raw numbers. With whole-glyph fitting that pattern does not hold: the hook forms are the least d-preferring of the f/p splits.

## Named cases

| Case | C_d | C_o | C_loop | Best single | r_d | Best two-core | r_dd |
|---|---|---|---|---|---|---|---|
| f66r m08 | 0.88 | 1.45 | 1.53 | **d** | +0.50 | two_o | -0.01 |
| f66r m15 | 0.84 | 1.57 | 1.64 | **d** | +0.62 | two_d | +0.09 |
| f66r m16 | 1.31 | 1.85 | 1.77 | **d** | +0.30 | two_o | -0.06 |
| f57v ring 3, r1 pos 9 (f) | 1.90 | 2.94 | 2.55 | **d** | +0.29 | two_d | +0.06 |
| r2 pos 9 (f) | 2.51 | 4.79 | 2.08 | loop | -0.19 | two_d | +0.01 |
| r3 pos 9 (f) | 3.05 | 1.66 | 2.54 | o | -0.61 | two_o | -0.44 |
| r4 pos 9 (f) | 0.87 | 1.72 | 1.67 | **d** | +0.65 | two_d | +0.11 |
| r1 pos 8 (m) | 1.71 | 2.43 | 2.81 | d | +0.35 | two_loop | -0.12 |
| r2 pos 8 (m) | 1.09 | 1.50 | 1.43 | d | +0.27 | two_d | +0.20 |
| r3 pos 8 (m) | 1.76 | 1.58 | 2.22 | o | -0.11 | two_loop | -0.30 |
| r4 pos 8 (m) | 1.57 | 2.33 | 2.37 | d | +0.40 | two_loop | -0.04 |
| r1 pos 3 (d, reference) | 1.24 | 2.61 | 2.32 | d | +0.62 | two_o | -0.31 |
| r2 pos 3 (d) | 1.02 | 1.42 | 1.09 | d | +0.07 | two_o | -0.06 |
| r3 pos 3 (d) | 1.58 | 1.62 | 1.21 | loop | -0.27 | two_loop | -0.15 |
| r4 pos 3 (d) | 1.18 | 1.88 | 1.65 | d | +0.34 | two_d | +0.11 |

Round 61 picked out the repeat-4 position-9 sign after the project owner chose it. It has the lowest M_d cost of any named case. The same position in repeat 3 goes against d. All named cases are descriptive, and some were picked after looking.

## Figure

![fits](../results61b/fits.png)

`results61b/fits.png` shows, per example: crop | best M_d fit | best M_o fit.
- Colours: red is the core, blue the staff, green the bar. `*` marks the best of d/o/loop.
- Examples were chosen by seed 61104, not by eye. Every named case is included.
- The k and t rows show the confound: the second lobe of the d template lands on the second leg or on neighbouring ink.

## Limits

- **The controls failed.** At 64 px height and with one master per template, the d centre line has a generic advantage on any ink with more than one loop or stroke right of a staff. The k/t comparison group carries that advantage too, which partly cancels it. The preregistered 80% assignment bar was still not met, so no claim is made.
- **Automatic crops.** Neighbours and blots stay in the crops (see the k, t and null rows of the figure), and they favour the larger template.
- **M_o and M_loop are nearly the same model by construction.** They are treated as one family, as preregistered.
- **Local minima.** The optimiser can stop in a local minimum. The starting draws are seeded and shared across templates, but the d template has more structure for the optimiser to lock onto.
- **Small subgroups.** Flat bar has n 33 and hook n 11. The eye labels come from round 28.
- **What would make this interpretable:** a decision rule calibrated on the synthetic composites and on k/t (for example a threshold on r_d), tested on held-out data and preregistered, and a second d master made by registering and averaging real d crops. This would need a new preregistration.
- **No meanings.** A better M_d fit would only say that the sign can be drawn as d + staff + bar.

## Reproduce

1. `python3 scripts61/610_crops.py`, only if `results61/remainders.npz` is missing.
2. `python3 scripts61b/61b0_fit.py` (about 70 minutes on 15 cores, run under load).
3. `python3 scripts61b/61b1_tests.py`
4. `python3 scripts61b/61b2_figure.py`

CPU only. Outputs: `results61b/fits.json`, `tests.json`, `synth_two.npz`, `fits.png` and the logs.

Deviations from the prereg: none in method.
