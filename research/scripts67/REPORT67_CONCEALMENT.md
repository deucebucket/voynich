> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 67: rubbed figure regions and a selective-concealment vocabulary test (issues #95, #173)

Preregistered in `scripts67/PREREG67_CONCEALMENT.md` (PR #277, merged before any tagging or measurement). No meaning is assigned to any figure, region, object, word or glyph. Anatomical terms only name body regions.

## Verdict

- **Targeted rubbing of pelvic or chest regions: not supported.** No preregistered test passes. Chest (A2, 92 usable figures): the chest region is not hazier than the figure's other body regions on the scan (z +0.05, p 0.47) although planted erasure is found in 30/30 seeds and random patches are clean (0/30). The preregistered pelvis test (A1) is **not interpretable**: only 43 usable figures, planted erasure found in 19/30 seeds (needed 27), and the localisation audit failed (the pelvis patch covered the pubic area in 9 of 40 figures, needed 24); its value is anyway in the wrong direction (z -1.59, p 0.96). Exploratory reruns (raw patch haze, 156-314 figures, positive control 30/30, and the thigh patch where the crotch actually falls) all put the target region *below* the figure's other regions: chest z -2.24, pelvis z -1.62, crotch/thigh z -2.84. No excess anywhere. The project owner's f76v figure sits at the 40th percentile (pelvis) / 43rd (crotch). By-eye "rubbed" tags are unreliable (kappa 0.05).
- **Concealment vocabulary: not supported; all four measures go the wrong way.** Bath/biological pages vs the other hand-2 Currier-B pages: *fewer* unique words (V1 0.090 vs 0.123, z -3.78), fewer rare words (V2 z -4.04), fewer odd glyphs (V3 z -3.45), slightly fewer one-glyph variants of common words (V4 z -1.06). None passes Holm. The preregistered positive controls failed (below), so V1-V4 are **uninformative as tests** by the preregistered rule; an exploratory power check shows that variable one-glyph spellings covering 6% of bath tokens give V4 z +4.3 (30/30 seeds p < 0.01), while the Voynich value is z -1.06.
- **Real-text calibration:** in *The Works of Aristotle* (pseudo-Aristotle, PG #12699), the sensitive sections (Masterpiece, Midwife) barely differ from the neutral ones on V1, V2, V4 (z +1.32, +0.05, -1.49): in this openly printed compendium a sensitive subject alone does not move these statistics.
- **Inventory (descriptive):** 394 bath objects (117 pipe features, 75 containers, 35 other objects, 30 held objects); shape words tube 38, ring 37, funnel 7, lobe 6, branch 4, horn 2, bulb 2, bag 1. No organ identification is made. The blind tagger marked no figure with drawn male genitals; by eye at least two Gemini figures (f72r2_m15, the figure in the project owner's crop, and f72r2_m01) have a hanging form drawn between the legs, so the blind tag misses them.

## Owner's words (verbatim)

Issue #95, the project owner, with a crop from the f71v/f72r zodiac: [project hypothesis, see Research Questions in the ledger]

Issue #173, the project owner (f76v): [project hypothesis, see Research Questions in the ledger]

Workshop (`var/workshop.db`, opened `?mode=ro`): the project owner's anatomical tag on page 71v-and-72r at (0.220, 0.529).

## Test 1: rubbed regions on figures

**Material.** 533 figures: 232 bath figures on 19 pages (frozen copy of round-66 pass-1 boxes, `data67/figures_bath_snapshot.json`) and 301 zodiac figures (round 64). Six region patches along the head-body axis (head, chest, abdomen, pelvis, thigh, lower leg). Measure **haze** = mean darkening of L* below the local vellum over non-ink, unpainted pixels (clipped at 45), minus the same for a side patch at the same height (D). Null: which of the five body regions is the target is relabelled within each figure (10,000 draws).

**Blind visibility tags** (one fresh agent on 533 shuffled coded tiles, a second on a seeded 20% = 107): kappa pelvis-visible 0.96, chest-visible 0.60, breasts 0.45, any-rubbed 0.05 (pass 2 marked 29 of 107 figures rubbed all over, pass 1 only 9 figures in all: the rubbed tag is unreliable). Pelvis visible: 242 figures (bath 42, zodiac 200); chest visible 474.

**Preregistered tests (Holm family of 6, alpha 0.01).**

| test | figures | statistic (L*) | null mean ± sd | z | p | 30-seed z | positive control (planted erasure, p<0.01) | negative control (random patches, p<0.05) | localisation audit |
|---|---|---|---|---|---|---|---|---|---|
| A1 pelvis | 43 of 242 visible | -0.614 | 0.002 ± 0.387 | -1.59 | 0.965 | -1.58 ± 0.04 | **19/30 (needs 27): fails** | 2/30 (≤4 ok) | **9/40 (needs 24): fails** |
| A2 chest | 92 of 474 visible | +0.018 | -0.001 ± 0.396 | +0.05 | 0.474 | +0.04 ± 0.03 | 30/30 ok | 0/30 ok | 31/40 ok |

Weak plant (blend 25%, 10% of figures): 0/30 for both, so only a strong local smudge on a quarter of figures is within reach. Sections: A1 bath z -1.66 (n 16), zodiac -0.12 (n 27); A2 bath +0.41 (n 53), zodiac -0.96 (n 39). Ink-share version (two-sided): A1 p 0.26, A2 p 0.71. A3 (zodiac nude vs clothed) had only 3 clothed figures with complete data (p 0.86): uninformative.

**Why A1 failed.** The background rule (side patch outside every figure box) left the side patch missing in about 60% of regions on crowded pages, and the audit sheet (`results67/audit_sheet.png`, count in `data67/audit_counts.json`) shows the 0.52 h "pelvis" patch on the lower belly; the pubic/crotch area falls mostly in the 0.65 h "thigh" patch (the two-point model underestimates figure height).

**Exploratory, not preregistered** (`672b_abrasion_explore.py`: raw patch haze, no side patch; the within-figure relabelling holds page position roughly fixed):

| target | figures | z | p | bath z | zodiac z | planted erasure | random patches |
|---|---|---|---|---|---|---|---|
| chest | 314 | -2.24 | 0.99 | -2.12 | -0.69 | 30/30 | 3/30 |
| pelvis (0.52 h) | 156 | -1.62 | 0.96 | -2.31 | +0.24 | 30/30 | 3/30 |
| crotch = thigh patch (0.65 h) | 156 | -2.84 | 0.9994 | -1.10 | -3.15 | not planted | 2/30 |

Mean raw haze, pelvis-visible figures: chest 5.49, abdomen 5.77, pelvis 5.25, thigh 5.12, leg 5.51. In the side-subtracted profile (figure panel a) head and legs are the haziest regions: consistent with wear and denser drawn lines at the extremities, not at the body centre.

**The project owner's figures (anecdotal).**

| figure | blind tags (pass 1) | raw haze head / chest / abdomen / pelvis / thigh / leg | pelvis contrast percentile | crotch/thigh percentile |
|---|---|---|---|---|
| f76v_F2 (woman with the red object, round 26) | pelvis visible, breasts drawn, rubbed none | 9.9 / 8.1 / 9.8 / 7.0 / 7.1 / 5.9 | 40th | 43rd |
| f72r2_m15 (Gemini, middle ring; matched by eye to the project owner's crop) | breasts not_drawn (tagger), male not_drawn | 5.1 / 4.5 / 3.9 / 3.4 / 4.0 / 3.7 | 44th | 63rd |
| f72r2_m01 (Gemini; second figure with a hanging form) | breasts not_drawn | - / 3.0 / 4.3 / 3.9 / 4.3 / 4.1 | 65th | 71st |

The project owner's workshop pin (0.220, 0.529) falls on empty vellum inside f71v, in no figure box; the figure of his crop (`docs/ideas/img/f71v-72r-figure-genital-detail.jpg`: long hair, hand on hip, star held up) matches f72r2_m15 by eye, the Gemini figure Stolfi discusses. On the f76v woman, the soft grey patch noted in round 26 does not stand out on this measure: her whole figure is hazy (head 9.9) and her pelvis/thigh patches are *less* hazy than her head and abdomen.

## Test 2: concealment vocabulary

Units: hand-2 Currier-B pages of `voynich_running` (corpus 10b): 19 biological pages (6,259 tokens) vs 27 other pages (herbal B, text-only, cosmological B; 4,587 tokens). Frequencies over the whole running corpus; null = page labels permuted 10,000 times.

| measure | bath rate | other hand-2 B | z | p | 30-seed z | natural ceiling (95th pct of 60 Bede/Dante contiguous blocks) | Works of Aristotle sensitive vs neutral z |
|---|---|---|---|---|---|---|---|
| V1 unique words | 0.0898 | 0.1227 | -3.78 | 1.00 | -3.71 ± 0.08 | +2.11 | +1.32 |
| V2 freq ≤ 3 | 0.1416 | 0.1925 | -4.04 | 1.00 | -3.99 ± 0.08 | +1.74 | +0.05 |
| V3 odd glyphs (unit share < 0.002) | 0.0063 | 0.0117 | -3.45 | 0.9999 | -3.46 ± 0.06 | +1.61 | -8.18 |
| V4 rare one-glyph variants of words with freq ≥ 20 | 0.0738 | 0.0796 | -1.06 | 0.85 | -1.07 ± 0.04 | +1.93 | -1.49 |

Holm over A1, A2, V1-V4: nothing passes (smallest raw p 0.47).

**Controls.**

| control | V1 z | V2 z | V3 z | V4 z |
|---|---|---|---|---|
| Bede offset 0 (bath positions) | +0.76 | +0.53 | -1.31 | -2.23 |
| encrypted Bede (identical by construction) | +0.76 | +0.53 | -1.31 | -2.23 |
| Timm generator, seeds 67001 / 67002 / 67003 | -0.13 / +0.76 / +0.63 | +0.18 / +1.40 / +0.57 | no odd glyphs | -0.21 / -0.38 / -0.21 |
| Voynich shuffled within page (identical at page level by construction) | -3.78 | -4.04 | -3.45 | -1.06 |
| Voynich tokens shuffled across all hand-2 B pages | +0.96 | +1.51 | -0.59 | +0.50 |
| calibration median, 60 natural blocks | -0.26 | -0.23 | +0.25 | +0.13 |

The across-page shuffle removes the effect as expected; natural blocks stay within about ±2.5.

**Preregistered positive controls failed.** Planting 4 *fixed* variants per type: Voynich (30 types of rank 20-200, 30 seeds) detected 0/30 on every measure; Bede 0/30 on V1-V3 and 29/30 on V4; Works of Aristotle (30 listed words, 1,755 occurrences) raised z by at most 0.21. A rank-20-200 type occurs dozens of times, so each of its 4 variants is itself frequent: it is neither unique nor rare (nor, on the Voynich side, a rare neighbour of a common word). By the preregistered rule V1-V4 are therefore **uninformative as tests**; the observed (all negative) directions are reported as they are.

**Exploratory power check** (`673b_vocab_power.py`: every replaced occurrence gets its own fresh one-unit variant, i.e. the sensitive word is spelled differently each time; same 30 types, 30 seeds):

| text | share of S tokens replaced | V1 median z (n p<0.01) | V2 | V4 |
|---|---|---|---|---|
| Voynich, all occurrences | 6.2% | +1.98 (11/30) | +0.41 (1/30) | **+4.27 (30/30)** |
| Voynich, 25% of occurrences | 1.5% | -2.23 (0) | -3.08 (0) | +1.52 (0) |
| Bede, all occurrences | 3.0% | +2.07 (1) | +1.62 (0) | **+4.47 (30/30)** |
| Works of Aristotle, 30 listed words, all | 2.3% | **+5.79 (30)** | **+4.10 (30)** | **+6.16 (30)** |
| Works of Aristotle, 25% | 0.6% | **+4.00 (30)** | +1.77 (0) | **+5.30 (30)** |

So V4 would show variable one-glyph spellings at about 3-6% of bath tokens (and in a text as long as the Works of Aristotle, at under 1%); a thinner layer in the Voynich bath pages (1.5%) would not be seen. On V1/V2 the Voynich bath section starts so far below its hand-2 neighbours (z -3.8, -4.0) that a plant of this size does not lift it above zero.

## Test 3: inventory (descriptive)

- Bath objects (`data56`, 394): tube_pipe 117, worn_item 107, container 75, other_object 35, held_object 30, margin_sign 15, coloured_mark 9, red_mark 3, star 3. Commonest subtypes: hair band/crown 47, tub 26, crown 15, headcloth 14, open pipe end 13, spout 11. Shape words in pipe/container/held/other descriptions: tube 38, ring 37, funnel 7, lobe 6, branch 4, horn 2, bulb 2, bag 1, coil 2, bulge 0, flask 0 (full list with boxes in `results67/inventory.json`). The f76v entries include the "two-lobed red object" (round 26: two curved red sides, dotted centre line, two rounded ends); round 26's comparison sheet (Muscio-type uterus drawings, instruments) is the existing visual comparison; no new identification is made here.
- Blind sex-characteristic tags (pass 1): bath breasts drawn 180 / not drawn 7 / unclear 45, male genitalia drawn 0; zodiac breasts drawn 187 / not drawn 10 / unclear 104, male genitalia drawn 0. Breasts kappa 0.45; the genitalia tag missed at least two figures with a hanging form between the legs (f72r2_m15, f72r2_m01, by eye). The 17 figures tagged "chest in view, no breasts drawn" are listed in `inventory.json` (zodiac 10, bath 7). Stolfi's notes (issue #95) already flag f72r2 and some f72v2 figures as of unclear sex. The #95 position test of 'both'/'male' figures was not run: the blind genitalia tag is not good enough to carry it.

## Limits

- The region geometry is a two-point body model; it put the pelvis patch too high and side patches were often missing on crowded pages, so the preregistered pelvis test is not interpretable and the exploratory reruns were chosen after seeing the preregistered run.
- Haze is what survives on one scan: rubbing, smudging, drawn shading, stains and retouching all raise it; clean scraping may lower it. The positive control simulates a grey smudge only.
- Blind tags were fast agent passes; pelvis visibility is reliable, the rubbed and male-genitalia tags are not.
- Text side: section and subject cannot be separated inside one Voynich scribe; the negative bath z values most likely reflect a repetitive, formulaic section vocabulary (cf. the bath section as the most list-like unit in earlier rounds), not evidence about concealment either way. The Works of Aristotle is an openly printed English compendium (a topic-shift control, not a concealment control); no public-domain Latin *Trotula* transcription was found (CELT's Latin edition is restricted).

## Files

`scripts67/lib67.py`, `670_tiles.py`, `671_measure.py`, `672_abrasion.py`, `672b_abrasion_explore.py` (exploratory), `673_vocab.py`, `673b_vocab_power.py` (exploratory), `674_inventory.py`, `675_figure.py`. Data: `data67/figures_bath_snapshot.json`, `data67/TAG_BRIEF.md`, `data67/tile_key.json`, `data67/tags_pass1.txt`, `data67/tags_pass2.txt`, `data67/audit_counts.json`, `data67/raw/salmon_aristotle_pg12699.txt` (PG #12699, public domain). Results: `results67/patches.json`, `patches_random.json`, `abrasion.json`, `abrasion_explore.json`, `audit_sheet.png`, `audit_order.json`, `vocab.json`, `vocab_power.json`, `inventory.json`, `abrasion.png`. Tile sheets (not committed): `var/round67/sheets/`.

![round 67](../results67/abrasion.png)
