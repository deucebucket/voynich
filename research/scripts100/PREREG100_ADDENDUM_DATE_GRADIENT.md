> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 100 addendum 2 (dated exploratory, 2026-11-22): date gradient across dated tiers of the same sign families

Written after PREREG100 (PR #386) was merged and before any tier-level fit was computed. Exploratory: raw numbers with CIs, no Holm, no gate.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

His point: forms printed in the 1620-1720 tables could have circulated in handwriting earlier, so post-period forms are not dropped. They are tested, and they keep the label "post-period form (1620-1720 tables)".

## Tiers

| tier | content | source |
|---|---|---|
| a | Byzantine Greek sign lexica, 10th-11th c. | `data101/greek_alchemical_signs` if it is merged when the run starts; otherwise data99 Dpre (Marc. gr. 299), which is the same tradition |
| a2 | Greek signs copied 1478 | data99 Dlater (BnF gr. 2327) |
| b | Latin zodiac/planet/alchemical forms, c. 1350-1450 | `data101/astro_signs_latin_1350_1550`, if merged |
| c | the same families, 1450-1550 | same set, if merged |
| d | Unicode alchemical + planetary/zodiac (1620-1720 tables) | data32 (`alch_uni` + `planet_apoth`), "post-period form" |

Each tier is capped at 40 signs (seeded draw) and processed like a primary set (k = min(n, 24), R = 20). A tier that is not merged at run time is listed as not available.

## Statistic

Excess gain = observed MDL gain minus the pooled-null mean (lambda 20), per tier.

Null: 200 pooled complexity-matched pseudo-script replicates. 95% CI (Voynich and Latin-minuscule targets): bootstrap over the targets (100 resamples). Each resample refits the observed subsets and 20 of the null replicates on the same resampled targets. The other control targets report the null sd and z only, because of compute limits on a shared machine.

The shape of the gradient is reported in words (flat / peaks at the period tier / rises toward the later forms) and is not read as a date.

## Controls (does a later tier simply fit any script better?)

The same tiers are fitted against other target inventories, each with its own pooled null:
- Latin minuscule (Noto Sans a-z, computed for this addendum);
- the 5 negative-control scripts (Ethiopic, Thai, Tamil, Georgian, Armenian);
- Cherokee.

A tier gradient that also appears for these targets is a property of the sign forms, not of the Voynich glyphs.

## Addition (before any of its distances was computed)

`data101/bastarda_ljs174` (Penn LJS 174 f. 76v, Prague 1401-1404; 38 instances of 20 letter forms) landed during the run. It is used in two ways:
- as its own source set, `bastarda_ljs174`, with the full set-level test of a primary set (outside Holm, exploratory), compared with the null scripts and with the cipher sets;
- as tier b (1350-1450), together with the Latin astro signs if they land.

Note: in this hand round d and round/final s are both 8-like (closed loops stacked). This bears on the Voynich 8 (EVA d), so the pairs of EVA d are reported explicitly.

## Tier sets as run (fixed before the tier fits)

`data101/greek_alchemical_signs` and `data101/astro_signs_latin_1350_1550` were merged before the tier fits started, so they are used.

| Tier | Source | Signs |
|---|---|---|
| a | `data101/greek_alchemical_signs`, the dated signs of Marc. gr. 299 Pl. I (975-1025) | 53, cap 40 |
| a2 | data99 Dlater (1478) | 22 |
| b | astro signs dated before 1450: LJS 226, ca. 1400-1420 | 12 |
| c | astro signs 1450-1550: LJS 215 (1511) and others | 48, cap 40 |
| d | Unicode | 40 drawn |

The bastarda letters (LJS 174, 1401-1404) are letters, not signs of the same families. They get their own row, b2, instead of being mixed into tier b.
