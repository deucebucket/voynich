> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 67 preregistration: rubbed figure regions and a selective-concealment vocabulary test (issues #95, #173)

Written and merged before any figure is tagged, any patch is measured and any vocabulary statistic is computed. No meaning is assigned to any figure, region, object, word or glyph. "Holds" means only that a number differs from the stated nulls and passes the stated controls. Wording about anatomy is descriptive and clinical.

Disclosure: before writing this the author had seen the round-26 f76v crops and README (`results26/f76v_object/`, incl. `crop_f76v_pelvic.jpg`), the project owner's workshop notes on f76v and his anatomical tag on 71v-and-72r, the section headings of the genre control text (below) and the per-section token counts of the Voynich running text. No abrasion value, region value or vocabulary statistic has been computed.

## Owner's words (verbatim)

Issue #95, the project owner, with a crop from the f71v/f72r zodiac: [project hypothesis, see Research Questions in the ledger]

Issue #173, the project owner (f76v): [project hypothesis, see Research Questions in the ledger]

Issue #173, the project owner: [project hypothesis, see Research Questions in the ledger] (round 36 tested the register layout; not retested here.)

Workshop (`var/workshop.db`, read-only): the project owner's anatomical tag on page 71v-and-72r at (0.220, 0.529).

## Material

- Images: `library/manuscripts/voynich/source/*.jpg` (the images the workshop serves), full resolution.
- Bath figures: `data67/figures_bath_snapshot.json`, a frozen copy (sha256 of each source recorded) of the round-66 pass-1 figure boxes, head points and body centres (`data66/network_<page>.json`, 232 figures on 19 pages, taken 2026-11-21 14:25). Round 66 owns the originals; round 67 never edits them.
- Zodiac figures: `data64/inventory_<panel>.json` (301 figures: box, head point, body centre incl. tub, pixels) and the round-64 clothing tag (`data64/figures_pass1.json`: nude / clothed / unclear).
- Objects: `data56/objects/index.json` (section `bath`, 394 entries).
- Voynich text: `data10/corpora10b.json`, view `voynich_running` (labels removed), via `scripts10/lib10.py`.
- Controls: `latin_bede`, `italian_dante` (data10), substitution-encrypted Bede (`lib10.substitution_encrypt`, seed 1), Timm generator (`scripts37/sim37.f3_timm`, seeds 67001-67003, on the Voynich skeleton with Voynich section/hand labels), Voynich shuffled within page (`lib10.shuffle_tokens`, kind within_page, seed 67100).
- Genre control with sensitive and neutral sections: *The Works of Aristotle the Famous Philosopher* (pseudo-Aristotle, ed. W. Salmon; Project Gutenberg #12699, public domain; fetched from the PG mirror `https://aleph.pglaf.org/1/2/6/9/12699/12699.txt`, stored `data67/raw/salmon_aristotle_pg12699.txt`). A public-domain Latin *Trotula* transcription was searched for and not found (CELT's Latin edition is restricted; Green's edition is in copyright), so the English compendium is the only real sensitive/neutral text. Section labels are fixed now from the PG headings (line numbers of the PG file):
  - **sensitive**: The Masterpiece, Part I (lines 89-1958: generation, conception, barrenness) and Part II (1959-4018: diseases of the womb, signs of conception); The Experienced Midwife, Books I-II (4217-8076).
  - **neutral**: Family Physician (4019-4216); Book of Problems incl. the Problems of Marcus Antoninus and Alexander Aphrodiseus (8077-10467); Physiognomy, Part IV (10468-11403, before the licence).
  Tokens: lowercase `[a-z]+` runs. Units: consecutive chunks of 235 tokens (the mean hand-2 Currier-B Voynich page) within each section; a final chunk under 120 tokens is dropped.

## Test 1: are pelvic or chest regions of figures more rubbed than other body regions?

**Geometry (fixed).** Per figure: head point H, body centre B (full-resolution pixels). Axis u = (B - H)/|B - H|, perpendicular v. Figure height h = |B - H| / 0.43 (head centre at 0.07 h from the top, body centre at 0.5 h). Top T = H - 0.07 h u. Six region patches, centred at T + t h u with t: head 0.07, chest 0.27, abdomen 0.40, pelvis 0.52, thigh 0.65, lower leg 0.85. Each patch is a rectangle 0.12 h along u and 0.22 h along v, sampled at 1-pixel spacing (nearest neighbour). Background patch per region: the same rectangle shifted by +-0.55 h along v; of the two, the one whose centre is not inside any figure box of the page (enlarged 10%) and is inside the image is used (if both qualify: the one overlapping fewer figure boxes, then the +v side; if neither: background missing and the figure is dropped from that region's contrast).

**Measure (fixed).** Pixels converted to CIE L*a*b* (sRGB, D65). Per figure, vellum level Lv = 90th percentile of L* in a square window of side 1.5 h centred on B (clipped to the image). Ink pixel: L* < Lv - 45. Paint pixel: chroma C* >= 14. Haze pixels = the non-ink, non-paint pixels. **Primary measure (haze)** of a patch: mean of clip(Lv - L*, 0, 45) over its haze pixels (missing if fewer than 30% of the patch's pixels are haze pixels). A rubbed or smudged greyish patch (as on f76v) raises haze; clean vellum and crisp ink do not. **Secondary (ink share):** fraction of ink pixels (ink loss lowers it; reported two-sided, not in the family). Region value D_r = haze(region) - haze(background of that region).

**Visibility tags (blind, by eye, before any measurement).** Every figure (bath and zodiac) is cut out (box + 15% margin, rotated so the head is up), placed on a sheet with a random 4-letter code in random order (seed 6701), with no page or position. A fresh agent session, not told the hypothesis, writes per tile: `pelvis` = visible / hidden (covered by water, tub, garment, another figure, or outside the tile) / unclear; `chest` = visible / hidden / unclear; `breasts` = drawn / not_drawn / unclear; `male_genitalia` = drawn / not_drawn / unclear; `rubbed` = none / list of regions from {head, chest, abdomen, pelvis, legs, arms, other} where the drawing looks smudged, rubbed, scraped or worn away; and `hand` placement is not asked. A second fresh session tags a seeded 20% (seed 6702): Cohen's kappa for pelvis-visible and for rubbed-pelvis; kappa below 0.4 flags that tag unreliable.

**Tests (unit: figure).**
- **A1 pelvis.** Figures with `pelvis = visible` and D present for all five body regions R5 = {chest, abdomen, pelvis, thigh, lower leg}. Statistic: mean over figures of [D_pelvis - mean of D over the other four R5 regions]. Null: for every figure independently, the label "pelvis" is moved to a uniformly random one of the five R5 regions (10,000 draws, seed 6703). One-sided (greater).
- **A2 chest.** Same with `chest = visible` and the label "chest".
- Own-shuffle summary (mean, sd, z, ratio) from the same 10,000 draws; and the 30-seed summary (30 independent 1,000-draw nulls) as required by the round-10 rules.
- **Secondary (not in the family):** A1/A2 separately on bath and zodiac figures; A3 zodiac nude vs clothed (difference of the A1 contrast between nude and clothed figures, clothing labels permuted within panel, 10,000 draws; the clothed figures mostly stand in tubs, so this is weak); the ink-share version of A1/A2 (two-sided); the full region profile (mean D per region); by-eye `rubbed` tags: share of rubbed regions that are pelvis or chest vs the share of pelvis/chest among all rubbed-region mentions expected if mentions were spread over the seven regions by drawn area (descriptive only); the project owner's f76v figure (the round-26 woman at about x 0.26, y 0.43 of 0138-f76v; the figure whose box contains that point) and the 71v-and-72r figure under the project owner's anatomical tag: their region values and percentile among all figures (descriptive, anecdotal).

**Controls.**
- **Positive (planted local erasure).** In each of 30 seeds (6710-6739), 25% of the A1 figures get a simulated rubbed patch: inside the pelvis patch the L* channel is Gaussian-blurred (sigma = 0.02 h) and blended 50/50 with a flat grey Lv - 18, and a*, b* are halved; the patch is then re-measured by the same code. Required: A1 p < 0.01 in at least 27 of 30 seeds. A weaker plant (blend 25%, 10% of figures) is reported as a power figure. The same is done for the chest patch and A2.
- **Negative (random patches).** In each of 30 seeds (6740-6769) every figure's geometry is moved to a random position on the same image (inner 80% of the image, its box not overlapping any real figure box enlarged 10%; up to 200 tries, else skipped) and A1/A2 are recomputed with the same "visible" sets. Required: p < 0.05 in at most 4 of 30 seeds; otherwise the region null is called miscalibrated and A1/A2 are not claimed.
- **Localisation audit.** An overlay sheet of 40 seeded (6704) A1 figures shows the six patches on each crop. The author counts the figures where the pelvis patch covers the pubic / crotch area. If fewer than 24 of 40 (60%), the geometry is called unreliable and A1 is not claimed whatever its p; same count for the chest patch (A2).
- Natural-text controls do not apply to image measures; the own-shuffle null is the region relabelling.

## Test 2: concealment vocabulary

Idea under test: if a text hides sensitive content, its sensitive part may show more unique words, more rare glyphs or more one-glyph variants of common words. Scribe and language are held fixed: the bath/biological section is entirely hand 2, Currier B, so it is compared only with the other hand-2 Currier-B pages (herbal, text-only and cosmological B pages of hand 2; round 42 found section effects inside hands, so this compares sections within one hand).

**Units.** Pages of `voynich_running` (10b) with hand 2 and Currier B: 19 biological pages (group S) vs the other hand-2 B pages (group N). Frequencies, glyph shares and edit neighbours are computed over the whole `voynich_running` corpus.

**Measures (per page, token-weighted group means):**
- **V1 unique words:** share of tokens whose word occurs once in the whole corpus.
- **V2 rare words:** share of tokens whose word occurs at most 3 times.
- **V3 odd glyphs:** share of glyph units whose corpus share is below 0.002 (10b keeps rare glyphs as units).
- **V4 one-glyph variants:** share of tokens whose word occurs at most 3 times and is one edit (`lib10.one_edit`, units) from a word occurring at least 20 times.

**Statistic:** mean(S) - mean(N) per measure. **Null:** S/N labels permuted among the hand-2 B pages (10,000 draws, seed 6705), one-sided (greater); summary mean, sd, z, ratio; plus 30-seed summary.

**Family:** A1, A2, V1-V4 = 6 tests, Holm at 0.01.

**Topic-shift calibration (natural texts, no concealment).** A section with its own subject has its own vocabulary, so S may exceed N without any concealment. Each natural control (Bede, Dante; 30 start offsets each, offset k = k x 1,000 tokens, wrapping) is cut into pages with the sizes of the hand-2 B Voynich pages in manuscript order, contiguous, with S = the pages at the bath positions; frequencies over the whole control text; same z. The calibration ceiling per measure = the 95th percentile of these 60 z values, and the Salmon sensitive-vs-neutral z (real sections, chunk labels permuted, 10,000 draws) is reported beside it. **A Voynich V-measure holds only if Holm p < 0.01 and its z is above the calibration ceiling and above the Salmon z.** Even then the result says "more than a topic shift in these texts", not "concealment".

**Other controls (same statistic, z reported):** encrypted Bede (offset 0; identical to Bede by construction for V1, V2, V4, a check of the pipeline); Timm generator (3 seeds, its own hand-2/B/biological labels); Voynich shuffled within page (identical to Voynich at page level by construction, reported as a check) and Voynich with tokens shuffled across all hand-2 B pages (seed 67101; expected z near 0).

**Positive controls (simulated concealment).**
- **Voynich plant:** on the real hand-2 B pages, 30 seeds (6770-6799): 30 word types with corpus rank 20-200 are drawn; in S pages every occurrence of them is replaced by one of 4 fixed variants per type, each variant = the word with one glyph unit substituted by a random unit from the 20 commonest units (variants that already exist in the corpus are redrawn). Required: V1, V2 and V4 reach p < 0.01 in at least 27 of 30 seeds.
- **Salmon plant:** in sensitive chunks every occurrence of a fixed list of 30 sensitive words (womb, matrix, privities, privy, yard, testicles, stones, seed, seminal, conception, conceive, conceived, menses, terms, flowers, courses, coition, copulation, venery, virgin, virginity, pudenda, clitoris, hymen, lust, lying, child, children, birth, delivery) is replaced by one of 4 fixed one-letter variants (random letter substitution; seed 6706). Required: z of V1, V2, V4 rises by at least 3 over the unplanted Salmon z.
- **Bede plant:** offset 0, 30 seeds: as the Voynich plant (30 types of rank 20-200, 4 one-letter variants each) in the S pages. Required: V1, V2, V4 p < 0.01 in at least 27 of 30.
If a measure's positive control fails, that measure is reported as uninformative.

## Test 3: descriptive inventory (no test)

From `data56/objects/index.json`, bath section: counts by type and subtype, and the entries whose shape description contains bulge / bulb / bag / flask / lobe / horn / branch / coil / tube / funnel / ring words, with page and box; plus the round-26 f76v object row. Shapes only; no organ identification, no meanings. From the blind tags: counts of figures by breasts / male genitalia (drawn / not drawn / unclear) per section, and every figure tagged with both, with its page and (zodiac) panel and ring position (descriptive; no position test this round).

## Outputs

`scripts67/670_tiles.py` (tiles, sheets, key), `671_measure.py` (patches, haze, ink share), `672_abrasion.py` (A1/A2, controls, audit sheet), `673_vocab.py` (V1-V4, calibration, controls, plants), `674_inventory.py` (test 3), `675_figure.py` (`results67/abrasion.png`). Data: `data67/tags_pass1.txt`, `data67/tags_pass2.txt`, `data67/tile_key.json`. Results: `results67/patches.json`, `results67/abrasion.json`, `results67/vocab.json`, `results67/inventory.json`. Report `scripts67/REPORT67_CONCEALMENT.md`, verdict first.

## Limits stated in advance

- The region geometry is a body-proportion model from two points per figure, not a traced outline; seated, bent or submerged figures fit it badly (hence the visibility tags and the localisation audit).
- Haze measures what survives on one scan: rubbing, smudging, drawn shading, soot, stains and later retouching all raise it; a pass cannot say who rubbed, when, or why.
- Body regions differ in drawn content (hair, breasts drawn as curves, crossed arms), so the region null is not content-free; the background subtraction and the random-patch control limit but do not remove this.
- Bath figures were boxed by round-66 readers (agent sessions) for a different purpose; f80r and some figures may be missing or loose.
- The vocabulary test compares sections within one scribe, but section and subject cannot be separated in the Voynich; the natural texts only bound how much a subject change moves these measures in two languages and one English medical compendium, which was printed openly (no concealment), so it is a topic-shift control, not a concealment control.
