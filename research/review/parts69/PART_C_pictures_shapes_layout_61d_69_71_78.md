# Part C (review 69+): pictures, shapes, layout. Rounds 61d, 69, 71, 78

Read at the detached worktree of origin/main (`0c9cfa7`). Nothing in the research tree was edited.
New files only:
- checks: `review/checks69/C/chk61d.py`, `chk69.py`, `chk71.py`, `chk78.py`, `chk78_lexical.py`
- reference fix: `review/fixes69/r78_lock_stability.py`

All checks ran on CPU, 1 thread, `nice -n 10`. They import the published functions and write nothing.
No check needed a missing input. Corpus 10b came through the `data10/corpora10b.json` symlink.
No published p-value or count was rerun in full.

House rules kept: no meanings, numbers against controls only. The project owner's words are quoted only where the reports quote him.

## 1. Verdict table

| Round | Grade | One-line reason | Spot check: reported vs reproduced |
|---|---|---|---|
| 61d | sound with caveats | "Not interpretable" follows the rule. The positive control is easier than the real data, so the f/p number is a ceiling. The judges are one model family. | PC1 42/60, NC1 0/60, NC2 1/60, f/p 17/150 vs k/t 9/150, D +0.053, z +1.66, p 0.069: **identical** (`chk61d.py`, seed 61420) |
| 69 | sound with caveats; headline mildly overstated | The coherence nulls permute the right unit. The only "drawn" attribute that passes (posture = box aspect) is partly enclosure geometry, the same kind of built-in effect as colour. The blind-reader ARI is inflated by all-singleton pages. Exploratory F p-values leak into the reading. | C9 eta² 0.609 vs null 0.430, p 0.0005; C1 0.291/0.300, p 0.61; C8 0.561/0.515, p 0.145: **match** (`chk69.py`, 4,000 perms) |
| 71 | sound with caveats; verdict understated for M1 | The rule-following label "uninformative for every measure" is right for the 17-test Holm family. But the review's own prediction (a 0.10 to 0.20 o-initial step at cut 5) is excluded by the data: rings strongly, labels at p about 0.03. | labels M7 T2 0.0051, T3 0.0071, rank 1; M8 0.0051/0.0167; labels M1 0.718; rings M1 0.423: **identical** (`chk71.py`) |
| 78 | sound with caveats; ring part and the #292 answer overstated | Label register within page: certified-grade (page unit, both nulls, powered plant, negatives pass, blocks agree, corpus 10b). Ring register: a candidate (8 pages, 7 of them hand 4 astro/cosmo, block versions not significant). The image lock is unstable across the four published settings. "Layout, not word class" is not tested. | RING F_o D +0.175, 8 pages, 7 up, p_sign 0.0078; LABEL +0.258, 33/29; ZL openers 45/79 vs E 23.6: **identical** (`chk78.py`) |

The first review's five problem types, per round:

| Problem type | 61d | 69 | 71 | 78 |
|---|---|---|---|---|
| (1) "N of 23" or tau as a gate | absent | absent | absent | absent |
| (2) wrong-unit null | minor (items cluster up to 4 per page; within-hand perm) | right unit for C; G miscalibrated, disclosed | right; leaf-side block null added | **fixed**: page sign-flip and locus permutation, both required |
| (3) void / wrong-regime positive control | **yes**: composites cleaner than real crops, d set beside the staff | text controls 0-62%, labelled uninformative | 0.15 shift control fails; labelled | label/ring F_o plants are in-regime (0.20 planted vs 0.18 to 0.26 observed); opener control 40% |
| (4) same-model readers, narrow image base | three `sonnet` judges, stated; kappa reported as "good" | agent blind reader, 4 pages, two of them trivial | n/a | by-eye ring bands by the author, who had seen ZL first/last words (disclosed) |
| (5) claims vs scoreboard | registry not updated; README prints S3 p 0.0001 | registry not updated (`bath-water-downstream-dirtier` still cites 24b) | registry not updated (`zodiac-figures-follow-sign-properties.yaml:31` still says "#295 asks…") | K03/K30 not updated; README says "labels and rings" without the ring caveat |

## 2. Round 61d: gallows f/p, blinded visual judgment

**Timing (forking paths).**
- Prereg PR #299 merged 15:43:50. Results committed 15:49:29.
- I checked the judges' working files. `r61d_packet/J{1,2,3}/answers.tsv` have mtimes 15:46:53 to 15:47:18. The sheets have 15:42:12, and the J directories 15:44:16 to 15:44:29.
- So the judges ran after the prereg merge, as claimed.
- `61d1_score.py` was committed with the results, not with the prereg. Its scoring matches the prereg text, with one disclosed difference: the code-cleaning rule (`61d1_score.py:10-11`) was never triggered.

**Does the code do what the prereg says?** Yes.
- Majority-yes, the within-hand permutation (`61d1_score.py:72-83`, `:121-126`), Fisher tests, Holm over S1-S2, and Fleiss/Cohen kappa all match.
- Judges' answers are complete: 495/495 each.

**Who were the judges?**
- Three fresh `sonnet` subagents (PREREG61d:31, REPORT61d:35). That is the same model family as the coordinator.
- The report says they are LM vision agents (REPORT61d:118). It also calls the agreement "good" (REPORT61d:13). On f/p and k/t alone, Fleiss kappa is only 0.51.
- Kappa across three sessions of one model is consistency of one reader type, not validity. The report never says this in so many words.
- The validity argument rests on the controls (d 70% vs o 0%, null letters 2%), and that part is fair.

**Was the key blind?**
- The packet held only sheets. `key.json` sat in the repo tree (`results61d/key.json`), outside the packet, and the judges were told not to open other files.
- No judge transcript is archived, so whether the key was ever read cannot be verified.
- The answer pattern argues against a leak: o-composites got 0 yes, and f/p only 11%.
- Paths name the project (disclosed, REPORT61d:123).

**Positive control: regime.** This is the main caveat.
- Looking at `results61d/judged.png`, the composites look like a different class from real ink. They have a smooth grey staff and a clean bar.
- The d core sits *beside* the staff, its centre 0.10 to 0.60 core widths to the right (PREREG61d:22, `lib61d.py` `composite_native` docstring). So the 8 is mostly unoccluded.
- A real f/p whose loop were an 8 would be fused with the staff and with neighbouring ink.
- So PC1 (70%) is sensitivity in an *easier* regime than the data. The true detection rate for a fused 8 is ≤ 0.70.
- This cuts one way only. The f/p rate of 0.113 cannot be scaled up by much, because the control is already the favourable case.

**Neighbour ink.**
- The first "flat-bar f" on the contact sheet is a mis-crop showing a d plus a, voted 3/3 yes (REPORT61d:121 notes it).
- f/p crops are wider than k/t (median width/height 0.90 vs 0.80, `chk61d.py`), so they carry more neighbour ink.
- Restricting to compact crops (w/h ≤ 1.0) leaves the ratio about the same: f/p 14/97 (0.144) vs k/t 8/137 (0.058).
- So the small lean is not a width artefact, but the mis-crops mean some f/p "yes" votes are about a neighbouring d.

**Power.**
- With n 150 and k/t at 0.06, the one-sided α 0.01 rule has about 7% power at a true f/p rate of 0.10, 59% at 0.15, 93% at 0.20, and 100% at ≥ 0.30 (`chk61d.py`, binomial simulation against the observed permutation critical value).
- The "supported" bar (f/p ≥ 0.50) is excluded by the data whatever the control did. The observed 0.113 has an upper 95% bound of about 0.17. Even divided by the control's 0.70 sensitivity, that is about 0.24.
- So the report's line "Raw numbers do not support 'f/p are an 8 + staff + bar'" (REPORT61d:7) is justified. It is not merely raw.

**Smaller points.**
- README:70 prints the S3 soft-score "p 0.0001" for a round whose controls failed. That is the same fault the first review flagged for 61b (README:69-70 then).
- The soft score is "unsure"-driven (J1/J2 about 41% unsure on f/p). J3 gives f/p and k/t the same yes rate (0.07). Read it as hesitation, not detection.
- The f57v repeat-4 alignment is unverified (REPORT61d:110). Correctly labelled.

**Verdict follows.** "Not interpretable; raw does not support" is correct.

Grade: **sound with caveats.**

Minimal wording fix (README:70 and the registry): "Not interpretable (PC1 70%). The composites are an easier case than real f/p, so 0.70 is a ceiling on sensitivity. Even so, f/p's 11% (upper bound about 0.17) rules out the 'most f/p visibly contain an 8' reading at this scan resolution. Kappa is agreement between three sessions of one model." Drop "p 0.0001".

## 3. Round 69: bath figures as groups vs flow stages

**Timing.**
- Prereg merged 15:23 (`d46f982`), results 15:50 (`716dd45`).
- A debugging dry run that saw the statistics once is disclosed (REPORT69:138). So is the exploratory addition made after G failed (REPORT69:139).

**Who made the groups? Were they blind to the text?**
- Groups are round-66 pass-1 pool/vessel nodes. They were fixed before round 69 and before any text was located (`lib69.py:21-23`, PREREG69:25). So they are blind to text statistics.
- They are not blind to the figures: the round-66 reader saw the images, which is unavoidable.

**Blind reader.**
- `results69/agreement.json` gives a figure-weighted ARI of 0.90 over 4 pages (28 figures).
- Two of the four pages (f79v, f83v) contain only single-figure vessels. There, `lib69.ari` returns 1.0 by the degenerate branch (`lib69.py:79-80`). The agreement on those pages carries no information.
- Without them the ARI is 0.856 (n 20; `chk69.py`). It still passes the 0.6 gate.
- None of the large pools (f75v with 19 figures, f84r, f78r, f81v) was blind-checked.

**Coherence tests (C).**
- The null permutes figures among groups within page (`693_tests.py`, `EtaPages.perm`). That is the right unit for "does group membership explain variance". It is not the round-66 fault.
- Reproduced: C9 posture eta² 0.609, null 0.430, p 0.0005. C1 headwear 0.291/0.300, p 0.61. C8 size 0.561/0.515, p 0.145.

**Main caveat: posture is box aspect** (`693_tests.py:47`, `log(h/w)`).
- `results69/groups.png` shows pool figures drawn as rows cut at the water line, while vessel figures are often whole.
- My check: posture coherence is *not* a pool-vs-vessel effect (node type alone gives eta² 0.140 vs null 0.164, p 0.59).
- It *is* strong among pools on the same page (pools only: 0.392 vs 0.151, p 0.0002, 8 pages, 171 figures).
- So different pools on one page are drawn at different truncation depths and shapes (for example f84r's upper ornamented tubs against its lower pool). That is enclosure geometry, partly built in, exactly like the colour windows that the prereg already set aside (PREREG69:33).
- The verdict treats posture as a "drawn attribute" that supports the project owner's model on the drawing side (REPORT69:7, :10, :122: "figures drawn in a similar posture").

**Exploratory F test** (`695_lackfit_exploratory.py`). It is labelled exploratory, but it leaks into the reading.
- REPORT69:20 and :91 ("Pools therefore differ in posture, colour and (exploratory) items and size…") and the README row cite it.
- It is a parametric F on binary and count attributes, with 49 singleton intercepts. It was calibrated only on Gaussian simulations.
- On real data it gives "holds" p 3.5e-7, against the permutation C3 p 0.028 for the same attribute. A 5-order gap points to anticonservatism on non-Gaussian, spatially clustered data.
- The docstring (`695:3`) describes a pooled height slope. The report column (REPORT69:70, :87) quotes the page-slopes version. The code computes both; cosmetic.

**Model comparison.**
- The group model contains every flow model (stated).
- kNN does as well as or better than group membership (hue 0.45 vs 0.38, posture 0.14 vs 0.09; REPORT69:18). This is the most important result of the round and is stated honestly.

**Text tests T1/L1/M1.** Positive controls 62%, 3.5% and 0%: uninformative, labelled correctly. The extra "strong plant" check (REPORT69:114) is one run, not preregistered. Harmless.

**Verdict.**
- "Pools are real units of the drawing; nothing shows that they are separate written entries" is right.
- "the project owner's model is partly supported on the drawing side" (REPORT69:7) is the overstated part. Pools are drawing units by definition. The only drawn attribute that clusters is a box-shape proxy that enclosure geometry partly produces, and page closeness predicts it as well as the pool does.

Grade: **sound with caveats (headline mildly overstated).**

Minimal fix (wording; no rerun needed):

> "Figures in one enclosure share water colour and box shape, both partly set by the enclosure itself (shared water window; truncation at the water line). Headwear, items and size do not cluster by group under the preregistered test, and closeness on the page predicts as well as the group. The project owner's 'different groups … the writer is writing on' is untested on the text side (controls 0-62%) and not supported on the drawn attributes he named."

Also:
- Report the blind ARI without all-singleton pages (0.86).
- Keep `695` out of the README row.
- If the F test is kept, make it a permutation F at the pool level.

## 4. Round 71: does the zodiac text step at Taurus/Gemini?

**Timing.** Prereg 15:58, results 16:07. D1 (extra splice and offset controls) is disclosed.

**Code vs prereg.**
- Matches: PERMANOVA F per cut, exact 792-split T2, 5,040-order leaf-side T3, 10,000-order scan.
- Reproduced exactly: labels M7 T2 0.0051, T3 0.0071, rank 1; M8 0.0051/0.0167; M1 labels 0.718, rings 0.423 (`chk71.py`).

**Nulls and unit.** Panels are the unit. The leaf-side block null is the #293 correction for panels sharing a leaf side, and it is used as a gate. Fair.

**Power at the planted 0.15 shift.**
- At cut 5: T2 < 0.05 in 65% (labels) and 90% (rings) of replicates, but at the 17-test Holm level in 0% and 1%. Located by the scan in 0% and 16.5%.
- The Holm-17 family on 12 panels, with a T2 floor of 0.0013, is what kills power. The prereg built that in (PREREG71:62, :86).
- So "weak test" is a fair label for the *family*. By the prereg's rule (PREREG71:66) the strict label is "uninformative", and the report says that (REPORT71:40).

**Understated for M1.**
- The review's prediction (o-initial step of 0.10 to 0.20 at Taurus/Gemini) can be tested as an equivalence.
- Under the same exact panel-exchangeable null, shift the right-hand panels by +0.15 and ask how often a split gives a difference as low as observed:
  - rings: observed after-minus-before -0.032 (se 0.037), p < 1/792;
  - labels: +0.024 (se 0.066), p 0.028 (`chk71.py`).
- So a +0.15 o-initial step at cut 5 is excluded for ring text and disfavoured for labels.
- REPORT71:42 ("the test cannot see a step of the predicted size") is too pessimistic for M1. That sentence is true of the Holm family, not of the single prediction the review made.
- This is post hoc (no equivalence test was preregistered), so it is a candidate statement, not a certified one.

**Drawing step.**
- 71 places it at cut 4 (f71v | f72r1, a leaf boundary), not cut 5 (REPORT71:29).
- That refines round 64's "between Taurus and Gemini": the step is at the leaf boundary inside Taurus.
- This is a useful correction and should reach the registry (`zodiac-figures-follow-sign-properties.yaml:27`).

**Label vocabulary at cut 5** (p 0.005, block 0.007). It is correctly not certified and correctly read against drift: natural texts give 1 to 4 of 17 at p < 0.05, Timm 14 of 17.

**Problem types.** (1)-(4) clean. (5): registry not updated.

Grade: **sound with caveats (M1 conclusion understated).**

Minimal fix (wording):

> "Nothing passes the 17-test family; the family is uninformative. For the review's specific prediction, a 0.15 o-initial step at cut 5 is excluded for ring text (exact panel null) and disfavoured for labels (p 0.03); post hoc, candidate. The drawing step sits at the f71 | f72 leaf boundary (cut 4)."

Reference: `review/checks69/C/chk71.py`.

## 5. Round 78: layout register within page; ring openers from the images

**Timing.**
- Prereg merged 16:34 (`567039d`), results 16:58 (`a6de760`).
- `data78/ring_bands.json`, which the prereg requires "before any opener count" (PREREG78:58-60), was committed only with the results. The order cannot be verified from git.
- Deviation 1 (REPORT78:101) discloses that the band-to-line assignment changed after a first run that printed lock status, r and gap sizes. No opener counts were printed then. Acceptable, disclosed.

**Code vs prereg (test A).**
- `lib78.paired_test` (`lib78.py:182-266`) implements both nulls. The exact sign-flip over pages (`:235-239`) and the whole-locus permutation within page each must hold (`p = max`).
- The page is the unit. The round-65 fault is fixed.
- Reproduced: RING F_o D +0.175 (8 pages, 7 up, p_sign 0.0078, p_perm 0.0005); LABEL +0.258 (33 pages, 29 up); ZL openers 45/79 vs E 23.6, so the review's 47/79 replicates on corpus 10b (`chk78.py`).

**Controls.**
- The F_o plants (0.20 on within-page-shuffled Voynich, Bede, Dante) are detected 100% for RING/LABEL TOK. That is the same regime as the observed effects (+0.18, +0.26).
- The 0.10 plant gives the floor: RING 50%, LABEL 100%. Note that RING TOK is only half-powered at 0.10.
- Negatives pass for F_o and ot/ok, both locus relabel and the language texts.
- The paragraph-split negative was void on the first run (numpy string truncation, REPORT78:104). The rerun (`results78/controls_parasplit.json`) gives 0 to 7%: passes.
- F_end fails its negatives (83-100%) and is correctly not used.
- LABEL qo is borderline (13%), disclosed.

**Strength, labels.**
- 33 pages: pharma 15, bio 10, astro 3, herbal 2, text-only 2, cosmo 1.
- Both nulls hold. The bifolium version passes (Holm 0.011). Hand x Currier has 5 cells, p 0.094, same sign.
- The effect survives against paragraph line starts (+0.40).
- My exploratory checks:
  - the o-excess remains among words that are not qo-initial (D +0.228, p 0.0005);
  - in a combined "o or qo" feature it is +0.113 (p 0.0013).
- So it is not just a q-drop. This is **certified-grade** as "label words are o/ot/ok-rich and qo-poor relative to the same page's paragraph text".

**Strength, rings: a candidate, not "strong".**
- 8 pages. Seven are hand 4 astronomical/cosmological (f67r1 to f70r2), plus f86v4 (hand 2).
- f68r1 contributes 5 ring words.
- The exact sign-flip floor with 8 pages is 0.0039; observed 0.0078.
- The bifolium block version: 4 blocks, p 0.063. Hand x Currier: 2 cells, p 0.25. Neither is significant.
- Zodiac pages and the rosettes drop out, because there is no P0/P1 text on them (fRos and f85r2 carry `Pb` = PISO).
- So the ring result says nothing about rosettes (round 65) or zodiac.
- "Holm 0.031, strong (D ≥ 0.15)" follows the prereg rule. But one quire of one hand carries it, so it should be carried as a candidate.

**"Layout" vs "word class": not separated.**
- REPORT78:11 answers #292's "word class or positional rule?" with "a property of non-paragraph layout".
- A within-page contrast between label text and paragraph text cannot tell a layout-conditioned spelling from a different lexical selection. Both predict the same within-page difference.
- Exploratory check (`chk78_lexical.py`, pooled, not within page):
  - 58.5% of label tokens and 75% of ring tokens are word types that also occur in paragraphs;
  - on those shared types the o-initial rate is still 0.53 (labels) and 0.39 (rings), against 0.20 in paragraphs;
  - label o-words whose q-form occurs in paragraphs while the o-form does not: 20 of 641.
- So the register is a *selection* among existing types, not a q-drop or prefix rule applied to paragraph words. That fits a word-class reading at least as well as a layout rule.
- The positional part of the question is test B, which is unresolved. So #292's question remains open. Labelling the result "layout register" is a name, not a discrimination.

**Test B: image-locked ring starts.**
- The rule is rotation-invariant (largest gap). The start choice is independent of the transcription.
- The gap-to-word mapping uses ZL word lengths (`782_ring_starts.py:98`). That is legitimate, and it is the only link to the transcription.
- Only 7 of 79 rings lock. The prereg's minimum is 15; the opener plant is detected in 40%. "Unresolved" follows the rule.
- **The lock is also unstable across the four published settings** (`review/fixes69/r78_lock_stability.py`):

| Setting | Rings locked | O (ot/ok at the gap start) | E |
|---|---|---|---|
| empty 0.02 (main) | 7 | 2 | 2.2 |
| empty 0.01 | 12 | 1 | 3.5 |
| empty 0.04 | 7 | 4 | 2.2 |
| merged uncertain spaces | 7 | 3 | 2.0 |

- 23 different rings lock in some setting. Only one (f68v3:14) locks in all four, and even its start word changes (`okosy` at 0.02/0.04/merged, `orkeeey` at 0.01).
- f72r2:32 (`olaiin` vs `otchey`), f86v4:2 (`sam` vs `o`) and f69v:3 (`doair` vs `dchy`) also change start word with the threshold.
- A "lock" therefore does not certify an alignment. Even the 7-ring numbers (2 vs 2.1; ZL 5 vs 2.1) carry no weight.
- REPORT78:85 reports only the lock counts per setting, not this instability.
- The bands (`results78/bands/f72r2.jpg`) show why: drawings intrude into the text bands. The largest gap is often a picture, not a start. That limits the rule itself, not only the lock.

**Verdict vs numbers.**
- Line 1 (labels): follows.
- Line 1 (rings): "strong" follows the rule's letter, but it should be a candidate.
- Line 2 (openers unresolved): follows, and is if anything generous to the instrument.
- REPORT78:11 (answer to #292): overstated.
- README:91 ("supported within page for labels and rings") should split labels (certified) from rings (candidate).

Grade: **sound with caveats (ring strength and the "layout, not word class" answer overstated).**

Minimal fix (wording):

> "Within page, label words are o-, ot/ok-rich and qo-poor relative to paragraph words (33 pages, certified). Ring words show the same direction on 8 astronomical/cosmological pages, 7 of them one hand (candidate; block versions not significant). The excess is a selection among existing word types; whether it is conditioned by layout or by word class is not separated. Ring openers: unresolved. The image lock is not stable across thresholds (1 of 23 rings locks in all four settings)."

Rerun spec, if wanted, into a new `results78b/`:
- A ring counts as locked only if it locks with the same start word in at least 3 of 4 settings.
- The lock rule must first reach ≥ 80% correct start recovery on a positive-control set: rings whose ZL start is confirmed by a drawn marker or by a human-read word boundary.

Reference: `review/fixes69/r78_lock_stability.py`.

## 6. README / CHANGELOG / registry lines vs the reports

| Round | README row | CHANGELOG | Registry |
|---|---|---|---|
| 61d | Matches the report. Prints S3 "p 0.0001" of a failed-control round (README:70); drop it. | Matches (CHANGELOG:20) | Not entered (`flat-bar-vs-hook-gallows`, `glyph-composition-bench-gallows`) |
| 69 | "Partly: pools are drawing units, not shown to be written entries" (README:82) is fair. It quotes the exploratory F test; keep that out. | Matches (CHANGELOG:19) | Not entered. `bath-water-downstream-dirtier.yaml:35` still gives the round-24b verdict; `obstetric-casebook` and `bathhouse-brothel-register` are not touched |
| 71 | "Not shown; weak test" (README:84). Better: "uninformative family; 0.15 o-initial step excluded (post hoc)". | Matches (CHANGELOG:16) | `zodiac-figures-follow-sign-properties.yaml:31` still says "#295 asks…"; drawing step at cut 4 not entered |
| 78 | "supported … for labels and rings" (README:91). Split labels (certified) from rings (candidate). | Matches (CHANGELOG:9) | K30 `labels-drop-qo` and K03 not updated with the within-page result; `glossary-label-list` untouched |

The first review's problem 5 (stale scoreboard) recurs for all four rounds.

## 7. Synthesis for this part

**Script shapes (f/p).**
- Four instruments (61 erase-and-match, 61b synthesis, 61c calibrated synthesis, 61d blind eyes) all show the same small f/p > k/t lean: 61c 19.3% vs 10.4%; 61d 11.3% vs 6.0%, p 0.069.
- None shows a recognisable 8.
- In 61d the favourable-case control (a clean d beside the staff) is seen 70% of the time, while f/p are seen 11%.
- **Close the line** "f/p visibly contain an 8 at this scan resolution": not supported, with a ceiling of about 0.24 on the visible-8 rate.
- Keep open only "an 8 below scan resolution", which no method on this scan can test.
- The small lean is robust in direction and uninterpreted. The loop of f/p differs from that of k/t, which 61b also showed by template fit.

**Pictures (bath).**
- Robust: pool-level colour coherence. Figures in an enclosure share water colour and box shape.
- Artefact-prone: posture and colour coherence are partly set by the enclosure.
- Fragile: anything about headwear or items by group (nulls; C2/C3 underpowered).
- Untested: the text side.
- Consistent with the review's round-66 correction (pool as unit). No contradiction with 66: hops plus height explain 1 to 19% of between-pool variance; 66's "duller with height" stands.

**Pictures (zodiac).**
- Robust: the drawing convention steps at the f71 | f72 leaf boundary (cut 4), refining round 64.
- Robust null for the specific prediction: no 0.15 o-initial step in ring text at Taurus/Gemini.
- Fragile: the early/late label-vocabulary contrast (drift-sized).

**Layout-linked o-register.**
- Robust: labels vs same-page paragraphs (+0.26 o-initial, +0.17 ot/ok, -0.15 qo).
- Candidate: rings vs same-page paragraphs (8 pages, one quire/hand).
- Not shown: rosettes/zodiac within page (no paragraph text there), and layout vs word class.
- Uncertified: ring-opener ot/ok excess. It replicates in ZL order on 10b (45/79), but the image method cannot test it (unstable lock).

**Against rounds 43 / 65.**
- 78 supports 43's direction (ring openers label-like) but cannot certify it.
- 65's rosette excess remains "foldout o-rich, not separable from page". Round 78 never tests fRos within page.
- No direct contradiction.

**Shared-data caveat.**
- 61d composites come from the round-30 aligned d crops on 38 source pages, drawn from the 90-page round-22 base (label purity 0.79). The misses in PC1 are attributed to bad d crops (REPORT61d:46).
- 69 rests on round-66 boxes and nodes. 71 and 78 rest on corpus 10b.

## 8. Test ideas (existing data)

**1. Word class vs layout spelling for the label register.**
- Prediction:
  - spelling rule: within page, a stem appears as o-X in labels and as qo-X / ch-X in paragraphs, more often than across pages; label o-tokens with a q- or ch-variant in the same page's paragraphs exceed a type-frequency-matched null.
  - word class: label types are a distinct selection, and the excess survives when label tokens are matched to paragraph tokens by type frequency and length.
- Positive control: in within-page-shuffled Voynich, convert 50% of label qoX → oX (spelling rule). The variant-pair rate must rise from about 0.03 (now 20 of 641) to ≥ 0.25.
- Negative control: label/paragraph assignment permuted within page.
- Expected: word class gives a variant-pair rate ≤ 0.05 and the o-excess survives matching (≥ +0.15); spelling rule gives ≥ 0.25 and the excess shrinks under matching.

**2. Ring starts with a validated aligner.**
- A blind reader (a human, or an agent given only unrolled strips without transcription) marks word boundaries and any drawn marker. Rotation-invariant start = largest gap or marker.
- Lock gate: the same start word under three thresholds.
- Positive control: rings whose ZL start sits at a drawn marker (f71r middle ring), plus synthetic rings with a planted gap. Recovery must be ≥ 80%.
- Negative control: random rotation.
- Prediction: transcriber artefact means O falls to E (about 0.30 of rings); a real start means O stays near 0.57 (45/79). With 30 or more locked rings, power is above 0.9 for that difference.

**3. Bath posture: group vs enclosure geometry.**
- Measure, per figure, the visible-body fraction (box bottom against the water line of its enclosure) from the round-66 water masks.
- Re-run C9 with the visible fraction as a covariate (Freedman-Lane, pool-level permutation).
- Prediction: if posture coherence is enclosure geometry, the residual eta² falls to the null (0.43); if pools are drawn as distinct groups of women, it stays at ≥ 0.55.
- Positive control: plant a per-pool posture offset of 0.5 sd on the residuals.
- Negative control: pool labels permuted within page.
- Expected effect: today's eta² 0.61 vs null 0.43; the covariate should remove most of the pools-only excess (0.39 vs 0.15) if geometry drives it.

## 9. Spot checks not run

- None skipped.
- Full reruns of the 61d judges (needs model calls), the 69 controls, and the 78 controls were not done, by rule.
- The 69 lack-of-fit calibration was not rerun.
