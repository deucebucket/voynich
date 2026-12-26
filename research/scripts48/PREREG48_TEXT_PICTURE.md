> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 48 preregistration: is the text on a page about its picture?

Written 2026-11-21, before any round-48 measurement. Refs #105 (this question), #106 (pharmaceutical labels), #143 (plants as the key). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. A "link" below means only that pages with similar pictures have measurably similar text against controls. It says nothing about what any word means.

## The question (the project owner, verbatim, issue #105)

> [project hypothesis, see Research Questions in the ledger]

- **H-link:** the herbal text describes its plant, so text similarity tracks picture similarity.
- **H-independent (the project owner):** the plants are familiar decoration; the text is not about them.

Already known before this file (not new measurements): page-level vocabulary clusters by page/section/scribe (scoreboard "consistent", could be scribe or time); Montemurro & Zanette section-keyword inference failed the ledger retest; round 18: label word shape is real, cross-section label sharing not above chance; round 40 B: pharma labels share fewer types with zodiac+biological than a panel-shuffle null; round 42: each bifolium has one scribe. None of these compared text to pictures.

## Data

- Text: `lib10.load_corpus("voynich_all", version="10b")`. Page text = `lt == "paragraph"` tokens. Labels from the same corpus (`lt == "label"`, locus `@Lf`/`+Lf` = plant-fragment labels, `@Lc` = container labels).
- Metadata: hand `hd`, Currier `cu`, section `se` from the corpus; quire `$Q`, bifolium `$B`, leaf `$F` from the ZL page headers (`ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`, as in round 42).
- Fragment numbers of pharmaceutical labels: the ZL `<!n>` comments (Petersen's fragment numbers). Where a pharmaceutical page has no `<!n>` comments and its count of `@Lf/+Lf` labels equals the voynich.nu fragment count for that page, labels are assigned to fragments in order (flagged `order_assigned`); otherwise the label is left unassigned.
- Images: `library/manuscripts/voynich/source/*.jpg` (Yale scans), pigment classes from `scripts24/paintlib24.classify` (round-24 calibrated thresholds, unchanged).
- Documented repeats: voynich.nu quire pages (R. Zandbergen; fetched 2026-11-21 into `docs/history/sources/voynich_nu_pharma/`), the per-fragment notes "Fragment n appears to be the same plant as on fX" (tier **same**) and "Fragment n shows some similarity with the plant on fX" (tier **similar**), quires 15 and 19. Herbal-herbal pairs: the herbal page notes in quires 1-9, 15, 17 that compare one herbal plant with another herbal page ("same plant as on", "similar to the plant on", "leaves/flower/bulbs similar to those on"), parsed by `480_repeats.py` per page section. f37v / f102r1 fragment 203 is the strongest published example.
- Positive-control text: the Flemish *Cruydeboeck* (Dodoens; Gaskell & Bowern corpus, `ledger/sources/naibbe_2025_github/.../texts/Historical - Flemish - Technical - Cruydeboeck.txt`), a real herbal with one chapter per plant ("Van X. Cap. N."). Bede (`latin_bede`) and Italian Dante (`italian_dante`) for simulated controls.
- No local CPU image-embedding model exists under `var/` (checked: only OCR models), so no learned embedding is used. Hand-built features only.

## Part 1: picture similarity without meaning

**Units.** Herbal pages (`se == "herbal"`) whose image is a single page (composite foldout images are not split; herbal pages only in composites are excluded from the Mantel test and listed). Pharmaceutical images (including composites) are used for fragment matching.

**Plant region.** `paintlib24.classify` at its 0.5x scale; plant mask = `paint_region` (pigment, closed 7 px, dilated 4 px), holes filled, components below 0.05% of the page mask dropped.

**Features (fixed now).**
- Colour block C: 12-bin hue histogram of pigment pixels (normalised), the 5 pigment-class shares within the plant (green, blue, red/brown, yellow/ochre, other), mean pigment chroma.
- Shape block S: plant mask bounding-box aspect (log h/w), extent (area / box), solidity (area / convex hull), log(perimeter^2 / area), 7 log-abs Hu moments, 8-bin vertical and 8-bin horizontal mask profiles inside the box, log number of components.
- Texture block T: 8-bin unsigned gradient-orientation histogram (magnitude-weighted) of the grey image inside the plant mask, edge density (Canny pixels / mask area), mean and sd of the ink-darkness inside the mask.
- Each feature z-scored over herbal pages; block distance = Euclidean / sqrt(block dim); **picture distance = mean of the three block distances** (primary); single blocks are secondary.

**Fragments.** On each pharmaceutical image, connected components of the plant mask with area >= 0.1% of the page mask are candidate fragments (containers are also painted and stay in as noise). Same features per component (z-scored with the herbal pages' means and sds).

**Validation (decides how the picture matrix may be read).**
- V1 fragment->herbal: for each documented link (fragment on pharma page P -> herbal page H), score each herbal page g by min over P's image components c of d(c, g); percentile rank of H among all herbal pages with features (1 = closest). Pages split over two images use both images' components. Statistic: mean percentile over links; null: H replaced by a uniformly random herbal page, 10,000 draws; one-sided p. Reported for all links and the **same** tier.
- V2 herbal->herbal: for each documented herbal pair, percentile rank of the partner by picture distance (both directions averaged); same null.
- V3 style: leave-one-out 5-nearest-neighbour prediction of Currier A/B for herbal pages from picture distance (Gheuens & Rapaport report drawing details that separate A and B plants); accuracy against a label-permutation null (10,000).
- Reading: **identity-validated** if V1 (all links) or V2 has mean percentile >= 0.60 and p < 0.05; **style-only** if only V3 passes (p < 0.05); else **not validated**. The Mantel result (Part 3) is reported in all cases but its verdict is limited by this reading (below).

## Part 2: text similarity

Per herbal page: paragraph tokens. Pages with < 20 paragraph tokens dropped.
- Primary T_w: word TF-IDF cosine (tf = 1 + log count, idf = log(N / df) over the analysed pages, L2-normalised).
- Secondary: T_g glyph-trigram TF-IDF cosine (10b units, `^`/`$` word boundaries), T_j word-type Jaccard.

## Part 3: does picture similarity predict text similarity?

**Pairs.** Only pairs of herbal pages in the same hand x Currier stratum (section is fixed = herbal). Between-stratum pairs are excluded, so hand, Currier and section cannot drive the statistic.

**Covariates (partial out).** Same quire, same bifolium, same folio (recto/verso), |log token-count ratio|, mean log token count, log(1 + |bound-order distance|).

**Statistic.** Partial Mantel (Smouse method): within-stratum pair values of picture similarity (= -distance) and text similarity are rank-transformed, each regressed (OLS) on the covariates; r = Pearson correlation of the residuals. Null: the page labels of the picture residual matrix permuted within strata, **10,000 permutations**; one-sided p (positive link). Primary = combined picture x T_w; secondaries (T_g, T_j; single picture blocks) reported with Holm correction.

**Positive controls (must pass before the Voynich number is read).**
- PC-sim (Voynich skeleton, picture side real): Bede text in contiguous chunks with each analysed herbal page's paragraph-token count; latent "plants" = 30 clusters of the real picture distance matrix (average linkage); each cluster gets 6 own word types (Bede words of frequency rank 3,000+ not used elsewhere in the chunks); a share rho of each page's tokens replaced by its cluster's words (uniform over the 6). rho in {0.02, 0.05, 0.10}; 20 replicates each, 1,000 permutations per replicate. Required: detection (p < 0.05) in >= 80% of replicates at rho = 0.05.
- PC-herbal (real herbal text): *Cruydeboeck* chapters cut into consecutive pages of 150 tokens (the remainder joins the last page; chapters shorter than 300 tokens dropped). Picture similarity = same-chapter indicator + Gaussian noise with sd chosen so that same-chapter pairs have AUC 0.75 against other pairs (a picture metric as imperfect as the one we require). One stratum, covariate = |log length ratio| and page distance. 10,000 permutations. Required: p < 0.05 in >= 80% of 20 noise seeds.

**Negative controls (must fail).**
- NC-shuffle: Voynich herbal page texts permuted across pages within hand x Currier (100 seeds x 1,000 permutations). Required: rejection rate at p < 0.05 <= 10%.
- NC-lang: Bede, Dante, substitution-encrypted Bede (identical to Bede for these statistics by construction: cosine and Jaccard are invariant under a letter substitution; stated, not rerun) and a Timm-style generated text (`scripts37/sim37.f3_timm`) laid on the same page skeleton (each page gets the next contiguous chunk of the control text with the page's token count). No link by construction; each must give p >= 0.05.
- Own-shuffle null for the Voynich statistic: 30 shuffle seeds of NC-shuffle give mean, sd, z and ratio for the observed r.

## Part 4: documented repeats and pharmaceutical labels (no image metric needed)

For every documented link (fragment f on pharma page P -> herbal page H):
- **R1 label word on the herbal page.** Label words of fragment f (its `@Lf/+Lf` labels; comma-split pieces kept as written in 10b). Hit = any label word occurs as a token in H's paragraph text; near-hit = some label word within glyph-unit edit distance 1 of a token in H (label words of >= 4 units only, to avoid trivial short matches). Statistic = number of links with a hit (and with a near-hit). Null: H replaced by one of the 10 herbal pages of H's hand x Currier stratum closest to H in paragraph-token count (H excluded), one per link, 10,000 draws; one-sided p.
- **R2 pharma page text and the matched herbal page.** For each link, T_w cosine between P's text (paragraphs + labels) and H, percentile among the same 10 length-matched stratum pages + H. Statistic = mean percentile; null as R1.
- **R3 the link's herbal page vs the other herbal pages linked to the same pharma page:** not run (too few per page); stated.
- Positive control PC-R: in the *Cruydeboeck*, each chapter's plant name (first content word after "Van" in the heading) as the "label" of a fragment, linked to one 150-token page of its chapter other than the heading page; the same R1 null (10 length-nearest pages). Required p < 0.05. Negative NC-R: link targets H permuted among the documented links (100 seeds): rejection rate <= 10%.

## Verdict rules

1. If PC-sim at rho = 0.05 or PC-herbal fails, or NC-shuffle rejects > 10%, the Mantel part is **uninformative**.
2. Otherwise, Voynich primary p < 0.05 and r > 0: **link found** (supports H-link, says nothing about meaning). If p >= 0.05: **no link found**. "No link found" supports H-independent only to the extent the picture matrix is validated: identity-validated -> "no detectable link at this power"; style-only or not validated -> "no link found, but our picture measure does not capture plant identity, so this is weak evidence for H-independent".
3. R1/R2 (documented repeats): p < 0.05 -> pharma label (or page) shares words with the matched herbal page above length-matched same-scribe pages; else not shown. Requires PC-R to pass and NC-R <= 10%.
4. Word-level examples are listed (label word, pages, counts) with no meaning attached.

## Outputs

Scripts `scripts48/480_repeats.py` (repeat list + fragment labels), `481_picture.py` (features, matrices, validation), `482_text_mantel.py` (text matrices, Mantel, controls), `483_labels.py` (Part 4), `484_verdict.py`. Results in `results48/`. Report `scripts48/REPORT48_TEXT_PICTURE.md`. CPU only, no network beyond the voynich.nu pages already fetched.
