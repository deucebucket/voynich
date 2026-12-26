> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 48: is the text on a page about its picture? (the project owner, #105; also #106, #143)

Preregistration: `scripts48/PREREG48_TEXT_PICTURE.md` (PR #231, merged before any measurement). Scripts `scripts48/480-485`, results `results48/`. CPU only. No decipherment is claimed and no meanings are assigned.

## Verdict

1. **Picture vs text (partial Mantel): uninformative by the preregistered rule.** The Voynich number is flat: r = -0.003, p = 0.65 (4,300 within-scribe pairs on 118 herbal pages, 10,000 permutations). But the real-herbal positive control (*Cruydeboeck*) failed: it was detected in only 40% of noise seeds, against the 80% required. So the rule calls the Mantel part uninformative. The simulated positive control passed (100% at rho = 0.05) and the negative controls behaved (shuffle rejection 1%, languages p 0.38-0.58).
   - *Exploratory, not preregistered:* the herbal control failed because its page-distance covariate soaks up the signal (pages of one chapter sit next to each other). With that covariate removed it passes (85%). Dropping the matching covariates on the Voynich side leaves it flat (r = 0.0004, p 0.63). The Voynich null therefore does not seem to come from over-control, but this check is post hoc.
2. **Pharmaceutical labels and the matched herbal page: not shown, with the controls passing.** Of 20 documented fragment links that have a label, the label word occurs on the matched herbal page in **0** cases. Same-scribe herbal pages of matched length would give 0.60 hits by chance (p = 1.0). Allowing a one-glyph variant gives 1 hit against 2.60 expected. The *Cruydeboeck* control finds 10 of 10 (null 0.20, p 0.0001), and permuting the link targets rejects in 4% of seeds.
3. **Pharmaceutical page text and the matched herbal page: not shown.** The mean percentile is 0.45 against a null of 0.50 (p 0.83, 31 links).
4. **Picture measure:** identity-validated by the preregistered rule, but only just. The 4 usable documented herbal-herbal pairs rank high (mean percentile 0.77, p 0.028). The 28 fragment-to-herbal links do not (0.51, p 0.45; the "same plant" tier 0.45). Currier A/B is not predicted (0.76 vs 0.73, p 0.13).

**What this means for the project owner's question.** Nothing here shows that the herbal text is about its plant:
- picture-similar pages do not have more similar text;
- a plant drawn twice does not bring its label word, or similar page text, onto the herbal page;
- the label words of the copied plants (`daseky`, `koldarod`, `odalydary`, `loralody`, ...) mostly occur on no herbal page at all.

This is consistent with H-independent (the project owner). It is not proof. The main Mantel test is formally uninformative, and the picture measure is weak.

## The project owner's words (verbatim, #105)

> [project hypothesis, see Research Questions in the ledger]

- H-link: the herbal text describes its plant.
- H-independent (the project owner): the plants are familiar decoration, and the text is not about them.

## 1. Documented repeats used (`480_repeats.py`, `results48/repeats.json`)

Source: R. Zandbergen's voynich.nu quire pages (q01-q09, q15, q17, q19; fetched 2026-11-21 into `docs/history/sources/voynich_nu_pharma/`, not committed, like the other `docs/history/sources`). Petersen's fragment numbers come from the ZL transliteration `<!n>` comments.

- **31 pharmaceutical-fragment to herbal-page links** (30 fragments; fragment 150 points to two pages):
  - 9 in the **same** tier ("appears to be the same plant as"): f89v2#54→f48v, f89v2#61→f48r, f102r1#203→f37v, f102r1#204→f1v, f102r2#205→f47v, f102r2#206→f32v, f102r2#212→f18v, f102r2#213→f23r, f102v1#240→f19r.
  - 22 in the **similar** tier, for example f88r#11→f90r2, f99r#80→f51r, f100v#136→f90v2.
- **6 herbal-herbal pairs:** f6r-f51r, f17v-f96v, f19r-f2v, f39r-f95r2, f50r-f6r, f90r1-f3v. Two (f95r2, f90r1) are only in composite images, so 4 are usable for the image check.
- **Fragment labels:** 194 `@Lf` labels on the 16 pharmaceutical pages.
  - 113 are assigned by a ZL comment and 46 by order.
  - 35 are unassigned (f101r, f101v and f102r1 carry almost no fragment labels).
  - 20 links have both a label and herbal text.

## 2. Picture similarity (`481_picture.py`, `results48/picture.json`)

Method:
- **Plant region:** the round-24 pigment classifier (`paintlib24.classify`, thresholds unchanged), then `paint_region` with holes filled.
- **Features:** a colour block (hue histogram, pigment shares, chroma), a shape block (aspect, extent, solidity, perimeter, Hu moments, profiles, component count) and a texture block (gradient orientations, edge density, darkness).
- **Distance:** the mean of the three z-scored block distances.
- **Coverage:** 120 single-image herbal pages. f90r1, f90r2, f90v1, f90v2, f94v, f95r1, f95r2, f95v1 and f95v2 appear only in composites and were excluded.
- **Pharmaceutical images:** 445 paint components across 12 images. Containers are included as noise.
- **Embedding:** none. There is no CPU image model under `var/`.

| Validation | n | statistic | null | p (one-sided) |
|---|---|---|---|---|
| V1 fragment→herbal, all links | 28 | mean percentile 0.506 | 0.50 (sd 0.054) | 0.45 |
| V1, same tier | 9 | 0.447 | 0.50 (sd 0.096) | 0.71 |
| V1 by block: colour / shape / texture | 28 | 0.529 / 0.433 / 0.578 | 0.50 | 0.30 / 0.89 / 0.072 |
| V2 herbal↔herbal pairs | 4 | 0.768 (0.82, 0.99, 0.72, 0.54) | 0.50 | 0.028 |
| V3 Currier A/B from 5 nearest pictures | 118 | accuracy 0.763 | 0.726 (sd 0.031) | 0.13 |

Reading: identity-validated under the preregistered rule (V2 passes), but on 4 pairs. V1, the larger test, fails. Matching a small fragment against a whole plant, using page-level colour and shape features, does not recover the documented copies. The measure picks up some plant resemblance at best.

## 3. Picture vs text: partial Mantel (`482_text_mantel.py`, `results48/mantel.json`)

Set-up:
- **Pages and pairs:** 118 herbal pages with at least 20 paragraph tokens. Pairs are formed only within a hand x Currier stratum (1/A 91 pages, 2/B 20, 5/B 6, 3/B 1): 4,300 pairs.
- **Covariates partialled out:** same quire, same bifolium, same folio, length difference, mean length, and bound-order distance.
- **Method:** Smouse residual method with 10,000 permutations within strata.

| Test | r | null mean (sd) | z | p | Holm |
|---|---|---|---|---|---|
| **Primary: combined picture x word TF-IDF** | **-0.003** | 0.012 (0.039) | -0.39 | **0.65** | |
| picture x glyph-trigram TF-IDF | 0.077 | | | 0.070 | 0.35 |
| picture x word Jaccard | -0.015 | | | 0.62 | 1.0 |
| colour x word TF-IDF | -0.009 | | | 0.65 | 1.0 |
| shape x word TF-IDF | -0.018 | | | 0.84 | 1.0 |
| texture x word TF-IDF | 0.017 | | | 0.36 | 1.0 |
| no covariates (descriptive) | -0.017 | | -0.70 | 0.76 | |
| stratum 1/A only (2,000 perms) | -0.023 | | -0.61 | 0.72 | |
| stratum 2/B only (2,000 perms; exploratory) | 0.212 | | 2.05 | 0.018 (uncorrected; 2 strata tested) | |

Own-shuffle null (30 within-stratum text shuffles): mean 0.008, sd 0.036; the observed value gives z = -0.30 and ratio -0.35.

Controls:

| Control | Requirement | Result | |
|---|---|---|---|
| PC-sim: Bede on the Voynich page sizes, 6 own words per picture cluster (30 clusters), rho share replaced | ≥80% at rho 0.05 | rho 0.02: 75%; **0.05: 100%**; 0.10: 100% | pass |
| PC-herbal: *Cruydeboeck*, 47 pages of 150 tokens from 10 chapters; picture = same chapter + noise at AUC 0.75 | ≥80% | **40%** (mean r 0.038) | **FAIL** |
| NC-shuffle: Voynich texts permuted within hand x Currier (100 seeds) | ≤10% rejection | 1% | pass |
| NC-lang: Bede / Dante / Timm-style on the page skeleton | p ≥ 0.05 | 0.38 / 0.53 / 0.58 | pass |
| Substitution-encrypted Bede | | identical to Bede by construction (cosine and Jaccard are invariant under letter substitution) | |

Exploratory diagnosis (`485_exploratory.py`, `results48/exploratory.json`, 2,000 permutations, 20 seeds), PC-herbal detection rate by covariate set:

| Picture strength | length + page distance (prereg) | length only |
|---|---|---|
| AUC 0.75 | 40% | 85% |
| AUC 0.90 | 70% | 100% |

On the Voynich side, length covariates only gives r = 0.0004 (z -0.36, p 0.63). The failure comes from the control's design: in a real herbal, pages about one plant are adjacent, so the distance covariate removes the plant signal. In the Voynich, removing the order and codicology covariates changes nothing.

## 4. Labels on copied plants (`483_labels.py`, `results48/labels.json`)

| Test | n links | observed | null (10 same-scribe, length-nearest herbal pages) | p |
|---|---|---|---|---|
| R1 exact: label word on the matched herbal page | 20 | **0 hits** | 0.60 (sd 0.71) | 1.0 |
| R1 near (one-glyph variant, label words ≥ 4 glyphs) | 20 | 1 (f99v#110→f34v) | 2.60 | 0.99 |
| R1 exact, strict preregistered label assignment | 17 | 0 | 0.60 | 1.0 |
| R1 exact, same tier only | 5 | 0 | 0.00 | 1.0 |
| R2: pharma page text vs matched herbal page (mean percentile) | 31 | 0.452 | 0.50 (sd 0.056) | 0.83 |
| PC-R: *Cruydeboeck* plant name on another page of its chapter | 10 | 10 | 0.20 | 0.0001 |
| NC-R: link targets permuted (100 seeds) | | 4% rejection | ≤10% | pass |

**Examples (label words only, no meanings).** Each label is given with its fragment link and the number of herbal pages (out of 118) that contain the word:

| Fragment link | Label | Herbal pages containing it |
|---|---|---|
| f102r2#212 → f18v (same) | `koldarod` | 0 |
| f102r2#213 → f23r (same) | `odalydary` | 0 |
| f102v1#240 → f19r (same) | `loralody` | 0 |
| f89v2#61 → f48r (same) | `daseky` | 0 |
| f89v2#54 → f48v (same) | `chokam` | 1 (not f48v) |
| f99r#80 → f51r | `oaro` | 0 |
| f99v#95 → f44r | `otoldy` | 5, not f44r |
| f89r1#25 → f57r | `otoldy` | 5, not f57r |

Two fragments that resemble two different plants share the label `otoldy`. Twelve of the 20 label words occur on no herbal page at all. That fits round 18 (labels have their own word shape).

**Power note.** Because most label words are absent from herbal text, the R1 null expects only 0.6 hits. Three hits out of 20 would already be significant (p ≈ 0.02). A label vocabulary shared with the plant's page, as in a real herbal (PC-R 10/10), would have been seen. Weak or occasional sharing would not.

## Limits

- The main Mantel verdict is formally **uninformative**, because PC-herbal failed. The exploratory diagnosis points to the control's design, not to the Voynich test, but it was not preregistered.
- **The picture measure is weak.** It does not recover documented fragment copies (V1 0.51). The identity validation rests on 4 herbal pairs. Plant identity at the level a botanist sees is not captured, so a real text-plant link that tracks botanical identity rather than overall colour and shape could be missed.
- The repeat lists are one researcher's lists (Zandbergen, building on Petersen and Knowles), with tiers "same" and "similar". Mark Knowles's fuller list was not available.
- Labels are assigned to fragments by ZL comments, or by order where the counts match. Order assignment can misplace a label within a page. The strict variant gives the same 0 hits.
- 9 herbal pages that appear only in composite foldout images are out of the Mantel test. The pharmaceutical composites are matched as whole images.
- Scribe strata are unbalanced: hand 1/A has 91 of 118 pages. The 2/B stratum alone shows r 0.21 (p 0.018, uncorrected, 20 pages). This is exploratory, does not survive correction across strata, and is not a finding.
- Rebinding: bound-order distance is a covariate, but the original order is unknown (README).

## Deviations (2026-11-21)

1. **Label assignment.** The prereg allowed order assignment only on pages with no `<!n>` comments. On pages with partial comments (f89v2), uncommented labels were also assigned by order to the uncommented fragments when the counts matched. A strict variant, restricted to the preregistered rule, is reported and agrees (0 hits).
2. **PC-R comparison pages** were drawn from other chapters: the label's own chapter was excluded, as the other plants of a real herbal would be. The prereg said only "the same R1 null".
3. The first run of `482` crashed (Python 3.14 multiprocessing did not pass module globals to the workers). Covariates were then passed explicitly. The method was unchanged.
4. `485_exploratory.py` is extra and is labelled exploratory throughout. It does not change any verdict.
