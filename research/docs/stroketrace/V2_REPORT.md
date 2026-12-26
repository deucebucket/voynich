# stroketrace v2: report

Project question: can the stroke tracer be improved?

**Yes, on the preregistered held-out set.** The shipped v2 (rung v2.3) beats v1 on all four primary claims of `V2_PLAN.md`.
- Centreline F: 0.717 → 0.799.
- Precision under paint: 0.438 → 0.808.
- Stroke F: 0.523 → 0.614.
- Junction F: 0.253 → 0.420.

Every 95 % CI of the difference excludes 0, and the dashboard switch rule passes.

**Not every change helped.**
- Two of the four ladder steps failed their own ship rule on held-out. They are reported below.
- The project owner's small-loop case is still not traced as a loop.
- Pen direction on real pages could not be tested: too few hand labels.

This report gives geometry only. It makes no reading or meaning claim.

**Plan, splits and rules:** `docs/stroketrace/V2_PLAN.md`, committed before measuring, with one dated amendment made before the held-out run. The frozen ladder is `docs/stroketrace/v2_ladder.json`.

**Code and data:**
- Code: `tools/stroketrace/v2/`.
- Data: `data96v2/`.
- Results: `results96v2/` (held-out: `results96v2/heldout/heldout_eval.json`; synthetic test: `results96v2/synth/`).

## Ground truth (held-out set H)

| | |
|---|---|
| Snippets | 46 (240 × 90 px) from 38 pages; none is a dev page or a synthetic background page |
| Hands | 1: 14, 2: 11, 3: 7, 4: 6, 5: 8 |
| Conditions | clean 13, faded 10, paint 11, drawings 12 |
| Sections | herbal 26, biological 7, stars 6, zodiac 4, cosmological 2, pharmaceutical 1 |
| Selection | Seeded, line-anchored candidate windows, with the condition checked by eye before any tracing (`data96v2/heldout.json`, `heldout_selection.json`) |
| Tracers | Two independent teams (A1-A4, B1-B4), original pixels only, no tool output (`docs/stroketrace/TRACING_GUIDE.md`) |
| Adjudication | 362 disputed strokes and 158 disputed junctions, decided by two adjudicator agents from the original pixels (`data96v2/tracers/`) |
| Final truth | 702 strokes, 189 junctions (`data96v2/gt_heldout.json`) |
| Hand direction labels | 3. The tracers judged pen direction undeterminable at this resolution for every other stroke. |

**Noise floor** (tracer B scored against tracer A, v1 metrics):

| Condition | Centreline F | Junction recall / precision |
|---|---|---|
| clean | 0.923 | 0.74 / 0.62 |
| faded | 0.880 | 0.43 / 0.48 |
| paint | 0.862 | 0.41 / 0.56 |
| drawings | 0.866 | 0.58 / 0.56 |
| all | 0.887 | 0.58 / 0.57 |

The held-out set is much harder than v1's 10 snippets (v1 scores F 0.717 here against 0.839 there). The gap comes from paint and drawings, which make up half of H.

## Held-out results: v1 vs shipped v2 (v2.3)

All rows use one scoring run, on code commit `fd7455b3`. Metrics are v1's (τ = 3 px, strokes at 80 % cover, junctions at 6 px). Each row shows the point estimate with its 95 % paired cluster-bootstrap CI (2000 resamples of snippets).

| Condition (n) | Metric | v1 | v2 | v2 − v1 |
|---|---|---|---|---|
| clean (13) | centreline F | 0.790 [0.719, 0.851] | 0.816 [0.766, 0.859] | +0.026 [−0.031, +0.086] |
| | precision | 0.802 | 0.906 | +0.104 [−0.001, +0.210] |
| | stroke F | 0.599 | 0.588 | −0.011 [−0.096, +0.069] |
| | junction F | 0.434 | 0.537 | +0.104 [−0.069, +0.246] |
| faded (10) | centreline F | 0.745 [0.643, 0.846] | 0.770 [0.711, 0.821] | +0.025 [−0.066, +0.108] |
| | precision | 0.701 | 0.878 | +0.176 [+0.010, +0.313] |
| | stroke F | 0.523 | 0.555 | +0.031 [−0.120, +0.159] |
| | junction F | 0.192 | 0.333 | +0.141 [−0.041, +0.246] |
| paint (11) | centreline F | 0.567 [0.448, 0.675] | 0.793 [0.712, 0.861] | **+0.226 [+0.140, +0.323]** |
| | precision | 0.438 | 0.808 | **+0.369 [+0.230, +0.517]** |
| | stroke F | 0.352 | 0.614 | **+0.262 [+0.165, +0.365]** |
| | junction F | 0.103 | 0.295 | **+0.192 [+0.037, +0.352]** |
| drawings (12) | centreline F | 0.760 [0.669, 0.834] | 0.807 [0.765, 0.856] | +0.047 [−0.026, +0.134] |
| | precision | 0.701 | 0.887 | **+0.186 [+0.095, +0.280]** |
| | stroke F | 0.605 | 0.684 | **+0.079 [+0.002, +0.169]** |
| | junction F | 0.284 | 0.387 | +0.103 [−0.043, +0.268] |
| **all (46)** | centreline F | 0.717 [0.661, 0.771] | 0.799 [0.771, 0.825] | **+0.082 [+0.037, +0.132]** |
| | precision | 0.650 | 0.873 | **+0.223 [+0.151, +0.298]** |
| | stroke F | 0.523 | 0.614 | **+0.091 [+0.034, +0.152]** |
| | junction F | 0.253 | 0.420 | **+0.167 [+0.089, +0.247]** |

**Reading the table.**
- Most of the gain is precision: v2 traces far less that is not ink, such as paint texture, paint rims and vellum.
- Recall is about the same, so v2 does not find more faint ink than v1.
- In clean and faded text, no metric except precision moves with a CI that excludes 0. In those two conditions the gain is only that v2 traces less paint and vellum.
- Clean stroke F is −0.011, so v2 does not split clean strokes any less than v1.

### Ablation ladder and ship decisions

Each rung is compared with the rung below it, by the plan's rules.

| Rung | Change | F (all) | Stroke F | Junction F | Target (rung − rung below) | Ships? |
|---|---|---|---|---|---|---|
| v1 | as merged (#419) | 0.717 | 0.523 | 0.253 | | |
| v2.1 | spur pruning by body width (leg fix), v1 chaining, v1 probability | 0.698 | 0.479 | 0.204 | junction F −0.049 [−0.072, −0.023]; overall F −0.019 [−0.030, −0.008] | **no** |
| v2.2 | + paint colour model | 0.766 | 0.554 | 0.277 | paint precision +0.269 [+0.144, +0.391]; overall F +0.067 | yes |
| v2.3 | + U-Net (mean with v1 fusion; skeleton from the centreline head) | 0.799 | 0.614 | 0.420 | overall F +0.033 [+0.002, +0.067] | yes |
| v2.4 | + junction-cluster collapse and continuation linking | 0.799 | 0.613 | 0.420 | stroke F −0.001 [−0.006, +0.006]; junction F +0.001 [−0.015, +0.014] | **no** |

**What shipped and why:**
- **v2.4 is not shipped.** Its linking makes no measurable difference on held-out. On dev it had raised junction precision from 0.52 to 0.61, which did not transfer.
- **v2.3 is shipped.** It is the last rung that passed. The dashboard switch was decided on it: overall F CI lower bound +0.037 > −0.01, junction and stroke F up, and no condition drops.
- **v2.1 stays inside v2.3, although it failed.** On v1's probability map it lowers F and junction F on held-out, while on dev it raised both. Removing it from v2.3 would ship a configuration never measured on held-out, and a second held-out run would break the single-run rule.
  - So v2.1 stays inside v2.3, and this is the one place where the shipped tool contains a step that failed in isolation.
  - Its effect on top of the U-Net is not measured.

**Primary claims** (v2.3 vs v1, all of H): 1 centreline F, 2 paint precision, 3 stroke F and 4 junction F all **pass**. The final frozen v2.4 passes the same four with the same numbers.

## The project owner's two marked errors (f54r lines 10-11, dev data, not in H)

Figure: `results96v2/examples/owner_f54r_v1_v2.jpg` (original | v1 | v2, from the full-page runs).

| Case | Criterion (plan) | v1 | v2 |
|---|---|---|---|
| 1. Down-right leg of the looped glyph, line 10 ("Red one is missing a leg") | ≥ 80 % of the leg within 3 px | 0.125, **fail** | 0.812, **pass**; the leg is a stroke of its own on the page run |
| 2. Small loop at the lower left of the p-like glyph, line 11 ("blue one missed the loop") | a closed or near-closed traced stroke with ≥ 80 % cover | cover 0.528, no loop, **fail** | cover 0.962, but no closed loop is traced, **fail** |

**Case 1.**
- The leg was in v1's skeleton. v1's spur pruner measured the spur's width at the junction, where the thick crossing inflates it, and then dropped it.
- v2 measures the width along the spur's own body. This is the v2.1 change.

**Case 2.**
- The ring's lower-left side is faint, so the ink mask opens there, and its left side merges with the arriving tail into one blob.
- v2's centreline sits near all of the ring's ink, which is why the cover is high, but it is an arc plus the bowl, not a ring. The cover number alone would have hidden this. The closed-loop check, and the page figure, show it.
- A fix (closing near-closed rings around a hole in the centreline map) is a candidate for the next version. It has to be measured on a new held-out set.

### The project owner's f43v line-attribution case (added after the held-out run; dev data)

Project owner's observation: the ink is written low on the line, not cut too high.

**His call:** the ink in line 10's band at x 0.50-0.63 and y 0.237-0.26 of `0086-f43v.jpg` (page px 1441-1816 × 893-980) belongs to line 9, the short paragraph-final line `yt[ch:ee]dy.olos.aiin.ockhy`.

**Result:**

| Tracer | Line 10 | Line 9 | Other |
|---|---|---|---|
| v2.3 | 503 of 574 px of traced stroke length (88 %) | 12 px | 59 px |
| v1 | 563 of 624 px | 47 px | 14 px |

Neither version flags a stroke as crossing lines there.

**The evidence points to line 10, not line 9:**
- **Transcription:** ZL3b ends line 9 with the paragraph-end mark `<$>` and starts line 10 with the paragraph-start mark `<%>`: `tarchor.ar.aldar.chdy.daldar.chepy.yteedy…`. The box holds `daldar chepy`, line 10's 5th and 6th words.
- **OCR signature:** the row rebuilt from the ink reads `tarCor ar aldar Cdy daldar Ceky ykeedy…`, with CER 0.07 against ZL 10. Row 9 reads `ytCy olos aiin oKy` and ends at x ≈ 1450, left of the box.
- **Baseline:** on the scan, the box's glyphs sit on the same baseline as line 10's first words. The only ink at line-9 height above the box is the ascender of the `p` of `chepy`.

The case is kept as a named, disputed case (`data96v2/regression.json`, `owner_f43v_line9_low`). It is not counted as a v2 success or failure, and it is not part of the held-out set.

### Written-low / written-high census (requested; not delivered)

A first census (`tools/stroketrace/v2/drift.py`) tracked each line's glyph-body centre. It flagged a line where the spacing to its neighbour closes to 0.6 of the pitch or less.

It failed the by-eye check. Of 24 sampled flags, most lay in gutters, binding edges, drawings or paint, because the line map's x-extents can run over non-text ink.

**Its rates are therefore not reported.** A usable version needs the tracking limited to the transcribed text extent, for example the round-22 glyph boxes, and an eye-checked precision of at least 0.8 before any rate by paragraph-final line, line end or hand is quoted.

### The project owner's "See the parts it missed" (phone photo, 2026-11-22) and v2.3.1

**The photo** (`data96v2/owner_2026-11-22_missed_parts.webp`) shows three kinds of miss:
- dark, thick `8` glyphs (EVA d) left untraced while their neighbours are traced;
- a gallows' lower bowl or stem traced only partly;
- faint hairlines missed.

**The page is not identified yet:**
- Matching the photo's glyph sequence against ZL3b gave only partial candidates (f85r1 7-10, f113r 10-11, f115v 6-7), and none matches by eye.
- Template matching the de-overlaid photo against all 204 scans gave no clear peak.
- The workshop event log does not settle it either.

The project owner has been asked for the folio. Until then the failure modes are studied book-wide.

**Census:** `tools/stroketrace/v2/heavycheck.py`, an image measure that is not ground truth. It covers the 85 pages v2.3 had traced, inside text rows only.
- **Heavy glyphs:** compact components in the darkest fifth of the page's ink, not strongly coloured. One counts as missed when less than 50 % of its pixels lie within (max half-width + 3 px) of a traced centreline.
- **Hairlines:** long thin faint runs on clean vellum. One counts as missed when less than 50 % lies within 3 px.

| Version | Heavy glyphs missed (of 7,428) | Hairline runs missed (of 81) |
|---|---|---|
| v1 | 113 | 57 |
| v2.3 | 88 | 74 |

**A by-eye sample of 16 of v2.3's 88 misses:**
- Most are real ink: `8`s on f42r, f49r, f19v and f36v traced only as a fragment, filled dark loops, and dark `i` minims.
- The rest are dull paint and the binding edge, which are correctly untraced.

So the failure is real in v2 but not more frequent than in v1. v1 misses more heavy glyphs, and some of v1's "covered" ones are paint that v1 traced.

**Causes found:**
1. **The paint model could call dark ink paint.** Heavy ink 10-12 px thick survived the zone opening and formed its own "paint" zone. On the f4r `8` the paint posterior reached 0.82.
   - Fix: ink-coloured pixels (Mahalanobis² to the ink model ≤ 9) cannot seed a zone.
   - Fix: pixels more than 20 L units darker than the vellum keep a paint posterior only if their colour is far from ink (Mahalanobis² > 16).
2. **Thin structures that v1's multi-contrast fusion finds were halved by the U-Net mean.**
   - Fix (`hair`): on thin v1 structures (half-width ≤ 2.5 px) the v1 probability is kept.
3. **Thick or short dark strokes can lack a centreline ridge.** A `heavy` option (mask-skeleton fallback) was tried. It did not help on the misses and cost synthetic paint precision, so it is not shipped.

**v2.3.1 = v2.3 + fix 1 + fix 2.** The ship rule is in `V2_PLAN.md` amendment 2.
- Dev F: 0.893 → 0.891.
- Synthetic tune F: 0.872 → 0.892, with paint tiles 0.887 → 0.948.
- Regression cases: unchanged.
- On 512 px windows re-traced around the 88 heavy misses:

  | Code | Covered ≥ 50 % | Paint posterior > 0.5 on the glyph |
  |---|---|---|
  | v2.3 | 34 | 8 |
  | v2.3.1 | 48 | 0 |

- Figure: `results96v2/examples/heavy8_v23_v231.jpg`, where the f42r `8` goes from fragment to whole.
- Still missed in that figure: two of three dark minims on f36v and a filled blob on f19v.
- **Synthetic test** (run after the ship decision; `results96v2/synth/synth_test_v231.json`):

  | Measure | v2.3 | v2.3.1 |
  |---|---|---|
  | Centreline F | 0.874 | 0.896 |
  | Paint tiles | 0.845 | 0.920 |
  | Faded | 0.862 | 0.871 |
  | Junction recall / precision | 0.395 / 0.608 | 0.436 / 0.644 |
  | Attribution | 71.2 % | 72.2 % (Wilson 0.68-0.76) |
  | Direction | 75.2 % at 88.5 % | 75.9 % at 89.7 % |

- **Held-out:** not re-scored, because of the single-run rule.
- **Full pages:** the book run is being redone with v2.3.1 under the watchdog. Window results differ from page runs (probability tiling), so the full-page census after the re-run is the number that counts.

## Paint vs ink (v2.2)

- **No multispectral bands were available.** `ledger/sources/msi/manifest.json` lists 479 files and only 4 were retrieved, all true-colour images; the band TIFFs hit Drive's quota error. Nothing from the 04:17 retry had landed when this was built.
- **So the model is per image, from the Yale RGB** (`tools/stroketrace/v2/paint.py`):
  - **Paint zones:** wide chromatic regions plus their rims, with a threshold that adapts to the vellum's own chroma spread.
  - **Colour models:** an ink model from thin dark marks outside the zones, and up to 3 paint clusters.
  - **Gating:** the posterior is applied inside the zones only.
  - **Ink over paint:** a pixel clearly darker than the local paint stays ink.
- A first version without zone gating called faded ink "paint" (dev faded F 0.902 → 0.871). That version was replaced before any held-out scoring.
- On held-out, paint precision rose by +0.269 at this step alone, and by +0.369 with the U-Net.
- When the bands arrive, the same zone/colour design can take band ratios as extra features. That needs a new held-out run.

## Learned segmenter (v2.3)

- **Model:** a U-Net (16-32-64-96 channels, 0.39 M parameters) with three heads: ink, centreline band and junction.
- **Inputs:** flattened R, G, B and a*, b*.
- **Training:**
  - Data: synthetic tiles only: 1500 train, 200 validation. Renderer: `tools/stroketrace/v2/synth2.py`.
  - Run: 3500 steps on CPU with 2 threads, about 35 min.
  - Validation: ink F1 0.935, centreline F1 0.761, junction F1 0.506.
- **Synthetic renderer:**
  - A broad-nib quill: width follows stroke angle against the nib, with a thin/thick ratio of 0.35-0.7.
  - Pooled landings, pen-load fading and lift flicks, all with known direction.
  - Words of font v3 glyphs (58 usable glyphs from the 146,356-byte TTF) and of the round-30 masters.
  - Real vellum backgrounds.
  - Real paint colours, laid over or under the ink.
  - Ghosts: faint mirrored show-through, never counted as truth.
  - Fading and drawing curves.
- **Real labels were not used for gradient training** (plan amendment 2). There were 10 dev snippets, which were needed for model selection, and no Trace-it tracings had arrived yet.
- **Choice of variant:** the shipped variant averages the U-Net with v1's logistic fusion, and thins the skeleton from the centreline head inside that mask. It was chosen among four variants by the mean of dev F and synthetic-tune F, before the held-out run.

## Junctions and strokes (v2.4)

Two steps were added, both in `tools/stroketrace/v2/graph2.py`:
- Thick crossings that skeletonise into two nodes joined by a very short edge are collapsed into one node.
- Edges are paired at each node by turn angle plus width continuity.

They help on dev and on synthetic tiles: synthetic test junction precision is 0.608 for v2.3 and 0.651 for v2.4, against 0.449 for v1. They do nothing measurable on held-out. Not shipped (see the ladder).

Junction F is the weakest output of v1 and of v2.
- v2's junction F of 0.42 on held-out is above v1's 0.25 but below the tracers' own junction agreement (about 0.57).
- Junctions are partly a matter of definition: two careful tracers agree on only about 60 % of them.

## Pen direction (v2.5)

- **The classifier** (`tools/stroketrace/v2/direction.py`) is a no-intercept logistic model.
  - **Cues** (all flip sign when a stroke is reversed): width pooled at the landing, lift taper, darkness at the ends, the darkness slope along the stroke, and which end is free.
  - **Not used:**
    - Nib-width modulation, because it is symmetric under reversal.
    - Writing habits, because they would be learned from the synthetic templates.
    - Over/under order at crossings, because the ink model cannot simulate it.
  - **Fitting:** on the synthetic tune split. It abstains below a margin chosen for 90 % accuracy.
- **Synthetic test** (known direction): the plan's criterion, at least 25 % coverage at 85 % or better, **passes**.

  | | Coverage | Accuracy (Wilson 95 %) |
  |---|---|---|
  | v1 rule (v1 traces) | 11.9 % | 89.7 % |
  | v2 model (v2.3 traces) | 75.2 % | 88.5 % [0.872, 0.897] |

- **Real pages: not established.** Only 3 hand-labelled strokes exist, against the 20 the plan requires. v2.3 called 3 and got 2 right.
- Whether the synthetic cues (pooling, fading) carry over to the real quill is untested. The dashboard therefore labels direction as synthetic-validated only.

## Line geometry and interline strokes (v2.6)

- **Rows rebuilt from the traced ink** (`tools/stroketrace/v2/lines2.py`, `zlmap.py`). A text-row profile of the traced strokes is built in the round-17 deskewed frame.
- **Line identity** comes from an OCR signature: each row is read by round 46's CRNN, and its CER against ZL lines n−1, n and n+1 is compared, with a monotone alignment to the page's ZL lines.
- **Corrected line↔ZL map for the whole book:** `data96v2/line_zl/line_zl_map.v1.{json,tsv}` + README. It is a versioned file for other rounds.
  - Coverage: 171 pages; 3,460 of 3,605 ZL paragraph lines are mapped, and 3,142 pass the "ok" rule.
  - It reproduces round 46's flags: f31r +1, f35r +1, f49r −1, f57r +1. It agrees on 89 of round 46's 90 pages.
  - It adds:
    - f29r (+1);
    - local shifts inside pages: f6v, f22v, f9v, f34r, f87v, f16v, f115v;
    - f54r's missing line 11.
- **f54r:** the @165 row is now line 11, 5.5 px from the hand-traced line position. Round 17 has no row there; its rows 9, 10 and 12 are right.
- **f4r:** lines 10 and 11 are on their rows, 15-19 px below the hand-traced medians, which include ascenders.
- **The page runner** (`tools/stroketrace/v2/cli2.py`) takes rows from that map ("ok" lines only). Otherwise it uses the ink rebuild, and otherwise the prior geometry.
- **Origin attribution** is the line where the pen started the stroke, from the direction model: the stroke continues out of its origin glyph into the other line.
  - **Synthetic test** (each tile also scored upside down, so "always the upper line" gets 50 %):

    | Rule | Correct among attributed (Wilson 95 %) | Coverage | Balance (upright / upside down) |
    |---|---|---|---|
    | v2 direction rule | 71.2 % [0.669, 0.752] | 49.8 % | 160/226 and 162/226 |
    | v1 rule (v1 traces) | 61.1 % [0.57, 0.65] | 60.4 % | |

    v1's own report had found its rule at chance on its own tiles. On these tiles it does better than chance.
  - **Rejected before the held-out run:** an end-state continuation rule (free tip vs attached end) scored 0.51 on tune.
  - **The 6 known real cases** (`data96` foreign strokes):
    - **With page geometry:** v2 flags 3 of 3 checkable crossings (f54r ×2, f4r), where v1 flagged 0 of 3 because of the wrong round-17 rows.
    - **With hand line positions:** both v1 and v2 flag 5 of 6. The f88r tail is not joined to the next line.
    - **Origin:** 2 agree with the hand judgement (f54r s12, f103r s6), 1 disagrees (the f4r tail) and 2 are uncertain. v1 had 4 agree and 1 uncertain, but all 6 are downward tails, where "always the upper line" also gets 4 of 4.
    - **On real pages, `origin` remains a pointer, not a finding.**

## Workshop: "Trace it" and typed corrections

- **Workshop PR #424**, merged into `the workshop source` and deployed. Backups: `var/deploy-bak-ws-20261122-0612*`, `var/workshop.db.bak-20261122-0612-pre-trace-it`.
- **Explore → "Trace it":**
  - Phone finger tracing on a zoomed crop: one stroke per finger-down, undo, a "sure of direction" toggle per stroke, skip, and a note.
  - The **stroketrace-v2** set holds **44 tasks** from 33 pages. No held-out page is in it, and no synthetic background page.
  - Export: `GET /api/manuscripts/voynich/explore/trace-export?set=stroketrace-v2`, in the ground-truth format.
  - **No tracings had been submitted yet** when this report was written.
- **"Mark wrong" now asks what is wrong:** missing stroke / missing loop / extra stroke (paint or stain) / wrong line / other.
  - It records the tap point in page pixels.
  - A tap on empty paper also opens it, since a missing stroke has no stroke to tap.
  - Export: `GET /api/manuscripts/voynich/overlay-corrections`. Old notes come out as kind `unspecified`.
- Both exports are labelled dev data for the next version. They are never part of a held-out set.
- **Re-cut on 2026-11-22**, after the project owner reported letters cut off at the top and bottom (`tools/stroketrace/v2/recut_tasks.py`, `data96v2/trace_tasks.v2.json` with a per-task report).
  - Each crop is now the union of the old 240 × 90 box and the ink v2 attributes to that task's line (+ 12 px). Strokes spanning more than 2.2 line pitches are excluded and counted (6).
  - Crops only ever grow, so letters attributed to a neighbouring line are not cut either.
  - All of each crop's owned ink is inside it (minimum 100 %).
  - 29 of 41 crops grew at the top and 28 at the bottom. Heights now run 90-345 px (median 125).
  - Three tasks whose boxes held no traced ink were dropped, leaving **41 tasks posted**.
  - Each task carries its owned strokes. The runner (workshop PR #450) dims other lines' ink, leaving it visible, behind a "Dim other lines" toggle.

## Dashboard overlay

- v2 passes the switch rule, so the `inktrace` layer is replaced with v2's.
- **Book run:** a resumable book run of v2.3 is under a systemd user watchdog (`var/stroketrace_v2/watchdog.sh`, timer `stroketrace-v2-watchdog`). Its code is frozen as a `git archive` of this branch in `var/stroketrace_v2/code`, and its outputs go to `var/stroketrace_v2/stage/results96/stroketrace/`.
- **Sync:** when every page is done, the watchdog posts the overlays group only, by the documented route:
  - the sync code from `<checkout>/workshop`;
  - `--root .`;
  - `--data-root` the v2 stage.

  It then records the manuscript font size and stops its own timer.
- **Partial sync done:** at 07:15 a first overlays-only sync posted v2 for the pages finished so far (f2v-f9v and f54r). The other pages keep v1's layer until the run reaches them.
  - The DB was backed up first: `var/workshop.db.bak-20261122-0715-pre-v2-overlays`.
  - Checked live: f54r and f4r serve `stroketrace-v2` (f54r: 2,749 items); f2r still serves v1.
  - The sync reads each page's file from the first root that has it: the v2 stage before the main checkout. Pages without a v2 file get v1's file re-posted unchanged.
- **Font:** before any v2 sync, the served manuscript font was already 146,384 bytes, not v3's 146,356. The library holds a newer font file (`8ad819…ttf`) written at 05:45 by another session. This is noted, not changed.
- **v1's book run is untouched.** Its own outputs still sit in `results96/stroketrace/`. A later plain `workshop_sync` from the main checkout would post v1's overlays again. Until the sync's overlay folder points at v2, run overlay syncs with `--data-root var/stroketrace_v2/stage`.

## Limits

1. **Held-out size.** n = 46 snippets. Per-condition CIs are wide (n = 10-13), and most per-condition F differences outside paint include 0.
2. **Truth noise.** The truth is by-eye tracing at roughly ±1-2 px. Tracers agree to F 0.89 (0.92 clean), and v2's 0.82 on clean snippets is close to that.
3. **Same-ink drawings.** Text and drawings are still separated only by line geometry and stroke length.
4. **A failed step ships.** v2.1 failed in isolation and stays inside the shipped v2.3 (see the ladder).
5. **Synthetic-only results.** Direction and attribution are validated on synthetic tiles only. Real-page validation needs direction labels, which Trace-it can now collect.
6. **No real gradient labels.** The U-Net never saw real labels. The Trace-it tracings and typed corrections are the route to that.
7. **Small loops.** A small loop with a faint side (the project owner's case 2) is still traced as an arc.

## Reproduce

```
python3 -m tools.stroketrace.v2.gendata ...          # synthetic shards (train 101, val 202, tune 404, test 303)
python3 -m tools.stroketrace.v2.train --data D --out O --steps 3500 --batch 12 --patch 128
python3 -m tools.stroketrace.v2.eval_synth --split tune ... --direction-fit       # direction model
python3 -m tools.stroketrace.v2.eval_heldout --gt data96v2/gt_heldout.json ...      # THE held-out run (once)
python3 -m tools.stroketrace.v2.eval_synth --split test ...                         # synthetic test
python3 -m tools.stroketrace.v2.zlmap ...                                           # line<->ZL map
python3 -m tools.stroketrace.v2.cli2 run ...                                        # book run
```
