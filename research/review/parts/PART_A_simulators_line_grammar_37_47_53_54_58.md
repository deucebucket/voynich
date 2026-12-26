# Part A: rounds 37, 47, 53, 54, 58 (simulator / line-grammar family)

Spot reruns: `review/checks/A/chk37_47.py`, `chk53.py`, `chk58.py`, `chk_results.py`, `chk_tok.py` (1 thread, niced, all under 30 s). Paths below are relative to the repo root at origin/main 898ec8c.

## 1. Verdict table

| round | grade | one-line reason | key number spot-checked: reported vs reproduced |
|---|---|---|---|
| 37 | sound with caveats | Code matches prereg; verdict ("no family reproduces most of the profile", line metrics unreproduced) follows. The count rule passes noisy settings, and no family had any line mechanism, so "the line is where every simulator fails" is by construction. | Voynich fingerprint, 17 deterministic entries (h2 2.6074, type/token 0.2055, M10 15, M11 17, M12 0.5351, M23 27.81): all reproduced to 4 decimals |
| 47 | sound with caveats (Part A headline fragile; Part B verdict 5 leans on a straw-man rule) | A1-A5 code matches prereg and reruns exactly. "Not tied to space" holds only for the preregistered contrast, which leaves the -y lines out; G vs all other lines gives z -2.36. The E rule has no reflow and fires on 39-99% of lines. | A1 z -1.58 (p 0.12) vs -1.58 (p 0.118); A2 z +1.36 vs +1.24 (500 perms); A5 ratio 1.087, z +11.3 vs 1.087, +11.9; A4 0.837/0.900 vs 0.837/0.900 |
| 53 | sound with caveats | "Equal" is the honest verdict. Two undisclosed problems: grille/abbr word material came from the whole corpus (EVAL leak), and the EVAL count has a ceiling of 13 of 23 for real Voynich text. The closed-line finding itself is robust (my equal-power control below). | Y1-Y7 on EVAL: -0.02, 74.9, 0.189, 2.48, 0.315, 0.481, 1.201 vs -0.02, 68.1 (30 perms), 0.189, 2.48, 0.315, 0.481, 1.204. Headline 12 vs 12 recounted from stored z: 12, 12 |
| 54 | verdict overstated (mildly; the report hedges, the README and the "improves" label do not) | "Improves" is 13 vs 12 against a leaked baseline, at the self-ceiling (13) and tied with the shuffled Voynich (13). "Most held-out metrics come from verbose cipher" (15) is above the ceiling and comes from seed variance: with the seed sd removed, verbLat and the grille both score 7. Its doubling match is an artefact (round 58 shows it). | Counts recomputed from stored z: W_grilleF_noPO 13, W_verbLat 15, W_grilleF 14 (all equal). sd_V-only counts: 7, 7, 4 |
| 58 | sound with caveats | The trade-off (rules that fix length collapse type/token to 0.12-0.16; rules that keep vocabulary keep 5-11 unit words) is visible in raw values and does not depend on the z rule. But the joint-match gate cannot be passed by real Voynich: the `VOY_orig` control fails M5 at z -7.4, and that was not called a control failure. Space-model result reproduces. | Space model gap AUC FIT 0.990 / EVAL 0.987, F1 0.665, length 4.03/4.11: reproduced exactly. Counts I_learn 12, V_orig 15, VOY_orig 8: reproduced |

## 2. Problems per round

### Shared by all five rounds (highest impact)

**P1. The "N of 23" count is not a calibrated similarity measure, and on the quire split it saturates at 13.**
- Rule: `scripts37/372_score.py:41-55` (z = (V - m) / sqrt(sd_seeds^2 + sd_V^2), reproduce if |z| <= 2), reused at `scripts53/534_score.py:44-58`, `scripts54/543_score.py:49-51`, `scripts58/583_score.py:43,68-69`.
- Self-ceiling (not in any report): the Voynich FIT half scored against the Voynich EVAL half with the same rule reproduces **13 of 23 (20 of 34)**. It fails word length (4.36 vs 4.11, z -5.4), word-length sd, h1, near-copy ratio, M11 (10 vs 4), ch/sh share, qo/o asymmetry, M21, M22 (0.085 vs 0.045), M23, X2 (0.242 vs 0.144), Y2, Y3, Y4. Computed from `results53/scores.json` (`voynich`, `sd_voynich_split`).
- So a perfect model of the FIT quires would score about 13. Published EVAL scores of 12 (r53), 13 (r54 selected), 14 (W_grilleF) and 15 (W_verbLat, seven r58 settings) are at or above what the real text achieves. Scores above the ceiling come from the seed sd in the denominator: with it removed (z = (V - mean) / sd_V), LG_grille 8, W_grilleF_noPO 7, W_verbLat 7, W_grilleF 4, I_learn 3, V_T8u_learn 5, SEL_seq 1.
- Other symptoms the reports do state but do not act on: within-page shuffled Voynich scores 13 (r53, r54, r58), equal to the selected simulators; FIT Voynich's own words (`VOY_orig`) score 8; an 11-unit-word cipher scores 15.
- Impact: every ranking sentence built on the count ("equal", "improves by one", "most held-out metrics", family ranking in r37, registry lines "12 of 23") carries no information. The per-metric findings (which metrics a mechanism can and cannot produce, by raw value) stand.
- The quire split is also a section split (biological in EVAL; stars/hand 3 and pharma in FIT; `scripts53/PREREG53_LINE_GRAMMAR.md:14`). "Out of sample" therefore means "other sections", and the two halves differ on 10 of 23 metrics. r53 verdict 6 notices this for the line end only.

**P2. The count selects on noise.** FIT selection picks the top of 9 or 20 settings by one-metric margins (`534_score.py:104-105`, `543_score.py:50`, `583_score.py:69`). r58: I_learn 15 on FIT, 12 on EVAL. The reports say "within seed noise"; the verdict labels and README rows still say "improves" / "equal".

### Round 37
- `scripts37/372_score.py:44-47`: seed sd in the denominator (P1). The report flags it for M14-M17 only (REPORT37 "Reading the reproduce marks with care"). Impact: counts 5-9 are soft; the "never reproduced" list (M10, M11, M12, M13, M18, M21, M22, M23) fails by wide margins on raw values and is safe.
- No family has a line or position mechanism (`scripts37/sim37.py`, families F1-F4), so verdict 3 "the line is where every simulator fails" restates the design. Stated in Limits; fine as "missing mechanism", not as evidence against the families.
- sd_V for count metrics (M10, M11) and the max-ratio M23 comes from half-size corpora (`372_score.py:36-38`); acknowledged, fails are far out.
- Positive control passes at exactly the threshold (18 of 22) after reading ">= 80% of 23" as 19 (D4). Honest, thin.
- Prereg vs code: matches. Controls behave. G3 fine.

### Round 47
- **A1 contrast leaves out a third of the lines.** `scripts47/471_lineend.py:33-38,83`: the statistic is mean gap(G) - mean gap(O); the 282 -y lines (largest gap, 9.46) are permuted but not in either mean. This is what the prereg says, so not a code error. With the same null, G vs all other lines: obs -3.63, z -2.36, p 0.014 (local edge z -1.84). A2 (z +1.36) points the same way; gap by last unit is graded (m 4.7, n 6.4, y 9.5). The fair statement is "a space effect of OR >= 2 is unlikely; a weaker one is indicated but not certified". REPORT47:9 ends close to that; README.md:58 ("is not tied to space") and r53's prereg ("a fixed end marker (round 47)") drop the hedge.
- A1 power control: 81.5% of 200 plants against an 80% gate (`471_lineend.py:24-25,149-150`); binomial se is 2.7 points, so the pass is inside noise. Deviation D1 (500 perms) declared.
- **Part B verdict 5 ("margin abbreviation is the wrong mechanism") is tested with a rule that is not margin abbreviation.** `scripts47/sim47.py:67-88`: capacity is the Voynich line's unit count, the simulated words are laid on the Voynich token-count skeleton without reflow, so the last word overflows on 39-99% of lines. `sim47.py:91-99`: the M control is then run at that same inflated rate. E fails X1/X2/X3 because of the rate and the forced truncation, not because space-driven abbreviation was modelled and failed. The S+ scribe in Part A (reflowing, z +39) is the proper model and was not used as a Part B rule. Verdict 5 rests on Part A alone.
- 90 pages of round-22 line boxes only (802 usable lines); right edge is a page percentile. Stated.
- A3, A4, A5 and their controls: fine. A5's "plain wrap gives the same length effect" is a good catch and is correct.
- Hybrids built from full-corpus Voynich material and line lengths: stated.

### Round 53
- **Undisclosed EVAL leak in the word material.** `scripts53/sim53.py:74` builds grille tables with `S._table`, which draws from `sim37.pools()` (`scripts37/sim37.py:40-75`), computed on the whole skeleton; `scripts53/531_fit.py:76` warms that cache. The abbr base rank-matches letters to full-corpus unit frequencies the same way. REPORT53:121 says "only the parameter values are blind to EVAL", which is wrong for the pools. Round 54's prereg admits it and measures the cost: 12 -> 10 of 23 on EVAL with FIT-only pools. So the r53 headline 12 is inflated by about 2, and the comparison row `grille_cell_EO` (r47, full-corpus material, line capacities and opener table) was never blind at all.
- Y1 is reproduced by any process with independent lines, including the shuffled Voynich. Counting it among "all seven line metrics" is by construction. Y1's discriminating power on a half is low for natural text (Bede on the skeleton +2.0).
- Y2 is a z of MI against a within-line permutation; it scales with corpus size and mixes positional heterogeneity with adjacency. It differs between the halves by z -6.7 (135 vs 75), so a FIT-tuned lambda "reproducing" EVAL Y2 is partly luck of the seed sd.
- Verdict 4 ("alternation fitted at lag 1 predicts part of lag 2"): LG settings 1.03-1.05 vs Voynich 1.20, shuffle 1.02, no-ALT 0.96. "Reproduced" only because sd_V is about 0.08. The fair reading is "does not predict the lag-2 excess". Minor overstatement.
- SIGN control failed, PSTEM added after the fact (D1): declared. Y4 unstable: declared.
- Selection, split and scoring code otherwise match the prereg. `hash()` on unit strings (`common53.py:84-85,103-104`) is used only as a label; harmless.

### Round 54
- P1 and P2 apply in full: `scripts54/REPORT54_WORD_SOURCE.md:9` ("improves... by one metric") and `:10` ("the most held-out metrics come from the verbose-cipher source"). 13 equals the self-ceiling and the shuffled Voynich; 15 exceeds the ceiling. With seed sd removed: grilleF_noPO 7, verbLat 7, rugg 7, slot 6, abbrIt 5, grilleF 4.
- verbLat's "only source to reproduce h2, hapax, Zipf, doubling together": h2 2.700 vs 2.618 is z 2.5 against sd_V (0.033); doubling is produced by the random-offset line mechanics duplicating passages (`scripts54/sim54.py`, text-source chunking; shown by r58 SEQ rows, 0.49-0.58). Only hapax and Zipf are clean matches.
- PO redraws the opener until it is new to the corpus (PREREG54 "redrawn up to 20 times until the word has not been written before"): M20 is reproduced by definition. Counted as a held-out metric in 6 sources.
- FIT-only pools are correctly installed (`scripts54/common54.py:43-80`, `sim54.py:20`). LES fallback prediction was stated in advance and confirmed; that part is clean.
- The line-grammar tables (`results53/fit.json`) are FIT-only; rule types and the prefix/stem lists come from full-corpus rounds 47/51: stated.

### Round 58
- **The joint-match gate has no passing positive control.** `VOY_orig` (FIT Voynich's own words) was preregistered with "expected: reproduces most word-level metrics" (`scripts58/PREREG58_VERBOSE_SPACING.md:59`). It reproduces 8 of 23 and fails M5 (4.38 vs 4.11, z -7.4), hapax and doubling (`REPORT58:81,94`). The report explains it (FIT words are longer; half-length stream doubles the duplication) but does not mark the gate as uncalibrated. Per seed, no corpus of any setting, `VOY_orig` included, comes within 7 sd_V of Voynich on h2, type/token and length jointly (`chk_results.py`). The gate (`scripts58/583_score.py:82-86`) is therefore unreachable on this split and "no setting matches" is true but uninformative as a z statement. The raw-value trade-off is the result.
- The near-miss `SEL_seq` (max |z| 2.27) is near only because its seed sd is large (h2 seed sd about 0.11 against sd_V 0.033); against sd_V alone it reproduces 1 of 23.
- Random-offset duplication inflates doubling in every non-SEQ row and in rounds 53/54 text sources; r58 found and reported this (verdict 6). Good.
- Space model: trained on FIT gaps only, features with count < 5 dropped, EVAL untouched (`scripts58/common58.py:107-161`). AUC is teacher-forced on the true length-so-far (stated). My additions: context-only AUC (length feature neutralised) 0.984 on EVAL; free-running greedy decode word-token F1 0.768. Tokenizer leak is negligible: a multi-letter unit could span the gap at 272 of 30,940 word gaps (0.88%).
- 25 settings, 30 seeds, prereg and code match; D1/D2 declared.

## 3. Minimal fixes

- **Rounds 53, 54, 58 (and the wording of 37, 47): corrected rule + rescoring script.** `review/fixes/rescore_ceiling_53_54_58.py` adds `review/fixes/rescore_ceiling_53_54_58.py` (reads the published `scores.json`, writes nothing). It prints (a) the Voynich FIT-vs-EVAL self-ceiling row and (b) every setting's count with the seed sd removed. Applies cleanly (`git apply --check`), runs in under a second. Corrected rule for any further simulator round: report each count next to the self-ceiling and the shuffled-Voynich count; score with sd_V only (or an equivalence test, TOST with a stated margin per metric) so a noisy setting cannot pass; rank by D on sd_V-only z, not by count; do not attach "improves/equal" to differences below the seed-to-seed sd of the count (estimate it by bootstrapping seeds).
- **Round 54 wording (for README/registry, not the report):** "at the self-ceiling (13 of 23, the same as the Voynich FIT half and the shuffled Voynich); no source is distinguishable from another by the count; verbLat matches hapax and Zipf only (h2 marginal, doubling an artefact of repeated passages)".
- **Round 53:** leak already removed in round 54 (`W_grilleF_G53`, 10 of 23). Corrected statement: "12 with full-corpus word material, 10 with FIT-only material". Rerun spec for a fair split: stratify pages within section x Currier x hand into FIT/EVAL (so the ceiling rises), keep the quire split as a second, harder transfer test.
- **Round 47:** `review/fixes/r47_a1_contrast_sensitivity.py` adds `review/fixes/r47_a1_contrast_sensitivity.py` (imports round 47's functions, prints the preregistered contrast beside G vs all other lines). Corrected rule: "no space effect of OR >= 2; G vs all other lines z -2.4, weak effect indicated, not certified". Rerun spec for Part B: replace E by the reflowing S+ scribe (fill each line to its capacity, abbreviate only when the next word does not fit), run M at Voynich's 0.19 rate.
- **Round 58:** corrected rule: the joint match must first be passed by a Voynich control (EVAL-half words re-laid, or FIT words on a within-section split); until then quote raw values only. Rerun spec: `VOY_orig` with SEQ and with a full-length stream (FIT words cycled without repeated passages).

## 4. Cross-round notes for synthesis

**Robust**
- **Closed line.** Word-end to next-word-start dependence is absent across the line break and strong inside the line, at equal power. My control: per page, sample as many within-line junctions as the page has breaks and use the same within-page permutation null. Full corpus: breaks z +0.1 (n 3,283); interior junctions z +34 (sd 2.6 over 10 samples); penultimate-to-last pair +35; first-to-second pair +37. EVAL half: 0.0 vs +18. It is not just the edge rules overwriting the edge glyphs: with features the line-start prefix and line-end marker do not touch, penultimate unit of the previous word vs second unit of the next gives interior z +11.7 against break -0.3; first unit vs first unit, interior +8.9 against break +0.2.
- **Line-start prefix + stem** (Y3 0.19-0.21 in both halves) and **first-glyph alternation at lag 1** (Y6 0.48-0.52 in both halves) transfer across the quire split. Lag-2 excess (1.16-1.20) is real in both halves and not explained by lag-1 avoidance.
- **Line-first words are longer** (1.087, z +11), and a plain word-wrap produces the same (S0 1.26, Herbarium 1.20). Not a line-start rule.
- **Word-break predictability.** A local glyph-context model trained on FIT quires predicts EVAL word breaks at AUC 0.987 (0.984 without the length feature; baseline 0.80). Spaces are close to a deterministic function of the neighbouring glyphs. The same model under-spaces every letter-cipher stream.
- **Twins.** No tested mechanism gives the qo/o and ch/sh pair shares (0.54, 0.25) unless calibrated to them; position-free twin swapping leaves the qo/o positional asymmetry (M16) at a third of Voynich's in every grille/table/slot/copy source (r54 verdict 7). Only abbreviation sources, where qo/o comes from the source text, reach it.
- **h2 with short words** is the unsolved word-level constraint: grille reaches word shape with h2 3.0-3.1; verbose cipher reaches h2 about 2.7 with 8-11 unit words; no re-spacing gets both (raw values, r58).

**Fragile**
- "Line-final m/g is not tied to space" (r47): contrast-dependent, z -1.6 to -2.4, 90 pages. Downstream rounds cite it as settled.
- The line-end marker rate is section-specific (m/g share 0.04 to 0.33 by section x Currier; r54 prereg), so any whole-corpus "fixed end marker" statement averages over a fourfold range. LES transfers only where FIT has the section.
- Y2's size (135 vs 75 between halves) and every count-type metric (M10, M11) across halves.

**Artefacts of shared code or data choices**
- The |z| <= 2 count with seed sd (one function, `372_score.py::zscores`, imported by all five rounds): rankings, "improves/equal", G3-adjacent "nearest centroid to Voynich" remarks.
- The quire split = section split: a self-ceiling of 13 of 23.
- Random-offset chunking of text streams (r53 abbr, r54 text sources, r58 non-SEQ): produces doubling near 1.0-1.2 that sequential reading does not (0.5).
- Full-corpus slot/chunk pools (`sim37.pools`) in rounds 37, 47, 53.
- Simulators are laid on the Voynich token-count skeleton with no reflow (all five rounds), so anything that depends on line fullness (X1, r47 rule E) is not really modelled.

**Dependencies**
- Corpus: all five use `voynich_running` 10b only (35,070 tokens). None uses corpus 10. No label tokens, so the round-18 label result is untested by every simulator.
- 15b battery: M24 only, in r37/r47 and the full-corpus secondaries of r53/r54 (`results15b/ranking.json` weights, scale, tau 1.090). No verdict depends on it; it is dominated by vocabulary size (grilles 19-66, everything else 1.4-2.5, shuffled Voynich 0.28). It does not see line structure at all.
- Line boxes: r47 A1 only (round-22 manifest, 90 pages).

**Contradictions**
- r47 "fixed positional end marker, not space" vs r53/r54 "the marker rate does not transfer between parts of the book" vs A1's graded gap by last glyph: not a contradiction in data, but the one-rule summary is wrong.
- r54 "verbose cipher reproduces doubling" vs r58 "doubling depends on repeated passages": r58 is right.
- r53 "12 of 23 held-out" vs r54 `W_grilleF_G53` 10 for the same model without the leak.

## 5. New test ideas

1. **Edge-stripped closed-line test with a section-stratified split (attack on the strongest finding).** Prediction if lines are truly independent units: zero cross-break dependence for every feature pair, in every section x Currier cell, including whole-word identity and stem class. If instead the text is running text whose edges are rewritten, interior features (penultimate unit, stem after stripping s/d/t/o/sh and final m/g) carry across the break. Positive control: Bede/Dante on the skeleton with the r53 LS + LE rules applied on top (must still show interior carry-over); negative: shuffled Voynich. Expected effect if running text: z of 5-10 at n 3,283 (interior equivalent is +9 to +12). My spot check already gives -0.3 and +0.2; the full version adds word-identity and per-cell tests. Separates "line as generation unit" (grille/table, line-bounded copying) from "edge rewrite over running text" (cipher, abbreviation).
2. **Reflowing margin scribe vs positional marker, per section.** Fit both on line boxes: P(line ends in m/g) as a function of page-normalised remaining room, within section x Currier x hand. Positive control: S+ scribe; negative: PM. Expected: if space matters, OR 1.3-1.6 per third of room (below r47's power; pooling G vs all others and using all 90 pages by cell reaches about 80% power at OR 1.5). Separates abbreviation shorthand (predicts a room gradient, strongest where lines are tight) from marker/line-grammar generators (flat). Could falsify r47's headline.
3. **Space model as a discriminator instead of the count.** Train the r58 space model on each contender's own output (grille, slot, verbose, abbreviation, Timm, real languages, encrypted Bede) and test break AUC within and across corpora. Voynich: 0.987 held out. Prediction: slot/grille generators give AUC near 1 by construction; natural languages and letter ciphers of them give 0.7-0.85; a verbose cipher with positional (initial/medial/final) chunks sits high only if chunk sets are disjoint by position. Positive control: a language with strong final-form marking (Hebrew/Arabic transliteration with finals). Effect size: 0.1-0.25 AUC gaps. Separates "spaces are positional glyph variants" from "spaces are plaintext word breaks".
