> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Part F: shared foundations used by rounds 37-68

All paths are relative to the repo at origin/main (898ec8c). Spot-check scripts and outputs: this directory (`v10.py`, `metrics_10_vs_10b.json`, `tau_check.py`, `tau_check.json`). Patch: `../patches/F_foundation_checks.patch` (adds the two check scripts as new files under `review/checks/`; `git apply --check` passes).

## 1. Round-22 glyph alignments (and the round-30 v1 / v2 masters built on them)

**Grade: sound as a tool, sound with caveats as a measurement base. Not broken, but three properties are inherited silently by every shape round.**

What it is: `tools/glyphs/align.py` aligns image glyph pieces to corpus-10b units per line. A unit with a 1:1 or 2:1 image partner becomes a labelled crop (27,683 crops, `results30/README.md` "How the shapes were made" step 1). Round 30 medians those crops into v1 glyphs; `tools/glyphs/eva_canon.py` builds v2 masters.

Problems:

1. **Coverage is one section and mostly one hand.** The alignment exists only for the 90 round-17 "mapped" pages. By corpus-10b metadata these are 85 herbal, 3 biological, 2 stars; 66 of 90 are herbal A hand 1 (my count from `results22/work/voynich_manifest.json` against `lib10.load_corpus("voynich_all", version="10b")`). No pharmaceutical, zodiac, cosmological, astronomical or text-only page is in it. Aligned `d` crops: 1,231 of 2,422 from herbal A hand 1; `p` 77 of 139; `cph` 36 of 47. Every "Voynich glyph shape" in rounds 45, 57B, 61, 61b, 61c is therefore the herbal, mostly hand-1 shape. No report in that group states this.
2. **Crop label accuracy was never measured.** `results22/agreement.json` gives purity of *cluster class vs reference unit* (0.790) and held-out decoding error (0.567). Neither is the rate at which an aligned crop shows the unit it is labelled with. Only 61.6% of reference units get a 1:1 partner (`share_ref_units_1to1`), and image and transcription agree on the word count of a line in 13% of lines (`word_count_equal: 0.131`). The 1:1 set is selected for isolated, non-touching glyphs. There is no by-eye audit of a random crop sample per unit.
3. **The image classes do not see the rare gallows at all.** `agreement.json` `focus_confusion.gallows`: of 82 `p` only 5 fall in a `p`-labelled class (44 in `t`); of 24 `f`, 0 (12 `k`, 7 `t`); `m` 69 of 92 in `d`. So labels for f/p/m crops come purely from alignment position, the weakest part of the aligner (problem 2). Rounds 61/61b/61c test f and p with exactly these crops (`scripts61/610_crops.py:171`, `scripts61c/lib61c.py`).
4. **Masters are regularised toward a template.** v1: crops aligned to a running template, best-matching half kept, pixel median (`tools/glyphs/eva_font.py:284-305`). v2: crops scored 0.55 by shape agreement with the v1 glyph (`tools/glyphs/eva_canon.py:317`), top 20-50 kept, pixel majority. Variation is removed twice and v2 is selected to agree with v1. Fine for a font. For a shape test it means "distance to the d master" is distance to an idealised modal d. Round 61's failed positive control (d-composites recovered as d 16.6%) and 61b's (71% and 73% vs 80%) are what that predicts.
5. **Settings were tuned on the scored pages.** Admitted in `scripts22/REPORT22_GLYPH_FONT.md` "Selection caveat". Cluster stability ARI 0.43-0.47 at every k; k = 120 is a choice. Affects the class layer only, not the crops.
6. **Not reproducible from git.** `results22/work/` and `results30/work/aligned.json` are untracked (`.gitignore` `results22/work/`; `results30/README.md:24`). `results22/work/voynich_manifest.json` stores absolute paths into one machine (`darkness_npz: <local path>`). Rounds 47 (`scripts47/471_lineend.py:43`), 61 (`610_crops.py:171`) and 61c need them.

Clipped-glyph fix: PR #254 (`1e3a0fe`, merged 11:50 on 2026-11-21) re-cropped 23 of 59 single-crop v2 glyphs (24 found clipped). Order on origin/main: round 45 merged 09:15 (before v2 existed; it reads **v1** `results30/glyphs/*.svg`, `scripts45/451_shape_test.py:79-84`, so it is unaffected by the clipping bug but runs on the older, cruder set: 15 good, 34 fair, 4 poor, 14 single-crop). Rounds 55, 57/57B, 60, 61, 61b, 61c all merged after #254 and read `results30/v2/`. No merged round used pre-fix v2 glyphs. One mixed-version detail: 57B and 61 use the round-45 metric "calibration (v1 glyphs x letter pool)" while scoring v2 glyphs (`scripts57/PREREG57B_CURLED_BAR_LIGCH.md:18`).

Inherited by: 45 (v1 masters, problems 1, 4), 57B, 61, 61b, 61c (v2 masters and aligned crops, problems 1-4, 6), 47 part A1 (line geometry, section 2).

Minimal fix (rerun spec, no code change to old rounds):
- Draw 30 random aligned crops per unit for d, k, t, p, f, m, cph, ckh; label blind by eye; report label accuracy per unit. Gate: any unit under 0.90 is not used as a labelled population in a shape test.
- State in every shape report: "herbal pages only; 66 of the 90 pages are hand 1". Rerun one headline per round with hand-1 crops only and with non-hand-1 crops only.
- For shape tests, compare against the distribution of individual crops (a random 50 per unit), not the master.
- Commit `results30/work/aligned.json` (it is a list of boxes, small) and make the manifest paths repo-relative.

## 2. Line boxes

**Grade: sound with caveats.**

Built in round 17 (`scripts17/gallows17/pagegeom.py`, rule in `scripts17/REPORT17_GALLOWS_STROKES.md:26`): round 16's row detector, on pages whose transcription lines are all paragraph text; a page is kept if the detected row count equals the transcription line count (71 pages), or under another detector setting if word-blob counts rank with word counts at Spearman >= 0.5 and beat a one-line shift (19 pages). Result: 90 pages, 1,241 lines, each with `cy`, `pitch`, `x0`, `x1`.

Problems:
1. **Same 90-page selection as section 1** (85 herbal). Pages are selected for a clean layout, so anything measured on line boxes describes simple herbal pages.
2. **Row-to-line identity is validated only by count** (71 pages) or by a rank correlation of 0.5 (19 pages). No per-line check of `x0`/`x1` against the transcription. `x1` is an ink extent: on herbal pages the right edge of text is set by the plant drawing as often as by the margin.
3. **Round 47 A1** (`scripts47/471_lineend.py:42-70`) takes the page right edge as the 90th percentile of `x1` and glyph width as box width over units. On pages where text wraps around a plant, "gap to the right edge" measures the drawing. The round does add a within-page test and a local edge (`Eloc`, line 62-66), and its own verdict leans on the within-page z (-1.58), so the conclusion "not tied to space" is not driven by the confound, but it holds for herbal pages only and the report title does not say so.
4. Reproducibility as in 1.6.

Users in scope: round 47 directly; round 46 (pending) via `results17/measure.json` and `results17/cache/dark/`; rounds 61 and 61c indirectly through the alignment. **Rounds 55, 59, 64, 65, 66, 67 do not use the line boxes** (they read page images directly or `data56/objects/index.json` by-eye boxes; grep of `scripts55..67` finds no `results16/17/22/24` path). The review prompt's worry about line boxes does not reach them.

Minimal fix: in the round-47 A1 rerun, restrict to lines whose right neighbour region is free of drawing (use the round-24 paint map), and add the same test on the 3 biological + 2 stars pages reported separately (n is small; report it as such). Rename the result "herbal pages".

## 3. Corpus 10b

**Grade: sound.** One real caveat (controls sit on the old skeleton), no mixing bug.

Version usage, rounds 37-68 (grep of every `load_corpus` / `load_all` / `tokenize` / `eva_words` call):

| Round | Voynich text source | Note |
|---|---|---|
| 37 | 10b (`common37.py:34`) | controls loaded with version 10b = byte-identical round-10 controls |
| 38 | 10b (`common38.py:21`) | re-lays controls from the old skeleton explicitly (`:170-171`) |
| 39, 40, 45, 55, 56, 60, 66, 68 | no corpus load | image or by-eye data |
| 41 | raw `data/eva_words.jsonl` (`413_voynich_compare.py:24`) | descriptive counts only |
| 42 | 10b (`common42.py:21`) | same re-lay as 38 |
| 43 | raw `data/eva_words.jsonl` (`430_rings.py:12`), own regex tokenizer with cph/cfh/@codes (`:9`) | ring text is not in `voynich_running`; consistent with 10b units |
| 44 | 10b (`lm44.py:91`) | |
| 47, 53, 54, 58 | 10b, through `common37` (47 -> 37; 53 -> 51 + 47; 54 -> 53; 58 -> 54) | one chain, one version |
| 48 | 10b (`common48.py:16`, `481_picture.py:138`); controls default version (`482_text_mantel.py:146,165`) | controls identical in both versions |
| 50, 51, 52, 59, 62, 63, 67 | 10b | |
| 57 | 10b (`573_voynich_strokes.py:125`) | |
| 61 | 10b (`613_variants.py:24`) | |
| 64 | 10b tokenizer on label text (`643_labels.py:94`) | |
| 65 | raw `eva_words.jsonl` for rings (`653_rings.py:9`) + 10b for controls (`:98`) | as 43 |
| 61b, 61c, 44b, 46, 49 | no lib10 corpus load in merged scripts | |

No round in 37-68 loads the round-10 Voynich text where it compares against a 10b number. No call to `L.tokenize` or `L.merge_uncertain_spaces` omits the version on 10b tokens.

Recomputed (lib10 functions, `v10.py`, output `metrics_10_vs_10b.json`):

| metric (voynich_running) | corpus 10 | corpus 10b | round-37 target (`results37/scores.json`) |
|---|---|---|---|
| tokens | 34,873 | 35,070 | |
| h1 | 3.9811 | 3.9894 | 3.9894 |
| h2 | 2.5898 | 2.6074 | 2.6074 |
| type/token | 0.2013 | 0.2055 | 0.2055 |
| hapax share | 0.6799 | 0.6874 | 0.6874 |
| word length (units) | 4.2628 | 4.2529 | 4.2529 |
| lines | 4,129 | 4,130 | |
| line-final word ends in m | 0.1531 | 0.1538 | |
| paragraph-initial tokens | 713 | 740 | |
| ckh per 1,000 words | 24.66 | 24.64 | |

Round 37's stored targets equal my 10b recomputation to four places. The version shift (h2 +0.018, type/token +0.004) is about one sd of round 37's split-half spread (h2 sd 0.0174), so a target from the wrong version would cost about 1 z; none was used. "h2 2.62" in rounds 53/54/58 is the EVAL-quire value (2.618, `scripts58/REPORT58_VERBOSE_SPACING.md:57`), not a version slip.

Caveats:
1. **Controls keep the old skeleton** (34,873 tokens, 4,129 lines; `REPORT10b_CORPUS_FIX.md` "Counts"). Rounds 38 and 42 re-lay them; the 37 -> 47 -> 53 -> 54 -> 58 chain does not (`scripts37/371_run.py:32-33`). Effect on line-edge metrics of controls: 197 tokens in 35,070, negligible, but it is undocumented in those reports.
2. **15b truncates Voynich to the first 34,873 tokens** (`scripts15b/w15b.py:42`), and round 37's M24 does the same (`common37.py:141`). Consistent with each other.
3. The apostrophe decision is still marked "Decision to confirm" in `REPORT10b_CORPUS_FIX.md`. 97 records. Nothing downstream depends on it visibly, but it was never confirmed.

Minimal fix: none needed in code. Add one sentence to the foundation docs that controls are on the round-10 skeleton. `review/checks/corpus_version_metrics.py` in the patch reproduces the table.

## 4. The 15b battery and tau = 1.09

**Grade: the ranking is sound with caveats; tau as a pass gate is broken (it does not mean what the labels say).**

What it is: 20 features in 8 families (F8 dropped), each scaled by the sd over the 35 base languages, equal family weights, Euclidean (`scripts15/world/rank.py`). tau = the largest distance among three same-language pairs (`rank.py:13`, `scripts15b/153b_rank.py:48-49`, rule fixed in `results15b/criteria.json:35`).

Checks that pass:
- tau and the scale use languages only. Voynich is not in either (`153b_rank.py:44-49`). No leakage.
- Reproduced from stored battery rows (`tau_check.py`): tau 1.0902, Chinese 1.4428, Herodotus 1.636, Caesar 1.684. Matches the report.
- Positive control now passes 41/41 top-1 (`results15b/ranking.json` `positive_control`).

Problems:
1. **tau is one outlier pair.** Bede/Caesar 0.389, Dante/Decameron 0.387, Greek NT/Herodotus 1.090. tau is the max of n = 3 and equals the Greek pair (Koine translation-Greek vs classical Ionic, about 500 years apart). In the 10,000-token tier the same rule gives 0.50 and 0.59 (`ranking.json` `tier10k`).
2. **At 1.09, "within tau" does not separate languages.** From `tau_check.json`: 38.2% of all different-language pairs in the pool are within 1.09 of each other; 34 of 35 languages have a *different* language within tau; the median nearest different-language distance is 0.516. With the second-largest pair (0.389) as the bar the same counts are 0.3% and 4 of 35. So:
   - K15 "no language within tau" is a strong negative (Voynich at 1.44 is farther from every language than most languages are from some other language). It survives.
   - "Three pairs at or under tau" (Bede + alphagram 0.96, Chinese + edge markers 1.02, Caesar + alphagram 1.05; `REPORT15b` "Language+transform pairs") means "as close as an ordinary pair of unrelated languages". It is not a near-match and should not be carried as one.
   - Round 37's M24 rule "reproduces if mean distance <= tau (the round-15b same-language threshold)" (`scripts37/PREREG37_SIMULATORS.md:95`, `common37.py:55,142`) is mislabelled. A simulator claiming to reproduce *Voynich* should be held to Voynich's own noise: own interleaved halves 0.119, three 20,000-token page sets 0.076 (`ranking.json`). tau is nine times that.
   - Direction of round 37's verdict is unaffected: every family fails even the lenient bar (best 1.44). But a future simulator at 1.0 would "pass M24" while being as far from Voynich as Bede is from Hungarian.
3. **M24 does not track plausibility.** The lowest 15b distance of any round-37 family is the known-negative log simulator (1.44-1.62, `scripts37/REPORT37_SIMULATORS.md:103`). The distance is dominated by vocabulary size (49% of Chinese's distance is F9, `REPORT15b`).
4. **The control that "passes" is easier than the one that failed.** Round 15: first vs last 10,000 tokens, failed (0.683/0.854). 15b: interleaved 1,000-word blocks (`w15b.py:54-74`), passes 1.000. Interleaved halves share topic and section. It shows the battery re-identifies the same text, which the report states under "Control scope". It does not show the battery finds the same *language* in a different text; the only evidence on that is the three tau pairs, one of which is at 2.1 times the between-language median.
5. **F8 is off**, so the battery is blind to the line-position effects that rounds 47-58 are about (`REPORT15b` caveat "F8 dropped"). M24 cannot credit or penalise a line grammar.
6. **Bootstrap spread is about half the true spread** (80% of pages without replacement; report caveat). P(rank 1) figures are optimistic.
7. **Not reproducible from git:** `data15/manifest15.json` is untracked and not in `.gitignore`'s rebuild list (`scripts15/world/build.py:188,199`); `153b_rank.py:16` fails on a clean checkout. `tau_check.py` had to read the main tree.
8. Round 37 runs its own nulls thin: `N_SHUF = 10` (`common37.py:35`) and `slot_enrich(..., nseeds=2)` for the line-edge counts M10/M11 (`common37.py:107-108`) against the house rule of 30 seeds. Outside my scope; flagged for the round-37 fork.

Inherited by: 37, 47, 53, 54, 58 (M24 column and the phrase "tau"); scoreboard K15 and the `other-underlying-languages`, `latin-scribal-abbreviation`, `verbose-cipher-naibbe` gate texts.

Minimal fix (corrected rule, new files only):
- Keep K15 as is, reworded: "Voynich's nearest language is at 1.44; 34 of 35 pool languages have a different language nearer than that".
- Replace the M24 pass rule for simulators by `D <= 3 x own-half distance` (0.36 at the 10,000 tier; compute the full-size own-split analogue with the round-37 split code). Report tau only as a reference line.
- Report tau as the three pair values, not as one number.
- Commit `data15/manifest15.json`.
- `review/checks/tau_check.py` in the patch reproduces the numbers above.

## 5. Scoreboard

**Grade: logic sound, content stale. The board on origin/main reflects rounds 1-36 plus the four simulator rounds; it does not reflect 26 merged rounds.**

Logic (fine): `hypotheses/scoreboard.py:112-120` classifies by G4, else blind at G2, else untested. `standing()` (`:191-202`) counts only constraints of strength robust or consistent, so exploratory constraints (K24, K26, K27, K32, K34, K36-K41) do not eliminate anyone. No gate cites a result that its own report calls uninformative as a rejection, with the exceptions listed below.

Current state (105 contenders; gate string G1..G5: S stated, u unstated, D detectable, B blind, Y separable, N not separable, C consistent, R rejected, p partial, - untested):

| Class | n | Members (short) |
|---|---|---|
| Consistent (G4 C) | 6 | gallows-scope-marker (SD-Cp), cadence-word-length-lag1 (SD-Cp), local-copy-near-repeats (SD-Cp), page-level-vocabulary-clustering (S-NCp), free-affix-recombination (S--C-), respacing-uncertain-spaces (SD-C-). All six are descriptive signatures, not explanations. |
| Rejected (G4 R) | 30 | 20 at SD-R- (boustrophedon, code-switching, compounds, hybrid second layer, labels recur, line-initial-glyph-marker, marker nulls, mirror-master, paragraph-initial decoration / key, plant-count key, plant-parts-count, reading-order column, repeated phrases, respace-scramble combos, respacing-unrelated, random and sorted scramble, subst-latin-italian, verse-chant-refrain); 7 at SD-Rp (bathhouse register, gallows overline, keyed read order, opener section markers, paragraph-initial names, qo time marker, time-value log); timm-schinner-generator and verbose-cipher-naibbe (SDYR-); modern-forgery-1912 (S--R-). |
| Blind (G2 B) | 16 | affix-layer-strip, americas-language-mixed, bath-water-downstream, carving robustness, cistercian nubs, ghost text, hybrid Latin-Italian layers, frame commutation, ludling, overwrite, paragraph-role-consensus, reading-direction-reversed, respacing-syllables, sentence frames, symbol muting, flat-bar-vs-hook (SB-p-). |
| Untested | 53 | 35 at S---- (incl. ckh-pound-lead, embedded-quantities-numerals, punctuation-glyphs, tone-tag-markup-layer, traced-press-copy-rtl-original, selective-taboo-concealment, nomenclator-codebook, homophonic-cipher, music-notation); 7 unstated (incl. glossary-label-list, instruction-book, many-to-one-t9-squeeze); rugg-table-grille (S-Y--); latin-scribal-abbreviation (S-Yp-); merchant-marks-astrological-composite-signs (no gate set); others partial. |

"Still standing": 75 of 105; 12 with at least one predicted constraint (`SCOREBOARD.md:383`). The convergence text names three surviving families: verbose or squeezed encoding, abbreviation shorthand, copy-and-vary generator (`hypotheses/convergence.md`).

Stale or wrong entries (each needs a registry edit, then `python3 hypotheses/scoreboard.py`):

| Entry | Board says | Merged round says | File |
|---|---|---|---|
| `ckh-pound-lead` | "round 38 is preregistered and not yet measured"; G2 "not built" | Round 38 done: T1 passes, T2/T3 fail, positive control passes. Should be G2 detectable, G4 rejected (narrow: section effect only) | `hypotheses/registry/ckh-pound-lead.yaml` (G2, G4, verdict) |
| K40 `ckh-pharma` | exploratory, "one probe, no null", evidence is the registry file itself | Round 38 T1 certifies it within Currier A and hand 1 (p 0.004-0.005). Promote to consistent and cite `scripts38/REPORT38_WEIGHT_SIGN.md` | `hypotheses/constraints/k40-ckh-pharma.yaml` (strength, evidence: currently circular, cites `registry/ckh-pound-lead.yaml`) |
| `traced-press-copy-rtl-original` | S---- untested | Round 55: all controls pass, 5 of 6 predictions fail | registry |
| `bath-water-downstream-dirtier` | blind (round 24b) | Round 66: gates pass for the reverse direction; preregistered direction detected 19%/55% (uninformative for that direction). Stays blind for "greener/darker", rejected only if the report's reverse-direction reading is accepted. Do not mark rejected on the exploratory opposite-sign p | registry |
| `punctuation-glyphs`, `tone-tag-markup-layer` | S---- | Round 52: positive control failed, Voynich not run. Should be G2 blind | registry |
| `embedded-quantities-numerals` | S---- | Round 62: controls pass, not supported | registry |
| `selective-taboo-concealment` | S---- | Round 67: chest arm rejected with controls; pelvis arm not interpretable (blind) | registry |
| `verse-chant-refrain` | rejected on K07/K09/K10 (rounds 19/20) | Round 50 adds six control-gated measures; cite it | registry |
| `plant-parts-count-text-structure`, K27 | rejected; K27 exploratory "no text link" | Round 59: roots vs first-line words rho +0.32, Holm 0.047, "not certified". K27's title now overstates; add the round-59 candidate as a caveat | registry + `k27` |
| `glossary-label-list`, `instruction-book` | unstated | Round 63 states and tests a list/catalogue layout signature (classifier gate 0.906) | registry |
| `merchant-marks-astrological-composite-signs` | no gate status at all (`-----`) | Rounds 41, 45, 57, 60 | registry (file has no valid gate statuses) |
| `flat-bar-vs-hook-gallows`, `glyph-composition-bench-gallows` | blind / untested | Rounds 61, 61b: positive controls failed. Stay blind; cite them | registry |
| `line-initial-glyph-marker` | **rejected** by K14 (round 12: deleting line-initial glyphs does not restore the baseline) | Round 51: line-initial enriched words are prefix s/d/t/o/sh + ordinary word, stripped remainder attested mid-line z +9.0; round 53 builds its grammar on it. **Direct contradiction between the board and rounds 51/53.** The round-12 test was a global null-glyph test; the round-51 result is positional. Reopen as G4 partial and narrow K14's cell for this contender to `leg` | `hypotheses/registry/line-initial-glyph-marker.yaml:25-30`, `hypotheses/constraints/k14-no-marker-glyph-nulls.yaml` |
| `verbose-cipher-naibbe` | G4 **rejected** on one published Naibbe sample (pre-37) | Rounds 54/58: verbose source reproduces the most held-out metrics of any source (15 of 23) and fails on word length / type-token trade-off. The family is "rejected" by one sample while its own verdict says "family untested". Should be G4 partial | registry |
| `timm-schinner-generator` | G4 rejected on one published sample | same pattern; rounds 37-54 test the project's generator, not Timm's. G4 partial | registry |
| `rugg-table-grille`, `latin-scribal-abbreviation`, the two above | G3 "separable" | Rests on round 37's classifier among the project's own simulators (95.5%, leave-one-setting-out 0.85). That is separability of implementations, as the text says ("as built"). Acceptable if the round-37 fork finds the classifier sound; note `N_SHUF = 10`, `nseeds = 2` above |
| Convergence text | "as of rounds 1 to 36"; "95-corpus pool"; "G3 is untested everywhere in phase 1: no simulators exist yet" | Four contenders have G3 results and simulators since round 37 | `hypotheses/convergence.md:3,5`; `hypotheses/scoreboard.py:326` |
| Constraint ledger | no K-code for any line-grammar finding | Rounds 47/51/53: closed lines (no carry-over across the break), line-start prefix, line-end class not tied to space. None is a constraint, so none can contradict a contender | `hypotheses/constraints/` (missing files) |
| K05 | "-m, -y, -ly" word endings enriched line-final (round 19, word-level: am, dam, oly, dy) | Round 37 M23 scores the single most enriched final *unit* (ratio 27.8, `scripts37/common37.py:71,125-136`), and round 47 writes "-m/-g". Round 47 also finds -n not depleted and -r/-l depleted at line end. Three descriptions of one effect at different grain; write one definition before a line-end K-code is promoted | `hypotheses/constraints/k05-line-final-class.yaml:3,6` |

Entries whose status rests on a round 37-68 result that the report itself calls exploratory, uninformative or not interpretable: **none on the board as merged**, because rounds 38-68 (other than 37/47/53/54/58) were never entered. The risk is in the catch-up: rounds 40 (pair-level power 16%), 42 (planted habit 0/20, seriation control failed), 48 (Mantel control failed), 52, 60 (T2 control not detected), 61, 61b, 66 (preregistered direction), 67 A1 must go in as **blind**, not rejected. The only existing circular citation is K40 (above).

Minimal fix: registry edits per the table, three new constraint files for the line grammar once the round forks confirm rounds 47/51/53, regenerate. No code change to `scoreboard.py` beyond the stale sentence at `:326`.
